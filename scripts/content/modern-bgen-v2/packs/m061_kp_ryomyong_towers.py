"""Pack `m061_kp_ryomyong_towers` — Pyongyang Ryomyong & Mirae Street Pastel Towers (`kp`).

Authors 6 bespoke 16px modular parts (`m061_*`, strictly architectural — zero political
portraits, zero real slogans) plus 20 distinct Pyongyang Ryomyong / Mirae Scientists Street
pastel stepped high-rise residential towers:
  1. Iconic mint-green stepped high-rise tower (10x13)
  2. Salmon-coral twin-wing residential tower (14x12)
  3. Cream-and-teal tiered cylinder-inspired slab (11x14)
  4. Pastel mint/white striped apartment tower (9x13)
  5. Green-glass & white futurist residential block (12x11)
  6. Coral-pink podium-shop residence (11x11)
  7. Solar-balcony pastel tower (10x12)
  8. Symmetrical spire-crowned highrise (12x14)
  9. Mint-and-coral duplex tower (10x11)
 10. Twin-bridge modern Pyongyang residence (14x13)
 11. Setback pastel penthouse tower (9x14)
 12. Riverside teal terrace tower (12x10)
 13. Compact pastel studio tower (6x10)
 14. Cream-stone base & mint upper tower (10x12)
 15. Modern concrete-and-teal residential block (12x8)
 16. Stepped-crown apartment landmark (11x14)
 17. Geometric-frieze pastel residence (8x7)
 18. L-wing pastel residential complex (13x11)
 19. Rooftop-garden eco pastel tower (9x11)
 20. Flagship Ryomyong landmark super-tower (14x14)

Run:
    PYTHONPATH=harness/building-gen python3 scripts/content/modern-bgen-v2/packs/m061_kp_ryomyong_towers.py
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

PACK_ID = "m061_kp_ryomyong_towers"
PACK_CODE = "m061"
REGION = "kp"
PACK_TITLE = "북한 평양 여명·미래거리 파스텔 타워 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# Helper: Single 8-Connected Component Verification for Bespoke Parts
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
                    if 0 <= ny < h:
                        for dx in (-1, 0, 1):
                            if dy == 0 and dx == 0:
                                continue
                            nx = x + dx
                            if 0 <= nx < w and mask[ny, nx] and not visited[ny, nx]:
                                visited[ny, nx] = True
                                q.append((ny, nx))
    assert comps == 1, f"{pid}: expected 1 connected component, got {comps}"


# ---------------------------------------------------------------------------
# 6 Bespoke Pyongyang Ryomyong & Mirae Architectural Parts (`m061_*`)
# Strictly architectural — zero political portraits, zero real slogans.
# ---------------------------------------------------------------------------

def make_m061_prop_ryomyong_crown_3x2() -> Image.Image:
    """48x32 Futurist orbital-ring & glazed lantern rooftop tower crown (`여명·미래 오비탈 크라운 3x2`)."""
    im = Image.new("RGBA", (48, 32), TRANSPARENT)
    st_out = rc("stone", 0)
    st_lo = rc("stone", 2)
    st_mid = rc("stone", 4)
    st_hi = rc("stone", 5)

    cw_lo = rc("coolwhite", 1)
    cw_mid = rc("coolwhite", 3)
    cw_hi = rc("coolwhite", 4)
    cw_top = rc("coolwhite", 5)
    w_top = rc("white", 6)

    tl_out = rc("teal", 1)
    tl_lo = rc("teal", 2)
    tl_mid = rc("teal", 3)
    tl_hi = rc("teal", 4)
    tl_top = rc("teal", 5)

    gl_dk = rc("glass", 1)
    gl_mid = rc("glass", 3)
    gl_hi = rc("glass", 5)
    gl_top = rc("glass", 6)

    y_lo = rc("yellow", 2)
    y_mid = rc("yellow", 4)
    y_hi = rc("yellow", 5)

    # 1. Grounded octagonal stone & coolwhite rooftop pedestal (x=6..42, y=22..31)
    _fill(im, 6, 23, 42, 31, st_out)
    _fill(im, 7, 30, 41, 31, st_lo)
    _fill(im, 7, 24, 41, 29, st_mid)
    _fill(im, 7, 24, 41, 25, w_top)      # sunlit top bevel
    _fill(im, 8, 25, 40, 27, tl_hi)      # pastel mint belt
    _fill(im, 8, 27, 40, 29, st_hi)
    # Recessed pedestal structural ribs
    for rx in (11, 17, 23, 29, 35):
        _fill(im, rx, 25, rx + 2, 29, st_lo)
        _fill(im, rx, 25, rx + 1, 28, cw_hi)

    # 2. Sweeping futuristic orbital architectural halo ring (x=2..46, y=12..22)
    # Drawn behind & curving across the glazed drum, strictly connected
    for ox in range(3, 45):
        # Smooth elliptical arc in 3/4 view
        dx = (ox - 23.5) / 20.5
        if abs(dx) <= 1.0:
            arc_y = int(round(17.5 + 4.2 * (1.0 - dx * dx) ** 0.5))
            top_y = int(round(16.5 - 3.6 * (1.0 - dx * dx) ** 0.5))
            # Back upper arc
            _fill(im, ox, top_y - 1, ox + 1, top_y + 2, tl_out)
            _set(im, ox, top_y, cw_hi if ox < 28 else cw_mid)
            # Front sweeping lower orbital fin
            _fill(im, ox, arc_y - 1, ox + 1, arc_y + 2, tl_out)
            _set(im, ox, arc_y, w_top if ox < 26 else cw_top)
            _set(im, ox, arc_y + 1, tl_hi if ox % 2 == 0 else tl_mid)
    # Connect outer orbital ring tips solidly onto pedestal wing struts
    _fill(im, 4, 17, 7, 24, tl_out)
    _fill(im, 5, 17, 6, 24, cw_top)
    _fill(im, 41, 17, 44, 24, tl_out)
    _fill(im, 42, 17, 43, 24, cw_mid)

    # 3. Glazed cylindrical observation drum (x=12..36, y=11..24)
    _fill(im, 12, 11, 36, 24, tl_out)
    _fill(im, 13, 12, 35, 14, w_top)     # 3/4 drum top rim
    _fill(im, 13, 14, 35, 23, gl_mid)
    _fill(im, 13, 14, 35, 15, gl_dk)     # brow soffit shade
    # Vertical white futurist structural fins & shimmering glass bays
    for fx in (13, 17, 21, 26, 30, 34):
        _fill(im, fx, 13, fx + 1, 23, w_top if fx < 25 else cw_hi)
    for gx in (15, 19, 23, 28, 32):
        _set(im, gx, 16, gl_hi)
        _set(im, gx, 17, gl_top)
        _set(im, gx + 1, 19, tl_top)
    # Front overlapping sweep of the orbital ring across drum waist (y=20..22)
    _fill(im, 10, 20, 38, 22, w_top)
    _fill(im, 10, 22, 38, 23, tl_hi)
    _fill(im, 11, 23, 37, 24, tl_lo)

    # 4. Upper stepped lantern & geometric finial mast (x=18..30, y=1..12)
    _fill(im, 18, 7, 30, 12, tl_out)
    _fill(im, 19, 8, 29, 9, w_top)
    _fill(im, 19, 9, 29, 11, tl_hi)
    for lx in (20, 23, 26):
        _fill(im, lx, 9, lx + 2, 11, gl_hi if lx == 20 else gl_mid)
    # Tapered mast
    _fill(im, 21, 4, 27, 8, tl_out)
    _fill(im, 22, 5, 26, 7, cw_top)
    _fill(im, 24, 5, 26, 7, cw_mid)
    # Geometric gilded diamond finial tip (y=1..5)
    _fill(im, 23, 1, 25, 5, y_lo)
    _set(im, 23, 1, y_hi); _set(im, 24, 1, y_mid)
    _set(im, 22, 2, y_lo); _set(im, 25, 2, y_lo)
    _set(im, 23, 2, y_hi); _set(im, 24, 2, y_mid)
    _set(im, 23, 3, y_mid); _set(im, 24, 3, y_lo)
    return im


def make_m061_win_pastel_balcony_2x1() -> Image.Image:
    """32x16 Signature Pyongyang Ryomyong double pastel balcony window (`여명 파스텔 발코니창 2x1`)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    tl_out = rc("teal", 1)
    tl_lo = rc("teal", 2)
    tl_mid = rc("teal", 3)
    tl_hi = rc("teal", 4)
    tl_top = rc("teal", 5)

    cw_lo = rc("coolwhite", 1)
    cw_mid = rc("coolwhite", 3)
    cw_hi = rc("coolwhite", 4)
    w_top = rc("white", 6)

    gl_dk = rc("glass", 1)
    gl_mid = rc("glass", 3)
    gl_lt = rc("glass", 4)
    gl_hi = rc("glass", 5)
    cr_hi = rc("cream", 5)
    y_hi = rc("yellow", 5)

    # Top cantilevered white concrete slab overhang (x=1..31, y=0..2)
    _fill(im, 1, 0, 31, 2, w_top)
    _fill(im, 1, 2, 31, 3, cw_mid)
    _set(im, 1, 0, cw_hi)
    _set(im, 30, 0, cw_lo)

    # Recessed twin apartment sliding doors (x=2..30, y=3..10)
    _fill(im, 2, 3, 30, 10, tl_out)
    _fill(im, 3, 4, 29, 9, gl_mid)
    _fill(im, 3, 4, 29, 5, gl_dk)   # ceiling soffit shade
    # Warm softly lit left-center room glow
    _fill(im, 4, 5, 9, 9, cr_hi)
    _set(im, 5, 6, y_hi)
    # Crisp white mullions & central twin-bay pier
    for mx in (9, 22):
        _fill(im, mx, 3, mx + 1, 10, w_top)
    _fill(im, 15, 3, 17, 10, w_top)
    _fill(im, 16, 3, 17, 10, cw_mid)
    # Glass sky catchlights
    _set(im, 11, 5, gl_hi); _set(im, 12, 6, gl_lt)
    _set(im, 18, 5, gl_hi); _set(im, 19, 6, gl_lt)
    _set(im, 25, 5, gl_hi); _set(im, 26, 6, gl_lt)

    # Sculpted stepped pastel-mint & coolwhite balcony balustrade (x=1..31, y=9..15)
    _fill(im, 1, 9, 31, 15, tl_out)
    _fill(im, 2, 9, 30, 10, w_top)      # crisp sunlit parapet handrail
    _fill(im, 2, 10, 30, 14, tl_hi)     # luminous pastel mint apron
    _fill(im, 2, 13, 30, 14, tl_mid)
    # Decorative white vertical precast balcony fins
    for bx in (4, 8, 12, 15, 16, 19, 23, 27):
        _fill(im, bx, 10, bx + 1, 14, w_top if bx in (15, 16) else tl_top)
    # Grounded shadow under slab
    _fill(im, 2, 14, 30, 15, tl_lo)
    _fill(im, 2, 15, 30, 16, cw_lo)
    return im


