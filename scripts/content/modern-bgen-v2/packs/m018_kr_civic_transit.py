"""Pack `m018_kr_civic_transit` — Korean Civic, Transit & Safety Buildings (20 distinct buildings).

Global Modern 2,000 (`modern_city`) pack for region `kr` (`packCode="m018"`).
Generates 6 bespoke `m018_*` 16px modular parts into:
  tiledata/modern-city/global2000/packs/m018_kr_civic_transit/parts/
and compiles 20 distinct Korean civic, subway/rail transit, police/fire safety,
post/court/tax/NHIS, harbor, parking, gas-station, rest-area, and arts hall
buildings via `build_modern_pack`.

Strict guarantees:
  - Locked `fable-city.json` palette (pv=0, av=0, #000000=0px, dark0Ratio<=0.32)
  - True 2-layer compilation (`pixelDiff=0`)
  - >= 2 roof rows on every roof segment
  - Grounded rooftop props only on solid roof cells (zero floating islands)
  - Flush bottom-row `doorEvents`, zero opening overlap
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

PACK_ID = "m018_kr_civic_transit"
PACK_CODE = "m018"
REGION = "kr"
TITLE = "한국 관공서·지하철·치안·역사 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# 6 Bespoke Korean Civic, Transit & Safety Parts (`m018_*`)
# ---------------------------------------------------------------------------

def make_m018_sign_subway_2x1() -> Image.Image:
    """Seoul Metro / Korail subway exit fascia signboard (32x16, prop_addon)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("steel", 0)
    st_dk = rc("steel", 1)
    st_hi = rc("steel", 5)
    nv_dk = rc("navy", 1)
    nv_mid = rc("navy", 2)
    gr_lo = rc("green", 2)
    gr_hi = rc("green", 4)
    yl_mid = rc("yellow", 4)
    yl_hi = rc("yellow", 5)
    wh = rc("white", 6)

    # Outer sleek aluminum signboard housing
    _fill(im, 1, 2, 31, 14, st_out)
    _fill(im, 2, 3, 30, 13, nv_dk)
    _fill(im, 2, 3, 30, 4, st_hi)
    _fill(im, 2, 12, 30, 13, nv_mid)

    # Left Seoul Metro green line badge circle (x=3..9, y=5..11)
    _fill(im, 4, 5, 9, 11, gr_hi)
    _fill(im, 3, 6, 10, 10, gr_hi)
    _fill(im, 5, 6, 8, 10, gr_lo)
    # Crisp white line numeral '2' dot rhythm inside circle
    _fill(im, 5, 6, 8, 7, wh)
    _set(im, 7, 7, wh)
    _fill(im, 5, 8, 8, 9, wh)
    _set(im, 5, 9, wh)
    _fill(im, 5, 9, 8, 10, wh)

    # Center white Hangul-rhythm station name syllables (3 blocks at x=11..23)
    glyphs = [
        [(0, 0), (1, 0), (2, 0), (0, 1), (2, 1), (0, 2), (1, 2), (2, 2), (0, 4), (1, 4), (2, 4)],
        [(1, 0), (0, 1), (2, 1), (0, 2), (1, 2), (2, 2), (1, 3), (0, 4), (1, 4), (2, 4)],
        [(0, 0), (2, 0), (0, 1), (1, 1), (2, 1), (0, 2), (2, 2), (2, 3), (0, 4), (1, 4), (2, 4)],
    ]
    for idx, pts in enumerate(glyphs):
        gx = 11 + idx * 4
        for dx, dy in pts:
            _set(im, gx + dx, 5 + dy, wh)

    # Right yellow exit number square (x=24..29, y=5..11)
    _fill(im, 24, 5, 29, 11, yl_mid)
    _fill(im, 24, 5, 29, 6, yl_hi)
    # Dark navy exit numeral '3'
    _fill(im, 25, 6, 28, 7, nv_dk)
    _fill(im, 26, 8, 28, 9, nv_dk)
    _fill(im, 25, 10, 28, 11, nv_dk)
    _fill(im, 27, 6, 28, 11, nv_dk)

    # Under-sign drop shadow
    _fill(im, 2, 14, 30, 15, st_dk)
    return im


def make_m018_sign_police_2x1() -> Image.Image:
    """Korean National Police (`경찰서 / 지구대`) blue-gold fascia sign (32x16, prop_addon)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    nv_out = rc("navy", 0)
    nv_dk = rc("navy", 1)
    bl_mid = rc("blue", 2)
    bl_hi = rc("blue", 4)
    rd_hi = rc("red", 4)
    rd_lo = rc("red", 2)
    yl_mid = rc("yellow", 4)
    yl_hi = rc("yellow", 5)
    wh = rc("white", 6)
    st_dk = rc("steel", 1)

    # Connected red & blue emergency light beacons mounted flush on top of sign frame
    _fill(im, 3, 1, 7, 3, rd_lo)
    _fill(im, 4, 1, 6, 2, rd_hi)
    _fill(im, 25, 1, 29, 3, nv_dk)
    _fill(im, 26, 1, 28, 2, bl_hi)

    # Main navy-blue police signboard casing
    _fill(im, 1, 2, 31, 14, nv_out)
    _fill(im, 2, 3, 30, 13, bl_mid)
    _fill(im, 2, 3, 30, 4, bl_hi)
    # Gold bottom civic trim stripe
    _fill(im, 2, 12, 30, 13, yl_mid)

    # Left golden eagle-shield (`참수리`) badge emblem (x=4..10, y=5..11)
    _fill(im, 4, 6, 10, 8, yl_hi)
    _fill(im, 5, 5, 9, 10, yl_mid)
    _fill(im, 6, 10, 8, 11, yl_hi)
    _set(im, 6, 7, bl_mid)
    _set(im, 7, 7, rd_hi)

    # 3 crisp white Hangul-rhythm blocks (`경찰서`) at x=12..28
    glyphs = [
        [(0, 0), (1, 0), (2, 0), (2, 1), (0, 2), (1, 2), (2, 2), (0, 4), (1, 4), (2, 4)],
        [(1, 0), (0, 1), (1, 1), (2, 1), (0, 2), (2, 2), (0, 3), (1, 3), (2, 3), (0, 4), (2, 4)],
        [(1, 0), (0, 1), (2, 1), (0, 2), (1, 2), (2, 2), (2, 3), (0, 4), (1, 4), (2, 4)],
    ]
    for idx, pts in enumerate(glyphs):
        gx = 13 + idx * 5
        for dx, dy in pts:
            _set(im, gx + dx, 5 + dy, wh)

    _fill(im, 2, 14, 30, 15, st_dk)
    return im


def make_m018_sign_fire119_2x1() -> Image.Image:
    """Korean 119 Fire Safety Station (`119 안전센터`) red-white sign (32x16, prop_addon)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    rd_out = rc("red", 0)
    rd_lo = rc("red", 2)
    rd_mid = rc("red", 3)
    rd_hi = rc("red", 5)
    yl_hi = rc("yellow", 4)
    wh = rc("white", 6)
    cw_lo = rc("coolwhite", 3)

    # Outer red metallic frame
    _fill(im, 1, 2, 31, 14, rd_out)
    _fill(im, 2, 3, 30, 13, rd_mid)
    _fill(im, 2, 3, 30, 4, rd_hi)

    # Left bright white 119 badge panel (x=3..16, y=4..12)
    _fill(im, 3, 4, 16, 12, wh)
    _fill(im, 3, 11, 16, 12, cw_lo)
    # Crisp red pixel numerals "119"
    # '1' at x=4..5
    _fill(im, 5, 5, 6, 10, rd_lo)
    _set(im, 4, 6, rd_lo)
    # '1' at x=7..8
    _fill(im, 8, 5, 9, 10, rd_lo)
    _set(im, 7, 6, rd_lo)
    # '9' at x=11..14
    _fill(im, 11, 5, 15, 6, rd_lo)
    _fill(im, 11, 5, 12, 8, rd_lo)
    _fill(im, 14, 5, 15, 10, rd_lo)
    _fill(im, 11, 7, 15, 8, rd_lo)
    _fill(im, 11, 9, 15, 10, rd_lo)

    # Right white Hangul-rhythm blocks (`안전`) + yellow emergency bottom band
    _fill(im, 17, 11, 29, 12, yl_hi)
    glyphs = [
        [(1, 0), (0, 1), (2, 1), (0, 2), (1, 2), (2, 2), (0, 4), (1, 4), (2, 4)],
        [(0, 0), (1, 0), (2, 0), (1, 1), (0, 2), (2, 2), (0, 4), (1, 4), (2, 4)],
    ]
    for idx, pts in enumerate(glyphs):
        gx = 19 + idx * 5
        for dx, dy in pts:
            _set(im, gx + dx, 5 + dy, wh)

    _fill(im, 2, 14, 30, 15, rd_out)
    return im


