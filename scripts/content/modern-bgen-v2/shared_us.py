"""USA (`us`) Shared Regional 16px Modular Part Library for Global Modern 2,000 Catalog (`modern_city`).

Generates verified 16px modular PNG parts (all prefixed `us_`) into
`tiledata/modern-city/global2000/shared_parts/us/` plus `parts_index.json`.

Strictly enforces:
- Locked `fable-city.json` palette (pv=0, #000000=0px)
- Binary alpha (av=0)
- 16px grid alignment & top-left directional sunlight
- Grounded silhouettes (no floating disconnected pixels)
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from PIL import Image

from building_gen.modern2000_lib import (
    SHARED_PARTS_ROOT,
    TRANSPARENT,
    ModernPartLibrary,
    ramp,
    rc,
    save_modern_part,
    verify_modern_part,
)
from building_gen.modern_art_primitives import (
    _fill,
    _set,
    make_awning_overlay,
    make_parapet_deck_9slice,
    make_rooftop_prop,
    make_sloped_roof_set,
    make_wall_set,
)

OUT_DIR: Path = SHARED_PARTS_ROOT / "us"


# ---------------------------------------------------------------------------
# 1. Flat Parapet Roof Decks (3 families x 10 tiles = 30)
# ---------------------------------------------------------------------------

def build_deck_tar() -> dict[str, Image.Image]:
    """NYC tar-and-gravel roof with red-brick parapet & limestone coping."""
    tiles = make_parapet_deck_9slice(
        "asphalt", "brick", deck_style="gravel", parapet_thick=3, trim_ramp="stone",
    )
    # Add NYC limestone cornice dentils along south parapet & subtle tar patch on cB
    st_hi, st_mid, br_dk = rc("stone", 5), rc("stone", 3), rc("brick", 1)
    for k in ("sw", "s", "se"):
        im = tiles[k]
        x0 = 2 if k == "sw" else 0
        x1 = 14 if k == "se" else 16
        for x in range(x0, x1, 3):
            _set(im, x, 13, st_hi)
            if x + 1 < x1:
                _set(im, x + 1, 14, br_dk)
        if k == "s":
            _fill(im, 0, 12, 16, 13, st_mid)
    # Roof tar seam + access hatch accent on cB
    cb = tiles["cB"]
    _fill(cb, 3, 3, 12, 11, rc("asphalt", 1))
    _fill(cb, 4, 4, 11, 10, rc("steel", 3))
    _fill(cb, 4, 4, 11, 5, rc("steel", 5))
    _fill(cb, 5, 5, 10, 9, rc("steel", 2))
    _set(cb, 8, 7, rc("steel", 5))
    return tiles


def build_deck_conc() -> dict[str, Image.Image]:
    """Downtown high-rise concrete roof deck with pale limestone parapet."""
    tiles = make_parapet_deck_9slice(
        "concrete", "stone", deck_style="concrete", parapet_thick=3, trim_ramp="cream",
    )
    cr_hi, cr_mid, st_lo = rc("cream", 5), rc("cream", 3), rc("stone", 2)
    for k in ("sw", "s", "se"):
        im = tiles[k]
        x0 = 2 if k == "sw" else 0
        x1 = 14 if k == "se" else 16
        _fill(im, x0, 12, x1, 13, cr_hi)
        for x in range(x0, x1, 4):
            _set(im, x, 13, st_lo)
            if x + 2 < x1:
                _set(im, x + 2, 13, cr_mid)
    return tiles


def build_deck_metal() -> dict[str, Image.Image]:
    """Warehouse / retro diner standing-seam steel deck with chrome parapet."""
    tiles = make_parapet_deck_9slice(
        "steel", "concrete", deck_style="metal", parapet_thick=3, trim_ramp="coolwhite",
    )
    cw_hi, cw_mid, st_dk = rc("coolwhite", 5), rc("coolwhite", 3), rc("steel", 1)
    for k in ("sw", "s", "se"):
        im = tiles[k]
        x0 = 2 if k == "sw" else 0
        x1 = 14 if k == "se" else 16
        _fill(im, x0, 12, x1, 13, cw_hi)
        _fill(im, x0, 13, x1, 14, cw_mid)
        for x in range(x0, x1, 4):
            _set(im, x, 14, st_dk)
    return tiles


# ---------------------------------------------------------------------------
# 2. Sloped 3/4 Roofs (3 families x 10 tiles = 30)
# ---------------------------------------------------------------------------

def build_roof_shingle() -> dict[str, Image.Image]:
    """Suburban American asphalt/wood shingle roof with white eave gutter."""
    tiles = make_sloped_roof_set("asphalt", "wood", pattern="shingle")
    w_hi, w_mid, w_lo, a_out = rc("white", 6), rc("white", 4), rc("coolwhite", 2), rc("asphalt", 0)
    for k in ("eave_l", "eave_m", "eave_r"):
        im = tiles[k]
        x0 = 2 if k == "eave_l" else 0
        x1 = 14 if k == "eave_r" else 16
        _fill(im, x0, 12, x1, 13, w_hi)
        _fill(im, x0, 13, x1, 14, w_mid)
        _fill(im, x0, 14, x1, 15, w_lo)
        _fill(im, x0, 15, x1, 16, a_out)
    return tiles


def build_roof_red() -> dict[str, Image.Image]:
    """American barn & colonial brick-red roof with crisp white bargeboard & eaves."""
    tiles = make_sloped_roof_set("brick", "white", pattern="shingle")
    w_hi, w_mid, b_out = rc("white", 6), rc("white", 4), rc("brick", 0)
    for k in ("eave_l", "eave_m", "eave_r"):
        im = tiles[k]
        x0 = 2 if k == "eave_l" else 0
        x1 = 14 if k == "eave_r" else 16
        _fill(im, x0, 12, x1, 13, w_hi)
        _fill(im, x0, 13, x1, 14, w_mid)
        _fill(im, x0, 15, x1, 16, b_out)
    for k in ("ridge_l", "slope_l", "eave_l"):
        y0 = 3 if k == "ridge_l" else 0
        _fill(tiles[k], 2, y0, 3, 15, w_hi)
    for k in ("ridge_r", "slope_r", "eave_r"):
        y0 = 3 if k == "ridge_r" else 0
        _fill(tiles[k], 13, y0, 14, 15, w_mid)
    return tiles


def build_roof_slate() -> dict[str, Image.Image]:
    """New England blue-gray slate roof with pale trim flashing."""
    tiles = make_sloped_roof_set("tile", "coolwhite", pattern="slate")
    cw_hi, cw_lo, t_out = rc("coolwhite", 5), rc("coolwhite", 2), rc("tile", 0)
    for k in ("eave_l", "eave_m", "eave_r"):
        im = tiles[k]
        x0 = 2 if k == "eave_l" else 0
        x1 = 14 if k == "eave_r" else 16
        _fill(im, x0, 12, x1, 13, cw_hi)
        _fill(im, x0, 13, x1, 14, cw_lo)
        _fill(im, x0, 15, x1, 16, t_out)
    return tiles


# ---------------------------------------------------------------------------
# 3. Wall Sets (6 families x 7 tiles = 42)
# ---------------------------------------------------------------------------

def build_wall_brownstone() -> dict[str, Image.Image]:
    """Brooklyn brownstone & red-brick tenement wall with rusticated sandstone base."""
    tiles = make_wall_set("brick", "stone", texture="brick", plinth_ramp="stone")
    st_out, st_dk, st_lo, st_mid, st_hi = (
        rc("stone", 0), rc("stone", 1), rc("stone", 2), rc("stone", 3), rc("stone", 5),
    )
    # Ground floor: rusticated brownstone sandstone ashlar blocks y=8..15
    for k in ("gf_l", "gf_m", "gf_r"):
        im = tiles[k]
        _fill(im, 0, 7, 16, 8, st_hi)   # water-table stone ledge
        _fill(im, 0, 8, 16, 9, st_dk)
        for y in range(9, 15):
            row = (y - 9) // 3
            off = (row % 2) * 4
            for x in range(16):
                if (y - 9) % 3 == 2 or (x + off) % 8 == 7:
                    _set(im, x, y, st_dk)
                elif (y - 9) % 3 == 0:
                    _set(im, x, y, st_hi if (x + row) % 4 != 0 else st_mid)
                else:
                    _set(im, x, y, st_mid if (x + y) % 5 != 0 else st_lo)
        _fill(im, 0, 15, 16, 16, st_out)
        if k == "gf_l":
            _fill(im, 0, 0, 1, 16, st_out)
            _fill(im, 1, 0, 2, 15, st_hi)
        elif k == "gf_r":
            _fill(im, 14, 0, 15, 15, st_dk)
            _fill(im, 15, 0, 16, 16, st_out)
    # Subtle cornice highlight on upper walls
    for k in ("l", "mA", "mB", "r"):
        im = tiles[k]
        _fill(im, 1 if k == "l" else 0, 0, 15 if k == "r" else 16, 1, rc("stone", 5))
    return tiles


def build_wall_clapboard() -> dict[str, Image.Image]:
    """Suburban American white clapboard wood siding with corner boards & brick foundation."""
    tiles = make_wall_set("white", "coolwhite", texture="wood_siding", plinth_ramp="brick")
    w_hi, w_mid, cw_lo, w_out = rc("white", 6), rc("white", 4), rc("coolwhite", 2), rc("white", 0)
    # Crisp vertical American clapboard corner boards on left/right edges
    for k in ("l", "gf_l"):
        im = tiles[k]
        h_lim = 11 if k == "gf_l" else 15
        _fill(im, 0, 0, 1, h_lim, w_out)
        _fill(im, 1, 0, 3, h_lim, w_hi)
        _fill(im, 3, 0, 4, h_lim, cw_lo)
    for k in ("r", "gf_r"):
        im = tiles[k]
        h_lim = 11 if k == "gf_r" else 15
        _fill(im, 12, 0, 13, h_lim, cw_lo)
        _fill(im, 13, 0, 15, h_lim, w_mid)
        _fill(im, 15, 0, 16, h_lim, w_out)
    return tiles


def build_wall_suburb_blue() -> dict[str, Image.Image]:
    """Cape Cod / coastal blue wood siding with white corner trim & stone foundation."""
    tiles = make_wall_set("tile", "white", texture="wood_siding", plinth_ramp="stone")
    w_hi, w_mid, t_out, t_dk = rc("white", 6), rc("white", 4), rc("tile", 0), rc("tile", 1)
    for k in ("l", "gf_l"):
        im = tiles[k]
        h_lim = 11 if k == "gf_l" else 15
        _fill(im, 0, 0, 1, h_lim, t_out)
        _fill(im, 1, 0, 3, h_lim, w_hi)
        _fill(im, 3, 0, 4, h_lim, t_dk)
    for k in ("r", "gf_r"):
        im = tiles[k]
        h_lim = 11 if k == "gf_r" else 15
        _fill(im, 12, 0, 13, h_lim, t_dk)
        _fill(im, 13, 0, 15, h_lim, w_mid)
        _fill(im, 15, 0, 16, h_lim, t_out)
    return tiles


def build_wall_artdeco() -> dict[str, Image.Image]:
    """Manhattan Art Deco cream limestone with fluted piers & bronze geometric frieze."""
    tiles = make_wall_set("cream", "stone", texture="stone_ashlar", plinth_ramp="asphalt")
    cr_hi, cr_lo, cr_mid = rc("cream", 6), rc("cream", 2), rc("cream", 4)
    au_hi, au_mid, au_lo = rc("yellow", 4), rc("orange", 3), rc("wood", 2)
    for k in ("l", "mA", "mB", "r"):
        im = tiles[k]
        x0 = 2 if k == "l" else 0
        x1 = 14 if k == "r" else 16
        # Art Deco stepped bronze/gold geometric spandrel frieze at y=1..2
        _fill(im, x0, 1, x1, 3, au_lo)
        for x in range(x0, x1):
            if x % 4 in (1, 2):
                _set(im, x, 1, au_hi)
            if x % 4 == 0:
                _set(im, x, 2, au_mid)
        # Subtle vertical limestone fluting on piers
        if k == "l":
            _fill(im, 1, 0, 2, 16, cr_hi)
            _fill(im, 2, 0, 3, 16, cr_lo)
            _fill(im, 3, 0, 4, 16, cr_hi)
        elif k == "r":
            _fill(im, 12, 0, 13, 16, cr_mid)
            _fill(im, 13, 0, 14, 16, cr_lo)
    # Polished dark granite base with brass trim band on gf
    for k in ("gf_l", "gf_m", "gf_r"):
        im = tiles[k]
        x0 = 1 if k == "gf_l" else 0
        x1 = 15 if k == "gf_r" else 16
        _fill(im, x0, 10, x1, 11, au_hi)
        _fill(im, x0, 11, x1, 12, au_lo)
    return tiles


def build_wall_glass() -> dict[str, Image.Image]:
    """American downtown skyscraper blue curtain-glass & steel mullion wall."""
    tiles = make_wall_set("glass", "steel", texture="curtain_glass", plinth_ramp="steel")
    gl_spec, gl_hi, st_hi = rc("glass", 6), rc("glass", 5), rc("steel", 5)
    # Crisp sky reflection streaks on mA / mB
    for k, shift in (("mA", 0), ("mB", 3)):
        im = tiles[k]
        for i in range(4):
            _set(im, (2 + shift + i) % 15 + 1, 3 + i, gl_spec)
            _set(im, (3 + shift + i) % 15 + 1, 3 + i, gl_hi)
    for k in ("gf_l", "gf_m", "gf_r"):
        im = tiles[k]
        _fill(im, 1 if k == "gf_l" else 0, 11, 15 if k == "gf_r" else 16, 12, st_hi)
    return tiles


def build_wall_diner() -> dict[str, Image.Image]:
    """1950s American stainless-steel retro diner wall with cherry-red racing stripes."""
    tiles = make_wall_set("steel", "red", texture="corrugated", plinth_ramp="steel")
    st_out, st_dk, st_mid, st_hi, st_top = (
        rc("steel", 0), rc("steel", 2), rc("steel", 4), rc("steel", 5), rc("white", 6),
    )
    rd_out, rd_mid, rd_hi = rc("red", 0), rc("red", 3), rc("red", 4)
    for k, im in tiles.items():
        is_gf = k.startswith("gf_")
        is_l = k.endswith("l")
        is_r = k.endswith("r")
        # Horizontal fluted brushed stainless steel body
        for y in range(16):
            for x in range(16):
                if y % 3 == 0:
                    _set(im, x, y, st_hi if (x + y) % 5 != 0 else st_top)
                elif y % 3 == 1:
                    _set(im, x, y, st_mid)
                else:
                    _set(im, x, y, st_dk)
        # Signature 1950s cherry-red enamel racing stripe + chrome beading
        _fill(im, 0, 0, 16, 1, st_top)
        _fill(im, 0, 1, 16, 2, rd_hi)
        _fill(im, 0, 2, 16, 3, rd_mid)
        _fill(im, 0, 3, 16, 4, rd_out)
        _fill(im, 0, 4, 16, 5, st_top)
        if is_gf:
            # Lower red accent stripe + polished steel kickplate plinth
            _fill(im, 0, 10, 16, 11, rd_hi)
            _fill(im, 0, 11, 16, 12, rd_out)
            _fill(im, 0, 12, 16, 13, st_top)
            _fill(im, 0, 13, 16, 15, st_dk)
            _fill(im, 0, 15, 16, 16, st_out)
        else:
            _fill(im, 0, 14, 16, 15, st_top)
            _fill(im, 0, 15, 16, 16, st_out)
        if is_l:
            _fill(im, 0, 0, 1, 16, st_out)
            _fill(im, 1, 0, 2, 15, st_top)
        elif is_r:
            _fill(im, 14, 0, 15, 15, st_dk)
            _fill(im, 15, 0, 16, 16, st_out)
    return tiles


# ---------------------------------------------------------------------------
# 4. Windows (7 bespoke American windows)
# ---------------------------------------------------------------------------

def make_us_win_sash(*, lit: bool = False) -> Image.Image:
    """Classic American 6-over-6 double-hung sash window (16x16)."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    f_out = rc("coolwhite", 0)
    f_lo = rc("coolwhite", 2)
    f_hi = rc("white", 6)
    s_hi = rc("white", 5)
    s_lo = rc("stone", 2)

    if lit:
        g_dk, g_mid, g_hi = rc("orange", 2), rc("yellow", 4), rc("yellow", 5)
    else:
        g_dk, g_mid, g_hi = rc("glass", 1), rc("glass", 3), rc("glass", 5)

    # Projecting top lintel cap
    _fill(im, 2, 1, 14, 2, f_hi)
    _fill(im, 2, 2, 14, 3, f_out)
    # Outer white casing
    _fill(im, 3, 2, 13, 13, f_out)
    _fill(im, 3, 3, 4, 12, f_hi)
    _fill(im, 12, 3, 13, 12, f_lo)
    # Recessed upper sash (slightly deeper shadow)
    _fill(im, 4, 3, 12, 7, g_mid)
    _fill(im, 4, 3, 12, 5, g_dk)
    # Lower sash
    _fill(im, 4, 8, 12, 12, g_mid)
    # Classic double-hung horizontal meeting rail (thick 2px with highlight)
    _fill(im, 4, 7, 12, 8, f_hi)
    _fill(im, 4, 8, 12, 9, f_out)
    # Vertical center muntin
    _fill(im, 7, 3, 9, 12, f_hi)
    _fill(im, 8, 3, 9, 12, f_lo)
    # Glass reflections / warm glow highlights
    _set(im, 5, 5, g_hi)
    _set(im, 6, 4, g_hi)
    _set(im, 5, 10, g_hi)
    _set(im, 10, 10, g_hi)
    _set(im, 10, 5, g_hi)
    # Projecting sill + under-sill shadow
    _fill(im, 2, 12, 14, 13, s_hi)
    _fill(im, 2, 13, 14, 14, s_lo)
    _fill(im, 3, 14, 13, 15, rc("ink", 1))
    return im


