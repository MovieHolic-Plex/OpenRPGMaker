"""Global Modern 2,000 Pack `m030_cn_rural_canal` — Jiangnan Water-Town & Chinese Rural/Industrial.

Authors 6 bespoke `m030_*` Jiangnan canal / rural-industrial 16px modular parts + 20 distinct
buildings into `tiledata/modern-city/global2000/packs/m030_cn_rural_canal/`.

Run:
    PYTHONPATH=harness/building-gen python3 scripts/content/modern-bgen-v2/packs/m030_cn_rural_canal.py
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

PACK_ID = "m030_cn_rural_canal"
PACK_CODE = "m030"
REGION = "cn"
PACK_TITLE = "중국 강남 수향·농촌·물류산업 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# 6 Bespoke Jiangnan Water-Town & Chinese Rural/Industrial Parts (`m030_*`)
# ---------------------------------------------------------------------------

def make_m030_prop_matouqiang_l_1x2() -> Image.Image:
    """16x32 left stepped Jiangnan horse-head gable wall (`马头墙` left tier)."""
    im = Image.new("RGBA", (16, 32), TRANSPARENT)
    ib_out = rc("ibushi", 1)
    ib_dk = rc("ibushi", 2)
    ib_md = rc("ibushi", 4)
    ib_hi = rc("ibushi", 6)
    st_lo = rc("stone", 2)
    st_md = rc("stone", 4)
    w_sh = rc("white", 1)
    w_lo = rc("white", 3)
    w_md = rc("white", 5)
    w_hi = rc("white", 6)

    # Upper inner tier (x=7..16, y=1..32): black-tile coping + whitewashed plaster
    _fill(im, 6, 1, 16, 5, ib_out)
    _fill(im, 7, 1, 16, 2, ib_hi)      # sunlit top tile crest
    _fill(im, 7, 2, 16, 4, ib_md)
    _set(im, 6, 1, ib_hi)              # slight upturned horse-head finial tip
    for rx in (8, 11, 14):
        _set(im, rx, 3, ib_hi)
    _fill(im, 7, 4, 16, 5, ib_dk)      # eave shadow lip

    # Whitewashed upper wall body (x=8..16, y=5..32)
    _fill(im, 8, 5, 16, 32, w_md)
    _fill(im, 8, 5, 10, 32, w_hi)      # sunlit left edge
    _fill(im, 8, 5, 16, 6, w_lo)       # under-coping shadow
    _fill(im, 14, 5, 16, 32, w_lo)     # right bevel into roof slope
    _fill(im, 15, 5, 16, 32, w_sh)     # subtle cast shadow seam

    # Lower outer step (x=0..9, y=9..32): black-tile coping + whitewashed wall
    _fill(im, 0, 9, 10, 13, ib_out)
    _fill(im, 1, 9, 10, 10, ib_hi)
    _fill(im, 1, 10, 10, 12, ib_md)
    _set(im, 0, 9, ib_hi)              # upturned left horse-head tip
    for rx in (2, 5, 8):
        _set(im, rx, 11, ib_hi)
    _fill(im, 1, 12, 10, 13, ib_dk)

    # Whitewashed lower step body (x=1..9, y=13..32)
    _fill(im, 1, 13, 9, 32, w_md)
    _fill(im, 1, 13, 2, 32, st_lo)     # crisp outer stone/plaster outline
    _fill(im, 2, 13, 4, 32, w_hi)      # top-left sunlit plaster face
    _fill(im, 2, 13, 9, 14, w_lo)      # under-coping shadow
    _fill(im, 8, 13, 9, 32, w_lo)      # step seam shadow

    # Subtle traditional grey tile/stone drip band near base (y=29..32)
    _fill(im, 1, 29, 16, 30, st_md)
    _fill(im, 1, 30, 16, 32, st_lo)
    return im


def make_m030_prop_matouqiang_r_1x2() -> Image.Image:
    """16x32 right stepped Jiangnan horse-head gable wall (`马头墙` right tier)."""
    im = Image.new("RGBA", (16, 32), TRANSPARENT)
    ib_out = rc("ibushi", 1)
    ib_dk = rc("ibushi", 2)
    ib_md = rc("ibushi", 4)
    ib_hi = rc("ibushi", 6)
    st_lo = rc("stone", 2)
    st_md = rc("stone", 4)
    w_sh = rc("white", 1)
    w_lo = rc("white", 3)
    w_md = rc("white", 4)
    w_hi = rc("white", 6)

    # Upper inner tier (x=0..10, y=1..32)
    _fill(im, 0, 1, 10, 5, ib_out)
    _fill(im, 0, 1, 9, 2, ib_hi)
    _fill(im, 0, 2, 9, 4, ib_md)
    _set(im, 9, 1, ib_hi)              # upturned tip
    for rx in (1, 4, 7):
        _set(im, rx, 3, ib_hi)
    _fill(im, 0, 4, 9, 5, ib_dk)

    # Whitewashed upper wall body (x=0..8, y=5..32)
    _fill(im, 0, 5, 8, 32, w_md)
    _fill(im, 0, 5, 1, 32, w_sh)       # left seam against roof
    _fill(im, 1, 5, 3, 32, w_hi)       # top-left catchlight
    _fill(im, 0, 5, 8, 6, w_lo)        # under-coping shadow
    _fill(im, 6, 5, 8, 32, w_lo)

    # Lower outer step (x=6..16, y=9..32)
    _fill(im, 6, 9, 16, 13, ib_out)
    _fill(im, 6, 9, 15, 10, ib_hi)
    _fill(im, 6, 10, 15, 12, ib_md)
    _set(im, 15, 9, ib_hi)             # upturned right horse-head tip
    for rx in (7, 10, 13):
        _set(im, rx, 11, ib_hi)
    _fill(im, 6, 12, 15, 13, ib_dk)

    # Whitewashed lower step body (x=7..15, y=13..32)
    _fill(im, 7, 13, 15, 32, w_md)
    _fill(im, 7, 13, 9, 32, w_hi)
    _fill(im, 7, 13, 15, 14, w_lo)
    _fill(im, 13, 13, 14, 32, w_lo)
    _fill(im, 14, 13, 15, 32, st_lo)   # crisp outer outline

    # Base grey stone trim (y=29..32)
    _fill(im, 0, 29, 15, 30, st_md)
    _fill(im, 0, 30, 15, 32, st_lo)
    return im


def make_m030_win_jiangnan_moon_1x1() -> Image.Image:
    """16x16 octagonal/circular Jiangnan garden lattice window (`江南花窗 / 漏窗`)."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    st_out = rc("stone", 1)
    st_md = rc("stone", 3)
    st_hi = rc("stone", 5)
    dw_out = rc("darkwood", 1)
    wd_md = rc("wood", 3)
    cd_hi = rc("cedar", 4)
    cr_md = rc("cream", 5)
    cr_hi = rc("cream", 6)
    yl_md = rc("yellow", 4)
    or_lo = rc("orange", 3)

    # Octagonal stone/darkwood outer ring
    spans = [
        (2, 5, 11),
        (3, 3, 13),
        (4, 2, 14),
        (5, 2, 14),
        (6, 2, 14),
        (7, 2, 14),
        (8, 2, 14),
        (9, 2, 14),
        (10, 2, 14),
        (11, 3, 13),
        (12, 5, 11),
    ]
    for y, x0, x1 in spans:
        _fill(im, x0, y, x1, y + 1, st_out)

    # Inner carved timber bezel
    inner = [
        (3, 5, 11),
        (4, 4, 12),
        (5, 3, 13),
        (6, 3, 13),
        (7, 3, 13),
        (8, 3, 13),
        (9, 3, 13),
        (10, 4, 12),
        (11, 5, 11),
    ]
    for y, x0, x1 in inner:
        _fill(im, x0, y, x1, y + 1, dw_out)

    # Warm tea-room glow panes inside the circle
    glow = [
        (4, 6, 10),
        (5, 4, 12),
        (6, 4, 12),
        (7, 4, 12),
        (8, 4, 12),
        (9, 4, 12),
        (10, 6, 10),
    ]
    for y, x0, x1 in glow:
        _fill(im, x0, y, x1, y + 1, cr_md if y < 8 else yl_md)
    _fill(im, 6, 5, 10, 7, cr_hi)
    _fill(im, 6, 9, 10, 10, or_lo)

    # Delicate Jiangnan diamond + cross wooden latticework
    _fill(im, 7, 4, 9, 11, dw_out)
    _fill(im, 4, 7, 12, 8, dw_out)
    _set(im, 7, 5, cd_hi)
    _set(im, 7, 9, wd_md)
    _set(im, 5, 7, cd_hi)
    _set(im, 10, 7, wd_md)
    for dx, dy in ((6, 5), (9, 5), (5, 6), (10, 6), (5, 8), (10, 8), (6, 9), (9, 9)):
        _set(im, dx, dy, wd_md)

    # Top-left stone bevel highlight & bottom stone drip sill
    _fill(im, 5, 2, 10, 3, st_hi)
    _fill(im, 3, 13, 13, 14, st_hi)
    _fill(im, 4, 14, 12, 15, st_md)
    return im


