"""Pack `m093_gl_dubai_supertalls` — 두바이·도하·아부다비 은빛/청록 유리 초고층 마천루·럭셔리 호텔·대형몰 20종 (Global Modern 2,000).

Generates 6 bespoke 16px modular architectural parts (`m093_*`) into:
  tiledata/modern-city/global2000/packs/m093_gl_dubai_supertalls/parts/
and compiles 20 distinct Dubai, Doha, and Abu Dhabi silver-and-turquoise glass supertalls,
sculpted sail-fin luxury hotels, waterfront residential towers, financial centers, and
grand desert megamalls via `build_modern_pack(...)` into:
  tiledata/modern-city/global2000/packs/m093_gl_dubai_supertalls/

Strict guarantees:
  - Locked `fable-city.json` palette (pv=0, av=0, #000000=0px, dark0Ratio<=0.32, pixelDiff=0)
  - Every bespoke part is a single 8-connected component
  - >= 2 roof rows on every volume; grounded rooftop props only on solid roof cells
  - Zero floating 8-connected components; zero opening overlaps
  - Flush bottom-row `doorEvents` matching every entrance
"""
from __future__ import annotations

import math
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

PACK_ID = "m093_gl_dubai_supertalls"
PACK_CODE = "m093"
REGION = "global"
PACK_TITLE = "두바이·도하·아부다비 은빛/청록 유리 초고층 마천루·럭셔리 호텔·대형몰 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# Strict Single-Component Gate for Bespoke Parts
# ---------------------------------------------------------------------------

def _assert_single_component(im: Image.Image, label: str) -> None:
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
                        nx = x + dx
                        if 0 <= nx < w and mask[ny, nx] and not visited[ny, nx]:
                            visited[ny, nx] = True
                            q.append((ny, nx))
    assert comps == 1, f"{label}: expected 1 8-connected component, got {comps}"


# ---------------------------------------------------------------------------
# 6 Bespoke Gulf Supertall & Luxury Architectural Parts (`m093_*`)
# ---------------------------------------------------------------------------

def make_m093_crown_dubai_spire_2x2() -> Image.Image:
    """32x32 Tapered silver-turquoise Burj-inspired telescoping supertall spire crown."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    st_out = rc("steel", 0)
    st_dk = rc("steel", 1)
    st_lo = rc("steel", 2)
    st_md = rc("steel", 4)
    st_hi = rc("steel", 5)
    cw_lo = rc("coolwhite", 2)
    cw_md = rc("coolwhite", 4)
    cw_hi = rc("coolwhite", 5)
    wh_top = rc("white", 6)
    gl_dk = rc("glass", 1)
    gl_lo = rc("glass", 2)
    gl_md = rc("glass", 4)
    gl_hi = rc("glass", 5)
    gl_lt = rc("glass", 6)
    tl_out = rc("teal", 0)
    tl_lo = rc("teal", 2)
    tl_md = rc("teal", 3)
    tl_hi = rc("teal", 4)
    tl_lt = rc("teal", 5)
    yl_md = rc("yellow", 3)
    yl_hi = rc("yellow", 5)
    rd_hi = rc("red", 4)
    rd_lt = rc("red", 5)

    # 1. Needle pinnacle spire & glowing aviation beacon (y=1..10, grounded onto lantern)
    _fill(im, 15, 1, 17, 3, rd_hi)
    _set(im, 15, 1, rd_lt)
    _set(im, 16, 2, yl_hi)
    _fill(im, 14, 3, 18, 10, st_out)
    _fill(im, 15, 3, 17, 10, wh_top)
    _fill(im, 16, 4, 17, 10, cw_md)
    # Tapered spire collar rings
    _fill(im, 13, 7, 19, 10, st_out)
    _fill(im, 14, 8, 18, 10, cw_hi)
    _fill(im, 16, 8, 18, 10, st_md)
    _fill(im, 14, 7, 18, 8, wh_top)

    # 2. Upper telescoping turquoise-glass lantern tier (y=10..17, x=10..22)
    _fill(im, 10, 10, 22, 17, tl_out)
    _fill(im, 11, 10, 21, 11, wh_top)
    _fill(im, 11, 11, 21, 16, gl_md)
    _fill(im, 11, 11, 15, 16, tl_lt)
    _fill(im, 17, 11, 21, 16, gl_lo)
    # Vertical brushed-silver structural fins
    for fx in (11, 14, 17, 20):
        _fill(im, fx, 11, fx + 1, 16, wh_top if fx < 16 else cw_md)
    # Diagonal sky highlight
    _set(im, 12, 12, gl_lt)
    _set(im, 13, 11, gl_lt)
    _set(im, 15, 13, gl_lt)
    _fill(im, 10, 16, 22, 17, yl_hi)
    _fill(im, 17, 16, 22, 17, yl_md)

    # 3. Main chamfered silver-turquoise supertall crown drum (y=17..26, x=6..26)
    _fill(im, 6, 17, 26, 26, tl_out)
    _fill(im, 7, 17, 25, 18, wh_top)
    _fill(im, 7, 18, 25, 25, gl_md)
    _fill(im, 7, 18, 13, 25, tl_hi)
    _fill(im, 19, 18, 25, 25, gl_lo)
    # Flanking stepped silver buttress fins (Burj-style stepped silhouette)
    _fill(im, 5, 20, 7, 26, st_out)
    _fill(im, 6, 20, 7, 26, wh_top)
    _fill(im, 25, 20, 27, 26, st_out)
    _fill(im, 25, 20, 26, 26, cw_lo)
    # Crisp vertical silver fins & illuminated cyan-glass slits
    for fx in (8, 11, 15, 16, 20, 23):
        _fill(im, fx, 18, fx + 1, 25, wh_top if fx < 16 else cw_md)
    for gx, gy in ((9, 20), (10, 19), (12, 22), (13, 21), (17, 20), (18, 19)):
        _set(im, gx, gy, gl_lt)
    for gx, gy in ((9, 23), (13, 23), (18, 23), (21, 23)):
        _set(im, gx, gy, tl_lt)
    # Champagne-gold executive crown accent band
    _fill(im, 7, 24, 25, 25, yl_hi)
    _fill(im, 18, 24, 25, 25, yl_md)

    # 4. Grounded metallic octagonal base skirt (y=26..32, x=3..29)
    _fill(im, 3, 26, 29, 32, st_out)
    _fill(im, 4, 26, 28, 27, wh_top)
    _fill(im, 4, 27, 28, 30, cw_hi)
    _fill(im, 18, 27, 28, 30, st_hi)
    _fill(im, 4, 30, 28, 31, st_lo)
    # Subtle mechanical penthouse exhaust louver slits along base skirt
    for lx in (7, 11, 15, 19, 23):
        _fill(im, lx, 28, lx + 2, 30, gl_dk)
        _set(im, lx, 28, tl_md)
    _fill(im, 4, 31, 28, 32, st_dk)
    return im


def make_m093_crown_sail_parapet_3x2() -> Image.Image:
    """48x32 Sculpted sail-fin penthouse glass parapet & aerodynamic Gulf crown."""
    im = Image.new("RGBA", (48, 32), TRANSPARENT)
    st_out = rc("steel", 0)
    st_dk = rc("steel", 1)
    st_lo = rc("steel", 2)
    st_md = rc("steel", 4)
    cw_lo = rc("coolwhite", 2)
    cw_md = rc("coolwhite", 4)
    cw_hi = rc("coolwhite", 5)
    wh_top = rc("white", 6)
    gl_dk = rc("glass", 1)
    gl_lo = rc("glass", 2)
    gl_md = rc("glass", 4)
    gl_hi = rc("glass", 5)
    gl_lt = rc("glass", 6)
    tl_out = rc("teal", 0)
    tl_lo = rc("teal", 2)
    tl_md = rc("teal", 3)
    tl_hi = rc("teal", 4)
    tl_lt = rc("teal", 5)
    yl_md = rc("yellow", 3)
    yl_hi = rc("yellow", 5)

    # 1. Sweeping sculpted billowing sail silhouette (y=3..26, x=3..45)
    # Crest peaks gracefully left-of-center (x=21, y=3) and arcs downward cleanly on both wings
    def sail_top_y(x: int) -> int:
        # Smooth aerodynamic double-curve peak
        norm = (x - 21.5) / 21.5
        curve = 3.2 + 15.8 * (norm * norm) - 2.2 * norm
        return int(round(max(3.0, min(20.0, curve))))

    for x in range(3, 45):
        ty = sail_top_y(x)
        # Outer dark teal outline on crest
        _set(im, x, ty - 1, tl_out)
        # Bright gleaming silver crest trim (2px)
        _set(im, x, ty, wh_top if x < 28 else cw_hi)
        _set(im, x, ty + 1, cw_hi if x < 28 else cw_md)
        for y in range(ty + 2, 26):
            # Curved glass facade with sunlit left-to-right turquoise-blue gradient
            if x == 3 or x == 44:
                col = tl_out
            elif x == 4:
                col = wh_top
            elif x == 43:
                col = st_lo
            else:
                # Diagonal silver exoskeleton cross-bracing (Burj Al Arab / Lusail vibe)
                diag_a = (x + y * 2) % 14 == 0
                diag_b = (x - y * 2) % 14 == 0
                horiz = y in (13, 19)
                if horiz:
                    col = wh_top if x < 24 else cw_md
                elif diag_a or diag_b:
                    col = cw_hi if x < 26 else cw_lo
                else:
                    # Shimmering reflective glass panels
                    if x < 18:
                        col = tl_lt if (x + y) % 5 == 0 else (gl_hi if y < 16 else tl_hi)
                    elif x < 31:
                        col = gl_lt if (x + y) % 7 == 0 else (gl_md if y < 18 else tl_md)
                    else:
                        col = tl_lo if y >= 18 else gl_lo
            _set(im, x, y, col)

    # Central dramatic silver dorsal spine fin rising along x=20..23
    _fill(im, 20, 2, 23, 26, st_out)
    _fill(im, 21, 2, 22, 26, wh_top)
    _fill(im, 22, 3, 23, 26, cw_md)
    _set(im, 21, 1, wh_top)
    _set(im, 22, 1, cw_hi)

    # Glowing champagne-gold sky-penthouse terrace accent arc inside glass sail (y=21..25)
    for x in range(8, 40):
        if x in (20, 21, 22):
            continue
        _set(im, x, 22, yl_hi if x < 26 else yl_md)
        if x % 3 != 0:
            _set(im, x, 24, gl_lt if x < 22 else tl_hi)

    # 2. Grounded metallic parapet deck skirt (y=26..32, x=2..46)
    _fill(im, 2, 26, 46, 32, st_out)
    _fill(im, 3, 26, 45, 27, wh_top)
    _fill(im, 3, 27, 45, 28, tl_hi)
    _fill(im, 28, 27, 45, 28, tl_md)
    _fill(im, 3, 28, 45, 30, cw_hi)
    _fill(im, 26, 28, 45, 30, st_md)
    _fill(im, 3, 30, 45, 31, st_lo)
    for rx in range(6, 43, 6):
        _fill(im, rx, 28, rx + 2, 30, gl_dk)
    _fill(im, 3, 31, 45, 32, st_dk)
    return im


def make_m093_win_diagrid_bay_2x1() -> Image.Image:
    """32x16 Diamond diagrid metallic curtain-wall bay for Gulf supertalls."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("steel", 0)
    st_dk = rc("steel", 1)
    st_lo = rc("steel", 2)
    st_md = rc("steel", 4)
    cw_md = rc("coolwhite", 4)
    cw_hi = rc("coolwhite", 5)
    wh_top = rc("white", 6)
    gl_dk = rc("glass", 1)
    gl_lo = rc("glass", 2)
    gl_md = rc("glass", 3)
    gl_hi = rc("glass", 5)
    gl_lt = rc("glass", 6)
    tl_md = rc("teal", 3)
    tl_hi = rc("teal", 4)
    yl_md = rc("yellow", 3)
    yl_hi = rc("yellow", 5)

    # Outer precision aluminum mullion frame
    _fill(im, 1, 1, 31, 15, st_out)
    _fill(im, 2, 2, 30, 13, gl_md)
    _fill(im, 2, 2, 30, 4, gl_dk)
    _fill(im, 2, 4, 30, 6, gl_lo)
    _fill(im, 2, 9, 30, 13, tl_md)

    # Subtle warm interior lit executive office triangles inside select diagrid facets
    _fill(im, 9, 6, 13, 10, yl_md)
    _fill(im, 10, 7, 12, 9, yl_hi)
    _fill(im, 21, 5, 25, 9, yl_md)
    _fill(im, 22, 6, 24, 8, yl_hi)

    # Sunlit diagonal sky catchlights across glass facets
    for gx, gy in ((4, 6), (5, 5), (6, 4), (15, 7), (16, 6), (17, 5), (26, 7), (27, 6)):
        _set(im, gx, gy, gl_lt if (gx + gy) % 2 == 0 else gl_hi)
    for gx, gy in ((4, 10), (15, 11), (26, 10)):
        _set(im, gx, gy, tl_hi)

    # Crisp 45-degree silver metallic diamond diagrid exoskeleton (period = 10px)
    for y in range(2, 13):
        for x in range(2, 30):
            a = (x + y - 2) % 10
            b = (x - y + 18) % 10
            if a == 0 or b == 0:
                _set(im, x, y, wh_top if x < 20 else cw_hi)
            elif a == 1 or b == 1:
                _set(im, x, y, st_lo if y > 7 else cw_md)

    # Metallic structural node bosses where diagonals intersect (y=7, x=6,11,16,21,26)
    for nx in (6, 16, 26):
        _fill(im, nx, 6, nx + 2, 8, wh_top)
        _set(im, nx + 1, 7, st_md)
    for nx in (11, 21):
        _fill(im, nx, 2, nx + 2, 3, wh_top)
        _fill(im, nx, 12, nx + 2, 13, cw_hi)

    # Top anodized spandrel edge & bottom metallic drip sill
    _fill(im, 2, 1, 30, 2, wh_top)
    _fill(im, 1, 13, 31, 14, wh_top)
    _fill(im, 1, 14, 31, 15, st_dk)
    return im


