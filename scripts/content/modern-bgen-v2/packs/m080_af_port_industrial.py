"""Pack `m080_af_port_industrial` — 아프리카 항만·공장·교통·물류 20종 (Global Modern 2,000).

Generates 6 bespoke 16px African port, agro-industrial & transit modular parts (`m080_*`) into:
  tiledata/modern-city/global2000/packs/m080_af_port_industrial/parts/
and compiles 20 distinct African ports, coffee/cocoa processing mills, rail/bus hubs
& industrial buildings via `build_modern_pack(...)` into:
  tiledata/modern-city/global2000/packs/m080_af_port_industrial/

Strict guarantees:
  - Locked `fable-city.json` palette (pv=0, av=0, #000000=0px, pixelDiff=0)
  - >= 2 roof rows on every volume; grounded rooftop props only on solid roof cells
  - Zero floating 8-connected components; zero opening overlaps
  - Flush bottom-row `doorEvents` matching every entrance
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

from PIL import Image

REPO = Path(__file__).resolve().parents[4]
if str(REPO / "harness/building-gen") not in sys.path:
    sys.path.insert(0, str(REPO / "harness/building-gen"))

from building_gen.modern2000_lib import (  # noqa: E402
    PACKS_ROOT,
    TRANSPARENT,
    build_modern_pack,
    rc,
    save_modern_part,
)
from building_gen.modern_art_primitives import _fill, _set  # noqa: E402

PACK_ID = "m080_af_port_industrial"
PACK_CODE = "m080"
REGION = "af"
PACK_TITLE = "아프리카 항만·공장·교통·물류 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# 6 Bespoke African Port, Agro-Mill & Transit Modular Parts (`m080_*`)
# ---------------------------------------------------------------------------

def make_m080_prop_port_gantry_2x2() -> Image.Image:
    """32x32 Mombasa/Lagos orange-and-steel maritime port crane with cab & grounded cargo sling."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    st_out = rc("steel", 1)
    st_dk = rc("steel", 2)
    st_md = rc("steel", 4)
    st_hi = rc("steel", 5)
    st_lt = rc("steel", 6)
    or_out = rc("orange", 1)
    or_dk = rc("orange", 2)
    or_md = rc("orange", 3)
    or_hi = rc("orange", 4)
    or_lt = rc("orange", 5)
    gl_dk = rc("glass", 2)
    gl_md = rc("glass", 4)
    gl_hi = rc("glass", 5)
    yl_md = rc("yellow", 3)
    yl_hi = rc("yellow", 4)
    rd_hi = rc("red", 4)
    tl_md = rc("teal", 3)
    tl_hi = rc("teal", 4)

    # Heavy bolted steel deck plinth baseplate flush on y=25..31
    _fill(im, 3, 25, 29, 31, st_out)
    _fill(im, 4, 26, 28, 30, st_md)
    _fill(im, 4, 26, 28, 27, st_hi)
    _fill(im, 4, 29, 28, 30, st_dk)
    for bx in (5, 11, 17, 23, 26):
        _set(im, bx, 27, st_lt)
        _set(im, bx, 28, st_out)

    # Turntable pedestal drum (x=8..19, y=21..26)
    _fill(im, 8, 21, 19, 26, st_out)
    _fill(im, 9, 22, 18, 25, st_md)
    _fill(im, 9, 22, 13, 25, st_hi)
    _fill(im, 15, 22, 18, 25, st_dk)
    _fill(im, 9, 24, 18, 25, or_dk)

    # Maritime orange operator cab with tinted glass window (x=5..16, y=13..22)
    _fill(im, 5, 13, 16, 22, or_out)
    _fill(im, 6, 14, 15, 21, or_md)
    _fill(im, 6, 14, 10, 21, or_hi)
    _fill(im, 6, 14, 15, 15, or_lt)
    # Cab safety stripe
    _fill(im, 6, 19, 15, 20, yl_hi)
    # Operator front window
    _fill(im, 7, 15, 13, 19, st_out)
    _fill(im, 8, 16, 12, 18, gl_md)
    _set(im, 8, 16, gl_hi)
    _set(im, 11, 17, gl_dk)

    # Grounded A-frame gantry mast & warning beacon (x=11..16, y=8..14)
    _fill(im, 11, 10, 16, 14, st_out)
    _fill(im, 12, 10, 15, 13, or_hi)
    _fill(im, 13, 8, 15, 10, st_out)
    _set(im, 13, 8, rd_hi)
    _set(im, 14, 8, yl_hi)

    # Diagonal lattice steel-and-orange jib boom from cab/turntable up to upper-right (x=14..29, y=3..18)
    for i in range(15):
        bx = 14 + i
        by = 17 - i
        _fill(im, bx, by, min(31, bx + 3), min(21, by + 3), or_out)
        _set(im, bx, by, or_lt)
        _set(im, bx + 1, by + 1, or_hi if i % 2 == 0 else st_hi)
        if by + 2 < 20:
            _set(im, bx + 1, by + 2, or_dk)
    # Top pulley sheave head at (x=26..30, y=2..6)
    _fill(im, 26, 2, 30, 6, st_out)
    _fill(im, 27, 3, 29, 5, yl_hi)
    _set(im, 27, 3, or_lt)

    # Backstay tie cable from A-frame apex (14,10) to boom tip (27,4)
    for step in range(14):
        tx = 14 + step
        ty = 10 - (step * 6) // 13
        _set(im, tx, ty, st_hi)

    # Taut steel hoist cable descending from pulley to grounded teal cargo container/crate on plinth
    _fill(im, 26, 6, 28, 21, st_out)
    _fill(im, 26, 6, 27, 20, st_lt)
    # Yellow hazard spreader bar (x=21..29, y=18..20)
    _fill(im, 21, 18, 29, 20, st_out)
    _fill(im, 22, 18, 28, 19, yl_hi)
    _set(im, 24, 18, yl_md)
    # Teal maritime cargo box resting solidly on plinth (x=20..29, y=20..26)
    _fill(im, 20, 20, 29, 26, st_out)
    _fill(im, 21, 21, 28, 25, tl_md)
    _fill(im, 21, 21, 28, 22, tl_hi)
    for cx in (23, 26):
        _fill(im, cx, 21, cx + 1, 25, st_dk)
    return im


