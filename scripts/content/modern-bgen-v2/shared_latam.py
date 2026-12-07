#!/usr/bin/env python3
"""Build the shared regional 16px modular part library for Latin America (`latam`).

Generates 125 verified 16px modular PNG parts (all prefixed `la_*`) into
`tiledata/modern-city/global2000/shared_parts/latam/` plus `parts_index.json`.

Run:
    PYTHONPATH=harness/building-gen python3 scripts/content/modern-bgen-v2/shared_latam.py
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
    REPO,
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

OUT_DIR = SHARED_PARTS_ROOT / "latam"


# ---------------------------------------------------------------------------
# Bespoke Latin American Architectural Enhancements & Pixel Art
# ---------------------------------------------------------------------------

def _enhance_conc_deck(tiles: dict[str, Image.Image]) -> dict[str, Image.Image]:
    """Concrete/brick favela & CDMX concrete roof slab (`azotea`) with brick parapet joints."""
    # Brick masonry joints on south parapet front lip
    for key in ("s", "sw", "se"):
        im = tiles[key]
        x0 = 3 if key == "sw" else 0
        x1 = 13 if key == "se" else 16
        for x in range(x0, x1):
            if x % 4 == 0:
                _set(im, x, 13, rc("brick", 1))
            elif x % 4 == 2:
                _set(im, x, 14, rc("brick", 1))
            if (x + 1) % 4 == 0:
                _set(im, x, 13, rc("brick", 4))
    # Subtle azotea mortar patch + roof drain grate on cB
    cb = tiles["cB"]
    _fill(cb, 2, 2, 6, 4, rc("concrete", 4))
    _fill(cb, 3, 2, 5, 3, rc("concrete", 5))
    _set(cb, 7, 7, rc("concrete", 1))
    _set(cb, 8, 8, rc("concrete", 1))
    return tiles


def _enhance_terra_deck(tiles: dict[str, Image.Image]) -> dict[str, Image.Image]:
    """Terracotta/cream colonial roof terrace (`terraza`) with cream cornice & clay accents."""
    for key in ("s", "sw", "se"):
        im = tiles[key]
        x0 = 3 if key == "sw" else 0
        x1 = 13 if key == "se" else 16
        for x in range(x0, x1):
            _set(im, x, 12, rc("cream", 6))
            if x % 4 == 1:
                _set(im, x, 13, rc("cream", 5))
            if x % 4 == 3:
                _set(im, x, 14, rc("cream", 2))
    # Subtle warm glazed clay medallion tile on cB
    cb = tiles["cB"]
    _fill(cb, 6, 6, 10, 10, rc("rooftile", 2))
    _fill(cb, 7, 7, 9, 9, rc("rooftile", 5))
    return tiles


def _enhance_modern_deck(tiles: dict[str, Image.Image]) -> dict[str, Image.Image]:
    """São Paulo / Brasília modernist coolwhite/steel roof deck with crisp steel flashing."""
    for key in ("n", "nw", "ne"):
        im = tiles[key]
        x0 = 2 if key == "nw" else 0
        x1 = 14 if key == "ne" else 16
        _fill(im, x0, 1, x1, 2, rc("coolwhite", 5))
    for key in ("s", "sw", "se"):
        im = tiles[key]
        x0 = 2 if key == "sw" else 0
        x1 = 14 if key == "se" else 16
        _fill(im, x0, 13, x1, 14, rc("coolwhite", 5))
        _fill(im, x0, 14, x1, 15, rc("steel", 3))
    return tiles


def _enhance_roof_terra(tiles: dict[str, Image.Image]) -> dict[str, Image.Image]:
    """Warm colonial barrel clay tiles (`teja`) with sunlit mottled clay variation on slope_mB."""
    im = tiles["slope_mB"]
    for y in range(16):
        course = y % 5
        if course in (1, 2):
            for x in (1, 9):
                _set(im, x, y, rc("orange", 4))
            _set(im, 5, y, rc("rooftile", 5))
            _set(im, 13, y, rc("rooftile", 2))
    return tiles


def _enhance_roof_tin(tiles: dict[str, Image.Image], rivet_col: tuple[int, int, int, int]) -> dict[str, Image.Image]:
    """Add galvanized lap-seam rivet dots to corrugated tin sheet roofs."""
    for key in ("slope_mA", "slope_mB"):
        im = tiles[key]
        for x in range(1, 16, 3):
            _set(im, x, 7, rivet_col)
    return tiles


def _enhance_wall_brick(tiles: dict[str, Image.Image]) -> dict[str, Image.Image]:
    """Exposed hollow-brick favela/terraced wall (`ladrillo visto`) with concrete tie-beam."""
    mb = tiles["mB"]
    # Concrete horizontal tie-beam / lintel seam near top + weathered brick variation
    _fill(mb, 0, 1, 16, 3, rc("concrete", 3))
    for x in range(0, 16, 3):
        _set(mb, x, 1, rc("concrete", 4))
    _fill(mb, 0, 3, 16, 4, rc("brick", 1))
    # Exposed mortar smear accent
    _fill(mb, 4, 8, 7, 10, rc("concrete", 4))
    _set(mb, 5, 9, rc("concrete", 3))
    return tiles


def _enhance_colonial_stucco_wall(
    tiles: dict[str, Image.Image],
    wall_ramp: str,
    trim_ramp: str,
) -> dict[str, Image.Image]:
    """Colonial stucco dado bead on ground floor + subtle corner pilaster highlights."""
    tr = ramp(trim_ramp)
    wr = ramp(wall_ramp)
    for key in ("gf_l", "gf_m", "gf_r"):
        im = tiles[key]
        x0 = 2 if key == "gf_l" else 0
        x1 = 14 if key == "gf_r" else 16
        _fill(im, x0, 10, x1, 11, tr[-1])
    # Subtle colonial pilaster edge highlight on l/r
    _fill(tiles["l"], 2, 2, 3, 15, tr[-1])
    _fill(tiles["r"], 13, 2, 14, 15, wr[max(1, len(wr) // 2 - 1)])
    return tiles


def _enhance_wall_modern(tiles: dict[str, Image.Image]) -> dict[str, Image.Image]:
    """Brazilian modernist brise-soleil concrete facade with crisp recessed sun-break bands."""
    for key in ("mA", "mB", "l", "r"):
        im = tiles[key]
        x0 = 2 if key == "l" else 0
        x1 = 14 if key == "r" else 16
        # Crisp modernist concrete slab overhang & vertical brise shadow rhythm
        _fill(im, x0, 0, x1, 2, rc("coolwhite", 5))
        _fill(im, x0, 2, x1, 3, rc("concrete", 2))
        if key == "mB":
            for vx in (3, 7, 11):
                _fill(im, vx, 3, vx + 1, 14, rc("concrete", 2))
                _fill(im, vx + 1, 3, vx + 2, 14, rc("coolwhite", 5))
    return tiles


# ---------------------------------------------------------------------------
# Bespoke Windows
# ---------------------------------------------------------------------------

def make_la_win_colonial_balc() -> Image.Image:
    """16x16 colonial wrought-iron Juliet balcony + open louvered wooden shutters + flower sprig."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    # Molded cream colonial lintel header
    _fill(im, 2, 0, 14, 1, rc("cream", 6))
    _fill(im, 2, 1, 14, 2, rc("cream", 3))
    # Open louvered wooden shutters flanking window (left x=1..3, right x=12..14)
    for sx0 in (1, 12):
        _fill(im, sx0, 2, sx0 + 3, 10, rc("wood", 1))
        for sy in range(3, 10, 2):
            _fill(im, sx0 + 1, sy, sx0 + 2, sy + 1, rc("cedar", 4))
            if sy + 1 < 10:
                _fill(im, sx0 + 1, sy + 1, sx0 + 2, sy + 2, rc("wood", 3))
    # Recessed tall French casement window (x=4..12, y=2..10)
    _fill(im, 4, 2, 12, 10, rc("wood", 0))
    _fill(im, 5, 3, 11, 9, rc("glass", 3))
    _fill(im, 5, 3, 11, 5, rc("glass", 1))
    _fill(im, 7, 3, 9, 9, rc("wood", 4))  # center mullion
    _set(im, 5, 7, rc("glass", 5))
    _set(im, 6, 6, rc("glass", 6))
    _set(im, 9, 7, rc("glass", 5))
    _set(im, 10, 6, rc("glass", 6))
    # Projecting wrought-iron balcony railing (x=1..15, y=9..13)
    _fill(im, 1, 9, 15, 10, rc("steel", 1))
    _fill(im, 2, 9, 14, 10, rc("steel", 3))
    _fill(im, 1, 10, 15, 13, rc("steel", 0))
    # Vertical balusters + airy openings
    for bx in range(2, 15, 2):
        _fill(im, bx, 10, bx + 1, 13, rc("steel", 3))
        if bx + 1 < 14:
            _set(im, bx + 1, 11, rc("glass", 2))
    # Tiny vibrant bougainvillea/geranium flower sprig perched on left-center balcony rail
    _fill(im, 4, 9, 8, 11, rc("foliage", 3))
    _set(im, 5, 9, rc("foliage", 5))
    _set(im, 6, 9, rc("pink", 4))
    _set(im, 7, 10, rc("red", 4))
    # Stone balcony deck slab + pair of corbel brackets
    _fill(im, 1, 13, 15, 14, rc("cream", 6))
    _fill(im, 1, 14, 15, 15, rc("stone", 3))
    _fill(im, 2, 15, 4, 16, rc("stone", 1))
    _fill(im, 12, 15, 14, 16, rc("stone", 1))
    return im