def make_us_win_arched() -> Image.Image:
    """Brooklyn brownstone / Beaux-Arts stone arched window with keystone (16x16)."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    st_out, st_lo, st_mid, st_hi = rc("stone", 0), rc("stone", 2), rc("stone", 4), rc("stone", 6)
    gl_dk, gl_mid, gl_hi = rc("glass", 1), rc("glass", 3), rc("glass", 5)

    # Semicircular carved limestone arch surround
    _fill(im, 5, 1, 11, 2, st_out)
    _fill(im, 3, 2, 13, 4, st_out)
    _fill(im, 2, 4, 14, 13, st_out)
    _fill(im, 4, 2, 12, 4, st_mid)
    _fill(im, 3, 4, 13, 12, st_mid)
    # Keystone at arch crown
    _fill(im, 7, 1, 9, 4, st_hi)
    _set(im, 7, 1, st_out)
    _set(im, 8, 1, st_out)
    # Arched recessed glass opening
    _fill(im, 5, 3, 11, 5, gl_dk)
    _fill(im, 4, 5, 12, 12, gl_mid)
    _fill(im, 4, 5, 12, 6, gl_dk)
    # Transom bar + vertical mullion
    _fill(im, 4, 6, 12, 7, st_hi)
    _fill(im, 7, 3, 9, 12, st_lo)
    _set(im, 5, 9, gl_hi)
    _set(im, 6, 8, gl_hi)
    _set(im, 10, 8, gl_hi)
    # Sill + twin brackets
    _fill(im, 2, 12, 14, 13, st_hi)
    _fill(im, 2, 13, 14, 14, st_lo)
    _fill(im, 3, 14, 5, 15, st_out)
    _fill(im, 11, 14, 13, 15, st_out)
    return im


def make_us_win_ribbon() -> Image.Image:
    """Mid-century / modern American continuous steel-framed ribbon window (16x16)."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    st_out, st_lo, st_mid, st_hi = rc("steel", 0), rc("steel", 2), rc("steel", 4), rc("steel", 6)
    gl_dk, gl_mid, gl_hi, gl_sp = rc("glass", 1), rc("glass", 3), rc("glass", 5), rc("glass", 6)

    _fill(im, 0, 2, 16, 14, st_out)
    _fill(im, 0, 3, 16, 4, st_hi)
    _fill(im, 0, 4, 16, 12, gl_mid)
    _fill(im, 0, 4, 16, 6, gl_dk)
    # Sky specular streaks
    for sx in (2, 7, 12):
        _set(im, sx, 9, gl_hi)
        _set(im, sx + 1, 8, gl_hi)
        _set(im, sx + 1, 7, gl_sp)
    # Sleek aluminum mullions
    for mx in (5, 11):
        _fill(im, mx, 3, mx + 1, 12, st_mid)
    _fill(im, 0, 12, 16, 13, st_hi)
    _fill(im, 0, 13, 16, 14, st_lo)
    return im