def make_m093_door_hotel_portico_3x1() -> Image.Image:
    """48x16 Gold-trimmed 5-star luxury hotel porte-cochere grand entrance (flush y=15)."""
    im = Image.new("RGBA", (48, 16), TRANSPARENT)
    st_out = rc("steel", 0)
    st_dk = rc("steel", 1)
    st_lo = rc("steel", 2)
    cw_md = rc("coolwhite", 4)
    cw_hi = rc("coolwhite", 5)
    wh_top = rc("white", 6)
    cr_md = rc("cream", 4)
    cr_hi = rc("cream", 6)
    kn_lo = rc("kinari", 2)
    gl_dk = rc("glass", 1)
    gl_lo = rc("glass", 2)
    gl_md = rc("glass", 4)
    gl_lt = rc("glass", 6)
    tl_hi = rc("teal", 4)
    yl_dk = rc("yellow", 1)
    yl_lo = rc("yellow", 2)
    yl_md = rc("yellow", 3)
    yl_hi = rc("yellow", 4)
    yl_lt = rc("yellow", 5)
    or_md = rc("orange", 4)
    rd_lo = rc("red", 2)
    rd_md = rc("red", 3)
    rd_hi = rc("red", 4)

    # 1. Cantilevered brushed-silver & champagne-gold porte-cochere canopy (y=0..4)
    _fill(im, 0, 0, 48, 1, st_out)
    _fill(im, 0, 1, 48, 2, wh_top)
    _fill(im, 0, 2, 48, 3, yl_hi)
    _fill(im, 0, 2, 16, 3, yl_lt)
    _fill(im, 0, 3, 48, 4, yl_dk)
    # Recessed glowing soffit downlights under canopy
    for lx in (5, 11, 17, 23, 24, 30, 36, 42):
        _set(im, lx, 3, yl_lt)

    # 2. Outer marble & gold portal piers (x=1..7 and x=41..47, y=4..14)
    _fill(im, 1, 4, 47, 16, st_out)
    for px0, is_left in ((2, True), (42, False)):
        _fill(im, px0, 4, px0 + 4, 14, cr_hi if is_left else cr_md)
        _fill(im, px0, 4, px0 + 1, 14, wh_top if is_left else cr_hi)
        _fill(im, px0 + 2, 4, px0 + 3, 14, yl_hi if is_left else yl_md)
        _fill(im, px0 + 3, 4, px0 + 4, 14, kn_lo)

    # 3. Panoramic turquoise glass flanking bays + grand glowing golden revolving lobby doors
    _fill(im, 6, 4, 42, 14, gl_dk)
    # Left & right turquoise glass sidelights (x=7..16 and x=32..41)
    for bx0 in (7, 32):
        _fill(im, bx0, 5, bx0 + 9, 13, gl_lo)
        _fill(im, bx0, 9, bx0 + 9, 13, gl_md)
        _fill(im, bx0 + 4, 4, bx0 + 5, 14, cw_hi)
        # Diagonal glass sky reflection
        for k in range(4):
            _set(im, bx0 + 1 + k, 11 - k, gl_lt)
            _set(im, bx0 + 5 + k, 10 - k, tl_hi)

    # Central golden-framed revolving luxury hotel vestibule (x=16..32, y=4..14)
    _fill(im, 16, 4, 32, 14, yl_dk)
    _fill(im, 17, 4, 31, 5, yl_lt)
    _fill(im, 17, 5, 31, 14, yl_hi)
    # Warm chandelier-lit lobby interior behind clear glass
    _fill(im, 18, 5, 23, 13, or_md)
    _fill(im, 25, 5, 30, 13, or_md)
    _fill(im, 19, 6, 22, 11, yl_lt)
    _fill(im, 26, 6, 29, 11, yl_lt)
    # Sparkling lobby chandelier highlights + central brass revolving shaft
    _set(im, 20, 6, wh_top)
    _set(im, 27, 6, wh_top)
    _fill(im, 23, 5, 25, 14, yl_lo)
    _fill(im, 23, 5, 24, 14, yl_lt)
    # Brass push-bars
    _fill(im, 19, 10, 22, 11, yl_dk)
    _fill(im, 26, 10, 29, 11, yl_dk)

    # 4. Polished white-marble arrival steps & royal red-gold VIP carpet (flush y=14..15)
    _fill(im, 1, 13, 47, 14, wh_top)
    _fill(im, 1, 14, 47, 15, cw_md)
    _fill(im, 1, 15, 47, 16, st_dk)
    # Royal arrival red carpet centered under revolving door
    _fill(im, 19, 13, 29, 16, yl_hi)
    _fill(im, 20, 13, 28, 16, rd_md)
    _fill(im, 20, 13, 28, 14, rd_hi)
    _fill(im, 20, 15, 28, 16, rd_lo)
    return im


