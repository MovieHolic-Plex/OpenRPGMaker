"""Global Modern 2,000 Pack `m049_eu_campus_hospital` (European Universities, Hospitals, Parish Churches & Cultural Venues — 20 Buildings).

Generates:
  - 6 bespoke verified 16px modular parts (`m049_*`) into:
      tiledata/modern-city/global2000/packs/m049_eu_campus_hospital/parts/
  - 20 distinct European universities, hospitals, parish churches & cultural venues into:
      tiledata/modern-city/global2000/packs/m049_eu_campus_hospital/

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

PACK_ID = "m049_eu_campus_hospital"
PACK_CODE = "m049"
REGION = "eu"
PACK_TITLE = "유럽 대학·병원·교회·문화시설 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# 6 Bespoke Modular Parts (`m049_*`)
# ---------------------------------------------------------------------------

def make_m049_prop_bell_gable_2x2() -> Image.Image:
    """32x32 European limestone parish bell-gable (bell-cote) with twin bronze bells & gilded cross."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)

    # 1. Grounded stepped limestone plinth & cornice base (y=26..31)
    _fill(im, 3, 29, 29, 32, rc("stone", 1))
    _fill(im, 4, 29, 28, 31, rc("cream", 4))
    _fill(im, 4, 28, 28, 29, rc("cream", 6))
    _fill(im, 5, 26, 27, 28, rc("stone", 2))
    _fill(im, 6, 26, 26, 28, rc("cream", 5))

    # 2. Main limestone bell-gable stone pier wall (y=13..26)
    _fill(im, 5, 13, 27, 26, rc("stone", 1))
    _fill(im, 6, 14, 26, 26, rc("cream", 4))
    _fill(im, 6, 14, 9, 26, rc("cream", 6))   # sunlit left pier
    _fill(im, 23, 14, 26, 26, rc("stone", 4)) # shaded right pier
    # Dressed stone ashlar course lines
    for ay in (17, 21, 24):
        _fill(im, 6, ay, 26, ay + 1, rc("stone", 3))

    # 3. Twin arched belfry openings with suspended bronze bells (x=9..15, x=17..23)
    for bx in (9, 17):
        _fill(im, bx, 16, bx + 6, 25, rc("stone", 1))
        _fill(im, bx + 1, 15, bx + 5, 16, rc("stone", 1))
        _fill(im, bx + 1, 16, bx + 5, 24, rc("tile", 1))  # shaded arch recess
        _fill(im, bx + 2, 16, bx + 4, 17, rc("wood", 2))  # timber yoke
        # Cast bronze parish bell silhouette
        _fill(im, bx + 2, 17, bx + 4, 21, rc("yellow", 2))
        _fill(im, bx + 1, 20, bx + 5, 23, rc("yellow", 3))
        _fill(im, bx + 2, 18, bx + 3, 22, rc("yellow", 5))  # sunlit bronze highlight
        _set(im, bx + 3, 23, rc("wood", 3))                 # bell clapper
        # Stone arch sill
        _fill(im, bx, 24, bx + 6, 25, rc("cream", 6))

    # 4. Stepped Gothic/Romanesque gable pediment with terracotta cap tiles (y=6..14)
    gable_rows = [
        (13, 4, 28), (12, 5, 27), (11, 7, 25), (10, 8, 24),
        (9, 10, 22), (8, 11, 21), (7, 13, 19), (6, 14, 18),
    ]
    for y, x0, x1 in gable_rows:
        _fill(im, x0, y, x1, y + 1, rc("stone", 1))
        if x1 - x0 > 2:
            _fill(im, x0 + 1, y, x1 - 1, y + 1, rc("cream", 5))
            _set(im, x0 + 1, y, rc("rooftile", 4))  # terracotta coping cap
            _set(im, x1 - 2, y, rc("rooftile", 2))
    # Small quatrefoil rose lancet centered in pediment
    _fill(im, 14, 10, 18, 13, rc("stone", 2))
    _fill(im, 15, 11, 17, 12, rc("glass", 4))

    # 5. Gilded bronze Latin cross finial (y=1..6)
    _fill(im, 15, 1, 17, 6, rc("yellow", 2))
    _fill(im, 13, 2, 19, 4, rc("yellow", 2))
    _fill(im, 15, 1, 16, 6, rc("yellow", 5))
    _fill(im, 13, 2, 18, 3, rc("yellow", 5))
    return im


