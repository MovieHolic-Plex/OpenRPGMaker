#!/usr/bin/env python3
"""Category 10 (`cat10_rural_ruins`) — 시골·마구간·폐가·유적 10종 (2-Layer Modular Catalog100).

Authors 10 signature rural/barn/ruin/shrine 16px modular parts (`c10_*`, strictly locked to the
91-color `beodeul-city.json` palette: pv=0, av=0, #000000=0px, zero neon cyan) and assembles
10 genuinely distinct rural, barn, well-pavilion, ruin, quarantine, and ancient shrine buildings.
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

from PIL import Image

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / "harness/building-gen"))

from building_gen.catalog100_lib import (  # noqa: E402
    UnifiedPartLibrary,
    compute_kit_tier,
    emit_pack_outputs,
    pal_color,
    save_verified_part,
)

OUT_DIR = REPO / "tiledata/beodeul-city/bgen-v1/catalog100/cat10_rural_ruins"
PARTS_DIR = OUT_DIR / "parts"

TR = (0, 0, 0, 0)

# ---------------------------------------------------------------------------
# Locked 91-Color Beodeul Palette Ramps (ZERO #000000, ZERO #3fa2ae neon cyan)
# ---------------------------------------------------------------------------
# Warm deep cavity & drop-shadow tones
CAV0 = pal_color("#130d06")
CAV1 = pal_color("#1e150a")
CAV2 = pal_color("#23160c")
SHD = pal_color("#22150c")

# Oak / Timber / Straw-Wood ramp
W0 = pal_color("#22150c")
W1 = pal_color("#312210")
W2 = pal_color("#452a17")
W3 = pal_color("#573921")
W4 = pal_color("#6f4725")
W5 = pal_color("#885a26")
W6 = pal_color("#ae6930")
W7 = pal_color("#c69250")

# Golden Straw / Hay ramp
H0 = pal_color("#694b05")
H1 = pal_color("#885a26")
H2 = pal_color("#a26e36")
H3 = pal_color("#ae6930")
H4 = pal_color("#c69250")
H5 = pal_color("#f0df97")
H6 = pal_color("#fbc10d")

# Cool Slate / Stone / Ashlar ramp
S0 = pal_color("#262729")
S1 = pal_color("#37383c")
S2 = pal_color("#4b4b52")
S3 = pal_color("#595b58")
S4 = pal_color("#777579")
S5 = pal_color("#929391")
S6 = pal_color("#a8aaa7")
S7 = pal_color("#c5c7c4")
S8 = pal_color("#d9d2be")

# Warm Plaster / Sandstone / Parchment ramp
P0 = pal_color("#867972")
P1 = pal_color("#9a8c81")
P2 = pal_color("#ad9d94")
P3 = pal_color("#c8b5a8")
P4 = pal_color("#e5d4c3")
P5 = pal_color("#f4ddcc")

# Muted Deep Water / Well / Trough ramp (NO neon cyan #3fa2ae!)
WT0 = pal_color("#071528")
WT1 = pal_color("#201e45")
WT2 = pal_color("#212d42")
WT3 = pal_color("#374243")
WT4 = pal_color("#5b6667")
WT5 = pal_color("#cbc6e5")

# Terracotta / Brick / Seal Red ramp
R0 = pal_color("#502120")
R1 = pal_color("#6b2c2b")
R2 = pal_color("#7f3433")
R3 = pal_color("#923b3a")
R4 = pal_color("#9b5d2b")
R5 = pal_color("#b85530")

# Moss / Foliage / Weeds ramp
M0 = pal_color("#3f723e")
M1 = pal_color("#618c3b")
M2 = pal_color("#6e9943")
M3 = pal_color("#7aa34b")
M4 = pal_color("#8bb14e")


def _new_grid(tw: int, th: int) -> tuple[Image.Image, Any]:
    im = Image.new("RGBA", (tw * 16, th * 16), TR)
    return im, im.load()


def _fill(px: Any, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px[x, y] = col


def _hline(px: Any, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        px[x, y] = col


def _vline(px: Any, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        px[x, y] = col


# ===========================================================================
# PART A: Author 10 Signature Rural, Barn, Well, Ruin & Shrine Parts (`c10_`)
# ===========================================================================


def make_c10_roof_breach_hole_2x2() -> Image.Image:
    """2x2 (32x32) collapsed roof hole revealing dark attic cavity & jagged rafters.

    Stepped rectangular/course-aligned jagged silhouette (`x=2..29, y=3..28`) so it reads
    as collapsed roof courses where whole slates/shingles gave way, never a round crater!
    """
    im, px = _new_grid(2, 2)

    # Asymmetric stepped tile-course breach spans (`y=3..27`) — wider on upper-left, stepped notch on right
    row_spans: dict[int, tuple[int, int]] = {
        3: (6, 17),
        4: (6, 18),
        5: (4, 24),
        6: (4, 24),
        7: (4, 27),
        8: (3, 27),
        9: (3, 28),
        10: (3, 28),
        11: (5, 28),
        12: (5, 26),
        13: (4, 26),
        14: (4, 28),
        15: (3, 28),
        16: (3, 27),
        17: (4, 27),
        18: (4, 25),
        19: (6, 25),
        20: (6, 26),
        21: (5, 26),
        22: (5, 23),
        23: (8, 23),
        24: (8, 21),
        25: (11, 21),
        26: (11, 18),
    }

    # 1) Outer 1px drop shadow under broken roof rim (`y+1`)
    for y, (xa, xb) in row_spans.items():
        for x in range(xa, xb + 1):
            if y + 1 <= 28:
                px[x, y + 1] = SHD

    # 2) Stepped broken roof-tile thickness rim + warm-dark attic interior (`dark0Ratio` controlled!)
    for y, (xa, xb) in row_spans.items():
        prev_span = row_spans.get(y - 1)
        next_span = row_spans.get(y + 1)
        for x in range(xa, xb + 1):
            is_top_lip = prev_span is None or not (prev_span[0] <= x <= prev_span[1])
            is_bot_lip = next_span is None or not (next_span[0] <= x <= next_span[1])
            edge_dist = min(x - xa, xb - x)
            if is_top_lip:
                # Broken upper course tile thickness + wooden lath underside
                px[x, y] = S4 if (x % 3 == 0) else (W5 if (x % 4 == 1) else S2)
            elif is_bot_lip:
                # Sunlit jagged lower slipped tile edge
                px[x, y] = S6 if (x % 3 == 0) else (W5 if (x % 2 == 0) else S4)
            elif edge_dist == 0:
                px[x, y] = S3 if (y % 2 == 0) else W3
            elif edge_dist == 1:
                px[x, y] = S1 if (y % 3 != 0) else W2
            else:
                if (x + y * 2) % 5 == 0:
                    px[x, y] = CAV0
                elif (x + y) % 2 == 0:
                    px[x, y] = W1
                else:
                    px[x, y] = S0 if y < 15 else W2

    # 3) Three exposed 3/4 vertical roof rafters (`x=8..9`, `x=15..16`, `x=22..23`) — snapped mid-span!
    for y in range(5, 16):
        px[8, y] = W5 if y < 12 else W4
        px[9, y] = W3
    px[8, 16] = W7  # pale splintered wood tip
    px[9, 15] = W6

    # Center rafter: snapped gap in the middle (`y=5..11` upper stub + `y=17..24` lower stub)
    for y in range(5, 12):
        px[15, y] = W5
        px[16, y] = W3
    px[15, 12] = W7
    px[16, 11] = W6
    for y in range(17, 25):
        px[15, y] = W4
        px[16, y] = W2
    px[16, 16] = W6

    # Right rafter (`y=7..20`)
    for y in range(7, 21):
        px[22, y] = W5 if y % 4 != 0 else W6
        px[23, y] = W3
    px[22, 21] = W7

    # 4) Horizontal broken wooden roof battens/purlins (`y=9`, `y=14`, `y=20`)
    for x in range(5, 14):
        px[x, 9] = W4
        px[x, 10] = W2
    for x in range(17, 26):
        px[x, 14] = W4
        px[x, 15] = W2
    for x in range(7, 21):
        if x not in (12, 13):
            px[x, 20] = W4

    # 5) Slipped slate/terracotta shards & moss tuft clinging to broken courses
    px[6, 5] = R4
    px[7, 5] = R5
    px[25, 8] = S5
    px[26, 9] = S4
    px[5, 16] = M1
    px[6, 17] = M3
    px[21, 22] = M1
    px[22, 21] = M2
    return im


def make_c10_addon_rubble_pile_2x1() -> Image.Image:
    """2x1 (32x16) fallen masonry blocks, cracked roof slate/tile shards & wild weeds."""
    im, px = _new_grid(2, 1)

    # Crisp dark-earth contact shadow at base (`y=14..15`, leaving `x=0,31` transparent)
    _hline(px, 2, 29, 15, SHD)
    _hline(px, 3, 28, 14, W1)

    # Wild weeds & moss tufts sprouting behind and between stones (`y=5..14`)
    weed_blades = [
        (3, 11, M1), (3, 12, M0), (4, 9, M3), (4, 10, M2), (4, 11, M1),
        (5, 10, M4), (5, 11, M2),
        (13, 6, M3), (13, 7, M2), (14, 5, M4), (14, 6, M2), (14, 7, M1),
        (21, 7, M3), (22, 6, M4), (22, 7, M2), (22, 8, M1),
        (27, 9, M4), (27, 10, M2), (28, 10, M3), (28, 11, M1), (29, 12, M0),
    ]
    for wx, wy, wc in weed_blades:
        px[wx, wy] = wc

    # Block 1: Fallen cut ashlar block on left (`x=4..11, y=9..14`)
    _fill(px, 4, 10, 11, 14, S3)
    _hline(px, 5, 10, 9, S7)   # 3/4 top face highlight
    _hline(px, 4, 11, 10, S6)
    _hline(px, 5, 10, 11, S4)  # front face
    _hline(px, 5, 10, 13, S2)
    px[4, 14] = S1
    px[11, 13] = S1
    px[6, 10] = M2  # moss on stone corner

    # Broken timber rafter splinter sticking diagonally (`x=9..16, y=6..11`)
    for i in range(6):
        px[9 + i, 11 - i // 2] = W6 if i >= 4 else W5
        px[9 + i, 12 - i // 2] = W3
    px[15, 8] = W7

    # Block 2: Larger cracked keystone/masonry slab in center (`x=11..20, y=8..14`)
    _fill(px, 11, 9, 20, 14, S4)
    _hline(px, 12, 19, 8, S8)
    _hline(px, 11, 20, 9, S6)
    _vline(px, 15, 9, 13, S1)  # vertical fracture crack
    px[16, 10] = S2
    _hline(px, 12, 19, 13, S2)
    _hline(px, 12, 19, 14, S1)

    # Cracked terracotta & dark slate roof tile shards (`x=18..25, y=10..14`)
    _fill(px, 19, 10, 24, 13, R4)
    _hline(px, 19, 23, 10, R5)
    _hline(px, 20, 24, 13, R1)
    _fill(px, 23, 11, 27, 14, S2)
    _hline(px, 23, 26, 11, S5)
    px[27, 13] = S1

    # Small cobblestones scattered in foreground (`x=7..9`, `x=16..18`, `x=25..28`)
    _fill(px, 7, 13, 9, 14, P2)
    px[8, 12] = P4
    _fill(px, 16, 13, 18, 14, S5)
    px[17, 12] = S7
    return im


def make_c10_addon_hay_bales_2x1() -> Image.Image:
    """2x1 (32x16) stacked golden straw hay bales & rustic wooden paddock fence rail."""
    im, px = _new_grid(2, 1)

    # Ground shadow (`y=15`)
    _hline(px, 1, 30, 15, SHD)

    # Rear rustic split-rail wooden fence (`x=1..30, y=2..14`)
    for post_x in (2, 15, 28):
        _fill(px, post_x, 2, post_x + 2, 14, W3)
        _vline(px, post_x, 2, 14, W5)
        _hline(px, post_x, post_x + 2, 2, W6)
        _vline(px, post_x + 2, 3, 14, W1)
    # Upper & lower horizontal fence rails (`y=4..5` and `y=9..10`)
    for ry in (4, 9):
        _hline(px, 1, 30, ry, W5)
        _hline(px, 1, 30, ry + 1, W2)

    # Helper to paint a crisp 3/4 rectangular tied golden hay bale
    def paint_bale(x0: int, y0: int, w: int, h: int) -> None:
        x1, y1 = x0 + w - 1, y0 + h - 1
        # Outline
        _fill(px, x0, y0, x1, y1, W2)
        # 3/4 sunlit top face (`2px` tall)
        _hline(px, x0 + 1, x1 - 1, y0 + 1, H5)
        _hline(px, x0 + 1, x1 - 1, y0 + 2, H6)
        for x in range(x0 + 1, x1):
            if x % 3 == 0:
                px[x, y0 + 1] = H4
        # Front straw face (`y0+3 .. y1-1`)
        for y in range(y0 + 3, y1):
            for x in range(x0 + 1, x1):
                col = H4 if (x + y) % 2 == 0 else H3
                if y == y0 + 3 and x % 2 == 1:
                    col = H5
                elif y == y1 - 1:
                    col = H1
                px[x, y] = col
        # Twin dark twine bindings around bale!
        for tx in (x0 + 3, x1 - 3):
            if x0 + 1 < tx < x1 - 1:
                _vline(px, tx, y0 + 1, y1 - 1, W2)
                px[tx, y0 + 1] = W4

    # Bottom-left bale (`x=3..14, y=8..14`), bottom-right bale (`x=15..26, y=8..14`), top stacked bale (`x=8..19, y=3..9`)
    paint_bale(3, 8, 12, 7)
    paint_bale(15, 8, 12, 7)
    paint_bale(8, 3, 12, 7)

    # Loose golden straw wisps spilling at bottom corners (`x=2, 14, 27`)
    px[2, 14] = H5
    px[14, 14] = H6
    px[27, 13] = H4
    px[27, 14] = H5
    return im


def make_c10_addon_water_trough_2x1() -> Image.Image:
    """2x1 (32x16) 3/4 rustic oak horse drinking trough with calm water + iron-hooped wooden bucket."""
    im, px = _new_grid(2, 1)

    # Ground contact shadow
    _hline(px, 1, 22, 15, SHD)
    _hline(px, 24, 30, 15, SHD)

    # --- 1) 3/4 Oak Horse Trough (`x=1..22, y=4..14`) ---
    _fill(px, 1, 4, 22, 14, W1)
    # Top wooden rim (`y=4..9` framing the 3/4 water basin)
    _hline(px, 2, 21, 4, W6)
    _hline(px, 2, 21, 9, W7)
    _vline(px, 1, 5, 9, W5)
    _vline(px, 22, 5, 9, W4)

    # Calm 3/4 water surface inside basin (`x=3..20, y=5..8`) — ZERO #3fa2ae neon cyan!
    for y in range(5, 9):
        for x in range(3, 21):
            if y == 5:
                px[x, y] = WT1  # inner north board shadow on water
            elif y == 6:
                px[x, y] = WT2 if x % 5 != 0 else WT3
            elif y == 7:
                px[x, y] = WT3 if (x + y) % 3 != 0 else WT4
            else:
                px[x, y] = WT4
    # Subtle water ripple highlights (`WT5`)
    _hline(px, 6, 9, 6, WT5)
    _hline(px, 14, 17, 7, WT5)

    # Front planked trough body (`y=10..13`) + iron corner straps (`S1/S3`)
    for y in range(10, 14):
        for x in range(2, 22):
            px[x, y] = W4 if y < 12 else W3
    _hline(px, 2, 21, 11, W2)  # horizontal plank seam
    for ix in (3, 11, 19):
        _vline(px, ix, 9, 13, S1)
        px[ix, 10] = S4  # iron rivet highlight
        px[ix, 12] = S4
    # Trough block feet (`x=3..5` and `x=18..20`, `y=14`)
    _hline(px, 3, 5, 14, W2)
    _hline(px, 18, 20, 14, W2)

    # --- 2) Companion Wooden Water Bucket (`x=24..30, y=7..14`) ---
    _fill(px, 24, 8, 30, 14, W1)
    _hline(px, 25, 29, 7, W6)
    _hline(px, 25, 29, 8, WT3)  # water inside bucket
    px[26, 8] = WT5
    _hline(px, 25, 29, 9, W7)
    for y in range(10, 14):
        for x in range(25, 30):
            px[x, y] = W5 if x in (26, 27) else W3
    # Iron bucket hoop (`y=11`) + bail handle (`y=5..7`)
    _hline(px, 24, 30, 11, S2)
    px[26, 11] = S5
    px[24, 6] = S2
    px[30, 6] = S2
    _hline(px, 25, 29, 5, S4)
    return im


def make_c10_addon_well_basin_2x2() -> Image.Image:
    """2x2 (32x32) circular stone village well basin with timber windlass, crank & hanging bucket."""
    im, px = _new_grid(2, 2)

    # 1) Ground shadow around circular base (`y=29..30`)
    _hline(px, 5, 26, 30, SHD)
    _hline(px, 4, 27, 29, SHD)

    # 2) Circular 3/4 cobblestone well curb (`cx=15.5`, `y=14..29`)
    # Top 3/4 elliptical opening (`y=14..21`) + cylindrical stone wall (`y=20..29`)
    for y in range(14, 30):
        # Compute half-width for nice rounded cylinder
        if y == 14:
            xa, xb = 8, 23
        elif y == 15:
            xa, xb = 6, 25
        elif y in (16, 17):
            xa, xb = 4, 27
        elif y <= 26:
            xa, xb = 4, 27
        elif y == 27:
            xa, xb = 5, 26
        elif y == 28:
            xa, xb = 6, 25
        else:
            xa, xb = 8, 23

        for x in range(xa, xb + 1):
            if x in (xa, xb):
                px[x, y] = S1
            elif y <= 20:
                # Top elliptical stone coping + deep water shaft (`x=8..23, y=16..19`)
                in_hole = (
                    (y == 16 and 9 <= x <= 22)
                    or (y in (17, 18) and 7 <= x <= 24)
                    or (y == 19 and 9 <= x <= 22)
                )
                if in_hole:
                    if y == 16:
                        px[x, y] = S0  # dark inner stone lip
                    elif y == 17:
                        px[x, y] = WT0 if x not in (12, 13) else WT2
                    elif y == 18:
                        px[x, y] = WT1 if (x % 4 != 0) else WT3
                    else:
                        px[x, y] = WT2
                else:
                    # Sunlit stone coping rim
                    px[x, y] = S7 if y <= 16 else (S6 if (x + y) % 3 != 0 else P3)
            else:
                # Cylindrical coursed cobblestone masonry (`y=21..29`)
                mortar_row = y in (23, 26)
                mortar_col = ((x + (3 if y >= 24 else 0)) % 5 == 0)
                if mortar_row or mortar_col:
                    px[x, y] = S2
                elif x < 9 or x > 22:
                    px[x, y] = S3
                elif y >= 27:
                    px[x, y] = M1 if (x % 3 == 0) else S3  # mossy well foot!
                else:
                    px[x, y] = S5 if (x + y) % 2 == 0 else P2

    # Water shimmer inside shaft
    px[11, 18] = WT5
    px[12, 18] = WT4
    px[19, 17] = WT4

    # 3) Twin upright oak windlass posts (`x=5..6` and `x=25..26`, `y=3..19`)
    for px0 in (5, 25):
        _vline(px, px0, 3, 19, W5)
        _vline(px, px0 + 1, 3, 19, W2)
        px[px0, 3] = W7
        px[px0 + 1, 3] = W5

    # Overhead crossbeam (`x=4..27, y=2..3`)
    _hline(px, 4, 27, 2, W6)
    _hline(px, 4, 27, 3, W3)

    # Horizontal windlass roller log (`x=7..24, y=6..7`) + coiled rope (`x=14..17`) + iron crank (`x=27..29`)
    _hline(px, 7, 24, 6, W5)
    _hline(px, 7, 24, 7, W2)
    for rx in range(13, 18):
        px[rx, 6] = H4
        px[rx, 7] = H2
    # Iron S-crank handle on right (`x=27..29, y=6..10`)
    px[27, 6] = S4
    px[28, 6] = S4
    _vline(px, 28, 6, 9, S2)
    px[29, 9] = W6
    px[29, 10] = W4

    # Vertical taut rope (`x=15..16, y=8..11`) + hanging oak bucket (`x=13..18, y=11..16`)
    _vline(px, 15, 8, 11, H4)
    _vline(px, 16, 8, 11, W3)
    _fill(px, 13, 11, 18, 16, W1)
    _hline(px, 14, 17, 11, S4)   # iron bail rim
    _hline(px, 14, 17, 12, WT4)  # water brimming in bucket!
    px[15, 12] = WT5
    for y in range(13, 16):
        px[14, y] = W5
        px[15, y] = W6
        px[16, y] = W4
        px[17, y] = W2
    _hline(px, 13, 18, 14, S2)   # iron hoop
    return im


def make_c10_addon_boarded_x_2x2() -> Image.Image:
    """2x2 (32x32) diagonal nailed wooden quarantine/condemned X-planks with parchment seal.

    Transparent 2-3px edges so underlying brick, timber, or stone wall shows cleanly around the planks!
    """
    im, px = _new_grid(2, 2)

    # Dark recessed boarded aperture backing (`x=5..26, y=4..27`) so it reads as a sealed opening
    _fill(px, 6, 5, 26, 28, SHD)
    _fill(px, 5, 4, 25, 27, S1)
    _fill(px, 6, 5, 24, 26, CAV1)

    # Horizontal backing boards (`y=6..10`, `y=13..17`, `y=20..24`) with woodgrain & gaps
    for by, tone_hi, tone_mid in ((6, W5, W3), (13, W4, W2), (20, W5, W3)):
        _fill(px, 4, by, 27, by + 4, W1)
        _hline(px, 5, 26, by + 1, tone_hi)
        _hline(px, 5, 26, by + 2, tone_mid)
        _hline(px, 5, 26, by + 3, W2)
        px[27, by + 4] = SHD
        # Iron nail heads at ends
        for nx in (6, 25):
            px[nx, by + 2] = S5
            px[nx + 1, by + 2] = S0

    # Diagonal Plank 1 (`top-left -> bottom-right`, `3..4px` wide)
    for t in range(23):
        cx = 4 + t
        cy = 4 + t
        for dx in range(-1, 3):
            x, y = cx + dx, cy
            if 2 <= x <= 29 and 2 <= y <= 29:
                if dx == -1:
                    px[x, y] = W1
                elif dx == 0:
                    px[x, y] = W6
                elif dx == 1:
                    px[x, y] = W5
                else:
                    px[x, y] = W2
        if cy + 1 <= 29 and cx + 2 <= 29:
            px[cx + 2, cy + 1] = SHD

    # Diagonal Plank 2 (`top-right -> bottom-left`, overlapping Plank 1!)
    for t in range(23):
        cx = 26 - t
        cy = 4 + t
        for dx in range(-1, 3):
            x, y = cx + dx, cy
            if 2 <= x <= 29 and 2 <= y <= 29:
                if dx == -1:
                    px[x, y] = W1
                elif dx == 0:
                    px[x, y] = W7 if t % 3 != 0 else W6
                elif dx == 1:
                    px[x, y] = W5
                else:
                    px[x, y] = W2
        if cy + 1 <= 29 and cx + 2 <= 29:
            px[cx + 2, cy + 1] = SHD

    # Iron spike nails at all 4 diagonal ends
    for nx, ny in ((6, 6), (25, 6), (6, 25), (25, 25)):
        px[nx, ny] = S6
        px[nx + 1, ny] = S1

    # Pinned parchment & crimson wax quarantine notice at X-center (`x=13..18, y=12..18`)
    _fill(px, 13, 12, 18, 18, W1)
    _fill(px, 14, 13, 17, 17, P4)
    px[14, 13] = P5
    # Red wax seal & scrawled warning lines
    px[15, 14] = R2
    px[16, 14] = R3
    px[15, 15] = R3
    px[15, 16] = P0
    px[16, 16] = P1
    return im


def make_c10_addon_ancient_altar_2x1() -> Image.Image:
    """2x1 (32x16) moss-draped ancient carved stone shrine pedestal & sacred offering bowl."""
    im, px = _new_grid(2, 1)

    # Ground shadow & stepped plinth (`x=2..29, y=12..15`)
    _hline(px, 2, 29, 15, SHD)
    _fill(px, 3, 12, 28, 14, S2)
    _hline(px, 4, 27, 12, S6)
    _hline(px, 3, 28, 13, S4)
    _hline(px, 3, 28, 14, S1)

    # Pedestal body (`x=6..25, y=5..11`) with overhanging 3/4 carved altar mensa slab (`x=4..27, y=4..6`)
    _fill(px, 4, 4, 27, 6, S1)
    _hline(px, 5, 26, 4, S8)   # sunlit ancient limestone top
    _hline(px, 5, 26, 5, S6)
    _hline(px, 5, 26, 6, S2)   # underside cornice shadow

    # Carved front stone panel (`x=6..25, y=7..11`) with recessed ancient relief arch/runes
    _fill(px, 6, 7, 25, 11, S4)
    _vline(px, 6, 7, 11, S2)
    _vline(px, 25, 7, 11, S1)
    _fill(px, 9, 8, 22, 10, S2)
    # Ancient carved relief motif inside panel
    for rx in (11, 15, 16, 20):
        px[rx, 8] = S6
        px[rx, 9] = P3
    _hline(px, 13, 18, 9, S7)

    # Ancient stone offering chalice / unlit relic bowl on top (`x=13..18, y=1..4`)
    _hline(px, 13, 18, 1, P4)
    _hline(px, 12, 19, 2, S5)
    _hline(px, 14, 17, 3, S3)
    px[15, 1] = H6  # faint sacred golden relic gleam inside bowl
    px[16, 1] = H5

    # Trailing emerald forest moss draping over left & right altar corners (`M0..M4`)
    moss_pts = [
        (5, 5, M3), (6, 5, M4), (6, 6, M2), (7, 6, M3), (7, 7, M1), (7, 8, M2), (8, 7, M0),
        (23, 5, M4), (24, 5, M2), (24, 6, M3), (24, 7, M1), (25, 6, M1), (25, 8, M0),
        (4, 12, M2), (5, 13, M1), (26, 12, M3), (27, 13, M1),
    ]
    for mx, my, mc in moss_pts:
        px[mx, my] = mc
    return im


def make_c10_win_hayloft_door_2w() -> Image.Image:
    """2x2 (32x32) barn upper hayloft wooden double-shutter hatch with hoist pulley beam & golden hay."""
    im, px = _new_grid(2, 2)

    # 1) Projecting overhead wooden hoist beam + iron pulley & rope (`x=13..19, y=1..8`)
    _fill(px, 14, 1, 17, 4, W2)
    _vline(px, 15, 1, 4, W6)
    _vline(px, 16, 1, 4, W5)
    px[18, 3] = SHD
    px[18, 4] = SHD
    # Iron pulley wheel & hook (`y=4..7`)
    px[15, 5] = S5
    px[16, 5] = S2
    px[15, 6] = S4
    # Hanging hoist rope down right side (`x=18, y=4..22`)
    for ry in range(4, 23):
        px[18, ry] = H4 if ry % 2 == 0 else W5

    # 2) Heavy timber hayloft frame + 1px wall drop shadow (`x=4..27, y=6..28`)
    _hline(px, 5, 28, 29, SHD)
    _vline(px, 28, 7, 29, SHD)
    _fill(px, 4, 6, 27, 28, W1)
    # Outer oak lintel & sill (`x=4..27`)
    _hline(px, 4, 27, 6, W6)
    _hline(px, 4, 27, 7, W4)
    _hline(px, 3, 28, 27, W6)
    _hline(px, 3, 28, 28, W3)
    _vline(px, 4, 8, 26, W4)
    _vline(px, 27, 8, 26, W3)

    # 3) Slightly ajar center gap (`x=13..18, y=8..26`) revealing warm-dark hayloft & stacked golden hay!
    _fill(px, 13, 8, 18, 26, CAV1)
    _vline(px, 15, 8, 20, CAV0)
    # Golden straw mound visible on the hayloft floor (`y=20..26`)
    for y in range(20, 27):
        for x in range(13, 19):
            if y == 20 and x in (13, 18):
                continue
            px[x, y] = H5 if (x + y) % 3 == 0 else (H6 if y == 21 else H3)

    # 4) Left & Right Barn Double Shutters (`x=5..12` and `x=19..26`, `y=8..26`) with Z-braces & iron hinges
    for sx0, sx1 in ((5, 12), (19, 26)):
        for y in range(8, 27):
            for x in range(sx0, sx1 + 1):
                seam = (x - sx0) in (2, 5)
                px[x, y] = W2 if seam else (W5 if (x + y) % 5 != 0 else W4)
        # Top/bottom horizontal Z-brace battens
        _hline(px, sx0, sx1, 10, W6)
        _hline(px, sx0, sx1, 11, W3)
        _hline(px, sx0, sx1, 23, W6)
        _hline(px, sx0, sx1, 24, W3)
        # Iron strap hinges on outer edges
        hx0, hx1 = (5, 8) if sx0 == 5 else (23, 26)
        _hline(px, hx0, hx1, 10, S2)
        _hline(px, hx0, hx1, 23, S2)
        px[(hx0 + hx1) // 2, 10] = S6
        px[(hx0 + hx1) // 2, 23] = S6
    # Redigitalize hoist rope in front of right shutter edge (`x=18`)
    for ry in range(8, 23):
        px[18, ry] = H5 if ry % 2 == 0 else H2
    return im


def make_c10_addon_open_stall_bay_3x2() -> Image.Image:
    """3x2 (48x32) open horse-stable stall bay with timber posts, half-gate, hay manger & horseshoe."""
    im, px = _new_grid(3, 2)

    # Outer heavy timber post-and-beam stall frame (`x=1..46, y=1..31`)
    _fill(px, 1, 1, 46, 31, W1)
    # Overhead lintel beam (`y=1..4`) + diagonal knee braces
    _hline(px, 1, 46, 1, W6)
    _hline(px, 1, 46, 2, W5)
    _hline(px, 1, 46, 3, W3)
    _hline(px, 1, 46, 4, W1)

    # Warm shaded interior stall recess (`x=5..42, y=5..18`)
    for y in range(5, 19):
        for x in range(5, 43):
            if x == 23 or x == 24:
                px[x, y] = W3  # center stall divider post
            elif y <= 7:
                px[x, y] = CAV0 if (x + y) % 3 == 0 else CAV1
            else:
                px[x, y] = W1 if (x % 4 == 0) else CAV2

    # Back-wall wooden hay racks overflowing with golden hay in both stalls (`x=8..19` & `x=28..39`, `y=8..14`)
    for rx0 in (8, 28):
        _hline(px, rx0, rx0 + 11, 8, H5)
        _hline(px, rx0 + 1, rx0 + 10, 9, H6)
        for y in range(10, 14):
            for x in range(rx0 + 1, rx0 + 11):
                px[x, y] = W4 if (x - rx0) % 2 == 0 else H4
        _hline(px, rx0, rx0 + 11, 14, W2)

    # Left, Center & Right heavy vertical timber posts (`x=1..4`, `x=22..25`, `x=43..46`)
    for px0 in (1, 22, 43):
        _fill(px, px0, 2, px0 + 3, 30, W3)
        _vline(px, px0 + 1, 2, 29, W5)
        _vline(px, px0, 2, 30, W2)
        _vline(px, px0 + 3, 2, 30, W1)
        # Stone plinth block at bottom (`y=29..31`)
        _fill(px, px0, 29, px0 + 3, 31, S4)
        _hline(px, px0, px0 + 3, 29, S6)

    # Lucky iron horseshoe nailed above center stall post (`x=22..25, y=5..8`)
    px[22, 6] = S6
    px[25, 6] = S6
    px[22, 7] = S5
    px[25, 7] = S5
    px[23, 8] = S6
    px[24, 8] = S6

    # Half-height wooden horse stall gates (`x=5..21` and `x=26..42`, `y=18..30`)
    for gx0, gx1 in ((5, 21), (26, 42)):
        _hline(px, gx0, gx1, 18, W6)  # top rail highlight
        _hline(px, gx0, gx1, 19, W4)
        for y in range(20, 29):
            for x in range(gx0, gx1 + 1):
                px[x, y] = W2 if (x - gx0) % 3 == 0 else W4
        # Diagonal gate cross-brace
        for i in range(9):
            bx = gx0 + 2 + i + (i // 2)
            by = 20 + i
            if bx <= gx1 - 1:
                px[bx, by] = W6
                if bx + 1 <= gx1 - 1:
                    px[bx + 1, by] = W5
        # Iron slide latch
        _hline(px, gx1 - 3, gx1, 21, S5)
        _hline(px, gx0, gx1, 29, W2)
        _hline(px, gx0, gx1, 30, S2)
        _hline(px, gx0, gx1, 31, SHD)
    return im


def make_c10_porch_well_pavilion_4x2() -> Image.Image:
    """4x2 (64x32) open-pillared village well shelter bay with cobblestone floor & oak knee-braces."""
    im, px = _new_grid(4, 2)

    # 1) Walkable 3/4 cobblestone pavilion floor (`x=1..62, y=14..31`) + rear low stone curb (`y=11..13`)
    _hline(px, 2, 61, 11, S6)
    _hline(px, 2, 61, 12, S4)
    _hline(px, 2, 61, 13, S2)
    for y in range(14, 31):
        for x in range(2, 62):
            row_band = (y - 14) // 4
            joint_y = ((y - 14) % 4) == 0
            joint_x = ((x + (row_band * 4)) % 8) == 0
            if joint_y or joint_x:
                px[x, y] = S2
            else:
                px[x, y] = P2 if ((x // 8 + row_band) % 3 == 0) else (S5 if (x + y) % 2 == 0 else S4)
    # Moss flecks between flagstones & front stone step (`y=30..31`)
    for mx, my in ((10, 18), (11, 18), (50, 22), (51, 22), (14, 27), (48, 16)):
        px[mx, my] = M2
    _hline(px, 2, 61, 30, S6)
    _hline(px, 1, 62, 31, S1)

    # 2) Open airy back view (`x=7..56, y=4..10` left transparent so grass/trees show through open shelter!)
    # Overhead carved oak eave beam (`x=0..63, y=0..4`)
    _hline(px, 0, 63, 0, W2)
    _hline(px, 0, 63, 1, W6)
    _hline(px, 0, 63, 2, W5)
    _hline(px, 0, 63, 3, W3)
    _hline(px, 2, 61, 4, W1)

    # 3) Twin sturdy front/corner carved oak pillars (`x=2..6` and `x=57..61`, `y=4..30`) + knee braces
    for px0 in (2, 57):
        _fill(px, px0, 4, px0 + 4, 27, W3)
        _vline(px, px0 + 1, 4, 27, W6)
        _vline(px, px0 + 2, 4, 27, W5)
        _vline(px, px0, 4, 27, W1)
        _vline(px, px0 + 4, 4, 27, W1)
        # Carved stone pillar plinth (`y=27..30`)
        _fill(px, px0 - 1, 27, px0 + 5, 30, S4)
        _hline(px, px0 - 1, px0 + 5, 27, S7)
        _hline(px, px0 - 1, px0 + 5, 30, S1)

    # Diagonal curved wooden knee-braces under beam (`x=7..12` and `x=51..56`, `y=4..9`)
    for i in range(6):
        px[7 + i, 9 - i] = W6
        px[7 + i, 10 - i] = W3
        px[56 - i, 9 - i] = W6
        px[56 - i, 10 - i] = W3

    # Subtle wooden bench / laundry washboard tub on left side (`x=8..14, y=20..26`) leaving center `x=16..47` clear for well!
    _fill(px, 8, 21, 14, 26, W2)
    _hline(px, 9, 13, 20, W6)
    _hline(px, 9, 13, 21, WT4)
    px[10, 21] = WT5
    _hline(px, 8, 14, 24, S3)
    return im


def author_all_c10_parts() -> list[Path]:
    """Generate and strictly verify all 10 `c10_*` modular PNG parts."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    specs: list[tuple[str, Image.Image, bool]] = [
        ("c10_roof_breach_hole_2x2", make_c10_roof_breach_hole_2x2(), True),
        ("c10_addon_rubble_pile_2x1", make_c10_addon_rubble_pile_2x1(), True),
        ("c10_addon_hay_bales_2x1", make_c10_addon_hay_bales_2x1(), True),
        ("c10_addon_water_trough_2x1", make_c10_addon_water_trough_2x1(), True),
        ("c10_addon_well_basin_2x2", make_c10_addon_well_basin_2x2(), True),
        ("c10_addon_boarded_x_2x2", make_c10_addon_boarded_x_2x2(), True),
        ("c10_addon_ancient_altar_2x1", make_c10_addon_ancient_altar_2x1(), True),
        ("c10_win_hayloft_door_2w", make_c10_win_hayloft_door_2w(), True),
        ("c10_addon_open_stall_bay_3x2", make_c10_addon_open_stall_bay_3x2(), True),
        ("c10_porch_well_pavilion_4x2", make_c10_porch_well_pavilion_4x2(), True),
    ]
    saved: list[Path] = []
    for name, im, chk_dark in specs:
        saved.append(save_verified_part(im, PARTS_DIR / f"{name}.png", check_dark0=chk_dark))
    return saved


