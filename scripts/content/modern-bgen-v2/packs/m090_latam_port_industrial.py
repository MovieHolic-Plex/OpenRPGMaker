"""Pack `m090_latam_port_industrial` — 발파라이소·산토스·파나마 항만 창고·커피/설탕 가공공장·버스 터미널·정비소 20종 (Global Modern 2,000).

Generates 6 bespoke 16px Latin American port, agro-industrial & transit modular parts (`m090_*`) into:
  tiledata/modern-city/global2000/packs/m090_latam_port_industrial/parts/
and compiles 20 distinct Valparaíso, Santos, Panama, Callao & regional port warehouses,
coffee & cacao processing mills, sugar refineries, funicular ascensor stations,
rodoviária intercity bus terminals, ship chandleries, and truck/auto repair garages via
`build_modern_pack(...)` into:
  tiledata/modern-city/global2000/packs/m090_latam_port_industrial/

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

PACK_ID = "m090_latam_port_industrial"
PACK_CODE = "m090"
REGION = "latam"
PACK_TITLE = "발파라이소·산토스·파나마 항만 창고·커피/설탕 가공공장·버스 터미널·정비소 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


def assert_single_8conn(im: Image.Image, label: str) -> None:
    """Assert that opaque pixels of a bespoke part form a single 8-connected component."""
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
# 6 Bespoke Latin American Port, Agro-Mill & Transit Modular Parts (`m090_*`)
# ---------------------------------------------------------------------------

def make_m090_prop_ascensor_house_2x2() -> Image.Image:
    """32x32 Valparaíso hillside funicular/ascensor station gable cable-car housing."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    st_out = rc("steel", 0)
    st_dk = rc("steel", 1)
    st_md = rc("steel", 3)
    st_hi = rc("steel", 5)
    st_lt = rc("steel", 6)
    rd_out = rc("red", 0)
    rd_dk = rc("red", 1)
    rd_md = rc("red", 3)
    rd_hi = rc("red", 4)
    rd_lt = rc("red", 5)
    yl_dk = rc("yellow", 1)
    yl_md = rc("yellow", 3)
    yl_hi = rc("yellow", 4)
    yl_lt = rc("yellow", 5)
    tl_out = rc("teal", 0)
    tl_dk = rc("teal", 1)
    tl_md = rc("teal", 3)
    tl_hi = rc("teal", 4)
    wh_md = rc("white", 4)
    wh_hi = rc("white", 6)
    gl_dk = rc("glass", 1)
    gl_md = rc("glass", 3)
    gl_hi = rc("glass", 5)
    or_md = rc("orange", 3)
    cn_dk = rc("concrete", 1)
    cn_md = rc("concrete", 3)
    cn_hi = rc("concrete", 5)

    # 1. Ridge ventilator finial (y=1..4)
    _fill(im, 14, 1, 18, 4, rd_out)
    _fill(im, 15, 1, 17, 3, wh_hi)
    _set(im, 16, 2, st_md)

    # 2. Steep Valparaíso corrugated red-tin pitched gable roof (y=4..14)
    roof_spans = [
        (4, 12, 20),
        (5, 10, 22),
        (6, 8, 24),
        (7, 6, 26),
        (8, 5, 27),
        (9, 4, 28),
        (10, 3, 29),
        (11, 2, 30),
        (12, 1, 31),
        (13, 2, 30),
    ]
    for y, x0, x1 in roof_spans:
        _fill(im, x0, y, x1, y + 1, rd_out)
        for x in range(x0 + 1, x1 - 1):
            rib = (x % 2 == 0)
            if y >= 12:
                col = rd_md if rib else rd_dk
            elif x < 16:
                col = rd_lt if rib else rd_hi
            else:
                col = rd_md if rib else rd_dk
            _set(im, x, y, col)

    # Crisp white timber bargeboard gable triangle & cable-pulley medallion (y=6..13)
    for gy, half_w in ((6, 2), (7, 4), (8, 5), (9, 7), (10, 8), (11, 9), (12, 10)):
        lx = 16 - half_w
        rx = 16 + half_w - 1
        _set(im, lx, gy, wh_hi)
        _set(im, lx + 1, gy, wh_md)
        _set(im, rx, gy, wh_md)
        _set(im, rx - 1, gy, wh_hi)
        if gy >= 8:
            _fill(im, lx + 2, gy, rx - 1, gy + 1, tl_md if gy % 2 == 0 else tl_hi)
    # Round steel pulley wheel hub inside gable pediment
    _fill(im, 14, 8, 18, 12, st_out)
    _fill(im, 15, 9, 17, 11, st_lt)
    _set(im, 15, 9, yl_lt)

    # 3. Painted corrugated Valparaíso ochre-yellow & teal station cabin (y=13..26)
    _fill(im, 4, 13, 28, 26, st_out)
    _fill(im, 5, 13, 27, 14, wh_hi)
    # Upper ochre-yellow corrugated siding
    for y in range(14, 22):
        for x in range(5, 27):
            rib = (x % 2 == 0)
            if x < 18:
                col = yl_lt if rib else yl_hi
            else:
                col = yl_md if rib else yl_dk
            _set(im, x, y, col)
    # Lower port-teal dado wainscot
    for y in range(22, 26):
        for x in range(5, 27):
            col = tl_hi if (x < 18 and x % 2 == 0) else (tl_md if x < 18 else tl_dk)
            _set(im, x, y, col)
    # White corner timber trim & horizontal belt rail
    _fill(im, 5, 14, 6, 26, wh_hi)
    _fill(im, 26, 14, 27, 26, wh_md)
    _fill(im, 5, 21, 27, 22, wh_hi)

    # Three panoramic harbor-view funicular cabin windows
    for wx0, wx1 in ((7, 12), (14, 18), (20, 25)):
        _fill(im, wx0, 15, wx1, 21, tl_out)
        _fill(im, wx0 + 1, 16, wx1 - 1, 20, gl_md)
        _fill(im, wx0 + 1, 16, wx0 + 2, 18, gl_hi)
        _fill(im, wx0 + 1, 19, wx1 - 1, 20, or_md if wx0 == 14 else yl_lt)
        _fill(im, wx0, 20, wx1, 21, wh_hi)

    # 4. Grounded concrete pier plinth & recessed twin cable-sheave trough (y=26..32)
    _fill(im, 2, 26, 30, 32, st_out)
    _fill(im, 3, 26, 29, 27, cn_hi)
    _fill(im, 3, 27, 29, 31, cn_md)
    _fill(im, 3, 30, 29, 31, cn_dk)
    # Central cable guide slot with twin brass-rimmed haulage cables
    _fill(im, 11, 27, 21, 31, st_dk)
    _fill(im, 12, 28, 15, 31, st_md)
    _fill(im, 17, 28, 20, 31, st_md)
    _set(im, 13, 28, yl_hi)
    _set(im, 18, 28, yl_hi)
    _fill(im, 13, 29, 14, 31, st_lt)
    _fill(im, 18, 29, 19, 31, st_lt)
    _fill(im, 3, 31, 29, 32, gl_dk)
    return im