def make_us_win_shop_2x1() -> Image.Image:
    """Classic Main Street / NYC plate-glass storefront display window (32x16)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    f_out, f_lo, f_mid, f_hi = rc("darkwood", 0), rc("wood", 2), rc("wood", 4), rc("cedar", 5)
    gl_dk, gl_mid, gl_hi, gl_sp = rc("glass", 1), rc("glass", 3), rc("glass", 5), rc("glass", 6)
    warm = rc("yellow", 4)

    # Outer timber/iron shopfront casing
    _fill(im, 1, 1, 31, 15, f_out)
    _fill(im, 2, 2, 30, 14, f_mid)
    # Upper divided transom window strip (y=2..4)
    _fill(im, 3, 2, 29, 4, gl_dk)
    for tx in (9, 15, 22):
        _fill(im, tx, 2, tx + 1, 4, f_hi)
    # Transom bar
    _fill(im, 2, 4, 30, 5, f_hi)
    # Main plate-glass display panes (y=5..12)
    _fill(im, 3, 5, 29, 12, gl_mid)
    _fill(im, 3, 5, 29, 6, gl_dk)
    # Subtle warm interior display lamps & shelf silhouette
    _fill(im, 5, 10, 13, 11, rc("wood", 3))
    _fill(im, 19, 10, 27, 11, rc("wood", 3))
    _set(im, 7, 9, warm)
    _set(im, 11, 9, rc("red", 4))
    _set(im, 21, 9, warm)
    _set(im, 24, 9, rc("cream", 5))
    # Crisp diagonal plate-glass reflections
    for k in range(5):
        _set(im, 5 + k, 10 - k, gl_hi)
        _set(im, 6 + k, 10 - k, gl_sp if k < 2 else gl_hi)
        _set(im, 19 + k, 10 - k, gl_hi)
    # Center mullion
    _fill(im, 15, 4, 17, 12, f_lo)
    _fill(im, 15, 5, 16, 12, f_hi)
    # Paneled shopfront bulkhead kickplate (y=12..14)
    _fill(im, 2, 12, 30, 13, f_hi)
    _fill(im, 2, 13, 30, 14, f_lo)
    _fill(im, 4, 13, 14, 14, f_mid)
    _fill(im, 18, 13, 28, 14, f_mid)
    _fill(im, 1, 14, 31, 15, f_out)
    return im


def make_us_win_bay_2x1() -> Image.Image:
    """Bespoke projecting Brooklyn / San Francisco 3-sided bay window (32x16)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_lo, st_mid, st_hi = rc("stone", 0), rc("stone", 2), rc("stone", 4), rc("stone", 6)
    f_hi, f_lo = rc("white", 6), rc("coolwhite", 2)
    gl_dk, gl_mid, gl_hi = rc("glass", 1), rc("glass", 3), rc("glass", 5)

    # Projecting molded cornice cap (trapezoid 3/4 overhang)
    _fill(im, 3, 0, 29, 1, st_out)
    _fill(im, 1, 1, 31, 2, st_hi)
    _fill(im, 1, 2, 31, 3, st_mid)
    _fill(im, 1, 3, 31, 4, st_out)

    # Bay body (angled left wing x=2..7, projecting center x=7..25, angled right wing x=25..30)
    _fill(im, 2, 4, 30, 13, st_out)
    _fill(im, 3, 4, 7, 12, st_hi)    # sun-lit left facet frame
    _fill(im, 7, 4, 25, 12, st_mid)  # center facet frame
    _fill(im, 25, 4, 29, 12, st_lo)  # shaded right facet frame

    # Left angled sash glass
    _fill(im, 4, 4, 6, 11, gl_mid)
    _fill(im, 4, 4, 6, 5, gl_dk)
    _fill(im, 4, 7, 6, 8, f_hi)
    # Wide center twin double-hung sashes
    _fill(im, 8, 4, 15, 11, gl_mid)
    _fill(im, 17, 4, 24, 11, gl_mid)
    _fill(im, 8, 4, 15, 6, gl_dk)
    _fill(im, 17, 4, 24, 6, gl_dk)
    _fill(im, 8, 7, 24, 8, f_hi)
    _fill(im, 15, 4, 17, 12, f_hi)
    _fill(im, 16, 4, 17, 12, f_lo)
    # Right angled sash glass (shaded)
    _fill(im, 26, 4, 28, 11, gl_dk)
    _fill(im, 26, 8, 28, 11, gl_mid)
    _fill(im, 26, 7, 28, 8, f_lo)
    # Glass reflections
    _set(im, 9, 9, gl_hi)
    _set(im, 10, 8, gl_hi)
    _set(im, 18, 9, gl_hi)
    _set(im, 19, 8, gl_hi)

    # Projecting corbelled apron + cast shadow underneath (y=12..15)
    _fill(im, 1, 12, 31, 13, st_hi)
    _fill(im, 2, 13, 30, 14, st_mid)
    _fill(im, 4, 14, 28, 15, st_out)
    for cx in (6, 15, 24):
        _fill(im, cx, 13, cx + 2, 15, st_lo)
    return im