def make_la_win_arched() -> Image.Image:
    """16x16 Spanish colonial semicircular arched window with cream keystone surround."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    # Outer cream stone arch surround
    _fill(im, 4, 1, 12, 2, rc("cream", 6))
    _fill(im, 3, 2, 13, 4, rc("cream", 5))
    _fill(im, 2, 4, 14, 13, rc("cream", 4))
    _fill(im, 2, 4, 3, 13, rc("cream", 6))  # left sunlit edge
    _fill(im, 13, 4, 14, 13, rc("cream", 2))  # right shaded edge
    # Keystone cap at crown
    _fill(im, 7, 0, 9, 2, rc("cream", 6))
    _set(im, 8, 1, rc("cream", 3))
    # Dark wood arch recess
    _fill(im, 5, 2, 11, 3, rc("wood", 0))
    _fill(im, 4, 3, 12, 12, rc("wood", 0))
    # Glass opening
    _fill(im, 6, 3, 10, 4, rc("glass", 1))
    _fill(im, 5, 4, 11, 12, rc("glass", 3))
    _fill(im, 5, 4, 11, 6, rc("glass", 1))
    # Diagonal sky glints + wood cross mullion
    _set(im, 6, 9, rc("glass", 5))
    _set(im, 7, 8, rc("glass", 6))
    _set(im, 9, 7, rc("glass", 5))
    _fill(im, 7, 4, 9, 12, rc("wood", 3))
    _fill(im, 5, 7, 11, 8, rc("wood", 3))
    # Projecting stone sill
    _fill(im, 1, 12, 15, 13, rc("cream", 6))
    _fill(im, 1, 13, 15, 14, rc("stone", 3))
    _fill(im, 2, 14, 14, 15, rc("stone", 1))
    return im


def make_la_win_casement(lit: bool = False) -> Image.Image:
    """16x16 colonial/urban double casement window (day or warm evening lit)."""
    im = make_window_overlay("wood", "glass", style="casement", sill_ramp="cream", lit=lit)
    # Crisp cream colonial drip-lintel header
    _fill(im, 2, 1, 14, 2, rc("cream", 6))
    if lit:
        # Warm interior glow bounce onto mullions & sill
        _set(im, 5, 5, rc("yellow", 5))
        _set(im, 6, 6, rc("orange", 4))
        _set(im, 10, 9, rc("yellow", 5))
        _fill(im, 4, 12, 12, 13, rc("yellow", 4))
    return im


def make_la_win_brise() -> Image.Image:
    """16x16 Brazilian modernist brise-soleil concrete sun-breaker window bay."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    # Outer deep concrete box frame
    _fill(im, 1, 1, 15, 15, rc("concrete", 0))
    _fill(im, 1, 1, 15, 2, rc("coolwhite", 5))
    _fill(im, 1, 2, 2, 14, rc("coolwhite", 5))
    _fill(im, 14, 2, 15, 14, rc("concrete", 2))
    # Deep recessed shadow inside box
    _fill(im, 2, 2, 14, 13, rc("glass", 1))
    # Slatted horizontal sun-breaker fins with glass glints between them
    for y in (3, 6, 9):
        _fill(im, 2, y, 14, y + 1, rc("coolwhite", 5))
        _fill(im, 2, y + 1, 14, y + 2, rc("concrete", 3))
        if y + 2 < 12:
            _fill(im, 3, y + 2, 13, y + 3, rc("glass", 3))
            _set(im, 4, y + 2, rc("glass", 5))
            _set(im, 10, y + 2, rc("glass", 5))
    # Vertical structural brise divider fin
    _fill(im, 7, 2, 8, 13, rc("coolwhite", 4))
    _fill(im, 8, 2, 9, 13, rc("concrete", 1))
    # Projecting concrete sill
    _fill(im, 1, 13, 15, 14, rc("coolwhite", 5))
    _fill(im, 1, 14, 15, 15, rc("concrete", 2))
    return im


