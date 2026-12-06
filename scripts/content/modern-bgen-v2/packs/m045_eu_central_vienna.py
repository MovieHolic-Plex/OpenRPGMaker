"""Global Modern 2,000 Pack `m045_eu_central_vienna` — Vienna / Prague / Budapest Central European Townhouses, Coffeehouses & Cultural Halls (20 Buildings).

Generates 6 bespoke Central European modular 16px parts (`m045_*`) into:
  tiledata/modern-city/global2000/packs/m045_eu_central_vienna/parts/
and compiles 20 distinct Viennese, Prague, and Budapest buildings via `build_modern_pack(...)` into:
  tiledata/modern-city/global2000/packs/m045_eu_central_vienna/

Strict guarantees:
  - Locked `fable-city.json` palette (pv=0, av=0, #000000=0px, pixelDiff=0)
  - >= 2 roof rows on every volume; grounded rooftop props only on solid roof cells
  - Zero floating 8-connected components; zero opening overlaps
  - Flush bottom-row `doorEvents` matching every entrance

Run:
  PYTHONPATH=harness/building-gen python3 scripts/content/modern-bgen-v2/packs/m045_eu_central_vienna.py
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

PACK_ID = "m045_eu_central_vienna"
PACK_CODE = "m045"
REGION = "eu"
PACK_TITLE = "유럽 비엔나·프라하·중부유럽 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# 6 Bespoke Central European (Vienna / Prague / Budapest) Parts (`m045_*`)
# ---------------------------------------------------------------------------

def make_m045_prop_copper_cupola_2x2() -> Image.Image:
    """32x32 Vienna/Budapest Baroque verdigris-copper bell cupola with gilded finial & lantern drum."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    tl_out = rc("teal", 0)
    tl_dk = rc("teal", 1)
    tl_lo = rc("teal", 2)
    tl_md = rc("teal", 3)
    tl_hi = rc("teal", 4)
    tl_lt = rc("teal", 5)
    st_out = rc("stone", 0)
    st_lo = rc("stone", 2)
    st_md = rc("stone", 4)
    st_hi = rc("stone", 5)
    cr_md = rc("cream", 4)
    cr_hi = rc("cream", 5)
    cr_top = rc("cream", 6)
    gl_dk = rc("glass", 1)
    gl_md = rc("glass", 3)
    gl_hi = rc("glass", 5)
    yl_lo = rc("yellow", 2)
    yl_md = rc("yellow", 4)
    yl_hi = rc("yellow", 5)

    # 1. Gilded orb & needle spire finial (y=1..5)
    _fill(im, 15, 1, 17, 6, yl_lo)
    _set(im, 15, 1, yl_hi)
    _set(im, 16, 2, yl_md)
    _fill(im, 14, 3, 18, 5, yl_lo)
    _fill(im, 15, 3, 17, 5, yl_hi)

    # 2. Central European verdigris-copper onion/bell dome (y=5..16)
    dome_spans = [
        (5, 13, 19),
        (6, 11, 21),
        (7, 9, 23),
        (8, 8, 24),
        (9, 7, 25),
        (10, 6, 26),
        (11, 5, 27),
        (12, 5, 27),
        (13, 4, 28),
        (14, 4, 28),
        (15, 3, 29),
    ]
    for y, x0, x1 in dome_spans:
        _fill(im, x0, y, x1, y + 1, tl_out)
        for x in range(x0 + 1, x1 - 1):
            rib = (x - 16) % 4 == 0
            if x < 12:
                col = tl_lt if rib else tl_hi
            elif x < 18:
                col = tl_hi if rib else tl_md
            elif x < 23:
                col = tl_md if rib else tl_lo
            else:
                col = tl_lo if rib else tl_dk
            _set(im, x, y, col)
    # Gilded dome wreath cornice ring (y=15..16)
    _fill(im, 4, 15, 28, 16, yl_md)
    _fill(im, 5, 15, 16, 16, yl_hi)

    # 3. Classical limestone octagonal lantern drum with 3 arched windows (y=16..27)
    _fill(im, 4, 16, 28, 18, st_out)
    _fill(im, 5, 16, 27, 17, cr_top)
    _fill(im, 5, 17, 27, 18, cr_md)

    _fill(im, 5, 18, 27, 27, st_out)
    _fill(im, 6, 18, 26, 27, cr_hi)
    _fill(im, 6, 18, 8, 27, cr_top)
    _fill(im, 24, 18, 26, 27, st_md)
    # Recessed arched lantern windows (left x=8..12, center x=14..18, right x=20..24)
    for wx0, wx1 in ((8, 12), (14, 18), (20, 24)):
        _fill(im, wx0, 19, wx1, 26, st_out)
        _fill(im, wx0 + 1, 20, wx1 - 1, 25, gl_md)
        _fill(im, wx0 + 1, 20, wx1 - 1, 22, gl_dk)
        _set(im, wx0 + 1, 23, gl_hi)
        # Window keystone & sill
        _set(im, (wx0 + wx1) // 2, 19, cr_top)
        _fill(im, wx0, 25, wx1, 26, st_hi)
    # Fluted pilasters between lantern arches
    for px in (12, 18):
        _fill(im, px, 18, px + 2, 27, cr_top if px == 12 else cr_md)
        _set(im, px + 1, 18, yl_hi)

    # 4. Grounded rusticated limestone drum plinth flush to bottom y=31
    _fill(im, 3, 27, 29, 32, st_out)
    _fill(im, 4, 27, 28, 28, cr_top)
    _fill(im, 4, 28, 28, 30, cr_hi)
    _fill(im, 4, 30, 28, 31, st_md)
    for jx in (8, 15, 22):
        _fill(im, jx, 28, jx + 1, 31, st_lo)
    return im


def make_m045_prop_baroque_gable_2x1() -> Image.Image:
    """32x16 Prague/Vienna scrolled Baroque & Secession pediment gable crest (grounded)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("stone", 0)
    st_lo = rc("stone", 2)
    st_md = rc("stone", 4)
    cr_lo = rc("cream", 3)
    cr_md = rc("cream", 4)
    cr_hi = rc("cream", 5)
    cr_top = rc("cream", 6)
    och_md = rc("rooftile", 4)
    och_hi = rc("orange", 4)
    yl_md = rc("yellow", 3)
    yl_hi = rc("yellow", 5)
    gl_dk = rc("glass", 1)
    gl_md = rc("glass", 3)
    gl_hi = rc("glass", 5)

    # Grounded continuous cornice plinth (x=1..31, y=12..16)
    _fill(im, 1, 12, 31, 16, st_out)
    _fill(im, 2, 12, 30, 13, cr_top)
    _fill(im, 2, 13, 30, 15, cr_md)
    _fill(im, 2, 14, 30, 15, st_md)

    # Flanking Baroque corner urn finials (x=2..5, x=27..30, y=7..12)
    for ux in (2, 27):
        _fill(im, ux, 8, ux + 3, 12, st_out)
        _fill(im, ux + 1, 7, ux + 2, 12, cr_top if ux == 2 else cr_hi)
        _set(im, ux + 1, 7, yl_hi)

    # S-curved Baroque volute scrolls stepping toward center (y=5..12)
    _fill(im, 5, 7, 11, 12, st_out)
    _fill(im, 6, 8, 11, 12, cr_hi)
    _fill(im, 6, 8, 9, 9, cr_top)
    _fill(im, 7, 9, 10, 11, och_md)
    _fill(im, 21, 7, 27, 12, st_out)
    _fill(im, 21, 8, 26, 12, cr_md)
    _fill(im, 23, 8, 26, 9, cr_hi)
    _fill(im, 22, 9, 25, 11, och_md)

    # Central arched Baroque pediment crown (x=10..22, y=1..12)
    _fill(im, 10, 3, 22, 12, st_out)
    _fill(im, 12, 2, 20, 4, st_out)
    _fill(im, 14, 1, 18, 3, st_out)
    _fill(im, 15, 1, 17, 3, yl_hi)
    _fill(im, 11, 4, 21, 12, cr_hi)
    _fill(im, 13, 3, 19, 5, cr_top)
    # Warm Habsburg ochre stucco tympanum panel + gilded Secession sunburst & oculus
    _fill(im, 12, 5, 20, 11, och_md)
    _fill(im, 13, 5, 19, 6, och_hi)
    _fill(im, 14, 6, 18, 10, st_out)
    _fill(im, 15, 7, 17, 9, gl_md)
    _set(im, 15, 7, gl_hi)
    _set(im, 16, 8, gl_dk)
    # Gilded laurel swags flanking oculus
    _set(im, 13, 7, yl_hi)
    _set(im, 18, 7, yl_hi)
    _set(im, 13, 9, yl_md)
    _set(im, 18, 9, yl_md)
    _fill(im, 14, 4, 18, 5, yl_hi)
    # Subtle cornice shadow
    _fill(im, 5, 11, 27, 12, cr_lo)
    return im


def make_m045_win_secession_2x1() -> Image.Image:
    """32x16 Viennese Ringstrasse / Secession twin arched window with gilded frieze & flowerbox."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("stone", 0)
    st_lo = rc("stone", 2)
    st_md = rc("stone", 4)
    cr_md = rc("cream", 4)
    cr_hi = rc("cream", 5)
    cr_top = rc("cream", 6)
    tl_dk = rc("teal", 1)
    tl_md = rc("teal", 3)
    tl_hi = rc("teal", 4)
    gl_dk = rc("glass", 1)
    gl_md = rc("glass", 3)
    gl_hi = rc("glass", 5)
    yl_md = rc("yellow", 3)
    yl_hi = rc("yellow", 5)
    or_md = rc("orange", 4)
    fg_dk = rc("foliage", 2)
    fg_hi = rc("foliage", 4)
    rd_fl = rc("red", 4)

    # Molded cream stucco architrave & Secession gilded laurel lintel (y=0..3)
    _fill(im, 1, 0, 31, 3, st_out)
    _fill(im, 2, 0, 30, 1, cr_top)
    _fill(im, 2, 1, 30, 2, cr_hi)
    # Gilded laurel medallions along frieze
    for gx in (5, 9, 15, 21, 25):
        _fill(im, gx, 1, gx + 2, 2, yl_hi)
    _fill(im, 2, 2, 30, 3, tl_md)

    # Surrounding stucco piers (left x=1..3, center x=14..18, right x=29..31)
    _fill(im, 1, 3, 31, 14, st_out)
    _fill(im, 2, 3, 3, 13, cr_top)
    _fill(im, 14, 3, 18, 13, cr_hi)
    _fill(im, 15, 3, 16, 13, cr_top)
    _fill(im, 15, 4, 17, 6, yl_hi)  # central Secession gold ornament
    _fill(im, 29, 3, 30, 13, cr_md)

    # Twin arched multi-pane Jugendstil windows (x=3..14, x=18..29)
    for bx0, bx1, warm in ((3, 14, True), (18, 29, False)):
        _fill(im, bx0, 3, bx1, 13, tl_dk)
        _fill(im, bx0 + 1, 4, bx1 - 1, 12, gl_md)
        _fill(im, bx0 + 1, 4, bx1 - 1, 6, gl_dk)
        # Curved arch spandrel corners
        _set(im, bx0, 3, cr_hi)
        _set(im, bx1 - 1, 3, cr_hi)
        _set(im, bx0 + 1, 4, tl_hi)
        _set(im, bx1 - 2, 4, tl_hi)
        # Warm candlelit / afternoon glow + glass specular
        if warm:
            _fill(im, bx0 + 2, 8, bx1 - 2, 11, or_md)
            _fill(im, bx0 + 3, 9, bx1 - 3, 11, yl_hi)
            _set(im, bx0 + 2, 5, gl_hi)
        else:
            _fill(im, bx0 + 2, 8, bx1 - 2, 11, cr_hi)
            _set(im, bx0 + 2, 6, gl_hi)
            _set(im, bx0 + 3, 5, gl_hi)
        # Crisp cream/teal casement crossbars
        mid = (bx0 + bx1) // 2
        _fill(im, mid, 4, mid + 1, 12, cr_top)
        _fill(im, bx0 + 1, 7, bx1 - 1, 8, tl_hi)
        # Small Viennese balcony geranium box across sill (y=11..13)
        _fill(im, bx0 + 1, 11, bx1 - 1, 13, fg_dk)
        _set(im, bx0 + 2, 11, fg_hi)
        _set(im, bx0 + 4, 11, rd_fl)
        _set(im, bx0 + 6, 11, fg_hi)
        _set(im, bx0 + 8, 11, rd_fl)

    # Molded limestone sill & brackets (y=13..16)
    _fill(im, 1, 13, 31, 14, cr_top)
    _fill(im, 1, 14, 31, 15, st_md)
    _fill(im, 2, 15, 30, 16, st_lo)
    for cx in (4, 15, 26):
        _fill(im, cx, 14, cx + 2, 16, st_out)
    return im


def make_m045_door_imperial_2x1() -> Image.Image:
    """32x16 Habsburg Ringstrasse carved stone portal with gilded double doors (flush y=15)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("stone", 0)
    st_lo = rc("stone", 2)
    st_md = rc("stone", 4)
    st_hi = rc("stone", 5)
    cr_md = rc("cream", 4)
    cr_hi = rc("cream", 5)
    cr_top = rc("cream", 6)
    tl_out = rc("teal", 0)
    tl_dk = rc("teal", 1)
    tl_lo = rc("teal", 2)
    tl_md = rc("teal", 3)
    gl_dk = rc("glass", 1)
    gl_md = rc("glass", 3)
    gl_hi = rc("glass", 5)
    yl_lo = rc("yellow", 2)
    yl_md = rc("yellow", 4)
    yl_hi = rc("yellow", 5)

    # Grand classical entablature & keystone (y=0..4)
    _fill(im, 1, 0, 31, 4, st_out)
    _fill(im, 2, 0, 30, 1, cr_top)
    _fill(im, 2, 1, 30, 3, cr_hi)
    _fill(im, 2, 2, 30, 3, cr_md)
    # Gilded imperial crest keystone
    _fill(im, 14, 0, 18, 4, cr_top)
    _fill(im, 15, 1, 17, 3, yl_hi)

    # Flanking coupled limestone Ionic pilasters (x=2..6, x=26..30)
    _fill(im, 2, 4, 6, 15, st_out)
    _fill(im, 3, 4, 5, 14, cr_top)
    _fill(im, 5, 4, 6, 14, st_hi)
    _fill(im, 26, 4, 30, 15, st_out)
    _fill(im, 26, 4, 28, 14, cr_hi)
    _fill(im, 28, 4, 29, 14, st_md)
    # Gilded column capitals
    _fill(im, 2, 4, 6, 5, yl_md)
    _fill(im, 26, 4, 30, 5, yl_md)

    # Recessed arched fanlight & paneled imperial emerald-oak double doors (x=6..26, y=4..14)
    _fill(im, 6, 4, 26, 14, st_out)
    # Radial arched fanlight glass (y=4..7)
    _fill(im, 8, 4, 24, 7, gl_dk)
    _fill(im, 10, 4, 22, 6, gl_md)
    _set(im, 12, 5, gl_hi)
    _set(im, 19, 5, gl_hi)
    _fill(im, 15, 4, 17, 7, yl_hi)  # radial central spoke
    _set(im, 11, 5, yl_md)
    _set(im, 20, 5, yl_md)
    # Transom bar
    _fill(im, 7, 7, 25, 8, cr_top)

    # Twin paneled emerald-patina palace doors (left x=7..16, right x=16..25, y=8..14)
    _fill(im, 7, 8, 25, 14, tl_out)
    _fill(im, 8, 8, 15, 14, tl_lo)
    _fill(im, 17, 8, 24, 14, tl_dk)
    # Carved door relief panels + brass handles
    _fill(im, 9, 9, 14, 13, tl_md)
    _fill(im, 18, 9, 23, 13, tl_lo)
    _fill(im, 15, 8, 17, 14, st_out)
    _set(im, 14, 11, yl_hi)
    _set(im, 17, 11, yl_hi)
    _set(im, 11, 10, yl_lo)
    _set(im, 20, 10, yl_lo)

    # Flush stepped granite entrance threshold at y=14..16
    _fill(im, 1, 14, 31, 15, cr_top)
    _fill(im, 1, 15, 31, 16, st_lo)
    return im


def make_m045_sign_kaffee_2x1() -> Image.Image:
    """32x16 Viennese Kaffeehaus / Oper / Apotheke burgundy & gold-leaf fascia sign with lamps."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("steel", 0)
    st_md = rc("steel", 3)
    st_hi = rc("steel", 5)
    mp_out = rc("maple", 0)
    mp_dk = rc("maple", 1)
    mp_md = rc("maple", 2)
    rd_md = rc("red", 3)
    yl_lo = rc("yellow", 2)
    yl_md = rc("yellow", 4)
    yl_hi = rc("yellow", 5)
    cr_top = rc("cream", 6)

    # Ornamental wrought-iron top crest (y=1..3)
    _fill(im, 11, 1, 21, 3, st_out)
    _fill(im, 13, 1, 19, 2, yl_hi)
    _set(im, 9, 2, st_md)
    _set(im, 22, 2, st_md)

    # Main burgundy & gold-leaf enameled plaque (x=4..28, y=3..14)
    _fill(im, 4, 3, 28, 14, mp_out)
    _fill(im, 5, 3, 27, 13, yl_lo)
    _fill(im, 5, 3, 27, 4, yl_hi)
    _fill(im, 6, 4, 26, 12, mp_dk)
    _fill(im, 6, 5, 26, 11, mp_md)
    _fill(im, 7, 5, 25, 6, rd_md)

    # Crisp gold-leaf Viennese lettering cadence ("KAFFEE" / "SALON" 5-glyph rhythm)
    for gx in (7, 11, 15, 19, 23):
        _fill(im, gx, 6, gx + 3, 10, yl_hi)
        _set(im, gx + 1, 7, mp_dk)
        _set(im, gx + 2, 9, yl_md)
    _fill(im, 7, 11, 25, 12, yl_md)

    # Flanking brass café globe lanterns (left x=1..4, right x=28..31)
    for lx in (1, 28):
        _fill(im, lx, 5, lx + 3, 11, st_out)
        _fill(im, lx + 1, 6, lx + 2, 9, cr_top)
        _set(im, lx + 1, 9, yl_hi)
        _set(im, lx + 1, 4, st_hi)
        _set(im, lx + 1, 11, yl_lo)

    # Lower shadow molding
    _fill(im, 5, 13, 27, 14, st_out)
    return im


def make_m045_awning_vienna_2x1() -> Image.Image:
    """32x16 Scalloped Habsburg crimson-and-cream striped coffeehouse / Konditorei awning."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("steel", 0)
    st_hi = rc("steel", 5)
    mp_out = rc("maple", 0)
    mp_dk = rc("maple", 1)
    mp_md = rc("maple", 2)
    rd_md = rc("red", 3)
    rd_hi = rc("red", 4)
    cr_lo = rc("cream", 3)
    cr_md = rc("cream", 4)
    cr_hi = rc("cream", 5)
    cr_top = rc("cream", 6)
    yl_md = rc("yellow", 3)
    yl_hi = rc("yellow", 5)

    # Wall-mounted wrought-iron awning rail (y=2..4)
    _fill(im, 1, 2, 31, 4, st_out)
    _fill(im, 2, 2, 30, 3, st_hi)
    # Side brass stanchion arms (x=1..2, x=30..31)
    _fill(im, 1, 4, 2, 12, st_out)
    _fill(im, 30, 4, 31, 12, st_out)
    _set(im, 1, 9, yl_hi)
    _set(im, 30, 9, yl_hi)

    # Sloped striped burgundy & cream awning canvas (x=2..30, y=4..11)
    for x in range(2, 30):
        stripe = ((x - 2) // 4) % 2 == 0
        for y in range(4, 11):
            if stripe:
                if y == 4:
                    col = rd_hi
                elif y <= 6:
                    col = rd_md
                elif y <= 9:
                    col = mp_md
                else:
                    col = mp_dk
            else:
                if y == 4:
                    col = cr_top
                elif y <= 6:
                    col = cr_hi
                elif y <= 9:
                    col = cr_md
                else:
                    col = cr_lo
            _set(im, x, y, col)

    # Gold-leaf valance border & scalloped skirt (y=10..14)
    _fill(im, 2, 10, 30, 11, yl_hi)
    for sx in range(2, 30, 4):
        is_red = ((sx - 2) // 4) % 2 == 0
        body = mp_md if is_red else cr_hi
        rim = mp_out if is_red else cr_lo
        _fill(im, sx, 11, sx + 4, 13, body)
        _fill(im, sx + 1, 13, sx + 3, 14, yl_md)
        _set(im, sx, 13, rim)
        _set(im, sx + 3, 13, rim)
    return im


def build_bespoke_parts() -> list[Path]:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    builders = {
        "m045_prop_copper_cupola_2x2": make_m045_prop_copper_cupola_2x2,
        "m045_prop_baroque_gable_2x1": make_m045_prop_baroque_gable_2x1,
        "m045_win_secession_2x1": make_m045_win_secession_2x1,
        "m045_door_imperial_2x1": make_m045_door_imperial_2x1,
        "m045_sign_kaffee_2x1": make_m045_sign_kaffee_2x1,
        "m045_awning_vienna_2x1": make_m045_awning_vienna_2x1,
    }
    saved: list[Path] = []
    for name, fn in builders.items():
        im = fn()
        saved.append(save_modern_part(im, PARTS_DIR / f"{name}.png", check_dark0=True))
    return saved


# ---------------------------------------------------------------------------
# Stamp Helpers (Composable, >=2 Roof Rows, Zero Floating Parts)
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
# 20 Distinct Vienna / Prague / Budapest Central European Buildings
# ---------------------------------------------------------------------------

def build_specs() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Viennese ochre Ringstrasse apartment (12x10)
    buildings.append({
        "id": "m045_ringstrasse_apt",
        "nameKo": "비엔나 링슈트라세 황토 아파트",
        "nameEn": "Viennese Ochre Ringstrasse Apartment",
        "category": "residential",
        "style": "eu-vienna",
        "interior": "apartment",
        "width": 12,
        "height": 10,
        "doorEvents": [{"x": 5, "y": 9, "w": 2, "h": 1}],
        "tags": ["비엔나", "링슈트라세", "황토", "아파트", "맨사드", "오스트리아", "vienna", "ringstrasse", "ochre", "apartment", "habsburg"],
        "stamps": [
            *sloped_roof("eu_roof_mansard", 0, 0, 12, 3),
            *wall_rows("eu_wall_ochre", 0, 3, 8, 12, ground_row=False),
            *wall_rows("eu_wall_haussmann", 0, 8, 10, 12, ground_row=True),
            # Symmetrical mansard dormers + centered Baroque gable
            p("eu_win_dormer", 1, 1),
            p("eu_win_dormer", 3, 1),
            p("m045_prop_baroque_gable_2x1", 5, 1),
            p("eu_win_dormer", 8, 1),
            p("eu_win_dormer", 10, 1),
            # Bel-étage Secession bays + French balconies
            p("eu_win_french_balc", 1, 4),
            p("m045_win_secession_2x1", 3, 4),
            p("m045_win_secession_2x1", 7, 4),
            p("eu_win_french_balc", 10, 4),
            *[p("eu_win_arched", x, 6) for x in (1, 3, 5, 6, 8, 10)],
            p("eu_prop_flowerbox_1x1", 2, 7),
            p("eu_prop_flowerbox_1x1", 9, 7),
            # Rusticated Ringstrasse ground floor
            p("eu_win_shop_2x1", 1, 9),
            p("m045_door_imperial_2x1", 5, 9),
            p("eu_win_shop_2x1", 9, 9),
        ],
    })

    # 2. Classic Viennese Kaffeehaus & pastry shop (10x8)
    buildings.append({
        "id": "m045_viennese_kaffeehaus",
        "nameKo": "비엔나 전통 카페하우스·제과점",
        "nameEn": "Classic Viennese Kaffeehaus & Pastry Shop",
        "category": "cafe",
        "style": "eu-vienna",
        "interior": "cafe",
        "width": 10,
        "height": 8,
        "doorEvents": [{"x": 4, "y": 7, "w": 2, "h": 1}],
        "tags": ["비엔나", "카페하우스", "카페", "제과점", "콘디토라이", "vienna", "kaffeehaus", "pastry", "konditorei", "cafe"],
        "stamps": [
            *sloped_roof("eu_roof_mansard", 0, 0, 10, 3),
            *wall_rows("eu_wall_haussmann", 0, 3, 8, 10, ground_row=True),
            p("eu_prop_chimney_pots", 1, 0),
            p("eu_win_dormer", 3, 1),
            p("eu_win_dormer", 6, 1),
            p("eu_prop_chimney_pots", 8, 0),
            # Upper Kaffeehaus mezzanine & Secession windows
            p("eu_win_french_balc", 1, 4),
            p("m045_win_secession_2x1", 4, 4),
            p("eu_win_french_balc", 8, 4),
            # Centered gilded Kaffeehaus plaque & striped scalloped awnings
            p("m045_sign_kaffee_2x1", 4, 5),
            p("m045_awning_vienna_2x1", 1, 6),
            p("m045_awning_vienna_2x1", 7, 6),
            # Ground-floor pastry showcases & centered arched café entry
            p("eu_win_shop_2x1", 1, 7),
            p("eu_door_haussmann_2x1", 4, 7),
            p("eu_win_shop_2x1", 7, 7),
        ],
    })

    # 3. Prague red-roof Old Town corner house (8x9)
    buildings.append({
        "id": "m045_prague_oldtown_corner",
        "nameKo": "프라하 구시가지 적색지붕 코너주택",
        "nameEn": "Prague Red-Roof Old Town Corner House",
        "category": "residential",
        "style": "eu-prague",
        "interior": "townhouse",
        "width": 8,
        "height": 9,
        "doorEvents": [{"x": 2, "y": 8, "w": 2, "h": 1}],
        "tags": ["프라하", "구시가지", "적색지붕", "코너", "바로크", "체코", "prague", "old-town", "red-roof", "baroque", "corner"],
        "stamps": [
            # Stepped corner composition: taller right corner pavilion (5..8) + main red-roof wing (0..5)
            *sloped_roof("eu_roof_red", 5, 0, 3, 3),
            *wall_rows("eu_wall_ochre", 5, 3, 9, 3, ground_row=True),
            *sloped_roof("eu_roof_red", 0, 1, 5, 3),
            *wall_rows("eu_wall_med", 0, 4, 9, 5, ground_row=True),
            # Grounded Baroque gable & Prague chimney pots
            p("m045_prop_baroque_gable_2x1", 1, 2),
            p("eu_prop_chimney_pots", 6, 0),
            # Arched Old Town casements & shuttered corner bay
            p("eu_win_arched", 6, 4),
            p("eu_win_casement_lit", 1, 5),
            p("eu_win_casement_lit", 3, 5),
            p("eu_win_shutter", 6, 6),
            p("eu_prop_flowerbox_1x1", 1, 6),
            p("eu_win_casement", 3, 6),
            p("m045_awning_vienna_2x1", 5, 7),
            p("eu_win_casement_lit", 1, 8),
            p("eu_door_haussmann_2x1", 2, 8),
            p("eu_win_shop_2x1", 5, 8),
        ],
    })

    # 4. Budapest domed corner palace-flat (12x11)
    buildings.append({
        "id": "m045_budapest_domed_palace",
        "nameKo": "부다페스트 돔 코너 궁전형 아파트",
        "nameEn": "Budapest Domed Corner Palace-Flat",
        "category": "residential",
        "style": "eu-budapest",
        "interior": "palace_flat",
        "width": 12,
        "height": 11,
        "doorEvents": [
            {"x": 2, "y": 10, "w": 2, "h": 1},
            {"x": 8, "y": 10, "w": 2, "h": 1},
        ],
        "tags": ["부다페스트", "돔", "궁전", "아파트", "코너", "헝가리", "budapest", "domed", "palace", "andrassy", "apartment"],
        "stamps": [
            # Left elevated corner rotunda bay (0..4, roof y=0..2) + main Andrassy Ave wing (4..12, roof y=1..3)
            deck("eu_deck_zinc", 0, 0, 4, 3),
            *wall_rows("eu_wall_ochre", 0, 3, 9, 4, ground_row=False),
            *sloped_roof("eu_roof_mansard", 4, 1, 8, 3),
            *wall_rows("eu_wall_ochre", 4, 4, 9, 8, ground_row=False),
            # Unified limestone arcade podium (y=9..10)
            *wall_rows("gl_wall_sandstone", 0, 9, 11, 12, ground_row=True),
            # Monumental verdigris copper corner cupola + mansard dormers
            p("m045_prop_copper_cupola_2x2", 1, 0),
            p("eu_win_dormer", 5, 2),
            p("m045_prop_baroque_gable_2x1", 7, 2),
            p("eu_win_dormer", 10, 2),
            # Rich palace-flat fenestration
            p("m045_win_secession_2x1", 1, 4),
            p("eu_win_french_balc", 5, 5),
            p("m045_win_secession_2x1", 7, 5),
            p("eu_win_french_balc", 10, 5),
            p("eu_win_arched", 1, 7),
            p("eu_win_arched", 3, 7),
            *[p("eu_win_arched", x, 7) for x in (5, 7, 9, 10)],
            # Ground-floor shops & twin imperial palace portals
            p("m045_awning_vienna_2x1", 5, 9),
            p("m045_door_imperial_2x1", 2, 10),
            p("eu_win_shop_2x1", 5, 10),
            p("m045_door_imperial_2x1", 8, 10),
            p("eu_win_arched", 10, 10),
        ],
    })

    # 5. Classical music conservatory (12x9)
    buildings.append({
        "id": "m045_music_conservatory",
        "nameKo": "비엔나 클래식 음악원",
        "nameEn": "Classical Music Conservatory",
        "category": "education",
        "style": "eu-vienna",
        "interior": "conservatory",
        "width": 12,
        "height": 9,
        "doorEvents": [{"x": 5, "y": 8, "w": 2, "h": 1}],
        "tags": ["음악원", "클래식", "콘서트", "비엔나", "악기", "학교", "conservatory", "music", "classical", "vienna", "academy"],
        "stamps": [
            # Central musical hall volume (3..9) + symmetrical practice wings (0..3, 9..12)
            *sloped_roof("gl_roof_teal", 3, 0, 6, 3),
            *wall_rows("gl_wall_civic_white", 3, 3, 7, 6, ground_row=False),
            deck("eu_deck_zinc", 0, 1, 3, 2),
            *wall_rows("eu_wall_haussmann", 0, 3, 7, 3, ground_row=False),
            deck("eu_deck_zinc", 9, 1, 3, 2),
            *wall_rows("eu_wall_haussmann", 9, 3, 7, 3, ground_row=False),
            *wall_rows("gl_wall_sandstone", 0, 7, 9, 12, ground_row=True),
            # Rooftop Baroque laurel crest + centered chimney pots on side decks
            p("m045_prop_baroque_gable_2x1", 5, 1),
            p("eu_prop_chimney_pots", 1, 1),
            p("eu_prop_chimney_pots", 10, 1),
            # Grand music hall arched windows & Secession recital room bays
            p("eu_win_arched", 1, 4),
            p("m045_win_secession_2x1", 4, 4),
            p("m045_win_secession_2x1", 6, 4),
            p("eu_win_arched", 10, 4),
            *[p("eu_win_arched", x, 6) for x in (1, 3, 5, 6, 8, 10)],
            p("gl_sign_civic_2x1", 5, 7),
            # Ground-floor colonnade windows & grand imperial conservatory portal
            p("eu_win_arched", 1, 8),
            p("eu_win_arched", 3, 8),
            p("m045_door_imperial_2x1", 5, 8),
            p("eu_win_arched", 8, 8),
            p("eu_win_arched", 10, 8),
        ],
    })

    # 6. Central European opera & theater hall (14x11)
    buildings.append({
        "id": "m045_opera_theater_hall",
        "nameKo": "중부유럽 오페라·극장 회관",
        "nameEn": "Central European Opera & Theater Hall",
        "category": "cultural",
        "style": "eu-vienna",
        "interior": "opera_house",
        "width": 14,
        "height": 11,
        "doorEvents": [
            {"x": 4, "y": 10, "w": 2, "h": 1},
            {"x": 8, "y": 10, "w": 2, "h": 1},
        ],
        "tags": ["오페라", "극장", "공연장", "비엔나", "프라하", "부다페스트", "opera", "theater", "concert-hall", "neorenaissance"],
        "stamps": [
            # Elevated central flytower/auditorium (3..11, roof y=0..3) + loggia wings (0..3, 11..14, roof y=2..4)
            *sloped_roof("gl_roof_teal", 3, 0, 8, 3),
            *wall_rows("eu_wall_haussmann", 3, 3, 8, 8, ground_row=False),
            deck("eu_deck_zinc", 0, 2, 3, 2),
            *wall_rows("eu_wall_ochre", 0, 4, 8, 3, ground_row=False),
            deck("eu_deck_zinc", 11, 2, 3, 2),
            *wall_rows("eu_wall_ochre", 11, 4, 8, 3, ground_row=False),
            # Monumental rusticated sandstone entrance arcade (y=8..10)
            *wall_rows("gl_wall_sandstone", 0, 8, 11, 14, ground_row=True),
            # Central copper dome flanked by Baroque theater gables on solid roof
            p("m045_prop_baroque_gable_2x1", 3, 1),
            p("m045_prop_copper_cupola_2x2", 6, 0),
            p("m045_prop_baroque_gable_2x1", 9, 1),
            # Grand upper opera loggia & sculpted Secession bays
            p("eu_win_arched", 1, 5),
            p("m045_win_secession_2x1", 4, 4),
            p("eu_win_french_balc", 6, 4),
            p("eu_win_french_balc", 7, 4),
            p("m045_win_secession_2x1", 8, 4),
            p("eu_win_arched", 12, 5),
            *[p("eu_win_arched", x, 6) for x in (4, 6, 7, 9)],
            p("eu_win_french_balc", 1, 7),
            p("eu_win_french_balc", 12, 7),
            # Illuminated opera plaque & crimson entrance canopies
            p("m045_sign_kaffee_2x1", 6, 8),
            p("m045_awning_vienna_2x1", 4, 9),
            p("m045_awning_vienna_2x1", 8, 9),
            # Grand ground-floor opera arcade & twin portals
            p("eu_win_arched", 1, 10),
            p("m045_door_imperial_2x1", 4, 10),
            p("eu_win_arched", 6, 10),
            p("eu_win_arched", 7, 10),
            p("m045_door_imperial_2x1", 8, 10),
            p("eu_win_arched", 12, 10),
        ],
    })

    # 7. Crystal & porcelain boutique (7x7)
    buildings.append({
        "id": "m045_crystal_porcelain_shop",
        "nameKo": "보헤미아 크리스털·도자기 부티크",
        "nameEn": "Crystal & Porcelain Boutique",
        "category": "commercial",
        "style": "eu-vienna",
        "interior": "boutique",
        "width": 7,
        "height": 7,
        "doorEvents": [{"x": 4, "y": 6, "w": 2, "h": 1}],
        "tags": ["크리스털", "도자기", "부티크", "보헤미아", "상점", "crystal", "porcelain", "boutique", "bohemia", "luxury"],
        "stamps": [
            *sloped_roof("eu_roof_slate", 0, 0, 7, 2),
            *wall_rows("eu_wall_haussmann", 0, 2, 7, 7, ground_row=True),
            p("eu_win_dormer", 3, 0),
            p("eu_prop_chimney_pots", 5, 0),
            # Delicate upper Secession showcase window & French balconies
            p("eu_win_french_balc", 1, 3),
            p("m045_win_secession_2x1", 3, 3),
            p("eu_win_french_balc", 5, 3),
            # Boutique awning & gleaming storefront
            p("m045_awning_vienna_2x1", 1, 5),
            p("m045_sign_kaffee_2x1", 4, 5),
            p("eu_win_shop_2x1", 1, 6),
            p("eu_door_glass_2x1", 4, 6),
        ],
    })

    # 8. Historic pharmacy Apotheke (8x8)
    buildings.append({
        "id": "m045_historic_apotheke",
        "nameKo": "역사적 아포테케 고풍 약국",
        "nameEn": "Historic Pharmacy Apotheke",
        "category": "medical",
        "style": "eu-vienna",
        "interior": "pharmacy",
        "width": 8,
        "height": 8,
        "doorEvents": [{"x": 3, "y": 7, "w": 2, "h": 1}],
        "tags": ["아포테케", "약국", "비엔나", "프라하", "역사", "의료", "apotheke", "pharmacy", "historic", "apothecary"],
        "stamps": [
            *sloped_roof("eu_roof_red", 0, 0, 8, 3),
            *wall_rows("eu_wall_ochre", 0, 3, 8, 8, ground_row=True),
            p("eu_prop_chimney_pots", 1, 0),
            p("m045_prop_baroque_gable_2x1", 3, 1),
            p("eu_prop_chimney_pots", 6, 0),
            # Shuttered apothecary living quarters above
            p("eu_win_shutter", 1, 4),
            p("eu_win_arched", 3, 4),
            p("eu_win_arched", 4, 4),
            p("eu_win_shutter", 6, 4),
            # Pharmacy cross sign + antique gold plaque + flowerbox
            p("gl_sign_hospital_1x1", 1, 6),
            p("m045_sign_kaffee_2x1", 3, 6),
            p("eu_prop_flowerbox_1x1", 6, 6),
            p("eu_win_casement_lit", 1, 7),
            p("m045_door_imperial_2x1", 3, 7),
            p("eu_win_shop_2x1", 5, 7),
        ],
    })

    # 9. Bookshop & antique print house (6x8)
    buildings.append({
        "id": "m045_antique_bookshop",
        "nameKo": "고서점·앤티크 판화 공방",
        "nameEn": "Bookshop & Antique Print House",
        "category": "commercial",
        "style": "eu-prague",
        "interior": "bookshop",
        "width": 6,
        "height": 8,
        "doorEvents": [{"x": 1, "y": 7, "w": 1, "h": 1}],
        "tags": ["고서점", "서점", "판화", "앤티크", "프라하", "비엔나", "bookshop", "antique", "print-house", "bookstore"],
        "stamps": [
            *sloped_roof("eu_roof_red", 0, 0, 6, 3),
            *wall_rows("eu_wall_victorian", 0, 3, 6, 6, ground_row=False),
            *wall_rows("eu_wall_ochre", 0, 6, 8, 6, ground_row=True),
            p("eu_win_dormer", 2, 1),
            p("eu_prop_chimney_pots", 4, 0),
            p("eu_win_casement_lit", 1, 4),
            p("eu_win_casement_lit", 4, 4),
            p("eu_win_shutter", 1, 5),
            p("eu_win_shutter", 4, 5),
            p("eu_awning_bistro_2x1", 3, 6),
            p("eu_prop_flowerbox_1x1", 1, 6),
            p("eu_door_med_1x1", 1, 7),
            p("eu_win_shop_2x1", 3, 7),
        ],
    })

    # 10. Budapest thermal-bath pavilion (14x9)
    buildings.append({
        "id": "m045_budapest_thermal_bath",
        "nameKo": "부다페스트 네오바로크 온천 파빌리온",
        "nameEn": "Budapest Thermal-Bath Pavilion",
        "category": "cultural",
        "style": "eu-budapest",
        "interior": "thermal_bath",
        "width": 14,
        "height": 9,
        "doorEvents": [{"x": 6, "y": 8, "w": 2, "h": 1}],
        "tags": ["부다페스트", "온천", "세체니", "파빌리온", "스파", "네오바로크", "budapest", "thermal-bath", "szechenyi", "spa", "pavilion"],
        "stamps": [
            # Symmetrical Neo-Baroque dome rotunda (4..10, deck y=0..3) + bathhouse colonnade wings (0..4, 10..14)
            deck("eu_deck_terra", 4, 0, 6, 3),
            *wall_rows("eu_wall_ochre", 4, 3, 9, 6, ground_row=True),
            *sloped_roof("gl_roof_teal", 0, 1, 4, 2),
            *wall_rows("eu_wall_ochre", 0, 3, 9, 4, ground_row=True),
            *sloped_roof("gl_roof_teal", 10, 1, 4, 2),
            *wall_rows("eu_wall_ochre", 10, 3, 9, 4, ground_row=True),
            # Dead-center verdigris thermal dome + wing Baroque gables
            p("m045_prop_copper_cupola_2x2", 6, 0),
            p("m045_prop_baroque_gable_2x1", 1, 1),
            p("m045_prop_baroque_gable_2x1", 11, 1),
            # Grand arched bathhouse hall windows
            p("eu_win_arched", 1, 4),
            p("eu_win_arched", 2, 4),
            p("m045_win_secession_2x1", 6, 4),
            p("eu_win_arched", 11, 4),
            p("eu_win_arched", 12, 4),
            p("m045_win_secession_2x1", 1, 6),
            p("gl_sign_civic_2x1", 6, 6),
            p("m045_win_secession_2x1", 11, 6),
            # Symmetrical ground-floor thermal colonnade & centered imperial portal
            p("eu_win_arched", 1, 8),
            p("eu_win_arched", 3, 8),
            p("eu_win_arched", 4, 8),
            p("m045_door_imperial_2x1", 6, 8),
            p("eu_win_arched", 9, 8),
            p("eu_win_arched", 10, 8),
            p("eu_win_arched", 12, 8),
        ],
    })

    # 11. Prague beer-cellar tavern (8x7)
    buildings.append({
        "id": "m045_prague_beer_tavern",
        "nameKo": "프라하 맥주 지하 선술집·호스포다",
        "nameEn": "Prague Beer-Cellar Tavern",
        "category": "restaurant",
        "style": "eu-prague",
        "interior": "tavern",
        "width": 8,
        "height": 7,
        "doorEvents": [{"x": 3, "y": 6, "w": 2, "h": 1}],
        "tags": ["프라하", "맥주", "선술집", "호스포다", "펍", "식당", "prague", "beer-cellar", "tavern", "hospoda", "pub"],
        "stamps": [
            *sloped_roof("eu_roof_red", 0, 0, 8, 3),
            *wall_rows("eu_wall_ochre", 0, 3, 5, 8, ground_row=False),
            *wall_rows("eu_wall_victorian", 0, 5, 7, 8, ground_row=True),
            p("eu_prop_chimney_pots", 1, 0),
            p("m045_prop_baroque_gable_2x1", 3, 1),
            p("eu_prop_chimney_pots", 6, 0),
            # Warm candlelit tavern windows & flowerboxes
            p("eu_win_casement_lit", 1, 4),
            p("eu_win_shutter", 3, 4),
            p("eu_win_shutter", 4, 4),
            p("eu_win_casement_lit", 6, 4),
            p("eu_prop_flowerbox_1x1", 1, 5),
            p("eu_sign_bistro_2x1", 3, 5),
            p("eu_prop_flowerbox_1x1", 6, 5),
            # Timber pub double door & cozy tavern windows
            p("eu_win_casement_lit", 1, 6),
            p("eu_door_pub_2x1", 3, 6),
            p("eu_win_casement_lit", 6, 6),
        ],
    })

    # 12. Art Nouveau pastel townhouse (8x9)
    buildings.append({
        "id": "m045_art_nouveau_townhouse",
        "nameKo": "유겐트슈틸 파스텔 아르누보 주택",
        "nameEn": "Art Nouveau Pastel Townhouse",
        "category": "residential",
        "style": "eu-secession",
        "interior": "townhouse",
        "width": 8,
        "height": 9,
        "doorEvents": [{"x": 3, "y": 8, "w": 2, "h": 1}],
        "tags": ["아르누보", "유겐트슈틸", "파스텔", "비엔나", "프라하", "주택", "art-nouveau", "jugendstil", "secession", "pastel"],
        "stamps": [
            *sloped_roof("gl_roof_teal", 0, 0, 8, 3),
            *wall_rows("eu_wall_med", 0, 3, 7, 8, ground_row=False),
            *wall_rows("eu_wall_haussmann", 0, 7, 9, 8, ground_row=True),
            p("eu_win_dormer", 1, 1),
            p("m045_prop_baroque_gable_2x1", 3, 1),
            p("eu_win_dormer", 6, 1),
            # Signature gilded Secession bay windows & wrought-iron balconies
            p("m045_win_secession_2x1", 1, 4),
            p("m045_win_secession_2x1", 5, 4),
            p("eu_win_french_balc", 1, 6),
            p("m045_win_secession_2x1", 3, 6),
            p("eu_win_french_balc", 6, 6),
            p("eu_prop_flowerbox_1x1", 2, 7),
            p("eu_prop_flowerbox_1x1", 5, 7),
            p("eu_win_arched", 1, 8),
            p("m045_door_imperial_2x1", 3, 8),
            p("eu_win_arched", 6, 8),
        ],
    })

    # 13. Corner bank with copper cupola (10x10)
    buildings.append({
        "id": "m045_cupola_corner_bank",
        "nameKo": "동판 돔 코너 중앙유럽 은행",
        "nameEn": "Corner Bank with Copper Cupola",
        "category": "civic",
        "style": "eu-vienna",
        "interior": "bank",
        "width": 10,
        "height": 10,
        "doorEvents": [{"x": 4, "y": 9, "w": 2, "h": 1}],
        "tags": ["은행", "코너", "동판돔", "쿠폴라", "비엔나", "금융", "bank", "corner", "copper-cupola", "neoclassical"],
        "stamps": [
            # Right prominent corner cupola tower (6..10, deck y=0..3) + left limestone banking wing (0..6, mansard y=1..3)
            deck("gl_deck_conc", 6, 0, 4, 3),
            *wall_rows("gl_wall_sandstone", 6, 3, 10, 4, ground_row=True),
            *sloped_roof("eu_roof_mansard", 0, 1, 6, 3),
            *wall_rows("gl_wall_sandstone", 0, 4, 10, 6, ground_row=True),
            # Verdigris copper cupola crowning the corner drum + skylight on wing
            p("m045_prop_copper_cupola_2x2", 7, 0),
            p("eu_prop_skylight_2x1", 2, 2),
            # Monumental arched banking hall fenestration
            p("eu_win_arched", 7, 4),
            p("eu_win_arched", 8, 4),
            *[p("gl_win_arched", x, 5) for x in (1, 3, 5)],
            p("m045_win_secession_2x1", 7, 6),
            *[p("gl_win_arched", x, 7) for x in (1, 3, 5)],
            p("gl_sign_civic_2x1", 4, 8),
            # Ground-floor granite vault windows & grand corner bank portal
            p("eu_win_shop_2x1", 1, 9),
            p("m045_door_imperial_2x1", 4, 9),
            p("eu_win_shop_2x1", 7, 9),
        ],
    })

    # 14. Diplomat embassy townhouse (10x9)
    buildings.append({
        "id": "m045_diplomat_embassy",
        "nameKo": "대사관 외교 공관 저택",
        "nameEn": "Diplomat Embassy Townhouse",
        "category": "civic",
        "style": "eu-vienna",
        "interior": "embassy",
        "width": 10,
        "height": 9,
        "doorEvents": [{"x": 4, "y": 8, "w": 2, "h": 1}],
        "tags": ["대사관", "외교관", "공관", "저택", "비엔나", "embassy", "diplomat", "consulate", "palais", "townhouse"],
        "stamps": [
            *sloped_roof("eu_roof_mansard", 0, 0, 10, 3),
            *wall_rows("gl_wall_civic_white", 0, 3, 7, 10, ground_row=False),
            *wall_rows("gl_wall_sandstone", 0, 7, 9, 10, ground_row=True),
            p("eu_win_dormer", 1, 1),
            p("eu_prop_skylight_2x1", 4, 1),
            p("eu_win_dormer", 8, 1),
            # Diplomatic reception piano nobile with French balconies
            p("eu_win_french_balc", 1, 4),
            p("eu_win_french_balc", 3, 4),
            p("m045_win_secession_2x1", 4, 4),
            p("eu_win_french_balc", 6, 4),
            p("eu_win_french_balc", 8, 4),
            *[p("eu_win_arched", x, 6) for x in (1, 3, 6, 8)],
            p("gl_sign_civic_2x1", 4, 7),
            p("eu_win_arched", 1, 8),
            p("eu_win_arched", 2, 8),
            p("m045_door_imperial_2x1", 4, 8),
            p("eu_win_arched", 7, 8),
            p("eu_win_arched", 8, 8),
        ],
    })

    # 15. Twin-wing courtyard apartment (12x9)
    buildings.append({
        "id": "m045_courtyard_apartment",
        "nameKo": "쌍익 중정형 비엔나 공동주택",
        "nameEn": "Twin-Wing Courtyard Apartment",
        "category": "residential",
        "style": "eu-vienna",
        "interior": "courtyard_apt",
        "width": 12,
        "height": 9,
        "doorEvents": [
            {"x": 1, "y": 8, "w": 2, "h": 1},
            {"x": 9, "y": 8, "w": 2, "h": 1},
        ],
        "tags": ["중정", "쌍익", "공동주택", "아파트", "비엔나", "호프", "courtyard", "twin-wing", "apartment", "gemeindebau"],
        "stamps": [
            # Left & right projecting red-roofed wings (0..4, 8..12) + recessed central courtyard bridge (4..8, deck y=2..4)
            *sloped_roof("eu_roof_red", 0, 0, 4, 3),
            *wall_rows("eu_wall_ochre", 0, 3, 9, 4, ground_row=True),
            *sloped_roof("eu_roof_red", 8, 0, 4, 3),
            *wall_rows("eu_wall_ochre", 8, 3, 9, 4, ground_row=True),
            deck("eu_deck_terra", 4, 2, 4, 2),
            *wall_rows("eu_wall_haussmann", 4, 4, 9, 4, ground_row=True),
            # Grounded roof chimneys & central terrace skylight
            p("eu_prop_chimney_pots", 1, 0),
            p("eu_prop_chimney_pots", 10, 0),
            p("eu_prop_skylight_2x1", 5, 2),
            # Symmetrical apartment windows + central loggia balconies
            p("eu_win_casement_lit", 1, 4),
            p("eu_win_casement", 2, 4),
            p("eu_win_casement", 9, 4),
            p("eu_win_casement_lit", 10, 4),
            p("eu_win_french_balc", 5, 5),
            p("eu_win_french_balc", 6, 5),
            p("eu_win_shutter", 1, 6),
            p("eu_win_shutter", 2, 6),
            p("m045_win_secession_2x1", 5, 7),
            p("eu_win_shutter", 9, 6),
            p("eu_win_shutter", 10, 6),
            # Twin courtyard wing entrances + central garden archway window
            p("eu_door_haussmann_2x1", 1, 8),
            p("eu_win_shop_2x1", 5, 8),
            p("eu_door_haussmann_2x1", 9, 8),
        ],
    })

    # 16. Clock-gable burgher house (8x9)
    buildings.append({
        "id": "m045_clock_gable_burgher",
        "nameKo": "시계 박공 중부유럽 시민 저택",
        "nameEn": "Clock-Gable Burgher House",
        "category": "residential",
        "style": "eu-prague",
        "interior": "burgher_house",
        "width": 8,
        "height": 9,
        "doorEvents": [{"x": 3, "y": 8, "w": 2, "h": 1}],
        "tags": ["시계박공", "시민주택", "프라하", "중부유럽", "바로크", "clock-gable", "burgher", "townhouse", "prague"],
        "stamps": [
            *sloped_roof("eu_roof_red", 0, 0, 8, 3),
            *wall_rows("eu_wall_med", 0, 3, 7, 8, ground_row=False),
            *wall_rows("eu_wall_haussmann", 0, 7, 9, 8, ground_row=True),
            # Centered rooftop burgher clock gable grounded solidly on red roof (y=0..1)
            p("eu_prop_chimney_pots", 1, 0),
            p("eu_prop_clock_2x2", 3, 0),
            p("eu_prop_chimney_pots", 6, 0),
            # Crisp symmetrical burgher casements & arched bel-étage
            p("eu_win_arched", 1, 4),
            p("eu_win_arched", 3, 4),
            p("eu_win_arched", 4, 4),
            p("eu_win_arched", 6, 4),
            p("eu_win_casement_lit", 1, 6),
            p("m045_win_secession_2x1", 3, 6),
            p("eu_win_casement_lit", 6, 6),
            p("eu_win_casement_lit", 1, 8),
            p("eu_door_haussmann_2x1", 3, 8),
            p("eu_win_casement_lit", 6, 8),
        ],
    })

    # 17. Violin & luthier workshop (6x7)
    buildings.append({
        "id": "m045_violin_luthier_shop",
        "nameKo": "바이올린·현악기 장인 공방",
        "nameEn": "Violin & Luthier Workshop",
        "category": "commercial",
        "style": "eu-vienna",
        "interior": "workshop",
        "width": 6,
        "height": 7,
        "doorEvents": [{"x": 4, "y": 6, "w": 1, "h": 1}],
        "tags": ["바이올린", "악기공방", "현악기", "장인", "비엔나", "크레모나", "violin", "luthier", "workshop", "music-shop"],
        "stamps": [
            *sloped_roof("eu_roof_terra", 0, 0, 6, 2),
            *wall_rows("eu_wall_ochre", 0, 2, 7, 6, ground_row=True),
            p("eu_win_dormer", 2, 0),
            p("eu_prop_chimney_pots", 4, 0),
            # Attic & upper master luthier studio windows
            p("eu_win_casement_lit", 1, 3),
            p("eu_win_casement_lit", 4, 3),
            p("eu_prop_flowerbox_1x1", 1, 4),
            p("m045_sign_kaffee_2x1", 2, 4),
            p("m045_awning_vienna_2x1", 1, 5),
            # Violin display window & cozy wooden craftsman door
            p("eu_win_shop_2x1", 1, 6),
            p("eu_door_med_1x1", 4, 6),
        ],
    })

    # 18. Boutique luxury Ring hotel (12x11)
    buildings.append({
        "id": "m045_ring_luxury_hotel",
        "nameKo": "링슈트라세 부티크 럭셔리 호텔",
        "nameEn": "Boutique Luxury Ring Hotel",
        "category": "hotel",
        "style": "eu-vienna",
        "interior": "luxury_hotel",
        "width": 12,
        "height": 11,
        "doorEvents": [{"x": 5, "y": 10, "w": 2, "h": 1}],
        "tags": ["호텔", "부티크호텔", "럭셔리", "링슈트라세", "비엔나", "벨에포크", "hotel", "luxury", "ringstrasse", "belle-epoque"],
        "stamps": [
            *sloped_roof("eu_roof_mansard", 0, 0, 12, 3),
            *wall_rows("eu_wall_haussmann", 0, 3, 9, 12, ground_row=False),
            *wall_rows("gl_wall_sandstone", 0, 9, 11, 12, ground_row=True),
            # Dead-center copper cupola flanked by symmetrical mansard dormers
            p("eu_win_dormer", 1, 1),
            p("eu_win_dormer", 3, 1),
            p("m045_prop_copper_cupola_2x2", 5, 0),
            p("eu_win_dormer", 8, 1),
            p("eu_win_dormer", 10, 1),
            # Three lavish guest suite tiers
            p("eu_win_french_balc", 1, 4),
            p("m045_win_secession_2x1", 3, 4),
            p("m045_win_secession_2x1", 7, 4),
            p("eu_win_french_balc", 10, 4),
            *[p("eu_win_french_balc", x, 6) for x in (1, 3, 5, 6, 8, 10)],
            p("m045_win_secession_2x1", 1, 8),
            p("m045_sign_kaffee_2x1", 5, 8),
            p("m045_win_secession_2x1", 9, 8),
            # Crimson hotel porte-cochere awnings & grand centered entrance
            p("m045_awning_vienna_2x1", 1, 9),
            p("m045_awning_vienna_2x1", 5, 9),
            p("m045_awning_vienna_2x1", 9, 9),
            p("eu_win_shop_2x1", 1, 10),
            p("m045_door_imperial_2x1", 5, 10),
            p("eu_win_shop_2x1", 9, 10),
        ],
    })

    # 19. Cultural society salon (10x8)
    buildings.append({
        "id": "m045_cultural_salon",
        "nameKo": "비엔나 문화협회 예술 살롱",
        "nameEn": "Cultural Society Salon",
        "category": "cultural",
        "style": "eu-secession",
        "interior": "salon",
        "width": 10,
        "height": 8,
        "doorEvents": [{"x": 4, "y": 7, "w": 2, "h": 1}],
        "tags": ["살롱", "문화협회", "예술", "갤러리", "비엔나", "세제션", "salon", "cultural-society", "gallery", "secession"],
        "stamps": [
            *sloped_roof("gl_roof_teal", 0, 0, 10, 3),
            *wall_rows("gl_wall_civic_white", 0, 3, 6, 10, ground_row=False),
            *wall_rows("eu_wall_ochre", 0, 6, 8, 10, ground_row=True),
            p("eu_prop_skylight_2x1", 1, 1),
            p("m045_prop_baroque_gable_2x1", 4, 1),
            p("eu_prop_skylight_2x1", 7, 1),
            # Tall gallery exhibition & literary salon windows
            p("eu_win_arched", 1, 4),
            p("m045_win_secession_2x1", 4, 4),
            p("eu_win_arched", 8, 4),
            p("eu_prop_flowerbox_1x1", 1, 6),
            p("m045_sign_kaffee_2x1", 4, 6),
            p("eu_prop_flowerbox_1x1", 8, 6),
            p("eu_win_shop_2x1", 1, 7),
            p("m045_door_imperial_2x1", 4, 7),
            p("eu_win_shop_2x1", 7, 7),
        ],
    })

    # 20. Grand imperial-style civic hall (14x12)
    buildings.append({
        "id": "m045_imperial_civic_hall",
        "nameKo": "제국풍 중앙유럽 대시민회관",
        "nameEn": "Grand Imperial-Style Civic Hall",
        "category": "civic",
        "style": "eu-vienna",
        "interior": "civic_hall",
        "width": 14,
        "height": 12,
        "doorEvents": [
            {"x": 4, "y": 11, "w": 2, "h": 1},
            {"x": 8, "y": 11, "w": 2, "h": 1},
        ],
        "tags": ["시민회관", "시청", "제국풍", "팔레", "비엔나", "부다페스트", "프라하", "civic-hall", "imperial", "rathaus", "palais"],
        "stamps": [
            # Central clock-risalit (5..9, deck y=0..3) + symmetrical mansard palace wings (0..5, 9..14, roof y=1..4)
            deck("eu_deck_zinc", 5, 0, 4, 3),
            *wall_rows("gl_wall_civic_white", 5, 3, 9, 4, ground_row=False),
            *sloped_roof("eu_roof_mansard", 0, 1, 5, 3),
            *wall_rows("eu_wall_ochre", 0, 4, 9, 5, ground_row=False),
            *sloped_roof("eu_roof_mansard", 9, 1, 5, 3),
            *wall_rows("eu_wall_ochre", 9, 4, 9, 5, ground_row=False),
            # Grand rusticated Habsburg sandstone ground podium (y=9..11)
            *wall_rows("gl_wall_sandstone", 0, 9, 12, 14, ground_row=True),
            # Monumental crown: central Rathaus clock + flanking twin copper cupolas
            p("m045_prop_copper_cupola_2x2", 1, 1),
            p("eu_prop_clock_2x2", 6, 0),
            p("m045_prop_copper_cupola_2x2", 11, 1),
            # Upper imperial council hall fenestration
            p("eu_win_arched", 1, 5),
            p("eu_win_arched", 3, 5),
            p("m045_win_secession_2x1", 6, 4),
            p("eu_win_arched", 10, 5),
            p("eu_win_arched", 12, 5),
            p("m045_win_secession_2x1", 1, 7),
            p("eu_win_french_balc", 6, 6),
            p("eu_win_french_balc", 7, 6),
            p("m045_win_secession_2x1", 11, 7),
            # State crest & ceremonial mezzanine arches
            p("gl_sign_civic_2x1", 6, 8),
            *[p("gl_win_arched", x, 9) for x in (1, 3, 10, 12)],
            p("m045_win_secession_2x1", 6, 9),
            # Twin imperial portals & ceremonial civic colonnade
            p("eu_win_arched", 1, 11),
            p("eu_win_arched", 2, 11),
            p("m045_door_imperial_2x1", 4, 11),
            p("gl_win_arched", 6, 11),
            p("gl_win_arched", 7, 11),
            p("m045_door_imperial_2x1", 8, 11),
            p("eu_win_arched", 11, 11),
            p("eu_win_arched", 12, 11),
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
