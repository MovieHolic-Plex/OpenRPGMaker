"""Pack `m086_latam_modern_sp` — 상파울루·브라질리아·CDMX 브리즈솔레이 모더니즘 아파트·주상복합 20종 (Global Modern 2,000).

Generates 6 bespoke 16px modular architectural parts (`m086_*`) into:
  tiledata/modern-city/global2000/packs/m086_latam_modern_sp/parts/
and compiles 20 distinct São Paulo, Brasília, CDMX, and Medellín modernist brise-soleil
residential slabs, cobogó mid-rise apartments, mixed-use podium towers, brutalist loft
blocks, and rooftop-terrace condos via `build_modern_pack(...)` into:
  tiledata/modern-city/global2000/packs/m086_latam_modern_sp/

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
)
from building_gen.modern_art_primitives import _fill, _set  # noqa: E402

PACK_ID = "m086_latam_modern_sp"
PACK_CODE = "m086"
REGION = "latam"
PACK_TITLE = "상파울루·브라질리아·CDMX 브리즈솔레이 모더니즘 아파트·주상복합 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


def _assert_single_8conn(im: Image.Image, pid: str) -> None:
    """Assert that opaque pixels in a bespoke modular part form a single 8-connected component."""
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
    assert comps == 1, f"{pid}: expected single 8-connected component, got {comps}"


# ---------------------------------------------------------------------------
# 6 Bespoke Architectural Modular Parts (`m086_*`)
# ---------------------------------------------------------------------------

def make_m086_win_copan_brise_2x1() -> Image.Image:
    """32x16 Niemeyer / Edifício Copan sweeping horizontal concrete brise-soleil fin bay."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    c_out = rc("concrete", 0)
    c_lo = rc("concrete", 1)
    c_sh = rc("concrete", 2)
    c_md = rc("concrete", 3)
    cw_md = rc("coolwhite", 3)
    cw_hi = rc("coolwhite", 5)
    wh_top = rc("white", 6)
    gl_dk = rc("glass", 1)
    gl_md = rc("glass", 3)
    gl_hi = rc("glass", 5)
    gl_lt = rc("glass", 6)
    yl_hi = rc("yellow", 4)
    cr_hi = rc("cream", 5)

    # Outer modernist deep concrete structural box frame (x=1..31, y=1..15)
    _fill(im, 1, 1, 31, 15, c_out)
    _fill(im, 1, 1, 31, 2, wh_top)
    _fill(im, 1, 2, 2, 14, cw_hi)
    _fill(im, 30, 2, 31, 14, c_sh)

    # Deep recessed glazing bay behind horizontal fins
    _fill(im, 2, 2, 30, 13, gl_dk)
    # Subtle glass reflections & warm apartment glow behind the blades
    for gx0, gx1, warm in ((3, 9, False), (12, 19, True), (22, 29, False)):
        _fill(im, gx0, 2, gx1, 13, gl_md)
        if warm:
            _fill(im, gx0 + 1, 5, gx1 - 1, 12, cr_hi)
            _fill(im, gx0 + 2, 5, gx1 - 2, 10, yl_hi)
        else:
            _set(im, gx0 + 1, 5, gl_hi)
            _set(im, gx0 + 2, 6, gl_lt)
            _set(im, gx0 + 4, 9, gl_hi)

    # Vertical structural concrete stiffening mullions at x=10..12 and x=20..22
    for mx in (10, 20):
        _fill(im, mx, 2, mx + 1, 13, cw_hi)
        _fill(im, mx + 1, 2, mx + 2, 13, c_sh)

    # Three iconic Copan horizontal cantilevered concrete brise-soleil blades
    for by in (3, 7, 11):
        # Top sunlit concrete fin edge (with slight Copan center highlight wave)
        _fill(im, 2, by, 30, by + 1, cw_hi)
        _fill(im, 9, by, 23, by + 1, wh_top)
        # Shaded blade face & deep shadow cast underneath
        _fill(im, 2, by + 1, 30, by + 2, c_md)
        _fill(im, 2, by + 1, 9, by + 2, cw_md)
        if by + 2 < 13:
            _fill(im, 2, by + 2, 30, by + 3, gl_dk)

    # Projecting crisp concrete sill ledge (y=13..15)
    _fill(im, 1, 13, 31, 14, wh_top)
    _fill(im, 1, 14, 31, 15, c_lo)
    _fill(im, 2, 14, 30, 15, c_sh)
    return im


def make_m086_win_cobogo_screen_2x1() -> Image.Image:
    """32x16 Brazilian/LatAm perforated terracotta cobogó breeze-block lattice screen."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    c_out = rc("concrete", 0)
    c_sh = rc("concrete", 2)
    cw_hi = rc("coolwhite", 5)
    wh_top = rc("white", 6)
    br_dk = rc("brick", 0)
    br_lo = rc("brick", 2)
    br_md = rc("brick", 4)
    br_hi = rc("brick", 5)
    or_md = rc("orange", 4)
    yl_md = rc("yellow", 3)
    gl_dk = rc("glass", 1)
    gl_md = rc("glass", 3)

    # Outer crisp modernist white concrete frame (x=1..31, y=1..15)
    _fill(im, 1, 1, 31, 15, c_out)
    _fill(im, 1, 1, 31, 2, wh_top)
    _fill(im, 1, 2, 2, 14, cw_hi)
    _fill(im, 30, 2, 31, 14, c_sh)

    # Terracotta cobogó breeze-block masonry field (x=2..30, y=2..13 -> 7 cols x 3 rows of 4x4 modules)
    _fill(im, 2, 2, 30, 13, br_md)
    for row_idx, by in enumerate((2, 6, 10)):
        bh = 3 if by == 10 else 4
        for col_idx in range(7):
            bx = 2 + col_idx * 4
            # Sunlit top-left ceramic rib bevels
            _fill(im, bx, by, bx + 4, by + 1, or_md if (col_idx + row_idx) % 2 == 0 else br_hi)
            _fill(im, bx, by, bx + 1, by + bh, br_hi)
            # Right/bottom shaded ceramic mortar groove
            _fill(im, bx + 3, by, bx + 4, by + bh, br_lo)
            if bh == 4:
                _fill(im, bx, by + 3, bx + 4, by + 4, br_lo)
            # Perforated geometric breeze-block hollow aperture (2x2 or 2x1)
            _fill(im, bx + 1, by + 1, bx + 3, by + min(3, bh), br_dk)
            # Recessed depth tint inside perforation (warm backlit center, cool shaded edges)
            if 2 <= col_idx <= 4 and row_idx == 1:
                _set(im, bx + 2, by + 2, yl_md)
            elif bh == 4:
                _set(im, bx + 2, by + 2, gl_md if (col_idx + row_idx) % 2 == 0 else gl_dk)

    # Crisp concrete sill base (y=13..15)
    _fill(im, 1, 13, 31, 14, wh_top)
    _fill(im, 1, 14, 31, 15, c_sh)
    return im


def make_m086_door_pilotis_lobby_2x1() -> Image.Image:
    """32x16 Brasília / São Paulo sculptural concrete pilotis recessed lobby colonnade."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    c_out = rc("concrete", 0)
    c_lo = rc("concrete", 1)
    c_sh = rc("concrete", 2)
    c_md = rc("concrete", 3)
    cw_md = rc("coolwhite", 3)
    cw_hi = rc("coolwhite", 5)
    wh_top = rc("white", 6)
    st_dk = rc("steel", 1)
    st_md = rc("steel", 4)
    gl_dk = rc("glass", 1)
    gl_md = rc("glass", 3)
    gl_hi = rc("glass", 5)
    gl_lt = rc("glass", 6)
    tl_md = rc("teal", 3)
    tl_hi = rc("teal", 5)
    bl_md = rc("blue", 4)
    yl_hi = rc("yellow", 5)
    cr_hi = rc("cream", 5)
    fo_lo = rc("foliage", 2)
    fo_md = rc("foliage", 4)
    fo_hi = rc("foliage", 5)

    # Cantilevered white concrete entrance canopy slab (y=0..3)
    _fill(im, 1, 0, 31, 3, c_out)
    _fill(im, 1, 0, 31, 1, wh_top)
    _fill(im, 2, 1, 30, 2, cw_hi)
    _fill(im, 2, 2, 30, 3, c_sh)

    # Deeply recessed pilotis lobby cavity (x=2..30, y=3..14)
    _fill(im, 2, 3, 30, 14, c_lo)
    _fill(im, 4, 3, 28, 14, st_dk)

    # Left Athos Bulcão inspired geometric modernist azulejo mosaic lobby wall (x=5..10, y=4..13)
    _fill(im, 5, 4, 10, 13, wh_top)
    for ay in range(4, 13, 3):
        _fill(im, 5, ay, 8, ay + 2, tl_md if ay % 2 == 0 else bl_md)
        _fill(im, 8, ay + 1, 10, min(13, ay + 3), tl_hi if ay % 2 == 0 else tl_md)
    _set(im, 6, 5, wh_top)
    _set(im, 9, 8, bl_md)

    # Central double glass sliding lobby doors with warm sunlit foyer glow (x=10..22, y=4..14)
    _fill(im, 10, 4, 22, 14, st_dk)
    _fill(im, 11, 5, 15, 13, gl_md)
    _fill(im, 17, 5, 21, 13, gl_md)
    # Warm backlit foyer interior behind glass
    _fill(im, 12, 6, 15, 12, cr_hi)
    _fill(im, 12, 7, 14, 11, yl_hi)
    _fill(im, 17, 6, 20, 12, gl_hi)
    _set(im, 18, 6, gl_lt)
    _set(im, 19, 7, gl_lt)
    # Central mullion & vertical stainless door pulls
    _fill(im, 15, 4, 17, 14, st_md)
    _fill(im, 14, 8, 15, 11, wh_top)
    _fill(im, 17, 8, 18, 11, wh_top)

    # Right recessed sidelight with indoor lobby tropical plant (x=22..27, y=4..13)
    _fill(im, 22, 4, 27, 13, gl_dk)
    _fill(im, 23, 5, 26, 12, gl_md)
    _fill(im, 23, 8, 26, 11, fo_md)
    _set(im, 24, 7, fo_hi)
    _set(im, 25, 8, fo_hi)
    _fill(im, 24, 11, 26, 13, fo_lo)

    # Twin sculptural tapered white concrete pilotis columns flanking the lobby
    # Left column (x=1..5, tapering neatly toward base)
    _fill(im, 1, 3, 5, 14, c_out)
    _fill(im, 2, 3, 4, 14, cw_hi)
    _fill(im, 2, 3, 3, 14, wh_top)
    _fill(im, 4, 3, 5, 11, c_md)
    # Right column (x=27..31, tapering neatly toward base)
    _fill(im, 27, 3, 31, 14, c_out)
    _fill(im, 28, 3, 30, 14, cw_md)
    _fill(im, 28, 3, 29, 14, cw_hi)
    _fill(im, 27, 3, 28, 11, c_sh)

    # Grounded terrazzo entrance step flush at bottom row (y=14..16)
    _fill(im, 1, 14, 31, 16, c_out)
    _fill(im, 2, 14, 30, 15, wh_top)
    _fill(im, 2, 15, 30, 16, c_md)
    for sx in (6, 16, 25):
        _set(im, sx, 15, c_sh)
    return im