def make_la_win_shop_2x1() -> Image.Image:
    """32x16 Latin American tienda / panadería storefront display window."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    # Painted teal/wood trim outer frame
    _fill(im, 1, 1, 31, 15, rc("teal", 0))
    _fill(im, 2, 2, 30, 13, rc("teal", 3))
    _fill(im, 2, 2, 30, 3, rc("teal", 5))
    # Wide glass pane
    _fill(im, 3, 3, 29, 12, rc("glass", 3))
    _fill(im, 3, 3, 29, 5, rc("glass", 1))
    # Warm interior shop shelf goods (jars, loaves, fruit crates) along lower window
    _fill(im, 4, 9, 10, 12, rc("orange", 3))
    _set(im, 5, 9, rc("yellow", 5))
    _set(im, 8, 9, rc("red", 4))
    _fill(im, 13, 9, 19, 12, rc("cream", 4))
    _set(im, 14, 9, rc("orange", 4))
    _set(im, 17, 10, rc("yellow", 4))
    _fill(im, 22, 9, 28, 12, rc("red", 3))
    _set(im, 24, 9, rc("yellow", 5))
    _set(im, 26, 9, rc("green", 4))
    # Diagonal sky reflections
    for k in range(5):
        _set(im, 5 + k, 8 - k, rc("glass", 6))
        _set(im, 14 + k, 8 - k, rc("glass", 6))
        _set(im, 23 + k, 8 - k, rc("glass", 6))
    # Two slender vertical wood mullions
    _fill(im, 11, 2, 12, 13, rc("wood", 2))
    _fill(im, 20, 2, 21, 13, rc("wood", 2))
    # Cream/stone storefront sill apron
    _fill(im, 1, 12, 31, 14, rc("cream", 5))
    _fill(im, 1, 14, 31, 15, rc("stone", 2))
    return im


# ---------------------------------------------------------------------------
# Bespoke Doors
# ---------------------------------------------------------------------------

def make_la_door_colonial_2x1() -> Image.Image:
    """32x16 grand carved timber colonial portón with sculpted stone pediment & pilasters."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    # Sculpted colonial stone portal surround
    _fill(im, 1, 0, 31, 2, rc("cream", 6))
    _fill(im, 1, 2, 31, 3, rc("stone", 3))
    _fill(im, 2, 3, 30, 15, rc("stone", 1))
    # Left & right fluted stone pilasters
    for px0 in (2, 27):
        _fill(im, px0, 3, px0 + 3, 14, rc("cream", 5))
        _fill(im, px0, 3, px0 + 1, 14, rc("cream", 6))
        _fill(im, px0 + 2, 3, px0 + 3, 14, rc("stone", 3))
        _fill(im, px0, 12, px0 + 3, 14, rc("stone", 4))  # pilaster base
    # Keystone crest at top center
    _fill(im, 14, 0, 18, 3, rc("cream", 6))
    _fill(im, 15, 1, 17, 2, rc("cream", 4))
    # Recessed double carved timber colonial doors (x=5..27, y=3..14)
    _fill(im, 5, 3, 27, 14, rc("darkwood", 1))
    _fill(im, 6, 4, 26, 14, rc("wood", 3))
    # Arched stone spandrel corners
    _set(im, 5, 3, rc("cream", 5))
    _set(im, 6, 3, rc("stone", 3))
    _set(im, 26, 3, rc("cream", 5))
    _set(im, 25, 3, rc("stone", 3))
    # Center vertical meeting stile
    _fill(im, 15, 3, 17, 14, rc("darkwood", 0))
    _fill(im, 16, 4, 17, 14, rc("wood", 2))
    # 4 carved coffered timber panels (2 per leaf)
    for lx0 in (7, 18):
        # Upper carved panel
        _fill(im, lx0, 5, lx0 + 7, 9, rc("darkwood", 2))
        _fill(im, lx0 + 1, 6, lx0 + 6, 8, rc("cedar", 3))
        _fill(im, lx0 + 1, 6, lx0 + 5, 7, rc("cedar", 4))
        # Lower carved panel
        _fill(im, lx0, 10, lx0 + 7, 13, rc("darkwood", 2))
        _fill(im, lx0 + 1, 11, lx0 + 6, 12, rc("wood", 4))
    # Gleaming brass door studs & ring knockers
    _set(im, 13, 9, rc("yellow", 4))
    _set(im, 14, 9, rc("yellow", 5))
    _set(im, 18, 9, rc("yellow", 5))
    _set(im, 19, 9, rc("yellow", 4))
    for sx in (8, 12, 19, 23):
        _set(im, sx, 4, rc("yellow", 4))
    # Grounded stone threshold step flush on bottom row
    _fill(im, 1, 14, 31, 15, rc("cream", 5))
    _fill(im, 1, 15, 31, 16, rc("stone", 1))
    return im


