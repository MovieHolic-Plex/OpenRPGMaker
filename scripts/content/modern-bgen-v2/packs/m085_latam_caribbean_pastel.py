"""Pack `m085_latam_caribbean_pastel` — 카리브해 카르타헤나·하바나·산후안 파스텔 식민지 아케이드·호텔·바 20종 (Global Modern 2,000).

Generates 6 bespoke 16px modular architectural parts (`m085_*`) into:
  tiledata/modern-city/global2000/packs/m085_latam_caribbean_pastel/parts/
and compiles 20 distinct Cartagena de Indias, Old Havana (Habana Vieja), and Old San Juan
pastel turquoise, ochre, and coral colonial arcade mansions, boutique hotels, salsa/rum bars,
cigar/craft ateliers, and courtyard guesthouses via `build_modern_pack(...)` into:
  tiledata/modern-city/global2000/packs/m085_latam_caribbean_pastel/

Strict guarantees:
  - Locked `fable-city.json` palette (pv=0, av=0, #000000=0px, pixelDiff=0, dark0Ratio<=0.32)
  - Single 8-connected component on every bespoke part; zero floating islands on buildings
  - >= 2 roof rows on every volume; grounded rooftop props only on solid roof deck cells
  - Zero opening overlaps; flush bottom-row `doorEvents` matching every entrance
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

PACK_ID = "m085_latam_caribbean_pastel"
PACK_CODE = "m085"
REGION = "latam"
PACK_TITLE = "카리브해 카르타헤나·하바나·산후안 파스텔 식민지 아케이드·호텔·바 20종"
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
# 6 Bespoke Caribbean Colonial Modular Parts (`m085_*`)
# ---------------------------------------------------------------------------

def make_m085_balc_cartagena_2x1() -> Image.Image:
    """32x16 Cartagena carved mahogany wooden balcony draped in vibrant bougainvillea."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    wd_out = rc("wood", 1)
    wd_dk = rc("wood", 2)
    wd_md = rc("wood", 4)
    cd_md = rc("cedar", 3)
    cd_hi = rc("cedar", 5)
    cd_lt = rc("cedar", 6)
    cr_md = rc("cream", 4)
    cr_hi = rc("cream", 6)
    gl_dk = rc("glass", 1)
    gl_md = rc("glass", 3)
    gl_hi = rc("glass", 5)
    yl_hi = rc("yellow", 5)
    fg_dk = rc("foliage", 2)
    fg_md = rc("foliage", 3)
    fg_hi = rc("foliage", 5)
    pk_lo = rc("pink", 2)
    pk_md = rc("pink", 4)
    pk_hi = rc("pink", 5)
    rd_md = rc("red", 3)

    # 1. Carved wooden balcony hood & recessed French double doors behind railing (y=0..9)
    _fill(im, 4, 0, 28, 2, wd_out)
    _fill(im, 5, 0, 27, 1, cd_hi)
    _fill(im, 5, 1, 27, 2, cd_md)
    # Recessed door jambs & open louvered shutters (x=5..27, y=2..8)
    _fill(im, 5, 2, 27, 8, wd_out)
    # Left & right open louvered wooden shutters
    for sx0 in (6, 23):
        _fill(im, sx0, 2, sx0 + 3, 8, wd_dk)
        for sy in (3, 5, 7):
            _fill(im, sx0, sy, sx0 + 3, sy + 1, cd_md)
            _set(im, sx0, sy, cd_hi)
    # Twin tall colonial glass French doors with warm interior glow hint
    _fill(im, 10, 2, 22, 8, cr_hi)
    _fill(im, 11, 3, 15, 8, gl_md)
    _fill(im, 17, 3, 21, 8, gl_md)
    _fill(im, 11, 3, 15, 5, gl_dk)
    _fill(im, 17, 3, 21, 5, gl_dk)
    _set(im, 12, 6, gl_hi)
    _set(im, 18, 6, yl_hi)
    _set(im, 19, 5, gl_hi)
    _fill(im, 15, 2, 17, 8, cr_md)

    # 2. Projecting carved dark-cedar balustrade rail & turned spindles (x=1..31, y=7..13)
    _fill(im, 1, 7, 31, 9, wd_out)
    _fill(im, 2, 7, 30, 8, cd_lt)
    _fill(im, 2, 8, 30, 9, cd_md)
    # Balustrade body with dark porch shadow depth + vertical turned spindles
    _fill(im, 2, 9, 30, 13, wd_out)
    for bx in range(3, 29, 2):
        _fill(im, bx, 9, bx + 1, 13, cd_hi if bx < 16 else cd_md)
        if bx + 1 < 29:
            _set(im, bx + 1, 10, wd_dk)
            _set(im, bx + 1, 11, wd_md)
    # Carved wooden corner posts
    for px in (2, 15, 28):
        _fill(im, px, 7, px + 2, 13, cd_md)
        _fill(im, px, 7, px + 1, 13, cd_hi)

    # 3. Heavy timber deck slab & projecting Cartagena corbel brackets (y=13..16)
    _fill(im, 1, 13, 31, 15, wd_out)
    _fill(im, 2, 13, 30, 14, cd_hi)
    _fill(im, 2, 14, 30, 15, wd_md)
    for cx in (3, 10, 20, 27):
        _fill(im, cx, 14, cx + 2, 16, wd_out)
        _set(im, cx, 15, cd_md)

    # 4. Lush cascading Cartagena magenta bougainvillea vines over both corners (connected!)
    vine_patches = [
        # Left abundant drape (x=1..9, y=5..14)
        (1, 7, 6, 12),
        (2, 6, 8, 11),
        (3, 10, 9, 13),
        (4, 12, 8, 14),
        # Right lush drape (x=23..31, y=5..14)
        (24, 6, 30, 11),
        (26, 7, 31, 12),
        (23, 10, 29, 13),
        (25, 12, 28, 14),
    ]
    for x0, y0, x1, y1 in vine_patches:
        for y in range(y0, y1):
            for x in range(x0, x1):
                col = fg_hi if (x + y) % 3 == 0 else (fg_md if (x + y) % 3 == 1 else fg_dk)
                _set(im, x, y, col)
    # Vibrant magenta-pink & ruby blossoms clustered along the vines
    blossoms = [
        (2, 7), (4, 6), (6, 8), (3, 10), (5, 11), (6, 13),
        (25, 7), (28, 6), (29, 9), (26, 10), (24, 11), (26, 13),
    ]
    for bx, by in blossoms:
        _set(im, bx, by, pk_hi)
        _set(im, bx + 1, by, pk_md)
        _set(im, bx, by + 1, rd_md if (bx + by) % 2 == 0 else pk_lo)
    for cx, cy in ((4, 6), (5, 11), (28, 6), (26, 10)):
        _set(im, cx, cy, cr_hi)
    return im