def make_m030_door_canal_timber_2x1() -> Image.Image:
    """32x16 Jiangnan darkwood plank folding door (`江南排门`) flush on bottom row."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    ib_dk = rc("ibushi", 1)
    ib_md = rc("ibushi", 3)
    ib_hi = rc("ibushi", 5)
    dw_out = rc("darkwood", 1)
    dw_md = rc("darkwood", 3)
    wd_md = rc("wood", 3)
    cd_hi = rc("cedar", 4)
    cr_hi = rc("cream", 5)
    yl_md = rc("yellow", 4)
    yl_hi = rc("yellow", 5)
    st_lo = rc("stone", 1)
    st_md = rc("stone", 3)
    st_hi = rc("stone", 5)

    # Slim black-tile mini-eave lintel (y=0..3)
    _fill(im, 0, 0, 32, 3, ib_dk)
    _fill(im, 1, 0, 31, 1, ib_hi)
    _fill(im, 1, 1, 31, 2, ib_md)
    for rx in range(2, 30, 4):
        _set(im, rx, 1, ib_hi)

    # Outer carved timber door frame (x=2..30, y=3..14)
    _fill(im, 2, 3, 30, 15, dw_out)
    _fill(im, 3, 4, 29, 14, wd_md)

    # 4 folding wooden plank leaves (`排门`) with warm upper lattice transoms
    leaves = [(4, 9), (10, 15), (17, 22), (23, 28)]
    for lx0, lx1 in leaves:
        # Upper warm lattice glass/paper transom (y=4..8)
        _fill(im, lx0, 4, lx1, 8, yl_md)
        _fill(im, lx0 + 1, 5, lx1 - 1, 7, cr_hi)
        _set(im, (lx0 + lx1) // 2, 4, dw_out)
        _set(im, (lx0 + lx1) // 2, 6, dw_out)
        _fill(im, lx0, 6, lx1, 7, dw_md)
        # Lower solid darkwood vertical plank wainscot (y=8..14)
        _fill(im, lx0, 8, lx1, 14, dw_md)
        _fill(im, lx0, 8, lx0 + 1, 14, cd_hi)
        _fill(im, lx0 + 1, 9, lx1 - 1, 13, wd_md)
        _fill(im, lx0, 13, lx1, 14, dw_out)

    # Center meeting stile + twin brass door pull rings
    _fill(im, 15, 3, 17, 14, dw_out)
    _set(im, 14, 10, yl_hi)
    _set(im, 17, 10, yl_hi)
    _set(im, 14, 11, yl_md)
    _set(im, 17, 11, yl_md)

    # Flush Jiangnan bluestone (`青石板`) threshold step (y=14..16)
    _fill(im, 1, 14, 31, 15, st_hi)
    _fill(im, 1, 15, 31, 16, st_md)
    _set(im, 1, 15, st_lo)
    _set(im, 30, 15, st_lo)
    return im


def make_m030_sign_rural_banner_2x1() -> Image.Image:
    """32x16 Chinese canal/rural indigo-and-gold horizontal plaque (`江南老字号招牌`)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    dw_out = rc("darkwood", 1)
    wd_md = rc("wood", 3)
    cd_hi = rc("cedar", 4)
    nv_dk = rc("navy", 1)
    nv_md = rc("navy", 2)
    nv_hi = rc("navy", 3)
    red_md = rc("red", 3)
    yl_md = rc("yellow", 4)
    cr_hi = rc("cream", 6)

    # Top mounting brackets
    _fill(im, 6, 1, 8, 4, dw_out)
    _fill(im, 24, 1, 26, 4, dw_out)

    # Carved wooden board surround (x=2..30, y=3..14)
    _fill(im, 2, 3, 30, 14, dw_out)
    _fill(im, 3, 4, 29, 13, wd_md)
    _fill(im, 3, 4, 29, 5, cd_hi)
    # Deep indigo signboard field
    _fill(im, 4, 5, 28, 12, nv_md)
    _fill(im, 4, 5, 28, 6, nv_hi)
    _fill(im, 4, 11, 28, 12, nv_dk)

    # Vermilion seal stamp on left + gold studs
    _fill(im, 5, 6, 7, 10, red_md)
    _set(im, 5, 6, yl_md)
    _set(im, 26, 6, yl_md)
    _set(im, 26, 10, yl_md)

    # 3 crisp Hanzi-rhythm calligraphy glyph blocks
    glyphs = [
        [(1, 0), (0, 1), (1, 1), (2, 1), (1, 2), (0, 3), (1, 3), (2, 3), (0, 4), (2, 4)],
        [(0, 0), (1, 0), (2, 0), (0, 1), (2, 1), (0, 2), (1, 2), (2, 2), (1, 3), (0, 4), (1, 4), (2, 4)],
        [(0, 0), (2, 0), (0, 1), (1, 1), (2, 1), (1, 2), (0, 3), (1, 3), (2, 3), (1, 4)],
    ]
    for idx, pts in enumerate(glyphs):
        gx = 9 + idx * 6
        for dx, dy in pts:
            _set(im, gx + dx, 6 + dy, cr_hi if dy < 3 else yl_md)

    # Bottom bevel shadow
    _fill(im, 3, 13, 29, 14, dw_out)
    return im