def make_m080_prop_grain_silo_2x2() -> Image.Image:
    """32x32 twin cylindrical African coffee/cocoa/grain steel silos with hopper caps & catwalk."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    st_out = rc("steel", 1)
    st_dk = rc("steel", 2)
    st_lo = rc("steel", 3)
    st_md = rc("steel", 4)
    st_hi = rc("steel", 5)
    st_lt = rc("steel", 6)
    cw_hi = rc("coolwhite", 5)
    or_dk = rc("orange", 2)
    or_md = rc("orange", 3)
    or_hi = rc("orange", 4)
    cn_dk = rc("concrete", 2)
    cn_md = rc("concrete", 4)
    cn_hi = rc("concrete", 5)

    # Grounded concrete & steel silo base apron (x=2..30, y=26..31)
    _fill(im, 2, 26, 30, 31, st_out)
    _fill(im, 3, 27, 29, 30, cn_md)
    _fill(im, 3, 27, 29, 28, cn_hi)
    _fill(im, 3, 29, 29, 30, cn_dk)

    # Twin cylindrical galvanized-steel silo drums (left x=3..15, right x=17..29, y=8..27)
    for sx0 in (3, 17):
        _fill(im, sx0, 8, sx0 + 12, 27, st_out)
        for y in range(9, 26):
            is_band = y in (13, 14, 21)
            for x in range(sx0 + 1, sx0 + 11):
                dx = x - (sx0 + 1)
                if is_band:
                    col = or_hi if dx < 4 else (or_md if dx < 7 else or_dk)
                else:
                    if dx <= 1:
                        col = cw_hi
                    elif dx <= 3:
                        col = st_lt
                    elif dx <= 5:
                        col = st_hi
                    elif dx <= 7:
                        col = st_md
                    else:
                        col = st_dk
                _set(im, x, y, col)
        # Conical hopper roof cap (y=2..8)
        _fill(im, sx0 + 1, 7, sx0 + 11, 9, st_out)
        _fill(im, sx0 + 2, 7, sx0 + 6, 8, cw_hi)
        _fill(im, sx0 + 6, 7, sx0 + 10, 8, st_md)
        _fill(im, sx0 + 2, 5, sx0 + 10, 7, st_out)
        _fill(im, sx0 + 3, 5, sx0 + 6, 7, st_lt)
        _fill(im, sx0 + 6, 5, sx0 + 9, 7, st_lo)
        _fill(im, sx0 + 4, 3, sx0 + 8, 5, st_out)
        _fill(im, sx0 + 5, 3, sx0 + 7, 5, cw_hi)
        # Top breather cap
        _fill(im, sx0 + 5, 1, sx0 + 7, 3, st_out)
        _set(im, sx0 + 5, 2, st_lt)
        # Discharge chute door on plinth
        _fill(im, sx0 + 4, 26, sx0 + 8, 30, st_out)
        _fill(im, sx0 + 5, 27, sx0 + 7, 29, st_lo)
        _set(im, sx0 + 5, 27, st_hi)

    # Overhead conveyor catwalk linking both silo tops (x=8..24, y=4..7)
    _fill(im, 8, 4, 24, 7, st_out)
    _fill(im, 9, 5, 23, 6, or_hi)
    for rx in range(9, 23, 2):
        _set(im, rx, 4, st_lt)

    # Central vertical steel inspection ladder bridging the two drums (x=14..18, y=7..27)
    _fill(im, 14, 7, 18, 27, st_out)
    _fill(im, 15, 7, 17, 26, st_dk)
    for ly in range(8, 26, 2):
        _fill(im, 15, ly, 17, ly + 1, st_lt)
    return im


def make_m080_prop_roaster_stack_2x1() -> Image.Image:
    """32x16 coffee/cocoa roaster exhaust hood, duct & twin cyclone vent stacks."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("steel", 1)
    st_dk = rc("steel", 2)
    st_lo = rc("steel", 3)
    st_md = rc("steel", 4)
    st_hi = rc("steel", 5)
    st_lt = rc("steel", 6)
    cd_dk = rc("cedar", 2)
    cd_md = rc("cedar", 4)
    cd_hi = rc("cedar", 5)
    or_md = rc("orange", 3)
    or_hi = rc("orange", 4)

    # Grounded steel roof curb flange (x=2..30, y=12..15)
    _fill(im, 2, 12, 30, 15, st_out)
    _fill(im, 3, 13, 29, 14, st_md)
    _fill(im, 3, 13, 16, 14, st_hi)

    # Left galvanized roasting exhaust hood box (x=4..16, y=6..13)
    _fill(im, 4, 6, 16, 13, st_out)
    _fill(im, 5, 7, 15, 12, st_md)
    _fill(im, 5, 7, 15, 8, st_lt)
    _fill(im, 5, 8, 9, 12, st_hi)
    # Warm copper/bronze roaster intake louver band
    _fill(im, 6, 9, 14, 11, cd_dk)
    for lx in (7, 9, 11, 13):
        _set(im, lx, 9, cd_hi)
        _set(im, lx, 10, cd_md)

    # Horizontal steel connector duct between hood & cyclone (x=15..20, y=7..10)
    _fill(im, 15, 7, 20, 10, st_out)
    _fill(im, 16, 8, 19, 9, st_hi)
    _set(im, 17, 9, st_lo)

    # Right conical cyclone dust-collector hopper (x=19..28, y=5..13)
    _fill(im, 19, 5, 28, 11, st_out)
    _fill(im, 20, 6, 27, 10, or_md)
    _fill(im, 20, 6, 23, 10, or_hi)
    _fill(im, 20, 6, 27, 7, cd_hi)
    _fill(im, 21, 10, 26, 13, st_out)
    _fill(im, 22, 10, 25, 12, st_md)
    _set(im, 22, 11, st_hi)

    # Left tall ribbed roaster exhaust chimney with rain cap (x=7..12, y=1..6)
    _fill(im, 7, 2, 12, 6, st_out)
    _fill(im, 8, 2, 10, 6, st_lt)
    _fill(im, 10, 2, 11, 6, st_dk)
    _fill(im, 6, 1, 13, 3, st_out)
    _fill(im, 7, 1, 12, 2, st_hi)
    _set(im, 8, 4, or_hi)
    _set(im, 9, 4, or_md)

    # Right cyclone vent stack with louver cap (x=21..26, y=1..5)
    _fill(im, 21, 2, 26, 5, st_out)
    _fill(im, 22, 2, 24, 5, st_lt)
    _fill(im, 24, 2, 25, 5, st_dk)
    _fill(im, 20, 1, 27, 3, st_out)
    _fill(im, 21, 1, 26, 2, st_hi)
    return im


def make_m080_prop_cargo_bay_2x1() -> Image.Image:
    """32x16 stacked burlap coffee/cocoa export sacks, stenciled wooden freight crate & port drum."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    wd_out = rc("wood", 1)
    wd_dk = rc("wood", 2)
    wd_md = rc("wood", 4)
    cd_md = rc("cedar", 4)
    cd_hi = rc("cedar", 5)
    sw_dk = rc("straw", 1)
    sw_lo = rc("straw", 2)
    sw_md = rc("straw", 3)
    sw_hi = rc("straw", 4)
    cr_hi = rc("cream", 5)
    st_out = rc("steel", 1)
    st_hi = rc("steel", 5)
    tl_dk = rc("teal", 1)
    tl_md = rc("teal", 3)
    tl_hi = rc("teal", 4)
    rd_hi = rc("red", 4)
    gn_hi = rc("green", 4)

    # Grounded wooden shipping pallet base flush on y=13..16
    _fill(im, 1, 13, 31, 16, wd_out)
    _fill(im, 2, 13, 30, 14, cd_hi)
    _fill(im, 2, 14, 30, 15, wd_md)
    for px in (5, 11, 17, 23, 28):
        _fill(im, px, 14, px + 2, 16, wd_dk)

    # Left stacked woven burlap coffee/cocoa export sacks (x=2..15, y=5..13)
    # Bottom row of 2 sacks
    for sx0 in (2, 8):
        _fill(im, sx0, 9, sx0 + 7, 13, wd_out)
        _fill(im, sx0 + 1, 10, sx0 + 6, 12, sw_md)
        _fill(im, sx0 + 1, 10, sx0 + 5, 11, sw_hi)
        _set(im, sx0 + 3, 11, rd_hi if sx0 == 2 else gn_hi)
        _set(im, sx0 + 4, 11, sw_lo)
    # Middle sack tier
    _fill(im, 3, 6, 13, 10, wd_out)
    _fill(im, 4, 7, 12, 9, sw_hi)
    _fill(im, 5, 7, 11, 8, cr_hi)
    _set(im, 7, 8, rd_hi)
    _set(im, 8, 8, gn_hi)
    _set(im, 10, 8, sw_dk)
    # Top tied burlap sack
    _fill(im, 5, 4, 11, 7, wd_out)
    _fill(im, 6, 5, 10, 6, cr_hi)
    _set(im, 8, 5, sw_md)

    # Center stenciled hardwood maritime shipping crate with diagonal brace (x=15..24, y=4..13)
    _fill(im, 15, 4, 24, 13, wd_out)
    _fill(im, 16, 5, 23, 12, cd_md)
    _fill(im, 16, 5, 23, 6, cd_hi)
    _fill(im, 16, 5, 17, 12, cd_hi)
    _fill(im, 17, 6, 22, 11, wd_md)
    # Diagonal wood slat & stencil mark
    for i in range(5):
        _set(im, 17 + i, 6 + i, cd_hi)
        _set(im, 17 + i, 7 + i, wd_dk)
    _set(im, 21, 7, cr_hi)
    _set(im, 18, 10, rd_hi)

    # Right teal steel export drum barrel with ribbed hoops (x=24..30, y=6..13)
    _fill(im, 24, 6, 30, 13, st_out)
    _fill(im, 25, 7, 29, 12, tl_md)
    _fill(im, 25, 7, 27, 12, tl_hi)
    _fill(im, 28, 7, 29, 12, tl_dk)
    _fill(im, 25, 6, 29, 7, st_hi)
    _fill(im, 25, 9, 29, 10, st_hi)
    _fill(im, 25, 12, 29, 13, st_out)
    return im


def make_m080_door_transit_arch_2x1() -> Image.Image:
    """32x16 African SGR rail / bus-park / maritime concourse arched glass portal."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("steel", 1)
    st_dk = rc("steel", 2)
    st_md = rc("steel", 4)
    st_hi = rc("steel", 5)
    st_lt = rc("steel", 6)
    tl_dk = rc("teal", 1)
    tl_md = rc("teal", 3)
    tl_hi = rc("teal", 4)
    gl_dk = rc("glass", 1)
    gl_md = rc("glass", 3)
    gl_hi = rc("glass", 5)
    gl_lt = rc("glass", 6)
    yl_md = rc("yellow", 3)
    yl_hi = rc("yellow", 4)
    cr_hi = rc("cream", 5)
    wh_hi = rc("white", 5)
    or_hi = rc("orange", 4)

    # Overhanging steel-and-teal arched transit canopy header (x=1..31, y=0..4)
    _fill(im, 1, 0, 31, 4, st_out)
    _fill(im, 2, 0, 30, 1, st_lt)
    _fill(im, 2, 1, 30, 3, tl_md)
    _fill(im, 3, 1, 29, 2, tl_hi)
    # Illuminated concourse destination strip centered in canopy
    _fill(im, 9, 2, 23, 3, yl_hi)
    _fill(im, 11, 2, 21, 3, cr_hi)

    # Flanking concrete-and-steel entrance pilasters (x=2..5, x=27..30, y=4..16)
    for px0 in (2, 27):
        _fill(im, px0, 4, px0 + 3, 16, st_out)
        _fill(im, px0 + 1, 4, px0 + 2, 14, wh_hi)
        _set(im, px0 + 1, 6, or_hi)
        _set(im, px0 + 1, 11, tl_hi)

    # Twin recessed automatic glass sliding doors with warm concourse glow (x=5..27, y=4..14)
    _fill(im, 5, 4, 27, 14, st_out)
    _fill(im, 6, 5, 26, 13, gl_dk)
    # Left & right sliding glass panes
    for gx0 in (6, 17):
        _fill(im, gx0, 5, gx0 + 9, 13, gl_md)
        _fill(im, gx0 + 1, 6, gx0 + 8, 12, gl_hi)
        # Diagonal daylight reflection
        _fill(im, gx0 + 1, 6, gx0 + 3, 8, gl_lt)
        # Warm interior concourse light near floor
        _fill(im, gx0 + 2, 10, gx0 + 7, 12, yl_md)
        _fill(im, gx0 + 3, 11, gx0 + 6, 12, cr_hi)
        # Horizontal aluminum push-bar
        _fill(im, gx0 + 1, 9, gx0 + 8, 10, st_lt)
    # Center double-door mullion
    _fill(im, 15, 4, 17, 14, st_dk)
    _fill(im, 15, 5, 16, 13, st_hi)
    # Arch corner spandrels under canopy
    _set(im, 6, 5, tl_dk)
    _set(im, 25, 5, tl_dk)

    # Tactile yellow-and-concrete transit threshold apron flush on y=14..16
    _fill(im, 1, 14, 31, 16, st_out)
    _fill(im, 3, 14, 29, 15, st_lt)
    _fill(im, 6, 15, 26, 16, st_md)
    for tx in (7, 11, 15, 19, 23):
        _fill(im, tx, 14, tx + 2, 15, yl_hi)
    return im


