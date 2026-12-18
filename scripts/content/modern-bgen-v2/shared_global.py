"""Build the MENA & Global Civic/Infrastructure (`global`) 16px modular part library.

Generates all verified `gl_*` 16px modular PNG parts into:
  tiledata/modern-city/global2000/shared_parts/global/
plus `parts_index.json` and a visual 4x preview sheet `preview_sheet.png` (excluded from parts_index).

Guarantees:
- Locked `fable-city.json` palette (pv=0)
- Strict binary alpha (av=0)
- Zero pure #000000 pixels
- Low dark0 ratio (<= 0.32)
- Grounded 8-connected components for all rooftop props & badges
"""
from __future__ import annotations

import json
import math
from collections import deque
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw

from building_gen.modern2000_lib import (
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
    make_sign_overlay,
    make_sloped_roof_set,
    make_wall_set,
    make_window_overlay,
)

OUT_DIR = SHARED_PARTS_ROOT / "global"


# ---------------------------------------------------------------------------
# Connectivity check for props/signs/overlays
# ---------------------------------------------------------------------------

def _assert_single_component(im: Image.Image, label: str) -> None:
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
                    if ny < 0 or ny >= h:
                        continue
                    for dx in (-1, 0, 1):
                        nx = x + dx
                        if 0 <= nx < w and mask[ny, nx] and not visited[ny, nx]:
                            visited[ny, nx] = True
                            q.append((ny, nx))
    assert comps == 1, f"{label}: expected 1 8-connected component, got {comps}"


# ---------------------------------------------------------------------------
# Enhanced Regional Roof Decks & Sloped Roofs
# ---------------------------------------------------------------------------

def build_deck_sand() -> dict[str, Image.Image]:
    """Middle Eastern / North African cream & kinari limestone terrace deck (9-slice)."""
    tiles = make_parapet_deck_9slice(
        "cream", "kinari", deck_style="tile", parapet_thick=3, trim_ramp="cream",
    )
    # Add warm carved sandstone merlon accents along south parapet coping
    for key in ("s", "sw", "se"):
        im = tiles[key]
        x0 = 3 if key == "sw" else 0
        x1 = 13 if key == "se" else 16
        for x in range(x0, x1):
            if x % 4 == 1:
                _set(im, x, 12, rc("cream", 6))
                _set(im, x, 13, rc("kinari", 4))
            elif x % 4 == 3:
                _set(im, x, 13, rc("kinari", 2))
    # Subtle recessed sandstone courtyard drain/access square on cB
    cb = tiles["cB"]
    _fill(cb, 5, 5, 11, 11, rc("cream", 1))
    _fill(cb, 6, 6, 10, 10, rc("cream", 3))
    _fill(cb, 7, 7, 9, 9, rc("kinari", 1))
    _set(cb, 6, 6, rc("cream", 5))
    return tiles


def build_deck_conc() -> dict[str, Image.Image]:
    """Universal civic/hospital/mall concrete roof deck with steel parapet flashing."""
    tiles = make_parapet_deck_9slice(
        "concrete", "steel", deck_style="concrete", parapet_thick=3, trim_ramp="coolwhite",
    )
    # Crisp expansion seam + roof hatch accent on cB
    cb = tiles["cB"]
    _fill(cb, 4, 4, 12, 12, rc("steel", 1))
    _fill(cb, 5, 5, 11, 11, rc("steel", 4))
    _fill(cb, 5, 5, 11, 6, rc("coolwhite", 5))
    _fill(cb, 6, 7, 10, 10, rc("concrete", 4))
    _set(cb, 9, 8, rc("steel", 1))
    return tiles


def build_deck_steel() -> dict[str, Image.Image]:
    """Airport / stadium / industrial standing-seam steel & coolwhite deck."""
    tiles = make_parapet_deck_9slice(
        "steel", "coolwhite", deck_style="metal", parapet_thick=3, trim_ramp="white",
    )
    # Riveted inspection plate on cB
    cb = tiles["cB"]
    _fill(cb, 4, 5, 12, 11, rc("steel", 2))
    _fill(cb, 5, 6, 11, 10, rc("steel", 5))
    for rx, ry in ((5, 6), (10, 6), (5, 9), (10, 9)):
        _set(cb, rx, ry, rc("coolwhite", 5))
    return tiles


def build_roof_steel() -> dict[str, Image.Image]:
    """Corrugated steel/coolwhite industrial & transit 3/4 sloped roof."""
    tiles = make_sloped_roof_set("steel", "coolwhite", pattern="corrugated")
    # Translucent clerestory/corrugated rib highlight on slope_mB
    mb = tiles["slope_mB"]
    _fill(mb, 3, 4, 13, 12, rc("steel", 1))
    _fill(mb, 4, 5, 12, 11, rc("glass", 4))
    _fill(mb, 4, 5, 12, 6, rc("glass", 6))
    for x in (6, 9):
        _fill(mb, x, 5, x + 1, 11, rc("coolwhite", 4))
    return tiles


def build_roof_teal() -> dict[str, Image.Image]:
    """Istanbul / Central Asian oxidized copper-teal civic 3/4 sloped roof with cream ridge."""
    tiles = make_sloped_roof_set("teal", "cream", pattern="mansard")
    # Bright patina specular seam variation on slope_mB & ornamental cream trim dots on eaves
    mb = tiles["slope_mB"]
    for y in (3, 10):
        _fill(mb, 0, y, 16, y + 1, rc("teal", 1))
        for x in range(1, 16, 6):
            _set(mb, x, y + 1, rc("teal", 5))
    for key in ("eave_l", "eave_m", "eave_r"):
        im = tiles[key]
        x0 = 3 if key == "eave_l" else 0
        x1 = 13 if key == "eave_r" else 16
        for x in range(x0, x1, 3):
            _set(im, x, 13, rc("cream", 5))
    return tiles


def build_roof_terra() -> dict[str, Image.Image]:
    """Anatolian / Levantine terracotta clay barrel-tile 3/4 sloped roof with cream ridge."""
    return make_sloped_roof_set("rooftile", "cream", pattern="terracotta")


