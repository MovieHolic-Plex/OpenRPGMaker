"""Pack `m060_sea_harbor_stilt` — 동남아 항구·수산시장·고상가옥 20종 (Global Modern 2,000).

Generates 6 bespoke 16px Southeast Asian harbor & stilt modular parts (`m060_*`) into:
  tiledata/modern-city/global2000/packs/m060_sea_harbor_stilt/parts/
and compiles 20 distinct Mekong / Jakarta / Manila harbor fish markets, timber
stilt houses, coastal cooperatives, ferry offices & tropical port warehouses via
`build_modern_pack(...)` into:
  tiledata/modern-city/global2000/packs/m060_sea_harbor_stilt/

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

PACK_ID = "m060_sea_harbor_stilt"
PACK_CODE = "m060"
REGION = "sea"
PACK_TITLE = "동남아 항구·수산시장·고상가옥 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# 6 Bespoke Southeast Asian Harbor & Stilt Parts (`m060_*`)
# ---------------------------------------------------------------------------

def make_m060_door_stilt_gangway_2x1() -> Image.Image:
    """32x16 Mekong/Manila raised timber stilt-house doorway with plank gangway steps."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    wd_out = rc("wood", 1)
    wd_dk = rc("wood", 2)
    wd_md = rc("wood", 4)
    wd_hi = rc("wood", 5)
    cd_lo = rc("cedar", 2)
    cd_md = rc("cedar", 4)
    cd_hi = rc("cedar", 5)
    st_md = rc("straw", 3)
    st_hi = rc("straw", 4)
    or_md = rc("orange", 3)
    or_hi = rc("orange", 4)
    yl_hi = rc("yellow", 4)
    cr_hi = rc("cream", 5)

    # Heavy overhanging teak lintel beam (x=1..31, y=0..3)
    _fill(im, 1, 0, 31, 3, wd_out)
    _fill(im, 2, 0, 30, 1, cd_hi)
    _fill(im, 2, 1, 30, 2, cd_md)
    _fill(im, 2, 2, 30, 3, wd_dk)

    # Recessed open timber doorway with folded louver shutters & warm interior glow
    _fill(im, 3, 3, 29, 12, wd_out)
    # Left & right open louvered wooden shutters (x=4..8, x=24..28)
    for sx0 in (4, 24):
        _fill(im, sx0, 3, sx0 + 4, 11, wd_md)
        _fill(im, sx0, 3, sx0 + 1, 11, cd_hi)
        for sy in (4, 6, 8, 10):
            _fill(im, sx0 + 1, sy, sx0 + 3, sy + 1, wd_dk)
    # Warm lantern-lit stilt interior cavity (x=9..23, y=3..11)
    _fill(im, 9, 3, 23, 5, wd_dk)
    _fill(im, 9, 5, 23, 7, cd_lo)
    _fill(im, 9, 7, 23, 9, or_md)
    _fill(im, 10, 8, 22, 11, or_hi)
    _fill(im, 12, 9, 20, 11, yl_hi)
    # Tiny warm hanging oil/LED lamp inside entry
    _fill(im, 15, 4, 17, 6, cr_hi)
    _set(im, 15, 3, wd_md)

    # Raised wooden threshold & 3 descending plank gangway steps flush to y=15
    _fill(im, 2, 11, 30, 16, wd_out)
    _fill(im, 5, 11, 27, 12, cd_hi)
    _fill(im, 5, 12, 27, 13, wd_md)
    _fill(im, 4, 13, 28, 14, cd_md)
    _fill(im, 4, 14, 28, 15, wd_dk)
    _fill(im, 3, 15, 29, 16, cd_md)
    for px in range(7, 26, 4):
        _set(im, px, 11, wd_dk)
        _set(im, px, 13, wd_dk)
        _set(im, px, 15, wd_out)

    # Flanking hardwood stilt handrail posts with coiled hemp rope mooring
    for px0 in (2, 27):
        _fill(im, px0, 6, px0 + 3, 16, wd_out)
        _fill(im, px0 + 1, 6, px0 + 2, 15, cd_hi)
        _set(im, px0 + 1, 6, st_hi)
        _fill(im, px0, 9, px0 + 3, 11, st_md)
        _set(im, px0 + 1, 9, st_hi)
        _set(im, px0 + 2, 14, wd_hi)
    return im


def make_m060_prop_stilt_pilings_2x1() -> Image.Image:
    """32x16 Mekong/Jakarta timber stilt piling undercroft bay with X-bracing & bamboo rail."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    wd_out = rc("wood", 1)
    wd_dk = rc("wood", 2)
    wd_md = rc("wood", 4)
    cd_md = rc("cedar", 4)
    cd_hi = rc("cedar", 5)
    tl_dk = rc("tile", 1)
    as_dk = rc("asphalt", 1)
    ms_dk = rc("moss", 1)
    ms_md = rc("moss", 2)
    st_md = rc("straw", 3)
    st_hi = rc("straw", 4)
    cr_md = rc("cream", 4)

    # Solid shaded undercroft backing (x=0..32, y=0..16) — reads as recessed timber piling bay
    _fill(im, 0, 0, 32, 16, wd_out)
    # Upper floor-joist timber sill beam (y=0..3)
    _fill(im, 0, 0, 32, 1, cd_hi)
    _fill(im, 0, 1, 32, 2, cd_md)
    _fill(im, 0, 2, 32, 3, wd_dk)
    for jx in range(2, 31, 4):
        _set(im, jx, 1, wd_dk)
        _set(im, jx, 2, wd_out)

    # Deep river-shaded hollow cavity behind pilings (y=3..15)
    _fill(im, 1, 3, 31, 11, wd_out)
    _fill(im, 1, 11, 31, 14, as_dk)
    _fill(im, 1, 14, 31, 16, tl_dk)

    # Diagonal X-brace timber struts between pilings (left bay x=6..14, right bay x=18..26)
    for bx0 in (6, 18):
        for i in range(8):
            _set(im, bx0 + i, 4 + i, cd_md)
            if 4 + i + 1 < 13:
                _set(im, bx0 + i, 5 + i, wd_dk)
            _set(im, bx0 + 7 - i, 4 + i, wd_md)
            if 4 + i + 1 < 13:
                _set(im, bx0 + 7 - i, 5 + i, wd_dk)

    # Horizontal bamboo cross-fender rail (y=9..11)
    _fill(im, 1, 9, 31, 11, wd_dk)
    _fill(im, 1, 9, 31, 10, st_hi)
    _fill(im, 1, 10, 31, 11, st_md)

    # Three sturdy vertical hardwood stilt pilings (x=2..6, x=14..18, x=26..30)
    for px0 in (2, 14, 26):
        _fill(im, px0, 2, px0 + 4, 16, wd_out)
        _fill(im, px0 + 1, 2, px0 + 2, 14, cd_hi)
        _fill(im, px0 + 2, 2, px0 + 3, 14, wd_md)
        # Rope lashing where bamboo fender meets piling
        _fill(im, px0, 9, px0 + 4, 11, cr_md)
        _set(im, px0 + 2, 10, st_md)
        # Tide-line moss/damp base ring near water/pier edge (y=13..16)
        _fill(im, px0 + 1, 13, px0 + 3, 15, ms_md)
        _fill(im, px0 + 1, 15, px0 + 3, 16, ms_dk)
    return im


def make_m060_prop_fish_crate_stall_2x1() -> Image.Image:
    """32x16 waterfront fish-market ice-bed stall, seafood crates & hanging market bulbs."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    wd_out = rc("wood", 1)
    wd_dk = rc("wood", 2)
    wd_md = rc("wood", 4)
    cd_md = rc("cedar", 4)
    cd_hi = rc("cedar", 5)
    st_out = rc("steel", 1)
    st_md = rc("steel", 4)
    st_hi = rc("steel", 6)
    cw_hi = rc("coolwhite", 5)
    gl_hi = rc("glass", 5)
    gl_lt = rc("glass", 6)
    rd_md = rc("red", 3)
    rd_hi = rc("red", 4)
    or_hi = rc("orange", 4)
    bl_dk = rc("blue", 2)
    bl_md = rc("blue", 4)
    bl_hi = rc("blue", 5)
    yl_hi = rc("yellow", 5)
    cr_hi = rc("cream", 6)
    sw_md = rc("straw", 3)
    sw_hi = rc("straw", 5)

    # Overhead slim bamboo/timber market light bar + side support posts (y=1..15)
    _fill(im, 2, 1, 30, 3, wd_out)
    _fill(im, 3, 1, 29, 2, cd_hi)
    _fill(im, 2, 2, 4, 16, wd_out)
    _fill(im, 3, 2, 4, 15, cd_md)
    _fill(im, 28, 2, 30, 16, wd_out)
    _fill(im, 28, 2, 29, 15, cd_md)
    # Three warm hanging market bulbs under bar
    for bx in (7, 15, 23):
        _set(im, bx, 2, wd_dk)
        _set(im, bx, 3, yl_hi)
        _set(im, bx + 1, 3, cr_hi)
        _set(im, bx, 4, or_hi)

    # Left galvanized crushed-ice seafood tray (x=4..20, y=6..13)
    _fill(im, 4, 6, 20, 13, st_out)
    _fill(im, 5, 7, 19, 12, cw_hi)
    _fill(im, 5, 7, 19, 8, gl_lt)
    _fill(im, 5, 11, 19, 12, gl_hi)
    # Crisp rows of fresh silver mackerel, red snapper & prawns on ice
    _fill(im, 6, 8, 9, 9, st_md)
    _set(im, 7, 8, st_hi)
    _fill(im, 10, 8, 13, 9, rd_hi)
    _set(im, 11, 8, or_hi)
    _fill(im, 14, 8, 18, 9, bl_md)
    _set(im, 15, 8, bl_hi)
    _fill(im, 6, 10, 10, 11, rd_md)
    _set(im, 8, 10, rd_hi)
    _fill(im, 12, 10, 15, 11, st_md)
    _set(im, 13, 10, st_hi)
    _fill(im, 16, 10, 18, 11, or_hi)

    # Right blue plastic harbor seafood crate + woven bamboo spice/fish basket (x=20..28)
    _fill(im, 20, 7, 25, 14, bl_dk)
    _fill(im, 21, 8, 24, 13, bl_md)
    _fill(im, 21, 7, 24, 9, or_hi)
    _set(im, 22, 8, rd_hi)
    _set(im, 21, 10, bl_hi)
    _set(im, 23, 11, bl_dk)

    _fill(im, 24, 8, 28, 14, wd_out)
    _fill(im, 25, 9, 27, 13, sw_md)
    _fill(im, 25, 8, 27, 10, sw_hi)
    _set(im, 26, 9, rd_hi)

    # Grounded wooden market counter apron & trestle base flush on y=15
    _fill(im, 2, 12, 30, 16, wd_out)
    _fill(im, 4, 13, 28, 15, wd_md)
    _fill(im, 4, 13, 28, 14, cd_md)
    for tx in (6, 12, 18, 24):
        _fill(im, tx, 13, tx + 1, 16, wd_dk)
    return im


