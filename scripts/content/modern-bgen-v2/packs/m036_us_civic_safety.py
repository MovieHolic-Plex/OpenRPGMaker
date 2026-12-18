"""Pack `m036_us_civic_safety` — American Civic, Transit & Emergency Buildings (20 distinct buildings).

Global Modern 2,000 (`modern_city`) pack for region `us` (`packCode="m036"`).
Generates 6 bespoke `m036_*` 16px modular parts into:
  tiledata/modern-city/global2000/packs/m036_us_civic_safety/parts/
and compiles 20 distinct American civic, emergency, courthouse, library, post office,
rail/subway/bus/ferry transit, utility, and state capitol buildings via `build_modern_pack`.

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

PACK_ID = "m036_us_civic_safety"
PACK_CODE = "m036"
REGION = "us"
TITLE = "미국 시청·소방서·기차역·관공서 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# 6 Bespoke American Civic, Transit & Safety Parts (`m036_*`)
# ---------------------------------------------------------------------------

def make_m036_door_firebay_2x1() -> Image.Image:
    """Classic American red firehouse engine bay doors with limestone arch header (32x16, door_cavity)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("stone", 0)
    st_lo = rc("stone", 2)
    st_mid = rc("stone", 4)
    st_hi = rc("stone", 6)
    rd_out = rc("red", 0)
    rd_dk = rc("red", 1)
    rd_lo = rc("red", 2)
    rd_mid = rc("red", 3)
    rd_hi = rc("red", 4)
    gl_dk = rc("glass", 1)
    gl_mid = rc("glass", 4)
    gl_hi = rc("glass", 6)
    yl_hi = rc("yellow", 5)
    cn_mid = rc("concrete", 4)
    cn_out = rc("concrete", 0)

    # Limestone lintel & keystone surround (y=0..3)
    _fill(im, 1, 0, 31, 4, st_out)
    _fill(im, 2, 1, 30, 3, st_mid)
    _fill(im, 2, 1, 30, 2, st_hi)
    # Central raised stone keystone
    _fill(im, 14, 0, 18, 4, st_out)
    _fill(im, 15, 1, 17, 3, st_hi)
    # Twin emergency red/amber lamps integrated on header
    _fill(im, 4, 1, 6, 3, rd_hi)
    _set(im, 5, 1, yl_hi)
    _fill(im, 26, 1, 28, 3, rd_hi)
    _set(im, 26, 1, yl_hi)

    # Limestone side jamb piers (x=1..3 and x=29..31, y=3..15)
    _fill(im, 1, 3, 4, 15, st_out)
    _fill(im, 2, 3, 3, 14, st_mid)
    _fill(im, 28, 3, 31, 15, st_out)
    _fill(im, 29, 3, 30, 14, st_lo)

    # Deep red twin carriage/engine bay leaves (x=3..29, y=3..14)
    _fill(im, 3, 3, 29, 14, rd_out)
    _fill(im, 4, 4, 15, 14, rd_mid)
    _fill(im, 17, 4, 28, 14, rd_mid)
    # Top-left directional bevel highlight on each leaf
    _fill(im, 4, 4, 15, 5, rd_hi)
    _fill(im, 17, 4, 28, 5, rd_hi)
    # Center vertical meeting stile
    _fill(im, 15, 3, 17, 14, rd_out)
    _fill(im, 16, 4, 17, 14, rd_dk)

    # Upper multi-pane glass transoms on both engine doors (y=5..8)
    for px0 in (5, 9, 18, 22):
        _fill(im, px0, 5, px0 + 4, 9, rd_out)
        _fill(im, px0 + 1, 6, px0 + 3, 8, gl_mid)
        _set(im, px0 + 1, 6, gl_dk)
        _set(im, px0 + 2, 7, gl_hi)

    # Recessed lower wood/steel red panels + brass pull handles (y=10..13)
    for lx0, lx1 in ((5, 14), (18, 27)):
        _fill(im, lx0, 10, lx1, 13, rd_lo)
        _fill(im, lx0 + 1, 10, lx1 - 1, 11, rd_hi)
        _fill(im, lx0 + 1, 12, lx1 - 1, 13, rd_dk)
    _set(im, 14, 10, yl_hi)
    _set(im, 17, 10, yl_hi)

    # Flush concrete driveway apron threshold (y=14..15)
    _fill(im, 1, 14, 31, 15, cn_mid)
    _fill(im, 1, 15, 31, 16, cn_out)
    return im


def make_m036_prop_pediment_4x1() -> Image.Image:
    """Neoclassical white marble/limestone triangular pediment frieze with golden seal (64x16, prop_addon)."""
    im = Image.new("RGBA", (64, 16), TRANSPARENT)
    st_out = rc("stone", 0)
    st_lo = rc("stone", 2)
    st_mid = rc("stone", 4)
    wh_lo = rc("white", 2)
    wh_mid = rc("white", 4)
    wh_hi = rc("white", 6)
    cr_mid = rc("cream", 4)
    cr_hi = rc("cream", 6)
    yl_lo = rc("yellow", 2)
    yl_mid = rc("yellow", 4)
    yl_hi = rc("yellow", 5)

    # Stepped classical triangular gable (y=1..10, spanning x=2..62)
    for row in range(9):
        y = 1 + row
        inset = 2 + (8 - row) * 3
        x0 = max(2, inset)
        x1 = min(62, 64 - inset)
        _fill(im, x0, y, x1, y + 1, st_out)
        if x1 - x0 >= 6:
            _fill(im, x0 + 1, y, x1 - 1, y + 1, wh_hi if row < 2 else cr_mid)
            # Crisp raking marble cornice slopes on left (sunlit) & right (shaded)
            _fill(im, x0 + 1, y, min(x0 + 4, x1 - 1), y + 1, wh_hi)
            _fill(im, max(x0 + 1, x1 - 4), y, x1 - 1, y + 1, wh_lo)

    # Recessed tympanum interior fill (y=4..9)
    for row in range(6):
        y = 4 + row
        inset = 6 + (5 - row) * 3
        x0 = max(6, inset)
        x1 = min(58, 64 - inset)
        if x1 > x0:
            _fill(im, x0, y, x1, y + 1, st_mid if row == 0 else cr_mid)

    # Central golden eagle / civic medallion crest inside tympanum (x=27..37, y=5..9)
    _fill(im, 29, 5, 35, 9, yl_lo)
    _fill(im, 30, 5, 34, 8, yl_hi)
    _fill(im, 27, 6, 37, 8, yl_mid)
    _set(im, 31, 6, cr_hi)
    _set(im, 32, 6, cr_hi)
    _fill(im, 31, 8, 33, 9, yl_hi)

    # Horizontal cornice, dentil molding & architrave beam (x=1..63, y=10..15)
    _fill(im, 1, 10, 63, 15, st_out)
    _fill(im, 2, 10, 62, 11, wh_hi)
    _fill(im, 2, 11, 62, 12, wh_mid)
    # Dentil blocks along y=12
    for dx in range(3, 61, 3):
        _fill(im, dx, 12, dx + 2, 13, cr_hi)
    _fill(im, 2, 13, 62, 14, wh_lo)
    _fill(im, 2, 14, 62, 15, st_lo)

    # 4 Ionic capital corbels flush to bottom edge (y=14..16)
    for cx in (6, 21, 38, 53):
        _fill(im, cx, 13, cx + 5, 16, st_out)
        _fill(im, cx + 1, 13, cx + 4, 15, wh_hi)
        _set(im, cx + 1, 14, cr_hi)
        _set(im, cx + 3, 14, cr_hi)
    return im


