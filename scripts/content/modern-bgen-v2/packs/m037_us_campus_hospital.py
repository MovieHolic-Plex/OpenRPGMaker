"""Global Modern 2,000 Pack `m037_us_campus_hospital` (US Schools, Ivy-League Campuses, Hospitals, Churches & Cultural Halls — 20 Buildings).

Generates:
  - 6 bespoke verified 16px modular parts (`m037_*`) into:
      tiledata/modern-city/global2000/packs/m037_us_campus_hospital/parts/
  - 20 distinct American schools, Ivy-League campuses, hospitals, churches & cultural halls into:
      tiledata/modern-city/global2000/packs/m037_us_campus_hospital/

Strict invariants:
  - Locked `fable-city.json` palette (pv=0, av=0, #000000=0px)
  - True 2-layer compilation (pixelDiff=0 vs flat)
  - >= 2 roof rows on every building massing volume
  - Grounded rooftop props ONLY on solid roof cells (zero floating components)
  - Flush bottom-row `doorEvents` with zero opening overlaps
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

PACK_ID = "m037_us_campus_hospital"
PACK_CODE = "m037"
REGION = "us"
PACK_TITLE = "미국 대학·병원·박물관·교회 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# 6 Bespoke Modular Parts (`m037_*`)
# ---------------------------------------------------------------------------

def make_m037_prop_white_steeple_2x2() -> Image.Image:
    """32x32 New England colonial white-clapboard church belfry & tapered needle steeple."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    # 1. Grounded square white timber belfry plinth & cornice base (y=21..31)
    _fill(im, 4, 29, 28, 32, rc("coolwhite", 0))
    _fill(im, 5, 29, 27, 31, rc("white", 4))
    _fill(im, 5, 28, 27, 29, rc("white", 6))
    _fill(im, 6, 20, 26, 29, rc("coolwhite", 0))
    _fill(im, 7, 21, 25, 28, rc("white", 5))
    _fill(im, 7, 21, 11, 28, rc("white", 6))      # sunlit left face
    _fill(im, 21, 21, 25, 28, rc("coolwhite", 3)) # shaded right face
    # Colonial louvered bell arches (2 arched bays)
    for lx in (10, 18):
        _fill(im, lx, 22, lx + 4, 27, rc("steel", 1))
        _fill(im, lx + 1, 21, lx + 3, 22, rc("steel", 1))
        _fill(im, lx + 1, 22, lx + 3, 26, rc("tile", 3))
        _fill(im, lx + 1, 23, lx + 3, 24, rc("tile", 1))
        _fill(im, lx + 1, 25, lx + 3, 26, rc("tile", 1))

    # 2. Octagonal white lantern tier with brass railing (y=14..20)
    _fill(im, 5, 19, 27, 21, rc("coolwhite", 1))
    _fill(im, 6, 19, 26, 20, rc("white", 6))
    _fill(im, 9, 14, 23, 19, rc("coolwhite", 0))
    _fill(im, 10, 15, 22, 19, rc("white", 5))
    _fill(im, 10, 15, 13, 19, rc("white", 6))
    _fill(im, 19, 15, 22, 19, rc("coolwhite", 3))
    # Warm glowing bell lantern center
    _fill(im, 14, 15, 18, 19, rc("wood", 2))
    _fill(im, 15, 16, 17, 18, rc("yellow", 4))

    # 3. Steep New England slate-and-white needle spire (y=5..14)
    spire_rows = [
        (13, 9, 23), (12, 10, 22), (11, 11, 21), (10, 12, 20),
        (9, 12, 20), (8, 13, 19), (7, 13, 19), (6, 14, 18), (5, 14, 18),
    ]
    for y, x0, x1 in spire_rows:
        _fill(im, x0, y, x1, y + 1, rc("tile", 1))
        if x1 - x0 > 2:
            _fill(im, x0 + 1, y, x1 - 1, y + 1, rc("white", 5))
            mid = (x0 + x1) // 2
            _fill(im, x0 + 1, y, mid, y + 1, rc("white", 6))
            _fill(im, mid, y, x1 - 1, y + 1, rc("coolwhite", 3))

    # 4. Golden colonial cross finial (y=1..5)
    _fill(im, 15, 1, 17, 6, rc("yellow", 3))
    _fill(im, 13, 2, 19, 4, rc("yellow", 3))
    _fill(im, 15, 1, 16, 5, rc("yellow", 5))
    _fill(im, 13, 2, 18, 3, rc("yellow", 5))
    return im


def make_m037_prop_ivy_clocktower_2x2() -> Image.Image:
    """32x32 Ivy League collegiate brick & limestone clock cupola with verdigris copper dome."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    # 1. Grounded brick + limestone collegiate clock drum (y=16..31)
    _fill(im, 3, 29, 29, 32, rc("stone", 1))
    _fill(im, 4, 29, 28, 31, rc("cream", 4))
    _fill(im, 4, 28, 28, 29, rc("cream", 6))
    _fill(im, 5, 16, 27, 29, rc("brick", 1))
    _fill(im, 6, 17, 26, 28, rc("brick", 3))
    _fill(im, 6, 17, 9, 28, rc("brick", 4))   # sunlit left brick pier
    _fill(im, 23, 17, 26, 28, rc("brick", 2)) # shaded right brick pier
    # Limestone quoins on left/right corners
    for qy in (18, 21, 24, 27):
        _fill(im, 6, qy, 8, qy + 2, rc("cream", 5))
        _fill(im, 24, qy, 26, qy + 2, rc("cream", 3))

    # 2. Central Collegiate Illuminated Clock Face (x=10..22, y=17..27)
    _fill(im, 11, 17, 21, 27, rc("stone", 1))
    _fill(im, 10, 18, 22, 26, rc("stone", 1))
    _fill(im, 12, 18, 20, 26, rc("yellow", 3)) # brass bezel
    _fill(im, 11, 19, 21, 25, rc("yellow", 4))
    _fill(im, 13, 19, 19, 25, rc("cream", 6))  # ivory clock dial
    _fill(im, 12, 20, 20, 24, rc("cream", 6))
    # Cardinal hour marks + hands at 2:50
    _set(im, 16, 19, rc("navy", 1))
    _set(im, 19, 22, rc("navy", 1))
    _set(im, 16, 25, rc("navy", 1))
    _set(im, 13, 22, rc("navy", 1))
    _set(im, 16, 22, rc("red", 3))
    _set(im, 17, 21, rc("navy", 1))
    _set(im, 18, 20, rc("navy", 1))
    _set(im, 15, 22, rc("navy", 1))
    _set(im, 14, 21, rc("navy", 1))

    # 3. Limestone cornice + oxidized copper patina lantern roof (y=6..16)
    _fill(im, 4, 15, 28, 17, rc("stone", 2))
    _fill(im, 5, 15, 27, 16, rc("cream", 6))
    dome_rows = [
        (14, 6, 26), (13, 7, 25), (12, 8, 24), (11, 9, 23),
        (10, 10, 22), (9, 11, 21), (8, 12, 20), (7, 13, 19), (6, 14, 18),
    ]
    for y, x0, x1 in dome_rows:
        _fill(im, x0, y, x1, y + 1, rc("teal", 1))
        if x1 - x0 > 2:
            _fill(im, x0 + 1, y, x1 - 1, y + 1, rc("teal", 3))
            mid_l = x0 + max(1, (x1 - x0) // 3)
            _fill(im, x0 + 1, y, mid_l, y + 1, rc("teal", 5))
            mid_r = x1 - max(1, (x1 - x0) // 4)
            _fill(im, mid_r, y, x1 - 1, y + 1, rc("teal", 2))

    # 4. Brass spire & weathervane finial (y=1..6)
    _fill(im, 15, 1, 17, 6, rc("yellow", 4))
    _fill(im, 13, 3, 19, 4, rc("yellow", 5))
    _set(im, 15, 1, rc("cream", 6))
    return im


def make_m037_sign_hospital_er_2x1() -> Image.Image:
    """32x16 American Hospital & Emergency Room lightbox sign (`H / EMERGENCY`)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    # Brushed steel bezel frame + 3/4 underside lip
    _fill(im, 1, 2, 31, 15, rc("steel", 1))
    _fill(im, 2, 3, 30, 13, rc("white", 6))
    _fill(im, 2, 13, 30, 14, rc("coolwhite", 2))
    # Left US blue hospital "H" badge (x=3..11)
    _fill(im, 3, 4, 11, 12, rc("blue", 2))
    _fill(im, 4, 5, 6, 11, rc("white", 6))
    _fill(im, 8, 5, 10, 11, rc("white", 6))
    _fill(im, 5, 7, 9, 9, rc("white", 6))
    # Right crimson EMERGENCY banner + red medical cross accent (x=12..29)
    _fill(im, 12, 4, 29, 8, rc("red", 3))
    _fill(im, 12, 4, 29, 5, rc("red", 4))
    # Crisp white "ER" / "EMERGENCY" pixel blocks
    for lx in (13, 16, 19, 22, 25):
        _fill(im, lx, 5, lx + 2, 7, rc("white", 6))
    # Lower white medical bar with red cross + blue sub-text
    _fill(im, 12, 8, 29, 12, rc("coolwhite", 5))
    _fill(im, 14, 9, 17, 11, rc("red", 4))
    _set(im, 15, 8, rc("red", 4))
    _set(im, 15, 11, rc("red", 4))
    _fill(im, 19, 9, 28, 11, rc("blue", 3))
    _fill(im, 20, 9, 27, 10, rc("coolwhite", 5))
    return im