def make_m061_win_solar_terrace_2x1() -> Image.Image:
    """32x16 Ryomyong solar-panel balcony terrace window (`태양광 발코니창 2x1`)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("steel", 0)
    st_lo = rc("steel", 2)
    st_mid = rc("steel", 4)
    st_hi = rc("steel", 5)
    w_top = rc("white", 6)
    cw_mid = rc("coolwhite", 3)

    gl_dk = rc("glass", 1)
    gl_mid = rc("glass", 3)
    gl_hi = rc("glass", 5)
    cr_hi = rc("cream", 5)

    nv_dk = rc("navy", 1)
    nv_mid = rc("navy", 2)
    bl_lo = rc("blue", 2)
    bl_mid = rc("blue", 3)
    bl_hi = rc("blue", 4)
    bl_top = rc("blue", 5)

    # Upper slab brow (x=1..31, y=0..2)
    _fill(im, 1, 0, 31, 2, w_top)
    _fill(im, 1, 2, 31, 3, cw_mid)

    # Recessed apartment terrace glass (x=2..30, y=3..9)
    _fill(im, 2, 3, 30, 9, st_out)
    _fill(im, 3, 4, 29, 8, gl_mid)
    _fill(im, 3, 4, 29, 5, gl_dk)
    _fill(im, 18, 5, 23, 8, cr_hi)  # warm interior accent
    for mx in (10, 16, 24):
        _fill(im, mx, 3, mx + 1, 9, st_hi)
    _set(im, 5, 5, gl_hi); _set(im, 12, 5, gl_hi); _set(im, 26, 5, gl_hi)

    # Angled photovoltaic solar-panel balustrade across balcony front (x=1..31, y=8..15)
    _fill(im, 1, 8, 31, 15, st_out)
    _fill(im, 2, 8, 30, 9, st_hi)       # top brushed aluminum rail
    _fill(im, 2, 9, 30, 14, nv_mid)     # deep solar cell base
    # 3 distinct tilted PV modules separated by crisp silver frames
    for px0 in (2, 12, 22):
        _fill(im, px0, 9, px0 + 8, 14, bl_lo)
        _fill(im, px0, 9, px0 + 8, 10, bl_hi)
        # Solar cell grid lines & sky reflection sheen
        for cx in (px0 + 2, px0 + 5):
            _fill(im, cx, 9, cx + 1, 14, bl_mid)
        _fill(im, px0, 11, px0 + 8, 12, nv_dk)
        _set(im, px0 + 1, 10, bl_top)
        _set(im, px0 + 3, 12, bl_hi)
        _set(im, px0 + 6, 10, bl_top)
        if px0 < 22:
            _fill(im, px0 + 8, 9, px0 + 10, 14, st_mid)
            _fill(im, px0 + 8, 9, px0 + 9, 14, w_top)
    # Bottom mounting bracket & shadow
    _fill(im, 2, 14, 30, 15, st_lo)
    _fill(im, 2, 15, 30, 16, st_out)
    return im


def make_m061_prop_roof_greenhouse_3x2() -> Image.Image:
    """48x32 Rooftop eco-tower glazed greenhouse pavilion & terraced planter beds (`옥상 온실정원 3x2`)."""
    im = Image.new("RGBA", (48, 32), TRANSPARENT)
    c_out = rc("concrete", 0)
    c_lo = rc("concrete", 2)
    c_mid = rc("concrete", 4)
    c_hi = rc("concrete", 5)
    w_top = rc("white", 6)
    cw_hi = rc("coolwhite", 4)

    tl_out = rc("teal", 1)
    tl_mid = rc("teal", 3)
    tl_hi = rc("teal", 4)
    gl_dk = rc("glass", 2)
    gl_mid = rc("glass", 4)
    gl_hi = rc("glass", 5)
    gl_top = rc("glass", 6)

    fg_out = rc("foliage", 1)
    fg_dk = rc("foliage", 2)
    fg_mid = rc("foliage", 4)
    fg_hi = rc("foliage", 5)
    fg_top = rc("foliage", 6)
    pk_hi = rc("pink", 4)
    y_hi = rc("yellow", 5)

    # 1. Grounded raised stone/concrete rooftop terrace bed (x=1..47, y=9..31)
    _fill(im, 1, 9, 47, 31, c_out)
    _fill(im, 2, 30, 46, 31, c_lo)
    _fill(im, 2, 10, 46, 29, c_mid)
    _fill(im, 2, 10, 46, 11, w_top)
    _fill(im, 2, 10, 3, 29, c_hi)

    # 2. Left & right manicured greenery planter beds (x=3..11 and x=37..45, y=12..28)
    for bx0 in (3, 37):
        _fill(im, bx0, 12, bx0 + 8, 28, fg_out)
        _fill(im, bx0 + 1, 13, bx0 + 7, 27, fg_dk)
        for gy in (14, 19, 24):
            _fill(im, bx0 + 1, gy, bx0 + 7, gy + 3, fg_mid)
            _fill(im, bx0 + 2, gy, bx0 + 6, gy + 2, fg_hi)
            _set(im, bx0 + 2, gy, fg_top)
            _set(im, bx0 + 5, gy + 1, fg_top)
        # Subtle flower dots
        _set(im, bx0 + 3, 15, y_hi)
        _set(im, bx0 + 5, 21, pk_hi)
        _set(im, bx0 + 3, 25, y_hi)

    # 3. Central arched/vaulted glass eco-greenhouse pavilion (x=11..37, y=2..28)
    _fill(im, 11, 4, 37, 28, tl_out)
    _fill(im, 13, 2, 35, 5, tl_out)
    # 3/4 Glazed pitched roof plane (y=3..15)
    _fill(im, 14, 3, 34, 5, w_top)      # bright ridge beam
    _fill(im, 12, 5, 36, 15, gl_hi)
    _fill(im, 12, 11, 36, 15, gl_mid)
    # Interior lush foliage visible softly behind greenhouse glass
    for fx in (15, 21, 27, 32):
        _fill(im, fx, 8, fx + 3, 14, tl_hi)
        _set(im, fx + 1, 9, fg_hi)
        _set(im, fx + 1, 12, fg_mid)
    # Crisp white steel greenhouse roof rafters
    for rx in (12, 18, 24, 30, 35):
        _fill(im, rx, 4, rx + 1, 27, w_top if rx < 28 else cw_hi)
    # Horizontal roof eave purlin (y=15..16)
    _fill(im, 11, 15, 37, 17, w_top)
    _fill(im, 12, 16, 36, 17, tl_mid)

    # Greenhouse south glazed facade wall (y=17..27)
    _fill(im, 12, 17, 36, 27, gl_mid)
    _fill(im, 12, 17, 36, 18, gl_dk)
    # Interior garden beds visible through lower glass + specular glints
    _fill(im, 13, 22, 20, 26, fg_mid)
    _set(im, 15, 22, fg_hi); _set(im, 18, 23, fg_top)
    _fill(im, 28, 22, 35, 26, fg_mid)
    _set(im, 30, 22, fg_hi); _set(im, 33, 23, fg_top)
    # Central glazed greenhouse double door (x=21..27, y=18..27)
    _fill(im, 21, 18, 27, 27, tl_out)
    _fill(im, 22, 19, 26, 26, gl_top)
    _fill(im, 24, 19, 25, 26, w_top)
    _set(im, 14, 19, gl_top); _set(im, 31, 19, gl_top)
    # Stone threshold curb
    _fill(im, 11, 27, 37, 29, c_hi)
    _fill(im, 11, 28, 37, 29, c_lo)
    return im


def make_m061_prop_skybridge_bay_2x1() -> Image.Image:
    """32x16 Futuristic white-and-teal diagrid skybridge observation bay (`스카이브릿지 전망창 2x1`)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    tl_out = rc("teal", 1)
    tl_lo = rc("teal", 2)
    tl_mid = rc("teal", 3)
    tl_hi = rc("teal", 4)
    tl_top = rc("teal", 5)

    w_top = rc("white", 6)
    cw_hi = rc("coolwhite", 4)
    cw_mid = rc("coolwhite", 3)
    cw_lo = rc("coolwhite", 1)

    gl_dk = rc("glass", 1)
    gl_mid = rc("glass", 3)
    gl_hi = rc("glass", 5)
    gl_top = rc("glass", 6)

    # Full-width white structural skybridge box frame (x=0..32, y=0..16)
    _fill(im, 0, 0, 32, 16, tl_out)
    # Upper white fascia & mint accent stripe (y=0..3)
    _fill(im, 0, 0, 32, 2, w_top)
    _fill(im, 0, 2, 32, 3, tl_hi)
    # Lower structural truss chord & drop shadow (y=12..16)
    _fill(im, 0, 12, 32, 13, tl_hi)
    _fill(im, 0, 13, 32, 15, cw_hi)
    _fill(im, 0, 14, 32, 15, cw_mid)
    _fill(im, 0, 15, 32, 16, cw_lo)

    # Panoramic teal-glazed skybridge corridor (x=1..31, y=3..12)
    _fill(im, 1, 3, 31, 12, gl_mid)
    _fill(im, 1, 3, 31, 4, gl_dk)
    _fill(im, 1, 9, 31, 12, tl_lo)
    # Luminous diagonal reflections
    for sx in (3, 11, 19, 27):
        _set(im, sx, 5, gl_top)
        _set(im, sx + 1, 6, gl_hi)
        _set(im, sx + 2, 7, tl_top)

    # Sleek futuristic white diagrid X-bracing struts across glazing (y=3..12)
    for ox in (0, 16):
        for step in range(9):
            y = 3 + step
            x1 = ox + 1 + (step * 14) // 8
            x2 = ox + 15 - (step * 14) // 8
            _set(im, x1, y, w_top)
            if x1 + 1 < 31:
                _set(im, x1 + 1, y, cw_mid)
            _set(im, x2, y, cw_hi)
    # Center vertical structural stanchion
    _fill(im, 15, 3, 17, 12, w_top)
    _fill(im, 16, 3, 17, 12, cw_mid)
    return im