def make_m085_win_mediopunto_1x1() -> Image.Image:
    """16x16 Havana stained-glass fanlight (`medio punto`) colonial arch window."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    cr_lo = rc("cream", 2)
    cr_md = rc("cream", 4)
    cr_hi = rc("cream", 5)
    cr_top = rc("cream", 6)
    st_lo = rc("stone", 1)
    st_md = rc("stone", 3)
    wd_out = rc("wood", 1)
    wd_md = rc("wood", 3)
    gl_dk = rc("glass", 1)
    gl_md = rc("glass", 3)
    gl_hi = rc("glass", 5)
    bl_hi = rc("blue", 4)
    yl_hi = rc("yellow", 5)
    rd_hi = rc("red", 4)
    tl_hi = rc("teal", 4)

    # 1. Sculpted cream neoclassical semicircular arch surround
    _fill(im, 4, 1, 12, 2, cr_top)
    _fill(im, 3, 2, 13, 4, cr_hi)
    _fill(im, 2, 4, 14, 13, cr_md)
    _fill(im, 2, 4, 3, 13, cr_top)   # sunlit left jamb
    _fill(im, 13, 4, 14, 13, cr_lo)  # shaded right jamb
    # Keystone cap at crown
    _fill(im, 7, 0, 9, 2, cr_top)
    _set(im, 8, 1, cr_md)

    # 2. Recessed dark wood arch frame (x=4..12, y=2..12)
    _fill(im, 5, 2, 11, 3, wd_out)
    _fill(im, 4, 3, 12, 12, wd_out)

    # 3. Polychrome Havana `medio punto` stained-glass fanlight (y=3..7)
    # Radial jewel wedges: cobalt blue, ruby red, golden yellow, Caribbean teal
    _set(im, 6, 3, bl_hi)
    _set(im, 7, 3, yl_hi)
    _set(im, 8, 3, yl_hi)
    _set(im, 9, 3, tl_hi)
    _set(im, 5, 4, bl_hi)
    _set(im, 6, 4, rd_hi)
    _set(im, 7, 4, wd_md)  # radial spoke
    _set(im, 8, 4, yl_hi)
    _set(im, 9, 4, rd_hi)
    _set(im, 10, 4, tl_hi)
    _set(im, 5, 5, rd_hi)
    _set(im, 6, 5, yl_hi)
    _set(im, 7, 5, bl_hi)
    _set(im, 8, 5, tl_hi)
    _set(im, 9, 5, yl_hi)
    _set(im, 10, 5, bl_hi)
    _set(im, 5, 6, tl_hi)
    _set(im, 6, 6, bl_hi)
    _set(im, 7, 6, rd_hi)
    _set(im, 8, 6, rd_hi)
    _set(im, 9, 6, tl_hi)
    _set(im, 10, 6, rd_hi)

    # Transom bar separating fanlight & lower casement (y=7)
    _fill(im, 4, 7, 12, 8, cr_top)

    # 4. Lower tall colonial casement panes (y=8..12)
    _fill(im, 5, 8, 11, 12, gl_md)
    _fill(im, 5, 8, 11, 9, gl_dk)
    _fill(im, 7, 8, 9, 12, wd_md)
    _set(im, 5, 10, gl_hi)
    _set(im, 6, 9, cr_top)
    _set(im, 9, 10, gl_hi)
    _set(im, 10, 11, gl_hi)

    # 5. Projecting cream & coral-stone sill ledge (y=12..15)
    _fill(im, 1, 12, 15, 13, cr_top)
    _fill(im, 1, 13, 15, 14, st_md)
    _fill(im, 2, 14, 14, 15, st_lo)
    return im


def make_m085_door_colonnade_2x1() -> Image.Image:
    """32x16 coral-stone twin-arch Havana/Cartagena colonnade porch portal (`portal`)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("stone", 1)
    st_md = rc("stone", 3)
    st_hi = rc("stone", 5)
    cr_lo = rc("cream", 2)
    cr_md = rc("cream", 4)
    cr_hi = rc("cream", 5)
    cr_top = rc("cream", 6)
    kn_md = rc("kinari", 3)
    kn_hi = rc("kinari", 5)
    wd_dk = rc("wood", 1)
    wd_md = rc("wood", 3)
    cd_hi = rc("cedar", 4)
    or_md = rc("orange", 3)
    or_hi = rc("orange", 4)
    yl_hi = rc("yellow", 5)
    ink = rc("ink", 1)

    # 1. Coral-limestone molded entablature cornice (y=0..3)
    _fill(im, 0, 0, 32, 3, st_out)
    _fill(im, 1, 0, 31, 1, cr_top)
    _fill(im, 1, 1, 31, 2, kn_hi)
    _fill(im, 1, 2, 31, 3, cr_md)

    # 2. Spandrel arch masonry frame across twin arcade bays (y=3..14)
    _fill(im, 1, 3, 31, 14, st_out)
    _fill(im, 2, 3, 30, 6, kn_hi)
    _fill(im, 2, 3, 30, 4, cr_top)

    # 3. Twin semicircular shaded arcade portico bays (left x=5..14, right x=18..27)
    for bx0, bx1 in ((5, 14), (18, 27)):
        # Arch curve opening
        _fill(im, bx0 + 2, 3, bx1 - 2, 4, ink)
        _fill(im, bx0 + 1, 4, bx1 - 1, 5, ink)
        _fill(im, bx0, 5, bx1, 14, wd_dk)
        # Warm evening arcade hallway glow inside arch
        _fill(im, bx0 + 1, 5, bx1 - 1, 10, or_md)
        _fill(im, bx0 + 2, 6, bx1 - 2, 9, or_hi)
        # Hanging wrought-iron colonial lantern at arch crown
        mid = (bx0 + bx1) // 2
        _set(im, mid, 4, ink)
        _fill(im, mid - 1, 5, mid + 1, 7, yl_hi)
        _set(im, mid, 7, or_hi)
        # Recessed inner wooden double door silhouette in shadow
        _fill(im, bx0 + 2, 9, bx1 - 2, 14, wd_md)
        _fill(im, mid, 9, mid + 1, 14, wd_dk)
        _set(im, bx0 + 3, 10, cd_hi)
        _set(im, bx1 - 4, 10, cd_hi)
        # Crisp sunlit cream arch voussoir rim
        _set(im, bx0 + 1, 3, cr_top)
        _set(im, bx0, 4, cr_top)
        _set(im, bx1 - 2, 3, cr_lo)
        _set(im, bx1 - 1, 4, cr_lo)

    # 4. Three Tuscan coral-stone columns (left x=2..5, center x=14..18, right x=27..30)
    cols = [(2, 5), (14, 18), (27, 30)]
    for cx0, cx1 in cols:
        _fill(im, cx0, 5, cx1, 14, cr_hi)
        _fill(im, cx0, 5, cx0 + 1, 14, cr_top)
        _fill(im, cx1 - 1, 5, cx1, 14, kn_md)
        # Molded capital & base plinth
        _fill(im, cx0, 5, cx1, 6, cr_top)
        _fill(im, cx0, 6, cx1, 7, st_md)
        _fill(im, cx0, 12, cx1, 14, st_hi)
        _fill(im, cx0, 13, cx1, 14, cr_lo)

    # 5. Grounded flush coral-limestone arcade step (y=14..16)
    _fill(im, 0, 14, 32, 16, st_out)
    _fill(im, 1, 14, 31, 15, cr_top)
    _fill(im, 1, 15, 31, 16, st_md)
    for sx in (6, 15, 25):
        _set(im, sx, 15, st_out)
    return im