def make_m036_sign_police_2x1() -> Image.Image:
    """American Municipal Police Precinct navy-gold signboard with flanking blue globe lamps (32x16, prop_addon)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    nv_out = rc("navy", 0)
    nv_dk = rc("navy", 1)
    nv_mid = rc("navy", 2)
    bl_mid = rc("blue", 3)
    bl_hi = rc("blue", 5)
    yl_lo = rc("yellow", 2)
    yl_mid = rc("yellow", 4)
    yl_hi = rc("yellow", 5)
    wh = rc("white", 6)
    st_dk = rc("steel", 1)

    # Outer dark navy signboard casing (x=3..29, y=2..14)
    _fill(im, 3, 2, 29, 14, nv_out)
    _fill(im, 4, 3, 28, 13, nv_dk)
    # Top & bottom gold civic trim bands
    _fill(im, 4, 3, 28, 4, yl_mid)
    _fill(im, 4, 12, 28, 13, yl_lo)

    # Classic NYPD / US precinct blue globe sconce lamps mounted flush on left & right sides
    for gx in (1, 28):
        _fill(im, gx, 4, gx + 3, 11, nv_out)
        _fill(im, gx + 1, 5, gx + 2, 9, bl_hi)
        _set(im, gx + 1, 5, wh)
        _fill(im, gx, 9, gx + 3, 10, st_dk)

    # Left gold police shield emblem (x=5..9, y=5..11)
    _fill(im, 5, 5, 9, 10, yl_mid)
    _fill(im, 6, 5, 8, 9, yl_hi)
    _fill(im, 6, 10, 8, 11, yl_mid)
    _set(im, 7, 7, nv_mid)

    # Crisp white capital-letter rhythm ("POLICE") across x=11..26, y=6..10
    glyphs = [
        [(0, 0), (1, 0), (0, 1), (1, 1), (0, 2), (0, 3)],  # P
        [(0, 0), (1, 0), (0, 1), (1, 1), (0, 2), (1, 2), (0, 3), (1, 3)],  # O
        [(0, 0), (0, 1), (0, 2), (0, 3), (1, 3)],  # L
        [(0, 0), (0, 1), (0, 2), (0, 3)],  # I
        [(0, 0), (1, 0), (0, 1), (0, 2), (0, 3), (1, 3)],  # C
        [(0, 0), (1, 0), (0, 1), (1, 1), (0, 2), (0, 3), (1, 3)],  # E
    ]
    gx = 11
    for pts in glyphs:
        w_g = max(dx for dx, _ in pts) + 1
        for dx, dy in pts:
            _set(im, gx + dx, 6 + dy, wh)
        gx += w_g + 1

    # Under-sign drop shadow
    _fill(im, 4, 14, 28, 15, nv_out)
    return im


def make_m036_sign_station_2x1() -> Image.Image:
    """American historic transit/station fascia signboard with illuminated clock dial (32x16, prop_addon)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("steel", 0)
    st_dk = rc("steel", 1)
    st_hi = rc("steel", 5)
    nv_dk = rc("navy", 1)
    yl_lo = rc("yellow", 2)
    yl_mid = rc("yellow", 4)
    yl_hi = rc("yellow", 5)
    cr_hi = rc("cream", 6)
    wh = rc("white", 6)

    # Outer riveted bronze/steel transit board frame
    _fill(im, 1, 2, 31, 14, st_out)
    _fill(im, 2, 3, 30, 13, nv_dk)
    _fill(im, 2, 3, 30, 4, yl_mid)
    _fill(im, 2, 12, 30, 13, yl_lo)
    # Corner rivets
    for rx, ry in ((2, 4), (29, 4), (2, 11), (29, 11)):
        _set(im, rx, ry, st_hi)

    # Illuminated ivory station clock dial on left (x=4..10, y=5..11)
    _fill(im, 5, 5, 10, 11, yl_hi)
    _fill(im, 4, 6, 11, 10, yl_hi)
    _fill(im, 5, 6, 10, 10, cr_hi)
    # Clock hands at 10:10
    _set(im, 7, 8, st_out)
    _set(im, 6, 7, st_out)
    _set(im, 8, 7, st_out)
    _set(im, 9, 6, st_out)

    # Crisp gold/white transit lettering rhythm ("UNION" / "METRO") at x=13..28
    cols = [
        (13, [(0, 0), (2, 0), (0, 1), (2, 1), (0, 2), (2, 2), (0, 3), (1, 3), (2, 3)]),
        (17, [(0, 0), (2, 0), (0, 1), (1, 1), (2, 1), (0, 2), (2, 2), (0, 3), (2, 3)]),
        (21, [(0, 0), (0, 1), (0, 2), (0, 3)]),
        (23, [(0, 0), (1, 0), (0, 1), (1, 1), (0, 2), (1, 2), (0, 3), (1, 3)]),
        (26, [(0, 0), (2, 0), (0, 1), (1, 1), (2, 1), (0, 2), (2, 2), (0, 3), (2, 3)]),
    ]
    for gx, pts in cols:
        for dx, dy in pts:
            _set(im, gx + dx, 6 + dy, wh if (gx % 2 == 1) else cr_hi)

    _fill(im, 2, 14, 30, 15, st_dk)
    return im


