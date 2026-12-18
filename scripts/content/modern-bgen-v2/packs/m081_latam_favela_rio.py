"""Pack `m081_latam_favela_rio` — 브라질 리우·상파울루 계단식 파벨라 주택·코너 바·삼바 카페 20종 (Global Modern 2,000).

Generates 6 bespoke 16px modular architectural parts (`m081_*`) into:
  tiledata/modern-city/global2000/packs/m081_latam_favela_rio/parts/
and compiles 20 distinct Rio de Janeiro & São Paulo terracotta and vibrant primary-color
stepped favela houses, corner boteco bars, samba cafés, hillside duplexes, padaria/barber
storefronts, and rooftop laje terraces via `build_modern_pack(...)` into:
  tiledata/modern-city/global2000/packs/m081_latam_favela_rio/

Strict guarantees:
  - Locked `fable-city.json` palette (pv=0, av=0, #000000=0px, dark0Ratio<=0.32, pixelDiff=0)
  - Every bespoke part verified as a single 8-connected opaque component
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

PACK_ID = "m081_latam_favela_rio"
PACK_CODE = "m081"
REGION = "latam"
PACK_TITLE = "브라질 리우·상파울루 계단식 파벨라 주택·코너 바·삼바 카페 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


def _assert_single_8conn(im: Image.Image, label: str) -> None:
    """Verify that a bespoke modular part consists of exactly 1 8-connected opaque component."""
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
# 6 Bespoke Rio / São Paulo Favela Architectural Parts (`m081_*`)
# ---------------------------------------------------------------------------

def make_m081_awning_tin_leanto_2x1() -> Image.Image:
    """32x16 Corrugated galvanized & weathered-rust tin lean-to canopy (`cobertura de zinco`)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("steel", 1)
    st_dk = rc("steel", 2)
    st_md = rc("steel", 4)
    st_hi = rc("steel", 5)
    st_top = rc("steel", 6)
    ru_lo = rc("rooftile", 2)
    ru_md = rc("rooftile", 3)
    ru_hi = rc("rooftile", 4)
    wd_out = rc("wood", 1)
    wd_md = rc("wood", 4)
    wd_hi = rc("cedar", 4)

    # 1. Top wall ledger beam & flashing rail (y=2..4)
    _fill(im, 1, 2, 31, 4, st_out)
    _fill(im, 2, 2, 30, 3, st_hi)
    _fill(im, 2, 3, 30, 4, st_dk)

    # 2. Sloped corrugated tin roof sheet (x=1..31, y=4..12)
    _fill(im, 1, 4, 31, 12, st_out)
    for y in range(4, 11):
        for x in range(2, 30):
            flute = (x - 2) % 3
            # Occasional sun-weathered rust streak on realistic Rio tin sheets
            is_rust = (x in (8, 9, 10, 21, 22) and y >= 5) or (x in (14, 15) and y >= 8)
            if is_rust:
                col = ru_hi if flute == 0 else (ru_md if flute == 1 else ru_lo)
            elif y <= 5:
                col = st_top if flute == 0 else (st_hi if flute == 1 else st_md)
            elif y <= 8:
                col = st_hi if flute == 0 else (st_md if flute == 1 else st_dk)
            else:
                col = st_md if flute == 0 else (st_dk if flute == 1 else st_out)
            _set(im, x, y, col)
        # Galvanized lap-seam rivet row at y=7
        if y == 7:
            for rx in range(3, 29, 6):
                _set(im, rx, y, st_top)

    # 3. Corrugated front drip edge & under-eave shadow beam (y=11..13)
    for x in range(1, 31):
        flute = (x - 1) % 3
        _set(im, x, 11, st_hi if flute == 0 else st_dk)
        _set(im, x, 12, st_out if flute == 2 else wd_out)
    _fill(im, 2, 12, 30, 13, wd_out)
    _fill(im, 3, 12, 29, 13, wd_md)

    # 4. Left & right slim timber support brackets (connected directly to beam)
    for px in (2, 28):
        _fill(im, px, 12, px + 2, 16, wd_out)
        _fill(im, px, 13, px + 1, 16, wd_hi)
        # Angled knee brace under canopy
        bx = px + 2 if px == 2 else px - 1
        _set(im, bx, 13, wd_out)
        _set(im, bx, 14, wd_md)
    return im


