"""Pack m042 (`m042_eu_london_victorian`) — 20 Distinct London Victorian Brick Terraces, Pubs & Shops.

Region: `eu` (Europe / London) · Pack Code: `m042` · Global Modern 2,000 (`modern_city`).

Generates:
  1. 6 bespoke verified 16px modular parts (`m042_*`) in:
       tiledata/modern-city/global2000/packs/m042_eu_london_victorian/parts/
  2. 20 distinct London Victorian brick terraces, corner pubs, Georgian/Notting Hill/Kensington
     townhouses, Savile Row/Soho/Covent Garden shops, Thames loft & grand brick emporium
     compiled to true 2-layer RPG Maker tiles + contact sheet + manifest in:
       tiledata/modern-city/global2000/packs/m042_eu_london_victorian/

Strict guarantees:
  - Locked `fable-city.json` palette (pv=0, av=0, #000000=0px, pixelDiff=0)
  - >= 2 roof rows on every building and setback wing
  - Grounded props only on solid roof/wall cells, zero floating parts (8-conn gate)
  - Flush bottom-row `doorEvents`, zero opening overlaps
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

PACK_ID = "m042_eu_london_victorian"
PACK_CODE = "m042"
REGION = "eu"
PACK_TITLE = "유럽 런던 빅토리안·펍·테라스 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# 6 Bespoke London Victorian Modular Parts (`m042_*`)
# ---------------------------------------------------------------------------

def make_m042_sign_pub_2x1() -> Image.Image:
    """32x16 Classic London Victorian pub & heritage shop dark-green & gold-leaf fascia board."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    dw_out = rc("darkwood", 1)
    dw_mid = rc("darkwood", 3)
    g_out = rc("green", 0)
    g_lo = rc("green", 1)
    g_mid = rc("green", 2)
    r_lo = rc("red", 1)
    r_mid = rc("red", 2)
    y_lo = rc("yellow", 2)
    y_mid = rc("yellow", 3)
    y_hi = rc("yellow", 4)
    y_top = rc("yellow", 5)
    cr_hi = rc("cream", 6)

    # Molded mahogany & gilded Victorian pub fascia board
    _fill(im, 1, 2, 31, 14, dw_out)
    _fill(im, 2, 3, 30, 13, g_lo)
    _fill(im, 2, 3, 30, 4, y_hi)      # top gold-leaf cornice line
    _fill(im, 2, 12, 30, 13, y_mid)   # bottom gold-leaf bead
    _fill(im, 2, 4, 3, 12, y_mid)     # left gilded stile
    _fill(im, 29, 4, 30, 12, y_lo)    # right shaded gilded stile
    _fill(im, 3, 4, 29, 12, g_mid)

    # Left royal crimson & gold crown crest medallion (x=4..9, y=5..11)
    _fill(im, 4, 5, 9, 11, g_out)
    _fill(im, 5, 6, 8, 10, r_mid)
    _set(im, 5, 6, y_top)             # crown left point
    _set(im, 6, 5, y_top)             # crown center finial
    _set(im, 7, 6, y_top)             # crown right point
    _fill(im, 5, 7, 8, 8, y_hi)       # crown band
    _set(im, 6, 9, r_lo)

    # Serif gold-leaf / cream British pub & shop fascia lettering rhythm (x=11..27)
    for lx in (11, 14, 17, 20, 23, 26):
        _fill(im, lx, 6, lx + 2, 10, y_top if lx in (11, 20) else cr_hi)
        if lx in (11, 20):
            _set(im, lx + 1, 8, g_mid)
        elif lx in (14, 23):
            _set(im, lx + 1, 7, y_hi)
        else:
            _set(im, lx, 9, y_mid)

    # Grounded underside shadow & carved molding lip
    _fill(im, 2, 14, 30, 15, dw_mid)
    return im


def make_m042_win_bay_2x1() -> Image.Image:
    """32x16 Quintessential London Victorian protruding 3-bay white-mullioned sash bay window."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("stone", 0)
    st_lo = rc("stone", 2)
    st_mid = rc("stone", 4)
    cr_lo = rc("cream", 3)
    cr_mid = rc("cream", 5)
    cr_hi = rc("cream", 6)
    wh_hi = rc("white", 6)
    gl_dk = rc("glass", 1)
    gl_mid = rc("glass", 3)
    gl_hi = rc("glass", 5)
    y_hi = rc("yellow", 4)
    y_top = rc("yellow", 5)

    # Projecting classical stone entablature cornice hood (y=0..3)
    _fill(im, 1, 0, 31, 3, st_out)
    _fill(im, 2, 1, 30, 2, cr_hi)
    _fill(im, 2, 2, 30, 3, cr_lo)
    # Angled bay chamfer corners on cornice
    _set(im, 1, 0, TRANSPARENT)
    _set(im, 30, 0, TRANSPARENT)

    # Main 3-facet protruding limestone & timber bay surround (x=2..30, y=3..13)
    _fill(im, 2, 3, 30, 14, st_out)
    _fill(im, 3, 3, 29, 13, cr_mid)
    _fill(im, 3, 3, 5, 13, cr_hi)     # sunlit left bay cheek pilaster
    _fill(im, 27, 3, 29, 13, st_mid)  # shaded right bay cheek pilaster

    # Left angled sidelight sash (x=5..9, y=4..12)
    _fill(im, 5, 4, 9, 12, gl_mid)
    _fill(im, 5, 4, 9, 6, gl_dk)
    _fill(im, 5, 8, 9, 9, wh_hi)      # sash meeting rail
    _set(im, 6, 10, gl_hi)

    # Wide central Victorian sash bay with warm interior glow (x=11..21, y=4..12)
    _fill(im, 10, 3, 11, 13, cr_hi)   # left stone mullion pier
    _fill(im, 21, 3, 22, 13, st_mid)  # right stone mullion pier
    _fill(im, 11, 4, 21, 12, gl_mid)
    _fill(im, 11, 4, 21, 6, gl_dk)
    _fill(im, 12, 9, 20, 12, y_hi)    # warm parlor lamp glow in lower sash
    _fill(im, 13, 9, 19, 11, y_top)
    _fill(im, 15, 4, 17, 12, wh_hi)   # center vertical glazing bar
    _fill(im, 11, 8, 21, 9, wh_hi)    # horizontal sash meeting rail
    _set(im, 12, 7, gl_hi)
    _set(im, 18, 6, gl_hi)

    # Right angled sidelight sash (x=23..27, y=4..12)
    _fill(im, 23, 4, 27, 12, gl_mid)
    _fill(im, 23, 4, 27, 6, gl_dk)
    _fill(im, 23, 8, 27, 9, wh_hi)
    _set(im, 24, 10, gl_hi)

    # Corbelled stone apron sill & grounded cast shadow (y=13..15)
    _fill(im, 1, 13, 31, 14, cr_hi)
    _fill(im, 2, 14, 30, 15, st_mid)
    _fill(im, 3, 15, 29, 16, st_lo)
    return im


def make_m042_door_portico_2x1() -> Image.Image:
    """32x16 Iconic Kensington/Georgian white Doric portico with glossy green paneled door (flush y=15)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("stone", 0)
    st_lo = rc("stone", 2)
    st_mid = rc("stone", 4)
    wh_lo = rc("white", 3)
    wh_mid = rc("white", 5)
    wh_hi = rc("white", 6)
    g_out = rc("green", 0)
    g_lo = rc("green", 1)
    g_mid = rc("green", 2)
    g_hi = rc("green", 3)
    gl_dk = rc("glass", 1)
    gl_mid = rc("glass", 3)
    gl_hi = rc("glass", 5)
    y_mid = rc("yellow", 3)
    y_hi = rc("yellow", 5)

    # Classical white stucco portico entablature & cornice (y=0..3)
    _fill(im, 2, 0, 30, 3, st_out)
    _fill(im, 3, 1, 29, 2, wh_hi)
    _fill(im, 3, 2, 29, 3, wh_lo)

    # Flanking paired white Doric portico columns (x=3..7, x=25..29, y=3..14)
    for cx0, shade in ((3, wh_hi), (25, wh_mid)):
        _fill(im, cx0, 3, cx0 + 4, 14, st_out)
        _fill(im, cx0 + 1, 3, cx0 + 3, 14, shade)
        _fill(im, cx0 + 2, 4, cx0 + 3, 13, wh_lo)  # column fluting shadow
        _fill(im, cx0, 3, cx0 + 4, 4, wh_hi)       # Doric capital abacus
        _fill(im, cx0, 13, cx0 + 4, 14, wh_mid)    # column plinth base

    # Recessed Georgian doorway arch & semicircular spoked fanlight (x=8..24, y=3..14)
    _fill(im, 7, 3, 25, 14, st_out)
    _fill(im, 8, 3, 24, 14, wh_mid)
    _fill(im, 10, 3, 22, 6, gl_dk)
    _fill(im, 11, 4, 21, 6, gl_mid)
    # Fanlight radial muntins + bright glass highlight
    _fill(im, 15, 3, 17, 6, wh_hi)
    _set(im, 13, 4, wh_hi)
    _set(im, 18, 4, wh_hi)
    _set(im, 12, 5, gl_hi)
    _set(im, 19, 5, gl_hi)

    # Glossy British racing-green 6-panel Georgian front door (x=10..22, y=6..14)
    _fill(im, 9, 6, 23, 7, wh_hi)     # transom lintel bar
    _fill(im, 10, 7, 22, 14, g_out)
    _fill(im, 11, 7, 21, 14, g_mid)
    _fill(im, 15, 7, 17, 14, g_lo)    # center stile
    # Raised classical panels
    for px0 in (12, 17):
        _fill(im, px0, 8, px0 + 3, 10, g_hi)
        _fill(im, px0, 11, px0 + 3, 13, g_hi)
    # Gleaming brass knocker & letterbox slot
    _set(im, 15, 9, y_hi)
    _set(im, 16, 9, y_mid)
    _fill(im, 14, 11, 18, 12, y_hi)

    # Flush white limestone portico front steps at y=14..15
    _fill(im, 2, 14, 30, 15, wh_hi)
    _fill(im, 2, 15, 30, 16, st_mid)
    _set(im, 2, 15, st_lo)
    _set(im, 29, 15, st_lo)
    return im


