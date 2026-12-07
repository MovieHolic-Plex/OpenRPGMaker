"""Pack `m089_latam_civic_church` — 남미 광장 식민지 성당·시청·대학·병원·학교·박물관·극장·기차역 20종 (Global Modern 2,000).

Generates 6 bespoke 16px modular architectural parts (`m089_*`) into:
  tiledata/modern-city/global2000/packs/m089_latam_civic_church/parts/
and compiles 20 distinct Latin American Plaza de Armas colonial cathedrals & churches,
Cabildo city halls, historic & modernist universities, public schools, general & charity
hospitals, fine-arts museums, opera theaters, and Belle Époque train stations via
`build_modern_pack(...)` into:
  tiledata/modern-city/global2000/packs/m089_latam_civic_church/

Strict guarantees:
  - Locked `fable-city.json` palette (pv=0, av=0, #000000=0px, dark0Ratio<=0.32, pixelDiff=0)
  - Single 8-connected component on every bespoke part; zero floating 8-connected islands
  - >= 2 roof rows on every volume; grounded rooftop props only on solid roof cells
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

PACK_ID = "m089_latam_civic_church"
PACK_CODE = "m089"
REGION = "latam"
PACK_TITLE = "남미 광장 식민지 성당·시청·대학·병원·학교·박물관·극장·기차역 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# Single-Component Validation Helper for Bespoke Parts
# ---------------------------------------------------------------------------

def _assert_single_8conn(im: Image.Image, pid: str) -> None:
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
# 6 Bespoke Latin American Civic & Church Modular Parts (`m089_*`)
# ---------------------------------------------------------------------------

def make_m089_crown_belfry_cupola_2x2() -> Image.Image:
    """32x32 Spanish Baroque cathedral twin-belltower belfry cupola (`campanario`)."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    st_out = rc("stone", 0)
    st_dk = rc("stone", 1)
    st_lo = rc("stone", 2)
    st_md = rc("stone", 4)
    cr_lo = rc("cream", 2)
    cr_md = rc("cream", 4)
    cr_hi = rc("cream", 5)
    cr_top = rc("cream", 6)
    wh_hi = rc("white", 5)
    wh_top = rc("white", 6)
    rt_out = rc("rooftile", 0)
    rt_dk = rc("rooftile", 1)
    rt_lo = rc("rooftile", 2)
    rt_md = rc("rooftile", 4)
    rt_hi = rc("rooftile", 5)
    yl_lo = rc("yellow", 2)
    yl_md = rc("yellow", 3)
    yl_hi = rc("yellow", 4)
    yl_top = rc("yellow", 5)
    wd_md = rc("wood", 3)
    ink_dk = rc("ink", 1)

    # 1. Gilded cross & orb finial solidly anchored to cupola lantern (y=0..6)
    _fill(im, 15, 0, 17, 6, st_dk)
    _fill(im, 15, 0, 16, 5, yl_top)
    _fill(im, 13, 1, 19, 3, st_dk)
    _fill(im, 13, 1, 18, 2, yl_top)
    _fill(im, 14, 4, 18, 6, yl_md)
    _fill(im, 15, 4, 17, 5, yl_top)

    # 2. Ribbed terracotta & gilded baroque cupola dome (y=6..14)
    dome_rows = [
        (6, 12, 20),
        (7, 10, 22),
        (8, 9, 23),
        (9, 8, 24),
        (10, 7, 25),
        (11, 7, 25),
        (12, 6, 26),
        (13, 6, 26),
    ]
    for y, x0, x1 in dome_rows:
        _fill(im, x0, y, x1, y + 1, rt_out)
        for x in range(x0 + 1, x1 - 1):
            is_rib = (x - 16) % 4 == 0
            if is_rib:
                col = yl_top if x < 16 else yl_md
            elif x < 13:
                col = rt_hi
            elif x < 18:
                col = rt_md
            elif x < 22:
                col = rt_lo
            else:
                col = rt_dk
            _set(im, x, y, col)

    # 3. Carved cream-stone overhanging cornice & corner urns (y=14..16)
    _fill(im, 4, 14, 28, 16, st_out)
    _fill(im, 5, 14, 27, 15, wh_top)
    _fill(im, 5, 15, 27, 16, cr_md)
    # Corner baroque finials grounded on cornice
    for ux in (5, 25):
        _fill(im, ux, 12, ux + 2, 14, st_dk)
        _set(im, ux, 12, wh_top)
        _set(im, ux + 1, 12, cr_hi)
        _set(im, ux, 13, cr_top)

    # 4. Arched belfry masonry chamber with flanking pilasters & hanging bronze bell (y=16..27)
    _fill(im, 5, 16, 27, 27, st_out)
    _fill(im, 6, 16, 26, 27, cr_hi)
    _fill(im, 6, 16, 10, 27, wh_hi)
    _fill(im, 22, 16, 26, 27, cr_md)
    # Fluted vertical corner pilasters
    for px, c_l, c_r in ((6, wh_top, cr_top), (24, cr_hi, st_md)):
        _fill(im, px, 16, px + 1, 27, c_l)
        _fill(im, px + 1, 16, px + 2, 27, c_r)
    # Semicircular open belfry arch cavity
    _fill(im, 11, 18, 21, 27, ink_dk)
    _fill(im, 12, 17, 20, 18, ink_dk)
    # Arch ring highlight
    _fill(im, 10, 18, 11, 27, wh_top)
    _fill(im, 21, 18, 22, 27, st_lo)
    _fill(im, 12, 16, 20, 17, cr_top)
    # Timber yoke & bronze cathedral bell
    _fill(im, 12, 18, 20, 20, wd_md)
    _fill(im, 14, 20, 18, 23, yl_md)
    _fill(im, 13, 23, 19, 25, yl_lo)
    _fill(im, 14, 20, 16, 24, yl_top)
    _fill(im, 13, 24, 19, 25, yl_hi)
    _set(im, 16, 25, yl_top)

    # 5. Grounded stone balustrade & molded tower plinth (y=27..32)
    _fill(im, 3, 27, 29, 32, st_out)
    _fill(im, 4, 27, 28, 28, wh_top)
    _fill(im, 4, 28, 28, 30, cr_hi)
    for bx in range(6, 26, 3):
        _fill(im, bx, 28, bx + 1, 30, st_lo)
    _fill(im, 4, 30, 28, 31, st_md)
    _fill(im, 4, 31, 28, 32, cr_lo)
    return im