def make_m090_prop_coffee_cyclone_2x2() -> Image.Image:
    """32x32 Santos/Colombian coffee-roasting cyclonic roof hopper, duct & exhaust vent."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    st_out = rc("steel", 0)
    st_dk = rc("steel", 1)
    st_lo = rc("steel", 2)
    st_md = rc("steel", 3)
    st_hi = rc("steel", 5)
    st_lt = rc("steel", 6)
    cw_hi = rc("coolwhite", 5)
    or_out = rc("orange", 0)
    or_dk = rc("orange", 1)
    or_md = rc("orange", 3)
    or_hi = rc("orange", 4)
    or_lt = rc("orange", 5)
    cn_dk = rc("concrete", 1)
    cn_md = rc("concrete", 3)
    cn_hi = rc("concrete", 5)
    yl_hi = rc("yellow", 4)

    # 1. Grounded bolted steel & concrete rooftop skid frame (y=26..32)
    _fill(im, 2, 26, 30, 32, st_out)
    _fill(im, 3, 27, 29, 31, st_md)
    _fill(im, 3, 27, 29, 28, st_hi)
    _fill(im, 3, 30, 29, 31, cn_dk)
    for ax in (4, 11, 18, 25):
        _fill(im, ax, 28, ax + 3, 31, cn_md)
        _set(im, ax + 1, 28, cn_hi)

    # 2. Left side roaster exhaust blower housing with slatted louvers (x=3..14, y=14..26)
    _fill(im, 3, 14, 14, 26, st_out)
    _fill(im, 4, 15, 13, 25, st_md)
    _fill(im, 4, 15, 8, 25, st_hi)
    _fill(im, 4, 15, 13, 16, st_lt)
    # Copper-brass roaster heat band
    _fill(im, 4, 17, 13, 19, or_md)
    _fill(im, 4, 17, 8, 18, or_lt)
    # Louvered intake vents
    for ly in (20, 22, 24):
        _fill(im, 5, ly, 12, ly + 1, st_dk)
        _fill(im, 5, ly - 1, 11, ly, st_hi if ly > 20 else or_hi)

    # 3. Curved overhead steel intake duct bridging blower -> cyclone (x=6..18, y=8..15)
    _fill(im, 6, 9, 12, 15, st_out)
    _fill(im, 7, 10, 11, 15, st_hi)
    _fill(im, 7, 10, 9, 15, st_lt)
    _fill(im, 8, 8, 18, 13, st_out)
    _fill(im, 9, 9, 18, 12, st_hi)
    _fill(im, 9, 9, 17, 10, cw_hi)
    _fill(im, 9, 11, 18, 12, st_lo)
    # Duct flange ring
    _fill(im, 13, 8, 15, 13, or_dk)
    _fill(im, 13, 9, 14, 12, or_hi)

    # 4. Right side cyclonic chaff separator & conical hopper (x=15..29, y=2..26)
    # Top exhaust stack + rain cap (y=2..7)
    _fill(im, 19, 2, 26, 4, st_out)
    _fill(im, 20, 2, 25, 3, st_lt)
    _fill(im, 20, 4, 25, 8, st_out)
    _fill(im, 21, 4, 24, 8, st_hi)
    _fill(im, 21, 4, 22, 8, cw_hi)

    # Upper cylindrical cyclone chamber (x=16..29, y=7..16)
    _fill(im, 16, 7, 29, 16, st_out)
    for y in range(8, 16):
        for x in range(17, 28):
            if x < 19:
                col = cw_hi
            elif x < 21:
                col = st_lt
            elif x < 24:
                col = st_hi
            elif x < 26:
                col = st_md
            else:
                col = st_lo
            _set(im, x, y, col)
    # Industrial riveted copper-orange collar band
    _fill(im, 17, 11, 28, 13, or_md)
    _fill(im, 17, 11, 21, 12, or_lt)
    _fill(im, 25, 12, 28, 13, or_out)
    _set(im, 19, 12, yl_hi)
    _set(im, 23, 12, yl_hi)

    # Lower conical hopper tapering to discharge chute (y=16..26)
    cone_spans = [
        (16, 16, 29),
        (17, 17, 28),
        (18, 17, 28),
        (19, 18, 27),
        (20, 18, 27),
        (21, 19, 26),
        (22, 19, 26),
        (23, 20, 25),
        (24, 20, 25),
        (25, 20, 25),
    ]
    for y, x0, x1 in cone_spans:
        _fill(im, x0, y, x1, y + 1, st_out)
        for x in range(x0 + 1, x1 - 1):
            if x <= x0 + 2:
                col = st_lt
            elif x <= (x0 + x1) // 2:
                col = st_hi
            else:
                col = st_lo
            _set(im, x, y, col)

    # Twin steel tripod support legs bracing cyclone drum to skid (x=16..18 and x=27..29)
    _fill(im, 16, 16, 18, 27, st_out)
    _fill(im, 17, 16, 18, 26, st_hi)
    _fill(im, 27, 16, 29, 27, st_out)
    _fill(im, 27, 16, 28, 26, st_md)
    # Cross brace between legs
    _fill(im, 17, 22, 28, 24, st_out)
    _fill(im, 18, 22, 27, 23, st_md)
    return im


def make_m090_door_crane_roller_2x1() -> Image.Image:
    """32x16 Corrugated port crane-bay roller gate with overhead yellow hoist beam."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("steel", 0)
    st_dk = rc("steel", 1)
    st_lo = rc("steel", 2)
    st_md = rc("steel", 3)
    st_hi = rc("steel", 5)
    st_lt = rc("steel", 6)
    yl_dk = rc("yellow", 1)
    yl_md = rc("yellow", 3)
    yl_hi = rc("yellow", 4)
    yl_lt = rc("yellow", 5)
    as_dk = rc("asphalt", 0)
    as_md = rc("asphalt", 1)
    wd_md = rc("wood", 3)
    wd_hi = rc("wood", 5)
    cd_hi = rc("cedar", 4)
    cn_dk = rc("concrete", 2)
    cn_md = rc("concrete", 4)
    cn_hi = rc("concrete", 6)

    # 1. Overhead maritime crane hoist I-beam rail (y=0..3)
    _fill(im, 0, 0, 32, 3, st_out)
    _fill(im, 1, 1, 31, 2, yl_hi)
    _fill(im, 1, 1, 12, 2, yl_lt)
    _fill(im, 24, 1, 31, 2, yl_md)
    # Central steel hoist trolley & hook collar
    _fill(im, 13, 0, 19, 4, st_out)
    _fill(im, 14, 1, 18, 3, st_hi)
    _set(im, 15, 1, yl_lt)
    _set(im, 16, 2, st_lt)

    # 2. Concrete & steel gate frame surround (x=1..31, y=3..16)
    _fill(im, 1, 3, 31, 16, st_out)
    # Left & right structural concrete jambs
    _fill(im, 2, 3, 4, 14, cn_hi)
    _fill(im, 28, 3, 30, 14, cn_md)
    # Yellow/dark safety hazard bumper bollards flanking gate bottom
    for bx in (2, 28):
        for by in range(9, 14):
            _set(im, bx, by, yl_hi if by % 2 == 1 else st_dk)
            _set(im, bx + 1, by, yl_dk if by % 2 == 0 else yl_lt)

    # 3. Partially raised galvanized corrugated steel roller shutter (x=4..28, y=3..9)
    for y in range(3, 9):
        col = st_hi if y % 2 == 1 else st_md
        _fill(im, 4, y, 28, y + 1, col)
        _fill(im, 4, y, 10, y + 1, st_lt if y % 2 == 1 else st_hi)
        _fill(im, 22, y, 28, y + 1, st_md if y % 2 == 1 else st_lo)
    # Heavy shutter bottom safety bar
    _fill(im, 4, 8, 28, 9, st_out)
    _fill(im, 12, 8, 20, 9, yl_hi)

    # 4. Shadowed cargo bay interior with stacked export crates (x=4..28, y=9..14)
    _fill(im, 4, 9, 28, 14, as_dk)
    _fill(im, 5, 10, 27, 14, as_md)
    # Cargo crates visible inside bay
    _fill(im, 6, 11, 12, 14, wd_md)
    _fill(im, 7, 11, 11, 12, cd_hi)
    _fill(im, 20, 10, 26, 14, wd_md)
    _fill(im, 21, 10, 25, 12, wd_hi)
    _set(im, 22, 12, cd_hi)

    # 5. Flush concrete loading apron sill (y=14..16)
    _fill(im, 1, 14, 31, 16, st_out)
    _fill(im, 2, 14, 30, 15, cn_hi)
    _fill(im, 2, 15, 30, 16, cn_md)
    for sx in (6, 15, 24):
        _set(im, sx, 15, cn_dk)
    return im


