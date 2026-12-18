"""Pack `m057_sea_condo_towers` — Southeast Asian Tropical Condos & HDB Garden Towers (`sea`).

Authors 6 bespoke 16px modular parts (`m057_*`) plus 20 distinct Singapore, Bangkok,
Jakarta, and Manila tropical high-rise condos & HDB garden towers:
  1. Singapore pastel HDB slab block (13x10)
  2. Green-facade vertical-garden condo tower (9x13)
  3. Bangkok rooftop-pool luxury condo (11x13)
  4. Breeze-block modernist tropical apartment (10x9)
  5. Twin-wing sky-garden residence (14x12)
  6. 1F-hawker-podium HDB apartment (12x12)
  7. Terraced tropical eco-condo (13x11)
  8. Jakarta mid-rise courtyard apartment (12x9)
  9. Manila Makati balcony residential tower (9x14)
 10. Compact tropical studio tower (6x11)
 11. Riverside concrete-and-teak condo (11x10)
 12. Pastel coral tropical flat block (11x8)
 13. Solar-roof green residential tower (10x12)
 14. Luxury penthouse glass condo (10x14)
 15. Stepped-planter tropical tower (11x13)
 16. Serviced residence hotel-condo (12x12)
 17. Modern canal-side apartment (10x8)
 18. Narrow urban tropical residence (6x13)
 19. Twin-core tropical residential block (14x10)
 20. Flagship sky-forest condo landmark (14x14)

Run:
    PYTHONPATH=harness/building-gen python3 scripts/content/modern-bgen-v2/packs/m057_sea_condo_towers.py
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

PACK_ID = "m057_sea_condo_towers"
PACK_CODE = "m057"
REGION = "sea"
PACK_TITLE = "동남아 열대 콘도·수직정원 아파트 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# 6 Bespoke Southeast Asian Tropical Condo & HDB Parts (`m057_*`)
# ---------------------------------------------------------------------------

def make_m057_prop_infinity_pool_3x2() -> Image.Image:
    """48x32 Rooftop infinity pool deck with teak sundeck & loungers (`옥상 인피니티풀 3x2`)."""
    im = Image.new("RGBA", (48, 32), TRANSPARENT)
    c_out = rc("concrete", 0)
    c_lo = rc("concrete", 2)
    c_mid = rc("concrete", 4)
    c_hi = rc("concrete", 5)
    w_top = rc("white", 6)
    cw_hi = rc("coolwhite", 5)

    gl_dk = rc("glass", 2)
    gl_mid = rc("glass", 4)
    gl_hi = rc("glass", 5)
    gl_top = rc("glass", 6)
    tl_mid = rc("teal", 3)
    tl_hi = rc("teal", 4)
    tl_top = rc("teal", 5)

    cd_dk = rc("cedar", 1)
    cd_mid = rc("cedar", 3)
    cd_hi = rc("cedar", 4)
    cd_top = rc("cedar", 5)
    wd_out = rc("wood", 1)

    fg_dk = rc("foliage", 2)
    fg_mid = rc("foliage", 4)
    fg_hi = rc("foliage", 5)
    fg_top = rc("foliage", 6)
    o_hi = rc("orange", 4)
    o_mid = rc("orange", 3)

    # Raised pool platform & cast ground shadow (x=2..46, y=4..29) — fits cleanly inside 2-row parapet decks
    _fill(im, 2, 4, 46, 29, c_out)
    _fill(im, 3, 29, 46, 30, c_lo)
    _fill(im, 3, 5, 45, 28, c_mid)
    # Sunlit top-left coping bevel
    _fill(im, 3, 5, 45, 6, w_top)
    _fill(im, 3, 5, 4, 28, c_hi)

    # Infinity water basin (x=5..34, y=7..26)
    _fill(im, 5, 7, 35, 26, gl_dk)
    # Recessed north pool wall (3/4 top-down depth)
    _fill(im, 6, 8, 34, 10, gl_mid)
    # Sunlit turquoise water plane
    _fill(im, 6, 10, 34, 25, tl_hi)
    for y in range(10, 25):
        for x in range(6, 34):
            if y >= 22 or x >= 31:
                _set(im, x, y, tl_mid)
            elif (x + y * 2) % 7 == 0:
                _set(im, x, y, tl_top)
            elif (x - y) % 9 == 0 and y < 20:
                _set(im, x, y, gl_hi)
    # Crisp diagonal shimmer glints on water
    for sx, sy in ((9, 12), (10, 12), (16, 14), (17, 14), (23, 12), (24, 12), (13, 19), (14, 19), (25, 18), (26, 18)):
        _set(im, sx, sy, gl_top)
    _set(im, 10, 13, w_top)
    _set(im, 23, 13, w_top)
    # Wet infinity spillover weir along south rim (y=25..26)
    _fill(im, 6, 25, 34, 26, gl_hi)
    _fill(im, 6, 26, 34, 27, cw_hi)

    # Right teak timber sundeck apron (x=35..44, y=6..27)
    _fill(im, 35, 6, 44, 27, cd_mid)
    for py in range(7, 27, 2):
        _fill(im, 35, py, 44, py + 1, cd_hi)
    _fill(im, 35, 6, 36, 27, cd_top)
    _fill(im, 43, 6, 44, 27, cd_dk)

    # Two poolside sun loungers with coral towels (x=37..42, y=12..17 and y=20..25)
    for ly in (12, 20):
        _fill(im, 37, ly, 42, ly + 5, wd_out)
        _fill(im, 38, ly + 1, 41, ly + 4, w_top)
        _fill(im, 39, ly + 1, 41, ly + 3, o_hi)
        _fill(im, 39, ly + 3, 41, ly + 4, o_mid)
        _fill(im, 38, ly + 1, 39, ly + 4, cw_hi)  # headrest pillow

    # Potted rooftop palm accent in upper-right deck corner (x=38..44, y=5..10)
    _fill(im, 39, 8, 43, 10, c_out)
    _fill(im, 40, 9, 42, 10, cd_top)
    _fill(im, 38, 6, 44, 9, fg_mid)
    _fill(im, 39, 5, 43, 8, fg_hi)
    _set(im, 40, 5, fg_top)
    _set(im, 42, 6, fg_top)
    _set(im, 41, 8, fg_dk)
    return im


def make_m057_win_sky_planter_2x1() -> Image.Image:
    """32x16 Green-facade vertical-garden condo balcony window (`수직정원 발코니창 2x1`)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    c_out = rc("concrete", 0)
    c_lo = rc("concrete", 2)
    c_mid = rc("concrete", 4)
    c_hi = rc("concrete", 5)
    w_top = rc("white", 6)

    st_out = rc("steel", 0)
    st_mid = rc("steel", 3)
    st_hi = rc("steel", 5)
    gl_dk = rc("glass", 1)
    gl_mid = rc("glass", 3)
    gl_lt = rc("glass", 4)
    gl_hi = rc("glass", 5)
    cr_hi = rc("cream", 5)

    fg_out = rc("foliage", 1)
    fg_dk = rc("foliage", 2)
    fg_mid = rc("foliage", 4)
    fg_hi = rc("foliage", 5)
    fg_top = rc("foliage", 6)
    pk_hi = rc("pink", 4)
    y_hi = rc("yellow", 4)

    # Upper concrete balcony slab overhang (x=1..31, y=0..2)
    _fill(im, 1, 0, 31, 2, w_top)
    _fill(im, 1, 2, 31, 3, c_mid)
    _set(im, 1, 0, c_hi)
    _set(im, 30, 0, c_lo)

    # Full-width sliding glass condo terrace doors (x=2..30, y=3..10)
    _fill(im, 2, 3, 30, 10, st_out)
    _fill(im, 3, 4, 29, 9, gl_mid)
    _fill(im, 3, 4, 29, 5, gl_dk)  # soffit shade
    # Warm sunlit interior accent in center-left pane
    _fill(im, 10, 5, 14, 9, cr_hi)
    # Sleek aluminum mullions
    for mx in (9, 16, 23):
        _fill(im, mx, 3, mx + 1, 10, st_hi)
        _set(im, mx, 3, st_mid)
    # Glass sky speculars
    _set(im, 4, 6, gl_hi); _set(im, 5, 7, gl_lt)
    _set(im, 18, 6, gl_hi); _set(im, 19, 7, gl_lt)
    _set(im, 25, 6, gl_hi); _set(im, 26, 7, gl_lt)

    # Sculpted concrete planter trough across balcony front (x=1..31, y=10..14)
    _fill(im, 1, 10, 31, 15, c_out)
    _fill(im, 2, 11, 30, 14, c_hi)
    _fill(im, 2, 13, 30, 14, c_mid)
    _fill(im, 2, 14, 30, 15, c_lo)

    # Lush cascading tropical foliage clusters spilling over planter lip (y=8..14)
    clusters = ((2, 9), (7, 8), (13, 9), (19, 8), (25, 9))
    for cx, cy in clusters:
        _fill(im, cx + 1, cy, cx + 4, cy + 3, fg_mid)
        _fill(im, cx, cy + 1, cx + 5, cy + 3, fg_mid)
        _fill(im, cx + 1, cy, cx + 4, cy + 2, fg_hi)
        _set(im, cx + 1, cy, fg_top)
        _set(im, cx + 3, cy + 2, fg_dk)
        # Trailing vine tips draping down onto concrete planter front
        _fill(im, cx + 1, cy + 3, cx + 3, min(14, cy + 5), fg_dk)
        _set(im, cx + 1, min(13, cy + 3), fg_mid)
        _set(im, cx, cy + 2, fg_out)

    # Subtle tropical hibiscus & plumeria flower accents in the greenery
    _set(im, 8, 9, pk_hi)
    _set(im, 20, 9, y_hi)
    _set(im, 27, 10, pk_hi)

    # Grounded bottom drip shadow
    _fill(im, 2, 15, 30, 16, c_lo)
    return im


