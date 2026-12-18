"""Shared Regional 16px Modular Part Library for Korea (`kr`) — Global Modern 2,000 Catalog.

Generates verified 16px modular PNG parts (all prefixed `kr_`) into:
  tiledata/modern-city/global2000/shared_parts/kr/

Strict invariants:
  - Locked `fable-city.json` palette (pv=0, av=0, #000000=0px)
  - 16px grid multiples, binary alpha {0, 255}
  - True 2-layer separation (opaque structural bases + transparent upper overlays)
  - Authentic Korean architectural pixel details (green urethane rooftops, giwa hanok eaves,
    red-brick villas, coolwhite apartment slabs, sangga tiles & Hangul-rhythm signboards,
    rooftop oktapbang, stainless water tank, apartment dong number plate).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

from PIL import Image

REPO = Path(__file__).resolve().parents[3]
if str(REPO / "harness/building-gen") not in sys.path:
    sys.path.insert(0, str(REPO / "harness/building-gen"))

from building_gen.modern2000_lib import (  # noqa: E402
    SHARED_PARTS_ROOT,
    TRANSPARENT,
    ModernPartLibrary,
    ramp,
    rc,
    save_modern_part,
    verify_modern_part,
)
from building_gen.modern_art_primitives import (  # noqa: E402
    _fill,
    _set,
    make_awning_overlay,
    make_door_overlay,
    make_parapet_deck_9slice,
    make_rooftop_prop,
    make_sign_overlay,
    make_sloped_roof_set,
    make_wall_set,
    make_window_overlay,
)

OUT_DIR = SHARED_PARTS_ROOT / "kr"


# ---------------------------------------------------------------------------
# Bespoke Korean Roof Decks
# ---------------------------------------------------------------------------

def build_kr_deck_green() -> dict[str, Image.Image]:
    """Korea's signature green urethane waterproof rooftop (`옥상 녹색 우레탄 방수`).

    Uses `foliage` + `moss` waterproof membrane tones framed by a crisp `concrete`
    parapet wall and `coolwhite` metal coping cap.
    """
    base = make_parapet_deck_9slice(
        "foliage", "concrete", deck_style="concrete", parapet_thick=3, trim_ramp="coolwhite"
    )
    f_sh = rc("foliage", 2)
    f_mid = rc("foliage", 3)
    f_hi = rc("foliage", 4)
    m_lo = rc("moss", 2)
    m_mid = rc("moss", 3)
    st_dk = rc("steel", 1)
    st_mid = rc("steel", 3)

    # Enrich deck surface with crisp urethane waterproof sheen + subtle moss seam accents
    for key, im in base.items():
        px = im.load()
        for y in range(16):
            for x in range(16):
                # Only refine interior deck area (avoid overwriting parapet coping/borders)
                in_n = "n" in key and y < 5
                in_s = "s" in key and y >= 11
                in_w = "w" in key and x < 5
                in_e = "e" in key and x >= 13
                if in_n or in_s or in_w or in_e:
                    continue
                if key in ("cA", "cB") or True:
                    # Preserve dark parapet drop shadows on N/W interior rim
                    if ("n" in key and y in (3, 4)) or ("w" in key and x in (3, 4)):
                        px[x, y] = f_sh
                        continue
                    if (y == 8 or x == 8) and (x + y) % 2 == 0:
                        px[x, y] = m_lo
                    elif (x * 5 + y * 11 + (3 if key == "cB" else 0)) % 17 == 0:
                        px[x, y] = f_hi
                    elif (x * 7 + y * 3 + (5 if key == "cB" else 0)) % 19 == 0:
                        px[x, y] = m_mid
                    else:
                        px[x, y] = f_mid

    # Sunken stainless roof drain grate in center variant cB
    cb = base["cB"]
    _fill(cb, 5, 5, 11, 11, f_sh)
    _fill(cb, 6, 6, 10, 10, st_mid)
    _set(cb, 7, 7, st_dk)
    _set(cb, 8, 7, st_dk)
    _set(cb, 7, 8, st_dk)
    _set(cb, 8, 8, st_dk)
    return base


# ---------------------------------------------------------------------------
# Bespoke Korean Sloped Roofs
# ---------------------------------------------------------------------------

def build_kr_roof_hanok() -> dict[str, Image.Image]:
    """Korean giwa (`기와`) roof using `ibushi` + `kuro` with white lime-plaster
    ridge accents (`양성 바름`), upturned ridge-end finials (`망와`), and circular
    eave end-tiles (`수막새`) over darkwood rafters (`서까래`).
    """
    tiles = make_sloped_roof_set("ibushi", "kuro", pattern="kawara")
    w_lime = rc("coolwhite", 4)
    w_hi = rc("white", 5)
    k_out = rc("kuro", 0)
    k_mid = rc("kuro", 3)
    k_hi = rc("kuro", 5)
    dw_dk = rc("darkwood", 1)
    dw_mid = rc("darkwood", 3)

    # Ridge tiles: add signature white lime-plaster strip under dark kuro ridge cap
    for key in ("ridge_l", "ridge_m", "ridge_r"):
        im = tiles[key]
        x0 = 2 if key == "ridge_l" else 0
        x1 = 14 if key == "ridge_r" else 16
        _fill(im, x0, 5, x1, 6, w_lime)
        _fill(im, x0, 6, x1, 7, k_mid)
        _fill(im, x0, 7, x1, 8, k_out)
        # Subtle upturned ridge-end finial (망와)
        if key == "ridge_l":
            _fill(im, 1, 1, 4, 3, k_out)
            _fill(im, 2, 1, 4, 2, k_hi)
            _set(im, 2, 2, w_hi)
        elif key == "ridge_r":
            _fill(im, 12, 1, 15, 3, k_out)
            _fill(im, 12, 1, 14, 2, k_hi)
            _set(im, 13, 2, w_hi)

    # Eave tiles: crisp circular sumaksae end-tile dots + warm darkwood rafter underside
    for key in ("eave_l", "eave_m", "eave_r"):
        im = tiles[key]
        x0 = 2 if key == "eave_l" else 0
        x1 = 14 if key == "eave_r" else 16
        _fill(im, x0, 14, x1, 15, dw_mid)
        _fill(im, x0, 15, x1, 16, dw_dk)
        for rx in range(max(x0, 1), min(x1, 15), 4):
            _set(im, rx, 13, w_hi)
            if rx + 1 < x1:
                _set(im, rx + 1, 13, w_lime)
            _set(im, rx, 14, dw_dk)
    return tiles


# ---------------------------------------------------------------------------
# Bespoke Korean Wall Sets
# ---------------------------------------------------------------------------

def build_kr_wall_brick() -> dict[str, Image.Image]:
    """Red brick / concrete Korean multi-family villa (`빨간 벽돌 다세대 빌라`)."""
    tiles = make_wall_set("brick", "concrete", texture="brick", plinth_ramp="stone")
    c_hi = rc("concrete", 5)
    c_mid = rc("concrete", 3)
    c_lo = rc("concrete", 1)
    for key, im in tiles.items():
        # Crisp concrete slab belt separating floors on Korean villas
        _fill(im, 1 if "l" in key else 0, 0, 15 if "r" in key else 16, 1, c_hi)
        _fill(im, 1 if "l" in key else 0, 1, 15 if "r" in key else 16, 2, c_mid)
        if not key.startswith("gf_"):
            _fill(im, 1 if "l" in key else 0, 15, 15 if "r" in key else 16, 16, c_lo)
    return tiles


def build_kr_wall_apt() -> dict[str, Image.Image]:
    """Coolwhite / concrete tall Korean apartment slab panel (`한국 대단지 아파트`)."""
    tiles = make_wall_set("coolwhite", "concrete", texture="concrete_panel", plinth_ramp="pavement")
    cw_hi = rc("coolwhite", 5)
    cw_mid = rc("coolwhite", 4)
    cw_lo = rc("coolwhite", 2)
    c_lo = rc("concrete", 2)
    st_mid = rc("stone", 3)
    st_hi = rc("stone", 5)
    for key, im in tiles.items():
        x0 = 2 if key.endswith("_l") or key == "l" else 0
        x1 = 14 if key.endswith("_r") or key == "r" else 16
        # Clean bright horizontal apartment slab accent band
        _fill(im, x0, 0, x1, 1, cw_hi)
        _fill(im, x0, 1, x1, 2, cw_lo)
        if not key.startswith("gf_"):
            _fill(im, x0, 14, x1, 15, cw_mid)
            _fill(im, x0, 15, x1, 16, c_lo)
        else:
            # Korean apartment stone-clad ground floor piloti/lobby podium band
            _fill(im, x0, 9, x1, 10, st_hi)
            _fill(im, x0, 10, x1, 12, st_mid)
    return tiles


def build_kr_wall_glass() -> dict[str, Image.Image]:
    """Gangnam / Yeouido curtain-wall glass office tower (`유리 커튼월 타워`)."""
    tiles = make_wall_set("glass", "steel", texture="curtain_glass", plinth_ramp="steel")
    sp_dk = rc("navy", 1)
    sp_mid = rc("navy", 2)
    st_hi = rc("steel", 5)
    st_lo = rc("steel", 1)
    for key, im in tiles.items():
        x0 = 2 if key.endswith("_l") or key == "l" else 0
        x1 = 14 if key.endswith("_r") or key == "r" else 16
        # Dark horizontal floor spandrel beam typical of Seoul glass towers
        _fill(im, x0, 0, x1, 1, st_hi)
        _fill(im, x0, 1, x1, 3, sp_dk)
        _fill(im, x0, 13, x1, 15, sp_mid)
        if key.startswith("gf_"):
            _fill(im, x0, 11, x1, 12, st_hi)
            _fill(im, x0, 12, x1, 15, st_lo)
    return tiles


def build_kr_wall_hanok() -> dict[str, Image.Image]:
    """Wood siding / stone modern hanok cafe wall (`모던 한옥 카페 외벽`)."""
    tiles = make_wall_set("wood", "cedar", texture="wood_siding", plinth_ramp="stone")
    pl_hi = rc("kinari", 5)
    pl_mid = rc("kinari", 4)
    pl_lo = rc("kinari", 3)
    wd_out = rc("darkwood", 1)
    wd_mid = rc("wood", 3)
    cd_hi = rc("cedar", 4)
    st_hi = rc("stone", 5)
    st_mid = rc("stone", 3)
    st_lo = rc("stone", 1)
    st_out = rc("stone", 0)

    for key, im in tiles.items():
        is_gf = key.startswith("gf_")
        is_l = key in ("l", "gf_l")
        is_r = key in ("r", "gf_r")
        x0 = 2 if is_l else 0
        x1 = 14 if is_r else 16

        # Warm plaster panel inset framed by dark timber posts & cedar lintels
        _fill(im, x0, 0, x1, 2, wd_mid)
        _fill(im, x0, 2, x1, 3, cd_hi)
        _fill(im, x0, 3, x1, 11 if is_gf else 14, pl_mid)
        for y in range(3, 11 if is_gf else 14):
            for x in range(x0, x1):
                if (x * 7 + y * 13) % 19 == 0:
                    _set(im, x, y, pl_hi)
                elif (x * 11 + y * 5) % 23 == 0:
                    _set(im, x, y, pl_lo)
        # Vertical timber post seam on mB / edges
        if key == "mB":
            _fill(im, 7, 0, 9, 16, wd_mid)
            _fill(im, 7, 0, 8, 16, wd_out)
        if not is_gf:
            _fill(im, x0, 14, x1, 16, wd_mid)
        else:
            # Traditional Korean stone foundation (기단 / 화방벽)
            _fill(im, x0, 10, x1, 11, cd_hi)
            _fill(im, x0, 11, x1, 12, st_hi)
            _fill(im, x0, 12, x1, 15, st_mid)
            for bx in range(x0, x1, 4):
                _fill(im, bx, 12, bx + 1, 15, st_lo)
            _fill(im, x0, 15, x1, 16, st_out)

        if is_l:
            _fill(im, 0, 0, 1, 16, wd_out)
            _fill(im, 1, 0, 2, 16, wd_mid)
        if is_r:
            _fill(im, 14, 0, 15, 16, wd_mid)
            _fill(im, 15, 0, 16, 16, wd_out)
    return tiles


# ---------------------------------------------------------------------------
# Bespoke Korean Windows (Transparent Overlays)
# ---------------------------------------------------------------------------

def make_kr_win_veranda() -> Image.Image:
    """Wide Korean apartment sliding glass verandah window (`아파트 베란다 이중샷시`)."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    f_out = rc("steel", 1)
    f_lo = rc("coolwhite", 2)
    f_mid = rc("coolwhite", 4)
    f_hi = rc("white", 6)
    gl_dk = rc("glass", 1)
    gl_mid = rc("glass", 3)
    gl_lt = rc("glass", 4)
    gl_hi = rc("glass", 5)
    rail_hi = rc("steel", 5)
    rail_dk = rc("steel", 2)

    # Outer wide white PVC sash frame
    _fill(im, 1, 2, 15, 14, f_out)
    _fill(im, 2, 3, 14, 13, f_hi)
    # Recessed double sliding panes
    _fill(im, 3, 4, 13, 12, gl_mid)
    _fill(im, 3, 4, 13, 6, gl_dk)
    # Right sliding pane slightly brighter overlap
    _fill(im, 8, 4, 13, 12, gl_lt)
    _fill(im, 8, 4, 13, 6, gl_dk)
    # Center sliding sash overlap bar
    _fill(im, 7, 3, 9, 13, f_mid)
    _fill(im, 7, 4, 8, 12, f_lo)
    # Crisp diagonal sky reflections
    _set(im, 4, 9, gl_hi); _set(im, 5, 8, gl_hi); _set(im, 6, 7, gl_hi)
    _set(im, 10, 8, gl_hi); _set(im, 11, 7, gl_hi)
    # Iconic Korean apartment veranda horizontal metallic safety bar
    _fill(im, 1, 10, 15, 11, rail_hi)
    _fill(im, 1, 11, 15, 12, rail_dk)
    for px_x in (3, 7, 12):
        _set(im, px_x, 12, rail_dk)
    # Bottom concrete/PVC sill
    _fill(im, 1, 13, 15, 14, f_mid)
    _fill(im, 1, 14, 15, 15, f_out)
    return im


