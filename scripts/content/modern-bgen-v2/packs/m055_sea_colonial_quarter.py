"""Pack `m055_sea_colonial_quarter` — 동남아 식민지 양식·아케이드 20종 (Global Modern 2,000).

Generates 6 bespoke 16px modular parts (`m055_*`) into:
  tiledata/modern-city/global2000/packs/m055_sea_colonial_quarter/parts/
and compiles 20 distinct Saigon / Singapore / Manila / Yangon tropical colonial quarter
buildings via `build_modern_pack(...)` into:
  tiledata/modern-city/global2000/packs/m055_sea_colonial_quarter/

Strict guarantees:
  - Locked `fable-city.json` palette (pv=0, av=0, #000000=0px, pixelDiff=0)
  - >= 2 roof rows on every volume; grounded rooftop props only on solid roof cells
  - Zero floating 8-connected components; zero opening overlaps
  - Flush bottom-row `doorEvents` matching every entrance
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

PACK_ID = "m055_sea_colonial_quarter"
PACK_CODE = "m055"
REGION = "sea"
PACK_TITLE = "동남아 식민지 양식·아케이드 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# 6 Bespoke Modular Parts (`m055_*`)
# ---------------------------------------------------------------------------

def make_m055_prop_colonial_cupola_2x2() -> Image.Image:
    """32x32 Saigon/Singapore tropical colonial clock cupola with verdigris dome & white plinth."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    st_out = rc("stone", 0)
    st_lo = rc("stone", 2)
    wh_lo = rc("white", 1)
    wh_md = rc("white", 3)
    wh_hi = rc("white", 5)
    wh_top = rc("white", 6)
    cr_md = rc("cream", 4)
    cr_hi = rc("cream", 6)
    tl_out = rc("teal", 0)
    tl_dk = rc("teal", 1)
    tl_lo = rc("teal", 2)
    tl_md = rc("teal", 3)
    tl_hi = rc("teal", 4)
    tl_lt = rc("teal", 5)
    yl_md = rc("yellow", 3)
    yl_hi = rc("yellow", 5)
    nv_dk = rc("navy", 0)
    gr_md = rc("midori", 3)
    gr_lo = rc("midori", 1)

    # 1. Gilded colonial brass finial spire (y=1..5)
    _fill(im, 15, 1, 17, 5, st_out)
    _set(im, 15, 1, yl_hi)
    _set(im, 16, 1, yl_md)
    _fill(im, 14, 3, 18, 5, yl_md)
    _set(im, 15, 3, yl_hi)

    # 2. Curved verdigris copper tropical cupola dome (y=5..13)
    dome_spans = [
        (5, 13, 19),
        (6, 11, 21),
        (7, 9, 23),
        (8, 8, 24),
        (9, 7, 25),
        (10, 6, 26),
        (11, 5, 27),
        (12, 5, 27),
    ]
    for y, x0, x1 in dome_spans:
        _fill(im, x0, y, x1, y + 1, tl_out)
        for x in range(x0 + 1, x1 - 1):
            rib = (x - 16) % 3 == 0
            if x < 14:
                col = tl_lt if rib else tl_hi
            elif x < 19:
                col = tl_hi if rib else tl_md
            else:
                col = tl_lo if rib else tl_dk
            _set(im, x, y, col)
    # Cream cornice & gilded molding ring (y=12..14)
    _fill(im, 4, 12, 28, 14, st_out)
    _fill(im, 5, 12, 27, 13, yl_hi)
    _fill(im, 5, 13, 27, 14, wh_top)

    # 3. Whitewashed colonial stucco clock drum with flanking louvered vents (y=14..27)
    _fill(im, 5, 14, 27, 27, st_out)
    _fill(im, 6, 14, 26, 27, wh_hi)
    _fill(im, 6, 14, 9, 27, wh_top)
    _fill(im, 23, 14, 26, 27, wh_md)
    # Flanking tropical louvered side vents (x=7..10 and x=22..25, y=17..24)
    for vx in (7, 22):
        _fill(im, vx, 17, vx + 3, 24, st_out)
        for vy in range(18, 23):
            _set(im, vx + 1, vy, gr_md if vy % 2 == 0 else gr_lo)

    # 4. Illuminated Saigon Post Office circular clock dial (x=11..21, y=15..25)
    _fill(im, 12, 15, 20, 25, st_out)
    _fill(im, 11, 16, 21, 24, st_out)
    _fill(im, 12, 16, 20, 24, cr_hi)
    _fill(im, 12, 16, 20, 17, cr_md)
    # Brass cardinal markers + 10:10 hands
    for tx, ty in ((15, 16), (16, 16), (15, 23), (16, 23), (12, 19), (19, 19)):
        _set(im, tx, ty, yl_md)
    _set(im, 15, 20, nv_dk)
    _set(im, 16, 20, nv_dk)
    _set(im, 14, 19, nv_dk)
    _set(im, 13, 18, nv_dk)
    _set(im, 17, 19, nv_dk)
    _set(im, 18, 18, nv_dk)

    # 5. Grounded stepped colonial cornice & plinth base (y=26..32)
    _fill(im, 3, 26, 29, 32, st_out)
    _fill(im, 4, 26, 28, 27, wh_top)
    _fill(im, 4, 27, 28, 30, wh_hi)
    _fill(im, 4, 30, 28, 31, wh_lo)
    for px in (8, 15, 22):
        _fill(im, px, 27, px + 1, 31, st_lo)
    return im