def make_m086_prop_rooftop_pool_3x2() -> Image.Image:
    """48x32 São Paulo / CDMX rooftop turquoise lap pool, cedar sun deck, loungers & planter."""
    im = Image.new("RGBA", (48, 32), TRANSPARENT)
    c_out = rc("concrete", 0)
    c_lo = rc("concrete", 1)
    c_sh = rc("concrete", 2)
    c_md = rc("concrete", 3)
    cw_hi = rc("coolwhite", 5)
    wh_top = rc("white", 6)
    tl_dk = rc("teal", 1)
    tl_lo = rc("teal", 2)
    tl_md = rc("teal", 3)
    tl_hi = rc("teal", 4)
    tl_lt = rc("teal", 5)
    gl_hi = rc("glass", 5)
    gl_lt = rc("glass", 6)
    cd_lo = rc("cedar", 2)
    cd_md = rc("cedar", 4)
    cd_hi = rc("cedar", 5)
    or_hi = rc("orange", 4)
    rd_hi = rc("red", 4)
    yl_hi = rc("yellow", 5)
    st_md = rc("steel", 4)
    fo_lo = rc("foliage", 2)
    fo_md = rc("foliage", 4)
    fo_hi = rc("foliage", 5)
    pk_hi = rc("pink", 4)

    # 1. Grounded raised 3/4 concrete pool deck plinth (x=2..46, y=3..30)
    _fill(im, 2, 3, 46, 30, c_out)
    _fill(im, 3, 4, 45, 27, cw_hi)
    # Sunlit top coping highlight & 3/4 front riser wall (y=27..29)
    _fill(im, 3, 4, 45, 5, wh_top)
    _fill(im, 3, 26, 45, 27, wh_top)
    _fill(im, 3, 27, 45, 29, c_md)
    _fill(im, 3, 28, 45, 29, c_sh)
    for jx in range(8, 44, 6):
        _set(im, jx, 27, c_lo)
        _set(im, jx, 28, c_lo)

    # 2. Sparkling turquoise lap pool basin (x=5..31, y=6..25)
    _fill(im, 5, 6, 31, 25, c_sh)
    _fill(im, 6, 7, 30, 24, tl_hi)
    # Recessed top & left pool wall shadows under water
    _fill(im, 6, 7, 30, 9, tl_lo)
    _fill(im, 6, 7, 8, 24, tl_lo)
    _fill(im, 6, 7, 30, 8, tl_dk)
    # Subtle underwater lane tiles & lighter sunlit pool zone
    _fill(im, 9, 10, 29, 23, tl_hi)
    _fill(im, 10, 11, 28, 22, tl_lt)
    for lx in (13, 20, 26):
        _fill(im, lx, 10, lx + 1, 23, tl_md)
    # Crisp diagonal water ripple catchlights
    for rx, ry in ((11, 12), (12, 12), (13, 11), (17, 15), (18, 15), (22, 18), (23, 18), (14, 20), (15, 20)):
        _set(im, rx, ry, gl_lt)
        _set(im, rx + 1, ry + 1, gl_hi)
    _set(im, 25, 13, wh_top)
    _set(im, 11, 17, wh_top)

    # Stainless steel pool ladder on right pool coping (x=28..32, y=10..15)
    _fill(im, 28, 10, 32, 11, st_md)
    _fill(im, 28, 14, 32, 15, st_md)
    _set(im, 29, 10, wh_top)
    _set(im, 29, 14, wh_top)
    _fill(im, 29, 11, 30, 14, gl_lt)

    # 3. Warm teak/cedar wooden sun deck (x=32..44, y=6..25)
    _fill(im, 32, 6, 44, 25, cd_md)
    for dy in range(6, 25, 2):
        _fill(im, 32, dy, 44, dy + 1, cd_hi)
        _set(im, 32, dy + 1, cd_lo)
    _fill(im, 32, 6, 33, 25, cd_lo)

    # Twin resort sun-loungers with vibrant cushions (y=7..12 and y=13..18)
    for ly, cush_hi, cush_lo in ((7, or_hi, rd_hi), (13, tl_lt, tl_md)):
        _fill(im, 34, ly, 43, ly + 4, c_out)
        _fill(im, 35, ly + 1, 42, ly + 3, wh_top)
        _fill(im, 36, ly + 1, 41, ly + 3, cush_hi)
        _fill(im, 40, ly + 1, 42, ly + 3, cush_lo)
        # Pillow headrest on right
        _fill(im, 41, ly + 1, 42, ly + 3, yl_hi)
        # Subtle shadow under lounger
        _fill(im, 35, ly + 4, 43, ly + 5, cd_lo)

    # Corner rooftop tropical planter box (x=34..43, y=20..25)
    _fill(im, 34, 20, 43, 25, c_out)
    _fill(im, 35, 21, 42, 24, fo_lo)
    _fill(im, 35, 20, 42, 23, fo_md)
    for fx, fy in ((36, 20), (38, 21), (40, 20), (41, 22)):
        _set(im, fx, fy, fo_hi)
    _set(im, 37, 21, pk_hi)
    _set(im, 40, 21, pk_hi)
    return im


