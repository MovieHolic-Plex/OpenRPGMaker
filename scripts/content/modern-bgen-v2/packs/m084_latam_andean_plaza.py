"""Pack `m084_latam_andean_plaza` — 안데스 리마·쿠스코·보고타 발코니 타운하우스·광장 회랑·커피숍 20종 (Global Modern 2,000).

Generates 6 bespoke 16px modular architectural parts (`m084_*`) into:
  tiledata/modern-city/global2000/packs/m084_latam_andean_plaza/parts/
and compiles 20 distinct Lima, Cusco, Bogotá, and Quito carved wooden-balcony townhouses,
Plaza de Armas stone arcades, specialty coffee roasteries, alpaca textile galleries,
adobe-brick boutique inns, and Andean central market halls via `build_modern_pack(...)` into:
  tiledata/modern-city/global2000/packs/m084_latam_andean_plaza/

Strict guarantees:
  - Locked `fable-city.json` palette (pv=0, av=0, #000000=0px, dark0Ratio<=0.32, pixelDiff=0)
  - Single 8-connected component on every bespoke part
  - >= 2 roof rows on every volume; grounded rooftop props only on solid roof cells
  - Zero floating 8-connected components; zero opening overlaps
  - Flush bottom-row `doorEvents` matching every entrance
"""
from __future__ import annotations

import sys
from collections import deque
from pathlib import Path
from typing import Any

import numpy as np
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
    verify_modern_part,
)
from building_gen.modern_art_primitives import _fill, _set  # noqa: E402

PACK_ID = "m084_latam_andean_plaza"
PACK_CODE = "m084"
REGION = "latam"
PACK_TITLE = "안데스 리마·쿠스코·보고타 발코니 타운하우스·광장 회랑·커피숍 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# Single 8-Connected Component Gate for Bespoke Parts
# ---------------------------------------------------------------------------

def _count_components_8conn(im: Image.Image) -> list[int]:
    arr = np.asarray(im.convert("RGBA"))
    mask = arr[:, :, 3] == 255
    h, w = mask.shape
    vis = np.zeros((h, w), dtype=np.bool_)
    sizes: list[int] = []
    for sy in range(h):
        for sx in range(w):
            if not mask[sy, sx] or vis[sy, sx]:
                continue
            q = deque([(sy, sx)])
            vis[sy, sx] = True
            sz = 0
            while q:
                y, x = q.popleft()
                sz += 1
                for dy in (-1, 0, 1):
                    ny = y + dy
                    if ny < 0 or ny >= h:
                        continue
                    for dx in (-1, 0, 1):
                        if dy == 0 and dx == 0:
                            continue
                        nx = x + dx
                        if 0 <= nx < w and mask[ny, nx] and not vis[ny, nx]:
                            vis[ny, nx] = True
                            q.append((ny, nx))
            sizes.append(sz)
    sizes.sort(reverse=True)
    return sizes


# ---------------------------------------------------------------------------
# 6 Bespoke Andean Architectural Modular Parts (`m084_*`)
# ---------------------------------------------------------------------------

def make_m084_win_lima_mirador_2x1() -> Image.Image:
    """32x16 Lima carved cedar overhanging box-balcony mirador (`Balcón de cajón`)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    wd_out = rc("wood", 1)
    wd_dk = rc("wood", 2)
    wd_md = rc("wood", 3)
    wd_hi = rc("wood", 4)
    cd_lo = rc("cedar", 1)
    cd_md = rc("cedar", 3)
    cd_hi = rc("cedar", 5)
    cd_top = rc("cedar", 6)
    yl_hi = rc("yellow", 5)
    yl_md = rc("yellow", 4)
    or_md = rc("orange", 3)
    gl_md = rc("glass", 2)
    rt_md = rc("rooftile", 3)
    rt_hi = rc("rooftile", 4)

    # 1. Overhanging carved cedar & clay-trimmed cornice hood (y=0..3)
    _fill(im, 1, 0, 31, 3, wd_out)
    _fill(im, 2, 0, 30, 1, cd_top)
    _fill(im, 2, 1, 30, 2, rt_hi)
    for rx in range(3, 30, 3):
        _set(im, rx, 1, rt_md)
    _fill(im, 2, 2, 30, 3, cd_md)
    for dx in range(3, 29, 2):
        _set(im, dx, 2, cd_hi)

    # 2. Projecting carved cedar box body (x=2..30, y=3..14)
    _fill(im, 2, 3, 30, 14, wd_out)
    _fill(im, 3, 3, 29, 13, wd_md)
    # Left sunlit corner bevel & right shaded side
    _fill(im, 3, 3, 5, 13, cd_md)
    _fill(im, 3, 3, 4, 13, cd_hi)
    _fill(im, 27, 3, 29, 13, wd_dk)

    # 3. Three arched Moorish-Andean celosía lattice window bays (y=4..10)
    for bx0 in (5, 13, 21):
        _fill(im, bx0, 4, bx0 + 6, 10, wd_out)
        _fill(im, bx0 + 1, 5, bx0 + 5, 9, yl_hi if bx0 == 13 else yl_md)
        _fill(im, bx0 + 1, 7, bx0 + 5, 9, or_md if bx0 != 21 else gl_md)
        # Carved wooden celosía lattice mullions
        _fill(im, bx0 + 2, 5, bx0 + 4, 6, cd_hi)
        _set(im, bx0 + 3, 6, wd_md)
        _set(im, bx0 + 2, 7, wd_md)
        _set(im, bx0 + 4, 7, wd_md)
        _set(im, bx0 + 3, 8, cd_lo)
        # Tiny scalloped arch spandrel highlight
        _set(im, bx0 + 1, 4, cd_md)
        _set(im, bx0 + 4, 4, cd_md)

    # 4. Carved wainscot apron rail & medallion panels (y=10..13)
    _fill(im, 3, 10, 29, 11, cd_top)
    _fill(im, 4, 11, 28, 13, cd_lo)
    for mx in (6, 10, 15, 20, 24):
        _fill(im, mx, 11, mx + 2, 13, cd_hi)
        _set(im, mx + 1, 12, wd_hi)

    # 5. Four carved wooden console bracket corbels below (y=13..16)
    for cx in (4, 11, 19, 26):
        _fill(im, cx, 13, cx + 3, 15, wd_out)
        _set(im, cx + 1, 13, cd_hi)
        _set(im, cx + 1, 14, cd_md)
        _set(im, cx + 1, 15, wd_dk)
    return im


def make_m084_door_cusco_ashlar_2x1() -> Image.Image:
    """32x16 Cusco polygonal Inca-stone ashlar plinth framing a studded colonial double door."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("stone", 1)
    st_dk = rc("stone", 2)
    st_md = rc("stone", 3)
    st_hi = rc("stone", 4)
    st_lt = rc("stone", 5)
    fg_lo = rc("flagstone", 2)
    fg_md = rc("flagstone", 3)
    fg_hi = rc("flagstone", 4)
    wd_out = rc("wood", 1)
    wd_dk = rc("wood", 2)
    wd_md = rc("wood", 3)
    wd_hi = rc("wood", 4)
    cd_hi = rc("cedar", 5)
    yl_md = rc("yellow", 4)
    yl_hi = rc("yellow", 5)
    or_md = rc("orange", 3)
    sl_hi = rc("steel", 5)

    # 1. Massive interlocking Inca polygonal volcanic andesite portal surround (x=0..32, y=0..16)
    _fill(im, 0, 0, 32, 16, st_out)

    # Monolithic battered trapezoid lintel header (y=0..4)
    _fill(im, 1, 1, 31, 4, st_md)
    _fill(im, 1, 1, 31, 2, st_lt)
    _fill(im, 2, 2, 12, 3, fg_hi)
    _fill(im, 13, 2, 22, 3, st_hi)
    _fill(im, 23, 2, 30, 3, fg_md)
    # Interlocking lintel seam joints
    for jx in (9, 16, 23):
        _fill(im, jx, 1, jx + 1, 4, st_out)

    # Left and right battered Inca ashlar masonry jamb blocks
    left_blocks = [(1, 4, 7, 7, st_hi), (1, 7, 8, 11, fg_hi), (1, 11, 7, 14, st_md)]
    right_blocks = [(25, 4, 31, 7, fg_md), (24, 7, 31, 11, st_md), (25, 11, 31, 14, fg_lo)]
    for x0, y0, x1, y1, col in (*left_blocks, *right_blocks):
        _fill(im, x0, y0, x1, y1, st_out)
        _fill(im, x0, y0, x1 - 1, y1 - 1, col)
        _fill(im, x0, y0, x1 - 1, y0 + 1, st_lt if x0 < 16 else st_hi)
        _set(im, x0, y0 + 1, st_lt if x0 < 16 else st_hi)

    # 2. Recessed colonial studded cedar carriage double doors (x=7..25, y=4..14)
    _fill(im, 7, 4, 25, 14, wd_out)
    # Warm sunlit transom fanlight bar at top of door (y=4..6)
    _fill(im, 8, 4, 24, 6, wd_dk)
    _fill(im, 9, 4, 23, 6, yl_hi)
    _fill(im, 9, 5, 23, 6, or_md)
    for tx in (12, 16, 20):
        _fill(im, tx, 4, tx + 1, 6, wd_md)

    # Left & right studded timber door leaves (y=6..14)
    _fill(im, 8, 6, 16, 14, wd_md)
    _fill(im, 17, 6, 24, 14, wd_md)
    _fill(im, 8, 6, 15, 7, wd_hi)
    _fill(im, 17, 6, 24, 7, wd_hi)
    # Carved recessed panel insets
    for lx0 in (9, 18):
        _fill(im, lx0, 8, lx0 + 5, 13, wd_dk)
        _fill(im, lx0 + 1, 9, lx0 + 4, 12, wd_hi)
        # Colonial forged-iron boss studs
        _set(im, lx0 + 1, 9, sl_hi)
        _set(im, lx0 + 3, 9, sl_hi)
        _set(im, lx0 + 1, 11, cd_hi)
        _set(im, lx0 + 3, 11, cd_hi)
    # Center seam & brass colonial knockers
    _fill(im, 15, 6, 17, 14, wd_out)
    _set(im, 14, 10, yl_md)
    _set(im, 17, 10, yl_md)

    # 3. Flush bottom Inca cobble threshold step (y=14..16)
    _fill(im, 0, 14, 32, 16, st_out)
    _fill(im, 1, 14, 31, 15, st_lt)
    _fill(im, 1, 15, 31, 16, st_hi)
    for sx in (7, 15, 24):
        _set(im, sx, 15, st_dk)
    return im


