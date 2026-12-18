"""Pack `m020_kr_seongsu_hip` — 한국 성수·홍대·이태원·복합문화 20종 (Global Modern 2,000).

Generates 6 bespoke 16px modular parts (`m020_*`) into:
  tiledata/modern-city/global2000/packs/m020_kr_seongsu_hip/parts/
and compiles 20 distinct Seongsu / Hongdae / Itaewon trendy & lifestyle Korean
buildings via `build_modern_pack(...)` into:
  tiledata/modern-city/global2000/packs/m020_kr_seongsu_hip/

Strict guarantees:
  - Locked `fable-city.json` palette (pv=0, av=0, #000000=0px, pixelDiff=0)
  - >= 2 roof rows on every volume; grounded rooftop props only on solid roof cells
  - Zero floating 8-connected components; zero opening overlaps
  - Flush bottom-row `doorEvents` matching every entrance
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

PACK_ID = "m020_kr_seongsu_hip"
PACK_CODE = "m020"
REGION = "kr"
PACK_TITLE = "한국 성수·홍대·이태원·복합문화 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# 6 Bespoke Modular Parts (`m020_*`)
# ---------------------------------------------------------------------------

def make_m020_prop_rooftop_terrace_2x1() -> Image.Image:
    """32x16 3/4 rooftop timber deck pergola with warm string lights & café table."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    dw_out = rc("darkwood", 1)
    dw_mid = rc("darkwood", 3)
    wd_lo = rc("wood", 3)
    wd_mid = rc("wood", 4)
    wd_hi = rc("wood", 5)
    cd_mid = rc("cedar", 4)
    cd_hi = rc("cedar", 5)
    wh_hi = rc("white", 6)
    wh_mid = rc("white", 4)
    st_dk = rc("steel", 1)
    yl_hi = rc("yellow", 5)
    yl_mid = rc("yellow", 4)
    rd_mid = rc("red", 3)

    # Grounded timber terrace deck platform (x=1..31, y=7..15)
    _fill(im, 1, 14, 31, 16, dw_out)
    _fill(im, 2, 7, 30, 14, wd_mid)
    for py in range(8, 14, 2):
        _fill(im, 2, py, 30, py + 1, wd_lo)
    for px_x in range(4, 30, 5):
        _set(im, px_x, 9, wd_hi)
        _set(im, px_x + 2, 11, wd_hi)
    _fill(im, 2, 13, 30, 14, cd_mid)

    # Four darkwood pergola posts (left & right front/back)
    for px_x in (2, 28):
        _fill(im, px_x, 2, px_x + 2, 14, dw_out)
        _fill(im, px_x, 2, px_x + 1, 13, dw_mid)

    # Overhead cedar pergola cross-beams
    _fill(im, 1, 1, 31, 2, dw_out)
    _fill(im, 2, 2, 30, 3, cd_hi)
    _fill(im, 2, 3, 30, 4, wd_lo)
    for bx in (6, 11, 16, 21, 26):
        _fill(im, bx, 2, bx + 1, 5, cd_mid)

    # Warm café string-light garlands hanging beneath pergola beam
    _fill(im, 4, 4, 28, 5, st_dk)
    for lx, ly in ((6, 5), (10, 6), (14, 5), (18, 5), (22, 6), (26, 5)):
        _set(im, lx, ly, yl_hi)
        _set(im, lx, ly - 1, yl_mid)

    # Bistro table & two stools on deck (left-center & right-center)
    for tx in (9, 20):
        # Stools
        _fill(im, tx - 2, 10, tx, 13, dw_mid)
        _fill(im, tx - 2, 10, tx, 11, cd_hi)
        _fill(im, tx + 4, 10, tx + 6, 13, dw_mid)
        _fill(im, tx + 4, 10, tx + 6, 11, cd_hi)
        # Round bistro tabletop
        _fill(im, tx, 9, tx + 4, 12, wh_mid)
        _fill(im, tx + 1, 9, tx + 3, 10, wh_hi)
        _fill(im, tx + 1, 12, tx + 3, 14, st_dk)
    # Small café candle/drink accent on left table
    _set(im, 10, 10, rd_mid)
    _set(im, 21, 10, yl_mid)
    return im