def make_la_door_cantina_2x1() -> Image.Image:
    """32x16 colorful arched cantina/cafe entry with warm glow & louvered swinging doors."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    # Festive painted teal & red arch surround
    _fill(im, 1, 0, 31, 2, rc("red", 3))
    _fill(im, 1, 1, 31, 2, rc("red", 4))
    _fill(im, 2, 2, 30, 15, rc("teal", 1))
    _fill(im, 3, 2, 29, 14, rc("teal", 3))
    # Decorative talavera yellow corner tiles
    for tx in (3, 27):
        _fill(im, tx, 3, tx + 2, 5, rc("yellow", 4))
        _set(im, tx, 3, rc("yellow", 5))
    # Arched interior cantina warm amber glow (x=6..26, y=3..14)
    _fill(im, 7, 2, 25, 3, rc("teal", 0))
    _fill(im, 6, 3, 26, 14, rc("darkwood", 1))
    _fill(im, 7, 3, 25, 8, rc("orange", 4))
    _fill(im, 9, 4, 23, 7, rc("yellow", 5))
    # Hanging cantina pendant lamp at arch crown
    _set(im, 16, 2, rc("steel", 1))
    _fill(im, 15, 3, 17, 5, rc("red", 4))
    _set(im, 15, 4, rc("yellow", 5))
    # Classic louvered cedar/wood swinging half-doors (y=7..13)
    for dx0 in (7, 17):
        _fill(im, dx0, 7, dx0 + 8, 13, rc("wood", 1))
        _fill(im, dx0 + 1, 8, dx0 + 7, 12, rc("cedar", 3))
        for ly in (8, 10):
            _fill(im, dx0 + 1, ly, dx0 + 7, ly + 1, rc("cedar", 5))
            _fill(im, dx0 + 1, ly + 1, dx0 + 7, ly + 2, rc("wood", 3))
    # Gap between swinging leaves + dark peek under doors
    _fill(im, 15, 7, 17, 14, rc("darkwood", 1))
    _fill(im, 7, 13, 25, 14, rc("darkwood", 1))
    # Warm terracotta/stone threshold step
    _fill(im, 1, 14, 31, 15, rc("rooftile", 4))
    _fill(im, 1, 15, 31, 16, rc("rooftile", 1))
    return im


def make_la_door_shutter_2x1() -> Image.Image:
    """32x16 neighborhood tienda/bodega painted roll-up corrugated metal shutter."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    # Top roll-up shutter hood box
    _fill(im, 1, 0, 31, 4, rc("steel", 1))
    _fill(im, 2, 1, 30, 3, rc("steel", 4))
    _fill(im, 2, 1, 30, 2, rc("steel", 5))
    # Painted accent fascia stripe on hood
    _fill(im, 4, 2, 28, 3, rc("blue", 4))
    # Jamb side guides
    _fill(im, 2, 4, 4, 15, rc("steel", 1))
    _fill(im, 28, 4, 30, 15, rc("steel", 1))
    # Painted corrugated metal shutter slats (blue/steel neighborhood shop aesthetic)
    for y in range(4, 13):
        if y % 2 == 0:
            _fill(im, 4, y, 28, y + 1, rc("blue", 3))
            _set(im, 5, y, rc("blue", 4))
        else:
            _fill(im, 4, y, 28, y + 1, rc("blue", 2))
    # Center vertical shutter seam + lift handle & padlock plate
    _fill(im, 15, 4, 17, 13, rc("steel", 2))
    _fill(im, 13, 10, 19, 12, rc("steel", 5))
    _fill(im, 14, 11, 18, 12, rc("steel", 1))
    # Heavy bottom steel rail + concrete curb step
    _fill(im, 3, 13, 29, 14, rc("steel", 4))
    _fill(im, 1, 14, 31, 15, rc("concrete", 5))
    _fill(im, 1, 15, 31, 16, rc("concrete", 1))
    return im


def make_la_door_glass_2x1() -> Image.Image:
    """32x16 modern commercial/financial sliding glass lobby door."""
    im = make_door_overlay("steel", "glass", width_tiles=2, style="glass_auto", canopy_ramp="coolwhite")
    # Horizontal brushed-aluminum push bars
    _fill(im, 5, 9, 14, 10, rc("steel", 5))
    _fill(im, 18, 9, 27, 10, rc("steel", 5))
    return im