def make_m084_prop_tile_dormer_2x1() -> Image.Image:
    """32x16 Grounded Spanish red-clay barrel-tile dormer lantern (`Lucarna andina`)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    rt_out = rc("rooftile", 1)
    rt_lo = rc("rooftile", 2)
    rt_md = rc("rooftile", 3)
    rt_hi = rc("rooftile", 4)
    rt_lt = rc("rooftile", 5)
    or_hi = rc("orange", 4)
    cr_lo = rc("cream", 2)
    cr_md = rc("cream", 4)
    cr_hi = rc("cream", 5)
    wh_top = rc("white", 6)
    st_out = rc("stone", 1)
    wd_dk = rc("wood", 2)
    cd_md = rc("cedar", 3)
    yl_hi = rc("yellow", 5)
    or_md = rc("orange", 3)

    # 1. Stepped Spanish terracotta barrel-tile gable hood (y=1..7)
    roof_rows = [
        (1, 8, 24),
        (2, 6, 26),
        (3, 5, 27),
        (4, 3, 29),
        (5, 2, 30),
        (6, 1, 31),
    ]
    for y, x0, x1 in roof_rows:
        _fill(im, x0, y, x1, y + 1, rt_out)
        for x in range(x0 + 1, x1 - 1):
            rib = (x - 1) % 3 == 0
            if y == 1:
                col = rt_lt
            elif y <= 3:
                col = or_hi if rib else rt_hi
            elif y <= 5:
                col = rt_hi if rib else rt_md
            else:
                col = rt_md if rib else rt_lo
            _set(im, x, y, col)
    # Bright sunlit ridge cap highlight
    _fill(im, 9, 1, 23, 2, cr_hi)

    # 2. Whitewashed stucco dormer wall & recessed twin arched clerestory lights (y=7..14)
    _fill(im, 3, 7, 29, 14, st_out)
    _fill(im, 4, 7, 28, 14, cr_hi)
    _fill(im, 4, 7, 10, 14, wh_top)
    _fill(im, 22, 7, 28, 14, cr_md)
    # Crisp 1px eave shadow under overhang
    _fill(im, 4, 7, 28, 8, cr_lo)

    # Twin arched glowing attic dormer windows
    for wx0 in (7, 18):
        _fill(im, wx0, 8, wx0 + 7, 13, wd_dk)
        _fill(im, wx0 + 1, 9, wx0 + 6, 12, yl_hi)
        _fill(im, wx0 + 1, 11, wx0 + 6, 12, or_md)
        # Center cedar mullion + arch corner pixels
        _fill(im, wx0 + 3, 9, wx0 + 4, 12, cd_md)
        _set(im, wx0, 8, cr_hi if wx0 < 16 else cr_md)
        _set(im, wx0 + 6, 8, cr_hi if wx0 < 16 else cr_md)

    # 3. Grounded terracotta tile flashing apron (y=13..16)
    _fill(im, 2, 13, 30, 16, rt_out)
    _fill(im, 3, 13, 29, 14, wh_top)
    for x in range(3, 29):
        _set(im, x, 14, rt_hi if x % 3 == 0 else rt_md)
        _set(im, x, 15, rt_md if x % 3 == 0 else rt_lo)
    return im


def make_m084_prop_plaza_arcade_2x1() -> Image.Image:
    """32x16 Andean Plaza de Armas twin-arch carved stone colonnade gallery bay."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("stone", 1)
    st_dk = rc("stone", 2)
    st_md = rc("stone", 3)
    st_hi = rc("stone", 4)
    st_lt = rc("stone", 5)
    cr_lo = rc("cream", 2)
    cr_md = rc("cream", 4)
    cr_hi = rc("cream", 5)
    wh_top = rc("white", 6)
    wd_dk = rc("wood", 1)
    wd_md = rc("wood", 2)
    yl_hi = rc("yellow", 5)
    or_md = rc("orange", 4)

    # 1. Carved limestone cornice frieze across top (y=0..3)
    _fill(im, 0, 0, 32, 16, st_out)
    _fill(im, 0, 0, 32, 1, wh_top)
    _fill(im, 0, 1, 32, 3, cr_hi)
    for dx in range(1, 31, 3):
        _set(im, dx, 2, cr_lo)

    # 2. Spandrel face & three stone colonnade piers (left x=0..4, center x=14..18, right x=28..32)
    _fill(im, 1, 3, 31, 14, cr_md)
    for px0 in (0, 14, 28):
        _fill(im, px0, 3, px0 + 4, 14, st_out)
        _fill(im, px0 + 1, 3, px0 + 3, 14, cr_hi if px0 < 20 else st_lt)
        _fill(im, px0 + 1, 3, px0 + 2, 14, wh_top if px0 < 20 else cr_hi)
        # Molded Doric pier capital & plinth collar
        _fill(im, px0, 4, px0 + 4, 6, st_lt)
        _fill(im, px0, 12, px0 + 4, 14, st_hi)

    # 3. Twin semicircular shadowed plaza arcade vaults (left bay x=4..14, right bay x=18..28)
    for ax0 in (4, 18):
        # Arch top voussoir ring (y=3..6)
        _fill(im, ax0 + 2, 3, ax0 + 8, 4, st_hi)
        _set(im, ax0 + 4, 3, wh_top)  # keystone highlight
        _set(im, ax0 + 5, 3, wh_top)
        # Shadowed semicircular opening cavity
        _fill(im, ax0 + 2, 4, ax0 + 8, 5, st_out)
        _fill(im, ax0 + 1, 5, ax0 + 9, 7, st_out)
        _fill(im, ax0, 7, ax0 + 10, 14, wd_dk)
        # Subtle recessed gallery depth wall + warm hanging wrought-iron plaza lantern
        _fill(im, ax0 + 1, 8, ax0 + 9, 14, wd_md)
        _fill(im, ax0 + 2, 9, ax0 + 8, 14, st_dk)
        # Hanging lantern chain + glowing golden bulb
        _fill(im, ax0 + 4, 5, ax0 + 6, 7, st_out)
        _fill(im, ax0 + 4, 7, ax0 + 6, 9, yl_hi)
        _set(im, ax0 + 4, 9, or_md)
        _set(im, ax0 + 5, 9, or_md)

    # 4. Flush stone plaza sidewalk plinth (y=14..16)
    _fill(im, 0, 14, 32, 16, st_out)
    _fill(im, 1, 14, 31, 15, st_lt)
    _fill(im, 1, 15, 31, 16, st_md)
    for sx in (6, 15, 24):
        _set(im, sx, 15, st_dk)
    return im


