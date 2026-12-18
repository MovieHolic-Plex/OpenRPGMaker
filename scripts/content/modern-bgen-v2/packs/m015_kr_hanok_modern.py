"""Global Modern 2,000 Pack `m015_kr_hanok_modern` — Korean Modern Hanok (Ikseon-dong / Bukchon / Jeonju).

Authors 6 bespoke `m015_*` modern-hanok 16px modular parts + 20 distinct modern Korean
hanok buildings into `tiledata/modern-city/global2000/packs/m015_kr_hanok_modern/`.

Run:
    PYTHONPATH=harness/building-gen python3 scripts/content/modern-bgen-v2/packs/m015_kr_hanok_modern.py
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

PACK_ID = "m015_kr_hanok_modern"
PACK_CODE = "m015"
REGION = "kr"
PACK_TITLE = "한국 현대 한옥 카페·북촌·익선동 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# 6 Bespoke Modern Hanok Parts (`m015_*`)
# ---------------------------------------------------------------------------

def make_m015_win_glass_hanok_2x1() -> Image.Image:
    """32x16 modern Ikseon-dong floor-to-ceiling timber-and-glass cafe window."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    dw_out = rc("darkwood", 1)
    wd_mid = rc("wood", 3)
    cd_hi = rc("cedar", 4)
    st_dk = rc("steel", 1)
    st_mid = rc("steel", 3)
    gl_dk = rc("glass", 1)
    gl_mid = rc("glass", 3)
    gl_lt = rc("glass", 4)
    gl_hi = rc("glass", 5)
    gl_top = rc("glass", 6)
    warm_lo = rc("cedar", 2)
    warm_hi = rc("yellow", 4)
    cream_hi = rc("cream", 6)
    stone_hi = rc("stone", 5)
    stone_lo = rc("stone", 1)

    # Slim darkwood hanok timber surround (x=1..31, y=1..14)
    _fill(im, 1, 1, 31, 14, dw_out)
    _fill(im, 2, 2, 30, 13, wd_mid)
    _fill(im, 2, 1, 30, 2, cd_hi)  # upper cedar beam highlight

    # Tall glass showcase panes (x=3..29, y=3..12)
    _fill(im, 3, 3, 29, 12, gl_mid)
    _fill(im, 3, 3, 29, 5, gl_dk)   # upper shadow under lintel
    _fill(im, 12, 5, 20, 10, gl_lt) # brighter center pane

    # Warm cafe interior counter + pendant lamp glow inside glass
    _fill(im, 3, 10, 29, 12, warm_lo)
    for lx in (7, 15, 24):
        _set(im, lx, 5, warm_hi)
        _set(im, lx + 1, 5, cream_hi)
        _set(im, lx, 6, warm_hi)

    # Diagonal daylight glass specular streaks
    for k in range(5):
        _set(im, 4 + k, 9 - k, gl_hi)
        _set(im, 14 + k, 9 - k, gl_top if k < 2 else gl_hi)
        _set(im, 22 + k, 9 - k, gl_hi)

    # Slim black-steel vertical mullions dividing 3 glass bays
    _fill(im, 11, 2, 12, 13, st_dk)
    _fill(im, 20, 2, 21, 13, st_dk)
    _fill(im, 3, 12, 29, 13, st_mid)

    # Granite / timber sill along bottom
    _fill(im, 1, 13, 31, 14, stone_hi)
    _fill(im, 1, 14, 31, 15, stone_lo)
    return im


def make_m015_door_hanok_glass_2x1() -> Image.Image:
    """32x16 modern hanok full-glass timber sliding entrance flush on bottom row."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    dw_out = rc("darkwood", 1)
    wd_mid = rc("wood", 3)
    cd_mid = rc("cedar", 3)
    cd_hi = rc("cedar", 5)
    gl_dk = rc("glass", 1)
    gl_mid = rc("glass", 2)
    gl_lt = rc("glass", 4)
    gl_hi = rc("glass", 5)
    warm = rc("yellow", 4)
    st_hi = rc("stone", 5)
    st_mid = rc("stone", 3)
    st_out = rc("stone", 0)

    # Slim modern hanok timber overhang canopy (y=0..3)
    _fill(im, 1, 0, 31, 1, dw_out)
    _fill(im, 1, 1, 31, 3, wd_mid)
    _fill(im, 2, 1, 30, 2, cd_hi)
    _fill(im, 1, 3, 31, 4, dw_out)

    # Outer timber door portal jambs
    _fill(im, 2, 3, 30, 15, dw_out)
    _fill(im, 3, 4, 29, 14, wd_mid)

    # Twin tall glass sliding doors
    for dx0, dx1 in ((4, 15), (17, 28)):
        _fill(im, dx0, 4, dx1, 14, gl_mid)
        _fill(im, dx0, 4, dx1, 6, gl_dk)
        # Subtle warm interior wood floor reflection at bottom of glass
        _fill(im, dx0, 11, dx1, 14, cd_mid)
        # Diagonal sky reflection
        for k in range(5):
            _set(im, dx0 + 2 + k, 10 - k, gl_hi if k % 2 == 0 else gl_lt)
        # Warm interior glow accent
        _set(im, dx0 + 5, 6, warm)

    # Center timber stile + vertical cedar/brass pull handles
    _fill(im, 15, 4, 17, 14, dw_out)
    _fill(im, 13, 7, 14, 11, cd_hi)
    _fill(im, 18, 7, 19, 11, cd_hi)

    # Flush granite stepping stone threshold (`디딤돌`, y=14..15)
    _fill(im, 1, 14, 31, 15, st_hi)
    _fill(im, 2, 15, 30, 16, st_mid)
    _set(im, 1, 15, st_out)
    _set(im, 30, 15, st_out)
    return im


def make_m015_sign_hanok_wood_2x1() -> Image.Image:
    """32x16 carved wooden hanok hanging signboard (`한옥 목재 현판`)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    dw_out = rc("darkwood", 1)
    dw_mid = rc("darkwood", 3)
    wd_mid = rc("wood", 3)
    cd_hi = rc("cedar", 4)
    gold = rc("yellow", 4)
    txt = rc("cream", 6)

    # Top mounting brackets anchored upward
    _fill(im, 6, 1, 8, 4, dw_out)
    _fill(im, 24, 1, 26, 4, dw_out)

    # Molded darkwood plaque frame (x=2..30, y=3..13)
    _fill(im, 2, 3, 30, 14, dw_out)
    _fill(im, 3, 4, 29, 13, wd_mid)
    _fill(im, 3, 4, 29, 5, cd_hi)
    _fill(im, 4, 5, 28, 12, dw_mid)

    # Corner brass studs
    for sx, sy in ((4, 5), (27, 5), (4, 11), (27, 11)):
        _set(im, sx, sy, gold)

    # 4 crisp Korean calligraphy / Hangul-rhythm pixel blocks
    glyphs = [
        [(0, 0), (1, 0), (2, 0), (0, 1), (0, 2), (1, 2), (2, 2), (1, 3), (0, 4), (1, 4), (2, 4)],
        [(1, 0), (0, 1), (2, 1), (0, 2), (1, 2), (2, 2), (1, 3), (0, 4), (2, 4)],
        [(0, 0), (2, 0), (0, 1), (1, 1), (2, 1), (0, 2), (2, 2), (0, 3), (1, 3), (2, 3), (2, 4)],
        [(0, 0), (1, 0), (2, 0), (1, 1), (0, 2), (2, 2), (0, 3), (1, 3), (2, 3), (1, 4)],
    ]
    for idx, pts in enumerate(glyphs):
        gx = 7 + idx * 5
        for dx, dy in pts:
            _set(im, gx + dx, 6 + dy, txt)

    # Subtle bottom shadow
    _fill(im, 3, 13, 29, 14, dw_out)
    return im