def make_m057_prop_hdb_block_num_1x1() -> Image.Image:
    """16x16 Singapore HDB bold painted block number mural plaque (`HDB 동번호판 1x1`)."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    tl_out = rc("teal", 0)
    tl_dk = rc("teal", 1)
    tl_mid = rc("teal", 3)
    tl_hi = rc("teal", 4)
    o_mid = rc("orange", 3)
    o_hi = rc("orange", 4)
    w_top = rc("white", 6)
    cw_lo = rc("coolwhite", 2)
    cw_mid = rc("coolwhite", 4)
    nv_dk = rc("navy", 1)

    # Clean architectural mural signboard (x=2..14, y=2..14)
    _fill(im, 2, 2, 14, 14, tl_out)
    _fill(im, 3, 3, 13, 13, w_top)
    # Vibrant Singapore HDB tropical top band (teal + coral stripe)
    _fill(im, 3, 3, 13, 5, tl_mid)
    _fill(im, 3, 3, 13, 4, tl_hi)
    _fill(im, 3, 5, 13, 6, o_hi)
    _set(im, 12, 5, o_mid)

    # Bold numeral "4" (x=4..7, y=7..12)
    _fill(im, 4, 7, 5, 10, nv_dk)
    _fill(im, 4, 9, 8, 10, nv_dk)
    _fill(im, 6, 7, 7, 12, tl_dk)

    # Bold numeral "8" (x=9..12, y=7..12)
    _fill(im, 9, 7, 12, 12, nv_dk)
    _set(im, 10, 8, w_top)
    _set(im, 10, 10, w_top)

    # Lower bevel & drop shadow
    _fill(im, 3, 13, 13, 14, cw_mid)
    _fill(im, 3, 14, 14, 15, cw_lo)
    return im


def make_m057_win_breeze_screen_2x1() -> Image.Image:
    """32x16 Mid-century tropical breeze-block & louvered loggia bay (`브리즈블록 로지아창 2x1`)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    c_out = rc("concrete", 0)
    c_lo = rc("concrete", 2)
    c_mid = rc("concrete", 4)
    c_hi = rc("concrete", 5)
    cr_hi = rc("cream", 5)
    cr_top = rc("cream", 6)
    st_dk = rc("stone", 1)

    cd_dk = rc("cedar", 1)
    cd_mid = rc("cedar", 3)
    cd_hi = rc("cedar", 4)
    cd_top = rc("cedar", 5)
    gl_dk = rc("glass", 1)
    gl_mid = rc("glass", 3)
    gl_hi = rc("glass", 5)

    # Outer concrete loggia frame (x=1..31, y=1..15)
    _fill(im, 1, 1, 31, 15, c_out)
    _fill(im, 2, 1, 30, 2, cr_top)
    _fill(im, 2, 2, 30, 3, c_mid)

    # Left half: tropical geometric cream breeze-block screen (x=2..16, y=3..14)
    _fill(im, 2, 3, 17, 14, cr_hi)
    # 3x2 grid of pierced breeze blocks with shadowed diamond/square vents
    for by in (4, 9):
        for bx in (3, 8, 13):
            _fill(im, bx, by, bx + 3, by + 4, st_dk)
            # Inner geometric breeze cross-bar
            _set(im, bx + 1, by, cr_top)
            _set(im, bx + 1, by + 3, c_mid)
            _set(im, bx, by + 1, cr_top)
            _set(im, bx + 2, by + 2, c_mid)
            _set(im, bx + 1, by + 1, cr_hi)

    # Center structural concrete pier (x=17..18)
    _fill(im, 17, 3, 19, 14, c_hi)
    _fill(im, 18, 3, 19, 14, c_mid)

    # Right half: shaded balcony window + vertical teak sun-louvers (x=19..30, y=3..14)
    _fill(im, 19, 3, 30, 11, gl_dk)
    _fill(im, 20, 4, 29, 10, gl_mid)
    _set(im, 21, 5, gl_hi); _set(im, 22, 6, gl_hi)
    # Vertical teak sun-screen slats on right edge of loggia
    for lx in (25, 27, 29):
        _fill(im, lx, 3, lx + 1, 11, cd_hi)
        _set(im, lx, 3, cd_top)
    for lx in (26, 28):
        _fill(im, lx, 3, lx + 1, 11, cd_dk)
    # Lower teak-trimmed railing balustrade (x=19..30, y=11..14)
    _fill(im, 19, 11, 30, 12, cd_top)
    _fill(im, 19, 12, 30, 14, c_hi)
    for rx in range(20, 30, 2):
        _fill(im, rx, 12, rx + 1, 14, cd_mid)

    # Lower sill & wall shadow (y=14..15)
    _fill(im, 1, 14, 31, 15, c_hi)
    _fill(im, 2, 15, 30, 16, c_lo)
    return im


def make_m057_prop_sky_garden_pergola_3x2() -> Image.Image:
    """48x32 Rooftop tropical sky-forest timber pergola pavilion (`스카이가든 퍼걸러 3x2`)."""
    im = Image.new("RGBA", (48, 32), TRANSPARENT)
    c_out = rc("concrete", 0)
    c_lo = rc("concrete", 2)
    c_mid = rc("concrete", 4)
    c_hi = rc("concrete", 5)
    p_mid = rc("pavement", 4)
    p_hi = rc("pavement", 5)

    wd_out = rc("wood", 1)
    wd_dk = rc("wood", 2)
    wd_mid = rc("wood", 4)
    cd_mid = rc("cedar", 3)
    cd_hi = rc("cedar", 4)
    cd_top = rc("cedar", 5)
    cd_lit = rc("cedar", 6)

    fg_out = rc("foliage", 1)
    fg_dk = rc("foliage", 2)
    fg_mid = rc("foliage", 4)
    fg_hi = rc("foliage", 5)
    fg_top = rc("foliage", 6)
    pk_hi = rc("pink", 4)
    y_hi = rc("yellow", 5)
    o_hi = rc("orange", 4)

    # Grounded rooftop garden terrace plinth (x=2..46, y=20..30)
    _fill(im, 2, 20, 46, 30, c_out)
    _fill(im, 3, 21, 45, 29, p_mid)
    _fill(im, 3, 21, 45, 22, c_hi)
    _fill(im, 3, 28, 45, 29, c_mid)
    _fill(im, 3, 30, 46, 31, c_lo)
    # Central stepping stone lounge path (x=14..34, y=22..28)
    for sx in range(15, 33, 4):
        _fill(im, sx, 23, sx + 3, 27, p_hi)
        _set(im, sx, 23, c_hi)
    # Lush flanking planter garden beds (x=3..13 and x=35..45, y=21..28)
    for bx0 in (3, 35):
        _fill(im, bx0, 21, bx0 + 10, 28, fg_dk)
        _fill(im, bx0 + 1, 21, bx0 + 9, 27, fg_mid)
        for gx in range(bx0 + 1, bx0 + 9, 2):
            _set(im, gx, 22, fg_hi)
            _set(im, gx + 1, 24, fg_top)
            _set(im, gx, 26, fg_dk)
    _set(im, 6, 23, pk_hi); _set(im, 9, 25, y_hi)
    _set(im, 38, 23, o_hi); _set(im, 41, 25, pk_hi)

    # 4 vertical dark-teak pergola support columns (y=14..26)
    for px in (6, 16, 30, 40):
        _fill(im, px, 14, px + 2, 26, wd_out)
        _fill(im, px, 14, px + 1, 25, wd_mid)

    # Back shaded interior bench under pergola (x=18..30, y=19..22)
    _fill(im, 18, 19, 30, 22, wd_dk)
    _fill(im, 19, 20, 29, 21, cd_hi)

    # 3/4 top-down slatted cedar timber pergola roof canopy (x=4..44, y=4..16)
    _fill(im, 4, 4, 44, 16, wd_out)
    _fill(im, 5, 5, 43, 15, wd_dk)
    # Outer sunlit cedar perimeter fascia beams
    _fill(im, 5, 5, 43, 7, cd_lit)
    _fill(im, 5, 13, 43, 15, cd_mid)
    _fill(im, 5, 5, 7, 15, cd_top)
    _fill(im, 41, 5, 43, 15, cd_mid)
    # Sunlit louver cross-rafters across pergola roof
    for rx in range(8, 40, 3):
        _fill(im, rx, 6, rx + 2, 14, cd_top)
        _fill(im, rx, 6, rx + 1, 13, cd_lit)
        _set(im, rx + 1, 13, cd_mid)

    # Climbing emerald vines & bougainvillea draping organically across pergola roof & corners
    vine_blobs = (
        (3, 3, 12, 10),
        (11, 3, 18, 7),
        (30, 3, 39, 8),
        (36, 4, 45, 13),
        (4, 10, 10, 17),
        (38, 11, 44, 18),
    )
    for x0, y0, x1, y1 in vine_blobs:
        for yy in range(y0, y1):
            for xx in range(x0, x1):
                # Round off corners for organic tropical foliage silhouette
                if (xx in (x0, x1 - 1)) and (yy in (y0, y1 - 1)):
                    continue
                if yy == y1 - 1 or xx == x1 - 1:
                    col = fg_dk
                elif yy == y0 or (xx + yy) % 5 == 0:
                    col = fg_hi
                else:
                    col = fg_mid
                _set(im, xx, yy, col)
        _set(im, x0 + 2, y0 + 1, fg_top)
        _set(im, x0 + 1, y1 - 1, fg_out)
    # Vibrant tropical bougainvillea / hibiscus blossoms on canopy
    for fx, fy, col in ((6, 5, pk_hi), (14, 4, y_hi), (34, 4, pk_hi), (40, 7, o_hi), (7, 13, pk_hi), (41, 14, y_hi)):
        _set(im, fx, fy, col)
    return im


