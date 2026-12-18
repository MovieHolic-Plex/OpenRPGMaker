"""Global Modern 2,000 Pack `m019_kr_campus_hospital` (Korea Schools, Universities, Hospitals & Religious Facilities — 20 Buildings).

Generates:
  - 6 bespoke verified 16px modular parts (`m019_*`) into:
      tiledata/modern-city/global2000/packs/m019_kr_campus_hospital/parts/
  - 20 distinct Korean campus, medical, religious & civic buildings into:
      tiledata/modern-city/global2000/packs/m019_kr_campus_hospital/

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

PACK_ID = "m019_kr_campus_hospital"
PACK_CODE = "m019"
REGION = "kr"
PACK_TITLE = "한국 학교·대학·병원·종교시설 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# 6 Bespoke Modular Parts (`m019_*`)
# ---------------------------------------------------------------------------

def make_m019_prop_steeple_cross_2x2() -> Image.Image:
    """32x32 Korean church belfry steeple topped with iconic glowing red neon cross."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    # 1. Grounded brick + concrete square belltower cupola base (y=19..31)
    _fill(im, 4, 29, 28, 32, rc("ink", 1))
    _fill(im, 5, 29, 27, 31, rc("concrete", 3))
    _fill(im, 5, 28, 27, 29, rc("coolwhite", 5))  # concrete plinth lip
    _fill(im, 6, 19, 26, 29, rc("brick", 0))
    _fill(im, 7, 20, 25, 28, rc("brick", 3))
    _fill(im, 7, 20, 10, 28, rc("brick", 4))  # top-left sunlit face
    _fill(im, 22, 20, 25, 28, rc("brick", 2))  # right shadow face
    # Arched belfry louver slits (2 narrow bays)
    for lx in (10, 18):
        _fill(im, lx, 22, lx + 4, 27, rc("steel", 0))
        _fill(im, lx + 1, 21, lx + 3, 22, rc("steel", 0))
        _fill(im, lx + 1, 22, lx + 3, 26, rc("steel", 2))
        _fill(im, lx + 1, 23, lx + 3, 24, rc("steel", 1))
        _fill(im, lx + 1, 25, lx + 3, 26, rc("steel", 1))

    # 2. Stepped pitched copper/steel spire cap (y=14..20)
    _fill(im, 5, 19, 27, 20, rc("coolwhite", 5))
    _fill(im, 5, 18, 27, 19, rc("steel", 0))
    _fill(im, 7, 16, 25, 18, rc("steel", 2))
    _fill(im, 7, 16, 16, 18, rc("steel", 4))
    _fill(im, 10, 14, 22, 16, rc("steel", 3))
    _fill(im, 10, 14, 16, 16, rc("coolwhite", 4))
    _fill(im, 13, 12, 19, 14, rc("coolwhite", 5))

    # 3. Tall luminous Korean church red-neon steel cross (y=1..14)
    # Dark steel housing outline
    _fill(im, 14, 1, 18, 14, rc("red", 0))
    _fill(im, 9, 4, 23, 8, rc("red", 0))
    # Bright crimson neon glow interior + warm gold/white core
    _fill(im, 15, 2, 17, 13, rc("red", 4))
    _fill(im, 10, 5, 22, 7, rc("red", 4))
    _fill(im, 15, 2, 16, 12, rc("red", 5))
    _fill(im, 10, 5, 21, 6, rc("red", 5))
    # Warm golden-white neon core intersection
    _fill(im, 15, 5, 17, 7, rc("yellow", 5))
    _set(im, 15, 3, rc("yellow", 4))
    _set(im, 11, 5, rc("yellow", 4))
    _set(im, 20, 5, rc("yellow", 4))
    return im


def make_m019_sign_hospital_er_2x1() -> Image.Image:
    """32x16 Korean general hospital & ER signboard (`응급의료센터·종합병원 간판`)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    # Sleek brushed steel & navy light-box surround
    _fill(im, 1, 2, 31, 15, rc("steel", 0))
    _fill(im, 2, 3, 30, 13, rc("white", 6))
    _fill(im, 2, 13, 30, 14, rc("coolwhite", 3))  # 3/4 underside bevel
    # Left white medical emblem box with crisp red cross (x=3..11)
    _fill(im, 6, 4, 8, 12, rc("red", 3))
    _fill(im, 3, 7, 11, 9, rc("red", 3))
    _fill(im, 6, 4, 7, 11, rc("red", 5))
    _fill(im, 3, 7, 7, 8, rc("red", 5))
    # Right deep medical-navy panel with bright red ER top stripe & crisp Hangul-rhythm glyphs
    _fill(im, 12, 3, 29, 12, rc("navy", 2))
    _fill(im, 12, 3, 29, 5, rc("red", 3))
    _fill(im, 12, 3, 29, 4, rc("red", 5))
    # Crisp white lettering blocks ("종합병원 / 응급")
    for lx in (13, 17, 21, 25):
        _fill(im, lx, 6, lx + 3, 9, rc("white", 6))
        _set(im, lx + 1, 7, rc("navy", 2))
    _fill(im, 13, 10, 27, 11, rc("coolwhite", 4))
    return im


def make_m019_sign_school_clock_2x1() -> Image.Image:
    """32x16 classic Korean school pediment clock & crest (`학교 시계·교표`)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    # Stepped architectural coolwhite stone pediment plaque (x=2..30, y=3..14)
    _fill(im, 2, 4, 30, 14, rc("steel", 1))
    _fill(im, 3, 5, 29, 13, rc("coolwhite", 4))
    _fill(im, 3, 5, 29, 6, rc("white", 6))
    _fill(im, 3, 12, 29, 13, rc("coolwhite", 2))
    # Deep navy academic wing ribbons flanking the clock
    _fill(im, 4, 7, 10, 11, rc("navy", 2))
    _fill(im, 22, 7, 28, 11, rc("navy", 2))
    _fill(im, 5, 8, 9, 9, rc("yellow", 4))
    _fill(im, 23, 8, 27, 9, rc("yellow", 4))
    _fill(im, 5, 10, 8, 11, rc("coolwhite", 5))
    _fill(im, 24, 10, 27, 11, rc("coolwhite", 5))

    # Central raised round analog school clock (x=10..22, y=1..14)
    _fill(im, 12, 1, 20, 14, rc("steel", 0))
    _fill(im, 11, 2, 21, 13, rc("steel", 0))
    _fill(im, 10, 4, 22, 11, rc("steel", 0))
    # Brass gold bezel ring
    _fill(im, 12, 2, 20, 13, rc("yellow", 3))
    _fill(im, 11, 3, 21, 12, rc("yellow", 3))
    _fill(im, 12, 2, 18, 4, rc("yellow", 5))
    # Crisp white clock dial face
    _fill(im, 13, 3, 19, 12, rc("white", 6))
    _fill(im, 12, 4, 20, 11, rc("white", 6))
    # Hour ticks (12, 3, 6, 9)
    _set(im, 16, 4, rc("navy", 1))
    _set(im, 19, 7, rc("navy", 1))
    _set(im, 16, 10, rc("navy", 1))
    _set(im, 13, 7, rc("navy", 1))
    # Clock hands at 10:10
    _set(im, 15, 7, rc("navy", 0))
    _set(im, 14, 6, rc("navy", 0))
    _set(im, 16, 7, rc("red", 3))
    _set(im, 17, 6, rc("navy", 0))
    _set(im, 18, 5, rc("navy", 0))
    return im