def make_m020_sign_neon_hip_2x1() -> Image.Image:
    """32x16 Hongdae/Seongsu dark-steel marquee box with vibrant pink/teal/yellow neon."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("steel", 0)
    st_dk = rc("steel", 1)
    st_mid = rc("steel", 3)
    st_hi = rc("steel", 5)
    as_dk = rc("asphalt", 1)
    pk_hi = rc("pink", 5)
    pk_mid = rc("pink", 4)
    pk_lo = rc("pink", 2)
    tl_hi = rc("teal", 5)
    tl_mid = rc("teal", 4)
    yl_hi = rc("yellow", 5)

    # Cast drop shadow beneath sign box
    _fill(im, 2, 14, 30, 15, st_out)
    # Outer brushed steel sign frame
    _fill(im, 1, 2, 31, 14, st_out)
    _fill(im, 2, 2, 30, 3, st_hi)
    _fill(im, 2, 3, 30, 13, as_dk)
    _fill(im, 2, 13, 30, 14, st_mid)

    # Inner glowing neon border trim (pink left, teal right)
    _fill(im, 3, 4, 16, 5, pk_mid)
    _fill(im, 16, 4, 29, 5, tl_mid)
    _fill(im, 3, 11, 16, 12, tl_mid)
    _fill(im, 16, 11, 29, 12, pk_mid)

    # Stylized Hangul/graphic neon glyphs (bold, legible pixel rhythm)
    # Left pink emblem circle/box
    _fill(im, 4, 6, 8, 10, pk_lo)
    _fill(im, 5, 6, 7, 10, pk_hi)
    _set(im, 4, 7, pk_hi)
    _set(im, 7, 8, pk_hi)
    # Center neon lettering strokes
    _fill(im, 10, 6, 14, 7, yl_hi)
    _fill(im, 10, 8, 13, 9, yl_hi)
    _fill(im, 10, 6, 11, 10, yl_hi)
    _fill(im, 15, 6, 19, 7, pk_hi)
    _fill(im, 17, 6, 18, 10, pk_hi)
    _fill(im, 15, 9, 19, 10, pk_mid)
    # Right teal neon bars
    _fill(im, 21, 6, 24, 7, tl_hi)
    _fill(im, 21, 8, 24, 9, tl_hi)
    _fill(im, 23, 6, 24, 10, tl_hi)
    _fill(im, 26, 6, 28, 10, yl_hi)
    _set(im, 27, 7, as_dk)
    _set(im, 27, 8, as_dk)
    return im


def make_m020_prop_bath_chimney_1x2() -> Image.Image:
    """16x32 iconic Korean retro neighborhood bathhouse brick chimney (`목욕탕 굴뚝`)."""
    im = Image.new("RGBA", (16, 32), TRANSPARENT)
    br_out = rc("brick", 0)
    br_dk = rc("brick", 1)
    br_lo = rc("brick", 2)
    br_mid = rc("brick", 3)
    br_hi = rc("brick", 4)
    br_lt = rc("brick", 5)
    wh_hi = rc("white", 6)
    wh_mid = rc("white", 4)
    wh_lo = rc("white", 2)
    rd_mid = rc("red", 3)
    rd_hi = rc("red", 4)
    co_out = rc("concrete", 0)
    co_lo = rc("concrete", 2)
    co_mid = rc("concrete", 4)
    co_hi = rc("concrete", 5)
    as_dk = rc("asphalt", 0)
    as_mid = rc("asphalt", 2)

    # Heavy concrete base collar grounded on bottom of tile (y=25..31)
    _fill(im, 2, 26, 14, 31, co_out)
    _fill(im, 3, 25, 13, 30, co_mid)
    _fill(im, 3, 25, 6, 30, co_hi)
    _fill(im, 11, 25, 13, 30, co_lo)
    _fill(im, 2, 30, 14, 31, co_out)

    # Tapered brick smokestack shaft (y=5..25)
    for y in range(5, 26):
        # Taper smoothly from width 6 at top to width 10 at bottom
        if y < 11:
            x0, x1 = 5, 11
        elif y < 18:
            x0, x1 = 4, 12
        else:
            x0, x1 = 3, 13
        _set(im, x0 - 1, y, br_out)
        _set(im, x1, y, br_out)
        for x in range(x0, x1):
            rel = (x - x0) / max(1, (x1 - x0 - 1))
            # Iconic Korean bathhouse white/red warning bands at y=9..10 and y=15..16
            if y in (9, 10):
                col = wh_hi if rel < 0.35 else (wh_mid if rel < 0.75 else wh_lo)
            elif y in (11, 12):
                col = rd_hi if rel < 0.45 else rd_mid
            elif y in (16, 17):
                col = wh_hi if rel < 0.35 else (wh_mid if rel < 0.75 else wh_lo)
            else:
                # Brick masonry shading (top-left lit cylinder)
                mortar = (y % 2 == 0 and (x + (y // 2)) % 3 == 0)
                if rel < 0.28:
                    col = br_mid if mortar else br_lt
                elif rel < 0.65:
                    col = br_lo if mortar else br_hi
                else:
                    col = br_dk if mortar else br_lo
            _set(im, x, y, col)

    # 3/4 Top-down rim & dark soot flue opening (y=1..5)
    _fill(im, 4, 2, 12, 6, br_out)
    _fill(im, 5, 1, 11, 5, co_hi)
    _fill(im, 6, 2, 10, 4, as_dk)
    _set(im, 7, 3, as_mid)
    _fill(im, 5, 4, 11, 5, co_mid)
    return im


def make_m020_win_arch_cafe_2x1() -> Image.Image:
    """32x16 Seongsu industrial dark-steel arched double café/gallery loft window."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("steel", 0)
    st_dk = rc("steel", 1)
    st_mid = rc("steel", 3)
    st_hi = rc("steel", 5)
    gl_dk = rc("glass", 2)
    gl_mid = rc("glass", 4)
    gl_hi = rc("glass", 5)
    cr_hi = rc("cream", 5)
    cr_mid = rc("cream", 4)
    yl_mid = rc("yellow", 4)
    sn_hi = rc("stone", 5)
    sn_lo = rc("stone", 2)

    # Subtle bottom stone sill & drop shadow
    _fill(im, 1, 13, 31, 15, sn_hi)
    _fill(im, 1, 14, 31, 15, sn_lo)
    _fill(im, 2, 15, 30, 16, st_out)

    # Twin arched steel loft windows (left: x=2..15, right: x=17..30)
    for ax0 in (2, 17):
        ax1 = ax0 + 13
        # Arched outer steel frame
        _fill(im, ax0 + 3, 1, ax1 - 3, 2, st_out)
        _fill(im, ax0 + 1, 2, ax1 - 1, 4, st_out)
        _fill(im, ax0, 4, ax1, 13, st_out)
        # Inner steel highlight lip
        _fill(im, ax0 + 3, 2, ax1 - 3, 3, st_mid)
        _fill(im, ax0 + 1, 3, ax1 - 1, 13, st_dk)
        # Glass pane interior (upper cool reflection, lower warm sunlit café glow)
        _fill(im, ax0 + 3, 3, ax1 - 3, 5, gl_dk)
        _fill(im, ax0 + 2, 4, ax1 - 2, 8, gl_mid)
        _fill(im, ax0 + 2, 8, ax1 - 2, 12, cr_mid)
        _fill(im, ax0 + 3, 9, ax1 - 3, 12, cr_hi)
        # Warm pendant lamp dot inside café arch
        _set(im, ax0 + 6, 8, yl_mid)
        # Diagonal sky sheen in upper left glass
        _set(im, ax0 + 3, 5, gl_hi)
        _set(im, ax0 + 4, 4, gl_hi)
        # Slim industrial steel mullions (vertical center + horizontal transom)
        _fill(im, ax0 + 6, 3, ax0 + 7, 12, st_dk)
        _fill(im, ax0 + 2, 7, ax1 - 2, 8, st_dk)
        _set(im, ax0 + 6, 7, st_hi)
    return im


def make_m020_sign_cinema_marquee_3x1() -> Image.Image:
    """48x16 wide illuminated multiplex cinema / hypermarket / cultural complex marquee."""
    im = Image.new("RGBA", (48, 16), TRANSPARENT)
    nv_out = rc("navy", 0)
    nv_dk = rc("navy", 1)
    nv_mid = rc("navy", 3)
    st_hi = rc("steel", 5)
    st_mid = rc("steel", 3)
    rd_mid = rc("red", 3)
    rd_hi = rc("red", 4)
    cr_hi = rc("cream", 6)
    cr_mid = rc("cream", 5)
    yl_hi = rc("yellow", 5)
    yl_mid = rc("yellow", 4)

    # Outer architectural canopy box + underside shadow
    _fill(im, 1, 1, 47, 14, nv_out)
    _fill(im, 2, 14, 46, 15, nv_out)
    _fill(im, 2, 1, 46, 2, st_hi)
    # Bold red cinema/complex top fascia band
    _fill(im, 2, 2, 46, 5, rd_mid)
    _fill(im, 3, 2, 45, 3, rd_hi)
    # Bright cream marquee lightbox display
    _fill(im, 3, 6, 45, 12, cr_mid)
    _fill(im, 4, 6, 44, 11, cr_hi)
    # Crisp marquee letter-bar blocks across lightbox
    for bx in (6, 11, 16, 22, 27, 32, 38):
        _fill(im, bx, 7, bx + 3, 10, nv_dk)
        _set(im, bx + 1, 8, cr_hi)
    _fill(im, 19, 8, 21, 9, rd_mid)
    _fill(im, 35, 8, 37, 9, rd_mid)
    # Bottom metallic soffit trim
    _fill(im, 2, 12, 46, 14, nv_mid)
    _fill(im, 2, 13, 46, 14, st_mid)
    # Warm marquee chase bulbs along top and bottom rim
    for lx in range(3, 46, 3):
        col = yl_hi if (lx % 6 == 3) else yl_mid
        _set(im, lx, 5, col)
        _set(im, lx, 12, col)
    return im


