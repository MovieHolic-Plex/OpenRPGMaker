"""Shared Regional 16px Modular Part Library — Africa (`af`) for Global Modern 2,000 Catalog.

Generates verified 16px modular PNG parts into:
  tiledata/modern-city/global2000/shared_parts/af/
plus `parts_index.json`.

Strict guarantees:
  - Locked `fable-city.json` palette (pv=0)
  - Binary alpha only (av=0)
  - Zero pure #000000 pixels
  - Top-left directional sunlight, material-colored outlines, genuine 3/4 top-down depth
  - Grounded silhouettes with zero floating islands

Run:
  PYTHONPATH=harness/building-gen python3 scripts/content/modern-bgen-v2/shared_af.py
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

from PIL import Image

from building_gen.combinator import LayeredTileAtlas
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
    make_door_overlay,
    make_parapet_deck_9slice,
    make_rooftop_prop,
    make_sloped_roof_set,
    make_wall_set,
    make_window_overlay,
)

OUT_DIR = SHARED_PARTS_ROOT / "af"


# ---------------------------------------------------------------------------
# Bespoke Pan-African Architectural Refinements & Custom 16px Pixel Art
# ---------------------------------------------------------------------------


def make_af_deck_ochre() -> dict[str, Image.Image]:
    """Maghreb / Sahelian warm ochre adobe terrace with cream coping and cedar toron nibs."""
    tiles = make_parapet_deck_9slice(
        "soil", "cream", deck_style="concrete", parapet_thick=3, trim_ramp="cream"
    )
    # Enhance center B with a warm recessed adobe courtyard skylight/drain curb
    cb = tiles["cB"]
    _fill(cb, 4, 4, 12, 12, rc("cream", 1))
    _fill(cb, 5, 5, 11, 11, rc("cream", 4))
    _fill(cb, 6, 6, 10, 10, rc("soil", 2))
    _fill(cb, 7, 7, 9, 9, rc("soil", 1))
    # Subtle Sahelian cedar beam nibs along south parapet bevel
    s_im = tiles["s"]
    for bx in (3, 11):
        _fill(s_im, bx, 13, bx + 2, 15, rc("wood", 2))
        _set(s_im, bx, 13, rc("cedar", 4))
    return tiles


def make_af_deck_white() -> dict[str, Image.Image]:
    """Casablanca / Tunis whitewashed sun terrace with glazed teal ceramic coping accents."""
    tiles = make_parapet_deck_9slice(
        "white", "white", deck_style="tile", parapet_thick=3, trim_ramp="teal"
    )
    t_mid = rc("teal", 3)
    t_hi = rc("teal", 4)
    t_dk = rc("teal", 1)
    # Add signature Tunisian/Moroccan teal glazed tile trim band along parapet lips
    for key in ("nw", "n", "ne"):
        im = tiles[key]
        x0 = 2 if "w" in key else 0
        x1 = 14 if "e" in key else 16
        _fill(im, x0, 2, x1, 3, t_mid)
    for key in ("sw", "s", "se"):
        im = tiles[key]
        x0 = 2 if "w" in key else 0
        x1 = 14 if "e" in key else 16
        _fill(im, x0, 12, x1, 13, t_hi)
        _fill(im, x0, 13, x1, 14, t_mid)
    for key in ("w", "nw", "sw"):
        im = tiles[key]
        y0 = 2 if "n" in key else 0
        y1 = 14 if "s" in key else 16
        _fill(im, 2, y0, 3, y1, t_mid)
    for key in ("e", "ne", "se"):
        im = tiles[key]
        y0 = 2 if "n" in key else 0
        y1 = 14 if "s" in key else 16
        _fill(im, 13, y0, 14, y1, t_dk)
    return tiles


def make_af_roof_tin_rust() -> dict[str, Image.Image]:
    """West / East African weathered corrugated tin roof with warm rust patina."""
    tiles = make_sloped_roof_set("brick", "soil", pattern="corrugated")
    # Add realistic weathered rust & oxidized streaks on slope_mB
    mb = tiles["slope_mB"]
    px = mb.load()
    for y in range(16):
        for x in range(16):
            if (x * 7 + y * 5) % 13 == 0 and x % 3 != 0:
                px[x, y] = rc("orange", 2)
            elif (x * 11 + y * 3) % 17 == 0:
                px[x, y] = rc("soil", 2)
    return tiles


def make_af_roof_thatch() -> dict[str, Image.Image]:
    """Safari / lodge bundled straw thatch roof with tactile vertical reed fibers & layered eaves."""
    tiles = make_sloped_roof_set("straw", "wood", pattern="thatch")
    s_out, s_dk, s_lo, s_mid, s_hi, s_top = (
        rc("straw", 0),
        rc("straw", 1),
        rc("straw", 2),
        rc("straw", 3),
        rc("straw", 4),
        rc("straw", 5),
    )
    w_out, w_dk, w_mid, w_hi = rc("wood", 0), rc("wood", 1), rc("wood", 3), rc("wood", 5)

    # Repaint inner slope region with vertical bundled grass/reed thatch courses
    for key, im in tiles.items():
        rk, side = key.split("_", 1)
        var = 1 if side == "mB" else 0
        y0 = 8 if rk == "ridge" else 0
        y1 = 11 if rk == "eave" else 16
        x0 = 3 if side == "l" else 0
        x1 = 13 if side == "r" else 16
        px = im.load()
        for y in range(y0, y1):
            course = y % 5
            for x in range(x0, x1):
                # Vertical grass fiber bundles broken into overlapping horizontal tiers
                bundle = (x * 3 + (y // 5) * 5 + var * 2) % 6
                if course == 4 and (x + (y // 5)) % 2 == 0:
                    col = s_dk
                elif course == 4:
                    col = s_lo
                elif bundle == 0:
                    col = s_lo
                elif bundle in (1, 4) and course < 2:
                    col = s_top if (x + y + var) % 5 == 0 else s_hi
                elif bundle == 2:
                    col = s_hi if course == 0 else s_mid
                elif bundle == 5:
                    col = s_lo if course >= 3 else s_mid
                else:
                    col = s_mid
                px[x, y] = col

        # Warm wooden ridge pole cap on ridge row
        if rk == "ridge":
            rx0 = 2 if side == "l" else 0
            rx1 = 14 if side == "r" else 16
            _fill(im, rx0, 2, rx1, 3, w_out)
            _fill(im, rx0, 3, rx1, 5, w_hi)
            _fill(im, rx0, 5, rx1, 7, w_mid)
            _fill(im, rx0, 7, rx1, 8, w_out)

        # Layered overhanging reed-bundle eave fringe
        if rk == "eave":
            ex0 = 2 if side == "l" else 0
            ex1 = 14 if side == "r" else 16
            for x in range(ex0, ex1):
                _set(im, x, 11, s_hi if x % 3 == 1 else s_mid)
                _set(im, x, 12, s_mid if x % 2 == 0 else s_lo)
                _set(im, x, 13, s_dk if x % 3 == 0 else s_lo)
                _set(im, x, 14, w_dk if x % 2 == 1 else s_dk)
                _set(im, x, 15, s_out)
    return tiles


def make_af_wall_adobe() -> dict[str, Image.Image]:
    """Warm ochre Maghreb / Sahelian adobe & mud-plaster wall with timber toron accents on mB."""
    tiles = make_wall_set("soil", "cream", texture="adobe", plinth_ramp="soil")
    # Add subtle projecting Sahelian timber beam ends (torons) on mB
    mb = tiles["mB"]
    for bx in (4, 11):
        _fill(mb, bx, 5, bx + 2, 7, rc("wood", 2))
        _set(mb, bx, 5, rc("cedar", 4))
        _fill(mb, bx, 7, bx + 2, 8, rc("soil", 1))  # tiny cast shadow under peg
    return tiles


def make_af_win_arch_maghreb() -> Image.Image:
    """16x16 bespoke North African pointed horseshoe (keyhole) arch window with teal zellige."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    c_out, c_lo, c_mid, c_hi, c_top = (
        rc("cream", 0),
        rc("cream", 1),
        rc("cream", 3),
        rc("cream", 5),
        rc("cream", 6),
    )
    t_dk, t_mid, t_hi = rc("teal", 1), rc("teal", 3), rc("teal", 4)
    g_out, g_dk, g_mid, g_hi = rc("glass", 0), rc("glass", 1), rc("glass", 3), rc("glass", 5)

    # Outer carved stucco surround
    _fill(im, 2, 1, 14, 14, c_out)
    _fill(im, 3, 2, 13, 13, c_hi)
    # Zellige teal mosaic spandrel accents in upper corners
    _fill(im, 3, 2, 6, 4, t_mid)
    _fill(im, 10, 2, 13, 4, t_mid)
    _set(im, 3, 2, t_hi)
    _set(im, 12, 2, t_dk)

    # Pointed horseshoe arch outline & recessed glass cavity
    # Row y=2: pointed apex
    _fill(im, 7, 2, 9, 3, g_out)
    # Row y=3: widening upper arch
    _fill(im, 5, 3, 11, 4, g_out)
    _fill(im, 6, 3, 10, 4, g_dk)
    # Rows y=4..6: broad horseshoe belly
    _fill(im, 4, 4, 12, 7, g_out)
    _fill(im, 5, 4, 11, 7, g_mid)
    _fill(im, 5, 4, 11, 5, g_dk)
    # Rows y=7..11: pinched keyhole shaft (classic Maghreb horseshoe!)
    _fill(im, 5, 7, 11, 12, g_out)
    _fill(im, 6, 7, 10, 12, g_mid)
    # Subtle inner cornice pinch highlight
    _set(im, 4, 7, c_top)
    _set(im, 11, 7, c_mid)

    # Slender carved mashrabiya mullion & sunlit diamond lattice glint
    _fill(im, 7, 4, 9, 12, c_lo)
    _set(im, 7, 5, c_hi)
    _set(im, 7, 8, c_hi)
    _set(im, 6, 6, g_hi)
    _set(im, 9, 9, g_hi)
    _set(im, 6, 10, g_hi)

    # Carved overhanging cream sill
    _fill(im, 1, 12, 15, 13, c_top)
    _fill(im, 1, 13, 15, 14, c_mid)
    _fill(im, 2, 14, 14, 15, c_out)
    return im


