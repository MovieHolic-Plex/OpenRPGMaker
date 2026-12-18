#!/usr/bin/env python3
"""Build shared 16px modular regional architectural parts for Southeast Asia (`sea`).

Generates verified 16px modular PNG parts into:
    tiledata/modern-city/global2000/shared_parts/sea/
and writes:
    tiledata/modern-city/global2000/shared_parts/sea/parts_index.json

All parts strictly obey:
- Locked `fable-city.json` palette (pv=0, av=0, #000000=0px, dark0Ratio<=0.32)
- 3/4 top-down perspective, top-left directional sunlight, material-colored contours
- Grounded 8-connected geometry (zero floating detached islands)
- Authentic Southeast Asian architectural motifs: Peranakan five-foot-way colonnades,
  breeze-block vents, louvered shutters, corrugated tropical tin roofs, Bali thatch,
  teak resorts, street-shop accordion grilles, potted palms, and Thai/SE Asian golden spires.

Run:
    PYTHONPATH=harness/building-gen python3 scripts/content/modern-bgen-v2/shared_sea.py
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from PIL import Image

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
)

OUT_DIR = SHARED_PARTS_ROOT / "sea"


# ---------------------------------------------------------------------------
# Regional Enhancements for Decks, Roofs, and Walls
# ---------------------------------------------------------------------------

def build_decks() -> list[tuple[str, str, Image.Image]]:
    """Build 3 flat parapet roof decks (9-slice, 10 tiles each = 30 parts)."""
    parts: list[tuple[str, str, Image.Image]] = []

    # 1. Tropical concrete / cream parapet terrace
    conc = make_parapet_deck_9slice("concrete", "cream", deck_style="concrete", trim_ramp="white")
    for k, im in conc.items():
        parts.append((f"sea_deck_conc_{k}", "deck", im))

    # 2. Rooftop lush tropical garden / concrete curb
    garden = make_parapet_deck_9slice("concrete", "concrete", deck_style="garden", trim_ramp="cream")
    # Enrich tropical foliage centers with lush palm-frond clusters & tropical blossoms
    fg = ramp("foliage")
    for ck, has_blooms in (("cA", False), ("cB", True)):
        im = garden[ck]
        # Leafy canopy dapple inside the concrete border (x=2..13, y=2..13)
        for y in range(2, 14):
            for x in range(2, 14):
                h = (x * 11 + y * 17 + (5 if has_blooms else 0)) % 13
                if h in (0, 1):
                    _set(im, x, y, fg[2])
                elif h in (2, 3, 4):
                    _set(im, x, y, fg[3])
                elif h in (9, 10):
                    _set(im, x, y, fg[5])
                elif h == 11:
                    _set(im, x, y, fg[6])
                else:
                    _set(im, x, y, fg[4])
        # Palm-star rosette accent in center
        for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2), (-1, -1), (1, -1), (-1, 1), (1, 1)):
            _set(im, 7 + dx, 7 + dy, fg[6] if dy <= 0 else fg[5])
        _set(im, 7, 7, fg[2])
        if has_blooms:
            # Vibrant hibiscus / plumeria blooms
            _set(im, 4, 4, rc("pink", 4))
            _set(im, 5, 4, rc("pink", 5))
            _set(im, 11, 5, rc("yellow", 4))
            _set(im, 11, 6, rc("yellow", 5))
            _set(im, 5, 11, rc("orange", 4))
            _set(im, 10, 11, rc("cream", 6))
    for k, im in garden.items():
        parts.append((f"sea_deck_garden_{k}", "deck", im))

    # 3. Steel / teal corrugated metal deck
    metal = make_parapet_deck_9slice("steel", "teal", deck_style="metal", trim_ramp="coolwhite")
    for k, im in metal.items():
        parts.append((f"sea_deck_metal_{k}", "deck", im))

    return parts


def build_roofs() -> list[tuple[str, str, Image.Image]]:
    """Build 4 sloped 3/4 Southeast Asian roof sets (10 tiles each = 40 parts)."""
    parts: list[tuple[str, str, Image.Image]] = []

    # 1. Peranakan shophouse & resort terracotta barrel tiles
    terra = make_sloped_roof_set("rooftile", "cream", pattern="terracotta")
    for k, im in terra.items():
        parts.append((f"sea_roof_terra_{k}", "roof", im))

    # 2. Tropical painted corrugated blue tin roof
    tin_blue = make_sloped_roof_set("tile", "steel", pattern="corrugated")
    for k, im in tin_blue.items():
        parts.append((f"sea_roof_tin_blue_{k}", "roof", im))

    # 3. Tropical painted/weathered red corrugated tin roof
    tin_red = make_sloped_roof_set("brick", "steel", pattern="corrugated")
    for k, im in tin_red.items():
        parts.append((f"sea_roof_tin_red_{k}", "roof", im))

    # 4. Bali / tropical resort woven thatch roof with tied bamboo ridge & tufted eaves
    thatch = make_sloped_roof_set("straw", "wood", pattern="thatch")
    wd = ramp("wood")
    cd = ramp("cedar")
    st = ramp("straw")
    for rk in ("ridge_l", "ridge_m", "ridge_r"):
        im = thatch[rk]
        x0 = 3 if rk == "ridge_l" else 0
        x1 = 13 if rk == "ridge_r" else 16
        # Cross-tied dark timber ridge bindings (authentic Balinese alang-alang crest)
        for bx in range(x0 + 2, x1 - 1, 4):
            _fill(im, bx, 2, bx + 1, 7, wd[1])
            _set(im, bx, 3, cd[4])
    for ek in ("eave_l", "eave_m", "eave_r"):
        im = thatch[ek]
        x0 = 2 if ek == "eave_l" else 0
        x1 = 14 if ek == "eave_r" else 16
        # Layered organic straw overhang tufts along bottom edge
        for x in range(x0, x1):
            _set(im, x, 12, st[4] if x % 3 != 0 else st[3])
            _set(im, x, 13, st[2] if x % 2 == 0 else st[3])
            _set(im, x, 14, st[1] if x % 3 != 1 else st[2])
            _set(im, x, 15, wd[1] if x % 2 == 0 else st[0])
    for k, im in thatch.items():
        parts.append((f"sea_roof_thatch_{k}", "roof", im))

    return parts


def _decorate_peranakan_wall(
    tiles: dict[str, Image.Image],
    accent_ramp: str,
    pilaster_ramp: str = "white",
) -> None:
    """Add crisp Peranakan corner pilasters and ground-floor glazed ceramic dado strip."""
    pr = ramp(pilaster_ramp)
    ar = ramp(accent_ramp)
    cr = ramp("cream")

    # White/cream stucco vertical corner pilasters on upper left/right walls
    for key in ("l", "gf_l"):
        im = tiles[key]
        _fill(im, 1, 1, 3, 11 if key == "gf_l" else 15, pr[-1])
        _fill(im, 2, 1, 3, 11 if key == "gf_l" else 15, pr[-2])
        _set(im, 1, 2, cr[3])
        _set(im, 2, 2, cr[3])
    for key in ("r", "gf_r"):
        im = tiles[key]
        _fill(im, 13, 1, 15, 11 if key == "gf_r" else 15, pr[-2])
        _fill(im, 14, 1, 15, 11 if key == "gf_r" else 15, pr[-3])
        _set(im, 13, 2, cr[3])

    # Subtle Peranakan ceramic dado band above ground plinth (y=9..10)
    for key in ("gf_l", "gf_m", "gf_r"):
        im = tiles[key]
        x0 = 3 if key == "gf_l" else 0
        x1 = 13 if key == "gf_r" else 16
        for x in range(x0, x1):
            _set(im, x, 9, pr[-1] if x % 2 == 0 else ar[3])
            _set(im, x, 10, ar[2] if x % 2 == 0 else cr[4])


def build_walls() -> list[tuple[str, str, Image.Image]]:
    """Build 5 regional wall sets (l, mA, mB, r, gf_l, gf_m, gf_r each = 35 parts)."""
    parts: list[tuple[str, str, Image.Image]] = []

    # 1. Peranakan shophouse pastel pink stucco
    w_pink = make_wall_set("pink", "white", texture="stucco", plinth_ramp="cream")
    _decorate_peranakan_wall(w_pink, "teal", "white")
    for k, im in w_pink.items():
        parts.append((f"sea_wall_pink_{k}", "wall", im))

    # 2. Peranakan & Hanoi heritage teal stucco
    w_teal = make_wall_set("teal", "white", texture="stucco", plinth_ramp="cream")
    _decorate_peranakan_wall(w_teal, "yellow", "white")
    for k, im in w_teal.items():
        parts.append((f"sea_wall_teal_{k}", "wall", im))

    # 3. Colonial & Bangkok warm yellow stucco
    w_yellow = make_wall_set("yellow", "cream", texture="stucco", plinth_ramp="stone")
    _decorate_peranakan_wall(w_yellow, "green", "cream")
    for k, im in w_yellow.items():
        parts.append((f"sea_wall_yellow_{k}", "wall", im))

    # 4. Narrow tube-house concrete panels
    w_conc = make_wall_set("concrete", "pavement", texture="concrete_panel", plinth_ramp="pavement")
    for k, im in w_conc.items():
        parts.append((f"sea_wall_conc_{k}", "wall", im))

    # 5. Tropical resort timber / teak siding
    w_teak = make_wall_set("wood", "cedar", texture="wood_siding", plinth_ramp="stone")
    for k, im in w_teak.items():
        parts.append((f"sea_wall_teak_{k}", "wall", im))

    return parts


# ---------------------------------------------------------------------------
# Bespoke Southeast Asian Windows (6 parts)
# ---------------------------------------------------------------------------

def make_sea_win_louver() -> Image.Image:
    """16x16 iconic tropical wooden louvered shutter window (green shutters + white molded trim)."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    wh = ramp("white")
    cr = ramp("cream")
    gr = ramp("green")
    wd = ramp("wood")

    # Cream/white molded lintel & outer surround
    _fill(im, 1, 1, 15, 2, wh[6])
    _fill(im, 1, 2, 15, 3, cr[3])
    _fill(im, 2, 2, 14, 14, wd[1])  # recessed dark frame contour
    # Twin emerald-green louvered shutter leaves (x=3..7 and x=8..12)
    _fill(im, 3, 3, 8, 12, gr[2])
    _fill(im, 8, 3, 13, 12, gr[2])
    # Center shutter seam
    _fill(im, 7, 3, 9, 12, gr[0])
    # Angled wooden louver slats catching top-left sunlight
    for y in (4, 6, 8, 10):
        _fill(im, 4, y, 7, y + 1, gr[4])
        _fill(im, 4, y + 1, 7, y + 2, gr[1])
        _fill(im, 9, y, 12, y + 1, gr[3])
        _fill(im, 9, y + 1, 12, y + 2, gr[1])
    # Left shutter edge top-left highlight
    _fill(im, 3, 3, 4, 12, gr[4])
    # Molded sill + underside shadow
    _fill(im, 1, 12, 15, 13, wh[6])
    _fill(im, 1, 13, 15, 14, cr[3])
    _fill(im, 2, 14, 14, 15, wd[1])
    return im