def make_m060_prop_vent_monitor_2x1() -> Image.Image:
    """32x16 tropical corrugated-tin industrial ridge ventilator monitor with louver slats."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("steel", 1)
    st_lo = rc("steel", 2)
    st_md = rc("steel", 4)
    st_hi = rc("steel", 5)
    st_top = rc("steel", 6)
    tl_dk = rc("tile", 1)
    tl_md = rc("tile", 3)
    cw_hi = rc("coolwhite", 5)

    # Grounded roof flashing skirt (x=1..31, y=12..16)
    _fill(im, 1, 12, 31, 16, st_out)
    _fill(im, 2, 12, 30, 14, st_md)
    _fill(im, 2, 14, 30, 15, st_lo)

    # Raised louvered heat-exhaust monitor housing (x=3..29, y=6..13)
    _fill(im, 3, 6, 29, 13, st_out)
    _fill(im, 4, 7, 28, 12, st_md)
    # Dark slatted ventilation louvers across center
    for ly in (7, 9, 11):
        _fill(im, 5, ly, 27, ly + 1, tl_dk)
    for ly in (8, 10):
        _fill(im, 5, ly, 27, ly + 1, st_hi)
    # Vertical steel louver mullions
    for mx in (9, 15, 21):
        _fill(im, mx, 7, mx + 2, 12, st_out)
        _set(im, mx, 7, st_hi)
        _set(im, mx, 9, st_hi)

    # Overhanging corrugated galvanized tin monitor cap roof (x=1..31, y=2..7)
    _fill(im, 1, 2, 31, 7, st_out)
    _fill(im, 2, 2, 30, 3, st_top)
    for rx in range(2, 30):
        col = st_hi if rx % 2 == 0 else tl_md
        _fill(im, rx, 3, rx + 1, 6, col)
    _fill(im, 2, 6, 30, 7, st_lo)

    # Twin whirlybird turbine vent caps on top crest (connected to y=2)
    for tx in (6, 22):
        _fill(im, tx, 0, tx + 4, 3, st_out)
        _fill(im, tx + 1, 0, tx + 3, 2, cw_hi)
        _set(im, tx + 2, 1, st_md)
    return im


def make_m060_prop_harbor_crane_2x2() -> Image.Image:
    """32x32 tropical port cargo derrick crane & teal winch cabin grounded on roof pad."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    st_out = rc("steel", 1)
    st_lo = rc("steel", 2)
    st_md = rc("steel", 4)
    st_hi = rc("steel", 5)
    st_top = rc("steel", 6)
    co_out = rc("concrete", 0)
    co_lo = rc("concrete", 2)
    co_md = rc("concrete", 4)
    co_hi = rc("concrete", 5)
    te_out = rc("teal", 0)
    te_dk = rc("teal", 2)
    te_md = rc("teal", 3)
    te_hi = rc("teal", 4)
    gl_dk = rc("glass", 2)
    gl_hi = rc("glass", 5)
    gl_lt = rc("glass", 6)
    or_dk = rc("orange", 2)
    or_md = rc("orange", 3)
    or_hi = rc("orange", 4)
    yl_md = rc("yellow", 4)
    yl_hi = rc("yellow", 5)
    wd_out = rc("wood", 1)
    wd_md = rc("wood", 4)
    cd_hi = rc("cedar", 5)

    # Heavy grounded concrete rooftop pad (x=1..31, y=26..32)
    _fill(im, 1, 27, 31, 32, co_out)
    _fill(im, 2, 26, 30, 31, co_md)
    _fill(im, 2, 26, 30, 28, co_hi)
    _fill(im, 2, 30, 30, 31, co_lo)

    # Left teal-painted winch & operator cabin (x=2..14, y=14..28)
    _fill(im, 2, 14, 14, 28, te_out)
    _fill(im, 3, 15, 13, 27, te_md)
    _fill(im, 3, 15, 6, 27, te_hi)
    _fill(im, 11, 16, 13, 27, te_dk)
    # Cabin steel roof cap
    _fill(im, 2, 13, 14, 16, st_out)
    _fill(im, 3, 14, 13, 15, st_hi)
    # Glazed operator lookout window
    _fill(im, 4, 17, 11, 22, st_out)
    _fill(im, 5, 18, 10, 21, gl_hi)
    _fill(im, 5, 18, 8, 19, gl_lt)
    _fill(im, 5, 20, 10, 21, gl_dk)
    # Lower steel winch drum & louver grill
    _fill(im, 4, 23, 12, 26, st_lo)
    _fill(im, 5, 24, 11, 25, or_md)

    # Center-right steel crane pedestal & yellow/orange mast (x=15..22, y=7..28)
    _fill(im, 15, 19, 23, 28, st_out)
    _fill(im, 16, 20, 22, 27, st_md)
    _fill(im, 16, 20, 18, 27, st_hi)
    _fill(im, 16, 23, 22, 25, yl_md)
    # Vertical truss mast (x=16..21, y=5..20)
    _fill(im, 16, 5, 21, 20, st_out)
    _fill(im, 17, 6, 20, 19, or_md)
    _fill(im, 17, 6, 18, 19, yl_hi)
    for my in (8, 11, 14, 17):
        _fill(im, 17, my, 20, my + 1, st_out)
        _set(im, 18, my + 1, yl_md)

    # Overhead angled/horizontal harbor cargo jib boom (x=10..31, y=2..7)
    _fill(im, 10, 2, 31, 6, st_out)
    _fill(im, 11, 3, 30, 4, yl_hi)
    _fill(im, 11, 4, 30, 5, or_hi)
    for jx in range(12, 30, 3):
        _set(im, jx, 4, or_dk)
    # Diagonal jib stay cable connecting cabin roof & mast apex to boom tip
    for i in range(6):
        _set(im, 12 + i, 13 - i, st_lo)
        _set(im, 13 + i, 13 - i, st_top)
    _fill(im, 17, 1, 21, 3, st_out)
    _fill(im, 18, 1, 20, 2, st_top)

    # Pulley trolley + vertical hoist cable connected into a grounded wooden cargo crate
    _fill(im, 25, 5, 29, 9, st_out)
    _fill(im, 26, 6, 28, 8, yl_md)
    _fill(im, 26, 9, 28, 21, st_out)
    _fill(im, 26, 9, 27, 20, st_hi)
    # Wooden port cargo crate grounded onto concrete pad (x=22..30, y=20..28)
    _fill(im, 22, 20, 30, 28, wd_out)
    _fill(im, 23, 21, 29, 27, wd_md)
    _fill(im, 23, 21, 29, 22, cd_hi)
    _fill(im, 23, 24, 29, 25, wd_out)
    _fill(im, 25, 21, 27, 27, cd_hi)
    return im