def make_m093_prop_skypool_3x1() -> Image.Image:
    """48x16 Rooftop infinity sky-pool deck with marble coping, loungers & cabanas."""
    im = Image.new("RGBA", (48, 16), TRANSPARENT)
    st_out = rc("steel", 0)
    st_lo = rc("steel", 2)
    cw_md = rc("coolwhite", 4)
    cw_hi = rc("coolwhite", 5)
    wh_top = rc("white", 6)
    cr_md = rc("cream", 4)
    cr_hi = rc("cream", 6)
    gl_md = rc("glass", 4)
    gl_hi = rc("glass", 5)
    gl_lt = rc("glass", 6)
    tl_dk = rc("teal", 1)
    tl_lo = rc("teal", 2)
    tl_md = rc("teal", 3)
    tl_hi = rc("teal", 4)
    tl_lt = rc("teal", 5)
    bl_md = rc("blue", 4)
    yl_hi = rc("yellow", 4)
    yl_lt = rc("yellow", 5)
    fg_lo = rc("foliage", 2)
    fg_md = rc("foliage", 4)
    fg_hi = rc("foliage", 5)

    # 1. Grounded travertine-and-marble pool terrace slab (x=1..47, y=1..15)
    _fill(im, 1, 1, 47, 15, st_out)
    _fill(im, 2, 2, 46, 13, cr_hi)
    _fill(im, 2, 2, 46, 3, wh_top)
    # Subtle stone paver joints on left/right aprons
    for px in (5, 8, 39, 42):
        _fill(im, px, 2, px + 1, 13, cr_md)
    # Glass infinity balustrade along front deck rim (y=13..15)
    _fill(im, 2, 13, 46, 14, cw_hi)
    _fill(im, 10, 13, 38, 14, gl_lt)
    _fill(im, 2, 14, 46, 15, st_lo)

    # 2. Luminous turquoise-cyan rooftop infinity pool basin (x=10..38, y=3..12)
    _fill(im, 9, 2, 39, 13, cw_md)
    _fill(im, 10, 3, 38, 12, tl_hi)
    # Recessed north pool wall shadow under coping
    _fill(im, 10, 3, 38, 4, tl_dk)
    _fill(im, 10, 4, 38, 5, tl_md)
    # Deeper azure edge accent & vivid sunlit water gradient
    _fill(im, 10, 10, 38, 12, bl_md)
    _fill(im, 11, 5, 37, 10, tl_lt)
    # Crisp horizontal sunlit water caustic shimmer streaks
    for rx, ry, rlen in ((12, 6, 5), (21, 5, 6), (30, 7, 5), (15, 8, 6), (25, 9, 5), (19, 10, 4)):
        _fill(im, rx, ry, rx + rlen, ry + 1, gl_lt)
    for sx, sy in ((13, 6), (23, 5), (32, 7), (17, 8)):
        _set(im, sx, sy, wh_top)
    # Sleek chrome pool access steps on left inner corner
    _fill(im, 10, 5, 12, 9, cw_hi)
    _set(im, 10, 6, tl_lo)
    _set(im, 10, 8, tl_lo)

    # 3. Flanking luxury resort sun-loungers, turquoise parasols & rooftop palm planters
    # Left apron (x=2..9)
    _fill(im, 2, 3, 5, 6, fg_lo)
    _fill(im, 2, 3, 4, 5, fg_md)
    _set(im, 3, 3, fg_hi)
    # White sun-lounger + turquoise umbrella
    _fill(im, 3, 8, 8, 11, cw_md)
    _fill(im, 4, 8, 8, 10, wh_top)
    _fill(im, 5, 4, 9, 8, tl_dk)
    _fill(im, 6, 4, 8, 7, tl_lt)
    _set(im, 6, 5, yl_lt)

    # Right apron (x=39..46)
    _fill(im, 43, 3, 46, 6, fg_lo)
    _fill(im, 43, 3, 45, 5, fg_md)
    _set(im, 44, 3, fg_hi)
    # White sun-lounger + turquoise umbrella
    _fill(im, 40, 8, 45, 11, cw_md)
    _fill(im, 40, 8, 44, 10, wh_top)
    _fill(im, 39, 4, 43, 8, tl_dk)
    _fill(im, 40, 4, 42, 7, tl_lt)
    _set(im, 41, 5, yl_hi)
    return im