def make_m019_prop_temple_pagoda_cap_2x2() -> Image.Image:
    """32x32 Korean Buddhist temple ornate dancheong roof cupola & golden lotus finial."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    # 1. Grounded dark giwa ridge saddle base (y=22..31)
    _fill(im, 2, 29, 30, 32, rc("kuro", 0))
    _fill(im, 3, 25, 29, 30, rc("ibushi", 2))
    _fill(im, 4, 24, 28, 26, rc("coolwhite", 4))  # white lime ridge trim (양성 바름)
    for gx in range(5, 28, 3):
        _fill(im, gx, 26, gx + 1, 30, rc("ibushi", 4))
        _fill(im, gx + 1, 26, gx + 2, 30, rc("ibushi", 1))

    # 2. Dancheong painted clerestory lantern pavilion (y=14..24)
    _fill(im, 7, 15, 25, 25, rc("darkwood", 0))
    _fill(im, 8, 16, 24, 24, rc("aka", 3))       # vermilion dancheong body
    _fill(im, 8, 16, 24, 18, rc("teal", 3))      # teal-green dancheong bracket frieze
    for dx in range(9, 23, 3):
        _set(im, dx, 16, rc("yellow", 4))
        _set(im, dx + 1, 17, rc("midori", 4))
    # Lattice lantern openings with warm glow
    for wx in (10, 15, 20):
        _fill(im, wx, 19, wx + 3, 23, rc("darkwood", 0))
        _fill(im, wx + 1, 20, wx + 2, 22, rc("yellow", 4))

    # 3. Sweeping upturned mini giwa roof (y=6..16)
    _fill(im, 3, 13, 29, 16, rc("kuro", 0))
    _fill(im, 4, 12, 28, 15, rc("ibushi", 2))
    # Upturned dragon-horn corner eaves (추녀)
    _fill(im, 2, 11, 5, 14, rc("kuro", 0))
    _fill(im, 3, 12, 5, 13, rc("ibushi", 4))
    _fill(im, 27, 11, 30, 14, rc("kuro", 0))
    _fill(im, 27, 12, 29, 13, rc("ibushi", 4))
    # Upper tiered roof slope + white lime crest
    _fill(im, 6, 9, 26, 13, rc("ibushi", 3))
    _fill(im, 9, 7, 23, 10, rc("ibushi", 2))
    _fill(im, 10, 6, 22, 8, rc("coolwhite", 5))
    for rx in range(7, 25, 3):
        _fill(im, rx, 9, rx + 1, 14, rc("ibushi", 4))

    # 4. Golden lotus finial spire (보주, y=1..6)
    _fill(im, 14, 4, 18, 7, rc("yellow", 2))
    _fill(im, 15, 2, 17, 6, rc("yellow", 4))
    _set(im, 15, 1, rc("yellow", 5))
    _set(im, 16, 1, rc("yellow", 5))
    _set(im, 15, 3, rc("white", 6))
    return im


def make_m019_sign_hanuiwon_2x1() -> Image.Image:
    """32x16 Korean traditional medicine clinic wooden signboard (`한의원 간판`)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    # Carved darkwood border plaque with warm cream/kinari recessed board
    _fill(im, 1, 2, 31, 15, rc("darkwood", 0))
    _fill(im, 2, 3, 30, 14, rc("wood", 3))
    _fill(im, 3, 4, 29, 12, rc("cream", 5))
    _fill(im, 3, 12, 29, 13, rc("kinari", 3))
    # Left herbal-medicine green circle & golden-red taegeuk/leaf emblem (x=4..10)
    _fill(im, 5, 5, 10, 11, rc("midori", 2))
    _fill(im, 4, 6, 11, 10, rc("midori", 2))
    _fill(im, 5, 6, 9, 9, rc("midori", 4))
    _set(im, 6, 6, rc("red", 4))
    _set(im, 7, 7, rc("yellow", 5))
    _set(im, 8, 8, rc("midori", 5))
    # Right ink-calligraphy Korean Hangul blocks ("한 의 원")
    for gx in (13, 18, 23):
        _fill(im, gx, 5, gx + 4, 11, rc("darkwood", 1))
        _fill(im, gx + 1, 6, gx + 3, 8, rc("cream", 5))
        _set(im, gx + 1, 9, rc("cream", 5))
        _set(im, gx + 2, 9, rc("darkwood", 1))
    # Subtle red seal stamp on far right
    _fill(im, 27, 9, 29, 11, rc("red", 3))
    return im


def make_m019_prop_science_dome_2x2() -> Image.Image:
    """32x32 futuristic metallic observatory / planetarium dome (`천문대·과학관 돔`)."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    # 1. Grounded cylindrical concrete + dark-steel drum base (y=20..31)
    _fill(im, 2, 29, 30, 32, rc("steel", 0))
    _fill(im, 3, 21, 29, 30, rc("steel", 1))
    _fill(im, 4, 22, 28, 29, rc("coolwhite", 4))
    _fill(im, 4, 22, 12, 29, rc("white", 6))
    _fill(im, 22, 22, 28, 29, rc("coolwhite", 2))
    # Blue LED indicator band around drum
    _fill(im, 4, 25, 28, 26, rc("blue", 4))
    _fill(im, 5, 25, 13, 26, rc("glass", 5))

    # 2. Hemispherical brushed-aluminum observatory dome (y=3..22)
    rows_span = [
        (3, 12, 20), (4, 10, 22), (5, 8, 24), (6, 7, 25), (7, 6, 26),
        (8, 5, 27), (9, 4, 28), (10, 4, 28), (11, 3, 29), (12, 3, 29),
        (13, 3, 29), (14, 3, 29), (15, 2, 30), (16, 2, 30), (17, 2, 30),
        (18, 2, 30), (19, 2, 30), (20, 2, 30), (21, 2, 30),
    ]
    for y, x0, x1 in rows_span:
        _fill(im, x0, y, x1, y + 1, rc("steel", 0))
        if x1 - x0 > 2:
            _fill(im, x0 + 1, y, x1 - 1, y + 1, rc("coolwhite", 4))
            # Top-left bright specular crescent
            mid_l = x0 + max(2, (x1 - x0) // 3)
            _fill(im, x0 + 1, y, mid_l, y + 1, rc("white", 6))
            # Right shadow curve
            mid_r = x1 - max(2, (x1 - x0) // 4)
            _fill(im, mid_r, y, x1 - 1, y + 1, rc("steel", 3))
    # Top rim outline
    _fill(im, 12, 2, 20, 3, rc("steel", 0))
    # Observatory telescope shutter slit (vertical dark-blue metallic track)
    _fill(im, 14, 3, 18, 21, rc("steel", 1))
    _fill(im, 15, 4, 17, 20, rc("navy", 2))
    _fill(im, 15, 5, 16, 12, rc("glass", 4))
    # Ribbed seam lines on dome
    for sy in (9, 15):
        _fill(im, 4, sy, 14, sy + 1, rc("coolwhite", 2))
        _fill(im, 18, sy, 28, sy + 1, rc("steel", 2))
    return im


def build_bespoke_parts() -> list[str]:
    """Generate and save all 6 bespoke m019_* parts with strict validation."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    specs = [
        ("m019_prop_steeple_cross_2x2", make_m019_prop_steeple_cross_2x2()),
        ("m019_sign_hospital_er_2x1", make_m019_sign_hospital_er_2x1()),
        ("m019_sign_school_clock_2x1", make_m019_sign_school_clock_2x1()),
        ("m019_prop_temple_pagoda_cap_2x2", make_m019_prop_temple_pagoda_cap_2x2()),
        ("m019_sign_hanuiwon_2x1", make_m019_sign_hanuiwon_2x1()),
        ("m019_prop_science_dome_2x2", make_m019_prop_science_dome_2x2()),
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
    # Top ridge row
    ops.append({
        "macro": "wall_span",
        "x": x,
        "y": y,
        "w": w,
        "left": f"{prefix}_ridge_l",
        "mids": [f"{prefix}_ridge_m"],
        "right": f"{prefix}_ridge_r",
    })
    # Middle slope rows (h - 2 rows)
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
    # Bottom eave row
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
# 20 Distinct Korean Campus, Hospital, Religious & Civic Buildings
# ---------------------------------------------------------------------------

