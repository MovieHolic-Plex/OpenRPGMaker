"""Pack `m074_af_swahili_coast` — 아프리카 잔지바르 스와힐리 해안 20종 (Global Modern 2,000).

Generates 6 bespoke 16px Swahili Coast modular parts (`m074_*`) into:
  tiledata/modern-city/global2000/packs/m074_af_swahili_coast/parts/
and compiles 20 distinct Zanzibar Stone Town, Mombasa Old Town & Lamu coral-stone
carved-door houses, coastal bazaars, dhow workshops, eco-villas & House-of-Wonders
inspired seafront landmarks via `build_modern_pack(...)` into:
  tiledata/modern-city/global2000/packs/m074_af_swahili_coast/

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

PACK_ID = "m074_af_swahili_coast"
PACK_CODE = "m074"
REGION = "af"
PACK_TITLE = "아프리카 잔지바르 스와힐리 해안 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# 6 Bespoke Swahili Coast Modular Parts (`m074_*`)
# ---------------------------------------------------------------------------

def make_m074_win_zanzibar_balc_2x1() -> Image.Image:
    """32x16 Stone Town carved teakwood veranda balcony with turquoise shutters & corbels."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    wd_out = rc("wood", 0)
    wd_dk = rc("wood", 2)
    wd_md = rc("wood", 4)
    cd_md = rc("cedar", 4)
    cd_hi = rc("cedar", 5)
    cd_top = rc("cedar", 6)
    te_out = rc("teal", 0)
    te_dk = rc("teal", 1)
    te_md = rc("teal", 3)
    te_hi = rc("teal", 4)
    gl_dk = rc("glass", 1)
    gl_md = rc("glass", 3)
    gl_hi = rc("glass", 5)
    cr_lo = rc("cream", 1)
    cr_md = rc("cream", 4)
    cr_hi = rc("cream", 6)
    yl_hi = rc("yellow", 4)

    # Projecting carved teakwood canopy & scalloped fretwork valance (x=1..31, y=0..4)
    _fill(im, 1, 0, 31, 3, wd_out)
    _fill(im, 2, 0, 30, 1, cd_top)
    _fill(im, 2, 1, 30, 2, cd_hi)
    _fill(im, 2, 2, 30, 3, wd_dk)
    for vx in range(3, 29, 3):
        _set(im, vx, 3, cd_md)
        _set(im, vx + 1, 3, wd_out)

    # Twin shaded gallery window bays flanked by open turquoise-teal jalousie shutters (y=3..10)
    _fill(im, 2, 3, 30, 10, wd_out)
    # Recessed gallery dark timber backing
    _fill(im, 3, 3, 29, 10, wd_dk)
    # Left & right gallery arched double doors/windows (x=5..13, x=19..27)
    for bx0 in (5, 19):
        # Open turquoise louvered shutters flanking glass
        _fill(im, bx0 - 2, 4, bx0, 10, te_md)
        _set(im, bx0 - 2, 4, te_hi)
        _set(im, bx0 - 2, 6, te_dk)
        _set(im, bx0 - 2, 8, te_dk)
        _fill(im, bx0 + 8, 4, bx0 + 10, 10, te_md)
        _set(im, bx0 + 9, 4, te_hi)
        _set(im, bx0 + 9, 6, te_dk)
        _set(im, bx0 + 9, 8, te_dk)
        # Glazed veranda bay with warm interior glint
        _fill(im, bx0, 4, bx0 + 8, 10, gl_dk)
        _fill(im, bx0 + 1, 5, bx0 + 7, 9, gl_md)
        _set(im, bx0 + 2, 5, gl_hi)
        _set(im, bx0 + 5, 7, yl_hi)
        # Carved teak mullion
        _fill(im, bx0 + 3, 4, bx0 + 5, 10, wd_md)
        _set(im, bx0 + 3, 5, cd_hi)

    # Central carved teak gallery column (x=15..17)
    _fill(im, 15, 3, 17, 10, wd_out)
    _fill(im, 15, 3, 16, 10, cd_hi)
    _set(im, 16, 4, cd_md)

    # Carved Zanzibar veranda balustrade rail & vertical turned spindles (y=9..14)
    _fill(im, 1, 9, 31, 14, wd_out)
    _fill(im, 2, 9, 30, 10, cd_top)
    _fill(im, 2, 10, 30, 13, wd_dk)
    for sx in range(3, 29, 2):
        _fill(im, sx, 10, sx + 1, 13, cd_hi if sx % 4 == 3 else te_hi)
    _fill(im, 2, 13, 30, 14, wd_md)

    # Grounded coral-limestone veranda deck slab & three stepped corbel brackets (y=14..16)
    _fill(im, 2, 14, 30, 15, cr_hi)
    _fill(im, 2, 15, 30, 16, cr_lo)
    for cx in (4, 15, 26):
        _fill(im, cx, 14, cx + 2, 16, cr_md)
        _set(im, cx, 14, te_out)
        _set(im, cx + 1, 15, wd_out)
    return im


def make_m074_win_turquoise_louver_1x1() -> Image.Image:
    """16x16 Stone Town coral-stone arched window with open turquoise shutters & stained fanlight."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    cr_out = rc("cream", 0)
    cr_md = rc("cream", 3)
    cr_hi = rc("cream", 5)
    cr_top = rc("cream", 6)
    te_out = rc("teal", 0)
    te_dk = rc("teal", 1)
    te_md = rc("teal", 3)
    te_hi = rc("teal", 4)
    te_top = rc("teal", 5)
    gl_dk = rc("glass", 1)
    gl_md = rc("glass", 3)
    gl_hi = rc("glass", 5)
    rd_hi = rc("red", 4)
    yl_hi = rc("yellow", 4)

    # Carved coral-limestone arched frame (x=1..15, y=1..15)
    _fill(im, 1, 2, 15, 14, cr_out)
    _fill(im, 3, 1, 13, 14, cr_out)
    _fill(im, 4, 2, 12, 13, cr_hi)
    _fill(im, 6, 1, 10, 3, cr_top)

    # Folded-open turquoise louvered shutters on left (x=1..4) and right (x=12..15)
    for sx0 in (1, 12):
        _fill(im, sx0, 4, sx0 + 3, 13, te_out)
        _fill(im, sx0 + 1, 5, sx0 + 2, 12, te_md)
        for sy in (5, 7, 9, 11):
            _set(im, sx0 + 1, sy, te_top if sx0 == 1 else te_hi)
            _set(im, sx0 + 2, sy + 1, te_dk)

    # Stained-glass Swahili fanlight arch transom (y=3..6) — red/amber/teal Indian-Ocean glass
    _fill(im, 5, 3, 11, 6, te_out)
    _fill(im, 6, 3, 10, 5, rd_hi)
    _fill(im, 7, 3, 9, 5, yl_hi)
    _set(im, 5, 5, te_hi)
    _set(im, 10, 5, te_hi)

    # Recessed shuttered window opening (x=5..11, y=6..12)
    _fill(im, 5, 6, 11, 13, te_out)
    _fill(im, 6, 7, 10, 12, gl_dk)
    _fill(im, 6, 7, 9, 11, gl_md)
    _set(im, 6, 7, gl_hi)
    _set(im, 9, 10, yl_hi)
    # Slender turquoise center mullion
    _fill(im, 7, 6, 9, 12, te_dk)
    _set(im, 7, 8, te_hi)

    # Projecting coral-stone sill flush at bottom
    _fill(im, 1, 13, 15, 14, cr_top)
    _fill(im, 1, 14, 15, 15, cr_md)
    _fill(im, 2, 15, 14, 16, cr_out)
    return im


def make_m074_door_swahili_baraza_2x1() -> Image.Image:
    """32x16 Zanzibar arched carved double timber door with brass spikes & coral-stone baraza benches."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    wd_out = rc("wood", 0)
    wd_dk = rc("wood", 2)
    wd_md = rc("wood", 4)
    wd_hi = rc("wood", 5)
    cd_hi = rc("cedar", 5)
    cd_top = rc("cedar", 6)
    br_lo = rc("yellow", 2)
    br_md = rc("yellow", 4)
    br_hi = rc("yellow", 5)
    cr_out = rc("cream", 0)
    cr_lo = rc("cream", 2)
    cr_md = rc("cream", 4)
    cr_hi = rc("cream", 5)
    cr_top = rc("cream", 6)
    st_lo = rc("stone", 1)
    te_md = rc("teal", 3)

    # Curved Indian-Omani floral carved teak surround (x=5..27, y=0..15)
    _fill(im, 6, 0, 26, 15, wd_out)
    _fill(im, 8, 0, 24, 2, cd_top)
    _fill(im, 7, 1, 25, 4, wd_md)
    # Carved semi-circular crown lotus rosette motif
    for rx in range(9, 23, 2):
        _set(im, rx, 1, cd_top)
        _set(im, rx + 1, 2, cd_hi)
    _fill(im, 14, 0, 18, 3, br_md)
    _fill(im, 15, 1, 17, 2, br_hi)

    # Recessed arched double teak door leaves (x=8..24, y=4..14)
    _fill(im, 8, 4, 24, 14, wd_out)
    _fill(im, 9, 5, 15, 13, wd_dk)
    _fill(im, 17, 5, 23, 13, wd_dk)
    # Central carved kipini astragal post
    _fill(im, 15, 4, 17, 14, wd_out)
    for py in range(4, 14, 2):
        _set(im, 15, py, cd_hi)
        _set(im, 16, py + 1, wd_hi)
    # Gleaming conical brass elephant-studs on both leaves
    for lx in (10, 13, 18, 21):
        for ly in (6, 9, 11):
            _set(im, lx, ly, br_hi)
            _set(im, lx + 1, ly, br_lo)
    # Brass chain-loop ring handles
    _set(im, 14, 9, br_md)
    _set(im, 17, 9, br_md)

    # Signature Swahili coral-stone `baraza` street seating benches flanking doorway (x=0..7, x=25..32)
    for bx0 in (0, 25):
        _fill(im, bx0, 9, bx0 + 7, 16, cr_out)
        _fill(im, bx0 + 1, 10, bx0 + 6, 12, cr_top)  # sunlit top bench seat
        _fill(im, bx0 + 1, 12, bx0 + 6, 15, cr_md)   # front plastered bench face
        _fill(im, bx0 + 1, 14, bx0 + 6, 15, cr_lo)
        # Decorative teal zellige tile inset on bench front
        _fill(im, bx0 + 2, 12, bx0 + 5, 14, te_md)
        _set(im, bx0 + 3, 12, cr_hi)

    # Flush coral-stone entry threshold step at y=14..16 connecting both barazas
    _fill(im, 6, 14, 26, 15, cr_hi)
    _fill(im, 6, 15, 26, 16, st_lo)
    return im