def make_m085_door_louvered_2x1() -> Image.Image:
    """32x16 tropical Caribbean slatted louvered French double door (`persianas`) with stained transom."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("stone", 1)
    st_md = rc("stone", 3)
    cr_lo = rc("cream", 2)
    cr_md = rc("cream", 4)
    cr_top = rc("cream", 6)
    wd_out = rc("wood", 1)
    wd_dk = rc("wood", 2)
    wd_md = rc("wood", 3)
    cd_md = rc("cedar", 3)
    cd_hi = rc("cedar", 5)
    cd_lt = rc("cedar", 6)
    bl_hi = rc("blue", 4)
    yl_hi = rc("yellow", 5)
    rd_hi = rc("red", 4)
    tl_hi = rc("teal", 4)

    # 1. Cream molded colonial lintel & stucco surround (x=1..31, y=0..14)
    _fill(im, 1, 0, 31, 2, st_out)
    _fill(im, 2, 0, 30, 1, cr_top)
    _fill(im, 2, 1, 30, 2, cr_md)
    _fill(im, 2, 2, 30, 14, st_out)
    _fill(im, 3, 2, 5, 14, cr_top)
    _fill(im, 27, 2, 29, 14, cr_lo)

    # 2. Polychrome Caribbean stained-glass transom strip above doors (x=5..27, y=2..5)
    _fill(im, 5, 2, 27, 5, wd_out)
    transom_cols = [bl_hi, yl_hi, rd_hi, tl_hi, yl_hi, bl_hi, rd_hi, tl_hi, yl_hi, bl_hi]
    for i, col in enumerate(transom_cols):
        tx = 6 + i * 2
        _fill(im, tx, 3, tx + 2, 5, col)
        if i % 2 == 1:
            _set(im, tx, 3, cr_top)
    # Crisp transom divider rail
    _fill(im, 5, 5, 27, 6, cr_top)

    # 3. Twin slatted mahogany/cedar louvered French doors (x=5..27, y=6..14)
    _fill(im, 5, 6, 27, 14, wd_out)
    for lx0 in (6, 17):
        _fill(im, lx0, 6, lx0 + 9, 14, wd_md)
        # Upper slatted persiana louver section (y=7..12)
        for ly in range(7, 12):
            col = cd_hi if ly % 2 == 1 else wd_dk
            _fill(im, lx0 + 1, ly, lx0 + 8, ly + 1, col)
            if ly % 2 == 1:
                _set(im, lx0 + 1, ly, cd_lt)
        # Lower solid bevel panel (y=12..14)
        _fill(im, lx0 + 1, 12, lx0 + 8, 14, cd_md)
        _fill(im, lx0 + 1, 12, lx0 + 7, 13, cd_hi)
    # Center meeting stile & twin gleaming brass handles
    _fill(im, 15, 6, 17, 14, wd_out)
    _set(im, 14, 10, yl_hi)
    _set(im, 14, 11, cd_lt)
    _set(im, 17, 10, yl_hi)
    _set(im, 17, 11, cd_lt)

    # 4. Grounded flush limestone doorstep (y=14..16)
    _fill(im, 1, 14, 31, 16, st_out)
    _fill(im, 2, 14, 30, 15, cr_top)
    _fill(im, 2, 15, 30, 16, st_md)
    return im


def make_m085_prop_balustrade_2x1() -> Image.Image:
    """32x16 Havana/San Juan neoclassical pastel roof terrace balustrade with terracotta urns."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("stone", 1)
    st_md = rc("stone", 3)
    cr_lo = rc("cream", 2)
    cr_md = rc("cream", 4)
    cr_hi = rc("cream", 5)
    cr_top = rc("cream", 6)
    kn_md = rc("kinari", 3)
    kn_hi = rc("kinari", 5)
    rt_dk = rc("rooftile", 1)
    rt_md = rc("rooftile", 4)
    rt_hi = rc("rooftile", 5)
    fg_md = rc("foliage", 3)
    fg_hi = rc("foliage", 5)

    # 1. Grounded neoclassical stone plinth base rail (x=1..31, y=12..16)
    _fill(im, 1, 12, 31, 16, st_out)
    _fill(im, 2, 12, 30, 13, cr_top)
    _fill(im, 2, 13, 30, 15, cr_hi)
    _fill(im, 2, 15, 30, 16, st_md)

    # 2. Horizontal top balustrade coping rail (x=2..30, y=7..9) & turned balusters (y=9..12)
    _fill(im, 2, 7, 30, 9, st_out)
    _fill(im, 3, 7, 29, 8, cr_top)
    _fill(im, 3, 8, 29, 9, kn_hi)
    # Recessed pastel coral-stone backing shadow + bright turned balusters (keeps 1 component!)
    _fill(im, 3, 9, 29, 12, kn_md)
    for bx in (6, 8, 10, 12, 19, 21, 23, 25):
        _fill(im, bx, 9, bx + 1, 12, cr_top)
        _set(im, bx, 10, cr_hi)
        _set(im, bx + 1, 10, st_md)

    # 3. Three neoclassical pier pedestals (left x=1..5, center x=14..18, right x=27..31)
    for px0 in (1, 14, 27):
        _fill(im, px0, 5, px0 + 4, 15, st_out)
        _fill(im, px0 + 1, 6, px0 + 3, 14, cr_hi)
        _fill(im, px0 + 1, 6, px0 + 2, 14, cr_top)
        _fill(im, px0, 5, px0 + 4, 6, cr_top)
        _fill(im, px0 + 1, 8, px0 + 3, 11, kn_hi)

    # 4. Terracotta classical urn finials (`copas`) with lush agave sprigs on left & right piers
    for ux in (2, 28):
        _fill(im, ux, 3, ux + 2, 6, rt_dk)
        _set(im, ux, 3, rt_hi)
        _set(im, ux + 1, 3, rt_md)
        _set(im, ux, 4, rt_md)
        _set(im, ux + 1, 4, rt_dk)
        _fill(im, ux - 1, 1, ux + 3, 3, fg_md)
        _set(im, ux, 1, fg_hi)
        _set(im, ux + 2, 2, fg_hi)
    # Center sculpted neoclassical cream sphere finial
    _fill(im, 15, 2, 17, 5, st_out)
    _set(im, 15, 2, cr_top)
    _set(im, 16, 2, cr_hi)
    _set(im, 15, 3, cr_hi)
    _set(im, 16, 3, cr_lo)
    _set(im, 15, 4, cr_md)
    _set(im, 16, 4, st_md)
    return im