def make_m049_prop_glass_vault_2x2() -> Image.Image:
    """32x32 European Victorian botanical conservatory / Grand Palais iron-and-glass dome vault."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)

    # 1. Grounded carved limestone & verdigris curb plinth (y=25..31)
    _fill(im, 2, 29, 30, 32, rc("stone", 1))
    _fill(im, 3, 29, 29, 31, rc("cream", 4))
    _fill(im, 3, 28, 29, 29, rc("cream", 6))
    _fill(im, 3, 24, 29, 28, rc("midori", 1))
    _fill(im, 4, 25, 28, 28, rc("midori", 4))
    for rx in range(5, 28, 4):
        _fill(im, rx, 25, rx + 2, 28, rc("glass", 4))
        _set(im, rx, 25, rc("glass", 6))

    # 2. Arched wrought-iron conservatory lantern ribs + luminous glass panels (y=6..24)
    vault_rows = [
        (6, 12, 20), (7, 10, 22), (8, 8, 24), (9, 7, 25), (10, 6, 26),
        (11, 5, 27), (12, 4, 28), (13, 4, 28), (14, 3, 29), (15, 3, 29),
        (16, 3, 29), (17, 3, 29), (18, 3, 29), (19, 3, 29), (20, 3, 29),
        (21, 3, 29), (22, 3, 29), (23, 3, 29), (24, 3, 29),
    ]
    for y, x0, x1 in vault_rows:
        _fill(im, x0, y, x1, y + 1, rc("midori", 1))
        if x1 - x0 > 2:
            for x in range(x0 + 1, x1 - 1):
                frac = (x - x0) / max(1, (x1 - x0 - 1))
                if frac < 0.30:
                    col = rc("glass", 6) if y < 14 else rc("glass", 5)
                elif frac < 0.65:
                    col = rc("glass", 5) if y < 13 else rc("glass", 4)
                else:
                    col = rc("glass", 3)
                _set(im, x, y, col)
            # Oxidized verdigris iron vertical ribs
            for rib in (9, 15, 16, 22):
                if x0 + 1 < rib < x1 - 1:
                    _set(im, rib, y, rc("midori", 3 if rib < 16 else 2))
            # Subtle interior botanical palm foliage glow visible near base
            if 18 <= y <= 23:
                for gx in (6, 7, 11, 12, 13, 19, 20, 24):
                    if x0 + 1 <= gx < x1 - 1 and (gx + y) % 2 == 0:
                        _set(im, gx, y, rc("foliage", 4))

    # Horizontal wrought-iron purlin rings
    for py in (11, 16, 21):
        _fill(im, 4, py, 28, py + 1, rc("midori", 2))
        _fill(im, 5, py, 16, py + 1, rc("midori", 5))

    # 3. Ornamental ridge cresting lantern finial (y=2..6)
    _fill(im, 12, 4, 20, 6, rc("midori", 2))
    _fill(im, 13, 4, 19, 5, rc("midori", 6))
    _fill(im, 15, 2, 17, 5, rc("yellow", 4))
    _set(im, 15, 2, rc("yellow", 5))
    return im


def make_m049_prop_observatory_dome_2x2() -> Image.Image:
    """32x32 European civic planetarium & astronomy observatory dome on carved limestone drum."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)

    # 1. Grounded cylindrical European stone drum with brass azimuth gallery (y=21..31)
    _fill(im, 2, 29, 30, 32, rc("stone", 1))
    _fill(im, 3, 21, 29, 30, rc("stone", 2))
    _fill(im, 4, 22, 28, 29, rc("cream", 4))
    _fill(im, 4, 22, 11, 29, rc("cream", 6))
    _fill(im, 21, 22, 28, 29, rc("stone", 3))
    # Brass observation rail & starry navy gallery band
    _fill(im, 3, 21, 29, 22, rc("yellow", 3))
    _fill(im, 4, 21, 17, 22, rc("yellow", 5))
    _fill(im, 4, 24, 28, 27, rc("navy", 2))
    for sx in range(6, 27, 4):
        _fill(im, sx, 25, sx + 2, 26, rc("glass", 5))

    # 2. Ribbed zinc-and-copper European observatory hemisphere (y=3..21)
    dome_rows = [
        (3, 12, 20), (4, 10, 22), (5, 8, 24), (6, 7, 25), (7, 6, 26),
        (8, 5, 27), (9, 4, 28), (10, 4, 28), (11, 3, 29), (12, 3, 29),
        (13, 3, 29), (14, 3, 29), (15, 2, 30), (16, 2, 30), (17, 2, 30),
        (18, 2, 30), (19, 2, 30), (20, 2, 30),
    ]
    for y, x0, x1 in dome_rows:
        _fill(im, x0, y, x1, y + 1, rc("tile", 1))
        if x1 - x0 > 2:
            _fill(im, x0 + 1, y, x1 - 1, y + 1, rc("tile", 4))
            mid_l = x0 + max(2, (x1 - x0) // 3)
            _fill(im, x0 + 1, y, mid_l, y + 1, rc("coolwhite", 5))
            mid_r = x1 - max(2, (x1 - x0) // 4)
            _fill(im, mid_r, y, x1 - 1, y + 1, rc("tile", 2))
    _fill(im, 12, 2, 20, 3, rc("tile", 1))

    # Deep cobalt meridian telescope shutter slit + brass trim
    _fill(im, 13, 3, 19, 21, rc("navy", 1))
    _fill(im, 14, 4, 18, 20, rc("blue", 3))
    _fill(im, 15, 5, 17, 13, rc("glass", 5))
    _fill(im, 13, 4, 14, 20, rc("yellow", 3))
    _fill(im, 18, 4, 19, 20, rc("yellow", 2))
    # Horizontal dome plate seams
    for sy in (9, 15):
        _fill(im, 4, sy, 13, sy + 1, rc("tile", 3))
        _fill(im, 19, sy, 28, sy + 1, rc("tile", 2))
    return im


def make_m049_sign_apotheke_2x1() -> Image.Image:
    """32x16 European corner pharmacy signboard (`APOTHEKE / +` emerald cross + crimson plaque)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    # Dark wrought-iron frame + subtle underside lip
    _fill(im, 1, 2, 31, 15, rc("steel", 1))
    _fill(im, 2, 3, 30, 13, rc("white", 6))
    _fill(im, 2, 13, 30, 14, rc("coolwhite", 3))
    # Left glowing emerald-green European Pharmacy Cross badge (x=3..11)
    _fill(im, 3, 4, 11, 12, rc("green", 1))
    _fill(im, 4, 4, 10, 12, rc("green", 2))
    _fill(im, 6, 5, 8, 11, rc("green", 5))
    _fill(im, 4, 7, 10, 9, rc("green", 5))
    _set(im, 6, 7, rc("white", 6))
    _set(im, 7, 7, rc("green", 4))
    # Right classic European red-and-cream APOTHEKE banner (x=12..29)
    _fill(im, 12, 4, 29, 12, rc("red", 2))
    _fill(im, 12, 4, 29, 5, rc("yellow", 4))  # gilded hairline top border
    _fill(im, 13, 6, 28, 11, rc("cream", 6))
    # Stylized crimson Gothic/European "APOTHEKE" letter blocks
    for lx in (14, 17, 20, 23, 26):
        _fill(im, lx, 7, lx + 2, 10, rc("red", 3))
        _set(im, lx + 1, 8, rc("cream", 6))
    return im


def make_m049_sign_redcross_clinic_2x1() -> Image.Image:
    """32x16 European Hospital & Red Cross Clinic signboard (`KLINIK / HÔPITAL +`)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    # Brushed steel & slate frame + 3/4 underside shadow
    _fill(im, 1, 2, 31, 15, rc("tile", 1))
    _fill(im, 2, 3, 30, 13, rc("white", 6))
    _fill(im, 2, 13, 30, 14, rc("coolwhite", 2))
    # Left bold European Red Cross emblem on crisp ivory square (x=3..11)
    _fill(im, 3, 4, 11, 12, rc("coolwhite", 5))
    _fill(im, 6, 5, 8, 11, rc("red", 3))
    _fill(im, 4, 7, 10, 9, rc("red", 3))
    _fill(im, 6, 5, 7, 10, rc("red", 4))
    _fill(im, 4, 7, 9, 8, rc("red", 4))
    # Right European deep-navy clinical lettering bar (x=12..29)
    _fill(im, 12, 4, 29, 9, rc("navy", 2))
    _fill(im, 12, 4, 29, 5, rc("blue", 3))
    for lx in (13, 16, 19, 22, 25):
        _fill(im, lx, 6, lx + 2, 8, rc("white", 6))
    # Lower clinical teal accent bar
    _fill(im, 12, 9, 29, 12, rc("teal", 3))
    _fill(im, 14, 10, 27, 11, rc("white", 5))
    return im


def make_m049_sign_theater_canopy_3x1() -> Image.Image:
    """48x16 European Belle Époque / Art Nouveau cinema & playhouse theater marquee canopy."""
    im = Image.new("RGBA", (48, 16), TRANSPARENT)
    # Ornate burgundy & gilded-bronze European theater canopy housing
    _fill(im, 1, 2, 47, 15, rc("maple", 1))
    _fill(im, 2, 1, 46, 3, rc("yellow", 3))   # gilded cresting crown
    _fill(im, 4, 1, 44, 2, rc("yellow", 5))
    _fill(im, 2, 3, 46, 13, rc("maple", 2))
    # Warm ivory illuminated playbill board (x=4..44, y=4..12)
    _fill(im, 4, 4, 44, 12, rc("cream", 6))
    _fill(im, 4, 11, 44, 12, rc("cream", 4))
    # Warm golden marquee bulbs along rails
    for bx in range(3, 45, 3):
        _set(im, bx, 3, rc("yellow", 5))
        _set(im, bx + 1, 3, rc("cream", 6))
        _set(im, bx, 12, rc("yellow", 5))
        _set(im, bx + 1, 12, rc("cream", 6))
    for by in (5, 7, 9, 11):
        _set(im, 2, by, rc("yellow", 5))
        _set(im, 45, by, rc("yellow", 5))
    # Deep navy & crimson European playbill typography ("THÉÂTRE / KINO")
    for tx in (6, 10, 14, 18, 23, 27, 31, 35, 39):
        _fill(im, tx, 5, tx + 3, 8, rc("navy", 2))
        _set(im, tx + 1, 6, rc("cream", 6))
    for tx in (9, 14, 19, 24, 29, 34, 38):
        _fill(im, tx, 9, tx + 3, 11, rc("red", 3))
    # Recessed dark bronze canopy underside soffit with warm downlights
    _fill(im, 2, 13, 46, 15, rc("wood", 2))
    for dx in range(6, 44, 6):
        _fill(im, dx, 13, dx + 2, 14, rc("yellow", 4))
    return im


def build_bespoke_parts() -> list[str]:
    """Generate and save all 6 bespoke m049_* parts with strict validation."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    specs = [
        ("m049_prop_bell_gable_2x2", make_m049_prop_bell_gable_2x2()),
        ("m049_prop_glass_vault_2x2", make_m049_prop_glass_vault_2x2()),
        ("m049_prop_observatory_dome_2x2", make_m049_prop_observatory_dome_2x2()),
        ("m049_sign_apotheke_2x1", make_m049_sign_apotheke_2x1()),
        ("m049_sign_redcross_clinic_2x1", make_m049_sign_redcross_clinic_2x1()),
        ("m049_sign_theater_canopy_3x1", make_m049_sign_theater_canopy_3x1()),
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
# 20 Distinct European University, Hospital, Church & Cultural Buildings
# ---------------------------------------------------------------------------

def build_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Historic stone university quadrangle wing (14x9)
    b1_stamps: list[dict[str, Any]] = [
        # Main limestone quadrangle wings with 3-row mansard roof (y=1..3)
        *sloped_roof("eu_roof_mansard", 0, 1, 14, 3),
        *wall_block("eu_wall_haussmann", 0, 4, 14, 5, ground_floor=True),
        # Central raised clock pavilion (x=5..9, y=0..8, 2-row solid zinc deck y=0..1)
        deck_9("eu_deck_zinc", 5, 0, 4, 2),
        *wall_block("eu_wall_haussmann", 5, 2, 4, 7, ground_floor=True),
        # Mansard dormers on wing slopes
        *win_row("eu_win_dormer", [1, 3, 10, 12], 2),
        # Upper lecture & seminar arched and balconette windows
        *win_row("eu_win_arched", [1, 2, 3, 4, 9, 10, 11, 12], 5),
        *win_row("eu_win_french_balc", [1, 3, 10, 12], 6),
        *win_row("eu_win_casement_lit", [2, 4, 9, 11], 6),
        *win_row("eu_win_arched", [1, 2, 3, 4, 9, 10, 11, 12], 7),
        # Central pavilion arched gallery windows + civic plaque + grand quadrangle archways
        *win_row("eu_win_arched", [6, 7], 4),
        *win_row("eu_win_french_balc", [6, 7], 6),
        st("gl_sign_civic_2x1", 6, 7),
        st("eu_door_haussmann_2x1", 6, 8),
        st("eu_door_med_1x1", 1, 8),
        st("eu_door_med_1x1", 12, 8),
        *win_row("eu_win_casement_lit", [3, 4, 9, 10], 8),
        # Grounded rooftop clock gable on central zinc deck + chimney pots on mansard roof
        st("eu_prop_clock_2x2", 6, 0),
        st("eu_prop_chimney_pots", 2, 2),
        st("eu_prop_chimney_pots", 11, 2),
    ]
    buildings.append({
        "id": "m049_01_eu_uni_quad_wing",
        "nameKo": "유럽 역사적 석조 대학 본관동",
        "nameEn": "Historic Stone University Quadrangle Wing",
        "category": "civic",
        "style": "eu",
        "interior": "university",
        "width": 14,
        "height": 9,
        "doorEvents": [
            {"x": 6, "y": 8, "w": 2, "h": 1, "label": "대학 본관 중앙 아치 정문"},
            {"x": 1, "y": 8, "w": 1, "h": 1, "label": "서측 강의동 출입구"},
            {"x": 12, "y": 8, "w": 1, "h": 1, "label": "동측 학부동 출입구"},
        ],
        "tags": ["대학교", "석조", "본관", "중정", "시계탑", "university", "quadrangle", "campus", "stone", "historic"],
        "stamps": b1_stamps,
    })

    # 2. Modern European science research hall (14x10)
    b2_stamps: list[dict[str, Any]] = [
        # Left Nordic contemporary research block (x=0..9, y=1..9, 2-row deck y=1..2)
        deck_9("eu_deck_nordic", 0, 1, 9, 2),
        *wall_block("eu_wall_nordic", 0, 3, 9, 7, ground_floor=True),
        # Right raised glass science atrium tower (x=8..14, y=0..9, 2-row steel deck y=0..1)
        deck_9("gl_deck_steel", 8, 0, 6, 2),
        *wall_block("gl_wall_glass_dubai", 8, 2, 6, 8, ground_floor=True),
        # Laboratory daylight ribbons & wide apparatus bays
        *win_row("gl_win_ribbon", [1, 2, 3, 4, 5, 6], 4),
        *win_row("eu_win_casement_lit", [1, 3, 5], 5),
        *win_row("gl_win_ribbon", [2, 4, 6], 5),
        st("gl_win_factory_2x1", 1, 7),
        st("gl_win_factory_2x1", 5, 7),
        *win_row("gl_win_ribbon", [9, 10, 11, 12], 3),
        *win_row("gl_win_ribbon", [9, 10, 11, 12], 5),
        *win_row("eu_win_casement_lit", [9, 11], 7),
        *win_row("gl_win_ribbon", [10, 12], 7),
        # Ground-floor glass exhibition windows + civic sign + main & lab entrances
        st("gl_win_shop_2x1", 1, 9),
        st("gl_win_shop_2x1", 5, 9),
        st("gl_sign_civic_2x1", 10, 8),
        st("eu_door_glass_2x1", 10, 9),
        st("gl_door_apt_1x1", 3, 9),
        # Grounded rooftop cooling tower, solar arrays, HVAC & telemetry dishes
        st("gl_prop_cooling_tower_2x2", 1, 1),
        st("eu_prop_solar_2x1", 4, 1),
        st("gl_prop_hvac", 6, 1),
        st("gl_prop_sat_dish", 9, 0),
        st("gl_prop_antenna", 12, 0),
    ]
    buildings.append({
        "id": "m049_02_eu_science_research_hall",
        "nameKo": "유럽 현대 과학연구동",
        "nameEn": "Modern European Science Research Hall",
        "category": "civic",
        "style": "eu",
        "interior": "university",
        "width": 14,
        "height": 10,
        "doorEvents": [
            {"x": 10, "y": 9, "w": 2, "h": 1, "label": "과학연구동 유리 아트리움 정문"},
            {"x": 3, "y": 9, "w": 1, "h": 1, "label": "실험실 연구동 출입구"},
        ],
        "tags": ["대학교", "과학관", "연구동", "실험실", "현대건축", "science", "research", "lab", "university", "modern"],
        "stamps": b2_stamps,
    })

    # 3. University collegiate library (14x9)
    b3_stamps: list[dict[str, Any]] = [
        # Symmetrical Baroque ochre reading wings (x=0..14, y=1..8, 2-row zinc deck y=1..2)
        deck_9("eu_deck_zinc", 0, 1, 14, 2),
        *wall_block("eu_wall_ochre", 0, 3, 14, 6, ground_floor=True),
        # Raised central Haussmann limestone reading rotunda (x=4..10, y=0..8, 2-row zinc deck y=0..1)
        deck_9("eu_deck_zinc", 4, 0, 6, 2),
        *wall_block("eu_wall_haussmann", 4, 2, 6, 7, ground_floor=True),
        # Tall arched collegiate reading room windows
        *win_row("eu_win_arched", [1, 2, 3, 10, 11, 12], 4),
        *win_row("eu_win_arched", [1, 2, 3, 10, 11, 12], 6),
        *win_row("eu_win_arched", [5, 6, 7, 8], 3),
        *win_row("eu_win_casement_lit", [5, 8], 5),
        *win_row("eu_win_arched", [6, 7], 5),
        # Central plaque + main arched library portal & side archive doors
        st("gl_sign_civic_2x1", 6, 7),
        st("eu_door_haussmann_2x1", 6, 8),
        st("eu_door_glass_2x1", 1, 8),
        st("eu_door_glass_2x1", 11, 8),
        *win_row("eu_win_casement_lit", [4, 9], 8),
        # Central iron-and-glass reading vault + wing reading skylights on solid decks
        st("m049_prop_glass_vault_2x2", 6, 0),
        st("eu_prop_skylight_2x1", 1, 1),
        st("eu_prop_skylight_2x1", 11, 1),
    ]
    buildings.append({
        "id": "m049_03_eu_collegiate_library",
        "nameKo": "유럽 대학 중앙도서관",
        "nameEn": "University Collegiate Library",
        "category": "civic",
        "style": "eu",
        "interior": "library",
        "width": 14,
        "height": 9,
        "doorEvents": [
            {"x": 6, "y": 8, "w": 2, "h": 1, "label": "중앙 도서관 정문"},
            {"x": 1, "y": 8, "w": 2, "h": 1, "label": "서편 고문서 열람실 입구"},
            {"x": 11, "y": 8, "w": 2, "h": 1, "label": "동편 자료실 입구"},
        ],
        "tags": ["도서관", "중앙도서관", "대학교", "열람실", "유리천장", "library", "collegiate", "university", "campus"],
        "stamps": b3_stamps,
    })

    # 4. Brick student residence hall (12x10)
    b4_stamps: list[dict[str, Any]] = [
        # 3-row red clay tile European pitched roof (y=0..2)
        *sloped_roof("eu_roof_red", 0, 0, 12, 3),
        *wall_block("eu_wall_victorian", 0, 3, 12, 7, ground_floor=True),
        # Attic dormers on pitched roof slope row (y=1)
        *win_row("eu_win_dormer", [3, 5, 6, 8], 1),
        # 5 floors of lively student rooms (alternating lit & unlit casements)
        *win_row("eu_win_casement", [1, 3, 5, 8, 10], 4),
        *win_row("eu_win_casement_lit", [2, 4, 7, 9], 4),
        *win_row("eu_win_casement_lit", [1, 4, 7, 10], 5),
        *win_row("eu_win_casement", [2, 3, 5, 8, 9], 5),
        *win_row("eu_win_casement", [1, 2, 5, 8, 10], 6),
        *win_row("eu_win_casement_lit", [3, 4, 7, 9], 6),
        *win_row("eu_win_french_balc", [1, 4, 7, 10], 7),
        *win_row("eu_win_casement_lit", [2, 3, 8, 9], 7),
        # Ground-floor student lounge + striped cafe canopy + main residence doors
        st("eu_win_shop_2x1", 1, 9),
        st("eu_win_casement_lit", 3, 9),
        st("eu_win_shop_2x1", 8, 9),
        st("eu_awning_cafe_2x1", 5, 8),
        st("eu_door_pub_2x1", 5, 9),
        st("eu_door_med_1x1", 10, 9),
        st("eu_prop_flowerbox_1x1", 3, 8),
        st("eu_prop_flowerbox_1x1", 8, 8),
        # Grounded chimney pots on red-tile roof slope
        st("eu_prop_chimney_pots", 1, 1),
        st("eu_prop_chimney_pots", 10, 1),
    ]
    buildings.append({
        "id": "m049_04_eu_brick_student_dorm",
        "nameKo": "유럽 벽돌 대학 기숙사",
        "nameEn": "Brick Student Residence Hall",
        "category": "residential",
        "style": "eu",
        "interior": "apartment",
        "width": 12,
        "height": 10,
        "doorEvents": [
            {"x": 5, "y": 9, "w": 2, "h": 1, "label": "기숙사 중앙 현관"},
            {"x": 10, "y": 9, "w": 1, "h": 1, "label": "동측 계단실 출입구"},
        ],
        "tags": ["기숙사", "적벽돌", "대학교", "학생", "dormitory", "residence-hall", "brick", "university", "campus"],
        "stamps": b4_stamps,
    })

    # 5. European gymnasium & lycée school (14x8)
    b5_stamps: list[dict[str, Any]] = [
        # Long neoclassical ochre school wings with 2-row slate pitched roof (y=1..2)
        *sloped_roof("eu_roof_slate", 0, 1, 14, 2),
        *wall_block("eu_wall_ochre", 0, 3, 14, 5, ground_floor=True),
        # Raised central Haussmann stone clock pavilion (x=5..9, y=0..7, 2-row zinc deck y=0..1)
        deck_9("eu_deck_zinc", 5, 0, 4, 2),
        *wall_block("eu_wall_haussmann", 5, 2, 4, 6, ground_floor=True),
        # Classroom rows across both academic wings
        *win_row("eu_win_casement", [1, 3, 10, 12], 4),
        *win_row("eu_win_casement_lit", [2, 4, 9, 11], 4),
        *win_row("eu_win_casement_lit", [1, 3, 10, 12], 5),
        *win_row("eu_win_casement", [2, 4, 9, 11], 5),
        *win_row("eu_win_arched", [1, 2, 3, 4, 9, 10, 11, 12], 6),
        # Central assembly-hall arched windows + civic sign + portals
        *win_row("eu_win_arched", [6, 7], 3),
        *win_row("eu_win_french_balc", [6, 7], 5),
        st("gl_sign_civic_2x1", 6, 6),
        st("eu_door_haussmann_2x1", 6, 7),
        st("eu_door_med_1x1", 1, 7),
        st("eu_door_med_1x1", 12, 7),
        *win_row("eu_win_casement", [3, 4, 9, 10], 7),
        # Grounded clock gable on central zinc deck + twin chimneys on slate roof
        st("eu_prop_clock_2x2", 6, 0),
        st("eu_prop_chimney_pots", 2, 1),
        st("eu_prop_chimney_pots", 11, 1),
    ]
    buildings.append({
        "id": "m049_05_eu_gymnasium_lycee",
        "nameKo": "유럽 김나지움·리세 고등학교",
        "nameEn": "European Gymnasium and Lycee School",
        "category": "civic",
        "style": "eu",
        "interior": "school",
        "width": 14,
        "height": 8,
        "doorEvents": [
            {"x": 6, "y": 7, "w": 2, "h": 1, "label": "김나지움 중앙 현관"},
            {"x": 1, "y": 7, "w": 1, "h": 1, "label": "서편 교실동 출입구"},
            {"x": 12, "y": 7, "w": 1, "h": 1, "label": "동편 강당동 출입구"},
        ],
        "tags": ["고등학교", "김나지움", "리세", "학교", "시계탑", "gymnasium", "lycee", "high-school", "school"],
        "stamps": b5_stamps,
    })

    # 6. Neighborhood stone primary school (10x7)
    b6_stamps: list[dict[str, Any]] = [
        # Warm Mediterranean/European terracotta pitched roof (3 rows y=0..2)
        *sloped_roof("eu_roof_terra", 0, 0, 10, 3),
        *wall_block("eu_wall_med", 0, 3, 10, 4, ground_floor=True),
        # Sunlit shuttered & lit classroom windows
        *win_row("eu_win_shutter", [1, 3, 6, 8], 4),
        *win_row("eu_win_casement_lit", [2, 4, 5, 7], 4),
        *win_row("eu_win_casement_lit", [1, 2, 7, 8], 5),
        # Striped school courtyard awning + timber double doorway + side entrance
        st("eu_awning_gelato_2x1", 4, 5),
        st("eu_door_pub_2x1", 4, 6),
        st("eu_door_med_1x1", 8, 6),
        st("eu_win_shop_2x1", 1, 6),
        st("eu_prop_flowerbox_1x1", 3, 5),
        st("eu_prop_flowerbox_1x1", 6, 5),
        # Grounded skylight & chimney pots on terracotta slope
        st("eu_prop_skylight_2x1", 4, 1),
        st("eu_prop_chimney_pots", 1, 1),
        st("eu_prop_chimney_pots", 8, 1),
    ]
    buildings.append({
        "id": "m049_06_eu_stone_primary_school",
        "nameKo": "유럽 동네 석조 초등학교",
        "nameEn": "Neighborhood Stone Primary School",
        "category": "civic",
        "style": "eu",
        "interior": "school",
        "width": 10,
        "height": 7,
        "doorEvents": [
            {"x": 4, "y": 6, "w": 2, "h": 1, "label": "초등학교 정문"},
            {"x": 8, "y": 6, "w": 1, "h": 1, "label": "운동장 쪽문"},
        ],
        "tags": ["초등학교", "학교", "석조", "테라코타", "primary-school", "elementary", "school", "neighborhood"],
        "stamps": b6_stamps,
    })

    # 7. Metropolitan university hospital with helipad (15x13)
    b7_stamps: list[dict[str, Any]] = [
        # Broad clinical & emergency podium base (x=0..15, y=5..12, 2-row steel deck y=5..6)
        deck_9("gl_deck_steel", 0, 5, 15, 2),
        *wall_block("gl_wall_civic_white", 0, 7, 15, 6, ground_floor=True),
        # Towering 11-wide inpatient hospital block (x=2..13, y=0..12, 3-row conc helipad deck y=0..2)
        deck_9("gl_deck_conc", 2, 0, 11, 3),
        *wall_block("gl_wall_civic_white", 2, 3, 11, 10, ground_floor=True),
        # Central gleaming glass clinical research core (x=5..10, y=3..12)
        *wall_block("gl_wall_glass_dubai", 5, 3, 5, 10, ground_floor=True),
        # High-density hospital inpatient ward & glass atrium windows
        *win_row("gl_win_ribbon", [3, 4, 6, 7, 8, 10, 11], 4),
        *win_row("eu_win_casement_lit", [3, 11], 5),
        *win_row("gl_win_ribbon", [4, 6, 7, 8, 10], 5),
        *win_row("gl_win_ribbon", [3, 4, 6, 7, 8, 10, 11], 6),
        *win_row("gl_win_ribbon", [3, 4, 6, 7, 8, 10, 11], 7),
        *win_row("gl_win_ribbon", [1, 3, 4, 6, 7, 8, 10, 11, 13], 8),
        *win_row("eu_win_casement_lit", [1, 4, 10, 13], 9),
        *win_row("gl_win_ribbon", [3, 6, 7, 8, 11], 9),
        # European Red Cross clinical signage + ER ambulance bay + main & outpatient lobbies
        st("m049_sign_redcross_clinic_2x1", 1, 10),
        st("m049_sign_redcross_clinic_2x1", 6, 10),
        st("gl_sign_civic_2x1", 12, 10),
        st("gl_sign_hospital_1x1", 5, 11),
        st("gl_sign_hospital_1x1", 8, 11),
        st("gl_awning_red_2x1", 1, 11),
        st("gl_awning_teal_2x1", 6, 11),
        st("gl_door_loading_2x1", 1, 12),
        st("eu_door_glass_2x1", 6, 12),
        st("gl_door_civic_2x1", 12, 12),
        st("gl_win_shop_2x1", 4, 12),
        st("gl_win_shop_2x1", 9, 12),
        # Grounded rooftop 3x3 helipad + elevator penthouse + cooling tower on 3-row conc deck
        st("gl_prop_penthouse_2x2", 3, 0),
        st("gl_prop_helipad_3x3", 6, 0),
        st("gl_prop_cooling_tower_2x2", 10, 0),
        st("gl_prop_hvac", 1, 5),
        st("gl_prop_antenna", 13, 5),
    ]
    buildings.append({
        "id": "m049_07_eu_metro_univ_hospital",
        "nameKo": "유럽 광역 대학병원 (헬기장)",
        "nameEn": "Metropolitan University Hospital with Helipad",
        "category": "civic",
        "style": "eu",
        "interior": "hospital",
        "width": 15,
        "height": 13,
        "doorEvents": [
            {"x": 6, "y": 12, "w": 2, "h": 1, "label": "대학병원 메인 로비"},
            {"x": 1, "y": 12, "w": 2, "h": 1, "label": "권역응급센터 구급차 베이"},
            {"x": 12, "y": 12, "w": 2, "h": 1, "label": "외래진료동 출입구"},
        ],
        "tags": ["대학병원", "종합병원", "응급실", "헬기장", "적십자", "hospital", "university-hospital", "helipad", "medical"],
        "stamps": b7_stamps,
    })

    # 8. Historic red-cross clinic (12x8)
    b8_stamps: list[dict[str, Any]] = [
        # Historic Victorian brick hospital wings with 3-row mansard roof (y=1..3)
        *sloped_roof("eu_roof_mansard", 0, 1, 12, 3),
        *wall_block("eu_wall_victorian", 0, 4, 12, 4, ground_floor=True),
        # Central limestone pavilion with raised zinc deck (x=4..8, y=0..7)
        deck_9("eu_deck_zinc", 4, 0, 4, 2),
        *wall_block("eu_wall_haussmann", 4, 2, 4, 6, ground_floor=True),
        # Mansard dormers + warm sunlit ward windows
        *win_row("eu_win_dormer", [1, 10], 2),
        *win_row("eu_win_arched", [1, 2, 3, 8, 9, 10], 5),
        *win_row("eu_win_casement_lit", [1, 3, 8, 10], 6),
        *win_row("eu_win_casement", [2, 9], 6),
        *win_row("eu_win_arched", [5, 6], 3),
        *win_row("eu_win_casement_lit", [5, 6], 4),
        # Red Cross clinic plaque + hospital emblem + grand & ambulance-side entrances
        st("m049_sign_redcross_clinic_2x1", 5, 5),
        st("gl_awning_red_2x1", 5, 6),
        st("eu_door_haussmann_2x1", 5, 7),
        st("eu_door_med_1x1", 1, 7),
        st("eu_door_med_1x1", 10, 7),
        *win_row("eu_win_casement_lit", [2, 3, 8, 9], 7),
        # Grounded oxidized copper cupola on central zinc deck + brick chimney stacks
        st("eu_prop_cupola_2x2", 5, 0),
        st("eu_prop_chimney_pots", 2, 2),
        st("eu_prop_chimney_pots", 9, 2),
    ]
    buildings.append({
        "id": "m049_08_eu_historic_redcross_clinic",
        "nameKo": "유럽 역사적 적십자 병원",
        "nameEn": "Historic Red-Cross Clinic",
        "category": "civic",
        "style": "eu",
        "interior": "hospital",
        "width": 12,
        "height": 8,
        "doorEvents": [
            {"x": 5, "y": 7, "w": 2, "h": 1, "label": "적십자 병원 정문"},
            {"x": 1, "y": 7, "w": 1, "h": 1, "label": "서편 진료실 출입구"},
            {"x": 10, "y": 7, "w": 1, "h": 1, "label": "동편 응급실 출입구"},
        ],
        "tags": ["적십자", "병원", "클리닉", "벽돌", "근대건축", "red-cross", "clinic", "hospital", "historic"],
        "stamps": b8_stamps,
    })

    # 9. Corner European Apotheke pharmacy (7x7)
    b9_stamps: list[dict[str, Any]] = [
        # Compact Baroque ochre corner townhouse with 3-row mansard roof (y=0..2)
        *sloped_roof("eu_roof_mansard", 0, 0, 7, 3),
        *wall_block("eu_wall_ochre", 0, 3, 7, 4, ground_floor=True),
        # Attic dormers + Parisian balconette upper flats
        *win_row("eu_win_dormer", [1, 5], 1),
        *win_row("eu_win_french_balc", [1, 3, 5], 3),
        *win_row("eu_win_casement_lit", [1, 5], 4),
        st("eu_win_casement", 3, 4),
        # Iconic green-cross Apotheke sign + teal awning + pharmacy showcase & door
        st("m049_sign_apotheke_2x1", 4, 5),
        st("gl_awning_teal_2x1", 1, 5),
        st("eu_win_shop_2x1", 1, 6),
        st("eu_door_pub_2x1", 4, 6),
        # Grounded chimney pots on mansard roof
        st("eu_prop_chimney_pots", 3, 1),
    ]
    buildings.append({
        "id": "m049_09_eu_corner_apotheke",
        "nameKo": "유럽 모퉁이 약국 (아포테케)",
        "nameEn": "Corner European Apotheke Pharmacy",
        "category": "commercial",
        "style": "eu",
        "interior": "pharmacy",
        "width": 7,
        "height": 7,
        "doorEvents": [
            {"x": 4, "y": 6, "w": 2, "h": 1, "label": "아포테케 약국 출입구"},
        ],
        "tags": ["약국", "아포테케", "파마시", "모퉁이", "apotheke", "pharmacy", "pharmacie", "clinic", "corner"],
        "stamps": b9_stamps,
    })

    # 10. Urban parish stone church with bell gable (10x11)
    b10_stamps: list[dict[str, Any]] = [
        # Main stone church nave with 3-row slate pitched roof (x=0..10, y=2..4)
        *sloped_roof("eu_roof_slate", 0, 2, 10, 3),
        *wall_block("eu_wall_haussmann", 0, 5, 10, 6, ground_floor=True),
        # Central raised limestone bell-gable facade tower (x=3..7, y=0..10, 2-row zinc deck y=0..1)
        deck_9("eu_deck_zinc", 3, 0, 4, 2),
        *wall_block("eu_wall_haussmann", 3, 2, 4, 9, ground_floor=True),
        # Stained-glass lancet & arched parish windows across nave and bell tower
        *win_row("eu_win_arched", [4, 5], 3),
        *win_row("eu_win_arched", [4, 5], 5),
        *win_row("eu_win_arched", [1, 2, 7, 8], 6),
        *win_row("eu_win_arched", [4, 5], 7),
        *win_row("eu_win_arched", [1, 2, 7, 8], 8),
        # Monumental church portal + side chapel entrance
        st("eu_door_haussmann_2x1", 4, 10),
        st("eu_door_med_1x1", 1, 10),
        st("eu_win_arched", 8, 10),
        # Grounded stone parish bell-gable with twin bronze bells & gilded cross
        st("m049_prop_bell_gable_2x2", 4, 0),
    ]
    buildings.append({
        "id": "m049_10_eu_parish_stone_church",
        "nameKo": "유럽 석조 교구 성당·종루",
        "nameEn": "Urban Parish Stone Church with Bell Gable",
        "category": "civic",
        "style": "eu",
        "interior": "church",
        "width": 10,
        "height": 11,
        "doorEvents": [
            {"x": 4, "y": 10, "w": 2, "h": 1, "label": "성당 중앙 대문"},
            {"x": 1, "y": 10, "w": 1, "h": 1, "label": "측면 예배당 출입구"},
        ],
        "tags": ["성당", "교회", "석조", "종루", "종탑", "parish", "church", "bell-gable", "stone", "chapel"],
        "stamps": b10_stamps,
    })

    # 11. Modern minimalist concrete church (9x10)
    b11_stamps: list[dict[str, Any]] = [
        # Minimalist concrete sanctuary nave (x=0..9, y=3..9, 2-row concrete deck y=3..4)
        deck_9("gl_deck_conc", 0, 3, 9, 2),
        *wall_block("gl_wall_civic_white", 0, 5, 9, 5, ground_floor=True),
        # Asymmetric tall minimalist concrete bell tower on left (x=0..4, y=0..9, 2-row conc deck y=0..1)
        deck_9("gl_deck_conc", 0, 0, 4, 2),
        *wall_block("gl_wall_panelka", 0, 2, 4, 8, ground_floor=True),
        # Vertical slit sanctuary light shafts & clean clerestory glazing
        st("gl_win_ribbon", 1, 3),
        st("gl_win_ribbon", 2, 3),
        st("gl_win_ribbon", 1, 5),
        st("gl_win_ribbon", 2, 5),
        *win_row("eu_win_arched", [5, 6, 7], 6),
        *win_row("gl_win_ribbon", [5, 6, 7], 7),
        # Clean glass sanctuary doors + tower vestry door
        st("eu_door_glass_2x1", 5, 9),
        st("gl_door_apt_1x1", 1, 9),
        # Grounded bell-gable & nave roof skylight on solid concrete decks
        st("m049_prop_bell_gable_2x2", 1, 0),
        st("eu_prop_skylight_2x1", 5, 3),
    ]
    buildings.append({
        "id": "m049_11_eu_minimalist_concrete_church",
        "nameKo": "유럽 현대 미니멀 콘크리트 성당",
        "nameEn": "Modern Minimalist Concrete Church",
        "category": "civic",
        "style": "eu",
        "interior": "church",
        "width": 9,
        "height": 10,
        "doorEvents": [
            {"x": 5, "y": 9, "w": 2, "h": 1, "label": "성당 유리 현관"},
            {"x": 1, "y": 9, "w": 1, "h": 1, "label": "종탑 사제관 출입구"},
        ],
        "tags": ["성당", "현대성당", "콘크리트", "미니멀", "교회", "modern-church", "minimalist", "concrete", "church"],
        "stamps": b11_stamps,
    })

    # 12. Contemporary sculpture & art gallery (13x8)
    b12_stamps: list[dict[str, Any]] = [
        # Left Kunsthalle white concrete gallery hall (x=0..8, y=1..7, 2-row Nordic deck y=1..2)
        deck_9("eu_deck_nordic", 0, 1, 8, 2),
        *wall_block("gl_wall_civic_white", 0, 3, 8, 5, ground_floor=True),
        # Right raised glass sculpture atrium (x=7..13, y=0..7, 2-row steel deck y=0..1)
        deck_9("gl_deck_steel", 7, 0, 6, 2),
        *wall_block("gl_wall_glass_dubai", 7, 2, 6, 6, ground_floor=True),
        # Double-height gallery daylight bays & vitrines
        st("gl_win_factory_2x1", 1, 4),
        st("gl_win_factory_2x1", 4, 4),
        *win_row("gl_win_ribbon", [8, 9, 10, 11], 3),
        *win_row("gl_win_ribbon", [8, 9, 10, 11], 5),
        # Gallery banner + sculpture showcase + dual entrances
        st("gl_sign_civic_2x1", 9, 6),
        st("eu_door_glass_2x1", 9, 7),
        st("gl_door_civic_2x1", 2, 7),
        st("gl_win_shop_2x1", 4, 7),
        # Grounded rooftop iron-glass atrium vault, skylight & solar array
        st("m049_prop_glass_vault_2x2", 1, 1),
        st("eu_prop_skylight_2x1", 4, 1),
        st("eu_prop_solar_2x1", 9, 0),
    ]
    buildings.append({
        "id": "m049_12_eu_contemporary_art_gallery",
        "nameKo": "유럽 현대미술·조각 갤러리",
        "nameEn": "Contemporary Sculpture and Art Gallery",
        "category": "civic",
        "style": "eu",
        "interior": "museum",
        "width": 13,
        "height": 8,
        "doorEvents": [
            {"x": 9, "y": 7, "w": 2, "h": 1, "label": "현대미술관 유리 아트리움 정문"},
            {"x": 2, "y": 7, "w": 2, "h": 1, "label": "조각 전시관 출입구"},
        ],
        "tags": ["미술관", "갤러리", "조각관", "현대미술", "문화시설", "art-gallery", "sculpture", "museum", "kunsthalle"],
        "stamps": b12_stamps,
    })

    # 13. Historic cinema & playhouse theater (11x9)
    b13_stamps: list[dict[str, Any]] = [
        # Historic Belle Époque playhouse wings (x=0..11, y=1..8, 2-row mansard roof y=1..2)
        *sloped_roof("eu_roof_mansard", 0, 1, 11, 2),
        *wall_block("eu_wall_victorian", 0, 3, 11, 6, ground_floor=True),
        # Raised central Haussmann grand foyer bay (x=3..8, y=0..8, 2-row zinc deck y=0..1)
        deck_9("eu_deck_zinc", 3, 0, 5, 2),
        *wall_block("eu_wall_haussmann", 3, 2, 5, 7, ground_floor=True),
        # Ornate foyer balconettes & arched auditorium windows
        *win_row("eu_win_arched", [1, 2, 8, 9], 4),
        *win_row("eu_win_french_balc", [4, 5, 6], 4),
        *win_row("eu_win_casement_lit", [1, 2, 8, 9], 6),
        *win_row("eu_win_arched", [4, 5, 6], 6),
        # Iconic Art Nouveau illuminated marquee canopy + grand entrance + poster showcases
        st("m049_sign_theater_canopy_3x1", 4, 7),
        st("eu_door_pub_2x1", 4, 8),
        st("eu_door_med_1x1", 6, 8),
        st("eu_win_shop_2x1", 1, 8),
        st("eu_win_shop_2x1", 8, 8),
        # Grounded oxidized copper cupola on central foyer deck + flanking chimneys
        st("eu_prop_cupola_2x2", 4, 0),
        st("eu_prop_chimney_pots", 1, 1),
        st("eu_prop_chimney_pots", 9, 1),
    ]
    buildings.append({
        "id": "m049_13_eu_historic_cinema_theater",
        "nameKo": "유럽 역사적 극장·시네마",
        "nameEn": "Historic Cinema and Playhouse Theater",
        "category": "commercial",
        "style": "eu",
        "interior": "theater",
        "width": 11,
        "height": 9,
        "doorEvents": [
            {"x": 4, "y": 8, "w": 2, "h": 1, "label": "극장 중앙 로비 정문"},
            {"x": 6, "y": 8, "w": 1, "h": 1, "label": "매표소·소극장 입구"},
        ],
        "tags": ["극장", "시네마", "영화관", "공연장", "마퀴", "cinema", "theater", "playhouse", "historic"],
        "stamps": b13_stamps,
    })

    # 14. Botanical conservatory glasshouse (12x8)
    b14_stamps: list[dict[str, Any]] = [
        # Flanking iron-and-glass botanical wings (x=0..12, y=1..7, 2-row steel deck y=1..2)
        deck_9("gl_deck_steel", 0, 1, 12, 2),
        *wall_block("gl_wall_glass_dubai", 0, 3, 12, 5, ground_floor=True),
        # Raised central limestone-framed palm house rotunda (x=4..8, y=0..7, 2-row steel deck y=0..1)
        deck_9("gl_deck_steel", 4, 0, 4, 2),
        *wall_block("eu_wall_haussmann", 4, 2, 4, 6, ground_floor=True),
        # Tall greenhouse glazing bays & lush flowerboxes
        st("gl_win_factory_2x1", 1, 4),
        st("gl_win_factory_2x1", 9, 4),
        st("gl_win_factory_2x1", 1, 6),
        st("gl_win_factory_2x1", 9, 6),
        *win_row("eu_win_arched", [5, 6], 3),
        *win_row("eu_win_arched", [5, 6], 5),
        st("eu_prop_flowerbox_1x1", 3, 6),
        st("eu_prop_flowerbox_1x1", 8, 6),
        st("eu_prop_flowerbox_1x1", 4, 6),
        st("eu_prop_flowerbox_1x1", 7, 6),
        # Conservatory entrances
        st("eu_door_glass_2x1", 5, 7),
        st("eu_door_med_1x1", 1, 7),
        st("eu_door_med_1x1", 10, 7),
        # Grounded central Victorian iron-glass dome vault + flanking skylights
        st("m049_prop_glass_vault_2x2", 5, 0),
        st("eu_prop_skylight_2x1", 1, 1),
        st("eu_prop_skylight_2x1", 9, 1),
    ]
    buildings.append({
        "id": "m049_14_eu_botanical_conservatory",
        "nameKo": "유럽 식물원 유리온실",
        "nameEn": "Botanical Conservatory Glasshouse",
        "category": "civic",
        "style": "eu",
        "interior": "conservatory",
        "width": 12,
        "height": 8,
        "doorEvents": [
            {"x": 5, "y": 7, "w": 2, "h": 1, "label": "중앙 유리온실 정문"},
            {"x": 1, "y": 7, "w": 1, "h": 1, "label": "서편 열대식물관 입구"},
            {"x": 10, "y": 7, "w": 1, "h": 1, "label": "동편 정원 출입구"},
        ],
        "tags": ["식물원", "유리온실", "온실", "컨서버토리", "botanical", "conservatory", "glasshouse", "greenhouse"],
        "stamps": b14_stamps,
    })

    # 15. Civic planetarium & observatory (10x9)
    b15_stamps: list[dict[str, Any]] = [
        # Classical stone observatory wings (x=0..10, y=2..8, 2-row zinc deck y=2..3)
        deck_9("eu_deck_zinc", 0, 2, 10, 2),
        *wall_block("eu_wall_haussmann", 0, 4, 10, 5, ground_floor=True),
        # Raised central drum tower for observatory dome (x=3..7, y=0..8, 2-row zinc deck y=0..1)
        deck_9("eu_deck_zinc", 3, 0, 4, 2),
        *wall_block("eu_wall_nordic", 3, 2, 4, 7, ground_floor=True),
        # Astronomy exhibition gallery arched & lit windows
        *win_row("eu_win_arched", [4, 5], 3),
        *win_row("eu_win_arched", [1, 2, 7, 8], 5),
        *win_row("eu_win_casement_lit", [4, 5], 5),
        *win_row("eu_win_casement_lit", [1, 8], 6),
        *win_row("gl_win_ribbon", [2, 7], 6),
        # Civic planetarium badge + glass foyer + exhibition shop window
        st("gl_sign_civic_2x1", 4, 7),
        st("eu_door_glass_2x1", 4, 8),
        st("eu_door_med_1x1", 1, 8),
        st("gl_win_shop_2x1", 7, 8),
        # Grounded European observatory dome + telemetry dish & antenna on wing decks
        st("m049_prop_observatory_dome_2x2", 4, 0),
        st("gl_prop_sat_dish", 1, 2),
        st("gl_prop_antenna", 8, 2),
    ]
    buildings.append({
        "id": "m049_15_eu_civic_planetarium",
        "nameKo": "유럽 시립 천문대·플라네타륨",
        "nameEn": "Civic Planetarium and Observatory",
        "category": "civic",
        "style": "eu",
        "interior": "museum",
        "width": 10,
        "height": 9,
        "doorEvents": [
            {"x": 4, "y": 8, "w": 2, "h": 1, "label": "플라네타륨 중앙 출입구"},
            {"x": 1, "y": 8, "w": 1, "h": 1, "label": "천문관측소 출입구"},
        ],
        "tags": ["천문대", "플라네타륨", "과학관", "관측돔", "planetarium", "observatory", "astronomy", "civic"],
        "stamps": b15_stamps,
    })

    # 16. Music & dance academy (11x8)
    b16_stamps: list[dict[str, Any]] = [
        # Viennese Baroque ochre conservatory with 3-row terracotta roof (y=0..2)
        *sloped_roof("eu_roof_terra", 0, 0, 11, 3),
        *wall_block("eu_wall_ochre", 0, 3, 11, 5, ground_floor=True),
        # Attic studio dormers on terracotta roof slope
        *win_row("eu_win_dormer", [2, 5, 8], 1),
        # Tall Parisian French-balcony dance studios & arched recital hall windows
        *win_row("eu_win_french_balc", [1, 3, 5, 7, 9], 4),
        *win_row("eu_win_casement_lit", [2, 4, 6, 8], 4),
        *win_row("eu_win_arched", [1, 2, 4, 5, 6, 8, 9], 5),
        # Art Nouveau recital canopy + grand timber portal + music-shop vitrine
        st("m049_sign_theater_canopy_3x1", 4, 6),
        st("eu_door_haussmann_2x1", 4, 7),
        st("eu_door_med_1x1", 9, 7),
        st("eu_win_shop_2x1", 1, 7),
        st("eu_prop_flowerbox_1x1", 3, 6),
        st("eu_prop_flowerbox_1x1", 7, 6),
        # Grounded chimney pots on terracotta slope
        st("eu_prop_chimney_pots", 1, 1),
        st("eu_prop_chimney_pots", 9, 1),
    ]
    buildings.append({
        "id": "m049_16_eu_music_dance_academy",
        "nameKo": "유럽 음악·무용 아카데미",
        "nameEn": "Music and Dance Academy",
        "category": "civic",
        "style": "eu",
        "interior": "school",
        "width": 11,
        "height": 8,
        "doorEvents": [
            {"x": 4, "y": 7, "w": 2, "h": 1, "label": "음악·무용원 정문"},
            {"x": 9, "y": 7, "w": 1, "h": 1, "label": "연습실 출입구"},
        ],
        "tags": ["음악원", "무용원", "아카데미", "콘서바토리", "예술학교", "music", "dance", "academy", "conservatory"],
        "stamps": b16_stamps,
    })

    # 17. Neighborhood dental clinic (6x6)
    b17_stamps: list[dict[str, Any]] = [
        # Compact Nordic clinical townhouse (2-row Nordic deck y=0..1, 4 wall rows y=2..5)
        deck_9("eu_deck_nordic", 0, 0, 6, 2),
        *wall_block("eu_wall_nordic", 0, 2, 6, 4, ground_floor=True),
        # Clean upper frieze clinic sign + bright treatment room windows
        st("m049_sign_redcross_clinic_2x1", 2, 2),
        *win_row("eu_win_casement_lit", [1, 4], 3),
        *win_row("eu_win_casement", [2, 3], 3),
        # Blue clinical entrance canopy + glass clinic doors + reception window
        st("gl_awning_blue_2x1", 3, 4),
        st("gl_sign_hospital_1x1", 1, 4),
        st("eu_door_glass_2x1", 3, 5),
        st("eu_win_casement_lit", 1, 5),
        # Grounded solar panel & HVAC on solid 2-row deck
        st("eu_prop_solar_2x1", 1, 0),
        st("gl_prop_hvac", 4, 0),
    ]
    buildings.append({
        "id": "m049_17_eu_dental_clinic",
        "nameKo": "유럽 동네 치과 클리닉",
        "nameEn": "Neighborhood Dental Clinic",
        "category": "commercial",
        "style": "eu",
        "interior": "clinic",
        "width": 6,
        "height": 6,
        "doorEvents": [
            {"x": 3, "y": 5, "w": 2, "h": 1, "label": "치과 클리닉 출입구"},
        ],
        "tags": ["치과", "클리닉", "동네의원", "병원", "dental", "clinic", "dentist", "medical", "neighborhood"],
        "stamps": b17_stamps,
    })

    # 18. Medical research institute (13x10)
    b18_stamps: list[dict[str, Any]] = [
        # Precision biotech research block (3-row concrete deck y=0..2, white stone + glass labs y=3..9)
        deck_9("gl_deck_conc", 0, 0, 13, 3),
        *wall_block("gl_wall_civic_white", 0, 3, 13, 7, ground_floor=True),
        # Central glass cleanroom facade inset (x=3..10, y=3..8)
        *wall_block("gl_wall_glass_dubai", 3, 3, 7, 6, ground_floor=False),
        # Cleanroom & genomic lab ribbon glazing across 4 upper floors
        *win_row("gl_win_ribbon", [1, 2, 4, 5, 6, 7, 8, 10, 11], 4),
        *win_row("eu_win_casement_lit", [1, 11], 5),
        *win_row("gl_win_ribbon", [2, 4, 5, 6, 7, 8, 10], 5),
        *win_row("gl_win_ribbon", [1, 2, 4, 5, 6, 7, 8, 10, 11], 6),
        *win_row("eu_win_casement_lit", [2, 5, 7, 10], 7),
        *win_row("gl_win_ribbon", [1, 4, 6, 8, 11], 7),
        # Institute signage + glass main entrance + bio-delivery bay
        st("gl_sign_civic_2x1", 1, 8),
        st("m049_sign_redcross_clinic_2x1", 5, 8),
        st("gl_sign_hospital_1x1", 10, 8),
        st("gl_win_shop_2x1", 1, 9),
        st("eu_door_glass_2x1", 5, 9),
        st("gl_door_loading_2x1", 10, 9),
        # Grounded rooftop cooling tower, mechanical penthouse, solar array & HVAC on 3-row deck
        st("gl_prop_cooling_tower_2x2", 1, 0),
        st("gl_prop_penthouse_2x2", 5, 0),
        st("eu_prop_solar_2x1", 8, 0),
        st("gl_prop_hvac", 11, 0),
    ]
    buildings.append({
        "id": "m049_18_eu_medical_research_inst",
        "nameKo": "유럽 의학연구소",
        "nameEn": "Medical Research Institute",
        "category": "civic",
        "style": "eu",
        "interior": "hospital",
        "width": 13,
        "height": 10,
        "doorEvents": [
            {"x": 5, "y": 9, "w": 2, "h": 1, "label": "의학연구소 메인 로비"},
            {"x": 10, "y": 9, "w": 2, "h": 1, "label": "연구장비 반입구"},
        ],
        "tags": ["의학연구소", "연구소", "바이오", "병원", "클린룸", "medical-research", "institute", "biotech", "lab"],
        "stamps": b18_stamps,
    })

    # 19. Sports & rowing club hall (12x7)
    b19_stamps: list[dict[str, Any]] = [
        # Riverside brick & Nordic boathouse with 3-row red clay tile roof (y=0..2)
        *sloped_roof("eu_roof_red", 0, 0, 12, 3),
        *wall_block("eu_wall_victorian", 0, 3, 12, 2, ground_floor=False),
        *wall_block("eu_wall_nordic", 0, 5, 12, 2, ground_floor=True),
        # Upper clerestory & trophy-room panoramic bays + rowing-view balconettes
        *win_row("eu_win_casement_lit", [1, 10], 3),
        *win_row("eu_win_casement", [2, 5, 6, 9], 3),
        st("gl_win_factory_2x1", 1, 4),
        st("gl_win_factory_2x1", 9, 4),
        *win_row("eu_win_french_balc", [4, 5, 6, 7], 4),
        # Rowing clubhouse awning + pub/club entrance + wide shell-storage boat bay
        st("eu_awning_cafe_2x1", 5, 5),
        st("eu_door_pub_2x1", 5, 6),
        st("gl_door_loading_2x1", 1, 6),
        st("eu_win_shop_2x1", 9, 6),
        st("eu_prop_flowerbox_1x1", 4, 5),
        st("eu_prop_flowerbox_1x1", 7, 5),
        # Grounded skylight & chimney pots on red-tile roof slope
        st("eu_prop_skylight_2x1", 5, 1),
        st("eu_prop_chimney_pots", 2, 1),
        st("eu_prop_chimney_pots", 9, 1),
    ]
    buildings.append({
        "id": "m049_19_eu_sports_rowing_club",
        "nameKo": "유럽 스포츠·조정 클럽하우스",
        "nameEn": "Sports and Rowing Club Hall",
        "category": "civic",
        "style": "eu",
        "interior": "gym",
        "width": 12,
        "height": 7,
        "doorEvents": [
            {"x": 5, "y": 6, "w": 2, "h": 1, "label": "조정 클럽하우스 정문"},
            {"x": 1, "y": 6, "w": 2, "h": 1, "label": "보트하우스 격납고 출입구"},
        ],
        "tags": ["스포츠클럽", "조정클럽", "보트하우스", "체육관", "rowing", "sports-club", "boathouse", "gym", "athletic"],
        "stamps": b19_stamps,
    })

    # 20. Grand European university senate hall (14x11)
    b20_stamps: list[dict[str, Any]] = [
        # Monumental Beaux-Arts limestone senate wings (x=0..14, y=2..10, 3-row mansard roof y=2..4)
        *sloped_roof("eu_roof_mansard", 0, 2, 14, 3),
        *wall_block("eu_wall_haussmann", 0, 5, 14, 6, ground_floor=True),
        # Grand central ceremonial dome pavilion (x=4..10, y=0..10, 2-row zinc deck y=0..1)
        deck_9("eu_deck_zinc", 4, 0, 6, 2),
        *wall_block("eu_wall_haussmann", 4, 2, 6, 9, ground_floor=True),
        # Mansard attic dormers on wing slopes
        *win_row("eu_win_dormer", [2, 11], 3),
        # Grand senate-chamber arched windows & ceremonial French balconies
        *win_row("eu_win_arched", [5, 6, 7, 8], 3),
        *win_row("eu_win_french_balc", [5, 6, 7, 8], 5),
        *win_row("eu_win_arched", [1, 2, 3, 10, 11, 12], 6),
        *win_row("eu_win_arched", [5, 6, 7, 8], 7),
        *win_row("eu_win_french_balc", [1, 3, 10, 12], 7),
        *win_row("eu_win_casement_lit", [2, 11], 7),
        *win_row("eu_win_arched", [1, 2, 3, 10, 11, 12], 8),
        *win_row("eu_win_casement_lit", [5, 8], 9),
        # Monumental senate crest + triple Haussmann portals
        st("gl_sign_civic_2x1", 6, 9),
        st("eu_door_haussmann_2x1", 6, 10),
        st("eu_door_haussmann_2x1", 1, 10),
        st("eu_door_haussmann_2x1", 11, 10),
        # Grounded central copper cupola + symmetry chimneys on zinc deck & mansard wings
        st("eu_prop_cupola_2x2", 6, 0),
        st("eu_prop_chimney_pots", 4, 0),
        st("eu_prop_chimney_pots", 9, 0),
        st("eu_prop_chimney_pots", 1, 3),
        st("eu_prop_chimney_pots", 12, 3),
    ]
    buildings.append({
        "id": "m049_20_eu_univ_senate_hall",
        "nameKo": "유럽 대학교 대학평의원회·대강당",
        "nameEn": "Grand European University Senate Hall",
        "category": "civic",
        "style": "eu",
        "interior": "university",
        "width": 14,
        "height": 11,
        "doorEvents": [
            {"x": 6, "y": 10, "w": 2, "h": 1, "label": "대학평의원회 중앙 대문"},
            {"x": 1, "y": 10, "w": 2, "h": 1, "label": "서편 대강당 출입구"},
            {"x": 11, "y": 10, "w": 2, "h": 1, "label": "동편 총장실·의전동 출입구"},
        ],
        "tags": ["대학교", "대학평의원회", "대강당", "본관", "쿠폴라", "senate-hall", "university", "auditorium", "beaux-arts", "grand"],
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