def make_m030_prop_kiln_chimney_1x2() -> Image.Image:
    """16x32 grounded rural kiln / factory brick smokestack (`砖窑·厂房烟囱`)."""
    im = Image.new("RGBA", (16, 32), TRANSPARENT)
    bk_out = rc("brick", 1)
    bk_lo = rc("brick", 2)
    bk_md = rc("brick", 4)
    bk_hi = rc("brick", 5)
    st_out = rc("stone", 1)
    st_md = rc("stone", 3)
    st_hi = rc("stone", 5)
    rd_md = rc("red", 3)
    rd_hi = rc("red", 4)
    w_md = rc("white", 4)
    w_hi = rc("white", 6)
    flue = rc("asphalt", 1)

    # 1. Crown rim & dark flue interior (y=2..5)
    _fill(im, 4, 2, 12, 5, st_out)
    _fill(im, 5, 2, 11, 3, st_hi)
    _fill(im, 6, 3, 10, 4, flue)
    _fill(im, 5, 4, 11, 5, st_md)

    # 2. Tapered cylindrical brick-and-stripe shaft (y=5..23)
    for y in range(5, 23):
        x0 = 5 if y < 14 else 4
        x1 = 11 if y < 14 else 12
        _fill(im, x0, y, x1, y + 1, st_out)
        for x in range(x0 + 1, x1 - 1):
            if 6 <= y <= 8:
                col = w_hi if x < 8 else w_md
            elif 9 <= y <= 11:
                col = rd_hi if x < 8 else rd_md
            else:
                if x <= x0 + 2:
                    col = bk_hi if (x + y) % 3 != 0 else bk_md
                elif x >= x1 - 2:
                    col = bk_lo
                else:
                    col = bk_md if (x + y) % 2 == 0 else bk_lo
            _set(im, x, y, col)

    # 3. Grounded square brick kiln base plinth (y=23..32)
    _fill(im, 2, 23, 14, 25, st_out)
    _fill(im, 3, 23, 13, 24, st_hi)
    _fill(im, 3, 24, 13, 25, st_md)
    _fill(im, 2, 25, 14, 32, bk_out)
    for y in range(25, 31):
        for x in range(3, 13):
            if y in (27, 29) and (x + y) % 4 == 0:
                _set(im, x, y, bk_out)
            elif x <= 6:
                _set(im, x, y, bk_hi if (x + y) % 2 == 0 else bk_md)
            elif x >= 11:
                _set(im, x, y, bk_lo)
            else:
                _set(im, x, y, bk_md)
    _fill(im, 2, 31, 14, 32, st_out)
    return im


def build_bespoke_parts() -> None:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    builders = {
        "m030_prop_matouqiang_l_1x2": make_m030_prop_matouqiang_l_1x2,
        "m030_prop_matouqiang_r_1x2": make_m030_prop_matouqiang_r_1x2,
        "m030_win_jiangnan_moon_1x1": make_m030_win_jiangnan_moon_1x1,
        "m030_door_canal_timber_2x1": make_m030_door_canal_timber_2x1,
        "m030_sign_rural_banner_2x1": make_m030_sign_rural_banner_2x1,
        "m030_prop_kiln_chimney_1x2": make_m030_prop_kiln_chimney_1x2,
    }
    for pid, fn in builders.items():
        save_modern_part(fn(), PARTS_DIR / f"{pid}.png", check_dark0=True)


# ---------------------------------------------------------------------------
# Stamp Macro Helpers
# ---------------------------------------------------------------------------

def sloped_roof(x: int, y: int, w: int, rows: int = 3, prefix: str = "cn_roof_grey") -> list[dict[str, Any]]:
    """Emit >=2 rows of 3/4 sloped roof (ridge + 0..N slopes + eave)."""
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


def flat_deck(x: int, y: int, w: int, h: int, prefix: str = "cn_deck_conc") -> dict[str, Any]:
    """Emit >=2-row 9-slice parapet roof deck."""
    assert h >= 2 and w >= 2, "Deck must be >= 2x2"
    return {
        "macro": "deck_9slice", "x": x, "y": y, "w": w, "h": h,
        "nw": f"{prefix}_nw", "n": f"{prefix}_n", "ne": f"{prefix}_ne",
        "w_edge": f"{prefix}_w", "center": [f"{prefix}_cA", f"{prefix}_cB"], "e_edge": f"{prefix}_e",
        "sw": f"{prefix}_sw", "s": f"{prefix}_s", "se": f"{prefix}_se",
    }


def wall_block(x: int, y0: int, y1: int, w: int, prefix: str = "gl_wall_civic_white", *, has_gf: bool = True) -> list[dict[str, Any]]:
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
# 20 Distinct Jiangnan Water-Town & Chinese Rural/Suburban/Industrial Buildings
# ---------------------------------------------------------------------------