def make_m036_prop_clock_cupola_2x2() -> Image.Image:
    """Grounded American civic rooftop clock cupola & verdigris copper domelet (32x32, prop_addon)."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    st_out = rc("stone", 0)
    st_lo = rc("stone", 2)
    st_mid = rc("stone", 4)
    wh_mid = rc("white", 4)
    wh_hi = rc("white", 6)
    cr_mid = rc("cream", 4)
    cr_hi = rc("cream", 6)
    tl_out = rc("teal", 0)
    tl_lo = rc("teal", 2)
    tl_mid = rc("teal", 3)
    tl_hi = rc("teal", 5)
    yl_mid = rc("yellow", 4)
    yl_hi = rc("yellow", 5)
    nv_out = rc("navy", 0)

    # Golden weathervane spire & lantern finial (y=0..5)
    _fill(im, 15, 0, 17, 5, yl_mid)
    _set(im, 15, 0, yl_hi)
    _fill(im, 13, 2, 19, 3, yl_hi)
    _fill(im, 14, 4, 18, 6, tl_out)
    _fill(im, 15, 4, 17, 6, yl_hi)

    # Verdigris copper domelet cap (y=6..12)
    dome_spans = [
        (6, 12, 20),
        (7, 10, 22),
        (8, 8, 24),
        (9, 7, 25),
        (10, 6, 26),
        (11, 5, 27),
    ]
    for y, x0, x1 in dome_spans:
        _fill(im, x0, y, x1, y + 1, tl_out)
        if x1 - x0 > 2:
            _fill(im, x0 + 1, y, x1 - 1, y + 1, tl_mid)
            # Top-left highlight rib
            _fill(im, x0 + 1, y, min(x0 + 5, x1 - 2), y + 1, tl_hi)
            # Right side shade
            _fill(im, max(x0 + 2, x1 - 4), y, x1 - 1, y + 1, tl_lo)
    # Cornice drip edge at y=12
    _fill(im, 5, 12, 27, 14, st_out)
    _fill(im, 6, 12, 26, 13, wh_hi)

    # Belfry masonry clock drum (x=7..25, y=13..27)
    _fill(im, 7, 13, 25, 27, st_out)
    _fill(im, 8, 14, 24, 26, cr_mid)
    # Corner stone pilasters
    _fill(im, 8, 14, 10, 26, wh_hi)
    _fill(im, 22, 14, 24, 26, wh_mid)

    # Illuminated circular clock face (x=11..21, y=15..25)
    _fill(im, 12, 15, 20, 25, yl_mid)
    _fill(im, 11, 16, 21, 24, yl_mid)
    _fill(im, 12, 16, 20, 24, cr_hi)
    _fill(im, 13, 17, 19, 23, wh_hi)
    # 12/3/6/9 dial ticks
    _set(im, 16, 16, nv_out)
    _set(im, 16, 23, nv_out)
    _set(im, 12, 20, nv_out)
    _set(im, 19, 20, nv_out)
    # Clock hands at 10:10
    _fill(im, 15, 19, 17, 21, nv_out)
    _set(im, 14, 18, nv_out)
    _set(im, 13, 18, nv_out)
    _set(im, 17, 18, nv_out)
    _set(im, 18, 17, nv_out)

    # Wide grounded limestone pedestal flush with bottom row (y=26..32)
    _fill(im, 5, 26, 27, 28, st_out)
    _fill(im, 6, 26, 26, 27, wh_hi)
    _fill(im, 4, 28, 28, 32, st_out)
    _fill(im, 5, 28, 27, 29, wh_mid)
    _fill(im, 5, 29, 27, 31, st_mid)
    _fill(im, 5, 30, 27, 31, st_lo)
    return im


def make_m036_prop_us_flagpole_2x1() -> Image.Image:
    """Grounded limestone plinth with dual flagpoles flying US Stars & Stripes + city flag (32x16, prop_addon)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("steel", 0)
    st_mid = rc("steel", 4)
    st_hi = rc("steel", 6)
    gr_out = rc("stone", 1)
    gr_mid = rc("stone", 4)
    gr_hi = rc("stone", 6)
    wh = rc("white", 6)
    rd = rc("red", 3)
    rd_hi = rc("red", 4)
    bl = rc("blue", 3)
    nv = rc("navy", 1)
    yl = rc("yellow", 5)

    # Grounded limestone plinth base (x=4..28, y=12..16)
    _fill(im, 4, 12, 28, 15, gr_out)
    _fill(im, 5, 12, 27, 13, gr_hi)
    _fill(im, 5, 13, 27, 14, gr_mid)
    _fill(im, 4, 15, 28, 16, st_out)

    # Left mast (x=7..8, y=1..13) + gold finial
    _fill(im, 7, 2, 9, 13, st_out)
    _fill(im, 8, 2, 9, 12, st_hi)
    _set(im, 7, 1, yl)
    _set(im, 8, 1, yl)

    # Stars & Stripes flying right from left mast (x=9..18, y=2..8)
    for fy in range(2, 9):
        col = rd_hi if (fy % 2 == 0) else wh
        _fill(im, 9, fy, 18, fy + 1, col)
    # Navy blue canton with crisp white star pixels (x=9..13, y=2..5)
    _fill(im, 9, 2, 13, 6, nv)
    _set(im, 10, 3, wh)
    _set(im, 12, 3, wh)
    _set(im, 11, 4, wh)
    # Soft right edge shadow
    _fill(im, 17, 2, 18, 9, rd)

    # Right mast (x=20..21, y=2..13) + gold finial
    _fill(im, 20, 3, 22, 13, st_out)
    _fill(im, 21, 3, 22, 12, st_mid)
    _set(im, 20, 2, yl)
    _set(im, 21, 2, yl)

    # Municipal blue/gold civic flag (x=22..29, y=3..8)
    _fill(im, 22, 3, 29, 9, nv)
    _fill(im, 22, 3, 28, 8, bl)
    _fill(im, 24, 4, 27, 7, yl)
    _set(im, 25, 5, wh)
    return im