def make_m080_sign_port_transit_2x1() -> Image.Image:
    """32x16 African maritime port & rail authority fascia signboard with compass emblem."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    nv_out = rc("navy", 0)
    nv_dk = rc("navy", 1)
    nv_md = rc("navy", 2)
    nv_hi = rc("navy", 3)
    st_out = rc("steel", 1)
    st_md = rc("steel", 4)
    st_hi = rc("steel", 6)
    yl_md = rc("yellow", 3)
    yl_hi = rc("yellow", 4)
    or_hi = rc("orange", 4)
    wh_hi = rc("white", 6)
    cr_hi = rc("cream", 5)

    # Top protective steel weather visor (x=1..31, y=1..3)
    _fill(im, 1, 1, 31, 3, st_out)
    _fill(im, 2, 1, 30, 2, st_hi)

    # Bold framed maritime navy enamel signboard (x=2..30, y=3..13)
    _fill(im, 2, 3, 30, 13, nv_out)
    _fill(im, 3, 4, 29, 12, nv_md)
    _fill(im, 3, 4, 29, 5, nv_dk)
    # Gold-ochre perimeter accent trim
    _fill(im, 3, 4, 29, 5, yl_md)
    _fill(im, 3, 11, 29, 12, yl_hi)
    _fill(im, 3, 4, 4, 12, yl_hi)
    _fill(im, 28, 4, 29, 12, or_hi)
    # Inner navy plate
    _fill(im, 4, 5, 28, 11, nv_md)
    _fill(im, 4, 5, 28, 6, nv_hi)

    # Left golden maritime compass / rail wheel emblem (x=5..10, y=5..11)
    _fill(im, 6, 6, 9, 10, nv_dk)
    _set(im, 7, 6, yl_hi)
    _set(im, 7, 9, yl_hi)
    _set(im, 6, 7, yl_hi)
    _set(im, 8, 7, yl_hi)
    _set(im, 7, 7, cr_hi)
    _set(im, 7, 8, or_hi)

    # Crisp stylized white/cream destination lettering strokes (x=11..27, y=6..10)
    for lx in (11, 12, 14, 15, 17, 18, 20, 22, 23, 25, 26):
        _set(im, lx, 6, wh_hi)
        _set(im, lx, 7, cr_hi)
    _fill(im, 11, 9, 24, 10, yl_hi)
    _set(im, 15, 9, nv_md)
    _set(im, 20, 9, nv_md)

    # Twin bolted lower steel support brackets (y=13..15)
    for bx0 in (5, 24):
        _fill(im, bx0, 13, bx0 + 3, 15, st_out)
        _set(im, bx0 + 1, 13, st_md)
        _set(im, bx0 + 1, 14, st_hi)
    return im


def build_bespoke_parts() -> list[Path]:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    builders = {
        "m080_prop_port_gantry_2x2": make_m080_prop_port_gantry_2x2,
        "m080_prop_grain_silo_2x2": make_m080_prop_grain_silo_2x2,
        "m080_prop_roaster_stack_2x1": make_m080_prop_roaster_stack_2x1,
        "m080_prop_cargo_bay_2x1": make_m080_prop_cargo_bay_2x1,
        "m080_door_transit_arch_2x1": make_m080_door_transit_arch_2x1,
        "m080_sign_port_transit_2x1": make_m080_sign_port_transit_2x1,
    }
    saved: list[Path] = []
    for name, fn in builders.items():
        im = fn()
        saved.append(save_modern_part(im, PARTS_DIR / f"{name}.png", check_dark0=True))
    return saved


# ---------------------------------------------------------------------------
# Stamp Helpers (Clean, Composable, Zero Floating Parts)
# ---------------------------------------------------------------------------

def deck(prefix: str, x: int, y: int, w: int, h: int) -> dict[str, Any]:
    assert h >= 2 and w >= 2, f"deck {prefix} must be >= 2x2"
    return {
        "macro": "deck_9slice",
        "x": x,
        "y": y,
        "w": w,
        "h": h,
        "nw": f"{prefix}_nw",
        "n": f"{prefix}_n",
        "ne": f"{prefix}_ne",
        "w_edge": f"{prefix}_w",
        "e_edge": f"{prefix}_e",
        "sw": f"{prefix}_sw",
        "s": f"{prefix}_s",
        "se": f"{prefix}_se",
        "center": [f"{prefix}_cA", f"{prefix}_cB"],
    }


def sloped_roof(prefix: str, x: int, y: int, w: int, rows: int) -> list[dict[str, Any]]:
    assert rows >= 2 and w >= 2, f"sloped_roof {prefix} must be >= 2 rows"
    out: list[dict[str, Any]] = [
        {
            "macro": "wall_span",
            "x": x,
            "y": y,
            "w": w,
            "left": f"{prefix}_ridge_l",
            "mids": [f"{prefix}_ridge_m"],
            "right": f"{prefix}_ridge_r",
        }
    ]
    for ry in range(1, rows - 1):
        out.append({
            "macro": "wall_span",
            "x": x,
            "y": y + ry,
            "w": w,
            "left": f"{prefix}_slope_l",
            "mids": [f"{prefix}_slope_mA", f"{prefix}_slope_mB"],
            "right": f"{prefix}_slope_r",
        })
    out.append({
        "macro": "wall_span",
        "x": x,
        "y": y + rows - 1,
        "w": w,
        "left": f"{prefix}_eave_l",
        "mids": [f"{prefix}_eave_m"],
        "right": f"{prefix}_eave_r",
    })
    return out


def wall_rows(prefix: str, x: int, y0: int, y1_excl: int, w: int, *, ground_row: bool = False) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for y in range(y0, y1_excl):
        if ground_row and y == y1_excl - 1:
            out.append({
                "macro": "wall_span",
                "x": x,
                "y": y,
                "w": w,
                "left": f"{prefix}_gf_l",
                "mids": [f"{prefix}_gf_m"],
                "right": f"{prefix}_gf_r",
            })
        else:
            out.append({
                "macro": "wall_span",
                "x": x,
                "y": y,
                "w": w,
                "left": f"{prefix}_l",
                "mids": [f"{prefix}_mA", f"{prefix}_mB"],
                "right": f"{prefix}_r",
            })
    return out


def p(part: str, x: int, y: int) -> dict[str, Any]:
    return {"part": part, "x": x, "y": y}


# ---------------------------------------------------------------------------
# 20 Distinct African Port, Coffee/Cocoa Mill, Rail/Bus & Industrial Buildings
# ---------------------------------------------------------------------------

def build_specs() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Mombasa/Lagos shipping port warehouse (13x8)
    buildings.append({
        "id": "m080_port_warehouse",
        "nameKo": "몸바사·라고스 해운 항만 창고",
        "nameEn": "Mombasa-Lagos Shipping Port Warehouse",
        "category": "industrial",
        "style": "af-port-warehouse",
        "interior": "port_warehouse",
        "width": 13,
        "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 6, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["항만창고", "해운물류", "몸바사", "라고스", "부두창고", "컨테이너", "port-warehouse", "mombasa", "lagos", "shipping", "cargo"],
        "stamps": [
            # Main corrugated blue-tin shipping hall (0..9, roof y=0..2 = 3 rows)
            *sloped_roof("af_roof_tin_blue", 0, 0, 9, 3),
            *wall_rows("gl_wall_industrial", 0, 3, 8, 9, ground_row=True),
            # Stepped steel crane deck annex (9..13, deck y=1..3 = 3 rows)
            deck("gl_deck_steel", 9, 1, 4, 3),
            *wall_rows("af_wall_conc", 9, 4, 8, 4, ground_row=True),
            # Grounded roof props on solid roof/deck cells
            p("gl_prop_skylight_2x1", 2, 1),
            p("gl_prop_skylight_2x1", 5, 1),
            p("m080_prop_port_gantry_2x2", 10, 1),
            # Upper factory clerestory & port signage
            p("m080_sign_port_transit_2x1", 3, 3),
            p("gl_win_factory_2x1", 1, 4),
            p("gl_win_factory_2x1", 6, 4),
            p("af_win_louver", 10, 5),
            p("af_win_louver", 11, 5),
            # Loading aprons, steel awnings & export cargo bay
            p("gl_awning_blue_2x1", 1, 6),
            p("gl_awning_blue_2x1", 6, 6),
            p("af_awning_yellow_2x1", 10, 6),
            p("gl_door_loading_2x1", 1, 7),
            p("m080_prop_cargo_bay_2x1", 3, 7),
            p("gl_door_loading_2x1", 6, 7),
            p("m080_prop_cargo_bay_2x1", 10, 7),
        ],
    })

    # 2. Ethiopian coffee-roasting & export mill (11x8)
    buildings.append({
        "id": "m080_coffee_roast_mill",
        "nameKo": "에티오피아 커피 로스팅·수출 정미소",
        "nameEn": "Ethiopian Coffee-Roasting & Export Mill",
        "category": "industrial",
        "style": "af-coffee-mill",
        "interior": "coffee_mill",
        "width": 11,
        "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 7, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["커피공장", "로스팅", "에티오피아", "아디스아바바", "원두수출", "정미소", "coffee-mill", "roastery", "ethiopia", "export", "beans"],
        "stamps": [
            # Main rust-tin roastery hall (0..7, roof y=0..2 = 3 rows)
            *sloped_roof("af_roof_tin_rust", 0, 0, 7, 3),
            *wall_rows("af_wall_adobe", 0, 3, 8, 7, ground_row=True),
            # Right ochre hopper deck & silo wing (7..11, deck y=1..3 = 3 rows)
            deck("af_deck_ochre", 7, 1, 4, 3),
            *wall_rows("af_wall_white", 7, 4, 8, 4, ground_row=True),
            # Grounded roaster exhaust stacks & twin coffee bean silos
            p("m080_prop_roaster_stack_2x1", 1, 1),
            p("m080_prop_roaster_stack_2x1", 4, 1),
            p("m080_prop_grain_silo_2x2", 8, 1),
            # Facade breeze blocks, louvers, signage & burlap sack loading apron
            p("af_sign_market_2x1", 2, 3),
            p("af_win_breeze", 1, 4),
            p("af_win_casement_lit", 3, 4),
            p("af_win_breeze", 5, 4),
            p("af_win_louver", 8, 5),
            p("af_win_louver", 9, 5),
            p("af_awning_yellow_2x1", 1, 6),
            p("af_awning_red_2x1", 7, 6),
            p("af_door_shutter_2x1", 1, 7),
            p("m080_prop_cargo_bay_2x1", 4, 7),
            p("af_door_carved_2x1", 7, 7),
        ],
    })

    # 3. Ghana cocoa-processing factory hall (12x8)
    buildings.append({
        "id": "m080_cocoa_factory_hall",
        "nameKo": "가나 코코아 가공 공장 홀",
        "nameEn": "Ghana Cocoa-Processing Factory Hall",
        "category": "industrial",
        "style": "af-cocoa-factory",
        "interior": "cocoa_factory",
        "width": 12,
        "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 8, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["코코아공장", "카카오가공", "가나", "아크라", "테마항", "식품공장", "cocoa-factory", "ghana", "accra", "processing-hall", "agro-industrial"],
        "stamps": [
            # Left terracotta-roofed cocoa drying & roasting hall (0..8, roof y=0..2 = 3 rows)
            *sloped_roof("af_roof_terra", 0, 0, 8, 3),
            *wall_rows("af_wall_bokaap_orange", 0, 3, 8, 8, ground_row=True),
            # Right concrete silo & shipping annex (8..12, deck y=1..3 = 3 rows)
            deck("af_deck_conc", 8, 1, 4, 3),
            *wall_rows("af_wall_conc", 8, 4, 8, 4, ground_row=True),
            # Grounded roaster exhaust, solar panel & twin cocoa storage silos
            p("m080_prop_roaster_stack_2x1", 2, 1),
            p("af_prop_solar_2x1", 5, 1),
            p("m080_prop_grain_silo_2x2", 9, 1),
            # Factory clerestory windows, signage & cocoa sack loading bays
            p("gl_win_factory_2x1", 1, 4),
            p("gl_win_factory_2x1", 5, 4),
            p("m080_sign_port_transit_2x1", 3, 3),
            p("af_win_breeze", 9, 5),
            p("af_win_breeze", 10, 5),
            p("af_awning_yellow_2x1", 1, 6),
            p("af_awning_teal_2x1", 8, 6),
            p("gl_door_loading_2x1", 1, 7),
            p("m080_prop_cargo_bay_2x1", 4, 7),
            p("af_door_shutter_2x1", 8, 7),
        ],
    })

    # 4. Regional intercity bus-park terminal (12x7)
    buildings.append({
        "id": "m080_bus_park_terminal",
        "nameKo": "광역 시외 버스터미널·정류장",
        "nameEn": "Regional Intercity Bus-Park Terminal",
        "category": "transit",
        "style": "af-bus-terminal",
        "interior": "bus_terminal",
        "width": 12,
        "height": 7,
        "doorEvents": [
            {"x": 2, "y": 6, "w": 2, "h": 1},
            {"x": 6, "y": 6, "w": 2, "h": 1},
        ],
        "tags": ["버스터미널", "시외버스", "교통허브", "다카르", "나이로비", "정류장", "bus-terminal", "bus-park", "intercity", "transit-hub"],
        "stamps": [
            # Wide blue-tin passenger concourse roof (0..8, roof y=0..2 = 3 rows)
            *sloped_roof("af_roof_tin_blue", 0, 0, 8, 3),
            *wall_rows("af_wall_bokaap_teal", 0, 3, 7, 8, ground_row=True),
            # Right whitewashed dispatch & ticket office deck (8..12, deck y=1..2 = 2 rows)
            deck("af_deck_conc", 8, 1, 4, 2),
            *wall_rows("af_wall_white", 8, 3, 7, 4, ground_row=True),
            # Grounded solar panels, water tank & antenna
            p("af_prop_solar_2x1", 2, 1),
            p("af_prop_solar_2x1", 5, 1),
            p("af_prop_water_tank", 9, 1),
            p("af_prop_antenna", 10, 1),
            # Bold transit header, concourse windows & shaded waiting canopies
            p("m080_sign_port_transit_2x1", 3, 3),
            p("af_win_shop_2x1", 1, 4),
            p("af_win_shop_2x1", 5, 4),
            p("af_win_casement_lit", 9, 4),
            p("af_win_casement", 10, 4),
            p("af_awning_red_2x1", 2, 5),
            p("af_awning_yellow_2x1", 6, 5),
            p("af_awning_teal_2x1", 9, 5),
            p("m080_door_transit_arch_2x1", 2, 6),
            p("m080_door_transit_arch_2x1", 6, 6),
            p("m080_prop_cargo_bay_2x1", 9, 6),
        ],
    })

    # 5. Modern standard-gauge railway station (14x8)
    buildings.append({
        "id": "m080_sgr_railway_station",
        "nameKo": "현대 표준궤 철도역(SGR)",
        "nameEn": "Modern Standard-Gauge Railway Station",
        "category": "transit",
        "style": "af-sgr-station",
        "interior": "railway_station",
        "width": 14,
        "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 6, "y": 7, "w": 2, "h": 1},
            {"x": 11, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["철도역", "기차역", "표준궤", "SGR", "나이로비역", "몸바사역", "railway-station", "sgr", "train-station", "modern-transit"],
        "stamps": [
            # Central tall vaulted glass-and-steel station concourse (4..10, roof y=0..2 = 3 rows)
            *sloped_roof("af_roof_tin_blue", 4, 0, 6, 3),
            *wall_rows("af_wall_glass", 4, 3, 8, 6, ground_row=True),
            # Symmetrical left & right civic white departure wings (0..4 & 10..14, deck y=2..3 = 2 rows)
            deck("gl_deck_steel", 0, 2, 4, 2),
            *wall_rows("gl_wall_civic_white", 0, 4, 8, 4, ground_row=True),
            deck("gl_deck_steel", 10, 2, 4, 2),
            *wall_rows("gl_wall_civic_white", 10, 4, 8, 4, ground_row=True),
            # Grounded skylights & solar arrays
            p("gl_prop_skylight_2x1", 5, 1),
            p("gl_prop_skylight_2x1", 7, 1),
            p("af_prop_solar_2x1", 1, 2),
            p("af_prop_solar_2x1", 11, 2),
            # Concourse ribbon glazing, bold SGR signboard & triple transit portals
            p("m080_sign_port_transit_2x1", 6, 3),
            *[p("gl_win_ribbon", x, 5) for x in (1, 2, 5, 6, 7, 8, 11, 12)],
            p("gl_awning_teal_2x1", 1, 6),
            p("gl_awning_blue_2x1", 6, 6),
            p("gl_awning_teal_2x1", 11, 6),
            p("m080_door_transit_arch_2x1", 1, 7),
            p("m080_door_transit_arch_2x1", 6, 7),
            p("m080_door_transit_arch_2x1", 11, 7),
        ],
    })

    # 6. Heritage colonial train depot (12x7)
    buildings.append({
        "id": "m080_colonial_train_depot",
        "nameKo": "근대 식민지 양식 철도역사",
        "nameEn": "Heritage Colonial Train Depot",
        "category": "transit",
        "style": "af-colonial-depot",
        "interior": "heritage_station",
        "width": 12,
        "height": 7,
        "doorEvents": [
            {"x": 5, "y": 6, "w": 2, "h": 1},
        ],
        "tags": ["구철도역", "근대역사", "식민지건축", "기차역", "다카르역", "마푸투역", "colonial-depot", "heritage-station", "train-depot", "historic-rail"],
        "stamps": [
            # Central white terrace clock-dome pavilion (3..9, deck y=0..2 = 3 rows)
            deck("af_deck_white", 3, 0, 6, 3),
            *wall_rows("af_wall_white", 3, 3, 7, 6, ground_row=True),
            # Flanking heritage terracotta-roofed platform wings (0..3 & 9..12, roof y=1..2 = 2 rows)
            *sloped_roof("af_roof_terra", 0, 1, 3, 2),
            *wall_rows("af_wall_adobe", 0, 3, 7, 3, ground_row=True),
            *sloped_roof("af_roof_terra", 9, 1, 3, 2),
            *wall_rows("af_wall_adobe", 9, 3, 7, 3, ground_row=True),
            # Grounded heritage dome cupola centered on pavilion terrace
            p("af_prop_dome_2x2", 5, 0),
            # Arched colonial colonnade fenestration, transit board & arched portal
            p("m080_sign_port_transit_2x1", 5, 3),
            p("af_win_arch_maghreb", 1, 4),
            p("gl_win_arched", 4, 4),
            p("gl_win_arched", 7, 4),
            p("af_win_arch_maghreb", 10, 4),
            p("af_awning_teal_2x1", 1, 5),
            p("af_awning_red_2x1", 5, 5),
            p("af_awning_teal_2x1", 9, 5),
            p("m080_door_transit_arch_2x1", 5, 6),
        ],
    })

    # 7. Port customs & harbor authority hall (11x9)
    buildings.append({
        "id": "m080_port_customs_hall",
        "nameKo": "항만 세관·항무청 청사",
        "nameEn": "Port Customs & Harbor Authority Hall",
        "category": "civic",
        "style": "af-port-authority",
        "interior": "customs_hall",
        "width": 11,
        "height": 9,
        "doorEvents": [
            {"x": 2, "y": 8, "w": 2, "h": 1},
            {"x": 7, "y": 8, "w": 2, "h": 1},
        ],
        "tags": ["세관", "항무청", "관공서", "항만청사", "출입국", "해양청", "port-customs", "harbor-authority", "civic-hall", "maritime-office"],
        "stamps": [
            # Main whitewashed customs authority headquarters (0..7, deck y=0..2 = 3 rows)
            deck("af_deck_white", 0, 0, 7, 3),
            *wall_rows("gl_wall_civic_white", 0, 3, 9, 7, ground_row=True),
            # Right stepped customs inspection & marine comms wing (7..11, deck y=2..3 = 2 rows)
            deck("af_deck_conc", 7, 2, 4, 2),
            *wall_rows("af_wall_conc", 7, 4, 9, 4, ground_row=True),
            # Grounded harbor watch penthouse, marine radar dish & comms mast
            p("gl_prop_penthouse_2x2", 2, 0),
            p("af_prop_sat_dish", 5, 1),
            p("af_prop_antenna", 8, 2),
            p("af_prop_hvac", 9, 2),
            # Multi-floor civic glazing, authority crest & twin portals
            *[p("gl_win_arched", x, 4) for x in (1, 3, 5)],
            p("m080_sign_port_transit_2x1", 2, 5),
            p("af_win_casement_lit", 8, 5),
            p("af_win_casement_lit", 9, 5),
            *[p("af_win_casement", x, 6) for x in (1, 3, 5)],
            p("gl_awning_blue_2x1", 2, 7),
            p("gl_awning_teal_2x1", 7, 7),
            p("gl_door_civic_2x1", 2, 8),
            p("gl_door_loading_2x1", 7, 8),
        ],
    })

    # 8. Coastal fishing-port cold storage (9x7)
    buildings.append({
        "id": "m080_fishing_cold_storage",
        "nameKo": "연안 어항 냉동·제빙 창고",
        "nameEn": "Coastal Fishing-Port Cold Storage",
        "category": "industrial",
        "style": "af-cold-storage",
        "interior": "cold_storage",
        "width": 9,
        "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 2, "h": 1},
            {"x": 6, "y": 6, "w": 2, "h": 1},
        ],
        "tags": ["냉동창고", "제빙공장", "어항", "수산물물류", "저온창고", "cold-storage", "fishing-port", "ice-plant", "seafood-logistics"],
        "stamps": [
            # Left insulated white concrete chiller block (0..5, deck y=0..2 = 3 rows)
            deck("gl_deck_conc", 0, 0, 5, 3),
            *wall_rows("af_wall_white", 0, 3, 7, 5, ground_row=True),
            # Right blue-tin fish packing & ice dispatch wing (5..9, roof y=1..2 = 2 rows)
            *sloped_roof("af_roof_tin_blue", 5, 1, 4, 2),
            *wall_rows("gl_wall_industrial", 5, 3, 7, 4, ground_row=True),
            # Grounded industrial refrigeration cooling tower & HVAC chiller
            p("gl_prop_cooling_tower_2x2", 1, 0),
            p("af_prop_hvac", 3, 1),
            p("af_prop_water_tank", 7, 2),
            # Insulated vent louvers, signage & cold-chain loading doors
            p("af_win_louver", 1, 4),
            p("af_win_louver", 3, 4),
            p("m080_sign_port_transit_2x1", 6, 3),
            p("gl_win_factory_2x1", 6, 4),
            p("gl_awning_blue_2x1", 1, 5),
            p("gl_awning_teal_2x1", 6, 5),
            p("gl_door_loading_2x1", 1, 6),
            p("m080_prop_cargo_bay_2x1", 3, 6),
            p("af_door_shutter_2x1", 6, 6),
        ],
    })

    # 9. Corrugated-tin auto & truck repair yard (8x5)
    buildings.append({
        "id": "m080_auto_truck_repair",
        "nameKo": "함석 지붕 자동차·트럭 정비소",
        "nameEn": "Corrugated-Tin Auto & Truck Repair Yard",
        "category": "commercial",
        "style": "af-auto-repair",
        "interior": "auto_repair",
        "width": 8,
        "height": 5,
        "doorEvents": [
            {"x": 1, "y": 4, "w": 2, "h": 1},
            {"x": 5, "y": 4, "w": 2, "h": 1},
        ],
        "tags": ["정비소", "카센터", "트럭정비", "공업사", "함석지붕", "auto-repair", "truck-garage", "mechanic-yard", "corrugated-tin"],
        "stamps": [
            # Left rust-tin truck bay (0..5, roof y=0..1 = 2 rows)
            *sloped_roof("af_roof_tin_rust", 0, 0, 5, 2),
            *wall_rows("af_wall_conc", 0, 2, 5, 5, ground_row=True),
            # Right ochre/orange spare-parts office annex (5..8, deck y=0..1 = 2 rows)
            deck("af_deck_conc", 5, 0, 3, 2),
            *wall_rows("af_wall_bokaap_orange", 5, 2, 5, 3, ground_row=True),
            # Grounded roof water tank & HVAC on deck/eave
            p("af_prop_water_tank", 6, 0),
            p("af_prop_hvac", 3, 1),
            # Signage, workshop window, yellow shade tarp & twin repair shutters
            p("af_sign_market_2x1", 1, 2),
            p("af_win_louver", 6, 2),
            p("af_awning_yellow_2x1", 1, 3),
            p("af_awning_red_2x1", 5, 3),
            p("gl_door_loading_2x1", 1, 4),
            p("af_door_shutter_2x1", 5, 4),
        ],
    })

    # 10. Highway fuel station & travel stop (9x6)
    buildings.append({
        "id": "m080_highway_fuel_stop",
        "nameKo": "간선도로 주유소·여행자 휴게소",
        "nameEn": "Highway Fuel Station & Travel Stop",
        "category": "commercial",
        "style": "af-fuel-stop",
        "interior": "fuel_station",
        "width": 9,
        "height": 6,
        "doorEvents": [
            {"x": 1, "y": 5, "w": 2, "h": 1},
            {"x": 6, "y": 5, "w": 2, "h": 1},
        ],
        "tags": ["주유소", "휴게소", "간선도로", "주유소편의점", "트럭스톱", "fuel-station", "gas-station", "travel-stop", "highway-service"],
        "stamps": [
            # Left fuel-forecourt canopy & service block (0..5, deck y=0..1 = 2 rows)
            deck("af_deck_conc", 0, 0, 5, 2),
            *wall_rows("af_wall_white", 0, 2, 6, 5, ground_row=True),
            # Right blue-tin convenience mart & cafe wing (5..9, roof y=0..1 = 2 rows)
            *sloped_roof("af_roof_tin_blue", 5, 0, 4, 2),
            *wall_rows("af_wall_bokaap_teal", 5, 2, 6, 4, ground_row=True),
            # Grounded solar panels & comms dish
            p("af_prop_solar_2x1", 1, 0),
            p("af_prop_sat_dish", 3, 0),
            p("af_prop_hvac", 6, 1),
            # Highway travel signage, shop glazing, bright red/yellow canopies & doors
            p("m080_sign_port_transit_2x1", 1, 2),
            p("af_win_shop_2x1", 6, 3),
            p("af_win_casement_lit", 1, 3),
            p("af_win_casement_lit", 3, 3),
            p("af_awning_red_2x1", 1, 4),
            p("af_awning_yellow_2x1", 6, 4),
            p("af_door_shutter_2x1", 1, 5),
            p("af_door_glass_2x1", 6, 5),
        ],
    })

    # 11. Solar-grid power substation hall (8x7)
    buildings.append({
        "id": "m080_solar_substation_hall",
        "nameKo": "태양광 전력 변전소·배전 홀",
        "nameEn": "Solar-Grid Power Substation Hall",
        "category": "utility",
        "style": "af-solar-substation",
        "interior": "power_substation",
        "width": 8,
        "height": 7,
        "doorEvents": [
            {"x": 3, "y": 6, "w": 2, "h": 1},
        ],
        "tags": ["변전소", "태양광발전", "전력시설", "배전소", "그리드", "에너지", "substation", "solar-grid", "power-plant", "utility"],
        "stamps": [
            # Fortified concrete & steel inverter hall (0..8, deck y=0..2 = 3 rows)
            deck("gl_deck_steel", 0, 0, 8, 3),
            *wall_rows("af_wall_conc", 0, 3, 7, 8, ground_row=True),
            # Grounded twin rooftop solar collector banks, radio mast & HVAC cooling
            p("af_prop_solar_2x1", 1, 0),
            p("af_prop_solar_2x1", 4, 0),
            p("af_prop_antenna", 6, 1),
            p("gl_prop_hvac", 1, 1),
            # High-vent louver grilles, authority plaque & secure industrial portal
            p("m080_sign_port_transit_2x1", 3, 3),
            p("af_win_louver", 1, 4),
            p("af_win_breeze", 3, 4),
            p("af_win_breeze", 4, 4),
            p("af_win_louver", 6, 4),
            p("gl_awning_blue_2x1", 3, 5),
            p("gl_door_loading_2x1", 3, 6),
            p("af_win_louver", 1, 6),
            p("af_win_louver", 6, 6),
        ],
    })

    # 12. Textile & cotton weaving factory (11x7)
    buildings.append({
        "id": "m080_textile_weaving_factory",
        "nameKo": "면방직·직물 제직 공장",
        "nameEn": "Textile & Cotton Weaving Factory",
        "category": "industrial",
        "style": "af-textile-mill",
        "interior": "textile_factory",
        "width": 11,
        "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 2, "h": 1},
            {"x": 8, "y": 6, "w": 2, "h": 1},
        ],
        "tags": ["방직공장", "직물공장", "면화", "섬유산업", "의류공장", "textile-factory", "cotton-mill", "weaving", "garment-plant"],
        "stamps": [
            # Left main rust-tin loom hall (0..7, roof y=0..2 = 3 rows)
            *sloped_roof("af_roof_tin_rust", 0, 0, 7, 3),
            *wall_rows("af_wall_bokaap_orange", 0, 3, 7, 7, ground_row=True),
            # Right blue-tin dyeing & cotton bale packing wing (7..11, roof y=1..2 = 2 rows)
            *sloped_roof("af_roof_tin_blue", 7, 1, 4, 2),
            *wall_rows("gl_wall_industrial", 7, 3, 7, 4, ground_row=True),
            # Grounded exhaust collector, skylights & water tank
            p("m080_prop_roaster_stack_2x1", 1, 1),
            p("gl_prop_skylight_2x1", 4, 1),
            p("af_prop_water_tank", 8, 2),
            # Wide industrial factory glazing, bale cargo bay & twin entries
            p("gl_win_factory_2x1", 1, 4),
            p("gl_win_factory_2x1", 4, 4),
            p("af_win_louver", 8, 4),
            p("af_win_louver", 9, 4),
            p("af_awning_yellow_2x1", 1, 5),
            p("af_awning_teal_2x1", 8, 5),
            p("gl_door_loading_2x1", 1, 6),
            p("m080_prop_cargo_bay_2x1", 4, 6),
            p("af_door_shutter_2x1", 8, 6),
        ],
    })

    # 13. Solar-panel assembly workshop (10x6)
    buildings.append({
        "id": "m080_solar_assembly_shop",
        "nameKo": "태양광 패널 조립 공방·워크숍",
        "nameEn": "Solar-Panel Assembly Workshop",
        "category": "industrial",
        "style": "af-solar-workshop",
        "interior": "solar_workshop",
        "width": 10,
        "height": 6,
        "doorEvents": [
            {"x": 2, "y": 5, "w": 2, "h": 1},
            {"x": 7, "y": 5, "w": 2, "h": 1},
        ],
        "tags": ["태양광조립", "클린테크", "워크숍", "공방", "전자조립", "재생에너지", "solar-workshop", "panel-assembly", "cleantech", "factory"],
        "stamps": [
            # Left glazed clean-tech assembly hall (0..6, deck y=0..1 = 2 rows)
            deck("gl_deck_steel", 0, 0, 6, 2),
            *wall_rows("af_wall_glass", 0, 2, 6, 6, ground_row=True),
            # Right concrete packaging & battery bay (6..10, deck y=0..1 = 2 rows)
            deck("af_deck_white", 6, 0, 4, 2),
            *wall_rows("af_wall_conc", 6, 2, 6, 4, ground_row=True),
            # Grounded solar test rigs & rooftop skylight cleanly inside parapets
            p("af_prop_solar_2x1", 1, 0),
            p("gl_prop_skylight_2x1", 3, 0),
            p("af_prop_solar_2x1", 7, 0),
            # Clean-tech glazing, signage & glass/shutter doors
            p("m080_sign_port_transit_2x1", 2, 2),
            p("gl_win_ribbon", 1, 3),
            p("gl_win_ribbon", 2, 3),
            p("gl_win_ribbon", 3, 3),
            p("gl_win_ribbon", 4, 3),
            p("gl_win_factory_2x1", 7, 3),
            p("gl_awning_teal_2x1", 2, 4),
            p("gl_awning_blue_2x1", 7, 4),
            p("af_door_glass_2x1", 2, 5),
            p("af_door_shutter_2x1", 7, 5),
        ],
    })

    # 14. Urban water-treatment & pumping plant (10x8)
    buildings.append({
        "id": "m080_water_treatment_plant",
        "nameKo": "도시 상수도 정수장·양수장",
        "nameEn": "Urban Water-Treatment & Pumping Plant",
        "category": "utility",
        "style": "af-water-plant",
        "interior": "water_plant",
        "width": 10,
        "height": 8,
        "doorEvents": [
            {"x": 2, "y": 7, "w": 2, "h": 1},
            {"x": 7, "y": 7, "w": 1, "h": 1},
        ],
        "tags": ["정수장", "상수도", "양수장", "수처리", "공공시설", "인프라", "water-treatment", "pumping-plant", "utility", "municipal-water"],
        "stamps": [
            # Left concrete filtration tank hall (0..6, deck y=0..2 = 3 rows)
            deck("af_deck_conc", 0, 0, 6, 3),
            *wall_rows("af_wall_conc", 0, 3, 8, 6, ground_row=True),
            # Right teal pumping & chemical control wing (6..10, deck y=1..3 = 3 rows)
            deck("gl_deck_steel", 6, 1, 4, 3),
            *wall_rows("af_wall_bokaap_teal", 6, 4, 8, 4, ground_row=True),
            # Grounded clarifier silos, cooling tower & water tank
            p("m080_prop_grain_silo_2x2", 1, 0),
            p("gl_prop_cooling_tower_2x2", 3, 0),
            p("af_prop_water_tank", 7, 1),
            p("af_prop_water_tank", 8, 1),
            # Pumping station vents, municipal plaque & industrial access doors
            p("gl_sign_civic_2x1", 2, 3),
            p("gl_win_factory_2x1", 1, 4),
            p("af_win_louver", 4, 4),
            p("af_win_casement_lit", 7, 5),
            p("af_win_louver", 8, 5),
            p("gl_awning_blue_2x1", 2, 6),
            p("gl_door_loading_2x1", 2, 7),
            p("gl_door_apt_1x1", 7, 7),
        ],
    })

    # 15. Timber & building-materials depot (9x6)
    buildings.append({
        "id": "m080_timber_materials_depot",
        "nameKo": "목재·건축자재 도매 창고",
        "nameEn": "Timber & Building-Materials Depot",
        "category": "commercial",
        "style": "af-timber-depot",
        "interior": "timber_depot",
        "width": 9,
        "height": 6,
        "doorEvents": [
            {"x": 1, "y": 5, "w": 2, "h": 1},
            {"x": 6, "y": 5, "w": 2, "h": 1},
        ],
        "tags": ["목재소", "건자재", "건축자재", "도매창고", "철물점", "timber-depot", "lumber-yard", "building-materials", "hardware"],
        "stamps": [
            # Left corrugated rust-tin lumber shed (0..6, roof y=0..1 = 2 rows)
            *sloped_roof("af_roof_tin_rust", 0, 0, 6, 2),
            *wall_rows("af_wall_conc", 0, 2, 6, 6, ground_row=True),
            # Right thatch-roofed timber sales office (6..9, roof y=0..1 = 2 rows)
            *sloped_roof("af_roof_thatch", 6, 0, 3, 2),
            *wall_rows("af_wall_adobe", 6, 2, 6, 3, ground_row=True),
            # Grounded sawdust exhaust hood on eave row
            p("m080_prop_roaster_stack_2x1", 2, 1),
            # Depot signage, breeze ventilation, stacked timber cargo & portals
            p("af_sign_market_2x1", 1, 2),
            p("af_win_breeze", 4, 3),
            p("af_win_louver", 7, 3),
            p("af_awning_yellow_2x1", 1, 4),
            p("af_awning_red_2x1", 6, 4),
            p("af_door_shutter_2x1", 1, 5),
            p("m080_prop_cargo_bay_2x1", 3, 5),
            p("af_door_carved_2x1", 6, 5),
        ],
    })

    # 16. Logistics & container freight office (9x8)
    buildings.append({
        "id": "m080_container_freight_office",
        "nameKo": "컨테이너 물류·화물 운송 사무소",
        "nameEn": "Logistics & Container Freight Office",
        "category": "office",
        "style": "af-container-logistics",
        "interior": "freight_office",
        "width": 9,
        "height": 8,
        "doorEvents": [
            {"x": 2, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["물류사무소", "컨테이너오피스", "화물운송", "포워딩", "항만물류", "logistics-office", "container-freight", "forwarding", "shipping-office"],
        "stamps": [
            # Upper stacked teal-container office tower (0..5, deck y=0..1 = 2 rows)
            deck("gl_deck_steel", 0, 0, 5, 2),
            *wall_rows("af_wall_bokaap_teal", 0, 2, 5, 5, ground_row=False),
            *wall_rows("af_wall_bokaap_orange", 0, 5, 8, 5, ground_row=True),
            # Right stepped crane-deck freight wing (5..9, deck y=2..3 = 2 rows)
            deck("af_deck_conc", 5, 2, 4, 2),
            *wall_rows("gl_wall_industrial", 5, 4, 8, 4, ground_row=True),
            # Grounded mini port gantry crane centered on deck, radio antenna & HVAC
            p("af_prop_antenna", 1, 0),
            p("af_prop_hvac", 3, 0),
            p("m080_prop_port_gantry_2x2", 6, 2),
            # Modular container ribbon glazing, freight board & glass entrance
            p("m080_sign_port_transit_2x1", 2, 2),
            p("gl_win_ribbon", 1, 3),
            p("gl_win_ribbon", 2, 3),
            p("gl_win_ribbon", 3, 3),
            p("af_win_casement_lit", 1, 5),
            p("af_win_casement_lit", 3, 5),
            p("af_win_louver", 6, 5),
            p("af_win_louver", 7, 5),
            p("gl_awning_blue_2x1", 2, 6),
            p("af_door_glass_2x1", 2, 7),
            p("m080_prop_cargo_bay_2x1", 6, 7),
        ],
    })

    # 17. Artisan metalworking & foundry shop (5x6)
    buildings.append({
        "id": "m080_artisan_foundry_shop",
        "nameKo": "장인 금속공예·주물 대장간",
        "nameEn": "Artisan Metalworking & Foundry Shop",
        "category": "industrial",
        "style": "af-artisan-foundry",
        "interior": "foundry_shop",
        "width": 5,
        "height": 6,
        "doorEvents": [
            {"x": 1, "y": 5, "w": 2, "h": 1},
        ],
        "tags": ["금속공방", "주물공장", "대장간", "철공소", "장인작업실", "foundry", "metalworking", "blacksmith", "artisan-workshop"],
        "stamps": [
            # Compact ochre-adobe & rust-tin foundry (0..5, roof y=0..1 = 2 rows)
            *sloped_roof("af_roof_tin_rust", 0, 0, 5, 2),
            *wall_rows("af_wall_adobe", 0, 2, 6, 5, ground_row=True),
            # Grounded furnace exhaust & cyclone hood on eave row
            p("m080_prop_roaster_stack_2x1", 2, 1),
            # Foundry vent louvers, bright red awning & iron shutter entry
            p("af_win_louver", 1, 3),
            p("af_win_breeze", 3, 3),
            p("af_awning_red_2x1", 1, 4),
            p("af_door_shutter_2x1", 1, 5),
        ],
    })

    # 18. Regional airport passenger annex (14x8)
    buildings.append({
        "id": "m080_airport_passenger_annex",
        "nameKo": "지방 공항 여객 터미널 별관",
        "nameEn": "Regional Airport Passenger Annex",
        "category": "transit",
        "style": "af-airport-annex",
        "interior": "airport_terminal",
        "width": 14,
        "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 6, "y": 7, "w": 2, "h": 1},
            {"x": 11, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["공항터미널", "여객터미널", "지방공항", "관제탑", "항공교통", "airport-annex", "passenger-terminal", "aviation", "regional-airport"],
        "stamps": [
            # Central glass departure concourse with steel deck (4..10, deck y=0..2 = 3 rows)
            deck("gl_deck_steel", 4, 0, 6, 3),
            *wall_rows("af_wall_glass", 4, 3, 8, 6, ground_row=True),
            # Symmetrical flanking whitewashed baggage & gate lounges (0..4 & 10..14, deck y=2..3 = 2 rows)
            deck("af_deck_white", 0, 2, 4, 2),
            *wall_rows("gl_wall_civic_white", 0, 4, 8, 4, ground_row=True),
            deck("af_deck_white", 10, 2, 4, 2),
            *wall_rows("gl_wall_civic_white", 10, 4, 8, 4, ground_row=True),
            # Grounded mini air-traffic control penthouse, radar dish, antenna & skylights
            p("gl_prop_penthouse_2x2", 6, 0),
            p("af_prop_sat_dish", 5, 1),
            p("af_prop_antenna", 8, 1),
            p("gl_prop_skylight_2x1", 1, 2),
            p("gl_prop_skylight_2x1", 11, 2),
            # Concourse ribbon windows, terminal sign & triple departure portals
            p("m080_sign_port_transit_2x1", 6, 3),
            *[p("gl_win_ribbon", x, 5) for x in (1, 2, 5, 6, 7, 8, 11, 12)],
            p("gl_awning_blue_2x1", 1, 6),
            p("gl_awning_teal_2x1", 6, 6),
            p("gl_awning_blue_2x1", 11, 6),
            p("m080_door_transit_arch_2x1", 1, 7),
            p("m080_door_transit_arch_2x1", 6, 7),
            p("gl_door_terminal_2x1", 11, 7),
        ],
    })

    # 19. Wholesale agricultural grain silo hall (10x9)
    buildings.append({
        "id": "m080_grain_silo_hall",
        "nameKo": "농산물 도매 곡물 사일로 홀",
        "nameEn": "Wholesale Agricultural Grain Silo Hall",
        "category": "industrial",
        "style": "af-grain-silo",
        "interior": "grain_silo",
        "width": 10,
        "height": 9,
        "doorEvents": [
            {"x": 1, "y": 8, "w": 2, "h": 1},
            {"x": 6, "y": 8, "w": 2, "h": 1},
        ],
        "tags": ["곡물사일로", "농산물창고", "양곡창고", "도매시장", "제분소", "grain-silo", "agricultural-wholesale", "granary", "silo-hall"],
        "stamps": [
            # Tall sandstone grain-elevator silo tower (0..6, deck y=0..2 = 3 rows)
            deck("af_deck_ochre", 0, 0, 6, 3),
            *wall_rows("gl_wall_sandstone", 0, 3, 9, 6, ground_row=True),
            # Stepped rust-tin bagging & truck dispatch shed (6..10, roof y=3..5 = 3 rows)
            *sloped_roof("af_roof_tin_rust", 6, 3, 4, 3),
            *wall_rows("af_wall_conc", 6, 6, 9, 4, ground_row=True),
            # Grounded twin double-battery grain silos + bagging dust collector
            p("m080_prop_grain_silo_2x2", 1, 0),
            p("m080_prop_grain_silo_2x2", 3, 0),
            p("m080_prop_roaster_stack_2x1", 7, 4),
            # Upper elevator louvers, signage, grain sack apron & twin loading docks
            p("af_win_louver", 1, 4),
            p("af_win_louver", 4, 4),
            p("m080_sign_port_transit_2x1", 2, 5),
            p("af_win_breeze", 1, 6),
            p("af_win_breeze", 4, 6),
            p("af_awning_yellow_2x1", 1, 7),
            p("af_awning_red_2x1", 6, 7),
            p("gl_door_loading_2x1", 1, 8),
            p("m080_prop_cargo_bay_2x1", 3, 8),
            p("af_door_shutter_2x1", 6, 8),
        ],
    })

    # 20. Grand African maritime trade terminal (15x11)
    buildings.append({
        "id": "m080_grand_maritime_terminal",
        "nameKo": "그랜드 아프리카 해양 무역 터미널",
        "nameEn": "Grand African Maritime Trade Terminal",
        "category": "landmark",
        "style": "af-grand-maritime-terminal",
        "interior": "grand_maritime_terminal",
        "width": 15,
        "height": 11,
        "doorEvents": [
            {"x": 1, "y": 10, "w": 2, "h": 1},
            {"x": 7, "y": 10, "w": 2, "h": 1},
            {"x": 12, "y": 10, "w": 2, "h": 1},
        ],
        "tags": ["해양무역터미널", "국제항만", "그랜드터미널", "아프리카항구", "랜드마크", "수출입허브", "grand-maritime", "trade-terminal", "international-port", "landmark"],
        "stamps": [
            # Central monumental white-and-glass maritime trade concourse (5..11, deck y=0..2 = 3 rows)
            deck("af_deck_white", 5, 0, 6, 3),
            *wall_rows("gl_wall_civic_white", 5, 3, 6, 6, ground_row=False),
            *wall_rows("af_wall_glass", 5, 6, 11, 6, ground_row=True),
            # Left stepped heavy container-crane quay wing (0..5, deck y=2..4 = 3 rows)
            deck("gl_deck_steel", 0, 2, 5, 3),
            *wall_rows("gl_wall_industrial", 0, 5, 11, 5, ground_row=True),
            # Right stepped bulk-export & customs pier wing (11..15, deck y=2..4 = 3 rows)
            deck("gl_deck_steel", 11, 2, 4, 3),
            *wall_rows("af_wall_conc", 11, 5, 11, 4, ground_row=True),
            # Monumental rooftop crown: centered white cupola dome, twin cranes, silo & comms
            p("af_prop_dome_2x2", 7, 0),
            p("af_prop_sat_dish", 6, 1),
            p("af_prop_antenna", 9, 1),
            p("m080_prop_port_gantry_2x2", 1, 2),
            p("af_prop_hvac", 3, 3),
            p("m080_prop_port_gantry_2x2", 12, 2),
            # Multi-tier maritime facade fenestration & bold port authority signage
            *[p("gl_win_arched", x, 4) for x in (6, 9)],
            p("m080_sign_port_transit_2x1", 7, 5),
            p("gl_win_factory_2x1", 1, 6),
            *[p("gl_win_ribbon", x, 7) for x in (6, 7, 8, 9)],
            p("gl_win_factory_2x1", 12, 6),
            p("af_win_louver", 1, 8),
            p("af_win_louver", 3, 8),
            p("af_win_louver", 12, 8),
            p("af_win_louver", 13, 8),
            # Shaded maritime canopies, export cargo bays & triple portals
            p("gl_awning_blue_2x1", 1, 9),
            p("af_awning_yellow_2x1", 5, 9),
            p("gl_awning_teal_2x1", 7, 9),
            p("af_awning_yellow_2x1", 9, 9),
            p("gl_awning_blue_2x1", 12, 9),
            p("gl_door_loading_2x1", 1, 10),
            p("m080_prop_cargo_bay_2x1", 5, 10),
            p("m080_door_transit_arch_2x1", 7, 10),
            p("m080_prop_cargo_bay_2x1", 9, 10),
            p("gl_door_loading_2x1", 12, 10),
        ],
    })

    return buildings


def main() -> None:
    saved_parts = build_bespoke_parts()
    print(f"[{PACK_ID}] Generated {len(saved_parts)} bespoke parts -> {PARTS_DIR.relative_to(REPO)}")
    buildings = build_specs()
    build_modern_pack(PACK_ID, PACK_CODE, REGION, PACK_TITLE, buildings)


if __name__ == "__main__":
    main()
