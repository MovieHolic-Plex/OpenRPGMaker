"""Pack `m092_gl_istanbul_levant` — 이스탄불·베이루트·바쿠 돔/청록지붕 상가·함맘·베이커리·해협 테라스 호텔 20종 (Global Modern 2,000).

Generates 6 bespoke 16px modular architectural parts (`m092_*`) into:
  tiledata/modern-city/global2000/packs/m092_gl_istanbul_levant/parts/
and compiles 20 distinct Istanbul, Beirut, Baku, and Izmir Ottoman-Levantine
commercial townhouses, domed hammam bathhouses, baklava/simit bakeries,
Bosphorus terrace hotels, Grand Bazaar hans, and stone loggia apartments via
`build_modern_pack(...)` into:
  tiledata/modern-city/global2000/packs/m092_gl_istanbul_levant/

Strict guarantees:
  - Locked `fable-city.json` palette (pv=0, av=0, #000000=0px, pixelDiff=0)
  - All bespoke parts verified single 8-connected component & dark0Ratio <= 0.32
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

PACK_ID = "m092_gl_istanbul_levant"
PACK_CODE = "m092"
REGION = "global"
PACK_TITLE = "이스탄불·베이루트·바쿠 돔/청록지붕 상가·함맘·베이커리·해협 테라스 호텔 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"

BASE_TAGS = ["region:global", "country:tr", "country:mena"]


def _assert_single_component(im: Image.Image, label: str) -> None:
    """Guarantee every bespoke modular part is a single 8-connected opaque island."""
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
# 6 Bespoke Architectural Modular Parts (`m092_*`)
# ---------------------------------------------------------------------------

def make_m092_prop_hammam_domes_3x2() -> Image.Image:
    """48x32 Ottoman lead-clad multi-dome hammam roof cluster with fil-gozu glass oculi."""
    im = Image.new("RGBA", (48, 32), TRANSPARENT)
    ib_out = rc("ibushi", 0)
    ib_dk = rc("ibushi", 1)
    ib_lo = rc("ibushi", 2)
    ib_md = rc("ibushi", 4)
    ib_hi = rc("ibushi", 5)
    ib_lt = rc("ibushi", 6)
    ib_top = rc("ibushi", 7)

    kn_out = rc("kinari", 0)
    kn_lo = rc("kinari", 2)
    kn_md = rc("kinari", 3)
    cr_md = rc("cream", 4)
    cr_hi = rc("cream", 5)
    cr_top = rc("cream", 6)

    st_out = rc("stone", 0)
    yl_lo = rc("yellow", 2)
    yl_md = rc("yellow", 3)
    yl_hi = rc("yellow", 4)
    yl_lt = rc("yellow", 5)
    gl_dk = rc("glass", 1)
    gl_hi = rc("glass", 5)
    gl_lt = rc("glass", 6)

    # 1. Grounded stepped limestone bathhouse drum plinth (y=22..32)
    _fill(im, 2, 23, 46, 31, kn_out)
    _fill(im, 3, 24, 45, 30, cr_md)
    _fill(im, 3, 24, 20, 30, cr_hi)
    _fill(im, 34, 24, 45, 30, kn_md)
    # Central projecting main drum ring (x=12..36, y=21..30)
    _fill(im, 12, 21, 36, 30, kn_out)
    _fill(im, 13, 22, 35, 30, cr_hi)
    _fill(im, 13, 22, 23, 30, cr_top)
    _fill(im, 28, 22, 35, 30, cr_md)
    # Recessed drum clerestory slit windows
    for wx in (6, 10, 16, 20, 24, 28, 32, 37, 41):
        wy0 = 24 if 13 <= wx <= 34 else 25
        _fill(im, wx, wy0, wx + 2, 28, gl_dk)
        _set(im, wx, wy0, kn_lo)
        _set(im, wx, 27, gl_hi)
    # Brass trim belt along drum cornice
    _fill(im, 3, 23, 45, 24, yl_md)
    _fill(im, 13, 21, 35, 22, yl_hi)
    _fill(im, 13, 22, 35, 23, yl_lo)
    # Ground contact shadow rim at bottom (y=30..32)
    _fill(im, 2, 30, 46, 31, kn_lo)
    _fill(im, 3, 31, 45, 32, st_out)

    # 2. Twin flanking smaller lead-clad side cupolas (cx=9.5 and cx=37.5)
    for scx in (9.5, 37.5):
        scy = 20.5
        srx, sry = 6.8, 6.2
        for y in range(13, 24):
            for x in range(int(scx - 8), int(scx + 9)):
                if not (0 <= x < 48):
                    continue
                dx = (x - scx) / srx
                dy = (y - scy) / sry
                d = math.hypot(dx, dy)
                if d <= 1.0:
                    if d > 0.87:
                        col = ib_out
                    else:
                        light = -0.58 * dx - 0.55 * dy
                        rib = 0.16 if int(round(abs(x - scx))) % 3 == 0 else 0.0
                        val = light - rib
                        if val > 0.42:
                            col = ib_top
                        elif val > 0.16:
                            col = ib_lt
                        elif val > -0.10:
                            col = ib_hi
                        elif val > -0.35:
                            col = ib_md
                        else:
                            col = ib_lo
                    _set(im, x, y, col)
        # Tiny glass fil-gozu oculus stars on side domes
        ix = int(scx)
        for ox, oy in ((ix - 2, 18), (ix + 1, 17), (ix + 3, 19)):
            _set(im, ox, oy, gl_lt if ox <= ix else gl_hi)
        # Connected brass mini-finials at apex (y=11..15)
        _fill(im, ix, 12, ix + 2, 15, yl_lo)
        _set(im, ix, 12, yl_lt)
        _set(im, ix, 11, yl_hi)
        _set(im, ix + 1, 13, yl_md)

    # 3. Central grand Ottoman lead hemisphere dome (cx=23.5, cy=18.0, rx=11.6, ry=10.6)
    mcx, mcy = 23.5, 18.0
    mrx, mry = 11.6, 10.6
    for y in range(6, 22):
        for x in range(11, 37):
            dx = (x - mcx) / mrx
            dy = (y - mcy) / mry
            d = math.hypot(dx, dy)
            if d <= 1.0:
                if d > 0.90:
                    col = ib_out
                else:
                    light = -0.56 * dx - 0.54 * dy
                    rib = 0.15 if int(round(abs(x - mcx))) % 4 == 0 else 0.0
                    val = light - rib
                    if val > 0.44:
                        col = ib_top
                    elif val > 0.18:
                        col = ib_lt
                    elif val > -0.08:
                        col = ib_hi
                    elif val > -0.32:
                        col = ib_md
                    elif val > -0.54:
                        col = ib_lo
                    else:
                        col = ib_dk
                _set(im, x, y, col)

    # Iconic glowing fil-gozu starlight oculi punched across central hammam dome
    for ox, oy, bright in (
        (19, 11, True), (24, 10, True), (28, 12, False),
        (16, 15, True), (21, 14, True), (26, 14, False), (31, 16, False),
        (18, 18, True), (23, 17, True), (29, 18, False),
    ):
        _set(im, ox, oy, yl_lt if bright else gl_lt)
        if oy + 1 < 21:
            _set(im, ox, oy + 1, ib_dk)

    # Lead dome eaves collar ring (y=20..22)
    for x in range(12, 36):
        if im.getpixel((x, 20))[3] == 255:
            _set(im, x, 20, ib_hi if x < 24 else ib_lo)
            _set(im, x, 21, yl_hi if x < 24 else yl_md)

    # 4. Grounded Ottoman brass alem finial directly attached to dome apex (y=2..8)
    _fill(im, 22, 6, 26, 8, yl_lo)
    _fill(im, 23, 3, 25, 7, yl_hi)
    _set(im, 23, 2, yl_lt)
    _set(im, 24, 2, yl_md)
    _set(im, 23, 4, yl_lt)
    _set(im, 22, 5, yl_md)
    _set(im, 25, 5, yl_lo)
    return im


def make_m092_win_cumba_bay_2x1() -> Image.Image:
    """32x16 Beyoglu / Galata projecting Ottoman timber bay-window (cumba)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    wd_out = rc("wood", 0)
    wd_dk = rc("wood", 1)
    wd_lo = rc("wood", 2)
    wd_md = rc("wood", 3)
    cd_lo = rc("cedar", 1)
    cd_md = rc("cedar", 3)
    cd_hi = rc("cedar", 4)
    cd_lt = rc("cedar", 5)
    cd_top = rc("cedar", 6)
    rt_lo = rc("rooftile", 2)
    rt_md = rc("rooftile", 3)
    rt_hi = rc("rooftile", 4)
    gl_dk = rc("glass", 1)
    gl_md = rc("glass", 3)
    yl_md = rc("yellow", 3)
    yl_hi = rc("yellow", 4)
    yl_lt = rc("yellow", 5)
    or_md = rc("orange", 3)

    # 1. Projecting 3/4 sloped terracotta & cedar hood over cumba (y=0..3)
    _fill(im, 1, 0, 31, 3, wd_out)
    _fill(im, 2, 1, 30, 2, rt_hi)
    _fill(im, 2, 2, 30, 3, rt_md)
    for rx in range(4, 30, 4):
        _set(im, rx, 1, rt_lo)
        _set(im, rx, 2, rt_lo)
    _fill(im, 1, 3, 31, 4, cd_lt)

    # 2. Main projecting timber bay casing with angled 3/4 side cheeks (y=4..13)
    _fill(im, 2, 4, 30, 13, wd_out)
    _fill(im, 3, 4, 29, 12, cd_md)
    # Bright sunlit left cheek & shaded right cheek
    _fill(im, 3, 4, 5, 12, cd_lt)
    _fill(im, 27, 4, 29, 12, cd_lo)
    # Decorative lower timber wainscot band (y=10..12)
    _fill(im, 5, 10, 27, 12, wd_md)
    for px in range(6, 26, 4):
        _fill(im, px, 10, px + 2, 12, cd_hi)

    # 3. Three tall Ottoman timber sash panes with warm interior glow
    for wx0, wx1 in ((6, 11), (13, 19), (21, 26)):
        _fill(im, wx0, 4, wx1, 10, wd_dk)
        _fill(im, wx0 + 1, 5, wx1 - 1, 10, yl_hi)
        _fill(im, wx0 + 1, 5, wx1 - 1, 6, gl_dk)
        _fill(im, wx0 + 1, 8, wx1 - 1, 10, or_md)
        # Warm window catchlight & delicate wooden sash muntins
        _set(im, wx0 + 1, 6, yl_lt)
        midx = (wx0 + wx1) // 2
        _fill(im, midx, 5, midx + 1, 10, cd_md)
        _fill(im, wx0 + 1, 7, wx1 - 1, 8, cd_hi)
    # Subtle side-cheek narrow sidelight glass glints
    _fill(im, 4, 5, 5, 9, gl_md)
    _fill(im, 27, 5, 28, 9, gl_dk)

    # 4. Molded projecting sill + three carved diagonal timber corbel brackets (y=12..16)
    _fill(im, 1, 12, 31, 13, cd_top)
    _fill(im, 1, 13, 31, 14, wd_out)
    for bx in (4, 14, 24):
        _fill(im, bx, 14, bx + 4, 15, wd_out)
        _fill(im, bx + 1, 14, bx + 3, 15, cd_hi)
        _fill(im, bx + 1, 15, bx + 3, 16, wd_lo)
        _set(im, bx + 1, 15, cd_md)
    # Tiny warm brass accent at central sill trim
    _set(im, 15, 12, yl_md)
    _set(im, 16, 12, yl_md)
    return im