# ---------------------------------------------------------------------------
# Enhanced Regional Wall Sets (l, mA, mB, r, gf_l, gf_m, gf_r)
# ---------------------------------------------------------------------------

def build_wall_sandstone() -> dict[str, Image.Image]:
    """Middle Eastern kinari/cream desert sandstone ashlar with carved cornice & stone plinth."""
    tiles = make_wall_set("kinari", "cream", texture="stone_ashlar", plinth_ramp="stone")
    # Carved geometric dentil cornice along y=1..2 on all upper & ground walls
    for key, im in tiles.items():
        x0 = 2 if key.endswith("_l") or key == "l" else 0
        x1 = 14 if key.endswith("_r") or key == "r" else 16
        for x in range(x0, x1):
            if x % 3 == 0:
                _set(im, x, 1, rc("cream", 1))
                _set(im, x, 2, rc("cream", 6))
            elif x % 3 == 1:
                _set(im, x, 1, rc("cream", 5))
                _set(im, x, 2, rc("kinari", 2))
    # Subtle blind decorative niche carving on mB
    mb = tiles["mB"]
    _fill(mb, 5, 5, 11, 12, rc("kinari", 1))
    _fill(mb, 6, 6, 10, 11, rc("cream", 3))
    _fill(mb, 7, 5, 9, 6, rc("cream", 5))
    _fill(mb, 6, 11, 10, 12, rc("cream", 5))
    return tiles


def build_wall_glass_dubai() -> dict[str, Image.Image]:
    """Dubai / Gulf super-tall silver-blue glass & teal spandrel curtain wall."""
    tiles = make_wall_set("glass", "teal", texture="curtain_glass", plinth_ramp="steel")
    for key, im in tiles.items():
        is_gf = key.startswith("gf_")
        is_l = key in ("l", "gf_l")
        is_r = key in ("r", "gf_r")
        if not is_gf:
            # Crisp silver-coolwhite vertical fins + teal metallic spandrel header
            _fill(im, 0, 0, 16, 2, rc("teal", 2))
            _fill(im, 0, 1, 16, 2, rc("teal", 4))
            _fill(im, 0, 14, 16, 16, rc("teal", 1))
            _fill(im, 0, 14, 16, 15, rc("coolwhite", 4))
            for fx in (0, 8):
                _fill(im, fx, 0, fx + 1, 16, rc("coolwhite", 4))
                if fx + 1 < 16:
                    _fill(im, fx + 1, 2, fx + 2, 14, rc("glass", 1))
            # Diagonal Gulf sky glint
            if key == "mB":
                for k in range(5):
                    _set(im, 3 + k, 11 - k, rc("glass", 6))
                    _set(im, 10 + k, 9 - k, rc("glass", 6))
            else:
                for k in range(4):
                    _set(im, 3 + k, 10 - k, rc("glass", 5))
                    _set(im, 10 + k, 8 - k, rc("glass", 6))
        else:
            # Ground-floor tall polished steel/coolwhite lobby colonnade over dark glass
            _fill(im, 0, 0, 16, 2, rc("coolwhite", 5))
            _fill(im, 0, 2, 16, 12, rc("glass", 1))
            for gx in (2, 3, 10, 11):
                _fill(im, gx, 3, gx + 1, 11, rc("glass", 3))
            _set(im, 3, 5, rc("glass", 5))
            _set(im, 11, 5, rc("glass", 5))
            # Sleek vertical lobby piers
            _fill(im, 0, 2, 2, 15, rc("coolwhite", 4))
            _fill(im, 7, 2, 9, 15, rc("coolwhite", 4))
            _fill(im, 8, 2, 9, 15, rc("steel", 3))
            _fill(im, 14, 2, 16, 15, rc("steel", 3))
            # Polished granite plinth
            _fill(im, 0, 12, 16, 13, rc("coolwhite", 5))
            _fill(im, 0, 13, 16, 15, rc("steel", 2))
            _fill(im, 0, 15, 16, 16, rc("steel", 0))
        if is_l:
            _fill(im, 0, 0, 1, 16, rc("teal", 0))
            _fill(im, 1, 0, 2, 16, rc("coolwhite", 5))
        elif is_r:
            _fill(im, 14, 0, 15, 16, rc("teal", 1))
            _fill(im, 15, 0, 16, 16, rc("teal", 0))
    return tiles


def build_wall_civic_white() -> dict[str, Image.Image]:
    """Hospital / airport / university / courthouse architectural white precast & steel wall."""
    tiles = make_wall_set("coolwhite", "steel", texture="concrete_panel", plinth_ramp="concrete")
    # Crisp clean architectural reveal & metallic drip trim
    for key, im in tiles.items():
        if not key.startswith("gf_"):
            _fill(im, 0, 0, 16, 1, rc("white", 6))
            _fill(im, 0, 1, 16, 2, rc("steel", 4))
            _fill(im, 0, 15, 16, 16, rc("steel", 2))
        if key == "mB":
            # Subtle brushed aluminum vertical accent strip
            _fill(im, 7, 2, 9, 14, rc("coolwhite", 2))
            _fill(im, 7, 2, 8, 14, rc("white", 5))
        if key == "l" or key == "gf_l":
            _fill(im, 0, 0, 1, 16, rc("steel", 1))
            _fill(im, 1, 0, 2, 16, rc("white", 6))
        elif key == "r" or key == "gf_r":
            _fill(im, 14, 0, 15, 16, rc("coolwhite", 1))
            _fill(im, 15, 0, 16, 16, rc("steel", 1))
    return tiles