def make_m018_sign_post_2x1() -> Image.Image:
    """Korea Post (`우체국`) crimson signboard with stylized swallow emblem (32x16, prop_addon)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    ak_out = rc("aka", 1)
    ak_lo = rc("aka", 2)
    ak_mid = rc("aka", 4)
    rd_hi = rc("red", 4)
    or_hi = rc("orange", 4)
    yl_hi = rc("yellow", 5)
    wh = rc("white", 6)

    # Crimson signboard housing with warm orange top accent
    _fill(im, 1, 2, 31, 14, ak_out)
    _fill(im, 2, 3, 30, 13, ak_mid)
    _fill(im, 2, 3, 30, 4, or_hi)
    _fill(im, 2, 12, 30, 13, ak_lo)

    # Left Korea Post stylized swallow wing chevron emblem (x=4..11, y=5..11)
    _fill(im, 4, 6, 11, 10, rd_hi)
    _fill(im, 4, 6, 7, 7, wh)
    _fill(im, 6, 7, 10, 8, wh)
    _fill(im, 8, 8, 11, 9, yl_hi)
    _fill(im, 5, 9, 9, 10, wh)

    # Right 3 crisp white Hangul-rhythm blocks (`우체국`) at x=13..28
    glyphs = [
        [(1, 0), (0, 1), (2, 1), (0, 2), (1, 2), (2, 2), (1, 3), (1, 4)],
        [(0, 0), (1, 0), (2, 0), (1, 1), (0, 2), (2, 2), (0, 3), (2, 3), (0, 4), (2, 4)],
        [(0, 0), (1, 0), (2, 0), (2, 1), (0, 2), (1, 2), (2, 2), (0, 3), (2, 3), (0, 4), (1, 4), (2, 4)],
    ]
    for idx, pts in enumerate(glyphs):
        gx = 14 + idx * 5
        for dx, dy in pts:
            _set(im, gx + dx, 5 + dy, wh)

    _fill(im, 2, 14, 30, 15, ak_out)
    return im


def make_m018_prop_flagpole_2x1() -> Image.Image:
    """Grounded granite plinth with dual civic flagpoles flying Taegeukgi + municipal flag (32x16, prop_addon)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("steel", 0)
    st_mid = rc("steel", 4)
    st_hi = rc("steel", 6)
    gr_out = rc("stone", 1)
    gr_mid = rc("stone", 4)
    gr_hi = rc("stone", 5)
    wh = rc("white", 6)
    cw_lo = rc("coolwhite", 3)
    rd = rc("red", 4)
    bl = rc("blue", 3)
    tl = rc("teal", 4)
    nv = rc("navy", 1)
    yl = rc("yellow", 5)

    # Grounded granite plinth base (x=4..28, y=12..15)
    _fill(im, 4, 12, 28, 15, gr_out)
    _fill(im, 5, 12, 27, 13, gr_hi)
    _fill(im, 5, 13, 27, 14, gr_mid)
    _fill(im, 4, 15, 28, 16, st_out)

    # Left stainless mast (x=7..8, y=1..12) + gold finial
    _fill(im, 7, 2, 9, 13, st_out)
    _fill(im, 8, 2, 9, 12, st_hi)
    _set(im, 7, 1, yl)
    _set(im, 8, 1, yl)

    # Taegeukgi (`태극기`) flying right from mast (x=9..18, y=2..8)
    _fill(im, 9, 2, 18, 9, cw_lo)
    _fill(im, 9, 2, 17, 8, wh)
    # Red/Blue central Taegeuk + 4 corner trigram dots
    _set(im, 12, 4, rd); _set(im, 13, 4, rd)
    _set(im, 12, 5, bl); _set(im, 13, 5, bl)
    _set(im, 10, 3, nv); _set(im, 15, 3, nv)
    _set(im, 10, 6, nv); _set(im, 15, 6, nv)

    # Right stainless mast (x=20..21, y=2..12) + gold finial
    _fill(im, 20, 3, 22, 13, st_out)
    _fill(im, 21, 3, 22, 12, st_mid)
    _set(im, 20, 2, yl)
    _set(im, 21, 2, yl)

    # Municipal blue/teal civic banner flying right (x=22..29, y=3..8)
    _fill(im, 22, 3, 29, 9, nv)
    _fill(im, 22, 3, 28, 8, bl)
    _fill(im, 22, 6, 28, 8, tl)
    _set(im, 25, 5, yl)
    _set(im, 24, 5, wh)
    return im


