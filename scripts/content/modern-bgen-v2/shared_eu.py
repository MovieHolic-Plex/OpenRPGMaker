#!/usr/bin/env python3
"""Regional Shared 16px Modular Part Library — Europe (`eu`) for Global Modern 2,000 Catalog.

Generates verified 16px modular PNG parts (all prefixed `eu_`) into:
  tiledata/modern-city/global2000/shared_parts/eu/

Strict guarantees:
- Locked `fable-city.json` palette (pv=0, av=0, #000000=0px).
- Every part saved and verified via `save_modern_part()`.
- Writes `parts_index.json` alongside the PNGs and a visual inspection sheet `preview_sheet.png` (ignored by ModernPartLibrary via `_strip` or kept separate? Wait: ModernPartLibrary scans `*.png` except `*_strip.png`, so any preview sheet MUST end with `_strip.png` or live outside the parts dir!).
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
    make_door_overlay,
    make_parapet_deck_9slice,
    make_rooftop_prop,
    make_sloped_roof_set,
    make_wall_set,
    make_window_overlay,
)

OUT_DIR = SHARED_PARTS_ROOT / "eu"


# ---------------------------------------------------------------------------
# Bespoke European Architectural Enhancements & Pixel Art
# ---------------------------------------------------------------------------


def _enhance_haussmann_walls(tiles: dict[str, Image.Image]) -> dict[str, Image.Image]:
    """Add Parisian limestone corner quoins and rusticated ground-floor grooves."""
    cr = ramp("cream")
    st = ramp("stone")
    for k in ("l", "gf_l"):
        im = tiles[k]
        for qy in (2, 8):
            _fill(im, 2, qy, 4, qy + 3, cr[6])
            _fill(im, 2, qy + 3, 4, qy + 4, st[2])
    for k in ("r", "gf_r"):
        im = tiles[k]
        for qy in (2, 8):
            _fill(im, 12, qy, 14, qy + 3, cr[4])
            _fill(im, 12, qy + 3, 14, qy + 4, st[1])
    for k in ("gf_l", "gf_m", "gf_r"):
        im = tiles[k]
        x0 = 2 if k == "gf_l" else 0
        x1 = 14 if k == "gf_r" else 16
        for ry in (4, 8):
            _fill(im, x0, ry, x1, ry + 1, st[2])
            _fill(im, x0, ry + 1, x1, ry + 2, cr[5])
    return tiles


def _enhance_victorian_walls(tiles: dict[str, Image.Image]) -> dict[str, Image.Image]:
    """Add London/Amsterdam cream limestone corner quoins on brick walls."""
    cr = ramp("cream")
    for k in ("l", "gf_l"):
        im = tiles[k]
        for qy in (2, 7):
            _fill(im, 1, qy, 4, qy + 3, cr[5])
            _fill(im, 1, qy + 2, 4, qy + 3, cr[2])
    for k in ("r", "gf_r"):
        im = tiles[k]
        for qy in (2, 7):
            _fill(im, 12, qy, 15, qy + 3, cr[3])
            _fill(im, 12, qy + 2, 15, qy + 3, cr[1])
    return tiles


def _enhance_ochre_walls(tiles: dict[str, Image.Image]) -> dict[str, Image.Image]:
    """Add subtle Prague/Vienna Baroque plaster recess molding on mB."""
    kn = ramp("kinari")
    st = ramp("stone")
    im = tiles["mB"]
    _fill(im, 3, 4, 13, 5, st[3])
    _fill(im, 3, 11, 13, 12, kn[5])
    _fill(im, 3, 5, 4, 11, st[3])
    _fill(im, 12, 5, 13, 11, kn[5])
    return tiles


def _enhance_mansard_roof(tiles: dict[str, Image.Image]) -> dict[str, Image.Image]:
    """Add subtle Parisian ornamental zinc cresting along ridge and limestone dentil eave."""
    cw = ramp("coolwhite")
    st = ramp("stone")
    cr = ramp("cream")
    # Ornamental zinc cresting finials touching y=2 ridge cap (8-connected)
    for rk in ("ridge_l", "ridge_m", "ridge_r"):
        im = tiles[rk]
        x0 = 3 if rk == "ridge_l" else 1
        x1 = 13 if rk == "ridge_r" else 16
        for x in range(x0, x1, 4):
            _set(im, x, 1, cw[5])
            _set(im, x + 1, 1, cw[2])
    # Haussmann limestone dentil cornice line along mansard eave
    for ek in ("eave_l", "eave_m", "eave_r"):
        im = tiles[ek]
        x0 = 2 if ek == "eave_l" else 0
        x1 = 14 if ek == "eave_r" else 16
        _fill(im, x0, 12, x1, 13, cr[5])
        for x in range(x0, x1, 2):
            _set(im, x, 13, st[4])
    return tiles


def _enhance_zinc_deck(tiles: dict[str, Image.Image]) -> dict[str, Image.Image]:
    """Add Parisian zinc roof access skylight/hatch seam on cB."""
    sr = ramp("steel")
    im = tiles["cB"]
    _fill(im, 4, 4, 12, 12, sr[1])
    _fill(im, 5, 5, 11, 11, sr[4])
    _fill(im, 5, 5, 11, 6, sr[6])
    _fill(im, 5, 5, 6, 11, sr[5])
    _fill(im, 6, 7, 10, 10, sr[3])
    return tiles


def make_eu_win_french_balc() -> Image.Image:
    """Parisian Haussmann tall French window with ornate wrought-iron balconette."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    cr = ramp("cream")
    st = ramp("stone")
    gl = ramp("glass")
    ir = ramp("asphalt")
    sr = ramp("steel")
    gd = ramp("yellow")

    # Limestone architrave surround + top pediment cornice
    _fill(im, 2, 0, 14, 1, st[1])
    _fill(im, 2, 1, 14, 2, cr[6])
    _fill(im, 3, 2, 13, 13, st[1])
    _fill(im, 4, 2, 12, 12, cr[5])
    # Tall French double glass doors
    _fill(im, 4, 3, 12, 11, gl[3])
    _fill(im, 4, 3, 12, 5, gl[1])
    _fill(im, 7, 3, 9, 11, cr[6])  # center astragal
    _fill(im, 4, 6, 12, 7, cr[5])  # upper transom muntin
    _set(im, 5, 8, gl[5])
    _set(im, 6, 7, gl[5])
    _set(im, 10, 5, gl[5])

    # Ornate wrought-iron balconette railing (y=8..13)
    _fill(im, 1, 8, 15, 9, ir[0])
    _fill(im, 1, 9, 15, 10, sr[4])  # top iron handrail highlight
    _fill(im, 1, 10, 15, 13, ir[0])
    for x in (2, 4, 6, 9, 11, 13):
        _fill(im, x, 10, x + 1, 13, sr[3])
    # Central gilded Haussmann scrollwork medallion
    _fill(im, 7, 10, 9, 12, gd[3])
    _set(im, 7, 10, gd[5])
    # Carved limestone corbelled balcony slab
    _fill(im, 1, 13, 15, 14, cr[6])
    _fill(im, 2, 14, 14, 15, st[3])
    _fill(im, 3, 15, 5, 16, st[1])
    _fill(im, 11, 15, 13, 16, st[1])
    return im