def make_m037_sign_broadway_marquee_3x1() -> Image.Image:
    """48x16 illuminated historic Broadway / Civic Theater & Symphony marquee canopy."""
    im = Image.new("RGBA", (48, 16), TRANSPARENT)
    # Stepped brass & dark-crimson Art Deco marquee housing (x=1..47, y=1..15)
    _fill(im, 1, 2, 47, 15, rc("red", 1))
    _fill(im, 2, 1, 46, 3, rc("yellow", 3))     # gilded top crown
    _fill(im, 3, 1, 45, 2, rc("yellow", 5))
    # Main illuminated cream reader board (x=4..44, y=4..12)
    _fill(im, 3, 3, 45, 13, rc("red", 2))
    _fill(im, 4, 4, 44, 12, rc("cream", 6))
    _fill(im, 4, 11, 44, 12, rc("cream", 4))
    # Chasing marquee light bulbs along top & bottom rails
    for bx in range(3, 45, 3):
        _set(im, bx, 3, rc("yellow", 5))
        _set(im, bx + 1, 3, rc("cream", 6))
        _set(im, bx, 12, rc("yellow", 5))
        _set(im, bx + 1, 12, rc("cream", 6))
    # Left & right vertical bulb strips
    for by in (5, 7, 9, 11):
        _set(im, 2, by, rc("yellow", 5))
        _set(im, 45, by, rc("yellow", 5))
    # Bold crimson & navy theater lettering lines across reader board
    for tx in (6, 10, 14, 18, 23, 27, 31, 35, 39):
        _fill(im, tx, 5, tx + 3, 8, rc("red", 3))
        _set(im, tx + 1, 6, rc("cream", 6))
    for tx in (8, 13, 18, 23, 28, 33, 38):
        _fill(im, tx, 9, tx + 3, 11, rc("navy", 2))
    # 3/4 underside dark bronze canopy soffit with recessed downlights
    _fill(im, 2, 13, 46, 15, rc("wood", 2))
    for dx in range(6, 44, 6):
        _fill(im, dx, 13, dx + 2, 14, rc("yellow", 4))
    return im


def make_m037_prop_planetarium_dome_2x2() -> Image.Image:
    """32x32 American planetarium & science observatory dome on illuminated steel drum."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    # 1. Grounded cylindrical steel & limestone observatory drum (y=21..31)
    _fill(im, 2, 29, 30, 32, rc("steel", 1))
    _fill(im, 3, 21, 29, 30, rc("steel", 2))
    _fill(im, 4, 22, 28, 29, rc("coolwhite", 4))
    _fill(im, 4, 22, 12, 29, rc("white", 6))
    _fill(im, 22, 22, 28, 29, rc("coolwhite", 2))
    # Glowing cobalt planetarium ring band
    _fill(im, 4, 25, 28, 27, rc("blue", 3))
    _fill(im, 5, 25, 14, 26, rc("glass", 5))
    for gx in range(6, 26, 4):
        _set(im, gx, 26, rc("white", 6))

    # 2. Ribbed brushed-silver & titanium hemisphere dome (y=3..21)
    rows_span = [
        (3, 12, 20), (4, 10, 22), (5, 8, 24), (6, 7, 25), (7, 6, 26),
        (8, 5, 27), (9, 4, 28), (10, 4, 28), (11, 3, 29), (12, 3, 29),
        (13, 3, 29), (14, 3, 29), (15, 2, 30), (16, 2, 30), (17, 2, 30),
        (18, 2, 30), (19, 2, 30), (20, 2, 30), (21, 2, 30),
    ]
    for y, x0, x1 in rows_span:
        _fill(im, x0, y, x1, y + 1, rc("steel", 1))
        if x1 - x0 > 2:
            _fill(im, x0 + 1, y, x1 - 1, y + 1, rc("coolwhite", 4))
            mid_l = x0 + max(2, (x1 - x0) // 3)
            _fill(im, x0 + 1, y, mid_l, y + 1, rc("white", 6))
            mid_r = x1 - max(2, (x1 - x0) // 4)
            _fill(im, mid_r, y, x1 - 1, y + 1, rc("steel", 3))
    _fill(im, 12, 2, 20, 3, rc("steel", 1))
    # Observatory dome shutter slit with deep blue sky reflection
    _fill(im, 14, 3, 18, 21, rc("navy", 2))
    _fill(im, 15, 4, 17, 20, rc("blue", 3))
    _fill(im, 15, 5, 16, 13, rc("glass", 5))
    # Geodesic horizontal seam lines
    for sy in (9, 15):
        _fill(im, 4, sy, 14, sy + 1, rc("coolwhite", 2))
        _fill(im, 18, sy, 28, sy + 1, rc("steel", 2))
    return im


def make_m037_sign_pediment_crest_2x1() -> Image.Image:
    """32x16 Neoclassical American limestone pediment & gilded collegiate/civic crest."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    # Triangular stepped neoclassical pediment cornice (y=2..14)
    ped_rows = [
        (2, 13, 19), (3, 10, 22), (4, 7, 25), (5, 4, 28), (6, 2, 30),
    ]
    for y, x0, x1 in ped_rows:
        _fill(im, x0, y, x1, y + 1, rc("stone", 1))
        if x1 - x0 > 2:
            _fill(im, x0 + 1, y, x1 - 1, y + 1, rc("cream", 5))
            _fill(im, x0 + 1, y, min(x1 - 1, x0 + 4), y + 1, rc("cream", 6))
    # Entablature frieze plaque body (x=2..30, y=7..14)
    _fill(im, 1, 7, 31, 15, rc("stone", 1))
    _fill(im, 2, 7, 30, 8, rc("cream", 6))
    _fill(im, 2, 8, 30, 13, rc("cream", 4))
    _fill(im, 2, 13, 30, 14, rc("stone", 3))
    # Navy academic/civic banner ribbon with gold engraved inscription & central wreath emblem
    _fill(im, 4, 9, 28, 12, rc("navy", 2))
    for lx in (5, 8, 22, 25):
        _fill(im, lx, 10, lx + 2, 11, rc("yellow", 4))
    # Central gilded medallion seal
    _fill(im, 13, 4, 19, 12, rc("yellow", 2))
    _fill(im, 14, 5, 18, 11, rc("yellow", 4))
    _fill(im, 15, 6, 17, 10, rc("yellow", 5))
    _set(im, 15, 7, rc("red", 3))
    _set(im, 16, 8, rc("blue", 3))
    return im