def make_m074_prop_spice_kanga_stall_2x1() -> Image.Image:
    """32x16 Swahili coastal bazaar kanga textile display & clove/turmeric spice baskets."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    wd_out = rc("wood", 0)
    wd_dk = rc("wood", 2)
    wd_md = rc("wood", 4)
    cd_hi = rc("cedar", 5)
    te_dk = rc("teal", 1)
    te_md = rc("teal", 3)
    te_hi = rc("teal", 4)
    rd_dk = rc("red", 1)
    rd_md = rc("red", 3)
    rd_hi = rc("red", 4)
    yl_md = rc("yellow", 3)
    yl_hi = rc("yellow", 5)
    or_hi = rc("orange", 4)
    wh_hi = rc("white", 6)
    sw_md = rc("straw", 3)
    sw_hi = rc("straw", 5)
    cr_out = rc("cream", 0)
    cr_md = rc("cream", 4)
    cr_hi = rc("cream", 6)

    # Mangrove-pole (`boriti`) rack crossbar & grounded side posts (x=1..31, y=1..16)
    _fill(im, 1, 1, 31, 3, wd_out)
    _fill(im, 2, 1, 30, 2, cd_hi)
    _fill(im, 1, 2, 3, 16, wd_out)
    _fill(im, 2, 2, 3, 15, wd_md)
    _fill(im, 29, 2, 31, 16, wd_out)
    _fill(im, 29, 2, 30, 15, wd_md)

    # Three hanging vibrant Swahili `kanga` / `kikoy` patterned cotton wraps (y=3..11)
    # 1) Turquoise-and-gold kanga (x=3..11)
    _fill(im, 3, 3, 11, 11, te_dk)
    _fill(im, 4, 4, 10, 10, te_md)
    _fill(im, 5, 5, 9, 9, te_hi)
    _set(im, 6, 6, yl_hi)
    _set(im, 7, 7, wh_hi)
    _set(im, 8, 6, yl_hi)
    _fill(im, 4, 9, 10, 10, yl_md)
    # 2) Crimson-and-cream kanga (x=12..20)
    _fill(im, 12, 3, 20, 11, rd_dk)
    _fill(im, 13, 4, 19, 10, rd_md)
    _fill(im, 14, 5, 18, 9, rd_hi)
    _set(im, 15, 6, wh_hi)
    _set(im, 16, 7, yl_hi)
    _set(im, 17, 6, wh_hi)
    _fill(im, 13, 9, 19, 10, te_hi)
    # 3) Saffron-and-indigo kikoy cloth (x=21..29)
    _fill(im, 21, 3, 29, 11, wd_dk)
    _fill(im, 22, 4, 28, 10, or_hi)
    _fill(im, 23, 5, 27, 9, yl_hi)
    _fill(im, 22, 6, 28, 7, te_md)
    _fill(im, 22, 8, 28, 9, rd_md)

    # Grounded coral-stone bazaar display plinth (y=12..16)
    _fill(im, 1, 12, 31, 16, cr_out)
    _fill(im, 3, 12, 29, 14, cr_hi)
    _fill(im, 3, 14, 29, 15, cr_md)

    # Three woven sisal baskets heaped with cloves, turmeric & paprika resting on plinth (y=8..14)
    for bx0, mound_hi, mound_lo in (
        (4, wd_md, wd_dk),     # Zanzibar cloves
        (13, yl_hi, or_hi),    # golden turmeric
        (22, rd_hi, rd_md),    # chili / sumac spice
    ):
        _fill(im, bx0, 10, bx0 + 6, 14, wd_out)
        _fill(im, bx0 + 1, 11, bx0 + 5, 13, sw_md)
        _set(im, bx0 + 2, 11, sw_hi)
        _set(im, bx0 + 4, 12, sw_hi)
        # Conical spice heap above basket rim
        _fill(im, bx0 + 1, 9, bx0 + 5, 11, mound_lo)
        _fill(im, bx0 + 2, 8, bx0 + 4, 10, mound_hi)
    return im


def make_m074_prop_makuti_pergola_2x1() -> Image.Image:
    """32x16 Lamu/Zanzibar rooftop makuti palm-thatch terrace pergola with cushioned lounge."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    wd_out = rc("wood", 0)
    wd_dk = rc("wood", 2)
    wd_md = rc("wood", 4)
    cd_hi = rc("cedar", 5)
    sw_out = rc("straw", 0)
    sw_dk = rc("straw", 1)
    sw_lo = rc("straw", 2)
    sw_md = rc("straw", 3)
    sw_hi = rc("straw", 4)
    sw_top = rc("straw", 5)
    te_md = rc("teal", 3)
    te_hi = rc("teal", 4)
    rd_md = rc("red", 3)
    rd_hi = rc("red", 4)
    yl_hi = rc("yellow", 5)
    cr_hi = rc("cream", 6)

    # Grounded rooftop timber deck runner (x=2..30, y=14..16)
    _fill(im, 2, 14, 30, 16, wd_out)
    _fill(im, 3, 14, 29, 15, wd_md)

    # Four slim mangrove `boriti` pergola corner posts (y=6..15)
    for px0 in (3, 9, 21, 27):
        _fill(im, px0, 6, px0 + 2, 15, wd_out)
        _fill(im, px0, 6, px0 + 1, 14, cd_hi)

    # Cushioned Swahili day-bed sofa (`kiti cha uvivu`) & brass tea lantern under canopy (x=8..24, y=10..15)
    _fill(im, 9, 10, 23, 15, wd_out)
    _fill(im, 10, 11, 22, 14, cr_hi)
    _fill(im, 10, 11, 15, 13, te_md)
    _set(im, 11, 11, te_hi)
    _fill(im, 17, 11, 22, 13, rd_md)
    _set(im, 18, 11, rd_hi)
    # Hanging brass lantern glowing from ridge beam
    _fill(im, 15, 6, 17, 9, wd_dk)
    _set(im, 15, 7, yl_hi)
    _set(im, 16, 7, cr_hi)
    _set(im, 15, 8, yl_hi)

    # Layered overhanging `makuti` woven palm-frond thatch canopy roof (x=0..32, y=1..7)
    _fill(im, 2, 1, 30, 3, sw_out)
    _fill(im, 3, 1, 29, 2, cd_hi)  # ridge pole cap
    _fill(im, 1, 2, 31, 6, sw_out)
    for y in range(2, 6):
        for x in range(2, 30):
            if y == 2:
                col = sw_top if x % 3 == 0 else sw_hi
            elif y == 3:
                col = sw_hi if (x + 1) % 3 == 0 else sw_md
            elif y == 4:
                col = sw_md if x % 2 == 0 else sw_lo
            else:
                col = sw_lo if x % 2 == 0 else sw_dk
            _set(im, x, y, col)
    # Textured scalloped palm-frond eave fringe (y=6)
    for x in range(1, 31):
        _set(im, x, 6, sw_dk if x % 2 == 0 else sw_out)
    return im