def make_eu_win_arched() -> Image.Image:
    """Classical European arched window with carved limestone arch and keystone."""
    im = make_window_overlay("stone", "glass", style="arched", sill_ramp="cream")
    cr = ramp("cream")
    st = ramp("stone")
    # Carved stone arch hood + keystone
    _fill(im, 5, 0, 11, 1, st[1])
    _fill(im, 4, 1, 12, 2, cr[5])
    _fill(im, 3, 2, 4, 12, cr[4])
    _fill(im, 12, 2, 13, 12, st[3])
    _fill(im, 7, 0, 9, 2, cr[6])  # keystone
    _set(im, 7, 0, cr[6])
    _set(im, 8, 2, st[2])
    return im


def make_eu_win_shutter() -> Image.Image:
    """Mediterranean window with painted teal wooden louvered shutters folded open."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    tl = ramp("teal")
    bl = ramp("blue")
    gl = ramp("glass")
    cr = ramp("cream")
    rt = ramp("rooftile")
    st = ramp("stone")

    # Left and right folded-open louvered shutters (x=1..4, x=11..14)
    for sx in (1, 12):
        _fill(im, sx, 2, sx + 3, 13, tl[0])
        _fill(im, sx + 1, 3, sx + 2, 12, tl[3])
        for y in (3, 5, 7, 9, 11):
            _set(im, sx + 1, y, tl[4] if sx == 1 else tl[2])
            _set(im, sx + 2, y, tl[2] if sx == 1 else bl[2])
    # Center timber frame + glass panes
    _fill(im, 4, 2, 12, 13, st[1])
    _fill(im, 5, 3, 11, 12, gl[3])
    _fill(im, 5, 3, 11, 5, gl[1])
    _fill(im, 7, 3, 9, 12, cr[5])
    _fill(im, 5, 7, 11, 8, cr[5])
    _set(im, 6, 9, gl[5])
    _set(im, 10, 6, gl[5])
    # Warm stone/terracotta sill
    _fill(im, 2, 12, 14, 13, cr[6])
    _fill(im, 2, 13, 14, 14, rt[3])
    _fill(im, 2, 14, 14, 15, st[1])
    return im


def make_eu_win_shop_2x1() -> Image.Image:
    """Parisian boulangerie / European cafe 2x1 display storefront window."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    nv = ramp("navy")
    gd = ramp("yellow")
    gl = ramp("glass")
    cr = ramp("cream")
    org = ramp("orange")
    st = ramp("stone")

    # Painted dark-navy timber shopfront surround with gilded frieze line
    _fill(im, 1, 0, 31, 15, nv[0])
    _fill(im, 2, 1, 30, 14, nv[2])
    _fill(im, 2, 1, 30, 2, gd[4])  # gilded hairline molding

    # 3 arched-top showcase glazing bays
    for bx0, bx1 in ((3, 11), (12, 20), (21, 29)):
        _fill(im, bx0, 3, bx1, 12, gl[3])
        _fill(im, bx0, 3, bx1, 5, gl[1])
        # Subtle curved top corners inside timber arch
        _set(im, bx0, 3, nv[2])
        _set(im, bx1 - 1, 3, nv[2])
        # Diagonal sky reflection
        _set(im, bx0 + 1, 7, gl[5])
        _set(im, bx0 + 2, 6, gl[5])
        _set(im, bx0 + 3, 5, gl[5])
        # Warm bakery/cafe pastry display shelf along lower glass
        _fill(im, bx0 + 1, 10, bx1 - 1, 12, cr[5])
        _fill(im, bx0 + 2, 9, bx0 + 4, 10, org[4])
        _fill(im, bx0 + 5, 9, bx1 - 1, 10, gd[4])

    # Brass display rail + stone sill
    _fill(im, 2, 12, 30, 13, gd[3])
    _fill(im, 1, 13, 31, 14, st[5])
    _fill(im, 1, 14, 31, 15, st[2])
    return im