def make_af_win_louver() -> Image.Image:
    """16x16 tropical West/East African slatted timber jalousie louver window."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    w_out, w_lo, w_mid, w_hi = rc("wood", 0), rc("wood", 2), rc("cedar", 3), rc("cedar", 5)
    dk = rc("darkwood", 1)
    s_hi, s_lo = rc("cream", 5), rc("cream", 1)

    _fill(im, 2, 2, 14, 13, w_out)
    _fill(im, 3, 3, 13, 12, w_mid)
    # Crisp angled horizontal ventilation louver slats
    for y in (4, 6, 8, 10):
        _fill(im, 4, y, 12, y + 1, dk)      # recessed shadow gap
        _fill(im, 4, y + 1, 12, y + 2, w_hi)  # sunlit slat top bevel
    # Side shadow groove
    _fill(im, 12, 3, 13, 12, w_lo)
    # Projecting cream plaster sill
    _fill(im, 1, 12, 15, 13, s_hi)
    _fill(im, 1, 13, 15, 14, s_lo)
    _fill(im, 2, 14, 14, 15, w_out)
    return im


def make_af_win_breeze() -> Image.Image:
    """16x16 tropical modernist African patterned concrete breeze-block (brise-soleil) screen."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    c_out, c_lo, c_mid, c_hi, c_top = (
        rc("concrete", 0),
        rc("concrete", 2),
        rc("concrete", 4),
        rc("concrete", 5),
        rc("concrete", 6),
    )
    void = rc("ink", 1)

    # Outer molded concrete frame
    _fill(im, 1, 2, 15, 14, c_out)
    _fill(im, 2, 3, 14, 13, c_hi)
    # 2x2 patterned sun-screen cells (each 5x4 inside frame)
    cells = ((3, 4), (9, 4), (3, 9), (9, 9))
    for cx, cy in cells:
        _fill(im, cx, cy, cx + 4, cy + 3, void)
        # Diagonal / diamond breeze-block concrete rib inside each cell
        _set(im, cx + 1, cy + 1, c_top)
        _set(im, cx + 2, cy + 1, c_mid)
        _set(im, cx + 1, cy + 2, c_lo)
        # Lit bottom-right bevel of cell opening
        _fill(im, cx, cy + 3, cx + 4, cy + 4, c_mid)
    # Central sunlit concrete mullion cross
    _fill(im, 7, 3, 9, 13, c_top)
    _fill(im, 8, 3, 9, 13, c_mid)
    _fill(im, 2, 7, 14, 9, c_top)
    _fill(im, 2, 8, 14, 9, c_lo)
    # Concrete sill
    _fill(im, 1, 13, 15, 14, c_top)
    _fill(im, 1, 14, 15, 15, c_out)
    return im