def make_sea_win_breeze() -> Image.Image:
    """16x16 decorative tropical concrete breeze-block vent window (`gach bong gio`)."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    co = ramp("concrete")
    cr = ramp("cream")
    wh = ramp("white")
    ik = ramp("ink")

    # Outer molded concrete frame
    _fill(im, 1, 1, 15, 15, co[0])
    _fill(im, 2, 2, 14, 14, cr[4])
    # Top-left bright bevel on outer frame
    _fill(im, 2, 2, 14, 3, wh[6])
    _fill(im, 2, 2, 3, 14, wh[6])
    # Deep shaded interior cavity behind blocks
    _fill(im, 3, 3, 13, 13, ik[1])

    # 2x2 grid of geometric diamond/quatrefoil concrete breeze blocks (each 5x5)
    for by in (3, 8):
        for bx in (3, 8):
            # Block outer rim (5x5)
            _fill(im, bx, by, bx + 5, by + 1, cr[5])
            _fill(im, bx, by, bx + 1, by + 5, cr[5])
            _fill(im, bx, by + 4, bx + 5, by + 5, co[2])
            _fill(im, bx + 4, by, bx + 5, by + 5, co[2])
            # Pierced decorative center diamond ring + dark vent holes
            _set(im, bx + 2, by + 1, wh[5])
            _set(im, bx + 1, by + 2, wh[5])
            _set(im, bx + 3, by + 2, cr[3])
            _set(im, bx + 2, by + 3, cr[3])
            # Center dark diamond aperture & corner dark slits
            _set(im, bx + 2, by + 2, ik[0])
            _set(im, bx + 1, by + 1, ik[1])
            _set(im, bx + 3, by + 1, ik[1])
            _set(im, bx + 1, by + 3, ik[1])
            _set(im, bx + 3, by + 3, ik[0])
    # Cast shadow under bottom frame
    _fill(im, 2, 14, 14, 15, co[1])
    return im


def make_sea_win_arched() -> Image.Image:
    """16x16 colonial / Peranakan arched transom window with fanlight bars."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    wh = ramp("white")
    cr = ramp("cream")
    gl = ramp("glass")
    wd = ramp("wood")
    tl = ramp("teal")

    # Arched cream plaster surround
    _fill(im, 4, 1, 12, 2, cr[1])
    _fill(im, 3, 2, 13, 4, cr[1])
    _fill(im, 2, 3, 14, 14, cr[1])
    # Molded white arch highlight
    _fill(im, 4, 2, 12, 3, wh[6])
    _fill(im, 3, 3, 13, 13, cr[4])
    _fill(im, 3, 3, 4, 13, wh[6])
    # Keystone accent at arch crown
    _fill(im, 7, 1, 9, 3, wh[6])

    # Recessed arched glass interior
    _fill(im, 5, 3, 11, 5, gl[1])
    _fill(im, 4, 4, 12, 12, gl[3])
    _fill(im, 4, 4, 12, 6, gl[1])
    # Fanlight radial transom bar at y=6
    _fill(im, 4, 6, 12, 7, wh[5])
    _set(im, 7, 4, wh[5])
    _set(im, 8, 4, wh[5])
    _set(im, 6, 5, cr[4])
    _set(im, 9, 5, cr[4])
    # Center teal/wood casement mullion + diagonal reflection
    _fill(im, 7, 7, 9, 12, tl[2])
    _set(im, 5, 10, gl[5])
    _set(im, 6, 9, gl[5])
    _set(im, 10, 9, gl[5])

    # Molded sill
    _fill(im, 2, 12, 14, 13, wh[6])
    _fill(im, 2, 13, 14, 14, cr[3])
    _fill(im, 2, 14, 14, 15, wd[1])
    return im