def make_us_win_garage_2x1() -> Image.Image:
    """Suburban American white paneled overhead sectional garage door (32x16)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    f_out, f_lo = rc("stone", 0), rc("stone", 2)
    w_out, w_lo, w_mid, w_hi = rc("coolwhite", 1), rc("coolwhite", 3), rc("white", 4), rc("white", 6)
    gl_dk, gl_mid, gl_hi = rc("glass", 1), rc("glass", 3), rc("glass", 5)

    # Recessed outer jamb
    _fill(im, 1, 1, 31, 16, f_out)
    _fill(im, 2, 2, 30, 15, w_mid)
    _fill(im, 2, 2, 30, 3, f_lo)  # top recess shadow

    # Top row of 4 small rectangular garage lite panes (y=3..5)
    for gx in (4, 10, 17, 23):
        _fill(im, gx, 3, gx + 5, 6, w_out)
        _fill(im, gx + 1, 4, gx + 4, 5, gl_mid)
        _set(im, gx + 1, 4, gl_hi)
        _set(im, gx + 3, 4, gl_dk)

    # 3 sectional horizontal grooves + embossed white panels (y=6..14)
    for sy in (6, 9, 12):
        _fill(im, 2, sy, 30, sy + 1, w_out)
        _fill(im, 2, sy + 1, 30, sy + 2, w_hi)
        # Embossed panel rectangles
        for px0 in (4, 11, 18, 24):
            pw = 5 if px0 != 24 else 4
            _fill(im, px0, sy + 1, px0 + pw, sy + 2, w_mid)
            _set(im, px0, sy + 1, w_lo)
            _set(im, px0 + pw - 1, sy + 2, w_lo)

    # Centered chrome T-handle
    _fill(im, 15, 11, 18, 12, rc("steel", 1))
    _set(im, 16, 11, rc("steel", 5))
    # Flush driveway threshold at bottom
    _fill(im, 1, 15, 31, 16, f_out)
    return im


# ---------------------------------------------------------------------------
# 5. Doors (5 bespoke American flush ground-floor entrances)
# ---------------------------------------------------------------------------

def make_us_door_stoop_2x1() -> Image.Image:
    """Bespoke Brooklyn Brownstone arched stoop entrance with stone steps & iron rails (32x16)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_dk, st_lo, st_mid, st_hi = (
        rc("stone", 0), rc("stone", 1), rc("stone", 2), rc("stone", 4), rc("stone", 6),
    )
    wd_out, wd_lo, wd_mid, wd_hi = rc("darkwood", 0), rc("wood", 2), rc("wood", 4), rc("cedar", 4)
    ir_out, ir_hi = rc("ink", 0), rc("steel", 4)
    gl_dk, gl_hi = rc("glass", 1), rc("yellow", 4)

    # Carved arched brownstone doorway surround
    _fill(im, 8, 0, 24, 1, st_out)
    _fill(im, 6, 1, 26, 3, st_out)
    _fill(im, 5, 3, 27, 13, st_out)
    _fill(im, 7, 1, 25, 3, st_mid)
    _fill(im, 6, 3, 26, 12, st_mid)
    # Arch highlight + central keystone
    _fill(im, 14, 0, 18, 3, st_hi)
    _fill(im, 14, 0, 18, 1, st_out)
    _fill(im, 6, 3, 8, 12, st_hi)   # left sun-lit pilaster
    _fill(im, 24, 3, 26, 12, st_lo)  # right shaded pilaster

    # Arched warm-lit fanlight transom (y=3..5)
    _fill(im, 10, 2, 22, 5, wd_out)
    _fill(im, 11, 3, 21, 5, gl_dk)
    _set(im, 14, 3, gl_hi)
    _set(im, 16, 3, rc("yellow", 5))
    _set(im, 18, 3, gl_hi)

    # Recessed mahogany double paneled doors (x=9..23, y=5..12)
    _fill(im, 9, 5, 23, 12, wd_out)
    _fill(im, 10, 6, 15, 11, wd_mid)
    _fill(im, 17, 6, 22, 11, wd_mid)
    _fill(im, 11, 7, 14, 10, wd_hi)
    _fill(im, 18, 7, 21, 10, wd_lo)
    # Brass doorknobs
    _set(im, 14, 9, rc("yellow", 4))
    _set(im, 17, 9, rc("yellow", 4))
    # Warm entry carriage sconce on left jamb
    _set(im, 7, 6, rc("yellow", 5))
    _set(im, 7, 7, rc("orange", 3))

    # Iconic 3-tier projecting sandstone stoop steps (y=11..15)
    _fill(im, 5, 11, 27, 12, st_hi)
    _fill(im, 5, 12, 27, 13, st_lo)
    _fill(im, 4, 13, 28, 14, st_hi)
    _fill(im, 4, 14, 28, 15, st_mid)
    _fill(im, 3, 15, 29, 16, st_out)

    # Twin wrought-iron stoop railings & newel posts flanking steps
    for rx in (3, 27):
        _fill(im, rx, 8, rx + 2, 15, ir_out)
        _set(im, rx, 8, ir_hi)  # newel ball finial
        _fill(im, rx + (1 if rx == 3 else 0), 9, rx + (2 if rx == 3 else 1), 14, ir_hi)
    # Iron rail diagonals connecting jamb to newel
    _set(im, 5, 9, ir_out)
    _set(im, 6, 8, ir_out)
    _set(im, 26, 9, ir_out)
    _set(im, 25, 8, ir_out)
    return im


