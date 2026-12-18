"""Global Modern 2,000 Pack `m041_eu_paris_haussmann` — Paris Haussmann, Boulangeries & Grand Boulevards (20 Buildings).

Generates 6 bespoke Parisian architectural modular parts (`m041_*`) into:
  tiledata/modern-city/global2000/packs/m041_eu_paris_haussmann/parts/
and compiles 20 distinct Parisian Haussmann limestone & zinc-mansard buildings via
`build_modern_pack(...)` into:
  tiledata/modern-city/global2000/packs/m041_eu_paris_haussmann/

Strict guarantees:
  - Locked `fable-city.json` palette (pv=0, av=0, #000000=0px, pixelDiff=0)
  - >= 2 roof rows on every volume; grounded rooftop props only on solid roof cells
  - Zero floating 8-connected components; zero opening overlaps
  - Flush bottom-row `doorEvents` matching every entrance

Run:
  PYTHONPATH=harness/building-gen python3 scripts/content/modern-bgen-v2/packs/m041_eu_paris_haussmann.py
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

PACK_ID = "m041_eu_paris_haussmann"
PACK_CODE = "m041"
REGION = "eu"
PACK_TITLE = "유럽 파리 오스만·블랑제리 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# 6 Bespoke Parisian Haussmann Architectural Parts (`m041_*`)
# ---------------------------------------------------------------------------

def make_m041_prop_balcony_2x1() -> Image.Image:
    """32x16 Continuous Parisian Haussmann Wrought-Iron Running Balcony (Balcon Filant).

    Occupies lower 10px (y=6..15) so it tiles horizontally across 2nd/5th-floor
    bands and overlays cleanly across tall French windows without blocking transoms.
    """
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    ir_out = rc("asphalt", 1)
    ir_mid = rc("steel", 2)
    ir_hi = rc("steel", 4)
    ir_top = rc("steel", 5)
    gd_mid = rc("yellow", 3)
    gd_hi = rc("yellow", 5)
    cr_top = rc("cream", 6)
    cr_hi = rc("cream", 5)
    st_mid = rc("stone", 3)
    st_lo = rc("stone", 1)

    # Top wrought-iron handrail (y=6..8) spanning full 32px for seamless tiling
    _fill(im, 0, 6, 32, 7, ir_out)
    _fill(im, 0, 7, 32, 8, ir_top)

    # Openwork iron baluster rail + gilded Haussmann scrollwork medallions (y=8..12)
    _fill(im, 0, 8, 32, 9, ir_out)
    _fill(im, 0, 11, 32, 12, ir_out)
    for x in range(1, 32, 2):
        _fill(im, x, 8, x + 1, 12, ir_mid)
    # Decorative vertical corner/center iron standards
    for px in (0, 15, 16, 31):
        _fill(im, px, 7, px + 1, 12, ir_hi)
    # Twin gilded Empire-scroll medallions (x=5..9 and x=22..26)
    for mx in (6, 23):
        _fill(im, mx, 8, mx + 3, 11, ir_out)
        _fill(im, mx, 9, mx + 3, 10, gd_mid)
        _set(im, mx + 1, 8, gd_hi)
        _set(im, mx + 1, 9, gd_hi)
        _set(im, mx + 1, 10, gd_mid)

    # Projecting carved limestone balcony slab + molded corbel brackets (y=12..16)
    _fill(im, 0, 12, 32, 13, cr_top)
    _fill(im, 0, 13, 32, 14, cr_hi)
    _fill(im, 0, 14, 32, 15, st_mid)
    _fill(im, 0, 15, 32, 16, st_lo)
    # Sculpted stone corbel consoles underneath slab
    for cx in (2, 10, 19, 27):
        _fill(im, cx, 14, cx + 3, 16, st_lo)
        _set(im, cx + 1, 14, cr_hi)
    return im


def make_m041_win_boulangerie_2x1() -> Image.Image:
    """32x16 Parisian Boulangerie-Patisserie / Salon de The Art-Nouveau Vitrine."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    gr_out = rc("midori", 0)
    gr_lo = rc("midori", 2)
    gr_md = rc("midori", 3)
    gr_hi = rc("midori", 4)
    gd_md = rc("yellow", 3)
    gd_hi = rc("yellow", 5)
    cr_top = rc("cream", 6)
    cr_hi = rc("cream", 5)
    st_lo = rc("stone", 1)
    st_hi = rc("stone", 5)
    gl_dk = rc("glass", 1)
    gl_md = rc("glass", 3)
    gl_hi = rc("glass", 5)
    or_md = rc("orange", 3)
    or_hi = rc("orange", 4)
    pk_hi = rc("pink", 4)
    rd_hi = rc("red", 4)

    # Painted vert-Paris enameled timber shopfront surround + gilded frieze (y=0..15)
    _fill(im, 1, 0, 31, 15, gr_out)
    _fill(im, 2, 1, 30, 14, gr_md)
    _fill(im, 2, 1, 30, 2, gd_hi)  # top gilded fascia fillet
    _fill(im, 2, 2, 30, 3, gr_lo)

    # Two wide arched-corner patisserie showcase bays (x=3..15 and x=17..29)
    for bx0, bx1, is_left in ((3, 15, True), (17, 29, False)):
        _fill(im, bx0, 3, bx1, 12, gl_md)
        _fill(im, bx0, 3, bx1, 5, gl_dk)
        # Art-Nouveau gilded spandrel corners
        _set(im, bx0, 3, gd_md)
        _set(im, bx1 - 1, 3, gd_md)
        # Diagonal sky reflection sheen
        _set(im, bx0 + 1, 6, gl_hi)
        _set(im, bx0 + 2, 5, gl_hi)
        _set(im, bx0 + 3, 4, gl_hi)
        # Warm glowing interior bakery display shelf (y=8..12)
        _fill(im, bx0 + 1, 9, bx1 - 1, 12, cr_hi)
        _fill(im, bx0 + 1, 11, bx1 - 1, 12, cr_top)
        if is_left:
            # Golden croissants & artisanal crusty baguettes
            _fill(im, bx0 + 2, 8, bx0 + 5, 10, or_hi)
            _set(im, bx0 + 3, 8, gd_hi)
            _fill(im, bx0 + 6, 7, bx0 + 9, 10, or_md)
            _set(im, bx0 + 7, 7, gd_hi)
            _set(im, bx0 + 10, 9, or_hi)
        else:
            # Pastel Parisian macaron tower & strawberry tarts
            _fill(im, bx0 + 2, 8, bx0 + 5, 10, pk_hi)
            _set(im, bx0 + 3, 8, cr_top)
            _fill(im, bx0 + 6, 8, bx0 + 9, 10, rd_hi)
            _set(im, bx0 + 7, 8, gd_hi)
            _fill(im, bx0 + 9, 9, bx0 + 11, 10, pk_hi)

    # Central fluted wood pilaster + sunlit left highlight
    _fill(im, 15, 2, 17, 13, gr_hi)
    _fill(im, 16, 2, 17, 13, gr_lo)
    _set(im, 15, 3, gd_hi)

    # Brass counter rail + carved limestone stallriser sill (y=12..15)
    _fill(im, 2, 12, 30, 13, gd_md)
    _fill(im, 1, 13, 31, 14, st_hi)
    _fill(im, 1, 14, 31, 15, st_lo)
    return im


def make_m041_sign_patisserie_2x1() -> Image.Image:
    """32x16 Gilded Burgundy Parisian Patisserie / Brasserie / Theatre Fascia Sign."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    mp_out = rc("maple", 0)
    mp_lo = rc("maple", 2)
    mp_md = rc("maple", 3)
    rd_hi = rc("red", 3)
    gd_lo = rc("yellow", 2)
    gd_md = rc("yellow", 3)
    gd_hi = rc("yellow", 5)
    cr_top = rc("cream", 6)
    st_out = rc("steel", 1)
    st_hi = rc("steel", 4)

    # Wrought-iron top suspension brackets (8-connected to plaque)
    _fill(im, 5, 1, 7, 3, st_out)
    _set(im, 5, 1, st_hi)
    _fill(im, 25, 1, 27, 3, st_out)
    _set(im, 25, 1, st_hi)

    # Deep burgundy-bordeaux enameled plaque with double gilded Art-Nouveau frame
    _fill(im, 2, 3, 30, 14, mp_out)
    _fill(im, 3, 4, 29, 13, gd_md)
    _fill(im, 4, 5, 28, 12, mp_md)
    _fill(im, 4, 5, 28, 6, rd_hi)
    # Corner gold rosettes
    for cx, cy in ((3, 4), (28, 4), (3, 12), (28, 12)):
        _set(im, cx, cy, gd_hi)

    # Twin glowing warm cafe globe sconces mounted on left & right sides (x=0..3, 29..32)
    for gx in (0, 29):
        _fill(im, gx, 6, gx + 3, 11, mp_out)
        _fill(im, gx + 1, 7, gx + 2, 10, gd_hi)
        _set(im, gx + 1, 7, cr_top)

    # Crisp gold & cream Parisian serif lettering cadence ("BOULANGERIE" / "PATISSERIE")
    for lx in (6, 9, 12, 15, 18, 21, 24):
        _fill(im, lx, 7, lx + 2, 10, cr_top)
        if lx in (6, 15, 24):
            _set(im, lx, 6, gd_hi)
        _set(im, lx + 1, 10, gd_lo)

    # Underside shadow lip
    _fill(im, 3, 14, 29, 15, mp_lo)
    return im


def make_m041_door_porte_cochere_2x1() -> Image.Image:
    """32x16 Grand Parisian Haussmann Porte Cochere (Courtyard Carriage-Gate Portal, flush y=15)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    cr_top = rc("cream", 6)
    cr_hi = rc("cream", 5)
    cr_md = rc("cream", 4)
    st_out = rc("stone", 1)
    st_md = rc("stone", 3)
    st_hi = rc("stone", 5)
    gr_out = rc("midori", 0)
    gr_lo = rc("midori", 2)
    gr_md = rc("midori", 3)
    gr_hi = rc("midori", 4)
    gl_dk = rc("glass", 1)
    gl_md = rc("glass", 3)
    gl_hi = rc("glass", 5)
    gd_md = rc("yellow", 3)
    gd_hi = rc("yellow", 5)

    # Monumental rusticated limestone arch surround (x=1..31, y=0..15)
    _fill(im, 2, 1, 30, 15, st_out)
    _fill(im, 5, 0, 27, 1, st_out)
    _fill(im, 3, 1, 29, 14, cr_hi)
    _fill(im, 6, 1, 26, 2, cr_top)
    # Rusticated ashlar side-jamb grooves
    for jy in (4, 8, 11):
        _fill(im, 3, jy, 6, jy + 1, st_md)
        _fill(im, 26, jy, 29, jy + 1, st_md)
    # Prominent carved Haussmann keystone at arch crown
    _fill(im, 14, 0, 18, 3, cr_top)
    _set(im, 14, 0, st_md)
    _set(im, 17, 0, st_md)
    _fill(im, 15, 1, 17, 3, cr_md)

    # Twin glowing cast-iron carriage lanterns flanking portal (x=3..5, x=27..29)
    for lx in (3, 27):
        _fill(im, lx, 5, lx + 2, 8, st_out)
        _fill(im, lx, 6, lx + 2, 7, gd_hi)

    # Arched glazed fanlight transom with radiating iron spokes (y=2..5)
    _fill(im, 6, 2, 26, 5, gr_out)
    _fill(im, 7, 3, 25, 5, gl_md)
    _fill(im, 9, 2, 23, 3, gl_dk)
    for rx in (11, 15, 16, 20):
        _fill(im, rx, 2, rx + 1, 5, cr_top)
    _set(im, 8, 4, gl_hi)
    _set(im, 23, 4, gl_hi)

    # Carved transom bar + vert-Paris lacquered double carriage doors (y=5..14)
    _fill(im, 6, 5, 26, 6, cr_top)
    _fill(im, 6, 6, 26, 14, gr_md)
    _fill(im, 15, 6, 17, 14, gr_out)  # center astragal
    # Molded coffered carriage door panels
    for px0 in (8, 18):
        _fill(im, px0, 7, px0 + 6, 10, gr_hi)
        _fill(im, px0 + 1, 8, px0 + 5, 9, gr_lo)
        _fill(im, px0, 11, px0 + 6, 13, gr_hi)
        _fill(im, px0 + 1, 12, px0 + 5, 13, gr_lo)
    # Bronze lion-ring carriage knockers
    _set(im, 13, 9, gd_hi)
    _set(im, 13, 10, gd_md)
    _set(im, 18, 9, gd_hi)
    _set(im, 18, 10, gd_md)

    # Flush cobblestone & limestone carriage threshold at y=14..15
    _fill(im, 1, 14, 31, 15, st_hi)
    _fill(im, 1, 15, 31, 16, st_out)
    return im