def make_m092_win_levant_loggia_2x1() -> Image.Image:
    """32x16 Levantine triple-arch ochre limestone loggia (Beirut mandaloun)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    kn_out = rc("kinari", 0)
    kn_lo = rc("kinari", 1)
    kn_md = rc("kinari", 3)
    cr_lo = rc("cream", 2)
    cr_md = rc("cream", 4)
    cr_hi = rc("cream", 5)
    cr_top = rc("cream", 6)
    wh_hi = rc("white", 5)
    wh_top = rc("white", 6)
    or_md = rc("orange", 3)
    or_hi = rc("orange", 4)
    gl_dk = rc("glass", 1)
    gl_md = rc("glass", 2)
    gl_hi = rc("glass", 4)
    tl_md = rc("teal", 3)
    tl_hi = rc("teal", 5)
    yl_hi = rc("yellow", 4)
    st_dk = rc("steel", 1)

    # 1. Outer ochre-limestone surround & carved cornice (y=0..15)
    _fill(im, 1, 0, 31, 15, kn_out)
    _fill(im, 2, 1, 30, 14, cr_hi)
    _fill(im, 2, 1, 30, 2, cr_top)
    _fill(im, 2, 2, 30, 3, or_hi)  # warm Levantine ochre cornice stringcourse

    # 2. Triple pointed arches (left x=3..11, center x=12..20, right x=21..29)
    for ax0 in (3, 12, 21):
        ax1 = ax0 + 8
        # Recessed shadowy loggia gallery opening
        _fill(im, ax0 + 1, 4, ax1 - 1, 12, gl_dk)
        _fill(im, ax0 + 2, 3, ax1 - 2, 4, gl_dk)
        _fill(im, ax0 + 1, 6, ax1 - 1, 11, gl_md)
        # Warm interior lantern glow inside central & flanking arches
        _set(im, ax0 + 3, 7, yl_hi if ax0 == 12 else gl_hi)
        _set(im, ax0 + 4, 7, yl_hi if ax0 == 12 else gl_hi)
        _set(im, ax0 + 2, 8, gl_hi)
        # Pointed ochre & cream limestone voussoir arch crown
        _set(im, ax0 + 1, 4, cr_top)
        _set(im, ax0 + 2, 3, or_md)
        _set(im, ax0 + 3, 2, cr_top)
        _set(im, ax0 + 4, 2, or_md)
        _set(im, ax0 + 5, 3, cr_top)
        _set(im, ax0 + 6, 4, or_md)

    # 3. Slender white marble colonnettes dividing the triple arch
    for cx in (11, 20):
        _fill(im, cx, 5, cx + 1, 12, wh_top)
        _set(im, cx, 5, cr_md)  # carved capital
        _set(im, cx, 11, cr_lo)  # column base
        # Turquoise Iznik-glazed oculus medallion in the upper spandrel
        _fill(im, cx, 3, cx + 1, 5, tl_md)
        _set(im, cx, 3, tl_hi)

    # 4. Wrought-iron balcony railing across lower loggia (y=10..13)
    _fill(im, 3, 10, 29, 11, st_dk)
    for rx in range(4, 29, 2):
        _fill(im, rx, 11, rx + 1, 13, st_dk)
    # Carved projecting limestone balcony ledge + cast shadow (y=13..16)
    _fill(im, 1, 13, 31, 14, wh_hi)
    _fill(im, 1, 14, 31, 15, kn_md)
    _fill(im, 2, 15, 30, 16, kn_lo)
    return im


def make_m092_awning_baklava_copper_2x1() -> Image.Image:
    """32x16 Turkish bakery / baklava hammered copper canopy & enameled Iznik fascia."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    wd_out = rc("wood", 0)
    rt_out = rc("rooftile", 0)
    rt_dk = rc("rooftile", 1)
    rt_lo = rc("rooftile", 2)
    rt_md = rc("rooftile", 3)
    rt_hi = rc("rooftile", 4)
    or_md = rc("orange", 3)
    or_hi = rc("orange", 4)
    yl_lo = rc("yellow", 2)
    yl_md = rc("yellow", 3)
    yl_hi = rc("yellow", 4)
    yl_lt = rc("yellow", 5)
    nv_dk = rc("navy", 1)
    tl_md = rc("teal", 3)
    tl_hi = rc("teal", 5)

    # 1. Upper enameled navy & turquoise Iznik geometric fascia band (y=1..5)
    _fill(im, 1, 1, 31, 5, rt_out)
    _fill(im, 2, 2, 30, 4, nv_dk)
    _fill(im, 2, 1, 30, 2, yl_hi)  # top brass beading
    for gx in range(3, 29, 4):
        _fill(im, gx, 2, gx + 2, 4, tl_md)
        _set(im, gx, 2, tl_hi)
        _set(im, gx + 2, 3, yl_md)

    # 2. Sloped hammered standing-seam copper canopy (y=5..12)
    _fill(im, 1, 5, 31, 13, wd_out)
    for y in range(5, 12):
        for x in range(2, 30):
            rib = (x - 2) % 4
            if rib == 0:
                col = yl_lt if y < 8 else yl_md
            elif rib == 3:
                col = rt_lo if y < 9 else rt_dk
            else:
                if y < 7:
                    col = or_hi
                elif y < 10:
                    col = or_md if rib == 1 else rt_hi
                else:
                    col = rt_md
            _set(im, x, y, col)

    # 3. Scalloped brass-trimmed valance fringe (y=12..15)
    for x in range(2, 30):
        scallop = (x - 2) % 4 in (1, 2)
        _set(im, x, 12, yl_hi if (x % 2 == 0) else yl_md)
        if scallop:
            _set(im, x, 13, rt_md if (x % 4 == 1) else yl_lo)
            _set(im, x, 14, rt_out)
        else:
            _set(im, x, 13, rt_out)
    return im