def make_m086_crown_curved_shell_2x2() -> Image.Image:
    """32x32 Niemeyer-inspired sculptural curved thin-shell white concrete roof penthouse."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    c_out = rc("concrete", 0)
    c_lo = rc("concrete", 1)
    c_sh = rc("concrete", 2)
    c_md = rc("concrete", 3)
    cw_md = rc("coolwhite", 3)
    cw_hi = rc("coolwhite", 5)
    wh_top = rc("white", 6)
    st_dk = rc("steel", 1)
    st_md = rc("steel", 3)
    gl_dk = rc("glass", 1)
    gl_md = rc("glass", 3)
    gl_hi = rc("glass", 5)
    gl_lt = rc("glass", 6)
    yl_hi = rc("yellow", 5)
    cr_hi = rc("cream", 5)

    # 1. Sweeping thin parabolic white concrete shell canopy (y=2..14)
    # Arch spans smoothly from center crest (y=2) down to sweeping upturned cantilevered eaves (y=12)
    arch_rows = [
        (2, 11, 21),
        (3, 8, 24),
        (4, 6, 26),
        (5, 4, 28),
        (6, 3, 29),
        (7, 2, 30),
        (8, 1, 31),
        (9, 1, 31),
        (10, 1, 31),
        (11, 2, 30),
    ]
    for y, x0, x1 in arch_rows:
        _fill(im, x0, y, x1, y + 1, c_out)
        for x in range(x0 + 1, x1 - 1):
            if y <= 5:
                col = wh_top if x < 19 else cw_hi
            elif y <= 8:
                col = wh_top if x < 12 else (cw_hi if x < 22 else cw_md)
            else:
                col = cw_hi if x < 10 else (cw_md if x < 20 else c_md)
            _set(im, x, y, col)

    # Carve dramatic curved concave underside vault shadow & glass panorama below shell
    vault_inner = [
        (7, 10, 22),
        (8, 8, 24),
        (9, 6, 26),
        (10, 5, 27),
        (11, 4, 28),
    ]
    for y, x0, x1 in vault_inner:
        _fill(im, x0, y, x1, y + 1, c_sh if y <= 8 else c_lo)

    # 2. Recessed panoramic glass penthouse pavilion gallery (x=4..28, y=10..26)
    _fill(im, 4, 11, 28, 26, c_out)
    _fill(im, 5, 11, 27, 25, gl_dk)
    # Three luminous floor-to-ceiling panoramic glass bays
    for gx0, gx1, lit in ((7, 12, False), (13, 19, True), (20, 25, False)):
        _fill(im, gx0, 12, gx1, 25, gl_md)
        if lit:
            _fill(im, gx0 + 1, 14, gx1 - 1, 24, cr_hi)
            _fill(im, gx0 + 1, 16, gx1 - 1, 23, yl_hi)
            # Soft cyan glass reflection over warm penthouse interior
            _fill(im, gx0, 12, gx1, 14, gl_hi)
            _set(im, gx0 + 1, 15, gl_lt)
        else:
            _fill(im, gx0, 12, gx1, 14, gl_dk)
            _set(im, gx0 + 1, 16, gl_hi)
            _set(im, gx0 + 2, 15, gl_lt)
            _set(im, gx0 + 3, 19, gl_hi)
    # Crisp vertical steel mullions & transom bar
    _fill(im, 12, 11, 13, 25, st_md)
    _fill(im, 19, 11, 20, 25, st_md)
    _fill(im, 6, 18, 26, 19, st_dk)

    # Twin sculptural angled white concrete V-struts flanking the glass gallery
    for sx, bright in ((4, True), (26, False)):
        _fill(im, sx, 10, sx + 3, 26, c_out)
        _fill(im, sx + 1, 10, sx + 2, 26, wh_top if bright else cw_hi)
        _set(im, sx + 2 if bright else sx, 11, cw_hi if bright else c_md)

    # 3. Grounded concrete penthouse terrace plinth (x=2..30, y=25..31)
    _fill(im, 2, 25, 30, 31, c_out)
    _fill(im, 3, 26, 29, 27, wh_top)
    _fill(im, 3, 27, 29, 29, cw_hi)
    _fill(im, 3, 29, 29, 30, c_md)
    for rx in (7, 15, 23):
        _fill(im, rx, 27, rx + 2, 30, c_sh)
    return im


def make_m086_win_tropical_balc_2x1() -> Image.Image:
    """32x16 Cantilevered modernist concrete balcony with sliding glass & lush tropical planter."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    c_out = rc("concrete", 0)
    c_sh = rc("concrete", 2)
    c_md = rc("concrete", 3)
    cw_hi = rc("coolwhite", 5)
    wh_top = rc("white", 6)
    st_dk = rc("steel", 1)
    st_md = rc("steel", 4)
    gl_dk = rc("glass", 1)
    gl_md = rc("glass", 3)
    gl_hi = rc("glass", 5)
    gl_lt = rc("glass", 6)
    yl_hi = rc("yellow", 5)
    cr_hi = rc("cream", 5)
    fo_dk = rc("foliage", 1)
    fo_lo = rc("foliage", 2)
    fo_md = rc("foliage", 4)
    fo_hi = rc("foliage", 5)
    fo_lt = rc("foliage", 6)
    pk_hi = rc("pink", 4)
    or_hi = rc("orange", 4)

    # 1. Upper cantilevered balcony ceiling slab (x=1..31, y=0..2)
    _fill(im, 1, 0, 31, 15, c_out)
    _fill(im, 1, 0, 31, 1, wh_top)
    _fill(im, 2, 1, 30, 2, c_sh)

    # 2. Recessed sliding glass terrace doors (x=2..30, y=2..12)
    _fill(im, 2, 2, 30, 12, st_dk)
    # Left lit living-room glass door pane (x=3..14)
    _fill(im, 3, 3, 14, 11, gl_md)
    _fill(im, 4, 4, 13, 10, cr_hi)
    _fill(im, 5, 5, 12, 9, yl_hi)
    _set(im, 4, 4, gl_lt)
    _set(im, 5, 4, gl_hi)
    # Right reflective sky glass door pane (x=15..29)
    _fill(im, 15, 3, 29, 11, gl_dk)
    _fill(im, 16, 3, 28, 10, gl_md)
    _set(im, 17, 4, gl_lt)
    _set(im, 18, 5, gl_hi)
    _set(im, 21, 4, gl_hi)
    # Center sliding frame mullion
    _fill(im, 14, 2, 15, 11, st_md)

    # 3. Sleek glass & steel balcony balustrade on left (x=2..17, y=8..12)
    _fill(im, 2, 8, 17, 9, st_md)
    _fill(im, 2, 9, 17, 12, gl_hi)
    _fill(im, 3, 10, 16, 12, gl_md)
    for bx in (2, 7, 12, 16):
        _fill(im, bx, 8, bx + 1, 12, st_dk)
    _set(im, 4, 9, gl_lt)
    _set(im, 9, 9, gl_lt)

    # 4. Integrated concrete planter box + cascading tropical foliage on right (x=16..30, y=5..13)
    _fill(im, 16, 9, 30, 13, c_out)
    _fill(im, 17, 10, 29, 12, cw_hi)
    # Lush monstera / philodendron foliage spilling over planter lip
    _fill(im, 16, 7, 30, 11, fo_dk)
    _fill(im, 17, 6, 29, 10, fo_lo)
    _fill(im, 18, 5, 28, 9, fo_md)
    for lx, ly in ((18, 6), (20, 5), (22, 6), (25, 5), (27, 6), (21, 8), (26, 8)):
        _set(im, lx, ly, fo_hi)
    for lx, ly in ((20, 5), (25, 5), (23, 7)):
        _set(im, lx, ly, fo_lt)
    # Vibrant tropical bougainvillea & heliconia blooms
    _set(im, 19, 7, pk_hi)
    _set(im, 24, 6, pk_hi)
    _set(im, 27, 7, or_hi)
    _set(im, 22, 9, fo_hi)

    # 5. Bold cantilevered white concrete balcony floor slab (x=1..31, y=12..15)
    _fill(im, 1, 12, 31, 13, wh_top)
    _fill(im, 1, 13, 31, 14, cw_hi)
    _fill(im, 1, 14, 31, 15, c_sh)
    _fill(im, 2, 14, 30, 15, c_md)
    return im


def build_bespoke_parts() -> list[Path]:
    creators = {
        "m086_win_copan_brise_2x1": make_m086_win_copan_brise_2x1,
        "m086_win_cobogo_screen_2x1": make_m086_win_cobogo_screen_2x1,
        "m086_door_pilotis_lobby_2x1": make_m086_door_pilotis_lobby_2x1,
        "m086_prop_rooftop_pool_3x2": make_m086_prop_rooftop_pool_3x2,
        "m086_crown_curved_shell_2x2": make_m086_crown_curved_shell_2x2,
        "m086_win_tropical_balc_2x1": make_m086_win_tropical_balc_2x1,
    }
    saved: list[Path] = []
    for pid, fn in creators.items():
        im = fn()
        _assert_single_8conn(im, pid)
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
# 20 Distinct São Paulo / Brasília / CDMX / Medellín Modernist Buildings
# ---------------------------------------------------------------------------

