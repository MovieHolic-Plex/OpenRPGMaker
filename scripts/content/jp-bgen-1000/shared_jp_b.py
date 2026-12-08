#!/usr/bin/env python3
"""JP City 1,000 Shared Modular Building Parts Set B — 3 Districts (`station_commercial`, `shrine_temple`, `harbor_factory`).

Generates verified 16px modular PNG parts + `parts_index.json` for three Japanese urban/heritage/port districts:
  1. `tiledata/jp-city/bgen1000/shared_parts/station_commercial/` (`jpc_sc_*`, 42 parts)
  2. `tiledata/jp-city/bgen1000/shared_parts/shrine_temple/`      (`jpc_st_*`, 41 parts)
  3. `tiledata/jp-city/bgen1000/shared_parts/harbor_factory/`     (`jpc_hf_*`, 42 parts)

Strict guarantees across all 125 parts:
- Locked `harness/building-gen/palettes/fable-city.json` palette ONLY (`pv=0, av=0, #000000=0px`).
- Dimensions strictly positive multiples of 16px.
- Single 8-connected opaque component per part (`_check_single_component`, zero floating pixels).
- Zero real brand logos or copyrighted emblems.
- Verified 2-layer `LayeredTileAtlas` + `ModernPartLibrary.compile_building` smoke assembly (`pixelDiff=0`).

Run:
    PYTHONPATH=harness/building-gen python3 scripts/content/jp-bgen-1000/shared_jp_b.py
"""
from __future__ import annotations

import argparse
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
    make_door_overlay,
    make_parapet_deck_9slice,
    make_rooftop_prop,
    make_sloped_roof_set,
    make_wall_set,
    make_window_overlay,
)

SHARED_OUT_ROOT = REPO / "tiledata/jp-city/bgen1000/shared_parts"


# ---------------------------------------------------------------------------
# Core Pixel Helpers & Strict Gates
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
    """Verify opaque pixels form a single 8-connected component (zero floating pixels)."""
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
    assert comps == 1, f"{pid}: expected 1 8-connected component, found {comps} (possible floating pixels)"


# ===========================================================================
# DISTRICT 1: `station_commercial` (`jpc_sc_*`, 42 parts)
# Modern department-store & railway station glass curtain walls, bright ceramic
# facade panels, 9-slice parapet roof deck, wide cantilevered station canopies,
# sliding glass concourse portals, glowing signage, helipad/cooling/billboard.
# ===========================================================================

def _make_sc_win_showcase_2x1() -> Image.Image:
    """32x16 department-store ground/mezzanine glass display showcase with warm lit podiums."""
    im = make_window_overlay("steel", "glass", style="shopfront_2x1", sill_ramp="coolwhite", lit=False)
    # Warm department-store display podiums & abstract apparel/gift silhouettes inside lower glass
    _fill(im, 4, 8, 14, 12, rc("glass", 2))
    _fill(im, 18, 8, 28, 12, rc("glass", 2))
    _fill(im, 5, 10, 13, 12, rc("coolwhite", 4))
    _fill(im, 7, 7, 10, 10, rc("yellow", 4))
    _set(im, 8, 6, rc("white", 6))
    _fill(im, 19, 10, 27, 12, rc("coolwhite", 4))
    _fill(im, 21, 7, 24, 10, rc("teal", 4))
    _set(im, 22, 6, rc("white", 6))
    # Bright top recessed spotlight bar + crisp diagonal glass reflections
    _fill(im, 3, 3, 15, 4, rc("coolwhite", 5))
    _fill(im, 17, 3, 29, 4, rc("coolwhite", 5))
    for k in range(6):
        _set(im, 5 + k, 10 - k, rc("glass", 6))
        _set(im, 19 + k, 10 - k, rc("glass", 6))
    return im


def _make_sc_win_concourse_2x1() -> Image.Image:
    """32x16 elevated railway station concourse panoramic window with LED departure ticker hint."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_lo, st_mid, st_hi = rc("steel", 0), rc("steel", 2), rc("steel", 4), rc("steel", 6)
    cw_mid, cw_hi = rc("coolwhite", 3), rc("coolwhite", 5)
    gl_dk, gl_mid, gl_hi, gl_top = rc("glass", 1), rc("glass", 3), rc("glass", 5), rc("glass", 6)

    # Full-width architectural aluminum/coolwhite frame (x=0..32, y=2..14)
    _fill(im, 0, 2, 32, 14, st_out)
    _fill(im, 0, 2, 32, 3, cw_hi)
    _fill(im, 1, 3, 31, 12, gl_mid)
    _fill(im, 1, 3, 31, 5, gl_dk)

    # Interior suspended concourse LED departure sign visible through upper glass
    _fill(im, 4, 4, 14, 6, rc("navy", 0))
    _fill(im, 5, 5, 9, 6, rc("green", 4))
    _fill(im, 10, 5, 13, 6, rc("orange", 4))
    _fill(im, 18, 4, 28, 6, rc("navy", 0))
    _fill(im, 19, 5, 23, 6, rc("teal", 4))
    _fill(im, 24, 5, 27, 6, rc("yellow", 4))

    # Brushed steel vertical structural mullions & safety handrail bar
    for mx in (10, 21):
        _fill(im, mx, 3, mx + 2, 12, st_mid)
        _fill(im, mx, 3, mx + 1, 12, st_hi)
    _fill(im, 1, 9, 31, 10, cw_mid)

    # Crisp glass reflection streaks
    for k in range(4):
        _set(im, 3 + k, 10 - k, gl_top)
        _set(im, 13 + k, 10 - k, gl_hi)
        _set(im, 24 + k, 10 - k, gl_top)

    # Sill lip
    _fill(im, 0, 12, 32, 13, cw_hi)
    _fill(im, 0, 13, 32, 14, st_lo)
    return im


def _make_sc_door_concourse_2x2() -> Image.Image:
    """32x32 RPG-scale wide sliding glass railway station concourse portal with IC ticket gates."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    st_out, st_lo, st_mid, st_hi = rc("steel", 0), rc("steel", 2), rc("steel", 4), rc("steel", 6)
    cw_lo, cw_mid, cw_hi = rc("coolwhite", 2), rc("coolwhite", 4), rc("coolwhite", 5)
    tl_dk, tl_mid, tl_hi = rc("teal", 1), rc("teal", 3), rc("teal", 5)
    gr_mid, gr_hi = rc("green", 3), rc("green", 4)
    gl_dk, gl_lo, gl_mid, gl_hi = rc("glass", 1), rc("glass", 2), rc("glass", 4), rc("glass", 6)
    cr_mid, cr_hi = rc("cream", 4), rc("cream", 5)
    nv_dk, nv_mid = rc("navy", 0), rc("navy", 2)

    # Projecting stainless/coolwhite station portal lintel & transit line header (y=0..6)
    _fill(im, 0, 0, 32, 6, st_out)
    _fill(im, 1, 1, 31, 5, cw_hi)
    _fill(im, 2, 2, 30, 4, gr_mid)
    _fill(im, 2, 2, 30, 3, gr_hi)
    _fill(im, 10, 2, 22, 4, rc("white", 6))  # central illuminated entrance bar
    _fill(im, 12, 2, 20, 3, tl_mid)
    _fill(im, 0, 5, 32, 6, st_lo)

    # Outer brushed steel piers (x=0..3, x=29..32, y=6..32)
    _fill(im, 0, 6, 3, 32, st_out)
    _fill(im, 1, 6, 2, 31, cw_hi)
    _fill(im, 2, 6, 3, 31, st_mid)
    _fill(im, 29, 6, 32, 32, st_out)
    _fill(im, 29, 6, 30, 31, st_hi)
    _fill(im, 30, 6, 31, 31, cw_lo)

    # Glass transom band with overhead concourse LED departure sign (y=6..12)
    _fill(im, 3, 6, 29, 11, gl_dk)
    _fill(im, 7, 7, 25, 10, nv_dk)
    _fill(im, 8, 8, 13, 9, gr_hi)
    _fill(im, 15, 8, 20, 9, rc("orange", 4))
    _fill(im, 22, 8, 24, 9, rc("yellow", 5))
    _fill(im, 3, 11, 29, 13, st_out)
    _fill(im, 3, 12, 29, 13, cw_mid)

    # Open central concourse walkway + side sliding glass pocket leaves (y=13..30)
    _fill(im, 3, 13, 29, 30, cr_mid)
    _fill(im, 8, 14, 24, 29, cr_hi)

    # Left & right sliding glass door leaves with teal safety band & specular glints
    for lx0, lx1 in ((3, 9), (23, 29)):
        _fill(im, lx0, 13, lx1, 30, gl_lo)
        _fill(im, lx0 + 1, 14, lx1 - 1, 28, gl_mid)
        _fill(im, lx0 + 1, 21, lx1 - 1, 22, tl_hi)
        _fill(im, lx0, 28, lx1, 30, st_mid)
        _set(im, lx0 + 2, 17, gl_hi)
        _set(im, lx0 + 3, 16, gl_hi)
    _fill(im, 8, 13, 9, 30, st_out)
    _fill(im, 23, 13, 24, 30, st_out)

    # Iconic automatic IC ticket gates (kaisatsu) visible inside concourse (y=20..28)
    for gx0, gx1 in ((10, 13), (15, 17), (19, 22)):
        _fill(im, gx0, 20, gx1, 28, st_out)
        _fill(im, gx0, 20, gx1, 22, cw_hi)
        _set(im, gx0 + 1, 21, tl_hi)  # glowing IC card reader pad
        _fill(im, gx0, 22, gx1, 27, nv_mid)

    # Yellow tactile guide strip (tenji block) & flush stone threshold (y=29..31)
    _fill(im, 9, 29, 23, 30, rc("yellow", 4))
    _fill(im, 0, 30, 32, 31, st_hi)
    _fill(im, 0, 31, 32, 32, st_out)
    return im


def _make_sc_door_concourse_2x1() -> Image.Image:
    """32x16 compact 1-row sliding glass station concourse portal with IC ticket gates."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_lo, st_mid, st_hi = rc("steel", 0), rc("steel", 2), rc("steel", 4), rc("steel", 6)
    cw_hi = rc("coolwhite", 5)
    gr_mid, gr_hi = rc("green", 3), rc("green", 4)
    tl_hi = rc("teal", 5)
    gl_lo, gl_mid, gl_hi = rc("glass", 2), rc("glass", 4), rc("glass", 6)

    # Transit fascia header (y=0..4)
    _fill(im, 0, 0, 32, 4, st_out)
    _fill(im, 1, 1, 31, 3, cw_hi)
    _fill(im, 2, 2, 30, 3, gr_mid)
    _fill(im, 10, 1, 22, 2, gr_hi)

    # Stainless outer piers
    _fill(im, 0, 4, 3, 16, st_out)
    _fill(im, 1, 4, 2, 15, cw_hi)
    _fill(im, 29, 4, 32, 16, st_out)
    _fill(im, 30, 4, 31, 15, st_mid)

    # Warm lit concourse interior + sliding glass side leaves
    _fill(im, 3, 4, 29, 15, rc("cream", 4))
    _fill(im, 3, 4, 8, 15, gl_lo)
    _fill(im, 4, 5, 7, 14, gl_mid)
    _set(im, 5, 7, gl_hi)
    _fill(im, 24, 4, 29, 15, gl_lo)
    _fill(im, 25, 5, 28, 14, gl_mid)
    _set(im, 26, 7, gl_hi)

    # Overhead departure ticker + 3 IC ticket gates
    _fill(im, 10, 5, 22, 7, rc("navy", 0))
    _fill(im, 11, 5, 15, 6, gr_hi)
    _fill(im, 17, 5, 21, 6, rc("orange", 4))
    for gx0, gx1 in ((9, 12), (15, 17), (20, 23)):
        _fill(im, gx0, 9, gx1, 14, st_out)
        _fill(im, gx0, 9, gx1, 11, st_hi)
        _set(im, gx0 + 1, 10, tl_hi)

    # Tactile yellow guide line & flush threshold
    _fill(im, 8, 14, 24, 15, rc("yellow", 4))
    _fill(im, 0, 15, 32, 16, st_lo)
    return im


def _make_sc_door_dept_2x2() -> Image.Image:
    """32x32 grand Japanese department-store (hyakkaten) double automatic glass portal with brass trim."""
    im = make_door_overlay("steel", "glass", width_tiles=2, height_tiles=2, style="glass_auto", canopy_ramp="coolwhite")
    yl_lo, yl_mid, yl_hi = rc("yellow", 2), rc("yellow", 4), rc("yellow", 5)
    cw_hi = rc("coolwhite", 5)
    # Upgrade frame to luxury department-store brushed brass + coolwhite marble pilasters
    _fill(im, 1, 1, 31, 3, cw_hi)
    _fill(im, 2, 2, 30, 3, yl_mid)
    _fill(im, 2, 4, 4, 30, cw_hi)
    _fill(im, 28, 4, 30, 30, rc("coolwhite", 3))
    # Warm golden interior chandelier/display glow behind lower glass leaves
    _fill(im, 5, 21, 14, 26, rc("cream", 4))
    _fill(im, 18, 21, 27, 26, rc("cream", 4))
    # Brass push/pull handles & kickplates
    _fill(im, 13, 17, 14, 24, yl_hi)
    _fill(im, 18, 17, 19, 24, yl_hi)
    _fill(im, 4, 27, 15, 29, yl_lo)
    _fill(im, 17, 27, 28, 29, yl_lo)
    return im


def _make_sc_canopy(width_tiles: int) -> Image.Image:
    """3/4 cantilevered steel-and-glass station entry canopy (2x1 or 3x1) with diagonal tie-rods."""
    w = width_tiles * 16
    im = Image.new("RGBA", (w, 16), TRANSPARENT)
    st_out, st_lo, st_mid, st_hi = rc("steel", 0), rc("steel", 2), rc("steel", 4), rc("steel", 6)
    cw_mid, cw_hi = rc("coolwhite", 4), rc("coolwhite", 5)
    gl_lo, gl_mid, gl_hi, gl_top = rc("glass", 2), rc("glass", 4), rc("glass", 5), rc("glass", 6)

    # Rear wall mounting cleat bar across y=2..4 + diagonal steel tension tie-rods (y=0..4)
    _fill(im, 1, 2, w - 1, 4, st_out)
    _fill(im, 2, 2, w - 2, 3, st_hi)
    rod_xs = (6, w - 7) if width_tiles == 2 else (6, w // 2, w - 7)
    for rx in rod_xs:
        _fill(im, rx - 1, 0, rx + 2, 2, st_out)
        _set(im, rx, 0, cw_hi)
        _set(im, rx, 1, st_mid)

    # 3/4 projecting glass-and-steel skylight canopy deck (y=4..11)
    _fill(im, 0, 4, w, 12, st_out)
    _fill(im, 1, 4, w - 1, 5, cw_hi)
    _fill(im, 1, 5, w - 1, 10, gl_mid)
    _fill(im, 1, 5, w - 1, 6, gl_hi)
    # Transverse structural steel ribs dividing glass bays
    step = 8
    for bx in range(step, w - 2, step):
        _fill(im, bx, 5, bx + 2, 10, st_mid)
        _fill(im, bx, 5, bx + 1, 10, cw_mid)
    # Specular sky reflection streaks on glass bays
    for bx in range(2, w - 5, step):
        _set(im, bx + 1, 8, gl_top)
        _set(im, bx + 2, 7, gl_top)
        _set(im, bx + 3, 6, gl_top)

    # Crisp stainless front bullnose fascia with teal transit pinstripe & warm downlight (y=10..13)
    _fill(im, 1, 10, w - 1, 11, cw_hi)
    _fill(im, 1, 11, w - 1, 12, rc("teal", 4))
    _fill(im, 1, 12, w - 1, 13, st_lo)
    for lx in range(4, w - 4, 8):
        _fill(im, lx, 12, lx + 3, 13, rc("yellow", 5))
    # Underside cast shadow strip anchored to canopy
    _fill(im, 2, 13, w - 2, 14, rc("ink", 1))
    return im


def _make_sc_sign_station_2x1() -> Image.Image:
    """32x16 glowing illuminated station fascia signboard with transit band & mini station clock."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_mid, st_hi = rc("steel", 0), rc("steel", 3), rc("steel", 5)
    wh_mid, wh_hi = rc("white", 5), rc("white", 6)
    tl_dk, tl_mid, tl_hi = rc("teal", 1), rc("teal", 3), rc("teal", 5)
    gr_hi = rc("green", 4)
    nv_dk, nv_mid = rc("navy", 0), rc("navy", 2)
    yl_hi = rc("yellow", 5)

    # Top mounting brackets
    for bx in (4, 25):
        _fill(im, bx, 1, bx + 3, 3, st_out)
        _set(im, bx + 1, 1, st_hi)

    # Illuminated lightbox housing (x=1..31, y=2..14)
    _fill(im, 1, 2, 31, 14, st_out)
    _fill(im, 2, 3, 30, 13, st_hi)
    _fill(im, 3, 4, 29, 12, wh_hi)

    # Glowing emerald/teal transit line stripe along lower fascia (y=10..12)
    _fill(im, 3, 10, 29, 11, tl_hi)
    _fill(im, 3, 11, 29, 12, gr_hi)
    _fill(im, 3, 12, 29, 13, tl_dk)

    # Left transit line color square badge (abstract, zero real logos)
    _fill(im, 4, 5, 9, 9, tl_dk)
    _fill(im, 5, 6, 8, 8, tl_mid)
    _set(im, 6, 6, wh_hi)

    # Abstract crisp Japanese station name pixel strokes (x=11..22, y=5..9)
    _fill(im, 11, 5, 13, 9, nv_dk)
    _set(im, 12, 6, wh_hi)
    _fill(im, 15, 5, 18, 9, nv_dk)
    _set(im, 16, 7, wh_hi)
    _fill(im, 20, 5, 22, 9, nv_mid)
    _set(im, 20, 8, wh_mid)

    # Right circular illuminated station clock (x=23..29, y=4..10)
    _fill(im, 24, 4, 28, 10, nv_dk)
    _fill(im, 23, 5, 29, 9, nv_dk)
    _fill(im, 24, 5, 28, 9, wh_hi)
    _set(im, 26, 5, nv_dk)
    _set(im, 27, 7, nv_dk)
    _set(im, 26, 7, yl_hi)

    _fill(im, 2, 14, 30, 15, st_mid)
    return im