def make_la_door_house_1x1() -> Image.Image:
    """16x16 residential Latin American timber door with wrought-iron peek grille & cream jamb."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    # Cream drip-hood & stucco jamb
    _fill(im, 1, 0, 15, 2, rc("cream", 6))
    _fill(im, 2, 2, 14, 15, rc("cream", 4))
    _fill(im, 2, 2, 3, 14, rc("cream", 6))
    # Recessed wood door
    _fill(im, 3, 2, 13, 14, rc("wood", 0))
    _fill(im, 4, 3, 12, 14, rc("cedar", 3))
    # Upper wrought-iron peek window
    _fill(im, 5, 4, 11, 8, rc("steel", 0))
    _fill(im, 6, 5, 10, 7, rc("glass", 4))
    _set(im, 8, 5, rc("steel", 1))
    _set(im, 8, 6, rc("steel", 1))
    # Lower carved wood panel + brass knob
    _fill(im, 5, 9, 11, 13, rc("wood", 2))
    _fill(im, 6, 10, 10, 12, rc("cedar", 4))
    _set(im, 11, 9, rc("yellow", 5))
    # Grounded stone doorstep
    _fill(im, 1, 14, 15, 15, rc("stone", 5))
    _fill(im, 1, 15, 15, 16, rc("stone", 1))
    return im


# ---------------------------------------------------------------------------
# Bespoke Signs & Props
# ---------------------------------------------------------------------------

def make_la_sign_cantina_2x1() -> Image.Image:
    """32x16 festive Latin American cantina / taquería painted wood & iron signboard."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    # Wrought-iron outer frame + mounting corner scrolls
    _fill(im, 1, 2, 31, 14, rc("ink", 1))
    _set(im, 0, 4, rc("steel", 2))
    _set(im, 0, 11, rc("steel", 2))
    _set(im, 31, 4, rc("steel", 2))
    _set(im, 31, 11, rc("steel", 2))
    # Rich crimson signboard field
    _fill(im, 2, 3, 30, 13, rc("red", 2))
    _fill(im, 2, 3, 30, 4, rc("red", 4))
    # Golden inner pinstripe border
    _fill(im, 3, 4, 29, 5, rc("yellow", 4))
    _fill(im, 3, 11, 29, 12, rc("yellow", 4))
    _fill(im, 3, 4, 4, 12, rc("yellow", 4))
    _fill(im, 28, 4, 29, 12, rc("yellow", 4))
    # Teal festive corner diamond studs
    for cx, cy in ((3, 4), (28, 4), (3, 11), (28, 11)):
        _set(im, cx, cy, rc("teal", 4))
    # Crisp varied hand-painted pixel lettering rhythm (abstract, no real brand text)
    glyph_cols = [
        (6, [(0, 0), (0, 1), (0, 2), (0, 3), (1, 0), (2, 0), (1, 3), (2, 3)]),        # C-like
        (10, [(0, 1), (0, 2), (0, 3), (1, 0), (1, 2), (2, 1), (2, 2), (2, 3)]),       # A-like
        (14, [(0, 0), (0, 1), (0, 2), (0, 3), (1, 1), (2, 0), (2, 1), (2, 2), (2, 3)]),  # N-like
        (18, [(0, 0), (1, 0), (2, 0), (1, 1), (1, 2), (1, 3)]),                       # T-like
        (22, [(0, 0), (0, 1), (0, 2), (0, 3), (1, 0), (1, 2), (2, 1), (2, 3)]),       # R/B-like
    ]
    for gx, pts in glyph_cols:
        for dx, dy in pts:
            col = rc("cream", 6) if dy < 3 else rc("yellow", 5)
            _set(im, gx + dx, 6 + dy, col)
    # Subtle drop shadow along bottom
    _fill(im, 2, 14, 30, 15, rc("ink", 1))
    return im


def make_la_sign_vert_1x2() -> Image.Image:
    """16x32 vertical projecting street blade sign with grounded wall brackets."""
    im = Image.new("RGBA", (16, 32), TRANSPARENT)
    # Grounded steel wall brackets on left edge
    _fill(im, 0, 6, 4, 8, rc("steel", 1))
    _fill(im, 0, 6, 4, 7, rc("steel", 4))
    _fill(im, 0, 23, 4, 25, rc("steel", 1))
    _fill(im, 0, 23, 4, 24, rc("steel", 4))
    # Vertical vibrant teal enamel sign blade
    _fill(im, 3, 1, 14, 31, rc("teal", 0))
    _fill(im, 4, 2, 13, 30, rc("teal", 3))
    _fill(im, 4, 2, 5, 30, rc("teal", 4))
    # Festive warm yellow top & bottom accent caps
    _fill(im, 4, 2, 13, 5, rc("yellow", 4))
    _fill(im, 4, 2, 13, 3, rc("yellow", 5))
    _fill(im, 4, 27, 13, 30, rc("red", 3))
    # Crisp stacked vertical glyph blocks
    for gy in (7, 11, 15, 19, 23):
        _fill(im, 6, gy, 11, gy + 2, rc("white", 6))
        if gy in (11, 19):
            _set(im, 8, gy + 1, rc("teal", 3))
    return im