def make_kr_win_hanok_lattice() -> Image.Image:
    """Bespoke Korean traditional hanok `띠살창` wooden lattice window."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    w_out = rc("darkwood", 1)
    w_mid = rc("wood", 3)
    c_mid = rc("cedar", 4)
    c_hi = rc("cedar", 5)
    hanji = rc("cream", 5)
    hanji_sh = rc("cream", 4)

    _fill(im, 2, 2, 14, 14, w_out)
    _fill(im, 3, 3, 13, 13, w_mid)
    _fill(im, 4, 4, 12, 12, hanji)
    # Subtle warm top shadow inside window niche
    _fill(im, 4, 4, 12, 5, hanji_sh)
    # Korean `띠살` horizontal triple-bar bands + fine vertical muntins
    for y in (5, 8, 10):
        _fill(im, 4, y, 12, y + 1, c_mid)
    for x in (6, 8, 10):
        _fill(im, x, 4, x + 1, 12, c_mid)
    # Highlighted timber sill
    _fill(im, 2, 12, 14, 13, c_hi)
    _fill(im, 2, 13, 14, 14, w_out)
    return im


def make_kr_win_shop_2x1() -> Image.Image:
    """Wide 2x1 Korean commercial sangga/cafe display window with subtle warm interior."""
    im = make_window_overlay("steel", "glass", style="shopfront_2x1", sill_ramp="concrete")
    # Add warm cafe/shop interior counter hint along bottom inside glass
    w_lo = rc("cedar", 2)
    w_hi = rc("yellow", 4)
    _fill(im, 4, 10, 14, 12, w_lo)
    _fill(im, 18, 10, 28, 12, w_lo)
    _set(im, 6, 9, w_hi); _set(im, 10, 9, w_hi)
    _set(im, 21, 9, w_hi); _set(im, 25, 9, w_hi)
    return im


# ---------------------------------------------------------------------------
# Bespoke Korean Doors (Transparent Flush Bottom-Row Overlays)
# ---------------------------------------------------------------------------

def make_kr_door_sangga_2x1() -> Image.Image:
    """Korean neighborhood sangga tempered-glass double door (`상가 강화유리 양개문`)."""
    im = make_door_overlay("steel", "glass", width_tiles=2, style="glass_auto", canopy_ramp="concrete")
    # Stainless steel push handles + brushed kickplates
    st_hi = rc("white", 5)
    st_mid = rc("steel", 4)
    _fill(im, 13, 7, 14, 11, st_hi)
    _fill(im, 18, 7, 19, 11, st_hi)
    _fill(im, 4, 12, 15, 14, st_mid)
    _fill(im, 17, 12, 28, 14, st_mid)
    return im


def make_kr_door_apt_2x1() -> Image.Image:
    """Korean apartment piloti/lobby security glass entrance (`공동현관 로비`) with keypad."""
    im = make_door_overlay("concrete", "steel", width_tiles=2, style="glass_auto", canopy_ramp="coolwhite")
    # Sleek architectural concrete portal surround + right-side intercom lobby phone (`로비폰`)
    c_hi = rc("coolwhite", 5)
    c_mid = rc("concrete", 4)
    st_dk = rc("steel", 1)
    led_g = rc("green", 4)
    _fill(im, 1, 1, 31, 3, c_hi)
    _fill(im, 2, 3, 4, 15, c_mid)
    _fill(im, 28, 3, 30, 15, c_mid)
    # Intercom keypad unit mounted on right pier
    _fill(im, 28, 7, 30, 11, st_dk)
    _set(im, 29, 8, led_g)
    _set(im, 29, 9, rc("coolwhite", 4))
    return im


def make_kr_door_villa_1x1() -> Image.Image:
    """Korean multi-family villa steel entry door (`빌라 방화문`) with digital keypad."""
    im = make_door_overlay("concrete", "steel", width_tiles=1, style="steel_apt", canopy_ramp="concrete")
    # Digital door-lock keypad dot
    _set(im, 11, 8, rc("ink", 0))
    _set(im, 11, 9, rc("blue", 4))
    return im


def make_kr_door_hanok_2x1() -> Image.Image:
    """Warm timber modern hanok double entrance door (`모던 한옥 카페 목재 쌍여닫이문`)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    dw_out = rc("darkwood", 1)
    wd_mid = rc("wood", 3)
    wd_hi = rc("wood", 5)
    cd_mid = rc("cedar", 4)
    cd_hi = rc("cedar", 5)
    hanji = rc("cream", 5)
    st_hi = rc("stone", 5)
    st_out = rc("stone", 0)
    iron = rc("kuro", 1)

    # Traditional timber lintel overhang canopy
    _fill(im, 1, 0, 31, 1, dw_out)
    _fill(im, 1, 1, 31, 3, wd_mid)
    _fill(im, 2, 1, 30, 2, cd_hi)
    _fill(im, 1, 3, 31, 4, dw_out)

    # Outer timber jambs
    _fill(im, 2, 3, 30, 15, dw_out)
    _fill(im, 3, 4, 29, 14, wd_mid)

    # Twin timber doors with upper hanji lattice & lower cedar panel
    for dx0, dx1 in ((4, 15), (17, 28)):
        _fill(im, dx0, 4, dx1, 14, cd_mid)
        # Upper hanji/glass lattice section
        _fill(im, dx0 + 1, 5, dx1 - 1, 10, hanji)
        _fill(im, dx0 + 1, 7, dx1 - 1, 8, wd_mid)
        for lx in range(dx0 + 3, dx1 - 1, 3):
            _fill(im, lx, 5, lx + 1, 10, wd_mid)
        # Lower solid cedar panel bevel
        _fill(im, dx0 + 1, 11, dx1 - 1, 13, wd_hi)
    # Center seam + traditional dark iron door ring handles (`문고리`)
    _fill(im, 15, 4, 17, 14, dw_out)
    _set(im, 14, 10, iron); _set(im, 17, 10, iron)
    _set(im, 14, 11, rc("yellow", 3)); _set(im, 17, 11, rc("yellow", 3))

    # Stone threshold step (`디딤돌`) flush on bottom row
    _fill(im, 1, 14, 31, 15, st_hi)
    _fill(im, 1, 15, 31, 16, st_out)
    return im


