"""Pack `m088_latam_mercados_food` — 라틴아메리카 중앙 메르카도 시장홀·아사도/세비체 상가·빵집·티엔다 20종 (Global Modern 2,000).

Generates 6 bespoke 16px modular architectural parts (`m088_*`) into:
  tiledata/modern-city/global2000/packs/m088_latam_mercados_food/parts/
and compiles 20 distinct Latin American central mercado halls, asado/churrascaria grills,
cevicherías, empanada/arepa kitchens, neighborhood tiendas, bakeries, fruit markets,
and ice-cream parlors via `build_modern_pack(...)` into:
  tiledata/modern-city/global2000/packs/m088_latam_mercados_food/

Strict guarantees:
  - Locked `fable-city.json` palette (pv=0, av=0, #000000=0px, dark0Ratio<=0.32, pixelDiff=0)
  - Every bespoke part is a single 8-connected component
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

PACK_ID = "m088_latam_mercados_food"
PACK_CODE = "m088"
REGION = "latam"
PACK_TITLE = "라틴아메리카 중앙 메르카도 시장홀·아사도/세비체 상가·빵집·티엔다 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


def assert_single_8conn(im: Image.Image, label: str) -> None:
    """Verify a bespoke part has exactly one 8-connected opaque component."""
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
    assert comps == 1, f"{label}: expected 1 8-connected component, got {comps}"


# ---------------------------------------------------------------------------
# 6 Bespoke Latin American Mercado & Culinary Architectural Parts (`m088_*`)
# ---------------------------------------------------------------------------

def make_m088_prop_mercado_skylight_4x2() -> Image.Image:
    """64x32 Arched cast-iron & glass Mercado Central clerestory skylight monitor."""
    im = Image.new("RGBA", (64, 32), TRANSPARENT)
    tl_out = rc("teal", 0)
    tl_dk = rc("teal", 1)
    tl_lo = rc("teal", 2)
    tl_md = rc("teal", 3)
    tl_hi = rc("teal", 4)
    st_out = rc("stone", 0)
    st_lo = rc("stone", 2)
    st_md = rc("stone", 4)
    cr_lo = rc("cream", 2)
    cr_md = rc("cream", 4)
    cr_hi = rc("cream", 5)
    cr_top = rc("cream", 6)
    gl_dk = rc("glass", 2)
    gl_md = rc("glass", 4)
    gl_hi = rc("glass", 5)
    gl_lt = rc("glass", 6)
    yl_md = rc("yellow", 3)
    yl_hi = rc("yellow", 5)
    or_md = rc("orange", 4)
    rt_lo = rc("rooftile", 2)
    rt_md = rc("rooftile", 4)
    rt_hi = rc("rooftile", 5)

    # 1. Decorative wrought-iron ridge cresting & central finial (y=1..5)
    _fill(im, 28, 1, 36, 4, tl_out)
    _fill(im, 29, 2, 35, 3, tl_hi)
    _set(im, 31, 1, yl_hi)
    _set(im, 32, 1, yl_md)
    _fill(im, 10, 3, 54, 5, tl_out)
    _fill(im, 11, 4, 53, 5, tl_md)
    for fx in range(12, 53, 4):
        _set(im, fx, 2, tl_out)
        _set(im, fx, 3, tl_hi)

    # 2. Barrel-vaulted cast-iron & glass skylight roof (y=5..16)
    vault_spans = [
        (5, 8, 56),
        (6, 7, 57),
        (7, 6, 58),
        (8, 5, 59),
        (9, 4, 60),
        (10, 4, 60),
        (11, 3, 61),
        (12, 3, 61),
        (13, 3, 61),
        (14, 2, 62),
        (15, 2, 62),
    ]
    rib_xs = {8, 15, 22, 29, 34, 41, 48, 55}
    for y, x0, x1 in vault_spans:
        _fill(im, x0, y, x1, y + 1, tl_out)
        for x in range(x0 + 1, x1 - 1):
            if x in rib_xs:
                col = tl_hi if y < 9 else tl_dk
            elif (x - 1) in rib_xs and y < 13:
                col = tl_md
            elif y in (8, 12):
                col = tl_lo
            elif y < 8:
                col = gl_lt if (x + y) % 5 == 0 else gl_hi
            elif y < 12:
                col = gl_hi if (x + y) % 4 == 0 else gl_md
            else:
                col = yl_hi if (x % 7 in (2, 3, 4)) else gl_dk
            _set(im, x, y, col)

    # 3. Cornice molding & clerestory ventilated glass gallery (y=16..26)
    _fill(im, 2, 16, 62, 18, tl_out)
    _fill(im, 3, 16, 61, 17, tl_hi)
    _fill(im, 3, 17, 61, 18, cr_top)

    _fill(im, 3, 18, 61, 26, tl_out)
    _fill(im, 4, 18, 60, 26, cr_md)
    # 7 luminous arched clerestory bays with cast-iron mullions
    bay_xs = (5, 13, 21, 29, 37, 45, 53)
    for idx, bx in enumerate(bay_xs):
        bw = 6
        _fill(im, bx, 19, bx + bw, 25, tl_dk)
        if idx % 2 == 0:
            _fill(im, bx + 1, 20, bx + bw - 1, 24, yl_hi)
            _fill(im, bx + 1, 23, bx + bw - 1, 25, or_md)
        else:
            _fill(im, bx + 1, 20, bx + bw - 1, 24, gl_hi)
            _fill(im, bx + 1, 23, bx + bw - 1, 25, gl_md)
        # Cast-iron arched top & center muntin
        _set(im, bx + 1, 19, tl_out)
        _set(im, bx + bw - 2, 19, tl_out)
        _fill(im, bx + 3, 19, bx + 4, 25, tl_lo)
        # Cream pilaster cap between bays
        _fill(im, bx - 1, 18, bx, 26, cr_top)

    # 4. Grounded terracotta & cream curb plinth (y=26..32, flush bottom)
    _fill(im, 1, 26, 63, 32, st_out)
    _fill(im, 2, 26, 62, 27, cr_top)
    _fill(im, 2, 27, 62, 29, cr_hi)
    _fill(im, 2, 29, 62, 31, rt_md)
    _fill(im, 2, 31, 62, 32, rt_lo)
    for jx in range(6, 60, 6):
        _fill(im, jx, 27, jx + 1, 29, st_md)
        _set(im, jx, 29, rt_hi)
        _set(im, jx + 2, 30, st_lo)
    _fill(im, 2, 28, 62, 29, cr_lo)
    return im


def make_m088_win_produce_stall_2x1() -> Image.Image:
    """32x16 Colorful Latin American fruit & produce market stall window with crates."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("stone", 0)
    cr_md = rc("cream", 4)
    cr_hi = rc("cream", 6)
    wd_dk = rc("wood", 1)
    wd_md = rc("wood", 3)
    cd_lo = rc("cedar", 1)
    cd_md = rc("cedar", 3)
    cd_hi = rc("cedar", 5)
    rt_lo = rc("rooftile", 2)
    rt_md = rc("rooftile", 4)
    rt_hi = rc("rooftile", 5)
    rd_md = rc("red", 3)
    rd_hi = rc("red", 4)
    or_md = rc("orange", 3)
    or_hi = rc("orange", 4)
    yl_md = rc("yellow", 3)
    yl_hi = rc("yellow", 5)
    gn_lo = rc("green", 2)
    gn_md = rc("green", 3)
    gn_hi = rc("green", 4)
    fl_hi = rc("foliage", 5)

    # Outer colonial cream stucco window frame (x=1..31, y=1..15)
    _fill(im, 2, 1, 30, 15, st_out)
    _fill(im, 1, 2, 31, 15, st_out)
    _fill(im, 2, 2, 30, 14, cr_hi)
    _fill(im, 2, 2, 30, 3, cr_md)

    # Shaded warm stall interior cavity (x=3..29, y=3..13)
    _fill(im, 3, 3, 29, 13, wd_dk)
    _fill(im, 4, 4, 28, 9, wd_md)

    # Hanging red chili ristras & plantain bunches + warm stall lamp (y=3..7)
    _fill(im, 5, 4, 7, 7, rd_md)
    _set(im, 5, 4, rd_hi)
    _set(im, 6, 6, rd_hi)
    _fill(im, 10, 4, 13, 6, yl_md)
    _set(im, 11, 4, yl_hi)
    _set(im, 12, 5, gn_md)
    # Warm center hanging bulb glow
    _fill(im, 15, 4, 17, 6, yl_hi)
    _set(im, 15, 3, cd_lo)
    _fill(im, 20, 4, 23, 6, gn_hi)
    _set(im, 21, 5, yl_hi)
    _fill(im, 25, 4, 27, 7, rd_md)
    _set(im, 26, 5, rd_hi)

    # Three overflowing wooden produce crates (y=8..13)
    # Left crate: tomatoes, papayas & oranges (x=4..11)
    _fill(im, 4, 10, 11, 13, cd_lo)
    _fill(im, 5, 11, 10, 12, cd_hi)
    _fill(im, 4, 8, 8, 10, rd_hi)
    _set(im, 5, 8, rd_md)
    _fill(im, 8, 8, 11, 10, or_hi)
    _set(im, 9, 8, or_md)

    # Center crate: golden mangoes & pineapples (x=12..20)
    _fill(im, 12, 10, 20, 13, cd_lo)
    _fill(im, 13, 11, 19, 12, cd_md)
    _fill(im, 12, 8, 20, 10, yl_hi)
    _set(im, 13, 8, or_hi)
    _set(im, 15, 7, gn_hi)
    _set(im, 16, 7, fl_hi)
    _set(im, 17, 8, or_md)
    _set(im, 19, 8, yl_md)

    # Right crate: avocados, limes & leafy greens (x=21..28)
    _fill(im, 21, 10, 28, 13, cd_lo)
    _fill(im, 22, 11, 27, 12, cd_hi)
    _fill(im, 21, 8, 25, 10, gn_hi)
    _set(im, 22, 8, gn_lo)
    _fill(im, 25, 8, 28, 10, fl_hi)
    _set(im, 26, 8, gn_md)

    # Terracotta tiled counter ledge (y=13..15)
    _fill(im, 1, 13, 31, 15, st_out)
    _fill(im, 2, 13, 30, 14, rt_hi)
    _fill(im, 2, 14, 30, 15, rt_lo)
    for tx in range(4, 29, 4):
        _set(im, tx, 13, rt_md)
        _set(im, tx, 14, st_out)
    return im