def make_la_prop_tinaco_1x1() -> Image.Image:
    """16x16 iconic Latin American rooftop water cistern tank (`tinaco` / Rotoplas) on masonry stand."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    # Grounded brick & concrete roof stand plinth (y=11..15)
    _fill(im, 3, 11, 13, 15, rc("concrete", 1))
    _fill(im, 4, 12, 12, 15, rc("brick", 3))
    _fill(im, 3, 11, 13, 12, rc("concrete", 5))  # concrete slab cap
    _fill(im, 4, 13, 12, 14, rc("brick", 2))
    _fill(im, 3, 15, 13, 16, rc("concrete", 0))
    # Cylindrical ribbed dark-slate polymer tinaco tank (x=3..13, y=2..11)
    _fill(im, 4, 2, 12, 3, rc("steel", 1))
    _fill(im, 3, 3, 13, 11, rc("steel", 1))
    # 3/4 cylindrical shading (bright left-top highlight -> slate mid -> dark right)
    _fill(im, 4, 3, 12, 11, rc("steel", 2))
    _fill(im, 4, 3, 8, 11, rc("steel", 3))
    _fill(im, 5, 3, 7, 11, rc("steel", 4))
    # Top domed shoulder & raised circular inspection cap
    _fill(im, 5, 1, 11, 3, rc("steel", 2))
    _fill(im, 6, 1, 10, 2, rc("steel", 5))
    _fill(im, 5, 3, 11, 4, rc("steel", 5))
    # Signature horizontal molded structural ribs
    for ry in (5, 8):
        _fill(im, 3, ry, 13, ry + 1, rc("steel", 1))
        _fill(im, 4, ry + 1, 9, ry + 2, rc("steel", 4))
    # Grounded white PVC outlet plumbing pipe down right side into stand
    _fill(im, 12, 9, 14, 14, rc("coolwhite", 4))
    _fill(im, 13, 9, 14, 14, rc("steel", 2))
    _set(im, 12, 14, rc("concrete", 2))
    return im


def make_la_prop_bellgable_2x2() -> Image.Image:
    """32x32 Spanish colonial church/plaza stepped mission bell gable (`espadaña`)."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    # 1. Grounded lower masonry base wings (x=2..30, y=21..32)
    _fill(im, 2, 21, 30, 32, rc("stone", 1))
    _fill(im, 3, 22, 29, 31, rc("cream", 4))
    _fill(im, 3, 22, 15, 31, rc("cream", 5))
    _fill(im, 3, 22, 5, 31, rc("cream", 6))  # left sunlit edge
    # Terracotta tiled shoulder coping along wings
    _fill(im, 1, 20, 9, 22, rc("rooftile", 1))
    _fill(im, 2, 20, 9, 21, rc("rooftile", 5))
    _fill(im, 23, 20, 31, 22, rc("rooftile", 1))
    _fill(im, 23, 20, 30, 21, rc("rooftile", 4))
    # Decorative Baroque corner stone finials (grounded onto wing shoulders)
    for fx in (3, 27):
        _fill(im, fx, 17, fx + 2, 20, rc("cream", 5))
        _set(im, fx, 16, rc("cream", 6))
        _set(im, fx + 1, 16, rc("rooftile", 4))
    # 2. Central stepped Baroque bell gable tower (x=7..25, y=7..22; crown x=10..22, y=5..8)
    _fill(im, 7, 9, 25, 22, rc("stone", 1))
    _fill(im, 8, 10, 24, 30, rc("cream", 4))
    _fill(im, 8, 10, 16, 30, rc("cream", 5))
    _fill(im, 8, 10, 10, 22, rc("cream", 6))
    # Curved Baroque pediment shoulder & crown
    _fill(im, 9, 7, 23, 10, rc("stone", 1))
    _fill(im, 10, 8, 22, 10, rc("cream", 5))
    _fill(im, 11, 5, 21, 8, rc("rooftile", 1))
    _fill(im, 12, 6, 20, 8, rc("rooftile", 4))
    _fill(im, 12, 6, 17, 7, rc("rooftile", 5))
    # Terracotta cornice belt below bell arch
    _fill(im, 7, 22, 25, 23, rc("cream", 6))
    _fill(im, 7, 23, 25, 24, rc("stone", 3))
    # 3. Solidly attached apex cross (connected cleanly into y=5 crown!)
    _fill(im, 15, 1, 17, 6, rc("steel", 1))
    _fill(im, 15, 1, 16, 6, rc("yellow", 4))
    _fill(im, 13, 2, 19, 4, rc("steel", 1))
    _fill(im, 13, 2, 18, 3, rc("yellow", 5))
    # 4. Central semicircular open bell arch + hanging bronze mission bell
    _fill(im, 12, 11, 20, 22, rc("ink", 1))
    _fill(im, 13, 10, 19, 11, rc("ink", 1))
    # Inner arch highlight bevel
    _fill(im, 11, 11, 12, 22, rc("cream", 6))
    _fill(im, 20, 11, 21, 22, rc("stone", 2))
    # Timber yoke beam
    _fill(im, 13, 12, 19, 14, rc("wood", 2))
    _fill(im, 14, 12, 18, 13, rc("cedar", 4))
    # Bronze mission bell
    _fill(im, 14, 14, 18, 18, rc("yellow", 2))
    _fill(im, 13, 17, 19, 20, rc("yellow", 3))
    _fill(im, 14, 14, 16, 19, rc("yellow", 5))  # sunlit bronze highlight
    _fill(im, 13, 19, 19, 20, rc("yellow", 4))
    _set(im, 16, 20, rc("yellow", 5))  # bell clapper
    # 5. Twin small arched lower niches on left & right wings
    for nx0 in (5, 23):
        _fill(im, nx0, 25, nx0 + 4, 29, rc("stone", 1))
        _fill(im, nx0 + 1, 24, nx0 + 3, 25, rc("stone", 1))
        _fill(im, nx0 + 1, 25, nx0 + 3, 29, rc("ink", 1))
        _set(im, nx0 + 1, 27, rc("yellow", 4))  # tiny side bell glint
    # Grounded plinth shadow line at bottom
    _fill(im, 2, 30, 30, 31, rc("stone", 3))
    _fill(im, 2, 31, 30, 32, rc("stone", 1))
    return im


