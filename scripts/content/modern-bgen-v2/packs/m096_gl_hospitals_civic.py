"""Pack `m096_gl_hospitals_civic` — 글로벌 대형 종합병원·응급센터·법원·시청·경찰서·소방서·우체국·대사관 20종.

Global Modern 2,000 (`modern_city`) pack for region `global` (`packCode="m096"`).
Generates 6 bespoke 16px modular architectural parts (`m096_*`) into:
  tiledata/modern-city/global2000/packs/m096_gl_hospitals_civic/parts/
and compiles 20 distinct metropolitan general hospitals, trauma/ER centers, courthouses,
city halls, police headquarters, fire stations, central post offices, embassies, and
public welfare centers via `build_modern_pack(...)` into:
  tiledata/modern-city/global2000/packs/m096_gl_hospitals_civic/

Strict guarantees:
  - Locked `fable-city.json` palette (pv=0, av=0, #000000=0px, dark0Ratio<=0.32)
  - True 2-layer RPG Maker cell compilation (pixelDiff=0 vs flat)
  - >= 2 roof rows on every volume; grounded rooftop props only on solid roof cells
  - Single 8-connected component on every bespoke part; zero floating building islands
  - Zero overlapping openings; flush bottom-row `doorEvents` matching every entrance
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

PACK_ID = "m096_gl_hospitals_civic"
PACK_CODE = "m096"
REGION = "global"
PACK_TITLE = "글로벌 대형 종합병원·응급센터·법원·시청·경찰서·소방서·우체국·대사관 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# Strict Single 8-Connected Component Gate for Bespoke Parts
# ---------------------------------------------------------------------------

def _check_single_8conn(im: Image.Image, pid: str) -> None:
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
                            if dy == 0 and dx == 0:
                                continue
                            nx = x + dx
                            if 0 <= nx < w and mask[ny, nx] and not visited[ny, nx]:
                                visited[ny, nx] = True
                                q.append((ny, nx))
    assert comps == 1, f"{pid}: expected 1 8-connected component, got {comps}"


# ---------------------------------------------------------------------------
# 6 Bespoke Modular Architectural Parts (`m096_*`)
# ---------------------------------------------------------------------------

def make_m096_prop_medevac_helipad_3x2() -> Image.Image:
    """48x32 rooftop hospital medevac H-helipad deck with 3/4 elevation skirt & corner beacons."""
    im = Image.new("RGBA", (48, 32), TRANSPARENT)
    st_out = rc("steel", 0)
    st_dk = rc("steel", 1)
    st_lo = rc("steel", 2)
    st_md = rc("steel", 4)
    st_hi = rc("steel", 5)
    cw_hi = rc("coolwhite", 5)
    wh_top = rc("white", 6)
    as_dk = rc("asphalt", 1)
    as_md = rc("asphalt", 2)
    as_hi = rc("asphalt", 3)
    yl_lo = rc("yellow", 3)
    yl_hi = rc("yellow", 4)
    yl_top = rc("yellow", 5)
    rd_dk = rc("red", 2)
    rd_md = rc("red", 3)
    rd_hi = rc("red", 4)

    # 1. Outer elevated concrete/steel platform shell & 3/4 front support truss skirt (y=2..31)
    _fill(im, 2, 2, 46, 31, st_out)
    _fill(im, 3, 3, 45, 26, st_hi)
    _fill(im, 3, 3, 45, 4, cw_hi)
    # 3/4 front vertical structural apron skirt (y=26..30)
    _fill(im, 3, 26, 45, 30, st_lo)
    _fill(im, 3, 26, 45, 27, st_dk)
    for gx in (7, 15, 23, 31, 39):
        _fill(im, gx, 27, gx + 2, 30, st_md)
        _set(im, gx, 27, cw_hi)
    # Red-and-white aviation edge hazard stripe along front lip (y=25)
    for sx in range(5, 43):
        _set(im, sx, 25, rd_md if ((sx - 5) // 3) % 2 == 0 else wh_top)

    # 2. Recessed dark asphalt landing surface (x=5..43, y=5..24)
    _fill(im, 5, 5, 43, 24, as_md)
    _fill(im, 5, 5, 43, 6, as_dk)
    _fill(im, 5, 5, 6, 24, as_dk)
    for ty in (9, 14, 19):
        for tx in range(8, 40, 6):
            _set(im, tx, ty, as_hi)

    # 3. 3/4 foreshortened elliptical yellow safety perimeter ring
    cx, cy = 23.5, 14.2
    rx, ry = 14.5, 8.2
    for y in range(6, 23):
        for x in range(8, 40):
            d = math.hypot((x - cx) / rx, (y - cy) / ry)
            if 0.80 <= d <= 1.0:
                _set(im, x, y, yl_hi if (x < 26 and y < 16) else yl_lo)

    # 4. Crisp hospital red-accented white 'H' emblem centered on pad
    _fill(im, 17, 9, 31, 20, as_md)
    # Red medical ring corners flanking H
    for bx0, bx1 in ((18, 22), (26, 30)):
        _fill(im, bx0, 9, bx1, 20, rd_dk)
        _fill(im, bx0 + 1, 9, bx1 - 1, 19, wh_top)
    _fill(im, 19, 13, 29, 16, rd_dk)
    _fill(im, 19, 13, 29, 15, wh_top)
    _fill(im, 19, 9, 21, 19, wh_top)
    _fill(im, 27, 9, 29, 19, wh_top)
    # Tiny red cross accent centered on crossbar
    _set(im, 23, 14, rd_hi)
    _set(im, 24, 14, rd_hi)

    # 5. Four corner illuminated landing beacons on outer deck frame
    for bx, by in ((4, 3), (42, 3), (4, 22), (42, 22)):
        _fill(im, bx, by, bx + 2, by + 2, rd_md)
        _set(im, bx, by, yl_top)
    return im


def make_m096_awning_er_canopy_3x1() -> Image.Image:
    """48x16 ambulance emergency bay red-trimmed cantilevered porte-cochere canopy."""
    im = Image.new("RGBA", (48, 16), TRANSPARENT)
    st_out = rc("steel", 0)
    st_dk = rc("steel", 1)
    st_md = rc("steel", 3)
    cw_md = rc("coolwhite", 3)
    cw_hi = rc("coolwhite", 5)
    wh_top = rc("white", 6)
    rd_out = rc("red", 0)
    rd_lo = rc("red", 2)
    rd_md = rc("red", 3)
    rd_hi = rc("red", 4)
    bl_md = rc("blue", 3)
    bl_hi = rc("blue", 4)
    yl_hi = rc("yellow", 5)

    # 1. 3/4 top cantilevered white-steel canopy roof deck (y=1..6)
    _fill(im, 1, 1, 47, 6, st_out)
    _fill(im, 2, 2, 46, 6, cw_hi)
    _fill(im, 2, 2, 46, 3, wh_top)
    for rx in range(6, 44, 6):
        _fill(im, rx, 2, rx + 1, 6, cw_md)

    # 2. Vivid hospital-red emergency fascia band (y=6..13)
    _fill(im, 1, 6, 47, 13, rd_out)
    _fill(im, 2, 7, 46, 12, rd_md)
    _fill(im, 2, 7, 46, 8, rd_hi)
    _fill(im, 2, 11, 46, 12, rd_lo)

    # 3. Left illuminated white square medical cross emblem (x=4..11, y=7..12)
    _fill(im, 4, 7, 11, 12, wh_top)
    _fill(im, 7, 7, 8, 12, rd_md)
    _fill(im, 5, 9, 10, 10, rd_md)

    # 4. Crisp white "ER" & emergency sign rhythm (x=14..34, y=8..11)
    # Letter 'E' at x=15..18
    _fill(im, 15, 8, 16, 11, wh_top)
    _fill(im, 16, 8, 18, 9, wh_top)
    _fill(im, 16, 9, 17, 10, wh_top)
    _fill(im, 16, 10, 18, 11, wh_top)
    # Letter 'R' at x=20..23
    _fill(im, 20, 8, 21, 11, wh_top)
    _fill(im, 21, 8, 23, 9, wh_top)
    _set(im, 22, 9, wh_top)
    _set(im, 21, 9, wh_top)
    _set(im, 22, 10, wh_top)
    # Illuminated horizontal directional dashes (x=25..34)
    _fill(im, 25, 8, 29, 9, wh_top)
    _fill(im, 30, 8, 34, 9, cw_hi)
    _fill(im, 25, 10, 33, 11, cw_hi)

    # 5. Right dual red/blue emergency dispatch beacon bar (x=37..44, y=8..11)
    _fill(im, 37, 8, 44, 11, st_dk)
    _fill(im, 38, 8, 40, 11, rd_hi)
    _set(im, 38, 8, yl_hi)
    _fill(im, 41, 8, 43, 11, bl_hi)
    _set(im, 42, 8, wh_top)
    _set(im, 41, 10, bl_md)

    # 6. Recessed soffit shadow lip + warm ambulance bay downlights (y=13..16)
    _fill(im, 2, 13, 46, 15, st_dk)
    _fill(im, 3, 13, 45, 14, st_md)
    for lx in (12, 23, 35):
        _fill(im, lx, 13, lx + 2, 14, yl_hi)
    _fill(im, 3, 15, 45, 16, st_out)
    return im


def make_m096_door_fire_bay_2x1() -> Image.Image:
    """32x16 fire-station twin red overhead sectional engine-bay doors (flush to y=15)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    as_out = rc("asphalt", 0)
    as_dk = rc("asphalt", 1)
    st_out = rc("steel", 0)
    st_lo = rc("steel", 2)
    st_md = rc("steel", 4)
    cw_hi = rc("coolwhite", 5)
    co_md = rc("concrete", 4)
    co_hi = rc("concrete", 5)
    rd_out = rc("red", 0)
    rd_dk = rc("red", 1)
    rd_lo = rc("red", 2)
    rd_md = rc("red", 3)
    rd_hi = rc("red", 4)
    gl_dk = rc("glass", 1)
    gl_md = rc("glass", 3)
    gl_hi = rc("glass", 5)
    gl_lt = rc("glass", 6)
    yl_hi = rc("yellow", 4)
    yl_top = rc("yellow", 5)

    # 1. Heavy concrete/steel header lintel + twin red/amber dispatch beacons (y=0..3)
    _fill(im, 0, 0, 32, 3, st_out)
    _fill(im, 1, 1, 31, 3, cw_hi)
    _fill(im, 1, 2, 31, 3, st_md)
    for bx in (2, 28):
        _fill(im, bx, 1, bx + 2, 3, rd_hi)
        _set(im, bx, 1, yl_top)

    # 2. Outer bay jambs + central reinforced pier (y=3..14)
    _fill(im, 0, 3, 32, 14, st_out)
    _fill(im, 1, 3, 2, 14, st_md)
    _fill(im, 15, 3, 17, 14, st_md)
    _fill(im, 30, 3, 31, 14, st_lo)
    # Yellow/asphalt apparatus bumper hazard stripes on lower jambs (y=9..14)
    for y in range(9, 14):
        c_h = yl_hi if (y % 2 == 0) else as_dk
        _set(im, 1, y, c_h)
        _set(im, 15, y, c_h)
        _set(im, 16, y, as_dk if (y % 2 == 0) else yl_hi)
        _set(im, 30, y, c_h)

    # 3. Twin fire-red sectional overhead roll-up doors (x=2..15 and x=17..30, y=3..14)
    for dx0, dx1 in ((2, 15), (17, 30)):
        _fill(im, dx0, 3, dx1, 14, rd_out)
        _fill(im, dx0 + 1, 3, dx1 - 1, 14, rd_md)
        # Upper glazed inspection window trio (y=4..7)
        for wx in (dx0 + 1, dx0 + 5, dx0 + 9):
            _fill(im, wx, 4, wx + 3, 7, gl_dk)
            _fill(im, wx, 5, wx + 3, 7, gl_md)
            _set(im, wx, 5, gl_hi)
            _set(im, wx + 1, 5, gl_lt)
        # Horizontal sectional steel door ribs & highlight bevels
        for ry in (7, 10, 13):
            _fill(im, dx0 + 1, ry, dx1 - 1, ry + 1, rd_dk)
            if ry + 1 < 14:
                _fill(im, dx0 + 1, ry + 1, dx1 - 1, ry + 2, rd_hi)
        # Lower door steel kickplate & chrome lift bar
        _fill(im, dx0 + 4, 11, dx0 + 9, 12, cw_hi)
        _fill(im, dx0 + 1, 13, dx1 - 1, 14, rd_lo)

    # 4. Flush concrete station driveway apron (y=14..16)
    _fill(im, 0, 14, 32, 15, co_hi)
    _fill(im, 1, 15, 31, 16, co_md)
    _set(im, 0, 15, as_out)
    _set(im, 31, 15, as_out)
    return im