def build_wall_panelka() -> dict[str, Image.Image]:
    """Eastern European / Central Asian Soviet-era precast concrete panelka wall."""
    tiles = make_wall_set("concrete", "pavement", texture="concrete_panel", plinth_ramp="asphalt")
    for key, im in tiles.items():
        is_gf = key.startswith("gf_")
        # Pronounced precast panel grout joints & weathered rainwater streaks
        _fill(im, 0, 0, 16, 1, rc("pavement", 2))
        _fill(im, 0, 1, 16, 2, rc("concrete", 5))
        _fill(im, 0, 14, 16, 15, rc("concrete", 2))
        _fill(im, 0, 15, 16, 16, rc("pavement", 1))
        if not is_gf:
            _fill(im, 7, 1, 8, 15, rc("pavement", 2))
            _fill(im, 8, 1, 9, 15, rc("concrete", 5))
            # Subtle weathered speckles
            for sx, sy in ((3, 4), (11, 6), (5, 10), (13, 12)):
                _set(im, sx, sy, rc("concrete", 2))
            if key == "mB":
                # Small concrete vent block / utility joint plate
                _fill(im, 10, 5, 14, 9, rc("pavement", 2))
                _fill(im, 11, 6, 13, 8, rc("asphalt", 2))
                _set(im, 11, 6, rc("concrete", 5))
        else:
            # Ground-floor dark Soviet basement foundation with recessed cellar vent slits
            _fill(im, 0, 10, 16, 11, rc("concrete", 5))
            _fill(im, 0, 11, 16, 15, rc("pavement", 2))
            _fill(im, 0, 15, 16, 16, rc("asphalt", 0))
            if key == "gf_m":
                _fill(im, 4, 12, 12, 14, rc("asphalt", 0))
                for vx in (5, 7, 9, 11):
                    _set(im, vx, 12, rc("steel", 3))
        if key in ("l", "gf_l"):
            _fill(im, 0, 0, 1, 16, rc("pavement", 0))
            _fill(im, 1, 0, 2, 16, rc("concrete", 5))
        elif key in ("r", "gf_r"):
            _fill(im, 14, 0, 15, 16, rc("pavement", 1))
            _fill(im, 15, 0, 16, 16, rc("pavement", 0))
    return tiles


def build_wall_industrial() -> dict[str, Image.Image]:
    """Corrugated steel factory / warehouse / power plant wall with concrete crash plinth."""
    tiles = make_wall_set("steel", "asphalt", texture="corrugated", plinth_ramp="concrete")
    for key, im in tiles.items():
        is_gf = key.startswith("gf_")
        # Horizontal steel structural girt band + rivets
        _fill(im, 0, 0, 16, 1, rc("steel", 5))
        _fill(im, 0, 1, 16, 2, rc("steel", 1))
        if not is_gf:
            _fill(im, 0, 8, 16, 9, rc("steel", 2))
            for rx in (2, 7, 12):
                _set(im, rx, 8, rc("coolwhite", 4))
            if key == "mB":
                # Small galvanized exhaust louver vent
                _fill(im, 4, 3, 12, 8, rc("steel", 0))
                _fill(im, 5, 4, 11, 7, rc("asphalt", 2))
                for vy in (4, 6):
                    _fill(im, 5, vy, 11, vy + 1, rc("steel", 4))
        else:
            # Thick reinforced concrete crash-curb plinth + subtle hazard corner tick
            _fill(im, 0, 10, 16, 11, rc("concrete", 5))
            _fill(im, 0, 11, 16, 15, rc("concrete", 3))
            _fill(im, 0, 14, 16, 15, rc("concrete", 1))
            _fill(im, 0, 15, 16, 16, rc("asphalt", 0))
            if key == "gf_l":
                _fill(im, 2, 11, 4, 14, rc("yellow", 3))
                _set(im, 2, 12, rc("asphalt", 1))
                _set(im, 3, 13, rc("asphalt", 1))
            elif key == "gf_r":
                _fill(im, 12, 11, 14, 14, rc("yellow", 3))
                _set(im, 12, 12, rc("asphalt", 1))
                _set(im, 13, 13, rc("asphalt", 1))
        if key in ("l", "gf_l"):
            _fill(im, 0, 0, 1, 16, rc("asphalt", 0))
            _fill(im, 1, 0, 2, 16, rc("steel", 5))
        elif key in ("r", "gf_r"):
            _fill(im, 14, 0, 15, 16, rc("steel", 1))
            _fill(im, 15, 0, 16, 16, rc("asphalt", 0))
    return tiles


# ---------------------------------------------------------------------------
# Bespoke Windows
# ---------------------------------------------------------------------------

def make_win_mashrabiya() -> Image.Image:
    """16x16 ornate Middle Eastern carved cedar mashrabiya projecting lattice window."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    # Top overhanging carved wooden hood (3/4 top face + fascia)
    _fill(im, 1, 1, 15, 2, rc("wood", 0))
    _fill(im, 2, 2, 14, 3, rc("cedar", 5))
    _fill(im, 2, 3, 14, 4, rc("cedar", 3))
    # Main projecting wooden oriel box
    _fill(im, 2, 4, 14, 13, rc("wood", 0))
    _fill(im, 3, 4, 13, 12, rc("cedar", 2))
    # Dark interior recess behind geometric diamond fretwork
    _fill(im, 4, 5, 12, 11, rc("wood", 1))
    # Crisp geometric mashrabiya lattice diamond grid + warm interior glints
    for y in range(5, 11):
        for x in range(4, 12):
            if (x + y) % 2 == 0:
                _set(im, x, y, rc("cedar", 4))
            elif (x, y) in ((6, 7), (9, 7), (7, 9)):
                _set(im, x, y, rc("yellow", 3))
    # Center vertical cedar muntin & small decorative arch top
    _fill(im, 7, 5, 9, 11, rc("cedar", 3))
    _set(im, 7, 5, rc("cedar", 5))
    _set(im, 8, 5, rc("cedar", 5))
    # Bottom sill + stepped corbel brackets (3/4 projection depth)
    _fill(im, 2, 12, 14, 13, rc("cedar", 5))
    _fill(im, 2, 13, 14, 14, rc("wood", 0))
    _fill(im, 3, 14, 6, 15, rc("wood", 2))
    _fill(im, 10, 14, 13, 15, rc("wood", 2))
    _set(im, 4, 14, rc("cedar", 4))
    _set(im, 11, 14, rc("cedar", 4))
    return im


def make_win_arched_mena() -> Image.Image:
    """16x16 Middle Eastern / Levantine pointed arch limestone-framed window."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    # Carved limestone surround with pointed arch silhouette
    _fill(im, 3, 3, 13, 13, rc("kinari", 0))
    _fill(im, 4, 2, 12, 3, rc("kinari", 0))
    _fill(im, 6, 1, 10, 2, rc("kinari", 0))
    # Voussoir stone highlight border
    _fill(im, 4, 3, 12, 12, rc("cream", 5))
    _fill(im, 5, 2, 11, 3, rc("cream", 6))
    _fill(im, 7, 2, 9, 3, rc("rooftile", 4))  # decorative keystone accent
    # Recessed dark-teal/blue glass inside pointed arch
    _fill(im, 5, 4, 11, 12, rc("glass", 2))
    _fill(im, 6, 3, 10, 4, rc("glass", 1))
    _fill(im, 5, 4, 11, 6, rc("glass", 1))
    # Slender central stone colonnette & diagonal reflection
    _fill(im, 7, 4, 9, 12, rc("cream", 4))
    _set(im, 7, 4, rc("cream", 6))
    _set(im, 5, 9, rc("glass", 5))
    _set(im, 6, 8, rc("glass", 5))
    _set(im, 9, 7, rc("glass", 5))
    # Carved sill & underside shadow
    _fill(im, 2, 12, 14, 13, rc("cream", 6))
    _fill(im, 2, 13, 14, 14, rc("kinari", 1))
    return im


