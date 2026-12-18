#!/usr/bin/env python3
"""North Korea (`kp`) Regional Shared 16px Modular Part Library for Global Modern 2,000 Catalog.

Generates verified 16px modular PNG parts (all prefixed `kp_`) into:
    tiledata/modern-city/global2000/shared_parts/kp/
along with `parts_index.json`.

Architectural scope (strictly architectural — zero political portraits, zero real slogans):
- Iconic Pyongyang pastel precast concrete high-rise towers (mint-teal & salmon-coral panels,
  crisp coolwhite/cream horizontal floor bands, symmetrical recessed balconies, stepped spires)
- Monumental neoclassical/modernist cream-granite civic halls & glazed jade-green palace roofs
- Soviet-style brutalist concrete apartment blocks & rooftop mechanical penthouses
- Provincial whitewashed cottages, harmonica houses (*hamonika-jip*), slate & traditional giwa roofs
- Geometric red/gold & blue/white architectural fascia banners, decorative tile friezes, solar & rooftop props

All parts strictly satisfy:
- Locked `fable-city.json` palette (pv=0)
- Binary alpha (av=0)
- Pure #000000 forbidden (0px)
- Positive multiple of 16px grid
- Grounded 8-connected rooftop/wall props (zero floating pixel islands)

Usage:
    PYTHONPATH=harness/building-gen python3 scripts/content/modern-bgen-v2/shared_kp.py
"""
from __future__ import annotations

import json
from collections import deque
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

from building_gen.combinator import LayeredTileAtlas
from building_gen.modern2000_lib import (
    ModernPartLibrary,
    SHARED_PARTS_ROOT,
    TRANSPARENT,
    ramp,
    rc,
    save_modern_part,
    verify_modern_part,
)
from building_gen.modern_art_primitives import (
    _fill,
    _set,
    make_awning_overlay,
    make_door_overlay,
    make_parapet_deck_9slice,
    make_rooftop_prop,
    make_sloped_roof_set,
    make_wall_set,
    make_window_overlay,
)

OUT_DIR = SHARED_PARTS_ROOT / "kp"


# ---------------------------------------------------------------------------
# Bespoke Pyongyang & Provincial Korean Architectural Pixel Helpers
# ---------------------------------------------------------------------------

