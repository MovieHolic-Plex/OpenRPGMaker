"""Pack `m050_eu_modern_office` — Global Modern 2,000 Catalog (`modern_city`, region=`eu`).

Authors 6 bespoke London Canary Wharf / Frankfurt Mainhattan / Paris La Défense / Milan
architectural 16px modular parts (`m050_*`) and compiles 20 distinct modern European offices,
department stores, hotels, gallerias, and CBD landmark towers into:
  `tiledata/modern-city/global2000/packs/m050_eu_modern_office/`.

Strict invariants:
  - Locked `fable-city.json` palette (pv=0, av=0, #000000=0px, dark0Ratio <= 0.32)
  - True 2-layer RPG Maker cell compilation (0px diff vs flat)
  - >= 2 roof rows on every roof/terrace mass, grounded props only on solid roof cells
  - Zero floating 8-connected components, non-overlapping openings, flush bottom-row doorEvents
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

PACK_ID = "m050_eu_modern_office"
PACK_CODE = "m050"
REGION = "eu"
PACK_TITLE = "유럽 현대 오피스·백화점·타워 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# 6 Bespoke Modern European CBD / Canary Wharf / La Défense Architectural Parts
# ---------------------------------------------------------------------------

def make_m050_door_euro_revolving_3x1() -> Image.Image:
    """48x16 European corporate HQ / 5-star hotel / luxury dept store revolving portal."""
    im = Image.new("RGBA", (48, 16), TRANSPARENT)
    st1, st2, st3, st4, st5 = (
        rc("steel", 1), rc("steel", 2), rc("steel", 3), rc("steel", 4), rc("steel", 5),
    )
    g1, g2, g3, g4, g5 = (
        rc("glass", 1), rc("glass", 2), rc("glass", 3), rc("glass", 4), rc("glass", 5),
    )
    nv1, nv2 = rc("navy", 1), rc("navy", 2)
    br_lo, br_mid, br_hi = rc("yellow", 2), rc("yellow", 4), rc("cream", 5)
    cr4, cr5 = rc("cream", 4), rc("cream", 5)
    cw4, cw5 = rc("coolwhite", 4), rc("coolwhite", 5)
    warm_lo, warm_hi = rc("orange", 3), rc("yellow", 5)

    # Outer limestone-and-anodized-slate architectural surround (x=2..46, y=1..16)
    _fill(im, 2, 1, 46, 16, st2)
    _fill(im, 3, 1, 45, 4, st3)
    # Brushed European champagne-brass cornice lintel
    _fill(im, 3, 1, 45, 2, br_hi)
    _fill(im, 3, 2, 45, 3, br_mid)
    _fill(im, 3, 3, 45, 4, br_lo)
    # Flanking carved stone jamb piers
    _fill(im, 2, 2, 4, 14, cr4)
    _fill(im, 2, 2, 3, 14, cr5)
    _fill(im, 44, 2, 46, 14, st3)
    _fill(im, 45, 2, 46, 14, st1)

    # Left & right flanking tall glass lobby entry bays (x=4..15, x=33..44)
    for bx0, bx1 in ((4, 15), (33, 44)):
        _fill(im, bx0, 4, bx1, 14, nv1)
        _fill(im, bx0 + 1, 4, bx1 - 1, 14, g2)
        _fill(im, bx0 + 2, 5, bx1 - 2, 12, g3)
        _fill(im, bx0 + 3, 6, bx1 - 3, 11, warm_lo)
        _fill(im, bx0 + 4, 7, bx1 - 4, 10, warm_hi)
        for k in range(5):
            _set(im, bx0 + 1 + k, 10 - k, g5)
            _set(im, bx0 + 2 + k, 10 - k, g4)
        mid_x = (bx0 + bx1) // 2
        _fill(im, mid_x, 4, mid_x + 1, 14, st2)
        _fill(im, mid_x - 1, 9, mid_x, 11, br_hi)
        _fill(im, mid_x + 1, 9, mid_x + 2, 11, br_hi)

    # Central curved brass-and-glass revolving drum (x=15..33)
    _fill(im, 15, 3, 33, 15, st1)
    _fill(im, 16, 4, 32, 14, nv2)
    _fill(im, 16, 3, 32, 5, br_mid)
    _fill(im, 18, 3, 30, 4, br_hi)
    _fill(im, 17, 5, 23, 14, g2)
    _fill(im, 25, 5, 31, 14, g2)
    _fill(im, 20, 6, 28, 13, warm_lo)
    _fill(im, 22, 7, 26, 12, warm_hi)
    _fill(im, 23, 5, 25, 14, br_mid)
    _fill(im, 24, 5, 25, 14, br_hi)
    for k in range(6):
        _set(im, 17 + k, 11 - k, g5)
        _set(im, 25 + k, 12 - k, g4)
    _fill(im, 18, 10, 22, 11, br_hi)
    _fill(im, 26, 10, 30, 11, br_hi)

    # Flush European limestone/granite lobby threshold step (y=14..15)
    _fill(im, 2, 14, 46, 15, cw5)
    _fill(im, 2, 15, 46, 16, cw4)
    _fill(im, 15, 14, 33, 15, rc("white", 6))
    return im


def make_m050_win_canary_curtain_2x1() -> Image.Image:
    """32x16 Canary Wharf / Frankfurt steel-and-glass curtain wall double bay."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st1, st2, st3, st4, st5 = (
        rc("steel", 1), rc("steel", 2), rc("steel", 3), rc("steel", 4), rc("steel", 5),
    )
    g1, g2, g3, g4, g5, g6 = (
        rc("glass", 1), rc("glass", 2), rc("glass", 3),
        rc("glass", 4), rc("glass", 5), rc("glass", 6),
    )
    bl2, bl3, bl4 = rc("blue", 2), rc("blue", 3), rc("blue", 4)
    tl3 = rc("teal", 3)
    cw4 = rc("coolwhite", 4)
    warm, warm2 = rc("cream", 4), rc("yellow", 4)

    # Sleek brushed-silver aluminum outer frame
    _fill(im, 1, 1, 31, 15, st2)
    _fill(im, 1, 1, 31, 2, st1)
    _fill(im, 1, 14, 31, 15, st5)

    # Cool European overcast sky-glass vertical gradient
    _fill(im, 2, 2, 30, 6, bl3)
    _fill(im, 2, 6, 30, 10, g3)
    _fill(im, 2, 10, 30, 14, g2)

    # Crisp architectural diagonal sky reflection bands
    for y in range(2, 14):
        for x in range(2, 30):
            d = x + y
            if d in (9, 10, 21, 22):
                _set(im, x, y, g6 if y < 7 else g5)
            elif d in (11, 23, 33):
                _set(im, x, y, g5 if y < 8 else bl4)
            elif d in (12, 24):
                _set(im, x, y, tl3)

    # Warm executive office ceiling-light glow inside lower half
    _fill(im, 4, 11, 8, 13, warm)
    _fill(im, 14, 11, 18, 13, warm2)
    _fill(im, 24, 11, 28, 13, warm)

    # Brushed steel vertical structural fins (Canary Wharf 3-bay rhythm)
    for mx in (10, 21):
        _fill(im, mx, 1, mx + 1, 15, st1)
        _fill(im, mx + 1, 1, mx + 2, 15, cw4)
    # Crisp horizontal spandrel transom
    _fill(im, 2, 7, 30, 8, st2)
    _fill(im, 2, 8, 30, 9, st4)
    return im