def make_win_factory_2x1() -> Image.Image:
    """32x16 wide industrial steel-mullion multi-pane factory / powerhouse window."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    # Heavy dark industrial steel outer surround
    _fill(im, 1, 1, 31, 14, rc("steel", 0))
    _fill(im, 2, 2, 30, 13, rc("steel", 2))
    # Glazed interior field
    _fill(im, 3, 3, 29, 12, rc("glass", 2))
    _fill(im, 3, 3, 29, 5, rc("glass", 1))
    # Diagonal cool skylight streaks across panes
    for bx in (4, 11, 18, 25):
        _set(im, bx, 10, rc("glass", 5))
        _set(im, bx + 1, 9, rc("glass", 5))
        _set(im, bx + 2, 6, rc("glass", 4))
    # 4-bay vertical steel mullions + 2-row horizontal transom bar
    for mx in (9, 15, 22):
        _fill(im, mx, 2, mx + 2, 13, rc("steel", 1))
        _fill(im, mx, 2, mx + 1, 13, rc("steel", 4))
    _fill(im, 2, 7, 30, 8, rc("steel", 4))
    _fill(im, 2, 8, 30, 9, rc("steel", 1))
    # Concrete sloped sill + cast shadow
    _fill(im, 1, 13, 31, 14, rc("concrete", 5))
    _fill(im, 1, 14, 31, 15, rc("steel", 1))
    return im


# ---------------------------------------------------------------------------
# Bespoke Doors (flush ground-floor entrances reaching y=15)
# ---------------------------------------------------------------------------

def make_door_terminal_2x1() -> Image.Image:
    """32x16 wide glass airport / hospital / mall atrium entrance with cantilevered canopy."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    # Wide cantilevered brushed aluminum canopy across top
    _fill(im, 0, 0, 32, 1, rc("steel", 0))
    _fill(im, 0, 1, 32, 3, rc("coolwhite", 5))
    _fill(im, 0, 2, 32, 3, rc("coolwhite", 3))
    _fill(im, 0, 3, 32, 4, rc("steel", 1))
    # Subtle glowing teal sensor bar centered under canopy
    _fill(im, 13, 3, 19, 4, rc("teal", 4))
    # Outer anodized aluminum portal frame
    _fill(im, 2, 4, 30, 16, rc("steel", 0))
    _fill(im, 3, 4, 29, 15, rc("coolwhite", 4))
    # Double sliding automatic glass doors + side sidelights
    _fill(im, 4, 4, 28, 14, rc("glass", 2))
    _fill(im, 4, 4, 28, 6, rc("glass", 1))
    # Diagonal lobby glass reflections
    for k in range(6):
        _set(im, 6 + k, 12 - k, rc("glass", 5))
        _set(im, 7 + k, 12 - k, rc("glass", 6))
        _set(im, 18 + k, 12 - k, rc("glass", 5))
        _set(im, 19 + k, 12 - k, rc("glass", 6))
    # Center sliding seam + flanking aluminum stiles
    _fill(im, 9, 4, 10, 14, rc("coolwhite", 4))
    _fill(im, 15, 4, 17, 14, rc("steel", 2))
    _fill(im, 16, 4, 17, 14, rc("coolwhite", 5))
    _fill(im, 22, 4, 23, 14, rc("coolwhite", 4))
    # Horizontal stainless push-bars
    _fill(im, 11, 9, 15, 10, rc("white", 6))
    _fill(im, 17, 9, 21, 10, rc("white", 6))
    # Flush stone entrance threshold mat at y=14..15
    _fill(im, 1, 14, 31, 15, rc("coolwhite", 5))
    _fill(im, 1, 15, 31, 16, rc("steel", 1))
    return im


