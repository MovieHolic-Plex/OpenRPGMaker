"""Pack `m091_gl_mena_souq` — 중동 사막 석회 안뜰 주택·마슈라비야 빌라·바자르 수크·찻집 20종 (Global Modern 2,000).

Generates 6 bespoke 16px modular architectural parts (`m091_*`) into:
  tiledata/modern-city/global2000/packs/m091_gl_mena_souq/parts/
and compiles 20 distinct Riyadh, Amman, Doha, Al-Fahidi, Muscat, and Jeddah limestone
courtyard residences, mashrabiya villas, covered bazaar souq arcades, spice/carpet
emporiums, traditional majlis tea houses, and windcatcher townhouses via
`build_modern_pack(...)` into:
  tiledata/modern-city/global2000/packs/m091_gl_mena_souq/

Strict guarantees:
  - Locked `fable-city.json` palette (pv=0, av=0, #000000=0px, dark0Ratio<=0.32, pixelDiff=0)
  - Single 8-connected component on every bespoke part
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

PACK_ID = "m091_gl_mena_souq"
PACK_CODE = "m091"
REGION = "global"
PACK_TITLE = "중동 사막 석회 안뜰 주택·마슈라비야 빌라·바자르 수크·찻집 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# Single-Component Connectivity Verification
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
# 6 Bespoke MENA Architectural Modular Parts (`m091_*`)
# ---------------------------------------------------------------------------

def make_m091_prop_badgir_2x2() -> Image.Image:
    """32x32 Al-Fahidi / Persian Gulf Badgir (Barjeel) limestone windcatcher tower with teak chandal poles."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    k_out = rc("kinari", 0)
    k_dk = rc("kinari", 1)
    k_lo = rc("kinari", 2)
    k_md = rc("kinari", 3)
    k_hi = rc("kinari", 4)
    c_lo = rc("cream", 2)
    c_md = rc("cream", 4)
    c_hi = rc("cream", 5)
    c_top = rc("cream", 6)
    st_lo = rc("stone", 1)
    st_md = rc("stone", 3)
    wd_out = rc("wood", 0)
    wd_dk = rc("wood", 1)
    wd_lo = rc("wood", 2)
    wd_md = rc("wood", 4)
    cd_md = rc("cedar", 3)
    cd_hi = rc("cedar", 5)

    # 1. Stepped scalloped crenellation crown & 3/4 top wind-shaft plane (y=1..7)
    for mx in (7, 12, 17, 22):
        _fill(im, mx, 1, mx + 3, 4, k_out)
        _fill(im, mx + 1, 2, mx + 2, 4, c_top)
    _fill(im, 6, 3, 26, 8, k_out)
    _fill(im, 7, 4, 25, 7, c_hi)
    # 3/4 top-down recessed wind-shaft top cap
    _fill(im, 8, 4, 24, 5, c_top)
    _fill(im, 9, 5, 23, 6, k_lo)
    _fill(im, 15, 5, 17, 6, c_md)

    # 2. Main square limestone windcatcher shaft (x=7..25, y=7..24)
    _fill(im, 7, 7, 25, 25, k_out)
    _fill(im, 8, 7, 24, 24, c_md)
    # Left sunlit limestone corner pilaster & right shaded corner pilaster
    _fill(im, 8, 7, 10, 24, c_top)
    _fill(im, 10, 7, 11, 24, c_hi)
    _fill(im, 21, 7, 23, 24, k_hi)
    _fill(im, 23, 7, 24, 24, k_md)

    # Twin deep vertical ventilation louver shafts (x=11..15 and x=17..21, y=9..21)
    for sx0, sx1 in ((11, 15), (17, 21)):
        _fill(im, sx0, 9, sx1, 21, wd_dk)
        # Subtle pointed arch louver head
        _fill(im, sx0 + 1, 8, sx1 - 1, 9, wd_dk)
        _set(im, sx0, 9, c_lo)
        _set(im, sx1 - 1, 9, k_lo)
        # Interior vertical sandstone fin & horizontal wooden air-baffle slats
        _fill(im, sx0 + 1, 10, sx0 + 2, 21, wd_lo)
        for by in (12, 15, 18):
            _fill(im, sx0, by, sx1, by + 1, cd_md)
            _set(im, sx0 + 1, by, cd_hi)
        # Bottom sill of louver bay
        _fill(im, sx0, 21, sx1, 22, c_top if sx0 < 16 else c_hi)

    # Central vertical masonry pier between twin shafts
    _fill(im, 15, 8, 17, 23, c_hi)
    _fill(im, 15, 8, 16, 23, c_top)

    # Projecting dark teak chandal scaffolding poles (strictly connected to shaft x=7 and x=24)
    for py in (10, 15, 20):
        _fill(im, 4, py, 8, py + 2, wd_out)
        _fill(im, 5, py, 7, py + 1, cd_hi)
        _fill(im, 24, py, 28, py + 2, wd_out)
        _fill(im, 25, py, 27, py + 1, wd_md)

    # 3. Carved horizontal stringcourse collar (y=23..26)
    _fill(im, 5, 23, 27, 26, k_out)
    _fill(im, 6, 24, 26, 25, c_top)
    _fill(im, 6, 25, 26, 26, k_md)

    # 4. Grounded stepped limestone roof plinth (x=4..28, y=26..32)
    _fill(im, 4, 26, 28, 32, k_out)
    _fill(im, 5, 26, 27, 27, c_top)
    _fill(im, 5, 27, 14, 30, c_hi)
    _fill(im, 14, 27, 22, 30, c_md)
    _fill(im, 22, 27, 27, 30, k_hi)
    # Recessed decorative blind niches along base plinth
    for nx in (8, 15, 22):
        _fill(im, nx, 28, nx + 2, 30, k_lo)
    # Crisp base grounding rim
    _fill(im, 5, 30, 27, 31, st_md)
    _fill(im, 5, 31, 27, 32, st_lo)
    return im