def make_us_door_lobby_2x1() -> Image.Image:
    """Bespoke Manhattan Art Deco brass & glass revolving lobby entrance (32x16)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    gr_out, gr_lo, gr_mid = rc("asphalt", 0), rc("asphalt", 2), rc("asphalt", 3)
    br_out, br_lo, br_mid, br_hi = rc("wood", 2), rc("orange", 2), rc("yellow", 3), rc("yellow", 5)
    gl_dk, gl_mid, gl_hi, gl_sp = rc("glass", 1), rc("glass", 3), rc("glass", 5), rc("glass", 6)

    # Stepped Art Deco brass & granite marquee pediment (y=0..3)
    _fill(im, 4, 0, 28, 1, gr_out)
    _fill(im, 2, 1, 30, 3, gr_lo)
    _fill(im, 5, 1, 27, 2, br_hi)
    _fill(im, 3, 2, 29, 3, br_mid)
    _fill(im, 1, 3, 31, 4, gr_out)
    # Sunburst Art Deco motif at center crest
    _fill(im, 13, 0, 19, 2, br_hi)
    _set(im, 15, 0, rc("white", 6))
    _set(im, 16, 0, rc("white", 6))

    # Polished dark granite lobby portal frame
    _fill(im, 2, 4, 30, 15, gr_out)
    _fill(im, 3, 4, 5, 14, gr_mid)
    _fill(im, 27, 4, 29, 14, gr_lo)

    # Brass-framed glass sidelights (x=5..10 and x=22..27)
    for sx0, sx1 in ((5, 10), (22, 27)):
        _fill(im, sx0, 4, sx1, 14, br_out)
        _fill(im, sx0 + 1, 5, sx1 - 1, 13, gl_mid)
        _fill(im, sx0 + 1, 5, sx1 - 1, 7, gl_dk)
        _set(im, sx0 + 2, 10, gl_hi)
        _set(im, sx0 + 3, 9, gl_sp)

    # Central curved brass revolving door drum (x=10..22)
    _fill(im, 10, 4, 22, 14, br_mid)
    _fill(im, 11, 5, 21, 14, gl_dk)
    _fill(im, 12, 5, 15, 13, gl_mid)
    _fill(im, 17, 5, 20, 13, gl_mid)
    # Central revolving spindle & brass push-bars
    _fill(im, 15, 4, 17, 14, br_hi)
    _fill(im, 16, 4, 17, 14, br_lo)
    _fill(im, 12, 9, 15, 10, br_hi)
    _fill(im, 17, 9, 20, 10, br_hi)
    # Specular curve reflection
    _set(im, 12, 6, gl_sp)
    _set(im, 13, 7, gl_hi)
    _set(im, 19, 6, gl_hi)

    # Pale terrazzo marble threshold flush at y=14..15
    _fill(im, 2, 14, 30, 15, rc("cream", 5))
    _fill(im, 1, 15, 31, 16, gr_out)
    return im


def make_us_door_porch_1x1() -> Image.Image:
    """Classic American suburban white-trimmed front porch door with warm sconce (16x16)."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    w_out, w_mid, w_hi = rc("coolwhite", 0), rc("white", 4), rc("white", 6)
    d_out, d_lo, d_mid, d_hi = rc("brick", 0), rc("brick", 2), rc("red", 2), rc("red", 3)
    gl_dk, gl_hi = rc("glass", 2), rc("glass", 5)

    # Colonial molded pediment header
    _fill(im, 2, 0, 14, 1, w_out)
    _fill(im, 2, 1, 14, 3, w_hi)
    _fill(im, 3, 2, 13, 3, w_mid)
    # White pilaster jambs
    _fill(im, 3, 3, 13, 15, w_out)
    _fill(im, 3, 3, 5, 14, w_hi)
    _fill(im, 11, 3, 13, 14, w_mid)
    # Classic red suburban paneled door
    _fill(im, 5, 3, 11, 14, d_out)
    _fill(im, 6, 4, 10, 13, d_mid)
    # Upper half-lite window pane
    _fill(im, 6, 4, 10, 8, gl_dk)
    _set(im, 7, 5, gl_hi)
    _set(im, 8, 6, gl_hi)
    # Lower embossed door panel + brass knob
    _fill(im, 7, 9, 9, 12, d_lo)
    _set(im, 6, 9, d_hi)
    _set(im, 9, 9, rc("yellow", 4))
    # Tiny warm porch light on left trim
    _set(im, 3, 5, rc("yellow", 5))
    _set(im, 3, 6, rc("orange", 3))
    # Porch step flush at bottom
    _fill(im, 2, 14, 14, 15, rc("stone", 5))
    _fill(im, 2, 15, 14, 16, rc("stone", 0))
    return im