def make_m092_prop_bosphorus_pergola_2x1() -> Image.Image:
    """32x16 Bosphorus rooftop timber pergola terrace with sun-sail, vines & lantern glow."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    wd_out = rc("wood", 0)
    wd_lo = rc("wood", 2)
    cd_lo = rc("cedar", 1)
    cd_md = rc("cedar", 3)
    cd_hi = rc("cedar", 4)
    cd_lt = rc("cedar", 5)
    cr_md = rc("cream", 4)
    cr_hi = rc("cream", 5)
    cr_top = rc("cream", 6)
    kn_out = rc("kinari", 0)
    kn_md = rc("kinari", 3)
    tl_md = rc("teal", 3)
    tl_hi = rc("teal", 4)
    fg_dk = rc("foliage", 1)
    fg_md = rc("foliage", 3)
    fg_hi = rc("foliage", 5)
    pk_hi = rc("pink", 4)
    yl_lt = rc("yellow", 5)
    or_hi = rc("orange", 4)

    # 1. Overhead 3/4 slatted cedar pergola canopy with cream & teal woven sun-sail (y=1..7)
    _fill(im, 1, 1, 31, 7, wd_out)
    for y in range(2, 6):
        for x in range(2, 30):
            band = (x - 2) % 6
            if band in (0, 1):
                col = cd_lt if y < 4 else cd_md
            elif band in (2, 3):
                col = cr_top if y < 4 else cr_hi
            else:
                col = tl_hi if y < 4 else tl_md
            _set(im, x, y, col)
    # Front timber crossbeam fascia (y=6..7)
    _fill(im, 1, 6, 31, 7, cd_hi)
    _fill(im, 2, 6, 30, 7, cd_lt)
    _fill(im, 1, 7, 31, 8, wd_out)

    # 2. Trailing Mediterranean greenery & pink bougainvillea clusters on corners
    for vx, vy in (
        (2, 2), (3, 2), (4, 3), (2, 4), (3, 5), (2, 6), (3, 7),
        (28, 2), (29, 2), (27, 3), (29, 4), (28, 5), (29, 6), (28, 7),
    ):
        _set(im, vx, vy, fg_hi if (vx + vy) % 2 == 0 else fg_md)
    for bx, by in ((3, 3), (2, 5), (28, 3), (29, 5)):
        _set(im, bx, by, pk_hi)

    # 3. Four timber support posts + warm string-lantern accents under beam (y=7..14)
    for px in (3, 11, 20, 27):
        _fill(im, px, 7, px + 2, 14, wd_lo)
        _fill(im, px, 7, px + 1, 14, cd_hi)
    # Glowing bistro string lanterns hanging directly off beam (connected to y=7)
    for lx in (7, 15, 16, 24):
        _set(im, lx, 8, yl_lt)
        _set(im, lx, 9, or_hi)
    # Cozy rooftop cafe tables & planter shrubs behind balustrade (connected at y=10..13)
    _fill(im, 6, 10, 10, 12, cr_top)
    _fill(im, 7, 12, 9, 13, cd_lo)
    _fill(im, 22, 10, 26, 12, cr_top)
    _fill(im, 23, 12, 25, 13, cd_lo)
    _fill(im, 14, 10, 18, 12, fg_md)
    _set(im, 15, 10, fg_hi)
    _set(im, 17, 10, pk_hi)

    # 4. Grounded sandstone rooftop parapet & terracotta planter curb (y=12..16)
    _fill(im, 1, 12, 31, 16, kn_out)
    _fill(im, 2, 12, 30, 13, cr_top)
    _fill(im, 2, 13, 30, 15, cr_md)
    for rx in range(5, 28, 4):
        _fill(im, rx, 13, rx + 2, 15, kn_md)
    _fill(im, 2, 15, 30, 16, fg_dk)
    return im


def make_m092_door_iznik_portal_2x1() -> Image.Image:
    """32x16 Turquoise & cobalt Iznik-tile arched Ottoman portal (flush to y=15)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    kn_out = rc("kinari", 0)
    kn_md = rc("kinari", 3)
    cr_md = rc("cream", 4)
    cr_hi = rc("cream", 5)
    cr_top = rc("cream", 6)
    wh_top = rc("white", 6)
    tl_out = rc("teal", 0)
    tl_lo = rc("teal", 2)
    tl_md = rc("teal", 3)
    tl_hi = rc("teal", 4)
    tl_lt = rc("teal", 5)
    bl_md = rc("blue", 3)
    bl_hi = rc("blue", 4)
    wd_out = rc("wood", 0)
    wd_dk = rc("wood", 1)
    wd_lo = rc("wood", 2)
    wd_md = rc("wood", 3)
    cd_md = rc("cedar", 3)
    cd_hi = rc("cedar", 4)
    yl_md = rc("yellow", 3)
    yl_hi = rc("yellow", 4)
    yl_lt = rc("yellow", 5)

    # 1. Carved limestone cornice lintel & flanking pilasters (y=0..15)
    _fill(im, 1, 0, 31, 16, kn_out)
    _fill(im, 2, 1, 30, 2, cr_top)
    _fill(im, 2, 2, 30, 3, cr_md)
    # Flanking cream limestone pilasters (x=2..4 and x=28..30)
    _fill(im, 2, 3, 5, 14, cr_hi)
    _fill(im, 2, 3, 3, 14, cr_top)
    _fill(im, 27, 3, 30, 14, cr_md)
    _fill(im, 27, 3, 28, 14, cr_hi)

    # 2. Glazed turquoise & cobalt Iznik ceramic tile surround (x=5..27, y=3..14)
    _fill(im, 5, 3, 27, 14, tl_out)
    _fill(im, 5, 3, 27, 14, tl_md)
    for y in range(3, 14):
        for x in range(5, 27):
            if (x + y) % 3 == 0:
                _set(im, x, y, tl_hi)
            elif (x + y) % 3 == 1 and y < 7:
                _set(im, x, y, bl_md)
    # Crisp white & turquoise Iznik floral star dots in upper spandrels
    for sx, sy in ((6, 4), (8, 4), (6, 6), (23, 4), (25, 4), (25, 6)):
        _set(im, sx, sy, wh_top)
    for bx, by in ((7, 5), (24, 5)):
        _set(im, bx, by, bl_hi)
        _set(im, bx, by - 1, tl_lt)

    # 3. Pointed limestone arch ring & brass keystone framing recessed cedar double doors
    arch_ring = [
        (7, 8), (7, 7), (8, 6), (9, 5), (11, 4), (13, 3), (15, 3), (16, 3),
        (18, 3), (20, 4), (22, 5), (23, 6), (24, 7), (24, 8),
    ]
    for ax, ay in arch_ring:
        _set(im, ax, ay, cr_top)
    _fill(im, 15, 3, 17, 5, yl_hi)  # golden keystone

    # Recessed arched wooden double doors (x=8..24, y=5..14)
    _fill(im, 8, 7, 24, 14, wd_out)
    _fill(im, 9, 6, 23, 14, wd_md)
    _fill(im, 11, 5, 21, 7, wd_dk)
    # Warm backlit stained-glass transom lunette inside arch top
    _fill(im, 11, 5, 21, 7, yl_hi)
    _fill(im, 13, 4, 19, 6, yl_lt)
    _set(im, 15, 5, tl_hi)
    _set(im, 16, 5, tl_hi)
    # Carved cedar door panels & central meeting seam
    _fill(im, 9, 7, 15, 14, cd_md)
    _fill(im, 17, 7, 23, 14, cd_md)
    _fill(im, 10, 8, 14, 13, wd_lo)
    _fill(im, 18, 8, 22, 13, wd_lo)
    _fill(im, 11, 9, 13, 12, cd_hi)
    _fill(im, 19, 9, 21, 12, cd_hi)
    _fill(im, 15, 7, 17, 14, wd_out)
    # Brass ring knockers
    _set(im, 14, 10, yl_lt)
    _set(im, 17, 10, yl_md)

    # 4. Flush cream limestone threshold step at y=14..16
    _fill(im, 1, 14, 31, 15, cr_top)
    _fill(im, 1, 15, 31, 16, kn_md)
    for sx in (6, 16, 25):
        _set(im, sx, 15, tl_lo)
    return im


