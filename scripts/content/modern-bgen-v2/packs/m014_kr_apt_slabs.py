"""Pack `m014_kr_apt_slabs` — Korean Apartment Complex & Jusangbokhap 20-Building Pack (`kr`).

Authors 6 bespoke 16px modular parts (`m014_*`) plus 20 distinct Korean apartment complex
buildings (1980s Jugong slabs, staircase slabs, pastel brand slabs, high-rise towers,
L-shaped corner & sky-bridge twin blocks, piloti luxury towers, terraced hill apartments,
jusangbokhap mixed-use mall towers, brick boutique apartments, and essential complex
facilities: management office, kindergarten, gyeongnodang senior center, complex sangga).

Run:
    PYTHONPATH=harness/building-gen python3 scripts/content/modern-bgen-v2/packs/m014_kr_apt_slabs.py
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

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

PACK_ID = "m014_kr_apt_slabs"
PACK_CODE = "m014"
REGION = "kr"
PACK_TITLE = "한국 아파트 단지·주상복합 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# 6 Bespoke Korean Apartment Parts (`m014_*`)
# ---------------------------------------------------------------------------

def make_m014_prop_dong_102_1x1() -> Image.Image:
    """16x16 Korean apartment 102-dong emerald-stripe wall badge (`102동 번호판`)."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    g_out = rc("midori", 0)
    g_mid = rc("midori", 3)
    g_hi = rc("midori", 4)
    n_dk = rc("navy", 1)
    w_hi = rc("white", 6)
    cw_mid = rc("coolwhite", 4)
    cw_lo = rc("coolwhite", 2)

    # Outer architectural badge plate
    _fill(im, 2, 2, 14, 14, g_out)
    _fill(im, 3, 3, 13, 13, w_hi)
    # Classic 1990s Jugong/Jugong-green header accent bar
    _fill(im, 3, 3, 13, 5, g_mid)
    _fill(im, 3, 3, 13, 4, g_hi)
    _fill(im, 3, 12, 13, 13, cw_mid)
    _fill(im, 3, 14, 14, 15, cw_lo)

    # Crisp pixel numerals "102" (y=6..11)
    # '1' at x=4
    _fill(im, 4, 6, 5, 11, n_dk)
    # '0' at x=6..8
    _fill(im, 6, 6, 9, 11, n_dk)
    _fill(im, 7, 7, 8, 10, w_hi)
    # '2' at x=10..12
    _fill(im, 10, 6, 13, 7, n_dk)
    _set(im, 12, 7, n_dk)
    _fill(im, 10, 8, 13, 9, n_dk)
    _set(im, 10, 9, n_dk)
    _fill(im, 10, 10, 13, 11, n_dk)
    return im