def make_us_door_diner_2x1() -> Image.Image:
    """1950s Retro Stainless Steel Diner double glass vestibule entrance (32x16)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_lo, st_mid, st_hi, st_top = (
        rc("steel", 0), rc("steel", 2), rc("steel", 4), rc("steel", 5), rc("white", 6),
    )
    rd_mid, rd_hi = rc("red", 3), rc("red", 4)
    gl_dk, gl_mid, gl_hi, gl_sp = rc("glass", 1), rc("glass", 3), rc("glass", 5), rc("glass", 6)

    # Rounded chrome canopy with cherry-red neon stripe (y=0..3)
    _fill(im, 2, 0, 30, 1, st_out)
    _fill(im, 1, 1, 31, 4, st_top)
    _fill(im, 2, 2, 30, 3, rd_hi)
    _fill(im, 1, 3, 31, 4, st_out)

    # Brushed chrome vestibule frame
    _fill(im, 3, 4, 29, 15, st_out)
    _fill(im, 4, 4, 28, 14, st_mid)
    _fill(im, 4, 4, 6, 14, st_top)
    _fill(im, 26, 4, 28, 14, st_lo)

    # Twin glass push doors with retro horizontal chrome pushbars
    for dx0, dx1 in ((6, 15), (17, 26)):
        _fill(im, dx0, 5, dx1, 14, gl_mid)
        _fill(im, dx0, 5, dx1, 7, gl_dk)
        _fill(im, dx0 + 1, 9, dx1 - 1, 10, st_top)  # chrome push bar
        _fill(im, dx0 + 1, 10, dx1 - 1, 11, rd_mid)  # red bar stripe
        _set(im, dx0 + 2, 7, gl_sp)
        _set(im, dx0 + 3, 6, gl_hi)
    _fill(im, 15, 4, 17, 14, st_top)
    _fill(im, 16, 4, 17, 14, st_lo)

    # Checkerboard chrome/red threshold at y=14..15
    for x in range(3, 29):
        _set(im, x, 14, st_top if (x // 2) % 2 == 0 else rc("asphalt", 2))
    _fill(im, 2, 15, 30, 16, st_out)
    return im


def make_us_door_warehouse_2x1() -> Image.Image:
    """American industrial loading-dock roll-up shutter bay with yellow safety bollards (32x16)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    c_out, c_lo, c_mid, c_hi = rc("concrete", 0), rc("concrete", 2), rc("concrete", 4), rc("concrete", 6)
    st_out, st_lo, st_mid, st_hi = rc("steel", 0), rc("steel", 2), rc("steel", 4), rc("steel", 5)
    y_hi, y_out = rc("yellow", 4), rc("asphalt", 1)

    # Heavy concrete portal + gooseneck industrial cage lamp at top center
    _fill(im, 1, 0, 31, 2, c_out)
    _fill(im, 2, 1, 30, 2, c_hi)
    _fill(im, 14, 0, 18, 2, st_out)
    _fill(im, 15, 1, 17, 2, rc("yellow", 5))  # glowing dock lamp
    _fill(im, 2, 2, 30, 15, c_out)
    _fill(im, 3, 2, 29, 14, c_mid)

    # Galvanized steel corrugated roll-up shutter (x=5..27, y=3..14)
    _fill(im, 5, 3, 27, 14, st_out)
    for y in range(3, 14):
        if y % 2 == 0:
            _fill(im, 6, y, 26, y + 1, st_lo)
        else:
            _fill(im, 6, y, 26, y + 1, st_mid)
    _fill(im, 6, 3, 26, 4, st_out)  # shadow under lintel
    _fill(im, 6, 12, 26, 13, st_hi)  # bottom reinforcement rail
    _fill(im, 13, 12, 19, 13, st_out)  # lift handle slot

    # Safety yellow/black hazard bollards on left & right jambs
    for bx in (2, 28):
        _fill(im, bx, 8, bx + 2, 15, y_out)
        for by in (8, 10, 12, 14):
            _fill(im, bx, by, bx + 2, by + 1, y_hi)

    # Concrete dock lip flush at bottom
    _fill(im, 1, 14, 31, 15, c_hi)
    _fill(im, 1, 15, 31, 16, c_out)
    return im


# ---------------------------------------------------------------------------
# 6. Awnings, Signs & Props (12 bespoke/curated American parts)
# ---------------------------------------------------------------------------