def make_m041_prop_mansard_bullseye_1x1() -> Image.Image:
    """16x16 Parisian Oeil-de-Boeuf (Circular Zinc & Limestone Mansard Dormer)."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    sr_out = rc("steel", 1)
    sr_md = rc("steel", 3)
    cw_hi = rc("coolwhite", 4)
    cw_top = rc("coolwhite", 5)
    cr_top = rc("cream", 6)
    cr_hi = rc("cream", 5)
    st_lo = rc("stone", 1)
    st_md = rc("stone", 3)
    gl_dk = rc("glass", 1)
    gl_md = rc("glass", 3)
    gl_hi = rc("glass", 5)
    ti_lo = rc("tile", 1)

    # Ornamental zinc crown finial (y=1..3)
    _fill(im, 7, 1, 9, 3, sr_out)
    _set(im, 7, 1, cw_top)
    _set(im, 8, 2, cw_hi)

    # Sculpted circular zinc & limestone wreath surround (centered 7.5, 8.5)
    cx, cy = 7.5, 8.5
    for y in range(2, 15):
        for x in range(2, 14):
            d2 = (x - cx) ** 2 + (y - cy) ** 2
            if d2 <= 32.0:
                _set(im, x, y, sr_out)
            if d2 <= 24.0:
                _set(im, x, y, cw_top if (x < 8 and y < 9) else (cr_hi if y < 11 else sr_md))
            if d2 <= 14.0:
                _set(im, x, y, st_lo)
            if d2 <= 10.5:
                _set(im, x, y, gl_dk if y < 8 else gl_md)

    # Crisp cross muntins + daylight specular inside circular glass
    _fill(im, 7, 5, 9, 12, cr_top)
    _fill(im, 5, 8, 11, 9, cr_top)
    _set(im, 6, 7, gl_hi)
    _set(im, 9, 10, gl_hi)

    # Grounded zinc base apron & mansard cast shadow (y=13..16)
    _fill(im, 2, 13, 14, 14, cr_top)
    _fill(im, 2, 14, 14, 15, st_md)
    _fill(im, 3, 15, 13, 16, ti_lo)
    return im


def make_m041_prop_terrace_parasol_2x1() -> Image.Image:
    """32x16 Parisian Rooftop/Terrace Bistro Parasol, Marble Tables & Boxwood Topiaries (grounded)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    rd_out = rc("maple", 0)
    rd_md = rc("red", 3)
    rd_hi = rc("red", 4)
    cr_top = rc("cream", 6)
    cr_hi = rc("cream", 5)
    st_out = rc("stone", 1)
    st_md = rc("stone", 3)
    st_hi = rc("stone", 5)
    sr_out = rc("steel", 1)
    sr_hi = rc("steel", 4)
    fg_out = rc("foliage", 0)
    fg_md = rc("foliage", 4)
    fg_hi = rc("foliage", 5)
    rt_md = rc("rooftile", 3)
    rt_hi = rc("rooftile", 4)

    # Striped crimson & cream Parisian cafe umbrella canopy (x=8..24, y=2..8)
    _fill(im, 15, 1, 17, 3, sr_out)
    _set(im, 15, 1, cr_top)
    for y, x0, x1 in ((2, 12, 20), (3, 10, 22), (4, 8, 24), (5, 7, 25), (6, 7, 25)):
        _fill(im, x0, y, x1, y + 1, rd_out)
        for x in range(x0 + 1, x1 - 1):
            stripe = ((x - 7) // 3) % 2 == 0
            if stripe:
                col = rd_hi if y <= 4 else rd_md
            else:
                col = cr_top if y <= 4 else cr_hi
            _set(im, x, y, col)
    # Scalloped awning valance edge (y=7)
    for x in range(8, 24, 2):
        _set(im, x, 7, cr_top if ((x - 8) // 2) % 2 == 0 else rd_md)

    # Central parasol pole + round white marble bistro table + chairs (y=7..14)
    _fill(im, 15, 7, 17, 14, sr_out)
    _fill(im, 15, 7, 16, 13, sr_hi)
    # Marble bistro tabletop (x=11..21, y=10..12)
    _fill(im, 11, 10, 21, 12, st_out)
    _fill(im, 12, 10, 20, 11, cr_top)
    # Flanking wrought-iron bistro chairs (x=8..11 and x=21..24)
    for cx in (8, 21):
        _fill(im, cx, 9, cx + 3, 14, sr_out)
        _fill(im, cx + 1, 10, cx + 2, 12, sr_hi)
        _fill(im, cx, 11, cx + 3, 12, rd_md)

    # Flanking potted boxwood topiaries in terracotta urns (x=2..7 and x=25..30)
    for tx in (2, 25):
        _fill(im, tx + 1, 6, tx + 4, 11, fg_out)
        _fill(im, tx, 7, tx + 5, 10, fg_md)
        _fill(im, tx + 1, 7, tx + 3, 9, fg_hi)
        _fill(im, tx + 1, 10, tx + 4, 14, st_out)
        _fill(im, tx + 1, 11, tx + 4, 13, rt_md)
        _fill(im, tx + 1, 11, tx + 4, 12, rt_hi)

    # Continuous grounded limestone terrace plinth & wrought-iron edge curb (y=13..16)
    _fill(im, 1, 13, 31, 15, st_hi)
    _fill(im, 1, 14, 31, 15, st_md)
    _fill(im, 1, 15, 31, 16, st_out)
    return im


def build_bespoke_parts() -> list[str]:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    parts: list[tuple[str, Image.Image]] = [
        ("m041_prop_balcony_2x1", make_m041_prop_balcony_2x1()),
        ("m041_win_boulangerie_2x1", make_m041_win_boulangerie_2x1()),
        ("m041_sign_patisserie_2x1", make_m041_sign_patisserie_2x1()),
        ("m041_door_porte_cochere_2x1", make_m041_door_porte_cochere_2x1()),
        ("m041_prop_mansard_bullseye_1x1", make_m041_prop_mansard_bullseye_1x1()),
        ("m041_prop_terrace_parasol_2x1", make_m041_prop_terrace_parasol_2x1()),
    ]
    ids: list[str] = []
    for pid, im in parts:
        save_modern_part(im, PARTS_DIR / f"{pid}.png", check_dark0=True)
        ids.append(pid)
    return ids


# ---------------------------------------------------------------------------
# Modular Stamp Helpers (Guarantees >=2 Roof Rows & Clean 3/4 Massing)
# ---------------------------------------------------------------------------

def deck(prefix: str, x: int, y: int, w: int, h: int) -> dict[str, Any]:
    assert h >= 2, f"Flat deck height must be >= 2 (got {h})"
    return {
        "macro": "deck_9slice",
        "x": x, "y": y, "w": w, "h": h,
        "nw": f"{prefix}_nw", "n": f"{prefix}_n", "ne": f"{prefix}_ne",
        "w_edge": f"{prefix}_w", "center": [f"{prefix}_cA", f"{prefix}_cB"], "e_edge": f"{prefix}_e",
        "sw": f"{prefix}_sw", "s": f"{prefix}_s", "se": f"{prefix}_se",
    }


def sloped_roof(prefix: str, x: int, y: int, w: int, h: int) -> list[dict[str, Any]]:
    assert h >= 2, f"Sloped roof height must be >= 2 (got {h})"
    ops: list[dict[str, Any]] = [
        {"macro": "wall_span", "x": x, "y": y, "w": w,
         "left": f"{prefix}_ridge_l", "mids": [f"{prefix}_ridge_m"], "right": f"{prefix}_ridge_r"}
    ]
    for dy in range(1, h - 1):
        ops.append({
            "macro": "wall_span", "x": x, "y": y + dy, "w": w,
            "left": f"{prefix}_slope_l",
            "mids": [f"{prefix}_slope_mA", f"{prefix}_slope_mB"],
            "right": f"{prefix}_slope_r",
        })
    ops.append({
        "macro": "wall_span", "x": x, "y": y + h - 1, "w": w,
        "left": f"{prefix}_eave_l", "mids": [f"{prefix}_eave_m"], "right": f"{prefix}_eave_r",
    })
    return ops


def walls(prefix: str, x: int, y0: int, y1: int, w: int, *, include_gf: bool = True) -> list[dict[str, Any]]:
    """Stamp wall spans from y0..y1 (inclusive); bottom row y1 uses gf_ plinth if include_gf."""
    ops: list[dict[str, Any]] = []
    for gy in range(y0, y1 + 1):
        if include_gf and gy == y1:
            ops.append({
                "macro": "wall_span", "x": x, "y": gy, "w": w,
                "left": f"{prefix}_gf_l", "mids": [f"{prefix}_gf_m"], "right": f"{prefix}_gf_r",
            })
        else:
            ops.append({
                "macro": "wall_span", "x": x, "y": gy, "w": w,
                "left": f"{prefix}_l",
                "mids": [f"{prefix}_mA", f"{prefix}_mB"] if gy % 2 == 0 else [f"{prefix}_mB", f"{prefix}_mA"],
                "right": f"{prefix}_r",
            })
    return ops


def st(part: str, x: int, y: int) -> dict[str, Any]:
    return {"part": part, "x": x, "y": y}


# ---------------------------------------------------------------------------
# 20 Distinct Parisian Haussmann Limestone & Zinc-Mansard Buildings
# ---------------------------------------------------------------------------

def build_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = [
        # 1. Classic 5F Haussmann apartment with wrought-iron balconies (8x10)
        {
            "id": "m041_01_haussmann_apt_5f",
            "nameKo": "파리 클래식 5층 오스만 아파트",
            "nameEn": "Classic 5F Parisian Haussmann Apartment",
            "category": "residential",
            "style": "eu_haussmann",
            "interior": "apartment",
            "width": 8,
            "height": 10,
            "doorEvents": [{"x": 3, "y": 9, "w": 2, "h": 1, "label": "오스만 현관"}],
            "tags": ["파리", "오스만", "아파트", "연철발코니", "망사르드", "paris", "haussmann", "apartment", "mansard"],
            "stamps": [
                *sloped_roof("eu_roof_mansard", 0, 0, 8, 3),
                *walls("eu_wall_haussmann", 0, 3, 9, 8),
                # Grounded rooftop chimneys & mansard dormers (rows 0..2)
                st("eu_prop_chimney_pots", 1, 0),
                st("eu_prop_chimney_pots", 6, 0),
                st("eu_win_dormer", 1, 1),
                st("m041_prop_mansard_bullseye_1x1", 3, 1),
                st("m041_prop_mansard_bullseye_1x1", 4, 1),
                st("eu_win_dormer", 6, 1),
                # 5th floor (row 3) with continuous running wrought-iron balcony
                st("eu_win_casement_lit", 1, 3),
                st("eu_win_casement", 2, 3),
                st("eu_win_casement_lit", 3, 3),
                st("eu_win_casement", 4, 3),
                st("eu_win_casement", 5, 3),
                st("eu_win_casement_lit", 6, 3),
                st("m041_prop_balcony_2x1", 1, 3),
                st("m041_prop_balcony_2x1", 3, 3),
                st("m041_prop_balcony_2x1", 5, 3),
                # 4th & 3rd floors (rows 4..5) with individual French balconettes
                st("eu_win_french_balc", 1, 4),
                st("eu_win_french_balc", 3, 4),
                st("eu_win_french_balc", 4, 4),
                st("eu_win_french_balc", 6, 4),
                st("eu_win_french_balc", 1, 5),
                st("eu_win_french_balc", 3, 5),
                st("eu_win_french_balc", 4, 5),
                st("eu_win_french_balc", 6, 5),
                # 2nd floor Etage Noble (row 6) with continuous balcony & tall arched windows
                st("eu_win_arched", 1, 6),
                st("eu_win_arched", 2, 6),
                st("eu_win_arched", 3, 6),
                st("eu_win_arched", 4, 6),
                st("eu_win_arched", 5, 6),
                st("eu_win_arched", 6, 6),
                st("m041_prop_balcony_2x1", 1, 6),
                st("m041_prop_balcony_2x1", 3, 6),
                st("m041_prop_balcony_2x1", 5, 6),
                # Entresol mezzanine (rows 7..8)
                st("eu_win_casement", 1, 7),
                st("eu_win_casement_lit", 3, 7),
                st("eu_win_casement_lit", 4, 7),
                st("eu_win_casement", 6, 7),
                st("eu_win_arched", 1, 8),
                st("eu_win_arched", 6, 8),
                # Ground floor rusticated stone base + grand arched double doors (row 9)
                st("eu_win_arched", 1, 9),
                st("eu_door_haussmann_2x1", 3, 9),
                st("eu_win_arched", 6, 9),
            ],
        },

        # 2. Corner boulangerie & patisserie (8x8)
        {
            "id": "m041_02_corner_boulangerie",
            "nameKo": "파리 코너 블랑제리·파티세리",
            "nameEn": "Parisian Corner Boulangerie & Patisserie",
            "category": "commercial",
            "style": "eu_haussmann",
            "interior": "bakery",
            "width": 8,
            "height": 8,
            "doorEvents": [{"x": 3, "y": 7, "w": 2, "h": 1, "label": "블랑제리 입구"}],
            "tags": ["블랑제리", "파티세리", "빵집", "파리카페", "boulangerie", "patisserie", "bakery", "paris"],
            "stamps": [
                *sloped_roof("eu_roof_mansard", 0, 0, 8, 2),
                *walls("eu_wall_haussmann", 0, 2, 7, 8),
                # Roof chimneys & zinc bullseye dormers
                st("eu_prop_chimney_pots", 1, 0),
                st("eu_prop_chimney_pots", 6, 0),
                st("eu_win_dormer", 2, 1),
                st("m041_prop_mansard_bullseye_1x1", 4, 1),
                st("eu_win_dormer", 5, 1),
                # Upper Haussmann residential floors (rows 2..5)
                st("eu_win_french_balc", 1, 2),
                st("eu_win_french_balc", 3, 2),
                st("eu_win_french_balc", 4, 2),
                st("eu_win_french_balc", 6, 2),
                st("eu_win_casement_lit", 1, 3),
                st("eu_win_casement", 3, 3),
                st("eu_win_casement_lit", 4, 3),
                st("eu_win_casement", 6, 3),
                st("m041_prop_balcony_2x1", 1, 3),
                st("m041_prop_balcony_2x1", 3, 3),
                st("m041_prop_balcony_2x1", 5, 3),
                st("eu_win_french_balc", 1, 4),
                st("eu_win_french_balc", 3, 4),
                st("eu_win_french_balc", 4, 4),
                st("eu_win_french_balc", 6, 4),
                st("eu_prop_flowerbox_1x1", 2, 5),
                st("eu_prop_flowerbox_1x1", 5, 5),
                # Entresol shopfront sign & striped awnings (row 6)
                st("eu_awning_gelato_2x1", 1, 6),
                st("m041_sign_patisserie_2x1", 3, 6),
                st("eu_awning_bistro_2x1", 5, 6),
                # 1F Boulangerie vitrine, main door & pastry display (row 7)
                st("m041_win_boulangerie_2x1", 1, 7),
                st("eu_door_haussmann_2x1", 3, 7),
                st("eu_win_shop_2x1", 5, 7),
            ],
        },

        # 3. Left Bank sidewalk cafe bistro (9x8)
        {
            "id": "m041_03_leftbank_cafe",
            "nameKo": "생제르맹 좌안 테라스 카페·비스트로",
            "nameEn": "Left Bank Sidewalk Cafe & Bistro",
            "category": "commercial",
            "style": "eu_haussmann",
            "interior": "cafe",
            "width": 9,
            "height": 8,
            "doorEvents": [{"x": 3, "y": 7, "w": 2, "h": 1, "label": "비스트로 입구"}],
            "tags": ["좌안카페", "생제르맹", "비스트로", "노천카페", "left-bank", "cafe", "bistro", "saint-germain"],
            "stamps": [
                *sloped_roof("eu_roof_mansard", 0, 0, 9, 2),
                *walls("eu_wall_haussmann", 0, 2, 7, 9),
                # Mansard roof chimneys & alternating lucarnes
                st("eu_prop_chimney_pots", 1, 0),
                st("eu_prop_chimney_pots", 7, 0),
                st("eu_win_dormer", 2, 1),
                st("m041_prop_mansard_bullseye_1x1", 4, 1),
                st("eu_win_dormer", 6, 1),
                # Upper residential stories (rows 2..5)
                st("eu_win_french_balc", 1, 2),
                st("eu_win_french_balc", 3, 2),
                st("eu_win_french_balc", 5, 2),
                st("eu_win_french_balc", 7, 2),
                st("eu_win_casement_lit", 1, 3),
                st("eu_win_casement", 3, 3),
                st("eu_win_french_balc", 4, 3),
                st("eu_win_casement_lit", 5, 3),
                st("eu_win_casement", 7, 3),
                st("m041_prop_balcony_2x1", 1, 3),
                st("m041_prop_balcony_2x1", 6, 3),
                st("eu_win_arched", 1, 4),
                st("eu_win_arched", 3, 4),
                st("eu_win_arched", 5, 4),
                st("eu_win_arched", 7, 4),
                st("eu_win_casement_lit", 1, 5),
                st("eu_win_casement_lit", 4, 5),
                st("eu_win_casement_lit", 7, 5),
                # Bistro fascia signage & iconic red-white striped awnings (row 6)
                st("eu_awning_bistro_2x1", 1, 6),
                st("eu_sign_bistro_2x1", 3, 6),
                st("eu_awning_bistro_2x1", 6, 6),
                # Ground floor wood/brass bistro door & twin cafe bays (row 7)
                st("eu_win_shop_2x1", 1, 7),
                st("eu_door_pub_2x1", 3, 7),
                st("m041_win_boulangerie_2x1", 6, 7),
            ],
        },

        # 4. Luxury fashion boutique house (9x9)
        {
            "id": "m041_04_fashion_boutique",
            "nameKo": "생토노레 럭셔리 패션 부티크 메종",
            "nameEn": "Luxury Parisian Fashion Boutique House",
            "category": "commercial",
            "style": "eu_haussmann",
            "interior": "boutique",
            "width": 9,
            "height": 9,
            "doorEvents": [{"x": 3, "y": 8, "w": 2, "h": 1, "label": "메종 부티크 입구"}],
            "tags": ["명품부티크", "패션하우스", "생토노레", "파리쇼핑", "boutique", "fashion", "luxury", "maison"],
            "stamps": [
                *sloped_roof("eu_roof_mansard", 0, 0, 9, 3),
                *walls("gl_wall_civic_white", 0, 3, 7, 9, include_gf=False),
                *walls("eu_wall_haussmann", 0, 8, 8, 9, include_gf=True),
                # Zinc mansard roof with skylight & twin oeil-de-boeuf dormers
                st("eu_prop_skylight_2x1", 3, 1),
                st("m041_prop_mansard_bullseye_1x1", 1, 1),
                st("m041_prop_mansard_bullseye_1x1", 7, 1),
                st("eu_prop_chimney_pots", 2, 0),
                st("eu_prop_chimney_pots", 6, 0),
                # Haute couture atelier upper floors (rows 3..6)
                st("eu_win_french_balc", 1, 3),
                st("eu_win_french_balc", 3, 3),
                st("eu_win_french_balc", 5, 3),
                st("eu_win_french_balc", 7, 3),
                st("eu_win_arched", 1, 4),
                st("eu_win_arched", 2, 4),
                st("eu_win_french_balc", 4, 4),
                st("eu_win_arched", 6, 4),
                st("eu_win_arched", 7, 4),
                st("m041_prop_balcony_2x1", 1, 4),
                st("m041_prop_balcony_2x1", 6, 4),
                st("eu_win_french_balc", 1, 5),
                st("eu_win_french_balc", 3, 5),
                st("eu_win_french_balc", 5, 5),
                st("eu_win_french_balc", 7, 5),
                st("eu_win_arched", 1, 6),
                st("eu_win_arched", 4, 6),
                st("eu_win_arched", 7, 6),
                # Navy-and-gold luxury maison awnings (row 7)
                st("eu_awning_cafe_2x1", 1, 7),
                st("eu_sign_bistro_2x1", 3, 7),
                st("eu_awning_cafe_2x1", 6, 7),
                # 1F Flagship glass entrance & display windows (row 8)
                st("eu_win_shop_2x1", 1, 8),
                st("eu_door_glass_2x1", 3, 8),
                st("eu_win_shop_2x1", 6, 8),
            ],
        },

        # 5. Parisian bookshop & brasserie (10x8)
        {
            "id": "m041_05_bookshop_brasserie",
            "nameKo": "파리 고서점·브라세리 연립 상가",
            "nameEn": "Parisian Bookshop & Brasserie",
            "category": "commercial",
            "style": "eu_haussmann",
            "interior": "shop",
            "width": 10,
            "height": 8,
            "doorEvents": [
                {"x": 1, "y": 7, "w": 1, "h": 1, "label": "고서점 입구"},
                {"x": 6, "y": 7, "w": 2, "h": 1, "label": "브라세리 입구"},
            ],
            "tags": ["고서점", "책방", "브라세리", "파리상가", "bookshop", "librairie", "brasserie", "paris"],
            "stamps": [
                # Left wing: ochre Plaster Bookshop with slate roof (x=0..4)
                *sloped_roof("eu_roof_slate", 0, 0, 5, 2),
                *walls("eu_wall_ochre", 0, 2, 7, 5),
                # Right wing: Haussmann Limestone Brasserie with zinc mansard (x=5..9)
                *sloped_roof("eu_roof_mansard", 5, 0, 5, 2),
                *walls("eu_wall_haussmann", 5, 2, 7, 5),
                # Rooftop chimneys & dormers
                st("eu_prop_chimney_pots", 1, 0),
                st("eu_win_dormer", 3, 1),
                st("eu_prop_chimney_pots", 8, 0),
                st("m041_prop_mansard_bullseye_1x1", 6, 1),
                # Left bookshop upper windows with teal shutters & flowerboxes (rows 2..5)
                st("eu_win_shutter", 1, 2),
                st("eu_win_shutter", 3, 2),
                st("eu_win_casement_lit", 1, 3),
                st("eu_win_casement", 3, 3),
                st("eu_win_shutter", 1, 4),
                st("eu_win_shutter", 3, 4),
                st("eu_prop_flowerbox_1x1", 1, 5),
                st("eu_prop_flowerbox_1x1", 3, 5),
                # Right brasserie upper French balconies (rows 2..5)
                st("eu_win_french_balc", 6, 2),
                st("eu_win_french_balc", 8, 2),
                st("eu_win_casement_lit", 6, 3),
                st("eu_win_casement_lit", 8, 3),
                st("m041_prop_balcony_2x1", 6, 3),
                st("eu_win_french_balc", 6, 4),
                st("eu_win_french_balc", 8, 4),
                st("eu_win_arched", 6, 5),
                st("eu_win_arched", 8, 5),
                # Fascia signs & awnings (row 6)
                st("eu_awning_cafe_2x1", 1, 6),
                st("eu_sign_bistro_2x1", 6, 6),
                # Ground floor (row 7): Left bookshop door + display; Right brasserie pub entrance
                st("eu_door_med_1x1", 1, 7),
                st("eu_win_shop_2x1", 2, 7),
                st("eu_door_pub_2x1", 6, 7),
                st("eu_win_arched", 8, 7),
            ],
        },

        # 6. Grand Boulevard hotel (11x11)
        {
            "id": "m041_06_boulevard_hotel",
            "nameKo": "그랑 불바르 오스만 그랜드 호텔",
            "nameEn": "Grand Boulevard Haussmann Hotel",
            "category": "commercial",
            "style": "eu_haussmann",
            "interior": "hotel",
            "width": 11,
            "height": 11,
            "doorEvents": [{"x": 4, "y": 10, "w": 2, "h": 1, "label": "그랜드 호텔 로비"}],
            "tags": ["호텔", "그랑불바르", "오스만호텔", "쿠폴라", "hotel", "grand-boulevard", "haussmann", "cupola"],
            "stamps": [
                # Raised central zinc pavilion (x=3..7, y=0..2) + flanking mansard wings (y=1..3)
                deck("eu_deck_zinc", 3, 0, 5, 3),
                *sloped_roof("eu_roof_mansard", 0, 1, 3, 2),
                *sloped_roof("eu_roof_mansard", 8, 1, 3, 2),
                *walls("eu_wall_haussmann", 0, 3, 10, 11),
                # Grounded rooftop cupola on central solid deck + chimneys & dormers
                st("eu_prop_cupola_2x2", 4, 0),
                st("eu_prop_chimney_pots", 3, 1),
                st("eu_prop_chimney_pots", 7, 1),
                st("m041_prop_mansard_bullseye_1x1", 1, 2),
                st("m041_prop_mansard_bullseye_1x1", 9, 2),
                # 6th-floor upper suite windows (row 3)
                st("eu_win_french_balc", 1, 3),
                st("eu_win_casement_lit", 3, 3),
                st("eu_win_casement", 5, 3),
                st("eu_win_casement_lit", 7, 3),
                st("eu_win_french_balc", 9, 3),
                # 5th floor symmetrical running balcony (row 4)
                st("eu_win_casement_lit", 1, 4),
                st("eu_win_casement", 3, 4),
                st("eu_win_french_balc", 5, 4),
                st("eu_win_casement", 7, 4),
                st("eu_win_casement_lit", 9, 4),
                st("m041_prop_balcony_2x1", 1, 4),
                st("m041_prop_balcony_2x1", 3, 4),
                st("m041_prop_balcony_2x1", 6, 4),
                st("m041_prop_balcony_2x1", 8, 4),
                # 4th & 3rd guest floors (rows 5..6)
                st("eu_win_french_balc", 1, 5),
                st("eu_win_french_balc", 3, 5),
                st("eu_win_french_balc", 5, 5),
                st("eu_win_french_balc", 7, 5),
                st("eu_win_french_balc", 9, 5),
                st("eu_win_french_balc", 1, 6),
                st("eu_win_french_balc", 3, 6),
                st("eu_win_french_balc", 5, 6),
                st("eu_win_french_balc", 7, 6),
                st("eu_win_french_balc", 9, 6),
                # 2nd floor piano nobile suites with arched windows & symmetrical balcony (row 7)
                st("eu_win_arched", 1, 7),
                st("eu_win_arched", 3, 7),
                st("eu_win_french_balc", 5, 7),
                st("eu_win_arched", 7, 7),
                st("eu_win_arched", 9, 7),
                st("m041_prop_balcony_2x1", 1, 7),
                st("m041_prop_balcony_2x1", 3, 7),
                st("m041_prop_balcony_2x1", 6, 7),
                st("m041_prop_balcony_2x1", 8, 7),
                # Entresol mezzanine (row 8) & marquee fascia (row 9)
                st("eu_win_casement_lit", 1, 8),
                st("eu_win_casement", 3, 8),
                st("eu_win_casement_lit", 5, 8),
                st("eu_win_casement", 7, 8),
                st("eu_win_casement_lit", 9, 8),
                st("eu_awning_cafe_2x1", 1, 9),
                st("m041_sign_patisserie_2x1", 4, 9),
                st("eu_awning_cafe_2x1", 8, 9),
                # Ground floor grand hotel entrance & boutique bays (row 10)
                st("eu_win_shop_2x1", 1, 10),
                st("eu_door_haussmann_2x1", 4, 10),
                st("eu_win_shop_2x1", 8, 10),
            ],
        },

        # 7. Art gallery townhouse (7x9)
        {
            "id": "m041_07_art_gallery_townhouse",
            "nameKo": "마레 지구 아트 갤러리 타운하우스",
            "nameEn": "Marais Art Gallery Townhouse",
            "category": "commercial",
            "style": "eu_haussmann",
            "interior": "gallery",
            "width": 7,
            "height": 9,
            "doorEvents": [{"x": 2, "y": 8, "w": 2, "h": 1, "label": "갤러리 입구"}],
            "tags": ["갤러리", "미술관", "마레지구", "타운하우스", "gallery", "marais", "art", "townhouse"],
            "stamps": [
                deck("eu_deck_zinc", 0, 0, 7, 3),
                *walls("gl_wall_civic_white", 0, 3, 7, 7, include_gf=False),
                *walls("eu_wall_haussmann", 0, 8, 8, 7, include_gf=True),
                # Grounded rooftop glass skylight + terrace salon parasol on solid zinc deck
                st("eu_prop_skylight_2x1", 1, 0),
                st("eu_prop_chimney_pots", 5, 0),
                st("m041_prop_terrace_parasol_2x1", 3, 1),
                # Tall bright gallery exhibition floors (rows 3..6)
                st("eu_win_arched", 1, 3),
                st("eu_win_arched", 3, 3),
                st("eu_win_arched", 5, 3),
                st("eu_win_french_balc", 1, 4),
                st("eu_win_french_balc", 3, 4),
                st("eu_win_french_balc", 5, 4),
                st("eu_win_arched", 1, 5),
                st("eu_win_arched", 3, 5),
                st("eu_win_arched", 5, 5),
                st("eu_win_casement_lit", 1, 6),
                st("eu_win_casement_lit", 3, 6),
                st("eu_win_casement_lit", 5, 6),
                # Gallery transom & modern navy awning (row 7)
                st("eu_awning_cafe_2x1", 2, 7),
                st("eu_prop_flowerbox_1x1", 1, 7),
                st("eu_prop_flowerbox_1x1", 5, 7),
                # Ground floor modern glass gallery doors & showcase window (row 8)
                st("eu_win_arched", 1, 8),
                st("eu_door_glass_2x1", 2, 8),
                st("eu_win_shop_2x1", 4, 8),
            ],
        },

        # 8. Perfumery & florist block (8x7)
        {
            "id": "m041_08_perfumery_florist",
            "nameKo": "파리 향수 공방·플로리스트 상가",
            "nameEn": "Parisian Perfumery & Florist Block",
            "category": "commercial",
            "style": "eu_haussmann",
            "interior": "shop",
            "width": 8,
            "height": 7,
            "doorEvents": [
                {"x": 1, "y": 6, "w": 2, "h": 1, "label": "파르퓌므리 입구"},
                {"x": 6, "y": 6, "w": 1, "h": 1, "label": "플로리스트 입구"},
            ],
            "tags": ["향수공방", "파르퓌므리", "꽃집", "플로리스트", "perfumery", "florist", "paris", "flowers"],
            "stamps": [
                *sloped_roof("eu_roof_mansard", 0, 0, 8, 2),
                *walls("eu_wall_haussmann", 0, 2, 6, 8),
                # Mansard roof chimneys & dormers
                st("eu_prop_chimney_pots", 1, 0),
                st("eu_win_dormer", 3, 1),
                st("eu_win_dormer", 5, 1),
                st("eu_prop_chimney_pots", 6, 0),
                # Upper Haussmann windows dressed in lush geranium flowerboxes (rows 2..4)
                st("eu_win_french_balc", 1, 2),
                st("eu_win_french_balc", 3, 2),
                st("eu_win_french_balc", 4, 2),
                st("eu_win_french_balc", 6, 2),
                st("eu_win_casement_lit", 1, 3),
                st("eu_win_casement", 3, 3),
                st("eu_win_casement_lit", 4, 3),
                st("eu_win_casement", 6, 3),
                st("eu_prop_flowerbox_1x1", 1, 4),
                st("eu_prop_flowerbox_1x1", 3, 4),
                st("eu_prop_flowerbox_1x1", 4, 4),
                st("eu_prop_flowerbox_1x1", 6, 4),
                # Pastel gelato/perfumery & teal florist awnings aligned above doors (row 5)
                st("eu_awning_gelato_2x1", 1, 5),
                st("m041_sign_patisserie_2x1", 3, 5),
                st("gl_awning_teal_2x1", 5, 5),
                # Ground floor dual shops (row 6)
                st("eu_door_haussmann_2x1", 1, 6),
                st("m041_win_boulangerie_2x1", 3, 6),
                st("eu_door_med_1x1", 6, 6),
            ],
        },

        # 9. Corner brasserie with cupola (9x10)
        {
            "id": "m041_09_cupola_brasserie",
            "nameKo": "쿠폴라 코너 브라세리 빌딩",
            "nameEn": "Corner Brasserie with Verdigris Cupola",
            "category": "commercial",
            "style": "eu_haussmann",
            "interior": "restaurant",
            "width": 9,
            "height": 10,
            "doorEvents": [{"x": 1, "y": 9, "w": 2, "h": 1, "label": "코너 브라세리 입구"}],
            "tags": ["코너브라세리", "쿠폴라", "돔지붕", "파리레스토랑", "brasserie", "cupola", "corner", "paris"],
            "stamps": [
                # Iconic Haussmann corner turret (x=0..3, y=0..2 zinc deck) + main mansard wing (x=4..8, y=1..3)
                deck("eu_deck_zinc", 0, 0, 4, 3),
                *sloped_roof("eu_roof_mansard", 4, 1, 5, 2),
                *walls("eu_wall_haussmann", 0, 3, 9, 9),
                # Corner verdigris copper cupola grounded on solid zinc deck + wing dormers
                st("eu_prop_cupola_2x2", 1, 0),
                st("eu_prop_chimney_pots", 7, 1),
                st("m041_prop_mansard_bullseye_1x1", 5, 2),
                st("eu_win_dormer", 7, 2),
                # Turret & main facade floors (rows 3..7)
                st("eu_win_arched", 1, 3),
                st("eu_win_arched", 2, 3),
                st("eu_win_french_balc", 4, 3),
                st("eu_win_french_balc", 6, 3),
                st("eu_win_french_balc", 7, 3),
                st("eu_win_french_balc", 1, 4),
                st("eu_win_french_balc", 2, 4),
                st("eu_win_casement_lit", 4, 4),
                st("eu_win_casement", 6, 4),
                st("eu_win_casement_lit", 7, 4),
                st("m041_prop_balcony_2x1", 1, 4),
                st("m041_prop_balcony_2x1", 4, 4),
                st("m041_prop_balcony_2x1", 6, 4),
                st("eu_win_french_balc", 1, 5),
                st("eu_win_french_balc", 2, 5),
                st("eu_win_french_balc", 4, 5),
                st("eu_win_french_balc", 6, 5),
                st("eu_win_french_balc", 7, 5),
                st("eu_win_arched", 1, 6),
                st("eu_win_arched", 2, 6),
                st("eu_win_arched", 4, 6),
                st("eu_win_arched", 6, 6),
                st("eu_win_arched", 7, 6),
                st("m041_prop_balcony_2x1", 1, 6),
                st("m041_prop_balcony_2x1", 4, 6),
                st("m041_prop_balcony_2x1", 6, 6),
                st("eu_win_casement_lit", 1, 7),
                st("eu_win_casement_lit", 4, 7),
                st("eu_win_casement", 6, 7),
                # Brasserie sign & striped bistro awnings (row 8)
                st("eu_sign_bistro_2x1", 1, 8),
                st("eu_awning_bistro_2x1", 4, 8),
                st("eu_awning_bistro_2x1", 6, 8),
                # 1F Corner entrance + double brasserie bay windows (row 9)
                st("eu_door_pub_2x1", 1, 9),
                st("eu_win_shop_2x1", 4, 9),
                st("eu_win_shop_2x1", 6, 9),
            ],
        },

        # 10. Montmartre artist studio building (7x8)
        {
            "id": "m041_10_montmartre_studio",
            "nameKo": "몽마르트 언덕 화가 아틀리에",
            "nameEn": "Montmartre Artist Studio Building",
            "category": "residential",
            "style": "eu_montmartre",
            "interior": "studio",
            "width": 7,
            "height": 8,
            "doorEvents": [{"x": 1, "y": 7, "w": 1, "h": 1, "label": "아틀리에 현관"}],
            "tags": ["몽마르트", "화가아틀리에", "작업실", "파리언덕", "montmartre", "atelier", "artist-studio", "paris"],
            "stamps": [
                *sloped_roof("eu_roof_slate", 0, 0, 7, 3),
                *walls("eu_wall_ochre", 0, 3, 7, 7),
                # North-light painter's attic skylight & crooked terracotta chimney pots
                st("eu_prop_chimney_pots", 1, 0),
                st("eu_prop_skylight_2x1", 3, 1),
                st("eu_win_dormer", 1, 2),
                st("eu_win_dormer", 5, 2),
                # Bright artist loft windows & Mediterranean-blue Montmartre shutters (rows 3..6)
                st("eu_win_arched", 1, 3),
                st("eu_win_arched", 3, 3),
                st("eu_win_arched", 5, 3),
                st("eu_win_shutter", 1, 4),
                st("eu_win_casement_lit", 3, 4),
                st("eu_win_shutter", 5, 4),
                st("eu_win_french_balc", 1, 5),
                st("eu_win_french_balc", 3, 5),
                st("eu_win_french_balc", 5, 5),
                st("eu_prop_flowerbox_1x1", 1, 6),
                st("eu_awning_gelato_2x1", 3, 6),
                st("eu_prop_flowerbox_1x1", 5, 6),
                # Ground floor teal atelier door + art print gallery window (row 7)
                st("eu_door_med_1x1", 1, 7),
                st("eu_win_shop_2x1", 3, 7),
                st("eu_win_arched", 5, 7),
            ],
        },

        # 11. Wine-bar & fromagerie corner (8x6)
        {
            "id": "m041_11_winebar_fromagerie",
            "nameKo": "파리 와인바·프로마주리 코너",
            "nameEn": "Parisian Wine-Bar & Fromagerie Corner",
            "category": "commercial",
            "style": "eu_haussmann",
            "interior": "bar",
            "width": 8,
            "height": 6,
            "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1, "label": "와인바 입구"}],
            "tags": ["와인바", "프로마주리", "치즈가게", "파리술집", "wine-bar", "fromagerie", "bistro", "paris"],
            "stamps": [
                *sloped_roof("eu_roof_mansard", 0, 0, 8, 2),
                *walls("eu_wall_haussmann", 0, 2, 5, 8),
                # Compact 2-row zinc mansard with bullseye dormers & chimneys
                st("eu_prop_chimney_pots", 1, 0),
                st("m041_prop_mansard_bullseye_1x1", 3, 1),
                st("m041_prop_mansard_bullseye_1x1", 4, 1),
                st("eu_prop_chimney_pots", 6, 0),
                # Upper residential & wine-cellar tasting room floors (rows 2..3)
                st("eu_win_french_balc", 1, 2),
                st("eu_win_french_balc", 3, 2),
                st("eu_win_french_balc", 4, 2),
                st("eu_win_french_balc", 6, 2),
                st("eu_win_casement_lit", 1, 3),
                st("eu_win_casement_lit", 3, 3),
                st("eu_win_casement", 4, 3),
                st("eu_win_casement_lit", 6, 3),
                st("m041_prop_balcony_2x1", 1, 3),
                st("m041_prop_balcony_2x1", 3, 3),
                st("m041_prop_balcony_2x1", 5, 3),
                # Burgundy signboard + striped wine-bar & cheese shop awnings (row 4)
                st("m041_sign_patisserie_2x1", 1, 4),
                st("eu_awning_cafe_2x1", 3, 4),
                st("eu_awning_bistro_2x1", 5, 4),
                # Ground floor mahogany wine-bar entrance + fromagerie showcase (row 5)
                st("eu_door_pub_2x1", 1, 5),
                st("m041_win_boulangerie_2x1", 3, 5),
                st("eu_win_shop_2x1", 5, 5),
            ],
        },

        # 12. Courtyard carriage-gate residence (10x9)
        {
            "id": "m041_12_porte_cochere_res",
            "nameKo": "오스만 중정 마차문 고급 저택",
            "nameEn": "Haussmann Courtyard Carriage-Gate Residence",
            "category": "residential",
            "style": "eu_haussmann",
            "interior": "mansion",
            "width": 10,
            "height": 9,
            "doorEvents": [{"x": 4, "y": 8, "w": 2, "h": 1, "label": "포르트 코셰르 중정문"}],
            "tags": ["마차문", "포르트코셰르", "오텔파르티퀼리에", "파리저택", "porte-cochere", "courtyard", "hotel-particulier"],
            "stamps": [
                *sloped_roof("eu_roof_mansard", 0, 0, 10, 3),
                *walls("eu_wall_haussmann", 0, 3, 8, 10),
                # Symmetrical mansard cresting with twin chimneys, bullseyes & lucarnes
                st("eu_prop_chimney_pots", 1, 0),
                st("eu_prop_chimney_pots", 8, 0),
                st("eu_win_dormer", 2, 1),
                st("m041_prop_mansard_bullseye_1x1", 4, 1),
                st("m041_prop_mansard_bullseye_1x1", 5, 1),
                st("eu_win_dormer", 7, 1),
                # 5th floor (row 3) continuous running balcony
                st("eu_win_casement_lit", 1, 3),
                st("eu_win_casement", 3, 3),
                st("eu_win_casement_lit", 4, 3),
                st("eu_win_casement_lit", 5, 3),
                st("eu_win_casement", 6, 3),
                st("eu_win_casement_lit", 8, 3),
                st("m041_prop_balcony_2x1", 1, 3),
                st("m041_prop_balcony_2x1", 3, 3),
                st("m041_prop_balcony_2x1", 5, 3),
                st("m041_prop_balcony_2x1", 7, 3),
                # 4th & 3rd aristocratic floors (rows 4..5)
                st("eu_win_french_balc", 1, 4),
                st("eu_win_french_balc", 3, 4),
                st("eu_win_french_balc", 6, 4),
                st("eu_win_french_balc", 8, 4),
                st("eu_win_french_balc", 1, 5),
                st("eu_win_french_balc", 3, 5),
                st("eu_win_french_balc", 6, 5),
                st("eu_win_french_balc", 8, 5),
                # 2nd floor piano nobile arched salons + continuous balcony (row 6)
                st("eu_win_arched", 1, 6),
                st("eu_win_arched", 3, 6),
                st("eu_win_arched", 4, 6),
                st("eu_win_arched", 5, 6),
                st("eu_win_arched", 6, 6),
                st("eu_win_arched", 8, 6),
                st("m041_prop_balcony_2x1", 1, 6),
                st("m041_prop_balcony_2x1", 3, 6),
                st("m041_prop_balcony_2x1", 5, 6),
                st("m041_prop_balcony_2x1", 7, 6),
                # Entresol mezzanine (row 7)
                st("eu_win_casement", 1, 7),
                st("eu_win_casement_lit", 3, 7),
                st("eu_win_casement_lit", 6, 7),
                st("eu_win_casement", 8, 7),
                # Ground floor: monumental central Porte Cochere carriage portal (row 8)
                st("eu_win_arched", 1, 8),
                st("eu_win_arched", 2, 8),
                st("m041_door_porte_cochere_2x1", 4, 8),
                st("eu_win_arched", 7, 8),
                st("eu_win_arched", 8, 8),
            ],
        },

        # 13. Historic theater facade (11x10)
        {
            "id": "m041_13_historic_theater",
            "nameKo": "파리 벨에포크 역사 극장",
            "nameEn": "Historic Parisian Belle Epoque Theater",
            "category": "cultural",
            "style": "eu_beauxarts",
            "interior": "theater",
            "width": 11,
            "height": 10,
            "doorEvents": [
                {"x": 3, "y": 9, "w": 2, "h": 1, "label": "극장 중앙 로비"},
                {"x": 6, "y": 9, "w": 2, "h": 1, "label": "매표소 입구"},
            ],
            "tags": ["극장", "오페라극장", "벨에포크", "파리문화", "theater", "theatre", "belle-epoque", "paris"],
            "stamps": [
                # Raised Beaux-Arts central zinc crown (x=3..7, y=0..2) + twin mansard wings (y=1..3)
                deck("eu_deck_zinc", 3, 0, 5, 3),
                *sloped_roof("eu_roof_mansard", 0, 1, 3, 2),
                *sloped_roof("eu_roof_mansard", 8, 1, 3, 2),
                *walls("eu_wall_haussmann", 0, 3, 9, 11),
                # Central gilded clock gable crest grounded on solid deck + flanking bullseyes
                st("eu_prop_clock_2x2", 4, 0),
                st("eu_prop_chimney_pots", 3, 1),
                st("eu_prop_chimney_pots", 7, 1),
                st("m041_prop_mansard_bullseye_1x1", 1, 2),
                st("m041_prop_mansard_bullseye_1x1", 9, 2),
                # Upper foyer gallery arches (rows 3..5)
                st("eu_win_arched", 1, 3),
                st("eu_win_arched", 3, 3),
                st("eu_win_arched", 5, 3),
                st("eu_win_arched", 7, 3),
                st("eu_win_arched", 9, 3),
                st("eu_win_french_balc", 1, 4),
                st("eu_win_arched", 3, 4),
                st("eu_win_arched", 5, 4),
                st("eu_win_arched", 7, 4),
                st("eu_win_french_balc", 9, 4),
                st("m041_prop_balcony_2x1", 3, 4),
                st("m041_prop_balcony_2x1", 5, 4),
                st("eu_win_arched", 1, 5),
                st("eu_win_arched", 3, 5),
                st("eu_win_arched", 5, 5),
                st("eu_win_arched", 7, 5),
                st("eu_win_arched", 9, 5),
                # Grand illuminated theatre foyer windows (rows 6..7)
                st("eu_win_casement_lit", 1, 6),
                st("eu_win_casement_lit", 3, 6),
                st("eu_win_casement_lit", 5, 6),
                st("eu_win_casement_lit", 7, 6),
                st("eu_win_casement_lit", 9, 6),
                st("eu_win_arched", 1, 7),
                st("eu_win_arched", 9, 7),
                st("m041_sign_patisserie_2x1", 3, 7),
                st("m041_sign_patisserie_2x1", 6, 7),
                # Crimson velvet theatre canopy marquee (row 8)
                st("eu_awning_bistro_2x1", 3, 8),
                st("eu_awning_bistro_2x1", 6, 8),
                st("eu_prop_flowerbox_1x1", 1, 8),
                st("eu_prop_flowerbox_1x1", 9, 8),
                # Ground floor double theatre portals & poster vitrines (row 9)
                st("eu_win_shop_2x1", 1, 9),
                st("eu_door_haussmann_2x1", 3, 9),
                st("eu_door_glass_2x1", 6, 9),
                st("eu_win_shop_2x1", 8, 9),
            ],
        },

        # 14. Champs-Elysees flagship store (12x10)
        {
            "id": "m041_14_champs_elysees_flagship",
            "nameKo": "샹젤리제 플래그십 백화점·스토어",
            "nameEn": "Champs-Elysees Luxury Flagship Store",
            "category": "commercial",
            "style": "eu_haussmann",
            "interior": "department",
            "width": 12,
            "height": 10,
            "doorEvents": [
                {"x": 3, "y": 9, "w": 2, "h": 1, "label": "좌측 플래그십 입구"},
                {"x": 7, "y": 9, "w": 2, "h": 1, "label": "우측 플래그십 입구"},
            ],
            "tags": ["샹젤리제", "플래그십", "백화점", "파리명품거리", "champs-elysees", "flagship", "department-store"],
            "stamps": [
                *sloped_roof("eu_roof_mansard", 0, 0, 12, 3),
                *walls("gl_wall_civic_white", 0, 3, 7, 12, include_gf=False),
                *walls("eu_wall_haussmann", 0, 8, 9, 12, include_gf=True),
                # Wide zinc mansard crown with twin skylights & oeil-de-boeuf cadence
                st("eu_prop_chimney_pots", 1, 0),
                st("eu_prop_chimney_pots", 10, 0),
                st("m041_prop_mansard_bullseye_1x1", 2, 1),
                st("eu_prop_skylight_2x1", 4, 1),
                st("eu_prop_skylight_2x1", 6, 1),
                st("m041_prop_mansard_bullseye_1x1", 9, 1),
                # Grand showroom upper floors (rows 3..7)
                st("eu_win_french_balc", 1, 3),
                st("eu_win_french_balc", 3, 3),
                st("eu_win_french_balc", 5, 3),
                st("eu_win_french_balc", 6, 3),
                st("eu_win_french_balc", 8, 3),
                st("eu_win_french_balc", 10, 3),
                st("eu_win_arched", 1, 4),
                st("eu_win_arched", 3, 4),
                st("eu_win_arched", 5, 4),
                st("eu_win_arched", 6, 4),
                st("eu_win_arched", 8, 4),
                st("eu_win_arched", 10, 4),
                st("m041_prop_balcony_2x1", 1, 4),
                st("m041_prop_balcony_2x1", 3, 4),
                st("m041_prop_balcony_2x1", 5, 4),
                st("m041_prop_balcony_2x1", 7, 4),
                st("m041_prop_balcony_2x1", 9, 4),
                st("eu_win_french_balc", 1, 5),
                st("eu_win_french_balc", 3, 5),
                st("eu_win_french_balc", 5, 5),
                st("eu_win_french_balc", 6, 5),
                st("eu_win_french_balc", 8, 5),
                st("eu_win_french_balc", 10, 5),
                st("eu_win_arched", 1, 6),
                st("eu_win_arched", 3, 6),
                st("eu_win_arched", 5, 6),
                st("eu_win_arched", 6, 6),
                st("eu_win_arched", 8, 6),
                st("eu_win_arched", 10, 6),
                st("eu_win_casement_lit", 1, 7),
                st("eu_win_casement_lit", 3, 7),
                st("eu_win_casement_lit", 5, 7),
                st("eu_win_casement_lit", 6, 7),
                st("eu_win_casement_lit", 8, 7),
                st("eu_win_casement_lit", 10, 7),
                # Flagship gilded navy awnings & signboard (row 8)
                st("eu_awning_cafe_2x1", 1, 8),
                st("eu_awning_cafe_2x1", 3, 8),
                st("eu_sign_bistro_2x1", 5, 8),
                st("eu_awning_cafe_2x1", 7, 8),
                st("eu_awning_cafe_2x1", 9, 8),
                # Ground floor luxury vitrines & twin glass portals (row 9)
                st("eu_win_shop_2x1", 1, 9),
                st("eu_door_glass_2x1", 3, 9),
                st("eu_win_shop_2x1", 5, 9),
                st("eu_door_glass_2x1", 7, 9),
                st("eu_win_shop_2x1", 9, 9),
            ],
        },

        # 15. Haussmann office building (10x10)
        {
            "id": "m041_15_haussmann_office",
            "nameKo": "오페라 오스만 오피스·은행 빌딩",
            "nameEn": "Haussmann Office & Bank Building",
            "category": "office",
            "style": "eu_haussmann",
            "interior": "office",
            "width": 10,
            "height": 10,
            "doorEvents": [{"x": 4, "y": 9, "w": 2, "h": 1, "label": "오스만 오피스 로비"}],
            "tags": ["오피스", "파리은행", "오페라지구", "오스만빌딩", "office", "bank", "opera", "haussmann"],
            "stamps": [
                *sloped_roof("eu_roof_mansard", 0, 0, 10, 3),
                *walls("eu_wall_haussmann", 0, 3, 9, 10),
                # Mansard roof with rhythmic lucarnes & attic skylight
                st("eu_prop_chimney_pots", 1, 0),
                st("eu_prop_chimney_pots", 8, 0),
                st("eu_win_dormer", 2, 1),
                st("eu_prop_skylight_2x1", 4, 1),
                st("eu_win_dormer", 7, 1),
                # Disciplined Haussmann corporate office grid (rows 3..7)
                st("eu_win_casement_lit", 1, 3),
                st("eu_win_casement", 2, 3),
                st("eu_win_casement_lit", 4, 3),
                st("eu_win_casement_lit", 5, 3),
                st("eu_win_casement", 7, 3),
                st("eu_win_casement_lit", 8, 3),
                st("eu_win_french_balc", 1, 4),
                st("eu_win_french_balc", 3, 4),
                st("eu_win_french_balc", 4, 4),
                st("eu_win_french_balc", 5, 4),
                st("eu_win_french_balc", 6, 4),
                st("eu_win_french_balc", 8, 4),
                st("eu_win_casement", 1, 5),
                st("eu_win_casement_lit", 2, 5),
                st("eu_win_casement_lit", 4, 5),
                st("eu_win_casement", 5, 5),
                st("eu_win_casement_lit", 7, 5),
                st("eu_win_casement", 8, 5),
                st("eu_win_casement_lit", 1, 6),
                st("eu_win_casement", 3, 6),
                st("eu_win_casement_lit", 4, 6),
                st("eu_win_casement_lit", 5, 6),
                st("eu_win_casement", 6, 6),
                st("eu_win_casement_lit", 8, 6),
                # Executive 2nd floor continuous wrought-iron balcony (row 7)
                st("eu_win_arched", 1, 7),
                st("eu_win_arched", 3, 7),
                st("eu_win_arched", 4, 7),
                st("eu_win_arched", 5, 7),
                st("eu_win_arched", 6, 7),
                st("eu_win_arched", 8, 7),
                st("m041_prop_balcony_2x1", 1, 7),
                st("m041_prop_balcony_2x1", 3, 7),
                st("m041_prop_balcony_2x1", 5, 7),
                st("m041_prop_balcony_2x1", 7, 7),
                # Entresol limestone piers (row 8)
                st("eu_win_arched", 1, 8),
                st("eu_win_arched", 2, 8),
                st("eu_win_arched", 7, 8),
                st("eu_win_arched", 8, 8),
                # Ground floor formal civic bank portal (row 9)
                st("eu_win_arched", 1, 9),
                st("eu_win_arched", 2, 9),
                st("gl_door_civic_2x1", 4, 9),
                st("eu_win_arched", 7, 9),
                st("eu_win_arched", 8, 9),
            ],
        },

        # 16. Narrow Latin Quarter walkup (6x9)
        {
            "id": "m041_16_latin_quarter_walkup",
            "nameKo": "카르티에 라탱 협소 워크업 빌딩",
            "nameEn": "Narrow Latin Quarter Walkup",
            "category": "residential",
            "style": "eu_haussmann",
            "interior": "apartment",
            "width": 6,
            "height": 9,
            "doorEvents": [{"x": 1, "y": 8, "w": 1, "h": 1, "label": "라탱 워크업 현관"}],
            "tags": ["라탱지구", "카르티에라탱", "협소주택", "파리원룸", "latin-quarter", "walkup", "narrow", "paris"],
            "stamps": [
                *sloped_roof("eu_roof_mansard", 0, 0, 6, 2),
                *walls("eu_wall_haussmann", 0, 2, 8, 6),
                # Compact steep mansard roof with dormer & chimney pots
                st("eu_prop_chimney_pots", 1, 0),
                st("eu_win_dormer", 2, 1),
                st("eu_win_dormer", 3, 1),
                st("eu_prop_chimney_pots", 4, 0),
                # 5 slender upper residential floors (rows 2..6)
                st("eu_win_shutter", 1, 2),
                st("eu_win_shutter", 4, 2),
                st("eu_win_french_balc", 1, 3),
                st("eu_win_french_balc", 4, 3),
                st("eu_win_casement_lit", 1, 4),
                st("eu_win_casement", 3, 4),
                st("eu_win_casement_lit", 4, 4),
                st("m041_prop_balcony_2x1", 1, 4),
                st("m041_prop_balcony_2x1", 3, 4),
                st("eu_win_french_balc", 1, 5),
                st("eu_win_french_balc", 4, 5),
                st("eu_win_shutter", 1, 6),
                st("eu_win_shutter", 4, 6),
                # Flowerbox + cafe awning over ground shop (row 7)
                st("eu_prop_flowerbox_1x1", 1, 7),
                st("eu_awning_cafe_2x1", 3, 7),
                # Ground floor narrow door + cozy student cafe window (row 8)
                st("eu_door_med_1x1", 1, 8),
                st("eu_win_shop_2x1", 3, 8),
            ],
        },

        # 17. Rooftop-terrace penthouse block (9x10)
        {
            "id": "m041_17_penthouse_terrace",
            "nameKo": "파리 루프탑 테라스 펜트하우스",
            "nameEn": "Parisian Rooftop-Terrace Penthouse Block",
            "category": "residential",
            "style": "eu_haussmann",
            "interior": "penthouse",
            "width": 9,
            "height": 10,
            "doorEvents": [{"x": 3, "y": 9, "w": 2, "h": 1, "label": "펜트하우스 중정문"}],
            "tags": ["루프탑", "펜트하우스", "파리테라스", "오스만레지던스", "penthouse", "rooftop-terrace", "paris"],
            "stamps": [
                # Wide zinc rooftop terrace deck (3 rows) with grounded cafe parasols & skylight
                deck("eu_deck_zinc", 0, 0, 9, 3),
                *walls("eu_wall_haussmann", 0, 3, 9, 9),
                st("eu_prop_skylight_2x1", 3, 0),
                st("eu_prop_chimney_pots", 1, 0),
                st("eu_prop_chimney_pots", 7, 0),
                st("m041_prop_terrace_parasol_2x1", 1, 1),
                st("m041_prop_terrace_parasol_2x1", 6, 1),
                # Penthouse panoramic level (row 3) + symmetrical running balcony
                st("eu_win_arched", 1, 3),
                st("eu_win_arched", 2, 3),
                st("eu_win_french_balc", 4, 3),
                st("eu_win_arched", 6, 3),
                st("eu_win_arched", 7, 3),
                st("m041_prop_balcony_2x1", 1, 3),
                st("m041_prop_balcony_2x1", 6, 3),
                # Mid luxury apartment stories (rows 4..6)
                st("eu_win_french_balc", 1, 4),
                st("eu_win_french_balc", 3, 4),
                st("eu_win_french_balc", 5, 4),
                st("eu_win_french_balc", 7, 4),
                st("eu_win_french_balc", 1, 5),
                st("eu_win_french_balc", 3, 5),
                st("eu_win_french_balc", 5, 5),
                st("eu_win_french_balc", 7, 5),
                st("eu_win_casement_lit", 1, 6),
                st("eu_win_casement", 2, 6),
                st("eu_win_french_balc", 4, 6),
                st("eu_win_casement_lit", 6, 6),
                st("eu_win_casement", 7, 6),
                st("m041_prop_balcony_2x1", 1, 6),
                st("m041_prop_balcony_2x1", 6, 6),
                # Entresol (rows 7..8)
                st("eu_win_arched", 1, 7),
                st("eu_win_arched", 4, 7),
                st("eu_win_arched", 7, 7),
                st("eu_prop_flowerbox_1x1", 1, 8),
                st("eu_prop_flowerbox_1x1", 7, 8),
                # Ground floor Porte Cochere residence entrance (row 9)
                st("eu_win_arched", 1, 9),
                st("m041_door_porte_cochere_2x1", 3, 9),
                st("eu_win_arched", 6, 9),
                st("eu_win_arched", 7, 9),
            ],
        },

        # 18. Antique arcade passage (11x8)
        {
            "id": "m041_18_antique_passage",
            "nameKo": "파리 앤티크 파사주 아케이드",
            "nameEn": "Parisian Antique Covered Arcade Passage",
            "category": "commercial",
            "style": "eu_haussmann",
            "interior": "arcade",
            "width": 11,
            "height": 8,
            "doorEvents": [{"x": 4, "y": 7, "w": 2, "h": 1, "label": "파사주 중앙 아치"}],
            "tags": ["파사주", "앤티크아케이드", "갤러리비비엔", "파리상가", "passage-couvert", "arcade", "antique", "paris"],
            "stamps": [
                # Twin mansard side wings + central glass-skylight vault deck (y=0..1)
                *sloped_roof("eu_roof_mansard", 0, 0, 3, 2),
                deck("eu_deck_zinc", 3, 0, 5, 2),
                *sloped_roof("eu_roof_mansard", 8, 0, 3, 2),
                *walls("eu_wall_haussmann", 0, 2, 7, 11),
                # Twin skylights crowning the covered glass passage vault + side chimneys
                st("eu_prop_chimney_pots", 1, 0),
                st("eu_prop_skylight_2x1", 3, 0),
                st("eu_prop_skylight_2x1", 6, 0),
                st("eu_prop_chimney_pots", 9, 0),
                st("m041_prop_mansard_bullseye_1x1", 1, 1),
                st("m041_prop_mansard_bullseye_1x1", 9, 1),
                # Upper gallery offices & antique collector flats (rows 2..5)
                st("eu_win_french_balc", 1, 2),
                st("eu_win_arched", 3, 2),
                st("eu_win_arched", 5, 2),
                st("eu_win_arched", 7, 2),
                st("eu_win_french_balc", 9, 2),
                st("eu_win_casement_lit", 1, 3),
                st("eu_win_casement", 3, 3),
                st("eu_win_french_balc", 5, 3),
                st("eu_win_casement", 7, 3),
                st("eu_win_casement_lit", 9, 3),
                st("m041_prop_balcony_2x1", 1, 3),
                st("m041_prop_balcony_2x1", 3, 3),
                st("m041_prop_balcony_2x1", 6, 3),
                st("m041_prop_balcony_2x1", 8, 3),
                st("eu_win_arched", 1, 4),
                st("eu_win_arched", 3, 4),
                st("eu_win_arched", 5, 4),
                st("eu_win_arched", 7, 4),
                st("eu_win_arched", 9, 4),
                st("eu_win_casement", 1, 5),
                st("eu_win_casement_lit", 5, 5),
                st("eu_win_casement", 9, 5),
                # Passage nameplate & boutique awnings (row 6)
                st("eu_awning_cafe_2x1", 1, 6),
                st("eu_sign_bistro_2x1", 4, 6),
                st("eu_awning_gelato_2x1", 8, 6),
                # Ground floor central grand passage arch flanked by antique & patisserie vitrines (row 7)
                st("eu_win_shop_2x1", 1, 7),
                st("m041_door_porte_cochere_2x1", 4, 7),
                st("m041_win_boulangerie_2x1", 8, 7),
            ],
        },

        # 19. Twin-mansard corner block (12x10)
        {
            "id": "m041_19_twin_mansard_corner",
            "nameKo": "파리 트윈 망사르드 코너 블록",
            "nameEn": "Twin-Mansard Parisian Corner Block",
            "category": "mixed",
            "style": "eu_haussmann",
            "interior": "apartment",
            "width": 12,
            "height": 10,
            "doorEvents": [
                {"x": 2, "y": 9, "w": 2, "h": 1, "label": "좌측 오스만 입구"},
                {"x": 8, "y": 9, "w": 2, "h": 1, "label": "우측 브라세리 입구"},
            ],
            "tags": ["트윈망사르드", "코너블록", "파리주상복합", "오스만거리", "twin-mansard", "corner-block", "mixed-use"],
            "stamps": [
                # Stepped twin-mansard corner silhouette: left Haussmann block taller (y=0..2), right ochre block y=1..3
                *sloped_roof("eu_roof_mansard", 0, 0, 6, 3),
                *walls("eu_wall_haussmann", 0, 3, 9, 6),
                *sloped_roof("eu_roof_mansard", 6, 1, 6, 3),
                *walls("eu_wall_ochre", 6, 4, 9, 6),
                # Left mansard roof props
                st("eu_prop_chimney_pots", 1, 0),
                st("eu_prop_chimney_pots", 4, 0),
                st("eu_win_dormer", 1, 1),
                st("m041_prop_mansard_bullseye_1x1", 3, 1),
                st("eu_win_dormer", 4, 1),
                # Right mansard roof props (grounded on rows 1..3)
                st("eu_prop_chimney_pots", 7, 1),
                st("eu_prop_chimney_pots", 10, 1),
                st("eu_win_dormer", 7, 2),
                st("m041_prop_mansard_bullseye_1x1", 9, 2),
                st("eu_win_dormer", 10, 2),
                # Left wing residential floors (rows 3..7)
                st("eu_win_french_balc", 1, 3),
                st("eu_win_french_balc", 3, 3),
                st("eu_win_french_balc", 4, 3),
                st("eu_win_casement_lit", 1, 4),
                st("eu_win_casement", 3, 4),
                st("eu_win_casement_lit", 4, 4),
                st("m041_prop_balcony_2x1", 1, 4),
                st("m041_prop_balcony_2x1", 3, 4),
                st("eu_win_french_balc", 1, 5),
                st("eu_win_french_balc", 3, 5),
                st("eu_win_french_balc", 4, 5),
                st("eu_win_arched", 1, 6),
                st("eu_win_arched", 3, 6),
                st("eu_win_arched", 4, 6),
                st("eu_win_casement_lit", 1, 7),
                st("eu_win_casement", 4, 7),
                # Right wing residential floors (rows 4..7)
                st("eu_win_french_balc", 7, 4),
                st("eu_win_french_balc", 9, 4),
                st("eu_win_french_balc", 10, 4),
                st("eu_win_casement_lit", 7, 5),
                st("eu_win_casement", 9, 5),
                st("eu_win_casement_lit", 10, 5),
                st("m041_prop_balcony_2x1", 7, 5),
                st("m041_prop_balcony_2x1", 9, 5),
                st("eu_win_shutter", 7, 6),
                st("eu_win_shutter", 9, 6),
                st("eu_win_shutter", 10, 6),
                st("eu_win_arched", 7, 7),
                st("eu_win_arched", 10, 7),
                # Street-level signage & striped awnings (row 8)
                st("eu_awning_cafe_2x1", 2, 8),
                st("m041_sign_patisserie_2x1", 8, 8),
                st("eu_prop_flowerbox_1x1", 1, 8),
                st("eu_prop_flowerbox_1x1", 7, 8),
                # Ground floor dual entrances & storefronts (row 9)
                st("eu_win_arched", 1, 9),
                st("eu_door_haussmann_2x1", 2, 9),
                st("eu_win_arched", 4, 9),
                st("eu_win_arched", 7, 9),
                st("eu_door_pub_2x1", 8, 9),
                st("eu_win_arched", 10, 9),
            ],
        },

        # 20. Grand Parisian landmark palace-hotel (13x12)
        {
            "id": "m041_20_palace_hotel_landmark",
            "nameKo": "파리 방돔 랜드마크 팔라스 호텔",
            "nameEn": "Grand Parisian Landmark Palace-Hotel",
            "category": "commercial",
            "style": "eu_beauxarts",
            "interior": "palace_hotel",
            "width": 13,
            "height": 12,
            "doorEvents": [{"x": 5, "y": 11, "w": 2, "h": 1, "label": "팔라스 호텔 정문"}],
            "tags": ["팔라스호텔", "방돔광장", "파리랜드마크", "최고급호텔", "palace-hotel", "vendome", "landmark", "paris"],
            "stamps": [
                # Monumental 3-pavilion Beaux-Arts skyline:
                # Center raised pavilion (x=4..8, y=0..2 zinc deck) + flanking 4w mansard wings (y=1..3)
                deck("eu_deck_zinc", 4, 0, 5, 3),
                *sloped_roof("eu_roof_mansard", 0, 1, 4, 3),
                *sloped_roof("eu_roof_mansard", 9, 1, 4, 3),
                *walls("eu_wall_haussmann", 4, 3, 11, 5),
                *walls("eu_wall_haussmann", 0, 4, 11, 4),
                *walls("eu_wall_haussmann", 9, 4, 11, 4),
                # Crowning central verdigris cupola + chimneys + wing oeil-de-boeuf & dormers
                st("eu_prop_cupola_2x2", 5, 0),
                st("eu_prop_chimney_pots", 4, 1),
                st("eu_prop_chimney_pots", 8, 1),
                st("eu_prop_chimney_pots", 1, 1),
                st("eu_prop_chimney_pots", 11, 1),
                st("eu_win_dormer", 1, 2),
                st("m041_prop_mansard_bullseye_1x1", 2, 2),
                st("m041_prop_mansard_bullseye_1x1", 10, 2),
                st("eu_win_dormer", 11, 2),
                # Central pavilion upper suite level (row 3)
                st("eu_win_arched", 5, 3),
                st("eu_win_arched", 6, 3),
                st("eu_win_arched", 7, 3),
                # 6th floor panoramic balcony level across full 13w facade (row 4)
                st("eu_win_casement_lit", 1, 4),
                st("eu_win_casement", 2, 4),
                st("eu_win_casement_lit", 4, 4),
                st("eu_win_french_balc", 6, 4),
                st("eu_win_casement_lit", 8, 4),
                st("eu_win_casement", 10, 4),
                st("eu_win_casement_lit", 11, 4),
                st("m041_prop_balcony_2x1", 1, 4),
                st("m041_prop_balcony_2x1", 4, 4),
                st("m041_prop_balcony_2x1", 7, 4),
                st("m041_prop_balcony_2x1", 10, 4),
                # 5th & 4th Royal Suite levels (rows 5..6)
                st("eu_win_french_balc", 1, 5),
                st("eu_win_french_balc", 2, 5),
                st("eu_win_french_balc", 4, 5),
                st("eu_win_french_balc", 6, 5),
                st("eu_win_french_balc", 8, 5),
                st("eu_win_french_balc", 10, 5),
                st("eu_win_french_balc", 11, 5),
                st("eu_win_french_balc", 1, 6),
                st("eu_win_french_balc", 2, 6),
                st("eu_win_french_balc", 4, 6),
                st("eu_win_french_balc", 6, 6),
                st("eu_win_french_balc", 8, 6),
                st("eu_win_french_balc", 10, 6),
                st("eu_win_french_balc", 11, 6),
                # 3rd floor ballroom arched colonnade (row 7)
                st("eu_win_arched", 1, 7),
                st("eu_win_arched", 2, 7),
                st("eu_win_arched", 4, 7),
                st("eu_win_arched", 5, 7),
                st("eu_win_arched", 7, 7),
                st("eu_win_arched", 8, 7),
                st("eu_win_arched", 10, 7),
                st("eu_win_arched", 11, 7),
                # 2nd floor continuous wrought-iron balustrade (row 8)
                st("eu_win_casement_lit", 1, 8),
                st("eu_win_casement_lit", 2, 8),
                st("eu_win_casement_lit", 4, 8),
                st("eu_win_french_balc", 6, 8),
                st("eu_win_casement_lit", 8, 8),
                st("eu_win_casement_lit", 10, 8),
                st("eu_win_casement_lit", 11, 8),
                st("m041_prop_balcony_2x1", 1, 8),
                st("m041_prop_balcony_2x1", 4, 8),
                st("m041_prop_balcony_2x1", 7, 8),
                st("m041_prop_balcony_2x1", 10, 8),
                # Entresol mezzanine (row 9) & Plaza-Athenee crimson awnings + palace sign (row 10)
                st("eu_win_arched", 1, 9),
                st("eu_win_arched", 2, 9),
                st("eu_win_arched", 5, 9),
                st("eu_win_arched", 6, 9),
                st("eu_win_arched", 10, 9),
                st("eu_win_arched", 11, 9),
                st("eu_awning_bistro_2x1", 1, 10),
                st("eu_prop_flowerbox_1x1", 3, 10),
                st("m041_sign_patisserie_2x1", 5, 10),
                st("eu_prop_flowerbox_1x1", 8, 10),
                st("eu_awning_bistro_2x1", 10, 10),
                # Ground floor grand Porte Cochere palace entrance flanked by luxury gallery boutiques (row 11)
                st("eu_win_shop_2x1", 1, 11),
                st("eu_win_arched", 3, 11),
                st("m041_door_porte_cochere_2x1", 5, 11),
                st("eu_win_arched", 8, 11),
                st("eu_win_shop_2x1", 10, 11),
            ],
        },
    ]
    return buildings


def main() -> None:
    part_ids = build_bespoke_parts()
    print(f"[{PACK_ID}] generated {len(part_ids)} bespoke parts: {', '.join(part_ids)}")
    buildings = build_buildings()
    build_modern_pack(PACK_ID, PACK_CODE, REGION, PACK_TITLE, buildings)


if __name__ == "__main__":
    main()