def make_m089_crown_azulejo_dome_3x2() -> Image.Image:
    """48x32 Iconic Puebla glazed yellow-and-blue talavera/azulejo tiled cathedral dome."""
    im = Image.new("RGBA", (48, 32), TRANSPARENT)
    st_out = rc("stone", 0)
    st_dk = rc("stone", 1)
    st_lo = rc("stone", 2)
    st_md = rc("stone", 4)
    cr_lo = rc("cream", 2)
    cr_md = rc("cream", 4)
    cr_hi = rc("cream", 5)
    cr_top = rc("cream", 6)
    wh_hi = rc("white", 5)
    wh_top = rc("white", 6)
    bl_out = rc("blue", 0)
    bl_dk = rc("blue", 1)
    bl_lo = rc("blue", 2)
    bl_md = rc("blue", 3)
    bl_hi = rc("blue", 4)
    bl_top = rc("blue", 5)
    yl_lo = rc("yellow", 2)
    yl_md = rc("yellow", 3)
    yl_hi = rc("yellow", 4)
    yl_top = rc("yellow", 5)
    rt_md = rc("rooftile", 4)
    rt_lo = rc("rooftile", 2)
    gl_dk = rc("glass", 1)
    gl_hi = rc("glass", 5)

    # 1. Apex gilded cross & octagonal lantern cupola (y=0..8)
    _fill(im, 23, 0, 25, 4, st_dk)
    _fill(im, 23, 0, 24, 3, yl_top)
    _fill(im, 21, 1, 27, 2, yl_top)
    _fill(im, 21, 3, 27, 5, bl_out)
    _fill(im, 22, 3, 26, 5, yl_hi)
    _fill(im, 22, 3, 24, 4, yl_top)
    _fill(im, 19, 5, 29, 9, st_out)
    _fill(im, 20, 5, 28, 9, cr_top)
    _fill(im, 21, 6, 23, 8, gl_dk)
    _fill(im, 25, 6, 27, 8, gl_dk)
    _set(im, 21, 6, yl_top)
    _set(im, 25, 6, yl_hi)

    # 2. Hemispherical Puebla talavera yellow-and-blue glazed dome (y=8..21)
    spans = [
        (8, 16, 32),
        (9, 13, 35),
        (10, 11, 37),
        (11, 9, 39),
        (12, 8, 40),
        (13, 7, 41),
        (14, 6, 42),
        (15, 6, 42),
        (16, 5, 43),
        (17, 5, 43),
        (18, 5, 43),
        (19, 4, 44),
        (20, 4, 44),
    ]
    for y, x0, x1 in spans:
        _fill(im, x0, y, x1, y + 1, bl_out)
        w_span = max(1, (x1 - 2) - (x0 + 1))
        for x in range(x0 + 1, x1 - 1):
            # Normalized horizontal position for radial ribs
            rel = (x - 24) / (w_span / 2.0)
            rib_pos = abs(rel * 4.0)
            is_rib = abs(rib_pos - round(rib_pos)) < 0.14
            # Chevron/diamond glazed azulejo mosaic band
            checker = ((x // 2) + (y // 2)) % 2 == 0
            band_blue = y in (9, 10, 14, 15, 19, 20) or checker
            if is_rib:
                col = wh_top if x < 24 else cr_hi
            elif band_blue:
                if x < 17:
                    col = bl_top if y < 14 else bl_hi
                elif x < 26:
                    col = bl_hi if y < 14 else bl_md
                elif x < 34:
                    col = bl_lo
                else:
                    col = bl_dk
            else:
                if x < 18:
                    col = yl_top
                elif x < 28:
                    col = yl_hi
                elif x < 35:
                    col = yl_md
                else:
                    col = yl_lo
            _set(im, x, y, col)

    # 3. Octagonal cream-stone clerestory drum (y=21..28)
    _fill(im, 3, 21, 45, 23, st_out)
    _fill(im, 4, 21, 44, 22, wh_top)
    _fill(im, 4, 22, 44, 23, cr_md)
    _fill(im, 4, 23, 44, 28, st_out)
    _fill(im, 5, 23, 43, 28, cr_hi)
    _fill(im, 5, 23, 18, 28, wh_hi)
    _fill(im, 32, 23, 43, 28, cr_md)
    # 5 arched clerestory drum windows with sunlit mullions
    for wx in (8, 15, 22, 29, 36):
        _fill(im, wx, 24, wx + 4, 28, st_dk)
        _fill(im, wx + 1, 24, wx + 3, 27, gl_dk)
        _set(im, wx + 1, 25, gl_hi if wx < 28 else yl_hi)
        _set(im, wx + 2, 26, yl_md)
    # Crisp pilasters between drum windows
    for px in (6, 13, 20, 27, 34, 41):
        _fill(im, px, 23, px + 1, 28, wh_top if px < 24 else cr_top)

    # 4. Grounded stepped stone & terracotta skirt plinth (y=28..32)
    _fill(im, 2, 28, 46, 32, st_out)
    _fill(im, 3, 28, 45, 29, wh_top)
    _fill(im, 3, 29, 45, 30, rt_md)
    _fill(im, 3, 30, 45, 31, st_md)
    for rx in range(5, 44, 4):
        _set(im, rx, 29, rt_lo)
        _set(im, rx, 30, st_lo)
    _fill(im, 3, 31, 45, 32, cr_lo)
    return im


def make_m089_prop_cabildo_clock_3x1() -> Image.Image:
    """48x16 Buenos Aires / Lima Cabildo whitewashed baroque clock-gable portico crest."""
    im = Image.new("RGBA", (48, 16), TRANSPARENT)
    st_out = rc("stone", 0)
    st_lo = rc("stone", 2)
    st_md = rc("stone", 4)
    cr_lo = rc("cream", 2)
    cr_md = rc("cream", 4)
    cr_hi = rc("cream", 5)
    wh_hi = rc("white", 5)
    wh_top = rc("white", 6)
    rt_dk = rc("rooftile", 1)
    rt_md = rc("rooftile", 4)
    rt_hi = rc("rooftile", 5)
    yl_md = rc("yellow", 3)
    yl_hi = rc("yellow", 4)
    yl_top = rc("yellow", 5)
    nv_dk = rc("navy", 0)
    nv_md = rc("navy", 2)

    # 1. Stepped baroque scroll pediment silhouette (y=1..14)
    _fill(im, 17, 1, 31, 4, rt_dk)
    _fill(im, 18, 2, 30, 3, rt_hi)
    _fill(im, 15, 3, 33, 6, st_out)
    _fill(im, 16, 4, 32, 6, wh_top)
    # Curved volute scroll wings (x=7..41, y=6..10)
    _fill(im, 7, 6, 41, 10, st_out)
    _fill(im, 8, 6, 16, 7, rt_hi)
    _fill(im, 32, 6, 40, 7, rt_md)
    _fill(im, 8, 7, 40, 10, wh_hi)
    _fill(im, 8, 7, 22, 10, wh_top)
    # Full lower pediment wall & corner pedestals (x=2..46, y=9..14)
    _fill(im, 2, 9, 46, 14, st_out)
    _fill(im, 3, 9, 8, 10, rt_hi)
    _fill(im, 40, 9, 45, 10, rt_md)
    _fill(im, 3, 10, 45, 14, cr_hi)
    _fill(im, 3, 10, 20, 14, wh_hi)
    # Decorative baroque scroll niches on flanks
    for sx in (5, 11, 35, 41):
        _fill(im, sx, 11, sx + 2, 13, st_lo)
        _set(im, sx, 11, cr_md)
    # Corner miniature finials grounded at x=3..5 and x=43..45
    _fill(im, 3, 7, 5, 9, st_out)
    _set(im, 4, 7, wh_top)
    _fill(im, 43, 7, 45, 9, st_out)
    _set(im, 43, 7, cr_hi)

    # 2. Central Cabildo circular golden-rimmed civic clock dial (x=19..29, y=4..13)
    _fill(im, 20, 4, 28, 13, st_out)
    _fill(im, 19, 5, 29, 12, st_out)
    _fill(im, 20, 5, 28, 12, yl_md)
    _fill(im, 21, 5, 27, 12, wh_top)
    _fill(im, 20, 6, 28, 11, wh_top)
    # Golden rim accents & 10:10 clock hands
    for cx, cy in ((23, 5), (24, 5), (23, 11), (24, 11), (20, 8), (27, 8)):
        _set(im, cx, cy, yl_hi)
    _set(im, 24, 8, nv_dk)
    _set(im, 23, 8, nv_dk)
    _set(im, 22, 7, nv_md)
    _set(im, 21, 6, nv_dk)
    _set(im, 25, 7, nv_md)
    _set(im, 26, 6, nv_dk)
    # Flanking mini pilasters framing clock
    _fill(im, 17, 5, 19, 13, wh_top)
    _fill(im, 29, 5, 31, 13, cr_md)
    _set(im, 23, 2, yl_top)
    _set(im, 24, 2, yl_hi)

    # 3. Grounded civic cornice entablature (y=13..16)
    _fill(im, 1, 13, 47, 16, st_out)
    _fill(im, 2, 13, 46, 14, wh_top)
    _fill(im, 2, 14, 46, 15, st_md)
    for dx in range(4, 45, 3):
        _set(im, dx, 14, wh_hi)
    _fill(im, 2, 15, 46, 16, cr_lo)
    return im


def make_m089_prop_neoclassic_pediment_3x1() -> Image.Image:
    """48x16 Beaux-Arts / Neoclassical theater & fine-arts museum triangular pediment cornice."""
    im = Image.new("RGBA", (48, 16), TRANSPARENT)
    st_out = rc("stone", 0)
    st_lo = rc("stone", 2)
    st_md = rc("stone", 4)
    cr_lo = rc("cream", 2)
    cr_md = rc("cream", 4)
    cr_hi = rc("cream", 5)
    cr_top = rc("cream", 6)
    wh_hi = rc("white", 5)
    wh_top = rc("white", 6)
    yl_md = rc("yellow", 3)
    yl_hi = rc("yellow", 4)
    yl_top = rc("yellow", 5)

    # 1. Classical apex & corner acroteria ornaments (grounded into raking cornice)
    _fill(im, 22, 0, 26, 3, st_out)
    _fill(im, 23, 1, 25, 2, yl_top)
    for ax in (2, 44):
        _fill(im, ax, 9, ax + 2, 12, st_out)
        _set(im, ax, 9, wh_top)
        _set(im, ax + 1, 10, cr_hi)

    # 2. Triangular classical pediment & recessed sculptural tympanum (y=2..12)
    for y in range(2, 12):
        half = 2 + (y - 2) * 2
        x0 = max(2, 24 - half)
        x1 = min(46, 24 + half)
        _fill(im, x0, y, x1, y + 1, st_out)
        if x1 - x0 > 4:
            # Bright sunlit left raking cornice, shaded right raking cornice
            _fill(im, x0 + 1, y, x0 + 3, y + 1, wh_top)
            _fill(im, x1 - 3, y, x1 - 1, y + 1, cr_top)
            if x1 - x0 > 8:
                # Recessed tympanum stone field
                _fill(im, x0 + 3, y, x1 - 3, y + 1, cr_md if y > 4 else st_md)
                _fill(im, x0 + 3, y, min(24, x1 - 3), y + 1, cr_hi)

    # 3. Gilded classical relief emblem & scroll frieze inside tympanum
    _fill(im, 21, 5, 27, 10, yl_md)
    _fill(im, 22, 6, 26, 9, yl_top)
    _fill(im, 23, 7, 25, 8, wh_top)
    _fill(im, 14, 8, 20, 10, cr_top)
    _fill(im, 15, 9, 19, 10, yl_hi)
    _fill(im, 28, 8, 34, 10, cr_top)
    _fill(im, 29, 9, 33, 10, yl_md)

    # 4. Crisp dentil cornice & architrave entablature (y=11..16)
    _fill(im, 1, 11, 47, 16, st_out)
    _fill(im, 2, 11, 46, 12, wh_top)
    _fill(im, 2, 12, 46, 13, cr_top)
    _fill(im, 2, 13, 46, 14, st_lo)
    for dx in range(3, 46, 2):
        _set(im, dx, 13, wh_hi)
    _fill(im, 2, 14, 46, 15, cr_hi)
    _fill(im, 2, 15, 46, 16, cr_lo)
    return im


def make_m089_door_courtyard_gate_2x1() -> Image.Image:
    """32x16 Wrought-iron colonial courtyard arched gate (`portón de reja`)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("stone", 0)
    st_lo = rc("stone", 2)
    st_md = rc("stone", 4)
    cr_lo = rc("cream", 2)
    cr_md = rc("cream", 4)
    cr_hi = rc("cream", 5)
    cr_top = rc("cream", 6)
    wh_top = rc("white", 6)
    fe_dk = rc("steel", 0)
    fe_lo = rc("steel", 1)
    fe_md = rc("steel", 3)
    yl_md = rc("yellow", 3)
    yl_hi = rc("yellow", 4)
    yl_top = rc("yellow", 5)
    or_md = rc("orange", 3)
    rt_lo = rc("rooftile", 2)
    ink_dk = rc("ink", 1)

    # 1. Carved colonial limestone portal surround & pilasters (x=1..31, y=0..16)
    _fill(im, 1, 0, 31, 16, st_out)
    _fill(im, 2, 1, 30, 14, cr_hi)
    _fill(im, 2, 1, 14, 14, cr_top)
    # Molded top cornice & central keystone
    _fill(im, 2, 1, 30, 2, wh_top)
    _fill(im, 14, 0, 18, 3, st_out)
    _fill(im, 15, 1, 17, 3, wh_top)
    # Fluted flanking stone piers
    for px, hi in ((2, wh_top), (27, cr_md)):
        _fill(im, px, 2, px + 3, 14, hi)
        _fill(im, px + 1, 3, px + 2, 13, cr_lo if px > 16 else cr_md)

    # 2. Recessed arched courtyard opening with warm interior patio glow (x=6..26, y=3..14)
    _fill(im, 6, 4, 26, 14, ink_dk)
    _fill(im, 8, 3, 24, 4, ink_dk)
    # Warm sunlit colonial courtyard wall & lantern glow seen through the iron grille
    _fill(im, 7, 6, 25, 14, rt_lo)
    _fill(im, 8, 7, 24, 13, or_md)
    _fill(im, 10, 8, 22, 12, yl_hi)
    _fill(im, 13, 8, 19, 10, yl_top)
    # Courtyard stone floor band
    _fill(im, 7, 12, 25, 14, st_md)

    # 3. Ornate wrought-iron double courtyard gate bars & scrollwork (x=6..26, y=3..14)
    # Arch iron frame & center meeting stiles
    _fill(im, 6, 4, 7, 14, fe_dk)
    _fill(im, 25, 4, 26, 14, fe_dk)
    _fill(im, 15, 3, 17, 14, fe_dk)
    _fill(im, 15, 5, 16, 13, fe_md)
    # Horizontal transoms & decorative lockrail
    _fill(im, 7, 5, 25, 6, fe_lo)
    _fill(im, 7, 10, 25, 11, fe_lo)
    # Vertical wrought-iron pickets
    for bx in (9, 12, 19, 22):
        _fill(im, bx, 4, bx + 1, 14, fe_dk)
        _set(im, bx, 6, fe_md)
        _set(im, bx, 11, fe_md)
    # Brass gate handles & fanlight rosette studs
    _set(im, 14, 9, yl_top)
    _set(im, 17, 9, yl_md)
    _set(im, 11, 4, yl_hi)
    _set(im, 20, 4, yl_hi)

    # 4. Grounded flush stone threshold step (y=14..16)
    _fill(im, 1, 14, 31, 16, st_out)
    _fill(im, 2, 14, 30, 15, wh_top)
    _fill(im, 2, 15, 30, 16, st_md)
    for sx in (6, 16, 25):
        _set(im, sx, 15, st_lo)
    return im


def make_m089_prop_trainshed_canopy_3x2() -> Image.Image:
    """48x32 Historic Belle Époque railway station arched glass-and-iron trainshed canopy."""
    im = Image.new("RGBA", (48, 32), TRANSPARENT)
    st_out = rc("steel", 0)
    st_dk = rc("steel", 1)
    st_lo = rc("steel", 2)
    st_md = rc("steel", 4)
    st_hi = rc("steel", 5)
    st_top = rc("steel", 6)
    gl_dk = rc("glass", 1)
    gl_lo = rc("glass", 2)
    gl_md = rc("glass", 3)
    gl_hi = rc("glass", 5)
    gl_lt = rc("glass", 6)
    tl_dk = rc("teal", 1)
    tl_md = rc("teal", 3)
    br_lo = rc("brick", 2)
    br_md = rc("brick", 4)
    cr_hi = rc("cream", 5)
    wh_top = rc("white", 6)
    yl_md = rc("yellow", 3)
    yl_top = rc("yellow", 5)
    nv_dk = rc("navy", 0)

    # 1. Raised glazed monitor clerestory ridge & wrought crest (y=1..6)
    _fill(im, 16, 1, 32, 3, st_out)
    _fill(im, 17, 1, 31, 2, st_top)
    _fill(im, 15, 3, 33, 6, st_out)
    _fill(im, 16, 3, 32, 5, gl_hi)
    for mx in range(18, 31, 3):
        _fill(im, mx, 3, mx + 1, 5, st_dk)

    # 2. Sweeping barrel-vaulted glass & cast-iron trainshed canopy (y=5..19)
    vault_rows = [
        (5, 11, 37),
        (6, 9, 39),
        (7, 7, 41),
        (8, 6, 42),
        (9, 5, 43),
        (10, 4, 44),
        (11, 3, 45),
        (12, 3, 45),
        (13, 2, 46),
        (14, 2, 46),
        (15, 2, 46),
        (16, 2, 46),
        (17, 2, 46),
        (18, 2, 46),
    ]
    for y, x0, x1 in vault_rows:
        _fill(im, x0, y, x1, y + 1, st_out)
        for x in range(x0 + 1, x1 - 1):
            is_rib = (x - 24) % 5 == 0
            is_purlin = y in (8, 12, 16)
            if is_rib or is_purlin:
                col = st_hi if x < 24 else st_lo
            elif (x + y) % 7 == 0 and x < 30:
                col = gl_lt
            elif x < 18:
                col = gl_hi
            elif x < 29:
                col = gl_md
            else:
                col = gl_lo
            _set(im, x, y, col)

    # 3. Ornamental cast-iron front arch truss & circular station clock (y=18..28)
    _fill(im, 2, 18, 46, 28, st_out)
    # Recessed glazed concourse lunette beneath arch
    _fill(im, 8, 19, 40, 28, gl_dk)
    _fill(im, 10, 20, 38, 27, tl_dk)
    # Radial cast-iron fanlight tracery
    for rx in range(11, 38, 4):
        _fill(im, rx, 20, rx + 1, 28, st_md)
    _fill(im, 10, 23, 38, 24, st_hi)
    for gx in (12, 16, 20, 28, 32):
        _fill(im, gx, 20, gx + 2, 23, gl_hi if gx < 24 else gl_md)
        _fill(im, gx, 24, gx + 2, 27, tl_md)

    # Central brass-rimmed station clock medallion (x=20..28, y=13..21)
    _fill(im, 21, 13, 27, 21, st_out)
    _fill(im, 20, 14, 28, 20, st_out)
    _fill(im, 21, 14, 27, 20, yl_md)
    _fill(im, 22, 15, 26, 19, wh_top)
    _set(im, 24, 17, nv_dk)
    _set(im, 23, 16, nv_dk)
    _set(im, 25, 16, nv_dk)
    _set(im, 23, 14, yl_top)
    _set(im, 24, 14, yl_top)

    # 4. Flanking brick-and-iron station piers & continuous grounded concourse beam (y=18..32)
    for px0, px1 in ((2, 9), (39, 46)):
        _fill(im, px0, 18, px1, 32, st_out)
        _fill(im, px0 + 1, 19, px1 - 1, 30, br_md if px0 < 20 else br_lo)
        _fill(im, px0 + 1, 19, px0 + 2, 30, cr_hi)
        _fill(im, px0 + 1, 20, px1 - 1, 21, wh_top)
        _fill(im, px0 + 1, 25, px1 - 1, 26, st_hi)
    # Continuous grounded concourse platform beam across full base (y=28..32)
    _fill(im, 2, 28, 46, 32, st_out)
    _fill(im, 3, 28, 45, 29, wh_top)
    _fill(im, 3, 29, 45, 31, st_md)
    _fill(im, 3, 31, 45, 32, st_dk)
    for bx in range(6, 43, 6):
        _set(im, bx, 29, st_top)
        _set(im, bx, 30, st_lo)
    return im


def build_bespoke_parts() -> list[Path]:
    creators = {
        "m089_crown_belfry_cupola_2x2": make_m089_crown_belfry_cupola_2x2,
        "m089_crown_azulejo_dome_3x2": make_m089_crown_azulejo_dome_3x2,
        "m089_prop_cabildo_clock_3x1": make_m089_prop_cabildo_clock_3x1,
        "m089_prop_neoclassic_pediment_3x1": make_m089_prop_neoclassic_pediment_3x1,
        "m089_door_courtyard_gate_2x1": make_m089_door_courtyard_gate_2x1,
        "m089_prop_trainshed_canopy_3x2": make_m089_prop_trainshed_canopy_3x2,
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
# 20 Distinct Latin American Plaza de Armas Cathedrals, Cabildos,
# Universities, Hospitals, Schools, Museums, Theaters & Train Stations
# ---------------------------------------------------------------------------

def build_specs() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Plaza de Armas Baroque Metropolitan Cathedral (15x11)
    buildings.append({
        "id": "m089_plaza_metropolitan_cathedral",
        "nameKo": "아르마스 광장 바로크 대성당",
        "nameEn": "Plaza de Armas Baroque Metropolitan Cathedral",
        "category": "civic",
        "style": "latam-baroque-cathedral",
        "interior": "cathedral",
        "width": 15,
        "height": 11,
        "doorEvents": [
            {"x": 1, "y": 10, "w": 2, "h": 1},
            {"x": 6, "y": 10, "w": 2, "h": 1},
            {"x": 12, "y": 10, "w": 2, "h": 1},
        ],
        "tags": [
            "성당", "대성당", "바로크성당", "아르마스광장", "쌍종탑", "식민지건축",
            "cathedral", "church", "baroque", "plaza-de-armas", "belltower", "colonial",
        ],
        "stamps": [
            # Central vaulted nave (x=4..11, y=1..11) with 3-row terracotta roof & azulejo dome
            *sloped_roof("la_roof_terra", 4, 1, 7, 3),
            *wall_rows("la_wall_yellow", 4, 4, 8, 7, ground_row=False),
            *wall_rows("gl_wall_sandstone", 4, 8, 11, 7, ground_row=True),
            # Twin flanking Spanish-Baroque belltowers (x=0..4 and x=11..15, y=0..11)
            deck("la_deck_terra", 0, 0, 4, 2),
            *wall_rows("la_wall_yellow", 0, 2, 8, 4, ground_row=False),
            *wall_rows("gl_wall_sandstone", 0, 8, 11, 4, ground_row=True),
            deck("la_deck_terra", 11, 0, 4, 2),
            *wall_rows("la_wall_yellow", 11, 2, 8, 4, ground_row=False),
            *wall_rows("gl_wall_sandstone", 11, 8, 11, 4, ground_row=True),
            # Grounded twin belfry cupolas & central Puebla talavera cathedral dome
            p("m089_crown_belfry_cupola_2x2", 1, 0),
            p("m089_crown_azulejo_dome_3x2", 6, 1),
            p("m089_crown_belfry_cupola_2x2", 12, 0),
            # Upper belltower & nave arched lancet windows + central pediment crest
            p("la_win_arched", 1, 3),
            p("la_win_arched", 2, 3),
            p("la_win_arched", 12, 3),
            p("la_win_arched", 13, 3),
            p("m089_prop_neoclassic_pediment_3x1", 6, 4),
            p("la_win_arched", 1, 5),
            p("la_win_arched", 2, 5),
            p("la_win_arched", 5, 6),
            p("la_win_colonial_balc", 7, 6),
            p("la_win_arched", 9, 6),
            p("la_win_arched", 12, 5),
            p("la_win_arched", 13, 5),
            p("la_win_arched", 1, 8),
            p("la_win_arched", 2, 8),
            p("la_win_arched", 5, 8),
            p("la_win_arched", 7, 8),
            p("la_win_arched", 9, 8),
            p("la_win_arched", 12, 8),
            p("la_win_arched", 13, 8),
            # Triple colonial cathedral portals flush on bottom row
            p("m089_door_courtyard_gate_2x1", 1, 10),
            p("la_win_arched", 4, 10),
            p("la_door_colonial_2x1", 6, 10),
            p("la_win_arched", 9, 10),
            p("m089_door_courtyard_gate_2x1", 12, 10),
        ],
    })

    # 2. Puebla Talavera-Dome Colonial Basilica (13x10)
    buildings.append({
        "id": "m089_talavera_dome_basilica",
        "nameKo": "푸에블라풍 아줄레주 돔 성당",
        "nameEn": "Puebla Talavera-Dome Colonial Basilica",
        "category": "civic",
        "style": "latam-puebla-basilica",
        "interior": "church",
        "width": 13,
        "height": 10,
        "doorEvents": [
            {"x": 5, "y": 9, "w": 2, "h": 1},
            {"x": 10, "y": 9, "w": 2, "h": 1},
        ],
        "tags": [
            "성당", "바실리카", "아줄레주돔", "푸에블라", "식민지성당", "분홍성당",
            "basilica", "church", "azulejo-dome", "talavera", "puebla", "colonial",
        ],
        "stamps": [
            # Tall central octagonal dome crossing (x=4..9, y=0..10)
            deck("la_deck_terra", 4, 0, 5, 2),
            *wall_rows("la_wall_pink", 4, 2, 7, 5, ground_row=False),
            *wall_rows("la_wall_brick", 4, 7, 10, 5, ground_row=True),
            # Flanking terracotta-tiled basilica side chapels (x=0..4 and x=9..13, y=2..10)
            *sloped_roof("la_roof_terra", 0, 2, 4, 2),
            *wall_rows("la_wall_pink", 0, 4, 7, 4, ground_row=False),
            *wall_rows("la_wall_brick", 0, 7, 10, 4, ground_row=True),
            *sloped_roof("la_roof_terra", 9, 2, 4, 2),
            *wall_rows("la_wall_pink", 9, 4, 7, 4, ground_row=False),
            *wall_rows("la_wall_brick", 9, 7, 10, 4, ground_row=True),
            # Grounded yellow-and-blue glazed azulejo dome centered on crossing deck
            p("m089_crown_azulejo_dome_3x2", 5, 0),
            # Baroque facade openings & bougainvillea garlands
            p("la_win_arched", 5, 3),
            p("la_win_arched", 7, 3),
            p("la_win_arched", 1, 5),
            p("la_win_arched", 2, 5),
            p("la_win_colonial_balc", 6, 5),
            p("la_win_arched", 10, 5),
            p("la_win_arched", 11, 5),
            p("la_prop_bougainvillea_2x1", 1, 7),
            p("la_prop_bougainvillea_2x1", 10, 7),
            p("la_win_arched", 5, 7),
            p("la_win_arched", 7, 7),
            # Ground-floor main colonial church portal + sacristy courtyard gate
            p("la_win_arched", 1, 9),
            p("la_win_arched", 2, 9),
            p("la_door_colonial_2x1", 5, 9),
            p("m089_door_courtyard_gate_2x1", 10, 9),
        ],
    })

    # 3. Colonial Mission Espadaña Parish Church (9x9)
    buildings.append({
        "id": "m089_mission_espadana_parish",
        "nameKo": "에스파다냐 종탑 식민지 교구 성당",
        "nameEn": "Colonial Mission Espadaña Parish Church",
        "category": "civic",
        "style": "latam-mission-church",
        "interior": "church",
        "width": 9,
        "height": 9,
        "doorEvents": [{"x": 2, "y": 8, "w": 2, "h": 1}],
        "tags": [
            "교구성당", "에스파다냐", "미션성당", "흰색성당", "종탑",
            "parish-church", "mission", "espadana", "bell-gable", "church", "colonial",
        ],
        "stamps": [
            # Main whitewashed parish sanctuary (x=0..6, y=0..9)
            deck("la_deck_terra", 0, 0, 6, 2),
            *wall_rows("gl_wall_civic_white", 0, 2, 9, 6, ground_row=True),
            # Attached terracotta-roofed side baptistery wing (x=6..9, y=3..9)
            *sloped_roof("la_roof_terra", 6, 3, 3, 2),
            *wall_rows("gl_wall_civic_white", 6, 5, 9, 3, ground_row=True),
            # Grounded Spanish mission stepped bell-gable (`espadaña`)
            p("la_prop_bellgable_2x2", 2, 0),
            # Arched sanctuary windows & flowering bougainvillea vine
            p("la_win_arched", 1, 3),
            p("la_win_arched", 4, 3),
            p("la_win_arched", 2, 5),
            p("la_win_arched", 3, 5),
            p("la_win_arched", 7, 6),
            p("la_prop_bougainvillea_2x1", 6, 7),
            p("la_door_colonial_2x1", 2, 8),
            p("la_win_arched", 7, 8),
        ],
    })

    # 4. Colonial Convent Cloister Chapel (11x8)
    buildings.append({
        "id": "m089_convent_cloister_chapel",
        "nameKo": "수도원 중정 회랑 소성당",
        "nameEn": "Colonial Convent Cloister Chapel",
        "category": "civic",
        "style": "latam-convent-cloister",
        "interior": "chapel",
        "width": 11,
        "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 6, "y": 7, "w": 2, "h": 1},
        ],
        "tags": [
            "수도원", "회랑", "소성당", "중정", "종탑", "식민지건축",
            "convent", "cloister", "chapel", "courtyard", "colonial", "church",
        ],
        "stamps": [
            # Left corner chapel belltower (x=0..4, y=0..8)
            deck("la_deck_terra", 0, 0, 4, 2),
            *wall_rows("la_wall_yellow", 0, 2, 8, 4, ground_row=True),
            # Long terracotta-tiled cloister dormitory wing (x=4..11, y=2..8)
            *sloped_roof("la_roof_terra", 4, 2, 7, 2),
            *wall_rows("la_wall_yellow", 4, 4, 8, 7, ground_row=True),
            # Grounded belltower cupola
            p("m089_crown_belfry_cupola_2x2", 1, 0),
            # Cloister upper balconies & arched windows
            p("la_win_arched", 1, 3),
            p("la_win_arched", 2, 3),
            p("la_win_colonial_balc", 5, 4),
            p("la_win_colonial_balc", 7, 4),
            p("la_win_colonial_balc", 9, 4),
            p("la_win_arched", 1, 5),
            p("la_prop_bougainvillea_2x1", 5, 5),
            p("la_prop_bougainvillea_2x1", 8, 5),
            # Ground-floor chapel door & wrought-iron cloister courtyard gate
            p("la_door_colonial_2x1", 1, 7),
            p("la_win_arched", 4, 7),
            p("m089_door_courtyard_gate_2x1", 6, 7),
            p("la_win_arched", 9, 7),
        ],
    })

    # 5. Plaza de Armas Colonial Cabildo City Hall (15x9)
    buildings.append({
        "id": "m089_cabildo_city_hall",
        "nameKo": "아르마스 광장 카빌도 식민지 시청사",
        "nameEn": "Plaza de Armas Colonial Cabildo City Hall",
        "category": "civic",
        "style": "latam-cabildo-civic",
        "interior": "city_hall",
        "width": 15,
        "height": 9,
        "doorEvents": [
            {"x": 2, "y": 8, "w": 2, "h": 1},
            {"x": 6, "y": 8, "w": 2, "h": 1},
            {"x": 11, "y": 8, "w": 2, "h": 1},
        ],
        "tags": [
            "카빌도", "시청", "시청사", "관공서", "아르마스광장", "시계탑", "회랑",
            "cabildo", "city-hall", "town-hall", "civic", "clock-tower", "colonial",
        ],
        "stamps": [
            # Tall central 5-wide Cabildo clock-gable pavilion (x=5..10, y=0..9)
            deck("la_deck_terra", 5, 0, 5, 2),
            *wall_rows("gl_wall_civic_white", 5, 2, 9, 5, ground_row=True),
            # Symmetrical terracotta-roofed municipal arcade wings (x=0..5 and x=10..15, y=2..9)
            *sloped_roof("la_roof_terra", 0, 2, 5, 2),
            *wall_rows("gl_wall_civic_white", 0, 4, 9, 5, ground_row=True),
            *sloped_roof("la_roof_terra", 10, 2, 5, 2),
            *wall_rows("gl_wall_civic_white", 10, 4, 9, 5, ground_row=True),
            # Centered Cabildo baroque clock crest on central tower front deck
            p("m089_prop_cabildo_clock_3x1", 6, 1),
            # Second-floor colonial wrought-iron council balconies
            p("la_win_colonial_balc", 1, 4),
            p("la_win_colonial_balc", 3, 4),
            p("la_win_colonial_balc", 6, 3),
            p("la_win_colonial_balc", 8, 3),
            p("la_win_colonial_balc", 11, 4),
            p("la_win_colonial_balc", 13, 4),
            p("la_win_arched", 1, 6),
            p("la_win_arched", 3, 6),
            p("la_win_arched", 5, 5),
            p("gl_sign_civic_2x1", 6, 5),
            p("la_win_arched", 9, 5),
            p("la_win_arched", 11, 6),
            p("la_win_arched", 13, 6),
            # Ground-floor triple arcaded civic portals
            p("m089_door_courtyard_gate_2x1", 2, 8),
            p("gl_door_civic_2x1", 6, 8),
            p("m089_door_courtyard_gate_2x1", 11, 8),
        ],
    })

    # 6. Casa Rosada-Style Pink Government Palace (15x10)
    buildings.append({
        "id": "m089_casa_rosada_palace",
        "nameKo": "카사 로사다풍 분홍 정부청사",
        "nameEn": "Casa Rosada-Style Pink Government Palace",
        "category": "civic",
        "style": "latam-pink-palace",
        "interior": "government_palace",
        "width": 15,
        "height": 10,
        "doorEvents": [
            {"x": 2, "y": 9, "w": 2, "h": 1},
            {"x": 6, "y": 9, "w": 2, "h": 1},
            {"x": 11, "y": 9, "w": 2, "h": 1},
        ],
        "tags": [
            "카사로사다", "정부청사", "대통령궁", "시청사", "분홍궁전", "관공서",
            "casa-rosada", "government-palace", "civic", "palace", "pink", "beaux-arts",
        ],
        "stamps": [
            # Tall central triumphal pavilion (x=5..10, y=0..10)
            deck("la_deck_terra", 5, 0, 5, 2),
            *wall_rows("la_wall_pink", 5, 2, 7, 5, ground_row=False),
            *wall_rows("gl_wall_sandstone", 5, 7, 10, 5, ground_row=True),
            # Flanking symmetrical Beaux-Arts ministerial wings (x=0..5 and x=10..15, y=1..10)
            deck("la_deck_terra", 0, 1, 5, 2),
            *wall_rows("la_wall_pink", 0, 3, 7, 5, ground_row=False),
            *wall_rows("gl_wall_sandstone", 0, 7, 10, 5, ground_row=True),
            deck("la_deck_terra", 10, 1, 5, 2),
            *wall_rows("la_wall_pink", 10, 3, 7, 5, ground_row=False),
            *wall_rows("gl_wall_sandstone", 10, 7, 10, 5, ground_row=True),
            # Grounded central dome & flanking skylights + neoclassical portico pediment
            p("gl_prop_dome_2x2", 6, 0),
            p("gl_prop_skylight_2x1", 1, 1),
            p("gl_prop_skylight_2x1", 12, 1),
            p("m089_prop_neoclassic_pediment_3x1", 6, 2),
            # Rhythmic state-palace colonial balconies & arched ceremonial windows
            p("la_win_colonial_balc", 1, 4),
            p("la_win_colonial_balc", 3, 4),
            p("la_win_colonial_balc", 6, 4),
            p("la_win_colonial_balc", 8, 4),
            p("la_win_colonial_balc", 11, 4),
            p("la_win_colonial_balc", 13, 4),
            p("la_win_arched", 1, 6),
            p("la_win_arched", 3, 6),
            p("gl_sign_civic_2x1", 6, 6),
            p("la_win_arched", 11, 6),
            p("la_win_arched", 13, 6),
            p("la_win_arched", 1, 8),
            p("la_win_arched", 3, 8),
            p("la_win_arched", 11, 8),
            p("la_win_arched", 13, 8),
            # Ground-floor ceremonial entrances
            p("m089_door_courtyard_gate_2x1", 2, 9),
            p("gl_door_civic_2x1", 6, 9),
            p("m089_door_courtyard_gate_2x1", 11, 9),
        ],
    })

    # 7. Colonial Municipal Courthouse & Archive (11x8)
    buildings.append({
        "id": "m089_municipal_courthouse_archive",
        "nameKo": "식민지 시립 법원·공문서관",
        "nameEn": "Colonial Municipal Courthouse & Archive",
        "category": "civic",
        "style": "latam-neoclassic-civic",
        "interior": "courthouse",
        "width": 11,
        "height": 8,
        "doorEvents": [{"x": 4, "y": 7, "w": 2, "h": 1}],
        "tags": [
            "법원", "공문서관", "시립법원", "관공서", "신고전주의", "사법청사",
            "courthouse", "archive", "municipal", "civic", "neoclassical",
        ],
        "stamps": [
            deck("gl_deck_sand", 0, 0, 11, 2),
            *wall_rows("gl_wall_sandstone", 0, 2, 8, 11, ground_row=True),
            # Grounded skylights + classical pediment crest
            p("gl_prop_skylight_2x1", 1, 0),
            p("gl_prop_skylight_2x1", 8, 0),
            p("m089_prop_neoclassic_pediment_3x1", 4, 1),
            # Symmetrical arched courtroom windows
            *[p("la_win_arched", x, 3) for x in (1, 3, 5, 7, 9)],
            p("la_win_casement_lit", 1, 5),
            p("la_win_casement_lit", 2, 5),
            p("gl_sign_civic_2x1", 4, 5),
            p("la_win_casement_lit", 8, 5),
            p("la_win_casement_lit", 9, 5),
            # Ground-floor neoclassical civic portal & arched side bays
            p("la_win_arched", 1, 7),
            p("la_win_arched", 2, 7),
            p("gl_door_civic_2x1", 4, 7),
            p("la_win_arched", 8, 7),
            p("la_win_arched", 9, 7),
        ],
    })

    # 8. Historic Colonial National University Hall (15x9)
    buildings.append({
        "id": "m089_colonial_national_university",
        "nameKo": "식민지 국립대학교 본관",
        "nameEn": "Historic Colonial National University Hall",
        "category": "education",
        "style": "latam-colonial-university",
        "interior": "university",
        "width": 15,
        "height": 9,
        "doorEvents": [
            {"x": 1, "y": 8, "w": 2, "h": 1},
            {"x": 6, "y": 8, "w": 2, "h": 1},
            {"x": 12, "y": 8, "w": 2, "h": 1},
        ],
        "tags": [
            "대학교", "국립대학", "대학본관", "캠퍼스", "식민지대학", "교육",
            "university", "college", "campus", "colonial-university", "education",
        ],
        "stamps": [
            # Central 5-wide academic clock & library pavilion (x=5..10, y=0..9)
            deck("la_deck_terra", 5, 0, 5, 2),
            *wall_rows("la_wall_yellow", 5, 2, 6, 5, ground_row=False),
            *wall_rows("gl_wall_sandstone", 5, 6, 9, 5, ground_row=True),
            # Symmetrical terracotta-roofed faculty cloister wings (x=0..5 and x=10..15, y=1..9)
            *sloped_roof("la_roof_terra", 0, 1, 5, 2),
            *wall_rows("la_wall_yellow", 0, 3, 6, 5, ground_row=False),
            *wall_rows("gl_wall_sandstone", 0, 6, 9, 5, ground_row=True),
            *sloped_roof("la_roof_terra", 10, 1, 5, 2),
            *wall_rows("la_wall_yellow", 10, 3, 6, 5, ground_row=False),
            *wall_rows("gl_wall_sandstone", 10, 6, 9, 5, ground_row=True),
            # Centered academic clock gable crest on central roof deck
            p("m089_prop_cabildo_clock_3x1", 6, 1),
            # Upper lecture hall balconies & arched windows
            p("la_win_colonial_balc", 1, 4),
            p("la_win_colonial_balc", 3, 4),
            p("la_win_arched", 6, 4),
            p("la_win_arched", 8, 4),
            p("la_win_colonial_balc", 11, 4),
            p("la_win_colonial_balc", 13, 4),
            p("la_prop_bougainvillea_2x1", 1, 6),
            p("gl_sign_civic_2x1", 6, 6),
            p("la_prop_bougainvillea_2x1", 12, 6),
            # Ground-floor courtyard archway & flanking lecture portals
            p("la_door_colonial_2x1", 1, 8),
            p("la_win_arched", 4, 8),
            p("m089_door_courtyard_gate_2x1", 6, 8),
            p("la_win_arched", 10, 8),
            p("la_door_colonial_2x1", 12, 8),
        ],
    })

    # 9. Modernist University Science & Arts Faculty (12x9)
    buildings.append({
        "id": "m089_modernist_university_faculty",
        "nameKo": "브라질리아풍 현대 대학 연구관",
        "nameEn": "Modernist University Science & Arts Faculty",
        "category": "education",
        "style": "latam-brasilia-modernist",
        "interior": "university",
        "width": 12,
        "height": 9,
        "doorEvents": [
            {"x": 2, "y": 8, "w": 2, "h": 1},
            {"x": 8, "y": 8, "w": 2, "h": 1},
        ],
        "tags": [
            "대학연구관", "대학교", "브라질리아", "모더니즘", "브리즈솔레이유", "캠퍼스",
            "university", "modernist", "brasilia", "faculty", "brise-soleil", "education",
        ],
        "stamps": [
            # Tall left brise-soleil laboratory tower (x=0..5, y=0..9)
            deck("la_deck_modern", 0, 0, 5, 2),
            *wall_rows("la_wall_modern", 0, 2, 9, 5, ground_row=True),
            # Right glass-and-concrete lecture wing (x=5..12, y=1..9)
            deck("la_deck_modern", 5, 1, 7, 2),
            *wall_rows("la_wall_glass", 5, 3, 6, 7, ground_row=False),
            *wall_rows("la_wall_modern", 5, 6, 9, 7, ground_row=True),
            # Grounded solar arrays, skylight & satellite dish
            p("la_prop_solar_2x1", 1, 0),
            p("la_prop_hvac", 3, 0),
            p("gl_prop_skylight_2x1", 7, 1),
            p("la_prop_sat_dish", 10, 1),
            # Brise-soleil sunbreaker grids on tower + crisp lower ribbon glazing
            *[p("la_win_brise", x, 3) for x in (1, 2, 3)],
            *[p("la_win_brise", x, 5) for x in (1, 2, 3)],
            p("gl_win_ribbon", 6, 6),
            p("gl_sign_civic_2x1", 7, 6),
            p("gl_win_ribbon", 10, 6),
            p("la_awning_teal_2x1", 2, 7),
            p("la_awning_teal_2x1", 8, 7),
            # Twin glass university entrances & study hall display glazing
            p("la_door_glass_2x1", 2, 8),
            p("la_win_shop_2x1", 5, 8),
            p("la_door_glass_2x1", 8, 8),
        ],
    })

    # 10. Plaza Public Primary School (11x7)
    buildings.append({
        "id": "m089_plaza_public_primary_school",
        "nameKo": "광장 공립 초등학교 본관",
        "nameEn": "Plaza Public Primary School",
        "category": "education",
        "style": "latam-public-school",
        "interior": "school",
        "width": 11,
        "height": 7,
        "doorEvents": [
            {"x": 4, "y": 6, "w": 2, "h": 1},
            {"x": 8, "y": 6, "w": 2, "h": 1},
        ],
        "tags": [
            "초등학교", "공립학교", "학교", "에스쿠엘라", "청록벽", "교육",
            "primary-school", "public-school", "school", "escuela", "education",
        ],
        "stamps": [
            # Central school clock-gable entrance bay (x=4..7, y=0..7)
            deck("la_deck_terra", 4, 0, 3, 2),
            *wall_rows("gl_wall_civic_white", 4, 2, 7, 3, ground_row=True),
            # Flanking teal-stucco classroom wings with terracotta roofs (x=0..4 and x=7..11, y=1..7)
            *sloped_roof("la_roof_terra", 0, 1, 4, 2),
            *wall_rows("la_wall_teal", 0, 3, 7, 4, ground_row=True),
            *sloped_roof("la_roof_terra", 7, 1, 4, 2),
            *wall_rows("la_wall_teal", 7, 3, 7, 4, ground_row=True),
            # Grounded Cabildo school clock crest on central deck front
            p("m089_prop_cabildo_clock_3x1", 4, 1),
            # Bright sunlit classroom windows & warm orange shade awnings
            p("la_win_casement_lit", 1, 3),
            p("la_win_casement_lit", 2, 3),
            p("la_win_arched", 5, 3),
            p("la_win_casement_lit", 8, 3),
            p("la_win_casement_lit", 9, 3),
            p("la_awning_orange_2x1", 1, 5),
            p("la_awning_orange_2x1", 8, 5),
            # Schoolyard wrought-iron courtyard gate + main classroom wing door
            p("la_win_shop_2x1", 1, 6),
            p("m089_door_courtyard_gate_2x1", 4, 6),
            p("la_door_colonial_2x1", 8, 6),
        ],
    })

    # 11. Brick-Cloister Neighborhood Colegio School (9x7)
    buildings.append({
        "id": "m089_neighborhood_colegio_academy",
        "nameKo": "벽돌 회랑 중등학교 콜레히오",
        "nameEn": "Brick-Cloister Neighborhood Colegio School",
        "category": "education",
        "style": "latam-brick-colegio",
        "interior": "school",
        "width": 9,
        "height": 7,
        "doorEvents": [{"x": 4, "y": 6, "w": 2, "h": 1}],
        "tags": [
            "중등학교", "고등학교", "콜레히오", "학교", "벽돌학교", "교육",
            "colegio", "high-school", "academy", "school", "brick", "education",
        ],
        "stamps": [
            # Left flat concrete azotea library block (x=0..3, y=0..7)
            deck("la_deck_conc", 0, 0, 3, 2),
            *wall_rows("la_wall_brick", 0, 2, 7, 3, ground_row=True),
            # Main terracotta-roofed classroom hall (x=3..9, y=1..7)
            *sloped_roof("la_roof_terra", 3, 1, 6, 2),
            *wall_rows("la_wall_brick", 3, 3, 7, 6, ground_row=True),
            # Grounded tinaco water cistern on concrete azotea
            p("la_prop_tinaco_1x1", 1, 0),
            # Classroom casement windows & bougainvillea courtyard vine
            p("la_win_casement", 1, 3),
            p("la_win_casement_lit", 4, 3),
            p("la_win_casement_lit", 5, 3),
            p("la_win_casement_lit", 7, 3),
            p("la_prop_bougainvillea_2x1", 4, 4),
            p("la_win_casement_lit", 1, 5),
            p("la_win_casement", 7, 5),
            # Ground-floor school courtyard iron gate
            p("la_win_arched", 1, 6),
            p("m089_door_courtyard_gate_2x1", 4, 6),
            p("la_win_arched", 7, 6),
        ],
    })

    # 12. Latin American Metropolitan General Hospital (15x10)
    buildings.append({
        "id": "m089_metropolitan_general_hospital",
        "nameKo": "남미 광역 종합병원 본관",
        "nameEn": "Latin American Metropolitan General Hospital",
        "category": "medical",
        "style": "latam-modern-hospital",
        "interior": "hospital",
        "width": 15,
        "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 6, "y": 9, "w": 2, "h": 1},
            {"x": 12, "y": 9, "w": 2, "h": 1},
        ],
        "tags": [
            "종합병원", "병원", "응급실", "헬리패드", "의료센터", "현대병원",
            "general-hospital", "hospital", "medical", "clinic", "helipad", "emergency",
        ],
        "stamps": [
            # Tall central inpatient ward block with 3-row roof deck for helipad (x=4..11, y=0..10)
            deck("la_deck_modern", 4, 0, 7, 3),
            *wall_rows("gl_wall_civic_white", 4, 3, 10, 7, ground_row=True),
            # Left outpatient & diagnostics wing (x=0..4, y=2..10)
            deck("la_deck_conc", 0, 2, 4, 2),
            *wall_rows("la_wall_modern", 0, 4, 10, 4, ground_row=True),
            # Right emergency & trauma wing (x=11..15, y=2..10)
            deck("la_deck_conc", 11, 2, 4, 2),
            *wall_rows("la_wall_modern", 11, 4, 10, 4, ground_row=True),
            # Grounded rooftop helipad (3x3 inside x=4..11, y=0..3) + HVAC + solar
            p("gl_prop_helipad_3x3", 6, 0),
            p("la_prop_hvac", 1, 2),
            p("la_prop_tinaco_1x1", 2, 2),
            p("la_prop_solar_2x1", 12, 2),
            # Clinical brise-soleil & ward windows + medical cross emblems
            *[p("la_win_brise", x, 4) for x in (5, 6, 8, 9)],
            p("gl_sign_hospital_1x1", 7, 4),
            p("la_win_casement_lit", 1, 5),
            p("la_win_casement_lit", 2, 5),
            p("la_win_casement_lit", 12, 5),
            p("la_win_casement_lit", 13, 5),
            *[p("gl_win_ribbon", x, 6) for x in (5, 6, 7, 8, 9)],
            p("la_win_brise", 1, 7),
            p("la_win_brise", 2, 7),
            p("gl_sign_hospital_1x1", 12, 7),
            p("la_win_brise", 13, 7),
            p("gl_awning_blue_2x1", 1, 8),
            p("gl_awning_red_2x1", 12, 8),
            # Ground-floor triple medical entrances: outpatient + main lobby + ambulance ER
            p("la_door_glass_2x1", 1, 9),
            p("gl_door_civic_2x1", 6, 9),
            p("gl_door_terminal_2x1", 12, 9),
        ],
    })

    # 13. Historic Colonial Charity Hospital (12x8)
    buildings.append({
        "id": "m089_historic_charity_hospital",
        "nameKo": "식민지 자선병원·산타클라라 의원",
        "nameEn": "Historic Colonial Charity Hospital",
        "category": "medical",
        "style": "latam-colonial-hospital",
        "interior": "hospital",
        "width": 12,
        "height": 8,
        "doorEvents": [
            {"x": 5, "y": 7, "w": 2, "h": 1},
            {"x": 9, "y": 7, "w": 2, "h": 1},
        ],
        "tags": [
            "자선병원", "식민지병원", "병원", "의원", "산타클라라", "의료",
            "charity-hospital", "historic-hospital", "hospital", "colonial", "medical",
        ],
        "stamps": [
            # Central infirmary cupola pavilion (x=4..8, y=0..8)
            deck("la_deck_terra", 4, 0, 4, 2),
            *wall_rows("gl_wall_civic_white", 4, 2, 8, 4, ground_row=True),
            # Flanking terracotta-tiled ward cloisters (x=0..4 and x=8..12, y=1..8)
            *sloped_roof("la_roof_terra", 0, 1, 4, 2),
            *wall_rows("gl_wall_civic_white", 0, 3, 8, 4, ground_row=True),
            *sloped_roof("la_roof_terra", 8, 1, 4, 2),
            *wall_rows("gl_wall_civic_white", 8, 3, 8, 4, ground_row=True),
            # Grounded chapel-hospital dome & hospital cross emblem
            p("gl_prop_dome_2x2", 5, 0),
            p("la_win_colonial_balc", 1, 3),
            p("la_win_colonial_balc", 2, 3),
            p("la_win_arched", 5, 3),
            p("la_win_arched", 6, 3),
            p("la_win_colonial_balc", 9, 3),
            p("la_win_colonial_balc", 10, 3),
            p("la_win_casement_lit", 1, 5),
            p("gl_sign_hospital_1x1", 2, 5),
            p("gl_sign_civic_2x1", 5, 5),
            p("gl_sign_hospital_1x1", 9, 5),
            p("la_win_casement_lit", 10, 5),
            p("la_awning_teal_2x1", 1, 6),
            # Ground-floor courtyard gate & clinic portal
            p("la_win_shop_2x1", 1, 7),
            p("m089_door_courtyard_gate_2x1", 5, 7),
            p("la_door_colonial_2x1", 9, 7),
        ],
    })

    # 14. Barrio Community Health Clinic (7x6)
    buildings.append({
        "id": "m089_barrio_health_clinic",
        "nameKo": "동네 보건소·클리니카",
        "nameEn": "Barrio Community Health Clinic",
        "category": "medical",
        "style": "latam-barrio-clinic",
        "interior": "clinic",
        "width": 7,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
        "tags": [
            "보건소", "클리니카", "동네의원", "병원", "진료소", "의료",
            "clinic", "health-center", "clinica", "medical", "barrio",
        ],
        "stamps": [
            deck("la_deck_conc", 0, 0, 7, 2),
            *wall_rows("la_wall_teal", 0, 2, 4, 7, ground_row=False),
            *wall_rows("gl_wall_civic_white", 0, 4, 6, 7, ground_row=True),
            # Grounded tinaco water cistern & AC unit
            p("la_prop_tinaco_1x1", 1, 0),
            p("la_prop_hvac", 5, 0),
            # Clinic upper signage & windows
            p("la_win_casement_lit", 1, 2),
            p("gl_sign_hospital_1x1", 3, 2),
            p("la_win_casement_lit", 5, 2),
            p("la_awning_teal_2x1", 1, 4),
            p("la_awning_teal_2x1", 4, 4),
            p("la_door_glass_2x1", 1, 5),
            p("la_win_shop_2x1", 4, 5),
        ],
    })

    # 15. Palace of Fine Arts Museum (15x10)
    buildings.append({
        "id": "m089_fine_arts_palace_museum",
        "nameKo": "국립 미술관·벨라스 아르테스 궁전",
        "nameEn": "Palace of Fine Arts Museum",
        "category": "culture",
        "style": "latam-bellas-artes",
        "interior": "museum",
        "width": 15,
        "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 6, "y": 9, "w": 2, "h": 1},
            {"x": 12, "y": 9, "w": 2, "h": 1},
        ],
        "tags": [
            "미술관", "박물관", "벨라스아르테스", "국립미술관", "문화예술", "돔궁전",
            "fine-arts", "museum", "bellas-artes", "art-gallery", "palace", "culture",
        ],
        "stamps": [
            # Tall central 7-wide white-marble dome rotunda (x=4..11, y=0..10)
            deck("la_deck_modern", 4, 0, 7, 2),
            *wall_rows("gl_wall_civic_white", 4, 2, 7, 7, ground_row=False),
            *wall_rows("gl_wall_sandstone", 4, 7, 10, 7, ground_row=True),
            # Flanking neoclassical exhibition wings (x=0..4 and x=11..15, y=2..10)
            deck("gl_deck_sand", 0, 2, 4, 2),
            *wall_rows("gl_wall_civic_white", 0, 4, 7, 4, ground_row=False),
            *wall_rows("gl_wall_sandstone", 0, 7, 10, 4, ground_row=True),
            deck("gl_deck_sand", 11, 2, 4, 2),
            *wall_rows("gl_wall_civic_white", 11, 4, 7, 4, ground_row=False),
            *wall_rows("gl_wall_sandstone", 11, 7, 10, 4, ground_row=True),
            # Dead-center glazed yellow-and-blue palace dome + gallery skylights + pediment
            p("m089_crown_azulejo_dome_3x2", 6, 0),
            p("gl_prop_skylight_2x1", 1, 2),
            p("gl_prop_skylight_2x1", 12, 2),
            p("m089_prop_neoclassic_pediment_3x1", 6, 2),
            # Beaux-Arts arched exhibition windows & civic museum frieze
            p("la_win_arched", 5, 4),
            p("la_win_arched", 7, 4),
            p("la_win_arched", 9, 4),
            p("la_win_arched", 1, 5),
            p("la_win_arched", 2, 5),
            p("la_win_arched", 12, 5),
            p("la_win_arched", 13, 5),
            p("gl_sign_civic_2x1", 6, 6),
            p("la_win_arched", 1, 7),
            p("la_win_arched", 2, 7),
            p("la_win_arched", 12, 7),
            p("la_win_arched", 13, 7),
            # Triple grand museum entrances
            p("la_door_colonial_2x1", 1, 9),
            p("la_win_arched", 4, 9),
            p("gl_door_civic_2x1", 6, 9),
            p("la_win_arched", 10, 9),
            p("la_door_colonial_2x1", 12, 9),
        ],
    })

    # 16. Teatro Colón-Style Grand Opera Theater (15x11)
    buildings.append({
        "id": "m089_teatro_colon_opera_house",
        "nameKo": "테아트로 콜론풍 대극장·오페라하우스",
        "nameEn": "Teatro Colón-Style Grand Opera Theater",
        "category": "culture",
        "style": "latam-opera-theater",
        "interior": "theater",
        "width": 15,
        "height": 11,
        "doorEvents": [
            {"x": 1, "y": 10, "w": 2, "h": 1},
            {"x": 6, "y": 10, "w": 2, "h": 1},
            {"x": 12, "y": 10, "w": 2, "h": 1},
        ],
        "tags": [
            "오페라극장", "대극장", "테아트로콜론", "공연장", "극장", "문화예술",
            "opera-house", "theater", "teatro-colon", "concert-hall", "beaux-arts", "culture",
        ],
        "stamps": [
            # Grand central auditorium & fly-loft volume (x=3..12, y=0..11)
            *sloped_roof("la_roof_tin_blue", 3, 0, 9, 3),
            *wall_rows("la_wall_yellow", 3, 3, 7, 9, ground_row=False),
            *wall_rows("gl_wall_sandstone", 3, 7, 11, 9, ground_row=True),
            # Flanking red-awning foyer & box-office wings (x=0..3 and x=12..15, y=3..11)
            deck("la_deck_terra", 0, 3, 3, 2),
            *wall_rows("la_wall_pink", 0, 5, 7, 3, ground_row=False),
            *wall_rows("gl_wall_sandstone", 0, 7, 11, 3, ground_row=True),
            deck("la_deck_terra", 12, 3, 3, 2),
            *wall_rows("la_wall_pink", 12, 5, 7, 3, ground_row=False),
            *wall_rows("gl_wall_sandstone", 12, 7, 11, 3, ground_row=True),
            # Classical theater pediment across upper facade & decorative skylights
            p("m089_prop_neoclassic_pediment_3x1", 6, 3),
            # Tiered opera-box colonnade balconies & arched foyer windows
            p("la_win_colonial_balc", 4, 5),
            p("la_win_colonial_balc", 6, 5),
            p("la_win_colonial_balc", 8, 5),
            p("la_win_colonial_balc", 10, 5),
            p("la_win_arched", 1, 6),
            p("la_win_arched", 13, 6),
            p("la_win_arched", 4, 7),
            p("gl_sign_civic_2x1", 6, 7),
            p("la_win_arched", 10, 7),
            p("la_awning_red_2x1", 1, 9),
            p("la_awning_red_2x1", 6, 9),
            p("la_awning_red_2x1", 12, 9),
            # Triple grand opera foyer entrances
            p("la_door_colonial_2x1", 1, 10),
            p("la_win_arched", 4, 10),
            p("gl_door_civic_2x1", 6, 10),
            p("la_win_arched", 10, 10),
            p("la_door_colonial_2x1", 12, 10),
        ],
    })

    # 17. Colonial Regional History & Archaeology Museum (11x8)
    buildings.append({
        "id": "m089_regional_history_museum",
        "nameKo": "식민지 향토사·고고학 박물관",
        "nameEn": "Colonial Regional History & Archaeology Museum",
        "category": "culture",
        "style": "latam-colonial-museum",
        "interior": "museum",
        "width": 11,
        "height": 8,
        "doorEvents": [{"x": 4, "y": 7, "w": 2, "h": 1}],
        "tags": [
            "박물관", "고고학박물관", "향토사박물관", "식민지저택", "문화",
            "museum", "history-museum", "archaeology", "colonial", "culture",
        ],
        "stamps": [
            *sloped_roof("la_roof_terra", 0, 0, 11, 2),
            *wall_rows("la_wall_yellow", 0, 2, 5, 11, ground_row=False),
            *wall_rows("la_wall_brick", 0, 5, 8, 11, ground_row=True),
            # Centered classical entry pediment & colonial wrought-iron upper balconies
            p("m089_prop_neoclassic_pediment_3x1", 4, 2),
            p("la_win_colonial_balc", 1, 3),
            p("la_win_colonial_balc", 9, 3),
            p("la_win_arched", 4, 4),
            p("la_win_arched", 6, 4),
            p("la_prop_bougainvillea_2x1", 1, 5),
            p("gl_sign_civic_2x1", 4, 5),
            p("la_prop_bougainvillea_2x1", 8, 5),
            # Wrought-iron museum courtyard portal + arched display bays
            p("la_win_shop_2x1", 1, 7),
            p("m089_door_courtyard_gate_2x1", 4, 7),
            p("la_win_shop_2x1", 8, 7),
        ],
    })

    # 18. Belle Époque Historic Central Train Station (15x10)
    buildings.append({
        "id": "m089_belle_epoque_central_station",
        "nameKo": "벨에포크 중앙 기차역 본관",
        "nameEn": "Belle Époque Historic Central Train Station",
        "category": "transit",
        "style": "latam-belle-epoque-station",
        "interior": "train_station",
        "width": 15,
        "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 6, "y": 9, "w": 2, "h": 1},
            {"x": 12, "y": 9, "w": 2, "h": 1},
        ],
        "tags": [
            "기차역", "중앙역", "철도역", "벨에포크", "유리캐노피", "교통",
            "train-station", "central-station", "railway", "trainshed", "belle-epoque", "transit",
        ],
        "stamps": [
            # Tall central 7-wide glazed concourse vault hall (x=4..11, y=0..10)
            deck("la_deck_modern", 4, 0, 7, 2),
            *wall_rows("la_wall_brick", 4, 2, 7, 7, ground_row=False),
            *wall_rows("gl_wall_civic_white", 4, 7, 10, 7, ground_row=True),
            # Flanking twin corner ticket & clock pavilions with blue-tin roofs (x=0..4 and x=11..15, y=1..10)
            *sloped_roof("la_roof_tin_blue", 0, 1, 4, 2),
            *wall_rows("la_wall_brick", 0, 3, 7, 4, ground_row=False),
            *wall_rows("gl_wall_civic_white", 0, 7, 10, 4, ground_row=True),
            *sloped_roof("la_roof_tin_blue", 11, 1, 4, 2),
            *wall_rows("la_wall_brick", 11, 3, 7, 4, ground_row=False),
            *wall_rows("gl_wall_civic_white", 11, 7, 10, 4, ground_row=True),
            # Dead-center arched iron-and-glass trainshed canopy + Cabildo clock gable
            p("m089_prop_trainshed_canopy_3x2", 6, 0),
            p("m089_prop_cabildo_clock_3x1", 6, 2),
            # Station concourse arched windows & wing ticket galleries
            p("la_win_arched", 1, 4),
            p("la_win_arched", 2, 4),
            p("la_win_arched", 5, 4),
            p("la_win_arched", 7, 4),
            p("la_win_arched", 9, 4),
            p("la_win_arched", 12, 4),
            p("la_win_arched", 13, 4),
            p("la_win_casement_lit", 1, 6),
            p("la_win_casement_lit", 2, 6),
            p("gl_sign_civic_2x1", 6, 6),
            p("la_win_casement_lit", 12, 6),
            p("la_win_casement_lit", 13, 6),
            p("gl_awning_blue_2x1", 1, 8),
            p("gl_awning_blue_2x1", 12, 8),
            # Triple ground-floor station entrances & waiting-room vitrines
            p("m089_door_courtyard_gate_2x1", 1, 9),
            p("la_win_arched", 4, 9),
            p("gl_door_terminal_2x1", 6, 9),
            p("la_win_arched", 10, 9),
            p("m089_door_courtyard_gate_2x1", 12, 9),
        ],
    })

    # 19. Andean Heritage Highland Rail Depot (13x8)
    buildings.append({
        "id": "m089_andean_heritage_rail_depot",
        "nameKo": "안데스 고원 식민지 철도역사",
        "nameEn": "Andean Heritage Highland Rail Depot",
        "category": "transit",
        "style": "latam-andean-depot",
        "interior": "train_station",
        "width": 13,
        "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 5, "y": 7, "w": 2, "h": 1},
        ],
        "tags": [
            "기차역", "철도역사", "안데스", "고원역", "식민지역사", "교통",
            "rail-depot", "train-station", "andean", "heritage-railway", "transit",
        ],
        "stamps": [
            # Central 7-wide yellow-stucco ticket concourse with arched trainshed canopy (x=3..10, y=0..8)
            deck("la_deck_terra", 3, 0, 7, 2),
            *wall_rows("la_wall_yellow", 3, 2, 8, 7, ground_row=True),
            # Flanking red-tin-roofed baggage & waiting wings (x=0..3 and x=10..13, y=2..8)
            *sloped_roof("la_roof_tin_red", 0, 2, 3, 2),
            *wall_rows("la_wall_yellow", 0, 4, 8, 3, ground_row=True),
            *sloped_roof("la_roof_tin_red", 10, 2, 3, 2),
            *wall_rows("la_wall_yellow", 10, 4, 8, 3, ground_row=True),
            # Dead-center iron-and-glass trainshed canopy on central deck
            p("m089_prop_trainshed_canopy_3x2", 5, 0),
            # Highland depot arched ticket windows & red passenger awnings
            p("la_win_arched", 4, 3),
            p("la_win_arched", 6, 3),
            p("la_win_arched", 8, 3),
            p("la_win_casement_lit", 1, 4),
            p("gl_sign_civic_2x1", 5, 5),
            p("la_win_casement_lit", 11, 4),
            p("la_awning_red_2x1", 1, 6),
            p("la_awning_red_2x1", 10, 6),
            # Ground-floor ticket hall & waiting-room entrances
            p("la_door_colonial_2x1", 1, 7),
            p("gl_door_terminal_2x1", 5, 7),
            p("la_win_shop_2x1", 10, 7),
        ],
    })

    # 20. Plaza Metro & Tramway Transit Pavilion (9x6)
    buildings.append({
        "id": "m089_metro_plaza_transit_station",
        "nameKo": "광장 지하철·트램 환승역사",
        "nameEn": "Plaza Metro & Tramway Transit Pavilion",
        "category": "transit",
        "style": "latam-metro-pavilion",
        "interior": "subway_station",
        "width": 9,
        "height": 6,
        "doorEvents": [
            {"x": 1, "y": 5, "w": 2, "h": 1},
            {"x": 6, "y": 5, "w": 2, "h": 1},
        ],
        "tags": [
            "지하철역", "트램역", "환승역", "기차역", "광장역사", "교통",
            "metro-station", "tram-station", "transit", "train-station", "pavilion",
        ],
        "stamps": [
            deck("la_deck_modern", 0, 0, 9, 2),
            *wall_rows("la_wall_glass", 0, 2, 4, 9, ground_row=False),
            *wall_rows("la_wall_modern", 0, 4, 6, 9, ground_row=True),
            # Dead-center arched glass-and-iron trainshed canopy over metro concourse
            p("m089_prop_trainshed_canopy_3x2", 3, 0),
            # Upper concourse signage & glazed waiting gallery
            p("la_win_brise", 1, 3),
            p("gl_sign_civic_2x1", 3, 3),
            p("la_win_brise", 7, 3),
            # Twin wide passenger gates flush on bottom row
            p("gl_door_terminal_2x1", 1, 5),
            p("la_win_arched", 4, 5),
            p("la_door_glass_2x1", 6, 5),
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