def make_m091_win_mashrabiya_oriel_2x1() -> Image.Image:
    """32x16 Carved teak Mashrabiya / Roshan lattice projecting oriel window."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    wd_out = rc("wood", 0)
    wd_dk = rc("wood", 1)
    wd_lo = rc("wood", 2)
    wd_md = rc("wood", 3)
    cd_lo = rc("cedar", 2)
    cd_md = rc("cedar", 3)
    cd_hi = rc("cedar", 4)
    cd_top = rc("cedar", 5)
    yl_md = rc("yellow", 3)
    yl_hi = rc("yellow", 5)
    or_md = rc("orange", 4)

    # 1. Overhanging carved teak 3/4 hood cornice (x=1..31, y=0..4)
    _fill(im, 1, 0, 31, 1, wd_out)
    _fill(im, 1, 1, 31, 3, cd_top)
    _fill(im, 1, 2, 31, 3, cd_hi)
    _fill(im, 2, 3, 30, 4, wd_lo)
    for dx in range(3, 29, 3):
        _set(im, dx, 2, cd_md)
        _set(im, dx, 3, wd_out)

    # 2. Projecting three-bay wooden mashrabiya lattice housing (x=2..30, y=3..13)
    _fill(im, 2, 3, 30, 13, wd_out)
    _fill(im, 3, 4, 29, 12, cd_lo)

    # Three recessed geometric fretwork bays
    bays = ((4, 11), (12, 20), (21, 28))
    for bx0, bx1 in bays:
        _fill(im, bx0, 4, bx1, 11, wd_dk)
        # Carved arched top spandrel accents
        _set(im, bx0, 4, cd_md)
        _set(im, bx1 - 1, 4, cd_md)
        # Fine diamond mashrabiya lattice + subtle warm interior lantern glow
        for y in range(5, 11):
            for x in range(bx0, bx1):
                if (x + y) % 2 == 0:
                    _set(im, x, y, cd_hi if y < 8 else cd_md)
                elif y in (6, 8) and x in (bx0 + 2, bx1 - 3):
                    _set(im, x, y, yl_hi if bx0 == 12 else or_md)
                elif y == 7 and x == (bx0 + bx1) // 2:
                    _set(im, x, y, yl_md)

    # Turned vertical teak colonnettes dividing the 3 bays
    for mx in (11, 20):
        _fill(im, mx, 4, mx + 1, 12, cd_top)
        _set(im, mx, 7, wd_md)
        _set(im, mx, 10, wd_md)
    # Side outer projecting frames
    _fill(im, 3, 4, 4, 12, cd_top)
    _fill(im, 28, 4, 29, 12, cd_md)

    # 3. Projecting sill shelf & three stepped wooden corbel brackets (y=11..15)
    _fill(im, 1, 11, 31, 13, wd_out)
    _fill(im, 2, 11, 30, 12, cd_top)
    _fill(im, 2, 12, 30, 13, cd_lo)
    for cx0 in (4, 14, 24):
        _fill(im, cx0, 13, cx0 + 4, 15, wd_out)
        _fill(im, cx0 + 1, 13, cx0 + 3, 14, cd_hi)
        _set(im, cx0 + 1, 14, wd_md)
    return im


def make_m091_prop_crenellation_2x1() -> Image.Image:
    """32x16 Scalloped Najdi/Gulf limestone desert crenellation parapet cap with furjat slits."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    k_out = rc("kinari", 0)
    k_lo = rc("kinari", 2)
    k_md = rc("kinari", 3)
    k_hi = rc("kinari", 4)
    c_md = rc("cream", 4)
    c_hi = rc("cream", 5)
    c_top = rc("cream", 6)
    st_lo = rc("stone", 1)
    wd_lo = rc("wood", 2)

    # 1. Four stepped scalloped limestone merlons (centers at x=4, 12, 20, 28)
    for cx in (4, 12, 20, 28):
        # Outer dark silhouette
        _fill(im, cx - 1, 2, cx + 1, 5, k_out)
        _fill(im, cx - 2, 4, cx + 2, 7, k_out)
        _fill(im, cx - 3, 6, cx + 3, 10, k_out)
        # Illuminated stepped cream limestone interior
        _fill(im, cx - 1, 3, cx + 1, 5, c_top)
        _fill(im, cx - 1, 5, cx + 1, 7, c_hi)
        _set(im, cx - 1, 5, c_top)
        _set(im, cx + 1, 5, k_hi)
        _fill(im, cx - 2, 7, cx + 2, 10, c_md)
        _fill(im, cx - 2, 7, cx - 1, 10, c_top)
        _set(im, cx + 1, 7, k_md)

    # 2. Continuous desert sandstone parapet rail (x=0..32, y=9..15)
    _fill(im, 0, 9, 32, 10, k_out)
    # Open the merlon necks smoothly into the continuous rail
    for cx in (4, 12, 20, 28):
        _fill(im, cx - 2, 9, cx + 2, 10, c_hi)
        _set(im, cx - 2, 9, c_top)
        _set(im, cx + 1, 9, k_hi)

    _fill(im, 0, 10, 32, 14, c_md)
    _fill(im, 0, 10, 32, 11, c_hi)
    # Classic Najdi triangular furjat ventilation slits under each merlon
    for cx in (4, 12, 20, 28):
        _set(im, cx - 1, 12, wd_lo)
        _set(im, cx, 12, wd_lo)
        _set(im, cx, 11, k_lo)
    # Carved horizontal sandstone cornice trim & cast underside shadow
    _fill(im, 0, 13, 32, 14, c_top)
    for dx in range(1, 32, 4):
        _set(im, dx, 13, k_lo)
    _fill(im, 0, 14, 32, 15, k_md)
    _fill(im, 0, 15, 32, 16, st_lo)
    return im


def make_m091_awning_souq_stripe_2x1() -> Image.Image:
    """32x16 Striped saffron-terracotta & cream desert souq fabric shade canopy with Sadu trim."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    wd_out = rc("wood", 0)
    cd_md = rc("cedar", 3)
    cd_hi = rc("cedar", 5)
    rt_out = rc("rooftile", 0)
    rt_lo = rc("rooftile", 2)
    rt_md = rc("rooftile", 4)
    rt_hi = rc("rooftile", 5)
    c_lo = rc("cream", 2)
    c_md = rc("cream", 4)
    c_hi = rc("cream", 6)
    tl_dk = rc("teal", 1)
    tl_md = rc("teal", 3)
    tl_hi = rc("teal", 5)

    # 1. Cedar wooden top shade beam & side bracket pegs (y=2..4)
    _fill(im, 1, 2, 31, 4, wd_out)
    _fill(im, 2, 2, 30, 3, cd_hi)
    _fill(im, 2, 3, 30, 4, cd_md)

    # 2. Sloped striped woven bazaar canopy (x=1..31, y=4..12)
    _fill(im, 1, 4, 31, 13, rt_out)
    for y in range(4, 12):
        for x in range(2, 30):
            stripe = ((x - 2) // 4) % 2 == 0
            if y == 10:
                # Woven Bedouin Sadu turquoise decorative accent band
                col = tl_hi if (x % 2 == 0) else tl_md
            elif y == 11:
                col = tl_dk if stripe else c_lo
            elif y < 6:
                col = rt_hi if stripe else c_hi
            elif y < 9:
                col = rt_md if stripe else c_md
            else:
                col = rt_lo if stripe else c_lo
            _set(im, x, y, col)

    # 3. Scalloped fabric valance & warm tassels (y=12..15)
    for x in range(2, 30):
        stripe = ((x - 2) // 4) % 2 == 0
        scallop = (x - 2) % 4 in (1, 2)
        _set(im, x, 12, rt_md if stripe else c_md)
        if scallop:
            _set(im, x, 13, rt_lo if stripe else c_lo)
            _set(im, x, 14, rt_out)
        else:
            _set(im, x, 13, rt_out)
    return im


def make_m091_door_bazaar_portal_2x1() -> Image.Image:
    """32x16 Pointed-arch carved wooden bazaar portal with lapis/teal tile spandrels & lantern."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    k_out = rc("kinari", 0)
    k_lo = rc("kinari", 2)
    k_md = rc("kinari", 3)
    c_md = rc("cream", 4)
    c_hi = rc("cream", 5)
    c_top = rc("cream", 6)
    st_md = rc("stone", 3)
    bl_dk = rc("blue", 1)
    bl_md = rc("blue", 3)
    bl_hi = rc("blue", 4)
    tl_hi = rc("teal", 4)
    wd_out = rc("wood", 0)
    wd_dk = rc("wood", 1)
    wd_lo = rc("wood", 2)
    wd_md = rc("wood", 4)
    cd_hi = rc("cedar", 4)
    yl_md = rc("yellow", 3)
    yl_hi = rc("yellow", 5)
    or_md = rc("orange", 4)

    # 1. Outer carved limestone portal surround & dentil lintel (x=1..31, y=0..16)
    _fill(im, 1, 0, 31, 16, k_out)
    _fill(im, 2, 1, 30, 2, c_top)
    for dx in range(3, 29, 3):
        _set(im, dx, 1, k_lo)
    # Flanking carved sandstone pilasters
    _fill(im, 2, 2, 6, 14, c_hi)
    _fill(im, 2, 2, 3, 14, c_top)
    _fill(im, 26, 2, 30, 14, k_md)
    _fill(im, 26, 2, 27, 14, c_md)

    # 2. Lapis-blue & turquoise glazed ceramic tile spandrels (y=2..7)
    _fill(im, 5, 2, 27, 7, bl_dk)
    for y in range(2, 7):
        for x in range(6, 26):
            _set(im, x, y, tl_hi if (x + y) % 3 == 0 else bl_md)
    _set(im, 7, 3, bl_hi)
    _set(im, 24, 3, bl_hi)

    # 3. Pointed ogee limestone arch voussoirs & recessed carved cedar double doors
    arch_rows = [
        (2, 15, 17),
        (3, 12, 20),
        (4, 9, 23),
        (5, 7, 25),
        (6, 6, 26),
    ]
    for ay, ax0, ax1 in arch_rows:
        # Bright pointed arch limestone collar
        _fill(im, max(5, ax0 - 1), ay, min(27, ax1 + 1), ay + 1, c_top if ay % 2 == 0 else or_md)
        # Recessed dark wood interior inside the arch
        _fill(im, ax0, ay, ax1, ay + 1, wd_dk)

    # Main carved wooden double door leaves (x=6..26, y=6..14)
    _fill(im, 6, 6, 26, 14, wd_out)
    _fill(im, 7, 6, 15, 14, wd_md)
    _fill(im, 17, 6, 25, 14, wd_md)
    # Recessed geometric carved door panels & cedar molding
    for dx0 in (8, 18):
        _fill(im, dx0, 7, dx0 + 6, 13, wd_lo)
        _fill(im, dx0 + 1, 8, dx0 + 5, 12, cd_hi)
        _fill(im, dx0 + 2, 9, dx0 + 4, 11, wd_lo)
        # Corner brass door bosses
        _set(im, dx0, 7, yl_md)
        _set(im, dx0 + 5, 7, yl_md)
        _set(im, dx0, 12, yl_md)
        _set(im, dx0 + 5, 12, yl_md)
    # Center vertical meeting stile & brass ring knockers
    _fill(im, 15, 5, 17, 14, wd_out)
    _set(im, 14, 10, yl_hi)
    _set(im, 17, 10, yl_hi)

    # Glowing hanging brass bazaar lantern tucked inside pointed arch apex (y=3..7)
    _fill(im, 15, 3, 17, 7, yl_md)
    _fill(im, 15, 4, 17, 6, yl_hi)
    _set(im, 16, 6, or_md)

    # 4. Flush sandstone entrance threshold step (y=14..16)
    _fill(im, 1, 14, 31, 16, k_out)
    _fill(im, 2, 14, 30, 15, c_top)
    _fill(im, 2, 15, 30, 16, st_md)
    return im


