"""Pack `m058_sea_cbd_malls` — Global Modern 2,000 Catalog (`modern_city`, region=`sea`).

Authors 6 bespoke Singapore / Bangkok / Kuala Lumpur / Jakarta CBD architectural 16px modular parts
(`m058_*`) and compiles 20 distinct Southeast Asian glass skyscrapers, biophilic eco-towers,
luxury mega-malls, skybar hotels, convention centers, and ASEAN landmark towers into:
  `tiledata/modern-city/global2000/packs/m058_sea_cbd_malls/`.

Strict invariants:
  - Locked `fable-city.json` palette (pv=0, av=0, #000000=0px, dark0Ratio <= 0.32)
  - True 2-layer RPG Maker cell compilation (0px diff vs flat)
  - >= 2 roof rows on every roof/terrace mass, grounded props only on solid roof cells
  - Zero floating 8-connected components, non-overlapping openings, flush bottom-row doorEvents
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

PACK_ID = "m058_sea_cbd_malls"
PACK_CODE = "m058"
REGION = "sea"
PACK_TITLE = "동남아 CBD 유리타워·쇼핑몰 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# 6 Bespoke Southeast Asian CBD / Mega-Mall / Biophilic Tower Parts (`m058_*`)
# ---------------------------------------------------------------------------

def make_m058_door_mall_atrium_3x1() -> Image.Image:
    """48x16 Singapore / Bangkok luxury mega-mall & 5-star hotel porte-cochere glass portal."""
    im = Image.new("RGBA", (48, 16), TRANSPARENT)
    st0, st1, st2, st3, st4, st5 = (
        rc("steel", 0), rc("steel", 1), rc("steel", 2),
        rc("steel", 3), rc("steel", 4), rc("steel", 5),
    )
    g1, g2, g3, g4, g5, g6 = (
        rc("glass", 1), rc("glass", 2), rc("glass", 3),
        rc("glass", 4), rc("glass", 5), rc("glass", 6),
    )
    tl2, tl3, tl4 = rc("teal", 2), rc("teal", 3), rc("teal", 4)
    nv0, nv1 = rc("navy", 0), rc("navy", 1)
    gd_lo, gd_mid, gd_hi = rc("rooftile", 3), rc("yellow", 4), rc("cream", 5)
    warm_lo, warm_hi = rc("orange", 3), rc("yellow", 5)
    cw3, cw5 = rc("coolwhite", 3), rc("coolwhite", 5)
    fg2, fg4 = rc("foliage", 2), rc("foliage", 4)

    # Outer sleek bronze-champagne & teal-steel porte-cochere portal frame
    _fill(im, 2, 1, 46, 16, st1)
    _fill(im, 2, 1, 46, 4, gd_mid)
    _fill(im, 3, 1, 45, 2, gd_hi)
    _fill(im, 3, 3, 45, 4, gd_lo)
    # Recessed ceiling downlight dots across luxury canopy soffit
    for lx in range(6, 43, 6):
        _set(im, lx, 2, rc("white", 6))
        _set(im, lx + 1, 2, warm_hi)

    # Left & right flanking automatic sliding glass bays (x=5..16, x=32..43)
    for bx0, bx1 in ((5, 16), (32, 43)):
        _fill(im, bx0, 4, bx1, 14, nv1)
        _fill(im, bx0 + 1, 4, bx1 - 1, 14, tl2)
        _fill(im, bx0 + 2, 5, bx1 - 2, 12, g3)
        _fill(im, bx0 + 3, 6, bx1 - 3, 11, warm_lo)
        _fill(im, bx0 + 4, 7, bx1 - 4, 10, warm_hi)
        for k in range(5):
            _set(im, bx0 + 1 + k, 10 - k, g5)
            _set(im, bx0 + 2 + k, 10 - k, g4)
        mid_x = (bx0 + bx1) // 2
        _fill(im, mid_x, 4, mid_x + 1, 14, st2)
        _fill(im, mid_x - 1, 9, mid_x, 11, gd_hi)
        _fill(im, mid_x + 1, 9, mid_x + 2, 11, gd_hi)

    # Central double-height glowing mall atrium sliding vestibule (x=16..32)
    _fill(im, 16, 3, 32, 15, st1)
    _fill(im, 17, 4, 31, 14, nv0)
    _fill(im, 17, 3, 31, 5, tl3)
    _fill(im, 19, 3, 29, 4, tl4)
    _fill(im, 18, 5, 23, 14, g2)
    _fill(im, 25, 5, 30, 14, g2)
    _fill(im, 20, 6, 28, 13, warm_lo)
    _fill(im, 22, 6, 26, 12, warm_hi)
    _fill(im, 23, 5, 25, 14, gd_mid)
    _fill(im, 24, 5, 25, 14, gd_hi)
    for k in range(5):
        _set(im, 18 + k, 11 - k, g6)
        _set(im, 25 + k, 11 - k, g5)
    _fill(im, 19, 10, 22, 11, gd_hi)
    _fill(im, 26, 10, 29, 11, gd_hi)

    # Flanking bronze columns with subtle tropical planter greenery base
    _fill(im, 2, 4, 5, 14, st3)
    _fill(im, 2, 4, 3, 14, st5)
    _fill(im, 43, 4, 46, 14, st2)
    _fill(im, 45, 4, 46, 14, st4)
    _fill(im, 3, 11, 5, 14, fg2)
    _set(im, 3, 11, fg4)
    _fill(im, 43, 11, 45, 14, fg2)
    _set(im, 44, 11, fg4)

    # Flush polished marble lobby threshold at y=14..15
    _fill(im, 2, 14, 46, 15, cw5)
    _fill(im, 2, 15, 46, 16, cw3)
    _fill(im, 16, 14, 32, 15, rc("white", 6))
    return im


def make_m058_win_biophilic_2x1() -> Image.Image:
    """32x16 Singapore / KL biophilic skyscraper curtain-wall glass bay with sky-terrace greenery."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st0, st1, st2, st4, st5 = (
        rc("steel", 0), rc("steel", 1), rc("steel", 2), rc("steel", 4), rc("steel", 5),
    )
    g2, g3, g4, g5, g6 = (
        rc("glass", 2), rc("glass", 3), rc("glass", 4), rc("glass", 5), rc("glass", 6),
    )
    tl2, tl3, tl4 = rc("teal", 2), rc("teal", 3), rc("teal", 4)
    bl2 = rc("blue", 2)
    f1, f2, f3, f4, f5 = (
        rc("foliage", 1), rc("foliage", 2), rc("foliage", 3), rc("foliage", 4), rc("foliage", 5),
    )
    lw4, lw5 = rc("lawn", 4), rc("lawn", 5)
    c3, c5 = rc("concrete", 3), rc("concrete", 5)

    # Sleek aluminum structural louver frame
    _fill(im, 1, 1, 31, 15, st1)
    _fill(im, 1, 1, 31, 2, st0)
    _fill(im, 1, 14, 31, 15, c5)

    # Tropical turquoise-cyan curtain wall glazing
    _fill(im, 2, 2, 30, 6, bl2)
    _fill(im, 2, 6, 30, 11, tl2)
    _fill(im, 2, 11, 30, 14, g2)

    # Crisp diagonal tropical sky sheen bands
    for y in range(2, 12):
        for x in range(2, 30):
            d = x + y
            if d in (8, 9, 21, 22):
                _set(im, x, y, g6 if y < 6 else g5)
            elif d in (10, 23):
                _set(im, x, y, tl4 if y < 8 else g4)
            elif d in (11, 24, 31):
                _set(im, x, y, tl3)

    # Vertical sun-shading aluminum mullions
    for mx in (10, 21):
        _fill(im, mx, 2, mx + 1, 13, st1)
        _fill(im, mx + 1, 2, mx + 2, 13, st4)
    _fill(im, 2, 6, 30, 7, st2)

    # Biophilic cantilevered sky-planter ledge along bottom (y=11..15) with cascading tropical foliage
    _fill(im, 2, 13, 30, 15, c3)
    _fill(im, 2, 13, 30, 14, c5)
    # Lush cascading green vines & tropical shrubs
    for gx, gw in ((2, 7), (12, 8), (23, 7)):
        _fill(im, gx, 10, gx + gw, 14, f2)
        _fill(im, gx + 1, 9, gx + gw - 1, 13, f3)
        _fill(im, gx + 2, 9, gx + gw - 2, 11, f4)
        _set(im, gx + 2, 9, lw5)
        _set(im, gx + gw - 3, 10, f5)
        _set(im, gx + 1, 12, f1)
        _set(im, gx + gw - 2, 13, lw4)
    # Subtle hanging leaf tips over planter rim
    for hx in (4, 7, 14, 17, 25, 28):
        _set(im, hx, 14, f3)
    return im