def _make_pastel_panel_wall_set(
    wall_ramp: str,
    trim_ramp: str,
    plinth_ramp: str = "stone",
) -> dict[str, Image.Image]:
    """Generate bright pastel Pyongyang precast concrete panel walls (l, mA, mB, r, gf_l, gf_m, gf_r).

    Uses the upper pastel stops of `teal` (mint-green) or `pink` (salmon-coral) so facades read
    as luminous pastel modernist concrete panels rather than dark saturated blocks, paired with
    crisp horizontal floor-slab bands (`coolwhite`/`cream`) and carved stone ground plinths.
    """
    wr = ramp(wall_ramp)
    tr = ramp(trim_ramp)
    pr = ramp(plinth_ramp)

    # Pastel stops (bright airy face + clean material-colored contour)
    w_out = wr[1]   # soft deep material outline (never black)
    w_dk = wr[2]    # shadow bevel / deep groove
    w_lo = wr[3]    # precast seam / subtle texture shadow
    w_mid = wr[4]   # luminous pastel main panel face
    w_hi = wr[5]    # top-left sunlight bevel & panel edge catchlight

    t_out = tr[0]
    t_lo = tr[1]
    t_mid = tr[len(tr) // 2]
    t_hi = tr[-1]

    p_out = pr[0]
    p_lo = pr[1]
    p_mid = pr[len(pr) // 2]
    p_hi = pr[-1]

    def paint_panel(im: Image.Image, var: int = 0) -> None:
        px = im.load()
        for y in range(16):
            for x in range(16):
                # Precast vertical slab seams at x=0 and x=8
                if x in (0, 8):
                    col = w_lo
                elif x in (1, 9):
                    col = w_hi
                elif (x * 7 + y * 13 + var * 5) % 29 == 0:
                    col = w_lo
                elif var == 1 and (x * 11 + y * 5) % 31 == 0:
                    col = w_hi
                else:
                    col = w_mid
                px[x, y] = col

        # Signature Pyongyang crisp white/cream horizontal floor-slab belt
        _fill(im, 0, 0, 16, 2, t_hi)
        _fill(im, 0, 2, 16, 3, w_lo)
        # Subtle recessed architectural shadow reveal along panel bottom
        _fill(im, 0, 14, 16, 15, w_lo)
        _fill(im, 0, 15, 16, 16, t_mid)
        if var == 1:
            # Architectural fluted vertical rib accent on mB for subtle facade cadence
            _fill(im, 4, 3, 5, 14, w_hi)
            _fill(im, 12, 3, 13, 14, w_lo)

    out: dict[str, Image.Image] = {}
    for key, side, var, is_gf in (
        ("l", "l", 0, False),
        ("mA", "m", 0, False),
        ("mB", "m", 1, False),
        ("r", "r", 0, False),
        ("gf_l", "l", 0, True),
        ("gf_m", "m", 0, True),
        ("gf_r", "r", 0, True),
    ):
        im = Image.new("RGBA", (16, 16), w_mid)
        paint_panel(im, var)
        if is_gf:
            # Ground-floor monumental stone granite plinth (y=10..15)
            _fill(im, 0, 10, 16, 11, p_hi)
            _fill(im, 0, 11, 16, 14, p_mid)
            for gx in (0, 8):
                _fill(im, gx, 11, gx + 1, 15, p_lo)
            _fill(im, 0, 14, 16, 15, p_lo)
            _fill(im, 0, 15, 16, 16, p_out)
        if side == "l":
            _fill(im, 0, 0, 1, 16, w_out if not is_gf else p_out)
            _fill(im, 1, 0, 2, 10 if is_gf else 16, t_hi)
            if is_gf:
                _fill(im, 1, 10, 2, 15, p_hi)
        elif side == "r":
            _fill(im, 14, 0, 15, 10 if is_gf else 16, w_dk)
            if is_gf:
                _fill(im, 14, 10, 15, 15, p_lo)
            _fill(im, 15, 0, 16, 16, w_out if not is_gf else p_out)
        out[key] = im
    return out


def _make_kp_roof_giwa() -> dict[str, Image.Image]:
    """Traditional Korean grey-charcoal giwa clay tiled roof (`ibushi`/`kuro`)."""
    tiles = make_sloped_roof_set("ibushi", "kuro", pattern="kawara")
    # Refine ridge finials and makae eave medallions for crisp Korean civic silhouette
    ib_hi, ib_top = rc("ibushi", 6), rc("ibushi", 7)
    kr_out, kr_mid = rc("kuro", 0), rc("kuro", 3)

    for rk in ("ridge_l", "ridge_r"):
        im = tiles[rk]
        if rk == "ridge_l":
            # Subtle upturned Korean ridge end-cap (mangwa)
            _fill(im, 1, 1, 4, 3, kr_out)
            _set(im, 2, 2, ib_top)
            _set(im, 3, 2, ib_hi)
        else:
            _fill(im, 12, 1, 15, 3, kr_out)
            _set(im, 13, 2, ib_hi)
            _set(im, 12, 2, kr_mid)

    for ek in ("eave_l", "eave_m", "eave_r"):
        im = tiles[ek]
        x_start = 3 if ek == "eave_l" else 1
        x_end = 13 if ek == "eave_r" else 15
        for rx in range(x_start, x_end, 4):
            _set(im, rx, 13, ib_top)
            _set(im, rx + 1, 13, ib_hi)
            _set(im, rx, 14, kr_mid)
    return tiles


def _make_kp_roof_green() -> dict[str, Image.Image]:
    """Iconic Pyongyang glazed jade-green civic palace roof (`midori`/`white`, cheonggiwa)."""
    tiles = make_sloped_roof_set("midori", "white", pattern="kawara")
    m_dk, m_mid, m_hi, m_top = rc("midori", 1), rc("midori", 4), rc("midori", 6), rc("midori", 7)
    w_out, w_hi, w_top = rc("white", 0), rc("white", 5), rc("white", 6)

    # Glazed ceramic specular sheen along ribs + bright whitewashed yongmaru ridge
    for k, im in tiles.items():
        if k.startswith("ridge_"):
            # Crisp plastered white ridge cap with upturned civic finial ends
            x0 = 2 if k == "ridge_l" else 0
            x1 = 14 if k == "ridge_r" else 16
            _fill(im, x0, 3, x1, 5, w_top)
            _fill(im, x0, 5, x1, 6, w_hi)
            _fill(im, x0, 6, x1, 7, rc("white", 3))
            if k == "ridge_l":
                _fill(im, 1, 1, 4, 3, w_out)
                _set(im, 2, 2, w_top)
                _set(im, 3, 2, m_top)
            elif k == "ridge_r":
                _fill(im, 12, 1, 15, 3, w_out)
                _set(im, 13, 2, w_hi)
                _set(im, 12, 2, m_hi)
        elif k.startswith("slope_"):
            px = im.load()
            x_start = 5 if k == "slope_l" else 1
            x_end = 12 if k == "slope_r" else 15
            for y in range(1, 15, 6):
                for x in range(x_start, x_end, 4):
                    if px[x, y][3] == 255:
                        _set(im, x, y, m_top)
        elif k.startswith("eave_"):
            # Glazed green & white circular eave medallions (makae) + deep turquoise underside
            x_start = 3 if k == "eave_l" else 1
            x_end = 13 if k == "eave_r" else 15
            for rx in range(x_start, x_end, 4):
                _set(im, rx, 12, m_top)
                _set(im, rx, 13, w_top)
                _set(im, rx + 1, 13, m_hi)
                _set(im, rx, 14, m_mid)
                _set(im, rx + 1, 14, m_dk)
    return tiles


def _make_kp_roof_slate() -> dict[str, Image.Image]:
    """Provincial harmonica-house corrugated/slate cement roof (`concrete`/`asphalt`)."""
    tiles = make_sloped_roof_set("concrete", "asphalt", pattern="slate")
    a_out, a_mid, a_hi = rc("asphalt", 0), rc("asphalt", 3), rc("asphalt", 5)
    c_hi = rc("concrete", 6)
    for k in ("ridge_l", "ridge_m", "ridge_r"):
        im = tiles[k]
        x0 = 2 if k == "ridge_l" else 0
        x1 = 14 if k == "ridge_r" else 16
        _fill(im, x0, 2, x1, 3, a_out)
        _fill(im, x0, 3, x1, 5, a_hi)
        _fill(im, x0, 5, x1, 7, a_mid)
    for k in ("eave_l", "eave_m", "eave_r"):
        im = tiles[k]
        x0 = 2 if k == "eave_l" else 0
        x1 = 14 if k == "eave_r" else 16
        _fill(im, x0, 12, x1, 13, c_hi)
        _fill(im, x0, 13, x1, 15, a_mid)
        _fill(im, x0, 15, x1, 16, a_out)
    return tiles


def _make_kp_win_balc_sym() -> Image.Image:
    """Symmetrical recessed pastel Pyongyang apartment balcony (16x16)."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    cw_out, cw_lo, cw_mid, cw_hi, cw_top = (
        rc("coolwhite", 0), rc("coolwhite", 1), rc("coolwhite", 3), rc("coolwhite", 4), rc("coolwhite", 5)
    )
    tl_lo, tl_mid, tl_hi = rc("teal", 2), rc("teal", 4), rc("teal", 5)
    gl_dk, gl_mid, gl_hi = rc("glass", 1), rc("glass", 3), rc("glass", 5)

    # Outer recessed balcony frame (y=1..14, x=1..15)
    _fill(im, 1, 1, 15, 14, cw_out)
    # Deep recessed shaded ceiling & jambs
    _fill(im, 2, 2, 14, 9, cw_lo)
    # Twin symmetrical glazed balcony doors
    _fill(im, 3, 2, 13, 9, gl_mid)
    _fill(im, 3, 2, 13, 4, gl_dk)
    _fill(im, 7, 2, 9, 9, cw_hi)  # central door mullion
    _set(im, 4, 6, gl_hi); _set(im, 5, 5, gl_hi)
    _set(im, 10, 6, gl_hi); _set(im, 11, 5, gl_hi)

    # Projecting symmetrical balcony parapet rail (y=8..14)
    _fill(im, 1, 8, 15, 9, cw_top)   # crisp sunlit top handrail
    _fill(im, 1, 9, 15, 14, cw_hi)   # solid concrete balustrade body
    _fill(im, 1, 9, 2, 14, cw_out)   # left outer contour
    _fill(im, 14, 9, 15, 14, cw_out) # right outer contour
    # Symmetrical recessed teal accent panel in center of balustrade
    _fill(im, 4, 10, 12, 13, tl_lo)
    _fill(im, 5, 10, 11, 13, tl_mid)
    _fill(im, 5, 10, 11, 11, tl_hi)
    # Crisp vertical shadow balusters flanking the center panel
    _fill(im, 3, 10, 4, 13, cw_lo)
    _fill(im, 12, 10, 13, 13, cw_lo)
    # Underside balcony slab bevel & wall drop shadow
    _fill(im, 1, 13, 15, 14, cw_mid)
    _fill(im, 1, 14, 15, 15, cw_out)
    return im


def _make_kp_win_casement_lit() -> Image.Image:
    """Warmly illuminated apartment casement window (16x16)."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    f_out, f_mid, f_hi = rc("white", 0), rc("white", 3), rc("white", 6)
    s_lo, s_hi = rc("concrete", 1), rc("concrete", 5)
    y_dk, y_mid, y_hi = rc("yellow", 2), rc("yellow", 4), rc("yellow", 5)

    _fill(im, 3, 2, 13, 13, f_out)
    _fill(im, 4, 3, 12, 12, y_mid)
    _fill(im, 4, 3, 12, 5, y_dk)    # upper interior ceiling shadow
    _fill(im, 5, 6, 7, 11, y_hi)    # bright warm room glow left pane
    _fill(im, 9, 8, 11, 11, y_hi)   # warm highlight right pane
    # Crisp casement cross-mullions
    _fill(im, 7, 3, 9, 12, f_hi)
    _fill(im, 4, 7, 12, 8, f_mid)
    # Projecting concrete sill
    _fill(im, 2, 12, 14, 13, s_hi)
    _fill(im, 2, 13, 14, 14, s_lo)
    return im


def _make_kp_win_monument_arch() -> Image.Image:
    """Tall neoclassical civic hall arched window (16x16)."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    st_out, st_lo, st_mid = rc("stone", 0), rc("stone", 2), rc("stone", 4)
    cr_mid, cr_hi, cr_top = rc("cream", 4), rc("cream", 5), rc("cream", 6)
    gl_dk, gl_mid, gl_hi = rc("glass", 1), rc("glass", 3), rc("glass", 5)

    # Carved neoclassical arch surround
    _fill(im, 4, 1, 12, 2, st_out)
    _fill(im, 3, 2, 13, 3, st_out)
    _fill(im, 2, 3, 14, 14, st_out)
    # Cream carved stone archivolts & side pilasters
    _fill(im, 4, 2, 12, 3, cr_top)
    _fill(im, 3, 3, 13, 13, cr_hi)
    _fill(im, 7, 1, 9, 3, cr_top)   # central keystone
    # Arched recessed window glass
    _fill(im, 5, 3, 11, 4, gl_dk)
    _fill(im, 4, 4, 12, 12, gl_mid)
    _fill(im, 4, 4, 12, 6, gl_dk)
    # Classical mullion & transom bar
    _fill(im, 7, 3, 9, 12, cr_mid)
    _fill(im, 4, 7, 12, 8, cr_mid)
    # Diagonal specular glints
    _set(im, 5, 9, gl_hi); _set(im, 6, 8, gl_hi)
    _set(im, 10, 6, gl_hi); _set(im, 10, 9, gl_hi)
    # Carved sill & shadow bracket
    _fill(im, 2, 12, 14, 13, cr_top)
    _fill(im, 2, 13, 14, 14, st_mid)
    _fill(im, 3, 14, 13, 15, st_lo)
    return im


def _make_kp_door_colonnade_2x1() -> Image.Image:
    """Grand stone-columned civic hall portal (32x16, flush bottom threshold)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_lo, st_mid, st_hi = rc("stone", 0), rc("stone", 2), rc("stone", 4), rc("stone", 6)
    cr_mid, cr_hi, cr_top = rc("cream", 4), rc("cream", 5), rc("cream", 6)
    dw_out, dw_lo, dw_mid = rc("darkwood", 0), rc("darkwood", 2), rc("darkwood", 4)
    gl_dk, gl_mid, gl_hi = rc("glass", 1), rc("glass", 3), rc("glass", 5)
    gold = rc("yellow", 4)

    # Full-width classical stone entablature lintel (y=0..3)
    _fill(im, 1, 0, 31, 1, st_out)
    _fill(im, 1, 1, 31, 2, cr_top)
    _fill(im, 1, 2, 31, 3, cr_mid)
    _fill(im, 1, 3, 31, 4, st_out)

    # Deep recessed portico background behind columns
    _fill(im, 2, 4, 30, 14, st_lo)

    # Grand double bronze/wood & glass doors in center (x=10..22, y=4..14)
    _fill(im, 10, 4, 22, 14, dw_out)
    _fill(im, 11, 5, 21, 14, dw_mid)
    _fill(im, 12, 5, 15, 9, gl_mid)
    _fill(im, 17, 5, 20, 9, gl_mid)
    _fill(im, 12, 5, 15, 6, gl_dk)
    _fill(im, 17, 5, 20, 6, gl_dk)
    _set(im, 13, 7, gl_hi); _set(im, 18, 7, gl_hi)
    _fill(im, 15, 5, 17, 14, dw_lo)     # central meeting stile
    _fill(im, 14, 10, 15, 12, gold)     # brass push bar left
    _fill(im, 17, 10, 18, 12, gold)     # brass push bar right

    # Four fluted classical columns flanking the entrance (2 left, 2 right)
    for cx in (2, 7, 22, 27):
        _fill(im, cx, 4, cx + 3, 14, st_out)
        _fill(im, cx, 4, cx + 3, 5, cr_top)      # capital
        _fill(im, cx + 1, 5, cx + 2, 13, cr_top) # sunlit flute
        _fill(im, cx, 5, cx + 1, 13, cr_hi)      # left shaft
        _fill(im, cx + 2, 5, cx + 3, 13, st_mid) # shaded right shaft
        _fill(im, cx, 13, cx + 3, 14, cr_mid)    # plinth base

    # Two-step granite entrance threshold flush at y=14..15
    _fill(im, 1, 14, 31, 15, st_hi)
    _fill(im, 1, 15, 31, 16, st_out)
    return im


def _make_kp_door_apt_2x1() -> Image.Image:
    """Recessed Pyongyang/Soviet apartment block lobby portal (32x16)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    c_out, c_lo, c_mid, c_hi = rc("concrete", 0), rc("concrete", 2), rc("concrete", 4), rc("concrete", 6)
    cw_top = rc("coolwhite", 5)
    s_out, s_mid, s_hi = rc("steel", 0), rc("steel", 3), rc("steel", 5)
    gl_dk, gl_mid, gl_hi = rc("glass", 1), rc("glass", 3), rc("glass", 5)

    # Projecting cantilevered concrete lobby canopy visor (y=0..4)
    _fill(im, 1, 0, 31, 1, c_out)
    _fill(im, 1, 1, 31, 2, cw_top)
    _fill(im, 1, 2, 31, 3, c_mid)
    _fill(im, 1, 3, 31, 4, c_out)

    # Deeply recessed entrance surround & cheek walls
    _fill(im, 2, 4, 30, 14, c_out)
    _fill(im, 3, 4, 7, 14, c_hi)    # left concrete cheek wall
    _fill(im, 25, 4, 29, 14, c_mid) # right shaded cheek wall
    # Small geometric teal house-unit plaque on left cheek (no text)
    _fill(im, 4, 6, 6, 8, rc("teal", 3))
    _set(im, 4, 6, rc("teal", 5))

    # Recessed lobby steel-and-glass double doors (x=7..25, y=4..14)
    _fill(im, 7, 4, 25, 14, s_out)
    _fill(im, 8, 5, 24, 14, s_mid)
    _fill(im, 9, 5, 15, 11, gl_mid)
    _fill(im, 17, 5, 23, 11, gl_mid)
    _fill(im, 9, 5, 15, 7, gl_dk)
    _fill(im, 17, 5, 23, 7, gl_dk)
    _set(im, 10, 9, gl_hi); _set(im, 11, 8, gl_hi)
    _set(im, 18, 9, gl_hi); _set(im, 19, 8, gl_hi)
    _fill(im, 15, 5, 17, 14, s_out)
    _set(im, 14, 10, s_hi); _set(im, 17, 10, s_hi)

    # Flush granite threshold step
    _fill(im, 2, 14, 30, 15, c_hi)
    _fill(im, 2, 15, 30, 16, c_out)
    return im


def _make_kp_door_shop_2x1() -> Image.Image:
    """State department store / civic restaurant double door (32x16)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    tl_out, tl_mid, tl_hi = rc("teal", 0), rc("teal", 3), rc("teal", 5)
    st_out, st_mid, st_hi = rc("stone", 0), rc("stone", 4), rc("stone", 6)
    gl_dk, gl_mid, gl_hi = rc("glass", 1), rc("glass", 3), rc("glass", 5)
    gold = rc("yellow", 4)

    # Teal architectural entrance canopy cornice (y=0..4)
    _fill(im, 1, 0, 31, 1, tl_out)
    _fill(im, 1, 1, 31, 2, tl_hi)
    _fill(im, 1, 2, 31, 3, tl_mid)
    _fill(im, 1, 3, 31, 4, tl_out)

    # Polished stone jambs & wide glass double door with sidelights
    _fill(im, 2, 4, 30, 14, st_out)
    _fill(im, 3, 4, 29, 14, st_mid)
    # Narrow glass sidelights
    _fill(im, 4, 5, 7, 13, gl_mid)
    _fill(im, 25, 5, 28, 13, gl_mid)
    _fill(im, 4, 5, 7, 6, gl_dk)
    _fill(im, 25, 5, 28, 6, gl_dk)
    # Central wide double glass doors
    _fill(im, 9, 4, 23, 14, st_out)
    _fill(im, 10, 5, 15, 13, gl_mid)
    _fill(im, 17, 5, 22, 13, gl_mid)
    _fill(im, 10, 5, 15, 7, gl_dk)
    _fill(im, 17, 5, 22, 7, gl_dk)
    for k in range(4):
        _set(im, 11 + k, 10 - k, gl_hi)
        _set(im, 18 + k, 10 - k, gl_hi)
    _fill(im, 15, 5, 17, 14, st_hi)
    _fill(im, 14, 9, 15, 11, gold)
    _fill(im, 17, 9, 18, 11, gold)

    # Flush step
    _fill(im, 1, 14, 31, 15, st_hi)
    _fill(im, 1, 15, 31, 16, st_out)
    return im


def _make_kp_sign_civic_red_2x1() -> Image.Image:
    """Purely geometric red/gold architectural fascia banner (32x16, strictly NO text/portraits)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    r_out, r_lo, r_mid, r_hi = rc("red", 0), rc("red", 1), rc("red", 3), rc("red", 4)
    y_lo, y_mid, y_hi = rc("yellow", 2), rc("yellow", 4), rc("yellow", 5)
    cr_top = rc("cream", 6)

    # Architectural cornice fascia frame (y=3..13, x=1..31)
    _fill(im, 1, 3, 31, 13, r_out)
    _fill(im, 2, 4, 30, 12, r_mid)
    _fill(im, 2, 4, 30, 5, r_hi)     # sunlit top lip
    _fill(im, 2, 11, 30, 12, r_lo)   # bottom bevel

    # Crisp gold inner architectural border (geometric frame only)
    _fill(im, 3, 5, 29, 6, y_mid)
    _fill(im, 3, 10, 29, 11, y_lo)
    _fill(im, 3, 5, 4, 11, y_mid)
    _fill(im, 28, 5, 29, 11, y_mid)

    # Symmetrical geometric stepped diamond & chevron frieze ornament (strictly non-textual)
    # Central geometric diamond
    _set(im, 15, 6, y_hi); _set(im, 16, 6, y_hi)
    _fill(im, 14, 7, 18, 9, y_mid)
    _fill(im, 15, 7, 17, 9, cr_top)
    _set(im, 15, 9, y_hi); _set(im, 16, 9, y_hi)
    # Flanking geometric horizontal accent bars & corner lozenges
    for bx in (6, 22):
        _fill(im, bx, 7, bx + 4, 9, y_mid)
        _fill(im, bx + 1, 7, bx + 3, 8, y_hi)
    for lx in (11, 19):
        _fill(im, lx, 7, lx + 2, 9, y_hi)

    # Grounded architectural mounting corbels underneath
    _fill(im, 4, 13, 7, 14, r_out)
    _fill(im, 25, 13, 28, 14, r_out)
    return im


def _make_kp_sign_shop_blue_2x1() -> Image.Image:
    """Clean state department store / shop blue-and-white fascia signboard (32x16, abstract bars)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    n_out = rc("navy", 0)
    b_lo, b_mid, b_hi = rc("blue", 1), rc("blue", 3), rc("blue", 4)
    w_mid, w_top = rc("coolwhite", 4), rc("white", 6)

    _fill(im, 1, 3, 31, 13, n_out)
    _fill(im, 2, 4, 30, 12, b_mid)
    _fill(im, 2, 4, 30, 5, b_hi)
    _fill(im, 2, 11, 30, 12, b_lo)
    # Clean white border groove
    _fill(im, 3, 5, 29, 6, w_mid)
    _fill(im, 3, 10, 29, 11, b_lo)
    # Purely geometric horizontal architectural shop band rhythm
    for x in range(5, 27, 4):
        _fill(im, x, 7, x + 2, 9, w_top)
        if x + 2 < 26:
            _set(im, x + 2, 8, w_mid)
    return im


def _make_kp_prop_spire_2x2() -> Image.Image:
    """Monumental Pyongyang stepped rooftop spire / finial (32x32, single 8-connected grounded mass)."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    st_out, st_lo, st_mid = rc("stone", 0), rc("stone", 2), rc("stone", 4)
    cr_mid, cr_hi, cr_top = rc("cream", 4), rc("cream", 5), rc("cream", 6)
    cw_lo, cw_mid, cw_top = rc("coolwhite", 1), rc("coolwhite", 3), rc("coolwhite", 5)
    tl_lo, tl_mid, tl_hi = rc("teal", 2), rc("teal", 4), rc("teal", 5)
    gl_mid = rc("glass", 3)
    y_lo, y_mid, y_hi = rc("yellow", 2), rc("yellow", 4), rc("yellow", 5)

    # Tier 1: Grounded monumental granite/cream plinth base (y=24..31, x=4..28)
    _fill(im, 4, 24, 28, 31, st_out)
    _fill(im, 5, 25, 27, 27, cr_top)   # 3/4 top plinth shelf
    _fill(im, 5, 27, 27, 30, cr_mid)   # plinth front masonry
    for bx in (8, 13, 18, 23):
        _fill(im, bx, 27, bx + 1, 30, st_mid)
    _fill(im, 4, 30, 28, 31, st_out)

    # Tier 2: Stepped pastel-teal & cream drum (y=17..24, x=7..25)
    _fill(im, 7, 17, 25, 25, st_out)
    _fill(im, 8, 18, 24, 20, cw_top)   # 3/4 drum top bevel
    _fill(im, 8, 20, 24, 24, cr_hi)
    # Recessed pastel teal vertical architectural bays
    for bx in (10, 14, 18):
        _fill(im, bx, 20, bx + 3, 24, tl_lo)
        _fill(im, bx + 1, 20, bx + 2, 24, tl_hi)
    _fill(im, 8, 23, 24, 24, st_mid)

    # Tier 3: Colonnaded lantern crown (y=11..17, x=10..22)
    _fill(im, 10, 11, 22, 18, st_out)
    _fill(im, 11, 12, 21, 13, y_mid)   # gilded cornice ring
    _fill(im, 11, 13, 21, 17, cr_top)
    for gx in (12, 15, 18):
        _fill(im, gx, 13, gx + 2, 17, gl_mid)
    _fill(im, 11, 16, 21, 17, cw_lo)

    # Tier 4: Tapered ribbed architectural spire shaft (y=4..11)
    _fill(im, 12, 9, 20, 12, st_out)
    _fill(im, 13, 10, 19, 11, cw_top)
    _fill(im, 13, 7, 19, 10, st_out)
    _fill(im, 14, 7, 18, 10, cw_top)
    _fill(im, 16, 7, 18, 10, cw_mid)
    _fill(im, 14, 4, 18, 7, st_out)
    _fill(im, 15, 4, 17, 7, cw_top)

    # Tier 5: Strictly geometric gilded diamond finial cap (y=1..4)
    _fill(im, 15, 1, 17, 4, y_lo)
    _set(im, 15, 1, y_hi); _set(im, 16, 1, y_mid)
    _set(im, 14, 2, y_lo); _set(im, 17, 2, y_lo)
    _set(im, 15, 2, y_hi); _set(im, 16, 2, y_mid)
    _set(im, 15, 3, y_mid); _set(im, 16, 3, y_lo)
    return im


def _make_kp_prop_penthouse_2x2() -> Image.Image:
    """Pyongyang modernist concrete rooftop elevator penthouse (32x32)."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    c_out, c_lo, c_mid, c_hi = rc("concrete", 0), rc("concrete", 2), rc("concrete", 4), rc("concrete", 6)
    cw_mid, cw_top = rc("coolwhite", 3), rc("coolwhite", 5)
    tl_out, tl_mid, tl_hi = rc("teal", 1), rc("teal", 4), rc("teal", 5)
    s_out, s_lo, s_mid, s_hi = rc("steel", 0), rc("steel", 2), rc("steel", 4), rc("steel", 6)

    # Outer grounded mass (x=2..30, y=3..30)
    _fill(im, 2, 3, 30, 30, c_out)
    # 3/4 Parapet roof deck with Pyongyang teal accent coping (y=4..15)
    _fill(im, 3, 4, 29, 15, cw_top)
    _fill(im, 4, 5, 28, 14, tl_mid)
    _fill(im, 5, 6, 27, 13, c_mid)
    _fill(im, 5, 6, 27, 8, c_lo)     # inner north parapet shadow
    _fill(im, 5, 6, 7, 13, c_lo)     # inner west parapet shadow
    # Small roof inspection hatch on deck
    _fill(im, 11, 8, 21, 12, s_out)
    _fill(im, 12, 9, 20, 11, s_hi)

    # Front precast concrete facade (y=15..29)
    _fill(im, 3, 15, 29, 16, cw_top) # front roof coping lip
    _fill(im, 3, 16, 29, 17, tl_hi)  # pastel teal fascia stripe
    _fill(im, 3, 17, 29, 18, tl_out)
    _fill(im, 3, 18, 29, 29, c_hi)
    _fill(im, 3, 27, 29, 29, c_lo)   # grounded plinth band

    # Heavy steel elevator-room service door
    _fill(im, 11, 19, 21, 29, s_out)
    _fill(im, 12, 20, 20, 28, s_mid)
    _fill(im, 13, 21, 19, 23, s_hi)
    _set(im, 18, 24, rc("yellow", 4))

    # Flanking horizontal mechanical louvers
    for lx in (5, 23):
        _fill(im, lx, 20, lx + 4, 26, s_out)
        for ly in (21, 23, 25):
            _fill(im, lx + 1, ly, lx + 3, ly + 1, cw_mid)
    return im


def _make_kp_prop_mosaic_2x1() -> Image.Image:
    """Decorative teal/cream/gold geometric Pyongyang ceramic tile frieze (32x16)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_mid, st_hi = rc("stone", 0), rc("stone", 4), rc("stone", 6)
    tl_lo, tl_mid, tl_hi = rc("teal", 2), rc("teal", 4), rc("teal", 5)
    cr_mid, cr_top = rc("cream", 4), rc("cream", 6)
    y_mid, y_hi = rc("yellow", 4), rc("yellow", 5)

    # Carved stone architectural molding frame
    _fill(im, 1, 2, 31, 14, st_out)
    _fill(im, 2, 3, 30, 13, st_hi)
    _fill(im, 3, 4, 29, 12, tl_lo)

    # Repeating stepped geometric mosaic tile diamond-wave pattern (4 bays x 6px + margins)
    px = im.load()
    for y in range(4, 12):
        for x in range(3, 29):
            bx = (x - 3) % 6
            by = y - 4
            dist = abs(bx - 2.5) + abs(by - 3.5)
            if dist <= 1.2:
                px[x, y] = y_hi if by <= 3 else y_mid
            elif dist <= 2.2:
                px[x, y] = cr_top if by <= 3 else cr_mid
            elif dist <= 3.2:
                px[x, y] = tl_hi if by <= 3 else tl_mid
            else:
                px[x, y] = tl_lo

    # Bottom stone ledge highlight & shadow
    _fill(im, 1, 13, 31, 14, st_mid)
    _fill(im, 2, 14, 30, 15, st_out)
    return im


def _check_single_8conn(im: Image.Image, pid: str) -> None:
    """Ensure rooftop/wall prop sprite is a single grounded 8-connected mass (no floating pixels)."""
    arr = np.asarray(im.convert("RGBA"))
    mask = arr[:, :, 3] == 255
    h, w = mask.shape
    visited = np.zeros((h, w), dtype=np.bool_)
    comps = 0
    for sy in range(h):
        for sx in range(w):
            if not mask[sy, sx] or visited[sy, sx]:
                continue
            comps += 1
            q = deque([(sy, sx)])
            visited[sy, sx] = True
            while q:
                y, x = q.popleft()
                for dy in (-1, 0, 1):
                    ny = y + dy
                    if 0 <= ny < h:
                        for dx in (-1, 0, 1):
                            if dy == 0 and dx == 0:
                                continue
                            nx = x + dx
                            if 0 <= nx < w and mask[ny, nx] and not visited[ny, nx]:
                                visited[ny, nx] = True
                                q.append((ny, nx))
    assert comps == 1, f"{pid}: expected 1 connected component, found {comps}"


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------

def build_kp_shared_parts(out_dir: Path = OUT_DIR) -> dict[str, Any]:
    out_dir.mkdir(parents=True, exist_ok=True)
    # Remove any stale PNGs in out_dir so the folder stays clean and deterministic
    for old_png in out_dir.glob("*.png"):
        old_png.unlink()

    parts: dict[str, tuple[Image.Image, str]] = {}

    def register(pid: str, im: Image.Image, family: str) -> None:
        assert pid.startswith("kp_"), f"Part '{pid}' must start with 'kp_'"
        assert pid not in parts, f"Duplicate part id '{pid}'"
        parts[pid] = (im, family)

    # 1. Flat Parapet Roof Decks (9-slice: nw, n, ne, w, cA, cB, e, sw, s, se)
    for prefix, deck_map in (
        (
            "kp_deck_teal",
            make_parapet_deck_9slice(
                "coolwhite", "teal", deck_style="concrete", parapet_thick=3, trim_ramp="coolwhite"
            ),
        ),
        (
            "kp_deck_conc",
            make_parapet_deck_9slice(
                "concrete", "concrete", deck_style="gravel", parapet_thick=3, trim_ramp="white"
            ),
        ),
        (
            "kp_deck_cream",
            make_parapet_deck_9slice(
                "stone", "cream", deck_style="tile", parapet_thick=3, trim_ramp="cream"
            ),
        ),
    ):
        for suffix, im in deck_map.items():
            register(f"{prefix}_{suffix}", im, "deck")

    # 2. Sloped 3/4 Roofs (ridge_l/m/r, slope_l/mA/mB/r, eave_l/m/r)
    for prefix, roof_map in (
        ("kp_roof_giwa", _make_kp_roof_giwa()),
        ("kp_roof_green", _make_kp_roof_green()),
        ("kp_roof_slate", _make_kp_roof_slate()),
    ):
        for suffix, im in roof_map.items():
            register(f"{prefix}_{suffix}", im, "roof")

    # 3. Wall Sets (l, mA, mB, r, gf_l, gf_m, gf_r)
    for prefix, wall_map in (
        ("kp_wall_mint", _make_pastel_panel_wall_set("teal", "coolwhite", plinth_ramp="stone")),
        ("kp_wall_coral", _make_pastel_panel_wall_set("pink", "cream", plinth_ramp="stone")),
        (
            "kp_wall_cream",
            make_wall_set("cream", "stone", texture="stone_ashlar", plinth_ramp="stone"),
        ),
        (
            "kp_wall_panel",
            make_wall_set("concrete", "pavement", texture="concrete_panel", plinth_ramp="asphalt"),
        ),
        (
            "kp_wall_rural",
            make_wall_set("white", "stone", texture="stucco", plinth_ramp="stone"),
        ),
    ):
        for suffix, im in wall_map.items():
            register(f"{prefix}_{suffix}", im, "wall")

    # 4. Windows
    register("kp_win_balc_sym", _make_kp_win_balc_sym(), "window")
    register(
        "kp_win_ribbon",
        make_window_overlay("coolwhite", "glass", style="ribbon", sill_ramp="concrete"),
        "window",
    )
    register(
        "kp_win_casement",
        make_window_overlay("white", "glass", style="casement", sill_ramp="concrete"),
        "window",
    )
    register("kp_win_casement_lit", _make_kp_win_casement_lit(), "window")
    register("kp_win_monument_arch", _make_kp_win_monument_arch(), "window")
    register(
        "kp_win_shop_2x1",
        make_window_overlay("steel", "glass", style="shopfront_2x1", sill_ramp="stone"),
        "window",
    )

    # 5. Doors
    register("kp_door_colonnade_2x1", _make_kp_door_colonnade_2x1(), "door")
    register("kp_door_apt_2x1", _make_kp_door_apt_2x1(), "door")
    register("kp_door_shop_2x1", _make_kp_door_shop_2x1(), "door")
    register(
        "kp_door_rural_1x1",
        make_door_overlay("stone", "wood", width_tiles=1, style="wood_panel", canopy_ramp="darkwood"),
        "door",
    )

    # 6. Awnings, Signs & Props
    register("kp_awning_teal_2x1", make_awning_overlay("teal", "coolwhite", width_tiles=2, striped=True), "awning")
    register("kp_awning_red_2x1", make_awning_overlay("red", "cream", width_tiles=2, striped=True), "awning")
    register("kp_sign_civic_red_2x1", _make_kp_sign_civic_red_2x1(), "sign")
    register("kp_sign_shop_blue_2x1", _make_kp_sign_shop_blue_2x1(), "sign")
    register("kp_prop_spire_2x2", _make_kp_prop_spire_2x2(), "prop")
    register("kp_prop_penthouse_2x2", _make_kp_prop_penthouse_2x2(), "prop")
    register("kp_prop_mosaic_2x1", _make_kp_prop_mosaic_2x1(), "prop")
    register("kp_prop_hvac", make_rooftop_prop("hvac", "steel", "concrete"), "prop")
    register("kp_prop_antenna", make_rooftop_prop("antenna_unit", "steel", "concrete"), "prop")
    register("kp_prop_chimney", make_rooftop_prop("chimney", "brick", "stone"), "prop")
    register("kp_prop_solar_2x1", make_rooftop_prop("solar", "steel", "concrete"), "prop")
    register("kp_prop_tank", make_rooftop_prop("water_tank", "steel", "coolwhite"), "prop")

    # Save & strictly verify every part
    index_entries: list[dict[str, Any]] = []
    family_counts: dict[str, int] = {}

    for pid, (im, family) in parts.items():
        if family in ("window", "door", "awning", "sign", "prop"):
            _check_single_8conn(im, pid)
        out_path = out_dir / f"{pid}.png"
        save_modern_part(im, out_path, check_dark0=False)
        info = verify_modern_part(Image.open(out_path), pid)
        family_counts[family] = family_counts.get(family, 0) + 1
        index_entries.append({
            "id": pid,
            "file": out_path.name,
            "family": family,
            "w": info["w"],
            "h": info["h"],
            "opaquePx": info["opaquePx"],
            "dark0Ratio": info["dark0Ratio"],
        })

    # Smoke-test 2-layer compilation & grounding gate using ModernPartLibrary
    lib = ModernPartLibrary(regions=["kp"])
    atlas = LayeredTileAtlas()
    smoke_spec = {
        "id": "kp_smoke_tower",
        "width": 6,
        "height": 8,
        "doorEvents": [{"x": 2, "y": 7, "w": 2, "h": 1}],
        "stamps": [
            {
                "macro": "deck_9slice",
                "x": 0, "y": 1, "w": 6, "h": 3,
                "nw": "kp_deck_teal_nw", "n": "kp_deck_teal_n", "ne": "kp_deck_teal_ne",
                "w_edge": "kp_deck_teal_w", "center": ["kp_deck_teal_cA", "kp_deck_teal_cB"], "e_edge": "kp_deck_teal_e",
                "sw": "kp_deck_teal_sw", "s": "kp_deck_teal_s", "se": "kp_deck_teal_se",
            },
            {"part": "kp_prop_spire_2x2", "x": 2, "y": 0},
            {"part": "kp_prop_hvac", "x": 1, "y": 2},
            {"part": "kp_prop_solar_2x1", "x": 4, "y": 2},
            {"macro": "wall_span", "x": 0, "y": 4, "w": 6, "left": "kp_wall_mint_l", "mids": ["kp_wall_mint_mA", "kp_wall_mint_mB"], "right": "kp_wall_mint_r"},
            {"macro": "wall_span", "x": 0, "y": 5, "w": 6, "left": "kp_wall_mint_l", "mids": ["kp_wall_mint_mB", "kp_wall_mint_mA"], "right": "kp_wall_mint_r"},
            {"macro": "wall_span", "x": 0, "y": 6, "w": 6, "left": "kp_wall_mint_l", "mids": ["kp_wall_mint_mA", "kp_wall_mint_mB"], "right": "kp_wall_mint_r"},
            {"macro": "wall_span", "x": 0, "y": 7, "w": 6, "left": "kp_wall_mint_gf_l", "mids": ["kp_wall_mint_gf_m"], "right": "kp_wall_mint_gf_r"},
            {"part": "kp_win_balc_sym", "x": 1, "y": 4},
            {"part": "kp_win_balc_sym", "x": 4, "y": 4},
            {"part": "kp_prop_mosaic_2x1", "x": 2, "y": 4},
            {"part": "kp_win_casement", "x": 1, "y": 5},
            {"part": "kp_win_casement_lit", "x": 2, "y": 5},
            {"part": "kp_win_casement", "x": 3, "y": 5},
            {"part": "kp_win_casement_lit", "x": 4, "y": 5},
            {"part": "kp_sign_civic_red_2x1", "x": 2, "y": 6},
            {"part": "kp_door_apt_2x1", "x": 2, "y": 7},
        ],
    }
    compiled = lib.compile_building(smoke_spec, atlas, render_images=True, check_grounding=True)
    assert compiled["pixelDiff"] == 0, "Smoke test 2-layer diff must be 0"

    # Write parts_index.json
    index_doc = {
        "region": "kp",
        "regionNameKo": "북한",
        "regionNameEn": "North Korea",
        "palette": "fable-city.json",
        "count": len(index_entries),
        "familyCounts": family_counts,
        "keyFamilies": {
            "decks": ["kp_deck_teal_*", "kp_deck_conc_*", "kp_deck_cream_*"],
            "roofs": ["kp_roof_giwa_*", "kp_roof_green_*", "kp_roof_slate_*"],
            "walls": ["kp_wall_mint_*", "kp_wall_coral_*", "kp_wall_cream_*", "kp_wall_panel_*", "kp_wall_rural_*"],
            "windows": [e["id"] for e in index_entries if e["family"] == "window"],
            "doors": [e["id"] for e in index_entries if e["family"] == "door"],
            "awnings": [e["id"] for e in index_entries if e["family"] == "awning"],
            "signs": [e["id"] for e in index_entries if e["family"] == "sign"],
            "props": [e["id"] for e in index_entries if e["family"] == "prop"],
        },
        "parts": index_entries,
    }
    index_path = out_dir / "parts_index.json"
    index_path.write_text(json.dumps(index_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(
        f"[shared_kp] OK: {len(index_entries)} verified 16px parts written to {out_dir} "
        f"({family_counts}), smoke 2L diff=0, pv=0, av=0, #000000=0px"
    )
    return index_doc


if __name__ == "__main__":
    build_kp_shared_parts()