# ===========================================================================
# PART B: Assemble 10 Distinct Rural, Barn, Ruin & Shrine Building Types
# ===========================================================================


def build_cat10_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # -----------------------------------------------------------------------
    # 1. `c10_horse_stable_barn` — 건초·말 마구간 헛간 (`12x9` = 108 -> `large`)
    # -----------------------------------------------------------------------
    buildings.append({
        "id": "c10_horse_stable_barn",
        "name": "건초·말 마구간 헛간",
        "enName": "Horse Stable & Hayloft Barn",
        "description": "다락 도르래 건초문과 개방형 마방 칸막이, 말 여물통·물통·건초 더미가 갖춰진 대형 시골 초가 마구간 헛간 (Broad timber & golden-thatch stable barn with hayloft pulley hatch, open horse stalls, hay bales & drinking trough).",
        "cat": "town",
        "interior": ["warehouse", "house"],
        "tags": [
            "마구간", "헛간", "외양간", "농장", "목장", "건초", "말", "시골",
            "stable", "barn", "horse", "hayloft", "farm", "ranch", "rural", "thatch",
        ],
        "width": 12,
        "height": 9,
        "stamps": [
            # Left 2w paddock lean-to shed (`x=0..1, y=4..8`) + stacked hay bales
            {"part": "lf_leanto_roof_l_2w", "x": 0, "y": 4},
            {"part": "lf_leanto_barrels_l_2w", "x": 0, "y": 7},
            {"part": "c10_addon_hay_bales_2x1", "x": 0, "y": 8},
            # Broad 10w golden straw thatch roof (`x=2..11, y=1..3`) + ridge weathervane (`y=0`) + dormer (`y=2`)
            {
                "macro": "ridge_span",
                "x": 2, "y": 1, "w": 10,
                "left": "tg_roof_l",
                "mids": ["tg_roof_mA", "tg_roof_mB", "tg_roof_mA", "tg_roof_mB", "tg_roof_mA", "tg_roof_mB"],
                "right": "tg_roof_r",
            },
            {"part": "ci_crown_weathervane_2x2", "x": 6, "y": 0},
            {"part": "tg_dormer_thatch_2w", "x": 9, "y": 2},
            # 2F weathered clapboard hayloft wall (`x=2..11, y=4..5`) + hayloft double hatch!
            {
                "macro": "wall_span",
                "x": 2, "y": 4, "w": 10,
                "left": "wt_wall_clap2f_l",
                "mids": ["wt_wall_clap2f_mA", "wt_wall_clap2f_mB"],
                "right": "wt_wall_clap2f_r",
            },
            {"part": "tg_win_cottage_shutter_2w", "x": 3, "y": 4},
            {"part": "c10_win_hayloft_door_2w", "x": 6, "y": 4},
            {"part": "wt_win_porthole_1w", "x": 10, "y": 4},
            # Heavy oak beam band (`x=2..11, y=6`)
            {
                "macro": "band_span",
                "x": 2, "y": 6, "w": 10,
                "left": "wt_band_l",
                "mids": ["wt_band_m"],
                "right": "wt_band_r",
            },
            # 1F vertical farmstead timber wall (`x=2..11, y=7..8`)
            {
                "macro": "wall_span",
                "x": 2, "y": 7, "w": 10,
                "left": "tg_wall_farm1f_l",
                "mids": ["tg_wall_farm1f_mA", "tg_wall_farm1f_mB"],
                "right": "tg_wall_farm1f_r",
            },
            # Open horse stall bay (`x=2..4`), double barn door + porch canopy (`x=5..8`), water trough (`x=9..10`)
            {"part": "c10_addon_open_stall_bay_3x2", "x": 2, "y": 7},
            {"part": "cavity_double_2x2", "x": 6, "y": 7},
            {"part": "wt_porch_roof_4w", "x": 5, "y": 7},
            {"part": "addon_lantern_lit", "x": 9, "y": 7},
            {"part": "c10_addon_water_trough_2x1", "x": 9, "y": 8},
        ],
        "doorEvents": [
            {
                "x": 6, "y": 7, "w": 2, "h": 2,
                "cavity": "cavity_double_2x2",
                "doorClosed": "door_tavern_double_f0",
                "doorStrip": "door_tavern_double_strip",
            }
        ],
    })

    # -----------------------------------------------------------------------
    # 2. `c10_farm_granary_barn` — 목장 헛간·곡물 창고 (`6x10` = 60 -> `medium`)
    # -----------------------------------------------------------------------
    buildings.append({
        "id": "c10_farm_granary_barn",
        "name": "목장 헛간·곡물 창고",
        "enName": "Farm Granary & Loft Barn",
        "description": "가파른 세로 초가 박공 지붕과 외벽 나무 사다리, 상층 곡물 인양문·건초 더미가 어우러진 2층 곡물 창고 (Tall vertical-gable farm granary with exterior wooden ladder, hayloft hoist door & golden hay bales).",
        "cat": "town",
        "interior": ["warehouse"],
        "tags": [
            "곡물창고", "헛간", "목장", "농장", "창고", "사다리", "건초", "시골",
            "granary", "barn", "storehouse", "farm", "silo", "hayloft", "rural", "warehouse",
        ],
        "width": 6,
        "height": 10,
        "stamps": [
            # Steep 6w vertical golden-thatch gable (`y=0..4`)
            {"part": "tg_gable_cap_6w", "x": 0, "y": 0},
            {"part": "tg_gable_slope_6w", "x": 0, "y": 2},
            {"part": "tg_gable_front_6w", "x": 0, "y": 3},
            # 2F timber/plank loft wall (`y=5..6`) + hayloft double-shutter hoist hatch (`x=1..2, y=5`)
            {
                "macro": "wall_span",
                "x": 0, "y": 5, "w": 6,
                "left": "nr_wall_plank2f_l",
                "mids": ["nr_wall_plank2f_mA", "nr_wall_plank2f_mB"],
                "right": "nr_wall_plank2f_r",
            },
            {"part": "c10_win_hayloft_door_2w", "x": 1, "y": 5},
            # Oak floor band (`y=7`)
            {
                "macro": "band_span",
                "x": 0, "y": 7, "w": 6,
                "left": "nr_band_oak_l",
                "mids": ["nr_band_oak_m"],
                "right": "nr_band_oak_r",
            },
            # 1F stone & vertical farm wall (`y=8..9`)
            {
                "macro": "wall_span",
                "x": 0, "y": 8, "w": 6,
                "left": "tg_wall_farm1f_l",
                "mids": ["tg_wall_farm1f_mA", "tg_wall_farm1f_mB"],
                "right": "tg_wall_farm1f_r",
            },
            {"part": "cavity_double_2x2", "x": 1, "y": 8},
            # Exterior wooden loft ladder (`x=4, y=5..8`) + stacked hay bales (`x=3..4, y=9`)
            {"part": "ci_addon_roof_ladder_1x4", "x": 4, "y": 5},
            {"part": "c10_addon_hay_bales_2x1", "x": 3, "y": 9},
        ],
        "doorEvents": [
            {
                "x": 1, "y": 8, "w": 2, "h": 2,
                "cavity": "cavity_double_2x2",
                "doorClosed": "door_tavern_double_f0",
                "doorStrip": "door_tavern_double_strip",
            }
        ],
    })

    # -----------------------------------------------------------------------
    # 3. `c10_roofed_well_pavilion` — 우물·세탁장 지붕 쉼터 (`6x5` = 30 -> `small`)
    # -----------------------------------------------------------------------
    buildings.append({
        "id": "c10_roofed_well_pavilion",
        "name": "우물·세탁장 지붕 쉼터",
        "enName": "Roofed Village Well & Washhouse Pavilion",
        "description": "이끼 낀 너와 지붕과 개방형 참나무 기둥 아래 돌우물 두레박·빨래통·작은 다용도실이 결합된 마을 공동 우물 쉼터 (Charming open timber-pillared roofed shelter housing a stone village windlass well & washroom).",
        "cat": "town",
        "interior": ["waiting_room"],
        "tags": [
            "우물", "빨래터", "세탁장", "정자", "쉼터", "시골", "마을우물", "식수대",
            "well", "pavilion", "washhouse", "shelter", "village", "water", "rural", "fountain",
        ],
        "width": 6,
        "height": 5,
        "stamps": [
            # 6w moss-flecked wood-shingle pavilion roof (`x=0..5, y=0..2`)
            {
                "macro": "ridge_span",
                "x": 0, "y": 0, "w": 6,
                "left": "wt_roof_l",
                "mids": ["wt_roof_mA", "wt_roof_mB"],
                "right": "wt_roof_r",
            },
            # Left 4w open timber-pillared cobblestone shelter (`x=0..3, y=3..4`) + central circular stone well (`x=1..2, y=3..4`)!
            {"part": "c10_porch_well_pavilion_4x2", "x": 0, "y": 3},
            {"part": "c10_addon_well_basin_2x2", "x": 1, "y": 3},
            # Right 2w stone washhouse keeper bay (`x=4..5, y=3..4`) with oak door & lit lantern
            {"part": "wt_wall_cobble1f_l", "x": 4, "y": 3},
            {"part": "wt_wall_cobble1f_r", "x": 5, "y": 3},
            {"part": "cavity_single_1x2", "x": 4, "y": 3},
            {"part": "addon_lantern_lit", "x": 5, "y": 3},
        ],
        "doorEvents": [
            {
                "x": 4, "y": 3, "w": 1, "h": 2,
                "cavity": "cavity_single_1x2",
                "doorClosed": "door_oak_single_f0",
                "doorStrip": "door_oak_single_strip",
            }
        ],
    })

    # -----------------------------------------------------------------------
    # 4. `c10_weathered_brick_ruin` — 풍화 적벽돌 폐가 (`8x8` = 64 -> `medium`)
    # -----------------------------------------------------------------------
    buildings.append({
        "id": "c10_weathered_brick_ruin",
        "name": "풍화 적벽돌 폐가",
        "enName": "Weathered Red-Brick Ruined House",
        "description": "슬레이트 지붕에 커다란 붕괴 구멍이 뚫리고 유리창이 깨진 채 잔해 더미와 덩굴이 뒤엉킨 적벽돌 2층 폐가 (Abandoned red-brick town house with collapsed roof breach, cracked windows & fallen masonry rubble).",
        "cat": "town",
        "interior": ["cellar", "house"],
        "tags": [
            "폐가", "적벽돌", "폐허", "빈집", "붕괴", "유적", "마을폐가",
            "ruin", "abandoned", "brick", "derelict", "damaged", "collapsed", "rural",
        ],
        "width": 8,
        "height": 8,
        "stamps": [
            # Dark slate guild roof (`x=0..7, y=0..2`): single intact dormer at `x=2`, pure `bg_roof_mA` at `x=4..5` for clean breach!
            {
                "macro": "ridge_span",
                "x": 0, "y": 0, "w": 8,
                "left": "bg_roof_l",
                "mids": ["bg_roof_mB", "bg_roof_mA", "bg_roof_mA", "bg_roof_mA"],
                "right": "bg_roof_r",
            },
            {"part": "c10_roof_breach_hole_2x2", "x": 4, "y": 1},
            # 2F weathered red-brick wall (`x=0..7, y=3..4`) + cracked & boarded windows
            {
                "macro": "wall_span",
                "x": 0, "y": 3, "w": 8,
                "left": "bg_wall_brick2f_l",
                "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
                "right": "bg_wall_brick2f_r",
            },
            {"part": "ruin_win_cracked_2w", "x": 1, "y": 3},
            {"part": "mc_addon_ivy_wall_1x2", "x": 4, "y": 3},
            {"part": "ruin_win_boarded_2w", "x": 5, "y": 3},
            # Stone cornice band (`x=0..7, y=5`)
            {
                "macro": "band_span",
                "x": 0, "y": 5, "w": 8,
                "left": "bg_band_l",
                "mids": ["bg_band_m"],
                "right": "bg_band_r",
            },
            # 1F dark slate stone wall (`x=0..7, y=6..7`) + weathered arch door + rubble pile
            {
                "macro": "wall_span",
                "x": 0, "y": 6, "w": 8,
                "left": "bg_wall_slate1f_l",
                "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
                "right": "bg_wall_slate1f_r",
            },
            {"part": "ruin_win_cracked_1w", "x": 1, "y": 6},
            {"part": "addon_lantern_off", "x": 2, "y": 6},
            {"part": "cavity_arch_2x2", "x": 3, "y": 6},
            {"part": "c10_addon_rubble_pile_2x1", "x": 5, "y": 7},
        ],
        "doorEvents": [
            {
                "x": 3, "y": 6, "w": 2, "h": 2,
                "cavity": "cavity_arch_2x2",
                "doorClosed": "door_arch_weathered_f0",
                "doorStrip": "door_arch_iron_strip",
            }
        ],
    })

    # -----------------------------------------------------------------------
    # 5. `c10_abandoned_plank_shack` — 해안 폐 판자 오두막 (`7x5` = 35 -> `small`)
    # -----------------------------------------------------------------------
    buildings.append({
        "id": "c10_abandoned_plank_shack",
        "name": "해안 폐 판자 오두막",
        "enName": "Abandoned Weathered Plank Shack",
        "description": "비바람에 삭은 너와 지붕 구멍과 판자로 막힌 창문, 잡초와 돌무더기가 쌓인 단층 해안·시골 폐 오두막 (Derelict 1-story weathered-timber plank shack with roof hole, boarded window & overgrown rubble).",
        "cat": "town",
        "interior": ["house", "cellar"],
        "tags": [
            "오두막", "폐가", "판자집", "빈집", "해안폐가", "시골오두막", "폐허",
            "shack", "hut", "abandoned", "plank", "derelict", "cottage", "ruin", "rural",
        ],
        "width": 7,
        "height": 5,
        "stamps": [
            # 7w weathered wood-shingle roof (`x=0..6, y=0..2`) + collapsed roof hole on mid-lower slope (`x=3..4, y=1..2`)
            {
                "macro": "ridge_span",
                "x": 0, "y": 0, "w": 7,
                "left": "wt_roof_l",
                "mids": ["wt_roof_mA", "wt_roof_mB", "wt_roof_mA"],
                "right": "wt_roof_r",
            },
            {"part": "c10_roof_breach_hole_2x2", "x": 3, "y": 1},
            # 1F weathered horizontal clapboard wall (`x=0..6, y=3..4`)
            {
                "macro": "wall_span",
                "x": 0, "y": 3, "w": 7,
                "left": "wt_wall_clap2f_l",
                "mids": ["wt_wall_clap2f_mA", "wt_wall_clap2f_mB", "wt_wall_clap2f_mA"],
                "right": "wt_wall_clap2f_r",
            },
            {"part": "cavity_single_1x2", "x": 1, "y": 3},
            {"part": "addon_lantern_off", "x": 2, "y": 3},
            {"part": "ruin_win_boarded_2w", "x": 3, "y": 3},
            {"part": "c10_addon_rubble_pile_2x1", "x": 5, "y": 4},
        ],
        "doorEvents": [
            {
                "x": 1, "y": 3, "w": 1, "h": 2,
                "cavity": "cavity_single_1x2",
                "doorClosed": "door_oak_single_f0",
                "doorStrip": "door_oak_single_strip",
            }
        ],
    })

    # -----------------------------------------------------------------------
    # 6. `c10_overgrown_moss_ruin` — 이끼 폐허 농가 (`8x8` = 64 -> `medium`)
    # -----------------------------------------------------------------------
    buildings.append({
        "id": "c10_overgrown_moss_ruin",
        "name": "이끼 폐허 농가",
        "enName": "Overgrown Mossy Ruined Farmhouse",
        "description": "담쟁이덩굴과 양치식물이 지붕 구멍과 회벽을 뒤덮고 지하실 철창이 드러난 오래된 이끼 폐허 농가 (Ivy-choked mossy cobble ruined farmhouse with collapsed roof hole, cellar grate & fallen stones).",
        "cat": "town",
        "interior": ["cellar", "house"],
        "tags": [
            "폐허", "농가", "이끼", "덩굴", "폐가", "시골폐가", "지하실", "유적",
            "moss", "overgrown", "farmhouse", "ruin", "ivy", "abandoned", "rural", "cellar",
        ],
        "width": 8,
        "height": 8,
        "stamps": [
            # Moss-dappled ochre terracotta roof (`x=0..7, y=0..2`) + roof hole (`y=1`) + wild ferns
            {
                "macro": "ridge_span",
                "x": 0, "y": 0, "w": 8,
                "left": "mc_roof_l",
                "mids": ["mc_roof_mA", "mc_roof_mB", "mc_roof_mA", "mc_roof_mB"],
                "right": "mc_roof_r",
            },
            {"part": "c10_roof_breach_hole_2x2", "x": 2, "y": 1},
            {"part": "tc2_roof_fern_2w", "x": 5, "y": 1},
            # 2F sun-baked stucco wall (`x=0..7, y=3..4`) + natural tapered wall ivy + v3 cracked windows (ZERO neon cyan!)
            {
                "macro": "wall_span",
                "x": 0, "y": 3, "w": 8,
                "left": "mc_wall_stucco2f_l",
                "mids": ["mc_wall_stucco2f_mA", "mc_wall_stucco2f_mB"],
                "right": "mc_wall_stucco2f_r",
            },
            {"part": "ruin_win_cracked_2w", "x": 1, "y": 3},
            {"part": "mc_addon_ivy_wall_1x2", "x": 4, "y": 3},
            {"part": "ruin_win_cracked_1w", "x": 6, "y": 3},
            # Mossy stone floor band (`x=0..7, y=5`)
            {
                "macro": "band_span",
                "x": 0, "y": 5, "w": 8,
                "left": "mc_band_l",
                "mids": ["mc_band_m"],
                "right": "mc_band_r",
            },
            # 1F mossy fieldstone wall (`x=0..7, y=6..7`) + weathered arch door + ground vines + cellar grate + rubble
            {
                "macro": "wall_span",
                "x": 0, "y": 6, "w": 8,
                "left": "mc_wall_field1f_l",
                "mids": ["mc_wall_field1f_mA", "mc_wall_field1f_mB"],
                "right": "mc_wall_field1f_r",
            },
            {"part": "mc_addon_ivy_wall_1x2", "x": 1, "y": 6},
            {"part": "cavity_arch_2x2", "x": 2, "y": 6},
            {"part": "tc2_vine_climb_1x2", "x": 4, "y": 6},
            {"part": "mc_win_cellar_grate_1w", "x": 5, "y": 6},
            {"part": "c10_addon_rubble_pile_2x1", "x": 6, "y": 7},
        ],
        "doorEvents": [
            {
                "x": 2, "y": 6, "w": 2, "h": 2,
                "cavity": "cavity_arch_2x2",
                "doorClosed": "door_arch_weathered_f0",
                "doorStrip": "door_arch_iron_strip",
            }
        ],
    })

    # -----------------------------------------------------------------------
    # 7. `c10_shattered_timber_house` — 유리 깨진 반목조 폐가 (`7x9` = 63 -> `medium`)
    # -----------------------------------------------------------------------
    buildings.append({
        "id": "c10_shattered_timber_house",
        "name": "유리 깨진 반목조 폐가",
        "enName": "Shattered Half-Timber Derelict House",
        "description": "전면 박공과 반목조 외벽의 창유리가 산산이 깨지고 풍화된 아치 대문과 꺼진 등불만 남은 2층 폐가 (Derelict 2F gabled half-timber town home with shattered casement windows & weathered arch doorway).",
        "cat": "town",
        "interior": ["house", "cellar"],
        "tags": [
            "반목조", "폐가", "깨진창문", "빈집", "흉가", "박공집", "시골집",
            "half-timber", "shattered", "derelict", "abandoned", "haunted", "house", "ruin",
        ],
        "width": 7,
        "height": 9,
        "stamps": [
            # Stone chimney (`x=5, y=0`) + 7w hip roof (`x=0..6, y=1..3`) + left 4w front timber gable!
            {"part": "wt_chimney_stone_2x2", "x": 5, "y": 0},
            {
                "macro": "ridge_span",
                "x": 0, "y": 1, "w": 7,
                "left": "tc_roof_hip_l",
                "mids": ["tc_roof_hip_mA", "tc_roof_hip_mB", "tc_roof_hip_mA"],
                "right": "tc_roof_hip_r",
            },
            {"part": "tc_gable_valley_4w", "x": 0, "y": 1},
            {"part": "tc_gable_front_4w", "x": 0, "y": 2},
            # 2F half-timber wall (`x=0..6, y=4..5`) + shattered 2w & 1w windows + wall ivy
            {
                "macro": "wall_span",
                "x": 0, "y": 4, "w": 7,
                "left": "tc_wall_timber2f_l",
                "mids": ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB", "tc_wall_timber2f_mA"],
                "right": "tc_wall_timber2f_r",
            },
            {"part": "ruin_win_cracked_2w", "x": 1, "y": 4},
            {"part": "mc_addon_ivy_wall_1x2", "x": 3, "y": 4},
            {"part": "ruin_win_cracked_1w", "x": 5, "y": 4},
            # Oak floor band (`x=0..6, y=6`)
            {
                "macro": "band_span",
                "x": 0, "y": 6, "w": 7,
                "left": "tc_band_oak_l",
                "mids": ["tc_band_oak_m"],
                "right": "tc_band_oak_r",
            },
            # 1F cut-stone wall (`x=0..6, y=7..8`) + weathered arch door + shattered 2w window
            {
                "macro": "wall_span",
                "x": 0, "y": 7, "w": 7,
                "left": "tc_wall_stone1f_l",
                "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB", "tc_wall_stone1f_mA"],
                "right": "tc_wall_stone1f_r",
            },
            {"part": "cavity_arch_2x2", "x": 1, "y": 7},
            {"part": "addon_lantern_off", "x": 3, "y": 7},
            {"part": "ruin_win_cracked_2w", "x": 4, "y": 7},
        ],
        "doorEvents": [
            {
                "x": 1, "y": 7, "w": 2, "h": 2,
                "cavity": "cavity_arch_2x2",
                "doorClosed": "door_arch_weathered_f0",
                "doorStrip": "door_arch_iron_strip",
            }
        ],
    })

    # -----------------------------------------------------------------------
    # 8. `c10_quarantine_boarded_house` — 판자 봉쇄 역병 격리 가옥 (`8x8` = 64 -> `medium`)
    # -----------------------------------------------------------------------
    buildings.append({
        "id": "c10_quarantine_boarded_house",
        "name": "판자 봉쇄 역병 격리 가옥",
        "enName": "Boarded Quarantine & Condemned House",
        "description": "어두운 슬레이트 지붕 아래 모든 창문과 측면을 X자 각목과 봉인 부적으로 단단히 못 박아 폐쇄한 역병 격리 가옥 (Grim dark-slate house sealed with boarded windows, diagonal X-nailed planks & red quarantine seals).",
        "cat": "town",
        "interior": ["cellar", "house"],
        "tags": [
            "격리가옥", "역병", "판자봉쇄", "폐쇄", "봉인", "폐가", "흉가", "저주",
            "quarantine", "boarded", "plague", "condemned", "sealed", "abandoned", "house",
        ],
        "width": 8,
        "height": 8,
        "stamps": [
            # Grim charcoal-slate roof (`x=0..7, y=0..2`, pure `bg_roof_mA` for somber unbroken slate!)
            {
                "macro": "ridge_span",
                "x": 0, "y": 0, "w": 8,
                "left": "bg_roof_l",
                "mids": ["bg_roof_mA", "bg_roof_mA", "bg_roof_mA", "bg_roof_mA"],
                "right": "bg_roof_r",
            },
            # 2F dark plank wall (`x=0..7, y=3..4`) + boarded windows + central X-plank seal!
            {
                "macro": "wall_span",
                "x": 0, "y": 3, "w": 8,
                "left": "nr_wall_plank2f_l",
                "mids": ["nr_wall_plank2f_mA", "nr_wall_plank2f_mB"],
                "right": "nr_wall_plank2f_r",
            },
            {"part": "ruin_win_boarded_2w", "x": 1, "y": 3},
            {"part": "c10_addon_boarded_x_2x2", "x": 3, "y": 3},
            {"part": "ruin_win_boarded_2w", "x": 5, "y": 3},
            # Weathered driftwood band (`x=0..7, y=5`)
            {
                "macro": "band_span",
                "x": 0, "y": 5, "w": 8,
                "left": "wt_band_l",
                "mids": ["wt_band_m"],
                "right": "wt_band_r",
            },
            # 1F heavy cobblestone wall (`x=0..7, y=6..7`) + boarded window + X-sealed bay + weathered door
            {
                "macro": "wall_span",
                "x": 0, "y": 6, "w": 8,
                "left": "wt_wall_cobble1f_l",
                "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
                "right": "wt_wall_cobble1f_r",
            },
            {"part": "ruin_win_boarded_2w", "x": 1, "y": 6},
            {"part": "cavity_arch_2x2", "x": 3, "y": 6},
            {"part": "c10_addon_boarded_x_2x2", "x": 5, "y": 6},
            {"part": "addon_lantern_off", "x": 7, "y": 6},
        ],
        "doorEvents": [
            {
                "x": 3, "y": 6, "w": 2, "h": 2,
                "cavity": "cavity_arch_2x2",
                "doorClosed": "door_arch_weathered_f0",
                "doorStrip": "door_arch_iron_strip",
            }
        ],
    })

    # -----------------------------------------------------------------------
    # 9. `c10_collapsed_stone_ruin` — 지붕 무너진 석조 폐허 (`9x6` = 54 -> `medium`)
    # -----------------------------------------------------------------------
    buildings.append({
        "id": "c10_collapsed_stone_ruin",
        "name": "지붕 무너진 석조 폐허",
        "enName": "Collapsed Stone Shell Ruin",
        "description": "좌측 지붕이 완전히 내려앉아 부서진 석조 흉벽과 자갈 바닥이 드러나고 우측 슬레이트 석조 지붕마저 무너져 내린 유적 폐허 (Asymmetric ruined stone shell with roofless broken parapet deck on left, breached charcoal-slate roof on right & rubble).",
        "cat": "town",
        "interior": ["cellar"],
        "tags": [
            "석조폐허", "폐허", "유적", "무너진집", "지하실입구", "고성유적", "잔해",
            "stone-ruin", "collapsed", "ruin", "remnant", "shell", "parapet", "cellar", "dungeon-entrance",
        ],
        "width": 9,
        "height": 6,
        "stamps": [
            # --- Left 4w (`x=0..3`): Roofless Collapsed Stone Shell (`y=1..5`) ---
            {"part": "rd_parapet_north_nw_1x1", "x": 0, "y": 1},
            {"part": "rd_parapet_north_m_1x1", "x": 1, "y": 1},
            {"part": "rd_parapet_north_m_1x1", "x": 2, "y": 1},
            {"part": "rd_parapet_north_ne_1x1", "x": 3, "y": 1},
            # Exposed cobblestone floor (`x=0..3, y=2..3`)
            {"part": "rd_cobble_deck_mA", "x": 0, "y": 2},
            {"part": "rd_cobble_deck_mC", "x": 1, "y": 2},
            {"part": "rd_cobble_deck_mB", "x": 2, "y": 2},
            {"part": "rd_cobble_deck_mD", "x": 3, "y": 2},
            {"part": "rd_cobble_deck_mB", "x": 0, "y": 3},
            {"part": "rd_cobble_deck_mD", "x": 1, "y": 3},
            {"part": "rd_cobble_deck_mA", "x": 2, "y": 3},
            {"part": "rd_cobble_deck_mC", "x": 3, "y": 3},
            # Surviving West & partial South parapet + spilled rubble across breached parapet!
            {"part": "rd_parapet_west_1x1", "x": 0, "y": 2},
            {"part": "rd_parapet_south_sw_1x1", "x": 0, "y": 3},
            {"part": "rd_parapet_south_m_1x1", "x": 1, "y": 3},
            {"part": "c10_addon_rubble_pile_2x1", "x": 2, "y": 3},
            # Lower 1F mossy stone ruin wall (`x=0..3, y=4..5`)
            {
                "macro": "wall_span",
                "x": 0, "y": 4, "w": 4,
                "left": "mc_wall_field1f_l",
                "mids": ["mc_wall_field1f_mA", "mc_wall_field1f_mB"],
                "right": "mc_wall_field1f_r",
            },
            {"part": "mc_win_cellar_grate_1w", "x": 1, "y": 4},
            {"part": "mc_addon_ivy_wall_1x2", "x": 0, "y": 4},
            {"part": "c10_addon_rubble_pile_2x1", "x": 2, "y": 5},

            # --- Right 5w (`x=4..8`): Partially Standing Breached Dark-Slate & Granite Wing (`y=0..5`) ---
            {"part": "mc_chimney_1x2", "x": 7, "y": 0},
            {
                "macro": "ridge_span",
                "x": 4, "y": 1, "w": 5,
                "left": "bg_roof_l",
                "mids": ["bg_roof_mA"],
                "right": "bg_roof_r",
            },
            {"part": "c10_roof_breach_hole_2x2", "x": 5, "y": 2},
            {
                "macro": "wall_span",
                "x": 4, "y": 4, "w": 5,
                "left": "bg_wall_slate1f_l",
                "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB", "bg_wall_slate1f_mA"],
                "right": "bg_wall_slate1f_r",
            },
            {"part": "mc_addon_ivy_wall_1x2", "x": 4, "y": 4},
            {"part": "cavity_arch_2x2", "x": 6, "y": 4},
            {"part": "addon_lantern_off", "x": 5, "y": 4},
        ],
        "doorEvents": [
            {
                "x": 6, "y": 4, "w": 2, "h": 2,
                "cavity": "cavity_arch_2x2",
                "doorClosed": "door_arch_weathered_f0",
                "doorStrip": "door_arch_iron_strip",
            }
        ],
    })

    # -----------------------------------------------------------------------
    # 10. `c10_ancient_moss_shrine` — 이끼 낀 고대 석조 사당 (`6x6` = 36 -> `small`)
    # -----------------------------------------------------------------------
    buildings.append({
        "id": "c10_ancient_moss_shrine",
        "name": "이끼 낀 고대 석조 사당",
        "enName": "Ancient Moss-Draped Stone Shrine",
        "description": "숲속 이끼와 덩굴에 감싸인 전실 석조 박공, 고딕 첨두 아치 석창, 고대 조각 제단이 어우러진 신비로운 고대 사당 (Atmospheric mossy stone ancient forest shrine with projecting gable portal, Gothic stone lancet arch, ivy & carved stone altar).",
        "cat": "town",
        "interior": ["chapel", "cellar"],
        "tags": [
            "사당", "성소", "신전", "유적", "고대유적", "제단", "이끼", "예배당",
            "shrine", "sanctuary", "altar", "ancient", "moss", "chapel", "relic", "ruin",
        ],
        "width": 6,
        "height": 6,
        "stamps": [
            # Rear 6w mossy sanctuary roof (`x=0..5, y=0..2`) + wild ferns
            {
                "macro": "ridge_span",
                "x": 0, "y": 0, "w": 6,
                "left": "mc_roof_l",
                "mids": ["mc_roof_mA", "mc_roof_mB"],
                "right": "mc_roof_r",
            },
            {"part": "tc2_roof_fern_2w", "x": 4, "y": 1},
            # Rear 6w mossy stone nave wall (`x=0..5, y=3..4`) + Gothic stone abbey lancet arch (`x=4..5, y=3..4`)!
            {
                "macro": "wall_span",
                "x": 0, "y": 3, "w": 6,
                "left": "mc_wall_field1f_l",
                "mids": ["mc_wall_field1f_mA", "mc_wall_field1f_mB"],
                "right": "mc_wall_field1f_r",
            },
            {"part": "cc_win_abbey_arch_2w", "x": 4, "y": 3},
            # Forward-projecting (+1 tile south) 4w stone shrine vestibule (`x=0..3, y=2..5`)
            {"part": "cc_vestibule_gable_4x2", "x": 0, "y": 2},
            {
                "macro": "wall_span",
                "x": 0, "y": 4, "w": 4,
                "left": "mc_wall_field1f_l",
                "mids": ["mc_wall_field1f_mA", "mc_wall_field1f_mB"],
                "right": "mc_wall_field1f_r",
            },
            {"part": "mc_addon_ivy_wall_1x2", "x": 0, "y": 4},
            {"part": "cavity_arch_2x2", "x": 1, "y": 4},
            {"part": "addon_lantern_lit", "x": 3, "y": 4},
            # Right forecourt flagstone alcove (`x=4..5, y=5`) + moss-draped ancient carved stone altar!
            {"part": "rd_cobble_deck_mA", "x": 4, "y": 5},
            {"part": "rd_cobble_deck_mB", "x": 5, "y": 5},
            {"part": "c10_addon_ancient_altar_2x1", "x": 4, "y": 5},
        ],
        "doorEvents": [
            {
                "x": 1, "y": 4, "w": 2, "h": 2,
                "cavity": "cavity_arch_2x2",
                "doorClosed": "door_arch_weathered_f0",
                "doorStrip": "door_arch_iron_strip",
            }
        ],
    })

    # Verify exact expected kit tiers before compilation
    expected_tiers = {
        "c10_horse_stable_barn": "large",
        "c10_farm_granary_barn": "medium",
        "c10_roofed_well_pavilion": "small",
        "c10_weathered_brick_ruin": "medium",
        "c10_abandoned_plank_shack": "small",
        "c10_overgrown_moss_ruin": "medium",
        "c10_shattered_timber_house": "medium",
        "c10_quarantine_boarded_house": "medium",
        "c10_collapsed_stone_ruin": "medium",
        "c10_ancient_moss_shrine": "small",
    }
    for b in buildings:
        actual = compute_kit_tier(b["width"], b["height"], len(b["doorEvents"]))
        exp = expected_tiers[b["id"]]
        assert actual == exp, f"{b['id']}: expected tier '{exp}', got '{actual}'"

    return buildings


def main() -> None:
    saved_parts = author_all_c10_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])
    buildings = build_cat10_buildings()
    pack_doc = emit_pack_outputs(
        "cat10_rural_ruins",
        "시골·마구간·폐가·유적 10종",
        OUT_DIR,
        buildings,
        lib,
        featured_gif_index=0,
    )
    print(
        f"[cat10_rural_ruins] OK — newParts={len(saved_parts)}, "
        f"types={pack_doc['typesCount']}, unique2LayerTiles={pack_doc['unique2LayerTiles']}, "
        f"pvErrors={pack_doc['pvErrors']}, overlapErrors={pack_doc['overlapErrors']}"
    )


if __name__ == "__main__":
    main()
