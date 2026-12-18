"""Pack `m099_gl_factories_energy` — 글로벌 스마트 공장·물류센터·발전소·데이터센터·정수장·항만 크레인 창고 20종 (Global Modern 2,000).

Generates 6 bespoke 16px industrial & infrastructure modular parts (`m099_*`) into:
  tiledata/modern-city/global2000/packs/m099_gl_factories_energy/parts/
and compiles 20 distinct global smart factories, automated logistics hubs, thermal/solar/geothermal
power plants, hyperscale data centers, water-treatment facilities, port container warehouses,
and semiconductor fabs via `build_modern_pack(...)` into:
  tiledata/modern-city/global2000/packs/m099_gl_factories_energy/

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

PACK_ID = "m099_gl_factories_energy"
PACK_CODE = "m099"
REGION = "global"
PACK_TITLE = "글로벌 스마트 공장·물류센터·발전소·데이터센터·정수장·항만 크레인 창고 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# 6 Bespoke Industrial & Infrastructure Modular Parts (`m099_*`)
# ---------------------------------------------------------------------------

def assert_single_8conn(im: Image.Image, label: str) -> None:
    """Verify every bespoke part is a single 8-connected opaque component."""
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


def make_m099_prop_cooling_stacks_3x2() -> Image.Image:
    """48x32 Industrial hyperbolic concrete cooling tower + twin aviation-striped exhaust stacks."""
    im = Image.new("RGBA", (48, 32), TRANSPARENT)
    c_out = rc("concrete", 0)
    c_dk = rc("concrete", 1)
    c_lo = rc("concrete", 2)
    c_md = rc("concrete", 4)
    c_hi = rc("concrete", 5)
    c_top = rc("concrete", 6)
    s_out = rc("steel", 1)
    s_dk = rc("steel", 2)
    s_md = rc("steel", 4)
    s_hi = rc("steel", 5)
    s_top = rc("steel", 6)
    a_dk = rc("asphalt", 1)
    a_md = rc("asphalt", 2)
    r_dk = rc("red", 2)
    r_md = rc("red", 3)
    r_hi = rc("red", 4)
    w_md = rc("white", 4)
    w_hi = rc("white", 5)
    w_top = rc("white", 6)
    cw_hi = rc("coolwhite", 4)
    cw_top = rc("coolwhite", 5)

    # 1. Grounded heavy bolted concrete machinery plinth (x=2..46, y=25..31)
    _fill(im, 2, 25, 46, 31, c_out)
    _fill(im, 3, 26, 45, 30, c_md)
    _fill(im, 3, 26, 45, 27, c_top)
    _fill(im, 3, 29, 45, 30, c_lo)
    for bx in (5, 13, 21, 29, 37, 43):
        _set(im, bx, 27, s_hi)
        _set(im, bx, 28, c_dk)

    # 2. Hyperbolic concrete cooling tower on left (x=3..24, y=3..26)
    # Profile: top lip y=4..7, waist pinches y=10..15, base flares y=16..26
    spans = [
        (4, 6, 21),
        (5, 5, 22),
        (6, 5, 22),
        (7, 6, 21),
        (8, 7, 20),
        (9, 7, 20),
        (10, 8, 19),
        (11, 8, 19),
        (12, 8, 19),
        (13, 8, 19),
        (14, 7, 20),
        (15, 7, 20),
        (16, 6, 21),
        (17, 6, 21),
        (18, 5, 22),
        (19, 5, 22),
        (20, 4, 23),
        (21, 4, 23),
        (22, 4, 23),
        (23, 3, 24),
        (24, 3, 24),
        (25, 3, 24),
    ]
    for y, x0, x1 in spans:
        _fill(im, x0, y, x1, y + 1, c_out)
        w_span = x1 - x0
        for x in range(x0 + 1, x1 - 1):
            frac = (x - x0) / max(1, w_span - 1)
            if y == 25 or y == 24:
                # Diagonal V-strut ventilation intake base band
                col = a_dk if (x + y) % 3 == 0 else c_hi if frac < 0.5 else c_lo
            elif y in (12, 18):
                # Subtle horizontal concrete pour seam ring
                col = c_hi if frac < 0.35 else c_lo if frac < 0.72 else c_dk
            else:
                if frac < 0.25:
                    col = c_top
                elif frac < 0.50:
                    col = c_hi
                elif frac < 0.76:
                    col = c_md
                else:
                    col = c_lo
            _set(im, x, y, col)

    # Top elliptical vapor throat & curled steam wisp (connected at y=3..7)
    _fill(im, 7, 5, 20, 7, a_dk)
    _fill(im, 8, 5, 19, 6, a_md)
    _fill(im, 6, 4, 21, 5, c_top)
    _fill(im, 7, 7, 20, 8, c_hi)
    # Soft connected steam puff rising from center throat (y=1..5)
    _fill(im, 10, 2, 17, 5, cw_hi)
    _fill(im, 11, 1, 16, 4, cw_top)
    _fill(im, 12, 2, 15, 3, w_top)
    _set(im, 9, 3, cw_hi)
    _set(im, 17, 3, cw_hi)

    # 3. Heavy insulated steam header manifold connecting tower to stacks (x=21..39, y=19..24)
    _fill(im, 21, 19, 39, 24, s_out)
    _fill(im, 22, 20, 38, 21, s_top)
    _fill(im, 22, 21, 38, 22, s_md)
    _fill(im, 22, 22, 38, 23, s_dk)
    for fx in (25, 31, 36):
        _fill(im, fx, 19, fx + 1, 24, s_out)

    # 4. Twin aviation-striped cylindrical exhaust stacks on right
    # Stack A (tall): x=27..35, y=1..26 ; Stack B (companion): x=37..44, y=4..26
    stack_defs = [
        (27, 35, 1),
        (37, 44, 4),
    ]
    for sx0, sx1, sy0 in stack_defs:
        _fill(im, sx0, sy0, sx1, 26, s_out)
        # Flue rim lip at top
        _fill(im, sx0 + 1, sy0, sx1 - 1, sy0 + 1, a_dk)
        _fill(im, sx0 + 1, sy0 + 1, sx1 - 1, sy0 + 2, s_top)
        # Cylindrical shaft with red-and-white aviation warning bands in upper half
        for y in range(sy0 + 2, 26):
            band_idx = (y - (sy0 + 2)) // 3
            is_red = band_idx in (0, 2)
            is_white = band_idx in (1, 3)
            for x in range(sx0 + 1, sx1 - 1):
                frac = (x - sx0) / max(1, (sx1 - sx0) - 1)
                if is_red:
                    col = r_hi if frac < 0.42 else r_md if frac < 0.75 else r_dk
                elif is_white:
                    col = w_top if frac < 0.42 else w_hi if frac < 0.75 else w_md
                else:
                    col = s_top if frac < 0.35 else s_hi if frac < 0.62 else s_md if frac < 0.84 else s_dk
                _set(im, x, y, col)
    return im


def make_m099_prop_dc_chiller_3x2() -> Image.Image:
    """48x32 Hyperscale data-center rooftop 3-fan chiller farm & louvered acoustic array."""
    im = Image.new("RGBA", (48, 32), TRANSPARENT)
    s_out = rc("steel", 1)
    s_dk = rc("steel", 2)
    s_lo = rc("steel", 3)
    s_md = rc("steel", 4)
    s_hi = rc("steel", 5)
    s_top = rc("steel", 6)
    cw_md = rc("coolwhite", 3)
    cw_hi = rc("coolwhite", 4)
    cw_top = rc("coolwhite", 5)
    a_dk = rc("asphalt", 1)
    a_md = rc("asphalt", 2)
    b_dk = rc("blue", 2)
    b_md = rc("blue", 3)
    b_hi = rc("blue", 4)
    b_lt = rc("blue", 5)
    tl_hi = rc("teal", 4)
    tl_lt = rc("teal", 5)
    or_hi = rc("orange", 4)

    # 1. Rear chilled-water blue insulated manifold pipes (x=4..44, y=2..6)
    _fill(im, 4, 2, 44, 6, s_out)
    _fill(im, 5, 3, 43, 4, b_lt)
    _fill(im, 5, 4, 43, 5, b_md)
    for vx in (10, 23, 36):
        _fill(im, vx, 2, vx + 2, 6, s_out)
        _set(im, vx, 3, s_top)
        _set(im, vx + 1, 3, b_hi)

    # 2. Main chiller housing top deck (x=2..46, y=6..21)
    _fill(im, 2, 6, 46, 31, s_out)
    _fill(im, 3, 7, 45, 20, cw_md)
    _fill(im, 3, 7, 45, 8, cw_top)
    _fill(im, 3, 8, 45, 19, cw_hi)
    # Module divider ribs between the 3 fan bays
    for mx in (17, 31):
        _fill(im, mx, 7, mx + 1, 20, s_lo)
        _fill(im, mx - 1, 7, mx, 20, cw_top)

    # 3. Three circular top-down condenser fan drums (centered at x=10, 24, 38; y=13)
    for cx in (10, 24, 38):
        cy = 13
        # Circular steel shroud ring & dark fan cavity
        for dy in range(-5, 6):
            for dx in range(-5, 6):
                d2 = dx * dx + dy * dy
                if d2 <= 25:
                    if d2 >= 18:
                        col = s_top if (dx + dy) < 0 else s_dk
                    elif d2 >= 14:
                        col = s_out
                    else:
                        col = a_dk
                    _set(im, cx + dx, cy + dy, col)
        # Crisp 4-blade propeller & center rotor hub
        for d in (-3, -2, -1, 1, 2, 3):
            _set(im, cx + d, cy, s_hi if d < 0 else s_md)
            _set(im, cx, cy + d, s_hi if d < 0 else s_md)
            if abs(d) <= 2:
                _set(im, cx + d, cy + d, s_md)
                _set(im, cx + d, cy - d, s_lo)
        _fill(im, cx - 1, cy - 1, cx + 2, cy + 2, s_out)
        _set(im, cx, cy, s_top)

    # 4. Front 3/4 beveled cornice & acoustic louver screen facade (x=2..46, y=20..30)
    _fill(im, 3, 20, 45, 21, cw_top)
    _fill(im, 3, 21, 45, 29, s_dk)
    # Horizontal acoustic intake louvers per bay
    for bx0, bx1 in ((4, 16), (18, 30), (32, 44)):
        _fill(im, bx0, 22, bx1, 28, a_dk)
        for ly in range(22, 28):
            _fill(im, bx0, ly, bx1, ly + 1, s_hi if ly % 2 == 0 else a_md)
        # Vertical grille ribs & telemetry LED cluster
        _fill(im, bx0 + 1, 22, bx0 + 2, 28, s_md)
        _fill(im, bx1 - 2, 22, bx1 - 1, 28, s_md)
        _set(im, bx0 + 1, 21, tl_lt)
        _set(im, bx0 + 2, 21, tl_hi)
    # Center control box LED accent
    _set(im, 24, 21, or_hi)
    _fill(im, 16, 21, 18, 29, s_hi)
    _fill(im, 30, 21, 32, 29, s_hi)

    # 5. Grounded steel I-beam rooftop skid rail (x=2..46, y=29..32)
    _fill(im, 2, 29, 46, 32, s_out)
    _fill(im, 3, 29, 45, 30, s_hi)
    _fill(im, 3, 30, 45, 31, s_lo)
    for px in (6, 17, 30, 41):
        _fill(im, px, 30, px + 2, 32, b_dk)
    return im


def make_m099_door_freight_dock_2x1() -> Image.Image:
    """32x16 Logistics hub twin dock-leveler roll-up freight doors with safety bollards."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    s_out = rc("steel", 1)
    s_dk = rc("steel", 2)
    s_lo = rc("steel", 3)
    s_md = rc("steel", 4)
    s_hi = rc("steel", 5)
    s_top = rc("steel", 6)
    cw_hi = rc("coolwhite", 4)
    cw_top = rc("coolwhite", 5)
    a_dk = rc("asphalt", 1)
    a_md = rc("asphalt", 2)
    yl_md = rc("yellow", 3)
    yl_hi = rc("yellow", 4)
    yl_lt = rc("yellow", 5)
    g_hi = rc("green", 4)
    or_hi = rc("orange", 4)
    gl_dk = rc("glass", 1)
    gl_md = rc("glass", 3)
    gl_hi = rc("glass", 5)

    # 1. Heavy steel portal frame & lintel header (x=1..31, y=0..16)
    _fill(im, 1, 0, 31, 16, s_out)
    _fill(im, 2, 1, 30, 3, s_md)
    _fill(im, 2, 1, 30, 2, s_top)
    # Dock bay number plaque & green/amber loading lights on header
    _fill(im, 13, 1, 19, 3, a_dk)
    _fill(im, 14, 1, 18, 2, yl_lt)
    _set(im, 4, 1, g_hi)
    _set(im, 27, 1, or_hi)

    # 2. Dark foam weather-seal cushions flanking the twin freight bays (x=2..4, x=28..30)
    _fill(im, 2, 3, 5, 14, a_dk)
    _fill(im, 27, 3, 30, 14, a_dk)
    # Yellow-and-charcoal diagonal hazard safety bumper posts
    for by in range(8, 14):
        col = yl_hi if by % 2 == 0 else a_md
        _fill(im, 2, by, 4, by + 1, col)
        _fill(im, 28, by, 30, by + 1, col)
        _set(im, 2, by, yl_lt if by % 2 == 0 else a_dk)

    # 3. Recessed twin roll-up sectional steel shutters (x=5..15 and x=17..27, y=3..14)
    _fill(im, 5, 3, 27, 14, s_out)
    for bx0, bx1 in ((5, 15), (17, 27)):
        for y in range(4, 14):
            if y in (6, 7):
                # Narrow glazed safety vision strip across shutter
                _fill(im, bx0 + 1, y, bx1 - 1, y + 1, gl_dk)
                for wx in (bx0 + 2, bx0 + 5, bx0 + 7):
                    _set(im, wx, 6, gl_hi)
                    _set(im, wx, 7, gl_md)
            else:
                col = cw_top if y % 2 == 0 else s_md if y < 11 else s_lo
                _fill(im, bx0 + 1, y, bx1 - 1, y + 1, col)
                _set(im, bx0 + 1, y, cw_hi if y % 2 == 0 else s_dk)
        # Bottom heavy rubber dock seal lip
        _fill(im, bx0 + 1, 13, bx1 - 1, 14, a_dk)

    # Center steel structural divider mullion (x=15..17)
    _fill(im, 15, 3, 17, 14, s_out)
    _fill(im, 15, 4, 16, 14, s_hi)
    _set(im, 16, 9, yl_md)
    _set(im, 16, 11, yl_md)

    # 4. Grounded flush steel dock-leveler apron plate (y=14..16)
    _fill(im, 1, 14, 31, 16, s_out)
    _fill(im, 2, 14, 30, 15, s_hi)
    _fill(im, 2, 15, 30, 16, s_lo)
    for ax in (6, 11, 16, 21, 26):
        _set(im, ax, 14, s_top)
        _set(im, ax, 15, s_dk)
    return im