def make_m015_prop_skylight_2x1() -> Image.Image:
    """32x16 Ikseon-dong sloped glass roof skylight (`익선동 기와지붕 유리 천창`)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    k_out = rc("kuro", 0)
    st_dk = rc("steel", 1)
    st_mid = rc("steel", 3)
    st_hi = rc("steel", 5)
    gl_dk = rc("glass", 2)
    gl_mid = rc("glass", 4)
    gl_hi = rc("glass", 5)
    gl_top = rc("glass", 6)
    wd_lo = rc("wood", 3)

    # Raised flashing frame on giwa slope (x=1..31, y=2..14)
    _fill(im, 1, 2, 31, 14, k_out)
    _fill(im, 2, 2, 30, 3, st_hi)   # sunlit top flashing edge
    _fill(im, 2, 3, 30, 13, st_dk)

    # Sloped translucent skylight glass
    _fill(im, 3, 4, 29, 12, gl_mid)
    _fill(im, 3, 4, 29, 6, gl_hi)
    # Warm timber beam glimpsed through lower edge
    _fill(im, 3, 10, 29, 12, gl_dk)
    for bx in range(4, 28, 3):
        _set(im, bx, 11, wd_lo)

    # Bright diagonal sky speculars across 4 bays
    for bx in (4, 11, 18, 24):
        _set(im, bx, 8, gl_top)
        _set(im, bx + 1, 7, gl_top)
        _set(im, bx + 2, 6, gl_hi)

    # Crisp steel mullions
    for mx in (9, 15, 22):
        _fill(im, mx, 3, mx + 2, 13, st_dk)
        _fill(im, mx, 4, mx + 1, 12, st_mid)

    # Lower sill bevel + cast shadow onto giwa roof
    _fill(im, 2, 12, 30, 13, st_mid)
    _fill(im, 2, 13, 30, 14, k_out)
    return im


def make_m015_prop_hanok_lantern_1x1() -> Image.Image:
    """16x16 warm glowing hanji paper wall lantern (`한지 벽등 / 모던 청사초롱`)."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    dw_out = rc("darkwood", 1)
    wd_mid = rc("wood", 3)
    cd_hi = rc("cedar", 4)
    or_glow = rc("orange", 4)
    ye_mid = rc("yellow", 4)
    ye_hi = rc("yellow", 5)
    cr_top = rc("cream", 6)

    # Top miniature wooden cap (y=2..4)
    _fill(im, 5, 2, 11, 3, dw_out)
    _fill(im, 4, 3, 12, 4, wd_mid)
    _fill(im, 5, 3, 11, 4, cd_hi)

    # Lantern body cage (x=5..11, y=4..12)
    _fill(im, 5, 4, 11, 12, dw_out)
    _fill(im, 6, 5, 10, 11, ye_mid)
    _fill(im, 6, 6, 10, 10, ye_hi)
    _fill(im, 7, 7, 9, 9, cr_top)
    # Subtle lattice crossbars
    _fill(im, 6, 8, 10, 9, or_glow)
    _set(im, 7, 7, cr_top)
    _set(im, 8, 7, cr_top)

    # Lower wooden base & wall bracket (y=12..14)
    _fill(im, 5, 12, 11, 13, wd_mid)
    _fill(im, 6, 13, 10, 14, dw_out)
    return im