def make_m081_prop_laje_tank_wash_2x1() -> Image.Image:
    """32x16 Iconic Rio rooftop `laje` blue polymer water tank (`caixa d'água`) + washing line."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    cn_out = rc("concrete", 0)
    cn_lo = rc("concrete", 2)
    cn_md = rc("concrete", 4)
    cn_hi = rc("concrete", 5)
    cn_top = rc("concrete", 6)
    br_lo = rc("brick", 2)
    br_md = rc("brick", 4)
    br_hi = rc("brick", 5)
    bl_out = rc("blue", 0)
    bl_dk = rc("blue", 1)
    bl_lo = rc("blue", 2)
    bl_md = rc("blue", 3)
    bl_hi = rc("blue", 4)
    bl_top = rc("blue", 5)
    st_out = rc("steel", 1)
    st_md = rc("steel", 4)
    st_hi = rc("steel", 5)
    wh_md = rc("white", 4)
    wh_top = rc("white", 6)

    # 1. Grounded continuous concrete laje terrace curb uniting tank + drying line (y=13..16)
    _fill(im, 1, 13, 31, 16, cn_out)
    _fill(im, 2, 13, 30, 14, cn_top)
    _fill(im, 2, 14, 30, 15, cn_md)
    for gx in (7, 15, 23):
        _set(im, gx, 14, cn_lo)

    # 2. Left exposed-brick water tank plinth stand (x=2..11, y=10..13)
    _fill(im, 2, 10, 11, 13, cn_out)
    _fill(im, 2, 10, 11, 11, cn_hi)
    _fill(im, 3, 11, 10, 13, br_md)
    _set(im, 4, 11, br_hi)
    _set(im, 7, 11, br_lo)
    _set(im, 5, 12, br_lo)
    _set(im, 8, 12, br_hi)

    # 3. Iconic Rio bright-blue ribbed cylindrical water tank `caixa d'água` (x=2..11, y=1..10)
    _fill(im, 4, 1, 9, 3, bl_out)
    _fill(im, 5, 1, 8, 2, bl_top)
    _fill(im, 3, 2, 10, 4, bl_out)
    _fill(im, 4, 2, 9, 3, bl_top)
    _fill(im, 2, 3, 11, 10, bl_out)
    _fill(im, 3, 3, 10, 10, bl_md)
    _fill(im, 3, 3, 7, 10, bl_hi)
    _fill(im, 4, 3, 6, 10, bl_top)
    _fill(im, 9, 3, 10, 10, bl_dk)
    # Horizontal molded polymer tank ribs
    for ry in (5, 8):
        _fill(im, 2, ry, 11, ry + 1, bl_lo)
        _fill(im, 3, ry, 7, ry + 1, bl_hi)
    # White PVC outlet pipe descending from tank into masonry stand
    _fill(im, 10, 8, 12, 13, st_out)
    _fill(im, 10, 8, 11, 13, wh_top)

    # 4. Twin steel clothesline masts (left next to tank x=11..13, right x=28..30)
    _fill(im, 11, 3, 13, 13, st_out)
    _fill(im, 11, 3, 12, 13, st_hi)
    _fill(im, 28, 3, 30, 13, st_out)
    _fill(im, 28, 3, 29, 13, st_hi)
    # Taut drying line wire across x=12..29 at y=4
    _fill(im, 12, 4, 29, 5, st_out)
    _fill(im, 13, 4, 28, 5, st_md)

    # 5. Vibrant Brazilian sun-drying laundry shirts & towel hanging from wire (y=5..11)
    garments = [
        (13, 16, 10, rc("yellow", 1), rc("yellow", 4), rc("yellow", 5)),
        (17, 20, 11, rc("green", 1), rc("green", 3), rc("green", 5)),
        (21, 24, 10, rc("pink", 1), rc("pink", 3), rc("pink", 5)),
        (25, 28, 11, rc("steel", 2), wh_md, wh_top),
    ]
    for gx0, gx1, gy1, c_out, c_md, c_hi in garments:
        _fill(im, gx0, 5, gx1, gy1, c_out)
        _fill(im, gx0 + 1, 5, gx1 - 1, gy1 - 1, c_md)
        _set(im, gx0, 5, c_hi)
        _set(im, gx0 + 1, 6, c_hi)
        _set(im, gx0 + 1, 7, c_hi)
        # Tiny wooden clothespin perched on line
        _set(im, gx0 + 1, 4, rc("cedar", 4))
    return im


def make_m081_door_hillside_stair_2x1() -> Image.Image:
    """32x16 Stepped hillside concrete & Selarón mosaic-tile stair porch entrance (`escadaria`)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    cn_out = rc("concrete", 0)
    cn_lo = rc("concrete", 2)
    cn_md = rc("concrete", 4)
    cn_hi = rc("concrete", 5)
    cn_top = rc("concrete", 6)
    tl_out = rc("teal", 0)
    tl_md = rc("teal", 3)
    tl_hi = rc("teal", 5)
    br_lo = rc("brick", 2)
    br_md = rc("brick", 4)
    br_hi = rc("brick", 5)
    wd_out = rc("wood", 0)
    wd_lo = rc("wood", 2)
    wd_md = rc("cedar", 3)
    wd_hi = rc("cedar", 5)
    yl_md = rc("yellow", 3)
    yl_hi = rc("yellow", 5)
    bl_md = rc("blue", 3)
    bl_hi = rc("blue", 4)
    rd_md = rc("red", 3)
    gn_md = rc("green", 3)
    st_out = rc("steel", 1)
    st_hi = rc("steel", 5)

    # 1. Sunlit turquoise & concrete porch canopy lintel (y=0..3)
    _fill(im, 1, 0, 31, 3, cn_out)
    _fill(im, 2, 0, 30, 1, cn_top)
    _fill(im, 2, 1, 30, 2, tl_hi)
    _fill(im, 2, 2, 30, 3, tl_md)

    # 2. Left cream/yellow plastered pilaster & right exposed-brick cheek wall (y=3..11)
    _fill(im, 1, 3, 31, 11, cn_out)
    _fill(im, 2, 3, 6, 11, rc("yellow", 4))
    _fill(im, 2, 3, 3, 11, rc("yellow", 5))
    _fill(im, 26, 3, 30, 11, br_md)
    for by in (4, 7, 9):
        _set(im, 27, by, br_hi)
        _set(im, 28, by + 1, br_lo)

    # 3. Recessed hillside painted timber door + warm transom (x=6..19, y=3..11)
    _fill(im, 6, 3, 19, 11, wd_out)
    _fill(im, 7, 4, 18, 11, wd_md)
    _fill(im, 8, 4, 17, 6, yl_hi)
    _set(im, 12, 4, wd_lo)
    _set(im, 12, 5, wd_lo)
    _fill(im, 8, 7, 12, 10, wd_lo)
    _fill(im, 9, 8, 11, 9, wd_hi)
    _fill(im, 13, 7, 17, 10, wd_lo)
    _fill(im, 14, 8, 16, 9, wd_hi)
    _set(im, 16, 8, yl_hi)  # brass knob

    # 4. Adjacent small louvered porch peek window & painted house-number tile (x=19..26, y=3..11)
    _fill(im, 19, 3, 26, 11, tl_out)
    _fill(im, 20, 4, 25, 10, tl_md)
    _fill(im, 21, 5, 24, 9, rc("glass", 2))
    _set(im, 21, 5, rc("glass", 5))
    _set(im, 23, 6, yl_hi)
    _fill(im, 20, 9, 25, 10, cn_top)

    # 5. Stepped concrete & Escadaria Selarón colorful mosaic-tile riser steps (y=10..16, flush bottom)
    # Upper landing tread & colorful mosaic riser (y=10..13)
    _fill(im, 1, 10, 31, 13, cn_out)
    _fill(im, 2, 10, 30, 11, cn_top)
    mosaic_top = (yl_hi, bl_hi, rd_md, gn_md, yl_md, tl_hi)
    for idx, sx in enumerate(range(2, 30, 2)):
        col = mosaic_top[idx % len(mosaic_top)]
        _fill(im, sx, 11, min(30, sx + 2), 12, col)
    _fill(im, 2, 12, 30, 13, cn_lo)

    # Lower street step tread & mosaic riser flush to bottom y=15 (y=13..16)
    _fill(im, 1, 13, 31, 16, cn_out)
    _fill(im, 2, 13, 30, 14, cn_hi)
    mosaic_bot = (rd_md, yl_hi, tl_hi, bl_md, gn_md, rd_md)
    for idx, sx in enumerate(range(2, 30, 2)):
        col = mosaic_bot[idx % len(mosaic_bot)]
        _fill(im, sx, 14, min(30, sx + 2), 15, col)
    _fill(im, 2, 15, 30, 16, cn_out)

    # 6. Slim steel hillside handrail descending right side of steps
    _fill(im, 26, 7, 29, 9, st_out)
    _fill(im, 26, 7, 28, 8, st_hi)
    _fill(im, 27, 9, 30, 11, st_out)
    _fill(im, 27, 9, 29, 10, st_hi)
    _fill(im, 28, 11, 30, 14, st_out)
    _set(im, 28, 11, st_hi)
    return im