def make_m084_awning_cafe_coffee_2x1() -> Image.Image:
    """32x16 Colombian specialty café roasted-espresso & cream scalloped awning with coffee emblem."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("steel", 1)
    st_md = rc("steel", 4)
    wd_out = rc("wood", 1)
    wd_dk = rc("wood", 2)
    wd_md = rc("wood", 3)
    wd_hi = rc("wood", 4)
    cr_lo = rc("cream", 3)
    cr_md = rc("cream", 5)
    cr_hi = rc("cream", 6)
    gr_md = rc("green", 3)
    gr_hi = rc("green", 4)
    yl_md = rc("yellow", 3)
    yl_hi = rc("yellow", 5)
    wh_top = rc("white", 6)

    # 1. Wrought-iron top mounting bar & decorative brackets (y=2..4)
    _fill(im, 1, 2, 31, 4, st_out)
    _fill(im, 2, 3, 30, 4, st_md)
    _set(im, 1, 4, st_out)
    _set(im, 30, 4, st_out)

    # 2. Sloped espresso-brown & cream-gold striped canvas canopy (y=4..12)
    _fill(im, 1, 4, 31, 13, wd_out)
    for y in range(4, 12):
        for x in range(2, 30):
            stripe = ((x - 2) // 4) % 2 == 0
            if y < 6:
                col = wd_hi if stripe else cr_hi
            elif y < 10:
                col = wd_md if stripe else cr_md
            else:
                col = wd_dk if stripe else cr_lo
            _set(im, x, y, col)

    # Colombian emerald-green trim piping along lower valance edge (y=11)
    _fill(im, 2, 11, 30, 12, gr_md)
    for gx in range(3, 29, 2):
        _set(im, gx, 11, gr_hi)

    # 3. Centered golden specialty coffee-cup medallion crest (x=12..20, y=5..11)
    _fill(im, 12, 5, 20, 11, wd_out)
    _fill(im, 13, 6, 19, 10, yl_md)
    _fill(im, 14, 7, 18, 9, wh_top)
    _set(im, 18, 8, yl_hi)  # tiny cup handle
    _set(im, 15, 6, cr_hi)  # steam wisp
    _set(im, 16, 6, cr_hi)

    # 4. Scalloped valance fringe (y=12..15)
    for x in range(2, 30):
        stripe = ((x - 2) // 4) % 2 == 0
        scallop = (x - 2) % 4 in (1, 2)
        _set(im, x, 12, wd_md if stripe else cr_md)
        if scallop:
            _set(im, x, 13, wd_dk if stripe else cr_lo)
            _set(im, x, 14, wd_out)
        else:
            _set(im, x, 13, wd_out)
    return im


def make_m084_prop_stucco_bellcrest_2x2() -> Image.Image:
    """32x32 Andean Baroque whitewashed stucco bell-gable crest (`Espadaña barroca andina`)."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    st_out = rc("stone", 1)
    st_dk = rc("stone", 2)
    st_md = rc("stone", 4)
    cr_lo = rc("cream", 2)
    cr_md = rc("cream", 4)
    cr_hi = rc("cream", 5)
    wh_hi = rc("white", 5)
    wh_top = rc("white", 6)
    rt_out = rc("rooftile", 1)
    rt_md = rc("rooftile", 3)
    rt_hi = rc("rooftile", 4)
    rt_lt = rc("rooftile", 5)
    yl_lo = rc("yellow", 2)
    yl_md = rc("yellow", 3)
    yl_hi = rc("yellow", 5)
    or_md = rc("orange", 3)
    wd_dk = rc("wood", 1)

    # 1. Geometric wrought-iron finial scroll at apex (y=1..5)
    _fill(im, 15, 1, 17, 6, st_out)
    _set(im, 15, 1, yl_hi)
    _set(im, 16, 2, yl_md)
    _fill(im, 13, 3, 19, 4, st_out)
    _set(im, 14, 3, yl_hi)
    _set(im, 17, 3, yl_md)

    # 2. Curved terracotta Spanish tile pediment cap & upper belfry tier (y=5..15)
    _fill(im, 11, 5, 21, 8, rt_out)
    _fill(im, 12, 6, 20, 7, rt_lt)
    _fill(im, 10, 7, 22, 8, rt_hi)
    _fill(im, 9, 8, 23, 15, st_out)
    _fill(im, 10, 8, 22, 15, wh_top)
    _fill(im, 18, 8, 22, 15, cr_hi)

    # Upper central arched bell niche (x=13..19, y=9..15)
    _fill(im, 13, 9, 19, 15, st_out)
    _fill(im, 14, 10, 18, 15, wd_dk)
    # Gleaming bronze bell
    _fill(im, 15, 11, 17, 14, yl_md)
    _set(im, 15, 11, yl_hi)
    _fill(im, 14, 13, 18, 14, or_md)
    _set(im, 15, 13, yl_hi)

    # 3. Baroque scrolled shoulder volutes & main twin-bell tier (y=14..26)
    # Terracotta coping over volute shoulders
    _fill(im, 4, 14, 10, 16, rt_out)
    _fill(im, 5, 14, 10, 15, rt_hi)
    _fill(im, 22, 14, 28, 16, rt_out)
    _fill(im, 22, 14, 27, 15, rt_md)

    _fill(im, 4, 15, 28, 26, st_out)
    _fill(im, 5, 16, 27, 26, cr_hi)
    _fill(im, 5, 16, 12, 26, wh_top)
    _fill(im, 21, 16, 27, 26, cr_md)
    # Horizontal molded stringcourse band
    _fill(im, 5, 15, 27, 16, wh_hi)
    _fill(im, 5, 16, 27, 17, cr_lo)

    # Twin lower arched bell niches (x=7..13 and x=19..25, y=18..25)
    for bx0 in (7, 19):
        _fill(im, bx0, 18, bx0 + 6, 25, st_out)
        _fill(im, bx0 + 1, 19, bx0 + 5, 25, wd_dk)
        # Hanging bronze bell
        _fill(im, bx0 + 2, 20, bx0 + 4, 23, yl_md)
        _set(im, bx0 + 2, 20, yl_hi)
        _fill(im, bx0 + 1, 22, bx0 + 5, 24, yl_lo)
        _fill(im, bx0 + 2, 22, bx0 + 4, 23, yl_hi)
        _set(im, bx0 + 3, 24, or_md)

    # Central decorative stucco pilaster rib
    _fill(im, 15, 17, 17, 26, wh_top)
    _fill(im, 16, 17, 17, 26, cr_lo)

    # 4. Broad grounded stepped stucco cornice base (y=26..32)
    _fill(im, 2, 26, 30, 32, st_out)
    _fill(im, 3, 26, 29, 27, wh_top)
    _fill(im, 3, 27, 29, 30, cr_hi)
    _fill(im, 3, 30, 29, 31, st_md)
    for dx in (6, 11, 16, 21, 25):
        _fill(im, dx, 27, dx + 1, 31, st_dk)
    _fill(im, 3, 31, 29, 32, cr_lo)
    return im