def make_m090_awning_rodoviaria_3x1() -> Image.Image:
    """48x16 Brazilian/LatAm Rodoviária bus terminal cantilevered concrete & teal canopy."""
    im = Image.new("RGBA", (48, 16), TRANSPARENT)
    st_out = rc("steel", 0)
    st_dk = rc("steel", 1)
    st_md = rc("steel", 3)
    cn_dk = rc("concrete", 1)
    cn_md = rc("concrete", 3)
    cn_hi = rc("concrete", 5)
    wh_hi = rc("white", 5)
    wh_top = rc("white", 6)
    tl_out = rc("teal", 0)
    tl_dk = rc("teal", 1)
    tl_md = rc("teal", 3)
    tl_hi = rc("teal", 4)
    bl_md = rc("blue", 3)
    bl_hi = rc("blue", 4)
    yl_md = rc("yellow", 3)
    yl_hi = rc("yellow", 5)

    # 1. Rear concrete anchor beam & steel tie-rods (y=1..4)
    _fill(im, 1, 1, 47, 4, st_out)
    _fill(im, 2, 2, 46, 4, cn_md)
    _fill(im, 2, 2, 46, 3, cn_hi)

    # 2. Cantilevered modernist concrete & ribbed transit canopy slab (y=4..12)
    _fill(im, 0, 4, 48, 13, tl_out)
    # Crisp white concrete upper deck fascia (y=4..6)
    _fill(im, 1, 4, 47, 6, wh_top)
    _fill(im, 1, 5, 47, 6, wh_hi)
    # Vivid teal & cobalt-blue transit canopy roof band (y=6..10)
    for y in range(6, 10):
        for x in range(1, 47):
            stripe = ((x - 1) // 5) % 2 == 0
            if y == 6:
                col = tl_hi if stripe else bl_hi
            elif y < 9:
                col = tl_md if stripe else bl_md
            else:
                col = tl_dk if stripe else st_md
            _set(im, x, y, col)

    # 5 bold modernist concrete cantilevered ribs dividing bus boarding bays
    for rx in (3, 13, 23, 33, 43):
        _fill(im, rx, 3, rx + 2, 13, wh_top)
        _fill(im, rx + 1, 4, rx + 2, 13, cn_hi)

    # 3. Illuminated golden route-board / platform bay fascia strip (y=10..12)
    _fill(im, 2, 10, 46, 12, st_out)
    for bx in (6, 16, 26, 36):
        _fill(im, bx, 10, bx + 6, 12, yl_hi)
        _fill(im, bx + 1, 11, bx + 5, 12, yl_md)

    # 4. Shadowed underside soffit & tapered concrete bracket corbels (y=12..15)
    _fill(im, 2, 12, 46, 14, cn_dk)
    for rx in (3, 13, 23, 33, 43):
        _fill(im, rx, 12, rx + 2, 15, st_dk)
        _set(im, rx, 13, cn_md)
        _set(im, rx, 14, cn_dk)
    return im


def make_m090_prop_sugar_stack_1x2() -> Image.Image:
    """16x32 Sugar-mill / ingenio tapered red-brick industrial smokestack with iron bands."""
    im = Image.new("RGBA", (16, 32), TRANSPARENT)
    bk_out = rc("brick", 0)
    bk_dk = rc("brick", 1)
    bk_lo = rc("brick", 2)
    bk_md = rc("brick", 3)
    bk_hi = rc("brick", 4)
    bk_lt = rc("brick", 5)
    cr_md = rc("cream", 3)
    cr_hi = rc("cream", 5)
    st_out = rc("steel", 0)
    st_dk = rc("steel", 1)
    st_md = rc("steel", 3)
    st_hi = rc("steel", 5)
    sn_md = rc("stone", 3)
    sn_hi = rc("stone", 5)
    as_dk = rc("asphalt", 0)
    as_md = rc("asphalt", 2)

    # 1. Open soot-tinted flue rim (y=1..3)
    _fill(im, 4, 1, 12, 3, bk_out)
    _fill(im, 5, 1, 11, 2, as_dk)
    _fill(im, 6, 1, 10, 2, as_md)

    # 2. Corbelled brick & cream-stone crown ring (y=2..6)
    _fill(im, 3, 2, 13, 5, bk_out)
    _fill(im, 4, 3, 12, 4, cr_hi)
    _fill(im, 9, 3, 12, 4, cr_md)
    _fill(im, 4, 4, 12, 5, bk_hi)
    _fill(im, 9, 4, 12, 5, bk_dk)

    # 3. Tapered red-brick shaft with staggered coursing & iron tension bands (y=5..24)
    for y in range(5, 24):
        if y < 11:
            x0, x1 = 5, 11
        elif y < 18:
            x0, x1 = 4, 12
        else:
            x0, x1 = 3, 13
        _fill(im, x0, y, x1, y + 1, bk_out)
        for x in range(x0 + 1, x1 - 1):
            brick_var = ((x + y) % 3 == 0)
            rel = x - x0
            span = max(1, (x1 - x0) - 2)
            frac = (rel - 1) / span
            if frac < 0.35:
                col = bk_lt if brick_var else bk_hi
            elif frac < 0.7:
                col = bk_hi if brick_var else bk_md
            else:
                col = bk_lo if brick_var else bk_dk
            _set(im, x, y, col)

    # Three wrought-iron reinforcement tension rings
    for ry, rx0, rx1 in ((9, 5, 11), (15, 4, 12), (21, 3, 13)):
        _fill(im, rx0, ry, rx1, ry + 1, st_out)
        _fill(im, rx0 + 1, ry, rx0 + 3, ry + 1, st_hi)
        _fill(im, rx0 + 3, ry, rx1 - 1, ry + 1, st_md)

    # 4. Grounded square brick pedestal base with stone cap & soot hatch (y=23..32)
    _fill(im, 2, 23, 14, 25, bk_out)
    _fill(im, 3, 23, 13, 24, sn_hi)
    _fill(im, 9, 23, 13, 24, sn_md)
    _fill(im, 2, 25, 14, 32, bk_out)
    for y in range(25, 31):
        for x in range(3, 13):
            col = bk_lt if x < 6 else (bk_md if x < 10 else bk_dk)
            if (x + y) % 4 == 0:
                col = bk_hi if x < 9 else bk_lo
            _set(im, x, y, col)
    # Cast-iron soot cleanout hatch door
    _fill(im, 6, 27, 10, 31, st_out)
    _fill(im, 7, 28, 9, 30, st_dk)
    _set(im, 7, 28, st_md)
    # Grounded stone base plinth flush at y=31
    _fill(im, 2, 31, 14, 32, sn_md)
    _fill(im, 3, 31, 9, 32, sn_hi)
    return im


def make_m090_prop_customs_cupola_2x1() -> Image.Image:
    """32x16 Panama/Callao/Valparaíso maritime customs house verdigris harbor watch-cupola."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    tl_out = rc("teal", 0)
    tl_dk = rc("teal", 1)
    tl_lo = rc("teal", 2)
    tl_md = rc("teal", 3)
    tl_hi = rc("teal", 4)
    tl_lt = rc("teal", 5)
    st_out = rc("stone", 0)
    st_lo = rc("stone", 2)
    st_md = rc("stone", 4)
    cr_md = rc("cream", 4)
    cr_hi = rc("cream", 6)
    wh_top = rc("white", 6)
    gl_dk = rc("glass", 1)
    gl_md = rc("glass", 3)
    gl_hi = rc("glass", 5)
    yl_md = rc("yellow", 3)
    yl_hi = rc("yellow", 5)

    # 1. Brass harbor weathervane finial (y=0..2)
    _fill(im, 15, 0, 17, 2, st_out)
    _set(im, 15, 0, yl_hi)
    _set(im, 16, 1, yl_md)

    # 2. Hipped verdigris-teal standing-seam cupola roof (y=2..7)
    roof_spans = [
        (2, 10, 22),
        (3, 8, 24),
        (4, 6, 26),
        (5, 4, 28),
        (6, 3, 29),
    ]
    for y, x0, x1 in roof_spans:
        _fill(im, x0, y, x1, y + 1, tl_out)
        for x in range(x0 + 1, x1 - 1):
            seam = ((x - 16) % 3 == 0)
            if x < 15:
                col = tl_lt if seam else tl_hi
            elif x < 21:
                col = tl_hi if seam else tl_md
            else:
                col = tl_lo if seam else tl_dk
            _set(im, x, y, col)

    # 3. Cream colonial cornice band (y=7..8)
    _fill(im, 4, 7, 28, 8, st_out)
    _fill(im, 5, 7, 27, 8, wh_top)
    _fill(im, 20, 7, 27, 8, cr_md)

    # 4. Glazed harbor observation lantern gallery (x=5..27, y=8..13)
    _fill(im, 5, 8, 27, 13, st_out)
    _fill(im, 6, 8, 26, 13, cr_hi)
    # 3 panoramic lookout glass bays (center bay warmly lit)
    for bx0, bx1, lit in ((8, 12, False), (14, 18, True), (20, 24, False)):
        _fill(im, bx0, 9, bx1, 13, gl_dk)
        _fill(im, bx0 + 1, 9, bx1 - 1, 12, yl_hi if lit else gl_md)
        _set(im, bx0 + 1, 9, wh_top if lit else gl_hi)
    # Crisp vertical colonial pilasters
    for px in (6, 12, 18, 24):
        _fill(im, px, 8, px + 2, 13, wh_top if px < 16 else cr_hi)
        _fill(im, px + 1, 8, px + 2, 13, cr_md)

    # 5. Grounded stone balustrade plinth flush at bottom (y=13..16)
    _fill(im, 3, 13, 29, 16, st_out)
    _fill(im, 4, 13, 28, 14, wh_top)
    _fill(im, 4, 14, 28, 15, cr_hi)
    _fill(im, 4, 15, 28, 16, st_md)
    for rx in (7, 13, 19, 25):
        _set(im, rx, 14, st_lo)
    return im


def build_bespoke_parts() -> list[Path]:
    creators = {
        "m090_prop_ascensor_house_2x2": make_m090_prop_ascensor_house_2x2,
        "m090_prop_coffee_cyclone_2x2": make_m090_prop_coffee_cyclone_2x2,
        "m090_door_crane_roller_2x1": make_m090_door_crane_roller_2x1,
        "m090_awning_rodoviaria_3x1": make_m090_awning_rodoviaria_3x1,
        "m090_prop_sugar_stack_1x2": make_m090_prop_sugar_stack_1x2,
        "m090_prop_customs_cupola_2x1": make_m090_prop_customs_cupola_2x1,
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
# 20 Distinct Valparaíso, Santos, Panama & Callao Port, Agro-Mill,
# Funicular, Rodoviária Bus Terminal & Repair Garage Buildings
# ---------------------------------------------------------------------------

def build_specs() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Valparaíso blue-tin port cargo warehouse (12x8)
    buildings.append({
        "id": "m090_valparaiso_port_warehouse",
        "nameKo": "발파라이소 항만 청색 함석 화물창고",
        "nameEn": "Valparaiso Blue-Tin Port Cargo Warehouse",
        "category": "industrial",
        "style": "latam-port-warehouse",
        "interior": "warehouse",
        "width": 12,
        "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 5, "y": 7, "w": 2, "h": 1},
            {"x": 9, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["발파라이소", "항만창고", "화물창고", "함석지붕", "부두창고", "valparaiso", "port-warehouse", "cargo-shed", "corrugated-tin", "industrial"],
        "stamps": [
            # Main corrugated blue-tin freight hall (x=0..8, y=0..8)
            *sloped_roof("la_roof_tin_blue", 0, 0, 8, 3),
            *wall_rows("la_wall_teal", 0, 3, 6, 8, ground_row=False),
            *wall_rows("gl_wall_industrial", 0, 6, 8, 8, ground_row=True),
            # Attached yellow harbor dispatch office wing (x=8..12, y=1..8)
            deck("la_deck_conc", 8, 1, 4, 2),
            *wall_rows("la_wall_yellow", 8, 3, 8, 4, ground_row=True),
            # Grounded harbor watch cupola & water tank on solid office deck
            p("m090_prop_customs_cupola_2x1", 9, 1),
            p("la_prop_tinaco_1x1", 8, 2),
            # Clerestory warehouse factory windows & office casements
            p("gl_win_factory_2x1", 1, 4),
            p("gl_win_factory_2x1", 5, 4),
            p("la_win_casement_lit", 9, 4),
            p("la_win_casement", 10, 4),
            p("la_awning_teal_2x1", 9, 6),
            # Dual crane roller gates + dispatch office door
            p("m090_door_crane_roller_2x1", 1, 7),
            p("m090_door_crane_roller_2x1", 5, 7),
            p("la_door_glass_2x1", 9, 7),
        ],
    })

    # 2. Santos coffee roasting & export mill (14x10)
    buildings.append({
        "id": "m090_santos_coffee_export_mill",
        "nameKo": "산토스 커피 정선·로스팅 수출공장",
        "nameEn": "Santos Coffee Roasting & Export Mill",
        "category": "industrial",
        "style": "latam-coffee-mill",
        "interior": "factory",
        "width": 14,
        "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 6, "y": 9, "w": 2, "h": 1},
            {"x": 11, "y": 9, "w": 2, "h": 1},
        ],
        "tags": ["산토스", "커피공장", "커피로스팅", "수출공장", "브라질", "가공공장", "santos", "coffee-mill", "coffee-roastery", "export-plant", "brazil", "industrial"],
        "stamps": [
            # Tall central brick roasting tower (x=4..10, y=0..10)
            deck("la_deck_conc", 4, 0, 6, 3),
            *wall_rows("la_wall_brick", 4, 3, 10, 6, ground_row=True),
            # Flanking red-tin sorting & bagging halls (x=0..4 and x=10..14, y=2..10)
            *sloped_roof("la_roof_tin_red", 0, 2, 4, 2),
            *wall_rows("la_wall_brick", 0, 4, 10, 4, ground_row=True),
            *sloped_roof("la_roof_tin_red", 10, 2, 4, 2),
            *wall_rows("la_wall_yellow", 10, 4, 10, 4, ground_row=True),
            # Grounded coffee cyclone hopper & brick exhaust stack on solid central deck
            p("m090_prop_coffee_cyclone_2x2", 5, 0),
            p("m090_prop_sugar_stack_1x2", 8, 0),
            # Industrial clerestory & colonial mill windows
            p("gl_win_factory_2x1", 5, 4),
            p("gl_win_factory_2x1", 7, 4),
            p("la_win_arched", 1, 5),
            p("la_win_arched", 2, 5),
            p("la_win_casement_lit", 11, 5),
            p("la_win_casement_lit", 12, 5),
            p("gl_win_factory_2x1", 5, 6),
            p("gl_win_factory_2x1", 7, 6),
            p("gl_sign_civic_2x1", 6, 8),
            p("la_awning_orange_2x1", 11, 8),
            # Ground-floor loading bays & export office entrance
            p("m090_door_crane_roller_2x1", 1, 9),
            p("gl_door_loading_2x1", 6, 9),
            p("la_door_colonial_2x1", 11, 9),
        ],
    })

    # 3. Panama Canal maritime customs & port control house (13x9)
    buildings.append({
        "id": "m090_panama_canal_customs_house",
        "nameKo": "파나마 운하 세관·항만통제청사",
        "nameEn": "Panama Canal Maritime Customs & Port Control House",
        "category": "civic",
        "style": "latam-canal-customs",
        "interior": "customs_office",
        "width": 13,
        "height": 9,
        "doorEvents": [
            {"x": 1, "y": 8, "w": 2, "h": 1},
            {"x": 5, "y": 8, "w": 2, "h": 1},
            {"x": 10, "y": 8, "w": 2, "h": 1},
        ],
        "tags": ["파나마", "파나마운하", "세관", "항만청사", "통제소", "panama", "panama-canal", "customs-house", "aduana", "port-authority", "civic"],
        "stamps": [
            # Central neoclassical canal control block (x=4..9, y=0..9)
            deck("la_deck_terra", 4, 0, 5, 2),
            *wall_rows("la_wall_modern", 4, 2, 9, 5, ground_row=True),
            # Symmetrical terracotta-roofed customs wings (x=0..4 and x=9..13, y=2..9)
            *sloped_roof("la_roof_terra", 0, 2, 4, 2),
            *wall_rows("la_wall_yellow", 0, 4, 9, 4, ground_row=True),
            *sloped_roof("la_roof_terra", 9, 2, 4, 2),
            *wall_rows("la_wall_yellow", 9, 4, 9, 4, ground_row=True),
            # Grounded maritime watch-cupola & comms dish on solid central deck
            p("m090_prop_customs_cupola_2x1", 5, 0),
            p("la_prop_sat_dish", 7, 1),
            # Arched colonial & tropical brise-soleil windows
            p("la_win_arched", 5, 3),
            p("la_win_arched", 6, 3),
            p("la_win_arched", 7, 3),
            p("la_win_brise", 1, 5),
            p("la_win_brise", 2, 5),
            p("la_win_brise", 10, 5),
            p("la_win_brise", 11, 5),
            p("la_win_colonial_balc", 5, 5),
            p("la_win_colonial_balc", 7, 5),
            p("gl_sign_civic_2x1", 5, 7),
            p("la_awning_teal_2x1", 1, 7),
            p("la_awning_teal_2x1", 10, 7),
            # Ceremonial customs portals
            p("la_door_colonial_2x1", 1, 8),
            p("gl_door_civic_2x1", 5, 8),
            p("la_door_colonial_2x1", 10, 8),
        ],
    })

    # 4. Callao port seafood cold-storage depot (11x8)
    buildings.append({
        "id": "m090_callao_cold_storage_depot",
        "nameKo": "카야오 항구 수산물 냉동·보세창고",
        "nameEn": "Callao Port Seafood Cold-Storage Depot",
        "category": "industrial",
        "style": "latam-cold-storage",
        "interior": "cold_storage",
        "width": 11,
        "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 5, "y": 7, "w": 2, "h": 1},
            {"x": 8, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["카야오", "냉동창고", "보세창고", "수산물", "항만물류", "페루", "callao", "cold-storage", "refrigerated-depot", "peru", "port", "industrial"],
        "stamps": [
            # Heavy insulated cold-storage block (x=0..7, y=0..8)
            deck("gl_deck_steel", 0, 0, 7, 3),
            *wall_rows("gl_wall_industrial", 0, 3, 8, 7, ground_row=True),
            # Coastal yellow logistics dispatch wing (x=7..11, y=2..8)
            deck("la_deck_conc", 7, 2, 4, 2),
            *wall_rows("la_wall_yellow", 7, 4, 8, 4, ground_row=True),
            # Grounded refrigeration cooling tower & twin chiller HVACs on solid steel deck
            p("gl_prop_cooling_tower_2x2", 1, 0),
            p("la_prop_hvac", 4, 1),
            p("la_prop_hvac", 5, 1),
            p("la_prop_tinaco_1x1", 9, 2),
            # High insulated clerestory & dispatch windows
            p("gl_win_factory_2x1", 1, 4),
            p("gl_win_factory_2x1", 4, 4),
            p("la_win_casement_lit", 8, 5),
            p("la_win_casement", 9, 5),
            p("gl_awning_blue_2x1", 8, 6),
            # Refrigerated loading bays + dispatch entrance
            p("gl_door_loading_2x1", 1, 7),
            p("m090_door_crane_roller_2x1", 5, 7),
            p("la_door_glass_2x1", 8, 7),
        ],
    })

    # 5. Valparaíso hillside ascensor funicular station (8x9)
    buildings.append({
        "id": "m090_valparaiso_ascensor_station",
        "nameKo": "발파라이소 언덕 아센소르 푸니쿨라 정류장",
        "nameEn": "Valparaiso Hillside Ascensor Funicular Station",
        "category": "transit",
        "style": "latam-valparaiso-ascensor",
        "interior": "station",
        "width": 8,
        "height": 9,
        "doorEvents": [
            {"x": 1, "y": 8, "w": 2, "h": 1},
            {"x": 6, "y": 8, "w": 1, "h": 1},
        ],
        "tags": ["발파라이소", "아센소르", "푸니쿨라", "케이블카", "언덕정류장", "칠레", "valparaiso", "ascensor", "funicular", "cable-car", "station", "chile", "transit"],
        "stamps": [
            # Tall cable-engine upper shaft (x=0..5, y=0..9)
            deck("la_deck_conc", 0, 0, 5, 2),
            *wall_rows("la_wall_teal", 0, 2, 6, 5, ground_row=False),
            *wall_rows("la_wall_brick", 0, 6, 9, 5, ground_row=True),
            # Stepped hillside ticket vestibule wing (x=5..8, y=3..9)
            *sloped_roof("la_roof_tin_red", 5, 3, 3, 2),
            *wall_rows("la_wall_yellow", 5, 5, 9, 3, ground_row=True),
            # Iconic Valparaíso funicular gable house grounded on top deck
            p("m090_prop_ascensor_house_2x2", 1, 0),
            p("la_prop_antenna", 3, 1),
            # Hillside lookout windows & bright ticket awning
            p("la_win_colonial_balc", 1, 3),
            p("la_win_colonial_balc", 3, 3),
            p("la_win_arched", 1, 5),
            p("la_win_arched", 3, 5),
            p("la_win_casement_lit", 6, 6),
            p("la_awning_orange_2x1", 1, 7),
            # Main funicular boarding portal + side ticket doorway
            p("la_door_colonial_2x1", 1, 8),
            p("la_door_house_1x1", 6, 8),
        ],
    })

    # 6. Santos intercity Rodoviária bus terminal (14x8)
    buildings.append({
        "id": "m090_santos_rodoviaria_bus_terminal",
        "nameKo": "산토스 시외 호도비아리아 버스터미널",
        "nameEn": "Santos Intercity Rodoviaria Bus Terminal",
        "category": "transit",
        "style": "latam-rodoviaria-modern",
        "interior": "bus_terminal",
        "width": 14,
        "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 6, "y": 7, "w": 2, "h": 1},
            {"x": 11, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["산토스", "버스터미널", "호도비아리아", "시외버스", "브라질", "교통", "santos", "rodoviaria", "bus-terminal", "intercity-bus", "brazil", "transit"],
        "stamps": [
            # Tall central modernist concourse hall (x=4..10, y=0..8)
            deck("la_deck_modern", 4, 0, 6, 2),
            *wall_rows("la_wall_glass", 4, 2, 5, 6, ground_row=False),
            *wall_rows("la_wall_modern", 4, 5, 8, 6, ground_row=True),
            # Flanking ticket & baggage concourse wings (x=0..4 and x=10..14, y=1..8)
            deck("la_deck_conc", 0, 1, 4, 2),
            *wall_rows("la_wall_yellow", 0, 3, 8, 4, ground_row=True),
            deck("la_deck_conc", 10, 1, 4, 2),
            *wall_rows("la_wall_teal", 10, 3, 8, 4, ground_row=True),
            # Grounded concourse skylights & solar collector on solid decks
            p("gl_prop_skylight_2x1", 6, 0),
            p("la_prop_solar_2x1", 1, 1),
            p("la_prop_hvac", 11, 1),
            p("la_prop_hvac", 12, 1),
            # Brise-soleil sunscreens & concourse ribbons
            p("la_win_brise", 1, 4),
            p("la_win_brise", 2, 4),
            p("la_win_brise", 11, 4),
            p("la_win_brise", 12, 4),
            p("gl_sign_civic_2x1", 6, 5),
            # Twin signature Rodoviária cantilevered bus-bay canopies (3x1)
            p("m090_awning_rodoviaria_3x1", 1, 6),
            p("m090_awning_rodoviaria_3x1", 5, 6),
            p("m090_awning_rodoviaria_3x1", 10, 6),
            # Triple terminal passenger boarding doors
            p("gl_door_terminal_2x1", 1, 7),
            p("gl_door_terminal_2x1", 6, 7),
            p("gl_door_terminal_2x1", 11, 7),
        ],
    })

    # 7. Caribbean-Brazilian brick sugar ingenio refinery (13x10)
    buildings.append({
        "id": "m090_colonial_sugar_ingenio_mill",
        "nameKo": "브라질·카리브 적벽돌 설탕 인헤니오 제당공장",
        "nameEn": "Brazilian-Caribbean Brick Sugar Ingenio Refinery",
        "category": "industrial",
        "style": "latam-sugar-ingenio",
        "interior": "sugar_mill",
        "width": 13,
        "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 5, "y": 9, "w": 2, "h": 1},
            {"x": 10, "y": 9, "w": 2, "h": 1},
        ],
        "tags": ["설탕공장", "제당소", "인헤니오", "사탕수수", "벽돌굴뚝", "가공공장", "sugar-mill", "ingenio", "sugar-refinery", "smokestack", "industrial"],
        "stamps": [
            # Tall brick boiler house with twin smokestacks (x=0..5, y=0..10)
            deck("la_deck_conc", 0, 0, 5, 3),
            *wall_rows("la_wall_brick", 0, 3, 10, 5, ground_row=True),
            # Long terracotta-roofed cane-crushing mill wing (x=5..13, y=2..10)
            *sloped_roof("la_roof_terra", 5, 2, 8, 3),
            *wall_rows("la_wall_brick", 5, 5, 10, 8, ground_row=True),
            # Twin sugar-mill brick smokestacks grounded solidly on boiler deck
            p("m090_prop_sugar_stack_1x2", 1, 0),
            p("m090_prop_sugar_stack_1x2", 3, 0),
            p("la_prop_tinaco_1x1", 2, 2),
            # Arched masonry boiler windows & wide factory clerestory
            p("la_win_arched", 1, 4),
            p("la_win_arched", 3, 4),
            p("gl_win_factory_2x1", 6, 6),
            p("gl_win_factory_2x1", 9, 6),
            p("la_win_arched", 1, 6),
            p("la_win_arched", 3, 6),
            p("la_awning_red_2x1", 10, 8),
            # Crane roller cane-intake gate + loading bay + colonial mill portal
            p("m090_door_crane_roller_2x1", 1, 9),
            p("gl_door_loading_2x1", 5, 9),
            p("la_door_colonial_2x1", 10, 9),
        ],
    })

    # 8. Ecuadorian cacao drying & processing plant (11x7)
    buildings.append({
        "id": "m090_cacao_drying_processing_plant",
        "nameKo": "과야킬 카카오 건조·선별 가공공장",
        "nameEn": "Guayaquil Cacao Drying & Processing Plant",
        "category": "industrial",
        "style": "latam-agro-mill",
        "interior": "factory",
        "width": 11,
        "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 2, "h": 1},
            {"x": 7, "y": 6, "w": 2, "h": 1},
        ],
        "tags": ["카카오공장", "초콜릿원료", "건조가공", "과야킬", "농산물공장", "cacao-mill", "cocoa-plant", "guayaquil", "agro-industrial", "factory"],
        "stamps": [
            # Left roaster & cyclone brick block (x=0..5, y=0..7)
            deck("la_deck_conc", 0, 0, 5, 2),
            *wall_rows("la_wall_brick", 0, 2, 7, 5, ground_row=True),
            # Right corrugated red-tin cacao drying shed (x=5..11, y=1..7)
            *sloped_roof("la_roof_tin_red", 5, 1, 6, 2),
            *wall_rows("la_wall_yellow", 5, 3, 7, 6, ground_row=True),
            # Grounded cyclonic roaster hopper on solid left deck
            p("m090_prop_coffee_cyclone_2x2", 1, 0),
            p("la_prop_hvac", 3, 1),
            # Factory daylighting windows & tropical awning
            p("gl_win_factory_2x1", 1, 3),
            p("gl_win_factory_2x1", 6, 4),
            p("la_win_casement_lit", 9, 4),
            p("la_awning_orange_2x1", 7, 5),
            # Loading bay + shuttered bagging entrance
            p("gl_door_loading_2x1", 1, 6),
            p("la_door_shutter_2x1", 7, 6),
        ],
    })

    # 9. Balboa maritime ship chandlery & rope supply (8x7)
    buildings.append({
        "id": "m090_panama_maritime_chandlery",
        "nameKo": "파나마 발보아 선박용품·밧줄 보급상",
        "nameEn": "Panama Balboa Ship Chandlery & Marine Supply",
        "category": "commercial",
        "style": "latam-port-shop",
        "interior": "shop",
        "width": 8,
        "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 2, "h": 1},
            {"x": 5, "y": 6, "w": 2, "h": 1},
        ],
        "tags": ["발보아", "선박용품", "항만보급상", "해양상점", "파나마", "chandlery", "marine-supply", "balboa", "panama", "harbor-shop"],
        "stamps": [
            *sloped_roof("la_roof_tin_blue", 0, 0, 8, 2),
            *wall_rows("la_wall_teal", 0, 2, 5, 8, ground_row=False),
            *wall_rows("la_wall_modern", 0, 5, 7, 8, ground_row=True),
            p("la_win_colonial_balc", 1, 3),
            p("la_win_colonial_balc", 3, 3),
            p("la_win_colonial_balc", 5, 3),
            p("la_sign_vert_1x2", 6, 3),
            p("la_awning_teal_2x1", 5, 5),
            p("m090_door_crane_roller_2x1", 1, 6),
            p("la_door_glass_2x1", 5, 6),
        ],
    })

    # 10. Pan-American Highway heavy truck diesel garage (10x7)
    buildings.append({
        "id": "m090_heavy_truck_diesel_garage",
        "nameKo": "판아메리칸 고속도로 대형트럭 디젤정비소",
        "nameEn": "Pan-American Highway Heavy Truck Diesel Garage",
        "category": "service",
        "style": "latam-truck-garage",
        "interior": "garage",
        "width": 10,
        "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 2, "h": 1},
            {"x": 4, "y": 6, "w": 2, "h": 1},
            {"x": 7, "y": 6, "w": 2, "h": 1},
        ],
        "tags": ["트럭정비소", "디젤정비", "대형차정비", "화물차", "정비공장", "truck-garage", "diesel-repair", "auto-service", "workshop"],
        "stamps": [
            # Double-bay heavy industrial repair hall (x=0..7, y=0..7)
            deck("gl_deck_steel", 0, 0, 7, 2),
            *wall_rows("gl_wall_industrial", 0, 2, 7, 7, ground_row=True),
            # Side parts counter & driver lounge (x=7..10, y=1..7)
            deck("la_deck_conc", 7, 1, 3, 2),
            *wall_rows("la_wall_yellow", 7, 3, 7, 3, ground_row=True),
            # Grounded skylights, rooftop water tank & antenna
            p("gl_prop_skylight_2x1", 2, 0),
            p("la_prop_hvac", 5, 0),
            p("la_prop_tinaco_1x1", 8, 1),
            # High service bay clerestory & counter window
            p("gl_win_factory_2x1", 1, 3),
            p("gl_win_factory_2x1", 4, 3),
            p("la_win_casement_lit", 8, 4),
            p("la_awning_red_2x1", 7, 5),
            # Twin crane-bay truck gates + parts shutter door
            p("m090_door_crane_roller_2x1", 1, 6),
            p("m090_door_crane_roller_2x1", 4, 6),
            p("la_door_shutter_2x1", 7, 6),
        ],
    })

    # 11. Valparaíso neighborhood Taller Mecánico auto shop (7x6)
    buildings.append({
        "id": "m090_valparaiso_taller_mecanico",
        "nameKo": "발파라이소 골목 자동차 정비소 타예르",
        "nameEn": "Valparaiso Neighborhood Taller Mecanico Auto Shop",
        "category": "service",
        "style": "latam-auto-repair",
        "interior": "garage",
        "width": 7,
        "height": 6,
        "doorEvents": [
            {"x": 1, "y": 5, "w": 2, "h": 1},
            {"x": 5, "y": 5, "w": 1, "h": 1},
        ],
        "tags": ["자동차정비소", "타예르", "카센터", "발파라이소", "정비소", "taller-mecanico", "auto-repair", "garage", "valparaiso", "service"],
        "stamps": [
            *sloped_roof("la_roof_tin_red", 0, 0, 7, 2),
            *wall_rows("la_wall_yellow", 0, 2, 4, 7, ground_row=False),
            *wall_rows("la_wall_brick", 0, 4, 6, 7, ground_row=True),
            p("la_win_casement_lit", 1, 3),
            p("gl_sign_civic_2x1", 3, 3),
            p("la_awning_red_2x1", 4, 4),
            p("m090_door_crane_roller_2x1", 1, 5),
            p("la_win_casement", 4, 5),
            p("la_door_house_1x1", 5, 5),
        ],
    })

    # 12. Colón Free Trade Zone bonded logistics depot (12x9)
    buildings.append({
        "id": "m090_colon_freezone_bonded_depot",
        "nameKo": "콜론 자유무역지대 보세 물류센터",
        "nameEn": "Colon Free Trade Zone Bonded Logistics Depot",
        "category": "industrial",
        "style": "latam-freezone-logistics",
        "interior": "logistics_center",
        "width": 12,
        "height": 9,
        "doorEvents": [
            {"x": 1, "y": 8, "w": 2, "h": 1},
            {"x": 5, "y": 8, "w": 2, "h": 1},
            {"x": 9, "y": 8, "w": 2, "h": 1},
        ],
        "tags": ["콜론", "자유무역지대", "보세창고", "물류센터", "파나마", "colon", "free-trade-zone", "bonded-warehouse", "logistics", "panama"],
        "stamps": [
            # Forward glazed trade office tower (x=0..5, y=0..9)
            deck("la_deck_modern", 0, 0, 5, 2),
            *wall_rows("la_wall_glass", 0, 2, 6, 5, ground_row=False),
            *wall_rows("la_wall_modern", 0, 6, 9, 5, ground_row=True),
            # Rear steel freight distribution shed (x=5..12, y=2..9)
            *sloped_roof("gl_roof_steel", 5, 2, 7, 2),
            *wall_rows("gl_wall_industrial", 5, 4, 9, 7, ground_row=True),
            # Grounded rooftop satellite uplink & mechanical penthouse
            p("gl_prop_penthouse_2x2", 1, 0),
            p("la_prop_sat_dish", 3, 1),
            # Trade office ribbon windows & warehouse daylight bands
            p("la_win_brise", 1, 6),
            p("la_win_brise", 3, 6),
            p("gl_win_factory_2x1", 6, 5),
            p("gl_win_factory_2x1", 9, 5),
            p("gl_sign_civic_2x1", 1, 7),
            # Office glass entrance + dual bonded freight docks
            p("la_door_glass_2x1", 1, 8),
            p("gl_door_loading_2x1", 5, 8),
            p("gl_door_loading_2x1", 9, 8),
        ],
    })

    # 13. Regional Colectivo & minibus terminal depot (10x6)
    buildings.append({
        "id": "m090_regional_colectivo_bus_depot",
        "nameKo": "지방 소도시 콜렉티보·미니버스 정류장",
        "nameEn": "Regional Colectivo & Minibus Terminal Depot",
        "category": "transit",
        "style": "latam-colectivo-depot",
        "interior": "bus_terminal",
        "width": 10,
        "height": 6,
        "doorEvents": [
            {"x": 2, "y": 5, "w": 2, "h": 1},
            {"x": 6, "y": 5, "w": 2, "h": 1},
        ],
        "tags": ["콜렉티보", "미니버스", "버스터미널", "정류장", "지방터미널", "colectivo", "minibus", "bus-depot", "station", "transit"],
        "stamps": [
            deck("la_deck_conc", 0, 0, 10, 2),
            *wall_rows("la_wall_pink", 0, 2, 4, 10, ground_row=False),
            *wall_rows("la_wall_yellow", 0, 4, 6, 10, ground_row=True),
            # Rooftop water tank, solar panel & dispatch radio mast
            p("la_prop_tinaco_1x1", 1, 0),
            p("la_prop_solar_2x1", 4, 0),
            p("la_prop_antenna", 8, 0),
            # Upper waiting room windows & transit signboard
            p("la_win_casement_lit", 1, 3),
            p("gl_sign_civic_2x1", 4, 3),
            p("la_win_casement_lit", 8, 3),
            # Twin Rodoviária cantilevered canopies over boarding doors
            p("m090_awning_rodoviaria_3x1", 1, 4),
            p("m090_awning_rodoviaria_3x1", 6, 4),
            p("gl_door_terminal_2x1", 2, 5),
            p("la_door_shutter_2x1", 6, 5),
        ],
    })

    # 14. Harbor pilot & port captaincy watchtower (7x8)
    buildings.append({
        "id": "m090_harbor_pilot_captaincy",
        "nameKo": "항만 도선사·항구감시소 초소청사",
        "nameEn": "Harbor Pilot & Port Captaincy Watchtower",
        "category": "civic",
        "style": "latam-harbor-watch",
        "interior": "port_office",
        "width": 7,
        "height": 8,
        "doorEvents": [{"x": 2, "y": 7, "w": 2, "h": 1}],
        "tags": ["도선사", "항만감시소", "항구초소", "선장청", "해양관제", "harbor-pilot", "port-captaincy", "watchtower", "maritime", "civic"],
        "stamps": [
            deck("la_deck_modern", 0, 0, 7, 2),
            *wall_rows("la_wall_modern", 0, 2, 5, 7, ground_row=False),
            *wall_rows("la_wall_teal", 0, 5, 8, 7, ground_row=True),
            # Grounded maritime watch-cupola & marine radio antenna
            p("m090_prop_customs_cupola_2x1", 2, 0),
            p("la_prop_antenna", 5, 0),
            # Coastal lookout balconies & arched ground windows
            p("la_win_colonial_balc", 1, 3),
            p("la_win_arched", 3, 3),
            p("la_win_colonial_balc", 5, 3),
            p("la_win_casement_lit", 1, 5),
            p("gl_sign_civic_2x1", 2, 5),
            p("la_win_casement_lit", 5, 5),
            p("la_awning_teal_2x1", 2, 6),
            p("la_win_arched", 1, 7),
            p("la_door_colonial_2x1", 2, 7),
            p("la_win_arched", 5, 7),
        ],
    })

    # 15. Santos green-coffee silo & drum roastery (9x9)
    buildings.append({
        "id": "m090_santos_coffee_silo_roastery",
        "nameKo": "산토스 커피 생두 사일로·드럼 배전동",
        "nameEn": "Santos Green-Coffee Silo & Drum Roastery",
        "category": "industrial",
        "style": "latam-coffee-silo",
        "interior": "factory",
        "width": 9,
        "height": 9,
        "doorEvents": [
            {"x": 1, "y": 8, "w": 2, "h": 1},
            {"x": 6, "y": 8, "w": 1, "h": 1},
        ],
        "tags": ["커피사일로", "배전공장", "생두창고", "산토스", "로스터리", "coffee-silo", "roastery", "santos", "agro-mill", "industrial"],
        "stamps": [
            # Tall grain-silo concrete tower (x=0..5, y=0..9)
            deck("la_deck_conc", 0, 0, 5, 3),
            *wall_rows("gl_wall_industrial", 0, 3, 9, 5, ground_row=True),
            # Attached brick drum-roasting wing (x=5..9, y=2..9)
            deck("la_deck_conc", 5, 2, 4, 2),
            *wall_rows("la_wall_brick", 5, 4, 9, 4, ground_row=True),
            # Grounded coffee cyclone on silo roof + brick stack on roaster roof
            p("m090_prop_coffee_cyclone_2x2", 1, 0),
            p("la_prop_hvac", 3, 1),
            p("m090_prop_sugar_stack_1x2", 7, 2),
            # Silo inspection windows & roaster clerestory
            p("gl_win_factory_2x1", 1, 4),
            p("gl_win_factory_2x1", 1, 6),
            p("la_win_arched", 6, 5),
            p("la_win_arched", 7, 5),
            p("la_awning_orange_2x1", 6, 7),
            # Bulk cargo roller gate + roaster worker door
            p("m090_door_crane_roller_2x1", 1, 8),
            p("la_door_house_1x1", 6, 8),
        ],
    })

    # 16. Callao-Valparaíso shipyard marine foundry (12x8)
    buildings.append({
        "id": "m090_port_shipyard_foundry",
        "nameKo": "카야오·발파라이소 조선소 선박수리 주물공장",
        "nameEn": "Callao-Valparaiso Shipyard Marine Foundry",
        "category": "industrial",
        "style": "latam-shipyard-foundry",
        "interior": "foundry",
        "width": 12,
        "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 5, "y": 7, "w": 2, "h": 1},
            {"x": 9, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["조선소", "선박수리", "주물공장", "철공소", "항만공장", "shipyard", "marine-foundry", "metalworks", "callao", "industrial"],
        "stamps": [
            # Heavy steel-roofed marine fabrication hall (x=0..8, y=0..8)
            *sloped_roof("gl_roof_steel", 0, 0, 8, 3),
            *wall_rows("gl_wall_industrial", 0, 3, 8, 8, ground_row=True),
            # Brick furnace & boiler annex (x=8..12, y=1..8)
            deck("la_deck_conc", 8, 1, 4, 2),
            *wall_rows("la_wall_brick", 8, 3, 8, 4, ground_row=True),
            # Grounded brick furnace stack & industrial blower on annex deck
            p("m090_prop_sugar_stack_1x2", 9, 1),
            p("gl_prop_hvac", 10, 2),
            # High foundry clerestory windows
            p("gl_win_factory_2x1", 1, 4),
            p("gl_win_factory_2x1", 5, 4),
            p("la_win_casement_lit", 9, 4),
            p("la_win_casement_lit", 10, 4),
            # Heavy shipyard crane gate + dual loading/service bays
            p("m090_door_crane_roller_2x1", 1, 7),
            p("m090_door_crane_roller_2x1", 5, 7),
            p("gl_door_loading_2x1", 9, 7),
        ],
    })

    # 17. Caribbean molasses & rum distillery (10x8)
    buildings.append({
        "id": "m090_rum_molasses_distillery",
        "nameKo": "카리브 사탕수수 당밀·럼 증류공장",
        "nameEn": "Caribbean Molasses & Rum Distillery",
        "category": "industrial",
        "style": "latam-distillery",
        "interior": "distillery",
        "width": 10,
        "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 6, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["럼증류소", "당밀공장", "사탕수수", "카리브", "양조장", "rum-distillery", "molasses", "sugarcane", "caribbean", "industrial"],
        "stamps": [
            # Left colonial barrel-aging house (x=0..6, y=1..8)
            *sloped_roof("la_roof_terra", 0, 1, 6, 2),
            *wall_rows("la_wall_pink", 0, 3, 6, 6, ground_row=False),
            *wall_rows("la_wall_brick", 0, 6, 8, 6, ground_row=True),
            # Right brick copper-still tower (x=6..10, y=0..8)
            deck("la_deck_conc", 6, 0, 4, 2),
            *wall_rows("la_wall_brick", 6, 2, 8, 4, ground_row=True),
            # Grounded brick distillery chimney & rooftop water tank
            p("m090_prop_sugar_stack_1x2", 7, 0),
            p("la_prop_tinaco_1x1", 8, 1),
            # Arched masonry windows & warm tasting-room bougainvillea accent
            p("la_win_arched", 1, 4),
            p("la_win_arched", 3, 4),
            p("la_win_arched", 4, 4),
            p("la_win_casement_lit", 7, 4),
            p("la_win_casement_lit", 8, 4),
            p("la_prop_bougainvillea_2x1", 1, 6),
            # Tasting portal + barrel loading bay
            p("la_door_colonial_2x1", 1, 7),
            p("gl_door_loading_2x1", 6, 7),
        ],
    })

    # 18. Valparaíso hillside cable-car winch workshop (6x7)
    buildings.append({
        "id": "m090_valparaiso_hill_cable_workshop",
        "nameKo": "발파라이소 언덕 케이블카 권양기계실",
        "nameEn": "Valparaiso Hillside Cable-Car Winch Workshop",
        "category": "transit",
        "style": "latam-cable-winch",
        "interior": "workshop",
        "width": 6,
        "height": 7,
        "doorEvents": [{"x": 2, "y": 6, "w": 2, "h": 1}],
        "tags": ["권양실", "케이블카", "기계실", "발파라이소", "아센소르", "winch-house", "cable-car", "ascensor", "valparaiso", "transit"],
        "stamps": [
            deck("la_deck_conc", 0, 0, 6, 2),
            *wall_rows("la_wall_teal", 0, 2, 5, 6, ground_row=False),
            *wall_rows("la_wall_brick", 0, 5, 7, 6, ground_row=True),
            # Iconic Valparaíso funicular gable roof house grounded on deck
            p("m090_prop_ascensor_house_2x2", 2, 0),
            p("la_win_casement_lit", 1, 3),
            p("la_win_casement_lit", 4, 3),
            p("la_awning_orange_2x1", 2, 5),
            p("la_door_shutter_2x1", 2, 6),
        ],
    })

    # 19. Dockside tire & welding service bay (5x5)
    buildings.append({
        "id": "m090_port_tire_welding_shop",
        "nameKo": "항만 부두 타이어·용접 간이정비소",
        "nameEn": "Dockside Tire & Welding Service Bay",
        "category": "service",
        "style": "latam-dock-garage",
        "interior": "garage",
        "width": 5,
        "height": 5,
        "doorEvents": [{"x": 1, "y": 4, "w": 2, "h": 1}],
        "tags": ["타이어정비", "용접소", "간이정비소", "부두정비", "카센터", "tire-shop", "welding-bay", "dockside-garage", "service"],
        "stamps": [
            *sloped_roof("la_roof_tin_blue", 0, 0, 5, 2),
            *wall_rows("la_wall_yellow", 0, 2, 5, 5, ground_row=True),
            p("la_awning_teal_2x1", 1, 3),
            p("m090_door_crane_roller_2x1", 1, 4),
            p("la_win_casement_lit", 3, 4),
        ],
    })

    # 20. Panama intermodal freight & container terminal (13x9)
    buildings.append({
        "id": "m090_panama_freight_forwarding_hub",
        "nameKo": "파나마 항만 복합화물·컨테이너 운송터미널",
        "nameEn": "Panama Intermodal Freight & Container Terminal",
        "category": "industrial",
        "style": "latam-intermodal-hub",
        "interior": "freight_terminal",
        "width": 13,
        "height": 9,
        "doorEvents": [
            {"x": 1, "y": 8, "w": 2, "h": 1},
            {"x": 5, "y": 8, "w": 2, "h": 1},
            {"x": 10, "y": 8, "w": 2, "h": 1},
        ],
        "tags": ["파나마", "복합화물", "컨테이너터미널", "항만물류", "운송터미널", "panama", "intermodal", "freight-terminal", "container-port", "logistics"],
        "stamps": [
            # Tall central glass-and-concrete port control block (x=4..9, y=0..9)
            deck("la_deck_modern", 4, 0, 5, 2),
            *wall_rows("la_wall_glass", 4, 2, 5, 5, ground_row=False),
            *wall_rows("la_wall_modern", 4, 5, 9, 5, ground_row=True),
            # Left cargo crane-bay hangar (x=0..4, y=2..9)
            *sloped_roof("gl_roof_steel", 0, 2, 4, 2),
            *wall_rows("gl_wall_industrial", 0, 4, 9, 4, ground_row=True),
            # Right dispatch & transit passenger-driver wing (x=9..13, y=2..9)
            deck("la_deck_conc", 9, 2, 4, 2),
            *wall_rows("la_wall_teal", 9, 4, 9, 4, ground_row=True),
            # Grounded maritime watch-cupola, sat dish & chiller units
            p("m090_prop_customs_cupola_2x1", 5, 0),
            p("la_prop_sat_dish", 7, 1),
            p("la_prop_hvac", 10, 2),
            p("la_prop_tinaco_1x1", 11, 2),
            # Clerestory, brise-soleil & civic freight header
            p("gl_win_factory_2x1", 1, 5),
            p("la_win_brise", 10, 5),
            p("la_win_brise", 11, 5),
            p("gl_sign_civic_2x1", 5, 6),
            # Rodoviária cantilevered canopy over central terminal & dispatch bay
            p("m090_awning_rodoviaria_3x1", 5, 7),
            p("m090_awning_rodoviaria_3x1", 9, 7),
            # Crane roller freight bay + central terminal doors + loading dock
            p("m090_door_crane_roller_2x1", 1, 8),
            p("gl_door_terminal_2x1", 5, 8),
            p("gl_door_loading_2x1", 10, 8),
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