def make_m018_door_firebay_2x1() -> Image.Image:
    """Wide 2x1 red-framed roll-up fire-engine / garage service bay door (32x16, door_cavity)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    rd_out = rc("red", 0)
    rd_mid = rc("red", 3)
    rd_hi = rc("red", 5)
    st_out = rc("steel", 0)
    st_lo = rc("steel", 2)
    st_mid = rc("steel", 4)
    st_hi = rc("steel", 5)
    gl_dk = rc("glass", 1)
    gl_mid = rc("glass", 3)
    gl_hi = rc("glass", 5)
    yl_hi = rc("yellow", 4)
    nv_dk = rc("navy", 1)
    cn_hi = rc("concrete", 4)

    # Bold red overhead portal canopy & lintel (y=0..4)
    _fill(im, 1, 0, 31, 4, rd_out)
    _fill(im, 2, 1, 30, 3, rd_mid)
    _fill(im, 2, 1, 30, 2, rd_hi)
    # Central amber warning lamp on lintel
    _fill(im, 15, 1, 17, 3, yl_hi)

    # Recessed outer bay jambs with yellow-navy hazard chevron stripes (x=2..4 & 28..30)
    _fill(im, 2, 4, 30, 16, st_out)
    for y in range(4, 15):
        col = yl_hi if (y // 2) % 2 == 0 else nv_dk
        _fill(im, 3, y, 5, y + 1, col)
        _fill(im, 27, y, 29, y + 1, col)

    # Silver corrugated roll-up shutter door (x=5..27, y=4..14)
    _fill(im, 5, 4, 27, 14, st_mid)
    for y in range(4, 14, 2):
        _fill(im, 5, y, 27, y + 1, st_lo)
        _fill(im, 5, y + 1, 27, y + 2, st_hi)

    # 3 recessed upper inspection window panes across shutter (y=5..8)
    for px0 in (7, 13, 19):
        _fill(im, px0, 5, px0 + 5, 9, st_out)
        _fill(im, px0 + 1, 6, px0 + 4, 8, gl_mid)
        _fill(im, px0 + 1, 6, px0 + 4, 7, gl_dk)
        _set(im, px0 + 2, 7, gl_hi)

    # Concrete driveway apron threshold flush at y=14..15
    _fill(im, 2, 14, 30, 15, cn_hi)
    _fill(im, 2, 15, 30, 16, st_out)
    return im


def build_bespoke_parts() -> list[str]:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    specs = [
        ("m018_sign_subway_2x1", make_m018_sign_subway_2x1()),
        ("m018_sign_police_2x1", make_m018_sign_police_2x1()),
        ("m018_sign_fire119_2x1", make_m018_sign_fire119_2x1()),
        ("m018_sign_post_2x1", make_m018_sign_post_2x1()),
        ("m018_prop_flagpole_2x1", make_m018_prop_flagpole_2x1()),
        ("m018_door_firebay_2x1", make_m018_door_firebay_2x1()),
    ]
    ids: list[str] = []
    for pid, im in specs:
        save_modern_part(im, PARTS_DIR / f"{pid}.png", check_dark0=True)
        ids.append(pid)
    return ids


# ---------------------------------------------------------------------------
# Modular Stamp Composition Helpers
# ---------------------------------------------------------------------------

def add_deck(stamps: list[dict[str, Any]], deck: str, x: int, y: int, w: int, h: int) -> None:
    assert w >= 2 and h >= 2, f"Deck {deck} must be >= 2x2, got {w}x{h}"
    stamps.append({
        "macro": "deck_9slice",
        "x": x, "y": y, "w": w, "h": h,
        "nw": f"{deck}_nw", "n": f"{deck}_n", "ne": f"{deck}_ne",
        "w_edge": f"{deck}_w", "center": [f"{deck}_cA", f"{deck}_cB"], "e_edge": f"{deck}_e",
        "sw": f"{deck}_sw", "s": f"{deck}_s", "se": f"{deck}_se",
    })


def add_sloped_roof(stamps: list[dict[str, Any]], roof: str, x: int, y: int, w: int, h: int) -> None:
    assert w >= 2 and h >= 2, f"Sloped roof {roof} must have >= 2 rows, got {w}x{h}"
    stamps.append({
        "macro": "wall_span", "x": x, "y": y, "w": w,
        "left": f"{roof}_ridge_l", "mids": [f"{roof}_ridge_m"], "right": f"{roof}_ridge_r",
    })
    for ry in range(y + 1, y + h - 1):
        stamps.append({
            "macro": "wall_span", "x": x, "y": ry, "w": w,
            "left": f"{roof}_slope_l", "mids": [f"{roof}_slope_mA", f"{roof}_slope_mB"], "right": f"{roof}_slope_r",
        })
    stamps.append({
        "macro": "wall_span", "x": x, "y": y + h - 1, "w": w,
        "left": f"{roof}_eave_l", "mids": [f"{roof}_eave_m"], "right": f"{roof}_eave_r",
    })


def add_walls(stamps: list[dict[str, Any]], wall: str, x: int, y: int, w: int, h: int, ground_y: int) -> None:
    for ry in range(y, y + h):
        if ry == ground_y:
            stamps.append({
                "macro": "wall_span", "x": x, "y": ry, "w": w,
                "left": f"{wall}_gf_l", "mids": [f"{wall}_gf_m"], "right": f"{wall}_gf_r",
            })
        else:
            stamps.append({
                "macro": "wall_span", "x": x, "y": ry, "w": w,
                "left": f"{wall}_l", "mids": [f"{wall}_mA", f"{wall}_mB"], "right": f"{wall}_r",
            })


def put(stamps: list[dict[str, Any]], part: str, x: int, y: int) -> None:
    stamps.append({"part": part, "x": x, "y": y})


def put_row(stamps: list[dict[str, Any]], part: str, xs: list[int] | range, y: int) -> None:
    for cx in xs:
        stamps.append({"part": part, "x": cx, "y": y})


# ---------------------------------------------------------------------------
# 20 Distinct Korean Civic, Transit & Safety Buildings
# ---------------------------------------------------------------------------

def build_20_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Seoul Subway Glass Exit Canopy Pavilion (6x5)
    st: list[dict[str, Any]] = []
    add_deck(st, "gl_deck_steel", 0, 0, 6, 2)
    add_walls(st, "kr_wall_glass", 0, 2, 6, 3, ground_y=4)
    put(st, "gl_prop_skylight_2x1", 1, 0)
    put(st, "gl_prop_skylight_2x1", 3, 0)
    put(st, "m018_sign_subway_2x1", 2, 2)
    put_row(st, "kr_win_ribbon", [1, 2, 3, 4], 3)
    put(st, "kr_win_casement_lit", 1, 4)
    put(st, "gl_door_terminal_2x1", 2, 4)
    put(st, "kr_win_casement_lit", 4, 4)
    buildings.append({
        "id": "m018_kr_subway_exit",
        "nameKo": "서울 지하철 유리 출구",
        "nameEn": "Seoul Subway Glass Exit Pavilion",
        "category": "transit",
        "style": "kr_modern_transit",
        "interior": "station",
        "width": 6, "height": 5,
        "doorEvents": [{"x": 2, "y": 4, "w": 2, "h": 1}],
        "tags": ["지하철", "지하철출구", "전철역", "캐노피", "subway", "metro", "exit", "pavilion"],
        "stamps": st,
    })

    # 2. Elevated Metro Station Building (12x7)
    st = []
    add_deck(st, "kr_deck_conc", 0, 2, 12, 2)
    add_walls(st, "gl_wall_industrial", 0, 4, 12, 3, ground_y=6)
    add_sloped_roof(st, "gl_roof_steel", 2, 0, 8, 2)
    add_walls(st, "kr_wall_glass", 2, 2, 8, 5, ground_y=6)
    put(st, "kr_prop_hvac", 1, 2)
    put(st, "kr_prop_antenna", 10, 2)
    put_row(st, "kr_win_ribbon", range(3, 9), 2)
    put_row(st, "kr_win_ribbon", range(3, 9), 3)
    put(st, "gl_win_ribbon", 1, 4)
    put(st, "kr_win_ribbon", 3, 4)
    put(st, "m018_sign_subway_2x1", 5, 4)
    put(st, "kr_win_ribbon", 8, 4)
    put(st, "gl_win_ribbon", 10, 4)
    put(st, "kr_win_casement_lit", 1, 5)
    put(st, "gl_awning_blue_2x1", 3, 5)
    put(st, "gl_awning_blue_2x1", 7, 5)
    put(st, "kr_win_casement_lit", 10, 5)
    put(st, "kr_win_casement", 1, 6)
    put(st, "gl_door_terminal_2x1", 3, 6)
    put(st, "kr_win_shop_2x1", 5, 6)
    put(st, "gl_door_terminal_2x1", 7, 6)
    put(st, "kr_win_casement", 10, 6)
    buildings.append({
        "id": "m018_kr_elevated_metro",
        "nameKo": "고가 전철 역사",
        "nameEn": "Elevated Metro Station Building",
        "category": "transit",
        "style": "kr_modern_transit",
        "interior": "station",
        "width": 12, "height": 7,
        "doorEvents": [{"x": 3, "y": 6, "w": 2, "h": 1}, {"x": 7, "y": 6, "w": 2, "h": 1}],
        "tags": ["전철역", "지하철역", "고가역사", "철도", "metro", "elevated-station", "transit"],
        "stamps": st,
    })

    # 3. KTX High-Speed Rail Terminal (14x10)
    st = []
    add_deck(st, "gl_deck_steel", 0, 3, 14, 2)
    add_walls(st, "gl_wall_civic_white", 0, 5, 14, 5, ground_y=9)
    add_sloped_roof(st, "gl_roof_steel", 3, 0, 8, 3)
    add_walls(st, "gl_wall_glass_dubai", 3, 3, 8, 7, ground_y=9)
    put(st, "gl_prop_skylight_2x1", 1, 3)
    put(st, "gl_prop_skylight_2x1", 11, 3)
    put_row(st, "gl_win_ribbon", range(4, 10), 4)
    put_row(st, "gl_win_ribbon", range(4, 10), 5)
    put(st, "m018_sign_subway_2x1", 1, 6)
    put(st, "gl_win_ribbon", 4, 6)
    put(st, "gl_sign_civic_2x1", 6, 6)
    put(st, "gl_win_ribbon", 9, 6)
    put(st, "kr_sign_sangga_blue_2x1", 11, 6)
    put(st, "kr_win_casement_lit", 1, 7)
    put(st, "gl_win_shop_2x1", 4, 7)
    put(st, "gl_win_shop_2x1", 8, 7)
    put(st, "kr_win_casement_lit", 12, 7)
    put(st, "gl_awning_blue_2x1", 1, 8)
    put(st, "gl_awning_teal_2x1", 6, 8)
    put(st, "gl_awning_blue_2x1", 11, 8)
    put(st, "gl_door_terminal_2x1", 1, 9)
    put(st, "kr_win_shop_2x1", 4, 9)
    put(st, "gl_door_terminal_2x1", 6, 9)
    put(st, "kr_win_shop_2x1", 8, 9)
    put(st, "gl_door_terminal_2x1", 11, 9)
    buildings.append({
        "id": "m018_kr_ktx_terminal",
        "nameKo": "KTX 고속철도 역사",
        "nameEn": "KTX High-Speed Rail Terminal",
        "category": "transit",
        "style": "kr_modern_transit",
        "interior": "station",
        "width": 14, "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 6, "y": 9, "w": 2, "h": 1},
            {"x": 11, "y": 9, "w": 2, "h": 1},
        ],
        "tags": ["KTX", "기차역", "고속철도", "서울역", "터미널", "rail-terminal", "train-station"],
        "stamps": st,
    })

    # 4. Express Bus Terminal Hall (13x8)
    st = []
    add_deck(st, "gl_deck_conc", 0, 2, 13, 2)
    add_walls(st, "kr_wall_sangga", 0, 4, 13, 4, ground_y=7)
    add_sloped_roof(st, "gl_roof_teal", 3, 0, 7, 2)
    add_walls(st, "kr_wall_glass", 3, 2, 7, 6, ground_y=7)
    put(st, "kr_prop_hvac", 1, 2)
    put(st, "kr_prop_tank_steel", 1, 3)
    put(st, "kr_prop_hvac", 11, 2)
    put(st, "kr_prop_antenna", 11, 3)
    put_row(st, "kr_win_ribbon", range(4, 9), 3)
    put(st, "kr_win_casement_lit", 1, 4)
    put(st, "kr_sign_sangga_blue_2x1", 4, 4)
    put(st, "kr_sign_sangga_green_2x1", 7, 4)
    put(st, "kr_win_casement_lit", 11, 4)
    put(st, "kr_awning_orange_2x1", 1, 5)
    put(st, "kr_win_shop_2x1", 4, 5)
    put(st, "kr_win_shop_2x1", 7, 5)
    put(st, "kr_awning_orange_2x1", 10, 5)
    put_row(st, "kr_win_casement_lit", [1, 2, 10, 11], 6)
    put_row(st, "kr_win_ribbon", range(4, 9), 6)
    put(st, "kr_win_shop_2x1", 1, 7)
    put(st, "gl_door_terminal_2x1", 4, 7)
    put(st, "gl_door_terminal_2x1", 7, 7)
    put(st, "gl_door_loading_2x1", 10, 7)
    buildings.append({
        "id": "m018_kr_express_bus_terminal",
        "nameKo": "고속버스터미널 대합실",
        "nameEn": "Express Bus Terminal Hall",
        "category": "transit",
        "style": "kr_modern_transit",
        "interior": "station",
        "width": 13, "height": 8,
        "doorEvents": [{"x": 4, "y": 7, "w": 2, "h": 1}, {"x": 7, "y": 7, "w": 2, "h": 1}],
        "tags": ["고속버스터미널", "버스터미널", "시외버스", "대합실", "bus-terminal", "transit"],
        "stamps": st,
    })

    # 5. Neighborhood Jumin-Center Community Hall (8x7)
    st = []
    add_deck(st, "kr_deck_green", 4, 2, 4, 2)
    add_walls(st, "gl_wall_civic_white", 4, 4, 4, 3, ground_y=6)
    add_deck(st, "kr_deck_green", 0, 0, 5, 2)
    add_walls(st, "kr_wall_brick", 0, 2, 5, 5, ground_y=6)
    put(st, "m018_prop_flagpole_2x1", 1, 0)
    put(st, "kr_prop_hvac", 3, 1)
    put(st, "kr_prop_solar_2x1", 5, 2)
    put_row(st, "kr_win_casement", [1, 3], 3)
    put(st, "gl_sign_civic_2x1", 1, 4)
    put_row(st, "kr_win_casement_lit", [5, 6], 4)
    put_row(st, "kr_win_casement_lit", [1, 3], 5)
    put(st, "kr_sign_sangga_green_2x1", 5, 5)
    put(st, "gl_door_civic_2x1", 1, 6)
    put(st, "kr_win_shop_2x1", 5, 6)
    buildings.append({
        "id": "m018_kr_jumin_center",
        "nameKo": "동 주민센터",
        "nameEn": "Neighborhood Jumin-Center Community Hall",
        "category": "civic",
        "style": "kr_civic",
        "interior": "office",
        "width": 8, "height": 7,
        "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}],
        "tags": ["주민센터", "행정복지센터", "동사무소", "관공서", "community-center", "civic"],
        "stamps": st,
    })

    # 6. District Office Gucheong (12x9)
    st = []
    add_deck(st, "kr_deck_green", 0, 2, 12, 2)
    add_walls(st, "gl_wall_civic_white", 0, 4, 12, 5, ground_y=8)
    add_deck(st, "kr_deck_conc", 2, 0, 8, 3)
    add_walls(st, "gl_wall_civic_white", 2, 3, 8, 6, ground_y=8)
    put(st, "gl_prop_penthouse_2x2", 5, 0)
    put(st, "m018_prop_flagpole_2x1", 3, 1)
    put(st, "kr_prop_hvac", 8, 1)
    put(st, "kr_prop_hvac", 1, 2)
    put(st, "kr_prop_hvac", 10, 2)
    for ry in (4, 5, 6):
        put_row(st, "kr_win_ribbon", range(3, 9), ry)
    for ry in (5, 6, 7):
        put_row(st, "kr_win_casement", [1, 10], ry)
    put(st, "kr_win_casement_lit", 3, 7)
    put(st, "gl_sign_civic_2x1", 5, 7)
    put(st, "kr_win_casement_lit", 8, 7)
    put(st, "kr_win_casement", 1, 8)
    put(st, "kr_win_shop_2x1", 3, 8)
    put(st, "gl_door_civic_2x1", 5, 8)
    put(st, "kr_win_shop_2x1", 7, 8)
    put(st, "kr_win_casement", 10, 8)
    buildings.append({
        "id": "m018_kr_gucheong",
        "nameKo": "구청사",
        "nameEn": "District Office (Gucheong)",
        "category": "civic",
        "style": "kr_civic",
        "interior": "office",
        "width": 12, "height": 9,
        "doorEvents": [{"x": 5, "y": 8, "w": 2, "h": 1}],
        "tags": ["구청", "구청사", "관공서", "행정청사", "district-office", "gucheong", "civic"],
        "stamps": st,
    })

    # 7. Municipal City Hall (14x12)
    st = []
    add_deck(st, "kr_deck_tile", 0, 5, 14, 2)
    add_walls(st, "gl_wall_civic_white", 0, 7, 14, 5, ground_y=11)
    add_deck(st, "gl_deck_steel", 3, 0, 8, 3)
    add_walls(st, "gl_wall_glass_dubai", 3, 3, 8, 9, ground_y=11)
    put(st, "gl_prop_helipad_3x3", 5, 0)
    put(st, "m018_prop_flagpole_2x1", 8, 1)
    put(st, "gl_prop_skylight_2x1", 1, 5)
    put(st, "gl_prop_skylight_2x1", 11, 5)
    for ry in (4, 5, 6, 7, 8):
        put_row(st, "gl_win_ribbon", range(4, 10), ry)
    for ry in (7, 8, 9, 10):
        put_row(st, "gl_win_arched", [1, 2, 11, 12], ry)
    put(st, "gl_win_ribbon", 4, 9)
    put(st, "gl_sign_civic_2x1", 6, 9)
    put(st, "gl_win_ribbon", 9, 9)
    put(st, "gl_win_shop_2x1", 4, 10)
    put(st, "gl_awning_blue_2x1", 6, 10)
    put(st, "gl_win_shop_2x1", 8, 10)
    put(st, "gl_door_terminal_2x1", 1, 11)
    put(st, "kr_win_shop_2x1", 4, 11)
    put(st, "gl_door_civic_2x1", 6, 11)
    put(st, "kr_win_shop_2x1", 8, 11)
    put(st, "gl_door_terminal_2x1", 11, 11)
    buildings.append({
        "id": "m018_kr_city_hall",
        "nameKo": "시청사 본관",
        "nameEn": "Municipal City Hall",
        "category": "civic",
        "style": "kr_civic_landmark",
        "interior": "office",
        "width": 14, "height": 12,
        "doorEvents": [
            {"x": 1, "y": 11, "w": 2, "h": 1},
            {"x": 6, "y": 11, "w": 2, "h": 1},
            {"x": 11, "y": 11, "w": 2, "h": 1},
        ],
        "tags": ["시청", "서울시청", "시청사", "관공서", "city-hall", "municipal", "landmark"],
        "stamps": st,
    })

    # 8. Metropolitan Police Station (11x9)
    st = []
    add_deck(st, "kr_deck_green", 6, 2, 5, 2)
    add_walls(st, "gl_wall_panelka", 6, 4, 5, 5, ground_y=8)
    add_deck(st, "kr_deck_conc", 0, 0, 7, 3)
    add_walls(st, "gl_wall_civic_white", 0, 3, 7, 6, ground_y=8)
    put(st, "gl_prop_helipad_3x3", 2, 0)
    put(st, "kr_prop_antenna", 5, 1)
    put(st, "m018_prop_flagpole_2x1", 7, 2)
    put(st, "kr_prop_hvac", 9, 3)
    for ry in (4, 5):
        put_row(st, "kr_win_casement", [1, 2, 4, 5], ry)
        put(st, "kr_win_ribbon", 3, ry)
    put_row(st, "kr_win_casement", [7, 8], 5)
    put(st, "kr_sign_vert_1x2", 9, 5)
    put(st, "kr_win_casement_lit", 1, 6)
    put(st, "m018_sign_police_2x1", 2, 6)
    put_row(st, "kr_win_casement_lit", [5, 7, 8], 6)
    put(st, "kr_win_casement_lit", 1, 7)
    put(st, "kr_awning_blue_2x1", 2, 7)
    put_row(st, "kr_win_casement_lit", [5, 7, 8], 7)
    put(st, "kr_win_casement", 1, 8)
    put(st, "gl_door_civic_2x1", 2, 8)
    put(st, "kr_win_casement", 5, 8)
    put(st, "gl_door_loading_2x1", 7, 8)
    buildings.append({
        "id": "m018_kr_police_station",
        "nameKo": "광역 경찰서",
        "nameEn": "Metropolitan Police Station",
        "category": "civic",
        "style": "kr_safety",
        "interior": "police",
        "width": 11, "height": 9,
        "doorEvents": [{"x": 2, "y": 8, "w": 2, "h": 1}, {"x": 7, "y": 8, "w": 2, "h": 1}],
        "tags": ["경찰서", "경찰", "치안", "관공서", "police-station", "police", "safety"],
        "stamps": st,
    })

    # 9. Neighborhood Jigudae Police Box (6x6)
    st = []
    add_deck(st, "kr_deck_green", 0, 0, 6, 2)
    add_walls(st, "gl_wall_civic_white", 0, 2, 6, 4, ground_y=5)
    put(st, "m018_prop_flagpole_2x1", 1, 0)
    put(st, "kr_prop_antenna", 4, 0)
    put(st, "kr_prop_hvac", 4, 1)
    put_row(st, "kr_win_casement_lit", [1, 2, 3, 4], 2)
    put(st, "kr_win_casement", 1, 3)
    put(st, "m018_sign_police_2x1", 2, 3)
    put(st, "kr_win_casement", 4, 3)
    put(st, "kr_win_casement_lit", 1, 4)
    put(st, "kr_awning_blue_2x1", 2, 4)
    put(st, "kr_win_casement_lit", 4, 4)
    put(st, "kr_win_casement_lit", 1, 5)
    put(st, "kr_door_sangga_2x1", 2, 5)
    put(st, "kr_win_casement_lit", 4, 5)
    buildings.append({
        "id": "m018_kr_jigudae",
        "nameKo": "지구대·파출소",
        "nameEn": "Neighborhood Jigudae Police Box",
        "category": "civic",
        "style": "kr_safety",
        "interior": "police",
        "width": 6, "height": 6,
        "doorEvents": [{"x": 2, "y": 5, "w": 2, "h": 1}],
        "tags": ["지구대", "파출소", "경찰", "치안", "police-box", "jigudae", "safety"],
        "stamps": st,
    })

    # 10. 119 Fire Safety Station (10x7)
    st = []
    add_deck(st, "kr_deck_green", 3, 2, 7, 2)
    add_walls(st, "gl_wall_civic_white", 3, 4, 7, 3, ground_y=6)
    add_deck(st, "kr_deck_conc", 0, 0, 4, 2)
    add_walls(st, "kr_wall_brick", 0, 2, 4, 5, ground_y=6)
    put(st, "kr_prop_antenna", 1, 0)
    put(st, "kr_prop_hvac", 2, 1)
    put(st, "m018_prop_flagpole_2x1", 5, 2)
    put(st, "kr_prop_solar_2x1", 7, 2)
    for ry in (2, 3, 4):
        put_row(st, "kr_win_casement_lit", [1, 2], ry)
    put(st, "kr_win_ribbon", 4, 4)
    put(st, "m018_sign_fire119_2x1", 5, 4)
    put_row(st, "kr_win_ribbon", [7, 8], 4)
    put_row(st, "kr_win_casement", [1, 2], 5)
    put(st, "kr_awning_red_2x1", 4, 5)
    put(st, "kr_awning_red_2x1", 7, 5)
    put(st, "kr_door_villa_1x1", 1, 6)
    put(st, "kr_win_casement_lit", 2, 6)
    put(st, "m018_door_firebay_2x1", 4, 6)
    put(st, "m018_door_firebay_2x1", 7, 6)
    buildings.append({
        "id": "m018_kr_fire_station",
        "nameKo": "119 소방안전센터",
        "nameEn": "119 Fire Safety Station",
        "category": "civic",
        "style": "kr_safety",
        "interior": "fire",
        "width": 10, "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 1, "h": 1},
            {"x": 4, "y": 6, "w": 2, "h": 1},
            {"x": 7, "y": 6, "w": 2, "h": 1},
        ],
        "tags": ["소방서", "119", "안전센터", "구조대", "fire-station", "firehouse", "safety"],
        "stamps": st,
    })

    # 11. Korea Post Office Building (9x7)
    st = []
    add_deck(st, "kr_deck_conc", 5, 2, 4, 2)
    add_walls(st, "kr_wall_sangga", 5, 4, 4, 3, ground_y=6)
    add_deck(st, "kr_deck_tile", 0, 0, 6, 2)
    add_walls(st, "kr_wall_brick", 0, 2, 6, 5, ground_y=6)
    put(st, "m018_prop_flagpole_2x1", 1, 0)
    put(st, "kr_prop_solar_2x1", 3, 0)
    put(st, "kr_prop_tank_steel", 7, 2)
    put_row(st, "kr_win_casement", [1, 2, 3, 4], 2)
    put_row(st, "kr_win_casement_lit", [1, 2, 3, 4], 3)
    put(st, "kr_win_casement", 1, 4)
    put(st, "m018_sign_post_2x1", 2, 4)
    put(st, "kr_win_casement", 4, 4)
    put_row(st, "kr_win_casement", [6, 7], 4)
    put(st, "kr_win_casement_lit", 1, 5)
    put(st, "kr_awning_red_2x1", 2, 5)
    put_row(st, "kr_win_casement_lit", [4, 6, 7], 5)
    put(st, "kr_win_casement_lit", 1, 6)
    put(st, "kr_door_sangga_2x1", 2, 6)
    put(st, "kr_win_casement_lit", 4, 6)
    put(st, "gl_door_loading_2x1", 6, 6)
    buildings.append({
        "id": "m018_kr_post_office",
        "nameKo": "우체국",
        "nameEn": "Korea Post Office Building",
        "category": "civic",
        "style": "kr_civic",
        "interior": "office",
        "width": 9, "height": 7,
        "doorEvents": [{"x": 2, "y": 6, "w": 2, "h": 1}, {"x": 6, "y": 6, "w": 2, "h": 1}],
        "tags": ["우체국", "우편", "택배", "관공서", "post-office", "korea-post", "civic"],
        "stamps": st,
    })

    # 12. District Courthouse (14x10)
    st = []
    add_deck(st, "kr_deck_conc", 0, 3, 14, 2)
    add_walls(st, "gl_wall_sandstone", 0, 5, 14, 5, ground_y=9)
    add_deck(st, "kr_deck_tile", 3, 0, 8, 3)
    add_walls(st, "gl_wall_civic_white", 3, 3, 8, 7, ground_y=9)
    put(st, "gl_prop_penthouse_2x2", 6, 0)
    put(st, "m018_prop_flagpole_2x1", 4, 1)
    put(st, "gl_prop_skylight_2x1", 8, 1)
    put(st, "kr_prop_hvac", 1, 3)
    put(st, "kr_prop_hvac", 12, 3)
    for ry in (4, 5, 6, 7):
        put_row(st, "gl_win_arched", range(4, 10), ry)
    for ry in (6, 7, 8):
        put_row(st, "gl_win_arched", [1, 2, 11, 12], ry)
    put_row(st, "gl_win_arched", [4, 5, 8, 9], 8)
    put(st, "gl_sign_civic_2x1", 6, 8)
    put_row(st, "gl_win_arched", [1, 2, 4, 9, 11, 12], 9)
    put(st, "gl_door_civic_2x1", 6, 9)
    buildings.append({
        "id": "m018_kr_courthouse",
        "nameKo": "지방법원 청사",
        "nameEn": "District Courthouse",
        "category": "civic",
        "style": "kr_civic_landmark",
        "interior": "office",
        "width": 14, "height": 10,
        "doorEvents": [{"x": 6, "y": 9, "w": 2, "h": 1}],
        "tags": ["법원", "지방법원", "재판소", "관공서", "courthouse", "court", "judicial"],
        "stamps": st,
    })

    # 13. Tax Office Building (9x9)
    st = []
    add_deck(st, "kr_deck_green", 5, 3, 4, 2)
    add_walls(st, "gl_wall_civic_white", 5, 5, 4, 4, ground_y=8)
    add_deck(st, "kr_deck_conc", 0, 0, 6, 2)
    add_walls(st, "kr_wall_apt", 0, 2, 6, 7, ground_y=8)
    put(st, "gl_prop_cooling_tower_2x2", 1, 0)
    put(st, "kr_prop_hvac", 4, 0)
    put(st, "kr_prop_solar_2x1", 6, 3)
    for ry in (3, 4, 5, 6):
        put_row(st, "kr_win_ribbon", [1, 2, 3, 4], ry)
    for ry in (5, 6):
        put_row(st, "kr_win_casement", [6, 7], ry)
    put(st, "kr_win_casement_lit", 1, 7)
    put(st, "gl_sign_civic_2x1", 2, 7)
    put(st, "kr_win_casement_lit", 4, 7)
    put(st, "kr_sign_sangga_blue_2x1", 6, 7)
    put(st, "kr_win_casement_lit", 1, 8)
    put(st, "gl_door_civic_2x1", 2, 8)
    put(st, "kr_win_casement_lit", 4, 8)
    put(st, "kr_door_apt_2x1", 6, 8)
    buildings.append({
        "id": "m018_kr_tax_office",
        "nameKo": "세무서 청사",
        "nameEn": "Tax Office Building",
        "category": "civic",
        "style": "kr_civic",
        "interior": "office",
        "width": 9, "height": 9,
        "doorEvents": [{"x": 2, "y": 8, "w": 2, "h": 1}, {"x": 6, "y": 8, "w": 2, "h": 1}],
        "tags": ["세무서", "국세청", "관공서", "청사", "tax-office", "government", "civic"],
        "stamps": st,
    })

    # 14. National Health Insurance Office (10x10)
    st = []
    add_deck(st, "kr_deck_green", 0, 4, 10, 2)
    add_walls(st, "gl_wall_civic_white", 0, 6, 10, 4, ground_y=9)
    add_deck(st, "gl_deck_steel", 2, 0, 6, 2)
    add_walls(st, "kr_wall_glass", 2, 2, 6, 8, ground_y=9)
    put(st, "gl_prop_penthouse_2x2", 3, 0)
    put(st, "gl_prop_sat_dish", 6, 0)
    put(st, "kr_prop_hvac", 1, 4)
    put(st, "kr_prop_hvac", 8, 4)
    for ry in (3, 4, 5, 6):
        put_row(st, "gl_win_ribbon", [3, 4, 5, 6], ry)
    for ry in (6, 7):
        put_row(st, "kr_win_casement_lit", [1, 8], ry)
    put(st, "gl_sign_hospital_1x1", 3, 7)
    put(st, "gl_sign_civic_2x1", 4, 7)
    put(st, "gl_sign_hospital_1x1", 6, 7)
    put_row(st, "kr_win_casement_lit", [1, 3, 6, 8], 8)
    put(st, "gl_awning_teal_2x1", 4, 8)
    put_row(st, "kr_win_casement_lit", [1, 8], 9)
    put_row(st, "kr_win_ribbon", [3, 6], 9)
    put(st, "gl_door_terminal_2x1", 4, 9)
    buildings.append({
        "id": "m018_kr_nhis_office",
        "nameKo": "국민건강보험공단 지사",
        "nameEn": "National Health Insurance Office",
        "category": "civic",
        "style": "kr_civic",
        "interior": "office",
        "width": 10, "height": 10,
        "doorEvents": [{"x": 4, "y": 9, "w": 2, "h": 1}],
        "tags": ["건강보험공단", "국민건강보험", "공공기관", "관공서", "nhis", "health-insurance", "civic"],
        "stamps": st,
    })

    # 15. Driver's License & Transit Center (11x7)
    st = []
    add_deck(st, "gl_deck_steel", 6, 2, 5, 2)
    add_walls(st, "gl_wall_industrial", 6, 4, 5, 3, ground_y=6)
    add_deck(st, "kr_deck_conc", 0, 0, 7, 2)
    add_walls(st, "gl_wall_panelka", 0, 2, 7, 5, ground_y=6)
    put(st, "kr_prop_solar_2x1", 1, 0)
    put(st, "kr_prop_solar_2x1", 4, 0)
    put(st, "kr_prop_antenna", 8, 2)
    put(st, "gl_prop_hvac", 9, 3)
    for ry in (2, 3):
        put_row(st, "kr_win_ribbon", [1, 2, 3, 4, 5], ry)
    put(st, "kr_win_casement_lit", 1, 4)
    put(st, "gl_sign_civic_2x1", 2, 4)
    put(st, "kr_win_casement_lit", 5, 4)
    put(st, "kr_sign_sangga_blue_2x1", 7, 4)
    put(st, "kr_win_casement_lit", 1, 5)
    put(st, "kr_awning_blue_2x1", 2, 5)
    put(st, "kr_win_casement_lit", 5, 5)
    put(st, "gl_win_factory_2x1", 7, 5)
    put(st, "kr_win_casement", 1, 6)
    put(st, "gl_door_civic_2x1", 2, 6)
    put(st, "kr_win_casement", 5, 6)
    put(st, "kr_door_shutter_2x1", 7, 6)
    buildings.append({
        "id": "m018_kr_drivers_license",
        "nameKo": "운전면허시험장·교통센터",
        "nameEn": "Driver's License & Transit Center",
        "category": "transit",
        "style": "kr_civic",
        "interior": "office",
        "width": 11, "height": 7,
        "doorEvents": [{"x": 2, "y": 6, "w": 2, "h": 1}, {"x": 7, "y": 6, "w": 2, "h": 1}],
        "tags": ["운전면허시험장", "도로교통공단", "교통센터", "차량등록", "drivers-license", "dmv", "transit"],
        "stamps": st,
    })

    # 16. Harbor Passenger Terminal (14x8)
    st = []
    add_deck(st, "gl_deck_steel", 0, 3, 14, 2)
    add_walls(st, "gl_wall_civic_white", 0, 5, 14, 3, ground_y=7)
    add_sloped_roof(st, "gl_roof_teal", 2, 0, 10, 3)
    add_walls(st, "kr_wall_glass", 2, 3, 10, 5, ground_y=7)
    put(st, "gl_prop_sat_dish", 1, 3)
    put(st, "kr_prop_antenna", 12, 3)
    put_row(st, "gl_win_ribbon", range(3, 11), 4)
    put(st, "kr_win_casement_lit", 1, 5)
    put(st, "kr_sign_sangga_blue_2x1", 3, 5)
    put(st, "gl_sign_civic_2x1", 6, 5)
    put(st, "kr_sign_sangga_blue_2x1", 9, 5)
    put(st, "kr_win_casement_lit", 12, 5)
    put(st, "kr_win_casement_lit", 1, 6)
    put(st, "gl_awning_teal_2x1", 3, 6)
    put(st, "gl_win_shop_2x1", 6, 6)
    put(st, "gl_awning_teal_2x1", 9, 6)
    put(st, "kr_win_casement_lit", 12, 6)
    put(st, "kr_win_casement", 1, 7)
    put(st, "gl_door_terminal_2x1", 3, 7)
    put(st, "kr_win_shop_2x1", 6, 7)
    put(st, "gl_door_terminal_2x1", 9, 7)
    put(st, "kr_win_casement", 12, 7)
    buildings.append({
        "id": "m018_kr_harbor_terminal",
        "nameKo": "연안여객터미널",
        "nameEn": "Harbor Passenger Terminal",
        "category": "transit",
        "style": "kr_modern_transit",
        "interior": "station",
        "width": 14, "height": 8,
        "doorEvents": [{"x": 3, "y": 7, "w": 2, "h": 1}, {"x": 9, "y": 7, "w": 2, "h": 1}],
        "tags": ["여객터미널", "연안부두", "항구", "페리터미널", "harbor-terminal", "ferry", "port"],
        "stamps": st,
    })

    # 17. Public Parking Garage Tower (7x11)
    st = []
    add_deck(st, "kr_deck_conc", 0, 0, 7, 2)
    add_walls(st, "gl_wall_panelka", 0, 2, 7, 9, ground_y=10)
    put(st, "kr_prop_oktapbang_2x2", 1, 0)
    put(st, "kr_prop_hvac", 4, 0)
    put(st, "kr_prop_tank_steel", 5, 1)
    for ry in (2, 3, 4, 5, 6, 7, 8):
        put_row(st, "gl_win_ribbon", [1, 2, 3, 4], ry)
    put(st, "kr_sign_vert_1x2", 5, 3)
    put(st, "kr_sign_vert_1x2", 5, 6)
    put(st, "kr_sign_sangga_blue_2x1", 1, 9)
    put(st, "kr_sign_sangga_green_2x1", 4, 9)
    put(st, "m018_door_firebay_2x1", 1, 10)
    put(st, "kr_door_shutter_2x1", 4, 10)
    buildings.append({
        "id": "m018_kr_parking_tower",
        "nameKo": "공영 주차타워",
        "nameEn": "Public Parking Garage Tower",
        "category": "transit",
        "style": "kr_modern_transit",
        "interior": "garage",
        "width": 7, "height": 11,
        "doorEvents": [{"x": 1, "y": 10, "w": 2, "h": 1}, {"x": 4, "y": 10, "w": 2, "h": 1}],
        "tags": ["공영주차장", "주차타워", "기계식주차장", "주차빌딩", "parking-garage", "parking-tower"],
        "stamps": st,
    })

    # 18. Korean Gas Station & Mart (10x6)
    st = []
    add_deck(st, "gl_deck_steel", 0, 1, 6, 2)
    add_walls(st, "gl_wall_industrial", 0, 3, 6, 3, ground_y=5)
    add_deck(st, "kr_deck_green", 5, 0, 5, 2)
    add_walls(st, "kr_wall_sangga", 5, 2, 5, 4, ground_y=5)
    put(st, "kr_prop_solar_2x1", 1, 1)
    put(st, "kr_prop_tank_steel", 6, 0)
    put(st, "kr_prop_hvac", 8, 0)
    put_row(st, "kr_win_casement_lit", [6, 7, 8], 2)
    put(st, "kr_sign_sangga_red_2x1", 1, 3)
    put(st, "kr_awning_orange_2x1", 3, 3)
    put(st, "kr_sign_sangga_green_2x1", 6, 3)
    put(st, "gl_win_shop_2x1", 1, 4)
    put_row(st, "kr_win_casement_lit", [3, 4], 4)
    put(st, "kr_awning_orange_2x1", 6, 4)
    put(st, "m018_door_firebay_2x1", 1, 5)
    put_row(st, "kr_win_casement_lit", [3, 4], 5)
    put(st, "kr_door_sangga_2x1", 6, 5)
    put(st, "kr_win_casement_lit", 8, 5)
    buildings.append({
        "id": "m018_kr_gas_station",
        "nameKo": "주유소·편의점",
        "nameEn": "Korean Gas Station & Mart",
        "category": "transit",
        "style": "kr_commercial_transit",
        "interior": "shop",
        "width": 10, "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}, {"x": 6, "y": 5, "w": 2, "h": 1}],
        "tags": ["주유소", "세차장", "편의점", "셀프주유소", "gas-station", "petrol", "mart"],
        "stamps": st,
    })

    # 19. Highway Rest-Area Building (14x7)
    st = []
    add_deck(st, "kr_deck_tile", 0, 2, 14, 2)
    add_walls(st, "kr_wall_sangga", 0, 4, 14, 3, ground_y=6)
    add_sloped_roof(st, "kr_roof_hanok", 3, 0, 8, 3)
    add_walls(st, "kr_wall_hanok", 3, 3, 8, 4, ground_y=6)
    put(st, "kr_prop_solar_2x1", 1, 2)
    put(st, "kr_prop_solar_2x1", 11, 2)
    put_row(st, "kr_win_hanok_lattice", range(4, 10), 3)
    put(st, "kr_sign_sangga_green_2x1", 1, 4)
    put(st, "gl_sign_civic_2x1", 6, 4)
    put(st, "kr_sign_sangga_red_2x1", 11, 4)
    put(st, "kr_awning_orange_2x1", 1, 5)
    put(st, "kr_win_shop_2x1", 4, 5)
    put(st, "kr_win_shop_2x1", 8, 5)
    put(st, "kr_awning_blue_2x1", 11, 5)
    put(st, "kr_door_sangga_2x1", 1, 6)
    put(st, "kr_win_shop_2x1", 4, 6)
    put(st, "gl_door_terminal_2x1", 6, 6)
    put(st, "kr_win_shop_2x1", 8, 6)
    put(st, "kr_door_sangga_2x1", 11, 6)
    buildings.append({
        "id": "m018_kr_highway_rest_area",
        "nameKo": "고속도로 휴게소",
        "nameEn": "Highway Rest-Area Building",
        "category": "transit",
        "style": "kr_neo_hanok_transit",
        "interior": "shop",
        "width": 14, "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 2, "h": 1},
            {"x": 6, "y": 6, "w": 2, "h": 1},
            {"x": 11, "y": 6, "w": 2, "h": 1},
        ],
        "tags": ["고속도로휴게소", "휴게소", "푸드코트", "고속도로", "rest-area", "service-area", "highway"],
        "stamps": st,
    })

    # 20. Civic Culture & Arts Hall (14x10)
    st = []
    add_deck(st, "kr_deck_tile", 0, 4, 14, 2)
    add_walls(st, "gl_wall_sandstone", 0, 6, 14, 4, ground_y=9)
    add_deck(st, "gl_deck_steel", 3, 0, 8, 3)
    add_walls(st, "gl_wall_glass_dubai", 3, 3, 8, 7, ground_y=9)
    put(st, "gl_prop_dome_2x2", 6, 0)
    put(st, "gl_prop_skylight_2x1", 4, 1)
    put(st, "gl_prop_skylight_2x1", 8, 1)
    put(st, "m018_prop_flagpole_2x1", 1, 4)
    put(st, "gl_prop_skylight_2x1", 11, 4)
    for ry in (4, 5, 6):
        put_row(st, "gl_win_ribbon", range(4, 10), ry)
    for ry in (6, 7, 8):
        put_row(st, "gl_win_arched", [1, 2, 11, 12], ry)
    put_row(st, "gl_win_arched", [4, 5, 8, 9], 7)
    put(st, "gl_sign_civic_2x1", 6, 7)
    put(st, "kr_awning_red_2x1", 4, 8)
    put(st, "kr_awning_red_2x1", 6, 8)
    put(st, "kr_awning_red_2x1", 8, 8)
    put(st, "kr_win_shop_2x1", 1, 9)
    put(st, "gl_door_terminal_2x1", 4, 9)
    put(st, "gl_door_civic_2x1", 6, 9)
    put(st, "gl_door_terminal_2x1", 8, 9)
    put(st, "kr_win_shop_2x1", 11, 9)
    buildings.append({
        "id": "m018_kr_culture_arts_hall",
        "nameKo": "시민문화예술회관",
        "nameEn": "Civic Culture & Arts Hall",
        "category": "civic",
        "style": "kr_civic_landmark",
        "interior": "hall",
        "width": 14, "height": 10,
        "doorEvents": [
            {"x": 4, "y": 9, "w": 2, "h": 1},
            {"x": 6, "y": 9, "w": 2, "h": 1},
            {"x": 8, "y": 9, "w": 2, "h": 1},
        ],
        "tags": ["문화예술회관", "시민회관", "예술의전당", "공연장", "culture-hall", "arts-center", "civic"],
        "stamps": st,
    })

    return buildings


def main() -> dict[str, Any]:
    bespoke = build_bespoke_parts()
    print(f"[{PACK_ID}] generated {len(bespoke)} bespoke parts: {', '.join(bespoke)}")
    buildings = build_20_buildings()
    return build_modern_pack(PACK_ID, PACK_CODE, REGION, TITLE, buildings)


if __name__ == "__main__":
    main()