def make_m061_prop_geom_frieze_2x1() -> Image.Image:
    """32x16 Pastel coral/mint/cream geometric precast relief frieze (`파스텔 기하 프리즈 2x1`).

    Strictly abstract architectural chevron & diamond relief — zero text, zero symbols.
    """
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("stone", 0)
    st_mid = rc("stone", 4)
    st_hi = rc("stone", 5)
    w_top = rc("white", 6)
    cr_mid = rc("cream", 4)
    cr_top = rc("cream", 6)

    pk_lo = rc("pink", 2)
    pk_mid = rc("pink", 3)
    pk_hi = rc("pink", 4)
    pk_top = rc("pink", 5)

    tl_lo = rc("teal", 2)
    tl_hi = rc("teal", 4)
    tl_top = rc("teal", 5)
    y_hi = rc("yellow", 5)

    # Carved architectural relief panel surround (x=1..31, y=1..15)
    _fill(im, 1, 1, 31, 15, st_out)
    _fill(im, 2, 2, 30, 14, w_top)
    _fill(im, 3, 3, 29, 13, pk_lo)

    # Repeating abstract modernist stepped-chevron & pastel diamond pattern
    px = im.load()
    for y in range(3, 13):
        for x in range(3, 29):
            bx = (x - 3) % 8
            by = y - 3
            cx = abs(bx - 3.5)
            cy = abs(by - 4.5)
            d = cx + cy
            if d <= 1.2:
                px[x, y] = y_hi
            elif d <= 2.4:
                px[x, y] = cr_top if by < 5 else cr_mid
            elif d <= 3.6:
                px[x, y] = tl_top if by < 5 else tl_hi
            elif d <= 4.8:
                px[x, y] = pk_top if by < 5 else pk_hi
            else:
                px[x, y] = pk_mid if (x + y) % 2 == 0 else tl_lo

    # Clean beveled stone frame bottom ledge
    _fill(im, 2, 13, 30, 14, st_hi)
    _fill(im, 1, 14, 31, 15, st_mid)
    _fill(im, 2, 15, 30, 16, st_out)
    return im


def build_bespoke_parts() -> list[str]:
    parts: list[tuple[str, Image.Image]] = [
        ("m061_prop_ryomyong_crown_3x2", make_m061_prop_ryomyong_crown_3x2()),
        ("m061_win_pastel_balcony_2x1", make_m061_win_pastel_balcony_2x1()),
        ("m061_win_solar_terrace_2x1", make_m061_win_solar_terrace_2x1()),
        ("m061_prop_roof_greenhouse_3x2", make_m061_prop_roof_greenhouse_3x2()),
        ("m061_prop_skybridge_bay_2x1", make_m061_prop_skybridge_bay_2x1()),
        ("m061_prop_geom_frieze_2x1", make_m061_prop_geom_frieze_2x1()),
    ]
    ids: list[str] = []
    for pid, im in parts:
        _assert_single_8conn(im, pid)
        save_modern_part(im, PARTS_DIR / f"{pid}.png", check_dark0=True)
        ids.append(pid)
    return ids


# ---------------------------------------------------------------------------
# Modular Stamp Helpers
# ---------------------------------------------------------------------------

def deck(prefix: str, x: int, y: int, w: int, h: int) -> dict[str, Any]:
    assert w >= 2 and h >= 2, f"deck {prefix} must be >= 2x2 (got {w}x{h})"
    return {
        "macro": "deck_9slice",
        "x": x, "y": y, "w": w, "h": h,
        "nw": f"{prefix}_nw", "n": f"{prefix}_n", "ne": f"{prefix}_ne",
        "w_edge": f"{prefix}_w", "center": [f"{prefix}_cA", f"{prefix}_cB"], "e_edge": f"{prefix}_e",
        "sw": f"{prefix}_sw", "s": f"{prefix}_s", "se": f"{prefix}_se",
    }


def sloped_roof(prefix: str, x: int, y: int, w: int, h: int) -> list[dict[str, Any]]:
    assert h >= 2 and w >= 2, f"sloped_roof {prefix} needs w>=2, h>=2"
    ops: list[dict[str, Any]] = [
        {"macro": "wall_span", "x": x, "y": y, "w": w,
         "left": f"{prefix}_ridge_l", "mids": [f"{prefix}_ridge_m"], "right": f"{prefix}_ridge_r"},
    ]
    for ry in range(y + 1, y + h - 1):
        ops.append({
            "macro": "wall_span", "x": x, "y": ry, "w": w,
            "left": f"{prefix}_slope_l",
            "mids": [f"{prefix}_slope_mA", f"{prefix}_slope_mB"],
            "right": f"{prefix}_slope_r",
        })
    ops.append({
        "macro": "wall_span", "x": x, "y": y + h - 1, "w": w,
        "left": f"{prefix}_eave_l", "mids": [f"{prefix}_eave_m"], "right": f"{prefix}_eave_r",
    })
    return ops


def walls(prefix: str, x: int, y0: int, y1: int, w: int, *, ground_row: bool = True) -> list[dict[str, Any]]:
    """Fill vertical wall rows from y0..y1 inclusive (gf row at y1 if ground_row)."""
    ops: list[dict[str, Any]] = []
    for gy in range(y0, y1 + 1):
        if ground_row and gy == y1:
            ops.append({
                "macro": "wall_span", "x": x, "y": gy, "w": w,
                "left": f"{prefix}_gf_l", "mids": [f"{prefix}_gf_m"], "right": f"{prefix}_gf_r",
            })
        else:
            mids = [f"{prefix}_mA", f"{prefix}_mB"] if gy % 2 == 0 else [f"{prefix}_mB", f"{prefix}_mA"]
            ops.append({
                "macro": "wall_span", "x": x, "y": gy, "w": w,
                "left": f"{prefix}_l", "mids": mids, "right": f"{prefix}_r",
            })
    return ops


def st(part: str, x: int, y: int) -> dict[str, Any]:
    return {"part": part, "x": x, "y": y}


# ---------------------------------------------------------------------------
# 20 Distinct Pyongyang Ryomyong & Mirae Pastel Stepped Towers
# ---------------------------------------------------------------------------

