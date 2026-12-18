"""Global Modern 2,000 Pack `m029_cn_campus_hospital` (China Schools, Universities, Hospitals & Civic Safety — 20 Buildings).

Generates:
  - 6 bespoke verified 16px modular parts (`m029_*`) into:
      tiledata/modern-city/global2000/packs/m029_cn_campus_hospital/parts/
  - 20 distinct modern Chinese schools, universities, hospitals & civic safety buildings into:
      tiledata/modern-city/global2000/packs/m029_cn_campus_hospital/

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

PACK_ID = "m029_cn_campus_hospital"
PACK_CODE = "m029"
REGION = "cn"
PACK_TITLE = "중국 학교·대학·병원·공공기관 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# 6 Bespoke Modular Parts (`m029_*`)
# ---------------------------------------------------------------------------

def make_m029_sign_hospital_cn_2x1() -> Image.Image:
    """32x16 Chinese People's Hospital & Emergency signboard (`人民医院 · 急诊`)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    # Sleek coolwhite/steel civic light-box housing with 3/4 underside bevel
    _fill(im, 1, 2, 31, 15, rc("steel", 1))
    _fill(im, 2, 3, 30, 13, rc("white", 6))
    _fill(im, 2, 13, 30, 14, rc("coolwhite", 2))
    # Left crimson Red Cross medical emblem box (x=3..11, y=4..12)
    _fill(im, 6, 4, 8, 12, rc("red", 2))
    _fill(im, 3, 7, 11, 9, rc("red", 2))
    _fill(im, 6, 4, 7, 11, rc("red", 4))
    _fill(im, 3, 7, 7, 8, rc("red", 4))
    _set(im, 6, 7, rc("red", 5))
    # Right bright red hospital header stripe + white board with bold crimson Hanzi rhythm blocks
    _fill(im, 12, 3, 29, 5, rc("red", 3))
    _fill(im, 12, 3, 29, 4, rc("red", 4))
    _fill(im, 12, 5, 29, 12, rc("white", 5))
    # Four bold Chinese character blocks ("人 民 医 院")
    for cx in (13, 17, 21, 25):
        _fill(im, cx, 6, cx + 3, 10, rc("red", 2))
        _set(im, cx + 1, 7, rc("white", 5))
        _set(im, cx + 1, 9, rc("red", 4))
    # Sub-caption bar ("急诊 EMERGENCY")
    _fill(im, 13, 11, 28, 12, rc("navy", 2))
    return im


def make_m029_sign_police_cn_2x1() -> Image.Image:
    """32x16 Chinese Public Security Bureau signboard (`公安局 · 派出所`)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    # Authoritative steel & deep police-navy illuminated box
    _fill(im, 1, 2, 31, 15, rc("navy", 0))
    _fill(im, 2, 3, 30, 13, rc("blue", 2))
    _fill(im, 2, 13, 30, 14, rc("navy", 1))
    # Top red-white-blue Chinese police patrol light bar
    _fill(im, 2, 3, 12, 4, rc("red", 4))
    _fill(im, 12, 3, 20, 4, rc("white", 6))
    _fill(im, 20, 3, 30, 4, rc("blue", 5))
    # Left golden Public Security shield crest (x=3..10, y=5..12)
    _fill(im, 4, 5, 10, 10, rc("yellow", 3))
    _fill(im, 5, 10, 9, 12, rc("yellow", 3))
    _fill(im, 6, 12, 8, 13, rc("yellow", 2))
    _fill(im, 5, 6, 9, 10, rc("yellow", 5))
    _fill(im, 6, 7, 8, 9, rc("red", 3))
    _set(im, 6, 7, rc("yellow", 5))
    # Right crisp white Chinese lettering blocks ("公 安 局")
    for cx in (12, 18, 24):
        _fill(im, cx, 6, cx + 4, 10, rc("white", 6))
        _set(im, cx + 1, 7, rc("blue", 2))
        _set(im, cx + 2, 8, rc("blue", 2))
    _fill(im, 12, 11, 28, 12, rc("yellow", 4))
    return im


def make_m029_sign_post_cn_2x1() -> Image.Image:
    """32x16 China Post & Parcel signboard (`中国邮政`)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    # Iconic China Post forest-green & golden-yellow illuminated fascia
    _fill(im, 1, 2, 31, 15, rc("green", 0))
    _fill(im, 2, 3, 30, 13, rc("green", 2))
    _fill(im, 2, 3, 30, 4, rc("green", 4))
    _fill(im, 2, 13, 30, 14, rc("green", 1))
    # Left golden-yellow winged-letter emblem (x=3..10, y=5..12)
    _fill(im, 3, 6, 11, 11, rc("yellow", 3))
    _fill(im, 4, 5, 10, 6, rc("yellow", 5))
    _fill(im, 4, 7, 10, 10, rc("yellow", 5))
    _fill(im, 5, 8, 9, 9, rc("green", 2))
    _set(im, 6, 7, rc("green", 2))
    _set(im, 7, 7, rc("green", 2))
    # Right crisp white Hanzi blocks ("中 国 邮 政")
    for cx in (13, 17, 21, 25):
        _fill(im, cx, 5, cx + 3, 10, rc("white", 6))
        _set(im, cx + 1, 6, rc("green", 2))
        _set(im, cx + 1, 8, rc("green", 2))
    # Bottom yellow China Post accent stripe
    _fill(im, 13, 11, 28, 12, rc("yellow", 4))
    return im


def make_m029_sign_tcm_clinic_2x1() -> Image.Image:
    """32x16 Traditional Chinese Medicine Hospital carved plaque (`中医院`)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    # Carved darkwood & gilded frame with crimson lacquer center
    _fill(im, 1, 2, 31, 15, rc("darkwood", 1))
    _fill(im, 2, 3, 30, 14, rc("yellow", 2))
    _fill(im, 3, 4, 29, 13, rc("aka", 2))
    _fill(im, 3, 4, 29, 5, rc("aka", 3))
    _fill(im, 3, 12, 29, 13, rc("aka", 1))
    # Left jade-green herbal gourd/medallion emblem (x=4..10, y=5..11)
    _fill(im, 5, 5, 10, 11, rc("midori", 3))
    _fill(im, 4, 6, 11, 10, rc("midori", 3))
    _fill(im, 5, 6, 9, 9, rc("midori", 5))
    _set(im, 6, 6, rc("yellow", 5))
    _set(im, 7, 7, rc("yellow", 4))
    _set(im, 8, 8, rc("midori", 2))
    # Right gold calligraphy Hanzi blocks ("中 医 院")
    for cx in (13, 18, 23):
        _fill(im, cx, 5, cx + 4, 11, rc("yellow", 4))
        _fill(im, cx, 5, cx + 2, 7, rc("yellow", 5))
        _set(im, cx + 1, 7, rc("aka", 2))
        _set(im, cx + 2, 9, rc("aka", 2))
    # Red cinnabar seal accent on far right
    _fill(im, 27, 9, 29, 11, rc("red", 4))
    return im


def make_m029_prop_civic_emblem_2x1() -> Image.Image:
    """32x16 Chinese university / courthouse stone pediment crest & clock (`校徽·国徽钟饰`)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    # Carved coolwhite/stone architectural pediment plaque (x=2..30, y=4..14)
    _fill(im, 2, 4, 30, 14, rc("stone", 1))
    _fill(im, 3, 5, 29, 13, rc("coolwhite", 4))
    _fill(im, 3, 5, 29, 6, rc("white", 6))
    _fill(im, 3, 12, 29, 13, rc("stone", 3))
    # Flanking crimson & gold academic/civic banners
    _fill(im, 4, 7, 10, 11, rc("red", 2))
    _fill(im, 22, 7, 28, 11, rc("red", 2))
    _fill(im, 5, 8, 9, 9, rc("yellow", 4))
    _fill(im, 23, 8, 27, 9, rc("yellow", 4))
    _fill(im, 5, 10, 9, 11, rc("yellow", 3))
    _fill(im, 23, 10, 27, 11, rc("yellow", 3))
    # Central raised round golden emblem/clock medallion (x=10..22, y=1..14)
    _fill(im, 12, 1, 20, 14, rc("stone", 1))
    _fill(im, 11, 2, 21, 13, rc("stone", 1))
    _fill(im, 10, 4, 22, 11, rc("stone", 1))
    # Gold laurel bezel ring
    _fill(im, 12, 2, 20, 13, rc("yellow", 3))
    _fill(im, 11, 3, 21, 12, rc("yellow", 3))
    _fill(im, 12, 2, 18, 4, rc("yellow", 5))
    # Deep crimson inner crest disc with golden star/hands motif
    _fill(im, 13, 3, 19, 12, rc("red", 2))
    _fill(im, 12, 4, 20, 11, rc("red", 2))
    _fill(im, 15, 4, 17, 10, rc("yellow", 5))
    _fill(im, 13, 6, 19, 8, rc("yellow", 5))
    _set(im, 16, 7, rc("white", 6))
    return im