def make_us_sign_diner_2x1() -> Image.Image:
    """1950s Retro Streamlined Chrome & Neon Diner Fascia Sign (32x16)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_mid, st_hi = rc("steel", 0), rc("steel", 4), rc("white", 6)
    rd_out, rd_mid, rd_hi = rc("red", 0), rc("red", 3), rc("red", 4)
    tl_hi, tl_mid = rc("teal", 5), rc("teal", 3)
    yw_hi = rc("yellow", 5)

    # Streamlined Art Moderne chrome speed-fins on left/right + main sign housing
    _fill(im, 1, 5, 31, 11, st_out)
    _fill(im, 1, 6, 31, 7, st_hi)
    _fill(im, 1, 9, 31, 10, st_mid)
    _fill(im, 3, 2, 29, 14, st_out)
    _fill(im, 4, 3, 28, 13, st_hi)     # chrome outer bezel
    _fill(im, 5, 4, 27, 12, rd_mid)    # cherry-red enamel face
    _fill(im, 5, 4, 27, 5, rd_hi)
    # Neon teal underline & top tube
    _fill(im, 6, 5, 26, 6, tl_hi)
    _fill(im, 6, 11, 26, 12, tl_mid)
    # Bright glowing pixel-lettering rhythm ("DINER" 5-glyph cadence)
    for gx in (7, 11, 15, 19, 23):
        _fill(im, gx, 6, gx + 2, 10, yw_hi)
        _set(im, gx + 2, 7, st_hi)
    # Decorative chrome bolt accents on speed-fins
    _set(im, 2, 7, rd_hi)
    _set(im, 29, 7, rd_hi)
    return im


def make_us_sign_motel_1x2() -> Image.Image:
    """Bespoke Vertical Americana Neon Motel Blade Sign with wall brackets (16x32)."""
    im = Image.new("RGBA", (16, 32), TRANSPARENT)
    st_out, st_mid, st_hi = rc("steel", 0), rc("steel", 3), rc("steel", 5)
    tl_out, tl_mid, tl_hi = rc("teal", 0), rc("teal", 3), rc("teal", 5)
    rd_mid, rd_hi = rc("red", 3), rc("red", 4)
    yw_hi, wh_hi = rc("yellow", 5), rc("white", 6)

    # Grounded horizontal steel mounting brackets on left edge (x=0..4)
    _fill(im, 0, 8, 5, 10, st_out)
    _fill(im, 0, 9, 5, 10, st_hi)
    _fill(im, 0, 24, 5, 26, st_out)
    _fill(im, 0, 25, 5, 26, st_hi)

    # Mid-century neon starburst / arrow top cap (y=1..6)
    _fill(im, 6, 1, 12, 6, st_out)
    _fill(im, 7, 2, 11, 6, rd_mid)
    _set(im, 8, 2, yw_hi)
    _set(im, 9, 2, yw_hi)
    _fill(im, 8, 3, 10, 5, wh_hi)
    # Neon crown rays
    _set(im, 5, 3, yw_hi)
    _set(im, 12, 3, yw_hi)
    _set(im, 6, 3, rd_hi)
    _set(im, 11, 3, rd_hi)

    # Tall vertical turquoise & red enameled neon blade body (x=4..14, y=6..30)
    _fill(im, 4, 6, 14, 30, tl_out)
    _fill(im, 5, 7, 13, 29, tl_mid)
    _fill(im, 5, 7, 6, 29, tl_hi)
    # Red inset neon sign panel
    _fill(im, 6, 8, 12, 27, rd_mid)
    # Vertical glowing M-O-T-E-L glyph blocks (5 crisp letters)
    for gy in (9, 13, 17, 21, 24):
        _fill(im, 7, gy, 11, gy + 2, wh_hi)
        _set(im, 8, gy + 1, yw_hi)
    # Chasing marquee bulb dots on right edge
    for by in range(8, 29, 3):
        _set(im, 12, by, yw_hi)
    # Bottom tapered neon finial
    _fill(im, 6, 29, 12, 31, st_out)
    _fill(im, 7, 29, 11, 30, rd_hi)
    return im


def make_us_prop_water_tower_2x2() -> Image.Image:
    """Iconic NYC Wooden Conical Rooftop Water Tower on Cross-Braced Steel Legs (32x32)."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    st_out, st_lo, st_mid, st_hi = rc("steel", 0), rc("steel", 2), rc("steel", 3), rc("steel", 5)
    wd_out, wd_dk, wd_lo, wd_mid, wd_hi, wd_top = (
        rc("wood", 0), rc("wood", 2), rc("wood", 3), rc("cedar", 3), rc("cedar", 4), rc("cedar", 5),
    )
    rf_out, rf_dk, rf_mid, rf_hi = rc("asphalt", 0), rc("asphalt", 1), rc("asphalt", 3), rc("asphalt", 5)

    # 1) Grounded base plate + shadow rail (y=29..31) connecting all 4 trestle legs
    _fill(im, 6, 29, 26, 31, st_out)
    _fill(im, 7, 29, 25, 30, st_lo)

    # 2) Steel cross-braced trestle legs (y=20..30)
    # Outer slanted legs + inner vertical legs + central riser pipe
    for y in range(20, 30):
        t = (y - 20) / 9.0
        lx = int(round(9 - t * 2))
        rx = int(round(21 + t * 2))
        _fill(im, lx, y, lx + 2, y + 1, st_out)
        _set(im, lx, y, st_mid)
        _fill(im, rx, y, rx + 2, y + 1, st_out)
        _set(im, rx + 1, y, st_lo)
    # Inner vertical support columns & central insulated riser pipe
    _fill(im, 12, 20, 14, 30, st_out)
    _fill(im, 18, 20, 20, 30, st_out)
    _fill(im, 15, 20, 17, 30, wd_out)
    _fill(im, 15, 20, 16, 29, wd_lo)
    # Steel X-bracing diagonals & horizontal collar beam
    _fill(im, 8, 24, 24, 25, st_out)
    _fill(im, 9, 24, 23, 25, st_mid)
    for k in range(9):
        _set(im, 9 + k, 21 + k, st_out)
        _set(im, 22 - k, 21 + k, st_out)

    # 3) Wooden slatted platform ring (y=18..21)
    _fill(im, 6, 18, 26, 21, wd_out)
    _fill(im, 7, 19, 25, 20, wd_hi)
    _fill(im, 7, 20, 25, 21, wd_dk)

    # 4) Cylindrical wooden stave barrel (x=8..24, y=9..19)
    _fill(im, 7, 9, 25, 19, wd_out)
    for y in range(9, 19):
        for x in range(8, 24):
            # 3/4 cylindrical shading (lit top-left -> shaded right) + vertical stave joints
            if x % 3 == 0:
                col = wd_dk if x >= 16 else wd_lo
            elif x < 12:
                col = wd_top if x == 9 else wd_hi
            elif x < 18:
                col = wd_mid
            elif x < 21:
                col = wd_lo
            else:
                col = wd_dk
            _set(im, x, y, col)
    # 3 iconic iron tension hoops strapped tightly around the wooden staves
    for hy in (11, 14, 17):
        _fill(im, 8, hy, 24, hy + 1, st_out)
        _fill(im, 9, hy, 15, hy + 1, st_hi)

    # 5) Iconic conical dark-shingled roof cap (y=1..9) + peak finial
    for y in range(2, 10):
        half = int(round((y - 1) * 1.25))
        x0 = max(6, 16 - half)
        x1 = min(26, 16 + half)
        _fill(im, x0 - 1, y, x1 + 1, y + 1, rf_out)
        for x in range(x0, x1):
            if x < 14:
                col = rf_hi if (x + y) % 3 == 0 else rf_mid
            elif x < 19:
                col = rf_mid if y % 2 == 0 else rf_dk
            else:
                col = rf_dk
            _set(im, x, y, col)
    # Peak finial rod (connected directly to cone apex at y=2)
    _fill(im, 15, 0, 17, 3, st_out)
    _set(im, 15, 1, st_hi)
    return im


def make_us_prop_fire_escape_1x2() -> Image.Image:
    """Bespoke NYC Wrought-Iron Zig-Zag Fire Escape Overlay (16x32, 100% 8-connected)."""
    im = Image.new("RGBA", (16, 32), TRANSPARENT)
    ir_out = rc("ink", 0)
    ir_dk = rc("steel", 1)
    ir_mid = rc("steel", 3)
    ir_hi = rc("steel", 5)

    def draw_balcony(y_top: int) -> None:
        # Top handrail + vertical iron pickets + grated floor deck + underside brackets
        _fill(im, 1, y_top, 15, y_top + 1, ir_hi)
        _fill(im, 1, y_top + 1, 15, y_top + 2, ir_out)
        for px in range(1, 15, 2):
            _fill(im, px, y_top + 1, px + 1, y_top + 6, ir_out)
            if px in (1, 7, 13):
                _set(im, px, y_top + 2, ir_mid)
        # Slotted iron platform floor
        _fill(im, 1, y_top + 5, 15, y_top + 7, ir_out)
        _fill(im, 2, y_top + 5, 14, y_top + 6, ir_mid)
        # Support brackets underneath
        _fill(im, 2, y_top + 7, 4, y_top + 8, ir_dk)
        _fill(im, 12, y_top + 7, 14, y_top + 8, ir_dk)

    # Upper balcony (y=3..10) and Lower balcony (y=19..26)
    draw_balcony(3)
    draw_balcony(19)

    # Diagonal zig-zag iron staircase connecting upper-right (x=12, y=9) -> lower-left (x=3, y=20)
    for step in range(12):
        sy = 9 + step
        sx = 12 - int(round(step * 0.75))
        _fill(im, sx - 1, sy, sx + 3, sy + 1, ir_out)
        _set(im, sx, sy, ir_hi)       # stair tread highlight
        _set(im, sx + 1, sy, ir_mid)
        # Parallel diagonal handrail 2px above stair stringer
        if sy - 2 >= 6:
            _set(im, sx - 1, sy - 2, ir_dk)
            _set(im, sx, sy - 2, ir_mid)

    # Vertical drop-ladder & counterbalance hook descending below lower balcony (y=26..31)
    _fill(im, 11, 25, 12, 31, ir_out)
    _fill(im, 14, 25, 15, 31, ir_out)
    for ry in (27, 29, 30):
        _fill(im, 11, ry, 15, ry + 1, ir_mid)
    _set(im, 11, 26, ir_hi)
    return im