def _make_sc_sign_led_2x1() -> Image.Image:
    """32x16 glowing commercial electronic LED fascia board with vibrant cyan/gold graphic bars."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_mid, st_hi = rc("steel", 0), rc("steel", 3), rc("steel", 5)
    nv_out, nv_dk = rc("navy", 0), rc("navy", 1)

    _fill(im, 1, 2, 31, 14, st_out)
    _fill(im, 2, 3, 30, 13, st_mid)
    _fill(im, 2, 3, 30, 4, st_hi)
    _fill(im, 3, 4, 29, 12, nv_out)
    _fill(im, 4, 5, 28, 11, nv_dk)

    # Glowing LED graphic matrix (abstract emblem + crisp pixel bars, zero logos)
    _fill(im, 5, 5, 10, 11, rc("teal", 3))
    _fill(im, 6, 6, 9, 10, rc("glass", 6))
    _set(im, 7, 7, rc("navy", 1))

    for gx, col in ((12, rc("white", 6)), (16, rc("yellow", 5)), (20, rc("white", 6)), (24, rc("orange", 4))):
        _fill(im, gx, 6, gx + 3, 8, col)
    _fill(im, 12, 9, 27, 10, rc("teal", 5))
    _set(im, 17, 9, nv_dk)
    _set(im, 22, 9, nv_dk)
    return im


def _make_sc_sign_blade_1x2() -> Image.Image:
    """16x32 vertical department-store multi-tenant directory blade sign (sode-kanban)."""
    im = Image.new("RGBA", (16, 32), TRANSPARENT)
    st_out, st_mid, st_hi = rc("steel", 0), rc("steel", 3), rc("steel", 5)
    cw_mid, cw_hi = rc("coolwhite", 4), rc("white", 6)

    # Left wall mounting brackets (x=0..4) at y=5 and y=23
    for by in (5, 23):
        _fill(im, 0, by, 4, by + 3, st_out)
        _fill(im, 1, by + 1, 3, by + 2, st_hi)

    # Vertical illuminated cabinet (x=3..14, y=1..31)
    _fill(im, 3, 1, 14, 31, st_out)
    _fill(im, 4, 2, 13, 30, cw_hi)
    _fill(im, 12, 2, 13, 30, rc("glass", 6))  # glowing edge diffuser

    # Stacked colorful floor tenant directory blocks (abstract pixel bars)
    bands = [
        (3, 8, rc("teal", 4), rc("white", 6)),
        (9, 14, rc("blue", 4), rc("white", 6)),
        (15, 20, rc("orange", 4), rc("yellow", 5)),
        (21, 25, rc("red", 3), rc("white", 6)),
        (26, 29, rc("navy", 2), cw_mid),
    ]
    for y0, y1, bg, fg in bands:
        _fill(im, 5, y0, 12, y1, bg)
        _fill(im, 6, y0 + 1, 11, min(y1 - 1, y0 + 2), fg)
        if y1 - y0 >= 5:
            _fill(im, 7, y0 + 3, 10, y0 + 4, fg)
    _fill(im, 4, 2, 13, 3, st_mid)
    return im


def _make_sc_prop_helipad_3x3() -> Image.Image:
    """48x48 grounded 3/4 rooftop emergency helipad deck with octagonal curb & beacon lights."""
    im = Image.new("RGBA", (48, 48), TRANSPARENT)
    st_out, st_mid, st_hi = rc("steel", 0), rc("steel", 3), rc("steel", 5)
    cn_lo, cn_mid, cn_hi = rc("concrete", 1), rc("concrete", 3), rc("concrete", 5)
    as_dk, as_mid, as_hi = rc("asphalt", 1), rc("asphalt", 2), rc("asphalt", 3)
    yl_mid, yl_hi = rc("yellow", 4), rc("yellow", 5)
    wh_hi = rc("white", 6)

    # Grounded raised octagonal concrete pad + bottom 3/4 skirt bevel (y=2..46, x=2..46)
    for y in range(2, 46):
        cut = max(0, 8 - min(y - 2, 45 - y))
        x0, x1 = 2 + cut, 46 - cut
        _fill(im, x0, y, x1, y + 1, st_out)
        if 3 <= y <= 44:
            _fill(im, x0 + 1, y, x1 - 1, y + 1, cn_hi if y < 6 else (cn_lo if y > 41 else cn_mid))

    # Recessed dark asphalt landing deck inside concrete safety curb (y=6..41)
    for y in range(6, 41):
        cut = max(0, 7 - min(y - 6, 40 - y))
        x0, x1 = 6 + cut, 42 - cut
        for x in range(x0, x1):
            col = as_hi if (x * 7 + y * 11) % 17 == 0 else (as_dk if y == 6 else as_mid)
            _set(im, x, y, col)

    # Crisp yellow circular/octagonal aiming ring (radius ~13 around center 24, 23)
    for y in range(9, 38):
        for x in range(10, 38):
            d2 = (x - 24) ** 2 + (y - 23) ** 2
            if 132 <= d2 <= 175:
                _set(im, x, y, yl_hi if y < 23 else yl_mid)

    # Crisp aviation white 'H' landing mark in center
    _fill(im, 18, 16, 21, 30, wh_hi)
    _fill(im, 27, 16, 30, 30, wh_hi)
    _fill(im, 21, 22, 27, 25, wh_hi)

    # 4 corner perimeter marker lights + grounded access step ramp at bottom center
    for lx, ly in ((10, 5), (37, 5), (10, 41), (37, 41)):
        _fill(im, lx, ly, lx + 2, ly + 2, rc("orange", 4))
        _set(im, lx, ly, yl_hi)
    _fill(im, 20, 42, 28, 46, st_out)
    _fill(im, 21, 42, 27, 45, st_hi)
    _fill(im, 21, 44, 27, 45, st_mid)
    return im


def _make_sc_prop_cooling_2x1() -> Image.Image:
    """32x16 twin commercial department-store rooftop HVAC cooling towers on shared steel skid."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_lo, st_mid, st_hi = rc("steel", 0), rc("steel", 2), rc("steel", 4), rc("steel", 6)
    cw_lo, cw_mid, cw_hi = rc("coolwhite", 2), rc("coolwhite", 4), rc("coolwhite", 5)

    # Shared grounded steel I-beam skid & base shadow across both units (x=1..31, y=12..16)
    _fill(im, 1, 12, 31, 16, st_out)
    _fill(im, 2, 13, 30, 15, st_lo)
    _fill(im, 2, 13, 30, 14, st_mid)

    # Twin cooling tower housings (left x=2..15, right x=17..30) joined by center pipe manifold
    for ux0, ux1 in ((2, 15), (17, 30)):
        _fill(im, ux0, 2, ux1, 13, st_out)
        # 3/4 top deck + circular raised fan shroud
        _fill(im, ux0 + 1, 3, ux1 - 1, 7, cw_hi)
        _fill(im, ux0 + 3, 1, ux1 - 3, 6, st_out)
        _fill(im, ux0 + 4, 2, ux1 - 4, 5, rc("asphalt", 1))
        # Fan blades glint inside shroud
        cx = (ux0 + ux1) // 2
        _set(im, cx - 1, 3, st_hi)
        _set(im, cx, 3, cw_hi)
        _set(im, cx + 1, 4, st_mid)
        # Front intake louver face (y=7..12)
        _fill(im, ux0 + 1, 7, ux1 - 1, 12, cw_mid)
        _fill(im, ux0 + 1, 7, ux0 + 3, 12, cw_hi)
        _fill(im, ux1 - 3, 7, ux1 - 1, 12, cw_lo)
        for ly in (8, 10):
            _fill(im, ux0 + 3, ly, ux1 - 3, ly + 1, st_lo)

    # Center chilled-water header pipe connecting the two towers
    _fill(im, 14, 6, 18, 10, st_out)
    _fill(im, 14, 7, 18, 8, rc("teal", 4))
    _fill(im, 14, 8, 18, 9, st_mid)
    return im