def make_m074_prop_clock_cupola_2x2() -> Image.Image:
    """32x32 Zanzibar Beit al-Ajaib / Mombasa whitewashed stone clock-tower cupola with finial."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    wh_out = rc("white", 0)
    wh_lo = rc("white", 2)
    wh_md = rc("white", 4)
    wh_hi = rc("white", 5)
    wh_top = rc("white", 6)
    cr_md = rc("cream", 4)
    cr_hi = rc("cream", 6)
    te_out = rc("teal", 0)
    te_dk = rc("teal", 1)
    te_md = rc("teal", 3)
    te_hi = rc("teal", 4)
    rt_out = rc("rooftile", 0)
    rt_dk = rc("rooftile", 2)
    rt_md = rc("rooftile", 3)
    rt_hi = rc("rooftile", 4)
    rt_top = rc("rooftile", 5)
    gl_dk = rc("glass", 1)
    gl_hi = rc("glass", 5)
    br_lo = rc("yellow", 2)
    br_md = rc("yellow", 4)
    br_hi = rc("yellow", 5)
    st_out = rc("steel", 1)

    # Grounded coral-stone octagonal plinth base (x=3..29, y=26..32)
    _fill(im, 3, 27, 29, 32, wh_out)
    _fill(im, 4, 26, 28, 31, wh_md)
    _fill(im, 4, 26, 18, 28, wh_top)
    _fill(im, 20, 27, 28, 31, wh_lo)
    _fill(im, 4, 29, 28, 30, te_md)

    # Main whitewashed coral-stone clock-tower turret drum (x=6..26, y=13..27)
    _fill(im, 6, 13, 26, 27, wh_out)
    _fill(im, 7, 14, 25, 26, wh_md)
    _fill(im, 7, 14, 15, 26, wh_hi)
    _fill(im, 7, 14, 10, 26, wh_top)
    _fill(im, 21, 14, 25, 26, wh_lo)

    # Flanking narrow pointed Swahili arched louvre vents on turret sides
    for vx in (8, 22):
        _fill(im, vx, 17, vx + 2, 23, te_out)
        _fill(im, vx, 18, vx + 2, 23, gl_dk)
        _set(im, vx, 18, gl_hi)

    # Iconic circular gilded Zanzibar clock dial centered at (16, 19)
    _fill(im, 12, 15, 20, 23, br_lo)
    _fill(im, 13, 15, 19, 23, br_md)
    _fill(im, 12, 16, 20, 22, br_md)
    _fill(im, 13, 16, 19, 22, cr_hi)
    _fill(im, 14, 17, 18, 21, wh_top)
    # Crisp clock hands (10:10 silhouette) & golden bezel glints
    _set(im, 16, 19, st_out)
    _set(im, 15, 18, st_out)
    _set(im, 14, 18, st_out)
    _set(im, 17, 18, st_out)
    _set(im, 17, 17, st_out)
    _set(im, 13, 16, br_hi)
    _set(im, 18, 21, br_lo)

    # Projecting teal cast-iron gallery balcony cornice (x=4..28, y=10..14)
    _fill(im, 4, 10, 28, 14, te_out)
    _fill(im, 5, 12, 27, 13, te_hi)
    for rx in range(5, 27, 2):
        _set(im, rx, 11, cr_md)
        _set(im, rx + 1, 11, te_dk)

    # Stepped pyramidal/conical terracotta-red colonial Zanzibar cupola roof (y=3..11)
    for ry, x0, x1 in (
        (10, 5, 27),
        (9, 6, 26),
        (8, 7, 25),
        (7, 8, 24),
        (6, 10, 22),
        (5, 11, 21),
        (4, 13, 19),
        (3, 14, 18),
    ):
        _fill(im, x0, ry, x1, ry + 1, rt_out)
        if x1 - x0 > 2:
            mid_l = x0 + 1
            mid_r = x1 - 1
            _fill(im, mid_l, ry, mid_r, ry + 1, rt_md)
            split_hi = min(mid_r, mid_l + max(1, (mid_r - mid_l) // 3))
            _fill(im, mid_l, ry, split_hi, ry + 1, rt_top if ry <= 6 else rt_hi)
            if mid_r - 2 > split_hi:
                _fill(im, mid_r - 2, ry, mid_r, ry + 1, rt_dk)

    # Grounded brass orb & spire finial connected at y=0..4
    _fill(im, 15, 0, 17, 4, br_lo)
    _set(im, 15, 0, br_hi)
    _set(im, 15, 1, br_hi)
    _fill(im, 14, 2, 18, 4, br_md)
    _set(im, 15, 2, br_hi)
    return im


def build_bespoke_parts() -> list[Path]:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    builders = {
        "m074_win_zanzibar_balc_2x1": make_m074_win_zanzibar_balc_2x1,
        "m074_win_turquoise_louver_1x1": make_m074_win_turquoise_louver_1x1,
        "m074_door_swahili_baraza_2x1": make_m074_door_swahili_baraza_2x1,
        "m074_prop_spice_kanga_stall_2x1": make_m074_prop_spice_kanga_stall_2x1,
        "m074_prop_makuti_pergola_2x1": make_m074_prop_makuti_pergola_2x1,
        "m074_prop_clock_cupola_2x2": make_m074_prop_clock_cupola_2x2,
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


def wall_rows(
    prefix: str,
    x: int,
    y0: int,
    y1_excl: int,
    w: int,
    *,
    ground_row: bool = False,
) -> list[dict[str, Any]]:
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
# 20 Distinct Zanzibar / Mombasa / Lamu Swahili Coastal Buildings
# ---------------------------------------------------------------------------

def build_specs() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Zanzibar Stone Town carved-door merchant house (8x8)
    buildings.append({
        "id": "m074_stone_town_merchant_house",
        "nameKo": "잔지바르 스톤타운 조각문 상인 저택",
        "nameEn": "Zanzibar Stone Town Carved-Door Merchant House",
        "category": "residential",
        "style": "swahili-stone-town",
        "interior": "merchant_house",
        "width": 8,
        "height": 8,
        "doorEvents": [{"x": 2, "y": 7, "w": 2, "h": 1}],
        "tags": [
            "잔지바르", "스톤타운", "스와힐리", "산호석", "조각문", "상인저택",
            "zanzibar", "stone-town", "swahili", "coral-stone", "carved-door", "merchant-house",
        ],
        "stamps": [
            # Main 3-story weathered coral-stone merchant block (0..6, deck y=0..2 = 3 rows)
            deck("gl_deck_sand", 0, 0, 6, 3),
            *wall_rows("gl_wall_sandstone", 0, 3, 8, 6, ground_row=True),
            # Right stepped whitewashed courtyard loggia wing (6..8, deck y=2..3 = 2 rows)
            deck("af_deck_white", 6, 2, 2, 2),
            *wall_rows("af_wall_white", 6, 4, 8, 2, ground_row=True),
            # Grounded rooftop parapet crenels, makuti pergola & water tank
            p("af_prop_crenel_2x1", 3, 0),
            p("m074_prop_makuti_pergola_2x1", 1, 1),
            p("af_prop_water_tank", 6, 3),
            # Stone Town carved teak balcony, mashrabiya lattice & turquoise louvers
            p("m074_win_zanzibar_balc_2x1", 2, 3),
            p("gl_win_mashrabiya", 1, 5),
            p("gl_win_mashrabiya", 4, 5),
            p("m074_win_turquoise_louver_1x1", 6, 5),
            # Iconic arched Swahili carved teak portal with coral baraza benches
            p("m074_door_swahili_baraza_2x1", 2, 7),
        ],
    })

    # 2. Coral-stone verandah courtyard townhouse (7x7)
    buildings.append({
        "id": "m074_coral_verandah_townhouse",
        "nameKo": "산호석 베란다 중정 타운하우스",
        "nameEn": "Coral-Stone Verandah Courtyard Townhouse",
        "category": "residential",
        "style": "swahili-stone-town",
        "interior": "courtyard_townhouse",
        "width": 7,
        "height": 7,
        "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}],
        "tags": [
            "산호석", "베란다", "중정주택", "타운하우스", "잔지바르", "라무",
            "coral-stone", "verandah", "courtyard", "townhouse", "swahili", "zanzibar",
        ],
        "stamps": [
            # Left tall whitewashed coral townhouse (0..5, deck y=0..1 = 2 rows)
            deck("af_deck_white", 0, 0, 5, 2),
            *wall_rows("af_wall_white", 0, 2, 7, 5, ground_row=True),
            # Right lower ochre courtyard wall-wing (5..7, deck y=2..3 = 2 rows)
            deck("af_deck_ochre", 5, 2, 2, 2),
            *wall_rows("af_wall_adobe", 5, 4, 7, 2, ground_row=True),
            # Rooftop terracotta-trimmed terrace shade & dish
            p("m074_prop_makuti_pergola_2x1", 1, 0),
            p("af_prop_sat_dish", 5, 3),
            # Upper projecting carved teak verandah & arched Swahili openings
            p("m074_win_zanzibar_balc_2x1", 1, 2),
            p("af_win_arch_maghreb", 3, 4),
            p("m074_win_turquoise_louver_1x1", 1, 4),
            p("af_win_louver", 5, 5),
            p("af_door_carved_2x1", 1, 6),
        ],
    })

    # 3. Swahili clove & spice warehouse (10x7)
    buildings.append({
        "id": "m074_clove_spice_warehouse",
        "nameKo": "스와힐리 정향·향신료 창고",
        "nameEn": "Swahili Clove & Spice Warehouse",
        "category": "industrial",
        "style": "swahili-harbor",
        "interior": "spice_warehouse",
        "width": 10,
        "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 2, "h": 1},
            {"x": 8, "y": 6, "w": 1, "h": 1},
        ],
        "tags": [
            "정향창고", "향신료창고", "잔지바르", "스와힐리", "무역창고", "함석지붕",
            "clove", "spice-warehouse", "zanzibar", "swahili", "harbor", "warehouse",
        ],
        "stamps": [
            # Main rust-tin pitched clove godown hall (0..7, roof y=0..2 = 3 rows)
            *sloped_roof("af_roof_tin_rust", 0, 0, 7, 3),
            *wall_rows("gl_wall_sandstone", 0, 3, 7, 7, ground_row=True),
            # Right coral-ochre spice-weighing & export clerk office (7..10, deck y=2..3 = 2 rows)
            deck("gl_deck_sand", 7, 2, 3, 2),
            *wall_rows("af_wall_adobe", 7, 4, 7, 3, ground_row=True),
            # Grounded water tank & antenna on flat office deck
            p("af_prop_water_tank", 8, 2),
            p("af_prop_antenna", 7, 3),
            # Ventilation louvers, breeze blocks, shaded spice stall & loading bay
            p("af_win_breeze", 1, 4),
            p("af_win_louver", 3, 4),
            p("af_win_breeze", 5, 4),
            p("m074_win_turquoise_louver_1x1", 8, 4),
            p("af_awning_yellow_2x1", 1, 5),
            p("af_awning_red_2x1", 4, 5),
            p("gl_door_loading_2x1", 1, 6),
            p("m074_prop_spice_kanga_stall_2x1", 4, 6),
            p("af_door_arch_1x1", 8, 6),
        ],
    })

    # 4. Lamu rooftop-terrace guesthouse (7x8)
    buildings.append({
        "id": "m074_lamu_rooftop_guesthouse",
        "nameKo": "라무 옥상 테라스 게스트하우스",
        "nameEn": "Lamu Rooftop-Terrace Guesthouse",
        "category": "lodging",
        "style": "swahili-lamu",
        "interior": "lamu_guesthouse",
        "width": 7,
        "height": 8,
        "doorEvents": [{"x": 2, "y": 7, "w": 2, "h": 1}],
        "tags": [
            "라무", "게스트하우스", "옥상테라스", "마쿠티", "산호석", "케냐해안",
            "lamu", "guesthouse", "rooftop-terrace", "makuti", "swahili", "kenya-coast",
        ],
        "stamps": [
            # Tall breezy whitewashed Lamu terrace house (0..7, deck y=0..2 = 3 rows)
            deck("af_deck_white", 0, 0, 7, 3),
            *wall_rows("af_wall_white", 0, 3, 8, 7, ground_row=True),
            # Twin rooftop makuti thatched lounge pergolas on spacious sunlit deck
            p("m074_prop_makuti_pergola_2x1", 1, 0),
            p("m074_prop_makuti_pergola_2x1", 4, 0),
            p("af_prop_water_tank", 3, 1),
            # Breezy slatted louvers, turquoise arched shutters & carved balcony
            p("m074_win_turquoise_louver_1x1", 1, 3),
            p("af_win_arch_maghreb", 3, 3),
            p("m074_win_turquoise_louver_1x1", 5, 3),
            p("m074_win_zanzibar_balc_2x1", 2, 5),
            p("af_win_louver", 1, 5),
            p("af_win_louver", 5, 5),
            p("m074_door_swahili_baraza_2x1", 2, 7),
        ],
    })

    # 5. Coastal seafood & chai cafe (8x6)
    buildings.append({
        "id": "m074_coastal_seafood_chai_cafe",
        "nameKo": "해안 해산물·차이 카페",
        "nameEn": "Coastal Seafood & Chai Cafe",
        "category": "dining",
        "style": "swahili-coastal",
        "interior": "seafood_chai_cafe",
        "width": 8,
        "height": 6,
        "doorEvents": [
            {"x": 1, "y": 5, "w": 2, "h": 1},
            {"x": 6, "y": 5, "w": 1, "h": 1},
        ],
        "tags": [
            "해산물카페", "차이카페", "해안식당", "마쿠티지붕", "잔지바르", "스와힐리",
            "seafood-cafe", "chai", "coastal-dining", "makuti", "zanzibar", "swahili",
        ],
        "stamps": [
            # Left makuti palm-thatch shaded dining veranda (0..5, roof y=0..1 = 2 rows)
            *sloped_roof("af_roof_thatch", 0, 0, 5, 2),
            *wall_rows("af_wall_white", 0, 2, 6, 5, ground_row=True),
            # Right turquoise-plaster chai counter & kitchen wing (5..8, deck y=1..2 = 2 rows)
            deck("af_deck_white", 5, 1, 3, 2),
            *wall_rows("af_wall_bokaap_teal", 5, 3, 6, 3, ground_row=True),
            # Grounded kitchen condenser & water tank on right deck
            p("af_prop_hvac", 6, 2),
            # Signage, coastal awnings, cafe glazing & twin entrances
            p("af_sign_market_2x1", 1, 2),
            p("af_win_casement_lit", 1, 3),
            p("af_win_casement_lit", 3, 3),
            p("af_win_casement_lit", 6, 3),
            p("af_awning_teal_2x1", 1, 4),
            p("af_awning_yellow_2x1", 5, 4),
            p("af_door_glass_2x1", 1, 5),
            p("af_door_arch_1x1", 6, 5),
        ],
    })

    # 6. Carved-balcony boutique hotel (9x9)
    buildings.append({
        "id": "m074_carved_balcony_hotel",
        "nameKo": "조각 발코니 부티크 호텔",
        "nameEn": "Carved-Balcony Boutique Hotel",
        "category": "lodging",
        "style": "swahili-stone-town",
        "interior": "boutique_hotel",
        "width": 9,
        "height": 9,
        "doorEvents": [{"x": 3, "y": 8, "w": 2, "h": 1}],
        "tags": [
            "부티크호텔", "조각발코니", "스톤타운", "잔지바르", "산호석호텔",
            "boutique-hotel", "carved-balcony", "stone-town", "zanzibar", "lodging",
        ],
        "stamps": [
            # Central tall whitewashed coral hotel block (2..7, deck y=0..2 = 3 rows)
            deck("af_deck_white", 2, 0, 5, 3),
            *wall_rows("af_wall_white", 2, 3, 9, 5, ground_row=True),
            # Left & right stepped sandstone guest wings (0..2 & 7..9, deck y=2..3 = 2 rows)
            deck("gl_deck_sand", 0, 2, 2, 2),
            *wall_rows("gl_wall_sandstone", 0, 4, 9, 2, ground_row=True),
            deck("gl_deck_sand", 7, 2, 2, 2),
            *wall_rows("gl_wall_sandstone", 7, 4, 9, 2, ground_row=True),
            # Rooftop sunset makuti pergola & solar hot-water panels
            p("m074_prop_makuti_pergola_2x1", 3, 0),
            p("af_prop_solar_2x1", 3, 1),
            # Stacked signature Zanzibar carved teak verandahs + arched wing suites
            p("m074_win_zanzibar_balc_2x1", 3, 3),
            p("af_win_arch_maghreb", 0, 5),
            p("m074_win_zanzibar_balc_2x1", 3, 5),
            p("af_win_arch_maghreb", 7, 5),
            p("m074_win_turquoise_louver_1x1", 0, 7),
            p("af_win_casement_lit", 2, 7),
            p("af_win_casement_lit", 6, 7),
            p("m074_win_turquoise_louver_1x1", 7, 7),
            p("m074_door_swahili_baraza_2x1", 3, 8),
        ],
    })

    # 7. Mombasa arched seafront customs house (11x8)
    buildings.append({
        "id": "m074_mombasa_customs_house",
        "nameKo": "몸바사 아치 해안 세관청",
        "nameEn": "Mombasa Arched Seafront Customs House",
        "category": "civic",
        "style": "swahili-mombasa-civic",
        "interior": "customs_house",
        "width": 11,
        "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 1, "h": 1},
            {"x": 4, "y": 7, "w": 2, "h": 1},
            {"x": 9, "y": 7, "w": 1, "h": 1},
        ],
        "tags": [
            "몸바사", "세관청", "해안관청", "아치회랑", "케냐", "스와힐리",
            "mombasa", "customs-house", "seafront", "arched-colonnade", "civic", "swahili",
        ],
        "stamps": [
            # Central civic terracotta-roofed customs hall (3..8, roof y=0..2 = 3 rows)
            *sloped_roof("af_roof_terra", 3, 0, 5, 3),
            *wall_rows("gl_wall_civic_white", 3, 3, 8, 5, ground_row=True),
            # Twin crenellated coral-stone seafront wings (0..3 & 8..11, deck y=2..3 = 2 rows)
            deck("af_deck_white", 0, 2, 3, 2),
            *wall_rows("gl_wall_sandstone", 0, 4, 8, 3, ground_row=True),
            deck("af_deck_white", 8, 2, 3, 2),
            *wall_rows("gl_wall_sandstone", 8, 4, 8, 3, ground_row=True),
            # Parapet crenellations & maritime radio mast grounded on roofs
            p("af_prop_crenel_2x1", 0, 2),
            p("af_prop_crenel_2x1", 9, 2),
            p("af_prop_antenna", 5, 1),
            # Rhythmic arched seafront arcade & civic header crest
            p("gl_sign_civic_2x1", 4, 3),
            p("af_win_arch_maghreb", 1, 5),
            p("gl_win_arched", 3, 5),
            p("gl_win_arched", 5, 5),
            p("gl_win_arched", 7, 5),
            p("af_win_arch_maghreb", 9, 5),
            p("gl_awning_teal_2x1", 4, 6),
            p("af_door_arch_1x1", 1, 7),
            p("gl_door_civic_2x1", 4, 7),
            p("af_door_arch_1x1", 9, 7),
        ],
    })

    # 8. Whitewashed dhow-builder workshop (9x6)
    buildings.append({
        "id": "m074_dhow_builder_workshop",
        "nameKo": "회반죽 다우 조선소 공방",
        "nameEn": "Whitewashed Dhow-Builder Workshop",
        "category": "industrial",
        "style": "swahili-harbor",
        "interior": "dhow_workshop",
        "width": 9,
        "height": 6,
        "doorEvents": [
            {"x": 1, "y": 5, "w": 2, "h": 1},
            {"x": 7, "y": 5, "w": 1, "h": 1},
        ],
        "tags": [
            "다우조선소", "목선공방", "해안공방", "회반죽", "라무", "잔지바르",
            "dhow", "boat-builder", "workshop", "whitewashed", "harbor", "swahili",
        ],
        "stamps": [
            # Main blue-tin boatbuilding slip shed (0..6, roof y=0..2 = 3 rows)
            *sloped_roof("af_roof_tin_blue", 0, 0, 6, 3),
            *wall_rows("af_wall_white", 0, 3, 6, 6, ground_row=True),
            # Right makuti-thatched sailmaking & timber loft (6..9, roof y=1..2 = 2 rows)
            *sloped_roof("af_roof_thatch", 6, 1, 3, 2),
            *wall_rows("af_wall_adobe", 6, 3, 6, 3, ground_row=True),
            # Breezy clerestory ventilation louvers, rigging awning & wide boatyard bay
            p("af_win_breeze", 1, 3),
            p("af_win_louver", 3, 3),
            p("af_win_louver", 4, 3),
            p("af_win_louver", 7, 3),
            p("af_awning_teal_2x1", 3, 4),
            p("gl_door_loading_2x1", 1, 5),
            p("af_win_shop_2x1", 4, 5),
            p("af_door_arch_1x1", 7, 5),
        ],
    })

    # 9. Turquoise-shutter alley residence (5x7)
    buildings.append({
        "id": "m074_turquoise_alley_residence",
        "nameKo": "청록 덧문 골목 주택",
        "nameEn": "Turquoise-Shutter Alley Residence",
        "category": "residential",
        "style": "swahili-stone-town",
        "interior": "alley_residence",
        "width": 5,
        "height": 7,
        "doorEvents": [{"x": 2, "y": 6, "w": 1, "h": 1}],
        "tags": [
            "골목주택", "청록덧문", "스톤타운", "잔지바르", "산호석집",
            "alley-house", "turquoise-shutter", "stone-town", "zanzibar", "residential",
        ],
        "stamps": [
            # Narrow tall whitewashed Stone Town alley residence (0..5, deck y=0..1 = 2 rows)
            deck("af_deck_white", 0, 0, 5, 2),
            *wall_rows("af_wall_white", 0, 2, 7, 5, ground_row=True),
            # Grounded poly water tank & dish on roof terrace
            p("af_prop_water_tank", 1, 1),
            p("af_prop_sat_dish", 3, 1),
            # Signature turquoise louvered shutters & carved mashrabiya bay
            p("m074_win_turquoise_louver_1x1", 1, 2),
            p("m074_win_turquoise_louver_1x1", 3, 2),
            p("gl_win_mashrabiya", 2, 4),
            p("af_win_louver", 1, 4),
            p("af_door_arch_1x1", 2, 6),
        ],
    })

    # 10. Indian-Ocean textile & kanga shop (7x6)
    buildings.append({
        "id": "m074_kanga_textile_shop",
        "nameKo": "인도양 캉가 직물 상점",
        "nameEn": "Indian-Ocean Textile & Kanga Shop",
        "category": "commercial",
        "style": "swahili-bazaar",
        "interior": "textile_shop",
        "width": 7,
        "height": 6,
        "doorEvents": [{"x": 2, "y": 5, "w": 2, "h": 1}],
        "tags": [
            "캉가상점", "직물가게", "인도양", "스와힐리바자르", "잔지바르",
            "kanga", "textile-shop", "indian-ocean", "bazaar", "zanzibar", "swahili",
        ],
        "stamps": [
            # Main blue-tin vibrant spice-orange shop block (0..5, roof y=0..1 = 2 rows)
            *sloped_roof("af_roof_tin_blue", 0, 0, 5, 2),
            *wall_rows("af_wall_bokaap_orange", 0, 2, 6, 5, ground_row=True),
            # Right stepped whitewashed tailoring annex (5..7, deck y=1..2 = 2 rows)
            deck("af_deck_white", 5, 1, 2, 2),
            *wall_rows("af_wall_white", 5, 3, 6, 2, ground_row=True),
            # Upper carved balcony, colorful awnings, kanga rack & carved door
            p("m074_win_zanzibar_balc_2x1", 1, 2),
            p("m074_win_turquoise_louver_1x1", 5, 3),
            p("af_awning_teal_2x1", 0, 4),
            p("af_awning_yellow_2x1", 2, 4),
            p("m074_prop_spice_kanga_stall_2x1", 0, 5),
            p("af_door_carved_2x1", 2, 5),
            p("af_win_shop_2x1", 5, 5),
        ],
    })

    # 11. Swahili art & woodcarving gallery (8x7)
    buildings.append({
        "id": "m074_swahili_woodcarving_gallery",
        "nameKo": "스와힐리 목각·미술 갤러리",
        "nameEn": "Swahili Art & Woodcarving Gallery",
        "category": "cultural",
        "style": "swahili-stone-town",
        "interior": "art_gallery",
        "width": 8,
        "height": 7,
        "doorEvents": [{"x": 2, "y": 6, "w": 2, "h": 1}],
        "tags": [
            "목각갤러리", "미술관", "스와힐리예술", "조각공방", "잔지바르", "스톤타운",
            "woodcarving", "art-gallery", "swahili-art", "cultural", "zanzibar", "stone-town",
        ],
        "stamps": [
            # Left sandstone sunlit gallery hall (0..5, deck y=0..1 = 2 rows)
            deck("af_deck_ochre", 0, 0, 5, 2),
            *wall_rows("gl_wall_sandstone", 0, 2, 7, 5, ground_row=True),
            # Right terracotta-roofed woodcarving studio wing (5..8, roof y=1..2 = 2 rows)
            *sloped_roof("af_roof_terra", 5, 1, 3, 2),
            *wall_rows("af_wall_white", 5, 3, 7, 3, ground_row=True),
            # Natural studio skylight grounded on gallery terrace
            p("gl_prop_skylight_2x1", 1, 1),
            # Carved balcony, gallery arches, craft display & baraza entrance
            p("m074_win_zanzibar_balc_2x1", 1, 3),
            p("gl_win_arched", 4, 3),
            p("m074_win_turquoise_louver_1x1", 6, 4),
            p("af_awning_red_2x1", 5, 5),
            p("m074_door_swahili_baraza_2x1", 2, 6),
            p("m074_prop_spice_kanga_stall_2x1", 5, 6),
        ],
    })

    # 12. Historic stone clock-tower house (6x10)
    buildings.append({
        "id": "m074_stone_clock_tower_house",
        "nameKo": "고풍 석조 시계탑 하우스",
        "nameEn": "Historic Stone Clock-Tower House",
        "category": "landmark",
        "style": "swahili-stone-town",
        "interior": "clock_tower_house",
        "width": 6,
        "height": 10,
        "doorEvents": [{"x": 2, "y": 9, "w": 2, "h": 1}],
        "tags": [
            "시계탑", "석조시계탑", "스톤타운", "잔지바르", "랜드마크", "역사건축",
            "clock-tower", "historic", "stone-town", "zanzibar", "landmark", "swahili",
        ],
        "stamps": [
            # Tall slender coral-limestone clock-tower residence (0..6, deck y=0..2 = 3 rows)
            deck("gl_deck_sand", 0, 0, 6, 3),
            *wall_rows("gl_wall_sandstone", 0, 3, 10, 6, ground_row=True),
            # Grounded Zanzibar Beit al-Ajaib style stone clock cupola centered on deck
            p("m074_prop_clock_cupola_2x2", 2, 0),
            # Stacked ceremonial arches, carved teak balcony & mashrabiya lattice
            p("af_win_arch_maghreb", 1, 3),
            p("af_win_arch_maghreb", 4, 3),
            p("m074_win_zanzibar_balc_2x1", 2, 5),
            p("gl_win_mashrabiya", 1, 7),
            p("gl_win_mashrabiya", 4, 7),
            p("m074_door_swahili_baraza_2x1", 2, 9),
        ],
    })

    # 13. Palm-shaded courtyard tea house (8x6)
    buildings.append({
        "id": "m074_palm_courtyard_teahouse",
        "nameKo": "야자 그늘 중정 찻집",
        "nameEn": "Palm-Shaded Courtyard Tea House",
        "category": "dining",
        "style": "swahili-lamu",
        "interior": "courtyard_teahouse",
        "width": 8,
        "height": 6,
        "doorEvents": [{"x": 3, "y": 5, "w": 2, "h": 1}],
        "tags": [
            "중정찻집", "야자그늘", "티하우스", "마쿠티", "라무", "잔지바르",
            "tea-house", "courtyard", "palm-shaded", "makuti", "lamu", "swahili",
        ],
        "stamps": [
            # Central warm adobe tea pavilion (2..6, deck y=0..1 = 2 rows)
            deck("af_deck_white", 2, 0, 4, 2),
            *wall_rows("af_wall_adobe", 2, 2, 6, 4, ground_row=True),
            # Symmetrical flanking makuti palm-thatch garden wings (0..2 & 6..8, roof y=1..2 = 2 rows)
            *sloped_roof("af_roof_thatch", 0, 1, 2, 2),
            *wall_rows("af_wall_white", 0, 3, 6, 2, ground_row=True),
            *sloped_roof("af_roof_thatch", 6, 1, 2, 2),
            *wall_rows("af_wall_white", 6, 3, 6, 2, ground_row=True),
            # Rooftop makuti shaded tea terrace pergola centered on deck
            p("m074_prop_makuti_pergola_2x1", 3, 0),
            # Arched tea-house lattice, turquoise shutters & shaded carved entry
            p("af_win_arch_maghreb", 3, 2),
            p("af_win_arch_maghreb", 4, 2),
            p("m074_win_turquoise_louver_1x1", 0, 4),
            p("m074_win_turquoise_louver_1x1", 7, 4),
            p("af_awning_yellow_2x1", 3, 4),
            p("af_door_carved_2x1", 3, 5),
        ],
    })

    # 14. Modern coral-stone eco-villa (9x7)
    buildings.append({
        "id": "m074_modern_coral_ecovilla",
        "nameKo": "모던 산호석 에코 빌라",
        "nameEn": "Modern Coral-Stone Eco-Villa",
        "category": "residential",
        "style": "swahili-modern-eco",
        "interior": "eco_villa",
        "width": 9,
        "height": 7,
        "doorEvents": [
            {"x": 2, "y": 6, "w": 2, "h": 1},
            {"x": 6, "y": 6, "w": 2, "h": 1},
        ],
        "tags": [
            "에코빌라", "모던산호석", "해안빌라", "태양광", "잔지바르리조트",
            "eco-villa", "modern-coral", "solar", "coastal-villa", "zanzibar", "swahili",
        ],
        "stamps": [
            # Left 2-story clean whitewashed coral-stone main volume (0..5, deck y=0..1 = 2 rows)
            deck("af_deck_white", 0, 0, 5, 2),
            *wall_rows("af_wall_white", 0, 2, 7, 5, ground_row=True),
            # Right stepped glass-walled oceanfront lounge terrace wing (5..9, deck y=2..3 = 2 rows)
            deck("af_deck_conc", 5, 2, 4, 2),
            *wall_rows("af_wall_glass", 5, 4, 7, 4, ground_row=True),
            # Grounded solar array on main deck + makuti shade pergola on lower lounge terrace
            p("af_prop_solar_2x1", 1, 0),
            p("m074_prop_makuti_pergola_2x1", 6, 2),
            # Tropical modernist concrete breeze-blocks, ribbon glass & sliding patio doors
            p("af_win_breeze", 1, 3),
            p("af_win_breeze", 2, 3),
            p("af_win_louver", 3, 3),
            p("gl_win_ribbon", 6, 4),
            p("gl_win_ribbon", 7, 4),
            p("af_door_glass_2x1", 2, 6),
            p("af_door_glass_2x1", 6, 6),
        ],
    })

    # 15. Coastal diving & boat-charter house (7x6)
    buildings.append({
        "id": "m074_diving_boat_charter",
        "nameKo": "해안 다이빙·보트 차터 하우스",
        "nameEn": "Coastal Diving & Boat-Charter House",
        "category": "commercial",
        "style": "swahili-coastal",
        "interior": "diving_center",
        "width": 7,
        "height": 6,
        "doorEvents": [
            {"x": 1, "y": 5, "w": 2, "h": 1},
            {"x": 5, "y": 5, "w": 1, "h": 1},
        ],
        "tags": [
            "다이빙센터", "보트차터", "해양레저", "인도양", "잔지바르", "몸바사",
            "diving", "boat-charter", "marine", "coastal", "zanzibar", "mombasa",
        ],
        "stamps": [
            # Coastal turquoise-plaster marine center under blue corrugated tin (0..7, roof y=0..1 = 2 rows)
            *sloped_roof("af_roof_tin_blue", 0, 0, 7, 2),
            *wall_rows("af_wall_bokaap_teal", 0, 2, 6, 7, ground_row=True),
            # Bright coastal signage, slatted louvers, dive-gear shutter bay & booking door
            p("af_sign_market_2x1", 1, 2),
            p("af_win_casement_lit", 4, 2),
            p("af_win_louver", 5, 2),
            p("af_awning_yellow_2x1", 1, 4),
            p("af_awning_teal_2x1", 4, 4),
            p("af_door_shutter_2x1", 1, 5),
            p("af_door_arch_1x1", 5, 5),
        ],
    })

    # 16. Twin-bay Stone Town bazaar row (13x7)
    buildings.append({
        "id": "m074_stone_town_bazaar_row",
        "nameKo": "스톤타운 쌍둥이 바자르 열",
        "nameEn": "Twin-Bay Stone Town Bazaar Row",
        "category": "market",
        "style": "swahili-bazaar",
        "interior": "bazaar_row",
        "width": 13,
        "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 2, "h": 1},
            {"x": 5, "y": 6, "w": 2, "h": 1},
            {"x": 11, "y": 6, "w": 1, "h": 1},
        ],
        "tags": [
            "바자르", "스톤타운상가", "시장열", "향신료시장", "캉가", "잔지바르",
            "bazaar", "market-row", "stone-town", "zanzibar", "swahili", "shophouse",
        ],
        "stamps": [
            # Left warm-ochre spice-merchant bay under rusted tin (0..4, roof y=0..1 = 2 rows)
            *sloped_roof("af_roof_tin_rust", 0, 0, 4, 2),
            *wall_rows("af_wall_adobe", 0, 2, 7, 4, ground_row=True),
            # Center whitewashed coral-stone fabric bazaar bay (4..9, deck y=0..1 = 2 rows)
            deck("af_deck_white", 4, 0, 5, 2),
            *wall_rows("af_wall_white", 4, 2, 7, 5, ground_row=True),
            # Right blue-tin coastal copperware & kanga bay (9..13, roof y=0..1 = 2 rows)
            *sloped_roof("af_roof_tin_blue", 9, 0, 4, 2),
            *wall_rows("gl_wall_sandstone", 9, 2, 7, 4, ground_row=True),
            # Grounded water tank & solar collector on center terrace deck
            p("af_prop_water_tank", 5, 1),
            p("af_prop_solar_2x1", 6, 1),
            # Twin carved verandahs, bustling colored awnings & street spice/kanga displays
            p("m074_win_zanzibar_balc_2x1", 1, 3),
            p("m074_win_zanzibar_balc_2x1", 5, 3),
            p("m074_win_turquoise_louver_1x1", 8, 3),
            p("af_win_arch_maghreb", 10, 3),
            p("m074_win_turquoise_louver_1x1", 11, 3),
            p("af_awning_red_2x1", 1, 5),
            p("af_awning_yellow_2x1", 5, 5),
            p("af_awning_teal_2x1", 7, 5),
            p("af_awning_red_2x1", 9, 5),
            p("gl_door_souq_2x1", 1, 6),
            p("af_door_carved_2x1", 5, 6),
            p("m074_prop_spice_kanga_stall_2x1", 7, 6),
            p("m074_prop_spice_kanga_stall_2x1", 9, 6),
            p("af_door_arch_1x1", 11, 6),
        ],
    })

    # 17. Narrow alley spice apothecary (5x6)
    buildings.append({
        "id": "m074_alley_spice_apothecary",
        "nameKo": "좁은 골목 향신료 약방",
        "nameEn": "Narrow Alley Spice Apothecary",
        "category": "commercial",
        "style": "swahili-bazaar",
        "interior": "spice_apothecary",
        "width": 5,
        "height": 6,
        "doorEvents": [{"x": 3, "y": 5, "w": 1, "h": 1}],
        "tags": [
            "향신료약방", "골목상점", "정향", "허브가게", "스톤타운", "잔지바르",
            "apothecary", "spice-shop", "narrow-alley", "stone-town", "zanzibar", "swahili",
        ],
        "stamps": [
            # Intimate narrow coral-stone spice shop under terracotta roof (0..5, roof y=0..1 = 2 rows)
            *sloped_roof("af_roof_terra", 0, 0, 5, 2),
            *wall_rows("gl_wall_sandstone", 0, 2, 6, 5, ground_row=True),
            # Mashrabiya lattice, turquoise shutter, crimson awning, spice stall & arched door
            p("gl_win_mashrabiya", 1, 2),
            p("m074_win_turquoise_louver_1x1", 3, 2),
            p("af_awning_red_2x1", 1, 4),
            p("m074_prop_spice_kanga_stall_2x1", 0, 5),
            p("af_door_arch_1x1", 3, 5),
        ],
    })

    # 18. Seafront stone palace annex (10x8)
    buildings.append({
        "id": "m074_seafront_palace_annex",
        "nameKo": "해안 석조 궁전 별관",
        "nameEn": "Seafront Stone Palace Annex",
        "category": "cultural",
        "style": "swahili-sultanate",
        "interior": "palace_annex",
        "width": 10,
        "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 1, "h": 1},
            {"x": 4, "y": 7, "w": 2, "h": 1},
            {"x": 8, "y": 7, "w": 1, "h": 1},
        ],
        "tags": [
            "술탄궁전", "해안궁전", "석조별관", "돔지붕", "잔지바르", "오만양식",
            "palace-annex", "sultan-palace", "seafront", "dome", "zanzibar", "swahili",
        ],
        "stamps": [
            # Regal whitewashed sultanate palace terrace block (0..10, deck y=0..2 = 3 rows)
            deck("af_deck_white", 0, 0, 10, 3),
            *wall_rows("gl_wall_civic_white", 0, 3, 8, 10, ground_row=True),
            # Grounded whitewashed koubba dome & flanking north-parapet crenellated battlements
            p("af_prop_dome_2x2", 4, 0),
            p("af_prop_crenel_2x1", 1, 0),
            p("af_prop_crenel_2x1", 7, 0),
            # Grand upper arched arcade, twin carved balconies & triple royal portals
            p("af_win_arch_maghreb", 1, 3),
            p("af_win_arch_maghreb", 3, 3),
            p("af_win_arch_maghreb", 6, 3),
            p("af_win_arch_maghreb", 8, 3),
            p("m074_win_zanzibar_balc_2x1", 1, 5),
            p("gl_win_arched", 4, 5),
            p("gl_win_arched", 5, 5),
            p("m074_win_zanzibar_balc_2x1", 7, 5),
            p("af_door_arch_1x1", 1, 7),
            p("m074_door_swahili_baraza_2x1", 4, 7),
            p("af_door_arch_1x1", 8, 7),
        ],
    })

    # 19. Rooftop-lounge oceanfront hotel (10x9)
    buildings.append({
        "id": "m074_oceanfront_rooftop_hotel",
        "nameKo": "루프탑 라운지 오션프론트 호텔",
        "nameEn": "Rooftop-Lounge Oceanfront Hotel",
        "category": "lodging",
        "style": "swahili-resort",
        "interior": "oceanfront_hotel",
        "width": 10,
        "height": 9,
        "doorEvents": [{"x": 4, "y": 8, "w": 2, "h": 1}],
        "tags": [
            "오션프론트호텔", "루프탑라운지", "잔지바르리조트", "해변호텔", "마쿠티라운지",
            "oceanfront-hotel", "rooftop-lounge", "resort", "zanzibar", "swahili", "lodging",
        ],
        "stamps": [
            # Tall central sea-view whitewashed tower (2..8, deck y=0..2 = 3 rows)
            deck("af_deck_white", 2, 0, 6, 3),
            *wall_rows("af_wall_white", 2, 3, 9, 6, ground_row=True),
            # Left stepped coral-stone suite wing (0..2, deck y=3..4 = 2 rows)
            deck("gl_deck_sand", 0, 3, 2, 2),
            *wall_rows("gl_wall_sandstone", 0, 5, 9, 2, ground_row=True),
            # Right stepped coastal-teal spa wing (8..10, deck y=3..4 = 2 rows)
            deck("af_deck_white", 8, 3, 2, 2),
            *wall_rows("af_wall_bokaap_teal", 8, 5, 9, 2, ground_row=True),
            # Twin sunset makuti rooftop lounge pergolas + HVAC unit on solid terrace
            p("m074_prop_makuti_pergola_2x1", 2, 0),
            p("m074_prop_makuti_pergola_2x1", 6, 0),
            p("af_prop_hvac", 4, 1),
            # Sea-view balconies, lit guestrooms, breeze blocks & glazed lobby entry
            p("m074_win_zanzibar_balc_2x1", 4, 3),
            p("af_win_casement_lit", 2, 3),
            p("af_win_casement_lit", 7, 3),
            p("m074_win_turquoise_louver_1x1", 0, 5),
            p("af_win_breeze", 2, 5),
            p("m074_win_zanzibar_balc_2x1", 4, 5),
            p("af_win_breeze", 7, 5),
            p("m074_win_turquoise_louver_1x1", 8, 5),
            p("af_win_casement_lit", 0, 7),
            p("af_awning_teal_2x1", 4, 7),
            p("af_win_casement_lit", 8, 7),
            p("af_door_glass_2x1", 4, 8),
        ],
    })

    # 20. Grand Zanzibar House-of-Wonders inspired landmark (12x10)
    buildings.append({
        "id": "m074_house_of_wonders_landmark",
        "nameKo": "그랜드 잔지바르 경이의 집 랜드마크",
        "nameEn": "Grand Zanzibar House-of-Wonders Inspired Landmark",
        "category": "landmark",
        "style": "swahili-sultanate-landmark",
        "interior": "house_of_wonders",
        "width": 12,
        "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 5, "y": 9, "w": 2, "h": 1},
            {"x": 9, "y": 9, "w": 2, "h": 1},
        ],
        "tags": [
            "경이의집", "베이트알아자이브", "잔지바르랜드마크", "스톤타운궁전", "시계탑궁전", "박물관",
            "house-of-wonders", "beit-al-ajaib", "zanzibar", "stone-town", "landmark", "palace", "museum",
        ],
        "stamps": [
            # Central monumental whitewashed coral ceremonial palace (3..9, deck y=0..2 = 3 rows)
            deck("af_deck_white", 3, 0, 6, 3),
            *wall_rows("gl_wall_civic_white", 3, 3, 10, 6, ground_row=True),
            # Symmetrical flanking sandstone seafront verandah wings (0..3 & 9..12, deck y=2..3 = 2 rows)
            deck("gl_deck_sand", 0, 2, 3, 2),
            *wall_rows("gl_wall_sandstone", 0, 4, 10, 3, ground_row=True),
            deck("gl_deck_sand", 9, 2, 3, 2),
            *wall_rows("gl_wall_sandstone", 9, 4, 10, 3, ground_row=True),
            # Signature Beit al-Ajaib dead-center clock-tower cupola + symmetrical rooftop battlements
            p("m074_prop_clock_cupola_2x2", 5, 0),
            p("af_prop_crenel_2x1", 3, 0),
            p("af_prop_crenel_2x1", 7, 0),
            p("af_prop_crenel_2x1", 0, 2),
            p("af_prop_crenel_2x1", 10, 2),
            # Grand multi-tier wrap-around Zanzibar carved verandahs & arched royal colonnades
            p("m074_win_zanzibar_balc_2x1", 3, 3),
            p("m074_win_zanzibar_balc_2x1", 7, 3),
            p("af_win_arch_maghreb", 1, 5),
            p("gl_win_arched", 3, 5),
            p("gl_win_arched", 5, 5),
            p("gl_win_arched", 6, 5),
            p("gl_win_arched", 8, 5),
            p("af_win_arch_maghreb", 10, 5),
            p("gl_sign_civic_2x1", 5, 6),
            p("m074_win_zanzibar_balc_2x1", 0, 7),
            p("m074_win_turquoise_louver_1x1", 3, 7),
            p("m074_win_turquoise_louver_1x1", 8, 7),
            p("m074_win_zanzibar_balc_2x1", 10, 7),
            # Monumental triple carved timber portals with coral-stone baraza benches
            p("af_door_carved_2x1", 1, 9),
            p("m074_door_swahili_baraza_2x1", 5, 9),
            p("af_door_carved_2x1", 9, 9),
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
