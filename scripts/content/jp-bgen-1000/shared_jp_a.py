"""JP City 1,000 Catalog — Shared Modular Building Parts Set A (3 Districts).

Authors verified 16px modular PNG parts + `parts_index.json` for:
1. `shotengai_showa` (`jpc_ss_*`, 42 parts) -> `tiledata/jp-city/bgen1000/shared_parts/shotengai_showa/`
   Showa corrugated-metal & mortar shophouse walls, faded slate/blue tin sloped roofs,
   retro striped cloth awnings, wooden glass sliding shop doors, ramen/bakery/bookstore
   showcase windows, retro vertical/fascia signboards, grounded rooftop AC/antenna/vent units.
2. `kyoto_machiya` (`jpc_km_*`, 42 parts) -> `tiledata/jp-city/bgen1000/shared_parts/kyoto_machiya/`
   Deep ibushi/kawara traditional sloped clay tile roofs with crisp ridge & onigawara tiles,
   dark cedar koushi timber walls & white shikkui lime-plaster walls, indigo/vermilion noren
   curtains, machiya sliding lattice doors, mushiko-mado & koushi windows, hisashi/yoshizu
   awnings, carved wooden kanban & andon lanterns, grounded kemuridashi/tenmado/hibukuro props.
3. `tokyo_zakkyo` (`jpc_tz_*`, 42 parts) -> `tiledata/jp-city/bgen1000/shared_parts/tokyo_zakkyo/`
   Dense urban glazed ceramic & architectural tiled concrete zakkyo-biru walls, flat concrete
   parapet roof deck 9-slice, steel balcony/ribbon/lit/curtain/louver windows, 1F glass konbini,
   clinic & basement izakaya portals, stacked multi-tenant vertical neon/shop signs, grounded
   rooftop FRP water tank, elevator penthouse (touya), steel billboard & twin-fan chiller.

Strict guarantees:
- Locked `harness/building-gen/palettes/fable-city.json` palette ONLY:
  pv=0, av=0, #000000=0px, multiple of 16px, dark0Ratio <= 0.32.
- Every part is a single 8-connected opaque component (zero floating/detached pixels).
- Zero real brand logos.
- Complete composable 2-layer `LayeredTileAtlas` sets verified via `ModernPartLibrary.compile_building`.

Run:
    PYTHONPATH=harness/building-gen python3 scripts/content/jp-bgen-1000/shared_jp_a.py
"""
from __future__ import annotations

import json
from collections import deque
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw

from building_gen.combinator import LayeredTileAtlas
from building_gen.modern2000_lib import (
    REPO,
    TRANSPARENT,
    ModernPartLibrary,
    make_pavement_tile,
    ramp,
    rc,
    save_modern_part,
    verify_modern_part,
)
from building_gen.modern_art_primitives import (
    make_awning_overlay,
    make_parapet_deck_9slice,
    make_rooftop_prop,
    make_sign_overlay,
    make_sloped_roof_set,
    make_wall_set,
    make_window_overlay,
)

SHARED_ROOT = REPO / "tiledata/jp-city/bgen1000/shared_parts"
QA_SHEET_PATH = Path("/tmp/qa_shared_jp_a.png")


# ---------------------------------------------------------------------------
# Pixel Helpers & Strict 8-Connected Single-Component Gate
# ---------------------------------------------------------------------------

