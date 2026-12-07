"""Pack `m082_latam_mexico_colonial` — 멕시코 식민지 파티오 주택·타케리아·칸티나·탈라베라 공방 20종 (Global Modern 2,000).

Generates 6 bespoke 16px modular architectural parts (`m082_*`) into:
  tiledata/modern-city/global2000/packs/m082_latam_mexico_colonial/parts/
and compiles 20 distinct CDMX / Oaxaca / Puebla / San Miguel de Allende / Guanajuato / Mérida
colonial patio residences, taquerías, mezcal cantinas, Talavera pottery workshops, panaderías,
courtyard boutiques, and baroque corner townhouses via `build_modern_pack(...)` into:
  tiledata/modern-city/global2000/packs/m082_latam_mexico_colonial/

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

PACK_ID = "m082_latam_mexico_colonial"
PACK_CODE = "m082"
REGION = "latam"
PACK_TITLE = "멕시코 식민지 파티오 주택·타케리아·칸티나·탈라베라 공방 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


def _count_components_8conn(im: Image.Image) -> list[int]:
    """Return sizes of 8-connected opaque pixel components (descending)."""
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
# 6 Bespoke Mexican Colonial Architectural Modular Parts (`m082_*`)
# ---------------------------------------------------------------------------

def make_m082_door_talavera_arch_2x1() -> Image.Image:
    """32x16 Puebla Talavera cobalt-blue & marigold glazed ceramic tile arch doorway."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    bl_out = rc("blue", 0)
    bl_dk = rc("blue", 1)
    bl_md = rc("blue", 2)
    bl_hi = rc("blue", 3)
    bl_lt = rc("blue", 4)
    wh_hi = rc("white", 5)
    wh_top = rc("white", 6)
    cr_md = rc("cream", 4)
    cr_hi = rc("cream", 6)
    yl_md = rc("yellow", 3)
    yl_hi = rc("yellow", 5)
    or_md = rc("orange", 4)
    st_out = rc("stone", 0)
    st_lo = rc("stone", 2)
    st_md = rc("stone", 4)
    wd_out = rc("wood", 0)
    wd_dk = rc("wood", 1)
    wd_md = rc("wood", 3)
    cd_md = rc("cedar", 3)
    cd_hi = rc("cedar", 4)

    # 1. Outer molded stone & glazed Talavera ceramic arch surround (x=1..31, y=0..15)
    _fill(im, 1, 0, 31, 15, bl_out)
    _fill(im, 2, 1, 30, 14, wh_top)
    # Sunlit top cantera drip cornice with cobalt edge
    _fill(im, 2, 0, 30, 1, cr_hi)
    _fill(im, 2, 1, 30, 2, bl_md)
    # Alternating cobalt-blue, white & yellow Talavera glazed tile frieze across lintel
    for tx in range(2, 30, 2):
        col = bl_hi if ((tx // 2) % 2 == 0) else wh_top
        _fill(im, tx, 1, tx + 2, 3, col)
        if (tx // 2) % 3 == 0:
            _set(im, tx, 1, yl_hi)
            _set(im, tx + 1, 2, bl_lt)
    # Central marigold & cobalt Talavera keystone crest
    _fill(im, 14, 0, 18, 3, bl_dk)
    _fill(im, 15, 0, 17, 2, yl_hi)
    _set(im, 15, 2, wh_top)
    _set(im, 16, 2, bl_lt)

    # Flanking Talavera tile pilasters (x=2..6 and x=26..30, y=3..14)
    for px0 in (2, 26):
        for ty in range(3, 14):
            for tx in range(px0, px0 + 4):
                chk = ((tx - px0) // 2 + (ty - 3) // 2) % 2
                if ty % 2 == 0 and (tx - px0) in (1, 2):
                    col = yl_hi if chk == 0 else bl_lt
                else:
                    col = bl_md if chk == 0 else wh_hi
                _set(im, tx, ty, col)
        # Inner cobalt bevel border
        inner_x = px0 + 3 if px0 == 2 else px0
        _fill(im, inner_x, 3, inner_x + 1, 14, bl_dk)

    # 2. Recessed arched carved cedar colonial double doors (x=6..26, y=3..14)
    _fill(im, 6, 3, 26, 14, wd_out)
    # Arched spandrel tiles at upper corners
    _fill(im, 6, 3, 8, 5, bl_hi)
    _set(im, 6, 3, wh_top)
    _fill(im, 24, 3, 26, 5, bl_hi)
    _set(im, 25, 3, wh_top)
    # Warm backlit arched fanlight transom (x=8..24, y=3..6)
    _fill(im, 9, 3, 23, 5, or_md)
    _fill(im, 11, 3, 21, 5, yl_hi)
    _set(im, 16, 3, wd_dk)
    _set(im, 12, 4, wd_dk)
    _set(im, 20, 4, wd_dk)
    _fill(im, 7, 5, 25, 6, wd_out)

    # Carved cedar double leaves (x=7..15 and x=17..25, y=6..14)
    _fill(im, 7, 6, 15, 14, wd_md)
    _fill(im, 17, 6, 25, 14, wd_md)
    _fill(im, 15, 6, 17, 14, wd_out)
    for lx0 in (8, 18):
        _fill(im, lx0, 7, lx0 + 6, 10, wd_dk)
        _fill(im, lx0 + 1, 7, lx0 + 5, 9, cd_hi)
        _fill(im, lx0, 11, lx0 + 6, 13, wd_dk)
        _fill(im, lx0 + 1, 11, lx0 + 5, 12, cd_md)
    # Brass colonial ring knockers & decorative bosses
    _set(im, 14, 9, yl_hi)
    _set(im, 17, 9, yl_hi)
    _set(im, 14, 10, yl_md)
    _set(im, 17, 10, yl_md)

    # 3. Grounded carved cantera stone threshold step (y=14..16, flush to bottom)
    _fill(im, 1, 14, 31, 16, st_out)
    _fill(im, 2, 14, 30, 15, cr_hi)
    _fill(im, 2, 15, 30, 16, st_md)
    for sx in (6, 16, 25):
        _set(im, sx, 15, st_lo)
    return im


def make_m082_prop_baroque_crest_2x1() -> Image.Image:
    """32x16 Scalloped New Spanish Baroque colonial roof parapet crest with Talavera medallion."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("stone", 0)
    st_lo = rc("stone", 2)
    st_md = rc("stone", 4)
    cr_lo = rc("cream", 2)
    cr_md = rc("cream", 4)
    cr_hi = rc("cream", 5)
    cr_top = rc("cream", 6)
    rt_dk = rc("rooftile", 1)
    rt_md = rc("rooftile", 3)
    rt_hi = rc("rooftile", 5)
    bl_dk = rc("blue", 1)
    bl_hi = rc("blue", 3)
    yl_hi = rc("yellow", 5)
    wh_top = rc("white", 6)

    # 1. Grounded horizontal cantera parapet cornice rail (x=1..31, y=11..16)
    _fill(im, 1, 11, 31, 16, st_out)
    _fill(im, 2, 12, 30, 13, cr_top)
    _fill(im, 2, 13, 30, 15, cr_hi)
    _fill(im, 2, 15, 30, 16, st_md)
    # Recessed dentil cornice notches along rail
    for dx in range(4, 29, 4):
        _set(im, dx, 14, cr_lo)
        _set(im, dx + 1, 14, st_lo)

    # 2. Flanking baroque stone urn finials (x=2..6 and x=26..30, grounded into y=11 rail)
    for ux in (3, 27):
        _fill(im, ux - 1, 9, ux + 3, 12, st_out)
        _fill(im, ux, 7, ux + 2, 11, cr_hi)
        _set(im, ux, 7, cr_top)
        _set(im, ux, 6, rt_hi)
        _set(im, ux + 1, 6, rt_md)
        _fill(im, ux, 10, ux + 2, 11, cr_md)

    # 3. Scalloped mixtilinear baroque pediment volutes (x=6..26, y=3..12)
    spans = [
        (1, 14, 18),
        (2, 12, 20),
        (3, 10, 22),
        (4, 9, 23),
        (5, 8, 24),
        (6, 7, 25),
        (7, 6, 26),
        (8, 5, 27),
        (9, 4, 28),
        (10, 4, 28),
        (11, 4, 28),
    ]
    for y, x0, x1 in spans:
        _fill(im, x0, y, x1, y + 1, st_out)
        if x1 - x0 > 2:
            for x in range(x0 + 1, x1 - 1):
                if y <= 2:
                    col = rt_hi if x < 16 else rt_md
                elif x < 13:
                    col = cr_top
                elif x < 20:
                    col = cr_hi
                else:
                    col = cr_md
                _set(im, x, y, col)
    # Terracotta glazed crest coping edges along baroque curves
    for cx, cy in ((12, 2), (10, 3), (9, 4), (8, 5), (7, 6), (6, 7), (5, 8)):
        _set(im, cx, cy, rt_hi)
    for cx, cy in ((19, 2), (21, 3), (22, 4), (23, 5), (24, 6), (25, 7), (26, 8)):
        _set(im, cx, cy, rt_dk)
    # Golden baroque finial orb at apex (y=0..2, solidly connected to y=1)
    _fill(im, 15, 0, 17, 2, st_out)
    _set(im, 15, 0, yl_hi)
    _set(im, 16, 0, rt_hi)

    # 4. Central cobalt-blue & gold Talavera medallion cartouche (x=12..20, y=5..11)
    _fill(im, 13, 5, 19, 11, bl_dk)
    _fill(im, 12, 6, 20, 10, bl_dk)
    _fill(im, 13, 6, 19, 10, bl_hi)
    _fill(im, 14, 6, 18, 10, wh_top)
    _fill(im, 15, 7, 17, 9, yl_hi)
    _set(im, 15, 6, bl_hi)
    _set(im, 16, 9, bl_hi)
    return im


def make_m082_win_juliet_talavera_1x1() -> Image.Image:
    """16x16 Mexican wrought-iron Juliet balcony window with cobalt Talavera surround & flower box."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    bl_out = rc("blue", 0)
    bl_md = rc("blue", 2)
    bl_hi = rc("blue", 4)
    wh_top = rc("white", 6)
    cr_hi = rc("cream", 6)
    st_lo = rc("stone", 2)
    st_md = rc("stone", 4)
    ir_out = rc("steel", 0)
    ir_md = rc("steel", 2)
    ir_hi = rc("steel", 4)
    wd_out = rc("wood", 0)
    wd_md = rc("wood", 3)
    gl_dk = rc("glass", 1)
    gl_md = rc("glass", 3)
    gl_hi = rc("glass", 5)
    yl_md = rc("yellow", 3)
    yl_hi = rc("yellow", 5)
    rt_md = rc("rooftile", 3)
    rt_hi = rc("rooftile", 5)
    fg_md = rc("foliage", 3)
    fg_hi = rc("foliage", 5)
    pk_hi = rc("pink", 4)
    rd_hi = rc("red", 4)

    # 1. Glazed Puebla Talavera tile window surround (x=2..14, y=0..11)
    _fill(im, 2, 0, 14, 11, bl_out)
    for y in range(0, 10):
        for x in range(2, 14):
            if y == 0 or x in (2, 13):
                col = bl_hi if ((x + y) % 2 == 0) else wh_top
                _set(im, x, y, col)
    # Yellow corner accent tiles
    _set(im, 2, 0, yl_hi)
    _set(im, 13, 0, yl_hi)
    _set(im, 3, 1, bl_md)
    _set(im, 12, 1, bl_md)

    # 2. Recessed arched French casement window (x=3..13, y=1..10)
    _fill(im, 3, 1, 13, 10, wd_out)
    _fill(im, 4, 2, 12, 9, gl_md)
    _fill(im, 4, 2, 12, 4, gl_dk)
    # Warm golden interior glow in lower panes + sky glint in upper panes
    _fill(im, 4, 6, 12, 9, yl_md)
    _fill(im, 5, 7, 11, 9, yl_hi)
    _set(im, 5, 4, gl_hi)
    _set(im, 10, 4, gl_hi)
    # Center wooden French casement mullion + transom bar
    _fill(im, 7, 2, 9, 9, wd_md)
    _fill(im, 4, 5, 12, 6, wd_md)

    # 3. Projecting wrought-iron Juliet balcony grille (x=1..15, y=9..13)
    _fill(im, 1, 9, 15, 13, ir_out)
    _fill(im, 2, 9, 14, 10, ir_hi)
    for bx in range(2, 15, 2):
        _fill(im, bx, 10, bx + 1, 13, ir_md)
        if bx + 1 < 14:
            _set(im, bx + 1, 11, gl_dk)
    # Terracotta flower box perched at center-front of balcony rail (x=4..12, y=9..13)
    _fill(im, 5, 11, 11, 13, rt_md)
    _fill(im, 5, 11, 10, 12, rt_hi)
    _fill(im, 4, 9, 12, 11, fg_md)
    _set(im, 5, 9, fg_hi)
    _set(im, 10, 9, fg_hi)
    _set(im, 6, 9, rd_hi)
    _set(im, 8, 10, pk_hi)
    _set(im, 9, 9, yl_hi)

    # 4. Carved stone balcony sill & twin corbels (x=1..15, y=13..16)
    _fill(im, 1, 13, 15, 14, cr_hi)
    _fill(im, 1, 14, 15, 15, st_md)
    _fill(im, 2, 15, 4, 16, st_lo)
    _fill(im, 12, 15, 14, 16, st_lo)
    return im


def make_m082_awning_taqueria_2x1() -> Image.Image:
    """32x16 Festive Mexican taquería striped canvas awning with continuous papel-picado bunting."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    ir_out = rc("steel", 0)
    ir_hi = rc("steel", 4)
    or_out = rc("orange", 0)
    or_lo = rc("orange", 2)
    or_md = rc("orange", 3)
    or_hi = rc("orange", 5)
    tl_lo = rc("teal", 2)
    tl_md = rc("teal", 3)
    tl_hi = rc("teal", 5)
    cr_lo = rc("cream", 3)
    cr_md = rc("cream", 4)
    cr_hi = rc("cream", 6)
    pk_hi = rc("pink", 4)
    yl_hi = rc("yellow", 5)
    rd_hi = rc("red", 4)

    # 1. Wrought-iron top mounting bar (x=1..31, y=1..3)
    _fill(im, 1, 1, 31, 3, ir_out)
    _fill(im, 2, 2, 30, 3, ir_hi)

    # 2. Sloped 3-color fiesta striped canvas canopy (x=1..31, y=3..11)
    _fill(im, 1, 3, 31, 12, or_out)
    for y in range(3, 11):
        for x in range(2, 30):
            band = ((x - 2) // 4) % 3
            if band == 0:
                col = or_hi if y < 5 else (or_md if y < 9 else or_lo)
            elif band == 1:
                col = cr_hi if y < 5 else (cr_md if y < 9 else cr_lo)
            else:
                col = tl_hi if y < 5 else (tl_md if y < 9 else tl_lo)
            _set(im, x, y, col)

    # 3. Continuous festive papel-picado triangular bunting hanging along valance (y=11..15)
    pennant_colors = (pk_hi, yl_hi, tl_hi, rd_hi, or_hi, pk_hi, yl_hi)
    _fill(im, 2, 11, 30, 12, cr_hi)  # continuous string cord
    for idx in range(7):
        px0 = 2 + idx * 4
        pcol = pennant_colors[idx]
        # Inverted triangle pennant (4px wide at y=12, 2px at y=13, 2px outline tip at y=14)
        _fill(im, px0, 12, px0 + 4, 13, pcol)
        _fill(im, px0 + 1, 13, px0 + 3, 14, pcol)
        _set(im, px0 + 1, 14, or_out)
        _set(im, px0 + 2, 14, or_out)
        # Decorative tiny white papel-picado cut-out dot in center of pennant
        _set(im, px0 + 1, 12, cr_hi)
    return im


def make_m082_prop_patio_fountain_2x1() -> Image.Image:
    """32x16 Terracotta & Talavera colonial courtyard wall fountain with potted marigold planters."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("stone", 0)
    st_lo = rc("stone", 2)
    st_md = rc("stone", 4)
    cr_md = rc("cream", 4)
    cr_hi = rc("cream", 6)
    bl_dk = rc("blue", 1)
    bl_md = rc("blue", 2)
    bl_hi = rc("blue", 4)
    wh_top = rc("white", 6)
    gl_hi = rc("glass", 5)
    gl_lt = rc("glass", 6)
    tl_md = rc("teal", 3)
    tl_hi = rc("teal", 5)
    rt_out = rc("rooftile", 0)
    rt_lo = rc("rooftile", 2)
    rt_md = rc("rooftile", 3)
    rt_hi = rc("rooftile", 5)
    fg_dk = rc("foliage", 1)
    fg_md = rc("foliage", 3)
    fg_hi = rc("foliage", 5)
    yl_hi = rc("yellow", 5)
    or_hi = rc("orange", 4)
    pk_hi = rc("pink", 4)

    # 1. Grounded continuous courtyard stone & terracotta plinth (x=1..31, y=12..16)
    _fill(im, 1, 12, 31, 16, st_out)
    _fill(im, 2, 13, 30, 14, cr_hi)
    _fill(im, 2, 14, 30, 15, st_md)
    _fill(im, 2, 15, 30, 16, st_lo)

    # 2. Central arched Talavera ceramic wall fountain niche (x=9..23, y=1..13)
    _fill(im, 11, 1, 21, 3, st_out)
    _fill(im, 10, 2, 22, 4, cr_hi)
    _fill(im, 9, 3, 23, 13, st_out)
    _fill(im, 10, 3, 22, 12, cr_md)
    _fill(im, 10, 3, 11, 12, cr_hi)
    # Cobalt & yellow Talavera tiled recess backsplash (x=11..21, y=3..9)
    for y in range(3, 9):
        for x in range(11, 21):
            if (x + y) % 2 == 0:
                _set(im, x, y, bl_md)
            else:
                _set(im, x, y, bl_hi if y < 6 else wh_top)
    _set(im, 12, 4, yl_hi)
    _set(im, 19, 4, yl_hi)
    # Bronze lion fountain spout & sparkling turquoise water jet
    _fill(im, 15, 4, 17, 6, yl_hi)
    _set(im, 15, 5, or_hi)
    _fill(im, 15, 6, 17, 10, gl_lt)
    _set(im, 16, 7, wh_top)
    _set(im, 15, 9, gl_hi)

    # 3. Scalloped semicircular terracotta water basin (x=10..22, y=9..14)
    _fill(im, 10, 9, 22, 14, rt_out)
    _fill(im, 11, 9, 21, 11, tl_md)
    _fill(im, 12, 9, 20, 11, tl_hi)
    _fill(im, 14, 9, 18, 10, gl_lt)
    _fill(im, 11, 11, 21, 13, rt_md)
    _fill(im, 11, 11, 16, 12, rt_hi)
    _fill(im, 12, 13, 20, 14, rt_lo)

    # 4. Flanking terracotta courtyard planters with agave & marigolds (x=2..9 & x=23..30)
    for px0 in (2, 24):
        # Terracotta pot grounded on y=12..14 plinth
        _fill(im, px0, 9, px0 + 6, 14, rt_out)
        _fill(im, px0 + 1, 9, px0 + 5, 10, rt_hi)
        _fill(im, px0 + 1, 10, px0 + 5, 13, rt_md)
        _fill(im, px0 + 1, 10, px0 + 3, 13, rt_hi)
        # Lush potted greenery & bright blooms (y=5..9)
        _fill(im, px0, 6, px0 + 6, 9, fg_dk)
        _fill(im, px0 + 1, 5, px0 + 5, 9, fg_md)
        _set(im, px0 + 1, 6, fg_hi)
        _set(im, px0 + 4, 6, fg_hi)
        _set(im, px0 + 2, 5, or_hi if px0 == 2 else pk_hi)
        _set(im, px0 + 3, 6, yl_hi)
        _set(im, px0 + 4, 7, pk_hi if px0 == 2 else or_hi)
    return im


def make_m082_door_mezcal_cantina_2x1() -> Image.Image:
    """32x16 Oaxaca/CDMX mezcalería cantina arched doorway with swinging wooden saloon doors."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    rt_out = rc("rooftile", 0)
    rt_lo = rc("rooftile", 2)
    rt_md = rc("rooftile", 3)
    rt_hi = rc("rooftile", 5)
    bk_dk = rc("brick", 1)
    bk_md = rc("brick", 3)
    bk_hi = rc("brick", 4)
    cr_hi = rc("cream", 6)
    bl_hi = rc("blue", 3)
    yl_md = rc("yellow", 3)
    yl_hi = rc("yellow", 5)
    or_md = rc("orange", 3)
    or_hi = rc("orange", 4)
    wd_out = rc("wood", 0)
    wd_dk = rc("wood", 1)
    wd_md = rc("wood", 3)
    cd_md = rc("cedar", 3)
    cd_hi = rc("cedar", 5)
    ir_dk = rc("steel", 1)

    # 1. Terracotta tile drip-eave lintel & brick/cantera arch surround (x=1..31, y=0..15)
    _fill(im, 1, 0, 31, 3, rt_out)
    _fill(im, 2, 1, 30, 2, rt_hi)
    for tx in range(3, 29, 3):
        _set(im, tx, 1, rt_md)
        _set(im, tx, 2, rt_lo)

    _fill(im, 1, 3, 31, 15, bk_dk)
    _fill(im, 2, 3, 30, 14, bk_md)
    _fill(im, 2, 3, 4, 14, bk_hi)
    # Small cobalt & cream Talavera tile corner medallions flanking the cantina arch
    for cx in (3, 27):
        _fill(im, cx, 4, cx + 2, 6, bl_hi)
        _set(im, cx, 4, cr_hi)
        _set(im, cx + 1, 5, yl_hi)

    # 2. Warm glowing amber mezcalería interior cavity (x=6..26, y=3..14)
    _fill(im, 6, 3, 26, 14, wd_out)
    _fill(im, 7, 3, 25, 13, or_md)
    _fill(im, 8, 3, 24, 8, or_hi)
    _fill(im, 10, 4, 22, 7, yl_hi)
    # Arched spandrel keystone corners
    _set(im, 6, 3, cr_hi)
    _set(im, 25, 3, cr_hi)
    # Hanging wrought-iron cantina lantern at arch crown (x=15..17, y=2..6)
    _set(im, 16, 2, ir_dk)
    _fill(im, 15, 3, 17, 6, ir_dk)
    _set(im, 15, 4, yl_hi)
    _set(im, 16, 4, cr_hi)

    # 3. Classic slatted cedar swinging saloon half-doors (`puertas batientes`, y=7..13)
    for dx0 in (7, 17):
        _fill(im, dx0, 7, dx0 + 8, 13, wd_dk)
        _fill(im, dx0 + 1, 8, dx0 + 7, 12, cd_md)
        # Horizontal louvered slats
        for ly in (8, 10):
            _fill(im, dx0 + 1, ly, dx0 + 7, ly + 1, cd_hi)
            _fill(im, dx0 + 1, ly + 1, dx0 + 7, ly + 2, wd_md)
        # Brass swing hinges
        hx = dx0 if dx0 == 7 else dx0 + 7
        _set(im, hx, 8, yl_hi)
        _set(im, hx, 11, yl_hi)
    # Center swinging seam + dark gap beneath doors
    _fill(im, 15, 7, 17, 14, wd_out)
    _fill(im, 7, 13, 25, 14, wd_out)

    # 4. Grounded terracotta step flush on bottom row (y=14..16)
    _fill(im, 1, 14, 31, 16, rt_out)
    _fill(im, 2, 14, 30, 15, rt_hi)
    _fill(im, 2, 15, 30, 16, rt_lo)
    for sx in (6, 16, 25):
        _set(im, sx, 15, yl_md)
    return im


def build_bespoke_parts() -> list[Path]:
    creators = {
        "m082_door_talavera_arch_2x1": make_m082_door_talavera_arch_2x1,
        "m082_prop_baroque_crest_2x1": make_m082_prop_baroque_crest_2x1,
        "m082_win_juliet_talavera_1x1": make_m082_win_juliet_talavera_1x1,
        "m082_awning_taqueria_2x1": make_m082_awning_taqueria_2x1,
        "m082_prop_patio_fountain_2x1": make_m082_prop_patio_fountain_2x1,
        "m082_door_mezcal_cantina_2x1": make_m082_door_mezcal_cantina_2x1,
    }
    saved: list[Path] = []
    for pid, fn in creators.items():
        im = fn()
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


MX_BASE_TAGS = ["country:mx", "멕시코", "식민지풍", "mexico", "mexican", "colonial"]


# ---------------------------------------------------------------------------
# 20 Distinct Mexican Colonial Patio Homes, Taquerías, Mezcal Cantinas,
# Talavera Workshops, Panaderías, Courtyard Boutiques & Baroque Townhouses
# ---------------------------------------------------------------------------

def build_specs() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Coyoacán Rosa Mexicano patio residence (9x8)
    buildings.append({
        "id": "m082_coyoacan_patio_casa",
        "nameKo": "코요아칸 로사 멕시카노 파티오 주택",
        "nameEn": "Coyoacan Rosa Mexicano Patio Residence",
        "category": "residential",
        "style": "mx-colonial-patio",
        "interior": "patio_house",
        "width": 9,
        "height": 8,
        "doorEvents": [{"x": 1, "y": 7, "w": 2, "h": 1}],
        "tags": [*MX_BASE_TAGS, "코요아칸", "로사멕시카노", "파티오주택", "중정주택", "부겐빌레아", "coyoacan", "patio-house", "rosa-mexicano", "bougainvillea"],
        "stamps": [
            # Left taller 2-story Rosa Mexicano residential wing (x=0..5, y=0..8)
            *sloped_roof("la_roof_terra", 0, 0, 5, 2),
            *wall_rows("la_wall_pink", 0, 2, 8, 5, ground_row=True),
            # Right stepped terracotta patio terrace wing (x=5..9, y=2..8)
            deck("la_deck_terra", 5, 2, 4, 2),
            *wall_rows("la_wall_pink", 5, 4, 8, 4, ground_row=True),
            # Grounded rooftop tinaco & bougainvillea cascading over terrace parapet
            p("la_prop_tinaco_1x1", 6, 2),
            p("la_prop_bougainvillea_2x1", 6, 3),
            # Upper Juliet balconies & colonial arched windows
            p("m082_win_juliet_talavera_1x1", 1, 3),
            p("la_win_colonial_balc", 3, 3),
            p("la_win_arched", 1, 5),
            p("la_win_casement_lit", 3, 5),
            p("la_win_arched", 6, 5),
            p("la_win_casement_lit", 7, 5),
            # Ground floor Talavera arched portal + terracotta patio wall fountain
            p("m082_door_talavera_arch_2x1", 1, 7),
            p("m082_prop_patio_fountain_2x1", 6, 7),
        ],
    })

    # 2. Oaxaca courtyard colonial hacienda (12x9)
    buildings.append({
        "id": "m082_oaxaca_courtyard_hacienda",
        "nameKo": "오아하카 중정 식민지 아시엔다 저택",
        "nameEn": "Oaxaca Courtyard Colonial Hacienda",
        "category": "residential",
        "style": "mx-oaxaca-hacienda",
        "interior": "hacienda",
        "width": 12,
        "height": 9,
        "doorEvents": [
            {"x": 5, "y": 8, "w": 2, "h": 1},
            {"x": 1, "y": 8, "w": 2, "h": 1},
        ],
        "tags": [*MX_BASE_TAGS, "오아하카", "아시엔다", "중정저택", "파티오", "분수", "oaxaca", "hacienda", "courtyard", "mansion"],
        "stamps": [
            # Tall central sandstone & ochre baroque pavilion (x=3..9, y=0..9)
            deck("la_deck_terra", 3, 0, 6, 2),
            *wall_rows("gl_wall_sandstone", 3, 2, 9, 6, ground_row=True),
            # Flanking stepped ochre colonial teja-roof wings (x=0..3 and x=9..12, y=2..9)
            *sloped_roof("la_roof_terra", 0, 2, 3, 2),
            *wall_rows("la_wall_yellow", 0, 4, 9, 3, ground_row=True),
            *sloped_roof("la_roof_terra", 9, 2, 3, 2),
            *wall_rows("la_wall_yellow", 9, 4, 9, 3, ground_row=True),
            # Grounded baroque parapet crest & patio skylight on central terrace
            p("m082_prop_baroque_crest_2x1", 5, 1),
            p("gl_prop_skylight_2x1", 5, 0),
            # Upper balconies & bougainvillea garlands
            p("m082_win_juliet_talavera_1x1", 4, 3),
            p("la_win_colonial_balc", 7, 3),
            p("la_prop_bougainvillea_2x1", 5, 4),
            p("la_win_arched", 1, 5),
            p("la_win_casement_lit", 4, 5),
            p("la_win_casement_lit", 7, 5),
            p("la_win_arched", 10, 5),
            # Ground-floor grand Talavera arch entry, side colonial portón & fountain alcove
            p("la_door_colonial_2x1", 1, 8),
            p("m082_door_talavera_arch_2x1", 5, 8),
            p("m082_prop_patio_fountain_2x1", 9, 8),
        ],
    })

    # 3. Puebla Talavera pottery workshop (10x8)
    buildings.append({
        "id": "m082_puebla_talavera_workshop",
        "nameKo": "푸에블라 탈라베라 도자기 공방",
        "nameEn": "Puebla Talavera Pottery Workshop",
        "category": "commercial",
        "style": "mx-puebla-talavera",
        "interior": "pottery_workshop",
        "width": 10,
        "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 7, "y": 7, "w": 2, "h": 1},
        ],
        "tags": [*MX_BASE_TAGS, "푸에블라", "탈라베라", "도자기공방", "타일공방", "아틀리에", "puebla", "talavera", "pottery", "workshop", "ceramics"],
        "stamps": [
            # Left Puebla cobalt-teal showroom tower with ceramic dome (x=0..6, y=0..8)
            deck("la_deck_terra", 0, 0, 6, 3),
            *wall_rows("la_wall_teal", 0, 3, 8, 6, ground_row=True),
            # Right sandstone artisan kiln & glazing shed (x=6..10, y=2..8)
            *sloped_roof("gl_roof_teal", 6, 2, 4, 2),
            *wall_rows("gl_wall_sandstone", 6, 4, 8, 4, ground_row=True),
            # Grounded Talavera glazed cupola dome + workshop skylight on solid deck cells
            p("gl_prop_dome_2x2", 1, 0),
            p("gl_prop_skylight_2x1", 3, 1),
            p("m082_prop_baroque_crest_2x1", 2, 2),
            # Upper Talavera balconies & display windows
            p("m082_win_juliet_talavera_1x1", 1, 4),
            p("m082_win_juliet_talavera_1x1", 4, 4),
            p("la_win_arched", 7, 5),
            p("la_win_arched", 8, 5),
            p("la_awning_teal_2x1", 1, 6),
            p("la_awning_orange_2x1", 3, 6),
            # Ground-floor Talavera portal, pottery display window & kiln loading shutter
            p("m082_door_talavera_arch_2x1", 1, 7),
            p("la_win_shop_2x1", 3, 7),
            p("la_door_shutter_2x1", 7, 7),
        ],
    })

    # 4. CDMX corner taquería (7x6)
    buildings.append({
        "id": "m082_cdmx_corner_taqueria",
        "nameKo": "멕시코시티 코너 타케리아",
        "nameEn": "CDMX Corner Taqueria",
        "category": "restaurant",
        "style": "mx-cdmx-taqueria",
        "interior": "taqueria",
        "width": 7,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
        "tags": [*MX_BASE_TAGS, "멕시코시티", "타케리아", "타코집", "길거리음식", "식당", "cdmx", "taqueria", "taco-shop", "restaurant"],
        "stamps": [
            # Left taller ochre dining corner (x=0..4, y=0..6)
            deck("la_deck_terra", 0, 0, 4, 2),
            *wall_rows("la_wall_yellow", 0, 2, 6, 4, ground_row=True),
            # Right lower brick grill kitchen annex (x=4..7, y=1..6)
            *sloped_roof("la_roof_terra", 4, 1, 3, 2),
            *wall_rows("la_wall_brick", 4, 3, 6, 3, ground_row=True),
            # Grounded tinaco water tank on azotea deck
            p("la_prop_tinaco_1x1", 1, 0),
            # Upper fiesta signboard & warm dining window
            p("la_sign_cantina_2x1", 1, 2),
            p("la_win_casement_lit", 5, 3),
            # Festive papel-picado taquería awning + open counter shutter & taco display
            p("m082_awning_taqueria_2x1", 1, 4),
            p("la_awning_orange_2x1", 4, 4),
            p("la_door_shutter_2x1", 1, 5),
            p("la_win_shop_2x1", 4, 5),
        ],
    })

    # 5. Oaxaca mezcalería cantina (9x7)
    buildings.append({
        "id": "m082_oaxaca_mezcal_cantina",
        "nameKo": "오아하카 메스칼리아 칸티나",
        "nameEn": "Oaxaca Mezcaleria Cantina",
        "category": "restaurant",
        "style": "mx-oaxaca-cantina",
        "interior": "cantina",
        "width": 9,
        "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 2, "h": 1},
            {"x": 6, "y": 6, "w": 2, "h": 1},
        ],
        "tags": [*MX_BASE_TAGS, "오아하카", "메스칼", "칸티나", "주점", "바", "oaxaca", "mezcaleria", "cantina", "bar", "tavern"],
        "stamps": [
            # Main pink stucco cantina hall with barrel clay roof (x=0..6, y=0..7)
            *sloped_roof("la_roof_terra", 0, 0, 6, 2),
            *wall_rows("la_wall_pink", 0, 2, 7, 6, ground_row=True),
            # Stepped terracotta patio bar terrace (x=6..9, y=1..7)
            deck("la_deck_terra", 6, 1, 3, 2),
            *wall_rows("la_wall_brick", 6, 3, 7, 3, ground_row=True),
            # Grounded rooftop bougainvillea + HVAC on terrace
            p("la_prop_hvac", 7, 1),
            p("la_prop_bougainvillea_2x1", 6, 2),
            # Upper warm lit cantina windows, cantina sign & vertical blade sign
            p("la_win_casement_lit", 1, 3),
            p("la_sign_cantina_2x1", 2, 3),
            p("la_win_casement_lit", 4, 3),
            p("la_sign_vert_1x2", 7, 3),
            p("m082_awning_taqueria_2x1", 1, 5),
            p("la_awning_red_2x1", 6, 5),
            # Twin cantina entrances + warm tavern window
            p("m082_door_mezcal_cantina_2x1", 1, 6),
            p("la_win_arched", 4, 6),
            p("la_door_cantina_2x1", 6, 6),
        ],
    })

    # 6. Puebla baroque corner townhouse (10x10)
    buildings.append({
        "id": "m082_puebla_baroque_townhouse",
        "nameKo": "푸에블라 바로크 코너 타운하우스",
        "nameEn": "Puebla Baroque Corner Townhouse",
        "category": "residential",
        "style": "mx-puebla-baroque",
        "interior": "townhouse",
        "width": 10,
        "height": 10,
        "doorEvents": [
            {"x": 2, "y": 9, "w": 2, "h": 1},
            {"x": 7, "y": 9, "w": 1, "h": 1},
        ],
        "tags": [*MX_BASE_TAGS, "푸에블라", "바로크", "코너타운하우스", "식민지주택", "발코니", "puebla", "baroque", "townhouse", "corner"],
        "stamps": [
            # Left tall 3-story Puebla brick & sandstone baroque corner block (x=0..6, y=0..10)
            deck("la_deck_terra", 0, 0, 6, 2),
            *wall_rows("gl_wall_sandstone", 0, 2, 7, 6, ground_row=False),
            *wall_rows("la_wall_brick", 0, 7, 10, 6, ground_row=True),
            # Right stepped 2-story ochre residential wing (x=6..10, y=2..10)
            *sloped_roof("la_roof_terra", 6, 2, 4, 2),
            *wall_rows("la_wall_yellow", 6, 4, 10, 4, ground_row=True),
            # Grounded baroque crest & terracotta rooftop tank
            p("m082_prop_baroque_crest_2x1", 2, 1),
            p("la_prop_tinaco_1x1", 1, 0),
            # Rhythmic 3rd-floor & 2nd-floor wrought-iron Juliet balconies
            p("m082_win_juliet_talavera_1x1", 1, 3),
            p("la_win_colonial_balc", 3, 3),
            p("m082_win_juliet_talavera_1x1", 4, 3),
            p("la_win_colonial_balc", 1, 5),
            p("m082_win_juliet_talavera_1x1", 3, 5),
            p("la_win_colonial_balc", 4, 5),
            p("m082_win_juliet_talavera_1x1", 7, 5),
            p("la_win_arched", 8, 5),
            p("la_prop_bougainvillea_2x1", 7, 7),
            # Ground-floor grand colonial portón, arched window & residential side door
            p("la_win_arched", 1, 9),
            p("la_door_colonial_2x1", 2, 9),
            p("la_win_arched", 4, 9),
            p("la_door_house_1x1", 7, 9),
            p("la_win_casement_lit", 8, 9),
        ],
    })

    # 7. Colonial panadería dulce bakery (8x7)
    buildings.append({
        "id": "m082_panaderia_dulce_colonial",
        "nameKo": "식민지 아치 파나데리아 빵집",
        "nameEn": "Colonial Arch Panaderia Bakery",
        "category": "cafe",
        "style": "mx-colonial-panaderia",
        "interior": "bakery",
        "width": 8,
        "height": 7,
        "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}],
        "tags": [*MX_BASE_TAGS, "파나데리아", "빵집", "판둘세", "베이커리", "카페", "panaderia", "bakery", "pan-dulce", "cafe"],
        "stamps": [
            # Upper ochre bakehouse with barrel terracotta roof (x=0..5, y=0..7)
            *sloped_roof("la_roof_terra", 0, 0, 5, 2),
            *wall_rows("la_wall_yellow", 0, 2, 5, 5, ground_row=False),
            *wall_rows("gl_wall_civic_white", 0, 5, 7, 5, ground_row=True),
            # Stepped right veranda pastry wing (x=5..8, y=1..7)
            deck("la_deck_terra", 5, 1, 3, 2),
            *wall_rows("la_wall_yellow", 5, 3, 5, 3, ground_row=False),
            *wall_rows("gl_wall_civic_white", 5, 5, 7, 3, ground_row=True),
            # Bougainvillea cascading over veranda terrace
            p("la_prop_bougainvillea_2x1", 5, 2),
            # Upper arched bakery residence windows
            p("la_win_arched", 1, 3),
            p("m082_win_juliet_talavera_1x1", 3, 3),
            p("la_win_casement_lit", 6, 3),
            # Festive bakery awnings over entrance & warm pastry display vitrines (no seam crossing)
            p("m082_awning_taqueria_2x1", 1, 5),
            p("la_awning_orange_2x1", 5, 5),
            p("la_door_cantina_2x1", 1, 6),
            p("la_win_casement_lit", 3, 6),
            p("la_win_shop_2x1", 5, 6),
        ],
    })

    # 8. San Miguel de Allende bell-gable patio casa (12x10)
    buildings.append({
        "id": "m082_san_miguel_bellgable_casa",
        "nameKo": "산미겔 데 아옌데 종탑 파티오 저택",
        "nameEn": "San Miguel de Allende Bell-Gable Patio Casa",
        "category": "residential",
        "style": "mx-san-miguel-colonial",
        "interior": "patio_mansion",
        "width": 12,
        "height": 10,
        "doorEvents": [
            {"x": 5, "y": 9, "w": 2, "h": 1},
            {"x": 9, "y": 9, "w": 2, "h": 1},
        ],
        "tags": [*MX_BASE_TAGS, "산미겔데아옌데", "종탑", "에스파다냐", "파티오저택", "식민지건축", "san-miguel", "bell-gable", "espadana", "patio-casa"],
        "stamps": [
            # Tall central terracotta & sandstone mission bell-gable block (x=4..8, y=0..10)
            deck("la_deck_terra", 4, 0, 4, 3),
            *wall_rows("la_wall_pink", 4, 3, 10, 4, ground_row=True),
            # Left stepped ochre colonial wing (x=0..4, y=2..10)
            *sloped_roof("la_roof_terra", 0, 2, 4, 2),
            *wall_rows("la_wall_yellow", 0, 4, 10, 4, ground_row=True),
            # Right stepped terracotta patio gallery wing (x=8..12, y=2..10)
            *sloped_roof("la_roof_terra", 8, 2, 4, 2),
            *wall_rows("la_wall_brick", 8, 4, 10, 4, ground_row=True),
            # Grounded mission bell gable (espadaña) centered symmetrically on 4-wide deck
            p("la_prop_bellgable_2x2", 5, 0),
            # Upper Juliet balconies & bougainvillea
            p("m082_win_juliet_talavera_1x1", 5, 4),
            p("m082_win_juliet_talavera_1x1", 6, 4),
            p("la_win_colonial_balc", 1, 5),
            p("la_win_colonial_balc", 2, 5),
            p("la_win_colonial_balc", 9, 5),
            p("la_win_colonial_balc", 10, 5),
            p("la_prop_bougainvillea_2x1", 5, 6),
            p("la_win_arched", 1, 7),
            p("la_win_casement_lit", 2, 7),
            p("la_win_casement_lit", 9, 7),
            p("la_win_arched", 10, 7),
            # Ground floor: courtyard fountain alcove + Talavera arch entry + colonial carriage portón
            p("m082_prop_patio_fountain_2x1", 1, 9),
            p("m082_door_talavera_arch_2x1", 5, 9),
            p("la_door_colonial_2x1", 9, 9),
        ],
    })

    # 9. Coyoacán cobalt-blue artist studio patio house (9x7)
    buildings.append({
        "id": "m082_frida_blue_studio_house",
        "nameKo": "코요아칸 코발트블루 화가 파티오 주택",
        "nameEn": "Coyoacan Cobalt-Blue Artist Studio Patio House",
        "category": "residential",
        "style": "mx-coyoacan-cobalt",
        "interior": "artist_studio",
        "width": 9,
        "height": 7,
        "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}],
        "tags": [*MX_BASE_TAGS, "코요아칸", "코발트블루", "화가작업실", "파티오주택", "중정", "coyoacan", "cobalt-blue", "artist-house", "studio"],
        "stamps": [
            # Tall left cobalt-teal studio wing with north-light skylight (x=0..5, y=0..7)
            deck("la_deck_terra", 0, 0, 5, 2),
            *wall_rows("la_wall_teal", 0, 2, 7, 5, ground_row=True),
            # Right stepped courtyard garden wing (x=5..9, y=1..7)
            deck("la_deck_terra", 5, 1, 4, 2),
            *wall_rows("la_wall_teal", 5, 3, 7, 4, ground_row=True),
            # Grounded skylight, baroque crest & bougainvillea on solid terrace cells
            p("gl_prop_skylight_2x1", 1, 0),
            p("m082_prop_baroque_crest_2x1", 2, 1),
            p("la_prop_bougainvillea_2x1", 6, 2),
            # Upper studio windows & Juliet balcony
            p("m082_win_juliet_talavera_1x1", 1, 3),
            p("la_win_casement_lit", 3, 3),
            p("la_win_arched", 6, 4),
            p("la_win_casement_lit", 7, 4),
            # Ground floor Talavera portal + courtyard fountain & agave planters
            p("m082_door_talavera_arch_2x1", 1, 6),
            p("la_win_arched", 3, 6),
            p("m082_prop_patio_fountain_2x1", 6, 6),
        ],
    })

    # 10. CDMX Roma Norte courtyard boutique townhouse (10x9)
    buildings.append({
        "id": "m082_roma_norte_boutique_patio",
        "nameKo": "로마 노르테 파티오 부티크 상가",
        "nameEn": "Roma Norte Courtyard Boutique Townhouse",
        "category": "commercial",
        "style": "mx-roma-eclectic",
        "interior": "boutique",
        "width": 10,
        "height": 9,
        "doorEvents": [
            {"x": 1, "y": 8, "w": 2, "h": 1},
            {"x": 7, "y": 8, "w": 2, "h": 1},
        ],
        "tags": [*MX_BASE_TAGS, "로마노르테", "멕시코시티", "부티크", "파티오상가", "편집숍", "roma-norte", "cdmx", "boutique", "courtyard-shop"],
        "stamps": [
            # Left stepped limewash gallery pavilion (x=0..6, y=0..9)
            deck("gl_deck_sand", 0, 0, 6, 2),
            *wall_rows("gl_wall_civic_white", 0, 2, 9, 6, ground_row=True),
            # Right Rosa Mexicano boutique annex (x=6..10, y=2..9)
            deck("la_deck_terra", 6, 2, 4, 2),
            *wall_rows("la_wall_pink", 6, 4, 9, 4, ground_row=True),
            # Grounded baroque crest, skylight & bougainvillea terrace
            p("gl_prop_skylight_2x1", 2, 0),
            p("m082_prop_baroque_crest_2x1", 2, 1),
            p("la_prop_bougainvillea_2x1", 7, 3),
            # Upper colonial balconies & tall arched gallery windows
            p("m082_win_juliet_talavera_1x1", 1, 3),
            p("la_win_colonial_balc", 3, 3),
            p("m082_win_juliet_talavera_1x1", 4, 3),
            p("la_win_arched", 1, 5),
            p("la_win_casement_lit", 3, 5),
            p("la_win_arched", 4, 5),
            p("la_win_colonial_balc", 7, 5),
            p("la_win_casement_lit", 8, 5),
            p("la_awning_teal_2x1", 1, 7),
            p("la_awning_orange_2x1", 4, 7),
            # Ground floor boutique entrances & display vitrine
            p("m082_door_talavera_arch_2x1", 1, 8),
            p("la_win_shop_2x1", 4, 8),
            p("la_door_glass_2x1", 7, 8),
        ],
    })

    # 11. Guadalajara arched tequila cantina (11x8)
    buildings.append({
        "id": "m082_guadalajara_tequila_cantina",
        "nameKo": "과달라하라 아치 테킬라 칸티나",
        "nameEn": "Guadalajara Arched Tequila Cantina",
        "category": "restaurant",
        "style": "mx-guadalajara-cantina",
        "interior": "cantina",
        "width": 11,
        "height": 8,
        "doorEvents": [
            {"x": 5, "y": 7, "w": 2, "h": 1},
            {"x": 8, "y": 7, "w": 2, "h": 1},
        ],
        "tags": [*MX_BASE_TAGS, "과달라하라", "테킬라", "칸티나", "전통주점", "식당", "guadalajara", "tequila", "cantina", "restaurant"],
        "stamps": [
            # Tall central 4-wide ochre cantina pavilion (x=4..8, y=0..8)
            deck("la_deck_terra", 4, 0, 4, 2),
            *wall_rows("la_wall_yellow", 4, 2, 8, 4, ground_row=True),
            # Left stepped red-brick patio wing (x=0..4, y=2..8)
            *sloped_roof("la_roof_terra", 0, 2, 4, 2),
            *wall_rows("la_wall_brick", 0, 4, 8, 4, ground_row=True),
            # Right stepped terracotta tavern annex (x=8..11, y=2..8)
            *sloped_roof("la_roof_terra", 8, 2, 3, 2),
            *wall_rows("la_wall_brick", 8, 4, 8, 3, ground_row=True),
            # Grounded baroque crest & solar heater centered on 4-wide central parapet
            p("m082_prop_baroque_crest_2x1", 5, 1),
            p("la_prop_solar_2x1", 5, 0),
            # Upper fiesta signboard, balconies & warm tavern lighting
            p("la_win_colonial_balc", 5, 3),
            p("la_win_colonial_balc", 6, 3),
            p("la_sign_cantina_2x1", 5, 5),
            p("la_win_casement_lit", 1, 5),
            p("la_win_casement_lit", 2, 5),
            p("la_win_casement_lit", 9, 5),
            p("m082_awning_taqueria_2x1", 5, 6),
            p("la_awning_red_2x1", 8, 6),
            # Ground-floor courtyard fountain + twin swinging cantina doorways
            p("m082_prop_patio_fountain_2x1", 1, 7),
            p("m082_door_mezcal_cantina_2x1", 5, 7),
            p("la_door_cantina_2x1", 8, 7),
        ],
    })

    # 12. Al Pastor street taquería stand-shop (6x5)
    buildings.append({
        "id": "m082_al_pastor_street_taqueria",
        "nameKo": "알파스토르 거리 타케리아 상점",
        "nameEn": "Al Pastor Street Taqueria Shop",
        "category": "restaurant",
        "style": "mx-street-taqueria",
        "interior": "taqueria",
        "width": 6,
        "height": 5,
        "doorEvents": [{"x": 1, "y": 4, "w": 2, "h": 1}],
        "tags": [*MX_BASE_TAGS, "알파스토르", "타케리아", "타코", "소형상점", "분식", "al-pastor", "taqueria", "street-food", "small-shop"],
        "stamps": [
            # Left concrete azotea kitchen block (x=0..4, y=0..5)
            deck("la_deck_conc", 0, 0, 4, 2),
            *wall_rows("la_wall_pink", 0, 2, 5, 4, ground_row=True),
            # Right red corrugated-tin trompo grill lean-to (x=4..6, y=1..5)
            *sloped_roof("la_roof_tin_red", 4, 1, 2, 2),
            *wall_rows("la_wall_yellow", 4, 3, 5, 2, ground_row=True),
            # Grounded tinaco water tank on roof deck
            p("la_prop_tinaco_1x1", 2, 0),
            # Festive fascia signboard, papel-picado awning, open shutter & counter windows (no seam crossing)
            p("la_sign_cantina_2x1", 1, 2),
            p("m082_awning_taqueria_2x1", 1, 3),
            p("la_door_shutter_2x1", 1, 4),
            p("la_win_casement_lit", 3, 4),
            p("la_win_arched", 4, 4),
        ],
    })

    # 13. Puebla Talavera tile gallery & atelier (12x9)
    buildings.append({
        "id": "m082_puebla_tile_gallery_house",
        "nameKo": "푸에블라 탈라베라 타일 전시·공방관",
        "nameEn": "Puebla Talavera Tile Gallery & Atelier",
        "category": "commercial",
        "style": "mx-puebla-talavera",
        "interior": "tile_gallery",
        "width": 12,
        "height": 9,
        "doorEvents": [
            {"x": 5, "y": 8, "w": 2, "h": 1},
            {"x": 9, "y": 8, "w": 2, "h": 1},
        ],
        "tags": [*MX_BASE_TAGS, "푸에블라", "탈라베라", "타일전시관", "공방", "갤러리", "puebla", "talavera", "tile-gallery", "atelier"],
        "stamps": [
            # Left taller cobalt-teal dome showroom pavilion (x=0..4, y=0..9)
            deck("la_deck_terra", 0, 0, 4, 3),
            *wall_rows("la_wall_teal", 0, 3, 9, 4, ground_row=True),
            # Central baroque sandstone gallery wing (x=4..8, y=1..9)
            deck("gl_deck_sand", 4, 1, 4, 2),
            *wall_rows("gl_wall_sandstone", 4, 3, 9, 4, ground_row=True),
            # Right terracotta clay-roof firing workshop wing (x=8..12, y=2..9)
            *sloped_roof("la_roof_terra", 8, 2, 4, 2),
            *wall_rows("la_wall_brick", 8, 4, 9, 4, ground_row=True),
            # Grounded ceramic dome + baroque parapet crest
            p("gl_prop_dome_2x2", 1, 0),
            p("m082_prop_baroque_crest_2x1", 5, 2),
            # Upper Talavera balconies & arched gallery windows
            p("m082_win_juliet_talavera_1x1", 1, 4),
            p("m082_win_juliet_talavera_1x1", 2, 4),
            p("la_win_arched", 5, 4),
            p("la_win_arched", 6, 4),
            p("la_win_casement_lit", 9, 5),
            p("la_win_casement_lit", 10, 5),
            p("la_prop_bougainvillea_2x1", 1, 6),
            p("la_awning_teal_2x1", 5, 7),
            # Ground floor courtyard fountain + Talavera arch portal + workshop shutter
            p("m082_prop_patio_fountain_2x1", 1, 8),
            p("m082_door_talavera_arch_2x1", 5, 8),
            p("gl_door_souq_2x1", 9, 8),
        ],
    })

    # 14. Mérida Yucatán colonial casona (10x8)
    buildings.append({
        "id": "m082_merida_colonial_casona",
        "nameKo": "메리다 유카탄 식민지 카소나 주택",
        "nameEn": "Merida Yucatan Colonial Casona Residence",
        "category": "residential",
        "style": "mx-merida-casona",
        "interior": "casona",
        "width": 10,
        "height": 8,
        "doorEvents": [{"x": 2, "y": 7, "w": 2, "h": 1}],
        "tags": [*MX_BASE_TAGS, "메리다", "유카탄", "카소나", "식민지주택", "파티오", "merida", "yucatan", "casona", "colonial-house"],
        "stamps": [
            # Left high-ceilinged limewash main casona (x=0..6, y=0..8)
            deck("la_deck_terra", 0, 0, 6, 2),
            *wall_rows("gl_wall_civic_white", 0, 2, 8, 6, ground_row=True),
            # Right stepped shaded veranda wing (x=6..10, y=2..8)
            *sloped_roof("la_roof_terra", 6, 2, 4, 2),
            *wall_rows("la_wall_teal", 6, 4, 8, 4, ground_row=True),
            # Grounded baroque crest & rooftop solar heater
            p("la_prop_solar_2x1", 1, 0),
            p("m082_prop_baroque_crest_2x1", 2, 1),
            # Tall colonial arched windows, Juliet balconies & lush bougainvillea
            p("la_win_colonial_balc", 1, 3),
            p("m082_win_juliet_talavera_1x1", 3, 3),
            p("la_win_colonial_balc", 4, 3),
            p("la_win_arched", 7, 5),
            p("la_win_casement_lit", 8, 5),
            p("la_prop_bougainvillea_2x1", 2, 5),
            # Ground-floor carved portón + courtyard wall fountain
            p("la_win_arched", 1, 7),
            p("la_door_colonial_2x1", 2, 7),
            p("la_win_arched", 4, 7),
            p("m082_prop_patio_fountain_2x1", 7, 7),
        ],
    })

    # 15. Guanajuato hillside alley casa (5x7)
    buildings.append({
        "id": "m082_guanajuato_alley_casa",
        "nameKo": "과나후아토 골목 테라스 주택",
        "nameEn": "Guanajuato Hillside Alley Townhouse",
        "category": "residential",
        "style": "mx-guanajuato-alley",
        "interior": "townhouse",
        "width": 5,
        "height": 7,
        "doorEvents": [{"x": 1, "y": 6, "w": 1, "h": 1}],
        "tags": [*MX_BASE_TAGS, "과나후아토", "골목주택", "협소주택", "발코니", "guanajuato", "alley-house", "narrow-townhouse"],
        "stamps": [
            # Compact 2-story ochre & brick Guanajuato vertical townhouse (x=0..5, y=0..7)
            deck("la_deck_terra", 0, 0, 5, 2),
            *wall_rows("la_wall_yellow", 0, 2, 5, 5, ground_row=False),
            *wall_rows("la_wall_brick", 0, 5, 7, 5, ground_row=True),
            # Grounded rooftop tinaco & bougainvillea on solid terrace
            p("la_prop_tinaco_1x1", 3, 0),
            p("la_prop_bougainvillea_2x1", 1, 1),
            # Upper Juliet balconies + ground floor residential door & lit window
            p("m082_win_juliet_talavera_1x1", 1, 3),
            p("la_win_colonial_balc", 3, 3),
            p("la_door_house_1x1", 1, 6),
            p("la_win_casement_lit", 3, 6),
        ],
    })

    # 16. Neighborhood tortillería & abarrotes shop (7x6)
    buildings.append({
        "id": "m082_mercado_tortilleria_shop",
        "nameKo": "동네 토르티야 공방·식료품 상점",
        "nameEn": "Neighborhood Tortilleria & Abarrotes Shop",
        "category": "commercial",
        "style": "mx-neighborhood-tienda",
        "interior": "grocery",
        "width": 7,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
        "tags": [*MX_BASE_TAGS, "토르티야", "식료품점", "동네상점", "티엔다", "tortilleria", "abarrotes", "tienda", "grocery"],
        "stamps": [
            # Left concrete azotea tienda block (x=0..4, y=0..6)
            deck("la_deck_conc", 0, 0, 4, 2),
            *wall_rows("la_wall_pink", 0, 2, 6, 4, ground_row=True),
            # Right blue tin-roof nixtamal mill shed (x=4..7, y=1..6)
            *sloped_roof("la_roof_tin_blue", 4, 1, 3, 2),
            *wall_rows("la_wall_brick", 4, 3, 6, 3, ground_row=True),
            # Grounded tinaco + rooftop HVAC on concrete slab
            p("la_prop_tinaco_1x1", 1, 0),
            p("la_prop_hvac", 2, 0),
            # Upper windows & vertical tienda sign
            p("la_win_casement_lit", 1, 3),
            p("la_win_casement", 2, 3),
            p("la_sign_vert_1x2", 5, 3),
            # Festive awnings + shop shutter + storefront display window
            p("m082_awning_taqueria_2x1", 1, 4),
            p("la_door_shutter_2x1", 1, 5),
            p("la_win_shop_2x1", 4, 5),
        ],
    })

    # 17. Oaxaca traditional chocolate & coffee roastery cafe (8x8)
    buildings.append({
        "id": "m082_chocolate_cafe_oaxaca",
        "nameKo": "오아하카 전통 초콜릿·카페 공방",
        "nameEn": "Oaxaca Traditional Chocolate & Coffee Cafe",
        "category": "cafe",
        "style": "mx-oaxaca-cafe",
        "interior": "cafe",
        "width": 8,
        "height": 8,
        "doorEvents": [{"x": 1, "y": 7, "w": 2, "h": 1}],
        "tags": [*MX_BASE_TAGS, "오아하카", "초콜릿", "카카오", "카페", "로스터리", "oaxaca", "chocolate", "cacao", "cafe", "roastery"],
        "stamps": [
            # Left taller cacao roasting loft (x=0..4, y=0..8)
            deck("la_deck_terra", 0, 0, 4, 2),
            *wall_rows("la_wall_brick", 0, 2, 8, 4, ground_row=True),
            # Right barrel clay-roof ochre cafe veranda (x=4..8, y=1..8)
            *sloped_roof("la_roof_terra", 4, 1, 4, 2),
            *wall_rows("la_wall_yellow", 4, 3, 8, 4, ground_row=True),
            # Grounded skylight on roasting loft roof
            p("gl_prop_skylight_2x1", 1, 0),
            # Upper Juliet balcony, arched windows & projecting vertical cafe sign
            p("m082_win_juliet_talavera_1x1", 1, 3),
            p("la_win_casement_lit", 2, 3),
            p("la_win_arched", 5, 4),
            p("la_sign_vert_1x2", 6, 4),
            p("la_prop_bougainvillea_2x1", 1, 5),
            # Cafe awnings + swinging cantina-cafe entrance + warm pastry/cacao display window
            p("la_awning_red_2x1", 1, 6),
            p("la_awning_orange_2x1", 4, 6),
            p("m082_door_mezcal_cantina_2x1", 1, 7),
            p("la_win_shop_2x1", 4, 7),
        ],
    })

    # 18. Colonial patio posada boutique inn (12x10)
    buildings.append({
        "id": "m082_posada_patio_inn",
        "nameKo": "식민지 중정 포사다 부티크 여관",
        "nameEn": "Colonial Patio Posada Boutique Inn",
        "category": "hotel",
        "style": "mx-colonial-posada",
        "interior": "hotel",
        "width": 12,
        "height": 10,
        "doorEvents": [
            {"x": 5, "y": 9, "w": 2, "h": 1},
            {"x": 9, "y": 9, "w": 2, "h": 1},
        ],
        "tags": [*MX_BASE_TAGS, "포사다", "부티크호텔", "여관", "중정호텔", "숙박", "posada", "boutique-hotel", "inn", "courtyard-hotel"],
        "stamps": [
            # Twin flanking 3-story Rosa Mexicano guestroom towers (x=0..4 and x=8..12, y=0..10)
            *sloped_roof("la_roof_terra", 0, 0, 4, 2),
            *wall_rows("la_wall_pink", 0, 2, 10, 4, ground_row=True),
            *sloped_roof("la_roof_terra", 8, 0, 4, 2),
            *wall_rows("la_wall_pink", 8, 2, 10, 4, ground_row=True),
            # Recessed central sandstone courtyard lobby block (x=4..8, y=1..10)
            deck("la_deck_terra", 4, 1, 4, 2),
            *wall_rows("gl_wall_sandstone", 4, 3, 10, 4, ground_row=True),
            # Grounded baroque crest crowning central lobby parapet
            p("m082_prop_baroque_crest_2x1", 5, 2),
            # Multi-tier guestroom Juliet balconies & cascading bougainvillea
            p("m082_win_juliet_talavera_1x1", 1, 3),
            p("la_win_colonial_balc", 2, 3),
            p("la_win_colonial_balc", 9, 3),
            p("m082_win_juliet_talavera_1x1", 10, 3),
            p("la_win_arched", 5, 4),
            p("la_win_arched", 6, 4),
            p("la_win_colonial_balc", 1, 6),
            p("m082_win_juliet_talavera_1x1", 2, 6),
            p("la_prop_bougainvillea_2x1", 5, 6),
            p("m082_win_juliet_talavera_1x1", 9, 6),
            p("la_win_colonial_balc", 10, 6),
            # Ground-floor courtyard fountain + central Talavera lobby arch + carriage gate
            p("m082_prop_patio_fountain_2x1", 1, 9),
            p("m082_door_talavera_arch_2x1", 5, 9),
            p("la_door_colonial_2x1", 9, 9),
        ],
    })

    # 19. Mariachi plaza 2-story corner cantina (10x8)
    buildings.append({
        "id": "m082_mariachi_plaza_cantina",
        "nameKo": "마리아치 광장 2층 코너 칸티나",
        "nameEn": "Mariachi Plaza 2-Story Corner Cantina",
        "category": "restaurant",
        "style": "mx-plaza-cantina",
        "interior": "cantina",
        "width": 10,
        "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 7, "y": 7, "w": 2, "h": 1},
        ],
        "tags": [*MX_BASE_TAGS, "마리아치", "광장", "칸티나", "타케리아", "라이브바", "mariachi", "plaza", "cantina", "music-bar"],
        "stamps": [
            # Left 2-story ochre festive cantina hall (x=0..6, y=0..8)
            *sloped_roof("la_roof_terra", 0, 0, 6, 2),
            *wall_rows("la_wall_yellow", 0, 2, 8, 6, ground_row=True),
            # Right stepped cobalt-teal music terrace wing (x=6..10, y=1..8)
            deck("la_deck_terra", 6, 1, 4, 2),
            *wall_rows("la_wall_teal", 6, 3, 8, 4, ground_row=True),
            # Grounded baroque crest & bougainvillea on right terrace parapet
            p("m082_prop_baroque_crest_2x1", 7, 2),
            p("la_prop_bougainvillea_2x1", 7, 1),
            # Upper Juliet balconies, cantina signboard & vertical neon-style blade sign
            p("m082_win_juliet_talavera_1x1", 1, 3),
            p("la_sign_cantina_2x1", 2, 3),
            p("la_win_colonial_balc", 4, 3),
            p("la_win_casement_lit", 7, 4),
            p("la_sign_vert_1x2", 8, 4),
            p("m082_awning_taqueria_2x1", 1, 6),
            p("la_awning_orange_2x1", 3, 6),
            p("la_awning_red_2x1", 7, 6),
            # Ground-floor swinging mezcal cantina doors, live-music bar window & patio entry
            p("m082_door_mezcal_cantina_2x1", 1, 7),
            p("la_win_shop_2x1", 3, 7),
            p("la_door_cantina_2x1", 7, 7),
        ],
    })

    # 20. Zócalo historic center baroque arcade townhouse (12x10)
    buildings.append({
        "id": "m082_zocalo_baroque_arcade",
        "nameKo": "소칼로 바로크 아케이드 상업 저택",
        "nameEn": "Zocalo Baroque Arcade Commercial Mansion",
        "category": "commercial",
        "style": "mx-zocalo-baroque",
        "interior": "arcade_hall",
        "width": 12,
        "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 5, "y": 9, "w": 2, "h": 1},
            {"x": 9, "y": 9, "w": 2, "h": 1},
        ],
        "tags": [*MX_BASE_TAGS, "소칼로", "멕시코시티", "바로크", "아케이드", "역사지구", "상업저택", "zocalo", "cdmx", "baroque", "arcade", "historic-center"],
        "stamps": [
            # Tall central 3-story sandstone dome pavilion (x=4..8, y=0..10)
            deck("gl_deck_sand", 4, 0, 4, 3),
            *wall_rows("gl_wall_sandstone", 4, 3, 10, 4, ground_row=True),
            # Left stepped terracotta brick commercial arcade wing (x=0..4, y=2..10)
            deck("la_deck_terra", 0, 2, 4, 2),
            *wall_rows("la_wall_brick", 0, 4, 10, 4, ground_row=True),
            # Right stepped ochre baroque commercial wing (x=8..12, y=2..10)
            deck("la_deck_terra", 8, 2, 4, 2),
            *wall_rows("la_wall_yellow", 8, 4, 10, 4, ground_row=True),
            # Grounded central colonial cupola dome + flanking baroque parapet crests
            p("gl_prop_dome_2x2", 5, 0),
            p("m082_prop_baroque_crest_2x1", 1, 3),
            p("m082_prop_baroque_crest_2x1", 9, 3),
            # Multi-story rhythmic Juliet balconies & colonial arched windows
            p("m082_win_juliet_talavera_1x1", 5, 4),
            p("m082_win_juliet_talavera_1x1", 6, 4),
            p("la_win_colonial_balc", 1, 5),
            p("la_win_colonial_balc", 2, 5),
            p("la_win_colonial_balc", 9, 5),
            p("la_win_colonial_balc", 10, 5),
            p("la_win_arched", 5, 6),
            p("la_win_arched", 6, 6),
            p("la_win_casement_lit", 1, 7),
            p("la_win_casement_lit", 2, 7),
            p("la_win_casement_lit", 9, 7),
            p("la_win_casement_lit", 10, 7),
            # Festive awnings above lateral arcade shops
            p("la_awning_teal_2x1", 1, 8),
            p("m082_awning_taqueria_2x1", 9, 8),
            # Triple historic arcade entrances: colonial portón + central Talavera arch + mezcal cantina
            p("la_door_colonial_2x1", 1, 9),
            p("m082_door_talavera_arch_2x1", 5, 9),
            p("m082_door_mezcal_cantina_2x1", 9, 9),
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