def make_sea_win_balc() -> Image.Image:
    """16x16 tropical balcony with French doors, balustrade & overflowing bougainvillea greenery."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    wh = ramp("white")
    cr = ramp("cream")
    gl = ramp("glass")
    st = ramp("steel")
    fg = ramp("foliage")
    pk = ramp("pink")
    wd = ramp("wood")

    # Tall French balcony window frame (upper portion y=1..10)
    _fill(im, 3, 1, 13, 11, wd[1])
    _fill(im, 4, 2, 12, 10, gl[3])
    _fill(im, 4, 2, 12, 4, gl[1])
    _fill(im, 7, 2, 9, 10, cr[4])
    _set(im, 5, 7, gl[5])
    _set(im, 6, 6, gl[5])
    _set(im, 10, 6, gl[5])
    # White lintel
    _fill(im, 2, 1, 14, 2, wh[6])

    # Tropical concrete/iron balustrade (y=9..15)
    _fill(im, 1, 9, 15, 10, wh[6])
    _fill(im, 1, 10, 15, 14, st[1])
    for x in (2, 4, 6, 8, 10, 12, 14):
        _fill(im, x, 10, x + 1, 13, cr[4])
    _fill(im, 1, 13, 15, 14, cr[3])
    _fill(im, 1, 14, 15, 15, st[0])

    # Lush tropical planter greenery & bougainvillea draping over left/right rail
    for x, y, c in (
        (1, 8, fg[5]), (2, 8, fg[6]), (3, 8, fg[4]), (4, 8, fg[5]),
        (1, 9, fg[4]), (2, 9, fg[5]), (3, 9, pk[4]), (4, 9, fg[3]),
        (2, 10, fg[3]), (3, 10, fg[4]), (1, 10, pk[5]), (2, 11, fg[2]),
        (11, 8, fg[4]), (12, 8, fg[5]), (13, 8, fg[6]), (14, 8, fg[4]),
        (11, 9, fg[3]), (12, 9, pk[5]), (13, 9, fg[4]), (14, 9, fg[3]),
        (12, 10, fg[3]), (13, 10, fg[2]), (14, 10, pk[4]), (13, 11, fg[2]),
    ):
        _set(im, x, y, c)
    return im


def make_sea_win_casement_lit() -> Image.Image:
    """16x16 warmly lit Southeast Asian timber casement window."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    wd = ramp("wood")
    cd = ramp("cedar")
    yl = ramp("yellow")
    og = ramp("orange")

    # Teak outer frame
    _fill(im, 2, 1, 14, 2, cd[5])
    _fill(im, 2, 2, 14, 13, wd[1])
    _fill(im, 3, 2, 13, 12, wd[3])
    # Warm glowing interior glass
    _fill(im, 4, 3, 12, 11, yl[4])
    _fill(im, 4, 3, 12, 5, og[3])   # warm shaded top
    _fill(im, 5, 6, 11, 10, yl[5])  # bright interior core
    # Crisp cross mullions
    _fill(im, 7, 3, 9, 11, wd[2])
    _fill(im, 4, 6, 12, 7, wd[2])
    # Projecting timber sill + underside shadow
    _fill(im, 2, 12, 14, 13, cd[5])
    _fill(im, 2, 13, 14, 14, wd[3])
    _fill(im, 2, 14, 14, 15, wd[0])
    return im


