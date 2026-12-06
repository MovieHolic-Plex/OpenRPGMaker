"""Pack `m083_latam_laboca_ba` — 부에노스아이레스 라보카 컬러 골함석 주택·탱고 카페·파리야 20종 (Global Modern 2,000).

Generates 6 bespoke 16px modular architectural parts (`m083_*`) into:
  tiledata/modern-city/global2000/packs/m083_latam_laboca_ba/parts/
and compiles 20 distinct Buenos Aires La Boca Caminito multi-colored corrugated
conventillos, tango cafés, parrilla steakhouses, San Telmo antique shops, and
Parisian-Porteño Beaux-Arts corner commercial blocks via `build_modern_pack(...)` into:
  tiledata/modern-city/global2000/packs/m083_latam_laboca_ba/

Strict guarantees:
  - Locked `fable-city.json` palette (pv=0, av=0, #000000=0px, dark0Ratio<=0.32, pixelDiff=0)
  - Every bespoke part verified as a single 8-connected component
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

PACK_ID = "m083_latam_laboca_ba"
PACK_CODE = "m083"
REGION = "latam"
PACK_TITLE = "부에노스아이레스 라보카 컬러 골함석 주택·탱고 카페·파리야 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


def _assert_single_8conn(im: Image.Image, label: str) -> None:
    """Guarantee a bespoke part has exactly one 8-connected opaque component."""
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
    assert comps == 1, f"{label}: expected 1 8-connected component, got {comps}"


# ---------------------------------------------------------------------------
# 6 Bespoke Buenos Aires / La Boca Architectural Modular Parts (`m083_*`)
# ---------------------------------------------------------------------------

def make_m083_prop_caminito_corrugated_2x1() -> Image.Image:
    """32x16 Color-blocked Caminito corrugated zinc wall cladding panel (chapa acanalada)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_lo = rc("steel", 1)
    st_md = rc("steel", 3)
    st_hi = rc("steel", 5)
    wd_lo = rc("wood", 2)
    wd_md = rc("wood", 4)
    wd_hi = rc("cedar", 5)
    bl_lo, bl_md, bl_hi = rc("blue", 2), rc("blue", 3), rc("blue", 5)
    yl_lo, yl_md, yl_hi = rc("yellow", 2), rc("yellow", 4), rc("yellow", 5)
    rd_lo, rd_md, rd_hi = rc("red", 2), rc("red", 4), rc("red", 5)
    tl_lo, tl_md, tl_hi = rc("teal", 2), rc("teal", 4), rc("teal", 5)

    # Top timber flashing trim & shadow rail (y=1..3)
    _fill(im, 1, 1, 31, 3, wd_lo)
    _fill(im, 2, 1, 30, 2, wd_hi)
    _fill(im, 2, 2, 30, 3, wd_md)

    # Outer metal frame around patchwork corrugated sheets (x=1..31, y=3..14)
    _fill(im, 1, 3, 31, 14, st_lo)

    # 4 vertical color-blocked corrugated zinc panels: Boca blue, canary yellow, crimson red, teal
    panels = [
        (2, 10, bl_lo, bl_md, bl_hi),
        (10, 17, yl_lo, yl_md, yl_hi),
        (17, 24, rd_lo, rd_md, rd_hi),
        (24, 30, tl_lo, tl_md, tl_hi),
    ]
    for x0, x1, c_lo, c_md, c_hi in panels:
        for x in range(x0, x1):
            phase = (x - x0) % 3
            col = c_hi if phase == 0 else (c_md if phase == 1 else c_lo)
            _fill(im, x, 3, x + 1, 13, col)
            # Subtle top sunlit bevel & bottom shadow rib
            _set(im, x, 3, c_hi if phase != 2 else c_md)
            _set(im, x, 12, c_lo)
        # Riveted vertical seam strip between sheets
        _fill(im, x0, 3, x0 + 1, 13, st_md)
        _set(im, x0, 5, st_hi)
        _set(im, x0, 10, st_hi)

    # Horizontal galvanized rivet batten across mid-sheet (y=8)
    _fill(im, 2, 8, 30, 9, st_md)
    for rx in range(4, 29, 4):
        _set(im, rx, 8, st_hi)

    # Grounded lower timber & steel drip sill (y=13..15)
    _fill(im, 1, 13, 31, 15, wd_lo)
    _fill(im, 2, 13, 30, 14, wd_hi)
    _fill(im, 2, 14, 30, 15, st_lo)
    return im