def make_m029_prop_fire_tower_2x2() -> Image.Image:
    """32x32 grounded Chinese Fire Station watchtower cupola & red siren beacon (`消防瞭望塔`)."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    # 1. Grounded concrete plinth & red-brick shaft base (y=17..32)
    _fill(im, 3, 29, 29, 32, rc("steel", 1))
    _fill(im, 4, 28, 28, 31, rc("concrete", 4))
    _fill(im, 4, 28, 28, 29, rc("white", 6))
    _fill(im, 5, 17, 27, 28, rc("brick", 1))
    _fill(im, 6, 18, 26, 27, rc("brick", 3))
    _fill(im, 6, 18, 10, 27, rc("brick", 4))  # top-left sunlit face
    _fill(im, 22, 18, 26, 27, rc("brick", 2))  # right shadow face
    # Iconic Chinese fire-station white & crimson horizontal safety stripe (y=24..26)
    _fill(im, 6, 24, 26, 25, rc("white", 6))
    _fill(im, 6, 25, 26, 26, rc("red", 3))
    # Observation deck arched louver windows (y=19..23)
    for wx in (8, 14, 20):
        _fill(im, wx, 19, wx + 4, 23, rc("steel", 1))
        _fill(im, wx + 1, 20, wx + 3, 22, rc("glass", 4))
        _set(im, wx + 1, 20, rc("glass", 6))

    # 2. Projecting white concrete gallery cornice & crimson hipped cupola roof (y=9..18)
    _fill(im, 3, 16, 29, 18, rc("steel", 1))
    _fill(im, 4, 16, 28, 17, rc("white", 6))
    _fill(im, 4, 14, 28, 16, rc("red", 1))
    _fill(im, 5, 13, 27, 15, rc("red", 3))
    _fill(im, 7, 11, 25, 14, rc("red", 3))
    _fill(im, 7, 11, 16, 14, rc("red", 4))
    _fill(im, 10, 9, 22, 12, rc("red", 4))
    _fill(im, 11, 9, 16, 11, rc("red", 5))

    # 3. Grounded steel mast & glowing red emergency beacon dome (y=2..9)
    _fill(im, 13, 7, 19, 10, rc("steel", 1))
    _fill(im, 14, 7, 18, 9, rc("coolwhite", 4))
    _fill(im, 14, 3, 18, 7, rc("red", 1))
    _fill(im, 15, 2, 17, 7, rc("red", 4))
    _fill(im, 15, 3, 17, 6, rc("red", 5))
    _set(im, 15, 3, rc("yellow", 5))
    _set(im, 16, 4, rc("white", 6))
    return im


def build_bespoke_parts() -> list[str]:
    """Generate and save all 6 bespoke m029_* parts with strict validation."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    specs = [
        ("m029_sign_hospital_cn_2x1", make_m029_sign_hospital_cn_2x1()),
        ("m029_sign_police_cn_2x1", make_m029_sign_police_cn_2x1()),
        ("m029_sign_post_cn_2x1", make_m029_sign_post_cn_2x1()),
        ("m029_sign_tcm_clinic_2x1", make_m029_sign_tcm_clinic_2x1()),
        ("m029_prop_civic_emblem_2x1", make_m029_prop_civic_emblem_2x1()),
        ("m029_prop_fire_tower_2x2", make_m029_prop_fire_tower_2x2()),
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
# 20 Distinct Modern Chinese Schools, Universities, Hospitals & Civic Buildings
# ---------------------------------------------------------------------------