def make_m050_win_timber_glass_2x1() -> Image.Image:
    """32x16 European timber-glass hybrid / Nordic ESG office brise-soleil glass bay."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    cd1, cd2, cd3, cd4, cd5 = (
        rc("cedar", 1), rc("cedar", 2), rc("cedar", 3), rc("cedar", 4), rc("cedar", 5),
    )
    w2, w4 = rc("wood", 2), rc("wood", 4)
    g2, g3, g4, g5 = rc("glass", 2), rc("glass", 3), rc("glass", 4), rc("glass", 5)
    bl3 = rc("blue", 3)
    warm, warm2 = rc("cream", 5), rc("yellow", 4)
    st2 = rc("steel", 2)

    # Warm engineered glulam timber outer frame
    _fill(im, 1, 1, 31, 15, cd2)
    _fill(im, 1, 1, 31, 2, cd5)
    _fill(im, 1, 14, 31, 15, w2)
    _fill(im, 1, 2, 2, 14, cd4)
    _fill(im, 30, 2, 31, 14, cd1)

    # Bright daylight glazing inside
    _fill(im, 2, 2, 30, 6, bl3)
    _fill(im, 2, 6, 30, 11, g3)
    _fill(im, 2, 11, 30, 14, g2)
    for y in range(2, 14):
        for x in range(2, 30):
            if (x + y) in (10, 11, 24, 25):
                _set(im, x, y, g5 if y < 8 else g4)

    # Subtle warm interior light behind glass
    _fill(im, 4, 10, 9, 13, warm)
    _fill(im, 14, 10, 19, 13, warm2)
    _fill(im, 23, 10, 28, 13, warm)

    # Vertical Nordic timber brise-soleil sun-shading fins
    for fx in (9, 15, 22):
        _fill(im, fx, 2, fx + 1, 14, cd4)
        _fill(im, fx + 1, 2, fx + 2, 14, w4)
    # Slim dark steel mid-transom & top wooden louver
    _fill(im, 2, 3, 30, 4, cd3)
    _fill(im, 2, 9, 30, 10, st2)
    return im


def make_m050_prop_atrium_barrel_3x1() -> Image.Image:
    """48x16 European shopping galleria / central bank / exhibition barrel-vault glass skylight."""
    im = Image.new("RGBA", (48, 16), TRANSPARENT)
    st1, st2, st3, st4, st5 = (
        rc("steel", 1), rc("steel", 2), rc("steel", 3), rc("steel", 4), rc("steel", 5),
    )
    cw4, cw5 = rc("coolwhite", 4), rc("coolwhite", 5)
    g2, g3, g4, g5, g6 = (
        rc("glass", 2), rc("glass", 3), rc("glass", 4), rc("glass", 5), rc("glass", 6),
    )
    bl3, bl4 = rc("blue", 3), rc("blue", 4)
    c2 = rc("concrete", 2)

    # Grounded concrete/steel curb plinth (x=2..46, y=12..15)
    _fill(im, 2, 12, 46, 15, st3)
    _fill(im, 2, 12, 46, 13, cw5)
    _fill(im, 2, 14, 46, 15, c2)
    _fill(im, 3, 15, 45, 16, st1)  # grounded contact edge

    # Arched vaulted barrel glass profile (stepped 3/4 vault silhouette y=3..12)
    _fill(im, 4, 7, 44, 12, g3)
    _fill(im, 6, 5, 42, 7, g4)
    _fill(im, 9, 4, 39, 5, g5)
    _fill(im, 13, 3, 35, 4, cw5)  # sunlit ridge spine

    # Sky reflection gradient bands across vaulted panes
    _fill(im, 6, 6, 42, 8, g5)
    _fill(im, 5, 8, 43, 10, bl4)
    _fill(im, 4, 10, 44, 12, bl3)
    for y in range(4, 12):
        for x in range(6, 42):
            if (x - y) % 11 in (0, 1):
                _set(im, x, y, g6 if y < 8 else g5)

    # Curved steel structural arch ribs along the barrel vault
    for rx in (4, 11, 18, 25, 32, 39, 43):
        top_y = 7 if rx in (4, 43) else (5 if rx in (11, 39) else 4)
        _fill(im, rx, top_y, rx + 1, 13, st2)
        if rx + 1 < 44:
            _fill(im, rx + 1, top_y, rx + 2, 13, st5)

    # Longitudinal purlin steel bars & sunlit crown ridge cap
    _fill(im, 6, 7, 42, 8, st3)
    _fill(im, 9, 4, 39, 5, st4)
    _fill(im, 13, 3, 35, 4, cw4)
    # Dark interior glass depth at vault end-caps
    _fill(im, 3, 8, 5, 12, g2)
    _fill(im, 43, 8, 45, 12, g2)
    return im


def make_m050_prop_euro_canopy_3x1() -> Image.Image:
    """48x16 European 5-star hotel / luxury dept store cantilevered steel-and-brass canopy."""
    im = Image.new("RGBA", (48, 16), TRANSPARENT)
    nv1, nv2, nv3 = rc("navy", 1), rc("navy", 2), rc("navy", 3)
    st1, st2, st3, st4, st5 = (
        rc("steel", 1), rc("steel", 2), rc("steel", 3), rc("steel", 4), rc("steel", 5),
    )
    g3, g4, g5 = rc("glass", 3), rc("glass", 4), rc("glass", 5)
    br_lo, br_mid, br_hi = rc("yellow", 2), rc("yellow", 4), rc("cream", 5)
    wh = rc("white", 6)

    # Top cantilevered glazed canopy plane (y=5..10)
    _fill(im, 3, 5, 45, 10, g3)
    _fill(im, 4, 5, 44, 6, st5)  # sunlit rear wall flashing
    _fill(im, 2, 6, 46, 10, g4)
    # Steel structural glass mullions across top plane
    for x in range(5, 44, 6):
        _fill(im, x, 6, x + 1, 10, st2)
        _fill(im, x + 1, 6, x + 2, 10, g5)

    # Angled brushed-steel tension tie-rods anchored into wall above (y=2..6)
    for rx in (9, 23, 37):
        _fill(im, rx, 2, rx + 2, 6, st3)
        _set(im, rx, 2, st5)
        _set(im, rx + 1, 3, st1)

    # Front brushed-brass & navy luxury hotel marquee fascia (y=10..13)
    _fill(im, 1, 10, 47, 13, br_mid)
    _fill(im, 1, 10, 47, 11, br_hi)
    _fill(im, 1, 12, 47, 13, br_lo)
    # Centered dark-navy nameplate inlay with crisp gold-white crest bar
    _fill(im, 16, 10, 32, 13, nv2)
    _fill(im, 17, 11, 31, 12, br_hi)
    _fill(im, 21, 11, 27, 12, wh)

    # Recessed soffit shadow with warm European architectural downlights (y=13..15)
    _fill(im, 2, 13, 46, 15, nv1)
    for lx in (6, 12, 18, 24, 30, 36, 42):
        _fill(im, lx, 13, lx + 2, 14, br_hi)
        _set(im, lx, 14, wh)
    return im


def make_m050_crown_la_defense_3x2() -> Image.Image:
    """48x32 Canary Wharf / Frankfurt / La Défense pyramidal glass-and-steel tower crown.

    Strictly single 8-connected component, grounded cleanly onto >=2 solid roof rows.
    """
    im = Image.new("RGBA", (48, 32), TRANSPARENT)
    st1, st2, st3, st4, st5 = (
        rc("steel", 1), rc("steel", 2), rc("steel", 3), rc("steel", 4), rc("steel", 5),
    )
    cw4, cw5 = rc("coolwhite", 4), rc("coolwhite", 5)
    g2, g3, g4, g5, g6 = (
        rc("glass", 2), rc("glass", 3), rc("glass", 4), rc("glass", 5), rc("glass", 6),
    )
    bl2, bl3 = rc("blue", 2), rc("blue", 3)
    rd4, rd5 = rc("red", 4), rc("aka", 5)
    wh = rc("white", 6)

    # Tier 1: Grounded architectural mechanical & sky-lobby lantern drum (x=4..44, y=21..32)
    _fill(im, 4, 21, 44, 31, st2)
    _fill(im, 4, 21, 44, 22, cw5)
    _fill(im, 4, 22, 44, 23, st4)
    _fill(im, 4, 30, 44, 31, st1)
    _fill(im, 5, 31, 43, 32, st2)  # grounded contact rim

    # Illuminated glazed fins across Tier 1
    _fill(im, 6, 23, 42, 30, bl2)
    _fill(im, 6, 23, 42, 26, g3)
    for x in range(8, 41, 4):
        _fill(im, x, 22, x + 1, 30, st1)
        _fill(im, x + 1, 22, x + 2, 30, cw4)
        _set(im, x + 2, 24, g5)

    # Tier 2: Iconic Canary Wharf / Frankfurt stepped faceted glass pyramid (y=8..21)
    # Drawn as smooth tapering horizontal slices so the pyramid reads crisp & 8-connected
    for dy in range(13):
        y = 20 - dy
        inset = 7 + dy  # x goes from 7..41 at y=20 up to 19..29 at y=8
        x0, x1 = inset, 48 - inset
        # Steel outer sloping hip edges
        _fill(im, x0, y, x1, y + 1, g3 if dy < 6 else g4)
        _set(im, x0, y, cw5)
        _set(im, x0 + 1, y, st4)
        _set(im, x1 - 1, y, st2)
        _set(im, x1 - 2, y, st3)
        # Diagonal sky sheen & sunlit vertical glass ribs
        for x in range(x0 + 2, x1 - 2):
            if x == 23 or x == 24:
                _set(im, x, y, cw5 if x == 23 else st4)
            elif (x - 24) % 4 == 0:
                _set(im, x, y, st3)
            elif (x + y) % 7 in (0, 1):
                _set(im, x, y, g6 if dy >= 5 else g5)
            elif dy % 3 == 0:
                _set(im, x, y, bl3)

    # Tier 3: Pyramid apex finial lantern (x=20..28, y=5..8)
    _fill(im, 20, 6, 28, 8, st4)
    _fill(im, 21, 5, 27, 8, g5)
    _fill(im, 22, 5, 26, 6, wh)
    _fill(im, 23, 5, 25, 8, cw5)

    # Central steel spire mast + red European aviation warning beacon (x=23..25, y=1..5)
    _fill(im, 23, 2, 25, 5, st4)
    _fill(im, 24, 2, 25, 5, cw5)
    _fill(im, 22, 4, 26, 5, st3)
    _fill(im, 23, 1, 25, 3, rd4)
    _set(im, 23, 1, rd5)
    _set(im, 24, 1, wh)
    return im


def build_bespoke_parts() -> list[str]:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    builders = {
        "m050_door_euro_revolving_3x1": make_m050_door_euro_revolving_3x1,
        "m050_win_canary_curtain_2x1": make_m050_win_canary_curtain_2x1,
        "m050_win_timber_glass_2x1": make_m050_win_timber_glass_2x1,
        "m050_prop_atrium_barrel_3x1": make_m050_prop_atrium_barrel_3x1,
        "m050_prop_euro_canopy_3x1": make_m050_prop_euro_canopy_3x1,
        "m050_crown_la_defense_3x2": make_m050_crown_la_defense_3x2,
    }
    created: list[str] = []
    for pid, fn in builders.items():
        im = fn()
        save_modern_part(im, PARTS_DIR / f"{pid}.png", check_dark0=True)
        created.append(pid)
    return created


# ---------------------------------------------------------------------------
# Compact Macro Helpers for Clean 2-Layer Recipes
# ---------------------------------------------------------------------------

def deck(prefix: str, x: int, y: int, w: int, h: int) -> dict[str, Any]:
    assert h >= 2 and w >= 2, f"deck {prefix} must be >= 2x2, got {w}x{h}"
    return {
        "macro": "deck_9slice",
        "x": x, "y": y, "w": w, "h": h,
        "nw": f"{prefix}_nw", "n": f"{prefix}_n", "ne": f"{prefix}_ne",
        "w_edge": f"{prefix}_w", "e_edge": f"{prefix}_e",
        "center": [f"{prefix}_cA", f"{prefix}_cB"],
        "sw": f"{prefix}_sw", "s": f"{prefix}_s", "se": f"{prefix}_se",
    }


def sloped_roof(prefix: str, x: int, y: int, w: int, rows: int = 3) -> list[dict[str, Any]]:
    assert rows >= 2 and w >= 3
    ops: list[dict[str, Any]] = [
        {"macro": "wall_span", "x": x, "y": y, "w": w,
         "left": f"{prefix}_ridge_l", "mids": [f"{prefix}_ridge_m"], "right": f"{prefix}_ridge_r"},
    ]
    for ry in range(y + 1, y + rows - 1):
        ops.append({
            "macro": "wall_span", "x": x, "y": ry, "w": w,
            "left": f"{prefix}_slope_l", "mids": [f"{prefix}_slope_mA", f"{prefix}_slope_mB"],
            "right": f"{prefix}_slope_r",
        })
    ops.append({
        "macro": "wall_span", "x": x, "y": y + rows - 1, "w": w,
        "left": f"{prefix}_eave_l", "mids": [f"{prefix}_eave_m"], "right": f"{prefix}_eave_r",
    })
    return ops


def walls(prefix: str, x: int, y0: int, y1_excl: int, w: int, *, gf_rows: int = 1) -> list[dict[str, Any]]:
    ops: list[dict[str, Any]] = []
    gf_start = max(y0, y1_excl - gf_rows)
    for y in range(y0, y1_excl):
        if y >= gf_start:
            ops.append({
                "macro": "wall_span", "x": x, "y": y, "w": w,
                "left": f"{prefix}_gf_l", "mids": [f"{prefix}_gf_m"], "right": f"{prefix}_gf_r",
            })
        else:
            ops.append({
                "macro": "wall_span", "x": x, "y": y, "w": w,
                "left": f"{prefix}_l", "mids": [f"{prefix}_mA", f"{prefix}_mB"], "right": f"{prefix}_r",
            })
    return ops


def p(part: str, x: int, y: int) -> dict[str, Any]:
    return {"part": part, "x": x, "y": y}


def win_row_2x1(part: str, xs: list[int], ys: list[int]) -> list[dict[str, Any]]:
    return [p(part, x, y) for y in ys for x in xs]


def win_grid(part: str, xs: list[int], ys: list[int], *, lit_part: str | None = None) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for y in ys:
        for x in xs:
            use_lit = lit_part is not None and ((x * 3 + y * 5) % 4 == 0)
            out.append(p(lit_part if use_lit else part, x, y))
    return out


# ---------------------------------------------------------------------------
# 20 Distinct Modern European Office, Mall, Hotel & CBD Tower Buildings
# ---------------------------------------------------------------------------

def build_20_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Frankfurt glass banking tower (11x14)
    buildings.append({
        "id": "m050_frankfurt_banking_tower",
        "nameKo": "프랑크푸르트 유리 금융 타워",
        "nameEn": "Frankfurt Glass Banking Tower",
        "category": "office",
        "style": "eu",
        "interior": "office",
        "width": 11,
        "height": 14,
        "tags": ["프랑크푸르트", "은행", "금융", "타워", "오피스", "frankfurt", "banking", "tower", "glass", "finance"],
        "doorEvents": [{"x": 4, "y": 13, "w": 3, "h": 1}],
        "stamps": [
            # Main 11w banking shaft with 2-row shoulder deck at y=4..5
            deck("gl_deck_steel", 0, 4, 11, 2),
            *walls("gl_wall_glass_dubai", 0, 6, 12, 11, gf_rows=0),
            *walls("gl_wall_civic_white", 0, 12, 14, 11, gf_rows=2),
            # Setback 7w upper trading crown shaft (x=2..8, y=0..5)
            deck("gl_deck_steel", 2, 0, 7, 3),
            *walls("gl_wall_glass_dubai", 2, 3, 6, 7, gf_rows=0),
            # Upper shaft steel-glass bays
            *win_row_2x1("m050_win_canary_curtain_2x1", [3, 6], [3, 4, 5]),
            # Main shaft curtain wall + executive ribbon band
            *win_grid("gl_win_ribbon", [1, 2, 3, 4, 5, 6, 7, 8, 9], [6]),
            *win_row_2x1("m050_win_canary_curtain_2x1", [1, 4, 8], [7, 8, 9, 10, 11]),
            *win_grid("gl_win_ribbon", [6, 7], [7, 8, 9, 10, 11]),
            # Grand stone podium lobby
            p("m050_prop_euro_canopy_3x1", 4, 12),
            p("m050_door_euro_revolving_3x1", 4, 13),
            p("eu_win_shop_2x1", 1, 13),
            p("eu_win_shop_2x1", 8, 13),
            p("gl_sign_civic_2x1", 1, 12),
            p("gl_sign_civic_2x1", 8, 12),
            # Grounded pyramidal tower crown & rooftop mechanicals
            p("m050_crown_la_defense_3x2", 4, 0),
            p("gl_prop_hvac", 3, 1),
            p("gl_prop_antenna", 7, 1),
            p("gl_prop_hvac", 1, 4),
            p("gl_prop_hvac", 9, 4),
        ],
    })

    # 2. London steel-and-glass financial office (10x13)
    buildings.append({
        "id": "m050_london_canary_office",
        "nameKo": "런던 카나리워프 금융 오피스",
        "nameEn": "London Steel-and-Glass Financial Office",
        "category": "office",
        "style": "eu",
        "interior": "office",
        "width": 10,
        "height": 13,
        "tags": ["런던", "카나리워프", "금융", "강철유리", "오피스", "london", "canary-wharf", "financial", "steel", "office"],
        "doorEvents": [{"x": 3, "y": 12, "w": 3, "h": 1}],
        "stamps": [
            deck("gl_deck_steel", 0, 0, 10, 3),
            *walls("gl_wall_glass_dubai", 0, 3, 11, 10, gf_rows=0),
            *walls("eu_wall_haussmann", 0, 11, 13, 10, gf_rows=2),
            # Crisp steel-mullion curtain wall rhythm
            *win_grid("gl_win_ribbon", [1, 2, 3, 4, 5, 6, 7, 8], [3, 10]),
            *win_row_2x1("m050_win_canary_curtain_2x1", [1, 4, 7], [4, 5, 6, 7, 8, 9]),
            # Ground floor Canary Wharf arcade lobby
            p("m050_prop_euro_canopy_3x1", 3, 11),
            p("m050_door_euro_revolving_3x1", 3, 12),
            p("eu_win_shop_2x1", 1, 12),
            p("eu_win_shop_2x1", 7, 12),
            p("eu_win_arched", 1, 11),
            p("eu_win_arched", 2, 11),
            p("eu_win_arched", 7, 11),
            p("eu_win_arched", 8, 11),
            # Grounded Canary Wharf pyramidal crown + satellite link
            p("m050_crown_la_defense_3x2", 3, 0),
            p("gl_prop_hvac", 1, 1),
            p("gl_prop_sat_dish", 7, 1),
            p("gl_prop_antenna", 8, 1),
        ],
    })

    # 3. La Défense sleek corporate cube (12x11)
    buildings.append({
        "id": "m050_ladefense_corporate_cube",
        "nameKo": "파리 라데팡스 모던 큐브 사옥",
        "nameEn": "La Défense Sleek Corporate Cube",
        "category": "office",
        "style": "eu",
        "interior": "office",
        "width": 12,
        "height": 11,
        "tags": ["파리", "라데팡스", "큐브", "본사", "현대오피스", "paris", "la-defense", "corporate", "cube", "hq"],
        "doorEvents": [{"x": 5, "y": 10, "w": 2, "h": 1}],
        "stamps": [
            deck("eu_deck_zinc", 0, 0, 12, 3),
            # White architectural stone outer frame + recessed 8w glass curtain core
            *walls("gl_wall_civic_white", 0, 3, 11, 12, gf_rows=1),
            *walls("gl_wall_glass_dubai", 2, 3, 9, 8, gf_rows=0),
            # Central glass grid + corner vertical ribbon vents
            *win_row_2x1("m050_win_canary_curtain_2x1", [2, 5, 8], [3, 4, 5, 6, 7, 8]),
            *win_grid("gl_win_ribbon", [1, 10], [4, 5, 6, 7, 8]),
            # Grand recessed corporate entry plinth
            p("gl_door_civic_2x1", 5, 10),
            p("gl_sign_civic_2x1", 5, 9),
            p("eu_win_shop_2x1", 2, 10),
            p("eu_win_shop_2x1", 8, 10),
            p("gl_win_ribbon", 1, 9),
            p("gl_win_ribbon", 10, 9),
            # Grounded executive helipad & rooftop mechanicals on y=0..2
            p("gl_prop_helipad_3x3", 4, 0),
            p("eu_prop_solar_2x1", 1, 1),
            p("eu_prop_solar_2x1", 9, 1),
            p("gl_prop_hvac", 8, 0),
        ],
    })

    # 4. European luxury department store (13x11)
    buildings.append({
        "id": "m050_eu_luxury_dept_store",
        "nameKo": "유럽 명품 백화점 본점",
        "nameEn": "European Luxury Department Store",
        "category": "commercial",
        "style": "eu",
        "interior": "shop",
        "width": 13,
        "height": 11,
        "tags": ["백화점", "명품", "쇼핑", "파리", "런던", "department-store", "luxury", "mall", "shopping", "haussmann"],
        "doorEvents": [{"x": 5, "y": 10, "w": 3, "h": 1}],
        "stamps": [
            # Classic Parisian mansard roof (3 rows) with central glass barrel atrium
            *sloped_roof("eu_roof_mansard", 0, 0, 13, rows=3),
            *walls("eu_wall_haussmann", 0, 3, 11, 13, gf_rows=2),
            # Mansard dormers & central vaulted skylight grounded on solid roof rows
            p("m050_prop_atrium_barrel_3x1", 5, 1),
            p("eu_win_dormer", 2, 1),
            p("eu_win_dormer", 10, 1),
            # Grand arched & French balcony shopping floors
            *win_grid("eu_win_french_balc", [1, 3, 5, 7, 9, 11], [3, 5, 7]),
            *win_grid("eu_win_arched", [2, 4, 6, 8, 10], [4, 6, 8]),
            # Ground floor haute boutique display windows + grand brass revolving portal
            p("m050_prop_euro_canopy_3x1", 5, 9),
            p("m050_door_euro_revolving_3x1", 5, 10),
            p("eu_win_shop_2x1", 1, 10),
            p("eu_win_shop_2x1", 3, 10),
            p("eu_win_shop_2x1", 8, 10),
            p("eu_win_shop_2x1", 10, 10),
            p("eu_awning_cafe_2x1", 1, 9),
            p("eu_awning_cafe_2x1", 10, 9),
        ],
    })

    # 5. Modern 5-star business hotel (11x12)
    buildings.append({
        "id": "m050_eu_5star_hotel",
        "nameKo": "유럽 5성급 비즈니스 호텔",
        "nameEn": "Modern 5-Star Business Hotel",
        "category": "hotel",
        "style": "eu",
        "interior": "hotel",
        "width": 11,
        "height": 12,
        "tags": ["호텔", "5성급", "비즈니스호텔", "숙박", "유럽", "hotel", "5-star", "business-hotel", "luxury"],
        "doorEvents": [{"x": 4, "y": 11, "w": 3, "h": 1}],
        "stamps": [
            # Full 11w limestone grand lobby podium with 2-row zinc terrace at y=8..9
            deck("eu_deck_zinc", 0, 8, 11, 2),
            *walls("eu_wall_haussmann", 0, 10, 12, 11, gf_rows=2),
            # Setback 9w modern guestroom tower (x=1..9, y=0..9)
            deck("eu_deck_zinc", 1, 0, 9, 3),
            *walls("eu_wall_nordic", 1, 3, 10, 9, gf_rows=0),
            # Guestroom bays: warm timber-glass suites + French balconies
            *win_row_2x1("m050_win_timber_glass_2x1", [2, 7], [3, 4, 5, 6, 7, 8]),
            *win_grid("eu_win_french_balc", [4, 5, 6], [3, 5, 7]),
            *win_grid("eu_win_casement_lit", [4, 5, 6], [4, 6, 8]),
            # Grand 5-star porte-cochere lobby
            p("m050_prop_euro_canopy_3x1", 4, 10),
            p("m050_door_euro_revolving_3x1", 4, 11),
            p("eu_win_shop_2x1", 1, 11),
            p("eu_win_shop_2x1", 8, 11),
            p("eu_win_arched", 1, 10),
            p("eu_win_arched", 2, 10),
            p("eu_win_arched", 8, 10),
            p("eu_win_arched", 9, 10),
            # Rooftop executive lounge penthouse & skylight (grounded on x=1..9, y=0..2)
            p("gl_prop_penthouse_2x2", 4, 0),
            p("eu_prop_skylight_2x1", 2, 1),
            p("eu_prop_skylight_2x1", 7, 1),
            p("eu_prop_flowerbox_1x1", 2, 0),
            p("eu_prop_flowerbox_1x1", 8, 0),
        ],
    })

    # 6. Stone-base & glass-top heritage renovation office (10x12)
    buildings.append({
        "id": "m050_heritage_glass_renovation",
        "nameKo": "석조 기단·유리 증축 리노베이션 사옥",
        "nameEn": "Stone-Base & Glass-Top Heritage Renovation Office",
        "category": "office",
        "style": "eu",
        "interior": "office",
        "width": 10,
        "height": 12,
        "tags": ["리노베이션", "석조", "유리증축", "오피스", "헤리티지", "heritage", "renovation", "adaptive-reuse", "office"],
        "doorEvents": [{"x": 4, "y": 11, "w": 2, "h": 1}],
        "stamps": [
            # Upper contemporary glass extension (y=0..6)
            deck("gl_deck_steel", 0, 0, 10, 3),
            *walls("gl_wall_glass_dubai", 0, 3, 7, 10, gf_rows=0),
            # Preserved 19th-century European stone lower block (y=7..11)
            *walls("eu_wall_haussmann", 0, 7, 12, 10, gf_rows=2),
            # Modern curtain glass on top 4 floors
            *win_row_2x1("m050_win_canary_curtain_2x1", [1, 4, 7], [3, 4, 5]),
            *win_grid("gl_win_ribbon", [1, 2, 3, 4, 5, 6, 7, 8], [6]),
            # Heritage arched & shuttered limestone facade below
            *win_grid("eu_win_arched", [1, 2, 4, 5, 7, 8], [7, 9]),
            *win_grid("eu_win_french_balc", [1, 3, 6, 8], [8]),
            # Classical stone portal & display bays
            p("eu_door_haussmann_2x1", 4, 11),
            p("gl_sign_civic_2x1", 4, 10),
            p("eu_win_shop_2x1", 1, 11),
            p("eu_win_shop_2x1", 7, 11),
            # Rooftop glass atrium & solar array (grounded cleanly inside y=1 deck interior)
            p("m050_prop_atrium_barrel_3x1", 3, 1),
            p("eu_prop_solar_2x1", 7, 1),
            p("gl_prop_hvac", 1, 1),
        ],
    })

    # 7. Milan fashion-house flagship building (9x11)
    buildings.append({
        "id": "m050_milan_fashion_flagship",
        "nameKo": "밀라노 패션하우스 플래그십 빌딩",
        "nameEn": "Milan Fashion-House Flagship Building",
        "category": "commercial",
        "style": "eu",
        "interior": "shop",
        "width": 9,
        "height": 11,
        "tags": ["밀라노", "패션", "명품", "플래그십", "부티크", "milan", "fashion", "flagship", "boutique", "luxury"],
        "doorEvents": [{"x": 3, "y": 10, "w": 3, "h": 1}],
        "stamps": [
            # Milanese rooftop terrace deck (3 rows)
            deck("eu_deck_terra", 0, 0, 9, 3),
            *walls("eu_wall_ochre", 0, 3, 8, 9, gf_rows=0),
            *walls("eu_wall_haussmann", 0, 8, 11, 9, gf_rows=2),
            # Couture showroom & atelier upper floors
            *win_grid("eu_win_french_balc", [1, 3, 5, 7], [3, 5, 7]),
            *win_grid("eu_win_arched", [2, 4, 6], [4, 6], lit_part="eu_win_casement_lit"),
            # Luxury ground-floor boutique window wall + revolving portal
            p("m050_prop_euro_canopy_3x1", 3, 9),
            p("m050_door_euro_revolving_3x1", 3, 10),
            p("eu_win_shop_2x1", 1, 10),
            p("eu_win_shop_2x1", 6, 10),
            p("eu_win_arched", 1, 8),
            p("eu_win_arched", 4, 8),
            p("eu_win_arched", 7, 8),
            # Milanese terracotta penthouse rooftop garden & skylight
            p("eu_prop_skylight_2x1", 3, 1),
            p("eu_prop_flowerbox_1x1", 1, 1),
            p("eu_prop_flowerbox_1x1", 6, 1),
            p("eu_prop_flowerbox_1x1", 7, 1),
            p("gl_prop_hvac", 1, 0),
        ],
    })

    # 8. European tech-hub glass midrise (11x9)
    buildings.append({
        "id": "m050_eu_tech_hub_midrise",
        "nameKo": "유럽 테크허브 유리 미드라이즈",
        "nameEn": "European Tech-Hub Glass Midrise",
        "category": "office",
        "style": "eu",
        "interior": "office",
        "width": 11,
        "height": 9,
        "tags": ["테크허브", "IT", "미드라이즈", "유럽오피스", "베를린", "암스테르담", "tech-hub", "glass", "midrise", "office"],
        "doorEvents": [{"x": 4, "y": 8, "w": 2, "h": 1}],
        "stamps": [
            deck("gl_deck_conc", 0, 0, 11, 3),
            *walls("eu_wall_nordic", 0, 3, 9, 11, gf_rows=1),
            *walls("gl_wall_glass_dubai", 3, 3, 8, 5, gf_rows=0),
            # Wide horizontal glass midrise rhythm
            *win_row_2x1("m050_win_canary_curtain_2x1", [1, 4, 8], [3, 4, 5, 6]),
            *win_grid("gl_win_ribbon", [3, 6, 7], [3, 4, 5, 6]),
            # Ground floor modern tech lobby
            p("gl_door_terminal_2x1", 4, 8),
            p("gl_awning_teal_2x1", 4, 7),
            p("gl_win_shop_2x1", 1, 8),
            p("gl_win_shop_2x1", 7, 8),
            p("gl_sign_civic_2x1", 1, 7),
            p("gl_sign_civic_2x1", 7, 7),
            # Rooftop vaulted skylight & clean solar panels (seated inside y=1 deck interior)
            p("m050_prop_atrium_barrel_3x1", 4, 1),
            p("eu_prop_solar_2x1", 1, 1),
            p("eu_prop_solar_2x1", 8, 1),
            p("gl_prop_sat_dish", 7, 1),
            p("gl_prop_hvac", 3, 1),
        ],
    })

    # 9. Rooftop-garden green office block (11x10)
    buildings.append({
        "id": "m050_rooftop_garden_office",
        "nameKo": "루프탑 가든 친환경 유럽 오피스",
        "nameEn": "Rooftop-Garden Green Office Block",
        "category": "office",
        "style": "eu",
        "interior": "office",
        "width": 11,
        "height": 10,
        "tags": ["친환경", "루프탑가든", "그린오피스", "ESG", "코펜하겐", "rooftop-garden", "green-office", "eco", "biophilic"],
        "doorEvents": [{"x": 4, "y": 9, "w": 2, "h": 1}],
        "stamps": [
            # Full 11w lower wing with 2-row planted terrace at y=4..5
            deck("eu_deck_nordic", 0, 4, 11, 2),
            *walls("eu_wall_nordic", 0, 6, 10, 11, gf_rows=1),
            # Left 7w upper eco-office block (x=0..6, y=0..5) with 3-row green roof
            deck("eu_deck_nordic", 0, 0, 7, 3),
            *walls("eu_wall_nordic", 0, 3, 6, 7, gf_rows=0),
            # Timber-glass biophilic glazing across both tiers
            *win_row_2x1("m050_win_timber_glass_2x1", [1, 4], [3, 4]),
            *win_grid("eu_win_french_balc", [1, 3, 5], [5]),
            *win_row_2x1("m050_win_timber_glass_2x1", [1, 4, 8], [6, 7]),
            *win_grid("eu_win_casement_lit", [6, 7], [6, 7]),
            # Ground floor daylight atrium entrance
            p("eu_door_glass_2x1", 4, 9),
            p("gl_awning_teal_2x1", 4, 8),
            p("eu_win_shop_2x1", 1, 9),
            p("eu_win_shop_2x1", 7, 9),
            p("eu_prop_flowerbox_1x1", 1, 8),
            p("eu_prop_flowerbox_1x1", 8, 8),
            # Grounded rooftop garden planters, skylight & solar inside deck interiors
            p("eu_prop_skylight_2x1", 1, 1),
            p("eu_prop_solar_2x1", 4, 1),
            p("eu_prop_flowerbox_1x1", 3, 1),
            p("eu_prop_flowerbox_1x1", 7, 4),
            p("eu_prop_flowerbox_1x1", 8, 4),
            p("eu_prop_flowerbox_1x1", 9, 4),
        ],
    })

    # 10. Modern urban residential tower (8x13)
    buildings.append({
        "id": "m050_eu_urban_res_tower",
        "nameKo": "유럽 모던 도심 주거 타워",
        "nameEn": "Modern Urban Residential Tower",
        "category": "residential",
        "style": "eu",
        "interior": "apartment",
        "width": 8,
        "height": 13,
        "tags": ["주거타워", "아파트", "유럽주거", "도심", "고층주거", "residential", "tower", "apartment", "urban"],
        "doorEvents": [{"x": 1, "y": 12, "w": 1, "h": 1}, {"x": 4, "y": 12, "w": 2, "h": 1}],
        "stamps": [
            deck("eu_deck_zinc", 0, 0, 8, 3),
            *walls("eu_wall_nordic", 0, 3, 11, 8, gf_rows=0),
            *walls("eu_wall_victorian", 0, 11, 13, 8, gf_rows=2),
            # Alternating residential French balconies, warm loggias & lit casements
            *win_row_2x1("m050_win_timber_glass_2x1", [1, 5], [3, 5, 7, 9]),
            *win_grid("eu_win_french_balc", [3, 4], [3, 5, 7, 9]),
            *win_grid("eu_win_casement", [1, 2, 3, 4, 5, 6], [4, 6, 8, 10], lit_part="eu_win_casement_lit"),
            # Ground floor residential entry + street cafe/lobby
            p("gl_door_apt_1x1", 1, 12),
            p("eu_door_glass_2x1", 4, 12),
            p("eu_awning_bistro_2x1", 4, 11),
            p("eu_win_casement_lit", 2, 12),
            p("eu_win_casement_lit", 6, 12),
            # Rooftop elevator penthouse & antenna
            p("gl_prop_penthouse_2x2", 3, 0),
            p("gl_prop_hvac", 1, 1),
            p("gl_prop_antenna", 6, 1),
        ],
    })

    # 11. International media & newsroom HQ (12x11)
    buildings.append({
        "id": "m050_eu_media_newsroom_hq",
        "nameKo": "국제 방송·뉴스룸 미디어 본사",
        "nameEn": "International Media & Newsroom HQ",
        "category": "office",
        "style": "eu",
        "interior": "office",
        "width": 12,
        "height": 11,
        "tags": ["방송국", "미디어", "뉴스룸", "언론사", "본사", "media", "newsroom", "broadcast", "hq", "press"],
        "doorEvents": [{"x": 2, "y": 10, "w": 2, "h": 1}, {"x": 8, "y": 10, "w": 2, "h": 1}],
        "stamps": [
            deck("gl_deck_steel", 0, 0, 12, 3),
            *walls("gl_wall_industrial", 0, 3, 9, 12, gf_rows=0),
            *walls("gl_wall_glass_dubai", 3, 3, 9, 6, gf_rows=0),
            *walls("gl_wall_civic_white", 0, 9, 11, 12, gf_rows=2),
            # Newsroom glass atrium + studio broadcast bay windows
            *win_row_2x1("m050_win_canary_curtain_2x1", [4, 6], [3, 4, 5, 6, 7]),
            *win_row_2x1("gl_win_factory_2x1", [1, 9], [4, 6, 8]),
            *win_grid("gl_win_ribbon", [1, 2, 9, 10], [3, 5, 7]),
            p("gl_sign_civic_2x1", 5, 8),
            # Twin press & studio entrances + glass broadcast lobby showcase
            p("gl_door_terminal_2x1", 2, 10),
            p("gl_door_terminal_2x1", 8, 10),
            p("gl_awning_blue_2x1", 2, 9),
            p("gl_awning_blue_2x1", 8, 9),
            p("gl_win_shop_2x1", 5, 10),
            # Broadcast rooftop dishes, antennas & studio penthouse (all grounded on y=0..2)
            p("gl_prop_penthouse_2x2", 5, 0),
            p("gl_prop_sat_dish", 2, 1),
            p("gl_prop_sat_dish", 9, 1),
            p("gl_prop_antenna", 3, 0),
            p("gl_prop_antenna", 8, 0),
            p("gl_prop_hvac", 1, 1),
            p("gl_prop_hvac", 10, 1),
        ],
    })

    # 12. Glass atrium shopping galleria (14x9)
    buildings.append({
        "id": "m050_eu_glass_galleria",
        "nameKo": "유리 아트리움 쇼핑 갤러리아",
        "nameEn": "Glass Atrium Shopping Galleria",
        "category": "commercial",
        "style": "eu",
        "interior": "shop",
        "width": 14,
        "height": 9,
        "tags": ["갤러리아", "쇼핑몰", "아트리움", "아케이드", "유럽몰", "galleria", "shopping", "mall", "atrium", "glass"],
        "doorEvents": [
            {"x": 2, "y": 8, "w": 2, "h": 1},
            {"x": 6, "y": 8, "w": 2, "h": 1},
            {"x": 10, "y": 8, "w": 2, "h": 1},
        ],
        "stamps": [
            deck("eu_deck_zinc", 0, 0, 14, 3),
            *walls("eu_wall_haussmann", 0, 3, 9, 14, gf_rows=2),
            # Central 6w glazed galleria court (x=4..9)
            *walls("gl_wall_glass_dubai", 4, 3, 7, 6, gf_rows=0),
            # Twin barrel-vault glass atrium skylights spanning central roof interior (y=1)
            p("m050_prop_atrium_barrel_3x1", 4, 1),
            p("m050_prop_atrium_barrel_3x1", 7, 1),
            p("eu_prop_skylight_2x1", 1, 1),
            p("eu_prop_skylight_2x1", 11, 1),
            # Upper galleria arched wings & sunlit glass court
            *win_row_2x1("m050_win_canary_curtain_2x1", [4, 6, 8], [3, 4, 5]),
            *win_grid("eu_win_arched", [1, 2, 11, 12], [3, 5]),
            *win_grid("eu_win_french_balc", [1, 2, 11, 12], [4, 6]),
            p("gl_sign_civic_2x1", 6, 6),
            # Grand triple-arcade galleria entrances & display windows
            p("eu_door_haussmann_2x1", 2, 8),
            p("eu_door_glass_2x1", 6, 8),
            p("eu_door_haussmann_2x1", 10, 8),
            p("eu_win_shop_2x1", 4, 8),
            p("eu_win_shop_2x1", 8, 8),
            p("eu_awning_cafe_2x1", 2, 7),
            p("gl_awning_blue_2x1", 6, 7),
            p("eu_awning_cafe_2x1", 10, 7),
        ],
    })

    # 13. Sleek timber-glass hybrid office (10x10)
    buildings.append({
        "id": "m050_timber_glass_hybrid_office",
        "nameKo": "목재·유리 하이브리드 친환경 사옥",
        "nameEn": "Sleek Timber-Glass Hybrid Office",
        "category": "office",
        "style": "eu",
        "interior": "office",
        "width": 10,
        "height": 10,
        "tags": ["목재유리", "하이브리드", "친환경오피스", "북유럽", "오슬로", "timber", "hybrid", "glass", "nordic", "office"],
        "doorEvents": [{"x": 4, "y": 9, "w": 2, "h": 1}],
        "stamps": [
            deck("eu_deck_nordic", 0, 0, 10, 3),
            *walls("eu_wall_nordic", 0, 3, 10, 10, gf_rows=1),
            # Rhythmic timber-fin brise-soleil curtain bays on every upper floor
            *win_row_2x1("m050_win_timber_glass_2x1", [1, 4, 7], [3, 4, 5, 6, 7]),
            # Ground floor timber-and-glass showroom & entry
            p("eu_door_glass_2x1", 4, 9),
            p("gl_awning_teal_2x1", 4, 8),
            p("eu_win_shop_2x1", 1, 9),
            p("eu_win_shop_2x1", 7, 9),
            p("eu_prop_flowerbox_1x1", 1, 8),
            p("eu_prop_flowerbox_1x1", 8, 8),
            # Rooftop vaulted skylight, solar panels & planters (grounded inside y=1 deck interior)
            p("m050_prop_atrium_barrel_3x1", 3, 1),
            p("eu_prop_solar_2x1", 1, 1),
            p("eu_prop_solar_2x1", 7, 1),
            p("eu_prop_flowerbox_1x1", 6, 1),
        ],
    })

    # 14. Boutique design hotel (7x10)
    buildings.append({
        "id": "m050_eu_boutique_design_hotel",
        "nameKo": "유럽 부티크 디자인 호텔",
        "nameEn": "Boutique Design Hotel",
        "category": "hotel",
        "style": "eu",
        "interior": "hotel",
        "width": 7,
        "height": 10,
        "tags": ["부티크호텔", "디자인호텔", "소형호텔", "유럽호텔", "boutique", "design-hotel", "hotel", "urban"],
        "doorEvents": [{"x": 2, "y": 9, "w": 3, "h": 1}],
        "stamps": [
            # Classic European slate sloped roof (3 rows) with rooftop dormers
            *sloped_roof("eu_roof_slate", 0, 0, 7, rows=3),
            *walls("eu_wall_ochre", 0, 3, 8, 7, gf_rows=0),
            *walls("eu_wall_haussmann", 0, 8, 10, 7, gf_rows=2),
            p("eu_win_dormer", 2, 1),
            p("eu_win_dormer", 4, 1),
            # Design hotel warm timber-glass suites & wrought-iron balconies
            *win_row_2x1("m050_win_timber_glass_2x1", [1, 4], [4, 6]),
            *win_grid("eu_win_french_balc", [1, 3, 5], [3, 5, 7]),
            # Compact luxury revolving lobby portal + canopy
            p("m050_prop_euro_canopy_3x1", 2, 8),
            p("m050_door_euro_revolving_3x1", 2, 9),
            p("eu_win_casement_lit", 1, 9),
            p("eu_win_casement_lit", 5, 9),
        ],
    })

    # 15. European central bank hall (14x11)
    buildings.append({
        "id": "m050_eu_central_bank_hall",
        "nameKo": "유럽 중앙은행 본관",
        "nameEn": "European Central Bank Hall",
        "category": "civic",
        "style": "eu",
        "interior": "office",
        "width": 14,
        "height": 11,
        "tags": ["중앙은행", "금융기관", "본관", "유럽은행", "관공서", "central-bank", "bank", "ecb", "civic", "neoclassical"],
        "doorEvents": [
            {"x": 2, "y": 10, "w": 2, "h": 1},
            {"x": 6, "y": 10, "w": 2, "h": 1},
            {"x": 10, "y": 10, "w": 2, "h": 1},
        ],
        "stamps": [
            # Full 14w classical stone hall with 2-row zinc terraces at y=4..5
            deck("eu_deck_zinc", 0, 4, 14, 2),
            *walls("eu_wall_haussmann", 0, 6, 11, 14, gf_rows=2),
            # Recessed 10w modern upper council & glass executive pavilion (x=2..11, y=0..5)
            deck("eu_deck_zinc", 2, 0, 10, 3),
            *walls("gl_wall_civic_white", 2, 3, 6, 10, gf_rows=0),
            # Upper council glazing
            *win_row_2x1("m050_win_canary_curtain_2x1", [3, 6, 9], [3, 4]),
            *win_grid("gl_win_ribbon", [3, 4, 5, 6, 7, 8, 9, 10], [5]),
            # Classical arched bank facade
            *win_grid("eu_win_arched", [1, 2, 4, 5, 6, 7, 8, 9, 11, 12], [6, 8]),
            *win_grid("eu_win_french_balc", [1, 3, 5, 8, 10, 12], [7]),
            # Dignified triple civic portals
            p("gl_door_civic_2x1", 6, 10),
            p("gl_sign_civic_2x1", 6, 9),
            p("eu_door_haussmann_2x1", 2, 10),
            p("eu_door_haussmann_2x1", 10, 10),
            p("eu_win_shop_2x1", 4, 10),
            p("eu_win_shop_2x1", 8, 10),
            # Civic clock tower crown & flanking skylights on upper roof (x=2..11, y=0..2)
            p("eu_prop_clock_2x2", 6, 0),
            p("eu_prop_skylight_2x1", 3, 1),
            p("eu_prop_skylight_2x1", 9, 1),
            p("gl_prop_hvac", 1, 4),
            p("gl_prop_hvac", 12, 4),
        ],
    })

    # 16. Convention & trade-fair pavilion (15x8)
    buildings.append({
        "id": "m050_eu_convention_pavilion",
        "nameKo": "유럽 국제 컨벤션·박람회 파빌리온",
        "nameEn": "Convention & Trade-Fair Pavilion",
        "category": "civic",
        "style": "eu",
        "interior": "shop",
        "width": 15,
        "height": 8,
        "tags": ["컨벤션", "박람회", "전시장", "메세", "파빌리온", "convention", "trade-fair", "expo", "messe", "pavilion"],
        "doorEvents": [
            {"x": 2, "y": 7, "w": 2, "h": 1},
            {"x": 6, "y": 7, "w": 3, "h": 1},
            {"x": 11, "y": 7, "w": 2, "h": 1},
        ],
        "stamps": [
            deck("gl_deck_steel", 0, 0, 15, 3),
            *walls("gl_wall_civic_white", 0, 3, 8, 15, gf_rows=1),
            *walls("gl_wall_glass_dubai", 2, 3, 7, 11, gf_rows=0),
            # Expansive exhibition concourse glazing
            *win_row_2x1("m050_win_canary_curtain_2x1", [2, 5, 8, 11], [3, 4]),
            *win_grid("gl_win_ribbon", [1, 13], [3, 4, 5]),
            *win_row_2x1("gl_win_factory_2x1", [2, 11], [5]),
            p("gl_sign_civic_2x1", 6, 5),
            # Triple wide convention entrances
            p("m050_prop_euro_canopy_3x1", 6, 6),
            p("m050_door_euro_revolving_3x1", 6, 7),
            p("gl_door_terminal_2x1", 2, 7),
            p("gl_door_terminal_2x1", 11, 7),
            p("gl_awning_blue_2x1", 2, 6),
            p("gl_awning_blue_2x1", 11, 6),
            p("gl_win_shop_2x1", 4, 7),
            p("gl_win_shop_2x1", 9, 7),
            # Triple vaulted exhibition glass roof lanterns (grounded cleanly inside y=1 deck)
            p("m050_prop_atrium_barrel_3x1", 2, 1),
            p("m050_prop_atrium_barrel_3x1", 6, 1),
            p("m050_prop_atrium_barrel_3x1", 10, 1),
            p("gl_prop_hvac", 1, 1),
            p("gl_prop_hvac", 13, 1),
        ],
    })

    # 17. Modern startup coworking loft (9x9)
    buildings.append({
        "id": "m050_eu_coworking_loft",
        "nameKo": "유럽 스타트업 코워킹 로프트",
        "nameEn": "Modern Startup Coworking Loft",
        "category": "office",
        "style": "eu",
        "interior": "office",
        "width": 9,
        "height": 9,
        "tags": ["스타트업", "코워킹", "로프트", "쇼디치", "베를린", "startup", "coworking", "loft", "brick", "creative"],
        "doorEvents": [{"x": 2, "y": 8, "w": 2, "h": 1}],
        "stamps": [
            deck("gl_deck_conc", 0, 0, 9, 3),
            *walls("eu_wall_victorian", 0, 3, 9, 9, gf_rows=1),
            # Loft industrial factory panes + top-floor timber-glass studio
            *win_row_2x1("m050_win_timber_glass_2x1", [1, 6], [3]),
            p("eu_win_arched", 4, 3),
            *win_row_2x1("gl_win_factory_2x1", [1, 3, 6], [4, 6]),
            *win_grid("eu_win_casement", [1, 2, 4, 6, 7], [5], lit_part="eu_win_casement_lit"),
            # Street-level coworking lobby & specialty espresso bar
            p("eu_door_glass_2x1", 2, 8),
            p("eu_awning_bistro_2x1", 2, 7),
            p("eu_win_shop_2x1", 5, 8),
            p("eu_sign_bistro_2x1", 5, 7),
            # Rooftop creative conservatory, planters & brick chimney pots (inside y=1 deck)
            p("m050_prop_atrium_barrel_3x1", 3, 1),
            p("eu_prop_chimney_pots", 1, 1),
            p("eu_prop_flowerbox_1x1", 2, 1),
            p("eu_prop_flowerbox_1x1", 6, 1),
            p("gl_prop_hvac", 7, 1),
        ],
    })

    # 18. Waterfront docklands glass apartment (10x11)
    buildings.append({
        "id": "m050_docklands_glass_apt",
        "nameKo": "워터프론트 도클랜즈 유리 아파트",
        "nameEn": "Waterfront Docklands Glass Apartment",
        "category": "residential",
        "style": "eu",
        "interior": "apartment",
        "width": 10,
        "height": 11,
        "tags": ["도클랜즈", "워터프론트", "하펜시티", "유리아파트", "주상복합", "docklands", "waterfront", "apartment", "hafencity", "glass"],
        "doorEvents": [{"x": 4, "y": 10, "w": 2, "h": 1}],
        "stamps": [
            # Full 10w waterfront lower slab with 2-row steel deck terrace at y=4..5
            deck("gl_deck_steel", 0, 4, 10, 2),
            *walls("gl_wall_glass_dubai", 0, 6, 9, 10, gf_rows=0),
            *walls("eu_wall_victorian", 0, 9, 11, 10, gf_rows=2),
            # Left 6w stepped waterfront penthouse block (x=0..5, y=0..5)
            deck("eu_deck_zinc", 0, 0, 6, 3),
            *walls("gl_wall_glass_dubai", 0, 3, 6, 6, gf_rows=0),
            # Panoramic waterfront windows & timber-glass penthouse loggias
            *win_row_2x1("m050_win_timber_glass_2x1", [1, 3], [3, 4]),
            *win_grid("eu_win_french_balc", [1, 2, 4], [5]),
            *win_row_2x1("m050_win_canary_curtain_2x1", [1, 4, 7], [6, 7]),
            *win_grid("eu_win_french_balc", [1, 3, 6, 8], [8]),
            # Ground-floor HafenCity brick arcade & waterfront entrance
            p("eu_door_glass_2x1", 4, 10),
            p("gl_awning_blue_2x1", 4, 9),
            p("eu_win_shop_2x1", 1, 10),
            p("eu_win_shop_2x1", 7, 10),
            # Rooftop solar & planted waterfront deck terrace (inside y=1 deck)
            p("eu_prop_solar_2x1", 2, 1),
            p("gl_prop_hvac", 1, 1),
            p("eu_prop_flowerbox_1x1", 4, 1),
            p("eu_prop_flowerbox_1x1", 7, 4),
            p("eu_prop_flowerbox_1x1", 8, 4),
        ],
    })

    # 19. Twin-wing corporate campus (15x10)
    buildings.append({
        "id": "m050_eu_twin_wing_campus",
        "nameKo": "트윈윙 유럽 글로벌 기업 캠퍼스",
        "nameEn": "Twin-Wing Corporate Campus",
        "category": "office",
        "style": "eu",
        "interior": "office",
        "width": 15,
        "height": 10,
        "tags": ["기업캠퍼스", "트윈윙", "본사", "사옥", "유럽기업", "twin-wing", "corporate", "campus", "hq", "office"],
        "doorEvents": [
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 6, "y": 9, "w": 3, "h": 1},
            {"x": 12, "y": 9, "w": 2, "h": 1},
        ],
        "stamps": [
            # Central 15w connecting glass atrium bridge with 2-row steel deck at y=4..5
            deck("gl_deck_steel", 0, 4, 15, 2),
            *walls("gl_wall_glass_dubai", 0, 6, 10, 15, gf_rows=1),
            # Left 5w executive wing (x=0..4, y=0..9)
            deck("eu_deck_zinc", 0, 0, 5, 3),
            *walls("gl_wall_civic_white", 0, 3, 10, 5, gf_rows=1),
            # Right 5w executive wing (x=10..14, y=0..9)
            deck("eu_deck_zinc", 10, 0, 5, 3),
            *walls("gl_wall_civic_white", 10, 3, 10, 5, gf_rows=1),
            # Symmetrical wing facades + central glass skybridge glazing
            *win_row_2x1("m050_win_canary_curtain_2x1", [1, 12], [3, 4, 5, 6, 7]),
            *win_grid("gl_win_ribbon", [3, 11], [3, 4, 5, 6, 7]),
            *win_row_2x1("m050_win_timber_glass_2x1", [5, 8], [6, 7]),
            p("gl_win_ribbon", 7, 6),
            p("gl_win_ribbon", 7, 7),
            # Grand central revolving portal + twin wing terminal entrances
            p("m050_prop_euro_canopy_3x1", 6, 8),
            p("m050_door_euro_revolving_3x1", 6, 9),
            p("gl_door_terminal_2x1", 1, 9),
            p("gl_door_terminal_2x1", 12, 9),
            p("gl_sign_civic_2x1", 1, 8),
            p("gl_sign_civic_2x1", 12, 8),
            # Central bridge vaulted atrium & wing rooftop solar/HVAC
            p("m050_prop_atrium_barrel_3x1", 6, 4),
            p("eu_prop_solar_2x1", 1, 1),
            p("eu_prop_solar_2x1", 12, 1),
            p("gl_prop_hvac", 3, 0),
            p("gl_prop_hvac", 11, 0),
        ],
    })

    # 20. Flagship European CBD tower (13x14)
    buildings.append({
        "id": "m050_eu_cbd_flagship_tower",
        "nameKo": "유럽 CBD 플래그십 랜드마크 타워",
        "nameEn": "Flagship European CBD Tower",
        "category": "landmark",
        "style": "eu",
        "interior": "office",
        "width": 13,
        "height": 14,
        "tags": ["유럽CBD", "플래그십", "랜드마크", "초고층타워", "카나리워프", "프랑크푸르트", "라데팡스", "landmark", "cbd", "flagship", "skyscraper"],
        "doorEvents": [
            {"x": 1, "y": 13, "w": 2, "h": 1},
            {"x": 5, "y": 13, "w": 3, "h": 1},
            {"x": 10, "y": 13, "w": 2, "h": 1},
        ],
        "stamps": [
            # Tier 1 Base Podium: 13w limestone base (y=9..13) with 2-row zinc terrace at y=9..10
            deck("eu_deck_zinc", 0, 9, 13, 2),
            *walls("eu_wall_haussmann", 0, 11, 14, 13, gf_rows=2),
            # Tier 2 Mid Tower: 9w steel-glass shaft (x=2..10, y=5..10) with 2-row steel deck at y=5..6
            deck("gl_deck_steel", 2, 5, 9, 2),
            *walls("gl_wall_glass_dubai", 2, 7, 11, 9, gf_rows=0),
            # Tier 3 Upper Landmark Shaft: 7w glass crown tower (x=3..9, y=0..6) with 3-row crown deck at y=0..2
            deck("gl_deck_steel", 3, 0, 7, 3),
            *walls("gl_wall_glass_dubai", 3, 3, 7, 7, gf_rows=0),
            # Curtain wall glazing across all three stepped tiers
            *win_row_2x1("m050_win_canary_curtain_2x1", [4, 7], [3, 4, 5]),
            *win_grid("gl_win_ribbon", [4, 5, 6, 7, 8], [6]),
            *win_row_2x1("m050_win_canary_curtain_2x1", [3, 6, 8], [7, 8, 9]),
            p("gl_win_ribbon", 5, 7),
            p("gl_win_ribbon", 5, 8),
            p("gl_win_ribbon", 5, 9),
            *win_grid("gl_win_ribbon", [3, 4, 5, 6, 7, 8, 9], [10]),
            # Classical stone grand podium & triple CBD portals
            *win_grid("eu_win_arched", [1, 2, 3, 4, 8, 9, 10, 11], [11]),
            p("m050_prop_euro_canopy_3x1", 5, 12),
            p("m050_door_euro_revolving_3x1", 5, 13),
            p("eu_door_glass_2x1", 1, 13),
            p("eu_door_glass_2x1", 10, 13),
            p("eu_win_shop_2x1", 3, 13),
            p("eu_win_shop_2x1", 8, 13),
            p("gl_sign_civic_2x1", 1, 12),
            p("gl_sign_civic_2x1", 10, 12),
            # Grounded Canary Wharf / La Défense pyramidal crown spire & setback mechanicals
            p("m050_crown_la_defense_3x2", 5, 0),
            p("gl_prop_antenna", 4, 1),
            p("gl_prop_antenna", 8, 1),
            p("gl_prop_hvac", 2, 5),
            p("gl_prop_hvac", 10, 5),
            p("gl_prop_hvac", 1, 9),
            p("gl_prop_hvac", 11, 9),
        ],
    })

    return buildings


def main() -> None:
    created_parts = build_bespoke_parts()
    print(f"[{PACK_ID}] Created {len(created_parts)} bespoke parts: {', '.join(created_parts)}")
    buildings = build_20_buildings()
    build_modern_pack(PACK_ID, PACK_CODE, REGION, PACK_TITLE, buildings)


if __name__ == "__main__":
    main()