def make_m096_prop_courthouse_pediment_3x1() -> Image.Image:
    """48x16 classical marble courthouse triangular pediment, golden crest & Ionic column capitals."""
    im = Image.new("RGBA", (48, 16), TRANSPARENT)
    st_out = rc("stone", 0)
    st_dk = rc("stone", 1)
    st_lo = rc("stone", 2)
    sl_md = rc("steel", 2)
    sl_hi = rc("steel", 3)
    cw_lo = rc("coolwhite", 2)
    cw_md = rc("coolwhite", 3)
    cw_hi = rc("coolwhite", 5)
    wh_top = rc("white", 6)
    yl_lo = rc("yellow", 2)
    yl_md = rc("yellow", 3)
    yl_hi = rc("yellow", 5)

    # 1. Stepped classical triangular pediment with deep recessed tympanum (y=1..10)
    spans = [
        (1, 21, 27),
        (2, 18, 30),
        (3, 15, 33),
        (4, 12, 36),
        (5, 9, 39),
        (6, 6, 42),
        (7, 4, 44),
        (8, 2, 46),
        (9, 1, 47),
    ]
    for y, x0, x1 in spans:
        _fill(im, x0, y, x1, y + 1, st_out)
        if x1 - x0 > 4:
            # Crisp bright marble raking cornice
            _fill(im, x0 + 1, y, x0 + 3, y + 1, wh_top)
            _fill(im, x1 - 3, y, x1 - 1, y + 1, cw_hi)
            if x1 - x0 > 8:
                # Shadowed recessed tympanum alcove for strong relief on white stone walls
                _set(im, x0 + 3, y, st_dk)
                _set(im, x1 - 4, y, st_dk)
                if x1 - x0 > 10:
                    _fill(im, x0 + 4, y, x1 - 4, y + 1, sl_md if y <= 4 else sl_hi)

    # 2. Golden justice scales / civic medallion inside recessed tympanum (x=19..29, y=4..9)
    _fill(im, 22, 4, 26, 9, yl_lo)
    _fill(im, 21, 5, 27, 8, yl_md)
    _fill(im, 23, 4, 25, 8, yl_hi)
    # Horizontal balance beam & hanging scale pans
    _fill(im, 18, 6, 30, 7, yl_hi)
    _fill(im, 18, 7, 20, 8, yl_md)
    _fill(im, 28, 7, 30, 8, yl_md)

    # 3. Carved dentil cornice & architrave entablature (y=10..13)
    _fill(im, 1, 10, 47, 13, st_out)
    _fill(im, 2, 10, 46, 11, wh_top)
    _fill(im, 2, 11, 46, 12, cw_hi)
    for dx in range(3, 45, 3):
        _set(im, dx, 11, st_dk)
    _fill(im, 2, 12, 46, 13, cw_md)

    # 4. Four fluted marble Ionic column capitals & neckings (y=13..16)
    for cx in (5, 16, 27, 38):
        _fill(im, cx, 13, cx + 5, 16, st_out)
        _fill(im, cx + 1, 13, cx + 4, 14, wh_top)
        _set(im, cx, 13, cw_hi)
        _set(im, cx + 4, 13, cw_hi)
        _fill(im, cx + 1, 14, cx + 4, 16, cw_hi)
        _set(im, cx + 2, 14, wh_top)
        _set(im, cx + 3, 15, st_lo)
    return im