def make_af_door_carved_2x1() -> Image.Image:
    """32x16 bespoke Zanzibari / Swahili carved double timber portal with brass bosses."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    dw_out, dw_dk, dw_mid = rc("darkwood", 0), rc("darkwood", 2), rc("darkwood", 4)
    w_lo, w_mid, w_hi = rc("wood", 2), rc("wood", 4), rc("wood", 6)
    cd_hi, cd_top = rc("cedar", 5), rc("cedar", 6)
    br_lo, br_mid, br_hi = rc("yellow", 2), rc("yellow", 4), rc("yellow", 5)
    st_hi, st_lo = rc("cream", 5), rc("stone", 1)

    # Heavy carved surround frame (x=2..30, y=0..15)
    _fill(im, 2, 0, 30, 16, dw_out)
    _fill(im, 3, 1, 29, 15, w_mid)

    # Ornate carved Swahili floral/geometric lintel frieze (y=1..3)
    _fill(im, 3, 1, 29, 4, w_lo)
    for lx in range(4, 28, 3):
        _set(im, lx, 1, cd_top)
        _set(im, lx + 1, 2, cd_hi)
        _set(im, lx, 2, w_hi)
    # Central carved lotus/rosette crest on lintel
    _fill(im, 14, 1, 18, 3, cd_top)
    _set(im, 15, 1, br_hi)
    _set(im, 16, 1, br_mid)
    _fill(im, 3, 3, 29, 4, dw_out)

    # Carved vertical side pilasters with rope-relief dots
    for py in range(4, 14, 2):
        _set(im, 3, py, cd_hi)
        _set(im, 4, py + 1, w_hi)
        _set(im, 28, py, w_hi)
        _set(im, 27, py + 1, w_lo)

    # Recessed double hardwood leaves (x=5..27, y=4..14)
    _fill(im, 5, 4, 27, 14, dw_dk)
    _fill(im, 6, 5, 15, 13, w_lo)
    _fill(im, 17, 5, 26, 13, w_lo)

    # Carved central astragal post (kipini)
    _fill(im, 15, 4, 17, 14, dw_out)
    for py in range(5, 13, 2):
        _set(im, 15, py, cd_hi)
        _set(im, 16, py + 1, w_mid)

    # Iconic Zanzibari brass hemispherical studs (bosses) in 3x2 grid per leaf!
    for leaf_x0 in (7, 18):
        for bx in (leaf_x0, leaf_x0 + 3, leaf_x0 + 6):
            for by in (6, 9, 11):
                _set(im, bx, by, br_hi)
                _set(im, bx + 1, by, br_lo)
                _set(im, bx, by + 1, dw_out)

    # Brass door pull rings flanking center post
    _set(im, 14, 9, br_mid)
    _set(im, 17, 9, br_mid)

    # Grounded coral-limestone threshold step flush at y=15
    _fill(im, 1, 14, 31, 15, st_hi)
    _fill(im, 1, 15, 31, 16, st_lo)
    return im


def make_af_door_arch_1x1() -> Image.Image:
    """16x16 bespoke teal Maghreb horseshoe-arched doorway with brass stud arc."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    w_out, w_mid, w_hi, w_top = rc("white", 0), rc("white", 3), rc("white", 5), rc("white", 6)
    t_out, t_dk, t_mid, t_hi = rc("teal", 0), rc("teal", 1), rc("teal", 3), rc("teal", 4)
    br = rc("yellow", 4)
    st_hi, st_lo = rc("cream", 4), rc("stone", 1)

    # Carved whitewashed plaster portal surround
    _fill(im, 1, 0, 15, 16, w_out)
    _fill(im, 2, 1, 14, 14, w_hi)
    _fill(im, 2, 1, 14, 2, w_top)
    # Zellige teal corner accents
    _set(im, 2, 2, t_mid)
    _set(im, 13, 2, t_mid)

    # Pointed horseshoe arch doorway recess
    _fill(im, 7, 2, 9, 3, t_out)
    _fill(im, 5, 3, 11, 4, t_out)
    _fill(im, 6, 3, 10, 4, t_dk)
    _fill(im, 3, 4, 13, 7, t_out)
    _fill(im, 4, 4, 12, 7, t_mid)
    # Horseshoe pinch inward from y=7..14
    _fill(im, 4, 7, 12, 14, t_out)
    _fill(im, 5, 7, 11, 14, t_mid)

    # Vertical plank seams + sunlit left bevel
    _fill(im, 5, 5, 6, 14, t_hi)
    _fill(im, 7, 4, 8, 14, t_dk)
    _fill(im, 10, 5, 11, 14, t_dk)

    # Decorative brass nail-stud arch & knocker
    for nx, ny in ((6, 4), (9, 4), (5, 6), (10, 6), (8, 9)):
        _set(im, nx, ny, br)

    # Flush stone threshold step at bottom
    _fill(im, 1, 14, 15, 15, st_hi)
    _fill(im, 1, 15, 15, 16, st_lo)
    return im