def make_m099_prop_solar_array_3x1() -> Image.Image:
    """48x16 Industrial photovoltaic 3-bank solar-panel roof array on grounded aluminum rack."""
    im = Image.new("RGBA", (48, 16), TRANSPARENT)
    s_out = rc("steel", 1)
    s_dk = rc("steel", 2)
    s_md = rc("steel", 4)
    s_hi = rc("steel", 5)
    s_top = rc("steel", 6)
    cw_hi = rc("coolwhite", 4)
    cw_top = rc("coolwhite", 5)
    nv_dk = rc("navy", 1)
    nv_md = rc("navy", 2)
    b_dk = rc("blue", 1)
    b_md = rc("blue", 2)
    b_hi = rc("blue", 3)
    b_lt = rc("blue", 4)
    gl_hi = rc("glass", 5)
    gl_lt = rc("glass", 6)
    or_hi = rc("orange", 4)

    # 1. Continuous grounded aluminum mounting rail & support stanchions (x=2..46, y=12..15)
    _fill(im, 2, 12, 46, 15, s_out)
    _fill(im, 3, 13, 45, 14, s_hi)
    for fx in (4, 12, 19, 28, 35, 43):
        _fill(im, fx, 14, fx + 2, 15, s_md)
        _set(im, fx, 13, s_top)

    # 2. Horizontal steel conduit bus joining the 3 tilted PV banks + inverter combiner boxes
    _fill(im, 14, 9, 34, 13, s_out)
    _fill(im, 15, 10, 33, 12, s_md)
    _set(im, 16, 10, or_hi)
    _set(im, 31, 10, cw_top)

    # 3. Three angled monocrystalline PV panel banks (x=2..15, 17..30, 32..45, y=2..13)
    for bx0, bx1 in ((2, 16), (17, 31), (32, 46)):
        _fill(im, bx0, 2, bx1, 13, s_out)
        # Brushed aluminum outer bezel
        _fill(im, bx0 + 1, 2, bx1 - 1, 3, cw_top)
        _fill(im, bx0 + 1, 12, bx1 - 1, 13, s_hi)
        _fill(im, bx0 + 1, 3, bx0 + 2, 12, cw_hi)
        _fill(im, bx1 - 2, 3, bx1 - 1, 12, s_dk)
        # Photovoltaic cell field
        for y in range(3, 12):
            for x in range(bx0 + 2, bx1 - 2):
                lx = x - (bx0 + 2)
                ly = y - 3
                if lx in (3, 7) or ly in (3, 6):
                    # Crisp silver-blue cell busbar grid
                    col = b_lt if y < 6 else b_hi
                elif (lx - ly) in (0, 1) and y < 7:
                    # Specular sky reflection glint
                    col = gl_lt if (lx - ly) == 0 else gl_hi
                elif y < 5:
                    col = b_hi
                elif y < 8:
                    col = b_md
                else:
                    col = nv_md if (lx + ly) % 2 == 0 else b_dk if ly == 7 else nv_dk
                _set(im, x, y, col)
    return im