def make_sea_win_shop_2x1() -> Image.Image:
    """32x16 Southeast Asian shophouse display window with upper vent transom & tiled apron."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    wd = ramp("wood")
    cd = ramp("cedar")
    gl = ramp("glass")
    cr = ramp("cream")
    tl = ramp("teal")
    yl = ramp("yellow")

    # Outer timber surround
    _fill(im, 1, 1, 31, 15, wd[1])
    _fill(im, 2, 1, 30, 2, cd[5])
    # Upper decorative air-vent transom (y=2..4)
    _fill(im, 2, 2, 30, 4, wd[0])
    for x in range(3, 29, 2):
        _fill(im, x, 2, x + 1, 4, cd[4])
    _fill(im, 2, 4, 30, 5, wd[3])

    # 3-bay shopfront glass panes (y=5..12)
    _fill(im, 2, 5, 30, 12, gl[3])
    _fill(im, 2, 5, 30, 7, gl[1])
    # Subtle warm interior merchandise shelf glow near bottom
    _fill(im, 3, 10, 29, 12, yl[3])
    _fill(im, 4, 11, 10, 12, rc("orange", 3))
    _fill(im, 22, 11, 28, 12, rc("pink", 3))
    # Diagonal glass specular glints
    for k in range(5):
        _set(im, 4 + k, 10 - k, gl[5])
        _set(im, 14 + k, 10 - k, gl[5])
        _set(im, 23 + k, 10 - k, gl[5])
    # Timber mullions dividing 3 bays
    _fill(im, 11, 5, 13, 12, wd[2])
    _fill(im, 19, 5, 21, 12, wd[2])

    # Tiled Peranakan sill & apron (y=12..15)
    _fill(im, 1, 12, 31, 13, cr[5])
    for x in range(2, 30):
        _set(im, x, 13, tl[3] if x % 2 == 0 else cr[4])
    _fill(im, 1, 14, 31, 15, wd[1])
    return im


def build_windows() -> list[tuple[str, str, Image.Image]]:
    return [
        ("sea_win_louver", "window", make_sea_win_louver()),
        ("sea_win_breeze", "window", make_sea_win_breeze()),
        ("sea_win_arched", "window", make_sea_win_arched()),
        ("sea_win_balc", "window", make_sea_win_balc()),
        ("sea_win_casement_lit", "window", make_sea_win_casement_lit()),
        ("sea_win_shop_2x1", "window", make_sea_win_shop_2x1()),
    ]


# ---------------------------------------------------------------------------
# Bespoke Southeast Asian Doors (5 parts, flush bottom row y=15)
# ---------------------------------------------------------------------------

def make_sea_door_fivefoot_2x1() -> Image.Image:
    """32x16 bespoke Peranakan five-foot-way (`kaki lima`) arched colonnade entry!"""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    wh = ramp("white")
    cr = ramp("cream")
    tl = ramp("teal")
    pk = ramp("pink")
    yl = ramp("yellow")
    wd = ramp("wood")
    cd = ramp("cedar")
    rt = ramp("rooftile")
    ik = ramp("ink")

    # Outer plaster architrave & colonnade block
    _fill(im, 1, 0, 31, 16, cr[1])
    _fill(im, 1, 0, 31, 2, wh[6])   # top molded cornice
    _fill(im, 1, 2, 31, 3, cr[3])
    # Peranakan stucco frieze dots across cornice
    for x in range(3, 29, 3):
        _set(im, x, 1, tl[3] if (x // 3) % 2 == 0 else pk[3])

    # Left & right colonnade piers (x=2..7 and x=24..29)
    _fill(im, 2, 3, 7, 14, cr[5])
    _fill(im, 2, 3, 3, 14, wh[6])
    _fill(im, 25, 3, 30, 14, cr[4])
    _fill(im, 25, 3, 26, 14, wh[5])

    # Ornate Peranakan glazed ceramic tiles on pier bases (y=8..13)
    for px0 in (3, 26):
        for ty in range(8, 14):
            for tx in range(px0, px0 + 3):
                if (tx + ty) % 2 == 0:
                    _set(im, tx, ty, tl[3])
                else:
                    _set(im, tx, ty, pk[4] if ty % 2 == 0 else yl[4])

    # Semicircular colonnade archway opening (x=7..25, y=3..14)
    _fill(im, 7, 5, 25, 14, ik[1])
    _fill(im, 8, 4, 24, 5, ik[1])
    _fill(im, 10, 3, 22, 4, ik[1])

    # Molded white arch ring + central keystone
    for ax, ay in (
        (7, 4), (8, 3), (9, 3), (10, 2), (21, 2), (22, 3), (23, 3), (24, 4),
    ):
        _set(im, ax, ay, wh[6])
    _fill(im, 14, 2, 18, 4, wh[6])  # arch keystone
    _set(im, 15, 3, yl[4])
    _set(im, 16, 3, yl[4])

    # Recessed interior swinging Peranakan timber `pintu pagar` half-doors inside the shadow
    _fill(im, 10, 7, 22, 14, wd[2])
    _fill(im, 11, 8, 15, 13, wd[4])
    _fill(im, 17, 8, 21, 13, wd[4])
    # Gold lattice detail on pintu pagar doors
    _set(im, 13, 9, yl[4]); _set(im, 13, 11, yl[4])
    _set(im, 19, 9, yl[4]); _set(im, 19, 11, yl[4])
    _fill(im, 15, 7, 17, 14, ik[0])  # central door gap
    # Warm lantern glow inside upper five-foot arcade
    _fill(im, 15, 4, 17, 6, yl[5])
    _set(im, 14, 5, cd[4]); _set(im, 17, 5, cd[4])

    # Terracotta tiled five-foot-way threshold flush at y=14..15
    _fill(im, 1, 14, 31, 15, rt[4])
    for x in range(2, 30, 4):
        _set(im, x, 14, rt[5])
    _fill(im, 1, 15, 31, 16, rt[1])
    return im


def make_sea_door_shutter_2x1() -> Image.Image:
    """32x16 folding metal scissor-grille street-shop entrance (partially open)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st = ramp("steel")
    tl = ramp("teal")
    co = ramp("concrete")
    ik = ramp("ink")
    yl = ramp("yellow")

    # Corrugated roller shutter box along top lintel (y=0..3)
    _fill(im, 1, 0, 31, 4, st[0])
    _fill(im, 2, 1, 30, 2, st[5])
    _fill(im, 2, 2, 30, 3, st[3])
    _fill(im, 2, 3, 30, 4, st[1])

    # Side concrete jambs + recessed street-shop interior
    _fill(im, 1, 4, 31, 16, co[1])
    _fill(im, 2, 4, 30, 14, ik[1])
    # Subtle warm interior light glow in center shop opening
    _fill(im, 11, 5, 21, 9, rc("asphalt", 2))
    _fill(im, 13, 5, 19, 7, yl[3])

    # Retracted teal-painted steel folding accordion scissor-gates on left (x=3..10) & right (x=21..28)
    for gx0 in (3, 21):
        # Vertical gate pickets
        for vx in (gx0, gx0 + 3, gx0 + 6):
            _fill(im, vx, 4, vx + 1, 14, tl[3])
        # Diagonal X scissor-lattice bars
        for gy in (5, 9):
            _set(im, gx0 + 1, gy, tl[4]); _set(im, gx0 + 2, gy + 1, tl[2])
            _set(im, gx0 + 2, gy, tl[4]); _set(im, gx0 + 1, gy + 1, tl[2])
            _set(im, gx0 + 4, gy, tl[4]); _set(im, gx0 + 5, gy + 1, tl[2])
            _set(im, gx0 + 5, gy, tl[4]); _set(im, gx0 + 4, gy + 1, tl[2])
        # Bottom track rail
        _fill(im, gx0, 13, gx0 + 7, 14, st[4])

    # Concrete threshold step flush at y=14..15
    _fill(im, 1, 14, 31, 15, co[5])
    _fill(im, 1, 15, 31, 16, co[1])
    return im


