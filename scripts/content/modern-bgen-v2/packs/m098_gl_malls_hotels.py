"""Pack `m098_gl_malls_hotels` — 글로벌 대형 쇼핑몰·하이퍼마켓·멀티플렉스 극장·5성급 리조트/비즈니스 호텔·스파 20종 (Global Modern 2,000).

Generates 6 bespoke 16px modular architectural parts (`m098_*`) into:
  tiledata/modern-city/global2000/packs/m098_gl_malls_hotels/parts/
and compiles 20 distinct metropolitan shopping malls, hypermarkets, multiplex cinemas,
5-star business & resort hotels, spa wellness complexes, outlet pavilions, and flagship
department stores via `build_modern_pack(...)` into:
  tiledata/modern-city/global2000/packs/m098_gl_malls_hotels/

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

PACK_ID = "m098_gl_malls_hotels"
PACK_CODE = "m098"
REGION = "global"
PACK_TITLE = "글로벌 대형 쇼핑몰·하이퍼마켓·멀티플렉스 극장·5성급 리조트/비즈니스 호텔·스파 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


def _assert_single_8conn(im: Image.Image, label: str) -> None:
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
                    if 0 <= ny < h:
                        for dx in (-1, 0, 1):
                            nx = x + dx
                            if 0 <= nx < w and mask[ny, nx] and not visited[ny, nx]:
                                visited[ny, nx] = True
                                q.append((ny, nx))
    assert comps == 1, f"{label}: expected single 8-connected component, got {comps}"


# ---------------------------------------------------------------------------
# 6 Bespoke Architectural Modular Parts (`m098_*`)
# ---------------------------------------------------------------------------

def make_m098_prop_atrium_vault_4x2() -> Image.Image:
    """64x32 Grand shopping-mall barrel-vault glass atrium skylight on white steel plinth."""
    im = Image.new("RGBA", (64, 32), TRANSPARENT)
    st_out = rc("steel", 0)
    st_dk = rc("steel", 1)
    st_lo = rc("steel", 2)
    st_md = rc("steel", 4)
    st_hi = rc("steel", 5)
    st_lt = rc("steel", 6)
    wh_md = rc("coolwhite", 3)
    wh_hi = rc("coolwhite", 4)
    wh_top = rc("coolwhite", 5)
    gl_dk = rc("glass", 1)
    gl_lo = rc("glass", 2)
    gl_md = rc("glass", 3)
    gl_hi = rc("glass", 4)
    gl_lt = rc("glass", 5)
    gl_top = rc("glass", 6)
    yl_hi = rc("yellow", 5)

    # 1. Grounded architectural white/steel skylight curb plinth (x=2..62, y=24..31)
    _fill(im, 2, 24, 62, 31, st_out)
    _fill(im, 3, 25, 61, 26, wh_top)
    _fill(im, 3, 26, 61, 29, wh_hi)
    _fill(im, 3, 29, 61, 30, st_md)
    # Recessed curb vents & pilaster ticks
    for vx in range(6, 60, 8):
        _fill(im, vx, 26, vx + 3, 28, st_lo)
        _set(im, vx + 1, 27, st_dk)

    # 2. Barrel-vault glass body silhouette (arched top y=3..24, x=3..61)
    # Tapered front/back gable ends give crisp 3/4 top-down barrel perspective
    vault_rows = [
        (3, 9, 55),
        (4, 7, 57),
        (5, 6, 58),
        (6, 5, 59),
        (7, 4, 60),
        (8, 3, 61),
    ]
    for y, x0, x1 in vault_rows:
        _fill(im, x0, y, x1, y + 1, st_out)
    _fill(im, 3, 8, 61, 25, st_out)

    # 3. Curved glazed skylight panes with sunlit upper-left sheen & warm atrium glow
    for y in range(4, 24):
        x0 = 4
        x1 = 60
        for ry, rx0, rx1 in vault_rows:
            if y == ry:
                x0, x1 = rx0 + 1, rx1 - 1
                break
        for x in range(x0, x1):
            # Longitudinal daylight shading across the barrel curvature
            if y <= 6:
                col = gl_top if x < 34 else gl_lt
            elif y <= 9:
                col = gl_lt if x < 38 else gl_hi
            elif y <= 14:
                col = gl_hi if x < 42 else gl_md
            elif y <= 19:
                col = gl_md if x < 46 else gl_lo
            else:
                col = gl_lo if x < 50 else gl_dk
            # Diagonal sunlit sky catchlights across glass bays
            if (x + y) % 11 in (0, 1) and 6 <= y <= 17:
                col = gl_top if y < 12 else gl_lt
            # Subtle warm interior mall glow visible along lower glazing band
            if y in (21, 22) and (x % 8 in (2, 3, 4, 5)):
                col = yl_hi if y == 21 else gl_hi
            _set(im, x, y, col)

    # 4. Crisp aluminum ridge spine & curved transverse arch ribs
    _fill(im, 8, 5, 56, 7, st_lt)
    _fill(im, 9, 4, 55, 5, wh_top)
    _fill(im, 7, 7, 57, 8, st_lo)
    # Horizontal purlin mullions
    for py in (12, 18):
        _fill(im, 4, py, 60, py + 1, st_hi)
        _fill(im, 4, py + 1, 60, py + 2, st_lo)
    # Curved vertical steel arch ribs spaced every 8px
    for rx in (10, 18, 26, 34, 42, 50, 54):
        if rx == 54:
            continue
        _fill(im, rx, 5, rx + 2, 24, st_lo)
        _fill(im, rx, 5, rx + 1, 24, wh_top if rx <= 34 else st_lt)
        # Rib foot brackets anchored on plinth
        _fill(im, rx - 1, 23, rx + 2, 25, st_md)
        _set(im, rx, 24, wh_top)

    # 5. Front & side glazed end-gable caps
    _fill(im, 4, 9, 6, 24, wh_md)
    _fill(im, 58, 9, 60, 24, st_md)
    return im


def make_m098_awning_cinema_marquee_3x1() -> Image.Image:
    """48x16 Multiplex cinema illuminated marquee blade-canopy entrance overhang."""
    im = Image.new("RGBA", (48, 16), TRANSPARENT)
    nv_out = rc("navy", 0)
    nv_dk = rc("navy", 1)
    nv_md = rc("navy", 2)
    st_hi = rc("steel", 5)
    rd_dk = rc("red", 1)
    rd_md = rc("red", 3)
    rd_hi = rc("red", 4)
    yl_md = rc("yellow", 3)
    yl_hi = rc("yellow", 4)
    yl_top = rc("yellow", 5)
    wh_hi = rc("white", 5)
    wh_top = rc("white", 6)
    cr_hi = rc("cream", 6)
    tl_hi = rc("teal", 4)
    or_hi = rc("orange", 4)

    # 1. Central crimson-and-gold cinema crown fin on top of canopy (x=15..33, y=0..4)
    _fill(im, 15, 0, 33, 4, nv_out)
    _fill(im, 16, 1, 32, 3, rd_md)
    _fill(im, 17, 1, 31, 2, rd_hi)
    # Illuminated crown star/bar accent
    _fill(im, 20, 1, 28, 3, yl_hi)
    _fill(im, 21, 1, 27, 2, yl_top)

    # 2. Main cantilevered trapezoidal steel & crimson marquee fascia (x=1..47, y=3..13)
    _fill(im, 2, 3, 46, 4, nv_out)
    _fill(im, 1, 4, 47, 13, nv_out)
    _fill(im, 2, 4, 46, 12, nv_dk)
    # Top crimson header molding
    _fill(im, 2, 4, 46, 6, rd_md)
    _fill(im, 3, 4, 45, 5, rd_hi)

    # 3. Bright backlit cinema marquee light-box strip (x=4..44, y=6..11)
    _fill(im, 4, 6, 44, 11, wh_top)
    _fill(im, 4, 10, 44, 11, cr_hi)
    # Abstract movie-title / poster color bars (purely geometric, crisp pixel read)
    _fill(im, 6, 7, 11, 10, rd_md)
    _fill(im, 7, 7, 10, 9, or_hi)
    _fill(im, 13, 7, 22, 8, nv_md)
    _fill(im, 13, 9, 20, 10, rd_dk)
    _fill(im, 24, 7, 34, 8, nv_md)
    _fill(im, 25, 9, 33, 10, tl_hi)
    _fill(im, 37, 7, 42, 10, rd_md)
    _fill(im, 38, 7, 41, 9, yl_hi)

    # 4. Iconic warm marquee chase light bulbs along top & bottom trim
    for bx in range(3, 45, 3):
        _set(im, bx, 5, yl_top if bx % 6 == 0 else yl_hi)
        _set(im, bx, 11, yl_top if bx % 6 == 3 else yl_md)
    # Flanking steel vertical end-caps
    _fill(im, 2, 6, 4, 11, st_hi)
    _fill(im, 44, 6, 46, 11, st_hi)

    # 5. Recessed underside canopy soffit with recessed downlights (x=3..45, y=13..15)
    _fill(im, 3, 13, 45, 15, nv_out)
    _fill(im, 4, 13, 44, 14, nv_md)
    for lx in (8, 16, 24, 32, 40):
        _set(im, lx, 13, wh_hi)
    return im


def make_m098_prop_rooftop_pool_3x2() -> Image.Image:
    """48x32 5-star hotel rooftop infinity pool, timber sundeck & lush garden terrace."""
    im = Image.new("RGBA", (48, 32), TRANSPARENT)
    st_out = rc("stone", 0)
    st_md = rc("stone", 4)
    wh_md = rc("white", 3)
    wh_hi = rc("white", 5)
    wh_top = rc("white", 6)
    cr_hi = rc("cream", 5)
    wd_dk = rc("cedar", 1)
    wd_md = rc("cedar", 3)
    wd_hi = rc("cedar", 5)
    wd_lt = rc("cedar", 6)
    tl_dk = rc("teal", 1)
    tl_lo = rc("teal", 2)
    tl_md = rc("teal", 3)
    tl_hi = rc("teal", 4)
    tl_lt = rc("teal", 5)
    gl_top = rc("glass", 6)
    fg_dk = rc("foliage", 1)
    fg_lo = rc("foliage", 2)
    fg_md = rc("foliage", 4)
    fg_hi = rc("foliage", 5)
    fg_lt = rc("foliage", 6)
    or_hi = rc("orange", 4)

    # 1. Raised travertine/limestone terrace deck surround (x=1..47, y=1..31)
    _fill(im, 1, 1, 47, 31, st_out)
    _fill(im, 2, 2, 46, 29, wh_hi)
    _fill(im, 2, 2, 46, 3, wh_top)
    _fill(im, 2, 29, 46, 30, st_md)

    # 2. Warm cedar timber sundeck planking on right & front apron (x=28..45, y=3..28)
    _fill(im, 28, 3, 45, 28, wd_md)
    for y in range(3, 28):
        col = wd_hi if y % 3 == 0 else (wd_lt if y % 3 == 1 else wd_md)
        _fill(im, 28, y, 45, y + 1, col)
    for x in (33, 39):
        _fill(im, x, 3, x + 1, 28, wd_dk)

    # 3. Sparkling turquoise rooftop infinity pool basin (x=5..26, y=5..26)
    _fill(im, 4, 4, 27, 27, wh_top)
    _fill(im, 5, 5, 26, 26, tl_dk)
    _fill(im, 6, 7, 25, 25, tl_md)
    # Pool wall depth strip along north edge
    _fill(im, 6, 6, 25, 7, tl_lo)
    # Shimmering water ripples & caustic glints
    for wy in range(8, 24, 3):
        for wx in range(7, 24, 5):
            off = (wy // 3) % 2 * 2
            px = min(23, wx + off)
            _fill(im, px, wy, px + 3, wy + 1, tl_hi)
            _set(im, px + 1, wy, tl_lt if (wx + wy) % 2 == 0 else gl_top)
    # Stainless steel pool ladder steps on right coping
    _fill(im, 24, 19, 27, 20, wh_top)
    _fill(im, 24, 22, 27, 23, wh_top)
    _set(im, 24, 20, wh_md)
    _set(im, 24, 21, wh_md)

    # 4. Twin 5-star resort sun loungers + terracotta-cream cabana parasol on timber deck
    for ly in (11, 19):
        _fill(im, 31, ly, 41, ly + 4, st_out)
        _fill(im, 32, ly + 1, 40, ly + 3, wh_top)
        _fill(im, 32, ly + 1, 35, ly + 3, cr_hi)
        _set(im, 33, ly + 1, or_hi)
    # Resort patio parasol (top-down umbrella at x=34..43, y=4..10)
    _fill(im, 35, 4, 42, 10, st_out)
    _fill(im, 36, 5, 41, 9, wh_top)
    _fill(im, 36, 5, 39, 7, cr_hi)
    _set(im, 38, 7, or_hi)

    # 5. Lush tropical rooftop garden planters at corners (back-left & front-right)
    for bx0, by0, bx1, by1 in ((2, 2, 10, 6), (2, 24, 8, 29), (40, 23, 46, 29)):
        _fill(im, bx0, by0, bx1, by1, fg_dk)
        _fill(im, bx0 + 1, by0 + 1, bx1 - 1, by1 - 1, fg_md)
        for fy in range(by0 + 1, by1 - 1):
            for fx in range(bx0 + 1, bx1 - 1):
                if (fx + fy) % 3 == 0:
                    _set(im, fx, fy, fg_hi)
                elif (fx + fy) % 5 == 0:
                    _set(im, fx, fy, fg_lt)
                elif fx == bx1 - 2 and fy == by1 - 2:
                    _set(im, fx, fy, fg_lo)
    return im


def make_m098_sign_hypermarket_band_3x1() -> Image.Image:
    """48x16 Hypermarket / big-box retail colorful architectural fascia signage band."""
    im = Image.new("RGBA", (48, 16), TRANSPARENT)
    st_out = rc("steel", 0)
    st_lo = rc("steel", 2)
    st_md = rc("steel", 4)
    st_hi = rc("steel", 6)
    wh_hi = rc("white", 5)
    wh_top = rc("white", 6)
    bl_dk = rc("blue", 1)
    bl_md = rc("blue", 3)
    bl_hi = rc("blue", 4)
    rd_md = rc("red", 3)
    rd_hi = rc("red", 4)
    or_hi = rc("orange", 4)
    yl_hi = rc("yellow", 4)
    yl_top = rc("yellow", 5)
    tl_hi = rc("teal", 4)

    # 1. Cantilevered brushed-aluminum fascia box (x=1..47, y=2..14)
    _fill(im, 1, 2, 47, 14, st_out)
    _fill(im, 2, 3, 46, 4, st_hi)
    _fill(im, 2, 4, 46, 12, bl_dk)
    _fill(im, 2, 12, 46, 13, st_lo)

    # 2. Bold hypermarket colorful identity ribbon (top stripe y=4..6)
    _fill(im, 2, 4, 13, 6, rd_md)
    _fill(im, 2, 4, 13, 5, rd_hi)
    _fill(im, 13, 4, 24, 6, or_hi)
    _fill(im, 24, 4, 35, 6, yl_hi)
    _fill(im, 24, 4, 35, 5, yl_top)
    _fill(im, 35, 4, 46, 6, tl_hi)

    # 3. Clean luminous retail signboard panel with abstract geometric brand emblem (y=6..12)
    _fill(im, 3, 6, 45, 12, bl_md)
    # Left square emblem icon
    _fill(im, 5, 7, 10, 11, yl_hi)
    _fill(im, 6, 8, 9, 10, rd_md)
    _set(im, 7, 8, yl_top)
    # Abstract clean white retail lettering blocks (non-text geometric dashes)
    _fill(im, 12, 7, 21, 9, wh_top)
    _fill(im, 12, 10, 19, 11, wh_hi)
    _fill(im, 23, 7, 34, 9, wh_top)
    _fill(im, 23, 10, 31, 11, bl_hi)
    _fill(im, 36, 7, 43, 9, yl_top)
    _fill(im, 36, 10, 42, 11, wh_hi)
    # Crisp bottom metallic drip lip
    _fill(im, 3, 13, 45, 14, st_md)
    return im


def make_m098_win_resort_balcony_2x1() -> Image.Image:
    """32x16 Luxury 5-star resort timber-louver & glass balcony suite opening."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("stone", 0)
    st_md = rc("stone", 4)
    wh_hi = rc("white", 5)
    wh_top = rc("white", 6)
    cd_dk = rc("cedar", 1)
    cd_lo = rc("cedar", 2)
    cd_md = rc("cedar", 4)
    cd_hi = rc("cedar", 5)
    gl_dk = rc("glass", 1)
    gl_md = rc("glass", 3)
    gl_hi = rc("glass", 5)
    gl_top = rc("glass", 6)
    yl_md = rc("yellow", 3)
    yl_hi = rc("yellow", 5)
    fg_md = rc("foliage", 4)
    fg_hi = rc("foliage", 5)

    # 1. Architectural white concrete suite frame (x=1..31, y=1..15)
    _fill(im, 1, 1, 31, 15, st_out)
    _fill(im, 2, 2, 30, 14, wh_hi)
    _fill(im, 2, 2, 30, 3, wh_top)

    # 2. Recessed luxury suite sliding glass doors with warm interior lamp glow (x=7..25, y=3..11)
    _fill(im, 7, 3, 25, 11, gl_dk)
    _fill(im, 8, 4, 24, 10, gl_md)
    # Warm golden suite interior glow behind right glass panel
    _fill(im, 17, 5, 23, 9, yl_hi)
    _fill(im, 17, 7, 23, 9, yl_md)
    # Crisp sky reflection on left sliding panel
    _set(im, 9, 5, gl_top)
    _set(im, 10, 6, gl_hi)
    _set(im, 11, 5, gl_hi)
    # Center sliding door mullion
    _fill(im, 15, 3, 17, 11, st_out)
    _fill(im, 16, 3, 17, 11, st_md)

    # 3. Flanking warm cedar vertical privacy louver screens (x=3..7 & x=25..29)
    for lx0 in (3, 25):
        _fill(im, lx0, 3, lx0 + 4, 11, cd_dk)
        for sx in range(lx0, lx0 + 4):
            col = cd_hi if sx % 2 == 0 else cd_lo
            _fill(im, sx, 3, sx + 1, 11, col)
        _fill(im, lx0, 6, lx0 + 4, 7, cd_md)

    # 4. Frameless glass balcony balustrade & cantilevered white concrete deck slab (y=9..15)
    _fill(im, 2, 9, 30, 10, wh_top)  # brushed handrail
    for x in range(3, 29):
        if x in (8, 16, 23):
            _fill(im, x, 10, x + 1, 13, st_md)
        else:
            _set(im, x, 10, gl_top if x % 5 == 0 else gl_hi)
            _set(im, x, 11, gl_hi if x % 4 == 0 else gl_md)
            _set(im, x, 12, gl_md)
    # Tiny tropical greenery planter peeking at balcony corners
    for px in (4, 5, 26, 27):
        _set(im, px, 10, fg_hi if px % 2 == 0 else fg_md)
        _set(im, px, 11, fg_md)
    # Grounded concrete slab overhang edge
    _fill(im, 1, 13, 31, 15, st_out)
    _fill(im, 2, 13, 30, 14, wh_top)
    _fill(im, 2, 14, 30, 15, st_md)
    return im