def build_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Red-brick Korean elementary school main hall (14x8)
    b1_stamps: list[dict[str, Any]] = [
        # Side wings (y=1..7) with 2-row green urethane roof (y=1..2)
        deck_9("kr_deck_green", 0, 1, 14, 2),
        *wall_block("kr_wall_brick", 0, 3, 14, 5, ground_floor=True),
        # Raised central entrance/clock pavilion (x=5..9, y=0..7) with 2-row concrete roof (y=0..1)
        deck_9("kr_deck_conc", 5, 0, 4, 2),
        *wall_block("kr_wall_brick", 5, 2, 4, 6, ground_floor=True),
        # Classroom windows across 3F/2F/1F
        *win_row("kr_win_ribbon", [1, 2, 3, 4, 9, 10, 11, 12], 4),
        *win_row("kr_win_casement_lit", [1, 3, 10, 12], 5),
        *win_row("kr_win_casement", [2, 4, 9, 11], 5),
        *win_row("kr_win_ribbon", [1, 2, 3, 4, 9, 10, 11, 12], 6),
        *win_row("kr_win_casement", [3, 4, 9, 10, 11, 12], 7),
        # Central pavilion clock pediment + windows + monumental school entrance
        st("m019_sign_school_clock_2x1", 6, 2),
        st("kr_win_casement_lit", 6, 4),
        st("kr_win_casement_lit", 7, 4),
        st("gl_sign_civic_2x1", 6, 6),
        st("gl_door_civic_2x1", 6, 7),
        st("kr_door_apt_2x1", 1, 7),
        # Grounded rooftop props strictly on solid deck cells
        st("kr_prop_solar_2x1", 1, 1),
        st("kr_prop_tank_steel", 10, 1),
        st("kr_prop_hvac", 12, 1),
    ]
    buildings.append({
        "id": "m019_01_kr_elem_school",
        "nameKo": "한국 적벽돌 초등학교 본관",
        "nameEn": "Korean Red-Brick Elementary School Main Hall",
        "category": "civic",
        "style": "kr",
        "interior": "school",
        "width": 14,
        "height": 8,
        "doorEvents": [
            {"x": 6, "y": 7, "w": 2, "h": 1, "label": "중앙 현관"},
            {"x": 1, "y": 7, "w": 2, "h": 1, "label": "서편 현관"},
        ],
        "tags": ["학교", "초등학교", "교사동", "적벽돌", "school", "elementary", "campus", "clock"],
        "stamps": b1_stamps,
    })

    # 2. Middle/high school concrete wing (14x9)
    b2_stamps: list[dict[str, Any]] = [
        # 3-row green urethane roof (y=0..2)
        deck_9("kr_deck_green", 0, 0, 14, 3),
        *wall_block("kr_wall_apt", 0, 3, 14, 6, ground_floor=True),
        # 4 floors of bright ribbon/casement classroom windows (y=4..7)
        *win_row("kr_win_ribbon", [1, 2, 3, 4, 5, 8, 9, 10, 11, 12], 4),
        *win_row("kr_win_ribbon", [1, 2, 3, 4, 5, 8, 9, 10, 11, 12], 5),
        *win_row("kr_win_casement_lit", [1, 3, 5, 8, 10, 12], 6),
        *win_row("kr_win_casement", [2, 4, 9, 11], 6),
        *win_row("kr_win_ribbon", [1, 2, 3, 4, 5, 8, 9, 10, 11, 12], 7),
        # Central stairwell vertical windows + school clock on top fascia
        st("m019_sign_school_clock_2x1", 6, 3),
        st("kr_win_casement_lit", 6, 5),
        st("kr_win_casement_lit", 7, 5),
        st("gl_sign_civic_2x1", 6, 7),
        # Ground floor lobby windows + main & side entrances
        st("kr_win_shop_2x1", 2, 8),
        st("kr_win_shop_2x1", 9, 8),
        st("kr_door_sangga_2x1", 6, 8),
        st("kr_door_villa_1x1", 12, 8),
        # Rooftop stairwell penthouse + water tank + solar + HVAC on solid 3-row deck
        st("gl_prop_penthouse_2x2", 6, 0),
        st("kr_prop_tank_steel", 2, 1),
        st("kr_prop_hvac", 4, 1),
        st("kr_prop_solar_2x1", 10, 1),
    ]
    buildings.append({
        "id": "m019_02_kr_high_school",
        "nameKo": "한국 중·고등학교 콘크리트 교사동",
        "nameEn": "Korean Middle and High School Concrete Wing",
        "category": "civic",
        "style": "kr",
        "interior": "school",
        "width": 14,
        "height": 9,
        "doorEvents": [
            {"x": 6, "y": 8, "w": 2, "h": 1, "label": "중앙 현관"},
            {"x": 12, "y": 8, "w": 1, "h": 1, "label": "동편 출입구"},
        ],
        "tags": ["학교", "중학교", "고등학교", "교사동", "school", "high-school", "campus"],
        "stamps": b2_stamps,
    })

    # 3. School gymnasium & auditorium (12x8)
    b3_stamps: list[dict[str, Any]] = [
        # 3-row corrugated green metal sloped roof (y=0..2)
        *sloped_roof("kr_roof_metal_green", 0, 0, 12, 3),
        *wall_block("kr_wall_brick", 0, 3, 12, 3, ground_floor=False),
        *wall_block("kr_wall_sangga", 0, 6, 12, 2, ground_floor=True),
        # High clerestory wide gym windows (y=4)
        st("gl_win_factory_2x1", 1, 4),
        st("gl_win_factory_2x1", 5, 4),
        st("gl_win_factory_2x1", 9, 4),
        # Civic banner + awning + wide glass atrium gym entrance
        st("gl_sign_civic_2x1", 5, 3),
        st("gl_awning_blue_2x1", 5, 6),
        st("gl_door_terminal_2x1", 5, 7),
        st("kr_win_casement_lit", 2, 7),
        st("kr_win_casement_lit", 9, 7),
        # Rooftop skylights on solid slope row (y=1)
        st("gl_prop_skylight_2x1", 2, 1),
        st("gl_prop_skylight_2x1", 8, 1),
    ]
    buildings.append({
        "id": "m019_03_kr_school_gym",
        "nameKo": "학교 체육관·강당",
        "nameEn": "School Gymnasium and Auditorium",
        "category": "civic",
        "style": "kr",
        "interior": "gym",
        "width": 12,
        "height": 8,
        "doorEvents": [{"x": 5, "y": 7, "w": 2, "h": 1, "label": "체육관 정문"}],
        "tags": ["체육관", "강당", "학교", "gymnasium", "auditorium", "school", "campus"],
        "stamps": b3_stamps,
    })

    # 4. University engineering lab building (14x10)
    b4_stamps: list[dict[str, Any]] = [
        # Outer lab wings (y=1..9) with 2-row concrete parapet roof
        deck_9("kr_deck_conc", 0, 1, 14, 2),
        *wall_block("gl_wall_industrial", 0, 3, 14, 7, ground_floor=True),
        # Raised central glass research atrium core (x=5..9, y=0..9) with 2-row steel roof
        deck_9("gl_deck_steel", 5, 0, 4, 2),
        *wall_block("kr_wall_glass", 5, 2, 4, 8, ground_floor=True),
        # Lab wing ribbon windows (y=4..7)
        *win_row("gl_win_ribbon", [1, 2, 3, 10, 11, 12], 4),
        *win_row("gl_win_ribbon", [1, 2, 3, 10, 11, 12], 5),
        *win_row("kr_win_casement_lit", [1, 3, 10, 12], 6),
        *win_row("gl_win_ribbon", [1, 2, 3, 10, 11, 12], 7),
        # Central atrium glazing highlights
        *win_row("kr_win_ribbon", [6, 7], 3),
        *win_row("kr_win_ribbon", [6, 7], 5),
        *win_row("kr_win_ribbon", [6, 7], 7),
        # Ground floor wide laboratory windows + grand glass entry
        st("gl_win_factory_2x1", 1, 9),
        st("gl_win_factory_2x1", 11, 9),
        st("gl_sign_civic_2x1", 6, 8),
        st("gl_door_terminal_2x1", 6, 9),
        # Rooftop cooling tower + solar + sat dish + HVAC strictly on solid roof cells
        st("gl_prop_cooling_tower_2x2", 1, 1),
        st("kr_prop_solar_2x1", 10, 1),
        st("kr_prop_hvac", 12, 1),
        st("gl_prop_sat_dish", 6, 0),
    ]
    buildings.append({
        "id": "m019_04_kr_univ_eng_lab",
        "nameKo": "대학교 공학관·연구동",
        "nameEn": "University Engineering Lab Building",
        "category": "civic",
        "style": "kr",
        "interior": "university",
        "width": 14,
        "height": 10,
        "doorEvents": [{"x": 6, "y": 9, "w": 2, "h": 1, "label": "공학관 로비"}],
        "tags": ["대학교", "공학관", "연구동", "캠퍼스", "university", "engineering", "lab", "campus"],
        "stamps": b4_stamps,
    })

    # 5. University stone humanities hall (14x9)
    b5_stamps: list[dict[str, Any]] = [
        # Side wings with 3-row steel slate-toned pitched roof (y=1..3)
        *sloped_roof("gl_roof_steel", 0, 1, 14, 3),
        *wall_block("gl_wall_sandstone", 0, 4, 14, 5, ground_floor=True),
        # Stepped central collegiate stone clocktower (x=5..9, y=0..8) with 2-row sandstone deck
        deck_9("gl_deck_sand", 5, 0, 4, 2),
        *wall_block("gl_wall_sandstone", 5, 2, 4, 7, ground_floor=True),
        # Classical arched windows across wings & tower
        *win_row("gl_win_arched", [1, 2, 3, 10, 11, 12], 5),
        *win_row("gl_win_arched", [1, 2, 3, 10, 11, 12], 7),
        st("m019_sign_school_clock_2x1", 6, 3),
        st("gl_win_arched", 6, 5),
        st("gl_win_arched", 7, 5),
        st("gl_sign_civic_2x1", 6, 7),
        st("gl_door_civic_2x1", 6, 8),
        # Grounded stone cupola dome atop solid central tower deck (y=0..1)
        st("gl_prop_dome_2x2", 6, 0),
    ]
    buildings.append({
        "id": "m019_05_kr_univ_humanities",
        "nameKo": "대학교 석조 인문관 본관",
        "nameEn": "University Stone Humanities Hall",
        "category": "civic",
        "style": "kr",
        "interior": "university",
        "width": 14,
        "height": 9,
        "doorEvents": [{"x": 6, "y": 8, "w": 2, "h": 1, "label": "인문관 정문"}],
        "tags": ["대학교", "인문관", "석조건물", "본관", "university", "humanities", "stone", "campus"],
        "stamps": b5_stamps,
    })

    # 6. University central library (14x10)
    b6_stamps: list[dict[str, Any]] = [
        # Expansive 3-row concrete library terrace deck (y=0..2)
        deck_9("kr_deck_conc", 0, 0, 14, 3),
        *wall_block("gl_wall_civic_white", 0, 3, 14, 7, ground_floor=True),
        # Central glass reading atrium band (x=3..11, y=3..8)
        *wall_block("kr_wall_glass", 3, 3, 8, 6, ground_floor=False),
        # Reading hall luminous windows
        *win_row("kr_win_ribbon", [1, 4, 5, 6, 7, 8, 9, 12], 4),
        *win_row("kr_win_casement_lit", [1, 4, 6, 7, 9, 12], 6),
        *win_row("kr_win_ribbon", [1, 4, 5, 6, 7, 8, 9, 12], 7),
        # Symmetric grand dual entrances + lobby glass bays
        st("gl_sign_civic_2x1", 6, 3),
        st("gl_win_shop_2x1", 1, 9),
        st("gl_win_shop_2x1", 6, 9),
        st("gl_win_shop_2x1", 11, 9),
        st("gl_door_civic_2x1", 4, 9),
        st("gl_door_civic_2x1", 8, 9),
        # Rooftop reading-hall skylights + solar array symmetrically placed on solid 3-row deck
        st("gl_prop_skylight_2x1", 2, 1),
        st("gl_prop_skylight_2x1", 6, 1),
        st("gl_prop_skylight_2x1", 10, 1),
        st("kr_prop_solar_2x1", 6, 0),
    ]
    buildings.append({
        "id": "m019_06_kr_univ_library",
        "nameKo": "대학교 중앙도서관",
        "nameEn": "University Central Library",
        "category": "civic",
        "style": "kr",
        "interior": "library",
        "width": 14,
        "height": 10,
        "doorEvents": [
            {"x": 4, "y": 9, "w": 2, "h": 1, "label": "도서관 서문"},
            {"x": 8, "y": 9, "w": 2, "h": 1, "label": "도서관 동문"},
        ],
        "tags": ["대학교", "중앙도서관", "도서관", "캠퍼스", "university", "library", "campus"],
        "stamps": b6_stamps,
    })

    # 7. University student union (12x8)
    b7_stamps: list[dict[str, Any]] = [
        # Left taller red-brick club wing (x=0..7, y=0..7) with 2-row tiled roof deck
        deck_9("kr_deck_tile", 0, 0, 7, 2),
        *wall_block("kr_wall_brick", 0, 2, 7, 6, ground_floor=True),
        # Right stepped cafe terrace wing (x=7..12, y=1..7) with 2-row green urethane roof
        deck_9("kr_deck_green", 7, 1, 5, 2),
        *wall_block("kr_wall_sangga", 7, 3, 5, 5, ground_floor=True),
        # Lively club-room windows + balconies
        *win_row("kr_win_balc", [1, 3, 5], 3),
        *win_row("kr_win_casement_lit", [1, 3, 5, 8, 10], 4),
        *win_row("kr_win_veranda", [8, 10], 5),
        # Campus cafe & union entrance signage + awnings
        st("kr_sign_sangga_blue_2x1", 2, 5),
        st("kr_awning_blue_2x1", 2, 6),
        st("kr_door_sangga_2x1", 2, 7),
        st("kr_win_casement_lit", 5, 7),
        st("kr_awning_orange_2x1", 8, 6),
        st("kr_win_shop_2x1", 8, 7),
        # Rooftop solar + HVAC + rooftop oktapbang club room strictly on solid decks
        st("kr_prop_hvac", 1, 0),
        st("kr_prop_solar_2x1", 4, 0),
        st("kr_prop_oktapbang_2x2", 8, 1),
    ]
    buildings.append({
        "id": "m019_07_kr_univ_student_union",
        "nameKo": "대학교 학생회관",
        "nameEn": "University Student Union",
        "category": "civic",
        "style": "kr",
        "interior": "cafe",
        "width": 12,
        "height": 8,
        "doorEvents": [{"x": 2, "y": 7, "w": 2, "h": 1, "label": "학생회관 출입구"}],
        "tags": ["대학교", "학생회관", "동아리", "캠퍼스", "university", "student-union", "campus"],
        "stamps": b7_stamps,
    })

    # 8. University dormitory block (12x11)
    b8_stamps: list[dict[str, Any]] = [
        # 3-row green urethane waterproof roof deck (y=0..2)
        deck_9("kr_deck_green", 0, 0, 12, 3),
        *wall_block("kr_wall_apt", 0, 3, 12, 8, ground_floor=True),
        # Dong plate on upper left facade
        st("kr_prop_apt_num_1x1", 1, 3),
        # 5 dormitory residential floors (y=4..8) with veranda & night-study lit rooms
        *win_row("kr_win_veranda", [1, 3, 5, 6, 8, 10], 4),
        *win_row("kr_win_balc", [1, 3, 8, 10], 5),
        *win_row("kr_win_casement_lit", [5, 6], 5),
        *win_row("kr_win_veranda", [1, 3, 5, 6, 8, 10], 6),
        *win_row("kr_win_casement_lit", [1, 5, 8], 7),
        *win_row("kr_win_balc", [3, 6, 10], 7),
        *win_row("kr_win_veranda", [1, 3, 5, 6, 8, 10], 8),
        # Ground floor student lounge + central dorm entry
        st("kr_sign_sangga_green_2x1", 5, 9),
        st("kr_door_apt_2x1", 5, 10),
        st("kr_win_shop_2x1", 1, 10),
        st("kr_win_shop_2x1", 9, 10),
        # Rooftop elevator penthouse + stainless water tank + HVAC + antenna on solid 3-row deck
        st("gl_prop_penthouse_2x2", 5, 0),
        st("kr_prop_tank_steel", 2, 1),
        st("kr_prop_hvac", 9, 1),
        st("kr_prop_antenna", 10, 0),
    ]
    buildings.append({
        "id": "m019_08_kr_univ_dorm",
        "nameKo": "대학교 기숙사동",
        "nameEn": "University Dormitory Block",
        "category": "residential",
        "style": "kr",
        "interior": "dormitory",
        "width": 12,
        "height": 11,
        "doorEvents": [{"x": 5, "y": 10, "w": 2, "h": 1, "label": "기숙사 출입구"}],
        "tags": ["대학교", "기숙사", "생활관", "캠퍼스", "university", "dormitory", "campus"],
        "stamps": b8_stamps,
    })

    # 9. Major university general hospital with helipad (16x13)
    b9_stamps: list[dict[str, Any]] = [
        # Lower ER & outpatient podium side terraces (x=0..16, y=7..12) with 2-row concrete deck (y=7..8)
        deck_9("kr_deck_conc", 0, 7, 16, 2),
        *wall_block("gl_wall_civic_white", 0, 9, 16, 4, ground_floor=True),
        # Tall central inpatient ward tower (x=2..14, y=0..12) with 4-row concrete roof (y=0..3) for 3x3 helipad
        deck_9("gl_deck_conc", 2, 0, 12, 4),
        *wall_block("gl_wall_civic_white", 2, 4, 12, 5, ground_floor=False),
        # Central glass elevator/atrium core (x=6..10, y=4..12)
        *wall_block("kr_wall_glass", 6, 4, 4, 9, ground_floor=True),
        # Inpatient ward ribbon windows (y=5..8)
        *win_row("gl_win_ribbon", [3, 4, 5, 10, 11, 12], 5),
        *win_row("kr_win_casement_lit", [3, 5, 10, 12], 6),
        *win_row("gl_win_ribbon", [4, 11], 6),
        *win_row("gl_win_ribbon", [3, 4, 5, 10, 11, 12], 7),
        *win_row("kr_win_ribbon", [7, 8], 5),
        *win_row("kr_win_ribbon", [7, 8], 7),
        # Outpatient podium windows (y=9..11)
        *win_row("gl_win_ribbon", [1, 2, 4, 5, 10, 11, 13, 14], 9),
        *win_row("kr_win_casement_lit", [1, 4, 11, 14], 10),
        *win_row("gl_win_ribbon", [2, 5, 10, 13], 10),
        # Hospital cross & ER signage + wide main lobby & ER ambulance doors
        st("m019_sign_hospital_er_2x1", 7, 4),
        st("gl_sign_hospital_1x1", 1, 11),
        st("m019_sign_hospital_er_2x1", 7, 11),
        st("gl_door_terminal_2x1", 7, 12),
        st("kr_door_sangga_2x1", 1, 12),
        st("gl_win_shop_2x1", 4, 12),
        st("gl_win_shop_2x1", 10, 12),
        st("gl_win_shop_2x1", 13, 12),
        # Grounded rooftop helipad (3x3) + cooling tower + mechanical penthouse on solid 4-row deck
        st("gl_prop_helipad_3x3", 6, 0),
        st("gl_prop_cooling_tower_2x2", 3, 1),
        st("gl_prop_penthouse_2x2", 11, 1),
    ]
    buildings.append({
        "id": "m019_09_kr_univ_hospital",
        "nameKo": "대학 종합병원 (옥상 헬기장)",
        "nameEn": "Major University General Hospital with Helipad",
        "category": "medical",
        "style": "kr",
        "interior": "hospital",
        "width": 16,
        "height": 13,
        "doorEvents": [
            {"x": 7, "y": 12, "w": 2, "h": 1, "label": "병원 중앙 로비"},
            {"x": 1, "y": 12, "w": 2, "h": 1, "label": "응급의료센터"},
        ],
        "tags": ["병원", "대학병원", "종합병원", "응급실", "헬기장", "hospital", "medical", "helipad", "er"],
        "stamps": b9_stamps,
    })

    # 10. Neighborhood clinic building (7x8)
    b10_stamps: list[dict[str, Any]] = [
        # 2-row green urethane roof (y=0..1)
        deck_9("kr_deck_green", 0, 0, 7, 2),
        *wall_block("kr_wall_sangga", 0, 2, 7, 6, ground_floor=True),
        # Medical cross badge + upper clinic windows + vertical clinic signboard
        st("gl_sign_hospital_1x1", 1, 2),
        *win_row("kr_win_casement_lit", [1, 3], 3),
        *win_row("kr_win_casement", [1, 3], 4),
        *win_row("kr_win_casement_lit", [1, 3], 5),
        st("kr_sign_vert_1x2", 5, 3),
        # Hospital/clinic horizontal fascia + pharmacy green sign + storefront & entry
        st("m019_sign_hospital_er_2x1", 1, 6),
        st("kr_sign_sangga_green_2x1", 4, 6),
        st("kr_door_sangga_2x1", 1, 7),
        st("kr_win_shop_2x1", 4, 7),
        # Rooftop HVAC + stainless tank on solid 2-row deck
        st("kr_prop_hvac", 1, 0),
        st("kr_prop_tank_steel", 5, 0),
    ]
    buildings.append({
        "id": "m019_10_kr_neighborhood_clinic",
        "nameKo": "동네 내과·가정의학과 의원",
        "nameEn": "Neighborhood Clinic Building",
        "category": "medical",
        "style": "kr",
        "interior": "clinic",
        "width": 7,
        "height": 8,
        "doorEvents": [{"x": 1, "y": 7, "w": 2, "h": 1, "label": "의원 출입구"}],
        "tags": ["의원", "병원", "내과", "약국", "클리닉", "clinic", "medical", "hospital"],
        "stamps": b10_stamps,
    })

    # 11. Traditional Korean medicine hanuiwon clinic (8x7)
    b11_stamps: list[dict[str, Any]] = [
        # 3-row Korean dark giwa sloped roof (y=0..2)
        *sloped_roof("kr_roof_hanok", 0, 0, 8, 3),
        *wall_block("kr_wall_hanok", 0, 3, 8, 4, ground_floor=True),
        # Carved wooden Hanuiwon clinic signboard + traditional lattice windows + hanok door
        st("m019_sign_hanuiwon_2x1", 3, 3),
        st("kr_win_hanok_lattice", 1, 4),
        st("kr_win_hanok_lattice", 6, 4),
        st("kr_win_hanok_lattice", 1, 6),
        st("kr_win_hanok_lattice", 6, 6),
        st("kr_door_hanok_2x1", 3, 6),
    ]
    buildings.append({
        "id": "m019_11_kr_hanuiwon",
        "nameKo": "전통 한의원",
        "nameEn": "Traditional Korean Medicine Hanuiwon Clinic",
        "category": "medical",
        "style": "kr",
        "interior": "clinic",
        "width": 8,
        "height": 7,
        "doorEvents": [{"x": 3, "y": 6, "w": 2, "h": 1, "label": "한의원 정문"}],
        "tags": ["한의원", "한방", "한옥", "병원", "클리닉", "hanuiwon", "traditional-medicine", "clinic", "hanok"],
        "stamps": b11_stamps,
    })

    # 12. Public health center bogeonso (11x8)
    b12_stamps: list[dict[str, Any]] = [
        # 2-row concrete parapet roof (y=0..1)
        deck_9("kr_deck_conc", 0, 0, 11, 2),
        *wall_block("gl_wall_civic_white", 0, 2, 11, 6, ground_floor=True),
        # Right glazed stairwell tower accent (x=8..10, y=2..7)
        *wall_block("kr_wall_glass", 8, 2, 2, 6, ground_floor=True),
        # Signs + clean institutional ribbon windows
        st("gl_sign_hospital_1x1", 1, 2),
        st("gl_sign_civic_2x1", 4, 2),
        *win_row("gl_win_ribbon", [1, 2, 4, 5, 6], 3),
        *win_row("kr_win_casement_lit", [8, 9], 3),
        *win_row("gl_win_ribbon", [1, 2, 4, 5, 6], 5),
        *win_row("kr_win_casement_lit", [8, 9], 5),
        # Teal awning + civic entrance + waiting-room bay
        st("gl_awning_teal_2x1", 4, 6),
        st("gl_door_civic_2x1", 4, 7),
        st("gl_win_shop_2x1", 1, 7),
        st("kr_win_casement", 8, 7),
        # Rooftop solar + HVAC + antenna on solid 2-row deck
        st("kr_prop_solar_2x1", 2, 0),
        st("kr_prop_hvac", 7, 0),
        st("kr_prop_antenna", 9, 0),
    ]
    buildings.append({
        "id": "m019_12_kr_bogeonso",
        "nameKo": "구 보건소",
        "nameEn": "Public Health Center Bogeonso",
        "category": "medical",
        "style": "kr",
        "interior": "clinic",
        "width": 11,
        "height": 8,
        "doorEvents": [{"x": 4, "y": 7, "w": 2, "h": 1, "label": "보건소 출입구"}],
        "tags": ["보건소", "공공의료", "병원", "관공서", "bogeonso", "public-health", "medical", "civic"],
        "stamps": b12_stamps,
    })

    # 13. Pediatric & dental clinic (9x8)
    b13_stamps: list[dict[str, Any]] = [
        # 3-row warm terracotta pitched roof (y=0..2)
        *sloped_roof("kr_roof_terracotta", 0, 0, 9, 3),
        *wall_block("kr_wall_sangga", 0, 3, 9, 5, ground_floor=True),
        # Dual clinic signboards (dental blue + pediatric green) + hospital cross
        st("kr_sign_sangga_blue_2x1", 1, 3),
        st("kr_sign_sangga_green_2x1", 4, 3),
        st("gl_sign_hospital_1x1", 7, 3),
        # Bright welcoming upper clinic windows
        *win_row("kr_win_casement_lit", [1, 3, 5, 7], 4),
        *win_row("kr_win_veranda", [1, 3, 5, 7], 5),
        # Cheerful blue & orange awnings over ground-floor storefront & entrance
        st("kr_awning_blue_2x1", 1, 6),
        st("kr_win_shop_2x1", 1, 7),
        st("kr_awning_orange_2x1", 5, 6),
        st("kr_door_sangga_2x1", 5, 7),
    ]
    buildings.append({
        "id": "m019_13_kr_pediatric_dental",
        "nameKo": "소아과·치과 메디컬클리닉",
        "nameEn": "Pediatric and Dental Clinic",
        "category": "medical",
        "style": "kr",
        "interior": "clinic",
        "width": 9,
        "height": 8,
        "doorEvents": [{"x": 5, "y": 7, "w": 2, "h": 1, "label": "클리닉 출입구"}],
        "tags": ["소아과", "치과", "병원", "클리닉", "의원", "pediatric", "dental", "clinic", "medical"],
        "stamps": b13_stamps,
    })

    # 14. Neighborhood brick church with steeple cross (10x10)
    b14_stamps: list[dict[str, Any]] = [
        # Main red-brick sanctuary (x=0..10, y=3..9) with 3-row slate-steel sloped roof (y=3..5)
        *sloped_roof("gl_roof_steel", 0, 3, 10, 3),
        *wall_block("kr_wall_brick", 0, 6, 10, 4, ground_floor=True),
        # Projecting central red-brick belltower (x=3..7, y=0..9) with 2-row concrete deck cap (y=0..1)
        deck_9("kr_deck_conc", 3, 0, 4, 2),
        *wall_block("kr_wall_brick", 3, 2, 4, 8, ground_floor=True),
        # Sanctuary arched stained-glass windows + belltower lancets
        st("gl_win_arched", 1, 6),
        st("gl_win_arched", 8, 6),
        st("gl_win_arched", 1, 8),
        st("gl_win_arched", 8, 8),
        st("gl_win_arched", 4, 4),
        st("gl_win_arched", 5, 4),
        # Church nameplate + civic sanctuary portal
        st("gl_sign_civic_2x1", 4, 7),
        st("gl_door_civic_2x1", 4, 9),
        # Iconic Korean glowing red-neon steeple cross grounded squarely on solid tower deck (y=0..1)
        st("m019_prop_steeple_cross_2x2", 4, 0),
    ]
    buildings.append({
        "id": "m019_14_kr_brick_church",
        "nameKo": "동네 적벽돌 교회 (십자가 종탑)",
        "nameEn": "Neighborhood Brick Church with Steeple Cross",
        "category": "religious",
        "style": "kr",
        "interior": "church",
        "width": 10,
        "height": 10,
        "doorEvents": [{"x": 4, "y": 9, "w": 2, "h": 1, "label": "교회 본당 입구"}],
        "tags": ["교회", "적벽돌교회", "종탑", "십자가", "종교시설", "church", "steeple", "cross", "religious"],
        "stamps": b14_stamps,
    })

    # 15. Modern glass mega-church (16x12)
    b15_stamps: list[dict[str, Any]] = [
        # Flanking white architectural concrete wings (x=0..16, y=2..11) with 2-row concrete deck (y=2..3)
        deck_9("kr_deck_conc", 0, 2, 16, 2),
        *wall_block("gl_wall_civic_white", 0, 4, 16, 8, ground_floor=True),
        # Soaring central glass-curtain sanctuary nave (x=4..12, y=0..11) with 3-row steel deck (y=0..2)
        deck_9("gl_deck_steel", 4, 0, 8, 3),
        *wall_block("kr_wall_glass", 4, 3, 8, 9, ground_floor=True),
        # Side gallery arched windows & tall sanctuary curtain glazing
        *win_row("gl_win_arched", [1, 2, 13, 14], 5),
        *win_row("gl_win_arched", [1, 2, 13, 14], 8),
        *win_row("kr_win_ribbon", [5, 6, 7, 8, 9, 10], 4),
        *win_row("kr_win_ribbon", [5, 6, 7, 8, 9, 10], 6),
        *win_row("kr_win_ribbon", [5, 6, 7, 8, 9, 10], 8),
        # Ground-floor foyer windows + twin wide glass sanctuary doors
        st("gl_win_shop_2x1", 1, 11),
        st("gl_win_shop_2x1", 7, 11),
        st("gl_win_shop_2x1", 13, 11),
        st("gl_door_terminal_2x1", 5, 11),
        st("gl_door_terminal_2x1", 9, 11),
        st("gl_sign_civic_2x1", 7, 9),
        # Monumental steeple cross dead-center on raised steel deck + wing skylights & HVAC
        st("m019_prop_steeple_cross_2x2", 7, 0),
        st("gl_prop_skylight_2x1", 1, 2),
        st("gl_prop_skylight_2x1", 13, 2),
        st("kr_prop_hvac", 5, 1),
        st("kr_prop_hvac", 10, 1),
    ]
    buildings.append({
        "id": "m019_15_kr_modern_megachurch",
        "nameKo": "현대식 대형 유리 교회",
        "nameEn": "Modern Glass Mega-Church",
        "category": "religious",
        "style": "kr",
        "interior": "church",
        "width": 16,
        "height": 12,
        "doorEvents": [
            {"x": 5, "y": 11, "w": 2, "h": 1, "label": "대예배당 서문"},
            {"x": 9, "y": 11, "w": 2, "h": 1, "label": "대예배당 동문"},
        ],
        "tags": ["교회", "대형교회", "유리교회", "종교시설", "megachurch", "church", "glass", "religious"],
        "stamps": b15_stamps,
    })

    # 16. Urban Buddhist temple hall (12x9)
    b16_stamps: list[dict[str, Any]] = [
        # Deep 4-row traditional Korean giwa sloped roof (y=0..3)
        *sloped_roof("kr_roof_hanok", 0, 0, 12, 4),
        *wall_block("kr_wall_hanok", 0, 4, 12, 5, ground_floor=True),
        # Ornate dancheong cupola & golden lotus ridge finial grounded on solid ridge+slope rows (y=0..1)
        st("m019_prop_temple_pagoda_cap_2x2", 5, 0),
        # Symmetrical traditional temple lattice windows + grand central timber temple doors
        *win_row("kr_win_hanok_lattice", [1, 3, 5, 6, 8, 10], 5),
        *win_row("kr_win_hanok_lattice", [1, 3, 8, 10], 7),
        st("kr_win_hanok_lattice", 2, 8),
        st("kr_win_hanok_lattice", 9, 8),
        st("kr_door_hanok_2x1", 5, 8),
    ]
    buildings.append({
        "id": "m019_16_kr_urban_temple",
        "nameKo": "도심 사찰 대웅전",
        "nameEn": "Urban Buddhist Temple Hall",
        "category": "religious",
        "style": "kr",
        "interior": "temple",
        "width": 12,
        "height": 9,
        "doorEvents": [{"x": 5, "y": 8, "w": 2, "h": 1, "label": "대웅전 정문"}],
        "tags": ["사찰", "절", "대웅전", "불교", "한옥", "종교시설", "temple", "buddhist", "hanok", "religious"],
        "stamps": b16_stamps,
    })

    # 17. Catholic parish brick cathedral (12x11)
    b17_stamps: list[dict[str, Any]] = [
        # Side Gothic naves (x=0..12, y=4..10) with 3-row terracotta roof (y=4..6)
        *sloped_roof("kr_roof_terracotta", 0, 4, 12, 3),
        *wall_block("kr_wall_brick", 0, 7, 12, 4, ground_floor=True),
        # Tall central brick Gothic belltower (x=4..8, y=0..10) with 2-row sandstone deck cap (y=0..1)
        deck_9("gl_deck_sand", 4, 0, 4, 2),
        *wall_block("kr_wall_brick", 4, 2, 4, 9, ground_floor=True),
        # Nave & tower arched stained-glass windows
        *win_row("gl_win_arched", [1, 2, 9, 10], 7),
        *win_row("gl_win_arched", [1, 10], 9),
        st("gl_win_arched", 5, 3),
        st("gl_win_arched", 6, 3),
        st("gl_win_arched", 5, 5),
        st("gl_win_arched", 6, 5),
        st("gl_win_arched", 5, 7),
        st("gl_win_arched", 6, 7),
        # Monumental cathedral portal
        st("gl_door_civic_2x1", 5, 10),
        # Belltower cross steeple grounded on solid tower deck (y=0..1)
        st("m019_prop_steeple_cross_2x2", 5, 0),
    ]
    buildings.append({
        "id": "m019_17_kr_catholic_cathedral",
        "nameKo": "천주교 적벽돌 성당",
        "nameEn": "Catholic Parish Brick Cathedral",
        "category": "religious",
        "style": "kr",
        "interior": "church",
        "width": 12,
        "height": 11,
        "doorEvents": [{"x": 5, "y": 10, "w": 2, "h": 1, "label": "성당 정문"}],
        "tags": ["성당", "천주교", "적벽돌", "고딕", "종교시설", "cathedral", "catholic", "church", "religious"],
        "stamps": b17_stamps,
    })

    # 18. Municipal public library (12x8)
    b18_stamps: list[dict[str, Any]] = [
        # Lower cultural stone volume (x=0..12, y=2..7) with 2-row concrete deck (y=2..3)
        deck_9("kr_deck_conc", 0, 2, 12, 2),
        *wall_block("gl_wall_sandstone", 0, 4, 12, 4, ground_floor=True),
        # Stepped-up upper glazed reading pavilion (x=2..10, y=0..3) with 2-row tiled deck (y=0..1)
        deck_9("kr_deck_tile", 2, 0, 8, 2),
        *wall_block("kr_wall_glass", 2, 2, 8, 2, ground_floor=False),
        # Upper glazed reading gallery windows + lower arched cultural windows
        *win_row("kr_win_ribbon", [3, 4, 5, 6, 7, 8], 2),
        *win_row("gl_win_arched", [1, 3, 8, 10], 4),
        *win_row("kr_win_casement_lit", [5, 6], 4),
        *win_row("kr_win_casement_lit", [1, 3, 8, 10], 5),
        # Ground-floor showcase windows + civic plaque + entrance
        st("gl_sign_civic_2x1", 5, 6),
        st("gl_door_civic_2x1", 5, 7),
        st("gl_win_shop_2x1", 1, 7),
        st("gl_win_shop_2x1", 9, 7),
        # Rooftop reading skylight + HVAC on solid upper tiled deck
        st("gl_prop_skylight_2x1", 5, 0),
        st("kr_prop_hvac", 8, 0),
    ]
    buildings.append({
        "id": "m019_18_kr_public_library",
        "nameKo": "시립 공공도서관",
        "nameEn": "Municipal Public Library",
        "category": "civic",
        "style": "kr",
        "interior": "library",
        "width": 12,
        "height": 8,
        "doorEvents": [{"x": 5, "y": 7, "w": 2, "h": 1, "label": "도서관 현관"}],
        "tags": ["도서관", "시립도서관", "공공시설", "문화시설", "library", "public-library", "civic"],
        "stamps": b18_stamps,
    })

    # 19. Youth science center (12x9)
    b19_stamps: list[dict[str, Any]] = [
        # Main exhibition hall (x=0..12, y=1..8) with 2-row metallic steel deck (y=1..2)
        deck_9("gl_deck_steel", 0, 1, 12, 2),
        *wall_block("gl_wall_civic_white", 0, 3, 6, 6, ground_floor=True),
        *wall_block("gl_wall_glass_dubai", 6, 3, 6, 6, ground_floor=True),
        # Raised left planetarium observatory drum (x=1..5, y=0..2) with 2-row concrete deck (y=0..1)
        deck_9("kr_deck_conc", 1, 0, 4, 2),
        *wall_block("gl_wall_civic_white", 1, 2, 4, 1, ground_floor=False),
        # Exhibition gallery ribbon windows + ground-floor showcase bay
        *win_row("gl_win_ribbon", [1, 2, 3, 4], 4),
        *win_row("kr_win_ribbon", [7, 8, 9, 10], 4),
        *win_row("kr_win_casement_lit", [1, 3, 7, 9], 6),
        *win_row("gl_win_ribbon", [2, 4, 8, 10], 6),
        st("gl_sign_civic_2x1", 5, 7),
        st("gl_door_terminal_2x1", 5, 8),
        st("gl_win_shop_2x1", 1, 8),
        st("gl_win_shop_2x1", 9, 8),
        # Bespoke astronomical observatory dome on raised drum deck + solar & sat dish on main steel deck
        st("m019_prop_science_dome_2x2", 2, 0),
        st("kr_prop_solar_2x1", 7, 1),
        st("gl_prop_sat_dish", 10, 1),
    ]
    buildings.append({
        "id": "m019_19_kr_science_center",
        "nameKo": "청소년 과학관·천문대",
        "nameEn": "Youth Science Center and Observatory",
        "category": "civic",
        "style": "kr",
        "interior": "museum",
        "width": 12,
        "height": 9,
        "doorEvents": [{"x": 5, "y": 8, "w": 2, "h": 1, "label": "과학관 로비"}],
        "tags": ["과학관", "천문대", "청소년", "박물관", "공공시설", "science-center", "observatory", "museum", "civic"],
        "stamps": b19_stamps,
    })

    # 20. Sports & swimming complex (14x9)
    b20_stamps: list[dict[str, Any]] = [
        # Sweeping 3-row teal aquatic-center roof (y=0..2)
        *sloped_roof("gl_roof_teal", 0, 0, 14, 3),
        *wall_block("gl_wall_civic_white", 0, 3, 14, 6, ground_floor=True),
        # Expansive central sunlit natatorium glass facade (x=3..11, y=3..8)
        *wall_block("kr_wall_glass", 3, 3, 8, 6, ground_floor=True),
        # Tall pool-hall factory/atrium daylight windows + side fitness windows
        st("gl_win_factory_2x1", 4, 4),
        st("gl_win_factory_2x1", 8, 4),
        st("gl_win_factory_2x1", 4, 6),
        st("gl_win_factory_2x1", 8, 6),
        *win_row("kr_win_casement_lit", [1, 12], 4),
        *win_row("kr_win_casement", [1, 12], 6),
        # Civic banner + teal awning + main sports entrance + flanking lobby windows
        st("gl_sign_civic_2x1", 6, 3),
        st("gl_awning_teal_2x1", 6, 7),
        st("gl_door_terminal_2x1", 6, 8),
        st("gl_win_shop_2x1", 1, 8),
        st("gl_win_shop_2x1", 11, 8),
        # Triple natatorium roof skylights on solid slope row (y=1)
        st("gl_prop_skylight_2x1", 2, 1),
        st("gl_prop_skylight_2x1", 6, 1),
        st("gl_prop_skylight_2x1", 10, 1),
    ]
    buildings.append({
        "id": "m019_20_kr_sports_complex",
        "nameKo": "구민체육센터·수영장",
        "nameEn": "Sports and Swimming Complex",
        "category": "civic",
        "style": "kr",
        "interior": "gym",
        "width": 14,
        "height": 9,
        "doorEvents": [{"x": 6, "y": 8, "w": 2, "h": 1, "label": "체육센터 정문"}],
        "tags": ["체육센터", "수영장", "스포츠", "공공시설", "sports-complex", "swimming-pool", "gym", "civic"],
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