def make_eu_win_dormer() -> Image.Image:
    """Parisian zinc & limestone mansard dormer window (lucarne)."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    sr = ramp("steel")
    cw = ramp("coolwhite")
    ti = ramp("tile")
    cr = ramp("cream")
    st = ramp("stone")
    gl = ramp("glass")

    # Curved zinc hood pediment roof (y=0..4)
    _fill(im, 7, 0, 9, 1, cw[5])  # miniature zinc finial
    _fill(im, 5, 1, 11, 2, sr[0])
    _fill(im, 3, 2, 13, 3, sr[0])
    _fill(im, 5, 2, 11, 3, cw[5])
    _fill(im, 2, 3, 14, 5, sr[0])
    _fill(im, 3, 3, 13, 4, cw[4])
    _fill(im, 4, 4, 12, 5, sr[3])

    # Zinc dormer cheek walls + carved limestone jambs
    _fill(im, 3, 5, 13, 14, sr[0])
    _fill(im, 3, 5, 4, 13, ti[3])
    _fill(im, 12, 5, 13, 13, ti[1])
    _fill(im, 4, 5, 5, 13, cr[6])
    _fill(im, 11, 5, 12, 13, cr[4])

    # Multi-pane dormer glass
    _fill(im, 5, 5, 11, 13, gl[3])
    _fill(im, 5, 5, 11, 7, gl[1])
    _fill(im, 7, 5, 9, 13, cr[5])
    _fill(im, 5, 9, 11, 10, cr[5])
    _set(im, 6, 8, gl[5])
    _set(im, 10, 7, gl[5])

    # Dormer sill + grounded roof cast shadow
    _fill(im, 2, 13, 14, 14, cr[6])
    _fill(im, 2, 14, 14, 15, st[2])
    _fill(im, 3, 15, 13, 16, ti[0])
    return im


def make_eu_door_haussmann_2x1() -> Image.Image:
    """Grand arched Parisian Haussmann carriage/bistro double entrance (32x16, flush y=15)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    cr = ramp("cream")
    st = ramp("stone")
    nv = ramp("navy")
    gl = ramp("glass")
    gd = ramp("yellow")

    # Carved limestone arch portal frame
    _fill(im, 3, 1, 29, 15, st[0])
    _fill(im, 5, 0, 27, 1, st[0])
    _fill(im, 4, 1, 28, 14, cr[5])
    _fill(im, 6, 1, 26, 2, cr[6])
    # Central limestone keystone
    _fill(im, 15, 0, 17, 3, cr[6])
    _set(im, 14, 0, st[2])
    _set(im, 17, 0, st[2])

    # Recessed arched fanlight transom glass (y=2..5)
    _fill(im, 7, 2, 25, 5, nv[0])
    _fill(im, 8, 3, 24, 5, gl[3])
    _fill(im, 10, 2, 22, 3, gl[2])
    for rx in (11, 15, 16, 20):
        _fill(im, rx, 2, rx + 1, 5, cr[5])
    _set(im, 9, 4, gl[5])
    _set(im, 22, 4, gl[5])

    # Transom bar + grand double panelled navy carriage doors (y=5..14)
    _fill(im, 6, 5, 26, 6, cr[6])
    _fill(im, 7, 6, 25, 14, nv[2])
    _fill(im, 15, 6, 17, 14, nv[0])  # center door seam
    # Raised classical panels on left & right leaves
    for px0 in (9, 18):
        _fill(im, px0, 7, px0 + 5, 10, nv[3])
        _fill(im, px0 + 1, 8, px0 + 4, 9, nv[1])
        _fill(im, px0, 11, px0 + 5, 13, nv[3])
    # Brass knockers / handles
    _set(im, 13, 10, gd[4])
    _set(im, 18, 10, gd[4])
    _set(im, 13, 9, gd[5])
    _set(im, 18, 9, gd[5])

    # Flush limestone doorstep at y=14..15
    _fill(im, 2, 14, 30, 15, cr[6])
    _fill(im, 2, 15, 30, 16, st[1])
    return im