def make_af_sign_market_2x1() -> Image.Image:
    """32x16 vibrant hand-painted pan-African market signboard fascia."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_mid = rc("steel", 0), rc("steel", 3)
    g_out, g_dk, g_mid = rc("green", 0), rc("green", 1), rc("green", 3)
    y_hi, y_top = rc("yellow", 4), rc("yellow", 5)
    r_mid = rc("red", 3)
    w_top = rc("white", 6)

    # Main painted metal fascia frame
    _fill(im, 1, 2, 31, 14, st_out)
    _fill(im, 2, 3, 30, 13, g_dk)
    # Pan-African tricolor festive top header stripe (red / yellow / green)
    _fill(im, 2, 3, 11, 5, r_mid)
    _fill(im, 11, 3, 21, 5, y_hi)
    _fill(im, 21, 3, 30, 5, g_mid)
    _fill(im, 2, 5, 30, 6, g_out)
    # Crisp hand-painted signboard glyph blocks (no brand logos)
    for idx, gx in enumerate(range(4, 27, 4)):
        col = y_top if idx % 2 == 0 else w_top
        _fill(im, gx, 7, gx + 2, 11, col)
        if idx % 3 != 1:
            _set(im, gx + 2, 8, col)
        else:
            _set(im, gx + 2, 10, col)
    # Bottom bevel & grounded mounting brackets
    _fill(im, 2, 12, 30, 13, y_hi)
    _fill(im, 5, 14, 8, 15, st_out)
    _set(im, 6, 14, st_mid)
    _fill(im, 24, 14, 27, 15, st_out)
    _set(im, 25, 14, st_mid)
    return im


def make_af_prop_water_tank() -> Image.Image:
    """16x16 iconic black/dark-blue polyethylene ribbed African rooftop water tank (JoJo/Roto)."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    n_out, n_dk, n_mid, n_hi = rc("navy", 0), rc("navy", 1), rc("navy", 2), rc("navy", 4)
    b_mid, b_hi = rc("blue", 3), rc("blue", 4)
    st_out, st_mid, st_hi = rc("steel", 0), rc("steel", 3), rc("steel", 5)

    # Grounded steel/concrete tank pedestal stand (y=12..15)
    _fill(im, 2, 12, 14, 15, st_out)
    _fill(im, 3, 13, 13, 14, st_mid)
    _fill(im, 3, 12, 13, 13, st_hi)

    # Top circular inspection hatch cap (y=1..3, connected to dome lid)
    _fill(im, 6, 1, 10, 3, n_out)
    _fill(im, 7, 1, 9, 2, b_hi)

    # Molded polyethylene tank body (x=3..13, y=2..13)
    _fill(im, 3, 3, 13, 13, n_out)
    _fill(im, 4, 2, 12, 13, n_out)
    # 3/4 domed lid top (y=3..5)
    _fill(im, 4, 3, 12, 5, n_mid)
    _fill(im, 5, 3, 9, 4, b_hi)
    # Vertical cylindrical poly tank sides with left specular highlight
    _fill(im, 4, 5, 12, 12, n_dk)
    _fill(im, 5, 5, 8, 12, n_mid)
    _fill(im, 5, 5, 7, 12, b_mid)
    _fill(im, 6, 5, 7, 11, b_hi)
    # Horizontal molded structural reinforcement ribs
    for ry in (6, 8, 10):
        _fill(im, 4, ry, 12, ry + 1, n_out)
        _fill(im, 5, ry, 8, ry + 1, n_hi)

    # Side PVC outlet pipe descending cleanly to pedestal base
    _fill(im, 13, 10, 15, 14, st_out)
    _set(im, 13, 10, st_hi)
    _set(im, 13, 11, st_mid)
    _set(im, 13, 12, st_mid)
    return im