def make_m055_prop_glass_conservatory_2x2() -> Image.Image:
    """32x32 Tropical Victorian wrought-iron & glass conservatory dome with interior palms."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    st_out = rc("stone", 0)
    wh_lo = rc("white", 1)
    wh_md = rc("white", 3)
    wh_hi = rc("white", 5)
    wh_top = rc("white", 6)
    gl_out = rc("glass", 0)
    gl_dk = rc("glass", 2)
    gl_md = rc("glass", 3)
    gl_hi = rc("glass", 5)
    gl_lt = rc("glass", 6)
    fg_lo = rc("foliage", 2)
    fg_md = rc("foliage", 4)
    fg_hi = rc("foliage", 5)
    yl_hi = rc("yellow", 5)

    # 1. Delicate whitewashed ironwork crest lantern (y=2..6)
    _fill(im, 13, 2, 19, 6, st_out)
    _fill(im, 14, 3, 18, 5, wh_top)
    _set(im, 15, 2, yl_hi)
    _set(im, 16, 2, yl_hi)

    # 2. Curved Victorian conservatory glass dome (y=6..18)
    spans = [
        (6, 10, 22),
        (7, 8, 24),
        (8, 7, 25),
        (9, 6, 26),
        (10, 5, 27),
        (11, 5, 27),
        (12, 4, 28),
        (13, 4, 28),
        (14, 4, 28),
        (15, 4, 28),
        (16, 4, 28),
        (17, 4, 28),
    ]
    for y, x0, x1 in spans:
        _fill(im, x0, y, x1, y + 1, gl_out)
        for x in range(x0 + 1, x1 - 1):
            if x in (8, 12, 16, 20, 24) or y in (10, 14):
                col = wh_top if x <= 16 else wh_hi
            elif x < 14 and y < 13:
                col = gl_lt if (x + y) % 3 == 0 else gl_hi
            elif x < 21:
                col = gl_hi if y < 11 else gl_md
            else:
                col = gl_dk
            _set(im, x, y, col)

    # 3. Glazed arcade gallery wall with tropical palm silhouettes inside (y=18..27)
    _fill(im, 3, 18, 29, 27, st_out)
    _fill(im, 4, 18, 28, 19, wh_top)
    _fill(im, 4, 19, 28, 26, gl_md)
    # Interior lush tropical fronds visible behind glass
    for fx, fy in (
        (7, 22), (8, 21), (9, 22), (8, 23), (8, 24),
        (15, 21), (16, 20), (17, 21), (14, 22), (16, 22), (18, 22), (16, 23), (16, 24),
        (22, 22), (23, 21), (24, 22), (23, 23), (23, 24),
    ):
        _set(im, fx, fy, fg_hi if fy <= 21 else (fg_md if fy == 22 else fg_lo))
    # Specular glass reflections
    for sx, sy in ((6, 20), (7, 20), (13, 20), (21, 20)):
        _set(im, sx, sy, gl_lt)
    # White ironwork mullions
    for mx in (4, 10, 15, 20, 27):
        _fill(im, mx, 19, mx + 1, 26, wh_top if mx <= 15 else wh_hi)

    # 4. Grounded continuous white-stone conservatory parapet base (y=26..32)
    _fill(im, 2, 26, 30, 32, st_out)
    _fill(im, 3, 26, 29, 27, wh_top)
    _fill(im, 3, 27, 29, 30, wh_hi)
    _fill(im, 3, 30, 29, 31, wh_lo)
    for bx in (7, 13, 19, 25):
        _fill(im, bx, 28, bx + 2, 30, wh_md)
    return im


def make_m055_win_colonial_veranda_2x1() -> Image.Image:
    """32x16 Twin tropical colonial louvered veranda bay with green shutters & white balustrade."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("stone", 0)
    wh_lo = rc("white", 1)
    wh_md = rc("white", 3)
    wh_hi = rc("white", 5)
    wh_top = rc("white", 6)
    gr_out = rc("midori", 0)
    gr_lo = rc("midori", 2)
    gr_md = rc("midori", 3)
    gr_hi = rc("midori", 4)
    gl_dk = rc("glass", 1)
    gl_md = rc("glass", 3)
    gl_hi = rc("glass", 5)
    cr_hi = rc("cream", 5)
    yl_md = rc("yellow", 4)

    # 1. Whitewashed colonial cornice lintel & twin keystones (y=0..3)
    _fill(im, 1, 1, 31, 3, st_out)
    _fill(im, 2, 1, 30, 2, wh_top)
    _fill(im, 2, 2, 30, 3, wh_md)
    for kx in (8, 22):
        _fill(im, kx, 0, kx + 2, 3, wh_top)
        _set(im, kx + 1, 1, wh_hi)

    # 2. Twin French-Indochina tall louvered windows (left x=2..15, right x=17..30)
    for bx in (2, 17):
        # Flanking tropical forest-green jalousie shutters (3px each side)
        for sx in (bx, bx + 10):
            _fill(im, sx, 3, sx + 3, 12, gr_out)
            _fill(im, sx + 1, 3, sx + 2, 11, gr_md)
            for ly in (4, 6, 8, 10):
                _set(im, sx + 1, ly, gr_hi)
                _set(im, sx + 1, ly + 1, gr_lo)

        # Arched glass & warm interior glow
        _fill(im, bx + 3, 3, bx + 10, 12, st_out)
        _fill(im, bx + 4, 4, bx + 9, 11, gl_md)
        _fill(im, bx + 4, 4, bx + 9, 6, gl_dk)
        _fill(im, bx + 4, 8, bx + 9, 11, cr_hi)
        _fill(im, bx + 5, 9, bx + 8, 11, yl_md)
        _set(im, bx + 5, 5, gl_hi)
        _set(im, bx + 6, 6, gl_hi)
        # White colonial muntin bars
        _fill(im, bx + 6, 4, bx + 7, 11, wh_top)
        _fill(im, bx + 4, 7, bx + 9, 8, wh_top)

    # Central white stucco mullion pier between bays
    _fill(im, 15, 3, 17, 12, wh_hi)
    _fill(im, 15, 3, 16, 12, wh_top)

    # 3. White colonial balustrade sill with turned spindles (y=12..16)
    _fill(im, 1, 12, 31, 16, st_out)
    _fill(im, 2, 12, 30, 13, wh_top)
    _fill(im, 2, 13, 30, 15, wh_lo)
    for rx in range(3, 30, 3):
        _fill(im, rx, 13, rx + 2, 15, wh_top)
    _fill(im, 2, 15, 30, 16, st_out)
    return im


def make_m055_door_colonial_arcade_2x1() -> Image.Image:
    """32x16 Grand Southeast Asian colonial arched portico with fanlight & double teak doors."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("stone", 0)
    st_lo = rc("stone", 2)
    wh_lo = rc("white", 1)
    wh_md = rc("white", 3)
    wh_hi = rc("white", 5)
    wh_top = rc("white", 6)
    wd_out = rc("wood", 0)
    wd_dk = rc("wood", 2)
    wd_md = rc("wood", 4)
    wd_hi = rc("wood", 5)
    yl_md = rc("yellow", 3)
    yl_hi = rc("yellow", 5)
    cr_hi = rc("cream", 6)
    gl_md = rc("glass", 3)
    gl_hi = rc("glass", 5)

    # 1. Moulded white stucco arch surround & flanking fluted pilasters (x=1..31, y=0..16)
    _fill(im, 1, 0, 31, 16, st_out)
    _fill(im, 2, 1, 30, 15, wh_hi)
    # Left & right fluted pilasters
    _fill(im, 2, 1, 6, 15, wh_top)
    _fill(im, 4, 2, 5, 14, wh_md)
    _fill(im, 26, 1, 30, 15, wh_md)
    _fill(im, 28, 2, 29, 14, wh_lo)
    # Carved arch keystone at top center
    _fill(im, 14, 0, 18, 3, wh_top)
    _fill(im, 15, 1, 17, 2, yl_hi)

    # 2. Recessed arched doorway & warm fanlight transom (x=6..26, y=2..14)
    _fill(im, 7, 2, 25, 14, wd_out)
    _fill(im, 6, 4, 26, 14, wd_out)
    # Semicircular stained/lit fanlight transom (y=3..6)
    _fill(im, 9, 3, 23, 6, gl_md)
    _fill(im, 11, 3, 21, 5, cr_hi)
    _fill(im, 13, 4, 19, 5, yl_hi)
    _set(im, 10, 4, gl_hi)
    _set(im, 21, 4, gl_hi)
    # White radiating fanlight bars
    _fill(im, 15, 3, 17, 6, wh_top)
    _fill(im, 7, 6, 25, 7, wh_top)

    # 3. Double carved tropical teak colonial doors with louvered panels & brass handles (y=7..14)
    for dx in (8, 17):
        _fill(im, dx, 7, dx + 7, 14, wd_md)
        _fill(im, dx + 1, 8, dx + 6, 10, wd_dk)
        _fill(im, dx + 1, 8, dx + 6, 9, wd_hi)
        _fill(im, dx + 1, 11, dx + 6, 13, wd_dk)
    # Center door seam & brass handles
    _fill(im, 15, 7, 17, 14, wd_out)
    _set(im, 14, 10, yl_hi)
    _set(im, 17, 10, yl_hi)
    _set(im, 14, 11, yl_md)
    _set(im, 17, 11, yl_md)

    # 4. Flush ground limestone entry threshold step (y=14..16)
    _fill(im, 2, 14, 30, 16, st_out)
    _fill(im, 3, 14, 29, 15, wh_top)
    _fill(im, 4, 15, 28, 16, st_lo)
    return im


def make_m055_prop_balustrade_palm_2x1() -> Image.Image:
    """32x16 Colonial white stone terrace balustrade with twin terracotta palm urns & lamp."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("stone", 0)
    wh_lo = rc("white", 1)
    wh_md = rc("white", 3)
    wh_hi = rc("white", 5)
    wh_top = rc("white", 6)
    br_out = rc("rooftile", 0)
    br_md = rc("rooftile", 3)
    br_hi = rc("rooftile", 4)
    fg_out = rc("foliage", 0)
    fg_lo = rc("foliage", 2)
    fg_md = rc("foliage", 4)
    fg_hi = rc("foliage", 5)
    fg_lt = rc("foliage", 6)
    yl_md = rc("yellow", 3)
    yl_hi = rc("yellow", 5)
    cr_hi = rc("cream", 6)

    # 1. Continuous grounded colonial white balustrade plinth (x=1..31, y=10..16)
    _fill(im, 1, 10, 31, 16, st_out)
    _fill(im, 2, 10, 30, 11, wh_top)
    _fill(im, 2, 11, 30, 14, wh_md)
    _fill(im, 2, 14, 30, 15, wh_lo)
    # White turned stone balusters in central span (x=10..22)
    for bx in range(10, 22, 3):
        _fill(im, bx, 11, bx + 2, 14, wh_top)
        _set(im, bx + 2, 12, wh_hi)

    # 2. Twin terracotta planter urns on left (x=3..10) & right (x=22..29)
    for ux in (3, 22):
        _fill(im, ux, 9, ux + 7, 14, br_out)
        _fill(im, ux + 1, 9, ux + 6, 10, br_hi)
        _fill(im, ux + 1, 10, ux + 6, 13, br_md)

    # 3. Tropical fan-palm frond rosettes growing out of both urns (y=2..9)
    for cx in (6, 25):
        _fill(im, cx - 1, 6, cx + 2, 9, fg_lo)
        fronds = [
            (-4, -2), (-3, -3), (-2, -4), (-1, -4), (0, -5), (1, -4), (2, -4), (3, -3), (4, -2),
            (-3, -1), (-2, -2), (-1, -2), (0, -3), (1, -2), (2, -2), (3, -1),
            (-2, 0), (0, -1), (2, 0),
        ]
        for dx, dy in fronds:
            px, py = cx + dx, 7 + dy
            if 1 <= px < 31 and 1 <= py < 10:
                if dy <= -4 or abs(dx) == 4:
                    _set(im, px, py, fg_out if abs(dx) == 4 else fg_lt)
                elif dy <= -2:
                    _set(im, px, py, fg_hi if dx <= 0 else fg_md)
                else:
                    _set(im, px, py, fg_md)

    # 4. Central colonial wrought-iron globe lamp post (x=14..18, y=3..10)
    _fill(im, 15, 6, 17, 11, st_out)
    _fill(im, 14, 3, 18, 7, st_out)
    _fill(im, 15, 4, 17, 6, cr_hi)
    _set(im, 15, 5, yl_hi)
    _set(im, 16, 3, yl_md)
    return im