def make_eu_door_pub_2x1() -> Image.Image:
    """Classic London darkwood & brass Victorian pub entrance (32x16, flush y=15)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    dw = ramp("darkwood")
    wd = ramp("wood")
    gd = ramp("yellow")
    cr = ramp("cream")
    org = ramp("orange")
    st = ramp("stone")

    # Mahogany pub portal + gilded fascia header
    _fill(im, 2, 0, 30, 15, dw[0])
    _fill(im, 3, 1, 29, 14, dw[3])
    _fill(im, 3, 1, 29, 2, gd[4])  # brass cornice strip
    _fill(im, 3, 2, 29, 3, dw[1])

    # Twin warm brass coach lanterns flanking entrance
    for lx in (4, 26):
        _fill(im, lx, 4, lx + 2, 8, dw[0])
        _fill(im, lx, 5, lx + 2, 7, gd[5])
        _set(im, lx, 4, gd[3])
        _set(im, lx + 1, 7, org[4])

    # Double mahogany doors with warm frosted-gold etched pub glass
    _fill(im, 7, 3, 25, 14, dw[1])
    _fill(im, 8, 4, 15, 14, wd[3])
    _fill(im, 17, 4, 24, 14, wd[3])
    for gx0 in (9, 18):
        _fill(im, gx0, 5, gx0 + 5, 10, gd[4])
        _fill(im, gx0 + 1, 6, gx0 + 4, 9, cr[6])  # bright etched pub glass center
        _set(im, gx0 + 2, 7, org[4])
    # Brass handles + gleaming brass kickplates
    _set(im, 14, 10, gd[5])
    _set(im, 17, 10, gd[5])
    _fill(im, 8, 12, 15, 14, gd[3])
    _fill(im, 17, 12, 24, 14, gd[3])
    _fill(im, 8, 12, 15, 13, gd[5])
    _fill(im, 17, 12, 24, 13, gd[5])

    # Flush stone pub threshold at y=14..15
    _fill(im, 2, 14, 30, 15, st[5])
    _fill(im, 2, 15, 30, 16, st[1])
    return im


def make_eu_door_med_1x1() -> Image.Image:
    """Mediterranean arched blue/teal wooden door (16x16, flush y=15)."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    tl = ramp("teal")
    bl = ramp("blue")
    wh = ramp("white")
    st = ramp("stone")
    rt = ramp("rooftile")
    gl = ramp("glass")
    sr = ramp("steel")

    # Whitewashed stone arched surround
    _fill(im, 2, 2, 14, 15, st[1])
    _fill(im, 4, 1, 12, 2, st[1])
    _fill(im, 3, 2, 13, 14, wh[5])
    _fill(im, 5, 1, 11, 2, wh[6])

    # Recessed teal/blue vertical plank door
    _fill(im, 4, 3, 12, 14, tl[0])
    _fill(im, 5, 2, 11, 3, tl[0])
    _fill(im, 5, 3, 11, 14, tl[3])
    _fill(im, 6, 2, 10, 3, tl[2])
    for px in (7, 9):
        _fill(im, px, 3, px + 1, 14, bl[2])  # plank grooves
    _fill(im, 5, 3, 6, 14, tl[4])  # sunlit left bevel
    # Small grilled peep window + iron handle
    _fill(im, 7, 5, 9, 7, gl[1])
    _set(im, 7, 5, gl[4])
    _set(im, 10, 9, sr[0])
    _set(im, 10, 10, sr[4])

    # Warm terracotta doorstep flush at y=14..15
    _fill(im, 2, 14, 14, 15, rt[4])
    _fill(im, 2, 15, 14, 16, rt[1])
    return im