def build_bespoke_parts() -> list[str]:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    specs = [
        ("m036_door_firebay_2x1", make_m036_door_firebay_2x1()),
        ("m036_prop_pediment_4x1", make_m036_prop_pediment_4x1()),
        ("m036_sign_police_2x1", make_m036_sign_police_2x1()),
        ("m036_sign_station_2x1", make_m036_sign_station_2x1()),
        ("m036_prop_clock_cupola_2x2", make_m036_prop_clock_cupola_2x2()),
        ("m036_prop_us_flagpole_2x1", make_m036_prop_us_flagpole_2x1()),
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
# 20 Distinct American Civic, Transit & Emergency Buildings
# ---------------------------------------------------------------------------

def build_20_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Classic Brick Firehouse with Twin Red Engine Doors (10x8)
    st: list[dict[str, Any]] = []
    add_deck(st, "us_deck_tar", 0, 2, 7, 2)
    add_walls(st, "us_wall_brownstone", 0, 4, 7, 4, ground_y=7)
    add_deck(st, "us_deck_tar", 6, 0, 4, 2)
    add_walls(st, "us_wall_brownstone", 6, 2, 4, 6, ground_y=7)
    put(st, "us_prop_skylight_2x1", 1, 2)
    put(st, "us_prop_chimney", 4, 2)
    put(st, "m036_prop_clock_cupola_2x2", 7, 0)
    put_row(st, "us_win_arched", [7, 8], 2)
    put_row(st, "us_win_sash_lit", [7, 8], 3)
    put_row(st, "us_win_arched", [1, 2, 4, 5, 7, 8], 4)
    put_row(st, "us_win_sash_lit", [1, 2, 4, 5], 5)
    put(st, "gl_sign_civic_2x1", 7, 5)
    put(st, "us_awning_red_2x1", 1, 6)
    put(st, "us_awning_red_2x1", 4, 6)
    put(st, "us_win_sash", 7, 6)
    put(st, "us_win_sash", 8, 6)
    put(st, "us_prop_fire_escape_1x2", 0, 4)
    put(st, "m036_door_firebay_2x1", 1, 7)
    put(st, "m036_door_firebay_2x1", 4, 7)
    put(st, "us_door_porch_1x1", 7, 7)
    put(st, "us_win_sash_lit", 8, 7)
    buildings.append({
        "id": "m036_us_firehouse",
        "nameKo": "미국 벽돌 소방서",
        "nameEn": "Classic Brick Firehouse",
        "category": "safety",
        "style": "us_brick_firehouse",
        "interior": "firestation",
        "width": 10, "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 4, "y": 7, "w": 2, "h": 1},
            {"x": 7, "y": 7, "w": 1, "h": 1},
        ],
        "tags": ["소방서", "119", "벽돌소방서", "소방차고", "firehouse", "fire-station", "emergency", "engine-bay"],
        "stamps": st,
    })

    # 2. Municipal Police Precinct (10x8)
    st = []
    add_deck(st, "us_deck_conc", 0, 2, 10, 2)
    add_walls(st, "us_wall_artdeco", 0, 4, 10, 4, ground_y=7)
    add_deck(st, "us_deck_conc", 2, 0, 6, 2)
    add_walls(st, "us_wall_artdeco", 2, 2, 6, 6, ground_y=7)
    put(st, "us_prop_antenna", 2, 0)
    put(st, "us_prop_penthouse_2x2", 3, 0)
    put(st, "m036_prop_us_flagpole_2x1", 5, 0)
    put(st, "us_prop_hvac", 1, 2)
    put(st, "us_prop_hvac", 8, 2)
    put_row(st, "us_win_sash", [3, 4, 5, 6], 2)
    put_row(st, "us_win_sash_lit", [3, 4, 5, 6], 3)
    put_row(st, "us_win_arched", [1, 3, 6, 8], 4)
    put(st, "m036_sign_police_2x1", 4, 4)
    put_row(st, "us_win_sash_lit", [1, 3, 4, 5, 6, 8], 5)
    put(st, "us_win_sash", 1, 6)
    put(st, "us_awning_blue_2x1", 4, 6)
    put(st, "us_win_sash", 8, 6)
    put(st, "us_win_bay_2x1", 1, 7)
    put(st, "us_door_stoop_2x1", 4, 7)
    put(st, "us_win_bay_2x1", 7, 7)
    buildings.append({
        "id": "m036_us_police_precinct",
        "nameKo": "미국 시립 경찰서",
        "nameEn": "Municipal Police Precinct",
        "category": "safety",
        "style": "us_civic_artdeco",
        "interior": "police",
        "width": 10, "height": 8,
        "doorEvents": [{"x": 4, "y": 7, "w": 2, "h": 1}],
        "tags": ["경찰서", "지구대", "치안", "police", "precinct", "nypd", "safety"],
        "stamps": st,
    })

    # 3. Neoclassical County Courthouse (14x10)
    st = []
    add_deck(st, "us_deck_conc", 0, 3, 14, 2)
    add_walls(st, "gl_wall_civic_white", 0, 5, 14, 5, ground_y=9)
    add_deck(st, "us_deck_conc", 3, 1, 8, 2)
    add_walls(st, "gl_wall_civic_white", 3, 3, 8, 7, ground_y=9)
    put(st, "us_prop_skylight_2x1", 4, 1)
    put(st, "gl_prop_dome_2x2", 6, 1)
    put(st, "us_prop_skylight_2x1", 8, 1)
    put(st, "m036_prop_us_flagpole_2x1", 1, 3)
    put(st, "m036_prop_us_flagpole_2x1", 11, 3)
    put(st, "m036_prop_pediment_4x1", 5, 3)
    put_row(st, "us_win_arched", [4, 5, 6, 7, 8, 9], 4)
    put_row(st, "us_win_arched", [1, 2, 4, 5, 6, 7, 8, 9, 11, 12], 5)
    put_row(st, "gl_win_arched", [1, 2, 4, 5, 8, 9, 11, 12], 6)
    put(st, "gl_sign_civic_2x1", 6, 6)
    put_row(st, "us_win_sash_lit", [1, 2, 4, 5, 6, 7, 8, 9, 11, 12], 7)
    put_row(st, "us_win_sash", [1, 4, 9, 12], 8)
    put(st, "us_awning_blue_2x1", 6, 8)
    put(st, "us_door_stoop_2x1", 1, 9)
    put_row(st, "us_win_arched", [4, 9], 9)
    put(st, "gl_door_civic_2x1", 6, 9)
    put(st, "us_door_stoop_2x1", 11, 9)
    buildings.append({
        "id": "m036_us_county_courthouse",
        "nameKo": "미국 신고전주의 법원",
        "nameEn": "Neoclassical County Courthouse",
        "category": "civic",
        "style": "us_neoclassical",
        "interior": "courthouse",
        "width": 14, "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 6, "y": 9, "w": 2, "h": 1},
            {"x": 11, "y": 9, "w": 2, "h": 1},
        ],
        "tags": ["법원", "재판소", "군법원", "신고전주의", "courthouse", "neoclassical", "justice", "civic"],
        "stamps": st,
    })

    # 4. White-Column Town Hall (12x9)
    st = []
    add_deck(st, "us_deck_conc", 0, 3, 12, 2)
    add_walls(st, "gl_wall_civic_white", 0, 5, 12, 4, ground_y=8)
    add_sloped_roof(st, "us_roof_slate", 2, 0, 8, 3)
    add_walls(st, "us_wall_clapboard", 2, 3, 8, 6, ground_y=8)
    put(st, "m036_prop_clock_cupola_2x2", 5, 0)
    put(st, "us_prop_chimney", 1, 3)
    put(st, "us_prop_chimney", 10, 3)
    put(st, "m036_prop_pediment_4x1", 4, 3)
    put_row(st, "us_win_sash", [3, 4, 5, 6, 7, 8], 4)
    put_row(st, "us_win_sash_lit", [1, 3, 4, 7, 8, 10], 5)
    put(st, "gl_sign_civic_2x1", 5, 5)
    put_row(st, "us_win_arched", [1, 3, 4, 5, 6, 7, 8, 10], 6)
    put_row(st, "us_win_sash_lit", [1, 3, 8, 10], 7)
    put(st, "us_awning_blue_2x1", 5, 7)
    put(st, "us_win_bay_2x1", 1, 8)
    put(st, "gl_door_civic_2x1", 5, 8)
    put(st, "us_win_bay_2x1", 9, 8)
    buildings.append({
        "id": "m036_us_town_hall",
        "nameKo": "미국 화이트 칼럼 시청",
        "nameEn": "White-Column Town Hall",
        "category": "civic",
        "style": "us_colonial_civic",
        "interior": "cityhall",
        "width": 12, "height": 9,
        "doorEvents": [{"x": 5, "y": 8, "w": 2, "h": 1}],
        "tags": ["시청", "읍사무소", "타운홀", "시계탑", "town-hall", "city-hall", "colonial", "civic"],
        "stamps": st,
    })

    # 5. Carnegie Brick Public Library (12x8)
    st = []
    add_sloped_roof(st, "us_roof_red", 0, 0, 12, 3)
    add_walls(st, "us_wall_brownstone", 0, 3, 12, 5, ground_y=7)
    put(st, "us_prop_chimney", 1, 1)
    put(st, "us_prop_skylight_2x1", 2, 1)
    put(st, "us_prop_skylight_2x1", 8, 1)
    put(st, "us_prop_chimney", 10, 1)
    put(st, "m036_prop_pediment_4x1", 4, 3)
    put_row(st, "us_win_arched", [1, 2, 4, 5, 6, 7, 9, 10], 4)
    put_row(st, "us_win_sash_lit", [1, 2, 4, 7, 9, 10], 5)
    put(st, "gl_sign_civic_2x1", 5, 5)
    put_row(st, "us_win_arched", [1, 2, 9, 10], 6)
    put(st, "us_awning_green_2x1", 5, 6)
    put(st, "us_win_bay_2x1", 1, 7)
    put(st, "us_door_stoop_2x1", 5, 7)
    put(st, "us_win_bay_2x1", 9, 7)
    buildings.append({
        "id": "m036_us_carnegie_library",
        "nameKo": "카네기 벽돌 공공도서관",
        "nameEn": "Carnegie Brick Public Library",
        "category": "civic",
        "style": "us_carnegie_brick",
        "interior": "library",
        "width": 12, "height": 8,
        "doorEvents": [{"x": 5, "y": 7, "w": 2, "h": 1}],
        "tags": ["도서관", "공공도서관", "카네기도서관", "벽돌도서관", "library", "carnegie", "public-library", "civic"],
        "stamps": st,
    })

    # 6. Historic Red-Brick Post Office (10x7)
    st = []
    add_sloped_roof(st, "us_roof_slate", 0, 0, 10, 2)
    add_walls(st, "us_wall_brownstone", 0, 2, 10, 5, ground_y=6)
    put(st, "us_prop_chimney", 1, 0)
    put(st, "m036_prop_clock_cupola_2x2", 4, 0)
    put(st, "us_prop_chimney", 8, 0)
    put(st, "m036_prop_pediment_4x1", 3, 2)
    put_row(st, "us_win_sash_lit", [1, 2, 3, 6, 7, 8], 3)
    put(st, "gl_sign_civic_2x1", 4, 3)
    put_row(st, "us_win_arched", [1, 2, 3, 4, 5, 6, 7, 8], 4)
    put_row(st, "us_win_sash", [1, 2, 7, 8], 5)
    put(st, "us_awning_blue_2x1", 4, 5)
    put(st, "us_win_bay_2x1", 1, 6)
    put(st, "us_door_lobby_2x1", 4, 6)
    put(st, "us_win_bay_2x1", 7, 6)
    buildings.append({
        "id": "m036_us_post_office",
        "nameKo": "미국 적벽돌 우체국",
        "nameEn": "Historic Red-Brick Post Office",
        "category": "civic",
        "style": "us_historic_brick",
        "interior": "postoffice",
        "width": 10, "height": 7,
        "doorEvents": [{"x": 4, "y": 6, "w": 2, "h": 1}],
        "tags": ["우체국", "우편국", "USPS", "벽돌우체국", "post-office", "mail", "usps", "civic"],
        "stamps": st,
    })

    # 7. Grand Union Train Station (14x11)
    st = []
    add_deck(st, "us_deck_conc", 0, 3, 14, 2)
    add_walls(st, "us_wall_artdeco", 0, 5, 14, 6, ground_y=10)
    add_sloped_roof(st, "gl_roof_steel", 3, 0, 8, 3)
    add_walls(st, "gl_wall_sandstone", 3, 3, 8, 8, ground_y=10)
    put(st, "gl_prop_skylight_2x1", 4, 1)
    put(st, "m036_prop_clock_cupola_2x2", 6, 0)
    put(st, "gl_prop_skylight_2x1", 8, 1)
    put(st, "m036_prop_us_flagpole_2x1", 1, 3)
    put(st, "m036_prop_us_flagpole_2x1", 11, 3)
    put(st, "m036_prop_pediment_4x1", 5, 3)
    for ry in (4, 5, 6):
        put_row(st, "us_win_arched", [4, 5, 6, 7, 8, 9], ry)
    for ry in (6, 7, 8):
        put_row(st, "us_win_sash_lit", [1, 2, 11, 12], ry)
    put_row(st, "gl_win_arched", [4, 5, 8, 9], 7)
    put(st, "m036_sign_station_2x1", 6, 7)
    put_row(st, "us_win_ribbon", [4, 5, 6, 7, 8, 9], 8)
    put(st, "gl_awning_blue_2x1", 1, 9)
    put(st, "us_awning_red_2x1", 6, 9)
    put(st, "gl_awning_blue_2x1", 11, 9)
    put(st, "gl_door_terminal_2x1", 1, 10)
    put(st, "us_win_shop_2x1", 4, 10)
    put(st, "gl_door_civic_2x1", 6, 10)
    put(st, "us_win_shop_2x1", 8, 10)
    put(st, "gl_door_terminal_2x1", 11, 10)
    buildings.append({
        "id": "m036_us_union_station",
        "nameKo": "미국 그랜드 유니온 기차역",
        "nameEn": "Grand Union Train Station",
        "category": "transit",
        "style": "us_beaux_arts_station",
        "interior": "station",
        "width": 14, "height": 11,
        "doorEvents": [
            {"x": 1, "y": 10, "w": 2, "h": 1},
            {"x": 6, "y": 10, "w": 2, "h": 1},
            {"x": 11, "y": 10, "w": 2, "h": 1},
        ],
        "tags": ["기차역", "유니온역", "중앙역", "철도역", "train-station", "union-station", "rail", "transit"],
        "stamps": st,
    })

    # 8. City Subway Headhouse (6x6)
    st = []
    add_sloped_roof(st, "gl_roof_teal", 0, 0, 6, 2)
    add_walls(st, "us_wall_brownstone", 0, 2, 6, 4, ground_y=5)
    put(st, "us_prop_skylight_2x1", 2, 0)
    put(st, "m036_sign_station_2x1", 2, 2)
    put_row(st, "us_win_arched", [1, 4], 3)
    put(st, "us_win_bay_2x1", 2, 3)
    put(st, "us_awning_green_2x1", 2, 4)
    put(st, "us_win_sash_lit", 1, 5)
    put(st, "gl_door_terminal_2x1", 2, 5)
    put(st, "us_win_sash_lit", 4, 5)
    buildings.append({
        "id": "m036_us_subway_headhouse",
        "nameKo": "미국 도시 지하철 출입구 역사",
        "nameEn": "City Subway Headhouse",
        "category": "transit",
        "style": "us_historic_subway",
        "interior": "station",
        "width": 6, "height": 6,
        "doorEvents": [{"x": 2, "y": 5, "w": 2, "h": 1}],
        "tags": ["지하철", "지하철출구", "메트로", "헤드하우스", "subway", "metro", "headhouse", "transit"],
        "stamps": st,
    })

    # 9. Downtown Greyhound Bus Terminal (15x7)
    st = []
    add_deck(st, "us_deck_metal", 0, 0, 10, 2)
    add_walls(st, "us_wall_diner", 0, 2, 10, 5, ground_y=6)
    add_deck(st, "gl_deck_steel", 9, 1, 6, 2)
    add_walls(st, "gl_wall_industrial", 9, 3, 6, 4, ground_y=6)
    put(st, "us_prop_skylight_2x1", 1, 0)
    put(st, "us_prop_skylight_2x1", 4, 0)
    put(st, "us_prop_hvac", 7, 0)
    put(st, "us_prop_hvac", 10, 1)
    put(st, "us_prop_antenna", 13, 1)
    put_row(st, "us_win_ribbon", [1, 2, 6, 7, 8], 2)
    put(st, "m036_sign_station_2x1", 3, 2)
    put_row(st, "us_win_ribbon", [1, 2, 3, 4, 5, 6, 7, 8], 3)
    put(st, "gl_win_factory_2x1", 10, 3)
    put(st, "gl_win_factory_2x1", 12, 3)
    put_row(st, "us_win_ribbon", [1, 2, 3, 4, 5, 6, 7, 8], 4)
    put_row(st, "gl_win_ribbon", [10, 11, 12, 13], 4)
    put(st, "us_awning_blue_2x1", 1, 5)
    put(st, "us_awning_blue_2x1", 6, 5)
    put(st, "gl_door_terminal_2x1", 1, 6)
    put(st, "us_win_shop_2x1", 3, 6)
    put(st, "gl_door_terminal_2x1", 6, 6)
    put(st, "us_door_warehouse_2x1", 10, 6)
    put(st, "gl_door_loading_2x1", 12, 6)
    buildings.append({
        "id": "m036_us_greyhound_bus_terminal",
        "nameKo": "미국 다운타운 고속버스 터미널",
        "nameEn": "Downtown Greyhound Bus Terminal",
        "category": "transit",
        "style": "us_midcentury_transit",
        "interior": "station",
        "width": 15, "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 2, "h": 1},
            {"x": 6, "y": 6, "w": 2, "h": 1},
            {"x": 10, "y": 6, "w": 2, "h": 1},
            {"x": 12, "y": 6, "w": 2, "h": 1},
        ],
        "tags": ["버스터미널", "그레이하운드", "고속버스", "터미널", "bus-terminal", "greyhound", "coach", "transit"],
        "stamps": st,
    })

    # 10. Municipal DMV & Records Office (10x7)
    st = []
    add_deck(st, "us_deck_conc", 0, 0, 10, 2)
    add_walls(st, "us_wall_suburb_blue", 0, 2, 10, 5, ground_y=6)
    put(st, "gl_prop_solar_2x1", 1, 0)
    put(st, "us_prop_hvac", 4, 0)
    put(st, "us_prop_hvac", 5, 0)
    put(st, "gl_prop_solar_2x1", 7, 0)
    put_row(st, "us_win_ribbon", range(1, 9), 2)
    put_row(st, "us_win_ribbon", range(1, 9), 3)
    put_row(st, "us_win_sash_lit", [1, 2, 7, 8], 4)
    put(st, "gl_sign_civic_2x1", 4, 4)
    put_row(st, "us_win_sash", [1, 2, 7, 8], 5)
    put(st, "us_awning_blue_2x1", 4, 5)
    put(st, "us_win_shop_2x1", 1, 6)
    put(st, "us_door_lobby_2x1", 4, 6)
    put(st, "us_win_shop_2x1", 7, 6)
    buildings.append({
        "id": "m036_us_dmv_office",
        "nameKo": "미국 차량국·민원등기소",
        "nameEn": "Municipal DMV & Records Office",
        "category": "civic",
        "style": "us_modern_civic",
        "interior": "office",
        "width": 10, "height": 7,
        "doorEvents": [{"x": 4, "y": 6, "w": 2, "h": 1}],
        "tags": ["차량국", "민원실", "등기소", "면허시험장", "DMV", "dmv", "records-office", "civic"],
        "stamps": st,
    })

    # 11. Federal Reserve Granite Hall (14x10)
    st = []
    add_deck(st, "gl_deck_conc", 0, 2, 14, 2)
    add_walls(st, "us_wall_artdeco", 0, 4, 14, 6, ground_y=9)
    add_deck(st, "us_deck_conc", 2, 0, 10, 2)
    add_walls(st, "us_wall_artdeco", 2, 2, 10, 8, ground_y=9)
    put(st, "m036_prop_us_flagpole_2x1", 3, 0)
    put(st, "us_prop_penthouse_2x2", 6, 0)
    put(st, "m036_prop_us_flagpole_2x1", 9, 0)
    put(st, "us_prop_hvac", 1, 2)
    put(st, "us_prop_hvac", 12, 2)
    put(st, "m036_prop_pediment_4x1", 5, 2)
    for ry in (4, 5, 6):
        put_row(st, "gl_win_arched", [1, 3, 4, 5, 6, 7, 8, 9, 10, 12], ry)
    put_row(st, "us_win_arched", [1, 3, 4, 9, 10, 12], 7)
    put(st, "gl_sign_civic_2x1", 6, 7)
    put_row(st, "us_win_sash", [1, 3, 6, 7, 10, 12], 8)
    put(st, "us_win_arched", 1, 9)
    put(st, "gl_door_civic_2x1", 4, 9)
    put(st, "us_win_bay_2x1", 6, 9)
    put(st, "gl_door_civic_2x1", 8, 9)
    put(st, "us_win_arched", 12, 9)
    buildings.append({
        "id": "m036_us_federal_reserve",
        "nameKo": "미국 연방준비은행 화강암 청사",
        "nameEn": "Federal Reserve Granite Hall",
        "category": "civic",
        "style": "us_beaux_arts_granite",
        "interior": "bank",
        "width": 14, "height": 10,
        "doorEvents": [
            {"x": 4, "y": 9, "w": 2, "h": 1},
            {"x": 8, "y": 9, "w": 2, "h": 1},
        ],
        "tags": ["연방준비은행", "중앙은행", "화강암청사", "국고", "federal-reserve", "granite", "treasury", "civic"],
        "stamps": st,
    })

    # 12. Coastal Ferry Terminal (12x8)
    st = []
    add_sloped_roof(st, "gl_roof_teal", 0, 2, 12, 2)
    add_walls(st, "gl_wall_civic_white", 0, 4, 12, 4, ground_y=7)
    add_deck(st, "gl_deck_steel", 4, 0, 4, 2)
    add_walls(st, "us_wall_glass", 4, 2, 4, 6, ground_y=7)
    put(st, "m036_prop_clock_cupola_2x2", 5, 0)
    put(st, "us_prop_skylight_2x1", 1, 2)
    put(st, "us_prop_skylight_2x1", 9, 2)
    put_row(st, "us_win_ribbon", [5, 6], 2)
    put_row(st, "us_win_ribbon", [5, 6], 3)
    put_row(st, "us_win_arched", [1, 2, 9, 10], 4)
    put(st, "m036_sign_station_2x1", 5, 4)
    put_row(st, "us_win_ribbon", [1, 2, 5, 6, 9, 10], 5)
    put(st, "gl_awning_teal_2x1", 1, 6)
    put(st, "gl_awning_blue_2x1", 5, 6)
    put(st, "gl_awning_teal_2x1", 9, 6)
    put(st, "gl_door_terminal_2x1", 1, 7)
    put(st, "gl_door_terminal_2x1", 5, 7)
    put(st, "gl_door_terminal_2x1", 9, 7)
    buildings.append({
        "id": "m036_us_ferry_terminal",
        "nameKo": "미국 해안 페리 터미널",
        "nameEn": "Coastal Ferry Terminal",
        "category": "transit",
        "style": "us_waterfront_transit",
        "interior": "station",
        "width": 12, "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 5, "y": 7, "w": 2, "h": 1},
            {"x": 9, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["페리터미널", "여객선터미널", "항구", "선착장", "ferry-terminal", "harbor", "coastal", "transit"],
        "stamps": st,
    })

    # 13. Municipal Waterworks Hall (11x8)
    st = []
    add_sloped_roof(st, "us_roof_slate", 0, 1, 7, 3)
    add_walls(st, "us_wall_brownstone", 0, 4, 7, 4, ground_y=7)
    add_deck(st, "us_deck_tar", 6, 0, 5, 2)
    add_walls(st, "gl_wall_industrial", 6, 2, 5, 6, ground_y=7)
    put(st, "us_prop_skylight_2x1", 2, 2)
    put(st, "us_prop_chimney", 7, 0)
    put(st, "us_prop_water_tower_2x2", 8, 0)
    put_row(st, "gl_win_ribbon", [7, 8, 9], 2)
    put_row(st, "gl_win_ribbon", [7, 8, 9], 3)
    put(st, "gl_win_factory_2x1", 1, 4)
    put(st, "gl_win_factory_2x1", 4, 4)
    put_row(st, "us_win_arched", [7, 9], 4)
    put(st, "gl_sign_civic_2x1", 2, 5)
    put(st, "gl_win_factory_2x1", 7, 5)
    put_row(st, "us_win_arched", [1, 4, 7, 9], 6)
    put(st, "us_door_warehouse_2x1", 2, 7)
    put(st, "gl_door_loading_2x1", 8, 7)
    buildings.append({
        "id": "m036_us_waterworks_hall",
        "nameKo": "미국 시립 상수도·펌프장",
        "nameEn": "Municipal Waterworks Hall",
        "category": "utility",
        "style": "us_industrial_civic",
        "interior": "factory",
        "width": 11, "height": 8,
        "doorEvents": [
            {"x": 2, "y": 7, "w": 2, "h": 1},
            {"x": 8, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["상수도사업소", "정수장", "펌프장", "급수탑", "waterworks", "utility", "pumping-station", "civic"],
        "stamps": st,
    })

    # 14. County Jailhouse Brick Annex (10x9)
    st = []
    add_deck(st, "us_deck_tar", 0, 0, 10, 2)
    add_walls(st, "us_wall_brownstone", 0, 2, 10, 7, ground_y=8)
    put(st, "us_prop_antenna", 2, 0)
    put(st, "us_prop_penthouse_2x2", 4, 0)
    put(st, "us_prop_hvac", 7, 0)
    put(st, "us_prop_hvac", 8, 1)
    for ry in (2, 3, 4, 5):
        put_row(st, "us_win_sash", [1, 2, 4, 5, 7], ry)
    put(st, "us_prop_fire_escape_1x2", 8, 3)
    put(st, "us_prop_fire_escape_1x2", 8, 5)
    put_row(st, "us_win_sash_lit", [1, 2, 7], 6)
    put(st, "m036_sign_police_2x1", 4, 6)
    put_row(st, "us_win_sash", [1, 2, 4, 5, 7], 7)
    put(st, "us_door_warehouse_2x1", 1, 8)
    put(st, "gl_door_civic_2x1", 5, 8)
    put(st, "us_win_sash", 8, 8)
    buildings.append({
        "id": "m036_us_county_jailhouse",
        "nameKo": "미국 군 구치소 벽돌 별관",
        "nameEn": "County Jailhouse Brick Annex",
        "category": "safety",
        "style": "us_brick_detention",
        "interior": "police",
        "width": 10, "height": 9,
        "doorEvents": [
            {"x": 1, "y": 8, "w": 2, "h": 1},
            {"x": 5, "y": 8, "w": 2, "h": 1},
        ],
        "tags": ["구치소", "교도소", "유치장", "군치안청사", "jailhouse", "county-jail", "detention", "safety"],
        "stamps": st,
    })

    # 15. Community Recreation Center (12x7)
    st = []
    add_sloped_roof(st, "us_roof_red", 0, 1, 6, 2)
    add_walls(st, "us_wall_clapboard", 0, 3, 6, 4, ground_y=6)
    add_deck(st, "us_deck_metal", 5, 0, 7, 2)
    add_walls(st, "us_wall_brownstone", 5, 2, 7, 5, ground_y=6)
    put(st, "us_prop_skylight_2x1", 6, 0)
    put(st, "gl_prop_solar_2x1", 9, 0)
    put(st, "us_prop_hvac", 8, 1)
    put_row(st, "us_win_ribbon", [6, 7, 8, 9, 10], 2)
    put(st, "gl_sign_civic_2x1", 2, 3)
    put(st, "gl_win_factory_2x1", 6, 3)
    put(st, "gl_win_factory_2x1", 9, 3)
    put_row(st, "us_win_sash_lit", [1, 2, 3, 4], 4)
    put_row(st, "us_win_arched", [6, 7, 9, 10], 4)
    put(st, "us_awning_green_2x1", 2, 5)
    put(st, "us_awning_green_2x1", 8, 5)
    put(st, "us_win_sash_lit", 1, 6)
    put(st, "us_door_lobby_2x1", 2, 6)
    put(st, "us_win_shop_2x1", 6, 6)
    put(st, "gl_door_terminal_2x1", 8, 6)
    put(st, "us_win_sash_lit", 10, 6)
    buildings.append({
        "id": "m036_us_community_rec_center",
        "nameKo": "미국 커뮤니티 체육·복지관",
        "nameEn": "Community Recreation Center",
        "category": "civic",
        "style": "us_neighborhood_civic",
        "interior": "hall",
        "width": 12, "height": 7,
        "doorEvents": [
            {"x": 2, "y": 6, "w": 2, "h": 1},
            {"x": 8, "y": 6, "w": 2, "h": 1},
        ],
        "tags": ["커뮤니티센터", "주민센터", "체육관", "복지관", "rec-center", "community-center", "gym", "civic"],
        "stamps": st,
    })

    # 16. City Hall Annex Tower (10x12)
    st = []
    add_deck(st, "us_deck_conc", 0, 4, 10, 2)
    add_walls(st, "us_wall_artdeco", 0, 6, 10, 6, ground_y=11)
    add_deck(st, "us_deck_conc", 2, 0, 6, 2)
    add_walls(st, "us_wall_artdeco", 2, 2, 6, 10, ground_y=11)
    put(st, "us_prop_antenna", 2, 0)
    put(st, "us_prop_penthouse_2x2", 4, 0)
    put(st, "us_prop_antenna", 7, 0)
    put(st, "us_prop_hvac", 1, 4)
    put(st, "us_prop_hvac", 8, 4)
    put(st, "m036_prop_pediment_4x1", 3, 2)
    for ry in (3, 4, 5):
        put_row(st, "us_win_sash", [3, 4, 5, 6], ry)
    for ry in (6, 7, 8):
        put_row(st, "us_win_ribbon", [1, 3, 4, 5, 6, 8], ry)
    put_row(st, "us_win_sash_lit", [1, 3, 6, 8], 9)
    put(st, "gl_sign_civic_2x1", 4, 9)
    put_row(st, "us_win_arched", [1, 8], 10)
    put(st, "us_awning_blue_2x1", 4, 10)
    put(st, "us_win_shop_2x1", 1, 11)
    put(st, "gl_door_civic_2x1", 4, 11)
    put(st, "us_win_shop_2x1", 7, 11)
    buildings.append({
        "id": "m036_us_city_hall_annex",
        "nameKo": "미국 시청 별관 타워",
        "nameEn": "City Hall Annex Tower",
        "category": "civic",
        "style": "us_artdeco_tower",
        "interior": "office",
        "width": 10, "height": 12,
        "doorEvents": [{"x": 4, "y": 11, "w": 2, "h": 1}],
        "tags": ["시청별관", "관공서타워", "아르데코", "행정청사", "city-hall-annex", "civic-tower", "art-deco"],
        "stamps": st,
    })

    # 17. Heritage Clock-Tower Station (10x11)
    st = []
    add_sloped_roof(st, "us_roof_slate", 3, 4, 7, 3)
    add_walls(st, "us_wall_brownstone", 3, 7, 7, 4, ground_y=10)
    add_deck(st, "us_deck_tar", 0, 0, 4, 2)
    add_walls(st, "us_wall_brownstone", 0, 2, 4, 9, ground_y=10)
    put(st, "m036_prop_clock_cupola_2x2", 1, 0)
    put(st, "us_prop_skylight_2x1", 5, 5)
    for ry in (3, 5, 7):
        put_row(st, "us_win_arched", [1, 2], ry)
    put_row(st, "us_win_sash_lit", [1, 2], 8)
    put(st, "m036_sign_station_2x1", 5, 7)
    put_row(st, "us_win_arched", [4, 7, 8], 8)
    put(st, "us_win_bay_2x1", 5, 8)
    put(st, "us_awning_red_2x1", 5, 9)
    put(st, "us_door_stoop_2x1", 1, 10)
    put(st, "gl_door_terminal_2x1", 5, 10)
    put(st, "us_win_sash_lit", 8, 10)
    buildings.append({
        "id": "m036_us_clock_tower_station",
        "nameKo": "미국 헤리티지 시계탑 역",
        "nameEn": "Heritage Clock-Tower Station",
        "category": "transit",
        "style": "us_romanesque_station",
        "interior": "station",
        "width": 10, "height": 11,
        "doorEvents": [
            {"x": 1, "y": 10, "w": 2, "h": 1},
            {"x": 5, "y": 10, "w": 2, "h": 1},
        ],
        "tags": ["시계탑역", "근대역사", "기차역", "철도역", "clock-tower-station", "heritage-station", "rail", "transit"],
        "stamps": st,
    })

    # 18. Downtown Public Parking Structure (9x10)
    st = []
    add_deck(st, "gl_deck_conc", 0, 0, 9, 2)
    add_walls(st, "gl_wall_panelka", 0, 2, 9, 8, ground_y=9)
    put(st, "us_prop_penthouse_2x2", 1, 0)
    put(st, "gl_prop_solar_2x1", 4, 0)
    put(st, "gl_prop_solar_2x1", 6, 0)
    put(st, "us_prop_hvac", 4, 1)
    for ry in (2, 3, 4, 5, 6, 7):
        put_row(st, "gl_win_ribbon", range(1, 8), ry)
    put_row(st, "us_win_ribbon", [1, 2, 6, 7], 8)
    put(st, "gl_sign_civic_2x1", 3, 8)
    put(st, "us_door_warehouse_2x1", 1, 9)
    put(st, "us_door_porch_1x1", 4, 9)
    put(st, "us_door_warehouse_2x1", 6, 9)
    buildings.append({
        "id": "m036_us_parking_structure",
        "nameKo": "미국 다운타운 공영 주차빌딩",
        "nameEn": "Downtown Public Parking Structure",
        "category": "transit",
        "style": "us_concrete_garage",
        "interior": "garage",
        "width": 9, "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 4, "y": 9, "w": 1, "h": 1},
            {"x": 6, "y": 9, "w": 2, "h": 1},
        ],
        "tags": ["공영주차장", "주차빌딩", "주차타워", "다운타운", "parking-garage", "parking-structure", "transit"],
        "stamps": st,
    })

    # 19. Municipal Archives Hall (12x8)
    st = []
    add_deck(st, "us_deck_conc", 0, 0, 12, 2)
    add_walls(st, "gl_wall_sandstone", 0, 2, 12, 6, ground_y=7)
    put(st, "us_prop_skylight_2x1", 2, 0)
    put(st, "gl_prop_skylight_2x1", 5, 0)
    put(st, "us_prop_skylight_2x1", 8, 0)
    put(st, "m036_prop_us_flagpole_2x1", 5, 1)
    put(st, "m036_prop_pediment_4x1", 4, 2)
    put_row(st, "gl_win_arched", [1, 3, 5, 6, 8, 10], 3)
    put_row(st, "gl_win_arched", [1, 3, 5, 6, 8, 10], 4)
    put_row(st, "us_win_sash", [1, 3, 8, 10], 5)
    put(st, "gl_sign_civic_2x1", 5, 5)
    put_row(st, "us_win_arched", [1, 3, 8, 10], 6)
    put(st, "us_win_bay_2x1", 1, 7)
    put(st, "gl_door_civic_2x1", 5, 7)
    put(st, "us_win_bay_2x1", 9, 7)
    buildings.append({
        "id": "m036_us_municipal_archives",
        "nameKo": "미국 시립 공문서·기록보관소",
        "nameEn": "Municipal Archives Hall",
        "category": "civic",
        "style": "us_neoclassical_stone",
        "interior": "library",
        "width": 12, "height": 8,
        "doorEvents": [{"x": 5, "y": 7, "w": 2, "h": 1}],
        "tags": ["기록보관소", "공문서관", "아카이브", "시립기록관", "archives", "records", "neoclassical", "civic"],
        "stamps": st,
    })

    # 20. Grand State Capitol Civic Hall (14x12)
    st = []
    add_deck(st, "us_deck_conc", 0, 5, 14, 2)
    add_walls(st, "gl_wall_civic_white", 0, 7, 14, 5, ground_y=11)
    add_deck(st, "us_deck_conc", 3, 2, 8, 3)
    add_walls(st, "gl_wall_civic_white", 3, 5, 8, 7, ground_y=11)
    add_deck(st, "gl_deck_conc", 5, 0, 4, 2)
    add_walls(st, "gl_wall_civic_white", 5, 2, 4, 3, ground_y=11)
    put(st, "gl_prop_dome_2x2", 6, 0)
    put(st, "m036_prop_us_flagpole_2x1", 3, 2)
    put(st, "m036_prop_us_flagpole_2x1", 9, 2)
    put(st, "us_prop_skylight_2x1", 1, 5)
    put(st, "us_prop_skylight_2x1", 11, 5)
    put_row(st, "gl_win_arched", [6, 7], 3)
    put(st, "m036_prop_pediment_4x1", 5, 5)
    for ry in (6, 7, 8):
        put_row(st, "us_win_arched", [4, 5, 6, 7, 8, 9], ry)
    for ry in (7, 8, 9):
        put_row(st, "us_win_arched", [1, 2, 11, 12], ry)
    put_row(st, "gl_win_arched", [4, 5, 8, 9], 9)
    put(st, "gl_sign_civic_2x1", 6, 9)
    put_row(st, "us_win_sash_lit", [1, 2, 4, 9, 11, 12], 10)
    put(st, "us_awning_blue_2x1", 6, 10)
    put(st, "us_door_stoop_2x1", 1, 11)
    put(st, "us_win_arched", 4, 11)
    put(st, "gl_door_civic_2x1", 6, 11)
    put(st, "us_win_arched", 9, 11)
    put(st, "us_door_stoop_2x1", 11, 11)
    buildings.append({
        "id": "m036_us_state_capitol",
        "nameKo": "미국 주 의사당 시민청사",
        "nameEn": "Grand State Capitol Civic Hall",
        "category": "civic",
        "style": "us_state_capitol",
        "interior": "cityhall",
        "width": 14, "height": 12,
        "doorEvents": [
            {"x": 1, "y": 11, "w": 2, "h": 1},
            {"x": 6, "y": 11, "w": 2, "h": 1},
            {"x": 11, "y": 11, "w": 2, "h": 1},
        ],
        "tags": ["주의사당", "의사당", "국회의사당", "시청사", "state-capitol", "capitol", "dome", "civic"],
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