def make_sea_door_teak_2x1() -> Image.Image:
    """32x16 carved tropical resort timber double entry with ornate brass studs."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    wd = ramp("wood")
    cd = ramp("cedar")
    yl = ramp("yellow")
    sn = ramp("stone")

    # Heavy overhanging tropical teak lintel beam (y=0..3)
    _fill(im, 0, 0, 32, 1, wd[0])
    _fill(im, 0, 1, 32, 2, cd[5])
    _fill(im, 1, 2, 31, 3, wd[3])
    _fill(im, 1, 3, 31, 4, wd[0])

    # Carved stone side plinths + recessed dark jamb
    _fill(im, 2, 4, 30, 16, wd[0])
    _fill(im, 2, 4, 5, 14, sn[4])
    _fill(im, 2, 4, 3, 14, sn[5])
    _fill(im, 27, 4, 30, 14, sn[3])

    # Double carved teak doors (x=5..15 and x=16..26)
    _fill(im, 5, 4, 27, 14, wd[3])
    # Relief carved inner panels
    for px0 in (6, 17):
        _fill(im, px0, 5, px0 + 9, 13, wd[4])
        _fill(im, px0 + 1, 6, px0 + 8, 9, cd[3])
        _fill(im, px0 + 2, 7, px0 + 7, 8, cd[4])
        _fill(im, px0 + 1, 10, px0 + 8, 12, wd[2])
        _fill(im, px0 + 2, 10, px0 + 7, 11, cd[3])
    # Center seam + ornate brass boss handles
    _fill(im, 15, 4, 17, 14, wd[0])
    _set(im, 14, 9, yl[4]); _set(im, 14, 10, yl[3])
    _set(im, 17, 9, yl[4]); _set(im, 17, 10, yl[3])
    # Corner brass studs
    for sx in (6, 14, 17, 25):
        _set(im, sx, 5, yl[4])

    # Flagstone threshold step flush at y=14..15
    _fill(im, 1, 14, 31, 15, sn[5])
    _fill(im, 1, 15, 31, 16, sn[1])
    return im


def make_sea_door_wood_1x1() -> Image.Image:
    """16x16 single tropical louvered timber alleyway/shophouse door."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    wd = ramp("wood")
    cd = ramp("cedar")
    yl = ramp("yellow")
    sn = ramp("stone")

    # Overhanging drip canopy
    _fill(im, 1, 0, 15, 1, wd[0])
    _fill(im, 1, 1, 15, 2, cd[5])
    _fill(im, 1, 2, 15, 3, wd[1])

    # Frame & timber leaf
    _fill(im, 2, 3, 14, 15, wd[0])
    _fill(im, 3, 3, 13, 14, wd[3])
    # Upper ventilation louver slats (y=4..8)
    for y in (4, 6):
        _fill(im, 4, y, 12, y + 1, cd[4])
        _fill(im, 4, y + 1, 12, y + 2, wd[1])
    # Lower recessed panel (y=9..13)
    _fill(im, 4, 9, 12, 13, wd[4])
    _fill(im, 5, 10, 11, 12, wd[2])
    _set(im, 11, 9, yl[4])  # brass knob

    # Flush bottom threshold
    _fill(im, 1, 14, 15, 15, sn[5])
    _fill(im, 1, 15, 15, 16, sn[1])
    return im


def build_doors() -> list[tuple[str, str, Image.Image]]:
    glass_2x1 = make_door_overlay("steel", "glass", width_tiles=2, style="glass_auto", canopy_ramp="teal")
    return [
        ("sea_door_fivefoot_2x1", "door", make_sea_door_fivefoot_2x1()),
        ("sea_door_shutter_2x1", "door", make_sea_door_shutter_2x1()),
        ("sea_door_teak_2x1", "door", make_sea_door_teak_2x1()),
        ("sea_door_glass_2x1", "door", glass_2x1),
        ("sea_door_wood_1x1", "door", make_sea_door_wood_1x1()),
    ]


# ---------------------------------------------------------------------------
# Bespoke Southeast Asian Awnings, Signs & Props (12 parts)
# ---------------------------------------------------------------------------