def make_m098_door_hotel_revolving_3x1() -> Image.Image:
    """48x16 Grand 5-star hotel & mall circular revolving-door lobby portal (flush bottom)."""
    im = Image.new("RGBA", (48, 16), TRANSPARENT)
    st_out = rc("stone", 0)
    st_lo = rc("stone", 2)
    st_md = rc("stone", 4)
    wh_hi = rc("white", 5)
    wh_top = rc("white", 6)
    cr_hi = rc("cream", 6)
    gl_dk = rc("glass", 1)
    gl_lo = rc("glass", 2)
    gl_md = rc("glass", 3)
    gl_hi = rc("glass", 5)
    gl_top = rc("glass", 6)
    yl_lo = rc("yellow", 2)
    yl_md = rc("yellow", 3)
    yl_hi = rc("yellow", 4)
    yl_top = rc("yellow", 5)
    rd_md = rc("red", 3)
    rd_hi = rc("red", 4)

    # 1. Cantilevered brass & glass grand porte-cochere canopy lintel (x=1..47, y=0..4)
    _fill(im, 1, 0, 47, 4, st_out)
    _fill(im, 2, 1, 46, 2, wh_top)
    _fill(im, 2, 2, 46, 3, yl_hi)
    _fill(im, 4, 3, 44, 4, yl_lo)
    for lx in (7, 15, 24, 33, 41):
        _set(im, lx, 3, yl_top)

    # 2. Limestone & marble lobby portal pillars (x=1..5 and x=43..47, y=4..16)
    _fill(im, 1, 4, 47, 16, st_out)
    _fill(im, 2, 4, 5, 14, wh_hi)
    _fill(im, 2, 4, 3, 14, wh_top)
    _fill(im, 43, 4, 46, 14, cr_hi)
    _fill(im, 43, 4, 44, 14, wh_top)

    # 3. Flanking automatic glass side-vestibule bays (x=5..16 and x=32..43, y=4..14)
    for gx0, gx1 in ((5, 16), (32, 43)):
        _fill(im, gx0, 4, gx1, 14, gl_dk)
        _fill(im, gx0 + 1, 5, gx1 - 1, 13, gl_md)
        # Warm golden lobby backlight inside vestibule
        _fill(im, gx0 + 2, 6, gx1 - 2, 12, gl_lo)
        _fill(im, gx0 + 3, 7, gx1 - 3, 10, yl_md)
        _set(im, gx0 + 2, 6, gl_top)
        _set(im, gx0 + 3, 7, gl_hi)
        # Brass vertical glazing bars
        _fill(im, (gx0 + gx1) // 2, 4, (gx0 + gx1) // 2 + 1, 14, yl_md)

    # 4. Central grand circular bronze-and-glass revolving door drum (x=16..32, y=4..14)
    _fill(im, 16, 4, 32, 14, st_out)
    _fill(im, 17, 4, 31, 5, yl_hi)
    _fill(im, 17, 5, 31, 14, gl_dk)
    # Warm glowing golden 5-star hotel chandelier interior visible through revolving drum
    _fill(im, 18, 5, 30, 13, yl_hi)
    _fill(im, 19, 6, 29, 12, yl_top)
    # Curved glass drum reflections on left & right arcs
    _fill(im, 18, 5, 20, 13, gl_hi)
    _fill(im, 28, 5, 30, 13, gl_md)
    _set(im, 19, 6, gl_top)
    _set(im, 28, 6, gl_hi)
    # Central bronze revolving spindle & angled glass door wings
    _fill(im, 23, 5, 25, 14, yl_lo)
    _fill(im, 24, 5, 25, 14, yl_hi)
    _fill(im, 20, 5, 21, 14, yl_md)
    _fill(im, 27, 5, 28, 14, yl_md)
    # Brass push-bar across revolving panes
    _fill(im, 18, 9, 30, 10, yl_md)
    _set(im, 24, 9, wh_top)

    # 5. Grounded marble threshold steps with plush crimson hotel entry carpet (y=14..16)
    _fill(im, 1, 14, 47, 16, st_out)
    _fill(im, 2, 14, 46, 15, wh_top)
    _fill(im, 2, 15, 46, 16, st_md)
    # Crimson welcome runner centered beneath revolving door
    _fill(im, 19, 14, 29, 16, rd_md)
    _fill(im, 20, 14, 28, 15, rd_hi)
    _set(im, 19, 14, yl_hi)
    _set(im, 28, 14, yl_hi)
    for sx in (6, 15, 32, 41):
        _set(im, sx, 15, st_lo)
    return im


def build_bespoke_parts() -> list[Path]:
    creators = {
        "m098_prop_atrium_vault_4x2": make_m098_prop_atrium_vault_4x2,
        "m098_awning_cinema_marquee_3x1": make_m098_awning_cinema_marquee_3x1,
        "m098_prop_rooftop_pool_3x2": make_m098_prop_rooftop_pool_3x2,
        "m098_sign_hypermarket_band_3x1": make_m098_sign_hypermarket_band_3x1,
        "m098_win_resort_balcony_2x1": make_m098_win_resort_balcony_2x1,
        "m098_door_hotel_revolving_3x1": make_m098_door_hotel_revolving_3x1,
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
# 20 Distinct Metropolitan Shopping Malls, Hypermarkets, Multiplex Cinemas,
# 5-Star Business & Resort Hotels, Spa Complexes, Outlets & Dept Stores
# ---------------------------------------------------------------------------

def build_specs() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Grand Atrium Metropolitan Shopping Mall (16x10)
    buildings.append({
        "id": "m098_grand_atrium_megamall",
        "nameKo": "글로벌 그랜드 아트리움 대형 쇼핑몰",
        "nameEn": "Grand Atrium Metropolitan Shopping Mall",
        "category": "commercial",
        "style": "global-megamall",
        "interior": "shopping_mall",
        "width": 16,
        "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 7, "y": 9, "w": 2, "h": 1},
            {"x": 13, "y": 9, "w": 2, "h": 1},
        ],
        "tags": [
            "region:global", "commercial", "shopping-mall", "megamall", "atrium",
            "대형쇼핑몰", "복합쇼핑몰", "아트리움", "쇼핑센터", "mall", "retail",
        ],
        "stamps": [
            # Tall central glass-atrium hall (x=4..12, y=0..10)
            deck("gl_deck_steel", 4, 0, 8, 3),
            *wall_rows("gl_wall_glass_dubai", 4, 3, 7, 8, ground_row=False),
            *wall_rows("gl_wall_civic_white", 4, 7, 10, 8, ground_row=True),
            # Symmetrical white-stone retail wings (x=0..4 and x=12..16, y=2..10)
            deck("gl_deck_conc", 0, 2, 4, 2),
            *wall_rows("gl_wall_civic_white", 0, 4, 10, 4, ground_row=True),
            deck("gl_deck_conc", 12, 2, 4, 2),
            *wall_rows("gl_wall_civic_white", 12, 4, 10, 4, ground_row=True),
            # Grounded barrel-vault glass skylight & side skylights on solid decks
            p("m098_prop_atrium_vault_4x2", 6, 0),
            p("gl_prop_hvac", 4, 1),
            p("gl_prop_hvac", 11, 1),
            p("gl_prop_skylight_2x1", 1, 2),
            p("gl_prop_skylight_2x1", 13, 2),
            # Facade glazing, retail signage & awnings
            *[p("gl_win_ribbon", x, 4) for x in (5, 6, 7, 8, 9, 10)],
            p("gl_win_shop_2x1", 1, 5),
            p("gl_win_shop_2x1", 13, 5),
            p("gl_win_shop_2x1", 5, 6),
            p("gl_win_shop_2x1", 9, 6),
            p("gl_sign_civic_2x1", 7, 7),
            p("gl_awning_teal_2x1", 1, 8),
            p("gl_awning_blue_2x1", 7, 8),
            p("gl_awning_teal_2x1", 13, 8),
            # Triple ground-floor entrances & display storefronts
            p("gl_door_terminal_2x1", 1, 9),
            p("gl_win_shop_2x1", 4, 9),
            p("gl_door_terminal_2x1", 7, 9),
            p("gl_win_shop_2x1", 10, 9),
            p("gl_door_terminal_2x1", 13, 9),
        ],
    })

    # 2. Urban Glass Galleria Shopping Mall (15x10)
    buildings.append({
        "id": "m098_glass_galleria_mall",
        "nameKo": "글래스 갤러리아 도심 쇼핑몰",
        "nameEn": "Urban Glass Galleria Shopping Mall",
        "category": "commercial",
        "style": "global-galleria",
        "interior": "shopping_mall",
        "width": 15,
        "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 6, "y": 9, "w": 3, "h": 1},
            {"x": 12, "y": 9, "w": 2, "h": 1},
        ],
        "tags": [
            "region:global", "commercial", "shopping-mall", "galleria", "luxury-retail",
            "갤러리아", "도심쇼핑몰", "백화점몰", "명품관", "mall", "glass-atrium",
        ],
        "stamps": [
            # Elevated central vaulted galleria arcade (x=5..10, y=0..10)
            deck("gl_deck_conc", 5, 0, 5, 2),
            *wall_rows("gl_wall_civic_white", 5, 2, 10, 5, ground_row=True),
            # Flanking mirrored glass galleria wings (x=0..5 and x=10..15, y=1..10)
            deck("gl_deck_steel", 0, 1, 5, 2),
            *wall_rows("gl_wall_glass_dubai", 0, 3, 7, 5, ground_row=False),
            *wall_rows("gl_wall_civic_white", 0, 7, 10, 5, ground_row=True),
            deck("gl_deck_steel", 10, 1, 5, 2),
            *wall_rows("gl_wall_glass_dubai", 10, 3, 7, 5, ground_row=False),
            *wall_rows("gl_wall_civic_white", 10, 7, 10, 5, ground_row=True),
            # Grounded barrel vault skylight + rooftop solar panels
            p("m098_prop_atrium_vault_4x2", 5, 0),
            p("gl_prop_hvac", 9, 1),
            p("gl_prop_solar_2x1", 1, 1),
            p("gl_prop_solar_2x1", 12, 1),
            p("gl_prop_hvac", 3, 1),
            p("gl_prop_hvac", 11, 1),
            # Multi-tier gallery glazing & luxury arched windows
            *[p("gl_win_arched", x, 3) for x in (6, 7, 8)],
            p("gl_win_ribbon", 1, 4),
            p("gl_win_ribbon", 3, 4),
            p("gl_win_ribbon", 11, 4),
            p("gl_win_ribbon", 13, 4),
            p("gl_win_shop_2x1", 1, 6),
            *[p("gl_win_arched", x, 5) for x in (6, 7, 8)],
            p("gl_win_shop_2x1", 12, 6),
            p("m098_sign_hypermarket_band_3x1", 6, 7),
            p("gl_awning_blue_2x1", 1, 8),
            p("gl_awning_blue_2x1", 12, 8),
            # Ground-floor grand revolving lobby + side entrances
            p("gl_door_terminal_2x1", 1, 9),
            p("gl_win_casement_lit", 4, 9),
            p("m098_door_hotel_revolving_3x1", 6, 9),
            p("gl_win_casement_lit", 10, 9),
            p("gl_door_terminal_2x1", 12, 9),
        ],
    })

    # 3. Metropolitan Hypermarket Supercenter (15x8)
    buildings.append({
        "id": "m098_metro_hypermarket_supercenter",
        "nameKo": "글로벌 대형 하이퍼마켓 슈퍼센터",
        "nameEn": "Metropolitan Hypermarket Supercenter",
        "category": "commercial",
        "style": "global-hypermarket",
        "interior": "hypermarket",
        "width": 15,
        "height": 8,
        "doorEvents": [
            {"x": 2, "y": 7, "w": 2, "h": 1},
            {"x": 6, "y": 7, "w": 3, "h": 1},
            {"x": 12, "y": 7, "w": 2, "h": 1},
        ],
        "tags": [
            "region:global", "commercial", "hypermarket", "supermarket", "big-box",
            "하이퍼마켓", "대형마트", "슈퍼센터", "할인마트", "supercenter", "grocery",
        ],
        "stamps": [
            # Wide big-box hypermarket sales floor (x=0..15, y=1..8)
            deck("gl_deck_steel", 0, 1, 15, 2),
            *wall_rows("gl_wall_industrial", 0, 3, 6, 15, ground_row=False),
            *wall_rows("gl_wall_civic_white", 0, 6, 8, 15, ground_row=True),
            # Raised central entrance clerestory volume (x=5..10, y=0..8)
            deck("gl_deck_conc", 5, 0, 5, 2),
            *wall_rows("gl_wall_civic_white", 5, 2, 8, 5, ground_row=True),
            # Grounded skylights, solar arrays & rooftop HVAC units
            p("gl_prop_skylight_2x1", 6, 0),
            p("gl_prop_hvac", 8, 0),
            p("gl_prop_hvac", 1, 1),
            p("gl_prop_solar_2x1", 2, 1),
            p("gl_prop_solar_2x1", 11, 1),
            p("gl_prop_hvac", 13, 1),
            # Bold colorful hypermarket fascia bands across the frontage
            p("m098_sign_hypermarket_band_3x1", 1, 4),
            p("m098_sign_hypermarket_band_3x1", 6, 3),
            p("m098_sign_hypermarket_band_3x1", 11, 4),
            *[p("gl_win_casement_lit", x, 5) for x in (6, 7, 8)],
            p("gl_awning_red_2x1", 2, 6),
            p("gl_awning_blue_2x1", 10, 6),
            # Main revolving entrance, customer cart entrance & service loading bay
            p("gl_door_terminal_2x1", 2, 7),
            p("gl_win_casement_lit", 4, 7),
            p("m098_door_hotel_revolving_3x1", 6, 7),
            p("gl_win_shop_2x1", 10, 7),
            p("gl_door_loading_2x1", 12, 7),
        ],
    })

    # 4. Wholesale Warehouse Retail Club (13x7)
    buildings.append({
        "id": "m098_wholesale_warehouse_club",
        "nameKo": "창고형 대형 할인매장",
        "nameEn": "Wholesale Warehouse Retail Club",
        "category": "commercial",
        "style": "global-warehouse-retail",
        "interior": "hypermarket",
        "width": 13,
        "height": 7,
        "doorEvents": [
            {"x": 5, "y": 6, "w": 2, "h": 1},
            {"x": 10, "y": 6, "w": 2, "h": 1},
        ],
        "tags": [
            "region:global", "commercial", "hypermarket", "warehouse-club", "wholesale",
            "창고형마트", "코스트코풍", "대형할인점", "도매마트", "big-box", "retail",
        ],
        "stamps": [
            # Wide corrugated steel sloped roof over big-box warehouse hall
            *sloped_roof("gl_roof_steel", 0, 0, 13, 2),
            *wall_rows("gl_wall_industrial", 0, 2, 5, 13, ground_row=False),
            *wall_rows("gl_wall_panelka", 0, 5, 7, 13, ground_row=True),
            # High clerestory factory windows & bold hypermarket identity sign
            p("gl_win_factory_2x1", 1, 3),
            p("m098_sign_hypermarket_band_3x1", 5, 3),
            p("gl_win_factory_2x1", 10, 3),
            p("gl_awning_red_2x1", 1, 5),
            p("gl_awning_blue_2x1", 5, 5),
            p("gl_awning_red_2x1", 8, 5),
            # Ground-floor showcase, main automatic entrance & cargo loading shutter
            p("gl_win_shop_2x1", 1, 6),
            p("gl_door_terminal_2x1", 5, 6),
            p("gl_win_shop_2x1", 8, 6),
            p("gl_door_loading_2x1", 10, 6),
        ],
    })

    # 5. Flagship IMAX Multiplex Cinema (13x9)
    buildings.append({
        "id": "m098_imax_multiplex_cinema",
        "nameKo": "IMAX 대형 멀티플렉스 영화관",
        "nameEn": "Flagship IMAX Multiplex Cinema",
        "category": "commercial",
        "style": "global-multiplex",
        "interior": "cinema",
        "width": 13,
        "height": 9,
        "doorEvents": [
            {"x": 5, "y": 8, "w": 3, "h": 1},
        ],
        "tags": [
            "region:global", "commercial", "cinema", "multiplex", "imax", "theater", "entertainment",
            "멀티플렉스", "영화관", "아이맥스", "극장", "시네마", "복합극장",
        ],
        "stamps": [
            # Tall central IMAX auditorium & glass atrium box (x=3..10, y=0..9)
            deck("gl_deck_steel", 3, 0, 7, 3),
            *wall_rows("gl_wall_panelka", 3, 3, 6, 7, ground_row=False),
            *wall_rows("gl_wall_glass_dubai", 3, 6, 9, 7, ground_row=True),
            # Flanking acoustic auditorium wings (x=0..3 and x=10..13, y=2..9)
            deck("gl_deck_conc", 0, 2, 3, 2),
            *wall_rows("gl_wall_industrial", 0, 4, 9, 3, ground_row=True),
            deck("gl_deck_conc", 10, 2, 3, 2),
            *wall_rows("gl_wall_industrial", 10, 4, 9, 3, ground_row=True),
            # Grounded theater chiller towers & rooftop machinery
            p("gl_prop_cooling_tower_2x2", 4, 0),
            p("gl_prop_penthouse_2x2", 7, 0),
            p("gl_prop_hvac", 1, 2),
            p("gl_prop_hvac", 11, 2),
            # Illuminated cinema foyer windows & poster lightboxes
            p("gl_sign_civic_2x1", 5, 4),
            p("gl_win_ribbon", 4, 6),
            p("gl_win_ribbon", 6, 6),
            p("gl_win_ribbon", 8, 6),
            p("gl_win_casement_lit", 1, 6),
            p("gl_win_casement_lit", 11, 6),
            # Signature cinema marquee blade-canopy above revolving lobby portal
            p("gl_awning_red_2x1", 1, 7),
            p("m098_awning_cinema_marquee_3x1", 5, 7),
            p("gl_awning_red_2x1", 10, 7),
            p("gl_win_shop_2x1", 1, 8),
            p("m098_door_hotel_revolving_3x1", 5, 8),
            p("gl_win_shop_2x1", 10, 8),
        ],
    })

    # 6. Boulevard Cineplex Theater (11x8)
    buildings.append({
        "id": "m098_boulevard_cineplex_theater",
        "nameKo": "도심 시네플렉스 멀티플렉스 극장",
        "nameEn": "Boulevard Cineplex Theater",
        "category": "commercial",
        "style": "global-cineplex",
        "interior": "cinema",
        "width": 11,
        "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 6, "y": 7, "w": 3, "h": 1},
        ],
        "tags": [
            "region:global", "commercial", "cinema", "cineplex", "multiplex", "theater", "entertainment",
            "시네플렉스", "도심극장", "멀티플렉스극장", "영화관", "마퀴간판",
        ],
        "stamps": [
            # Left glass corner ticket-tower (x=0..4, y=0..8)
            deck("gl_deck_steel", 0, 0, 4, 2),
            *wall_rows("gl_wall_glass_dubai", 0, 2, 8, 4, ground_row=True),
            # Right sandstone & white multi-screen hall (x=4..11, y=1..8)
            deck("gl_deck_conc", 4, 1, 7, 2),
            *wall_rows("gl_wall_sandstone", 4, 3, 6, 7, ground_row=False),
            *wall_rows("gl_wall_civic_white", 4, 6, 8, 7, ground_row=True),
            # Grounded skylight, sat-dish & HVAC on solid decks
            p("gl_prop_skylight_2x1", 1, 0),
            p("gl_prop_hvac", 5, 1),
            p("gl_prop_sat_dish", 7, 1),
            p("gl_prop_hvac", 9, 1),
            # Upper tower glazing & hall poster niches
            p("gl_win_ribbon", 1, 3),
            p("gl_win_ribbon", 2, 3),
            p("gl_win_ribbon", 1, 5),
            p("gl_win_ribbon", 2, 5),
            p("gl_win_arched", 5, 4),
            p("gl_win_arched", 7, 4),
            p("gl_win_arched", 9, 4),
            # Glowing cinema marquee overhang + twin entrances
            p("gl_awning_red_2x1", 1, 6),
            p("m098_awning_cinema_marquee_3x1", 6, 6),
            p("gl_door_terminal_2x1", 1, 7),
            p("gl_win_casement_lit", 4, 7),
            p("m098_door_hotel_revolving_3x1", 6, 7),
            p("gl_win_casement_lit", 9, 7),
        ],
    })

    # 7. 5-Star Skyline Business Hotel Tower (11x13)
    buildings.append({
        "id": "m098_five_star_skyline_business_hotel",
        "nameKo": "5성급 스카이라인 비즈니스 호텔 타워",
        "nameEn": "5-Star Skyline Business Hotel Tower",
        "category": "hotel",
        "style": "global-business-hotel",
        "interior": "luxury_hotel",
        "width": 11,
        "height": 13,
        "doorEvents": [
            {"x": 4, "y": 12, "w": 3, "h": 1},
        ],
        "tags": [
            "region:global", "hotel", "commercial", "5-star", "business-hotel", "skyscraper", "helipad",
            "5성급호텔", "비즈니스호텔", "특급호텔", "고층호텔", "헬리패드", "hospitality",
        ],
        "stamps": [
            # Tall glass 5-star guestroom tower (x=2..9, y=0..13)
            deck("gl_deck_steel", 2, 0, 7, 3),
            *wall_rows("gl_wall_glass_dubai", 2, 3, 10, 7, ground_row=False),
            *wall_rows("gl_wall_civic_white", 2, 10, 13, 7, ground_row=True),
            # Symmetrical ground-level banquet & concierge podium wings (x=0..2 & x=9..11, y=7..13)
            deck("gl_deck_conc", 0, 7, 2, 2),
            *wall_rows("gl_wall_civic_white", 0, 9, 13, 2, ground_row=True),
            deck("gl_deck_conc", 9, 7, 2, 2),
            *wall_rows("gl_wall_civic_white", 9, 9, 13, 2, ground_row=True),
            # Grounded executive helipad, comms spire & HVAC on 7x3 steel roof
            p("gl_prop_helipad_3x3", 4, 0),
            p("gl_prop_antenna", 2, 0),
            p("gl_prop_hvac", 8, 1),
            # Rhythmic curtain-wall & executive balcony suites
            *[p("gl_win_ribbon", x, 4) for x in (3, 4, 5, 6, 7)],
            p("m098_win_resort_balcony_2x1", 3, 6),
            p("m098_win_resort_balcony_2x1", 6, 6),
            *[p("gl_win_ribbon", x, 8) for x in (3, 4, 5, 6, 7)],
            p("gl_win_casement_lit", 1, 10),
            p("gl_win_casement_lit", 9, 10),
            p("gl_sign_civic_2x1", 4, 10),
            # Grand circular revolving-door hotel lobby portal (dead center, respects wing seams)
            p("gl_win_casement_lit", 1, 12),
            p("gl_win_arched", 3, 12),
            p("m098_door_hotel_revolving_3x1", 4, 12),
            p("gl_win_arched", 7, 12),
            p("gl_win_casement_lit", 9, 12),
        ],
    })

    # 8. 5-Star Rooftop Infinity-Pool Resort Hotel (13x11)
    buildings.append({
        "id": "m098_rooftop_infinity_resort_hotel",
        "nameKo": "5성급 루프탑 인피니티풀 리조트 호텔",
        "nameEn": "5-Star Rooftop Infinity-Pool Resort Hotel",
        "category": "hotel",
        "style": "global-luxury-resort",
        "interior": "resort_hotel",
        "width": 13,
        "height": 11,
        "doorEvents": [
            {"x": 5, "y": 10, "w": 3, "h": 1},
        ],
        "tags": [
            "region:global", "hotel", "commercial", "5-star", "resort", "infinity-pool", "rooftop-pool",
            "5성급리조트", "리조트호텔", "루프탑수영장", "인피니티풀", "호캉스", "hospitality",
        ],
        "stamps": [
            # Main white-stucco & sandstone 5-star resort hotel slab (x=2..11, y=0..11)
            deck("gl_deck_sand", 2, 0, 9, 2),
            *wall_rows("gl_wall_civic_white", 2, 2, 8, 9, ground_row=False),
            *wall_rows("gl_wall_sandstone", 2, 8, 11, 9, ground_row=True),
            # Flanking terracotta-roofed cabana spa wings (x=0..2 and x=11..13, y=5..11)
            *sloped_roof("gl_roof_terra", 0, 5, 2, 2),
            *wall_rows("gl_wall_sandstone", 0, 7, 11, 2, ground_row=True),
            *sloped_roof("gl_roof_terra", 11, 5, 2, 2),
            *wall_rows("gl_wall_sandstone", 11, 7, 11, 2, ground_row=True),
            # Signature rooftop infinity pool terrace flanked by solar & skylight on 9x2 deck
            p("gl_prop_solar_2x1", 2, 0),
            p("m098_prop_rooftop_pool_3x2", 5, 0),
            p("gl_prop_skylight_2x1", 9, 0),
            # Tiered timber-louver luxury suite balconies across 3 guest floors
            p("m098_win_resort_balcony_2x1", 3, 3),
            p("gl_win_arched", 6, 3),
            p("m098_win_resort_balcony_2x1", 8, 3),
            p("m098_win_resort_balcony_2x1", 3, 5),
            p("gl_win_arched", 6, 5),
            p("m098_win_resort_balcony_2x1", 8, 5),
            p("m098_win_resort_balcony_2x1", 3, 7),
            p("gl_win_arched", 6, 7),
            p("m098_win_resort_balcony_2x1", 8, 7),
            p("gl_win_arched", 1, 8),
            p("gl_win_arched", 11, 8),
            # Ground-floor grand revolving lobby portal & colonnade lounges (clean corner pilasters)
            p("gl_win_shop_2x1", 3, 10),
            p("m098_door_hotel_revolving_3x1", 5, 10),
            p("gl_win_shop_2x1", 8, 10),
        ],
    })

    # 9. Grand Palace 5-Star Luxury Hotel (14x12)
    buildings.append({
        "id": "m098_grand_palace_luxury_hotel",
        "nameKo": "그랜드 팰리스 5성급 럭셔리 호텔",
        "nameEn": "Grand Palace 5-Star Luxury Hotel",
        "category": "hotel",
        "style": "global-palace-hotel",
        "interior": "luxury_hotel",
        "width": 14,
        "height": 12,
        "doorEvents": [
            {"x": 1, "y": 11, "w": 2, "h": 1},
            {"x": 6, "y": 11, "w": 2, "h": 1},
            {"x": 11, "y": 11, "w": 2, "h": 1},
        ],
        "tags": [
            "region:global", "hotel", "commercial", "5-star", "palace-hotel", "luxury", "dome",
            "그랜드호텔", "팰리스호텔", "5성급호텔", "럭셔리호텔", "특급호텔", "hospitality",
        ],
        "stamps": [
            # Tall central sandstone palace pavilion with dome crown (x=4..10, y=0..12)
            deck("gl_deck_sand", 4, 0, 6, 2),
            *wall_rows("gl_wall_sandstone", 4, 2, 12, 6, ground_row=True),
            # Symmetrical teal-mansard guestroom wings (x=0..4 and x=10..14, y=2..12)
            *sloped_roof("gl_roof_teal", 0, 2, 4, 2),
            *wall_rows("gl_wall_sandstone", 0, 4, 9, 4, ground_row=False),
            *wall_rows("gl_wall_civic_white", 0, 9, 12, 4, ground_row=True),
            *sloped_roof("gl_roof_teal", 10, 2, 4, 2),
            *wall_rows("gl_wall_sandstone", 10, 4, 9, 4, ground_row=False),
            *wall_rows("gl_wall_civic_white", 10, 9, 12, 4, ground_row=True),
            # Grounded grand dome crown centered on central deck
            p("gl_prop_dome_2x2", 6, 0),
            # Arched palace windows & timber-louver penthouse suites
            p("m098_win_resort_balcony_2x1", 6, 3),
            *[p("gl_win_arched", x, 5) for x in (1, 2, 5, 6, 7, 8, 11, 12)],
            p("m098_win_resort_balcony_2x1", 1, 7),
            p("gl_win_mashrabiya", 5, 7),
            p("gl_win_mashrabiya", 8, 7),
            p("m098_win_resort_balcony_2x1", 11, 7),
            p("gl_sign_civic_2x1", 6, 9),
            p("gl_awning_teal_2x1", 1, 10),
            p("gl_awning_teal_2x1", 11, 10),
            # Triple ceremonial hotel entrances
            p("gl_door_souq_2x1", 1, 11),
            p("gl_win_arched", 4, 11),
            p("gl_door_civic_2x1", 6, 11),
            p("gl_win_arched", 9, 11),
            p("gl_door_souq_2x1", 11, 11),
        ],
    })

    # 10. Executive Conference Business Hotel (12x12)
    buildings.append({
        "id": "m098_executive_conference_hotel",
        "nameKo": "이그제큐티브 컨퍼런스 비즈니스 호텔",
        "nameEn": "Executive Conference Business Hotel",
        "category": "hotel",
        "style": "global-conference-hotel",
        "interior": "business_hotel",
        "width": 12,
        "height": 12,
        "doorEvents": [
            {"x": 1, "y": 11, "w": 3, "h": 1},
            {"x": 8, "y": 11, "w": 2, "h": 1},
        ],
        "tags": [
            "region:global", "hotel", "commercial", "business-hotel", "conference", "convention",
            "컨퍼런스호텔", "비즈니스호텔", "컨벤션호텔", "도심호텔", "5성급호텔", "hospitality",
        ],
        "stamps": [
            # Left tall executive glass tower (x=0..6, y=0..12)
            deck("gl_deck_steel", 0, 0, 6, 2),
            *wall_rows("gl_wall_glass_dubai", 0, 2, 9, 6, ground_row=False),
            *wall_rows("gl_wall_civic_white", 0, 9, 12, 6, ground_row=True),
            # Right vaulted convention & ballroom wing (x=6..12, y=4..12)
            deck("gl_deck_conc", 6, 4, 6, 2),
            *wall_rows("gl_wall_civic_white", 6, 6, 12, 6, ground_row=True),
            # Grounded tower penthouse + barrel-vault ballroom atrium skylight
            p("gl_prop_penthouse_2x2", 2, 0),
            p("gl_prop_hvac", 0, 1),
            p("m098_prop_atrium_vault_4x2", 7, 4),
            # Curtain-wall ribbons across tower + conference hall windows
            *[p("gl_win_ribbon", x, y) for y in (3, 5, 7) for x in (1, 2, 3, 4)],
            p("gl_win_shop_2x1", 7, 7),
            p("gl_win_shop_2x1", 9, 7),
            p("gl_sign_civic_2x1", 2, 9),
            p("gl_awning_blue_2x1", 8, 10),
            # Revolving main hotel lobby + dedicated conference hall portal (clean seam framing)
            p("m098_door_hotel_revolving_3x1", 1, 11),
            p("gl_win_casement_lit", 4, 11),
            p("gl_win_casement_lit", 7, 11),
            p("gl_door_civic_2x1", 8, 11),
            p("gl_win_casement_lit", 10, 11),
        ],
    })

    # 11. Boutique Design City Hotel (9x11)
    buildings.append({
        "id": "m098_boutique_design_hotel",
        "nameKo": "부티크 디자인 시티 호텔",
        "nameEn": "Boutique Design City Hotel",
        "category": "hotel",
        "style": "global-boutique-hotel",
        "interior": "boutique_hotel",
        "width": 9,
        "height": 11,
        "doorEvents": [
            {"x": 3, "y": 10, "w": 3, "h": 1},
        ],
        "tags": [
            "region:global", "hotel", "commercial", "boutique-hotel", "design-hotel", "rooftop-pool",
            "부티크호텔", "디자인호텔", "시티호텔", "루프탑풀", "도심호텔", "hospitality",
        ],
        "stamps": [
            # Compact high-design precast & white city hotel slab (x=0..9, y=0..11)
            deck("gl_deck_conc", 0, 0, 9, 2),
            *wall_rows("gl_wall_panelka", 0, 2, 8, 9, ground_row=False),
            *wall_rows("gl_wall_civic_white", 0, 8, 11, 9, ground_row=True),
            # Grounded rooftop plunge pool deck flanked by HVAC units
            p("gl_prop_hvac", 1, 0),
            p("m098_prop_rooftop_pool_3x2", 3, 0),
            p("gl_prop_hvac", 7, 0),
            # Stacked timber-louver balcony suites with central lit stairwell arches
            p("m098_win_resort_balcony_2x1", 1, 3),
            p("gl_win_arched", 4, 3),
            p("m098_win_resort_balcony_2x1", 6, 3),
            p("m098_win_resort_balcony_2x1", 1, 5),
            p("gl_win_arched", 4, 5),
            p("m098_win_resort_balcony_2x1", 6, 5),
            p("m098_win_resort_balcony_2x1", 1, 7),
            p("gl_win_arched", 4, 7),
            p("m098_win_resort_balcony_2x1", 6, 7),
            p("gl_win_arched", 4, 9),
            # Grand circular revolving lobby entrance + lounge windows
            p("gl_win_casement_lit", 1, 10),
            p("m098_door_hotel_revolving_3x1", 3, 10),
            p("gl_win_casement_lit", 7, 10),
        ],
    })

    # 12. Coastal Terrace Spa & Wellness Resort (13x9)
    buildings.append({
        "id": "m098_coastal_spa_wellness_resort",
        "nameKo": "해변 테라스 5성급 스파·웰니스 리조트",
        "nameEn": "Coastal Terrace Spa & Wellness Resort",
        "category": "hotel",
        "style": "global-coastal-resort",
        "interior": "spa_resort",
        "width": 13,
        "height": 9,
        "doorEvents": [
            {"x": 1, "y": 8, "w": 2, "h": 1},
            {"x": 5, "y": 8, "w": 3, "h": 1},
            {"x": 10, "y": 8, "w": 2, "h": 1},
        ],
        "tags": [
            "region:global", "hotel", "commercial", "spa", "wellness", "resort", "5-star", "coastal",
            "스파리조트", "웰니스리조트", "해변리조트", "5성급리조트", "루프탑수영장", "휴양호텔",
        ],
        "stamps": [
            # Central white-stucco spa terrace block (x=4..9, y=0..9)
            deck("gl_deck_sand", 4, 0, 5, 2),
            *wall_rows("gl_wall_civic_white", 4, 2, 9, 5, ground_row=True),
            # Symmetrical terracotta-roofed resort villa wings (x=0..4 & x=9..13, y=2..9)
            *sloped_roof("gl_roof_terra", 0, 2, 4, 2),
            *wall_rows("gl_wall_sandstone", 0, 4, 9, 4, ground_row=True),
            *sloped_roof("gl_roof_terra", 9, 2, 4, 2),
            *wall_rows("gl_wall_sandstone", 9, 4, 9, 4, ground_row=True),
            # Grounded rooftop infinity pool centered on central deck
            p("m098_prop_rooftop_pool_3x2", 5, 0),
            # Timber-louver resort suites & breezy coastal arched windows
            *[p("gl_win_arched", x, 3) for x in (5, 6, 7)],
            p("m098_win_resort_balcony_2x1", 1, 5),
            p("gl_win_arched", 5, 5),
            p("gl_win_arched", 7, 5),
            p("m098_win_resort_balcony_2x1", 10, 5),
            p("gl_awning_teal_2x1", 1, 7),
            p("gl_awning_teal_2x1", 10, 7),
            # Main revolving lobby & flanking spa garden entries
            p("gl_door_souq_2x1", 1, 8),
            p("m098_door_hotel_revolving_3x1", 5, 8),
            p("gl_door_souq_2x1", 10, 8),
        ],
    })

    # 13. Thermal Bathhouse & Wellness Spa Complex (12x8)
    buildings.append({
        "id": "m098_thermal_bathhouse_spa_center",
        "nameKo": "글로벌 온천 스파·테르메 웰니스 센터",
        "nameEn": "Thermal Bathhouse & Wellness Spa Complex",
        "category": "commercial",
        "style": "global-thermal-spa",
        "interior": "spa",
        "width": 12,
        "height": 8,
        "doorEvents": [
            {"x": 5, "y": 7, "w": 2, "h": 1},
        ],
        "tags": [
            "region:global", "hotel", "commercial", "spa", "thermal-bath", "wellness", "bathhouse",
            "온천스파", "테르메", "웰니스스파", "럭셔리스파", "스파센터", "휴양시설",
        ],
        "stamps": [
            # Central domed sandstone thermal rotunda (x=4..8, y=0..8)
            deck("gl_deck_sand", 4, 0, 4, 2),
            *wall_rows("gl_wall_sandstone", 4, 2, 8, 4, ground_row=True),
            # Flanking teal-roofed hydrotherapy & sauna wings (x=0..4 and x=8..12, y=2..8)
            *sloped_roof("gl_roof_teal", 0, 2, 4, 2),
            *wall_rows("gl_wall_civic_white", 0, 4, 8, 4, ground_row=True),
            *sloped_roof("gl_roof_teal", 8, 2, 4, 2),
            *wall_rows("gl_wall_civic_white", 8, 4, 8, 4, ground_row=True),
            # Grounded grand thermal bath dome on solid central deck
            p("gl_prop_dome_2x2", 5, 0),
            # Atmospheric mashrabiya & arched spa glazing
            p("gl_win_arched", 5, 3),
            p("gl_win_arched", 6, 3),
            p("gl_win_mashrabiya", 1, 5),
            p("gl_win_mashrabiya", 2, 5),
            p("gl_win_mashrabiya", 9, 5),
            p("gl_win_mashrabiya", 10, 5),
            p("gl_sign_civic_2x1", 5, 5),
            p("gl_awning_teal_2x1", 1, 6),
            p("gl_awning_teal_2x1", 9, 6),
            # Ceremonial spa entrance + flanking conservatory windows
            p("gl_win_shop_2x1", 1, 7),
            p("gl_door_civic_2x1", 5, 7),
            p("gl_win_shop_2x1", 9, 7),
        ],
    })

    # 14. Metropolitan Flagship Luxury Department Store (14x12)
    buildings.append({
        "id": "m098_flagship_luxury_dept_store",
        "nameKo": "메트로폴리탄 플래그십 명품 백화점",
        "nameEn": "Metropolitan Flagship Luxury Department Store",
        "category": "commercial",
        "style": "global-flagship-dept",
        "interior": "department_store",
        "width": 14,
        "height": 12,
        "doorEvents": [
            {"x": 1, "y": 11, "w": 2, "h": 1},
            {"x": 6, "y": 11, "w": 2, "h": 1},
            {"x": 11, "y": 11, "w": 2, "h": 1},
        ],
        "tags": [
            "region:global", "commercial", "department-store", "flagship", "luxury-retail",
            "백화점", "명품백화점", "플래그십스토어", "대형백화점", "쇼핑몰", "mall",
        ],
        "stamps": [
            # Monumental 12-row white limestone & glass flagship block (x=0..14, y=0..12)
            deck("gl_deck_steel", 0, 0, 14, 2),
            *wall_rows("gl_wall_civic_white", 0, 2, 5, 14, ground_row=False),
            *wall_rows("gl_wall_glass_dubai", 0, 5, 9, 14, ground_row=False),
            *wall_rows("gl_wall_civic_white", 0, 9, 12, 14, ground_row=True),
            # Grounded grand barrel-vault atrium flanked by twin elevator penthouses
            p("gl_prop_penthouse_2x2", 1, 0),
            p("m098_prop_atrium_vault_4x2", 5, 0),
            p("gl_prop_penthouse_2x2", 11, 0),
            # Architectural upper cornice windows & sweeping curtain-wall floors
            *[p("gl_win_arched", x, 3) for x in (1, 3, 5, 6, 7, 8, 10, 12)],
            *[p("gl_win_ribbon", x, 6) for x in (1, 2, 4, 5, 6, 7, 8, 9, 11, 12)],
            p("gl_win_shop_2x1", 1, 8),
            p("gl_win_shop_2x1", 5, 8),
            p("gl_win_shop_2x1", 8, 8),
            p("gl_win_shop_2x1", 11, 8),
            p("gl_sign_civic_2x1", 6, 9),
            p("gl_awning_teal_2x1", 1, 10),
            p("gl_awning_blue_2x1", 6, 10),
            p("gl_awning_teal_2x1", 11, 10),
            # Triple avenue flagship entrances & luxury vitrines
            p("gl_door_terminal_2x1", 1, 11),
            p("gl_win_shop_2x1", 4, 11),
            p("gl_door_civic_2x1", 6, 11),
            p("gl_win_shop_2x1", 8, 11),
            p("gl_door_terminal_2x1", 11, 11),
        ],
    })

    # 15. Open-Air Designer Outlet Village Pavilion (14x7)
    buildings.append({
        "id": "m098_designer_outlet_pavilion",
        "nameKo": "교외 프리미엄 디자이너 아울렛 파빌리온",
        "nameEn": "Open-Air Designer Outlet Village Pavilion",
        "category": "commercial",
        "style": "global-outlet-village",
        "interior": "outlet_mall",
        "width": 14,
        "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 2, "h": 1},
            {"x": 6, "y": 6, "w": 2, "h": 1},
            {"x": 11, "y": 6, "w": 2, "h": 1},
        ],
        "tags": [
            "region:global", "commercial", "outlet", "outlet-mall", "pavilion", "shopping-village",
            "아울렛", "프리미엄아울렛", "디자이너아울렛", "쇼핑파빌리온", "mall", "retail",
        ],
        "stamps": [
            # Central terracotta-roofed sandstone outlet pavilion (x=4..10, y=0..7)
            *sloped_roof("gl_roof_terra", 4, 0, 6, 2),
            *wall_rows("gl_wall_sandstone", 4, 2, 7, 6, ground_row=True),
            # Flanking teal-roofed designer boutique wings (x=0..4 & x=10..14, y=1..7)
            *sloped_roof("gl_roof_teal", 0, 1, 4, 2),
            *wall_rows("gl_wall_civic_white", 0, 3, 7, 4, ground_row=True),
            *sloped_roof("gl_roof_teal", 10, 1, 4, 2),
            *wall_rows("gl_wall_civic_white", 10, 3, 7, 4, ground_row=True),
            # Boutique upper balconies, arched windows & colorful shop awnings
            p("m098_win_resort_balcony_2x1", 6, 3),
            p("gl_win_arched", 1, 4),
            p("gl_win_arched", 2, 4),
            p("gl_win_arched", 11, 4),
            p("gl_win_arched", 12, 4),
            p("gl_awning_red_2x1", 1, 5),
            p("gl_awning_teal_2x1", 6, 5),
            p("gl_awning_blue_2x1", 11, 5),
            # Triple designer boutique entrances & display fronts
            p("gl_door_terminal_2x1", 1, 6),
            p("gl_win_shop_2x1", 4, 6),
            p("gl_door_souq_2x1", 6, 6),
            p("gl_win_shop_2x1", 8, 6),
            p("gl_door_terminal_2x1", 11, 6),
        ],
    })

    # 16. Urban Vertical Fashion Mall Tower (10x12)
    buildings.append({
        "id": "m098_urban_vertical_fashion_mall",
        "nameKo": "도심 수직형 패션 복합 쇼핑몰",
        "nameEn": "Urban Vertical Fashion Mall Tower",
        "category": "commercial",
        "style": "global-vertical-mall",
        "interior": "shopping_mall",
        "width": 10,
        "height": 12,
        "doorEvents": [
            {"x": 4, "y": 11, "w": 2, "h": 1},
        ],
        "tags": [
            "region:global", "commercial", "shopping-mall", "fashion-mall", "vertical-mall",
            "패션몰", "복합쇼핑몰", "도심쇼핑타워", "수직쇼핑몰", "mall", "retail",
        ],
        "stamps": [
            # High-density metropolitan vertical glass fashion tower (x=0..10, y=0..12)
            deck("gl_deck_steel", 0, 0, 10, 2),
            *wall_rows("gl_wall_glass_dubai", 0, 2, 9, 10, ground_row=False),
            *wall_rows("gl_wall_civic_white", 0, 9, 12, 10, ground_row=True),
            # Grounded barrel-vault skylight + rooftop mechanical units
            p("m098_prop_atrium_vault_4x2", 3, 0),
            p("gl_prop_hvac", 1, 0),
            p("gl_prop_hvac", 8, 0),
            p("gl_prop_antenna", 8, 1),
            # Stacked vertical showroom glass bays & ribbon windows
            p("gl_win_shop_2x1", 1, 3),
            p("gl_win_shop_2x1", 4, 3),
            p("gl_win_shop_2x1", 7, 3),
            *[p("gl_win_ribbon", x, 5) for x in (1, 2, 4, 5, 7, 8)],
            p("gl_win_shop_2x1", 1, 7),
            p("gl_win_shop_2x1", 4, 7),
            p("gl_win_shop_2x1", 7, 7),
            p("gl_sign_civic_2x1", 4, 9),
            p("gl_awning_blue_2x1", 1, 10),
            p("gl_awning_blue_2x1", 7, 10),
            # Ground-floor fashion flagship entrance & panoramic vitrines
            p("gl_win_shop_2x1", 1, 11),
            p("gl_door_terminal_2x1", 4, 11),
            p("gl_win_shop_2x1", 7, 11),
        ],
    })

    # 17. Waterfront Terraced Lifestyle Mall & Cineplex (15x9)
    buildings.append({
        "id": "m098_waterfront_lifestyle_mall",
        "nameKo": "워터프론트 테라스 라이프스타일 몰",
        "nameEn": "Waterfront Terraced Lifestyle Mall",
        "category": "commercial",
        "style": "global-lifestyle-mall",
        "interior": "shopping_mall",
        "width": 15,
        "height": 9,
        "doorEvents": [
            {"x": 2, "y": 8, "w": 2, "h": 1},
            {"x": 10, "y": 8, "w": 3, "h": 1},
        ],
        "tags": [
            "region:global", "commercial", "hotel", "shopping-mall", "lifestyle-mall", "cinema", "waterfront",
            "라이프스타일몰", "워터프론트몰", "복합문화공간", "테라스쇼핑몰", "극장몰", "루프탑풀",
        ],
        "stamps": [
            # Left glass-atrium retail hall (x=0..7, y=0..9)
            deck("gl_deck_conc", 0, 0, 7, 2),
            *wall_rows("gl_wall_glass_dubai", 0, 2, 6, 7, ground_row=False),
            *wall_rows("gl_wall_civic_white", 0, 6, 9, 7, ground_row=True),
            # Right sandstone dining, cinema & rooftop-lounge wing (x=7..15, y=1..9)
            deck("gl_deck_sand", 7, 1, 8, 2),
            *wall_rows("gl_wall_sandstone", 7, 3, 9, 8, ground_row=True),
            # Grounded barrel-vault skylight on left deck + rooftop lounge pool on right deck
            p("m098_prop_atrium_vault_4x2", 1, 0),
            p("gl_prop_hvac", 5, 0),
            p("m098_prop_rooftop_pool_3x2", 10, 1),
            p("gl_prop_skylight_2x1", 7, 1),
            # Retail glass bays, terrace dining balconies & cinema marquee
            p("gl_win_shop_2x1", 1, 3),
            p("gl_win_shop_2x1", 4, 3),
            p("m098_win_resort_balcony_2x1", 8, 4),
            p("m098_win_resort_balcony_2x1", 12, 4),
            p("gl_win_shop_2x1", 1, 6),
            p("gl_sign_civic_2x1", 4, 6),
            p("gl_awning_teal_2x1", 2, 7),
            p("m098_awning_cinema_marquee_3x1", 10, 7),
            # Dual entrances: glass retail hall + cinema/lounge revolving lobby
            p("gl_door_terminal_2x1", 2, 8),
            p("gl_win_shop_2x1", 5, 8),
            p("gl_win_casement_lit", 8, 8),
            p("m098_door_hotel_revolving_3x1", 10, 8),
            p("gl_win_casement_lit", 13, 8),
        ],
    })

    # 18. Airport Transit Business Hotel (12x10)
    buildings.append({
        "id": "m098_airport_transit_business_hotel",
        "nameKo": "에어포트 트랜짓 비즈니스 호텔",
        "nameEn": "Airport Transit Business Hotel",
        "category": "hotel",
        "style": "global-transit-hotel",
        "interior": "business_hotel",
        "width": 12,
        "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 1, "h": 1},
            {"x": 5, "y": 9, "w": 2, "h": 1},
            {"x": 10, "y": 9, "w": 1, "h": 1},
        ],
        "tags": [
            "region:global", "hotel", "commercial", "business-hotel", "airport-hotel", "transit-hotel",
            "공항호텔", "비즈니스호텔", "트랜짓호텔", "헬리패드", "5성급호텔", "hospitality",
        ],
        "stamps": [
            # Sleek horizontal aviation-district transit hotel (x=0..12, y=0..10)
            deck("gl_deck_steel", 0, 0, 12, 3),
            *wall_rows("gl_wall_panelka", 0, 3, 7, 12, ground_row=False),
            *wall_rows("gl_wall_glass_dubai", 0, 7, 10, 12, ground_row=True),
            # Grounded helipad, rooftop mechanical penthouse, solar & sat dish on 12x3 steel deck
            p("gl_prop_helipad_3x3", 1, 0),
            p("gl_prop_penthouse_2x2", 6, 0),
            p("gl_prop_solar_2x1", 9, 0),
            p("gl_prop_sat_dish", 9, 2),
            # Continuous aerodynamic hotel guestroom window bands
            *[p("gl_win_ribbon", x, 4) for x in (1, 2, 3, 5, 6, 8, 9, 10)],
            *[p("gl_win_casement_lit", x, 6) for x in (1, 3, 5, 6, 8, 10)],
            p("gl_sign_civic_2x1", 5, 7),
            p("gl_awning_blue_2x1", 5, 8),
            # Ground-floor terminal shuttle entrance + side crew/VIP doors
            p("gl_door_apt_1x1", 1, 9),
            p("gl_win_shop_2x1", 2, 9),
            p("gl_door_terminal_2x1", 5, 9),
            p("gl_win_shop_2x1", 8, 9),
            p("gl_door_apt_1x1", 10, 9),
        ],
    })

    # 19. Home Furnishing & Appliance Megastore (12x7)
    buildings.append({
        "id": "m098_home_furnishing_megastore",
        "nameKo": "대형 홈퍼니싱·가전 하이퍼스토어",
        "nameEn": "Home Furnishing & Appliance Megastore",
        "category": "commercial",
        "style": "global-megastore",
        "interior": "hypermarket",
        "width": 12,
        "height": 7,
        "doorEvents": [
            {"x": 2, "y": 6, "w": 2, "h": 1},
            {"x": 9, "y": 6, "w": 2, "h": 1},
        ],
        "tags": [
            "region:global", "commercial", "hypermarket", "megastore", "furniture", "electronics",
            "홈퍼니싱", "가구백화점", "가전양판점", "하이퍼스토어", "대형매장", "big-box", "retail",
        ],
        "stamps": [
            # Clean big-box showroom deck & ribbed facade (x=0..12, y=0..7)
            deck("gl_deck_steel", 0, 0, 12, 2),
            *wall_rows("gl_wall_industrial", 0, 2, 5, 12, ground_row=False),
            *wall_rows("gl_wall_civic_white", 0, 5, 7, 12, ground_row=True),
            # Grounded barrel-vault showroom skylight flanked by rooftop solar arrays
            p("gl_prop_solar_2x1", 1, 0),
            p("m098_prop_atrium_vault_4x2", 4, 0),
            p("gl_prop_solar_2x1", 9, 0),
            # Bold twin hypermarket fascia bands & showroom display glass
            p("m098_sign_hypermarket_band_3x1", 1, 3),
            p("gl_win_factory_2x1", 5, 3),
            p("m098_sign_hypermarket_band_3x1", 8, 3),
            p("gl_awning_blue_2x1", 2, 5),
            p("gl_awning_teal_2x1", 5, 5),
            # Customer showroom portal + furniture pickup loading dock
            p("gl_door_terminal_2x1", 2, 6),
            p("gl_win_shop_2x1", 5, 6),
            p("gl_door_loading_2x1", 9, 6),
        ],
    })

    # 20. Private Garden Wellness Spa Pavilion (7x6)
    buildings.append({
        "id": "m098_luxury_wellness_garden_spa_villa",
        "nameKo": "프라이빗 가든 웰니스 스파 파빌리온",
        "nameEn": "Private Garden Wellness Spa Pavilion",
        "category": "hotel",
        "style": "global-spa-villa",
        "interior": "spa",
        "width": 7,
        "height": 6,
        "doorEvents": [
            {"x": 2, "y": 5, "w": 3, "h": 1},
        ],
        "tags": [
            "region:global", "hotel", "commercial", "spa", "wellness", "resort-villa", "rooftop-pool",
            "프라이빗스파", "웰니스파빌리온", "풀빌라", "부티크스파", "리조트빌라", "휴양스파",
        ],
        "stamps": [
            # Intimate boutique sandstone spa pavilion with rooftop plunge pool (x=0..7, y=0..6)
            deck("gl_deck_sand", 0, 0, 7, 2),
            *wall_rows("gl_wall_sandstone", 0, 2, 6, 7, ground_row=True),
            # Grounded rooftop plunge pool & garden terrace centered on 7x2 deck
            p("m098_prop_rooftop_pool_3x2", 2, 0),
            # Twin timber-louver spa suite balconies
            p("m098_win_resort_balcony_2x1", 1, 3),
            p("m098_win_resort_balcony_2x1", 4, 3),
            # Ground-floor circular revolving spa lobby portal
            p("m098_door_hotel_revolving_3x1", 2, 5),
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