def build_bespoke_parts() -> list[Path]:
    creators = {
        "m092_prop_hammam_domes_3x2": make_m092_prop_hammam_domes_3x2,
        "m092_win_cumba_bay_2x1": make_m092_win_cumba_bay_2x1,
        "m092_win_levant_loggia_2x1": make_m092_win_levant_loggia_2x1,
        "m092_awning_baklava_copper_2x1": make_m092_awning_baklava_copper_2x1,
        "m092_prop_bosphorus_pergola_2x1": make_m092_prop_bosphorus_pergola_2x1,
        "m092_door_iznik_portal_2x1": make_m092_door_iznik_portal_2x1,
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
# 20 Distinct Istanbul / Beirut / Baku / Izmir Architectural Buildings
# ---------------------------------------------------------------------------

def build_specs() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Istanbul Cemberlitas-style domed grand hammam (13x9)
    buildings.append({
        "id": "m092_cemberlitas_grand_hammam",
        "nameKo": "이스탄불 쳄베를리타쉬풍 돔 함맘 대중목욕탕",
        "nameEn": "Istanbul Cemberlitas-Style Domed Grand Hammam",
        "category": "service",
        "style": "ottoman-hammam",
        "interior": "bathhouse",
        "width": 13,
        "height": 9,
        "doorEvents": [
            {"x": 4, "y": 8, "w": 2, "h": 1},
            {"x": 7, "y": 8, "w": 2, "h": 1},
        ],
        "tags": [*BASE_TAGS, "이스탄불", "함맘", "터키탕", "대중목욕탕", "돔", "오스만", "istanbul", "hammam", "bathhouse", "ottoman", "dome"],
        "stamps": [
            # Central tall limestone domed bath hall (x=3..10, y=0..9, 3 roof rows)
            deck("gl_deck_sand", 3, 0, 7, 3),
            *wall_rows("gl_wall_sandstone", 3, 3, 9, 7, ground_row=True),
            # Flanking lower warm-room wings (x=0..3 and x=10..13, y=2..9, 2 roof rows)
            deck("gl_deck_sand", 0, 2, 3, 2),
            *wall_rows("gl_wall_sandstone", 0, 4, 9, 3, ground_row=True),
            deck("gl_deck_sand", 10, 2, 3, 2),
            *wall_rows("gl_wall_sandstone", 10, 4, 9, 3, ground_row=True),
            # Grounded Ottoman lead dome cluster + twin turquoise cupolas on solid decks
            p("m092_prop_hammam_domes_3x2", 5, 0),
            p("gl_prop_dome_2x2", 1, 2),
            p("gl_prop_dome_2x2", 10, 2),
            # Symmetric clerestory Levantine loggias & mashrabiya privacy screens
            p("m092_win_levant_loggia_2x1", 4, 4),
            p("gl_win_arched", 6, 4),
            p("m092_win_levant_loggia_2x1", 7, 4),
            p("gl_win_mashrabiya", 1, 5),
            p("gl_win_mashrabiya", 11, 5),
            p("gl_win_arched", 4, 6),
            p("gl_win_mashrabiya", 6, 6),
            p("gl_win_arched", 8, 6),
            # Ground-floor Cifte Hamam twin turquoise Iznik entrance portals
            p("gl_win_arched", 1, 8),
            p("m092_door_iznik_portal_2x1", 4, 8),
            p("gl_win_arched", 6, 8),
            p("m092_door_iznik_portal_2x1", 7, 8),
            p("gl_win_arched", 11, 8),
        ],
    })

    # 2. Karakoy copper-canopy baklava & simit bakery (7x7)
    buildings.append({
        "id": "m092_karakoy_baklava_bakery",
        "nameKo": "카라쿄이 구리차양 바클라바·시미트 베이커리",
        "nameEn": "Karakoy Copper-Canopy Baklava & Simit Bakery",
        "category": "cafe",
        "style": "istanbul-bakery",
        "interior": "bakery",
        "width": 7,
        "height": 7,
        "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}],
        "tags": [*BASE_TAGS, "이스탄불", "카라쿄이", "바클라바", "시미트", "베이커리", "빵집", "청록지붕", "istanbul", "karakoy", "baklava", "simit", "bakery", "cafe"],
        "stamps": [
            *sloped_roof("gl_roof_teal", 0, 0, 7, 2),
            *wall_rows("gl_wall_sandstone", 0, 2, 7, 7, ground_row=True),
            p("gl_win_arched", 1, 3),
            p("m092_win_cumba_bay_2x1", 2, 3),
            p("gl_win_arched", 5, 3),
            p("m092_awning_baklava_copper_2x1", 1, 5),
            p("m092_awning_baklava_copper_2x1", 4, 5),
            p("m092_door_iznik_portal_2x1", 1, 6),
            p("gl_win_shop_2x1", 4, 6),
        ],
    })

    # 3. Beyoglu timber cumba bay-window townhouse (6x8)
    buildings.append({
        "id": "m092_beyoglu_cumba_townhouse",
        "nameKo": "베이올루 목조 줌바 발코니 상가주택",
        "nameEn": "Beyoglu Timber Cumba Bay-Window Townhouse",
        "category": "residential",
        "style": "ottoman-townhouse",
        "interior": "townhouse",
        "width": 6,
        "height": 8,
        "doorEvents": [{"x": 2, "y": 7, "w": 2, "h": 1}],
        "tags": [*BASE_TAGS, "이스탄불", "베이올루", "줌바", "상가주택", "테라코타지붕", "istanbul", "beyoglu", "cumba", "townhouse", "residential"],
        "stamps": [
            *sloped_roof("gl_roof_terra", 0, 0, 6, 2),
            *wall_rows("gl_wall_civic_white", 0, 2, 6, 6, ground_row=False),
            *wall_rows("gl_wall_sandstone", 0, 6, 8, 6, ground_row=True),
            p("m092_win_cumba_bay_2x1", 2, 3),
            p("gl_win_casement_lit", 1, 3),
            p("gl_win_casement", 4, 3),
            p("m092_win_cumba_bay_2x1", 2, 5),
            p("gl_win_casement", 1, 5),
            p("gl_win_casement_lit", 4, 5),
            p("gl_awning_red_2x1", 2, 6),
            p("gl_win_arched", 1, 7),
            p("gl_door_souq_2x1", 2, 7),
            p("gl_win_arched", 4, 7),
        ],
    })

    # 4. Bosphorus Strait pergola terrace boutique hotel (12x10)
    buildings.append({
        "id": "m092_bosphorus_terrace_hotel",
        "nameKo": "보스포루스 해협 페르골라 테라스 부티크 호텔",
        "nameEn": "Bosphorus Strait Pergola Terrace Boutique Hotel",
        "category": "hotel",
        "style": "bosphorus-hotel",
        "interior": "hotel",
        "width": 12,
        "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 5, "y": 9, "w": 2, "h": 1},
            {"x": 9, "y": 9, "w": 2, "h": 1},
        ],
        "tags": [*BASE_TAGS, "이스탄불", "보스포루스", "해협호텔", "테라스호텔", "페르골라", "청록지붕", "istanbul", "bosphorus", "terrace-hotel", "boutique-hotel", "pergola"],
        "stamps": [
            # Central tall teal-roofed neoclassical palace wing (x=3..9, y=0..10)
            *sloped_roof("gl_roof_teal", 3, 0, 6, 2),
            *wall_rows("gl_wall_civic_white", 3, 2, 7, 6, ground_row=False),
            *wall_rows("gl_wall_sandstone", 3, 7, 10, 6, ground_row=True),
            # Twin sea-view sandstone terrace wings (x=0..3 and x=9..12, y=3..10, 2 roof rows)
            deck("gl_deck_sand", 0, 3, 3, 2),
            *wall_rows("gl_wall_sandstone", 0, 5, 10, 3, ground_row=True),
            deck("gl_deck_sand", 9, 3, 3, 2),
            *wall_rows("gl_wall_sandstone", 9, 5, 10, 3, ground_row=True),
            # Grounded rooftop Bosphorus pergolas on side terraces
            p("m092_prop_bosphorus_pergola_2x1", 0, 3),
            p("m092_prop_bosphorus_pergola_2x1", 10, 3),
            # Upper neoclassical & Levantine loggia tiers
            p("gl_win_arched", 4, 3),
            p("m092_win_levant_loggia_2x1", 5, 3),
            p("gl_win_arched", 7, 3),
            p("gl_win_casement_lit", 4, 5),
            p("m092_win_cumba_bay_2x1", 5, 5),
            p("gl_win_casement_lit", 7, 5),
            p("gl_win_arched", 1, 6),
            p("gl_win_arched", 10, 6),
            p("gl_awning_teal_2x1", 1, 8),
            p("m092_awning_baklava_copper_2x1", 5, 8),
            p("gl_awning_teal_2x1", 9, 8),
            # Triple waterfront portals
            p("m092_door_iznik_portal_2x1", 1, 9),
            p("gl_win_arched", 3, 9),
            p("gl_door_civic_2x1", 5, 9),
            p("gl_win_arched", 8, 9),
            p("m092_door_iznik_portal_2x1", 9, 9),
        ],
    })

    # 5. Grand Bazaar stone merchant han (13x9)
    buildings.append({
        "id": "m092_grand_bazaar_han",
        "nameKo": "카팔르차르쉬 대바자르 석조 한 상가",
        "nameEn": "Grand Bazaar Stone Merchant Han",
        "category": "commercial",
        "style": "ottoman-bazaar-han",
        "interior": "bazaar",
        "width": 13,
        "height": 9,
        "doorEvents": [
            {"x": 4, "y": 8, "w": 2, "h": 1},
            {"x": 7, "y": 8, "w": 2, "h": 1},
        ],
        "tags": [*BASE_TAGS, "이스탄불", "그랜드바자르", "카팔르차르쉬", "한", "석조상가", "시장", "istanbul", "grand-bazaar", "han", "caravanserai", "commercial"],
        "stamps": [
            # Central domed entry pavilion (x=3..10, y=0..9, 2 roof rows)
            deck("gl_deck_sand", 3, 0, 7, 2),
            *wall_rows("gl_wall_sandstone", 3, 2, 9, 7, ground_row=True),
            # Flanking terracotta-roofed merchant wings (x=0..3 and x=10..13, y=1..9, 2 roof rows)
            *sloped_roof("gl_roof_terra", 0, 1, 3, 2),
            *wall_rows("gl_wall_sandstone", 0, 3, 9, 3, ground_row=True),
            *sloped_roof("gl_roof_terra", 10, 1, 3, 2),
            *wall_rows("gl_wall_sandstone", 10, 3, 9, 3, ground_row=True),
            # Grounded Ottoman lead multi-dome cluster centered on central deck (x=5..8, y=0..2)
            p("m092_prop_hammam_domes_3x2", 5, 0),
            # Symmetric upper bazaar gallery arches & mashrabiya bays
            p("gl_win_mashrabiya", 1, 4),
            p("m092_win_levant_loggia_2x1", 4, 3),
            p("gl_win_arched", 6, 3),
            p("m092_win_levant_loggia_2x1", 7, 3),
            p("gl_win_mashrabiya", 11, 4),
            p("gl_win_arched", 1, 6),
            p("m092_win_cumba_bay_2x1", 4, 5),
            p("m092_win_cumba_bay_2x1", 7, 5),
            p("gl_win_arched", 11, 6),
            # Copper & teal bazaar canopies over twin central souq portals & flanking vitrines
            p("m092_awning_baklava_copper_2x1", 1, 7),
            p("gl_awning_teal_2x1", 4, 7),
            p("gl_awning_teal_2x1", 7, 7),
            p("m092_awning_baklava_copper_2x1", 10, 7),
            p("gl_win_shop_2x1", 1, 8),
            p("gl_door_souq_2x1", 4, 8),
            p("gl_win_arched", 6, 8),
            p("gl_door_souq_2x1", 7, 8),
            p("gl_win_shop_2x1", 10, 8),
        ],
    })

    # 6. Beirut Gemmayzeh triple-arch loggia stone apartment (8x9)
    buildings.append({
        "id": "m092_beirut_gemmayzeh_loggia_apt",
        "nameKo": "베이루트 제마이제 삼연아치 로지아 석조 아파트",
        "nameEn": "Beirut Gemmayzeh Triple-Arch Loggia Stone Apartment",
        "category": "residential",
        "style": "levantine-mandaloun",
        "interior": "apartment",
        "width": 8,
        "height": 9,
        "doorEvents": [{"x": 1, "y": 8, "w": 2, "h": 1}],
        "tags": [*BASE_TAGS, "country:lb", "베이루트", "레바논", "제마이제", "삼연아치", "로지아", "석조아파트", "beirut", "lebanon", "gemmayzeh", "levantine", "loggia", "apartment"],
        "stamps": [
            *sloped_roof("gl_roof_terra", 0, 0, 8, 2),
            *wall_rows("gl_wall_sandstone", 0, 2, 9, 8, ground_row=True),
            # Stacked classic Beirut central triple-arch mandaloun loggias
            p("gl_win_arched", 1, 3),
            p("m092_win_levant_loggia_2x1", 3, 3),
            p("gl_win_arched", 6, 3),
            p("gl_win_arched", 1, 5),
            p("m092_win_levant_loggia_2x1", 3, 5),
            p("gl_win_arched", 6, 5),
            # Ground-floor neighborhood cafe awning & souq doorway
            p("gl_awning_teal_2x1", 1, 7),
            p("gl_awning_red_2x1", 4, 7),
            p("gl_door_souq_2x1", 1, 8),
            p("gl_win_shop_2x1", 4, 8),
            p("gl_win_arched", 6, 8),
        ],
    })

    # 7. Baku Old City turquoise-dome caravanserai arcade (11x8)
    buildings.append({
        "id": "m092_baku_icheri_sheher_caravanserai",
        "nameKo": "바쿠 구시가지 청록돔 카라반사라이 상가",
        "nameEn": "Baku Old City Turquoise-Dome Caravanserai Arcade",
        "category": "commercial",
        "style": "baku-limestone-dome",
        "interior": "bazaar",
        "width": 11,
        "height": 8,
        "doorEvents": [
            {"x": 2, "y": 7, "w": 2, "h": 1},
            {"x": 7, "y": 7, "w": 2, "h": 1},
        ],
        "tags": [*BASE_TAGS, "country:az", "바쿠", "아제르바이잔", "구시가지", "카라반사라이", "청록돔", "baku", "azerbaijan", "icheri-sheher", "caravanserai", "turquoise-dome"],
        "stamps": [
            deck("gl_deck_sand", 0, 0, 11, 2),
            *wall_rows("gl_wall_sandstone", 0, 2, 8, 11, ground_row=True),
            # Twin turquoise Baku domes flanking a rooftop pergola lounge (all grounded on deck)
            p("gl_prop_dome_2x2", 1, 0),
            p("m092_prop_bosphorus_pergola_2x1", 4, 0),
            p("gl_prop_dome_2x2", 8, 0),
            # Carved stone gallery facade
            p("gl_win_mashrabiya", 1, 3),
            p("m092_win_levant_loggia_2x1", 3, 3),
            p("m092_win_levant_loggia_2x1", 6, 3),
            p("gl_win_mashrabiya", 9, 3),
            p("gl_win_arched", 1, 5),
            p("gl_win_arched", 4, 5),
            p("gl_win_arched", 6, 5),
            p("gl_win_arched", 9, 5),
            p("m092_awning_baklava_copper_2x1", 2, 6),
            p("gl_awning_teal_2x1", 7, 6),
            p("m092_door_iznik_portal_2x1", 2, 7),
            p("gl_win_shop_2x1", 4, 7),
            p("gl_door_souq_2x1", 7, 7),
            p("gl_win_arched", 9, 7),
        ],
    })

    # 8. Galata Hill teal-roof Turkish coffee roastery cafe (7x8)
    buildings.append({
        "id": "m092_galata_corner_roastery_cafe",
        "nameKo": "갈라타 언덕 청록지붕 터키커피 로스터리 카페",
        "nameEn": "Galata Hill Teal-Roof Turkish Coffee Roastery Cafe",
        "category": "cafe",
        "style": "galata-corner-cafe",
        "interior": "cafe",
        "width": 7,
        "height": 8,
        "doorEvents": [{"x": 1, "y": 7, "w": 2, "h": 1}],
        "tags": [*BASE_TAGS, "이스탄불", "갈라타", "터키커피", "로스터리", "카페", "청록지붕", "istanbul", "galata", "turkish-coffee", "roastery", "cafe"],
        "stamps": [
            # Left tall civic-white corner tower block (x=0..4, y=0..8, 2 roof rows)
            *sloped_roof("gl_roof_teal", 0, 0, 4, 2),
            *wall_rows("gl_wall_civic_white", 0, 2, 6, 4, ground_row=False),
            *wall_rows("gl_wall_sandstone", 0, 6, 8, 4, ground_row=True),
            # Right stepped sandstone terrace cafe wing (x=4..7, y=2..8, 2 roof rows)
            deck("gl_deck_sand", 4, 2, 3, 2),
            *wall_rows("gl_wall_sandstone", 4, 4, 8, 3, ground_row=True),
            # Grounded pergola terrace on right wing roof
            p("m092_prop_bosphorus_pergola_2x1", 4, 2),
            # Upper Galata timber bay & sunlit casements
            p("m092_win_cumba_bay_2x1", 1, 3),
            p("gl_win_casement_lit", 1, 5),
            p("gl_win_casement_lit", 2, 5),
            p("gl_win_arched", 5, 5),
            p("m092_awning_baklava_copper_2x1", 1, 6),
            p("gl_awning_teal_2x1", 4, 6),
            p("m092_door_iznik_portal_2x1", 1, 7),
            p("gl_win_shop_2x1", 4, 7),
        ],
    })

    # 9. Izmir Alsancak cumba row shophouses (9x7)
    buildings.append({
        "id": "m092_izmir_alsancak_cumba_shops",
        "nameKo": "이즈미르 알산작 줌바 발코니 상가연립",
        "nameEn": "Izmir Alsancak Cumba Row Shophouses",
        "category": "commercial",
        "style": "aegean-cumba-row",
        "interior": "shop",
        "width": 9,
        "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 2, "h": 1},
            {"x": 6, "y": 6, "w": 2, "h": 1},
        ],
        "tags": [*BASE_TAGS, "이즈미르", "알산작", "줌바", "상가연립", "에게해", "izmir", "alsancak", "cumba", "shophouse", "aegean", "commercial"],
        "stamps": [
            *sloped_roof("gl_roof_terra", 0, 0, 9, 2),
            *wall_rows("gl_wall_civic_white", 0, 2, 5, 9, ground_row=False),
            *wall_rows("gl_wall_sandstone", 0, 5, 7, 9, ground_row=True),
            # Rhythmic paired timber cumba bays across second story
            p("m092_win_cumba_bay_2x1", 1, 3),
            p("gl_win_casement_lit", 4, 3),
            p("m092_win_cumba_bay_2x1", 6, 3),
            p("m092_awning_baklava_copper_2x1", 1, 5),
            p("gl_awning_teal_2x1", 4, 5),
            p("gl_awning_red_2x1", 6, 5),
            p("gl_door_souq_2x1", 1, 6),
            p("gl_win_shop_2x1", 4, 6),
            p("m092_door_iznik_portal_2x1", 6, 6),
        ],
    })

    # 10. Beirut Hamra loggia terrace hotel (10x10)
    buildings.append({
        "id": "m092_beirut_hamra_terrace_hotel",
        "nameKo": "베이루트 함라 로지아 테라스 호텔",
        "nameEn": "Beirut Hamra Loggia Terrace Hotel",
        "category": "hotel",
        "style": "beirut-terrace-hotel",
        "interior": "hotel",
        "width": 10,
        "height": 10,
        "doorEvents": [{"x": 4, "y": 9, "w": 2, "h": 1}],
        "tags": [*BASE_TAGS, "country:lb", "베이루트", "함라", "레바논", "로지아", "테라스호텔", "beirut", "hamra", "lebanon", "terrace-hotel", "loggia", "hotel"],
        "stamps": [
            deck("gl_deck_sand", 0, 0, 10, 2),
            *wall_rows("gl_wall_sandstone", 0, 2, 7, 10, ground_row=False),
            *wall_rows("gl_wall_civic_white", 0, 7, 10, 10, ground_row=True),
            # Twin rooftop dining pergolas + central skylight on flat sand terrace
            p("m092_prop_bosphorus_pergola_2x1", 1, 0),
            p("gl_prop_skylight_2x1", 4, 0),
            p("m092_prop_bosphorus_pergola_2x1", 7, 0),
            # Three stories of stacked Levantine triple-arch balconies
            p("m092_win_levant_loggia_2x1", 1, 3),
            p("m092_win_levant_loggia_2x1", 4, 3),
            p("m092_win_levant_loggia_2x1", 7, 3),
            p("gl_win_arched", 1, 5),
            p("m092_win_levant_loggia_2x1", 4, 5),
            p("gl_win_arched", 8, 5),
            p("gl_win_casement_lit", 2, 5),
            p("gl_win_casement_lit", 7, 5),
            p("gl_win_arched", 1, 7),
            p("gl_sign_civic_2x1", 4, 7),
            p("gl_win_arched", 8, 7),
            p("gl_awning_blue_2x1", 1, 8),
            p("gl_awning_blue_2x1", 7, 8),
            p("gl_win_shop_2x1", 1, 9),
            p("gl_door_civic_2x1", 4, 9),
            p("gl_win_shop_2x1", 7, 9),
        ],
    })

    # 11. Spice Bazaar Iznik-tile spice & lokum shop (8x7)
    buildings.append({
        "id": "m092_spice_bazaar_lokum_house",
        "nameKo": "이집션 바자르 이즈니크 타일 향신료·로쿰 상점",
        "nameEn": "Spice Bazaar Iznik-Tile Spice & Lokum Shop",
        "category": "commercial",
        "style": "ottoman-spice-shop",
        "interior": "spice_shop",
        "width": 8,
        "height": 7,
        "doorEvents": [{"x": 3, "y": 6, "w": 2, "h": 1}],
        "tags": [*BASE_TAGS, "이스탄불", "스파이스바자르", "향신료상점", "로쿰", "터키쉬딜라이트", "이즈니크타일", "istanbul", "spice-bazaar", "lokum", "iznik-tile", "shop"],
        "stamps": [
            *sloped_roof("gl_roof_teal", 0, 0, 8, 2),
            *wall_rows("gl_wall_sandstone", 0, 2, 7, 8, ground_row=True),
            p("gl_win_mashrabiya", 1, 3),
            p("m092_win_levant_loggia_2x1", 3, 3),
            p("gl_win_mashrabiya", 6, 3),
            p("m092_awning_baklava_copper_2x1", 1, 5),
            p("m092_awning_baklava_copper_2x1", 5, 5),
            p("gl_win_shop_2x1", 1, 6),
            p("m092_door_iznik_portal_2x1", 3, 6),
            p("gl_win_shop_2x1", 5, 6),
        ],
    })

    # 12. Neighborhood stone domed hammam (8x7)
    buildings.append({
        "id": "m092_neighborhood_domed_hammam",
        "nameKo": "골목길 석조 소형 함맘 목욕탕",
        "nameEn": "Neighborhood Stone Domed Hammam",
        "category": "service",
        "style": "ottoman-hammam",
        "interior": "bathhouse",
        "width": 8,
        "height": 7,
        "doorEvents": [{"x": 3, "y": 6, "w": 2, "h": 1}],
        "tags": [*BASE_TAGS, "이스탄불", "함맘", "소형목욕탕", "터키탕", "납돔", "istanbul", "hammam", "bathhouse", "neighborhood", "dome"],
        "stamps": [
            deck("gl_deck_sand", 0, 0, 8, 2),
            *wall_rows("gl_wall_sandstone", 0, 2, 7, 8, ground_row=True),
            # Asymmetric Ottoman double-chamber dome roof (lead cluster + turquoise cupola)
            p("m092_prop_hammam_domes_3x2", 1, 0),
            p("gl_prop_dome_2x2", 5, 0),
            p("gl_win_arched", 1, 3),
            p("gl_win_arched", 3, 3),
            p("gl_win_arched", 4, 3),
            p("gl_win_arched", 6, 3),
            p("gl_win_mashrabiya", 1, 5),
            p("gl_win_mashrabiya", 6, 5),
            p("gl_win_arched", 1, 6),
            p("m092_door_iznik_portal_2x1", 3, 6),
            p("gl_win_arched", 6, 6),
        ],
    })

    # 13. Simit & borek alley oven bakery (5x5)
    buildings.append({
        "id": "m092_simit_borek_corner_oven",
        "nameKo": "시미트·뵈렉 화덕 소형 골목 베이커리",
        "nameEn": "Simit & Borek Alley Oven Bakery",
        "category": "cafe",
        "style": "istanbul-bakery",
        "interior": "bakery",
        "width": 5,
        "height": 5,
        "doorEvents": [{"x": 1, "y": 4, "w": 2, "h": 1}],
        "tags": [*BASE_TAGS, "이스탄불", "시미트", "뵈렉", "화덕빵집", "소형베이커리", "istanbul", "simit", "borek", "bakery", "oven", "cafe"],
        "stamps": [
            *sloped_roof("gl_roof_terra", 0, 0, 5, 2),
            *wall_rows("gl_wall_sandstone", 0, 2, 5, 5, ground_row=True),
            p("m092_win_cumba_bay_2x1", 1, 2),
            p("gl_win_arched", 3, 2),
            p("m092_awning_baklava_copper_2x1", 1, 3),
            p("gl_door_souq_2x1", 1, 4),
            p("gl_win_arched", 3, 4),
        ],
    })

    # 14. Baku Boulevard teal-roof neoclassical hotel (11x11)
    buildings.append({
        "id": "m092_baku_boulevard_teal_hotel",
        "nameKo": "바쿠 해변대로 청록지붕 네오클래식 호텔",
        "nameEn": "Baku Boulevard Teal-Roof Neoclassical Hotel",
        "category": "hotel",
        "style": "baku-neoclassical-hotel",
        "interior": "grand_hotel",
        "width": 11,
        "height": 11,
        "doorEvents": [
            {"x": 1, "y": 10, "w": 2, "h": 1},
            {"x": 4, "y": 10, "w": 2, "h": 1},
            {"x": 8, "y": 10, "w": 2, "h": 1},
        ],
        "tags": [*BASE_TAGS, "country:az", "바쿠", "아제르바이잔", "카스피해", "청록지붕", "네오클래식호텔", "baku", "azerbaijan", "boulevard-hotel", "teal-roof", "neoclassical", "hotel"],
        "stamps": [
            # Tall central teal mansard hotel block (x=3..8, y=0..11, 3 roof rows)
            *sloped_roof("gl_roof_teal", 3, 0, 5, 3),
            *wall_rows("gl_wall_civic_white", 3, 3, 8, 5, ground_row=False),
            *wall_rows("gl_wall_sandstone", 3, 8, 11, 5, ground_row=True),
            # Flanking Caspian sea-terrace wings (x=0..3 and x=8..11, y=3..11, 2 roof rows)
            deck("gl_deck_sand", 0, 3, 3, 2),
            *wall_rows("gl_wall_sandstone", 0, 5, 11, 3, ground_row=True),
            deck("gl_deck_sand", 8, 3, 3, 2),
            *wall_rows("gl_wall_sandstone", 8, 5, 11, 3, ground_row=True),
            # Grounded corner turquoise domes atop flanking Baku wings
            p("gl_prop_dome_2x2", 1, 3),
            p("gl_prop_dome_2x2", 8, 3),
            # Multi-floor loggias & lit hotel suites
            p("m092_win_levant_loggia_2x1", 4, 4),
            p("gl_win_arched", 6, 4),
            p("m092_win_levant_loggia_2x1", 4, 6),
            p("gl_win_arched", 6, 6),
            p("gl_win_casement_lit", 1, 6),
            p("gl_win_casement_lit", 9, 6),
            p("gl_win_arched", 1, 8),
            p("gl_sign_civic_2x1", 4, 8),
            p("gl_win_arched", 9, 8),
            p("gl_awning_teal_2x1", 1, 9),
            p("gl_awning_teal_2x1", 8, 9),
            # Ground-floor boulevard arcade entrances
            p("m092_door_iznik_portal_2x1", 1, 10),
            p("gl_door_civic_2x1", 4, 10),
            p("gl_win_arched", 6, 10),
            p("m092_door_iznik_portal_2x1", 8, 10),
        ],
    })

    # 15. Kadikoy Strait-view terrace meze & meyhane tavern (8x7)
    buildings.append({
        "id": "m092_kadikoy_meze_meyhane",
        "nameKo": "카디쿄이 해협 테라스 메제·메이하네 선술집",
        "nameEn": "Kadikoy Strait-View Terrace Meze & Meyhane Tavern",
        "category": "restaurant",
        "style": "istanbul-meyhane",
        "interior": "tavern",
        "width": 8,
        "height": 7,
        "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}],
        "tags": [*BASE_TAGS, "이스탄불", "카디쿄이", "메제", "메이하네", "선술집", "해협테라스", "식당", "istanbul", "kadikoy", "meyhane", "meze", "tavern", "restaurant"],
        "stamps": [
            # Left terracotta-roofed kitchen house (x=0..4, y=0..7, 2 roof rows)
            *sloped_roof("gl_roof_terra", 0, 0, 4, 2),
            *wall_rows("gl_wall_sandstone", 0, 2, 7, 4, ground_row=True),
            # Right stepped rooftop pergola dining wing (x=4..8, y=1..7, 2 roof rows)
            deck("gl_deck_sand", 4, 1, 4, 2),
            *wall_rows("gl_wall_civic_white", 4, 3, 7, 4, ground_row=True),
            p("m092_prop_bosphorus_pergola_2x1", 5, 1),
            # Cozy tavern upper windows & copper/red canopies
            p("m092_win_cumba_bay_2x1", 1, 3),
            p("gl_win_casement_lit", 5, 4),
            p("gl_win_casement_lit", 6, 4),
            p("m092_awning_baklava_copper_2x1", 1, 5),
            p("gl_awning_red_2x1", 5, 5),
            p("gl_door_souq_2x1", 1, 6),
            p("gl_win_arched", 3, 6),
            p("gl_win_shop_2x1", 5, 6),
        ],
    })

    # 16. Byblos sandstone arched souq craft gallery (10x7)
    buildings.append({
        "id": "m092_byblos_stone_souq_gallery",
        "nameKo": "비블로스 사암 아치 수크 공예갤러리",
        "nameEn": "Byblos Sandstone Arched Souq Craft Gallery",
        "category": "commercial",
        "style": "levantine-souq",
        "interior": "gallery",
        "width": 10,
        "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 2, "h": 1},
            {"x": 7, "y": 6, "w": 2, "h": 1},
        ],
        "tags": [*BASE_TAGS, "country:lb", "비블로스", "레반트", "사암수크", "공예갤러리", "아치상가", "byblos", "levant", "souq", "craft-gallery", "commercial"],
        "stamps": [
            deck("gl_deck_sand", 0, 0, 10, 2),
            *wall_rows("gl_wall_sandstone", 0, 2, 7, 10, ground_row=True),
            # Central turquoise dome flanked by glass skylights on flat limestone roof
            p("gl_prop_skylight_2x1", 1, 0),
            p("gl_prop_dome_2x2", 4, 0),
            p("gl_prop_skylight_2x1", 7, 0),
            # Upper Levantine triple-arch gallery windows
            p("m092_win_levant_loggia_2x1", 1, 3),
            p("gl_win_mashrabiya", 4, 3),
            p("gl_win_mashrabiya", 5, 3),
            p("m092_win_levant_loggia_2x1", 7, 3),
            p("gl_awning_red_2x1", 1, 5),
            p("gl_awning_teal_2x1", 4, 5),
            p("gl_awning_red_2x1", 7, 5),
            p("gl_door_souq_2x1", 1, 6),
            p("gl_win_shop_2x1", 4, 6),
            p("gl_door_souq_2x1", 7, 6),
        ],
    })

    # 17. Ortakoy waterfront teal-roof pastry house (6x7)
    buildings.append({
        "id": "m092_ortakoy_waterfront_pastry_house",
        "nameKo": "오르타쿄이 해변 청록지붕 파스텔 제과점",
        "nameEn": "Ortakoy Waterfront Teal-Roof Pastry House",
        "category": "cafe",
        "style": "bosphorus-patisserie",
        "interior": "bakery",
        "width": 6,
        "height": 7,
        "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}],
        "tags": [*BASE_TAGS, "이스탄불", "오르타쿄이", "해변제과점", "디저트카페", "청록지붕", "istanbul", "ortakoy", "patisserie", "bakery", "waterfront", "cafe"],
        "stamps": [
            *sloped_roof("gl_roof_teal", 0, 0, 6, 2),
            *wall_rows("gl_wall_civic_white", 0, 2, 7, 6, ground_row=True),
            p("gl_win_arched", 1, 3),
            p("m092_win_cumba_bay_2x1", 2, 3),
            p("gl_win_arched", 4, 3),
            p("m092_awning_baklava_copper_2x1", 1, 5),
            p("gl_awning_teal_2x1", 3, 5),
            p("m092_door_iznik_portal_2x1", 1, 6),
            p("gl_win_shop_2x1", 3, 6),
        ],
    })

    # 18. Baku Caspian limestone & glass modern boutique (10x10)
    buildings.append({
        "id": "m092_baku_modern_caspian_boutique",
        "nameKo": "바쿠 카스피해 석조·유리 모던 부티크 상가",
        "nameEn": "Baku Caspian Limestone & Glass Modern Boutique",
        "category": "commercial",
        "style": "baku-modern-fusion",
        "interior": "boutique",
        "width": 10,
        "height": 10,
        "doorEvents": [{"x": 4, "y": 9, "w": 2, "h": 1}],
        "tags": [*BASE_TAGS, "country:az", "바쿠", "아제르바이잔", "카스피해", "모던부티크", "유리상가", "baku", "azerbaijan", "caspian", "modern-boutique", "commercial"],
        "stamps": [
            deck("gl_deck_steel", 0, 0, 10, 2),
            *wall_rows("gl_wall_glass_dubai", 0, 2, 6, 10, ground_row=False),
            *wall_rows("gl_wall_sandstone", 0, 6, 10, 10, ground_row=True),
            # Rooftop contemporary terrace pergola + signature Baku turquoise dome + solar
            p("m092_prop_bosphorus_pergola_2x1", 1, 0),
            p("gl_prop_dome_2x2", 4, 0),
            p("gl_prop_solar_2x1", 7, 0),
            # Upper glass curtain ribbon bays + sandstone Levantine podium gallery
            p("gl_win_ribbon", 1, 3),
            p("gl_win_ribbon", 4, 3),
            p("gl_win_ribbon", 5, 3),
            p("gl_win_ribbon", 8, 3),
            p("m092_win_levant_loggia_2x1", 1, 7),
            p("gl_sign_civic_2x1", 4, 7),
            p("m092_win_levant_loggia_2x1", 7, 7),
            p("gl_win_shop_2x1", 1, 9),
            p("gl_door_terminal_2x1", 4, 9),
            p("gl_win_shop_2x1", 7, 9),
        ],
    })

    # 19. Balat hillside stepped cumba row apartments (9x9)
    buildings.append({
        "id": "m092_balat_layered_cumba_apartments",
        "nameKo": "발라트 언덕 계단식 줌바 연립주택",
        "nameEn": "Balat Hillside Stepped Cumba Row Apartments",
        "category": "residential",
        "style": "istanbul-balat-row",
        "interior": "apartment",
        "width": 9,
        "height": 9,
        "doorEvents": [
            {"x": 2, "y": 8, "w": 1, "h": 1},
            {"x": 6, "y": 8, "w": 2, "h": 1},
        ],
        "tags": [*BASE_TAGS, "이스탄불", "발라트", "줌바", "계단식연립", "언덕주택", "istanbul", "balat", "cumba", "row-houses", "residential"],
        "stamps": [
            # Left taller Balat neoclassical townhouse (x=0..5, y=0..9, 2 roof rows)
            *sloped_roof("gl_roof_terra", 0, 0, 5, 2),
            *wall_rows("gl_wall_civic_white", 0, 2, 9, 5, ground_row=True),
            # Right stepped sandstone teal-roof neighbor (x=5..9, y=1..9, 2 roof rows)
            *sloped_roof("gl_roof_teal", 5, 1, 4, 2),
            *wall_rows("gl_wall_sandstone", 5, 3, 9, 4, ground_row=True),
            # Staggered Ottoman cumba bay windows & mashrabiya lattice
            p("m092_win_cumba_bay_2x1", 1, 3),
            p("gl_win_casement_lit", 3, 3),
            p("m092_win_cumba_bay_2x1", 6, 4),
            p("gl_win_casement", 1, 5),
            p("m092_win_cumba_bay_2x1", 2, 5),
            p("gl_win_mashrabiya", 6, 6),
            p("gl_win_mashrabiya", 7, 6),
            # Street-level doorways & neighborhood awnings
            p("gl_awning_red_2x1", 1, 7),
            p("m092_awning_baklava_copper_2x1", 6, 7),
            p("gl_win_arched", 1, 8),
            p("gl_door_apt_1x1", 2, 8),
            p("gl_win_arched", 3, 8),
            p("gl_door_souq_2x1", 6, 8),
        ],
    })

    # 20. Levantine arched tea house & lounge (6x6)
    buildings.append({
        "id": "m092_levant_courtyard_tea_pavilion",
        "nameKo": "레반트 석조 아치 찻집·테라스 라운지",
        "nameEn": "Levantine Arched Tea House & Terrace Lounge",
        "category": "cafe",
        "style": "levantine-teahouse",
        "interior": "teahouse",
        "width": 6,
        "height": 6,
        "doorEvents": [{"x": 2, "y": 5, "w": 2, "h": 1}],
        "tags": [*BASE_TAGS, "레반트", "이스탄불", "차이", "찻집", "테라스라운지", "아치카페", "levant", "istanbul", "teahouse", "cay", "lounge", "cafe"],
        "stamps": [
            deck("gl_deck_sand", 0, 0, 6, 2),
            *wall_rows("gl_wall_sandstone", 0, 2, 6, 6, ground_row=True),
            # Grounded rooftop pergola on sunlit sandstone terrace
            p("m092_prop_bosphorus_pergola_2x1", 2, 0),
            # Upper Levantine triple-arch gallery & centered copper cafe awning
            p("gl_win_arched", 1, 2),
            p("m092_win_levant_loggia_2x1", 2, 2),
            p("gl_win_arched", 4, 2),
            p("m092_awning_baklava_copper_2x1", 2, 4),
            p("gl_win_arched", 1, 5),
            p("m092_door_iznik_portal_2x1", 2, 5),
            p("gl_win_arched", 4, 5),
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