def make_sea_tarp_awning(color_ramp: str, trim_ramp: str = "cream") -> Image.Image:
    """32x16 stretched tropical street-market tarp / corrugated shade awning."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    cr = ramp(color_ramp)
    tr = ramp(trim_ramp)
    st = ramp("steel")

    # Top mounting bar against wall
    _fill(im, 1, 3, 31, 4, st[1])
    _fill(im, 1, 4, 31, 5, cr[0])
    # Sloped taut tarp canopy with vertical crease highlights
    for y in range(5, 11):
        for x in range(1, 31):
            crease = (x % 6 == 0)
            if y == 5:
                col = cr[-1]
            elif y >= 9:
                col = cr[1] if crease else cr[2]
            else:
                col = cr[4] if crease else cr[3]
            _set(im, x, y, col)
    # Contrasting stitched front valance edge + metal support brackets
    _fill(im, 1, 11, 31, 12, tr[-2])
    for bx in (2, 15, 29):
        _fill(im, bx, 11, bx + 1, 14, st[2])
    # Crisp cast shadow below awning
    _fill(im, 2, 12, 30, 13, rc("ink", 1))
    return im


def make_sea_sign_market_2x1() -> Image.Image:
    """32x16 vibrant Southeast Asian red-and-gold shophouse/market signboard."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    rd = ramp("red")
    yl = ramp("yellow")
    cr = ramp("cream")

    # Outer border & drop shadow
    _fill(im, 1, 2, 31, 14, rd[0])
    _fill(im, 2, 3, 30, 13, yl[4])   # gilded frame
    _fill(im, 3, 4, 29, 12, rd[3])   # crimson lacquer face
    _fill(im, 3, 4, 29, 5, rd[4])    # top sun glint
    # Ornate corner brackets
    for cx, cy in ((3, 4), (28, 4), (3, 11), (28, 11)):
        _set(im, cx, cy, yl[5])
    # Crisp high-contrast abstract market glyph rhythm (no brand text)
    for gx in (5, 10, 15, 20, 25):
        _fill(im, gx, 6, gx + 3, 10, cr[6])
        _set(im, gx + 1, 7, rd[3])
        _set(im, gx + 1, 9, yl[5])
    # Lower cast shadow edge
    _fill(im, 2, 13, 30, 14, rd[0])
    return im


def make_sea_sign_vert_1x2() -> Image.Image:
    """16x32 vertical Southeast Asian painted/neon blade street sign with wall mounts."""
    im = Image.new("RGBA", (16, 32), TRANSPARENT)
    tl = ramp("teal")
    rd = ramp("red")
    yl = ramp("yellow")
    wh = ramp("white")
    st = ramp("steel")

    # Steel wall-mount struts on left side (y=6 and y=24)
    _fill(im, 0, 6, 4, 8, st[1])
    _fill(im, 0, 6, 4, 7, st[4])
    _fill(im, 0, 24, 4, 26, st[1])
    _fill(im, 0, 24, 4, 25, st[4])

    # Main vertical sign body (x=3..13, y=1..31)
    _fill(im, 3, 1, 14, 31, tl[0])
    _fill(im, 4, 2, 13, 30, tl[3])
    _fill(im, 4, 2, 5, 30, tl[4])
    # Top crimson & gold emblem cap (y=2..7)
    _fill(im, 4, 2, 13, 7, rd[3])
    _fill(im, 5, 3, 12, 6, yl[4])
    _fill(im, 6, 4, 11, 5, rd[2])
    # Vertical crisp glyph blocks (y=9..28)
    for gy in (9, 14, 19, 24):
        _fill(im, 6, gy, 11, gy + 3, wh[6])
        _set(im, 8, gy + 1, tl[3])
        _set(im, 10, gy + 2, yl[5])
    # Gold bottom trim
    _fill(im, 4, 29, 13, 30, yl[4])
    return im


def make_sea_prop_ac_unit() -> Image.Image:
    """16x16 split-system exterior AC condenser unit (ubiquitous in SEA cities)."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    cw = ramp("coolwhite")
    wh = ramp("white")
    st = ramp("steel")

    # Grounded steel mounting feet
    _fill(im, 3, 13, 6, 15, st[1])
    _fill(im, 10, 13, 13, 15, st[1])
    # Main 3/4 rectangular condenser body
    _fill(im, 1, 4, 14, 14, st[1])
    _fill(im, 2, 5, 13, 7, wh[6])   # sunlit top face
    _fill(im, 2, 7, 13, 13, cw[4])  # front cabinet
    # Circular fan shroud on left (x=3..8, y=8..12)
    _fill(im, 4, 8, 8, 12, st[1])
    _fill(im, 3, 9, 9, 11, st[1])
    _set(im, 5, 9, st[3]); _set(im, 6, 10, st[3]); _set(im, 6, 9, st[4])
    # Side intake grille louvers on right (x=10..12)
    for y in (8, 10, 12):
        _fill(im, 10, y, 12, y + 1, st[2])
    # Insulated refrigerant pipe stub on right edge
    _fill(im, 14, 9, 15, 13, st[2])
    _set(im, 14, 9, st[4])
    return im


def make_sea_prop_water_tank() -> Image.Image:
    """16x16 iconic SE Asian rooftop ribbed stainless/blue cylindrical water tank on steel stand."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    st = ramp("steel")
    tl = ramp("tile")
    cw = ramp("coolwhite")

    # Grounded steel support legs & cross-brace (y=11..15)
    _fill(im, 4, 11, 6, 15, st[0])
    _fill(im, 10, 11, 12, 15, st[0])
    _fill(im, 5, 12, 11, 13, st[2])
    # Cylindrical metallic tank body (x=3..12, y=3..12)
    _fill(im, 3, 3, 13, 12, tl[0])
    _fill(im, 4, 4, 12, 11, tl[4])
    # Cylindrical shading: bright left-center specular column, darker right edge
    _fill(im, 5, 4, 7, 11, cw[5])
    _fill(im, 7, 4, 8, 11, tl[5])
    _fill(im, 10, 4, 12, 11, tl[2])
    # Horizontal reinforcing ribs
    _fill(im, 4, 6, 12, 7, tl[1])
    _fill(im, 4, 9, 12, 10, tl[1])
    # Domed top lid + hatch cap (y=1..4)
    _fill(im, 4, 2, 12, 4, tl[0])
    _fill(im, 5, 3, 11, 4, cw[5])
    _fill(im, 6, 1, 10, 3, st[1])
    _fill(im, 7, 2, 9, 3, cw[5])
    return im