def make_us_prop_chimney() -> Image.Image:
    """Grounded American red-brick rooftop chimney with stone cap & clay flue pots (16x16)."""
    im = make_rooftop_prop("chimney", "brick", "stone")
    st_hi, st_lo, br_hi, br_dk = rc("stone", 5), rc("stone", 2), rc("brick", 5), rc("brick", 1)
    # Stone corbel collar + twin terracotta flue rims
    _fill(im, 3, 5, 13, 7, rc("stone", 0))
    _fill(im, 4, 5, 12, 6, st_hi)
    _fill(im, 4, 6, 12, 7, st_lo)
    # Crisp brick courses down shaft
    for y in (8, 10, 12):
        _fill(im, 5, y, 11, y + 1, br_dk)
        _set(im, 6 + (y % 3), y + 1, br_hi)
    return im


def make_us_prop_hvac() -> Image.Image:
    """Grounded American commercial rooftop HVAC condenser unit (16x16)."""
    im = make_rooftop_prop("hvac", "steel", "concrete")
    # Add crisp circular fan ring detail on 3/4 top face
    _set(im, 6, 6, rc("steel", 0))
    _set(im, 9, 6, rc("steel", 0))
    _set(im, 7, 7, rc("steel", 5))
    _set(im, 8, 7, rc("steel", 5))
    return im


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------

def build_all_us_parts() -> dict[str, Any]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    parts_meta: list[dict[str, Any]] = []
    families: dict[str, list[str]] = {
        "decks": [],
        "roofs": [],
        "walls": [],
        "windows": [],
        "doors": [],
        "awnings": [],
        "signs": [],
        "props": [],
    }
    lib = ModernPartLibrary(regions=[])

    def register_and_save(pid: str, im: Image.Image, family: str) -> None:
        assert pid.startswith("us_"), f"USA part must start with us_: {pid}"
        out_path = OUT_DIR / f"{pid}.png"
        save_modern_part(im, out_path, check_dark0=True)
        info = verify_modern_part(im, out_path.name)
        role = lib._infer_role(pid)
        parts_meta.append({
            "id": pid,
            "file": out_path.name,
            "family": family,
            "role": role,
            "w": info["w"],
            "h": info["h"],
            "opaquePx": info["opaquePx"],
            "dark0Ratio": info["dark0Ratio"],
        })

    # 1. Flat parapet roof decks (3 x 10 = 30)
    for prefix, builder in (
        ("us_deck_tar", build_deck_tar),
        ("us_deck_conc", build_deck_conc),
        ("us_deck_metal", build_deck_metal),
    ):
        families["decks"].append(prefix)
        for suf, im in builder().items():
            register_and_save(f"{prefix}_{suf}", im, "deck")

    # 2. Sloped 3/4 roofs (3 x 10 = 30)
    for prefix, builder in (
        ("us_roof_shingle", build_roof_shingle),
        ("us_roof_red", build_roof_red),
        ("us_roof_slate", build_roof_slate),
    ):
        families["roofs"].append(prefix)
        for suf, im in builder().items():
            register_and_save(f"{prefix}_{suf}", im, "roof")

    # 3. Wall sets (6 x 7 = 42)
    for prefix, builder in (
        ("us_wall_brownstone", build_wall_brownstone),
        ("us_wall_clapboard", build_wall_clapboard),
        ("us_wall_suburb_blue", build_wall_suburb_blue),
        ("us_wall_artdeco", build_wall_artdeco),
        ("us_wall_glass", build_wall_glass),
        ("us_wall_diner", build_wall_diner),
    ):
        families["walls"].append(prefix)
        for suf, im in builder().items():
            register_and_save(f"{prefix}_{suf}", im, "wall")

    # 4. Windows (7)
    windows: list[tuple[str, Image.Image]] = [
        ("us_win_sash", make_us_win_sash(lit=False)),
        ("us_win_sash_lit", make_us_win_sash(lit=True)),
        ("us_win_arched", make_us_win_arched()),
        ("us_win_ribbon", make_us_win_ribbon()),
        ("us_win_shop_2x1", make_us_win_shop_2x1()),
        ("us_win_bay_2x1", make_us_win_bay_2x1()),
        ("us_win_garage_2x1", make_us_win_garage_2x1()),
    ]
    for pid, im in windows:
        families["windows"].append(pid)
        register_and_save(pid, im, "window")

    # 5. Doors (5)
    doors: list[tuple[str, Image.Image]] = [
        ("us_door_stoop_2x1", make_us_door_stoop_2x1()),
        ("us_door_lobby_2x1", make_us_door_lobby_2x1()),
        ("us_door_porch_1x1", make_us_door_porch_1x1()),
        ("us_door_diner_2x1", make_us_door_diner_2x1()),
        ("us_door_warehouse_2x1", make_us_door_warehouse_2x1()),
    ]
    for pid, im in doors:
        families["doors"].append(pid)
        register_and_save(pid, im, "door")

    # 6. Awnings (3)
    awnings: list[tuple[str, Image.Image]] = [
        ("us_awning_red_2x1", make_awning_overlay("red", "white", width_tiles=2, striped=True)),
        ("us_awning_green_2x1", make_awning_overlay("green", "cream", width_tiles=2, striped=True)),
        ("us_awning_blue_2x1", make_awning_overlay("blue", "white", width_tiles=2, striped=True)),
    ]
    for pid, im in awnings:
        families["awnings"].append(pid)
        register_and_save(pid, im, "awning")

    # 7. Signs (2)
    signs: list[tuple[str, Image.Image]] = [
        ("us_sign_diner_2x1", make_us_sign_diner_2x1()),
        ("us_sign_motel_1x2", make_us_sign_motel_1x2()),
    ]
    for pid, im in signs:
        families["signs"].append(pid)
        register_and_save(pid, im, "sign")

    # 8. Rooftop & Facade Props (7)
    props: list[tuple[str, Image.Image]] = [
        ("us_prop_water_tower_2x2", make_us_prop_water_tower_2x2()),
        ("us_prop_fire_escape_1x2", make_us_prop_fire_escape_1x2()),
        ("us_prop_hvac", make_us_prop_hvac()),
        ("us_prop_chimney", make_us_prop_chimney()),
        ("us_prop_skylight_2x1", make_rooftop_prop("skylight_2x1", "steel", "concrete")),
        ("us_prop_penthouse_2x2", make_rooftop_prop("penthouse_2x2", "concrete", "brick")),
        ("us_prop_antenna", make_rooftop_prop("antenna_unit", "steel", "concrete")),
    ]
    for pid, im in props:
        families["props"].append(pid)
        register_and_save(pid, im, "prop")

    index = {
        "region": "us",
        "palette": "fable-city.json",
        "count": len(parts_meta),
        "families": families,
        "parts": parts_meta,
    }
    index_path = OUT_DIR / "parts_index.json"
    index_path.write_text(json.dumps(index, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[shared_us] OK: {len(parts_meta)} verified parts written to {OUT_DIR}")
    return index


if __name__ == "__main__":
    build_all_us_parts()
