"""Pack `m076_af_nairobi_cbd` — Global Modern 2,000 Catalog (`modern_city`, region=`af`).

Authors 6 bespoke Nairobi / Johannesburg / Lagos / Kigali modern African CBD architectural
16px modular parts (`m076_*`) and compiles 20 distinct African CBD skyscrapers, tech hubs,
shopping malls, eco-offices, hotels, ministries, and flagship pan-African landmark towers into:
  `tiledata/modern-city/global2000/packs/m076_af_nairobi_cbd/`.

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

PACK_ID = "m076_af_nairobi_cbd"
PACK_CODE = "m076"
REGION = "af"
PACK_TITLE = "아프리카 나이로비·요하네스버그 CBD 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# 6 Bespoke Nairobi / Sandton / Lagos VI / Kigali Modern CBD Parts (`m076_*`)
# ---------------------------------------------------------------------------

def make_m076_door_cbd_atrium_3x1() -> Image.Image:
    """48x16 Nairobi / Sandton / Lagos VI corporate HQ & flagship mall glass-and-bronze portal."""
    im = Image.new("RGBA", (48, 16), TRANSPARENT)
    st1, st2, st3, st4, st5 = (
        rc("steel", 1), rc("steel", 2), rc("steel", 3), rc("steel", 4), rc("steel", 5),
    )
    g1, g2, g3, g4, g5, g6 = (
        rc("glass", 1), rc("glass", 2), rc("glass", 3),
        rc("glass", 4), rc("glass", 5), rc("glass", 6),
    )
    nv1 = rc("navy", 1)
    bz_lo, bz_mid, bz_hi = rc("rooftile", 3), rc("orange", 3), rc("yellow", 4)
    cr4, cr5 = rc("cream", 4), rc("cream", 5)
    warm_lo, warm_hi = rc("orange", 4), rc("yellow", 5)
    fg2, fg4 = rc("foliage", 2), rc("foliage", 4)
    cw4, cw5 = rc("coolwhite", 4), rc("coolwhite", 5)
    wh = rc("white", 6)

    # Outer sunlit bronze-ochre & anodized steel cantilevered porte-cochere canopy
    _fill(im, 2, 1, 46, 16, st1)
    _fill(im, 2, 1, 46, 4, bz_mid)
    _fill(im, 3, 1, 45, 2, bz_hi)
    _fill(im, 3, 3, 45, 4, bz_lo)
    # Recessed ceiling soffit downlights across canopy underside
    for lx in range(6, 43, 6):
        _set(im, lx, 2, wh)
        _set(im, lx + 1, 2, warm_hi)

    # Left & right automatic sliding glass wings (x=5..16, x=32..43)
    for bx0, bx1 in ((5, 16), (32, 43)):
        _fill(im, bx0, 4, bx1, 14, nv1)
        _fill(im, bx0 + 1, 4, bx1 - 1, 14, g2)
        _fill(im, bx0 + 2, 5, bx1 - 2, 12, g3)
        _fill(im, bx0 + 3, 6, bx1 - 3, 11, warm_lo)
        _fill(im, bx0 + 4, 7, bx1 - 4, 10, warm_hi)
        for k in range(5):
            _set(im, bx0 + 1 + k, 10 - k, g6 if k < 2 else g5)
            _set(im, bx0 + 2 + k, 10 - k, g4)
        mid_x = (bx0 + bx1) // 2
        _fill(im, mid_x, 4, mid_x + 1, 14, st2)
        _fill(im, mid_x - 1, 9, mid_x, 11, bz_hi)
        _fill(im, mid_x + 1, 9, mid_x + 2, 11, bz_hi)

    # Central grand double-height sunlit atrium revolving vestibule (x=16..32)
    _fill(im, 16, 3, 32, 15, st1)
    _fill(im, 17, 4, 31, 14, g1)
    _fill(im, 17, 3, 31, 5, bz_mid)
    _fill(im, 19, 3, 29, 4, cr5)
    _fill(im, 18, 5, 23, 14, g2)
    _fill(im, 25, 5, 30, 14, g2)
    _fill(im, 20, 6, 28, 13, warm_lo)
    _fill(im, 22, 6, 26, 12, warm_hi)
    _fill(im, 23, 5, 25, 14, bz_lo)
    _fill(im, 24, 5, 25, 14, bz_hi)
    for k in range(5):
        _set(im, 18 + k, 11 - k, g6)
        _set(im, 25 + k, 11 - k, g5)
    _fill(im, 19, 10, 22, 11, cr5)
    _fill(im, 26, 10, 29, 11, cr5)

    # Flanking warm sandstone-and-steel piers with savanna acacia planter boxes
    _fill(im, 2, 4, 5, 14, cr4)
    _fill(im, 2, 4, 3, 14, cr5)
    _fill(im, 43, 4, 46, 14, st3)
    _fill(im, 45, 4, 46, 14, st5)
    _fill(im, 3, 11, 5, 14, fg2)
    _set(im, 3, 11, fg4)
    _fill(im, 43, 11, 45, 14, fg2)
    _set(im, 44, 11, fg4)

    # Flush polished granite lobby threshold at y=14..15
    _fill(im, 2, 14, 46, 15, cw5)
    _fill(im, 2, 15, 46, 16, cw4)
    _fill(im, 16, 14, 32, 15, wh)
    return im


def make_m076_win_savannah_curtain_2x1() -> Image.Image:
    """32x16 Nairobi / Sandton / Lagos sunlit azure glass curtain wall with bronze solar fins."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st1, st2, st3, st4 = rc("steel", 1), rc("steel", 2), rc("steel", 3), rc("steel", 4)
    g2, g3, g4, g5, g6 = (
        rc("glass", 2), rc("glass", 3), rc("glass", 4), rc("glass", 5), rc("glass", 6),
    )
    bl2, bl3, bl4 = rc("blue", 2), rc("blue", 3), rc("blue", 4)
    tl3 = rc("teal", 3)
    bz_lo, bz_mid, bz_hi = rc("rooftile", 3), rc("orange", 3), rc("yellow", 4)
    warm, warm2 = rc("cream", 4), rc("yellow", 5)

    # Anodized dark-bronze & steel curtain frame
    _fill(im, 1, 1, 31, 15, st2)
    _fill(im, 1, 1, 31, 2, st1)
    _fill(im, 1, 14, 31, 15, bz_mid)

    # Crisp high-altitude equatorial azure sky glazing
    _fill(im, 2, 2, 30, 6, bl3)
    _fill(im, 2, 6, 30, 10, g3)
    _fill(im, 2, 10, 30, 14, g2)

    # Diagonal equatorial sky sheen reflections
    for y in range(2, 14):
        for x in range(2, 30):
            d = x + y
            if d in (9, 10, 22, 23):
                _set(im, x, y, g6 if y < 7 else g5)
            elif d in (11, 24, 34):
                _set(im, x, y, g5 if y < 8 else bl4)
            elif d in (12, 25):
                _set(im, x, y, tl3)

    # Subtle sunlit executive office interior glow
    _fill(im, 4, 11, 8, 13, warm)
    _fill(im, 14, 11, 18, 13, warm2)
    _fill(im, 24, 11, 28, 13, warm)

    # Signature vertical copper-bronze solar brise-soleil fins (3-bay Nairobi/Sandton rhythm)
    for mx in (10, 21):
        _fill(im, mx, 1, mx + 1, 15, bz_lo)
        _fill(im, mx + 1, 1, mx + 2, 15, bz_hi)
    # Sleek horizontal spandrel transom
    _fill(im, 2, 7, 30, 8, st2)
    _fill(im, 2, 8, 30, 9, st4)
    return im