def make_sea_prop_palm_planter_1x1() -> Image.Image:
    """16x16 tropical potted palm in terracotta planter (100% 8-connected & grounded)."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    rt = ramp("rooftile")
    sl = ramp("soil")
    fg = ramp("foliage")

    # Terracotta planter pot (grounded y=10..15)
    _fill(im, 4, 10, 12, 12, rt[0])
    _fill(im, 5, 10, 11, 11, rt[5])  # sunlit pot rim
    _fill(im, 5, 11, 11, 15, rt[0])
    _fill(im, 6, 11, 10, 14, rt[3])
    _fill(im, 6, 11, 8, 14, rt[4])   # left highlight
    _fill(im, 5, 14, 11, 15, rt[1])  # grounded base shadow
    # Rich dark soil inside rim
    _fill(im, 6, 9, 10, 10, sl[1])

    # Central palm stem (continuous from soil y=9 up to crown y=5)
    _fill(im, 7, 5, 9, 10, fg[1])
    _set(im, 7, 6, fg[3])
    _set(im, 7, 8, fg[3])

    # Lush arching palm fronds (strictly 8-connected to crown at (7..8, 5..6))
    frond_pixels = [
        # Upper-center plume
        (7, 4, fg[4]), (8, 4, fg[3]), (7, 3, fg[5]), (8, 3, fg[4]), (7, 2, fg[6]), (8, 2, fg[5]), (7, 1, fg[6]),
        # Upper-left arching frond
        (6, 5, fg[4]), (5, 4, fg[5]), (4, 3, fg[6]), (3, 3, fg[6]), (2, 4, fg[5]), (1, 5, fg[3]),
        (5, 5, fg[3]), (4, 4, fg[5]), (3, 4, fg[4]),
        # Lower-left drooping frond
        (6, 6, fg[3]), (5, 6, fg[4]), (4, 6, fg[4]), (3, 7, fg[3]), (2, 8, fg[2]), (4, 7, fg[2]),
        # Upper-right arching frond
        (9, 5, fg[4]), (10, 4, fg[5]), (11, 3, fg[5]), (12, 3, fg[4]), (13, 4, fg[3]), (14, 5, fg[2]),
        (10, 5, fg[3]), (11, 4, fg[4]), (12, 4, fg[3]),
        # Lower-right drooping frond
        (9, 6, fg[3]), (10, 6, fg[3]), (11, 6, fg[3]), (12, 7, fg[2]), (13, 8, fg[1]), (11, 7, fg[2]),
        # Center bright heart highlight
        (6, 4, fg[5]), (9, 4, fg[4]), (7, 5, fg[5]),
    ]
    for fx, fy, col in frond_pixels:
        _set(im, fx, fy, col)
    return im


def make_sea_prop_spire_2x2() -> Image.Image:
    """32x32 bespoke Thai / Southeast Asian tiered golden roof finial (Mondop / Chofah spire)."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    yl = ramp("yellow")
    og = ramp("orange")
    rd = ramp("red")
    cr = ramp("cream")
    wh = ramp("white")

    # 1. Grounded crimson-and-gold stepped temple plinth (y=24..30)
    _fill(im, 4, 24, 28, 31, rd[0])
    _fill(im, 5, 25, 27, 30, rd[2])
    _fill(im, 5, 25, 27, 26, yl[4])  # top gold rim
    _fill(im, 5, 29, 27, 30, cr[4])  # cream stepped base
    # Gold lotus frieze accents along plinth front
    for x in range(7, 25, 3):
        _fill(im, x, 26, x + 2, 29, yl[4])
        _set(im, x, 26, yl[5])

    # 2. Tier 1 wide sweeping golden eaves with upturned chofah wingtips (y=19..24)
    _fill(im, 5, 20, 27, 25, og[0])
    _fill(im, 6, 21, 26, 24, yl[3])
    _fill(im, 7, 20, 25, 22, yl[4])
    _fill(im, 7, 21, 15, 22, yl[5])  # top-left sunlight
    # Upturned chofah horns on left (x=3..5) and right (x=26..28)
    _set(im, 4, 20, og[0]); _set(im, 5, 20, yl[4]); _set(im, 4, 19, yl[5]); _set(im, 3, 18, wh[6])
    _set(im, 4, 21, yl[4]); _set(im, 5, 21, yl[5])
    _set(im, 27, 20, og[0]); _set(im, 26, 20, yl[3]); _set(im, 27, 19, yl[4]); _set(im, 28, 18, yl[5])
    _set(im, 27, 21, yl[3]); _set(im, 26, 21, yl[4])
    # Red recessed tier neck (y=18..20)
    _fill(im, 8, 18, 24, 20, rd[1])
    _fill(im, 10, 18, 22, 20, rd[3])
    for x in (11, 15, 19):
        _set(im, x, 19, yl[4])

    # 3. Tier 2 mid tapering golden roof with upturned tips (y=13..18)
    _fill(im, 8, 14, 24, 18, og[0])
    _fill(im, 9, 15, 23, 17, yl[3])
    _fill(im, 10, 14, 22, 16, yl[4])
    _fill(im, 10, 14, 15, 15, yl[5])
    # Upturned tier-2 wingtips
    _set(im, 7, 14, yl[4]); _set(im, 6, 13, wh[6]); _set(im, 8, 15, yl[5])
    _set(im, 24, 14, yl[3]); _set(im, 25, 13, yl[5]); _set(im, 23, 15, yl[3])
    # Crimson neck
    _fill(im, 11, 12, 21, 14, rd[2])
    _fill(im, 12, 12, 20, 13, yl[3])

    # 4. Tier 3 lotus crown (y=9..12)
    _fill(im, 11, 9, 21, 12, og[0])
    _fill(im, 12, 10, 20, 11, yl[4])
    _fill(im, 12, 9, 16, 10, yl[5])
    _set(im, 10, 9, yl[5]); _set(im, 21, 9, yl[4])

    # 5. Continuous tapering golden chatra needle spire (y=1..9, 100% 8-connected!)
    _fill(im, 13, 7, 19, 9, yl[3])
    _fill(im, 13, 7, 16, 9, yl[5])
    _fill(im, 14, 5, 18, 7, og[1])
    _fill(im, 14, 5, 17, 7, yl[4])
    _set(im, 14, 5, wh[6])
    _fill(im, 15, 1, 17, 5, yl[4])
    _set(im, 15, 1, wh[6])
    _set(im, 15, 2, wh[6])
    _set(im, 15, 3, yl[5])
    _set(im, 16, 4, og[2])
    return im