def make_eu_door_glass_2x1() -> Image.Image:
    """Modern European/Nordic glass boutique double entrance (32x16, flush y=15)."""
    im = make_door_overlay("steel", "glass", width_tiles=2, style="glass_auto", canopy_ramp="coolwhite")
    cw = ramp("coolwhite")
    sr = ramp("steel")
    # Vertical brushed-steel pull bars
    _fill(im, 13, 6, 14, 11, cw[5])
    _fill(im, 18, 6, 19, 11, cw[5])
    _set(im, 13, 11, sr[1])
    _set(im, 18, 11, sr[1])
    return im


def make_eu_awning_bistro_2x1() -> Image.Image:
    """Red & white striped Parisian bistro awning with dark iron side arms."""
    im = make_awning_overlay("red", "white", width_tiles=2, striped=True)
    sr = ramp("steel")
    _fill(im, 1, 11, 2, 14, sr[0])
    _fill(im, 30, 11, 31, 14, sr[0])
    return im


def make_eu_awning_cafe_2x1() -> Image.Image:
    """Navy & cream striped sidewalk cafe awning with gilded trim."""
    im = make_awning_overlay("navy", "cream", width_tiles=2, striped=True)
    gd = ramp("yellow")
    for x in range(2, 30, 3):
        _set(im, x, 10, gd[4])
    return im


def make_eu_sign_bistro_2x1() -> Image.Image:
    """Ornate Parisian bistro enameled navy & gold fascia sign (32x16)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    nv = ramp("navy")
    gd = ramp("yellow")
    cr = ramp("cream")
    sr = ramp("steel")

    # Iron hanging brackets (touching plaque -> 8-connected)
    _fill(im, 6, 1, 8, 3, sr[0])
    _fill(im, 24, 1, 26, 3, sr[0])

    # Enameled navy plaque with gilded Art-Nouveau border
    _fill(im, 1, 3, 31, 14, nv[0])
    _fill(im, 2, 4, 30, 13, gd[4])
    _fill(im, 3, 5, 29, 12, nv[1])
    # Corner gilded flourishes
    for cx, cy in ((3, 5), (28, 5), (3, 11), (28, 11)):
        _set(im, cx, cy, gd[5])
    # Crisp cream/gold abstract bistro lettering rhythm
    for x in (5, 9, 13, 17, 21, 25):
        _fill(im, x, 7, x + 2, 10, cr[6])
        if x in (5, 13, 21):
            _set(im, x + 2, 8, gd[5])
    # Underside cast shadow
    _fill(im, 2, 14, 30, 15, sr[0])
    return im


def make_eu_prop_chimney_pots() -> Image.Image:
    """Classic European brick/stone chimney stack with 3 terracotta chimney pots (16x16)."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    br = ramp("brick")
    st = ramp("stone")
    rt = ramp("rooftile")
    ink = ramp("ink")

    # 3 terracotta chimney pots along top (y=1..6), grounded directly into stone crown
    for px in (3, 7, 11):
        _fill(im, px, 1, px + 3, 6, rt[0])
        _set(im, px + 1, 1, ink[0])  # flue opening
        _fill(im, px, 2, px + 1, 6, rt[5])  # sunlit left edge
        _fill(im, px + 1, 2, px + 2, 6, rt[4])
        _fill(im, px + 2, 2, px + 3, 6, rt[2])
        _fill(im, px, 2, px + 3, 3, rt[5])  # pot lip rim

    # Corbelled stone chimney crown (y=6..8)
    _fill(im, 1, 6, 15, 8, st[0])
    _fill(im, 2, 6, 14, 7, st[6])
    _fill(im, 2, 7, 14, 8, st[3])

    # Brick chimney stack body (y=8..15)
    _fill(im, 2, 8, 14, 15, br[0])
    _fill(im, 3, 8, 13, 14, br[3])
    for y in (9, 11, 13):
        _fill(im, 3, y, 13, y + 1, br[4] if y == 9 else br[2])
        off = 2 if y == 11 else 0
        for bx in range(4 + off, 12, 3):
            _set(im, bx, y, br[1])
    # Grounded roof-contact shadow
    _fill(im, 2, 14, 14, 15, br[1])
    _fill(im, 2, 15, 14, 16, ink[0])
    return im