def make_m091_prop_sandstone_dome_2x2() -> Image.Image:
    """32x32 Warm desert sandstone fluted dome on octagonal clerestory drum with golden crescent finial."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    cx = 15.5
    k_out = rc("kinari", 0)
    k_lo = rc("kinari", 2)
    k_md = rc("kinari", 3)
    k_hi = rc("kinari", 4)
    c_lo = rc("cream", 2)
    c_md = rc("cream", 4)
    c_hi = rc("cream", 5)
    c_top = rc("cream", 6)
    st_lo = rc("stone", 1)
    rt_lo = rc("rooftile", 2)
    rt_md = rc("rooftile", 4)
    wd_dk = rc("wood", 1)
    yl_lo = rc("yellow", 2)
    yl_md = rc("yellow", 4)
    yl_hi = rc("yellow", 5)

    # 1. Grounded octagonal sandstone clerestory drum base (x=4..28, y=20..32)
    _fill(im, 4, 21, 28, 31, k_out)
    _fill(im, 5, 22, 27, 29, c_md)
    _fill(im, 5, 22, 13, 29, c_hi)
    _fill(im, 5, 22, 8, 29, c_top)
    _fill(im, 21, 22, 27, 29, k_md)
    # Decorative terracotta & ochre muqarnas collar ring
    _fill(im, 4, 20, 28, 21, rt_md)
    _fill(im, 4, 21, 28, 22, rt_lo)
    for dx in range(6, 27, 3):
        _set(im, dx, 20, yl_md)
    # Tiny arched clerestory vents around drum
    for wx in (7, 11, 15, 19, 23):
        _fill(im, wx, 24, wx + 2, 27, wd_dk)
        _set(im, wx, 23, c_top)
        _set(im, wx + 1, 23, c_hi)
    # Grounding sandstone step base rim (y=29..32)
    _fill(im, 3, 29, 29, 31, k_out)
    _fill(im, 4, 29, 28, 30, c_hi)
    _fill(im, 4, 30, 28, 31, st_lo)

    # 2. Pointed ribbed warm sandstone dome shell (y=6..21)
    cy_dome = 16.5
    rx_dome = 11.2
    ry_dome = 9.8
    for y in range(6, 21):
        for x in range(4, 28):
            dx = (x - cx) / rx_dome
            dy = (y - cy_dome) / ry_dome
            taper = 0.0 if y >= 10 else (10 - y) * 0.085
            dist = math.hypot(dx * (1.0 + taper), dy)
            if dist <= 1.0:
                if dist > 0.90:
                    col = k_out
                else:
                    light = -0.58 * dx - 0.50 * dy
                    rib = 0.14 if int(round(abs(x - cx))) % 4 == 0 else 0.0
                    val = light - rib
                    if val > 0.40:
                        col = c_top
                    elif val > 0.14:
                        col = c_hi
                    elif val > -0.14:
                        col = c_md
                    elif val > -0.40:
                        col = k_hi
                    else:
                        col = k_md
                _set(im, x, y, col)

    # Golden ornamental waist molding around dome base
    for x in range(5, 27):
        if im.getpixel((x, 19))[3] == 255:
            _set(im, x, 19, yl_md if x < 18 else c_lo)
            _set(im, x, 20, k_lo)

    # 3. Grounded golden brass crescent (hilal) finial directly connected at y=1..7
    _fill(im, 14, 6, 18, 8, yl_lo)
    _fill(im, 15, 5, 17, 7, yl_md)
    _fill(im, 15, 2, 17, 6, yl_hi)
    # Upturned crescent arms connected cleanly through y=3..4
    _fill(im, 13, 3, 19, 4, yl_md)
    _set(im, 13, 2, yl_hi)
    _set(im, 13, 1, yl_md)
    _set(im, 18, 2, yl_md)
    _set(im, 18, 1, yl_lo)
    _set(im, 14, 3, yl_hi)
    _set(im, 15, 1, yl_hi)
    return im


def build_bespoke_parts() -> list[Path]:
    creators = {
        "m091_prop_badgir_2x2": make_m091_prop_badgir_2x2,
        "m091_win_mashrabiya_oriel_2x1": make_m091_win_mashrabiya_oriel_2x1,
        "m091_prop_crenellation_2x1": make_m091_prop_crenellation_2x1,
        "m091_awning_souq_stripe_2x1": make_m091_awning_souq_stripe_2x1,
        "m091_door_bazaar_portal_2x1": make_m091_door_bazaar_portal_2x1,
        "m091_prop_sandstone_dome_2x2": make_m091_prop_sandstone_dome_2x2,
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
# 20 Distinct MENA Desert Limestone Courtyard Residences, Mashrabiya Villas,
# Covered Bazaar Souq Arcades, Spice/Carpet Emporiums & Majlis Tea Houses
# ---------------------------------------------------------------------------

def build_specs() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Al-Fahidi Badgir Windcatcher Courtyard House (10x8)
    buildings.append({
        "id": "m091_al_fahidi_badgir_house",
        "nameKo": "알파히디 바드기르 바람탑 안뜰주택",
        "nameEn": "Al-Fahidi Badgir Windcatcher Courtyard House",
        "category": "residential",
        "style": "mena-gulf-badgir",
        "interior": "courtyard_house",
        "width": 10,
        "height": 8,
        "doorEvents": [{"x": 1, "y": 7, "w": 2, "h": 1}],
        "tags": [
            "country:mena", "알파히디", "바드기르", "바람탑", "안뜰주택", "석회암주택", "두바이",
            "al-fahidi", "badgir", "windcatcher", "courtyard-house", "limestone", "gulf", "residential",
        ],
        "stamps": [
            # Taller right windcatcher living wing (x=5..10, y=0..8)
            deck("gl_deck_sand", 5, 0, 5, 3),
            *wall_rows("gl_wall_sandstone", 5, 3, 8, 5, ground_row=True),
            # Lower left courtyard residence wing (x=0..5, y=1..8)
            deck("gl_deck_sand", 0, 1, 5, 2),
            *wall_rows("gl_wall_sandstone", 0, 3, 8, 5, ground_row=True),
            # Grounded rooftop windcatcher tower + scalloped crenellations
            p("m091_prop_badgir_2x2", 7, 0),
            p("m091_prop_crenellation_2x1", 1, 2),
            p("m091_prop_crenellation_2x1", 6, 2),
            # Upper mashrabiya oriel + carved arched windows
            p("m091_win_mashrabiya_oriel_2x1", 1, 4),
            p("gl_win_arched", 6, 4),
            p("gl_win_mashrabiya", 8, 4),
            p("m091_awning_souq_stripe_2x1", 1, 6),
            # Ground floor carved portal + arched windows (cleanly inside each wing)
            p("m091_door_bazaar_portal_2x1", 1, 7),
            p("gl_win_arched", 3, 7),
            p("gl_win_arched", 6, 7),
            p("gl_win_arched", 8, 7),
        ],
    })

    # 2. Riyadh Najdi Limestone Courtyard Villa (12x8)
    buildings.append({
        "id": "m091_riyadh_najdi_courtyard_villa",
        "nameKo": "리야드 나즈디 석회 안뜰 빌라",
        "nameEn": "Riyadh Najdi Limestone Courtyard Villa",
        "category": "residential",
        "style": "mena-najdi-villa",
        "interior": "courtyard_villa",
        "width": 12,
        "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 9, "y": 7, "w": 2, "h": 1},
        ],
        "tags": [
            "country:mena", "리야드", "나즈디", "석회암", "안뜰빌라", "빌라", "사우디",
            "riyadh", "najdi", "limestone", "courtyard-villa", "villa", "crenellation", "residential",
        ],
        "stamps": [
            # Twin flanking Najdi limestone towers (x=0..4 and x=8..12, y=0..8)
            deck("gl_deck_sand", 0, 0, 4, 2),
            *wall_rows("gl_wall_sandstone", 0, 2, 8, 4, ground_row=True),
            deck("gl_deck_sand", 8, 0, 4, 2),
            *wall_rows("gl_wall_sandstone", 8, 2, 8, 4, ground_row=True),
            # Recessed central shaded courtyard terrace block (x=4..8, y=1..8)
            deck("gl_deck_sand", 4, 1, 4, 2),
            *wall_rows("gl_wall_sandstone", 4, 3, 8, 4, ground_row=True),
            # Scalloped Najdi crenellation caps across all roof parapets + courtyard skylight
            p("m091_prop_crenellation_2x1", 1, 1),
            p("m091_prop_crenellation_2x1", 9, 1),
            p("gl_prop_skylight_2x1", 5, 1),
            p("m091_prop_crenellation_2x1", 5, 2),
            # Rhythmic mashrabiya bays & pointed arch windows
            p("m091_win_mashrabiya_oriel_2x1", 1, 3),
            p("m091_win_mashrabiya_oriel_2x1", 9, 3),
            p("gl_win_arched", 5, 4),
            p("gl_win_arched", 6, 4),
            p("gl_win_mashrabiya", 1, 5),
            p("gl_win_mashrabiya", 10, 5),
            p("m091_awning_souq_stripe_2x1", 5, 6),
            # Twin carved courtyard portals + central arched parlor windows
            p("m091_door_bazaar_portal_2x1", 1, 7),
            p("gl_win_arched", 5, 7),
            p("gl_win_arched", 6, 7),
            p("gl_door_souq_2x1", 9, 7),
        ],
    })

    # 3. Amman White Limestone Terraced Villa (9x8)
    buildings.append({
        "id": "m091_amman_white_limestone_villa",
        "nameKo": "암만 백색 석회암 계단식 빌라",
        "nameEn": "Amman White Limestone Terraced Villa",
        "category": "residential",
        "style": "mena-levant-villa",
        "interior": "villa",
        "width": 9,
        "height": 8,
        "doorEvents": [{"x": 5, "y": 7, "w": 2, "h": 1}],
        "tags": [
            "country:mena", "암만", "요르단", "백색석회암", "빌라", "테라스주택", "레반트",
            "amman", "jordan", "levant", "limestone-villa", "terraced-villa", "residential",
        ],
        "stamps": [
            # Left terracotta-roofed hillside gallery (x=0..4, y=0..8)
            *sloped_roof("gl_roof_terra", 0, 0, 4, 2),
            *wall_rows("gl_wall_civic_white", 0, 2, 6, 4, ground_row=False),
            *wall_rows("gl_wall_sandstone", 0, 6, 8, 4, ground_row=True),
            # Right sun-drenched limestone terrace wing (x=4..9, y=1..8)
            deck("gl_deck_sand", 4, 1, 5, 2),
            *wall_rows("gl_wall_civic_white", 4, 3, 6, 5, ground_row=False),
            *wall_rows("gl_wall_sandstone", 4, 6, 8, 5, ground_row=True),
            # Grounded solar heater & crenellation trim on terrace
            p("gl_prop_solar_2x1", 6, 1),
            p("m091_prop_crenellation_2x1", 5, 2),
            # Levantine arched windows + projecting teak mashrabiya bay
            p("gl_win_arched", 1, 3),
            p("gl_win_arched", 2, 3),
            p("m091_win_mashrabiya_oriel_2x1", 5, 4),
            p("gl_win_casement_lit", 1, 5),
            p("gl_win_casement_lit", 2, 5),
            p("gl_awning_teal_2x1", 5, 6),
            # Ground limestone podium entrance & arched salon windows
            p("gl_win_arched", 1, 7),
            p("gl_win_arched", 2, 7),
            p("gl_door_souq_2x1", 5, 7),
        ],
    })

    # 4. Doha Souq Waqif Covered Bazaar Arcade (13x7)
    buildings.append({
        "id": "m091_doha_waqif_souq_arcade",
        "nameKo": "도하 수크 와키프 바자르 아케이드",
        "nameEn": "Doha Souq Waqif Covered Bazaar Arcade",
        "category": "commercial",
        "style": "mena-souq-arcade",
        "interior": "bazaar_arcade",
        "width": 13,
        "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 2, "h": 1},
            {"x": 5, "y": 6, "w": 2, "h": 1},
            {"x": 10, "y": 6, "w": 2, "h": 1},
        ],
        "tags": [
            "country:mena", "도하", "수크와키프", "바자르", "수크", "시장아케이드", "상가",
            "doha", "souq-waqif", "bazaar", "souq", "arcade", "market", "commercial",
        ],
        "stamps": [
            # Central raised domed bazaar hall (x=4..9, y=0..7)
            deck("gl_deck_sand", 4, 0, 5, 3),
            *wall_rows("gl_wall_sandstone", 4, 3, 7, 5, ground_row=True),
            # Symmetrical covered souq arcade wings (x=0..4 and x=9..13, y=1..7)
            deck("gl_deck_sand", 0, 1, 4, 2),
            *wall_rows("gl_wall_sandstone", 0, 3, 7, 4, ground_row=True),
            deck("gl_deck_sand", 9, 1, 4, 2),
            *wall_rows("gl_wall_sandstone", 9, 3, 7, 4, ground_row=True),
            # Central sandstone dome + flanking crenellated souq parapets
            p("m091_prop_sandstone_dome_2x2", 5, 0),
            p("m091_prop_crenellation_2x1", 1, 2),
            p("m091_prop_crenellation_2x1", 10, 2),
            # Upper mashrabiya & arched merchant gallery
            p("m091_win_mashrabiya_oriel_2x1", 1, 3),
            p("gl_win_arched", 5, 3),
            p("gl_win_arched", 7, 3),
            p("m091_win_mashrabiya_oriel_2x1", 10, 3),
            # Vibrant striped bazaar shade canopies across ground storefronts
            p("m091_awning_souq_stripe_2x1", 1, 5),
            p("gl_awning_teal_2x1", 5, 5),
            p("m091_awning_souq_stripe_2x1", 10, 5),
            # Triple flush bazaar portals + merchant vitrines
            p("gl_door_souq_2x1", 1, 6),
            p("m091_door_bazaar_portal_2x1", 5, 6),
            p("gl_win_arched", 8, 6),
            p("gl_door_souq_2x1", 10, 6),
        ],
    })

    # 5. Muscat Muttrah Spice & Frankincense Emporium (9x7)
    buildings.append({
        "id": "m091_muscat_muttrah_spice_emporium",
        "nameKo": "무스카트 무트라 향신료·유향 상회",
        "nameEn": "Muscat Muttrah Spice & Frankincense Emporium",
        "category": "commercial",
        "style": "mena-omani-souq",
        "interior": "spice_shop",
        "width": 9,
        "height": 7,
        "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}],
        "tags": [
            "country:mena", "무스카트", "무트라", "오만", "향신료상점", "유향", "바자르", "수크",
            "muscat", "muttrah", "oman", "spice-shop", "emporium", "souq", "commercial",
        ],
        "stamps": [
            deck("gl_deck_sand", 0, 0, 9, 3),
            *wall_rows("gl_wall_sandstone", 0, 3, 7, 9, ground_row=True),
            # Grounded sandstone dome + twin crenellation crests
            p("m091_prop_sandstone_dome_2x2", 6, 0),
            p("m091_prop_crenellation_2x1", 1, 2),
            p("m091_prop_crenellation_2x1", 3, 2),
            # Upper ornate mashrabiya & arched merchant loft
            p("m091_win_mashrabiya_oriel_2x1", 1, 3),
            p("gl_win_arched", 4, 3),
            p("m091_win_mashrabiya_oriel_2x1", 6, 3),
            # Saffron-striped bazaar shade awnings
            p("m091_awning_souq_stripe_2x1", 1, 5),
            p("m091_awning_souq_stripe_2x1", 4, 5),
            p("gl_awning_red_2x1", 6, 5),
            # Carved bazaar entrance + wide spice showcase vitrines
            p("m091_door_bazaar_portal_2x1", 1, 6),
            p("gl_win_shop_2x1", 4, 6),
            p("gl_win_shop_2x1", 6, 6),
        ],
    })

    # 6. Bazaar Persian Carpet & Textile Emporium (11x8)
    buildings.append({
        "id": "m091_persian_carpet_bazaar_hall",
        "nameKo": "바자르 페르시아 양탄자·직물 백화상회",
        "nameEn": "Bazaar Persian Carpet & Textile Emporium",
        "category": "commercial",
        "style": "mena-carpet-bazaar",
        "interior": "carpet_shop",
        "width": 11,
        "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 8, "y": 7, "w": 2, "h": 1},
        ],
        "tags": [
            "country:mena", "양탄자", "카펫상회", "직물상점", "바자르", "수크", "돔상가",
            "carpet", "rug-emporium", "textile", "bazaar", "souq", "dome", "commercial",
        ],
        "stamps": [
            # Tall central turquoise-domed showroom (x=3..8, y=0..8)
            deck("gl_deck_sand", 3, 0, 5, 3),
            *wall_rows("gl_wall_sandstone", 3, 3, 8, 5, ground_row=True),
            # Side textile display galleries (x=0..3 and x=8..11, y=2..8)
            deck("gl_deck_sand", 0, 2, 3, 2),
            *wall_rows("gl_wall_sandstone", 0, 4, 8, 3, ground_row=True),
            deck("gl_deck_sand", 8, 2, 3, 2),
            *wall_rows("gl_wall_sandstone", 8, 4, 8, 3, ground_row=True),
            # Grounded turquoise ceramic dome + roof vents
            p("gl_prop_dome_2x2", 4, 0),
            p("m091_prop_crenellation_2x1", 4, 2),
            p("gl_prop_hvac", 1, 2),
            p("gl_prop_sat_dish", 9, 2),
            # Multi-level mashrabiya & showroom display windows
            p("gl_win_arched", 4, 3),
            p("gl_win_arched", 6, 3),
            p("m091_win_mashrabiya_oriel_2x1", 4, 5),
            p("gl_win_mashrabiya", 1, 5),
            p("gl_win_mashrabiya", 9, 5),
            p("gl_awning_red_2x1", 1, 6),
            p("m091_awning_souq_stripe_2x1", 4, 6),
            p("gl_awning_red_2x1", 8, 6),
            # Twin entrances + broad central carpet display window
            p("m091_door_bazaar_portal_2x1", 1, 7),
            p("gl_win_shop_2x1", 4, 7),
            p("gl_win_arched", 6, 7),
            p("gl_door_souq_2x1", 8, 7),
        ],
    })

    # 7. Traditional Majlis Mint Tea House (7x6)
    buildings.append({
        "id": "m091_majlis_mint_teahouse",
        "nameKo": "전통 마즐리스 민트 찻집",
        "nameEn": "Traditional Majlis Mint Tea House",
        "category": "cafe",
        "style": "mena-majlis-teahouse",
        "interior": "teahouse",
        "width": 7,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
        "tags": [
            "country:mena", "마즐리스", "찻집", "민트티", "전통찻집", "수크카페", "석회암",
            "majlis", "teahouse", "mint-tea", "cafe", "souq", "limestone",
        ],
        "stamps": [
            deck("gl_deck_sand", 0, 0, 7, 2),
            *wall_rows("gl_wall_sandstone", 0, 2, 6, 7, ground_row=True),
            # Grounded crenellation crest & rooftop skylight
            p("gl_prop_skylight_2x1", 4, 0),
            p("m091_prop_crenellation_2x1", 1, 1),
            p("m091_prop_crenellation_2x1", 4, 1),
            # Cozy upstairs mashrabiya lounge
            p("m091_win_mashrabiya_oriel_2x1", 1, 3),
            p("gl_win_arched", 4, 3),
            p("gl_win_casement_lit", 5, 3),
            # Striped souq canopy + teal tea terrace awning
            p("m091_awning_souq_stripe_2x1", 1, 4),
            p("gl_awning_teal_2x1", 4, 4),
            # Ground carved portal & warm lit tea salon vitrine
            p("m091_door_bazaar_portal_2x1", 1, 5),
            p("gl_win_shop_2x1", 4, 5),
        ],
    })

    # 8. Jeddah Roshan Mashrabiya Townhouse (6x9)
    buildings.append({
        "id": "m091_jeddah_roshan_townhouse",
        "nameKo": "제다 로샨 마슈라비야 3층 타운하우스",
        "nameEn": "Jeddah Roshan Mashrabiya Townhouse",
        "category": "residential",
        "style": "mena-hejaz-roshan",
        "interior": "townhouse",
        "width": 6,
        "height": 9,
        "doorEvents": [{"x": 2, "y": 8, "w": 2, "h": 1}],
        "tags": [
            "country:mena", "제다", "로샨", "마슈라비야", "타운하우스", "산호석주택", "사우디",
            "jeddah", "al-balad", "roshan", "mashrabiya", "townhouse", "residential",
        ],
        "stamps": [
            deck("gl_deck_sand", 0, 0, 6, 2),
            *wall_rows("gl_wall_sandstone", 0, 2, 9, 6, ground_row=True),
            # Grounded crenellation parapet & roof hatch/vent
            p("gl_prop_hvac", 1, 0),
            p("m091_prop_crenellation_2x1", 1, 1),
            p("m091_prop_crenellation_2x1", 3, 1),
            # Stacked triple-tier carved teak roshan mashrabiya bays
            p("m091_win_mashrabiya_oriel_2x1", 2, 3),
            p("gl_win_arched", 1, 4),
            p("gl_win_arched", 4, 4),
            p("m091_win_mashrabiya_oriel_2x1", 2, 5),
            p("gl_win_mashrabiya", 1, 6),
            p("gl_win_mashrabiya", 4, 6),
            p("m091_awning_souq_stripe_2x1", 2, 7),
            # Carved wooden bazaar doorway
            p("m091_door_bazaar_portal_2x1", 2, 8),
        ],
    })

    # 9. Doha Badgir Windcatcher Townhouse (7x9)
    buildings.append({
        "id": "m091_doha_windcatcher_townhouse",
        "nameKo": "도하 바람탑 협소 사막 타운하우스",
        "nameEn": "Doha Badgir Windcatcher Townhouse",
        "category": "residential",
        "style": "mena-gulf-townhouse",
        "interior": "townhouse",
        "width": 7,
        "height": 9,
        "doorEvents": [{"x": 1, "y": 8, "w": 2, "h": 1}],
        "tags": [
            "country:mena", "도하", "카타르", "바람탑", "바드기르", "타운하우스", "석회주택",
            "doha", "qatar", "badgir", "windcatcher", "townhouse", "gulf", "residential",
        ],
        "stamps": [
            deck("gl_deck_sand", 0, 0, 7, 3),
            *wall_rows("gl_wall_sandstone", 0, 3, 9, 7, ground_row=True),
            # Prominent rooftop windcatcher tower + scalloped desert battlements
            p("m091_prop_badgir_2x2", 4, 0),
            p("m091_prop_crenellation_2x1", 1, 2),
            # Asymmetric Gulf facade with mashrabiya + arched clerestories
            p("gl_win_arched", 1, 4),
            p("m091_win_mashrabiya_oriel_2x1", 3, 4),
            p("gl_win_mashrabiya", 1, 6),
            p("gl_win_arched", 3, 6),
            p("gl_win_arched", 5, 6),
            p("m091_awning_souq_stripe_2x1", 1, 7),
            # Ground-floor carved portal + arched room windows
            p("gl_door_souq_2x1", 1, 8),
            p("gl_win_arched", 4, 8),
            p("gl_win_arched", 5, 8),
        ],
    })

    # 10. Levantine Qahwa Coffee Roastery & Tea Parlor (8x6)
    buildings.append({
        "id": "m091_levant_qahwa_coffee_roastery",
        "nameKo": "레반트 카흐와 원두 로스터리 찻집",
        "nameEn": "Levantine Qahwa Coffee Roastery & Tea Parlor",
        "category": "cafe",
        "style": "mena-levant-cafe",
        "interior": "coffee_shop",
        "width": 8,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
        "tags": [
            "country:mena", "카흐와", "아랍커피", "로스터리", "찻집", "카페", "레반트", "암만",
            "qahwa", "arabic-coffee", "roastery", "teahouse", "cafe", "levant", "amman",
        ],
        "stamps": [
            # Main terracotta-roofed roastery parlor (x=0..5, y=0..6)
            *sloped_roof("gl_roof_terra", 0, 0, 5, 2),
            *wall_rows("gl_wall_sandstone", 0, 2, 6, 5, ground_row=True),
            # Side limestone terrace annex (x=5..8, y=1..6)
            deck("gl_deck_sand", 5, 1, 3, 2),
            *wall_rows("gl_wall_civic_white", 5, 3, 6, 3, ground_row=True),
            # Grounded roof vent on terrace
            p("gl_prop_hvac", 6, 1),
            # Warm glowing roastery windows
            p("m091_win_mashrabiya_oriel_2x1", 1, 3),
            p("gl_win_casement_lit", 3, 3),
            p("gl_win_arched", 6, 3),
            p("m091_awning_souq_stripe_2x1", 1, 4),
            p("gl_awning_blue_2x1", 5, 4),
            # Ground cafe entrance + warm shop window (cleanly aligned per wing)
            p("gl_door_souq_2x1", 1, 5),
            p("gl_win_arched", 3, 5),
            p("gl_win_shop_2x1", 5, 5),
        ],
    })

    # 11. Gold Souq Jewelers & Goldsmith Pavilion (10x7)
    buildings.append({
        "id": "m091_gold_souq_jewelers_pavilion",
        "nameKo": "골드 수크 귀금속·공예 아케이드",
        "nameEn": "Gold Souq Jewelers & Goldsmith Pavilion",
        "category": "commercial",
        "style": "mena-gold-souq",
        "interior": "jewelry_shop",
        "width": 10,
        "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 2, "h": 1},
            {"x": 7, "y": 6, "w": 2, "h": 1},
        ],
        "tags": [
            "country:mena", "골드수크", "귀금속", "금시장", "바자르", "수크", "두바이",
            "gold-souq", "jewelry", "goldsmith", "bazaar", "souq", "dubai", "commercial",
        ],
        "stamps": [
            # Central domed gold pavilion (x=3..7, y=0..7)
            deck("gl_deck_sand", 3, 0, 4, 3),
            *wall_rows("gl_wall_sandstone", 3, 3, 7, 4, ground_row=True),
            # Flanking jewelers arcade wings (x=0..3 and x=7..10, y=1..7)
            deck("gl_deck_sand", 0, 1, 3, 2),
            *wall_rows("gl_wall_sandstone", 0, 3, 7, 3, ground_row=True),
            deck("gl_deck_sand", 7, 1, 3, 2),
            *wall_rows("gl_wall_sandstone", 7, 3, 7, 3, ground_row=True),
            # Grounded turquoise dome + crenellation rim
            p("gl_prop_dome_2x2", 4, 0),
            p("m091_prop_crenellation_2x1", 4, 2),
            p("gl_prop_sat_dish", 1, 1),
            p("gl_prop_hvac", 8, 1),
            # Ornate upper facade
            p("gl_win_arched", 1, 3),
            p("m091_win_mashrabiya_oriel_2x1", 4, 3),
            p("gl_win_arched", 8, 3),
            # Alternating blue & saffron striped canopies
            p("gl_awning_blue_2x1", 1, 5),
            p("m091_awning_souq_stripe_2x1", 4, 5),
            p("gl_awning_blue_2x1", 7, 5),
            # Twin portals + sparkling central jewelry display vitrine
            p("m091_door_bazaar_portal_2x1", 1, 6),
            p("gl_win_shop_2x1", 4, 6),
            p("gl_door_souq_2x1", 7, 6),
        ],
    })

    # 12. Amman Limestone Mashrabiya Duplex Villa (8x8)
    buildings.append({
        "id": "m091_amman_mashrabiya_duplex",
        "nameKo": "암만 석회 마슈라비야 2세대 빌라",
        "nameEn": "Amman Limestone Mashrabiya Duplex Villa",
        "category": "residential",
        "style": "mena-amman-duplex",
        "interior": "duplex_villa",
        "width": 8,
        "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 5, "y": 7, "w": 2, "h": 1},
        ],
        "tags": [
            "country:mena", "암만", "마슈라비야", "2세대빌라", "석회암주택", "빌라", "요르단",
            "amman", "mashrabiya", "duplex", "limestone-villa", "jordan", "residential",
        ],
        "stamps": [
            deck("gl_deck_sand", 0, 0, 8, 2),
            *wall_rows("gl_wall_civic_white", 0, 2, 5, 8, ground_row=False),
            *wall_rows("gl_wall_sandstone", 0, 5, 8, 8, ground_row=True),
            # Grounded rooftop solar heater + skylight + crenellations
            p("gl_prop_solar_2x1", 1, 0),
            p("gl_prop_skylight_2x1", 5, 0),
            p("m091_prop_crenellation_2x1", 1, 1),
            p("m091_prop_crenellation_2x1", 5, 1),
            # Symmetrical double-tier mashrabiya & arched duplex windows
            p("m091_win_mashrabiya_oriel_2x1", 1, 3),
            p("m091_win_mashrabiya_oriel_2x1", 5, 3),
            p("gl_win_arched", 1, 5),
            p("gl_win_casement_lit", 3, 5),
            p("gl_win_casement_lit", 4, 5),
            p("gl_win_arched", 6, 5),
            # Twin ground entrances
            p("gl_door_souq_2x1", 1, 7),
            p("m091_door_bazaar_portal_2x1", 5, 7),
        ],
    })

    # 13. Brass Lantern & Coppersmith Souq Workshop (8x7)
    buildings.append({
        "id": "m091_brass_lantern_coppersmith_souq",
        "nameKo": "황동 등불·구리 공방 수크 상점",
        "nameEn": "Brass Lantern & Coppersmith Souq Workshop",
        "category": "commercial",
        "style": "mena-artisan-souq",
        "interior": "craft_shop",
        "width": 8,
        "height": 7,
        "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}],
        "tags": [
            "country:mena", "황동등불", "구리공방", "수크공방", "바자르", "바람탑", "공예상점",
            "brass-lantern", "coppersmith", "workshop", "souq", "bazaar", "artisan", "commercial",
        ],
        "stamps": [
            # Left taller windcatcher artisan house (x=0..5, y=0..7)
            deck("gl_deck_sand", 0, 0, 5, 3),
            *wall_rows("gl_wall_sandstone", 0, 3, 7, 5, ground_row=True),
            # Right terracotta-roofed forge annex (x=5..8, y=2..7)
            *sloped_roof("gl_roof_terra", 5, 2, 3, 2),
            *wall_rows("gl_wall_sandstone", 5, 4, 7, 3, ground_row=True),
            # Grounded badgir wind-vent tower + crenellation
            p("m091_prop_badgir_2x2", 2, 0),
            p("m091_prop_crenellation_2x1", 2, 2),
            # Workshop windows & striped bazaar canopy
            p("gl_win_arched", 1, 3),
            p("gl_win_mashrabiya", 3, 3),
            p("gl_win_casement_lit", 6, 4),
            p("m091_awning_souq_stripe_2x1", 1, 5),
            p("gl_awning_red_2x1", 5, 5),
            # Ground entrance & glowing lantern display showcase
            p("m091_door_bazaar_portal_2x1", 1, 6),
            p("gl_win_shop_2x1", 5, 6),
        ],
    })

    # 14. Muscat Fort-Style Limestone Courtyard Manor (12x9)
    buildings.append({
        "id": "m091_muscat_fort_style_manor",
        "nameKo": "무스카트 요새풍 석회 대저택",
        "nameEn": "Muscat Fort-Style Limestone Courtyard Manor",
        "category": "residential",
        "style": "mena-omani-manor",
        "interior": "manor",
        "width": 12,
        "height": 9,
        "doorEvents": [{"x": 5, "y": 8, "w": 2, "h": 1}],
        "tags": [
            "country:mena", "무스카트", "오만", "요새풍저택", "석회대저택", "안뜰저택", "돔",
            "muscat", "oman", "fort-manor", "courtyard-manor", "limestone", "dome", "residential",
        ],
        "stamps": [
            # Twin fortified corner towers (x=0..4 and x=8..12, y=0..9)
            deck("gl_deck_sand", 0, 0, 4, 2),
            *wall_rows("gl_wall_sandstone", 0, 2, 9, 4, ground_row=True),
            deck("gl_deck_sand", 8, 0, 4, 2),
            *wall_rows("gl_wall_sandstone", 8, 2, 9, 4, ground_row=True),
            # Recessed central domed majlis hall (x=4..8, y=1..9)
            deck("gl_deck_sand", 4, 1, 4, 3),
            *wall_rows("gl_wall_sandstone", 4, 4, 9, 4, ground_row=True),
            # Grounded central sandstone dome + crenellations crowning all 3 bays
            p("m091_prop_sandstone_dome_2x2", 5, 1),
            p("m091_prop_crenellation_2x1", 1, 1),
            p("m091_prop_crenellation_2x1", 9, 1),
            p("m091_prop_crenellation_2x1", 5, 3),
            # Noble upper gallery with carved mashrabiya oriels & arched windows
            p("gl_win_arched", 1, 3),
            p("gl_win_arched", 2, 3),
            p("gl_win_arched", 9, 3),
            p("gl_win_arched", 10, 3),
            p("m091_win_mashrabiya_oriel_2x1", 1, 5),
            p("m091_win_mashrabiya_oriel_2x1", 5, 5),
            p("m091_win_mashrabiya_oriel_2x1", 9, 5),
            p("m091_awning_souq_stripe_2x1", 5, 7),
            # Ceremonial central carved portal + flanking arched ground halls
            p("gl_win_arched", 1, 8),
            p("gl_win_arched", 2, 8),
            p("m091_door_bazaar_portal_2x1", 5, 8),
            p("gl_win_arched", 9, 8),
            p("gl_win_arched", 10, 8),
        ],
    })

    # 15. Oud Perfume & Attar Apothecary Shop (6x6)
    buildings.append({
        "id": "m091_perfume_oud_apothecary",
        "nameKo": "우드 향수·아타르 전통 약방 상점",
        "nameEn": "Oud Perfume & Attar Apothecary Shop",
        "category": "commercial",
        "style": "mena-souq-boutique",
        "interior": "perfume_shop",
        "width": 6,
        "height": 6,
        "doorEvents": [{"x": 2, "y": 5, "w": 2, "h": 1}],
        "tags": [
            "country:mena", "우드향수", "아타르", "향수상점", "전통약방", "수크", "바자르",
            "oud", "perfume", "attar", "apothecary", "souq", "boutique", "commercial",
        ],
        "stamps": [
            deck("gl_deck_sand", 0, 0, 6, 2),
            *wall_rows("gl_wall_sandstone", 0, 2, 6, 6, ground_row=True),
            p("m091_prop_crenellation_2x1", 1, 1),
            p("m091_prop_crenellation_2x1", 3, 1),
            p("m091_win_mashrabiya_oriel_2x1", 2, 3),
            p("gl_win_arched", 1, 3),
            p("gl_win_arched", 4, 3),
            p("m091_awning_souq_stripe_2x1", 2, 4),
            p("m091_door_bazaar_portal_2x1", 2, 5),
        ],
    })

    # 16. Caravanserai Khan Limestone Courtyard Inn (13x9)
    buildings.append({
        "id": "m091_caravanserai_khan_inn",
        "nameKo": "카라반세라이 칸 석회 안뜰 여관",
        "nameEn": "Caravanserai Khan Limestone Courtyard Inn",
        "category": "hospitality",
        "style": "mena-caravanserai",
        "interior": "inn",
        "width": 13,
        "height": 9,
        "doorEvents": [
            {"x": 1, "y": 8, "w": 2, "h": 1},
            {"x": 5, "y": 8, "w": 2, "h": 1},
            {"x": 10, "y": 8, "w": 2, "h": 1},
        ],
        "tags": [
            "country:mena", "카라반세라이", "칸", "여관", "숙소", "안뜰여관", "바람탑", "사막여관",
            "caravanserai", "khan", "inn", "courtyard-inn", "badgir", "dome", "hospitality",
        ],
        "stamps": [
            # Broad central domed khan reception block (x=4..9, y=0..9)
            deck("gl_deck_sand", 4, 0, 5, 3),
            *wall_rows("gl_wall_sandstone", 4, 3, 9, 5, ground_row=True),
            # Flanking windcatcher guestroom wings (x=0..4 and x=9..13, y=1..9)
            deck("gl_deck_sand", 0, 1, 4, 3),
            *wall_rows("gl_wall_sandstone", 0, 4, 9, 4, ground_row=True),
            deck("gl_deck_sand", 9, 1, 4, 3),
            *wall_rows("gl_wall_sandstone", 9, 4, 9, 4, ground_row=True),
            # Grounded central sandstone dome + twin flanking badgir windcatchers
            p("m091_prop_sandstone_dome_2x2", 5, 0),
            p("m091_prop_badgir_2x2", 1, 1),
            p("m091_prop_badgir_2x2", 10, 1),
            p("m091_prop_crenellation_2x1", 5, 2),
            # Guestroom gallery windows & projecting mashrabiya suites
            p("gl_win_arched", 5, 4),
            p("gl_win_arched", 7, 4),
            p("m091_win_mashrabiya_oriel_2x1", 1, 5),
            p("m091_win_mashrabiya_oriel_2x1", 10, 5),
            p("m091_win_mashrabiya_oriel_2x1", 5, 6),
            p("m091_awning_souq_stripe_2x1", 1, 7),
            p("gl_awning_teal_2x1", 5, 7),
            p("m091_awning_souq_stripe_2x1", 10, 7),
            # Triple ground-floor caravan portals
            p("gl_door_souq_2x1", 1, 8),
            p("m091_door_bazaar_portal_2x1", 5, 8),
            p("gl_win_arched", 8, 8),
            p("gl_door_souq_2x1", 10, 8),
        ],
    })

    # 17. Dates & Baklava Traditional Confectionery (7x7)
    buildings.append({
        "id": "m091_dates_sweets_baklava_house",
        "nameKo": "대추야자·바클라바 전통 과자점",
        "nameEn": "Dates & Baklava Traditional Confectionery",
        "category": "cafe",
        "style": "mena-sweets-house",
        "interior": "bakery",
        "width": 7,
        "height": 7,
        "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}],
        "tags": [
            "country:mena", "바클라바", "대추야자", "전통과자점", "디저트", "베이커리", "수크",
            "baklava", "dates", "sweets", "confectionery", "bakery", "souq", "cafe",
        ],
        "stamps": [
            *sloped_roof("gl_roof_teal", 0, 0, 7, 2),
            *wall_rows("gl_wall_civic_white", 0, 2, 4, 7, ground_row=False),
            *wall_rows("gl_wall_sandstone", 0, 4, 7, 7, ground_row=True),
            p("gl_win_arched", 1, 3),
            p("m091_win_mashrabiya_oriel_2x1", 2, 3),
            p("gl_win_arched", 5, 3),
            p("m091_awning_souq_stripe_2x1", 1, 5),
            p("gl_awning_teal_2x1", 4, 5),
            p("gl_door_souq_2x1", 1, 6),
            p("gl_win_shop_2x1", 4, 6),
        ],
    })

    # 18. Desert Alley Corner Chai Tea Stall (5x5)
    buildings.append({
        "id": "m091_desert_corner_kiosk_teabar",
        "nameKo": "사막 골목 모퉁이 차이 찻집",
        "nameEn": "Desert Alley Corner Chai Tea Stall",
        "category": "cafe",
        "style": "mena-alley-teabar",
        "interior": "tea_stall",
        "width": 5,
        "height": 5,
        "doorEvents": [{"x": 1, "y": 4, "w": 2, "h": 1}],
        "tags": [
            "country:mena", "차이찻집", "골목찻집", "모퉁이매점", "사막찻집", "수크",
            "chai", "tea-stall", "teahouse", "alley", "kiosk", "souq", "cafe",
        ],
        "stamps": [
            deck("gl_deck_sand", 0, 0, 5, 2),
            *wall_rows("gl_wall_sandstone", 0, 2, 5, 5, ground_row=True),
            p("m091_prop_crenellation_2x1", 1, 1),
            p("gl_win_mashrabiya", 3, 2),
            p("m091_awning_souq_stripe_2x1", 1, 3),
            p("m091_door_bazaar_portal_2x1", 1, 4),
            p("gl_win_arched", 3, 4),
        ],
    })

    # 19. Riyadh Contemporary Salmani Limestone Villa (11x8)
    buildings.append({
        "id": "m091_riyadh_modern_salmani_villa",
        "nameKo": "리야드 살마니 현대 석회 마슈라비야 빌라",
        "nameEn": "Riyadh Contemporary Salmani Limestone Villa",
        "category": "residential",
        "style": "mena-salmani-modern",
        "interior": "modern_villa",
        "width": 11,
        "height": 8,
        "doorEvents": [{"x": 4, "y": 7, "w": 2, "h": 1}],
        "tags": [
            "country:mena", "리야드", "살마니양식", "현대빌라", "석회빌라", "마슈라비야", "사우디",
            "riyadh", "salmani", "contemporary-villa", "limestone", "mashrabiya", "modern", "residential",
        ],
        "stamps": [
            # Left modernist crisp white upper cube (x=0..6, y=0..8)
            deck("gl_deck_conc", 0, 0, 6, 2),
            *wall_rows("gl_wall_civic_white", 0, 2, 5, 6, ground_row=False),
            *wall_rows("gl_wall_sandstone", 0, 5, 8, 6, ground_row=True),
            # Right Najdi sandstone courtyard terrace wing (x=6..11, y=1..8)
            deck("gl_deck_sand", 6, 1, 5, 2),
            *wall_rows("gl_wall_sandstone", 6, 3, 8, 5, ground_row=True),
            # Grounded solar panel array + skylight + Salmani crenellation cap
            p("gl_prop_solar_2x1", 1, 0),
            p("gl_prop_skylight_2x1", 3, 0),
            p("m091_prop_crenellation_2x1", 7, 2),
            # Contemporary ribbon glass paired with traditional carved mashrabiya screens
            p("gl_win_ribbon", 1, 3),
            p("gl_win_ribbon", 2, 3),
            p("m091_win_mashrabiya_oriel_2x1", 3, 3),
            p("m091_win_mashrabiya_oriel_2x1", 7, 4),
            p("gl_win_arched", 1, 5),
            p("gl_win_arched", 9, 5),
            p("gl_awning_teal_2x1", 7, 6),
            # Ground grand stone entrance + contemporary glazed parlor
            p("gl_win_shop_2x1", 1, 7),
            p("gl_door_civic_2x1", 4, 7),
            p("gl_win_shop_2x1", 7, 7),
        ],
    })

    # 20. Al-Fahidi Heritage Badgir Majlis Cultural Hall (12x10)
    buildings.append({
        "id": "m091_al_fahidi_heritage_majlis_hall",
        "nameKo": "알파히디 헤리티지 바드기르 마즐리스 회관",
        "nameEn": "Al-Fahidi Heritage Badgir Majlis Cultural Hall",
        "category": "civic",
        "style": "mena-heritage-majlis",
        "interior": "cultural_hall",
        "width": 12,
        "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 5, "y": 9, "w": 2, "h": 1},
            {"x": 9, "y": 9, "w": 2, "h": 1},
        ],
        "tags": [
            "country:mena", "알파히디", "헤리티지", "마즐리스회관", "바드기르", "바람탑", "문화회관", "돔",
            "al-fahidi", "heritage", "majlis-hall", "badgir", "windcatcher", "dome", "cultural-hall", "civic",
        ],
        "stamps": [
            # Tall central domed majlis pavilion (x=4..8, y=0..10)
            deck("gl_deck_sand", 4, 0, 4, 3),
            *wall_rows("gl_wall_sandstone", 4, 3, 10, 4, ground_row=True),
            # Twin symmetrical badgir windcatcher gallery wings (x=0..4 and x=8..12, y=1..10)
            deck("gl_deck_sand", 0, 1, 4, 3),
            *wall_rows("gl_wall_sandstone", 0, 4, 10, 4, ground_row=True),
            deck("gl_deck_sand", 8, 1, 4, 3),
            *wall_rows("gl_wall_sandstone", 8, 4, 10, 4, ground_row=True),
            # Grounded central sandstone dome + twin flanking badgir windcatcher towers
            p("m091_prop_sandstone_dome_2x2", 5, 0),
            p("m091_prop_badgir_2x2", 1, 1),
            p("m091_prop_badgir_2x2", 9, 1),
            p("m091_prop_crenellation_2x1", 5, 2),
            p("m091_prop_crenellation_2x1", 1, 3),
            p("m091_prop_crenellation_2x1", 9, 3),
            # Double-tier carved mashrabiya & arched civic galleries
            p("gl_win_arched", 5, 4),
            p("gl_win_arched", 6, 4),
            p("m091_win_mashrabiya_oriel_2x1", 1, 5),
            p("m091_win_mashrabiya_oriel_2x1", 9, 5),
            p("m091_win_mashrabiya_oriel_2x1", 5, 6),
            p("gl_win_arched", 1, 7),
            p("gl_win_arched", 2, 7),
            p("gl_win_arched", 9, 7),
            p("gl_win_arched", 10, 7),
            p("m091_awning_souq_stripe_2x1", 1, 8),
            p("m091_awning_souq_stripe_2x1", 5, 8),
            p("m091_awning_souq_stripe_2x1", 9, 8),
            # Triple ceremonial bazaar & souq portals
            p("gl_door_souq_2x1", 1, 9),
            p("m091_door_bazaar_portal_2x1", 5, 9),
            p("gl_door_souq_2x1", 9, 9),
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
