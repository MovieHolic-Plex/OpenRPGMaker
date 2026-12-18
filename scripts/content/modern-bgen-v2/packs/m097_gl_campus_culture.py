"""Pack `m097_gl_campus_culture` — 글로벌 대학 캠퍼스·연구소·도서관·현대 미술관·오페라극장·천문대·컨벤션센터 20종 (Global Modern 2,000).

Generates 6 bespoke 16px modular architectural parts (`m097_*`) into:
  tiledata/modern-city/global2000/packs/m097_gl_campus_culture/parts/
and compiles 20 distinct global university lecture halls, science research institutes,
public libraries, contemporary art museums, opera/concert halls, astronomical
observatories, planetariums, and convention centers via `build_modern_pack(...)` into:
  tiledata/modern-city/global2000/packs/m097_gl_campus_culture/

Strict guarantees:
  - Locked `fable-city.json` palette (pv=0, av=0, #000000=0px, dark0Ratio<=0.32, pixelDiff=0)
  - Single 8-connected component on every bespoke architectural part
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

PACK_ID = "m097_gl_campus_culture"
PACK_CODE = "m097"
REGION = "global"
PACK_TITLE = "글로벌 대학 캠퍼스·연구소·도서관·현대 미술관·오페라극장·천문대·컨벤션센터 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# Strict Single-Component Verifier for Bespoke Parts
# ---------------------------------------------------------------------------

def _assert_single_8conn(im: Image.Image, label: str) -> None:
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
# 6 Bespoke Architectural Modular Parts (`m097_*`)
# ---------------------------------------------------------------------------

def make_m097_prop_observatory_dome_3x2() -> Image.Image:
    """48x32 White astronomical observatory telescope dome on grounded azimuth drum."""
    im = Image.new("RGBA", (48, 32), TRANSPARENT)
    st_out = rc("steel", 1)
    st_dk = rc("steel", 2)
    st_md = rc("steel", 4)
    st_hi = rc("steel", 6)
    cw_lo = rc("coolwhite", 1)
    cw_md = rc("coolwhite", 3)
    cw_hi = rc("coolwhite", 4)
    cw_top = rc("coolwhite", 5)
    wh_hi = rc("white", 5)
    wh_top = rc("white", 6)
    cn_lo = rc("concrete", 2)
    cn_md = rc("concrete", 4)
    cn_hi = rc("concrete", 6)
    gl_dk = rc("glass", 1)
    gl_md = rc("glass", 3)
    gl_hi = rc("glass", 5)
    gl_lt = rc("glass", 6)
    nv_dk = rc("navy", 1)

    cx = 23.5
    cy = 23.0
    rx_o, ry_o = 20.0, 21.5

    # 1. Hemispherical white/aluminum dome shell (y=1..24)
    for y in range(1, 24):
        dy = (y - cy) / ry_o
        if abs(dy) > 1.0:
            continue
        half_w = rx_o * math.sqrt(max(0.0, 1.0 - dy * dy))
        x0 = max(3, int(math.floor(cx - half_w)))
        x1 = min(45, int(math.ceil(cx + half_w)))
        for x in range(x0, x1):
            nx = (x - cx) / max(1.0, half_w)
            dist = math.hypot((x - cx) / rx_o, dy)
            if dist > 0.92 or y == 1 or x == x0 or x == x1 - 1:
                col = st_out
            else:
                # 3/4 upper-left specular lighting + meridional rib seams
                rib = abs(nx + 0.52) < 0.05 or abs(nx - 0.52) < 0.05
                if rib:
                    col = cw_md if nx < 0.2 else cw_lo
                elif nx < -0.35 and dy < -0.25:
                    col = wh_top
                elif nx < 0.15 and dy < -0.1:
                    col = wh_hi
                elif nx < 0.55:
                    col = cw_top if dy < -0.35 else cw_hi
                else:
                    col = cw_md if dy < -0.2 else cw_lo
            _set(im, x, y, col)

    # 2. Recessed rotating telescope shutter slit & optical barrel (x=20..28, y=2..23)
    _fill(im, 20, 3, 28, 23, st_out)
    _fill(im, 21, 4, 27, 22, nv_dk)
    _fill(im, 22, 5, 26, 21, gl_dk)
    # Brushed steel shutter rails flanking the slit
    _fill(im, 19, 4, 20, 23, st_hi)
    _fill(im, 28, 4, 29, 23, st_md)
    # Angled telescope optical tube & objective lens glint peeking inside slit
    _fill(im, 22, 11, 26, 20, st_dk)
    _fill(im, 23, 12, 25, 19, st_md)
    _fill(im, 22, 9, 26, 12, st_hi)
    _fill(im, 23, 10, 25, 11, gl_hi)
    _set(im, 23, 10, gl_lt)
    # Upper shutter cap bar
    _fill(im, 21, 3, 27, 5, st_md)
    _fill(im, 21, 3, 27, 4, cw_top)

    # 3. Equatorial rotation collar ring (y=22..25)
    _fill(im, 3, 22, 45, 25, st_out)
    _fill(im, 4, 23, 44, 24, cw_top)
    _fill(im, 4, 24, 44, 25, st_md)
    for rx in range(6, 43, 6):
        _set(im, rx, 23, st_dk)

    # 4. Grounded cylindrical concrete-steel azimuth drum base (y=25..32)
    _fill(im, 4, 25, 44, 32, st_out)
    _fill(im, 5, 25, 43, 31, cn_hi)
    _fill(im, 5, 25, 15, 31, wh_top)
    _fill(im, 33, 25, 43, 31, cn_md)
    _fill(im, 5, 30, 43, 31, cn_lo)
    # Structural vertical drum fins & service vent
    for fx in (9, 15, 21, 27, 33, 39):
        _fill(im, fx, 26, fx + 1, 30, st_md)
    _fill(im, 22, 26, 26, 30, st_dk)
    _fill(im, 23, 27, 25, 29, gl_md)
    _set(im, 23, 27, gl_lt)
    # Flush bottom mounting flange
    _fill(im, 3, 31, 45, 32, st_out)
    _fill(im, 4, 31, 44, 32, st_dk)
    return im


def make_m097_prop_opera_sail_shell_4x2() -> Image.Image:
    """64x32 Sculptural triple billowing acoustic opera-hall sail roof shells."""
    im = Image.new("RGBA", (64, 32), TRANSPARENT)
    st_out = rc("steel", 1)
    st_dk = rc("steel", 2)
    st_md = rc("steel", 4)
    cw_lo = rc("coolwhite", 1)
    cw_md = rc("coolwhite", 3)
    cw_hi = rc("coolwhite", 4)
    cw_top = rc("coolwhite", 5)
    wh_hi = rc("white", 5)
    wh_top = rc("white", 6)
    cr_md = rc("cream", 4)
    cr_hi = rc("cream", 6)
    gl_dk = rc("glass", 1)
    gl_md = rc("glass", 3)
    gl_hi = rc("glass", 5)
    yl_md = rc("yellow", 3)
    yl_hi = rc("yellow", 5)
    or_md = rc("orange", 4)
    tl_md = rc("teal", 3)

    def _draw_sail(
        peak_x: int,
        peak_y: int,
        base_l: int,
        base_r: int,
        base_y: int,
        *,
        tilt: float,
    ) -> None:
        span_h = max(1, base_y - peak_y)
        for y in range(peak_y, base_y + 1):
            t = (y - peak_y) / span_h
            # Sweeping curved billow edges
            lx = int(round(peak_x - (peak_x - base_l) * (t ** 0.72) + tilt * (1.0 - t) * 2.5))
            rx = int(round(peak_x + (base_r - peak_x) * (t ** 0.85)))
            lx = max(2, lx)
            rx = min(62, rx)
            if rx <= lx:
                continue
            for x in range(lx, rx + 1):
                u = (x - lx) / max(1, rx - lx)
                if y == peak_y or x == lx or x == rx or (x == lx + 1 and t < 0.25):
                    col = st_out
                elif t > 0.42 and 0.16 <= u <= 0.74:
                    # Recessed glazed acoustic fanlight mouth under front shell rim
                    arch_t = (t - 0.42) / 0.58
                    arch_half = 0.29 * math.sqrt(max(0.0, arch_t))
                    if abs(u - 0.46) <= arch_half:
                        mullion = (x - peak_x) % 4 == 0 or y in (base_y - 4, base_y - 8)
                        if mullion:
                            col = cw_hi
                        elif y >= base_y - 5:
                            col = yl_hi if (x + y) % 3 != 0 else or_md
                        elif y >= base_y - 9:
                            col = yl_md if u < 0.52 else gl_hi
                        else:
                            col = gl_md if u < 0.5 else gl_dk
                    else:
                        col = wh_top if u < 0.28 else (cr_hi if u < 0.65 else cw_md)
                else:
                    # Ceramic tiled white/cream sail ribs
                    rib = ((x - peak_x) + int(y * 0.4)) % 5 == 0
                    if u < 0.28:
                        col = wh_top if not rib else cw_hi
                    elif u < 0.58:
                        col = wh_hi if not rib else cr_hi
                    elif u < 0.82:
                        col = cw_top if not rib else cw_md
                    else:
                        col = cw_md if not rib else cw_lo
                _set(im, x, y, col)

    # Back-left secondary acoustic shell, right recital shell, then central grand sail in front
    _draw_sail(peak_x=13, peak_y=6, base_l=3, base_r=27, base_y=26, tilt=-1.2)
    _draw_sail(peak_x=50, peak_y=7, base_l=37, base_r=61, base_y=26, tilt=1.1)
    _draw_sail(peak_x=31, peak_y=1, base_l=16, base_r=48, base_y=26, tilt=-0.4)

    # Grounded travertine & brushed-steel waterfront stage podium plinth (y=26..32)
    _fill(im, 2, 26, 62, 32, st_out)
    _fill(im, 3, 27, 61, 28, wh_top)
    _fill(im, 3, 28, 61, 30, cr_hi)
    _fill(im, 3, 30, 61, 31, cr_md)
    # Recessed gallery terrace glazing accents along podium
    for gx in range(7, 56, 8):
        _fill(im, gx, 28, gx + 4, 30, tl_md)
        _fill(im, gx + 1, 28, gx + 3, 29, gl_hi)
    _fill(im, 3, 31, 61, 32, st_dk)
    return im


def make_m097_prop_museum_sawtooth_3x2() -> Image.Image:
    """48x32 Contemporary art museum stepped sawtooth northlight glass gallery roof."""
    im = Image.new("RGBA", (48, 32), TRANSPARENT)
    st_out = rc("steel", 1)
    st_dk = rc("steel", 2)
    st_md = rc("steel", 4)
    st_hi = rc("steel", 6)
    cw_lo = rc("coolwhite", 1)
    cw_md = rc("coolwhite", 3)
    cw_hi = rc("coolwhite", 4)
    cw_top = rc("coolwhite", 5)
    wh_hi = rc("white", 5)
    wh_top = rc("white", 6)
    gl_dk = rc("glass", 1)
    gl_md = rc("glass", 3)
    gl_hi = rc("glass", 5)
    gl_lt = rc("glass", 6)
    tl_md = rc("teal", 3)

    # 1. Three rhythmic northlight sawtooth bays across x=3..45 (each 14px wide, y=4..23)
    for b_idx in range(3):
        bx0 = 3 + b_idx * 14
        bx1 = bx0 + 14
        # Sloped roof ridge peaks at left-ish edge (bx0+4, y=4) descending to right valley (bx1, y=21)
        for y in range(4, 23):
            t = (y - 4) / 18.0
            # Left glazed northlight monitor face (slightly canted)
            lx = bx0 + max(0, int(round(3 * (1.0 - t))))
            # Right solid white acoustic roof back slope
            rx = min(bx1, bx0 + 5 + int(round(9.5 * t)))
            _set(im, lx, y, st_out)
            _set(im, rx, y, st_out)
            glass_split = lx + max(2, int(round(5.0 * (0.4 + 0.6 * t))))
            for x in range(lx + 1, rx):
                if y == 4:
                    col = wh_top
                elif x < glass_split:
                    # Luminous northlight glazing with vertical aluminum mullions
                    if (x - lx) % 3 == 0:
                        col = cw_hi
                    elif y < 9:
                        col = gl_lt if (x + y) % 2 == 0 else gl_hi
                    elif y < 16:
                        col = gl_hi if (x - lx) % 3 == 1 else gl_md
                    else:
                        col = tl_md if (x + y) % 2 == 0 else gl_dk
                elif x == glass_split:
                    col = st_md
                else:
                    # Crisp sunlit white architectural aluminum roof baffle
                    seam = (y - 4) % 4 == 0
                    if y < 10:
                        col = cw_hi if seam else wh_top
                    elif y < 17:
                        col = cw_md if seam else wh_hi
                    else:
                        col = cw_lo if seam else cw_top
                _set(im, x, y, col)
        # Top cap highlight on each sawtooth ridge
        _fill(im, bx0 + 3, 4, bx0 + 7, 5, st_out)
        _fill(im, bx0 + 4, 5, bx0 + 6, 6, wh_top)

    # 2. Grounded architectural gallery cornice & concrete curb plinth (y=22..32)
    _fill(im, 2, 22, 46, 32, st_out)
    _fill(im, 3, 23, 45, 24, wh_top)
    _fill(im, 3, 24, 45, 25, cw_hi)
    _fill(im, 3, 25, 45, 30, cw_md)
    # Recessed dark shadow reveal + brushed-steel acoustic louvers
    for lx in (6, 17, 28, 39):
        _fill(im, lx, 26, lx + 4, 29, st_dk)
        _fill(im, lx + 1, 26, lx + 3, 27, st_hi)
        _fill(im, lx + 1, 28, lx + 3, 29, gl_md)
    _fill(im, 3, 30, 45, 31, cw_lo)
    _fill(im, 3, 31, 45, 32, st_dk)
    return im


def make_m097_prop_campus_clocktower_2x2() -> Image.Image:
    """32x32 Collegiate university red-brick & sandstone clocktower lantern cupola."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    st_out = rc("stone", 0)
    st_lo = rc("stone", 2)
    st_md = rc("stone", 4)
    tl_out = rc("teal", 0)
    tl_dk = rc("teal", 1)
    tl_lo = rc("teal", 2)
    tl_md = rc("teal", 4)
    tl_hi = rc("teal", 5)
    br_dk = rc("brick", 1)
    br_lo = rc("brick", 2)
    br_md = rc("brick", 4)
    br_hi = rc("brick", 5)
    cr_lo = rc("cream", 2)
    cr_md = rc("cream", 4)
    cr_hi = rc("cream", 6)
    wh_top = rc("white", 6)
    yl_md = rc("yellow", 3)
    yl_hi = rc("yellow", 5)
    nv_dk = rc("navy", 1)

    # 1. Brass spire finial & cupola peak (y=0..4)
    _fill(im, 15, 0, 17, 4, st_out)
    _set(im, 15, 0, yl_hi)
    _set(im, 16, 1, yl_md)
    _fill(im, 14, 2, 18, 4, yl_md)
    _fill(im, 15, 2, 17, 3, yl_hi)

    # 2. Steep oxidized copper-teal collegiate pyramidal cupola roof (y=4..12)
    for y in range(4, 12):
        half = 2 + int(round((y - 4) * 1.45))
        x0 = max(3, 16 - half)
        x1 = min(29, 16 + half)
        _fill(im, x0, y, x1, y + 1, tl_out)
        for x in range(x0 + 1, x1 - 1):
            seam = (x == 15 or x == 16)
            if seam:
                col = cr_hi if y < 10 else tl_hi
            elif x < 14:
                col = tl_hi if (x + y) % 3 != 0 else tl_md
            elif x < 19:
                col = tl_md
            else:
                col = tl_lo if y < 10 else tl_dk
            _set(im, x, y, col)

    # 3. Carved sandstone cornice collar (y=12..14)
    _fill(im, 4, 12, 28, 14, st_out)
    _fill(im, 5, 12, 27, 13, wh_top)
    _fill(im, 5, 13, 27, 14, cr_hi)

    # 4. Red-brick clock chamber with cream limestone corner quoins (y=14..26)
    _fill(im, 5, 14, 27, 26, st_out)
    for y in range(14, 26):
        for x in range(6, 26):
            # Brick bond pattern
            mortar = (y % 2 == 0 and (x + (y // 2) * 2) % 4 == 0)
            if x < 15:
                col = br_md if mortar else br_hi
            else:
                col = br_lo if mortar else br_md
            _set(im, x, y, col)
    # Sandstone corner quoins
    for qy in (14, 17, 20, 23):
        _fill(im, 6, qy, 8, qy + 2, cr_hi)
        _fill(im, 24, qy, 26, qy + 2, cr_md)
        _set(im, 6, qy, wh_top)

    # 5. Illuminated circular collegiate clock face (x=11..21, y=15..25)
    _fill(im, 12, 15, 20, 25, st_out)
    _fill(im, 11, 16, 21, 24, st_out)
    _fill(im, 12, 16, 20, 24, wh_top)
    _fill(im, 12, 16, 20, 17, cr_md)
    # Brass hour markers + 10:10 clock hands
    for tx, ty in ((15, 16), (16, 16), (15, 23), (16, 23), (12, 19), (19, 19)):
        _set(im, tx, ty, yl_md)
    _set(im, 15, 19, nv_dk)
    _set(im, 16, 19, nv_dk)
    _set(im, 14, 18, nv_dk)
    _set(im, 13, 17, nv_dk)
    _set(im, 17, 18, nv_dk)
    _set(im, 18, 17, nv_dk)

    # 6. Grounded sandstone & brick base plinth balustrade (y=26..32)
    _fill(im, 3, 26, 29, 32, st_out)
    _fill(im, 4, 26, 28, 27, wh_top)
    _fill(im, 4, 27, 28, 30, cr_hi)
    for bx in (7, 11, 15, 19, 23):
        _fill(im, bx, 27, bx + 2, 30, br_dk)
        _set(im, bx, 28, st_md)
    _fill(im, 4, 30, 28, 31, st_lo)
    _fill(im, 4, 31, 28, 32, cr_lo)
    return im


def make_m097_win_library_cantilever_2x1() -> Image.Image:
    """32x16 Modern glass library cantilevered reading bay window."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("steel", 1)
    st_dk = rc("steel", 2)
    st_md = rc("steel", 4)
    cw_hi = rc("coolwhite", 4)
    cw_top = rc("coolwhite", 5)
    wh_top = rc("white", 6)
    gl_dk = rc("glass", 1)
    gl_md = rc("glass", 3)
    gl_hi = rc("glass", 5)
    gl_lt = rc("glass", 6)
    cd_lo = rc("cedar", 2)
    cd_md = rc("cedar", 4)
    yl_md = rc("yellow", 3)
    yl_hi = rc("yellow", 5)
    or_md = rc("orange", 4)
    tl_md = rc("teal", 3)

    # Projecting architectural cantilever frame (x=1..31, y=1..15)
    _fill(im, 1, 1, 31, 15, st_out)
    _fill(im, 2, 2, 30, 13, cw_top)
    _fill(im, 2, 2, 30, 3, wh_top)

    # Recessed tall glazed reading-bay cavity (x=3..29, y=3..12)
    _fill(im, 3, 3, 29, 12, gl_dk)
    _fill(im, 4, 4, 28, 11, gl_md)
    # Warm timber reading-room soffit & glowing desk lamps / bookshelves inside
    _fill(im, 4, 3, 28, 4, cd_md)
    _fill(im, 5, 8, 10, 11, cd_lo)
    _fill(im, 6, 8, 9, 10, yl_hi)
    _fill(im, 13, 8, 19, 11, cd_lo)
    _fill(im, 14, 9, 18, 11, or_md)
    _fill(im, 15, 7, 17, 9, yl_hi)
    _fill(im, 22, 8, 27, 11, cd_lo)
    _fill(im, 23, 8, 25, 10, tl_md)
    _fill(im, 25, 9, 27, 10, yl_md)

    # Sleek vertical aluminum mullions + crisp diagonal daylight reflections
    for mx in (11, 20):
        _fill(im, mx, 3, mx + 1, 12, cw_hi)
    for gx, gy in ((5, 5), (6, 4), (7, 5), (13, 5), (14, 4), (22, 5), (23, 4), (24, 5)):
        _set(im, gx, gy, gl_lt if (gx + gy) % 2 == 0 else gl_hi)

    # Projecting cantilevered white/steel soffit sill ledge (y=12..15)
    _fill(im, 1, 12, 31, 15, st_out)
    _fill(im, 2, 12, 30, 13, wh_top)
    _fill(im, 2, 13, 30, 14, st_md)
    _fill(im, 3, 14, 29, 15, st_dk)
    return im


def make_m097_door_convention_portico_3x1() -> Image.Image:
    """48x16 Convention-center / museum grand cantilevered glazed entrance portico."""
    im = Image.new("RGBA", (48, 16), TRANSPARENT)
    st_out = rc("steel", 1)
    st_dk = rc("steel", 2)
    st_md = rc("steel", 4)
    cw_lo = rc("coolwhite", 2)
    cw_hi = rc("coolwhite", 4)
    cw_top = rc("coolwhite", 5)
    wh_top = rc("white", 6)
    gl_dk = rc("glass", 1)
    gl_md = rc("glass", 3)
    gl_hi = rc("glass", 5)
    gl_lt = rc("glass", 6)
    yl_md = rc("yellow", 3)
    yl_hi = rc("yellow", 5)
    or_md = rc("orange", 4)
    cr_hi = rc("cream", 6)

    # 1. Bold cantilevered brushed-steel & white entrance canopy (y=0..4)
    _fill(im, 0, 0, 48, 4, st_out)
    _fill(im, 1, 1, 47, 2, wh_top)
    _fill(im, 1, 2, 47, 3, cw_top)
    _fill(im, 1, 3, 47, 4, st_dk)
    # Recessed warm soffit downlights along underside of canopy
    for lx in (6, 15, 24, 33, 41):
        _set(im, lx, 3, yl_hi)
        _set(im, lx + 1, 3, or_md)

    # 2. Glazed foyer bays & grand central double automatic lobby doors (y=4..14)
    _fill(im, 1, 4, 47, 15, st_out)
    # Left & right sidelight glass bays (x=4..14 and x=34..44)
    for bx0, bx1 in ((4, 14), (34, 44)):
        _fill(im, bx0, 4, bx1, 14, gl_dk)
        _fill(im, bx0 + 1, 5, bx1 - 1, 13, gl_md)
        _fill(im, bx0 + 1, 5, bx1 - 1, 7, gl_hi)
        # Diagonal glass catchlight & aluminum transom
        _fill(im, bx0 + 1, 8, bx1 - 1, 9, cw_hi)
        _set(im, bx0 + 2, 6, gl_lt)
        _set(im, bx0 + 3, 5, gl_lt)
        _set(im, bx0 + 5, 10, gl_hi)
    # Central warm backlit grand atrium doors (x=16..32)
    _fill(im, 16, 4, 32, 14, gl_dk)
    _fill(im, 17, 5, 31, 14, yl_md)
    _fill(im, 18, 5, 30, 12, yl_hi)
    _fill(im, 18, 10, 30, 14, or_md)
    # Bright lobby chandelier/ceiling strip inside foyer
    _fill(im, 19, 5, 29, 7, cr_hi)
    # Crisp central door divider + horizontal push-bars
    _fill(im, 23, 4, 25, 14, st_dk)
    _fill(im, 24, 4, 25, 14, cw_hi)
    _fill(im, 18, 9, 23, 10, cw_top)
    _fill(im, 25, 9, 30, 10, cw_top)

    # Four sleek brushed-steel portico columns
    for cx in (2, 14, 32, 44):
        _fill(im, cx, 4, cx + 2, 14, cw_top if cx < 24 else cw_hi)
        _fill(im, cx, 4, cx + 1, 14, wh_top if cx < 24 else cw_top)

    # 3. Grounded wide granite plaza entrance steps (y=14..16, flush to bottom)
    _fill(im, 1, 14, 47, 16, st_out)
    _fill(im, 2, 14, 46, 15, wh_top)
    _fill(im, 2, 15, 46, 16, cw_lo)
    for sx in (10, 24, 38):
        _set(im, sx, 15, st_md)
    return im


def build_bespoke_parts() -> list[Path]:
    creators = {
        "m097_prop_observatory_dome_3x2": make_m097_prop_observatory_dome_3x2,
        "m097_prop_opera_sail_shell_4x2": make_m097_prop_opera_sail_shell_4x2,
        "m097_prop_museum_sawtooth_3x2": make_m097_prop_museum_sawtooth_3x2,
        "m097_prop_campus_clocktower_2x2": make_m097_prop_campus_clocktower_2x2,
        "m097_win_library_cantilever_2x1": make_m097_win_library_cantilever_2x1,
        "m097_door_convention_portico_3x1": make_m097_door_convention_portico_3x1,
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
# 20 Distinct Global University Campus, Research Institute, Library,
# Contemporary Art Museum, Opera/Concert Hall, Observatory, Planetarium &
# Convention Center Buildings
# ---------------------------------------------------------------------------

def build_specs() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. University Main Clocktower Hall (14x11)
    buildings.append({
        "id": "m097_university_clocktower_hall",
        "nameKo": "글로벌 종합대학 본관 시계탑",
        "nameEn": "University Main Clocktower Hall",
        "category": "education",
        "style": "gl-collegiate-clocktower",
        "interior": "university_hall",
        "width": 14,
        "height": 11,
        "doorEvents": [
            {"x": 1, "y": 10, "w": 2, "h": 1},
            {"x": 6, "y": 10, "w": 2, "h": 1},
            {"x": 11, "y": 10, "w": 2, "h": 1},
        ],
        "tags": [
            "region:global", "culture", "campus", "university", "clocktower",
            "대학", "대학본관", "캠퍼스", "시계탑", "교육", "academic", "collegiate",
        ],
        "stamps": [
            # Tall central sandstone & clocktower block (x=4..10, y=0..11)
            deck("gl_deck_sand", 4, 0, 6, 3),
            *wall_rows("gl_wall_sandstone", 4, 3, 11, 6, ground_row=True),
            # Symmetrical terracotta-roofed collegiate wings (x=0..4 and x=10..14, y=2..11)
            *sloped_roof("gl_roof_terra", 0, 2, 4, 2),
            *wall_rows("gl_wall_sandstone", 0, 4, 11, 4, ground_row=True),
            *sloped_roof("gl_roof_terra", 10, 2, 4, 2),
            *wall_rows("gl_wall_sandstone", 10, 4, 11, 4, ground_row=True),
            # Grounded collegiate red-brick clocktower cupola centered on deck
            p("m097_prop_campus_clocktower_2x2", 6, 0),
            # Arched academic windows across upper stories
            *[p("gl_win_arched", x, 4) for x in (5, 6, 7, 8)],
            p("gl_win_arched", 1, 5),
            p("gl_win_arched", 2, 5),
            p("gl_win_arched", 11, 5),
            p("gl_win_arched", 12, 5),
            p("m097_win_library_cantilever_2x1", 5, 6),
            p("m097_win_library_cantilever_2x1", 7, 6),
            p("gl_win_casement_lit", 1, 7),
            p("gl_win_casement_lit", 2, 7),
            p("gl_win_casement_lit", 11, 7),
            p("gl_win_casement_lit", 12, 7),
            p("gl_sign_civic_2x1", 6, 8),
            # Triple ground-floor campus portals
            p("gl_door_civic_2x1", 1, 10),
            p("gl_win_arched", 4, 10),
            p("gl_door_civic_2x1", 6, 10),
            p("gl_win_arched", 9, 10),
            p("gl_door_civic_2x1", 11, 10),
        ],
    })

    # 2. University Tiered Lecture Hall (12x8)
    buildings.append({
        "id": "m097_tiered_lecture_hall",
        "nameKo": "대학 계단식 대강당·강의동",
        "nameEn": "University Tiered Lecture Hall",
        "category": "education",
        "style": "gl-modern-lecture-hall",
        "interior": "lecture_hall",
        "width": 12,
        "height": 8,
        "doorEvents": [
            {"x": 2, "y": 7, "w": 3, "h": 1},
            {"x": 9, "y": 7, "w": 2, "h": 1},
        ],
        "tags": [
            "region:global", "culture", "campus", "lecture-hall", "auditorium",
            "강의동", "대강당", "계단식강의실", "대학", "캠퍼스", "university",
        ],
        "stamps": [
            # Main auditorium volume (x=0..8, y=0..8)
            deck("gl_deck_conc", 0, 0, 8, 2),
            *wall_rows("gl_wall_civic_white", 0, 2, 8, 8, ground_row=True),
            # Stepped glass foyer annex (x=8..12, y=2..8)
            deck("gl_deck_steel", 8, 2, 4, 2),
            *wall_rows("gl_wall_glass_dubai", 8, 4, 8, 4, ground_row=True),
            # Grounded sawtooth daylight roof & skylight on main auditorium roof
            p("m097_prop_museum_sawtooth_3x2", 1, 0),
            p("gl_prop_skylight_2x1", 5, 0),
            p("gl_prop_hvac", 10, 2),
            # Ribbon & cantilevered reading gallery windows
            *[p("gl_win_ribbon", x, 3) for x in (1, 2, 3, 4, 5, 6)],
            p("m097_win_library_cantilever_2x1", 1, 5),
            p("m097_win_library_cantilever_2x1", 4, 5),
            p("gl_sign_civic_2x1", 9, 5),
            # Grand glazed lecture portico + glass atrium entry
            p("m097_door_convention_portico_3x1", 2, 7),
            p("gl_win_shop_2x1", 5, 7),
            p("gl_door_terminal_2x1", 9, 7),
        ],
    })

    # 3. Engineering & Architecture Faculty Building (11x10)
    buildings.append({
        "id": "m097_engineering_faculty_building",
        "nameKo": "공과대학·건축학부 스튜디오동",
        "nameEn": "Engineering & Architecture Faculty Building",
        "category": "education",
        "style": "gl-brutalist-campus",
        "interior": "engineering_lab",
        "width": 11,
        "height": 10,
        "doorEvents": [
            {"x": 2, "y": 9, "w": 2, "h": 1},
            {"x": 8, "y": 9, "w": 2, "h": 1},
        ],
        "tags": [
            "region:global", "culture", "campus", "engineering", "architecture-school",
            "공과대학", "공학관", "건축학부", "스튜디오", "캠퍼스", "university",
        ],
        "stamps": [
            # Tall precast concrete faculty block (x=0..7, y=0..10)
            deck("gl_deck_conc", 0, 0, 7, 2),
            *wall_rows("gl_wall_panelka", 0, 2, 7, 7, ground_row=False),
            *wall_rows("gl_wall_civic_white", 0, 7, 10, 7, ground_row=True),
            # Low glass design-studio wing (x=7..11, y=3..10)
            deck("gl_deck_steel", 7, 3, 4, 2),
            *wall_rows("gl_wall_glass_dubai", 7, 5, 10, 4, ground_row=True),
            # Grounded solar, satellite dish, HVAC & skylight props
            p("gl_prop_solar_2x1", 1, 0),
            p("gl_prop_sat_dish", 4, 0),
            p("gl_prop_hvac", 5, 0),
            p("gl_prop_skylight_2x1", 8, 3),
            # Multi-floor studio & lab windows
            p("gl_win_factory_2x1", 1, 3),
            p("gl_win_factory_2x1", 4, 3),
            p("m097_win_library_cantilever_2x1", 1, 5),
            p("m097_win_library_cantilever_2x1", 4, 5),
            p("gl_win_ribbon", 8, 6),
            p("gl_win_ribbon", 9, 6),
            p("gl_sign_civic_2x1", 2, 7),
            p("gl_awning_blue_2x1", 8, 8),
            # Twin faculty entrances
            p("gl_door_terminal_2x1", 2, 9),
            p("gl_win_shop_2x1", 4, 9),
            p("gl_door_civic_2x1", 8, 9),
        ],
    })

    # 4. Campus Student Union Pavilion (10x7)
    buildings.append({
        "id": "m097_campus_student_union",
        "nameKo": "대학 학생회관·캠퍼스 라운지",
        "nameEn": "Campus Student Union Pavilion",
        "category": "education",
        "style": "gl-campus-pavilion",
        "interior": "student_union",
        "width": 10,
        "height": 7,
        "doorEvents": [{"x": 4, "y": 6, "w": 2, "h": 1}],
        "tags": [
            "region:global", "culture", "campus", "student-union", "pavilion",
            "학생회관", "캠퍼스라운지", "세미나실", "대학", "university",
        ],
        "stamps": [
            *sloped_roof("gl_roof_teal", 0, 0, 10, 2),
            *wall_rows("gl_wall_sandstone", 0, 2, 5, 10, ground_row=False),
            *wall_rows("gl_wall_civic_white", 0, 5, 7, 10, ground_row=True),
            p("m097_win_library_cantilever_2x1", 1, 3),
            p("gl_sign_civic_2x1", 4, 3),
            p("m097_win_library_cantilever_2x1", 7, 3),
            p("gl_awning_teal_2x1", 1, 5),
            p("gl_awning_teal_2x1", 7, 5),
            p("gl_win_shop_2x1", 1, 6),
            p("gl_door_civic_2x1", 4, 6),
            p("gl_win_shop_2x1", 7, 6),
        ],
    })

    # 5. Biotech & Life Sciences Research Institute (13x11)
    buildings.append({
        "id": "m097_biotech_research_institute",
        "nameKo": "첨단 생명과학·바이오 연구소",
        "nameEn": "Biotech & Life Sciences Research Institute",
        "category": "research",
        "style": "gl-biotech-campus",
        "interior": "research_lab",
        "width": 13,
        "height": 11,
        "doorEvents": [
            {"x": 1, "y": 10, "w": 2, "h": 1},
            {"x": 5, "y": 10, "w": 3, "h": 1},
            {"x": 10, "y": 10, "w": 2, "h": 1},
        ],
        "tags": [
            "region:global", "culture", "campus", "research-institute", "biotech", "laboratory",
            "연구소", "생명과학", "바이오연구소", "과학원", "science", "lab",
        ],
        "stamps": [
            # Elevated central glass research atrium (x=4..9, y=0..11)
            deck("gl_deck_steel", 4, 0, 5, 3),
            *wall_rows("gl_wall_glass_dubai", 4, 3, 11, 5, ground_row=True),
            # Flanking cleanroom white precast lab wings (x=0..4 and x=9..13, y=2..11)
            deck("gl_deck_conc", 0, 2, 4, 2),
            *wall_rows("gl_wall_civic_white", 0, 4, 11, 4, ground_row=True),
            deck("gl_deck_conc", 9, 2, 4, 2),
            *wall_rows("gl_wall_civic_white", 9, 4, 11, 4, ground_row=True),
            # Grounded cleanroom penthouse, cooling tower, solar & antenna
            p("gl_prop_penthouse_2x2", 5, 0),
            p("gl_prop_antenna", 7, 0),
            p("gl_prop_cooling_tower_2x2", 1, 2),
            p("gl_prop_solar_2x1", 10, 2),
            # Lab windows & signage
            p("gl_win_ribbon", 1, 5),
            p("gl_win_ribbon", 2, 5),
            p("gl_win_ribbon", 10, 5),
            p("gl_win_ribbon", 11, 5),
            p("gl_win_factory_2x1", 1, 7),
            p("gl_win_factory_2x1", 10, 7),
            p("gl_sign_civic_2x1", 5, 8),
            # Service freight bay, grand glass research portico, east staff entrance
            p("gl_door_loading_2x1", 1, 10),
            p("m097_door_convention_portico_3x1", 5, 10),
            p("gl_door_terminal_2x1", 10, 10),
        ],
    })

    # 6. Robotics & AI Research Center (10x9)
    buildings.append({
        "id": "m097_robotics_ai_lab",
        "nameKo": "로보틱스·인공지능 첨단 연구센터",
        "nameEn": "Robotics & AI Research Center",
        "category": "research",
        "style": "gl-hightech-lab",
        "interior": "robotics_lab",
        "width": 10,
        "height": 9,
        "doorEvents": [
            {"x": 2, "y": 8, "w": 2, "h": 1},
            {"x": 6, "y": 8, "w": 2, "h": 1},
        ],
        "tags": [
            "region:global", "culture", "campus", "research-institute", "robotics", "ai-lab",
            "로보틱스", "인공지능연구소", "첨단연구소", "과학기술원", "science", "tech",
        ],
        "stamps": [
            deck("gl_deck_steel", 0, 0, 10, 2),
            *wall_rows("gl_wall_glass_dubai", 0, 2, 6, 10, ground_row=False),
            *wall_rows("gl_wall_industrial", 0, 6, 9, 10, ground_row=True),
            # Rooftop telemetry dish, solar array & communications mast
            p("gl_prop_sat_dish", 1, 0),
            p("gl_prop_solar_2x1", 3, 0),
            p("gl_prop_solar_2x1", 6, 0),
            p("gl_prop_antenna", 8, 0),
            # Cantilevered observation bays & lab ribbon windows
            p("m097_win_library_cantilever_2x1", 1, 3),
            p("m097_win_library_cantilever_2x1", 4, 3),
            p("m097_win_library_cantilever_2x1", 7, 3),
            p("gl_sign_civic_2x1", 4, 6),
            # Main glass lobby + robotic test-bay service gate
            p("gl_door_terminal_2x1", 2, 8),
            p("gl_door_loading_2x1", 6, 8),
        ],
    })

    # 7. Marine & Climate Science Institute (12x8)
    buildings.append({
        "id": "m097_climate_marine_institute",
        "nameKo": "기후·해양 환경과학연구소",
        "nameEn": "Marine & Climate Science Institute",
        "category": "research",
        "style": "gl-climate-station",
        "interior": "science_institute",
        "width": 12,
        "height": 8,
        "doorEvents": [
            {"x": 2, "y": 7, "w": 3, "h": 1},
            {"x": 9, "y": 7, "w": 2, "h": 1},
        ],
        "tags": [
            "region:global", "culture", "campus", "research-institute", "climate", "marine-science",
            "기후연구소", "해양연구소", "기상관측", "환경과학", "science", "radome",
        ],
        "stamps": [
            # Tall weather-radome research block (x=0..7, y=0..8)
            deck("gl_deck_conc", 0, 0, 7, 2),
            *wall_rows("gl_wall_civic_white", 0, 2, 8, 7, ground_row=True),
            # Sloped steel wet-lab annex (x=7..12, y=2..8)
            *sloped_roof("gl_roof_steel", 7, 2, 5, 2),
            *wall_rows("gl_wall_civic_white", 7, 4, 8, 5, ground_row=True),
            # Grounded weather radome + satellite telemetry dish
            p("gl_prop_dome_2x2", 2, 0),
            p("gl_prop_sat_dish", 5, 0),
            # Lab windows & reading bays
            p("m097_win_library_cantilever_2x1", 1, 3),
            p("m097_win_library_cantilever_2x1", 4, 3),
            p("gl_win_factory_2x1", 8, 5),
            p("gl_sign_civic_2x1", 2, 5),
            # Grand glazed portico + east laboratory entrance
            p("m097_door_convention_portico_3x1", 2, 7),
            p("gl_door_terminal_2x1", 9, 7),
        ],
    })

    # 8. Modern Cantilevered Central Public Library (13x10)
    buildings.append({
        "id": "m097_central_glass_library",
        "nameKo": "현대 유리 캔틸레버 중앙도서관",
        "nameEn": "Modern Cantilevered Central Public Library",
        "category": "library",
        "style": "gl-modern-library",
        "interior": "public_library",
        "width": 13,
        "height": 10,
        "doorEvents": [{"x": 5, "y": 9, "w": 3, "h": 1}],
        "tags": [
            "region:global", "culture", "campus", "library", "public-library", "reading-hall",
            "도서관", "중앙도서관", "유리도서관", "열람실", "문화시설",
        ],
        "stamps": [
            # Raised central northlight reading pavilion (x=2..11, y=0..5)
            deck("gl_deck_conc", 2, 0, 9, 2),
            *wall_rows("gl_wall_glass_dubai", 2, 2, 5, 9, ground_row=False),
            # Broad civic-white lower library podium (x=0..13, y=3..10)
            deck("gl_deck_steel", 0, 3, 2, 2),
            deck("gl_deck_steel", 11, 3, 2, 2),
            *wall_rows("gl_wall_civic_white", 0, 5, 10, 13, ground_row=True),
            # Grounded sawtooth reading-room daylight monitor & twin skylights
            p("gl_prop_skylight_2x1", 3, 0),
            p("m097_prop_museum_sawtooth_3x2", 5, 0),
            p("gl_prop_skylight_2x1", 8, 0),
            # Rhythmic cantilevered library reading bays
            p("m097_win_library_cantilever_2x1", 3, 3),
            p("m097_win_library_cantilever_2x1", 8, 3),
            p("m097_win_library_cantilever_2x1", 1, 6),
            p("m097_win_library_cantilever_2x1", 4, 6),
            p("m097_win_library_cantilever_2x1", 7, 6),
            p("m097_win_library_cantilever_2x1", 10, 6),
            p("gl_sign_civic_2x1", 5, 8),
            # Grand glazed library entrance portico + wide ground reading windows
            p("gl_win_shop_2x1", 1, 9),
            p("m097_door_convention_portico_3x1", 5, 9),
            p("gl_win_shop_2x1", 10, 9),
        ],
    })

    # 9. Collegiate Quad Academic Library (12x9)
    buildings.append({
        "id": "m097_collegiate_quad_library",
        "nameKo": "대학 교정 시계탑 학술도서관",
        "nameEn": "Collegiate Quad Academic Library",
        "category": "library",
        "style": "gl-collegiate-library",
        "interior": "university_library",
        "width": 12,
        "height": 9,
        "doorEvents": [{"x": 5, "y": 8, "w": 2, "h": 1}],
        "tags": [
            "region:global", "culture", "campus", "library", "academic-library", "clocktower",
            "학술도서관", "대학도서관", "교정도서관", "시계탑", "캠퍼스",
        ],
        "stamps": [
            # Central sandstone clocktower reading hall (x=3..9, y=0..9)
            deck("gl_deck_sand", 3, 0, 6, 2),
            *wall_rows("gl_wall_sandstone", 3, 2, 9, 6, ground_row=True),
            # Flanking copper-teal sloped reading wings (x=0..3 and x=9..12, y=2..9)
            *sloped_roof("gl_roof_teal", 0, 2, 3, 2),
            *wall_rows("gl_wall_sandstone", 0, 4, 9, 3, ground_row=True),
            *sloped_roof("gl_roof_teal", 9, 2, 3, 2),
            *wall_rows("gl_wall_sandstone", 9, 4, 9, 3, ground_row=True),
            # Grounded brick-and-limestone collegiate clocktower lantern
            p("m097_prop_campus_clocktower_2x2", 5, 0),
            # Classical arched windows + modern glazed study inserts
            *[p("gl_win_arched", x, 3) for x in (4, 5, 6, 7)],
            p("gl_win_arched", 1, 5),
            p("gl_win_arched", 10, 5),
            p("m097_win_library_cantilever_2x1", 4, 5),
            p("m097_win_library_cantilever_2x1", 6, 5),
            p("gl_win_casement_lit", 1, 7),
            p("gl_win_casement_lit", 10, 7),
            p("gl_sign_civic_2x1", 5, 7),
            # Formal collegiate stone entrance
            p("gl_win_arched", 3, 8),
            p("gl_door_civic_2x1", 5, 8),
            p("gl_win_arched", 8, 8),
        ],
    })

    # 10. Neighborhood Media & Community Library (7x6)
    buildings.append({
        "id": "m097_community_media_library",
        "nameKo": "동네 복합 미디어 도서관",
        "nameEn": "Neighborhood Media & Community Library",
        "category": "library",
        "style": "gl-community-library",
        "interior": "community_library",
        "width": 7,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
        "tags": [
            "region:global", "culture", "campus", "library", "media-center",
            "작은도서관", "미디어도서관", "동네도서관", "문화센터", "community",
        ],
        "stamps": [
            deck("gl_deck_conc", 0, 0, 7, 2),
            *wall_rows("gl_wall_civic_white", 0, 2, 6, 7, ground_row=True),
            p("gl_prop_skylight_2x1", 1, 0),
            p("gl_prop_solar_2x1", 4, 0),
            p("m097_win_library_cantilever_2x1", 1, 3),
            p("m097_win_library_cantilever_2x1", 4, 3),
            p("gl_awning_blue_2x1", 1, 4),
            p("gl_awning_blue_2x1", 4, 4),
            p("gl_door_terminal_2x1", 1, 5),
            p("gl_win_shop_2x1", 4, 5),
        ],
    })

    # 11. Contemporary Art Museum with Twin Northlight Galleries (15x10)
    buildings.append({
        "id": "m097_contemporary_art_museum",
        "nameKo": "현대미술관 노스라이트 갤러리",
        "nameEn": "Contemporary Art Museum with Northlight Galleries",
        "category": "museum",
        "style": "gl-contemporary-museum",
        "interior": "art_museum",
        "width": 15,
        "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 6, "y": 9, "w": 3, "h": 1},
            {"x": 12, "y": 9, "w": 2, "h": 1},
        ],
        "tags": [
            "region:global", "culture", "campus", "museum", "art-museum", "contemporary-art", "gallery",
            "현대미술관", "미술관", "갤러리", "전시관", "노스라이트", "문화",
        ],
        "stamps": [
            # Tall white central museum gallery hall (x=3..12, y=0..10)
            deck("gl_deck_conc", 3, 0, 9, 3),
            *wall_rows("gl_wall_civic_white", 3, 3, 10, 9, ground_row=True),
            # Flanking glazed sculpture & cafe wings (x=0..3 and x=12..15, y=3..10)
            deck("gl_deck_steel", 0, 3, 3, 2),
            *wall_rows("gl_wall_glass_dubai", 0, 5, 10, 3, ground_row=True),
            deck("gl_deck_steel", 12, 3, 3, 2),
            *wall_rows("gl_wall_glass_dubai", 12, 5, 10, 3, ground_row=True),
            # Twin sculptural sawtooth northlight gallery roofs grounded on central deck
            p("m097_prop_museum_sawtooth_3x2", 4, 0),
            p("m097_prop_museum_sawtooth_3x2", 8, 0),
            p("gl_prop_hvac", 1, 3),
            p("gl_prop_hvac", 13, 3),
            # Gallery observation bays & clean museum facade
            p("m097_win_library_cantilever_2x1", 4, 4),
            p("m097_win_library_cantilever_2x1", 9, 4),
            p("gl_win_shop_2x1", 4, 6),
            p("gl_sign_civic_2x1", 6, 6),
            p("gl_win_shop_2x1", 9, 6),
            # Grand museum glazed portico + twin sculpture-court wing portals
            p("gl_door_terminal_2x1", 1, 9),
            p("gl_win_shop_2x1", 4, 9),
            p("m097_door_convention_portico_3x1", 6, 9),
            p("gl_win_shop_2x1", 9, 9),
            p("gl_door_terminal_2x1", 12, 9),
        ],
    })

    # 12. Sculpture & Design Contemporary Gallery (9x8)
    buildings.append({
        "id": "m097_sculpture_design_gallery",
        "nameKo": "조각·현대디자인 전시 갤러리",
        "nameEn": "Sculpture & Design Contemporary Gallery",
        "category": "museum",
        "style": "gl-minimalist-gallery",
        "interior": "art_gallery",
        "width": 9,
        "height": 8,
        "doorEvents": [{"x": 3, "y": 7, "w": 3, "h": 1}],
        "tags": [
            "region:global", "culture", "campus", "museum", "gallery", "design-museum",
            "갤러리", "조각미술관", "디자인미술관", "전시실", "현대미술",
        ],
        "stamps": [
            deck("gl_deck_conc", 0, 0, 9, 2),
            *wall_rows("gl_wall_civic_white", 0, 2, 6, 9, ground_row=False),
            *wall_rows("gl_wall_glass_dubai", 0, 6, 8, 9, ground_row=True),
            p("m097_prop_museum_sawtooth_3x2", 3, 0),
            p("m097_win_library_cantilever_2x1", 1, 3),
            p("m097_win_library_cantilever_2x1", 6, 3),
            p("gl_sign_civic_2x1", 3, 5),
            p("gl_win_shop_2x1", 1, 7),
            p("m097_door_convention_portico_3x1", 3, 7),
            p("gl_win_shop_2x1", 6, 7),
        ],
    })

    # 13. National Natural History & Heritage Museum (14x10)
    buildings.append({
        "id": "m097_national_heritage_museum",
        "nameKo": "국립 자연사·문화유산 박물관",
        "nameEn": "National Natural History & Heritage Museum",
        "category": "museum",
        "style": "gl-neoclassical-museum",
        "interior": "history_museum",
        "width": 14,
        "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 6, "y": 9, "w": 2, "h": 1},
            {"x": 11, "y": 9, "w": 2, "h": 1},
        ],
        "tags": [
            "region:global", "culture", "campus", "museum", "natural-history", "heritage-museum",
            "박물관", "국립박물관", "자연사박물관", "문화유산", "돔", "문화",
        ],
        "stamps": [
            # Central rotunda & sandstone exhibition hall (x=4..10, y=0..10)
            deck("gl_deck_sand", 4, 0, 6, 3),
            *wall_rows("gl_wall_sandstone", 4, 3, 10, 6, ground_row=True),
            # Flanking oxidized-copper mansard gallery wings (x=0..4 and x=10..14, y=2..10)
            *sloped_roof("gl_roof_teal", 0, 2, 4, 2),
            *wall_rows("gl_wall_sandstone", 0, 4, 10, 4, ground_row=True),
            *sloped_roof("gl_roof_teal", 10, 2, 4, 2),
            *wall_rows("gl_wall_sandstone", 10, 4, 10, 4, ground_row=True),
            # Grounded museum rotunda dome flanked by gallery skylights
            p("gl_prop_dome_2x2", 6, 0),
            p("gl_prop_skylight_2x1", 4, 2),
            p("gl_prop_skylight_2x1", 8, 2),
            # Monumental arched museum windows
            *[p("gl_win_arched", x, 4) for x in (5, 6, 7, 8)],
            p("gl_win_arched", 1, 5),
            p("gl_win_arched", 2, 5),
            p("gl_win_arched", 11, 5),
            p("gl_win_arched", 12, 5),
            p("gl_win_mashrabiya", 5, 6),
            p("gl_win_mashrabiya", 8, 6),
            p("gl_sign_civic_2x1", 6, 7),
            # Triple civic museum portals
            p("gl_door_civic_2x1", 1, 9),
            p("gl_win_arched", 4, 9),
            p("gl_door_civic_2x1", 6, 9),
            p("gl_win_arched", 9, 9),
            p("gl_door_civic_2x1", 11, 9),
        ],
    })

    # 14. Grand Harbor Sail-Shell Opera House (16x11)
    buildings.append({
        "id": "m097_grand_harbor_opera_house",
        "nameKo": "하버 세일쉘 대형 오페라극장",
        "nameEn": "Grand Harbor Sail-Shell Opera House",
        "category": "culture",
        "style": "gl-opera-sail-landmark",
        "interior": "opera_house",
        "width": 16,
        "height": 11,
        "doorEvents": [
            {"x": 1, "y": 10, "w": 1, "h": 1},
            {"x": 4, "y": 10, "w": 3, "h": 1},
            {"x": 9, "y": 10, "w": 3, "h": 1},
            {"x": 14, "y": 10, "w": 1, "h": 1},
        ],
        "tags": [
            "region:global", "culture", "campus", "opera-house", "concert-hall", "landmark", "performing-arts",
            "오페라극장", "오페라하우스", "공연장", "해안랜드마크", "문화예술회관",
        ],
        "stamps": [
            # Tall central sculptural acoustic opera hall (x=3..13, y=0..11)
            deck("gl_deck_conc", 3, 0, 10, 3),
            *wall_rows("gl_wall_civic_white", 3, 3, 7, 10, ground_row=False),
            *wall_rows("gl_wall_glass_dubai", 3, 7, 11, 10, ground_row=True),
            # Flanking waterfront foyer terraces (x=0..3 and x=13..16, y=3..11)
            deck("gl_deck_sand", 0, 3, 3, 2),
            *wall_rows("gl_wall_sandstone", 0, 5, 11, 3, ground_row=True),
            deck("gl_deck_sand", 13, 3, 3, 2),
            *wall_rows("gl_wall_sandstone", 13, 5, 11, 3, ground_row=True),
            # Twin iconic billowing acoustic opera-hall sail shells on central deck
            p("m097_prop_opera_sail_shell_4x2", 4, 0),
            p("m097_prop_opera_sail_shell_4x2", 8, 0),
            # Upper panoramic opera promenade glazing
            p("m097_win_library_cantilever_2x1", 4, 4),
            p("m097_win_library_cantilever_2x1", 7, 4),
            p("m097_win_library_cantilever_2x1", 10, 4),
            p("gl_win_arched", 1, 6),
            p("gl_win_arched", 14, 6),
            p("gl_sign_civic_2x1", 7, 7),
            # Twin grand glazed opera porticos + side backstage/box-office doors
            p("gl_door_apt_1x1", 1, 10),
            p("m097_door_convention_portico_3x1", 4, 10),
            p("m097_door_convention_portico_3x1", 9, 10),
            p("gl_door_apt_1x1", 14, 10),
        ],
    })

    # 15. Symphony Philharmonic Concert Hall (12x10)
    buildings.append({
        "id": "m097_symphony_concert_hall",
        "nameKo": "심포니 필하모닉 콘서트홀",
        "nameEn": "Symphony Philharmonic Concert Hall",
        "category": "culture",
        "style": "gl-symphony-hall",
        "interior": "concert_hall",
        "width": 12,
        "height": 10,
        "doorEvents": [{"x": 5, "y": 9, "w": 2, "h": 1}],
        "tags": [
            "region:global", "culture", "campus", "concert-hall", "symphony", "philharmonic", "music",
            "콘서트홀", "심포니홀", "음악당", "교향악당", "공연장",
        ],
        "stamps": [
            # Elevated central acoustic hall (x=2..10, y=0..10)
            deck("gl_deck_sand", 2, 0, 8, 2),
            *wall_rows("gl_wall_sandstone", 2, 2, 7, 8, ground_row=False),
            *wall_rows("gl_wall_glass_dubai", 2, 7, 10, 8, ground_row=True),
            # Flanking stepped glass lobby boxes (x=0..2 and x=10..12, y=3..10)
            deck("gl_deck_steel", 0, 3, 2, 2),
            *wall_rows("gl_wall_civic_white", 0, 5, 10, 2, ground_row=True),
            deck("gl_deck_steel", 10, 3, 2, 2),
            *wall_rows("gl_wall_civic_white", 10, 5, 10, 2, ground_row=True),
            # Centered sculptural acoustic sail roof crown
            p("m097_prop_opera_sail_shell_4x2", 4, 0),
            # Facade glazing & golden foyer lighting
            p("m097_win_library_cantilever_2x1", 3, 3),
            p("m097_win_library_cantilever_2x1", 7, 3),
            p("gl_win_arched", 5, 5),
            p("gl_win_arched", 6, 5),
            p("gl_sign_civic_2x1", 5, 7),
            # Concert hall foyer entrance & glass display flanks
            p("gl_win_shop_2x1", 3, 9),
            p("gl_door_civic_2x1", 5, 9),
            p("gl_win_shop_2x1", 7, 9),
        ],
    })

    # 16. Chamber Theater & Performing Arts Center (10x8)
    buildings.append({
        "id": "m097_chamber_theater_center",
        "nameKo": "챔버 소극장·공연예술센터",
        "nameEn": "Chamber Theater & Performing Arts Center",
        "category": "culture",
        "style": "gl-performing-arts",
        "interior": "theater",
        "width": 10,
        "height": 8,
        "doorEvents": [{"x": 4, "y": 7, "w": 2, "h": 1}],
        "tags": [
            "region:global", "culture", "campus", "theater", "performing-arts", "opera",
            "소극장", "공연예술센터", "아트센터", "극장", "문화회관",
        ],
        "stamps": [
            deck("gl_deck_steel", 0, 0, 10, 2),
            *wall_rows("gl_wall_civic_white", 0, 2, 5, 10, ground_row=False),
            *wall_rows("gl_wall_glass_dubai", 0, 5, 8, 10, ground_row=True),
            p("m097_prop_opera_sail_shell_4x2", 3, 0),
            p("m097_win_library_cantilever_2x1", 1, 3),
            p("gl_sign_civic_2x1", 4, 3),
            p("m097_win_library_cantilever_2x1", 7, 3),
            p("gl_awning_red_2x1", 1, 6),
            p("gl_awning_red_2x1", 7, 6),
            p("gl_win_shop_2x1", 1, 7),
            p("gl_door_civic_2x1", 4, 7),
            p("gl_win_shop_2x1", 7, 7),
        ],
    })

    # 17. National Astronomical Observatory (11x11)
    buildings.append({
        "id": "m097_astronomical_observatory",
        "nameKo": "국립 천문대 주망원경 돔",
        "nameEn": "National Astronomical Observatory",
        "category": "science",
        "style": "gl-observatory-dome",
        "interior": "observatory",
        "width": 11,
        "height": 11,
        "doorEvents": [{"x": 4, "y": 10, "w": 3, "h": 1}],
        "tags": [
            "region:global", "culture", "campus", "observatory", "astronomy", "telescope-dome", "science",
            "천문대", "천문관측소", "망원경돔", "과학관", "우주관측",
        ],
        "stamps": [
            # Tall central telescope drum tower (x=3..8, y=0..11)
            deck("gl_deck_conc", 3, 0, 5, 2),
            *wall_rows("gl_wall_civic_white", 3, 2, 11, 5, ground_row=True),
            # Flanking telemetry & astrophotography control wings (x=0..3 and x=8..11, y=4..11)
            deck("gl_deck_steel", 0, 4, 3, 2),
            *wall_rows("gl_wall_panelka", 0, 6, 11, 3, ground_row=True),
            deck("gl_deck_steel", 8, 4, 3, 2),
            *wall_rows("gl_wall_panelka", 8, 6, 11, 3, ground_row=True),
            # Grounded white astronomical telescope dome + flanking dish & mast
            p("m097_prop_observatory_dome_3x2", 4, 0),
            p("gl_prop_sat_dish", 1, 4),
            p("gl_prop_antenna", 9, 4),
            # Clean observatory control-room windows (exact symmetry on x=3..8)
            p("gl_win_ribbon", 4, 4),
            p("gl_win_ribbon", 5, 4),
            p("gl_win_ribbon", 6, 4),
            p("gl_win_arched", 4, 6),
            p("gl_win_ribbon", 5, 6),
            p("gl_win_arched", 6, 6),
            p("gl_win_casement_lit", 1, 7),
            p("gl_win_casement_lit", 9, 7),
            p("gl_win_ribbon", 4, 8),
            p("gl_win_ribbon", 5, 8),
            p("gl_win_ribbon", 6, 8),
            # Grand glazed observatory visitor portico
            p("gl_win_casement", 1, 10),
            p("m097_door_convention_portico_3x1", 4, 10),
            p("gl_win_casement", 9, 10),
        ],
    })

    # 18. City Science Planetarium & Space Center (13x9)
    buildings.append({
        "id": "m097_city_science_planetarium",
        "nameKo": "시립 천체투영관·플라네타리움",
        "nameEn": "City Science Planetarium & Space Center",
        "category": "science",
        "style": "gl-planetarium-center",
        "interior": "planetarium",
        "width": 13,
        "height": 9,
        "doorEvents": [
            {"x": 1, "y": 8, "w": 2, "h": 1},
            {"x": 5, "y": 8, "w": 3, "h": 1},
            {"x": 10, "y": 8, "w": 2, "h": 1},
        ],
        "tags": [
            "region:global", "culture", "campus", "planetarium", "observatory", "science-museum", "space",
            "플라네타리움", "천체투영관", "우주과학관", "천문과학관", "과학관",
        ],
        "stamps": [
            # Raised central star-theater dome drum (x=3..10, y=0..5)
            deck("gl_deck_conc", 3, 0, 7, 2),
            *wall_rows("gl_wall_civic_white", 3, 2, 5, 7, ground_row=False),
            # Broad exhibition hall base (x=0..13, y=3..9)
            deck("gl_deck_steel", 0, 3, 3, 2),
            deck("gl_deck_steel", 10, 3, 3, 2),
            *wall_rows("gl_wall_glass_dubai", 0, 5, 9, 13, ground_row=True),
            # Grounded white planetarium dome flanked by solar arrays & skylights
            p("gl_prop_solar_2x1", 3, 0),
            p("m097_prop_observatory_dome_3x2", 5, 0),
            p("gl_prop_solar_2x1", 8, 0),
            p("gl_prop_skylight_2x1", 1, 3),
            p("gl_prop_skylight_2x1", 10, 3),
            # Space-gallery observation bays & civic emblem
            p("gl_win_ribbon", 4, 3),
            p("gl_win_ribbon", 5, 3),
            p("gl_win_ribbon", 7, 3),
            p("gl_win_ribbon", 8, 3),
            p("m097_win_library_cantilever_2x1", 1, 6),
            p("gl_win_ribbon", 5, 6),
            p("gl_win_ribbon", 6, 6),
            p("gl_win_ribbon", 7, 6),
            p("m097_win_library_cantilever_2x1", 10, 6),
            # Triple planetarium entrances
            p("gl_door_terminal_2x1", 1, 8),
            p("m097_door_convention_portico_3x1", 5, 8),
            p("gl_door_terminal_2x1", 10, 8),
        ],
    })

    # 19. International Convention & Exhibition Center (16x10)
    buildings.append({
        "id": "m097_international_convention_center",
        "nameKo": "국제 컨벤션센터·대형 전시장",
        "nameEn": "International Convention & Exhibition Center",
        "category": "civic",
        "style": "gl-convention-megahall",
        "interior": "convention_center",
        "width": 16,
        "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 5, "y": 9, "w": 3, "h": 1},
            {"x": 8, "y": 9, "w": 3, "h": 1},
            {"x": 13, "y": 9, "w": 2, "h": 1},
        ],
        "tags": [
            "region:global", "culture", "campus", "convention-center", "exhibition-hall", "expo", "congress",
            "컨벤션센터", "국제회의장", "대형전시장", "코엑스풍", "엑스포", "전시관",
        ],
        "stamps": [
            # Tall central glass congress concourse (x=4..12, y=0..10)
            deck("gl_deck_steel", 4, 0, 8, 3),
            *wall_rows("gl_wall_glass_dubai", 4, 3, 10, 8, ground_row=True),
            # Flanking long-span steel exhibition halls (x=0..4 and x=12..16, y=2..10)
            *sloped_roof("gl_roof_steel", 0, 2, 4, 2),
            *wall_rows("gl_wall_civic_white", 0, 4, 10, 4, ground_row=True),
            *sloped_roof("gl_roof_steel", 12, 2, 4, 2),
            *wall_rows("gl_wall_civic_white", 12, 4, 10, 4, ground_row=True),
            # Twin sawtooth exhibition skylight monitors grounded on central deck
            p("m097_prop_museum_sawtooth_3x2", 5, 0),
            p("m097_prop_museum_sawtooth_3x2", 8, 0),
            # Panoramic glass concourse bays & exhibition hall clerestories
            p("m097_win_library_cantilever_2x1", 5, 4),
            p("m097_win_library_cantilever_2x1", 9, 4),
            p("gl_win_factory_2x1", 1, 5),
            p("gl_win_factory_2x1", 13, 5),
            p("gl_sign_civic_2x1", 7, 6),
            p("gl_win_shop_2x1", 1, 7),
            p("gl_win_shop_2x1", 13, 7),
            # Grand dual convention porticos + flanking hall entrances
            p("gl_door_terminal_2x1", 1, 9),
            p("m097_door_convention_portico_3x1", 5, 9),
            p("m097_door_convention_portico_3x1", 8, 9),
            p("gl_door_terminal_2x1", 13, 9),
        ],
    })

    # 20. Global Expo Forum & Cultural Complex Tower (14x13)
    buildings.append({
        "id": "m097_expo_forum_cultural_tower",
        "nameKo": "글로벌 엑스포 포럼·문화복합타워",
        "nameEn": "Global Expo Forum & Cultural Complex Tower",
        "category": "civic",
        "style": "gl-expo-forum-tower",
        "interior": "convention_forum",
        "width": 14,
        "height": 13,
        "doorEvents": [
            {"x": 1, "y": 12, "w": 2, "h": 1},
            {"x": 6, "y": 12, "w": 2, "h": 1},
            {"x": 11, "y": 12, "w": 2, "h": 1},
        ],
        "tags": [
            "region:global", "culture", "campus", "convention-center", "forum", "cultural-complex", "tower",
            "엑스포포럼", "문화복합타워", "컨벤션타워", "국제포럼", "복합문화센터",
        ],
        "stamps": [
            # Setback upper international forum glass tower (x=3..11, y=0..13)
            deck("gl_deck_conc", 3, 0, 8, 3),
            *wall_rows("gl_wall_glass_dubai", 3, 3, 8, 8, ground_row=False),
            # Mid-rise full-width convention & cultural exhibition podium (x=0..14, y=6..13)
            deck("gl_deck_steel", 0, 6, 3, 2),
            deck("gl_deck_steel", 11, 6, 3, 2),
            *wall_rows("gl_wall_civic_white", 0, 8, 13, 14, ground_row=True),
            # Iconic billowing sail roof shell crowning the forum tower + skylights on podium terraces
            p("m097_prop_opera_sail_shell_4x2", 5, 0),
            p("gl_prop_skylight_2x1", 1, 6),
            p("gl_prop_skylight_2x1", 11, 6),
            # Multi-tier cantilevered sky-lounges & lecture windows
            p("m097_win_library_cantilever_2x1", 4, 4),
            p("m097_win_library_cantilever_2x1", 8, 4),
            p("gl_win_ribbon", 5, 6),
            p("gl_win_ribbon", 6, 6),
            p("gl_win_ribbon", 7, 6),
            p("gl_win_ribbon", 8, 6),
            p("m097_win_library_cantilever_2x1", 1, 9),
            p("m097_win_library_cantilever_2x1", 4, 9),
            p("m097_win_library_cantilever_2x1", 8, 9),
            p("m097_win_library_cantilever_2x1", 11, 9),
            p("gl_sign_civic_2x1", 6, 10),
            # Triple grand plaza entrances
            p("gl_door_terminal_2x1", 1, 12),
            p("gl_win_shop_2x1", 4, 12),
            p("gl_door_civic_2x1", 6, 12),
            p("gl_win_shop_2x1", 8, 12),
            p("gl_door_terminal_2x1", 11, 12),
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