def make_m085_prop_pergola_2x2() -> Image.Image:
    """32x32 Caribbean rooftop timber pergola shade canopy with bougainvillea & warm string lights."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    wd_out = rc("wood", 1)
    wd_dk = rc("wood", 2)
    wd_md = rc("wood", 3)
    cd_md = rc("cedar", 3)
    cd_hi = rc("cedar", 5)
    cd_lt = rc("cedar", 6)
    rt_dk = rc("rooftile", 1)
    rt_md = rc("rooftile", 4)
    rt_hi = rc("rooftile", 5)
    cr_md = rc("cream", 4)
    cr_top = rc("cream", 6)
    tl_md = rc("teal", 3)
    tl_hi = rc("teal", 5)
    fg_dk = rc("foliage", 2)
    fg_md = rc("foliage", 3)
    fg_hi = rc("foliage", 5)
    pk_md = rc("pink", 4)
    pk_hi = rc("pink", 5)
    rd_md = rc("red", 3)
    yl_hi = rc("yellow", 5)
    or_hi = rc("orange", 4)

    # 1. Grounded terracotta-tiled rooftop terrace platform (x=2..30, y=24..32)
    _fill(im, 2, 24, 30, 32, rt_dk)
    _fill(im, 3, 25, 29, 31, rt_md)
    _fill(im, 3, 25, 29, 26, cr_top)
    for tx in range(3, 29, 4):
        _fill(im, tx, 26, tx + 2, 30, rt_hi)
        _fill(im, tx + 2, 27, tx + 4, 31, cr_md)
    _fill(im, 3, 30, 29, 31, rt_dk)

    # 2. Rear shaded pergola posts + cozy rooftop lounge bench & café table silhouette (y=12..27)
    for rx in (7, 23):
        _fill(im, rx, 11, rx + 2, 26, wd_dk)
        _fill(im, rx, 11, rx + 1, 26, wd_md)
    # Cozy turquoise lounge banquette & round cream bistro table inside shaded terrace
    _fill(im, 10, 20, 22, 26, wd_out)
    _fill(im, 11, 21, 21, 24, tl_md)
    _fill(im, 11, 21, 21, 22, tl_hi)
    _fill(im, 13, 23, 19, 25, cr_top)  # tabletop
    _fill(im, 15, 25, 17, 27, wd_md)   # table pedestal
    _set(im, 14, 22, or_hi)            # tiny tropical drink / candle glint
    _set(im, 17, 22, yl_hi)

    # 3. Four sturdy front/main cedar corner posts grounded into platform (x=3..6 and x=26..29)
    for px in (3, 26):
        _fill(im, px, 9, px + 3, 29, wd_out)
        _fill(im, px + 1, 9, px + 2, 28, cd_hi if px < 16 else cd_md)
        _fill(im, px, 27, px + 3, 29, cr_md)  # cream stone post base

    # 4. 3/4 top-view slatted wooden pergola roof canopy (x=1..31, y=2..12)
    _fill(im, 1, 2, 31, 12, wd_out)
    # Main longitudinal carrier beams (top y=2..4, front fascia y=9..12)
    _fill(im, 2, 2, 30, 4, cd_md)
    _fill(im, 2, 2, 30, 3, cd_lt)
    # Slatted pergola rafters with crisp sunlight gaps (y=4..10)
    for rx in range(2, 30, 3):
        _fill(im, rx, 3, rx + 2, 10, cd_hi)
        _fill(im, rx, 3, rx + 1, 10, cd_lt)
        if rx + 2 < 30:
            _fill(im, rx + 2, 4, rx + 3, 10, wd_dk)
    # Front eave crossbeam
    _fill(im, 1, 9, 31, 12, wd_out)
    _fill(im, 2, 9, 30, 10, cd_lt)
    _fill(im, 2, 10, 30, 11, cd_md)

    # 5. Warm festive string-light bulbs draped beneath front beam (y=11..14, connected!)
    _fill(im, 6, 11, 26, 12, wd_dk)
    for lx in (8, 12, 16, 20, 24):
        _set(im, lx, 12, yl_hi)
        _set(im, lx + 1, 12, or_hi)

    # 6. Lush bougainvillea canopy vines draping over top corners & posts
    canopy_vines = [
        (1, 1, 11, 7),
        (1, 6, 7, 15),
        (21, 1, 31, 7),
        (25, 6, 31, 15),
    ]
    for x0, y0, x1, y1 in canopy_vines:
        for y in range(y0, y1):
            for x in range(x0, x1):
                if (x + y * 2) % 5 == 0 and (y == y0 or y == y1 - 1):
                    continue
                col = fg_hi if (x + y) % 3 == 0 else (fg_md if (x + y) % 3 == 1 else fg_dk)
                _set(im, x, y, col)
    for bx, by in ((3, 3), (6, 2), (8, 5), (3, 9), (4, 12), (23, 3), (27, 2), (29, 5), (27, 9), (28, 12)):
        _set(im, bx, by, pk_hi)
        _set(im, bx + 1, by, pk_md)
        _set(im, bx, by + 1, rd_md)
    for cx, cy in ((6, 2), (27, 2), (3, 9), (27, 9)):
        _set(im, cx, cy, cr_top)
    return im


def build_bespoke_parts() -> list[Path]:
    creators = {
        "m085_balc_cartagena_2x1": make_m085_balc_cartagena_2x1,
        "m085_win_mediopunto_1x1": make_m085_win_mediopunto_1x1,
        "m085_door_colonnade_2x1": make_m085_door_colonnade_2x1,
        "m085_door_louvered_2x1": make_m085_door_louvered_2x1,
        "m085_prop_balustrade_2x1": make_m085_prop_balustrade_2x1,
        "m085_prop_pergola_2x2": make_m085_prop_pergola_2x2,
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


CARIB_BASE_TAGS = [
    "country:cu", "country:co", "caribbean", "colonial", "pastel",
    "카리브해", "식민지", "파스텔",
]


# ---------------------------------------------------------------------------
# 20 Distinct Cartagena, Havana & Old San Juan Pastel Colonial Buildings
# ---------------------------------------------------------------------------

def build_specs() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Cartagena Ochre Colonial Arcade Mansion (12x9)
    buildings.append({
        "id": "m085_cartagena_arcade_mansion",
        "nameKo": "카르타헤나 황토 아케이드 식민지 대저택",
        "nameEn": "Cartagena Ochre Colonial Arcade Mansion",
        "category": "residential",
        "style": "caribbean-colonial-mansion",
        "interior": "mansion",
        "width": 12,
        "height": 9,
        "doorEvents": [
            {"x": 1, "y": 8, "w": 2, "h": 1},
            {"x": 5, "y": 8, "w": 2, "h": 1},
            {"x": 9, "y": 8, "w": 2, "h": 1},
        ],
        "tags": [*CARIB_BASE_TAGS, "카르타헤나", "대저택", "아케이드", "황토", "발코니", "부겐빌레아", "cartagena", "mansion", "arcade", "ochre", "balcony"],
        "stamps": [
            # Central tall ochre colonial hall (x=3..9, y=0..7)
            *sloped_roof("la_roof_terra", 3, 0, 6, 3),
            *wall_rows("la_wall_yellow", 3, 3, 7, 6, ground_row=False),
            # Symmetrical ochre colonial wings (x=0..3 and x=9..12, y=1..7)
            *sloped_roof("la_roof_terra", 0, 1, 3, 2),
            *wall_rows("la_wall_yellow", 0, 3, 7, 3, ground_row=False),
            *sloped_roof("la_roof_terra", 9, 1, 3, 2),
            *wall_rows("la_wall_yellow", 9, 3, 7, 3, ground_row=False),
            # Continuous coral-stone ground-floor colonnade base (x=0..12, y=7..9)
            *wall_rows("gl_wall_sandstone", 0, 7, 9, 12, ground_row=True),
            # Upper Cartagena balconies & Havana medio-punto arches with crisp breathing room
            p("m085_win_mediopunto_1x1", 1, 4),
            p("m085_win_mediopunto_1x1", 4, 4),
            p("m085_win_mediopunto_1x1", 7, 4),
            p("m085_win_mediopunto_1x1", 10, 4),
            p("la_win_colonial_balc", 1, 6),
            p("m085_balc_cartagena_2x1", 5, 6),
            p("la_win_colonial_balc", 10, 6),
            p("la_prop_bougainvillea_2x1", 3, 7),
            p("la_prop_bougainvillea_2x1", 7, 7),
            # Ground-floor coral-stone colonnade arcade & central carved portón
            p("m085_door_colonnade_2x1", 1, 8),
            p("la_door_colonial_2x1", 5, 8),
            p("m085_door_colonnade_2x1", 9, 8),
        ],
    })

    # 2. Havana Plaza Coral Boutique Hotel (12x10)
    buildings.append({
        "id": "m085_havana_plaza_boutique_hotel",
        "nameKo": "하바나 플라자 코랄 부티크 호텔",
        "nameEn": "Havana Plaza Coral Boutique Hotel",
        "category": "hotel",
        "style": "havana-neoclassical-hotel",
        "interior": "boutique_hotel",
        "width": 12,
        "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 5, "y": 9, "w": 2, "h": 1},
            {"x": 9, "y": 9, "w": 2, "h": 1},
        ],
        "tags": [*CARIB_BASE_TAGS, "하바나", "부티크호텔", "호텔", "코랄", "페르골라", "아케이드", "havana", "boutique-hotel", "hotel", "coral", "pergola", "arcade"],
        "stamps": [
            # Full-width coral-pink neoclassical hotel with terracotta azotea roof terrace
            deck("la_deck_terra", 0, 0, 12, 3),
            *wall_rows("la_wall_pink", 0, 3, 8, 12, ground_row=False),
            *wall_rows("gl_wall_civic_white", 0, 8, 10, 12, ground_row=True),
            # Grounded rooftop pergola & flanking neoclassical balustrades on solid deck cells
            p("m085_prop_balustrade_2x1", 1, 1),
            p("m085_prop_pergola_2x2", 5, 1),
            p("m085_prop_balustrade_2x1", 9, 1),
            # 3rd-floor Havana stained-glass medio-punto gallery
            *[p("m085_win_mediopunto_1x1", x, 4) for x in (1, 3, 5, 6, 8, 10)],
            # 2nd-floor cleanly spaced Cartagena balconies
            p("m085_balc_cartagena_2x1", 1, 6),
            p("m085_balc_cartagena_2x1", 5, 6),
            p("m085_balc_cartagena_2x1", 9, 6),
            p("gl_sign_civic_2x1", 5, 8),
            # Ground-floor Plaza Vieja arcade colonnade entrances
            p("m085_door_colonnade_2x1", 1, 9),
            p("m085_door_louvered_2x1", 5, 9),
            p("m085_door_colonnade_2x1", 9, 9),
        ],
    })

    # 3. Old San Juan Turquoise Colonial Townhouse (6x8)
    buildings.append({
        "id": "m085_sanjuan_turquoise_townhouse",
        "nameKo": "산후안 터쿼이즈 식민지 타운하우스",
        "nameEn": "Old San Juan Turquoise Colonial Townhouse",
        "category": "residential",
        "style": "sanjuan-pastel-townhouse",
        "interior": "townhouse",
        "width": 6,
        "height": 8,
        "doorEvents": [{"x": 2, "y": 7, "w": 2, "h": 1}],
        "tags": [*CARIB_BASE_TAGS, "country:pr", "산후안", "터쿼이즈", "타운하우스", "연립주택", "발코니", "san-juan", "turquoise", "townhouse", "residential"],
        "stamps": [
            deck("la_deck_terra", 0, 0, 6, 2),
            *wall_rows("la_wall_teal", 0, 2, 8, 6, ground_row=True),
            # Grounded neoclassical rooftop balustrade on solid deck row
            p("m085_prop_balustrade_2x1", 2, 0),
            # Upper medio-punto windows + projecting Cartagena balcony
            p("m085_win_mediopunto_1x1", 1, 3),
            p("m085_win_mediopunto_1x1", 4, 3),
            p("m085_balc_cartagena_2x1", 2, 5),
            # Ground-floor centered tropical slatted French doors
            p("la_awning_orange_2x1", 2, 6),
            p("m085_door_louvered_2x1", 2, 7),
        ],
    })

    # 4. Havana Salsa & Rum Bar (9x7)
    buildings.append({
        "id": "m085_havana_salsa_rum_bar",
        "nameKo": "하바나 살사·럼바 카사 데 라 무지카",
        "nameEn": "Havana Salsa & Rum Bar",
        "category": "bar",
        "style": "caribbean-rum-bar",
        "interior": "rum_bar",
        "width": 9,
        "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 2, "h": 1},
            {"x": 6, "y": 6, "w": 2, "h": 1},
        ],
        "tags": [*CARIB_BASE_TAGS, "하바나", "살사바", "럼바", "칵테일바", "라이브바", "칸티나", "havana", "salsa-bar", "rum-bar", "cantina", "nightlife"],
        "stamps": [
            # Left taller coral-pink salsa lounge with rooftop pergola terrace (x=0..5, y=0..7)
            deck("la_deck_terra", 0, 0, 5, 2),
            *wall_rows("la_wall_pink", 0, 2, 7, 5, ground_row=True),
            # Right turquoise tin-roofed rum bar wing (x=5..9, y=1..7)
            *sloped_roof("la_roof_tin_blue", 5, 1, 4, 2),
            *wall_rows("la_wall_teal", 5, 3, 7, 4, ground_row=True),
            # Grounded pergola on left azotea deck
            p("m085_prop_pergola_2x2", 1, 0),
            # Festive signs, balconies & stained-glass arches
            p("m085_win_mediopunto_1x1", 1, 3),
            p("m085_win_mediopunto_1x1", 3, 3),
            p("la_sign_cantina_2x1", 6, 4),
            p("la_awning_orange_2x1", 1, 5),
            p("la_awning_teal_2x1", 6, 5),
            # Dual entrances: cantina rum bar + louvered jazz terrace door
            p("la_door_cantina_2x1", 1, 6),
            p("la_win_casement_lit", 3, 6),
            p("m085_door_louvered_2x1", 6, 6),
        ],
    })

    # 5. Cartagena Bougainvillea Courtyard Guesthouse (10x8)
    buildings.append({
        "id": "m085_cartagena_bougainvillea_inn",
        "nameKo": "카르타헤나 부겐빌레아 중정 게스트하우스",
        "nameEn": "Cartagena Bougainvillea Courtyard Guesthouse",
        "category": "hotel",
        "style": "cartagena-courtyard-inn",
        "interior": "guesthouse",
        "width": 10,
        "height": 8,
        "doorEvents": [{"x": 4, "y": 7, "w": 2, "h": 1}],
        "tags": [*CARIB_BASE_TAGS, "카르타헤나", "중정", "게스트하우스", "여관", "부겐빌레아", "포사다", "cartagena", "courtyard", "guesthouse", "posada", "bougainvillea"],
        "stamps": [
            # Twin terracotta-roofed pastel wings (x=0..3 ochre, x=7..10 coral)
            *sloped_roof("la_roof_terra", 0, 0, 3, 2),
            *wall_rows("la_wall_yellow", 0, 2, 8, 3, ground_row=True),
            *sloped_roof("la_roof_terra", 7, 0, 3, 2),
            *wall_rows("la_wall_pink", 7, 2, 8, 3, ground_row=True),
            # Central recessed courtyard terrace deck crowned with pergola (x=3..7, y=1..8)
            deck("gl_deck_sand", 3, 1, 4, 2),
            *wall_rows("gl_wall_sandstone", 3, 3, 8, 4, ground_row=True),
            p("m085_prop_pergola_2x2", 4, 1),
            # Lush colonial balconies & flowering vines
            p("la_win_colonial_balc", 1, 3),
            p("la_win_colonial_balc", 8, 3),
            p("m085_balc_cartagena_2x1", 4, 4),
            p("la_prop_bougainvillea_2x1", 1, 5),
            p("la_prop_bougainvillea_2x1", 7, 5),
            # Ground colonnade courtyard entrance + flanking colonial arched windows
            p("m085_win_mediopunto_1x1", 1, 7),
            p("m085_door_colonnade_2x1", 4, 7),
            p("m085_win_mediopunto_1x1", 8, 7),
        ],
    })

    # 6. Havana Artisanal Cigar Atelier (7x7)
    buildings.append({
        "id": "m085_havana_cigar_atelier",
        "nameKo": "하바나 수제 시가·담배 공방",
        "nameEn": "Havana Artisanal Cigar Atelier",
        "category": "commercial",
        "style": "havana-craft-shop",
        "interior": "cigar_shop",
        "width": 7,
        "height": 7,
        "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}],
        "tags": [*CARIB_BASE_TAGS, "하바나", "시가", "공방", "상점", "황토", "아케이드", "havana", "cigar-shop", "atelier", "craft-shop", "tobacco"],
        "stamps": [
            deck("la_deck_terra", 0, 0, 7, 2),
            *wall_rows("la_wall_yellow", 0, 2, 5, 7, ground_row=False),
            *wall_rows("gl_wall_sandstone", 0, 5, 7, 7, ground_row=True),
            p("m085_prop_balustrade_2x1", 2, 0),
            p("la_prop_tinaco_1x1", 5, 0),
            p("m085_win_mediopunto_1x1", 1, 3),
            p("m085_win_mediopunto_1x1", 3, 3),
            p("m085_win_mediopunto_1x1", 5, 3),
            p("la_awning_red_2x1", 1, 5),
            p("la_awning_red_2x1", 4, 5),
            p("m085_door_louvered_2x1", 1, 6),
            p("la_win_shop_2x1", 4, 6),
        ],
    })

    # 7. Old San Juan Coral Corner Coffeehouse (8x7)
    buildings.append({
        "id": "m085_sanjuan_coral_corner_cafe",
        "nameKo": "산후안 코랄 모퉁이 에스프레소 카페",
        "nameEn": "Old San Juan Coral Corner Coffeehouse",
        "category": "cafe",
        "style": "sanjuan-pastel-cafe",
        "interior": "cafe",
        "width": 8,
        "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 2, "h": 1},
            {"x": 6, "y": 6, "w": 1, "h": 1},
        ],
        "tags": [*CARIB_BASE_TAGS, "country:pr", "산후안", "카페", "커피숍", "코랄", "모퉁이", "san-juan", "cafe", "coffeehouse", "coral", "corner"],
        "stamps": [
            # Left main 2-story coral cafe with clay tile roof (x=0..5, y=0..7)
            *sloped_roof("la_roof_terra", 0, 0, 5, 2),
            *wall_rows("la_wall_pink", 0, 2, 7, 5, ground_row=True),
            # Right ochre terrace patio annex (x=5..8, y=2..7)
            deck("gl_deck_sand", 5, 2, 3, 2),
            *wall_rows("la_wall_yellow", 5, 4, 7, 3, ground_row=True),
            p("m085_prop_balustrade_2x1", 5, 2),
            p("la_win_colonial_balc", 1, 3),
            p("m085_win_mediopunto_1x1", 3, 3),
            p("la_awning_teal_2x1", 1, 5),
            p("la_prop_bougainvillea_2x1", 5, 4),
            p("m085_door_louvered_2x1", 1, 6),
            p("la_win_arched", 3, 6),
            p("la_door_house_1x1", 6, 6),
        ],
    })

    # 8. Cartagena Emerald & Craft Arcade Shop (8x6)
    buildings.append({
        "id": "m085_cartagena_emerald_craft_shop",
        "nameKo": "카르타헤나 에메랄드·수공예 아케이드 상점",
        "nameEn": "Cartagena Emerald & Craft Arcade Shop",
        "category": "commercial",
        "style": "cartagena-craft-arcade",
        "interior": "craft_shop",
        "width": 8,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
        "tags": [*CARIB_BASE_TAGS, "카르타헤나", "에메랄드", "공예점", "기념품", "아케이드", "터쿼이즈", "cartagena", "emerald", "craft-shop", "arcade", "turquoise"],
        "stamps": [
            *sloped_roof("la_roof_terra", 0, 0, 8, 2),
            *wall_rows("la_wall_teal", 0, 2, 4, 8, ground_row=False),
            *wall_rows("gl_wall_civic_white", 0, 4, 6, 8, ground_row=True),
            p("m085_balc_cartagena_2x1", 1, 3),
            p("m085_win_mediopunto_1x1", 4, 3),
            p("m085_win_mediopunto_1x1", 6, 3),
            p("la_awning_orange_2x1", 5, 4),
            p("m085_door_colonnade_2x1", 1, 5),
            p("la_win_arched", 3, 5),
            p("la_win_shop_2x1", 5, 5),
        ],
    })

    # 9. Havana Malecón Pastel Casa Particular (9x9)
    buildings.append({
        "id": "m085_havana_malecon_casa_particular",
        "nameKo": "하바나 말레콘 파스텔 카사 파르티쿨라르",
        "nameEn": "Havana Malecón Pastel Casa Particular",
        "category": "hotel",
        "style": "havana-malecon-casa",
        "interior": "guesthouse",
        "width": 9,
        "height": 9,
        "doorEvents": [{"x": 3, "y": 8, "w": 2, "h": 1}],
        "tags": [*CARIB_BASE_TAGS, "하바나", "말레콘", "민박", "게스트하우스", "카사", "파스텔", "havana", "malecon", "casa-particular", "guesthouse", "balustrade"],
        "stamps": [
            deck("la_deck_terra", 0, 0, 9, 2),
            *wall_rows("la_wall_teal", 0, 2, 5, 9, ground_row=False),
            *wall_rows("la_wall_pink", 0, 5, 7, 9, ground_row=False),
            *wall_rows("gl_wall_sandstone", 0, 7, 9, 9, ground_row=True),
            # Grounded balustrade + Cuban rooftop water cistern
            p("m085_prop_balustrade_2x1", 1, 0),
            p("m085_prop_balustrade_2x1", 4, 0),
            p("la_prop_tinaco_1x1", 7, 0),
            # Stacked neoclassical Malecón fenestration
            *[p("m085_win_mediopunto_1x1", x, 3) for x in (1, 3, 5, 7)],
            p("la_win_colonial_balc", 1, 5),
            p("m085_balc_cartagena_2x1", 3, 5),
            p("la_win_colonial_balc", 7, 5),
            # Ground-floor carved colonial portón + arched gallery windows
            p("la_win_arched", 1, 8),
            p("la_door_colonial_2x1", 3, 8),
            p("la_win_arched", 6, 8),
            p("la_win_arched", 7, 8),
        ],
    })

    # 10. Cartagena Portal de los Dulces Arcade (12x8)
    buildings.append({
        "id": "m085_cartagena_portal_dulces_arcade",
        "nameKo": "카르타헤나 포르탈 과자·아케이드 회랑상가",
        "nameEn": "Cartagena Portal de los Dulces Arcade",
        "category": "commercial",
        "style": "cartagena-colonial-arcade",
        "interior": "arcade_shops",
        "width": 12,
        "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 5, "y": 7, "w": 2, "h": 1},
            {"x": 9, "y": 7, "w": 2, "h": 1},
        ],
        "tags": [*CARIB_BASE_TAGS, "카르타헤나", "포르탈", "아케이드", "회랑상가", "과자점", "발코니", "cartagena", "portal-dulces", "arcade", "sweets", "colonnade"],
        "stamps": [
            *sloped_roof("la_roof_terra", 0, 0, 12, 3),
            *wall_rows("la_wall_yellow", 0, 3, 6, 12, ground_row=False),
            *wall_rows("gl_wall_sandstone", 0, 6, 8, 12, ground_row=True),
            # Symmetrical second-floor Cartagena wooden balconies
            p("m085_balc_cartagena_2x1", 1, 4),
            p("m085_balc_cartagena_2x1", 5, 4),
            p("m085_balc_cartagena_2x1", 9, 4),
            # Festive awnings above colonnade bays
            p("la_awning_orange_2x1", 1, 6),
            p("la_awning_teal_2x1", 5, 6),
            p("la_awning_red_2x1", 9, 6),
            # Grand continuous coral-stone colonnade ground arcade
            p("m085_door_colonnade_2x1", 1, 7),
            p("m085_door_colonnade_2x1", 5, 7),
            p("m085_door_colonnade_2x1", 9, 7),
        ],
    })

    # 11. Old San Juan Narrow Ochre Rowhouse (5x8)
    buildings.append({
        "id": "m085_sanjuan_narrow_ochre_rowhouse",
        "nameKo": "산후안 좁은 황토 파스텔 연립주택",
        "nameEn": "Old San Juan Narrow Ochre Rowhouse",
        "category": "residential",
        "style": "sanjuan-pastel-townhouse",
        "interior": "rowhouse",
        "width": 5,
        "height": 8,
        "doorEvents": [{"x": 1, "y": 7, "w": 1, "h": 1}],
        "tags": [*CARIB_BASE_TAGS, "country:pr", "산후안", "연립주택", "황토", "파스텔", "골목주택", "san-juan", "rowhouse", "ochre", "narrow"],
        "stamps": [
            deck("la_deck_terra", 0, 0, 5, 2),
            *wall_rows("la_wall_yellow", 0, 2, 8, 5, ground_row=True),
            p("m085_prop_balustrade_2x1", 1, 0),
            p("m085_win_mediopunto_1x1", 1, 3),
            p("m085_win_mediopunto_1x1", 3, 3),
            p("la_win_colonial_balc", 1, 5),
            p("la_win_colonial_balc", 3, 5),
            p("la_prop_bougainvillea_2x1", 2, 6),
            p("la_door_house_1x1", 1, 7),
            p("la_win_arched", 3, 7),
        ],
    })

    # 12. Havana Neoclassical Rum House & Bar (12x9)
    buildings.append({
        "id": "m085_havana_neoclassical_rum_museum",
        "nameKo": "하바나 신고전 럼 하우스·시음 바",
        "nameEn": "Havana Neoclassical Rum House & Bar",
        "category": "cultural",
        "style": "havana-neoclassical-civic",
        "interior": "rum_house",
        "width": 12,
        "height": 9,
        "doorEvents": [
            {"x": 1, "y": 8, "w": 2, "h": 1},
            {"x": 5, "y": 8, "w": 2, "h": 1},
            {"x": 9, "y": 8, "w": 2, "h": 1},
        ],
        "tags": [*CARIB_BASE_TAGS, "하바나", "럼하우스", "럼바", "박물관", "신고전", "돔", "havana", "rum-house", "neoclassical", "bar", "museum", "dome"],
        "stamps": [
            # Central whitewashed neoclassical rotunda pavilion (x=4..8, y=0..9)
            deck("gl_deck_sand", 4, 0, 4, 2),
            *wall_rows("gl_wall_civic_white", 4, 2, 9, 4, ground_row=True),
            # Flanking 4-wide turquoise tasting wings (x=0..4 and x=8..12, y=2..9)
            deck("la_deck_terra", 0, 2, 4, 2),
            *wall_rows("la_wall_teal", 0, 4, 9, 4, ground_row=True),
            deck("la_deck_terra", 8, 2, 4, 2),
            *wall_rows("la_wall_teal", 8, 4, 9, 4, ground_row=True),
            # Grounded dome cupola on central roof deck + centered balustrades on wings
            p("gl_prop_dome_2x2", 5, 0),
            p("m085_prop_balustrade_2x1", 1, 2),
            p("m085_prop_balustrade_2x1", 9, 2),
            # Stained-glass medio-punto gallery + festive signage
            p("m085_win_mediopunto_1x1", 5, 3),
            p("m085_win_mediopunto_1x1", 6, 3),
            p("la_win_colonial_balc", 1, 5),
            p("la_win_colonial_balc", 2, 5),
            p("m085_balc_cartagena_2x1", 5, 5),
            p("la_win_colonial_balc", 9, 5),
            p("la_win_colonial_balc", 10, 5),
            p("la_sign_cantina_2x1", 5, 7),
            # Ground colonnade + cleanly framed tasting room entrances
            p("m085_door_louvered_2x1", 1, 8),
            p("m085_door_colonnade_2x1", 5, 8),
            p("la_door_cantina_2x1", 9, 8),
        ],
    })

    # 13. Getsemaní Rooftop Pergola Hostel (9x8)
    buildings.append({
        "id": "m085_getsemani_mural_hostel",
        "nameKo": "게세마니 열대 루프탑 부티크 호스텔",
        "nameEn": "Getsemaní Rooftop Pergola Hostel",
        "category": "hotel",
        "style": "cartagena-bohemian-hostel",
        "interior": "hostel",
        "width": 9,
        "height": 8,
        "doorEvents": [{"x": 1, "y": 7, "w": 2, "h": 1}],
        "tags": [*CARIB_BASE_TAGS, "카르타헤나", "게세마니", "호스텔", "루프탑", "페르골라", "부겐빌레아", "cartagena", "getsemani", "hostel", "rooftop", "pergola"],
        "stamps": [
            # Left 3-story coral-pink hostel tower (x=0..5, y=0..8)
            deck("la_deck_terra", 0, 0, 5, 2),
            *wall_rows("la_wall_pink", 0, 2, 8, 5, ground_row=True),
            # Right 2-story turquoise pergola terrace wing (x=5..9, y=1..8)
            deck("la_deck_terra", 5, 1, 4, 2),
            *wall_rows("la_wall_teal", 5, 3, 8, 4, ground_row=True),
            # Grounded balustrade on upper roof + rooftop pergola lounge on right deck
            p("m085_prop_balustrade_2x1", 1, 0),
            p("m085_prop_pergola_2x2", 6, 1),
            # Bohemian balconies, vertical street blade sign & bougainvillea
            p("m085_balc_cartagena_2x1", 1, 3),
            p("la_sign_vert_1x2", 4, 3),
            p("m085_win_mediopunto_1x1", 6, 4),
            p("m085_win_mediopunto_1x1", 7, 4),
            p("la_prop_bougainvillea_2x1", 1, 5),
            p("la_awning_orange_2x1", 6, 6),
            # Ground louvered hostel entry & shopfront lounge window
            p("m085_door_louvered_2x1", 1, 7),
            p("la_win_shop_2x1", 6, 7),
        ],
    })

    # 14. Caribbean Mojito & Live Jazz Tavern (7x6)
    buildings.append({
        "id": "m085_caribbean_mojito_tavern",
        "nameKo": "카리브 모히토·라이브 재즈 선술집",
        "nameEn": "Caribbean Mojito & Live Jazz Tavern",
        "category": "bar",
        "style": "caribbean-rum-bar",
        "interior": "jazz_bar",
        "width": 7,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
        "tags": [*CARIB_BASE_TAGS, "하바나", "모히토", "재즈바", "럼바", "선술집", "칸티나", "havana", "mojito", "jazz-bar", "tavern", "rum-bar"],
        "stamps": [
            *sloped_roof("la_roof_tin_red", 0, 0, 7, 2),
            *wall_rows("la_wall_teal", 0, 2, 6, 7, ground_row=True),
            p("la_win_casement_lit", 1, 3),
            p("la_sign_cantina_2x1", 2, 3),
            p("la_win_casement_lit", 5, 3),
            p("la_awning_orange_2x1", 1, 4),
            p("la_awning_red_2x1", 4, 4),
            p("la_door_cantina_2x1", 1, 5),
            p("la_win_shop_2x1", 4, 5),
        ],
    })

    # 15. Old San Juan Coffee Roastery & Bakery (6x7)
    buildings.append({
        "id": "m085_sanjuan_roastery_bakery",
        "nameKo": "산후안 원두 로스터리·파스텔 베이커리",
        "nameEn": "Old San Juan Coffee Roastery & Bakery",
        "category": "cafe",
        "style": "sanjuan-pastel-cafe",
        "interior": "bakery",
        "width": 6,
        "height": 7,
        "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}],
        "tags": [*CARIB_BASE_TAGS, "country:pr", "산후안", "로스터리", "베이커리", "빵집", "카페", "코랄", "san-juan", "roastery", "bakery", "cafe"],
        "stamps": [
            *sloped_roof("la_roof_terra", 0, 0, 6, 2),
            *wall_rows("la_wall_pink", 0, 2, 5, 6, ground_row=False),
            *wall_rows("gl_wall_sandstone", 0, 5, 7, 6, ground_row=True),
            p("m085_balc_cartagena_2x1", 2, 3),
            p("la_awning_teal_2x1", 1, 5),
            p("la_awning_teal_2x1", 3, 5),
            p("m085_door_louvered_2x1", 1, 6),
            p("la_win_shop_2x1", 3, 6),
        ],
    })

    # 16. Havana Vintage Book & Vinyl Shop (6x6)
    buildings.append({
        "id": "m085_havana_vintage_bookshop",
        "nameKo": "하바나 고서점·바이닐 레코드 가게",
        "nameEn": "Havana Vintage Book & Vinyl Shop",
        "category": "commercial",
        "style": "havana-craft-shop",
        "interior": "bookstore",
        "width": 6,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
        "tags": [*CARIB_BASE_TAGS, "하바나", "고서점", "레코드", "바이닐", "서점", "상점", "havana", "bookshop", "vinyl", "vintage", "shop"],
        "stamps": [
            *sloped_roof("la_roof_tin_blue", 0, 0, 6, 2),
            *wall_rows("gl_wall_civic_white", 0, 2, 4, 6, ground_row=False),
            *wall_rows("la_wall_yellow", 0, 4, 6, 6, ground_row=True),
            p("m085_win_mediopunto_1x1", 1, 2),
            p("m085_win_mediopunto_1x1", 4, 2),
            p("la_awning_red_2x1", 1, 4),
            p("la_awning_orange_2x1", 3, 4),
            p("m085_door_louvered_2x1", 1, 5),
            p("la_win_shop_2x1", 3, 5),
        ],
    })

    # 17. Cartagena Convent Courtyard Grand Hotel (12x10)
    buildings.append({
        "id": "m085_cartagena_convent_courtyard_hotel",
        "nameKo": "카르타헤나 수도원 개조 그랜드 중정 호텔",
        "nameEn": "Cartagena Convent Courtyard Grand Hotel",
        "category": "hotel",
        "style": "cartagena-convent-hotel",
        "interior": "grand_hotel",
        "width": 12,
        "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 5, "y": 9, "w": 2, "h": 1},
            {"x": 9, "y": 9, "w": 2, "h": 1},
        ],
        "tags": [*CARIB_BASE_TAGS, "카르타헤나", "수도원호텔", "그랜드호텔", "중정", "종탑", "아케이드", "cartagena", "convent-hotel", "grand-hotel", "courtyard", "bell-gable"],
        "stamps": [
            # Central tall whitewashed colonial convent cloister tower (x=3..9, y=0..7)
            deck("gl_deck_sand", 3, 0, 6, 2),
            *wall_rows("gl_wall_civic_white", 3, 2, 7, 6, ground_row=False),
            # Flanking ochre colonial guest suite wings (x=0..3 and x=9..12, y=2..7)
            *sloped_roof("la_roof_terra", 0, 2, 3, 2),
            *wall_rows("la_wall_yellow", 0, 4, 7, 3, ground_row=False),
            *sloped_roof("la_roof_terra", 9, 2, 3, 2),
            *wall_rows("la_wall_yellow", 9, 4, 7, 3, ground_row=False),
            # Continuous coral-stone ground-floor arcade plinth (x=0..12, y=7..10)
            *wall_rows("gl_wall_sandstone", 0, 7, 10, 12, ground_row=True),
            # Grounded baroque mission bell gable crown on central roof deck
            p("la_prop_bellgable_2x2", 5, 0),
            # Upper cloister arched windows & wooden balconies
            p("m085_win_mediopunto_1x1", 4, 3),
            p("m085_win_mediopunto_1x1", 7, 3),
            p("la_win_colonial_balc", 1, 5),
            p("m085_balc_cartagena_2x1", 5, 5),
            p("la_win_colonial_balc", 10, 5),
            p("la_prop_bougainvillea_2x1", 3, 7),
            p("la_prop_bougainvillea_2x1", 7, 7),
            # Ground-floor grand coral-stone colonnade + central carved portón
            p("m085_door_colonnade_2x1", 1, 9),
            p("la_door_colonial_2x1", 5, 9),
            p("m085_door_colonnade_2x1", 9, 9),
        ],
    })

    # 18. Habana Vieja Stained-Glass Art Gallery (8x8)
    buildings.append({
        "id": "m085_havana_habana_vieja_gallery",
        "nameKo": "하바나 비에하 스테인드글라스 화랑",
        "nameEn": "Habana Vieja Stained-Glass Art Gallery",
        "category": "cultural",
        "style": "havana-neoclassical-gallery",
        "interior": "art_gallery",
        "width": 8,
        "height": 8,
        "doorEvents": [{"x": 3, "y": 7, "w": 2, "h": 1}],
        "tags": [*CARIB_BASE_TAGS, "하바나", "하바나비에하", "화랑", "갤러리", "스테인드글라스", "메디오푼토", "havana", "habana-vieja", "art-gallery", "stained-glass", "medio-punto"],
        "stamps": [
            deck("la_deck_terra", 0, 0, 8, 2),
            *wall_rows("la_wall_teal", 0, 2, 6, 8, ground_row=False),
            *wall_rows("gl_wall_civic_white", 0, 6, 8, 8, ground_row=True),
            # Grounded skylight + neoclassical balustrade on roof deck
            p("m085_prop_balustrade_2x1", 1, 0),
            p("gl_prop_skylight_2x1", 3, 0),
            p("m085_prop_balustrade_2x1", 5, 0),
            # Rhythmic Havana medio-punto stained-glass gallery windows
            *[p("m085_win_mediopunto_1x1", x, 3) for x in (1, 3, 4, 6)],
            p("la_win_colonial_balc", 1, 5),
            p("gl_sign_civic_2x1", 3, 5),
            p("la_win_colonial_balc", 6, 5),
            # Ground colonnade gallery entry & showcase arches
            p("m085_win_mediopunto_1x1", 1, 7),
            p("m085_door_colonnade_2x1", 3, 7),
            p("m085_win_mediopunto_1x1", 6, 7),
        ],
    })

    # 19. San Juan Pastel Rum & Craft Kiosk (5x5)
    buildings.append({
        "id": "m085_sanjuan_rum_craft_kiosk",
        "nameKo": "산후안 해변 파스텔 럼·공예 키오스크",
        "nameEn": "San Juan Pastel Rum & Craft Kiosk",
        "category": "commercial",
        "style": "sanjuan-pastel-kiosk",
        "interior": "craft_kiosk",
        "width": 5,
        "height": 5,
        "doorEvents": [{"x": 1, "y": 4, "w": 2, "h": 1}],
        "tags": [*CARIB_BASE_TAGS, "country:pr", "산후안", "키오스크", "럼가게", "수공예", "해변상점", "san-juan", "kiosk", "rum", "craft", "pastel"],
        "stamps": [
            *sloped_roof("gl_roof_teal", 0, 0, 5, 2),
            *wall_rows("la_wall_pink", 0, 2, 5, 5, ground_row=True),
            p("m085_win_mediopunto_1x1", 1, 2),
            p("m085_win_mediopunto_1x1", 3, 2),
            p("la_awning_orange_2x1", 1, 3),
            p("m085_door_louvered_2x1", 1, 4),
            p("la_win_casement_lit", 3, 4),
        ],
    })

    # 20. Cartagena Rooftop Pergola Colonial Cocktail Palace (11x9)
    buildings.append({
        "id": "m085_cartagena_patio_palace_bar",
        "nameKo": "카르타헤나 루프탑 페르골라 식민지 칵테일 궁전",
        "nameEn": "Cartagena Rooftop Pergola Colonial Cocktail Palace",
        "category": "bar",
        "style": "caribbean-colonial-lounge",
        "interior": "cocktail_palace",
        "width": 11,
        "height": 9,
        "doorEvents": [
            {"x": 1, "y": 8, "w": 2, "h": 1},
            {"x": 4, "y": 8, "w": 2, "h": 1},
            {"x": 8, "y": 8, "w": 2, "h": 1},
        ],
        "tags": [*CARIB_BASE_TAGS, "카르타헤나", "칵테일바", "루프탑바", "페르골라", "아케이드", "파스텔", "cartagena", "cocktail-palace", "rooftop-bar", "pergola", "arcade"],
        "stamps": [
            # Central tall ochre rooftop pergola pavilion (x=3..8, y=0..9)
            deck("la_deck_terra", 3, 0, 5, 3),
            *wall_rows("la_wall_yellow", 3, 3, 7, 5, ground_row=False),
            *wall_rows("gl_wall_sandstone", 3, 7, 9, 5, ground_row=True),
            # Left turquoise clay-roofed rum lounge wing (x=0..3, y=2..9)
            *sloped_roof("la_roof_terra", 0, 2, 3, 2),
            *wall_rows("la_wall_teal", 0, 4, 7, 3, ground_row=False),
            *wall_rows("gl_wall_sandstone", 0, 7, 9, 3, ground_row=True),
            # Right coral-pink clay-roofed salsa wing (x=8..11, y=2..9)
            *sloped_roof("la_roof_terra", 8, 2, 3, 2),
            *wall_rows("la_wall_pink", 8, 4, 7, 3, ground_row=False),
            *wall_rows("gl_wall_sandstone", 8, 7, 9, 3, ground_row=True),
            # Grounded pergola canopy nestled inside central rooftop terrace deck
            p("m085_prop_pergola_2x2", 4, 1),
            # Stained-glass arches, Cartagena balconies & cantina signage
            p("m085_win_mediopunto_1x1", 4, 3),
            p("m085_win_mediopunto_1x1", 6, 3),
            p("m085_win_mediopunto_1x1", 1, 5),
            p("m085_balc_cartagena_2x1", 4, 5),
            p("m085_win_mediopunto_1x1", 9, 5),
            p("la_awning_teal_2x1", 1, 7),
            p("la_sign_cantina_2x1", 4, 7),
            p("la_awning_orange_2x1", 8, 7),
            # Ground colonnade + flanking rum/salsa bar portals
            p("la_door_cantina_2x1", 1, 8),
            p("m085_door_colonnade_2x1", 4, 8),
            p("la_win_arched", 6, 8),
            p("m085_door_louvered_2x1", 8, 8),
        ],
    })

    # Strict width/height check for all 20 buildings
    for b in buildings:
        assert 5 <= b["width"] <= 12, f"{b['id']}: width {b['width']} outside 5..12"
        assert 5 <= b["height"] <= 10, f"{b['id']}: height {b['height']} outside 5..10"
    return buildings


def main() -> None:
    saved_parts = build_bespoke_parts()
    print(f"[{PACK_ID}] Generated {len(saved_parts)} bespoke parts -> {PARTS_DIR.relative_to(REPO)}")
    buildings = build_specs()
    build_modern_pack(PACK_ID, PACK_CODE, REGION, PACK_TITLE, buildings)


if __name__ == "__main__":
    main()