def _make_sc_prop_billboard_2x1() -> Image.Image:
    """32x16 grounded rooftop steel-truss commercial illuminated billboard (zero logos)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_lo, st_mid, st_hi = rc("steel", 0), rc("steel", 2), rc("steel", 4), rc("steel", 6)
    wh_mid, wh_hi = rc("white", 4), rc("white", 6)
    bl_dk, bl_mid, bl_hi = rc("blue", 1), rc("blue", 3), rc("blue", 5)
    tl_mid, tl_hi = rc("teal", 3), rc("teal", 5)
    yl_hi = rc("yellow", 5)

    # Top floodlight arms attached cleanly to frame (y=0..2)
    for lx in (6, 15, 24):
        _fill(im, lx, 0, lx + 3, 2, st_out)
        _set(im, lx + 1, 0, st_hi)
        _set(im, lx + 1, 1, yl_hi)

    # Billboard cabinet (x=2..30, y=1..12)
    _fill(im, 2, 1, 30, 12, st_out)
    _fill(im, 3, 2, 29, 11, st_hi)
    # Crisp vibrant blue/teal/white geometric skyline graphic (zero real brand logos)
    _fill(im, 4, 3, 28, 10, wh_hi)
    _fill(im, 4, 3, 13, 10, bl_mid)
    _fill(im, 4, 3, 13, 4, bl_hi)
    # Geometric diamond/starburst motif inside blue panel
    _fill(im, 7, 5, 10, 8, yl_hi)
    _set(im, 8, 4, wh_hi)
    _set(im, 8, 8, tl_hi)
    # Right side abstract typography & accent bars
    _fill(im, 15, 4, 26, 6, bl_dk)
    _set(im, 18, 4, wh_hi)
    _set(im, 22, 5, wh_hi)
    _fill(im, 15, 7, 21, 8, tl_mid)
    _fill(im, 22, 7, 27, 8, rc("orange", 4))
    _fill(im, 15, 9, 27, 10, wh_mid)

    # Grounded twin steel I-beam support legs + cross truss brace flush at y=15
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


def build_station_commercial() -> list[tuple[str, str, Image.Image, str]]:
    """Build 42 verified parts for `station_commercial` (`jpc_sc_*`)."""
    parts: list[tuple[str, str, Image.Image, str]] = []

    # 1. Parapet Roof Deck 9-Slice (10 parts)
    deck = make_parapet_deck_9slice(
        "concrete", "coolwhite", deck_style="concrete", parapet_thick=3, trim_ramp="white",
    )
    for k in ("n", "s"):
        y_cop = 1 if k == "n" else 12
        _set(deck[k], 7, y_cop, rc("steel", 4))
        _set(deck[k], 15, y_cop, rc("steel", 4))
    # Skylight / maintenance hatch accent on cB
    _fill(deck["cB"], 4, 4, 12, 12, rc("steel", 1))
    _fill(deck["cB"], 5, 5, 11, 11, rc("glass", 4))
    _fill(deck["cB"], 5, 5, 11, 7, rc("glass", 5))
    _set(deck["cB"], 6, 8, rc("glass", 6))
    _set(deck["cB"], 7, 7, rc("glass", 6))
    for k, im in deck.items():
        parts.append((
            f"jpc_sc_deck_parapet_{k}",
            "deck",
            im,
            f"Japanese station/department-store concrete flat parapet roof deck ({k})",
        ))

    # 2. Wall Sets x 2 (14 parts)
    # 2a. Glass curtain wall (`glass` + `steel` mullions)
    glass_w = make_wall_set("glass", "steel", texture="curtain_glass", plinth_ramp="steel")
    for idx in range(4):
        _set(glass_w["mA"], 3 + idx, 8 - idx, rc("glass", 6))
        _set(glass_w["mB"], 2 + idx, 10 - idx, rc("glass", 6))
        _set(glass_w["mB"], 10 + idx, 8 - idx, rc("glass", 6))
    for k in ("l", "mA", "mB", "r"):
        _fill(glass_w[k], 1 if k == "l" else 0, 14, 15 if k == "r" else 16, 15, rc("coolwhite", 4))
    for k in ("gf_l", "gf_m", "gf_r"):
        im = glass_w[k]
        x0 = 2 if k == "gf_l" else 0
        x1 = 14 if k == "gf_r" else 16
        _fill(im, x0, 10, x1, 11, rc("coolwhite", 5))
        _fill(im, x0, 11, x1, 15, rc("steel", 2))
        _fill(im, x0, 15, x1, 16, rc("steel", 0))
    for k, im in glass_w.items():
        parts.append((
            f"jpc_sc_wall_glass_{k}",
            "wall",
            im,
            f"Japanese station/department-store glass curtain wall ({k})",
        ))

    # 2b. Bright ceramic facade panels (`coolwhite` + `concrete` reveal seams)
    cer_w = make_wall_set("coolwhite", "concrete", texture="tile_grid", plinth_ramp="steel")
    for y in (4, 8, 12):
        for x in (1, 5, 9, 13):
            _set(cer_w["mB"], x, y, rc("white", 6))
    for k in ("l", "mA", "mB", "r"):
        x0 = 2 if k == "l" else 0
        x1 = 14 if k == "r" else 16
        _fill(cer_w[k], x0, 0, x1, 1, rc("white", 6))
        _fill(cer_w[k], x0, 14, x1, 15, rc("concrete", 3))
    for k, im in cer_w.items():
        parts.append((
            f"jpc_sc_wall_ceramic_{k}",
            "wall",
            im,
            f"Japanese commercial bright ceramic panel facade wall ({k})",
        ))

    # 3. Windows (5 parts)
    win_curt = make_window_overlay("steel", "glass", style="casement", sill_ramp="coolwhite", lit=False)
    _fill(win_curt, 2, 1, 14, 2, rc("coolwhite", 5))
    parts.append(("jpc_sc_win_curtain", "window", win_curt, "Station commercial mullioned curtain window 1x1"))

    win_lit = make_window_overlay("steel", "glass", style="casement", sill_ramp="coolwhite", lit=True)
    _fill(win_lit, 2, 1, 14, 2, rc("coolwhite", 5))
    _fill(win_lit, 4, 9, 7, 12, rc("orange", 4))
    _fill(win_lit, 9, 9, 12, 12, rc("orange", 4))
    parts.append(("jpc_sc_win_curtain_lit", "window", win_lit, "Warm illuminated department-store window 1x1"))

    win_rib = make_window_overlay("steel", "glass", style="ribbon", sill_ramp="coolwhite", lit=False)
    _fill(win_rib, 0, 2, 16, 3, rc("coolwhite", 5))
    parts.append(("jpc_sc_win_ribbon", "window", win_rib, "Horizontal transit concourse ribbon window 1x1"))

    parts.append((
        "jpc_sc_win_showcase_2x1",
        "window",
        _make_sc_win_showcase_2x1(),
        "Department-store wide showcase display window 2x1",
    ))
    parts.append((
        "jpc_sc_win_concourse_2x1",
        "window",
        _make_sc_win_concourse_2x1(),
        "Station elevated concourse panoramic window with LED departure board 2x1",
    ))

    # 4. Doors (4 parts)
    parts.append((
        "jpc_sc_door_concourse_2x2",
        "door",
        _make_sc_door_concourse_2x2(),
        "Railway station sliding glass concourse portal with IC ticket gates 2x2",
    ))
    parts.append((
        "jpc_sc_door_concourse_2x1",
        "door",
        _make_sc_door_concourse_2x1(),
        "Compact railway station sliding glass concourse portal 2x1",
    ))
    parts.append((
        "jpc_sc_door_dept_2x2",
        "door",
        _make_sc_door_dept_2x2(),
        "Department-store grand double automatic glass entrance with brass trim 2x2",
    ))
    door_off = make_door_overlay("coolwhite", "steel", width_tiles=1, height_tiles=2, style="steel_apt", canopy_ramp="steel")
    _set(door_off, 3, 19, rc("teal", 5))  # IC access badge reader LED
    parts.append((
        "jpc_sc_door_office_1x2",
        "door",
        door_off,
        "Modern station office / retail staff glass-and-steel door 1x2",
    ))

    # 5. Awnings / Cantilevered Canopies (2 parts)
    parts.append((
        "jpc_sc_awning_canopy_2x1",
        "awning",
        _make_sc_canopy(2),
        "Cantilevered steel-and-glass station entry canopy 2x1",
    ))
    parts.append((
        "jpc_sc_awning_canopy_3x1",
        "awning",
        _make_sc_canopy(3),
        "Wide cantilevered terminal/department-store steel-and-glass marquee canopy 3x1",
    ))

    # 6. Signs (3 parts)
    parts.append((
        "jpc_sc_sign_station_2x1",
        "sign",
        _make_sc_sign_station_2x1(),
        "Illuminated railway station fascia signboard with transit stripe & clock 2x1",
    ))
    parts.append((
        "jpc_sc_sign_led_2x1",
        "sign",
        _make_sc_sign_led_2x1(),
        "Glowing commercial LED electronic display board 2x1",
    ))
    parts.append((
        "jpc_sc_sign_blade_1x2",
        "sign",
        _make_sc_sign_blade_1x2(),
        "Vertical multi-tenant commercial directory blade sign (sode-kanban) 1x2",
    ))

    # 7. Grounded Rooftop Props (4 parts)
    parts.append((
        "jpc_sc_prop_helipad_3x3",
        "prop",
        _make_sc_prop_helipad_3x3(),
        "Grounded rooftop concrete/asphalt emergency helipad deck 3x3",
    ))
    parts.append((
        "jpc_sc_prop_cooling_2x1",
        "prop",
        _make_sc_prop_cooling_2x1(),
        "Grounded twin commercial rooftop HVAC cooling tower skid 2x1",
    ))
    parts.append((
        "jpc_sc_prop_billboard_2x1",
        "prop",
        _make_sc_prop_billboard_2x1(),
        "Grounded steel-truss rooftop illuminated commercial billboard 2x1",
    ))
    pent = make_rooftop_prop("penthouse_2x2", main_ramp="steel", accent_ramp="coolwhite")
    # Add rooftop red aviation beacon attached cleanly on top-right corner of penthouse roof
    _fill(pent, 25, 1, 28, 4, rc("steel", 0))
    _set(pent, 26, 1, rc("red", 4))
    _set(pent, 26, 2, rc("orange", 4))
    parts.append((
        "jpc_sc_prop_penthouse_2x2",
        "prop",
        pent,
        "Grounded commercial elevator/stair rooftop penthouse (touya) 2x2",
    ))

    return parts


# ===========================================================================
# DISTRICT 2: `shrine_temple` (`jpc_st_*`, 41 parts)
# Verdigris copper & dark kawara curved traditional temple roofs, vermilion
# lacquer pillars & white shikkui plaster, wooden karado temple doors, lattice
# windows, hanging chochin lanterns & wooden plaque signs, chigi/shachihoko.
# ===========================================================================

def _polish_temple_kawara_roof(tiles: dict[str, Image.Image]) -> None:
    """Add authentic Japanese curved sori highlights, onigawara ridge ends & bronze/verdigris ridge clasps."""
    kw_hi, kw_top = rc("kawara", 6), rc("kawara", 7)
    ib_out, ib_dk, ib_mid, ib_hi = rc("ibushi", 0), rc("ibushi", 1), rc("ibushi", 4), rc("ibushi", 6)
    md_mid, md_hi = rc("midori", 4), rc("midori", 6)
    yl_mid, yl_hi = rc("yellow", 3), rc("yellow", 5)

    # Sculpted onigawara ridge end tiles with subtle gold/verdigris crest stud on ridge_l & ridge_r
    rl = tiles["ridge_l"]
    _fill(rl, 1, 1, 5, 8, ib_out)
    _fill(rl, 2, 2, 4, 7, ib_mid)
    _set(rl, 2, 2, ib_hi)
    _set(rl, 3, 4, yl_hi)
    _set(rl, 3, 5, md_hi)

    rr = tiles["ridge_r"]
    _fill(rr, 11, 1, 15, 8, ib_out)
    _fill(rr, 12, 2, 14, 7, ib_mid)
    _set(rr, 12, 2, ib_hi)
    _set(rr, 12, 4, yl_mid)
    _set(rr, 12, 5, md_mid)

    # Central ridge_m verdigris copper & brass ridge-band ornament
    rm = tiles["ridge_m"]
    _fill(rm, 7, 3, 9, 6, md_mid)
    _set(rm, 7, 3, yl_hi)
    _set(rm, 8, 3, md_hi)

    # Curved temple roof sori glint on slope_mB + round nokimarugawara eave discs
    for rx in (1, 5, 9, 13):
        _set(tiles["slope_mB"], rx, 3, kw_top)
        _set(tiles["slope_mB"], rx, 9, kw_hi)
    for key in ("eave_l", "eave_m", "eave_r"):
        im = tiles[key]
        xs = 3 if key == "eave_l" else 1
        xe = 13 if key == "eave_r" else 15
        # Subtle white/vermilion rafter-tail glint under deep temple eaves
        _fill(im, xs, 14, xe, 15, rc("aka", 2))
        for rx in range(xs, xe, 4):
            _set(im, rx, 12, kw_top)
            _set(im, rx + 1, 12, ib_hi)
            _set(im, rx, 13, ib_mid)
            _set(im, rx + 1, 13, ib_dk)
            _set(im, rx, 14, rc("white", 5))


def _build_shikkui_vermilion_walls() -> dict[str, Image.Image]:
    """White shikkui lime plaster framed by vermilion lacquer (red/aka) pillars & nageshi beams."""
    tiles = make_wall_set("white", "red", texture="stucco", plinth_ramp="stone")
    rd_out, rd_dk, rd_mid, rd_hi = rc("red", 0), rc("red", 1), rc("red", 3), rc("red", 4)
    ak_mid, ak_hi = rc("aka", 4), rc("aka", 5)
    wh_lo, wh_mid, wh_hi = rc("white", 3), rc("white", 5), rc("white", 6)
    cd_mid = rc("cedar", 3)

    for k, im in tiles.items():
        is_gf = k.startswith("gf_")
        y_bot = 11 if is_gf else 15
        # Crisp bright white shikkui plaster field
        _fill(im, 0, 2, 16, y_bot, wh_mid)
        for y in range(3, y_bot):
            for x in range(16):
                if (x * 11 + y * 17) % 19 == 0:
                    _set(im, x, y, wh_hi)
                elif (x * 7 + y * 13) % 23 == 0:
                    _set(im, x, y, wh_lo)

        # Top vermilion nageshi tie-beam & cedar bracket shadow
        _fill(im, 0, 0, 16, 1, rd_out)
        _fill(im, 0, 1, 16, 3, rd_mid)
        _fill(im, 0, 1, 16, 2, ak_hi)
        _fill(im, 0, 3, 16, 4, wh_lo)

        if not is_gf:
            _fill(im, 0, 14, 16, 15, cd_mid)
            _fill(im, 0, 15, 16, 16, rd_dk)
        else:
            # Cut granite temple podium foundation stones (kidan)
            _fill(im, 0, 11, 16, 12, rc("stone", 6))
            _fill(im, 0, 12, 16, 15, rc("stone", 4))
            for sx in (5, 11):
                _fill(im, sx, 12, sx + 1, 15, rc("stone", 2))
            _fill(im, 0, 14, 16, 15, rc("stone", 1))
            _fill(im, 0, 15, 16, 16, rc("stone", 0))

        # Vermilion lacquer corner hashira pillars on l / r and intermediate pillar on mB
        if k in ("l", "gf_l"):
            _fill(im, 0, 0, 1, 16, rd_out)
            _fill(im, 1, 0, 3, y_bot, rd_hi)
            _fill(im, 3, 0, 4, y_bot, rd_dk)
        elif k in ("r", "gf_r"):
            _fill(im, 12, 0, 13, y_bot, ak_mid)
            _fill(im, 13, 0, 15, y_bot, rd_mid)
            _fill(im, 15, 0, 16, 16, rd_out)
        elif k == "mB":
            _fill(im, 7, 1, 9, y_bot, rd_mid)
            _fill(im, 7, 1, 8, y_bot, ak_hi)
    return tiles


def _build_temple_cedar_walls() -> dict[str, Image.Image]:
    """Aged cedar & darkwood timber temple wall with warm aka lacquer upper beam & granite kidan base."""
    tiles = make_wall_set("cedar", "darkwood", texture="wood_siding", plinth_ramp="stone")
    dw_out, dw_dk, dw_mid = rc("darkwood", 0), rc("darkwood", 2), rc("darkwood", 4)
    cd_lo, cd_mid, cd_hi = rc("cedar", 1), rc("cedar", 3), rc("cedar", 5)
    ak_dk, ak_mid = rc("aka", 2), rc("aka", 4)

    for k, im in tiles.items():
        is_gf = k.startswith("gf_")
        y_bot = 11 if is_gf else 15
        x0 = 2 if k.endswith("_l") else 0
        x1 = 14 if k.endswith("_r") else 16
        # Horizontal cedar board courses + fine vertical wood grain accents
        for y in range(3, y_bot):
            for x in range(x0, x1):
                if y % 4 == 3:
                    _set(im, x, y, cd_lo)
                elif y % 4 == 0:
                    _set(im, x, y, cd_hi if (x + y) % 5 != 0 else cd_mid)
                else:
                    _set(im, x, y, cd_mid)
        # Upper aka/vermilion tie beam
        _fill(im, x0, 1, x1, 2, ak_mid)
        _fill(im, x0, 2, x1, 3, ak_dk)
        if k == "mB":
            # Intermediate timber pillar with brass kanagu tie plate
            _fill(im, 7, 1, 9, y_bot, dw_mid)
            _fill(im, 7, 1, 8, y_bot, cd_hi)
            _set(im, 7, 7, rc("yellow", 4))
        if is_gf:
            for sx in range(x0 + 2, x1, 5):
                _set(im, sx, 12, rc("stone", 6))
                _set(im, sx, 13, rc("stone", 2))
        if k.endswith("_l"):
            _fill(im, 0, 0, 1, 16, dw_out)
            _fill(im, 1, 0, 2, y_bot, cd_hi)
        elif k.endswith("_r"):
            _fill(im, 14, 0, 15, y_bot, dw_dk)
            _fill(im, 15, 0, 16, 16, dw_out)
    return tiles


def _make_st_win_renji() -> Image.Image:
    """16x16 authentic Heian/Kyoto temple renjimado window (vermilion frame + verdigris green vertical bars)."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    rd_out, rd_mid, rd_hi = rc("red", 0), rc("red", 3), rc("aka", 5)
    md_dk, md_mid, md_hi = rc("midori", 1), rc("midori", 4), rc("midori", 6)
    ch_dk = rc("cha", 1)

    _fill(im, 2, 2, 14, 14, rd_out)
    _fill(im, 2, 2, 14, 3, rd_hi)
    _fill(im, 3, 3, 13, 12, ch_dk)
    # Iconic ao-renji green-lacquered vertical wooden slats
    for x in range(4, 13, 2):
        _fill(im, x, 3, x + 1, 12, md_mid)
        _set(im, x, 3, md_hi)
        _set(im, x, 11, md_dk)
    # Horizontal cross tie-bar & vermilion sill
    _fill(im, 3, 7, 13, 8, rd_mid)
    _fill(im, 1, 12, 15, 13, rd_hi)
    _fill(im, 1, 13, 15, 14, rd_out)
    return im


def _make_st_win_katou() -> Image.Image:
    """16x16 Zen Buddhist temple katoumado (cusped bell-arch flame window) with shoji glow."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    dw_out, dw_mid = rc("darkwood", 1), rc("darkwood", 3)
    cd_lo, cd_mid, cd_hi = rc("cedar", 1), rc("cedar", 3), rc("cedar", 5)
    cr_lo, cr_mid, cr_hi = rc("cream", 4), rc("cream", 5), rc("cream", 6)

    # Stepped cusped bell silhouette (connected single component)
    _fill(im, 6, 1, 10, 3, dw_out)
    _fill(im, 4, 2, 12, 5, dw_out)
    _fill(im, 3, 5, 13, 11, dw_out)
    _fill(im, 2, 10, 14, 14, dw_out)
    _fill(im, 5, 3, 11, 12, cd_lo)

    # Warm glowing shoji interior shaped as cusped bell
    _fill(im, 7, 2, 9, 4, cr_hi)
    _fill(im, 5, 3, 11, 6, cr_mid)
    _fill(im, 4, 6, 12, 12, cr_mid)
    _fill(im, 3, 11, 13, 12, cr_lo)

    # Fine kumiko lattice crossbars inside katoumado
    _fill(im, 7, 3, 9, 12, cd_mid)
    _fill(im, 4, 7, 12, 8, cd_mid)
    _fill(im, 4, 10, 12, 11, dw_mid)
    _set(im, 6, 4, cr_hi)
    _set(im, 9, 4, cr_hi)

    # Wide flared wooden base sill characteristic of katoumado
    _fill(im, 1, 12, 15, 13, cd_hi)
    _fill(im, 1, 13, 15, 14, dw_out)
    return im


def _make_st_win_koushi() -> Image.Image:
    """16x16 traditional cedar & darkwood fine koushi wooden grille temple window."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    dw_out, dw_dk = rc("darkwood", 0), rc("darkwood", 2)
    cd_lo, cd_mid, cd_hi = rc("cedar", 1), rc("cedar", 3), rc("cedar", 5)

    _fill(im, 1, 1, 15, 3, dw_out)
    _fill(im, 2, 2, 14, 3, cd_hi)
    _fill(im, 2, 3, 14, 14, dw_out)
    _fill(im, 3, 4, 13, 13, rc("cha", 1))
    _fill(im, 5, 6, 11, 10, rc("yellow", 2))
    for x in range(3, 13, 2):
        _fill(im, x, 4, x + 1, 13, cd_mid)
        _set(im, x, 4, cd_hi)
    _fill(im, 3, 7, 13, 8, cd_lo)
    _fill(im, 3, 10, 13, 11, cd_lo)
    _fill(im, 1, 13, 15, 14, cd_hi)
    _fill(im, 1, 14, 15, 15, dw_dk)
    return im