def make_m096_sign_police_beacon_2x1() -> Image.Image:
    """32x16 police HQ deep-navy & cobalt-blue stripe fascia sign with integrated beacon bar."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    nv_out = rc("navy", 0)
    nv_dk = rc("navy", 1)
    nv_md = rc("navy", 2)
    bl_md = rc("blue", 3)
    bl_hi = rc("blue", 4)
    bl_lt = rc("blue", 5)
    st_md = rc("steel", 3)
    st_hi = rc("steel", 5)
    wh_top = rc("white", 6)
    cw_hi = rc("coolwhite", 5)
    rd_md = rc("red", 3)
    rd_hi = rc("red", 4)
    yl_md = rc("yellow", 3)
    yl_hi = rc("yellow", 5)

    # 1. Integrated top-mounted twin blue/red police lightbar dome (x=10..22, y=1..4)
    _fill(im, 10, 1, 22, 4, nv_out)
    _fill(im, 11, 2, 15, 4, bl_hi)
    _set(im, 12, 2, bl_lt)
    _fill(im, 15, 2, 17, 4, cw_hi)
    _fill(im, 17, 2, 21, 4, rd_hi)
    _set(im, 19, 2, yl_hi)
    _set(im, 20, 3, rd_md)

    # 2. Beveled brushed-steel & deep-navy institutional plaque (x=1..31, y=4..15)
    _fill(im, 1, 4, 31, 15, nv_out)
    _fill(im, 2, 4, 30, 5, st_hi)
    _fill(im, 2, 5, 30, 13, nv_dk)
    _fill(im, 2, 5, 30, 6, nv_md)

    # 3. Left golden police shield/star crest (x=3..8, y=6..11)
    _fill(im, 4, 6, 7, 11, yl_md)
    _fill(im, 3, 7, 8, 10, yl_md)
    _fill(im, 4, 7, 7, 10, yl_hi)
    _set(im, 5, 8, nv_dk)

    # 4. Crisp white "POLICE" lettering rhythm (x=10..29, y=6..10)
    for lx in (10, 14, 18, 21, 24, 27):
        _fill(im, lx, 6, lx + 2, 10, wh_top)
        if lx in (10, 18, 24):
            _set(im, lx + 1, 8, nv_dk)
    _fill(im, 10, 10, 29, 11, bl_lt)

    # 5. Signature Sillitoe blue-and-white checkered police stripe (y=11..13)
    for x in range(2, 30):
        cell = ((x - 2) // 2) % 2
        _set(im, x, 11, bl_hi if cell == 0 else wh_top)
        _set(im, x, 12, wh_top if cell == 0 else bl_md)

    # 6. Lower frame bevel shadow (y=13..15)
    _fill(im, 2, 13, 30, 14, st_md)
    return im


def make_m096_crown_civic_cupola_2x2() -> Image.Image:
    """32x32 civic rooftop clock-and-flag cupola with patina copper dome & fluttering banner."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    st_out = rc("stone", 0)
    st_lo = rc("stone", 2)
    cw_lo = rc("coolwhite", 2)
    cw_md = rc("coolwhite", 3)
    cw_hi = rc("coolwhite", 5)
    wh_top = rc("white", 6)
    tl_out = rc("teal", 0)
    tl_dk = rc("teal", 1)
    tl_lo = rc("teal", 2)
    tl_md = rc("teal", 3)
    tl_hi = rc("teal", 4)
    tl_top = rc("teal", 5)
    yl_lo = rc("yellow", 2)
    yl_md = rc("yellow", 3)
    yl_hi = rc("yellow", 5)
    nv_out = rc("navy", 0)
    nv_md = rc("navy", 2)
    bl_md = rc("blue", 3)
    bl_hi = rc("blue", 4)
    bl_lt = rc("blue", 5)

    # 1. Grounded brass flagpole mast & fluttering blue-gold civic flag (y=1..8)
    _fill(im, 15, 1, 17, 8, st_out)
    _fill(im, 15, 1, 16, 8, yl_hi)
    _set(im, 16, 1, yl_md)
    # Fluttering civic flag attached cleanly on right side of mast (x=16..26, y=2..7)
    _fill(im, 16, 2, 26, 7, nv_out)
    _fill(im, 17, 3, 25, 6, bl_hi)
    _fill(im, 17, 3, 21, 4, bl_lt)
    _fill(im, 22, 4, 25, 6, bl_md)
    _fill(im, 18, 4, 23, 5, yl_hi)  # gold horizontal civic stripe
    _set(im, 25, 2, TRANSPARENT)
    _set(im, 25, 6, TRANSPARENT)

    # 2. Oxidized patina copper-teal ribbed cupola dome (x=6..26, y=7..15)
    cx, cy_d = 15.5, 14.5
    rx_d, ry_d = 9.5, 7.2
    for y in range(7, 15):
        for x in range(6, 26):
            d = math.hypot((x - cx) / rx_d, (y - cy_d) / ry_d)
            if d <= 1.0:
                if d > 0.88:
                    col = tl_out
                else:
                    light = -0.55 * (x - cx) / rx_d - 0.45 * (y - cy_d) / ry_d
                    rib = 0.16 if int(round(abs(x - cx))) % 3 == 0 else 0.0
                    v = light - rib
                    if v > 0.42:
                        col = tl_top
                    elif v > 0.15:
                        col = tl_hi
                    elif v > -0.15:
                        col = tl_md
                    elif v > -0.45:
                        col = tl_lo
                    else:
                        col = tl_dk
                _set(im, x, y, col)
    # Golden dome collar band (y=13..15)
    _fill(im, 6, 14, 26, 15, st_out)
    _fill(im, 7, 14, 25, 15, yl_md)
    _fill(im, 7, 14, 16, 15, yl_hi)

    # 3. Classical fluted limestone clock tower drum (x=6..26, y=15..26)
    _fill(im, 6, 15, 26, 26, st_out)
    _fill(im, 7, 15, 25, 26, cw_hi)
    _fill(im, 7, 15, 10, 26, wh_top)
    _fill(im, 22, 15, 25, 26, cw_md)
    # Flanking fluted corner pilasters
    for px in (8, 22):
        _fill(im, px, 16, px + 2, 25, cw_lo)
        _fill(im, px, 16, px + 1, 25, wh_top if px < 16 else cw_hi)

    # 4. Illuminated circular civic clock dial with gold bezel & 10:10 hands (x=11..21, y=16..25)
    _fill(im, 12, 16, 20, 25, yl_lo)
    _fill(im, 11, 17, 21, 24, yl_md)
    _fill(im, 12, 17, 20, 24, wh_top)
    _fill(im, 12, 17, 20, 18, cw_md)
    # Cardinal hour ticks
    for hx, hy in ((15, 17), (16, 17), (15, 23), (16, 23), (12, 20), (19, 20)):
        _set(im, hx, hy, yl_md)
    # Crisp 10:10 hands
    _set(im, 15, 20, nv_out)
    _set(im, 16, 20, nv_out)
    _set(im, 14, 19, nv_md)
    _set(im, 13, 18, nv_out)
    _set(im, 17, 19, nv_md)
    _set(im, 18, 18, nv_out)

    # 5. Grounded stepped stone terrace base plinth (x=3..29, y=26..32)
    _fill(im, 3, 26, 29, 32, st_out)
    _fill(im, 4, 26, 28, 27, wh_top)
    _fill(im, 4, 27, 28, 30, cw_hi)
    _fill(im, 4, 30, 28, 31, cw_md)
    for rx in (8, 15, 23):
        _fill(im, rx, 27, rx + 2, 31, st_lo)
    _fill(im, 4, 31, 28, 32, cw_lo)
    return im


def build_bespoke_parts() -> list[Path]:
    creators = {
        "m096_prop_medevac_helipad_3x2": make_m096_prop_medevac_helipad_3x2,
        "m096_awning_er_canopy_3x1": make_m096_awning_er_canopy_3x1,
        "m096_door_fire_bay_2x1": make_m096_door_fire_bay_2x1,
        "m096_prop_courthouse_pediment_3x1": make_m096_prop_courthouse_pediment_3x1,
        "m096_sign_police_beacon_2x1": make_m096_sign_police_beacon_2x1,
        "m096_crown_civic_cupola_2x2": make_m096_crown_civic_cupola_2x2,
    }
    saved: list[Path] = []
    for pid, fn in creators.items():
        im = fn()
        _check_single_8conn(im, pid)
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
# 20 Distinct Metropolitan Hospitals, ER Centers, Courthouses, City Halls,
# Police HQ, Fire Stations, Post Offices, Embassies & Public Welfare Centers
# ---------------------------------------------------------------------------

