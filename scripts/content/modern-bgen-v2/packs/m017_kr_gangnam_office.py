"""Pack `m017_kr_gangnam_office` — Global Modern 2,000 Catalog (`modern_city`, region=`kr`).

Authors 6 bespoke Gangnam/Yeouido/Pangyo architectural 16px modular parts (`m017_*`)
and compiles 20 distinct Korean office, officetel, hotel, department store, media,
and landmark super-towers into `tiledata/modern-city/global2000/packs/m017_kr_gangnam_office/`.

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

PACK_ID = "m017_kr_gangnam_office"
PACK_CODE = "m017"
REGION = "kr"
PACK_TITLE = "한국 강남·여의도 오피스·호텔 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# 6 Bespoke Gangnam / Yeouido / Pangyo Architectural Parts (`m017_*`)
# ---------------------------------------------------------------------------

def make_m017_door_revolving_3x1() -> Image.Image:
    """48x16 luxury Gangnam hotel / corporate HQ grand revolving glass lobby entrance."""
    im = Image.new("RGBA", (48, 16), TRANSPARENT)
    st0, st1, st2, st3, st4, st5 = (
        rc("steel", 0), rc("steel", 1), rc("steel", 2),
        rc("steel", 3), rc("steel", 4), rc("steel", 5),
    )
    g0, g1, g2, g3, g4, g5 = (
        rc("glass", 0), rc("glass", 1), rc("glass", 2),
        rc("glass", 3), rc("glass", 4), rc("glass", 5),
    )
    nv0, nv1, nv2 = rc("navy", 0), rc("navy", 1), rc("navy", 2)
    br_lo, br_mid, br_hi = rc("yellow", 2), rc("yellow", 4), rc("cream", 5)
    cw3, cw4, cw5 = rc("coolwhite", 3), rc("coolwhite", 4), rc("coolwhite", 5)
    warm_hi = rc("yellow", 5)
    warm_lo = rc("orange", 3)

    # Outer architectural bronze/steel portal frame (x=2..46, y=1..16)
    _fill(im, 2, 1, 46, 16, st1)
    _fill(im, 3, 2, 45, 15, st3)
    # Brushed gold/champagne lintel trim
    _fill(im, 3, 1, 45, 2, br_hi)
    _fill(im, 3, 2, 45, 3, br_mid)
    _fill(im, 3, 3, 45, 4, br_lo)

    # Left & right flanking glass side-entry bays (x=4..14 and x=34..44)
    for bx0, bx1 in ((4, 15), (33, 44)):
        _fill(im, bx0, 4, bx1, 14, nv1)
        _fill(im, bx0 + 1, 4, bx1 - 1, 14, g2)
        # Warm lit lobby interior glow behind glass
        _fill(im, bx0 + 2, 5, bx1 - 2, 12, g3)
        _fill(im, bx0 + 3, 6, bx1 - 3, 10, warm_lo)
        _fill(im, bx0 + 4, 7, bx1 - 4, 9, warm_hi)
        # Diagonal glass reflection
        for k in range(5):
            _set(im, bx0 + 1 + k, 10 - k, g5)
            _set(im, bx0 + 2 + k, 10 - k, g4)
        # Door mullion & brass handle
        mid_x = (bx0 + bx1) // 2
        _fill(im, mid_x, 4, mid_x + 1, 14, st2)
        _fill(im, mid_x - 1, 9, mid_x, 11, br_hi)
        _fill(im, mid_x + 1, 9, mid_x + 2, 11, br_hi)

    # Central curved revolving glass drum (x=16..32)
    _fill(im, 15, 3, 33, 15, st1)
    _fill(im, 16, 4, 32, 14, nv0)
    # Curved top drum header
    _fill(im, 16, 3, 32, 5, br_mid)
    _fill(im, 18, 3, 30, 4, br_hi)
    # Left & right curved glass wings of revolving door
    _fill(im, 17, 5, 23, 14, g2)
    _fill(im, 25, 5, 31, 14, g2)
    # Warm center lobby glow behind revolving cross
    _fill(im, 20, 6, 28, 13, warm_lo)
    _fill(im, 22, 7, 26, 12, warm_hi)
    # Revolving glass cross-wings & central brass axle
    _fill(im, 23, 5, 25, 14, br_mid)
    _fill(im, 24, 5, 25, 14, br_hi)
    # Specular reflection arcs on cylindrical glass
    for k in range(6):
        _set(im, 17 + k, 11 - k, g5)
        _set(im, 25 + k, 12 - k, g4)
    # Brass push bars
    _fill(im, 18, 10, 22, 11, br_hi)
    _fill(im, 26, 10, 30, 11, br_hi)

    # Granite lobby threshold step flush at y=14..15
    _fill(im, 2, 14, 46, 15, cw5)
    _fill(im, 2, 15, 46, 16, cw3)
    _fill(im, 15, 14, 33, 15, rc("white", 5))
    return im


def make_m017_win_curtain_diag_2x1() -> Image.Image:
    """32x16 panoramic Korean skyscraper curtain-wall glass bay with diagonal sky sheen."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st0, st1, st2, st4 = rc("steel", 0), rc("steel", 1), rc("steel", 2), rc("steel", 4)
    g1, g2, g3, g4, g5 = (
        rc("glass", 1), rc("glass", 2), rc("glass", 3), rc("glass", 4), rc("glass", 5),
    )
    bl2, bl3, bl4 = rc("blue", 2), rc("blue", 3), rc("blue", 4)
    nv1 = rc("navy", 1)
    warm = rc("cream", 4)
    warm2 = rc("yellow", 4)

    # Outer sleek aluminum curtain frame
    _fill(im, 1, 1, 31, 15, st1)
    # Top spandrel shadow + crisp bottom aluminum sill highlight
    _fill(im, 1, 1, 31, 2, st0)
    _fill(im, 1, 14, 31, 15, st4)

    # Interior glass fill with subtle vertical sky gradient
    _fill(im, 2, 2, 30, 5, bl2)
    _fill(im, 2, 5, 30, 10, g2)
    _fill(im, 2, 10, 30, 14, nv1)

    # Crisp diagonal sky reflection streaks across the curtain wall
    for y in range(2, 14):
        for x in range(2, 30):
            diag = x + y
            if diag in (10, 11, 22, 23):
                _set(im, x, y, g5 if y < 8 else g4)
            elif diag in (12, 24, 32):
                _set(im, x, y, g4 if y < 9 else bl4)
            elif diag in (13, 25):
                _set(im, x, y, bl3)

    # Subtle warm interior office desk-lamp strips on lower half
    _fill(im, 4, 11, 9, 13, warm)
    _fill(im, 13, 12, 18, 13, warm2)
    _fill(im, 23, 11, 28, 13, warm)

    # Vertical anodized aluminum mullions splitting 3 sleek panes
    for mx in (11, 21):
        _fill(im, mx, 2, mx + 1, 14, st1)
        _fill(im, mx + 1, 2, mx + 2, 14, st2)
    # Horizontal mid-transom line
    _fill(im, 2, 7, 30, 8, st1)
    return im