def make_m083_crown_ba_cupola_2x2() -> Image.Image:
    """32x32 Beaux-Arts Buenos Aires corner cupola turret (cúpula porteña)."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    kw_out = rc("kawara", 1)
    kw_dk = rc("kawara", 2)
    kw_md = rc("kawara", 4)
    kw_hi = rc("kawara", 5)
    kw_top = rc("kawara", 6)
    st_out = rc("stone", 1)
    st_lo = rc("stone", 2)
    st_md = rc("stone", 4)
    cr_md = rc("cream", 4)
    cr_hi = rc("cream", 5)
    cr_top = rc("cream", 6)
    yl_lo = rc("yellow", 2)
    yl_md = rc("yellow", 3)
    yl_hi = rc("yellow", 5)
    gl_dk = rc("glass", 1)
    gl_md = rc("glass", 3)
    gl_hi = rc("glass", 5)

    # 1. Gilded Parisian-Porteño brass spire finial (y=0..5)
    _fill(im, 15, 0, 17, 5, yl_lo)
    _set(im, 15, 0, yl_hi)
    _set(im, 15, 1, yl_hi)
    _set(im, 16, 1, yl_md)
    _fill(im, 14, 3, 18, 5, yl_lo)
    _fill(im, 15, 3, 17, 4, yl_hi)

    # 2. Ribbed zinc/slate Beaux-Arts ogee cupola dome (y=5..16)
    dome_spans = [
        (5, 12, 20),
        (6, 10, 22),
        (7, 8, 24),
        (8, 7, 25),
        (9, 6, 26),
        (10, 5, 27),
        (11, 5, 27),
        (12, 4, 28),
        (13, 4, 28),
        (14, 4, 28),
        (15, 3, 29),
    ]
    for y, x0, x1 in dome_spans:
        _fill(im, x0, y, x1, y + 1, kw_out)
        for x in range(x0 + 1, x1 - 1):
            rib = (x - 16) % 4 == 0
            if x < 13:
                col = kw_top if rib else kw_hi
            elif x < 20:
                col = kw_hi if rib else kw_md
            else:
                col = kw_md if rib else kw_dk
            _set(im, x, y, col)

    # Sculpted circular oculus bull's-eye dormer window centered in dome (x=13..19, y=9..14)
    _fill(im, 13, 9, 19, 14, cr_top)
    _fill(im, 14, 10, 18, 13, gl_dk)
    _fill(im, 15, 10, 17, 13, gl_md)
    _set(im, 15, 11, gl_hi)
    _set(im, 16, 10, yl_hi)  # brass keystone glint

    # 3. Moulded sandstone cornice ring (y=16..18)
    _fill(im, 2, 16, 30, 18, st_out)
    _fill(im, 3, 16, 29, 17, cr_top)
    _fill(im, 3, 17, 29, 18, cr_md)

    # 4. Rusticated limestone drum with 3 arched gallery windows & fluted pilasters (y=18..27)
    _fill(im, 4, 18, 28, 27, st_out)
    _fill(im, 5, 18, 27, 27, cr_hi)
    _fill(im, 5, 18, 10, 27, cr_top)
    _fill(im, 22, 18, 27, 27, cr_md)

    # Three tall Porteño arched drum windows
    for wx in (7, 14, 21):
        _fill(im, wx, 19, wx + 4, 26, st_lo)
        _fill(im, wx + 1, 20, wx + 3, 25, gl_md)
        _set(im, wx + 1, 20, gl_dk)
        _set(im, wx + 2, 20, gl_dk)
        _set(im, wx + 1, 22, gl_hi)
        _set(im, wx + 2, 23, yl_hi)  # warm interior lamplight glint
        # Arched stone keystone
        _fill(im, wx + 1, 19, wx + 3, 20, cr_top)
    # Fluted stone pilasters between windows
    for px in (5, 12, 19, 25):
        _fill(im, px, 18, px + 2, 27, cr_top if px < 16 else cr_hi)
        _fill(im, px + 1, 18, px + 2, 27, st_md)

    # 5. Grounded balustrade plinth flush to bottom (y=27..32)
    _fill(im, 2, 27, 30, 32, st_out)
    _fill(im, 3, 27, 29, 28, cr_top)
    _fill(im, 3, 28, 29, 31, cr_hi)
    for bx in range(5, 28, 3):
        _fill(im, bx, 28, bx + 1, 31, st_lo)
    _fill(im, 3, 31, 29, 32, st_md)
    return im


def make_m083_win_tango_balcony_2x1() -> Image.Image:
    """32x16 Ornate wrought-iron balustrade Porteño tango balcony with French doors & geraniums."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("stone", 1)
    st_lo = rc("stone", 2)
    st_md = rc("stone", 4)
    cr_md = rc("cream", 4)
    cr_top = rc("cream", 6)
    wd_lo = rc("wood", 2)
    wd_md = rc("wood", 4)
    wd_hi = rc("cedar", 5)
    gl_dk = rc("glass", 2)
    gl_hi = rc("glass", 5)
    yl_md = rc("yellow", 4)
    yl_hi = rc("yellow", 5)
    or_md = rc("orange", 4)
    ir_lo = rc("steel", 1)
    ir_md = rc("steel", 3)
    ir_hi = rc("steel", 5)
    fg_lo = rc("foliage", 2)
    fg_hi = rc("foliage", 5)
    rd_hi = rc("red", 4)
    pk_hi = rc("pink", 4)

    # Cream molded cornice hood over twin French balcony doors (y=0..2)
    _fill(im, 2, 0, 30, 2, st_out)
    _fill(im, 3, 0, 29, 1, cr_top)
    _fill(im, 3, 1, 29, 2, cr_md)

    # Twin tall French doors with louvered shutters & warm tango-parlor glow (y=2..10)
    _fill(im, 3, 2, 29, 10, wd_lo)
    # Left & right open teal/cedar wooden shutters
    _fill(im, 4, 2, 7, 10, rc("teal", 2))
    _fill(im, 25, 2, 28, 10, rc("teal", 2))
    for sy in (3, 5, 7):
        _fill(im, 4, sy, 7, sy + 1, rc("teal", 4))
        _fill(im, 25, sy, 28, sy + 1, rc("teal", 4))

    # Central glazed double French doors (x=8..24)
    for dx0 in (8, 17):
        _fill(im, dx0, 2, dx0 + 7, 10, wd_md)
        _fill(im, dx0 + 1, 3, dx0 + 6, 9, gl_dk)
        # Warm golden tango-hall interior glow in panes
        _fill(im, dx0 + 1, 4, dx0 + 6, 9, or_md)
        _fill(im, dx0 + 2, 4, dx0 + 5, 7, yl_hi)
        # Slender wood French-door mullions + glass glint
        _fill(im, dx0 + 3, 3, dx0 + 4, 9, wd_hi)
        _fill(im, dx0 + 1, 6, dx0 + 6, 7, wd_hi)
        _set(im, dx0 + 1, 3, gl_hi)
    # Center timber stile between the two doors
    _fill(im, 15, 2, 17, 10, cr_top)
    _fill(im, 16, 2, 17, 10, st_md)

    # Projecting wrought-iron balustrade rail & decorative scroll lattice (x=1..31, y=8..13)
    _fill(im, 1, 8, 31, 9, ir_lo)
    _fill(im, 2, 8, 30, 9, ir_hi)
    _fill(im, 1, 9, 31, 13, ir_lo)
    for bx in range(2, 30, 2):
        _fill(im, bx, 9, bx + 1, 13, ir_md)
        if bx % 4 == 2 and bx + 1 < 30:
            _set(im, bx + 1, 10, yl_md)  # brass medallion scroll accent
            _set(im, bx + 1, 11, ir_hi)

    # Geranium & bougainvillea flower boxes perched on left & right rail ends
    for fx in (3, 24):
        _fill(im, fx, 7, fx + 5, 10, fg_lo)
        _set(im, fx + 1, 7, fg_hi)
        _set(im, fx + 3, 7, fg_hi)
        _set(im, fx + 2, 8, rd_hi)
        _set(im, fx + 4, 8, pk_hi)
        _set(im, fx + 1, 9, rd_hi)

    # Molded stone balcony slab & three carved corbel brackets (y=13..16)
    _fill(im, 1, 13, 31, 15, st_out)
    _fill(im, 2, 13, 30, 14, cr_top)
    _fill(im, 2, 14, 30, 15, st_md)
    for cx in (3, 15, 27):
        _fill(im, cx, 14, cx + 2, 16, st_lo)
        _set(im, cx, 15, cr_md)
    return im