def make_m042_awning_british_2x1() -> Image.Image:
    """32x16 Heritage British racing-green & cream striped Victorian shopfront awning with brass trim."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    g_out = rc("green", 0)
    g_lo = rc("green", 1)
    g_mid = rc("green", 2)
    g_hi = rc("green", 3)
    cr_lo = rc("cream", 3)
    cr_mid = rc("cream", 5)
    cr_hi = rc("cream", 6)
    y_mid = rc("yellow", 3)
    y_hi = rc("yellow", 4)
    sr_out = rc("steel", 0)

    # Top roller housing rail
    _fill(im, 1, 2, 31, 4, g_out)
    _fill(im, 2, 3, 30, 4, y_hi)

    # Sloped striped canopy (alternating 3px British racing green / 2px cream)
    for y in range(4, 11):
        for x in range(1, 31):
            phase = (x - 1) % 5
            if phase in (0, 1, 2):
                col = g_hi if y <= 5 else (g_lo if y >= 9 else g_mid)
            else:
                col = cr_hi if y <= 6 else (cr_lo if y >= 9 else cr_mid)
            _set(im, x, y, col)

    # Gilded brass front trim + scalloped valance + iron arms
    _fill(im, 1, 11, 31, 12, g_out)
    _fill(im, 2, 11, 30, 12, y_hi)
    for x in range(1, 31):
        flap = (x % 3) != 0
        _set(im, x, 12, g_mid if ((x // 3) % 2 == 0) else cr_mid)
        _set(im, x, 13, g_out if flap else y_mid)
        if flap:
            _set(im, x, 14, sr_out)
    _fill(im, 1, 11, 2, 15, sr_out)
    _fill(im, 30, 11, 31, 15, sr_out)
    return im


def make_m042_sign_marquee_2x1() -> Image.Image:
    """32x16 West End Victorian boutique theater / Soho illuminated bulb marquee canopy sign."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    r_out = rc("red", 0)
    r_lo = rc("red", 1)
    r_mid = rc("red", 3)
    r_hi = rc("red", 4)
    y_mid = rc("yellow", 3)
    y_hi = rc("yellow", 4)
    y_top = rc("yellow", 5)
    cr_hi = rc("cream", 6)
    wh_hi = rc("white", 6)
    ink_lo = rc("ink", 1)

    # Ornamental crimson & gilded top theatre cresting (y=0..2)
    _fill(im, 11, 0, 21, 2, r_out)
    _fill(im, 12, 1, 20, 2, y_hi)
    _fill(im, 14, 0, 18, 1, y_top)

    # Outer crimson marquee housing with warm incandescent perimeter bulbs (y=2..14)
    _fill(im, 1, 2, 31, 14, r_out)
    _fill(im, 2, 3, 30, 13, r_mid)
    # Glowing marquee bulbs along top & bottom rails
    for bx in range(3, 29, 3):
        _set(im, bx, 3, y_top)
        _set(im, bx, 12, y_top)
        _set(im, bx + 1, 3, r_hi)
        _set(im, bx + 1, 12, r_lo)

    # Backlit milk-glass marquee readerboard (x=3..29, y=5..11)
    _fill(im, 3, 5, 29, 11, cr_hi)
    _fill(im, 4, 6, 28, 10, wh_hi)
    # Crisp theatrical marquee headline lettering blocks
    for lx in (5, 9, 13, 17, 21, 25):
        _fill(im, lx, 6, lx + 2, 10, ink_lo)
        if lx in (5, 13, 21):
            _set(im, lx + 2, 7, r_mid)
        else:
            _set(im, lx + 1, 8, wh_hi)

    # Gilded underside lip & cast shadow
    _fill(im, 2, 14, 30, 15, y_mid)
    _fill(im, 3, 15, 29, 16, r_out)
    return im