def make_m081_awning_samba_bar_2x1() -> Image.Image:
    """32x16 Festive Rio boteco green-and-yellow striped canopy with glowing string lights."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("steel", 1)
    st_md = rc("steel", 4)
    gn_out = rc("green", 0)
    gn_lo = rc("green", 2)
    gn_md = rc("green", 3)
    gn_hi = rc("green", 4)
    gn_top = rc("green", 5)
    yl_lo = rc("yellow", 2)
    yl_md = rc("yellow", 3)
    yl_hi = rc("yellow", 4)
    yl_top = rc("yellow", 5)
    bl_lo = rc("blue", 1)
    bl_md = rc("blue", 3)
    or_hi = rc("orange", 4)

    # 1. Top steel awning bar (y=1..3)
    _fill(im, 1, 1, 31, 3, st_out)
    _fill(im, 2, 2, 30, 3, st_md)

    # 2. Sloped Brazilian green & golden-yellow striped canopy (y=3..11)
    _fill(im, 1, 3, 31, 12, gn_out)
    for y in range(3, 11):
        for x in range(2, 30):
            is_green = ((x - 2) // 4) % 2 == 0
            if y <= 4:
                col = gn_top if is_green else yl_top
            elif y <= 7:
                col = gn_hi if is_green else yl_hi
            elif y <= 9:
                col = gn_md if is_green else yl_md
            else:
                col = gn_lo if is_green else yl_lo
            _set(im, x, y, col)

    # 3. Royal-blue Brazilian accent stripe + scalloped valance (y=10..13)
    _fill(im, 2, 10, 30, 11, bl_md)
    for x in range(2, 30):
        is_green = ((x - 2) // 4) % 2 == 0
        scallop = (x - 2) % 4 in (1, 2)
        _set(im, x, 11, gn_md if is_green else yl_md)
        if scallop:
            _set(im, x, 12, gn_lo if is_green else yl_lo)
            _set(im, x, 13, bl_lo)
        else:
            _set(im, x, 12, bl_lo)

    # 4. Warm glowing samba festoon string-bulbs tucked directly beneath valance
    for bx in (4, 10, 16, 22, 27):
        _set(im, bx, 13, st_out)
        _set(im, bx, 14, yl_top)
        _set(im, bx + 1, 14, or_hi)
    return im


def make_m081_prop_mosaic_mural_2x1() -> Image.Image:
    """32x16 Vibrant Rio Lapa / favela painted street-art & azulejo mosaic mural wall panel."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    br_out = rc("brick", 0)
    br_lo = rc("brick", 2)
    br_hi = rc("brick", 4)
    cr_top = rc("cream", 6)
    tl_md = rc("teal", 3)
    tl_hi = rc("teal", 4)
    tl_top = rc("teal", 5)
    bl_lo = rc("blue", 1)
    bl_md = rc("blue", 3)
    bl_hi = rc("blue", 4)
    yl_md = rc("yellow", 3)
    yl_hi = rc("yellow", 4)
    yl_top = rc("yellow", 5)
    or_md = rc("orange", 3)
    or_hi = rc("orange", 4)
    pk_md = rc("pink", 3)
    pk_hi = rc("pink", 4)
    rd_md = rc("red", 3)
    gn_lo = rc("foliage", 2)
    gn_md = rc("foliage", 4)
    gn_hi = rc("foliage", 5)

    # 1. Raised terracotta & cream azulejo frame (x=1..31, y=1..15)
    _fill(im, 1, 1, 31, 15, br_out)
    _fill(im, 2, 2, 30, 14, cr_top)
    _fill(im, 2, 13, 30, 14, br_hi)
    # Corner blue & yellow ceramic tile studs
    for cx, cy in ((2, 2), (29, 2), (2, 13), (29, 13)):
        _set(im, cx, cy, bl_md)

    # 2. Tropical sky & Guanabara bay ocean bands (x=3..29, y=3..13)
    _fill(im, 3, 3, 29, 9, tl_hi)
    _fill(im, 3, 3, 29, 5, tl_top)
    _fill(im, 3, 9, 29, 13, bl_md)
    _fill(im, 3, 11, 29, 13, bl_lo)
    # Crisp ocean wave foam highlights
    for wx in (4, 8, 13, 18, 23, 27):
        _set(im, wx, 10, cr_top)
        _set(im, wx + 1, 11, bl_hi)

    # 3. Radiant golden sunburst in center sky (x=12..20, y=3..8)
    _fill(im, 14, 4, 18, 8, yl_top)
    _fill(im, 13, 5, 19, 8, yl_hi)
    _fill(im, 15, 5, 17, 7, or_hi)
    for rx, ry in ((12, 4), (15, 3), (19, 4), (12, 7), (19, 7)):
        _set(im, rx, ry, yl_md)

    # 4. Lush green Sugarloaf & Corcovado tropical hills (left & right)
    _fill(im, 7, 7, 13, 10, gn_md)
    _fill(im, 8, 6, 12, 8, gn_hi)
    _fill(im, 19, 7, 25, 10, gn_lo)
    _fill(im, 20, 6, 24, 8, gn_md)
    _set(im, 21, 5, gn_hi)

    # 5. Vibrant miniature geometric favela houses flanking left & right mural edges
    _fill(im, 3, 6, 7, 10, pk_hi)
    _fill(im, 3, 6, 7, 7, rd_md)
    _set(im, 4, 8, yl_top)
    _set(im, 5, 8, tl_md)
    _fill(im, 25, 6, 29, 10, or_md)
    _fill(im, 25, 6, 29, 7, yl_hi)
    _set(im, 26, 8, bl_hi)
    _set(im, 27, 8, pk_md)
    # Bottom terracotta mosaic bead accent
    for mx in range(4, 28, 3):
        _set(im, mx, 13, br_lo)
    return im