# ---------------------------------------------------------------------------
# Bespoke Korean Signs & Props (Transparent Overlays)
# ---------------------------------------------------------------------------

def make_kr_sign_sangga(bg_ramp: str, accent_ramp: str = "yellow") -> Image.Image:
    """Korean commercial sangga horizontal LED signboard (`가로형 상가 간판`)
    with crisp Hangul-inspired square-syllable pixel glyph rhythm.
    """
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    br = ramp(bg_ramp)
    b_out, b_lo, b_mid, b_hi = br[0], br[1], br[len(br) // 2], br[-1]
    txt = rc("white", 6)
    acc = rc(accent_ramp, 4)
    st_dk = rc("steel", 1)

    # Metal signboard frame
    _fill(im, 1, 2, 31, 14, st_dk)
    _fill(im, 2, 3, 30, 13, b_mid)
    _fill(im, 2, 3, 30, 4, b_hi)
    _fill(im, 2, 12, 30, 13, b_lo)

    # Left mini emblem square (characteristic of Korean mart/pharmacy/restaurant signs)
    _fill(im, 4, 5, 8, 11, acc)
    _fill(im, 5, 6, 7, 10, b_mid)
    _set(im, 6, 8, txt)

    # 4 Hangul-inspired square syllable blocks (3x5 pixel glyphs with consonant/vowel rhythm)
    glyphs = [
        # Syllable block 1 (e.g., ㅁ/ㄱ+ㅏ shape)
        [(0, 0), (1, 0), (2, 0), (0, 1), (2, 1), (0, 2), (1, 2), (2, 2), (1, 3), (0, 4), (1, 4), (2, 4)],
        # Syllable block 2 (e.g., ㅅ/ㅇ+ㅗ shape)
        [(1, 0), (0, 1), (2, 1), (0, 2), (1, 2), (2, 2), (1, 3), (0, 4), (1, 4), (2, 4)],
        # Syllable block 3 (e.g., ㅂ+ㅓ shape)
        [(0, 0), (2, 0), (0, 1), (1, 1), (2, 1), (0, 2), (2, 2), (2, 3), (0, 4), (1, 4), (2, 4)],
        # Syllable block 4 (e.g., ㅎ/ㄱ+ㅣ shape)
        [(0, 0), (1, 0), (2, 0), (2, 1), (0, 2), (1, 2), (2, 2), (0, 3), (2, 3), (0, 4), (2, 4)],
    ]
    for idx, pts in enumerate(glyphs):
        gx = 10 + idx * 5
        for dx, dy in pts:
            _set(im, gx + dx, 5 + dy, txt)
    # Bottom drop shadow
    _fill(im, 2, 14, 30, 15, b_out)
    return im


def make_kr_sign_vert_1x2() -> Image.Image:
    """Classic Korean vertical protruding sangga signboard (`돌출 세로 간판`)."""
    im = Image.new("RGBA", (16, 32), TRANSPARENT)
    st_dk = rc("steel", 1)
    st_mid = rc("steel", 4)
    b_out = rc("blue", 0)
    b_mid = rc("blue", 3)
    b_hi = rc("blue", 4)
    w_bg = rc("white", 5)
    r_acc = rc("red", 3)
    txt_dk = rc("navy", 1)
    txt_w = rc("white", 6)

    # Side mounting brackets connecting to wall on left edge (grounded)
    _fill(im, 0, 5, 4, 7, st_dk)
    _fill(im, 0, 6, 4, 7, st_mid)
    _fill(im, 0, 24, 4, 26, st_dk)
    _fill(im, 0, 25, 4, 26, st_mid)

    # Vertical signboard casing
    _fill(im, 3, 1, 14, 31, st_dk)
    # Top colored header cap
    _fill(im, 4, 2, 13, 10, b_mid)
    _fill(im, 4, 2, 13, 3, b_hi)
    _fill(im, 6, 4, 11, 5, txt_w)
    _fill(im, 6, 6, 11, 8, txt_w)
    _set(im, 8, 7, b_mid)

    # Bright white middle body with stacked Hangul-block pixel syllables
    _fill(im, 4, 10, 13, 25, w_bg)
    for sy in (12, 17, 21):
        _fill(im, 6, sy, 11, sy + 1, txt_dk)
        _fill(im, 6, sy + 1, 8, sy + 3, txt_dk)
        _fill(im, 10, sy + 1, 11, sy + 3, txt_dk)
        _fill(im, 6, sy + 3, 11, sy + 4, txt_dk)

    # Red accent footer badge
    _fill(im, 4, 25, 13, 30, r_acc)
    _fill(im, 6, 27, 11, 28, txt_w)
    _fill(im, 4, 30, 13, 31, b_out)
    return im


def make_kr_prop_oktapbang_2x2() -> Image.Image:
    """Bespoke 32x32 Korean rooftop oktapbang penthouse (`옥탑방`)!

    Features a sloped corrugated green roof (`midori` + `steel` eave), cozy
    coolwhite plastered walls, sliding veranda window, steel side door, tiny
    rooftop potted plant/AC box, and grounded base shadow for `kr_deck_green_*`.
    """
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    m_out = rc("midori", 0)
    m_dk = rc("midori", 1)
    m_lo = rc("midori", 2)
    m_mid = rc("midori", 3)
    m_hi = rc("midori", 4)
    m_top = rc("midori", 5)

    w_out = rc("concrete", 0)
    w_lo = rc("coolwhite", 2)
    w_mid = rc("coolwhite", 4)
    w_hi = rc("white", 5)

    st_out = rc("steel", 0)
    st_dk = rc("steel", 1)
    st_mid = rc("steel", 3)
    st_hi = rc("steel", 5)
    gl_dk = rc("glass", 1)
    gl_mid = rc("glass", 3)
    gl_hi = rc("glass", 5)

    # 1. Sloped 3/4 corrugated green roof (y=2..14)
    _fill(im, 2, 2, 30, 14, m_out)
    _fill(im, 3, 3, 29, 4, st_hi)  # steel ridge cap
    for y in range(4, 13):
        for x in range(3, 29):
            if x % 3 == 0:
                _set(im, x, y, m_lo)
            elif x % 3 == 1:
                _set(im, x, y, m_top if y < 6 else m_hi)
            else:
                _set(im, x, y, m_mid)
    # Crisp roof eave fascia & under-eave cast shadow
    _fill(im, 2, 12, 30, 13, st_hi)
    _fill(im, 2, 13, 30, 14, m_dk)
    _fill(im, 3, 14, 29, 15, m_out)

    # 2. Oktapbang main plastered body (y=15..29)
    _fill(im, 3, 15, 29, 30, w_out)
    _fill(im, 4, 15, 28, 29, w_mid)
    _fill(im, 4, 15, 28, 17, w_lo)  # shadow cast by roof eave
    _fill(im, 4, 17, 6, 29, w_hi)   # top-left sunlit corner highlight
    _fill(im, 26, 17, 28, 29, w_lo) # right shade

    # 3. Miniature sliding veranda window on left (x=6..15, y=18..25)
    _fill(im, 6, 18, 15, 25, st_dk)
    _fill(im, 7, 19, 14, 24, gl_mid)
    _fill(im, 7, 19, 14, 20, gl_dk)
    _fill(im, 10, 19, 11, 24, w_hi)
    _set(im, 8, 22, gl_hi); _set(im, 12, 21, gl_hi)
    _fill(im, 6, 24, 15, 25, w_hi)  # window sill

    # 4. Steel rooftop entry door on right (x=18..25, y=18..29)
    _fill(im, 18, 18, 25, 29, st_out)
    _fill(im, 19, 19, 24, 28, st_mid)
    _fill(im, 20, 20, 23, 23, gl_dk)
    _set(im, 21, 21, gl_hi)
    _set(im, 23, 25, rc("yellow", 4))  # brass knob

    # 5. Cute Korean rooftop red plastic planter pot tucked beside wall (x=15..18, y=26..29)
    _fill(im, 15, 27, 18, 29, rc("red", 3))
    _set(im, 16, 26, rc("foliage", 5))
    _set(im, 17, 26, rc("foliage", 4))

    # 6. Grounded concrete plinth & contact shadow along bottom
    _fill(im, 3, 29, 29, 30, rc("concrete", 2))
    _fill(im, 3, 30, 29, 31, rc("ink", 1))
    return im


def make_kr_prop_tank_steel() -> Image.Image:
    """Bespoke 16x16 Korean stainless cylindrical rooftop water tank (`스테인리스 물탱크`)."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    st_out = rc("steel", 0)
    st_dk = rc("steel", 1)
    st_lo = rc("steel", 2)
    st_mid = rc("steel", 4)
    st_hi = rc("steel", 6)
    w_spec = rc("white", 6)

    # Grounded steel frame legs (y=12..15)
    _fill(im, 3, 12, 5, 15, st_out)
    _fill(im, 11, 12, 13, 15, st_out)
    _fill(im, 5, 13, 11, 14, st_dk)  # horizontal cross-brace

    # Conical stainless top dome (y=1..4)
    _fill(im, 6, 1, 10, 2, st_out)
    _fill(im, 4, 2, 12, 4, st_out)
    _fill(im, 5, 2, 11, 4, st_hi)
    _fill(im, 6, 2, 8, 4, w_spec)

    # Cylindrical stainless tank drum (y=4..13) with vertical metallic specular band
    _fill(im, 3, 4, 13, 13, st_out)
    for y in range(4, 12):
        _set(im, 4, y, st_mid)
        _set(im, 5, y, st_hi)
        _set(im, 6, y, w_spec)
        _set(im, 7, y, st_hi)
        _set(im, 8, y, st_mid)
        _set(im, 9, y, st_mid)
        _set(im, 10, y, st_lo)
        _set(im, 11, y, st_dk)
    # Reinforcement stainless hoops
    _fill(im, 4, 6, 12, 7, st_lo)
    _set(im, 6, 6, st_hi)
    _fill(im, 4, 9, 12, 10, st_lo)
    _set(im, 6, 9, st_hi)
    return im


def make_kr_prop_apt_num_1x1() -> Image.Image:
    """Bespoke 16x16 Korean apartment dong number plate (`아파트 101동 번호판`)."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    n_out = rc("navy", 0)
    n_dk = rc("navy", 1)
    b_mid = rc("blue", 3)
    b_hi = rc("blue", 4)
    w_hi = rc("white", 6)
    cw_lo = rc("coolwhite", 2)
    cw_mid = rc("coolwhite", 4)

    # Wall-mounted architectural dong plate (x=2..14, y=2..14)
    _fill(im, 2, 2, 14, 14, n_out)
    _fill(im, 3, 3, 13, 13, w_hi)
    # Top blue brand accent stripe (classic Korean apartment complex band)
    _fill(im, 3, 3, 13, 5, b_mid)
    _fill(im, 3, 3, 13, 4, b_hi)
    # Subtle lower bevel
    _fill(im, 3, 12, 13, 13, cw_mid)
    _fill(im, 3, 14, 14, 15, cw_lo)

    # Crisp 3x5 pixel numerals "101" in deep navy (y=6..11)
    # Left '1' at x=4
    _fill(im, 4, 6, 5, 11, n_dk)
    # Middle '0' at x=6..9
    _fill(im, 6, 6, 9, 11, n_dk)
    _fill(im, 7, 7, 8, 10, w_hi)
    # Right '1' at x=10
    _fill(im, 10, 6, 11, 11, n_dk)
    # Tiny red/blue Korean '동' accent dot at x=12
    _set(im, 12, 10, b_mid)
    return im


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------

def build_all_kr_parts() -> dict[str, Any]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    parts: list[tuple[str, str, Image.Image]] = []  # (id, family, image)

    # 1. Flat parapet roof decks (9-slice x 3 = 30 tiles)
    deck_specs: list[tuple[str, dict[str, Image.Image]]] = [
        ("kr_deck_green", build_kr_deck_green()),
        ("kr_deck_conc", make_parapet_deck_9slice("concrete", "coolwhite", deck_style="concrete", parapet_thick=3, trim_ramp="white")),
        ("kr_deck_tile", make_parapet_deck_9slice("tile", "concrete", deck_style="tile", parapet_thick=3, trim_ramp="coolwhite")),
    ]
    for prefix, tiles in deck_specs:
        for suf, im in tiles.items():
            parts.append((f"{prefix}_{suf}", "deck", im))

    # 2. Sloped 3/4 roofs (10 tiles x 3 = 30 tiles)
    roof_specs: list[tuple[str, dict[str, Image.Image]]] = [
        ("kr_roof_hanok", build_kr_roof_hanok()),
        ("kr_roof_metal_green", make_sloped_roof_set("midori", "steel", pattern="corrugated")),
        ("kr_roof_terracotta", make_sloped_roof_set("rooftile", "stone", pattern="terracotta")),
    ]
    for prefix, tiles in roof_specs:
        for suf, im in tiles.items():
            parts.append((f"{prefix}_{suf}", "roof", im))

    # 3. Wall sets (7 tiles x 5 = 35 tiles)
    wall_specs: list[tuple[str, dict[str, Image.Image]]] = [
        ("kr_wall_brick", build_kr_wall_brick()),
        ("kr_wall_apt", build_kr_wall_apt()),
        ("kr_wall_sangga", make_wall_set("cream", "concrete", texture="tile_grid", plinth_ramp="stone")),
        ("kr_wall_glass", build_kr_wall_glass()),
        ("kr_wall_hanok", build_kr_wall_hanok()),
    ]
    for prefix, tiles in wall_specs:
        for suf, im in tiles.items():
            parts.append((f"{prefix}_{suf}", "wall", im))

    # 4. Windows (transparent overlays = 7 parts)
    parts.extend([
        ("kr_win_veranda", "window", make_kr_win_veranda()),
        ("kr_win_casement", "window", make_window_overlay("steel", "glass", style="casement", sill_ramp="concrete")),
        ("kr_win_casement_lit", "window", make_window_overlay("steel", "glass", style="casement", sill_ramp="concrete", lit=True)),
        ("kr_win_ribbon", "window", make_window_overlay("steel", "glass", style="ribbon", sill_ramp="coolwhite")),
        ("kr_win_balc", "window", make_window_overlay("coolwhite", "glass", style="balcony_french", sill_ramp="steel")),
        ("kr_win_shop_2x1", "window", make_kr_win_shop_2x1()),
        ("kr_win_hanok_lattice", "window", make_kr_win_hanok_lattice()),
    ])

    # 5. Doors (transparent flush bottom-row overlays = 5 parts)
    parts.extend([
        ("kr_door_sangga_2x1", "door", make_kr_door_sangga_2x1()),
        ("kr_door_apt_2x1", "door", make_kr_door_apt_2x1()),
        ("kr_door_villa_1x1", "door", make_kr_door_villa_1x1()),
        ("kr_door_shutter_2x1", "door", make_door_overlay("concrete", "steel", width_tiles=2, style="shutter", canopy_ramp="steel")),
        ("kr_door_hanok_2x1", "door", make_kr_door_hanok_2x1()),
    ])

    # 6. Awnings & Signs & Props (transparent overlays = 14 parts)
    parts.extend([
        ("kr_awning_blue_2x1", "awning", make_awning_overlay("blue", "white", width_tiles=2, striped=True)),
        ("kr_awning_red_2x1", "awning", make_awning_overlay("red", "cream", width_tiles=2, striped=True)),
        ("kr_awning_orange_2x1", "awning", make_awning_overlay("orange", "white", width_tiles=2, striped=True)),
        ("kr_sign_sangga_red_2x1", "sign", make_kr_sign_sangga("red", "yellow")),
        ("kr_sign_sangga_blue_2x1", "sign", make_kr_sign_sangga("blue", "white")),
        ("kr_sign_sangga_green_2x1", "sign", make_kr_sign_sangga("green", "yellow")),
        ("kr_sign_vert_1x2", "sign", make_kr_sign_vert_1x2()),
        ("kr_prop_oktapbang_2x2", "prop", make_kr_prop_oktapbang_2x2()),
        ("kr_prop_hvac", "prop", make_rooftop_prop("hvac", "coolwhite", "steel")),
        ("kr_prop_tank_steel", "prop", make_kr_prop_tank_steel()),
        ("kr_prop_apt_num_1x1", "prop", make_kr_prop_apt_num_1x1()),
        ("kr_prop_solar_2x1", "prop", make_rooftop_prop("solar", "steel", "concrete")),
        ("kr_prop_antenna", "prop", make_rooftop_prop("antenna_unit", "steel", "concrete")),
        ("kr_prop_chimney", "prop", make_rooftop_prop("chimney", "brick", "concrete")),
    ])

    # Verify, save, and build parts_index.json
    lib = ModernPartLibrary(regions=[])
    index_entries: list[dict[str, Any]] = []
    seen: set[str] = set()
    by_family: dict[str, list[str]] = {}

    for pid, fam, im in parts:
        assert pid.startswith("kr_"), f"Part '{pid}' must be prefixed with kr_"
        assert pid not in seen, f"Duplicate part id '{pid}'"
        seen.add(pid)
        out_path = OUT_DIR / f"{pid}.png"
        save_modern_part(im, out_path, check_dark0=True)
        info = verify_modern_part(im, pid)
        role = lib._infer_role(pid)
        index_entries.append({
            "id": pid,
            "file": f"{pid}.png",
            "family": fam,
            "role": role,
            "w": info["w"],
            "h": info["h"],
            "opaquePx": info["opaquePx"],
            "dark0Ratio": info["dark0Ratio"],
        })
        by_family.setdefault(fam, []).append(pid)

    index_doc = {
        "region": "kr",
        "title": "Korea Shared 16px Modular Parts",
        "palette": "harness/building-gen/palettes/fable-city.json",
        "count": len(index_entries),
        "familyCounts": {k: len(v) for k, v in by_family.items()},
        "families": {
            "decks": ["kr_deck_green", "kr_deck_conc", "kr_deck_tile"],
            "roofs": ["kr_roof_hanok", "kr_roof_metal_green", "kr_roof_terracotta"],
            "walls": ["kr_wall_brick", "kr_wall_apt", "kr_wall_sangga", "kr_wall_glass", "kr_wall_hanok"],
            "windows": by_family.get("window", []),
            "doors": by_family.get("door", []),
            "awnings": by_family.get("awning", []),
            "signs": by_family.get("sign", []),
            "props": by_family.get("prop", []),
        },
        "parts": index_entries,
    }
    (OUT_DIR / "parts_index.json").write_text(
        json.dumps(index_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"[shared_kr] OK: generated {len(index_entries)} verified parts in {OUT_DIR}")
    for fam, ids in by_family.items():
        print(f"  - {fam}: {len(ids)}")
    return index_doc


if __name__ == "__main__":
    build_all_kr_parts()