def make_m060_prop_beacon_tower_2x2() -> Image.Image:
    """32x32 coastal port lighthouse lantern cupola / maritime red-white beacon watch turret."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    st_out = rc("steel", 1)
    st_lo = rc("steel", 2)
    st_md = rc("steel", 4)
    st_hi = rc("steel", 5)
    st_top = rc("steel", 6)
    co_out = rc("concrete", 0)
    co_lo = rc("concrete", 2)
    co_md = rc("concrete", 4)
    co_hi = rc("concrete", 5)
    rd_dk = rc("red", 1)
    rd_md = rc("red", 3)
    rd_hi = rc("red", 4)
    rd_lt = rc("red", 5)
    wh_lo = rc("white", 3)
    wh_md = rc("white", 5)
    wh_hi = rc("white", 6)
    gl_dk = rc("glass", 2)
    gl_hi = rc("glass", 5)
    yl_md = rc("yellow", 4)
    yl_hi = rc("yellow", 5)
    cr_hi = rc("cream", 6)
    or_hi = rc("orange", 4)

    # Grounded heavy coastal concrete turret base (x=3..29, y=24..32)
    _fill(im, 3, 25, 29, 32, co_out)
    _fill(im, 4, 24, 28, 31, co_md)
    _fill(im, 4, 24, 28, 26, co_hi)
    _fill(im, 4, 30, 28, 31, co_lo)
    # Small steel service hatch on pedestal
    _fill(im, 13, 26, 19, 31, st_out)
    _fill(im, 14, 27, 18, 30, st_md)
    _set(im, 17, 28, yl_md)

    # Maritime red-and-white banded cylindrical lighthouse drum (x=8..24, y=13..25)
    _fill(im, 8, 13, 24, 25, st_out)
    for y in range(13, 25):
        is_red = y in (13, 14, 15, 20, 21, 22)
        for x in range(9, 23):
            if is_red:
                if x <= 11:
                    col = rd_lt
                elif x <= 15:
                    col = rd_hi
                elif x <= 19:
                    col = rd_md
                else:
                    col = rd_dk
            else:
                if x <= 12:
                    col = wh_hi
                elif x <= 18:
                    col = wh_md
                else:
                    col = wh_lo
            _set(im, x, y, col)
    # Crisp round nautical porthole on middle white band
    _fill(im, 14, 16, 18, 20, st_out)
    _fill(im, 15, 17, 17, 19, gl_hi)
    _set(im, 15, 17, cr_hi)

    # Projecting observation gallery catwalk & iron railing (x=5..27, y=10..14)
    _fill(im, 5, 10, 27, 14, st_out)
    _fill(im, 6, 12, 26, 13, st_hi)
    for rx in range(6, 26, 2):
        _set(im, rx, 11, wh_md)
        _set(im, rx + 1, 11, gl_dk)

    # Glazed 360-degree lantern room with glowing Fresnel beacon (x=9..23, y=5..11)
    _fill(im, 9, 5, 23, 11, st_out)
    _fill(im, 10, 6, 22, 10, gl_hi)
    _fill(im, 12, 6, 20, 10, yl_md)
    _fill(im, 13, 6, 19, 9, yl_hi)
    _fill(im, 15, 7, 17, 9, cr_hi)
    _set(im, 14, 9, or_hi)
    _set(im, 17, 9, or_hi)
    # Lantern glazing mullions
    _fill(im, 12, 6, 13, 10, st_lo)
    _fill(im, 19, 6, 20, 10, st_lo)

    # Domed crimson lantern roof cupola & grounded mast finial (x=8..24, y=0..6)
    _fill(im, 8, 4, 24, 6, st_out)
    _fill(im, 9, 4, 23, 5, rd_hi)
    _fill(im, 10, 2, 22, 4, st_out)
    _fill(im, 11, 3, 21, 4, rd_hi)
    _fill(im, 11, 3, 15, 4, rd_lt)
    _fill(im, 13, 1, 19, 3, rd_md)
    _fill(im, 14, 2, 16, 3, rd_lt)
    # Short steel radar/lightning finial grounded into dome
    _fill(im, 15, 0, 17, 2, st_top)
    _set(im, 16, 0, st_md)
    return im


def build_bespoke_parts() -> list[Path]:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    builders = {
        "m060_door_stilt_gangway_2x1": make_m060_door_stilt_gangway_2x1,
        "m060_prop_stilt_pilings_2x1": make_m060_prop_stilt_pilings_2x1,
        "m060_prop_fish_crate_stall_2x1": make_m060_prop_fish_crate_stall_2x1,
        "m060_prop_vent_monitor_2x1": make_m060_prop_vent_monitor_2x1,
        "m060_prop_harbor_crane_2x2": make_m060_prop_harbor_crane_2x2,
        "m060_prop_beacon_tower_2x2": make_m060_prop_beacon_tower_2x2,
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
# 20 Distinct Southeast Asian Harbor, Fish Market, Stilt & Port Buildings
# ---------------------------------------------------------------------------

def build_specs() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Waterfront tin-roof fish market hall (12x7)
    buildings.append({
        "id": "m060_waterfront_fish_market",
        "nameKo": "부두 함석 수산시장 홀",
        "nameEn": "Waterfront Tin-Roof Fish Market Hall",
        "category": "market",
        "style": "sea-harbor-market",
        "interior": "fish_market",
        "width": 12,
        "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 2, "h": 1},
            {"x": 5, "y": 6, "w": 2, "h": 1},
        ],
        "tags": ["수산시장", "어시장", "부두시장", "함석지붕", "자카르타", "마닐라", "fish-market", "harbor", "tin-roof", "seafood"],
        "stamps": [
            # Main blue-tin fish auction hall (0..8, roof y=0..2 = 3 rows)
            *sloped_roof("sea_roof_tin_blue", 0, 0, 8, 3),
            *wall_rows("sea_wall_conc", 0, 3, 7, 8, ground_row=True),
            # Right stepped red-tin ice & wholesale bay (8..12, roof y=1..2 = 2 rows)
            *sloped_roof("sea_roof_tin_red", 8, 1, 4, 2),
            *wall_rows("sea_wall_teal", 8, 3, 7, 4, ground_row=True),
            # Grounded roof vent monitors & water tank on solid roof cells
            p("m060_prop_vent_monitor_2x1", 2, 1),
            p("m060_prop_vent_monitor_2x1", 5, 1),
            p("sea_prop_water_tank", 9, 2),
            # Facade clerestory glazing, signage, tarps & ice seafood stalls
            p("sea_sign_market_2x1", 3, 3),
            p("gl_win_factory_2x1", 1, 4),
            p("gl_win_factory_2x1", 5, 4),
            p("sea_win_breeze", 9, 4),
            p("sea_win_breeze", 10, 4),
            p("sea_awning_tarp_blue_2x1", 1, 5),
            p("sea_awning_tarp_orange_2x1", 5, 5),
            p("sea_awning_tarp_blue_2x1", 9, 5),
            p("sea_door_shutter_2x1", 1, 6),
            p("m060_prop_fish_crate_stall_2x1", 3, 6),
            p("sea_door_shutter_2x1", 5, 6),
            p("m060_prop_fish_crate_stall_2x1", 9, 6),
        ],
    })

    # 2. Mekong timber stilt village house (6x6)
    buildings.append({
        "id": "m060_mekong_stilt_house",
        "nameKo": "메콩 목조 고상가옥",
        "nameEn": "Mekong Timber Stilt Village House",
        "category": "residential",
        "style": "sea-mekong-stilt",
        "interior": "stilt_house",
        "width": 6,
        "height": 6,
        "doorEvents": [{"x": 2, "y": 5, "w": 2, "h": 1}],
        "tags": ["고상가옥", "메콩", "수상가옥", "목조주택", "초가지붕", "mekong", "stilt-house", "village", "thatch", "timber"],
        "stamps": [
            # Woven thatch sloped roof (0..6, roof y=0..2 = 3 rows)
            *sloped_roof("sea_roof_thatch", 0, 0, 6, 3),
            *wall_rows("sea_wall_teak", 0, 3, 6, 6, ground_row=True),
            # Grounded satellite dish on solid thatch slope
            p("sea_prop_sat_dish", 4, 1),
            # Raised living deck louvers, balcony & shaded blue tarp
            p("sea_win_louver", 1, 3),
            p("sea_win_balc", 2, 3),
            p("sea_win_balc", 3, 3),
            p("sea_win_louver", 4, 3),
            p("sea_awning_tarp_blue_2x1", 2, 4),
            # Hardwood stilt piling undercroft flanking central gangway entrance
            p("m060_prop_stilt_pilings_2x1", 0, 5),
            p("m060_door_stilt_gangway_2x1", 2, 5),
            p("m060_prop_stilt_pilings_2x1", 4, 5),
        ],
    })

    # 3. Riverside boat-repair workshop (9x6)
    buildings.append({
        "id": "m060_riverside_boat_workshop",
        "nameKo": "강변 목선 수리 공방",
        "nameEn": "Riverside Boat-Repair Workshop",
        "category": "industrial",
        "style": "sea-mekong-stilt",
        "interior": "boat_workshop",
        "width": 9,
        "height": 6,
        "doorEvents": [
            {"x": 1, "y": 5, "w": 2, "h": 1},
            {"x": 6, "y": 5, "w": 2, "h": 1},
        ],
        "tags": ["조선소", "목선수리", "보트공방", "강변공방", "메콩", "boat-repair", "shipwright", "riverside", "workshop", "timber"],
        "stamps": [
            # Left red-tin boat slip shed (0..6, roof y=0..1 = 2 rows)
            *sloped_roof("sea_roof_tin_red", 0, 0, 6, 2),
            *wall_rows("sea_wall_teak", 0, 2, 6, 6, ground_row=True),
            # Right woven-thatch carpentry & rigging annex (6..9, roof y=1..2 = 2 rows)
            *sloped_roof("sea_roof_thatch", 6, 1, 3, 2),
            *wall_rows("sea_wall_teak", 6, 3, 6, 3, ground_row=True),
            # Grounded ridge heat-vent monitor on red-tin roof
            p("m060_prop_vent_monitor_2x1", 2, 1),
            # Workshop windows, signage, orange tarp & dual river-access bays
            p("sea_sign_market_2x1", 3, 2),
            p("gl_win_factory_2x1", 1, 3),
            p("gl_win_factory_2x1", 3, 3),
            p("sea_win_louver", 7, 3),
            p("sea_awning_tarp_orange_2x1", 1, 4),
            p("gl_door_loading_2x1", 1, 5),
            p("m060_prop_stilt_pilings_2x1", 3, 5),
            p("m060_door_stilt_gangway_2x1", 6, 5),
        ],
    })

    # 4. Port cargo customs warehouse (11x8)
    buildings.append({
        "id": "m060_port_customs_warehouse",
        "nameKo": "항만 화물 세관 창고",
        "nameEn": "Port Cargo Customs Warehouse",
        "category": "industrial",
        "style": "sea-port-industrial",
        "interior": "customs_warehouse",
        "width": 11,
        "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 4, "y": 7, "w": 2, "h": 1},
            {"x": 8, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["세관창고", "화물창고", "항만물류", "보세창고", "자카르타항", "customs", "cargo-warehouse", "port", "freight", "crane"],
        "stamps": [
            # Left corrugated-metal cargo bay (0..7, roof y=0..2 = 3 rows)
            deck("sea_deck_metal", 0, 0, 7, 3),
            *wall_rows("gl_wall_industrial", 0, 3, 8, 7, ground_row=True),
            # Right customs inspection concrete wing (7..11, roof y=1..2 = 2 rows)
            deck("sea_deck_conc", 7, 1, 4, 2),
            *wall_rows("sea_wall_conc", 7, 3, 8, 4, ground_row=True),
            # Rooftop harbor derrick crane, ridge monitor, AC & dish
            p("m060_prop_harbor_crane_2x2", 1, 0),
            p("m060_prop_vent_monitor_2x1", 4, 1),
            p("sea_prop_ac_unit", 8, 1),
            p("sea_prop_sat_dish", 9, 1),
            # High industrial windows, civic customs sign & dual freight bays
            p("gl_win_factory_2x1", 1, 4),
            p("gl_win_factory_2x1", 4, 4),
            p("sea_win_casement_lit", 8, 4),
            p("sea_win_casement_lit", 9, 4),
            p("gl_sign_civic_2x1", 8, 5),
            p("gl_awning_blue_2x1", 1, 6),
            p("gl_door_loading_2x1", 1, 7),
            p("gl_door_loading_2x1", 4, 7),
            p("gl_door_civic_2x1", 8, 7),
        ],
    })

    # 5. Spice & coffee bean processing depot (10x7)
    buildings.append({
        "id": "m060_spice_coffee_depot",
        "nameKo": "향신료·원두 가공 창고",
        "nameEn": "Spice & Coffee Bean Processing Depot",
        "category": "industrial",
        "style": "sea-colonial-depot",
        "interior": "spice_depot",
        "width": 10,
        "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 2, "h": 1},
            {"x": 7, "y": 6, "w": 2, "h": 1},
        ],
        "tags": ["향신료", "커피원두", "가공창고", "무역창고", "열대농산", "spice-depot", "coffee-bean", "roastery", "processing", "warehouse"],
        "stamps": [
            # Left terracotta-roofed colonial spice storehouse (0..6, roof y=0..2 = 3 rows)
            *sloped_roof("sea_roof_terra", 0, 0, 6, 3),
            *wall_rows("sea_wall_yellow", 0, 3, 7, 6, ground_row=True),
            # Right concrete bean-drying deck & teak packing wing (6..10, roof y=1..2 = 2 rows)
            deck("sea_deck_conc", 6, 1, 4, 2),
            *wall_rows("sea_wall_teak", 6, 3, 7, 4, ground_row=True),
            # Grounded roof vent monitor & solar drying array
            p("m060_prop_vent_monitor_2x1", 2, 1),
            p("sea_prop_solar_2x1", 7, 1),
            # Breeze-blocks, louvered vents, market crates & teak doors
            p("sea_sign_market_2x1", 2, 3),
            p("sea_win_breeze", 1, 4),
            p("sea_win_breeze", 2, 4),
            p("sea_win_louver", 4, 4),
            p("sea_win_louver", 7, 4),
            p("sea_win_louver", 8, 4),
            p("sea_awning_striped_2x1", 1, 5),
            p("sea_awning_tarp_orange_2x1", 7, 5),
            p("sea_door_teak_2x1", 1, 6),
            p("m060_prop_fish_crate_stall_2x1", 3, 6),
            p("sea_door_shutter_2x1", 7, 6),
        ],
    })

    # 6. Tropical ice-factory & cold storage (11x8)
    buildings.append({
        "id": "m060_tropical_ice_factory",
        "nameKo": "열대 제빙·냉동 창고",
        "nameEn": "Tropical Ice-Factory & Cold Storage",
        "category": "industrial",
        "style": "sea-port-industrial",
        "interior": "ice_factory",
        "width": 11,
        "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 8, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["제빙공장", "냉동창고", "수산냉장", "항구공장", "얼음공장", "ice-factory", "cold-storage", "harbor", "industrial", "cooling"],
        "stamps": [
            # Heavy metal-deck chiller hall over teal upper & concrete cold-storage base
            deck("sea_deck_metal", 0, 0, 11, 3),
            *wall_rows("sea_wall_teal", 0, 3, 5, 11, ground_row=False),
            *wall_rows("sea_wall_conc", 0, 5, 8, 11, ground_row=True),
            # Rooftop industrial cooling tower, vent monitor, AC & ice-block crane
            p("gl_prop_cooling_tower_2x2", 1, 0),
            p("m060_prop_vent_monitor_2x1", 4, 1),
            p("sea_prop_ac_unit", 6, 1),
            p("m060_prop_harbor_crane_2x2", 8, 0),
            # Upper breeze vents & factory glazing
            p("gl_win_factory_2x1", 1, 4),
            p("sea_win_breeze", 4, 4),
            p("sea_win_breeze", 5, 4),
            p("sea_win_breeze", 6, 4),
            p("gl_win_factory_2x1", 8, 4),
            # Lower dispatch sign, shaded ice-loading docks & crushed-ice stall
            p("sea_sign_market_2x1", 4, 5),
            p("gl_awning_teal_2x1", 1, 6),
            p("gl_awning_blue_2x1", 8, 6),
            p("gl_door_loading_2x1", 1, 7),
            p("m060_prop_fish_crate_stall_2x1", 4, 7),
            p("gl_door_loading_2x1", 8, 7),
        ],
    })

    # 7. Coastal fisherman's cooperative (9x7)
    buildings.append({
        "id": "m060_fishermans_cooperative",
        "nameKo": "연안 어업협동조합 회관",
        "nameEn": "Coastal Fisherman's Cooperative",
        "category": "civic",
        "style": "sea-harbor-civic",
        "interior": "fish_coop",
        "width": 9,
        "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 2, "h": 1},
            {"x": 6, "y": 6, "w": 2, "h": 1},
        ],
        "tags": ["어업협동조합", "수협", "어촌회관", "항구조합", "연안어업", "fishermans-coop", "cooperative", "coastal", "harbor", "civic"],
        "stamps": [
            # Blue-tin tropical civic hall over teal upper & concrete arcade base
            *sloped_roof("sea_roof_tin_blue", 0, 0, 9, 3),
            *wall_rows("sea_wall_teal", 0, 3, 5, 9, ground_row=False),
            *wall_rows("sea_wall_conc", 0, 5, 7, 9, ground_row=True),
            # Grounded roof vent, water tank & marine radio dish
            p("sea_prop_water_tank", 1, 1),
            p("m060_prop_vent_monitor_2x1", 3, 1),
            p("sea_prop_sat_dish", 6, 1),
            # Rhythmic arched upper gallery & shaded five-foot-way harbor portals
            p("sea_sign_market_2x1", 3, 3),
            p("sea_win_arched", 1, 4),
            p("sea_win_arched", 3, 4),
            p("sea_win_arched", 5, 4),
            p("sea_win_arched", 7, 4),
            p("sea_awning_tarp_blue_2x1", 1, 5),
            p("sea_awning_tarp_blue_2x1", 6, 5),
            p("sea_door_fivefoot_2x1", 1, 6),
            p("m060_prop_fish_crate_stall_2x1", 4, 6),
            p("sea_door_fivefoot_2x1", 6, 6),
        ],
    })

    # 8. Coral-port ferry ticket office (8x7)
    buildings.append({
        "id": "m060_coral_ferry_office",
        "nameKo": "산호항 페리 매표소",
        "nameEn": "Coral-Port Ferry Ticket Office",
        "category": "transit",
        "style": "sea-coastal-transit",
        "interior": "ferry_terminal",
        "width": 8,
        "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 2, "h": 1},
            {"x": 5, "y": 6, "w": 2, "h": 1},
        ],
        "tags": ["페리터미널", "여객선매표소", "선착장", "산호항", "도선장", "ferry", "ticket-office", "terminal", "coral-port", "transit"],
        "stamps": [
            # Left white beacon-watch ticket wing (0..4, roof y=0..1 = 2 rows)
            deck("sea_deck_conc", 0, 0, 4, 2),
            *wall_rows("gl_wall_civic_white", 0, 2, 7, 4, ground_row=True),
            # Right pastel-pink passenger waiting pavilion under blue tin (4..8, roof y=1..2 = 2 rows)
            *sloped_roof("sea_roof_tin_blue", 4, 1, 4, 2),
            *wall_rows("sea_wall_pink", 4, 3, 7, 4, ground_row=True),
            # Grounded maritime beacon cupola on flat watch deck
            p("m060_prop_beacon_tower_2x2", 1, 0),
            # Ticket booth glazing, vertical ferry sign, striped awning & boarding gates
            p("sea_win_arched", 1, 3),
            p("sea_win_arched", 2, 3),
            p("sea_sign_vert_1x2", 3, 3),
            p("gl_sign_civic_2x1", 1, 4),
            p("sea_win_casement_lit", 5, 4),
            p("sea_win_casement_lit", 6, 4),
            p("sea_awning_striped_2x1", 5, 5),
            p("gl_door_terminal_2x1", 1, 6),
            p("sea_prop_palm_planter_1x1", 3, 6),
            p("sea_door_glass_2x1", 5, 6),
        ],
    })

    # 9. Tin-roof rice-mill warehouse (10x8)
    buildings.append({
        "id": "m060_tin_rice_mill",
        "nameKo": "함석 지붕 정미소 창고",
        "nameEn": "Tin-Roof Rice-Mill Warehouse",
        "category": "industrial",
        "style": "sea-agro-industrial",
        "interior": "rice_mill",
        "width": 10,
        "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 4, "y": 7, "w": 2, "h": 1},
            {"x": 8, "y": 7, "w": 1, "h": 1},
        ],
        "tags": ["정미소", "쌀창고", "함석창고", "메콩델타", "곡물창고", "rice-mill", "grain-warehouse", "tin-roof", "mekong", "industrial"],
        "stamps": [
            # Left tall red-tin rice milling hall (0..7, roof y=0..2 = 3 rows)
            *sloped_roof("sea_roof_tin_red", 0, 0, 7, 3),
            *wall_rows("gl_wall_industrial", 0, 3, 6, 7, ground_row=False),
            *wall_rows("sea_wall_conc", 0, 6, 8, 7, ground_row=True),
            # Right stepped metal-deck hulling & bagging annex (7..10, roof y=2..3 = 2 rows)
            deck("sea_deck_metal", 7, 2, 3, 2),
            *wall_rows("sea_wall_conc", 7, 4, 8, 3, ground_row=True),
            # Twin ridge dust-vent monitors + roof water tank
            p("m060_prop_vent_monitor_2x1", 1, 1),
            p("m060_prop_vent_monitor_2x1", 4, 1),
            p("sea_prop_water_tank", 8, 2),
            # High mill clerestories, orange sack-loading tarp & triple doors
            p("gl_win_factory_2x1", 1, 4),
            p("gl_win_factory_2x1", 4, 4),
            p("sea_win_breeze", 8, 5),
            p("sea_awning_tarp_orange_2x1", 4, 6),
            p("gl_door_loading_2x1", 1, 7),
            p("sea_door_shutter_2x1", 4, 7),
            p("sea_prop_palm_planter_1x1", 7, 7),
            p("sea_door_wood_1x1", 8, 7),
        ],
    })

    # 10. Garment & textile workshop building (9x9)
    buildings.append({
        "id": "m060_garment_textile_workshop",
        "nameKo": "봉제·섬유 작업장 빌딩",
        "nameEn": "Garment & Textile Workshop Building",
        "category": "industrial",
        "style": "sea-urban-workshop",
        "interior": "textile_workshop",
        "width": 9,
        "height": 9,
        "doorEvents": [
            {"x": 3, "y": 8, "w": 2, "h": 1},
            {"x": 6, "y": 8, "w": 2, "h": 1},
        ],
        "tags": ["봉제공장", "섬유작업장", "의류공방", "동남아공장", "작업장", "garment", "textile", "workshop", "sewing-factory", "industrial"],
        "stamps": [
            # Multi-story tropical concrete-terrace workshop over yellow plaster & concrete base
            deck("sea_deck_conc", 0, 0, 9, 3),
            *wall_rows("sea_wall_yellow", 0, 3, 7, 9, ground_row=False),
            *wall_rows("sea_wall_conc", 0, 7, 9, 9, ground_row=True),
            # Grounded stair penthouse, water tank, vent monitor & rooftop solar
            p("sea_prop_penthouse_2x2", 1, 0),
            p("sea_prop_water_tank", 3, 1),
            p("m060_prop_vent_monitor_2x1", 4, 1),
            p("sea_prop_solar_2x1", 6, 1),
            # Rhythmic 2-tier workshop fenestration, AC units & vertical street sign
            p("gl_win_factory_2x1", 1, 4),
            p("sea_win_louver", 4, 4),
            p("gl_win_factory_2x1", 6, 4),
            p("sea_prop_ac_unit", 3, 5),
            p("sea_prop_ac_unit", 5, 5),
            p("sea_sign_vert_1x2", 8, 5),
            p("gl_win_factory_2x1", 1, 6),
            p("sea_win_breeze", 4, 6),
            p("gl_win_factory_2x1", 6, 6),
            p("sea_awning_tarp_blue_2x1", 1, 7),
            p("sea_sign_market_2x1", 3, 7),
            p("sea_awning_tarp_blue_2x1", 6, 7),
            p("sea_win_shop_2x1", 1, 8),
            p("sea_door_shutter_2x1", 3, 8),
            p("sea_door_glass_2x1", 6, 8),
        ],
    })

    # 11. Shipping-port logistics office (10x9)
    buildings.append({
        "id": "m060_shipping_logistics_office",
        "nameKo": "항만 해운 물류 오피스",
        "nameEn": "Shipping-Port Logistics Office",
        "category": "office",
        "style": "sea-port-office",
        "interior": "logistics_office",
        "width": 10,
        "height": 9,
        "doorEvents": [
            {"x": 2, "y": 8, "w": 2, "h": 1},
            {"x": 7, "y": 8, "w": 2, "h": 1},
        ],
        "tags": ["해운사", "물류오피스", "항만사무소", "선박물류", "포워딩", "shipping", "logistics", "port-office", "freight-office", "maritime"],
        "stamps": [
            # Left civic-white shipping headquarters (0..6, roof y=0..2 = 3 rows)
            deck("gl_deck_conc", 0, 0, 6, 3),
            *wall_rows("gl_wall_civic_white", 0, 3, 9, 6, ground_row=True),
            # Right stepped teal container-dispatch annex (6..10, roof y=2..3 = 2 rows)
            deck("sea_deck_metal", 6, 2, 4, 2),
            *wall_rows("sea_wall_teal", 6, 4, 9, 4, ground_row=True),
            # Penthouse, HVAC, comms dish & rooftop harbor crane on dispatch annex
            p("sea_prop_penthouse_2x2", 1, 0),
            p("gl_prop_hvac", 4, 0),
            p("sea_prop_sat_dish", 4, 1),
            p("m060_prop_harbor_crane_2x2", 7, 2),
            # Ribbon office windows, dispatch casements & twin entrances
            *[p("gl_win_ribbon", x, 4) for x in range(1, 5)],
            *[p("gl_win_ribbon", x, 6) for x in range(1, 5)],
            p("sea_win_casement_lit", 7, 5),
            p("sea_win_casement_lit", 8, 5),
            p("gl_sign_civic_2x1", 2, 7),
            p("gl_awning_teal_2x1", 7, 7),
            p("gl_door_civic_2x1", 2, 8),
            p("gl_door_loading_2x1", 7, 8),
        ],
    })

    # 12. Palm-oil & agro-produce depot (11x7)
    buildings.append({
        "id": "m060_palm_agro_depot",
        "nameKo": "팜유·농산물 집하 창고",
        "nameEn": "Palm-Oil & Agro-Produce Depot",
        "category": "industrial",
        "style": "sea-agro-industrial",
        "interior": "agro_depot",
        "width": 11,
        "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 2, "h": 1},
            {"x": 8, "y": 6, "w": 2, "h": 1},
        ],
        "tags": ["팜유창고", "농산물집하장", "열대물류", "플랜테이션", "집하창고", "palm-oil", "agro-produce", "depot", "warehouse", "tropical"],
        "stamps": [
            # Left terracotta-roofed agro-produce depot (0..7, roof y=0..2 = 3 rows)
            *sloped_roof("sea_roof_terra", 0, 0, 7, 3),
            *wall_rows("sea_wall_yellow", 0, 3, 7, 7, ground_row=True),
            # Right metal-deck palm-oil press & cooling wing (7..11, roof y=1..2 = 2 rows)
            deck("sea_deck_metal", 7, 1, 4, 2),
            *wall_rows("sea_wall_teak", 7, 3, 7, 4, ground_row=True),
            # Grounded ridge vent monitor & industrial cooling tower
            p("m060_prop_vent_monitor_2x1", 2, 1),
            p("gl_prop_cooling_tower_2x2", 8, 1),
            # Breeze vents, produce crates, orange tarps & loading docks
            p("sea_sign_market_2x1", 3, 3),
            p("sea_win_breeze", 1, 4),
            p("sea_win_breeze", 2, 4),
            p("sea_win_breeze", 5, 4),
            p("gl_win_factory_2x1", 8, 4),
            p("sea_awning_tarp_orange_2x1", 1, 5),
            p("sea_awning_tarp_orange_2x1", 8, 5),
            p("gl_door_loading_2x1", 1, 6),
            p("m060_prop_fish_crate_stall_2x1", 4, 6),
            p("sea_door_shutter_2x1", 8, 6),
        ],
    })

    # 13. Seaside dried-fish merchant house (7x7)
    buildings.append({
        "id": "m060_dried_fish_merchant",
        "nameKo": "해변 건어물 상인 가옥",
        "nameEn": "Seaside Dried-Fish Merchant House",
        "category": "commercial",
        "style": "sea-harbor-shophouse",
        "interior": "dried_fish_shop",
        "width": 7,
        "height": 7,
        "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}],
        "tags": ["건어물상", "해변상가", "상인가옥", "고상상점", "어촌상회", "dried-fish", "merchant-house", "seaside", "shophouse", "stilt"],
        "stamps": [
            # Terracotta barrel-tile roof over pink upper quarters & teak stilt shop base
            *sloped_roof("sea_roof_terra", 0, 0, 7, 3),
            *wall_rows("sea_wall_pink", 0, 3, 5, 7, ground_row=False),
            *wall_rows("sea_wall_teak", 0, 5, 7, 7, ground_row=True),
            # Grounded roof AC & water tank on terracotta slope
            p("sea_prop_ac_unit", 1, 1),
            p("sea_prop_water_tank", 5, 1),
            # Upper louvers & merchant balcony + lower gangway, fish stall & pilings
            p("sea_sign_market_2x1", 2, 3),
            p("sea_win_louver", 1, 4),
            p("sea_win_balc", 3, 4),
            p("sea_win_louver", 5, 4),
            p("sea_awning_tarp_orange_2x1", 1, 5),
            p("sea_awning_striped_2x1", 4, 5),
            p("m060_door_stilt_gangway_2x1", 1, 6),
            p("m060_prop_fish_crate_stall_2x1", 3, 6),
            p("m060_prop_stilt_pilings_2x1", 5, 6),
        ],
    })

    # 14. Canal-side wooden corner store (5x6)
    buildings.append({
        "id": "m060_canal_wooden_store",
        "nameKo": "운하변 목조 구멍가게",
        "nameEn": "Canal-Side Wooden Corner Store",
        "category": "commercial",
        "style": "sea-mekong-stilt",
        "interior": "corner_store",
        "width": 5,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
        "tags": ["운하상점", "구멍가게", "목조가게", "수상상점", "잡화점", "canal-store", "corner-store", "wooden-shop", "stilt", "mekong"],
        "stamps": [
            # Red-tin sloped roof over compact teak stilt corner shop
            *sloped_roof("sea_roof_tin_red", 0, 0, 5, 2),
            *wall_rows("sea_wall_teak", 0, 2, 6, 5, ground_row=True),
            # Grounded roof satellite dish
            p("sea_prop_sat_dish", 3, 1),
            # Signboard, louvers, warm lit window, striped awning & stilt gangway
            p("sea_sign_market_2x1", 1, 2),
            p("sea_win_louver", 1, 3),
            p("sea_win_casement_lit", 3, 3),
            p("sea_awning_striped_2x1", 1, 4),
            p("sea_prop_ac_unit", 3, 4),
            p("m060_door_stilt_gangway_2x1", 1, 5),
            p("m060_prop_stilt_pilings_2x1", 3, 5),
        ],
    })

    # 15. Tropical auto & motorbike garage (8x6)
    buildings.append({
        "id": "m060_tropical_auto_garage",
        "nameKo": "열대 자동차·오토바이 정비소",
        "nameEn": "Tropical Auto & Motorbike Garage",
        "category": "commercial",
        "style": "sea-urban-workshop",
        "interior": "auto_garage",
        "width": 8,
        "height": 6,
        "doorEvents": [
            {"x": 1, "y": 5, "w": 2, "h": 1},
            {"x": 5, "y": 5, "w": 2, "h": 1},
        ],
        "tags": ["오토바이정비소", "카센터", "수리점", "열대정비소", "스쿠터수리", "motorbike-garage", "auto-repair", "garage", "workshop", "shutter"],
        "stamps": [
            # Blue-tin open-bay workshop roof over industrial upper & concrete garage bays
            *sloped_roof("sea_roof_tin_blue", 0, 0, 8, 2),
            *wall_rows("gl_wall_industrial", 0, 2, 4, 8, ground_row=False),
            *wall_rows("sea_wall_conc", 0, 4, 6, 8, ground_row=True),
            # Grounded roof heat vent & overhead water tank
            p("m060_prop_vent_monitor_2x1", 3, 1),
            p("sea_prop_water_tank", 6, 1),
            # Breeze blocks, garage sign, twin colored tarps & dual accordion-shutter bays
            p("sea_win_breeze", 1, 3),
            p("sea_sign_market_2x1", 3, 3),
            p("sea_win_breeze", 6, 3),
            p("sea_awning_tarp_blue_2x1", 1, 4),
            p("sea_awning_tarp_orange_2x1", 5, 4),
            p("sea_door_shutter_2x1", 1, 5),
            p("sea_prop_palm_planter_1x1", 3, 5),
            p("sea_door_shutter_2x1", 5, 5),
        ],
    })

    # 16. Port authority control house (8x10)
    buildings.append({
        "id": "m060_port_authority_control",
        "nameKo": "항만청 관제 본부",
        "nameEn": "Port Authority Control House",
        "category": "civic",
        "style": "sea-harbor-civic",
        "interior": "port_control",
        "width": 8,
        "height": 10,
        "doorEvents": [{"x": 3, "y": 9, "w": 2, "h": 1}],
        "tags": ["항만청", "관제탑", "항구관제소", "해양경찰", "관공서", "port-authority", "control-house", "harbor-master", "radar", "civic"],
        "stamps": [
            # Tall concrete deck headquarters with teal observation band & white civic body
            deck("gl_deck_conc", 0, 0, 8, 3),
            *wall_rows("sea_wall_teal", 0, 3, 5, 8, ground_row=False),
            *wall_rows("gl_wall_civic_white", 0, 5, 10, 8, ground_row=True),
            # Central maritime beacon cupola flanked by radar dish, HVAC & radio mast
            p("m060_prop_beacon_tower_2x2", 3, 0),
            p("sea_prop_sat_dish", 1, 1),
            p("gl_prop_hvac", 6, 0),
            p("gl_prop_antenna", 6, 1),
            # Panoramic harbor observation ribbon windows (y=3)
            *[p("gl_win_ribbon", x, 3) for x in range(1, 7)],
            # Lower administrative offices, civic seal & central portal
            p("sea_win_casement_lit", 1, 5),
            p("sea_win_casement_lit", 2, 5),
            p("gl_sign_civic_2x1", 3, 5),
            p("sea_win_casement_lit", 5, 5),
            p("sea_win_casement_lit", 6, 5),
            *[p("sea_win_arched", x, 7) for x in range(1, 7)],
            p("gl_awning_blue_2x1", 3, 8),
            p("sea_win_shop_2x1", 1, 9),
            p("gl_door_civic_2x1", 3, 9),
            p("sea_win_shop_2x1", 5, 9),
        ],
    })

    # 17. Riverside lumber & bamboo yard shed (9x6)
    buildings.append({
        "id": "m060_riverside_lumber_shed",
        "nameKo": "강변 목재·대나무 자재 창고",
        "nameEn": "Riverside Lumber & Bamboo Yard Shed",
        "category": "industrial",
        "style": "sea-mekong-stilt",
        "interior": "lumber_shed",
        "width": 9,
        "height": 6,
        "doorEvents": [
            {"x": 1, "y": 5, "w": 2, "h": 1},
            {"x": 6, "y": 5, "w": 2, "h": 1},
        ],
        "tags": ["목재소", "대나무자재", "제재소", "강변창고", "건축자재", "lumber-yard", "bamboo-shed", "timber", "riverside", "sawmill"],
        "stamps": [
            # Left woven-thatch bamboo drying shed (0..5, roof y=0..1 = 2 rows)
            *sloped_roof("sea_roof_thatch", 0, 0, 5, 2),
            *wall_rows("sea_wall_teak", 0, 2, 6, 5, ground_row=True),
            # Right red-tin sawmill timber shed (5..9, roof y=0..1 = 2 rows)
            *sloped_roof("sea_roof_tin_red", 5, 0, 4, 2),
            *wall_rows("sea_wall_teak", 5, 2, 6, 4, ground_row=True),
            # Grounded ridge vent monitor over sawmill roof
            p("m060_prop_vent_monitor_2x1", 6, 1),
            # Louvers, industrial saw-bay window, orange tarp, stilt pilings & twin doors
            p("sea_win_louver", 1, 3),
            p("sea_win_louver", 3, 3),
            p("gl_win_factory_2x1", 6, 3),
            p("sea_awning_tarp_orange_2x1", 1, 4),
            p("m060_door_stilt_gangway_2x1", 1, 5),
            p("m060_prop_stilt_pilings_2x1", 3, 5),
            p("sea_door_teak_2x1", 6, 5),
        ],
    })

    # 18. Coastal lighthouse-port annex (7x10)
    buildings.append({
        "id": "m060_coastal_lighthouse_annex",
        "nameKo": "해안 등대·항구 별관",
        "nameEn": "Coastal Lighthouse-Port Annex",
        "category": "landmark",
        "style": "sea-coastal-landmark",
        "interior": "lighthouse_annex",
        "width": 7,
        "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 5, "y": 9, "w": 1, "h": 1},
        ],
        "tags": ["등대", "해안등대", "항구별관", "등대지기", "랜드마크", "lighthouse", "beacon", "coastal-annex", "maritime", "landmark"],
        "stamps": [
            # Left tall coastal lighthouse tower (0..4, roof y=0..2 = 3 rows)
            deck("gl_deck_conc", 0, 0, 4, 3),
            *wall_rows("gl_wall_civic_white", 0, 3, 10, 4, ground_row=True),
            # Right terracotta-roofed keeper's annex cottage (4..7, roof y=4..5 = 2 rows)
            *sloped_roof("sea_roof_terra", 4, 4, 3, 2),
            *wall_rows("sea_wall_pink", 4, 6, 10, 3, ground_row=True),
            # Maritime red-white beacon cupola on tower deck + coastal weather dish
            p("m060_prop_beacon_tower_2x2", 1, 0),
            p("sea_prop_sat_dish", 5, 5),
            # Stacked lighthouse gallery windows, keeper's louver & dual doors
            p("sea_win_arched", 1, 4),
            p("sea_win_arched", 2, 4),
            p("sea_win_casement_lit", 1, 6),
            p("sea_win_casement_lit", 2, 6),
            p("gl_sign_civic_2x1", 1, 7),
            p("sea_win_louver", 5, 7),
            p("sea_awning_striped_2x1", 1, 8),
            p("sea_door_teak_2x1", 1, 9),
            p("sea_door_wood_1x1", 5, 9),
        ],
    })

    # 19. Harbor night-seafood hall (12x8)
    buildings.append({
        "id": "m060_harbor_night_seafood",
        "nameKo": "항구 야시장 해산물 홀",
        "nameEn": "Harbor Night-Seafood Hall",
        "category": "dining",
        "style": "sea-harbor-market",
        "interior": "seafood_hall",
        "width": 12,
        "height": 8,
        "doorEvents": [
            {"x": 4, "y": 7, "w": 2, "h": 1},
            {"x": 6, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["해산물홀", "야시장식당", "항구포차", "씨푸드레스토랑", "부두야시장", "night-seafood", "seafood-hall", "harbor-dining", "night-market", "restaurant"],
        "stamps": [
            # Central grand terracotta seafood dining pavilion (3..9, roof y=0..2 = 3 rows)
            *sloped_roof("sea_roof_terra", 3, 0, 6, 3),
            *wall_rows("sea_wall_yellow", 3, 3, 8, 6, ground_row=True),
            # Twin flanking blue-tin grill & live-tank wings (0..3 & 9..12, roof y=2..3 = 2 rows)
            *sloped_roof("sea_roof_tin_blue", 0, 2, 3, 2),
            *wall_rows("sea_wall_pink", 0, 4, 8, 3, ground_row=True),
            *sloped_roof("sea_roof_tin_blue", 9, 2, 3, 2),
            *wall_rows("sea_wall_pink", 9, 4, 8, 3, ground_row=True),
            # Grounded kitchen exhaust monitor & flanking AC condensers
            p("m060_prop_vent_monitor_2x1", 5, 1),
            p("sea_prop_ac_unit", 1, 3),
            p("sea_prop_ac_unit", 10, 3),
            # Festive upper balconies, vertical night signs & warm lit wing casements
            *[p("sea_win_balc", x, 4) for x in range(4, 8)],
            p("sea_sign_vert_1x2", 3, 4),
            p("sea_sign_vert_1x2", 8, 4),
            p("sea_win_casement_lit", 1, 5),
            p("sea_sign_market_2x1", 5, 5),
            p("sea_win_casement_lit", 10, 5),
            # Glowing market tarps, twin ice-bed seafood stalls & wide dining portals
            p("sea_awning_tarp_orange_2x1", 1, 6),
            p("sea_awning_striped_2x1", 4, 6),
            p("sea_awning_striped_2x1", 6, 6),
            p("sea_awning_tarp_orange_2x1", 9, 6),
            p("m060_prop_fish_crate_stall_2x1", 1, 7),
            p("sea_door_fivefoot_2x1", 4, 7),
            p("sea_door_fivefoot_2x1", 6, 7),
            p("m060_prop_fish_crate_stall_2x1", 9, 7),
        ],
    })

    # 20. Grand tropical port trade warehouse (14x10)
    buildings.append({
        "id": "m060_grand_port_warehouse",
        "nameKo": "그랜드 열대 항만 무역 창고",
        "nameEn": "Grand Tropical Port Trade Warehouse",
        "category": "landmark",
        "style": "sea-harbor-landmark",
        "interior": "grand_port_warehouse",
        "width": 14,
        "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 6, "y": 9, "w": 2, "h": 1},
            {"x": 11, "y": 9, "w": 2, "h": 1},
        ],
        "tags": ["무역창고", "대형항만창고", "그랜드부두", "수출입물류", "랜드마크", "grand-port", "trade-warehouse", "harbor-landmark", "crane", "export"],
        "stamps": [
            # Central monumental blue-tin trade hall (4..10, roof y=0..2 = 3 rows)
            *sloped_roof("sea_roof_tin_blue", 4, 0, 6, 3),
            *wall_rows("sea_wall_conc", 4, 3, 10, 6, ground_row=True),
            # Twin flanking industrial crane towers (0..4 & 10..14, roof y=2..4 = 3 rows)
            deck("sea_deck_metal", 0, 2, 4, 3),
            *wall_rows("gl_wall_industrial", 0, 5, 10, 4, ground_row=True),
            deck("sea_deck_metal", 10, 2, 4, 3),
            *wall_rows("gl_wall_industrial", 10, 5, 10, 4, ground_row=True),
            # Twin ridge vent monitors + twin grounded rooftop harbor cranes
            p("m060_prop_vent_monitor_2x1", 5, 1),
            p("m060_prop_vent_monitor_2x1", 7, 1),
            p("m060_prop_harbor_crane_2x2", 1, 2),
            p("m060_prop_harbor_crane_2x2", 11, 2),
            # Monumental 2-tier trade hall fenestration & port authority crest
            p("gl_win_factory_2x1", 5, 4),
            p("gl_win_factory_2x1", 7, 4),
            p("gl_win_factory_2x1", 1, 6),
            *[p("sea_win_arched", x, 6) for x in range(5, 9)],
            p("gl_win_factory_2x1", 11, 6),
            p("gl_sign_civic_2x1", 6, 7),
            # Shaded trade tarps, market stalls & triple cargo/terminal portals
            p("gl_awning_blue_2x1", 1, 8),
            p("sea_awning_tarp_orange_2x1", 4, 8),
            p("sea_awning_tarp_orange_2x1", 8, 8),
            p("gl_awning_blue_2x1", 11, 8),
            p("gl_door_loading_2x1", 1, 9),
            p("m060_prop_fish_crate_stall_2x1", 4, 9),
            p("gl_door_terminal_2x1", 6, 9),
            p("m060_prop_fish_crate_stall_2x1", 8, 9),
            p("gl_door_loading_2x1", 11, 9),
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