def make_m017_sign_led_media_3x1() -> Image.Image:
    """48x16 Gangnam/COEX/K-pop HQ curved LED media facade & digital ticker panel."""
    im = Image.new("RGBA", (48, 16), TRANSPARENT)
    st0, st1, st3, st5 = rc("steel", 0), rc("steel", 1), rc("steel", 3), rc("steel", 5)
    nv0, nv1, nv2 = rc("navy", 0), rc("navy", 1), rc("navy", 2)
    cy = rc("teal", 4)
    cy_hi = rc("glass", 5)
    pk = rc("pink", 4)
    pk_hi = rc("pink", 5)
    yl = rc("yellow", 5)
    bl = rc("blue", 4)
    wh = rc("white", 5)

    # Sleek metallic bezel with top highlight and bottom drop shadow
    _fill(im, 1, 1, 47, 15, st1)
    _fill(im, 2, 1, 46, 2, st5)
    _fill(im, 2, 14, 46, 15, st0)
    # Deep LED screen matrix
    _fill(im, 2, 2, 46, 14, nv0)
    for y in range(2, 14, 2):
        _fill(im, 2, y, 46, y + 1, nv1)

    # Left glowing graphic emblem (abstract wave/play triangle)
    _fill(im, 4, 4, 11, 12, nv2)
    _fill(im, 5, 5, 10, 11, pk)
    _fill(im, 6, 6, 9, 10, pk_hi)
    _fill(im, 7, 7, 9, 9, wh)

    # Center Korean-rhythm pixel headline blocks + glowing media equalizer
    blocks = [
        (13, 4, 18, 7, cy_hi),
        (19, 4, 25, 7, wh),
        (26, 4, 31, 7, yl),
        (32, 4, 37, 7, cy),
        # Lower ticker line
        (13, 9, 16, 12, bl),
        (17, 9, 22, 12, cy),
        (23, 9, 27, 12, pk),
        (28, 9, 34, 12, cy_hi),
        (35, 9, 37, 12, yl),
    ]
    for x0, y0, x1, y1, col in blocks:
        _fill(im, x0, y0, x1, y1, col)
        # Pixel rhythm cut inside block so it reads as crisp typography/graphics
        _set(im, x0 + 1, y0 + 1, nv0)

    # Right neon equalizer bars
    eq = [(39, 8, cy), (41, 5, pk_hi), (43, 6, yl), (45, 9, bl)]
    for ex, ey_top, col in eq:
        _fill(im, ex, ey_top, ex + 1, 13, col)
        _set(im, ex, ey_top, wh)

    # Outer mounting brackets
    _fill(im, 1, 4, 2, 12, st3)
    _fill(im, 46, 4, 47, 12, st3)
    return im