def build_20_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Whitewall black-tile Jiangnan canal house (5x6)
    buildings.append({
        "id": "m030_jiangnan_canal_house",
        "nameKo": "강남 백벽 흑와 수향 가옥",
        "nameEn": "Jiangnan Whitewall Black-Tile Canal House",
        "category": "residential",
        "style": "cn-jiangnan",
        "interior": "house",
        "width": 5,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
        "tags": ["jiangnan", "wuzhen", "zhouzhuang", "canal-house", "whitewall", "강남수향", "우전", "백벽흑와", "운하가옥"],
        "stamps": [
            *sloped_roof(0, 0, 5, rows=3, prefix="cn_roof_grey"),
            *wall_block(0, 3, 5, 5, "gl_wall_civic_white"),
            st("m030_prop_matouqiang_l_1x2", 0, 0),
            st("m030_prop_matouqiang_r_1x2", 4, 0),
            st("cn_win_lattice", 1, 3),
            st("m030_win_jiangnan_moon_1x1", 2, 3),
            st("cn_win_lattice", 3, 3),
            st("cn_prop_lanterns_2x1", 1, 4),
            st("cn_win_casement_lit", 3, 4),
            st("m030_door_canal_timber_2x1", 1, 5),
            st("cn_win_lattice", 3, 5),
        ],
    })

    # 2. Water-town boutique inn (10x7)
    buildings.append({
        "id": "m030_watertown_boutique_inn",
        "nameKo": "우전 수향 부티크 객잔",
        "nameEn": "Water-Town Boutique Canal Inn",
        "category": "hospitality",
        "style": "cn-jiangnan",
        "interior": "inn",
        "width": 10,
        "height": 7,
        "doorEvents": [{"x": 2, "y": 6, "w": 2, "h": 1}],
        "tags": ["jiangnan", "water-town", "boutique-inn", "hotel", "wuzhen", "수향객잔", "부티크호텔", "우전민박"],
        "stamps": [
            # Lower east canal-side tearoom wing (cols 6..9, rows 2..6) stamped first
            *sloped_roof(6, 2, 4, rows=2, prefix="cn_roof_grey"),
            *wall_block(6, 4, 6, 4, "cn_wall_tonglau"),
            # Main 2F whitewall inn hall (cols 0..6, rows 0..6)
            *sloped_roof(0, 0, 7, rows=3, prefix="cn_roof_grey"),
            *wall_block(0, 3, 6, 7, "gl_wall_civic_white"),
            st("m030_prop_matouqiang_l_1x2", 0, 0),
            st("m030_prop_matouqiang_r_1x2", 6, 0),
            st("m030_prop_matouqiang_r_1x2", 9, 2),
            st("m030_sign_rural_banner_2x1", 2, 3),
            st("cn_win_lattice", 1, 3),
            st("cn_win_lattice", 5, 3),
            st("m030_win_jiangnan_moon_1x1", 1, 4),
            st("cn_win_casement_lit", 3, 4),
            st("cn_win_casement_lit", 5, 4),
            st("cn_win_lattice", 7, 4),
            st("m030_win_jiangnan_moon_1x1", 8, 4),
            st("cn_prop_lanterns_2x1", 2, 5),
            st("cn_prop_lanterns_2x1", 7, 5),
            st("m030_door_canal_timber_2x1", 2, 6),
            st("cn_win_shop_2x1", 7, 6),
            st("cn_prop_arcade_col_1x1", 0, 6),
            st("cn_prop_arcade_col_1x1", 5, 6),
        ],
    })

    # 3. Stepped horse-head wall merchant house (11x8)
    buildings.append({
        "id": "m030_matouqiang_merchant_house",
        "nameKo": "휘파 마두벽 상인 대저택",
        "nameEn": "Stepped Horse-Head Wall Merchant House",
        "category": "commercial",
        "style": "cn-jiangnan",
        "interior": "mansion",
        "width": 11,
        "height": 8,
        "doorEvents": [{"x": 4, "y": 7, "w": 2, "h": 1}],
        "tags": ["matouqiang", "huizhou", "merchant-house", "jiangnan", "마두벽", "휘파건축", "상인저택", "수향고택"],
        "stamps": [
            # Flanking left & right stepped wings (rows 2..7) stamped first
            *sloped_roof(0, 2, 4, rows=2, prefix="cn_roof_grey"),
            *wall_block(0, 4, 6, 4, "gl_wall_civic_white", has_gf=False),
            *wall_block(0, 7, 7, 4, "cn_wall_hutong", has_gf=True),
            *sloped_roof(7, 2, 4, rows=2, prefix="cn_roof_grey"),
            *wall_block(7, 4, 6, 4, "gl_wall_civic_white", has_gf=False),
            *wall_block(7, 7, 7, 4, "cn_wall_hutong", has_gf=True),
            # Elevated central merchant hall (cols 2..8, rows 0..7)
            *sloped_roof(2, 0, 7, rows=3, prefix="cn_roof_grey"),
            *wall_block(2, 3, 6, 7, "gl_wall_civic_white", has_gf=False),
            *wall_block(2, 7, 7, 7, "cn_wall_hutong", has_gf=True),
            # Iconic double-tiered horse-head stepped gables
            st("m030_prop_matouqiang_l_1x2", 2, 0),
            st("m030_prop_matouqiang_r_1x2", 8, 0),
            st("m030_prop_matouqiang_l_1x2", 0, 2),
            st("m030_prop_matouqiang_r_1x2", 10, 2),
            st("cn_sign_gold_red_2x1", 4, 3),
            st("cn_win_lattice", 3, 4),
            st("m030_win_jiangnan_moon_1x1", 5, 4),
            st("cn_win_lattice", 7, 4),
            st("cn_win_lattice", 1, 5),
            st("cn_win_lattice", 9, 5),
            st("cn_win_casement_lit", 3, 5),
            st("cn_win_casement_lit", 7, 5),
            st("cn_prop_lanterns_2x1", 4, 6),
            st("cn_door_shikumen_2x1", 4, 7),
            st("m030_win_jiangnan_moon_1x1", 1, 7),
            st("m030_win_jiangnan_moon_1x1", 9, 7),
        ],
    })

    # 4. Modern rural 3F concrete farmhouse with solar heater (7x8)
    buildings.append({
        "id": "m030_rural_3f_farmhouse",
        "nameKo": "중국 농촌 3층 태양열 양옥",
        "nameEn": "Modern Rural 3F Concrete Farmhouse with Solar Heater",
        "category": "residential",
        "style": "cn-rural-modern",
        "interior": "house",
        "width": 7,
        "height": 8,
        "doorEvents": [{"x": 2, "y": 7, "w": 2, "h": 1}],
        "tags": ["rural", "farmhouse", "solar-heater", "3f", "concrete", "농촌주택", "자건방", "태양열온수기", "중국시골"],
        "stamps": [
            flat_deck(0, 0, 7, 2, "cn_deck_conc"),
            *wall_block(0, 2, 7, 7, "cn_wall_xiaoqu"),
            # Solar water heater + rooftop water tank + satellite dish grounded on solid deck
            st("cn_prop_solar_2x1", 1, 0),
            st("cn_prop_tank", 4, 0),
            st("cn_prop_sat_dish", 5, 1),
            # 3F & 2F typical rural balconies and casements
            st("cn_win_balc", 1, 2),
            st("cn_win_casement_lit", 3, 2),
            st("cn_win_balc", 5, 2),
            st("cn_win_casement", 1, 4),
            st("cn_win_balc", 3, 4),
            st("cn_win_casement_lit", 5, 4),
            st("cn_prop_hvac", 1, 5),
            st("cn_awning_teal_2x1", 2, 6),
            st("cn_door_crimson_2x1", 2, 7),
            st("cn_win_casement", 5, 7),
        ],
    })

    # 5. Village cooperative store (8x6)
    buildings.append({
        "id": "m030_village_coop_store",
        "nameKo": "농촌 공소사 마을 상점",
        "nameEn": "Village Cooperative General Store",
        "category": "commercial",
        "style": "cn-rural-modern",
        "interior": "shop",
        "width": 8,
        "height": 6,
        "doorEvents": [
            {"x": 1, "y": 5, "w": 2, "h": 1},
            {"x": 5, "y": 5, "w": 2, "h": 1},
        ],
        "tags": ["cooperative", "village-store", "gongxiaoshe", "rural-shop", "공소사", "마을상점", "농촌잡화점"],
        "stamps": [
            *sloped_roof(0, 0, 8, rows=2, prefix="cn_roof_crimson"),
            *wall_block(0, 2, 5, 8, "cn_wall_tonglau"),
            st("cn_prop_sat_dish", 6, 0),
            st("m030_sign_rural_banner_2x1", 1, 2),
            st("cn_sign_gold_red_2x1", 5, 2),
            st("cn_win_casement_lit", 3, 2),
            st("cn_win_casement", 4, 2),
            st("cn_awning_red_2x1", 1, 4),
            st("cn_awning_teal_2x1", 5, 4),
            st("cn_win_casement_lit", 3, 3),
            st("cn_win_casement", 4, 3),
            st("cn_door_shop_2x1", 1, 5),
            st("cn_door_shutter_2x1", 5, 5),
            st("cn_prop_hvac", 7, 3),
        ],
    })

    # 6. Tea plantation processing house (10x7)
    buildings.append({
        "id": "m030_tea_processing_house",
        "nameKo": "강남 차밭 제다·덖음 공방",
        "nameEn": "Tea Plantation Processing House",
        "category": "industrial",
        "style": "cn-jiangnan",
        "interior": "workshop",
        "width": 10,
        "height": 7,
        "doorEvents": [
            {"x": 2, "y": 6, "w": 2, "h": 1},
            {"x": 7, "y": 6, "w": 2, "h": 1},
        ],
        "tags": ["tea", "tea-factory", "plantation", "longjing", "workshop", "차공장", "제다공방", "용정차", "녹차공방"],
        "stamps": [
            # Right sun-drying terrace wing (cols 6..9, rows 2..6) stamped first
            flat_deck(6, 2, 4, 2, "cn_deck_tile"),
            *wall_block(6, 4, 6, 4, "cn_wall_hutong"),
            # Main roasting hall (cols 0..6, rows 0..6)
            *sloped_roof(0, 0, 7, rows=3, prefix="cn_roof_grey"),
            *wall_block(0, 3, 5, 7, "gl_wall_civic_white", has_gf=False),
            *wall_block(0, 6, 6, 7, "cn_wall_hutong", has_gf=True),
            # Grounded kiln flue chimney on solid roof rows 0..1 + horse-head left gable
            st("m030_prop_matouqiang_l_1x2", 0, 0),
            st("m030_prop_kiln_chimney_1x2", 5, 0),
            st("cn_prop_hvac", 8, 2),
            st("m030_sign_rural_banner_2x1", 2, 3),
            st("cn_win_lattice", 1, 4),
            st("gl_win_factory_2x1", 3, 4),
            st("gl_win_factory_2x1", 7, 4),
            st("m030_door_canal_timber_2x1", 2, 6),
            st("gl_door_loading_2x1", 7, 6),
            st("cn_prop_lanterns_2x1", 2, 5),
        ],
    })

    # 7. Bamboo & silk craft workshop (8x6)
    buildings.append({
        "id": "m030_bamboo_silk_workshop",
        "nameKo": "강남 비단·대나무 공예 공방",
        "nameEn": "Bamboo & Silk Craft Workshop",
        "category": "commercial",
        "style": "cn-jiangnan",
        "interior": "workshop",
        "width": 8,
        "height": 6,
        "doorEvents": [{"x": 3, "y": 5, "w": 2, "h": 1}],
        "tags": ["silk", "bamboo", "craft", "workshop", "jiangnan", "비단공방", "대나무공예", "수향공방"],
        "stamps": [
            *sloped_roof(0, 0, 8, rows=3, prefix="cn_roof_grey"),
            *wall_block(0, 3, 5, 8, "cn_wall_tonglau"),
            st("m030_prop_matouqiang_l_1x2", 0, 0),
            st("m030_prop_matouqiang_r_1x2", 7, 0),
            st("m030_sign_rural_banner_2x1", 3, 3),
            st("m030_win_jiangnan_moon_1x1", 1, 3),
            st("m030_win_jiangnan_moon_1x1", 6, 3),
            st("cn_awning_teal_2x1", 1, 4),
            st("cn_awning_teal_2x1", 5, 4),
            st("cn_win_shop_2x1", 1, 5),
            st("cn_win_shop_2x1", 5, 5),
            st("m030_door_canal_timber_2x1", 3, 5),
            st("cn_prop_lanterns_2x1", 3, 4),
        ],
    })

    # 8. Rural township clinic (9x7)
    buildings.append({
        "id": "m030_township_clinic",
        "nameKo": "향진 위생원 농촌 보건소",
        "nameEn": "Rural Township Health Clinic",
        "category": "civic",
        "style": "cn-rural-modern",
        "interior": "hospital",
        "width": 9,
        "height": 7,
        "doorEvents": [{"x": 3, "y": 6, "w": 2, "h": 1}],
        "tags": ["clinic", "hospital", "township", "health-center", "rural", "향진위생원", "농촌보건소", "의원"],
        "stamps": [
            flat_deck(0, 0, 9, 2, "cn_deck_conc"),
            *wall_block(0, 2, 6, 9, "cn_wall_xiaoqu"),
            # Solar hot water + HVAC grounded on solid roof deck
            st("cn_prop_solar_2x1", 1, 0),
            st("cn_prop_hvac", 6, 0),
            st("cn_prop_tank", 7, 0),
            # Clinic cross & civic signage
            st("gl_sign_hospital_1x1", 2, 2),
            st("gl_sign_civic_2x1", 4, 2),
            st("cn_win_ribbon", 1, 3),
            st("cn_win_ribbon", 2, 3),
            st("cn_win_ribbon", 3, 3),
            st("cn_win_ribbon", 5, 3),
            st("cn_win_ribbon", 6, 3),
            st("cn_win_ribbon", 7, 3),
            st("cn_win_casement_lit", 1, 4),
            st("cn_win_casement_lit", 7, 4),
            st("gl_awning_blue_2x1", 3, 5),
            st("gl_door_civic_2x1", 3, 6),
            st("cn_win_shop_2x1", 1, 6),
            st("cn_win_shop_2x1", 6, 6),
        ],
    })

    # 9. Suburban logistics warehouse (14x7)
    buildings.append({
        "id": "m030_suburban_logistics_hub",
        "nameKo": "교외 택배·물류 창고 허브",
        "nameEn": "Suburban Logistics & Express Warehouse",
        "category": "industrial",
        "style": "cn-industrial",
        "interior": "warehouse",
        "width": 14,
        "height": 7,
        "doorEvents": [
            {"x": 2, "y": 6, "w": 2, "h": 1},
            {"x": 6, "y": 6, "w": 2, "h": 1},
            {"x": 10, "y": 6, "w": 2, "h": 1},
        ],
        "tags": ["logistics", "warehouse", "delivery", "suburban", "cargo", "물류창고", "택배허브", "화물창고"],
        "stamps": [
            *sloped_roof(0, 0, 14, rows=3, prefix="gl_roof_teal"),
            *wall_block(0, 3, 6, 14, "gl_wall_industrial"),
            # Skylights & exhaust vents grounded squarely on solid sloped roof rows
            st("gl_prop_skylight_2x1", 2, 1),
            st("gl_prop_skylight_2x1", 6, 1),
            st("gl_prop_skylight_2x1", 10, 1),
            st("gl_prop_hvac", 1, 1),
            st("gl_prop_hvac", 12, 1),
            # High clerestory factory windows + hub signage
            st("gl_sign_civic_2x1", 6, 3),
            st("gl_win_factory_2x1", 1, 4),
            st("gl_win_factory_2x1", 4, 4),
            st("gl_win_factory_2x1", 8, 4),
            st("gl_win_factory_2x1", 11, 4),
            # 3 flush loading dock bays
            st("gl_door_loading_2x1", 2, 6),
            st("gl_door_loading_2x1", 6, 6),
            st("cn_door_shutter_2x1", 10, 6),
        ],
    })

    # 10. Light-industrial electronics factory (13x8)
    buildings.append({
        "id": "m030_electronics_factory",
        "nameKo": "경공업 전자 부품 조립 공장",
        "nameEn": "Light-Industrial Electronics Assembly Factory",
        "category": "industrial",
        "style": "cn-industrial",
        "interior": "factory",
        "width": 13,
        "height": 8,
        "doorEvents": [
            {"x": 2, "y": 7, "w": 2, "h": 1},
            {"x": 9, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["factory", "electronics", "light-industry", "manufacturing", "전자공장", "조립공장", "경공업"],
        "stamps": [
            flat_deck(0, 0, 13, 2, "gl_deck_conc"),
            # Left production floor (cols 0..7) + right glass office wing (cols 8..12)
            *wall_block(0, 2, 7, 8, "gl_wall_panelka"),
            *wall_block(8, 2, 7, 5, "cn_wall_glass"),
            # Rooftop industrial chillers, solar panels & HVAC grounded on solid 2-row deck
            st("gl_prop_cooling_tower_2x2", 1, 0),
            st("gl_prop_solar_2x1", 4, 0),
            st("gl_prop_solar_2x1", 7, 0),
            st("gl_prop_hvac", 10, 0),
            st("gl_prop_hvac", 11, 0),
            # Production windows & office curtain ribbons
            st("gl_sign_civic_2x1", 9, 2),
            st("gl_win_factory_2x1", 1, 3),
            st("gl_win_factory_2x1", 4, 3),
            st("cn_win_ribbon", 9, 3),
            st("cn_win_ribbon", 10, 3),
            st("cn_win_ribbon", 11, 3),
            st("gl_win_factory_2x1", 1, 5),
            st("gl_win_factory_2x1", 4, 5),
            st("cn_win_ribbon", 9, 5),
            st("cn_win_ribbon", 10, 5),
            st("cn_win_ribbon", 11, 5),
            # Freight loading bay + main staff lobby entrance
            st("gl_door_loading_2x1", 2, 7),
            st("gl_door_terminal_2x1", 9, 7),
        ],
    })

    # 11. Textile mill building (12x8)
    buildings.append({
        "id": "m030_textile_mill",
        "nameKo": "강남 적벽돌 방직 공장",
        "nameEn": "Heritage Brick Textile Mill Building",
        "category": "industrial",
        "style": "cn-industrial",
        "interior": "factory",
        "width": 12,
        "height": 8,
        "doorEvents": [
            {"x": 2, "y": 7, "w": 2, "h": 1},
            {"x": 8, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["textile", "mill", "brick-factory", "weaving", "industrial", "방직공장", "직물공장", "벽돌공장"],
        "stamps": [
            *sloped_roof(0, 0, 12, rows=3, prefix="gl_roof_steel"),
            *wall_block(0, 3, 7, 12, "cn_wall_shikumen"),
            # Boiler smokestack + twin roof skylights grounded on solid 3-row roof
            st("m030_prop_kiln_chimney_1x2", 1, 0),
            st("gl_prop_skylight_2x1", 4, 1),
            st("gl_prop_skylight_2x1", 8, 1),
            st("m030_sign_rural_banner_2x1", 5, 3),
            # Arched upper mill windows & broad factory glazing
            st("cn_win_arched", 1, 4),
            st("cn_win_arched", 3, 4),
            st("cn_win_arched", 8, 4),
            st("cn_win_arched", 10, 4),
            st("gl_win_factory_2x1", 5, 4),
            st("gl_win_factory_2x1", 1, 5),
            st("gl_win_factory_2x1", 5, 5),
            st("gl_win_factory_2x1", 9, 5),
            st("gl_door_loading_2x1", 2, 7),
            st("cn_door_shutter_2x1", 8, 7),
        ],
    })

    # 12. Wholesale produce depot (11x6)
    buildings.append({
        "id": "m030_wholesale_produce_depot",
        "nameKo": "농산물 도매 집하장",
        "nameEn": "Wholesale Agricultural Produce Depot",
        "category": "commercial",
        "style": "cn-rural-modern",
        "interior": "market",
        "width": 11,
        "height": 6,
        "doorEvents": [
            {"x": 1, "y": 5, "w": 2, "h": 1},
            {"x": 4, "y": 5, "w": 2, "h": 1},
            {"x": 8, "y": 5, "w": 2, "h": 1},
        ],
        "tags": ["wholesale", "produce", "agriculture", "market-depot", "농산물도매", "집하장", "청과도매"],
        "stamps": [
            *sloped_roof(0, 0, 11, rows=2, prefix="gl_roof_teal"),
            *wall_block(0, 2, 5, 11, "gl_wall_industrial"),
            # Cold-storage HVAC condensers grounded on solid roof
            st("cn_prop_hvac", 2, 0),
            st("cn_prop_hvac", 8, 0),
            st("m030_sign_rural_banner_2x1", 4, 2),
            st("cn_win_casement", 1, 2),
            st("cn_win_casement", 9, 2),
            st("cn_awning_teal_2x1", 1, 4),
            st("cn_awning_red_2x1", 4, 4),
            st("cn_awning_teal_2x1", 8, 4),
            st("cn_door_shutter_2x1", 1, 5),
            st("cn_door_shutter_2x1", 4, 5),
            st("gl_door_loading_2x1", 8, 5),
        ],
    })

    # 13. Brick kiln workshop (9x7)
    buildings.append({
        "id": "m030_brick_kiln_workshop",
        "nameKo": "농촌 벽돌·도기 가마 공방",
        "nameEn": "Rural Brick & Ceramic Kiln Workshop",
        "category": "industrial",
        "style": "cn-rural-modern",
        "interior": "workshop",
        "width": 9,
        "height": 7,
        "doorEvents": [
            {"x": 2, "y": 6, "w": 2, "h": 1},
            {"x": 6, "y": 6, "w": 1, "h": 1},
        ],
        "tags": ["kiln", "brick", "pottery", "chimney", "workshop", "벽돌가마", "도기가마", "가마공방"],
        "stamps": [
            *sloped_roof(0, 0, 9, rows=3, prefix="cn_roof_crimson"),
            *wall_block(0, 3, 6, 9, "cn_wall_shikumen"),
            # Twin grounded brick kiln chimneys sitting solidly on rows 0..1 of 3-row roof
            st("m030_prop_kiln_chimney_1x2", 2, 0),
            st("m030_prop_kiln_chimney_1x2", 6, 0),
            st("cn_win_arched", 1, 4),
            st("cn_win_arched", 4, 4),
            st("gl_win_factory_2x1", 6, 4),
            st("gl_door_loading_2x1", 2, 6),
            st("cn_door_apt_1x1", 6, 6),
            st("cn_prop_lanterns_2x1", 2, 5),
        ],
    })

    # 14. Rural bus station (11x6)
    buildings.append({
        "id": "m030_rural_bus_station",
        "nameKo": "향진 시외 버스 터미널",
        "nameEn": "Rural Township Bus Station",
        "category": "transit",
        "style": "cn-rural-modern",
        "interior": "station",
        "width": 11,
        "height": 6,
        "doorEvents": [
            {"x": 2, "y": 5, "w": 2, "h": 1},
            {"x": 7, "y": 5, "w": 2, "h": 1},
        ],
        "tags": ["bus-station", "terminal", "transit", "township", "rural", "시외버스터미널", "향진역", "버스정류장"],
        "stamps": [
            # Right boarding shelter bay (cols 6..10, rows 1..5) stamped first
            *sloped_roof(6, 1, 5, rows=2, prefix="gl_roof_teal"),
            *wall_block(6, 3, 5, 5, "cn_wall_xiaoqu"),
            # Left main ticket hall (cols 0..6, rows 0..5)
            flat_deck(0, 0, 7, 2, "cn_deck_conc"),
            *wall_block(0, 2, 5, 7, "cn_wall_xiaoqu"),
            # Antenna & HVAC grounded on solid roof deck
            st("gl_prop_antenna", 1, 0),
            st("cn_prop_hvac", 4, 0),
            st("gl_sign_civic_2x1", 2, 2),
            st("cn_win_ribbon", 1, 3),
            st("cn_win_ribbon", 2, 3),
            st("cn_win_ribbon", 3, 3),
            st("cn_win_ribbon", 4, 3),
            st("cn_win_ribbon", 5, 3),
            st("gl_win_shop_2x1", 7, 3),
            st("gl_door_terminal_2x1", 2, 5),
            st("gl_door_terminal_2x1", 7, 5),
            st("cn_prop_arcade_col_1x1", 6, 5),
            st("cn_prop_arcade_col_1x1", 10, 5),
        ],
    })

    # 15. Ferry pier waiting house (7x5)
    buildings.append({
        "id": "m030_ferry_pier_house",
        "nameKo": "수향 나루터 여객 대합실",
        "nameEn": "Canal Ferry Pier Waiting House",
        "category": "transit",
        "style": "cn-jiangnan",
        "interior": "station",
        "width": 7,
        "height": 5,
        "doorEvents": [{"x": 2, "y": 4, "w": 2, "h": 1}],
        "tags": ["ferry", "pier", "water-bus", "canal", "waiting-house", "나루터", "여객대합실", "수상버스"],
        "stamps": [
            *sloped_roof(0, 0, 7, rows=2, prefix="cn_roof_grey"),
            *wall_block(0, 2, 4, 7, "gl_wall_civic_white"),
            st("m030_prop_matouqiang_l_1x2", 0, 0),
            st("m030_prop_matouqiang_r_1x2", 6, 0),
            st("m030_sign_rural_banner_2x1", 2, 2),
            st("cn_win_lattice", 1, 3),
            st("m030_win_jiangnan_moon_1x1", 5, 3),
            st("cn_prop_lanterns_2x1", 2, 3),
            st("gl_door_terminal_2x1", 2, 4),
            st("cn_prop_arcade_col_1x1", 0, 4),
            st("cn_prop_arcade_col_1x1", 6, 4),
        ],
    })

    # 16. Eco-resort canal villa (10x7)
    buildings.append({
        "id": "m030_eco_canal_villa",
        "nameKo": "강남 에코 리조트 수변 빌라",
        "nameEn": "Jiangnan Eco-Resort Canal Villa",
        "category": "hospitality",
        "style": "cn-jiangnan-modern",
        "interior": "resort",
        "width": 10,
        "height": 7,
        "doorEvents": [
            {"x": 2, "y": 6, "w": 2, "h": 1},
            {"x": 7, "y": 6, "w": 2, "h": 1},
        ],
        "tags": ["eco-resort", "villa", "canal", "boutique", "garden-roof", "에코리조트", "수변빌라", "강남풀빌라"],
        "stamps": [
            # Right modern rooftop-garden glass lounge wing (cols 5..9, rows 2..6) stamped first
            flat_deck(5, 2, 5, 2, "cn_deck_garden"),
            *wall_block(5, 4, 6, 5, "cn_wall_glass"),
            # Left renovated Jiangnan whitewall pitched villa (cols 0..5, rows 0..6)
            *sloped_roof(0, 0, 6, rows=3, prefix="cn_roof_grey"),
            *wall_block(0, 3, 6, 6, "gl_wall_civic_white"),
            # Horse-head left gable + solar hot water grounded on garden deck
            st("m030_prop_matouqiang_l_1x2", 0, 0),
            st("cn_prop_solar_2x1", 7, 2),
            st("m030_win_jiangnan_moon_1x1", 2, 3),
            st("cn_win_lattice", 4, 3),
            st("cn_win_casement_lit", 1, 4),
            st("cn_win_casement_lit", 4, 4),
            st("cn_win_ribbon", 6, 4),
            st("cn_win_ribbon", 7, 4),
            st("cn_win_ribbon", 8, 4),
            st("cn_prop_lanterns_2x1", 2, 5),
            st("m030_door_canal_timber_2x1", 2, 6),
            st("cn_door_shop_2x1", 7, 6),
        ],
    })

    # 17. Artisan winery & soy-sauce house (9x7)
    buildings.append({
        "id": "m030_winery_soysauce_house",
        "nameKo": "소흥 황주·전통 간장 양조장",
        "nameEn": "Artisan Huangjiu Winery & Soy-Sauce House",
        "category": "commercial",
        "style": "cn-jiangnan",
        "interior": "brewery",
        "width": 9,
        "height": 7,
        "doorEvents": [
            {"x": 2, "y": 6, "w": 2, "h": 1},
            {"x": 6, "y": 6, "w": 2, "h": 1},
        ],
        "tags": ["winery", "soy-sauce", "brewery", "shaoxing", "artisan", "양조장", "황주", "전통간장", "장원"],
        "stamps": [
            *sloped_roof(0, 0, 9, rows=3, prefix="cn_roof_grey"),
            *wall_block(0, 3, 4, 9, "gl_wall_civic_white", has_gf=False),
            *wall_block(0, 5, 6, 9, "cn_wall_hutong", has_gf=True),
            st("m030_prop_matouqiang_l_1x2", 0, 0),
            st("m030_prop_matouqiang_r_1x2", 8, 0),
            st("cn_sign_gold_red_2x1", 2, 3),
            st("m030_sign_rural_banner_2x1", 5, 3),
            st("m030_win_jiangnan_moon_1x1", 1, 4),
            st("cn_win_lattice", 4, 4),
            st("m030_win_jiangnan_moon_1x1", 7, 4),
            st("cn_prop_lanterns_2x1", 2, 5),
            st("cn_win_casement_lit", 5, 5),
            st("m030_door_canal_timber_2x1", 2, 6),
            st("cn_door_shutter_2x1", 6, 6),
        ],
    })

    # 18. Village cultural hall (12x8)
    buildings.append({
        "id": "m030_village_cultural_hall",
        "nameKo": "농촌 문화 예당·마을 회관",
        "nameEn": "Village Cultural Hall & Heritage Auditorium",
        "category": "civic",
        "style": "cn-jiangnan-civic",
        "interior": "hall",
        "width": 12,
        "height": 8,
        "doorEvents": [
            {"x": 5, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["cultural-hall", "village-hall", "auditorium", "civic", "문화예당", "마을회관", "강당"],
        "stamps": [
            # Left & right lower gallery wings (rows 2..7) stamped first
            *sloped_roof(0, 2, 4, rows=2, prefix="cn_roof_grey"),
            *wall_block(0, 4, 7, 4, "gl_wall_civic_white"),
            *sloped_roof(8, 2, 4, rows=2, prefix="cn_roof_grey"),
            *wall_block(8, 4, 7, 4, "gl_wall_civic_white"),
            # Central grand glazed-gold ceremonial auditorium (cols 2..9, rows 0..7)
            *sloped_roof(2, 0, 8, rows=3, prefix="cn_roof_gold"),
            *wall_block(2, 3, 7, 8, "cn_wall_tonglau"),
            st("m030_prop_matouqiang_l_1x2", 0, 2),
            st("m030_prop_matouqiang_r_1x2", 11, 2),
            st("cn_sign_gold_red_2x1", 5, 3),
            st("cn_win_arched", 3, 4),
            st("cn_win_arched", 8, 4),
            st("cn_win_lattice", 1, 5),
            st("cn_win_lattice", 10, 5),
            st("cn_win_casement_lit", 3, 5),
            st("cn_win_casement_lit", 8, 5),
            st("cn_prop_lanterns_2x1", 5, 5),
            st("cn_door_crimson_2x1", 5, 7),
            st("cn_win_shop_2x1", 1, 7),
            st("cn_win_shop_2x1", 9, 7),
            st("cn_prop_arcade_col_1x1", 4, 7),
            st("cn_prop_arcade_col_1x1", 7, 7),
        ],
    })

    # 19. Roadside truck-stop diner (8x5)
    buildings.append({
        "id": "m030_truck_stop_diner",
        "nameKo": "국도변 화물차 기사 식당",
        "nameEn": "Roadside Highway Truck-Stop Diner",
        "category": "commercial",
        "style": "cn-rural-modern",
        "interior": "restaurant",
        "width": 8,
        "height": 5,
        "doorEvents": [{"x": 3, "y": 4, "w": 2, "h": 1}],
        "tags": ["diner", "truck-stop", "roadside", "highway", "canteen", "기사식당", "국도식당", "농가락"],
        "stamps": [
            flat_deck(0, 0, 8, 2, "cn_deck_tile"),
            *wall_block(0, 2, 4, 8, "cn_wall_tonglau"),
            # Solar water heater & sat dish grounded on 2-row deck
            st("cn_prop_solar_2x1", 1, 0),
            st("cn_prop_sat_dish", 6, 0),
            st("m030_sign_rural_banner_2x1", 3, 2),
            st("cn_sign_neon_hk_1x2", 7, 2),
            st("cn_awning_red_2x1", 1, 3),
            st("cn_awning_red_2x1", 5, 3),
            st("cn_win_casement_lit", 1, 2),
            st("cn_win_casement_lit", 5, 2),
            st("cn_win_shop_2x1", 1, 4),
            st("cn_door_shop_2x1", 3, 4),
            st("cn_win_shop_2x1", 5, 4),
        ],
    })

    # 20. Industrial park office block (13x10)
    buildings.append({
        "id": "m030_industrial_park_office",
        "nameKo": "산업단지 하이테크 관리 본부동",
        "nameEn": "Suburban Industrial Park Office Block",
        "category": "office",
        "style": "cn-industrial-modern",
        "interior": "office",
        "width": 13,
        "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 10, "y": 9, "w": 2, "h": 1},
        ],
        "tags": ["industrial-park", "office", "hq", "tech-park", "suburban", "산업단지", "관리본부", "오피스빌딩"],
        "stamps": [
            # Full-width 2-row steel roof deck (rows 0..1)
            flat_deck(0, 0, 13, 2, "gl_deck_steel"),
            # Left & right tiled concrete wing bays (cols 0..3, 9..12) + central glass core (cols 4..8)
            *wall_block(0, 2, 9, 4, "cn_wall_xiaoqu"),
            *wall_block(9, 2, 9, 4, "cn_wall_xiaoqu"),
            *wall_block(4, 2, 9, 5, "cn_wall_glass"),
            # Mechanical penthouse, solar array, HVAC & antenna grounded squarely on solid 2-row roof deck
            st("gl_prop_penthouse_2x2", 5, 0),
            st("gl_prop_solar_2x1", 1, 0),
            st("gl_prop_solar_2x1", 9, 0),
            st("gl_prop_hvac", 3, 0),
            st("gl_prop_antenna", 11, 0),
            # Corporate park sign + continuous modern ribbon window floors
            st("gl_sign_civic_2x1", 5, 2),
            *[st("cn_win_ribbon", x, 3) for x in (1, 2, 5, 6, 7, 10, 11)],
            *[st("cn_win_ribbon", x, 5) for x in (1, 2, 5, 6, 7, 10, 11)],
            *[st("cn_win_ribbon", x, 7) for x in (1, 2, 5, 6, 7, 10, 11)],
            # Ground-floor lobby glazing + twin bay-aligned entrances
            st("gl_door_civic_2x1", 1, 9),
            st("gl_win_shop_2x1", 4, 9),
            st("gl_win_shop_2x1", 7, 9),
            st("gl_door_terminal_2x1", 10, 9),
        ],
    })

    return buildings


def main() -> None:
    build_bespoke_parts()
    buildings = build_20_buildings()
    build_modern_pack(PACK_ID, PACK_CODE, REGION, PACK_TITLE, buildings)


if __name__ == "__main__":
    main()