def build_specs() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. São Paulo Copan-Style Brise-Soleil Slab Complex (14x12)
    buildings.append({
        "id": "m086_sp_copan_brise_slab",
        "nameKo": "상파울루 코판풍 브리즈솔레이 대형 주상복합",
        "nameEn": "São Paulo Copan-Style Brise-Soleil Slab Complex",
        "category": "mixed_use",
        "style": "latam-copan-brise",
        "interior": "apartment_lobby",
        "width": 14,
        "height": 12,
        "doorEvents": [
            {"x": 1, "y": 11, "w": 2, "h": 1},
            {"x": 6, "y": 11, "w": 2, "h": 1},
            {"x": 11, "y": 11, "w": 2, "h": 1},
        ],
        "tags": [
            "country:br", "상파울루", "브라질", "코판", "브리즈솔레이", "모더니즘", "주상복합", "아파트",
            "sao-paulo", "brazil", "copan", "niemeyer", "brise-soleil", "modernist", "slab", "mixed-use", "apartment",
        ],
        "stamps": [
            # Tall central curved-penthouse Copan slab (x=2..12, y=0..12)
            deck("la_deck_modern", 2, 0, 10, 2),
            *wall_rows("la_wall_modern", 2, 2, 10, 10, ground_row=False),
            # Flanking lower commercial podium wings (x=0..2 and x=12..14, y=4..10)
            deck("la_deck_modern", 0, 4, 2, 2),
            *wall_rows("gl_wall_civic_white", 0, 6, 10, 2, ground_row=False),
            deck("la_deck_modern", 12, 4, 2, 2),
            *wall_rows("gl_wall_civic_white", 12, 6, 10, 2, ground_row=False),
            # Unified full-width ground-floor commercial podium gallery (x=0..14, y=10..12)
            *wall_rows("gl_wall_civic_white", 0, 10, 12, 14, ground_row=True),
            # Grounded sculptural curved concrete penthouse + rooftop lap pool on top slab
            p("m086_crown_curved_shell_2x2", 3, 0),
            p("m086_prop_rooftop_pool_3x2", 6, 0),
            p("la_prop_hvac", 10, 0),
            # Continuous horizontal Copan brise-soleil ribbon bands across floors y=3..8
            *[p("m086_win_copan_brise_2x1", x, y) for y in (3, 5, 7) for x in (3, 5, 7, 9)],
            # Tropical planter balconies & cobogó accents on transition floor y=9
            p("m086_win_cobogo_screen_2x1", 3, 9),
            p("m086_win_tropical_balc_2x1", 6, 9),
            p("m086_win_cobogo_screen_2x1", 9, 9),
            # Side wing brise windows
            p("la_win_brise", 0, 7),
            p("la_win_brise", 13, 7),
            p("la_win_brise", 0, 9),
            p("la_win_brise", 13, 9),
            # Commercial arcade awnings & triple ground-floor portals
            p("la_awning_teal_2x1", 1, 10),
            p("la_awning_orange_2x1", 11, 10),
            p("la_door_glass_2x1", 1, 11),
            p("la_win_shop_2x1", 3, 11),
            p("m086_door_pilotis_lobby_2x1", 6, 11),
            p("la_win_shop_2x1", 9, 11),
            p("la_door_glass_2x1", 11, 11),
        ],
    })

    # 2. Brasília Superquadra Pilotis Modernist Block (13x9)
    buildings.append({
        "id": "m086_brasilia_superquadra_pilotis",
        "nameKo": "브라질리아 수페르콰드라 필로티 모더니즘 아파트",
        "nameEn": "Brasília Superquadra Pilotis Modernist Block",
        "category": "residential",
        "style": "latam-brasilia-superquadra",
        "interior": "apartment",
        "width": 13,
        "height": 9,
        "doorEvents": [
            {"x": 2, "y": 8, "w": 2, "h": 1},
            {"x": 9, "y": 8, "w": 2, "h": 1},
        ],
        "tags": [
            "country:br", "브라질리아", "브라질", "수페르콰드라", "필로티", "코보고", "브리즈솔레이", "아파트",
            "brasilia", "brazil", "superquadra", "pilotis", "cobogo", "brise-soleil", "modernist", "apartment",
        ],
        "stamps": [
            deck("la_deck_modern", 0, 0, 13, 2),
            *wall_rows("gl_wall_civic_white", 0, 2, 7, 13, ground_row=False),
            *wall_rows("la_wall_modern", 0, 7, 9, 13, ground_row=True),
            # Grounded Niemeyer curved shell + solar array + mechanical unit on deck
            p("m086_crown_curved_shell_2x2", 5, 0),
            p("la_prop_solar_2x1", 1, 0),
            p("la_prop_solar_2x1", 9, 0),
            p("la_prop_hvac", 11, 1),
            # Rhythmic Superquadra facade alternating Copan brise and terracotta cobogó screens
            p("m086_win_copan_brise_2x1", 1, 3),
            p("m086_win_cobogo_screen_2x1", 4, 3),
            p("m086_win_copan_brise_2x1", 7, 3),
            p("m086_win_cobogo_screen_2x1", 10, 3),
            p("m086_win_tropical_balc_2x1", 1, 5),
            p("m086_win_copan_brise_2x1", 4, 5),
            p("m086_win_tropical_balc_2x1", 7, 5),
            p("m086_win_copan_brise_2x1", 10, 5),
            # Ground-floor shaded pilotis colonnade with twin lobbies & cobogó garden bays
            p("m086_door_pilotis_lobby_2x1", 2, 8),
            p("m086_win_cobogo_screen_2x1", 5, 8),
            p("la_win_brise", 7, 8),
            p("m086_door_pilotis_lobby_2x1", 9, 8),
        ],
    })

    # 3. CDMX Condesa Tropical Terrace Modernist Apartment (10x10)
    buildings.append({
        "id": "m086_cdmx_condesa_terrace_apt",
        "nameKo": "CDMX 콘데사 열대 테라스 모더니즘 아파트",
        "nameEn": "CDMX Condesa Tropical Terrace Modernist Apartment",
        "category": "mixed_use",
        "style": "latam-cdmx-condesa",
        "interior": "apartment",
        "width": 10,
        "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 6, "y": 9, "w": 2, "h": 1},
        ],
        "tags": [
            "country:mx", "멕시코시티", "CDMX", "콘데사", "바라간", "테라스아파트", "열대모더니즘", "주상복합",
            "mexico", "cdmx", "condesa", "barragan", "terrace", "rooftop-pool", "planter-balcony", "apartment",
        ],
        "stamps": [
            # Left taller Barragán rose-pink modernist stair & studio tower (x=0..4, y=0..10)
            deck("la_deck_terra", 0, 0, 4, 2),
            *wall_rows("la_wall_pink", 0, 2, 7, 4, ground_row=False),
            *wall_rows("gl_wall_sandstone", 0, 7, 10, 4, ground_row=True),
            # Right stepped travertine & concrete apartment wing with rooftop pool deck (x=4..10, y=2..10)
            deck("la_deck_modern", 4, 2, 6, 2),
            *wall_rows("gl_wall_sandstone", 4, 4, 10, 6, ground_row=True),
            # Rooftop pool & bougainvillea trellis grounded cleanly on solid decks
            p("la_prop_bougainvillea_2x1", 1, 0),
            p("la_prop_tinaco_1x1", 3, 1),
            p("m086_prop_rooftop_pool_3x2", 5, 2),
            p("la_prop_bougainvillea_2x1", 8, 2),
            # Tropical planter balconies & cobogó screens
            p("m086_win_cobogo_screen_2x1", 1, 3),
            p("m086_win_tropical_balc_2x1", 1, 5),
            p("m086_win_tropical_balc_2x1", 5, 5),
            p("la_win_brise", 8, 5),
            p("m086_win_copan_brise_2x1", 5, 7),
            p("la_win_casement_lit", 8, 7),
            p("la_win_casement_lit", 1, 7),
            # Ground-floor pilotis lobby + Condesa sidewalk cafe
            p("la_awning_orange_2x1", 6, 8),
            p("m086_door_pilotis_lobby_2x1", 1, 9),
            p("la_win_shop_2x1", 4, 9),
            p("la_door_cantina_2x1", 6, 9),
        ],
    })

    # 4. São Paulo Avenida Paulista Podium & Helipad Tower (12x13)
    buildings.append({
        "id": "m086_sp_paulista_podium_tower",
        "nameKo": "상파울루 파울리스타 주상복합 헬리패드 타워",
        "nameEn": "São Paulo Avenida Paulista Podium & Helipad Tower",
        "category": "mixed_use",
        "style": "latam-sp-paulista-tower",
        "interior": "office_lobby",
        "width": 12,
        "height": 13,
        "doorEvents": [
            {"x": 1, "y": 12, "w": 2, "h": 1},
            {"x": 5, "y": 12, "w": 2, "h": 1},
            {"x": 9, "y": 12, "w": 2, "h": 1},
        ],
        "tags": [
            "country:br", "상파울루", "파울리스타", "주상복합", "타워", "헬리패드", "브리즈솔레이", "고층빌딩",
            "sao-paulo", "brazil", "avenida-paulista", "podium-tower", "helipad", "mixed-use", "high-rise",
        ],
        "stamps": [
            # Tall sleek modernist shaft (x=2..10, y=0..10) with 3-row roof deck for helipad
            deck("la_deck_modern", 2, 0, 8, 3),
            *wall_rows("la_wall_glass", 2, 3, 9, 8, ground_row=False),
            *wall_rows("la_wall_modern", 2, 9, 10, 8, ground_row=False),
            # Wide commercial podium roof wings (x=0..2 and x=10..12, y=8..10) + unified base (y=10..13)
            deck("la_deck_conc", 0, 8, 2, 2),
            deck("la_deck_conc", 10, 8, 2, 2),
            *wall_rows("la_wall_modern", 0, 10, 13, 12, ground_row=True),
            # São Paulo trademark rooftop helipad + mechanical penthouse on solid 8x3 deck
            p("gl_prop_helipad_3x3", 4, 0),
            p("la_prop_hvac", 2, 1),
            p("la_prop_antenna", 8, 0),
            # Horizontal brise-soleil & ribbon bands up the tower
            *[p("m086_win_copan_brise_2x1", x, y) for y in (4, 6) for x in (3, 5, 7)],
            p("m086_win_tropical_balc_2x1", 3, 8),
            p("m086_win_tropical_balc_2x1", 7, 8),
            p("gl_win_ribbon", 5, 8),
            p("gl_win_ribbon", 6, 8),
            # Podium mezzanine & signage
            p("m086_win_cobogo_screen_2x1", 3, 10),
            p("gl_sign_civic_2x1", 5, 10),
            p("m086_win_cobogo_screen_2x1", 7, 10),
            p("la_win_brise", 0, 10),
            p("la_win_brise", 11, 10),
            # Ground-floor avenue retail + central pilotis lobby
            p("la_door_glass_2x1", 1, 12),
            p("la_win_shop_2x1", 3, 12),
            p("m086_door_pilotis_lobby_2x1", 5, 12),
            p("la_win_shop_2x1", 7, 12),
            p("la_door_glass_2x1", 9, 12),
        ],
    })

    # 5. Medellín El Poblado Red-Brick Cobogó Terrace Condo (11x11)
    buildings.append({
        "id": "m086_medellin_poblado_brick_condo",
        "nameKo": "메데인 엘포블라도 적벽돌 코보고 테라스 콘도",
        "nameEn": "Medellín El Poblado Red-Brick Cobogó Terrace Condo",
        "category": "residential",
        "style": "latam-medellin-brick-modern",
        "interior": "apartment",
        "width": 11,
        "height": 11,
        "doorEvents": [
            {"x": 1, "y": 10, "w": 2, "h": 1},
            {"x": 7, "y": 10, "w": 2, "h": 1},
        ],
        "tags": [
            "country:co", "메데인", "콜롬비아", "적벽돌", "코보고", "테라스콘도", "열대발코니", "모더니즘",
            "medellin", "colombia", "el-poblado", "brick-modernism", "cobogo", "planter-balcony", "rooftop-pool", "condo",
        ],
        "stamps": [
            # Tall left brick-modernist apartment tower (x=0..6, y=0..11)
            deck("la_deck_conc", 0, 0, 6, 2),
            *wall_rows("la_wall_brick", 0, 2, 11, 6, ground_row=True),
            # Stepped right garden terrace wing with rooftop pool (x=6..11, y=3..11)
            deck("la_deck_conc", 6, 3, 5, 2),
            *wall_rows("la_wall_brick", 6, 5, 11, 5, ground_row=True),
            # Grounded skylight + rooftop pool + tropical bougainvillea
            p("gl_prop_skylight_2x1", 1, 0),
            p("la_prop_solar_2x1", 3, 0),
            p("m086_prop_rooftop_pool_3x2", 7, 3),
            # Alternating tropical planter balconies & terracotta cobogó breeze screens
            p("m086_win_tropical_balc_2x1", 1, 3),
            p("m086_win_cobogo_screen_2x1", 3, 3),
            p("m086_win_cobogo_screen_2x1", 1, 5),
            p("m086_win_tropical_balc_2x1", 3, 5),
            p("m086_win_tropical_balc_2x1", 7, 6),
            p("la_win_brise", 9, 6),
            p("m086_win_copan_brise_2x1", 1, 7),
            p("m086_win_tropical_balc_2x1", 3, 7),
            p("m086_win_cobogo_screen_2x1", 7, 8),
            p("la_win_casement_lit", 9, 8),
            # Ground-floor pilotis entrance & garden terrace lounge (cleanly inside each brick wing)
            p("m086_door_pilotis_lobby_2x1", 1, 10),
            p("m086_win_cobogo_screen_2x1", 3, 10),
            p("la_door_glass_2x1", 7, 10),
            p("la_win_brise", 9, 10),
        ],
    })

    # 6. São Paulo Higienópolis Mid-Rise Brise-Soleil Residence (9x11)
    buildings.append({
        "id": "m086_sp_higienopolis_brise_residence",
        "nameKo": "상파울루 이지에노폴리스 브리즈솔레이 중층 아파트",
        "nameEn": "São Paulo Higienópolis Mid-Rise Brise-Soleil Residence",
        "category": "residential",
        "style": "latam-sp-higienopolis",
        "interior": "apartment",
        "width": 9,
        "height": 11,
        "doorEvents": [{"x": 4, "y": 10, "w": 2, "h": 1}],
        "tags": [
            "country:br", "상파울루", "이지에노폴리스", "브리즈솔레이", "필로티", "중층아파트", "모더니즘",
            "sao-paulo", "brazil", "higienopolis", "mid-rise", "brise-soleil", "pilotis", "curved-roof", "apartment",
        ],
        "stamps": [
            deck("la_deck_modern", 0, 0, 9, 2),
            *wall_rows("gl_wall_civic_white", 0, 2, 9, 9, ground_row=False),
            *wall_rows("la_wall_modern", 0, 9, 11, 9, ground_row=True),
            # Sculptural curved rooftop pavilion + solar panel
            p("m086_crown_curved_shell_2x2", 3, 0),
            p("la_prop_solar_2x1", 1, 0),
            p("la_prop_bougainvillea_2x1", 6, 0),
            # Iconic Higienópolis rhythmic brise-soleil & planter balcony grid
            p("m086_win_copan_brise_2x1", 1, 3),
            p("m086_win_tropical_balc_2x1", 4, 3),
            p("la_win_brise", 7, 3),
            p("m086_win_tropical_balc_2x1", 1, 5),
            p("m086_win_copan_brise_2x1", 4, 5),
            p("la_win_brise", 7, 5),
            p("m086_win_copan_brise_2x1", 1, 7),
            p("m086_win_tropical_balc_2x1", 4, 7),
            p("la_win_brise", 7, 7),
            # Ground-floor pilotis colonnade flanked by cobogó lobby screen & brise bay
            p("m086_win_cobogo_screen_2x1", 1, 10),
            p("m086_door_pilotis_lobby_2x1", 4, 10),
            p("la_win_brise", 7, 10),
        ],
    })

    # 7. CDMX Polanco Brutalist Concrete Loft Block (10x9)
    buildings.append({
        "id": "m086_cdmx_polanco_brutalist_loft",
        "nameKo": "CDMX 폴랑코 노출콘크리트 브루탈리즘 로프트",
        "nameEn": "CDMX Polanco Brutalist Concrete Loft Block",
        "category": "residential",
        "style": "latam-cdmx-brutalist",
        "interior": "loft",
        "width": 10,
        "height": 9,
        "doorEvents": [
            {"x": 1, "y": 8, "w": 2, "h": 1},
            {"x": 7, "y": 8, "w": 2, "h": 1},
        ],
        "tags": [
            "country:mx", "멕시코시티", "CDMX", "폴랑코", "브루탈리즘", "노출콘크리트", "로프트", "아파트",
            "mexico", "cdmx", "polanco", "brutalist", "concrete", "loft", "studio", "apartment",
        ],
        "stamps": [
            # Taller left brutalist concrete loft block (x=0..6, y=0..9)
            deck("gl_deck_conc", 0, 0, 6, 2),
            *wall_rows("gl_wall_panelka", 0, 2, 9, 6, ground_row=True),
            # Stepped right brutalist terrace annex (x=6..10, y=2..9)
            deck("gl_deck_conc", 6, 2, 4, 2),
            *wall_rows("gl_wall_panelka", 6, 4, 9, 4, ground_row=True),
            # Grounded skylights, hvac, and contrasting lush bougainvillea on brutalist concrete
            p("gl_prop_skylight_2x1", 1, 0),
            p("la_prop_hvac", 4, 0),
            p("la_prop_bougainvillea_2x1", 7, 2),
            # Oversized brutalist studio glazing + Copan horizontal sun-breakers
            p("gl_win_factory_2x1", 1, 3),
            p("m086_win_copan_brise_2x1", 3, 3),
            p("m086_win_tropical_balc_2x1", 1, 5),
            p("gl_win_factory_2x1", 3, 5),
            p("m086_win_copan_brise_2x1", 7, 5),
            p("m086_win_cobogo_screen_2x1", 7, 7),
            # Ground-floor civic brutalist portal + loft garage shutter
            p("gl_door_civic_2x1", 1, 8),
            p("gl_win_factory_2x1", 4, 8),
            p("gl_door_loading_2x1", 7, 8),
        ],
    })

    # 8. Brasília Cobogó Terracotta Screen Mid-Rise (8x9)
    buildings.append({
        "id": "m086_brasilia_cobogo_gallery_apt",
        "nameKo": "브라질리아 코보고 테라코타 격자 중층 아파트",
        "nameEn": "Brasília Cobogó Terracotta Screen Mid-Rise",
        "category": "residential",
        "style": "latam-brasilia-cobogo",
        "interior": "apartment",
        "width": 8,
        "height": 9,
        "doorEvents": [{"x": 3, "y": 8, "w": 2, "h": 1}],
        "tags": [
            "country:br", "브라질리아", "코보고", "테라코타", "격자벽", "필로티", "중층아파트",
            "brasilia", "brazil", "cobogo", "breeze-block", "terracotta", "mid-rise", "apartment",
        ],
        "stamps": [
            deck("la_deck_modern", 0, 0, 8, 2),
            *wall_rows("gl_wall_civic_white", 0, 2, 9, 8, ground_row=True),
            # Mechanical elevator penthouse & solar array grounded on solid deck
            p("gl_prop_penthouse_2x2", 5, 0),
            p("la_prop_solar_2x1", 1, 0),
            # Signature checkerboard cobogó breeze-block & brise-soleil facade
            p("m086_win_cobogo_screen_2x1", 1, 3),
            p("m086_win_copan_brise_2x1", 4, 3),
            p("la_win_brise", 6, 3),
            p("m086_win_tropical_balc_2x1", 1, 5),
            p("m086_win_cobogo_screen_2x1", 4, 5),
            p("la_win_casement_lit", 6, 5),
            p("m086_win_cobogo_screen_2x1", 1, 7),
            p("la_win_brise", 4, 7),
            p("la_win_brise", 6, 7),
            # Ground-floor pilotis colonnade lobby
            p("la_win_brise", 1, 8),
            p("m086_door_pilotis_lobby_2x1", 3, 8),
            p("la_win_brise", 6, 8),
        ],
    })

    # 9. São Paulo Pinheiros Mixed-Use Cafe & Loft Building (11x10)
    buildings.append({
        "id": "m086_sp_pinheiros_mixed_podium",
        "nameKo": "상파울루 피녜이루스 주상복합 카페·로프트 빌딩",
        "nameEn": "São Paulo Pinheiros Mixed-Use Cafe & Loft Building",
        "category": "mixed_use",
        "style": "latam-sp-pinheiros",
        "interior": "cafe",
        "width": 11,
        "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 8, "y": 9, "w": 2, "h": 1},
        ],
        "tags": [
            "country:br", "상파울루", "피녜이루스", "주상복합", "카페", "로프트", "루프탑풀", "적벽돌",
            "sao-paulo", "brazil", "pinheiros", "mixed-use", "podium", "cafe", "loft", "rooftop-pool",
        ],
        "stamps": [
            # Set-back upper modernist concrete loft block (x=2..9, y=0..7)
            deck("la_deck_modern", 2, 0, 7, 2),
            *wall_rows("la_wall_modern", 2, 2, 7, 7, ground_row=False),
            # Flanking 2-wide terracotta podium terrace ears (x=0..2 and x=9..11, y=5..7, zero overlap)
            deck("la_deck_terra", 0, 5, 2, 2),
            deck("la_deck_terra", 9, 5, 2, 2),
            # Full-width brick commercial/cafe podium base (x=0..11, y=7..10)
            *wall_rows("la_wall_brick", 0, 7, 10, 11, ground_row=True),
            # Rooftop pool & skylight cleanly grounded on upper 7x2 deck
            p("m086_prop_rooftop_pool_3x2", 2, 0),
            p("gl_prop_skylight_2x1", 6, 0),
            # Upper loft facades cleanly inside x=2..9
            p("m086_win_copan_brise_2x1", 3, 3),
            p("m086_win_tropical_balc_2x1", 6, 3),
            p("m086_win_tropical_balc_2x1", 3, 5),
            p("m086_win_copan_brise_2x1", 6, 5),
            # Brick podium mezzanine signage & awnings
            p("la_sign_cantina_2x1", 4, 7),
            p("la_win_casement_lit", 1, 7),
            p("la_win_casement_lit", 8, 7),
            p("la_awning_orange_2x1", 1, 8),
            p("la_awning_teal_2x1", 4, 8),
            p("la_awning_orange_2x1", 8, 8),
            # Ground-floor Pinheiros cafe + residential lobby
            p("la_door_cantina_2x1", 1, 9),
            p("la_win_shop_2x1", 4, 9),
            p("la_door_glass_2x1", 8, 9),
        ],
    })

    # 10. CDMX Roma Norte Barragán Color-Block Modernist Condo (7x9)
    buildings.append({
        "id": "m086_cdmx_roma_barragan_condo",
        "nameKo": "CDMX 로마노르테 바라간 컬러 모더니즘 콘도",
        "nameEn": "CDMX Roma Norte Barragán Color-Block Modernist Condo",
        "category": "residential",
        "style": "latam-cdmx-barragan",
        "interior": "apartment",
        "width": 7,
        "height": 9,
        "doorEvents": [{"x": 2, "y": 8, "w": 2, "h": 1}],
        "tags": [
            "country:mx", "멕시코시티", "CDMX", "로마노르테", "바라간", "컬러블록", "부티크콘도", "모더니즘",
            "mexico", "cdmx", "roma-norte", "barragan", "color-block", "pink", "yellow", "boutique-condo",
        ],
        "stamps": [
            # Left rose-pink sculptural tower (x=0..4, y=0..9)
            deck("la_deck_terra", 0, 0, 4, 2),
            *wall_rows("la_wall_pink", 0, 2, 9, 4, ground_row=True),
            # Interlocking warm ochre-yellow stepped terrace block (x=4..7, y=2..9)
            deck("la_deck_terra", 4, 2, 3, 2),
            *wall_rows("la_wall_yellow", 4, 4, 9, 3, ground_row=True),
            # Grounded rooftop bougainvillea & classic Mexican tinaco
            p("la_prop_bougainvillea_2x1", 1, 0),
            p("la_prop_tinaco_1x1", 5, 2),
            # Geometric openings & tropical balcony
            p("m086_win_cobogo_screen_2x1", 1, 3),
            p("m086_win_tropical_balc_2x1", 1, 5),
            p("la_win_brise", 5, 5),
            p("la_win_casement_lit", 5, 7),
            p("la_win_brise", 1, 7),
            # Ground-floor modernist pilotis entry
            p("m086_door_pilotis_lobby_2x1", 2, 8),
            p("la_win_casement_lit", 5, 8),
        ],
    })

    # 11. São Paulo Itaim Bibi Rooftop-Pool Modern Condo Tower (10x13)
    buildings.append({
        "id": "m086_sp_itaim_rooftop_pool_tower",
        "nameKo": "상파울루 이타임비비 루프탑풀 모던 콘도타워",
        "nameEn": "São Paulo Itaim Bibi Rooftop-Pool Modern Condo Tower",
        "category": "residential",
        "style": "latam-sp-luxury-condo",
        "interior": "luxury_apartment",
        "width": 10,
        "height": 13,
        "doorEvents": [{"x": 4, "y": 12, "w": 2, "h": 1}],
        "tags": [
            "country:br", "상파울루", "이타임비비", "루프탑풀", "콘도타워", "고급아파트", "곡면지붕",
            "sao-paulo", "brazil", "itaim-bibi", "rooftop-pool", "condo-tower", "luxury-condo", "curved-roof",
        ],
        "stamps": [
            # Full-height luxury condo tower with expansive 10x3 rooftop sky-club deck
            deck("la_deck_modern", 0, 0, 10, 3),
            *wall_rows("la_wall_modern", 0, 3, 11, 3, ground_row=False),
            *wall_rows("la_wall_glass", 3, 3, 11, 4, ground_row=False),
            *wall_rows("la_wall_modern", 7, 3, 11, 3, ground_row=False),
            *wall_rows("gl_wall_civic_white", 0, 11, 13, 10, ground_row=True),
            # Rooftop resort sky-club: turquoise lap pool + Niemeyer curved lounge shell
            p("m086_prop_rooftop_pool_3x2", 1, 0),
            p("m086_crown_curved_shell_2x2", 7, 0),
            p("la_prop_bougainvillea_2x1", 4, 1),
            # Stacked vertical balcony & brise rhythm across 4 residential double-tiers
            *[p("m086_win_copan_brise_2x1", 1, y) for y in (4, 6, 8, 10)],
            *[p("m086_win_tropical_balc_2x1", 4, y) for y in (4, 6, 8)],
            *[p("m086_win_copan_brise_2x1", 7, y) for y in (4, 6, 8, 10)],
            p("m086_win_cobogo_screen_2x1", 4, 10),
            # Ground-floor grand pilotis lobby flanked by glazed lounge vitrines
            p("la_win_shop_2x1", 1, 12),
            p("m086_door_pilotis_lobby_2x1", 4, 12),
            p("la_win_shop_2x1", 7, 12),
        ],
    })

    # 12. CDMX Reforma Mixed-Use Brise-Soleil Tower (13x11)
    buildings.append({
        "id": "m086_cdmx_reforma_mixed_slab",
        "nameKo": "CDMX 레포르마 주상복합 브리즈솔레이 타워",
        "nameEn": "CDMX Reforma Mixed-Use Brise-Soleil Tower",
        "category": "mixed_use",
        "style": "latam-cdmx-reforma",
        "interior": "office_lobby",
        "width": 13,
        "height": 11,
        "doorEvents": [
            {"x": 1, "y": 10, "w": 2, "h": 1},
            {"x": 5, "y": 10, "w": 2, "h": 1},
            {"x": 10, "y": 10, "w": 2, "h": 1},
        ],
        "tags": [
            "country:mx", "멕시코시티", "CDMX", "레포르마", "주상복합", "브리즈솔레이", "오피스타워",
            "mexico", "cdmx", "reforma", "mixed-use", "brise-soleil", "podium-tower", "office",
        ],
        "stamps": [
            # Tall left modernist residential-office slab (x=0..9, y=0..11)
            deck("la_deck_modern", 0, 0, 9, 2),
            *wall_rows("la_wall_modern", 0, 2, 8, 9, ground_row=False),
            *wall_rows("gl_wall_sandstone", 0, 8, 11, 9, ground_row=True),
            # Right stepped reflective glass commercial annex (x=9..13, y=3..11)
            deck("gl_deck_steel", 9, 3, 4, 2),
            *wall_rows("la_wall_glass", 9, 5, 8, 4, ground_row=False),
            *wall_rows("gl_wall_sandstone", 9, 8, 11, 4, ground_row=True),
            # Grounded cooling tower, skylight, and satellite dish on solid decks
            p("gl_prop_cooling_tower_2x2", 1, 0),
            p("gl_prop_skylight_2x1", 4, 0),
            p("la_prop_antenna", 7, 0),
            p("la_prop_solar_2x1", 10, 3),
            # Horizontal brise-soleil & ribbon bands across the slab
            *[p("m086_win_copan_brise_2x1", x, y) for y in (3, 5) for x in (1, 3, 6)],
            p("m086_win_tropical_balc_2x1", 1, 7),
            p("m086_win_cobogo_screen_2x1", 4, 7),
            p("m086_win_tropical_balc_2x1", 6, 7),
            p("gl_win_ribbon", 10, 6),
            p("gl_win_ribbon", 11, 6),
            p("gl_win_ribbon", 10, 8),
            p("gl_win_ribbon", 11, 8),
            # Travertine podium & triple street entrances
            p("gl_sign_civic_2x1", 5, 9),
            p("la_awning_teal_2x1", 10, 9),
            p("la_door_glass_2x1", 1, 10),
            p("la_win_shop_2x1", 3, 10),
            p("m086_door_pilotis_lobby_2x1", 5, 10),
            p("la_win_shop_2x1", 7, 10),
            p("gl_door_terminal_2x1", 10, 10),
        ],
    })

    # 13. São Paulo Jardins Sculptural Shell Penthouse Condo (9x12)
    buildings.append({
        "id": "m086_sp_jardins_curved_penthouse",
        "nameKo": "상파울루 자르징스 곡면 쉘 펜트하우스 콘도",
        "nameEn": "São Paulo Jardins Sculptural Shell Penthouse Condo",
        "category": "residential",
        "style": "latam-sp-jardins",
        "interior": "penthouse_condo",
        "width": 9,
        "height": 12,
        "doorEvents": [{"x": 4, "y": 11, "w": 2, "h": 1}],
        "tags": [
            "country:br", "상파울루", "자르징스", "니마이어", "곡면지붕", "펜트하우스", "콘도", "열대발코니",
            "sao-paulo", "brazil", "jardins", "niemeyer", "curved-roof", "penthouse", "planter-balcony", "condo",
        ],
        "stamps": [
            deck("la_deck_modern", 0, 0, 9, 2),
            *wall_rows("gl_wall_civic_white", 0, 2, 10, 9, ground_row=False),
            *wall_rows("la_wall_modern", 0, 10, 12, 9, ground_row=True),
            # Dramatic centered Niemeyer curved penthouse shell with twin garden flanks
            p("la_prop_bougainvillea_2x1", 1, 0),
            p("m086_crown_curved_shell_2x2", 3, 0),
            p("la_prop_solar_2x1", 6, 0),
            # Alternating tropical planter balconies & horizontal Copan brise bays
            p("m086_win_tropical_balc_2x1", 1, 3),
            p("m086_win_copan_brise_2x1", 4, 3),
            p("la_win_brise", 7, 3),
            p("m086_win_copan_brise_2x1", 1, 5),
            p("m086_win_tropical_balc_2x1", 4, 5),
            p("la_win_brise", 7, 5),
            p("m086_win_tropical_balc_2x1", 1, 7),
            p("m086_win_copan_brise_2x1", 4, 7),
            p("la_win_brise", 7, 7),
            p("m086_win_cobogo_screen_2x1", 1, 9),
            p("m086_win_tropical_balc_2x1", 4, 9),
            p("la_win_casement_lit", 7, 9),
            # Pilotis ground-floor concierge lobby & screened garden walls
            p("m086_win_cobogo_screen_2x1", 1, 11),
            p("m086_door_pilotis_lobby_2x1", 4, 11),
            p("la_win_brise", 7, 11),
        ],
    })

    # 14. Brasília Asa Sul Twin Pilotis Courtyard Block (14x10)
    buildings.append({
        "id": "m086_brasilia_asa_sul_pilotis_twin",
        "nameKo": "브라질리아 아사술 필로티 쌍둥이 연립 주상복합",
        "nameEn": "Brasília Asa Sul Twin Pilotis Courtyard Block",
        "category": "mixed_use",
        "style": "latam-brasilia-twin",
        "interior": "apartment_lobby",
        "width": 14,
        "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 6, "y": 9, "w": 2, "h": 1},
            {"x": 11, "y": 9, "w": 2, "h": 1},
        ],
        "tags": [
            "country:br", "브라질리아", "아사술", "필로티", "쌍둥이아파트", "루프탑풀", "주상복합", "코보고",
            "brasilia", "brazil", "asa-sul", "pilotis", "twin-slab", "rooftop-pool", "cobogo", "mixed-use",
        ],
        "stamps": [
            # Left modernist residential bar (x=0..5, y=0..10)
            deck("la_deck_modern", 0, 0, 5, 2),
            *wall_rows("gl_wall_civic_white", 0, 2, 10, 5, ground_row=True),
            # Right modernist residential bar (x=9..14, y=0..10)
            deck("la_deck_modern", 9, 0, 5, 2),
            *wall_rows("gl_wall_civic_white", 9, 2, 10, 5, ground_row=True),
            # Lower central recessed sky-pool courtyard bridge (x=5..9, y=2..10)
            deck("la_deck_modern", 5, 2, 4, 2),
            *wall_rows("la_wall_modern", 5, 4, 10, 4, ground_row=True),
            # Grounded curved shell + rooftop pool on central terrace + solar arrays
            p("la_prop_solar_2x1", 1, 0),
            p("la_prop_hvac", 3, 1),
            p("m086_prop_rooftop_pool_3x2", 5, 2),
            p("m086_crown_curved_shell_2x2", 10, 0),
            # Facades across twin bars & central cobogó courtyard gallery
            p("m086_win_copan_brise_2x1", 1, 3),
            p("la_win_brise", 3, 3),
            p("m086_win_copan_brise_2x1", 10, 3),
            p("la_win_brise", 12, 3),
            p("m086_win_tropical_balc_2x1", 1, 5),
            p("m086_win_cobogo_screen_2x1", 6, 5),
            p("m086_win_tropical_balc_2x1", 10, 5),
            p("m086_win_copan_brise_2x1", 1, 7),
            p("m086_win_tropical_balc_2x1", 6, 7),
            p("m086_win_copan_brise_2x1", 10, 7),
            # Triple ground-floor entrances (twin pilotis lobbies + central gallery)
            p("m086_door_pilotis_lobby_2x1", 1, 9),
            p("m086_win_cobogo_screen_2x1", 3, 9),
            p("la_door_glass_2x1", 6, 9),
            p("m086_win_cobogo_screen_2x1", 9, 9),
            p("m086_door_pilotis_lobby_2x1", 11, 9),
        ],
    })

    # 15. Medellín Laureles Biophilic Brick Garden Apartment (8x10)
    buildings.append({
        "id": "m086_medellin_laureles_garden_apt",
        "nameKo": "메데인 라우렐레스 녹화 발코니 브릭 아파트",
        "nameEn": "Medellín Laureles Biophilic Brick Garden Apartment",
        "category": "residential",
        "style": "latam-medellin-biophilic",
        "interior": "apartment",
        "width": 8,
        "height": 10,
        "doorEvents": [{"x": 3, "y": 9, "w": 2, "h": 1}],
        "tags": [
            "country:co", "메데인", "콜롬비아", "라우렐레스", "벽돌아파트", "녹화발코니", "코보고", "열대정원",
            "medellin", "colombia", "laureles", "biophilic", "brick", "planter-balcony", "cobogo", "apartment",
        ],
        "stamps": [
            deck("la_deck_terra", 0, 0, 8, 2),
            *wall_rows("la_wall_brick", 0, 2, 8, 8, ground_row=False),
            *wall_rows("gl_wall_panelka", 0, 8, 10, 8, ground_row=True),
            # Lush rooftop terrace garden & skylight
            p("la_prop_bougainvillea_2x1", 1, 0),
            p("gl_prop_skylight_2x1", 4, 0),
            p("la_prop_bougainvillea_2x1", 6, 1),
            # Stacked lush tropical planter balconies + vertical cobogó stairwell
            p("m086_win_tropical_balc_2x1", 1, 3),
            p("m086_win_cobogo_screen_2x1", 4, 3),
            p("la_win_casement_lit", 6, 3),
            p("m086_win_tropical_balc_2x1", 1, 5),
            p("m086_win_cobogo_screen_2x1", 4, 5),
            p("la_win_brise", 6, 5),
            p("m086_win_tropical_balc_2x1", 1, 7),
            p("m086_win_cobogo_screen_2x1", 4, 7),
            p("la_win_casement_lit", 6, 7),
            # Exposed concrete base with pilotis lobby
            p("la_win_brise", 1, 9),
            p("m086_door_pilotis_lobby_2x1", 3, 9),
            p("la_win_brise", 6, 9),
        ],
    })

    # 16. CDMX Del Valle Cobogó & Brise-Soleil Mid-Rise (9x8)
    buildings.append({
        "id": "m086_cdmx_delvalle_midrise_cobogo",
        "nameKo": "CDMX 델바예 코보고 브리즈솔레이 중층 아파트",
        "nameEn": "CDMX Del Valle Cobogó & Brise-Soleil Mid-Rise",
        "category": "mixed_use",
        "style": "latam-cdmx-delvalle",
        "interior": "apartment",
        "width": 9,
        "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 6, "y": 7, "w": 2, "h": 1},
        ],
        "tags": [
            "country:mx", "멕시코시티", "CDMX", "델바예", "코보고", "브리즈솔레이", "중층아파트", "주상복합",
            "mexico", "cdmx", "del-valle", "cobogo", "brise-soleil", "mid-rise", "tinaco", "apartment",
        ],
        "stamps": [
            # Left modernist concrete apartment block (x=0..5, y=1..8)
            deck("la_deck_modern", 0, 1, 5, 2),
            *wall_rows("la_wall_modern", 0, 3, 8, 5, ground_row=True),
            # Right slightly taller warm brick stair & service core (x=5..9, y=0..8)
            deck("la_deck_conc", 5, 0, 4, 2),
            *wall_rows("la_wall_brick", 5, 2, 8, 4, ground_row=True),
            # Grounded CDMX rooftop props (tinaco water tank + solar + hvac)
            p("la_prop_solar_2x1", 1, 1),
            p("la_prop_hvac", 3, 1),
            p("la_prop_tinaco_1x1", 6, 0),
            p("la_prop_sat_dish", 7, 0),
            # Two rhythmic tiers of brise-soleil & planter balconies + centered cobogó brick stairwell
            p("m086_win_copan_brise_2x1", 1, 3),
            p("la_win_brise", 3, 3),
            p("m086_win_tropical_balc_2x1", 1, 5),
            p("la_win_casement_lit", 3, 5),
            p("m086_win_cobogo_screen_2x1", 6, 3),
            p("m086_win_cobogo_screen_2x1", 6, 5),
            # Ground-floor pilotis entrance + neighborhood shuttered shop/garage
            p("la_awning_teal_2x1", 6, 6),
            p("m086_door_pilotis_lobby_2x1", 1, 7),
            p("la_win_brise", 3, 7),
            p("la_door_shutter_2x1", 6, 7),
        ],
    })

    # 17. São Paulo Vila Madalena Brutalist Artist Loft (7x8)
    buildings.append({
        "id": "m086_sp_vila_madalena_artist_loft",
        "nameKo": "상파울루 빌라마달레나 브루탈리즘 아틀리에 로프트",
        "nameEn": "São Paulo Vila Madalena Brutalist Artist Loft",
        "category": "mixed_use",
        "style": "latam-sp-vilamadalena",
        "interior": "studio_cafe",
        "width": 7,
        "height": 8,
        "doorEvents": [{"x": 1, "y": 7, "w": 2, "h": 1}],
        "tags": [
            "country:br", "상파울루", "빌라마달레나", "브루탈리즘", "아틀리에", "로프트", "갤러리", "카페",
            "sao-paulo", "brazil", "vila-madalena", "brutalist", "artist-loft", "gallery", "cafe", "mixed-use",
        ],
        "stamps": [
            deck("la_deck_conc", 0, 0, 7, 2),
            *wall_rows("gl_wall_panelka", 0, 2, 6, 7, ground_row=False),
            *wall_rows("la_wall_teal", 0, 6, 8, 7, ground_row=True),
            # Grounded studio skylight & rooftop greenery
            p("gl_prop_skylight_2x1", 1, 0),
            p("la_prop_bougainvillea_2x1", 4, 0),
            # Brutalist double-width studio glazing & planter terrace
            p("gl_win_factory_2x1", 1, 3),
            p("m086_win_tropical_balc_2x1", 4, 3),
            p("m086_win_copan_brise_2x1", 1, 5),
            p("la_win_brise", 4, 5),
            p("la_sign_vert_1x2", 5, 5),
            # Vibrant teal street-level gallery cafe
            p("la_awning_teal_2x1", 1, 6),
            p("la_door_cantina_2x1", 1, 7),
            p("la_win_shop_2x1", 4, 7),
        ],
    })

    # 18. CDMX Coyoacán Compact Modernist Cobogó Walk-Up (6x7)
    buildings.append({
        "id": "m086_cdmx_coyoacan_modern_casa_apt",
        "nameKo": "CDMX 코요아칸 소형 모더니즘 코보고 연립주택",
        "nameEn": "CDMX Coyoacán Compact Modernist Cobogó Walk-Up",
        "category": "residential",
        "style": "latam-cdmx-coyoacan",
        "interior": "apartment",
        "width": 6,
        "height": 7,
        "doorEvents": [{"x": 2, "y": 6, "w": 2, "h": 1}],
        "tags": [
            "country:mx", "멕시코시티", "CDMX", "코요아칸", "소형아파트", "연립주택", "코보고", "모더니즘",
            "mexico", "cdmx", "coyoacan", "walk-up", "compact", "cobogo", "planter-balcony", "apartment",
        ],
        "stamps": [
            deck("la_deck_terra", 0, 0, 6, 2),
            *wall_rows("gl_wall_civic_white", 0, 2, 5, 6, ground_row=False),
            *wall_rows("la_wall_pink", 0, 5, 7, 6, ground_row=True),
            # Rooftop bougainvillea + tinaco
            p("la_prop_bougainvillea_2x1", 1, 0),
            p("la_prop_tinaco_1x1", 4, 0),
            # Crisp compact cobogó & planter terrace facade
            p("m086_win_cobogo_screen_2x1", 1, 3),
            p("la_win_brise", 4, 3),
            p("m086_win_tropical_balc_2x1", 2, 4),
            p("la_win_casement_lit", 1, 5),
            p("la_win_casement_lit", 4, 5),
            # Ground-floor pilotis entrance
            p("m086_door_pilotis_lobby_2x1", 2, 6),
        ],
    })

    # 19. São Paulo Moema Stepped Terrace Duplex Condo (11x12)
    buildings.append({
        "id": "m086_sp_moema_terrace_duplex",
        "nameKo": "상파울루 모에마 복층 테라스 브리즈솔레이 콘도",
        "nameEn": "São Paulo Moema Stepped Terrace Duplex Condo",
        "category": "residential",
        "style": "latam-sp-moema-duplex",
        "interior": "duplex_condo",
        "width": 11,
        "height": 12,
        "doorEvents": [
            {"x": 2, "y": 11, "w": 2, "h": 1},
            {"x": 8, "y": 11, "w": 2, "h": 1},
        ],
        "tags": [
            "country:br", "상파울루", "모에마", "복층콘도", "계단식테라스", "루프탑풀", "곡면지붕", "브리즈솔레이",
            "sao-paulo", "brazil", "moema", "duplex", "stepped-terrace", "rooftop-pool", "curved-roof", "condo",
        ],
        "stamps": [
            # Main tall left residential tower (x=0..7, y=0..12)
            deck("la_deck_modern", 0, 0, 7, 2),
            *wall_rows("gl_wall_civic_white", 0, 2, 10, 7, ground_row=False),
            *wall_rows("la_wall_modern", 0, 10, 12, 7, ground_row=True),
            # Stepped right duplex sun-terrace wing with pool (x=7..11, y=4..12)
            deck("la_deck_modern", 7, 4, 4, 2),
            *wall_rows("la_wall_modern", 7, 6, 12, 4, ground_row=True),
            # Crown sculptural curved penthouse on upper tower + rooftop pool on mid terrace
            p("m086_crown_curved_shell_2x2", 2, 0),
            p("la_prop_solar_2x1", 4, 0),
            p("m086_prop_rooftop_pool_3x2", 7, 4),
            # Duplex staggered brise-soleil & lush tropical planter balconies
            p("m086_win_copan_brise_2x1", 1, 3),
            p("m086_win_tropical_balc_2x1", 4, 3),
            p("m086_win_tropical_balc_2x1", 1, 5),
            p("m086_win_copan_brise_2x1", 4, 5),
            p("m086_win_copan_brise_2x1", 1, 7),
            p("m086_win_tropical_balc_2x1", 4, 7),
            p("m086_win_tropical_balc_2x1", 8, 7),
            p("m086_win_cobogo_screen_2x1", 1, 9),
            p("m086_win_copan_brise_2x1", 4, 9),
            p("m086_win_copan_brise_2x1", 8, 9),
            # Ground-floor pilotis resident lobby + concierge glass pavilion
            p("m086_door_pilotis_lobby_2x1", 2, 11),
            p("m086_win_cobogo_screen_2x1", 5, 11),
            p("la_door_glass_2x1", 8, 11),
        ],
    })

    # 20. CDMX Santa Fe Brutalist Mixed-Use Residential Complex (14x13)
    buildings.append({
        "id": "m086_cdmx_santa_fe_brutalist_mixed",
        "nameKo": "CDMX 산타페 브루탈리즘 주상복합 복합단지",
        "nameEn": "CDMX Santa Fe Brutalist Mixed-Use Residential Complex",
        "category": "mixed_use",
        "style": "latam-cdmx-santafe-complex",
        "interior": "shopping_mall",
        "width": 14,
        "height": 13,
        "doorEvents": [
            {"x": 1, "y": 12, "w": 2, "h": 1},
            {"x": 6, "y": 12, "w": 2, "h": 1},
            {"x": 11, "y": 12, "w": 2, "h": 1},
        ],
        "tags": [
            "country:mx", "멕시코시티", "CDMX", "산타페", "브루탈리즘", "주상복합", "복합단지", "루프탑풀", "곡면지붕",
            "mexico", "cdmx", "santa-fe", "brutalist", "mixed-use", "complex", "rooftop-pool", "curved-roof", "tower",
        ],
        "stamps": [
            # Tall left brutalist concrete & glass tower (x=0..6, y=0..13)
            deck("gl_deck_conc", 0, 0, 6, 3),
            *wall_rows("gl_wall_panelka", 0, 3, 10, 6, ground_row=False),
            *wall_rows("gl_wall_sandstone", 0, 10, 13, 6, ground_row=True),
            # Center recessed sky-garden pool bridge (x=6..10, y=3..13)
            deck("la_deck_modern", 6, 3, 4, 2),
            *wall_rows("la_wall_modern", 6, 5, 10, 4, ground_row=False),
            *wall_rows("gl_wall_sandstone", 6, 10, 13, 4, ground_row=True),
            # Right sandstone & curved-shell modernist tower (x=10..14, y=1..13)
            deck("la_deck_terra", 10, 1, 4, 2),
            *wall_rows("gl_wall_sandstone", 10, 3, 13, 4, ground_row=True),
            # Grounded rooftops across all three terraced heights
            p("gl_prop_penthouse_2x2", 1, 0),
            p("gl_prop_skylight_2x1", 3, 1),
            p("la_prop_antenna", 5, 0),
            p("m086_prop_rooftop_pool_3x2", 6, 3),
            p("m086_crown_curved_shell_2x2", 11, 1),
            # Left brutalist tower studio & brise facade
            p("gl_win_factory_2x1", 1, 4),
            p("m086_win_copan_brise_2x1", 3, 4),
            p("m086_win_copan_brise_2x1", 1, 6),
            p("m086_win_tropical_balc_2x1", 3, 6),
            p("gl_win_factory_2x1", 1, 8),
            p("m086_win_copan_brise_2x1", 3, 8),
            # Center sky-garden bridge facade
            p("m086_win_tropical_balc_2x1", 7, 6),
            p("m086_win_cobogo_screen_2x1", 7, 8),
            # Right warm sandstone tower facade
            p("m086_win_cobogo_screen_2x1", 11, 4),
            p("m086_win_tropical_balc_2x1", 11, 6),
            p("m086_win_copan_brise_2x1", 11, 8),
            # Continuous plaza podium level (y=10..13)
            p("m086_win_cobogo_screen_2x1", 1, 10),
            p("gl_sign_civic_2x1", 6, 10),
            p("m086_win_cobogo_screen_2x1", 11, 10),
            p("la_awning_red_2x1", 1, 11),
            p("la_awning_orange_2x1", 11, 11),
            p("m086_door_pilotis_lobby_2x1", 1, 12),
            p("la_win_shop_2x1", 3, 12),
            p("gl_door_terminal_2x1", 6, 12),
            p("la_win_shop_2x1", 8, 12),
            p("m086_door_pilotis_lobby_2x1", 11, 12),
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