def make_m076_win_breeze_ecotech_2x1() -> Image.Image:
    """32x16 Kigali / Nairobi eco-office geometric breeze-block sun-screen & green planter bay."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    c1, c2, c3, c4, c5 = (
        rc("concrete", 1), rc("concrete", 2), rc("concrete", 3), rc("concrete", 4), rc("concrete", 5),
    )
    cr4, cr5 = rc("cream", 4), rc("cream", 5)
    g2, g3, g4, g5 = rc("glass", 2), rc("glass", 3), rc("glass", 4), rc("glass", 5)
    tl2, tl3 = rc("teal", 2), rc("teal", 3)
    f1, f2, f3, f4, f5 = (
        rc("foliage", 1), rc("foliage", 2), rc("foliage", 3), rc("foliage", 4), rc("foliage", 5),
    )
    lw4, lw5 = rc("lawn", 4), rc("lawn", 5)

    # Warm modernist concrete outer reveal frame
    _fill(im, 1, 1, 31, 15, c2)
    _fill(im, 1, 1, 31, 2, cr5)
    _fill(im, 1, 14, 31, 15, c4)

    # Shaded recessed eco-glass panes
    _fill(im, 2, 2, 30, 13, g2)
    _fill(im, 2, 2, 30, 7, tl2)
    _fill(im, 2, 7, 30, 11, g3)
    for y in range(2, 11):
        for x in range(2, 30):
            if (x + y) in (10, 11, 23, 24):
                _set(im, x, y, g5 if y < 7 else tl3)

    # Iconic African modernist geometric concrete breeze-block piers (left, center, right)
    for px in (2, 14, 26):
        _fill(im, px, 2, px + 4, 12, cr4)
        _fill(im, px, 2, px + 1, 12, cr5)
        _fill(im, px + 3, 2, px + 4, 12, c3)
        # Perforated geometric diamond/slot openings in breeze block
        for by in (3, 6, 9):
            _fill(im, px + 1, by, px + 3, by + 2, c1)
            _set(im, px + 1, by, g4)

    # Cantilevered eco-terrace planter trough with lush highland greenery (y=10..15)
    _fill(im, 2, 13, 30, 15, c3)
    _fill(im, 2, 13, 30, 14, cr4)
    for gx, gw in ((5, 9), (18, 9)):
        _fill(im, gx, 10, gx + gw, 14, f2)
        _fill(im, gx + 1, 9, gx + gw - 1, 13, f3)
        _fill(im, gx + 2, 9, gx + gw - 2, 11, f4)
        _set(im, gx + 2, 9, lw5)
        _set(im, gx + gw - 3, 10, f5)
        _set(im, gx + 1, 12, f1)
        _set(im, gx + gw - 2, 13, lw4)
    for hx in (7, 11, 20, 24):
        _set(im, hx, 14, f3)
    return im


def make_m076_sign_af_tech_led_3x1() -> Image.Image:
    """48x16 Nairobi / Sandton / Lagos VI corporate fintech, stock exchange & mall LED billboard."""
    im = Image.new("RGBA", (48, 16), TRANSPARENT)
    st1, st2, st3, st5 = rc("steel", 1), rc("steel", 2), rc("steel", 3), rc("steel", 5)
    nv1, nv2 = rc("navy", 1), rc("navy", 2)
    gd_mid, gd_hi = rc("yellow", 4), rc("yellow", 5)
    or4, rd4 = rc("orange", 4), rc("red", 4)
    tl4, tl5 = rc("teal", 4), rc("teal", 5)
    gn4, g5, wh = rc("green", 4), rc("glass", 5), rc("white", 6)

    # Brushed steel billboard bezel
    _fill(im, 1, 1, 47, 15, st1)
    _fill(im, 2, 1, 46, 2, st5)
    _fill(im, 2, 14, 46, 15, st2)

    # Deep navy LED screen with horizontal scanline contrast
    _fill(im, 2, 2, 46, 14, nv1)
    for y in range(3, 14, 2):
        _fill(im, 2, y, 46, y + 1, nv2)

    # Left pan-African geometric diamond sun emblem (x=4..12, y=3..13)
    _fill(im, 4, 4, 12, 12, gn4)
    _fill(im, 5, 5, 11, 11, gd_mid)
    _fill(im, 6, 4, 10, 12, or4)
    _fill(im, 7, 5, 9, 11, gd_hi)
    _set(im, 8, 7, wh)
    _set(im, 5, 7, rd4)
    _set(im, 11, 7, rd4)

    # Center fintech / exchange headline blocks & live green/gold ticker row
    blocks = [
        (14, 4, 19, 7, wh),
        (20, 4, 26, 7, gd_hi),
        (27, 4, 32, 7, tl5),
        (33, 4, 37, 7, wh),
        # Lower ticker strip
        (14, 9, 18, 12, gn4),
        (19, 9, 24, 12, gd_mid),
        (25, 9, 30, 12, g5),
        (31, 9, 37, 12, or4),
    ]
    for x0, y0, x1, y1, col in blocks:
        _fill(im, x0, y0, x1, y1, col)
        _set(im, x0 + 1, y0 + 1, nv1)

    # Right rising growth/skyline bar graphic (x=39..45)
    _fill(im, 39, 9, 41, 12, tl4)
    _fill(im, 41, 6, 43, 12, gn4)
    _fill(im, 43, 4, 45, 12, gd_hi)
    _set(im, 44, 4, wh)

    # Side mounting brackets
    _fill(im, 1, 4, 2, 12, st3)
    _fill(im, 46, 4, 47, 12, st3)
    return im


def make_m076_prop_rooftop_lounge_3x2() -> Image.Image:
    """48x32 Modern African rooftop lounge terrace, turquoise plunge pool & warm cedar pergola.

    Single 8-connected component, grounded cleanly onto >=2 solid roof rows.
    """
    im = Image.new("RGBA", (48, 32), TRANSPARENT)
    c1, c3, c4, c5 = rc("concrete", 1), rc("concrete", 3), rc("concrete", 4), rc("concrete", 5)
    cd2, cd3, cd4, cd5 = rc("cedar", 2), rc("cedar", 3), rc("cedar", 4), rc("cedar", 5)
    tl2, tl3, tl4 = rc("teal", 2), rc("teal", 3), rc("teal", 4)
    g4, g5, g6 = rc("glass", 4), rc("glass", 5), rc("glass", 6)
    f1, f2, f4, f5 = rc("foliage", 1), rc("foliage", 2), rc("foliage", 4), rc("foliage", 5)
    or4, yl4, cr5, wh = rc("orange", 4), rc("yellow", 4), rc("cream", 5), rc("white", 6)
    st1, st3 = rc("steel", 1), rc("steel", 3)

    # Grounded raised limestone & cedar rooftop lounge deck platform (x=2..46, y=12..32)
    _fill(im, 2, 12, 46, 31, c3)
    _fill(im, 2, 12, 46, 13, c5)
    _fill(im, 2, 30, 46, 31, c1)
    _fill(im, 3, 31, 45, 32, st1)

    # Left & center shimmering turquoise rooftop plunge pool (x=4..29, y=14..29)
    _fill(im, 4, 14, 29, 29, cr5)
    _fill(im, 5, 15, 28, 28, tl3)
    _fill(im, 5, 15, 28, 17, tl2)
    _fill(im, 6, 17, 27, 26, tl4)
    _fill(im, 7, 19, 26, 25, g5)
    for ry, rx0, rx1 in ((18, 8, 15), (20, 16, 24), (22, 9, 18), (24, 14, 24), (26, 7, 13)):
        _fill(im, rx0, ry, rx1, ry + 1, g6)
    _fill(im, 5, 28, 28, 30, g4)
    _fill(im, 6, 28, 27, 29, g6)

    # Right warm cedar timber sundeck with two cream loungers & terracotta umbrella (x=29..45)
    _fill(im, 29, 14, 45, 30, cd3)
    for tx in range(29, 45, 2):
        _fill(im, tx, 14, tx + 1, 30, cd2)
    _fill(im, 29, 14, 45, 15, cd5)
    _fill(im, 29, 29, 45, 30, cd2)
    for lx in (31, 38):
        _fill(im, lx, 18, lx + 4, 27, wh)
        _fill(im, lx, 18, lx + 4, 20, or4)
        _fill(im, lx, 26, lx + 4, 27, c4)
    # Sunlit ochre-and-cream lounge umbrella anchored on sundeck
    _fill(im, 34, 11, 42, 17, or4)
    _fill(im, 36, 11, 40, 17, cr5)
    _fill(im, 35, 10, 41, 12, yl4)
    _set(im, 38, 9, cd4)
    _fill(im, 37, 17, 39, 19, st1)

    # Rear shaded modern cedar-and-glass sky-lounge bar pergola (x=6..33, y=3..14)
    _fill(im, 6, 5, 33, 14, st1)
    _fill(im, 5, 4, 34, 6, cd5)
    _fill(im, 6, 3, 33, 5, cr5)
    # Louvered cedar pergola rafters
    for rx in range(7, 32, 3):
        _fill(im, rx, 3, rx + 1, 5, cd3)
    _fill(im, 7, 6, 32, 13, g4)
    _fill(im, 9, 7, 30, 12, or4)
    _fill(im, 12, 8, 27, 11, yl4)
    for px in (9, 16, 24, 31):
        _fill(im, px, 5, px + 1, 14, st3)
    _fill(im, 8, 11, 31, 13, cd2)
    _fill(im, 8, 11, 31, 12, yl4)

    # Corner lush green highland planter beds grounded directly onto platform
    for px0 in (2, 41):
        _fill(im, px0, 7, px0 + 5, 13, f2)
        _fill(im, px0 + 1, 6, px0 + 4, 12, f4)
        _set(im, px0 + 2, 6, f5)
        _set(im, px0 + 1, 12, f1)
    return im


def make_m076_crown_panafrican_spire_3x2() -> Image.Image:
    """48x32 Iconic Nairobi KICC / Britam / Sandton stepped bronze-glass crown & telecom spire.

    Single 8-connected component, grounded cleanly onto >=2 solid roof rows.
    """
    im = Image.new("RGBA", (48, 32), TRANSPARENT)
    st1, st2, st3, st4, st5 = (
        rc("steel", 1), rc("steel", 2), rc("steel", 3), rc("steel", 4), rc("steel", 5),
    )
    cw4, cw5 = rc("coolwhite", 4), rc("coolwhite", 5)
    cr4, cr5 = rc("cream", 4), rc("cream", 5)
    bz_lo, bz_mid, bz_hi = rc("rooftile", 3), rc("orange", 3), rc("yellow", 4)
    g2, g3, g4, g5, g6 = (
        rc("glass", 2), rc("glass", 3), rc("glass", 4), rc("glass", 5), rc("glass", 6),
    )
    tl3, tl4 = rc("teal", 3), rc("teal", 4)
    rd4, rd5, wh = rc("red", 4), rc("aka", 4), rc("white", 6)

    # Tier 1: Grounded fluted circular/octagonal observation crown drum (x=4..44, y=21..32)
    _fill(im, 4, 21, 44, 31, st2)
    _fill(im, 4, 21, 44, 22, cr5)
    _fill(im, 4, 22, 44, 23, bz_mid)
    _fill(im, 4, 30, 44, 31, st1)
    _fill(im, 5, 31, 43, 32, st2)
    _fill(im, 6, 23, 42, 30, g2)
    _fill(im, 6, 23, 42, 27, g3)
    for x in range(8, 41, 4):
        _fill(im, x, 22, x + 1, 30, bz_lo)
        _fill(im, x + 1, 22, x + 2, 30, cr4)
        _set(im, x + 2, 24, g5)

    # Tier 2: Tapered bronze-and-azure panoramic observation ring (x=10..38, y=13..21)
    _fill(im, 10, 13, 38, 21, st3)
    _fill(im, 9, 13, 39, 14, bz_hi)
    _fill(im, 10, 14, 38, 15, bz_lo)
    _fill(im, 11, 15, 37, 21, tl3)
    _fill(im, 12, 16, 36, 20, g4)
    _fill(im, 14, 16, 34, 19, g5)
    for x in range(14, 36, 4):
        _fill(im, x, 14, x + 1, 21, st1)
        _fill(im, x + 1, 14, x + 2, 21, cw5)
    _fill(im, 8, 17, 10, 21, cr4)
    _fill(im, 38, 17, 40, 21, st2)

    # Tier 3: Crystalline sunlit pinnacle lantern (x=16..32, y=7..13)
    _fill(im, 16, 7, 32, 13, st3)
    _fill(im, 15, 7, 33, 8, cr5)
    _fill(im, 17, 8, 31, 12, tl4)
    _fill(im, 19, 8, 29, 12, g5)
    _fill(im, 21, 9, 27, 11, g6)
    _fill(im, 23, 7, 25, 13, bz_hi)

    # Tall telecom / broadcast mast with dual microwave rings & red aviation beacon (y=1..7)
    _fill(im, 23, 2, 25, 7, st4)
    _fill(im, 24, 2, 25, 7, wh)
    _fill(im, 19, 5, 29, 6, bz_mid)
    _fill(im, 20, 5, 28, 6, bz_hi)
    _fill(im, 21, 3, 27, 4, cw4)
    _fill(im, 23, 1, 25, 3, rd4)
    _set(im, 23, 1, rd5)
    _set(im, 24, 1, wh)
    return im


def build_bespoke_parts() -> list[str]:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    builders = {
        "m076_door_cbd_atrium_3x1": make_m076_door_cbd_atrium_3x1,
        "m076_win_savannah_curtain_2x1": make_m076_win_savannah_curtain_2x1,
        "m076_win_breeze_ecotech_2x1": make_m076_win_breeze_ecotech_2x1,
        "m076_sign_af_tech_led_3x1": make_m076_sign_af_tech_led_3x1,
        "m076_prop_rooftop_lounge_3x2": make_m076_prop_rooftop_lounge_3x2,
        "m076_crown_panafrican_spire_3x2": make_m076_crown_panafrican_spire_3x2,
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
# 20 Distinct Nairobi / Johannesburg / Lagos / Kigali Modern African CBD Buildings
# ---------------------------------------------------------------------------

def build_20_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Nairobi glass-and-concrete financial tower (11x14)
    buildings.append({
        "id": "m076_nairobi_financial_tower",
        "nameKo": "나이로비 유리·콘크리트 금융타워",
        "nameEn": "Nairobi Glass-and-Concrete Financial Tower",
        "category": "office",
        "style": "af",
        "interior": "office",
        "width": 11,
        "height": 14,
        "tags": ["나이로비", "어퍼힐", "금융타워", "마천루", "오피스", "nairobi", "upper-hill", "financial-tower", "cbd"],
        "doorEvents": [{"x": 4, "y": 13, "w": 3, "h": 1}],
        "stamps": [
            # Full 11w main banking shaft with 2-row concrete shoulder terrace at y=5..6
            deck("af_deck_conc", 0, 5, 11, 2),
            *walls("af_wall_conc", 0, 7, 12, 11, gf_rows=0),
            *walls("gl_wall_civic_white", 0, 12, 14, 11, gf_rows=2),
            # Stepped 7w Upper Hill glass crown shaft (x=2..8, y=0..6) with 3-row steel deck
            deck("gl_deck_steel", 2, 0, 7, 3),
            *walls("gl_wall_glass_dubai", 2, 3, 7, 7, gf_rows=0),
            # Sunlit curtain glass & vertical concrete-fin rhythm
            *win_row_2x1("m076_win_savannah_curtain_2x1", [3, 6], [3, 5]),
            *win_grid("gl_win_ribbon", [3, 4, 5, 6, 7], [4, 6]),
            *win_row_2x1("m076_win_savannah_curtain_2x1", [1, 4, 7], [7, 9, 11]),
            *win_grid("gl_win_ribbon", [1, 2, 3, 4, 5, 6, 7, 8, 9], [8, 10]),
            *win_grid("af_win_louver", [9], [7, 9, 11]),
            # Grand CBD corporate atrium lobby
            p("m076_door_cbd_atrium_3x1", 4, 13),
            p("gl_win_shop_2x1", 1, 13),
            p("gl_win_shop_2x1", 8, 13),
            *win_grid("gl_win_arched", [1, 2, 8, 9], [12]),
            p("gl_sign_civic_2x1", 4, 12),
            # Grounded pan-African spire crown & setback mechanical props
            p("m076_crown_panafrican_spire_3x2", 4, 0),
            p("af_prop_hvac", 3, 1),
            p("af_prop_antenna", 7, 1),
            p("af_prop_hvac", 1, 5),
            p("af_prop_sat_dish", 9, 5),
        ],
    })

    # 2. Silicon Savannah tech-hub glass cube (10x9)
    buildings.append({
        "id": "m076_silicon_savannah_tech_cube",
        "nameKo": "실리콘 사바나 테크허브 글래스큐브",
        "nameEn": "Silicon Savannah Tech-Hub Glass Cube",
        "category": "office",
        "style": "af",
        "interior": "office",
        "width": 10,
        "height": 9,
        "tags": ["실리콘사바나", "테크허브", "글래스큐브", "나이로비", "스타트업", "silicon-savannah", "tech-hub", "glass-cube", "nairobi"],
        "doorEvents": [{"x": 3, "y": 8, "w": 3, "h": 1}],
        "stamps": [
            # Sleek 10x9 architectural glass cube with 3-row steel solar roof deck
            deck("gl_deck_steel", 0, 0, 10, 3),
            *walls("af_wall_glass", 0, 3, 7, 10, gf_rows=0),
            *walls("af_wall_conc", 0, 7, 9, 10, gf_rows=2),
            # Alternating bronze-curtain & eco-breeze glass bays
            *win_row_2x1("m076_win_savannah_curtain_2x1", [1, 4, 7], [3, 5]),
            *win_row_2x1("m076_win_breeze_ecotech_2x1", [1, 4, 7], [4, 6]),
            *win_grid("gl_win_ribbon", [3, 6], [3, 5]),
            *win_grid("gl_win_ribbon", [3, 6], [4, 6]),
            # Ground-floor innovation showcase & LED tech billboard
            p("m076_sign_af_tech_led_3x1", 3, 7),
            *win_grid("gl_win_ribbon", [1, 2, 7, 8], [7]),
            p("m076_door_cbd_atrium_3x1", 3, 8),
            p("af_win_shop_2x1", 1, 8),
            p("af_win_shop_2x1", 7, 8),
            # Grounded solar arrays, skylight & comms dish on 3-row top deck
            p("af_prop_solar_2x1", 1, 1),
            p("gl_prop_skylight_2x1", 4, 1),
            p("af_prop_solar_2x1", 7, 1),
            p("af_prop_sat_dish", 2, 0),
            p("af_prop_hvac", 8, 0),
        ],
    })

    # 3. Johannesburg Sandton corporate HQ (12x13)
    buildings.append({
        "id": "m076_sandton_corporate_hq",
        "nameKo": "요하네스버그 샌튼 본사 빌딩",
        "nameEn": "Johannesburg Sandton Corporate HQ",
        "category": "office",
        "style": "af",
        "interior": "office",
        "width": 12,
        "height": 13,
        "tags": ["요하네스버그", "샌튼", "대기업본사", "오피스타워", "남아공", "johannesburg", "sandton", "corporate-hq", "cbd"],
        "doorEvents": [{"x": 4, "y": 12, "w": 3, "h": 1}, {"x": 9, "y": 12, "w": 2, "h": 1}],
        "stamps": [
            # Full 12w Sandton corporate podium with 2-row concrete deck at y=5..6
            deck("gl_deck_conc", 0, 5, 12, 2),
            *walls("gl_wall_sandstone", 0, 7, 13, 12, gf_rows=2),
            # Asymmetric left-shifted 8w gleaming corporate glass shaft (x=0..7, y=0..6) with 3-row steel deck
            deck("gl_deck_steel", 0, 0, 8, 3),
            *walls("gl_wall_glass_dubai", 0, 3, 7, 8, gf_rows=0),
            # Upper shaft bronze-glazed curtain bays
            *win_row_2x1("m076_win_savannah_curtain_2x1", [1, 4], [3, 5]),
            *win_grid("gl_win_ribbon", [1, 2, 3, 4, 5, 6], [4, 6]),
            *win_grid("gl_win_ribbon", [3, 6], [3, 5]),
            # Lower sandstone corporate podium glazed bays
            *win_row_2x1("m076_win_savannah_curtain_2x1", [1, 4, 7, 9], [7, 9]),
            *win_grid("gl_win_ribbon", [1, 2, 3, 4, 5, 6, 7, 8, 9, 10], [8, 10]),
            *win_grid("af_win_casement_lit", [1, 2, 9, 10], [11]),
            p("gl_sign_civic_2x1", 4, 11),
            # Dual street-level corporate portals
            p("m076_door_cbd_atrium_3x1", 4, 12),
            p("af_door_glass_2x1", 9, 12),
            p("gl_win_shop_2x1", 1, 12),
            p("gl_win_casement_lit", 3, 12),
            p("gl_win_casement_lit", 7, 12),
            p("gl_win_casement_lit", 8, 12),
            # Grounded executive penthouse, cooling tower & setback terrace HVAC/solar
            p("gl_prop_penthouse_2x2", 3, 0),
            p("af_prop_hvac", 1, 1),
            p("af_prop_antenna", 6, 1),
            p("af_prop_solar_2x1", 9, 5),
        ],
    })

    # 4. Lagos Victoria Island glass office (9x13)
    buildings.append({
        "id": "m076_lagos_vi_glass_office",
        "nameKo": "라고스 빅토리아아일랜드 유리 오피스",
        "nameEn": "Lagos Victoria Island Glass Office",
        "category": "office",
        "style": "af",
        "interior": "office",
        "width": 9,
        "height": 13,
        "tags": ["라고스", "빅토리아아일랜드", "유리오피스", "나이지리아", "마천루", "lagos", "victoria-island", "glass-office", "cbd"],
        "doorEvents": [{"x": 3, "y": 12, "w": 3, "h": 1}],
        "stamps": [
            # Full 9w coastal Atlantic glass tower with 3-row top concrete deck
            deck("af_deck_conc", 0, 0, 9, 3),
            *walls("af_wall_glass", 0, 3, 11, 9, gf_rows=0),
            *walls("af_wall_white", 0, 11, 13, 9, gf_rows=2),
            # Gleaming curtain-wall center core (x=2..6)
            *walls("gl_wall_glass_dubai", 2, 3, 11, 5, gf_rows=0),
            *win_row_2x1("m076_win_savannah_curtain_2x1", [2, 5], [3, 5, 7, 9]),
            *win_grid("gl_win_ribbon", [2, 3, 4, 5, 6], [4, 6, 8, 10]),
            *win_grid("af_win_louver", [1, 7], [3, 4, 5, 6, 7, 8, 9, 10]),
            # Ground-floor corporate lobby & retail banking bays
            p("m076_door_cbd_atrium_3x1", 3, 12),
            p("af_win_shop_2x1", 1, 12),
            p("af_win_shop_2x1", 6, 12),
            p("gl_sign_civic_2x1", 3, 11),
            *win_grid("gl_win_ribbon", [1, 2, 6, 7], [11]),
            # Grounded cooling tower, satellite dish & HVAC on 3-row deck
            p("gl_prop_cooling_tower_2x2", 3, 0),
            p("af_prop_sat_dish", 1, 1),
            p("af_prop_hvac", 6, 1),
            p("af_prop_antenna", 7, 1),
        ],
    })

    # 5. Kigali sunlit innovation center (11x7)
    buildings.append({
        "id": "m076_kigali_innovation_center",
        "nameKo": "키갈리 선릿 이노베이션 센터",
        "nameEn": "Kigali Sunlit Innovation Center",
        "category": "civic",
        "style": "af",
        "interior": "office",
        "width": 11,
        "height": 7,
        "tags": ["키갈리", "이노베이션센터", "르완다", "혁신허브", "돔", "kigali", "innovation-center", "rwanda", "eco"],
        "doorEvents": [{"x": 4, "y": 6, "w": 3, "h": 1}],
        "stamps": [
            # Wide 11x7 Kigali sunlit white & warm terracotta innovation center with 3-row white terrace deck
            deck("af_deck_white", 0, 0, 11, 3),
            *walls("af_wall_white", 0, 3, 7, 11, gf_rows=1),
            # Eco-breeze sunlit innovation windows & bright glazed labs
            *win_row_2x1("m076_win_breeze_ecotech_2x1", [1, 4, 7], [3, 4]),
            *win_grid("af_win_breeze", [3, 6, 9], [3, 4]),
            *win_row_2x1("m076_win_savannah_curtain_2x1", [1, 8], [5]),
            p("m076_sign_af_tech_led_3x1", 4, 5),
            # Welcoming central atrium portal & flanking glass galleries
            p("m076_door_cbd_atrium_3x1", 4, 6),
            p("gl_win_shop_2x1", 1, 6),
            p("gl_win_shop_2x1", 8, 6),
            # Iconic Kigali pavilion dome flanked by solar arrays & skylights on 3-row deck
            p("af_prop_dome_2x2", 4, 0),
            p("af_prop_solar_2x1", 1, 1),
            p("gl_prop_skylight_2x1", 8, 1),
            p("af_prop_sat_dish", 7, 1),
        ],
    })

    # 6. African development bank tower (11x14)
    buildings.append({
        "id": "m076_afdb_development_tower",
        "nameKo": "아프리카 개발은행 타워",
        "nameEn": "African Development Bank Tower",
        "category": "civic",
        "style": "af",
        "interior": "office",
        "width": 11,
        "height": 14,
        "tags": ["개발은행", "금융본부", "국제기구", "아비장", "나이로비", "development-bank", "afdb", "finance", "tower"],
        "doorEvents": [{"x": 4, "y": 13, "w": 3, "h": 1}],
        "stamps": [
            # Full 11w civic-white granite podium with 2-row white deck at y=6..7
            deck("af_deck_white", 0, 6, 11, 2),
            *walls("gl_wall_civic_white", 0, 8, 14, 11, gf_rows=2),
            # Recessed 7w central institutional tower shaft (x=2..8, y=0..7) with 3-row concrete deck
            deck("gl_deck_conc", 2, 0, 7, 3),
            *walls("gl_wall_civic_white", 2, 3, 8, 7, gf_rows=0),
            # Central glazed banking core (x=4..6) flanked by formal white stone pilasters
            *walls("gl_wall_glass_dubai", 4, 3, 12, 3, gf_rows=0),
            *win_grid("gl_win_ribbon", [4, 5, 6], [3, 4, 5, 6, 7, 8, 9, 10, 11]),
            *win_grid("gl_win_arched", [3, 7], [3, 5, 7]),
            *win_grid("af_win_breeze", [3, 7], [4, 6]),
            *win_row_2x1("m076_win_savannah_curtain_2x1", [1, 8], [8, 10]),
            *win_grid("gl_win_arched", [1, 2, 8, 9], [9, 11]),
            # Ceremonial multilateral bank entrance
            p("m076_door_cbd_atrium_3x1", 4, 13),
            p("gl_win_shop_2x1", 1, 13),
            p("gl_win_shop_2x1", 8, 13),
            p("gl_sign_civic_2x1", 4, 12),
            *win_grid("gl_win_arched", [1, 2, 8, 9], [12]),
            # Grounded landmark crown spire & terrace props
            p("m076_crown_panafrican_spire_3x2", 4, 0),
            p("af_prop_hvac", 3, 1),
            p("af_prop_hvac", 7, 1),
            p("af_prop_water_tank", 1, 6),
            p("af_prop_sat_dish", 9, 6),
        ],
    })

    # 7. Modern 5-star business hotel (12x12)
    buildings.append({
        "id": "m076_cbd_fivestar_business_hotel",
        "nameKo": "CBD 5성급 비즈니스 호텔",
        "nameEn": "Modern 5-Star Business Hotel",
        "category": "hotel",
        "style": "af",
        "interior": "hotel",
        "width": 12,
        "height": 12,
        "tags": ["비즈니스호텔", "5성급호텔", "럭셔리호텔", "나이로비", "샌튼", "business-hotel", "5-star", "hotel", "cbd"],
        "doorEvents": [{"x": 4, "y": 11, "w": 3, "h": 1}, {"x": 9, "y": 11, "w": 2, "h": 1}],
        "stamps": [
            # Prestigious 12x12 warm sandstone & white executive hotel with 3-row sand terrace deck
            deck("gl_deck_sand", 0, 0, 12, 3),
            *walls("gl_wall_sandstone", 0, 3, 10, 12, gf_rows=0),
            *walls("af_wall_white", 0, 10, 12, 12, gf_rows=2),
            # Central executive panoramic lounge spine (x=4..7)
            *walls("af_wall_glass", 4, 3, 10, 4, gf_rows=0),
            *win_row_2x1("m076_win_savannah_curtain_2x1", [4, 6], [3, 5, 7, 9]),
            *win_grid("gl_win_ribbon", [4, 5, 6, 7], [4, 6, 8]),
            # Warm sunlit guest room bays left & right
            *win_grid("af_win_casement", [1, 2, 3, 8, 9, 10], [3, 4, 5, 6, 7, 8, 9], lit_part="af_win_casement_lit"),
            # Grand porte-cochere lobby + restaurant terrace entrance
            p("m076_door_cbd_atrium_3x1", 4, 11),
            p("af_door_glass_2x1", 9, 11),
            p("af_win_shop_2x1", 1, 11),
            p("af_win_casement_lit", 3, 11),
            p("af_win_casement_lit", 7, 11),
            p("af_win_casement_lit", 8, 11),
            p("af_awning_yellow_2x1", 1, 10),
            p("af_awning_teal_2x1", 9, 10),
            p("gl_sign_civic_2x1", 4, 10),
            # Grounded executive rooftop penthouse, cooling tower & solar array
            p("gl_prop_penthouse_2x2", 5, 0),
            p("gl_prop_cooling_tower_2x2", 1, 0),
            p("af_prop_solar_2x1", 8, 1),
            p("af_prop_hvac", 10, 1),
        ],
    })

    # 8. Urban glass shopping mall (15x9)
    buildings.append({
        "id": "m076_urban_glass_shopping_mall",
        "nameKo": "어반 글래스 쇼핑몰",
        "nameEn": "Urban Glass Shopping Mall",
        "category": "commercial",
        "style": "af",
        "interior": "shop",
        "width": 15,
        "height": 9,
        "tags": ["쇼핑몰", "복합쇼핑몰", "투리버스", "샌튼시티", "글래스몰", "shopping-mall", "retail", "glass-mall", "cbd"],
        "doorEvents": [
            {"x": 2, "y": 8, "w": 2, "h": 1},
            {"x": 6, "y": 8, "w": 3, "h": 1},
            {"x": 11, "y": 8, "w": 2, "h": 1},
        ],
        "stamps": [
            # Broad 15w mall retail podium (y=3..8) with 2-row concrete roof deck at y=3..4
            deck("af_deck_conc", 0, 3, 15, 2),
            *walls("af_wall_white", 0, 5, 9, 15, gf_rows=1),
            # Raised 7w glass atrium clerestory lantern (x=4..10, y=0..4) with 2-row steel deck
            deck("gl_deck_steel", 4, 0, 7, 2),
            *walls("gl_wall_glass_dubai", 4, 2, 8, 7, gf_rows=0),
            # Giant digital media LED billboards & showcase glazing
            p("m076_sign_af_tech_led_3x1", 6, 3),
            p("m076_sign_af_tech_led_3x1", 1, 5),
            p("m076_sign_af_tech_led_3x1", 11, 5),
            *win_row_2x1("m076_win_savannah_curtain_2x1", [5, 8], [2, 4, 6]),
            *win_grid("gl_win_ribbon", [7], [2, 4, 6]),
            *win_row_2x1("gl_win_shop_2x1", [1, 12], [6]),
            *win_row_2x1("m076_win_breeze_ecotech_2x1", [4, 9], [7]),
            *win_grid("gl_win_ribbon", [1, 13], [7]),
            # Triple street-level mall portals & storefront bays
            p("m076_door_cbd_atrium_3x1", 6, 8),
            p("af_door_glass_2x1", 2, 8),
            p("af_door_glass_2x1", 11, 8),
            p("af_win_shop_2x1", 4, 8),
            p("af_win_shop_2x1", 9, 8),
            p("af_awning_yellow_2x1", 2, 7),
            p("af_awning_yellow_2x1", 11, 7),
            # Grounded central atrium glass dome & flanking skylights on solid roof rows
            p("gl_prop_dome_2x2", 6, 0),
            p("gl_prop_skylight_2x1", 1, 3),
            p("gl_prop_skylight_2x1", 12, 3),
            p("af_prop_hvac", 3, 3),
            p("af_prop_hvac", 11, 3),
        ],
    })

    # 9. Helipad skyscraper headquarters (11x14)
    buildings.append({
        "id": "m076_helipad_hq_skyscraper",
        "nameKo": "헬리패드 마천루 본사",
        "nameEn": "Helipad Skyscraper Headquarters",
        "category": "office",
        "style": "af",
        "interior": "office",
        "width": 11,
        "height": 14,
        "tags": ["헬리패드", "초고층본사", "마천루", "비즈니스", "샌튼", "helipad", "skyscraper", "headquarters", "cbd"],
        "doorEvents": [{"x": 4, "y": 13, "w": 3, "h": 1}],
        "stamps": [
            # Full 11w bold corporate skyscraper with 3-row steel helipad roof deck at y=0..2
            deck("gl_deck_steel", 0, 0, 11, 3),
            *walls("gl_wall_glass_dubai", 0, 3, 12, 11, gf_rows=0),
            *walls("af_wall_conc", 0, 12, 14, 11, gf_rows=2),
            # Sleek vertical corporate curtain-wall & ribbon rhythm
            *win_row_2x1("m076_win_savannah_curtain_2x1", [1, 4, 7], [3, 5, 7, 9, 11]),
            *win_grid("gl_win_ribbon", [1, 2, 3, 4, 5, 6, 7, 8, 9], [4, 6, 8, 10]),
            *win_grid("gl_win_ribbon", [9], [3, 5, 7, 9, 11]),
            # Grand executive corporate lobby
            p("m076_door_cbd_atrium_3x1", 4, 13),
            p("gl_win_shop_2x1", 1, 13),
            p("gl_win_shop_2x1", 8, 13),
            p("m076_sign_af_tech_led_3x1", 4, 12),
            *win_grid("gl_win_ribbon", [1, 2, 8, 9], [12]),
            # Grounded 3x3 helipad fully inside 11x3 top steel deck + flanking comms/HVAC
            p("gl_prop_helipad_3x3", 4, 0),
            p("af_prop_hvac", 1, 1),
            p("af_prop_hvac", 2, 1),
            p("af_prop_antenna", 8, 1),
            p("af_prop_sat_dish", 9, 1),
        ],
    })

    # 10. Telecommunications & broadcast tower (7x14)
    buildings.append({
        "id": "m076_telecom_broadcast_tower",
        "nameKo": "통신·방송 타워",
        "nameEn": "Telecommunications & Broadcast Tower",
        "category": "civic",
        "style": "af",
        "interior": "office",
        "width": 7,
        "height": 14,
        "tags": ["통신타워", "방송국", "텔레콤", "안테나", "나이로비", "telecom", "broadcast", "tower", "media"],
        "doorEvents": [{"x": 2, "y": 13, "w": 3, "h": 1}],
        "stamps": [
            # Slender 7x14 Safaricom/Telkom-style telecom tower with 3-row steel crown deck
            deck("gl_deck_steel", 0, 0, 7, 3),
            *walls("af_wall_conc", 0, 3, 12, 7, gf_rows=0),
            *walls("gl_wall_civic_white", 0, 12, 14, 7, gf_rows=2),
            # Vertical dark-glass telemetry spine (x=2..4)
            *walls("af_wall_glass", 2, 3, 12, 3, gf_rows=0),
            *win_row_2x1("m076_win_savannah_curtain_2x1", [2], [3, 5, 7, 9, 11]),
            *win_grid("gl_win_ribbon", [4], [3, 5, 7, 9, 11]),
            *win_grid("gl_win_ribbon", [2, 3, 4], [4, 6, 8, 10]),
            *win_grid("af_win_louver", [1, 5], [3, 5, 7, 9, 11]),
            # Digital network LED sign & broadcast atrium entry
            p("m076_sign_af_tech_led_3x1", 2, 12),
            p("m076_door_cbd_atrium_3x1", 2, 13),
            *win_grid("gl_win_ribbon", [1, 5], [12, 13]),
            # Iconic telecom broadcast spire + dual satellite dishes & mast on 3-row top deck
            p("m076_crown_panafrican_spire_3x2", 2, 0),
            p("af_prop_sat_dish", 1, 1),
            p("af_prop_sat_dish", 5, 1),
            p("af_prop_antenna", 1, 0),
            p("af_prop_antenna", 5, 0),
        ],
    })

    # 11. Green-terrace eco office block (12x10)
    buildings.append({
        "id": "m076_green_terrace_eco_office",
        "nameKo": "그린 테라스 에코 오피스",
        "nameEn": "Green-Terrace Eco Office Block",
        "category": "office",
        "style": "af",
        "interior": "office",
        "width": 12,
        "height": 10,
        "tags": ["에코오피스", "그린테라스", "친환경빌딩", "키갈리", "나이로비", "eco-office", "green-terrace", "biophilic", "sustainable"],
        "doorEvents": [{"x": 4, "y": 9, "w": 3, "h": 1}],
        "stamps": [
            # Lower 12w sunlit sandstone/white eco-block with 2-row white terrace deck at y=4..5
            deck("af_deck_white", 0, 4, 12, 2),
            *walls("af_wall_white", 0, 6, 10, 12, gf_rows=1),
            # Stepped 8w upper green-terrace pavilion (x=2..9, y=0..5) with 2-row ochre deck
            deck("af_deck_ochre", 2, 0, 8, 2),
            *walls("gl_wall_sandstone", 2, 2, 6, 8, gf_rows=0),
            # Cascading eco-breeze green planter bays on every tier
            *win_row_2x1("m076_win_breeze_ecotech_2x1", [3, 5, 7], [2, 4]),
            *win_grid("gl_win_ribbon", [3, 4, 5, 6, 7, 8], [3, 5]),
            *win_row_2x1("m076_win_breeze_ecotech_2x1", [1, 4, 7, 9], [6, 8]),
            *win_row_2x1("m076_win_savannah_curtain_2x1", [1, 4, 7, 9], [7]),
            # Ground-floor sustainable lobby & flanking glass studios
            p("m076_door_cbd_atrium_3x1", 4, 9),
            p("gl_win_shop_2x1", 1, 9),
            p("gl_win_shop_2x1", 8, 9),
            p("af_win_breeze", 3, 9),
            p("af_win_breeze", 7, 9),
            p("af_win_breeze", 10, 9),
            # Grounded rooftop solar arrays, skylight & water-harvesting tank
            p("af_prop_solar_2x1", 3, 0),
            p("gl_prop_skylight_2x1", 5, 0),
            p("af_prop_solar_2x1", 7, 0),
            p("af_prop_water_tank", 1, 4),
            p("af_prop_hvac", 10, 4),
        ],
    })

    # 12. Breeze-block modernist ministry tower (10x12)
    buildings.append({
        "id": "m076_breeze_modernist_ministry",
        "nameKo": "브리즈블록 모더니스트 정부청사",
        "nameEn": "Breeze-Block Modernist Ministry Tower",
        "category": "civic",
        "style": "af",
        "interior": "office",
        "width": 10,
        "height": 12,
        "tags": ["정부청사", "브리즈블록", "모더니즘", "아프리카모던", "공공기관", "ministry", "breeze-block", "modernist", "civic"],
        "doorEvents": [{"x": 4, "y": 11, "w": 2, "h": 1}],
        "stamps": [
            # Classic 10x12 tropical-modernist concrete & terracotta ministry tower with 3-row concrete deck
            deck("af_deck_conc", 0, 0, 10, 3),
            *walls("af_wall_conc", 0, 3, 10, 10, gf_rows=0),
            *walls("af_wall_adobe", 0, 10, 12, 10, gf_rows=2),
            # Iconic deep perforated breeze-block & louver brise-soleil elevation
            *win_row_2x1("m076_win_breeze_ecotech_2x1", [1, 4, 7], [3, 5, 7]),
            *win_grid("af_win_breeze", [1, 2, 3, 4, 5, 6, 7, 8], [4, 6, 8]),
            *win_grid("af_win_louver", [3, 6], [3, 5, 7]),
            *win_grid("af_win_louver", [1, 2, 3, 4, 5, 6, 7, 8], [9]),
            # Ceremonial civic ministry entrance & crest sign
            p("gl_door_civic_2x1", 4, 11),
            p("gl_sign_civic_2x1", 4, 10),
            p("gl_win_shop_2x1", 1, 11),
            p("gl_win_shop_2x1", 7, 11),
            *win_grid("af_win_arch_maghreb", [1, 2, 7, 8], [10]),
            # Grounded mechanical penthouse, modernist parapet screen & comms mast
            p("gl_prop_penthouse_2x2", 4, 0),
            p("af_prop_crenel_2x1", 1, 1),
            p("af_prop_crenel_2x1", 7, 1),
            p("af_prop_antenna", 8, 0),
        ],
    })

    # 13. Twin-wing commercial plaza (14x11)
    buildings.append({
        "id": "m076_twin_wing_commercial_plaza",
        "nameKo": "트윈윙 커머셜 플라자",
        "nameEn": "Twin-Wing Commercial Plaza",
        "category": "commercial",
        "style": "af",
        "interior": "office",
        "width": 14,
        "height": 11,
        "tags": ["트윈타워", "커머셜플라자", "복합상가", "오피스플라자", "나이로비", "twin-wing", "commercial-plaza", "mixed-use", "cbd"],
        "doorEvents": [{"x": 2, "y": 10, "w": 2, "h": 1}, {"x": 10, "y": 10, "w": 2, "h": 1}],
        "stamps": [
            # Broad 14w sunlit retail & atrium bridge podium (y=5..10) with 2-row concrete deck at y=5..6
            deck("gl_deck_conc", 0, 5, 14, 2),
            *walls("af_wall_white", 0, 7, 11, 14, gf_rows=1),
            # Left 5w glass commercial wing (x=0..4, y=0..6) with 2-row steel deck
            deck("gl_deck_steel", 0, 0, 5, 2),
            *walls("af_wall_glass", 0, 2, 7, 5, gf_rows=0),
            # Right 5w glass commercial wing (x=9..13, y=0..6) with 2-row steel deck
            deck("gl_deck_steel", 9, 0, 5, 2),
            *walls("af_wall_glass", 9, 2, 7, 5, gf_rows=0),
            # Twin-wing bronze curtain facades
            *win_row_2x1("m076_win_savannah_curtain_2x1", [1, 10], [2, 4, 6]),
            *win_grid("gl_win_ribbon", [1, 2, 3, 10, 11, 12], [3, 5]),
            *win_grid("gl_win_ribbon", [3, 12], [2, 4, 6]),
            # Central bridge podium LED media board & glazed mall promenade
            p("m076_sign_af_tech_led_3x1", 5, 7),
            *win_row_2x1("m076_win_breeze_ecotech_2x1", [1, 11], [7]),
            *win_row_2x1("gl_win_shop_2x1", [1, 4, 8, 11], [8]),
            *win_grid("gl_win_ribbon", [6, 7], [8]),
            *win_row_2x1("m076_win_savannah_curtain_2x1", [5, 7], [9]),
            # Dual street-level wing portals + central showroom windows
            p("af_door_glass_2x1", 2, 10),
            p("af_door_glass_2x1", 10, 10),
            p("gl_win_shop_2x1", 5, 10),
            p("gl_win_shop_2x1", 7, 10),
            p("af_awning_teal_2x1", 2, 9),
            p("af_awning_teal_2x1", 10, 9),
            # Grounded props on each solid roof deck (left wing, right wing, center bridge deck)
            p("af_prop_solar_2x1", 1, 0),
            p("af_prop_hvac", 3, 0),
            p("af_prop_solar_2x1", 10, 0),
            p("af_prop_sat_dish", 12, 0),
            p("gl_prop_skylight_2x1", 6, 5),
        ],
    })

    # 14. Startup coworking glass midrise (8x8)
    buildings.append({
        "id": "m076_startup_coworking_midrise",
        "nameKo": "스타트업 코워킹 글래스 미드라이즈",
        "nameEn": "Startup Coworking Glass Midrise",
        "category": "office",
        "style": "af",
        "interior": "office",
        "width": 8,
        "height": 8,
        "tags": ["스타트업", "코워킹", "미드라이즈", "야바콘밸리", "웨스트랜즈", "startup", "coworking", "midrise", "tech"],
        "doorEvents": [{"x": 3, "y": 7, "w": 2, "h": 1}],
        "stamps": [
            # Vibrant 8x8 Westlands / Yaba / Cape Town coworking midrise with 2-row ochre deck
            deck("af_deck_ochre", 0, 0, 8, 2),
            *walls("af_wall_glass", 0, 2, 6, 8, gf_rows=0),
            *walls("af_wall_bokaap_teal", 0, 6, 8, 8, gf_rows=2),
            # Bright startup loft glazing + eco planter windows
            *win_row_2x1("m076_win_savannah_curtain_2x1", [1, 4], [2, 4]),
            *win_row_2x1("m076_win_breeze_ecotech_2x1", [1, 4], [3, 5]),
            *win_grid("gl_win_ribbon", [3, 6], [2, 3, 4, 5]),
            # Colorful street-level cafe/coworking entrance & digital startup sign
            p("gl_sign_civic_2x1", 3, 6),
            p("af_awning_yellow_2x1", 1, 6),
            p("af_awning_yellow_2x1", 5, 6),
            p("af_door_glass_2x1", 3, 7),
            p("af_win_shop_2x1", 1, 7),
            p("af_win_shop_2x1", 5, 7),
            # Grounded solar panels, HVAC & antenna on 2-row ochre roof
            p("af_prop_solar_2x1", 1, 0),
            p("gl_prop_skylight_2x1", 4, 0),
            p("af_prop_hvac", 6, 0),
        ],
    })

    # 15. International airline HQ building (13x10)
    buildings.append({
        "id": "m076_intl_airline_hq",
        "nameKo": "국제 항공사 본사 빌딩",
        "nameEn": "International Airline HQ Building",
        "category": "office",
        "style": "af",
        "interior": "office",
        "width": 13,
        "height": 10,
        "tags": ["항공사본사", "국제항공", "에티오피아항공", "케냐항공", "본사", "airline-hq", "aviation", "corporate", "cbd"],
        "doorEvents": [
            {"x": 2, "y": 9, "w": 2, "h": 1},
            {"x": 5, "y": 9, "w": 3, "h": 1},
            {"x": 9, "y": 9, "w": 2, "h": 1},
        ],
        "stamps": [
            # Wide 13w aerodynamic wing-roofed airline HQ podium (y=3..9) with 3-row sloped steel roof
            *sloped_roof("gl_roof_steel", 0, 3, 13, rows=3),
            *walls("gl_wall_civic_white", 0, 6, 10, 13, gf_rows=1),
            # Central 5w elevated flight-ops & executive glass tower (x=4..8, y=0..6) with 2-row steel deck
            deck("gl_deck_steel", 4, 0, 5, 2),
            *walls("gl_wall_glass_dubai", 4, 2, 7, 5, gf_rows=0),
            # Sleek aviation ribbon glazing across tower & horizontal wings
            *win_row_2x1("m076_win_savannah_curtain_2x1", [5], [2, 4]),
            *win_grid("gl_win_ribbon", [7], [2, 4]),
            *win_grid("gl_win_ribbon", [5, 6, 7], [3, 5]),
            *win_row_2x1("m076_win_savannah_curtain_2x1", [1, 4, 7, 10], [6, 7]),
            *win_grid("gl_win_ribbon", [3, 6, 9], [6, 7]),
            p("m076_sign_af_tech_led_3x1", 5, 8),
            *win_grid("gl_win_ribbon", [1, 2, 3, 9, 10, 11], [8]),
            # Grand symmetric terminal-style HQ portals
            p("gl_door_terminal_2x1", 2, 9),
            p("m076_door_cbd_atrium_3x1", 5, 9),
            p("gl_door_terminal_2x1", 9, 9),
            p("af_win_casement_lit", 1, 9),
            p("af_win_casement_lit", 11, 9),
            # Grounded aviation communications dish & skylight strictly inside central steel deck
            p("gl_prop_skylight_2x1", 5, 0),
            p("af_prop_sat_dish", 7, 0),
            p("af_prop_antenna", 6, 1),
        ],
    })

    # 16. Convention & trade center hall (15x8)
    buildings.append({
        "id": "m076_convention_trade_center",
        "nameKo": "컨벤션·무역센터 홀",
        "nameEn": "Convention & Trade Center Hall",
        "category": "civic",
        "style": "af",
        "interior": "office",
        "width": 15,
        "height": 8,
        "tags": ["컨벤션센터", "무역센터", "전시홀", "국제회의장", "키갈리", "convention-center", "trade-hall", "exhibition", "civic"],
        "doorEvents": [
            {"x": 2, "y": 7, "w": 2, "h": 1},
            {"x": 6, "y": 7, "w": 3, "h": 1},
            {"x": 11, "y": 7, "w": 2, "h": 1},
        ],
        "stamps": [
            # Broad 15x8 international convention & trade hall with 3-row sunlit white terrace deck
            deck("af_deck_white", 0, 0, 15, 3),
            *walls("gl_wall_sandstone", 0, 3, 6, 15, gf_rows=0),
            *walls("af_wall_white", 0, 6, 8, 15, gf_rows=2),
            # Monumental arched colonnade & sunlit convention glass bays
            *win_row_2x1("m076_win_breeze_ecotech_2x1", [1, 4, 9, 12], [3]),
            *win_row_2x1("m076_win_savannah_curtain_2x1", [6], [3]),
            *win_grid("gl_win_ribbon", [3, 8, 11], [3]),
            *win_grid("gl_win_arched", [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13], [4]),
            *win_row_2x1("gl_win_shop_2x1", [1, 4, 9, 12], [5]),
            p("gl_sign_civic_2x1", 6, 5),
            # Grand triple convention entrances & shaded red/yellow ceremonial awnings
            p("gl_door_civic_2x1", 2, 7),
            p("m076_door_cbd_atrium_3x1", 6, 7),
            p("gl_door_civic_2x1", 11, 7),
            p("gl_win_shop_2x1", 4, 7),
            p("gl_win_shop_2x1", 9, 7),
            p("af_awning_red_2x1", 2, 6),
            p("af_awning_yellow_2x1", 11, 6),
            p("m076_sign_af_tech_led_3x1", 6, 6),
            # Grounded central convention dome, flanking skylights & solar arrays on 3-row deck
            p("gl_prop_dome_2x2", 6, 0),
            p("gl_prop_skylight_2x1", 2, 1),
            p("gl_prop_skylight_2x1", 11, 1),
            p("af_prop_solar_2x1", 4, 1),
            p("af_prop_solar_2x1", 9, 1),
        ],
    })

    # 17. Luxury department store (11x9)
    buildings.append({
        "id": "m076_luxury_department_store",
        "nameKo": "럭셔리 백화점",
        "nameEn": "Luxury Department Store",
        "category": "commercial",
        "style": "af",
        "interior": "shop",
        "width": 11,
        "height": 9,
        "tags": ["백화점", "럭셔리쇼핑", "플래그십스토어", "샌튼", "나이로비", "department-store", "luxury", "retail", "shopping"],
        "doorEvents": [{"x": 4, "y": 8, "w": 3, "h": 1}],
        "stamps": [
            # Upscale 11x9 warm sandstone & terracotta-accented luxury department store with 3-row sand deck
            deck("gl_deck_sand", 0, 0, 11, 3),
            *walls("gl_wall_sandstone", 0, 3, 7, 11, gf_rows=0),
            *walls("af_wall_bokaap_orange", 0, 7, 9, 11, gf_rows=2),
            # Rich showcase windows & backlit flagship displays
            *win_row_2x1("m076_win_savannah_curtain_2x1", [1, 4, 7], [3, 5]),
            *win_grid("gl_win_arched", [1, 2, 3, 4, 5, 6, 7, 8, 9], [4]),
            *win_grid("af_win_casement_lit", [3, 6, 9], [3, 5]),
            *win_row_2x1("gl_win_shop_2x1", [1, 4, 7], [6]),
            # Grand bronze-canopy boutique entry, LED fashion board & teal awnings
            p("m076_sign_af_tech_led_3x1", 4, 7),
            p("af_awning_teal_2x1", 1, 7),
            p("af_awning_teal_2x1", 8, 7),
            p("m076_door_cbd_atrium_3x1", 4, 8),
            p("af_win_shop_2x1", 1, 8),
            p("af_win_shop_2x1", 8, 8),
            # Grounded executive rooftop penthouse, skylights & HVAC
            p("gl_prop_penthouse_2x2", 4, 0),
            p("gl_prop_skylight_2x1", 1, 1),
            p("gl_prop_skylight_2x1", 8, 1),
            p("af_prop_hvac", 7, 1),
        ],
    })

    # 18. Modern rooftop-lounge hotel (9x13)
    buildings.append({
        "id": "m076_rooftop_lounge_hotel",
        "nameKo": "루프탑 라운지 모던 호텔",
        "nameEn": "Modern Rooftop-Lounge Hotel",
        "category": "hotel",
        "style": "af",
        "interior": "hotel",
        "width": 9,
        "height": 13,
        "tags": ["루프탑라운지", "부티크호텔", "스카이풀", "웨스트랜즈", "샌튼", "rooftop-lounge", "hotel", "sky-pool", "luxury"],
        "doorEvents": [{"x": 3, "y": 12, "w": 3, "h": 1}],
        "stamps": [
            # Tall 9x13 cosmopolitan rooftop-lounge hotel crowned with 3-row warm ochre terrace deck
            deck("af_deck_ochre", 0, 0, 9, 3),
            *walls("af_wall_white", 0, 3, 11, 9, gf_rows=0),
            *walls("gl_wall_sandstone", 0, 11, 13, 9, gf_rows=2),
            # Gleaming central panoramic elevator/suite glass spine (x=3..5)
            *walls("gl_wall_glass_dubai", 3, 3, 11, 3, gf_rows=0),
            *win_row_2x1("m076_win_savannah_curtain_2x1", [3], [3, 5, 7, 9]),
            *win_grid("gl_win_ribbon", [5], [3, 5, 7, 9]),
            *win_grid("gl_win_ribbon", [3, 4, 5], [4, 6, 8, 10]),
            # Flanking evening-lit luxury hotel suites & eco planter bays
            *win_grid("af_win_casement", [1, 2, 6, 7], [3, 4, 5, 6, 7, 8, 9, 10], lit_part="af_win_casement_lit"),
            # Flagship hotel porte-cochere lobby
            p("m076_door_cbd_atrium_3x1", 3, 12),
            p("gl_win_shop_2x1", 1, 12),
            p("gl_win_shop_2x1", 6, 12),
            p("af_awning_yellow_2x1", 1, 11),
            p("af_awning_yellow_2x1", 6, 11),
            p("gl_sign_civic_2x1", 3, 11),
            # Signature rooftop lounge, turquoise sky-pool & cedar pergola grounded on 3-row ochre deck
            p("m076_prop_rooftop_lounge_3x2", 3, 0),
            p("af_prop_hvac", 1, 1),
            p("af_prop_antenna", 7, 1),
        ],
    })

    # 19. Regional stock exchange building (12x10)
    buildings.append({
        "id": "m076_regional_stock_exchange",
        "nameKo": "아프리카 지역 증권거래소",
        "nameEn": "Regional Stock Exchange Building",
        "category": "civic",
        "style": "af",
        "interior": "office",
        "width": 12,
        "height": 10,
        "tags": ["증권거래소", "금융거래소", "NSE", "JSE", "NGX", "stock-exchange", "finance", "trading-floor", "cbd"],
        "doorEvents": [{"x": 4, "y": 9, "w": 3, "h": 1}, {"x": 9, "y": 9, "w": 2, "h": 1}],
        "stamps": [
            # Prestigious 12x10 regional stock exchange with 3-row steel roof deck
            deck("gl_deck_steel", 0, 0, 12, 3),
            *walls("gl_wall_glass_dubai", 0, 3, 7, 12, gf_rows=0),
            *walls("gl_wall_sandstone", 0, 7, 10, 12, gf_rows=2),
            # Double-height trading floor glass facade & live market ticker LED displays
            *win_row_2x1("m076_win_savannah_curtain_2x1", [1, 4, 7, 9], [3, 5]),
            *win_grid("gl_win_ribbon", [1, 2, 3, 4, 5, 6, 7, 8, 9, 10], [4]),
            p("m076_sign_af_tech_led_3x1", 1, 6),
            p("m076_sign_af_tech_led_3x1", 8, 6),
            *win_grid("gl_win_ribbon", [4, 5, 6, 7], [6]),
            # Classical-modern sandstone trading hall podium
            *win_grid("gl_win_arched", [1, 2, 3, 8, 9, 10], [7]),
            p("gl_sign_civic_2x1", 5, 7),
            *win_row_2x1("gl_win_shop_2x1", [1, 4, 7, 9], [8]),
            # Grand exchange portal + executive brokers entrance
            p("m076_door_cbd_atrium_3x1", 4, 9),
            p("gl_door_civic_2x1", 9, 9),
            p("gl_win_shop_2x1", 1, 9),
            p("gl_win_arched", 3, 9),
            p("gl_win_arched", 7, 9),
            p("gl_win_arched", 8, 9),
            # Grounded atrium skylight, satellite market feed dish & cooling tower
            p("gl_prop_cooling_tower_2x2", 1, 0),
            p("gl_prop_skylight_2x1", 5, 1),
            p("af_prop_solar_2x1", 8, 1),
            p("af_prop_sat_dish", 10, 0),
        ],
    })

    # 20. Flagship pan-African landmark skyscraper (15x14)
    buildings.append({
        "id": "m076_flagship_panafrican_landmark",
        "nameKo": "범아프리카 플래그십 랜드마크 마천루",
        "nameEn": "Flagship Pan-African Landmark Skyscraper",
        "category": "landmark",
        "style": "af",
        "interior": "office",
        "width": 15,
        "height": 14,
        "tags": ["범아프리카", "플래그십", "랜드마크", "초고층마천루", "나이로비", "pan-african", "flagship", "landmark", "skyscraper", "cbd"],
        "doorEvents": [
            {"x": 2, "y": 13, "w": 2, "h": 1},
            {"x": 6, "y": 13, "w": 3, "h": 1},
            {"x": 11, "y": 13, "w": 2, "h": 1},
        ],
        "stamps": [
            # Tier 1 (Ceremonial Plaza & Mall Podium): 15w (x=0..14, y=9..13) with 2-row ochre deck
            deck("af_deck_ochre", 0, 9, 15, 2),
            *walls("gl_wall_sandstone", 0, 11, 14, 15, gf_rows=2),
            # Tier 2 (Mid Sunlit Bronze-Glass Corporate Shaft): 11w (x=2..12, y=5..11) with 2-row steel deck
            deck("gl_deck_steel", 2, 5, 11, 2),
            *walls("af_wall_glass", 2, 7, 11, 11, gf_rows=0),
            # Tier 3 (Upper Crystalline Landmark Crown Shaft): 7w (x=4..10, y=0..7) with 3-row steel deck
            deck("gl_deck_steel", 4, 0, 7, 3),
            *walls("gl_wall_glass_dubai", 4, 3, 7, 7, gf_rows=0),
            # Shimmering tiered savannah curtain, eco-breeze & ribbon glazing across all 3 tiers
            *win_row_2x1("m076_win_savannah_curtain_2x1", [5, 8], [3, 5]),
            *win_grid("gl_win_ribbon", [5, 6, 7, 8, 9], [4, 6]),
            *win_grid("gl_win_ribbon", [7], [3, 5]),
            *win_row_2x1("m076_win_savannah_curtain_2x1", [3, 6, 9], [7, 9]),
            *win_row_2x1("m076_win_breeze_ecotech_2x1", [3, 6, 9], [8]),
            *win_grid("gl_win_ribbon", [5, 8, 11], [7, 8, 9]),
            p("m076_sign_af_tech_led_3x1", 6, 10),
            *win_grid("gl_win_ribbon", [3, 4, 10, 11], [10]),
            *win_row_2x1("gl_win_shop_2x1", [1, 3, 10, 12], [11]),
            *win_grid("gl_win_arched", [5, 6, 7, 8, 9], [11]),
            # Monumental triple-portal pan-African plaza entrance
            p("m076_door_cbd_atrium_3x1", 6, 13),
            p("gl_door_terminal_2x1", 2, 13),
            p("gl_door_terminal_2x1", 11, 13),
            p("af_win_shop_2x1", 4, 13),
            p("af_win_shop_2x1", 9, 13),
            p("gl_sign_civic_2x1", 6, 12),
            p("af_awning_yellow_2x1", 2, 12),
            p("af_awning_yellow_2x1", 11, 12),
            # Grounded flagship pan-African spire crown, dual comms antennas & setback terrace props
            p("m076_crown_panafrican_spire_3x2", 6, 0),
            p("af_prop_antenna", 5, 1),
            p("af_prop_antenna", 9, 1),
            p("af_prop_hvac", 3, 5),
            p("af_prop_sat_dish", 11, 5),
            p("af_prop_hvac", 1, 9),
            p("af_prop_sat_dish", 13, 9),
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