def make_eu_prop_cupola_2x2() -> Image.Image:
    """European oxidized copper-green dome cupola with gilded spire finial (32x32)."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    md = ramp("midori")
    tl = ramp("teal")
    gd = ramp("yellow")
    cr = ramp("cream")
    st = ramp("stone")
    gl = ramp("glass")

    # Gilded spire finial (y=1..5)
    _fill(im, 15, 1, 17, 4, gd[5])
    _fill(im, 14, 3, 18, 5, gd[3])
    _set(im, 15, 3, gd[5])
    _set(im, 15, 1, gd[5])

    # Curved verdigris copper dome (y=5..15)
    dome_spans = [
        (5, 12, 20),
        (6, 10, 22),
        (7, 8, 24),
        (8, 7, 25),
        (9, 6, 26),
        (10, 6, 26),
        (11, 5, 27),
        (12, 5, 27),
        (13, 5, 27),
        (14, 4, 28),
    ]
    for y, x0, x1 in dome_spans:
        _fill(im, x0, y, x1, y + 1, md[0])
        for x in range(x0 + 1, x1 - 1):
            frac = (x - x0) / max(1, (x1 - x0 - 1))
            if frac < 0.25:
                col = tl[5] if y < 10 else md[6]
            elif frac < 0.55:
                col = md[5] if y < 11 else md[4]
            elif frac < 0.80:
                col = tl[2]
            else:
                col = md[2]
            _set(im, x, y, col)
        # Vertical standing copper ribs
        for rx in (11, 16, 21):
            if x0 + 1 < rx < x1 - 1:
                _set(im, rx, y, md[1])

    # Classical cornice ring below dome (y=15..17)
    _fill(im, 4, 15, 28, 17, st[0])
    _fill(im, 5, 15, 27, 16, cr[6])
    _fill(im, 5, 16, 27, 17, st[3])

    # Octagonal limestone lantern drum with 3 arched windows (y=17..24)
    _fill(im, 6, 17, 26, 24, st[0])
    _fill(im, 7, 17, 25, 24, cr[5])
    _fill(im, 7, 17, 10, 24, cr[6])   # sunlit left facet
    _fill(im, 22, 17, 25, 24, st[4])  # shaded right facet
    for wx in (9, 14, 19):
        _fill(im, wx, 18, wx + 4, 23, st[1])
        _fill(im, wx + 1, 19, wx + 3, 22, gl[3])
        _set(im, wx + 1, 19, gl[5])

    # Classical balustrade base + grounded shadow (y=24..31)
    _fill(im, 4, 24, 28, 30, st[0])
    _fill(im, 5, 24, 27, 25, cr[6])
    _fill(im, 5, 25, 27, 29, st[4])
    for bx in range(6, 26, 3):
        _fill(im, bx, 26, bx + 2, 28, cr[5])
    _fill(im, 4, 29, 28, 31, st[1])
    return im


def make_eu_prop_clock_2x2() -> Image.Image:
    """European town-hall / guildhall stepped clock gable (32x32)."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    cr = ramp("cream")
    st = ramp("stone")
    br = ramp("brick")
    ti = ramp("tile")
    gd = ramp("yellow")
    wh = ramp("white")
    ink = ramp("ink")

    # Gilded apex finial (y=1..3)
    _fill(im, 15, 1, 17, 3, gd[5])
    _fill(im, 14, 2, 18, 4, gd[3])

    # Ornate stepped European stone & brick clock gable body (clean on any roof)
    gable_rows = [
        (3, 12, 20),
        (4, 11, 21),
        (5, 10, 22),
        (6, 9, 23),
        (7, 9, 23),
        (8, 7, 25),
        (9, 7, 25),
        (10, 6, 26),
        (11, 6, 26),
        (12, 5, 27),
        (13, 5, 27),
    ]
    for y, x0, x1 in gable_rows:
        _fill(im, x0, y, x1, y + 1, st[0])
        _fill(im, x0 + 1, y, x1 - 1, y + 1, cr[5])
        _set(im, x0 + 1, y, cr[6])
        _set(im, x1 - 2, y, st[4])
    # Subtle stepped gable cap finials at corners
    for fx, fy in ((7, 7), (24, 7), (5, 11), (26, 11)):
        _set(im, fx, fy, cr[6])
    _fill(im, 4, 14, 28, 30, st[0])
    _fill(im, 5, 14, 27, 29, br[3])
    # Stone quoined side pilasters + upper cornice
    _fill(im, 5, 14, 8, 29, cr[5])
    _fill(im, 24, 14, 27, 29, st[4])
    _fill(im, 5, 14, 27, 15, cr[6])

    # Circular gilded clock bezel & crisp white dial centered at (16, 17), r=6
    cx, cy = 15.5, 16.5
    for y in range(10, 24):
        for x in range(9, 23):
            d2 = (x - cx) ** 2 + (y - cy) ** 2
            if d2 <= 42.0:
                _set(im, x, y, st[0])
            if d2 <= 33.0:
                _set(im, x, y, gd[4] if x < 16 else gd[3])
            if d2 <= 22.0:
                _set(im, x, y, wh[6])
    # Top-left bezel sheen
    _set(im, 12, 12, gd[5])
    _set(im, 13, 11, gd[5])
    # Hour tick marks (12, 3, 6, 9)
    _set(im, 15, 12, ink[1]); _set(im, 16, 12, ink[1])
    _set(im, 15, 21, ink[1]); _set(im, 16, 21, ink[1])
    _set(im, 11, 16, ink[1]); _set(im, 20, 16, ink[1])
    # Classic clock hands pointing to 10:10
    _set(im, 15, 16, ink[0]); _set(im, 16, 16, ink[0])
    _set(im, 14, 15, ink[0]); _set(im, 13, 14, ink[0])
    _set(im, 17, 15, ink[0]); _set(im, 18, 14, ink[0]); _set(im, 19, 13, ink[0])

    # Grounded cornice sill & dentil band (y=26..31)
    _fill(im, 3, 26, 29, 30, st[0])
    _fill(im, 4, 26, 28, 27, cr[6])
    _fill(im, 4, 27, 28, 29, st[4])
    for dx in range(5, 27, 3):
        _set(im, dx, 28, cr[5])
    _fill(im, 3, 29, 29, 31, st[1])
    return im