def make_m042_prop_pub_lantern_1x1() -> Image.Image:
    """16x16 Wall-mounted wrought-iron London pub bracket sign & glowing brass coach lantern."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    ir_out = rc("asphalt", 0)
    sr_lo = rc("steel", 2)
    sr_mid = rc("steel", 4)
    g_lo = rc("green", 1)
    r_mid = rc("red", 3)
    y_lo = rc("yellow", 2)
    y_mid = rc("yellow", 3)
    y_hi = rc("yellow", 4)
    y_top = rc("yellow", 5)
    cr_hi = rc("cream", 6)

    # Grounded wrought-iron wall mounting plate & scrollwork bracket (x=1..14, y=2..14)
    _fill(im, 1, 2, 4, 14, ir_out)
    _fill(im, 2, 3, 3, 13, sr_mid)
    _fill(im, 3, 3, 14, 5, ir_out)    # top cantilevered iron arm
    _fill(im, 4, 3, 13, 4, sr_lo)
    _fill(im, 3, 6, 6, 8, ir_out)     # scroll diagonal brace

    # Hanging gilded Victorian pub signboard plaque (x=5..13, y=5..10)
    _fill(im, 6, 4, 7, 6, ir_out)     # left hanging ring
    _fill(im, 11, 4, 12, 6, ir_out)   # right hanging ring
    _fill(im, 5, 6, 14, 12, ir_out)
    _fill(im, 6, 7, 13, 11, y_mid)    # gold frame
    _fill(im, 7, 7, 12, 10, g_lo)     # dark-green plaque face
    _set(im, 8, 8, r_mid)             # miniature pub crest emblem
    _set(im, 9, 8, y_top)
    _set(im, 10, 8, y_hi)
    _set(im, 9, 9, cr_hi)

    # Warm glowing brass coach lantern suspended beneath lower bracket arm (x=3..8, y=10..15)
    _fill(im, 3, 11, 7, 13, ir_out)
    _fill(im, 4, 12, 7, 15, y_lo)
    _fill(im, 4, 12, 6, 14, y_top)
    _set(im, 5, 13, cr_hi)
    _fill(im, 4, 15, 7, 16, ir_out)
    return im


def build_bespoke_parts() -> list[Path]:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    builders = {
        "m042_sign_pub_2x1": make_m042_sign_pub_2x1,
        "m042_win_bay_2x1": make_m042_win_bay_2x1,
        "m042_door_portico_2x1": make_m042_door_portico_2x1,
        "m042_awning_british_2x1": make_m042_awning_british_2x1,
        "m042_sign_marquee_2x1": make_m042_sign_marquee_2x1,
        "m042_prop_pub_lantern_1x1": make_m042_prop_pub_lantern_1x1,
    }
    saved: list[Path] = []
    for pid, fn in builders.items():
        im = fn()
        saved.append(save_modern_part(im, PARTS_DIR / f"{pid}.png", check_dark0=True))
    return saved


# ---------------------------------------------------------------------------
# Macro Recipe Helpers
# ---------------------------------------------------------------------------

def deck(prefix: str, x: int, y: int, w: int, h: int) -> dict[str, Any]:
    assert h >= 2, f"Deck must have >= 2 roof rows (got h={h})"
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
        "center": [f"{prefix}_cA", f"{prefix}_cB"],
        "e_edge": f"{prefix}_e",
        "sw": f"{prefix}_sw",
        "s": f"{prefix}_s",
        "se": f"{prefix}_se",
    }


def sloped_roof(prefix: str, x: int, y: int, w: int, rows: int = 2) -> list[dict[str, Any]]:
    assert rows >= 2, f"Sloped roof must have >= 2 roof rows (got rows={rows})"
    ops: list[dict[str, Any]] = [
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
        ops.append({
            "macro": "wall_span",
            "x": x,
            "y": y + ry,
            "w": w,
            "left": f"{prefix}_slope_l",
            "mids": [f"{prefix}_slope_mA", f"{prefix}_slope_mB"],
            "right": f"{prefix}_slope_r",
        })
    ops.append({
        "macro": "wall_span",
        "x": x,
        "y": y + rows - 1,
        "w": w,
        "left": f"{prefix}_eave_l",
        "mids": [f"{prefix}_eave_m"],
        "right": f"{prefix}_eave_r",
    })
    return ops


def wall_row(prefix: str, x: int, y: int, w: int, *, gf: bool = False) -> dict[str, Any]:
    if gf:
        return {
            "macro": "wall_span",
            "x": x,
            "y": y,
            "w": w,
            "left": f"{prefix}_gf_l",
            "mids": [f"{prefix}_gf_m"],
            "right": f"{prefix}_gf_r",
        }
    return {
        "macro": "wall_span",
        "x": x,
        "y": y,
        "w": w,
        "left": f"{prefix}_l",
        "mids": [f"{prefix}_mA", f"{prefix}_mB"],
        "right": f"{prefix}_r",
    }


def wall_rows(prefix: str, x: int, y0: int, y1_excl: int, w: int, *, last_is_gf: bool = True) -> list[dict[str, Any]]:
    ops: list[dict[str, Any]] = []
    for y in range(y0, y1_excl):
        ops.append(wall_row(prefix, x, y, w, gf=(last_is_gf and y == y1_excl - 1)))
    return ops


def stamp(part: str, x: int, y: int) -> dict[str, Any]:
    return {"part": part, "x": x, "y": y}


# ---------------------------------------------------------------------------
# 20 Distinct London Victorian Brick Terraces, Pubs & Shops
# ---------------------------------------------------------------------------

def make_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Classic London corner brick pub (8x8)
    buildings.append({
        "id": "m042_eu_london_corner_pub",
        "nameKo": "런던 코너 브릭 펍",
        "nameEn": "Classic London Corner Brick Pub",
        "category": "commercial",
        "style": "eu",
        "interior": "pub",
        "width": 8,
        "height": 8,
        "doorEvents": [{"x": 1, "y": 7, "w": 2, "h": 1}],
        "tags": ["런던펍", "펍", "브릭펍", "빅토리안", "영국", "런던", "london", "pub", "victorian", "corner-pub", "british"],
        "stamps": [
            *sloped_roof("eu_roof_slate", 0, 0, 8, rows=3),
            stamp("eu_prop_chimney_pots", 1, 1),
            stamp("eu_win_dormer", 3, 1),
            stamp("eu_win_dormer", 4, 1),
            stamp("eu_prop_chimney_pots", 6, 1),
            *wall_rows("eu_wall_victorian", 0, 3, 8, 8, last_is_gf=True),
            stamp("eu_win_arched", 1, 3),
            stamp("m042_win_bay_2x1", 3, 3),
            stamp("eu_win_arched", 6, 3),
            stamp("eu_prop_flowerbox_1x1", 1, 4),
            stamp("eu_win_casement_lit", 3, 4),
            stamp("eu_win_casement_lit", 4, 4),
            stamp("eu_prop_flowerbox_1x1", 6, 4),
            stamp("m042_sign_pub_2x1", 1, 5),
            stamp("m042_sign_pub_2x1", 4, 5),
            stamp("m042_prop_pub_lantern_1x1", 6, 5),
            stamp("m042_awning_british_2x1", 1, 6),
            stamp("m042_awning_british_2x1", 4, 6),
            stamp("eu_door_pub_2x1", 1, 7),
            stamp("eu_win_shop_2x1", 4, 7),
            stamp("eu_win_casement_lit", 6, 7),
        ],
    })

    # 2. Victorian red-brick terraced house (6x8)
    buildings.append({
        "id": "m042_eu_victorian_terrace_house",
        "nameKo": "빅토리안 적벽돌 테라스 하우스",
        "nameEn": "Victorian Red-Brick Terraced House",
        "category": "residential",
        "style": "eu",
        "interior": "house",
        "width": 6,
        "height": 8,
        "doorEvents": [{"x": 3, "y": 7, "w": 2, "h": 1}],
        "tags": ["테라스하우스", "적벽돌", "빅토리안", "런던주택", "영국", "런던", "london", "victorian", "terraced-house", "brick"],
        "stamps": [
            *sloped_roof("eu_roof_slate", 0, 0, 6, rows=3),
            stamp("eu_prop_chimney_pots", 1, 1),
            stamp("eu_win_dormer", 3, 1),
            *wall_rows("eu_wall_victorian", 0, 3, 8, 6, last_is_gf=True),
            stamp("eu_win_casement", 1, 3),
            stamp("eu_win_casement_lit", 3, 3),
            stamp("eu_win_casement", 4, 3),
            stamp("m042_win_bay_2x1", 1, 5),
            stamp("eu_win_arched", 4, 5),
            stamp("eu_prop_flowerbox_1x1", 4, 6),
            stamp("m042_win_bay_2x1", 1, 7),
            stamp("m042_door_portico_2x1", 3, 7),
        ],
    })

    # 3. Notting Hill pastel-stucco townhouse (6x9)
    buildings.append({
        "id": "m042_eu_notting_hill_townhouse",
        "nameKo": "노팅힐 파스텔 스터코 타운하우스",
        "nameEn": "Notting Hill Pastel-Stucco Townhouse",
        "category": "residential",
        "style": "eu",
        "interior": "house",
        "width": 6,
        "height": 9,
        "doorEvents": [{"x": 1, "y": 8, "w": 2, "h": 1}],
        "tags": ["노팅힐", "타운하우스", "파스텔", "스터코", "런던주택", "notting-hill", "townhouse", "stucco", "london"],
        "stamps": [
            deck("eu_deck_zinc", 0, 0, 6, 2),
            stamp("eu_prop_chimney_pots", 1, 0),
            stamp("eu_prop_skylight_2x1", 3, 0),
            *wall_rows("eu_wall_ochre", 0, 2, 7, 6, last_is_gf=False),
            *wall_rows("eu_wall_med", 0, 7, 9, 6, last_is_gf=True),
            stamp("eu_win_casement", 1, 2),
            stamp("eu_win_casement_lit", 3, 2),
            stamp("eu_win_casement", 4, 2),
            stamp("eu_win_french_balc", 1, 4),
            stamp("eu_win_french_balc", 3, 4),
            stamp("eu_win_french_balc", 4, 4),
            stamp("eu_win_arched", 1, 6),
            stamp("m042_win_bay_2x1", 3, 6),
            stamp("eu_prop_flowerbox_1x1", 1, 7),
            stamp("eu_prop_flowerbox_1x1", 4, 7),
            stamp("m042_door_portico_2x1", 1, 8),
            stamp("m042_win_bay_2x1", 3, 8),
        ],
    })

    # 4. Kensington white-portico residence (8x9)
    buildings.append({
        "id": "m042_eu_kensington_portico_res",
        "nameKo": "켄싱턴 화이트 포르티코 저택",
        "nameEn": "Kensington White-Portico Residence",
        "category": "residential",
        "style": "eu",
        "interior": "house",
        "width": 8,
        "height": 9,
        "doorEvents": [{"x": 3, "y": 8, "w": 2, "h": 1}],
        "tags": ["켄싱턴", "포르티코", "화이트스터코", "고급저택", "런던", "kensington", "portico", "residence", "townhouse", "london"],
        "stamps": [
            *sloped_roof("eu_roof_mansard", 0, 0, 8, rows=3),
            stamp("eu_prop_chimney_pots", 1, 1),
            stamp("eu_win_dormer", 2, 1),
            stamp("eu_win_dormer", 5, 1),
            stamp("eu_prop_chimney_pots", 6, 1),
            *wall_rows("eu_wall_med", 0, 3, 7, 8, last_is_gf=False),
            *wall_rows("eu_wall_haussmann", 0, 7, 9, 8, last_is_gf=True),
            stamp("eu_win_french_balc", 1, 3),
            stamp("eu_win_french_balc", 3, 3),
            stamp("eu_win_french_balc", 4, 3),
            stamp("eu_win_french_balc", 6, 3),
            stamp("m042_win_bay_2x1", 1, 5),
            stamp("eu_win_arched", 3, 5),
            stamp("eu_win_arched", 4, 5),
            stamp("m042_win_bay_2x1", 5, 5),
            stamp("eu_prop_flowerbox_1x1", 1, 6),
            stamp("eu_prop_flowerbox_1x1", 6, 6),
            stamp("eu_win_arched", 1, 7),
            stamp("eu_win_arched", 6, 7),
            stamp("eu_win_casement_lit", 1, 8),
            stamp("m042_door_portico_2x1", 3, 8),
            stamp("eu_win_casement_lit", 6, 8),
        ],
    })

    # 5. Fish-and-chips corner shop (6x6)
    buildings.append({
        "id": "m042_eu_fish_and_chips_shop",
        "nameKo": "런던 피시앤칩스 코너샵",
        "nameEn": "London Fish-and-Chips Corner Shop",
        "category": "commercial",
        "style": "eu",
        "interior": "restaurant",
        "width": 6,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
        "tags": ["피시앤칩스", "영국음식", "코너샵", "런던상가", "식당", "fish-and-chips", "chippy", "shop", "london"],
        "stamps": [
            *sloped_roof("eu_roof_red", 0, 0, 6, rows=2),
            stamp("eu_prop_chimney_pots", 4, 0),
            *wall_rows("eu_wall_victorian", 0, 2, 6, 6, last_is_gf=True),
            stamp("eu_win_casement_lit", 1, 2),
            stamp("eu_win_casement", 3, 2),
            stamp("eu_win_casement_lit", 4, 2),
            stamp("m042_prop_pub_lantern_1x1", 1, 3),
            stamp("eu_sign_bistro_2x1", 2, 3),
            stamp("eu_awning_cafe_2x1", 1, 4),
            stamp("eu_awning_cafe_2x1", 3, 4),
            stamp("eu_door_glass_2x1", 1, 5),
            stamp("eu_win_shop_2x1", 3, 5),
        ],
    })

    # 6. Savile Row tailor shop (6x8)
    buildings.append({
        "id": "m042_eu_savile_row_tailor",
        "nameKo": "새빌 로 맞춤 양복점",
        "nameEn": "Savile Row Bespoke Tailor Shop",
        "category": "commercial",
        "style": "eu",
        "interior": "shop",
        "width": 6,
        "height": 8,
        "doorEvents": [{"x": 3, "y": 7, "w": 2, "h": 1}],
        "tags": ["새빌로", "양복점", "테일러", "맞춤정장", "메이페어", "런던", "savile-row", "tailor", "bespoke", "london"],
        "stamps": [
            deck("eu_deck_zinc", 0, 0, 6, 2),
            stamp("eu_prop_chimney_pots", 1, 0),
            stamp("eu_prop_skylight_2x1", 3, 0),
            *wall_rows("eu_wall_haussmann", 0, 2, 8, 6, last_is_gf=True),
            stamp("eu_win_arched", 1, 2),
            stamp("eu_win_arched", 3, 2),
            stamp("eu_win_arched", 4, 2),
            stamp("eu_win_french_balc", 1, 4),
            stamp("eu_win_french_balc", 3, 4),
            stamp("eu_win_french_balc", 4, 4),
            stamp("m042_prop_pub_lantern_1x1", 1, 5),
            stamp("m042_sign_pub_2x1", 2, 5),
            stamp("m042_awning_british_2x1", 1, 6),
            stamp("m042_awning_british_2x1", 3, 6),
            stamp("eu_win_shop_2x1", 1, 7),
            stamp("eu_door_haussmann_2x1", 3, 7),
        ],
    })

    # 7. Soho vinyl & bookstore (7x7)
    buildings.append({
        "id": "m042_eu_soho_vinyl_bookshop",
        "nameKo": "소호 바이닐·서점",
        "nameEn": "Soho Vinyl & Independent Bookstore",
        "category": "commercial",
        "style": "eu",
        "interior": "shop",
        "width": 7,
        "height": 7,
        "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}],
        "tags": ["소호", "바이닐", "레코드샵", "서점", "독립서점", "런던", "soho", "vinyl", "bookstore", "record-shop", "london"],
        "stamps": [
            deck("eu_deck_zinc", 0, 0, 7, 2),
            stamp("gl_prop_antenna", 1, 0),
            stamp("eu_prop_skylight_2x1", 2, 0),
            stamp("eu_prop_chimney_pots", 5, 0),
            *wall_rows("eu_wall_victorian", 0, 2, 7, 7, last_is_gf=True),
            stamp("eu_win_casement_lit", 1, 2),
            stamp("eu_win_casement", 3, 2),
            stamp("eu_win_casement_lit", 5, 2),
            stamp("m042_win_bay_2x1", 1, 3),
            stamp("eu_win_casement_lit", 4, 3),
            stamp("eu_win_casement", 5, 3),
            stamp("m042_sign_marquee_2x1", 1, 4),
            stamp("eu_sign_bistro_2x1", 4, 4),
            stamp("eu_awning_bistro_2x1", 1, 5),
            stamp("m042_awning_british_2x1", 4, 5),
            stamp("eu_door_pub_2x1", 1, 6),
            stamp("eu_win_shop_2x1", 4, 6),
        ],
    })

    # 8. British tea-room & bakery (6x7)
    buildings.append({
        "id": "m042_eu_british_tearoom_bakery",
        "nameKo": "브리티시 티룸·베이커리",
        "nameEn": "British Tea-Room & Bakery",
        "category": "commercial",
        "style": "eu",
        "interior": "cafe",
        "width": 6,
        "height": 7,
        "doorEvents": [{"x": 3, "y": 6, "w": 2, "h": 1}],
        "tags": ["티룸", "애프터눈티", "베이커리", "영국카페", "빵집", "런던", "tea-room", "bakery", "british", "cafe", "london"],
        "stamps": [
            *sloped_roof("eu_roof_mansard", 0, 0, 6, rows=3),
            stamp("eu_win_dormer", 1, 1),
            stamp("eu_prop_chimney_pots", 2, 1),
            stamp("eu_win_dormer", 4, 1),
            *wall_rows("eu_wall_ochre", 0, 3, 7, 6, last_is_gf=True),
            stamp("eu_win_casement_lit", 1, 3),
            stamp("m042_win_bay_2x1", 2, 3),
            stamp("eu_win_casement_lit", 4, 3),
            stamp("eu_prop_flowerbox_1x1", 1, 4),
            stamp("m042_sign_pub_2x1", 2, 4),
            stamp("m042_prop_pub_lantern_1x1", 4, 4),
            stamp("m042_awning_british_2x1", 1, 5),
            stamp("m042_awning_british_2x1", 3, 5),
            stamp("eu_win_shop_2x1", 1, 6),
            stamp("eu_door_haussmann_2x1", 3, 6),
        ],
    })

    # 9. Covent Garden market shop (10x7)
    buildings.append({
        "id": "m042_eu_covent_garden_market",
        "nameKo": "코벤트가든 마켓 숍",
        "nameEn": "Covent Garden Market Shop",
        "category": "commercial",
        "style": "eu",
        "interior": "shop",
        "width": 10,
        "height": 7,
        "doorEvents": [{"x": 4, "y": 6, "w": 2, "h": 1}],
        "tags": ["코벤트가든", "마켓", "아케이드", "런던시장", "상가", "covent-garden", "market", "arcade", "london"],
        "stamps": [
            deck("eu_deck_zinc", 0, 0, 10, 2),
            stamp("eu_prop_skylight_2x1", 1, 0),
            stamp("eu_prop_cupola_2x2", 4, 0),
            stamp("eu_prop_skylight_2x1", 7, 0),
            *wall_rows("eu_wall_victorian", 0, 2, 5, 10, last_is_gf=False),
            *wall_rows("eu_wall_haussmann", 0, 5, 7, 10, last_is_gf=True),
            stamp("eu_win_arched", 1, 2),
            stamp("eu_win_arched", 2, 2),
            stamp("eu_win_arched", 4, 2),
            stamp("eu_win_arched", 5, 2),
            stamp("eu_win_arched", 7, 2),
            stamp("eu_win_arched", 8, 2),
            stamp("eu_win_casement_lit", 1, 3),
            stamp("m042_win_bay_2x1", 4, 3),
            stamp("eu_win_casement_lit", 8, 3),
            stamp("m042_sign_pub_2x1", 1, 4),
            stamp("gl_sign_civic_2x1", 4, 4),
            stamp("eu_sign_bistro_2x1", 7, 4),
            stamp("m042_awning_british_2x1", 1, 5),
            stamp("eu_awning_bistro_2x1", 4, 5),
            stamp("m042_awning_british_2x1", 7, 5),
            stamp("eu_win_shop_2x1", 1, 6),
            stamp("eu_door_glass_2x1", 4, 6),
            stamp("eu_win_shop_2x1", 7, 6),
        ],
    })

    # 10. Brick mansion flat block (10x10)
    buildings.append({
        "id": "m042_eu_brick_mansion_flats",
        "nameKo": "런던 브릭 맨션 플랫",
        "nameEn": "Victorian Brick Mansion Flat Block",
        "category": "residential",
        "style": "eu",
        "interior": "apartment",
        "width": 10,
        "height": 10,
        "doorEvents": [{"x": 4, "y": 9, "w": 2, "h": 1}],
        "tags": ["맨션플랫", "빅토리안아파트", "벽돌아파트", "런던주거", "mansion-block", "flats", "victorian", "apartment", "london"],
        "stamps": [
            *sloped_roof("eu_roof_red", 0, 0, 10, rows=3),
            stamp("eu_prop_chimney_pots", 1, 1),
            stamp("eu_win_dormer", 2, 1),
            stamp("eu_win_dormer", 4, 1),
            stamp("eu_win_dormer", 5, 1),
            stamp("eu_win_dormer", 7, 1),
            stamp("eu_prop_chimney_pots", 8, 1),
            *wall_rows("eu_wall_victorian", 0, 3, 9, 10, last_is_gf=False),
            wall_row("eu_wall_haussmann", 0, 9, 10, gf=True),
            # 4th-floor windows
            stamp("eu_win_arched", 1, 3),
            stamp("eu_win_arched", 2, 3),
            stamp("eu_win_french_balc", 4, 3),
            stamp("eu_win_french_balc", 5, 3),
            stamp("eu_win_arched", 7, 3),
            stamp("eu_win_arched", 8, 3),
            # 3rd-floor bay windows
            stamp("m042_win_bay_2x1", 1, 4),
            stamp("eu_win_casement_lit", 4, 4),
            stamp("eu_win_casement_lit", 5, 4),
            stamp("m042_win_bay_2x1", 7, 4),
            # 2nd-floor windows & balconies
            stamp("eu_win_casement", 1, 5),
            stamp("eu_win_casement_lit", 2, 5),
            stamp("eu_win_french_balc", 4, 5),
            stamp("eu_win_french_balc", 5, 5),
            stamp("eu_win_casement_lit", 7, 5),
            stamp("eu_win_casement", 8, 5),
            # 1st-floor bay windows
            stamp("m042_win_bay_2x1", 1, 6),
            stamp("eu_win_arched", 4, 6),
            stamp("eu_win_arched", 5, 6),
            stamp("m042_win_bay_2x1", 7, 6),
            # Piano nobile windows & flowerboxes
            stamp("eu_win_casement_lit", 1, 7),
            stamp("eu_win_casement_lit", 2, 7),
            stamp("eu_win_casement_lit", 7, 7),
            stamp("eu_win_casement_lit", 8, 7),
            stamp("eu_prop_flowerbox_1x1", 1, 8),
            stamp("eu_prop_flowerbox_1x1", 8, 8),
            # Ground-floor limestone base with central portico
            stamp("m042_win_bay_2x1", 1, 9),
            stamp("m042_door_portico_2x1", 4, 9),
            stamp("m042_win_bay_2x1", 7, 9),
        ],
    })

    # 11. London mews coach-house (5x6)
    buildings.append({
        "id": "m042_eu_london_mews_house",
        "nameKo": "런던 뮤즈 코치하우스",
        "nameEn": "London Mews Coach-House",
        "category": "residential",
        "style": "eu",
        "interior": "house",
        "width": 5,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
        "tags": ["뮤즈하우스", "코치하우스", "골목주택", "런던", "mews", "coach-house", "cottage", "london"],
        "stamps": [
            *sloped_roof("eu_roof_slate", 0, 0, 5, rows=2),
            stamp("eu_prop_chimney_pots", 3, 0),
            *wall_rows("eu_wall_victorian", 0, 2, 6, 5, last_is_gf=True),
            stamp("eu_win_casement_lit", 1, 2),
            stamp("eu_win_casement_lit", 3, 2),
            stamp("eu_prop_flowerbox_1x1", 1, 3),
            stamp("eu_prop_flowerbox_1x1", 3, 3),
            stamp("m042_prop_pub_lantern_1x1", 3, 4),
            stamp("eu_door_haussmann_2x1", 1, 5),
            stamp("eu_win_casement_lit", 3, 5),
        ],
    })

    # 12. Georgian brick townhouse (5x9)
    buildings.append({
        "id": "m042_eu_georgian_brick_townhouse",
        "nameKo": "조지안 브릭 타운하우스",
        "nameEn": "Georgian Brick Townhouse",
        "category": "residential",
        "style": "eu",
        "interior": "house",
        "width": 5,
        "height": 9,
        "doorEvents": [{"x": 1, "y": 8, "w": 2, "h": 1}],
        "tags": ["조지안", "타운하우스", "적벽돌", "블룸즈버리", "런던주택", "georgian", "townhouse", "brick", "london"],
        "stamps": [
            deck("eu_deck_zinc", 0, 0, 5, 2),
            stamp("eu_prop_chimney_pots", 1, 0),
            stamp("eu_prop_chimney_pots", 3, 0),
            *wall_rows("eu_wall_victorian", 0, 2, 9, 5, last_is_gf=True),
            stamp("eu_win_casement", 1, 2),
            stamp("eu_win_casement", 3, 2),
            stamp("eu_win_casement_lit", 1, 4),
            stamp("eu_win_casement_lit", 3, 4),
            stamp("eu_win_french_balc", 1, 6),
            stamp("eu_win_french_balc", 3, 6),
            stamp("eu_prop_flowerbox_1x1", 3, 7),
            stamp("m042_door_portico_2x1", 1, 8),
            stamp("eu_win_arched", 3, 8),
        ],
    })

    # 13. Corner pharmacy & chemist (7x7)
    buildings.append({
        "id": "m042_eu_corner_chemist_pharmacy",
        "nameKo": "런던 코너 약국·케미스트",
        "nameEn": "Victorian Corner Pharmacy & Chemist",
        "category": "commercial",
        "style": "eu",
        "interior": "shop",
        "width": 7,
        "height": 7,
        "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}],
        "tags": ["약국", "케미스트", "드러그스토어", "코너상가", "런던", "chemist", "pharmacy", "apothecary", "london"],
        "stamps": [
            deck("eu_deck_zinc", 0, 0, 7, 2),
            stamp("eu_prop_skylight_2x1", 2, 0),
            stamp("eu_prop_chimney_pots", 5, 0),
            *wall_rows("eu_wall_victorian", 0, 2, 5, 7, last_is_gf=False),
            *wall_rows("eu_wall_med", 0, 5, 7, 7, last_is_gf=True),
            stamp("eu_win_casement", 1, 2),
            stamp("eu_win_casement_lit", 3, 2),
            stamp("eu_win_casement", 5, 2),
            stamp("eu_win_arched", 1, 3),
            stamp("eu_win_arched", 3, 3),
            stamp("eu_win_arched", 5, 3),
            stamp("gl_sign_hospital_1x1", 1, 4),
            stamp("m042_sign_pub_2x1", 3, 4),
            stamp("m042_awning_british_2x1", 1, 5),
            stamp("eu_awning_gelato_2x1", 4, 5),
            stamp("eu_door_glass_2x1", 1, 6),
            stamp("eu_win_shop_2x1", 4, 6),
        ],
    })

    # 14. Riverside brick warehouse loft (9x8)
    buildings.append({
        "id": "m042_eu_thames_warehouse_loft",
        "nameKo": "템즈강 벽돌 창고 로프트",
        "nameEn": "Thames Riverside Brick Warehouse Loft",
        "category": "industrial",
        "style": "eu",
        "interior": "loft",
        "width": 9,
        "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 6, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["창고로프트", "템즈강", "도클랜드", "적벽돌창고", "리버사이드", "warehouse", "loft", "thames", "docklands", "london"],
        "stamps": [
            deck("eu_deck_zinc", 0, 0, 9, 2),
            stamp("gl_prop_penthouse_2x2", 1, 0),
            stamp("eu_prop_skylight_2x1", 4, 0),
            stamp("gl_prop_hvac", 7, 0),
            *wall_rows("eu_wall_victorian", 0, 2, 8, 9, last_is_gf=True),
            stamp("gl_win_factory_2x1", 1, 2),
            stamp("eu_win_arched", 4, 2),
            stamp("gl_win_factory_2x1", 6, 2),
            stamp("gl_win_factory_2x1", 1, 4),
            stamp("eu_win_arched", 4, 4),
            stamp("gl_win_factory_2x1", 6, 4),
            stamp("gl_sign_civic_2x1", 3, 5),
            stamp("gl_win_factory_2x1", 1, 6),
            stamp("eu_win_arched", 4, 6),
            stamp("gl_win_factory_2x1", 6, 6),
            stamp("gl_door_loading_2x1", 1, 7),
            stamp("gl_win_factory_2x1", 3, 7),
            stamp("eu_door_glass_2x1", 6, 7),
        ],
    })

    # 15. West End boutique theater (10x9)
    buildings.append({
        "id": "m042_eu_west_end_theater",
        "nameKo": "웨스트엔드 부티크 극장",
        "nameEn": "West End Boutique Theater",
        "category": "cultural",
        "style": "eu",
        "interior": "theater",
        "width": 10,
        "height": 9,
        "doorEvents": [{"x": 4, "y": 8, "w": 2, "h": 1}],
        "tags": ["웨스트엔드", "극장", "뮤지컬극장", "공연장", "런던", "west-end", "theater", "theatre", "marquee", "london"],
        "stamps": [
            *sloped_roof("eu_roof_mansard", 0, 0, 10, rows=3),
            stamp("eu_win_dormer", 1, 1),
            stamp("eu_prop_cupola_2x2", 4, 0),
            stamp("eu_win_dormer", 8, 1),
            *wall_rows("eu_wall_victorian", 0, 3, 7, 10, last_is_gf=False),
            *wall_rows("eu_wall_haussmann", 0, 7, 9, 10, last_is_gf=True),
            stamp("eu_win_arched", 1, 3),
            stamp("eu_win_arched", 3, 3),
            stamp("eu_win_arched", 6, 3),
            stamp("eu_win_arched", 8, 3),
            stamp("eu_win_french_balc", 1, 5),
            stamp("eu_win_french_balc", 3, 5),
            stamp("eu_win_french_balc", 6, 5),
            stamp("eu_win_french_balc", 8, 5),
            stamp("m042_sign_marquee_2x1", 2, 6),
            stamp("m042_sign_marquee_2x1", 6, 6),
            stamp("m042_prop_pub_lantern_1x1", 1, 7),
            stamp("eu_awning_bistro_2x1", 2, 7),
            stamp("eu_awning_bistro_2x1", 4, 7),
            stamp("eu_awning_bistro_2x1", 6, 7),
            stamp("m042_prop_pub_lantern_1x1", 8, 7),
            stamp("eu_win_shop_2x1", 1, 8),
            stamp("eu_door_glass_2x1", 4, 8),
            stamp("eu_win_shop_2x1", 7, 8),
        ],
    })

    # 16. Historic brick bank branch (8x8)
    buildings.append({
        "id": "m042_eu_historic_brick_bank",
        "nameKo": "역사적 런던 브릭 은행",
        "nameEn": "Historic London Brick Bank Branch",
        "category": "civic",
        "style": "eu",
        "interior": "office",
        "width": 8,
        "height": 8,
        "doorEvents": [{"x": 3, "y": 7, "w": 2, "h": 1}],
        "tags": ["은행", "금융가", "시티오브런던", "역사건물", "브릭은행", "bank", "historic", "civic", "london"],
        "stamps": [
            deck("eu_deck_zinc", 0, 0, 8, 2),
            stamp("eu_prop_chimney_pots", 1, 0),
            stamp("eu_prop_clock_2x2", 3, 0),
            stamp("eu_prop_chimney_pots", 6, 0),
            *wall_rows("eu_wall_victorian", 0, 2, 5, 8, last_is_gf=False),
            *wall_rows("eu_wall_haussmann", 0, 5, 8, 8, last_is_gf=True),
            stamp("eu_win_arched", 1, 2),
            stamp("eu_win_arched", 3, 2),
            stamp("eu_win_arched", 4, 2),
            stamp("eu_win_arched", 6, 2),
            stamp("eu_win_french_balc", 1, 4),
            stamp("m042_win_bay_2x1", 3, 4),
            stamp("eu_win_french_balc", 6, 4),
            stamp("eu_win_arched", 1, 5),
            stamp("gl_sign_civic_2x1", 3, 5),
            stamp("eu_win_arched", 6, 5),
            stamp("eu_win_arched", 1, 7),
            stamp("gl_door_civic_2x1", 3, 7),
            stamp("eu_win_arched", 6, 7),
        ],
    })

    # 17. Barber & tobacconist shop (5x7)
    buildings.append({
        "id": "m042_eu_barber_tobacconist",
        "nameKo": "런던 바버·토바코니스트",
        "nameEn": "Victorian Barber & Tobacconist Shop",
        "category": "commercial",
        "style": "eu",
        "interior": "shop",
        "width": 5,
        "height": 7,
        "doorEvents": [{"x": 1, "y": 6, "w": 1, "h": 1}],
        "tags": ["바버샵", "이발소", "담배가게", "토바코니스트", "런던상가", "barber", "tobacconist", "victorian", "london"],
        "stamps": [
            *sloped_roof("eu_roof_slate", 0, 0, 5, rows=2),
            stamp("eu_prop_chimney_pots", 1, 0),
            *wall_rows("eu_wall_victorian", 0, 2, 7, 5, last_is_gf=True),
            stamp("eu_win_casement_lit", 1, 2),
            stamp("eu_win_casement_lit", 3, 2),
            stamp("m042_win_bay_2x1", 1, 3),
            stamp("m042_sign_pub_2x1", 1, 4),
            stamp("m042_prop_pub_lantern_1x1", 3, 4),
            stamp("eu_awning_bistro_2x1", 2, 5),
            stamp("eu_door_med_1x1", 1, 6),
            stamp("eu_win_shop_2x1", 2, 6),
        ],
    })

    # 18. Victorian corner hotel (10x10, stepped 7x10 main corner block + 3x8 annex wing)
    buildings.append({
        "id": "m042_eu_victorian_corner_hotel",
        "nameKo": "빅토리안 코너 호텔",
        "nameEn": "Victorian Brick Corner Hotel",
        "category": "commercial",
        "style": "eu",
        "interior": "hotel",
        "width": 10,
        "height": 10,
        "doorEvents": [
            {"x": 2, "y": 9, "w": 2, "h": 1},
            {"x": 8, "y": 9, "w": 1, "h": 1},
        ],
        "tags": ["빅토리안호텔", "코너호텔", "부티크호텔", "런던숙소", "hotel", "victorian", "corner-hotel", "london"],
        "stamps": [
            # Main 7x10 corner hotel block (x=0..6, y=0..9)
            *sloped_roof("eu_roof_mansard", 0, 0, 7, rows=3),
            stamp("eu_prop_cupola_2x2", 1, 0),
            stamp("eu_win_dormer", 4, 1),
            stamp("eu_win_dormer", 5, 1),
            *wall_rows("eu_wall_victorian", 0, 3, 8, 7, last_is_gf=False),
            *wall_rows("eu_wall_haussmann", 0, 8, 10, 7, last_is_gf=True),
            stamp("eu_win_arched", 1, 3),
            stamp("eu_win_arched", 3, 3),
            stamp("eu_win_arched", 5, 3),
            stamp("m042_win_bay_2x1", 1, 4),
            stamp("m042_win_bay_2x1", 4, 4),
            stamp("eu_win_french_balc", 1, 6),
            stamp("eu_win_french_balc", 3, 6),
            stamp("eu_win_french_balc", 5, 6),
            stamp("m042_sign_marquee_2x1", 2, 7),
            stamp("m042_prop_pub_lantern_1x1", 1, 8),
            stamp("m042_awning_british_2x1", 2, 8),
            stamp("m042_awning_british_2x1", 4, 8),
            stamp("eu_door_pub_2x1", 2, 9),
            stamp("eu_win_shop_2x1", 4, 9),
            # Right 3x8 setback lounge annex (x=7..9, y=2..9)
            deck("eu_deck_zinc", 7, 2, 3, 2),
            stamp("eu_prop_chimney_pots", 8, 2),
            *wall_rows("eu_wall_ochre", 7, 4, 8, 3, last_is_gf=False),
            *wall_rows("eu_wall_haussmann", 7, 8, 10, 3, last_is_gf=True),
            stamp("eu_win_casement_lit", 8, 4),
            stamp("eu_win_french_balc", 8, 6),
            stamp("m042_prop_pub_lantern_1x1", 8, 8),
            stamp("eu_door_med_1x1", 8, 9),
        ],
    })

    # 19. Twin-chimney terraced pair (10x8, two joined London terraced houses)
    buildings.append({
        "id": "m042_eu_twin_chimney_terrace",
        "nameKo": "쌍둥이 굴뚝 빅토리안 테라스",
        "nameEn": "Twin-Chimney Victorian Terraced Pair",
        "category": "residential",
        "style": "eu",
        "interior": "house",
        "width": 10,
        "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 6, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["테라스연립", "쌍둥이굴뚝", "빅토리안", "런던주거", "terraced-pair", "twin-chimney", "victorian", "london"],
        "stamps": [
            # Left red-brick terraced house (x=0..4, y=0..7)
            *sloped_roof("eu_roof_slate", 0, 0, 5, rows=2),
            stamp("eu_prop_chimney_pots", 1, 0),
            stamp("eu_prop_chimney_pots", 3, 0),
            *wall_rows("eu_wall_victorian", 0, 2, 8, 5, last_is_gf=True),
            stamp("eu_win_casement_lit", 1, 2),
            stamp("eu_win_casement", 3, 2),
            stamp("m042_win_bay_2x1", 1, 4),
            stamp("eu_win_arched", 3, 4),
            stamp("eu_prop_flowerbox_1x1", 3, 5),
            stamp("m042_door_portico_2x1", 1, 7),
            stamp("eu_win_casement_lit", 3, 7),
            # Right ochre-stucco terraced house (x=5..9, y=0..7)
            *sloped_roof("eu_roof_red", 5, 0, 5, rows=2),
            stamp("eu_prop_chimney_pots", 6, 0),
            stamp("eu_prop_chimney_pots", 8, 0),
            *wall_rows("eu_wall_ochre", 5, 2, 8, 5, last_is_gf=True),
            stamp("eu_win_casement", 6, 2),
            stamp("eu_win_casement_lit", 8, 2),
            stamp("m042_win_bay_2x1", 6, 4),
            stamp("eu_win_arched", 8, 4),
            stamp("eu_prop_flowerbox_1x1", 8, 5),
            stamp("m042_door_portico_2x1", 6, 7),
            stamp("eu_win_casement_lit", 8, 7),
        ],
    })

    # 20. Grand London brick emporium (12x11, 8x11 flagship hall + 4x9 cupola tea-gallery wing)
    buildings.append({
        "id": "m042_eu_grand_london_emporium",
        "nameKo": "그랜드 런던 브릭 엠포리엄",
        "nameEn": "Grand London Victorian Brick Emporium",
        "category": "commercial",
        "style": "eu",
        "interior": "shop",
        "width": 12,
        "height": 11,
        "doorEvents": [
            {"x": 3, "y": 10, "w": 2, "h": 1},
            {"x": 9, "y": 10, "w": 2, "h": 1},
        ],
        "tags": ["엠포리엄", "런던백화점", "빅토리안백화점", "대형상가", "랜드마크", "emporium", "department-store", "victorian", "london"],
        "stamps": [
            # Main 8x11 Victorian terracotta-brick flagship block (x=0..7, y=0..10)
            *sloped_roof("eu_roof_mansard", 0, 0, 8, rows=3),
            stamp("eu_win_dormer", 1, 1),
            stamp("eu_prop_clock_2x2", 3, 0),
            stamp("eu_win_dormer", 6, 1),
            *wall_rows("eu_wall_victorian", 0, 3, 9, 8, last_is_gf=False),
            *wall_rows("eu_wall_haussmann", 0, 9, 11, 8, last_is_gf=True),
            stamp("eu_win_arched", 1, 3),
            stamp("eu_win_arched", 3, 3),
            stamp("eu_win_arched", 4, 3),
            stamp("eu_win_arched", 6, 3),
            stamp("m042_win_bay_2x1", 1, 5),
            stamp("eu_win_french_balc", 3, 5),
            stamp("eu_win_french_balc", 4, 5),
            stamp("m042_win_bay_2x1", 5, 5),
            stamp("eu_win_casement_lit", 1, 7),
            stamp("eu_win_casement_lit", 6, 7),
            stamp("m042_sign_pub_2x1", 1, 8),
            stamp("gl_sign_civic_2x1", 3, 8),
            stamp("m042_sign_pub_2x1", 5, 8),
            stamp("m042_awning_british_2x1", 1, 9),
            stamp("eu_awning_cafe_2x1", 3, 9),
            stamp("m042_awning_british_2x1", 5, 9),
            stamp("eu_win_shop_2x1", 1, 10),
            stamp("eu_door_haussmann_2x1", 3, 10),
            stamp("eu_win_shop_2x1", 5, 10),
            # Right 4x9 cupola gallery & tearoom wing (x=8..11, y=2..10)
            deck("eu_deck_zinc", 8, 2, 4, 2),
            stamp("eu_prop_cupola_2x2", 9, 2),
            *wall_rows("eu_wall_victorian", 8, 4, 9, 4, last_is_gf=False),
            *wall_rows("eu_wall_haussmann", 8, 9, 11, 4, last_is_gf=True),
            stamp("eu_win_arched", 9, 4),
            stamp("eu_win_arched", 10, 4),
            stamp("m042_win_bay_2x1", 9, 6),
            stamp("eu_sign_bistro_2x1", 9, 8),
            stamp("m042_awning_british_2x1", 9, 9),
            stamp("eu_door_pub_2x1", 9, 10),
        ],
    })

    return buildings


def main() -> dict[str, Any]:
    saved_parts = build_bespoke_parts()
    print(f"[{PACK_ID}] generated {len(saved_parts)} bespoke parts in {PARTS_DIR}")
    buildings = make_buildings()
    return build_modern_pack(PACK_ID, PACK_CODE, REGION, PACK_TITLE, buildings)


if __name__ == "__main__":
    main()