def build_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Chinese primary/high school classroom block (14x8)
    b1_stamps: list[dict[str, Any]] = [
        # Side classroom wings (x=0..14, y=1..7) with 2-row tiled parapet roof (y=1..2)
        deck_9("cn_deck_tile", 0, 1, 14, 2),
        *wall_block("cn_wall_xiaoqu", 0, 3, 14, 5, ground_floor=True),
        # Raised central brick entrance & clock pavilion (x=5..9, y=0..7) with 2-row concrete roof (y=0..1)
        deck_9("cn_deck_conc", 5, 0, 4, 2),
        *wall_block("cn_wall_shikumen", 5, 2, 4, 6, ground_floor=True),
        # Classroom windows across 3F/2F/1F
        *win_row("cn_win_ribbon", [1, 2, 3, 4, 9, 10, 11, 12], 4),
        *win_row("cn_win_casement_lit", [1, 3, 10, 12], 5),
        *win_row("cn_win_casement", [2, 4, 9, 11], 5),
        *win_row("cn_win_ribbon", [1, 2, 3, 4, 9, 10, 11, 12], 6),
        *win_row("cn_win_casement", [3, 4, 9, 10, 11, 12], 7),
        # Central pavilion school emblem crest + stairwell windows + civic entrance
        st("m029_prop_civic_emblem_2x1", 6, 2),
        st("cn_win_casement_lit", 6, 4),
        st("cn_win_casement_lit", 7, 4),
        st("cn_sign_gold_red_2x1", 6, 6),
        st("gl_door_civic_2x1", 6, 7),
        st("cn_door_apt_1x1", 1, 7),
        # Grounded rooftop props on solid roof cells
        st("cn_prop_solar_2x1", 1, 1),
        st("cn_prop_tank", 10, 1),
        st("cn_prop_hvac", 12, 1),
    ]
    buildings.append({
        "id": "m029_01_cn_school_block",
        "nameKo": "중국 초·중·고 교사동",
        "nameEn": "Chinese Primary and High School Classroom Block",
        "category": "civic",
        "style": "cn",
        "interior": "school",
        "width": 14,
        "height": 8,
        "doorEvents": [
            {"x": 6, "y": 7, "w": 2, "h": 1, "label": "교사동 정문"},
            {"x": 1, "y": 7, "w": 1, "h": 1, "label": "서편 출입구"},
        ],
        "tags": ["학교", "초등학교", "중학교", "고등학교", "교사동", "school", "classroom", "campus"],
        "stamps": b1_stamps,
    })

    # 2. University heritage red-brick hall (14x9)
    b2_stamps: list[dict[str, Any]] = [
        # Grand Republican-era Tsinghua/Wuhan style 3-row crimson sloped roof (y=0..2)
        *sloped_roof("cn_roof_crimson", 0, 0, 14, 3),
        *wall_block("cn_wall_shikumen", 0, 3, 14, 6, ground_floor=True),
        # Tall arched heritage windows on 3F & lit casements on 2F/1F
        *win_row("cn_win_arched", [1, 2, 3, 4, 9, 10, 11, 12], 4),
        *win_row("cn_win_casement_lit", [1, 3, 9, 11], 6),
        *win_row("cn_win_casement", [2, 4, 10, 12], 6),
        *win_row("cn_win_casement_lit", [2, 11], 8),
        *win_row("cn_win_casement", [1, 3, 10, 12], 8),
        # Central monumental stone-framed portico with emblem crest, arcade columns & crimson doors
        st("m029_prop_civic_emblem_2x1", 6, 3),
        st("cn_win_arched", 6, 5),
        st("cn_win_arched", 7, 5),
        st("cn_prop_lanterns_2x1", 6, 7),
        st("cn_prop_arcade_col_1x1", 5, 8),
        st("cn_door_crimson_2x1", 6, 8),
        st("cn_prop_arcade_col_1x1", 8, 8),
    ]
    buildings.append({
        "id": "m029_02_cn_univ_redbrick",
        "nameKo": "중국 대학 적벽돌 역사관",
        "nameEn": "Chinese University Heritage Red-Brick Hall",
        "category": "civic",
        "style": "cn",
        "interior": "university",
        "width": 14,
        "height": 9,
        "doorEvents": [{"x": 6, "y": 8, "w": 2, "h": 1, "label": "역사관 정문"}],
        "tags": ["대학교", "적벽돌", "본관", "역사관", "캠퍼스", "university", "heritage", "red-brick", "campus"],
        "stamps": b2_stamps,
    })

    # 3. Modern university science lab (14x10)
    b3_stamps: list[dict[str, Any]] = [
        # Main industrial-lab wing (x=0..14, y=1..9) with 2-row steel deck (y=1..2)
        deck_9("gl_deck_steel", 0, 1, 14, 2),
        *wall_block("gl_wall_industrial", 0, 3, 14, 7, ground_floor=True),
        # Raised right curtain-glass research core flush to right edge (x=9..14, y=0..9)
        deck_9("cn_deck_conc", 9, 0, 5, 2),
        *wall_block("cn_wall_glass", 9, 2, 5, 8, ground_floor=True),
        # Lab wing horizontal ribbon glazing (y=4..7)
        *win_row("gl_win_ribbon", [1, 2, 3, 4, 5, 6, 7], 4),
        *win_row("gl_win_ribbon", [1, 2, 3, 4, 5, 6, 7], 5),
        *win_row("cn_win_casement_lit", [1, 3, 5, 7], 6),
        *win_row("gl_win_ribbon", [2, 4, 6], 6),
        *win_row("gl_win_ribbon", [1, 2, 3, 4, 5, 6, 7], 7),
        # Glass research core accents
        *win_row("cn_win_ribbon", [10, 11, 12], 3),
        *win_row("cn_win_ribbon", [10, 11, 12], 5),
        *win_row("cn_win_ribbon", [10, 11, 12], 7),
        # Ground floor lab windows + civic sign + glass atrium entrance
        st("gl_win_factory_2x1", 1, 9),
        st("gl_win_factory_2x1", 5, 9),
        st("gl_sign_civic_2x1", 10, 8),
        st("gl_door_terminal_2x1", 10, 9),
        # Grounded rooftop cooling tower, solar & sat dish on solid decks
        st("gl_prop_cooling_tower_2x2", 1, 1),
        st("cn_prop_solar_2x1", 4, 1),
        st("cn_prop_hvac", 7, 1),
        st("gl_prop_sat_dish", 11, 0),
    ]
    buildings.append({
        "id": "m029_03_cn_univ_science_lab",
        "nameKo": "현대 대학 이공계 연구동",
        "nameEn": "Modern University Science Lab",
        "category": "civic",
        "style": "cn",
        "interior": "university",
        "width": 14,
        "height": 10,
        "doorEvents": [{"x": 10, "y": 9, "w": 2, "h": 1, "label": "연구동 로비"}],
        "tags": ["대학교", "연구동", "과학관", "이공계", "실험실", "university", "science-lab", "research", "campus"],
        "stamps": b3_stamps,
    })

    # 4. Central university library (14x10)
    b4_stamps: list[dict[str, Any]] = [
        # Wide lower reading wings (x=0..14, y=2..9) with 2-row garden terrace roof (y=2..3)
        deck_9("cn_deck_garden", 0, 2, 14, 2),
        *wall_block("gl_wall_civic_white", 0, 4, 14, 6, ground_floor=True),
        # Raised central monumental ashlar library volume (x=3..11, y=0..9) with 2-row concrete deck (y=0..1)
        deck_9("cn_deck_conc", 3, 0, 8, 2),
        *wall_block("cn_wall_hutong", 3, 2, 8, 8, ground_floor=True),
        # Side reading-room windows (y=5..8)
        *win_row("cn_win_casement_lit", [1, 12], 5),
        *win_row("cn_win_ribbon", [1, 12], 7),
        # Central reading hall grand arched & ribbon windows
        *win_row("cn_win_arched", [4, 5, 8, 9], 3),
        *win_row("cn_win_ribbon", [4, 5, 6, 7, 8, 9], 5),
        *win_row("cn_win_casement_lit", [4, 6, 7, 9], 7),
        *win_row("cn_win_casement", [5, 8], 7),
        # Pediment emblem + civic sign + grand portal + ground showcase bays
        st("m029_prop_civic_emblem_2x1", 6, 2),
        st("gl_sign_civic_2x1", 6, 8),
        st("gl_door_civic_2x1", 6, 9),
        st("cn_win_shop_2x1", 3, 9),
        st("cn_win_shop_2x1", 9, 9),
        # Rooftop skylight + solar + HVAC strictly on solid roof cells
        st("gl_prop_skylight_2x1", 6, 0),
        st("cn_prop_solar_2x1", 4, 0),
        st("cn_prop_hvac", 9, 0),
    ]
    buildings.append({
        "id": "m029_04_cn_univ_library",
        "nameKo": "중국 대학 중앙도서관",
        "nameEn": "Central University Library",
        "category": "civic",
        "style": "cn",
        "interior": "library",
        "width": 14,
        "height": 10,
        "doorEvents": [{"x": 6, "y": 9, "w": 2, "h": 1, "label": "도서관 정문"}],
        "tags": ["도서관", "중앙도서관", "대학교", "캠퍼스", "library", "university", "campus"],
        "stamps": b4_stamps,
    })

    # 5. Student dormitory block (12x10)
    b5_stamps: list[dict[str, Any]] = [
        # 2-row concrete parapet roof (y=0..1)
        deck_9("cn_deck_conc", 0, 0, 12, 2),
        # 8-row student dorm slab (y=2..9)
        *wall_block("cn_wall_xiaoqu", 0, 2, 12, 8, ground_floor=True),
        # Dense grid of Chinese dorm laundry-balcony windows across 6 floors (y=3..8)
        *win_row("cn_win_balc", [1, 2, 3, 4, 7, 8, 9, 10], 3),
        *win_row("cn_win_balc", [1, 2, 3, 4, 7, 8, 9, 10], 4),
        *win_row("cn_win_balc", [1, 2, 3, 4, 7, 8, 9, 10], 5),
        *win_row("cn_win_balc", [1, 2, 3, 4, 7, 8, 9, 10], 6),
        *win_row("cn_win_balc", [1, 2, 3, 4, 7, 8, 9, 10], 7),
        *win_row("cn_win_casement_lit", [1, 3, 8, 10], 8),
        *win_row("cn_win_casement", [2, 4, 7, 9], 8),
        # Central stairwell vertical windows (x=5..6)
        *win_row("cn_win_casement_lit", [5, 6], 3),
        *win_row("cn_win_casement", [5, 6], 5),
        *win_row("cn_win_casement_lit", [5, 6], 7),
        # Ground-floor dorm lobby & side unit entrances
        st("cn_sign_gold_red_2x1", 5, 8),
        st("cn_door_shop_2x1", 5, 9),
        st("cn_door_apt_1x1", 2, 9),
        st("cn_door_apt_1x1", 9, 9),
        st("cn_win_casement_lit", 1, 9),
        st("cn_win_casement_lit", 10, 9),
        # Classic Chinese dorm rooftop solar water heaters + water tank + HVAC
        st("cn_prop_solar_2x1", 1, 0),
        st("cn_prop_solar_2x1", 4, 0),
        st("cn_prop_solar_2x1", 7, 0),
        st("cn_prop_tank", 10, 0),
    ]
    buildings.append({
        "id": "m029_05_cn_student_dorm",
        "nameKo": "대학교 학생 기숙사동",
        "nameEn": "Chinese University Student Dormitory Block",
        "category": "residential",
        "style": "cn",
        "interior": "apartment",
        "width": 12,
        "height": 10,
        "doorEvents": [
            {"x": 5, "y": 9, "w": 2, "h": 1, "label": "기숙사 중앙 로비"},
            {"x": 2, "y": 9, "w": 1, "h": 1, "label": "1동 출입구"},
            {"x": 9, "y": 9, "w": 1, "h": 1, "label": "2동 출입구"},
        ],
        "tags": ["기숙사", "학생기숙사", "대학교", "캠퍼스", "dormitory", "student-housing", "university", "campus"],
        "stamps": b5_stamps,
    })

    # 6. Campus dining canteen hall (12x7)
    b6_stamps: list[dict[str, Any]] = [
        # 2-row tiled parapet roof (y=0..1)
        deck_9("cn_deck_tile", 0, 0, 12, 2),
        # Warm sunlit 3-story campus dining hall (y=2..6)
        *wall_block("cn_wall_tonglau", 0, 2, 12, 5, ground_floor=True),
        # Upper dining floor wide ribbon & warm lit casement windows
        *win_row("cn_win_ribbon", [1, 2, 3, 4, 7, 8, 9, 10], 3),
        *win_row("cn_win_casement_lit", [1, 3, 5, 6, 8, 10], 4),
        *win_row("cn_win_casement", [2, 4, 7, 9], 4),
        # Canteen signage, colorful awnings, wide glass showcase windows & double entries
        st("cn_sign_gold_red_2x1", 5, 2),
        st("cn_awning_red_2x1", 1, 5),
        st("cn_awning_teal_2x1", 5, 5),
        st("cn_awning_red_2x1", 9, 5),
        st("cn_win_shop_2x1", 1, 6),
        st("cn_door_shop_2x1", 5, 6),
        st("cn_win_shop_2x1", 8, 6),
        st("cn_door_apt_1x1", 10, 6),
        # Rooftop kitchen exhaust HVAC & skylights on solid deck
        st("gl_prop_skylight_2x1", 5, 0),
        st("cn_prop_hvac", 2, 0),
        st("cn_prop_hvac", 9, 0),
    ]
    buildings.append({
        "id": "m029_06_cn_campus_canteen",
        "nameKo": "대학교 학생식당 (스탕)",
        "nameEn": "Campus Dining Canteen Hall",
        "category": "commercial",
        "style": "cn",
        "interior": "restaurant",
        "width": 12,
        "height": 7,
        "doorEvents": [
            {"x": 5, "y": 6, "w": 2, "h": 1, "label": "식당 정문"},
            {"x": 10, "y": 6, "w": 1, "h": 1, "label": "측면 출입구"},
        ],
        "tags": ["학생식당", "식당", "스탕", "캠퍼스", "대학교", "canteen", "cafeteria", "dining-hall", "campus"],
        "stamps": b6_stamps,
    })

    # 7. University gymnasium (14x8)
    b7_stamps: list[dict[str, Any]] = [
        # Sweeping 3-row corrugated steel arena roof (y=0..2)
        *sloped_roof("gl_roof_steel", 0, 0, 14, 3),
        *wall_block("gl_wall_civic_white", 0, 3, 14, 5, ground_floor=True),
        # Central glass athletic atrium facade (x=4..10, y=3..7)
        *wall_block("cn_wall_glass", 4, 3, 6, 5, ground_floor=True),
        # High clerestory gym windows
        st("gl_win_factory_2x1", 1, 4),
        st("gl_win_factory_2x1", 5, 4),
        st("gl_win_factory_2x1", 7, 4),
        st("gl_win_factory_2x1", 11, 4),
        # Civic sign + blue canopy + wide terminal doors + side lobby windows
        st("gl_sign_civic_2x1", 6, 3),
        st("gl_awning_blue_2x1", 6, 6),
        st("gl_door_terminal_2x1", 6, 7),
        st("cn_win_shop_2x1", 1, 7),
        st("cn_win_shop_2x1", 11, 7),
        # Twin arena roof skylights strictly on solid slope row (y=1)
        st("gl_prop_skylight_2x1", 2, 1),
        st("gl_prop_skylight_2x1", 10, 1),
    ]
    buildings.append({
        "id": "m029_07_cn_univ_gym",
        "nameKo": "대학교 종합체육관",
        "nameEn": "University Gymnasium",
        "category": "civic",
        "style": "cn",
        "interior": "gym",
        "width": 14,
        "height": 8,
        "doorEvents": [{"x": 6, "y": 7, "w": 2, "h": 1, "label": "체육관 정문"}],
        "tags": ["체육관", "스포츠", "대학교", "캠퍼스", "gymnasium", "sports-hall", "university", "campus"],
        "stamps": b7_stamps,
    })

    # 8. General people's hospital with helipad (16x13)
    b8_stamps: list[dict[str, Any]] = [
        # Wide lower ER & outpatient podium (x=0..16, y=5..12) with 2-row garden terrace deck (y=5..6)
        deck_9("cn_deck_garden", 0, 5, 16, 2),
        *wall_block("gl_wall_civic_white", 0, 7, 16, 6, ground_floor=True),
        # Tall central inpatient tower (x=3..13, y=0..12) with 3-row concrete helipad deck (y=0..2)
        deck_9("cn_deck_conc", 3, 0, 10, 3),
        *wall_block("cn_wall_xiaoqu", 3, 3, 10, 10, ground_floor=True),
        # Upper inpatient ward ribbon & lit ward windows (y=4..9)
        *win_row("cn_win_ribbon", [4, 5, 6, 7, 8, 9, 10, 11], 4),
        *win_row("cn_win_casement_lit", [4, 6, 9, 11], 5),
        *win_row("cn_win_ribbon", [5, 7, 8, 10], 5),
        *win_row("cn_win_ribbon", [4, 5, 6, 7, 8, 9, 10, 11], 6),
        *win_row("cn_win_ribbon", [4, 5, 6, 7, 8, 9, 10, 11], 7),
        *win_row("cn_win_casement_lit", [4, 7, 8, 11], 8),
        *win_row("cn_win_ribbon", [5, 6, 9, 10], 8),
        *win_row("cn_win_ribbon", [4, 5, 6, 7, 8, 9, 10, 11], 9),
        # Side outpatient podium windows (x=1..2 & x=13..14, y=8..10)
        *win_row("cn_win_casement_lit", [1, 14], 8),
        *win_row("cn_win_ribbon", [2, 13], 8),
        *win_row("cn_win_ribbon", [1, 2, 13, 14], 10),
        # Hospital ER & main signage + medical crosses
        st("m029_sign_hospital_cn_2x1", 7, 3),
        st("gl_sign_hospital_1x1", 1, 7),
        st("gl_sign_hospital_1x1", 14, 7),
        st("m029_sign_hospital_cn_2x1", 7, 10),
        st("cn_awning_red_2x1", 1, 11),
        st("gl_awning_blue_2x1", 7, 11),
        # Ground-floor main hospital atrium, ER ambulance bay & pharmacy entrance
        st("cn_door_shop_2x1", 1, 12),
        st("gl_door_terminal_2x1", 7, 12),
        st("cn_door_shop_2x1", 13, 12),
        st("cn_win_shop_2x1", 4, 12),
        st("cn_win_shop_2x1", 10, 12),
        # Rooftop 3x3 helipad strictly centered on 10x3 tower deck + mechanicals on solid decks
        st("gl_prop_helipad_3x3", 6, 0),
        st("cn_prop_hvac", 4, 1),
        st("cn_prop_tank", 11, 1),
        st("cn_prop_solar_2x1", 1, 5),
        st("cn_prop_hvac", 14, 5),
    ]
    buildings.append({
        "id": "m029_08_cn_peoples_hospital",
        "nameKo": "중국 인민종합병원 (헬기장)",
        "nameEn": "General People's Hospital with Helipad",
        "category": "civic",
        "style": "cn",
        "interior": "hospital",
        "width": 16,
        "height": 13,
        "doorEvents": [
            {"x": 7, "y": 12, "w": 2, "h": 1, "label": "병원 중앙 현관"},
            {"x": 1, "y": 12, "w": 2, "h": 1, "label": "응급실 입구"},
            {"x": 13, "y": 12, "w": 2, "h": 1, "label": "외래 진료소"},
        ],
        "tags": ["병원", "인민병원", "종합병원", "응급실", "헬기장", "hospital", "medical", "emergency", "helipad"],
        "stamps": b8_stamps,
    })

    # 9. Traditional Chinese medicine TCM hospital (12x9)
    b9_stamps: list[dict[str, Any]] = [
        # Side clinic wings (x=0..12, y=1..8) with sweeping 3-row Chinese golden tile roof (y=1..3)
        *sloped_roof("cn_roof_gold", 0, 1, 12, 3),
        *wall_block("cn_wall_tonglau", 0, 4, 12, 5, ground_floor=True),
        # Raised central TCM hall bay (x=4..8, y=0..8) with 2-row tiled deck (y=0..1)
        deck_9("cn_deck_tile", 4, 0, 4, 2),
        *wall_block("cn_wall_tonglau", 4, 2, 4, 7, ground_floor=True),
        # Traditional lattice & lit windows across upper floors
        *win_row("cn_win_lattice", [1, 2, 3, 8, 9, 10], 5),
        *win_row("cn_win_casement_lit", [1, 3, 8, 10], 7),
        *win_row("cn_win_lattice", [2, 9], 7),
        *win_row("cn_win_lattice", [5, 6], 4),
        # Bespoke TCM hospital carved plaque, red cross emblem, lanterns & crimson portal
        st("m029_sign_tcm_clinic_2x1", 5, 2),
        st("gl_sign_hospital_1x1", 1, 4),
        st("gl_sign_hospital_1x1", 10, 4),
        st("cn_prop_lanterns_2x1", 5, 6),
        st("cn_door_crimson_2x1", 5, 8),
        st("cn_win_shop_2x1", 1, 8),
        st("cn_win_shop_2x1", 9, 8),
        # Ornate Chinese rooftop pavilion strictly grounded on central 4x2 deck (x=5..6, y=0..1)
        st("cn_prop_pavilion_2x2", 5, 0),
    ]
    buildings.append({
        "id": "m029_09_cn_tcm_hospital",
        "nameKo": "중국 중의병원 (한방종합병원)",
        "nameEn": "Traditional Chinese Medicine TCM Hospital",
        "category": "civic",
        "style": "cn",
        "interior": "hospital",
        "width": 12,
        "height": 9,
        "doorEvents": [{"x": 5, "y": 8, "w": 2, "h": 1, "label": "중의병원 정문"}],
        "tags": ["중의병원", "한의원", "한방병원", "병원", "tcm", "traditional-medicine", "hospital", "clinic"],
        "stamps": b9_stamps,
    })

    # 10. Neighborhood community clinic (8x6)
    b10_stamps: list[dict[str, Any]] = [
        # 2-row concrete parapet roof (y=0..1)
        deck_9("cn_deck_conc", 0, 0, 8, 2),
        *wall_block("gl_wall_civic_white", 0, 2, 8, 4, ground_floor=True),
        # Clean bright clinic windows
        *win_row("cn_win_casement_lit", [1, 6], 3),
        *win_row("cn_win_ribbon", [2, 3, 4, 5], 3),
        # Hospital sign + teal awning + automatic glass clinic door
        st("m029_sign_hospital_cn_2x1", 3, 2),
        st("gl_sign_hospital_1x1", 1, 2),
        st("cn_awning_teal_2x1", 3, 4),
        st("cn_door_shop_2x1", 3, 5),
        st("cn_win_casement_lit", 1, 5),
        st("cn_win_casement_lit", 6, 5),
        # Rooftop solar heater + HVAC on solid deck
        st("cn_prop_solar_2x1", 1, 0),
        st("cn_prop_hvac", 6, 0),
    ]
    buildings.append({
        "id": "m029_10_cn_community_clinic",
        "nameKo": "동네 커뮤니티 보건진료소",
        "nameEn": "Neighborhood Community Clinic",
        "category": "civic",
        "style": "cn",
        "interior": "clinic",
        "width": 8,
        "height": 6,
        "doorEvents": [{"x": 3, "y": 5, "w": 2, "h": 1, "label": "진료소 입구"}],
        "tags": ["보건소", "진료소", "의원", "클리닉", "커뮤니티", "clinic", "community-health", "medical"],
        "stamps": b10_stamps,
    })

    # 11. Public security bureau police station (10x8)
    b11_stamps: list[dict[str, Any]] = [
        # 2-row concrete parapet roof (y=0..1)
        deck_9("cn_deck_conc", 0, 0, 10, 2),
        # Crisp white civic upper floors + granite ashlar ground base
        *wall_block("gl_wall_civic_white", 0, 2, 10, 4, ground_floor=False),
        *wall_block("cn_wall_hutong", 0, 6, 10, 2, ground_floor=True),
        # Precinct ribbon & casement windows
        *win_row("cn_win_ribbon", [1, 2, 3, 6, 7, 8], 3),
        *win_row("cn_win_casement_lit", [1, 3, 6, 8], 5),
        *win_row("cn_win_casement", [2, 7], 5),
        # Bespoke Public Security Bureau police signboard + blue patrol awning + civic entrance
        st("m029_sign_police_cn_2x1", 4, 2),
        st("gl_sign_civic_2x1", 4, 4),
        st("gl_awning_blue_2x1", 4, 6),
        st("gl_door_civic_2x1", 4, 7),
        st("cn_win_casement_lit", 1, 7),
        st("cn_win_casement_lit", 2, 7),
        st("cn_win_casement_lit", 7, 7),
        st("cn_win_casement_lit", 8, 7),
        # Rooftop police comms antenna, sat dish & HVAC on solid deck
        st("gl_prop_antenna", 2, 0),
        st("gl_prop_sat_dish", 7, 0),
        st("cn_prop_hvac", 4, 0),
    ]
    buildings.append({
        "id": "m029_11_cn_police_station",
        "nameKo": "중국 공안국·파출소",
        "nameEn": "Public Security Bureau Police Station",
        "category": "civic",
        "style": "cn",
        "interior": "police",
        "width": 10,
        "height": 8,
        "doorEvents": [{"x": 4, "y": 7, "w": 2, "h": 1, "label": "공안국 정문"}],
        "tags": ["공안국", "파출소", "경찰서", "치안", "공공기관", "police", "public-security", "civic"],
        "stamps": b11_stamps,
    })

    # 12. District fire station (11x8)
    b12_stamps: list[dict[str, Any]] = [
        # Main fire engine house (x=0..11, y=2..7) with 2-row tiled parapet roof (y=2..3)
        deck_9("cn_deck_tile", 0, 2, 11, 2),
        *wall_block("cn_wall_shikumen", 0, 4, 11, 4, ground_floor=True),
        # Raised left hose-drying & watchtower wing (x=0..4, y=0..7) with 2-row concrete deck (y=0..1)
        deck_9("cn_deck_conc", 0, 0, 4, 2),
        *wall_block("gl_wall_civic_white", 0, 2, 4, 6, ground_floor=True),
        # Watchtower crew windows (x=1..2)
        *win_row("cn_win_casement_lit", [1, 2], 3),
        *win_row("cn_win_casement", [1, 2], 5),
        # Engine house 2F ready-room windows (x=4..9, y=5)
        *win_row("cn_win_ribbon", [4, 5, 6, 7, 8, 9], 5),
        # Fire station banner + twin wide fire-truck shutter bays with red canopies + crew door
        st("cn_sign_gold_red_2x1", 6, 4),
        st("cn_awning_red_2x1", 4, 6),
        st("cn_awning_red_2x1", 8, 6),
        st("cn_door_apt_1x1", 1, 7),
        st("cn_door_shutter_2x1", 4, 7),
        st("cn_door_shutter_2x1", 8, 7),
        # Bespoke fire watchtower cupola strictly on left tower deck (x=1..2, y=0..1) + engine roof gear
        st("m029_prop_fire_tower_2x2", 1, 0),
        st("cn_prop_hvac", 5, 2),
        st("cn_prop_solar_2x1", 7, 2),
        st("gl_prop_antenna", 9, 2),
    ]
    buildings.append({
        "id": "m029_12_cn_fire_station",
        "nameKo": "중국 구역 소방구조대",
        "nameEn": "District Fire Station",
        "category": "civic",
        "style": "cn",
        "interior": "fire_station",
        "width": 11,
        "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 1, "h": 1, "label": "대원 출입구"},
            {"x": 4, "y": 7, "w": 2, "h": 1, "label": "1호 소방차고"},
            {"x": 8, "y": 7, "w": 2, "h": 1, "label": "2호 소방차고"},
        ],
        "tags": ["소방서", "소방구조대", "안전", "공공기관", "fire-station", "emergency", "civic"],
        "stamps": b12_stamps,
    })

    # 13. Neighborhood post & parcel office (8x6)
    b13_stamps: list[dict[str, Any]] = [
        # 2-row concrete parapet roof (y=0..1)
        deck_9("cn_deck_conc", 0, 0, 8, 2),
        *wall_block("cn_wall_xiaoqu", 0, 2, 8, 4, ground_floor=True),
        # Upper sorting-office windows
        *win_row("cn_win_casement_lit", [1, 6], 3),
        *win_row("cn_win_ribbon", [2, 3, 4, 5], 3),
        # Bespoke emerald-green China Post signboard + teal awning + customer entry & parcel dock
        st("m029_sign_post_cn_2x1", 3, 2),
        st("cn_awning_teal_2x1", 1, 4),
        st("cn_door_shop_2x1", 1, 5),
        st("gl_door_loading_2x1", 5, 5),
        st("cn_win_casement_lit", 3, 5),
        # Rooftop HVAC & water tank on solid deck
        st("cn_prop_hvac", 2, 0),
        st("cn_prop_tank", 5, 0),
    ]
    buildings.append({
        "id": "m029_13_cn_post_office",
        "nameKo": "중국 우체국·택배취급소",
        "nameEn": "Neighborhood Post and Parcel Office",
        "category": "civic",
        "style": "cn",
        "interior": "post_office",
        "width": 8,
        "height": 6,
        "doorEvents": [
            {"x": 1, "y": 5, "w": 2, "h": 1, "label": "우체국 창구"},
            {"x": 5, "y": 5, "w": 2, "h": 1, "label": "택배 하역장"},
        ],
        "tags": ["우체국", "중국우정", "택배", "공공기관", "post-office", "parcel", "china-post", "civic"],
        "stamps": b13_stamps,
    })

    # 14. Municipal courthouse (14x9)
    b14_stamps: list[dict[str, Any]] = [
        # Wide judicial wings (x=0..14, y=2..8) with 2-row concrete parapet deck (y=2..3)
        deck_9("cn_deck_conc", 0, 2, 14, 2),
        *wall_block("cn_wall_hutong", 0, 4, 14, 5, ground_floor=True),
        # Raised central neoclassical civic-white portico (x=4..10, y=0..8) with 2-row tile deck (y=0..1)
        deck_9("cn_deck_tile", 4, 0, 6, 2),
        *wall_block("gl_wall_civic_white", 4, 2, 6, 7, ground_floor=True),
        # Dignified arched & casement courtroom windows
        *win_row("cn_win_arched", [1, 2, 11, 12], 5),
        *win_row("cn_win_casement", [1, 2, 11, 12], 7),
        *win_row("cn_win_arched", [5, 6, 7, 8], 4),
        *win_row("cn_win_casement_lit", [5, 8], 6),
        # Central national/civic pediment emblem + monumental colonnade & portal
        st("m029_prop_civic_emblem_2x1", 6, 2),
        st("gl_sign_civic_2x1", 6, 6),
        st("cn_prop_arcade_col_1x1", 5, 8),
        st("gl_door_civic_2x1", 6, 8),
        st("cn_prop_arcade_col_1x1", 8, 8),
        st("cn_win_casement", 1, 8),
        st("cn_win_casement", 2, 8),
        st("cn_win_casement", 11, 8),
        st("cn_win_casement", 12, 8),
        # Rooftop skylight & mechanicals on solid decks
        st("gl_prop_skylight_2x1", 6, 0),
        st("cn_prop_hvac", 1, 2),
        st("cn_prop_hvac", 12, 2),
    ]
    buildings.append({
        "id": "m029_14_cn_courthouse",
        "nameKo": "중국 시립 인민법원",
        "nameEn": "Municipal People's Courthouse",
        "category": "civic",
        "style": "cn",
        "interior": "courthouse",
        "width": 14,
        "height": 9,
        "doorEvents": [{"x": 6, "y": 8, "w": 2, "h": 1, "label": "법원 중앙 현관"}],
        "tags": ["법원", "인민법원", "사법기관", "관공서", "공공기관", "courthouse", "justice", "civic"],
        "stamps": b14_stamps,
    })

    # 15. Youth science palace (12x9)
    b15_stamps: list[dict[str, Any]] = [
        # Main modern exhibition hall (x=0..12, y=1..8) with 2-row steel deck (y=1..2)
        deck_9("gl_deck_steel", 0, 1, 12, 2),
        *wall_block("gl_wall_civic_white", 0, 3, 6, 6, ground_floor=True),
        *wall_block("cn_wall_glass", 6, 3, 6, 6, ground_floor=True),
        # Raised left observatory drum (x=1..5, y=0..2) with 2-row concrete deck (y=0..1)
        deck_9("cn_deck_conc", 1, 0, 4, 2),
        *wall_block("gl_wall_civic_white", 1, 2, 4, 1, ground_floor=False),
        # Exhibition gallery daylight windows
        *win_row("gl_win_ribbon", [1, 2, 3, 4], 4),
        *win_row("cn_win_ribbon", [7, 8, 9, 10], 4),
        *win_row("cn_win_casement_lit", [1, 3, 7, 9], 6),
        *win_row("gl_win_ribbon", [2, 4, 8, 10], 6),
        # Civic sign + glass lobby entrance + ground showcase windows
        st("gl_sign_civic_2x1", 5, 7),
        st("gl_door_terminal_2x1", 5, 8),
        st("cn_win_shop_2x1", 1, 8),
        st("cn_win_shop_2x1", 9, 8),
        # Grounded planetarium dome on raised drum deck + solar & sat dish on main steel deck
        st("gl_prop_dome_2x2", 2, 0),
        st("cn_prop_solar_2x1", 7, 1),
        st("gl_prop_sat_dish", 10, 1),
    ]
    buildings.append({
        "id": "m029_15_cn_youth_science",
        "nameKo": "청소년 과학궁 (소녀궁)",
        "nameEn": "Youth Science Palace",
        "category": "civic",
        "style": "cn",
        "interior": "museum",
        "width": 12,
        "height": 9,
        "doorEvents": [{"x": 5, "y": 8, "w": 2, "h": 1, "label": "과학궁 정문"}],
        "tags": ["과학궁", "과학관", "청소년", "천문대", "소녀궁", "science-palace", "observatory", "museum", "civic"],
        "stamps": b15_stamps,
    })

    # 16. Vocational tech institute (12x8)
    b16_stamps: list[dict[str, Any]] = [
        # 2-row steel parapet deck (y=0..1)
        deck_9("gl_deck_steel", 0, 0, 12, 2),
        # Upper technical classrooms + ground brick mechanical workshop
        *wall_block("gl_wall_industrial", 0, 2, 12, 4, ground_floor=False),
        *wall_block("cn_wall_shikumen", 0, 6, 12, 2, ground_floor=True),
        # Classroom ribbon windows (y=3..4)
        *win_row("cn_win_ribbon", [1, 2, 3, 4, 7, 8, 9, 10], 3),
        *win_row("cn_win_casement_lit", [1, 3, 8, 10], 5),
        *win_row("gl_win_ribbon", [2, 4, 7, 9], 5),
        # Technical signage + workshop bay shutter + student glass entry + workshop windows
        st("gl_sign_civic_2x1", 5, 2),
        st("gl_awning_blue_2x1", 5, 6),
        st("gl_door_loading_2x1", 1, 7),
        st("cn_door_shop_2x1", 5, 7),
        st("gl_win_factory_2x1", 9, 7),
        # Rooftop skylights, solar & HVAC strictly on solid deck
        st("gl_prop_skylight_2x1", 2, 0),
        st("cn_prop_solar_2x1", 6, 0),
        st("cn_prop_hvac", 10, 0),
    ]
    buildings.append({
        "id": "m029_16_cn_vocational_tech",
        "nameKo": "중국 직업기술학원",
        "nameEn": "Vocational Tech Institute",
        "category": "civic",
        "style": "cn",
        "interior": "school",
        "width": 12,
        "height": 8,
        "doorEvents": [
            {"x": 5, "y": 7, "w": 2, "h": 1, "label": "학원 본관 입구"},
            {"x": 1, "y": 7, "w": 2, "h": 1, "label": "실습동 출입구"},
        ],
        "tags": ["직업학교", "기술학원", "전문대", "실습동", "vocational", "tech-institute", "school", "campus"],
        "stamps": b16_stamps,
    })

    # 17. Foreign languages institute (10x8)
    b17_stamps: list[dict[str, Any]] = [
        # Graceful 3-row traditional grey Chinese tile sloped roof (y=0..2)
        *sloped_roof("cn_roof_grey", 0, 0, 10, 3),
        # Warm cream/teal tonglau academic facade (y=3..7)
        *wall_block("cn_wall_tonglau", 0, 3, 10, 5, ground_floor=True),
        # Arched & lit humanities lecture windows
        *win_row("cn_win_arched", [1, 2, 7, 8], 4),
        *win_row("cn_win_casement_lit", [1, 3, 6, 8], 5),
        *win_row("cn_win_casement", [2, 7], 5),
        *win_row("cn_win_casement_lit", [1, 8], 7),
        *win_row("cn_win_casement", [2, 7], 7),
        # Pediment crest + lanterns + carved stone Shikumen institute portal
        st("m029_prop_civic_emblem_2x1", 4, 3),
        st("cn_prop_lanterns_2x1", 4, 6),
        st("cn_door_shikumen_2x1", 4, 7),
    ]
    buildings.append({
        "id": "m029_17_cn_foreign_lang",
        "nameKo": "외국어대학 어학관",
        "nameEn": "Foreign Languages Institute",
        "category": "civic",
        "style": "cn",
        "interior": "university",
        "width": 10,
        "height": 8,
        "doorEvents": [{"x": 4, "y": 7, "w": 2, "h": 1, "label": "어학관 정문"}],
        "tags": ["외국어대학", "어학관", "인문관", "대학교", "캠퍼스", "foreign-languages", "university", "campus"],
        "stamps": b17_stamps,
    })

    # 18. Dental & eye clinic (6x7)
    b18_stamps: list[dict[str, Any]] = [
        # 2-row concrete parapet roof (y=0..1)
        deck_9("cn_deck_conc", 0, 0, 6, 2),
        # Sleek blue curtain-glass specialist clinic over white medical lobby
        *wall_block("cn_wall_glass", 0, 2, 6, 4, ground_floor=False),
        *wall_block("gl_wall_civic_white", 0, 6, 6, 1, ground_floor=True),
        # Bright modern clinical windows
        *win_row("cn_win_ribbon", [1, 2, 3, 4], 3),
        *win_row("cn_win_casement_lit", [1, 4], 4),
        *win_row("cn_win_ribbon", [2, 3], 4),
        # Specialist medical signage + teal awning + centered glass entry
        st("m029_sign_hospital_cn_2x1", 2, 2),
        st("gl_sign_hospital_1x1", 4, 2),
        st("gl_awning_teal_2x1", 2, 5),
        st("cn_door_shop_2x1", 2, 6),
        st("cn_win_casement_lit", 1, 6),
        st("cn_win_casement_lit", 4, 6),
        # Rooftop HVAC & water tank on solid deck
        st("cn_prop_hvac", 1, 0),
        st("cn_prop_tank", 4, 0),
    ]
    buildings.append({
        "id": "m029_18_cn_dental_eye_clinic",
        "nameKo": "치과·안과 전문클리닉",
        "nameEn": "Dental and Eye Clinic",
        "category": "commercial",
        "style": "cn",
        "interior": "clinic",
        "width": 6,
        "height": 7,
        "doorEvents": [{"x": 2, "y": 6, "w": 2, "h": 1, "label": "클리닉 입구"}],
        "tags": ["치과", "안과", "클리닉", "의원", "병원", "dental", "eye-clinic", "clinic", "medical"],
        "stamps": b18_stamps,
    })

    # 19. Campus auditorium (12x8)
    b19_stamps: list[dict[str, Any]] = [
        # Monumental 3-row crimson Chinese sloped roof (y=0..2)
        *sloped_roof("cn_roof_crimson", 0, 0, 12, 3),
        # Grand ashlar stone auditorium facade (y=3..7)
        *wall_block("cn_wall_hutong", 0, 3, 12, 5, ground_floor=True),
        # Tall symmetrical arched auditorium windows
        *win_row("cn_win_arched", [1, 2, 3, 8, 9, 10], 4),
        *win_row("cn_win_casement_lit", [1, 3, 8, 10], 6),
        # Ceremonial pediment emblem + gold-red auditorium banner + crimson central doors & side exits
        st("m029_prop_civic_emblem_2x1", 5, 3),
        st("cn_prop_lanterns_2x1", 5, 5),
        st("cn_sign_gold_red_2x1", 5, 6),
        st("cn_prop_arcade_col_1x1", 4, 7),
        st("cn_door_crimson_2x1", 5, 7),
        st("cn_prop_arcade_col_1x1", 7, 7),
        st("cn_door_apt_1x1", 2, 7),
        st("cn_door_apt_1x1", 9, 7),
    ]
    buildings.append({
        "id": "m029_19_cn_campus_auditorium",
        "nameKo": "대학교 대강당 (예당)",
        "nameEn": "Campus Auditorium",
        "category": "civic",
        "style": "cn",
        "interior": "auditorium",
        "width": 12,
        "height": 8,
        "doorEvents": [
            {"x": 5, "y": 7, "w": 2, "h": 1, "label": "대강당 중앙문"},
            {"x": 2, "y": 7, "w": 1, "h": 1, "label": "서편 출입구"},
            {"x": 9, "y": 7, "w": 1, "h": 1, "label": "동편 출입구"},
        ],
        "tags": ["대강당", "예당", "강당", "대학교", "캠퍼스", "auditorium", "hall", "university", "campus"],
        "stamps": b19_stamps,
    })

    # 20. Flagship medical center (16x12)
    b20_stamps: list[dict[str, Any]] = [
        # Central sky-garden atrium bridge (x=4..12, y=2..11) with 3-row garden deck (y=2..4)
        deck_9("cn_deck_garden", 4, 2, 8, 3),
        *wall_block("gl_wall_civic_white", 4, 5, 8, 7, ground_floor=True),
        # Twin high-tech curtain-glass clinical towers (left x=0..5, right x=11..16, y=0..11)
        deck_9("gl_deck_steel", 0, 0, 5, 2),
        *wall_block("cn_wall_glass", 0, 2, 5, 10, ground_floor=True),
        deck_9("gl_deck_steel", 11, 0, 5, 2),
        *wall_block("cn_wall_glass", 11, 2, 5, 10, ground_floor=True),
        # Left & right tower glass ribbon glazing (y=3..9)
        *win_row("cn_win_ribbon", [1, 2, 3, 12, 13, 14], 3),
        *win_row("cn_win_ribbon", [1, 2, 3, 12, 13, 14], 5),
        *win_row("cn_win_casement_lit", [1, 3, 12, 14], 7),
        *win_row("cn_win_ribbon", [2, 13], 7),
        *win_row("cn_win_ribbon", [1, 2, 3, 12, 13, 14], 9),
        # Central white medical bridge ward & atrium windows (y=6..8)
        *win_row("gl_win_ribbon", [6, 7, 8, 9], 6),
        *win_row("cn_win_casement_lit", [6, 9], 7),
        *win_row("gl_win_ribbon", [7, 8], 7),
        *win_row("gl_win_ribbon", [6, 7, 8, 9], 8),
        # Hospital branding, red crosses & canopies
        st("gl_sign_hospital_1x1", 2, 2),
        st("gl_sign_hospital_1x1", 13, 2),
        st("m029_sign_hospital_cn_2x1", 7, 5),
        st("m029_sign_hospital_cn_2x1", 7, 9),
        st("cn_awning_red_2x1", 2, 10),
        st("gl_awning_teal_2x1", 7, 10),
        st("gl_awning_blue_2x1", 12, 10),
        # Ground-floor triple medical entrances (ER, Central Atrium, International Outpatient)
        st("cn_door_shop_2x1", 2, 11),
        st("gl_door_terminal_2x1", 7, 11),
        st("cn_door_shop_2x1", 12, 11),
        st("cn_win_casement_lit", 5, 11),
        st("cn_win_casement_lit", 10, 11),
        # Rooftop cooling tower on left tower, penthouse + sat dish on right tower, skylight on central sky-garden
        st("gl_prop_cooling_tower_2x2", 1, 0),
        st("cn_prop_hvac", 3, 0),
        st("gl_prop_penthouse_2x2", 12, 0),
        st("gl_prop_sat_dish", 14, 0),
        st("gl_prop_skylight_2x1", 7, 3),
    ]
    buildings.append({
        "id": "m029_20_cn_flagship_medical",
        "nameKo": "중국 국제 플래그십 메디컬센터",
        "nameEn": "Flagship Medical Center",
        "category": "civic",
        "style": "cn",
        "interior": "hospital",
        "width": 16,
        "height": 12,
        "doorEvents": [
            {"x": 7, "y": 11, "w": 2, "h": 1, "label": "메디컬센터 중앙 로비"},
            {"x": 2, "y": 11, "w": 2, "h": 1, "label": "응급의료센터"},
            {"x": 12, "y": 11, "w": 2, "h": 1, "label": "국제진료센터"},
        ],
        "tags": ["메디컬센터", "종합병원", "국제병원", "병원", "medical-center", "flagship-hospital", "hospital", "civic"],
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