def make_m058_win_mall_display_2x1() -> Image.Image:
    """32x16 Bangkok Siam / Orchard Road luxury flagship mall illuminated display window."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st0, st1, st3, st5 = rc("steel", 0), rc("steel", 1), rc("steel", 3), rc("steel", 5)
    gd_lo, gd_mid, gd_hi = rc("rooftile", 3), rc("yellow", 4), rc("cream", 5)
    nv0, nv1 = rc("navy", 0), rc("navy", 1)
    g3, g5, g6 = rc("glass", 3), rc("glass", 5), rc("glass", 6)
    warm_lo, warm_mid, warm_hi = rc("orange", 3), rc("yellow", 4), rc("cream", 6)
    pk4, tl4 = rc("pink", 4), rc("teal", 4)
    cw4, cw5 = rc("coolwhite", 4), rc("coolwhite", 5)

    # Outer champagne-gold luxury boutique frame
    _fill(im, 1, 1, 31, 15, st1)
    _fill(im, 1, 1, 31, 2, gd_hi)
    _fill(im, 1, 2, 31, 3, gd_mid)
    _fill(im, 1, 14, 31, 15, st3)

    # Two warm luxury display showcases (x=2..15, x=17..30)
    for sx0, sx1, accent in ((2, 15, pk4), (17, 30, tl4)):
        _fill(im, sx0, 3, sx1, 14, nv1)
        _fill(im, sx0 + 1, 4, sx1 - 1, 13, warm_lo)
        _fill(im, sx0 + 2, 4, sx1 - 2, 11, warm_mid)
        _fill(im, sx0 + 3, 4, sx1 - 3, 8, warm_hi)
        # Ceiling gallery spotlight dots
        _set(im, sx0 + 3, 3, rc("white", 6))
        _set(im, sx1 - 4, 3, rc("white", 6))
        # Boutique display plinth & featured mannequin/fashion silhouette
        _fill(im, sx0 + 4, 11, sx1 - 4, 13, cw5)
        _fill(im, sx0 + 4, 12, sx1 - 4, 13, cw4)
        _fill(im, sx0 + 5, 7, sx1 - 5, 11, accent)
        _set(im, sx0 + 6, 6, gd_hi)
        # Crisp diagonal glass sheen over warm showcase
        for k in range(5):
            _set(im, sx0 + 1 + k, 8 - k, g6 if k < 2 else g5)
            _set(im, sx0 + 2 + k, 9 - k, g3)

    # Central brushed-gold vertical mullion
    _fill(im, 15, 2, 17, 14, gd_lo)
    _fill(im, 16, 2, 17, 14, gd_hi)
    _fill(im, 1, 14, 31, 15, st5)
    return im


def make_m058_sign_asean_led_3x1() -> Image.Image:
    """48x16 Bangkok / Orchard / Bukit Bintang giant tropical CBD mall curved LED billboard."""
    im = Image.new("RGBA", (48, 16), TRANSPARENT)
    st0, st1, st3, st5 = rc("steel", 0), rc("steel", 1), rc("steel", 3), rc("steel", 5)
    nv0, nv1, nv2 = rc("navy", 0), rc("navy", 1), rc("navy", 2)
    tl3, tl4, tl5 = rc("teal", 3), rc("teal", 4), rc("teal", 5)
    yl4, yl5 = rc("yellow", 4), rc("yellow", 5)
    or4, pk4, pk5 = rc("orange", 4), rc("pink", 4), rc("pink", 5)
    g5, wh = rc("glass", 5), rc("white", 6)

    # Sleek curved metallic bezel
    _fill(im, 1, 1, 47, 15, st1)
    _fill(im, 2, 1, 46, 2, st5)
    _fill(im, 2, 14, 46, 15, st0)

    # Deep sapphire LED display background with subtle horizontal scanlines
    _fill(im, 2, 2, 46, 14, nv0)
    for y in range(2, 14, 2):
        _fill(im, 2, y, 46, y + 1, nv1)

    # Left glowing golden orchid/lotus luxury emblem (x=4..12, y=3..13)
    _fill(im, 4, 4, 12, 12, tl3)
    _fill(im, 5, 5, 11, 11, tl4)
    _fill(im, 6, 4, 10, 12, yl4)
    _fill(im, 7, 5, 9, 11, yl5)
    _set(im, 8, 7, wh)
    _set(im, 6, 7, pk5)
    _set(im, 10, 7, pk5)

    # Center vibrant multi-tone retail headline blocks (Orchard / Siam mall branding)
    blocks = [
        (14, 4, 19, 7, yl5),
        (20, 4, 26, 7, wh),
        (27, 4, 32, 7, pk5),
        (33, 4, 37, 7, tl5),
        # Lower glowing turquoise/gold promotional ticker
        (14, 9, 18, 12, g5),
        (19, 9, 24, 12, tl4),
        (25, 9, 30, 12, or4),
        (31, 9, 37, 12, yl4),
    ]
    for x0, y0, x1, y1, col in blocks:
        _fill(im, x0, y0, x1, y1, col)
        _set(im, x0 + 1, y0 + 1, nv0)

    # Right vibrant magenta-gold fashion wave graphic (x=39..45)
    _fill(im, 39, 4, 45, 12, pk4)
    _fill(im, 40, 5, 44, 11, or4)
    _fill(im, 41, 6, 43, 10, yl5)
    _set(im, 42, 7, wh)
    _fill(im, 39, 12, 45, 13, nv2)

    # Side mounting brackets
    _fill(im, 1, 4, 2, 12, st3)
    _fill(im, 46, 4, 47, 12, st3)
    return im


def make_m058_prop_skybar_pool_3x2() -> Image.Image:
    """48x32 Singapore / Bangkok rooftop infinity sky-pool, teak deck & tropical skybar terrace.

    Single 8-connected component, grounded cleanly onto >=2 solid roof rows.
    """
    im = Image.new("RGBA", (48, 32), TRANSPARENT)
    c1, c3, c4, c5 = rc("concrete", 1), rc("concrete", 3), rc("concrete", 4), rc("concrete", 5)
    w1, w2, w3, w4 = rc("wood", 1), rc("wood", 2), rc("wood", 3), rc("wood", 4)
    tl2, tl3, tl4, tl5 = rc("teal", 2), rc("teal", 3), rc("teal", 4), rc("teal", 5)
    g3, g4, g5, g6 = rc("glass", 3), rc("glass", 4), rc("glass", 5), rc("glass", 6)
    f1, f2, f3, f4, f5 = (
        rc("foliage", 1), rc("foliage", 2), rc("foliage", 3), rc("foliage", 4), rc("foliage", 5),
    )
    gd_mid, gd_hi = rc("yellow", 4), rc("cream", 5)
    or4, wh = rc("orange", 4), rc("white", 6)
    st1, st3, st5 = rc("steel", 1), rc("steel", 3), rc("steel", 5)

    # Grounded raised teak & limestone rooftop sky-deck platform (x=2..46, y=12..32)
    _fill(im, 2, 12, 46, 31, c3)
    _fill(im, 2, 12, 46, 13, c5)
    _fill(im, 2, 30, 46, 31, c1)
    _fill(im, 3, 31, 45, 32, st1)  # grounded contact base

    # Left & center shimmering turquoise infinity sky-pool (x=4..31, y=14..29)
    _fill(im, 4, 14, 31, 29, c5)  # crisp limestone pool coping
    _fill(im, 5, 15, 30, 28, tl3)
    _fill(im, 5, 15, 30, 17, tl2)  # deeper inner shadow along north wall
    _fill(im, 6, 17, 29, 26, tl4)
    _fill(im, 7, 19, 28, 25, g5)
    # Water caustic ripple highlights
    for ry, rx0, rx1 in ((18, 8, 15), (20, 16, 26), (22, 9, 19), (24, 15, 25), (26, 7, 14)):
        _fill(im, rx0, ry, rx1, ry + 1, g6)
    # Infinity front glass edge (x=5..30, y=28..30)
    _fill(im, 5, 28, 30, 30, g4)
    _fill(im, 6, 28, 29, 29, g6)

    # Right warm teak sundeck + lounge chaises & umbrella (x=31..45, y=14..30)
    _fill(im, 31, 14, 45, 30, w3)
    for tx in range(31, 45, 2):
        _fill(im, tx, 14, tx + 1, 30, w2)
    _fill(im, 31, 14, 45, 15, w4)
    _fill(im, 31, 29, 45, 30, w1)
    # Two cream resort sun-loungers
    for lx in (33, 39):
        _fill(im, lx, 18, lx + 4, 27, wh)
        _fill(im, lx, 18, lx + 4, 20, gd_hi)
        _fill(im, lx, 26, lx + 4, 27, c4)
    # Striped tropical parasol umbrella anchored at back of sundeck
    _fill(im, 35, 11, 43, 17, or4)
    _fill(im, 37, 11, 41, 17, wh)
    _fill(im, 36, 10, 42, 12, gd_hi)
    _set(im, 39, 9, gd_mid)
    _fill(im, 38, 17, 40, 19, st1)

    # Rear illuminated glass-and-gold skybar lounge canopy pavilion (x=6..34, y=3..14)
    _fill(im, 6, 5, 34, 14, st1)
    _fill(im, 5, 4, 35, 6, st5)
    _fill(im, 6, 3, 34, 5, gd_hi)
    _fill(im, 7, 6, 33, 13, g3)
    _fill(im, 9, 7, 31, 12, gd_mid)
    _fill(im, 12, 8, 28, 11, gd_hi)
    for px in (9, 17, 25, 32):
        _fill(im, px, 5, px + 1, 14, st3)
    # Bar counter strip inside pavilion
    _fill(im, 8, 11, 32, 13, w2)
    _fill(im, 8, 11, 32, 12, gd_hi)

    # Corner lush tropical rooftop palms integrated on deck edges (grounded onto platform)
    for px0 in (2, 41):
        _fill(im, px0, 7, px0 + 5, 13, f2)
        _fill(im, px0 + 1, 6, px0 + 4, 12, f4)
        _set(im, px0 + 2, 6, f5)
        _set(im, px0 + 1, 12, f1)
    return im


def make_m058_crown_asean_spire_3x2() -> Image.Image:
    """48x32 iconic KL / Singapore ASEAN crystalline stepped glass & champagne-gold skyscraper spire.

    Single 8-connected component, grounded cleanly onto >=2 solid roof rows.
    """
    im = Image.new("RGBA", (48, 32), TRANSPARENT)
    st0, st1, st2, st3, st4, st5 = (
        rc("steel", 0), rc("steel", 1), rc("steel", 2),
        rc("steel", 3), rc("steel", 4), rc("steel", 5),
    )
    cw4, cw5 = rc("coolwhite", 4), rc("coolwhite", 5)
    tl2, tl3, tl4 = rc("teal", 2), rc("teal", 3), rc("teal", 4)
    g2, g3, g4, g5, g6 = (
        rc("glass", 2), rc("glass", 3), rc("glass", 4), rc("glass", 5), rc("glass", 6),
    )
    gd_lo, gd_mid, gd_hi = rc("rooftile", 3), rc("yellow", 4), rc("cream", 5)
    rd4, rd5 = rc("red", 4), rc("aka", 4)
    wh = rc("white", 6)

    # Tier 1: Grounded lower faceted tropical-modern sky-crown drum (x=4..44, y=21..32)
    _fill(im, 4, 21, 44, 31, st2)
    _fill(im, 4, 21, 44, 22, cw5)
    _fill(im, 4, 22, 44, 23, gd_mid)
    _fill(im, 4, 30, 44, 31, st0)
    _fill(im, 5, 31, 43, 32, st1)  # grounded contact base
    _fill(im, 6, 23, 42, 30, tl2)
    _fill(im, 6, 23, 42, 27, g3)
    for x in range(8, 41, 4):
        _fill(im, x, 22, x + 1, 30, st1)
        _fill(im, x + 1, 22, x + 2, 30, cw4)
        _set(im, x + 2, 24, g5)

    # Tier 2: Tapered crystalline Petronas/Marina-inspired lantern (x=10..38, y=13..21)
    _fill(im, 10, 13, 38, 21, st3)
    _fill(im, 9, 13, 39, 14, gd_hi)
    _fill(im, 10, 14, 38, 15, gd_lo)
    _fill(im, 11, 15, 37, 21, tl3)
    _fill(im, 12, 16, 36, 20, g4)
    _fill(im, 14, 16, 34, 19, g5)
    for x in range(14, 36, 4):
        _fill(im, x, 14, x + 1, 21, st1)
        _fill(im, x + 1, 14, x + 2, 21, cw5)
    # Angled buttress fins tying Tier 2 into Tier 1
    _fill(im, 8, 17, 10, 21, cw4)
    _fill(im, 38, 17, 40, 21, st2)

    # Tier 3: Faceted emerald-cyan crystalline pinnacle (x=16..32, y=7..13)
    _fill(im, 16, 7, 32, 13, st3)
    _fill(im, 15, 7, 33, 8, cw5)
    _fill(im, 17, 8, 31, 12, tl4)
    _fill(im, 19, 8, 29, 12, g5)
    _fill(im, 21, 9, 27, 11, g6)
    _fill(im, 23, 7, 25, 13, gd_hi)

    # Slender ASEAN twin-ringed spire pinnacle & aviation beacon (y=1..7)
    _fill(im, 23, 2, 25, 7, st4)
    _fill(im, 24, 2, 25, 7, wh)
    _fill(im, 20, 5, 28, 6, gd_mid)
    _fill(im, 21, 5, 27, 6, gd_hi)
    _fill(im, 22, 3, 26, 4, cw4)
    _fill(im, 23, 1, 25, 3, rd4)
    _set(im, 23, 1, rd5)
    _set(im, 24, 1, wh)
    return im


def build_bespoke_parts() -> list[str]:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    builders = {
        "m058_door_mall_atrium_3x1": make_m058_door_mall_atrium_3x1,
        "m058_win_biophilic_2x1": make_m058_win_biophilic_2x1,
        "m058_win_mall_display_2x1": make_m058_win_mall_display_2x1,
        "m058_sign_asean_led_3x1": make_m058_sign_asean_led_3x1,
        "m058_prop_skybar_pool_3x2": make_m058_prop_skybar_pool_3x2,
        "m058_crown_asean_spire_3x2": make_m058_crown_asean_spire_3x2,
    }
    created: list[str] = []
    for pid, fn in builders.items():
        im = fn()
        save_modern_part(im, PARTS_DIR / f"{pid}.png", check_dark0=True)
        created.append(pid)
    return created


# ---------------------------------------------------------------------------
# Compact Macro Helpers for Clean 2-Layer Recipes
# ---------------------------------------------------------------------------

def deck(prefix: str, x: int, y: int, w: int, h: int) -> dict[str, Any]:
    assert h >= 2 and w >= 2, f"deck {prefix} must be >= 2x2, got {w}x{h}"
    return {
        "macro": "deck_9slice",
        "x": x, "y": y, "w": w, "h": h,
        "nw": f"{prefix}_nw", "n": f"{prefix}_n", "ne": f"{prefix}_ne",
        "w_edge": f"{prefix}_w", "e_edge": f"{prefix}_e",
        "center": [f"{prefix}_cA", f"{prefix}_cB"],
        "sw": f"{prefix}_sw", "s": f"{prefix}_s", "se": f"{prefix}_se",
    }


def sloped_roof(prefix: str, x: int, y: int, w: int, rows: int = 3) -> list[dict[str, Any]]:
    assert rows >= 2 and w >= 3
    ops: list[dict[str, Any]] = [
        {"macro": "wall_span", "x": x, "y": y, "w": w,
         "left": f"{prefix}_ridge_l", "mids": [f"{prefix}_ridge_m"], "right": f"{prefix}_ridge_r"},
    ]
    for ry in range(y + 1, y + rows - 1):
        ops.append({
            "macro": "wall_span", "x": x, "y": ry, "w": w,
            "left": f"{prefix}_slope_l", "mids": [f"{prefix}_slope_mA", f"{prefix}_slope_mB"],
            "right": f"{prefix}_slope_r",
        })
    ops.append({
        "macro": "wall_span", "x": x, "y": y + rows - 1, "w": w,
        "left": f"{prefix}_eave_l", "mids": [f"{prefix}_eave_m"], "right": f"{prefix}_eave_r",
    })
    return ops


def walls(prefix: str, x: int, y0: int, y1_excl: int, w: int, *, gf_rows: int = 1) -> list[dict[str, Any]]:
    ops: list[dict[str, Any]] = []
    gf_start = max(y0, y1_excl - gf_rows)
    for y in range(y0, y1_excl):
        if y >= gf_start:
            ops.append({
                "macro": "wall_span", "x": x, "y": y, "w": w,
                "left": f"{prefix}_gf_l", "mids": [f"{prefix}_gf_m"], "right": f"{prefix}_gf_r",
            })
        else:
            ops.append({
                "macro": "wall_span", "x": x, "y": y, "w": w,
                "left": f"{prefix}_l", "mids": [f"{prefix}_mA", f"{prefix}_mB"], "right": f"{prefix}_r",
            })
    return ops


def p(part: str, x: int, y: int) -> dict[str, Any]:
    return {"part": part, "x": x, "y": y}


def win_row_2x1(part: str, xs: list[int], ys: list[int]) -> list[dict[str, Any]]:
    return [p(part, x, y) for y in ys for x in xs]


def win_grid(part: str, xs: list[int], ys: list[int], *, lit_part: str | None = None) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for y in ys:
        for x in xs:
            use_lit = lit_part is not None and ((x * 3 + y * 5) % 4 == 0)
            out.append(p(lit_part if use_lit else part, x, y))
    return out


# ---------------------------------------------------------------------------
# 20 Distinct Singapore / Bangkok / KL / Jakarta CBD Skyscrapers & Mega-Malls
# ---------------------------------------------------------------------------

def build_20_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Singapore Raffles Place glass tower (11x14)
    buildings.append({
        "id": "m058_singapore_raffles_glass_tower",
        "nameKo": "싱가포르 래플스 플레이스 유리타워",
        "nameEn": "Singapore Raffles Place Glass Tower",
        "category": "office",
        "style": "sea",
        "interior": "office",
        "width": 11,
        "height": 14,
        "tags": ["싱가포르", "래플스플레이스", "금융타워", "마천루", "커튼월", "singapore", "raffles-place", "glass-tower", "cbd"],
        "doorEvents": [{"x": 4, "y": 13, "w": 3, "h": 1}],
        "stamps": [
            # Full 11w main banking shaft with 2-row shoulder sky-terrace at y=5..6
            deck("gl_deck_steel", 0, 5, 11, 2),
            *walls("gl_wall_glass_dubai", 0, 7, 12, 11, gf_rows=0),
            *walls("gl_wall_civic_white", 0, 12, 14, 11, gf_rows=2),
            # Stepped 7w upper crystal crown shaft (x=2..8, y=0..6) with 3-row steel deck
            deck("gl_deck_steel", 2, 0, 7, 3),
            *walls("gl_wall_glass_dubai", 2, 3, 7, 7, gf_rows=0),
            # Sleek tropical biophilic & ribbon glass facade
            *win_row_2x1("m058_win_biophilic_2x1", [3, 6], [3, 5]),
            *win_grid("gl_win_ribbon", [3, 4, 5, 6, 7], [4, 6]),
            *win_row_2x1("m058_win_biophilic_2x1", [1, 4, 7], [7, 9, 11]),
            *win_grid("gl_win_ribbon", [1, 2, 3, 4, 5, 6, 7, 8, 9], [8, 10]),
            *win_grid("gl_win_ribbon", [9], [7, 9, 11]),
            # Grand marble corporate banking lobby
            p("m058_door_mall_atrium_3x1", 4, 13),
            p("m058_win_mall_display_2x1", 1, 13),
            p("m058_win_mall_display_2x1", 8, 13),
            *win_grid("gl_win_arched", [1, 2, 8, 9], [12]),
            p("gl_sign_civic_2x1", 4, 12),
            # Grounded ASEAN spire crown & setback terrace greenery/HVAC
            p("m058_crown_asean_spire_3x2", 4, 0),
            p("gl_prop_hvac", 3, 1),
            p("gl_prop_antenna", 7, 1),
            p("sea_prop_palm_planter_1x1", 1, 5),
            p("sea_prop_palm_planter_1x1", 9, 5),
        ],
    })

    # 2. Bangkok Siam-style mega shopping mall (15x9)
    buildings.append({
        "id": "m058_bangkok_siam_mega_mall",
        "nameKo": "방콕 시암 메가 쇼핑몰",
        "nameEn": "Bangkok Siam-Style Mega Shopping Mall",
        "category": "commercial",
        "style": "sea",
        "interior": "shop",
        "width": 15,
        "height": 9,
        "tags": ["방콕", "시암", "메가몰", "쇼핑몰", "아트리움", "bangkok", "siam", "mega-mall", "shopping"],
        "doorEvents": [
            {"x": 2, "y": 8, "w": 2, "h": 1},
            {"x": 6, "y": 8, "w": 3, "h": 1},
            {"x": 11, "y": 8, "w": 2, "h": 1},
        ],
        "stamps": [
            # Broad 15w Siam mall terrace body (y=3..8) with 2-row concrete roof deck at y=3..4
            deck("sea_deck_conc", 0, 3, 15, 2),
            *walls("gl_wall_civic_white", 0, 5, 9, 15, gf_rows=1),
            # Raised 7w glass atrium clerestory lantern (x=4..10, y=0..4) with 2-row steel deck
            deck("gl_deck_steel", 4, 0, 7, 2),
            *walls("gl_wall_glass_dubai", 4, 2, 8, 7, gf_rows=0),
            # Iconic giant Siam LED media billboards & flagship mall showcase windows
            p("m058_sign_asean_led_3x1", 6, 3),
            p("m058_sign_asean_led_3x1", 1, 5),
            p("m058_sign_asean_led_3x1", 11, 5),
            *win_row_2x1("m058_win_mall_display_2x1", [5, 8], [2, 4, 6]),
            *win_row_2x1("m058_win_mall_display_2x1", [1, 11], [6]),
            *win_row_2x1("m058_win_biophilic_2x1", [4, 9], [7]),
            *win_grid("gl_win_ribbon", [1, 13], [7]),
            p("sea_sign_vert_1x2", 3, 5),
            p("sea_sign_vert_1x2", 10, 5),
            # Triple street-level luxury mall entrances & showcase bays
            p("m058_door_mall_atrium_3x1", 6, 8),
            p("sea_door_glass_2x1", 2, 8),
            p("sea_door_glass_2x1", 11, 8),
            p("m058_win_mall_display_2x1", 4, 8),
            p("m058_win_mall_display_2x1", 9, 8),
            p("gl_awning_teal_2x1", 2, 7),
            p("gl_awning_teal_2x1", 11, 7),
            # Grounded atrium conservatory dome, skylights & palm planters
            p("gl_prop_dome_2x2", 6, 0),
            p("gl_prop_skylight_2x1", 1, 3),
            p("gl_prop_skylight_2x1", 12, 3),
            p("sea_prop_palm_planter_1x1", 3, 3),
            p("sea_prop_palm_planter_1x1", 11, 3),
        ],
    })

    # 3. Kuala Lumpur sky-garden corporate tower (11x13)
    buildings.append({
        "id": "m058_kl_skygarden_corp_tower",
        "nameKo": "쿠알라룸푸르 스카이가든 오피스타워",
        "nameEn": "Kuala Lumpur Sky-Garden Corporate Tower",
        "category": "office",
        "style": "sea",
        "interior": "office",
        "width": 11,
        "height": 13,
        "tags": ["쿠알라룸푸르", "KLCC", "스카이가든", "오피스타워", "마천루", "kuala-lumpur", "skygarden", "corporate", "tower"],
        "doorEvents": [{"x": 4, "y": 12, "w": 3, "h": 1}],
        "stamps": [
            # Full 11w corporate podium with 2-row lush tropical sky-garden deck at y=5..6
            deck("sea_deck_garden", 0, 5, 11, 2),
            *walls("gl_wall_glass_dubai", 0, 7, 11, 11, gf_rows=0),
            *walls("gl_wall_sandstone", 0, 11, 13, 11, gf_rows=2),
            # Asymmetric left-aligned 7w KLCC upper corporate shaft (x=0..6, y=0..6) with 3-row garden deck
            deck("sea_deck_garden", 0, 0, 7, 3),
            *walls("gl_wall_glass_dubai", 0, 3, 7, 7, gf_rows=0),
            # Malaysian Islamic-modern mashrabiya lattice + biophilic curtain glazing
            *win_row_2x1("m058_win_biophilic_2x1", [1, 4], [3, 5]),
            *win_grid("gl_win_mashrabiya", [1, 2, 3, 4, 5], [4, 6]),
            *win_row_2x1("m058_win_biophilic_2x1", [1, 4, 7], [7, 9]),
            *win_grid("gl_win_mashrabiya", [1, 2, 3, 4, 5, 6, 7, 8, 9], [8, 10]),
            *win_grid("gl_win_ribbon", [9], [7, 9]),
            # Grand KL corporate entrance & sandstone colonnade windows
            p("m058_door_mall_atrium_3x1", 4, 12),
            p("gl_win_shop_2x1", 1, 12),
            p("gl_win_shop_2x1", 8, 12),
            *win_grid("gl_win_arched", [1, 2, 8, 9], [11]),
            p("gl_sign_civic_2x1", 4, 11),
            # Grounded ASEAN spire crown & sky-garden terrace palms
            p("m058_crown_asean_spire_3x2", 2, 0),
            p("sea_prop_palm_planter_1x1", 1, 1),
            p("sea_prop_palm_planter_1x1", 5, 1),
            p("sea_prop_palm_planter_1x1", 8, 5),
            p("sea_prop_palm_planter_1x1", 9, 5),
            p("sea_prop_ac_unit", 7, 5),
        ],
    })

    # 4. Jakarta glass banking HQ (10x13)
    buildings.append({
        "id": "m058_jakarta_glass_banking_hq",
        "nameKo": "자카르타 금융 본사 유리타워",
        "nameEn": "Jakarta Glass Banking HQ",
        "category": "office",
        "style": "sea",
        "interior": "office",
        "width": 10,
        "height": 13,
        "tags": ["자카르타", "수디르만", "은행", "금융본사", "유리타워", "jakarta", "sudirman", "banking", "hq"],
        "doorEvents": [{"x": 4, "y": 12, "w": 2, "h": 1}, {"x": 8, "y": 12, "w": 1, "h": 1}],
        "stamps": [
            # Full 10w Sudirman banking podium (y=6..12) with 2-row concrete terrace at y=6..7
            deck("gl_deck_conc", 0, 6, 10, 2),
            *walls("gl_wall_industrial", 0, 8, 11, 10, gf_rows=0),
            *walls("gl_wall_civic_white", 0, 11, 13, 10, gf_rows=2),
            # Centered 8w glass executive tower shaft (x=1..8, y=0..7) with 3-row steel deck
            deck("gl_deck_steel", 1, 0, 8, 3),
            *walls("gl_wall_glass_dubai", 1, 3, 8, 8, gf_rows=0),
            # Crisp executive ribbon & biophilic glass bands
            *win_row_2x1("m058_win_biophilic_2x1", [2, 5], [3, 5, 7]),
            *win_grid("gl_win_ribbon", [2, 3, 4, 5, 6, 7], [4, 6]),
            *win_grid("gl_win_ribbon", [4, 7], [3, 5, 7]),
            *win_row_2x1("gl_win_factory_2x1", [1, 4, 7], [8, 10]),
            *win_grid("gl_win_ribbon", [1, 2, 3, 4, 5, 6, 7, 8], [9]),
            # Monumental Jakarta bank entrance & side executive door
            p("gl_door_civic_2x1", 4, 12),
            p("gl_door_apt_1x1", 8, 12),
            p("m058_win_mall_display_2x1", 1, 12),
            p("gl_win_shop_2x1", 6, 12),
            p("gl_sign_civic_2x1", 4, 11),
            *win_grid("gl_win_casement_lit", [1, 2, 7, 8], [11]),
            # Grounded executive rooftop mechanical penthouse, solar & telecom antenna
            p("gl_prop_penthouse_2x2", 2, 0),
            p("gl_prop_solar_2x1", 5, 1),
            p("gl_prop_antenna", 7, 1),
            p("gl_prop_hvac", 5, 0),
        ],
    })

    # 5. Tropical 5-star business hotel (12x12)
    buildings.append({
        "id": "m058_tropical_5star_business_hotel",
        "nameKo": "열대 5성급 비즈니스 호텔",
        "nameEn": "Tropical 5-Star Business Hotel",
        "category": "hotel",
        "style": "sea",
        "interior": "inn",
        "width": 12,
        "height": 12,
        "tags": ["호텔", "5성급", "비즈니스호텔", "루프탑풀", "열대", "hotel", "5-star", "business-hotel", "luxury"],
        "doorEvents": [{"x": 4, "y": 11, "w": 3, "h": 1}, {"x": 9, "y": 11, "w": 2, "h": 1}],
        "stamps": [
            # Full 12w luxury hotel block with 3-row concrete deck hosting infinity sky-pool
            deck("sea_deck_conc", 0, 0, 12, 3),
            *walls("gl_wall_sandstone", 0, 3, 10, 12, gf_rows=0),
            *walls("gl_wall_civic_white", 0, 10, 12, 12, gf_rows=2),
            # Central recessed panoramic glass elevator atrium (x=4..7)
            *walls("gl_wall_glass_dubai", 4, 3, 10, 4, gf_rows=0),
            *win_row_2x1("m058_win_biophilic_2x1", [5], [4, 6, 8]),
            *win_grid("gl_win_ribbon", [5, 6], [3, 5, 7, 9]),
            # Flanking tropical balcony suites & warm-lit executive rooms
            *win_grid("sea_win_balc", [1, 2, 3, 8, 9, 10], [4, 6, 8]),
            *win_grid("gl_win_casement", [1, 2, 3, 8, 9, 10], [3, 5, 7, 9], lit_part="gl_win_casement_lit"),
            # Ground-floor porte-cochere grand hotel entrance + concierge lounge entry
            p("m058_door_mall_atrium_3x1", 4, 11),
            p("sea_door_glass_2x1", 9, 11),
            p("m058_win_mall_display_2x1", 1, 11),
            p("gl_win_casement_lit", 3, 11),
            p("gl_win_casement_lit", 7, 11),
            p("gl_awning_teal_2x1", 1, 10),
            p("gl_awning_teal_2x1", 9, 10),
            p("gl_sign_civic_2x1", 5, 10),
            # Grounded rooftop infinity sky-pool terrace, palms & AC units
            p("m058_prop_skybar_pool_3x2", 4, 0),
            p("sea_prop_palm_planter_1x1", 1, 1),
            p("sea_prop_palm_planter_1x1", 2, 1),
            p("sea_prop_palm_planter_1x1", 9, 1),
            p("sea_prop_palm_planter_1x1", 10, 1),
            p("gl_prop_hvac", 8, 0),
        ],
    })

    # 6. Green biophilic office skyscraper (9x14)
    buildings.append({
        "id": "m058_green_biophilic_skyscraper",
        "nameKo": "바이오필릭 에코 마천루",
        "nameEn": "Green Biophilic Office Skyscraper",
        "category": "office",
        "style": "sea",
        "interior": "office",
        "width": 9,
        "height": 14,
        "tags": ["바이오필릭", "에코빌딩", "수직정원", "싱가포르", "친환경", "biophilic", "eco-tower", "vertical-garden", "green"],
        "doorEvents": [{"x": 3, "y": 13, "w": 3, "h": 1}],
        "stamps": [
            # Tier 1: 9w botanical podium (y=8..13) with 2-row tropical garden terrace
            deck("sea_deck_garden", 0, 8, 9, 2),
            *walls("sea_wall_teal", 0, 10, 12, 9, gf_rows=0),
            *walls("gl_wall_civic_white", 0, 12, 14, 9, gf_rows=2),
            # Tier 2: 7w mid eco-shaft (x=1..7, y=4..10) with 2-row garden terrace
            deck("sea_deck_garden", 1, 4, 7, 2),
            *walls("gl_wall_glass_dubai", 1, 6, 10, 7, gf_rows=0),
            # Tier 3: 5w upper green lantern crown (x=2..6, y=0..6) with 3-row garden roof
            deck("sea_deck_garden", 2, 0, 5, 3),
            *walls("sea_wall_teal", 2, 3, 6, 5, gf_rows=0),
            # Cascading biophilic sky-planter glazing & breeze-block tropical vents
            *win_row_2x1("m058_win_biophilic_2x1", [3], [3, 5]),
            *win_grid("sea_win_breeze", [3, 4, 5], [4]),
            *win_row_2x1("m058_win_biophilic_2x1", [2, 5], [6, 8]),
            *win_grid("sea_win_breeze", [2, 3, 4, 5, 6], [7, 9]),
            *win_grid("gl_win_ribbon", [4], [6, 8]),
            *win_row_2x1("m058_win_biophilic_2x1", [1, 3, 6], [10]),
            *win_grid("sea_win_breeze", [1, 2, 3, 4, 5, 6, 7], [11]),
            # Ground-floor eco-atrium entrance & lush glazed lobby
            p("m058_door_mall_atrium_3x1", 3, 13),
            p("sea_win_shop_2x1", 1, 13),
            p("sea_win_shop_2x1", 6, 13),
            p("gl_sign_civic_2x1", 3, 12),
            # Grounded solar crown & cascading setback palms
            p("sea_prop_solar_2x1", 3, 1),
            p("sea_prop_palm_planter_1x1", 5, 1),
            p("sea_prop_palm_planter_1x1", 2, 4),
            p("sea_prop_palm_planter_1x1", 6, 4),
            p("sea_prop_palm_planter_1x1", 1, 8),
            p("sea_prop_palm_planter_1x1", 7, 8),
        ],
    })

    # 7. Luxury Orchard-Road department store (13x10)
    buildings.append({
        "id": "m058_orchard_luxury_dept_store",
        "nameKo": "오차드 로드 럭셔리 백화점",
        "nameEn": "Luxury Orchard-Road Department Store",
        "category": "commercial",
        "style": "sea",
        "interior": "shop",
        "width": 13,
        "height": 10,
        "tags": ["오차드로드", "백화점", "럭셔리", "명품", "싱가포르", "orchard-road", "department-store", "luxury", "flagship"],
        "doorEvents": [{"x": 5, "y": 9, "w": 3, "h": 1}, {"x": 10, "y": 9, "w": 2, "h": 1}],
        "stamps": [
            # Full 13w limestone & glass flagship with 3-row tropical garden roof
            deck("sea_deck_garden", 0, 0, 13, 3),
            *walls("gl_wall_sandstone", 0, 3, 8, 13, gf_rows=0),
            *walls("gl_wall_civic_white", 0, 8, 10, 13, gf_rows=2),
            # Central shimmering glass fashion spine (x=4..8)
            *walls("gl_wall_glass_dubai", 4, 3, 8, 5, gf_rows=0),
            p("m058_sign_asean_led_3x1", 5, 3),
            *win_row_2x1("m058_win_mall_display_2x1", [5], [4, 5, 6, 7]),
            *win_grid("gl_win_ribbon", [7], [4, 5, 6, 7]),
            # Flanking luxury arched windows & glowing boutique displays
            *win_grid("gl_win_arched", [1, 2, 3, 9, 10], [4, 6]),
            *win_grid("gl_win_arched", [11], [4]),
            *win_grid("gl_win_casement", [1, 2, 3, 9, 10], [3, 5, 7], lit_part="gl_win_casement_lit"),
            *win_grid("gl_win_casement", [11], [3, 7], lit_part="gl_win_casement_lit"),
            p("sea_sign_vert_1x2", 11, 5),
            # Street-level grand department entrances & crimson designer awnings
            p("m058_door_mall_atrium_3x1", 5, 9),
            p("sea_door_glass_2x1", 10, 9),
            p("m058_win_mall_display_2x1", 1, 9),
            p("m058_win_mall_display_2x1", 3, 9),
            p("gl_win_casement_lit", 8, 9),
            p("gl_win_casement_lit", 9, 9),
            p("gl_awning_red_2x1", 1, 8),
            p("gl_awning_red_2x1", 10, 8),
            p("gl_sign_civic_2x1", 5, 8),
            # Grounded rooftop conservatory dome, skylights & lush palm planters
            p("gl_prop_dome_2x2", 5, 0),
            p("gl_prop_skylight_2x1", 1, 1),
            p("gl_prop_skylight_2x1", 10, 1),
            p("sea_prop_palm_planter_1x1", 3, 1),
            p("sea_prop_palm_planter_1x1", 8, 1),
        ],
    })

    # 8. Regional tech-hub glass cube (9x9)
    buildings.append({
        "id": "m058_regional_tech_glass_cube",
        "nameKo": "동남아 테크허브 글래스 큐브",
        "nameEn": "Regional Tech-Hub Glass Cube",
        "category": "office",
        "style": "sea",
        "interior": "office",
        "width": 9,
        "height": 9,
        "tags": ["테크허브", "IT", "글래스큐브", "스타트업", "원노스", "tech-hub", "glass-cube", "innovation", "office"],
        "doorEvents": [{"x": 3, "y": 8, "w": 2, "h": 1}, {"x": 7, "y": 8, "w": 1, "h": 1}],
        "stamps": [
            # Crisp 9x9 minimalist steel & glass cube with 3-row steel roof
            deck("gl_deck_steel", 0, 0, 9, 3),
            *walls("gl_wall_glass_dubai", 0, 3, 7, 9, gf_rows=0),
            *walls("gl_wall_industrial", 0, 7, 9, 9, gf_rows=2),
            # Sleek modular biophilic + loft factory curtain glazing
            *win_row_2x1("m058_win_biophilic_2x1", [1, 4, 6], [3, 5]),
            *win_row_2x1("gl_win_factory_2x1", [1, 4, 6], [4, 6]),
            *win_grid("gl_win_ribbon", [3], [3, 4, 5, 6]),
            # Ground-floor glass sliding corporate portal + side access + showcase
            p("gl_door_terminal_2x1", 3, 8),
            p("gl_door_apt_1x1", 7, 8),
            p("gl_win_shop_2x1", 1, 8),
            p("gl_win_shop_2x1", 5, 8),
            p("gl_sign_civic_2x1", 3, 7),
            *win_grid("gl_win_ribbon", [1, 2, 6, 7], [7]),
            # Grounded skylight, solar panels, sat dish & rooftop palm
            p("gl_prop_skylight_2x1", 1, 1),
            p("gl_prop_solar_2x1", 4, 1),
            p("gl_prop_sat_dish", 7, 1),
            p("gl_prop_hvac", 7, 0),
        ],
    })

    # 9. Twin-tower commercial podium (14x14)
    buildings.append({
        "id": "m058_twin_tower_commercial_podium",
        "nameKo": "트윈타워 복합 쇼핑 포디엄",
        "nameEn": "Twin-Tower Commercial Podium",
        "category": "landmark",
        "style": "sea",
        "interior": "shop",
        "width": 14,
        "height": 14,
        "tags": ["트윈타워", "페트로나스", "복합몰", "포디엄", "랜드마크", "twin-tower", "podium", "commercial", "landmark"],
        "doorEvents": [
            {"x": 2, "y": 13, "w": 2, "h": 1},
            {"x": 5, "y": 13, "w": 3, "h": 1},
            {"x": 10, "y": 13, "w": 2, "h": 1},
        ],
        "stamps": [
            # Full 14w commercial retail podium (y=7..13) with 2-row concrete deck at y=7..8
            deck("sea_deck_conc", 0, 7, 14, 2),
            *walls("gl_wall_civic_white", 0, 9, 14, 14, gf_rows=2),
            # Left 5w glass tower (x=1..5, y=0..8) with 3-row steel deck
            deck("gl_deck_steel", 1, 0, 5, 3),
            *walls("gl_wall_glass_dubai", 1, 3, 9, 5, gf_rows=0),
            # Right 5w glass tower (x=8..12, y=0..8) with 3-row steel deck
            deck("gl_deck_steel", 8, 0, 5, 3),
            *walls("gl_wall_glass_dubai", 8, 3, 9, 5, gf_rows=0),
            # Matched twin-tower biophilic + mashrabiya curtain glazing
            *win_row_2x1("m058_win_biophilic_2x1", [2, 9], [3, 5, 7]),
            *win_grid("gl_win_mashrabiya", [2, 3, 4, 9, 10, 11], [4, 6, 8]),
            *win_grid("gl_win_ribbon", [4, 11], [3, 5, 7]),
            # Podium LED billboard, mall displays & triple luxury portals
            p("m058_sign_asean_led_3x1", 5, 9),
            *win_row_2x1("m058_win_mall_display_2x1", [1, 3, 9, 11], [10, 11]),
            *win_row_2x1("m058_win_mall_display_2x1", [5, 7], [11]),
            p("m058_door_mall_atrium_3x1", 5, 13),
            p("sea_door_glass_2x1", 2, 13),
            p("sea_door_glass_2x1", 10, 13),
            p("gl_win_casement_lit", 4, 13),
            p("gl_win_shop_2x1", 8, 13),
            p("gl_awning_blue_2x1", 2, 12),
            p("gl_awning_blue_2x1", 10, 12),
            # Twin grounded ASEAN spire crowns + central podium skylight
            p("m058_crown_asean_spire_3x2", 2, 0),
            p("m058_crown_asean_spire_3x2", 9, 0),
            p("gl_prop_skylight_2x1", 6, 7),
        ],
    })

    # 10. Atrium electronics IT mall (13x9)
    buildings.append({
        "id": "m058_atrium_electronics_it_mall",
        "nameKo": "아트리움 IT 전자 쇼핑몰",
        "nameEn": "Atrium Electronics IT Mall",
        "category": "commercial",
        "style": "sea",
        "interior": "shop",
        "width": 13,
        "height": 9,
        "tags": ["전자상가", "IT몰", "심림스퀘어", "MBK", "쇼핑몰", "electronics", "it-mall", "atrium", "tech-retail"],
        "doorEvents": [{"x": 2, "y": 8, "w": 2, "h": 1}, {"x": 9, "y": 8, "w": 2, "h": 1}],
        "stamps": [
            # Full 13w IT mall with 3-row steel/teal metal roof deck
            deck("sea_deck_metal", 0, 0, 13, 3),
            *walls("sea_wall_conc", 0, 3, 7, 13, gf_rows=0),
            *walls("sea_wall_teal", 0, 7, 9, 13, gf_rows=2),
            # Central glass IT atrium showcase (x=5..7)
            *walls("gl_wall_glass_dubai", 5, 3, 8, 3, gf_rows=0),
            # Dual giant LED electronics billboards & vertical neon blade signs
            p("m058_sign_asean_led_3x1", 1, 3),
            p("m058_sign_asean_led_3x1", 9, 3),
            p("sea_sign_vert_1x2", 4, 4),
            p("sea_sign_vert_1x2", 8, 4),
            *win_row_2x1("m058_win_mall_display_2x1", [1, 9], [5, 6]),
            *win_grid("gl_win_ribbon", [5, 6, 7], [3, 4, 5, 6]),
            *win_grid("gl_win_ribbon", [3, 11], [5, 6]),
            # Street-level dual sliding IT mall entrances & bustling electronics windows
            p("gl_door_terminal_2x1", 2, 8),
            p("sea_door_glass_2x1", 9, 8),
            p("m058_win_mall_display_2x1", 5, 8),
            p("sea_win_shop_2x1", 7, 8),
            p("sea_sign_market_2x1", 5, 7),
            p("gl_awning_blue_2x1", 2, 7),
            p("gl_awning_teal_2x1", 9, 7),
            # Grounded atrium skylights, cooling tower & sat dish
            p("gl_prop_skylight_2x1", 1, 1),
            p("gl_prop_skylight_2x1", 4, 1),
            p("gl_prop_cooling_tower_2x2", 7, 0),
            p("gl_prop_sat_dish", 10, 1),
            p("sea_prop_ac_unit", 11, 1),
        ],
    })

    # 11. Helipad skyscraper HQ (11x14)
    buildings.append({
        "id": "m058_helipad_skyscraper_hq",
        "nameKo": "헬리패드 초고층 본사 타워",
        "nameEn": "Helipad Skyscraper HQ",
        "category": "office",
        "style": "sea",
        "interior": "office",
        "width": 11,
        "height": 14,
        "tags": ["헬리패드", "마천루", "본사", "사톤", "쿠닝안", "helipad", "skyscraper", "hq", "executive"],
        "doorEvents": [{"x": 4, "y": 13, "w": 2, "h": 1}, {"x": 8, "y": 13, "w": 2, "h": 1}],
        "stamps": [
            # Full 11w executive podium (y=8..13) with 2-row concrete deck at y=8..9
            deck("gl_deck_conc", 0, 8, 11, 2),
            *walls("gl_wall_civic_white", 0, 10, 14, 11, gf_rows=2),
            # Upper 9w skyscraper shaft (x=1..9, y=0..9) with 3-row steel helipad deck
            deck("gl_deck_steel", 1, 0, 9, 3),
            *walls("gl_wall_glass_dubai", 1, 3, 10, 9, gf_rows=0),
            # Sleek high-rise curtain glazing across upper shaft
            *win_row_2x1("m058_win_biophilic_2x1", [2, 5, 7], [3, 5, 7]),
            *win_grid("gl_win_ribbon", [2, 3, 4, 5, 6, 7, 8], [4, 6, 8, 9]),
            *win_grid("gl_win_ribbon", [4], [3, 5, 7]),
            # Podium glazing & corporate twin portals
            *win_row_2x1("gl_win_factory_2x1", [1, 4, 7], [10, 11]),
            p("gl_door_civic_2x1", 4, 13),
            p("gl_door_terminal_2x1", 8, 13),
            p("m058_win_mall_display_2x1", 1, 13),
            p("gl_win_casement_lit", 6, 13),
            p("gl_win_casement_lit", 7, 13),
            p("gl_sign_civic_2x1", 4, 12),
            # Grounded 3x3 rooftop helipad + perimeter HVAC & comms mast (all inside x=1..9, y=0..2)
            p("gl_prop_helipad_3x3", 4, 0),
            p("gl_prop_hvac", 2, 1),
            p("gl_prop_antenna", 8, 1),
        ],
    })

    # 12. Riverside convention & expo mall (15x10)
    buildings.append({
        "id": "m058_riverside_convention_expo",
        "nameKo": "리버사이드 컨벤션·엑스포 몰",
        "nameEn": "Riverside Convention & Expo Mall",
        "category": "civic",
        "style": "sea",
        "interior": "office",
        "width": 15,
        "height": 10,
        "tags": ["컨벤션", "엑스포", "리버사이드", "아이콘시암", "전시장", "riverside", "convention", "expo", "mall"],
        "doorEvents": [
            {"x": 2, "y": 9, "w": 2, "h": 1},
            {"x": 6, "y": 9, "w": 3, "h": 1},
            {"x": 11, "y": 9, "w": 2, "h": 1},
        ],
        "stamps": [
            # Full 15w waterfront exhibition podium (y=3..9) with 2-row garden terraces at y=3..4
            deck("sea_deck_garden", 0, 3, 15, 2),
            *walls("gl_wall_civic_white", 0, 5, 10, 15, gf_rows=2),
            # Central 9w sweeping teal-roofed grand expo pavilion (x=3..11, y=0..9)
            *sloped_roof("gl_roof_teal", 3, 0, 9, 3),
            *walls("gl_wall_glass_dubai", 3, 3, 9, 9, gf_rows=0),
            # Monumental glass expo facade & giant event LED display
            p("m058_sign_asean_led_3x1", 6, 3),
            *win_row_2x1("m058_win_biophilic_2x1", [4, 9], [4, 6]),
            *win_grid("gl_win_ribbon", [6, 7, 8], [4, 6]),
            *win_row_2x1("m058_win_mall_display_2x1", [5, 8], [5, 7]),
            *win_grid("gl_win_ribbon", [4, 7, 10], [5, 7]),
            # Flanking riverside pavilion arched galleries
            *win_grid("sea_win_arched", [1, 2, 12, 13], [5, 6, 7]),
            # Triple convention portals & waterfront canopies
            p("m058_door_mall_atrium_3x1", 6, 9),
            p("gl_door_terminal_2x1", 2, 9),
            p("gl_door_terminal_2x1", 11, 9),
            p("m058_win_mall_display_2x1", 4, 9),
            p("m058_win_mall_display_2x1", 9, 9),
            p("gl_awning_teal_2x1", 2, 8),
            p("gl_awning_teal_2x1", 11, 8),
            p("gl_sign_civic_2x1", 6, 8),
            # Grounded flanking garden terrace palms (inside x=0..2 and x=12..14 at y=3..4)
            p("sea_prop_palm_planter_1x1", 1, 3),
            p("sea_prop_palm_planter_1x1", 13, 3),
        ],
    })

    # 13. Boutique luxury spa hotel (10x10)
    buildings.append({
        "id": "m058_boutique_luxury_spa_hotel",
        "nameKo": "부티크 럭셔리 스파 호텔",
        "nameEn": "Boutique Luxury Spa Hotel",
        "category": "hotel",
        "style": "sea",
        "interior": "inn",
        "width": 10,
        "height": 10,
        "tags": ["부티크호텔", "스파", "리조트", "럭셔리", "티크", "boutique-hotel", "spa", "luxury", "resort"],
        "doorEvents": [{"x": 4, "y": 9, "w": 2, "h": 1}, {"x": 7, "y": 9, "w": 2, "h": 1}],
        "stamps": [
            # 10w resort stone base (y=3..9) with 2-row lush tropical garden terraces at y=3..4
            deck("sea_deck_garden", 0, 3, 10, 2),
            *walls("gl_wall_sandstone", 0, 5, 10, 10, gf_rows=2),
            # Central 6w warm teak luxury spa pavilion (x=2..7, y=0..8) with 3-row terracotta roof
            *sloped_roof("sea_roof_terra", 2, 0, 6, 3),
            *walls("sea_wall_teak", 2, 3, 9, 6, gf_rows=0),
            # Tropical balconies, teak louvers & glowing spa suites
            *win_grid("sea_win_balc", [3, 4, 5, 6], [4, 6]),
            *win_grid("sea_win_louver", [3, 4, 5, 6], [3, 5, 7]),
            *win_grid("sea_win_arched", [1, 8], [5, 6, 7]),
            # Grand carved teak spa entrance + five-foot colonnade lounge portal
            p("sea_door_teak_2x1", 4, 9),
            p("sea_door_fivefoot_2x1", 7, 9),
            p("m058_win_mall_display_2x1", 1, 9),
            p("sea_awning_striped_2x1", 1, 8),
            p("gl_sign_civic_2x1", 4, 8),
            # Grounded flanking garden terrace palms (inside x=0..1 and x=8..9 at y=3..4)
            p("sea_prop_palm_planter_1x1", 1, 3),
            p("sea_prop_palm_planter_1x1", 8, 3),
        ],
    })

    # 14. Tropical media & telecom tower (9x13)
    buildings.append({
        "id": "m058_tropical_media_telecom_tower",
        "nameKo": "열대 미디어·텔레콤 타워",
        "nameEn": "Tropical Media & Telecom Tower",
        "category": "office",
        "style": "sea",
        "interior": "office",
        "width": 9,
        "height": 13,
        "tags": ["미디어", "방송국", "텔레콤", "통신타워", "스튜디오", "media", "telecom", "broadcast", "tower"],
        "doorEvents": [{"x": 3, "y": 12, "w": 2, "h": 1}],
        "stamps": [
            # Full 9w broadcast studio podium (y=7..12) with 2-row metal deck at y=7..8
            deck("sea_deck_metal", 0, 7, 9, 2),
            *walls("gl_wall_industrial", 0, 9, 13, 9, gf_rows=2),
            # Upper 7w telecom glass shaft (x=1..7, y=0..8) with 3-row steel deck
            deck("gl_deck_steel", 1, 0, 7, 3),
            *walls("gl_wall_glass_dubai", 1, 3, 9, 7, gf_rows=0),
            # Giant broadcast media LED wall + sleek glass bays + vertical neon blade
            p("m058_sign_asean_led_3x1", 3, 4),
            *win_row_2x1("m058_win_biophilic_2x1", [2, 5], [3, 6]),
            *win_grid("gl_win_ribbon", [4], [3, 6]),
            *win_grid("gl_win_ribbon", [2, 3, 4, 5, 6], [5, 7, 8]),
            *win_row_2x1("gl_win_factory_2x1", [1, 5], [9, 10]),
            p("sea_sign_vert_1x2", 7, 9),
            # Broadcast lobby sliding entrance & studio windows
            p("gl_door_terminal_2x1", 3, 12),
            p("gl_win_shop_2x1", 1, 12),
            p("gl_win_shop_2x1", 5, 12),
            p("gl_sign_civic_2x1", 3, 11),
            # Grounded ASEAN telecom spire crown + dual satellite dishes
            p("m058_crown_asean_spire_3x2", 3, 0),
            p("sea_prop_sat_dish", 2, 1),
            p("gl_prop_sat_dish", 6, 1),
        ],
    })

    # 15. Modern co-working glass midrise (7x9)
    buildings.append({
        "id": "m058_coworking_glass_midrise",
        "nameKo": "모던 코워킹 글래스 미드라이즈",
        "nameEn": "Modern Co-Working Glass Midrise",
        "category": "office",
        "style": "sea",
        "interior": "office",
        "width": 7,
        "height": 9,
        "tags": ["코워킹", "공유오피스", "통로", "탄종파가", "미드라이즈", "coworking", "midrise", "glass", "startup"],
        "doorEvents": [{"x": 1, "y": 8, "w": 2, "h": 1}, {"x": 5, "y": 8, "w": 1, "h": 1}],
        "stamps": [
            # Compact 7x9 tropical co-working midrise with 3-row garden roof
            deck("sea_deck_garden", 0, 0, 7, 3),
            *walls("gl_wall_glass_dubai", 0, 3, 7, 7, gf_rows=0),
            *walls("sea_wall_conc", 0, 7, 9, 7, gf_rows=2),
            # Biophilic open-plan workspace glazing & breeze-block stairwell accent
            *win_row_2x1("m058_win_biophilic_2x1", [1, 3], [3, 5]),
            *win_row_2x1("gl_win_factory_2x1", [1, 3], [4, 6]),
            *win_grid("sea_win_breeze", [5], [3, 4, 5, 6]),
            # Ground-floor coworking lounge entry + side stair door + cafe display
            p("sea_door_glass_2x1", 1, 8),
            p("gl_door_apt_1x1", 5, 8),
            p("sea_win_shop_2x1", 3, 8),
            p("gl_awning_blue_2x1", 1, 7),
            p("gl_sign_civic_2x1", 3, 7),
            # Grounded eco-rooftop solar, palm & AC unit
            p("sea_prop_solar_2x1", 1, 1),
            p("sea_prop_palm_planter_1x1", 4, 1),
            p("sea_prop_ac_unit", 5, 1),
        ],
    })

    # 16. International trade & shipping tower (10x12)
    buildings.append({
        "id": "m058_intl_trade_shipping_tower",
        "nameKo": "국제 무역·해운 본사 타워",
        "nameEn": "International Trade & Shipping Tower",
        "category": "office",
        "style": "sea",
        "interior": "office",
        "width": 10,
        "height": 12,
        "tags": ["무역센터", "해운", "항만본사", "싱가포르", "오피스", "trade", "shipping", "maritime", "tower"],
        "doorEvents": [{"x": 2, "y": 11, "w": 2, "h": 1}, {"x": 6, "y": 11, "w": 2, "h": 1}],
        "stamps": [
            # 10w lower maritime exchange base (y=5..11) with 2-row steel deck at y=5..6
            deck("gl_deck_steel", 0, 5, 10, 2),
            *walls("gl_wall_civic_white", 0, 7, 12, 10, gf_rows=2),
            # Asymmetric right-aligned 7w glass shipping tower (x=3..9, y=0..6) with 3-row steel deck
            deck("gl_deck_steel", 3, 0, 7, 3),
            *walls("gl_wall_glass_dubai", 3, 3, 7, 7, gf_rows=0),
            # Maritime blue-glass curtain wall & crisp civic office grid
            *win_row_2x1("m058_win_biophilic_2x1", [4, 7], [3, 5]),
            *win_grid("gl_win_ribbon", [4, 5, 6, 7, 8], [4, 6]),
            *win_grid("gl_win_ribbon", [6], [3, 5]),
            *win_row_2x1("gl_win_factory_2x1", [1, 4, 7], [7, 9]),
            *win_grid("gl_win_casement", [1, 2, 3, 4, 5, 6, 7, 8], [8], lit_part="gl_win_casement_lit"),
            # Dual corporate trade-center entrances
            p("gl_door_civic_2x1", 2, 11),
            p("sea_door_glass_2x1", 6, 11),
            p("gl_win_shop_2x1", 4, 11),
            p("gl_win_casement_lit", 8, 11),
            p("gl_sign_civic_2x1", 2, 10),
            p("gl_sign_civic_2x1", 6, 10),
            # Grounded maritime comms penthouse, sat dish, antenna & shoulder HVAC
            p("gl_prop_penthouse_2x2", 4, 0),
            p("gl_prop_sat_dish", 7, 1),
            p("gl_prop_antenna", 8, 1),
            p("gl_prop_hvac", 1, 5),
            p("sea_prop_palm_planter_1x1", 2, 5),
        ],
    })

    # 17. Rooftop-skybar hotel tower (9x14)
    buildings.append({
        "id": "m058_rooftop_skybar_hotel_tower",
        "nameKo": "루프탑 스카이바 호텔 타워",
        "nameEn": "Rooftop-Skybar Hotel Tower",
        "category": "hotel",
        "style": "sea",
        "interior": "inn",
        "width": 9,
        "height": 14,
        "tags": ["스카이바", "루프탑바", "고층호텔", "방콕", "싱가포르", "skybar", "rooftop-bar", "hotel-tower", "luxury"],
        "doorEvents": [{"x": 3, "y": 13, "w": 3, "h": 1}],
        "stamps": [
            # Tall 9x14 slender tropical luxury skybar tower with 3-row crown terrace
            deck("sea_deck_conc", 0, 0, 9, 3),
            *walls("gl_wall_sandstone", 0, 3, 12, 9, gf_rows=0),
            *walls("gl_wall_civic_white", 0, 12, 14, 9, gf_rows=2),
            # Central gleaming panoramic glass spire spine (x=3..5)
            *walls("gl_wall_glass_dubai", 3, 3, 12, 3, gf_rows=0),
            *win_grid("gl_win_ribbon", [3, 4, 5], [3, 5, 7, 9, 11]),
            *win_row_2x1("m058_win_biophilic_2x1", [3], [4, 6, 8, 10]),
            *win_grid("gl_win_ribbon", [5], [4, 6, 8, 10]),
            # Flanking tropical balcony guest rooms & warm evening suite windows
            *win_grid("sea_win_balc", [1, 2, 6, 7], [4, 6, 8, 10]),
            *win_grid("sea_win_casement_lit", [1, 2, 6, 7], [3, 5, 7, 9, 11]),
            # Grand luxury hotel porte-cochere lobby
            p("m058_door_mall_atrium_3x1", 3, 13),
            p("m058_win_mall_display_2x1", 1, 13),
            p("m058_win_mall_display_2x1", 6, 13),
            p("gl_awning_teal_2x1", 1, 12),
            p("gl_awning_teal_2x1", 6, 12),
            p("gl_sign_civic_2x1", 3, 12),
            # Iconic rooftop infinity skybar & pool crown flanked by tropical palms
            p("m058_prop_skybar_pool_3x2", 3, 0),
            p("sea_prop_palm_planter_1x1", 1, 1),
            p("sea_prop_palm_planter_1x1", 7, 1),
        ],
    })

    # 18. Sleek glass-and-concrete finance block (8x11)
    buildings.append({
        "id": "m058_glass_concrete_finance_block",
        "nameKo": "유리·콘크리트 금융 오피스 블록",
        "nameEn": "Sleek Glass-and-Concrete Finance Block",
        "category": "office",
        "style": "sea",
        "interior": "office",
        "width": 8,
        "height": 11,
        "tags": ["금융오피스", "콘크리트", "유리빌딩", "마카티", "센톤웨이", "finance", "concrete", "glass", "office-block"],
        "doorEvents": [{"x": 2, "y": 10, "w": 2, "h": 1}, {"x": 6, "y": 10, "w": 1, "h": 1}],
        "stamps": [
            # Clean 8x11 tropical brutalist-concrete & glass finance block with 3-row concrete roof
            deck("gl_deck_conc", 0, 0, 8, 3),
            *walls("sea_wall_conc", 0, 3, 11, 8, gf_rows=2),
            # Inset glass curtain core (x=2..5) framed by solid concrete structural piers
            *walls("gl_wall_glass_dubai", 2, 3, 9, 4, gf_rows=0),
            *win_row_2x1("m058_win_biophilic_2x1", [2, 4], [4, 6, 8]),
            *win_grid("gl_win_ribbon", [2, 3, 4, 5], [3, 5, 7]),
            # Tropical sun-shading louver slots on concrete flank piers
            *win_grid("sea_win_louver", [1, 6], [3, 4, 5, 6, 7, 8]),
            # Ground-floor bank lobby portal + side staff door + showcase
            p("gl_door_civic_2x1", 2, 10),
            p("gl_door_apt_1x1", 6, 10),
            p("gl_win_shop_2x1", 4, 10),
            p("gl_win_casement_lit", 1, 10),
            p("gl_sign_civic_2x1", 2, 9),
            # Grounded mechanical chiller cooling tower, solar & HVAC
            p("gl_prop_cooling_tower_2x2", 1, 0),
            p("gl_prop_solar_2x1", 4, 1),
            p("gl_prop_hvac", 6, 1),
        ],
    })

    # 19. Tropical lifestyle galleria (12x8)
    buildings.append({
        "id": "m058_tropical_lifestyle_galleria",
        "nameKo": "열대 라이프스타일 갤러리아",
        "nameEn": "Tropical Lifestyle Galleria",
        "category": "commercial",
        "style": "sea",
        "interior": "shop",
        "width": 12,
        "height": 8,
        "tags": ["갤러리아", "라이프스타일몰", "쇼핑몰", "엠쿼티어", "식물정원", "galleria", "lifestyle-mall", "tropical", "shopping"],
        "doorEvents": [{"x": 4, "y": 7, "w": 3, "h": 1}, {"x": 9, "y": 7, "w": 2, "h": 1}],
        "stamps": [
            # Wide 12x8 open-air tropical lifestyle galleria with 3-row botanical garden roof
            deck("sea_deck_garden", 0, 0, 12, 3),
            *walls("gl_wall_civic_white", 0, 3, 6, 12, gf_rows=0),
            *walls("sea_wall_teal", 0, 6, 8, 12, gf_rows=2),
            # Lush biophilic glass bands + warm flagship lifestyle showcases
            *win_row_2x1("m058_win_biophilic_2x1", [1, 4, 7, 9], [3]),
            *win_row_2x1("m058_win_mall_display_2x1", [1, 4, 7, 9], [4, 5]),
            *win_grid("sea_win_breeze", [3, 6], [3, 4, 5]),
            # Street-level atrium mall entry + five-foot tropical colonnade boutique door
            p("m058_door_mall_atrium_3x1", 4, 7),
            p("sea_door_fivefoot_2x1", 9, 7),
            p("m058_win_mall_display_2x1", 1, 7),
            p("gl_win_casement_lit", 3, 7),
            p("gl_win_casement_lit", 7, 7),
            p("gl_win_casement_lit", 8, 7),
            p("sea_awning_striped_2x1", 1, 6),
            p("gl_awning_teal_2x1", 9, 6),
            p("m058_sign_asean_led_3x1", 4, 6),
            # Grounded rooftop glass conservatory dome, dual skylights & tropical palms
            p("gl_prop_dome_2x2", 5, 0),
            p("gl_prop_skylight_2x1", 1, 1),
            p("gl_prop_skylight_2x1", 9, 1),
            p("sea_prop_palm_planter_1x1", 3, 1),
            p("sea_prop_palm_planter_1x1", 8, 1),
        ],
    })

    # 20. Flagship ASEAN landmark tower (15x14)
    buildings.append({
        "id": "m058_flagship_asean_landmark_tower",
        "nameKo": "아세안 플래그십 랜드마크 타워",
        "nameEn": "Flagship ASEAN Landmark Tower",
        "category": "landmark",
        "style": "sea",
        "interior": "office",
        "width": 15,
        "height": 14,
        "tags": ["아세안", "플래그십", "랜드마크", "초고층타워", "마천루", "asean", "flagship", "landmark", "supertower", "cbd"],
        "doorEvents": [
            {"x": 2, "y": 13, "w": 2, "h": 1},
            {"x": 6, "y": 13, "w": 3, "h": 1},
            {"x": 11, "y": 13, "w": 2, "h": 1},
        ],
        "stamps": [
            # Tier 1 (Base Mall & Civic Plaza Podium): 15w (x=0..14, y=9..13) with 2-row tropical garden deck
            deck("sea_deck_garden", 0, 9, 15, 2),
            *walls("gl_wall_civic_white", 0, 11, 14, 15, gf_rows=2),
            # Tier 2 (Mid Biophilic Sky-Terrace Shaft): 11w (x=2..12, y=5..11) with 2-row garden deck
            deck("sea_deck_garden", 2, 5, 11, 2),
            *walls("gl_wall_glass_dubai", 2, 7, 11, 11, gf_rows=0),
            # Tier 3 (Upper Crystalline Landmark Spire Shaft): 7w (x=4..10, y=0..7) with 3-row steel deck
            deck("gl_deck_steel", 4, 0, 7, 3),
            *walls("gl_wall_glass_dubai", 4, 3, 7, 7, gf_rows=0),
            # Shimmering tiered biophilic & crystalline glazing across all 3 tiers
            *win_row_2x1("m058_win_biophilic_2x1", [5, 8], [3, 5]),
            *win_grid("gl_win_ribbon", [5, 6, 7, 8, 9], [4, 6]),
            *win_grid("gl_win_ribbon", [7], [3, 5]),
            *win_row_2x1("m058_win_biophilic_2x1", [3, 6, 9], [7, 9]),
            *win_grid("gl_win_mashrabiya", [3, 4, 5, 6, 7, 8, 9, 10, 11], [8]),
            p("m058_sign_asean_led_3x1", 6, 10),
            *win_grid("gl_win_ribbon", [3, 4, 10, 11], [10]),
            *win_row_2x1("m058_win_mall_display_2x1", [1, 3, 10, 12], [11]),
            *win_grid("gl_win_arched", [5, 6, 7, 8, 9], [11]),
            # Monumental triple-portal ASEAN plaza entrance
            p("m058_door_mall_atrium_3x1", 6, 13),
            p("gl_door_terminal_2x1", 2, 13),
            p("gl_door_terminal_2x1", 11, 13),
            p("m058_win_mall_display_2x1", 4, 13),
            p("m058_win_mall_display_2x1", 9, 13),
            p("gl_sign_civic_2x1", 6, 12),
            p("gl_awning_teal_2x1", 2, 12),
            p("gl_awning_teal_2x1", 11, 12),
            # Grounded flagship ASEAN spire crown, comms masts & sky-garden terrace palms
            p("m058_crown_asean_spire_3x2", 6, 0),
            p("gl_prop_antenna", 5, 1),
            p("gl_prop_antenna", 9, 1),
            p("sea_prop_palm_planter_1x1", 3, 5),
            p("sea_prop_palm_planter_1x1", 11, 5),
            p("sea_prop_palm_planter_1x1", 1, 9),
            p("sea_prop_palm_planter_1x1", 13, 9),
        ],
    })

    return buildings


def main() -> None:
    created_parts = build_bespoke_parts()
    print(f"[{PACK_ID}] Created {len(created_parts)} bespoke parts: {', '.join(created_parts)}")
    buildings = build_20_buildings()
    build_modern_pack(PACK_ID, PACK_CODE, REGION, PACK_TITLE, buildings)


if __name__ == "__main__":
    main()