def make_m015_prop_bamboo_planter_1x1() -> Image.Image:
    """16x16 grounded Bukchon stone-curb bamboo planter (`대나무 석재 화분`)."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    st_out = rc("stone", 0)
    st_lo = rc("stone", 1)
    st_mid = rc("stone", 3)
    st_hi = rc("stone", 5)
    soil = rc("soil", 1)
    f_dk = rc("foliage", 2)
    f_mid = rc("foliage", 3)
    f_hi = rc("foliage", 4)
    f_top = rc("foliage", 5)
    m_hi = rc("moss", 4)

    # Grounded stone planter box flush on bottom row (x=2..14, y=10..16)
    _fill(im, 2, 10, 14, 16, st_out)
    _fill(im, 3, 10, 13, 11, st_hi)  # sunlit top rim
    _fill(im, 3, 11, 13, 15, st_mid)
    _fill(im, 3, 14, 13, 15, st_lo)
    _fill(im, 4, 10, 12, 11, soil)   # dark soil bed

    # 3 slender bamboo culms rising out of soil
    for sx in (5, 8, 11):
        _fill(im, sx, 4, sx + 1, 11, f_mid)
        _set(im, sx, 6, m_hi)
        _set(im, sx, 9, m_hi)

    # Clustered bamboo leaves (y=2..8)
    leaves = [
        (4, 3, f_hi), (5, 2, f_top), (6, 3, f_hi), (7, 4, f_mid),
        (7, 2, f_top), (8, 3, f_hi), (9, 2, f_top), (10, 3, f_hi),
        (11, 2, f_hi), (12, 3, f_mid), (3, 5, f_mid), (4, 5, f_hi),
        (6, 5, f_top), (9, 5, f_hi), (10, 5, f_top), (12, 5, f_dk),
        (4, 7, f_dk), (6, 7, f_hi), (9, 7, f_mid), (11, 7, f_hi),
        (5, 8, f_dk), (8, 8, f_dk), (10, 8, f_dk),
    ]
    for lx, ly, col in leaves:
        _set(im, lx, ly, col)
    return im


def build_bespoke_parts() -> None:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    builders = {
        "m015_win_glass_hanok_2x1": make_m015_win_glass_hanok_2x1,
        "m015_door_hanok_glass_2x1": make_m015_door_hanok_glass_2x1,
        "m015_sign_hanok_wood_2x1": make_m015_sign_hanok_wood_2x1,
        "m015_prop_skylight_2x1": make_m015_prop_skylight_2x1,
        "m015_prop_hanok_lantern_1x1": make_m015_prop_hanok_lantern_1x1,
        "m015_prop_bamboo_planter_1x1": make_m015_prop_bamboo_planter_1x1,
    }
    for pid, fn in builders.items():
        save_modern_part(fn(), PARTS_DIR / f"{pid}.png", check_dark0=True)


# ---------------------------------------------------------------------------
# Stamp Macro Helpers
# ---------------------------------------------------------------------------

def giwa_roof(x: int, y: int, w: int, rows: int = 3, prefix: str = "kr_roof_hanok") -> list[dict[str, Any]]:
    """Emit >=2 rows of 3/4 Korean giwa sloped roof (ridge + 0..N slopes + eave)."""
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


def flat_deck(x: int, y: int, w: int, h: int, prefix: str = "kr_deck_conc") -> dict[str, Any]:
    """Emit >=2-row 9-slice parapet roof deck."""
    assert h >= 2 and w >= 2
    return {
        "macro": "deck_9slice", "x": x, "y": y, "w": w, "h": h,
        "nw": f"{prefix}_nw", "n": f"{prefix}_n", "ne": f"{prefix}_ne",
        "w_edge": f"{prefix}_w", "center": [f"{prefix}_cA", f"{prefix}_cB"], "e_edge": f"{prefix}_e",
        "sw": f"{prefix}_sw", "s": f"{prefix}_s", "se": f"{prefix}_se",
    }


def wall_block(x: int, y0: int, y1: int, w: int, prefix: str = "kr_wall_hanok", *, has_gf: bool = True) -> list[dict[str, Any]]:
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
# 20 Distinct Modern Korean Hanok Buildings (Ikseon-dong / Bukchon / Jeonju)
# ---------------------------------------------------------------------------

def build_20_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Modern glass-walled hanok coffee cafe (8x6)
    buildings.append({
        "id": "m015_hanok_coffee_cafe",
        "nameKo": "익선동 통유리 한옥 커피 카페",
        "nameEn": "Ikseon Glass-Walled Hanok Coffee Cafe",
        "category": "commercial",
        "style": "kr-hanok-modern",
        "interior": "cafe",
        "width": 8,
        "height": 6,
        "doorEvents": [{"x": 3, "y": 5, "w": 2, "h": 1}],
        "tags": ["hanok", "cafe", "coffee", "ikseon-dong", "한옥", "한옥카페", "익선동", "통유리"],
        "stamps": [
            *giwa_roof(0, 0, 8, rows=3),
            *wall_block(0, 3, 5, 8, "kr_wall_hanok"),
            st("m015_prop_skylight_2x1", 3, 1),
            st("m015_sign_hanok_wood_2x1", 3, 3),
            st("kr_win_hanok_lattice", 1, 3),
            st("kr_win_hanok_lattice", 6, 3),
            st("m015_win_glass_hanok_2x1", 1, 4),
            st("m015_win_glass_hanok_2x1", 5, 4),
            st("m015_prop_hanok_lantern_1x1", 3, 4),
            st("m015_prop_hanok_lantern_1x1", 4, 4),
            st("m015_door_hanok_glass_2x1", 3, 5),
            st("m015_prop_bamboo_planter_1x1", 0, 5),
            st("m015_prop_bamboo_planter_1x1", 7, 5),
        ],
    })

    # 2. Hanok bakery with skylight (9x6)
    buildings.append({
        "id": "m015_hanok_bakery",
        "nameKo": "익선동 천창 한옥 베이커리",
        "nameEn": "Ikseon Skylight Hanok Bakery",
        "category": "commercial",
        "style": "kr-hanok-modern",
        "interior": "bakery",
        "width": 9,
        "height": 6,
        "doorEvents": [{"x": 3, "y": 5, "w": 2, "h": 1}],
        "tags": ["hanok", "bakery", "skylight", "ikseon-dong", "한옥", "베이커리", "빵집", "천창"],
        "stamps": [
            *giwa_roof(0, 0, 9, rows=3),
            *wall_block(0, 3, 5, 9, "kr_wall_hanok"),
            st("m015_prop_skylight_2x1", 2, 1),
            st("m015_prop_skylight_2x1", 5, 1),
            st("m015_sign_hanok_wood_2x1", 3, 3),
            st("kr_win_casement_lit", 1, 3),
            st("kr_win_casement_lit", 7, 3),
            st("kr_awning_red_2x1", 1, 4),
            st("kr_awning_red_2x1", 6, 4),
            st("kr_win_shop_2x1", 1, 5),
            st("m015_win_glass_hanok_2x1", 6, 5),
            st("m015_door_hanok_glass_2x1", 3, 5),
            st("m015_prop_hanok_lantern_1x1", 5, 4),
            st("m015_prop_bamboo_planter_1x1", 0, 5),
            st("m015_prop_bamboo_planter_1x1", 8, 5),
        ],
    })

    # 3. L-shaped Bukchon hanok residence (9x7)
    buildings.append({
        "id": "m015_bukchon_hanok_l_house",
        "nameKo": "북촌 ㄱ자 모던 한옥 주택",
        "nameEn": "Bukchon L-Shaped Modern Hanok Residence",
        "category": "residential",
        "style": "kr-hanok-modern",
        "interior": "house",
        "width": 9,
        "height": 7,
        "doorEvents": [{"x": 2, "y": 6, "w": 2, "h": 1}],
        "tags": ["hanok", "bukchon", "residence", "l-shaped", "북촌", "한옥주택", "ㄱ자한옥"],
        "stamps": [
            # Lower east wing (cols 5..8, rows 2..6) stamped first so main wing overlaps cleanly
            *giwa_roof(5, 2, 4, rows=2),
            *wall_block(5, 4, 6, 4, "kr_wall_hanok"),
            # Main west hall (cols 0..5, rows 0..6)
            *giwa_roof(0, 0, 6, rows=3),
            *wall_block(0, 3, 6, 6, "kr_wall_hanok"),
            st("kr_prop_chimney", 1, 1),
            st("kr_win_hanok_lattice", 1, 4),
            st("kr_win_hanok_lattice", 4, 4),
            st("kr_win_hanok_lattice", 6, 4),
            st("kr_win_casement_lit", 7, 4),
            st("m015_win_glass_hanok_2x1", 6, 5),
            st("m015_prop_hanok_lantern_1x1", 2, 4),
            st("m015_prop_hanok_lantern_1x1", 1, 5),
            st("kr_door_hanok_2x1", 2, 6),
            st("m015_prop_bamboo_planter_1x1", 0, 6),
            st("m015_prop_bamboo_planter_1x1", 5, 6),
            st("m015_prop_bamboo_planter_1x1", 8, 6),
        ],
    })

    # 4. U-courtyard hanok stay guesthouse (12x8)
    buildings.append({
        "id": "m015_hanok_stay_courtyard",
        "nameKo": "북촌 ㄷ자 중정 한옥 스테이",
        "nameEn": "Bukchon U-Courtyard Hanok Stay Guesthouse",
        "category": "hospitality",
        "style": "kr-hanok-modern",
        "interior": "inn",
        "width": 12,
        "height": 8,
        "doorEvents": [{"x": 5, "y": 7, "w": 2, "h": 1}],
        "tags": ["hanok", "guesthouse", "stay", "courtyard", "bukchon", "한옥스테이", "게스트하우스", "ㄷ자한옥"],
        "stamps": [
            # Rear elevated main hall (cols 1..10, rows 0..7)
            *giwa_roof(1, 0, 10, rows=3),
            *wall_block(1, 3, 7, 10, "kr_wall_hanok"),
            # Left projecting courtyard wing (cols 0..3, rows 3..7)
            *giwa_roof(0, 3, 4, rows=2),
            *wall_block(0, 5, 7, 4, "kr_wall_hanok"),
            # Right projecting courtyard wing (cols 8..11, rows 3..7)
            *giwa_roof(8, 3, 4, rows=2),
            *wall_block(8, 5, 7, 4, "kr_wall_hanok"),
            st("m015_prop_skylight_2x1", 5, 1),
            st("m015_sign_hanok_wood_2x1", 5, 3),
            st("kr_win_hanok_lattice", 1, 5),
            st("kr_win_casement_lit", 2, 5),
            st("kr_win_casement_lit", 9, 5),
            st("kr_win_hanok_lattice", 10, 5),
            st("m015_win_glass_hanok_2x1", 5, 5),
            st("m015_prop_hanok_lantern_1x1", 4, 6),
            st("m015_prop_hanok_lantern_1x1", 7, 6),
            st("kr_door_hanok_2x1", 5, 7),
            st("m015_prop_bamboo_planter_1x1", 1, 7),
            st("m015_prop_bamboo_planter_1x1", 4, 7),
            st("m015_prop_bamboo_planter_1x1", 7, 7),
            st("m015_prop_bamboo_planter_1x1", 10, 7),
        ],
    })

    # 5. Hanok craft brewery pub (8x6)
    buildings.append({
        "id": "m015_hanok_craft_brewery",
        "nameKo": "익선동 수제맥주 한옥 펍",
        "nameEn": "Ikseon Hanok Craft Brewery Pub",
        "category": "commercial",
        "style": "kr-hanok-modern",
        "interior": "tavern",
        "width": 8,
        "height": 6,
        "doorEvents": [{"x": 3, "y": 5, "w": 2, "h": 1}],
        "tags": ["hanok", "brewery", "pub", "bar", "ikseon-dong", "수제맥주", "한옥펍", "브루어리"],
        "stamps": [
            *giwa_roof(0, 0, 8, rows=3),
            *wall_block(0, 3, 3, 8, "kr_wall_hanok", has_gf=False),
            *wall_block(0, 4, 5, 8, "kr_wall_brick", has_gf=True),
            st("kr_prop_chimney", 6, 1),
            st("kr_sign_sangga_red_2x1", 1, 3),
            st("m015_sign_hanok_wood_2x1", 5, 3),
            st("kr_win_casement_lit", 1, 4),
            st("kr_win_casement_lit", 6, 4),
            st("m015_win_glass_hanok_2x1", 3, 4),
            st("m015_prop_hanok_lantern_1x1", 2, 5),
            st("m015_prop_hanok_lantern_1x1", 5, 5),
            st("m015_door_hanok_glass_2x1", 3, 5),
            st("m015_prop_bamboo_planter_1x1", 0, 5),
            st("m015_prop_bamboo_planter_1x1", 7, 5),
        ],
    })

    # 6. Hanok independent bookshop (7x5)
    buildings.append({
        "id": "m015_hanok_bookshop",
        "nameKo": "서촌 한옥 독립서점",
        "nameEn": "Seochon Hanok Independent Bookshop",
        "category": "commercial",
        "style": "kr-hanok-modern",
        "interior": "shop",
        "width": 7,
        "height": 5,
        "doorEvents": [{"x": 4, "y": 4, "w": 2, "h": 1}],
        "tags": ["hanok", "bookshop", "bookstore", "seochon", "독립서점", "한옥서점", "서촌"],
        "stamps": [
            *giwa_roof(0, 0, 7, rows=2),
            *wall_block(0, 2, 4, 7, "kr_wall_hanok"),
            st("m015_sign_hanok_wood_2x1", 2, 2),
            st("kr_win_hanok_lattice", 1, 2),
            st("kr_win_hanok_lattice", 5, 2),
            st("m015_win_glass_hanok_2x1", 1, 3),
            st("m015_prop_hanok_lantern_1x1", 4, 3),
            st("kr_door_hanok_2x1", 4, 4),
            st("m015_prop_bamboo_planter_1x1", 0, 4),
            st("m015_prop_bamboo_planter_1x1", 2, 4),
        ],
    })

    # 7. Hanok traditional teahouse (8x6)
    buildings.append({
        "id": "m015_hanok_teahouse",
        "nameKo": "인사동 한옥 전통 찻집",
        "nameEn": "Insadong Hanok Traditional Teahouse",
        "category": "commercial",
        "style": "kr-hanok-modern",
        "interior": "cafe",
        "width": 8,
        "height": 6,
        "doorEvents": [{"x": 3, "y": 5, "w": 2, "h": 1}],
        "tags": ["hanok", "teahouse", "tea", "insadong", "전통찻집", "한옥찻집", "인사동"],
        "stamps": [
            *giwa_roof(0, 0, 8, rows=3),
            *wall_block(0, 3, 5, 8, "kr_wall_hanok"),
            st("m015_sign_hanok_wood_2x1", 3, 3),
            st("kr_win_hanok_lattice", 1, 3),
            st("kr_win_hanok_lattice", 6, 3),
            st("kr_win_hanok_lattice", 1, 4),
            st("kr_win_casement_lit", 2, 4),
            st("kr_win_casement_lit", 5, 4),
            st("kr_win_hanok_lattice", 6, 4),
            st("m015_prop_hanok_lantern_1x1", 2, 5),
            st("m015_prop_hanok_lantern_1x1", 5, 5),
            st("kr_door_hanok_2x1", 3, 5),
            st("m015_prop_bamboo_planter_1x1", 0, 5),
            st("m015_prop_bamboo_planter_1x1", 7, 5),
        ],
    })

    # 8. 2F neo-hanok cultural center (11x9)
    buildings.append({
        "id": "m015_neo_hanok_culture_ctr",
        "nameKo": "2층 신한옥 문화센터",
        "nameEn": "2F Neo-Hanok Cultural Center",
        "category": "civic",
        "style": "kr-hanok-modern",
        "interior": "museum",
        "width": 11,
        "height": 9,
        "doorEvents": [
            {"x": 2, "y": 8, "w": 2, "h": 1},
            {"x": 7, "y": 8, "w": 2, "h": 1},
        ],
        "tags": ["hanok", "neo-hanok", "cultural-center", "2f", "신한옥", "문화센터", "2층한옥"],
        "stamps": [
            # Upper 2F pavilion (cols 2..8, roof rows 0..2, walls rows 3..4 + backing row 5 behind skirt)
            *giwa_roof(2, 0, 7, rows=3),
            *wall_block(2, 3, 5, 7, "kr_wall_hanok", has_gf=False),
            # Full-width 1F giwa skirt roof (cols 0..10, rows 4..5? Wait: put skirt at 5..6, walls 7..8!)
            *giwa_roof(0, 5, 11, rows=2),
            *wall_block(0, 7, 8, 11, "kr_wall_hanok", has_gf=True),
            st("m015_prop_skylight_2x1", 4, 1),
            st("kr_win_hanok_lattice", 3, 3),
            st("m015_sign_hanok_wood_2x1", 4, 3),
            st("kr_win_hanok_lattice", 7, 3),
            st("m015_win_glass_hanok_2x1", 3, 4),
            st("m015_win_glass_hanok_2x1", 6, 4),
            st("m015_win_glass_hanok_2x1", 1, 7),
            st("m015_win_glass_hanok_2x1", 4, 7),
            st("m015_win_glass_hanok_2x1", 8, 7),
            st("kr_door_hanok_2x1", 2, 8),
            st("m015_door_hanok_glass_2x1", 7, 8),
            st("m015_prop_hanok_lantern_1x1", 5, 8),
            st("m015_prop_bamboo_planter_1x1", 0, 8),
            st("m015_prop_bamboo_planter_1x1", 10, 8),
        ],
    })

    # 9. Hanok Korean dining house (10x7)
    buildings.append({
        "id": "m015_hanok_dining_house",
        "nameKo": "전주 한옥 한정식당",
        "nameEn": "Jeonju Hanok Korean Dining House",
        "category": "commercial",
        "style": "kr-hanok-modern",
        "interior": "restaurant",
        "width": 10,
        "height": 7,
        "doorEvents": [{"x": 2, "y": 6, "w": 2, "h": 1}],
        "tags": ["hanok", "restaurant", "korean-dining", "jeonju", "한정식", "한옥식당", "전주한옥마을"],
        "stamps": [
            # Lower east annex (cols 6..9, rows 2..6) stamped first
            *giwa_roof(6, 2, 4, rows=2),
            *wall_block(6, 4, 6, 4, "kr_wall_hanok"),
            # Main dining hall (cols 0..6, rows 0..6)
            *giwa_roof(0, 0, 7, rows=3),
            *wall_block(0, 3, 6, 7, "kr_wall_hanok"),
            st("m015_sign_hanok_wood_2x1", 2, 3),
            st("kr_win_hanok_lattice", 1, 4),
            st("kr_win_hanok_lattice", 4, 4),
            st("kr_win_casement_lit", 5, 4),
            st("m015_win_glass_hanok_2x1", 7, 4),
            st("m015_prop_hanok_lantern_1x1", 1, 5),
            st("m015_prop_hanok_lantern_1x1", 4, 5),
            st("m015_prop_hanok_lantern_1x1", 7, 5),
            st("kr_door_hanok_2x1", 2, 6),
            st("kr_sign_vert_1x2", 9, 4),
            st("m015_prop_bamboo_planter_1x1", 0, 6),
            st("m015_prop_bamboo_planter_1x1", 7, 6),
            st("m015_prop_bamboo_planter_1x1", 8, 6),
        ],
    })

    # 10. Hanok ceramic craft studio (7x6)
    buildings.append({
        "id": "m015_hanok_ceramic_studio",
        "nameKo": "북촌 한옥 도자기 공방",
        "nameEn": "Bukchon Hanok Ceramic Craft Studio",
        "category": "craft",
        "style": "kr-hanok-modern",
        "interior": "workshop",
        "width": 7,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
        "tags": ["hanok", "ceramic", "pottery", "studio", "bukchon", "도자기공방", "한옥공방", "북촌"],
        "stamps": [
            *giwa_roof(0, 0, 7, rows=3),
            *wall_block(0, 3, 4, 7, "kr_wall_hanok", has_gf=False),
            *wall_block(0, 5, 5, 7, "kr_wall_brick", has_gf=True),
            st("kr_prop_chimney", 5, 1),
            st("m015_sign_hanok_wood_2x1", 2, 3),
            st("kr_win_hanok_lattice", 1, 4),
            st("m015_win_glass_hanok_2x1", 4, 4),
            st("m015_door_hanok_glass_2x1", 1, 5),
            st("m015_prop_hanok_lantern_1x1", 3, 5),
            st("m015_prop_bamboo_planter_1x1", 6, 5),
        ],
    })

    # 11. Hanok hanbok rental boutique (8x6)
    buildings.append({
        "id": "m015_hanok_hanbok_boutique",
        "nameKo": "경복궁 한옥 한복 대여점",
        "nameEn": "Gyeongbokgung Hanok Hanbok Rental Boutique",
        "category": "commercial",
        "style": "kr-hanok-modern",
        "interior": "shop",
        "width": 8,
        "height": 6,
        "doorEvents": [{"x": 3, "y": 5, "w": 2, "h": 1}],
        "tags": ["hanok", "hanbok", "boutique", "rental", "gyeongbokgung", "한복대여", "한옥상점", "경복궁"],
        "stamps": [
            *giwa_roof(0, 0, 8, rows=3),
            *wall_block(0, 3, 5, 8, "kr_wall_hanok"),
            st("m015_sign_hanok_wood_2x1", 3, 3),
            st("kr_awning_red_2x1", 1, 4),
            st("kr_awning_red_2x1", 5, 4),
            st("kr_win_shop_2x1", 1, 5),
            st("m015_win_glass_hanok_2x1", 5, 5),
            st("kr_door_hanok_2x1", 3, 5),
            st("m015_prop_hanok_lantern_1x1", 0, 4),
            st("m015_prop_hanok_lantern_1x1", 7, 4),
        ],
    })

    # 12. Hanok art gallery (10x7)
    buildings.append({
        "id": "m015_hanok_art_gallery",
        "nameKo": "삼청동 한옥 현대 미술관",
        "nameEn": "Samcheong Hanok Modern Art Gallery",
        "category": "cultural",
        "style": "kr-hanok-modern",
        "interior": "museum",
        "width": 10,
        "height": 7,
        "doorEvents": [{"x": 4, "y": 6, "w": 2, "h": 1}],
        "tags": ["hanok", "gallery", "art", "samcheong-dong", "한옥미술관", "갤러리", "삼청동"],
        "stamps": [
            *giwa_roof(0, 0, 10, rows=3),
            *wall_block(0, 3, 4, 10, "kr_wall_apt", has_gf=False),
            *wall_block(0, 5, 6, 10, "kr_wall_glass", has_gf=True),
            st("m015_prop_skylight_2x1", 2, 1),
            st("m015_prop_skylight_2x1", 6, 1),
            st("m015_sign_hanok_wood_2x1", 4, 3),
            st("kr_win_ribbon", 1, 4),
            st("kr_win_ribbon", 2, 4),
            st("kr_win_ribbon", 7, 4),
            st("kr_win_ribbon", 8, 4),
            st("m015_win_glass_hanok_2x1", 1, 5),
            st("m015_win_glass_hanok_2x1", 7, 5),
            st("kr_door_sangga_2x1", 4, 6),
            st("m015_prop_bamboo_planter_1x1", 0, 6),
            st("m015_prop_bamboo_planter_1x1", 3, 6),
            st("m015_prop_bamboo_planter_1x1", 6, 6),
            st("m015_prop_bamboo_planter_1x1", 9, 6),
        ],
    })

    # 13. Corner Ikseon-dong dessert hanok (6x5)
    buildings.append({
        "id": "m015_ikseon_dessert_hanok",
        "nameKo": "익선동 코너 한옥 디저트샵",
        "nameEn": "Corner Ikseon-dong Dessert Hanok",
        "category": "commercial",
        "style": "kr-hanok-modern",
        "interior": "bakery",
        "width": 6,
        "height": 5,
        "doorEvents": [{"x": 1, "y": 4, "w": 2, "h": 1}],
        "tags": ["hanok", "dessert", "cafe", "corner", "ikseon-dong", "디저트", "익선동", "코너한옥"],
        "stamps": [
            *giwa_roof(0, 0, 6, rows=2),
            *wall_block(0, 2, 4, 6, "kr_wall_hanok"),
            st("m015_sign_hanok_wood_2x1", 2, 2),
            st("kr_awning_orange_2x1", 3, 3),
            st("m015_win_glass_hanok_2x1", 3, 4),
            st("m015_door_hanok_glass_2x1", 1, 4),
            st("m015_prop_hanok_lantern_1x1", 0, 3),
            st("m015_prop_hanok_lantern_1x1", 5, 3),
        ],
    })

    # 14. Hanok perfume & boutique shop (7x6)
    buildings.append({
        "id": "m015_hanok_perfume_boutique",
        "nameKo": "서촌 한옥 향수·편집샵",
        "nameEn": "Seochon Hanok Perfume & Boutique Shop",
        "category": "commercial",
        "style": "kr-hanok-modern",
        "interior": "shop",
        "width": 7,
        "height": 6,
        "doorEvents": [{"x": 2, "y": 5, "w": 2, "h": 1}],
        "tags": ["hanok", "perfume", "boutique", "select-shop", "seochon", "향수샵", "편집샵", "서촌"],
        "stamps": [
            *giwa_roof(0, 0, 7, rows=3),
            *wall_block(0, 3, 3, 7, "kr_wall_sangga", has_gf=False),
            *wall_block(0, 4, 5, 7, "kr_wall_hanok", has_gf=True),
            st("m015_prop_skylight_2x1", 2, 1),
            st("gl_win_arched", 1, 3),
            st("m015_sign_hanok_wood_2x1", 2, 3),
            st("gl_win_arched", 5, 3),
            st("m015_win_glass_hanok_2x1", 4, 4),
            st("m015_prop_hanok_lantern_1x1", 1, 4),
            st("m015_door_hanok_glass_2x1", 2, 5),
            st("m015_prop_bamboo_planter_1x1", 0, 5),
            st("m015_prop_bamboo_planter_1x1", 6, 5),
        ],
    })

    # 15. Hanok wine bar (8x5)
    buildings.append({
        "id": "m015_hanok_wine_bar",
        "nameKo": "익선동 한옥 와인바",
        "nameEn": "Ikseon Hanok Wine Bar",
        "category": "commercial",
        "style": "kr-hanok-modern",
        "interior": "tavern",
        "width": 8,
        "height": 5,
        "doorEvents": [{"x": 3, "y": 4, "w": 2, "h": 1}],
        "tags": ["hanok", "wine-bar", "bar", "lounge", "ikseon-dong", "와인바", "한옥바", "익선동"],
        "stamps": [
            *giwa_roof(0, 0, 8, rows=2),
            *wall_block(0, 2, 4, 8, "kr_wall_brick"),
            st("m015_sign_hanok_wood_2x1", 3, 2),
            st("kr_win_casement_lit", 1, 2),
            st("kr_win_casement_lit", 6, 2),
            st("m015_win_glass_hanok_2x1", 1, 3),
            st("m015_win_glass_hanok_2x1", 5, 3),
            st("m015_prop_hanok_lantern_1x1", 3, 3),
            st("m015_prop_hanok_lantern_1x1", 4, 3),
            st("m015_door_hanok_glass_2x1", 3, 4),
            st("m015_prop_bamboo_planter_1x1", 0, 4),
            st("m015_prop_bamboo_planter_1x1", 7, 4),
        ],
    })

    # 16. Urban brick-and-giwa hybrid house (8x8)
    buildings.append({
        "id": "m015_brick_giwa_hybrid",
        "nameKo": "종로 벽돌·기와 하이브리드 하우스",
        "nameEn": "Urban Brick-and-Giwa Hybrid House",
        "category": "residential",
        "style": "kr-hanok-modern",
        "interior": "house",
        "width": 8,
        "height": 8,
        "doorEvents": [{"x": 1, "y": 7, "w": 1, "h": 1}],
        "tags": ["hanok", "brick", "hybrid", "jongno", "도시한옥", "벽돌기와", "종로주택"],
        "stamps": [
            # Left modern rooftop concrete deck (cols 0..2, rows 3..4) stamped first
            flat_deck(0, 3, 3, 2, "kr_deck_conc"),
            # Upper right giwa hanok pavilion (cols 2..7, rows 0..4)
            *giwa_roof(2, 0, 6, rows=3),
            *wall_block(2, 3, 4, 6, "kr_wall_hanok", has_gf=False),
            # Unified 2-story urban red-brick base (cols 0..7, rows 5..7)
            *wall_block(0, 5, 7, 8, "kr_wall_brick", has_gf=True),
            st("kr_prop_chimney", 5, 1),
            st("kr_win_hanok_lattice", 3, 3),
            st("kr_win_hanok_lattice", 5, 3),
            st("kr_win_casement_lit", 6, 3),
            st("kr_win_veranda", 1, 5),
            st("kr_win_veranda", 3, 5),
            st("kr_win_veranda", 5, 5),
            st("m015_win_glass_hanok_2x1", 4, 6),
            st("kr_door_villa_1x1", 1, 7),
            st("m015_prop_hanok_lantern_1x1", 2, 7),
            st("m015_prop_bamboo_planter_1x1", 0, 7),
            st("m015_prop_bamboo_planter_1x1", 7, 7),
        ],
    })

    # 17. Hanok public library (12x8)
    buildings.append({
        "id": "m015_hanok_public_library",
        "nameKo": "종로 한옥 공공도서관",
        "nameEn": "Jongno Hanok Public Library",
        "category": "civic",
        "style": "kr-hanok-modern",
        "interior": "library",
        "width": 12,
        "height": 8,
        "doorEvents": [
            {"x": 3, "y": 7, "w": 2, "h": 1},
            {"x": 7, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["hanok", "library", "civic", "public", "jongno", "한옥도서관", "공공도서관", "청운문학도서관"],
        "stamps": [
            # Lower full-width flanking wings (cols 0..3 and 8..11, rows 3..7)
            *giwa_roof(0, 3, 4, rows=2),
            *giwa_roof(8, 3, 4, rows=2),
            # Elevated central reading pavilion (cols 2..9, rows 0..4)
            *giwa_roof(2, 0, 8, rows=3),
            *wall_block(2, 3, 4, 8, "kr_wall_hanok", has_gf=False),
            # Full-width ground reading hall (cols 0..11, rows 5..7)
            *wall_block(0, 5, 7, 12, "kr_wall_hanok", has_gf=True),
            st("m015_prop_skylight_2x1", 3, 1),
            st("m015_prop_skylight_2x1", 7, 1),
            st("gl_sign_civic_2x1", 5, 3),
            st("kr_win_hanok_lattice", 3, 3),
            st("kr_win_hanok_lattice", 8, 3),
            st("kr_win_ribbon", 3, 4),
            st("kr_win_ribbon", 4, 4),
            st("kr_win_ribbon", 7, 4),
            st("kr_win_ribbon", 8, 4),
            st("m015_win_glass_hanok_2x1", 1, 5),
            st("m015_win_glass_hanok_2x1", 5, 5),
            st("m015_win_glass_hanok_2x1", 9, 5),
            st("kr_win_hanok_lattice", 1, 6),
            st("kr_win_hanok_lattice", 10, 6),
            st("m015_door_hanok_glass_2x1", 3, 7),
            st("m015_door_hanok_glass_2x1", 7, 7),
            st("m015_prop_hanok_lantern_1x1", 5, 7),
            st("m015_prop_hanok_lantern_1x1", 6, 7),
            st("m015_prop_bamboo_planter_1x1", 0, 7),
            st("m015_prop_bamboo_planter_1x1", 11, 7),
        ],
    })

    # 18. Hanok music lounge (9x6)
    buildings.append({
        "id": "m015_hanok_music_lounge",
        "nameKo": "북촌 한옥 음악 라운지",
        "nameEn": "Bukchon Hanok Music Lounge",
        "category": "commercial",
        "style": "kr-hanok-modern",
        "interior": "tavern",
        "width": 9,
        "height": 6,
        "doorEvents": [{"x": 2, "y": 5, "w": 2, "h": 1}],
        "tags": ["hanok", "music-lounge", "lp-bar", "lounge", "bukchon", "음악라운지", "LP바", "한옥라운지"],
        "stamps": [
            # Right modern rooftop-terrace glass lounge annex (cols 5..8, rows 2..5) stamped first
            flat_deck(5, 2, 4, 2, "kr_deck_tile"),
            *wall_block(5, 4, 5, 4, "kr_wall_glass", has_gf=True),
            # Left classic giwa hall (cols 0..5, rows 0..5)
            *giwa_roof(0, 0, 6, rows=3),
            *wall_block(0, 3, 5, 6, "kr_wall_hanok", has_gf=True),
            st("m015_prop_skylight_2x1", 2, 1),
            st("m015_sign_hanok_wood_2x1", 2, 3),
            st("kr_win_casement_lit", 1, 4),
            st("kr_win_casement_lit", 4, 4),
            st("m015_win_glass_hanok_2x1", 6, 4),
            st("m015_door_hanok_glass_2x1", 2, 5),
            st("m015_prop_hanok_lantern_1x1", 1, 5),
            st("m015_prop_hanok_lantern_1x1", 4, 5),
            st("m015_prop_bamboo_planter_1x1", 8, 5),
        ],
    })

    # 19. Twin-roof hanok restaurant complex (12x7)
    buildings.append({
        "id": "m015_twin_roof_hanok_complex",
        "nameKo": "익선동 쌍지붕 한옥 다이닝 콤플렉스",
        "nameEn": "Twin-Roof Hanok Restaurant Complex",
        "category": "commercial",
        "style": "kr-hanok-modern",
        "interior": "restaurant",
        "width": 12,
        "height": 7,
        "doorEvents": [
            {"x": 2, "y": 6, "w": 2, "h": 1},
            {"x": 8, "y": 6, "w": 2, "h": 1},
        ],
        "tags": ["hanok", "twin-roof", "restaurant", "complex", "ikseon-dong", "쌍지붕한옥", "다이닝", "복합공간"],
        "stamps": [
            # Central glass-skylight bridge atrium (cols 4..7, rows 2..6; 3-row recessed deck 2..4) stamped first
            flat_deck(4, 2, 4, 3, "kr_deck_conc"),
            *wall_block(4, 5, 6, 4, "kr_wall_glass", has_gf=True),
            # Left giwa pavilion (cols 0..4, rows 0..6)
            *giwa_roof(0, 0, 5, rows=3),
            *wall_block(0, 3, 6, 5, "kr_wall_hanok", has_gf=True),
            # Right giwa pavilion (cols 7..11, rows 0..6)
            *giwa_roof(7, 0, 5, rows=3),
            *wall_block(7, 3, 6, 5, "kr_wall_hanok", has_gf=True),
            st("m015_prop_skylight_2x1", 5, 3),
            st("m015_sign_hanok_wood_2x1", 1, 3),
            st("m015_sign_hanok_wood_2x1", 8, 3),
            st("kr_win_hanok_lattice", 1, 4),
            st("kr_win_casement_lit", 3, 4),
            st("m015_win_glass_hanok_2x1", 5, 5),
            st("kr_win_casement_lit", 8, 4),
            st("kr_win_hanok_lattice", 10, 4),
            st("kr_door_hanok_2x1", 2, 6),
            st("m015_door_hanok_glass_2x1", 8, 6),
            st("m015_prop_hanok_lantern_1x1", 1, 6),
            st("m015_prop_hanok_lantern_1x1", 10, 6),
            st("m015_prop_bamboo_planter_1x1", 5, 6),
            st("m015_prop_bamboo_planter_1x1", 6, 6),
        ],
    })

    # 20. Grand modern hanok pavilion hall (13x10)
    buildings.append({
        "id": "m015_grand_hanok_pavilion",
        "nameKo": "대형 현대 한옥 컨벤션 홀",
        "nameEn": "Grand Modern Hanok Pavilion Hall",
        "category": "landmark",
        "style": "kr-hanok-modern",
        "interior": "museum",
        "width": 13,
        "height": 10,
        "doorEvents": [
            {"x": 3, "y": 9, "w": 2, "h": 1},
            {"x": 8, "y": 9, "w": 2, "h": 1},
        ],
        "tags": ["hanok", "pavilion", "landmark", "grand", "convention", "대형한옥", "한옥전시관", "랜드마크"],
        "stamps": [
            # Upper 2F grand pavilion (cols 2..10, roof rows 0..2, walls rows 3..5 to back skirt ridge)
            *giwa_roof(2, 0, 9, rows=3),
            *wall_block(2, 3, 5, 9, "kr_wall_hanok", has_gf=False),
            # Full-width sweeping 1F giwa skirt roof (cols 0..12, rows 5..6)
            *giwa_roof(0, 5, 13, rows=2),
            # Grand 1F modern hanok & glass podium (cols 0..12, rows 7..9)
            *wall_block(0, 7, 9, 13, "kr_wall_hanok", has_gf=True),
            st("m015_prop_skylight_2x1", 3, 1),
            st("m015_prop_skylight_2x1", 8, 1),
            st("m015_sign_hanok_wood_2x1", 5, 3),
            st("kr_win_hanok_lattice", 3, 3),
            st("kr_win_hanok_lattice", 9, 3),
            st("m015_win_glass_hanok_2x1", 3, 4),
            st("kr_win_casement_lit", 6, 4),
            st("m015_win_glass_hanok_2x1", 8, 4),
            st("m015_win_glass_hanok_2x1", 1, 7),
            st("kr_win_shop_2x1", 5, 7),
            st("m015_win_glass_hanok_2x1", 10, 7),
            st("kr_win_hanok_lattice", 1, 8),
            st("kr_win_hanok_lattice", 11, 8),
            st("kr_door_hanok_2x1", 3, 9),
            st("m015_door_hanok_glass_2x1", 8, 9),
            st("m015_prop_hanok_lantern_1x1", 2, 8),
            st("m015_prop_hanok_lantern_1x1", 6, 8),
            st("m015_prop_hanok_lantern_1x1", 10, 8),
            st("m015_prop_bamboo_planter_1x1", 0, 9),
            st("m015_prop_bamboo_planter_1x1", 6, 9),
            st("m015_prop_bamboo_planter_1x1", 12, 9),
        ],
    })

    return buildings


def main() -> None:
    build_bespoke_parts()
    buildings = build_20_buildings()
    build_modern_pack(PACK_ID, PACK_CODE, REGION, PACK_TITLE, buildings)


if __name__ == "__main__":
    main()