def make_m014_prop_dong_201_2x1() -> Image.Image:
    """32x16 Modern Korean brand high-rise apartment dong crest (`201동 브랜드 명판`)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    n_out = rc("navy", 0)
    n_dk = rc("navy", 1)
    n_mid = rc("navy", 2)
    t_mid = rc("teal", 3)
    t_hi = rc("teal", 4)
    o_hi = rc("orange", 4)
    w_hi = rc("white", 6)
    cw_mid = rc("coolwhite", 4)
    cw_lo = rc("coolwhite", 2)

    # Wide architectural brand header plate
    _fill(im, 1, 2, 31, 14, n_out)
    _fill(im, 2, 3, 30, 13, n_dk)
    # Left supergraphic brand ribbon (teal + warm orange highlight)
    _fill(im, 2, 3, 9, 13, t_mid)
    _fill(im, 2, 3, 9, 4, t_hi)
    _fill(im, 4, 5, 7, 11, o_hi)
    _fill(im, 5, 6, 7, 10, w_hi)
    # Right crisp bright nameplate field
    _fill(im, 10, 3, 30, 13, w_hi)
    _fill(im, 10, 3, 30, 4, cw_mid)
    _fill(im, 10, 12, 30, 13, cw_mid)

    # Crisp pixel numerals "201" + mini '동' glyph
    # '2' at x=12..14
    _fill(im, 12, 5, 15, 6, n_dk)
    _set(im, 14, 6, n_dk)
    _fill(im, 12, 7, 15, 8, n_dk)
    _set(im, 12, 8, n_dk)
    _fill(im, 12, 9, 15, 10, n_dk)
    # '0' at x=16..18
    _fill(im, 16, 5, 19, 10, n_dk)
    _fill(im, 17, 6, 18, 9, w_hi)
    # '1' at x=20
    _fill(im, 20, 5, 21, 10, n_dk)
    # Mini Hangul '동' syllable block at x=23..28
    _fill(im, 23, 5, 28, 6, t_mid)
    _set(im, 23, 6, t_mid)
    _fill(im, 23, 7, 28, 8, t_mid)
    _set(im, 25, 8, t_mid)
    _fill(im, 24, 9, 27, 11, n_mid)
    _set(im, 25, 10, w_hi)

    # Grounded wall drop shadow
    _fill(im, 2, 14, 30, 15, cw_lo)
    return im


def make_m014_crown_apt_gable_4x2() -> Image.Image:
    """64x32 Korean apartment sloped gable rooftop mechanical cap (`아파트 경사지붕 캡 4x2`).

    Sits solidly on top of flat parapet roof decks (`kr_deck_conc` / `kr_deck_tile`),
    depicting the iconic sloped terracotta hip/gable elevator machine-room cap seen on
    1990s-2010s Korean apartment complexes.
    """
    im = Image.new("RGBA", (64, 32), TRANSPARENT)
    r_out = rc("rooftile", 0)
    r_dk = rc("rooftile", 1)
    r_lo = rc("rooftile", 2)
    r_mid = rc("rooftile", 3)
    r_hi = rc("rooftile", 4)
    r_top = rc("rooftile", 5)

    w_out = rc("concrete", 0)
    w_lo = rc("coolwhite", 2)
    w_mid = rc("coolwhite", 4)
    w_hi = rc("white", 6)
    st_dk = rc("steel", 1)
    st_mid = rc("steel", 3)
    st_hi = rc("steel", 5)

    # 1. Sloped 3/4 hip-gable roof crown (y=2..18, tapered top ridge x=10..54 -> eave x=2..62)
    for y in range(2, 19):
        t = (y - 2) / 16.0
        inset = int(round((1.0 - t) * 8))
        x0 = 2 + inset
        x1 = 62 - inset
        _set(im, x0, y, r_out)
        _set(im, x1 - 1, y, r_out)
        if y == 2:
            _fill(im, x0, y, x1, y + 1, r_out)
        elif y == 3:
            # Crisp ridge cap catching top-left sun
            _fill(im, x0 + 1, y, x1 - 1, y + 1, w_hi)
        elif y == 4:
            _fill(im, x0 + 1, y, x1 - 1, y + 1, r_top)
        elif y == 17:
            # Crisp white fascia eave trim
            _fill(im, x0 + 1, y, x1 - 1, y + 1, w_hi)
        elif y == 18:
            _fill(im, x0, y, x1, y + 1, r_out)
        else:
            for x in range(x0 + 1, x1 - 1):
                # Left sunlit facet vs right slightly shaded facet + tile course ribs
                in_left_hip = (x - x0) < (y - 2) // 2 + 3
                in_right_hip = (x1 - 1 - x) < (y - 2) // 2 + 3
                if y % 3 == 0:
                    col = r_lo if in_right_hip else r_mid
                elif x % 4 == 0:
                    col = r_dk if in_right_hip else r_lo
                elif in_left_hip:
                    col = r_top if y < 10 else r_hi
                elif in_right_hip:
                    col = r_lo
                else:
                    col = r_hi if y < 9 else r_mid
                _set(im, x, y, col)

    # 2. Coolwhite plastered elevator machine room body underneath eaves (x=6..58, y=19..29)
    _fill(im, 6, 19, 58, 30, w_out)
    _fill(im, 7, 19, 57, 29, w_mid)
    _fill(im, 7, 19, 57, 21, w_lo)     # deep under-eave cast shadow
    _fill(im, 7, 21, 10, 29, w_hi)     # sunlit left pilaster
    _fill(im, 54, 21, 57, 29, w_lo)    # right shade

    # Central horizontal architectural cornice groove + 3 louvered mechanical vents
    _fill(im, 7, 28, 57, 29, rc("concrete", 3))
    for vx in (14, 27, 40):
        _fill(im, vx, 22, vx + 10, 27, st_dk)
        _fill(im, vx + 1, 23, vx + 9, 26, st_mid)
        _fill(im, vx + 1, 24, vx + 9, 25, st_dk)
        _fill(im, vx, 27, vx + 10, 28, st_hi)

    # 3. Grounded concrete plinth & contact shadow on roof deck (y=29..31)
    _fill(im, 5, 29, 59, 30, rc("concrete", 2))
    _fill(im, 4, 30, 60, 32, rc("concrete", 1))
    return im


def make_m014_porch_piloti_3x1() -> Image.Image:
    """48x16 Ground-floor open piloti bay (`필로티 기둥·보행통로 3x1`), 100% opaque structural."""
    im = Image.new("RGBA", (48, 16), rc("concrete", 1))
    c_out = rc("concrete", 0)
    c_dk = rc("concrete", 1)
    c_lo = rc("concrete", 2)
    c_mid = rc("concrete", 4)
    c_hi = rc("concrete", 5)
    cw_hi = rc("coolwhite", 5)
    st_out = rc("stone", 0)
    st_mid = rc("stone", 3)
    st_hi = rc("stone", 5)
    pv_mid = rc("pavement", 4)
    pv_lo = rc("pavement", 2)
    gl_dk = rc("glass", 1)
    gl_mid = rc("glass", 3)
    gl_hi = rc("glass", 5)
    ink_sh = rc("asphalt", 1)

    # Upper structural transfer beam across full width (y=0..3)
    _fill(im, 0, 0, 48, 1, c_out)
    _fill(im, 0, 1, 48, 2, cw_hi)
    _fill(im, 0, 2, 48, 3, c_mid)
    _fill(im, 0, 3, 48, 4, c_out)

    # Recessed shadowed piloti undercroft interior (x=8..40, y=4..13)
    _fill(im, 8, 4, 40, 7, ink_sh)     # deep ceiling soffit shadow
    _fill(im, 8, 7, 40, 12, c_dk)      # recessed rear lobby/mailbox wall
    # Recessed illuminated glass lobby screen & stainless parcel lockers inside piloti
    _fill(im, 13, 6, 25, 12, c_out)
    _fill(im, 14, 7, 24, 11, gl_mid)
    _fill(im, 14, 7, 24, 8, gl_dk)
    _set(im, 16, 9, gl_hi); _set(im, 21, 8, gl_hi)
    _fill(im, 18, 7, 19, 11, c_hi)
    # Parcel/mailbox bank on right recessed alcove
    _fill(im, 28, 7, 36, 12, rc("steel", 1))
    _fill(im, 29, 8, 35, 11, rc("steel", 4))
    _fill(im, 29, 9, 35, 10, rc("steel", 2))
    _fill(im, 32, 8, 33, 11, rc("steel", 2))

    # Ground-level paved piloti walkway floor (y=12..15)
    _fill(im, 8, 12, 40, 13, pv_lo)
    _fill(im, 8, 13, 40, 15, pv_mid)
    for px_x in range(12, 40, 6):
        _fill(im, px_x, 13, px_x + 1, 15, pv_lo)
    _fill(im, 0, 15, 48, 16, st_out)

    # Left & Right stone-clad structural piloti columns (x=0..8 and x=40..48)
    for cx0, cx1 in ((0, 8), (40, 48)):
        _fill(im, cx0, 3, cx1, 15, c_out)
        _fill(im, cx0 + 1, 4, cx1 - 1, 14, st_mid)
        _fill(im, cx0 + 1, 4, cx0 + 3, 14, st_hi)  # sunlit left edge
        _fill(im, cx1 - 2, 4, cx1 - 1, 14, c_lo)   # shaded right edge
        # Horizontal stone ashlar joint lines on column
        for jy in (7, 11):
            _fill(im, cx0 + 1, jy, cx1 - 1, jy + 1, c_lo)
        # Base granite plinth cap
        _fill(im, cx0, 13, cx1, 15, c_dk)
        _fill(im, cx0 + 1, 13, cx1 - 1, 14, c_hi)
    return im


def make_m014_prop_brand_stripe_1x2() -> Image.Image:
    """16x32 Modern Korean brand apartment vertical pastel supergraphic accent (`브랜드 포인트띠`)."""
    im = Image.new("RGBA", (16, 32), TRANSPARENT)
    t_out = rc("teal", 0)
    t_lo = rc("teal", 2)
    t_mid = rc("teal", 3)
    t_hi = rc("teal", 4)
    o_mid = rc("orange", 3)
    o_hi = rc("orange", 4)
    w_hi = rc("white", 6)
    cw_lo = rc("coolwhite", 2)

    # Vertical modern supergraphic accent stripe (x=3..13) with clean horizontal reveals
    _fill(im, 3, 0, 13, 32, t_out)
    _fill(im, 4, 0, 10, 32, t_mid)
    _fill(im, 4, 0, 6, 32, t_hi)
    # Warm apricot/orange secondary ribbon on right
    _fill(im, 10, 0, 12, 32, o_mid)
    _fill(im, 10, 0, 11, 32, o_hi)
    # Crisp white floor slab reveal grooves
    for gy in (0, 15, 16, 31):
        _fill(im, 3, gy, 13, gy + 1, w_hi if gy in (0, 16) else t_lo)
    # Subtle drop shadow along right edge
    _fill(im, 13, 0, 14, 32, cw_lo)
    return im


def make_m014_skybridge_apt_2x2() -> Image.Image:
    """32x32 Elevated enclosed apartment sky-bridge (`스카이브릿지 2x2`).

    Spans cleanly across full width (x=0..31) so both left and right flanking apartment
    towers fuse into a single 8-connected structure with zero floating pixels.
    """
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    c_out = rc("concrete", 0)
    c_dk = rc("concrete", 1)
    c_lo = rc("concrete", 2)
    c_mid = rc("concrete", 4)
    c_hi = rc("concrete", 5)
    cw_hi = rc("coolwhite", 5)
    st_out = rc("steel", 0)
    st_dk = rc("steel", 1)
    st_mid = rc("steel", 3)
    st_hi = rc("steel", 5)
    gl_dk = rc("glass", 1)
    gl_mid = rc("glass", 3)
    gl_lt = rc("glass", 4)
    gl_hi = rc("glass", 5)
    t_mid = rc("tile", 3)
    t_hi = rc("tile", 4)
    t_lo = rc("tile", 2)

    # 1. Top row (y=2..15): 3/4 top-down flat sky-bridge roof deck with N/S parapets
    _fill(im, 0, 2, 32, 3, c_out)
    _fill(im, 0, 3, 32, 4, cw_hi)     # north coping highlight
    _fill(im, 0, 4, 32, 5, c_lo)      # inner north parapet shadow
    # Deck roof tiles with expansion joints
    _fill(im, 0, 5, 32, 13, t_mid)
    for y in range(5, 13):
        for x in range(32):
            if x % 8 == 0:
                _set(im, x, y, t_lo)
            elif x % 8 == 1 or y == 6:
                _set(im, x, y, t_hi)
    # Recessed rooftop skylight strip in middle of skybridge deck
    _fill(im, 6, 7, 26, 11, st_dk)
    _fill(im, 7, 8, 25, 10, gl_lt)
    _fill(im, 15, 7, 17, 11, st_hi)
    # South parapet cap
    _fill(im, 0, 13, 32, 14, cw_hi)
    _fill(im, 0, 14, 32, 15, c_mid)
    _fill(im, 0, 15, 32, 16, c_out)

    # 2. Bottom row (y=16..30): Panoramic glass sky-lounge bridge + steel truss girder
    _fill(im, 0, 16, 32, 29, st_out)
    _fill(im, 0, 17, 32, 26, gl_mid)
    _fill(im, 0, 17, 32, 19, gl_dk)   # upper glass reflection band
    # Vertical steel curtain-wall mullions
    for mx in (0, 8, 16, 24, 31):
        _fill(im, mx, 16, min(32, mx + 2 if mx < 31 else 32), 27, st_dk)
        if mx < 30:
            _fill(im, mx + 1, 17, mx + 2, 26, st_hi)
    # Crisp sky glints inside panoramic panes
    for gx in (3, 11, 19, 27):
        _set(im, gx, 22, gl_hi); _set(im, gx + 1, 21, gl_hi); _set(im, gx + 2, 20, gl_hi)
    # Lower structural concrete spandrel girder + underside shadow
    _fill(im, 0, 26, 32, 27, cw_hi)
    _fill(im, 0, 27, 32, 29, c_mid)
    _fill(im, 0, 29, 32, 30, c_dk)
    _fill(im, 0, 30, 32, 31, c_out)
    return im


def build_bespoke_parts() -> list[str]:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    parts: list[tuple[str, Image.Image]] = [
        ("m014_prop_dong_102_1x1", make_m014_prop_dong_102_1x1()),
        ("m014_prop_dong_201_2x1", make_m014_prop_dong_201_2x1()),
        ("m014_crown_apt_gable_4x2", make_m014_crown_apt_gable_4x2()),
        ("m014_porch_piloti_3x1", make_m014_porch_piloti_3x1()),
        ("m014_prop_brand_stripe_1x2", make_m014_prop_brand_stripe_1x2()),
        ("m014_skybridge_apt_2x2", make_m014_skybridge_apt_2x2()),
    ]
    ids: list[str] = []
    for pid, im in parts:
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
# 20 Distinct Korean Apartment Complex & Jusangbokhap Buildings
# ---------------------------------------------------------------------------

def build_20_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Classic 1980s Jugong corridor slab 101-dong (13x10)
    s1: list[dict[str, Any]] = [
        deck("kr_deck_green", 0, 0, 13, 2),
        *walls("kr_wall_apt", 0, 2, 9, 13),
        # Grounded rooftop props on green urethane deck
        st("kr_prop_tank_steel", 2, 0),
        st("kr_prop_hvac", 5, 0),
        st("kr_prop_antenna", 8, 0),
        st("kr_prop_tank_steel", 10, 0),
        # 101-dong badges on upper outer bays
        st("kr_prop_apt_num_1x1", 1, 2),
        st("kr_prop_apt_num_1x1", 11, 2),
    ]
    for wx in range(3, 10):
        s1.append(st("kr_win_veranda", wx, 2))
    for wy in range(3, 9):
        for wx in range(1, 12):
            if wx == 6:
                s1.append(st("kr_win_casement_lit" if wy % 2 == 0 else "kr_win_casement", wx, wy))
            else:
                s1.append(st("kr_win_veranda" if (wx + wy) % 3 != 0 else "kr_win_ribbon", wx, wy))
    s1.extend([
        st("kr_door_apt_2x1", 2, 9),
        st("kr_win_casement", 5, 9),
        st("kr_win_casement_lit", 7, 9),
        st("kr_door_apt_2x1", 9, 9),
    ])
    buildings.append({
        "id": "m014_jugong_corridor_101",
        "nameKo": "101동 복도식 주공아파트",
        "nameEn": "1980s Jugong Corridor Slab 101-Dong",
        "category": "residential",
        "interior": "apartment",
        "width": 13, "height": 10,
        "doorEvents": [{"x": 2, "y": 9, "w": 2, "h": 1}, {"x": 9, "y": 9, "w": 2, "h": 1}],
        "tags": ["아파트", "주공아파트", "복도식", "101동", "판상형", "apartment", "jugong", "slab", "corridor"],
        "stamps": s1,
    })

    # 2. 1990s wide staircase slab 102-dong (14x11)
    s2: list[dict[str, Any]] = [
        deck("kr_deck_conc", 0, 0, 14, 3),
        *walls("kr_wall_apt", 0, 3, 10, 14),
        # Dual iconic Korean sloped elevator-room gable caps on roof
        st("m014_crown_apt_gable_4x2", 1, 0),
        st("m014_crown_apt_gable_4x2", 9, 0),
        st("kr_prop_tank_steel", 6, 1),
        st("kr_prop_hvac", 7, 1),
        # 102-dong badges above vertical staircase cores
        st("m014_prop_dong_102_1x1", 4, 3),
        st("m014_prop_dong_102_1x1", 9, 3),
    ]
    for wx in (1, 2, 6, 7, 11, 12):
        s2.append(st("kr_win_veranda", wx, 3))
    for wy in range(4, 10):
        for wx in (1, 2, 6, 7, 11, 12):
            s2.append(st("kr_win_veranda" if wy % 2 == 0 else "kr_win_balc", wx, wy))
        for cx in (4, 9):
            s2.append(st("kr_win_ribbon", cx, wy))
    s2.extend([
        st("kr_win_casement", 1, 10),
        st("kr_door_apt_2x1", 3, 10),
        st("kr_win_casement_lit", 6, 10),
        st("kr_win_casement", 7, 10),
        st("kr_door_apt_2x1", 9, 10),
        st("kr_win_casement", 12, 10),
    ])
    buildings.append({
        "id": "m014_staircase_slab_102",
        "nameKo": "102동 계단식 광폭 아파트",
        "nameEn": "1990s Wide Staircase Slab 102-Dong",
        "category": "residential",
        "interior": "apartment",
        "width": 14, "height": 11,
        "doorEvents": [{"x": 3, "y": 10, "w": 2, "h": 1}, {"x": 9, "y": 10, "w": 2, "h": 1}],
        "tags": ["아파트", "계단식", "102동", "판상형", "경사지붕", "apartment", "staircase", "slab"],
        "stamps": s2,
    })

    # 3. Modern pastel-accent slab 103-dong (12x12)
    s3: list[dict[str, Any]] = [
        deck("kr_deck_conc", 0, 0, 12, 3),
        *walls("kr_wall_apt", 0, 3, 11, 12),
        st("m014_crown_apt_gable_4x2", 4, 0),
        st("kr_prop_solar_2x1", 1, 1),
        st("kr_prop_solar_2x1", 9, 1),
        # Modern vertical pastel supergraphic bands
        st("m014_prop_brand_stripe_1x2", 0, 3),
        st("m014_prop_brand_stripe_1x2", 0, 5),
        st("m014_prop_brand_stripe_1x2", 0, 7),
        st("m014_prop_brand_stripe_1x2", 0, 9),
        st("m014_prop_brand_stripe_1x2", 11, 3),
        st("m014_prop_brand_stripe_1x2", 11, 5),
        st("m014_prop_brand_stripe_1x2", 11, 7),
        st("m014_prop_brand_stripe_1x2", 11, 9),
        st("m014_prop_dong_201_2x1", 5, 3),
    ]
    for wx in (2, 3, 8, 9):
        s3.append(st("kr_win_veranda", wx, 3))
    for wy in range(4, 11):
        for wx in range(2, 10):
            s3.append(st("kr_win_balc" if (wx + wy) % 2 == 0 else "kr_win_veranda", wx, wy))
    s3.extend([
        st("m014_porch_piloti_3x1", 1, 11),
        st("kr_door_apt_2x1", 5, 11),
        st("m014_porch_piloti_3x1", 8, 11),
    ])
    buildings.append({
        "id": "m014_pastel_slab_103",
        "nameKo": "103동 모던 파스텔 아파트",
        "nameEn": "Modern Pastel-Accent Slab 103-Dong",
        "category": "residential",
        "interior": "apartment",
        "width": 12, "height": 12,
        "doorEvents": [{"x": 5, "y": 11, "w": 2, "h": 1}],
        "tags": ["아파트", "103동", "브랜드아파트", "파스텔", "필로티", "apartment", "pastel", "modern"],
        "stamps": s3,
    })

    # 4. High-rise tower-type 201-dong (8x14)
    s4: list[dict[str, Any]] = [
        deck("kr_deck_tile", 0, 0, 8, 3),
        *walls("gl_wall_civic_white", 0, 3, 11, 8, ground_row=False),
        *walls("kr_wall_sangga", 0, 12, 13, 8, ground_row=True),
        st("gl_prop_penthouse_2x2", 3, 0),
        st("kr_prop_hvac", 1, 1),
        st("kr_prop_antenna", 6, 0),
        st("m014_prop_dong_201_2x1", 3, 3),
        st("m014_prop_brand_stripe_1x2", 0, 4),
        st("m014_prop_brand_stripe_1x2", 0, 6),
        st("m014_prop_brand_stripe_1x2", 0, 8),
        st("m014_prop_brand_stripe_1x2", 7, 4),
        st("m014_prop_brand_stripe_1x2", 7, 6),
        st("m014_prop_brand_stripe_1x2", 7, 8),
    ]
    for wx in (1, 6):
        s4.append(st("kr_win_ribbon", wx, 3))
    for wy in range(4, 12):
        for wx in range(1, 7):
            s4.append(st("kr_win_balc" if wx in (2, 5) else "kr_win_ribbon", wx, wy))
    for wx in range(1, 7):
        s4.append(st("kr_win_casement_lit" if wx % 2 == 1 else "kr_win_casement", wx, 12))
    s4.extend([
        st("kr_win_shop_2x1", 1, 13),
        st("kr_door_apt_2x1", 3, 13),
        st("kr_win_shop_2x1", 5, 13),
    ])
    buildings.append({
        "id": "m014_tower_type_201",
        "nameKo": "201동 고층 타워형 아파트",
        "nameEn": "High-Rise Tower-Type Apartment 201-Dong",
        "category": "residential",
        "interior": "apartment",
        "width": 8, "height": 14,
        "doorEvents": [{"x": 3, "y": 13, "w": 2, "h": 1}],
        "tags": ["아파트", "201동", "타워형", "고층아파트", "apartment", "tower", "highrise"],
        "stamps": s4,
    })

    # 5. L-shaped corner apartment 202-dong (12x12)
    s5: list[dict[str, Any]] = [
        # Tall left wing (x=0..5, y=0..11)
        deck("kr_deck_conc", 0, 0, 6, 2),
        *walls("kr_wall_apt", 0, 2, 4, 6, ground_row=False),
        # Lower right wing roof (x=6..11, y=3..4)
        deck("kr_deck_green", 6, 3, 6, 2),
        # Unified lower body (x=0..11, y=5..11)
        *walls("kr_wall_apt", 0, 5, 11, 12, ground_row=True),
        # Grounded rooftop props on both wing decks
        st("kr_prop_tank_steel", 1, 0),
        st("kr_prop_hvac", 4, 0),
        st("kr_prop_solar_2x1", 8, 3),
        st("kr_prop_hvac", 7, 4),
        # Badges & vertical accent
        st("m014_prop_dong_102_1x1", 2, 2),
        st("m014_prop_brand_stripe_1x2", 5, 2),
        st("m014_prop_brand_stripe_1x2", 11, 5),
    ]
    for wx in (1, 4):
        s5.append(st("kr_win_veranda", wx, 2))
    for wy in (3, 4):
        for wx in range(1, 5):
            s5.append(st("kr_win_veranda", wx, wy))
    for wy in range(5, 11):
        for wx in range(1, 5):
            s5.append(st("kr_win_balc" if wy % 2 == 1 else "kr_win_veranda", wx, wy))
        for wx in range(7, 11):
            s5.append(st("kr_win_veranda" if (wx + wy) % 3 != 0 else "kr_win_casement_lit", wx, wy))
    s5.extend([
        st("kr_door_apt_2x1", 2, 11),
        st("m014_porch_piloti_3x1", 5, 11),
        st("kr_door_apt_2x1", 8, 11),
    ])
    buildings.append({
        "id": "m014_l_corner_202",
        "nameKo": "202동 ㄱ자 코너형 아파트",
        "nameEn": "L-Shaped Corner Apartment 202-Dong",
        "category": "residential",
        "interior": "apartment",
        "width": 12, "height": 12,
        "doorEvents": [{"x": 2, "y": 11, "w": 2, "h": 1}, {"x": 8, "y": 11, "w": 2, "h": 1}],
        "tags": ["아파트", "202동", "코너형", "ㄱ자아파트", "apartment", "corner", "l-shape"],
        "stamps": s5,
    })

    # 6. Sky-bridge twin apartment block (14x13)
    s6: list[dict[str, Any]] = [
        # Left tower (x=0..5)
        deck("kr_deck_tile", 0, 0, 6, 2),
        *walls("kr_wall_apt", 0, 2, 12, 6, ground_row=True),
        # Right tower (x=8..13)
        deck("kr_deck_tile", 8, 0, 6, 2),
        *walls("kr_wall_apt", 8, 2, 12, 6, ground_row=True),
        # Elevated enclosed sky-bridge linking both towers at y=3..4
        st("m014_skybridge_apt_2x2", 6, 3),
        # Rooftop props strictly inside left & right decks
        st("kr_prop_hvac", 1, 0),
        st("kr_prop_antenna", 4, 0),
        st("kr_prop_tank_steel", 9, 0),
        st("kr_prop_hvac", 12, 0),
        # Badges & brand supergraphic accents
        st("kr_prop_apt_num_1x1", 2, 2),
        st("m014_prop_dong_102_1x1", 10, 2),
        st("m014_prop_brand_stripe_1x2", 0, 3),
        st("m014_prop_brand_stripe_1x2", 0, 7),
        st("m014_prop_brand_stripe_1x2", 13, 3),
        st("m014_prop_brand_stripe_1x2", 13, 7),
    ]
    for wx in (1, 4):
        s6.append(st("kr_win_balc", wx, 2))
    for wx in (9, 12):
        s6.append(st("kr_win_balc", wx, 2))
    for wy in range(3, 12):
        for wx in range(1, 5):
            s6.append(st("kr_win_balc" if wy % 2 == 0 else "kr_win_veranda", wx, wy))
        for wx in range(9, 13):
            s6.append(st("kr_win_balc" if wy % 2 == 0 else "kr_win_veranda", wx, wy))
    s6.extend([
        st("kr_door_apt_2x1", 2, 12),
        st("kr_door_apt_2x1", 10, 12),
    ])
    buildings.append({
        "id": "m014_skybridge_twin",
        "nameKo": "스카이브릿지 쌍둥이 아파트",
        "nameEn": "Sky-Bridge Twin Apartment Block",
        "category": "residential",
        "interior": "apartment",
        "width": 14, "height": 13,
        "doorEvents": [{"x": 2, "y": 12, "w": 2, "h": 1}, {"x": 10, "y": 12, "w": 2, "h": 1}],
        "tags": ["아파트", "스카이브릿지", "쌍둥이아파트", "고급단지", "apartment", "skybridge", "twin-tower"],
        "stamps": s6,
    })

    # 7. Piloti luxury apartment tower (10x13)
    s7: list[dict[str, Any]] = [
        deck("kr_deck_tile", 0, 0, 10, 3),
        *walls("gl_wall_civic_white", 0, 3, 11, 10, ground_row=False),
        *walls("kr_wall_sangga", 0, 12, 12, 10, ground_row=True),
        st("m014_crown_apt_gable_4x2", 3, 0),
        st("kr_prop_hvac", 1, 1),
        st("kr_prop_solar_2x1", 7, 1),
        st("m014_prop_dong_201_2x1", 4, 3),
        st("m014_prop_brand_stripe_1x2", 0, 4),
        st("m014_prop_brand_stripe_1x2", 0, 8),
        st("m014_prop_brand_stripe_1x2", 9, 4),
        st("m014_prop_brand_stripe_1x2", 9, 8),
    ]
    for wx in (1, 2, 7, 8):
        s7.append(st("kr_win_balc", wx, 3))
    for wy in range(4, 12):
        for wx in range(1, 9):
            s7.append(st("kr_win_balc" if (wx + wy) % 3 != 0 else "kr_win_casement_lit", wx, wy))
    s7.extend([
        st("m014_porch_piloti_3x1", 1, 12),
        st("kr_door_apt_2x1", 4, 12),
        st("m014_porch_piloti_3x1", 6, 12),
    ])
    buildings.append({
        "id": "m014_piloti_luxury_tower",
        "nameKo": "필로티 고급 브랜드 아파트",
        "nameEn": "Piloti Luxury Apartment Tower",
        "category": "residential",
        "interior": "apartment",
        "width": 10, "height": 13,
        "doorEvents": [{"x": 4, "y": 12, "w": 2, "h": 1}],
        "tags": ["아파트", "필로티", "고급아파트", "브랜드단지", "apartment", "piloti", "luxury"],
        "stamps": s7,
    })

    # 8. Terraced hill apartment (14x11)
    s8: list[dict[str, Any]] = [
        # Step 1 (left highest): x=0..4, roof y=0..1, walls y=2..3
        deck("kr_deck_green", 0, 0, 5, 2),
        *walls("kr_wall_brick", 0, 2, 3, 5, ground_row=False),
        # Step 2 (middle): x=5..9, roof y=2..3, unified walls x=0..9 y=4..5
        deck("kr_deck_green", 5, 2, 5, 2),
        *walls("kr_wall_brick", 0, 4, 5, 10, ground_row=False),
        # Step 3 (right lowest): x=10..13, roof y=4..5, unified walls x=0..13 y=6..10
        deck("kr_deck_green", 10, 4, 4, 2),
        *walls("kr_wall_brick", 0, 6, 10, 14, ground_row=True),
        # Rooftop garden/eco props on each solid terrace deck
        st("kr_prop_solar_2x1", 1, 0),
        st("kr_prop_hvac", 7, 2),
        st("kr_prop_hvac", 11, 4),
    ]
    for wy in (2, 3):
        for wx in range(1, 4):
            s8.append(st("kr_win_balc", wx, wy))
    for wy in (4, 5):
        for wx in range(1, 9):
            s8.append(st("kr_win_balc" if wx != 5 else "kr_win_casement_lit", wx, wy))
    for wy in range(6, 10):
        for wx in range(1, 13):
            s8.append(st("kr_win_balc" if (wx + wy) % 2 == 0 else "kr_win_veranda", wx, wy))
    s8.extend([
        st("kr_door_apt_2x1", 2, 10),
        st("m014_porch_piloti_3x1", 6, 10),
        st("kr_door_villa_1x1", 11, 10),
    ])
    buildings.append({
        "id": "m014_terraced_hill_apt",
        "nameKo": "테라스형 구릉지 아파트",
        "nameEn": "Terraced Hill Apartment",
        "category": "residential",
        "interior": "apartment",
        "width": 14, "height": 11,
        "doorEvents": [{"x": 2, "y": 10, "w": 2, "h": 1}, {"x": 11, "y": 10, "w": 1, "h": 1}],
        "tags": ["아파트", "테라스하우스", "구릉지", "계단형", "apartment", "terraced", "hillside"],
        "stamps": s8,
    })

    # 9. Mixed-use jusangbokhap tower with 1F mall (13x14)
    s9: list[dict[str, Any]] = [
        # Upper residential glass tower (x=2..10, y=0..10)
        deck("kr_deck_tile", 2, 0, 9, 3),
        *walls("kr_wall_glass", 2, 3, 10, 9, ground_row=False),
        # Flanking 2x2 podium terrace decks (x=0..1 and x=11..12, y=9..10)
        deck("kr_deck_conc", 0, 9, 2, 2),
        deck("kr_deck_conc", 11, 9, 2, 2),
        # Full commercial mall podium (x=0..12, y=11..13)
        *walls("kr_wall_sangga", 0, 11, 13, 13, ground_row=True),
        # Helipad + mechanicals on 9x3 tower roof
        st("gl_prop_helipad_3x3", 5, 0),
        st("kr_prop_hvac", 3, 1),
        st("kr_prop_antenna", 9, 0),
        st("m014_prop_dong_201_2x1", 5, 3),
    ]
    for wx in (3, 9):
        s9.append(st("kr_win_ribbon", wx, 3))
    for wy in range(4, 11):
        for wx in range(3, 10):
            s9.append(st("kr_win_ribbon" if wy % 2 == 0 else "kr_win_balc", wx, wy))
    s9.extend([
        # Podium 3F signage & mall display windows
        st("kr_sign_sangga_blue_2x1", 1, 11),
        st("kr_win_shop_2x1", 4, 11),
        st("kr_win_shop_2x1", 7, 11),
        st("kr_sign_sangga_red_2x1", 10, 11),
        # Podium 2F awnings & showcase windows
        st("kr_awning_blue_2x1", 1, 12),
        st("kr_win_shop_2x1", 4, 12),
        st("kr_win_shop_2x1", 7, 12),
        st("kr_awning_orange_2x1", 10, 12),
        # Ground floor mall entrances + central residential tower lobby
        st("kr_door_sangga_2x1", 1, 13),
        st("kr_win_shop_2x1", 3, 13),
        st("kr_door_apt_2x1", 5, 13),
        st("kr_win_shop_2x1", 8, 13),
        st("kr_door_sangga_2x1", 10, 13),
    ])
    buildings.append({
        "id": "m014_jusangbokhap_mall",
        "nameKo": "주상복합 타워·1층 상가",
        "nameEn": "Mixed-Use Jusangbokhap Tower with 1F Mall",
        "category": "mixed_use",
        "interior": "mall",
        "width": 13, "height": 14,
        "doorEvents": [
            {"x": 1, "y": 13, "w": 2, "h": 1},
            {"x": 5, "y": 13, "w": 2, "h": 1},
            {"x": 10, "y": 13, "w": 2, "h": 1},
        ],
        "tags": ["주상복합", "아파트", "상가", "타워", "헬기장", "jusangbokhap", "mixed-use", "mall"],
        "stamps": s9,
    })

    # 10. Brick-trimmed boutique apartment (10x9)
    s10: list[dict[str, Any]] = [
        *sloped_roof("kr_roof_terracotta", 0, 0, 10, 3),
        *walls("kr_wall_brick", 0, 3, 8, 10, ground_row=True),
        st("kr_prop_chimney", 7, 1),
        st("kr_prop_apt_num_1x1", 4, 3),
    ]
    for wx in (1, 2, 6, 7, 8):
        s10.append(st("kr_win_veranda", wx, 3))
    for wy in range(4, 8):
        for wx in (1, 2, 4, 5, 7, 8):
            s10.append(st("kr_win_balc" if wx in (1, 4, 7) else "kr_win_casement_lit", wx, wy))
    s10.extend([
        st("kr_win_casement", 1, 8),
        st("kr_win_casement_lit", 2, 8),
        st("kr_door_apt_2x1", 4, 8),
        st("kr_win_casement_lit", 7, 8),
        st("kr_win_casement", 8, 8),
    ])
    buildings.append({
        "id": "m014_brick_boutique_apt",
        "nameKo": "적벽돌 부티크 저층 아파트",
        "nameEn": "Brick-Trimmed Boutique Apartment",
        "category": "residential",
        "interior": "apartment",
        "width": 10, "height": 9,
        "doorEvents": [{"x": 4, "y": 8, "w": 2, "h": 1}],
        "tags": ["아파트", "적벽돌", "부티크아파트", "저층아파트", "apartment", "brick", "boutique"],
        "stamps": s10,
    })

    # 11. Apartment complex management office (8x6)
    s11: list[dict[str, Any]] = [
        deck("kr_deck_green", 0, 0, 8, 2),
        *walls("kr_wall_sangga", 0, 2, 5, 8, ground_row=True),
        st("kr_prop_hvac", 1, 0),
        st("kr_prop_solar_2x1", 3, 0),
        st("kr_prop_antenna", 6, 0),
        st("kr_win_casement", 1, 2),
        st("gl_sign_civic_2x1", 3, 2),
        st("kr_win_casement", 6, 2),
        st("kr_win_ribbon", 1, 3),
        st("kr_win_ribbon", 2, 3),
        st("kr_win_ribbon", 3, 3),
        st("kr_win_ribbon", 4, 3),
        st("kr_win_ribbon", 5, 3),
        st("kr_win_ribbon", 6, 3),
        st("kr_win_casement_lit", 1, 4),
        st("kr_awning_blue_2x1", 3, 4),
        st("kr_win_casement_lit", 6, 4),
        st("kr_win_shop_2x1", 1, 5),
        st("gl_door_civic_2x1", 3, 5),
        st("kr_win_shop_2x1", 5, 5),
    ]
    buildings.append({
        "id": "m014_management_office",
        "nameKo": "아파트 단지 관리사무소",
        "nameEn": "Apartment Complex Management Office",
        "category": "civic",
        "interior": "office",
        "width": 8, "height": 6,
        "doorEvents": [{"x": 3, "y": 5, "w": 2, "h": 1}],
        "tags": ["관리사무소", "아파트단지", "주민센터", "management-office", "apartment-complex", "civic"],
        "stamps": s11,
    })

    # 12. Complex kindergarten & daycare (9x7)
    s12: list[dict[str, Any]] = [
        *sloped_roof("kr_roof_terracotta", 0, 0, 9, 3),
        *walls("kr_wall_sangga", 0, 3, 6, 9, ground_row=True),
        st("gl_prop_skylight_2x1", 3, 1),
        st("kr_win_casement_lit", 1, 3),
        st("kr_sign_sangga_green_2x1", 3, 3),
        st("kr_win_casement_lit", 6, 3),
        st("kr_win_casement", 7, 3),
        st("kr_win_casement", 1, 4),
        st("kr_win_casement_lit", 2, 4),
        st("kr_win_casement_lit", 4, 4),
        st("kr_win_casement", 6, 4),
        st("kr_win_casement_lit", 7, 4),
        st("kr_awning_orange_2x1", 1, 5),
        st("kr_awning_red_2x1", 6, 5),
        st("kr_win_shop_2x1", 1, 6),
        st("kr_door_sangga_2x1", 3, 6),
        st("kr_win_shop_2x1", 6, 6),
    ]
    buildings.append({
        "id": "m014_complex_kindergarten",
        "nameKo": "단지 내 어린이집·유치원",
        "nameEn": "Complex Kindergarten & Daycare",
        "category": "civic",
        "interior": "school",
        "width": 9, "height": 7,
        "doorEvents": [{"x": 3, "y": 6, "w": 2, "h": 1}],
        "tags": ["어린이집", "유치원", "아파트단지", "보육시설", "kindergarten", "daycare", "civic"],
        "stamps": s12,
    })

    # 13. Senior center gyeongnodang (6x6)
    s13: list[dict[str, Any]] = [
        *sloped_roof("kr_roof_hanok", 0, 0, 6, 2),
        *walls("kr_wall_hanok", 0, 2, 5, 6, ground_row=True),
        st("kr_sign_sangga_green_2x1", 2, 2),
        st("kr_win_hanok_lattice", 1, 3),
        st("kr_win_hanok_lattice", 4, 3),
        st("kr_win_hanok_lattice", 1, 4),
        st("kr_win_hanok_lattice", 4, 4),
        st("kr_door_hanok_2x1", 2, 5),
    ]
    buildings.append({
        "id": "m014_gyeongnodang",
        "nameKo": "단지 경로당·노인정",
        "nameEn": "Senior Center Gyeongnodang",
        "category": "civic",
        "interior": "community",
        "width": 6, "height": 6,
        "doorEvents": [{"x": 2, "y": 5, "w": 2, "h": 1}],
        "tags": ["경로당", "노인정", "아파트단지", "한옥지붕", "gyeongnodang", "senior-center", "community"],
        "stamps": s13,
    })

    # 14. Complex commercial sangga building (12x8)
    s14: list[dict[str, Any]] = [
        deck("kr_deck_green", 0, 0, 12, 3),
        *walls("kr_wall_sangga", 0, 3, 7, 12, ground_row=True),
        st("kr_prop_hvac", 2, 1),
        st("kr_prop_tank_steel", 5, 1),
        st("kr_prop_oktapbang_2x2", 9, 0),
        # Upper commercial signage strip
        st("kr_sign_sangga_red_2x1", 1, 3),
        st("kr_sign_sangga_blue_2x1", 4, 3),
        st("kr_sign_sangga_green_2x1", 7, 3),
        st("kr_sign_vert_1x2", 10, 3),
        # 2F shop & academy windows
        st("kr_win_shop_2x1", 1, 4),
        st("kr_win_shop_2x1", 4, 4),
        st("kr_win_shop_2x1", 7, 4),
        st("kr_win_ribbon", 1, 5),
        st("kr_win_ribbon", 2, 5),
        st("kr_win_ribbon", 4, 5),
        st("kr_win_ribbon", 5, 5),
        st("kr_win_ribbon", 7, 5),
        st("kr_win_ribbon", 8, 5),
        st("kr_win_ribbon", 10, 5),
        # 1F awnings & three shopfront entrances
        st("kr_awning_red_2x1", 1, 6),
        st("kr_awning_blue_2x1", 5, 6),
        st("kr_awning_orange_2x1", 9, 6),
        st("kr_door_sangga_2x1", 1, 7),
        st("kr_win_shop_2x1", 3, 7),
        st("kr_door_sangga_2x1", 5, 7),
        st("kr_win_shop_2x1", 7, 7),
        st("kr_door_sangga_2x1", 9, 7),
    ]
    buildings.append({
        "id": "m014_complex_sangga",
        "nameKo": "아파트 단지내 종합상가",
        "nameEn": "Complex Commercial Sangga Building",
        "category": "commercial",
        "interior": "shop",
        "width": 12, "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 5, "y": 7, "w": 2, "h": 1},
            {"x": 9, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["단지내상가", "상가", "마트", "부동산", "아파트단지", "sangga", "commercial", "strip-mall"],
        "stamps": s14,
    })

    # 15. Riverside glass-balcony apartment (11x12)
    s15: list[dict[str, Any]] = [
        deck("kr_deck_tile", 0, 0, 11, 3),
        *walls("kr_wall_glass", 0, 3, 9, 11, ground_row=False),
        *walls("gl_wall_civic_white", 0, 10, 11, 11, ground_row=True),
        st("kr_prop_solar_2x1", 1, 0),
        st("gl_prop_skylight_2x1", 4, 1),
        st("kr_prop_solar_2x1", 8, 0),
        st("kr_prop_antenna", 9, 1),
        st("m014_prop_dong_201_2x1", 4, 3),
    ]
    for wx in (1, 2, 7, 8, 9):
        s15.append(st("kr_win_balc", wx, 3))
    for wy in range(4, 11):
        for wx in range(1, 10):
            s15.append(st("kr_win_balc" if wx % 2 == 1 else "kr_win_ribbon", wx, wy))
    s15.extend([
        st("m014_porch_piloti_3x1", 1, 11),
        st("kr_door_apt_2x1", 4, 11),
        st("m014_porch_piloti_3x1", 7, 11),
    ])
    buildings.append({
        "id": "m014_riverside_glass_apt",
        "nameKo": "한강변 유리발코니 아파트",
        "nameEn": "Riverside Glass-Balcony Apartment",
        "category": "residential",
        "interior": "apartment",
        "width": 11, "height": 12,
        "doorEvents": [{"x": 4, "y": 11, "w": 2, "h": 1}],
        "tags": ["아파트", "한강변", "유리발코니", "커튼월", "apartment", "riverside", "glass-balcony"],
        "stamps": s15,
    })

    # 16. Compact officetel apartment (7x11)
    s16: list[dict[str, Any]] = [
        deck("kr_deck_conc", 0, 0, 7, 2),
        *walls("kr_wall_apt", 0, 2, 8, 7, ground_row=False),
        *walls("kr_wall_sangga", 0, 9, 10, 7, ground_row=True),
        st("kr_prop_hvac", 1, 0),
        st("kr_prop_hvac", 2, 0),
        st("kr_prop_tank_steel", 5, 0),
        st("kr_sign_vert_1x2", 6, 6),
    ]
    for wy in range(2, 9):
        for wx in range(1, 6):
            s16.append(st("kr_win_casement_lit" if (wx + wy) % 3 == 0 else "kr_win_casement", wx, wy))
    s16.extend([
        st("kr_sign_sangga_blue_2x1", 1, 9),
        st("kr_sign_sangga_red_2x1", 4, 9),
        st("kr_door_apt_2x1", 1, 10),
        st("kr_door_sangga_2x1", 4, 10),
    ])
    buildings.append({
        "id": "m014_compact_officetel",
        "nameKo": "역세권 콤팩트 오피스텔",
        "nameEn": "Compact Officetel Apartment",
        "category": "residential",
        "interior": "officetel",
        "width": 7, "height": 11,
        "doorEvents": [{"x": 1, "y": 10, "w": 2, "h": 1}, {"x": 4, "y": 10, "w": 2, "h": 1}],
        "tags": ["오피스텔", "원룸", "역세권", "주상복합", "officetel", "studio", "compact"],
        "stamps": s16,
    })

    # 17. Retro 5F low-rise Jugong walkup (11x7)
    s17: list[dict[str, Any]] = [
        deck("kr_deck_green", 0, 0, 11, 2),
        *walls("gl_wall_panelka", 0, 2, 6, 11, ground_row=True),
        st("kr_prop_chimney", 2, 0),
        st("kr_prop_tank_steel", 5, 0),
        st("kr_prop_antenna", 8, 0),
        st("kr_prop_apt_num_1x1", 1, 2),
        st("kr_prop_apt_num_1x1", 9, 2),
    ]
    for wx in range(2, 9):
        s17.append(st("kr_win_veranda", wx, 2))
    for wy in range(3, 6):
        for wx in range(1, 10):
            if wx in (3, 7):
                s17.append(st("kr_win_casement_lit", wx, wy))
            else:
                s17.append(st("kr_win_veranda" if wy % 2 == 1 else "kr_win_casement", wx, wy))
    s17.extend([
        st("kr_win_casement", 1, 6),
        st("kr_door_villa_1x1", 3, 6),
        st("kr_win_casement", 5, 6),
        st("kr_door_villa_1x1", 7, 6),
        st("kr_win_casement", 9, 6),
    ])
    buildings.append({
        "id": "m014_retro_5f_jugong",
        "nameKo": "복고 5층 저층 주공아파트",
        "nameEn": "Retro 5F Low-Rise Jugong Walkup",
        "category": "residential",
        "interior": "apartment",
        "width": 11, "height": 7,
        "doorEvents": [{"x": 3, "y": 6, "w": 1, "h": 1}, {"x": 7, "y": 6, "w": 1, "h": 1}],
        "tags": ["주공아파트", "저층아파트", "5층아파트", "레트로", "재건축", "jugong", "retro", "walkup"],
        "stamps": s17,
    })

    # 18. Solar-panel eco apartment slab (13x10)
    s18: list[dict[str, Any]] = [
        deck("kr_deck_green", 0, 0, 13, 3),
        *walls("gl_wall_civic_white", 0, 3, 9, 13, ground_row=True),
        # Full rooftop solar panel array + skylight strictly inside 13x3 deck
        st("kr_prop_solar_2x1", 1, 0),
        st("kr_prop_solar_2x1", 4, 0),
        st("kr_prop_solar_2x1", 7, 0),
        st("kr_prop_solar_2x1", 10, 0),
        st("gl_prop_solar_2x1", 2, 1),
        st("gl_prop_skylight_2x1", 5, 1),
        st("gl_prop_solar_2x1", 8, 1),
        st("m014_prop_brand_stripe_1x2", 0, 3),
        st("m014_prop_brand_stripe_1x2", 0, 6),
        st("m014_prop_brand_stripe_1x2", 12, 3),
        st("m014_prop_brand_stripe_1x2", 12, 6),
        st("m014_prop_dong_102_1x1", 6, 3),
    ]
    for wx in range(1, 12):
        if wx != 6:
            s18.append(st("kr_win_veranda", wx, 3))
    for wy in range(4, 9):
        for wx in range(1, 12):
            s18.append(st("kr_win_balc" if (wx + wy) % 2 == 0 else "kr_win_veranda", wx, wy))
    s18.extend([
        st("m014_porch_piloti_3x1", 1, 9),
        st("kr_door_apt_2x1", 5, 9),
        st("m014_porch_piloti_3x1", 9, 9),
    ])
    buildings.append({
        "id": "m014_solar_eco_slab",
        "nameKo": "친환경 태양광 에코 아파트",
        "nameEn": "Solar-Panel Eco Apartment Slab",
        "category": "residential",
        "interior": "apartment",
        "width": 13, "height": 10,
        "doorEvents": [{"x": 5, "y": 9, "w": 2, "h": 1}],
        "tags": ["아파트", "태양광", "친환경", "에코아파트", "옥상정원", "solar", "eco", "apartment"],
        "stamps": s18,
    })

    # 19. Curved-parapet brand apartment (12x13)
    s19: list[dict[str, Any]] = [
        # Elevated central crown (x=2..9, y=0..2) + gable mechanical cap inside parapet
        deck("kr_deck_tile", 2, 0, 8, 3),
        *walls("kr_wall_apt", 2, 3, 3, 8, ground_row=False),
        # Stepped outer wing roofs (x=0..1 and x=10..11, y=2..3)
        deck("kr_deck_tile", 0, 2, 2, 2),
        deck("kr_deck_tile", 10, 2, 2, 2),
        # Unified main body (x=0..11, y=4..12)
        *walls("kr_wall_apt", 0, 4, 12, 12, ground_row=True),
        st("m014_crown_apt_gable_4x2", 4, 0),
        st("m014_prop_dong_201_2x1", 5, 3),
        st("m014_prop_brand_stripe_1x2", 2, 5),
        st("m014_prop_brand_stripe_1x2", 2, 9),
        st("m014_prop_brand_stripe_1x2", 9, 5),
        st("m014_prop_brand_stripe_1x2", 9, 9),
    ]
    for wx in (3, 8):
        s19.append(st("kr_win_balc", wx, 3))
    for wy in range(4, 12):
        for wx in range(1, 11):
            if wx in (2, 9) and wy in (5, 6, 9, 10):
                continue
            s19.append(st("kr_win_balc" if wy % 2 == 0 else "kr_win_veranda", wx, wy))
    s19.extend([
        st("m014_porch_piloti_3x1", 1, 12),
        st("kr_door_apt_2x1", 5, 12),
        st("m014_porch_piloti_3x1", 8, 12),
    ])
    buildings.append({
        "id": "m014_brand_parapet_apt",
        "nameKo": "곡선 파라펫 브랜드 아파트",
        "nameEn": "Curved-Parapet Brand Apartment",
        "category": "residential",
        "interior": "apartment",
        "width": 12, "height": 13,
        "doorEvents": [{"x": 5, "y": 12, "w": 2, "h": 1}],
        "tags": ["아파트", "브랜드아파트", "아트월", "파라펫", "brand-apartment", "parapet", "modern"],
        "stamps": s19,
    })

    # 20. Flagship landmark apartment tower (15x14)
    s20: list[dict[str, Any]] = [
        # Center tall glass tower (x=4..10, y=0..11)
        deck("kr_deck_tile", 4, 0, 7, 3),
        *walls("kr_wall_glass", 4, 3, 11, 7, ground_row=False),
        # Flanking mid wings with gable caps (x=0..3 and x=11..14, roof y=3..4, walls y=5..11)
        deck("kr_deck_conc", 0, 3, 4, 2),
        deck("kr_deck_conc", 11, 3, 4, 2),
        *walls("gl_wall_civic_white", 0, 5, 11, 4, ground_row=False),
        *walls("gl_wall_civic_white", 11, 5, 11, 4, ground_row=False),
        # Unified grand 2F stone/civic podium (x=0..14, y=12..13)
        *walls("gl_wall_civic_white", 0, 12, 13, 15, ground_row=True),
        # Rooftop landmarks strictly grounded on solid decks
        st("gl_prop_helipad_3x3", 6, 0),
        st("kr_prop_antenna", 5, 0),
        st("kr_prop_antenna", 9, 0),
        st("m014_crown_apt_gable_4x2", 0, 3),
        st("m014_crown_apt_gable_4x2", 11, 3),
        # Brand crest & vertical supergraphic pillars
        st("m014_prop_dong_201_2x1", 6, 3),
        st("m014_prop_brand_stripe_1x2", 4, 5),
        st("m014_prop_brand_stripe_1x2", 4, 9),
        st("m014_prop_brand_stripe_1x2", 10, 5),
        st("m014_prop_brand_stripe_1x2", 10, 9),
    ]
    for wy in range(4, 12):
        for wx in range(5, 10):
            s20.append(st("kr_win_ribbon" if wy % 2 == 0 else "kr_win_balc", wx, wy))
    for wy in range(5, 12):
        for wx in (1, 2, 12, 13):
            s20.append(st("kr_win_veranda" if wy % 2 == 1 else "kr_win_balc", wx, wy))
    for wx in (1, 2, 4, 5, 7, 9, 10, 12, 13):
        s20.append(st("kr_win_balc" if wx in (4, 7, 10) else "kr_win_casement_lit", wx, 12))
    s20.extend([
        st("m014_porch_piloti_3x1", 1, 13),
        st("kr_door_apt_2x1", 4, 13),
        st("m014_porch_piloti_3x1", 6, 13),
        st("kr_door_apt_2x1", 9, 13),
        st("m014_porch_piloti_3x1", 11, 13),
    ])
    buildings.append({
        "id": "m014_flagship_landmark_tower",
        "nameKo": "단지 랜드마크 초고층 타워",
        "nameEn": "Flagship Landmark Apartment Tower",
        "category": "residential",
        "interior": "apartment",
        "width": 15, "height": 14,
        "doorEvents": [{"x": 4, "y": 13, "w": 2, "h": 1}, {"x": 9, "y": 13, "w": 2, "h": 1}],
        "tags": ["아파트", "랜드마크", "초고층", "타워팰리스", "필로티", "헬기장", "landmark", "flagship", "tower"],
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