def make_af_prop_dome_2x2() -> Image.Image:
    """32x32 bespoke whitewashed Maghreb / Swahili courtyard dome (koubba) with brass finial."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    w_out, w_sh, w_lo, w_mid, w_hi, w_top = (
        rc("white", 0),
        rc("white", 1),
        rc("white", 2),
        rc("white", 4),
        rc("white", 5),
        rc("white", 6),
    )
    cw_lo, cw_mid = rc("coolwhite", 1), rc("coolwhite", 2)
    t_dk, t_mid, t_hi = rc("teal", 1), rc("teal", 3), rc("teal", 4)
    g_dk = rc("glass", 1)
    br_lo, br_mid, br_hi = rc("yellow", 2), rc("yellow", 4), rc("yellow", 5)

    # Grounded 3/4 plaster drum base (x=3..29, y=17..31)
    _fill(im, 3, 17, 29, 31, w_out)
    _fill(im, 4, 18, 28, 30, w_mid)
    # Top-left lit left wall & shaded right wall
    _fill(im, 4, 18, 17, 29, w_hi)
    _fill(im, 4, 18, 8, 29, w_top)
    _fill(im, 21, 18, 28, 29, w_lo)
    # Decorative teal glazed frieze cornice below dome springline
    _fill(im, 3, 17, 29, 18, t_dk)
    _fill(im, 4, 18, 28, 19, t_mid)
    _fill(im, 4, 18, 14, 19, t_hi)
    # Three small arched clerestory vents on drum front
    for vx in (8, 15, 22):
        _fill(im, vx, 22, vx + 2, 26, w_out)
        _fill(im, vx, 23, vx + 2, 26, g_dk)
        _set(im, vx, 21, t_dk)
        _set(im, vx + 1, 21, t_dk)
    # Ground contact plinth & shadow
    _fill(im, 2, 29, 30, 30, w_lo)
    _fill(im, 2, 30, 30, 31, w_out)

    # 3/4 hemispherical whitewashed dome rising y=4..18 (center cx=15.5, cy=17.5, rx=11.5, ry=13.0)
    cx, cy = 15.5, 17.5
    rx, ry = 11.4, 12.8
    px = im.load()
    for y in range(4, 18):
        for x in range(4, 28):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                if d2 > 0.84:
                    col = w_out
                else:
                    # Directional top-left sunlight on sphere
                    nz = math.sqrt(max(0.0, 1.0 - d2))
                    light = (-0.58 * nx) + (-0.52 * ny) + (0.62 * nz)
                    # Subtle plastered vertical dome rib lines
                    rib = abs(nx) in (0.0,) or (abs(x - 15.5) in (0.5, 4.5, 8.5) and y > 7)
                    if light > 0.78:
                        col = w_top
                    elif light > 0.50:
                        col = w_hi if not rib else w_mid
                    elif light > 0.22:
                        col = w_mid if not rib else w_lo
                    elif light > -0.05:
                        col = cw_mid
                    else:
                        col = cw_lo if not rib else w_sh
                px[x, y] = col

    # Gleaming brass finial (orb + spike) solidly connected at apex (y=1..5)
    _fill(im, 15, 1, 17, 5, br_lo)
    _set(im, 15, 1, br_hi)
    _set(im, 15, 2, br_hi)
    _set(im, 16, 2, br_mid)
    _fill(im, 14, 3, 18, 5, br_lo)
    _set(im, 15, 3, br_hi)
    _set(im, 16, 3, br_mid)
    return im


def make_af_prop_crenel_2x1() -> Image.Image:
    """32x16 Maghreb / Sahelian stepped adobe parapet battlement accent (crenellations)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    s_out, s_dk, s_lo, s_mid, s_hi = (
        rc("soil", 0),
        rc("soil", 1),
        rc("soil", 2),
        rc("soil", 3),
        rc("soil", 4),
    )
    c_mid, c_hi, c_top = rc("cream", 3), rc("cream", 5), rc("cream", 6)
    w_dk, cd_hi = rc("wood", 1), rc("cedar", 4)

    # Continuous grounded adobe parapet base rail (y=10..15)
    _fill(im, 0, 10, 32, 16, s_out)
    _fill(im, 0, 11, 32, 12, c_hi)
    _fill(im, 0, 12, 32, 15, s_mid)
    _fill(im, 0, 14, 32, 15, s_lo)
    _fill(im, 0, 15, 32, 16, s_out)

    # Four stepped kasbah merlons spaced cleanly across 32px
    for mx in (2, 10, 18, 26):
        # Wide lower step (6px wide, y=8..11)
        _fill(im, mx - 1, 8, mx + 5, 11, s_out)
        _fill(im, mx, 9, mx + 4, 11, s_mid)
        _fill(im, mx, 9, mx + 2, 11, c_hi)
        # Middle step (4px wide, y=6..9)
        _fill(im, mx, 6, mx + 4, 9, s_out)
        _fill(im, mx + 1, 7, mx + 3, 9, s_hi)
        _set(im, mx + 1, 7, c_top)
        # Pointed merlon crown (2px wide, y=4..6)
        _fill(im, mx + 1, 4, mx + 3, 6, s_out)
        _set(im, mx + 1, 5, c_top)
        _set(im, mx + 2, 5, c_mid)
        # Matching Sahelian cedar toron peg below each merlon
        _fill(im, mx + 1, 13, mx + 3, 14, w_dk)
        _set(im, mx + 1, 13, cd_hi)
    return im