def _make_st_win_renji_2x1() -> Image.Image:
    """32x16 wide shrine/temple sanctuary renjimado & shoji screen window framed in vermilion."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    rd_out, rd_mid, rd_hi = rc("red", 0), rc("red", 3), rc("aka", 5)
    md_mid, md_hi = rc("midori", 4), rc("midori", 6)
    cd_mid, cd_hi = rc("cedar", 3), rc("cedar", 5)
    cr_mid, cr_hi = rc("cream", 5), rc("cream", 6)

    _fill(im, 1, 2, 31, 14, rd_out)
    _fill(im, 2, 2, 30, 3, rd_hi)
    # Left & right ao-renji green lattice bays + center glowing shoji sanctuary screen
    _fill(im, 3, 3, 11, 12, rc("cha", 1))
    _fill(im, 21, 3, 29, 12, rc("cha", 1))
    for x in (4, 6, 8, 10, 22, 24, 26, 28):
        _fill(im, x, 3, x + 1, 12, md_mid)
        _set(im, x, 3, md_hi)
    _fill(im, 11, 3, 21, 12, rd_mid)
    _fill(im, 12, 4, 20, 12, cr_mid)
    _fill(im, 12, 4, 20, 5, cr_hi)
    _fill(im, 15, 4, 17, 12, cd_mid)
    _fill(im, 12, 8, 20, 9, cd_mid)
    # Grounded cedar & vermilion sill
    _fill(im, 1, 12, 31, 13, cd_hi)
    _fill(im, 1, 13, 31, 14, rd_out)
    return im


def _make_st_door_karado_2x2() -> Image.Image:
    """32x32 RPG-scale traditional Buddhist temple karado paneled cedar double doors with brass studs."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    dw_out, dw_dk, dw_mid = rc("darkwood", 0), rc("darkwood", 2), rc("darkwood", 4)
    cd_lo, cd_mid, cd_hi = rc("cedar", 1), rc("cedar", 3), rc("cedar", 5)
    rd_out, rd_mid, rd_hi = rc("red", 0), rc("red", 3), rc("aka", 5)
    yl_mid, yl_hi = rc("yellow", 3), rc("yellow", 5)

    # Ornate temple lintel beam & bracket cornice (y=0..5)
    _fill(im, 1, 0, 31, 5, dw_out)
    _fill(im, 2, 1, 30, 3, rd_hi)
    _fill(im, 2, 3, 30, 4, cd_mid)
    for bx in (4, 11, 19, 26):
        _fill(im, bx, 1, bx + 2, 4, yl_mid)
        _set(im, bx, 1, yl_hi)

    # Vermilion outer pillar jambs (x=2..5, x=27..30, y=5..30)
    _fill(im, 2, 5, 30, 30, dw_out)
    _fill(im, 3, 5, 5, 30, rd_hi)
    _fill(im, 27, 5, 29, 30, rd_mid)

    # Upper carved wooden transom grille (ranma, y=5..10)
    _fill(im, 5, 5, 27, 10, dw_dk)
    for gx in range(6, 26, 2):
        _fill(im, gx, 6, gx + 1, 9, cd_hi if gx % 4 == 2 else cd_mid)
    _fill(im, 5, 10, 27, 12, rd_out)
    _fill(im, 5, 11, 27, 12, cd_hi)

    # Heavy double karado paneled cedar doors (y=12..30, left=6..15, right=17..26)
    _fill(im, 6, 12, 26, 30, cd_mid)
    _fill(im, 15, 12, 17, 30, dw_out)
    for px0, px1 in ((7, 14), (18, 25)):
        # Upper carved coffer panel
        _fill(im, px0, 13, px1, 18, dw_mid)
        _fill(im, px0 + 1, 14, px1 - 1, 17, cd_hi)
        # Middle horizontal rail studded with golden chigaya bosses
        _fill(im, px0, 19, px1, 22, cd_lo)
        for sx in (px0 + 1, px0 + 3, px1 - 2):
            _set(im, sx, 20, yl_hi)
        # Lower sunken panel
        _fill(im, px0, 23, px1, 29, dw_mid)
        _fill(im, px0 + 1, 24, px1 - 1, 28, cd_lo)

    # Brass ring knockers (hachi-kanagu) near center seam
    _fill(im, 13, 21, 15, 23, yl_hi)
    _fill(im, 17, 21, 19, 23, yl_hi)

    # Cut stone temple threshold step flush at y=30..31
    _fill(im, 1, 30, 31, 31, rc("stone", 6))
    _fill(im, 1, 31, 31, 32, rc("stone", 1))
    return im


def _make_st_door_karado_2x1() -> Image.Image:
    """32x16 compact 1-row wooden karado temple double portal with brass studs."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    dw_out, dw_mid = rc("darkwood", 0), rc("darkwood", 4)
    cd_lo, cd_mid, cd_hi = rc("cedar", 1), rc("cedar", 3), rc("cedar", 5)
    rd_mid, rd_hi = rc("red", 3), rc("aka", 5)
    yl_hi = rc("yellow", 5)

    _fill(im, 1, 0, 31, 3, dw_out)
    _fill(im, 2, 1, 30, 2, rd_hi)
    _fill(im, 2, 3, 30, 15, dw_out)
    _fill(im, 3, 3, 5, 14, rd_hi)
    _fill(im, 27, 3, 29, 14, rd_mid)

    _fill(im, 5, 3, 27, 14, cd_mid)
    _fill(im, 15, 3, 17, 14, dw_out)
    for px0, px1 in ((6, 14), (18, 26)):
        _fill(im, px0, 4, px1, 8, dw_mid)
        _fill(im, px0 + 1, 5, px1 - 1, 7, cd_hi)
        _fill(im, px0, 10, px1, 13, cd_lo)
        _set(im, px0 + 2, 9, yl_hi)
        _set(im, px1 - 3, 9, yl_hi)
    _set(im, 14, 9, yl_hi)
    _set(im, 17, 9, yl_hi)

    _fill(im, 1, 14, 31, 15, rc("stone", 6))
    _fill(im, 1, 15, 31, 16, rc("stone", 1))
    return im


def _make_st_door_haiden_2x2() -> Image.Image:
    """32x32 Shinto shrine haiden worship portal with shimenawa sacred rope, shide & saisen offering box."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    dw_out, dw_dk = rc("darkwood", 0), rc("darkwood", 2)
    rd_out, rd_mid, rd_hi = rc("red", 0), rc("red", 3), rc("aka", 5)
    st_lo, st_mid, st_hi = rc("straw", 2), rc("straw", 4), rc("straw", 5)
    cd_lo, cd_mid, cd_hi = rc("cedar", 1), rc("cedar", 3), rc("cedar", 5)
    wh_hi = rc("white", 6)

    # Vermilion kasagi/nageshi lintel (y=0..5)
    _fill(im, 0, 0, 32, 5, rd_out)
    _fill(im, 1, 1, 31, 4, rd_mid)
    _fill(im, 1, 1, 31, 2, rd_hi)

    # Vermilion outer shrine pillars (x=1..5, x=27..31, y=5..30)
    _fill(im, 1, 5, 31, 30, dw_out)
    _fill(im, 2, 5, 5, 30, rd_hi)
    _fill(im, 27, 5, 30, 30, rd_mid)

    # Deep shadowed sanctuary interior with warm lantern glow & shoji lattice behind
    _fill(im, 5, 5, 27, 30, dw_dk)
    _fill(im, 8, 12, 24, 22, rc("cream", 4))
    for gx in range(9, 24, 3):
        _fill(im, gx, 12, gx + 1, 22, cd_mid)
    _fill(im, 8, 16, 24, 17, cd_mid)

    # Braided golden-straw shimenawa sacred rope draped across upper opening (y=5..9)
    _fill(im, 5, 6, 27, 8, st_mid)
    _fill(im, 9, 5, 23, 9, st_mid)
    for sx in range(6, 26, 3):
        _set(im, sx, 6, st_hi)
        _set(im, sx + 1, 8, st_lo)
    # Four white zigzag shide paper streamers hanging from shimenawa (y=8..13)
    for zx in (8, 13, 18, 23):
        _fill(im, zx, 8, zx + 2, 10, wh_hi)
        _fill(im, zx + 1, 10, zx + 3, 12, wh_hi)
        _set(im, zx, 12, wh_hi)

    # Slatted wooden saisen-bako (offering chest) centered at bottom (x=9..23, y=22..30)
    _fill(im, 9, 22, 23, 30, dw_out)
    _fill(im, 10, 23, 22, 25, cd_hi)
    for sx in range(11, 22, 2):
        _set(im, sx, 24, dw_out)  # coin slats on top of offering box
    _fill(im, 10, 25, 22, 29, cd_mid)
    _fill(im, 10, 27, 22, 28, cd_lo)
    _fill(im, 14, 26, 18, 28, rc("yellow", 4))  # brass crest plate

    # Stone shrine steps flush at y=30..31
    _fill(im, 0, 30, 32, 31, rc("stone", 6))
    _fill(im, 0, 31, 32, 32, rc("stone", 1))
    return im


def _make_st_awning_copper_2x1() -> Image.Image:
    """32x16 patinated verdigris copper (midori) traditional hisashi pent-eave canopy."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    md_out, md_dk, md_lo, md_mid, md_hi, md_top = (
        rc("midori", 0), rc("midori", 1), rc("midori", 2), rc("midori", 4), rc("midori", 6), rc("midori", 7),
    )
    yl_mid, yl_hi = rc("yellow", 3), rc("yellow", 5)
    rd_mid = rc("red", 3)

    # Wall flashing bar (y=3..4)
    _fill(im, 2, 3, 30, 4, md_out)
    # Sloped verdigris standing-seam copper rooflet (y=4..11) with curved upturned corner tips
    _fill(im, 1, 4, 31, 11, md_out)
    _set(im, 0, 9, md_out)
    _set(im, 0, 10, yl_hi)
    _set(im, 31, 9, md_out)
    _set(im, 31, 10, yl_mid)
    for y in range(4, 10):
        for x in range(2, 30):
            if x % 5 == 0:
                col = md_lo
            elif x % 5 == 1:
                col = md_top if y < 6 else md_hi
            else:
                col = md_hi if y == 4 else (md_lo if y == 9 else md_mid)
            _set(im, x, y, col)

    # Golden brass corner fittings + vermilion under-eave rafter beam + cast shadow
    _fill(im, 2, 10, 30, 11, md_dk)
    _set(im, 2, 10, yl_hi)
    _set(im, 15, 10, yl_hi)
    _set(im, 16, 10, yl_mid)
    _set(im, 29, 10, yl_hi)
    _fill(im, 2, 11, 30, 12, rd_mid)
    _fill(im, 3, 12, 29, 13, rc("darkwood", 1))
    return im


def _make_st_awning_karahafu_2x1() -> Image.Image:
    """32x16 curved karahafu (undulating bow-shaped temple/shrine entry gable) in verdigris copper & gold."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    md_out, md_lo, md_mid, md_hi, md_top = (
        rc("midori", 0), rc("midori", 2), rc("midori", 4), rc("midori", 6), rc("midori", 7),
    )
    dw_out, dw_mid = rc("darkwood", 0), rc("darkwood", 3)
    cd_hi = rc("cedar", 5)
    yl_mid, yl_hi = rc("yellow", 3), rc("yellow", 5)
    rd_mid = rc("red", 3)

    # Curved bow profile: rises gracefully toward center x=15..16 (y_top=1 at center, curving to y_top=7 at wings)
    for x in range(1, 31):
        dx = abs(x - 15.5)
        y_top = int(2 + (dx * dx) / 36.0)
        y_bot = min(13, y_top + 6)
        _fill(im, x, y_top - 1, x + 1, y_bot + 1, md_out)
        _set(im, x, y_top, md_top if x < 18 else md_hi)
        _fill(im, x, y_top + 1, x + 1, y_top + 3, md_mid if x % 4 != 0 else md_hi)
        # Carved darkwood/gold curved bargeboard arch underneath copper
        _set(im, x, y_top + 3, yl_hi if dx < 4 else cd_hi)
        _fill(im, x, y_top + 4, x + 1, y_bot, dw_mid)

    # Continuous horizontal vermilion tie-beam under the arch so interior cavity is shadowed & 100% solid
    _fill(im, 3, 10, 29, 12, rd_mid)
    _fill(im, 2, 12, 30, 13, dw_out)
    # Golden gegyo pendant drop ornament at center peak of arch
    _fill(im, 14, 5, 18, 8, yl_mid)
    _fill(im, 15, 5, 17, 7, yl_hi)
    _set(im, 15, 1, yl_hi)
    _set(im, 16, 1, md_lo)
    return im


def _make_st_sign_chochin_2x1() -> Image.Image:
    """32x16 sacred shrine/temple white-and-vermilion hanging chochin lanterns on continuous beam."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    dw_out = rc("darkwood", 1)
    rd_out, rd_mid, rd_hi = rc("red", 0), rc("red", 3), rc("aka", 5)
    wh_lo, wh_mid, wh_hi = rc("cream", 4), rc("cream", 6), rc("white", 6)
    yl_hi = rc("yellow", 5)

    # Continuous vermilion & cedar eave beam (y=2..5) — single 8-connected component
    _fill(im, 1, 2, 31, 3, dw_out)
    _fill(im, 1, 3, 31, 4, rd_hi)
    _fill(im, 1, 4, 31, 5, rd_mid)

    # Three plump shrine chochin lanterns (white body with vermilion top/bottom crest bands)
    for cx, is_red in ((6, False), (16, True), (26, False)):
        _fill(im, cx - 2, 5, cx + 2, 6, dw_out)
        _fill(im, cx - 3, 6, cx + 3, 13, rd_out if is_red else dw_out)
        if is_red:
            _fill(im, cx - 2, 6, cx + 2, 13, rd_mid)
            _fill(im, cx - 2, 7, cx + 2, 11, rd_hi)
            _fill(im, cx - 1, 8, cx + 1, 11, rc("orange", 4))
            _set(im, cx, 9, yl_hi)
        else:
            _fill(im, cx - 2, 6, cx + 2, 13, wh_mid)
            _fill(im, cx - 2, 6, cx + 2, 7, rd_mid)
            _fill(im, cx - 2, 12, cx + 2, 13, rd_mid)
            _fill(im, cx - 1, 7, cx + 1, 11, wh_hi)
            _set(im, cx, 8, yl_hi)
            _set(im, cx - 1, 10, wh_lo)
            _set(im, cx, 9, dw_out)  # abstract vertical calligraphic stroke
        _fill(im, cx - 2, 13, cx + 2, 14, dw_out)
        _fill(im, cx - 1, 14, cx + 1, 15, yl_hi)
    return im


def _make_st_sign_plaque_1x1() -> Image.Image:
    """16x16 carved wooden temple/shrine hengaku name plaque with gold-leaf rim & calligraphy."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    dw_out, dw_dk, dw_mid = rc("darkwood", 1), rc("darkwood", 2), rc("darkwood", 3)
    yl_lo, yl_mid, yl_hi = rc("yellow", 2), rc("yellow", 4), rc("yellow", 5)

    _fill(im, 3, 2, 13, 14, dw_out)
    _fill(im, 4, 3, 12, 13, yl_mid)
    _fill(im, 4, 3, 12, 4, yl_hi)
    _fill(im, 5, 4, 11, 12, dw_dk)
    _fill(im, 6, 4, 10, 12, dw_mid)
    # Crisp vertical golden kanji-like brush strokes (abstract, zero text/logos)
    for gy in (5, 7, 9, 10):
        _fill(im, 7, gy, 9, gy + 1, yl_hi)
    _set(im, 8, 6, yl_lo)
    _set(im, 7, 11, yl_hi)
    return im