def build_20_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Iconic mint-green stepped high-rise tower (10x13)
    s1: list[dict[str, Any]] = [
        # Upper central stepped shaft (x=2..7, w=6, deck y=0..1, walls y=2..5)
        deck("kp_deck_teal", 2, 0, 6, 2),
        *walls("kp_wall_mint", 2, 2, 5, 6, ground_row=False),
        # Stepped flanking terrace shoulders (x=0..1 and x=8..9, deck y=4..5)
        deck("kp_deck_teal", 0, 4, 2, 2),
        deck("kp_deck_teal", 8, 4, 2, 2),
        # Main broad mint residential body (x=0..9, y=6..10) & stone podium (y=11..12)
        *walls("kp_wall_mint", 0, 6, 10, 10, ground_row=False),
        *walls("kp_wall_cream", 0, 11, 12, 10, ground_row=True),
        # Grounded rooftop spire & mechanical props strictly inside solid roof cells
        st("kp_prop_spire_2x2", 4, 0),
        st("kp_prop_hvac", 3, 0),
        st("kp_prop_hvac", 6, 0),
        st("kp_prop_mosaic_2x1", 4, 11),
    ]
    for wy in range(2, 6):
        s1.append(st("kp_win_balc_sym", 3, wy))
        s1.append(st("m061_win_pastel_balcony_2x1", 4, wy))
        s1.append(st("kp_win_balc_sym", 6, wy))
    for wy in range(6, 11):
        s1.append(st("m061_win_pastel_balcony_2x1", 1, wy))
        s1.append(st("kp_win_casement_lit" if wy % 2 == 0 else "kp_win_balc_sym", 4, wy))
        s1.append(st("kp_win_balc_sym" if wy % 2 == 0 else "kp_win_casement_lit", 5, wy))
        s1.append(st("m061_win_pastel_balcony_2x1", 7, wy))
    for wx in (1, 2, 7, 8):
        s1.append(st("kp_win_monument_arch" if wx in (1, 8) else "kp_win_casement_lit", wx, 11))
    s1.extend([
        st("kp_win_shop_2x1", 1, 12),
        st("kp_door_apt_2x1", 4, 12),
        st("kp_win_shop_2x1", 7, 12),
    ])
    buildings.append({
        "id": "m061_mint_stepped_tower",
        "nameKo": "평양 여명거리 민트 단차 고층 타워",
        "nameEn": "Iconic Mint-Green Stepped High-Rise Tower",
        "category": "residential",
        "interior": "apartment",
        "width": 10, "height": 13,
        "doorEvents": [{"x": 4, "y": 12, "w": 2, "h": 1}],
        "tags": ["여명거리", "민트타워", "계단식고층", "파스텔아파트", "ryomyong", "mint", "stepped", "highrise", "tower"],
        "stamps": s1,
    })

    # 2. Salmon-coral twin-wing residential tower (14x12)
    s2: list[dict[str, Any]] = [
        # Twin flanking salmon-coral towers (x=0..4 and x=9..13, roof y=0..1, walls y=2..9)
        deck("kp_deck_cream", 0, 0, 5, 2),
        deck("kp_deck_cream", 9, 0, 5, 2),
        *walls("kp_wall_coral", 0, 2, 9, 5, ground_row=False),
        *walls("kp_wall_coral", 9, 2, 9, 5, ground_row=False),
        # Recessed central cream-and-teal connector wing (x=5..8, deck y=3..4, walls y=5..9)
        deck("kp_deck_teal", 5, 3, 4, 2),
        *walls("kp_wall_cream", 5, 5, 9, 4, ground_row=False),
        # Unified grand cream stone ground podium (x=0..13, y=10..11)
        *walls("kp_wall_cream", 0, 10, 11, 14, ground_row=True),
        # Grounded rooftop solar arrays & central elevator penthouse
        st("kp_prop_solar_2x1", 1, 0),
        st("kp_prop_hvac", 3, 0),
        st("kp_prop_hvac", 10, 0),
        st("kp_prop_solar_2x1", 11, 0),
        st("kp_prop_penthouse_2x2", 6, 3),
        st("m061_prop_geom_frieze_2x1", 6, 10),
    ]
    for wy in range(2, 10):
        s2.append(st("m061_win_pastel_balcony_2x1" if wy % 2 == 0 else "m061_win_solar_terrace_2x1", 1, wy))
        s2.append(st("kp_win_balc_sym", 3, wy))
        s2.append(st("kp_win_balc_sym", 10, wy))
        s2.append(st("m061_win_pastel_balcony_2x1" if wy % 2 == 0 else "m061_win_solar_terrace_2x1", 11, wy))
    for wy in range(5, 10):
        s2.append(st("kp_win_ribbon", 6, wy))
        s2.append(st("kp_win_ribbon", 7, wy))
    for wx in (1, 2, 3, 10, 11, 12):
        s2.append(st("kp_win_monument_arch" if wx in (2, 11) else "kp_win_casement_lit", wx, 10))
    s2.extend([
        st("kp_door_apt_2x1", 2, 11),
        st("kp_door_colonnade_2x1", 6, 11),
        st("kp_door_apt_2x1", 10, 11),
    ])
    buildings.append({
        "id": "m061_salmon_coral_twin_wing",
        "nameKo": "살몬코랄 쌍익 고층 주거타워",
        "nameEn": "Salmon-Coral Twin-Wing Residential Tower",
        "category": "residential",
        "interior": "apartment",
        "width": 14, "height": 12,
        "doorEvents": [
            {"x": 2, "y": 11, "w": 2, "h": 1},
            {"x": 6, "y": 11, "w": 2, "h": 1},
            {"x": 10, "y": 11, "w": 2, "h": 1},
        ],
        "tags": ["살몬코랄", "쌍익타워", "파스텔주거", "평양", "salmon", "coral", "twin-wing", "residential", "tower"],
        "stamps": s2,
    })

    # 3. Cream-and-teal tiered cylinder-inspired slab (11x14)
    s3: list[dict[str, Any]] = [
        # Upper central tiered shaft (x=2..8, w=7, deep 3-row teal roof deck y=0..2)
        deck("kp_deck_teal", 2, 0, 7, 3),
        *walls("kp_wall_cream", 2, 3, 7, 7, ground_row=False),
        # Lower curved-step flanking shoulders (x=0..1 and x=9..10, deck y=6..7)
        deck("kp_deck_cream", 0, 6, 2, 2),
        deck("kp_deck_cream", 9, 6, 2, 2),
        # Broad mint mid-shaft (x=0..10, y=8..12) + stone base (y=13)
        *walls("kp_wall_mint", 0, 8, 12, 11, ground_row=False),
        *walls("kp_wall_cream", 0, 13, 13, 11, ground_row=True),
        # Centered iconic futurist orbital crown on solid 7x3 deck
        st("m061_prop_ryomyong_crown_3x2", 4, 0),
        st("kp_prop_hvac", 3, 1),
        st("kp_prop_hvac", 7, 1),
        st("kp_prop_mosaic_2x1", 4, 12),
    ]
    for wy in (3, 4, 5, 6, 7):
        s3.append(st("kp_win_ribbon", 3, wy))
        s3.append(st("kp_win_balc_sym", 4, wy))
        s3.append(st("kp_win_casement_lit" if wy == 5 else "kp_win_ribbon", 5, wy))
        s3.append(st("kp_win_balc_sym", 6, wy))
        s3.append(st("kp_win_ribbon", 7, wy))
    for wy in range(8, 12):
        s3.append(st("kp_win_ribbon", 1, wy))
        s3.append(st("m061_win_pastel_balcony_2x1", 2, wy))
        s3.append(st("kp_win_casement_lit" if wy % 2 == 0 else "kp_win_ribbon", 5, wy))
        s3.append(st("m061_win_pastel_balcony_2x1", 7, wy))
        s3.append(st("kp_win_ribbon", 9, wy))
    for wx in (1, 2, 8, 9):
        s3.append(st("kp_win_casement_lit", wx, 12))
    s3.extend([
        st("kp_door_apt_2x1", 2, 13),
        st("kp_win_monument_arch", 5, 13),
        st("kp_door_apt_2x1", 7, 13),
    ])
    buildings.append({
        "id": "m061_cream_teal_cylinder_slab",
        "nameKo": "미래과학자거리 크림·틸 원통형 단차 타워",
        "nameEn": "Cream-and-Teal Tiered Cylinder-Inspired Slab",
        "category": "residential",
        "interior": "apartment",
        "width": 11, "height": 14,
        "doorEvents": [
            {"x": 2, "y": 13, "w": 2, "h": 1},
            {"x": 7, "y": 13, "w": 2, "h": 1},
        ],
        "tags": ["미래과학자거리", "은하타워풍", "원통형단차", "오비탈크라운", "mirae", "tiered", "cream-teal", "futurist"],
        "stamps": s3,
    })

    # 4. Pastel mint/white striped apartment tower (9x13)
    s4: list[dict[str, Any]] = [
        deck("kp_deck_teal", 0, 0, 9, 2),
        # Alternating crisp horizontal pastel mint & civic-white floor bands (y=2..10)
        *walls("kp_wall_mint", 0, 2, 2, 9, ground_row=False),
        *walls("gl_wall_civic_white", 0, 3, 3, 9, ground_row=False),
        *walls("kp_wall_mint", 0, 4, 4, 9, ground_row=False),
        *walls("gl_wall_civic_white", 0, 5, 5, 9, ground_row=False),
        *walls("kp_wall_mint", 0, 6, 6, 9, ground_row=False),
        *walls("gl_wall_civic_white", 0, 7, 7, 9, ground_row=False),
        *walls("kp_wall_mint", 0, 8, 8, 9, ground_row=False),
        *walls("gl_wall_civic_white", 0, 9, 9, 9, ground_row=False),
        *walls("kp_wall_mint", 0, 10, 10, 9, ground_row=False),
        *walls("kp_wall_cream", 0, 11, 12, 9, ground_row=True),
        # Grounded rooftop penthouse & twin solar panels
        st("kp_prop_solar_2x1", 1, 0),
        st("kp_prop_penthouse_2x2", 3, 0),
        st("kp_prop_solar_2x1", 6, 0),
        st("m061_prop_geom_frieze_2x1", 3, 11),
    ]
    for wy in range(2, 11):
        if wy % 2 == 0:
            s4.append(st("m061_win_pastel_balcony_2x1", 1, wy))
            s4.append(st("kp_win_balc_sym", 4, wy))
            s4.append(st("m061_win_pastel_balcony_2x1", 6, wy))
        else:
            s4.append(st("kp_win_ribbon", 1, wy))
            s4.append(st("kp_win_casement_lit", 2, wy))
            s4.append(st("kp_win_ribbon", 4, wy))
            s4.append(st("kp_win_casement_lit", 6, wy))
            s4.append(st("kp_win_ribbon", 7, wy))
    for wx in (1, 2, 6, 7):
        s4.append(st("kp_win_casement_lit", wx, 11))
    s4.extend([
        st("kp_win_shop_2x1", 1, 12),
        st("kp_door_apt_2x1", 3, 12),
        st("kp_win_shop_2x1", 6, 12),
    ])
    buildings.append({
        "id": "m061_mint_white_striped_tower",
        "nameKo": "민트·화이트 수평줄무늬 아파트 타워",
        "nameEn": "Pastel Mint/White Striped Apartment Tower",
        "category": "residential",
        "interior": "apartment",
        "width": 9, "height": 13,
        "doorEvents": [{"x": 3, "y": 12, "w": 2, "h": 1}],
        "tags": ["스트라이프", "민트화이트", "파스텔고층", "여명거리", "striped", "mint-white", "pastel", "apartment"],
        "stamps": s4,
    })

    # 5. Green-glass & white futurist residential block (12x11)
    s5: list[dict[str, Any]] = [
        deck("kp_deck_teal", 0, 0, 12, 3),
        *walls("gl_wall_civic_white", 0, 3, 3, 12, ground_row=False),
        *walls("gl_wall_glass_dubai", 0, 4, 8, 12, ground_row=False),
        *walls("gl_wall_civic_white", 0, 9, 9, 12, ground_row=False),
        *walls("kp_wall_cream", 0, 10, 10, 12, ground_row=True),
        # Asymmetric futurist rooftop: greenhouse + solar + mechanical penthouse
        st("m061_prop_roof_greenhouse_3x2", 2, 0),
        st("kp_prop_solar_2x1", 6, 1),
        st("kp_prop_penthouse_2x2", 8, 0),
        st("kp_prop_antenna", 1, 1),
        # Futuristic skybridge glazed strip accents on central core
        st("m061_prop_skybridge_bay_2x1", 5, 3),
        st("m061_prop_skybridge_bay_2x1", 5, 6),
        st("m061_prop_skybridge_bay_2x1", 5, 9),
    ]
    for wx in (1, 2, 3, 8, 9, 10):
        s5.append(st("kp_win_ribbon", wx, 3))
        s5.append(st("kp_win_ribbon", wx, 9))
    for wy in (4, 5, 7, 8):
        s5.append(st("m061_win_solar_terrace_2x1", 1, wy))
        s5.append(st("kp_win_ribbon", 4, wy))
        s5.append(st("kp_win_ribbon", 5, wy))
        s5.append(st("kp_win_ribbon", 6, wy))
        s5.append(st("kp_win_ribbon", 7, wy))
        s5.append(st("m061_win_solar_terrace_2x1", 9, wy))
    s5.extend([
        st("m061_win_pastel_balcony_2x1", 1, 6),
        st("kp_win_ribbon", 4, 6),
        st("kp_win_ribbon", 7, 6),
        st("m061_win_pastel_balcony_2x1", 9, 6),
    ])
    s5.extend([
        st("kp_door_shop_2x1", 1, 10),
        st("gl_door_terminal_2x1", 5, 10),
        st("kp_door_shop_2x1", 9, 10),
    ])
    buildings.append({
        "id": "m061_green_glass_futurist_block",
        "nameKo": "그린글라스·화이트 퓨처리스트 주거블록",
        "nameEn": "Green-Glass & White Futurist Residential Block",
        "category": "residential",
        "interior": "apartment",
        "width": 12, "height": 11,
        "doorEvents": [
            {"x": 1, "y": 10, "w": 2, "h": 1},
            {"x": 5, "y": 10, "w": 2, "h": 1},
            {"x": 9, "y": 10, "w": 2, "h": 1},
        ],
        "tags": ["그린글라스", "퓨처리스트", "커튼월", "미래거리", "green-glass", "futurist", "curtain-wall", "modern"],
        "stamps": s5,
    })

    # 6. Coral-pink podium-shop residence (11x11)
    s6: list[dict[str, Any]] = [
        # Upper coral-pink residential tower (x=2..8, w=7, deck y=0..1, walls y=2..7)
        deck("kp_deck_cream", 2, 0, 7, 2),
        *walls("kp_wall_coral", 2, 2, 7, 7, ground_row=False),
        # Lower shop podium wings (x=0..1 and x=9..10, deck y=6..7)
        deck("kp_deck_conc", 0, 6, 2, 2),
        deck("kp_deck_conc", 9, 6, 2, 2),
        # Full-width 3-row commercial & residential lobby podium (x=0..10, y=8..10)
        *walls("kp_wall_cream", 0, 8, 10, 11, ground_row=True),
        # Grounded roof props
        st("kp_prop_penthouse_2x2", 4, 0),
        st("kp_prop_antenna", 2, 0),
        st("kp_prop_tank", 7, 0),
        # Commercial podium awnings & neutral blue shop signage
        st("kp_sign_shop_blue_2x1", 4, 8),
        st("kp_awning_teal_2x1", 1, 9),
        st("kp_awning_red_2x1", 8, 9),
    ]
    for wy in range(2, 8):
        s6.append(st("m061_win_pastel_balcony_2x1", 3, wy))
        s6.append(st("kp_win_casement_lit" if wy % 2 == 0 else "kp_win_balc_sym", 5, wy))
        s6.append(st("m061_win_pastel_balcony_2x1", 6, wy))
    for wx in (1, 2, 7, 8, 9):
        s6.append(st("kp_win_casement_lit" if wx in (2, 8) else "kp_win_casement", wx, 8))
    for wx in (4, 5, 6):
        s6.append(st("kp_win_monument_arch" if wx == 5 else "kp_win_casement_lit", wx, 9))
    s6.extend([
        st("kp_door_shop_2x1", 1, 10),
        st("kp_door_apt_2x1", 4, 10),
        st("kp_door_shop_2x1", 8, 10),
    ])
    buildings.append({
        "id": "m061_coral_podium_shop_res",
        "nameKo": "코랄핑크 상가포디움 주상복합",
        "nameEn": "Coral-Pink Podium-Shop Residence",
        "category": "mixed",
        "interior": "apartment",
        "width": 11, "height": 11,
        "doorEvents": [
            {"x": 1, "y": 10, "w": 2, "h": 1},
            {"x": 4, "y": 10, "w": 2, "h": 1},
            {"x": 8, "y": 10, "w": 2, "h": 1},
        ],
        "tags": ["코랄핑크", "주상복합", "상가포디움", "평양", "coral-pink", "podium", "shop-residence", "mixed-use"],
        "stamps": s6,
    })

    # 7. Solar-balcony pastel tower (10x12)
    s7: list[dict[str, Any]] = [
        deck("kp_deck_teal", 0, 0, 10, 3),
        *walls("kp_wall_mint", 0, 3, 9, 10, ground_row=False),
        *walls("kp_wall_panel", 0, 10, 11, 10, ground_row=True),
        # Dense grounded rooftop photovoltaic farm
        st("kp_prop_solar_2x1", 1, 0),
        st("kp_prop_solar_2x1", 4, 0),
        st("kp_prop_solar_2x1", 7, 0),
        st("gl_prop_solar_2x1", 2, 1),
        st("gl_prop_solar_2x1", 6, 1),
        st("kp_prop_hvac", 8, 1),
        st("m061_prop_geom_frieze_2x1", 4, 10),
    ]
    for wy in range(3, 10):
        s7.append(st("m061_win_solar_terrace_2x1", 1, wy))
        s7.append(st("m061_win_solar_terrace_2x1" if wy % 2 == 1 else "m061_win_pastel_balcony_2x1", 4, wy))
        s7.append(st("m061_win_solar_terrace_2x1", 7, wy))
    for wx in (1, 2, 7, 8):
        s7.append(st("kp_win_ribbon", wx, 10))
    s7.extend([
        st("kp_win_shop_2x1", 1, 11),
        st("kp_door_apt_2x1", 4, 11),
        st("kp_win_shop_2x1", 7, 11),
    ])
    buildings.append({
        "id": "m061_solar_balcony_pastel_tower",
        "nameKo": "태양광 발코니 파스텔 친환경 타워",
        "nameEn": "Solar-Balcony Pastel Tower",
        "category": "residential",
        "interior": "apartment",
        "width": 10, "height": 12,
        "doorEvents": [{"x": 4, "y": 11, "w": 2, "h": 1}],
        "tags": ["태양광", "발코니", "친환경타워", "여명거리", "solar-balcony", "eco", "pastel", "tower"],
        "stamps": s7,
    })

    # 8. Symmetrical spire-crowned highrise (12x14)
    s8: list[dict[str, Any]] = [
        # Tier 1: Symmetrical top spire belfry (x=4..7, w=4, deck y=0..1, walls y=2..4)
        deck("kp_deck_cream", 4, 0, 4, 2),
        *walls("kp_wall_cream", 4, 2, 4, 4, ground_row=False),
        # Tier 2: Flanking upper setback terraces (x=2..3 and x=8..9, deck y=3..4)
        deck("kp_deck_teal", 2, 3, 2, 2),
        deck("kp_deck_teal", 8, 3, 2, 2),
        # Unified mid pastel mint shaft (x=2..9, w=8, walls y=5..9)
        *walls("kp_wall_mint", 2, 5, 9, 8, ground_row=False),
        # Tier 3: Lower flanking stone terraces (x=0..1 and x=10..11, deck y=8..9)
        deck("kp_deck_cream", 0, 8, 2, 2),
        deck("kp_deck_cream", 10, 8, 2, 2),
        # Unified monumental cream-stone base (x=0..11, w=12, walls y=10..13)
        *walls("kp_wall_cream", 0, 10, 13, 12, ground_row=True),
        # Centered spire strictly on solid 4x2 top deck
        st("kp_prop_spire_2x2", 5, 0),
        st("kp_prop_mosaic_2x1", 5, 10),
        st("m061_prop_geom_frieze_2x1", 5, 12),
    ]
    for wy in (2, 3, 4):
        s8.append(st("kp_win_monument_arch", 5, wy))
        s8.append(st("kp_win_monument_arch", 6, wy))
    for wy in range(5, 10):
        s8.append(st("kp_win_balc_sym", 3, wy))
        s8.append(st("m061_win_pastel_balcony_2x1", 5, wy))
        s8.append(st("kp_win_balc_sym", 8, wy))
    for wx in (1, 3, 8, 10):
        s8.append(st("kp_win_monument_arch", wx, 10))
    for wx in (1, 2, 4, 5, 6, 7, 9, 10):
        s8.append(st("kp_win_casement_lit" if wx in (2, 5, 6, 9) else "kp_win_casement", wx, 11))
    for wx in (1, 3, 8, 10):
        s8.append(st("kp_win_casement_lit", wx, 12))
    s8.extend([
        st("kp_door_apt_2x1", 1, 13),
        st("kp_door_colonnade_2x1", 5, 13),
        st("kp_door_apt_2x1", 9, 13),
    ])
    buildings.append({
        "id": "m061_spire_crowned_highrise",
        "nameKo": "대칭 첨탑관 고층 아파트",
        "nameEn": "Symmetrical Spire-Crowned Highrise",
        "category": "residential",
        "interior": "apartment",
        "width": 12, "height": 14,
        "doorEvents": [
            {"x": 1, "y": 13, "w": 2, "h": 1},
            {"x": 5, "y": 13, "w": 2, "h": 1},
            {"x": 9, "y": 13, "w": 2, "h": 1},
        ],
        "tags": ["대칭고층", "첨탑", "기념비적", "평양", "symmetrical", "spire", "crowned", "highrise"],
        "stamps": s8,
    })

    # 9. Mint-and-coral duplex tower (10x11)
    s9: list[dict[str, Any]] = [
        # Left tall mint duplex wing (x=0..4, w=5, deck y=0..1, walls y=2..9)
        deck("kp_deck_teal", 0, 0, 5, 2),
        *walls("kp_wall_mint", 0, 2, 9, 5, ground_row=False),
        # Right stepped coral duplex wing (x=5..9, w=5, deck y=1..2, walls y=3..9)
        deck("kp_deck_cream", 5, 1, 5, 2),
        *walls("kp_wall_coral", 5, 3, 9, 5, ground_row=False),
        # Shared unified stone ground base (x=0..9, y=10)
        *walls("kp_wall_cream", 0, 10, 10, 10, ground_row=True),
        # Grounded rooftop props on each duplex deck
        st("kp_prop_solar_2x1", 1, 0),
        st("kp_prop_tank", 3, 0),
        st("kp_prop_penthouse_2x2", 6, 1),
        st("m061_prop_geom_frieze_2x1", 4, 9),
    ]
    for wy in range(2, 9):
        s9.append(st("m061_win_pastel_balcony_2x1", 1, wy))
        s9.append(st("kp_win_casement_lit" if wy % 2 == 0 else "kp_win_balc_sym", 3, wy))
    for wy in range(3, 9):
        s9.append(st("kp_win_balc_sym" if wy % 2 == 0 else "kp_win_casement_lit", 6, wy))
        s9.append(st("m061_win_pastel_balcony_2x1", 7, wy))
    s9.extend([
        st("kp_win_casement", 1, 9),
        st("kp_win_casement", 8, 9),
        st("kp_door_apt_2x1", 1, 10),
        st("kp_win_shop_2x1", 4, 10),
        st("kp_door_apt_2x1", 7, 10),
    ])
    buildings.append({
        "id": "m061_mint_coral_duplex_tower",
        "nameKo": "민트·코랄 듀플렉스 파스텔 타워",
        "nameEn": "Mint-and-Coral Duplex Tower",
        "category": "residential",
        "interior": "apartment",
        "width": 10, "height": 11,
        "doorEvents": [
            {"x": 1, "y": 10, "w": 2, "h": 1},
            {"x": 7, "y": 10, "w": 2, "h": 1},
        ],
        "tags": ["민트코랄", "듀플렉스", "투톤타워", "파스텔", "mint-coral", "duplex", "two-tone", "tower"],
        "stamps": s9,
    })

    # 10. Twin-bridge modern Pyongyang residence (14x13)
    s10: list[dict[str, Any]] = [
        # Left & right tall pastel mint towers (x=0..4 and x=9..13, deck y=0..1, walls y=2..11)
        deck("kp_deck_teal", 0, 0, 5, 2),
        deck("kp_deck_teal", 9, 0, 5, 2),
        *walls("kp_wall_mint", 0, 2, 11, 5, ground_row=False),
        *walls("kp_wall_mint", 9, 2, 11, 5, ground_row=False),
        # Elevated glazed skybridge deck & twin-level bridge bay (x=5..8, deck y=3..4, walls y=5..11)
        deck("kp_deck_cream", 5, 3, 4, 2),
        *walls("gl_wall_civic_white", 5, 5, 7, 4, ground_row=False),
        *walls("kp_wall_coral", 5, 8, 11, 4, ground_row=False),
        # Unified grand stone lobby base (x=0..13, y=12)
        *walls("kp_wall_cream", 0, 12, 12, 14, ground_row=True),
        # Grounded rooftop penthouses & skybridge solar array
        st("kp_prop_penthouse_2x2", 1, 0),
        st("kp_prop_hvac", 3, 0),
        st("kp_prop_hvac", 10, 0),
        st("kp_prop_penthouse_2x2", 11, 0),
        st("kp_prop_solar_2x1", 6, 3),
        # Twin panoramic diagrid skybridge spans
        st("m061_prop_skybridge_bay_2x1", 6, 5),
        st("m061_prop_skybridge_bay_2x1", 6, 7),
        st("kp_prop_mosaic_2x1", 6, 11),
    ]
    for wy in range(2, 12):
        s10.append(st("m061_win_pastel_balcony_2x1", 1, wy))
        s10.append(st("kp_win_balc_sym", 3, wy))
        s10.append(st("kp_win_balc_sym", 10, wy))
        s10.append(st("m061_win_pastel_balcony_2x1", 11, wy))
    s10.extend([
        st("kp_win_ribbon", 6, 6),
        st("kp_win_ribbon", 7, 6),
    ])
    for wy in (8, 9, 10):
        s10.append(st("m061_win_solar_terrace_2x1" if wy == 9 else "m061_win_pastel_balcony_2x1", 6, wy))
    s10.extend([
        st("kp_door_apt_2x1", 2, 12),
        st("kp_door_colonnade_2x1", 6, 12),
        st("kp_door_apt_2x1", 10, 12),
    ])
    buildings.append({
        "id": "m061_twin_bridge_residence",
        "nameKo": "트윈브릿지 모던 평양 레지던스",
        "nameEn": "Twin-Bridge Modern Pyongyang Residence",
        "category": "residential",
        "interior": "apartment",
        "width": 14, "height": 13,
        "doorEvents": [
            {"x": 2, "y": 12, "w": 2, "h": 1},
            {"x": 6, "y": 12, "w": 2, "h": 1},
            {"x": 10, "y": 12, "w": 2, "h": 1},
        ],
        "tags": ["스카이브릿지", "트윈타워", "연결교량", "여명거리", "twin-bridge", "skybridge", "pyongyang", "residence"],
        "stamps": s10,
    })

    # 11. Setback pastel penthouse tower (9x14)
    s11: list[dict[str, Any]] = [
        # Recessed top glass-and-cream penthouse pavilion (x=2..6, w=5, deck y=0..1, walls y=2..3)
        deck("kp_deck_cream", 2, 0, 5, 2),
        *walls("gl_wall_glass_dubai", 2, 2, 3, 5, ground_row=False),
        # Side setback penthouse sky-terraces (x=0..1 and x=7..8, deck y=2..3)
        deck("kp_deck_teal", 0, 2, 2, 2),
        deck("kp_deck_teal", 7, 2, 2, 2),
        # Main coral pastel residential shaft (x=0..8, y=4..11) & cream plinth (y=12..13)
        *walls("kp_wall_coral", 0, 4, 11, 9, ground_row=False),
        *walls("kp_wall_cream", 0, 12, 13, 9, ground_row=True),
        # Grounded rooftop solar + antenna on upper penthouse deck
        st("kp_prop_solar_2x1", 3, 0),
        st("kp_prop_antenna", 5, 0),
        st("m061_prop_skybridge_bay_2x1", 3, 2),
    ]
    for wx in (3, 4, 5):
        s11.append(st("kp_win_ribbon", wx, 3))
    for wy in range(4, 12):
        if wy % 2 == 0:
            s11.append(st("m061_win_pastel_balcony_2x1", 1, wy))
            s11.append(st("kp_win_balc_sym", 4, wy))
            s11.append(st("m061_win_pastel_balcony_2x1", 6, wy))
        else:
            s11.append(st("kp_win_balc_sym", 1, wy))
            s11.append(st("m061_win_solar_terrace_2x1", 3, wy))
            s11.append(st("kp_win_balc_sym", 7, wy))
    for wx in (1, 3, 5, 7):
        s11.append(st("kp_win_monument_arch", wx, 12))
    s11.extend([
        st("kp_win_shop_2x1", 1, 13),
        st("kp_door_colonnade_2x1", 3, 13),
        st("kp_win_shop_2x1", 6, 13),
    ])
    buildings.append({
        "id": "m061_setback_pastel_penthouse",
        "nameKo": "셋백 펜트하우스 파스텔 타워",
        "nameEn": "Setback Pastel Penthouse Tower",
        "category": "residential",
        "interior": "apartment",
        "width": 9, "height": 14,
        "doorEvents": [{"x": 3, "y": 13, "w": 2, "h": 1}],
        "tags": ["셋백", "펜트하우스", "코랄타워", "고층아파트", "setback", "penthouse", "pastel", "tower"],
        "stamps": s11,
    })

    # 12. Riverside teal terrace tower (12x10)
    s12: list[dict[str, Any]] = [
        # Cascading left-to-right riverside terraces
        # Tier 1 left wing (x=0..5, w=6, deck y=0..1, walls y=2..4)
        deck("kp_deck_teal", 0, 0, 6, 2),
        *walls("kp_wall_mint", 0, 2, 4, 6, ground_row=False),
        # Tier 2 mid terrace (x=6..8, w=3, deck y=3..4); combined x=0..8 walls y=5..6
        deck("kp_deck_teal", 6, 3, 3, 2),
        *walls("kp_wall_mint", 0, 5, 6, 9, ground_row=False),
        # Tier 3 right riverside terrace (x=9..11, w=3, deck y=5..6)
        deck("kp_deck_cream", 9, 5, 3, 2),
        # Full-width white & stone riverside base (x=0..11, y=7..9)
        *walls("gl_wall_civic_white", 0, 7, 8, 12, ground_row=False),
        *walls("kp_wall_cream", 0, 9, 9, 12, ground_row=True),
        # Grounded rooftop greenhouse on Tier 1, solar on Tier 2, HVAC on Tier 3
        st("m061_prop_roof_greenhouse_3x2", 1, 0),
        st("kp_prop_tank", 4, 0),
        st("kp_prop_solar_2x1", 6, 3),
        st("kp_prop_hvac", 10, 5),
        st("kp_awning_teal_2x1", 8, 8),
    ]
    for wy in (2, 3, 4):
        s12.append(st("m061_win_pastel_balcony_2x1", 1, wy))
        s12.append(st("kp_win_ribbon", 4, wy))
    for wy in (5, 6):
        s12.append(st("m061_win_pastel_balcony_2x1", 1, wy))
        s12.append(st("kp_win_balc_sym", 4, wy))
        s12.append(st("m061_win_solar_terrace_2x1", 6, wy))
    for wx in (1, 3, 5, 7, 9, 10):
        s12.append(st("kp_win_ribbon" if wx in (1, 5, 9) else "kp_win_casement_lit", wx, 7))
    for wx in (1, 2, 4, 5, 6):
        s12.append(st("kp_win_casement_lit" if wx % 2 == 0 else "kp_win_ribbon", wx, 8))
    s12.extend([
        st("kp_door_apt_2x1", 2, 9),
        st("kp_win_shop_2x1", 5, 9),
        st("kp_door_shop_2x1", 8, 9),
    ])
    buildings.append({
        "id": "m061_riverside_teal_terrace",
        "nameKo": "대동강변 틸 계단테라스 타워",
        "nameEn": "Riverside Teal Terrace Tower",
        "category": "residential",
        "interior": "apartment",
        "width": 12, "height": 10,
        "doorEvents": [
            {"x": 2, "y": 9, "w": 2, "h": 1},
            {"x": 8, "y": 9, "w": 2, "h": 1},
        ],
        "tags": ["강변타워", "계단테라스", "틸파스텔", "대동강", "riverside", "teal", "terrace", "cascading"],
        "stamps": s12,
    })

    # 13. Compact pastel studio tower (6x10)
    s13: list[dict[str, Any]] = [
        deck("kp_deck_teal", 0, 0, 6, 2),
        *walls("kp_wall_mint", 0, 2, 7, 6, ground_row=False),
        *walls("kp_wall_coral", 0, 8, 8, 6, ground_row=False),
        *walls("kp_wall_cream", 0, 9, 9, 6, ground_row=True),
        # Grounded rooftop mechanicals on compact 6x2 deck
        st("kp_prop_penthouse_2x2", 2, 0),
        st("kp_prop_antenna", 1, 0),
        st("m061_prop_geom_frieze_2x1", 2, 8),
    ]
    for wy in range(2, 8):
        if wy % 2 == 0:
            s13.append(st("m061_win_pastel_balcony_2x1", 2, wy))
        else:
            s13.append(st("kp_win_balc_sym", 1, wy))
            s13.append(st("kp_win_casement_lit", 2, wy))
            s13.append(st("kp_win_casement", 3, wy))
            s13.append(st("kp_win_balc_sym", 4, wy))
    s13.extend([
        st("kp_win_casement_lit", 1, 8),
        st("kp_win_casement_lit", 4, 8),
        st("kp_door_apt_2x1", 2, 9),
    ])
    buildings.append({
        "id": "m061_compact_pastel_studio",
        "nameKo": "컴팩트 파스텔 스튜디오 타워",
        "nameEn": "Compact Pastel Studio Tower",
        "category": "residential",
        "interior": "apartment",
        "width": 6, "height": 10,
        "doorEvents": [{"x": 2, "y": 9, "w": 2, "h": 1}],
        "tags": ["컴팩트", "슬림타워", "스튜디오", "파스텔", "compact", "slim", "studio", "pastel", "tower"],
        "stamps": s13,
    })

    # 14. Cream-stone base & mint upper tower (10x12)
    s14: list[dict[str, Any]] = [
        deck("kp_deck_teal", 0, 0, 10, 2),
        *walls("kp_wall_mint", 0, 2, 6, 10, ground_row=False),
        *walls("kp_wall_cream", 0, 7, 11, 10, ground_row=True),
        # Grounded spire & symmetrical flanking solar arrays
        st("kp_prop_solar_2x1", 1, 0),
        st("kp_prop_spire_2x2", 4, 0),
        st("kp_prop_solar_2x1", 7, 0),
        st("kp_prop_mosaic_2x1", 4, 7),
    ]
    for wy in range(2, 7):
        s14.append(st("m061_win_pastel_balcony_2x1", 1, wy))
        s14.append(st("kp_win_balc_sym", 4, wy))
        s14.append(st("kp_win_balc_sym", 5, wy))
        s14.append(st("m061_win_pastel_balcony_2x1", 7, wy))
    for wx in (1, 2, 7, 8):
        s14.append(st("kp_win_casement_lit", wx, 7))
    for wx in (1, 3, 4, 5, 6, 8):
        s14.append(st("kp_win_monument_arch", wx, 8))
    for wy in (9, 10):
        for wx in (1, 2, 4, 5, 7, 8):
            s14.append(st("kp_win_casement_lit" if (wx + wy) % 2 == 0 else "kp_win_casement", wx, wy))
    s14.extend([
        st("kp_win_shop_2x1", 1, 11),
        st("kp_door_colonnade_2x1", 4, 11),
        st("kp_win_shop_2x1", 7, 11),
    ])
    buildings.append({
        "id": "m061_cream_stone_mint_upper",
        "nameKo": "크림석재 기단·민트 상층 주거타워",
        "nameEn": "Cream-Stone Base & Mint Upper Tower",
        "category": "residential",
        "interior": "apartment",
        "width": 10, "height": 12,
        "doorEvents": [{"x": 4, "y": 11, "w": 2, "h": 1}],
        "tags": ["석재기단", "민트상층", "열주현관", "평양", "cream-stone", "mint-upper", "colonnade", "tower"],
        "stamps": s14,
    })

    # 15. Modern concrete-and-teal residential block (12x8)
    s15: list[dict[str, Any]] = [
        deck("kp_deck_conc", 0, 0, 12, 2),
        *walls("kp_wall_panel", 0, 2, 6, 12, ground_row=False),
        *walls("kp_wall_mint", 0, 7, 7, 12, ground_row=True),
        # Grounded rooftop utility row
        st("kp_prop_penthouse_2x2", 2, 0),
        st("kp_prop_solar_2x1", 5, 0),
        st("kp_prop_tank", 8, 0),
        st("kp_prop_hvac", 10, 0),
        st("kp_prop_mosaic_2x1", 5, 2),
    ]
    for wx in (1, 2, 3, 8, 9, 10):
        s15.append(st("kp_win_ribbon", wx, 2))
    for wy in range(3, 7):
        s15.append(st("m061_win_solar_terrace_2x1" if wy % 2 == 1 else "m061_win_pastel_balcony_2x1", 1, wy))
        s15.append(st("kp_win_ribbon", 4, wy))
        s15.append(st("m061_win_pastel_balcony_2x1" if wy % 2 == 1 else "m061_win_solar_terrace_2x1", 5, wy))
        s15.append(st("kp_win_ribbon", 7, wy))
        s15.append(st("m061_win_solar_terrace_2x1" if wy % 2 == 1 else "m061_win_pastel_balcony_2x1", 9, wy))
    s15.extend([
        st("kp_door_apt_2x1", 2, 7),
        st("kp_win_shop_2x1", 5, 7),
        st("kp_door_apt_2x1", 8, 7),
    ])
    buildings.append({
        "id": "m061_concrete_teal_block",
        "nameKo": "모던 콘크리트·틸 중층 주거블록",
        "nameEn": "Modern Concrete-and-Teal Residential Block",
        "category": "residential",
        "interior": "apartment",
        "width": 12, "height": 8,
        "doorEvents": [
            {"x": 2, "y": 7, "w": 2, "h": 1},
            {"x": 8, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["콘크리트", "틸블록", "판상형", "중층아파트", "concrete", "teal", "slab", "modernist"],
        "stamps": s15,
    })

    # 16. Stepped-crown apartment landmark (11x14)
    s16: list[dict[str, Any]] = [
        # Upper white-glazed crown tower (x=2..8, w=7, deep teal deck y=0..2, walls y=3..6)
        deck("kp_deck_teal", 2, 0, 7, 3),
        *walls("gl_wall_civic_white", 2, 3, 6, 7, ground_row=False),
        # Lower flanking terrace shoulders (x=0..1 and x=9..10, deck y=5..6)
        deck("kp_deck_cream", 0, 5, 2, 2),
        deck("kp_deck_cream", 9, 5, 2, 2),
        # Broad mint body (x=0..10, y=7..11) + cream stone podium (y=12..13)
        *walls("kp_wall_mint", 0, 7, 11, 11, ground_row=False),
        *walls("kp_wall_cream", 0, 12, 13, 11, ground_row=True),
        # Centered orbital crown strictly on 7x3 top deck + symmetric antennas
        st("m061_prop_ryomyong_crown_3x2", 4, 0),
        st("kp_prop_antenna", 3, 0),
        st("kp_prop_antenna", 7, 0),
        st("m061_prop_skybridge_bay_2x1", 4, 3),
        st("m061_prop_geom_frieze_2x1", 4, 11),
    ]
    s16.extend([
        st("kp_win_ribbon", 3, 3),
        st("kp_win_ribbon", 7, 3),
    ])
    for wy in (4, 5, 6):
        s16.append(st("kp_win_ribbon", 3, wy))
        s16.append(st("m061_win_pastel_balcony_2x1", 4, wy))
        s16.append(st("kp_win_ribbon", 7, wy))
    for wy in range(7, 11):
        s16.append(st("m061_win_pastel_balcony_2x1", 1, wy))
        s16.append(st("m061_win_solar_terrace_2x1" if wy % 2 == 0 else "m061_win_pastel_balcony_2x1", 4, wy))
        s16.append(st("m061_win_pastel_balcony_2x1", 8, wy))
    for wx in (1, 2, 8, 9):
        s16.append(st("kp_win_balc_sym", wx, 11))
    for wx in (1, 3, 5, 7, 9):
        s16.append(st("kp_win_monument_arch", wx, 12))
    s16.extend([
        st("kp_door_colonnade_2x1", 2, 13),
        st("kp_win_monument_arch", 5, 13),
        st("kp_door_colonnade_2x1", 7, 13),
    ])
    buildings.append({
        "id": "m061_stepped_crown_landmark",
        "nameKo": "스텝드 크라운 아파트 랜드마크",
        "nameEn": "Stepped-Crown Apartment Landmark",
        "category": "residential",
        "interior": "apartment",
        "width": 11, "height": 14,
        "doorEvents": [
            {"x": 2, "y": 13, "w": 2, "h": 1},
            {"x": 7, "y": 13, "w": 2, "h": 1},
        ],
        "tags": ["스텝드크라운", "랜드마크", "미래거리", "오비탈크라운", "stepped-crown", "landmark", "highrise"],
        "stamps": s16,
    })

    # 17. Geometric-frieze pastel residence (8x7)
    s17: list[dict[str, Any]] = [
        # Glazed jade-green pitched 2-row Korean-modernist roof (y=0..1)
        *sloped_roof("kp_roof_green", 0, 0, 8, 2),
        *walls("kp_wall_coral", 0, 2, 5, 8, ground_row=False),
        *walls("kp_wall_cream", 0, 6, 6, 8, ground_row=True),
        # Signature pastel geometric ceramic relief friezes
        st("m061_prop_geom_frieze_2x1", 3, 2),
        st("kp_prop_mosaic_2x1", 3, 5),
    ]
    for wx in (1, 6):
        s17.append(st("kp_win_balc_sym", wx, 2))
        s17.append(st("kp_win_casement_lit", wx, 5))
    for wy in (3, 4):
        s17.append(st("kp_win_balc_sym", 1, wy))
        s17.append(st("m061_win_pastel_balcony_2x1", 3, wy))
        s17.append(st("kp_win_balc_sym", 6, wy))
    s17.extend([
        st("kp_win_casement_lit", 1, 6),
        st("kp_door_apt_2x1", 3, 6),
        st("kp_win_casement_lit", 6, 6),
    ])
    buildings.append({
        "id": "m061_geom_frieze_pastel_res",
        "nameKo": "기하프리즈 파스텔 저층 레지던스",
        "nameEn": "Geometric-Frieze Pastel Residence",
        "category": "residential",
        "interior": "apartment",
        "width": 8, "height": 7,
        "doorEvents": [{"x": 3, "y": 6, "w": 2, "h": 1}],
        "tags": ["기하프리즈", "모자이크타일", "청기와지붕", "파스텔주택", "geometric-frieze", "mosaic", "pastel", "residence"],
        "stamps": s17,
    })

    # 18. L-wing pastel residential complex (13x11)
    s18: list[dict[str, Any]] = [
        # Tall left mint corner tower wing (x=0..5, w=6, deck y=0..1, walls y=2..9)
        deck("kp_deck_teal", 0, 0, 6, 2),
        *walls("kp_wall_mint", 0, 2, 9, 6, ground_row=False),
        # Lower right coral residential bar (x=6..12, w=7, deck y=4..5, walls y=6..9)
        deck("kp_deck_cream", 6, 4, 7, 2),
        *walls("kp_wall_coral", 6, 6, 9, 7, ground_row=False),
        # Unified continuous ground-floor cream stone arcade (x=0..12, y=10)
        *walls("kp_wall_cream", 0, 10, 10, 13, ground_row=True),
        # Grounded rooftop penthouse on tall wing + rooftop greenhouse on lower L-wing
        st("kp_prop_penthouse_2x2", 2, 0),
        st("kp_prop_antenna", 4, 0),
        st("kp_prop_hvac", 7, 4),
        st("m061_prop_roof_greenhouse_3x2", 9, 4),
        # Shopfront awnings along lower right commercial arcade
        st("kp_awning_teal_2x1", 7, 9),
        st("kp_awning_teal_2x1", 10, 9),
    ]
    for wy in range(2, 10):
        s18.append(st("m061_win_pastel_balcony_2x1" if wy % 2 == 0 else "m061_win_solar_terrace_2x1", 1, wy))
        s18.append(st("kp_win_balc_sym", 4, wy))
    for wy in (6, 7, 8):
        s18.append(st("m061_win_pastel_balcony_2x1", 7, wy))
        s18.append(st("kp_win_casement_lit" if wy == 7 else "kp_win_balc_sym", 9, wy))
        s18.append(st("m061_win_pastel_balcony_2x1", 10, wy))
    s18.extend([
        st("kp_door_apt_2x1", 2, 10),
        st("kp_door_shop_2x1", 7, 10),
        st("kp_door_shop_2x1", 10, 10),
    ])
    buildings.append({
        "id": "m061_l_wing_pastel_complex",
        "nameKo": "L자형 파스텔 복합 주거단지",
        "nameEn": "L-Wing Pastel Residential Complex",
        "category": "mixed",
        "interior": "apartment",
        "width": 13, "height": 11,
        "doorEvents": [
            {"x": 2, "y": 10, "w": 2, "h": 1},
            {"x": 7, "y": 10, "w": 2, "h": 1},
            {"x": 10, "y": 10, "w": 2, "h": 1},
        ],
        "tags": ["L자복합", "주거단지", "옥상온실", "파스텔", "l-wing", "complex", "pastel", "mixed-use"],
        "stamps": s18,
    })

    # 19. Rooftop-garden eco pastel tower (9x11)
    s19: list[dict[str, Any]] = [
        deck("kp_deck_teal", 0, 0, 9, 3),
        *walls("gl_wall_civic_white", 0, 3, 5, 9, ground_row=False),
        *walls("kp_wall_mint", 0, 6, 9, 9, ground_row=False),
        *walls("kp_wall_cream", 0, 10, 10, 9, ground_row=True),
        # Lush eco rooftop: centered greenhouse pavilion flanked by twin utility units
        st("kp_prop_hvac", 1, 1),
        st("m061_prop_roof_greenhouse_3x2", 3, 0),
        st("kp_prop_tank", 7, 1),
        st("m061_prop_skybridge_bay_2x1", 3, 5),
    ]
    for wy in (3, 4):
        s19.append(st("m061_win_solar_terrace_2x1", 1, wy))
        s19.append(st("kp_win_ribbon", 4, wy))
        s19.append(st("m061_win_solar_terrace_2x1", 6, wy))
    s19.extend([
        st("kp_win_ribbon", 1, 5),
        st("kp_win_ribbon", 7, 5),
    ])
    for wy in range(6, 10):
        s19.append(st("m061_win_pastel_balcony_2x1", 1, wy))
        s19.append(st("kp_win_balc_sym", 4, wy))
        s19.append(st("m061_win_pastel_balcony_2x1", 6, wy))
    s19.extend([
        st("kp_win_shop_2x1", 1, 10),
        st("kp_door_apt_2x1", 3, 10),
        st("kp_win_shop_2x1", 6, 10),
    ])
    buildings.append({
        "id": "m061_rooftop_garden_eco_tower",
        "nameKo": "옥상정원 에코 파스텔 타워",
        "nameEn": "Rooftop-Garden Eco Pastel Tower",
        "category": "residential",
        "interior": "apartment",
        "width": 9, "height": 11,
        "doorEvents": [{"x": 3, "y": 10, "w": 2, "h": 1}],
        "tags": ["옥상정원", "에코타워", "온실", "녹색건축", "여명거리", "rooftop-garden", "eco", "greenhouse", "pastel"],
        "stamps": s19,
    })

    # 20. Flagship Ryomyong landmark super-tower (14x14)
    s20: list[dict[str, Any]] = [
        # Central flagship high-rise shaft (x=4..9, w=6, deep 3-row teal roof deck y=0..2)
        deck("kp_deck_teal", 4, 0, 6, 3),
        *walls("kp_wall_mint", 4, 3, 6, 6, ground_row=False),
        *walls("gl_wall_civic_white", 4, 7, 8, 6, ground_row=False),
        # Symmetrical flanking eco-terrace garden wings (x=0..3 and x=10..13, w=4, deck y=7..8)
        deck("kp_deck_cream", 0, 7, 4, 2),
        deck("kp_deck_cream", 10, 7, 4, 2),
        # Unified grand Ryomyong podium & lower residential shafts (x=0..13, y=9..13)
        *walls("kp_wall_coral", 0, 9, 9, 14, ground_row=False),
        *walls("kp_wall_mint", 0, 10, 11, 14, ground_row=False),
        *walls("kp_wall_cream", 0, 12, 13, 14, ground_row=True),
        # Flagship spire + twin mechanicals strictly inside 6x3 central deck parapet
        st("kp_prop_spire_2x2", 6, 0),
        st("kp_prop_hvac", 5, 1),
        st("kp_prop_tank", 8, 1),
        # Twin mirrored rooftop eco-greenhouses strictly inside 4x2 flanking wing decks
        st("m061_prop_roof_greenhouse_3x2", 1, 7),
        st("m061_prop_roof_greenhouse_3x2", 10, 7),
        # Signature skybridge & geometric architectural friezes along central axis
        st("m061_prop_skybridge_bay_2x1", 6, 3),
        st("m061_prop_skybridge_bay_2x1", 6, 7),
        st("m061_prop_geom_frieze_2x1", 6, 9),
        st("kp_prop_mosaic_2x1", 6, 12),
    ]
    # Central shaft windows (y=3..8)
    s20.extend([
        st("kp_win_ribbon", 5, 3),
        st("kp_win_ribbon", 8, 3),
        st("kp_win_ribbon", 5, 7),
        st("kp_win_ribbon", 8, 7),
    ])
    for wy in (4, 5, 6, 8):
        s20.append(st("kp_win_balc_sym", 5, wy))
        s20.append(st("m061_win_pastel_balcony_2x1" if wy in (4, 6) else "m061_win_solar_terrace_2x1", 6, wy))
        s20.append(st("kp_win_balc_sym", 8, wy))
    # Coral transition frieze row (y=9)
    for wx in (1, 2, 4, 9, 11, 12):
        s20.append(st("kp_win_ribbon", wx, 9))
    # Broad lower mint wings (y=10..11)
    for wy in (10, 11):
        s20.append(st("m061_win_pastel_balcony_2x1", 1, wy))
        s20.append(st("kp_win_balc_sym", 4, wy))
        s20.append(st("m061_win_solar_terrace_2x1" if wy == 10 else "m061_win_pastel_balcony_2x1", 6, wy))
        s20.append(st("kp_win_balc_sym", 9, wy))
        s20.append(st("m061_win_pastel_balcony_2x1", 11, wy))
    # Monumental colonnade stone podium (y=12..13)
    for wx in (1, 2, 4, 9, 11, 12):
        s20.append(st("kp_win_monument_arch" if wx in (1, 4, 9, 12) else "kp_win_casement_lit", wx, 12))
    s20.extend([
        st("kp_door_apt_2x1", 1, 13),
        st("kp_win_shop_2x1", 3, 13),
        st("kp_door_colonnade_2x1", 6, 13),
        st("kp_win_shop_2x1", 9, 13),
        st("kp_door_apt_2x1", 11, 13),
    ])
    buildings.append({
        "id": "m061_ryomyong_flagship_supertower",
        "nameKo": "평양 여명거리 랜드마크 초고층 슈퍼타워",
        "nameEn": "Flagship Ryomyong Landmark Super-Tower",
        "category": "residential",
        "interior": "apartment",
        "width": 14, "height": 14,
        "doorEvents": [
            {"x": 1, "y": 13, "w": 2, "h": 1},
            {"x": 6, "y": 13, "w": 2, "h": 1},
            {"x": 11, "y": 13, "w": 2, "h": 1},
        ],
        "tags": ["여명거리", "초고층", "슈퍼타워", "랜드마크", "첨탑", "옥상온실", "flagship", "ryomyong", "supertower", "landmark"],
        "stamps": s20,
    })

    return buildings


def main() -> None:
    bespoke = build_bespoke_parts()
    print(f"[{PACK_ID}] generated {len(bespoke)} bespoke parts: {', '.join(bespoke)}")
    buildings = build_20_buildings()
    build_modern_pack(PACK_ID, PACK_CODE, REGION, PACK_TITLE, buildings)


if __name__ == "__main__":
    main()