def make_m081_win_cobogo_louver_1x1() -> Image.Image:
    """16x16 Brazilian `cobogó` colorful perforated hollow-block louver screen window."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    cn_out = rc("concrete", 0)
    cn_lo = rc("concrete", 2)
    cn_md = rc("concrete", 4)
    cw_hi = rc("coolwhite", 5)
    rt_lo = rc("rooftile", 2)
    rt_md = rc("rooftile", 4)
    rt_hi = rc("rooftile", 5)
    tl_md = rc("teal", 3)
    tl_hi = rc("teal", 5)
    gl_dk = rc("glass", 1)
    gl_md = rc("glass", 2)
    yl_hi = rc("yellow", 4)

    # 1. Crisp sunlit concrete outer casing (x=1..15, y=1..15)
    _fill(im, 1, 1, 15, 15, cn_out)
    _fill(im, 1, 1, 15, 2, cw_hi)
    _fill(im, 1, 2, 2, 14, cw_hi)
    _fill(im, 14, 2, 15, 14, cn_lo)

    # 2. Perforated terracotta & turquoise cobogó hollow-block grid (x=2..14, y=2..13)
    _fill(im, 2, 2, 14, 13, rt_md)
    # Sunlit top-left lattice ribs + shaded lower edges
    for gy in (2, 6, 10):
        _fill(im, 2, gy, 14, gy + 1, rt_hi)
    for gx in (2, 6, 10):
        _fill(im, gx, 2, gx + 1, 13, rt_hi)
    # 3x3 recessed ventilated cobogó louver apertures with alternating turquoise accent cells
    for r_idx, py in enumerate((3, 7, 11)):
        for c_idx, px in enumerate((3, 7, 11)):
            h_cell = 2 if py < 11 else 2
            _fill(im, px, py, px + 3, min(13, py + h_cell), gl_dk)
            # Center breeze-block cross/diamond louver fin
            if (r_idx + c_idx) % 2 == 0:
                _set(im, px + 1, py, tl_hi)
                _set(im, px + 1, min(12, py + 1), tl_md)
            else:
                _set(im, px + 1, py, yl_hi if r_idx == 1 else gl_md)
                _set(im, px + 2, min(12, py + 1), rt_lo)

    # 3. Projecting sunlit concrete sill (y=13..15)
    _fill(im, 1, 13, 15, 14, cw_hi)
    _fill(im, 1, 14, 15, 15, cn_md)
    return im


def build_bespoke_parts() -> list[Path]:
    creators = {
        "m081_awning_tin_leanto_2x1": make_m081_awning_tin_leanto_2x1,
        "m081_prop_laje_tank_wash_2x1": make_m081_prop_laje_tank_wash_2x1,
        "m081_door_hillside_stair_2x1": make_m081_door_hillside_stair_2x1,
        "m081_awning_samba_bar_2x1": make_m081_awning_samba_bar_2x1,
        "m081_prop_mosaic_mural_2x1": make_m081_prop_mosaic_mural_2x1,
        "m081_win_cobogo_louver_1x1": make_m081_win_cobogo_louver_1x1,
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


BR_BASE_TAGS = [
    "country:br",
    "브라질",
    "리우",
    "리우데자네이루",
    "상파울루",
    "파벨라",
    "brazil",
    "rio",
    "sao-paulo",
    "favela",
]


# ---------------------------------------------------------------------------
# 20 Distinct Rio & São Paulo Stepped Favela Houses, Corner Botecos,
# Samba Cafés, Hillside Duplexes, Storefronts & Laje Terraces
# ---------------------------------------------------------------------------

def build_specs() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Rocinha stepped exposed-brick favela house (7x8)
    buildings.append({
        "id": "m081_rocinha_stepped_brick_house",
        "nameKo": "호시냐 계단식 적벽돌 파벨라 주택",
        "nameEn": "Rocinha Stepped Brick Favela House",
        "category": "residential",
        "style": "br-favela-brick",
        "interior": "house",
        "width": 7,
        "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 5, "y": 7, "w": 1, "h": 1},
        ],
        "tags": [*BR_BASE_TAGS, "호시냐", "적벽돌", "계단식주택", "라제", "rocinha", "brick-house", "stepped", "laje"],
        "stamps": [
            # Tall left exposed-brick volume with concrete laje terrace (x=0..4, y=0..8)
            deck("la_deck_conc", 0, 0, 4, 2),
            *wall_rows("la_wall_brick", 0, 2, 8, 4, ground_row=True),
            # Stepped lower sunlit yellow hillside annex with corrugated blue tin roof (x=4..7, y=2..8)
            *sloped_roof("la_roof_tin_blue", 4, 2, 3, 2),
            *wall_rows("la_wall_yellow", 4, 4, 6, 3, ground_row=False),
            *wall_rows("la_wall_brick", 4, 6, 8, 3, ground_row=True),
            # Grounded rooftop water tank + washing line on concrete laje
            p("m081_prop_laje_tank_wash_2x1", 1, 0),
            # Cobogó ventilation screens & lived-in casement windows
            p("m081_win_cobogo_louver_1x1", 1, 3),
            p("la_win_casement_lit", 2, 3),
            p("la_win_casement_lit", 1, 5),
            p("m081_win_cobogo_louver_1x1", 2, 5),
            p("la_win_casement", 5, 5),
            p("m081_awning_tin_leanto_2x1", 1, 6),
            # Ground-floor mosaic stair porch + side alley timber door
            p("m081_door_hillside_stair_2x1", 1, 7),
            p("la_door_house_1x1", 5, 7),
        ],
    })

    # 2. Corner samba boteco bar (8x7)
    buildings.append({
        "id": "m081_boteco_esquina_samba",
        "nameKo": "코너 삼바 보테코 바",
        "nameEn": "Corner Samba Boteco Bar",
        "category": "restaurant",
        "style": "br-boteco-bar",
        "interior": "bar",
        "width": 8,
        "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 2, "h": 1},
            {"x": 5, "y": 6, "w": 2, "h": 1},
        ],
        "tags": [*BR_BASE_TAGS, "보테코", "코너바", "삼바바", "선술집", "boteco", "corner-bar", "samba", "pub"],
        "stamps": [
            # Tall left yellow residential upper + teal ground boteco (x=0..5, y=0..7)
            *sloped_roof("la_roof_terra", 0, 0, 5, 2),
            *wall_rows("la_wall_yellow", 0, 2, 5, 5, ground_row=False),
            *wall_rows("la_wall_teal", 0, 5, 7, 5, ground_row=True),
            # Stepped right exposed-brick bar patio annex with concrete laje (x=5..8, y=2..7)
            deck("la_deck_conc", 5, 2, 3, 2),
            *wall_rows("la_wall_brick", 5, 4, 7, 3, ground_row=True),
            # Grounded rooftop water tank + washing line on right patio deck
            p("m081_prop_laje_tank_wash_2x1", 5, 2),
            # Upper balconies, cantina signboard & vertical street blade sign
            p("la_win_colonial_balc", 1, 3),
            p("la_win_casement_lit", 3, 3),
            p("la_sign_cantina_2x1", 1, 4),
            p("la_sign_vert_1x2", 4, 3),
            p("m081_awning_samba_bar_2x1", 1, 5),
            p("m081_awning_tin_leanto_2x1", 5, 5),
            # Ground-floor boteco swinging doors + roll-up corner bar shutter
            p("la_door_cantina_2x1", 1, 6),
            p("m081_win_cobogo_louver_1x1", 3, 6),
            p("la_door_shutter_2x1", 5, 6),
        ],
    })

    # 3. Santa Teresa terrace samba café (8x8)
    buildings.append({
        "id": "m081_santa_teresa_samba_cafe",
        "nameKo": "산타테레자 테라스 삼바 카페",
        "nameEn": "Santa Teresa Terrace Samba Cafe",
        "category": "cafe",
        "style": "br-santa-teresa",
        "interior": "cafe",
        "width": 8,
        "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 5, "y": 7, "w": 2, "h": 1},
        ],
        "tags": [*BR_BASE_TAGS, "산타테레자", "삼바카페", "테라스카페", "보헤미안", "santa-teresa", "samba-cafe", "terrace", "cafe"],
        "stamps": [
            # Left bohemian pink hillside villa with clay barrel roof (x=0..5, y=0..8)
            *sloped_roof("la_roof_terra", 0, 0, 5, 2),
            *wall_rows("la_wall_pink", 0, 2, 8, 5, ground_row=True),
            # Stepped right terracotta-deck outdoor café lounge wing (x=5..8, y=2..8)
            deck("la_deck_terra", 5, 2, 3, 2),
            *wall_rows("la_wall_yellow", 5, 4, 6, 3, ground_row=False),
            *wall_rows("la_wall_brick", 5, 6, 8, 3, ground_row=True),
            # Grounded bougainvillea + solar heater on terracotta terrace deck
            p("la_prop_bougainvillea_2x1", 1, 2),
            p("la_prop_tinaco_1x1", 6, 2),
            # Upper arched windows, Juliet balcony & street-art mosaic mural
            p("la_win_colonial_balc", 1, 3),
            p("la_win_arched", 3, 3),
            p("m081_prop_mosaic_mural_2x1", 1, 5),
            p("la_win_casement_lit", 6, 5),
            p("m081_awning_samba_bar_2x1", 1, 6),
            p("la_awning_orange_2x1", 5, 6),
            # Ground-floor colonial cafe portal + cantina terrace entry
            p("la_door_colonial_2x1", 1, 7),
            p("la_win_casement_lit", 3, 7),
            p("la_door_cantina_2x1", 5, 7),
        ],
    })

    # 4. Vidigal rooftop laje duplex (6x8)
    buildings.append({
        "id": "m081_vidigal_duplex_laje",
        "nameKo": "비지갈 옥상 라제 복층 주택",
        "nameEn": "Vidigal Rooftop Laje Duplex",
        "category": "residential",
        "style": "br-favela-duplex",
        "interior": "house",
        "width": 6,
        "height": 8,
        "doorEvents": [{"x": 1, "y": 7, "w": 2, "h": 1}],
        "tags": [*BR_BASE_TAGS, "비지갈", "복층주택", "라제", "옥상테라스", "vidigal", "duplex", "laje", "hillside"],
        "stamps": [
            # Tall left turquoise-over-brick duplex tower (x=0..4, y=0..8)
            deck("la_deck_conc", 0, 0, 4, 2),
            *wall_rows("la_wall_teal", 0, 2, 5, 4, ground_row=False),
            *wall_rows("la_wall_brick", 0, 5, 8, 4, ground_row=True),
            # Offset right lower yellow stair annex with corrugated red tin roof (x=4..6, y=3..8)
            *sloped_roof("la_roof_tin_red", 4, 3, 2, 2),
            *wall_rows("la_wall_yellow", 4, 5, 8, 2, ground_row=True),
            # Grounded rooftop laje water tank + drying shirts
            p("m081_prop_laje_tank_wash_2x1", 1, 0),
            # Facade windows & mosaic mural
            p("la_win_colonial_balc", 1, 3),
            p("m081_win_cobogo_louver_1x1", 2, 3),
            p("la_win_casement_lit", 1, 5),
            p("la_win_casement", 2, 5),
            p("m081_win_cobogo_louver_1x1", 4, 6),
            p("m081_awning_tin_leanto_2x1", 1, 6),
            # Hillside mosaic stair porch entrance
            p("m081_door_hillside_stair_2x1", 1, 7),
        ],
    })

    # 5. Hillside padaria neighborhood bakery (8x6)
    buildings.append({
        "id": "m081_padaria_morro_bakery",
        "nameKo": "언덕길 파다리아 동네 빵집",
        "nameEn": "Hillside Padaria Neighborhood Bakery",
        "category": "cafe",
        "style": "br-padaria-shop",
        "interior": "bakery",
        "width": 8,
        "height": 6,
        "doorEvents": [
            {"x": 1, "y": 5, "w": 2, "h": 1},
            {"x": 5, "y": 5, "w": 2, "h": 1},
        ],
        "tags": [*BR_BASE_TAGS, "파다리아", "빵집", "베이커리", "동네상점", "padaria", "bakery", "cafe", "storefront"],
        "stamps": [
            # Left sunny yellow bakery storefront with terracotta tile roof (x=0..5, y=0..6)
            *sloped_roof("la_roof_terra", 0, 0, 5, 2),
            *wall_rows("la_wall_yellow", 0, 2, 6, 5, ground_row=True),
            # Right concrete-deck oven & pastry annex (x=5..8, y=1..6)
            deck("la_deck_conc", 5, 1, 3, 2),
            *wall_rows("la_wall_brick", 5, 3, 6, 3, ground_row=True),
            # Grounded roof tinaco + AC condenser on concrete deck
            p("la_prop_tinaco_1x1", 5, 1),
            p("la_prop_hvac", 6, 1),
            # Upper windows, cantina sign & striped awnings
            p("la_win_casement_lit", 1, 3),
            p("la_sign_cantina_2x1", 2, 3),
            p("m081_win_cobogo_louver_1x1", 6, 3),
            p("la_awning_orange_2x1", 1, 4),
            p("m081_awning_tin_leanto_2x1", 5, 4),
            # Ground-floor bakery glass door + display window + service shutter
            p("la_door_glass_2x1", 1, 5),
            p("la_win_shop_2x1", 3, 5),
            p("la_door_shutter_2x1", 5, 5),
        ],
    })

    # 6. Lapa mosaic barbershop & upper flat (6x7)
    buildings.append({
        "id": "m081_barbearia_lapa_shop",
        "nameKo": "라파 모자이크 바버숍·이발소",
        "nameEn": "Lapa Mosaic Barbershop",
        "category": "service",
        "style": "br-lapa-shop",
        "interior": "barbershop",
        "width": 6,
        "height": 7,
        "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}],
        "tags": [*BR_BASE_TAGS, "라파", "바버숍", "이발소", "모자이크", "lapa", "barbershop", "barbearia", "service"],
        "stamps": [
            # Left vibrant pink upper flat + teal ground barbershop (x=0..4, y=0..7)
            *sloped_roof("la_roof_tin_blue", 0, 0, 4, 2),
            *wall_rows("la_wall_pink", 0, 2, 5, 4, ground_row=False),
            *wall_rows("la_wall_teal", 0, 5, 7, 4, ground_row=True),
            # Right stepped brick stair/utility annex with concrete laje (x=4..6, y=2..7)
            deck("la_deck_conc", 4, 2, 2, 2),
            *wall_rows("la_wall_brick", 4, 4, 7, 2, ground_row=True),
            # Grounded satellite dish on laje
            p("la_prop_sat_dish", 4, 2),
            # Upper windows, mural, vertical blade sign & canopy
            p("la_win_casement_lit", 1, 3),
            p("la_win_casement", 2, 3),
            p("la_sign_vert_1x2", 3, 3),
            p("m081_prop_mosaic_mural_2x1", 4, 4),
            p("la_awning_teal_2x1", 1, 5),
            # Roll-up painted shop shutter entrance + side cobogó
            p("la_door_shutter_2x1", 1, 6),
            p("m081_win_cobogo_louver_1x1", 4, 6),
        ],
    })

    # 7. Selarón mosaic stepped townhouse (7x9)
    buildings.append({
        "id": "m081_selaron_mosaic_townhouse",
        "nameKo": "셀라론 계단 모자이크 연립주택",
        "nameEn": "Selaron Mosaic Stepped Townhouse",
        "category": "residential",
        "style": "br-selaron-hillside",
        "interior": "house",
        "width": 7,
        "height": 9,
        "doorEvents": [
            {"x": 1, "y": 8, "w": 2, "h": 1},
            {"x": 5, "y": 8, "w": 1, "h": 1},
        ],
        "tags": [*BR_BASE_TAGS, "셀라론", "모자이크", "계단주택", "연립주택", "selaron", "mosaic", "townhouse", "hillside"],
        "stamps": [
            # Tall left yellow/pink/brick 3-story tower with laje terrace (x=0..4, y=0..9)
            deck("la_deck_conc", 0, 0, 4, 2),
            *wall_rows("la_wall_yellow", 0, 2, 5, 4, ground_row=False),
            *wall_rows("la_wall_pink", 0, 5, 7, 4, ground_row=False),
            *wall_rows("la_wall_brick", 0, 7, 9, 4, ground_row=True),
            # Stepped right terracotta-roofed brick townhouse annex (x=4..7, y=2..9)
            *sloped_roof("la_roof_terra", 4, 2, 3, 2),
            *wall_rows("la_wall_teal", 4, 4, 7, 3, ground_row=False),
            *wall_rows("la_wall_brick", 4, 7, 9, 3, ground_row=True),
            # Grounded rooftop laje water tank + washing line
            p("m081_prop_laje_tank_wash_2x1", 1, 0),
            # Cascading bougainvillea, balconies, mosaic mural & cobogó screens
            p("la_win_colonial_balc", 1, 3),
            p("la_win_arched", 2, 3),
            p("la_prop_bougainvillea_2x1", 1, 4),
            p("m081_prop_mosaic_mural_2x1", 1, 5),
            p("la_win_casement_lit", 5, 5),
            p("m081_win_cobogo_louver_1x1", 5, 6),
            p("la_awning_red_2x1", 1, 7),
            # Hillside mosaic stair porch + lower alley house door
            p("m081_door_hillside_stair_2x1", 1, 8),
            p("la_door_house_1x1", 5, 8),
        ],
    })

    # 8. São Paulo Heliópolis corner bar & market (9x7)
    buildings.append({
        "id": "m081_heliopolis_sp_corner_bar",
        "nameKo": "상파울루 엘리오폴리스 코너 바·상가",
        "nameEn": "Sao Paulo Heliopolis Corner Bar and Market",
        "category": "commercial",
        "style": "br-sp-favela",
        "interior": "bar",
        "width": 9,
        "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 2, "h": 1},
            {"x": 4, "y": 6, "w": 2, "h": 1},
        ],
        "tags": [*BR_BASE_TAGS, "엘리오폴리스", "코너바", "상가주택", "상파울루파벨라", "heliopolis", "corner-bar", "market", "mixed-use"],
        "stamps": [
            # Left tall exposed-brick apartment block with concrete laje (x=0..4, y=0..7)
            deck("la_deck_conc", 0, 0, 4, 2),
            *wall_rows("la_wall_brick", 0, 2, 7, 4, ground_row=True),
            # Middle stepped blue-tin roofed boteco bar (x=4..7, y=1..7)
            *sloped_roof("la_roof_tin_blue", 4, 1, 3, 2),
            *wall_rows("la_wall_yellow", 4, 3, 7, 3, ground_row=True),
            # Right lower teal snack kiosk annex with concrete laje (x=7..9, y=2..7)
            deck("la_deck_conc", 7, 2, 2, 2),
            *wall_rows("la_wall_teal", 7, 4, 7, 2, ground_row=True),
            # Grounded rooftop solar water heater + tinaco cistern
            p("la_prop_solar_2x1", 1, 0),
            p("la_prop_tinaco_1x1", 7, 2),
            # Facade windows, cobogó, signage & canopies
            p("m081_win_cobogo_louver_1x1", 1, 3),
            p("la_win_casement_lit", 2, 3),
            p("la_win_casement_lit", 5, 3),
            p("la_sign_cantina_2x1", 4, 4),
            p("m081_awning_tin_leanto_2x1", 1, 5),
            p("m081_awning_samba_bar_2x1", 4, 5),
            # Twin ground entrances: market shutter + boteco cantina + side window
            p("la_door_shutter_2x1", 1, 6),
            p("la_door_cantina_2x1", 4, 6),
            p("la_win_shop_2x1", 7, 6),
        ],
    })

    # 9. Açaí & tropical juice alley kiosk (5x6)
    buildings.append({
        "id": "m081_favela_acai_juice_kiosk",
        "nameKo": "아사이·열대주스 골목 키오스크",
        "nameEn": "Acai and Tropical Juice Alley Kiosk",
        "category": "cafe",
        "style": "br-juice-kiosk",
        "interior": "cafe",
        "width": 5,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
        "tags": [*BR_BASE_TAGS, "아사이", "주스바", "키오스크", "골목카페", "acai", "juice-bar", "kiosk", "tropical"],
        "stamps": [
            # Left vibrant pink kiosk + upper flat with red tin roof (x=0..3, y=0..6)
            *sloped_roof("la_roof_tin_red", 0, 0, 3, 2),
            *wall_rows("la_wall_pink", 0, 2, 6, 3, ground_row=True),
            # Right lower stepped concrete-laje brick wing (x=3..5, y=2..6)
            deck("la_deck_conc", 3, 2, 2, 2),
            *wall_rows("la_wall_brick", 3, 4, 6, 2, ground_row=True),
            # Grounded tinaco on concrete roof terrace
            p("la_prop_tinaco_1x1", 3, 2),
            # Upper window, festive samba canopy & cantina entry
            p("la_win_casement_lit", 1, 3),
            p("m081_win_cobogo_louver_1x1", 3, 4),
            p("m081_awning_samba_bar_2x1", 1, 4),
            p("la_door_cantina_2x1", 1, 5),
            p("la_win_casement_lit", 3, 5),
        ],
    })

    # 10. Blue tin-roof hillside duplex (7x7)
    buildings.append({
        "id": "m081_morro_azul_terrace_duplex",
        "nameKo": "청색 함석지붕 언덕 복층 주택",
        "nameEn": "Blue Tin-Roof Hillside Duplex",
        "category": "residential",
        "style": "br-favela-tin",
        "interior": "house",
        "width": 7,
        "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 2, "h": 1},
            {"x": 5, "y": 6, "w": 1, "h": 1},
        ],
        "tags": [*BR_BASE_TAGS, "함석지붕", "청색지붕", "복층주택", "언덕주택", "tin-roof", "hillside", "duplex", "terrace"],
        "stamps": [
            # Left turquoise upper + brick lower with corrugated blue tin roof (x=0..4, y=0..7)
            *sloped_roof("la_roof_tin_blue", 0, 0, 4, 2),
            *wall_rows("la_wall_teal", 0, 2, 5, 4, ground_row=False),
            *wall_rows("la_wall_brick", 0, 5, 7, 4, ground_row=True),
            # Right lower sunlit yellow stepped laje wing (x=4..7, y=2..7)
            deck("la_deck_conc", 4, 2, 3, 2),
            *wall_rows("la_wall_yellow", 4, 4, 7, 3, ground_row=True),
            # Grounded rooftop water tank + washing line on right laje
            p("m081_prop_laje_tank_wash_2x1", 4, 2),
            # Bougainvillea accent, cobogó, windows & tin canopy
            p("la_win_casement_lit", 1, 3),
            p("m081_win_cobogo_louver_1x1", 2, 3),
            p("la_prop_bougainvillea_2x1", 1, 4),
            p("la_win_casement", 5, 4),
            p("m081_awning_tin_leanto_2x1", 1, 5),
            # Mosaic stair porch + right wooden house door
            p("m081_door_hillside_stair_2x1", 1, 6),
            p("la_door_house_1x1", 5, 6),
        ],
    })

    # 11. Rooftop laje churrasco grill pub (9x8)
    buildings.append({
        "id": "m081_churrasquinho_laje_grill",
        "nameKo": "옥상 라제 슈하스쿠 바비큐 펍",
        "nameEn": "Rooftop Laje Churrasco Grill Pub",
        "category": "restaurant",
        "style": "br-laje-pub",
        "interior": "restaurant",
        "width": 9,
        "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 6, "y": 7, "w": 2, "h": 1},
        ],
        "tags": [*BR_BASE_TAGS, "슈하스쿠", "바비큐", "라제펍", "그릴바", "churrasco", "bbq", "laje", "grill-pub"],
        "stamps": [
            # Left wide concrete-laje roof terrace (3 rows deep!) over yellow & brick pub (x=0..6, y=0..8)
            deck("la_deck_conc", 0, 0, 6, 3),
            *wall_rows("la_wall_yellow", 0, 3, 6, 6, ground_row=False),
            *wall_rows("la_wall_brick", 0, 6, 8, 6, ground_row=True),
            # Right stepped kitchen/grill annex with corrugated red tin roof (x=6..9, y=2..8)
            *sloped_roof("la_roof_tin_red", 6, 2, 3, 2),
            *wall_rows("la_wall_brick", 6, 4, 8, 3, ground_row=True),
            # Grounded rooftop laje props: tank/washing line + skylight + sat dish
            p("m081_prop_laje_tank_wash_2x1", 1, 0),
            p("gl_prop_skylight_2x1", 3, 1),
            p("la_prop_sat_dish", 4, 0),
            # Facade openings, mosaic street mural & samba awnings
            p("la_win_colonial_balc", 1, 4),
            p("m081_prop_mosaic_mural_2x1", 3, 4),
            p("m081_win_cobogo_louver_1x1", 7, 5),
            p("m081_awning_samba_bar_2x1", 1, 6),
            p("la_awning_orange_2x1", 3, 6),
            p("m081_awning_tin_leanto_2x1", 6, 6),
            # Ground-floor cantina bar entry + display window + grill shutter
            p("la_door_cantina_2x1", 1, 7),
            p("la_win_shop_2x1", 3, 7),
            p("la_door_shutter_2x1", 6, 7),
        ],
    })

    # 12. Vila Madalena mural art café (8x8)
    buildings.append({
        "id": "m081_vila_madalena_art_cafe",
        "nameKo": "빌라 마달레나 벽화 아트 카페",
        "nameEn": "Vila Madalena Mural Art Cafe",
        "category": "cafe",
        "style": "br-sp-art-cafe",
        "interior": "cafe",
        "width": 8,
        "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 6, "y": 7, "w": 1, "h": 1},
        ],
        "tags": [*BR_BASE_TAGS, "빌라마달레나", "벽화카페", "아트카페", "모던파벨라", "vila-madalena", "mural", "art-cafe", "brise-soleil"],
        "stamps": [
            # Left modernist concrete deck + bright white/teal studio café (x=0..5, y=0..8)
            deck("la_deck_modern", 0, 0, 5, 2),
            *wall_rows("la_wall_modern", 0, 2, 5, 5, ground_row=False),
            *wall_rows("la_wall_teal", 0, 5, 8, 5, ground_row=True),
            # Right stepped terracotta-deck vibrant pink/brick gallery wing (x=5..8, y=2..8)
            deck("la_deck_terra", 5, 2, 3, 2),
            *wall_rows("la_wall_pink", 5, 4, 8, 3, ground_row=True),
            # Grounded skylight + rooftop bougainvillea + HVAC
            p("gl_prop_skylight_2x1", 1, 0),
            p("la_prop_hvac", 3, 0),
            p("la_prop_tinaco_1x1", 6, 2),
            # Brazilian modernist brise-soleil windows + twin colorful murals
            p("la_win_brise", 1, 3),
            p("la_win_brise", 2, 3),
            p("la_win_brise", 3, 3),
            p("m081_prop_mosaic_mural_2x1", 1, 5),
            p("m081_prop_mosaic_mural_2x1", 5, 5),
            p("la_prop_bougainvillea_2x1", 5, 4),
            p("la_awning_teal_2x1", 1, 6),
            # Modern sliding glass café entrance + cobogó + studio house door
            p("la_door_glass_2x1", 1, 7),
            p("m081_win_cobogo_louver_1x1", 3, 7),
            p("la_door_house_1x1", 6, 7),
        ],
    })

    # 13. Compact exposed-brick laje starter home (4x6)
    buildings.append({
        "id": "m081_compact_tijolo_starter_home",
        "nameKo": "소형 적벽돌 라제 파벨라 주택",
        "nameEn": "Compact Exposed-Brick Laje Home",
        "category": "residential",
        "style": "br-favela-compact",
        "interior": "house",
        "width": 4,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
        "tags": [*BR_BASE_TAGS, "소형주택", "적벽돌", "라제", "단독주택", "compact", "brick-home", "laje", "starter"],
        "stamps": [
            # Classic 4-wide raw terracotta-brick favela house with concrete laje slab
            deck("la_deck_conc", 0, 0, 4, 2),
            *wall_rows("la_wall_brick", 0, 2, 6, 4, ground_row=True),
            # Grounded blue water tank + drying shirts right on top of the laje
            p("m081_prop_laje_tank_wash_2x1", 1, 0),
            # Cobogó louver + lit casement + tin lean-to canopy
            p("m081_win_cobogo_louver_1x1", 1, 3),
            p("la_win_casement_lit", 2, 3),
            p("m081_awning_tin_leanto_2x1", 1, 4),
            # Stepped mosaic hillside stair porch entrance
            p("m081_door_hillside_stair_2x1", 1, 5),
        ],
    })

    # 14. Alleyway pastelaria snack corner (5x5)
    buildings.append({
        "id": "m081_mini_pastelaria_corner",
        "nameKo": "골목 파스텔 튀김·간식 코너점",
        "nameEn": "Alleyway Pastelaria Snack Corner",
        "category": "restaurant",
        "style": "br-pastelaria",
        "interior": "snack_shop",
        "width": 5,
        "height": 5,
        "doorEvents": [{"x": 1, "y": 4, "w": 2, "h": 1}],
        "tags": [*BR_BASE_TAGS, "파스텔라리아", "간식점", "분식", "코너상점", "pastelaria", "snack-shop", "street-food"],
        "stamps": [
            # Compact 5x5 yellow-over-brick snack corner with red corrugated tin roof
            *sloped_roof("la_roof_tin_red", 0, 0, 5, 2),
            *wall_rows("la_wall_yellow", 0, 2, 4, 5, ground_row=False),
            *wall_rows("la_wall_brick", 0, 4, 5, 5, ground_row=True),
            # Upper window, vertical blade sign & samba bar awning
            p("la_win_casement_lit", 1, 2),
            p("m081_win_cobogo_louver_1x1", 2, 2),
            p("la_sign_vert_1x2", 3, 2),
            p("m081_awning_samba_bar_2x1", 1, 3),
            # Roll-up painted shop shutter + cobogó service window
            p("la_door_shutter_2x1", 1, 4),
            p("la_win_casement_lit", 3, 4),
        ],
    })

    # 15. Favela samba school & percussion hall (10x8)
    buildings.append({
        "id": "m081_favela_samba_school_hall",
        "nameKo": "파벨라 삼바 스쿨·타악 연습실",
        "nameEn": "Favela Samba School and Percussion Hall",
        "category": "cultural",
        "style": "br-samba-quadra",
        "interior": "community_hall",
        "width": 10,
        "height": 8,
        "doorEvents": [
            {"x": 4, "y": 7, "w": 2, "h": 1},
            {"x": 8, "y": 7, "w": 1, "h": 1},
        ],
        "tags": [*BR_BASE_TAGS, "삼바스쿨", "콰드라", "연습실", "문화회관", "카니발", "samba-school", "quadra", "carnival", "music-hall"],
        "stamps": [
            # Tall central festive yellow-and-pink samba hall with terracotta roof (x=2..8, y=0..8)
            *sloped_roof("la_roof_terra", 2, 0, 6, 2),
            *wall_rows("la_wall_yellow", 2, 2, 5, 6, ground_row=False),
            *wall_rows("la_wall_pink", 2, 5, 8, 6, ground_row=True),
            # Left stepped turquoise laje percussion balcony tower (x=0..2, y=2..8)
            deck("la_deck_conc", 0, 2, 2, 2),
            *wall_rows("la_wall_teal", 0, 4, 8, 2, ground_row=True),
            # Right stepped brick laje lookout wing (x=8..10, y=2..8)
            deck("la_deck_conc", 8, 2, 2, 2),
            *wall_rows("la_wall_brick", 8, 4, 8, 2, ground_row=True),
            # Grounded rooftop tinaco + satellite dish (tucked cleanly inward against main hall)
            p("la_prop_tinaco_1x1", 1, 2),
            p("la_prop_sat_dish", 8, 2),
            # Arched music-hall clerestory + twin mosaic street murals + samba awnings
            p("la_win_arched", 3, 3),
            p("la_win_arched", 4, 3),
            p("la_win_arched", 5, 3),
            p("la_win_arched", 6, 3),
            p("m081_prop_mosaic_mural_2x1", 2, 5),
            p("m081_prop_mosaic_mural_2x1", 6, 5),
            p("m081_win_cobogo_louver_1x1", 0, 5),
            p("m081_win_cobogo_louver_1x1", 8, 5),
            p("m081_awning_samba_bar_2x1", 4, 6),
            p("la_awning_teal_2x1", 2, 6),
            p("la_awning_orange_2x1", 6, 6),
            # Central grand cantina hall portal + flanking shop windows + side door
            p("la_win_shop_2x1", 2, 7),
            p("la_door_cantina_2x1", 4, 7),
            p("la_win_shop_2x1", 6, 7),
            p("la_door_house_1x1", 8, 7),
        ],
    })

    # 16. São Paulo Bixiga stepped cantina duplex (9x8)
    buildings.append({
        "id": "m081_bixiga_sp_cantina_duplex",
        "nameKo": "상파울루 비시가 계단식 칸티나 주택",
        "nameEn": "Sao Paulo Bixiga Stepped Cantina Duplex",
        "category": "restaurant",
        "style": "br-bixiga-cantina",
        "interior": "restaurant",
        "width": 9,
        "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 6, "y": 7, "w": 2, "h": 1},
        ],
        "tags": [*BR_BASE_TAGS, "비시가", "칸티나", "식당주택", "이탈리아브라질", "bixiga", "cantina", "trattoria", "duplex"],
        "stamps": [
            # Left pink stucco cantina townhouse with clay roof (x=0..5, y=0..8)
            *sloped_roof("la_roof_terra", 0, 0, 5, 2),
            *wall_rows("la_wall_pink", 0, 2, 8, 5, ground_row=True),
            # Right stepped yellow-over-brick residence with concrete laje (x=5..9, y=1..8)
            deck("la_deck_conc", 5, 1, 4, 2),
            *wall_rows("la_wall_yellow", 5, 3, 6, 4, ground_row=False),
            *wall_rows("la_wall_brick", 5, 6, 8, 4, ground_row=True),
            # Grounded rooftop tank/washing line + cascading bougainvillea
            p("m081_prop_laje_tank_wash_2x1", 6, 1),
            p("la_prop_bougainvillea_2x1", 1, 2),
            # Colonial Juliet balconies, arched windows & cantina signboard
            p("la_win_colonial_balc", 1, 3),
            p("la_win_colonial_balc", 3, 3),
            p("la_win_casement_lit", 6, 4),
            p("m081_win_cobogo_louver_1x1", 7, 4),
            p("la_sign_cantina_2x1", 1, 5),
            p("la_awning_red_2x1", 1, 6),
            p("la_awning_orange_2x1", 6, 6),
            # Ground-floor cantina door + display window + hillside stair porch
            p("la_door_cantina_2x1", 1, 7),
            p("la_win_arched", 3, 7),
            p("m081_door_hillside_stair_2x1", 6, 7),
        ],
    })

    # 17. Hillside mercadinho grocery & flat (8x7)
    buildings.append({
        "id": "m081_mercadinho_terrace_house",
        "nameKo": "언덕 메르카지뉴 식료품점·주택",
        "nameEn": "Hillside Mercadinho Grocery and Flat",
        "category": "commercial",
        "style": "br-mercadinho",
        "interior": "grocery",
        "width": 8,
        "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 2, "h": 1},
            {"x": 5, "y": 6, "w": 2, "h": 1},
        ],
        "tags": [*BR_BASE_TAGS, "메르카지뉴", "식료품점", "동네마트", "상가주택", "mercadinho", "grocery", "mini-market", "storefront"],
        "stamps": [
            # Left taller teal-over-brick mini-market with concrete laje (x=0..5, y=0..7)
            deck("la_deck_conc", 0, 0, 5, 2),
            *wall_rows("la_wall_teal", 0, 2, 5, 5, ground_row=False),
            *wall_rows("la_wall_brick", 0, 5, 7, 5, ground_row=True),
            # Right stepped blue-tin yellow residence annex (x=5..8, y=2..7)
            *sloped_roof("la_roof_tin_blue", 5, 2, 3, 2),
            *wall_rows("la_wall_yellow", 5, 4, 7, 3, ground_row=True),
            # Grounded solar panel + antenna on main laje
            p("la_prop_solar_2x1", 1, 0),
            p("la_prop_antenna", 3, 0),
            # Upper residential windows + shop awnings
            p("la_win_casement_lit", 1, 3),
            p("m081_win_cobogo_louver_1x1", 2, 3),
            p("la_win_casement", 3, 3),
            p("la_win_casement_lit", 6, 4),
            p("m081_awning_tin_leanto_2x1", 1, 5),
            p("la_awning_teal_2x1", 3, 5),
            # Roll-up grocery shutter + shop display window + hillside stair door
            p("la_door_shutter_2x1", 1, 6),
            p("la_win_shop_2x1", 3, 6),
            p("m081_door_hillside_stair_2x1", 5, 6),
        ],
    })

    # 18. Rio rooftop laje samba bar & terrace (10x9)
    buildings.append({
        "id": "m081_laje_music_bar_terrace",
        "nameKo": "리우 야경 라제 루프탑 삼바 바",
        "nameEn": "Rio Rooftop Laje Samba Bar and Terrace",
        "category": "restaurant",
        "style": "br-laje-rooftop-bar",
        "interior": "bar",
        "width": 10,
        "height": 9,
        "doorEvents": [
            {"x": 1, "y": 8, "w": 2, "h": 1},
            {"x": 5, "y": 8, "w": 2, "h": 1},
            {"x": 8, "y": 8, "w": 1, "h": 1},
        ],
        "tags": [*BR_BASE_TAGS, "루프탑바", "라제바", "야경바", "삼바클럽", "rooftop-bar", "laje", "samba-bar", "nightlife"],
        "stamps": [
            # Left highest yellow-over-brick lookout tower with concrete laje (x=0..4, y=0..9)
            deck("la_deck_conc", 0, 0, 4, 2),
            *wall_rows("la_wall_yellow", 0, 2, 6, 4, ground_row=False),
            *wall_rows("la_wall_brick", 0, 6, 9, 4, ground_row=True),
            # Center stepped terracotta-terrace pink/teal samba lounge (x=4..8, y=1..9)
            deck("la_deck_terra", 4, 1, 4, 2),
            *wall_rows("la_wall_pink", 4, 3, 6, 4, ground_row=False),
            *wall_rows("la_wall_teal", 4, 6, 9, 4, ground_row=True),
            # Right lower red-tin DJ/bar booth annex (x=8..10, y=3..9)
            *sloped_roof("la_roof_tin_red", 8, 3, 2, 2),
            *wall_rows("la_wall_brick", 8, 5, 9, 2, ground_row=True),
            # Grounded rooftop laje props: tank/wash + skylight + sat dish
            p("m081_prop_laje_tank_wash_2x1", 1, 0),
            p("gl_prop_skylight_2x1", 5, 1),
            p("la_prop_bougainvillea_2x1", 5, 3),
            # Multi-level windows, mosaic mural, signage & samba awnings
            p("la_win_colonial_balc", 1, 3),
            p("m081_win_cobogo_louver_1x1", 2, 3),
            p("la_win_arched", 5, 4),
            p("la_win_arched", 6, 4),
            p("m081_prop_mosaic_mural_2x1", 1, 5),
            p("la_sign_cantina_2x1", 5, 6),
            p("la_sign_vert_1x2", 8, 5),
            p("m081_awning_tin_leanto_2x1", 1, 7),
            p("m081_awning_samba_bar_2x1", 5, 7),
            # Triple ground entrances: hillside stair porch + cantina lounge + side door
            p("m081_door_hillside_stair_2x1", 1, 8),
            p("la_door_cantina_2x1", 5, 8),
            p("la_door_house_1x1", 8, 8),
        ],
    })

    # 19. Favela moto repair shop & brick flat (6x7)
    buildings.append({
        "id": "m081_oficina_moto_brick_house",
        "nameKo": "파벨라 오토바이 수리점·적벽돌 주택",
        "nameEn": "Favela Moto Repair Shop and Brick Flat",
        "category": "service",
        "style": "br-favela-workshop",
        "interior": "workshop",
        "width": 6,
        "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 2, "h": 1},
            {"x": 4, "y": 6, "w": 1, "h": 1},
        ],
        "tags": [*BR_BASE_TAGS, "수리점", "오토바이정비", "적벽돌", "작업실", "oficina", "workshop", "moto-repair", "brick"],
        "stamps": [
            # Left raw exposed-brick workshop & upper flat with corrugated blue tin roof (x=0..4, y=0..7)
            *sloped_roof("la_roof_tin_blue", 0, 0, 4, 2),
            *wall_rows("la_wall_brick", 0, 2, 7, 4, ground_row=True),
            # Right stepped concrete-laje brick stair wing (x=4..6, y=2..7)
            deck("la_deck_conc", 4, 2, 2, 2),
            *wall_rows("la_wall_teal", 4, 4, 7, 2, ground_row=True),
            # Grounded rooftop tinaco cistern
            p("la_prop_tinaco_1x1", 4, 2),
            # Cobogó ventilation screens, casements & corrugated tin lean-to
            p("m081_win_cobogo_louver_1x1", 1, 3),
            p("la_win_casement_lit", 2, 3),
            p("m081_win_cobogo_louver_1x1", 4, 4),
            p("m081_awning_tin_leanto_2x1", 1, 5),
            # Wide metal roll-up garage shutter + side flat door
            p("la_door_shutter_2x1", 1, 6),
            p("la_door_house_1x1", 4, 6),
        ],
    })

    # 20. Rio three-tier stepped colorful favela row (10x9)
    buildings.append({
        "id": "m081_escadaria_triple_favela_row",
        "nameKo": "리우 삼단 계단식 컬러 파벨라 연립",
        "nameEn": "Rio Three-Tier Stepped Colorful Favela Row",
        "category": "residential",
        "style": "br-favela-cluster",
        "interior": "apartment",
        "width": 10,
        "height": 9,
        "doorEvents": [
            {"x": 1, "y": 8, "w": 1, "h": 1},
            {"x": 4, "y": 8, "w": 2, "h": 1},
            {"x": 8, "y": 8, "w": 1, "h": 1},
        ],
        "tags": [*BR_BASE_TAGS, "계단식연립", "컬러파벨라", "언덕마을", "다세대주택", "stepped-row", "colorful", "hillside-cluster", "escadaria"],
        "stamps": [
            # Tier 1 (highest left): exposed brick house with corrugated blue tin roof (x=0..3, y=0..9)
            *sloped_roof("la_roof_tin_blue", 0, 0, 3, 2),
            *wall_rows("la_wall_brick", 0, 2, 6, 3, ground_row=False),
            *wall_rows("la_wall_pink", 0, 6, 9, 3, ground_row=True),
            # Tier 2 (middle stepped): sunny yellow favela house with concrete laje terrace (x=3..7, y=1..9)
            deck("la_deck_conc", 3, 1, 4, 2),
            *wall_rows("la_wall_yellow", 3, 3, 7, 4, ground_row=False),
            *wall_rows("la_wall_brick", 3, 7, 9, 4, ground_row=True),
            # Tier 3 (lowest right): turquoise-and-brick house with red tin roof (x=7..10, y=3..9)
            *sloped_roof("la_roof_tin_red", 7, 3, 3, 2),
            *wall_rows("la_wall_teal", 7, 5, 9, 3, ground_row=True),
            # Grounded rooftop laje water tank + washing line on middle tier
            p("m081_prop_laje_tank_wash_2x1", 4, 1),
            # Varied hillside windows, cobogó louvers, street mural & festive awnings
            p("m081_win_cobogo_louver_1x1", 1, 3),
            p("la_win_casement_lit", 1, 5),
            p("la_win_colonial_balc", 4, 4),
            p("la_win_casement_lit", 5, 4),
            p("m081_prop_mosaic_mural_2x1", 4, 5),
            p("m081_win_cobogo_louver_1x1", 8, 6),
            p("m081_awning_tin_leanto_2x1", 4, 7),
            p("m081_awning_samba_bar_2x1", 7, 7),
            # Cascading triple street-level entrances
            p("la_door_house_1x1", 1, 8),
            p("m081_door_hillside_stair_2x1", 4, 8),
            p("la_door_house_1x1", 8, 8),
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