def build_specs() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Metropolitan General Hospital Main Complex (16x12)
    buildings.append({
        "id": "m096_metro_general_hospital",
        "nameKo": "글로벌 대형 종합병원 본관",
        "nameEn": "Metropolitan General Hospital Main Complex",
        "category": "hospital",
        "style": "gl-modern-hospital",
        "interior": "general_hospital",
        "width": 16,
        "height": 12,
        "doorEvents": [
            {"x": 1, "y": 11, "w": 2, "h": 1},
            {"x": 7, "y": 11, "w": 2, "h": 1},
            {"x": 13, "y": 11, "w": 2, "h": 1},
        ],
        "tags": [
            "civic", "의료", "종합병원", "대학병원", "대형병원", "응급실", "헬기장",
            "hospital", "general-hospital", "medical-center", "helipad", "emergency",
        ],
        "stamps": [
            # Tall central clinical inpatient tower (x=4..12, y=0..12, 3-row deck)
            deck("gl_deck_conc", 4, 0, 8, 3),
            *wall_rows("gl_wall_civic_white", 4, 3, 6, 8, ground_row=False),
            *wall_rows("gl_wall_glass_dubai", 4, 6, 9, 8, ground_row=False),
            *wall_rows("gl_wall_civic_white", 4, 9, 12, 8, ground_row=True),
            # Left outpatient clinic wing (x=0..4, y=3..12, 2-row deck)
            deck("gl_deck_conc", 0, 3, 4, 2),
            *wall_rows("gl_wall_civic_white", 0, 5, 12, 4, ground_row=True),
            # Right emergency & trauma wing (x=12..16, y=4..12, 2-row steel deck)
            deck("gl_deck_steel", 12, 4, 4, 2),
            *wall_rows("gl_wall_civic_white", 12, 6, 12, 4, ground_row=True),
            # Grounded rooftop helipad (3x3 on 8x3 deck), chiller & skylights
            p("gl_prop_helipad_3x3", 5, 0),
            p("gl_prop_cooling_tower_2x2", 9, 0),
            p("gl_prop_skylight_2x1", 1, 3),
            p("gl_prop_hvac", 13, 4),
            p("gl_prop_antenna", 14, 4),
            # Hospital cross badges & clinical ribbon windows
            p("gl_sign_hospital_1x1", 5, 4),
            p("gl_sign_hospital_1x1", 10, 4),
            *[p("gl_win_ribbon", x, 4) for x in (6, 7, 8, 9)],
            *[p("gl_win_ribbon", x, 6) for x in (1, 2)],
            *[p("gl_win_ribbon", x, 7) for x in (13, 14)],
            *[p("gl_win_ribbon", x, 8) for x in (1, 2)],
            p("gl_win_factory_2x1", 5, 9),
            p("gl_win_factory_2x1", 9, 9),
            p("gl_sign_civic_2x1", 7, 10),
            p("gl_awning_teal_2x1", 1, 10),
            p("m096_awning_er_canopy_3x1", 12, 10),
            # Ground-floor entrances: outpatient + grand atrium + ER bay
            p("gl_door_terminal_2x1", 1, 11),
            p("gl_win_shop_2x1", 4, 11),
            p("gl_door_terminal_2x1", 7, 11),
            p("gl_win_shop_2x1", 10, 11),
            p("gl_door_terminal_2x1", 13, 11),
        ],
    })

    # 2. Regional Level-1 Trauma & ER Center (13x9)
    buildings.append({
        "id": "m096_level1_trauma_er_center",
        "nameKo": "권역 외상·응급의료센터",
        "nameEn": "Regional Level-1 Trauma & ER Center",
        "category": "hospital",
        "style": "gl-trauma-er",
        "interior": "emergency_room",
        "width": 13,
        "height": 9,
        "doorEvents": [
            {"x": 2, "y": 8, "w": 2, "h": 1},
            {"x": 6, "y": 8, "w": 2, "h": 1},
            {"x": 10, "y": 8, "w": 2, "h": 1},
        ],
        "tags": [
            "civic", "응급센터", "외상센터", "응급실", "구급차", "헬기장", "병원",
            "trauma-center", "emergency-room", "er", "medevac", "hospital",
        ],
        "stamps": [
            # Main clinical trauma block (x=0..9, y=0..9, 2-row deck)
            deck("gl_deck_conc", 0, 0, 9, 2),
            *wall_rows("gl_wall_civic_white", 0, 2, 9, 9, ground_row=True),
            # Right ambulance drive-in bay wing (x=9..13, y=3..9, 2-row steel deck)
            deck("gl_deck_steel", 9, 3, 4, 2),
            *wall_rows("gl_wall_industrial", 9, 5, 9, 4, ground_row=True),
            # Grounded 3x2 medevac H-helipad + cooling tower + comms on solid roof cells
            p("m096_prop_medevac_helipad_3x2", 1, 0),
            p("gl_prop_cooling_tower_2x2", 5, 0),
            p("gl_prop_antenna", 7, 0),
            p("gl_prop_hvac", 10, 3),
            p("gl_prop_sat_dish", 11, 3),
            # Upper surgical & ICU ribbon glazing + bold red cross badges
            p("gl_sign_hospital_1x1", 1, 3),
            *[p("gl_win_ribbon", x, 3) for x in (2, 3, 4, 5, 6)],
            p("gl_sign_hospital_1x1", 7, 3),
            p("gl_win_factory_2x1", 1, 5),
            p("gl_win_factory_2x1", 4, 5),
            p("gl_win_ribbon", 7, 5),
            p("gl_win_factory_2x1", 10, 6),
            # Red ER porte-cochere canopies spanning triage & ambulance bay
            p("m096_awning_er_canopy_3x1", 2, 7),
            p("m096_awning_er_canopy_3x1", 6, 7),
            p("gl_awning_red_2x1", 10, 7),
            # Ground-floor triage, ER main entry, and ambulance loading bay
            p("gl_door_terminal_2x1", 2, 8),
            p("gl_win_casement_lit", 4, 8),
            p("gl_door_terminal_2x1", 6, 8),
            p("gl_win_casement_lit", 8, 8),
            p("gl_door_loading_2x1", 10, 8),
        ],
    })

    # 3. High-Rise Specialty Medical & Research Tower (10x13)
    buildings.append({
        "id": "m096_medical_research_tower",
        "nameKo": "고층 암·의학연구병원 타워",
        "nameEn": "High-Rise Specialty Medical & Research Tower",
        "category": "hospital",
        "style": "gl-glass-medical-tower",
        "interior": "medical_center",
        "width": 10,
        "height": 13,
        "doorEvents": [
            {"x": 4, "y": 12, "w": 2, "h": 1},
        ],
        "tags": [
            "civic", "의학연구소", "암병원", "고층병원", "의료타워", "종합병원",
            "medical-tower", "research-hospital", "clinical-tower", "helipad", "hospital",
        ],
        "stamps": [
            # Tall central glass-and-white clinical tower (x=2..8, y=0..13, 2-row steel deck)
            deck("gl_deck_steel", 2, 0, 6, 2),
            *wall_rows("gl_wall_glass_dubai", 2, 2, 10, 6, ground_row=False),
            *wall_rows("gl_wall_civic_white", 2, 10, 13, 6, ground_row=True),
            # Flanking diagnostic podium wings (x=0..2 and x=8..10, y=6..13, 2-row conc decks)
            deck("gl_deck_conc", 0, 6, 2, 2),
            *wall_rows("gl_wall_civic_white", 0, 8, 13, 2, ground_row=True),
            deck("gl_deck_conc", 8, 6, 2, 2),
            *wall_rows("gl_wall_civic_white", 8, 8, 13, 2, ground_row=True),
            # Grounded rooftop medevac helipad + sat dish + podium HVACs
            p("m096_prop_medevac_helipad_3x2", 3, 0),
            p("gl_prop_sat_dish", 6, 0),
            p("gl_prop_hvac", 1, 6),
            p("gl_prop_hvac", 8, 6),
            # Clinical signage & laboratory ribbon windows
            p("gl_sign_hospital_1x1", 3, 3),
            p("gl_sign_hospital_1x1", 6, 3),
            p("gl_win_ribbon", 1, 9),
            p("gl_win_ribbon", 8, 9),
            p("gl_win_factory_2x1", 3, 10),
            p("gl_win_factory_2x1", 5, 10),
            p("m096_awning_er_canopy_3x1", 3, 11),
            # Ground-floor atrium entrance & clinical vitrines
            p("gl_win_casement_lit", 1, 12),
            p("gl_door_terminal_2x1", 4, 12),
            p("gl_win_casement_lit", 8, 12),
        ],
    })

    # 4. Metropolitan EMS & Ambulance Dispatch Station (9x6)
    buildings.append({
        "id": "m096_ambulance_ems_station",
        "nameKo": "구급대·응급출동 기지",
        "nameEn": "Metropolitan EMS & Ambulance Dispatch Station",
        "category": "hospital",
        "style": "gl-ems-depot",
        "interior": "ems_station",
        "width": 9,
        "height": 6,
        "doorEvents": [
            {"x": 1, "y": 5, "w": 2, "h": 1},
            {"x": 5, "y": 5, "w": 2, "h": 1},
        ],
        "tags": [
            "civic", "구급대", "응급출동", "구급센터", "119", "구급차",
            "ems", "ambulance-station", "paramedic", "emergency", "dispatch",
        ],
        "stamps": [
            deck("gl_deck_steel", 0, 0, 9, 2),
            *wall_rows("gl_wall_civic_white", 0, 2, 4, 9, ground_row=False),
            *wall_rows("gl_wall_industrial", 0, 4, 6, 9, ground_row=True),
            # Grounded solar array & dispatch comms
            p("gl_prop_solar_2x1", 1, 0),
            p("gl_prop_hvac", 4, 0),
            p("gl_prop_sat_dish", 6, 0),
            p("gl_prop_antenna", 7, 0),
            # Dispatch office windows & red cross badge
            p("gl_sign_hospital_1x1", 1, 2),
            p("gl_win_factory_2x1", 2, 2),
            p("gl_win_ribbon", 5, 2),
            p("gl_win_ribbon", 6, 2),
            p("gl_sign_hospital_1x1", 7, 2),
            p("m096_awning_er_canopy_3x1", 1, 4),
            p("gl_awning_red_2x1", 5, 4),
            # Ambulance garage bay + crew entrance
            p("gl_door_loading_2x1", 1, 5),
            p("gl_door_terminal_2x1", 5, 5),
        ],
    })

    # 5. Urban Rehabilitation & Specialty Clinic (11x8)
    buildings.append({
        "id": "m096_rehab_maternity_clinic",
        "nameKo": "도심 재활·전문 종합클리닉",
        "nameEn": "Urban Rehabilitation & Specialty Clinic",
        "category": "hospital",
        "style": "gl-warm-clinic",
        "interior": "clinic",
        "width": 11,
        "height": 8,
        "doorEvents": [
            {"x": 4, "y": 7, "w": 2, "h": 1},
        ],
        "tags": [
            "civic", "클리닉", "재활병원", "전문병원", "보건의원", "병원",
            "clinic", "rehabilitation", "specialty-hospital", "healthcare",
        ],
        "stamps": [
            # Central glazed sunlit atrium (x=3..8, y=0..8, 2-row conc deck)
            deck("gl_deck_conc", 3, 0, 5, 2),
            *wall_rows("gl_wall_civic_white", 3, 2, 8, 5, ground_row=True),
            # Flanking terracotta-roofed warm sandstone care wings (x=0..3 & x=8..11, y=2..8)
            *sloped_roof("gl_roof_terra", 0, 2, 3, 2),
            *wall_rows("gl_wall_sandstone", 0, 4, 8, 3, ground_row=True),
            *sloped_roof("gl_roof_terra", 8, 2, 3, 2),
            *wall_rows("gl_wall_sandstone", 8, 4, 8, 3, ground_row=True),
            # Grounded atrium skylight + HVAC
            p("gl_prop_skylight_2x1", 4, 0),
            p("gl_prop_hvac", 6, 0),
            # Facade windows & medical emblems
            p("gl_sign_hospital_1x1", 5, 3),
            p("gl_win_ribbon", 4, 3),
            p("gl_win_ribbon", 6, 3),
            p("gl_win_casement_lit", 1, 5),
            p("gl_win_casement_lit", 9, 5),
            p("gl_win_factory_2x1", 4, 5),
            p("gl_awning_teal_2x1", 4, 6),
            # Ground floor entrance & warm reception windows
            p("gl_win_shop_2x1", 1, 7),
            p("gl_door_terminal_2x1", 4, 7),
            p("gl_win_shop_2x1", 8, 7),
        ],
    })

    # 6. Supreme Courthouse & Palace of Justice (16x11)
    buildings.append({
        "id": "m096_supreme_courthouse",
        "nameKo": "글로벌 대법원·최고재판소 청사",
        "nameEn": "Supreme Courthouse & Palace of Justice",
        "category": "civic",
        "style": "gl-neoclassical-courthouse",
        "interior": "courthouse",
        "width": 16,
        "height": 11,
        "doorEvents": [
            {"x": 1, "y": 10, "w": 2, "h": 1},
            {"x": 7, "y": 10, "w": 2, "h": 1},
            {"x": 13, "y": 10, "w": 2, "h": 1},
        ],
        "tags": [
            "civic", "대법원", "법원", "재판소", "사법청사", "고전주의", "페디먼트",
            "supreme-court", "courthouse", "justice", "neoclassical", "pediment",
        ],
        "stamps": [
            # Monumental central marble & sandstone tribunal block (x=4..12, y=0..11, 3-row conc deck)
            deck("gl_deck_conc", 4, 0, 8, 3),
            *wall_rows("gl_wall_civic_white", 4, 3, 11, 8, ground_row=True),
            # Symmetrical copper-teal mansard courtroom wings (x=0..4 & x=12..16, y=2..11)
            *sloped_roof("gl_roof_teal", 0, 2, 4, 2),
            *wall_rows("gl_wall_sandstone", 0, 4, 11, 4, ground_row=True),
            *sloped_roof("gl_roof_teal", 12, 2, 4, 2),
            *wall_rows("gl_wall_sandstone", 12, 4, 11, 4, ground_row=True),
            # Grounded civic clock-and-flag cupola + twin skylights on central 8x3 deck
            p("m096_crown_civic_cupola_2x2", 7, 0),
            p("gl_prop_skylight_2x1", 5, 1),
            p("gl_prop_skylight_2x1", 9, 1),
            # Classical courthouse pediment crowning central colonnade
            p("m096_prop_courthouse_pediment_3x1", 6, 4),
            *[p("gl_win_arched", x, 5) for x in (1, 2, 13, 14)],
            *[p("gl_win_arched", x, 6) for x in (5, 6, 9, 10)],
            p("gl_sign_civic_2x1", 7, 6),
            *[p("gl_win_arched", x, 8) for x in (1, 2, 5, 7, 8, 10, 13, 14)],
            # Triple ceremonial stone portals
            p("gl_door_civic_2x1", 1, 10),
            p("gl_win_arched", 5, 10),
            p("gl_door_civic_2x1", 7, 10),
            p("gl_win_arched", 10, 10),
            p("gl_door_civic_2x1", 13, 10),
        ],
    })

    # 7. Metropolitan District Courthouse (12x9)
    buildings.append({
        "id": "m096_district_courthouse",
        "nameKo": "지방법원·등기소 본관",
        "nameEn": "Metropolitan District Courthouse",
        "category": "civic",
        "style": "gl-classical-civic",
        "interior": "courthouse",
        "width": 12,
        "height": 9,
        "doorEvents": [
            {"x": 5, "y": 8, "w": 2, "h": 1},
            {"x": 10, "y": 8, "w": 1, "h": 1},
        ],
        "tags": [
            "civic", "지방법원", "법원", "등기소", "재판소", "공공기관",
            "district-court", "courthouse", "registry", "justice", "pediment",
        ],
        "stamps": [
            deck("gl_deck_sand", 0, 0, 12, 2),
            *wall_rows("gl_wall_sandstone", 0, 2, 5, 12, ground_row=False),
            *wall_rows("gl_wall_civic_white", 0, 5, 9, 12, ground_row=True),
            # Grounded skylights + HVAC on flat limestone parapet deck
            p("gl_prop_skylight_2x1", 2, 0),
            p("gl_prop_skylight_2x1", 8, 0),
            p("gl_prop_hvac", 5, 0),
            # Arched courtroom windows & pedimented central portico
            *[p("gl_win_arched", x, 3) for x in (1, 2, 4, 7, 9, 10)],
            p("m096_prop_courthouse_pediment_3x1", 4, 5),
            p("gl_win_casement", 1, 6),
            p("gl_win_casement_lit", 2, 6),
            p("gl_sign_civic_2x1", 5, 6),
            p("gl_win_casement_lit", 9, 6),
            p("gl_win_casement", 10, 6),
            # Main grand courthouse door + clerk registry side entrance
            p("gl_win_shop_2x1", 1, 8),
            p("gl_door_civic_2x1", 5, 8),
            p("gl_win_casement_lit", 8, 8),
            p("gl_door_apt_1x1", 10, 8),
        ],
    })

    # 8. Contemporary Glass Justice & Prosecutor Center (11x11)
    buildings.append({
        "id": "m096_modern_justice_center",
        "nameKo": "현대식 유리 사법·검찰청사",
        "nameEn": "Contemporary Glass Justice & Prosecutor Center",
        "category": "civic",
        "style": "gl-modern-justice",
        "interior": "courthouse",
        "width": 11,
        "height": 11,
        "doorEvents": [
            {"x": 4, "y": 10, "w": 2, "h": 1},
        ],
        "tags": [
            "civic", "검찰청", "사법청사", "법원", "유리청사", "관공서",
            "justice-center", "prosecutor", "courthouse", "modern-civic",
        ],
        "stamps": [
            # Tall modern curtain-glass central core (x=2..9, y=0..11, 2-row steel deck)
            deck("gl_deck_steel", 2, 0, 7, 2),
            *wall_rows("gl_wall_glass_dubai", 2, 2, 8, 7, ground_row=False),
            *wall_rows("gl_wall_civic_white", 2, 8, 11, 7, ground_row=True),
            # Solid white civic flank piers (x=0..2 & x=9..11, y=3..11, 2-row conc decks)
            deck("gl_deck_conc", 0, 3, 2, 2),
            *wall_rows("gl_wall_civic_white", 0, 5, 11, 2, ground_row=True),
            deck("gl_deck_conc", 9, 3, 2, 2),
            *wall_rows("gl_wall_civic_white", 9, 5, 11, 2, ground_row=True),
            # Grounded mechanical penthouse + comms + flanking HVAC
            p("gl_prop_penthouse_2x2", 4, 0),
            p("gl_prop_antenna", 7, 0),
            p("gl_prop_hvac", 1, 3),
            p("gl_prop_hvac", 9, 3),
            # Modernist civic stone flank windows + pediment portico accent
            p("gl_win_ribbon", 1, 6),
            p("gl_win_ribbon", 9, 6),
            p("gl_win_ribbon", 1, 8),
            p("gl_win_ribbon", 9, 8),
            p("m096_prop_courthouse_pediment_3x1", 4, 8),
            p("gl_sign_civic_2x1", 4, 9),
            # Ground-floor ceremonial entrance & glazing
            p("gl_win_casement_lit", 1, 10),
            p("gl_door_civic_2x1", 4, 10),
            p("gl_win_shop_2x1", 7, 10),
        ],
    })

    # 9. Grand Metropolitan City Hall & Council Chamber (16x12)
    buildings.append({
        "id": "m096_grand_city_hall",
        "nameKo": "대도시 시청 본청·시의회당",
        "nameEn": "Grand Metropolitan City Hall & Council Chamber",
        "category": "civic",
        "style": "gl-grand-city-hall",
        "interior": "city_hall",
        "width": 16,
        "height": 12,
        "doorEvents": [
            {"x": 2, "y": 11, "w": 2, "h": 1},
            {"x": 7, "y": 11, "w": 2, "h": 1},
            {"x": 12, "y": 11, "w": 2, "h": 1},
        ],
        "tags": [
            "civic", "시청", "시의회", "본청", "시계탑", "관공서", "행정청사",
            "city-hall", "municipal", "council-chamber", "clock-cupola", "government",
        ],
        "stamps": [
            # Tall central civic tower (x=5..11, y=0..12, 3-row conc deck)
            deck("gl_deck_conc", 5, 0, 6, 3),
            *wall_rows("gl_wall_civic_white", 5, 3, 12, 6, ground_row=True),
            # Mid-height oxidized-copper mansard council wings (x=2..5 & x=11..14, y=2..12)
            *sloped_roof("gl_roof_teal", 2, 2, 3, 2),
            *wall_rows("gl_wall_civic_white", 2, 4, 12, 3, ground_row=True),
            *sloped_roof("gl_roof_teal", 11, 2, 3, 2),
            *wall_rows("gl_wall_civic_white", 11, 4, 12, 3, ground_row=True),
            # Outer terrace corner pavilions (x=0..2 & x=14..16, y=4..12, 2-row conc decks)
            deck("gl_deck_conc", 0, 4, 2, 2),
            *wall_rows("gl_wall_sandstone", 0, 6, 12, 2, ground_row=True),
            deck("gl_deck_conc", 14, 4, 2, 2),
            *wall_rows("gl_wall_sandstone", 14, 6, 12, 2, ground_row=True),
            # Grounded civic clock-and-flag cupola on central 6x3 deck + corner HVACs
            p("m096_crown_civic_cupola_2x2", 7, 0),
            p("gl_prop_hvac", 1, 4),
            p("gl_prop_hvac", 14, 4),
            # Ceremonial facade composition
            *[p("gl_win_arched", x, 4) for x in (6, 7, 8, 9)],
            p("gl_win_arched", 3, 5),
            p("gl_win_arched", 12, 5),
            p("m096_prop_courthouse_pediment_3x1", 6, 6),
            p("gl_win_casement", 1, 7),
            p("gl_win_arched", 3, 7),
            p("gl_win_arched", 12, 7),
            p("gl_win_casement", 14, 7),
            p("gl_win_arched", 6, 8),
            p("gl_sign_civic_2x1", 7, 8),
            p("gl_win_arched", 9, 8),
            p("gl_win_casement_lit", 1, 9),
            p("gl_awning_blue_2x1", 2, 10),
            p("gl_awning_blue_2x1", 12, 10),
            p("gl_win_casement_lit", 14, 9),
            # Triple civic portals
            p("gl_door_civic_2x1", 2, 11),
            p("gl_win_arched", 5, 11),
            p("gl_door_civic_2x1", 7, 11),
            p("gl_win_arched", 10, 11),
            p("gl_door_civic_2x1", 12, 11),
        ],
    })

    # 10. Modern Glass & Concrete Civic Plaza Hall (14x10)
    buildings.append({
        "id": "m096_modern_civic_plaza_hall",
        "nameKo": "글로벌 현대 시청·시민청사",
        "nameEn": "Modern Glass & Concrete Civic Plaza Hall",
        "category": "civic",
        "style": "gl-modern-city-hall",
        "interior": "city_hall",
        "width": 14,
        "height": 10,
        "doorEvents": [
            {"x": 2, "y": 9, "w": 2, "h": 1},
            {"x": 10, "y": 9, "w": 2, "h": 1},
        ],
        "tags": [
            "civic", "현대시청", "시민청", "공공청사", "돔의회당", "유리청사",
            "modern-city-hall", "civic-plaza", "assembly-hall", "municipal",
        ],
        "stamps": [
            # Left modern glass executive wing (x=0..8, y=0..10, 2-row steel deck)
            deck("gl_deck_steel", 0, 0, 8, 2),
            *wall_rows("gl_wall_glass_dubai", 0, 2, 7, 8, ground_row=False),
            *wall_rows("gl_wall_civic_white", 0, 7, 10, 8, ground_row=True),
            # Right civic council dome hall (x=8..14, y=2..10, 2-row conc deck)
            deck("gl_deck_conc", 8, 2, 6, 2),
            *wall_rows("gl_wall_civic_white", 8, 4, 10, 6, ground_row=True),
            # Grounded solar + skylight on left deck, turquoise council dome on right deck
            p("gl_prop_solar_2x1", 1, 0),
            p("gl_prop_skylight_2x1", 4, 0),
            p("gl_prop_antenna", 6, 0),
            p("gl_prop_dome_2x2", 10, 2),
            # Council gallery windows & civic fascia plaques
            *[p("gl_win_arched", x, 5) for x in (9, 10, 11, 12)],
            p("gl_win_factory_2x1", 1, 7),
            p("gl_sign_civic_2x1", 4, 7),
            p("gl_win_ribbon", 6, 7),
            p("gl_sign_civic_2x1", 10, 7),
            p("gl_awning_teal_2x1", 2, 8),
            p("gl_awning_blue_2x1", 10, 8),
            # Dual entrances: citizen glass atrium + council portal
            p("gl_door_terminal_2x1", 2, 9),
            p("gl_win_shop_2x1", 5, 9),
            p("gl_door_civic_2x1", 10, 9),
        ],
    })

    # 11. Municipal District Ward Office (9x8)
    buildings.append({
        "id": "m096_district_ward_office",
        "nameKo": "구청·행정복지 민원센터",
        "nameEn": "Municipal District Ward Office",
        "category": "civic",
        "style": "gl-ward-office",
        "interior": "ward_office",
        "width": 9,
        "height": 8,
        "doorEvents": [
            {"x": 3, "y": 7, "w": 2, "h": 1},
        ],
        "tags": [
            "civic", "구청", "주민센터", "행정복지센터", "민원실", "관공서",
            "ward-office", "district-hall", "municipal-office", "public-service",
        ],
        "stamps": [
            deck("gl_deck_conc", 0, 0, 9, 2),
            *wall_rows("gl_wall_civic_white", 0, 2, 6, 9, ground_row=False),
            *wall_rows("gl_wall_panelka", 0, 6, 8, 9, ground_row=True),
            # Grounded rooftop solar, HVAC & comms mast
            p("gl_prop_solar_2x1", 1, 0),
            p("gl_prop_hvac", 4, 0),
            p("gl_prop_skylight_2x1", 6, 0),
            # Civic office windows & municipal plaque
            *[p("gl_win_ribbon", x, 3) for x in (1, 2, 4, 6, 7)],
            p("gl_win_casement_lit", 1, 5),
            p("gl_sign_civic_2x1", 3, 5),
            p("gl_win_casement_lit", 6, 5),
            p("gl_win_casement", 7, 5),
            p("gl_awning_blue_2x1", 3, 6),
            # Ground floor portal + reception vitrines
            p("gl_win_shop_2x1", 1, 7),
            p("gl_door_civic_2x1", 3, 7),
            p("gl_win_shop_2x1", 6, 7),
        ],
    })

    # 12. Metropolitan Police Headquarters (14x11)
    buildings.append({
        "id": "m096_metro_police_hq",
        "nameKo": "광역 경찰청 본부·치안종합상황실",
        "nameEn": "Metropolitan Police Headquarters",
        "category": "civic",
        "style": "gl-police-hq",
        "interior": "police_hq",
        "width": 14,
        "height": 11,
        "doorEvents": [
            {"x": 1, "y": 10, "w": 2, "h": 1},
            {"x": 6, "y": 10, "w": 2, "h": 1},
            {"x": 11, "y": 10, "w": 2, "h": 1},
        ],
        "tags": [
            "civic", "경찰청", "경찰서", "치안본부", "상황실", "순찰대",
            "police-hq", "police-headquarters", "law-enforcement", "precinct", "security",
        ],
        "stamps": [
            # Tall fortified central command tower (x=3..11, y=0..11, 2-row steel deck)
            deck("gl_deck_steel", 3, 0, 8, 2),
            *wall_rows("gl_wall_civic_white", 3, 2, 7, 8, ground_row=False),
            *wall_rows("gl_wall_panelka", 3, 7, 11, 8, ground_row=True),
            # Flanking patrol & detention wings (x=0..3 & x=11..14, y=3..11, 2-row conc decks)
            deck("gl_deck_conc", 0, 3, 3, 2),
            *wall_rows("gl_wall_panelka", 0, 5, 11, 3, ground_row=True),
            deck("gl_deck_conc", 11, 3, 3, 2),
            *wall_rows("gl_wall_panelka", 11, 5, 11, 3, ground_row=True),
            # Grounded command penthouse, sat dish, comms antenna & patrol wing HVAC
            p("gl_prop_penthouse_2x2", 4, 0),
            p("gl_prop_sat_dish", 7, 0),
            p("gl_prop_antenna", 8, 0),
            p("gl_prop_hvac", 9, 0),
            p("gl_prop_hvac", 1, 3),
            p("gl_prop_antenna", 12, 3),
            # Command ribbon glazing + civic crest & Police HQ blue-stripe beacon sign
            *[p("gl_win_ribbon", x, 3) for x in (4, 5, 6, 7, 8, 9)],
            *[p("gl_win_ribbon", x, 5) for x in (4, 5, 8, 9)],
            p("gl_sign_civic_2x1", 6, 5),
            p("gl_win_casement", 1, 6),
            p("gl_win_casement", 12, 6),
            p("gl_win_factory_2x1", 4, 7),
            p("gl_win_factory_2x1", 8, 7),
            p("gl_win_casement_lit", 1, 8),
            p("gl_win_casement_lit", 12, 8),
            p("m096_sign_police_beacon_2x1", 6, 9),
            p("gl_awning_blue_2x1", 1, 9),
            p("gl_awning_blue_2x1", 11, 9),
            # Patrol vehicle sallyport + main public entrance + investigator entry
            p("gl_door_loading_2x1", 1, 10),
            p("gl_win_casement_lit", 4, 10),
            p("gl_door_civic_2x1", 6, 10),
            p("gl_win_casement_lit", 9, 10),
            p("gl_door_terminal_2x1", 11, 10),
        ],
    })

    # 13. Urban District Police Precinct (9x7)
    buildings.append({
        "id": "m096_district_police_precinct",
        "nameKo": "도심 지구대·경찰서 본관",
        "nameEn": "Urban District Police Precinct",
        "category": "civic",
        "style": "gl-police-precinct",
        "interior": "police_station",
        "width": 9,
        "height": 7,
        "doorEvents": [
            {"x": 3, "y": 6, "w": 2, "h": 1},
        ],
        "tags": [
            "civic", "경찰서", "지구대", "치안센터", "경찰",
            "police-station", "precinct", "law-enforcement", "patrol",
        ],
        "stamps": [
            deck("gl_deck_conc", 0, 0, 9, 2),
            *wall_rows("gl_wall_civic_white", 0, 2, 5, 9, ground_row=False),
            *wall_rows("gl_wall_panelka", 0, 5, 7, 9, ground_row=True),
            # Grounded dispatch comms & HVAC
            p("gl_prop_sat_dish", 2, 0),
            p("gl_prop_antenna", 4, 0),
            p("gl_prop_hvac", 6, 0),
            # Facade windows + prominent police beacon sign
            p("gl_win_ribbon", 1, 3),
            p("gl_win_ribbon", 2, 3),
            p("m096_sign_police_beacon_2x1", 3, 3),
            p("gl_win_ribbon", 6, 3),
            p("gl_win_ribbon", 7, 3),
            p("gl_awning_blue_2x1", 3, 5),
            # Ground floor precinct door + glazed duty offices
            p("gl_win_shop_2x1", 1, 6),
            p("gl_door_civic_2x1", 3, 6),
            p("gl_win_shop_2x1", 6, 6),
        ],
    })

    # 14. Neighborhood Police Sub-Station & Patrol Post (6x6)
    buildings.append({
        "id": "m096_coastal_police_box",
        "nameKo": "도심 파출소·치안센터",
        "nameEn": "Neighborhood Police Sub-Station & Patrol Post",
        "category": "civic",
        "style": "gl-police-post",
        "interior": "police_box",
        "width": 6,
        "height": 6,
        "doorEvents": [
            {"x": 2, "y": 5, "w": 2, "h": 1},
        ],
        "tags": [
            "civic", "파출소", "치안센터", "경찰초소", "순찰",
            "police-box", "police-post", "sub-station", "patrol",
        ],
        "stamps": [
            deck("gl_deck_steel", 0, 0, 6, 2),
            *wall_rows("gl_wall_civic_white", 0, 2, 6, 6, ground_row=True),
            p("gl_prop_antenna", 1, 0),
            p("gl_prop_hvac", 4, 0),
            p("gl_win_casement_lit", 1, 2),
            p("m096_sign_police_beacon_2x1", 2, 2),
            p("gl_win_casement_lit", 4, 2),
            p("gl_awning_blue_2x1", 2, 4),
            p("gl_win_casement_lit", 1, 5),
            p("gl_door_terminal_2x1", 2, 5),
            p("gl_win_casement_lit", 4, 5),
        ],
    })

    # 15. Central Metropolitan Fire Station & Hose Tower (13x9)
    buildings.append({
        "id": "m096_central_fire_station",
        "nameKo": "중앙 소방서·특수구조대 본부",
        "nameEn": "Central Metropolitan Fire Station & Hose Tower",
        "category": "civic",
        "style": "gl-fire-hq",
        "interior": "fire_station",
        "width": 13,
        "height": 9,
        "doorEvents": [
            {"x": 1, "y": 8, "w": 2, "h": 1},
            {"x": 4, "y": 8, "w": 2, "h": 1},
            {"x": 7, "y": 8, "w": 2, "h": 1},
            {"x": 10, "y": 8, "w": 1, "h": 1},
        ],
        "tags": [
            "civic", "소방서", "중앙소방서", "119", "특수구조대", "소방차고",
            "fire-station", "firehouse", "rescue-hq", "hose-tower", "emergency",
        ],
        "stamps": [
            # Right tall hose-drying & alarm watch tower (x=9..13, y=0..9, 2-row steel deck)
            deck("gl_deck_steel", 9, 0, 4, 2),
            *wall_rows("gl_wall_civic_white", 9, 2, 6, 4, ground_row=False),
            *wall_rows("gl_wall_industrial", 9, 6, 9, 4, ground_row=True),
            # Left wide 3-bay apparatus & crew quarters hall (x=0..9, y=2..9, 2-row conc deck)
            deck("gl_deck_conc", 0, 2, 9, 2),
            *wall_rows("gl_wall_civic_white", 0, 4, 7, 9, ground_row=False),
            *wall_rows("gl_wall_industrial", 0, 7, 9, 9, ground_row=True),
            # Grounded watch tower comms + apparatus hall skylight & solar
            p("gl_prop_sat_dish", 10, 0),
            p("gl_prop_antenna", 11, 0),
            p("gl_prop_skylight_2x1", 2, 2),
            p("gl_prop_solar_2x1", 5, 2),
            # Crew dormitory & dispatch gallery windows
            p("gl_win_ribbon", 10, 3),
            p("gl_win_ribbon", 11, 3),
            p("gl_win_factory_2x1", 1, 5),
            p("gl_sign_civic_2x1", 4, 5),
            p("gl_win_factory_2x1", 6, 5),
            p("gl_win_casement_lit", 10, 5),
            p("gl_win_casement_lit", 11, 5),
            p("gl_awning_red_2x1", 1, 7),
            p("gl_awning_red_2x1", 4, 7),
            p("gl_awning_red_2x1", 7, 7),
            # Triple red overhead fire-engine bay doors + duty crew door
            p("m096_door_fire_bay_2x1", 1, 8),
            p("m096_door_fire_bay_2x1", 4, 8),
            p("m096_door_fire_bay_2x1", 7, 8),
            p("gl_door_apt_1x1", 10, 8),
            p("gl_win_casement_lit", 11, 8),
        ],
    })

    # 16. Neighborhood Firehouse & Rescue Station (8x7)
    buildings.append({
        "id": "m096_neighborhood_firehouse",
        "nameKo": "119 안전센터·동네 소방서",
        "nameEn": "Neighborhood Firehouse & Rescue Station",
        "category": "civic",
        "style": "gl-classic-firehouse",
        "interior": "fire_station",
        "width": 8,
        "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 2, "h": 1},
            {"x": 4, "y": 6, "w": 2, "h": 1},
            {"x": 6, "y": 6, "w": 1, "h": 1},
        ],
        "tags": [
            "civic", "119안전센터", "소방서", "동네소방서", "구조대",
            "firehouse", "fire-station", "rescue", "engine-bay",
        ],
        "stamps": [
            *sloped_roof("gl_roof_terra", 0, 0, 8, 2),
            *wall_rows("gl_wall_sandstone", 0, 2, 5, 8, ground_row=False),
            *wall_rows("gl_wall_industrial", 0, 5, 7, 8, ground_row=True),
            p("gl_win_casement_lit", 1, 3),
            p("gl_win_casement_lit", 2, 3),
            p("gl_sign_civic_2x1", 3, 3),
            p("gl_win_casement_lit", 6, 3),
            p("gl_awning_red_2x1", 1, 5),
            p("gl_awning_red_2x1", 4, 5),
            p("m096_door_fire_bay_2x1", 1, 6),
            p("m096_door_fire_bay_2x1", 4, 6),
            p("gl_door_apt_1x1", 6, 6),
        ],
    })

    # 17. Grand Central Post Office (13x9)
    buildings.append({
        "id": "m096_central_post_office",
        "nameKo": "중앙우체국·우정총국 청사",
        "nameEn": "Grand Central Post Office",
        "category": "civic",
        "style": "gl-heritage-post-office",
        "interior": "post_office",
        "width": 13,
        "height": 9,
        "doorEvents": [
            {"x": 5, "y": 8, "w": 2, "h": 1},
            {"x": 10, "y": 8, "w": 2, "h": 1},
        ],
        "tags": [
            "civic", "중앙우체국", "우체국", "우정총국", "우편", "택배",
            "post-office", "central-post", "postal-service", "mail", "cupola",
        ],
        "stamps": [
            # Central stone clock pavilion (x=4..9, y=0..9, 2-row conc deck)
            deck("gl_deck_conc", 4, 0, 5, 2),
            *wall_rows("gl_wall_sandstone", 4, 2, 9, 5, ground_row=True),
            # Flanking copper-teal sloped mansard postal wings (x=0..4 & x=9..13, y=2..9)
            *sloped_roof("gl_roof_teal", 0, 2, 4, 2),
            *wall_rows("gl_wall_sandstone", 0, 4, 9, 4, ground_row=True),
            *sloped_roof("gl_roof_teal", 9, 2, 4, 2),
            *wall_rows("gl_wall_sandstone", 9, 4, 9, 4, ground_row=True),
            # Grounded civic clock-and-flag cupola on central 5x2 deck
            p("m096_crown_civic_cupola_2x2", 5, 0),
            # Classical arched postal hall glazing + pediment
            p("gl_win_arched", 5, 3),
            p("gl_win_arched", 7, 3),
            p("gl_win_arched", 1, 5),
            p("gl_win_arched", 2, 5),
            p("m096_prop_courthouse_pediment_3x1", 5, 5),
            p("gl_win_arched", 10, 5),
            p("gl_win_arched", 11, 5),
            p("gl_sign_civic_2x1", 5, 6),
            p("gl_awning_red_2x1", 1, 7),
            p("gl_awning_red_2x1", 5, 7),
            # Customer hall windows + grand portal + mail-van sorting bay
            p("gl_win_shop_2x1", 1, 8),
            p("gl_door_civic_2x1", 5, 8),
            p("gl_door_loading_2x1", 10, 8),
        ],
    })

    # 18. Urban Post Office & Parcel Sorting Hub (10x7)
    buildings.append({
        "id": "m096_modern_postal_hub",
        "nameKo": "도심 우체국·국제택배 집배센터",
        "nameEn": "Urban Post Office & Parcel Sorting Hub",
        "category": "civic",
        "style": "gl-modern-post",
        "interior": "post_office",
        "width": 10,
        "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 2, "h": 1},
            {"x": 7, "y": 6, "w": 2, "h": 1},
        ],
        "tags": [
            "civic", "우체국", "집배센터", "국제우편", "택배", "물류",
            "post-office", "postal-hub", "parcel-sorting", "mail-depot",
        ],
        "stamps": [
            # Left customer counter block (x=0..6, y=0..7, 2-row conc deck)
            deck("gl_deck_conc", 0, 0, 6, 2),
            *wall_rows("gl_wall_civic_white", 0, 2, 7, 6, ground_row=True),
            # Right corrugated steel mail-sorting annex (x=6..10, y=1..7, 2-row steel roof)
            *sloped_roof("gl_roof_steel", 6, 1, 4, 2),
            *wall_rows("gl_wall_industrial", 6, 3, 7, 4, ground_row=True),
            # Grounded solar & HVAC on customer wing
            p("gl_prop_solar_2x1", 1, 0),
            p("gl_prop_hvac", 4, 0),
            # Facade windows, signs & red postal canopy
            p("gl_win_ribbon", 1, 3),
            p("gl_sign_civic_2x1", 2, 3),
            p("gl_win_ribbon", 4, 3),
            p("gl_win_factory_2x1", 7, 4),
            p("gl_awning_red_2x1", 1, 5),
            p("gl_awning_red_2x1", 3, 5),
            # Customer automatic door + postal window + delivery truck loading bay
            p("gl_door_terminal_2x1", 1, 6),
            p("gl_win_shop_2x1", 3, 6),
            p("gl_door_loading_2x1", 7, 6),
        ],
    })

    # 19. Diplomatic Embassy & Consulate Chancery (12x10)
    buildings.append({
        "id": "m096_diplomatic_embassy",
        "nameKo": "주재국 대사관·영사관 본관",
        "nameEn": "Diplomatic Embassy & Consulate Chancery",
        "category": "civic",
        "style": "gl-diplomatic-embassy",
        "interior": "embassy",
        "width": 12,
        "height": 10,
        "doorEvents": [
            {"x": 5, "y": 9, "w": 2, "h": 1},
            {"x": 10, "y": 9, "w": 1, "h": 1},
        ],
        "tags": [
            "civic", "대사관", "영사관", "외교관저", "비자센터", "국기",
            "embassy", "consulate", "diplomatic", "chancery", "flag-cupola",
        ],
        "stamps": [
            # Central formal sandstone chancery pavilion (x=3..9, y=0..10, 2-row sand deck)
            deck("gl_deck_sand", 3, 0, 6, 2),
            *wall_rows("gl_wall_sandstone", 3, 2, 10, 6, ground_row=True),
            # Symmetrical teal-mansard consular wings (x=0..3 & x=9..12, y=2..10)
            *sloped_roof("gl_roof_teal", 0, 2, 3, 2),
            *wall_rows("gl_wall_civic_white", 0, 4, 10, 3, ground_row=True),
            *sloped_roof("gl_roof_teal", 9, 2, 3, 2),
            *wall_rows("gl_wall_civic_white", 9, 4, 10, 3, ground_row=True),
            # Grounded diplomatic satellite dish + civic flag cupola on central 6x2 deck
            p("gl_prop_sat_dish", 4, 0),
            p("m096_crown_civic_cupola_2x2", 5, 0),
            # Upper diplomatic salon mashrabiya & arched windows
            p("gl_win_mashrabiya", 4, 3),
            p("gl_win_mashrabiya", 7, 3),
            p("gl_win_arched", 1, 5),
            p("m096_prop_courthouse_pediment_3x1", 4, 5),
            p("gl_win_arched", 10, 5),
            p("gl_win_arched", 4, 7),
            p("gl_sign_civic_2x1", 5, 7),
            p("gl_win_arched", 7, 7),
            p("gl_win_casement_lit", 1, 7),
            p("gl_win_casement_lit", 10, 7),
            # Ceremonial embassy portal + consular visa side door
            p("gl_win_shop_2x1", 1, 9),
            p("gl_door_civic_2x1", 5, 9),
            p("gl_door_apt_1x1", 10, 9),
        ],
    })

    # 20. Community Public Welfare & Health Center (11x8)
    buildings.append({
        "id": "m096_public_welfare_center",
        "nameKo": "종합사회복지관·공공보건센터",
        "nameEn": "Community Public Welfare & Health Center",
        "category": "civic",
        "style": "gl-welfare-center",
        "interior": "welfare_center",
        "width": 11,
        "height": 8,
        "doorEvents": [
            {"x": 2, "y": 7, "w": 2, "h": 1},
            {"x": 8, "y": 7, "w": 1, "h": 1},
        ],
        "tags": [
            "civic", "사회복지관", "공공보건소", "복지센터", "주민복지", "보건센터",
            "welfare-center", "public-health", "community-center", "social-services",
        ],
        "stamps": [
            # Left bright public welfare hall (x=0..7, y=0..8, 2-row conc deck)
            deck("gl_deck_conc", 0, 0, 7, 2),
            *wall_rows("gl_wall_civic_white", 0, 2, 8, 7, ground_row=True),
            # Right warm terracotta-roofed public health & childcare annex (x=7..11, y=2..8)
            *sloped_roof("gl_roof_terra", 7, 2, 4, 2),
            *wall_rows("gl_wall_sandstone", 7, 4, 8, 4, ground_row=True),
            # Grounded rooftop solar + skylight + HVAC
            p("gl_prop_solar_2x1", 1, 0),
            p("gl_prop_skylight_2x1", 4, 0),
            # Facade windows, civic & public-health badges
            *[p("gl_win_ribbon", x, 3) for x in (1, 2, 4, 5)],
            p("gl_sign_civic_2x1", 2, 5),
            p("gl_win_casement_lit", 5, 5),
            p("gl_sign_hospital_1x1", 8, 5),
            p("gl_win_casement_lit", 9, 5),
            p("gl_awning_teal_2x1", 2, 6),
            # Main accessible automatic welfare hall entrance + health annex door
            p("gl_door_terminal_2x1", 2, 7),
            p("gl_win_shop_2x1", 4, 7),
            p("gl_door_apt_1x1", 8, 7),
            p("gl_win_casement_lit", 9, 7),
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