def make_m093_win_skylounge_2x1() -> Image.Image:
    """32x16 Glowing panoramic sky-lounge glass atrium bay with champagne-gold trim."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("steel", 0)
    st_dk = rc("steel", 1)
    cw_md = rc("coolwhite", 4)
    cw_hi = rc("coolwhite", 5)
    wh_top = rc("white", 6)
    gl_dk = rc("glass", 1)
    gl_md = rc("glass", 3)
    gl_hi = rc("glass", 5)
    gl_lt = rc("glass", 6)
    tl_hi = rc("teal", 4)
    yl_lo = rc("yellow", 2)
    yl_md = rc("yellow", 3)
    yl_hi = rc("yellow", 4)
    yl_lt = rc("yellow", 5)
    or_md = rc("orange", 3)
    or_hi = rc("orange", 4)

    # Outer brushed-silver & gold atrium surround
    _fill(im, 1, 1, 31, 15, st_out)
    _fill(im, 2, 1, 30, 2, wh_top)
    _fill(im, 2, 2, 30, 3, yl_hi)

    # Upper turquoise sky-glass ceiling reflection + warm golden glowing lounge interior
    _fill(im, 2, 3, 30, 13, gl_dk)
    _fill(im, 3, 3, 29, 6, gl_md)
    _fill(im, 3, 6, 29, 12, or_hi)
    _fill(im, 4, 6, 28, 10, yl_lt)
    _fill(im, 4, 10, 28, 12, or_md)

    # Hanging chandelier glow beads inside lounge
    for cx in (6, 13, 19, 25):
        _set(im, cx, 5, yl_lt)
        _set(im, cx, 6, wh_top)

    # Subtle glass specular reflections across upper panes
    for gx, gy in ((4, 4), (5, 3), (12, 4), (13, 3), (22, 4), (23, 3)):
        _set(im, gx, gy, gl_lt)
    for gx, gy in ((8, 4), (17, 4), (27, 4)):
        _set(im, gx, gy, tl_hi)

    # Slender vertical metallic structural mullions dividing 4 panoramic bays
    for mx in (9, 15, 16, 22):
        _fill(im, mx, 3, mx + 1, 13, cw_hi if mx <= 15 else cw_md)
    # Interior viewing gallery safety railing line
    _fill(im, 3, 11, 29, 12, yl_lo)
    _fill(im, 3, 12, 29, 13, gl_hi)

    # Gleaming cantilevered gold-trimmed sill ledge
    _fill(im, 1, 13, 31, 14, wh_top)
    _fill(im, 3, 13, 29, 14, yl_md)
    _fill(im, 1, 14, 31, 15, st_dk)
    return im


def build_bespoke_parts() -> list[Path]:
    creators = {
        "m093_crown_dubai_spire_2x2": make_m093_crown_dubai_spire_2x2,
        "m093_crown_sail_parapet_3x2": make_m093_crown_sail_parapet_3x2,
        "m093_win_diagrid_bay_2x1": make_m093_win_diagrid_bay_2x1,
        "m093_door_hotel_portico_3x1": make_m093_door_hotel_portico_3x1,
        "m093_prop_skypool_3x1": make_m093_prop_skypool_3x1,
        "m093_win_skylounge_2x1": make_m093_win_skylounge_2x1,
    }
    saved: list[Path] = []
    for pid, fn in creators.items():
        im = fn()
        _assert_single_component(im, pid)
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
# 20 Distinct Dubai / Doha / Abu Dhabi Silver-Turquoise Glass Supertalls,
# Luxury Hotels, Waterfront Towers & Grand Desert Megamalls
# ---------------------------------------------------------------------------

def build_specs() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Burj-style 3-tier telescoping silver-turquoise supertall (12x14)
    buildings.append({
        "id": "m093_burj_tapered_supertall",
        "nameKo": "버즈풍 은빛 청록 테이퍼링 초고층 마천루",
        "nameEn": "Burj-Style Tapered Silver-Turquoise Supertall",
        "category": "office",
        "style": "dubai-supertall",
        "interior": "skyscraper_lobby",
        "width": 12,
        "height": 14,
        "doorEvents": [
            {"x": 1, "y": 13, "w": 2, "h": 1},
            {"x": 5, "y": 13, "w": 2, "h": 1},
            {"x": 9, "y": 13, "w": 2, "h": 1},
        ],
        "tags": [
            "country:ae", "country:mena", "region:global",
            "두바이", "버즈", "초고층", "마천루", "은빛유리", "청록유리", "오피스",
            "dubai", "burj", "supertall", "skyscraper", "silver-glass", "turquoise", "office",
        ],
        "stamps": [
            # Tier 1: Broad podium base (x=0..12, y=9..14)
            deck("gl_deck_steel", 0, 9, 12, 2),
            *wall_rows("gl_wall_glass_dubai", 0, 11, 14, 12, ground_row=True),
            # Tier 2: Stepped mid-rise shoulders (x=2..10, y=4..14)
            deck("gl_deck_steel", 2, 4, 8, 2),
            *wall_rows("gl_wall_glass_dubai", 2, 6, 14, 8, ground_row=True),
            # Tier 3: Central telescoping spire shaft (x=4..8, y=0..14)
            deck("gl_deck_steel", 4, 0, 4, 2),
            *wall_rows("gl_wall_glass_dubai", 4, 2, 14, 4, ground_row=True),
            # Grounded spire crown on top shaft deck + rooftop HVAC/antenna on mid terraces
            p("m093_crown_dubai_spire_2x2", 5, 0),
            p("gl_prop_hvac", 2, 4),
            p("gl_prop_hvac", 9, 4),
            p("gl_prop_hvac", 0, 9),
            p("gl_prop_hvac", 11, 9),
            # Facade: diagrid upper bays, glowing mid sky-lounge, ribbon flanks
            p("m093_win_diagrid_bay_2x1", 5, 3),
            p("m093_win_diagrid_bay_2x1", 5, 5),
            p("m093_win_skylounge_2x1", 5, 7),
            p("gl_win_ribbon", 2, 7),
            p("gl_win_ribbon", 9, 7),
            p("m093_win_diagrid_bay_2x1", 5, 9),
            p("gl_win_ribbon", 2, 9),
            p("gl_win_ribbon", 9, 9),
            p("m093_win_skylounge_2x1", 5, 11),
            p("gl_win_shop_2x1", 1, 11),
            p("gl_win_shop_2x1", 9, 11),
            # Triple ground-floor entrances flush on bottom row
            p("gl_door_terminal_2x1", 1, 13),
            p("gl_door_terminal_2x1", 5, 13),
            p("gl_door_terminal_2x1", 9, 13),
        ],
    })

    # 2. Arabian Sail-Fin 7-Star Luxury Hotel (11x14)
    buildings.append({
        "id": "m093_arabian_sail_luxury_hotel",
        "nameKo": "아라비안 돛단배형 7성급 럭셔리 호텔",
        "nameEn": "Arabian Sail-Fin 7-Star Luxury Hotel",
        "category": "hotel",
        "style": "dubai-sail-hotel",
        "interior": "luxury_hotel",
        "width": 11,
        "height": 14,
        "doorEvents": [{"x": 4, "y": 13, "w": 3, "h": 1}],
        "tags": [
            "country:ae", "country:mena", "region:global",
            "두바이", "버즈알아랍", "럭셔리호텔", "돛단배호텔", "스카이풀", "초고층호텔",
            "dubai", "sail-hotel", "luxury-hotel", "skypool", "seven-star", "waterfront",
        ],
        "stamps": [
            # Tall sculpted sail tower core (x=2..9, y=0..10)
            deck("gl_deck_steel", 2, 0, 7, 2),
            *wall_rows("gl_wall_glass_dubai", 2, 2, 10, 7, ground_row=False),
            # Grounded billowing sail-fin crown on upper steel deck
            p("m093_crown_sail_parapet_3x2", 4, 0),
            p("gl_prop_antenna", 2, 0),
            p("gl_prop_antenna", 8, 0),
            # Upper suite panoramic glazing & diagrid sail atrium
            p("m093_win_skylounge_2x1", 4, 3),
            p("m093_win_diagrid_bay_2x1", 3, 5),
            p("m093_win_diagrid_bay_2x1", 6, 5),
            p("m093_win_skylounge_2x1", 4, 7),
            # Wide beachfront luxury resort podium sitting in front (x=0..11, y=9..14)
            deck("gl_deck_sand", 0, 9, 11, 2),
            *wall_rows("gl_wall_civic_white", 0, 11, 14, 11, ground_row=True),
            # Elevated infinity sky-pool deck centered on podium terrace
            p("m093_prop_skypool_3x1", 4, 9),
            p("gl_prop_skylight_2x1", 1, 9),
            p("gl_prop_skylight_2x1", 8, 9),
            # Podium grand ballroom windows & gold-trimmed porte-cochere
            p("m093_win_skylounge_2x1", 1, 11),
            p("m093_win_skylounge_2x1", 4, 11),
            p("m093_win_skylounge_2x1", 8, 11),
            p("gl_win_shop_2x1", 1, 13),
            p("m093_door_hotel_portico_3x1", 4, 13),
            p("gl_win_shop_2x1", 8, 13),
        ],
    })

    # 3. Dubai Grand Desert Megamall (15x10)
    buildings.append({
        "id": "m093_dubai_grand_megamall",
        "nameKo": "두바이 그랜드 사막 대형 쇼핑몰",
        "nameEn": "Dubai Grand Desert Megamall",
        "category": "commercial",
        "style": "dubai-megamall",
        "interior": "shopping_mall",
        "width": 15,
        "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 6, "y": 9, "w": 3, "h": 1},
            {"x": 12, "y": 9, "w": 2, "h": 1},
        ],
        "tags": [
            "country:ae", "country:mena", "region:global",
            "두바이몰", "대형몰", "쇼핑몰", "아트리움", "럭셔리쇼핑", "중동",
            "dubai-mall", "megamall", "shopping-mall", "atrium", "luxury-retail", "commercial",
        ],
        "stamps": [
            # Left & right white-and-sandstone retail concourse wings (y=3..10)
            deck("gl_deck_conc", 0, 3, 4, 2),
            *wall_rows("gl_wall_civic_white", 0, 5, 10, 4, ground_row=True),
            deck("gl_deck_conc", 11, 3, 4, 2),
            *wall_rows("gl_wall_civic_white", 11, 5, 10, 4, ground_row=True),
            # Elevated central grand turquoise-glass & white skylight atrium (x=4..11, y=0..10)
            deck("gl_deck_steel", 4, 0, 7, 3),
            *wall_rows("gl_wall_glass_dubai", 4, 3, 10, 7, ground_row=True),
            # Grounded turquoise dome + twin glass skylights + solar arrays
            p("gl_prop_dome_2x2", 6, 0),
            p("gl_prop_skylight_2x1", 4, 2),
            p("gl_prop_skylight_2x1", 9, 2),
            p("gl_prop_solar_2x1", 1, 3),
            p("gl_prop_solar_2x1", 12, 3),
            # Grand luxury mall facade: glowing sky-lounges, diagrid vitrines, boutique bays
            p("m093_win_diagrid_bay_2x1", 5, 4),
            p("m093_win_diagrid_bay_2x1", 8, 4),
            p("m093_win_skylounge_2x1", 5, 6),
            p("m093_win_skylounge_2x1", 8, 6),
            p("gl_win_shop_2x1", 1, 6),
            p("gl_win_shop_2x1", 12, 6),
            p("gl_awning_teal_2x1", 1, 8),
            p("gl_awning_teal_2x1", 12, 8),
            # Grand central valet porte-cochere + flanking terminal entrances
            p("gl_door_terminal_2x1", 1, 9),
            p("gl_win_ribbon", 4, 9),
            p("m093_door_hotel_portico_3x1", 6, 9),
            p("gl_win_ribbon", 10, 9),
            p("gl_door_terminal_2x1", 12, 9),
        ],
    })

    # 4. DIFC Financial Gate Arch Tower (13x13)
    buildings.append({
        "id": "m093_difc_financial_gate_tower",
        "nameKo": "두바이 국제금융센터 게이트 타워",
        "nameEn": "DIFC Financial Gate Arch Tower",
        "category": "office",
        "style": "dubai-financial-gate",
        "interior": "financial_center",
        "width": 13,
        "height": 13,
        "doorEvents": [
            {"x": 1, "y": 12, "w": 2, "h": 1},
            {"x": 5, "y": 12, "w": 3, "h": 1},
            {"x": 10, "y": 12, "w": 2, "h": 1},
        ],
        "tags": [
            "country:ae", "country:mena", "region:global",
            "두바이", "금융센터", "DIFC", "게이트빌딩", "오피스", "마천루",
            "dubai", "difc", "financial-center", "gate-tower", "corporate", "office",
        ],
        "stamps": [
            # Full-width monumental upper bridge lintel & cornice (x=0..13, y=0..6)
            deck("gl_deck_steel", 0, 0, 13, 2),
            *wall_rows("gl_wall_civic_white", 0, 2, 6, 13, ground_row=False),
            # Twin white-granite outer gate piers (x=0..4 and x=9..13, y=6..13)
            *wall_rows("gl_wall_civic_white", 0, 6, 13, 4, ground_row=True),
            *wall_rows("gl_wall_civic_white", 9, 6, 13, 4, ground_row=True),
            # Recessed central turquoise glass financial atrium core (x=4..9, y=6..13)
            *wall_rows("gl_wall_glass_dubai", 4, 6, 13, 5, ground_row=True),
            # Grounded executive sail crown + twin mechanical cooling units on roof deck
            p("m093_crown_sail_parapet_3x2", 5, 0),
            p("gl_prop_cooling_tower_2x2", 1, 0),
            p("gl_prop_cooling_tower_2x2", 10, 0),
            # Upper monumental trading-floor bridge glazing & fascia frieze
            p("m093_win_diagrid_bay_2x1", 1, 3),
            p("m093_win_skylounge_2x1", 4, 3),
            p("m093_win_skylounge_2x1", 7, 3),
            p("m093_win_diagrid_bay_2x1", 10, 3),
            *[p("gl_win_ribbon", x, 4) for x in (1, 2, 10, 11)],
            p("gl_sign_civic_2x1", 5, 4),
            # Pier vertical office windows & central glass atrium bays
            p("gl_win_ribbon", 1, 7),
            p("gl_win_ribbon", 2, 7),
            p("m093_win_diagrid_bay_2x1", 5, 7),
            p("gl_win_ribbon", 10, 7),
            p("gl_win_ribbon", 11, 7),
            p("gl_win_ribbon", 1, 9),
            p("gl_win_ribbon", 2, 9),
            p("m093_win_skylounge_2x1", 5, 9),
            p("gl_win_ribbon", 10, 9),
            p("gl_win_ribbon", 11, 9),
            # Ground-floor ceremonial financial plaza portals
            p("gl_door_civic_2x1", 1, 12),
            p("m093_door_hotel_portico_3x1", 5, 12),
            p("gl_door_civic_2x1", 10, 12),
        ],
    })

    # 5. Doha West Bay Diagrid Supertall (9x14)
    buildings.append({
        "id": "m093_doha_westbay_diagrid_tower",
        "nameKo": "도하 웨스트베이 다이아그리드 초고층 타워",
        "nameEn": "Doha West Bay Diagrid Supertall",
        "category": "office",
        "style": "doha-diagrid-tower",
        "interior": "skyscraper_lobby",
        "width": 9,
        "height": 14,
        "doorEvents": [{"x": 3, "y": 13, "w": 3, "h": 1}],
        "tags": [
            "country:ae", "country:mena", "country:qa", "region:global",
            "도하", "카타르", "웨스트베이", "다이아그리드", "초고층", "마천루",
            "doha", "qatar", "west-bay", "diagrid", "supertall", "skyscraper", "office",
        ],
        "stamps": [
            # Sleek tapered upper glass cylinder shaft (x=1..8, y=0..10)
            deck("gl_deck_steel", 1, 0, 7, 2),
            *wall_rows("gl_wall_glass_dubai", 1, 2, 10, 7, ground_row=False),
            # Broad ground podium (x=0..9, y=10..14)
            deck("gl_deck_steel", 0, 10, 9, 2),
            *wall_rows("gl_wall_glass_dubai", 0, 12, 14, 9, ground_row=True),
            # Spire crown + rooftop satellite telemetry dish
            p("m093_crown_dubai_spire_2x2", 3, 0),
            p("gl_prop_sat_dish", 6, 0),
            p("gl_prop_hvac", 1, 0),
            # Signature stacked diamond diagrid facade
            p("m093_win_diagrid_bay_2x1", 2, 3),
            p("m093_win_diagrid_bay_2x1", 5, 3),
            p("m093_win_diagrid_bay_2x1", 2, 5),
            p("m093_win_diagrid_bay_2x1", 5, 5),
            p("m093_win_skylounge_2x1", 3, 7),
            p("gl_win_ribbon", 1, 7),
            p("gl_win_ribbon", 7, 7),
            # Podium roof skylights, mezzanine sky-lounge & grand gold executive entrance
            p("gl_prop_skylight_2x1", 1, 10),
            p("gl_prop_skylight_2x1", 6, 10),
            p("gl_win_ribbon", 1, 12),
            p("m093_win_skylounge_2x1", 3, 12),
            p("gl_win_ribbon", 7, 12),
            p("gl_win_shop_2x1", 1, 13),
            p("m093_door_hotel_portico_3x1", 3, 13),
            p("gl_win_shop_2x1", 6, 13),
        ],
    })

    # 6. Palm Island Infinity Skypool Resort Hotel (14x11)
    buildings.append({
        "id": "m093_palm_skypool_resort_hotel",
        "nameKo": "팜 아일랜드 인피니티 스카이풀 리조트 호텔",
        "nameEn": "Palm Island Infinity Skypool Resort Hotel",
        "category": "hotel",
        "style": "dubai-resort-hotel",
        "interior": "luxury_hotel",
        "width": 14,
        "height": 11,
        "doorEvents": [
            {"x": 1, "y": 10, "w": 2, "h": 1},
            {"x": 5, "y": 10, "w": 3, "h": 1},
            {"x": 11, "y": 10, "w": 2, "h": 1},
        ],
        "tags": [
            "country:ae", "country:mena", "region:global",
            "팜주메이라", "두바이", "리조트호텔", "인피니티풀", "스카이풀", "럭셔리호텔",
            "palm-jumeirah", "dubai", "resort-hotel", "infinity-pool", "skypool", "luxury-hotel",
        ],
        "stamps": [
            # Twin white-and-glass beachfront resort wings (x=0..4 and x=10..14, y=0..11)
            deck("gl_deck_sand", 0, 0, 4, 2),
            *wall_rows("gl_wall_civic_white", 0, 2, 11, 4, ground_row=True),
            deck("gl_deck_sand", 10, 0, 4, 2),
            *wall_rows("gl_wall_civic_white", 10, 2, 11, 4, ground_row=True),
            # Recessed central turquoise skypool terrace & grand atrium (x=4..10, y=3..11)
            deck("gl_deck_sand", 4, 3, 6, 2),
            *wall_rows("gl_wall_glass_dubai", 4, 5, 11, 6, ground_row=True),
            # Grounded turquoise Arabian domes on twin resort towers + central infinity skypool
            p("gl_prop_dome_2x2", 1, 0),
            p("gl_prop_dome_2x2", 11, 0),
            p("m093_prop_skypool_3x1", 5, 3),
            # Resort balcony/arched suites & glowing central sky-lounge
            p("gl_win_arched", 1, 3),
            p("gl_win_arched", 2, 3),
            p("gl_win_arched", 11, 3),
            p("gl_win_arched", 12, 3),
            p("gl_win_arched", 1, 5),
            p("gl_win_arched", 2, 5),
            p("m093_win_skylounge_2x1", 6, 6),
            p("gl_win_arched", 11, 5),
            p("gl_win_arched", 12, 5),
            p("gl_win_mashrabiya", 1, 7),
            p("gl_win_mashrabiya", 2, 7),
            p("m093_win_diagrid_bay_2x1", 6, 8),
            p("gl_win_mashrabiya", 11, 7),
            p("gl_win_mashrabiya", 12, 7),
            # Triple arrival portals
            p("gl_door_souq_2x1", 1, 10),
            p("m093_door_hotel_portico_3x1", 5, 10),
            p("gl_door_souq_2x1", 11, 10),
        ],
    })

    # 7. Abu Dhabi Etihad-Style Asymmetric Twin Glass Towers (13x14)
    buildings.append({
        "id": "m093_abu_dhabi_etihad_twin_towers",
        "nameKo": "아부다비 에티하드풍 쌍둥이 은빛 유리 타워",
        "nameEn": "Abu Dhabi Etihad-Style Twin Glass Towers",
        "category": "office",
        "style": "abudhabi-twin-supertalls",
        "interior": "skyscraper_lobby",
        "width": 13,
        "height": 14,
        "doorEvents": [
            {"x": 1, "y": 13, "w": 2, "h": 1},
            {"x": 5, "y": 13, "w": 3, "h": 1},
            {"x": 10, "y": 13, "w": 2, "h": 1},
        ],
        "tags": [
            "country:ae", "country:mena", "region:global",
            "아부다비", "에티하드타워", "쌍둥이빌딩", "초고층", "은빛유리", "마천루",
            "abu-dhabi", "etihad-towers", "twin-towers", "supertall", "glass-tower", "office",
        ],
        "stamps": [
            # Left taller supertall shaft (x=1..6, y=0..10)
            deck("gl_deck_steel", 1, 0, 5, 2),
            *wall_rows("gl_wall_glass_dubai", 1, 2, 10, 5, ground_row=False),
            # Right sculpted sail-crowned sibling tower (x=7..12, y=2..10)
            deck("gl_deck_steel", 7, 2, 5, 2),
            *wall_rows("gl_wall_glass_dubai", 7, 4, 10, 5, ground_row=False),
            # Grounded crowns on both towers
            p("m093_crown_dubai_spire_2x2", 2, 0),
            p("m093_crown_sail_parapet_3x2", 8, 2),
            # Tower curtain wall diagrid & sky-lounge bands
            p("m093_win_diagrid_bay_2x1", 2, 3),
            p("m093_win_skylounge_2x1", 2, 5),
            p("m093_win_diagrid_bay_2x1", 8, 5),
            p("m093_win_diagrid_bay_2x1", 2, 7),
            p("m093_win_skylounge_2x1", 8, 7),
            # Unified full-width podium deck with infinity skypool terrace (x=0..13, y=9..14)
            deck("gl_deck_steel", 0, 9, 13, 2),
            *wall_rows("gl_wall_civic_white", 0, 11, 14, 13, ground_row=True),
            p("m093_prop_skypool_3x1", 5, 9),
            p("gl_prop_skylight_2x1", 1, 9),
            p("gl_prop_skylight_2x1", 10, 9),
            # Podium boutique frontage & triple grand portals
            p("gl_win_shop_2x1", 1, 11),
            p("m093_win_skylounge_2x1", 5, 11),
            p("gl_win_shop_2x1", 10, 11),
            p("gl_door_terminal_2x1", 1, 13),
            p("m093_door_hotel_portico_3x1", 5, 13),
            p("gl_door_terminal_2x1", 10, 13),
        ],
    })

    # 8. Dubai Marina Waterfront Luxury Residence Tower (9x13)
    buildings.append({
        "id": "m093_marina_waterfront_residence",
        "nameKo": "두바이 마리나 워터프론트 초고층 레지던스",
        "nameEn": "Dubai Marina Waterfront Luxury Residence",
        "category": "residential",
        "style": "dubai-marina-residence",
        "interior": "luxury_apartment",
        "width": 9,
        "height": 13,
        "doorEvents": [{"x": 3, "y": 12, "w": 3, "h": 1}],
        "tags": [
            "country:ae", "country:mena", "region:global",
            "두바이마리나", "워터프론트", "초고층레지던스", "럭셔리아파트", "주거타워", "스카이풀",
            "dubai-marina", "waterfront", "residence", "luxury-condo", "residential", "tower",
        ],
        "stamps": [
            # Stepped white-and-glass residential tower (x=1..8, y=0..13)
            deck("gl_deck_conc", 1, 0, 7, 2),
            *wall_rows("gl_wall_civic_white", 1, 2, 13, 7, ground_row=True),
            # Lower marina promenade wings (x=0..9, y=9..13) — stamped first? Put flanking wings cleanly:
            # Side stepped terraces (x=0..2 and x=7..9, y=9..13) — wait: keep central x=1..8 intact, add x=0..9 podium!
            # Actually let's use clean stepped tower-on-podium order:
        ],
    })
    # Replace building #8 stamps cleanly (tower y=0..10, podium y=9..13)
    buildings[-1]["stamps"] = [
        deck("gl_deck_conc", 1, 0, 7, 2),
        *wall_rows("gl_wall_civic_white", 1, 2, 10, 7, ground_row=False),
        # Rooftop infinity skypool + penthouse cabin
        p("m093_prop_skypool_3x1", 3, 0),
        p("gl_prop_hvac", 1, 0),
        p("gl_prop_sat_dish", 7, 0),
        # Alternating glazed residential penthouse lounges & balcony ribbons
        p("m093_win_skylounge_2x1", 2, 3),
        p("m093_win_skylounge_2x1", 5, 3),
        *[p("gl_win_ribbon", x, 5) for x in (2, 3, 5, 6)],
        p("m093_win_diagrid_bay_2x1", 3, 7),
        p("gl_win_casement_lit", 2, 7),
        p("gl_win_casement_lit", 6, 7),
        # Full-width waterfront marina podium (x=0..9, y=9..13)
        deck("gl_deck_sand", 0, 9, 9, 2),
        *wall_rows("gl_wall_glass_dubai", 0, 11, 13, 9, ground_row=True),
        p("gl_prop_solar_2x1", 1, 9),
        p("gl_prop_solar_2x1", 6, 9),
        p("gl_win_shop_2x1", 1, 12),
        p("m093_door_hotel_portico_3x1", 3, 12),
        p("gl_win_shop_2x1", 6, 12),
    ]

    # 9. Doha Lusail Crescent Waterfront Luxury Hotel (14x12)
    buildings.append({
        "id": "m093_lusail_crescent_luxury_hotel",
        "nameKo": "도하 루사일 크레센트 럭셔리 호텔",
        "nameEn": "Doha Lusail Crescent Waterfront Luxury Hotel",
        "category": "hotel",
        "style": "doha-lusail-hotel",
        "interior": "luxury_hotel",
        "width": 14,
        "height": 12,
        "doorEvents": [
            {"x": 1, "y": 11, "w": 2, "h": 1},
            {"x": 5, "y": 11, "w": 3, "h": 1},
            {"x": 11, "y": 11, "w": 2, "h": 1},
        ],
        "tags": [
            "country:ae", "country:mena", "country:qa", "region:global",
            "도하", "루사일", "카타르", "크레센트호텔", "럭셔리호텔", "해변호텔",
            "doha", "lusail", "qatar", "crescent-hotel", "luxury-hotel", "waterfront",
        ],
        "stamps": [
            # Twin sculptural sail-crowned crescent hotel towers (x=0..5 and x=9..14, y=0..12)
            deck("gl_deck_steel", 0, 0, 5, 2),
            *wall_rows("gl_wall_glass_dubai", 0, 2, 12, 5, ground_row=True),
            deck("gl_deck_steel", 9, 0, 5, 2),
            *wall_rows("gl_wall_glass_dubai", 9, 2, 12, 5, ground_row=True),
            # Central recessed sandstone-and-glass ceremonial sky-terrace bridge (x=5..9, y=4..12)
            deck("gl_deck_sand", 5, 4, 4, 2),
            *wall_rows("gl_wall_sandstone", 5, 6, 12, 4, ground_row=True),
            # Twin sculpted sail crowns + central rooftop skypool
            p("m093_crown_sail_parapet_3x2", 1, 0),
            p("m093_crown_sail_parapet_3x2", 10, 0),
            p("m093_prop_skypool_3x1", 5, 4),
            # Facade diagrid & glowing suite galleries
            p("m093_win_diagrid_bay_2x1", 1, 3),
            p("m093_win_diagrid_bay_2x1", 11, 3),
            p("m093_win_skylounge_2x1", 1, 5),
            p("m093_win_skylounge_2x1", 11, 5),
            p("m093_win_skylounge_2x1", 6, 7),
            p("m093_win_diagrid_bay_2x1", 1, 7),
            p("m093_win_diagrid_bay_2x1", 11, 7),
            p("gl_win_arched", 5, 9),
            p("gl_win_arched", 8, 9),
            p("gl_win_shop_2x1", 1, 9),
            p("gl_win_shop_2x1", 11, 9),
            # Ground-floor triple arrival portals
            p("gl_door_terminal_2x1", 1, 11),
            p("m093_door_hotel_portico_3x1", 5, 11),
            p("gl_door_terminal_2x1", 11, 11),
        ],
    })

    # 10. Gulf Helipad Executive Corporate Supertall (10x14)
    buildings.append({
        "id": "m093_gulf_helipad_executive_tower",
        "nameKo": "걸프 헬리패드 이그제큐티브 본사 마천루",
        "nameEn": "Gulf Helipad Executive Corporate Supertall",
        "category": "office",
        "style": "dubai-helipad-tower",
        "interior": "corporate_hq",
        "width": 10,
        "height": 14,
        "doorEvents": [
            {"x": 1, "y": 13, "w": 2, "h": 1},
            {"x": 4, "y": 13, "w": 2, "h": 1},
            {"x": 7, "y": 13, "w": 2, "h": 1},
        ],
        "tags": [
            "country:ae", "country:mena", "region:global",
            "두바이", "헬리패드", "본사타워", "초고층", "오피스빌딩", "은빛유리",
            "dubai", "helipad", "executive-tower", "corporate-hq", "supertall", "office",
        ],
        "stamps": [
            # Wide-crowned steel-and-glass corporate supertall (x=1..9, y=0..10) with 3-row helipad deck!
            deck("gl_deck_steel", 1, 0, 8, 3),
            *wall_rows("gl_wall_glass_dubai", 1, 3, 10, 8, ground_row=False),
            # Grounded 3x3 rooftop helipad + twin navigation antennas on solid 8x3 deck
            p("gl_prop_helipad_3x3", 3, 0),
            p("gl_prop_antenna", 1, 0),
            p("gl_prop_antenna", 8, 0),
            p("gl_prop_hvac", 7, 1),
            # Executive diagrid & sky-lounge curtain facade
            p("m093_win_skylounge_2x1", 2, 4),
            p("m093_win_skylounge_2x1", 6, 4),
            p("m093_win_diagrid_bay_2x1", 2, 6),
            p("m093_win_diagrid_bay_2x1", 6, 6),
            p("m093_win_diagrid_bay_2x1", 4, 8),
            p("gl_win_ribbon", 2, 8),
            p("gl_win_ribbon", 7, 8),
            # Ground corporate lobby podium (x=0..10, y=10..14)
            deck("gl_deck_conc", 0, 10, 10, 2),
            *wall_rows("gl_wall_civic_white", 0, 12, 14, 10, ground_row=True),
            p("gl_prop_skylight_2x1", 1, 10),
            p("gl_prop_skylight_2x1", 7, 10),
            *[p("gl_win_ribbon", x, 12) for x in (1, 2, 7, 8)],
            p("gl_sign_civic_2x1", 4, 12),
            # Triple sleek corporate terminal entrances
            p("gl_door_terminal_2x1", 1, 13),
            p("gl_door_civic_2x1", 4, 13),
            p("gl_door_terminal_2x1", 7, 13),
        ],
    })

    # 11. Abu Dhabi Desert Oasis Luxury Galleria Mall (13x8)
    buildings.append({
        "id": "m093_desert_oasis_luxury_galleria",
        "nameKo": "아부다비 사막 오아시스 럭셔리 갤러리아 몰",
        "nameEn": "Abu Dhabi Desert Oasis Luxury Galleria Mall",
        "category": "commercial",
        "style": "abudhabi-galleria-mall",
        "interior": "shopping_mall",
        "width": 13,
        "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 5, "y": 7, "w": 3, "h": 1},
            {"x": 10, "y": 7, "w": 2, "h": 1},
        ],
        "tags": [
            "country:ae", "country:mena", "region:global",
            "아부다비", "갤러리아", "대형몰", "사막오아시스", "럭셔리몰", "돔아트리움",
            "abu-dhabi", "galleria", "megamall", "desert-oasis", "luxury-mall", "dome",
        ],
        "stamps": [
            # Neo-Arabian sandstone & turquoise-glass grand horizontal luxury mall
            deck("gl_deck_sand", 0, 2, 13, 2),
            *wall_rows("gl_wall_sandstone", 0, 4, 8, 13, ground_row=True),
            # Elevated central glass & turquoise-dome pavilion (x=4..9, y=0..8)
            deck("gl_deck_steel", 4, 0, 5, 2),
            *wall_rows("gl_wall_glass_dubai", 4, 2, 8, 5, ground_row=True),
            # Grounded turquoise dome + flanking skylights & solar canopies
            p("gl_prop_dome_2x2", 5, 0),
            p("gl_prop_skylight_2x1", 1, 2),
            p("gl_prop_skylight_2x1", 10, 2),
            # Neo-Arabian mashrabiya & glowing atrium gallery windows
            p("m093_win_skylounge_2x1", 5, 3),
            p("m093_win_diagrid_bay_2x1", 5, 5),
            p("gl_win_mashrabiya", 1, 5),
            p("gl_win_mashrabiya", 2, 5),
            p("gl_win_mashrabiya", 10, 5),
            p("gl_win_mashrabiya", 11, 5),
            p("gl_awning_teal_2x1", 1, 6),
            p("gl_awning_teal_2x1", 10, 6),
            # Grand gold porte-cochere flanked by arched souq entrances
            p("gl_door_souq_2x1", 1, 7),
            p("m093_door_hotel_portico_3x1", 5, 7),
            p("gl_door_souq_2x1", 10, 7),
        ],
    })

    # 12. Sheikh Zayed Road Slender Emerald-Teal Pencil Supertall (7x14)
    buildings.append({
        "id": "m093_sheikh_zayed_emerald_tower",
        "nameKo": "셰이크 자이드 로드 청록 유리 슬림 마천루",
        "nameEn": "Sheikh Zayed Road Slender Emerald Supertall",
        "category": "office",
        "style": "dubai-pencil-supertall",
        "interior": "skyscraper_lobby",
        "width": 7,
        "height": 14,
        "doorEvents": [{"x": 2, "y": 13, "w": 3, "h": 1}],
        "tags": [
            "country:ae", "country:mena", "region:global",
            "셰이크자이드로드", "두바이", "슬림마천루", "청록유리", "초고층", "오피스",
            "sheikh-zayed-road", "dubai", "slender-tower", "supertall", "turquoise-glass", "office",
        ],
        "stamps": [
            # Sleek 7-wide continuous pencil supertall shaft with sculpted sail crown
            deck("gl_deck_steel", 0, 0, 7, 2),
            *wall_rows("gl_wall_glass_dubai", 0, 2, 14, 7, ground_row=True),
            # Centered 3x2 sail-fin parapet crown on 7x2 steel deck
            p("m093_crown_sail_parapet_3x2", 2, 0),
            p("gl_prop_antenna", 0, 0),
            p("gl_prop_antenna", 6, 0),
            # Rhythmic vertical sequence of diagrid & sky-lounge floors
            p("m093_win_diagrid_bay_2x1", 1, 3),
            p("m093_win_diagrid_bay_2x1", 4, 3),
            p("m093_win_skylounge_2x1", 2, 5),
            p("gl_win_ribbon", 1, 5),
            p("gl_win_ribbon", 5, 5),
            p("m093_win_diagrid_bay_2x1", 1, 7),
            p("m093_win_diagrid_bay_2x1", 4, 7),
            p("m093_win_skylounge_2x1", 2, 9),
            p("gl_win_ribbon", 1, 9),
            p("gl_win_ribbon", 5, 9),
            p("m093_win_diagrid_bay_2x1", 2, 11),
            # Grand gold porte-cochere centered on 7-wide ground floor glass lobby
            p("m093_door_hotel_portico_3x1", 2, 13),
        ],
    })

    # 13. Doha The Pearl Marina Luxury Condominium (11x11)
    buildings.append({
        "id": "m093_doha_pearl_marina_condo",
        "nameKo": "도하 더 펄 마리나 럭셔리 콘도미니엄",
        "nameEn": "Doha The Pearl Marina Luxury Condominium",
        "category": "residential",
        "style": "doha-pearl-condo",
        "interior": "luxury_apartment",
        "width": 11,
        "height": 11,
        "doorEvents": [
            {"x": 1, "y": 10, "w": 2, "h": 1},
            {"x": 8, "y": 10, "w": 2, "h": 1},
        ],
        "tags": [
            "country:ae", "country:mena", "country:qa", "region:global",
            "도하", "더펄카타르", "마리나콘도", "고급주거", "워터프론트", "스카이풀",
            "doha", "the-pearl", "qatar", "marina-condo", "waterfront", "residential",
        ],
        "stamps": [
            # Stepped Mediterranean-Gulf white & sandstone marina condominium
            deck("gl_deck_sand", 0, 2, 11, 2),
            *wall_rows("gl_wall_civic_white", 0, 4, 8, 11, ground_row=False),
            *wall_rows("gl_wall_sandstone", 0, 8, 11, 11, ground_row=True),
            # Upper penthouse block (x=2..9, y=0..4)
            deck("gl_deck_sand", 2, 0, 7, 2),
            *wall_rows("gl_wall_civic_white", 2, 2, 4, 7, ground_row=False),
            # Grounded infinity skypool on penthouse terrace + corner skylight
            p("m093_prop_skypool_3x1", 4, 0),
            p("gl_prop_hvac", 2, 0),
            p("gl_prop_hvac", 8, 0),
            # Glowing sky-lounge penthouse & rhythmic Mediterranean-Gulf arched bays
            p("m093_win_skylounge_2x1", 3, 2),
            p("m093_win_skylounge_2x1", 6, 2),
            *[p("gl_win_arched", x, 5) for x in (1, 3, 5, 7, 9)],
            p("gl_win_mashrabiya", 1, 7),
            p("m093_win_skylounge_2x1", 4, 7),
            p("gl_win_mashrabiya", 9, 7),
            p("gl_awning_blue_2x1", 1, 9),
            p("gl_awning_blue_2x1", 8, 9),
            # Twin marina promenade entrances flanking boutique showcase
            p("gl_door_civic_2x1", 1, 10),
            p("gl_win_shop_2x1", 4, 10),
            p("gl_win_arched", 6, 10),
            p("gl_door_terminal_2x1", 8, 10),
        ],
    })

    # 14. Abu Dhabi Sovereign Wealth Fund Glass HQ (12x13)
    buildings.append({
        "id": "m093_abu_dhabi_sovereign_wealth_hq",
        "nameKo": "아부다비 국부펀드 은빛 유리 본사 타워",
        "nameEn": "Abu Dhabi Sovereign Wealth Fund Glass HQ",
        "category": "office",
        "style": "abudhabi-sovereign-hq",
        "interior": "corporate_hq",
        "width": 12,
        "height": 13,
        "doorEvents": [
            {"x": 1, "y": 12, "w": 2, "h": 1},
            {"x": 5, "y": 12, "w": 2, "h": 1},
            {"x": 9, "y": 12, "w": 2, "h": 1},
        ],
        "tags": [
            "country:ae", "country:mena", "region:global",
            "아부다비", "국부펀드", "금융본사", "마천루", "은빛유리", "오피스",
            "abu-dhabi", "sovereign-fund", "financial-hq", "supertall", "silver-glass", "office",
        ],
        "stamps": [
            # Stepped institutional white-and-glass tower rising from broad solar-roofed podium
            deck("gl_deck_steel", 2, 0, 8, 2),
            *wall_rows("gl_wall_glass_dubai", 2, 2, 9, 8, ground_row=False),
            # Grounded sail crown & twin spire telemetry masts
            p("m093_crown_sail_parapet_3x2", 4, 0),
            p("gl_prop_antenna", 2, 0),
            p("gl_prop_antenna", 9, 0),
            # Upper executive diagrid curtain wall
            p("m093_win_diagrid_bay_2x1", 3, 3),
            p("m093_win_diagrid_bay_2x1", 7, 3),
            p("m093_win_skylounge_2x1", 5, 5),
            p("gl_win_ribbon", 3, 5),
            p("gl_win_ribbon", 8, 5),
            p("m093_win_diagrid_bay_2x1", 3, 7),
            p("m093_win_diagrid_bay_2x1", 7, 7),
            # Full-width marble & steel podium (x=0..12, y=8..13)
            deck("gl_deck_conc", 0, 8, 12, 2),
            *wall_rows("gl_wall_civic_white", 0, 10, 13, 12, ground_row=True),
            p("gl_prop_solar_2x1", 1, 8),
            p("gl_prop_skylight_2x1", 5, 8),
            p("gl_prop_solar_2x1", 9, 8),
            # Podium grand banking hall windows & triple civic portals
            p("gl_win_shop_2x1", 1, 10),
            p("m093_win_skylounge_2x1", 5, 10),
            p("gl_win_shop_2x1", 9, 10),
            p("gl_door_civic_2x1", 1, 12),
            p("gl_door_terminal_2x1", 5, 12),
            p("gl_door_civic_2x1", 9, 12),
        ],
    })

    # 15. Dubai Creek Observation Sky-Tower (9x14)
    buildings.append({
        "id": "m093_dubai_creek_observation_tower",
        "nameKo": "두바이 크릭 전망대 초고층 스카이타워",
        "nameEn": "Dubai Creek Observation Sky-Tower",
        "category": "landmark",
        "style": "dubai-observation-tower",
        "interior": "observation_deck",
        "width": 9,
        "height": 14,
        "doorEvents": [{"x": 3, "y": 13, "w": 3, "h": 1}],
        "tags": [
            "country:ae", "country:mena", "region:global",
            "두바이크릭", "전망대", "스카이타워", "초고층", "랜드마크", "첨탑",
            "dubai-creek", "observation-tower", "skytower", "landmark", "supertall", "spire",
        ],
        "stamps": [
            # Grounded stepped sandstone-and-glass waterfront base (x=0..9, y=10..14)
            deck("gl_deck_sand", 0, 10, 9, 2),
            *wall_rows("gl_wall_sandstone", 0, 12, 14, 9, ground_row=True),
            # Slender structural glass elevator spine (x=2..7, y=5..12)
            *wall_rows("gl_wall_glass_dubai", 2, 5, 12, 5, ground_row=False),
            # Flared upper panoramic observation pod (x=1..8, y=0..6)
            deck("gl_deck_steel", 1, 0, 7, 2),
            *wall_rows("gl_wall_glass_dubai", 1, 2, 6, 7, ground_row=False),
            # Grounded tapering spire crown atop observation pod
            p("m093_crown_dubai_spire_2x2", 3, 0),
            p("gl_prop_antenna", 1, 0),
            p("gl_prop_antenna", 7, 0),
            # Panoramic glowing 360-degree observation sky-lounge pod windows
            p("m093_win_skylounge_2x1", 2, 2),
            p("m093_win_skylounge_2x1", 5, 2),
            p("m093_win_diagrid_bay_2x1", 2, 4),
            p("m093_win_diagrid_bay_2x1", 5, 4),
            # Elevator core diagrid windows
            p("m093_win_diagrid_bay_2x1", 3, 7),
            p("m093_win_skylounge_2x1", 3, 9),
            # Waterfront visitor pavilion mezzanine & portal
            p("gl_win_mashrabiya", 1, 12),
            p("gl_win_arched", 4, 12),
            p("gl_win_mashrabiya", 7, 12),
            p("gl_win_arched", 1, 13),
            p("m093_door_hotel_portico_3x1", 3, 13),
            p("gl_win_arched", 7, 13),
        ],
    })

    # 16. Gulf Fashion Avenue Premium Megamall (15x9)
    buildings.append({
        "id": "m093_gulf_fashion_avenue_mall",
        "nameKo": "걸프 패션 애비뉴 프리미엄 대형몰",
        "nameEn": "Gulf Fashion Avenue Premium Megamall",
        "category": "commercial",
        "style": "dubai-fashion-mall",
        "interior": "shopping_mall",
        "width": 15,
        "height": 9,
        "doorEvents": [
            {"x": 1, "y": 8, "w": 2, "h": 1},
            {"x": 6, "y": 8, "w": 3, "h": 1},
            {"x": 12, "y": 8, "w": 2, "h": 1},
        ],
        "tags": [
            "country:ae", "country:mena", "region:global",
            "패션애비뉴", "두바이", "프리미엄몰", "대형몰", "명품관", "쇼핑센터",
            "fashion-avenue", "dubai", "megamall", "luxury-boutique", "commercial", "mall",
        ],
        "stamps": [
            # Full-span gleaming white-and-glass luxury fashion boulevard mall
            deck("gl_deck_steel", 0, 2, 15, 2),
            *wall_rows("gl_wall_civic_white", 0, 4, 9, 15, ground_row=True),
            # Vaulted central corrugated-steel & glass clerestory gallery (x=4..11, y=0..9)
            *sloped_roof("gl_roof_steel", 4, 0, 7, 2),
            *wall_rows("gl_wall_glass_dubai", 4, 2, 9, 7, ground_row=True),
            # Rooftop VIP terrace infinity skypool & skylight on flanking wings
            p("m093_prop_skypool_3x1", 1, 2),
            p("gl_prop_skylight_2x1", 12, 2),
            # Double-height luxury boutique showcase facade
            p("m093_win_skylounge_2x1", 5, 3),
            p("m093_win_skylounge_2x1", 8, 3),
            p("m093_win_diagrid_bay_2x1", 5, 5),
            p("m093_win_diagrid_bay_2x1", 8, 5),
            p("gl_win_shop_2x1", 1, 5),
            p("gl_win_shop_2x1", 12, 5),
            p("gl_awning_blue_2x1", 1, 7),
            p("gl_awning_blue_2x1", 12, 7),
            # Grand gold porte-cochere + twin terminal boutique portals
            p("gl_door_terminal_2x1", 1, 8),
            p("gl_win_shop_2x1", 4, 8),
            p("m093_door_hotel_portico_3x1", 6, 8),
            p("gl_win_shop_2x1", 9, 8),
            p("gl_door_terminal_2x1", 12, 8),
        ],
    })

    # 17. Doha Corniche Boutique Luxury Hotel (8x11)
    buildings.append({
        "id": "m093_doha_corniche_boutique_hotel",
        "nameKo": "도하 코르니쉬 부티크 럭셔리 호텔",
        "nameEn": "Doha Corniche Boutique Luxury Hotel",
        "category": "hotel",
        "style": "doha-boutique-hotel",
        "interior": "luxury_hotel",
        "width": 8,
        "height": 11,
        "doorEvents": [{"x": 2, "y": 10, "w": 3, "h": 1}],
        "tags": [
            "country:ae", "country:mena", "country:qa", "region:global",
            "도하", "코르니쉬", "부티크호텔", "럭셔리호텔", "사암", "스카이풀",
            "doha", "corniche", "qatar", "boutique-hotel", "luxury-hotel", "skypool",
        ],
        "stamps": [
            # Intimate Gulf boutique tower: turquoise glass upper floors over desert sandstone podium
            deck("gl_deck_sand", 0, 0, 8, 2),
            *wall_rows("gl_wall_glass_dubai", 0, 2, 8, 8, ground_row=False),
            *wall_rows("gl_wall_sandstone", 0, 8, 11, 8, ground_row=True),
            # Grounded rooftop infinity skypool + HVAC unit
            p("m093_prop_skypool_3x1", 2, 0),
            p("gl_prop_hvac", 6, 0),
            # Facade glazing: glowing rooftop suite lounge, diagrid mid-floors, mashrabiya mezzanine
            p("m093_win_skylounge_2x1", 1, 3),
            p("m093_win_skylounge_2x1", 5, 3),
            p("m093_win_diagrid_bay_2x1", 1, 5),
            p("m093_win_diagrid_bay_2x1", 5, 5),
            p("gl_win_mashrabiya", 1, 8),
            p("gl_win_arched", 3, 8),
            p("gl_win_arched", 4, 8),
            p("gl_win_mashrabiya", 6, 8),
            # Ground-floor gold porte-cochere & arched bays
            p("gl_win_arched", 1, 10),
            p("m093_door_hotel_portico_3x1", 2, 10),
            p("gl_win_arched", 6, 10),
        ],
    })

    # 18. Dubai Tech Hub Glass Innovation Campus (12x10)
    buildings.append({
        "id": "m093_dubai_tech_hub_glass_campus",
        "nameKo": "두바이 테크 허브 유리 오피스 캠퍼스",
        "nameEn": "Dubai Tech Hub Glass Innovation Campus",
        "category": "office",
        "style": "dubai-tech-campus",
        "interior": "tech_office",
        "width": 12,
        "height": 10,
        "doorEvents": [
            {"x": 2, "y": 9, "w": 2, "h": 1},
            {"x": 8, "y": 9, "w": 2, "h": 1},
        ],
        "tags": [
            "country:ae", "country:mena", "region:global",
            "두바이인터넷시티", "테크허브", "오피스캠퍼스", "유리빌딩", "스마트시티",
            "dubai", "tech-hub", "innovation-campus", "glass-office", "smart-city", "office",
        ],
        "stamps": [
            # Left stepped turquoise glass R&D block (x=0..7, y=0..10)
            deck("gl_deck_steel", 0, 0, 7, 2),
            *wall_rows("gl_wall_glass_dubai", 0, 2, 10, 7, ground_row=True),
            # Right stepped white architectural studio wing (x=7..12, y=2..10)
            deck("gl_deck_conc", 7, 2, 5, 2),
            *wall_rows("gl_wall_civic_white", 7, 4, 10, 5, ground_row=True),
            # Grounded solar arrays, skylights, cooling unit & sat dish on solid roof decks
            p("gl_prop_skylight_2x1", 1, 0),
            p("gl_prop_solar_2x1", 4, 0),
            p("gl_prop_solar_2x1", 8, 2),
            p("gl_prop_sat_dish", 10, 2),
            # Futuristic diagrid & glowing collaboration lounge windows
            p("m093_win_diagrid_bay_2x1", 1, 3),
            p("m093_win_diagrid_bay_2x1", 4, 3),
            p("m093_win_skylounge_2x1", 2, 5),
            p("m093_win_diagrid_bay_2x1", 8, 5),
            p("gl_win_factory_2x1", 1, 7),
            p("gl_win_factory_2x1", 4, 7),
            p("m093_win_skylounge_2x1", 8, 7),
            # Twin glass terminal entrances
            p("gl_door_terminal_2x1", 2, 9),
            p("gl_win_shop_2x1", 5, 9),
            p("gl_door_terminal_2x1", 8, 9),
        ],
    })

    # 19. Arabian Gold Plaza Royal Suite Hotel (10x12)
    buildings.append({
        "id": "m093_arabian_gold_plaza_hotel",
        "nameKo": "아라비안 골드 플라자 로열 스위트 호텔",
        "nameEn": "Arabian Gold Plaza Royal Suite Hotel",
        "category": "hotel",
        "style": "abudhabi-royal-hotel",
        "interior": "luxury_hotel",
        "width": 10,
        "height": 12,
        "doorEvents": [
            {"x": 1, "y": 11, "w": 2, "h": 1},
            {"x": 4, "y": 11, "w": 3, "h": 1},
            {"x": 7, "y": 11, "w": 2, "h": 1},
        ],
        "tags": [
            "country:ae", "country:mena", "region:global",
            "아부다비", "로열호텔", "스위트호텔", "청록돔", "럭셔리호텔", "골드포르티코",
            "abu-dhabi", "royal-hotel", "suite-hotel", "turquoise-dome", "luxury-hotel",
        ],
        "stamps": [
            # Stepped palace-tower: wide white-and-glass body (x=0..10, y=3..12)
            deck("gl_deck_sand", 0, 3, 10, 2),
            *wall_rows("gl_wall_civic_white", 0, 5, 9, 10, ground_row=False),
            *wall_rows("gl_wall_glass_dubai", 0, 9, 12, 10, ground_row=True),
            # Elevated central domed royal penthouse (x=2..8, y=0..6)
            deck("gl_deck_steel", 2, 0, 6, 2),
            *wall_rows("gl_wall_glass_dubai", 2, 2, 6, 6, ground_row=False),
            # Grounded turquoise-and-gold Arabian dome + corner HVACs
            p("gl_prop_dome_2x2", 4, 0),
            p("gl_prop_antenna", 2, 0),
            p("gl_prop_antenna", 7, 0),
            # Glowing royal penthouse sky-lounges & arched suite facade
            p("m093_win_skylounge_2x1", 4, 3),
            p("gl_win_arched", 1, 6),
            p("m093_win_diagrid_bay_2x1", 3, 6),
            p("m093_win_diagrid_bay_2x1", 5, 6),
            p("gl_win_arched", 8, 6),
            p("m093_win_skylounge_2x1", 1, 8),
            p("m093_win_skylounge_2x1", 7, 8),
            # Ground-floor grand gold porte-cochere + flanking entrances
            p("gl_door_civic_2x1", 1, 11),
            p("m093_door_hotel_portico_3x1", 4, 11),
            p("gl_door_civic_2x1", 7, 11),
        ],
    })

    # 20. Gulf Skybridge Twin Luxury Residences (14x13)
    buildings.append({
        "id": "m093_gulf_skybridge_residences",
        "nameKo": "걸프 스카이브릿지 트윈 초고층 레지던스",
        "nameEn": "Gulf Skybridge Twin Luxury Residences",
        "category": "residential",
        "style": "dubai-skybridge-residences",
        "interior": "luxury_apartment",
        "width": 14,
        "height": 13,
        "doorEvents": [
            {"x": 1, "y": 12, "w": 2, "h": 1},
            {"x": 5, "y": 12, "w": 3, "h": 1},
            {"x": 11, "y": 12, "w": 2, "h": 1},
        ],
        "tags": [
            "country:ae", "country:mena", "region:global",
            "두바이", "스카이브릿지", "트윈타워", "초고층레지던스", "인피니티풀", "럭셔리주거",
            "dubai", "skybridge", "twin-residences", "infinity-pool", "supertall", "residential",
        ],
        "stamps": [
            # Twin glass-and-white residential towers (x=0..5 and x=9..14, y=0..13)
            deck("gl_deck_steel", 0, 0, 5, 2),
            *wall_rows("gl_wall_glass_dubai", 0, 2, 13, 5, ground_row=True),
            deck("gl_deck_steel", 9, 0, 5, 2),
            *wall_rows("gl_wall_glass_dubai", 9, 2, 13, 5, ground_row=True),
            # Elevated central skybridge linking the twin towers (x=5..9, y=2..6)
            deck("gl_deck_steel", 5, 2, 4, 2),
            *wall_rows("gl_wall_civic_white", 5, 4, 6, 4, ground_row=False),
            # Ground-level landscaped podium courtyard pavilion under skybridge (x=5..9, y=8..13)
            deck("gl_deck_sand", 5, 8, 4, 2),
            *wall_rows("gl_wall_civic_white", 5, 10, 13, 4, ground_row=True),
            # Grounded crowns on twin towers + elevated infinity skypool right on the skybridge!
            p("m093_crown_dubai_spire_2x2", 1, 0),
            p("gl_prop_penthouse_2x2", 10, 0),
            p("m093_prop_skypool_3x1", 5, 2),
            p("gl_prop_skylight_2x1", 6, 8),
            # Skybridge panoramic glowing lounge + twin tower diagrid facades
            p("m093_win_skylounge_2x1", 6, 4),
            p("m093_win_diagrid_bay_2x1", 1, 3),
            p("m093_win_diagrid_bay_2x1", 11, 3),
            p("m093_win_skylounge_2x1", 1, 6),
            p("m093_win_skylounge_2x1", 11, 6),
            p("m093_win_diagrid_bay_2x1", 1, 9),
            p("m093_win_diagrid_bay_2x1", 11, 9),
            p("gl_win_shop_2x1", 6, 10),
            # Triple waterfront grand portals
            p("gl_door_terminal_2x1", 1, 12),
            p("m093_door_hotel_portico_3x1", 5, 12),
            p("gl_door_terminal_2x1", 11, 12),
        ],
    })

    return buildings


def _audit_specs(buildings: list[dict[str, Any]]) -> None:
    """Strict pre-compile audit on size range, tags, roof depth, and grounded props."""
    assert len(buildings) == 20, f"Expected 20 buildings, got {len(buildings)}"
    for b in buildings:
        bid = b["id"]
        w, h = int(b["width"]), int(b["height"])
        assert 7 <= w <= 15, f"{bid}: width {w} outside 7..15"
        assert 8 <= h <= 14, f"{bid}: height {h} outside 8..14"
        tags = set(b.get("tags") or [])
        assert "region:global" in tags and "country:ae" in tags and "country:mena" in tags, (
            f"{bid}: missing required tags region:global / country:ae / country:mena"
        )
        # Verify every deck has >= 2 rows and collect solid roof cells
        roof_cells: set[tuple[int, int]] = set()
        for op in b["stamps"]:
            if op.get("macro") == "deck_9slice":
                dh = int(op["h"])
                dw = int(op["w"])
                assert dh >= 2 and dw >= 2, f"{bid}: deck must be >= 2x2"
                for ry in range(int(op["y"]), int(op["y"]) + dh):
                    for rx in range(int(op["x"]), int(op["x"]) + dw):
                        roof_cells.add((rx, ry))
        # Verify every rooftop prop / crown sits completely inside solid roof cells
        prop_dims = {
            "m093_crown_dubai_spire_2x2": (2, 2),
            "m093_crown_sail_parapet_3x2": (3, 2),
            "m093_prop_skypool_3x1": (3, 1),
            "gl_prop_dome_2x2": (2, 2),
            "gl_prop_helipad_3x3": (3, 3),
            "gl_prop_cooling_tower_2x2": (2, 2),
            "gl_prop_penthouse_2x2": (2, 2),
            "gl_prop_skylight_2x1": (2, 1),
            "gl_prop_solar_2x1": (2, 1),
            "gl_prop_hvac": (1, 1),
            "gl_prop_antenna": (1, 1),
            "gl_prop_sat_dish": (1, 1),
        }
        for op in b["stamps"]:
            pid = op.get("part")
            if pid in prop_dims:
                pw, ph = prop_dims[pid]
                sx, sy = int(op["x"]), int(op["y"])
                for ry in range(sy, sy + ph):
                    for rx in range(sx, sx + pw):
                        assert (rx, ry) in roof_cells, (
                            f"{bid}: rooftop prop {pid} at ({sx},{sy}) cell ({rx},{ry}) not on solid roof deck!"
                        )


def main() -> None:
    saved_parts = build_bespoke_parts()
    print(f"[{PACK_ID}] Generated {len(saved_parts)} bespoke parts -> {PARTS_DIR.relative_to(REPO)}")
    buildings = build_specs()
    _audit_specs(buildings)
    build_modern_pack(PACK_ID, PACK_CODE, REGION, PACK_TITLE, buildings)


if __name__ == "__main__":
    main()