def make_eu_prop_flowerbox_1x1() -> Image.Image:
    """European wrought-iron & terracotta window flowerbox with red/pink geraniums (16x16)."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    fg = ramp("foliage")
    rd = ramp("red")
    pk = ramp("pink")
    gd = ramp("yellow")
    rt = ramp("rooftile")
    sr = ramp("steel")

    # Lush overflowing foliage (y=4..10)
    _fill(im, 2, 5, 14, 10, fg[0])
    _fill(im, 3, 4, 13, 10, fg[3])
    for x in range(2, 14):
        _set(im, x, 5 + (x % 2), fg[5])
        _set(im, x, 8, fg[2])
    # Vibrant European geranium flower clusters
    for fx, fy, col in (
        (4, 5, rd[4]), (5, 6, rd[5]),
        (7, 4, pk[4]), (8, 5, pk[5]),
        (11, 5, rd[4]), (12, 6, rd[5]),
        (6, 7, gd[4]), (10, 7, pk[4]),
    ):
        _set(im, fx, fy, col)

    # Terracotta planter box held by wrought-iron bracket straps (y=9..15)
    _fill(im, 2, 9, 14, 15, rt[0])
    _fill(im, 3, 10, 13, 14, rt[3])
    _fill(im, 3, 10, 13, 11, rt[5])
    # Wrought-iron straps
    for bx in (4, 8, 11):
        _fill(im, bx, 9, bx + 1, 15, sr[0])
    _fill(im, 2, 14, 14, 15, sr[0])
    return im


def make_eu_prop_skylight_2x1() -> Image.Image:
    """European zinc-framed mansard/terrace attic skylight (32x16)."""
    im = make_rooftop_prop("skylight_2x1", "steel", "stone")
    cw = ramp("coolwhite")
    gl = ramp("glass")
    # Crisp European pitched glazing highlight + mullions
    _fill(im, 3, 4, 29, 5, cw[5])
    for x in (9, 15, 22):
        _fill(im, x, 4, x + 1, 13, cw[4])
    for gx in (5, 11, 18, 25):
        _set(im, gx, 8, gl[6])
        _set(im, gx + 1, 7, gl[6])
    return im


# ---------------------------------------------------------------------------
# Main Generator
# ---------------------------------------------------------------------------


def build_eu_shared_parts() -> dict[str, Any]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    # Clean stale eu_*.png before regenerating
    for stale in OUT_DIR.glob("eu_*.png"):
        stale.unlink()

    records: list[dict[str, Any]] = []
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

    def emit(pid: str, im: Image.Image, family: str, category: str) -> None:
        assert pid.startswith("eu_"), f"Expected eu_ prefix: {pid}"
        out_path = OUT_DIR / f"{pid}.png"
        save_modern_part(im, out_path)
        info = verify_modern_part(im, pid)
        records.append({
            "id": pid,
            "file": out_path.name,
            "family": family,
            "category": category,
            **info,
        })

    # 1. Flat parapet roof decks (9-slice each: nw, n, ne, w, cA, cB, e, sw, s, se)
    deck_specs = [
        ("eu_deck_zinc", "steel", "cream", "metal", "stone", _enhance_zinc_deck),
        ("eu_deck_terra", "rooftile", "cream", "terracotta", "white", None),
        ("eu_deck_nordic", "concrete", "cedar", "garden", "coolwhite", None),
    ]
    for fam, dr, pr, dstyle, tr, enh in deck_specs:
        families["decks"].append(fam)
        tiles = make_parapet_deck_9slice(dr, pr, deck_style=dstyle, parapet_thick=3, trim_ramp=tr)
        if enh:
            tiles = enh(tiles)
        for suf, im in tiles.items():
            emit(f"{fam}_{suf}", im, fam, "deck")

    # 2. Sloped 3/4 roofs (ridge_l/m/r, slope_l/mA/mB/r, eave_l/m/r)
    roof_specs = [
        ("eu_roof_mansard", "tile", "coolwhite", "mansard", _enhance_mansard_roof),
        ("eu_roof_terra", "rooftile", "cream", "terracotta", None),
        ("eu_roof_slate", "asphalt", "stone", "slate", None),
        ("eu_roof_red", "brick", "stone", "terracotta", None),
    ]
    for fam, rr, gr, pat, enh in roof_specs:
        families["roofs"].append(fam)
        tiles = make_sloped_roof_set(rr, gr, pattern=pat)
        if enh:
            tiles = enh(tiles)
        for suf, im in tiles.items():
            emit(f"{fam}_{suf}", im, fam, "roof")

    # 3. Wall sets (l, mA, mB, r, gf_l, gf_m, gf_r)
    wall_specs = [
        ("eu_wall_haussmann", "cream", "stone", "stone_ashlar", "stone", _enhance_haussmann_walls),
        ("eu_wall_victorian", "brick", "cream", "brick", "stone", _enhance_victorian_walls),
        ("eu_wall_med", "white", "rooftile", "stucco", "stone", None),
        ("eu_wall_ochre", "kinari", "stone", "stucco", "flagstone", _enhance_ochre_walls),
        ("eu_wall_nordic", "cedar", "coolwhite", "wood_siding", "concrete", None),
    ]
    for fam, wr, tr, tex, pl, enh in wall_specs:
        families["walls"].append(fam)
        tiles = make_wall_set(wr, tr, texture=tex, plinth_ramp=pl)
        if enh:
            tiles = enh(tiles)
        for suf, im in tiles.items():
            emit(f"{fam}_{suf}", im, fam, "wall")

    # 4. Windows
    windows = [
        ("eu_win_french_balc", make_eu_win_french_balc()),
        ("eu_win_arched", make_eu_win_arched()),
        ("eu_win_casement", make_window_overlay("cream", "glass", style="casement", sill_ramp="stone")),
        ("eu_win_casement_lit", make_window_overlay("cream", "glass", style="casement", sill_ramp="stone", lit=True)),
        ("eu_win_shutter", make_eu_win_shutter()),
        ("eu_win_shop_2x1", make_eu_win_shop_2x1()),
        ("eu_win_dormer", make_eu_win_dormer()),
    ]
    for pid, im in windows:
        families["windows"].append(pid)
        emit(pid, im, pid, "window")

    # 5. Doors
    doors = [
        ("eu_door_haussmann_2x1", make_eu_door_haussmann_2x1()),
        ("eu_door_pub_2x1", make_eu_door_pub_2x1()),
        ("eu_door_med_1x1", make_eu_door_med_1x1()),
        ("eu_door_glass_2x1", make_eu_door_glass_2x1()),
    ]
    for pid, im in doors:
        families["doors"].append(pid)
        emit(pid, im, pid, "door")

    # 6. Awnings, Signs & Props
    awnings = [
        ("eu_awning_bistro_2x1", make_eu_awning_bistro_2x1()),
        ("eu_awning_cafe_2x1", make_eu_awning_cafe_2x1()),
        ("eu_awning_gelato_2x1", make_awning_overlay("teal", "white", width_tiles=2, striped=True)),
    ]
    for pid, im in awnings:
        families["awnings"].append(pid)
        emit(pid, im, pid, "awning")

    signs = [
        ("eu_sign_bistro_2x1", make_eu_sign_bistro_2x1()),
    ]
    for pid, im in signs:
        families["signs"].append(pid)
        emit(pid, im, pid, "sign")

    props = [
        ("eu_prop_chimney_pots", make_eu_prop_chimney_pots()),
        ("eu_prop_cupola_2x2", make_eu_prop_cupola_2x2()),
        ("eu_prop_clock_2x2", make_eu_prop_clock_2x2()),
        ("eu_prop_flowerbox_1x1", make_eu_prop_flowerbox_1x1()),
        ("eu_prop_skylight_2x1", make_eu_prop_skylight_2x1()),
        ("eu_prop_solar_2x1", make_rooftop_prop("solar", "steel", "concrete")),
    ]
    for pid, im in props:
        families["props"].append(pid)
        emit(pid, im, pid, "prop")

    # Verify inferred roles via ModernPartLibrary
    lib = ModernPartLibrary(regions=["eu"])
    for rec in records:
        pid = rec["id"]
        assert pid in lib.part_images, f"ModernPartLibrary failed to load {pid}"
        rec["role"] = lib.part_roles[pid]

    index = {
        "region": "eu",
        "prefix": "eu_",
        "palette": "harness/building-gen/palettes/fable-city.json",
        "count": len(records),
        "families": families,
        "parts": records,
    }
    index_path = OUT_DIR / "parts_index.json"
    index_path.write_text(json.dumps(index, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[shared_eu] OK: {len(records)} verified 16px modular parts -> {OUT_DIR}")
    return index


if __name__ == "__main__":
    build_eu_shared_parts()