def _fill(im: Image.Image, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
    px = im.load()
    w, h = im.size
    for y in range(max(0, y0), min(h, y1)):
        for x in range(max(0, x0), min(w, x1)):
            px[x, y] = col


def _set(im: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    w, h = im.size
    if 0 <= x < w and 0 <= y < h:
        im.putpixel((x, y), col)


def _check_single_component(im: Image.Image, pid: str) -> None:
    """Verify opaque pixels form a single 8-connected component (no floating pixels)."""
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
                        if dy == 0 and dx == 0:
                            continue
                        nx = x + dx
                        if 0 <= nx < w and mask[ny, nx] and not visited[ny, nx]:
                            visited[ny, nx] = True
                            q.append((ny, nx))
    assert comps == 1, f"{pid}: expected 1 8-connected component, found {comps} (floating pixels!)"


# ===========================================================================
# DISTRICT 1: `shotengai_showa` (`jpc_ss_*`, 42 parts)
# ===========================================================================

def _make_ss_win_ramen_2x1() -> Image.Image:
    """32x16 Showa ramen/shokudo showcase window with wax food bowl display ('sampuru')."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    wd_out, wd_lo, wd_mid, wd_hi = rc("wood", 0), rc("wood", 2), rc("wood", 4), rc("cedar", 5)
    gl_dk, gl_mid, gl_hi = rc("glass", 1), rc("glass", 3), rc("glass", 6)
    wh_mid, wh_hi = rc("white", 4), rc("white", 6)

    # Timber-framed Showa display bay (x=1..31, y=1..15)
    _fill(im, 1, 1, 31, 15, wd_out)
    _fill(im, 2, 2, 30, 14, wd_mid)
    _fill(im, 2, 2, 30, 3, wd_hi)
    # Recessed upper dark interior & glass pane
    _fill(im, 3, 3, 29, 13, gl_mid)
    _fill(im, 3, 3, 29, 5, gl_dk)

    # White display shelf cloth along lower pane (y=9..12)
    _fill(im, 4, 10, 14, 13, wh_mid)
    _fill(im, 4, 10, 14, 11, wh_hi)
    _fill(im, 18, 10, 28, 13, wh_mid)
    _fill(im, 18, 10, 28, 11, wh_hi)

    # Tiny wax food sample bowls (ramen bowls in red/yellow/white + green scallion dot)
    for bx in (5, 10, 19, 24):
        _fill(im, bx, 8, bx + 3, 10, rc("red", 3))
        _fill(im, bx, 7, bx + 3, 8, rc("yellow", 4))
        _set(im, bx + 1, 7, rc("green", 4))
        _set(im, bx + 2, 8, wh_hi)

    # Center wooden mullion + crisp diagonal glass reflections
    _fill(im, 15, 2, 17, 13, wd_lo)
    _fill(im, 15, 2, 16, 13, wd_hi)
    for k in range(4):
        _set(im, 5 + k, 7 - k, gl_hi)
        _set(im, 19 + k, 7 - k, gl_hi)

    # Tiled Showa counter sill at bottom (y=13..14)
    _fill(im, 1, 13, 31, 14, rc("kinari", 5))
    _fill(im, 1, 14, 31, 15, wd_out)
    return im


def _make_ss_win_bakery_2x1() -> Image.Image:
    """32x16 Retro Showa bakery/pan-ya glass showcase with golden pastry trays."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    cd_out, cd_lo, cd_mid, cd_hi = rc("cedar", 0), rc("cedar", 2), rc("cedar", 4), rc("cedar", 6)
    gl_dk, gl_mid, gl_hi = rc("glass", 1), rc("glass", 2), rc("glass", 6)

    # Warm cedar storefront frame + thin crimson header trim
    _fill(im, 1, 1, 31, 15, cd_out)
    _fill(im, 2, 2, 30, 3, rc("red", 3))
    _fill(im, 2, 3, 30, 13, gl_mid)
    _fill(im, 2, 3, 30, 4, gl_dk)

    # Two tiered warm illuminated pastry shelves (y=7..8 and y=10..12)
    for sy in (7, 10):
        _fill(im, 3, sy + 1, 15, sy + 2, cd_lo)
        _fill(im, 17, sy + 1, 29, sy + 2, cd_lo)
        for px_x in (4, 8, 12, 18, 22, 26):
            _fill(im, px_x, sy, px_x + 2, sy + 1, rc("orange", 4))
            _set(im, px_x, sy, rc("yellow", 5))

    # Center mullion & glass highlights
    _fill(im, 15, 3, 17, 13, cd_mid)
    for k in range(3):
        _set(im, 5 + k, 6 - k, gl_hi)
        _set(im, 20 + k, 6 - k, gl_hi)

    # Cream tile sill ledge
    _fill(im, 1, 13, 31, 14, cd_hi)
    _fill(im, 1, 14, 31, 15, cd_out)
    return im


def _make_ss_win_books_2x1() -> Image.Image:
    """32x16 Showa shotengai bookstore/stationery window with colorful book spines."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_mid, st_hi = rc("pavement", 0), rc("concrete", 3), rc("concrete", 5)
    gl_dk, gl_mid, gl_hi = rc("glass", 1), rc("glass", 2), rc("glass", 6)

    _fill(im, 1, 1, 31, 15, st_out)
    _fill(im, 2, 2, 30, 13, st_mid)
    _fill(im, 3, 3, 29, 12, gl_mid)
    _fill(im, 3, 3, 29, 5, gl_dk)

    # Colorful book spine rows & tilted magazine rack visible behind glass
    spine_cols = [
        rc("red", 4), rc("blue", 4), rc("yellow", 4), rc("kinari", 5),
        rc("green", 4), rc("orange", 4), rc("teal", 4), rc("white", 6),
    ]
    for i, x in enumerate(range(4, 14)):
        c = spine_cols[i % len(spine_cols)]
        _fill(im, x, 6, x + 1, 9, c)
        _fill(im, x, 10, x + 1, 12, spine_cols[(i + 3) % len(spine_cols)])
    for i, x in enumerate(range(18, 28)):
        c = spine_cols[(i + 2) % len(spine_cols)]
        _fill(im, x, 6, x + 1, 9, c)
        _fill(im, x, 10, x + 1, 12, spine_cols[(i + 5) % len(spine_cols)])
    # Wooden shelf dividers
    _fill(im, 4, 9, 14, 10, rc("wood", 3))
    _fill(im, 18, 9, 28, 10, rc("wood", 3))

    # Center frame bar & glass sheen
    _fill(im, 15, 2, 17, 13, st_mid)
    for k in range(3):
        _set(im, 6 + k, 6 - k, gl_hi)
        _set(im, 21 + k, 6 - k, gl_hi)
    _fill(im, 1, 13, 31, 14, st_hi)
    _fill(im, 1, 14, 31, 15, st_out)
    return im


def _make_ss_door_wood_glass_1x1() -> Image.Image:
    """16x16 Showa single wooden sliding glass shop door (hikido) flush at bottom."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    wd_out, wd_lo, wd_mid, wd_hi = rc("wood", 0), rc("wood", 2), rc("wood", 4), rc("cedar", 5)
    gl_dk, gl_mid, gl_hi = rc("glass", 1), rc("glass", 3), rc("glass", 6)

    # Top wooden transom lintel
    _fill(im, 1, 0, 15, 1, wd_out)
    _fill(im, 1, 1, 15, 2, wd_hi)
    # Recessed wooden door jamb (x=2..14, y=2..15)
    _fill(im, 2, 2, 14, 15, wd_out)
    _fill(im, 3, 2, 13, 14, wd_mid)
    # Upper glass pane with wooden muntin bars (y=3..10)
    _fill(im, 4, 3, 12, 10, gl_mid)
    _fill(im, 4, 3, 12, 4, gl_dk)
    _fill(im, 7, 3, 8, 10, wd_lo)
    _fill(im, 4, 7, 12, 8, wd_lo)
    _set(im, 5, 6, gl_hi)
    _set(im, 6, 5, gl_hi)
    _set(im, 10, 6, gl_hi)
    # Frosted lower kickband & cedar base slats (y=10..14)
    _fill(im, 4, 10, 12, 14, wd_lo)
    _fill(im, 4, 10, 12, 11, wd_hi)
    _set(im, 11, 8, rc("yellow", 4))  # brass sliding handle recess
    # Concrete threshold flush at y=14..15
    _fill(im, 1, 14, 15, 15, rc("concrete", 5))
    _fill(im, 1, 15, 15, 16, rc("pavement", 0))
    return im


def _make_ss_door_shop_slide_2x1() -> Image.Image:
    """32x16 Showa double wooden glass sliding shopfront doors with warm interior peek."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    wd_out, wd_lo, wd_mid, wd_hi = rc("wood", 0), rc("wood", 2), rc("wood", 4), rc("cedar", 5)
    gl_dk, gl_mid, gl_hi = rc("glass", 1), rc("glass", 3), rc("glass", 6)

    # Top metal/wood awning track lintel
    _fill(im, 1, 0, 31, 1, wd_out)
    _fill(im, 1, 1, 31, 3, wd_hi)
    _fill(im, 2, 3, 30, 15, wd_out)
    _fill(im, 3, 3, 29, 14, wd_mid)

    # Four sliding wood-framed glass leaves (x=4..9, 10..15, 17..22, 23..28)
    for lx0, lx1 in ((4, 9), (10, 15), (17, 22), (23, 28)):
        _fill(im, lx0, 4, lx1, 11, gl_mid)
        _fill(im, lx0, 4, lx1, 5, gl_dk)
        # Warm interior shop glow at bottom of glass
        _fill(im, lx0, 9, lx1, 11, rc("cream", 4))
        _fill(im, lx0, 8, lx1, 9, wd_lo)
        _set(im, lx0 + 1, 7, gl_hi)
        _set(im, lx0 + 2, 6, gl_hi)
        # Lower wood kick panel
        _fill(im, lx0, 11, lx1, 14, wd_lo)
        _fill(im, lx0, 11, lx1, 12, wd_hi)

    # Center meeting stiles & brass finger pulls
    _fill(im, 15, 3, 17, 14, wd_out)
    _set(im, 14, 9, rc("yellow", 4))
    _set(im, 17, 9, rc("yellow", 4))

    # Concrete threshold step flush at y=14..15
    _fill(im, 1, 14, 31, 15, rc("concrete", 5))
    _fill(im, 1, 15, 31, 16, rc("pavement", 0))
    return im


def _make_ss_door_ramen_noren_2x1() -> Image.Image:
    """32x16 Showa ramen/shokudo entrance with crimson/white split noren over sliding glass door."""
    im = _make_ss_door_shop_slide_2x1()
    wd_out = rc("wood", 0)
    rd_dk, rd_mid, rd_hi = rc("red", 1), rc("red", 3), rc("red", 4)
    wh_lo, wh_hi = rc("kinari", 3), rc("white", 6)

    # Bamboo hanging rod at y=2..3
    _fill(im, 2, 2, 30, 3, rc("straw", 4))
    # 4 crimson noren flaps (y=3..9) with crisp white Showa border band
    for px0, px1 in ((3, 9), (10, 15), (17, 22), (23, 29)):
        _fill(im, px0, 3, px1, 9, rd_mid)
        _fill(im, px0, 3, px1, 4, rd_hi)
        _fill(im, px0, 7, px1, 8, wh_hi)
        _fill(im, px0, 8, px1, 9, rd_dk)
        cx = (px0 + px1) // 2
        _fill(im, cx - 1, 5, cx + 1, 6, wh_hi)
        _fill(im, px0, 9, px1, 10, wd_out)
    # Warm amber interior slits between noren flaps
    for sx in (9, 15, 16, 22):
        _fill(im, sx, 3, sx + 1, 9, wh_lo)
    return im


def _make_ss_sign_vert(bg_ramp: str, text_ramp: str, rim_ramp: str) -> Image.Image:
    """16x32 Retro Showa painted enamel vertical projecting signboard with iron brackets."""
    im = make_sign_overlay(bg_ramp, text_ramp, width_tiles=1, height_tiles=2, vertical=True)
    st_out, st_mid, st_hi = rc("pavement", 0), rc("steel", 3), rc("steel", 5)
    # Steel mounting brackets on left side (x=0..3) at y=6 and y=23
    for by in (6, 23):
        _fill(im, 0, by, 4, by + 3, st_out)
        _fill(im, 1, by + 1, 3, by + 2, st_hi)
    # Retro rounded top bulb hood & rim highlight
    _fill(im, 4, 1, 12, 2, st_mid)
    _fill(im, 11, 3, 12, 29, rc(rim_ramp, -2))
    return im


def _make_ss_sign_fascia_2x1() -> Image.Image:
    """32x16 Showa painted wood & tin shopfront fascia signboard with twin gooseneck lamps."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    wd_out, wd_mid, wd_hi = rc("wood", 0), rc("wood", 3), rc("cedar", 5)
    kn_mid, kn_hi = rc("kinari", 4), rc("kinari", 5)
    rd_mid, rd_hi = rc("red", 3), rc("red", 4)

    # Twin gooseneck lamp hoods connected to top of sign frame (y=1..3)
    for lx in (7, 22):
        _fill(im, lx, 1, lx + 3, 4, rc("pavement", 0))
        _set(im, lx + 1, 2, rc("yellow", 5))

    # Timber & painted tin signboard body (x=1..31, y=3..13)
    _fill(im, 1, 3, 31, 13, wd_out)
    _fill(im, 2, 4, 30, 12, wd_mid)
    _fill(im, 2, 4, 30, 5, wd_hi)
    _fill(im, 3, 5, 29, 11, kn_mid)
    _fill(im, 3, 5, 29, 6, kn_hi)
    # Crimson Showa emblem stamp on left + bold dark abstract brush glyphs
    _fill(im, 4, 6, 8, 10, rd_mid)
    _set(im, 4, 6, rd_hi)
    _set(im, 6, 8, kn_hi)
    for gx in (10, 14, 18, 22, 25):
        _fill(im, gx, 6, gx + 2, 10, rc("pavement", 1))
        _set(im, gx, 7, kn_hi)
    return im


def _make_ss_prop_ac() -> Image.Image:
    """16x16 Grounded Showa outdoor AC condenser unit (shitsugaiki) with copper pipe."""
    im = make_rooftop_prop("hvac", main_ramp="concrete", accent_ramp="pavement")
    st_out, st_lo, st_mid = rc("pavement", 0), rc("pavement", 2), rc("concrete", 4)
    _fill(im, 4, 9, 10, 13, st_out)
    _fill(im, 5, 10, 9, 12, st_lo)
    _set(im, 6, 10, st_mid)
    _set(im, 7, 11, st_mid)
    # Weathered copper/cedar refrigerant pipe bracket on right side + grounded blocks
    _fill(im, 13, 8, 15, 14, st_out)
    _fill(im, 13, 9, 14, 13, rc("cedar", 4))
    _fill(im, 3, 14, 7, 15, st_out)
    _fill(im, 10, 14, 14, 15, st_out)
    return im


def _make_ss_prop_vent() -> Image.Image:
    """16x16 Grounded Showa galvanized steel kitchen exhaust duct hood for shokudo/ramen roofs."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    st_out, st_lo, st_mid, st_hi = rc("pavement", 0), rc("steel", 2), rc("steel", 4), rc("steel", 6)
    # Base roof curb flange (x=3..13, y=10..15)
    _fill(im, 3, 10, 13, 15, st_out)
    _fill(im, 4, 11, 12, 14, rc("concrete", 3))
    _fill(im, 4, 11, 12, 12, rc("concrete", 5))
    # Vertical sheet-metal riser + curved downward weather hood (x=4..12, y=2..12)
    _fill(im, 5, 4, 11, 12, st_out)
    _fill(im, 6, 5, 10, 11, st_mid)
    _fill(im, 6, 5, 7, 11, st_hi)
    # Overhanging vent cowl cap (y=2..6)
    _fill(im, 3, 2, 13, 7, st_out)
    _fill(im, 4, 3, 12, 5, st_hi)
    _fill(im, 4, 5, 12, 6, st_lo)
    return im


def _make_ss_prop_ac_rack_2x1() -> Image.Image:
    """32x16 Twin Showa AC condenser & meter box grounded on continuous concrete sleeper rail."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_lo, st_mid, st_hi = rc("pavement", 0), rc("pavement", 2), rc("concrete", 4), rc("concrete", 6)
    # Continuous grounded concrete sleeper rail across bottom (x=2..30, y=12..15) -> 1 component!
    _fill(im, 2, 12, 30, 15, st_out)
    _fill(im, 3, 13, 29, 14, rc("concrete", 3))
    # Left & right AC condenser units (x=3..14 and x=17..28, y=4..13) connected by conduit pipe
    for ux in (3, 17):
        _fill(im, ux, 4, ux + 11, 13, st_out)
        _fill(im, ux + 1, 5, ux + 10, 8, st_hi)
        _fill(im, ux + 1, 8, ux + 10, 12, st_mid)
        _fill(im, ux + 2, 8, ux + 7, 12, st_out)
        _fill(im, ux + 3, 9, ux + 6, 11, st_lo)
        _set(im, ux + 4, 9, st_hi)
    # Connecting refrigerant conduit between units
    _fill(im, 14, 9, 17, 11, st_out)
    _fill(im, 14, 9, 17, 10, rc("cedar", 4))
    return im


def build_shotengai_showa() -> dict[str, tuple[Image.Image, str, str]]:
    p = "jpc_ss_"
    out: dict[str, tuple[Image.Image, str, str]] = {}

    # 1. Faded slate/blue corrugated tin sloped roof (10 tiles: `tile` + `kawara`)
    tin_roof = make_sloped_roof_set("tile", "kawara", pattern="corrugated")
    # Add Showa sheet-metal overlap rivets & weathered slate seam highlights
    for rx in (2, 6, 10, 14):
        _set(tin_roof["slope_mB"], rx, 3, rc("kawara", 7))
        _set(tin_roof["slope_mB"], rx, 11, rc("tile", 1))
    for ek in ("eave_l", "eave_m", "eave_r"):
        x0 = 3 if ek == "eave_l" else 0
        x1 = 13 if ek == "eave_r" else 16
        _fill(tin_roof[ek], x0, 12, x1, 13, rc("kawara", 6))
    for k, im in tin_roof.items():
        out[f"{p}roof_tin_{k}"] = (im, "structural", "Showa faded blue/slate corrugated tin sloped roof")

    # 2a. Showa corrugated galvanized metal shophouse wall (7 tiles: `pavement`/`concrete`)
    wall_tin = make_wall_set("pavement", "concrete", texture="corrugated", plinth_ramp="concrete")
    # Horizontal sheet overlap seam + weathered patina ticks on mB
    for k, im in wall_tin.items():
        x0 = 2 if k.endswith("_l") else 0
        x1 = 14 if k.endswith("_r") else 16
        _fill(im, x0, 7, x1, 8, rc("pavement", 1))
    _set(wall_tin["mB"], 4, 6, rc("cedar", 3))
    _set(wall_tin["mB"], 10, 8, rc("cedar", 3))
    for k, im in wall_tin.items():
        out[f"{p}wall_tin_{k}"] = (im, "structural", "Showa corrugated sheet-metal shophouse wall")

    # 2b. Showa warm troweled mortar & concrete shophouse wall (7 tiles: `kinari`/`concrete`/`pavement`)
    wall_mortar = make_wall_set("kinari", "concrete", texture="stucco", plinth_ramp="pavement")
    # Subtle utility meter/pipe accent on mB and ceramic tile skirt trim on gf_*
    _fill(wall_mortar["mB"], 12, 2, 13, 15, rc("concrete", 3))
    _fill(wall_mortar["mB"], 11, 6, 14, 9, rc("concrete", 4))
    for gk in ("gf_l", "gf_m", "gf_r"):
        x0 = 2 if gk == "gf_l" else 0
        x1 = 14 if gk == "gf_r" else 16
        _fill(wall_mortar[gk], x0, 10, x1, 11, rc("tile", 4))
    for k, im in wall_mortar.items():
        out[f"{p}wall_mortar_{k}"] = (im, "structural", "Showa warm mortar & concrete shophouse wall")

    # 3. Windows (5 parts)
    sash = make_window_overlay("pavement", "glass", style="casement", sill_ramp="concrete", lit=False)
    # Frosted lower glass band common in Showa 2F residences
    _fill(sash, 4, 9, 7, 12, rc("glass", 5))
    _fill(sash, 9, 9, 12, 12, rc("glass", 5))
    out[f"{p}win_sash"] = (sash, "window", "Showa 2F sliding sash window with frosted lower panes")

    sash_lit = make_window_overlay("pavement", "glass", style="casement", sill_ramp="concrete", lit=True)
    _fill(sash_lit, 4, 9, 7, 12, rc("orange", 4))
    _fill(sash_lit, 9, 9, 12, 12, rc("orange", 4))
    out[f"{p}win_sash_lit"] = (sash_lit, "window", "Warm evening-lit Showa 2F residential window")

    out[f"{p}win_ramen_2x1"] = (_make_ss_win_ramen_2x1(), "window", "Showa ramen shop sample showcase window 2x1")
    out[f"{p}win_bakery_2x1"] = (_make_ss_win_bakery_2x1(), "window", "Showa retro bakery pastry display window 2x1")
    out[f"{p}win_books_2x1"] = (_make_ss_win_books_2x1(), "window", "Showa bookstore & magazine display window 2x1")

    # 4. Doors (3 parts)
    out[f"{p}door_wood_glass_1x1"] = (
        _make_ss_door_wood_glass_1x1(),
        "door_cavity",
        "Showa single wooden sliding glass shop door 1x1",
    )
    out[f"{p}door_shop_slide_2x1"] = (
        _make_ss_door_shop_slide_2x1(),
        "door_cavity",
        "Showa double wooden sliding glass shopfront door 2x1",
    )
    out[f"{p}door_ramen_noren_2x1"] = (
        _make_ss_door_ramen_noren_2x1(),
        "door_cavity",
        "Showa ramen/shokudo crimson noren & sliding wood-glass door 2x1",
    )

    # 5. Retro Striped Cloth Awnings (3 parts: red, blue, green)
    out[f"{p}awning_red_2x1"] = (
        make_awning_overlay("red", "kinari", width_tiles=2, striped=True),
        "prop_addon",
        "Showa retro red/cream striped cloth shop awning 2x1",
    )
    out[f"{p}awning_blue_2x1"] = (
        make_awning_overlay("blue", "white", width_tiles=2, striped=True),
        "prop_addon",
        "Showa retro blue/white striped cloth shop awning 2x1",
    )
    out[f"{p}awning_green_2x1"] = (
        make_awning_overlay("green", "cream", width_tiles=2, striped=True),
        "prop_addon",
        "Showa retro green/cream striped kissaten cloth awning 2x1",
    )

    # 6. Retro Signboards (3 parts)
    out[f"{p}sign_vert_red_1x2"] = (
        _make_ss_sign_vert("red", "kinari", "yellow"),
        "prop_addon",
        "Showa retro red/cream vertical projecting shop signboard 1x2",
    )
    out[f"{p}sign_vert_blue_1x2"] = (
        _make_ss_sign_vert("blue", "yellow", "white"),
        "prop_addon",
        "Showa retro blue/yellow vertical projecting tin signboard 1x2",
    )
    out[f"{p}sign_fascia_2x1"] = (
        _make_ss_sign_fascia_2x1(),
        "prop_addon",
        "Showa painted wood & tin shopfront fascia sign with gooseneck lamps 2x1",
    )

    # 7. Grounded Rooftop Props (4 parts)
    out[f"{p}prop_ac"] = (_make_ss_prop_ac(), "prop_addon", "Grounded Showa outdoor AC condenser unit")
    out[f"{p}prop_antenna"] = (
        make_rooftop_prop("antenna_unit", main_ramp="steel", accent_ramp="concrete"),
        "prop_addon",
        "Grounded Showa rooftop VHF/UHF TV fishbone antenna mast",
    )
    out[f"{p}prop_vent"] = (_make_ss_prop_vent(), "prop_addon", "Grounded Showa galvanized kitchen exhaust hood")
    out[f"{p}prop_ac_rack_2x1"] = (
        _make_ss_prop_ac_rack_2x1(),
        "prop_addon",
        "Grounded Showa twin AC condenser rooftop sleeper rack 2x1",
    )
    return out


# ===========================================================================
# DISTRICT 2: `kyoto_machiya` (`jpc_km_*`, 42 parts)
# ===========================================================================

def _polish_machiya_kawara_roof(tiles: dict[str, Image.Image]) -> None:
    """Polish ibushi/kawara sloped roof with crisp stacked munegawara ridge & onigawara caps."""
    ib_hi, ib_top = rc("ibushi", 6), rc("ibushi", 7)
    kw_out, kw_dk, kw_mid, kw_hi = rc("kawara", 0), rc("kawara", 1), rc("kawara", 4), rc("kawara", 7)

    # Crisp white-mortar-lined munegawara ridge courses across ridge_l / ridge_m / ridge_r
    for rk in ("ridge_l", "ridge_m", "ridge_r"):
        im = tiles[rk]
        x0 = 2 if rk == "ridge_l" else 0
        x1 = 14 if rk == "ridge_r" else 16
        _fill(im, x0, 2, x1, 3, kw_out)
        _fill(im, x0, 3, x1, 4, ib_top)     # bright top ridge highlight
        _fill(im, x0, 4, x1, 5, kw_mid)
        _fill(im, x0, 5, x1, 6, ib_hi)      # secondary stacked munegawara course
        _fill(im, x0, 6, x1, 7, kw_dk)

    # Sculpted onigawara end-caps on ridge_l and ridge_r
    rl = tiles["ridge_l"]
    _fill(rl, 1, 1, 5, 7, kw_out)
    _fill(rl, 2, 2, 4, 6, kw_mid)
    _set(rl, 2, 2, ib_top)
    _set(rl, 3, 3, kw_hi)

    rr = tiles["ridge_r"]
    _fill(rr, 11, 1, 15, 7, kw_out)
    _fill(rr, 12, 2, 14, 6, kw_mid)
    _set(rr, 12, 2, ib_top)
    _set(rr, 13, 3, ib_hi)

    # Round nokimarugawara eave end-discs along eave_l / eave_m / eave_r
    for ek in ("eave_l", "eave_m", "eave_r"):
        im = tiles[ek]
        x0 = 3 if ek == "eave_l" else 1
        x1 = 13 if ek == "eave_r" else 15
        for rx in range(x0, x1, 4):
            _set(im, rx, 13, ib_top)
            _set(im, rx + 1, 13, kw_hi)
            _set(im, rx, 14, kw_mid)
            _set(im, rx + 1, 14, kw_out)


def _make_km_win_mushiko_1x1() -> Image.Image:
    """16x16 Kyoto mushiko-mado ('insect-cage' white shikkui plaster upper-floor lattice window)."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    wh_lo, wh_mid, wh_hi = rc("kinari", 3), rc("white", 5), rc("white", 6)
    ib_out, ib_dk = rc("ibushi", 0), rc("ibushi", 1)
    dw_out, cd_mid = rc("darkwood", 0), rc("cedar", 3)

    # Raised white plaster window surround frame (x=2..14, y=2..14)
    _fill(im, 2, 2, 14, 14, wh_lo)
    _fill(im, 2, 2, 14, 3, wh_hi)
    _fill(im, 3, 3, 13, 13, ib_out)
    # Thick vertical plaster-coated mushiko bars (every 2px) with dark ventilation slits between
    for x in (4, 6, 8, 10, 12):
        _fill(im, x, 3, x + 1, 12, wh_mid)
        _set(im, x, 3, wh_hi)
        if x + 1 < 13:
            _fill(im, x + 1, 4, x + 2, 12, ib_dk)
    # Plaster & cedar sill ledge
    _fill(im, 1, 12, 15, 13, wh_hi)
    _fill(im, 1, 13, 15, 14, cd_mid)
    _fill(im, 1, 14, 15, 15, dw_out)
    return im


def _make_km_win_mushiko_2x1() -> Image.Image:
    """32x16 Wide Kyoto double mushiko-mado 2F plaster lattice window."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    wh_lo, wh_mid, wh_hi = rc("kinari", 3), rc("white", 5), rc("white", 6)
    ib_out, ib_dk = rc("ibushi", 0), rc("ibushi", 1)
    dw_out, cd_mid = rc("darkwood", 0), rc("cedar", 3)

    _fill(im, 2, 2, 30, 14, wh_lo)
    _fill(im, 2, 2, 30, 3, wh_hi)
    _fill(im, 3, 3, 29, 13, ib_out)
    for x in range(4, 28, 2):
        if x in (15, 16):
            _fill(im, x, 3, x + 1, 12, wh_lo)
            continue
        _fill(im, x, 3, x + 1, 12, wh_mid)
        _set(im, x, 3, wh_hi)
        _fill(im, x + 1, 4, x + 2, 12, ib_dk)
    _fill(im, 15, 3, 17, 12, wh_mid)
    _fill(im, 1, 12, 31, 13, wh_hi)
    _fill(im, 1, 13, 31, 14, cd_mid)
    _fill(im, 1, 14, 31, 15, dw_out)
    return im


def _make_km_win_koushi(lit: bool = False) -> Image.Image:
    """16x16 Fine Kyoto senbon-goushi dark cedar wooden lattice grille window."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    dw_out, dw_dk, dw_lo, dw_mid = rc("darkwood", 0), rc("darkwood", 1), rc("darkwood", 2), rc("darkwood", 4)
    cd_lo, cd_mid, cd_hi = rc("cedar", 2), rc("cedar", 4), rc("cedar", 5)

    _fill(im, 1, 1, 15, 3, dw_dk)
    _fill(im, 1, 1, 15, 2, dw_out)
    _fill(im, 2, 2, 14, 3, cd_hi)
    _fill(im, 2, 3, 14, 14, dw_dk)
    # Interior backing (shadowy tea-brown or warm lantern-lit amber)
    bg_lo = rc("orange", 3) if lit else rc("wood", 1)
    bg_hi = rc("yellow", 5) if lit else rc("wood", 2)
    _fill(im, 3, 4, 13, 13, bg_lo)
    _fill(im, 4, 6, 12, 11, bg_hi)

    # Fine vertical cedar koushi slats
    for x in range(3, 13, 2):
        _fill(im, x, 4, x + 1, 13, cd_mid if lit else dw_mid)
        _set(im, x, 4, cd_hi)
    # Horizontal nuki tie bars
    _fill(im, 3, 7, 13, 8, cd_lo)
    _fill(im, 3, 11, 13, 12, cd_lo)
    # Projecting cedar sill
    _fill(im, 1, 13, 15, 14, cd_hi)
    _fill(im, 1, 14, 15, 15, dw_lo)
    return im


def _make_km_win_sudare() -> Image.Image:
    """16x16 Kyoto rolled bamboo sudare sun-blind hung over 2F cedar window."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    dw_out, dw_dk, cd_mid = rc("darkwood", 0), rc("darkwood", 1), rc("cedar", 4)
    st_lo, st_mid, st_hi = rc("straw", 2), rc("straw", 3), rc("straw", 5)

    # Timber window lintel + rolled top bamboo bundle
    _fill(im, 1, 1, 15, 14, dw_dk)
    _fill(im, 1, 1, 15, 2, dw_out)
    _fill(im, 2, 2, 14, 4, st_hi)
    _fill(im, 2, 3, 14, 4, st_lo)
    # Hanging woven bamboo sudare blind (y=4..12) with 2 vertical dark silk binding cords
    for y in range(4, 12):
        col = st_mid if y % 2 == 0 else st_lo
        _fill(im, 2, y, 14, y + 1, col)
    _fill(im, 5, 2, 6, 12, dw_dk)
    _fill(im, 10, 2, 11, 12, dw_dk)
    # Peeking glowing shoji strip below blind (y=12..13) + cedar sill
    _fill(im, 3, 12, 13, 13, rc("cream", 5))
    _fill(im, 1, 13, 15, 14, cd_mid)
    _fill(im, 1, 14, 15, 15, dw_out)
    return im


def _make_km_door_koushido_1x1() -> Image.Image:
    """16x16 Kyoto machiya single sliding cedar lattice entrance door (koushi-do)."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    dw_out, dw_lo, dw_mid = rc("darkwood", 0), rc("darkwood", 2), rc("darkwood", 4)
    cd_lo, cd_mid, cd_hi = rc("cedar", 2), rc("cedar", 4), rc("cedar", 5)

    # Cedar eave lintel & recessed darkwood frame
    _fill(im, 1, 0, 15, 1, dw_out)
    _fill(im, 1, 1, 15, 2, cd_hi)
    _fill(im, 2, 2, 14, 15, dw_out)
    _fill(im, 3, 2, 13, 14, dw_lo)
    # Warm washi shoji glow behind fine vertical cedar lattice (y=3..11)
    _fill(im, 4, 3, 12, 11, rc("cream", 4))
    for x in (4, 6, 8, 10):
        _fill(im, x, 3, x + 1, 11, cd_mid)
    _fill(im, 4, 7, 12, 8, dw_mid)
    # Lower solid hinoki kickboard (koshi-ita) y=11..14
    _fill(im, 3, 11, 13, 14, cd_lo)
    _fill(im, 3, 11, 13, 12, cd_hi)
    _set(im, 11, 9, dw_out)
    # Cut granite threshold stone (kutsuzuri) flush at y=14..15
    _fill(im, 1, 14, 15, 15, rc("stone", 5))
    _fill(im, 1, 15, 15, 16, rc("stone", 0))
    return im


def _make_km_door_machiya_2x1() -> Image.Image:
    """32x16 Wide double Kyoto machiya sliding lattice entrance (o-do) with granite threshold."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    dw_out, dw_lo, dw_mid = rc("darkwood", 0), rc("darkwood", 2), rc("darkwood", 4)
    cd_lo, cd_mid, cd_hi = rc("cedar", 2), rc("cedar", 4), rc("cedar", 5)

    _fill(im, 1, 0, 31, 1, dw_out)
    _fill(im, 1, 1, 31, 3, cd_hi)
    _fill(im, 2, 2, 30, 3, cd_lo)
    _fill(im, 2, 3, 30, 15, dw_out)
    _fill(im, 3, 3, 29, 14, dw_lo)

    # Warm washi lattice panes across 4 sliding panels
    _fill(im, 4, 4, 15, 11, rc("cream", 4))
    _fill(im, 17, 4, 28, 11, rc("cream", 4))
    for x in range(4, 28, 2):
        if x in (15, 16):
            continue
        _fill(im, x, 4, x + 1, 11, cd_mid)
    _fill(im, 4, 7, 28, 8, dw_mid)
    _fill(im, 15, 3, 17, 14, dw_out)
    # Solid cedar kickboard
    _fill(im, 3, 11, 29, 14, cd_lo)
    _fill(im, 3, 11, 29, 12, cd_hi)
    _fill(im, 15, 11, 17, 14, dw_out)
    # Cut granite threshold flush at y=14..15
    _fill(im, 1, 14, 31, 15, rc("stone", 5))
    _fill(im, 1, 15, 31, 16, rc("stone", 0))
    return im


def _make_km_door_noren_2x1(noren_ramp: str, crest_ramp: str) -> Image.Image:
    """32x16 Kyoto machiya lattice sliding door with dyed linen noren (indigo or vermilion)."""
    im = _make_km_door_machiya_2x1()
    dw_out = rc("darkwood", 0)
    nr_dk, nr_mid, nr_hi = rc(noren_ramp, 1), rc(noren_ramp, 3), rc(noren_ramp, 4)
    cr_lo, cr_hi = rc(crest_ramp, 3), rc(crest_ramp, -1)

    # Cedar noren pole across y=1..2
    _fill(im, 1, 1, 31, 2, rc("cedar", 5))
    # 4 split dyed linen panels (y=2..9)
    for idx, (px0, px1) in enumerate(((3, 9), (10, 15), (17, 22), (23, 29))):
        _fill(im, px0, 2, px1, 9, nr_mid)
        _fill(im, px0, 2, px1, 3, nr_hi)
        _fill(im, px0, 8, px1, 9, nr_dk)
        cx = (px0 + px1) // 2
        if idx in (1, 2):
            _fill(im, cx - 1, 4, cx + 1, 6, cr_hi)
            _set(im, cx, 5, nr_mid)
        else:
            _set(im, cx, 5, cr_hi)
            _set(im, cx - 1, 6, cr_lo)
        _fill(im, px0, 9, px1, 10, dw_out)
    for sx in (9, 15, 16, 22):
        _fill(im, sx, 3, sx + 1, 9, rc("cream", 3))
    return im


def _make_km_awning_hisashi_2x1() -> Image.Image:
    """32x16 Traditional Kyoto machiya 'hisashi' projecting ibushi tile & cedar rafter pent-roof."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    ib_out, ib_dk, ib_mid, ib_hi = rc("ibushi", 0), rc("ibushi", 2), rc("ibushi", 4), rc("ibushi", 6)
    dw_out, cd_mid, cd_hi = rc("darkwood", 0), rc("cedar", 3), rc("cedar", 5)

    # Top flashing ledger bar anchored to wall (y=3..5)
    _fill(im, 1, 3, 31, 4, ib_out)
    _fill(im, 1, 4, 31, 5, cd_hi)
    # Sloped mini-kawara pent-roof (y=5..11) with vertical tile ribs
    for y in range(5, 11):
        for x in range(1, 31):
            if x in (1, 30):
                col = ib_out
            elif x % 3 == 0:
                col = ib_dk
            elif x % 3 == 1:
                col = ib_hi if y < 8 else ib_mid
            else:
                col = ib_mid
            _set(im, x, y, col)
    # Cedar eave fascia & exposed rhythmic rafter tails ('taruki') at y=11..13
    _fill(im, 1, 11, 31, 12, dw_out)
    _fill(im, 2, 12, 30, 13, dw_out)
    for tx in range(3, 29, 3):
        _set(im, tx, 11, cd_hi)
        _set(im, tx, 12, cd_mid)
    return im


def _make_km_awning_yoshizu_2x1() -> Image.Image:
    """32x16 Traditional Kyoto woven reed/bamboo eave shade canopy with indigo cloth border."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    dw_out, cd_hi = rc("darkwood", 0), rc("cedar", 5)
    st_lo, st_mid, st_hi = rc("straw", 2), rc("straw", 3), rc("straw", 5)
    nv_dk, nv_mid = rc("navy", 1), rc("navy", 3)

    _fill(im, 1, 4, 31, 5, dw_out)
    _fill(im, 1, 5, 31, 6, cd_hi)
    # Sloped woven reed mat (y=6..11) framed by indigo hem borders on left/right/bottom
    for y in range(6, 11):
        for x in range(1, 31):
            if x in (1, 2, 29, 30):
                col = nv_mid
            elif (x + y) % 3 == 0:
                col = st_hi
            elif x % 4 == 0:
                col = st_lo
            else:
                col = st_mid
            _set(im, x, y, col)
    _fill(im, 1, 11, 31, 12, nv_dk)
    _fill(im, 2, 12, 30, 13, dw_out)
    return im


def _make_km_sign_andon_1x1() -> Image.Image:
    """16x16 Wall-mounted Kyoto wooden lattice lantern sconce ('kake-andon')."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    dw_out, dw_dk, dw_mid = rc("darkwood", 0), rc("darkwood", 1), rc("darkwood", 3)
    cd_mid, cd_hi = rc("cedar", 3), rc("cedar", 5)

    # Mini cedar roof hood (x=3..13, y=2..5)
    _fill(im, 3, 2, 13, 5, dw_dk)
    _fill(im, 4, 3, 12, 4, cd_hi)
    # Glowing warm washi lantern box (x=4..12, y=5..13)
    _fill(im, 4, 5, 12, 14, dw_dk)
    _fill(im, 5, 6, 11, 12, rc("cream", 5))
    _fill(im, 6, 7, 10, 11, rc("yellow", 5))
    _set(im, 7, 8, rc("orange", 4))
    # Fine wood lattice crossbars over paper face
    _fill(im, 5, 9, 11, 10, cd_mid)
    _fill(im, 7, 6, 8, 12, cd_mid)
    # Bottom wooden pedestal bracket
    _fill(im, 3, 12, 13, 13, cd_hi)
    _fill(im, 4, 13, 12, 14, dw_mid)
    _fill(im, 5, 13, 11, 14, dw_out)
    return im


def _make_km_sign_kanban_v_1x2() -> Image.Image:
    """16x32 Carved dark keyaki/cedar vertical Kyoto machiya shop signboard ('kibori-kanban')."""
    im = Image.new("RGBA", (16, 32), TRANSPARENT)
    dw_out, dw_dk, dw_mid = rc("darkwood", 0), rc("darkwood", 1), rc("darkwood", 4)
    cd_mid, cd_hi = rc("cedar", 3), rc("cedar", 5)

    # Wrought-iron mounting brackets on left (x=0..4) at y=6 and y=24
    for by in (6, 24):
        _fill(im, 0, by, 4, by + 3, dw_dk)
        _fill(im, 1, by + 1, 3, by + 2, rc("ibushi", 4))
    # Little copper/ibushi rain cap atop wooden board (x=3..13, y=1..4)
    _fill(im, 3, 1, 13, 4, rc("ibushi", 0))
    _fill(im, 4, 2, 12, 3, rc("ibushi", 5))
    # Thick carved cedar plank (x=4..12, y=4..30)
    _fill(im, 4, 4, 12, 30, dw_dk)
    _fill(im, 5, 5, 11, 29, dw_mid)
    _fill(im, 5, 5, 6, 29, cd_mid)
    # Abstract gold/cream calligraphy strokes down center (zero real brand logos)
    for gy in (7, 11, 15, 19, 23):
        _fill(im, 7, gy, 10, gy + 2, rc("cream", 6))
        _set(im, 7, gy, rc("yellow", 5))
    # Red hanko seal mark at bottom corner
    _fill(im, 8, 26, 10, 28, rc("aka", 4))
    _fill(im, 4, 29, 12, 30, cd_hi)
    _fill(im, 11, 5, 12, 29, dw_out)
    return im


def _make_km_sign_gaku_2x1() -> Image.Image:
    """32x16 Horizontal lacquered timber 'gaku-kanban' inscribed shop plaque."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    dw_out, dw_lo, dw_mid = rc("darkwood", 0), rc("darkwood", 1), rc("darkwood", 3)
    cd_mid, cd_hi = rc("cedar", 4), rc("cedar", 6)
    gd_mid, gd_hi = rc("yellow", 4), rc("yellow", 5)

    _fill(im, 2, 3, 30, 13, dw_lo)
    _fill(im, 2, 12, 30, 13, dw_out)
    _fill(im, 3, 4, 29, 12, cd_mid)
    _fill(im, 3, 4, 29, 5, cd_hi)
    _fill(im, 4, 5, 28, 11, dw_lo)
    _fill(im, 5, 6, 27, 10, dw_mid)
    # Gold-leaf abstract calligraphy strokes + vermilion seal stamp
    for gx in (7, 12, 17, 21):
        _fill(im, gx, 6, gx + 3, 9, gd_mid)
        _set(im, gx, 6, gd_hi)
        _set(im, gx + 2, 9, dw_lo)
    _fill(im, 25, 7, 27, 9, rc("aka", 4))
    return im


def _make_km_prop_kemuridashi() -> Image.Image:
    """16x16 Grounded Kyoto machiya 'kemuridashi' raised wooden & kawara smoke-vent roof turret."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    ib_out, ib_mid, ib_hi = rc("ibushi", 0), rc("ibushi", 4), rc("ibushi", 6)
    dw_dk, cd_lo, cd_mid = rc("darkwood", 1), rc("cedar", 2), rc("cedar", 4)

    # Lead/ibushi flashing saddle base grounded onto roof (x=2..14, y=11..15)
    _fill(im, 2, 11, 14, 15, ib_out)
    _fill(im, 3, 12, 13, 14, ib_mid)
    # Louvered cedar turret body (x=3..13, y=6..12)
    _fill(im, 3, 6, 13, 12, dw_dk)
    _fill(im, 4, 7, 12, 11, cd_mid)
    for ly in (8, 10):
        _fill(im, 5, ly, 11, ly + 1, dw_dk)
        _fill(im, 5, ly - 1, 11, ly, cd_lo)
    # Mini overhanging ibushi kawara gable roof cap (x=1..15, y=2..7)
    _fill(im, 1, 3, 15, 7, ib_out)
    _fill(im, 2, 2, 14, 4, ib_hi)
    _fill(im, 2, 4, 14, 6, ib_mid)
    return im


def _make_km_prop_tenmado_2x1() -> Image.Image:
    """32x16 Grounded Kyoto machiya 'tenmado' cedar-framed frosted roof skylight monitor."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    ib_out, ib_mid = rc("ibushi", 0), rc("ibushi", 3)
    cd_lo, cd_hi = rc("cedar", 2), rc("cedar", 5)
    gl_mid, gl_hi = rc("glass", 4), rc("glass", 6)

    # Grounded ibushi tile flashing curb (x=2..30, y=3..14)
    _fill(im, 2, 3, 30, 14, ib_out)
    _fill(im, 3, 4, 29, 13, cd_lo)
    _fill(im, 3, 4, 29, 5, cd_hi)
    # Twin frosted wire-glass skylight bays with protective wooden protective bars
    for bx0, bx1 in ((4, 15), (17, 28)):
        _fill(im, bx0, 5, bx1, 12, gl_mid)
        _fill(im, bx0, 5, bx1, 6, gl_hi)
        for rx in range(bx0 + 2, bx1 - 1, 3):
            _fill(im, rx, 5, rx + 1, 12, cd_lo)
    _fill(im, 3, 12, 29, 13, ib_mid)
    return im


def _make_km_prop_hibukuro_vent() -> Image.Image:
    """16x16 Grounded white shikkui & ibushi-capped machiya 'hibukuro' kitchen chimney stack."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    ib_out, ib_mid, ib_hi = rc("ibushi", 0), rc("ibushi", 4), rc("ibushi", 6)
    wh_lo, wh_mid, wh_hi = rc("kinari", 3), rc("white", 5), rc("white", 6)

    # Grounded roof tile collar at y=11..15
    _fill(im, 3, 11, 13, 15, ib_out)
    _fill(im, 4, 12, 12, 14, ib_mid)
    # White shikkui lime-plaster square flue shaft (x=4..12, y=5..12)
    _fill(im, 4, 5, 12, 12, ib_out)
    _fill(im, 5, 6, 11, 12, wh_mid)
    _fill(im, 5, 6, 7, 12, wh_hi)
    _fill(im, 9, 6, 11, 12, wh_lo)
    # Small four-slope ibushi rain cap (x=3..13, y=2..6)
    _fill(im, 3, 2, 13, 6, ib_out)
    _fill(im, 4, 3, 12, 5, ib_hi)
    _fill(im, 4, 4, 12, 5, ib_mid)
    return im


def _make_km_prop_lantern_turret() -> Image.Image:
    """16x16 Grounded Kyoto wooden roof/eave beacon lantern ('roji-andon' turret on stone/tile base)."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    dw_dk, cd_mid, cd_hi = rc("darkwood", 1), rc("cedar", 3), rc("cedar", 5)
    ib_out, ib_hi = rc("ibushi", 0), rc("ibushi", 5)

    # Grounded stone/tile pedestal base (x=3..13, y=11..15)
    _fill(im, 3, 11, 13, 15, ib_out)
    _fill(im, 4, 12, 12, 14, rc("stone", 4))
    _fill(im, 4, 12, 12, 13, rc("stone", 5))
    # Timber post & glowing warm paper lantern box (x=4..12, y=4..12)
    _fill(im, 4, 4, 12, 12, dw_dk)
    _fill(im, 5, 5, 11, 10, rc("cream", 5))
    _fill(im, 6, 6, 10, 9, rc("yellow", 5))
    _fill(im, 5, 7, 11, 8, cd_mid)
    _fill(im, 5, 10, 11, 11, cd_hi)
    # Copper/ibushi pyramidal cap (x=3..13, y=2..5)
    _fill(im, 3, 2, 13, 5, ib_out)
    _fill(im, 4, 3, 12, 4, ib_hi)
    return im


def build_kyoto_machiya() -> dict[str, tuple[Image.Image, str, str]]:
    p = "jpc_km_"
    out: dict[str, tuple[Image.Image, str, str]] = {}

    # 1. Deep ibushi/kawara traditional sloped clay tile roof (10 tiles)
    kawara_roof = make_sloped_roof_set("ibushi", "kawara", pattern="kawara")
    _polish_machiya_kawara_roof(kawara_roof)
    for k, im in kawara_roof.items():
        out[f"{p}roof_kawara_{k}"] = (
            im,
            "structural",
            "Kyoto machiya deep ibushi/kawara sloped clay tile roof",
        )

    # 2a. Dark cedar koushi & charred timber machiya wall (7 tiles: `darkwood`/`cedar`/`wood`)
    wall_koushi = make_wall_set("darkwood", "cedar", texture="wood_siding", plinth_ramp="stone")
    dw_lo, dw_mid, dw_hi = rc("darkwood", 1), rc("darkwood", 3), rc("darkwood", 5)
    wd_mid = rc("wood", 4)
    cd_lo, cd_mid, cd_hi = rc("cedar", 2), rc("cedar", 4), rc("cedar", 5)
    for k, im in wall_koushi.items():
        is_gf = k.startswith("gf_")
        y_end = 11 if is_gf else 15
        x0 = 2 if k.endswith("_l") else 0
        x1 = 14 if k.endswith("_r") else 16
        # Vertical shitami-ita dark cedar battens
        for y in range(2, y_end):
            for x in range(x0, x1):
                if x % 4 == 0:
                    _set(im, x, y, dw_lo)
                elif x % 4 == 1:
                    _set(im, x, y, dw_hi if (x + y) % 5 != 0 else wd_mid)
                else:
                    _set(im, x, y, dw_mid)
        _fill(im, x0, 2, x1, 3, cd_mid)
        if not is_gf:
            _fill(im, x0, 13, x1, 14, cd_lo)
        else:
            for sx in range(x0, x1, 5):
                _set(im, sx, 12, rc("stone", 6))
                _set(im, sx, 13, rc("stone", 1))
        if k == "mB":
            _fill(im, 7, 2, 9, 14, cd_mid)
            _fill(im, 7, 2, 8, 14, cd_hi)
    for k, im in wall_koushi.items():
        out[f"{p}wall_koushi_{k}"] = (
            im,
            "structural",
            "Kyoto machiya dark cedar koushi & vertical batten timber wall",
        )

    # 2b. White shikkui lime-plaster machiya/kura wall with exposed darkwood timber posts (7 tiles)
    wall_shikkui = make_wall_set("white", "darkwood", texture="stucco", plinth_ramp="stone")
    for k, im in wall_shikkui.items():
        is_gf = k.startswith("gf_")
        y_end = 11 if is_gf else 15
        x0 = 2 if k.endswith("_l") else 0
        x1 = 14 if k.endswith("_r") else 16
        # Warm kinari lime-plaster Undertone along lower edge + crisp cedar/darkwood nuki tie beam
        _fill(im, x0, 2, x1, 3, rc("cedar", 3))
        _fill(im, x0, y_end - 1, x1, y_end, rc("kinari", 3))
        if k == "mB":
            # Exposed darkwood hashira vertical post dividing shikkui bays
            _fill(im, 7, 2, 9, y_end, rc("darkwood", 2))
            _fill(im, 7, 2, 8, y_end, rc("cedar", 3))
    for k, im in wall_shikkui.items():
        out[f"{p}wall_shikkui_{k}"] = (
            im,
            "structural",
            "Kyoto machiya white shikkui lime-plaster & cedar timber wall",
        )

    # 3. Windows (5 parts)
    out[f"{p}win_mushiko"] = (
        _make_km_win_mushiko_1x1(),
        "window",
        "Kyoto machiya 2F white plaster mushiko-mado lattice window 1x1",
    )
    out[f"{p}win_mushiko_2x1"] = (
        _make_km_win_mushiko_2x1(),
        "window",
        "Kyoto machiya wide 2F white plaster mushiko-mado window 2x1",
    )
    out[f"{p}win_koushi"] = (
        _make_km_win_koushi(lit=False),
        "window",
        "Kyoto machiya fine dark cedar koushi wooden lattice window",
    )
    out[f"{p}win_koushi_lit"] = (
        _make_km_win_koushi(lit=True),
        "window",
        "Evening lantern-lit Kyoto machiya cedar koushi lattice window",
    )
    out[f"{p}win_sudare"] = (
        _make_km_win_sudare(),
        "window",
        "Kyoto machiya 2F window with rolled bamboo sudare sun-screen",
    )

    # 4. Doors (4 parts)
    out[f"{p}door_koushido_1x1"] = (
        _make_km_door_koushido_1x1(),
        "door_cavity",
        "Kyoto machiya single sliding cedar lattice entrance door 1x1",
    )
    out[f"{p}door_machiya_2x1"] = (
        _make_km_door_machiya_2x1(),
        "door_cavity",
        "Kyoto machiya double sliding cedar lattice shop entrance 2x1",
    )
    out[f"{p}door_noren_indigo_2x1"] = (
        _make_km_door_noren_2x1("navy", "white"),
        "door_cavity",
        "Kyoto machiya entrance with indigo dyed linen noren curtain 2x1",
    )
    out[f"{p}door_noren_aka_2x1"] = (
        _make_km_door_noren_2x1("aka", "cream"),
        "door_cavity",
        "Kyoto machiya entrance with vermilion noren curtain 2x1",
    )

    # 5. Awnings / Pent Canopies (2 parts)
    out[f"{p}awning_hisashi_2x1"] = (
        _make_km_awning_hisashi_2x1(),
        "prop_addon",
        "Kyoto machiya ibushi tile & cedar rafter hisashi pent-roof 2x1",
    )
    out[f"{p}awning_yoshizu_2x1"] = (
        _make_km_awning_yoshizu_2x1(),
        "prop_addon",
        "Kyoto machiya woven reed eave sun-canopy with indigo border 2x1",
    )

    # 6. Wooden Lanterns & Carved Kanban Signs (3 parts)
    out[f"{p}sign_andon_1x1"] = (
        _make_km_sign_andon_1x1(),
        "prop_addon",
        "Kyoto wall-mounted wooden lattice lantern sconce (kake-andon) 1x1",
    )
    out[f"{p}sign_kanban_v_1x2"] = (
        _make_km_sign_kanban_v_1x2(),
        "prop_addon",
        "Kyoto carved darkwood vertical shop signboard (kibori-kanban) 1x2",
    )
    out[f"{p}sign_gaku_2x1"] = (
        _make_km_sign_gaku_2x1(),
        "prop_addon",
        "Kyoto horizontal lacquered cedar inscribed shop plaque (gaku-kanban) 2x1",
    )

    # 7. Grounded Rooftop Props (4 parts)
    out[f"{p}prop_kemuridashi"] = (
        _make_km_prop_kemuridashi(),
        "prop_addon",
        "Grounded Kyoto machiya kemuridashi wooden/kawara rooftop smoke vent",
    )
    out[f"{p}prop_tenmado_2x1"] = (
        _make_km_prop_tenmado_2x1(),
        "prop_addon",
        "Grounded Kyoto machiya cedar-framed frosted roof skylight 2x1",
    )
    out[f"{p}prop_hibukuro_vent"] = (
        _make_km_prop_hibukuro_vent(),
        "prop_addon",
        "Grounded Kyoto white shikkui & ibushi hibukuro chimney stack",
    )
    out[f"{p}prop_lantern_turret"] = (
        _make_km_prop_lantern_turret(),
        "prop_addon",
        "Grounded Kyoto wooden roji-andon roof/eave beacon lantern",
    )
    return out


# ===========================================================================
# DISTRICT 3: `tokyo_zakkyo` (`jpc_tz_*`, 42 parts)
# ===========================================================================

def _make_tz_win_balc() -> Image.Image:
    """16x16 Tokyo zakkyo-biru projecting steel balcony window with safety rail & glass door."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    st_out, st_lo, st_mid, st_hi = rc("steel", 0), rc("steel", 2), rc("steel", 4), rc("steel", 6)
    gl_dk, gl_mid, gl_hi = rc("glass", 1), rc("glass", 3), rc("glass", 6)

    # Recessed sliding aluminum glass door behind balcony (x=2..14, y=1..10)
    _fill(im, 2, 1, 14, 10, st_out)
    _fill(im, 3, 2, 13, 9, gl_mid)
    _fill(im, 3, 2, 13, 4, gl_dk)
    _fill(im, 7, 2, 9, 9, st_mid)
    _set(im, 4, 6, gl_hi)
    _set(im, 5, 5, gl_hi)
    _set(im, 10, 6, gl_hi)

    # Galvanized steel vertical-bar balcony rail & concrete slab lip (x=0..16, y=8..16)
    _fill(im, 0, 8, 16, 9, st_out)
    _fill(im, 1, 9, 15, 10, st_hi)
    _fill(im, 0, 9, 16, 14, st_out)
    for bx in range(2, 15, 2):
        _fill(im, bx, 10, bx + 1, 13, st_mid)
        _fill(im, bx + 1, 10, min(15, bx + 2), 13, gl_dk)
    _fill(im, 0, 13, 16, 15, rc("concrete", 5))
    _fill(im, 0, 14, 16, 15, rc("concrete", 2))
    _fill(im, 0, 15, 16, 16, st_out)
    return im


def _make_tz_win_lit() -> Image.Image:
    """16x16 Late-night Tokyo zakkyo upper-floor bar/karaoke lit window with neon border accent."""
    im = make_window_overlay("steel", "glass", style="casement", sill_ramp="white", lit=True)
    # Vibrant urban neon top tube & warm table glow inside
    _fill(im, 4, 3, 12, 4, rc("pink", 4))
    _fill(im, 4, 9, 7, 12, rc("orange", 4))
    _fill(im, 9, 9, 12, 12, rc("orange", 4))
    return im


def _make_tz_win_curtain_2x1() -> Image.Image:
    """32x16 Dense urban 2F/3F zakkyo commercial cafe/salon glazed curtain window bay."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_mid, st_hi = rc("steel", 0), rc("steel", 3), rc("steel", 6)
    tl_mid, tl_hi = rc("tile", 4), rc("tile", 6)
    gl_dk, gl_mid, gl_hi = rc("glass", 1), rc("glass", 3), rc("glass", 6)

    _fill(im, 1, 1, 31, 15, st_out)
    _fill(im, 2, 2, 30, 3, tl_hi)
    _fill(im, 2, 3, 30, 13, gl_mid)
    _fill(im, 2, 3, 30, 5, gl_dk)
    # Subtle warm pendant lights visible inside 2F tenant space
    for lx in (6, 12, 19, 25):
        _set(im, lx, 6, rc("yellow", 5))
        _set(im, lx, 7, rc("orange", 4))
    # Three crisp aluminum vertical mullions
    for mx in (10, 16, 22):
        _fill(im, mx, 3, mx + 1, 13, st_mid)
    for k in range(4):
        _set(im, 4 + k, 11 - k, gl_hi)
        _set(im, 18 + k, 11 - k, gl_hi)
    _fill(im, 1, 13, 31, 14, st_hi)
    _fill(im, 1, 14, 31, 15, tl_mid)
    return im


def _make_tz_door_konbini_2x1() -> Image.Image:
    """32x16 1F Tokyo 24h konbini bright glass automatic portal with multi-band fascia (zero logos)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_lo, st_mid, st_hi = rc("steel", 0), rc("steel", 2), rc("steel", 4), rc("steel", 6)
    wh_mid, wh_hi = rc("white", 5), rc("white", 6)
    gl_dk, gl_mid, gl_top = rc("glass", 1), rc("glass", 3), rc("glass", 6)

    _fill(im, 1, 0, 31, 16, st_out)
    # Illuminated generic konbini header fascia (orange / white / green / blue crisp stripes)
    _fill(im, 2, 1, 30, 5, wh_hi)
    _fill(im, 2, 1, 30, 2, rc("orange", 4))
    _fill(im, 2, 3, 30, 4, rc("green", 4))
    _fill(im, 2, 4, 30, 5, rc("teal", 4))
    _fill(im, 2, 5, 30, 6, st_lo)

    # Automatic sliding glass doors (x=3..29, y=6..14)
    _fill(im, 3, 6, 29, 14, gl_mid)
    _fill(im, 3, 6, 29, 7, gl_dk)
    _fill(im, 4, 11, 14, 14, wh_mid)
    _fill(im, 18, 11, 28, 14, wh_mid)
    _fill(im, 3, 6, 4, 14, st_hi)
    _fill(im, 28, 6, 29, 14, st_hi)
    _fill(im, 15, 6, 17, 14, st_mid)
    _fill(im, 16, 6, 17, 14, st_out)
    _fill(im, 4, 9, 15, 10, rc("teal", 5))
    _fill(im, 17, 9, 28, 10, rc("teal", 5))
    for k in range(3):
        _set(im, 6 + k, 8 - k, gl_top)
        _set(im, 20 + k, 8 - k, gl_top)

    # Flush entrance mat & threshold at y=14..15
    _fill(im, 1, 14, 31, 15, st_hi)
    _fill(im, 6, 14, 26, 15, rc("pavement", 2))
    _fill(im, 1, 15, 31, 16, st_out)
    return im


def _make_tz_door_clinic_2x1() -> Image.Image:
    """32x16 1F Tokyo urban clinic / pharmacy clean white & glass portal with abstract cross."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_mid, st_hi = rc("steel", 0), rc("steel", 4), rc("steel", 6)
    wh_lo, wh_hi = rc("white", 4), rc("white", 6)
    bl_mid, bl_hi = rc("blue", 3), rc("blue", 5)
    gl_mid, gl_hi, gl_top = rc("glass", 4), rc("glass", 5), rc("glass", 6)

    _fill(im, 1, 0, 31, 16, st_out)
    # Crisp white clinical fascia with soft blue band & tiny green/blue plus mark
    _fill(im, 2, 1, 30, 5, wh_hi)
    _fill(im, 2, 4, 30, 5, bl_mid)
    _fill(im, 5, 1, 6, 4, rc("teal", 3))
    _fill(im, 4, 2, 7, 3, rc("teal", 3))
    _fill(im, 10, 2, 26, 3, bl_hi)

    # Frosted & clear double automatic glass leaves
    _fill(im, 3, 6, 29, 14, gl_mid)
    _fill(im, 4, 10, 15, 13, gl_hi)
    _fill(im, 17, 10, 28, 13, gl_hi)
    _fill(im, 15, 6, 17, 14, st_mid)
    _fill(im, 3, 6, 4, 14, wh_lo)
    _fill(im, 28, 6, 29, 14, wh_lo)
    _set(im, 7, 8, gl_top)
    _set(im, 21, 8, gl_top)

    _fill(im, 1, 14, 31, 15, wh_hi)
    _fill(im, 1, 15, 31, 16, st_out)
    return im


def _make_tz_door_izakaya_1x1() -> Image.Image:
    """16x16 Narrow Tokyo zakkyo 1F stair/basement izakaya portal with glowing red chochin & directory."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    st_out, st_mid, st_hi = rc("steel", 0), rc("steel", 3), rc("steel", 5)
    dw_mid, cd_hi = rc("darkwood", 3), rc("cedar", 5)

    # Narrow concrete/steel zakkyo lobby portal frame
    _fill(im, 1, 0, 15, 16, st_out)
    _fill(im, 2, 1, 14, 2, st_hi)
    _fill(im, 2, 2, 14, 14, dw_mid)

    # Illuminated multi-tenant directory board on left jamb (x=2..5, y=3..11)
    _fill(im, 2, 3, 5, 11, rc("white", 6))
    for ty, col in ((4, rc("red", 3)), (6, rc("blue", 4)), (8, rc("yellow", 4)), (10, rc("teal", 3))):
        _fill(im, 3, ty, 4, ty + 1, col)

    # Recessed warm stairway/izakaya wood-glass doorway on right (x=6..13, y=3..14)
    _fill(im, 6, 3, 13, 14, rc("wood", 2))
    _fill(im, 7, 4, 12, 12, rc("orange", 3))
    _fill(im, 7, 4, 12, 6, rc("red", 3))      # mini red entrance noren
    # Glowing red chochin lantern hung at right post (x=11..14, y=6..10)
    _fill(im, 11, 6, 14, 10, rc("red", 4))
    _set(im, 12, 7, rc("yellow", 5))
    _set(im, 12, 8, cd_hi)

    # Flush granite step at y=14..15
    _fill(im, 1, 14, 15, 15, st_mid)
    _fill(im, 1, 15, 15, 16, st_out)
    return im


def _make_tz_awning_steel_2x1() -> Image.Image:
    """32x16 Cantilevered Tokyo brushed-steel & tinted glass entrance canopy with tie rods."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_lo, st_mid, st_hi = rc("steel", 0), rc("steel", 2), rc("steel", 4), rc("steel", 6)
    gl_mid, gl_hi = rc("glass", 3), rc("glass", 6)

    # Wall ledger & diagonal steel tension tie-rods connected cleanly to canopy deck
    _fill(im, 1, 4, 31, 6, st_out)
    for rx in (5, 26):
        _fill(im, rx, 2, rx + 2, 6, st_out)
        _set(im, rx + 1, 3, st_hi)
    # 3/4 smoked glass & steel box canopy (y=6..11) + bright white under-canopy LED line
    _fill(im, 1, 6, 31, 12, st_out)
    _fill(im, 2, 6, 30, 7, st_hi)
    _fill(im, 2, 7, 30, 10, gl_mid)
    for sx in (10, 16, 22):
        _fill(im, sx, 7, sx + 1, 10, st_mid)
    _set(im, 5, 8, gl_hi)
    _set(im, 19, 8, gl_hi)
    _fill(im, 2, 10, 30, 11, rc("white", 6))
    _fill(im, 2, 11, 30, 12, st_lo)
    return im


def _make_tz_sign_stacked_1x2(palette_boxes: list[tuple[str, str]]) -> Image.Image:
    """16x32 Iconic Tokyo zakkyo-biru 4-tier stacked multi-tenant vertical projecting sleeve sign."""
    im = Image.new("RGBA", (16, 32), TRANSPARENT)
    st_out, st_mid, st_hi = rc("steel", 0), rc("steel", 3), rc("steel", 6)

    # Continuous steel spine frame (x=3..13, y=1..31) + 3 left wall-mount brackets (x=0..4)
    _fill(im, 3, 1, 13, 31, st_out)
    for by in (4, 15, 25):
        _fill(im, 0, by, 4, by + 3, st_out)
        _fill(im, 1, by + 1, 3, by + 2, st_hi)
    _fill(im, 4, 1, 12, 2, st_mid)

    # 4 distinct stacked illuminated tenant lightboxes separated by 1px steel dividers
    box_spans = [(2, 8), (9, 15), (16, 22), (23, 30)]
    for (y0, y1), (bg_r, fg_r) in zip(box_spans, palette_boxes):
        _fill(im, 4, y0, 12, y1, rc(bg_r, 3))
        _fill(im, 4, y0, 12, y0 + 1, rc(bg_r, -1))
        # Abstract crisp pixel glyph inside tenant box (zero real brand logos)
        _fill(im, 6, y0 + 2, 10, y0 + 3, rc(fg_r, -1))
        _fill(im, 6, y0 + 4, 9, min(y1 - 1, y0 + 5), rc(fg_r, -1))
    return im


def _make_tz_sign_neon_1x2() -> Image.Image:
    """16x32 Tokyo night-district glowing neon blade sign (navy/pink/yellow tubes)."""
    im = make_sign_overlay("navy", "pink", width_tiles=1, height_tiles=2, vertical=True)
    st_out, st_hi = rc("steel", 0), rc("steel", 5)
    for by in (5, 24):
        _fill(im, 0, by, 4, by + 3, st_out)
        _fill(im, 1, by + 1, 3, by + 2, st_hi)
    # Twin vertical glowing neon border tubes (pink & yellow)
    _fill(im, 4, 2, 5, 30, rc("pink", 4))
    _fill(im, 11, 2, 12, 30, rc("yellow", 5))
    return im


def _make_tz_sign_fascia_2x1() -> Image.Image:
    """32x16 Multi-tenant horizontal zakkyo acrylic lightbox fascia sign (3 divided panels)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_hi = rc("steel", 0), rc("steel", 6)

    _fill(im, 1, 3, 31, 13, st_out)
    _fill(im, 2, 3, 30, 4, st_hi)
    # Panel 1 (crimson/white), Panel 2 (white/blue), Panel 3 (yellow/navy)
    _fill(im, 2, 4, 11, 12, rc("red", 3))
    _fill(im, 4, 6, 9, 10, rc("white", 6))
    _fill(im, 12, 4, 21, 12, rc("white", 6))
    _fill(im, 14, 6, 19, 8, rc("blue", 3))
    _fill(im, 14, 9, 18, 10, rc("teal", 3))
    _fill(im, 22, 4, 30, 12, rc("yellow", 4))
    _fill(im, 24, 6, 28, 10, rc("navy", 2))
    return im


def _make_tz_prop_water_tank() -> Image.Image:
    """16x16 Elevated Tokyo FRP panel rooftop water tank with steel frame & maintenance ladder."""
    im = make_rooftop_prop("water_tank", main_ramp="steel", accent_ramp="coolwhite")
    st_out, st_hi = rc("steel", 0), rc("steel", 5)
    cw_lo, cw_hi = rc("coolwhite", 2), rc("white", 6)
    # Crisp FRP modular panel grid ribs + side inspection ladder + grounded cross-beam
    _fill(im, 4, 3, 12, 4, cw_hi)
    _fill(im, 7, 3, 8, 12, cw_lo)
    _fill(im, 12, 4, 14, 14, st_out)
    for ly in (5, 7, 9, 11):
        _set(im, 13, ly, st_hi)
    _fill(im, 3, 14, 14, 15, st_out)
    return im


def _make_tz_prop_billboard_2x1() -> Image.Image:
    """32x16 Grounded Tokyo rooftop steel-truss illuminated billboard (zero brand logos)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_lo, st_mid, st_hi = rc("steel", 0), rc("steel", 2), rc("steel", 4), rc("steel", 6)
    wh_hi = rc("white", 6)

    # Top floodlight arms attached to frame (y=0..2)
    for lx in (6, 15, 24):
        _fill(im, lx, 0, lx + 2, 2, st_out)
        _set(im, lx, 0, rc("yellow", 5))

    # Main billboard frame (x=2..30, y=1..12)
    _fill(im, 2, 1, 30, 12, st_out)
    _fill(im, 3, 2, 29, 11, st_hi)
    # Bold urban split graphic: electric blue left block + white/crimson/yellow right bars
    _fill(im, 4, 3, 13, 10, rc("blue", 3))
    _fill(im, 4, 3, 13, 4, rc("blue", 5))
    _fill(im, 6, 5, 11, 8, rc("yellow", 5))
    _fill(im, 13, 3, 28, 10, wh_hi)
    _fill(im, 15, 4, 26, 6, rc("red", 3))
    _fill(im, 15, 7, 23, 8, rc("navy", 2))
    _fill(im, 15, 9, 26, 10, rc("teal", 4))

    # Grounded steel truss legs & cross-brace down to y=15
    _fill(im, 5, 12, 8, 16, st_out)
    _fill(im, 6, 12, 7, 15, st_mid)
    _fill(im, 24, 12, 27, 16, st_out)
    _fill(im, 25, 12, 26, 15, st_mid)
    _fill(im, 8, 13, 24, 14, st_lo)
    _fill(im, 4, 14, 9, 16, st_out)
    _fill(im, 5, 14, 8, 15, st_hi)
    _fill(im, 23, 14, 28, 16, st_out)
    _fill(im, 24, 14, 27, 15, st_hi)
    return im


def _make_tz_prop_chiller_2x1() -> Image.Image:
    """32x16 Grounded Tokyo commercial twin-fan rooftop HVAC chiller unit on steel skid."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_lo, st_mid, st_hi = rc("steel", 0), rc("steel", 2), rc("steel", 4), rc("steel", 6)
    cw_mid, cw_hi = rc("coolwhite", 3), rc("coolwhite", 5)

    # Continuous steel skid base at y=13..15
    _fill(im, 2, 13, 30, 15, st_out)
    _fill(im, 3, 13, 29, 14, st_mid)
    # 3/4 cabinet enclosure (x=3..29, y=3..13)
    _fill(im, 3, 3, 29, 13, st_out)
    _fill(im, 4, 4, 28, 9, cw_hi)      # 3/4 top deck with twin dark circular fan shrouds
    for fx in (6, 18):
        _fill(im, fx, 5, fx + 8, 8, st_out)
        _fill(im, fx + 1, 5, fx + 7, 8, st_lo)
        _set(im, fx + 3, 6, st_hi)
        _set(im, fx + 4, 7, st_mid)
    # Louvered front service panels (y=9..13)
    _fill(im, 4, 9, 28, 13, cw_mid)
    for lx in (5, 11, 17, 23):
        _fill(im, lx, 10, lx + 4, 12, st_lo)
    return im


def build_tokyo_zakkyo() -> dict[str, tuple[Image.Image, str, str]]:
    p = "jpc_tz_"
    out: dict[str, tuple[Image.Image, str, str]] = {}

    # 1. Flat concrete parapet roof deck 9-slice (10 tiles: `pavement`/`concrete`/`white`)
    deck = make_parapet_deck_9slice(
        "pavement", "concrete", deck_style="concrete", parapet_thick=3, trim_ramp="white",
    )
    for k in ("n", "s"):
        y_cop = 1 if k == "n" else 12
        _set(deck[k], 7, y_cop, rc("concrete", 3))
        _set(deck[k], 15, y_cop, rc("concrete", 3))
    # Rooftop access drain / membrane hatch detail on cB
    _fill(deck["cB"], 4, 4, 12, 12, rc("pavement", 2))
    _fill(deck["cB"], 5, 5, 11, 11, rc("concrete", 4))
    _fill(deck["cB"], 6, 6, 10, 10, rc("pavement", 3))
    _set(deck["cB"], 7, 7, rc("white", 5))
    for k, im in deck.items():
        out[f"{p}deck_conc_{k}"] = (
            im,
            "structural",
            "Tokyo zakkyo-biru flat waterproof concrete parapet roof deck",
        )

    # 2a. Glazed ceramic mosaic tile zakkyo-biru wall (7 tiles: `white`/`tile`/`concrete`)
    wall_ceramic = make_wall_set("white", "concrete", texture="tile_grid", plinth_ramp="pavement")
    # Crisp cool blue-gray ceramic tile joint accents & glossy highlights on mB
    for k, im in wall_ceramic.items():
        is_gf = k.startswith("gf_")
        y_end = 11 if is_gf else 15
        x0 = 2 if k.endswith("_l") else 0
        x1 = 14 if k.endswith("_r") else 16
        _fill(im, x0, 1, x1, 2, rc("tile", 4))
        for ty in range(3, y_end, 4):
            for tx in range(x0, x1, 4):
                _set(im, tx, ty, rc("tile", 5))
    for k, im in wall_ceramic.items():
        out[f"{p}wall_ceramic_{k}"] = (
            im,
            "structural",
            "Tokyo zakkyo-biru glazed white & blue-gray ceramic tile wall",
        )

    # 2b. Dense urban architectural tiled concrete & glass-spandrel zakkyo wall (7 tiles)
    wall_conc = make_wall_set("concrete", "pavement", texture="concrete_panel", plinth_ramp="pavement")
    # Dark glazed spandrel strip along upper transom of each floor
    for k, im in wall_conc.items():
        x0 = 2 if k.endswith("_l") else 0
        x1 = 14 if k.endswith("_r") else 16
        _fill(im, x0, 2, x1, 4, rc("tile", 2))
        _set(im, x0 + 2, 2, rc("glass", 5))
    for k, im in wall_conc.items():
        out[f"{p}wall_conc_{k}"] = (
            im,
            "structural",
            "Tokyo zakkyo-biru architectural precast concrete & glazed spandrel wall",
        )

    # 3. Windows (5 parts)
    out[f"{p}win_balc"] = (_make_tz_win_balc(), "window", "Tokyo zakkyo projecting steel balcony window")
    ribbon = make_window_overlay("steel", "glass", style="ribbon", sill_ramp="white", lit=False)
    out[f"{p}win_ribbon"] = (ribbon, "window", "Tokyo zakkyo horizontal aluminum & glass ribbon window")
    out[f"{p}win_lit"] = (_make_tz_win_lit(), "window", "Late-night Tokyo zakkyo warm-lit bar/office window")
    out[f"{p}win_curtain_2x1"] = (
        _make_tz_win_curtain_2x1(),
        "window",
        "Tokyo zakkyo 2F commercial cafe/salon glazed curtain window 2x1",
    )
    louver = make_window_overlay("steel", "glass", style="louver", sill_ramp="concrete", lit=False)
    out[f"{p}win_louver"] = (louver, "window", "Tokyo zakkyo stairwell steel louver & fire window")

    # 4. 1F Portals / Doors (3 parts)
    out[f"{p}door_konbini_2x1"] = (
        _make_tz_door_konbini_2x1(),
        "door_cavity",
        "Tokyo 1F konbini bright automatic glass portal 2x1",
    )
    out[f"{p}door_clinic_2x1"] = (
        _make_tz_door_clinic_2x1(),
        "door_cavity",
        "Tokyo 1F urban clinic/pharmacy clean white & glass portal 2x1",
    )
    out[f"{p}door_izakaya_1x1"] = (
        _make_tz_door_izakaya_1x1(),
        "door_cavity",
        "Tokyo zakkyo 1F tenant stair & basement izakaya lantern portal 1x1",
    )

    # 5. Awnings / Canopies (2 parts)
    out[f"{p}awning_steel_2x1"] = (
        _make_tz_awning_steel_2x1(),
        "prop_addon",
        "Tokyo cantilevered steel & smoked-glass entrance canopy 2x1",
    )
    out[f"{p}awning_konbini_2x1"] = (
        make_awning_overlay("blue", "white", width_tiles=2, striped=True),
        "prop_addon",
        "Tokyo urban blue/white striped vinyl storefront awning 2x1",
    )

    # 6. Stacked Vertical Neon & Multi-Tenant Signs (4 parts)
    out[f"{p}sign_stack_1x2"] = (
        _make_tz_sign_stacked_1x2([("red", "white"), ("yellow", "navy"), ("blue", "white"), ("pink", "white")]),
        "prop_addon",
        "Tokyo zakkyo 4-tier stacked multi-tenant vertical projecting sign A 1x2",
    )
    out[f"{p}sign_stack_b_1x2"] = (
        _make_tz_sign_stacked_1x2([("teal", "white"), ("white", "red"), ("orange", "white"), ("navy", "yellow")]),
        "prop_addon",
        "Tokyo zakkyo 4-tier stacked multi-tenant vertical projecting sign B 1x2",
    )
    out[f"{p}sign_neon_1x2"] = (
        _make_tz_sign_neon_1x2(),
        "prop_addon",
        "Tokyo night-district glowing vertical neon blade sign 1x2",
    )
    out[f"{p}sign_fascia_2x1"] = (
        _make_tz_sign_fascia_2x1(),
        "prop_addon",
        "Tokyo zakkyo 3-panel multi-tenant horizontal lightbox fascia 2x1",
    )

    # 7. Grounded Rooftop Props (4 parts)
    out[f"{p}prop_water_tank"] = (
        _make_tz_prop_water_tank(),
        "prop_addon",
        "Grounded Tokyo elevated FRP panel rooftop water tank",
    )
    out[f"{p}prop_penthouse_2x2"] = (
        make_rooftop_prop("penthouse_2x2", main_ramp="concrete", accent_ramp="pavement"),
        "prop_addon",
        "Grounded Tokyo zakkyo concrete elevator/stair penthouse (touya) 2x2",
    )
    out[f"{p}prop_billboard_2x1"] = (
        _make_tz_prop_billboard_2x1(),
        "prop_addon",
        "Grounded Tokyo rooftop steel-truss illuminated billboard 2x1",
    )
    out[f"{p}prop_chiller_2x1"] = (
        _make_tz_prop_chiller_2x1(),
        "prop_addon",
        "Grounded Tokyo commercial twin-fan rooftop HVAC chiller 2x1",
    )
    return out


# ===========================================================================
# 2-Layer `LayeredTileAtlas` Assembly Verification & 2x QA Contact Sheet
# ===========================================================================

def _verify_district_assembly(district: str, lib: ModernPartLibrary) -> Image.Image:
    """Compile a full 2-layer sample building per district to prove complete composability."""
    atlas = LayeredTileAtlas()
    if district == "shotengai_showa":
        spec: dict[str, Any] = {
            "id": "qa_shotengai_showa",
            "width": 6,
            "height": 6,
            "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
            "stamps": [
                {"macro": "wall_span", "x": 0, "y": 0, "w": 6, "left": "jpc_ss_roof_tin_ridge_l", "mids": ["jpc_ss_roof_tin_ridge_m"], "right": "jpc_ss_roof_tin_ridge_r"},
                {"macro": "wall_span", "x": 0, "y": 1, "w": 6, "left": "jpc_ss_roof_tin_slope_l", "mids": ["jpc_ss_roof_tin_slope_mA", "jpc_ss_roof_tin_slope_mB"], "right": "jpc_ss_roof_tin_slope_r"},
                {"macro": "wall_span", "x": 0, "y": 2, "w": 6, "left": "jpc_ss_roof_tin_eave_l", "mids": ["jpc_ss_roof_tin_eave_m"], "right": "jpc_ss_roof_tin_eave_r"},
                {"macro": "wall_span", "x": 0, "y": 3, "w": 6, "left": "jpc_ss_wall_tin_l", "mids": ["jpc_ss_wall_tin_mA", "jpc_ss_wall_tin_mB"], "right": "jpc_ss_wall_tin_r"},
                {"macro": "wall_span", "x": 0, "y": 4, "w": 6, "left": "jpc_ss_wall_mortar_l", "mids": ["jpc_ss_wall_mortar_mA", "jpc_ss_wall_mortar_mB"], "right": "jpc_ss_wall_mortar_r"},
                {"macro": "wall_span", "x": 0, "y": 5, "w": 6, "left": "jpc_ss_wall_mortar_gf_l", "mids": ["jpc_ss_wall_mortar_gf_m"], "right": "jpc_ss_wall_mortar_gf_r"},
                {"part": "jpc_ss_prop_antenna", "x": 1, "y": 1},
                {"part": "jpc_ss_prop_ac", "x": 4, "y": 1},
                {"part": "jpc_ss_win_sash", "x": 1, "y": 3},
                {"part": "jpc_ss_win_sash_lit", "x": 3, "y": 3},
                {"part": "jpc_ss_sign_vert_red_1x2", "x": 5, "y": 3},
                {"part": "jpc_ss_sign_fascia_2x1", "x": 1, "y": 4},
                {"part": "jpc_ss_awning_red_2x1", "x": 3, "y": 4},
                {"part": "jpc_ss_door_ramen_noren_2x1", "x": 1, "y": 5},
                {"part": "jpc_ss_win_ramen_2x1", "x": 3, "y": 5},
            ],
        }
    elif district == "kyoto_machiya":
        spec = {
            "id": "qa_kyoto_machiya",
            "width": 6,
            "height": 6,
            "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
            "stamps": [
                {"macro": "wall_span", "x": 0, "y": 0, "w": 6, "left": "jpc_km_roof_kawara_ridge_l", "mids": ["jpc_km_roof_kawara_ridge_m"], "right": "jpc_km_roof_kawara_ridge_r"},
                {"macro": "wall_span", "x": 0, "y": 1, "w": 6, "left": "jpc_km_roof_kawara_slope_l", "mids": ["jpc_km_roof_kawara_slope_mA", "jpc_km_roof_kawara_slope_mB"], "right": "jpc_km_roof_kawara_slope_r"},
                {"macro": "wall_span", "x": 0, "y": 2, "w": 6, "left": "jpc_km_roof_kawara_eave_l", "mids": ["jpc_km_roof_kawara_eave_m"], "right": "jpc_km_roof_kawara_eave_r"},
                {"macro": "wall_span", "x": 0, "y": 3, "w": 6, "left": "jpc_km_wall_shikkui_l", "mids": ["jpc_km_wall_shikkui_mA", "jpc_km_wall_shikkui_mB"], "right": "jpc_km_wall_shikkui_r"},
                {"macro": "wall_span", "x": 0, "y": 4, "w": 6, "left": "jpc_km_wall_koushi_l", "mids": ["jpc_km_wall_koushi_mA", "jpc_km_wall_koushi_mB"], "right": "jpc_km_wall_koushi_r"},
                {"macro": "wall_span", "x": 0, "y": 5, "w": 6, "left": "jpc_km_wall_koushi_gf_l", "mids": ["jpc_km_wall_koushi_gf_m"], "right": "jpc_km_wall_koushi_gf_r"},
                {"part": "jpc_km_prop_kemuridashi", "x": 2, "y": 0},
                {"part": "jpc_km_prop_hibukuro_vent", "x": 4, "y": 1},
                {"part": "jpc_km_win_mushiko_2x1", "x": 1, "y": 3},
                {"part": "jpc_km_win_sudare", "x": 4, "y": 3},
                {"part": "jpc_km_awning_hisashi_2x1", "x": 1, "y": 4},
                {"part": "jpc_km_sign_gaku_2x1", "x": 3, "y": 4},
                {"part": "jpc_km_sign_kanban_v_1x2", "x": 5, "y": 3},
                {"part": "jpc_km_door_noren_indigo_2x1", "x": 1, "y": 5},
                {"part": "jpc_km_win_koushi_lit", "x": 3, "y": 5},
                {"part": "jpc_km_win_koushi", "x": 4, "y": 5},
            ],
        }
    else:  # tokyo_zakkyo
        spec = {
            "id": "qa_tokyo_zakkyo",
            "width": 6,
            "height": 8,
            "doorEvents": [{"x": 1, "y": 7, "w": 2, "h": 1}, {"x": 4, "y": 7, "w": 1, "h": 1}],
            "stamps": [
                {
                    "macro": "deck_9slice", "x": 0, "y": 0, "w": 6, "h": 3,
                    "nw": "jpc_tz_deck_conc_nw", "n": ["jpc_tz_deck_conc_n"], "ne": "jpc_tz_deck_conc_ne",
                    "w_edge": ["jpc_tz_deck_conc_w"], "center": ["jpc_tz_deck_conc_cA", "jpc_tz_deck_conc_cB"],
                    "e_edge": ["jpc_tz_deck_conc_e"],
                    "sw": "jpc_tz_deck_conc_sw", "s": ["jpc_tz_deck_conc_s"], "se": "jpc_tz_deck_conc_se",
                },
                {"macro": "wall_span", "x": 0, "y": 3, "w": 6, "left": "jpc_tz_wall_ceramic_l", "mids": ["jpc_tz_wall_ceramic_mA", "jpc_tz_wall_ceramic_mB"], "right": "jpc_tz_wall_ceramic_r"},
                {"macro": "wall_span", "x": 0, "y": 4, "w": 6, "left": "jpc_tz_wall_ceramic_l", "mids": ["jpc_tz_wall_ceramic_mA", "jpc_tz_wall_ceramic_mB"], "right": "jpc_tz_wall_ceramic_r"},
                {"macro": "wall_span", "x": 0, "y": 5, "w": 6, "left": "jpc_tz_wall_conc_l", "mids": ["jpc_tz_wall_conc_mA", "jpc_tz_wall_conc_mB"], "right": "jpc_tz_wall_conc_r"},
                {"macro": "wall_span", "x": 0, "y": 6, "w": 6, "left": "jpc_tz_wall_conc_l", "mids": ["jpc_tz_wall_conc_mA", "jpc_tz_wall_conc_mB"], "right": "jpc_tz_wall_conc_r"},
                {"macro": "wall_span", "x": 0, "y": 7, "w": 6, "left": "jpc_tz_wall_conc_gf_l", "mids": ["jpc_tz_wall_conc_gf_m"], "right": "jpc_tz_wall_conc_gf_r"},
                {"part": "jpc_tz_prop_penthouse_2x2", "x": 1, "y": 0},
                {"part": "jpc_tz_prop_water_tank", "x": 4, "y": 0},
                {"part": "jpc_tz_prop_billboard_2x1", "x": 3, "y": 1},
                {"part": "jpc_tz_win_ribbon", "x": 1, "y": 3},
                {"part": "jpc_tz_win_lit", "x": 2, "y": 3},
                {"part": "jpc_tz_win_balc", "x": 3, "y": 3},
                {"part": "jpc_tz_sign_stack_1x2", "x": 5, "y": 3},
                {"part": "jpc_tz_win_curtain_2x1", "x": 1, "y": 4},
                {"part": "jpc_tz_win_balc", "x": 3, "y": 4},
                {"part": "jpc_tz_win_lit", "x": 1, "y": 5},
                {"part": "jpc_tz_win_ribbon", "x": 2, "y": 5},
                {"part": "jpc_tz_win_louver", "x": 4, "y": 5},
                {"part": "jpc_tz_sign_neon_1x2", "x": 5, "y": 5},
                {"part": "jpc_tz_awning_steel_2x1", "x": 1, "y": 6},
                {"part": "jpc_tz_sign_fascia_2x1", "x": 3, "y": 6},
                {"part": "jpc_tz_door_konbini_2x1", "x": 1, "y": 7},
                {"part": "jpc_tz_door_izakaya_1x1", "x": 4, "y": 7},
            ],
        }
    compiled = lib.compile_building(spec, atlas, render_images=True, check_grounding=True)
    assert compiled["pixelDiff"] == 0 and compiled["dualCells"] > 0
    return compiled["image"]


def _render_qa_contact_sheet(
    districts_data: list[tuple[str, str, dict[str, tuple[Image.Image, str, str]], Image.Image]],
    out_path: Path,
    *,
    scale: int = 2,
) -> None:
    """Render a crisp 2x visual QA contact sheet of all 3 districts + 2-layer assembled proofs."""
    cols = 8
    cell_w = 136
    cell_h = 92
    header_h = 34
    pave = make_pavement_tile()

    # Compute total canvas height
    total_h = 20
    for _dist, _pref, parts, sample_im in districts_data:
        rows = (len(parts) + cols - 1) // cols
        sample_block_h = max(sample_im.height * scale + 28, 160)
        total_h += header_h + sample_block_h + rows * cell_h + 24

    total_w = cols * cell_w + 24
    sheet = Image.new("RGBA", (total_w, total_h), rc("asphalt", 1))
    draw = ImageDraw.Draw(sheet)

    cy = 12
    for dist, pref, parts, sample_im in districts_data:
        # District header bar
        draw.rectangle([12, cy, total_w - 12, cy + header_h - 6], fill=rc("navy", 2))
        draw.text(
            (20, cy + 7),
            f"DISTRICT: {dist}  (prefix={pref}, count={len(parts)} verified 16px modular parts, 2x scale)",
            fill=rc("white", 6),
        )
        cy += header_h

        # Top showcase strip: 2x assembled 2-layer test building on pavement backdrop
        sw = sample_im.width * scale
        sh = sample_im.height * scale
        card_w = sw + 32
        card_h = sh + 20
        card = Image.new("RGBA", (card_w, card_h), rc("pavement", 4))
        for ty in range(0, card_h, 16):
            for tx in range(0, card_w, 16):
                card.paste(pave, (tx, ty))
        card.alpha_composite(sample_im.resize((sw, sh), Image.NEAREST), (16, 10))
        sheet.paste(card, (20, cy))
        draw.text(
            (28 + card_w, cy + 12),
            f"2-Layer LayeredTileAtlas Proof ({sample_im.width // 16}x{sample_im.height // 16} tiles, 0px diff, grounded 8-conn OK)",
            fill=rc("yellow", 5),
        )
        cy += max(card_h + 10, 160)

        # Grid of all individual parts at 2x scale on neutral checkerboard backdrop
        for idx, (pid, (im, role, _desc)) in enumerate(parts.items()):
            r, c = divmod(idx, cols)
            ox = 12 + c * cell_w
            oy = cy + r * cell_h
            draw.rectangle([ox + 2, oy + 2, ox + cell_w - 3, oy + cell_h - 3], fill=rc("asphalt", 2), outline=rc("pavement", 2))

            pw, ph = im.width * scale, im.height * scale
            # Checkerboard behind transparent parts
            chk = Image.new("RGBA", (pw, ph), rc("pavement", 3))
            for y in range(0, ph, 8):
                for x in range(0, pw, 8):
                    if ((x // 8) + (y // 8)) % 2 == 1:
                        _fill(chk, x, y, min(pw, x + 8), min(ph, y + 8), rc("pavement", 4))
            chk.alpha_composite(im.resize((pw, ph), Image.NEAREST))
            px_x = ox + (cell_w - pw) // 2
            px_y = oy + 6 + max(0, (64 - ph) // 2)
            sheet.paste(chk, (px_x, px_y))

            short_lbl = pid[len(pref):]
            draw.text((ox + 6, oy + cell_h - 17), short_lbl[:19], fill=rc("white", 6))

        rows = (len(parts) + cols - 1) // cols
        cy += rows * cell_h + 24

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path)


# ===========================================================================
# Main Entrypoint
# ===========================================================================

DISTRICTS: tuple[tuple[str, str, Any], ...] = (
    ("shotengai_showa", "jpc_ss_", build_shotengai_showa),
    ("kyoto_machiya", "jpc_km_", build_kyoto_machiya),
    ("tokyo_zakkyo", "jpc_tz_", build_tokyo_zakkyo),
)


def main() -> None:
    qa_sections: list[tuple[str, str, dict[str, tuple[Image.Image, str, str]], Image.Image]] = []
    total_parts = 0

    for district, prefix, builder in DISTRICTS:
        out_dir = SHARED_ROOT / district
        out_dir.mkdir(parents=True, exist_ok=True)
        # Clean any stale PNGs in district output directory before saving fresh verified parts
        for stale in out_dir.glob("*.png"):
            stale.unlink()

        parts = builder()
        assert 35 <= len(parts) <= 42, f"{district}: expected 35..42 parts, got {len(parts)}"

        index_entries: list[dict[str, Any]] = []
        seen_ids: set[str] = set()
        for pid, (im, role, desc) in parts.items():
            assert pid.startswith(prefix), f"{district}: part '{pid}' must start with '{prefix}'"
            assert pid not in seen_ids, f"{district}: duplicate part ID '{pid}'"
            seen_ids.add(pid)

            _check_single_component(im, pid)
            info = verify_modern_part(im, pid)
            assert info["dark0Ratio"] <= 0.32, f"{pid}: dark0Ratio={info['dark0Ratio']} > 0.32"
            save_modern_part(im, out_dir / f"{pid}.png", check_dark0=True)

            index_entries.append({
                "id": pid,
                "file": f"{pid}.png",
                "role": role,
                "w": info["w"],
                "h": info["h"],
                "pxSize": [im.width, im.height],
                "opaquePx": info["opaquePx"],
                "dark0Ratio": info["dark0Ratio"],
                "description": desc,
            })

        families = {
            "decks": [e["id"] for e in index_entries if e["id"].startswith(f"{prefix}deck_")],
            "roofs": [e["id"] for e in index_entries if e["id"].startswith(f"{prefix}roof_")],
            "walls": [e["id"] for e in index_entries if e["id"].startswith(f"{prefix}wall_")],
            "windows": [e["id"] for e in index_entries if e["id"].startswith(f"{prefix}win_")],
            "doors": [e["id"] for e in index_entries if e["id"].startswith(f"{prefix}door_")],
            "awnings": [e["id"] for e in index_entries if e["id"].startswith(f"{prefix}awning_")],
            "signs": [e["id"] for e in index_entries if e["id"].startswith(f"{prefix}sign_")],
            "props": [e["id"] for e in index_entries if e["id"].startswith(f"{prefix}prop_")],
        }
        assert sum(len(v) for v in families.values()) == len(index_entries), f"{district}: uncategorized part ID!"
        # Composable set completeness checks
        assert len(families["decks"]) + len(families["roofs"]) == 10, f"{district}: expected 10 roof/deck parts"
        assert len(families["walls"]) == 14, f"{district}: expected 14 wall parts (2 sets)"
        assert 4 <= len(families["windows"]) <= 6, f"{district}: windows count out of 4..6"
        assert 3 <= len(families["doors"]) <= 4, f"{district}: doors count out of 3..4"
        assert 2 <= len(families["awnings"]) <= 3, f"{district}: awnings count out of 2..3"
        assert 3 <= len(families["signs"]) <= 4, f"{district}: signs count out of 3..4"
        assert 4 <= len(families["props"]) <= 5, f"{district}: props count out of 4..5"

        # Cross-check ModernPartLibrary role inference & 2-layer LayeredTileAtlas assembly
        lib = ModernPartLibrary(regions=[], extra_part_dirs=[out_dir])
        missing = [pid for pid in parts if pid not in lib.part_images]
        assert not missing, f"{district}: ModernPartLibrary failed to load {missing}"
        for pid, (_im, expected_role, _desc) in parts.items():
            inferred = lib.part_roles[pid]
            assert inferred == expected_role, f"{pid}: role mismatch inferred='{inferred}' vs expected='{expected_role}'"
        sample_im = _verify_district_assembly(district, lib)

        index_doc = {
            "region": district,
            "district": district,
            "prefix": prefix,
            "count": len(index_entries),
            "palette": "harness/building-gen/palettes/fable-city.json",
            "families": families,
            "parts": index_entries,
        }
        (out_dir / "parts_index.json").write_text(
            json.dumps(index_doc, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

        total_parts += len(index_entries)
        qa_sections.append((district, prefix, parts, sample_im))
        print(f"[shared_jp_a:{district}] OK: {len(index_entries)} verified parts -> {out_dir}")
        for fam, ids in families.items():
            if ids:
                print(f"  - {fam}: {len(ids)}")

    _render_qa_contact_sheet(qa_sections, QA_SHEET_PATH, scale=2)
    print(f"[shared_jp_a] ALL OK: {total_parts} total parts across 3 districts, 0 errors. QA sheet -> {QA_SHEET_PATH}")


if __name__ == "__main__":
    main()