def make_la_prop_bougainvillea_2x1() -> Image.Image:
    """32x16 vibrant Latin American cascading bougainvillea (`bugambilia`) flowering vine."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    # Continuous undulating organic vine silhouette (guaranteed 1 single 8-connected component)
    # Define vertical span (y0, y1) for each x in 1..30
    spans: list[tuple[int, int]] = [
        (5, 11), (4, 12), (3, 13), (3, 12), (2, 11), (2, 10),
        (3, 11), (2, 12), (2, 13), (3, 14), (3, 13), (2, 12),
        (2, 11), (3, 10), (3, 11), (2, 12), (2, 13), (2, 12),
        (3, 11), (3, 12), (2, 13), (2, 14), (3, 13), (3, 12),
        (2, 11), (3, 10), (3, 12), (4, 13), (4, 11), (5, 10),
    ]
    for idx, (y0, y1) in enumerate(spans):
        x = idx + 1
        for y in range(y0, y1):
            if y == y0:
                col = rc("foliage", 5) if (x % 3 != 0) else rc("foliage", 4)
            elif y >= y1 - 2:
                col = rc("foliage", 1) if y == y1 - 1 else rc("foliage", 2)
            else:
                h = (x * 7 + y * 13) % 5
                col = rc("foliage", 4) if h < 2 else (rc("foliage", 3) if h < 4 else rc("foliage", 2))
            _set(im, x, y, col)
    # Lush vibrant magenta-pink & crimson bougainvillea blossom clusters
    clusters = [
        (3, 5), (6, 4), (9, 6), (10, 10), (13, 4), (16, 6),
        (17, 10), (20, 5), (22, 9), (25, 4), (27, 7), (28, 10),
    ]
    for cx, cy in clusters:
        _set(im, cx, cy, rc("pink", 5))
        _set(im, cx + 1, cy, rc("pink", 4))
        _set(im, cx, cy + 1, rc("pink", 3))
        _set(im, cx - 1, cy + 1, rc("red", 3))
        _set(im, cx + 1, cy + 1, rc("pink", 2))
        if (cx + cy) % 2 == 0:
            _set(im, cx, cy, rc("pink", 5))
            _set(im, cx + 1, cy - 1, rc("pink", 4))
    # Tiny bright white/cream bract star centers
    for bx, by in ((4, 5), (10, 6), (16, 6), (22, 9), (27, 7)):
        _set(im, bx, by, rc("cream", 6))
    return im


# ---------------------------------------------------------------------------
# Connectivity & Smoke-Test Helpers
# ---------------------------------------------------------------------------

def _count_components_8conn(im: Image.Image) -> list[int]:
    """Return sizes of 8-connected opaque pixel components (descending)."""
    arr = np.asarray(im.convert("RGBA"))
    mask = arr[:, :, 3] == 255
    h, w = mask.shape
    vis = np.zeros((h, w), dtype=np.bool_)
    sizes: list[int] = []
    for sy in range(h):
        for sx in range(w):
            if not mask[sy, sx] or vis[sy, sx]:
                continue
            q = deque([(sy, sx)])
            vis[sy, sx] = True
            sz = 0
            while q:
                y, x = q.popleft()
                sz += 1
                for dy in (-1, 0, 1):
                    ny = y + dy
                    if ny < 0 or ny >= h:
                        continue
                    for dx in (-1, 0, 1):
                        if dy == 0 and dx == 0:
                            continue
                        nx = x + dx
                        if 0 <= nx < w and mask[ny, nx] and not vis[ny, nx]:
                            vis[ny, nx] = True
                            q.append((ny, nx))
            sizes.append(sz)
    sizes.sort(reverse=True)
    return sizes


def build_all_parts() -> dict[str, Any]:
    """Generate, verify, and save all `la_*` Latin America shared modular parts."""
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

    def register(pid: str, im: Image.Image, family: str, *, check_single_comp: bool = False) -> None:
        out_path = OUT_DIR / f"{pid}.png"
        info = verify_modern_part(im, out_path.name)
        assert info["dark0Ratio"] <= 0.32, f"{pid}: dark0Ratio={info['dark0Ratio']} > 0.32"
        if check_single_comp:
            comps = _count_components_8conn(im)
            assert len(comps) == 1, f"{pid}: expected 1 8-connected component, got {comps}"
        save_modern_part(im, out_path, check_dark0=True)
        parts_meta.append({
            "id": pid,
            "file": out_path.name,
            "family": family,
            "w": info["w"],
            "h": info["h"],
            "opaquePx": info["opaquePx"],
            "dark0Ratio": info["dark0Ratio"],
        })

    # 1. Flat parapet roof decks (9-slice, 10 tiles each = 30)
    deck_specs = [
        ("la_deck_conc", _enhance_conc_deck(
            make_parapet_deck_9slice("concrete", "brick", deck_style="concrete", parapet_thick=3, trim_ramp="concrete")
        )),
        ("la_deck_terra", _enhance_terra_deck(
            make_parapet_deck_9slice("rooftile", "cream", deck_style="terracotta", parapet_thick=3, trim_ramp="cream")
        )),
        ("la_deck_modern", _enhance_modern_deck(
            make_parapet_deck_9slice("coolwhite", "steel", deck_style="tile", parapet_thick=2, trim_ramp="coolwhite")
        )),
    ]
    for prefix, tiles in deck_specs:
        families["decks"].append(prefix)
        for suf, im in tiles.items():
            register(f"{prefix}_{suf}", im, "deck")

    # 2. Sloped 3/4 roofs (10 tiles each = 30)
    roof_specs = [
        ("la_roof_terra", _enhance_roof_terra(
            make_sloped_roof_set("rooftile", "cream", pattern="terracotta")
        )),
        ("la_roof_tin_blue", _enhance_roof_tin(
            make_sloped_roof_set("blue", "steel", pattern="corrugated"), rc("steel", 5)
        )),
        ("la_roof_tin_red", _enhance_roof_tin(
            make_sloped_roof_set("red", "brick", pattern="corrugated"), rc("brick", 5)
        )),
    ]
    for prefix, tiles in roof_specs:
        families["roofs"].append(prefix)
        for suf, im in tiles.items():
            register(f"{prefix}_{suf}", im, "roof")

    # 3. Wall sets (7 tiles each: l, mA, mB, r, gf_l, gf_m, gf_r = 42)
    wall_specs = [
        ("la_wall_brick", _enhance_wall_brick(
            make_wall_set("brick", "concrete", texture="brick", plinth_ramp="concrete")
        )),
        ("la_wall_pink", _enhance_colonial_stucco_wall(
            make_wall_set("pink", "cream", texture="stucco", plinth_ramp="stone"), "pink", "cream"
        )),
        ("la_wall_yellow", _enhance_colonial_stucco_wall(
            make_wall_set("yellow", "white", texture="stucco", plinth_ramp="stone"), "yellow", "white"
        )),
        ("la_wall_teal", _enhance_colonial_stucco_wall(
            make_wall_set("teal", "cream", texture="stucco", plinth_ramp="cream"), "teal", "cream"
        )),
        ("la_wall_modern", _enhance_wall_modern(
            make_wall_set("coolwhite", "concrete", texture="concrete_panel", plinth_ramp="concrete")
        )),
        ("la_wall_glass", make_wall_set("glass", "steel", texture="curtain_glass", plinth_ramp="steel")),
    ]
    for prefix, tiles in wall_specs:
        families["walls"].append(prefix)
        for suf, im in tiles.items():
            register(f"{prefix}_{suf}", im, "wall")

    # 4. Windows (6)
    window_specs = [
        ("la_win_colonial_balc", make_la_win_colonial_balc()),
        ("la_win_arched", make_la_win_arched()),
        ("la_win_casement", make_la_win_casement(lit=False)),
        ("la_win_casement_lit", make_la_win_casement(lit=True)),
        ("la_win_brise", make_la_win_brise()),
        ("la_win_shop_2x1", make_la_win_shop_2x1()),
    ]
    for pid, im in window_specs:
        families["windows"].append(pid)
        register(pid, im, "window", check_single_comp=True)

    # 5. Doors (5)
    door_specs = [
        ("la_door_colonial_2x1", make_la_door_colonial_2x1()),
        ("la_door_cantina_2x1", make_la_door_cantina_2x1()),
        ("la_door_shutter_2x1", make_la_door_shutter_2x1()),
        ("la_door_glass_2x1", make_la_door_glass_2x1()),
        ("la_door_house_1x1", make_la_door_house_1x1()),
    ]
    for pid, im in door_specs:
        families["doors"].append(pid)
        register(pid, im, "door", check_single_comp=True)

    # 6. Awnings, Signs & Props (12)
    awning_specs = [
        ("la_awning_orange_2x1", make_awning_overlay("orange", "cream", width_tiles=2, striped=True)),
        ("la_awning_teal_2x1", make_awning_overlay("teal", "white", width_tiles=2, striped=True)),
        ("la_awning_red_2x1", make_awning_overlay("red", "cream", width_tiles=2, striped=True)),
    ]
    for pid, im in awning_specs:
        families["awnings"].append(pid)
        register(pid, im, "awning", check_single_comp=True)

    sign_specs = [
        ("la_sign_cantina_2x1", make_la_sign_cantina_2x1()),
        ("la_sign_vert_1x2", make_la_sign_vert_1x2()),
    ]
    for pid, im in sign_specs:
        families["signs"].append(pid)
        register(pid, im, "sign", check_single_comp=True)

    prop_specs = [
        ("la_prop_tinaco_1x1", make_la_prop_tinaco_1x1()),
        ("la_prop_sat_dish", make_rooftop_prop("sat_dish", "steel", "white")),
        ("la_prop_hvac", make_rooftop_prop("hvac", "steel", "concrete")),
        ("la_prop_bellgable_2x2", make_la_prop_bellgable_2x2()),
        ("la_prop_bougainvillea_2x1", make_la_prop_bougainvillea_2x1()),
        ("la_prop_solar_2x1", make_rooftop_prop("solar", "steel", "concrete")),
        ("la_prop_antenna", make_rooftop_prop("antenna_unit", "steel", "concrete")),
    ]
    for pid, im in prop_specs:
        families["props"].append(pid)
        register(pid, im, "prop", check_single_comp=True)

    # Smoke-test 2-layer compilation & role inference via ModernPartLibrary
    lib = ModernPartLibrary(regions=["latam"])
    for entry in parts_meta:
        pid = entry["id"]
        assert pid in lib.part_images, f"ModernPartLibrary failed to load {pid}"
        entry["role"] = lib.part_roles[pid]

    atlas = LayeredTileAtlas()
    smoke_spec = {
        "id": "la_smoke_colonial_cantina",
        "width": 6,
        "height": 6,
        "doorEvents": [{"x": 2, "y": 5, "w": 2, "h": 1}],
        "stamps": [
            # Bell gable + rooftop tinaco + deck
            {"macro": "deck_9slice", "x": 0, "y": 1, "w": 6, "h": 2,
             "nw": "la_deck_terra_nw", "n": "la_deck_terra_n", "ne": "la_deck_terra_ne",
             "w_edge": "la_deck_terra_w", "center": ["la_deck_terra_cA", "la_deck_terra_cB"],
             "e_edge": "la_deck_terra_e", "sw": "la_deck_terra_sw", "s": "la_deck_terra_s",
             "se": "la_deck_terra_se"},
            {"part": "la_prop_bellgable_2x2", "x": 2, "y": 0},
            {"part": "la_prop_tinaco_1x1", "x": 0, "y": 1},
            {"macro": "wall_span", "x": 0, "y": 3, "w": 6,
             "left": "la_wall_pink_l", "mids": ["la_wall_pink_mA", "la_wall_pink_mB"], "right": "la_wall_pink_r"},
            {"macro": "wall_span", "x": 0, "y": 4, "w": 6,
             "left": "la_wall_pink_l", "mids": ["la_wall_pink_mB", "la_wall_pink_mA"], "right": "la_wall_pink_r"},
            {"macro": "wall_span", "x": 0, "y": 5, "w": 6,
             "left": "la_wall_pink_gf_l", "mids": ["la_wall_pink_gf_m"], "right": "la_wall_pink_gf_r"},
            {"part": "la_win_colonial_balc", "x": 1, "y": 3},
            {"part": "la_win_arched", "x": 4, "y": 3},
            {"part": "la_prop_bougainvillea_2x1", "x": 2, "y": 3},
            {"part": "la_sign_cantina_2x1", "x": 2, "y": 4},
            {"part": "la_awning_orange_2x1", "x": 0, "y": 4},
            {"part": "la_door_cantina_2x1", "x": 2, "y": 5},
            {"part": "la_win_shop_2x1", "x": 0, "y": 5},
        ],
    }
    smoke = lib.compile_building(smoke_spec, atlas, render_images=True, check_grounding=True)
    assert smoke["pixelDiff"] == 0

    index_doc = {
        "region": "latam",
        "prefix": "la_",
        "palette": "harness/building-gen/palettes/fable-city.json",
        "count": len(parts_meta),
        "families": families,
        "parts": parts_meta,
    }
    index_path = OUT_DIR / "parts_index.json"
    index_path.write_text(json.dumps(index_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[latam] OK: {len(parts_meta)} verified parts written to {OUT_DIR.relative_to(REPO)} (smoke diff=0, grounded=OK)")
    return index_doc


if __name__ == "__main__":
    build_all_parts()