def make_m099_prop_clarifier_tank_2x2() -> Image.Image:
    """32x32 Water-treatment clarification dome tank & circular settling basin with skimmer bridge."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    c_out = rc("concrete", 0)
    c_dk = rc("concrete", 1)
    c_lo = rc("concrete", 2)
    c_md = rc("concrete", 4)
    c_hi = rc("concrete", 5)
    c_top = rc("concrete", 6)
    s_out = rc("steel", 1)
    s_md = rc("steel", 4)
    s_hi = rc("steel", 5)
    s_top = rc("steel", 6)
    cw_hi = rc("coolwhite", 4)
    cw_top = rc("coolwhite", 5)
    w_top = rc("white", 6)
    tl_dk = rc("teal", 1)
    tl_lo = rc("teal", 2)
    tl_md = rc("teal", 3)
    tl_hi = rc("teal", 4)
    tl_lt = rc("teal", 5)
    gl_hi = rc("glass", 5)
    gl_lt = rc("glass", 6)

    cx, cy = 16, 11
    # 1. Cylindrical concrete tank lower wall & base curb (y=11..31)
    for y in range(11, 31):
        # Taper slightly at very bottom curb
        half_w = 13 if y < 29 else 14
        x0, x1 = cx - half_w, cx + half_w
        _fill(im, x0, y, x1, y + 1, c_out)
        for x in range(x0 + 1, x1 - 1):
            frac = (x - x0) / max(1, (x1 - x0) - 1)
            if y == 29:
                col = c_top if frac < 0.55 else c_md
            elif y == 30:
                col = c_lo if frac < 0.65 else c_dk
            elif y in (20, 27):
                # Steel concrete tension ring band
                col = s_hi if frac < 0.45 else s_md if frac < 0.78 else c_dk
            elif (x - cx) in (-8, 0, 8):
                # Vertical concrete buttress pilasters
                col = c_top if x < cx else c_hi if x == cx else c_md
            else:
                col = c_top if frac < 0.25 else c_hi if frac < 0.52 else c_md if frac < 0.78 else c_lo
            _set(im, x, y, col)

    # 2. 3/4 Top-down elliptical water-clarifier basin rim & turquoise water (y=3..19)
    for y in range(3, 20):
        dy = (y - cy) / 7.5
        for x in range(2, 30):
            dx = (x - cx) / 13.0
            r2 = dx * dx + dy * dy
            if r2 <= 1.05:
                if r2 >= 0.86:
                    _set(im, x, y, c_out)
                elif r2 >= 0.66:
                    _set(im, x, y, c_top if y < cy + 2 else c_hi)
                elif r2 >= 0.56:
                    _set(im, x, y, tl_dk)
                else:
                    # Shimmering clarified water with concentric ripple rings
                    ring = int(r2 * 12) % 2 == 0
                    if y < cy - 1:
                        col = gl_lt if ring and x < cx else tl_lt if ring else tl_hi
                    elif y < cy + 3:
                        col = gl_hi if ring and x < cx + 2 else tl_hi if ring else tl_md
                    else:
                        col = tl_md if ring else tl_lo
                    _set(im, x, y, col)

    # 3. Rotating steel skimmer catwalk bridge across basin (x=3..29, y=9..12)
    _fill(im, 3, 9, 29, 13, s_out)
    _fill(im, 4, 10, 28, 12, s_md)
    _fill(im, 4, 10, 28, 11, s_top)
    for px in range(5, 28, 4):
        _set(im, px, 9, s_hi)

    # 4. Central geodesic fiberglass clarifier dome cap (x=11..21, y=5..14)
    for y in range(5, 14):
        dy = (y - 9.5) / 4.2
        for x in range(11, 21):
            dx = (x - 16.0) / 4.6
            r2 = dx * dx + dy * dy
            if r2 <= 1.0:
                if r2 >= 0.72:
                    _set(im, x, y, s_out)
                elif dx + dy < -0.35:
                    _set(im, x, y, w_top)
                elif dx + dy < 0.25:
                    _set(im, x, y, cw_top)
                else:
                    _set(im, x, y, cw_hi)
    # Dome apex vent cap
    _fill(im, 15, 5, 17, 7, s_out)
    _set(im, 15, 5, s_top)
    _set(im, 16, 5, s_hi)
    return im


def make_m099_prop_cleanroom_manifold_2x1() -> Image.Image:
    """32x16 Semiconductor cleanroom HEPA exhaust scrubber manifold."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    s_out = rc("steel", 1)
    s_dk = rc("steel", 2)
    s_lo = rc("steel", 3)
    s_md = rc("steel", 4)
    s_hi = rc("steel", 5)
    s_top = rc("steel", 6)
    cw_md = rc("coolwhite", 3)
    cw_hi = rc("coolwhite", 4)
    cw_top = rc("coolwhite", 5)
    w_top = rc("white", 6)
    b_md = rc("blue", 3)
    b_hi = rc("blue", 4)
    tl_hi = rc("teal", 4)
    or_hi = rc("orange", 4)

    # 1. Overhead curved stainless steel manifold duct header (x=6..26, y=1..5)
    _fill(im, 6, 1, 26, 5, s_out)
    _fill(im, 7, 2, 25, 3, w_top)
    _fill(im, 7, 3, 25, 4, cw_hi)
    for jx in (11, 16, 21):
        _fill(im, jx, 1, jx + 1, 5, s_out)

    # 2. Central HEPA intake plenum box (x=12..20, y=4..13)
    _fill(im, 12, 4, 20, 13, s_out)
    _fill(im, 13, 5, 19, 12, cw_md)
    _fill(im, 13, 5, 19, 6, cw_top)
    # Fine HEPA filter louvers + status indicator
    for ly in (7, 9, 11):
        _fill(im, 14, ly, 18, ly + 1, s_dk)
    _set(im, 14, 5, tl_hi)
    _set(im, 17, 5, or_hi)

    # 3. Twin brushed stainless scrubber drums left & right (x=3..12 and x=20..29, y=4..13)
    for dx0, dx1 in ((3, 12), (20, 29)):
        _fill(im, dx0, 4, dx1, 13, s_out)
        for y in range(5, 13):
            for x in range(dx0 + 1, dx1 - 1):
                frac = (x - dx0) / max(1, (dx1 - dx0) - 1)
                if y == 5:
                    col = w_top if frac < 0.6 else cw_hi
                elif y == 8:
                    # Chemical scrubber identification band
                    col = b_hi if frac < 0.5 else b_md
                else:
                    col = w_top if frac < 0.28 else cw_top if frac < 0.55 else s_hi if frac < 0.80 else s_lo
                _set(im, x, y, col)

    # 4. Grounded bolted stainless steel rooftop vibration skid (x=2..30, y=12..15)
    _fill(im, 2, 12, 30, 15, s_out)
    _fill(im, 3, 13, 29, 14, s_hi)
    for bx in (5, 11, 16, 21, 27):
        _set(im, bx, 13, s_top)
        _set(im, bx, 14, s_md)
    return im