def build_bespoke_parts() -> list[Path]:
    creators = {
        "m084_win_lima_mirador_2x1": make_m084_win_lima_mirador_2x1,
        "m084_door_cusco_ashlar_2x1": make_m084_door_cusco_ashlar_2x1,
        "m084_prop_tile_dormer_2x1": make_m084_prop_tile_dormer_2x1,
        "m084_prop_plaza_arcade_2x1": make_m084_prop_plaza_arcade_2x1,
        "m084_awning_cafe_coffee_2x1": make_m084_awning_cafe_coffee_2x1,
        "m084_prop_stucco_bellcrest_2x2": make_m084_prop_stucco_bellcrest_2x2,
    }
    saved: list[Path] = []
    for pid, fn in creators.items():
        im = fn()
        info = verify_modern_part(im, pid)
        assert info["dark0Ratio"] <= 0.32, f"{pid}: dark0Ratio={info['dark0Ratio']} > 0.32"
        comps = _count_components_8conn(im)
        assert len(comps) == 1, f"{pid}: expected single 8-connected component, got {comps}"
        saved.append(save_modern_part(im, PARTS_DIR / f"{pid}.png", check_dark0=True))
    return saved


# ---------------------------------------------------------------------------
# Compact Composition Helpers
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
# 20 Distinct Lima / Cusco / Bogotá / Quito Andean Plaza Buildings
# ---------------------------------------------------------------------------