def build_bespoke_parts() -> list[str]:
    """Generate and save all 6 bespoke m037_* parts with strict validation."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    specs = [
        ("m037_prop_white_steeple_2x2", make_m037_prop_white_steeple_2x2()),
        ("m037_prop_ivy_clocktower_2x2", make_m037_prop_ivy_clocktower_2x2()),
        ("m037_sign_hospital_er_2x1", make_m037_sign_hospital_er_2x1()),
        ("m037_sign_broadway_marquee_3x1", make_m037_sign_broadway_marquee_3x1()),
        ("m037_prop_planetarium_dome_2x2", make_m037_prop_planetarium_dome_2x2()),
        ("m037_sign_pediment_crest_2x1", make_m037_sign_pediment_crest_2x1()),
    ]
    out_ids: list[str] = []
    for pid, im in specs:
        save_modern_part(im, PARTS_DIR / f"{pid}.png", check_dark0=True)
        out_ids.append(pid)
    return out_ids


# ---------------------------------------------------------------------------
# Modular Stamp Helpers (enforcing >= 2 roof rows & clean 2-layer separation)
# ---------------------------------------------------------------------------

def st(part: str, x: int, y: int) -> dict[str, Any]:
    return {"part": part, "x": x, "y": y}


def deck_9(prefix: str, x: int, y: int, w: int, h: int) -> dict[str, Any]:
    assert w >= 2 and h >= 2, f"Deck {prefix} at ({x},{y}) must be >= 2x2 (got {w}x{h})"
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
        "center": [f"{prefix}_cA", f"{prefix}_cB"],
        "sw": f"{prefix}_sw",
        "s": f"{prefix}_s",
        "se": f"{prefix}_se",
    }


def sloped_roof(prefix: str, x: int, y: int, w: int, h: int) -> list[dict[str, Any]]:
    assert w >= 2 and h >= 2, f"Sloped roof {prefix} must be >= 2x2 (got {w}x{h})"
    ops: list[dict[str, Any]] = []
    ops.append({
        "macro": "wall_span",
        "x": x,
        "y": y,
        "w": w,
        "left": f"{prefix}_ridge_l",
        "mids": [f"{prefix}_ridge_m"],
        "right": f"{prefix}_ridge_r",
    })
    for dy in range(1, h - 1):
        ops.append({
            "macro": "wall_span",
            "x": x,
            "y": y + dy,
            "w": w,
            "left": f"{prefix}_slope_l",
            "mids": [f"{prefix}_slope_mA", f"{prefix}_slope_mB"],
            "right": f"{prefix}_slope_r",
        })
    ops.append({
        "macro": "wall_span",
        "x": x,
        "y": y + h - 1,
        "w": w,
        "left": f"{prefix}_eave_l",
        "mids": [f"{prefix}_eave_m"],
        "right": f"{prefix}_eave_r",
    })
    return ops


def wall_block(prefix: str, x: int, y: int, w: int, h: int, *, ground_floor: bool = True) -> list[dict[str, Any]]:
    assert w >= 2 and h >= 1, f"Wall block {prefix} invalid size {w}x{h}"
    ops: list[dict[str, Any]] = []
    upper_rows = h - 1 if ground_floor else h
    for dy in range(upper_rows):
        ops.append({
            "macro": "wall_span",
            "x": x,
            "y": y + dy,
            "w": w,
            "left": f"{prefix}_l",
            "mids": [f"{prefix}_mA", f"{prefix}_mB"],
            "right": f"{prefix}_r",
        })
    if ground_floor:
        ops.append({
            "macro": "wall_span",
            "x": x,
            "y": y + h - 1,
            "w": w,
            "left": f"{prefix}_gf_l",
            "mids": [f"{prefix}_gf_m"],
            "right": f"{prefix}_gf_r",
        })
    return ops


def win_row(part: str, xs: list[int], y: int) -> list[dict[str, Any]]:
    return [st(part, x, y) for x in xs]


# ---------------------------------------------------------------------------
# 20 Distinct American Campus, Hospital, Church & Cultural Buildings
# ---------------------------------------------------------------------------

def build_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Ivy League brick humanities hall (14x9)
    b1_stamps: list[dict[str, Any]] = [
        # Main Georgian slate-roofed academic hall (y=1..8, 3-row slate roof y=1..3)
        *sloped_roof("us_roof_slate", 0, 1, 14, 3),
        *wall_block("us_wall_brownstone", 0, 4, 14, 5, ground_floor=True),
        # Central raised cupola clock pavilion (x=5..9, y=0..8, 2-row solid tar deck y=0..1)
        deck_9("us_deck_tar", 5, 0, 4, 2),
        *wall_block("us_wall_brownstone", 5, 2, 4, 7, ground_floor=True),
        # Classic Georgian sash & arched windows
        *win_row("us_win_sash", [1, 3, 10, 12], 5),
        *win_row("us_win_sash_lit", [2, 4, 9, 11], 5),
        *win_row("us_win_arched", [1, 2, 3, 4, 9, 10, 11, 12], 6),
        *win_row("us_win_sash_lit", [1, 3, 10, 12], 7),
        *win_row("us_win_sash", [2, 4, 9, 11], 7),
        # Central pediment crest + arched seminar windows + grand stoop entry
        st("m037_sign_pediment_crest_2x1", 6, 3),
        st("us_win_arched", 6, 5),
        st("us_win_arched", 7, 5),
        st("us_win_sash_lit", 6, 6),
        st("us_win_sash_lit", 7, 6),
        st("us_door_stoop_2x1", 6, 8),
        st("us_door_porch_1x1", 1, 8),
        *win_row("us_win_sash", [3, 4, 9, 10, 12], 8),
        # Grounded Ivy League cupola clocktower on central deck + twin chimneys on slate slope
        st("m037_prop_ivy_clocktower_2x2", 6, 0),
        st("us_prop_chimney", 2, 2),
        st("us_prop_chimney", 11, 2),
    ]
    buildings.append({
        "id": "m037_01_us_ivy_humanities",
        "nameKo": "아이비리그 벽돌 인문관",
        "nameEn": "Ivy League Brick Humanities Hall",
        "category": "civic",
        "style": "us",
        "interior": "university",
        "width": 14,
        "height": 9,
        "doorEvents": [
            {"x": 6, "y": 8, "w": 2, "h": 1, "label": "인문관 중앙 현관"},
            {"x": 1, "y": 8, "w": 1, "h": 1, "label": "서측 강의동 출입구"},
        ],
        "tags": ["대학교", "아이비리그", "인문관", "적벽돌", "시계탑", "ivy-league", "university", "humanities", "campus", "clocktower"],
        "stamps": b1_stamps,
    })

    # 2. Campus science & robotics lab (14x10)
    b2_stamps: list[dict[str, Any]] = [
        # Left engineering research block (x=0..9, y=1..9, 2-row metal deck y=1..2)
        deck_9("us_deck_metal", 0, 1, 9, 2),
        *wall_block("gl_wall_industrial", 0, 3, 9, 7, ground_floor=True),
        # Raised right glass robotics atrium (x=8..14, y=0..9, 2-row steel deck y=0..1)
        deck_9("gl_deck_steel", 8, 0, 6, 2),
        *wall_block("us_wall_glass", 8, 2, 6, 8, ground_floor=True),
        # High-tech laboratory ribbon & factory bay glazing
        *win_row("us_win_ribbon", [1, 2, 3, 4, 5, 6], 4),
        *win_row("gl_win_ribbon", [1, 2, 3, 4, 5, 6], 5),
        st("gl_win_factory_2x1", 1, 7),
        st("gl_win_factory_2x1", 5, 7),
        *win_row("us_win_ribbon", [9, 10, 11, 12], 3),
        *win_row("us_win_ribbon", [9, 10, 11, 12], 5),
        *win_row("gl_win_casement_lit", [9, 11], 7),
        *win_row("us_win_ribbon", [10, 12], 7),
        # Ground-floor robotics showcase bays + civic badge + glass terminal entry
        st("gl_win_shop_2x1", 1, 9),
        st("gl_win_shop_2x1", 5, 9),
        st("gl_sign_civic_2x1", 10, 8),
        st("gl_door_terminal_2x1", 10, 9),
        st("us_door_porch_1x1", 3, 9),
        # Grounded rooftop cooling tower, solar arrays, HVAC & satellite telemetry dish
        st("gl_prop_cooling_tower_2x2", 1, 1),
        st("gl_prop_solar_2x1", 4, 1),
        st("us_prop_hvac", 6, 1),
        st("gl_prop_sat_dish", 9, 0),
        st("us_prop_antenna", 12, 0),
    ]
    buildings.append({
        "id": "m037_02_us_campus_robotics_lab",
        "nameKo": "대학 과학·로보틱스 연구동",
        "nameEn": "Campus Science and Robotics Lab",
        "category": "civic",
        "style": "us",
        "interior": "university",
        "width": 14,
        "height": 10,
        "doorEvents": [
            {"x": 10, "y": 9, "w": 2, "h": 1, "label": "로보틱스 아트리움 정문"},
            {"x": 3, "y": 9, "w": 1, "h": 1, "label": "실험동 출입구"},
        ],
        "tags": ["대학교", "과학관", "로보틱스", "연구동", "공학관", "science", "robotics", "lab", "university", "campus"],
        "stamps": b2_stamps,
    })

    # 3. University central library (16x10)
    b3_stamps: list[dict[str, Any]] = [
        # Symmetrical Beaux-Arts reading wings (x=0..16, y=1..9, 2-row limestone deck y=1..2)
        deck_9("us_deck_conc", 0, 1, 16, 2),
        *wall_block("us_wall_artdeco", 0, 3, 16, 7, ground_floor=True),
        # Raised central neoclassical rotunda pavilion (x=5..11, y=0..9, 2-row concrete deck y=0..1)
        deck_9("gl_deck_conc", 5, 0, 6, 2),
        *wall_block("gl_wall_civic_white", 5, 2, 6, 8, ground_floor=True),
        # Grand tall arched reading-room windows on upper stories
        *win_row("us_win_arched", [1, 2, 3, 4, 11, 12, 13, 14], 4),
        *win_row("us_win_arched", [1, 2, 3, 4, 11, 12, 13, 14], 6),
        *win_row("us_win_sash_lit", [6, 7, 8, 9], 5),
        *win_row("us_win_arched", [6, 7, 8, 9], 7),
        # Ground-floor bay reading windows + pediment crest + monumental civic entry
        st("m037_sign_pediment_crest_2x1", 7, 3),
        st("gl_sign_civic_2x1", 7, 8),
        st("gl_door_civic_2x1", 7, 9),
        st("us_win_bay_2x1", 1, 8),
        st("us_win_bay_2x1", 13, 8),
        st("us_door_lobby_2x1", 2, 9),
        st("us_door_lobby_2x1", 12, 9),
        # Central reading rotunda dome + wing reading skylights on solid decks
        st("gl_prop_dome_2x2", 7, 0),
        st("us_prop_skylight_2x1", 1, 1),
        st("us_prop_skylight_2x1", 13, 1),
    ]
    buildings.append({
        "id": "m037_03_us_univ_library",
        "nameKo": "대학교 중앙도서관",
        "nameEn": "University Central Library",
        "category": "civic",
        "style": "us",
        "interior": "library",
        "width": 16,
        "height": 10,
        "doorEvents": [
            {"x": 7, "y": 9, "w": 2, "h": 1, "label": "중앙 열람실 정문"},
            {"x": 2, "y": 9, "w": 2, "h": 1, "label": "서편 자료실 입구"},
            {"x": 12, "y": 9, "w": 2, "h": 1, "label": "동편 자료실 입구"},
        ],
        "tags": ["도서관", "중앙도서관", "대학교", "열람실", "library", "university", "campus", "beaux-arts"],
        "stamps": b3_stamps,
    })

    # 4. Brick student dormitory (12x10)
    b4_stamps: list[dict[str, Any]] = [
        # 3-row brick-red collegiate sloped roof (y=0..2)
        *sloped_roof("us_roof_red", 0, 0, 12, 3),
        *wall_block("us_wall_brownstone", 0, 3, 12, 7, ground_floor=True),
        # 5 floors of warm collegiate dorm rooms with alternating lit sash windows
        *win_row("us_win_sash", [1, 3, 5, 8, 10], 4),
        *win_row("us_win_sash_lit", [2, 4, 7, 9], 4),
        *win_row("us_win_sash_lit", [1, 4, 7, 10], 5),
        *win_row("us_win_sash", [2, 3, 5, 8, 9], 5),
        *win_row("us_win_sash", [1, 2, 5, 8, 10], 6),
        *win_row("us_win_sash_lit", [3, 4, 7, 9], 6),
        *win_row("us_win_sash_lit", [1, 3, 7, 9], 7),
        *win_row("us_win_sash", [2, 4, 5, 8, 10], 7),
        # Ground-floor common room bay windows + collegiate green awning + stoop entrance
        st("us_win_bay_2x1", 1, 8),
        st("us_win_bay_2x1", 9, 8),
        st("us_awning_green_2x1", 5, 8),
        st("us_door_stoop_2x1", 5, 9),
        st("us_door_porch_1x1", 10, 9),
        *win_row("us_win_sash_lit", [1, 2, 8], 9),
        # Exterior fire escape ladder on wall + twin brick chimneys & roof skylight on slope row
        st("us_prop_fire_escape_1x2", 6, 4),
        st("us_prop_chimney", 2, 1),
        st("us_prop_chimney", 9, 1),
        st("us_prop_skylight_2x1", 5, 1),
    ]
    buildings.append({
        "id": "m037_04_us_brick_dormitory",
        "nameKo": "대학교 벽돌 기숙사",
        "nameEn": "Brick Student Dormitory",
        "category": "residential",
        "style": "us",
        "interior": "apartment",
        "width": 12,
        "height": 10,
        "doorEvents": [
            {"x": 5, "y": 9, "w": 2, "h": 1, "label": "기숙사 중앙 현관"},
            {"x": 10, "y": 9, "w": 1, "h": 1, "label": "동측 계단실 출입구"},
        ],
        "tags": ["기숙사", "벽돌", "대학교", "학생", "dormitory", "dorm", "residence-hall", "university", "campus"],
        "stamps": b4_stamps,
    })

    # 5. American suburban high school (16x8)
    b5_stamps: list[dict[str, Any]] = [
        # Long 2-story brick academic wings (x=0..16, y=1..7, 2-row tar parapet deck y=1..2)
        deck_9("us_deck_tar", 0, 1, 16, 2),
        *wall_block("us_wall_brownstone", 0, 3, 16, 5, ground_floor=True),
        # Raised central limestone administration & entrance pavilion (x=6..10, y=0..7, 2-row conc deck y=0..1)
        deck_9("us_deck_conc", 6, 0, 4, 2),
        *wall_block("us_wall_artdeco", 6, 2, 4, 6, ground_floor=True),
        # Long classroom ribbon & sash window rows across both wings
        *win_row("us_win_ribbon", [1, 2, 3, 4, 5, 10, 11, 12, 13, 14], 4),
        *win_row("us_win_sash_lit", [1, 3, 5, 10, 12, 14], 5),
        *win_row("us_win_sash", [2, 4, 11, 13], 5),
        *win_row("us_win_ribbon", [1, 2, 3, 4, 5, 10, 11, 12, 13, 14], 6),
        # Central school pediment crest + blue varsity awning + main & side entrances
        st("m037_sign_pediment_crest_2x1", 7, 2),
        st("us_win_sash_lit", 7, 4),
        st("us_win_sash_lit", 8, 4),
        st("us_awning_blue_2x1", 7, 6),
        st("us_door_lobby_2x1", 7, 7),
        st("us_door_porch_1x1", 1, 7),
        st("us_door_porch_1x1", 14, 7),
        st("us_win_shop_2x1", 3, 7),
        st("us_win_shop_2x1", 11, 7),
        # Rooftop solar array, HVACs & flagpole/antenna strictly on solid deck rows
        st("gl_prop_solar_2x1", 2, 1),
        st("us_prop_hvac", 11, 1),
        st("us_prop_hvac", 13, 1),
        st("us_prop_antenna", 7, 0),
    ]
    buildings.append({
        "id": "m037_05_us_suburban_high_school",
        "nameKo": "미국 교외 공립 고등학교",
        "nameEn": "American Suburban High School",
        "category": "civic",
        "style": "us",
        "interior": "school",
        "width": 16,
        "height": 8,
        "doorEvents": [
            {"x": 7, "y": 7, "w": 2, "h": 1, "label": "고등학교 정문"},
            {"x": 1, "y": 7, "w": 1, "h": 1, "label": "서편 교사 출입구"},
            {"x": 14, "y": 7, "w": 1, "h": 1, "label": "동편 교사 출입구"},
        ],
        "tags": ["고등학교", "학교", "교외", "공립학교", "high-school", "school", "suburban", "campus"],
        "stamps": b5_stamps,
    })

    # 6. School basketball gymnasium (12x8)
    b6_stamps: list[dict[str, Any]] = [
        # Wide 3-row steel sloped fieldhouse roof (y=0..2)
        *sloped_roof("gl_roof_steel", 0, 0, 12, 3),
        *wall_block("us_wall_brownstone", 0, 3, 12, 3, ground_floor=False),
        *wall_block("gl_wall_civic_white", 0, 6, 12, 2, ground_floor=True),
        # High clerestory court windows (y=4)
        st("gl_win_factory_2x1", 1, 4),
        st("gl_win_factory_2x1", 5, 4),
        st("gl_win_factory_2x1", 9, 4),
        # Varsity red canopy + civic banner + wide glass fieldhouse entrance
        st("gl_sign_civic_2x1", 5, 3),
        st("us_awning_red_2x1", 5, 6),
        st("gl_door_terminal_2x1", 5, 7),
        st("us_door_porch_1x1", 1, 7),
        st("us_win_shop_2x1", 9, 7),
        # Twin court skylights on solid slope row (y=1)
        st("us_prop_skylight_2x1", 2, 1),
        st("us_prop_skylight_2x1", 8, 1),
    ]
    buildings.append({
        "id": "m037_06_us_school_gymnasium",
        "nameKo": "학교 농구 체육관·필드하우스",
        "nameEn": "School Basketball Gymnasium",
        "category": "civic",
        "style": "us",
        "interior": "gym",
        "width": 12,
        "height": 8,
        "doorEvents": [
            {"x": 5, "y": 7, "w": 2, "h": 1, "label": "체육관 주 출입구"},
            {"x": 1, "y": 7, "w": 1, "h": 1, "label": "라커룸 출입구"},
        ],
        "tags": ["체육관", "농구장", "필드하우스", "학교", "gymnasium", "basketball", "fieldhouse", "school", "sports"],
        "stamps": b6_stamps,
    })

    # 7. Metropolitan general hospital with helipad (16x13)
    b7_stamps: list[dict[str, Any]] = [
        # Lower clinical & ER podium wings (x=0..16, y=5..12, 2-row concrete deck y=5..6)
        deck_9("us_deck_conc", 0, 5, 16, 2),
        *wall_block("gl_wall_civic_white", 0, 7, 16, 6, ground_floor=True),
        # Towering central 10-wide inpatient tower (x=3..13, y=0..12) with 3-row helipad roof (y=0..2)
        deck_9("gl_deck_conc", 3, 0, 10, 3),
        *wall_block("gl_wall_civic_white", 3, 3, 10, 10, ground_floor=True),
        # Sleek central vertical glass elevator & atrium spine (x=6..10, y=3..12)
        *wall_block("us_wall_glass", 6, 3, 4, 10, ground_floor=True),
        # Inpatient ward ribbon & lit room windows across upper tower (y=4..10)
        *win_row("us_win_ribbon", [4, 5, 10, 11], 4),
        *win_row("us_win_ribbon", [4, 5, 10, 11], 5),
        *win_row("gl_win_casement_lit", [4, 11], 6),
        *win_row("us_win_ribbon", [5, 10], 6),
        *win_row("us_win_ribbon", [4, 5, 10, 11], 7),
        *win_row("us_win_ribbon", [1, 2, 4, 5, 10, 11, 13, 14], 8),
        *win_row("gl_win_casement_lit", [1, 4, 11, 14], 9),
        *win_row("us_win_ribbon", [2, 5, 10, 13], 9),
        *win_row("us_win_ribbon", [1, 2, 4, 5, 10, 11, 13, 14], 10),
        # Central glass shaft highlights
        *win_row("gl_win_ribbon", [7, 8], 4),
        *win_row("gl_win_ribbon", [7, 8], 6),
        *win_row("gl_win_ribbon", [7, 8], 8),
        # Iconic ER & hospital signs + canopies + main & emergency ambulance doors
        st("m037_sign_hospital_er_2x1", 7, 10),
        st("gl_sign_hospital_1x1", 4, 11),
        st("gl_sign_hospital_1x1", 11, 11),
        st("us_awning_red_2x1", 1, 11),
        st("us_awning_blue_2x1", 7, 11),
        st("gl_door_terminal_2x1", 7, 12),
        st("us_door_lobby_2x1", 1, 12),
        st("us_door_lobby_2x1", 13, 12),
        st("gl_win_shop_2x1", 4, 12),
        st("gl_win_shop_2x1", 10, 12),
        # Grounded 3x3 rooftop helipad centered on 3-row tower deck + HVAC & cooling tower on side decks
        st("gl_prop_helipad_3x3", 6, 0),
        st("us_prop_hvac", 4, 1),
        st("us_prop_antenna", 11, 0),
        st("gl_prop_cooling_tower_2x2", 1, 5),
        st("us_prop_hvac", 14, 5),
    ]
    buildings.append({
        "id": "m037_07_us_metro_hospital",
        "nameKo": "헬기장 대도시 종합병원",
        "nameEn": "Metropolitan General Hospital with Helipad",
        "category": "civic",
        "style": "us",
        "interior": "hospital",
        "width": 16,
        "height": 13,
        "doorEvents": [
            {"x": 7, "y": 12, "w": 2, "h": 1, "label": "종합병원 로비 정문"},
            {"x": 1, "y": 12, "w": 2, "h": 1, "label": "응급실(ER) 입구"},
            {"x": 13, "y": 12, "w": 2, "h": 1, "label": "외래진료 동편 입구"},
        ],
        "tags": ["병원", "종합병원", "응급실", "헬기장", "메디컬", "hospital", "emergency", "helipad", "medical"],
        "stamps": b7_stamps,
    })

    # 8. Neighborhood urgent-care clinic (8x6)
    b8_stamps: list[dict[str, Any]] = [
        # Clean 2-row concrete parapet roof (y=0..1)
        deck_9("us_deck_conc", 0, 0, 8, 2),
        *wall_block("gl_wall_civic_white", 0, 2, 8, 4, ground_floor=True),
        # Bright upper examination windows + urgent care ER sign
        *win_row("us_win_ribbon", [1, 2, 5, 6], 3),
        st("m037_sign_hospital_er_2x1", 3, 2),
        st("gl_sign_hospital_1x1", 1, 4),
        # Blue clinic awning + walk-in glass door + waiting room display window
        st("us_awning_blue_2x1", 3, 4),
        st("us_door_lobby_2x1", 3, 5),
        st("us_win_shop_2x1", 5, 5),
        st("us_win_sash_lit", 1, 5),
        # Rooftop skylight & HVAC on solid 2-row deck
        st("us_prop_skylight_2x1", 2, 0),
        st("us_prop_hvac", 6, 0),
    ]
    buildings.append({
        "id": "m037_08_us_urgent_care",
        "nameKo": "동네 응급 클리닉",
        "nameEn": "Neighborhood Urgent-Care Clinic",
        "category": "commercial",
        "style": "us",
        "interior": "clinic",
        "width": 8,
        "height": 6,
        "doorEvents": [{"x": 3, "y": 5, "w": 2, "h": 1, "label": "응급 클리닉 정문"}],
        "tags": ["클리닉", "응급클리닉", "병원", "의원", "urgent-care", "clinic", "medical", "neighborhood"],
        "stamps": b8_stamps,
    })

    # 9. Dental & optometry building (6x7)
    b9_stamps: list[dict[str, Any]] = [
        # 2-row suburban asphalt shingle sloped roof (y=0..1)
        *sloped_roof("us_roof_shingle", 0, 0, 6, 2),
        *wall_block("us_wall_suburb_blue", 0, 2, 6, 3, ground_floor=False),
        *wall_block("us_wall_clapboard", 0, 5, 6, 2, ground_floor=True),
        # Upper consulting room sash windows & bay window
        *win_row("us_win_sash_lit", [1, 4], 3),
        st("us_win_bay_2x1", 2, 4),
        # Teal dental/optometry awning + medical cross badge + clean entry
        st("gl_sign_hospital_1x1", 4, 2),
        st("gl_awning_teal_2x1", 2, 5),
        st("us_door_lobby_2x1", 2, 6),
        st("us_win_sash_lit", 1, 6),
        st("us_win_sash", 4, 6),
        # Grounded chimney on roof
        st("us_prop_chimney", 1, 1),
    ]
    buildings.append({
        "id": "m037_09_us_dental_optometry",
        "nameKo": "치과·안과 메디컬 빌딩",
        "nameEn": "Dental and Optometry Building",
        "category": "commercial",
        "style": "us",
        "interior": "clinic",
        "width": 6,
        "height": 7,
        "doorEvents": [{"x": 2, "y": 6, "w": 2, "h": 1, "label": "치과·안과 현관"}],
        "tags": ["치과", "안과", "클리닉", "의원", "dental", "optometry", "clinic", "medical"],
        "stamps": b9_stamps,
    })

    # 10. New England white-steeple church (8x10)
    b10_stamps: list[dict[str, Any]] = [
        # White clapboard sanctuary nave with 3-row New England slate roof (y=2..4)
        *sloped_roof("us_roof_slate", 0, 2, 8, 3),
        *wall_block("us_wall_clapboard", 0, 5, 8, 5, ground_floor=True),
        # Front projecting central belfry tower shaft (x=2..6, y=0..9, 2-row solid conc deck y=0..1)
        deck_9("us_deck_conc", 2, 0, 4, 2),
        *wall_block("us_wall_clapboard", 2, 2, 4, 8, ground_floor=True),
        # Tall colonial arched sanctuary windows along nave & belfry
        *win_row("us_win_arched", [1, 6], 6),
        *win_row("us_win_arched", [1, 6], 8),
        st("us_win_arched", 3, 4),
        st("us_win_arched", 4, 4),
        st("us_win_sash_lit", 3, 6),
        st("us_win_sash_lit", 4, 6),
        # Classic pediment crest + colonial stoop sanctuary door
        st("m037_sign_pediment_crest_2x1", 3, 7),
        st("us_door_stoop_2x1", 3, 9),
        # Iconic New England white needle steeple solidly grounded on belfry deck (y=0..1)
        st("m037_prop_white_steeple_2x2", 3, 0),
    ]
    buildings.append({
        "id": "m037_10_us_new_england_church",
        "nameKo": "뉴잉글랜드 백색 첨탑 교회",
        "nameEn": "New England White-Steeple Church",
        "category": "civic",
        "style": "us",
        "interior": "church",
        "width": 8,
        "height": 10,
        "doorEvents": [{"x": 3, "y": 9, "w": 2, "h": 1, "label": "교회 본당 정문"}],
        "tags": ["교회", "첨탑", "뉴잉글랜드", "성당", "종교시설", "church", "steeple", "new-england", "chapel"],
        "stamps": b10_stamps,
    })

    # 11. Urban brick parish church (10x10)
    b11_stamps: list[dict[str, Any]] = [
        # Main brick sanctuary nave (x=3..10, y=2..9, 3-row red sloped roof y=2..4)
        *sloped_roof("us_roof_red", 3, 2, 7, 3),
        *wall_block("us_wall_brownstone", 3, 5, 7, 5, ground_floor=True),
        # Asymmetric left corner bell tower (x=0..4, y=0..9, 2-row solid tar parapet deck y=0..1)
        deck_9("us_deck_tar", 0, 0, 4, 2),
        *wall_block("us_wall_brownstone", 0, 2, 4, 8, ground_floor=True),
        # Gothic-revival arched stained-glass windows across bell tower & nave
        st("us_win_arched", 1, 3),
        st("us_win_arched", 2, 3),
        st("us_win_arched", 1, 5),
        st("us_win_arched", 2, 5),
        st("us_win_arched", 1, 7),
        st("us_win_arched", 2, 7),
        *win_row("us_win_arched", [4, 5, 6, 7, 8], 6),
        *win_row("us_win_sash_lit", [4, 8], 8),
        # Monumental church portal + bell-tower side entry
        st("m037_sign_pediment_crest_2x1", 5, 8),
        st("gl_door_civic_2x1", 5, 9),
        st("us_door_porch_1x1", 1, 9),
        # Belfry steeple grounded solidly on left corner bell-tower deck + nave chimney
        st("m037_prop_white_steeple_2x2", 1, 0),
        st("us_prop_chimney", 8, 3),
    ]
    buildings.append({
        "id": "m037_11_us_urban_parish_church",
        "nameKo": "도심 벽돌 교구 성당",
        "nameEn": "Urban Brick Parish Church",
        "category": "civic",
        "style": "us",
        "interior": "church",
        "width": 10,
        "height": 10,
        "doorEvents": [
            {"x": 5, "y": 9, "w": 2, "h": 1, "label": "성당 주 출입구"},
            {"x": 1, "y": 9, "w": 1, "h": 1, "label": "종탑 출입구"},
        ],
        "tags": ["성당", "교회", "적벽돌", "교구", "종교시설", "church", "parish", "brick", "urban"],
        "stamps": b11_stamps,
    })

    # 12. Natural history stone museum (16x10)
    b12_stamps: list[dict[str, Any]] = [
        # Grand neoclassical sandstone gallery wings (x=0..16, y=1..9, 2-row concrete deck y=1..2)
        deck_9("us_deck_conc", 0, 1, 16, 2),
        *wall_block("gl_wall_sandstone", 0, 3, 16, 7, ground_floor=True),
        # Monumental central rotunda & colonnade portico (x=4..12, y=0..9, 2-row sand deck y=0..1)
        deck_9("gl_deck_sand", 4, 0, 8, 2),
        *wall_block("us_wall_artdeco", 4, 2, 8, 8, ground_floor=True),
        # Classical museum gallery arched windows
        *win_row("gl_win_arched", [1, 2, 3, 12, 13, 14], 4),
        *win_row("gl_win_arched", [1, 2, 3, 12, 13, 14], 6),
        *win_row("us_win_arched", [5, 6, 9, 10], 5),
        *win_row("us_win_arched", [5, 6, 9, 10], 7),
        # Neoclassical pediment crest + civic museum banner + triple grand entrances
        st("m037_sign_pediment_crest_2x1", 7, 3),
        st("gl_sign_civic_2x1", 7, 8),
        st("gl_door_civic_2x1", 7, 9),
        st("us_door_lobby_2x1", 1, 9),
        st("us_door_lobby_2x1", 13, 9),
        st("us_win_sash_lit", 5, 9),
        st("us_win_sash_lit", 10, 9),
        # Central museum rotunda dome + twin exhibition hall skylights on solid decks
        st("gl_prop_dome_2x2", 7, 0),
        st("gl_prop_skylight_2x1", 1, 1),
        st("gl_prop_skylight_2x1", 13, 1),
    ]
    buildings.append({
        "id": "m037_12_us_natural_history_museum",
        "nameKo": "자연사 석조 박물관",
        "nameEn": "Natural History Stone Museum",
        "category": "civic",
        "style": "us",
        "interior": "museum",
        "width": 16,
        "height": 10,
        "doorEvents": [
            {"x": 7, "y": 9, "w": 2, "h": 1, "label": "박물관 중앙 로툰다 정문"},
            {"x": 1, "y": 9, "w": 2, "h": 1, "label": "서편 전시관 입구"},
            {"x": 13, "y": 9, "w": 2, "h": 1, "label": "동편 전시관 입구"},
        ],
        "tags": ["박물관", "자연사박물관", "석조", "전시관", "문화시설", "museum", "natural-history", "stone", "neoclassical"],
        "stamps": b12_stamps,
    })

    # 13. Modern art glass gallery (12x9)
    b13_stamps: list[dict[str, Any]] = [
        # Lower white minimalist sculpture pavilion (x=0..6, y=2..8, 2-row steel deck y=2..3)
        deck_9("gl_deck_steel", 0, 2, 6, 2),
        *wall_block("gl_wall_civic_white", 0, 4, 6, 5, ground_floor=True),
        # Tall cantilevered contemporary glass gallery cube (x=5..12, y=0..8, 2-row metal deck y=0..1)
        deck_9("us_deck_metal", 5, 0, 7, 2),
        *wall_block("us_wall_glass", 5, 2, 7, 7, ground_floor=True),
        # Minimalist gallery ribbon glazing & street-level exhibition display bays
        *win_row("gl_win_ribbon", [1, 2, 3], 5),
        *win_row("us_win_ribbon", [6, 7, 8, 9, 10], 3),
        *win_row("us_win_ribbon", [6, 7, 8, 9, 10], 5),
        st("gl_win_shop_2x1", 1, 7),
        st("gl_win_shop_2x1", 6, 7),
        st("gl_win_shop_2x1", 9, 7),
        # Modern gallery banner + expansive glass atrium entrance
        st("gl_sign_civic_2x1", 7, 2),
        st("gl_door_terminal_2x1", 7, 8),
        st("us_door_lobby_2x1", 2, 8),
        # Sculptural gallery skylights & solar roof array on solid decks
        st("gl_prop_skylight_2x1", 1, 2),
        st("us_prop_skylight_2x1", 6, 0),
        st("gl_prop_solar_2x1", 9, 0),
    ]
    buildings.append({
        "id": "m037_13_us_modern_art_gallery",
        "nameKo": "현대미술관 유리 갤러리",
        "nameEn": "Modern Art Glass Gallery",
        "category": "civic",
        "style": "us",
        "interior": "museum",
        "width": 12,
        "height": 9,
        "doorEvents": [
            {"x": 7, "y": 8, "w": 2, "h": 1, "label": "미술관 유리 아트리움 정문"},
            {"x": 2, "y": 8, "w": 2, "h": 1, "label": "조각관 출입구"},
        ],
        "tags": ["미술관", "현대미술관", "갤러리", "유리", "문화시설", "art-gallery", "modern-art", "museum", "glass"],
        "stamps": b13_stamps,
    })

    # 14. Historic Broadway / civic theater (10x10)
    b14_stamps: list[dict[str, Any]] = [
        # Main historic theater facade (x=0..10, y=1..9, 2-row NYC tar parapet deck y=1..2)
        deck_9("us_deck_tar", 0, 1, 10, 2),
        *wall_block("us_wall_artdeco", 0, 3, 10, 7, ground_floor=True),
        # Raised brick fly-tower stagehouse behind auditorium (x=1..6, y=0..2, 2-row concrete deck y=0..1)
        deck_9("us_deck_conc", 1, 0, 5, 2),
        *wall_block("us_wall_brownstone", 1, 2, 5, 1, ground_floor=False),
        # Upper mezzanine arched & lit foyer windows
        *win_row("us_win_arched", [1, 3, 6, 8], 4),
        *win_row("us_win_sash_lit", [2, 4, 5, 7], 4),
        *win_row("us_win_sash_lit", [1, 2, 7, 8], 6),
        *win_row("us_win_arched", [4, 5], 6),
        *win_row("us_win_sash_lit", [1, 8], 7),
        # Iconic glowing Broadway 3x1 marquee canopy directly above box-office lobby doors
        st("m037_sign_broadway_marquee_3x1", 3, 8),
        st("us_win_shop_2x1", 1, 9),
        st("us_door_lobby_2x1", 4, 9),
        st("us_win_shop_2x1", 7, 9),
        # Classic Manhattan wooden rooftop water tower + HVAC on solid decks
        st("us_prop_water_tower_2x2", 2, 0),
        st("us_prop_hvac", 7, 1),
    ]
    buildings.append({
        "id": "m037_14_us_broadway_theater",
        "nameKo": "브로드웨이 역사 극장",
        "nameEn": "Historic Broadway and Civic Theater",
        "category": "commercial",
        "style": "us",
        "interior": "theater",
        "width": 10,
        "height": 10,
        "doorEvents": [{"x": 4, "y": 9, "w": 2, "h": 1, "label": "극장 마키 정문"}],
        "tags": ["극장", "브로드웨이", "공연장", "뮤지컬", "마키", "theater", "broadway", "civic-theater", "marquee"],
        "stamps": b14_stamps,
    })

    # 15. Symphony concert hall (14x11)
    b15_stamps: list[dict[str, Any]] = [
        # Main grand travertine/limestone concert hall (x=0..14, y=2..10, 2-row concrete deck y=2..3)
        deck_9("us_deck_conc", 0, 2, 14, 2),
        *wall_block("us_wall_artdeco", 0, 4, 14, 7, ground_floor=True),
        # Raised central acoustic auditorium crown (x=3..11, y=0..3, 2-row concrete deck y=0..1)
        deck_9("gl_deck_conc", 3, 0, 8, 2),
        *wall_block("gl_wall_civic_white", 3, 2, 8, 2, ground_floor=False),
        # Sweeping double-height glass concert foyer in center (x=4..10, y=5..10)
        *wall_block("us_wall_glass", 4, 5, 6, 6, ground_floor=True),
        # Flanking arched gallery windows + illuminated glass foyer ribbons
        *win_row("us_win_arched", [1, 2, 11, 12], 5),
        *win_row("us_win_arched", [1, 2, 11, 12], 7),
        *win_row("us_win_ribbon", [5, 6, 7, 8], 6),
        *win_row("gl_win_casement_lit", [5, 8], 7),
        *win_row("us_win_ribbon", [5, 6, 7, 8], 8),
        # Neoclassical crest on upper crown + illuminated marquee directly above grand concert doors
        st("m037_sign_pediment_crest_2x1", 6, 3),
        st("m037_sign_broadway_marquee_3x1", 5, 9),
        st("gl_door_civic_2x1", 6, 10),
        st("us_door_lobby_2x1", 1, 10),
        st("us_door_lobby_2x1", 11, 10),
        # Acoustic rooftop penthouse + flanking skylights on solid decks
        st("us_prop_penthouse_2x2", 6, 0),
        st("us_prop_skylight_2x1", 1, 2),
        st("us_prop_skylight_2x1", 11, 2),
    ]
    buildings.append({
        "id": "m037_15_us_symphony_hall",
        "nameKo": "심포니 콘서트홀",
        "nameEn": "Symphony Concert Hall",
        "category": "civic",
        "style": "us",
        "interior": "theater",
        "width": 14,
        "height": 11,
        "doorEvents": [
            {"x": 6, "y": 10, "w": 2, "h": 1, "label": "콘서트홀 중앙 포이어"},
            {"x": 1, "y": 10, "w": 2, "h": 1, "label": "서편 박스오피스 출입구"},
            {"x": 11, "y": 10, "w": 2, "h": 1, "label": "동편 VIP 로비 출입구"},
        ],
        "tags": ["콘서트홀", "심포니", "오케스트라", "공연장", "문화시설", "symphony", "concert-hall", "performing-arts"],
        "stamps": b15_stamps,
    })

    # 16. Planetarium & science center (12x9)
    b16_stamps: list[dict[str, Any]] = [
        # Main modern science exhibition wings (x=0..12, y=2..8, 2-row steel deck y=2..3)
        deck_9("gl_deck_steel", 0, 2, 12, 2),
        *wall_block("gl_wall_civic_white", 0, 4, 4, 5, ground_floor=True),
        *wall_block("us_wall_glass", 4, 4, 4, 5, ground_floor=True),
        *wall_block("gl_wall_civic_white", 8, 4, 4, 5, ground_floor=True),
        # Raised central observatory drum pedestal (x=4..8, y=0..3, 2-row metal deck y=0..1)
        deck_9("us_deck_metal", 4, 0, 4, 2),
        *wall_block("gl_wall_civic_white", 4, 2, 4, 2, ground_floor=False),
        # Exhibition gallery ribbon & showcase windows
        *win_row("gl_win_ribbon", [1, 2, 9, 10], 5),
        *win_row("us_win_ribbon", [5, 6], 5),
        *win_row("gl_win_casement_lit", [1, 9], 6),
        *win_row("gl_win_ribbon", [2, 10], 6),
        st("gl_win_shop_2x1", 1, 8),
        st("gl_win_shop_2x1", 9, 8),
        st("gl_sign_civic_2x1", 5, 7),
        st("gl_door_terminal_2x1", 5, 8),
        # Bespoke brushed-silver planetarium dome solidly grounded on central raised deck + sat dish & solar
        st("m037_prop_planetarium_dome_2x2", 5, 0),
        st("gl_prop_solar_2x1", 1, 2),
        st("gl_prop_sat_dish", 9, 2),
    ]
    buildings.append({
        "id": "m037_16_us_planetarium_science",
        "nameKo": "천문대·과학관 플라네타리움",
        "nameEn": "Planetarium and Science Center",
        "category": "civic",
        "style": "us",
        "interior": "museum",
        "width": 12,
        "height": 9,
        "doorEvents": [{"x": 5, "y": 8, "w": 2, "h": 1, "label": "플라네타리움 로비"}],
        "tags": ["플라네타리움", "천문대", "과학관", "박물관", "planetarium", "observatory", "science-center", "museum"],
        "stamps": b16_stamps,
    })

    # 17. Law school collegiate hall (12x10)
    b17_stamps: list[dict[str, Any]] = [
        # Collegiate sandstone & slate-roofed moot court hall (y=1..9, 3-row slate roof y=1..3)
        *sloped_roof("us_roof_slate", 0, 1, 12, 3),
        *wall_block("gl_wall_sandstone", 0, 4, 12, 4, ground_floor=False),
        *wall_block("us_wall_brownstone", 0, 8, 12, 2, ground_floor=True),
        # Raised central collegiate clocktower projection (x=4..8, y=0..9, 2-row concrete deck y=0..1)
        deck_9("us_deck_conc", 4, 0, 4, 2),
        *wall_block("gl_wall_sandstone", 4, 2, 4, 8, ground_floor=True),
        # Tall arched law library & seminar windows
        *win_row("us_win_arched", [1, 2, 3, 8, 9, 10], 5),
        *win_row("us_win_sash_lit", [1, 3, 8, 10], 6),
        *win_row("us_win_sash", [2, 9], 6),
        *win_row("us_win_arched", [1, 2, 3, 8, 9, 10], 7),
        st("m037_sign_pediment_crest_2x1", 5, 3),
        st("us_win_arched", 5, 5),
        st("us_win_arched", 6, 5),
        st("us_win_sash_lit", 5, 7),
        st("us_win_sash_lit", 6, 7),
        # Monumental law school portal + side faculty entrance
        st("gl_door_civic_2x1", 5, 9),
        st("us_door_porch_1x1", 1, 9),
        *win_row("us_win_sash", [2, 3, 8, 9, 10], 9),
        # Collegiate copper-domed clocktower solidly grounded on central deck + slate roof chimneys
        st("m037_prop_ivy_clocktower_2x2", 5, 0),
        st("us_prop_chimney", 2, 2),
        st("us_prop_chimney", 9, 2),
    ]
    buildings.append({
        "id": "m037_17_us_law_school",
        "nameKo": "로스쿨 법학대학원관",
        "nameEn": "Law School Collegiate Hall",
        "category": "civic",
        "style": "us",
        "interior": "university",
        "width": 12,
        "height": 10,
        "doorEvents": [
            {"x": 5, "y": 9, "w": 2, "h": 1, "label": "로스쿨 정문"},
            {"x": 1, "y": 9, "w": 1, "h": 1, "label": "교수 연구동 출입구"},
        ],
        "tags": ["로스쿨", "법학대학원", "대학교", "아이비리그", "law-school", "university", "collegiate", "campus"],
        "stamps": b17_stamps,
    })

    # 18. Campus student union (12x8)
    b18_stamps: list[dict[str, Any]] = [
        # Warm 3-row shingle roof spanning full student union (y=0..2)
        *sloped_roof("us_roof_shingle", 0, 0, 12, 3),
        *wall_block("us_wall_brownstone", 0, 3, 12, 5, ground_floor=True),
        # Bright central double-height glass student commons atrium (x=4..8, y=3..7)
        *wall_block("us_wall_glass", 4, 3, 4, 5, ground_floor=True),
        # Inviting lounge bay windows & lit club-room sash windows
        st("us_win_bay_2x1", 1, 4),
        st("us_win_bay_2x1", 9, 4),
        *win_row("us_win_ribbon", [5, 6], 4),
        *win_row("us_win_sash_lit", [1, 2, 9, 10], 5),
        *win_row("us_win_ribbon", [5, 6], 5),
        # Red & green campus cafe/bookstore awnings + student union lobby & cafe entrances
        st("us_awning_red_2x1", 1, 6),
        st("us_awning_green_2x1", 9, 6),
        st("gl_sign_civic_2x1", 5, 6),
        st("us_door_lobby_2x1", 5, 7),
        st("us_door_stoop_2x1", 1, 7),
        st("us_win_shop_2x1", 9, 7),
        # Roof skylights & brick hearth chimney on solid slope row (y=1)
        st("us_prop_skylight_2x1", 5, 1),
        st("us_prop_chimney", 2, 1),
        st("us_prop_chimney", 9, 1),
    ]
    buildings.append({
        "id": "m037_18_us_student_union",
        "nameKo": "대학교 학생회관·스튜던트 유니온",
        "nameEn": "Campus Student Union",
        "category": "civic",
        "style": "us",
        "interior": "university",
        "width": 12,
        "height": 8,
        "doorEvents": [
            {"x": 5, "y": 7, "w": 2, "h": 1, "label": "학생회관 중앙 로비"},
            {"x": 1, "y": 7, "w": 2, "h": 1, "label": "캠퍼스 카페테리아 출입구"},
        ],
        "tags": ["학생회관", "대학교", "캠퍼스", "라운지", "student-union", "university", "campus", "commons"],
        "stamps": b18_stamps,
    })

    # 19. Community YMCA center (10x8)
    b19_stamps: list[dict[str, Any]] = [
        # Historic neighborhood brick & stone athletic community building (y=0..7, 2-row tar deck y=0..1)
        deck_9("us_deck_tar", 0, 0, 10, 2),
        *wall_block("us_wall_brownstone", 0, 2, 10, 4, ground_floor=False),
        *wall_block("gl_wall_civic_white", 0, 6, 10, 2, ground_floor=True),
        # Upper gymnasium daylight windows & community classroom sash windows
        st("gl_win_factory_2x1", 1, 3),
        st("gl_win_factory_2x1", 7, 3),
        *win_row("us_win_sash_lit", [4, 5], 4),
        *win_row("us_win_sash", [1, 2, 7, 8], 5),
        # Community crest + blue YMCA awning + main & pool-wing doors
        st("m037_sign_pediment_crest_2x1", 4, 2),
        st("us_awning_blue_2x1", 4, 6),
        st("us_door_lobby_2x1", 4, 7),
        st("us_door_porch_1x1", 1, 7),
        st("us_win_shop_2x1", 7, 7),
        # Grounded classic rooftop water tower + skylight + HVAC on solid 2-row deck
        st("us_prop_water_tower_2x2", 1, 0),
        st("us_prop_skylight_2x1", 4, 0),
        st("us_prop_hvac", 7, 0),
    ]
    buildings.append({
        "id": "m037_19_us_community_ymca",
        "nameKo": "지역 YMCA 커뮤니티 센터",
        "nameEn": "Community YMCA Center",
        "category": "civic",
        "style": "us",
        "interior": "gym",
        "width": 10,
        "height": 8,
        "doorEvents": [
            {"x": 4, "y": 7, "w": 2, "h": 1, "label": "YMCA 정문"},
            {"x": 1, "y": 7, "w": 1, "h": 1, "label": "수영장·체육관 출입구"},
        ],
        "tags": ["YMCA", "커뮤니티센터", "체육관", "지역회관", "ymca", "community-center", "gym", "recreation"],
        "stamps": b19_stamps,
    })

    # 20. Flagship university medical center (16x13)
    b20_stamps: list[dict[str, Any]] = [
        # Expansive clinical & trauma podium base (x=0..16, y=5..12, 2-row steel deck y=5..6)
        deck_9("gl_deck_steel", 0, 5, 16, 2),
        *wall_block("us_wall_artdeco", 0, 7, 16, 6, ground_floor=True),
        # Towering 12-wide flagship academic hospital block (x=2..14, y=0..12, 3-row concrete helipad deck y=0..2)
        deck_9("us_deck_conc", 2, 0, 12, 3),
        *wall_block("us_wall_artdeco", 2, 3, 12, 10, ground_floor=True),
        # Wide central gleaming glass clinical research curtain wall (x=5..11, y=3..12)
        *wall_block("us_wall_glass", 5, 3, 6, 10, ground_floor=True),
        # High-density clinical ward & research glazing across flanking stone towers + glass core
        *win_row("us_win_ribbon", [3, 4, 11, 12], 4),
        *win_row("us_win_ribbon", [6, 7, 8, 9], 4),
        *win_row("gl_win_casement_lit", [3, 12], 5),
        *win_row("us_win_ribbon", [4, 6, 7, 8, 9, 11], 5),
        *win_row("us_win_ribbon", [3, 4, 6, 7, 8, 9, 11, 12], 6),
        *win_row("us_win_ribbon", [3, 4, 6, 7, 8, 9, 11, 12], 7),
        *win_row("us_win_ribbon", [1, 3, 4, 6, 7, 8, 9, 11, 12, 14], 8),
        *win_row("gl_win_casement_lit", [1, 4, 11, 14], 9),
        *win_row("us_win_ribbon", [3, 6, 7, 8, 9, 12], 9),
        *win_row("us_win_ribbon", [3, 4, 11, 14], 10),
        # Flagship University Medical signage + ER trauma bay + outpatient & ambulance entrances
        st("m037_sign_hospital_er_2x1", 1, 10),
        st("m037_sign_hospital_er_2x1", 7, 10),
        st("gl_sign_civic_2x1", 12, 10),
        st("gl_sign_hospital_1x1", 5, 11),
        st("gl_sign_hospital_1x1", 10, 11),
        st("gl_awning_red_2x1", 1, 11),
        st("gl_awning_teal_2x1", 7, 11),
        st("gl_door_loading_2x1", 1, 12),
        st("gl_door_terminal_2x1", 7, 12),
        st("us_door_lobby_2x1", 13, 12),
        st("gl_win_shop_2x1", 4, 12),
        st("gl_win_shop_2x1", 10, 12),
        # Grounded rooftop 3x3 helipad + elevator penthouse + twin cooling tower on 3-row tower deck
        st("us_prop_penthouse_2x2", 3, 0),
        st("gl_prop_helipad_3x3", 6, 0),
        st("gl_prop_cooling_tower_2x2", 11, 0),
        st("us_prop_hvac", 1, 5),
        st("us_prop_antenna", 14, 5),
    ]
    buildings.append({
        "id": "m037_20_us_univ_medical_center",
        "nameKo": "플래그십 대학병원 메디컬센터",
        "nameEn": "Flagship University Medical Center",
        "category": "civic",
        "style": "us",
        "interior": "hospital",
        "width": 16,
        "height": 13,
        "doorEvents": [
            {"x": 7, "y": 12, "w": 2, "h": 1, "label": "대학병원 메인 아트리움"},
            {"x": 1, "y": 12, "w": 2, "h": 1, "label": "권역응급의료센터 구급차 베이"},
            {"x": 13, "y": 12, "w": 2, "h": 1, "label": "의과대학 연구동 로비"},
        ],
        "tags": ["대학병원", "메디컬센터", "응급실", "헬기장", "의과대학", "medical-center", "university-hospital", "hospital", "helipad"],
        "stamps": b20_stamps,
    })

    return buildings


def main() -> None:
    bespoke_ids = build_bespoke_parts()
    print(f"[{PACK_ID}] generated {len(bespoke_ids)} bespoke parts: {', '.join(bespoke_ids)}")
    buildings = build_buildings()
    build_modern_pack(PACK_ID, PACK_CODE, REGION, PACK_TITLE, buildings)


if __name__ == "__main__":
    main()