def make_m057_prop_void_deck_sign_2x1() -> Image.Image:
    """32x16 Tropical condo / HDB lobby entrance fascia signboard (`열대 콘도 로비 간판 2x1`)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    tl_out = rc("teal", 0)
    tl_dk = rc("teal", 1)
    tl_mid = rc("teal", 2)
    cd_dk = rc("cedar", 1)
    cd_mid = rc("cedar", 3)
    cd_hi = rc("cedar", 5)
    st_hi = rc("steel", 5)
    y_hi = rc("yellow", 4)
    y_top = rc("yellow", 5)
    cr_top = rc("cream", 6)
    fg_mid = rc("foliage", 4)
    fg_hi = rc("foliage", 5)
    fg_dk = rc("foliage", 2)
    c_lo = rc("concrete", 2)

    # Architectural teak & deep-teal signboard housing (x=1..31, y=3..13)
    _fill(im, 1, 3, 31, 13, tl_out)
    _fill(im, 2, 4, 30, 12, cd_mid)
    _fill(im, 2, 4, 30, 5, cd_hi)
    _fill(im, 2, 11, 30, 12, cd_dk)
    # Inner dark-teal recessed illuminated face (x=4..28, y=5..11)
    _fill(im, 4, 5, 28, 11, tl_dk)
    _fill(im, 5, 6, 27, 10, tl_mid)
    # Brushed steel thin pin-line accent
    _fill(im, 4, 5, 28, 6, st_hi)

    # Tropical leaf emblem on left (x=6..9, y=6..10)
    _fill(im, 6, 7, 9, 10, fg_mid)
    _set(im, 7, 6, fg_hi); _set(im, 8, 7, fg_hi); _set(im, 7, 9, fg_dk)

    # Crisp gilded residence lettering bars ("SKY GARDEN") across x=11..26, y=7..9
    _fill(im, 11, 7, 15, 8, y_top)
    _fill(im, 16, 7, 21, 8, cr_top)
    _fill(im, 22, 7, 26, 8, y_top)
    _fill(im, 11, 9, 18, 10, y_hi)
    _fill(im, 20, 9, 25, 10, y_hi)

    # Mini hanging greenery accents at signboard ends + grounded drop shadow
    _fill(im, 1, 11, 4, 14, fg_mid)
    _set(im, 2, 11, fg_hi); _set(im, 3, 13, fg_dk)
    _fill(im, 28, 11, 31, 14, fg_mid)
    _set(im, 29, 11, fg_hi); _set(im, 30, 13, fg_dk)
    _fill(im, 4, 13, 28, 15, c_lo)
    return im


def build_bespoke_parts() -> list[str]:
    parts: list[tuple[str, Image.Image]] = [
        ("m057_prop_infinity_pool_3x2", make_m057_prop_infinity_pool_3x2()),
        ("m057_win_sky_planter_2x1", make_m057_win_sky_planter_2x1()),
        ("m057_prop_hdb_block_num_1x1", make_m057_prop_hdb_block_num_1x1()),
        ("m057_win_breeze_screen_2x1", make_m057_win_breeze_screen_2x1()),
        ("m057_prop_sky_garden_pergola_3x2", make_m057_prop_sky_garden_pergola_3x2()),
        ("m057_prop_void_deck_sign_2x1", make_m057_prop_void_deck_sign_2x1()),
    ]
    ids: list[str] = []
    for pid, im in parts:
        save_modern_part(im, PARTS_DIR / f"{pid}.png", check_dark0=True)
        ids.append(pid)
    return ids


# ---------------------------------------------------------------------------
# Modular Stamp Helpers
# ---------------------------------------------------------------------------

def deck(prefix: str, x: int, y: int, w: int, h: int) -> dict[str, Any]:
    assert w >= 2 and h >= 2, f"deck {prefix} must be >= 2x2 (got {w}x{h})"
    return {
        "macro": "deck_9slice",
        "x": x, "y": y, "w": w, "h": h,
        "nw": f"{prefix}_nw", "n": f"{prefix}_n", "ne": f"{prefix}_ne",
        "w_edge": f"{prefix}_w", "center": [f"{prefix}_cA", f"{prefix}_cB"], "e_edge": f"{prefix}_e",
        "sw": f"{prefix}_sw", "s": f"{prefix}_s", "se": f"{prefix}_se",
    }


def sloped_roof(prefix: str, x: int, y: int, w: int, h: int) -> list[dict[str, Any]]:
    assert h >= 2 and w >= 2, f"sloped_roof {prefix} needs w>=2, h>=2"
    ops: list[dict[str, Any]] = [
        {"macro": "wall_span", "x": x, "y": y, "w": w,
         "left": f"{prefix}_ridge_l", "mids": [f"{prefix}_ridge_m"], "right": f"{prefix}_ridge_r"},
    ]
    for ry in range(y + 1, y + h - 1):
        ops.append({
            "macro": "wall_span", "x": x, "y": ry, "w": w,
            "left": f"{prefix}_slope_l",
            "mids": [f"{prefix}_slope_mA", f"{prefix}_slope_mB"],
            "right": f"{prefix}_slope_r",
        })
    ops.append({
        "macro": "wall_span", "x": x, "y": y + h - 1, "w": w,
        "left": f"{prefix}_eave_l", "mids": [f"{prefix}_eave_m"], "right": f"{prefix}_eave_r",
    })
    return ops


def walls(prefix: str, x: int, y0: int, y1: int, w: int, *, ground_row: bool = True) -> list[dict[str, Any]]:
    """Fill vertical wall rows from y0..y1 inclusive (gf row at y1 if ground_row)."""
    ops: list[dict[str, Any]] = []
    for gy in range(y0, y1 + 1):
        if ground_row and gy == y1:
            ops.append({
                "macro": "wall_span", "x": x, "y": gy, "w": w,
                "left": f"{prefix}_gf_l", "mids": [f"{prefix}_gf_m"], "right": f"{prefix}_gf_r",
            })
        else:
            mids = [f"{prefix}_mA", f"{prefix}_mB"] if gy % 2 == 0 else [f"{prefix}_mB", f"{prefix}_mA"]
            ops.append({
                "macro": "wall_span", "x": x, "y": gy, "w": w,
                "left": f"{prefix}_l", "mids": mids, "right": f"{prefix}_r",
            })
    return ops


def st(part: str, x: int, y: int) -> dict[str, Any]:
    return {"part": part, "x": x, "y": y}


# ---------------------------------------------------------------------------
# 20 Distinct Southeast Asian Tropical Condos & HDB Garden Towers
# ---------------------------------------------------------------------------

def build_20_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Singapore pastel HDB slab block (13x10)
    s1: list[dict[str, Any]] = [
        deck("sea_deck_conc", 0, 0, 13, 2),
        *walls("sea_wall_teal", 0, 2, 8, 13, ground_row=False),
        *walls("sea_wall_conc", 0, 9, 9, 13, ground_row=True),
        # Grounded rooftop water tanks, solar array, AC & dish
        st("sea_prop_water_tank", 1, 0),
        st("sea_prop_solar_2x1", 3, 0),
        st("sea_prop_ac_unit", 6, 0),
        st("sea_prop_solar_2x1", 8, 0),
        st("sea_prop_sat_dish", 11, 0),
        # Iconic Singapore HDB painted block plaques on upper gable ends
        st("m057_prop_hdb_block_num_1x1", 1, 2),
        st("m057_prop_hdb_block_num_1x1", 11, 2),
        st("m057_prop_void_deck_sign_2x1", 5, 8),
        st("sea_prop_palm_planter_1x1", 0, 9),
        st("sea_prop_palm_planter_1x1", 12, 9),
    ]
    for wx in (2, 4, 8, 10):
        s1.append(st("sea_win_louver" if wx in (2, 10) else "sea_win_casement_lit", wx, 2))
    s1.append(st("m057_win_breeze_screen_2x1", 5, 2))
    for wy in range(3, 8):
        s1.append(st("m057_win_breeze_screen_2x1", 1, wy))
        s1.append(st("sea_win_casement_lit" if wy % 2 == 0 else "sea_win_louver", 4, wy))
        s1.append(st("m057_win_sky_planter_2x1" if wy in (4, 6) else "m057_win_breeze_screen_2x1", 5, wy))
        s1.append(st("sea_win_breeze", 8, wy))
        s1.append(st("m057_win_breeze_screen_2x1", 10, wy))
    for wx in (1, 3, 9, 11):
        s1.append(st("sea_win_breeze", wx, 8))
    s1.extend([
        st("sea_door_fivefoot_2x1", 2, 9),
        st("sea_win_shop_2x1", 5, 9),
        st("gl_door_apt_1x1", 8, 9),
        st("sea_door_fivefoot_2x1", 10, 9),
    ])
    buildings.append({
        "id": "m057_sg_pastel_hdb_slab",
        "nameKo": "싱가포르 파스텔 HDB 판상형 아파트",
        "nameEn": "Singapore Pastel HDB Slab Block",
        "category": "residential",
        "interior": "apartment",
        "width": 13, "height": 10,
        "doorEvents": [
            {"x": 2, "y": 9, "w": 2, "h": 1},
            {"x": 8, "y": 9, "w": 1, "h": 1},
            {"x": 10, "y": 9, "w": 2, "h": 1},
        ],
        "tags": ["싱가포르", "HDB", "공공아파트", "판상형", "파스텔", "singapore", "hdb", "slab", "pastel", "apartment"],
        "stamps": s1,
    })

    # 2. Green-facade vertical-garden condo tower (9x13)
    s2: list[dict[str, Any]] = [
        deck("sea_deck_garden", 0, 0, 9, 3),
        *walls("gl_wall_civic_white", 0, 3, 10, 9, ground_row=False),
        *walls("sea_wall_conc", 0, 11, 12, 9, ground_row=True),
        # Grounded rooftop sky-garden pergola + palms on 9x3 garden deck
        st("m057_prop_sky_garden_pergola_3x2", 3, 0),
        st("sea_prop_palm_planter_1x1", 1, 1),
        st("sea_prop_palm_planter_1x1", 7, 1),
        st("m057_prop_void_deck_sign_2x1", 4, 11),
    ]
    for wy in range(3, 11):
        if wy % 2 == 1:
            s2.append(st("m057_win_sky_planter_2x1", 1, wy))
            s2.append(st("gl_win_ribbon", 4, wy))
            s2.append(st("m057_win_sky_planter_2x1", 6, wy))
        else:
            s2.append(st("sea_win_balc", 1, wy))
            s2.append(st("m057_win_sky_planter_2x1", 3, wy))
            s2.append(st("gl_win_ribbon", 6, wy))
            s2.append(st("sea_win_balc", 7, wy))
    for wx in (1, 2, 7):
        s2.append(st("sea_win_louver", wx, 11))
    s2.extend([
        st("sea_win_shop_2x1", 1, 12),
        st("sea_door_glass_2x1", 4, 12),
        st("sea_win_louver", 7, 12),
        st("sea_prop_palm_planter_1x1", 8, 12),
    ])
    buildings.append({
        "id": "m057_vertical_garden_condo",
        "nameKo": "수직정원 그린파사드 콘도 타워",
        "nameEn": "Green-Facade Vertical-Garden Condo Tower",
        "category": "residential",
        "interior": "apartment",
        "width": 9, "height": 13,
        "doorEvents": [{"x": 4, "y": 12, "w": 2, "h": 1}],
        "tags": ["수직정원", "친환경콘도", "싱가포르", "그린파사드", "vertical-garden", "green-facade", "eco-condo", "singapore"],
        "stamps": s2,
    })

    # 3. Bangkok rooftop-pool luxury condo (11x13)
    s3: list[dict[str, Any]] = [
        deck("sea_deck_conc", 0, 0, 11, 3),
        *walls("gl_wall_glass_dubai", 0, 3, 9, 11, ground_row=False),
        *walls("gl_wall_sandstone", 0, 10, 12, 11, ground_row=True),
        # Signature rooftop infinity pool grounded squarely on 11x3 concrete deck
        st("m057_prop_infinity_pool_3x2", 4, 0),
        st("sea_prop_palm_planter_1x1", 2, 1),
        st("sea_prop_palm_planter_1x1", 8, 1),
        st("gl_prop_hvac", 1, 0),
        st("gl_prop_hvac", 9, 0),
        st("m057_prop_void_deck_sign_2x1", 4, 11),
    ]
    for wy in range(3, 10):
        s3.append(st("m057_win_sky_planter_2x1" if wy in (4, 7) else "gl_win_ribbon", 1, wy))
        if wy not in (4, 7):
            s3.append(st("gl_win_ribbon", 2, wy))
        s3.append(st("gl_win_ribbon", 4, wy))
        s3.append(st("sea_win_balc" if wy % 2 == 0 else "gl_win_ribbon", 5, wy))
        s3.append(st("gl_win_ribbon", 6, wy))
        s3.append(st("m057_win_sky_planter_2x1" if wy in (5, 8) else "gl_win_ribbon", 8, wy))
        if wy not in (5, 8):
            s3.append(st("gl_win_ribbon", 9, wy))
    for wx in (1, 3, 5, 7, 9):
        s3.append(st("sea_win_arched", wx, 10))
    for wx in (1, 2, 8, 9):
        s3.append(st("gl_win_casement_lit", wx, 11))
    s3.extend([
        st("sea_win_shop_2x1", 1, 12),
        st("gl_door_terminal_2x1", 4, 12),
        st("sea_door_glass_2x1", 7, 12),
        st("sea_prop_palm_planter_1x1", 9, 12),
    ])
    buildings.append({
        "id": "m057_bkk_rooftop_pool_condo",
        "nameKo": "방콕 옥상수영장 럭셔리 콘도",
        "nameEn": "Bangkok Rooftop-Pool Luxury Condo",
        "category": "residential",
        "interior": "apartment",
        "width": 11, "height": 13,
        "doorEvents": [
            {"x": 4, "y": 12, "w": 2, "h": 1},
            {"x": 7, "y": 12, "w": 2, "h": 1},
        ],
        "tags": ["방콕", "루프탑풀", "인피니티풀", "럭셔리콘도", "고층콘도", "bangkok", "rooftop-pool", "luxury", "condo"],
        "stamps": s3,
    })

    # 4. Breeze-block modernist tropical apartment (10x9)
    s4: list[dict[str, Any]] = [
        deck("gl_deck_sand", 0, 0, 10, 2),
        *walls("sea_wall_yellow", 0, 2, 7, 10, ground_row=False),
        *walls("sea_wall_conc", 0, 8, 8, 10, ground_row=True),
        st("sea_prop_penthouse_2x2", 4, 0),
        st("sea_prop_water_tank", 1, 0),
        st("sea_prop_ac_unit", 8, 0),
        st("m057_prop_hdb_block_num_1x1", 1, 2),
        st("sea_prop_palm_planter_1x1", 0, 8),
        st("sea_prop_palm_planter_1x1", 9, 8),
    ]
    for wx in (2, 4, 6, 8):
        s4.append(st("sea_win_breeze" if wx in (4, 6) else "sea_win_louver", wx, 2))
    for wy in range(3, 8):
        s4.append(st("m057_win_breeze_screen_2x1", 1, wy))
        s4.append(st("sea_win_breeze", 4, wy))
        s4.append(st("sea_win_casement_lit" if wy % 2 == 0 else "sea_win_louver", 5, wy))
        s4.append(st("m057_win_breeze_screen_2x1", 7, wy))
    s4.extend([
        st("sea_door_wood_1x1", 2, 8),
        st("sea_door_teak_2x1", 4, 8),
        st("sea_win_shop_2x1", 7, 8),
    ])
    buildings.append({
        "id": "m057_breeze_block_modernist",
        "nameKo": "브리즈블록 모더니스트 열대 아파트",
        "nameEn": "Breeze-Block Modernist Tropical Apartment",
        "category": "residential",
        "interior": "apartment",
        "width": 10, "height": 9,
        "doorEvents": [
            {"x": 2, "y": 8, "w": 1, "h": 1},
            {"x": 4, "y": 8, "w": 2, "h": 1},
        ],
        "tags": ["브리즈블록", "모더니즘", "티옹바루", "열대아파트", "breeze-block", "modernist", "tropical", "apartment"],
        "stamps": s4,
    })

    # 5. Twin-wing sky-garden residence (14x12)
    s5: list[dict[str, Any]] = [
        # Left & right tall wings (x=0..4 and x=9..13, roof y=0..1)
        deck("sea_deck_garden", 0, 0, 5, 2),
        deck("sea_deck_garden", 9, 0, 5, 2),
        *walls("gl_wall_civic_white", 0, 2, 10, 5, ground_row=False),
        *walls("gl_wall_civic_white", 9, 2, 10, 5, ground_row=False),
        # Recessed central sky-garden bridge (x=5..8, roof y=2..3, teak walls y=4..10)
        deck("sea_deck_garden", 5, 2, 4, 2),
        *walls("sea_wall_teak", 5, 4, 10, 4, ground_row=False),
        # Unified ground-floor lobby podium (x=0..13, y=11)
        *walls("sea_wall_conc", 0, 11, 11, 14, ground_row=True),
        # Rooftop solar & palms grounded strictly on solid decks
        st("sea_prop_solar_2x1", 1, 0),
        st("sea_prop_solar_2x1", 11, 0),
        st("sea_prop_palm_planter_1x1", 6, 2),
        st("sea_prop_palm_planter_1x1", 7, 2),
        st("m057_prop_void_deck_sign_2x1", 6, 10),
    ]
    for wy in range(2, 11):
        s5.append(st("m057_win_sky_planter_2x1" if wy % 2 == 0 else "m057_win_breeze_screen_2x1", 1, wy))
        s5.append(st("sea_win_balc", 3, wy))
        s5.append(st("sea_win_balc", 10, wy))
        s5.append(st("m057_win_sky_planter_2x1" if wy % 2 == 1 else "m057_win_breeze_screen_2x1", 11, wy))
    for wy in range(4, 10):
        s5.append(st("gl_win_ribbon", 6, wy))
        s5.append(st("gl_win_ribbon", 7, wy))
    s5.extend([
        st("sea_door_glass_2x1", 2, 11),
        st("sea_win_shop_2x1", 6, 11),
        st("sea_door_glass_2x1", 10, 11),
    ])
    buildings.append({
        "id": "m057_twin_wing_sky_garden",
        "nameKo": "쌍익 스카이가든 열대 레지던스",
        "nameEn": "Twin-Wing Sky-Garden Residence",
        "category": "residential",
        "interior": "apartment",
        "width": 14, "height": 12,
        "doorEvents": [
            {"x": 2, "y": 11, "w": 2, "h": 1},
            {"x": 10, "y": 11, "w": 2, "h": 1},
        ],
        "tags": ["쌍익타워", "스카이가든", "브릿지", "싱가포르", "twin-wing", "sky-garden", "residence", "condo"],
        "stamps": s5,
    })

    # 6. 1F-hawker-podium HDB apartment (12x12)
    s6: list[dict[str, Any]] = [
        # Upper HDB residential shaft (x=2..9, roof y=0..1, walls y=2..8)
        deck("sea_deck_conc", 2, 0, 8, 2),
        *walls("sea_wall_yellow", 2, 2, 8, 8, ground_row=False),
        # Flanking hawker podium roof shoulders (x=0..1 and x=10..11, y=7..8)
        deck("sea_deck_metal", 0, 7, 2, 2),
        deck("sea_deck_metal", 10, 7, 2, 2),
        # Full-width 3-row hawker & shop podium (x=0..11, y=9..11)
        *walls("sea_wall_conc", 0, 9, 11, 12, ground_row=True),
        # Grounded rooftop mechanicals on upper shaft
        st("sea_prop_water_tank", 3, 0),
        st("sea_prop_solar_2x1", 5, 0),
        st("sea_prop_sat_dish", 8, 0),
        st("m057_prop_hdb_block_num_1x1", 3, 2),
        # Bustling hawker podium signage & awnings
        st("sea_sign_market_2x1", 5, 9),
        st("sea_awning_tarp_orange_2x1", 1, 10),
        st("sea_awning_tarp_blue_2x1", 4, 10),
        st("sea_awning_tarp_orange_2x1", 9, 10),
    ]
    for wx in (4, 6, 7, 8):
        s6.append(st("sea_win_louver" if wx in (4, 8) else "sea_win_casement_lit", wx, 2))
    for wy in range(3, 9):
        s6.append(st("m057_win_breeze_screen_2x1", 3, wy))
        s6.append(st("sea_win_breeze" if wy % 2 == 0 else "sea_win_louver", 6, wy))
        s6.append(st("m057_win_breeze_screen_2x1", 7, wy))
    for wx in (1, 3, 8, 10):
        s6.append(st("sea_win_casement_lit", wx, 9))
    s6.extend([
        st("sea_door_fivefoot_2x1", 1, 11),
        st("sea_win_shop_2x1", 4, 11),
        st("gl_door_apt_1x1", 7, 11),
        st("sea_door_shutter_2x1", 9, 11),
    ])
    buildings.append({
        "id": "m057_hdb_hawker_podium",
        "nameKo": "1층 호커포디움 HDB 아파트",
        "nameEn": "1F-Hawker-Podium HDB Apartment",
        "category": "mixed",
        "interior": "apartment",
        "width": 12, "height": 12,
        "doorEvents": [
            {"x": 1, "y": 11, "w": 2, "h": 1},
            {"x": 7, "y": 11, "w": 1, "h": 1},
            {"x": 9, "y": 11, "w": 2, "h": 1},
        ],
        "tags": ["호커센터", "주상복합", "HDB", "포디움", "싱가포르", "hawker", "podium", "hdb", "mixed-use"],
        "stamps": s6,
    })

    # 7. Terraced tropical eco-condo (13x11)
    s7: list[dict[str, Any]] = [
        # Top left garden tier (x=0..6, roof y=0..1, walls y=2..4)
        deck("sea_deck_garden", 0, 0, 7, 2),
        *walls("gl_wall_civic_white", 0, 2, 4, 7, ground_row=False),
        # Mid-step garden terrace (x=7..9, roof y=3..4)
        deck("sea_deck_garden", 7, 3, 3, 2),
        # Combined mid shaft (x=0..9, walls y=5..7)
        *walls("gl_wall_civic_white", 0, 5, 7, 10, ground_row=False),
        # Lower right garden terrace (x=10..12, roof y=6..7)
        deck("sea_deck_garden", 10, 6, 3, 2),
        # Full-width tropical teak base (x=0..12, walls y=8..10)
        *walls("sea_wall_teak", 0, 8, 10, 13, ground_row=True),
        # Grounded sky-garden pergola on top deck + palms on stepped terraces
        st("m057_prop_sky_garden_pergola_3x2", 2, 0),
        st("sea_prop_palm_planter_1x1", 8, 3),
        st("sea_prop_palm_planter_1x1", 11, 6),
    ]
    for wy in range(2, 5):
        s7.append(st("m057_win_sky_planter_2x1", 1, wy))
        s7.append(st("m057_win_sky_planter_2x1", 4, wy))
    for wy in range(5, 8):
        s7.append(st("m057_win_sky_planter_2x1", 1, wy))
        s7.append(st("gl_win_ribbon", 4, wy))
        s7.append(st("m057_win_sky_planter_2x1", 6, wy))
        s7.append(st("sea_win_balc", 8, wy))
    for wy in (8, 9):
        s7.append(st("sea_win_louver", 1, wy))
        s7.append(st("m057_win_sky_planter_2x1", 3, wy))
        s7.append(st("gl_win_ribbon", 6, wy))
        s7.append(st("m057_win_sky_planter_2x1", 8, wy))
        s7.append(st("sea_win_balc", 11, wy))
    s7.extend([
        st("sea_door_teak_2x1", 2, 10),
        st("sea_win_shop_2x1", 5, 10),
        st("sea_door_glass_2x1", 9, 10),
    ])
    buildings.append({
        "id": "m057_terraced_eco_condo",
        "nameKo": "계단식 테라스 에코 열대 콘도",
        "nameEn": "Terraced Tropical Eco-Condo",
        "category": "residential",
        "interior": "apartment",
        "width": 13, "height": 11,
        "doorEvents": [
            {"x": 2, "y": 10, "w": 2, "h": 1},
            {"x": 9, "y": 10, "w": 2, "h": 1},
        ],
        "tags": ["테라스", "계단식", "에코콘도", "옥상정원", "terraced", "stepped", "eco-condo", "tropical"],
        "stamps": s7,
    })

    # 8. Jakarta mid-rise courtyard apartment (12x9)
    s8: list[dict[str, Any]] = [
        # Left & right terracotta-roofed wings (x=0..3 and x=8..11, roof y=0..1, walls y=2..8)
        *sloped_roof("sea_roof_terra", 0, 0, 4, 2),
        *sloped_roof("sea_roof_terra", 8, 0, 4, 2),
        *walls("gl_wall_sandstone", 0, 2, 8, 4, ground_row=True),
        *walls("gl_wall_sandstone", 8, 2, 8, 4, ground_row=True),
        # Recessed central courtyard garden block (x=4..7, deck y=2..3, walls y=4..8)
        deck("sea_deck_garden", 4, 2, 4, 2),
        *walls("sea_wall_conc", 4, 4, 8, 4, ground_row=True),
        # Palms grounded on central garden deck
        st("sea_prop_palm_planter_1x1", 5, 2),
        st("sea_prop_palm_planter_1x1", 6, 2),
        st("m057_prop_void_deck_sign_2x1", 5, 7),
    ]
    for wy in range(2, 8):
        s8.append(st("sea_win_louver" if wy % 2 == 0 else "sea_win_arched", 1, wy))
        s8.append(st("sea_win_balc", 2, wy))
        s8.append(st("sea_win_balc", 9, wy))
        s8.append(st("sea_win_louver" if wy % 2 == 0 else "sea_win_arched", 10, wy))
    for wy in range(4, 7):
        s8.append(st("m057_win_breeze_screen_2x1", 5, wy))
    s8.extend([
        st("sea_door_wood_1x1", 1, 8),
        st("sea_door_teak_2x1", 5, 8),
        st("sea_door_wood_1x1", 10, 8),
    ])
    buildings.append({
        "id": "m057_jakarta_courtyard_apt",
        "nameKo": "자카르타 중정형 중층 아파트",
        "nameEn": "Jakarta Mid-Rise Courtyard Apartment",
        "category": "residential",
        "interior": "apartment",
        "width": 12, "height": 9,
        "doorEvents": [
            {"x": 1, "y": 8, "w": 1, "h": 1},
            {"x": 5, "y": 8, "w": 2, "h": 1},
            {"x": 10, "y": 8, "w": 1, "h": 1},
        ],
        "tags": ["자카르타", "중정형", "테라코타", "인도네시아", "jakarta", "courtyard", "mid-rise", "apartment"],
        "stamps": s8,
    })

    # 9. Manila Makati balcony residential tower (9x14)
    s9: list[dict[str, Any]] = [
        deck("gl_deck_conc", 0, 0, 9, 3),
        *walls("gl_wall_panelka", 0, 3, 11, 9, ground_row=False),
        *walls("gl_wall_sandstone", 0, 12, 13, 9, ground_row=True),
        # Grounded rooftop helipad + HVAC + antenna on 9x3 concrete roof
        st("gl_prop_helipad_3x3", 3, 0),
        st("gl_prop_hvac", 1, 1),
        st("gl_prop_antenna", 7, 0),
        st("m057_prop_void_deck_sign_2x1", 4, 12),
    ]
    for wy in range(3, 12):
        s9.append(st("sea_win_balc", 1, wy))
        s9.append(st("m057_win_breeze_screen_2x1" if wy % 2 == 1 else "m057_win_sky_planter_2x1", 3, wy))
        s9.append(st("gl_win_casement_lit" if wy % 3 == 0 else "sea_win_balc", 6, wy))
        s9.append(st("sea_win_balc", 7, wy))
    for wx in (1, 2, 7):
        s9.append(st("gl_win_arched", wx, 12))
    s9.extend([
        st("gl_win_shop_2x1", 1, 13),
        st("gl_door_civic_2x1", 4, 13),
        st("gl_win_casement_lit", 7, 13),
        st("sea_prop_palm_planter_1x1", 8, 13),
    ])
    buildings.append({
        "id": "m057_manila_makati_tower",
        "nameKo": "마닐라 마카티 발코니 주거타워",
        "nameEn": "Manila Makati Balcony Residential Tower",
        "category": "residential",
        "interior": "apartment",
        "width": 9, "height": 14,
        "doorEvents": [{"x": 4, "y": 13, "w": 2, "h": 1}],
        "tags": ["마닐라", "마카티", "필리핀", "발코니타워", "헬리패드", "manila", "makati", "balcony", "highrise", "tower"],
        "stamps": s9,
    })

    # 10. Compact tropical studio tower (6x11)
    s10: list[dict[str, Any]] = [
        deck("sea_deck_metal", 0, 0, 6, 2),
        *walls("sea_wall_conc", 0, 2, 10, 6, ground_row=True),
        st("sea_prop_water_tank", 1, 0),
        st("sea_prop_ac_unit", 3, 0),
        st("sea_prop_sat_dish", 4, 0),
        st("sea_sign_vert_1x2", 4, 8),
        st("sea_prop_palm_planter_1x1", 4, 10),
    ]
    for wy in range(2, 8):
        if wy % 2 == 0:
            s10.append(st("m057_win_sky_planter_2x1", 1, wy))
            s10.append(st("sea_win_casement_lit", 4, wy))
        else:
            s10.append(st("sea_win_balc", 1, wy))
            s10.append(st("m057_win_breeze_screen_2x1", 3, wy))
    for wy in (8, 9):
        s10.append(st("sea_win_balc", 1, wy))
        s10.append(st("sea_win_casement_lit", 2, wy))
    s10.extend([
        st("sea_door_glass_2x1", 1, 10),
    ])
    buildings.append({
        "id": "m057_compact_studio_tower",
        "nameKo": "소형 도심 열대 스튜디오 타워",
        "nameEn": "Compact Tropical Studio Tower",
        "category": "residential",
        "interior": "apartment",
        "width": 6, "height": 11,
        "doorEvents": [{"x": 1, "y": 10, "w": 2, "h": 1}],
        "tags": ["소형아파트", "스튜디오", "원룸타워", "도심형", "compact", "studio", "tropical", "tower"],
        "stamps": s10,
    })

    # 11. Riverside concrete-and-teak condo (11x10)
    s11: list[dict[str, Any]] = [
        deck("sea_deck_conc", 0, 0, 11, 2),
        *walls("sea_wall_teak", 0, 2, 6, 11, ground_row=False),
        *walls("sea_wall_conc", 0, 7, 9, 11, ground_row=True),
        # Grounded rooftop infinity pool + flanking palms on 11x2 deck
        st("m057_prop_infinity_pool_3x2", 4, 0),
        st("sea_prop_palm_planter_1x1", 1, 0),
        st("sea_prop_palm_planter_1x1", 9, 0),
        st("m057_prop_void_deck_sign_2x1", 4, 8),
    ]
    for wy in range(2, 7):
        s11.append(st("m057_win_sky_planter_2x1", 1, wy))
        s11.append(st("sea_win_louver" if wy % 2 == 0 else "gl_win_ribbon", 4, wy))
        s11.append(st("gl_win_ribbon", 5, wy))
        s11.append(st("sea_win_louver" if wy % 2 == 0 else "gl_win_ribbon", 6, wy))
        s11.append(st("m057_win_sky_planter_2x1", 8, wy))
    for wx in (1, 2, 4, 6, 8, 9):
        s11.append(st("gl_win_ribbon" if wx in (4, 6) else "sea_win_breeze", wx, 7))
    for wx in (1, 2, 8, 9):
        s11.append(st("sea_win_casement_lit", wx, 8))
    s11.extend([
        st("sea_win_shop_2x1", 1, 9),
        st("sea_door_teak_2x1", 4, 9),
        st("sea_win_shop_2x1", 8, 9),
    ])
    buildings.append({
        "id": "m057_riverside_teak_condo",
        "nameKo": "강변 콘크리트·티크 열대 콘도",
        "nameEn": "Riverside Concrete-and-Teak Condo",
        "category": "residential",
        "interior": "apartment",
        "width": 11, "height": 10,
        "doorEvents": [{"x": 4, "y": 9, "w": 2, "h": 1}],
        "tags": ["강변콘도", "티크목재", "노출콘크리트", "짜오프라야", "riverside", "teak", "concrete", "condo"],
        "stamps": s11,
    })

    # 12. Pastel coral tropical flat block (11x8)
    s12: list[dict[str, Any]] = [
        *sloped_roof("sea_roof_terra", 0, 0, 11, 2),
        *walls("sea_wall_pink", 0, 2, 7, 11, ground_row=True),
        st("m057_prop_hdb_block_num_1x1", 1, 2),
        st("sea_awning_striped_2x1", 4, 6),
        st("sea_prop_palm_planter_1x1", 0, 7),
        st("sea_prop_palm_planter_1x1", 10, 7),
    ]
    for wx in (3, 5, 7, 9):
        s12.append(st("sea_win_arched" if wx in (3, 9) else "sea_win_louver", wx, 2))
    for wy in range(3, 6):
        s12.append(st("sea_win_louver", 1, wy))
        s12.append(st("m057_win_breeze_screen_2x1", 3, wy))
        s12.append(st("sea_win_casement_lit" if wy == 4 else "sea_win_arched", 6, wy))
        s12.append(st("m057_win_breeze_screen_2x1", 8, wy))
    for wx in (1, 2, 7, 9):
        s12.append(st("sea_win_louver", wx, 6))
    s12.extend([
        st("sea_door_wood_1x1", 1, 7),
        st("sea_door_fivefoot_2x1", 4, 7),
        st("sea_win_shop_2x1", 7, 7),
    ])
    buildings.append({
        "id": "m057_pastel_coral_flat",
        "nameKo": "파스텔 코랄 열대 저층 아파트",
        "nameEn": "Pastel Coral Tropical Flat Block",
        "category": "residential",
        "interior": "apartment",
        "width": 11, "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 1, "h": 1},
            {"x": 4, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["파스텔", "코랄", "페라나칸", "저층아파트", "pastel", "coral", "flat", "tropical", "apartment"],
        "stamps": s12,
    })

    # 13. Solar-roof green residential tower (10x12)
    s13: list[dict[str, Any]] = [
        deck("sea_deck_garden", 0, 0, 10, 3),
        *walls("sea_wall_teal", 0, 3, 9, 10, ground_row=False),
        *walls("gl_wall_civic_white", 0, 10, 11, 10, ground_row=True),
        # Grounded solar roof array + skylight + tropical palms on 10x3 garden deck
        st("sea_prop_solar_2x1", 1, 0),
        st("sea_prop_solar_2x1", 4, 0),
        st("sea_prop_solar_2x1", 7, 0),
        st("sea_prop_palm_planter_1x1", 2, 1),
        st("gl_prop_skylight_2x1", 4, 1),
        st("sea_prop_palm_planter_1x1", 7, 1),
        st("m057_prop_hdb_block_num_1x1", 8, 3),
        st("m057_prop_void_deck_sign_2x1", 4, 10),
    ]
    for wx in (1, 3, 4, 6):
        s13.append(st("gl_win_ribbon", wx, 3))
    for wy in range(4, 10):
        s13.append(st("m057_win_sky_planter_2x1", 1, wy))
        s13.append(st("gl_win_ribbon", 4, wy))
        s13.append(st("gl_win_ribbon", 5, wy))
        s13.append(st("m057_win_sky_planter_2x1", 7, wy))
    for wx in (1, 2, 7, 8):
        s13.append(st("sea_win_breeze", wx, 10))
    s13.extend([
        st("sea_win_shop_2x1", 1, 11),
        st("sea_door_glass_2x1", 4, 11),
        st("sea_win_shop_2x1", 7, 11),
    ])
    buildings.append({
        "id": "m057_solar_green_tower",
        "nameKo": "태양광 옥상 친환경 주거타워",
        "nameEn": "Solar-Roof Green Residential Tower",
        "category": "residential",
        "interior": "apartment",
        "width": 10, "height": 12,
        "doorEvents": [{"x": 4, "y": 11, "w": 2, "h": 1}],
        "tags": ["태양광", "제로에너지", "친환경타워", "풍골", "solar-roof", "green", "eco-tower", "singapore"],
        "stamps": s13,
    })

    # 14. Luxury penthouse glass condo (10x14)
    s14: list[dict[str, Any]] = [
        # Recessed luxury penthouse crown (x=2..7, roof y=0..1, walls y=2..3)
        deck("gl_deck_steel", 2, 0, 6, 2),
        *walls("gl_wall_glass_dubai", 2, 2, 3, 6, ground_row=False),
        # Flanking sky-garden shoulder terraces (x=0..1 and x=8..9, deck y=2..3)
        deck("sea_deck_garden", 0, 2, 2, 2),
        deck("sea_deck_garden", 8, 2, 2, 2),
        # Main sleek glass curtain-wall shaft (x=0..9, y=4..11)
        *walls("gl_wall_glass_dubai", 0, 4, 11, 10, ground_row=False),
        # Grand marble/white 2F lobby base (x=0..9, y=12..13)
        *walls("gl_wall_civic_white", 0, 12, 13, 10, ground_row=True),
        # Penthouse mechanical crown + antenna + shoulder palms grounded on solid decks
        st("sea_prop_penthouse_2x2", 4, 0),
        st("gl_prop_antenna", 3, 0),
        st("gl_prop_hvac", 6, 0),
        st("sea_prop_palm_planter_1x1", 1, 2),
        st("sea_prop_palm_planter_1x1", 8, 2),
        st("m057_prop_void_deck_sign_2x1", 4, 12),
    ]
    for wy in (2, 3):
        for wx in (3, 4, 5, 6):
            s14.append(st("gl_win_ribbon", wx, wy))
    for wy in range(4, 12):
        s14.append(st("gl_win_ribbon", 1, wy))
        s14.append(st("m057_win_sky_planter_2x1" if wy in (5, 8, 11) else "gl_win_ribbon", 3, wy))
        if wy not in (5, 8, 11):
            s14.append(st("gl_win_ribbon", 4, wy))
        s14.append(st("gl_win_ribbon", 5, wy))
        s14.append(st("m057_win_sky_planter_2x1" if wy in (6, 9) else "gl_win_ribbon", 6, wy))
        if wy not in (6, 9):
            s14.append(st("gl_win_ribbon", 7, wy))
        s14.append(st("gl_win_ribbon", 8, wy))
    for wx in (1, 2, 7, 8):
        s14.append(st("gl_win_casement_lit", wx, 12))
    s14.extend([
        st("gl_win_shop_2x1", 1, 13),
        st("gl_door_terminal_2x1", 4, 13),
        st("gl_win_shop_2x1", 7, 13),
    ])
    buildings.append({
        "id": "m057_penthouse_glass_condo",
        "nameKo": "펜트하우스 글래스 럭셔리 콘도",
        "nameEn": "Luxury Penthouse Glass Condo",
        "category": "residential",
        "interior": "apartment",
        "width": 10, "height": 14,
        "doorEvents": [{"x": 4, "y": 13, "w": 2, "h": 1}],
        "tags": ["펜트하우스", "글래스콘도", "초고층", "럭셔리", "penthouse", "glass", "luxury", "condo", "highrise"],
        "stamps": s14,
    })

    # 15. Stepped-planter tropical tower (11x13)
    s15: list[dict[str, Any]] = [
        # Right upper tower (x=3..10, roof y=0..1, walls y=2..6)
        deck("sea_deck_garden", 3, 0, 8, 2),
        *walls("gl_wall_sandstone", 3, 2, 6, 8, ground_row=False),
        # Left setback sky-terrace (x=0..2, deck y=5..6)
        deck("sea_deck_garden", 0, 5, 3, 2),
        # Full-width mid shaft (x=0..10, walls y=7..10)
        *walls("gl_wall_sandstone", 0, 7, 10, 11, ground_row=False),
        # Concrete 2F podium (x=0..10, y=11..12)
        *walls("sea_wall_conc", 0, 11, 12, 11, ground_row=True),
        # Rooftop pergola & HVAC on upper deck + palm on left setback deck
        st("m057_prop_sky_garden_pergola_3x2", 4, 0),
        st("gl_prop_hvac", 8, 0),
        st("sea_prop_palm_planter_1x1", 1, 5),
        st("m057_prop_void_deck_sign_2x1", 4, 11),
    ]
    for wy in range(2, 7):
        s15.append(st("m057_win_sky_planter_2x1", 4, wy))
        s15.append(st("sea_win_breeze" if wy % 2 == 0 else "gl_win_ribbon", 7, wy))
        s15.append(st("m057_win_sky_planter_2x1", 8, wy))
    for wy in range(7, 11):
        s15.append(st("m057_win_sky_planter_2x1", 1, wy))
        s15.append(st("sea_win_breeze", 3, wy))
        s15.append(st("m057_win_sky_planter_2x1", 4, wy))
        s15.append(st("gl_win_ribbon", 7, wy))
        s15.append(st("m057_win_sky_planter_2x1", 8, wy))
    for wx in (1, 2, 8, 9):
        s15.append(st("sea_win_louver", wx, 11))
    s15.extend([
        st("sea_door_wood_1x1", 1, 12),
        st("sea_door_glass_2x1", 4, 12),
        st("sea_win_shop_2x1", 8, 12),
    ])
    buildings.append({
        "id": "m057_stepped_planter_tower",
        "nameKo": "단차 플랜터 열대 콘도 타워",
        "nameEn": "Stepped-Planter Tropical Tower",
        "category": "residential",
        "interior": "apartment",
        "width": 11, "height": 13,
        "doorEvents": [
            {"x": 1, "y": 12, "w": 1, "h": 1},
            {"x": 4, "y": 12, "w": 2, "h": 1},
        ],
        "tags": ["플랜터", "단차타워", "바이오필릭", "열대콘도", "stepped-planter", "biophilic", "tropical", "tower"],
        "stamps": s15,
    })

    # 16. Serviced residence hotel-condo (12x12)
    s16: list[dict[str, Any]] = [
        deck("gl_deck_conc", 0, 0, 12, 3),
        *walls("gl_wall_civic_white", 0, 3, 9, 12, ground_row=False),
        *walls("sea_wall_teak", 0, 10, 11, 12, ground_row=True),
        # Resort-style rooftop infinity pool + pergola lounge on 12x3 deck
        st("m057_prop_infinity_pool_3x2", 2, 0),
        st("gl_prop_hvac", 5, 1),
        st("m057_prop_sky_garden_pergola_3x2", 7, 0),
        # Hotel-condo signage & entrance awnings
        st("gl_sign_civic_2x1", 5, 10),
        st("gl_awning_teal_2x1", 1, 10),
        st("gl_awning_teal_2x1", 9, 10),
    ]
    for wy in range(3, 10):
        s16.append(st("gl_win_ribbon", 1, wy))
        s16.append(st("sea_win_balc", 2, wy))
        s16.append(st("gl_win_casement_lit" if wy % 2 == 0 else "gl_win_ribbon", 4, wy))
        s16.append(st("m057_win_sky_planter_2x1", 5, wy))
        s16.append(st("gl_win_casement_lit" if wy % 2 == 1 else "gl_win_ribbon", 7, wy))
        s16.append(st("sea_win_balc", 9, wy))
        s16.append(st("gl_win_ribbon", 10, wy))
    s16.extend([
        st("sea_door_glass_2x1", 1, 11),
        st("gl_door_terminal_2x1", 5, 11),
        st("sea_door_glass_2x1", 9, 11),
    ])
    buildings.append({
        "id": "m057_serviced_residence_condo",
        "nameKo": "서비스드 레지던스 호텔콘도",
        "nameEn": "Serviced Residence Hotel-Condo",
        "category": "hospitality",
        "interior": "hotel",
        "width": 12, "height": 12,
        "doorEvents": [
            {"x": 1, "y": 11, "w": 2, "h": 1},
            {"x": 5, "y": 11, "w": 2, "h": 1},
            {"x": 9, "y": 11, "w": 2, "h": 1},
        ],
        "tags": ["서비스드레지던스", "호텔콘도", "루프탑풀", "방콕", "쿠알라룸푸르", "serviced-residence", "hotel-condo", "rooftop-pool"],
        "stamps": s16,
    })

    # 17. Modern canal-side apartment (10x8)
    s17: list[dict[str, Any]] = [
        *sloped_roof("gl_roof_teal", 0, 0, 10, 2),
        *walls("sea_wall_conc", 0, 2, 4, 10, ground_row=False),
        *walls("sea_wall_yellow", 0, 5, 7, 10, ground_row=True),
        st("sea_awning_tarp_blue_2x1", 6, 6),
        st("sea_prop_palm_planter_1x1", 0, 7),
        st("sea_prop_palm_planter_1x1", 9, 7),
    ]
    for wy in (2, 3, 4):
        s17.append(st("m057_win_breeze_screen_2x1", 1, wy))
        s17.append(st("sea_win_balc", 4, wy))
        s17.append(st("sea_win_louver", 5, wy))
        s17.append(st("m057_win_sky_planter_2x1" if wy == 3 else "m057_win_breeze_screen_2x1", 7, wy))
    for wx in (1, 3, 5, 8):
        s17.append(st("sea_win_louver" if wx in (1, 8) else "sea_win_casement_lit", wx, 5))
    for wx in (1, 3, 4):
        s17.append(st("sea_win_casement_lit" if wx == 3 else "sea_win_louver", wx, 6))
    s17.extend([
        st("sea_door_teak_2x1", 2, 7),
        st("sea_door_fivefoot_2x1", 6, 7),
    ])
    buildings.append({
        "id": "m057_canal_side_apartment",
        "nameKo": "운하변 모던 열대 아파트",
        "nameEn": "Modern Canal-Side Apartment",
        "category": "residential",
        "interior": "apartment",
        "width": 10, "height": 8,
        "doorEvents": [
            {"x": 2, "y": 7, "w": 2, "h": 1},
            {"x": 6, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["운하변", "클롱", "방콕", "저층콘도", "canal-side", "khlong", "modern", "apartment"],
        "stamps": s17,
    })

    # 18. Narrow urban tropical residence (6x13)
    s18: list[dict[str, Any]] = [
        deck("sea_deck_garden", 0, 0, 6, 2),
        *walls("sea_wall_pink", 0, 2, 10, 6, ground_row=False),
        *walls("sea_wall_conc", 0, 11, 12, 6, ground_row=True),
        st("sea_prop_penthouse_2x2", 2, 0),
        st("sea_prop_palm_planter_1x1", 1, 0),
        st("sea_prop_palm_planter_1x1", 4, 0),
        st("sea_awning_tarp_orange_2x1", 2, 11),
    ]
    for wy in range(2, 11):
        if wy % 3 == 0:
            s18.append(st("m057_win_sky_planter_2x1", 2, wy))
        elif wy % 3 == 1:
            s18.append(st("m057_win_breeze_screen_2x1", 2, wy))
        else:
            s18.append(st("sea_win_balc", 1, wy))
            s18.append(st("sea_win_casement_lit", 3, wy))
            s18.append(st("sea_win_balc", 4, wy))
    s18.extend([
        st("sea_door_glass_2x1", 2, 12),
        st("sea_prop_palm_planter_1x1", 1, 12),
        st("sea_prop_palm_planter_1x1", 4, 12),
    ])
    buildings.append({
        "id": "m057_narrow_urban_residence",
        "nameKo": "협소 필지 도심 열대 레지던스",
        "nameEn": "Narrow Urban Tropical Residence",
        "category": "residential",
        "interior": "apartment",
        "width": 6, "height": 13,
        "doorEvents": [{"x": 2, "y": 12, "w": 2, "h": 1}],
        "tags": ["협소주택", "도심형", "슬림타워", "열대레지던스", "narrow", "urban", "infill", "residence"],
        "stamps": s18,
    })

    # 19. Twin-core tropical residential block (14x10)
    s19: list[dict[str, Any]] = [
        deck("sea_deck_conc", 0, 0, 14, 2),
        *walls("gl_wall_panelka", 0, 2, 8, 14, ground_row=False),
        *walls("sea_wall_conc", 0, 9, 9, 14, ground_row=True),
        # Twin elevator penthouse cores + central solar & water tanks on 14x2 deck
        st("gl_prop_penthouse_2x2", 2, 0),
        st("sea_prop_water_tank", 5, 0),
        st("sea_prop_solar_2x1", 6, 0),
        st("sea_prop_ac_unit", 8, 0),
        st("gl_prop_penthouse_2x2", 10, 0),
        # Dual HDB block number plaques & central lobby signboard
        st("m057_prop_hdb_block_num_1x1", 1, 2),
        st("m057_prop_hdb_block_num_1x1", 12, 2),
        st("m057_prop_void_deck_sign_2x1", 6, 8),
    ]
    for wx in (2, 4, 6, 7, 9, 11):
        s19.append(st("sea_win_breeze" if wx in (6, 7) else "sea_win_balc", wx, 2))
    for wy in range(3, 8):
        s19.append(st("m057_win_breeze_screen_2x1", 1, wy))
        s19.append(st("sea_win_casement_lit" if wy % 2 == 0 else "sea_win_louver", 4, wy))
        s19.append(st("m057_win_sky_planter_2x1" if wy in (4, 6) else "m057_win_breeze_screen_2x1", 6, wy))
        s19.append(st("sea_win_louver" if wy % 2 == 0 else "sea_win_casement_lit", 9, wy))
        s19.append(st("m057_win_breeze_screen_2x1", 11, wy))
    for wx in (1, 3, 10, 12):
        s19.append(st("sea_win_breeze", wx, 8))
    s19.extend([
        st("sea_win_shop_2x1", 1, 9),
        st("sea_door_glass_2x1", 4, 9),
        st("sea_win_shop_2x1", 6, 9),
        st("sea_door_glass_2x1", 9, 9),
        st("sea_win_shop_2x1", 11, 9),
    ])
    buildings.append({
        "id": "m057_twin_core_residential",
        "nameKo": "더블코어 열대 대단지 아파트",
        "nameEn": "Twin-Core Tropical Residential Block",
        "category": "residential",
        "interior": "apartment",
        "width": 14, "height": 10,
        "doorEvents": [
            {"x": 4, "y": 9, "w": 2, "h": 1},
            {"x": 9, "y": 9, "w": 2, "h": 1},
        ],
        "tags": ["더블코어", "대단지", "HDB", "판상형", "twin-core", "residential", "block", "hdb"],
        "stamps": s19,
    })

    # 20. Flagship sky-forest condo landmark (14x14)
    s20: list[dict[str, Any]] = [
        # Central flagship sky-forest tower (x=3..10, garden deck y=0..2, glass shaft y=3..10)
        deck("sea_deck_garden", 3, 0, 8, 3),
        *walls("gl_wall_glass_dubai", 3, 3, 10, 8, ground_row=False),
        # Stepped flanking tropical garden wings (x=0..2 and x=11..13, deck y=4..5, walls y=6..10)
        deck("sea_deck_garden", 0, 4, 3, 2),
        deck("sea_deck_garden", 11, 4, 3, 2),
        *walls("gl_wall_civic_white", 0, 6, 10, 3, ground_row=False),
        *walls("gl_wall_civic_white", 11, 6, 10, 3, ground_row=False),
        # Unified grand 3-row tropical teak & stone resort podium (x=0..13, y=11..13)
        *walls("sea_wall_teak", 0, 11, 12, 14, ground_row=False),
        *walls("sea_wall_conc", 0, 13, 13, 14, ground_row=True),
        # Crown sky-park: pergola + infinity pool grounded squarely on 8x3 central garden deck
        st("m057_prop_sky_garden_pergola_3x2", 4, 0),
        st("m057_prop_infinity_pool_3x2", 7, 0),
        # Flanking sky-garden wing palms
        st("sea_prop_palm_planter_1x1", 1, 4),
        st("sea_prop_palm_planter_1x1", 12, 4),
        # Grand lobby entrance signage
        st("m057_prop_void_deck_sign_2x1", 6, 12),
    ]
    for wy in range(3, 11):
        if wy % 2 == 1:
            s20.append(st("m057_win_sky_planter_2x1", 4, wy))
            s20.append(st("gl_win_ribbon", 6, wy))
            s20.append(st("gl_win_ribbon", 7, wy))
            s20.append(st("m057_win_sky_planter_2x1", 8, wy))
        else:
            s20.append(st("gl_win_ribbon", 4, wy))
            s20.append(st("m057_win_sky_planter_2x1", 6, wy))
            s20.append(st("gl_win_ribbon", 9, wy))
            s20.append(st("sea_win_balc", 5, wy))
            s20.append(st("sea_win_balc", 8, wy))
    for wy in range(6, 11):
        s20.append(st("sea_win_balc" if wy % 2 == 0 else "sea_win_louver", 1, wy))
        s20.append(st("sea_win_balc" if wy % 2 == 0 else "sea_win_louver", 12, wy))
    for wx in (1, 2, 4, 5, 8, 9, 11, 12):
        s20.append(st("gl_win_ribbon" if wx in (4, 5, 8, 9) else "sea_win_louver", wx, 11))
    for wx in (1, 3, 4, 9, 10, 12):
        s20.append(st("sea_win_arched" if wx in (1, 12) else "gl_win_casement_lit", wx, 12))
    s20.extend([
        st("sea_door_glass_2x1", 1, 13),
        st("sea_win_shop_2x1", 3, 13),
        st("gl_door_terminal_2x1", 6, 13),
        st("sea_win_shop_2x1", 9, 13),
        st("sea_door_glass_2x1", 11, 13),
    ])
    buildings.append({
        "id": "m057_sky_forest_landmark",
        "nameKo": "스카이포레스트 열대 콘도 랜드마크",
        "nameEn": "Flagship Sky-Forest Condo Landmark",
        "category": "residential",
        "interior": "apartment",
        "width": 14, "height": 14,
        "doorEvents": [
            {"x": 1, "y": 13, "w": 2, "h": 1},
            {"x": 6, "y": 13, "w": 2, "h": 1},
            {"x": 11, "y": 13, "w": 2, "h": 1},
        ],
        "tags": ["랜드마크", "스카이포레스트", "수직숲", "인피니티풀", "싱가포르", "flagship", "sky-forest", "landmark", "condo"],
        "stamps": s20,
    })

    return buildings


def main() -> None:
    bespoke = build_bespoke_parts()
    print(f"[{PACK_ID}] generated {len(bespoke)} bespoke parts: {', '.join(bespoke)}")
    buildings = build_20_buildings()
    build_modern_pack(PACK_ID, PACK_CODE, REGION, PACK_TITLE, buildings)


if __name__ == "__main__":
    main()