# ---------------------------------------------------------------------------
# Main Builder & Verification Suite
# ---------------------------------------------------------------------------


def build_all_af_parts() -> dict[str, Any]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    # Remove any stale af_*.png if re-run
    for old in OUT_DIR.glob("af_*.png"):
        old.unlink()

    parts: list[tuple[str, str, Image.Image]] = []  # (part_id, family, image)

    def add_group(prefix: str, family: str, mapping: dict[str, Image.Image]) -> None:
        for suffix, im in mapping.items():
            parts.append((f"{prefix}_{suffix}", family, im))

    # 1. Flat parapet roof decks (9-slice: nw, n, ne, w, cA, cB, e, sw, s, se)
    add_group("af_deck_ochre", "deck", make_af_deck_ochre())
    add_group("af_deck_white", "deck", make_af_deck_white())
    add_group(
        "af_deck_conc",
        "deck",
        make_parapet_deck_9slice(
            "concrete", "stone", deck_style="concrete", parapet_thick=3, trim_ramp="concrete"
        ),
    )

    # 2. Sloped 3/4 roofs (ridge_l/m/r, slope_l/mA/mB/r, eave_l/m/r)
    add_group("af_roof_tin_rust", "roof", make_af_roof_tin_rust())
    add_group(
        "af_roof_tin_blue",
        "roof",
        make_sloped_roof_set("tile", "steel", pattern="corrugated"),
    )
    add_group(
        "af_roof_terra",
        "roof",
        make_sloped_roof_set("rooftile", "cream", pattern="terracotta"),
    )
    add_group("af_roof_thatch", "roof", make_af_roof_thatch())

    # 3. Wall sets (l, mA, mB, r, gf_l, gf_m, gf_r)
    add_group("af_wall_adobe", "wall", make_af_wall_adobe())
    add_group(
        "af_wall_white",
        "wall",
        make_wall_set("white", "blue", texture="stucco", plinth_ramp="tile"),
    )
    add_group(
        "af_wall_bokaap_orange",
        "wall",
        make_wall_set("orange", "white", texture="stucco", plinth_ramp="stone"),
    )
    add_group(
        "af_wall_bokaap_teal",
        "wall",
        make_wall_set("teal", "white", texture="stucco", plinth_ramp="stone"),
    )
    add_group(
        "af_wall_conc",
        "wall",
        make_wall_set("concrete", "yellow", texture="concrete_panel", plinth_ramp="stone"),
    )
    add_group(
        "af_wall_glass",
        "wall",
        make_wall_set("glass", "steel", texture="curtain_glass", plinth_ramp="steel"),
    )

    # 4. Windows
    parts.extend([
        ("af_win_arch_maghreb", "window", make_af_win_arch_maghreb()),
        ("af_win_louver", "window", make_af_win_louver()),
        ("af_win_breeze", "window", make_af_win_breeze()),
        (
            "af_win_casement",
            "window",
            make_window_overlay("white", "glass", style="casement", sill_ramp="stone", lit=False),
        ),
        (
            "af_win_casement_lit",
            "window",
            make_window_overlay("white", "glass", style="casement", sill_ramp="stone", lit=True),
        ),
        (
            "af_win_shop_2x1",
            "window",
            make_window_overlay("steel", "glass", style="shopfront_2x1", sill_ramp="concrete", lit=False),
        ),
    ])

    # 5. Doors
    parts.extend([
        ("af_door_carved_2x1", "door", make_af_door_carved_2x1()),
        ("af_door_arch_1x1", "door", make_af_door_arch_1x1()),
        (
            "af_door_shutter_2x1",
            "door",
            make_door_overlay("steel", "tile", width_tiles=2, style="shutter", canopy_ramp="concrete"),
        ),
        (
            "af_door_glass_2x1",
            "door",
            make_door_overlay("steel", "glass", width_tiles=2, style="glass_auto", canopy_ramp="concrete"),
        ),
    ])

    # 6. Awnings, Signs & Props
    parts.extend([
        (
            "af_awning_yellow_2x1",
            "awning",
            make_awning_overlay("yellow", "white", width_tiles=2, striped=True),
        ),
        (
            "af_awning_red_2x1",
            "awning",
            make_awning_overlay("red", "cream", width_tiles=2, striped=True),
        ),
        (
            "af_awning_teal_2x1",
            "awning",
            make_awning_overlay("teal", "white", width_tiles=2, striped=True),
        ),
        ("af_sign_market_2x1", "sign", make_af_sign_market_2x1()),
        ("af_prop_water_tank", "prop", make_af_prop_water_tank()),
        ("af_prop_sat_dish", "prop", make_rooftop_prop("sat_dish", "steel", "white")),
        ("af_prop_solar_2x1", "prop", make_rooftop_prop("solar", "steel", "concrete")),
        ("af_prop_dome_2x2", "prop", make_af_prop_dome_2x2()),
        ("af_prop_hvac", "prop", make_rooftop_prop("hvac", "steel", "concrete")),
        ("af_prop_antenna", "prop", make_rooftop_prop("antenna_unit", "steel", "concrete")),
        ("af_prop_crenel_2x1", "prop", make_af_prop_crenel_2x1()),
    ])

    # Save & strictly verify every part
    index_entries: list[dict[str, Any]] = []
    seen: set[str] = set()
    for pid, fam, im in parts:
        assert pid.startswith("af_"), f"Part ID must start with af_: {pid}"
        assert pid not in seen, f"Duplicate part ID: {pid}"
        seen.add(pid)
        out_fp = OUT_DIR / f"{pid}.png"
        save_modern_part(im, out_fp)
        info = verify_modern_part(im, pid)
        index_entries.append({
            "id": pid,
            "file": out_fp.name,
            "family": fam,
            "w": info["w"],
            "h": info["h"],
            "opaquePx": info["opaquePx"],
            "dark0Ratio": info["dark0Ratio"],
        })

    # Verify via ModernPartLibrary & role inference
    lib = ModernPartLibrary(regions=["af"])
    for entry in index_entries:
        pid = entry["id"]
        assert pid in lib.part_images, f"ModernPartLibrary failed to load {pid}"
        entry["role"] = lib.part_roles[pid]

    # Smoke-test 3 representative pan-African buildings in memory (2-layer + grounding gate)
    _run_assembly_smoke_tests(lib)

    families_summary = {
        "decks": ["af_deck_ochre", "af_deck_white", "af_deck_conc"],
        "roofs": ["af_roof_tin_rust", "af_roof_tin_blue", "af_roof_terra", "af_roof_thatch"],
        "walls": [
            "af_wall_adobe",
            "af_wall_white",
            "af_wall_bokaap_orange",
            "af_wall_bokaap_teal",
            "af_wall_conc",
            "af_wall_glass",
        ],
        "windows": [e["id"] for e in index_entries if e["family"] == "window"],
        "doors": [e["id"] for e in index_entries if e["family"] == "door"],
        "awnings": [e["id"] for e in index_entries if e["family"] == "awning"],
        "signs": [e["id"] for e in index_entries if e["family"] == "sign"],
        "props": [e["id"] for e in index_entries if e["family"] == "prop"],
    }

    index_doc = {
        "region": "af",
        "palette": "fable-city.json",
        "count": len(index_entries),
        "families": families_summary,
        "parts": index_entries,
    }
    (OUT_DIR / "parts_index.json").write_text(
        json.dumps(index_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"[shared_af] OK: {len(index_entries)} verified 16px modular parts saved to {OUT_DIR}")
    return index_doc


def _run_assembly_smoke_tests(lib: ModernPartLibrary) -> None:
    """Compile representative pan-African test buildings in memory to validate grounding & 2-layer diff=0."""
    atlas = LayeredTileAtlas()
    samples = [
        # 1. Casablanca / Tunis whitewashed riad with courtyard dome + Maghreb arch windows + teal door
        {
            "id": "_smoke_af_maghreb_riad",
            "width": 6,
            "height": 6,
            "doorEvents": [{"x": 2, "y": 5, "w": 1, "h": 1}],
            "stamps": [
                {
                    "macro": "deck_9slice",
                    "x": 0, "y": 0, "w": 6, "h": 3,
                    "nw": "af_deck_white_nw", "n": "af_deck_white_n", "ne": "af_deck_white_ne",
                    "w_edge": "af_deck_white_w", "center": ["af_deck_white_cA", "af_deck_white_cB"],
                    "e_edge": "af_deck_white_e",
                    "sw": "af_deck_white_sw", "s": "af_deck_white_s", "se": "af_deck_white_se",
                },
                {"part": "af_prop_dome_2x2", "x": 2, "y": 0},
                {"part": "af_prop_sat_dish", "x": 4, "y": 1},
                {
                    "macro": "wall_span", "x": 0, "y": 3, "w": 6,
                    "left": "af_wall_white_l", "mids": ["af_wall_white_mA", "af_wall_white_mB"], "right": "af_wall_white_r",
                },
                {
                    "macro": "wall_span", "x": 0, "y": 4, "w": 6,
                    "left": "af_wall_white_l", "mids": ["af_wall_white_mB", "af_wall_white_mA"], "right": "af_wall_white_r",
                },
                {
                    "macro": "wall_span", "x": 0, "y": 5, "w": 6,
                    "left": "af_wall_white_gf_l", "mids": ["af_wall_white_gf_m"], "right": "af_wall_white_gf_r",
                },
                {"part": "af_win_arch_maghreb", "x": 1, "y": 3},
                {"part": "af_win_arch_maghreb", "x": 4, "y": 3},
                {"part": "af_win_breeze", "x": 1, "y": 4},
                {"part": "af_win_louver", "x": 4, "y": 4},
                {"part": "af_door_arch_1x1", "x": 2, "y": 5},
                {"part": "af_awning_teal_2x1", "x": 3, "y": 4},
            ],
        },
        # 2. Cape Town Bo-Kaap / Stone Town house with terracotta roof & Zanzibari carved portal
        {
            "id": "_smoke_af_bokaap_swahili",
            "width": 6,
            "height": 6,
            "doorEvents": [{"x": 2, "y": 5, "w": 2, "h": 1}],
            "stamps": [
                {"macro": "wall_span", "x": 0, "y": 0, "w": 6, "left": "af_roof_terra_ridge_l", "mids": ["af_roof_terra_ridge_m"], "right": "af_roof_terra_ridge_r"},
                {"macro": "wall_span", "x": 0, "y": 1, "w": 6, "left": "af_roof_terra_slope_l", "mids": ["af_roof_terra_slope_mA", "af_roof_terra_slope_mB"], "right": "af_roof_terra_slope_r"},
                {"macro": "wall_span", "x": 0, "y": 2, "w": 6, "left": "af_roof_terra_eave_l", "mids": ["af_roof_terra_eave_m"], "right": "af_roof_terra_eave_r"},
                {"macro": "wall_span", "x": 0, "y": 3, "w": 6, "left": "af_wall_bokaap_orange_l", "mids": ["af_wall_bokaap_orange_mA", "af_wall_bokaap_orange_mB"], "right": "af_wall_bokaap_orange_r"},
                {"macro": "wall_span", "x": 0, "y": 4, "w": 6, "left": "af_wall_bokaap_orange_l", "mids": ["af_wall_bokaap_orange_mB", "af_wall_bokaap_orange_mA"], "right": "af_wall_bokaap_orange_r"},
                {"macro": "wall_span", "x": 0, "y": 5, "w": 6, "left": "af_wall_bokaap_orange_gf_l", "mids": ["af_wall_bokaap_orange_gf_m"], "right": "af_wall_bokaap_orange_gf_r"},
                {"part": "af_win_casement", "x": 1, "y": 3},
                {"part": "af_win_casement_lit", "x": 4, "y": 3},
                {"part": "af_door_carved_2x1", "x": 2, "y": 5},
            ],
        },
        # 3. Lagos / Nairobi commercial concrete block with water tank, solar, sign & shutter
        {
            "id": "_smoke_af_lagos_commercial",
            "width": 6,
            "height": 6,
            "doorEvents": [{"x": 2, "y": 5, "w": 2, "h": 1}],
            "stamps": [
                {
                    "macro": "deck_9slice",
                    "x": 0, "y": 0, "w": 6, "h": 2,
                    "nw": "af_deck_conc_nw", "n": "af_deck_conc_n", "ne": "af_deck_conc_ne",
                    "w_edge": "af_deck_conc_w", "center": ["af_deck_conc_cA", "af_deck_conc_cB"],
                    "e_edge": "af_deck_conc_e",
                    "sw": "af_deck_conc_sw", "s": "af_deck_conc_s", "se": "af_deck_conc_se",
                },
                {"part": "af_prop_water_tank", "x": 1, "y": 0},
                {"part": "af_prop_solar_2x1", "x": 2, "y": 0},
                {"part": "af_prop_hvac", "x": 4, "y": 0},
                {"macro": "wall_span", "x": 0, "y": 2, "w": 6, "left": "af_wall_conc_l", "mids": ["af_wall_conc_mA", "af_wall_conc_mB"], "right": "af_wall_conc_r"},
                {"macro": "wall_span", "x": 0, "y": 3, "w": 6, "left": "af_wall_conc_l", "mids": ["af_wall_conc_mB", "af_wall_conc_mA"], "right": "af_wall_conc_r"},
                {"macro": "wall_span", "x": 0, "y": 4, "w": 6, "left": "af_wall_conc_l", "mids": ["af_wall_conc_mA", "af_wall_conc_mB"], "right": "af_wall_conc_r"},
                {"macro": "wall_span", "x": 0, "y": 5, "w": 6, "left": "af_wall_conc_gf_l", "mids": ["af_wall_conc_gf_m"], "right": "af_wall_conc_gf_r"},
                {"part": "af_win_breeze", "x": 1, "y": 2},
                {"part": "af_win_casement", "x": 4, "y": 2},
                {"part": "af_sign_market_2x1", "x": 2, "y": 3},
                {"part": "af_awning_yellow_2x1", "x": 2, "y": 4},
                {"part": "af_door_shutter_2x1", "x": 2, "y": 5},
                {"part": "af_win_shop_2x1", "x": 4, "y": 5},
            ],
        },
    ]
    for spec in samples:
        res = lib.compile_building(spec, atlas, render_images=True, check_grounding=True)
        assert res["pixelDiff"] == 0


if __name__ == "__main__":
    build_all_af_parts()