def make_sea_prop_solar_2x1() -> Image.Image:
    """32x16 tropical rooftop solar thermal water-heater + PV rack."""
    im = make_rooftop_prop("solar", "steel", "concrete")
    cw = ramp("coolwhite")
    st = ramp("steel")
    # Add iconic horizontal cylindrical stainless thermal header tank along top edge (y=1..5)
    _fill(im, 4, 1, 28, 5, st[0])
    _fill(im, 5, 2, 27, 4, cw[4])
    _fill(im, 5, 2, 27, 3, cw[5])  # top specular bar
    _fill(im, 5, 2, 7, 4, st[3])   # left end cap
    _fill(im, 25, 2, 27, 4, st[2]) # right end cap
    return im


def make_sea_prop_penthouse_2x2() -> Image.Image:
    """32x32 tropical concrete stair-head penthouse with sun visor & green louver vents."""
    im = make_rooftop_prop("penthouse_2x2", "concrete", "cream")
    tl = ramp("teal")
    wh = ramp("white")
    co = ramp("concrete")
    # Tropical teal sun-visor over penthouse access door (x=10..22, y=17..19)
    _fill(im, 10, 17, 22, 18, wh[6])
    _fill(im, 10, 18, 22, 19, tl[3])
    _fill(im, 10, 19, 22, 20, tl[0])
    # Replace side glass slots with tropical green/teal louver vents
    for vx in (5, 23):
        _fill(im, vx, 20, vx + 4, 24, tl[0])
        _fill(im, vx + 1, 21, vx + 3, 22, tl[4])
        _fill(im, vx + 1, 23, vx + 3, 24, tl[3])
    # Crisp roof drain rim highlight
    _fill(im, 3, 4, 29, 5, wh[6])
    _fill(im, 3, 4, 4, 15, wh[5])
    _fill(im, 28, 15, 29, 29, co[1])
    return im


def build_awnings_signs_props() -> list[tuple[str, str, Image.Image]]:
    return [
        ("sea_awning_tarp_blue_2x1", "awning", make_sea_tarp_awning("blue", "white")),
        ("sea_awning_tarp_orange_2x1", "awning", make_sea_tarp_awning("orange", "cream")),
        ("sea_awning_striped_2x1", "awning", make_awning_overlay("green", "white", width_tiles=2, striped=True)),
        ("sea_sign_market_2x1", "sign", make_sea_sign_market_2x1()),
        ("sea_sign_vert_1x2", "sign", make_sea_sign_vert_1x2()),
        ("sea_prop_ac_unit", "prop", make_sea_prop_ac_unit()),
        ("sea_prop_water_tank", "prop", make_sea_prop_water_tank()),
        ("sea_prop_palm_planter_1x1", "prop", make_sea_prop_palm_planter_1x1()),
        ("sea_prop_spire_2x2", "prop", make_sea_prop_spire_2x2()),
        ("sea_prop_sat_dish", "prop", make_rooftop_prop("sat_dish", "steel", "coolwhite")),
        ("sea_prop_solar_2x1", "prop", make_sea_prop_solar_2x1()),
        ("sea_prop_penthouse_2x2", "prop", make_sea_prop_penthouse_2x2()),
    ]


# ---------------------------------------------------------------------------
# Main Runner
# ---------------------------------------------------------------------------

def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    # Remove any stale sea_*.png to keep the directory strictly reproducible
    for stale in OUT_DIR.glob("*.png"):
        stale.unlink()

    all_parts: list[tuple[str, str, Image.Image]] = []
    all_parts.extend(build_decks())
    all_parts.extend(build_roofs())
    all_parts.extend(build_walls())
    all_parts.extend(build_windows())
    all_parts.extend(build_doors())
    all_parts.extend(build_awnings_signs_props())

    seen: set[str] = set()
    index_entries: list[dict[str, Any]] = []
    families: dict[str, list[str]] = {
        "deck": [],
        "roof": [],
        "wall": [],
        "window": [],
        "door": [],
        "awning": [],
        "sign": [],
        "prop": [],
    }

    # Helper instance to record exact inferred ModernPartLibrary role
    role_helper = ModernPartLibrary(regions=[])

    for pid, cat, im in all_parts:
        assert pid.startswith("sea_"), f"Part ID must start with sea_: {pid}"
        assert pid not in seen, f"Duplicate part ID: {pid}"
        seen.add(pid)
        out_path = OUT_DIR / f"{pid}.png"
        info = verify_modern_part(im, out_path.name)
        save_modern_part(im, out_path, check_dark0=True)
        role = role_helper._infer_role(pid)
        families.setdefault(cat, []).append(pid)
        index_entries.append({
            "id": pid,
            "file": out_path.name,
            "category": cat,
            "role": role,
            "w": info["w"],
            "h": info["h"],
            "opaquePx": info["opaquePx"],
            "dark0Ratio": info["dark0Ratio"],
        })

    index_doc = {
        "region": "sea",
        "nameKo": "동남아",
        "nameEn": "Southeast Asia",
        "count": len(index_entries),
        "palette": "harness/building-gen/palettes/fable-city.json",
        "countsByCategory": {k: len(v) for k, v in families.items()},
        "families": families,
        "parts": index_entries,
    }
    index_path = OUT_DIR / "parts_index.json"
    index_path.write_text(json.dumps(index_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(
        f"[shared_sea] OK: {len(index_entries)} verified parts written to {OUT_DIR} "
        f"({', '.join(f'{k}={len(v)}' for k, v in families.items())})"
    )


if __name__ == "__main__":
    main()