def make_m083_chimney_parrilla_2x2() -> Image.Image:
    """32x32 Argentine parrilla steakhouse brick chimney stack & hooded grill vent."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    br_out = rc("brick", 1)
    br_lo = rc("brick", 2)
    br_md = rc("brick", 4)
    br_hi = rc("brick", 5)
    br_lt = rc("brick", 6)
    rt_lo = rc("rooftile", 2)
    rt_md = rc("rooftile", 4)
    rt_hi = rc("rooftile", 5)
    st_lo = rc("steel", 1)
    st_md = rc("steel", 3)
    st_hi = rc("steel", 5)
    cr_hi = rc("cream", 5)
    cr_top = rc("cream", 6)
    or_hi = rc("orange", 4)
    yl_hi = rc("yellow", 5)

    # 1. Terracotta & steel parrilla smoke-hood pitched cap (y=2..9)
    hood_rows = [
        (2, 10, 22),
        (3, 8, 24),
        (4, 6, 26),
        (5, 5, 27),
        (6, 5, 27),
    ]
    for y, x0, x1 in hood_rows:
        _fill(im, x0, y, x1, y + 1, br_out)
        for x in range(x0 + 1, x1 - 1):
            col = rt_hi if x < 14 else (rt_md if x < 21 else rt_lo)
            if y == 2 or y == 3:
                col = cr_top if x < 15 else rt_hi
            _set(im, x, y, col)

    # Open steel louver vent band with subtle warm grill glow (y=7..11)
    _fill(im, 7, 7, 25, 11, st_lo)
    _fill(im, 8, 7, 24, 8, st_hi)
    # 4 sturdy brick corner/mid piers supporting the hood
    for px in (7, 13, 18, 23):
        _fill(im, px, 7, px + 2, 11, br_md)
        _set(im, px, 7, br_hi)
    # Warm ember draft glow inside louvered opening
    for gx in (9, 15, 20):
        _fill(im, gx, 8, gx + 3, 10, or_hi)
        _set(im, gx + 1, 9, yl_hi)

    # 2. Stepped mortar cornice collar (y=11..13)
    _fill(im, 6, 11, 26, 13, br_out)
    _fill(im, 7, 11, 25, 12, cr_top)
    _fill(im, 7, 12, 25, 13, cr_hi)

    # 3. Main running-bond Argentine red-brick chimney shaft (x=7..25, y=13..26)
    _fill(im, 7, 13, 25, 26, br_out)
    for y in range(13, 26):
        row_idx = (y - 13) // 2
        is_mortar_h = (y - 13) % 2 == 1
        for x in range(8, 24):
            is_mortar_v = ((x + (row_idx % 2) * 3) % 6 == 0)
            if is_mortar_h and x % 4 == 0:
                col = cr_hi
            elif is_mortar_v:
                col = br_lo
            elif x < 13:
                col = br_lt if (x + y) % 5 == 0 else br_hi
            elif x < 19:
                col = br_md
            else:
                col = br_lo
            _set(im, x, y, col)

    # Twin iron reinforcement tension bands around chimney shaft (y=17, y=22)
    for by in (17, 22):
        _fill(im, 7, by, 25, by + 1, st_lo)
        _fill(im, 8, by, 24, by + 1, st_md)
        _set(im, 10, by, st_hi)
        _set(im, 21, by, st_hi)

    # 4. Grounded stepped brick & galvanized flashing roof saddle (y=26..32)
    _fill(im, 4, 26, 28, 32, br_out)
    _fill(im, 5, 26, 27, 27, st_hi)
    _fill(im, 5, 27, 27, 28, st_md)
    _fill(im, 5, 28, 27, 31, br_md)
    _fill(im, 5, 28, 13, 31, br_hi)
    for mx in (9, 15, 21):
        _fill(im, mx, 28, mx + 1, 31, br_lo)
    _fill(im, 4, 31, 28, 32, br_lo)
    return im


def make_m083_door_porteno_cafe_2x1() -> Image.Image:
    """32x16 Vintage Porteño Café Notable arched mahogany & stained-glass entrance."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    wd_out = rc("wood", 1)
    wd_lo = rc("wood", 2)
    wd_md = rc("wood", 4)
    cd_hi = rc("cedar", 5)
    cd_top = rc("cedar", 6)
    st_lo = rc("stone", 2)
    st_md = rc("stone", 4)
    cr_hi = rc("cream", 5)
    cr_top = rc("cream", 6)
    yl_md = rc("yellow", 3)
    yl_hi = rc("yellow", 5)
    or_md = rc("orange", 4)
    tl_md = rc("teal", 4)
    tl_hi = rc("teal", 5)
    rd_md = rc("red", 4)

    # Carved mahogany fascia cornice with brass Café Notable trim (y=0..3)
    _fill(im, 1, 0, 31, 3, wd_out)
    _fill(im, 2, 0, 30, 1, cd_top)
    _fill(im, 2, 1, 30, 2, wd_md)
    _fill(im, 6, 1, 26, 2, yl_hi)  # gleaming brass fascia line
    _fill(im, 2, 2, 30, 3, wd_lo)

    # Outer carved timber shopfront casing & flanking pilasters (y=3..14)
    _fill(im, 1, 3, 31, 14, wd_out)
    for px in (2, 27):
        _fill(im, px, 3, px + 3, 14, wd_md)
        _fill(im, px, 3, px + 1, 14, cd_hi)
        _set(im, px + 1, 4, yl_hi)  # brass sconce rosette
        _set(im, px + 1, 5, or_md)

    # Arched stained-glass fanlight transom (x=6..26, y=3..6)
    _fill(im, 5, 3, 27, 14, wd_out)
    _fill(im, 6, 3, 26, 6, wd_lo)
    _fill(im, 8, 3, 24, 6, tl_md)
    _fill(im, 11, 3, 21, 6, yl_hi)
    _fill(im, 14, 3, 18, 5, rd_md)
    _set(im, 9, 4, tl_hi)
    _set(im, 22, 4, tl_hi)
    # Transom wood arch bar
    _fill(im, 6, 6, 26, 7, cd_hi)

    # Twin glazed mahogany café doors glowing warm gold (x=6..26, y=7..14)
    for dx0 in (6, 17):
        _fill(im, dx0, 7, dx0 + 9, 14, wd_md)
        _fill(im, dx0 + 1, 7, dx0 + 8, 12, or_md)
        _fill(im, dx0 + 2, 8, dx0 + 7, 11, yl_hi)
        # Beveled glass cross mullion
        _fill(im, dx0 + 4, 7, dx0 + 5, 12, wd_md)
        _fill(im, dx0 + 1, 9, dx0 + 8, 10, cd_hi)
        # Carved lower timber kickplate
        _fill(im, dx0 + 1, 12, dx0 + 8, 14, wd_lo)
        _fill(im, dx0 + 2, 12, dx0 + 7, 13, cd_hi)

    # Center meeting stile & twin polished brass café push handles
    _fill(im, 15, 7, 17, 14, wd_out)
    _fill(im, 14, 10, 15, 12, yl_hi)
    _fill(im, 17, 10, 18, 12, yl_md)

    # Checkered Porteño marble threshold step flush on bottom row (y=14..16)
    _fill(im, 1, 14, 31, 16, st_lo)
    for tx in range(2, 30, 2):
        c_top = cr_top if (tx // 2) % 2 == 0 else st_md
        c_bot = cr_hi if (tx // 2) % 2 == 1 else st_lo
        _fill(im, tx, 14, tx + 2, 15, c_top)
        _fill(im, tx, 15, tx + 2, 16, c_bot)
    return im


def make_m083_prop_mansard_dormer_2x1() -> Image.Image:
    """32x16 Parisian-Porteño Beaux-Arts slate mansard roof dormer with arched twin windows."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    kw_out = rc("kawara", 1)
    kw_md = rc("kawara", 3)
    kw_hi = rc("kawara", 5)
    st_out = rc("stone", 1)
    st_lo = rc("stone", 2)
    st_md = rc("stone", 4)
    cr_md = rc("cream", 4)
    cr_hi = rc("cream", 5)
    cr_top = rc("cream", 6)
    gl_dk = rc("glass", 1)
    gl_md = rc("glass", 3)
    gl_hi = rc("glass", 5)
    yl_hi = rc("yellow", 5)

    # Ornate arched zinc & stone pediment caps over twin dormers (y=0..4)
    _fill(im, 3, 1, 29, 15, kw_out)
    _fill(im, 4, 2, 28, 14, kw_md)
    for cx in (9, 22):
        # Curved Beaux-Arts zinc gable crest
        _fill(im, cx - 3, 0, cx + 4, 2, st_out)
        _fill(im, cx - 2, 0, cx + 3, 1, cr_top)
        _fill(im, cx - 4, 2, cx + 5, 4, st_out)
        _fill(im, cx - 3, 2, cx + 4, 3, cr_top)
        _fill(im, cx - 3, 3, cx + 4, 4, cr_md)
        # Dormer stone cheek piers & arched window cavity
        _fill(im, cx - 4, 4, cx + 5, 13, st_out)
        _fill(im, cx - 3, 4, cx + 4, 13, cr_hi)
        _fill(im, cx - 2, 5, cx + 3, 12, gl_dk)
        _fill(im, cx - 2, 6, cx + 3, 11, gl_md)
        # Warm interior glint + slender white mullion
        _set(im, cx - 1, 7, gl_hi)
        _set(im, cx + 1, 9, yl_hi)
        _fill(im, cx, 5, cx + 1, 12, cr_top)
        _fill(im, cx - 2, 8, cx + 3, 9, cr_hi)

    # Ribbed slate mansard spandrel between twin dormers (x=14..18)
    for mx in range(14, 18):
        _fill(im, mx, 3, mx + 1, 13, kw_hi if mx % 2 == 0 else kw_md)

    # Grounded zinc flashing & stone cornice ledge along bottom (y=13..16)
    _fill(im, 2, 13, 30, 16, st_out)
    _fill(im, 3, 13, 29, 14, cr_top)
    _fill(im, 3, 14, 29, 15, st_md)
    _fill(im, 4, 15, 28, 16, st_lo)
    return im


def build_bespoke_parts() -> list[Path]:
    creators = {
        "m083_prop_caminito_corrugated_2x1": make_m083_prop_caminito_corrugated_2x1,
        "m083_crown_ba_cupola_2x2": make_m083_crown_ba_cupola_2x2,
        "m083_win_tango_balcony_2x1": make_m083_win_tango_balcony_2x1,
        "m083_chimney_parrilla_2x2": make_m083_chimney_parrilla_2x2,
        "m083_door_porteno_cafe_2x1": make_m083_door_porteno_cafe_2x1,
        "m083_prop_mansard_dormer_2x1": make_m083_prop_mansard_dormer_2x1,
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


BA_BASE_TAGS = [
    "region:latam",
    "country:ar",
    "argentina",
    "buenos-aires",
    "porteno",
    "아르헨티나",
    "부에노스아이레스",
    "포르테뇨",
]


# ---------------------------------------------------------------------------
# 20 Distinct Buenos Aires La Boca, San Telmo & Porteño Buildings
# ---------------------------------------------------------------------------

def build_specs() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. La Boca Caminito Tri-Color Corner Conventillo (10x8)
    buildings.append({
        "id": "m083_caminito_corner_conventillo",
        "nameKo": "라보카 카미니토 삼색 코너 콘벤티요",
        "nameEn": "La Boca Caminito Tri-Color Corner Conventillo",
        "category": "residential",
        "style": "ar-laboca-conventillo",
        "interior": "conventillo",
        "width": 10,
        "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 8, "y": 7, "w": 1, "h": 1},
        ],
        "tags": [
            *BA_BASE_TAGS,
            "라보카", "카미니토", "콘벤티요", "골함석주택", "원색주택", "탱고발코니",
            "la-boca", "caminito", "conventillo", "corrugated-zinc", "colorful-house", "residential",
        ],
        "stamps": [
            # Left tall canary-yellow prow volume with cobalt corrugated tin roof (x=0..4, y=0..8)
            *sloped_roof("la_roof_tin_blue", 0, 0, 4, 2),
            *wall_rows("la_wall_yellow", 0, 2, 5, 4, ground_row=False),
            *wall_rows("la_wall_pink", 0, 5, 8, 4, ground_row=True),
            # Center coral-pink corrugated volume with crimson tin roof (x=4..7, y=1..8)
            *sloped_roof("la_roof_tin_red", 4, 1, 3, 2),
            *wall_rows("la_wall_pink", 4, 3, 6, 3, ground_row=False),
            *wall_rows("la_wall_teal", 4, 6, 8, 3, ground_row=True),
            # Right stepped teal volume with cobalt tin roof (x=7..10, y=2..8)
            *sloped_roof("la_roof_tin_blue", 7, 2, 3, 2),
            *wall_rows("la_wall_teal", 7, 4, 6, 3, ground_row=False),
            *wall_rows("la_wall_yellow", 7, 6, 8, 3, ground_row=True),
            # Color-blocked corrugated zinc wall accents & bougainvillea
            p("m083_prop_caminito_corrugated_2x1", 1, 2),
            p("la_prop_bougainvillea_2x1", 4, 3),
            # Wrought-iron tango balconies & casements
            p("m083_win_tango_balcony_2x1", 1, 4),
            p("la_win_colonial_balc", 5, 4),
            p("la_win_casement_lit", 8, 5),
            p("la_awning_orange_2x1", 1, 6),
            p("la_awning_red_2x1", 4, 6),
            # Ground floor: cantina cafe entry + gallery window + house door
            p("la_door_cantina_2x1", 1, 7),
            p("la_win_shop_2x1", 4, 7),
            p("la_door_house_1x1", 8, 7),
        ],
    })

    # 2. La Boca Yellow & Blue Corrugated Conventillo (7x7)
    buildings.append({
        "id": "m083_boca_yellow_blue_tenement",
        "nameKo": "라보카 노랑·파랑 골함석 콘벤티요 주택",
        "nameEn": "La Boca Yellow & Blue Corrugated Conventillo",
        "category": "residential",
        "style": "ar-laboca-conventillo",
        "interior": "conventillo",
        "width": 7,
        "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 2, "h": 1},
            {"x": 5, "y": 6, "w": 1, "h": 1},
        ],
        "tags": [
            *BA_BASE_TAGS,
            "라보카", "골함석", "콘벤티요", "노랑주택", "파랑지붕", "공동주택",
            "la-boca", "conventillo", "corrugated", "tenement", "yellow-blue", "residential",
        ],
        "stamps": [
            *sloped_roof("la_roof_tin_blue", 0, 0, 7, 2),
            *wall_rows("la_wall_yellow", 0, 2, 5, 7, ground_row=False),
            *wall_rows("la_wall_teal", 0, 5, 7, 7, ground_row=True),
            p("m083_prop_caminito_corrugated_2x1", 1, 2),
            p("m083_prop_caminito_corrugated_2x1", 4, 2),
            p("m083_win_tango_balcony_2x1", 1, 3),
            p("la_win_colonial_balc", 4, 3),
            p("la_win_casement_lit", 5, 3),
            p("la_awning_teal_2x1", 1, 5),
            p("la_sign_vert_1x2", 3, 4),
            p("la_door_shutter_2x1", 1, 6),
            p("la_door_house_1x1", 5, 6),
        ],
    })

    # 3. Caminito Painter's Atelier & Corrugated Gallery (8x7)
    buildings.append({
        "id": "m083_caminito_gallery_atelier",
        "nameKo": "카미니토 화가 아틀리에·골함석 갤러리",
        "nameEn": "Caminito Painter's Atelier & Corrugated Gallery",
        "category": "commercial",
        "style": "ar-laboca-atelier",
        "interior": "art_gallery",
        "width": 8,
        "height": 7,
        "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}],
        "tags": [
            *BA_BASE_TAGS,
            "카미니토", "라보카", "갤러리", "아틀리에", "화실", "골함석상가",
            "caminito", "la-boca", "atelier", "art-gallery", "shop", "commercial",
        ],
        "stamps": [
            *sloped_roof("la_roof_tin_red", 0, 0, 8, 2),
            *wall_rows("la_wall_teal", 0, 2, 5, 8, ground_row=False),
            *wall_rows("la_wall_pink", 0, 5, 7, 8, ground_row=True),
            p("m083_prop_caminito_corrugated_2x1", 3, 2),
            p("la_win_arched", 1, 3),
            p("m083_win_tango_balcony_2x1", 3, 3),
            p("la_win_arched", 6, 3),
            p("la_sign_cantina_2x1", 3, 4),
            p("la_awning_orange_2x1", 1, 5),
            p("la_awning_teal_2x1", 4, 5),
            p("m083_door_porteno_cafe_2x1", 1, 6),
            p("la_win_shop_2x1", 4, 6),
            p("la_win_casement_lit", 6, 6),
        ],
    })

    # 4. Riachuelo Dockside Two-Story Corrugated Conventillo (9x8)
    buildings.append({
        "id": "m083_riachuelo_dock_conventillo",
        "nameKo": "리아추엘로 항구 2층 골함석 공동주택",
        "nameEn": "Riachuelo Dockside Two-Story Corrugated Conventillo",
        "category": "residential",
        "style": "ar-laboca-dockside",
        "interior": "conventillo",
        "width": 9,
        "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 1, "h": 1},
            {"x": 6, "y": 7, "w": 2, "h": 1},
        ],
        "tags": [
            *BA_BASE_TAGS,
            "리아추엘로", "항구주택", "라보카", "콘벤티요", "골함석", "벽돌기단",
            "riachuelo", "dockside", "la-boca", "conventillo", "corrugated", "residential",
        ],
        "stamps": [
            # Left flat concrete azotea terrace with water tank (x=0..4, y=1..8)
            deck("la_deck_conc", 0, 1, 4, 2),
            *wall_rows("la_wall_pink", 0, 3, 6, 4, ground_row=False),
            *wall_rows("la_wall_brick", 0, 6, 8, 4, ground_row=True),
            # Right taller corrugated red-tin zinc block (x=4..9, y=0..8)
            *sloped_roof("la_roof_tin_red", 4, 0, 5, 2),
            *wall_rows("la_wall_yellow", 4, 2, 6, 5, ground_row=False),
            *wall_rows("la_wall_brick", 4, 6, 8, 5, ground_row=True),
            # Grounded rooftop tinaco & antenna on solid deck cells
            p("la_prop_tinaco_1x1", 1, 1),
            p("la_prop_antenna", 2, 1),
            # Corrugated color-block accent + iron balconies
            p("m083_prop_caminito_corrugated_2x1", 5, 2),
            p("m083_win_tango_balcony_2x1", 1, 4),
            p("m083_win_tango_balcony_2x1", 5, 4),
            p("la_win_casement_lit", 7, 4),
            p("la_prop_bougainvillea_2x1", 1, 6),
            p("la_awning_red_2x1", 6, 6),
            # Ground-floor entrances & warehouse/shopfront window
            p("la_door_house_1x1", 1, 7),
            p("la_win_casement", 3, 7),
            p("la_win_casement_lit", 4, 7),
            p("la_door_shutter_2x1", 6, 7),
        ],
    })

    # 5. Caminito Narrow Alley Color-Blocked Rowhouse (5x6)
    buildings.append({
        "id": "m083_caminito_narrow_rowhouse",
        "nameKo": "카미니토 좁은 골목 원색 골함석 주택",
        "nameEn": "Caminito Narrow Alley Color-Blocked Rowhouse",
        "category": "residential",
        "style": "ar-laboca-rowhouse",
        "interior": "rowhouse",
        "width": 5,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 1, "h": 1}],
        "tags": [
            *BA_BASE_TAGS,
            "카미니토", "골목주택", "라보카", "골함석", "소형주택",
            "caminito", "rowhouse", "alley-house", "la-boca", "corrugated", "residential",
        ],
        "stamps": [
            *sloped_roof("la_roof_tin_red", 0, 0, 5, 2),
            *wall_rows("la_wall_yellow", 0, 2, 4, 5, ground_row=False),
            *wall_rows("la_wall_teal", 0, 4, 6, 5, ground_row=True),
            p("m083_prop_caminito_corrugated_2x1", 1, 2),
            p("m083_win_tango_balcony_2x1", 1, 3),
            p("la_awning_orange_2x1", 2, 4),
            p("la_door_house_1x1", 1, 5),
            p("la_win_casement_lit", 3, 5),
        ],
    })

    # 6. La Boca Courtyard Conventillo Boarding House (11x8)
    buildings.append({
        "id": "m083_boca_courtyard_boardinghouse",
        "nameKo": "라보카 중정형 대가족 콘벤티요 하숙집",
        "nameEn": "La Boca Courtyard Conventillo Boarding House",
        "category": "residential",
        "style": "ar-laboca-conventillo",
        "interior": "boarding_house",
        "width": 11,
        "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 1, "h": 1},
            {"x": 4, "y": 7, "w": 2, "h": 1},
            {"x": 8, "y": 7, "w": 2, "h": 1},
        ],
        "tags": [
            *BA_BASE_TAGS,
            "라보카", "콘벤티요", "하숙집", "중정주택", "골함석", "다세대주택",
            "la-boca", "conventillo", "boarding-house", "courtyard", "tenement", "residential",
        ],
        "stamps": [
            # Left tall pink corrugated wing (x=0..4, y=0..8)
            *sloped_roof("la_roof_tin_blue", 0, 0, 4, 2),
            *wall_rows("la_wall_pink", 0, 2, 6, 4, ground_row=False),
            *wall_rows("la_wall_brick", 0, 6, 8, 4, ground_row=True),
            # Center recessed teal roof-terrace courtyard wing (x=4..7, y=2..8)
            deck("la_deck_terra", 4, 2, 3, 2),
            *wall_rows("la_wall_teal", 4, 4, 8, 3, ground_row=True),
            # Right tall canary-yellow wing with red tin roof (x=7..11, y=1..8)
            *sloped_roof("la_roof_tin_red", 7, 1, 4, 2),
            *wall_rows("la_wall_yellow", 7, 3, 6, 4, ground_row=False),
            *wall_rows("la_wall_pink", 7, 6, 8, 4, ground_row=True),
            # Grounded courtyard terrace props
            p("la_prop_tinaco_1x1", 5, 2),
            # Facade accents & balconies
            p("m083_prop_caminito_corrugated_2x1", 1, 2),
            p("m083_prop_caminito_corrugated_2x1", 8, 3),
            p("m083_win_tango_balcony_2x1", 1, 4),
            p("la_win_colonial_balc", 5, 5),
            p("m083_win_tango_balcony_2x1", 8, 5),
            p("la_prop_bougainvillea_2x1", 4, 4),
            p("la_awning_orange_2x1", 8, 6),
            # Three ground entrances
            p("la_door_house_1x1", 1, 7),
            p("la_win_casement_lit", 2, 7),
            p("la_door_colonial_2x1", 4, 7),
            p("la_door_cantina_2x1", 8, 7),
        ],
    })

    # 7. La Boca Caminito Tango Café (8x7)
    buildings.append({
        "id": "m083_caminito_tango_cafe",
        "nameKo": "라보카 카미니토 탱고 카페",
        "nameEn": "La Boca Caminito Tango Café",
        "category": "cafe",
        "style": "ar-tango-cafe",
        "interior": "tango_cafe",
        "width": 8,
        "height": 7,
        "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}],
        "tags": [
            *BA_BASE_TAGS,
            "탱고카페", "카미니토", "라보카", "카페", "공연카페", "발코니",
            "tango-cafe", "caminito", "la-boca", "cafe", "tango", "music-cafe",
        ],
        "stamps": [
            *sloped_roof("la_roof_tin_red", 0, 0, 8, 2),
            *wall_rows("la_wall_pink", 0, 2, 5, 8, ground_row=False),
            *wall_rows("la_wall_brick", 0, 5, 7, 8, ground_row=True),
            p("m083_prop_caminito_corrugated_2x1", 1, 2),
            p("la_sign_cantina_2x1", 4, 2),
            p("m083_win_tango_balcony_2x1", 1, 3),
            p("m083_win_tango_balcony_2x1", 4, 3),
            p("la_sign_vert_1x2", 6, 3),
            p("la_awning_red_2x1", 1, 5),
            p("la_awning_orange_2x1", 4, 5),
            p("m083_door_porteno_cafe_2x1", 1, 6),
            p("la_win_shop_2x1", 4, 6),
            p("la_win_arched", 6, 6),
        ],
    })

    # 8. Buenos Aires Corner Café Notable (10x8)
    buildings.append({
        "id": "m083_cafe_notable_esquina",
        "nameKo": "부에노스아이레스 코너 카페 노타블레",
        "nameEn": "Buenos Aires Corner Café Notable",
        "category": "cafe",
        "style": "ar-porteno-cafe-notable",
        "interior": "historic_cafe",
        "width": 10,
        "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 6, "y": 7, "w": 2, "h": 1},
        ],
        "tags": [
            *BA_BASE_TAGS,
            "카페노타블레", "역사카페", "코너카페", "큐폴라", "탱고카페", "포르테뇨카페",
            "cafe-notable", "historic-cafe", "corner-cafe", "cupola", "beaux-arts", "cafe",
        ],
        "stamps": [
            # Left Beaux-Arts corner cupola pavilion (x=0..4, y=0..8)
            deck("la_deck_terra", 0, 0, 4, 2),
            *wall_rows("gl_wall_sandstone", 0, 2, 8, 4, ground_row=True),
            # Right Porteño café dining wing with slate/steel mansard (x=4..10, y=1..8)
            *sloped_roof("gl_roof_steel", 4, 1, 6, 2),
            *wall_rows("gl_wall_sandstone", 4, 3, 6, 6, ground_row=False),
            *wall_rows("la_wall_brick", 4, 6, 8, 6, ground_row=True),
            # Grounded Beaux-Arts corner cupola & mansard dormer on solid roof cells
            p("m083_crown_ba_cupola_2x2", 1, 0),
            p("m083_prop_mansard_dormer_2x1", 6, 1),
            # Upper arched gallery windows & tango balconies
            p("la_win_arched", 1, 3),
            p("la_win_arched", 2, 3),
            p("m083_win_tango_balcony_2x1", 5, 4),
            p("m083_win_tango_balcony_2x1", 7, 4),
            p("m083_win_tango_balcony_2x1", 1, 5),
            p("la_awning_red_2x1", 1, 6),
            p("la_awning_teal_2x1", 6, 6),
            # Ground floor Café Notable twin mahogany portals & display windows
            p("m083_door_porteno_cafe_2x1", 1, 7),
            p("la_win_shop_2x1", 4, 7),
            p("m083_door_porteno_cafe_2x1", 6, 7),
            p("la_win_casement_lit", 8, 7),
        ],
    })

    # 9. San Telmo Milonga Tango Dance Salon (10x9)
    buildings.append({
        "id": "m083_milonga_dance_salon",
        "nameKo": "산텔모 밀롱가 탱고 무도회장",
        "nameEn": "San Telmo Milonga Tango Dance Salon",
        "category": "entertainment",
        "style": "ar-santelmo-milonga",
        "interior": "milonga_hall",
        "width": 10,
        "height": 9,
        "doorEvents": [
            {"x": 1, "y": 8, "w": 2, "h": 1},
            {"x": 4, "y": 8, "w": 2, "h": 1},
        ],
        "tags": [
            *BA_BASE_TAGS,
            "밀롱가", "탱고홀", "무도회장", "산텔모", "문화회관", "탱고발코니",
            "milonga", "tango-salon", "dance-hall", "san-telmo", "entertainment", "cultural",
        ],
        "stamps": [
            # Grand steep French-Porteño slate mansard roof (y=0..3)
            *sloped_roof("gl_roof_steel", 0, 0, 10, 3),
            *wall_rows("gl_wall_sandstone", 0, 3, 6, 10, ground_row=False),
            *wall_rows("la_wall_brick", 0, 6, 9, 10, ground_row=True),
            # Twin mansard dormers grounded on solid roof slope rows
            p("m083_prop_mansard_dormer_2x1", 2, 1),
            p("m083_prop_mansard_dormer_2x1", 6, 1),
            # Ballroom level arched windows & triple wrought-iron tango balconies
            *[p("la_win_arched", x, 3) for x in (1, 3, 6, 8)],
            p("la_sign_cantina_2x1", 4, 3),
            p("m083_win_tango_balcony_2x1", 1, 5),
            p("m083_win_tango_balcony_2x1", 4, 5),
            p("m083_win_tango_balcony_2x1", 7, 5),
            p("la_awning_red_2x1", 1, 7),
            p("la_awning_red_2x1", 4, 7),
            p("la_awning_orange_2x1", 7, 7),
            # Ground-floor grand colonial + Café Notable entrances & box-office window
            p("m083_door_porteno_cafe_2x1", 1, 8),
            p("la_door_colonial_2x1", 4, 8),
            p("la_win_shop_2x1", 7, 8),
        ],
    })

    # 10. Porteño Bandoneon Corner Bar (6x6)
    buildings.append({
        "id": "m083_porteno_bandoneon_bar",
        "nameKo": "포르테뇨 반도네온 코너 바",
        "nameEn": "Porteño Bandoneon Corner Bar",
        "category": "cafe",
        "style": "ar-porteno-bar",
        "interior": "tango_bar",
        "width": 6,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
        "tags": [
            *BA_BASE_TAGS,
            "반도네온", "탱고바", "코너바", "포르테뇨", "선술집", "산텔모",
            "bandoneon", "tango-bar", "corner-bar", "san-telmo", "bar", "cafe",
        ],
        "stamps": [
            *sloped_roof("la_roof_terra", 0, 0, 6, 2),
            *wall_rows("la_wall_teal", 0, 2, 4, 6, ground_row=False),
            *wall_rows("la_wall_brick", 0, 4, 6, 6, ground_row=True),
            p("m083_win_tango_balcony_2x1", 1, 2),
            p("la_win_casement_lit", 4, 2),
            p("la_sign_vert_1x2", 4, 3),
            p("la_awning_red_2x1", 1, 4),
            p("m083_door_porteno_cafe_2x1", 1, 5),
            p("la_win_casement_lit", 3, 5),
        ],
    })

    # 11. La Boca Brick-Chimney Parrilla Steakhouse (9x7)
    buildings.append({
        "id": "m083_la_boca_parrilla_grill",
        "nameKo": "라보카 벽돌 굴뚝 파리야 스테이크하우스",
        "nameEn": "La Boca Brick-Chimney Parrilla Steakhouse",
        "category": "restaurant",
        "style": "ar-parrilla-steakhouse",
        "interior": "parrilla",
        "width": 9,
        "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 2, "h": 1},
            {"x": 6, "y": 6, "w": 2, "h": 1},
        ],
        "tags": [
            *BA_BASE_TAGS,
            "파리야", "아사도", "스테이크하우스", "벽돌굴뚝", "라보카식당", "그릴식당",
            "parrilla", "asado", "steakhouse", "brick-chimney", "la-boca", "restaurant",
        ],
        "stamps": [
            # Left flat grill-kitchen deck holding brick parrilla chimney (x=0..4, y=0..7)
            deck("la_deck_conc", 0, 0, 4, 2),
            *wall_rows("la_wall_brick", 0, 2, 7, 4, ground_row=True),
            # Right terracotta-roofed dining room wing (x=4..9, y=1..7)
            *sloped_roof("la_roof_terra", 4, 1, 5, 2),
            *wall_rows("la_wall_yellow", 4, 3, 5, 5, ground_row=False),
            *wall_rows("la_wall_brick", 4, 5, 7, 5, ground_row=True),
            # Grounded brick parrilla grill chimney on solid deck cells
            p("m083_chimney_parrilla_2x2", 1, 0),
            # Corrugated color-block accent + cantina grill sign
            p("m083_prop_caminito_corrugated_2x1", 5, 3),
            p("la_sign_cantina_2x1", 1, 3),
            p("la_win_arched", 1, 4),
            p("la_win_arched", 2, 4),
            p("m083_win_tango_balcony_2x1", 5, 4),
            p("la_awning_orange_2x1", 1, 5),
            p("la_awning_red_2x1", 6, 5),
            # Ground floor entrances & dining window
            p("la_door_cantina_2x1", 1, 6),
            p("la_win_shop_2x1", 4, 6),
            p("m083_door_porteno_cafe_2x1", 6, 6),
        ],
    })

    # 12. San Telmo Asado Bodegón Tavern (8x7)
    buildings.append({
        "id": "m083_san_telmo_asado_bodegon",
        "nameKo": "산텔모 아사도 보데곤 전통 식당",
        "nameEn": "San Telmo Asado Bodegón Tavern",
        "category": "restaurant",
        "style": "ar-santelmo-bodegon",
        "interior": "bodegon",
        "width": 8,
        "height": 7,
        "doorEvents": [{"x": 3, "y": 6, "w": 2, "h": 1}],
        "tags": [
            *BA_BASE_TAGS,
            "보데곤", "아사도", "파리야", "산텔모", "전통식당", "와인식당",
            "bodegon", "asado", "parrilla", "san-telmo", "tavern", "restaurant",
        ],
        "stamps": [
            deck("la_deck_terra", 0, 0, 8, 2),
            *wall_rows("la_wall_pink", 0, 2, 5, 8, ground_row=False),
            *wall_rows("la_wall_brick", 0, 5, 7, 8, ground_row=True),
            # Grounded parrilla brick chimney & rooftop water tank
            p("m083_chimney_parrilla_2x2", 5, 0),
            p("la_prop_tinaco_1x1", 1, 0),
            p("la_prop_bougainvillea_2x1", 1, 2),
            p("la_win_colonial_balc", 1, 3),
            p("la_sign_cantina_2x1", 3, 3),
            p("la_win_colonial_balc", 5, 3),
            p("la_win_colonial_balc", 6, 3),
            p("la_awning_red_2x1", 3, 5),
            p("la_win_shop_2x1", 1, 6),
            p("la_door_cantina_2x1", 3, 6),
            p("la_win_shop_2x1", 5, 6),
        ],
    })

    # 13. Costanera Riverside Grand Parrilla Pavilion (12x7)
    buildings.append({
        "id": "m083_costanera_parrilla_pavilion",
        "nameKo": "코스타네라 강변 대형 파리야 그릴관",
        "nameEn": "Costanera Riverside Grand Parrilla Pavilion",
        "category": "restaurant",
        "style": "ar-parrilla-pavilion",
        "interior": "parrilla_hall",
        "width": 12,
        "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 2, "h": 1},
            {"x": 9, "y": 6, "w": 2, "h": 1},
        ],
        "tags": [
            *BA_BASE_TAGS,
            "코스타네라", "파리야", "대형그릴관", "스테이크하우스", "아사도", "강변식당",
            "costanera", "parrilla", "steakhouse", "asado", "pavilion", "restaurant",
        ],
        "stamps": [
            # Central 4-wide brick wood-fire hearth core with centered parrilla chimney (x=4..8, y=0..7)
            deck("la_deck_conc", 4, 0, 4, 2),
            *wall_rows("la_wall_brick", 4, 2, 7, 4, ground_row=True),
            # Flanking terracotta-roofed dining wings (x=0..4 and x=8..12, y=1..7)
            *sloped_roof("la_roof_terra", 0, 1, 4, 2),
            *wall_rows("gl_wall_sandstone", 0, 3, 5, 4, ground_row=False),
            *wall_rows("la_wall_brick", 0, 5, 7, 4, ground_row=True),
            *sloped_roof("la_roof_terra", 8, 1, 4, 2),
            *wall_rows("gl_wall_sandstone", 8, 3, 5, 4, ground_row=False),
            *wall_rows("la_wall_brick", 8, 5, 7, 4, ground_row=True),
            # Grounded signature brick parrilla chimney dead-center on hearth deck
            p("m083_chimney_parrilla_2x2", 5, 0),
            # Facade dining windows, grill sign & striped awnings
            p("la_win_arched", 1, 3),
            p("la_win_arched", 2, 3),
            p("la_sign_cantina_2x1", 5, 3),
            p("la_win_arched", 9, 3),
            p("la_win_arched", 10, 3),
            p("la_awning_red_2x1", 1, 5),
            p("la_awning_orange_2x1", 5, 5),
            p("la_awning_red_2x1", 9, 5),
            # Twin steakhouse portals & central open-grill showcase window
            p("m083_door_porteno_cafe_2x1", 1, 6),
            p("la_win_shop_2x1", 5, 6),
            p("la_door_cantina_2x1", 9, 6),
        ],
    })

    # 14. Corner Empanada & Parrilla Rotisería (6x5)
    buildings.append({
        "id": "m083_empanada_corner_rotiseria",
        "nameKo": "골목 엠파나다·파리야 코너 로티세리아",
        "nameEn": "Corner Empanada & Parrilla Rotisería",
        "category": "restaurant",
        "style": "ar-barrio-rotiseria",
        "interior": "rotiseria",
        "width": 6,
        "height": 5,
        "doorEvents": [{"x": 1, "y": 4, "w": 2, "h": 1}],
        "tags": [
            *BA_BASE_TAGS,
            "엠파나다", "로티세리아", "파리야", "동네식당", "코너매점",
            "empanada", "rotiseria", "parrilla", "takeaway", "barrio", "restaurant",
        ],
        "stamps": [
            deck("la_deck_terra", 0, 0, 6, 2),
            *wall_rows("la_wall_yellow", 0, 2, 5, 6, ground_row=True),
            p("m083_chimney_parrilla_2x2", 3, 0),
            p("la_sign_cantina_2x1", 1, 2),
            p("la_awning_teal_2x1", 1, 3),
            p("la_awning_orange_2x1", 3, 3),
            p("la_door_shutter_2x1", 1, 4),
            p("la_win_shop_2x1", 3, 4),
        ],
    })

    # 15. San Telmo Antique Shop & Iron-Balcony Arcade (9x8)
    buildings.append({
        "id": "m083_san_telmo_antique_gallery",
        "nameKo": "산텔모 골동품 상점·철제 발코니 상가",
        "nameEn": "San Telmo Antique Shop & Iron-Balcony Arcade",
        "category": "commercial",
        "style": "ar-santelmo-colonial",
        "interior": "antique_shop",
        "width": 9,
        "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 6, "y": 7, "w": 2, "h": 1},
        ],
        "tags": [
            *BA_BASE_TAGS,
            "산텔모", "골동품점", "앤티크상가", "식민지양식", "철제발코니",
            "san-telmo", "antique-shop", "antiques", "colonial", "iron-balcony", "commercial",
        ],
        "stamps": [
            deck("la_deck_terra", 0, 0, 9, 2),
            *wall_rows("gl_wall_sandstone", 0, 2, 6, 9, ground_row=False),
            *wall_rows("la_wall_brick", 0, 6, 8, 9, ground_row=True),
            # Grounded colonial bell gable crest & solar/skylight on deck
            p("la_prop_bellgable_2x2", 3, 0),
            p("gl_prop_skylight_2x1", 6, 0),
            # Twin ornate tango balconies + arched colonial windows
            p("la_win_arched", 1, 3),
            p("la_win_arched", 4, 3),
            p("la_win_arched", 7, 3),
            p("m083_win_tango_balcony_2x1", 1, 5),
            p("la_prop_bougainvillea_2x1", 3, 5),
            p("m083_win_tango_balcony_2x1", 6, 5),
            p("la_awning_teal_2x1", 1, 6),
            p("la_awning_orange_2x1", 6, 6),
            # Ground-floor carved colonial portón + antique vitrine + Porteño café door
            p("la_door_colonial_2x1", 1, 7),
            p("la_win_shop_2x1", 3, 7),
            p("m083_door_porteno_cafe_2x1", 6, 7),
        ],
    })

    # 16. Calle Defensa Antique Bazaar House (10x8)
    buildings.append({
        "id": "m083_defensa_antique_bazaar",
        "nameKo": "데펜사 거리 골동품 시장 상가",
        "nameEn": "Calle Defensa Antique Bazaar House",
        "category": "commercial",
        "style": "ar-santelmo-bazaar",
        "interior": "antique_bazaar",
        "width": 10,
        "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 6, "y": 7, "w": 2, "h": 1},
        ],
        "tags": [
            *BA_BASE_TAGS,
            "데펜사거리", "산텔모", "골동품시장", "앤티크", "망사르드", "아케이드",
            "calle-defensa", "san-telmo", "antique-bazaar", "market", "mansard", "commercial",
        ],
        "stamps": [
            # Left French-eclectic mansard sandstone block (x=0..5, y=0..8)
            *sloped_roof("gl_roof_steel", 0, 0, 5, 2),
            *wall_rows("gl_wall_sandstone", 0, 2, 8, 5, ground_row=True),
            # Right pastel-pink San Telmo colonial house wing (x=5..10, y=1..8)
            deck("la_deck_terra", 5, 1, 5, 2),
            *wall_rows("la_wall_pink", 5, 3, 8, 5, ground_row=True),
            # Grounded mansard dormer on left slate roof & bougainvillea on right facade
            p("m083_prop_mansard_dormer_2x1", 1, 0),
            p("la_prop_tinaco_1x1", 8, 1),
            # Upper balconies & windows
            p("m083_win_tango_balcony_2x1", 1, 3),
            p("la_win_arched", 3, 3),
            p("m083_win_tango_balcony_2x1", 6, 4),
            p("la_win_colonial_balc", 8, 4),
            p("la_win_casement_lit", 1, 5),
            p("la_win_casement_lit", 3, 5),
            p("la_prop_bougainvillea_2x1", 6, 5),
            p("la_awning_orange_2x1", 1, 6),
            p("la_awning_red_2x1", 6, 6),
            # Ground floor entrances & showcase vitrines
            p("la_door_colonial_2x1", 1, 7),
            p("la_win_shop_2x1", 3, 7),
            p("m083_door_porteno_cafe_2x1", 6, 7),
            p("la_win_casement_lit", 8, 7),
        ],
    })

    # 17. San Telmo Vintage Book & Tango Vinyl Shop (7x7)
    buildings.append({
        "id": "m083_san_telmo_book_vinyl_shop",
        "nameKo": "산텔모 고서점·탱고 레코드 상점",
        "nameEn": "San Telmo Vintage Book & Tango Vinyl Shop",
        "category": "commercial",
        "style": "ar-santelmo-shop",
        "interior": "book_vinyl_shop",
        "width": 7,
        "height": 7,
        "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}],
        "tags": [
            *BA_BASE_TAGS,
            "산텔모", "고서점", "레코드점", "탱고음반", "빈티지상점", "책방",
            "san-telmo", "bookshop", "vinyl-shop", "tango-records", "vintage", "commercial",
        ],
        "stamps": [
            *sloped_roof("la_roof_terra", 0, 0, 7, 2),
            *wall_rows("la_wall_teal", 0, 2, 5, 7, ground_row=False),
            *wall_rows("gl_wall_sandstone", 0, 5, 7, 7, ground_row=True),
            p("la_win_arched", 1, 2),
            p("m083_win_tango_balcony_2x1", 3, 3),
            p("la_win_casement_lit", 1, 4),
            p("la_sign_vert_1x2", 5, 3),
            p("la_awning_teal_2x1", 1, 5),
            p("la_awning_red_2x1", 4, 5),
            p("m083_door_porteno_cafe_2x1", 1, 6),
            p("la_win_shop_2x1", 4, 6),
        ],
    })

    # 18. Porteño Beaux-Arts Corner Cupola Commercial Block (12x10)
    buildings.append({
        "id": "m083_porteno_beauxarts_cupola_block",
        "nameKo": "부에노스아이레스 보자르 코너 큐폴라 상업빌딩",
        "nameEn": "Porteño Beaux-Arts Corner Cupola Commercial Block",
        "category": "commercial",
        "style": "ar-porteno-beauxarts",
        "interior": "commercial_block",
        "width": 12,
        "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 5, "y": 9, "w": 2, "h": 1},
            {"x": 9, "y": 9, "w": 2, "h": 1},
        ],
        "tags": [
            *BA_BASE_TAGS,
            "보자르", "파리지앵", "큐폴라", "망사르드", "코너빌딩", "상업빌딩",
            "beaux-arts", "parisian-porteno", "cupola", "mansard", "corner-block", "commercial",
        ],
        "stamps": [
            # Tall central 4-wide Beaux-Arts cupola tower (x=4..8, y=0..10)
            deck("la_deck_modern", 4, 0, 4, 2),
            *wall_rows("gl_wall_civic_white", 4, 2, 7, 4, ground_row=False),
            *wall_rows("gl_wall_sandstone", 4, 7, 10, 4, ground_row=True),
            # Balanced 4-wide Parisian slate-mansard commercial wings (x=0..4 and x=8..12, y=2..10)
            *sloped_roof("gl_roof_steel", 0, 2, 4, 2),
            *wall_rows("gl_wall_sandstone", 0, 4, 10, 4, ground_row=True),
            *sloped_roof("gl_roof_steel", 8, 2, 4, 2),
            *wall_rows("gl_wall_sandstone", 8, 4, 10, 4, ground_row=True),
            # Grounded Beaux-Arts corner cupola & centered mansard dormers on solid roof cells
            p("m083_crown_ba_cupola_2x2", 5, 0),
            p("m083_prop_mansard_dormer_2x1", 1, 2),
            p("m083_prop_mansard_dormer_2x1", 9, 2),
            # Rhythmic Parisian-Porteño upper gallery & wrought-iron tango balconies
            p("la_win_arched", 5, 3),
            p("la_win_arched", 6, 3),
            p("m083_win_tango_balcony_2x1", 1, 5),
            p("m083_win_tango_balcony_2x1", 5, 5),
            p("m083_win_tango_balcony_2x1", 9, 5),
            *[p("la_win_arched", x, 7) for x in (1, 2, 5, 6, 9, 10)],
            p("la_awning_teal_2x1", 1, 8),
            p("la_awning_red_2x1", 5, 8),
            p("la_awning_teal_2x1", 9, 8),
            # Triple ground-floor Porteño commercial portals
            p("m083_door_porteno_cafe_2x1", 1, 9),
            p("gl_door_civic_2x1", 5, 9),
            p("m083_door_porteno_cafe_2x1", 9, 9),
        ],
    })

    # 19. Avenida de Mayo Mansard Corner Commercial House (11x9)
    buildings.append({
        "id": "m083_avenida_mayo_mansard_corner",
        "nameKo": "아베니다 데 마요 망사르드 코너 상가",
        "nameEn": "Avenida de Mayo Mansard Corner Commercial House",
        "category": "commercial",
        "style": "ar-porteno-beauxarts",
        "interior": "department_arcade",
        "width": 11,
        "height": 9,
        "doorEvents": [
            {"x": 1, "y": 8, "w": 2, "h": 1},
            {"x": 7, "y": 8, "w": 2, "h": 1},
        ],
        "tags": [
            *BA_BASE_TAGS,
            "아베니다데마요", "망사르드", "큐폴라", "보자르", "파리지앵", "코너상가",
            "avenida-de-mayo", "mansard", "cupola", "beaux-arts", "parisian-porteno", "commercial",
        ],
        "stamps": [
            # Left corner cupola turret block (x=0..4, y=0..9)
            deck("la_deck_modern", 0, 0, 4, 2),
            *wall_rows("gl_wall_sandstone", 0, 2, 9, 4, ground_row=True),
            # Right Parisian mansard boulevard commercial wing (x=4..11, y=1..9)
            *sloped_roof("gl_roof_steel", 4, 1, 7, 2),
            *wall_rows("gl_wall_civic_white", 4, 3, 6, 7, ground_row=False),
            *wall_rows("gl_wall_sandstone", 4, 6, 9, 7, ground_row=True),
            # Grounded Beaux-Arts corner cupola & twin mansard dormers
            p("m083_crown_ba_cupola_2x2", 1, 0),
            p("m083_prop_mansard_dormer_2x1", 5, 1),
            p("m083_prop_mansard_dormer_2x1", 8, 1),
            # Upper rhythmic arched windows & wrought-iron balconies
            p("la_win_arched", 1, 3),
            p("la_win_arched", 2, 3),
            p("m083_win_tango_balcony_2x1", 5, 4),
            p("m083_win_tango_balcony_2x1", 8, 4),
            p("m083_win_tango_balcony_2x1", 1, 5),
            *[p("la_win_arched", x, 6) for x in (5, 6, 8, 9)],
            p("la_awning_red_2x1", 1, 7),
            p("gl_awning_blue_2x1", 7, 7),
            # Ground-floor avenue portals & wide Parisian display vitrines
            p("m083_door_porteno_cafe_2x1", 1, 8),
            p("gl_win_shop_2x1", 4, 8),
            p("gl_door_civic_2x1", 7, 8),
            p("la_win_casement_lit", 9, 8),
        ],
    })

    # 20. Recoleta Parisian-Porteño Petit Hôtel & Boutique (9x9)
    buildings.append({
        "id": "m083_recoleta_paris_petit_hotel",
        "nameKo": "레콜레타 파리지앵 프티오텔 상가주택",
        "nameEn": "Recoleta Parisian-Porteño Petit Hôtel & Boutique",
        "category": "residential",
        "style": "ar-porteno-petit-hotel",
        "interior": "petit_hotel",
        "width": 9,
        "height": 9,
        "doorEvents": [{"x": 1, "y": 8, "w": 2, "h": 1}],
        "tags": [
            *BA_BASE_TAGS,
            "레콜레타", "프티오텔", "파리지앵", "망사르드", "부티크", "고급주택",
            "recoleta", "petit-hotel", "parisian-porteno", "mansard", "boutique", "residential",
        ],
        "stamps": [
            # Steep 3-row French slate mansard roof (y=0..3)
            *sloped_roof("gl_roof_steel", 0, 0, 9, 3),
            *wall_rows("gl_wall_civic_white", 0, 3, 6, 9, ground_row=False),
            *wall_rows("gl_wall_sandstone", 0, 6, 9, 9, ground_row=True),
            # Twin mansard slate dormers grounded on solid roof slope rows
            p("m083_prop_mansard_dormer_2x1", 1, 1),
            p("m083_prop_mansard_dormer_2x1", 6, 1),
            # Piano nobile tall arched windows & ornate tango iron balconies
            *[p("la_win_arched", x, 4) for x in (1, 3, 5, 7)],
            p("m083_win_tango_balcony_2x1", 1, 6),
            p("la_win_colonial_balc", 4, 6),
            p("m083_win_tango_balcony_2x1", 6, 6),
            p("la_awning_teal_2x1", 1, 7),
            p("gl_awning_blue_2x1", 5, 7),
            # Ground-floor boutique café entrance & display windows
            p("m083_door_porteno_cafe_2x1", 1, 8),
            p("la_win_arched", 3, 8),
            p("gl_win_shop_2x1", 5, 8),
            p("la_win_arched", 7, 8),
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