def make_m017_prop_rooftop_garden_2x1() -> Image.Image:
    """32x16 Pangyo/Gangnam rooftop eco-garden planter terrace with shrubs & timber deck."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    c1, c3, c4, c5 = rc("concrete", 1), rc("concrete", 3), rc("concrete", 4), rc("concrete", 5)
    w1, w2, w3, w4 = rc("wood", 1), rc("wood", 2), rc("wood", 3), rc("wood", 4)
    f1, f2, f3, f4, f5 = (
        rc("foliage", 1), rc("foliage", 2), rc("foliage", 3), rc("foliage", 4), rc("foliage", 5),
    )
    lw3, lw4, lw5 = rc("lawn", 3), rc("lawn", 4), rc("lawn", 5)
    soil = rc("soil", 1)
    pk, yl = rc("pink", 4), rc("yellow", 5)

    # Subtle grounded contact shadow along bottom
    _fill(im, 1, 14, 31, 15, c1)

    # Left raised concrete planter bed (x=1..22, y=7..14)
    _fill(im, 1, 7, 22, 14, c3)
    _fill(im, 1, 7, 22, 8, c5)
    _fill(im, 1, 8, 22, 9, c4)
    _fill(im, 2, 8, 21, 11, soil)
    _fill(im, 1, 13, 22, 14, c1)

    # Right warm wooden terrace deck + bench (x=22..31, y=7..14)
    _fill(im, 22, 7, 31, 14, w3)
    for x in range(22, 31, 2):
        _fill(im, x, 7, x + 1, 14, w2)
    _fill(im, 22, 7, 31, 8, w4)
    _fill(im, 22, 13, 31, 14, w1)
    # Mini wood bench on terrace
    _fill(im, 24, 9, 29, 11, w4)
    _fill(im, 24, 11, 29, 12, w1)

    # Lush foliage hedge & two ornamental rooftop trees in planter
    _fill(im, 2, 5, 21, 11, f2)
    _fill(im, 3, 4, 20, 10, f3)
    # Left ornamental tree crown (x=3..10, y=1..8)
    _fill(im, 4, 2, 10, 8, f3)
    _fill(im, 5, 1, 9, 6, f4)
    _fill(im, 5, 2, 8, 4, lw5)
    _set(im, 6, 5, pk)
    _set(im, 8, 6, yl)
    # Center low boxwood shrub (x=10..15)
    _fill(im, 10, 5, 15, 10, lw3)
    _fill(im, 11, 4, 14, 8, lw4)
    _set(im, 12, 6, yl)
    # Right ornamental tree crown (x=14..21, y=1..8)
    _fill(im, 15, 2, 21, 8, f2)
    _fill(im, 15, 1, 20, 7, f4)
    _fill(im, 16, 2, 19, 5, f5)
    _set(im, 17, 6, pk)
    _set(im, 19, 4, lw5)
    # Deep shade underside of foliage touching planter rim
    _fill(im, 3, 10, 20, 11, f1)
    return im


def make_m017_crown_spire_3x2() -> Image.Image:
    """48x32 Seoul landmark / Yeouido tower stepped glass-and-steel crown with beacon spire.

    Strictly single 8-connected component, grounded cleanly onto >=2 solid roof rows.
    """
    im = Image.new("RGBA", (48, 32), TRANSPARENT)
    st0, st1, st2, st3, st4, st5 = (
        rc("steel", 0), rc("steel", 1), rc("steel", 2),
        rc("steel", 3), rc("steel", 4), rc("steel", 5),
    )
    cw4, cw5 = rc("coolwhite", 4), rc("coolwhite", 5)
    g2, g3, g4, g5 = rc("glass", 2), rc("glass", 3), rc("glass", 4), rc("glass", 5)
    bl2, bl3 = rc("blue", 2), rc("blue", 3)
    rd4, rd5 = rc("red", 4), rc("aka", 4)
    wh = rc("white", 5)

    # Tier 1: Grounded lower crown base (x=4..44, y=20..31)
    _fill(im, 4, 20, 44, 31, st2)
    _fill(im, 4, 20, 44, 21, cw5)
    _fill(im, 4, 21, 44, 22, st4)
    _fill(im, 4, 30, 44, 31, st0)
    _fill(im, 5, 31, 43, 32, st1)  # grounded contact base
    # Illuminated horizontal glass louver windows on Tier 1
    _fill(im, 6, 23, 42, 29, bl2)
    _fill(im, 6, 23, 42, 26, g3)
    for x in range(8, 41, 4):
        _fill(im, x, 22, x + 1, 30, st1)
        _fill(im, x + 1, 22, x + 2, 30, st4)
        _set(im, x + 2, 24, g5)

    # Tier 2: Setback architectural glass-fin crown (x=10..38, y=12..20)
    _fill(im, 10, 12, 38, 20, st3)
    _fill(im, 10, 12, 38, 13, cw5)
    _fill(im, 11, 13, 37, 20, g2)
    _fill(im, 12, 14, 36, 19, g4)
    for x in range(14, 36, 4):
        _fill(im, x, 13, x + 1, 20, st1)
        _fill(im, x + 1, 13, x + 2, 20, cw4)
    # Left/right angled corner buttresses connecting Tier 2 to Tier 1
    _fill(im, 8, 16, 10, 20, st4)
    _fill(im, 38, 16, 40, 20, st2)

    # Tier 3: Tapered apex cap (x=17..31, y=7..12)
    _fill(im, 17, 7, 31, 12, st3)
    _fill(im, 18, 7, 30, 8, wh)
    _fill(im, 19, 8, 29, 11, bl3)
    _fill(im, 21, 8, 27, 11, g5)
    _fill(im, 23, 7, 25, 12, cw5)

    # Central spire mast (x=23..25, y=1..7) + red aviation warning beacon
    _fill(im, 23, 2, 25, 7, st4)
    _fill(im, 24, 2, 25, 7, cw5)
    _fill(im, 22, 5, 26, 6, st2)  # cross spar
    # Aviation beacon tip
    _fill(im, 23, 1, 25, 3, rd4)
    _set(im, 23, 1, rd5)
    _set(im, 24, 1, wh)
    return im


def make_m017_prop_hotel_canopy_3x1() -> Image.Image:
    """48x16 cantilevered 5-star hotel / luxury dept store entrance marquee canopy."""
    im = Image.new("RGBA", (48, 16), TRANSPARENT)
    nv0, nv1, nv2, nv3 = rc("navy", 0), rc("navy", 1), rc("navy", 2), rc("navy", 3)
    st1, st3, st4, st5 = rc("steel", 1), rc("steel", 3), rc("steel", 4), rc("steel", 5)
    br_lo, br_mid, br_hi = rc("yellow", 2), rc("yellow", 4), rc("cream", 5)
    wh = rc("white", 5)

    # Top cantilevered 3/4 canopy roof plane (y=5..10)
    _fill(im, 3, 5, 45, 10, nv2)
    _fill(im, 4, 5, 44, 6, st5)  # sunlit back mounting rail
    _fill(im, 2, 6, 46, 10, nv2)
    for x in range(5, 44, 5):
        _fill(im, x, 6, x + 1, 10, nv3)
        _fill(im, x + 1, 6, x + 2, 10, nv1)
    # Diagonal steel tension rods anchored into wall above (y=2..5)
    for rx in (10, 37):
        _fill(im, rx, 2, rx + 2, 6, st3)
        _set(im, rx, 2, st5)
        _set(im, rx + 1, 3, st1)

    # Front brushed-brass marquee fascia (y=10..13)
    _fill(im, 1, 10, 47, 13, br_mid)
    _fill(im, 1, 10, 47, 11, br_hi)
    _fill(im, 1, 12, 47, 13, br_lo)
    # Center emblem bar on fascia
    _fill(im, 18, 10, 30, 12, nv1)
    _fill(im, 19, 11, 29, 12, wh)

    # Recessed dark soffit with warm LED downlight dots (y=13..15)
    _fill(im, 2, 13, 46, 15, nv0)
    for lx in (6, 12, 18, 24, 30, 36, 42):
        _fill(im, lx, 13, lx + 2, 14, br_hi)
        _set(im, lx, 14, wh)
    return im


def build_bespoke_parts() -> list[str]:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    builders = {
        "m017_door_revolving_3x1": make_m017_door_revolving_3x1,
        "m017_win_curtain_diag_2x1": make_m017_win_curtain_diag_2x1,
        "m017_sign_led_media_3x1": make_m017_sign_led_media_3x1,
        "m017_prop_rooftop_garden_2x1": make_m017_prop_rooftop_garden_2x1,
        "m017_crown_spire_3x2": make_m017_crown_spire_3x2,
        "m017_prop_hotel_canopy_3x1": make_m017_prop_hotel_canopy_3x1,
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
# 20 Distinct Gangnam / Yeouido / Pangyo Office, Officetel & Hotel Buildings
# ---------------------------------------------------------------------------

def build_20_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Teheran-ro glass curtain-wall HQ (10x13)
    buildings.append({
        "id": "m017_teheran_glass_hq",
        "nameKo": "테헤란로 유리 커튼월 본사",
        "nameEn": "Teheran-ro Glass Curtain-Wall HQ",
        "category": "office",
        "style": "kr",
        "interior": "office",
        "width": 10,
        "height": 13,
        "tags": ["강남", "테헤란로", "오피스", "커튼월", "본사", "gangnam", "teheran", "office", "curtain-wall", "hq"],
        "doorEvents": [{"x": 3, "y": 12, "w": 3, "h": 1}],
        "stamps": [
            deck("gl_deck_steel", 0, 0, 10, 3),
            *walls("kr_wall_glass", 0, 3, 11, 10, gf_rows=0),
            *walls("gl_wall_civic_white", 0, 11, 13, 10, gf_rows=2),
            # Upper curtain wall glass rhythm
            *win_row_2x1("m017_win_curtain_diag_2x1", [1, 4, 7], [4, 5, 6, 7, 8, 9]),
            *win_grid("kr_win_ribbon", [1, 2, 3, 4, 5, 6, 7, 8], [3, 10]),
            # Ground floor grand lobby
            p("m017_prop_hotel_canopy_3x1", 3, 11),
            p("m017_door_revolving_3x1", 3, 12),
            p("kr_win_shop_2x1", 1, 12),
            p("kr_win_shop_2x1", 7, 12),
            p("gl_sign_civic_2x1", 1, 11),
            p("gl_sign_civic_2x1", 7, 11),
            # Grounded rooftop crown & mechanicals (all on solid y=0..2)
            p("m017_crown_spire_3x2", 3, 0),
            p("gl_prop_hvac", 1, 1),
            p("gl_prop_hvac", 8, 1),
            p("gl_prop_antenna", 7, 0),
        ],
    })

    # 2. Yeouido financial securities tower (11x14)
    buildings.append({
        "id": "m017_yeouido_finance_tower",
        "nameKo": "여의도 금융 증권 타워",
        "nameEn": "Yeouido Financial Securities Tower",
        "category": "office",
        "style": "kr",
        "interior": "office",
        "width": 11,
        "height": 14,
        "tags": ["여의도", "금융", "증권", "고층빌딩", "오피스", "yeouido", "finance", "securities", "skyscraper"],
        "doorEvents": [{"x": 4, "y": 13, "w": 3, "h": 1}],
        "stamps": [
            # Full 11w main body with 2-row shoulder roof at y=4..5
            deck("gl_deck_steel", 0, 4, 11, 2),
            *walls("gl_wall_glass_dubai", 0, 6, 12, 11, gf_rows=0),
            *walls("gl_wall_civic_white", 0, 12, 14, 11, gf_rows=2),
            # Narrower 7w upper crown shaft (x=2..8, y=0..5)
            deck("gl_deck_steel", 2, 0, 7, 3),
            *walls("gl_wall_glass_dubai", 2, 3, 6, 7, gf_rows=0),
            # Crown windows
            *win_row_2x1("m017_win_curtain_diag_2x1", [3, 6], [3, 4, 5]),
            # Main tower windows + financial LED ticker
            p("m017_sign_led_media_3x1", 4, 6),
            *win_grid("gl_win_ribbon", [1, 2, 8, 9], [6]),
            *win_row_2x1("m017_win_curtain_diag_2x1", [1, 4, 7], [7, 8, 9, 10, 11]),
            p("gl_win_ribbon", 9, 7), p("gl_win_ribbon", 9, 8), p("gl_win_ribbon", 9, 9),
            p("gl_win_ribbon", 9, 10), p("gl_win_ribbon", 9, 11),
            # Lobby
            p("m017_prop_hotel_canopy_3x1", 4, 12),
            p("m017_door_revolving_3x1", 4, 13),
            p("gl_win_shop_2x1", 1, 13),
            p("gl_win_shop_2x1", 8, 13),
            p("gl_win_arched", 1, 12), p("gl_win_arched", 2, 12),
            p("gl_win_arched", 8, 12), p("gl_win_arched", 9, 12),
            # Grounded rooftop props on upper 7x3 deck (x=2..8, y=0..2)
            p("m017_crown_spire_3x2", 4, 0),
            p("gl_prop_hvac", 2, 1),
            p("gl_prop_antenna", 8, 1),
            # Shoulder HVAC units grounded inside y=4..5 shoulders (clear of outer parapet rim)
            p("gl_prop_hvac", 1, 4),
            p("gl_prop_hvac", 9, 4),
        ],
    })

    # 3. Pangyo tech campus office (14x10)
    buildings.append({
        "id": "m017_pangyo_tech_campus",
        "nameKo": "판교 테크노밸리 IT 캠퍼스",
        "nameEn": "Pangyo Tech Campus Office",
        "category": "office",
        "style": "kr",
        "interior": "office",
        "width": 14,
        "height": 10,
        "tags": ["판교", "테크노밸리", "IT", "캠퍼스", "연구단지", "pangyo", "tech", "campus", "office"],
        "doorEvents": [{"x": 2, "y": 9, "w": 2, "h": 1}, {"x": 10, "y": 9, "w": 2, "h": 1}],
        "stamps": [
            # Wide 14w horizontal tech campus roof (3 rows)
            deck("kr_deck_conc", 0, 0, 14, 3),
            *walls("kr_wall_apt", 0, 3, 10, 14, gf_rows=1),
            # Central glazed R&D atrium bay (x=5..8)
            *walls("kr_wall_glass", 5, 3, 10, 4, gf_rows=1),
            # Wing windows
            *win_row_2x1("m017_win_curtain_diag_2x1", [1, 3, 9, 11], [4, 5, 6, 7]),
            *win_row_2x1("m017_win_curtain_diag_2x1", [6], [4, 5, 6, 7]),
            *win_grid("kr_win_ribbon", [1, 2, 3, 4, 9, 10, 11, 12], [3]),
            p("gl_sign_civic_2x1", 6, 8),
            # Twin entrances + showroom glazing
            p("gl_door_terminal_2x1", 2, 9),
            p("gl_door_terminal_2x1", 10, 9),
            p("gl_win_shop_2x1", 6, 9),
            p("gl_awning_teal_2x1", 2, 8),
            p("gl_awning_teal_2x1", 10, 8),
            # Grounded eco-rooftop props (y=0..2)
            p("m017_prop_rooftop_garden_2x1", 1, 1),
            p("m017_prop_rooftop_garden_2x1", 11, 1),
            p("gl_prop_skylight_2x1", 6, 1),
            p("gl_prop_solar_2x1", 4, 0),
            p("gl_prop_solar_2x1", 8, 0),
            p("kr_prop_hvac", 3, 1),
            p("kr_prop_hvac", 10, 1),
        ],
    })

    # 4. Modern studio officetel tower (8x12)
    buildings.append({
        "id": "m017_gangnam_officetel",
        "nameKo": "강남 모던 오피스텔 타워",
        "nameEn": "Modern Studio Officetel Tower",
        "category": "residential",
        "style": "kr",
        "interior": "apartment",
        "width": 8,
        "height": 12,
        "tags": ["강남", "오피스텔", "원룸", "주상복합", "officetel", "studio", "tower", "residential"],
        "doorEvents": [{"x": 1, "y": 11, "w": 2, "h": 1}, {"x": 5, "y": 11, "w": 2, "h": 1}],
        "stamps": [
            deck("kr_deck_green", 0, 0, 8, 3),
            *walls("kr_wall_apt", 0, 3, 10, 8, gf_rows=0),
            *walls("kr_wall_sangga", 0, 10, 12, 8, gf_rows=2),
            # Studio floors (veranda + lit casements)
            *win_grid("kr_win_veranda", [1, 3, 4, 6], [3, 5, 7]),
            *win_grid("kr_win_casement", [1, 2, 5, 6], [4, 6, 8], lit_part="kr_win_casement_lit"),
            *win_grid("kr_win_balc", [3, 4], [4, 6, 8]),
            # Lower commercial floor + signage (awning sits cleanly without colliding with window)
            p("kr_sign_sangga_blue_2x1", 1, 9),
            p("kr_sign_sangga_green_2x1", 5, 9),
            p("kr_win_shop_2x1", 1, 10),
            p("kr_awning_blue_2x1", 5, 10),
            p("kr_door_apt_2x1", 1, 11),
            p("kr_door_sangga_2x1", 5, 11),
            # Grounded Korean rooftop mechanicals
            p("gl_prop_penthouse_2x2", 3, 0),
            p("kr_prop_tank_steel", 1, 1),
            p("kr_prop_hvac", 6, 1),
            p("kr_prop_antenna", 6, 0),
        ],
    })

    # 5. Commercial bank flagship building (12x11)
    buildings.append({
        "id": "m017_commercial_bank_hq",
        "nameKo": "시중은행 플래그십 본점",
        "nameEn": "Commercial Bank Flagship Building",
        "category": "commercial",
        "style": "kr",
        "interior": "bank",
        "width": 12,
        "height": 11,
        "tags": ["은행", "금융", "본점", "명동", "여의도", "bank", "flagship", "finance", "hq"],
        "doorEvents": [{"x": 5, "y": 10, "w": 2, "h": 1}],
        "stamps": [
            deck("kr_deck_tile", 0, 0, 12, 3),
            *walls("gl_wall_civic_white", 0, 3, 11, 12, gf_rows=2),
            # Central glass banking-hall facade insert (x=4..7, y=3..8)
            *walls("kr_wall_glass", 4, 3, 9, 4, gf_rows=0),
            *win_row_2x1("m017_win_curtain_diag_2x1", [5], [4, 5, 6, 7]),
            # Flanking formal stone windows
            *win_grid("gl_win_ribbon", [1, 2, 9, 10], [3, 4, 5, 6, 7]),
            # Grand arched banking hall mezzanine (y=8..9)
            *win_grid("gl_win_arched", [1, 2, 3, 8, 9, 10], [8]),
            p("gl_sign_civic_2x1", 5, 9),
            p("gl_win_shop_2x1", 1, 10),
            p("gl_win_shop_2x1", 9, 10),
            p("gl_door_civic_2x1", 5, 10),
            p("gl_awning_blue_2x1", 1, 9),
            p("gl_awning_blue_2x1", 9, 9),
            # Grounded roof dome + HVAC
            p("gl_prop_dome_2x2", 5, 0),
            p("gl_prop_hvac", 2, 1),
            p("gl_prop_hvac", 9, 1),
            p("gl_prop_solar_2x1", 2, 0),
            p("gl_prop_solar_2x1", 8, 0),
        ],
    })

    # 6. 5-star business hotel tower (11x13)
    buildings.append({
        "id": "m017_five_star_hotel",
        "nameKo": "강남 5성급 비즈니스 호텔",
        "nameEn": "5-Star Business Hotel Tower",
        "category": "hospitality",
        "style": "kr",
        "interior": "hotel",
        "width": 11,
        "height": 13,
        "tags": ["호텔", "5성급", "비즈니스호텔", "강남", "숙박", "hotel", "luxury", "five-star", "gangnam"],
        "doorEvents": [{"x": 4, "y": 12, "w": 3, "h": 1}],
        "stamps": [
            deck("gl_deck_sand", 0, 0, 11, 3),
            *walls("gl_wall_sandstone", 0, 3, 11, 11, gf_rows=0),
            *walls("gl_wall_civic_white", 0, 11, 13, 11, gf_rows=2),
            # Luxury guestroom grid with warm lit windows & arched top suite band
            *win_grid("gl_win_arched", [1, 3, 5, 7, 9], [3]),
            *win_grid("kr_win_casement", [1, 2, 4, 5, 6, 8, 9], [4, 5, 6, 7, 8, 9], lit_part="kr_win_casement_lit"),
            *win_grid("gl_win_arched", [1, 2, 8, 9], [10]),
            # Grand porte-cochere hotel entrance
            p("m017_prop_hotel_canopy_3x1", 4, 11),
            p("m017_door_revolving_3x1", 4, 12),
            p("gl_win_shop_2x1", 1, 12),
            p("gl_win_shop_2x1", 8, 12),
            p("gl_sign_civic_2x1", 4, 10),
            # Grounded rooftop penthouse lounge & garden
            p("gl_prop_penthouse_2x2", 4, 0),
            p("m017_prop_rooftop_garden_2x1", 1, 1),
            p("m017_prop_rooftop_garden_2x1", 8, 1),
            p("gl_prop_hvac", 7, 0),
        ],
    })

    # 7. Luxury Gangnam department store (15x10)
    buildings.append({
        "id": "m017_gangnam_dept_store",
        "nameKo": "강남 럭셔리 백화점",
        "nameEn": "Luxury Gangnam Department Store",
        "category": "commercial",
        "style": "kr",
        "interior": "shop",
        "width": 15,
        "height": 10,
        "tags": ["백화점", "명품", "쇼핑", "압구정", "강남", "department-store", "luxury", "mall", "gangnam"],
        "doorEvents": [{"x": 6, "y": 9, "w": 3, "h": 1}, {"x": 12, "y": 9, "w": 2, "h": 1}],
        "stamps": [
            deck("kr_deck_tile", 0, 0, 15, 3),
            *walls("gl_wall_sandstone", 0, 3, 10, 15, gf_rows=2),
            # Illuminated glass display atrium center (x=5..9)
            *walls("gl_wall_glass_dubai", 5, 3, 9, 5, gf_rows=0),
            # Luxury facade LED screen + boutique arched showcases
            p("m017_sign_led_media_3x1", 6, 4),
            *win_row_2x1("m017_win_curtain_diag_2x1", [6], [5, 6, 7]),
            *win_grid("gl_win_arched", [1, 2, 3, 11, 12, 13], [4, 6]),
            *win_grid("gl_win_ribbon", [1, 2, 3, 11, 12, 13], [5, 7]),
            # Ground floor flagship showcase + grand entrance
            p("m017_prop_hotel_canopy_3x1", 6, 8),
            p("m017_door_revolving_3x1", 6, 9),
            p("gl_door_terminal_2x1", 12, 9),
            p("gl_win_shop_2x1", 1, 9),
            p("gl_win_shop_2x1", 3, 9),
            p("gl_win_shop_2x1", 10, 9),
            p("kr_awning_red_2x1", 1, 8),
            p("kr_awning_red_2x1", 12, 8),
            # Grounded rooftop sky park & HVAC
            p("m017_prop_rooftop_garden_2x1", 1, 1),
            p("m017_prop_rooftop_garden_2x1", 12, 1),
            p("gl_prop_skylight_2x1", 4, 1),
            p("gl_prop_skylight_2x1", 9, 1),
            p("gl_prop_cooling_tower_2x2", 6, 0),
        ],
    })

    # 8. K-pop entertainment agency HQ (10x12)
    buildings.append({
        "id": "m017_kpop_agency_hq",
        "nameKo": "K-POP 엔터테인먼트 사옥",
        "nameEn": "K-Pop Entertainment Agency HQ",
        "category": "entertainment",
        "style": "kr",
        "interior": "office",
        "width": 10,
        "height": 12,
        "tags": ["케이팝", "엔터테인먼트", "기획사", "청담", "사옥", "kpop", "entertainment", "agency", "music"],
        "doorEvents": [{"x": 2, "y": 11, "w": 3, "h": 1}],
        "stamps": [
            # Stepped dark architectural cube with 2-row terrace right + 3-row main roof
            deck("gl_deck_steel", 0, 0, 10, 3),
            *walls("gl_wall_industrial", 0, 3, 12, 10, gf_rows=1),
            # Sleek glass practice-studio strip on right half (x=4..8)
            *walls("kr_wall_glass", 4, 3, 11, 5, gf_rows=0),
            # Giant K-pop LED comeback screen + studio curtain windows
            p("m017_sign_led_media_3x1", 1, 4),
            p("m017_sign_led_media_3x1", 5, 7),
            p("gl_win_ribbon", 8, 7),
            *win_row_2x1("m017_win_curtain_diag_2x1", [5, 7], [3, 4, 5, 6, 8, 9]),
            *win_grid("gl_win_ribbon", [1, 2, 3], [6, 7, 8, 9]),
            p("kr_sign_vert_1x2", 8, 9),
            # Ground floor artist lobby + fan MD cafe
            p("m017_prop_hotel_canopy_3x1", 2, 10),
            p("m017_door_revolving_3x1", 2, 11),
            p("kr_win_shop_2x1", 6, 11),
            p("kr_awning_blue_2x1", 6, 10),
            # Grounded roof props
            p("gl_prop_skylight_2x1", 2, 1),
            p("gl_prop_penthouse_2x2", 6, 0),
            p("gl_prop_antenna", 1, 0),
            p("gl_prop_sat_dish", 8, 1),
        ],
    })

    # 9. Startup coworking glass building (9x11)
    buildings.append({
        "id": "m017_startup_coworking",
        "nameKo": "스타트업 공유오피스 빌딩",
        "nameEn": "Startup Coworking Glass Building",
        "category": "office",
        "style": "kr",
        "interior": "office",
        "width": 9,
        "height": 11,
        "tags": ["스타트업", "공유오피스", "역삼", "성수", "startup", "coworking", "office", "glass"],
        "doorEvents": [{"x": 1, "y": 10, "w": 2, "h": 1}],
        "stamps": [
            deck("kr_deck_green", 0, 0, 9, 3),
            *walls("kr_wall_glass", 0, 3, 9, 9, gf_rows=0),
            *walls("kr_wall_brick", 0, 9, 11, 9, gf_rows=2),
            # Open loft coworking glazing
            *win_row_2x1("gl_win_factory_2x1", [1, 4, 6], [4, 6, 8]),
            *win_row_2x1("m017_win_curtain_diag_2x1", [1, 4, 6], [3, 5, 7]),
            # Ground floor brick cafe + coworking entrance
            p("gl_door_terminal_2x1", 1, 10),
            p("kr_win_shop_2x1", 4, 10),
            p("kr_win_shop_2x1", 6, 10),
            p("kr_awning_orange_2x1", 4, 9),
            p("kr_sign_sangga_green_2x1", 1, 9),
            # Grounded rooftop coworking garden & solar
            p("m017_prop_rooftop_garden_2x1", 1, 1),
            p("kr_prop_solar_2x1", 4, 1),
            p("kr_prop_hvac", 7, 1),
            p("kr_prop_antenna", 7, 0),
        ],
    })

    # 10. Media & broadcasting center (13x11)
    buildings.append({
        "id": "m017_media_broadcast_center",
        "nameKo": "방송·미디어 센터",
        "nameEn": "Media & Broadcasting Center",
        "category": "civic",
        "style": "kr",
        "interior": "office",
        "width": 13,
        "height": 11,
        "tags": ["방송국", "미디어", "상암", "여의도", "스튜디오", "media", "broadcasting", "tv", "studio"],
        "doorEvents": [{"x": 5, "y": 10, "w": 2, "h": 1}, {"x": 10, "y": 10, "w": 2, "h": 1}],
        "stamps": [
            deck("gl_deck_conc", 0, 0, 13, 3),
            *walls("gl_wall_panelka", 0, 3, 11, 13, gf_rows=2),
            # Glazed front studio lobby core (x=4..8)
            *walls("gl_wall_glass_dubai", 4, 3, 11, 5, gf_rows=1),
            # Giant live-news LED screen + studio windows
            p("m017_sign_led_media_3x1", 5, 4),
            *win_row_2x1("m017_win_curtain_diag_2x1", [5], [6, 7, 8]),
            *win_grid("gl_win_ribbon", [1, 2, 3, 9, 10, 11], [4, 5, 6, 7]),
            # Ground floor public lobby + OB broadcast truck loading bay
            p("gl_door_terminal_2x1", 5, 10),
            p("gl_door_loading_2x1", 10, 10),
            p("gl_win_shop_2x1", 1, 10),
            p("gl_sign_civic_2x1", 1, 9),
            p("gl_awning_blue_2x1", 5, 9),
            # Grounded satellite & antenna array on y=0..2
            p("gl_prop_penthouse_2x2", 1, 0),
            p("gl_prop_cooling_tower_2x2", 10, 0),
            p("gl_prop_sat_dish", 4, 1),
            p("gl_prop_sat_dish", 6, 1),
            p("gl_prop_sat_dish", 8, 1),
            p("gl_prop_antenna", 5, 0),
            p("gl_prop_antenna", 7, 0),
        ],
    })

    # 11. Setback twin-massing corporate tower (13x14)
    buildings.append({
        "id": "m017_setback_twin_tower",
        "nameKo": "세트백 트윈 매스 기업타워",
        "nameEn": "Setback Twin-Massing Corporate Tower",
        "category": "office",
        "style": "kr",
        "interior": "office",
        "width": 13,
        "height": 14,
        "tags": ["트윈타워", "강남", "여의도", "기업타워", "오피스", "twin-tower", "setback", "corporate", "hq"],
        "doorEvents": [{"x": 5, "y": 13, "w": 3, "h": 1}],
        "stamps": [
            # Shared wide podium (x=0..12, y=6..13) with 2-row sky terrace roof at y=6..7
            deck("gl_deck_steel", 0, 6, 13, 2),
            *walls("gl_wall_civic_white", 0, 8, 14, 13, gf_rows=2),
            # Left corporate tower (x=0..4, y=0..8) with 2-row roof
            deck("gl_deck_steel", 0, 0, 5, 2),
            *walls("gl_wall_glass_dubai", 0, 2, 8, 5, gf_rows=0),
            # Right corporate tower (x=8..12, y=0..8) with 2-row roof
            deck("gl_deck_steel", 8, 0, 5, 2),
            *walls("gl_wall_glass_dubai", 8, 2, 8, 5, gf_rows=0),
            # Twin tower facade windows
            *win_row_2x1("m017_win_curtain_diag_2x1", [1, 9], [2, 3, 4, 5, 6, 7]),
            *win_grid("gl_win_ribbon", [3, 11], [2, 3, 4, 5, 6, 7]),
            # Shared podium windows
            *win_row_2x1("m017_win_curtain_diag_2x1", [1, 4, 7, 10], [9, 10]),
            *win_grid("gl_win_ribbon", [1, 2, 3, 9, 10, 11], [11]),
            # Central grand revolving lobby
            p("m017_prop_hotel_canopy_3x1", 5, 12),
            p("m017_door_revolving_3x1", 5, 13),
            p("gl_win_shop_2x1", 1, 13),
            p("gl_win_shop_2x1", 10, 13),
            # Grounded props on twin roofs & center sky terrace
            p("gl_prop_hvac", 1, 0),
            p("gl_prop_antenna", 3, 0),
            p("gl_prop_hvac", 10, 0),
            p("gl_prop_antenna", 9, 0),
            p("m017_prop_rooftop_garden_2x1", 5, 6),
        ],
    })

    # 12. Helipad skyscraper HQ (11x14)
    buildings.append({
        "id": "m017_helipad_skyscraper",
        "nameKo": "헬기장 초고층 기업 본사",
        "nameEn": "Helipad Skyscraper HQ",
        "category": "office",
        "style": "kr",
        "interior": "office",
        "width": 11,
        "height": 14,
        "tags": ["헬기장", "초고층", "본사", "테헤란로", "스카이스크래퍼", "helipad", "skyscraper", "hq", "office"],
        "doorEvents": [{"x": 4, "y": 13, "w": 3, "h": 1}],
        "stamps": [
            # Spacious 4-row concrete roof deck to showcase full 3x3 helipad
            deck("gl_deck_conc", 0, 0, 11, 4),
            *walls("kr_wall_glass", 0, 4, 8, 11, gf_rows=0),
            # Mid-tower dark steel mechanical band (y=8)
            *walls("gl_wall_industrial", 0, 8, 9, 11, gf_rows=0),
            *walls("kr_wall_glass", 0, 9, 12, 11, gf_rows=0),
            *walls("gl_wall_civic_white", 0, 12, 14, 11, gf_rows=2),
            # Upper & lower curtain wall bays
            *win_row_2x1("m017_win_curtain_diag_2x1", [1, 4, 7], [4, 5, 6, 7, 9, 10, 11]),
            *win_grid("kr_win_ribbon", [9], [4, 5, 6, 7, 9, 10, 11]),
            # Grand lobby
            p("m017_prop_hotel_canopy_3x1", 4, 12),
            p("m017_door_revolving_3x1", 4, 13),
            p("gl_win_shop_2x1", 1, 13),
            p("gl_win_shop_2x1", 8, 13),
            # Grounded 3x3 helipad + perimeter safety/HVAC units on y=0..3
            p("gl_prop_helipad_3x3", 4, 0),
            p("gl_prop_hvac", 1, 1),
            p("gl_prop_hvac", 8, 1),
            p("gl_prop_antenna", 1, 0),
            p("gl_prop_antenna", 9, 0),
        ],
    })

    # 13. Plastic-surgery & medical tower (9x12)
    buildings.append({
        "id": "m017_gangnam_medical_tower",
        "nameKo": "강남 성형·메디컬 타워",
        "nameEn": "Plastic-Surgery & Medical Tower",
        "category": "medical",
        "style": "kr",
        "interior": "clinic",
        "width": 9,
        "height": 12,
        "tags": ["성형외과", "메디컬", "병원", "클리닉", "압구정", "강남", "medical", "clinic", "hospital", "tower"],
        "doorEvents": [{"x": 3, "y": 11, "w": 3, "h": 1}],
        "stamps": [
            deck("kr_deck_tile", 0, 0, 9, 3),
            *walls("gl_wall_civic_white", 0, 3, 12, 9, gf_rows=2),
            # Vertical glass atrium spine in center (x=3..5)
            *walls("kr_wall_glass", 3, 3, 10, 3, gf_rows=0),
            # Clinic windows & medical signage
            *win_grid("kr_win_ribbon", [3, 4, 5], [3, 4, 5, 6, 7, 8, 9]),
            *win_grid("gl_win_casement", [1, 7], [4, 5, 6, 7, 8], lit_part="gl_win_casement_lit"),
            p("gl_sign_hospital_1x1", 1, 3),
            p("gl_sign_hospital_1x1", 7, 3),
            p("kr_sign_vert_1x2", 7, 9),
            p("kr_sign_sangga_blue_2x1", 1, 9),
            # Ground floor reception entrance & pharmacy window
            p("m017_prop_hotel_canopy_3x1", 3, 10),
            p("m017_door_revolving_3x1", 3, 11),
            p("kr_win_shop_2x1", 1, 11),
            p("gl_win_casement_lit", 7, 11),
            # Grounded roof penthouse & HVAC
            p("gl_prop_penthouse_2x2", 3, 0),
            p("kr_prop_hvac", 1, 1),
            p("kr_prop_hvac", 6, 1),
        ],
    })

    # 14. Boutique designer office (8x9)
    buildings.append({
        "id": "m017_boutique_designer_office",
        "nameKo": "가로수길·청담 부티크 디자이너 사옥",
        "nameEn": "Boutique Designer Office",
        "category": "office",
        "style": "kr",
        "interior": "office",
        "width": 8,
        "height": 9,
        "tags": ["가로수길", "청담", "부티크", "디자인", "사옥", "스튜디오", "boutique", "designer", "office"],
        "doorEvents": [{"x": 1, "y": 8, "w": 2, "h": 1}],
        "stamps": [
            # Stepped designer gallery mass: lower 8w base + upper 6w right loft
            deck("kr_deck_tile", 0, 3, 8, 2),
            *walls("kr_wall_brick", 0, 5, 9, 8, gf_rows=1),
            deck("gl_deck_steel", 2, 0, 6, 2),
            *walls("gl_wall_industrial", 2, 2, 5, 6, gf_rows=0),
            # Studio glazing & balconies
            *win_row_2x1("gl_win_factory_2x1", [3, 5], [2, 3, 4]),
            p("kr_win_balc", 1, 5), p("kr_win_balc", 1, 6),
            *win_row_2x1("gl_win_factory_2x1", [3, 5], [5, 6]),
            # Ground floor showroom + studio door
            p("gl_door_terminal_2x1", 1, 8),
            p("kr_win_shop_2x1", 4, 8),
            p("kr_awning_red_2x1", 4, 7),
            p("kr_sign_sangga_red_2x1", 1, 7),
            # Grounded rooftop skylight, planter & terrace mechanicals (clear of outer parapet rim)
            p("m017_prop_rooftop_garden_2x1", 3, 0),
            p("gl_prop_skylight_2x1", 5, 0),
            p("kr_prop_hvac", 1, 3),
        ],
    })

    # 15. Law-firm granite office tower (10x13)
    buildings.append({
        "id": "m017_law_firm_granite_tower",
        "nameKo": "서초·강남 대형 로펌 화강암 타워",
        "nameEn": "Law-Firm Granite Office Tower",
        "category": "office",
        "style": "kr",
        "interior": "office",
        "width": 10,
        "height": 13,
        "tags": ["로펌", "법무법인", "서초", "화강암", "오피스", "law-firm", "granite", "office", "tower"],
        "doorEvents": [{"x": 4, "y": 12, "w": 2, "h": 1}],
        "stamps": [
            deck("kr_deck_conc", 0, 0, 10, 3),
            *walls("gl_wall_civic_white", 0, 3, 11, 10, gf_rows=0),
            *walls("gl_wall_sandstone", 0, 11, 13, 10, gf_rows=2),
            # Formal symmetrical granite office fenestration
            *win_grid("gl_win_casement", [1, 2, 4, 5, 7, 8], [3, 4, 5, 6, 7, 8, 9], lit_part="gl_win_casement_lit"),
            *win_grid("gl_win_arched", [1, 2, 4, 5, 7, 8], [10]),
            # Dignified portico entrance
            p("gl_door_civic_2x1", 4, 12),
            p("gl_sign_civic_2x1", 4, 11),
            p("gl_win_shop_2x1", 1, 12),
            p("gl_win_shop_2x1", 7, 12),
            # Grounded roof mechanicals
            p("gl_prop_penthouse_2x2", 2, 0),
            p("gl_prop_cooling_tower_2x2", 6, 0),
            p("gl_prop_hvac", 4, 1),
        ],
    })

    # 16. Convention & exhibition hall (15x9)
    buildings.append({
        "id": "m017_convention_exhibition_hall",
        "nameKo": "코엑스형 컨벤션·전시장",
        "nameEn": "Convention & Exhibition Hall",
        "category": "civic",
        "style": "kr",
        "interior": "hall",
        "width": 15,
        "height": 9,
        "tags": ["코엑스", "컨벤션", "전시장", "삼성동", "벡스코", "convention", "exhibition", "hall", "coex"],
        "doorEvents": [
            {"x": 2, "y": 8, "w": 2, "h": 1},
            {"x": 6, "y": 8, "w": 3, "h": 1},
            {"x": 11, "y": 8, "w": 2, "h": 1},
        ],
        "stamps": [
            # Sweeping 3-row modern sloped steel roof (ridge + slope + eave)
            *sloped_roof("gl_roof_steel", 0, 0, 15, rows=3),
            *walls("gl_wall_glass_dubai", 0, 3, 9, 15, gf_rows=1),
            # Monumental granite corner piers (x=0..1 and x=13..14)
            *walls("gl_wall_civic_white", 0, 3, 9, 2, gf_rows=1),
            *walls("gl_wall_civic_white", 13, 3, 9, 2, gf_rows=1),
            # Expansive panoramic concourse glass + exhibition LED banner
            p("m017_sign_led_media_3x1", 6, 3),
            *win_row_2x1("m017_win_curtain_diag_2x1", [2, 4, 9, 11], [4, 5, 6]),
            *win_row_2x1("m017_win_curtain_diag_2x1", [6], [5, 6]),
            # Triple concourse entrances
            p("m017_prop_hotel_canopy_3x1", 6, 7),
            p("m017_door_revolving_3x1", 6, 8),
            p("gl_door_terminal_2x1", 2, 8),
            p("gl_door_terminal_2x1", 11, 8),
            p("gl_win_shop_2x1", 4, 8),
            p("gl_win_shop_2x1", 9, 8),
            p("gl_awning_blue_2x1", 2, 7),
            p("gl_awning_blue_2x1", 11, 7),
        ],
    })

    # 17. Shopping complex atrium mall (14x10)
    buildings.append({
        "id": "m017_atrium_shopping_mall",
        "nameKo": "복합 쇼핑몰 아트리움",
        "nameEn": "Shopping Complex Atrium Mall",
        "category": "commercial",
        "style": "kr",
        "interior": "shop",
        "width": 14,
        "height": 10,
        "tags": ["쇼핑몰", "복합몰", "아트리움", "스타필드", "상업시설", "shopping-mall", "atrium", "retail"],
        "doorEvents": [
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 5, "y": 9, "w": 3, "h": 1},
            {"x": 11, "y": 9, "w": 2, "h": 1},
        ],
        "stamps": [
            deck("kr_deck_tile", 0, 0, 14, 3),
            *walls("kr_wall_sangga", 0, 3, 10, 14, gf_rows=2),
            # Glazed central atrium bay (x=4..9)
            *walls("kr_wall_glass", 4, 3, 10, 6, gf_rows=1),
            # Retail glass galleries + media display
            p("m017_sign_led_media_3x1", 5, 4),
            *win_row_2x1("m017_win_curtain_diag_2x1", [5, 7], [5, 6, 7]),
            *win_row_2x1("kr_win_shop_2x1", [1, 11], [4, 6]),
            *win_grid("kr_win_ribbon", [1, 2, 3, 10, 11, 12], [5, 7]),
            # Ground-level entrances & colorful retail awnings
            p("m017_prop_hotel_canopy_3x1", 5, 8),
            p("m017_door_revolving_3x1", 5, 9),
            p("kr_door_sangga_2x1", 1, 9),
            p("kr_door_sangga_2x1", 11, 9),
            p("kr_win_shop_2x1", 3, 9),
            p("kr_win_shop_2x1", 8, 9),
            p("kr_awning_orange_2x1", 1, 8),
            p("kr_awning_blue_2x1", 11, 8),
            # Grounded atrium domes, skylights & garden
            p("gl_prop_dome_2x2", 4, 0),
            p("gl_prop_dome_2x2", 8, 0),
            p("gl_prop_skylight_2x1", 6, 1),
            p("m017_prop_rooftop_garden_2x1", 1, 1),
            p("m017_prop_rooftop_garden_2x1", 11, 1),
        ],
    })

    # 18. Rooftop-garden green office (11x11)
    buildings.append({
        "id": "m017_rooftop_garden_office",
        "nameKo": "루프탑 가든 친환경 오피스",
        "nameEn": "Rooftop-Garden Green Office",
        "category": "office",
        "style": "kr",
        "interior": "office",
        "width": 11,
        "height": 11,
        "tags": ["친환경", "루프탑가든", "그린오피스", "ESG", "정원", "rooftop-garden", "green-office", "eco"],
        "doorEvents": [{"x": 4, "y": 10, "w": 2, "h": 1}],
        "stamps": [
            # Lower 11w biophilic podium with 2-row green terrace at y=4..5
            deck("kr_deck_green", 0, 4, 11, 2),
            *walls("kr_wall_apt", 0, 6, 11, 11, gf_rows=1),
            # Upper 7w left eco-office block (x=0..6, y=0..6) with 3-row green rooftop
            deck("kr_deck_green", 0, 0, 7, 3),
            *walls("kr_wall_apt", 0, 3, 6, 7, gf_rows=0),
            # Sunlight glass bays & planted balconies
            *win_row_2x1("m017_win_curtain_diag_2x1", [1, 4], [3, 4]),
            *win_grid("kr_win_balc", [1, 3, 5], [5]),
            *win_row_2x1("m017_win_curtain_diag_2x1", [1, 4, 8], [6, 7, 8]),
            *win_grid("kr_win_balc", [6, 7], [6, 7, 8]),
            # Ground floor eco-lobby
            p("gl_door_terminal_2x1", 4, 10),
            p("gl_awning_teal_2x1", 4, 9),
            p("gl_win_shop_2x1", 1, 10),
            p("gl_win_shop_2x1", 8, 10),
            p("kr_sign_sangga_green_2x1", 1, 9),
            # Grounded lush gardens & solar on both upper roof & stepped terrace
            p("m017_prop_rooftop_garden_2x1", 1, 1),
            p("kr_prop_solar_2x1", 4, 1),
            p("kr_prop_hvac", 4, 0),
            p("m017_prop_rooftop_garden_2x1", 8, 4),
        ],
    })

    # 19. Narrow Gangnam alley office building (7x10)
    buildings.append({
        "id": "m017_gangnam_alley_office",
        "nameKo": "강남 이면도로 협소 사옥",
        "nameEn": "Narrow Gangnam Alley Office Building",
        "category": "office",
        "style": "kr",
        "interior": "office",
        "width": 7,
        "height": 10,
        "tags": ["강남", "이면도로", "협소빌딩", "꼬마빌딩", "사옥", "alley", "narrow", "small-office", "gangnam"],
        "doorEvents": [{"x": 1, "y": 9, "w": 1, "h": 1}, {"x": 3, "y": 9, "w": 2, "h": 1}],
        "stamps": [
            deck("kr_deck_green", 0, 0, 7, 2),
            *walls("kr_wall_sangga", 0, 2, 10, 7, gf_rows=1),
            # Compact Gangnam kkoma-building ribbon & lit windows + vertical sign
            *win_row_2x1("m017_win_curtain_diag_2x1", [1, 3], [3, 5, 7]),
            *win_grid("kr_win_ribbon", [1, 2, 3, 4], [2, 4, 6]),
            p("kr_sign_vert_1x2", 5, 3),
            p("kr_sign_vert_1x2", 5, 6),
            p("kr_sign_sangga_blue_2x1", 1, 8),
            # Ground floor elevator lobby + 1F alley cafe
            p("kr_door_villa_1x1", 1, 9),
            p("kr_door_sangga_2x1", 3, 9),
            p("kr_awning_blue_2x1", 3, 8),
            p("kr_win_casement_lit", 5, 9),
            # Grounded compact rooftop units (on y=0..1)
            p("kr_prop_hvac", 1, 0),
            p("kr_prop_tank_steel", 3, 0),
            p("kr_prop_antenna", 5, 0),
        ],
    })

    # 20. Seoul landmark super-tower (15x14)
    buildings.append({
        "id": "m017_seoul_landmark_supertower",
        "nameKo": "서울 랜드마크 슈퍼타워",
        "nameEn": "Seoul Landmark Super-Tower",
        "category": "landmark",
        "style": "kr",
        "interior": "office",
        "width": 15,
        "height": 14,
        "tags": ["서울", "랜드마크", "슈퍼타워", "초고층", "잠실", "강남", "landmark", "supertower", "skyscraper", "seoul"],
        "doorEvents": [
            {"x": 2, "y": 13, "w": 2, "h": 1},
            {"x": 6, "y": 13, "w": 3, "h": 1},
            {"x": 11, "y": 13, "w": 2, "h": 1},
        ],
        "stamps": [
            # Tier 1 (Base Podium): 15w (x=0..14, y=9..13) with 2-row deck at y=9..10
            deck("gl_deck_steel", 0, 9, 15, 2),
            *walls("gl_wall_civic_white", 0, 11, 14, 15, gf_rows=2),
            # Tier 2 (Mid Shaft): 11w (x=2..12, y=5..11) with 2-row deck at y=5..6
            deck("gl_deck_steel", 2, 5, 11, 2),
            *walls("kr_wall_glass", 2, 7, 11, 11, gf_rows=0),
            # Tier 3 (Upper Super-Tower): 7w (x=4..10, y=0..7) with 3-row crown deck at y=0..2
            deck("gl_deck_steel", 4, 0, 7, 3),
            *walls("gl_wall_glass_dubai", 4, 3, 7, 7, gf_rows=0),
            # Shimmering curtain-wall glazing across all 3 tiers
            *win_row_2x1("m017_win_curtain_diag_2x1", [5, 8], [3, 4, 5, 6]),
            *win_row_2x1("m017_win_curtain_diag_2x1", [3, 6, 9], [7, 8, 9]),
            p("m017_sign_led_media_3x1", 6, 10),
            *win_grid("gl_win_ribbon", [3, 4, 10, 11], [10]),
            *win_grid("gl_win_arched", [1, 2, 3, 4, 10, 11, 12, 13], [11]),
            # Grand triple-portal lobby
            p("m017_prop_hotel_canopy_3x1", 6, 12),
            p("m017_door_revolving_3x1", 6, 13),
            p("gl_door_terminal_2x1", 2, 13),
            p("gl_door_terminal_2x1", 11, 13),
            p("gl_win_shop_2x1", 4, 13),
            p("gl_win_shop_2x1", 9, 13),
            # Grounded monumental crown spire & setback mechanicals (clear of outer parapet rims)
            p("m017_crown_spire_3x2", 6, 0),
            p("gl_prop_antenna", 5, 1),
            p("gl_prop_antenna", 9, 1),
            p("gl_prop_hvac", 3, 5),
            p("gl_prop_hvac", 11, 5),
            p("gl_prop_hvac", 1, 9),
            p("gl_prop_hvac", 13, 9),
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