def _make_st_sign_ema_2x1() -> Image.Image:
    """32x16 wooden shrine ema votive tablet rack & notice board with miniature cedar rooflet."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    dw_out, dw_mid = rc("darkwood", 1), rc("darkwood", 3)
    cd_lo, cd_mid, cd_hi = rc("cedar", 1), rc("cedar", 3), rc("cedar", 5)
    cr_mid, cr_hi = rc("cream", 4), rc("cream", 6)
    rd_mid = rc("red", 3)

    # Miniature copper/wood pent rooflet across top (y=1..4)
    _fill(im, 1, 1, 31, 4, dw_out)
    _fill(im, 2, 2, 30, 3, cd_hi)
    _fill(im, 2, 3, 30, 4, cd_mid)

    # Frame & wooden backboard (x=2..30, y=4..14)
    _fill(im, 2, 4, 30, 14, dw_out)
    _fill(im, 3, 4, 29, 13, dw_mid)
    # Two rows of hanging pentagonal tan ema wooden plaques with red ties
    for ry in (5, 9):
        for ex in range(4, 27, 4):
            _set(im, ex + 1, ry, rd_mid)
            _fill(im, ex, ry + 1, ex + 3, ry + 3, cr_hi if (ex + ry) % 8 == 1 else cr_mid)
    # Grounded wall cleat rail
    _fill(im, 3, 13, 29, 14, cd_lo)
    return im


def _make_st_prop_chigi_2x1() -> Image.Image:
    """32x16 Shinto shrine rooftop forked chigi finials & katsuogi billets on grounded ridge saddle."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    dw_out = rc("darkwood", 1)
    cd_mid, cd_hi = rc("cedar", 3), rc("cedar", 5)
    ib_out, ib_mid, ib_hi = rc("ibushi", 0), rc("ibushi", 3), rc("ibushi", 5)
    yl_mid, yl_hi = rc("yellow", 3), rc("yellow", 5)

    # Grounded ridge saddle beam across bottom (x=1..31, y=10..15)
    _fill(im, 1, 10, 31, 15, ib_out)
    _fill(im, 2, 11, 30, 13, ib_hi)
    _fill(im, 2, 13, 30, 14, ib_mid)

    # Crossed X-shaped forked chigi horns on left (x=3..10) and right (x=22..29)
    for cx in (6, 25):
        for d in range(5):
            # Left-leaning horn
            _fill(im, cx - 1 - d // 2, 9 - d * 2, cx + 1 - d // 2, 11 - d * 2, dw_out)
            _set(im, cx - d // 2, 9 - d * 2, yl_hi if d == 4 else cd_hi)
            # Right-leaning horn
            _fill(im, cx + d // 2, 9 - d * 2, cx + 2 + d // 2, 11 - d * 2, dw_out)
            _set(im, cx + 1 + d // 2, 9 - d * 2, yl_hi if d == 4 else cd_mid)
        _fill(im, cx - 1, 7, cx + 2, 11, cd_hi)

    # Three cylindrical gold-capped katsuogi logs resting along center ridge (x=11..21)
    for kx in (11, 15, 19):
        _fill(im, kx, 7, kx + 3, 11, dw_out)
        _fill(im, kx, 8, kx + 3, 10, cd_mid)
        _set(im, kx, 8, yl_hi)
        _set(im, kx + 2, 8, yl_mid)
    return im


def _make_st_prop_shachihoko_2x1() -> Image.Image:
    """32x16 pair of golden/patinated temple rooftop shachihoko finials on grounded kawara ridge."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    ib_out, ib_mid, ib_hi = rc("ibushi", 0), rc("ibushi", 3), rc("ibushi", 5)
    yl_out, yl_lo, yl_mid, yl_hi = rc("yellow", 0), rc("yellow", 2), rc("yellow", 4), rc("yellow", 5)
    md_mid, md_hi = rc("midori", 4), rc("midori", 6)

    # Grounded kawara ridge beam across bottom (x=1..31, y=11..15)
    _fill(im, 1, 11, 31, 15, ib_out)
    _fill(im, 2, 12, 30, 13, ib_hi)
    _fill(im, 2, 13, 30, 14, ib_mid)
    # Central bronze/verdigris sacred jewel crest (kaerumata/houju) at x=14..18
    _fill(im, 14, 7, 18, 12, ib_out)
    _fill(im, 15, 8, 17, 11, md_mid)
    _set(im, 15, 7, md_hi)
    _set(im, 16, 8, yl_hi)

    # Left upturned golden shachihoko (x=2..9, tail curving up at outer edge, head inward)
    _fill(im, 2, 2, 6, 12, yl_out)
    _fill(im, 5, 6, 9, 12, yl_out)
    _fill(im, 3, 3, 5, 10, yl_hi)      # tall arched golden tail fin
    _set(im, 3, 2, yl_hi)
    _fill(im, 5, 7, 8, 11, yl_mid)     # scaled carp-tiger body & head
    _set(im, 7, 8, yl_hi)

    # Right upturned golden shachihoko (mirrored at x=23..30)
    _fill(im, 26, 2, 30, 12, yl_out)
    _fill(im, 23, 6, 27, 12, yl_out)
    _fill(im, 27, 3, 29, 10, yl_mid)
    _set(im, 28, 2, yl_hi)
    _fill(im, 24, 7, 27, 11, yl_lo)
    _fill(im, 24, 7, 26, 9, yl_hi)
    return im


def _make_st_prop_sorin_1x2() -> Image.Image:
    """16x32 Buddhist temple/pagoda rooftop bronze & verdigris sorin finial spire on stepped tile base."""
    im = Image.new("RGBA", (16, 32), TRANSPARENT)
    ib_out, ib_mid, ib_hi = rc("ibushi", 0), rc("ibushi", 3), rc("ibushi", 5)
    md_out, md_mid, md_hi = rc("midori", 0), rc("midori", 4), rc("midori", 6)
    yl_lo, yl_mid, yl_hi = rc("yellow", 2), rc("yellow", 4), rc("yellow", 5)

    # Sacred houju flame jewel tip (y=1..5)
    _fill(im, 7, 1, 9, 5, md_out)
    _set(im, 7, 1, yl_hi)
    _fill(im, 6, 3, 10, 6, yl_mid)
    _set(im, 7, 3, yl_hi)

    # Nine-ringed bronze/verdigris kurin spire column (y=6..21)
    _fill(im, 6, 6, 10, 22, md_out)
    for y in range(6, 21):
        if y % 2 == 0:
            _fill(im, 5, y, 11, y + 1, md_out)
            _fill(im, 6, y, 8, y + 1, yl_hi)
            _fill(im, 8, y, 10, y + 1, md_mid)
        else:
            _fill(im, 7, y, 9, y + 1, md_hi if y < 14 else yl_lo)

    # Inverted lotus bowl (ukebana) & square roban bronze box base (y=21..27)
    _fill(im, 4, 21, 12, 24, md_out)
    _fill(im, 5, 22, 11, 23, md_hi)
    _fill(im, 3, 24, 13, 28, ib_out)
    _fill(im, 4, 25, 12, 27, md_mid)
    _fill(im, 4, 25, 8, 26, yl_mid)

    # Grounded ibushi roof-ridge saddle base flush to y=30..31
    _fill(im, 1, 28, 15, 31, ib_out)
    _fill(im, 2, 28, 14, 30, ib_hi)
    _fill(im, 2, 30, 14, 31, ib_mid)
    return im


def _make_st_prop_copper_gable_2x1() -> Image.Image:
    """32x16 grounded patinated verdigris copper chidori-hafu triangular temple dormer gable."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    md_out, md_lo, md_mid, md_hi, md_top = (
        rc("midori", 0), rc("midori", 2), rc("midori", 4), rc("midori", 6), rc("midori", 7),
    )
    dw_out, dw_mid = rc("darkwood", 0), rc("darkwood", 3)
    cd_hi = rc("cedar", 5)
    yl_mid, yl_hi = rc("yellow", 3), rc("yellow", 5)

    # Triangular chidori-hafu gable rising from base x=2..30 (y=13) to apex x=15..17 (y=1)
    for dy in range(1, 14):
        half_w = min(14, dy + 1)
        x0, x1 = 16 - half_w, 16 + half_w
        _fill(im, x0, dy, x1, dy + 1, md_out)
        if half_w >= 3:
            # Verdigris copper bargeboard slopes (left bright sunlit, right shaded patina)
            _fill(im, x0 + 1, dy, x0 + 3, dy + 1, md_top if dy < 7 else md_hi)
            _fill(im, x1 - 3, dy, x1 - 1, dy + 1, md_mid if dy < 7 else md_lo)
        if half_w >= 5:
            # Recessed darkwood & golden lattice tympanum inside gable triangle
            _fill(im, x0 + 3, dy, x1 - 3, dy + 1, dw_mid)
            if dy % 2 == 0:
                _fill(im, x0 + 4, dy, x1 - 4, dy + 1, cd_hi)

    # Golden gegyo apex ornament & grounded darkwood/copper base curb (y=13..15)
    _fill(im, 15, 3, 17, 6, yl_hi)
    _set(im, 15, 1, yl_hi)
    _set(im, 2, 13, yl_hi)
    _set(im, 29, 13, yl_mid)
    _fill(im, 1, 13, 31, 15, dw_out)
    _fill(im, 2, 13, 30, 14, md_mid)
    return im


def build_shrine_temple() -> list[tuple[str, str, Image.Image, str]]:
    """Build 41 verified parts for `shrine_temple` (`jpc_st_*`)."""
    parts: list[tuple[str, str, Image.Image, str]] = []

    # 1. Curved Traditional Temple Sloped Roof Set (10 parts)
    kawara = make_sloped_roof_set("kawara", "ibushi", pattern="kawara")
    _polish_temple_kawara_roof(kawara)
    for k, im in kawara.items():
        parts.append((
            f"jpc_st_roof_kawara_{k}",
            "roof",
            im,
            f"Traditional dark kawara/ibushi curved temple roof with verdigris/gold ridge clasp ({k})",
        ))

    # 2. Wall Sets x 2 (14 parts)
    for k, im in _build_shikkui_vermilion_walls().items():
        parts.append((
            f"jpc_st_wall_shikkui_{k}",
            "wall",
            im,
            f"Japanese temple white shikkui plaster & vermilion lacquer pillar wall ({k})",
        ))
    for k, im in _build_temple_cedar_walls().items():
        parts.append((
            f"jpc_st_wall_cedar_{k}",
            "wall",
            im,
            f"Traditional Japanese cedar & darkwood timber shrine/temple wall ({k})",
        ))

    # 3. Windows (4 parts)
    parts.append(("jpc_st_win_renji", "window", _make_st_win_renji(), "Temple vermilion & verdigris renjimado lattice window 1x1"))
    parts.append(("jpc_st_win_katou", "window", _make_st_win_katou(), "Zen temple cusped bell-arch katoumado window 1x1"))
    parts.append(("jpc_st_win_koushi", "window", _make_st_win_koushi(), "Traditional cedar koushi wooden grille window 1x1"))
    parts.append(("jpc_st_win_renji_2x1", "window", _make_st_win_renji_2x1(), "Wide sanctuary renjimado & shoji screen window 2x1"))

    # 4. Doors (4 parts)
    parts.append(("jpc_st_door_karado_2x2", "door", _make_st_door_karado_2x2(), "Buddhist temple paneled cedar karado double doors 2x2"))
    parts.append(("jpc_st_door_karado_2x1", "door", _make_st_door_karado_2x1(), "Compact wooden karado temple double portal 2x1"))
    parts.append(("jpc_st_door_haiden_2x2", "door", _make_st_door_haiden_2x2(), "Shinto shrine haiden portal with shimenawa & offering box 2x2"))
    door_kuri = make_door_overlay("darkwood", "cedar", width_tiles=1, height_tiles=2, style="sliding_jp", canopy_ramp="aka")
    parts.append(("jpc_st_door_kuri_1x2", "door", door_kuri, "Sub-temple / shamusho sliding cedar shoji entrance 1x2"))

    # 5. Awnings / Verdigris Copper Porch Canopies (2 parts)
    parts.append(("jpc_st_awning_copper_2x1", "awning", _make_st_awning_copper_2x1(), "Verdigris copper traditional hisashi porch canopy 2x1"))
    parts.append(("jpc_st_awning_karahafu_2x1", "awning", _make_st_awning_karahafu_2x1(), "Verdigris copper curved karahafu imperial/temple gable canopy 2x1"))

    # 6. Signs & Hanging Lanterns (3 parts)
    parts.append(("jpc_st_sign_chochin_2x1", "sign", _make_st_sign_chochin_2x1(), "Hanging white & vermilion sacred chochin lanterns 2x1"))
    parts.append(("jpc_st_sign_plaque_1x1", "sign", _make_st_sign_plaque_1x1(), "Carved wooden hengaku temple/shrine name plaque 1x1"))
    parts.append(("jpc_st_sign_ema_2x1", "sign", _make_st_sign_ema_2x1(), "Shrine wooden ema votive plaque rack & notice board 2x1"))

    # 7. Grounded Rooftop Ornaments (4 parts)
    parts.append(("jpc_st_prop_chigi_2x1", "prop", _make_st_prop_chigi_2x1(), "Shinto shrine rooftop chigi & katsuogi ridge finials 2x1"))
    parts.append(("jpc_st_prop_shachihoko_2x1", "prop", _make_st_prop_shachihoko_2x1(), "Golden temple rooftop shachihoko carp-tiger finials 2x1"))
    parts.append(("jpc_st_prop_sorin_1x2", "prop", _make_st_prop_sorin_1x2(), "Buddhist temple/pagoda bronze & verdigris sorin spire 1x2"))
    parts.append(("jpc_st_prop_copper_gable_2x1", "prop", _make_st_prop_copper_gable_2x1(), "Grounded verdigris copper chidori-hafu dormer gable 2x1"))

    return parts


# ===========================================================================
# DISTRICT 3: `harbor_factory` (`jpc_hf_*`, 42 parts)
# Corrugated slate-blue steel & Meiji red-brick port warehouse walls, flat
# industrial roofs & corrugated pitched roofs, wide roll-up warehouse shutters,
# loading dock doors, clerestory factory windows, port signage, rooftop exhaust
# fans & water tanks.
# ===========================================================================

def _polish_corrugated_port_roof(tiles: dict[str, Image.Image]) -> None:
    """Enhance corrugated slate-blue (`tile`/`steel`/`asphalt`) pitched warehouse roof."""
    st_lo, st_mid, st_hi = rc("steel", 2), rc("steel", 4), rc("steel", 6)
    as_out, as_dk, as_mid = rc("asphalt", 0), rc("asphalt", 1), rc("asphalt", 3)
    tl_top = rc("tile", 6)

    # Riveted galvanized ridge flashing bolts along ridge_l / ridge_m / ridge_r
    for key in ("ridge_l", "ridge_m", "ridge_r"):
        im = tiles[key]
        xs = 3 if key == "ridge_l" else 1
        xe = 13 if key == "ridge_r" else 15
        for rx in range(xs, xe, 4):
            _set(im, rx, 4, st_hi)
            _set(im, rx, 6, as_dk)

    # Translucent fiberglass skylight rib glints on slope_mB
    for rx in (4, 7, 10):
        for ry in range(2, 13):
            if ry != 8:
                _set(tiles["slope_mB"], rx, ry, tl_top if ry < 8 else st_hi)

    # Heavy asphalt/steel industrial rainwater box-gutter along eaves
    for key in ("eave_l", "eave_m", "eave_r"):
        im = tiles[key]
        xs = 2 if key == "eave_l" else 0
        xe = 14 if key == "eave_r" else 16
        _fill(im, xs, 13, xe, 14, st_mid)
        _fill(im, xs, 14, xe, 15, as_mid)
        _fill(im, xs, 15, xe, 16, as_out)
        for bx in range(xs + 2, xe, 5):
            _set(im, bx, 13, st_lo)


def _build_corrugated_port_walls() -> dict[str, Image.Image]:
    """Corrugated slate-blue steel (`tile` + `steel`) port warehouse wall with asphalt crash plinth."""
    tiles = make_wall_set("tile", "steel", texture="corrugated", plinth_ramp="asphalt")
    st_lo, st_mid, st_hi = rc("steel", 2), rc("steel", 4), rc("steel", 6)
    as_out, as_dk, as_mid, as_hi = rc("asphalt", 0), rc("asphalt", 1), rc("asphalt", 3), rc("asphalt", 4)

    for k, im in tiles.items():
        is_gf = k.startswith("gf_")
        x0 = 2 if k.endswith("_l") else 0
        x1 = 14 if k.endswith("_r") else 16
        # Horizontal steel wind-girt seam across middle of corrugated sheets (y=8)
        _fill(im, x0, 8, x1, 9, st_lo)
        for rx in range(x0 + 1, x1, 3):
            _set(im, rx, 8, st_hi)
        if k == "mB":
            # Vertical structural steel H-column splice
            _fill(im, 7, 1, 9, 11 if is_gf else 15, st_mid)
            _fill(im, 7, 1, 8, 11 if is_gf else 15, st_hi)
        if is_gf:
            # Heavy reinforced asphalt/concrete port dock bumper plinth with subtle yellow safety ticks
            _fill(im, x0, 11, x1, 12, as_hi)
            _fill(im, x0, 12, x1, 15, as_mid)
            for hx in range(x0 + 1, x1 - 1, 4):
                _set(im, hx, 12, rc("yellow", 4))
                _set(im, hx + 1, 12, as_dk)
            _fill(im, x0, 14, x1, 15, as_dk)
            _fill(im, x0, 15, x1, 16, as_out)
    return tiles


def _build_meiji_brick_port_walls() -> dict[str, Image.Image]:
    """Meiji-era Akarenga red-brick port warehouse wall with stone quoins, iron tie-stars & asphalt dock base."""
    tiles = make_wall_set("brick", "stone", texture="brick", plinth_ramp="asphalt")
    st_lo, st_mid, st_hi = rc("stone", 2), rc("stone", 4), rc("stone", 6)
    as_out, as_lo, as_mid = rc("asphalt", 0), rc("asphalt", 2), rc("asphalt", 4)

    for k in ("l", "gf_l"):
        im = tiles[k]
        ymax = 11 if k.startswith("gf_") else 15
        for qy in (2, 6, 10):
            if qy + 2 <= ymax:
                _fill(im, 1, qy, 4, qy + 2, st_mid)
                _set(im, 1, qy, st_hi)
    for k in ("r", "gf_r"):
        im = tiles[k]
        ymax = 11 if k.startswith("gf_") else 15
        for qy in (2, 6, 10):
            if qy + 2 <= ymax:
                _fill(im, 12, qy, 15, qy + 2, st_mid)
                _set(im, 14, qy + 1, st_lo)

    # Cast-iron seismic tie-rod star anchor on mB
    _fill(tiles["mB"], 7, 6, 10, 9, as_out)
    _set(tiles["mB"], 8, 7, rc("steel", 5))

    for k in ("gf_l", "gf_m", "gf_r"):
        im = tiles[k]
        x0 = 1 if k == "gf_l" else 0
        x1 = 15 if k == "gf_r" else 16
        _fill(im, x0, 11, x1, 12, st_hi)
        _fill(im, x0, 12, x1, 15, as_mid)
        for sx in range(x0 + 3, x1, 6):
            _fill(im, sx, 12, sx + 1, 15, as_lo)
        _fill(im, x0, 15, x1, 16, as_out)
    return tiles


def _make_hf_win_clerestory_2x1(lit: bool = False) -> Image.Image:
    """32x16 wide multi-pane steel-mullioned clerestory factory window (daylight or warm night-shift)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    as_out, as_mid = rc("asphalt", 0), rc("asphalt", 3)
    st_lo, st_mid, st_hi = rc("steel", 2), rc("steel", 4), rc("steel", 6)
    if lit:
        g_dk, g_mid, g_hi = rc("orange", 2), rc("orange", 4), rc("yellow", 5)
    else:
        g_dk, g_mid, g_hi = rc("glass", 1), rc("glass", 3), rc("glass", 6)

    # Heavy rolled-steel clerestory frame (x=1..31, y=3..13)
    _fill(im, 1, 3, 31, 13, as_out)
    _fill(im, 1, 3, 31, 4, st_hi)
    _fill(im, 2, 4, 30, 11, g_mid)
    _fill(im, 2, 4, 30, 5, g_dk)

    # 6 industrial transom panes separated by dark iron muntins + horizontal transom bar
    for mx in (7, 12, 16, 20, 25):
        _fill(im, mx, 4, mx + 1, 11, st_lo if mx != 16 else as_out)
    _fill(im, 15, 4, 17, 11, st_mid)
    _fill(im, 2, 7, 30, 8, as_out)

    # Specular glints across panes
    for px in (4, 9, 18, 22, 27):
        _set(im, px, 9, g_hi)
        _set(im, px + 1, 6, g_hi)

    # Weathered steel drip sill
    _fill(im, 1, 11, 31, 12, st_hi)
    _fill(im, 1, 12, 31, 13, as_mid)
    return im


def _make_hf_win_brick_arch_1x1() -> Image.Image:
    """16x16 Meiji red-brick port warehouse arched iron-mullion window with stone keystone."""
    im = make_window_overlay("asphalt", "glass", style="arched", sill_ramp="stone", lit=False)
    # Stone keystone at crown + red-brick arch shoulder accents + wrought-iron grille bars
    _fill(im, 7, 1, 9, 3, rc("stone", 6))
    _set(im, 3, 3, rc("brick", 4))
    _set(im, 12, 3, rc("brick", 3))
    _fill(im, 4, 7, 12, 8, rc("asphalt", 1))
    return im


def _make_hf_door_shutter_2x2() -> Image.Image:
    """32x32 wide heavy corrugated steel roll-up port warehouse shutter with safety bollard jambs."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    as_out, as_dk, as_mid = rc("asphalt", 0), rc("asphalt", 1), rc("asphalt", 3)
    st_lo, st_mid, st_hi = rc("steel", 2), rc("steel", 4), rc("steel", 6)
    tl_lo, tl_mid = rc("tile", 2), rc("tile", 4)
    yl_hi = rc("yellow", 4)

    # Projecting corrugated shutter drum hood across top (y=0..6)
    _fill(im, 1, 0, 31, 6, as_out)
    _fill(im, 2, 1, 30, 3, st_hi)
    _fill(im, 2, 3, 30, 5, tl_mid)
    _fill(im, 1, 5, 31, 6, as_dk)

    # Steel portal jambs (x=1..4, x=28..31, y=6..31) with lower yellow/asphalt hazard bollards
    _fill(im, 1, 6, 31, 32, as_out)
    _fill(im, 2, 6, 4, 30, st_mid)
    _fill(im, 28, 6, 30, 30, st_lo)
    for by in range(21, 30):
        col = yl_hi if (by % 2 == 0) else as_dk
        _fill(im, 2, by, 4, by + 1, col)
        _fill(im, 28, by, 30, by + 1, col)

    # Corrugated slate-steel rolling shutter curtain (x=4..28, y=6..30)
    for y in range(6, 29):
        if y % 3 == 0:
            col = st_lo
        elif y % 3 == 1:
            col = st_hi if y < 18 else st_mid
        else:
            col = tl_mid if y in (11, 14) else st_mid
        _fill(im, 4, y, 28, y + 1, col)

    # Center pull-latch handle + heavy rubber bottom weather-seal & concrete apron
    _fill(im, 13, 25, 19, 27, as_out)
    _fill(im, 14, 25, 18, 26, yl_hi)
    _fill(im, 4, 29, 28, 30, tl_lo)
    _fill(im, 1, 30, 31, 31, as_mid)
    _fill(im, 1, 31, 31, 32, as_out)
    return im


def _make_hf_door_shutter_2x1() -> Image.Image:
    """32x16 compact 1-row wide corrugated steel port warehouse roll-up shutter."""
    im = make_door_overlay("asphalt", "steel", width_tiles=2, height_tiles=1, style="shutter", canopy_ramp="tile")
    # Add safety chevron bollards on lower jambs & yellow latch bar
    for y in (10, 12):
        _set(im, 3, y, rc("yellow", 4))
        _set(im, 28, y, rc("yellow", 4))
    _fill(im, 14, 11, 18, 13, rc("asphalt", 0))
    _fill(im, 15, 11, 17, 12, rc("yellow", 4))
    return im


def _make_hf_door_dock_2x2() -> Image.Image:
    """32x32 open port warehouse loading-dock freight bay with raised shutter & stacked cargo crates."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    as_out, as_dk, as_lo, as_mid = rc("asphalt", 0), rc("asphalt", 1), rc("asphalt", 2), rc("asphalt", 4)
    st_lo, st_mid, st_hi = rc("steel", 2), rc("steel", 4), rc("steel", 6)
    cd_lo, cd_mid, cd_hi = rc("cedar", 2), rc("cedar", 4), rc("cedar", 5)
    yl_mid, yl_hi = rc("yellow", 3), rc("yellow", 4)

    # Heavy steel lintel & hood (y=0..5)
    _fill(im, 1, 0, 31, 5, as_out)
    _fill(im, 2, 1, 30, 3, rc("tile", 4))
    _fill(im, 2, 3, 30, 4, st_hi)

    # Outer frame & yellow/black dock guide jambs (y=5..28)
    _fill(im, 1, 5, 31, 32, as_out)
    for y in range(5, 28):
        c_jamb = yl_hi if (y // 2) % 2 == 0 else as_dk
        _fill(im, 2, y, 4, y + 1, st_mid if y < 17 else c_jamb)
        _fill(im, 28, y, 30, y + 1, st_lo if y < 17 else c_jamb)

    # Partially raised corrugated steel shutter in upper bay (x=4..28, y=5..13)
    for y in range(5, 13):
        _fill(im, 4, y, 28, y + 1, st_hi if y % 2 == 0 else st_mid)
    _fill(im, 4, 12, 28, 13, yl_mid)

    # Deep shadowed warehouse bay interior (x=4..28, y=13..27) with wooden shipping crates & blue drum
    _fill(im, 4, 13, 28, 27, as_dk)
    _fill(im, 5, 15, 27, 26, as_lo)
    # Left stacked wooden cargo crates
    _fill(im, 6, 19, 14, 26, rc("darkwood", 0))
    _fill(im, 7, 20, 13, 25, cd_mid)
    _fill(im, 7, 20, 13, 21, cd_hi)
    _fill(im, 8, 15, 13, 19, cd_lo)
    _fill(im, 8, 15, 13, 16, cd_hi)
    # Right blue steel cargo drum / pallet
    _fill(im, 19, 20, 25, 26, rc("tile", 1))
    _fill(im, 20, 21, 24, 25, rc("blue", 3))
    _fill(im, 20, 22, 24, 23, st_hi)

    # Raised concrete loading-dock platform lip & rubber truck bumpers flush at y=27..31
    _fill(im, 1, 27, 31, 29, rc("concrete", 5))
    _fill(im, 1, 29, 31, 31, as_mid)
    for bx in (4, 14, 24):
        _fill(im, bx, 28, bx + 4, 31, as_out)
    _fill(im, 1, 31, 31, 32, as_out)
    return im


def _make_hf_door_bulkhead_1x2() -> Image.Image:
    """16x32 heavy riveted steel harbor bulkhead / factory personnel door with round porthole window."""
    im = Image.new("RGBA", (16, 32), TRANSPARENT)
    as_out, as_dk, as_mid = rc("asphalt", 0), rc("asphalt", 1), rc("asphalt", 3)
    st_lo, st_mid, st_hi = rc("steel", 2), rc("steel", 4), rc("steel", 6)
    tl_mid, tl_hi = rc("tile", 3), rc("tile", 5)

    # Steel hood & bulkhead frame
    _fill(im, 1, 0, 15, 4, as_out)
    _fill(im, 2, 1, 14, 3, st_hi)
    _fill(im, 2, 4, 14, 31, as_out)
    _fill(im, 3, 4, 13, 30, st_lo)

    # Slate-blue steel door leaf (x=4..12, y=6..29)
    _fill(im, 4, 6, 12, 29, tl_mid)
    _fill(im, 4, 6, 12, 7, tl_hi)
    # Round marine porthole window in upper leaf (y=9..15)
    _fill(im, 6, 9, 10, 15, as_out)
    _fill(im, 5, 10, 11, 14, st_hi)
    _fill(im, 6, 10, 10, 14, rc("glass", 3))
    _set(im, 7, 11, rc("glass", 6))
    # Wheel dog-latch handle + lower yellow/dark hazard kickplate
    _fill(im, 9, 18, 11, 20, st_hi)
    for hx in range(4, 12):
        _fill(im, hx, 26, hx + 1, 28, rc("yellow", 4) if hx % 2 == 0 else as_dk)

    # Threshold step
    _fill(im, 1, 30, 15, 31, as_mid)
    _fill(im, 1, 31, 15, 32, as_out)
    return im


def _make_hf_awning_dock(width_tiles: int) -> Image.Image:
    """Flat industrial asphalt & corrugated steel cantilevered loading-dock canopy (2x1 or 3x1)."""
    w = width_tiles * 16
    im = Image.new("RGBA", (w, 16), TRANSPARENT)
    as_out, as_dk, as_mid, as_hi = rc("asphalt", 0), rc("asphalt", 1), rc("asphalt", 3), rc("asphalt", 5)
    st_lo, st_mid, st_hi = rc("steel", 2), rc("steel", 4), rc("steel", 6)
    tl_mid = rc("tile", 3)
    yl_hi = rc("yellow", 4)

    # Wall ledger angle & diagonal steel tie-chains anchored above canopy (y=0..4)
    _fill(im, 1, 2, w - 1, 4, as_out)
    _fill(im, 2, 2, w - 2, 3, st_mid)
    chain_xs = (5, w - 6) if width_tiles == 2 else (5, w // 2, w - 6)
    for cx in chain_xs:
        _fill(im, cx - 1, 0, cx + 2, 2, as_out)
        _set(im, cx, 0, st_hi)
        _set(im, cx, 1, st_lo)

    # Flat tar/asphalt & corrugated steel industrial deck top (y=4..11)
    _fill(im, 0, 4, w, 12, as_out)
    _fill(im, 1, 4, w - 1, 5, st_hi)
    for y in range(5, 10):
        for x in range(1, w - 1):
            if x % 4 == 0:
                col = as_dk
            elif (x + y) % 9 == 0:
                col = as_hi
            else:
                col = as_mid if y < 9 else tl_mid
            _set(im, x, y, col)

    # Steel C-channel front fascia with safety clearance ticks & caged work lights
    _fill(im, 1, 10, w - 1, 11, st_mid)
    for x in range(2, w - 2, 4):
        _fill(im, x, 11, min(x + 2, w - 2), 12, yl_hi)
        _fill(im, min(x + 2, w - 2), 11, min(x + 4, w - 2), 12, as_dk)
    _fill(im, 2, 12, w - 2, 13, as_dk)
    for lx in (8, w - 10):
        _fill(im, lx, 12, lx + 2, 14, rc("yellow", 5))
    return im


def _make_hf_sign_port_2x1() -> Image.Image:
    """32x16 port warehouse wharf bay numeral & wave/anchor geometric fascia sign (zero brand logos)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    as_out = rc("asphalt", 0)
    st_mid, st_hi = rc("steel", 4), rc("steel", 6)
    tl_dk, tl_mid = rc("tile", 1), rc("tile", 3)
    wh_hi = rc("white", 6)
    yl_hi = rc("yellow", 5)

    _fill(im, 1, 2, 31, 14, as_out)
    _fill(im, 2, 3, 30, 13, st_mid)
    _fill(im, 2, 3, 30, 4, st_hi)
    _fill(im, 3, 4, 29, 12, tl_dk)
    _fill(im, 3, 4, 11, 12, tl_mid)

    # Stenciled yellow bay number '03'-like block bars on left (abstract industrial bay index)
    _fill(im, 4, 5, 7, 11, yl_hi)
    _fill(im, 5, 6, 6, 10, tl_mid)
    _fill(im, 8, 5, 10, 11, yl_hi)
    _set(im, 8, 7, tl_mid)
    _set(im, 8, 9, tl_mid)

    # Stenciled white port warehouse glyph blocks + blue/white wave stripe on right
    for gx in (13, 17, 21, 25):
        _fill(im, gx, 5, gx + 3, 8, wh_hi)
        _set(im, gx + 1, 6, tl_dk)
    for wx in range(13, 28, 3):
        _set(im, wx, 10, rc("glass", 6))
        _set(im, wx + 1, 9, wh_hi)
    return im


def _make_hf_sign_safety_2x1() -> Image.Image:
    """32x16 classic Japanese factory safety-cross signboard (green cross + crisp white board, zero text)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    as_out = rc("asphalt", 0)
    st_mid, st_hi = rc("steel", 3), rc("steel", 5)
    wh_mid, wh_hi = rc("coolwhite", 4), rc("white", 6)
    gr_dk, gr_mid, gr_hi = rc("green", 2), rc("green", 3), rc("green", 4)

    _fill(im, 1, 3, 31, 13, as_out)
    _fill(im, 2, 4, 30, 12, wh_hi)
    _fill(im, 2, 4, 30, 5, st_hi)
    _fill(im, 2, 11, 30, 12, wh_mid)

    # Geometric green industrial safety cross emblem in center (x=13..19, y=5..11)
    _fill(im, 15, 5, 17, 11, gr_mid)
    _fill(im, 13, 7, 19, 9, gr_mid)
    _set(im, 15, 5, gr_hi)
    _set(im, 13, 7, gr_hi)

    # Crisp green pixel stroke blocks flanking the cross
    for gx in (4, 8, 21, 25):
        _fill(im, gx, 6, gx + 3, 10, gr_dk)
        _set(im, gx + 1, 7, wh_hi)
    _fill(im, 3, 13, 29, 14, st_mid)
    return im


def _make_hf_sign_soko_1x2() -> Image.Image:
    """16x32 vertical Meiji brick-warehouse painted steel/timber hanging signboard."""
    im = Image.new("RGBA", (16, 32), TRANSPARENT)
    as_out, as_dk, as_mid = rc("asphalt", 0), rc("asphalt", 1), rc("asphalt", 3)
    st_hi = rc("steel", 5)
    wh_hi = rc("cream", 6)
    br_hi = rc("brick", 5)

    # Iron wall-anchor brackets on left (x=0..4)
    for by in (5, 24):
        _fill(im, 0, by, 4, by + 3, as_out)
        _fill(im, 1, by + 1, 3, by + 2, st_hi)

    # Dark iron-framed vertical warehouse sign plaque (x=3..14, y=1..31)
    _fill(im, 3, 1, 14, 31, as_out)
    _fill(im, 4, 2, 13, 30, as_mid)
    _fill(im, 5, 3, 12, 29, as_dk)

    # Top brick-red lozenge harbor crest + bold cream vertical glyph blocks
    _fill(im, 6, 4, 11, 9, br_hi)
    _fill(im, 7, 5, 10, 8, wh_hi)
    _set(im, 8, 6, br_hi)
    for gy in (11, 16, 21, 25):
        _fill(im, 6, gy, 11, gy + 3, wh_hi)
        _set(im, 8, gy + 1, as_dk)
    return im


def _make_hf_prop_exhaust_2x1() -> Image.Image:
    """32x16 twin rooftop rotary turbine & cowl exhaust fans grounded on a flat asphalt/steel curb."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    as_out, as_dk, as_mid = rc("asphalt", 0), rc("asphalt", 1), rc("asphalt", 3)
    st_lo, st_mid, st_hi = rc("steel", 2), rc("steel", 4), rc("steel", 6)
    tl_mid = rc("tile", 3)

    # Shared flat asphalt/steel mounting curb across bottom (x=2..30, y=10..15)
    _fill(im, 2, 10, 30, 15, as_out)
    _fill(im, 3, 10, 29, 12, st_mid)
    _fill(im, 3, 12, 29, 14, as_mid)

    # Two bulbous corrugated rotary turbine ventilators (centers x=9 and x=23)
    for cx in (9, 23):
        # Neck duct
        _fill(im, cx - 3, 8, cx + 3, 11, as_out)
        _fill(im, cx - 2, 8, cx + 2, 10, tl_mid)
        # Ribbed spherical turbine head (y=2..8)
        _fill(im, cx - 4, 3, cx + 4, 8, as_out)
        _fill(im, cx - 3, 2, cx + 3, 9, as_out)
        for vx in range(cx - 3, cx + 3):
            col = st_hi if (vx - cx) in (-2, 0) else (st_lo if vx >= cx + 1 else st_mid)
            _fill(im, vx, 3, vx + 1, 8, col)
        _fill(im, cx - 2, 2, cx + 2, 3, st_hi)
        _set(im, cx - 1, 1, as_dk)
    return im


def _make_hf_prop_tank_1x2() -> Image.Image:
    """16x32 tall grounded galvanized steel & slate-blue rooftop water tank on cross-braced trestle."""
    im = Image.new("RGBA", (16, 32), TRANSPARENT)
    as_out, as_mid = rc("asphalt", 0), rc("asphalt", 3)
    st_lo, st_mid, st_hi = rc("steel", 2), rc("steel", 4), rc("steel", 6)
    tl_lo, tl_mid, tl_hi = rc("tile", 2), rc("tile", 4), rc("tile", 6)

    # Conical top cap + cylindrical riveted steel water tank (x=2..14, y=2..19)
    _fill(im, 6, 1, 10, 3, as_out)
    _set(im, 7, 1, st_hi)
    _fill(im, 3, 2, 13, 4, as_out)
    _fill(im, 2, 4, 14, 19, as_out)
    # 3/4 elliptical tank top lid
    _fill(im, 3, 3, 13, 7, st_hi)
    _fill(im, 4, 4, 12, 6, tl_hi)
    # Cylindrical tank barrel with horizontal slate-blue hoop bands & left side ladder
    for y in range(7, 18):
        for x in range(3, 13):
            if y in (10, 14):
                col = tl_mid if x < 9 else tl_lo
            elif x in (3, 4):
                col = st_hi
            elif x in (5, 6, 7, 8):
                col = st_mid
            else:
                col = st_lo
            _set(im, x, y, col)

    # Grounded steel trestle legs + X cross-bracing + flat asphalt base pad (y=19..31)
    _fill(im, 3, 19, 6, 29, as_out)
    _fill(im, 4, 19, 5, 29, st_mid)
    _fill(im, 10, 19, 13, 29, as_out)
    _fill(im, 11, 19, 12, 29, st_lo)
    # Center riser pipe & cross-brace bars (all 8-connected!)
    _fill(im, 7, 19, 9, 29, as_out)
    _fill(im, 7, 19, 8, 29, tl_mid)
    _fill(im, 5, 22, 11, 23, st_lo)
    _fill(im, 5, 26, 11, 27, st_lo)

    # Grounded concrete/asphalt base slab flush at y=29..31
    _fill(im, 1, 28, 15, 32, as_out)
    _fill(im, 2, 29, 14, 30, st_hi)
    _fill(im, 2, 30, 14, 31, as_mid)
    return im


def _make_hf_prop_flue_1x2() -> Image.Image:
    """16x32 grounded industrial factory exhaust stack & cyclone collector unit."""
    im = Image.new("RGBA", (16, 32), TRANSPARENT)
    as_out, as_dk, as_mid = rc("asphalt", 0), rc("asphalt", 1), rc("asphalt", 3)
    st_lo, st_mid, st_hi = rc("steel", 2), rc("steel", 4), rc("steel", 6)
    br_lo, br_mid, br_hi = rc("brick", 2), rc("brick", 4), rc("brick", 5)

    # Rain-cap spark arrestor hood connected cleanly by side struts (y=1..6)
    _fill(im, 5, 1, 11, 3, as_out)
    _fill(im, 6, 1, 10, 2, st_hi)
    _fill(im, 6, 3, 10, 6, as_out)
    _set(im, 7, 4, as_dk)
    _set(im, 8, 4, st_mid)

    # Cylindrical steel flue stack (x=5..11, y=5..21) with brick/iron collar bands
    _fill(im, 5, 5, 11, 22, as_out)
    for y in range(6, 21):
        if y in (9, 15):
            _fill(im, 5, y, 11, y + 1, as_out)
            _fill(im, 6, y, 9, y + 1, br_hi)
            _set(im, 9, y, br_lo)
        else:
            _set(im, 6, y, st_hi)
            _fill(im, 7, y, 9, y + 1, st_mid)
            _set(im, 9, y, st_lo)

    # Lower brick & steel blower housing grounded on roof curb (x=2..14, y=21..31)
    _fill(im, 2, 21, 14, 32, as_out)
    _fill(im, 3, 22, 13, 25, st_hi)
    _fill(im, 3, 25, 13, 30, br_mid)
    _fill(im, 3, 25, 6, 30, br_hi)
    _fill(im, 10, 25, 13, 30, br_lo)
    _fill(im, 6, 26, 10, 29, as_dk)  # inspection hatch
    _fill(im, 2, 30, 14, 31, as_mid)
    return im


def _make_hf_prop_flat_monitor_2x2() -> Image.Image:
    """32x32 grounded flat-roofed asphalt/steel industrial rooftop monitor penthouse with fan & clerestory."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    as_out, as_dk, as_mid, as_hi = rc("asphalt", 0), rc("asphalt", 1), rc("asphalt", 3), rc("asphalt", 5)
    st_lo, st_mid, st_hi = rc("steel", 2), rc("steel", 4), rc("steel", 6)
    tl_mid, tl_hi = rc("tile", 3), rc("tile", 5)

    # Outer grounded industrial monitor shell (x=2..30, y=3..31)
    _fill(im, 2, 3, 30, 31, as_out)

    # Flat industrial tar-and-gravel 3/4 roof deck with steel parapet rim (y=4..16)
    _fill(im, 3, 4, 29, 16, st_hi)
    _fill(im, 4, 5, 28, 15, as_mid)
    for y in range(5, 15):
        for x in range(4, 28):
            if (x * 7 + y * 13) % 11 == 0:
                _set(im, x, y, as_hi)
            elif (x * 5 + y * 3) % 13 == 0:
                _set(im, x, y, as_dk)
    # Embedded rooftop exhaust fan cowl on top deck (x=19..26, y=6..13)
    _fill(im, 19, 6, 26, 13, as_out)
    _fill(im, 20, 7, 25, 12, as_dk)
    _set(im, 22, 9, st_hi)
    _set(im, 23, 10, st_mid)

    # Corrugated slate-blue front wall with glowing clerestory strip & service hatch (y=16..29)
    _fill(im, 3, 16, 29, 17, st_lo)
    for x in range(3, 29):
        col = tl_hi if x % 3 == 1 else (st_lo if x % 3 == 0 else tl_mid)
        _fill(im, x, 17, x + 1, 29, col)
    # Clerestory wire-glass strip (x=5..18, y=19..24)
    _fill(im, 5, 19, 18, 24, as_out)
    _fill(im, 6, 20, 17, 23, rc("glass", 4))
    _set(im, 8, 21, rc("glass", 6))
    _set(im, 13, 21, rc("glass", 6))
    _fill(im, 11, 20, 12, 23, as_out)
    # Steel access door on right (x=20..26, y=20..29)
    _fill(im, 20, 20, 26, 29, as_out)
    _fill(im, 21, 21, 25, 28, st_mid)

    # Grounded asphalt curb base flush at y=29..30
    _fill(im, 2, 29, 30, 30, as_hi)
    _fill(im, 2, 30, 30, 31, as_out)
    return im


def build_harbor_factory() -> list[tuple[str, str, Image.Image, str]]:
    """Build 42 verified parts for `harbor_factory` (`jpc_hf_*`)."""
    parts: list[tuple[str, str, Image.Image, str]] = []

    # 1. Corrugated Slate-Blue Pitched Warehouse Roof Set (10 parts)
    corr_roof = make_sloped_roof_set("tile", "steel", pattern="corrugated")
    _polish_corrugated_port_roof(corr_roof)
    for k, im in corr_roof.items():
        parts.append((
            f"jpc_hf_roof_corrugated_{k}",
            "roof",
            im,
            f"Corrugated slate-blue steel pitched port warehouse roof ({k})",
        ))

    # 2. Wall Sets x 2 (14 parts)
    for k, im in _build_corrugated_port_walls().items():
        parts.append((
            f"jpc_hf_wall_corrugated_{k}",
            "wall",
            im,
            f"Corrugated slate-blue steel port warehouse wall with asphalt crash plinth ({k})",
        ))
    for k, im in _build_meiji_brick_port_walls().items():
        parts.append((
            f"jpc_hf_wall_brick_{k}",
            "wall",
            im,
            f"Meiji red-brick (akarenga) port warehouse wall with stone quoins ({k})",
        ))

    # 3. Windows (5 parts)
    parts.append((
        "jpc_hf_win_clerestory_2x1",
        "window",
        _make_hf_win_clerestory_2x1(lit=False),
        "Steel-mullioned multi-pane clerestory factory window 2x1",
    ))
    parts.append((
        "jpc_hf_win_clerestory_lit_2x1",
        "window",
        _make_hf_win_clerestory_2x1(lit=True),
        "Warm night-shift illuminated clerestory factory window 2x1",
    ))
    win_st = make_window_overlay("asphalt", "glass", style="casement", sill_ramp="steel", lit=False)
    parts.append(("jpc_hf_win_steel_1x1", "window", win_st, "Industrial steel casement factory window 1x1"))
    parts.append(("jpc_hf_win_brick_arch_1x1", "window", _make_hf_win_brick_arch_1x1(), "Meiji brick warehouse arched iron-grille window 1x1"))
    win_lv = make_window_overlay("asphalt", "glass", style="louver", sill_ramp="steel", lit=False)
    parts.append(("jpc_hf_win_louver_1x1", "window", win_lv, "Galvanized steel industrial ventilation louver bay 1x1"))

    # 4. Doors (4 parts)
    parts.append(("jpc_hf_door_shutter_2x2", "door", _make_hf_door_shutter_2x2(), "Wide corrugated steel roll-up port warehouse shutter 2x2"))
    parts.append(("jpc_hf_door_shutter_2x1", "door", _make_hf_door_shutter_2x1(), "Compact wide corrugated steel warehouse shutter 2x1"))
    parts.append(("jpc_hf_door_dock_2x2", "door", _make_hf_door_dock_2x2(), "Open warehouse loading-dock freight bay with cargo crates 2x2"))
    parts.append(("jpc_hf_door_bulkhead_1x2", "door", _make_hf_door_bulkhead_1x2(), "Riveted steel harbor bulkhead personnel door with porthole 1x2"))

    # 5. Awnings / Flat Industrial Loading-Dock Canopies (2 parts)
    parts.append(("jpc_hf_awning_dock_2x1", "awning", _make_hf_awning_dock(2), "Flat asphalt/steel cantilevered loading-dock canopy 2x1"))
    parts.append(("jpc_hf_awning_dock_3x1", "awning", _make_hf_awning_dock(3), "Wide flat asphalt/steel freight bay dock canopy 3x1"))

    # 6. Port & Factory Signs (3 parts)
    parts.append(("jpc_hf_sign_port_2x1", "sign", _make_hf_sign_port_2x1(), "Port warehouse wharf bay numeral & wave fascia sign 2x1"))
    parts.append(("jpc_hf_sign_safety_2x1", "sign", _make_hf_sign_safety_2x1(), "Factory green safety-cross signboard 2x1"))
    parts.append(("jpc_hf_sign_soko_1x2", "sign", _make_hf_sign_soko_1x2(), "Vertical Meiji port warehouse hanging iron-framed plaque 1x2"))

    # 7. Grounded Rooftop Props (4 parts)
    parts.append(("jpc_hf_prop_exhaust_2x1", "prop", _make_hf_prop_exhaust_2x1(), "Grounded twin rooftop rotary turbine exhaust fans 2x1"))
    parts.append(("jpc_hf_prop_tank_1x2", "prop", _make_hf_prop_tank_1x2(), "Grounded galvanized steel rooftop water tank on trestle 1x2"))
    parts.append(("jpc_hf_prop_flue_1x2", "prop", _make_hf_prop_flue_1x2(), "Grounded industrial steel/brick exhaust stack & blower 1x2"))
    parts.append(("jpc_hf_prop_flat_monitor_2x2", "prop", _make_hf_prop_flat_monitor_2x2(), "Grounded flat-roofed asphalt/steel rooftop monitor penthouse 2x2"))

    return parts


# ===========================================================================
# 2-Layer `LayeredTileAtlas` Smoke Assembly Verification (2 Buildings / District)
# ===========================================================================

def _deck_macro(prefix: str, x: int, y: int, w: int, h: int) -> dict[str, Any]:
    return {
        "macro": "deck_9slice",
        "x": x, "y": y, "w": w, "h": h,
        "nw": f"{prefix}_nw", "n": f"{prefix}_n", "ne": f"{prefix}_ne",
        "w_edge": f"{prefix}_w", "center": [f"{prefix}_cA", f"{prefix}_cB"], "e_edge": f"{prefix}_e",
        "sw": f"{prefix}_sw", "s": f"{prefix}_s", "se": f"{prefix}_se",
    }


def _roof_macros(prefix: str, x: int, y: int, w: int, h: int) -> list[dict[str, Any]]:
    rows = [{
        "macro": "wall_span", "x": x, "y": y, "w": w,
        "left": f"{prefix}_ridge_l", "mids": [f"{prefix}_ridge_m"], "right": f"{prefix}_ridge_r",
    }]
    for ry in range(y + 1, y + h - 1):
        rows.append({
            "macro": "wall_span", "x": x, "y": ry, "w": w,
            "left": f"{prefix}_slope_l", "mids": [f"{prefix}_slope_mA", f"{prefix}_slope_mB"], "right": f"{prefix}_slope_r",
        })
    rows.append({
        "macro": "wall_span", "x": x, "y": y + h - 1, "w": w,
        "left": f"{prefix}_eave_l", "mids": [f"{prefix}_eave_m"], "right": f"{prefix}_eave_r",
    })
    return rows


def _wall_macros(prefix: str, x: int, y: int, w: int, h: int) -> list[dict[str, Any]]:
    rows = []
    for i in range(h):
        ry = y + i
        if i == h - 1:
            rows.append({
                "macro": "wall_span", "x": x, "y": ry, "w": w,
                "left": f"{prefix}_gf_l", "mids": [f"{prefix}_gf_m"], "right": f"{prefix}_gf_r",
            })
        else:
            rows.append({
                "macro": "wall_span", "x": x, "y": ry, "w": w,
                "left": f"{prefix}_l", "mids": [f"{prefix}_mA", f"{prefix}_mB"], "right": f"{prefix}_r",
            })
    return rows


def run_2layer_smoke_tests() -> list[tuple[str, Image.Image, int]]:
    """Compile 2 multi-story 2-layer buildings per district using ONLY that district's shared parts."""
    samples: list[tuple[str, str, dict[str, Any]]] = [
        (
            "station_commercial",
            "sc_terminal_tower",
            {
                "id": "smoke_sc_terminal",
                "width": 8,
                "height": 8,
                "doorEvents": [{"x": 3, "y": 6, "w": 2, "h": 2}],
                "stamps": [
                    _deck_macro("jpc_sc_deck_parapet", 0, 0, 8, 3),
                    *_wall_macros("jpc_sc_wall_glass", 0, 3, 8, 5),
                    {"part": "jpc_sc_prop_cooling_2x1", "x": 1, "y": 1},
                    {"part": "jpc_sc_prop_billboard_2x1", "x": 5, "y": 0},
                    {"part": "jpc_sc_win_concourse_2x1", "x": 1, "y": 3},
                    {"part": "jpc_sc_win_concourse_2x1", "x": 5, "y": 3},
                    {"part": "jpc_sc_sign_station_2x1", "x": 3, "y": 4},
                    {"part": "jpc_sc_sign_blade_1x2", "x": 7, "y": 4},
                    {"part": "jpc_sc_awning_canopy_2x1", "x": 3, "y": 5},
                    {"part": "jpc_sc_win_showcase_2x1", "x": 1, "y": 6},
                    {"part": "jpc_sc_door_concourse_2x2", "x": 3, "y": 6},
                    {"part": "jpc_sc_win_showcase_2x1", "x": 5, "y": 6},
                ],
            },
        ),
        (
            "station_commercial",
            "sc_hyakkaten_dept",
            {
                "id": "smoke_sc_dept",
                "width": 8,
                "height": 8,
                "doorEvents": [{"x": 3, "y": 6, "w": 2, "h": 2}],
                "stamps": [
                    _deck_macro("jpc_sc_deck_parapet", 0, 0, 8, 3),
                    *_wall_macros("jpc_sc_wall_ceramic", 0, 3, 8, 5),
                    {"part": "jpc_sc_prop_helipad_3x3", "x": 1, "y": 0},
                    {"part": "jpc_sc_prop_penthouse_2x2", "x": 5, "y": 0},
                    {"part": "jpc_sc_win_curtain", "x": 1, "y": 3},
                    {"part": "jpc_sc_win_curtain_lit", "x": 2, "y": 3},
                    {"part": "jpc_sc_win_curtain", "x": 5, "y": 3},
                    {"part": "jpc_sc_win_curtain_lit", "x": 6, "y": 3},
                    {"part": "jpc_sc_sign_led_2x1", "x": 3, "y": 3},
                    {"part": "jpc_sc_awning_canopy_3x1", "x": 2, "y": 5},
                    {"part": "jpc_sc_door_dept_2x2", "x": 3, "y": 6},
                    {"part": "jpc_sc_door_office_1x2", "x": 6, "y": 6},
                ],
            },
        ),
        (
            "shrine_temple",
            "st_haiden_shrine",
            {
                "id": "smoke_st_shrine",
                "width": 8,
                "height": 7,
                "doorEvents": [{"x": 3, "y": 5, "w": 2, "h": 2}],
                "stamps": [
                    *_roof_macros("jpc_st_roof_kawara", 0, 0, 8, 3),
                    *_wall_macros("jpc_st_wall_shikkui", 0, 3, 8, 4),
                    {"part": "jpc_st_prop_chigi_2x1", "x": 1, "y": 0},
                    {"part": "jpc_st_prop_copper_gable_2x1", "x": 3, "y": 1},
                    {"part": "jpc_st_prop_shachihoko_2x1", "x": 5, "y": 0},
                    {"part": "jpc_st_sign_chochin_2x1", "x": 3, "y": 3},
                    {"part": "jpc_st_awning_karahafu_2x1", "x": 3, "y": 4},
                    {"part": "jpc_st_win_renji", "x": 1, "y": 5},
                    {"part": "jpc_st_door_haiden_2x2", "x": 3, "y": 5},
                    {"part": "jpc_st_win_renji", "x": 6, "y": 5},
                ],
            },
        ),
        (
            "shrine_temple",
            "st_hondo_temple",
            {
                "id": "smoke_st_temple",
                "width": 8,
                "height": 7,
                "doorEvents": [{"x": 3, "y": 5, "w": 2, "h": 2}],
                "stamps": [
                    *_roof_macros("jpc_st_roof_kawara", 0, 0, 8, 3),
                    *_wall_macros("jpc_st_wall_cedar", 0, 3, 8, 4),
                    {"part": "jpc_st_prop_sorin_1x2", "x": 3, "y": 0},
                    {"part": "jpc_st_sign_plaque_1x1", "x": 4, "y": 3},
                    {"part": "jpc_st_awning_copper_2x1", "x": 3, "y": 4},
                    {"part": "jpc_st_win_katou", "x": 1, "y": 5},
                    {"part": "jpc_st_door_karado_2x2", "x": 3, "y": 5},
                    {"part": "jpc_st_door_kuri_1x2", "x": 6, "y": 5},
                ],
            },
        ),
        (
            "harbor_factory",
            "hf_steel_plant",
            {
                "id": "smoke_hf_factory",
                "width": 8,
                "height": 7,
                "doorEvents": [{"x": 3, "y": 5, "w": 2, "h": 2}],
                "stamps": [
                    *_roof_macros("jpc_hf_roof_corrugated", 0, 0, 8, 3),
                    *_wall_macros("jpc_hf_wall_corrugated", 0, 3, 8, 4),
                    {"part": "jpc_hf_prop_exhaust_2x1", "x": 1, "y": 1},
                    {"part": "jpc_hf_prop_flat_monitor_2x2", "x": 3, "y": 0},
                    {"part": "jpc_hf_prop_tank_1x2", "x": 6, "y": 0},
                    {"part": "jpc_hf_win_clerestory_2x1", "x": 1, "y": 3},
                    {"part": "jpc_hf_sign_safety_2x1", "x": 3, "y": 3},
                    {"part": "jpc_hf_win_clerestory_lit_2x1", "x": 5, "y": 3},
                    {"part": "jpc_hf_awning_dock_2x1", "x": 3, "y": 4},
                    {"part": "jpc_hf_win_louver_1x1", "x": 1, "y": 5},
                    {"part": "jpc_hf_door_shutter_2x2", "x": 3, "y": 5},
                    {"part": "jpc_hf_door_bulkhead_1x2", "x": 6, "y": 5},
                ],
            },
        ),
        (
            "harbor_factory",
            "hf_akarenga_soko",
            {
                "id": "smoke_hf_akarenga",
                "width": 8,
                "height": 7,
                "doorEvents": [{"x": 3, "y": 5, "w": 2, "h": 2}],
                "stamps": [
                    *_roof_macros("jpc_hf_roof_corrugated", 0, 0, 8, 3),
                    *_wall_macros("jpc_hf_wall_brick", 0, 3, 8, 4),
                    {"part": "jpc_hf_prop_flue_1x2", "x": 1, "y": 0},
                    {"part": "jpc_hf_prop_exhaust_2x1", "x": 4, "y": 1},
                    {"part": "jpc_hf_win_brick_arch_1x1", "x": 1, "y": 3},
                    {"part": "jpc_hf_sign_port_2x1", "x": 3, "y": 3},
                    {"part": "jpc_hf_win_brick_arch_1x1", "x": 6, "y": 3},
                    {"part": "jpc_hf_sign_soko_1x2", "x": 7, "y": 4},
                    {"part": "jpc_hf_awning_dock_3x1", "x": 2, "y": 4},
                    {"part": "jpc_hf_win_steel_1x1", "x": 1, "y": 5},
                    {"part": "jpc_hf_door_dock_2x2", "x": 3, "y": 5},
                    {"part": "jpc_hf_win_steel_1x1", "x": 6, "y": 5},
                ],
            },
        ),
    ]

    rendered: list[tuple[str, Image.Image, int]] = []
    for district_id, label, spec in samples:
        ddir = SHARED_OUT_ROOT / district_id
        lib = ModernPartLibrary(regions=[], extra_part_dirs=[ddir])
        atlas = LayeredTileAtlas()
        compiled = lib.compile_building(spec, atlas, render_images=True, check_grounding=True)
        assert compiled["pixelDiff"] == 0, f"{label}: 2-layer pixelDiff={compiled['pixelDiff']} != 0"
        rendered.append((label, compiled["image"], len(atlas.tiles)))
    return rendered


# ===========================================================================
# Optional 2x QA Contact Sheet Renderer (only writes outside tiledata/, e.g. /tmp)
# ===========================================================================

def render_qa_contact_sheet(
    district_batches: list[tuple[str, str, list[tuple[str, str, Image.Image, str]]]],
    smoke_renders: list[tuple[str, Image.Image, int]],
    out_path: Path,
    *,
    scale: int = 2,
) -> Path:
    """Render a 2x visual QA contact sheet of all 3 districts' parts + 6 assembled 2L sample buildings."""
    cols = 11
    cell_w = 120
    cell_h = 118
    header_h = 30
    smoke_h = 340

    total_rows = sum((len(batch) + cols - 1) // cols for _, _, batch in district_batches)
    sheet_w = cols * cell_w + 24
    sheet_h = 20 + len(district_batches) * header_h + total_rows * cell_h + smoke_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), rc("asphalt", 0))
    draw = ImageDraw.Draw(sheet)

    cy = 12
    for district_id, prefix, batch in district_batches:
        draw.rectangle([12, cy, sheet_w - 12, cy + 24], fill=rc("navy", 1))
        draw.text(
            (18, cy + 5),
            f"DISTRICT: {district_id} ({prefix}*) - {len(batch)} verified 16px parts (fable-city.json pv=0, av=0, 1-comp)",
            fill=rc("white", 6),
        )
        cy += header_h
        rows = (len(batch) + cols - 1) // cols
        for idx, (pid, fam, im, _desc) in enumerate(batch):
            r, c = divmod(idx, cols)
            ox = 12 + c * cell_w
            oy = cy + r * cell_h
            # Checkerboard card backdrop so transparent contours stand out cleanly
            card = Image.new("RGBA", (cell_w - 6, cell_h - 22), rc("asphalt", 2))
            cpx = card.load()
            c_a, c_b = rc("pavement", 2), rc("pavement", 3)
            for ty in range(card.height):
                for tx in range(card.width):
                    cpx[tx, ty] = c_a if ((tx // 8) + (ty // 8)) % 2 == 0 else c_b
            scaled = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
            px = (card.width - scaled.width) // 2
            py = (card.height - scaled.height) // 2
            card.alpha_composite(scaled, (max(0, px), max(0, py)))
            sheet.paste(card, (ox + 3, oy + 2))
            short = pid[len(prefix):]
            draw.text((ox + 4, oy + cell_h - 18), short[:18], fill=rc("coolwhite", 5))
        cy += rows * cell_h

    # Bottom section: 6 assembled 2-Layer LayeredTileAtlas smoke-test buildings at 2x scale
    draw.rectangle([12, cy, sheet_w - 12, cy + 24], fill=rc("teal", 1))
    draw.text(
        (18, cy + 5),
        "2-LAYER LAYEREDTILEATLAS SMOKE ASSEMBLIES (pixelDiff=0, grounded 8-conn,district-pure)",
        fill=rc("white", 6),
    )
    cy += 30
    pave = make_pavement_tile()
    b_col_w = (sheet_w - 24) // len(smoke_renders)
    for idx, (label, bim, n_tiles) in enumerate(smoke_renders):
        ox = 12 + idx * b_col_w
        card = Image.new("RGBA", (b_col_w - 8, 280), rc("pavement", 4))
        for ty in range(0, card.height, 16):
            for tx in range(0, card.width, 16):
                card.paste(pave, (tx, ty))
        scaled = bim.resize((bim.width * scale, bim.height * scale), Image.NEAREST)
        px = (card.width - scaled.width) // 2
        py = card.height - scaled.height - 8
        card.alpha_composite(scaled, (max(0, px), max(2, py)))
        sheet.paste(card, (ox + 4, cy))
        draw.text((ox + 6, cy + 284), f"{label} ({n_tiles}t)", fill=rc("yellow", 5))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path)
    return out_path


# ===========================================================================
# Main Entry Point
# ===========================================================================

EXPECTED_ROLES = {
    "deck": "structural",
    "roof": "structural",
    "wall": "structural",
    "window": "window",
    "door": "door_cavity",
    "awning": "prop_addon",
    "sign": "prop_addon",
    "prop": "prop_addon",
}


def build_and_verify_district(
    district_id: str,
    prefix: str,
    title: str,
    parts: list[tuple[str, str, Image.Image, str]],
) -> dict[str, Any]:
    out_dir = SHARED_OUT_ROOT / district_id
    out_dir.mkdir(parents=True, exist_ok=True)

    # Remove stale PNGs if re-running so directory strictly matches parts_index.json
    expected_files = {f"{pid}.png" for pid, _, _, _ in parts}
    for old_png in out_dir.glob("*.png"):
        if old_png.name not in expected_files:
            old_png.unlink()

    assert 35 <= len(parts) <= 42, f"{district_id}: part count {len(parts)} outside 35..42"

    seen: set[str] = set()
    probe_lib = ModernPartLibrary(regions=[])
    index_entries: list[dict[str, Any]] = []
    by_family: dict[str, list[str]] = {}

    for pid, fam, im, desc in parts:
        assert pid.startswith(prefix), f"{district_id}: part '{pid}' must start with '{prefix}'"
        assert pid not in seen, f"{district_id}: duplicate part id '{pid}'"
        seen.add(pid)

        _check_single_component(im, pid)
        info = verify_modern_part(im, pid)
        out_path = out_dir / f"{pid}.png"
        save_modern_part(im, out_path, check_dark0=True)

        inferred_role = probe_lib._infer_role(pid)
        expected_role = EXPECTED_ROLES[fam]
        assert inferred_role == expected_role, (
            f"{pid}: ModernPartLibrary inferred role '{inferred_role}' != expected '{expected_role}'"
        )

        by_family.setdefault(fam, []).append(pid)
        index_entries.append({
            "id": pid,
            "file": f"{pid}.png",
            "family": fam,
            "role": inferred_role,
            "w": info["w"],
            "h": info["h"],
            "pxSize": [im.width, im.height],
            "opaquePx": info["opaquePx"],
            "dark0Ratio": info["dark0Ratio"],
            "description": desc,
        })

    # Verify composable family quotas (Rule 3)
    n_roof_deck = len(by_family.get("deck", [])) + len(by_family.get("roof", []))
    assert n_roof_deck >= 10, f"{district_id}: expected >= 10 roof/deck tiles, got {n_roof_deck}"
    assert len(by_family.get("wall", [])) == 14, f"{district_id}: expected 14 wall tiles (2 sets)"
    assert 4 <= len(by_family.get("window", [])) <= 6, f"{district_id}: windows outside 4..6"
    assert 3 <= len(by_family.get("door", [])) <= 4, f"{district_id}: doors outside 3..4"
    assert 2 <= len(by_family.get("awning", [])) <= 3, f"{district_id}: awnings outside 2..3"
    assert 3 <= len(by_family.get("sign", [])) <= 4, f"{district_id}: signs outside 3..4"
    assert 4 <= len(by_family.get("prop", [])) <= 5, f"{district_id}: props outside 4..5"

    # Reload via ModernPartLibrary to guarantee 100% round-trip discoverability
    loaded_lib = ModernPartLibrary(regions=[], extra_part_dirs=[out_dir])
    missing = [pid for pid in seen if pid not in loaded_lib.part_images]
    assert not missing, f"{district_id}: ModernPartLibrary failed to load {missing}"

    index_doc = {
        "region": "jp",
        "district": district_id,
        "title": title,
        "prefix": prefix,
        "count": len(index_entries),
        "palette": "harness/building-gen/palettes/fable-city.json",
        "familyCounts": {k: len(v) for k, v in by_family.items()},
        "families": {
            "decks": by_family.get("deck", []),
            "roofs": by_family.get("roof", []),
            "walls": by_family.get("wall", []),
            "windows": by_family.get("window", []),
            "doors": by_family.get("door", []),
            "awnings": by_family.get("awning", []),
            "signs": by_family.get("sign", []),
            "props": by_family.get("prop", []),
        },
        "parts": index_entries,
    }
    index_path = out_dir / "parts_index.json"
    index_path.write_text(json.dumps(index_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(
        f"[shared_jp_b:{district_id}] OK: {len(index_entries)} parts ({index_doc['familyCounts']}) "
        f"-> {out_dir.relative_to(REPO)}"
    )
    return index_doc


def main() -> None:
    parser = argparse.ArgumentParser(description="Build JP City Shared Modular Building Parts Set B.")
    parser.add_argument(
        "--qa-sheet",
        type=Path,
        default=None,
        help="Optional output path for a 2x visual QA contact sheet PNG (e.g., /tmp/qa_shared_jp_b.png).",
    )
    args = parser.parse_args()

    districts = [
        (
            "station_commercial",
            "jpc_sc_",
            "JP City Station & Commercial District Shared Modular Parts",
            build_station_commercial(),
        ),
        (
            "shrine_temple",
            "jpc_st_",
            "JP City Shrine & Traditional Temple District Shared Modular Parts",
            build_shrine_temple(),
        ),
        (
            "harbor_factory",
            "jpc_hf_",
            "JP City Harbor & Port Warehouse/Factory District Shared Modular Parts",
            build_harbor_factory(),
        ),
    ]

    total = 0
    for district_id, prefix, title, batch in districts:
        doc = build_and_verify_district(district_id, prefix, title, batch)
        total += doc["count"]

    smoke_renders = run_2layer_smoke_tests()
    print(
        f"[shared_jp_b] ALL OK: {total} verified parts across 3 districts, "
        f"{len(smoke_renders)} 2-layer LayeredTileAtlas smoke buildings compiled (0 errors, pixelDiff=0)."
    )

    if args.qa_sheet is not None:
        out_sheet = render_qa_contact_sheet(
            [(d_id, pref, batch) for d_id, pref, _t, batch in districts],
            smoke_renders,
            args.qa_sheet,
            scale=2,
        )
        print(f"[shared_jp_b] Rendered 2x QA contact sheet -> {out_sheet}")


if __name__ == "__main__":
    main()