def make_m088_sign_azulejo_food_2x1() -> Image.Image:
    """32x16 Hand-painted Talavera / Azulejo tiled cevichería & churrascaria signboard."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    nv_out = rc("navy", 0)
    bl_dk = rc("blue", 1)
    bl_md = rc("blue", 3)
    bl_hi = rc("blue", 4)
    tl_md = rc("teal", 3)
    tl_hi = rc("teal", 4)
    wh_top = rc("white", 6)
    cr_hi = rc("cream", 5)
    cr_top = rc("cream", 6)
    rt_lo = rc("rooftile", 2)
    rt_md = rc("rooftile", 4)
    rt_hi = rc("rooftile", 5)
    yl_md = rc("yellow", 3)
    yl_hi = rc("yellow", 5)
    or_md = rc("orange", 4)

    # Outer terracotta & navy ceramic plaque frame (x=1..31, y=2..14)
    _fill(im, 1, 2, 31, 14, nv_out)
    _fill(im, 2, 3, 30, 13, rt_md)
    _fill(im, 2, 3, 30, 4, rt_hi)
    _fill(im, 2, 12, 30, 13, rt_lo)

    # Cobalt-blue & white Talavera mosaic inner frame (x=3..29, y=4..12)
    _fill(im, 3, 4, 29, 12, bl_dk)
    for x in range(3, 29):
        if x % 2 == 0:
            _set(im, x, 4, bl_hi)
            _set(im, x, 11, bl_hi)
        else:
            _set(im, x, 4, wh_top)
            _set(im, x, 11, wh_top)
    for y in range(4, 12):
        _set(im, 3, y, wh_top if y % 2 == 1 else bl_hi)
        _set(im, 28, y, wh_top if y % 2 == 1 else bl_hi)

    # Corner marigold-yellow Talavera rosettes
    for cx, cy in ((4, 5), (27, 5), (4, 10), (27, 10)):
        _set(im, cx, cy, yl_hi)

    # Sunlit cream glazed ceramic cartouche (x=5..27, y=5..11)
    _fill(im, 5, 5, 27, 11, cr_top)
    _fill(im, 5, 10, 27, 11, cr_hi)

    # Stylized culinary/coastal azulejo motifs (no messy text)
    # Left & right ceramic diamond medallions
    _set(im, 7, 7, or_md)
    _set(im, 7, 8, rt_md)
    _set(im, 6, 7, yl_md)
    _set(im, 8, 7, yl_md)
    _set(im, 24, 7, or_md)
    _set(im, 24, 8, rt_md)
    _set(im, 23, 7, yl_md)
    _set(im, 25, 7, yl_md)
    # Central cobalt & turquoise tiled emblem frieze
    _fill(im, 10, 6, 22, 7, bl_md)
    _fill(im, 11, 7, 21, 8, bl_dk)
    _fill(im, 13, 6, 19, 7, tl_hi)
    _fill(im, 10, 9, 22, 10, tl_md)
    for wx in (11, 14, 17, 20):
        _set(im, wx, 9, bl_hi)
    return im


def make_m088_awning_mercado_stripe_2x1() -> Image.Image:
    """32x16 Festive Latin American tri-color striped street-food & mercado awning."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("steel", 0)
    st_md = rc("steel", 3)
    rd_out = rc("red", 0)
    rd_lo = rc("red", 2)
    rd_md = rc("red", 3)
    rd_hi = rc("red", 4)
    yl_lo = rc("yellow", 2)
    yl_md = rc("yellow", 4)
    yl_hi = rc("yellow", 5)
    tl_lo = rc("teal", 2)
    tl_md = rc("teal", 3)
    tl_hi = rc("teal", 4)
    cr_lo = rc("cream", 3)
    cr_md = rc("cream", 5)
    cr_hi = rc("cream", 6)

    # Wrought-iron wall bar & mounting brackets (y=2..4)
    _fill(im, 1, 2, 31, 4, st_out)
    _fill(im, 2, 3, 30, 4, st_md)

    # Sloped vibrant mercado striped canvas (y=4..12)
    _fill(im, 1, 4, 31, 13, rd_out)
    palette_cycle = [
        (rd_hi, rd_md, rd_lo),
        (cr_hi, cr_md, cr_lo),
        (yl_hi, yl_md, yl_lo),
        (tl_hi, tl_md, tl_lo),
    ]
    for y in range(4, 12):
        for x in range(2, 30):
            band = ((x - 2) // 4) % 4
            c_hi, c_md, c_lo = palette_cycle[band]
            if y < 6:
                col = c_hi
            elif y < 10:
                col = c_md
            else:
                col = c_lo
            _set(im, x, y, col)

    # Scalloped valance fringe along bottom (y=12..14)
    for x in range(2, 30):
        band = ((x - 2) // 4) % 4
        _, c_md, c_lo = palette_cycle[band]
        scallop = (x - 2) % 4 in (1, 2)
        _set(im, x, 12, c_md)
        if scallop:
            _set(im, x, 13, c_lo)
            _set(im, x, 14, rd_out)
        else:
            _set(im, x, 13, rd_out)
    return im


def make_m088_chimney_horno_1x2() -> Image.Image:
    """16x32 Terracotta & brick wood-fired bakery / parrilla chimney oven stack."""
    im = Image.new("RGBA", (16, 32), TRANSPARENT)
    bk_out = rc("brick", 0)
    bk_dk = rc("brick", 1)
    bk_lo = rc("brick", 2)
    bk_md = rc("brick", 4)
    bk_hi = rc("brick", 5)
    rt_lo = rc("rooftile", 2)
    rt_md = rc("rooftile", 4)
    rt_hi = rc("rooftile", 5)
    cr_lo = rc("cream", 2)
    cr_md = rc("cream", 4)
    cr_hi = rc("cream", 6)
    as_dk = rc("asphalt", 1)
    as_md = rc("asphalt", 2)
    or_md = rc("orange", 3)
    or_hi = rc("orange", 4)

    # 1. Pitched terracotta rain-cap cowl (y=2..6)
    _fill(im, 5, 2, 11, 3, bk_out)
    _fill(im, 4, 3, 12, 4, bk_out)
    _fill(im, 3, 4, 13, 6, bk_out)
    _fill(im, 6, 3, 10, 4, rt_hi)
    _fill(im, 4, 4, 12, 5, rt_md)
    _fill(im, 4, 5, 12, 6, rt_lo)
    _set(im, 5, 4, rt_hi)
    _set(im, 8, 4, rt_hi)

    # 2. Smoke vent louvers with faint warm hearth glow (y=6..9)
    _fill(im, 4, 6, 12, 9, bk_out)
    _fill(im, 5, 6, 11, 9, as_dk)
    _fill(im, 6, 7, 10, 9, as_md)
    _set(im, 7, 8, or_md)
    _set(im, 8, 8, or_hi)
    # Corner brick piers supporting cap
    _fill(im, 4, 6, 6, 9, bk_md)
    _fill(im, 10, 6, 12, 9, bk_lo)

    # 3. Tapered brick & plastered masonry flue stack (y=9..24)
    _fill(im, 3, 9, 13, 11, bk_out)
    _fill(im, 4, 10, 12, 11, cr_hi)
    _fill(im, 4, 11, 12, 24, bk_out)
    for y in range(11, 24):
        for x in range(5, 11):
            if y in (15, 16):
                # Cream stucco plaster collar band
                _set(im, x, y, cr_hi if x < 9 else cr_md)
            elif y == 17:
                _set(im, x, y, cr_lo)
            else:
                mortar = (y % 2 == 0 and x in (7, 10)) or (y % 2 == 1 and x in (6, 9))
                if mortar:
                    _set(im, x, y, bk_dk)
                elif x < 8:
                    _set(im, x, y, bk_hi if y % 2 == 0 else bk_md)
                else:
                    _set(im, x, y, bk_md if y % 2 == 0 else bk_lo)

    # 4. Wide grounded brick oven base & roof flashing (y=24..32, flush bottom)
    _fill(im, 3, 24, 13, 26, bk_out)
    _fill(im, 4, 24, 12, 25, rt_hi)
    _fill(im, 4, 25, 12, 26, rt_md)
    _fill(im, 2, 26, 14, 32, bk_out)
    for y in range(26, 31):
        for x in range(3, 13):
            if y == 26:
                _set(im, x, y, cr_hi if x < 10 else cr_md)
            elif (x + y) % 4 == 0:
                _set(im, x, y, bk_dk)
            elif x < 9:
                _set(im, x, y, bk_hi if y % 2 == 0 else bk_md)
            else:
                _set(im, x, y, bk_md if y % 2 == 0 else bk_lo)
    _fill(im, 3, 31, 13, 32, bk_lo)
    return im


def make_m088_door_mercado_arch_2x1() -> Image.Image:
    """32x16 Wrought-iron Mercado Central grand arched double entrance door."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("stone", 0)
    st_lo = rc("stone", 2)
    cr_md = rc("cream", 4)
    cr_hi = rc("cream", 5)
    cr_top = rc("cream", 6)
    rt_lo = rc("rooftile", 2)
    rt_md = rc("rooftile", 4)
    rt_hi = rc("rooftile", 5)
    tl_out = rc("teal", 0)
    tl_dk = rc("teal", 1)
    tl_md = rc("teal", 3)
    wd_dk = rc("wood", 1)
    wd_md = rc("wood", 3)
    yl_md = rc("yellow", 3)
    yl_hi = rc("yellow", 5)
    or_md = rc("orange", 4)

    # Outer arched stone surround (x=1..31, y=0..16)
    _fill(im, 4, 0, 28, 16, st_out)
    _fill(im, 2, 1, 30, 16, st_out)
    _fill(im, 1, 2, 31, 16, st_out)

    # Cream stone arch ring & flanking pilasters
    _fill(im, 2, 2, 30, 14, cr_hi)
    _fill(im, 4, 1, 28, 3, cr_top)
    _fill(im, 2, 2, 5, 14, cr_top)
    _fill(im, 27, 2, 30, 14, cr_md)
    # Terracotta keystone at arch apex (x=14..18, y=0..3)
    _fill(im, 14, 0, 18, 3, st_out)
    _fill(im, 15, 1, 17, 3, rt_hi)
    _set(im, 16, 2, rt_md)

    # Recessed arched market hall entry cavity (x=5..27, y=3..14)
    _fill(im, 7, 3, 25, 14, tl_out)
    _fill(im, 5, 4, 27, 14, tl_out)

    # Warm glowing fanlight transom with wrought-iron radial bars (y=4..7)
    _fill(im, 8, 4, 24, 7, yl_hi)
    _fill(im, 6, 5, 26, 7, or_md)
    _fill(im, 8, 5, 24, 6, yl_hi)
    for rx in (10, 15, 16, 21):
        _fill(im, rx, 4, rx + 1, 7, tl_dk)
    _fill(im, 6, 6, 26, 7, tl_out)
    _fill(im, 7, 6, 25, 7, tl_md)

    # Double wrought-iron & timber market hall doors (y=7..14)
    _fill(im, 6, 7, 15, 14, wd_dk)
    _fill(im, 17, 7, 26, 14, wd_dk)
    for dx0 in (7, 18):
        _fill(im, dx0, 7, dx0 + 7, 13, yl_hi)
        _fill(im, dx0, 10, dx0 + 7, 13, or_md)
        # Wrought-iron vertical grille bars
        _fill(im, dx0 + 2, 7, dx0 + 3, 13, tl_dk)
        _fill(im, dx0 + 5, 7, dx0 + 6, 13, tl_dk)
        # Lower iron kickplate
        _fill(im, dx0, 12, dx0 + 7, 14, wd_md)
    # Center stile & twin brass handles
    _fill(im, 15, 7, 17, 14, tl_out)
    _fill(im, 14, 10, 15, 12, yl_hi)
    _fill(im, 17, 10, 18, 12, yl_md)

    # Flush terracotta & stone entrance step (y=14..16)
    _fill(im, 1, 14, 31, 16, st_out)
    _fill(im, 2, 14, 30, 15, cr_top)
    _fill(im, 2, 15, 30, 16, rt_md)
    for sx in (6, 15, 16, 25):
        _set(im, sx, 15, rt_lo)
    _set(im, 2, 15, st_lo)
    _set(im, 29, 15, st_lo)
    return im


def build_bespoke_parts() -> list[Path]:
    creators = {
        "m088_prop_mercado_skylight_4x2": make_m088_prop_mercado_skylight_4x2,
        "m088_win_produce_stall_2x1": make_m088_win_produce_stall_2x1,
        "m088_sign_azulejo_food_2x1": make_m088_sign_azulejo_food_2x1,
        "m088_awning_mercado_stripe_2x1": make_m088_awning_mercado_stripe_2x1,
        "m088_chimney_horno_1x2": make_m088_chimney_horno_1x2,
        "m088_door_mercado_arch_2x1": make_m088_door_mercado_arch_2x1,
    }
    saved: list[Path] = []
    for pid, fn in creators.items():
        im = fn()
        assert_single_8conn(im, pid)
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
# 20 Distinct Latin American Central Mercados, Parrillas, Cevicherías,
# Empanada/Arepa Kitchens, Bakeries, Fruit Markets & Barrio Tiendas
# ---------------------------------------------------------------------------

def build_specs() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Santiago-Style Cast-Iron Mercado Central Hall (14x10)
    buildings.append({
        "id": "m088_mercado_central_santiago",
        "nameKo": "산티아고풍 주철 천창 중앙 메르카도 홀",
        "nameEn": "Santiago-Style Cast-Iron Central Market Hall",
        "category": "commercial",
        "style": "latam-mercado-central",
        "interior": "market_hall",
        "width": 14,
        "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 6, "y": 9, "w": 2, "h": 1},
            {"x": 11, "y": 9, "w": 2, "h": 1},
        ],
        "tags": [
            "메르카도", "중앙시장", "시장홀", "주철천창", "산티아고", "칠레", "해산물시장",
            "mercado", "mercado-central", "market-hall", "cast-iron", "santiago", "chile", "food-hall",
        ],
        "stamps": [
            # Tall central basilica market nave (x=3..11, y=0..10)
            deck("la_deck_terra", 3, 0, 8, 3),
            *wall_rows("la_wall_yellow", 3, 3, 7, 8, ground_row=False),
            *wall_rows("la_wall_brick", 3, 7, 10, 8, ground_row=True),
            # Flanking blue-tin side produce aisles (x=0..3 and x=11..14, y=2..10)
            *sloped_roof("la_roof_tin_blue", 0, 2, 3, 2),
            *wall_rows("la_wall_yellow", 0, 4, 7, 3, ground_row=False),
            *wall_rows("la_wall_brick", 0, 7, 10, 3, ground_row=True),
            *sloped_roof("la_roof_tin_blue", 11, 2, 3, 2),
            *wall_rows("la_wall_yellow", 11, 4, 7, 3, ground_row=False),
            *wall_rows("la_wall_brick", 11, 7, 10, 3, ground_row=True),
            # Grounded cast-iron clerestory skylight monitor centered on solid nave deck
            p("m088_prop_mercado_skylight_4x2", 5, 0),
            # Upper arched gallery windows
            *[p("la_win_arched", x, 4) for x in (4, 6, 7, 9)],
            p("la_win_arched", 1, 5),
            p("la_win_arched", 12, 5),
            # Mid-level azulejo market signboard & colonial balconies
            p("la_win_colonial_balc", 4, 6),
            p("m088_sign_azulejo_food_2x1", 6, 6),
            p("la_win_colonial_balc", 9, 6),
            # Festive market awnings over ground-floor produce stalls
            p("m088_awning_mercado_stripe_2x1", 1, 8),
            p("la_awning_teal_2x1", 4, 8),
            p("la_awning_teal_2x1", 8, 8),
            p("m088_awning_mercado_stripe_2x1", 11, 8),
            # Ground-floor grand arched wrought-iron portals & produce stalls
            p("m088_door_mercado_arch_2x1", 1, 9),
            p("m088_win_produce_stall_2x1", 4, 9),
            p("m088_door_mercado_arch_2x1", 6, 9),
            p("m088_win_produce_stall_2x1", 8, 9),
            p("m088_door_mercado_arch_2x1", 11, 9),
        ],
    })

    # 2. San Telmo Brick Arcade Covered Market (13x9)
    buildings.append({
        "id": "m088_san_telmo_covered_market",
        "nameKo": "산텔모풍 벽돌 아케이드 실내시장",
        "nameEn": "San Telmo Brick Arcade Covered Market",
        "category": "commercial",
        "style": "latam-mercado-brick",
        "interior": "market_hall",
        "width": 13,
        "height": 9,
        "doorEvents": [
            {"x": 2, "y": 8, "w": 2, "h": 1},
            {"x": 9, "y": 8, "w": 2, "h": 1},
        ],
        "tags": [
            "산텔모", "실내시장", "벽돌시장", "메르카도", "부에노스아이레스", "아르헨티나", "푸드코트",
            "san-telmo", "covered-market", "brick-arcade", "mercado", "buenos-aires", "argentina",
        ],
        "stamps": [
            # Full-width brick & steel market hall (x=0..13, y=0..9)
            deck("gl_deck_steel", 0, 0, 13, 3),
            *wall_rows("la_wall_brick", 0, 3, 9, 13, ground_row=True),
            # Grounded skylight monitor + flanking industrial roof vents
            p("m088_prop_mercado_skylight_4x2", 4, 0),
            p("la_prop_hvac", 1, 1),
            p("la_prop_hvac", 10, 1),
            # Clerestory arched windows
            *[p("la_win_arched", x, 4) for x in (1, 3, 5, 7, 9, 11)],
            # Mid-level signage & warm casements
            p("la_win_casement_lit", 1, 6),
            p("m088_sign_azulejo_food_2x1", 5, 6),
            p("la_win_casement_lit", 11, 6),
            # Striped awnings above market openings
            p("m088_awning_mercado_stripe_2x1", 2, 7),
            p("la_awning_orange_2x1", 5, 7),
            p("m088_awning_mercado_stripe_2x1", 9, 7),
            # Twin grand wrought-iron entrances + central produce bays
            p("m088_door_mercado_arch_2x1", 2, 8),
            p("m088_win_produce_stall_2x1", 5, 8),
            p("la_win_shop_2x1", 7, 8),
            p("m088_door_mercado_arch_2x1", 9, 8),
        ],
    })

    # 3. São Paulo Mercadão Central Food Hall (14x9)
    buildings.append({
        "id": "m088_sao_paulo_mercadao_hall",
        "nameKo": "상파울루 메르카당풍 스테인드글라스 중앙시장",
        "nameEn": "São Paulo Mercadão Central Food Hall",
        "category": "commercial",
        "style": "latam-mercadao",
        "interior": "market_hall",
        "width": 14,
        "height": 9,
        "doorEvents": [
            {"x": 1, "y": 8, "w": 2, "h": 1},
            {"x": 6, "y": 8, "w": 2, "h": 1},
            {"x": 11, "y": 8, "w": 2, "h": 1},
        ],
        "tags": [
            "상파울루", "메르카당", "중앙시장", "브라질", "식자재시장", "과일시장", "푸드홀",
            "sao-paulo", "mercadao", "brazil", "central-market", "food-hall", "produce",
        ],
        "stamps": [
            # Tall central sandstone & ochre market hall (x=3..11, y=0..9)
            deck("la_deck_terra", 3, 0, 8, 2),
            *wall_rows("gl_wall_sandstone", 3, 2, 9, 8, ground_row=True),
            # Symmetrical domed corner pavilions (x=0..3 and x=11..14, y=1..9)
            deck("la_deck_terra", 0, 1, 3, 2),
            *wall_rows("la_wall_yellow", 0, 3, 9, 3, ground_row=True),
            deck("la_deck_terra", 11, 1, 3, 2),
            *wall_rows("la_wall_yellow", 11, 3, 9, 3, ground_row=True),
            # Grounded skylight monitor + corner skylights on solid roof cells
            p("m088_prop_mercado_skylight_4x2", 5, 0),
            p("la_prop_tinaco_1x1", 1, 1),
            p("la_prop_tinaco_1x1", 12, 1),
            # Tall rhythmic arched stained-glass windows
            *[p("gl_win_arched", x, 3) for x in (4, 6, 7, 9)],
            p("la_win_arched", 1, 4),
            p("la_win_arched", 12, 4),
            p("la_win_colonial_balc", 4, 5),
            p("m088_sign_azulejo_food_2x1", 6, 5),
            p("la_win_colonial_balc", 9, 5),
            p("la_awning_red_2x1", 1, 7),
            p("m088_awning_mercado_stripe_2x1", 4, 7),
            p("m088_awning_mercado_stripe_2x1", 8, 7),
            p("la_awning_red_2x1", 11, 7),
            # Ground-floor triple entries + fruit vitrines
            p("la_door_colonial_2x1", 1, 8),
            p("m088_win_produce_stall_2x1", 4, 8),
            p("m088_door_mercado_arch_2x1", 6, 8),
            p("m088_win_produce_stall_2x1", 8, 8),
            p("la_door_colonial_2x1", 11, 8),
        ],
    })

    # 4. Lima Azulejo Coastal Cevichería (9x7)
    buildings.append({
        "id": "m088_lima_cevicheria_azul",
        "nameKo": "리마 아술레주 해안 세비체리아",
        "nameEn": "Lima Azulejo Coastal Cevichería",
        "category": "restaurant",
        "style": "latam-cevicheria",
        "interior": "seafood_restaurant",
        "width": 9,
        "height": 7,
        "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}],
        "tags": [
            "세비체리아", "세비체", "해산물식당", "리마", "페루", "아술레주", "식당",
            "cevicheria", "ceviche", "seafood", "lima", "peru", "azulejo", "restaurant",
        ],
        "stamps": [
            deck("la_deck_terra", 0, 0, 9, 2),
            *wall_rows("la_wall_teal", 0, 2, 5, 9, ground_row=False),
            *wall_rows("gl_wall_civic_white", 0, 5, 7, 9, ground_row=True),
            p("la_prop_bougainvillea_2x1", 1, 1),
            p("la_prop_tinaco_1x1", 7, 0),
            p("la_win_colonial_balc", 1, 3),
            p("m088_sign_azulejo_food_2x1", 3, 3),
            p("la_win_colonial_balc", 6, 3),
            p("la_win_casement_lit", 7, 3),
            p("la_awning_teal_2x1", 1, 5),
            p("m088_awning_mercado_stripe_2x1", 4, 5),
            p("la_awning_teal_2x1", 6, 5),
            p("la_door_cantina_2x1", 1, 6),
            p("m088_win_produce_stall_2x1", 4, 6),
            p("la_win_shop_2x1", 6, 6),
        ],
    })

    # 5. Buenos Aires Asado Parrilla Grillhouse (10x8)
    buildings.append({
        "id": "m088_buenos_aires_parrilla_asado",
        "nameKo": "부에노스아이레스 아사도 파리야 그릴하우스",
        "nameEn": "Buenos Aires Asado Parrilla Grillhouse",
        "category": "restaurant",
        "style": "latam-parrilla",
        "interior": "steakhouse",
        "width": 10,
        "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 6, "y": 7, "w": 2, "h": 1},
        ],
        "tags": [
            "아사도", "파리야", "스테이크하우스", "그릴식당", "부에노스아이레스", "아르헨티나", "화덕굴뚝",
            "asado", "parrilla", "steakhouse", "grill", "buenos-aires", "argentina", "restaurant",
        ],
        "stamps": [
            # Left brick parrilla hearth tower (x=0..4, y=0..8)
            deck("la_deck_conc", 0, 0, 4, 2),
            *wall_rows("la_wall_brick", 0, 2, 8, 4, ground_row=True),
            # Right terracotta-roofed dining room wing (x=4..10, y=1..8)
            *sloped_roof("la_roof_terra", 4, 1, 6, 2),
            *wall_rows("la_wall_yellow", 4, 3, 6, 6, ground_row=False),
            *wall_rows("la_wall_brick", 4, 6, 8, 6, ground_row=True),
            # Grounded brick grill chimney stack on left solid deck
            p("m088_chimney_horno_1x2", 1, 0),
            p("la_prop_hvac", 2, 1),
            # Upper dining & hearth facade
            p("la_win_arched", 1, 3),
            p("la_win_casement_lit", 5, 4),
            p("m088_sign_azulejo_food_2x1", 6, 4),
            p("la_win_casement_lit", 8, 4),
            p("la_sign_cantina_2x1", 1, 5),
            p("la_awning_red_2x1", 1, 6),
            p("la_awning_orange_2x1", 4, 6),
            p("la_awning_red_2x1", 6, 6),
            # Ground floor entrances & warm dining window
            p("la_door_cantina_2x1", 1, 7),
            p("la_win_shop_2x1", 4, 7),
            p("la_door_colonial_2x1", 6, 7),
            p("la_win_casement_lit", 8, 7),
        ],
    })

    # 6. Brazilian Gaucho Churrascaria Grill Hall (12x8)
    buildings.append({
        "id": "m088_gaucho_churrascaria_hall",
        "nameKo": "브라질 가우쇼 슈하스카리아 대형 그릴홀",
        "nameEn": "Brazilian Gaucho Churrascaria Grill Hall",
        "category": "restaurant",
        "style": "latam-churrascaria",
        "interior": "steakhouse",
        "width": 12,
        "height": 8,
        "doorEvents": [
            {"x": 5, "y": 7, "w": 2, "h": 1},
            {"x": 9, "y": 7, "w": 2, "h": 1},
        ],
        "tags": [
            "슈하스카리아", "슈하스코", "브라질", "가우쇼", "바비큐", "그릴홀", "식당",
            "churrascaria", "churrasco", "brazil", "gaucho", "bbq", "grill-hall", "restaurant",
        ],
        "stamps": [
            # Tall central clay-tile dining hall (x=3..9, y=0..8)
            *sloped_roof("la_roof_terra", 3, 0, 6, 3),
            *wall_rows("gl_wall_sandstone", 3, 3, 8, 6, ground_row=True),
            # Left veranda dining wing (x=0..3, y=1..8)
            deck("la_deck_terra", 0, 1, 3, 2),
            *wall_rows("la_wall_brick", 0, 3, 8, 3, ground_row=True),
            # Right charcoal-pit kitchen wing with chimney (x=9..12, y=1..8)
            deck("la_deck_terra", 9, 1, 3, 2),
            *wall_rows("la_wall_brick", 9, 3, 8, 3, ground_row=True),
            # Grounded charcoal grill oven stack + patio bougainvillea
            p("m088_chimney_horno_1x2", 10, 1),
            p("la_prop_bougainvillea_2x1", 0, 2),
            # Facade windows & azulejo steakhouse plaque
            p("la_win_colonial_balc", 1, 4),
            p("la_win_arched", 4, 4),
            p("m088_sign_azulejo_food_2x1", 5, 4),
            p("la_win_arched", 7, 4),
            p("la_win_casement_lit", 10, 4),
            p("la_awning_orange_2x1", 1, 6),
            p("la_awning_red_2x1", 5, 6),
            p("la_awning_orange_2x1", 9, 6),
            # Ground-floor grand portal + side dining entry
            p("la_win_shop_2x1", 1, 7),
            p("la_win_casement_lit", 3, 7),
            p("m088_door_mercado_arch_2x1", 5, 7),
            p("la_win_casement_lit", 7, 7),
            p("la_door_colonial_2x1", 9, 7),
        ],
    })

    # 7. Oaxaca Pink Taquería & Tlayuda Kitchen (8x6)
    buildings.append({
        "id": "m088_oaxaca_taqueria_tlayuda",
        "nameKo": "오아하카 핑크 타케리아·틀라유다 식당",
        "nameEn": "Oaxaca Pink Taquería & Tlayuda Kitchen",
        "category": "restaurant",
        "style": "latam-taqueria",
        "interior": "taqueria",
        "width": 8,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
        "tags": [
            "타케리아", "타코", "틀라유다", "오아하카", "멕시코", "길거리음식", "핑크건물",
            "taqueria", "taco", "tlayuda", "oaxaca", "mexico", "street-food", "restaurant",
        ],
        "stamps": [
            deck("la_deck_terra", 0, 0, 8, 2),
            *wall_rows("la_wall_pink", 0, 2, 6, 8, ground_row=True),
            p("la_prop_bougainvillea_2x1", 1, 1),
            p("la_prop_tinaco_1x1", 6, 0),
            p("la_win_casement_lit", 1, 3),
            p("la_sign_cantina_2x1", 3, 3),
            p("la_win_casement_lit", 6, 3),
            p("m088_awning_mercado_stripe_2x1", 1, 4),
            p("m088_awning_mercado_stripe_2x1", 4, 4),
            p("la_door_cantina_2x1", 1, 5),
            p("m088_win_produce_stall_2x1", 4, 5),
            p("la_win_casement_lit", 6, 5),
        ],
    })

    # 8. Mexico City Corrugated-Tin Tropical Fruit Market (11x7)
    buildings.append({
        "id": "m088_cdmx_mercado_frutas",
        "nameKo": "멕시코시티 양철지붕 열대과일 시장",
        "nameEn": "Mexico City Corrugated-Tin Fruit Market",
        "category": "commercial",
        "style": "latam-fruit-market",
        "interior": "produce_market",
        "width": 11,
        "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 2, "h": 1},
            {"x": 8, "y": 6, "w": 2, "h": 1},
        ],
        "tags": [
            "과일시장", "청과물시장", "메르카도", "멕시코시티", "양철지붕", "열대과일", "재래시장",
            "fruit-market", "produce", "mercado", "cdmx", "mexico", "tin-roof", "stalls",
        ],
        "stamps": [
            *sloped_roof("la_roof_tin_red", 0, 0, 11, 3),
            *wall_rows("la_wall_yellow", 0, 3, 5, 11, ground_row=False),
            *wall_rows("la_wall_brick", 0, 5, 7, 11, ground_row=True),
            p("la_win_casement", 1, 3),
            p("m088_sign_azulejo_food_2x1", 4, 3),
            p("la_win_casement", 9, 3),
            p("m088_awning_mercado_stripe_2x1", 1, 5),
            p("la_awning_orange_2x1", 3, 5),
            p("m088_awning_mercado_stripe_2x1", 5, 5),
            p("la_awning_teal_2x1", 8, 5),
            p("m088_door_mercado_arch_2x1", 1, 6),
            p("m088_win_produce_stall_2x1", 3, 6),
            p("m088_win_produce_stall_2x1", 5, 6),
            p("la_door_shutter_2x1", 8, 6),
        ],
    })

    # 9. Traditional Wood-Oven Panadería Bakery (8x7)
    buildings.append({
        "id": "m088_panaderia_horno_barro",
        "nameKo": "남미 전통 화덕 파나데리아 빵집",
        "nameEn": "Traditional Wood-Oven Panadería Bakery",
        "category": "cafe",
        "style": "latam-panaderia",
        "interior": "bakery",
        "width": 8,
        "height": 7,
        "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}],
        "tags": [
            "파나데리아", "빵집", "베이커리", "화덕빵집", "제과점", "굴뚝", "남미빵집",
            "panaderia", "bakery", "wood-oven", "horno", "bread", "pastry", "cafe",
        ],
        "stamps": [
            # Left terracotta-roofed bakery shopfront (x=0..5, y=1..7)
            *sloped_roof("la_roof_terra", 0, 1, 5, 2),
            *wall_rows("la_wall_yellow", 0, 3, 7, 5, ground_row=True),
            # Right brick bakehouse oven stack block (x=5..8, y=0..7)
            deck("la_deck_conc", 5, 0, 3, 2),
            *wall_rows("la_wall_brick", 5, 2, 7, 3, ground_row=True),
            # Grounded wood-fired bakery chimney stack on right deck
            p("m088_chimney_horno_1x2", 6, 0),
            p("la_win_casement_lit", 1, 3),
            p("la_win_casement_lit", 3, 3),
            p("la_win_arched", 6, 3),
            p("m088_sign_azulejo_food_2x1", 1, 4),
            p("m088_awning_mercado_stripe_2x1", 1, 5),
            p("la_awning_orange_2x1", 3, 5),
            p("la_door_colonial_2x1", 1, 6),
            p("la_win_shop_2x1", 3, 6),
            p("la_win_casement_lit", 6, 6),
        ],
    })

    # 10. Barrio Corner Tienda & Abarrotes Grocery (6x5)
    buildings.append({
        "id": "m088_barrio_tienda_abarrotes",
        "nameKo": "바리오 동네 모퉁이 티엔다 잡화점",
        "nameEn": "Barrio Corner Tienda & Abarrotes Grocery",
        "category": "commercial",
        "style": "latam-tienda",
        "interior": "grocery",
        "width": 6,
        "height": 5,
        "doorEvents": [{"x": 1, "y": 4, "w": 2, "h": 1}],
        "tags": [
            "티엔다", "아바로테스", "동네상점", "잡화점", "식료품점", "바리오", "소형상가",
            "tienda", "abarrotes", "bodega", "corner-shop", "grocery", "barrio",
        ],
        "stamps": [
            deck("la_deck_conc", 0, 0, 6, 2),
            *wall_rows("la_wall_teal", 0, 2, 4, 6, ground_row=False),
            *wall_rows("la_wall_brick", 0, 4, 5, 6, ground_row=True),
            p("la_prop_tinaco_1x1", 1, 0),
            p("la_prop_sat_dish", 4, 0),
            p("la_sign_vert_1x2", 0, 2),
            p("la_win_casement_lit", 2, 2),
            p("la_win_casement_lit", 4, 2),
            p("m088_awning_mercado_stripe_2x1", 1, 3),
            p("la_awning_orange_2x1", 3, 3),
            p("la_door_shutter_2x1", 1, 4),
            p("m088_win_produce_stall_2x1", 3, 4),
        ],
    })

    # 11. Medellín Brick Arepería & Empanada Kitchen (7x6)
    buildings.append({
        "id": "m088_medellin_areperia_corner",
        "nameKo": "메데인 벽돌 아레파·엠파나다 식당",
        "nameEn": "Medellín Brick Arepería & Empanada Kitchen",
        "category": "restaurant",
        "style": "latam-areperia",
        "interior": "diner",
        "width": 7,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
        "tags": [
            "아레파", "엠파나다", "메데인", "콜롬비아", "벽돌식당", "분식", "길거리음식",
            "areperia", "arepa", "empanada", "medellin", "colombia", "brick", "restaurant",
        ],
        "stamps": [
            *sloped_roof("la_roof_terra", 0, 0, 7, 2),
            *wall_rows("la_wall_brick", 0, 2, 6, 7, ground_row=True),
            p("la_prop_bougainvillea_2x1", 4, 2),
            p("la_win_casement_lit", 1, 3),
            p("m088_sign_azulejo_food_2x1", 2, 3),
            p("la_win_casement_lit", 5, 3),
            p("la_awning_orange_2x1", 1, 4),
            p("m088_awning_mercado_stripe_2x1", 4, 4),
            p("la_door_cantina_2x1", 1, 5),
            p("la_win_shop_2x1", 4, 5),
        ],
    })

    # 12. Cartagena Colonial Balcony Empanada Café (7x7)
    buildings.append({
        "id": "m088_cartagena_empanada_cafe",
        "nameKo": "카르타헤나 식민지 발코니 엠파나다 카페",
        "nameEn": "Cartagena Colonial Balcony Empanada Café",
        "category": "cafe",
        "style": "latam-colonial-cafe",
        "interior": "cafe",
        "width": 7,
        "height": 7,
        "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}],
        "tags": [
            "카르타헤나", "엠파나다", "카페", "콜롬비아", "식민지발코니", "부겐빌레아", "노란벽",
            "cartagena", "empanada", "cafe", "colombia", "colonial-balcony", "bougainvillea",
        ],
        "stamps": [
            *sloped_roof("la_roof_terra", 0, 0, 7, 2),
            *wall_rows("la_wall_yellow", 0, 2, 5, 7, ground_row=False),
            *wall_rows("la_wall_pink", 0, 5, 7, 7, ground_row=True),
            p("la_win_colonial_balc", 1, 3),
            p("la_win_colonial_balc", 3, 3),
            p("la_win_colonial_balc", 5, 3),
            p("la_prop_bougainvillea_2x1", 2, 4),
            p("la_awning_teal_2x1", 1, 5),
            p("la_awning_orange_2x1", 4, 5),
            p("la_door_colonial_2x1", 1, 6),
            p("la_win_shop_2x1", 4, 6),
        ],
    })

    # 13. Pastel Paletería & Heladería Ice-Cream Parlor (6x6)
    buildings.append({
        "id": "m088_paleteria_heladeria_pastel",
        "nameKo": "파스텔 팔레테리아·엘라데리아 아이스크림 가게",
        "nameEn": "Pastel Paletería & Heladería Ice-Cream Parlor",
        "category": "cafe",
        "style": "latam-heladeria",
        "interior": "ice_cream_shop",
        "width": 6,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
        "tags": [
            "엘라데리아", "팔레테리아", "아이스크림", "디저트", "파스텔", "카페", "젤라토",
            "heladeria", "paleteria", "ice-cream", "dessert", "pastel", "cafe",
        ],
        "stamps": [
            deck("la_deck_terra", 0, 0, 6, 2),
            *wall_rows("la_wall_pink", 0, 2, 4, 6, ground_row=False),
            *wall_rows("la_wall_teal", 0, 4, 6, 6, ground_row=True),
            p("la_prop_solar_2x1", 1, 0),
            p("la_prop_hvac", 4, 0),
            p("la_win_arched", 1, 2),
            p("m088_sign_azulejo_food_2x1", 2, 2),
            p("la_win_arched", 4, 2),
            p("m088_awning_mercado_stripe_2x1", 1, 4),
            p("la_awning_teal_2x1", 3, 4),
            p("la_door_glass_2x1", 1, 5),
            p("la_win_shop_2x1", 3, 5),
        ],
    })

    # 14. Valparaíso Blue-Tin Hillside Seafood Bistro (8x8)
    buildings.append({
        "id": "m088_valparaiso_tin_seafood_bistro",
        "nameKo": "발파라이소 청양철 언덕 해산물 식당",
        "nameEn": "Valparaíso Blue-Tin Hillside Seafood Bistro",
        "category": "restaurant",
        "style": "latam-valparaiso",
        "interior": "seafood_restaurant",
        "width": 8,
        "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 6, "y": 7, "w": 1, "h": 1},
        ],
        "tags": [
            "발파라이소", "칠레", "해산물식당", "세비체", "청양철지붕", "항구식당", "언덕상가",
            "valparaiso", "chile", "seafood-bistro", "tin-roof", "hillside", "restaurant",
        ],
        "stamps": [
            # Left tall blue-tin gable house (x=0..5, y=0..8)
            *sloped_roof("la_roof_tin_blue", 0, 0, 5, 2),
            *wall_rows("la_wall_teal", 0, 2, 8, 5, ground_row=True),
            # Right stepped ochre terrace kitchen (x=5..8, y=2..8)
            deck("la_deck_conc", 5, 2, 3, 2),
            *wall_rows("la_wall_yellow", 5, 4, 8, 3, ground_row=True),
            p("la_prop_antenna", 6, 2),
            p("la_win_colonial_balc", 1, 3),
            p("la_win_colonial_balc", 3, 3),
            p("m088_sign_azulejo_food_2x1", 1, 5),
            p("la_win_casement_lit", 6, 5),
            p("la_awning_teal_2x1", 1, 6),
            p("la_awning_red_2x1", 5, 6),
            p("la_door_cantina_2x1", 1, 7),
            p("la_win_casement_lit", 3, 7),
            p("la_door_house_1x1", 6, 7),
        ],
    })

    # 15. Bogotá Brick Café & Coffee Roastery (9x8)
    buildings.append({
        "id": "m088_bogota_pan_cafe_roastery",
        "nameKo": "보고타 벽돌 카페·로스터리 빵집",
        "nameEn": "Bogotá Brick Café & Coffee Roastery",
        "category": "cafe",
        "style": "latam-roastery",
        "interior": "coffee_shop",
        "width": 9,
        "height": 8,
        "doorEvents": [{"x": 3, "y": 7, "w": 2, "h": 1}],
        "tags": [
            "보고타", "콜롬비아커피", "로스터리", "카페", "빵집", "벽돌카페", "브리즈솔레일",
            "bogota", "colombia", "coffee-roastery", "cafe", "bakery", "brick", "modern",
        ],
        "stamps": [
            deck("la_deck_modern", 0, 0, 9, 2),
            *wall_rows("la_wall_brick", 0, 2, 6, 9, ground_row=False),
            *wall_rows("la_wall_glass", 0, 6, 8, 9, ground_row=True),
            # Grounded roaster chimney + skylight + HVAC on solid modern roof
            p("m088_chimney_horno_1x2", 1, 0),
            p("gl_prop_skylight_2x1", 4, 0),
            p("la_prop_hvac", 7, 0),
            p("la_win_brise", 1, 3),
            p("la_win_brise", 3, 3),
            p("la_win_brise", 5, 3),
            p("la_win_brise", 7, 3),
            p("la_win_casement_lit", 1, 5),
            p("m088_sign_azulejo_food_2x1", 3, 5),
            p("la_win_casement_lit", 7, 5),
            p("la_awning_orange_2x1", 1, 6),
            p("la_awning_orange_2x1", 6, 6),
            p("la_win_shop_2x1", 1, 7),
            p("la_door_glass_2x1", 3, 7),
            p("la_win_shop_2x1", 6, 7),
        ],
    })

    # 16. Guadalajara Bell-Gable Birriería & Cantina (9x7)
    buildings.append({
        "id": "m088_guadalajara_birrieria_cantina",
        "nameKo": "과달라하라 종탑 아치 비리에리아 칸티나",
        "nameEn": "Guadalajara Bell-Gable Birriería & Cantina",
        "category": "restaurant",
        "style": "latam-cantina",
        "interior": "tavern",
        "width": 9,
        "height": 7,
        "doorEvents": [{"x": 3, "y": 6, "w": 2, "h": 1}],
        "tags": [
            "칸티나", "비리에리아", "과달라하라", "멕시코", "식민지아치", "종탑", "전통식당",
            "cantina", "birrieria", "guadalajara", "mexico", "bell-gable", "tavern", "restaurant",
        ],
        "stamps": [
            deck("la_deck_terra", 0, 0, 9, 2),
            *wall_rows("la_wall_pink", 0, 2, 5, 9, ground_row=False),
            *wall_rows("gl_wall_sandstone", 0, 5, 7, 9, ground_row=True),
            # Grounded colonial bell gable centered on 2-row terracotta roof deck
            p("la_prop_bellgable_2x2", 3, 0),
            p("la_prop_tinaco_1x1", 7, 0),
            p("la_win_arched", 1, 3),
            p("la_sign_cantina_2x1", 3, 3),
            p("la_win_arched", 6, 3),
            p("la_win_arched", 7, 3),
            p("la_awning_red_2x1", 1, 5),
            p("la_awning_red_2x1", 6, 5),
            p("m088_win_produce_stall_2x1", 1, 6),
            p("la_door_cantina_2x1", 3, 6),
            p("la_win_shop_2x1", 6, 6),
        ],
    })

    # 17. Cusco Andean Terracotta Chichería Tavern (8x6)
    buildings.append({
        "id": "m088_cusco_andean_chicheria",
        "nameKo": "쿠스코 안데스 기와 치체리아 전통식당",
        "nameEn": "Cusco Andean Terracotta Chichería Tavern",
        "category": "restaurant",
        "style": "latam-andean",
        "interior": "tavern",
        "width": 8,
        "height": 6,
        "doorEvents": [{"x": 3, "y": 5, "w": 2, "h": 1}],
        "tags": [
            "쿠스코", "안데스", "페루", "치체리아", "기와지붕", "전통주점", "식당",
            "cusco", "andes", "peru", "chicheria", "terracotta", "tavern", "restaurant",
        ],
        "stamps": [
            *sloped_roof("la_roof_terra", 0, 0, 8, 2),
            *wall_rows("gl_wall_sandstone", 0, 2, 4, 8, ground_row=False),
            *wall_rows("la_wall_brick", 0, 4, 6, 8, ground_row=True),
            p("la_win_colonial_balc", 1, 2),
            p("la_sign_cantina_2x1", 3, 2),
            p("la_win_colonial_balc", 6, 2),
            p("la_awning_orange_2x1", 1, 4),
            p("la_awning_orange_2x1", 5, 4),
            p("la_win_arched", 1, 5),
            p("la_door_colonial_2x1", 3, 5),
            p("la_win_arched", 6, 5),
        ],
    })

    # 18. Rio Corner Tropical Juice & Açaí Bar (5x5)
    buildings.append({
        "id": "m088_rio_suco_juice_bar",
        "nameKo": "리우 모퉁이 열대주스·아사이 바",
        "nameEn": "Rio Corner Tropical Juice & Açaí Bar",
        "category": "cafe",
        "style": "latam-juice-bar",
        "interior": "juice_bar",
        "width": 5,
        "height": 5,
        "doorEvents": [{"x": 3, "y": 4, "w": 1, "h": 1}],
        "tags": [
            "주스바", "아사이", "열대과일", "리우", "브라질", "키오스크", "소형카페",
            "suco", "juice-bar", "acai", "rio", "brazil", "tropical", "kiosk", "cafe",
        ],
        "stamps": [
            deck("la_deck_modern", 0, 0, 5, 2),
            *wall_rows("la_wall_yellow", 0, 2, 5, 5, ground_row=True),
            p("la_prop_tinaco_1x1", 1, 0),
            p("la_prop_hvac", 3, 0),
            p("m088_sign_azulejo_food_2x1", 1, 2),
            p("m088_awning_mercado_stripe_2x1", 1, 3),
            p("m088_win_produce_stall_2x1", 1, 4),
            p("la_door_house_1x1", 3, 4),
        ],
    })

    # 19. Montevideo Mercado del Puerto Iron Grill Hall (12x9)
    buildings.append({
        "id": "m088_montevideo_puerto_grill_hall",
        "nameKo": "몬테비데오 항구 메르카도 델 푸에르토 그릴홀",
        "nameEn": "Montevideo Mercado del Puerto Iron Grill Hall",
        "category": "restaurant",
        "style": "latam-mercado-puerto",
        "interior": "food_hall",
        "width": 12,
        "height": 9,
        "doorEvents": [
            {"x": 1, "y": 8, "w": 2, "h": 1},
            {"x": 5, "y": 8, "w": 2, "h": 1},
            {"x": 9, "y": 8, "w": 2, "h": 1},
        ],
        "tags": [
            "몬테비데오", "우루과이", "메르카도델푸에르토", "아사도", "항구시장", "그릴홀", "주철천창",
            "montevideo", "uruguay", "mercado-del-puerto", "asado", "grill-hall", "port-market",
        ],
        "stamps": [
            # Tall central steel-framed iron market nave (x=3..9, y=0..9)
            deck("gl_deck_steel", 3, 0, 6, 3),
            *wall_rows("la_wall_teal", 3, 3, 6, 6, ground_row=False),
            *wall_rows("la_wall_brick", 3, 6, 9, 6, ground_row=True),
            # Left brick parrilla smokehouse wing (x=0..3, y=2..9)
            deck("la_deck_conc", 0, 2, 3, 2),
            *wall_rows("la_wall_brick", 0, 4, 9, 3, ground_row=True),
            # Right harbor seafood & produce wing (x=9..12, y=2..9)
            deck("la_deck_conc", 9, 2, 3, 2),
            *wall_rows("la_wall_brick", 9, 4, 9, 3, ground_row=True),
            # Grounded iron clerestory skylight + grill oven chimney + roof tank
            p("m088_prop_mercado_skylight_4x2", 4, 0),
            p("m088_chimney_horno_1x2", 1, 2),
            p("la_prop_tinaco_1x1", 10, 2),
            # Upper arched gallery & signage
            p("la_win_arched", 4, 4),
            p("m088_sign_azulejo_food_2x1", 5, 4),
            p("la_win_arched", 7, 4),
            p("la_win_casement_lit", 1, 5),
            p("la_win_casement_lit", 10, 5),
            p("la_awning_red_2x1", 1, 7),
            p("m088_awning_mercado_stripe_2x1", 5, 7),
            p("la_awning_teal_2x1", 9, 7),
            # Triple port-market grill entrances & displays
            p("la_door_cantina_2x1", 1, 8),
            p("la_win_arched", 3, 8),
            p("m088_door_mercado_arch_2x1", 5, 8),
            p("la_win_arched", 8, 8),
            p("m088_door_mercado_arch_2x1", 9, 8),
        ],
    })

    # 20. Modernist Brise-Soleil Latin Gastro Food Hall (11x8)
    buildings.append({
        "id": "m088_modern_latam_gastro_hall",
        "nameKo": "모던 라틴 브리즈솔레일 가스트로 푸드홀",
        "nameEn": "Modernist Brise-Soleil Latin Gastro Food Hall",
        "category": "commercial",
        "style": "latam-modern-gastro",
        "interior": "food_hall",
        "width": 11,
        "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 8, "y": 7, "w": 2, "h": 1},
        ],
        "tags": [
            "가스트로홀", "푸드홀", "모던마켓", "브리즈솔레일", "미식시장", "라틴모던", "복합상가",
            "gastro-hall", "food-hall", "modernist", "brise-soleil", "gastronomy", "market",
        ],
        "stamps": [
            # Left modernist concrete & glass gastro hall (x=0..7, y=0..8)
            deck("la_deck_modern", 0, 0, 7, 2),
            *wall_rows("la_wall_modern", 0, 2, 6, 7, ground_row=False),
            *wall_rows("la_wall_glass", 0, 6, 8, 7, ground_row=True),
            # Right terracotta open-air market annex (x=7..11, y=2..8)
            deck("la_deck_terra", 7, 2, 4, 2),
            *wall_rows("la_wall_yellow", 7, 4, 8, 4, ground_row=True),
            # Grounded skylights, solar array & terrace bougainvillea
            p("gl_prop_skylight_2x1", 1, 0),
            p("la_prop_solar_2x1", 4, 0),
            p("la_prop_bougainvillea_2x1", 8, 3),
            # Rhythmic brise-soleil louvers + modern food-hall plaque
            *[p("la_win_brise", x, 3) for x in (1, 2, 4, 5)],
            p("m088_sign_azulejo_food_2x1", 2, 5),
            p("la_win_arched", 8, 5),
            p("la_win_arched", 9, 5),
            p("la_awning_teal_2x1", 4, 6),
            p("m088_awning_mercado_stripe_2x1", 8, 6),
            # Ground-floor glass gastro entry + produce stall + wrought-iron annex door
            p("la_door_glass_2x1", 1, 7),
            p("m088_win_produce_stall_2x1", 4, 7),
            p("m088_door_mercado_arch_2x1", 8, 7),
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