def build_bespoke_parts() -> list[Path]:
    creators = {
        "m099_prop_cooling_stacks_3x2": make_m099_prop_cooling_stacks_3x2,
        "m099_prop_dc_chiller_3x2": make_m099_prop_dc_chiller_3x2,
        "m099_door_freight_dock_2x1": make_m099_door_freight_dock_2x1,
        "m099_prop_solar_array_3x1": make_m099_prop_solar_array_3x1,
        "m099_prop_clarifier_tank_2x2": make_m099_prop_clarifier_tank_2x2,
        "m099_prop_cleanroom_manifold_2x1": make_m099_prop_cleanroom_manifold_2x1,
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
# 20 Distinct Global Smart Factories, Logistics Hubs, Power Plants,
# Hyperscale Data Centers, Water-Treatment Plants, Port Warehouses & Fabs
# ---------------------------------------------------------------------------

def build_specs() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Global EV Smart Gigafactory (15x10)
    buildings.append({
        "id": "m099_ev_smart_gigafactory",
        "nameKo": "글로벌 스마트 전기차 기가팩토리",
        "nameEn": "Global EV Smart Gigafactory",
        "category": "industrial",
        "style": "global-smart-factory",
        "interior": "smart_factory",
        "width": 15,
        "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 6, "y": 9, "w": 2, "h": 1},
            {"x": 12, "y": 9, "w": 2, "h": 1},
        ],
        "tags": [
            "region:global", "industrial", "infra", "smart-factory", "gigafactory", "ev-factory", "factory",
            "스마트공장", "기가팩토리", "전기차공장", "자동화공장", "산업단지", "공장",
        ],
        "stamps": [
            # Central tall high-tech white & glass assembly spine (x=4..11, y=0..10)
            deck("gl_deck_conc", 4, 0, 7, 3),
            *wall_rows("gl_wall_civic_white", 4, 3, 7, 7, ground_row=False),
            *wall_rows("gl_wall_glass_dubai", 4, 7, 10, 7, ground_row=True),
            # Flanking industrial press & paint wings (x=0..4 and x=11..15, y=2..10)
            deck("gl_deck_steel", 0, 2, 4, 2),
            *wall_rows("gl_wall_industrial", 0, 4, 10, 4, ground_row=True),
            deck("gl_deck_steel", 11, 2, 4, 2),
            *wall_rows("gl_wall_industrial", 11, 4, 10, 4, ground_row=True),
            # Grounded roof solar, cleanroom scrubbers, skylight & cooling tower
            p("m099_prop_cleanroom_manifold_2x1", 4, 0),
            p("m099_prop_solar_array_3x1", 7, 0),
            p("gl_prop_skylight_2x1", 6, 1),
            p("gl_prop_hvac", 9, 1),
            p("m099_prop_cleanroom_manifold_2x1", 1, 2),
            p("gl_prop_cooling_tower_2x2", 12, 2),
            # High-bay factory clerestory windows & facade details
            p("gl_win_factory_2x1", 5, 4),
            p("gl_win_factory_2x1", 8, 4),
            p("gl_win_factory_2x1", 1, 5),
            p("gl_win_factory_2x1", 12, 5),
            p("gl_sign_civic_2x1", 6, 6),
            p("gl_win_ribbon", 1, 7),
            p("gl_win_ribbon", 2, 7),
            p("gl_win_ribbon", 12, 7),
            p("gl_win_ribbon", 13, 7),
            p("gl_awning_blue_2x1", 6, 8),
            # Flush ground entrances: twin freight docks + central glass lobby
            p("m099_door_freight_dock_2x1", 1, 9),
            p("gl_door_terminal_2x1", 6, 9),
            p("m099_door_freight_dock_2x1", 12, 9),
        ],
    })

    # 2. Semiconductor EUV Cleanroom Megafab (14x10)
    buildings.append({
        "id": "m099_semiconductor_euv_fab",
        "nameKo": "반도체 EUV 클린룸 메가팹",
        "nameEn": "Semiconductor EUV Cleanroom Megafab",
        "category": "industrial",
        "style": "global-semiconductor-fab",
        "interior": "cleanroom_fab",
        "width": 14,
        "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 5, "y": 9, "w": 2, "h": 1},
            {"x": 11, "y": 9, "w": 2, "h": 1},
        ],
        "tags": [
            "region:global", "industrial", "infra", "semiconductor", "fab", "cleanroom", "foundry", "factory",
            "반도체공장", "반도체팹", "클린룸", "파운드리", "첨단공장", "스마트공장",
        ],
        "stamps": [
            # Main ultra-clean white fabrication block (x=0..10, y=0..10)
            deck("gl_deck_steel", 0, 0, 10, 3),
            *wall_rows("gl_wall_civic_white", 0, 3, 10, 10, ground_row=True),
            # Right glass R&D engineering tower wing (x=10..14, y=1..10)
            deck("gl_deck_conc", 10, 1, 4, 2),
            *wall_rows("gl_wall_glass_dubai", 10, 3, 10, 4, ground_row=True),
            # Roof HEPA exhaust manifolds & chiller bank (all on solid roof cells)
            p("m099_prop_cleanroom_manifold_2x1", 1, 0),
            p("m099_prop_dc_chiller_3x2", 4, 0),
            p("m099_prop_cleanroom_manifold_2x1", 7, 0),
            p("m099_prop_solar_array_3x1", 1, 1),
            p("gl_prop_hvac", 8, 1),
            p("gl_prop_sat_dish", 11, 1),
            p("gl_prop_antenna", 12, 1),
            # Cleanroom ribbon glazing & sterile facade bands
            p("gl_win_factory_2x1", 1, 4),
            p("gl_win_factory_2x1", 4, 4),
            p("gl_win_factory_2x1", 7, 4),
            p("gl_win_ribbon", 11, 4),
            p("gl_win_ribbon", 12, 4),
            p("gl_sign_civic_2x1", 4, 6),
            p("gl_win_ribbon", 1, 6),
            p("gl_win_ribbon", 8, 6),
            p("gl_win_ribbon", 11, 6),
            p("gl_win_ribbon", 12, 6),
            p("gl_awning_teal_2x1", 5, 8),
            p("gl_awning_blue_2x1", 11, 8),
            # Ground-floor freight lock, cleanroom entry & glass R&D lobby
            p("gl_door_loading_2x1", 1, 9),
            p("gl_door_civic_2x1", 5, 9),
            p("gl_door_terminal_2x1", 11, 9),
        ],
    })

    # 3. Hyperscale AI Cloud Data Center (14x9)
    buildings.append({
        "id": "m099_hyperscale_ai_datacenter",
        "nameKo": "하이퍼스케일 AI 클라우드 데이터센터",
        "nameEn": "Hyperscale AI Cloud Data Center",
        "category": "infra",
        "style": "global-datacenter",
        "interior": "data_center",
        "width": 14,
        "height": 9,
        "doorEvents": [
            {"x": 1, "y": 8, "w": 2, "h": 1},
            {"x": 6, "y": 8, "w": 2, "h": 1},
            {"x": 11, "y": 8, "w": 2, "h": 1},
        ],
        "tags": [
            "region:global", "industrial", "infra", "data-center", "datacenter", "cloud", "ai-server", "server-farm",
            "데이터센터", "클라우드", "서버센터", "AI데이터센터", "전산센터", "인프라",
        ],
        "stamps": [
            # Twin hardened concrete server halls (x=0..5 and x=9..14, y=0..9)
            deck("gl_deck_conc", 0, 0, 5, 3),
            *wall_rows("gl_wall_panelka", 0, 3, 9, 5, ground_row=True),
            deck("gl_deck_conc", 9, 0, 5, 3),
            *wall_rows("gl_wall_panelka", 9, 3, 9, 5, ground_row=True),
            # Central glass NOC monitoring core (x=5..9, y=1..9)
            deck("gl_deck_steel", 5, 1, 4, 2),
            *wall_rows("gl_wall_glass_dubai", 5, 3, 9, 4, ground_row=True),
            # Rooftop industrial chiller farms & satellite uplinks
            p("m099_prop_dc_chiller_3x2", 1, 0),
            p("m099_prop_dc_chiller_3x2", 10, 0),
            p("gl_prop_solar_2x1", 6, 1),
            p("gl_prop_sat_dish", 5, 2),
            p("gl_prop_antenna", 8, 2),
            # Minimal hardened louver clerestories on bunker wings + NOC glazing
            p("gl_win_factory_2x1", 1, 4),
            p("gl_win_factory_2x1", 11, 4),
            p("gl_win_ribbon", 6, 4),
            p("gl_win_ribbon", 7, 4),
            p("gl_sign_civic_2x1", 6, 6),
            p("gl_awning_blue_2x1", 6, 7),
            # Ground-floor security loading bays + central NOC lobby
            p("gl_door_loading_2x1", 1, 8),
            p("gl_door_terminal_2x1", 6, 8),
            p("gl_door_loading_2x1", 11, 8),
        ],
    })

    # 4. Combined-Cycle Thermal & Cooling Tower Power Plant (15x11)
    buildings.append({
        "id": "m099_thermal_cooling_power_plant",
        "nameKo": "복합화력·냉각탑 대형 발전소",
        "nameEn": "Combined-Cycle Thermal & Cooling Tower Power Plant",
        "category": "infra",
        "style": "global-power-plant",
        "interior": "power_plant",
        "width": 15,
        "height": 11,
        "doorEvents": [
            {"x": 2, "y": 10, "w": 2, "h": 1},
            {"x": 6, "y": 10, "w": 2, "h": 1},
            {"x": 11, "y": 10, "w": 2, "h": 1},
        ],
        "tags": [
            "region:global", "industrial", "infra", "power-plant", "thermal-power", "cooling-tower", "energy", "utility",
            "발전소", "화력발전소", "복합화력", "냉각탑", "에너지", "전력시설", "인프라",
        ],
        "stamps": [
            # Tall steel-clad main turbine & boiler block (x=0..9, y=0..11)
            deck("gl_deck_steel", 0, 0, 9, 3),
            *wall_rows("gl_wall_industrial", 0, 3, 11, 9, ground_row=True),
            # Right concrete switchyard & turbine control annex (x=9..15, y=2..11)
            deck("gl_deck_conc", 9, 2, 6, 2),
            *wall_rows("gl_wall_panelka", 9, 4, 11, 6, ground_row=True),
            # Twin hyperbolic cooling towers + aviation exhaust stacks on main deck
            p("m099_prop_cooling_stacks_3x2", 1, 0),
            p("m099_prop_cooling_stacks_3x2", 5, 0),
            p("gl_prop_cooling_tower_2x2", 12, 2),
            p("gl_prop_hvac", 10, 2),
            # High-bay turbine hall clerestory rows & control room windows
            p("gl_win_factory_2x1", 1, 4),
            p("gl_win_factory_2x1", 4, 4),
            p("gl_win_factory_2x1", 6, 4),
            p("gl_win_factory_2x1", 1, 6),
            p("gl_win_factory_2x1", 6, 6),
            p("gl_win_ribbon", 10, 5),
            p("gl_win_ribbon", 11, 5),
            p("gl_win_ribbon", 13, 5),
            p("gl_sign_civic_2x1", 11, 7),
            p("gl_awning_red_2x1", 11, 9),
            # Ground-floor heavy turbine delivery docks + control room entrance
            p("m099_door_freight_dock_2x1", 2, 10),
            p("gl_door_loading_2x1", 6, 10),
            p("gl_door_civic_2x1", 11, 10),
        ],
    })

    # 5. Automated Fulfillment Logistics Megahub (15x8)
    buildings.append({
        "id": "m099_automated_logistics_megahub",
        "nameKo": "스마트 자동화 풀필먼트 물류센터",
        "nameEn": "Automated Fulfillment Logistics Megahub",
        "category": "industrial",
        "style": "global-logistics-hub",
        "interior": "logistics_warehouse",
        "width": 15,
        "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 4, "y": 7, "w": 2, "h": 1},
            {"x": 7, "y": 7, "w": 2, "h": 1},
            {"x": 12, "y": 7, "w": 2, "h": 1},
        ],
        "tags": [
            "region:global", "industrial", "infra", "logistics", "warehouse", "fulfillment", "distribution-center", "freight",
            "물류센터", "풀필먼트", "자동화물류", "택배터미널", "대형창고", "물류허브",
        ],
        "stamps": [
            # Wide clean-white sortation & freight dock hall (x=0..11, y=1..8)
            deck("gl_deck_conc", 0, 1, 11, 2),
            *wall_rows("gl_wall_civic_white", 0, 3, 6, 11, ground_row=False),
            *wall_rows("gl_wall_industrial", 0, 6, 8, 11, ground_row=True),
            # Right tall automated AS/RS high-bay robotic storage tower (x=11..15, y=0..8)
            deck("gl_deck_steel", 11, 0, 4, 2),
            *wall_rows("gl_wall_industrial", 11, 2, 6, 4, ground_row=False),
            *wall_rows("gl_wall_glass_dubai", 11, 6, 8, 4, ground_row=True),
            # Rooftop solar arrays, skylights & robotic elevator penthouse
            p("m099_prop_solar_array_3x1", 1, 1),
            p("gl_prop_skylight_2x1", 4, 1),
            p("m099_prop_solar_array_3x1", 7, 1),
            p("gl_prop_penthouse_2x2", 12, 0),
            # Upper sortation clerestory windows & dispatch branding
            p("gl_win_factory_2x1", 1, 4),
            p("gl_sign_civic_2x1", 4, 4),
            p("gl_win_factory_2x1", 7, 4),
            p("gl_win_ribbon", 12, 3),
            p("gl_win_ribbon", 13, 3),
            p("gl_awning_blue_2x1", 12, 6),
            # Triple dock-leveler freight bays + dispatch glass office lobby
            p("m099_door_freight_dock_2x1", 1, 7),
            p("m099_door_freight_dock_2x1", 4, 7),
            p("m099_door_freight_dock_2x1", 7, 7),
            p("gl_door_terminal_2x1", 12, 7),
        ],
    })

    # 6. Port Gantry Container Warehouse (14x9)
    buildings.append({
        "id": "m099_port_gantry_container_warehouse",
        "nameKo": "항만 크레인 컨테이너 보세창고",
        "nameEn": "Port Gantry Container Warehouse",
        "category": "industrial",
        "style": "global-port-warehouse",
        "interior": "port_warehouse",
        "width": 14,
        "height": 9,
        "doorEvents": [
            {"x": 1, "y": 8, "w": 2, "h": 1},
            {"x": 4, "y": 8, "w": 2, "h": 1},
            {"x": 7, "y": 8, "w": 2, "h": 1},
            {"x": 11, "y": 8, "w": 2, "h": 1},
        ],
        "tags": [
            "region:global", "industrial", "infra", "port", "harbor", "container-warehouse", "crane", "maritime", "cargo",
            "항만창고", "항만크레인", "컨테이너창고", "보세창고", "부두창고", "항만물류",
        ],
        "stamps": [
            # Wide corrugated steel port transit shed (x=0..10, y=1..9)
            *sloped_roof("gl_roof_steel", 0, 1, 10, 3),
            *wall_rows("gl_wall_industrial", 0, 4, 9, 10, ground_row=True),
            # Tall harbor gantry control & customs tower (x=10..14, y=0..9)
            deck("gl_deck_steel", 10, 0, 4, 2),
            *wall_rows("gl_wall_glass_dubai", 10, 2, 6, 4, ground_row=False),
            *wall_rows("gl_wall_panelka", 10, 6, 9, 4, ground_row=True),
            # Harbor radar dish & marine comms mast on tower roof
            p("gl_prop_sat_dish", 11, 0),
            p("gl_prop_antenna", 12, 0),
            p("gl_prop_hvac", 11, 1),
            # High-bay shed windows, port awnings & harbor watchtower glazing
            p("gl_win_factory_2x1", 1, 5),
            p("gl_sign_civic_2x1", 4, 5),
            p("gl_win_factory_2x1", 7, 5),
            p("gl_win_ribbon", 11, 3),
            p("gl_win_ribbon", 12, 3),
            p("gl_win_ribbon", 11, 5),
            p("gl_win_ribbon", 12, 5),
            p("gl_awning_red_2x1", 1, 7),
            p("gl_awning_blue_2x1", 4, 7),
            p("gl_awning_red_2x1", 7, 7),
            # Triple container dock bays + customs office door
            p("m099_door_freight_dock_2x1", 1, 8),
            p("gl_door_loading_2x1", 4, 8),
            p("m099_door_freight_dock_2x1", 7, 8),
            p("gl_door_civic_2x1", 11, 8),
        ],
    })

    # 7. Municipal Water Treatment & Clarification Plant (13x9)
    buildings.append({
        "id": "m099_municipal_water_treatment_plant",
        "nameKo": "광역 상수도 정수장·침전 돔 시설",
        "nameEn": "Municipal Water Treatment & Clarification Plant",
        "category": "infra",
        "style": "global-water-plant",
        "interior": "water_plant",
        "width": 13,
        "height": 9,
        "doorEvents": [
            {"x": 2, "y": 8, "w": 2, "h": 1},
            {"x": 9, "y": 8, "w": 2, "h": 1},
        ],
        "tags": [
            "region:global", "industrial", "infra", "water-treatment", "clarifier", "waterworks", "utility", "municipal",
            "정수장", "상수도", "취수장", "침전지", "수처리시설", "인프라",
        ],
        "stamps": [
            # Left civic-white pumping & filtration house (x=0..7, y=0..9)
            deck("gl_deck_conc", 0, 0, 7, 3),
            *wall_rows("gl_wall_civic_white", 0, 3, 9, 7, ground_row=True),
            # Right elevated concrete clarification basin wing (x=7..13, y=1..9)
            deck("gl_deck_conc", 7, 1, 6, 3),
            *wall_rows("gl_wall_panelka", 7, 4, 9, 6, ground_row=True),
            # Clarification dome tanks + solar array on solid concrete decks
            p("m099_prop_clarifier_tank_2x2", 1, 0),
            p("m099_prop_solar_array_3x1", 3, 0),
            p("gl_prop_hvac", 5, 1),
            p("m099_prop_clarifier_tank_2x2", 8, 1),
            p("m099_prop_clarifier_tank_2x2", 10, 1),
            # Lab windows, chlorine-scrubber facade & pump bay signage
            p("gl_win_factory_2x1", 1, 4),
            p("gl_win_factory_2x1", 4, 4),
            p("gl_win_factory_2x1", 8, 5),
            p("gl_win_ribbon", 11, 5),
            p("gl_sign_civic_2x1", 2, 6),
            p("gl_awning_teal_2x1", 2, 7),
            # Ground entrances: administration & chemical-delivery loading bay
            p("gl_door_civic_2x1", 2, 8),
            p("gl_door_loading_2x1", 9, 8),
        ],
    })

    # 8. Utility Solar Inverter & BESS Energy Storage Station (11x7)
    buildings.append({
        "id": "m099_solar_bess_energy_station",
        "nameKo": "태양광 인버터·ESS 에너지 저장 발전소",
        "nameEn": "Solar Inverter & BESS Energy Storage Station",
        "category": "infra",
        "style": "global-solar-energy",
        "interior": "power_station",
        "width": 11,
        "height": 7,
        "doorEvents": [
            {"x": 2, "y": 6, "w": 2, "h": 1},
            {"x": 7, "y": 6, "w": 2, "h": 1},
        ],
        "tags": [
            "region:global", "industrial", "infra", "solar-power", "bess", "energy-storage", "renewable", "power-plant",
            "태양광발전소", "에너지저장장치", "ESS", "신재생에너지", "친환경발전소", "인프라",
        ],
        "stamps": [
            # Wide low-profile steel-decked battery & inverter hall (x=0..11, y=0..7)
            deck("gl_deck_steel", 0, 0, 11, 3),
            *wall_rows("gl_wall_civic_white", 0, 3, 5, 11, ground_row=False),
            *wall_rows("gl_wall_panelka", 0, 5, 7, 11, ground_row=True),
            # Dense rooftop PV solar array rows + inverter cooling units
            p("m099_prop_solar_array_3x1", 1, 0),
            p("m099_prop_solar_array_3x1", 4, 0),
            p("m099_prop_solar_array_3x1", 7, 0),
            p("m099_prop_solar_array_3x1", 1, 1),
            p("m099_prop_cleanroom_manifold_2x1", 4, 1),
            p("m099_prop_solar_array_3x1", 7, 1),
            # Inverter status windows & signage
            p("gl_win_factory_2x1", 1, 3),
            p("gl_sign_civic_2x1", 4, 3),
            p("gl_win_factory_2x1", 8, 3),
            p("gl_awning_teal_2x1", 7, 5),
            # Ground entrances
            p("gl_door_loading_2x1", 2, 6),
            p("gl_door_civic_2x1", 7, 6),
        ],
    })

    # 9. Geothermal Steam Turbine Power Plant (12x9)
    buildings.append({
        "id": "m099_geothermal_steam_powerhouse",
        "nameKo": "지열 증기 터빈 발전소",
        "nameEn": "Geothermal Steam Turbine Power Plant",
        "category": "infra",
        "style": "global-geothermal",
        "interior": "power_plant",
        "width": 12,
        "height": 9,
        "doorEvents": [
            {"x": 2, "y": 8, "w": 2, "h": 1},
            {"x": 8, "y": 8, "w": 2, "h": 1},
        ],
        "tags": [
            "region:global", "industrial", "infra", "geothermal", "steam-turbine", "power-plant", "renewable", "energy",
            "지열발전소", "증기발전소", "터빈동", "친환경발전소", "발전소", "인프라",
        ],
        "stamps": [
            # Left sloped teal-roof turbine hall (x=0..7, y=1..9)
            *sloped_roof("gl_roof_teal", 0, 1, 7, 2),
            *wall_rows("gl_wall_industrial", 0, 3, 9, 7, ground_row=True),
            # Right tall concrete steam-separator & condenser deck (x=7..12, y=0..9)
            deck("gl_deck_conc", 7, 0, 5, 3),
            *wall_rows("gl_wall_panelka", 7, 3, 9, 5, ground_row=True),
            # Grounded cooling tower & twin steam stacks on right deck
            p("m099_prop_cooling_stacks_3x2", 8, 0),
            # Turbine hall glazing & control panels
            p("gl_win_factory_2x1", 1, 4),
            p("gl_win_factory_2x1", 4, 4),
            p("gl_win_ribbon", 8, 4),
            p("gl_win_ribbon", 10, 4),
            p("gl_sign_civic_2x1", 2, 6),
            p("gl_win_factory_2x1", 8, 6),
            # Ground doors
            p("m099_door_freight_dock_2x1", 2, 8),
            p("gl_door_civic_2x1", 8, 8),
        ],
    })

    # 10. Urban Edge Cloud Colocation Data Center (9x9)
    buildings.append({
        "id": "m099_edge_cloud_colocation_hub",
        "nameKo": "도심 엣지 클라우드 데이터센터",
        "nameEn": "Urban Edge Cloud Colocation Data Center",
        "category": "infra",
        "style": "global-datacenter",
        "interior": "data_center",
        "width": 9,
        "height": 9,
        "doorEvents": [
            {"x": 1, "y": 8, "w": 2, "h": 1},
            {"x": 6, "y": 8, "w": 2, "h": 1},
        ],
        "tags": [
            "region:global", "industrial", "infra", "edge-datacenter", "colocation", "data-center", "cloud", "telecom",
            "엣지데이터센터", "데이터센터", "통신국사", "클라우드센터", "서버빌딩", "인프라",
        ],
        "stamps": [
            # Vertical mid-rise concrete & glass server tower (x=0..9, y=0..9)
            deck("gl_deck_steel", 0, 0, 9, 3),
            *wall_rows("gl_wall_panelka", 0, 3, 7, 9, ground_row=False),
            *wall_rows("gl_wall_glass_dubai", 0, 7, 9, 9, ground_row=True),
            # Rooftop chiller array + cooling tower + sat-uplink
            p("m099_prop_dc_chiller_3x2", 1, 0),
            p("gl_prop_cooling_tower_2x2", 5, 0),
            p("gl_prop_sat_dish", 7, 0),
            p("gl_prop_antenna", 7, 1),
            # Hardened upper data-floor louvers + lobby glazing
            p("gl_win_ribbon", 1, 4),
            p("gl_win_factory_2x1", 3, 4),
            p("gl_win_ribbon", 7, 4),
            p("gl_sign_civic_2x1", 3, 6),
            p("gl_awning_blue_2x1", 1, 7),
            # Ground lobby & server rack loading dock
            p("gl_door_terminal_2x1", 1, 8),
            p("gl_door_loading_2x1", 6, 8),
        ],
    })

    # 11. Smart Cold-Chain Refrigeration Warehouse (12x7)
    buildings.append({
        "id": "m099_cold_chain_refrigeration_hub",
        "nameKo": "스마트 콜드체인 저온 물류창고",
        "nameEn": "Smart Cold-Chain Refrigeration Warehouse",
        "category": "industrial",
        "style": "global-cold-chain",
        "interior": "cold_warehouse",
        "width": 12,
        "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 2, "h": 1},
            {"x": 5, "y": 6, "w": 2, "h": 1},
            {"x": 9, "y": 6, "w": 2, "h": 1},
        ],
        "tags": [
            "region:global", "industrial", "infra", "cold-chain", "refrigeration", "logistics", "warehouse", "food-hub",
            "콜드체인", "저온물류창고", "냉동창고", "신선물류", "물류센터", "창고",
        ],
        "stamps": [
            # Insulated crisp white refrigeration box (x=0..12, y=0..7)
            deck("gl_deck_conc", 0, 0, 12, 2),
            *wall_rows("gl_wall_civic_white", 0, 2, 7, 12, ground_row=True),
            # Twin heavy refrigeration chiller banks + compressor manifold on roof
            p("m099_prop_dc_chiller_3x2", 1, 0),
            p("m099_prop_cleanroom_manifold_2x1", 5, 0),
            p("m099_prop_dc_chiller_3x2", 8, 0),
            # Minimal thermal-break facade openings & signage
            p("gl_win_ribbon", 1, 3),
            p("gl_sign_civic_2x1", 5, 3),
            p("gl_win_ribbon", 10, 3),
            p("gl_awning_blue_2x1", 1, 5),
            p("gl_awning_teal_2x1", 5, 5),
            p("gl_awning_blue_2x1", 9, 5),
            # Triple sealed dock-leveler refrigerated freight doors
            p("m099_door_freight_dock_2x1", 1, 6),
            p("m099_door_freight_dock_2x1", 5, 6),
            p("m099_door_freight_dock_2x1", 9, 6),
        ],
    })

    # 12. Coastal Reverse-Osmosis Desalination Plant (13x8)
    buildings.append({
        "id": "m099_coastal_desalination_plant",
        "nameKo": "해수담수화 역삼투 플랜트",
        "nameEn": "Coastal Reverse-Osmosis Desalination Plant",
        "category": "infra",
        "style": "global-desalination",
        "interior": "water_plant",
        "width": 13,
        "height": 8,
        "doorEvents": [
            {"x": 2, "y": 7, "w": 2, "h": 1},
            {"x": 9, "y": 7, "w": 2, "h": 1},
        ],
        "tags": [
            "region:global", "industrial", "infra", "desalination", "water-treatment", "coastal", "reverse-osmosis", "utility",
            "해수담수화", "담수화플랜트", "정수장", "수처리", "플랜트", "인프라",
        ],
        "stamps": [
            # Left coastal sandstone membrane filtration hall (x=0..8, y=1..8)
            deck("gl_deck_sand", 0, 1, 8, 2),
            *wall_rows("gl_wall_sandstone", 0, 3, 8, 8, ground_row=True),
            # Right tall white intake-clarifier tank tower (x=8..13, y=0..8)
            deck("gl_deck_conc", 8, 0, 5, 3),
            *wall_rows("gl_wall_civic_white", 8, 3, 8, 5, ground_row=True),
            # Rooftop solar array, skylight, clarifier dome & intake HVAC
            p("m099_prop_solar_array_3x1", 1, 1),
            p("gl_prop_skylight_2x1", 5, 1),
            p("m099_prop_clarifier_tank_2x2", 9, 0),
            p("gl_prop_hvac", 11, 0),
            # Membrane hall industrial clerestories & control office windows
            p("gl_win_factory_2x1", 1, 4),
            p("gl_win_factory_2x1", 5, 4),
            p("gl_win_ribbon", 9, 4),
            p("gl_win_ribbon", 11, 4),
            p("gl_sign_civic_2x1", 3, 5),
            p("gl_awning_teal_2x1", 9, 6),
            # Ground entrances
            p("gl_door_loading_2x1", 2, 7),
            p("gl_door_civic_2x1", 9, 7),
        ],
    })

    # 13. Urban High-Voltage Power Substation (6x5)
    buildings.append({
        "id": "m099_urban_hv_substation",
        "nameKo": "도심 고압 변전소·전력제어동",
        "nameEn": "Urban High-Voltage Power Substation",
        "category": "infra",
        "style": "global-substation",
        "interior": "substation",
        "width": 6,
        "height": 5,
        "doorEvents": [
            {"x": 1, "y": 4, "w": 2, "h": 1},
            {"x": 4, "y": 4, "w": 1, "h": 1},
        ],
        "tags": [
            "region:global", "industrial", "infra", "substation", "power-grid", "transformer", "utility", "energy",
            "변전소", "고압변전소", "전력제어동", "배전소", "전력인프라", "인프라",
        ],
        "stamps": [
            # Compact heavy concrete GIS switchgear bunker (x=0..6, y=0..5)
            deck("gl_deck_steel", 0, 0, 6, 2),
            *wall_rows("gl_wall_panelka", 0, 2, 5, 6, ground_row=True),
            # Grounded exhaust busbar manifold & transformer cooler on roof
            p("m099_prop_cleanroom_manifold_2x1", 1, 0),
            p("gl_prop_cooling_tower_2x2", 3, 0),
            # Industrial louvers & warning signage
            p("gl_win_factory_2x1", 1, 2),
            p("gl_sign_civic_2x1", 3, 2),
            # Flush bottom-row transformer bay & technician access door
            p("gl_door_loading_2x1", 1, 4),
            p("gl_door_apt_1x1", 4, 4),
        ],
    })

    # 14. Precision Robotics & CNC Smart Factory (11x8)
    buildings.append({
        "id": "m099_robotics_cnc_factory",
        "nameKo": "정밀 로보틱스·CNC 스마트 공장",
        "nameEn": "Precision Robotics & CNC Smart Factory",
        "category": "industrial",
        "style": "global-smart-factory",
        "interior": "smart_factory",
        "width": 11,
        "height": 8,
        "doorEvents": [
            {"x": 2, "y": 7, "w": 2, "h": 1},
            {"x": 8, "y": 7, "w": 2, "h": 1},
        ],
        "tags": [
            "region:global", "industrial", "infra", "robotics", "cnc", "smart-factory", "manufacturing", "factory",
            "로봇공장", "스마트공장", "정밀기계공장", "CNC공장", "제조공장", "공장",
        ],
        "stamps": [
            # Left sloped steel CNC manufacturing hall (x=0..7, y=1..8)
            *sloped_roof("gl_roof_steel", 0, 1, 7, 2),
            *wall_rows("gl_wall_industrial", 0, 3, 8, 7, ground_row=True),
            # Right tall glass-clad robotics engineering block (x=7..11, y=0..8)
            deck("gl_deck_conc", 7, 0, 4, 2),
            *wall_rows("gl_wall_glass_dubai", 7, 2, 8, 4, ground_row=True),
            # Roof solar panel on engineering tower
            p("gl_prop_solar_2x1", 8, 0),
            p("gl_prop_hvac", 8, 1),
            # High-bay factory windows & showroom glass
            p("gl_win_factory_2x1", 1, 4),
            p("gl_win_factory_2x1", 4, 4),
            p("gl_win_ribbon", 8, 3),
            p("gl_win_ribbon", 9, 3),
            p("gl_sign_civic_2x1", 2, 5),
            p("gl_win_ribbon", 8, 5),
            p("gl_win_ribbon", 9, 5),
            p("gl_awning_blue_2x1", 8, 6),
            # Ground-floor freight dock + robotics glass entrance
            p("m099_door_freight_dock_2x1", 2, 7),
            p("gl_door_terminal_2x1", 8, 7),
        ],
    })

    # 15. EV Lithium Battery Cell Manufacturing Gigaplant (14x9)
    buildings.append({
        "id": "m099_lithium_battery_gigaplant",
        "nameKo": "이차전지 배터리 셀 제조 기가플랜트",
        "nameEn": "EV Battery Cell Manufacturing Gigaplant",
        "category": "industrial",
        "style": "global-battery-plant",
        "interior": "smart_factory",
        "width": 14,
        "height": 9,
        "doorEvents": [
            {"x": 1, "y": 8, "w": 1, "h": 1},
            {"x": 4, "y": 8, "w": 2, "h": 1},
            {"x": 8, "y": 8, "w": 2, "h": 1},
            {"x": 12, "y": 8, "w": 1, "h": 1},
        ],
        "tags": [
            "region:global", "industrial", "infra", "battery-plant", "gigafactory", "ev-battery", "smart-factory", "energy",
            "배터리공장", "이차전지공장", "기가플랜트", "스마트공장", "에너지공장", "공장",
        ],
        "stamps": [
            # Central tall dry-room clean manufacturing core (x=3..11, y=0..9)
            deck("gl_deck_steel", 3, 0, 8, 3),
            *wall_rows("gl_wall_civic_white", 3, 3, 9, 8, ground_row=True),
            # Symmetrical flanking steel shipping & electrolyte wings (x=0..3 and x=11..14, y=2..9)
            deck("gl_deck_conc", 0, 2, 3, 2),
            *wall_rows("gl_wall_industrial", 0, 4, 9, 3, ground_row=True),
            deck("gl_deck_conc", 11, 2, 3, 2),
            *wall_rows("gl_wall_industrial", 11, 4, 9, 3, ground_row=True),
            # Dry-room dehumidifier scrubbers, chiller bank & solar array on roof
            p("m099_prop_cleanroom_manifold_2x1", 4, 0),
            p("m099_prop_solar_array_3x1", 7, 0),
            p("m099_prop_dc_chiller_3x2", 5, 1),
            p("gl_prop_hvac", 1, 2),
            p("gl_prop_hvac", 12, 2),
            # Facade clerestory glazing & signage
            p("gl_win_factory_2x1", 4, 4),
            p("gl_win_factory_2x1", 8, 4),
            p("gl_win_ribbon", 1, 5),
            p("gl_win_ribbon", 12, 5),
            p("gl_sign_civic_2x1", 6, 6),
            p("gl_awning_teal_2x1", 8, 7),
            # Ground-floor personnel doors, freight dock & clean lobby
            p("gl_door_apt_1x1", 1, 8),
            p("m099_door_freight_dock_2x1", 4, 8),
            p("gl_door_terminal_2x1", 8, 8),
            p("gl_door_apt_1x1", 12, 8),
        ],
    })

    # 16. Air-Cargo Cross-Dock Freight Terminal (13x7)
    buildings.append({
        "id": "m099_air_cargo_crossdock",
        "nameKo": "공항 항공화물 크로스독 물류터미널",
        "nameEn": "Air-Cargo Cross-Dock Freight Terminal",
        "category": "industrial",
        "style": "global-air-cargo",
        "interior": "logistics_warehouse",
        "width": 13,
        "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 2, "h": 1},
            {"x": 4, "y": 6, "w": 2, "h": 1},
            {"x": 7, "y": 6, "w": 2, "h": 1},
            {"x": 10, "y": 6, "w": 2, "h": 1},
        ],
        "tags": [
            "region:global", "industrial", "infra", "air-cargo", "cross-dock", "logistics", "freight-terminal", "warehouse",
            "항공화물터미널", "크로스독", "화물청사", "물류터미널", "물류센터", "공항물류",
        ],
        "stamps": [
            # Sleek teal metal aviation freight canopy roof (x=0..13, y=0..7)
            *sloped_roof("gl_roof_teal", 0, 0, 13, 2),
            *wall_rows("gl_wall_glass_dubai", 0, 2, 4, 13, ground_row=False),
            *wall_rows("gl_wall_industrial", 0, 4, 7, 13, ground_row=True),
            # Continuous aviation clerestory strip & signage
            p("gl_win_factory_2x1", 1, 3),
            p("gl_win_factory_2x1", 4, 3),
            p("gl_sign_civic_2x1", 7, 3),
            p("gl_win_factory_2x1", 10, 3),
            p("gl_awning_blue_2x1", 7, 5),
            # Four high-throughput cross-dock bays & customs office entry
            p("m099_door_freight_dock_2x1", 1, 6),
            p("gl_door_loading_2x1", 4, 6),
            p("gl_door_terminal_2x1", 7, 6),
            p("m099_door_freight_dock_2x1", 10, 6),
        ],
    })

    # 17. Eco Wastewater Reclamation Center (11x8)
    buildings.append({
        "id": "m099_wastewater_reclamation_center",
        "nameKo": "친환경 하수처리·물재생센터",
        "nameEn": "Eco Wastewater Reclamation Center",
        "category": "infra",
        "style": "global-water-plant",
        "interior": "water_plant",
        "width": 11,
        "height": 8,
        "doorEvents": [
            {"x": 2, "y": 7, "w": 2, "h": 1},
            {"x": 7, "y": 7, "w": 2, "h": 1},
        ],
        "tags": [
            "region:global", "industrial", "infra", "wastewater", "water-reclamation", "water-treatment", "eco-infra",
            "물재생센터", "하수처리장", "정수장", "친환경인프라", "수처리시설", "인프라",
        ],
        "stamps": [
            # Left concrete bio-clarifier deck (x=0..6, y=1..8)
            deck("gl_deck_conc", 0, 1, 6, 3),
            *wall_rows("gl_wall_panelka", 0, 4, 8, 6, ground_row=True),
            # Right clean-white water-lab & blower house (x=6..11, y=0..8)
            deck("gl_deck_sand", 6, 0, 5, 2),
            *wall_rows("gl_wall_civic_white", 6, 2, 8, 5, ground_row=True),
            # Twin settling clarifier dome tanks + rooftop solar array
            p("m099_prop_clarifier_tank_2x2", 1, 1),
            p("m099_prop_clarifier_tank_2x2", 3, 1),
            p("m099_prop_solar_array_3x1", 7, 0),
            # Lab windows & environmental signage
            p("gl_win_factory_2x1", 1, 5),
            p("gl_win_ribbon", 4, 5),
            p("gl_win_factory_2x1", 7, 3),
            p("gl_sign_civic_2x1", 7, 5),
            p("gl_awning_teal_2x1", 7, 6),
            # Ground-floor maintenance bay + water-lab entrance
            p("gl_door_loading_2x1", 2, 7),
            p("gl_door_civic_2x1", 7, 7),
        ],
    })

    # 18. Port Bonded Container Freight Depot (10x7)
    buildings.append({
        "id": "m099_port_bonded_freight_depot",
        "nameKo": "항만 보세 컨테이너 집하 창고",
        "nameEn": "Port Bonded Container Freight Depot",
        "category": "industrial",
        "style": "global-port-warehouse",
        "interior": "port_warehouse",
        "width": 10,
        "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 2, "h": 1},
            {"x": 4, "y": 6, "w": 2, "h": 1},
            {"x": 7, "y": 6, "w": 2, "h": 1},
        ],
        "tags": [
            "region:global", "industrial", "infra", "port", "bonded-warehouse", "freight-depot", "container", "logistics",
            "보세창고", "항만창고", "컨테이너집하장", "화물창고", "항만물류", "창고",
        ],
        "stamps": [
            # Corrugated steel pitched port freight shed (x=0..10, y=0..7)
            *sloped_roof("gl_roof_steel", 0, 0, 10, 2),
            *wall_rows("gl_wall_industrial", 0, 2, 7, 10, ground_row=True),
            # High-bay shed clerestories & port authority awnings
            p("gl_win_factory_2x1", 1, 3),
            p("gl_sign_civic_2x1", 4, 3),
            p("gl_win_factory_2x1", 7, 3),
            p("gl_awning_red_2x1", 1, 5),
            p("gl_awning_red_2x1", 4, 5),
            p("gl_awning_blue_2x1", 7, 5),
            # Twin freight docks + customs office entrance
            p("m099_door_freight_dock_2x1", 1, 6),
            p("m099_door_freight_dock_2x1", 4, 6),
            p("gl_door_civic_2x1", 7, 6),
        ],
    })

    # 19. Modular Liquid-Cooled Edge Data Center (8x6)
    buildings.append({
        "id": "m099_modular_liquid_datacenter",
        "nameKo": "모듈러 액침냉각 엣지 데이터센터",
        "nameEn": "Modular Liquid-Cooled Edge Data Center",
        "category": "infra",
        "style": "global-datacenter",
        "interior": "data_center",
        "width": 8,
        "height": 6,
        "doorEvents": [
            {"x": 1, "y": 5, "w": 2, "h": 1},
            {"x": 5, "y": 5, "w": 1, "h": 1},
        ],
        "tags": [
            "region:global", "industrial", "infra", "modular-datacenter", "liquid-cooling", "data-center", "edge-cloud",
            "모듈러데이터센터", "액침냉각", "데이터센터", "서버컨테이너", "클라우드인프라", "인프라",
        ],
        "stamps": [
            # High-density steel modular server enclosure (x=0..8, y=0..6)
            deck("gl_deck_steel", 0, 0, 8, 2),
            *wall_rows("gl_wall_industrial", 0, 2, 6, 8, ground_row=True),
            # Rooftop chiller module, coolant manifold & uplink dish
            p("m099_prop_dc_chiller_3x2", 1, 0),
            p("m099_prop_cleanroom_manifold_2x1", 5, 0),
            p("gl_prop_sat_dish", 5, 1),
            p("gl_prop_antenna", 6, 1),
            # Minimal security louvers & status sign
            p("gl_win_factory_2x1", 1, 3),
            p("gl_sign_civic_2x1", 4, 3),
            # Ground-floor rack roll-in door + keycard personnel door
            p("gl_door_loading_2x1", 1, 5),
            p("gl_door_apt_1x1", 5, 5),
        ],
    })

    # 20. Semiconductor Wafer Packaging & R&D Foundry (10x8)
    buildings.append({
        "id": "m099_wafer_packaging_rnd_foundry",
        "nameKo": "반도체 웨이퍼 패키징·R&D 파운드리",
        "nameEn": "Semiconductor Wafer Packaging & R&D Foundry",
        "category": "industrial",
        "style": "global-semiconductor-fab",
        "interior": "cleanroom_fab",
        "width": 10,
        "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 7, "y": 7, "w": 2, "h": 1},
        ],
        "tags": [
            "region:global", "industrial", "infra", "semiconductor", "wafer-packaging", "foundry", "rnd", "smart-factory",
            "반도체패키징", "웨이퍼공장", "파운드리", "반도체연구소", "클린룸", "첨단공장",
        ],
        "stamps": [
            # Left clean-white wafer packaging fab (x=0..6, y=0..8)
            deck("gl_deck_conc", 0, 0, 6, 2),
            *wall_rows("gl_wall_civic_white", 0, 2, 8, 6, ground_row=True),
            # Right modern glass R&D office wing (x=6..10, y=1..8)
            deck("gl_deck_steel", 6, 1, 4, 2),
            *wall_rows("gl_wall_glass_dubai", 6, 3, 8, 4, ground_row=True),
            # Rooftop cleanroom exhaust manifold, cooling tower & R&D solar bank
            p("m099_prop_cleanroom_manifold_2x1", 1, 0),
            p("gl_prop_cooling_tower_2x2", 3, 0),
            p("gl_prop_solar_2x1", 7, 1),
            # Cleanroom clerestories & R&D glass curtain glazing
            p("gl_win_factory_2x1", 1, 3),
            p("gl_win_factory_2x1", 3, 3),
            p("gl_win_ribbon", 7, 4),
            p("gl_win_ribbon", 8, 4),
            p("gl_sign_civic_2x1", 2, 5),
            p("gl_awning_teal_2x1", 7, 6),
            # Ground-floor wafer-shipping dock + glass R&D entrance
            p("gl_door_loading_2x1", 1, 7),
            p("gl_door_terminal_2x1", 7, 7),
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