def build_specs() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Lima ochre carved cedar box-balcony townhouse (7x8)
    buildings.append({
        "id": "m084_lima_yellow_mirador_townhouse",
        "nameKo": "리마 황토 조각발코니 타운하우스",
        "nameEn": "Lima Ochre Carved-Balcony Townhouse",
        "category": "residential",
        "style": "andean-lima-balcony",
        "interior": "townhouse",
        "width": 7,
        "height": 8,
        "doorEvents": [{"x": 2, "y": 7, "w": 2, "h": 1}],
        "tags": [
            "region:latam", "country:pe", "peru", "lima", "townhouse", "mirador", "carved-balcony",
            "페루", "리마", "타운하우스", "조각발코니", "목조발코니", "황토주택",
        ],
        "stamps": [
            *sloped_roof("la_roof_terra", 0, 0, 7, 3),
            *wall_rows("la_wall_yellow", 0, 3, 8, 7, ground_row=True),
            p("m084_prop_tile_dormer_2x1", 2, 1),
            p("la_prop_bougainvillea_2x1", 2, 3),
            p("m084_win_lima_mirador_2x1", 1, 4),
            p("m084_win_lima_mirador_2x1", 4, 4),
            p("la_win_arched", 1, 6),
            p("la_win_arched", 5, 6),
            p("la_win_casement_lit", 1, 7),
            p("la_door_colonial_2x1", 2, 7),
            p("la_win_casement_lit", 5, 7),
        ],
    })

    # 2. Cusco Plaza de Armas stone arcade gallery house (12x8)
    buildings.append({
        "id": "m084_cusco_plaza_arcade_house",
        "nameKo": "쿠스코 아르마스 광장 석조 회랑관",
        "nameEn": "Cusco Plaza de Armas Stone Arcade House",
        "category": "commercial",
        "style": "andean-cusco-arcade",
        "interior": "plaza_arcade",
        "width": 12,
        "height": 8,
        "doorEvents": [{"x": 5, "y": 7, "w": 2, "h": 1}],
        "tags": [
            "region:latam", "country:pe", "peru", "cusco", "plaza-arcade", "colonnade", "ashlar",
            "페루", "쿠스코", "아르마스광장", "석조회랑", "아케이드", "광장상가",
        ],
        "stamps": [
            *sloped_roof("la_roof_terra", 0, 0, 12, 3),
            *wall_rows("gl_wall_civic_white", 0, 3, 6, 12, ground_row=False),
            *wall_rows("gl_wall_sandstone", 0, 6, 8, 12, ground_row=True),
            p("m084_prop_tile_dormer_2x1", 2, 1),
            p("m084_prop_tile_dormer_2x1", 8, 1),
            p("m084_win_lima_mirador_2x1", 1, 4),
            p("la_win_colonial_balc", 4, 4),
            p("la_win_colonial_balc", 7, 4),
            p("m084_win_lima_mirador_2x1", 9, 4),
            p("la_prop_bougainvillea_2x1", 5, 3),
            p("m084_prop_plaza_arcade_2x1", 1, 7),
            p("m084_prop_plaza_arcade_2x1", 3, 7),
            p("m084_door_cusco_ashlar_2x1", 5, 7),
            p("m084_prop_plaza_arcade_2x1", 7, 7),
            p("m084_prop_plaza_arcade_2x1", 9, 7),
        ],
    })

    # 3. Bogotá La Candelaria specialty coffee roastery (8x7)
    buildings.append({
        "id": "m084_bogota_candelaria_coffee_roastery",
        "nameKo": "보고타 칸델라리아 스페셜티 커피 로스터리",
        "nameEn": "Bogotá La Candelaria Specialty Coffee Roastery",
        "category": "cafe",
        "style": "andean-bogota-cafe",
        "interior": "coffee_roastery",
        "width": 8,
        "height": 7,
        "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}],
        "tags": [
            "region:latam", "country:co", "colombia", "bogota", "candelaria", "coffee-roastery", "cafe", "espresso",
            "콜롬비아", "보고타", "칸델라리아", "커피숍", "로스터리", "에스프레소", "카페",
        ],
        "stamps": [
            # Left main pink colonial roastery (x=0..5, y=0..7)
            *sloped_roof("la_roof_terra", 0, 0, 5, 2),
            *wall_rows("la_wall_pink", 0, 2, 7, 5, ground_row=True),
            # Right brick tasting terrace wing (x=5..8, y=1..7)
            deck("la_deck_terra", 5, 1, 3, 2),
            *wall_rows("la_wall_brick", 5, 3, 7, 3, ground_row=True),
            p("la_prop_tinaco_1x1", 6, 1),
            p("la_prop_bougainvillea_2x1", 2, 2),
            p("m084_win_lima_mirador_2x1", 1, 3),
            p("la_win_arched", 3, 4),
            p("la_win_arched", 6, 4),
            p("m084_awning_cafe_coffee_2x1", 1, 5),
            p("m084_awning_cafe_coffee_2x1", 5, 5),
            p("la_door_colonial_2x1", 1, 6),
            p("la_win_shop_2x1", 3, 6),
            p("la_win_shop_2x1", 5, 6),
        ],
    })

    # 4. Cusco Inca-ashlar alpaca textile gallery (9x8)
    buildings.append({
        "id": "m084_cusco_inca_stone_textile_gallery",
        "nameKo": "쿠스코 잉카 석축 알파카 직물 갤러리",
        "nameEn": "Cusco Inca-Ashlar Alpaca Textile Gallery",
        "category": "commercial",
        "style": "andean-cusco-stone",
        "interior": "textile_gallery",
        "width": 9,
        "height": 8,
        "doorEvents": [{"x": 3, "y": 7, "w": 2, "h": 1}],
        "tags": [
            "region:latam", "country:pe", "peru", "cusco", "textile-gallery", "alpaca", "inca-stone", "gallery",
            "페루", "쿠스코", "잉카석축", "알파카", "직물갤러리", "수공예상점",
        ],
        "stamps": [
            *sloped_roof("la_roof_terra", 0, 0, 9, 3),
            *wall_rows("gl_wall_civic_white", 0, 3, 6, 9, ground_row=False),
            *wall_rows("gl_wall_sandstone", 0, 6, 8, 9, ground_row=True),
            p("m084_prop_tile_dormer_2x1", 3, 1),
            p("la_win_colonial_balc", 1, 4),
            p("m084_win_lima_mirador_2x1", 3, 4),
            p("la_win_colonial_balc", 7, 4),
            p("la_awning_red_2x1", 1, 6),
            p("la_awning_orange_2x1", 6, 6),
            p("la_win_shop_2x1", 1, 7),
            p("m084_door_cusco_ashlar_2x1", 3, 7),
            p("m084_prop_plaza_arcade_2x1", 6, 7),
        ],
    })

    # 5. Quito baroque bell-gable boutique inn (10x9)
    buildings.append({
        "id": "m084_quito_baroque_bellgable_inn",
        "nameKo": "키토 바로크 종탑박공 부티크 여관",
        "nameEn": "Quito Baroque Bell-Gable Boutique Inn",
        "category": "hotel",
        "style": "andean-quito-baroque",
        "interior": "boutique_inn",
        "width": 10,
        "height": 9,
        "doorEvents": [{"x": 4, "y": 8, "w": 2, "h": 1}],
        "tags": [
            "region:latam", "country:ec", "country:co", "ecuador", "quito", "bell-gable", "boutique-inn", "baroque",
            "에콰도르", "키토", "안데스", "종탑박공", "부티크여관", "바로크",
        ],
        "stamps": [
            # Central whitewashed bell-gable terrace block (x=2..8, y=0..9)
            deck("la_deck_terra", 2, 0, 6, 3),
            *wall_rows("gl_wall_civic_white", 2, 3, 9, 6, ground_row=True),
            # Flanking red-tile colonial wings (x=0..2 and x=8..10, y=2..9)
            *sloped_roof("la_roof_terra", 0, 2, 2, 2),
            *wall_rows("gl_wall_civic_white", 0, 4, 9, 2, ground_row=True),
            *sloped_roof("la_roof_terra", 8, 2, 2, 2),
            *wall_rows("gl_wall_civic_white", 8, 4, 9, 2, ground_row=True),
            # Grounded baroque bell-gable crest centered on solid central deck
            p("m084_prop_stucco_bellcrest_2x2", 4, 0),
            p("la_prop_bougainvillea_2x1", 4, 3),
            p("m084_win_lima_mirador_2x1", 4, 4),
            p("la_win_colonial_balc", 1, 5),
            p("la_win_colonial_balc", 8, 5),
            p("la_win_arched", 3, 6),
            p("la_win_arched", 6, 6),
            p("la_win_arched", 1, 8),
            p("m084_prop_plaza_arcade_2x1", 2, 8),
            p("la_door_colonial_2x1", 4, 8),
            p("m084_prop_plaza_arcade_2x1", 6, 8),
            p("la_win_arched", 8, 8),
        ],
    })

    # 6. Bogotá red-brick corner espresso café (7x8)
    buildings.append({
        "id": "m084_bogota_brick_espresso_corner",
        "nameKo": "보고타 적벽돌 코너 에스프레소 카페",
        "nameEn": "Bogotá Red-Brick Corner Espresso Café",
        "category": "cafe",
        "style": "andean-bogota-brick",
        "interior": "coffee_shop",
        "width": 7,
        "height": 8,
        "doorEvents": [{"x": 1, "y": 7, "w": 2, "h": 1}],
        "tags": [
            "region:latam", "country:co", "colombia", "bogota", "brick", "coffee-shop", "espresso", "corner-cafe",
            "콜롬비아", "보고타", "적벽돌", "에스프레소", "코너카페", "커피숍",
        ],
        "stamps": [
            deck("la_deck_conc", 0, 0, 7, 2),
            *wall_rows("la_wall_brick", 0, 2, 8, 7, ground_row=True),
            p("gl_prop_skylight_2x1", 1, 0),
            p("la_prop_hvac", 5, 0),
            p("la_win_brise", 1, 3),
            p("la_win_casement_lit", 3, 3),
            p("la_win_brise", 5, 3),
            p("m084_win_lima_mirador_2x1", 1, 5),
            p("la_win_arched", 4, 5),
            p("la_win_arched", 5, 5),
            p("m084_awning_cafe_coffee_2x1", 1, 6),
            p("m084_awning_cafe_coffee_2x1", 4, 6),
            p("la_door_glass_2x1", 1, 7),
            p("la_win_shop_2x1", 4, 7),
        ],
    })

    # 7. Lima Barranco teal-stucco balcony mansion (10x8)
    buildings.append({
        "id": "m084_lima_barranco_teal_mansion",
        "nameKo": "리마 바랑코 청록 발코니 저택",
        "nameEn": "Lima Barranco Teal-Stucco Balcony Mansion",
        "category": "residential",
        "style": "andean-lima-barranco",
        "interior": "mansion",
        "width": 10,
        "height": 8,
        "doorEvents": [{"x": 3, "y": 7, "w": 2, "h": 1}],
        "tags": [
            "region:latam", "country:pe", "peru", "lima", "barranco", "teal", "balcony-mansion", "townhouse",
            "페루", "리마", "바랑코", "청록저택", "발코니주택", "타운하우스",
        ],
        "stamps": [
            # Left main teal stucco terrace villa (x=0..6, y=0..8)
            deck("la_deck_terra", 0, 0, 6, 2),
            *wall_rows("la_wall_teal", 0, 2, 8, 6, ground_row=True),
            # Right ochre tiled guest pavilion (x=6..10, y=1..8)
            *sloped_roof("la_roof_terra", 6, 1, 4, 2),
            *wall_rows("la_wall_yellow", 6, 3, 8, 4, ground_row=True),
            p("la_prop_solar_2x1", 1, 0),
            p("la_prop_tinaco_1x1", 4, 0),
            p("m084_win_lima_mirador_2x1", 1, 3),
            p("la_win_colonial_balc", 4, 3),
            p("m084_win_lima_mirador_2x1", 7, 4),
            p("la_prop_bougainvillea_2x1", 3, 5),
            p("la_win_arched", 1, 7),
            p("la_door_colonial_2x1", 3, 7),
            p("m084_prop_plaza_arcade_2x1", 7, 7),
        ],
    })

    # 8. Andean central arched market hall (12x8)
    buildings.append({
        "id": "m084_andean_central_market_hall",
        "nameKo": "안데스 중앙 아치 시장관",
        "nameEn": "Andean Central Arched Market Hall",
        "category": "commercial",
        "style": "andean-market-hall",
        "interior": "market_hall",
        "width": 12,
        "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 5, "y": 7, "w": 2, "h": 1},
            {"x": 9, "y": 7, "w": 2, "h": 1},
        ],
        "tags": [
            "region:latam", "country:pe", "country:co", "andean", "market-hall", "mercado", "plaza-market",
            "페루", "콜롬비아", "안데스", "중앙시장", "메르카도", "시장관", "회랑",
        ],
        "stamps": [
            # High central clerestory nave (x=3..9, y=0..8)
            *sloped_roof("la_roof_tin_red", 3, 0, 6, 3),
            *wall_rows("la_wall_yellow", 3, 3, 6, 6, ground_row=False),
            *wall_rows("gl_wall_sandstone", 3, 6, 8, 6, ground_row=True),
            # Flanking red-tile produce stall wings (x=0..3 and x=9..12, y=2..8)
            *sloped_roof("la_roof_terra", 0, 2, 3, 2),
            *wall_rows("la_wall_brick", 0, 4, 8, 3, ground_row=True),
            *sloped_roof("la_roof_terra", 9, 2, 3, 2),
            *wall_rows("la_wall_brick", 9, 4, 8, 3, ground_row=True),
            # Grounded roof dormer lantern on central roof slope
            p("m084_prop_tile_dormer_2x1", 5, 1),
            *[p("la_win_arched", x, 4) for x in (4, 5, 6, 7)],
            p("la_win_casement_lit", 1, 5),
            p("la_win_casement_lit", 10, 5),
            p("la_awning_orange_2x1", 1, 6),
            p("m084_awning_cafe_coffee_2x1", 5, 6),
            p("la_awning_teal_2x1", 9, 6),
            p("la_door_shutter_2x1", 1, 7),
            p("m084_prop_plaza_arcade_2x1", 3, 7),
            p("m084_door_cusco_ashlar_2x1", 5, 7),
            p("m084_prop_plaza_arcade_2x1", 7, 7),
            p("la_door_shutter_2x1", 9, 7),
        ],
    })

    # 9. Cusco adobe courtyard boutique posada (8x7)
    buildings.append({
        "id": "m084_cusco_adobe_boutique_posada",
        "nameKo": "쿠스코 어도비 중정 부티크 여관",
        "nameEn": "Cusco Adobe Courtyard Boutique Posada",
        "category": "hotel",
        "style": "andean-adobe-inn",
        "interior": "boutique_inn",
        "width": 8,
        "height": 7,
        "doorEvents": [{"x": 3, "y": 6, "w": 2, "h": 1}],
        "tags": [
            "region:latam", "country:pe", "peru", "cusco", "adobe", "posada", "boutique-inn", "hotel",
            "페루", "쿠스코", "어도비", "부티크여관", "포사다", "게스트하우스",
        ],
        "stamps": [
            *sloped_roof("la_roof_terra", 0, 0, 8, 2),
            *wall_rows("la_wall_pink", 0, 2, 5, 8, ground_row=False),
            *wall_rows("gl_wall_sandstone", 0, 5, 7, 8, ground_row=True),
            p("la_prop_bougainvillea_2x1", 3, 2),
            p("la_win_colonial_balc", 1, 3),
            p("m084_win_lima_mirador_2x1", 3, 3),
            p("la_win_colonial_balc", 6, 3),
            p("la_win_arched", 1, 6),
            p("m084_door_cusco_ashlar_2x1", 3, 6),
            p("la_win_arched", 6, 6),
        ],
    })

    # 10. Bogotá artisan chocolatería & cocoa house (6x7)
    buildings.append({
        "id": "m084_bogota_artisan_chocolateria",
        "nameKo": "보고타 수제 초콜릿·카카오 찻집",
        "nameEn": "Bogotá Artisan Chocolatería & Cocoa House",
        "category": "cafe",
        "style": "andean-bogota-cafe",
        "interior": "cafe",
        "width": 6,
        "height": 7,
        "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}],
        "tags": [
            "region:latam", "country:co", "colombia", "bogota", "chocolateria", "cocoa", "cafe", "tea-house",
            "콜롬비아", "보고타", "초콜릿카페", "카카오", "찻집", "디저트카페",
        ],
        "stamps": [
            *sloped_roof("la_roof_terra", 0, 0, 6, 2),
            *wall_rows("la_wall_teal", 0, 2, 7, 6, ground_row=True),
            p("la_prop_bougainvillea_2x1", 2, 2),
            p("m084_win_lima_mirador_2x1", 2, 3),
            p("la_win_casement_lit", 1, 4),
            p("la_win_casement_lit", 4, 4),
            p("m084_awning_cafe_coffee_2x1", 1, 5),
            p("la_awning_orange_2x1", 3, 5),
            p("la_door_cantina_2x1", 1, 6),
            p("la_win_shop_2x1", 3, 6),
        ],
    })

    # 11. Lima colonial bookshop & literary café (8x8)
    buildings.append({
        "id": "m084_lima_colonial_bookshop_cafe",
        "nameKo": "리마 식민지풍 고서점·북카페",
        "nameEn": "Lima Colonial Bookshop & Literary Café",
        "category": "commercial",
        "style": "andean-lima-balcony",
        "interior": "bookshop",
        "width": 8,
        "height": 8,
        "doorEvents": [{"x": 3, "y": 7, "w": 2, "h": 1}],
        "tags": [
            "region:latam", "country:pe", "peru", "lima", "bookshop", "literary-cafe", "colonial", "bell-gable",
            "페루", "리마", "고서점", "북카페", "서점", "식민지건축",
        ],
        "stamps": [
            deck("la_deck_terra", 0, 0, 8, 2),
            *wall_rows("la_wall_yellow", 0, 2, 8, 8, ground_row=True),
            p("m084_prop_stucco_bellcrest_2x2", 3, 0),
            *[p("la_win_arched", x, 3) for x in (1, 3, 4, 6)],
            p("m084_win_lima_mirador_2x1", 1, 5),
            p("m084_win_lima_mirador_2x1", 5, 5),
            p("m084_awning_cafe_coffee_2x1", 1, 6),
            p("la_awning_teal_2x1", 5, 6),
            p("la_win_shop_2x1", 1, 7),
            p("la_door_colonial_2x1", 3, 7),
            p("la_win_shop_2x1", 5, 7),
        ],
    })

    # 12. Cusco San Blas pottery & craft atelier (6x6)
    buildings.append({
        "id": "m084_cusco_sanblas_pottery_atelier",
        "nameKo": "쿠스코 산블라스 도예·수공예 공방",
        "nameEn": "Cusco San Blas Pottery & Craft Atelier",
        "category": "service",
        "style": "andean-cusco-stone",
        "interior": "craft_atelier",
        "width": 6,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
        "tags": [
            "region:latam", "country:pe", "peru", "cusco", "san-blas", "pottery", "atelier", "craft-workshop",
            "페루", "쿠스코", "산블라스", "도예공방", "수공예", "아틀리에",
        ],
        "stamps": [
            *sloped_roof("la_roof_terra", 0, 0, 6, 2),
            *wall_rows("gl_wall_civic_white", 0, 2, 4, 6, ground_row=False),
            *wall_rows("gl_wall_sandstone", 0, 4, 6, 6, ground_row=True),
            p("la_prop_bougainvillea_2x1", 2, 2),
            p("la_win_colonial_balc", 1, 3),
            p("la_win_colonial_balc", 4, 3),
            p("m084_door_cusco_ashlar_2x1", 1, 5),
            p("la_win_shop_2x1", 3, 5),
        ],
    })

    # 13. Bogotá La Candelaria music cantina (9x7)
    buildings.append({
        "id": "m084_bogota_candelaria_music_cantina",
        "nameKo": "보고타 라틴 기타·칸티나 주점",
        "nameEn": "Bogotá La Candelaria Music Cantina",
        "category": "restaurant",
        "style": "andean-bogota-cantina",
        "interior": "cantina",
        "width": 9,
        "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 2, "h": 1},
            {"x": 6, "y": 6, "w": 2, "h": 1},
        ],
        "tags": [
            "region:latam", "country:co", "colombia", "bogota", "candelaria", "cantina", "music-bar", "tavern",
            "콜롬비아", "보고타", "칸티나", "라이브주점", "선술집", "식당",
        ],
        "stamps": [
            # Left main colonial pink stucco bar (x=0..5, y=0..7)
            *sloped_roof("la_roof_terra", 0, 0, 5, 2),
            *wall_rows("la_wall_pink", 0, 2, 7, 5, ground_row=True),
            # Right stepped brick patio wing (x=5..9, y=2..7)
            deck("la_deck_conc", 5, 2, 4, 2),
            *wall_rows("la_wall_brick", 5, 4, 7, 4, ground_row=True),
            p("la_prop_sat_dish", 7, 2),
            p("m084_win_lima_mirador_2x1", 1, 3),
            p("la_sign_vert_1x2", 4, 3),
            p("la_sign_cantina_2x1", 6, 4),
            p("la_awning_red_2x1", 1, 5),
            p("la_awning_orange_2x1", 6, 5),
            p("la_door_cantina_2x1", 1, 6),
            p("la_win_casement_lit", 3, 6),
            p("la_door_cantina_2x1", 6, 6),
        ],
    })

    # 14. Quito Old-Town plaza colonnade hall (12x9)
    buildings.append({
        "id": "m084_quito_plaza_municipal_arcade",
        "nameKo": "키토 구시가지 광장 회랑 청사",
        "nameEn": "Quito Old-Town Plaza Colonnade Hall",
        "category": "civic",
        "style": "andean-quito-baroque",
        "interior": "civic_hall",
        "width": 12,
        "height": 9,
        "doorEvents": [{"x": 5, "y": 8, "w": 2, "h": 1}],
        "tags": [
            "region:latam", "country:ec", "country:pe", "country:co", "quito", "andean", "civic-hall", "plaza-arcade", "colonnade",
            "에콰도르", "키토", "안데스", "광장회랑", "시청사", "콜로네이드",
        ],
        "stamps": [
            # Central elevated bell-gable civic pavilion (x=3..9, y=0..9)
            deck("la_deck_terra", 3, 0, 6, 3),
            *wall_rows("gl_wall_civic_white", 3, 3, 9, 6, ground_row=True),
            # Symmetrical red-tile colonnade wings (x=0..3 and x=9..12, y=2..9)
            *sloped_roof("la_roof_terra", 0, 2, 3, 2),
            *wall_rows("gl_wall_civic_white", 0, 4, 9, 3, ground_row=True),
            *sloped_roof("la_roof_terra", 9, 2, 3, 2),
            *wall_rows("gl_wall_civic_white", 9, 4, 9, 3, ground_row=True),
            # Grounded baroque bell-gable crest
            p("m084_prop_stucco_bellcrest_2x2", 5, 0),
            p("m084_win_lima_mirador_2x1", 4, 4),
            p("m084_win_lima_mirador_2x1", 6, 4),
            p("la_win_arched", 1, 5),
            p("la_win_arched", 10, 5),
            p("la_win_colonial_balc", 4, 6),
            p("la_win_colonial_balc", 7, 6),
            p("m084_prop_plaza_arcade_2x1", 1, 8),
            p("m084_prop_plaza_arcade_2x1", 3, 8),
            p("la_door_colonial_2x1", 5, 8),
            p("m084_prop_plaza_arcade_2x1", 7, 8),
            p("m084_prop_plaza_arcade_2x1", 9, 8),
        ],
    })

    # 15. Lima narrow carved-cedar rowhouse (5x8)
    buildings.append({
        "id": "m084_lima_narrow_cedar_rowhouse",
        "nameKo": "리마 협소 목조 발코니 연립주택",
        "nameEn": "Lima Narrow Carved-Cedar Rowhouse",
        "category": "residential",
        "style": "andean-lima-balcony",
        "interior": "rowhouse",
        "width": 5,
        "height": 8,
        "doorEvents": [{"x": 1, "y": 7, "w": 2, "h": 1}],
        "tags": [
            "region:latam", "country:pe", "peru", "lima", "rowhouse", "narrow-house", "cedar-balcony", "townhouse",
            "페루", "리마", "협소주택", "연립주택", "목조발코니", "타운하우스",
        ],
        "stamps": [
            *sloped_roof("la_roof_terra", 0, 0, 5, 2),
            *wall_rows("la_wall_yellow", 0, 2, 8, 5, ground_row=True),
            p("la_win_colonial_balc", 1, 3),
            p("la_win_colonial_balc", 3, 3),
            p("la_prop_bougainvillea_2x1", 2, 4),
            p("m084_win_lima_mirador_2x1", 1, 5),
            p("la_win_arched", 3, 5),
            p("la_door_colonial_2x1", 1, 7),
            p("la_win_casement_lit", 3, 7),
        ],
    })

    # 16. Bogotá highland oven panadería & café (7x7)
    buildings.append({
        "id": "m084_bogota_highland_bakery_cafe",
        "nameKo": "보고타 고원 화덕 빵집·판데리아",
        "nameEn": "Bogotá Highland Oven Panadería & Café",
        "category": "cafe",
        "style": "andean-bogota-brick",
        "interior": "bakery",
        "width": 7,
        "height": 7,
        "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}],
        "tags": [
            "region:latam", "country:co", "colombia", "bogota", "panaderia", "bakery", "cafe", "brick",
            "콜롬비아", "보고타", "빵집", "판데리아", "베이커리", "화덕빵집", "커피숍",
        ],
        "stamps": [
            *sloped_roof("la_roof_terra", 0, 0, 7, 3),
            *wall_rows("la_wall_brick", 0, 3, 7, 7, ground_row=True),
            p("m084_prop_tile_dormer_2x1", 2, 1),
            p("la_win_casement_lit", 1, 4),
            p("la_win_casement_lit", 5, 4),
            p("m084_awning_cafe_coffee_2x1", 1, 5),
            p("la_awning_orange_2x1", 4, 5),
            p("la_door_colonial_2x1", 1, 6),
            p("la_win_shop_2x1", 4, 6),
        ],
    })

    # 17. Cusco Andean traditional picantería restaurant (8x7)
    buildings.append({
        "id": "m084_cusco_ceviche_picanteria",
        "nameKo": "쿠스코 안데스 전통 피칸테리아 식당",
        "nameEn": "Cusco Andean Traditional Picantería",
        "category": "restaurant",
        "style": "andean-cusco-stone",
        "interior": "restaurant",
        "width": 8,
        "height": 7,
        "doorEvents": [{"x": 3, "y": 6, "w": 2, "h": 1}],
        "tags": [
            "region:latam", "country:pe", "peru", "cusco", "picanteria", "ceviche", "restaurant", "andean-dining",
            "페루", "쿠스코", "피칸테리아", "세비체", "전통식당", "안데스식당",
        ],
        "stamps": [
            *sloped_roof("la_roof_terra", 0, 0, 8, 2),
            *wall_rows("la_wall_teal", 0, 2, 5, 8, ground_row=False),
            *wall_rows("gl_wall_sandstone", 0, 5, 7, 8, ground_row=True),
            p("la_prop_bougainvillea_2x1", 3, 2),
            p("la_win_arched", 1, 3),
            p("la_sign_cantina_2x1", 3, 3),
            p("la_win_arched", 6, 3),
            p("la_awning_red_2x1", 1, 5),
            p("la_awning_teal_2x1", 5, 5),
            p("la_win_shop_2x1", 1, 6),
            p("m084_door_cusco_ashlar_2x1", 3, 6),
            p("la_win_shop_2x1", 5, 6),
        ],
    })

    # 18. Bogotá emerald & jewelry arcade (9x8)
    buildings.append({
        "id": "m084_bogota_emerald_jewelry_arcade",
        "nameKo": "보고타 에메랄드 보석 회랑 상가",
        "nameEn": "Bogotá Emerald & Jewelry Arcade",
        "category": "commercial",
        "style": "andean-bogota-arcade",
        "interior": "jewelry_shop",
        "width": 9,
        "height": 8,
        "doorEvents": [{"x": 3, "y": 7, "w": 2, "h": 1}],
        "tags": [
            "region:latam", "country:co", "colombia", "bogota", "emerald", "jewelry", "arcade", "commercial",
            "콜롬비아", "보고타", "에메랄드", "보석상가", "회랑상가", "상업건물",
        ],
        "stamps": [
            deck("gl_deck_sand", 0, 0, 9, 2),
            *wall_rows("la_wall_brick", 0, 2, 5, 9, ground_row=False),
            *wall_rows("gl_wall_sandstone", 0, 5, 8, 9, ground_row=True),
            p("gl_prop_skylight_2x1", 2, 0),
            p("gl_prop_skylight_2x1", 5, 0),
            p("la_win_arched", 1, 3),
            p("m084_win_lima_mirador_2x1", 3, 3),
            p("la_win_arched", 7, 3),
            p("la_win_brise", 1, 5),
            p("la_win_arched", 3, 5),
            p("la_win_arched", 5, 5),
            p("la_win_brise", 7, 5),
            p("m084_prop_plaza_arcade_2x1", 1, 7),
            p("la_door_glass_2x1", 3, 7),
            p("la_win_shop_2x1", 5, 7),
            p("la_win_arched", 7, 7),
        ],
    })

    # 19. Andean highland weaving & dye courtyard house (10x8)
    buildings.append({
        "id": "m084_andean_artisan_weaving_courtyard",
        "nameKo": "안데스 고산 염색·직조 중정 하우스",
        "nameEn": "Andean Highland Weaving & Dye Courtyard House",
        "category": "commercial",
        "style": "andean-courtyard-atelier",
        "interior": "textile_workshop",
        "width": 10,
        "height": 8,
        "doorEvents": [
            {"x": 4, "y": 7, "w": 2, "h": 1},
            {"x": 7, "y": 7, "w": 2, "h": 1},
        ],
        "tags": [
            "region:latam", "country:pe", "country:co", "andean", "weaving", "textile", "courtyard", "artisan",
            "페루", "콜롬비아", "안데스", "직조공방", "염색공방", "중정주택", "직물",
        ],
        "stamps": [
            # Left tall adobe-pink weaving studio (x=0..4, y=0..8)
            *sloped_roof("la_roof_terra", 0, 0, 4, 3),
            *wall_rows("la_wall_pink", 0, 3, 8, 4, ground_row=True),
            # Central lowered courtyard patio terrace (x=4..7, y=2..8)
            deck("la_deck_terra", 4, 2, 3, 2),
            *wall_rows("gl_wall_civic_white", 4, 4, 8, 3, ground_row=True),
            # Right ochre showroom wing (x=7..10, y=1..8)
            *sloped_roof("la_roof_terra", 7, 1, 3, 2),
            *wall_rows("la_wall_yellow", 7, 3, 8, 3, ground_row=True),
            # Grounded terrace props
            p("la_prop_tinaco_1x1", 5, 2),
            p("la_prop_bougainvillea_2x1", 4, 4),
            p("m084_win_lima_mirador_2x1", 1, 4),
            p("la_win_colonial_balc", 8, 4),
            p("la_win_arched", 5, 5),
            p("la_awning_orange_2x1", 1, 6),
            p("la_awning_teal_2x1", 7, 6),
            p("la_win_shop_2x1", 1, 7),
            p("m084_door_cusco_ashlar_2x1", 4, 7),
            p("la_door_shutter_2x1", 7, 7),
        ],
    })

    # 20. Lima-Cusco Plaza grand balcony hotel (12x10)
    buildings.append({
        "id": "m084_lima_palacio_plaza_hotel",
        "nameKo": "리마·쿠스코 아르마스 광장 그랜드 회랑 호텔",
        "nameEn": "Lima-Cusco Plaza Grand Balcony Hotel",
        "category": "hotel",
        "style": "andean-grand-plaza",
        "interior": "grand_hotel",
        "width": 12,
        "height": 10,
        "doorEvents": [
            {"x": 3, "y": 9, "w": 2, "h": 1},
            {"x": 5, "y": 9, "w": 2, "h": 1},
            {"x": 7, "y": 9, "w": 2, "h": 1},
        ],
        "tags": [
            "region:latam", "country:pe", "country:co", "peru", "lima", "cusco", "grand-hotel", "plaza-arcade", "mirador", "bell-gable",
            "페루", "리마", "쿠스코", "그랜드호텔", "광장회랑", "조각발코니", "부티크호텔",
        ],
        "stamps": [
            # Central 3-story baroque plaza pavilion (x=3..9, y=0..10)
            deck("la_deck_terra", 3, 0, 6, 3),
            *wall_rows("la_wall_yellow", 3, 3, 8, 6, ground_row=False),
            *wall_rows("gl_wall_sandstone", 3, 8, 10, 6, ground_row=True),
            # Symmetrical colonial red-tile balcony wings (x=0..3 and x=9..12, y=2..10)
            *sloped_roof("la_roof_terra", 0, 2, 3, 2),
            *wall_rows("la_wall_yellow", 0, 4, 8, 3, ground_row=False),
            *wall_rows("gl_wall_sandstone", 0, 8, 10, 3, ground_row=True),
            *sloped_roof("la_roof_terra", 9, 2, 3, 2),
            *wall_rows("la_wall_yellow", 9, 4, 8, 3, ground_row=False),
            *wall_rows("gl_wall_sandstone", 9, 8, 10, 3, ground_row=True),
            # Grounded baroque bell-gable crest on central deck
            p("m084_prop_stucco_bellcrest_2x2", 5, 0),
            p("la_prop_bougainvillea_2x1", 3, 3),
            p("la_prop_bougainvillea_2x1", 7, 3),
            # 3rd-floor cedar mirador balconies
            p("m084_win_lima_mirador_2x1", 4, 4),
            p("m084_win_lima_mirador_2x1", 6, 4),
            p("la_win_colonial_balc", 1, 5),
            p("la_win_colonial_balc", 10, 5),
            # 2nd-floor balcony gallery
            p("m084_win_lima_mirador_2x1", 3, 6),
            p("la_win_colonial_balc", 5, 6),
            p("la_win_colonial_balc", 6, 6),
            p("m084_win_lima_mirador_2x1", 7, 6),
            p("la_win_arched", 1, 7),
            p("la_win_arched", 10, 7),
            # Ground mezzanine café awnings
            p("m084_awning_cafe_coffee_2x1", 1, 8),
            p("m084_awning_cafe_coffee_2x1", 9, 8),
            # Grand colonnaded plaza arcade & Inca-stone central portal
            p("m084_prop_plaza_arcade_2x1", 1, 9),
            p("la_door_colonial_2x1", 3, 9),
            p("m084_door_cusco_ashlar_2x1", 5, 9),
            p("la_door_colonial_2x1", 7, 9),
            p("m084_prop_plaza_arcade_2x1", 9, 9),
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