def make_door_souq_2x1() -> Image.Image:
    """32x16 arched Middle Eastern bazaar / souq portal with ablaq stone voussoirs & cedar doors."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    # Sandstone portal surround with decorative cornice
    _fill(im, 1, 0, 31, 1, rc("kinari", 0))
    _fill(im, 1, 1, 31, 3, rc("cream", 5))
    _fill(im, 2, 2, 30, 15, rc("kinari", 3))
    _fill(im, 2, 2, 3, 15, rc("kinari", 0))
    _fill(im, 29, 2, 30, 15, rc("kinari", 0))
    # Teal tile spandrel mosaics in upper left/right corners
    _fill(im, 4, 3, 8, 6, rc("teal", 3))
    _set(im, 5, 4, rc("teal", 5))
    _fill(im, 24, 3, 28, 6, rc("teal", 3))
    _set(im, 26, 4, rc("teal", 5))
    # Alternating ablaq arch stones (cream & warm terracotta)
    arch_pts = [
        (5, 7), (6, 6), (7, 5), (8, 4), (10, 3), (12, 3), (14, 2), (16, 2),
        (18, 2), (20, 3), (22, 3), (24, 4), (25, 5), (26, 6), (27, 7),
    ]
    for idx, (ax, ay) in enumerate(arch_pts):
        col = rc("cream", 6) if idx % 2 == 0 else rc("rooftile", 4)
        _fill(im, ax - 1, ay, ax + 1, ay + 2, col)
    # Recessed heavy studded cedar double doors under arch
    _fill(im, 6, 6, 26, 14, rc("wood", 0))
    _fill(im, 7, 6, 25, 14, rc("wood", 4))
    _fill(im, 9, 4, 23, 6, rc("wood", 3))
    _fill(im, 12, 3, 20, 4, rc("wood", 2))
    # Vertical planks & central seam
    for px in (10, 13, 19, 22):
        _fill(im, px, 5, px + 1, 14, rc("wood", 2))
    _fill(im, 15, 3, 17, 14, rc("wood", 0))
    # Decorative brass studs & ring handles
    for sx in (8, 12, 20, 24):
        _set(im, sx, 7, rc("yellow", 4))
        _set(im, sx, 12, rc("yellow", 4))
    _set(im, 14, 10, rc("yellow", 5))
    _set(im, 17, 10, rc("yellow", 5))
    # Limestone step threshold flush to y=15
    _fill(im, 1, 14, 31, 15, rc("cream", 6))
    _fill(im, 1, 15, 31, 16, rc("kinari", 0))
    return im


def make_door_loading_2x1() -> Image.Image:
    """32x16 industrial roll-up freight bay / warehouse loading dock door."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    # Industrial steel rain hood across top + orange dock beacon
    _fill(im, 0, 0, 32, 1, rc("asphalt", 0))
    _fill(im, 0, 1, 32, 3, rc("steel", 3))
    _fill(im, 1, 1, 31, 2, rc("steel", 5))
    _fill(im, 0, 3, 32, 4, rc("asphalt", 0))
    _fill(im, 27, 1, 29, 3, rc("orange", 4))
    _set(im, 27, 1, rc("yellow", 5))
    # Heavy frame jambs with yellow/asphalt diagonal hazard stripes
    _fill(im, 1, 4, 31, 16, rc("asphalt", 0))
    for y in range(4, 14):
        c_l = rc("yellow", 4) if (y // 2) % 2 == 0 else rc("asphalt", 1)
        c_r = rc("yellow", 4) if ((y + 1) // 2) % 2 == 0 else rc("asphalt", 1)
        _fill(im, 2, y, 4, y + 1, c_l)
        _fill(im, 28, y, 30, y + 1, c_r)
    # Corrugated horizontal steel roll-up shutter slats
    _fill(im, 4, 4, 28, 14, rc("steel", 4))
    for y in range(4, 14, 2):
        _fill(im, 4, y, 28, y + 1, rc("steel", 5))
        _fill(im, 4, y + 1, 28, y + 2, rc("steel", 2))
    # Bottom heavy rubber seal + recessed handle bar
    _fill(im, 13, 11, 19, 13, rc("asphalt", 1))
    _fill(im, 14, 12, 18, 13, rc("steel", 5))
    _fill(im, 4, 13, 28, 14, rc("asphalt", 1))
    # Concrete loading apron flush at y=14..15
    _fill(im, 1, 14, 31, 15, rc("concrete", 4))
    _fill(im, 1, 15, 31, 16, rc("asphalt", 0))
    return im


def make_door_civic_2x1() -> Image.Image:
    """32x16 monumental stone & glass courthouse / university / embassy entrance."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    # Classical-modern coolwhite entablature lintel
    _fill(im, 0, 0, 32, 1, rc("steel", 1))
    _fill(im, 0, 1, 32, 3, rc("white", 6))
    _fill(im, 1, 3, 31, 4, rc("coolwhite", 2))
    # Flanking fluted stone pilasters
    _fill(im, 1, 4, 6, 14, rc("coolwhite", 4))
    _fill(im, 1, 4, 2, 14, rc("steel", 1))
    _fill(im, 3, 4, 4, 14, rc("white", 6))
    _fill(im, 5, 4, 6, 14, rc("coolwhite", 1))
    _fill(im, 26, 4, 31, 14, rc("coolwhite", 4))
    _fill(im, 26, 4, 27, 14, rc("coolwhite", 1))
    _fill(im, 28, 4, 29, 14, rc("white", 6))
    _fill(im, 30, 4, 31, 14, rc("steel", 1))
    # Recessed monumental dark bronze & glass double doors
    _fill(im, 6, 4, 26, 14, rc("steel", 0))
    _fill(im, 7, 4, 25, 6, rc("glass", 3))  # transom bar
    _fill(im, 7, 6, 25, 7, rc("cedar", 4))  # bronze transom beam
    _fill(im, 7, 7, 25, 14, rc("glass", 1))
    # Bronze door frames & glazing panels
    _fill(im, 8, 7, 14, 13, rc("glass", 2))
    _fill(im, 18, 7, 24, 13, rc("glass", 2))
    _fill(im, 15, 7, 17, 14, rc("cedar", 3))
    _set(im, 14, 10, rc("yellow", 4))
    _set(im, 17, 10, rc("yellow", 4))
    _set(im, 9, 9, rc("glass", 5)); _set(im, 10, 8, rc("glass", 5))
    _set(im, 19, 9, rc("glass", 5)); _set(im, 20, 8, rc("glass", 5))
    # Broad stepped pale stone threshold flush at y=13..15
    _fill(im, 1, 13, 31, 14, rc("white", 6))
    _fill(im, 0, 14, 32, 15, rc("coolwhite", 4))
    _fill(im, 0, 15, 32, 16, rc("steel", 1))
    return im


def make_door_apt_1x1() -> Image.Image:
    """16x16 modern apartment / panelka steel & glass entry door with intercom."""
    im = make_door_overlay(
        "steel", "concrete", width_tiles=1, style="steel_apt", canopy_ramp="coolwhite",
    )
    # Small intercom / keypad box beside jamb (grounded onto frame)
    _fill(im, 13, 8, 15, 11, rc("steel", 1))
    _set(im, 14, 9, rc("yellow", 4))
    return im


# ---------------------------------------------------------------------------
# Bespoke Signs & Rooftop Props
# ---------------------------------------------------------------------------

def make_sign_civic_2x1() -> Image.Image:
    """32x16 institutional navy & steel civic fascia plaque with emblem bar."""
    im = make_sign_overlay("navy", "white", width_tiles=2, height_tiles=1, vertical=False)
    # Brushed steel outer bevel rim + golden civic crest square on left
    _fill(im, 1, 3, 31, 4, rc("steel", 1))
    _fill(im, 1, 12, 31, 13, rc("steel", 1))
    _fill(im, 2, 4, 30, 5, rc("steel", 5))
    _fill(im, 3, 5, 8, 11, rc("yellow", 3))
    _fill(im, 4, 6, 7, 10, rc("yellow", 5))
    _set(im, 5, 8, rc("navy", 2))
    # Clean crisp lettering lines to right of crest
    _fill(im, 9, 5, 29, 11, rc("navy", 2))
    for lx in (10, 14, 18, 22, 26):
        _fill(im, lx, 6, lx + 2, 9, rc("white", 6))
    _fill(im, 10, 10, 25, 11, rc("coolwhite", 4))
    return im


def make_sign_hospital_1x1() -> Image.Image:
    """16x16 clean white rounded-square medical sign with bold red hospital cross."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    # Rounded square crisp white light-box sign with steel rim
    _fill(im, 2, 1, 14, 15, rc("steel", 1))
    _fill(im, 1, 2, 15, 14, rc("steel", 1))
    _fill(im, 2, 2, 14, 14, rc("white", 6))
    # Subtle 3/4 bottom bevel inside sign housing
    _fill(im, 2, 13, 14, 14, rc("coolwhite", 3))
    _fill(im, 13, 2, 14, 14, rc("coolwhite", 3))
    # Bold symmetric red medical cross (x=6..10, y=3..13 and x=3..13, y=6..10)
    _fill(im, 6, 3, 10, 13, rc("red", 3))
    _fill(im, 3, 6, 13, 10, rc("red", 3))
    # Crisp top-left highlight bevel on cross
    _fill(im, 6, 3, 10, 4, rc("red", 5))
    _fill(im, 3, 6, 7, 7, rc("red", 5))
    _fill(im, 6, 4, 7, 12, rc("red", 4))
    # Darker underside edge on cross for crisp readability
    _fill(im, 6, 12, 10, 13, rc("red", 1))
    _fill(im, 3, 9, 6, 10, rc("red", 1))
    _fill(im, 10, 9, 13, 10, rc("red", 1))
    return im


def make_prop_dome_2x2() -> Image.Image:
    """32x32 3/4 top-down Middle Eastern / Central Asian turquoise & gold architectural dome."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    cx = 15.5

    # 1. Grounded octagonal cream/kinari stone drum base (y=19..30)
    _fill(im, 4, 21, 28, 30, rc("kinari", 0))
    _fill(im, 5, 22, 27, 29, rc("cream", 4))
    _fill(im, 5, 22, 13, 29, rc("cream", 5))
    _fill(im, 21, 22, 27, 29, rc("kinari", 3))
    # Top cornice collar of drum + golden trim ring
    _fill(im, 4, 20, 28, 21, rc("yellow", 4))
    _fill(im, 4, 21, 28, 22, rc("yellow", 2))
    # Tiny arched clerestory windows around drum
    for wx in (8, 12, 15, 19, 23):
        _fill(im, wx, 24, wx + 2, 27, rc("glass", 1))
        _set(im, wx, 24, rc("kinari", 1))
    # Ground contact shadow rim at bottom of drum
    _fill(im, 3, 29, 29, 30, rc("kinari", 1))
    _fill(im, 4, 30, 28, 31, rc("stone", 0))

    # 2. Ribbed turquoise-teal bulbous dome shell (y=6..21)
    cy_dome = 16.5
    rx_dome = 11.2
    ry_dome = 9.8
    for y in range(6, 21):
        for x in range(4, 28):
            dx = (x - cx) / rx_dome
            dy = (y - cy_dome) / ry_dome
            # Slight pointed ogee taper near top
            taper = 0.0 if y >= 10 else (10 - y) * 0.075
            dist = math.hypot(dx * (1.0 + taper), dy)
            if dist <= 1.0:
                if dist > 0.90:
                    col = rc("teal", 0)
                else:
                    # Top-left directional light + subtle vertical dome ribs
                    light = -0.58 * dx - 0.52 * dy
                    rib = 0.14 if int(round(abs(x - cx))) % 4 == 0 else 0.0
                    val = light - rib
                    if val > 0.42:
                        col = rc("teal", 5)
                    elif val > 0.12:
                        col = rc("teal", 4)
                    elif val > -0.18:
                        col = rc("teal", 3)
                    elif val > -0.45:
                        col = rc("teal", 2)
                    else:
                        col = rc("teal", 1)
                _set(im, x, y, col)

    # Golden ornamental collar band around lower dome waist
    for x in range(5, 27):
        if im.getpixel((x, 19))[3] == 255:
            _set(im, x, 19, rc("yellow", 4) if x < 18 else rc("yellow", 3))
            _set(im, x, 20, rc("yellow", 2))

    # 3. Grounded golden spire finial (directly connected at y=2..7, zero floating pixels)
    _fill(im, 14, 6, 18, 8, rc("yellow", 2))
    _fill(im, 15, 5, 17, 7, rc("yellow", 4))
    _fill(im, 15, 2, 17, 6, rc("yellow", 5))
    _set(im, 15, 1, rc("yellow", 4))
    _set(im, 16, 1, rc("yellow", 3))
    # Tiny crescent arms connected at y=2..3
    _set(im, 14, 2, rc("yellow", 4))
    _set(im, 17, 2, rc("yellow", 3))
    _set(im, 14, 3, rc("yellow", 5))
    _set(im, 17, 3, rc("yellow", 3))
    return im


def make_prop_cooling_tower_2x2() -> Image.Image:
    """32x32 industrial / hospital / mall rooftop evaporative cooling tower unit."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    # Grounded heavy steel skid base + shadow (y=26..31)
    _fill(im, 2, 28, 30, 31, rc("asphalt", 0))
    _fill(im, 3, 27, 29, 30, rc("steel", 1))
    _fill(im, 5, 28, 10, 30, rc("steel", 3))
    _fill(im, 22, 28, 27, 30, rc("steel", 3))

    # Main galvanized housing box (y=3..28)
    _fill(im, 2, 3, 30, 28, rc("steel", 0))
    # 3/4 top shroud deck (y=4..16)
    _fill(im, 3, 4, 29, 16, rc("coolwhite", 4))
    _fill(im, 3, 4, 29, 5, rc("white", 5))
    _fill(im, 4, 5, 28, 15, rc("steel", 5))

    # Dual circular evaporative fan shrouds recessed on top deck
    for fcx in (10.0, 21.0):
        fcy = 10.0
        for y in range(5, 16):
            for x in range(4, 28):
                d = math.hypot(x - fcx, y - fcy)
                if d <= 4.3:
                    if d > 3.4:
                        col = rc("coolwhite", 5) if (x < fcx and y < fcy) else rc("steel", 2)
                    elif d > 1.2:
                        col = rc("asphalt", 1)
                    else:
                        col = rc("steel", 5)
                    _set(im, x, y, col)
        # 4-blade metallic fan cross inside pit
        icx, icy = int(fcx), int(fcy)
        for dx, dy in ((-2, 0), (-1, 0), (1, 0), (2, 0), (0, -2), (0, -1), (0, 1), (0, 2)):
            _set(im, icx + dx, icy + dy, rc("steel", 4))
        _set(im, icx, icy, rc("coolwhite", 5))

    # Front 3/4 louvered casing facade (y=16..27)
    _fill(im, 3, 16, 29, 27, rc("steel", 4))
    _fill(im, 3, 16, 29, 17, rc("steel", 1))
    # Twin banks of horizontal air-intake louver slats
    for bx0, bx1 in ((5, 14), (17, 26)):
        _fill(im, bx0, 18, bx1, 26, rc("asphalt", 1))
        for ly in (19, 21, 23, 25):
            _fill(im, bx0 + 1, ly, bx1 - 1, ly + 1, rc("steel", 4))
    # Vertical structural rib + side supply pipe riser
    _fill(im, 15, 17, 17, 27, rc("coolwhite", 4))
    _fill(im, 27, 17, 29, 27, rc("steel", 3))
    _fill(im, 29, 12, 31, 29, rc("steel", 1))
    _fill(im, 29, 13, 30, 28, rc("steel", 4))
    return im


def make_prop_helipad_3x3() -> Image.Image:
    """48x48 elevated rooftop helipad with circular yellow ring, crisp H, & corner beacons."""
    im = make_rooftop_prop("heli_pad_3x3", "steel", "concrete")
    # Refine into a crisp octagonal elevated concrete/asphalt pad with circular yellow ring
    _fill(im, 0, 0, 48, 48, TRANSPARENT)
    cx, cy = 23.5, 23.5
    # Raised outer concrete deck frame
    _fill(im, 3, 3, 45, 45, rc("steel", 0))
    _fill(im, 4, 4, 44, 44, rc("concrete", 4))
    _fill(im, 4, 4, 44, 5, rc("coolwhite", 5))
    _fill(im, 4, 42, 44, 44, rc("steel", 2))
    # Recessed dark asphalt landing surface
    _fill(im, 6, 6, 42, 42, rc("asphalt", 2))
    _fill(im, 6, 6, 42, 7, rc("asphalt", 0))
    _fill(im, 6, 6, 7, 42, rc("asphalt", 0))
    # Crisp circular yellow safety ring
    yc_hi = rc("yellow", 4)
    yc_lo = rc("yellow", 3)
    for y in range(7, 41):
        for x in range(7, 41):
            d = math.hypot(x - cx, y - cy)
            if 13.0 <= d <= 15.6:
                _set(im, x, y, yc_hi if (x + y) < 48 else yc_lo)
    # Crisp bold white 'H'
    wh = rc("white", 6)
    sh = rc("coolwhite", 4)
    _fill(im, 16, 14, 19, 34, wh)
    _fill(im, 29, 14, 32, 34, wh)
    _fill(im, 19, 22, 29, 26, wh)
    _fill(im, 16, 33, 19, 34, sh)
    _fill(im, 29, 33, 32, 34, sh)
    _fill(im, 19, 25, 29, 26, sh)
    # Four corner perimeter beacon lights (teal/green)
    for bx, by in ((6, 6), (40, 6), (6, 40), (40, 40)):
        _fill(im, bx, by, bx + 2, by + 2, rc("teal", 4))
        _set(im, bx, by, rc("teal", 5))
    return im


# ---------------------------------------------------------------------------
# Main Build & Index Writer
# ---------------------------------------------------------------------------

def build_all() -> dict[str, Any]:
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
    saved_images: list[tuple[str, Image.Image]] = []

    def record(
        pid: str,
        im: Image.Image,
        category: str,
        family: str,
        *,
        check_conn: bool = False,
    ) -> None:
        assert pid.startswith("gl_"), f"Part ID must start with gl_: {pid}"
        info = verify_modern_part(im, pid)
        assert info["dark0Ratio"] <= 0.32, f"{pid}: dark0Ratio={info['dark0Ratio']} > 0.32"
        if check_conn:
            _assert_single_component(im, pid)
        save_modern_part(im, OUT_DIR / f"{pid}.png", check_dark0=True)
        parts_meta.append({
            "id": pid,
            "file": f"{pid}.png",
            "category": category,
            "family": family,
            "w": info["w"],
            "h": info["h"],
            "opaquePx": info["opaquePx"],
            "dark0Ratio": info["dark0Ratio"],
        })
        saved_images.append((pid, im))

    # 1. Flat parapet roof decks (9-slice: 10 tiles each)
    for fam, builder in (
        ("gl_deck_sand", build_deck_sand),
        ("gl_deck_conc", build_deck_conc),
        ("gl_deck_steel", build_deck_steel),
    ):
        families["decks"].append(fam)
        for suf, im in builder().items():
            record(f"{fam}_{suf}", im, "deck", fam)

    # 2. Sloped 3/4 roofs (10 tiles each)
    for fam, builder in (
        ("gl_roof_steel", build_roof_steel),
        ("gl_roof_teal", build_roof_teal),
        ("gl_roof_terra", build_roof_terra),
    ):
        families["roofs"].append(fam)
        for suf, im in builder().items():
            record(f"{fam}_{suf}", im, "roof", fam)

    # 3. Wall sets (7 tiles each: l, mA, mB, r, gf_l, gf_m, gf_r)
    for fam, builder in (
        ("gl_wall_sandstone", build_wall_sandstone),
        ("gl_wall_glass_dubai", build_wall_glass_dubai),
        ("gl_wall_civic_white", build_wall_civic_white),
        ("gl_wall_panelka", build_wall_panelka),
        ("gl_wall_industrial", build_wall_industrial),
    ):
        families["walls"].append(fam)
        for suf, im in builder().items():
            record(f"{fam}_{suf}", im, "wall", fam)

    # 4. Windows (7 parts)
    windows: list[tuple[str, Image.Image]] = [
        ("gl_win_mashrabiya", make_win_mashrabiya()),
        ("gl_win_arched", make_win_arched_mena()),
        ("gl_win_ribbon", make_window_overlay("steel", "glass", style="ribbon", sill_ramp="coolwhite")),
        ("gl_win_casement", make_window_overlay("coolwhite", "glass", style="casement", sill_ramp="concrete")),
        ("gl_win_casement_lit", make_window_overlay("coolwhite", "glass", style="casement", sill_ramp="concrete", lit=True)),
        ("gl_win_shop_2x1", make_window_overlay("steel", "glass", style="shopfront_2x1", sill_ramp="coolwhite")),
        ("gl_win_factory_2x1", make_win_factory_2x1()),
    ]
    for pid, im in windows:
        families["windows"].append(pid)
        record(pid, im, "window", pid, check_conn=True)

    # 5. Doors (5 parts)
    doors: list[tuple[str, Image.Image]] = [
        ("gl_door_terminal_2x1", make_door_terminal_2x1()),
        ("gl_door_souq_2x1", make_door_souq_2x1()),
        ("gl_door_loading_2x1", make_door_loading_2x1()),
        ("gl_door_civic_2x1", make_door_civic_2x1()),
        ("gl_door_apt_1x1", make_door_apt_1x1()),
    ]
    for pid, im in doors:
        families["doors"].append(pid)
        record(pid, im, "door", pid, check_conn=True)

    # 6. Awnings (3 parts)
    awnings: list[tuple[str, Image.Image]] = [
        ("gl_awning_teal_2x1", make_awning_overlay("teal", "cream", width_tiles=2, striped=True)),
        ("gl_awning_blue_2x1", make_awning_overlay("blue", "white", width_tiles=2, striped=True)),
        ("gl_awning_red_2x1", make_awning_overlay("red", "cream", width_tiles=2, striped=True)),
    ]
    for pid, im in awnings:
        families["awnings"].append(pid)
        record(pid, im, "awning", pid, check_conn=True)

    # 7. Signs (2 parts)
    signs: list[tuple[str, Image.Image]] = [
        ("gl_sign_civic_2x1", make_sign_civic_2x1()),
        ("gl_sign_hospital_1x1", make_sign_hospital_1x1()),
    ]
    for pid, im in signs:
        families["signs"].append(pid)
        record(pid, im, "sign", pid, check_conn=True)

    # 8. Rooftop Props (9 parts)
    props: list[tuple[str, Image.Image]] = [
        ("gl_prop_dome_2x2", make_prop_dome_2x2()),
        ("gl_prop_helipad_3x3", make_prop_helipad_3x3()),
        ("gl_prop_hvac", make_rooftop_prop("hvac", "steel", "concrete")),
        ("gl_prop_solar_2x1", make_rooftop_prop("solar", "steel", "concrete")),
        ("gl_prop_cooling_tower_2x2", make_prop_cooling_tower_2x2()),
        ("gl_prop_penthouse_2x2", make_rooftop_prop("penthouse_2x2", "steel", "concrete")),
        ("gl_prop_skylight_2x1", make_rooftop_prop("skylight_2x1", "steel", "coolwhite")),
        ("gl_prop_antenna", make_rooftop_prop("antenna_unit", "steel", "concrete")),
        ("gl_prop_sat_dish", make_rooftop_prop("sat_dish", "steel", "white")),
    ]
    for pid, im in props:
        families["props"].append(pid)
        record(pid, im, "prop", pid, check_conn=True)

    index = {
        "region": "global",
        "prefix": "gl_",
        "count": len(parts_meta),
        "palette": "harness/building-gen/palettes/fable-city.json",
        "gates": {"pv": 0, "av": 0, "pureBlackPx": 0, "maxDark0Ratio": 0.32},
        "families": families,
        "parts": parts_meta,
    }
    index_path = OUT_DIR / "parts_index.json"
    index_path.write_text(json.dumps(index, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Summary print
    by_cat: dict[str, int] = {}
    for p in parts_meta:
        by_cat[p["category"]] = by_cat.get(p["category"], 0) + 1
    print(f"[shared_global] OK: {len(parts_meta)} verified parts -> {OUT_DIR}")
    print(f"[shared_global] Breakdown: {by_cat}")
    return index


if __name__ == "__main__":
    build_all()