def make_m020_prop_rooftop_garden_2x1() -> Image.Image:
    """32x16 lush rooftop cedar planter box with layered shrubs, blossoms & patio lantern."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    dw_out = rc("darkwood", 1)
    cd_lo = rc("cedar", 2)
    cd_mid = rc("cedar", 4)
    cd_hi = rc("cedar", 5)
    so_dk = rc("soil", 1)
    so_mid = rc("soil", 2)
    fg_out = rc("foliage", 1)
    fg_lo = rc("foliage", 2)
    fg_mid = rc("foliage", 3)
    fg_hi = rc("foliage", 4)
    fg_lt = rc("foliage", 5)
    gr_hi = rc("green", 4)
    pk_hi = rc("pink", 4)
    yl_hi = rc("yellow", 5)
    st_dk = rc("steel", 1)

    # Cedar timber planter box grounded along y=9..15
    _fill(im, 2, 9, 27, 15, dw_out)
    _fill(im, 3, 10, 26, 14, cd_mid)
    _fill(im, 3, 10, 26, 11, cd_hi)
    _fill(im, 3, 13, 26, 14, cd_lo)
    for vx in (8, 14, 20):
        _fill(im, vx, 10, vx + 1, 14, cd_lo)
    # Dark soil rim inside planter
    _fill(im, 3, 8, 26, 10, so_dk)
    _fill(im, 4, 8, 25, 9, so_mid)

    # Layered organic rooftop shrubs (3 overlapping crowns)
    for cx, cy, rx, ry in ((7, 6, 4, 4), (14, 5, 5, 4), (21, 6, 4, 4)):
        for y in range(cy - ry, cy + ry + 1):
            for x in range(cx - rx, cx + rx + 1):
                if not (2 <= x <= 26 and 1 <= y <= 10):
                    continue
                d2 = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                if d2 <= 1.0:
                    if d2 > 0.78:
                        col = fg_out if y >= cy else fg_lo
                    elif x <= cx and y <= cy:
                        col = fg_lt if (x + y) % 2 == 0 else gr_hi
                    elif y <= cy:
                        col = fg_hi
                    else:
                        col = fg_mid if (x + y) % 2 == 0 else fg_lo
                    _set(im, x, y, col)
    # Tiny rooftop flower blossoms
    for fx, fy, fcol in ((6, 5, pk_hi), (13, 4, yl_hi), (16, 6, pk_hi), (21, 5, yl_hi)):
        _set(im, fx, fy, fcol)

    # Warm architectural bollard lantern beside planter (x=27..30, y=6..15)
    _fill(im, 27, 7, 31, 15, st_dk)
    _fill(im, 28, 8, 30, 11, yl_hi)
    _fill(im, 28, 6, 30, 7, rc("steel", 4))
    _fill(im, 27, 14, 31, 15, dw_out)
    return im


def build_bespoke_parts() -> list[Path]:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    builders = {
        "m020_prop_rooftop_terrace_2x1": make_m020_prop_rooftop_terrace_2x1,
        "m020_sign_neon_hip_2x1": make_m020_sign_neon_hip_2x1,
        "m020_prop_bath_chimney_1x2": make_m020_prop_bath_chimney_1x2,
        "m020_win_arch_cafe_2x1": make_m020_win_arch_cafe_2x1,
        "m020_sign_cinema_marquee_3x1": make_m020_sign_cinema_marquee_3x1,
        "m020_prop_rooftop_garden_2x1": make_m020_prop_rooftop_garden_2x1,
    }
    saved: list[Path] = []
    for name, fn in builders.items():
        im = fn()
        saved.append(save_modern_part(im, PARTS_DIR / f"{name}.png", check_dark0=True))
    return saved


# ---------------------------------------------------------------------------
# Stamp Helpers (Clean, Composable, Zero Floating Parts)
# ---------------------------------------------------------------------------

def deck(prefix: str, x: int, y: int, w: int, h: int) -> dict[str, Any]:
    assert h >= 2 and w >= 2, f"deck {prefix} must be >= 2x2"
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
        "e_edge": f"{prefix}_e",
        "sw": f"{prefix}_sw",
        "s": f"{prefix}_s",
        "se": f"{prefix}_se",
        "center": [f"{prefix}_cA", f"{prefix}_cB"],
    }


def sloped_roof(prefix: str, x: int, y: int, w: int, rows: int) -> list[dict[str, Any]]:
    assert rows >= 2 and w >= 2, f"sloped_roof {prefix} must be >= 2 rows"
    out: list[dict[str, Any]] = [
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
        out.append({
            "macro": "wall_span",
            "x": x,
            "y": y + ry,
            "w": w,
            "left": f"{prefix}_slope_l",
            "mids": [f"{prefix}_slope_mA", f"{prefix}_slope_mB"],
            "right": f"{prefix}_slope_r",
        })
    out.append({
        "macro": "wall_span",
        "x": x,
        "y": y + rows - 1,
        "w": w,
        "left": f"{prefix}_eave_l",
        "mids": [f"{prefix}_eave_m"],
        "right": f"{prefix}_eave_r",
    })
    return out


def wall_rows(prefix: str, x: int, y0: int, y1_excl: int, w: int, *, ground_row: bool = False) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for y in range(y0, y1_excl):
        if ground_row and y == y1_excl - 1:
            out.append({
                "macro": "wall_span",
                "x": x,
                "y": y,
                "w": w,
                "left": f"{prefix}_gf_l",
                "mids": [f"{prefix}_gf_m"],
                "right": f"{prefix}_gf_r",
            })
        else:
            out.append({
                "macro": "wall_span",
                "x": x,
                "y": y,
                "w": w,
                "left": f"{prefix}_l",
                "mids": [f"{prefix}_mA", f"{prefix}_mB"],
                "right": f"{prefix}_r",
            })
    return out


def p(part: str, x: int, y: int) -> dict[str, Any]:
    return {"part": part, "x": x, "y": y}


# ---------------------------------------------------------------------------
# 20 Distinct Seongsu / Hongdae / Itaewon Trendy & Lifestyle Korean Buildings
# ---------------------------------------------------------------------------

def build_specs() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Seongsu red-brick warehouse roastery cafe (11x7)
    buildings.append({
        "id": "m020_seongsu_roastery",
        "nameKo": "성수 붉은벽돌 로스터리 카페",
        "nameEn": "Seongsu Red-Brick Warehouse Roastery Cafe",
        "category": "cafe",
        "style": "kr-seongsu",
        "interior": "cafe",
        "width": 11,
        "height": 7,
        "doorEvents": [{"x": 4, "y": 6, "w": 2, "h": 1}],
        "tags": ["성수", "성수동", "로스터리", "카페", "붉은벽돌", "창고카페", "seongsu", "roastery", "cafe", "brick"],
        "stamps": [
            # Left main warehouse hall (0..7) + right lower roaster annex (7..11)
            deck("gl_deck_steel", 0, 0, 7, 3),
            *wall_rows("kr_wall_brick", 0, 3, 7, 7, ground_row=True),
            deck("kr_deck_conc", 7, 1, 4, 2),
            *wall_rows("kr_wall_brick", 7, 3, 7, 4, ground_row=True),
            # Grounded roof props on solid roof cells
            p("gl_prop_skylight_2x1", 1, 1),
            p("m020_prop_rooftop_terrace_2x1", 4, 1),
            p("kr_prop_chimney", 9, 1),
            # Facade openings & signage
            p("m020_win_arch_cafe_2x1", 1, 4),
            p("m020_win_arch_cafe_2x1", 4, 4),
            p("kr_win_casement_lit", 8, 4),
            p("kr_win_casement_lit", 9, 4),
            p("kr_sign_sangga_red_2x1", 4, 5),
            p("kr_awning_orange_2x1", 1, 5),
            p("kr_awning_orange_2x1", 8, 5),
            p("kr_win_shop_2x1", 1, 6),
            p("kr_door_sangga_2x1", 4, 6),
            p("kr_win_shop_2x1", 8, 6),
        ],
    })

    # 2. Pop-up store flagship cube (8x8)
    buildings.append({
        "id": "m020_popup_flagship_cube",
        "nameKo": "성수 팝업스토어 플래그십 큐브",
        "nameEn": "Pop-Up Store Flagship Cube",
        "category": "commercial",
        "style": "kr-seongsu",
        "interior": "shop",
        "width": 8,
        "height": 8,
        "doorEvents": [{"x": 3, "y": 7, "w": 2, "h": 1}],
        "tags": ["성수", "팝업스토어", "플래그십", "큐브", "전시", "popup", "flagship", "modern"],
        "stamps": [
            deck("gl_deck_conc", 0, 0, 8, 3),
            *wall_rows("kr_wall_glass", 0, 3, 6, 8, ground_row=False),
            *wall_rows("gl_wall_civic_white", 0, 6, 8, 8, ground_row=True),
            # Grounded roof props
            p("m020_prop_rooftop_garden_2x1", 1, 1),
            p("gl_prop_skylight_2x1", 4, 1),
            p("kr_prop_hvac", 6, 1),
            # Glass cube ribbon glazing + bold neon pop-up marquee
            *[p("gl_win_ribbon", x, 4) for x in range(1, 7)],
            p("m020_sign_neon_hip_2x1", 3, 5),
            p("kr_sign_vert_1x2", 1, 5),
            p("kr_win_shop_2x1", 1, 7),
            p("kr_door_apt_2x1", 3, 7),
            p("kr_win_shop_2x1", 5, 7),
        ],
    })

    # 3. Hongdae indie live-music club (7x8)
    buildings.append({
        "id": "m020_hongdae_live_club",
        "nameKo": "홍대 인디 라이브 클럽",
        "nameEn": "Hongdae Indie Live-Music Club",
        "category": "entertainment",
        "style": "kr-hongdae",
        "interior": "club",
        "width": 7,
        "height": 8,
        "doorEvents": [{"x": 2, "y": 7, "w": 2, "h": 1}],
        "tags": ["홍대", "인디", "라이브클럽", "공연장", "네온", "hongdae", "indie", "live-music", "club"],
        "stamps": [
            deck("kr_deck_green", 0, 0, 7, 3),
            *wall_rows("gl_wall_industrial", 0, 3, 6, 7, ground_row=False),
            *wall_rows("kr_wall_brick", 0, 6, 8, 7, ground_row=True),
            # Grounded Korean rooftop mechanicals
            p("kr_prop_hvac", 1, 1),
            p("kr_prop_tank_steel", 4, 1),
            p("kr_prop_antenna", 5, 1),
            # Neon live club signage & shutter entrance
            p("m020_sign_neon_hip_2x1", 2, 3),
            p("kr_win_casement_lit", 1, 4),
            p("kr_win_casement_lit", 3, 4),
            p("kr_sign_vert_1x2", 5, 4),
            p("kr_win_casement_lit", 1, 5),
            p("kr_awning_red_2x1", 2, 6),
            p("kr_door_shutter_2x1", 2, 7),
            p("kr_win_shop_2x1", 4, 7),
        ],
    })

    # 4. Rooftop-terrace craft beer pub (9x8)
    buildings.append({
        "id": "m020_rooftop_craft_pub",
        "nameKo": "이태원 루프탑 수제맥주 펍",
        "nameEn": "Rooftop-Terrace Craft Beer Pub",
        "category": "restaurant",
        "style": "kr-itaewon",
        "interior": "pub",
        "width": 9,
        "height": 8,
        "doorEvents": [{"x": 3, "y": 7, "w": 2, "h": 1}],
        "tags": ["이태원", "루프탑", "수제맥주", "펍", "브루어리", "itaewon", "rooftop", "craft-beer", "pub"],
        "stamps": [
            deck("kr_deck_tile", 0, 0, 9, 3),
            *wall_rows("kr_wall_brick", 0, 3, 8, 9, ground_row=True),
            # Full rooftop terrace seating + garden planter
            p("m020_prop_rooftop_terrace_2x1", 1, 1),
            p("m020_prop_rooftop_terrace_2x1", 4, 1),
            p("m020_prop_rooftop_garden_2x1", 6, 1),
            # Facade arches, balcony, neon bar sign
            p("m020_win_arch_cafe_2x1", 1, 4),
            p("kr_win_balc", 4, 4),
            p("m020_win_arch_cafe_2x1", 6, 4),
            p("kr_win_casement_lit", 1, 5),
            p("m020_sign_neon_hip_2x1", 3, 5),
            p("kr_win_casement_lit", 7, 5),
            p("kr_awning_orange_2x1", 1, 6),
            p("kr_awning_orange_2x1", 6, 6),
            p("kr_win_shop_2x1", 1, 7),
            p("kr_door_sangga_2x1", 3, 7),
            p("kr_win_shop_2x1", 6, 7),
        ],
    })

    # 5. Contemporary art gallery loft (12x8)
    buildings.append({
        "id": "m020_contemporary_gallery",
        "nameKo": "성수 현대미술 갤러리 로프트",
        "nameEn": "Contemporary Art Gallery Loft",
        "category": "cultural",
        "style": "kr-seongsu",
        "interior": "gallery",
        "width": 12,
        "height": 8,
        "doorEvents": [{"x": 4, "y": 7, "w": 2, "h": 1}],
        "tags": ["성수", "갤러리", "미술관", "전시관", "로프트", "gallery", "contemporary-art", "loft"],
        "stamps": [
            # Left white sculpture wing (0..7) + right pitched-roof glass atrium (7..12)
            deck("gl_deck_conc", 0, 0, 7, 3),
            *wall_rows("gl_wall_civic_white", 0, 3, 8, 7, ground_row=True),
            *sloped_roof("gl_roof_steel", 7, 1, 5, 2),
            *wall_rows("kr_wall_glass", 7, 3, 8, 5, ground_row=True),
            # Gallery skylights on flat roof
            p("gl_prop_skylight_2x1", 1, 1),
            p("gl_prop_skylight_2x1", 4, 1),
            # Facade glazing & gallery signage
            p("m020_win_arch_cafe_2x1", 1, 4),
            p("m020_win_arch_cafe_2x1", 4, 4),
            p("gl_win_ribbon", 8, 4),
            p("gl_win_ribbon", 9, 4),
            p("gl_win_ribbon", 10, 4),
            p("gl_sign_civic_2x1", 3, 5),
            p("kr_win_shop_2x1", 1, 7),
            p("gl_door_civic_2x1", 4, 7),
            p("gl_win_shop_2x1", 8, 7),
        ],
    })

    # 6. Vintage fashion showroom (7x7)
    buildings.append({
        "id": "m020_vintage_showroom",
        "nameKo": "성수 빈티지 패션 쇼룸",
        "nameEn": "Vintage Fashion Showroom",
        "category": "commercial",
        "style": "kr-seongsu",
        "interior": "shop",
        "width": 7,
        "height": 7,
        "doorEvents": [{"x": 4, "y": 6, "w": 2, "h": 1}],
        "tags": ["성수", "홍대", "빈티지", "패션", "쇼룸", "부티크", "vintage", "fashion", "showroom"],
        "stamps": [
            *sloped_roof("kr_roof_terracotta", 0, 0, 7, 3),
            *wall_rows("kr_wall_brick", 0, 3, 7, 7, ground_row=True),
            p("kr_prop_chimney", 5, 1),
            p("m020_win_arch_cafe_2x1", 1, 4),
            p("kr_win_casement_lit", 4, 4),
            p("kr_win_casement_lit", 5, 4),
            p("kr_awning_red_2x1", 1, 5),
            p("kr_sign_sangga_green_2x1", 4, 5),
            p("kr_win_shop_2x1", 1, 6),
            p("kr_door_sangga_2x1", 4, 6),
        ],
    })

    # 7. Itaewon hillside bistro building (8x9)
    buildings.append({
        "id": "m020_itaewon_bistro",
        "nameKo": "이태원 언덕길 비스트로",
        "nameEn": "Itaewon Hillside Bistro Building",
        "category": "restaurant",
        "style": "kr-itaewon",
        "interior": "restaurant",
        "width": 8,
        "height": 9,
        "doorEvents": [{"x": 3, "y": 8, "w": 2, "h": 1}],
        "tags": ["이태원", "경리단길", "비스트로", "레스토랑", "언덕길", "itaewon", "bistro", "restaurant"],
        "stamps": [
            deck("kr_deck_tile", 0, 0, 8, 3),
            *wall_rows("gl_wall_sandstone", 0, 3, 7, 8, ground_row=False),
            *wall_rows("kr_wall_brick", 0, 7, 9, 8, ground_row=True),
            # Rooftop terrace & garden
            p("m020_prop_rooftop_terrace_2x1", 1, 1),
            p("m020_prop_rooftop_garden_2x1", 4, 1),
            # Arched bistro upper stories
            p("gl_win_arched", 1, 4),
            p("gl_win_arched", 3, 4),
            p("gl_win_arched", 4, 4),
            p("gl_win_arched", 6, 4),
            p("kr_win_balc", 1, 6),
            p("kr_win_balc", 3, 6),
            p("kr_win_balc", 4, 6),
            p("kr_win_balc", 6, 6),
            # Ground floor striped teal awnings + bistro sign
            p("gl_awning_teal_2x1", 1, 7),
            p("kr_sign_sangga_red_2x1", 3, 7),
            p("gl_awning_teal_2x1", 5, 7),
            p("kr_win_shop_2x1", 1, 8),
            p("kr_door_sangga_2x1", 3, 8),
            p("kr_win_shop_2x1", 5, 8),
        ],
    })

    # 8. Brick-and-glass bakery factory (12x8)
    buildings.append({
        "id": "m020_brick_bakery_factory",
        "nameKo": "성수 벽돌·유리 베이커리 팩토리",
        "nameEn": "Brick-and-Glass Bakery Factory",
        "category": "cafe",
        "style": "kr-seongsu",
        "interior": "bakery",
        "width": 12,
        "height": 8,
        "doorEvents": [{"x": 3, "y": 7, "w": 2, "h": 1}],
        "tags": ["성수", "베이커리", "빵집", "공장카페", "붉은벽돌", "유리온실", "bakery", "factory", "cafe"],
        "stamps": [
            # Left brick oven factory (0..8) + right teal-roof glass bakery greenhouse (8..12)
            deck("kr_deck_conc", 0, 0, 8, 3),
            *wall_rows("kr_wall_brick", 0, 3, 8, 8, ground_row=True),
            *sloped_roof("gl_roof_teal", 8, 2, 4, 2),
            *wall_rows("kr_wall_glass", 8, 4, 8, 4, ground_row=True),
            # Tall brick bakery oven chimney grounded on y=0..1 solid roof + skylight
            p("m020_prop_bath_chimney_1x2", 1, 0),
            p("gl_prop_skylight_2x1", 3, 1),
            p("kr_prop_hvac", 6, 1),
            # Industrial factory windows + bakery conservatory
            p("gl_win_factory_2x1", 1, 4),
            p("gl_win_factory_2x1", 5, 4),
            p("kr_sign_sangga_red_2x1", 3, 5),
            p("gl_win_ribbon", 9, 5),
            p("gl_win_ribbon", 10, 5),
            p("kr_awning_orange_2x1", 1, 6),
            p("kr_awning_orange_2x1", 5, 6),
            p("kr_win_shop_2x1", 1, 7),
            p("kr_door_sangga_2x1", 3, 7),
            p("m020_win_arch_cafe_2x1", 5, 7),
            p("kr_win_shop_2x1", 9, 7),
        ],
    })

    # 9. LP vinyl listening bar (6x7)
    buildings.append({
        "id": "m020_lp_vinyl_bar",
        "nameKo": "연남·성수 LP 바이닐 리스닝 바",
        "nameEn": "LP Vinyl Listening Bar",
        "category": "entertainment",
        "style": "kr-modern-hanok",
        "interior": "bar",
        "width": 6,
        "height": 7,
        "doorEvents": [{"x": 2, "y": 6, "w": 2, "h": 1}],
        "tags": ["연남동", "성수", "LP바", "바이닐", "리스닝바", "모던한옥", "vinyl", "listening-bar", "bar"],
        "stamps": [
            *sloped_roof("kr_roof_hanok", 0, 0, 6, 3),
            *wall_rows("kr_wall_hanok", 0, 3, 7, 6, ground_row=True),
            # Modern hanok + neon LP listening bar contrast
            p("kr_win_hanok_lattice", 1, 4),
            p("m020_sign_neon_hip_2x1", 2, 4),
            p("kr_win_hanok_lattice", 4, 4),
            p("kr_win_casement_lit", 1, 5),
            p("kr_win_casement_lit", 4, 5),
            p("kr_win_hanok_lattice", 1, 6),
            p("kr_door_hanok_2x1", 2, 6),
            p("kr_win_hanok_lattice", 4, 6),
        ],
    })

    # 10. Modern jjimjilbang sauna & spa (11x10)
    buildings.append({
        "id": "m020_modern_jjimjilbang",
        "nameKo": "현대식 찜질방·스파 타워",
        "nameEn": "Modern Jjimjilbang Sauna & Spa",
        "category": "wellness",
        "style": "kr-urban",
        "interior": "sauna",
        "width": 11,
        "height": 10,
        "doorEvents": [{"x": 4, "y": 9, "w": 2, "h": 1}],
        "tags": ["찜질방", "사우나", "스파", "24시", "불가마", "jjimjilbang", "sauna", "spa"],
        "stamps": [
            deck("kr_deck_green", 0, 0, 11, 3),
            *wall_rows("kr_wall_sangga", 0, 3, 10, 11, ground_row=True),
            # Grounded spa mechanicals & rooftop bathhouse oktapbang on y=0..1 / y=1
            p("kr_prop_oktapbang_2x2", 1, 0),
            p("kr_prop_solar_2x1", 4, 1),
            p("kr_prop_tank_steel", 6, 1),
            p("gl_prop_cooling_tower_2x2", 8, 0),
            # Multi-floor spa ribbon glazing & glowing 24H SPA marquee
            *[p("kr_win_ribbon", x, 4) for x in (1, 2, 4, 5, 6, 8, 9)],
            p("kr_win_veranda", 1, 6),
            p("kr_win_veranda", 2, 6),
            p("m020_sign_cinema_marquee_3x1", 4, 6),
            p("kr_win_veranda", 8, 6),
            p("kr_win_veranda", 9, 6),
            p("kr_sign_vert_1x2", 1, 7),
            p("kr_sign_vert_1x2", 9, 7),
            p("kr_awning_blue_2x1", 2, 8),
            p("kr_awning_blue_2x1", 7, 8),
            p("kr_win_shop_2x1", 2, 9),
            p("kr_door_sangga_2x1", 4, 9),
            p("kr_win_shop_2x1", 7, 9),
        ],
    })

    # 11. Retro neighborhood bathhouse with chimney (9x8)
    buildings.append({
        "id": "m020_retro_bathhouse",
        "nameKo": "동네 복고 목욕탕 굴뚝 건물",
        "nameEn": "Retro Neighborhood Bathhouse with Chimney",
        "category": "wellness",
        "style": "kr-retro",
        "interior": "bathhouse",
        "width": 9,
        "height": 8,
        "doorEvents": [{"x": 3, "y": 7, "w": 2, "h": 1}],
        "tags": ["목욕탕", "굴뚝", "대중목욕탕", "레트로", "동네목욕탕", "bathhouse", "chimney", "retro"],
        "stamps": [
            deck("kr_deck_green", 0, 0, 9, 3),
            *wall_rows("kr_wall_sangga", 0, 3, 6, 9, ground_row=False),
            *wall_rows("kr_wall_brick", 0, 6, 8, 9, ground_row=True),
            # Iconic tall brick bathhouse smokestack grounded on y=0..1 solid roof + stainless water tanks
            p("kr_prop_tank_steel", 1, 1),
            p("kr_prop_tank_steel", 2, 1),
            p("kr_prop_hvac", 4, 1),
            p("m020_prop_bath_chimney_1x2", 7, 0),
            # Frosted upper windows & classic blue/red men's/women's bath signs
            p("kr_win_casement", 1, 4),
            p("kr_win_casement", 3, 4),
            p("kr_win_casement", 5, 4),
            p("kr_win_casement", 7, 4),
            p("kr_sign_sangga_blue_2x1", 1, 5),
            p("kr_sign_sangga_red_2x1", 6, 5),
            p("kr_sign_sangga_blue_2x1", 3, 6),
            p("kr_win_shop_2x1", 1, 7),
            p("kr_door_sangga_2x1", 3, 7),
            p("kr_win_shop_2x1", 6, 7),
        ],
    })

    # 12. Large hypermarket Emart-style store (15x9)
    buildings.append({
        "id": "m020_hypermarket_mart",
        "nameKo": "대형 하이퍼마켓 마트",
        "nameEn": "Large Hypermarket Emart-Style Store",
        "category": "commercial",
        "style": "kr-urban",
        "interior": "mart",
        "width": 15,
        "height": 9,
        "doorEvents": [
            {"x": 2, "y": 8, "w": 2, "h": 1},
            {"x": 11, "y": 8, "w": 2, "h": 1},
        ],
        "tags": ["대형마트", "하이퍼마켓", "이마트", "쇼핑", "마트", "hypermarket", "supermarket", "mart"],
        "stamps": [
            deck("kr_deck_conc", 0, 0, 15, 3),
            *wall_rows("kr_wall_apt", 0, 3, 9, 15, ground_row=True),
            # Rooftop parking elevator house, solar panels, HVAC chillers
            p("gl_prop_penthouse_2x2", 1, 0),
            p("kr_prop_solar_2x1", 5, 1),
            p("kr_prop_solar_2x1", 8, 1),
            p("gl_prop_cooling_tower_2x2", 12, 0),
            # Wide hypermarket header marquee & twin automatic entrances
            *[p("kr_win_ribbon", x, 4) for x in (1, 2, 3, 4, 10, 11, 12, 13)],
            p("m020_sign_cinema_marquee_3x1", 6, 4),
            p("kr_sign_sangga_green_2x1", 2, 6),
            p("gl_win_shop_2x1", 6, 6),
            p("kr_sign_sangga_blue_2x1", 11, 6),
            p("kr_awning_orange_2x1", 2, 7),
            p("kr_awning_blue_2x1", 11, 7),
            p("gl_door_terminal_2x1", 2, 8),
            p("kr_win_shop_2x1", 5, 8),
            p("kr_win_shop_2x1", 8, 8),
            p("gl_door_terminal_2x1", 11, 8),
        ],
    })

    # 13. Multiplex cinema building (13x11)
    buildings.append({
        "id": "m020_multiplex_cinema",
        "nameKo": "멀티플렉스 영화관 빌딩",
        "nameEn": "Multiplex Cinema Building",
        "category": "entertainment",
        "style": "kr-urban",
        "interior": "cinema",
        "width": 13,
        "height": 11,
        "doorEvents": [
            {"x": 4, "y": 10, "w": 2, "h": 1},
            {"x": 7, "y": 10, "w": 2, "h": 1},
        ],
        "tags": ["영화관", "멀티플렉스", "극장", "시네마", "복합관", "cinema", "multiplex", "theater"],
        "stamps": [
            deck("gl_deck_steel", 0, 0, 13, 3),
            *wall_rows("gl_wall_industrial", 0, 3, 7, 13, ground_row=False),
            *wall_rows("kr_wall_glass", 0, 7, 11, 13, ground_row=True),
            # Cinema roof chillers & projection mechanical penthouse
            p("gl_prop_cooling_tower_2x2", 1, 0),
            p("gl_prop_penthouse_2x2", 5, 0),
            p("kr_prop_hvac", 9, 1),
            p("gl_prop_sat_dish", 11, 1),
            # Auditorium marquee & poster neon lightboxes
            p("m020_sign_neon_hip_2x1", 2, 4),
            p("m020_sign_cinema_marquee_3x1", 5, 4),
            p("m020_sign_neon_hip_2x1", 9, 4),
            p("kr_sign_vert_1x2", 1, 5),
            p("kr_sign_vert_1x2", 11, 5),
            # Glass lobby ribbon & box-office entrance marquee
            *[p("gl_win_ribbon", x, 8) for x in range(2, 11)],
            p("m020_sign_cinema_marquee_3x1", 5, 9),
            p("gl_win_shop_2x1", 1, 10),
            p("gl_door_terminal_2x1", 4, 10),
            p("gl_door_terminal_2x1", 7, 10),
            p("gl_win_shop_2x1", 10, 10),
        ],
    })

    # 14. Bowling & arcade lounge (10x8)
    buildings.append({
        "id": "m020_bowling_arcade",
        "nameKo": "홍대 볼링·아케이드 라운지",
        "nameEn": "Bowling & Arcade Lounge",
        "category": "entertainment",
        "style": "kr-hongdae",
        "interior": "arcade",
        "width": 10,
        "height": 8,
        "doorEvents": [{"x": 4, "y": 7, "w": 2, "h": 1}],
        "tags": ["홍대", "볼링장", "오락실", "아케이드", "라운지", "bowling", "arcade", "lounge"],
        "stamps": [
            deck("kr_deck_green", 0, 0, 10, 3),
            *wall_rows("kr_wall_sangga", 0, 3, 8, 10, ground_row=True),
            p("kr_prop_hvac", 1, 1),
            p("gl_prop_skylight_2x1", 4, 1),
            p("kr_prop_antenna", 8, 1),
            # Triple neon arcade/bowling facade
            p("m020_sign_neon_hip_2x1", 1, 4),
            p("m020_sign_neon_hip_2x1", 4, 4),
            p("m020_sign_neon_hip_2x1", 7, 4),
            p("kr_win_casement_lit", 1, 5),
            p("kr_win_casement_lit", 3, 5),
            p("kr_sign_vert_1x2", 4, 5),
            p("kr_win_casement_lit", 6, 5),
            p("kr_win_casement_lit", 8, 5),
            p("kr_awning_blue_2x1", 1, 6),
            p("kr_awning_red_2x1", 7, 6),
            p("kr_win_shop_2x1", 1, 7),
            p("kr_door_sangga_2x1", 4, 7),
            p("kr_win_shop_2x1", 7, 7),
        ],
    })

    # 15. Boutique design hotel (10x12)
    buildings.append({
        "id": "m020_boutique_design_hotel",
        "nameKo": "성수 부티크 디자인 호텔",
        "nameEn": "Boutique Design Hotel",
        "category": "hospitality",
        "style": "kr-seongsu",
        "interior": "hotel",
        "width": 10,
        "height": 12,
        "doorEvents": [{"x": 4, "y": 11, "w": 2, "h": 1}],
        "tags": ["성수", "이태원", "부티크호텔", "디자인호텔", "호텔", "루프탑", "boutique-hotel", "hotel"],
        "stamps": [
            # Stepped central crown tower (2..8, roof y=0..2) + flanking terrace wings (0..2 & 8..10, roof y=2..3)
            deck("kr_deck_tile", 2, 0, 6, 3),
            *wall_rows("gl_wall_civic_white", 2, 3, 10, 6, ground_row=False),
            deck("kr_deck_tile", 0, 2, 2, 2),
            *wall_rows("gl_wall_civic_white", 0, 4, 10, 2, ground_row=False),
            deck("kr_deck_tile", 8, 2, 2, 2),
            *wall_rows("gl_wall_civic_white", 8, 4, 10, 2, ground_row=False),
            # Unified brick lobby podium (y=10..11)
            *wall_rows("kr_wall_brick", 0, 10, 12, 10, ground_row=True),
            # Rooftop skybar terrace + garden on central roof y=1
            p("m020_prop_rooftop_terrace_2x1", 3, 1),
            p("m020_prop_rooftop_garden_2x1", 5, 1),
            # Boutique guest-room balconies & arched lounge windows
            p("m020_win_arch_cafe_2x1", 4, 4),
            p("kr_win_balc", 1, 5),
            p("kr_win_balc", 3, 5),
            p("kr_win_balc", 6, 5),
            p("kr_win_balc", 8, 5),
            p("kr_win_balc", 1, 7),
            p("kr_win_balc", 3, 7),
            p("kr_win_balc", 6, 7),
            p("kr_win_balc", 8, 7),
            p("kr_win_balc", 1, 9),
            p("m020_win_arch_cafe_2x1", 4, 9),
            p("kr_win_balc", 8, 9),
            p("gl_sign_civic_2x1", 4, 10),
            p("kr_win_shop_2x1", 1, 11),
            p("gl_door_civic_2x1", 4, 11),
            p("kr_win_shop_2x1", 7, 11),
        ],
    })

    # 16. Shared artist studio loft (10x9)
    buildings.append({
        "id": "m020_artist_studio_loft",
        "nameKo": "성수 공유 아티스트 스튜디오 로프트",
        "nameEn": "Shared Artist Studio Loft",
        "category": "cultural",
        "style": "kr-seongsu",
        "interior": "studio",
        "width": 10,
        "height": 9,
        "doorEvents": [{"x": 4, "y": 8, "w": 2, "h": 1}],
        "tags": ["성수", "아티스트", "공유스튜디오", "작업실", "로프트", "공방", "artist", "studio", "loft"],
        "stamps": [
            *sloped_roof("gl_roof_steel", 0, 0, 10, 3),
            *wall_rows("kr_wall_brick", 0, 3, 9, 10, ground_row=True),
            # Northlight studio skylights grounded into roof slope
            p("gl_prop_skylight_2x1", 2, 1),
            p("gl_prop_skylight_2x1", 6, 1),
            # Expansive factory studio glazing
            p("gl_win_factory_2x1", 1, 4),
            p("gl_win_factory_2x1", 4, 4),
            p("gl_win_factory_2x1", 7, 4),
            p("m020_win_arch_cafe_2x1", 1, 6),
            p("m020_win_arch_cafe_2x1", 4, 6),
            p("m020_win_arch_cafe_2x1", 7, 6),
            p("kr_sign_sangga_green_2x1", 4, 7),
            p("gl_win_factory_2x1", 1, 8),
            p("kr_door_shutter_2x1", 4, 8),
            p("kr_win_shop_2x1", 7, 8),
        ],
    })

    # 17. Rooftop-garden brunch house (8x7)
    buildings.append({
        "id": "m020_rooftop_brunch_house",
        "nameKo": "연남·성수 루프탑 가든 브런치 하우스",
        "nameEn": "Rooftop-Garden Brunch House",
        "category": "cafe",
        "style": "kr-seongsu",
        "interior": "cafe",
        "width": 8,
        "height": 7,
        "doorEvents": [{"x": 3, "y": 6, "w": 2, "h": 1}],
        "tags": ["연남동", "성수", "브런치", "루프탑가든", "정원카페", "brunch", "rooftop-garden", "cafe"],
        "stamps": [
            deck("kr_deck_tile", 0, 0, 8, 3),
            *wall_rows("gl_wall_sandstone", 0, 3, 7, 8, ground_row=True),
            # Lush garden planters flanking rooftop pergola dining terrace
            p("m020_prop_rooftop_garden_2x1", 1, 1),
            p("m020_prop_rooftop_terrace_2x1", 3, 1),
            p("m020_prop_rooftop_garden_2x1", 5, 1),
            # Warm sunlit brunch facade
            p("m020_win_arch_cafe_2x1", 1, 4),
            p("kr_sign_sangga_green_2x1", 3, 4),
            p("m020_win_arch_cafe_2x1", 5, 4),
            p("kr_awning_orange_2x1", 1, 5),
            p("kr_awning_orange_2x1", 5, 5),
            p("kr_win_shop_2x1", 1, 6),
            p("kr_door_hanok_2x1", 3, 6),
            p("kr_win_shop_2x1", 5, 6),
        ],
    })

    # 18. Trendy flagship cosmetics store (9x9)
    buildings.append({
        "id": "m020_cosmetics_flagship",
        "nameKo": "성수 플래그십 코스메틱 스토어",
        "nameEn": "Trendy Flagship Cosmetics Store",
        "category": "commercial",
        "style": "kr-seongsu",
        "interior": "shop",
        "width": 9,
        "height": 9,
        "doorEvents": [{"x": 3, "y": 8, "w": 2, "h": 1}],
        "tags": ["성수", "코스메틱", "화장품", "K뷰티", "플래그십스토어", "cosmetics", "k-beauty", "flagship"],
        "stamps": [
            deck("gl_deck_conc", 0, 0, 9, 3),
            *wall_rows("gl_wall_civic_white", 0, 3, 5, 9, ground_row=False),
            *wall_rows("kr_wall_glass", 0, 5, 7, 9, ground_row=False),
            *wall_rows("gl_wall_civic_white", 0, 7, 9, 9, ground_row=True),
            # Sculptural glass roof dome + flanking rooftop gardens
            p("m020_prop_rooftop_garden_2x1", 1, 1),
            p("gl_prop_dome_2x2", 3, 0),
            p("m020_prop_rooftop_garden_2x1", 6, 1),
            # High-fashion cosmetics storefront
            p("gl_win_arched", 1, 4),
            p("m020_sign_neon_hip_2x1", 3, 4),
            p("gl_win_arched", 7, 4),
            *[p("gl_win_ribbon", x, 5) for x in range(1, 8)],
            p("gl_awning_teal_2x1", 1, 7),
            p("gl_awning_teal_2x1", 6, 7),
            p("kr_win_shop_2x1", 1, 8),
            p("gl_door_civic_2x1", 3, 8),
            p("kr_win_shop_2x1", 6, 8),
        ],
    })

    # 19. Street-fashion multi-shop (7x8)
    buildings.append({
        "id": "m020_street_fashion_multishop",
        "nameKo": "홍대 스트리트 패션 편집샵",
        "nameEn": "Street-Fashion Multi-Shop",
        "category": "commercial",
        "style": "kr-hongdae",
        "interior": "shop",
        "width": 7,
        "height": 8,
        "doorEvents": [{"x": 1, "y": 7, "w": 2, "h": 1}],
        "tags": ["홍대", "스트리트패션", "편집샵", "멀티샵", "패션", "streetwear", "fashion", "multi-shop"],
        "stamps": [
            deck("gl_deck_steel", 0, 0, 7, 3),
            *wall_rows("gl_wall_industrial", 0, 3, 6, 7, ground_row=False),
            *wall_rows("kr_wall_glass", 0, 6, 8, 7, ground_row=True),
            p("kr_prop_hvac", 1, 1),
            p("m020_prop_rooftop_terrace_2x1", 3, 1),
            p("kr_prop_antenna", 5, 1),
            p("gl_win_factory_2x1", 1, 4),
            p("kr_win_casement_lit", 4, 4),
            p("kr_sign_vert_1x2", 5, 4),
            p("m020_sign_neon_hip_2x1", 1, 5),
            p("kr_awning_blue_2x1", 1, 6),
            p("kr_awning_blue_2x1", 4, 6),
            p("kr_door_sangga_2x1", 1, 7),
            p("kr_win_shop_2x1", 4, 7),
        ],
    })

    # 20. Seongsu cultural complex hall (15x11)
    buildings.append({
        "id": "m020_seongsu_cultural_hall",
        "nameKo": "성수 복합문화공간 홀",
        "nameEn": "Seongsu Cultural Complex Hall",
        "category": "cultural",
        "style": "kr-seongsu",
        "interior": "cultural_hall",
        "width": 15,
        "height": 11,
        "doorEvents": [
            {"x": 4, "y": 10, "w": 2, "h": 1},
            {"x": 9, "y": 10, "w": 2, "h": 1},
        ],
        "tags": ["성수", "복합문화공간", "문화홀", "전시장", "대림창고", "랜드마크", "cultural-complex", "hall", "seongsu"],
        "stamps": [
            # Central tall green-metal sloped hall (3..12, roof y=0..2)
            *sloped_roof("kr_roof_metal_green", 3, 0, 9, 3),
            *wall_rows("kr_wall_brick", 3, 3, 7, 9, ground_row=False),
            *wall_rows("kr_wall_glass", 3, 7, 11, 9, ground_row=True),
            # Left & right stepped brick wings (0..3 & 12..15, roof y=2..4 = 3 rows)
            deck("kr_deck_tile", 0, 2, 3, 3),
            *wall_rows("kr_wall_brick", 0, 5, 11, 3, ground_row=True),
            deck("kr_deck_tile", 12, 2, 3, 3),
            *wall_rows("kr_wall_brick", 12, 5, 11, 3, ground_row=True),
            # Grounded roof skylights & mechanicals
            p("gl_prop_skylight_2x1", 5, 1),
            p("gl_prop_skylight_2x1", 8, 1),
            p("kr_prop_hvac", 1, 3),
            p("kr_prop_hvac", 13, 3),
            # Grand hall arches, marquee, glass atrium & twin civic portals
            p("m020_win_arch_cafe_2x1", 4, 4),
            p("m020_sign_cinema_marquee_3x1", 6, 4),
            p("m020_win_arch_cafe_2x1", 9, 4),
            p("kr_win_casement_lit", 4, 6),
            p("kr_win_casement_lit", 6, 6),
            p("kr_win_casement_lit", 8, 6),
            p("kr_win_casement_lit", 10, 6),
            p("gl_win_arched", 1, 6),
            p("gl_win_arched", 13, 6),
            p("kr_win_balc", 1, 8),
            *[p("gl_win_ribbon", x, 8) for x in range(4, 11)],
            p("kr_win_balc", 13, 8),
            p("kr_win_casement_lit", 1, 10),
            p("gl_door_civic_2x1", 4, 10),
            p("kr_win_shop_2x1", 6, 10),
            p("gl_door_civic_2x1", 9, 10),
            p("kr_win_casement_lit", 13, 10),
        ],
    })

    return buildings


def main() -> None:
    saved_parts = build_bespoke_parts()
    print(f"[{PACK_ID}] Generated {len(saved_parts)} bespoke parts -> {PARTS_DIR.relative_to(REPO)}")
    buildings = build_specs()
    build_modern_pack(PACK_ID, PACK_CODE, REGION, PACK_TITLE, buildings)


if __name__ == "__main__":
    main()