def make_m055_sign_colonial_plaque_2x1() -> Image.Image:
    """32x16 Ornate French-Indochina / Straits heritage fascia plaque with gilded border & sconces."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("stone", 0)
    wh_hi = rc("white", 5)
    wh_top = rc("white", 6)
    nv_out = rc("navy", 0)
    nv_bg = rc("navy", 2)
    nv_hi = rc("navy", 3)
    yl_lo = rc("yellow", 2)
    yl_md = rc("yellow", 4)
    yl_hi = rc("yellow", 5)
    cr_hi = rc("cream", 6)
    rd_md = rc("red", 2)

    # Stepped classical pediment cap & mounting brackets (y=1..14)
    _fill(im, 8, 1, 24, 3, st_out)
    _fill(im, 9, 1, 23, 2, wh_top)
    _fill(im, 1, 3, 31, 14, nv_out)
    _fill(im, 2, 3, 30, 13, yl_lo)
    _fill(im, 2, 3, 30, 4, yl_hi)
    _fill(im, 3, 5, 29, 12, nv_bg)
    # Subtle crimson corner rosettes & inner gold rule
    _fill(im, 4, 6, 28, 11, nv_hi)
    _fill(im, 5, 6, 27, 11, nv_bg)
    _set(im, 4, 6, rd_md)
    _set(im, 27, 6, rd_md)
    _set(im, 4, 10, rd_md)
    _set(im, 27, 10, rd_md)

    # Crisp gilded heritage serif lettering bars
    for lx in (6, 10, 14, 18, 22):
        _fill(im, lx, 7, lx + 3, 8, cr_hi)
        _fill(im, lx + 1, 8, lx + 2, 10, yl_hi)
    _fill(im, 6, 9, 9, 10, yl_md)
    _fill(im, 14, 9, 17, 10, yl_md)
    _fill(im, 22, 9, 25, 10, yl_md)

    # Twin warm brass wall sconces on outer flanks (connected to plaque frame)
    for sx in (1, 29):
        _fill(im, sx, 6, sx + 2, 10, st_out)
        _set(im, sx, 7, yl_hi)
        _set(im, sx + 1, 8, cr_hi)
    _fill(im, 3, 13, 29, 14, wh_hi)
    return im


def build_bespoke_parts() -> list[Path]:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    builders = {
        "m055_prop_colonial_cupola_2x2": make_m055_prop_colonial_cupola_2x2,
        "m055_prop_glass_conservatory_2x2": make_m055_prop_glass_conservatory_2x2,
        "m055_win_colonial_veranda_2x1": make_m055_win_colonial_veranda_2x1,
        "m055_door_colonial_arcade_2x1": make_m055_door_colonial_arcade_2x1,
        "m055_prop_balustrade_palm_2x1": make_m055_prop_balustrade_palm_2x1,
        "m055_sign_colonial_plaque_2x1": make_m055_sign_colonial_plaque_2x1,
    }
    saved: list[Path] = []
    for name, fn in builders.items():
        im = fn()
        saved.append(save_modern_part(im, PARTS_DIR / f"{name}.png", check_dark0=True))
    return saved


# ---------------------------------------------------------------------------
# Stamp Helpers (Clean, Composable, Zero Floating Parts)
# ---------------------------------------------------------------------------

def deck(prefix: str, x: int, y: int, w: int, h: int) -> dict[str, Any]:
    assert h >= 2 and w >= 2, f"deck {prefix} must be >= 2x2"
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
        "sw": f"{prefix}_sw",
        "s": f"{prefix}_s",
        "se": f"{prefix}_se",
        "center": [f"{prefix}_cA", f"{prefix}_cB"],
    }


def sloped_roof(prefix: str, x: int, y: int, w: int, rows: int) -> list[dict[str, Any]]:
    assert rows >= 2 and w >= 2, f"sloped_roof {prefix} must be >= 2 rows"
    out: list[dict[str, Any]] = [
        {
            "macro": "wall_span",
            "x": x,
            "y": y,
            "w": w,
            "left": f"{prefix}_ridge_l",
            "mids": [f"{prefix}_ridge_m"],
            "right": f"{prefix}_ridge_r",
        }
    ]
    for ry in range(1, rows - 1):
        out.append({
            "macro": "wall_span",
            "x": x,
            "y": y + ry,
            "w": w,
            "left": f"{prefix}_slope_l",
            "mids": [f"{prefix}_slope_mA", f"{prefix}_slope_mB"],
            "right": f"{prefix}_slope_r",
        })
    out.append({
        "macro": "wall_span",
        "x": x,
        "y": y + rows - 1,
        "w": w,
        "left": f"{prefix}_eave_l",
        "mids": [f"{prefix}_eave_m"],
        "right": f"{prefix}_eave_r",
    })
    return out


def wall_rows(prefix: str, x: int, y0: int, y1_excl: int, w: int, *, ground_row: bool = False) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for y in range(y0, y1_excl):
        if ground_row and y == y1_excl - 1:
            out.append({
                "macro": "wall_span",
                "x": x,
                "y": y,
                "w": w,
                "left": f"{prefix}_gf_l",
                "mids": [f"{prefix}_gf_m"],
                "right": f"{prefix}_gf_r",
            })
        else:
            out.append({
                "macro": "wall_span",
                "x": x,
                "y": y,
                "w": w,
                "left": f"{prefix}_l",
                "mids": [f"{prefix}_mA", f"{prefix}_mB"],
                "right": f"{prefix}_r",
            })
    return out


def p(part: str, x: int, y: int) -> dict[str, Any]:
    return {"part": part, "x": x, "y": y}


# ---------------------------------------------------------------------------
# 20 Distinct Saigon / Singapore / Manila / Yangon Colonial Quarter Buildings
# ---------------------------------------------------------------------------

def build_specs() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Saigon yellow-stucco central post office (14x10)
    buildings.append({
        "id": "m055_saigon_central_post",
        "nameKo": "사이공 황토 스투코 중앙우체국",
        "nameEn": "Saigon Yellow-Stucco Central Post Office",
        "category": "civic",
        "style": "sea-colonial-saigon",
        "interior": "post_office",
        "width": 14,
        "height": 10,
        "doorEvents": [
            {"x": 6, "y": 9, "w": 2, "h": 1},
        ],
        "tags": ["사이공", "중앙우체국", "황토", "스투코", "식민지", "우체국", "saigon", "post-office", "colonial", "yellow-stucco"],
        "stamps": [
            # Stepped central clock pavilion (x=4..10, y=0..10) + vaulted gallery wings (x=0..4, x=10..14, y=2..10)
            deck("sea_deck_conc", 4, 0, 6, 3),
            *wall_rows("sea_wall_yellow", 4, 3, 10, 6, ground_row=True),
            deck("sea_deck_conc", 0, 2, 4, 2),
            *wall_rows("sea_wall_yellow", 0, 4, 10, 4, ground_row=True),
            deck("sea_deck_conc", 10, 2, 4, 2),
            *wall_rows("sea_wall_yellow", 10, 4, 10, 4, ground_row=True),
            # Iconic clock cupola & vaulted ironwork skylights grounded on solid deck cells
            p("m055_prop_colonial_cupola_2x2", 6, 0),
            p("gl_prop_skylight_2x1", 1, 2),
            p("gl_prop_skylight_2x1", 11, 2),
            # Rhythmic green-shuttered colonial verandas & arched postal hall windows
            p("m055_win_colonial_veranda_2x1", 6, 4),
            p("sea_win_arched", 1, 5),
            p("sea_win_arched", 2, 5),
            p("sea_win_arched", 11, 5),
            p("sea_win_arched", 12, 5),
            p("m055_win_colonial_veranda_2x1", 1, 7),
            p("m055_win_colonial_veranda_2x1", 6, 6),
            p("m055_win_colonial_veranda_2x1", 11, 7),
            p("m055_sign_colonial_plaque_2x1", 6, 8),
            # Ground-floor arched colonnade & grand central portal
            p("sea_win_arched", 1, 9),
            p("sea_win_arched", 3, 9),
            p("m055_door_colonial_arcade_2x1", 6, 9),
            p("sea_win_arched", 10, 9),
            p("sea_win_arched", 12, 9),
        ],
    })

    # 2. Singapore white grand colonial hotel (14x11)
    buildings.append({
        "id": "m055_singapore_grand_hotel",
        "nameKo": "싱가포르 화이트 그랜드 식민지 호텔",
        "nameEn": "Singapore White Grand Colonial Hotel",
        "category": "hotel",
        "style": "sea-colonial-singapore",
        "interior": "grand_hotel",
        "width": 14,
        "height": 11,
        "doorEvents": [
            {"x": 2, "y": 10, "w": 2, "h": 1},
            {"x": 6, "y": 10, "w": 2, "h": 1},
            {"x": 10, "y": 10, "w": 2, "h": 1},
        ],
        "tags": ["싱가포르", "래플즈", "화이트", "그랜드호텔", "식민지", "베란다", "singapore", "raffles", "colonial-hotel", "white"],
        "stamps": [
            # Raffles-inspired central terracotta-roofed pavilion (x=4..10) + twin garden-terrace veranda wings
            *sloped_roof("sea_roof_terra", 4, 0, 6, 3),
            *wall_rows("gl_wall_civic_white", 4, 3, 11, 6, ground_row=True),
            deck("sea_deck_garden", 0, 2, 4, 2),
            *wall_rows("gl_wall_civic_white", 0, 4, 11, 4, ground_row=True),
            deck("sea_deck_garden", 10, 2, 4, 2),
            *wall_rows("gl_wall_civic_white", 10, 4, 11, 4, ground_row=True),
            # Palm balustrade planters grounded on garden terrace decks
            p("m055_prop_balustrade_palm_2x1", 1, 2),
            p("m055_prop_balustrade_palm_2x1", 11, 2),
            # Multi-tier louvered colonial hotel veranda bays
            p("m055_win_colonial_veranda_2x1", 6, 4),
            p("m055_win_colonial_veranda_2x1", 1, 5),
            p("m055_win_colonial_veranda_2x1", 11, 5),
            p("m055_win_colonial_veranda_2x1", 6, 6),
            p("m055_win_colonial_veranda_2x1", 1, 7),
            p("m055_win_colonial_veranda_2x1", 11, 7),
            p("m055_sign_colonial_plaque_2x1", 6, 8),
            # Triple ceremonial colonial arched entrances
            p("sea_door_fivefoot_2x1", 2, 10),
            p("m055_door_colonial_arcade_2x1", 6, 10),
            p("sea_door_fivefoot_2x1", 10, 10),
        ],
    })

    # 3. Manila Intramuros arched arcade house (9x8)
    buildings.append({
        "id": "m055_manila_intramuros_arcade",
        "nameKo": "마닐라 인트라무로스 아치 아케이드 주택",
        "nameEn": "Manila Intramuros Arched Arcade House",
        "category": "residential",
        "style": "sea-colonial-manila",
        "interior": "house",
        "width": 9,
        "height": 8,
        "doorEvents": [{"x": 3, "y": 7, "w": 2, "h": 1}],
        "tags": ["마닐라", "인트라무로스", "아치", "아케이드", "스페인식민지", "주택", "manila", "intramuros", "arcade", "bahay-na-bato"],
        "stamps": [
            *sloped_roof("sea_roof_terra", 0, 0, 9, 3),
            *wall_rows("gl_wall_sandstone", 0, 3, 6, 9, ground_row=False),
            *wall_rows("sea_wall_conc", 0, 6, 8, 9, ground_row=True),
            # Upper Bahay-na-Bato overhanging louvered bays
            p("m055_win_colonial_veranda_2x1", 1, 4),
            p("sea_win_louver", 4, 4),
            p("m055_win_colonial_veranda_2x1", 6, 4),
            # Ground-floor limestone arcade portico
            p("sea_win_arched", 1, 7),
            p("m055_door_colonial_arcade_2x1", 3, 7),
            p("sea_win_arched", 6, 7),
            p("sea_win_arched", 7, 7),
        ],
    })

    # 4. Colonial opera house & theater (12x11)
    buildings.append({
        "id": "m055_colonial_opera_house",
        "nameKo": "식민지 오페라하우스·대극장",
        "nameEn": "Colonial Opera House & Theater",
        "category": "cultural",
        "style": "sea-colonial-saigon",
        "interior": "theater",
        "width": 12,
        "height": 11,
        "doorEvents": [
            {"x": 3, "y": 10, "w": 2, "h": 1},
            {"x": 7, "y": 10, "w": 2, "h": 1},
        ],
        "tags": ["오페라하우스", "극장", "공연장", "사이공", "하노이", "식민지", "opera-house", "theater", "colonial", "cultural"],
        "stamps": [
            # Grand symmetric neoclassical theater hall (x=2..10, y=0..11) + teal-roofed corner loggia wings (x=0..2, x=10..12)
            deck("gl_deck_conc", 2, 0, 8, 3),
            *wall_rows("sea_wall_pink", 2, 3, 8, 8, ground_row=False),
            *wall_rows("gl_wall_civic_white", 2, 8, 11, 8, ground_row=True),
            *sloped_roof("gl_roof_teal", 0, 2, 2, 2),
            *wall_rows("sea_wall_pink", 0, 4, 8, 2, ground_row=False),
            *wall_rows("gl_wall_civic_white", 0, 8, 11, 2, ground_row=True),
            *sloped_roof("gl_roof_teal", 10, 2, 2, 2),
            *wall_rows("sea_wall_pink", 10, 4, 8, 2, ground_row=False),
            *wall_rows("gl_wall_civic_white", 10, 8, 11, 2, ground_row=True),
            # Monumental neoclassical dome flanked symmetrically by palm terrace balustrades
            p("m055_prop_balustrade_palm_2x1", 2, 1),
            p("gl_prop_dome_2x2", 5, 0),
            p("m055_prop_balustrade_palm_2x1", 8, 1),
            # Theatrical arched foyer loggia
            *[p("gl_win_arched", x, 4) for x in (3, 5, 6, 8)],
            p("m055_win_colonial_veranda_2x1", 3, 6),
            p("m055_win_colonial_veranda_2x1", 7, 6),
            p("m055_sign_colonial_plaque_2x1", 5, 8),
            p("gl_awning_red_2x1", 3, 9),
            p("gl_awning_red_2x1", 7, 9),
            # Twin ceremonial opera portals
            p("sea_win_arched", 1, 10),
            p("m055_door_colonial_arcade_2x1", 3, 10),
            p("gl_win_arched", 5, 10),
            p("gl_win_arched", 6, 10),
            p("m055_door_colonial_arcade_2x1", 7, 10),
            p("sea_win_arched", 10, 10),
        ],
    })

    # 5. Tropical fine-arts museum (12x10)
    buildings.append({
        "id": "m055_tropical_fine_arts_museum",
        "nameKo": "열대 식민지 시립미술관",
        "nameEn": "Tropical Fine-Arts Museum",
        "category": "cultural",
        "style": "sea-colonial-saigon",
        "interior": "museum",
        "width": 12,
        "height": 10,
        "doorEvents": [{"x": 5, "y": 9, "w": 2, "h": 1}],
        "tags": ["미술관", "갤러리", "사이공", "황토", "식민지", "문화", "museum", "fine-arts", "gallery", "colonial"],
        "stamps": [
            # Tall central museum cupola block (x=4..8, y=0..10) + symmetrical terracotta-roofed gallery wings
            deck("sea_deck_conc", 4, 0, 4, 3),
            *wall_rows("sea_wall_yellow", 4, 3, 10, 4, ground_row=True),
            *sloped_roof("sea_roof_terra", 0, 1, 4, 3),
            *wall_rows("sea_wall_yellow", 0, 4, 10, 4, ground_row=True),
            *sloped_roof("sea_roof_terra", 8, 1, 4, 3),
            *wall_rows("sea_wall_yellow", 8, 4, 10, 4, ground_row=True),
            # Grounded museum cupola at center
            p("m055_prop_colonial_cupola_2x2", 5, 0),
            # Symmetrical colonial art-gallery windows
            p("m055_win_colonial_veranda_2x1", 5, 4),
            p("sea_win_arched", 1, 5),
            p("sea_win_arched", 2, 5),
            p("sea_win_arched", 9, 5),
            p("sea_win_arched", 10, 5),
            p("m055_win_colonial_veranda_2x1", 1, 7),
            p("m055_win_colonial_veranda_2x1", 5, 6),
            p("m055_win_colonial_veranda_2x1", 9, 7),
            p("m055_sign_colonial_plaque_2x1", 5, 8),
            # Ground entrance & gallery arches
            p("sea_win_arched", 1, 9),
            p("sea_win_arched", 3, 9),
            p("gl_door_civic_2x1", 5, 9),
            p("sea_win_arched", 8, 9),
            p("sea_win_arched", 10, 9),
        ],
    })

    # 6. Heritage colonial bank building (11x10)
    buildings.append({
        "id": "m055_heritage_colonial_bank",
        "nameKo": "헤리티지 식민지 석조 은행",
        "nameEn": "Heritage Colonial Bank Building",
        "category": "commercial",
        "style": "sea-colonial-yangon",
        "interior": "bank",
        "width": 11,
        "height": 10,
        "doorEvents": [{"x": 5, "y": 9, "w": 2, "h": 1}],
        "tags": ["은행", "금융", "헤리티지", "양곤", "싱가포르", "식민지", "석조", "bank", "heritage", "colonial", "sandstone"],
        "stamps": [
            # Asymmetric corner domed rotunda tower (x=0..4, y=0..10) + banking hall wing (x=4..11, y=1..10)
            deck("gl_deck_conc", 0, 0, 4, 3),
            *wall_rows("gl_wall_sandstone", 0, 3, 7, 4, ground_row=False),
            *wall_rows("gl_wall_civic_white", 0, 7, 10, 4, ground_row=True),
            deck("gl_deck_conc", 4, 1, 7, 2),
            *wall_rows("gl_wall_sandstone", 4, 3, 7, 7, ground_row=False),
            *wall_rows("gl_wall_civic_white", 4, 7, 10, 7, ground_row=True),
            # Classical bank corner dome + rooftop palm balustrades
            p("gl_prop_dome_2x2", 1, 0),
            p("m055_prop_balustrade_palm_2x1", 5, 1),
            p("m055_prop_balustrade_palm_2x1", 8, 1),
            # Arched banking hall facade
            p("gl_win_arched", 1, 4),
            p("gl_win_arched", 2, 4),
            *[p("gl_win_arched", x, 4) for x in (5, 7, 9)],
            p("m055_win_colonial_veranda_2x1", 1, 6),
            p("m055_win_colonial_veranda_2x1", 5, 6),
            p("m055_win_colonial_veranda_2x1", 8, 6),
            p("gl_sign_civic_2x1", 5, 8),
            # Ground-floor rusticated arcade & main bronze bank portal
            p("sea_win_shop_2x1", 1, 9),
            p("gl_door_civic_2x1", 5, 9),
            p("sea_win_shop_2x1", 8, 9),
        ],
    })

    # 7. Louvered governor's residence (14x10)
    buildings.append({
        "id": "m055_governors_residence",
        "nameKo": "루버 베란다 총독 관저",
        "nameEn": "Louvered Governor's Residence",
        "category": "civic",
        "style": "sea-colonial-singapore",
        "interior": "mansion",
        "width": 14,
        "height": 10,
        "doorEvents": [{"x": 6, "y": 9, "w": 2, "h": 1}],
        "tags": ["총독관저", "관저", "대저택", "루버", "베란다", "티크", "식민지", "governor", "residence", "mansion", "veranda"],
        "stamps": [
            # Central noble whitewashed mansion (x=3..11, y=0..10) + twin teak-louvered tropical veranda wings (x=0..3, x=11..14)
            *sloped_roof("sea_roof_terra", 3, 0, 8, 3),
            *wall_rows("gl_wall_civic_white", 3, 3, 10, 8, ground_row=True),
            deck("sea_deck_garden", 0, 2, 3, 2),
            *wall_rows("sea_wall_teak", 0, 4, 7, 3, ground_row=False),
            *wall_rows("gl_wall_civic_white", 0, 7, 10, 3, ground_row=True),
            deck("sea_deck_garden", 11, 2, 3, 2),
            *wall_rows("sea_wall_teak", 11, 4, 7, 3, ground_row=False),
            *wall_rows("gl_wall_civic_white", 11, 7, 10, 3, ground_row=True),
            # Potted tropical palms grounded on side garden terraces
            p("sea_prop_palm_planter_1x1", 1, 2),
            p("sea_prop_palm_planter_1x1", 12, 2),
            # Deep louvered tropical governor's balconies
            p("m055_win_colonial_veranda_2x1", 4, 4),
            p("m055_win_colonial_veranda_2x1", 8, 4),
            p("sea_win_louver", 1, 5),
            p("sea_win_louver", 12, 5),
            p("m055_win_colonial_veranda_2x1", 4, 6),
            p("m055_win_colonial_veranda_2x1", 8, 6),
            p("sea_win_balc", 1, 7),
            p("sea_win_balc", 12, 7),
            p("m055_sign_colonial_plaque_2x1", 6, 8),
            # Ground-floor ceremonial colonnade & arched mansion door
            p("sea_win_arched", 1, 9),
            p("sea_win_arched", 4, 9),
            p("m055_door_colonial_arcade_2x1", 6, 9),
            p("sea_win_arched", 9, 9),
            p("sea_win_arched", 12, 9),
        ],
    })

    # 8. French-Indochina corner brasserie (8x7)
    buildings.append({
        "id": "m055_indochina_corner_brasserie",
        "nameKo": "프랑스 인도차이나 코너 브라세리",
        "nameEn": "French-Indochina Corner Brasserie",
        "category": "cafe",
        "style": "sea-colonial-saigon",
        "interior": "cafe",
        "width": 8,
        "height": 7,
        "doorEvents": [{"x": 2, "y": 6, "w": 2, "h": 1}],
        "tags": ["브라세리", "카페", "인도차이나", "프랑스식", "사이공", "코너", "brasserie", "cafe", "indochina", "bistro"],
        "stamps": [
            # Left classic Saigon yellow stucco corner (x=0..5) + right coral-pink rooftop garden terrace (x=5..8)
            *sloped_roof("sea_roof_terra", 0, 0, 5, 2),
            *wall_rows("sea_wall_yellow", 0, 2, 7, 5, ground_row=True),
            deck("sea_deck_garden", 5, 1, 3, 2),
            *wall_rows("sea_wall_pink", 5, 3, 7, 3, ground_row=True),
            # Rooftop palm balustrade on terrace deck
            p("m055_prop_balustrade_palm_2x1", 5, 1),
            # Upper Parisian-Indochina shuttered windows & brasserie fascia
            p("m055_win_colonial_veranda_2x1", 1, 3),
            p("sea_win_louver", 3, 3),
            p("sea_win_balc", 6, 4),
            p("m055_sign_colonial_plaque_2x1", 1, 4),
            p("sea_awning_striped_2x1", 2, 5),
            p("gl_awning_red_2x1", 5, 5),
            # Ground-floor brasserie portal & sidewalk vitrine
            p("sea_win_casement_lit", 1, 6),
            p("m055_door_colonial_arcade_2x1", 2, 6),
            p("sea_win_shop_2x1", 5, 6),
        ],
    })

    # 9. Colonial municipal library (10x9)
    buildings.append({
        "id": "m055_colonial_municipal_library",
        "nameKo": "식민지 시립도서관",
        "nameEn": "Colonial Municipal Library",
        "category": "civic",
        "style": "sea-colonial-saigon",
        "interior": "library",
        "width": 10,
        "height": 9,
        "doorEvents": [{"x": 4, "y": 8, "w": 2, "h": 1}],
        "tags": ["도서관", "시립도서관", "식민지", "열람실", "청록지붕", "library", "municipal", "colonial", "civic"],
        "stamps": [
            *sloped_roof("gl_roof_teal", 0, 0, 10, 3),
            *wall_rows("sea_wall_yellow", 0, 3, 6, 10, ground_row=False),
            *wall_rows("gl_wall_sandstone", 0, 6, 9, 10, ground_row=True),
            # Tall arched reading-room windows
            *[p("gl_win_arched", x, 4) for x in (1, 3, 6, 8)],
            p("m055_win_colonial_veranda_2x1", 4, 4),
            p("m055_win_colonial_veranda_2x1", 1, 6),
            p("m055_win_colonial_veranda_2x1", 7, 6),
            p("gl_sign_civic_2x1", 4, 7),
            # Ground-floor teak library entrance & study windows
            p("sea_win_casement_lit", 1, 8),
            p("sea_win_casement_lit", 2, 8),
            p("sea_door_teak_2x1", 4, 8),
            p("sea_win_casement_lit", 7, 8),
            p("sea_win_casement_lit", 8, 8),
        ],
    })

    # 10. Railway heritage station house (14x9)
    buildings.append({
        "id": "m055_heritage_railway_station",
        "nameKo": "식민지 헤리티지 철도역사",
        "nameEn": "Railway Heritage Station House",
        "category": "transit",
        "style": "sea-colonial-yangon",
        "interior": "station",
        "width": 14,
        "height": 9,
        "doorEvents": [
            {"x": 2, "y": 8, "w": 2, "h": 1},
            {"x": 6, "y": 8, "w": 2, "h": 1},
            {"x": 10, "y": 8, "w": 2, "h": 1},
        ],
        "tags": ["철도역", "기차역", "역사", "헤리티지", "식민지", "교통", "railway", "station", "heritage", "transit"],
        "stamps": [
            # Grand central clock pavilion (x=5..9, y=0..9) + sweeping terracotta concourse wings (x=0..5, x=9..14, y=2..9)
            deck("sea_deck_conc", 5, 0, 4, 3),
            *wall_rows("gl_wall_civic_white", 5, 3, 9, 4, ground_row=True),
            *sloped_roof("sea_roof_terra", 0, 2, 5, 2),
            *wall_rows("sea_wall_yellow", 0, 4, 7, 5, ground_row=False),
            *wall_rows("gl_wall_civic_white", 0, 7, 9, 5, ground_row=True),
            *sloped_roof("sea_roof_terra", 9, 2, 5, 2),
            *wall_rows("sea_wall_yellow", 9, 4, 7, 5, ground_row=False),
            *wall_rows("gl_wall_civic_white", 9, 7, 9, 5, ground_row=True),
            # Iconic railway station clock cupola grounded at center
            p("m055_prop_colonial_cupola_2x2", 6, 0),
            # Station clerestory & concourse arches
            p("m055_win_colonial_veranda_2x1", 6, 4),
            p("sea_win_arched", 1, 5),
            p("sea_win_arched", 3, 5),
            p("sea_win_arched", 10, 5),
            p("sea_win_arched", 12, 5),
            p("m055_sign_colonial_plaque_2x1", 6, 6),
            p("gl_awning_teal_2x1", 2, 7),
            p("gl_awning_teal_2x1", 10, 7),
            # Triple passenger station portals
            p("m055_door_colonial_arcade_2x1", 2, 8),
            p("gl_door_terminal_2x1", 6, 8),
            p("m055_door_colonial_arcade_2x1", 10, 8),
        ],
    })

    # 11. Colonial courthouse with veranda (12x10)
    buildings.append({
        "id": "m055_colonial_courthouse_veranda",
        "nameKo": "양곤·싱가포르식 베란다 법원",
        "nameEn": "Colonial Courthouse with Veranda",
        "category": "civic",
        "style": "sea-colonial-yangon",
        "interior": "courthouse",
        "width": 12,
        "height": 10,
        "doorEvents": [{"x": 5, "y": 9, "w": 2, "h": 1}],
        "tags": ["법원", "재판소", "양곤", "식민지", "적벽돌", "베란다", "courthouse", "court", "yangon", "colonial"],
        "stamps": [
            # Central domed court rotunda (x=2..10, y=0..10) + red-roofed corner veranda turrets (x=0..2, x=10..12, y=2..10)
            deck("gl_deck_conc", 2, 0, 8, 3),
            *wall_rows("sea_wall_pink", 2, 3, 7, 8, ground_row=False),
            *wall_rows("gl_wall_civic_white", 2, 7, 10, 8, ground_row=True),
            *sloped_roof("sea_roof_tin_red", 0, 2, 2, 2),
            *wall_rows("sea_wall_pink", 0, 4, 7, 2, ground_row=False),
            *wall_rows("gl_wall_civic_white", 0, 7, 10, 2, ground_row=True),
            *sloped_roof("sea_roof_tin_red", 10, 2, 2, 2),
            *wall_rows("sea_wall_pink", 10, 4, 7, 2, ground_row=False),
            *wall_rows("gl_wall_civic_white", 10, 7, 10, 2, ground_row=True),
            # Judicial neoclassical dome flanked by white balustrade palms
            p("m055_prop_balustrade_palm_2x1", 2, 1),
            p("gl_prop_dome_2x2", 5, 0),
            p("m055_prop_balustrade_palm_2x1", 8, 1),
            # Shaded upper courthouse verandas
            p("m055_win_colonial_veranda_2x1", 3, 4),
            p("gl_win_arched", 5, 4),
            p("gl_win_arched", 6, 4),
            p("m055_win_colonial_veranda_2x1", 7, 4),
            p("sea_win_louver", 1, 5),
            p("sea_win_louver", 10, 5),
            p("m055_win_colonial_veranda_2x1", 3, 6),
            p("m055_win_colonial_veranda_2x1", 7, 6),
            p("gl_sign_civic_2x1", 5, 8),
            # Ground-floor white arched veranda & civic courthouse portal
            p("sea_win_arched", 1, 9),
            p("sea_win_arched", 3, 9),
            p("gl_door_civic_2x1", 5, 9),
            p("sea_win_arched", 8, 9),
            p("sea_win_arched", 10, 9),
        ],
    })

    # 12. Botanical garden conservatory (10x9)
    buildings.append({
        "id": "m055_botanical_conservatory",
        "nameKo": "식민지 보태니컬 가든 온실",
        "nameEn": "Botanical Garden Conservatory",
        "category": "cultural",
        "style": "sea-colonial-singapore",
        "interior": "conservatory",
        "width": 10,
        "height": 9,
        "doorEvents": [{"x": 4, "y": 8, "w": 2, "h": 1}],
        "tags": ["식물원", "보태니컬가든", "온실", "유리돔", "싱가포르", "열대", "botanical", "conservatory", "greenhouse", "glasshouse"],
        "stamps": [
            # Central tall Victorian glasshouse dome block (x=3..7, y=0..9) + symmetrical glazed orchid wings (x=0..3, x=7..10, y=2..9)
            deck("sea_deck_garden", 3, 0, 4, 3),
            *wall_rows("gl_wall_civic_white", 3, 3, 9, 4, ground_row=True),
            deck("sea_deck_conc", 0, 2, 3, 2),
            *wall_rows("sea_wall_teal", 0, 4, 9, 3, ground_row=True),
            deck("sea_deck_conc", 7, 2, 3, 2),
            *wall_rows("sea_wall_teal", 7, 4, 9, 3, ground_row=True),
            # Bespoke Victorian glass conservatory dome + mirror-symmetric wing skylights
            p("m055_prop_glass_conservatory_2x2", 4, 0),
            p("gl_prop_skylight_2x1", 1, 2),
            p("gl_prop_skylight_2x1", 7, 2),
            # Tall glazed botanical arches & tropical palms
            p("gl_win_arched", 4, 4),
            p("gl_win_arched", 5, 4),
            p("sea_win_arched", 1, 5),
            p("sea_win_arched", 8, 5),
            p("m055_win_colonial_veranda_2x1", 4, 6),
            p("sea_win_breeze", 1, 7),
            p("sea_win_breeze", 8, 7),
            # Ground conservatory glass entrance & potted tropical palms
            p("sea_prop_palm_planter_1x1", 1, 8),
            p("sea_door_glass_2x1", 4, 8),
            p("sea_prop_palm_planter_1x1", 8, 8),
        ],
    })

    # 13. Colonial customs house (11x10)
    buildings.append({
        "id": "m055_colonial_customs_house",
        "nameKo": "항구 식민지 세관청사",
        "nameEn": "Colonial Customs House",
        "category": "civic",
        "style": "sea-colonial-saigon",
        "interior": "customs_house",
        "width": 11,
        "height": 10,
        "doorEvents": [
            {"x": 2, "y": 9, "w": 2, "h": 1},
            {"x": 7, "y": 9, "w": 2, "h": 1},
        ],
        "tags": ["세관", "항구", "청사", "식민지", "무역", "사이공", "페낭", "customs", "port", "colonial", "trade"],
        "stamps": [
            # Sturdy riverfront port customs block with asymmetric watch cupola
            deck("gl_deck_sand", 0, 0, 11, 3),
            *wall_rows("sea_wall_yellow", 0, 3, 7, 11, ground_row=False),
            *wall_rows("gl_wall_sandstone", 0, 7, 10, 11, ground_row=True),
            # Maritime clock cupola + rooftop palm terrace
            p("m055_prop_colonial_cupola_2x2", 2, 0),
            p("m055_prop_balustrade_palm_2x1", 6, 1),
            p("sea_prop_water_tank", 9, 1),
            # Customs inspection hall windows & breeze vents
            *[p("sea_win_louver", x, 4) for x in (1, 3, 5, 7, 9)],
            p("m055_win_colonial_veranda_2x1", 2, 6),
            p("sea_win_breeze", 5, 6),
            p("m055_win_colonial_veranda_2x1", 7, 6),
            p("gl_sign_civic_2x1", 2, 8),
            p("gl_awning_blue_2x1", 7, 8),
            # Public customs portal + bonded cargo bay gate
            p("m055_door_colonial_arcade_2x1", 2, 9),
            p("sea_win_arched", 5, 9),
            p("gl_door_loading_2x1", 7, 9),
        ],
    })

    # 14. Grand riverside colonial club (12x9)
    buildings.append({
        "id": "m055_riverside_colonial_club",
        "nameKo": "리버사이드 그랜드 식민지 클럽",
        "nameEn": "Grand Riverside Colonial Club",
        "category": "cultural",
        "style": "sea-colonial-singapore",
        "interior": "club",
        "width": 12,
        "height": 9,
        "doorEvents": [
            {"x": 2, "y": 8, "w": 2, "h": 1},
            {"x": 8, "y": 8, "w": 2, "h": 1},
        ],
        "tags": ["클럽", "사교클럽", "리버사이드", "티크", "베란다", "식민지", "club", "riverside", "pavilion", "colonial"],
        "stamps": [
            # Wide breezy terracotta pavilion with upper dark-teak gallery & lower white loggia
            *sloped_roof("sea_roof_terra", 0, 0, 12, 3),
            *wall_rows("sea_wall_teak", 0, 3, 6, 12, ground_row=False),
            *wall_rows("gl_wall_civic_white", 0, 6, 9, 12, ground_row=True),
            # Continuous upper veranda bays overlooking the river
            p("m055_win_colonial_veranda_2x1", 1, 4),
            p("m055_win_colonial_veranda_2x1", 5, 4),
            p("m055_win_colonial_veranda_2x1", 9, 4),
            # Lounge plaque & striped club terrace awnings
            p("m055_sign_colonial_plaque_2x1", 5, 6),
            p("sea_awning_striped_2x1", 2, 7),
            p("sea_awning_striped_2x1", 8, 7),
            # Twin riverside lounge arcades
            p("sea_door_fivefoot_2x1", 2, 8),
            p("sea_win_shop_2x1", 5, 8),
            p("m055_door_colonial_arcade_2x1", 8, 8),
        ],
    })

    # 15. Heritage bookstore & print house (7x8)
    buildings.append({
        "id": "m055_heritage_bookstore_print",
        "nameKo": "식민지 헤리티지 서점·인쇄소",
        "nameEn": "Heritage Bookstore & Print House",
        "category": "commercial",
        "style": "sea-colonial-manila",
        "interior": "bookstore",
        "width": 7,
        "height": 8,
        "doorEvents": [{"x": 1, "y": 7, "w": 2, "h": 1}],
        "tags": ["서점", "인쇄소", "책방", "헤리티지", "식민지", "청록벽", "bookstore", "print-house", "shophouse", "colonial"],
        "stamps": [
            *sloped_roof("sea_roof_tin_blue", 0, 0, 7, 2),
            *wall_rows("sea_wall_teal", 0, 2, 8, 7, ground_row=True),
            p("m055_win_colonial_veranda_2x1", 1, 3),
            p("sea_win_louver", 4, 3),
            p("sea_win_louver", 5, 3),
            p("m055_sign_colonial_plaque_2x1", 2, 5),
            p("sea_awning_tarp_blue_2x1", 4, 6),
            p("sea_door_teak_2x1", 1, 7),
            p("sea_win_shop_2x1", 4, 7),
        ],
    })

    # 16. Colonial telegraph office (8x9)
    buildings.append({
        "id": "m055_colonial_telegraph_office",
        "nameKo": "식민지 전신국·전보사무소",
        "nameEn": "Colonial Telegraph Office",
        "category": "civic",
        "style": "sea-colonial-yangon",
        "interior": "office",
        "width": 8,
        "height": 9,
        "doorEvents": [{"x": 3, "y": 8, "w": 2, "h": 1}],
        "tags": ["전신국", "전보", "통신국", "식민지", "양곤", "싱가포르", "telegraph", "office", "communications", "colonial"],
        "stamps": [
            deck("gl_deck_conc", 0, 0, 8, 3),
            *wall_rows("sea_wall_yellow", 0, 3, 7, 8, ground_row=False),
            *wall_rows("gl_wall_sandstone", 0, 7, 9, 8, ground_row=True),
            # Roof cupola + heritage telegraph antenna mast grounded solidly
            p("m055_prop_colonial_cupola_2x2", 3, 0),
            p("gl_prop_antenna", 1, 1),
            p("gl_prop_antenna", 6, 1),
            # Arched telegraph hall & louvered shutter bays
            p("gl_win_arched", 1, 4),
            p("m055_win_colonial_veranda_2x1", 3, 4),
            p("gl_win_arched", 6, 4),
            p("sea_win_louver", 1, 6),
            p("sea_win_louver", 6, 6),
            p("gl_sign_civic_2x1", 3, 7),
            # Ground portal
            p("sea_win_arched", 1, 8),
            p("m055_door_colonial_arcade_2x1", 3, 8),
            p("sea_win_arched", 6, 8),
        ],
    })

    # 17. Louvered twin-wing academy (12x10)
    buildings.append({
        "id": "m055_louvered_twin_wing_academy",
        "nameKo": "루버 쌍익 식민지 아카데미",
        "nameEn": "Louvered Twin-Wing Academy",
        "category": "education",
        "style": "sea-colonial-saigon",
        "interior": "school",
        "width": 12,
        "height": 10,
        "doorEvents": [
            {"x": 5, "y": 9, "w": 2, "h": 1},
        ],
        "tags": ["아카데미", "학교", "리세", "쌍익", "루버", "식민지", "교육", "academy", "lycee", "school", "twin-wing"],
        "stamps": [
            # Taller twin terracotta-roofed classroom wings (x=0..4, x=8..12, y=0..10) + recessed symmetric central arcade (x=4..8, y=2..10)
            *sloped_roof("sea_roof_terra", 0, 0, 4, 3),
            *wall_rows("sea_wall_yellow", 0, 3, 10, 4, ground_row=True),
            *sloped_roof("sea_roof_terra", 8, 0, 4, 3),
            *wall_rows("sea_wall_yellow", 8, 3, 10, 4, ground_row=True),
            deck("sea_deck_garden", 4, 2, 4, 2),
            *wall_rows("gl_wall_civic_white", 4, 4, 10, 4, ground_row=True),
            # Central terrace palm balustrade grounded dead-center on garden deck
            p("m055_prop_balustrade_palm_2x1", 5, 2),
            # Classroom louvered verandas across twin wings & central courtyard gallery
            p("m055_win_colonial_veranda_2x1", 1, 4),
            p("m055_win_colonial_veranda_2x1", 9, 4),
            p("sea_win_arched", 5, 5),
            p("sea_win_arched", 6, 5),
            p("m055_win_colonial_veranda_2x1", 1, 6),
            p("m055_win_colonial_veranda_2x1", 9, 6),
            p("m055_win_colonial_veranda_2x1", 5, 7),
            p("m055_sign_colonial_plaque_2x1", 5, 8),
            # Ground-floor courtyard portico & wing study windows
            p("sea_win_louver", 1, 9),
            p("sea_win_louver", 2, 9),
            p("m055_door_colonial_arcade_2x1", 5, 9),
            p("sea_win_louver", 9, 9),
            p("sea_win_louver", 10, 9),
        ],
    })

    # 18. Historic corner apothecary (6x6)
    buildings.append({
        "id": "m055_historic_corner_apothecary",
        "nameKo": "식민지 역사 코너 약국",
        "nameEn": "Historic Corner Apothecary",
        "category": "medical",
        "style": "sea-colonial-saigon",
        "interior": "pharmacy",
        "width": 6,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
        "tags": ["약국", "약방", "코너", "식민지", "페낭", "사이공", "apothecary", "pharmacy", "corner", "colonial"],
        "stamps": [
            *sloped_roof("sea_roof_terra", 0, 0, 6, 2),
            *wall_rows("sea_wall_pink", 0, 2, 6, 6, ground_row=True),
            p("m055_win_colonial_veranda_2x1", 2, 3),
            p("gl_sign_hospital_1x1", 1, 4),
            p("gl_awning_teal_2x1", 3, 4),
            p("sea_door_fivefoot_2x1", 1, 5),
            p("sea_win_casement_lit", 4, 5),
        ],
    })

    # 19. Grand colonial town hall (14x11)
    buildings.append({
        "id": "m055_grand_colonial_town_hall",
        "nameKo": "그랜드 식민지 시청사",
        "nameEn": "Grand Colonial Town Hall",
        "category": "civic",
        "style": "sea-colonial-saigon",
        "interior": "town_hall",
        "width": 14,
        "height": 11,
        "doorEvents": [
            {"x": 2, "y": 10, "w": 2, "h": 1},
            {"x": 6, "y": 10, "w": 2, "h": 1},
            {"x": 10, "y": 10, "w": 2, "h": 1},
        ],
        "tags": ["시청", "시청사", "인민위원회", "사이공", "식민지", "시계탑", "town-hall", "city-hall", "hotel-de-ville", "colonial"],
        "stamps": [
            # Saigon Hotel de Ville silhouette: tall central clocktower (x=5..9, y=0..11) + teal-roofed civic wings (x=0..5, x=9..14, y=2..11)
            deck("sea_deck_conc", 5, 0, 4, 3),
            *wall_rows("sea_wall_yellow", 5, 3, 8, 4, ground_row=False),
            *wall_rows("gl_wall_civic_white", 5, 8, 11, 4, ground_row=True),
            *sloped_roof("gl_roof_teal", 0, 2, 5, 2),
            *wall_rows("sea_wall_yellow", 0, 4, 8, 5, ground_row=False),
            *wall_rows("gl_wall_civic_white", 0, 8, 11, 5, ground_row=True),
            *sloped_roof("gl_roof_teal", 9, 2, 5, 2),
            *wall_rows("sea_wall_yellow", 9, 4, 8, 5, ground_row=False),
            *wall_rows("gl_wall_civic_white", 9, 8, 11, 5, ground_row=True),
            # Ornate central colonial clock cupola
            p("m055_prop_colonial_cupola_2x2", 6, 0),
            # Ceremonial Hotel-de-Ville balcony & arched facade
            p("m055_win_colonial_veranda_2x1", 6, 4),
            p("m055_win_colonial_veranda_2x1", 1, 5),
            p("sea_win_arched", 3, 5),
            p("sea_win_arched", 10, 5),
            p("m055_win_colonial_veranda_2x1", 11, 5),
            p("gl_win_arched", 6, 6),
            p("gl_win_arched", 7, 6),
            p("m055_win_colonial_veranda_2x1", 1, 7),
            p("m055_win_colonial_veranda_2x1", 11, 7),
            p("gl_sign_civic_2x1", 6, 8),
            # Triple ground-floor civic colonnade entrances
            p("m055_door_colonial_arcade_2x1", 2, 10),
            p("gl_door_civic_2x1", 6, 10),
            p("m055_door_colonial_arcade_2x1", 10, 10),
        ],
    })

    # 20. Flagship colonial palace-hotel (15x12)
    buildings.append({
        "id": "m055_flagship_colonial_palace_hotel",
        "nameKo": "플래그십 식민지 궁전 호텔",
        "nameEn": "Flagship Colonial Palace-Hotel",
        "category": "hotel",
        "style": "sea-colonial-singapore",
        "interior": "palace_hotel",
        "width": 15,
        "height": 12,
        "doorEvents": [
            {"x": 2, "y": 11, "w": 2, "h": 1},
            {"x": 6, "y": 11, "w": 2, "h": 1},
            {"x": 11, "y": 11, "w": 2, "h": 1},
        ],
        "tags": ["플래그십", "궁전호텔", "그랜드호텔", "식민지", "랜드마크", "싱가포르", "사이공", "palace-hotel", "flagship", "landmark", "colonial"],
        "stamps": [
            # Multi-tiered palatial flagship hotel:
            # Central royal clock pavilion (x=5..10, y=0..12) + twin botanical glass-conservatory terrace wings (x=0..5, x=10..15, y=2..12)
            deck("sea_deck_conc", 5, 0, 5, 3),
            *wall_rows("gl_wall_civic_white", 5, 3, 9, 5, ground_row=False),
            *wall_rows("gl_wall_sandstone", 5, 9, 12, 5, ground_row=True),
            deck("sea_deck_garden", 0, 2, 5, 3),
            *wall_rows("gl_wall_civic_white", 0, 5, 9, 5, ground_row=False),
            *wall_rows("gl_wall_sandstone", 0, 9, 12, 5, ground_row=True),
            deck("sea_deck_garden", 10, 2, 5, 3),
            *wall_rows("gl_wall_civic_white", 10, 5, 9, 5, ground_row=False),
            *wall_rows("gl_wall_sandstone", 10, 9, 12, 5, ground_row=True),
            # Crowned with central colonial clock cupola & twin flanking glass conservatories (all grounded on solid decks)
            p("sea_prop_palm_planter_1x1", 5, 1),
            p("m055_prop_colonial_cupola_2x2", 6, 0),
            p("sea_prop_palm_planter_1x1", 9, 1),
            p("m055_prop_glass_conservatory_2x2", 1, 2),
            p("m055_prop_glass_conservatory_2x2", 12, 2),
            # Grand suite louvered verandas & arched ballroom galleries
            p("m055_win_colonial_veranda_2x1", 6, 4),
            p("gl_win_arched", 8, 4),
            p("m055_win_colonial_veranda_2x1", 1, 6),
            p("sea_win_arched", 3, 6),
            p("m055_win_colonial_veranda_2x1", 6, 6),
            p("gl_win_arched", 8, 6),
            p("sea_win_arched", 11, 6),
            p("m055_win_colonial_veranda_2x1", 12, 6),
            p("m055_win_colonial_veranda_2x1", 1, 8),
            p("m055_win_colonial_veranda_2x1", 6, 8),
            p("m055_win_colonial_veranda_2x1", 12, 8),
            p("m055_sign_colonial_plaque_2x1", 6, 10),
            p("sea_awning_striped_2x1", 2, 10),
            p("sea_awning_striped_2x1", 11, 10),
            # Triple ceremonial palace-hotel entrances
            p("m055_door_colonial_arcade_2x1", 2, 11),
            p("gl_door_civic_2x1", 6, 11),
            p("m055_door_colonial_arcade_2x1", 11, 11),
        ],
    })

    return buildings


def main() -> None:
    saved_parts = build_bespoke_parts()
    print(f"[{PACK_ID}] Generated {len(saved_parts)} bespoke parts -> {PARTS_DIR.relative_to(REPO)}")
    buildings = build_specs()
    build_modern_pack(PACK_ID, PACK_CODE, REGION, PACK_TITLE, buildings)


if __name__ == "__main__":
    main()
