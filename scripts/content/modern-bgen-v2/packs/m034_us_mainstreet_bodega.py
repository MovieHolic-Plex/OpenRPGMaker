"""Pack m034 (`m034_us_mainstreet_bodega`) — 20 Distinct American Main Street Brick Shops, Bodegas & Neighborhood Spots.

Region: `us` (USA) · Pack Code: `m034` · Global Modern 2,000 (`modern_city`).

Generates:
  1. 6 bespoke verified 16px modular parts (`m034_*`) in:
       tiledata/modern-city/global2000/packs/m034_us_mainstreet_bodega/parts/
  2. 20 distinct American Main Street brick shops, corner bodegas, pubs, delis & neighborhood spots
     compiled to true 2-layer RPG Maker tiles + contact sheet + manifest in:
       tiledata/modern-city/global2000/packs/m034_us_mainstreet_bodega/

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

PACK_ID = "m034_us_mainstreet_bodega"
PACK_CODE = "m034"
REGION = "us"
PACK_TITLE = "미국 메인스트리트·보데가·상가 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# 6 Bespoke American Main Street & Bodega Modular Parts (`m034_*`)
# ---------------------------------------------------------------------------

def make_m034_sign_bodega_2x1() -> Image.Image:
    """32x16 Iconic NYC corner bodega & deli illuminated green/red/yellow fascia box sign."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("steel", 0)
    st_mid = rc("steel", 3)
    g_out = rc("green", 0)
    g_lo = rc("green", 1)
    g_mid = rc("green", 3)
    g_hi = rc("green", 4)
    r_mid = rc("red", 3)
    r_hi = rc("red", 4)
    y_hi = rc("yellow", 4)
    y_top = rc("yellow", 5)
    w_hi = rc("white", 6)

    # Backlit aluminum sign box frame
    _fill(im, 1, 2, 31, 14, st_out)
    _fill(im, 2, 3, 30, 13, g_mid)
    _fill(im, 2, 3, 30, 4, g_hi)     # top illuminated rim
    _fill(im, 2, 11, 30, 13, r_mid)  # lower red deli accent band
    _fill(im, 2, 11, 30, 12, y_hi)   # bright yellow divider stripe

    # Left bodega coffee/apple badge box (x=3..8, y=4..10)
    _fill(im, 3, 4, 9, 11, g_out)
    _fill(im, 4, 5, 8, 10, y_top)
    _fill(im, 5, 6, 7, 9, r_hi)
    _set(im, 6, 5, g_hi)             # leaf accent on apple/produce icon

    # Crisp uppercase pixel lettering cadence ("DELI · GROCERY" feel)
    for lx in (10, 14, 18, 22, 26):
        _fill(im, lx, 5, lx + 2, 10, w_hi)
        if lx in (10, 18):
            _set(im, lx + 2, 5, w_hi)
            _set(im, lx + 2, 9, w_hi)
            _set(im, lx + 1, 7, g_mid)
        elif lx in (14, 22):
            _set(im, lx + 2, 7, w_hi)
            _set(im, lx + 1, 6, g_lo)
        else:
            _set(im, lx + 2, 6, y_top)
            _set(im, lx + 2, 8, w_hi)

    # Tiny glowing lowercase tagline dots along lower red band
    for dx in range(6, 28, 3):
        _set(im, dx, 12, w_hi)

    # Bottom casing bevel & shadow
    _fill(im, 2, 14, 30, 15, st_out)
    _set(im, 2, 3, st_mid)
    _set(im, 29, 3, st_mid)
    return im


def make_m034_sign_pizza_2x1() -> Image.Image:
    """32x16 Classic NYC brick pizzeria & slice-shop red/green/white neon fascia sign."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("steel", 0)
    r_out = rc("red", 0)
    r_lo = rc("red", 1)
    r_mid = rc("red", 3)
    r_hi = rc("red", 4)
    g_mid = rc("green", 3)
    g_hi = rc("green", 4)
    y_mid = rc("yellow", 3)
    y_hi = rc("yellow", 4)
    y_top = rc("yellow", 5)
    o_mid = rc("orange", 3)
    w_hi = rc("white", 6)

    # Outer metal frame & deep red enamel sign board
    _fill(im, 1, 2, 31, 14, st_out)
    _fill(im, 2, 3, 30, 13, r_mid)
    # Italian-American tricolor pinstripe along top edge (green / white / red)
    _fill(im, 2, 3, 11, 4, g_hi)
    _fill(im, 11, 3, 21, 4, w_hi)
    _fill(im, 21, 3, 30, 4, r_hi)
    _fill(im, 2, 12, 30, 13, g_mid)  # lower green neon tube bar

    # Left triangular NY pizza slice icon (x=3..9, y=5..11)
    _fill(im, 3, 5, 9, 6, o_mid)     # golden crust edge
    _fill(im, 4, 6, 8, 8, y_hi)      # melted mozzarella wedge
    _fill(im, 5, 8, 7, 10, y_mid)
    _set(im, 6, 10, y_top)           # slice tip
    _set(im, 5, 6, r_hi)             # pepperoni dot
    _set(im, 7, 7, r_hi)             # pepperoni dot

    # Glowing "PIZZA" 5-letter neon block rhythm (x=11..28, y=5..11)
    glyphs = [
        [(0, 0), (1, 0), (2, 0), (0, 1), (2, 1), (0, 2), (1, 2), (2, 2), (0, 3), (0, 4)],  # P
        [(1, 0), (1, 1), (1, 2), (1, 3), (1, 4)],                                           # I
        [(0, 0), (1, 0), (2, 0), (2, 1), (1, 2), (0, 3), (0, 4), (1, 4), (2, 4)],          # Z
        [(0, 0), (1, 0), (2, 0), (2, 1), (1, 2), (0, 3), (0, 4), (1, 4), (2, 4)],          # Z
        [(1, 0), (0, 1), (2, 1), (0, 2), (1, 2), (2, 2), (0, 3), (2, 3), (0, 4), (2, 4)],  # A
    ]
    xs = (11, 15, 18, 22, 26)
    for gx, pts in zip(xs, glyphs):
        for dx, dy in pts:
            _set(im, gx + dx, 6 + dy, w_hi if dy < 2 else y_top)

    _fill(im, 2, 14, 30, 15, r_out)
    _set(im, 2, 11, r_lo)
    _set(im, 29, 11, r_lo)
    return im


def make_m034_sign_pub_2x1() -> Image.Image:
    """32x16 Heritage Main Street dark-forest-green & brass gold-leaf shop/pub/bookstore signboard."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    dw_out = rc("darkwood", 1)
    dw_mid = rc("darkwood", 3)
    g_out = rc("green", 0)
    g_lo = rc("green", 1)
    g_mid = rc("green", 2)
    y_lo = rc("orange", 2)
    y_mid = rc("yellow", 3)
    y_hi = rc("yellow", 4)
    cr_hi = rc("cream", 6)

    # Molded walnut & brass heritage fascia frame
    _fill(im, 1, 2, 31, 14, dw_out)
    _fill(im, 2, 3, 30, 13, g_lo)
    _fill(im, 2, 3, 30, 4, y_hi)     # top gold-leaf molding
    _fill(im, 2, 12, 30, 13, y_mid)  # bottom brass molding
    _fill(im, 2, 4, 3, 12, y_mid)    # left brass stile
    _fill(im, 29, 4, 30, 12, y_lo)   # right shaded brass stile
    _fill(im, 3, 4, 29, 12, g_mid)

    # Left brass crest / lantern medallion (x=4..8, y=5..11)
    _fill(im, 4, 5, 9, 11, g_out)
    _fill(im, 5, 6, 8, 10, y_mid)
    _set(im, 6, 6, y_hi)
    _set(im, 6, 7, cr_hi)
    _set(im, 7, 8, y_hi)

    # Serif-rhythm cream/gold-leaf Main Street shop lettering (x=11..27, y=6..10)
    for lx in (11, 14, 17, 20, 23, 26):
        _fill(im, lx, 6, lx + 2, 10, cr_hi)
        if lx in (11, 20):
            _set(im, lx + 1, 8, g_mid)
        elif lx in (14, 23):
            _set(im, lx + 1, 7, y_hi)
        else:
            _set(im, lx, 6, y_hi)

    _fill(im, 2, 14, 30, 15, dw_mid)
    return im


def make_m034_awning_bodega_2x1() -> Image.Image:
    """32x16 Classic NYC corner bodega green-and-red striped scalloped storefront awning."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    g_out = rc("green", 0)
    g_lo = rc("green", 1)
    g_mid = rc("green", 3)
    g_hi = rc("green", 4)
    r_lo = rc("red", 1)
    r_mid = rc("red", 3)
    r_hi = rc("red", 4)
    y_hi = rc("yellow", 4)
    cr_hi = rc("cream", 6)
    ink_sh = rc("ink", 1)

    # Top mounting flashing rail
    _fill(im, 1, 2, 31, 4, g_out)
    _fill(im, 2, 3, 30, 4, y_hi)

    # Sloped bodega canopy with wide alternating green / red / cream pinstripe bands (y=4..11)
    for y in range(4, 11):
        for x in range(1, 31):
            phase = (x - 1) % 6
            if phase in (0, 1):
                col = g_hi if y <= 5 else (g_lo if y >= 9 else g_mid)
            elif phase == 2:
                col = cr_hi if y <= 8 else y_hi
            elif phase in (3, 4):
                col = r_hi if y <= 5 else (r_lo if y >= 9 else r_mid)
            else:
                col = cr_hi if y <= 8 else y_hi
            _set(im, x, y, col)

    # Gold front fascia trim + scalloped valance flaps + grounded cast shadow
    _fill(im, 1, 11, 31, 12, g_out)
    _fill(im, 2, 11, 30, 12, y_hi)
    for x in range(1, 31):
        flap = (x % 3) != 0
        _set(im, x, 12, g_mid if ((x // 3) % 2 == 0) else r_mid)
        _set(im, x, 13, g_out if flap else ink_sh)
        if flap:
            _set(im, x, 14, ink_sh)
    return im


def make_m034_prop_barber_pole_1x1() -> Image.Image:
    """16x16 Classic American wall-mounted red/white/blue striped barber pole & chrome brackets."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    st_out = rc("steel", 0)
    st_lo = rc("steel", 2)
    st_mid = rc("steel", 4)
    st_hi = rc("steel", 6)
    w_hi = rc("white", 6)
    r_mid = rc("red", 3)
    r_hi = rc("red", 4)
    b_mid = rc("blue", 3)
    b_hi = rc("blue", 4)

    # Grounded chrome mounting brackets attaching pole to facade wall (x=2..7)
    _fill(im, 2, 3, 7, 5, st_out)
    _fill(im, 3, 3, 6, 4, st_hi)
    _fill(im, 2, 11, 7, 13, st_out)
    _fill(im, 3, 11, 6, 12, st_hi)

    # Top dome finial & bottom chrome cap (x=6..12)
    _fill(im, 7, 1, 11, 3, st_out)
    _fill(im, 8, 1, 10, 2, w_hi)
    _fill(im, 6, 2, 12, 4, st_out)
    _fill(im, 7, 2, 11, 3, st_hi)
    _fill(im, 6, 12, 12, 14, st_out)
    _fill(im, 7, 12, 11, 13, st_mid)
    _fill(im, 7, 14, 11, 15, st_out)
    _set(im, 8, 14, st_lo)

    # Glass cylinder with diagonal red/white/blue barber spiral (x=6..12, y=4..12)
    _fill(im, 6, 4, 12, 12, st_out)
    for y in range(4, 12):
        for x in range(7, 11):
            band = (x + y) % 6
            if band in (0, 1):
                col = r_hi if x < 9 else r_mid
            elif band in (2, 3):
                col = w_hi if x < 10 else st_hi
            else:
                col = b_hi if x < 9 else b_mid
            _set(im, x, y, col)
        # Specular glass highlight down left edge
        _set(im, 7, y, w_hi if y % 2 == 0 else st_hi)
    return im


def make_m034_prop_greenhouse_2x1() -> Image.Image:
    """32x16 Grounded rooftop glass conservatory / florist greenhouse skylight with greenery inside."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("steel", 0)
    st_lo = rc("steel", 2)
    st_mid = rc("steel", 4)
    st_hi = rc("steel", 6)
    gl_dk = rc("glass", 1)
    gl_mid = rc("glass", 3)
    gl_hi = rc("glass", 5)
    gl_sp = rc("glass", 6)
    fg_lo = rc("foliage", 2)
    fg_mid = rc("foliage", 4)
    fg_hi = rc("foliage", 5)
    br_lo = rc("brick", 2)
    br_mid = rc("brick", 3)

    # Grounded low brick-and-steel rooftop curb base (y=12..15)
    _fill(im, 2, 12, 30, 16, st_out)
    _fill(im, 3, 13, 29, 15, br_mid)
    _fill(im, 3, 14, 29, 15, br_lo)
    _fill(im, 3, 12, 29, 13, st_hi)

    # Angled 3/4 glass conservatory pitched roof & side glazing (x=3..29, y=3..12)
    _fill(im, 5, 2, 27, 4, st_out)
    _fill(im, 6, 3, 26, 4, st_hi)    # top steel ridge bar
    _fill(im, 3, 4, 29, 12, st_out)
    _fill(im, 4, 4, 28, 12, gl_mid)
    _fill(im, 4, 4, 28, 6, gl_hi)    # sunlit upper glass roof slope

    # Lush green potted foliage visible inside the greenhouse panes (y=8..11)
    for gx in (6, 11, 16, 21, 25):
        _fill(im, gx, 9, gx + 3, 12, fg_lo)
        _fill(im, gx, 8, gx + 2, 11, fg_mid)
        _set(im, gx, 8, fg_hi)
        _set(im, gx + 1, 9, fg_hi)

    # Crisp steel mullion glazing ribs & glass specular reflections
    for mx in (9, 15, 21):
        _fill(im, mx, 3, mx + 1, 12, st_out)
        _fill(im, mx + 1, 4, mx + 2, 12, st_mid)
    for sx in (5, 12, 18, 24):
        _set(im, sx, 5, gl_sp)
        _set(im, sx + 1, 6, gl_hi)
    _fill(im, 4, 7, 28, 8, st_lo)    # horizontal eave transoms
    _set(im, 4, 7, gl_dk)
    return im


def build_bespoke_parts() -> list[Path]:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    builders = {
        "m034_sign_bodega_2x1": make_m034_sign_bodega_2x1,
        "m034_sign_pizza_2x1": make_m034_sign_pizza_2x1,
        "m034_sign_pub_2x1": make_m034_sign_pub_2x1,
        "m034_awning_bodega_2x1": make_m034_awning_bodega_2x1,
        "m034_prop_barber_pole_1x1": make_m034_prop_barber_pole_1x1,
        "m034_prop_greenhouse_2x1": make_m034_prop_greenhouse_2x1,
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
# 20 Distinct American Main Street Brick Shops, Bodegas & Neighborhood Spots
# ---------------------------------------------------------------------------

def make_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. NYC corner bodega with green/red awning (6x6)
    buildings.append({
        "id": "m034_us_corner_bodega",
        "nameKo": "뉴욕 코너 보데가",
        "nameEn": "NYC Corner Bodega",
        "category": "commercial",
        "style": "us",
        "interior": "shop",
        "width": 6,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
        "tags": ["보데가", "코너마켓", "뉴욕상가", "식료품점", "편의점", "bodega", "corner-store", "grocery", "nyc"],
        "stamps": [
            deck("us_deck_tar", 0, 0, 6, 2),
            stamp("us_prop_hvac", 1, 0),
            stamp("us_prop_antenna", 4, 0),
            *wall_rows("us_wall_brownstone", 0, 2, 6, 6, last_is_gf=True),
            stamp("us_win_sash_lit", 1, 2),
            stamp("us_win_sash", 3, 2),
            stamp("us_win_sash_lit", 4, 2),
            stamp("m034_sign_bodega_2x1", 2, 3),
            stamp("us_win_sash_lit", 1, 3),
            stamp("m034_awning_bodega_2x1", 1, 4),
            stamp("us_awning_green_2x1", 3, 4),
            stamp("us_door_lobby_2x1", 1, 5),
            stamp("us_win_shop_2x1", 3, 5),
        ],
    })

    # 2. Slice-shop brick pizzeria (5x6)
    buildings.append({
        "id": "m034_us_brick_pizzeria",
        "nameKo": "뉴욕 브릭 피제리아",
        "nameEn": "NYC Slice-Shop Brick Pizzeria",
        "category": "commercial",
        "style": "us",
        "interior": "restaurant",
        "width": 5,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 1, "h": 1}],
        "tags": ["피제리아", "피자가게", "슬라이스피자", "벽돌상가", "pizzeria", "pizza", "slice-shop", "brick"],
        "stamps": [
            deck("us_deck_tar", 0, 0, 5, 2),
            stamp("us_prop_chimney", 1, 0),
            stamp("us_prop_hvac", 3, 0),
            *wall_rows("us_wall_brownstone", 0, 2, 6, 5, last_is_gf=True),
            stamp("us_win_arched", 1, 2),
            stamp("us_win_arched", 3, 2),
            stamp("m034_sign_pizza_2x1", 1, 3),
            stamp("us_win_sash_lit", 3, 3),
            stamp("us_awning_red_2x1", 2, 4),
            stamp("us_door_porch_1x1", 1, 5),
            stamp("us_win_shop_2x1", 2, 5),
        ],
    })

    # 3. Classic Jewish/NY deli (7x6)
    buildings.append({
        "id": "m034_us_ny_deli",
        "nameKo": "클래식 뉴욕 델리",
        "nameEn": "Classic NY Deli & Sandwich Shop",
        "category": "commercial",
        "style": "us",
        "interior": "restaurant",
        "width": 7,
        "height": 6,
        "doorEvents": [{"x": 4, "y": 5, "w": 2, "h": 1}],
        "tags": ["델리", "샌드위치", "뉴욕델리", "식당", "deli", "jewish-deli", "sandwich-shop", "nyc"],
        "stamps": [
            deck("us_deck_conc", 0, 0, 7, 2),
            stamp("us_prop_hvac", 1, 0),
            stamp("us_prop_water_tower_2x2", 4, 0),
            *wall_rows("us_wall_artdeco", 0, 2, 6, 7, last_is_gf=True),
            stamp("us_win_sash", 1, 2),
            stamp("us_win_sash_lit", 3, 2),
            stamp("us_win_sash", 5, 2),
            stamp("m034_sign_bodega_2x1", 1, 3),
            stamp("us_sign_diner_2x1", 4, 3),
            stamp("us_awning_blue_2x1", 1, 4),
            stamp("us_awning_blue_2x1", 4, 4),
            stamp("us_win_shop_2x1", 1, 5),
            stamp("us_door_diner_2x1", 4, 5),
        ],
    })

    # 4. Main Street red-brick hardware store (8x6)
    buildings.append({
        "id": "m034_us_hardware_store",
        "nameKo": "메인스트리트 철물점",
        "nameEn": "Main Street Brick Hardware Store",
        "category": "commercial",
        "style": "us",
        "interior": "shop",
        "width": 8,
        "height": 6,
        "doorEvents": [{"x": 3, "y": 5, "w": 2, "h": 1}],
        "tags": ["철물점", "공구상", "메인스트리트", "벽돌상가", "hardware", "hardware-store", "mainstreet"],
        "stamps": [
            deck("us_deck_tar", 0, 0, 8, 2),
            stamp("us_prop_skylight_2x1", 2, 0),
            stamp("us_prop_hvac", 5, 0),
            stamp("us_prop_chimney", 6, 0),
            *wall_rows("us_wall_brownstone", 0, 2, 6, 8, last_is_gf=True),
            stamp("us_win_sash", 1, 2),
            stamp("us_win_sash", 3, 2),
            stamp("us_win_sash", 4, 2),
            stamp("us_win_sash", 6, 2),
            stamp("us_win_sash_lit", 1, 3),
            stamp("m034_sign_pub_2x1", 3, 3),
            stamp("us_win_sash_lit", 6, 3),
            stamp("us_awning_red_2x1", 1, 4),
            stamp("us_awning_red_2x1", 5, 4),
            stamp("us_win_shop_2x1", 1, 5),
            stamp("us_door_lobby_2x1", 3, 5),
            stamp("us_win_shop_2x1", 5, 5),
        ],
    })

    # 5. Neighborhood barbershop (5x5)
    buildings.append({
        "id": "m034_us_barbershop",
        "nameKo": "동네 바버샵",
        "nameEn": "Neighborhood Brick Barbershop",
        "category": "commercial",
        "style": "us",
        "interior": "shop",
        "width": 5,
        "height": 5,
        "doorEvents": [{"x": 1, "y": 4, "w": 1, "h": 1}],
        "tags": ["바버샵", "이발소", "메인스트리트", "근린상가", "barbershop", "barber", "mainstreet"],
        "stamps": [
            *sloped_roof("us_roof_shingle", 0, 0, 5, rows=2),
            *wall_rows("us_wall_brownstone", 0, 2, 5, 5, last_is_gf=True),
            stamp("us_win_sash_lit", 1, 2),
            stamp("us_win_sash_lit", 3, 2),
            stamp("m034_prop_barber_pole_1x1", 1, 3),
            stamp("us_awning_red_2x1", 2, 3),
            stamp("us_door_porch_1x1", 1, 4),
            stamp("us_win_shop_2x1", 2, 4),
        ],
    })

    # 6. Indie bookstore & coffeehouse (7x7)
    buildings.append({
        "id": "m034_us_bookstore_cafe",
        "nameKo": "독립 서점·커피하우스",
        "nameEn": "Indie Bookstore & Coffeehouse",
        "category": "commercial",
        "style": "us",
        "interior": "cafe",
        "width": 7,
        "height": 7,
        "doorEvents": [{"x": 4, "y": 6, "w": 2, "h": 1}],
        "tags": ["서점", "북카페", "커피하우스", "독립서점", "bookstore", "coffeehouse", "cafe", "indie"],
        "stamps": [
            deck("us_deck_tar", 0, 0, 7, 2),
            stamp("m034_prop_greenhouse_2x1", 1, 0),
            stamp("us_prop_chimney", 5, 0),
            *wall_rows("us_wall_brownstone", 0, 2, 7, 7, last_is_gf=True),
            stamp("us_win_arched", 1, 2),
            stamp("us_win_arched", 3, 2),
            stamp("us_win_arched", 5, 2),
            stamp("us_win_bay_2x1", 1, 3),
            stamp("us_win_sash_lit", 4, 3),
            stamp("us_win_sash_lit", 5, 3),
            stamp("m034_sign_pub_2x1", 2, 4),
            stamp("us_win_sash_lit", 5, 4),
            stamp("us_awning_green_2x1", 1, 5),
            stamp("us_awning_green_2x1", 4, 5),
            stamp("us_win_shop_2x1", 1, 6),
            stamp("us_door_stoop_2x1", 4, 6),
        ],
    })

    # 7. Blues & jazz brick bar (6x7)
    buildings.append({
        "id": "m034_us_jazz_bar",
        "nameKo": "블루스·재즈 브릭 바",
        "nameEn": "Blues & Jazz Brick Bar",
        "category": "commercial",
        "style": "us",
        "interior": "pub",
        "width": 6,
        "height": 7,
        "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}],
        "tags": ["재즈바", "블루스바", "라이브클럽", "바", "jazz-bar", "blues", "club", "nightlife"],
        "stamps": [
            deck("us_deck_tar", 0, 0, 6, 2),
            stamp("us_prop_hvac", 1, 0),
            stamp("us_prop_water_tower_2x2", 3, 0),
            *wall_rows("us_wall_brownstone", 0, 2, 7, 6, last_is_gf=True),
            stamp("us_win_arched", 1, 2),
            stamp("us_prop_fire_escape_1x2", 2, 2),
            stamp("us_win_arched", 4, 2),
            stamp("us_win_sash_lit", 1, 3),
            stamp("us_win_sash_lit", 4, 3),
            stamp("m034_sign_pub_2x1", 1, 4),
            stamp("us_sign_motel_1x2", 4, 4),
            stamp("us_awning_blue_2x1", 1, 5),
            stamp("us_door_lobby_2x1", 1, 6),
            stamp("us_win_sash_lit", 3, 6),
            stamp("us_win_sash_lit", 4, 6),
        ],
    })

    # 8. Sports tavern & grill (8x7)
    buildings.append({
        "id": "m034_us_sports_tavern",
        "nameKo": "스포츠 태번·그릴",
        "nameEn": "Sports Tavern & Grill",
        "category": "commercial",
        "style": "us",
        "interior": "pub",
        "width": 8,
        "height": 7,
        "doorEvents": [{"x": 4, "y": 6, "w": 2, "h": 1}],
        "tags": ["스포츠바", "태번", "그릴", "펍", "sports-bar", "tavern", "grill", "pub"],
        "stamps": [
            deck("us_deck_metal", 0, 0, 8, 2),
            stamp("gl_prop_sat_dish", 1, 0),
            stamp("us_prop_hvac", 3, 0),
            stamp("us_prop_penthouse_2x2", 5, 0),
            *wall_rows("us_wall_brownstone", 0, 2, 7, 8, last_is_gf=True),
            stamp("us_win_sash_lit", 1, 2),
            stamp("us_win_sash", 3, 2),
            stamp("us_win_sash", 4, 2),
            stamp("us_win_sash_lit", 6, 2),
            stamp("us_win_bay_2x1", 1, 3),
            stamp("us_win_bay_2x1", 5, 3),
            stamp("us_sign_diner_2x1", 1, 4),
            stamp("m034_sign_pub_2x1", 4, 4),
            stamp("us_sign_motel_1x2", 6, 4),
            stamp("us_awning_red_2x1", 1, 5),
            stamp("us_awning_red_2x1", 4, 5),
            stamp("us_win_shop_2x1", 1, 6),
            stamp("us_door_diner_2x1", 4, 6),
        ],
    })

    # 9. Corner pharmacy & soda fountain (7x6)
    buildings.append({
        "id": "m034_us_corner_pharmacy",
        "nameKo": "코너 약국·소다파운틴",
        "nameEn": "Corner Pharmacy & Soda Fountain",
        "category": "commercial",
        "style": "us",
        "interior": "shop",
        "width": 7,
        "height": 6,
        "doorEvents": [{"x": 4, "y": 5, "w": 2, "h": 1}],
        "tags": ["약국", "드러그스토어", "소다파운틴", "메인스트리트", "pharmacy", "drugstore", "soda-fountain"],
        "stamps": [
            deck("us_deck_conc", 0, 0, 7, 2),
            stamp("us_prop_skylight_2x1", 2, 0),
            stamp("us_prop_hvac", 5, 0),
            *wall_rows("us_wall_clapboard", 0, 2, 6, 7, last_is_gf=True),
            stamp("us_win_sash", 1, 2),
            stamp("us_win_sash_lit", 3, 2),
            stamp("us_win_sash", 5, 2),
            stamp("gl_sign_hospital_1x1", 1, 3),
            stamp("us_sign_diner_2x1", 3, 3),
            stamp("us_awning_blue_2x1", 1, 4),
            stamp("us_awning_red_2x1", 4, 4),
            stamp("us_win_shop_2x1", 1, 5),
            stamp("us_door_diner_2x1", 4, 5),
        ],
    })

    # 10. Vintage vinyl & comic shop (6x6)
    buildings.append({
        "id": "m034_us_vinyl_comic_shop",
        "nameKo": "빈티지 바이닐·코믹샵",
        "nameEn": "Vintage Vinyl & Comic Shop",
        "category": "commercial",
        "style": "us",
        "interior": "shop",
        "width": 6,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
        "tags": ["레코드샵", "바이닐", "코믹샵", "만화방", "음반점", "vinyl", "record-store", "comic-shop"],
        "stamps": [
            deck("us_deck_metal", 0, 0, 6, 2),
            stamp("us_prop_antenna", 1, 0),
            stamp("us_prop_skylight_2x1", 3, 0),
            *wall_rows("us_wall_suburb_blue", 0, 2, 6, 6, last_is_gf=True),
            *[stamp("us_win_ribbon", gx, 2) for gx in range(1, 5)],
            stamp("us_sign_diner_2x1", 1, 3),
            stamp("us_sign_motel_1x2", 4, 3),
            stamp("m034_awning_bodega_2x1", 1, 4),
            stamp("us_door_lobby_2x1", 1, 5),
            stamp("us_win_shop_2x1", 3, 5),
        ],
    })

    # 11. Bakery & bagel shop (6x7, 3-row red sloped roof with grounded slope chimney)
    buildings.append({
        "id": "m034_us_bakery_bagel",
        "nameKo": "베이커리·베이글 샵",
        "nameEn": "NY Bakery & Bagel Shop",
        "category": "commercial",
        "style": "us",
        "interior": "cafe",
        "width": 6,
        "height": 7,
        "doorEvents": [{"x": 3, "y": 6, "w": 2, "h": 1}],
        "tags": ["베이커리", "베이글", "빵집", "카페", "bakery", "bagel", "pastry", "nyc"],
        "stamps": [
            *sloped_roof("us_roof_red", 0, 0, 6, rows=3),
            stamp("us_prop_chimney", 4, 1),
            *wall_rows("us_wall_brownstone", 0, 3, 7, 6, last_is_gf=True),
            stamp("us_win_sash_lit", 1, 3),
            stamp("us_win_sash_lit", 3, 3),
            stamp("us_win_sash_lit", 4, 3),
            stamp("m034_sign_bodega_2x1", 2, 4),
            stamp("us_awning_red_2x1", 1, 5),
            stamp("us_awning_red_2x1", 3, 5),
            stamp("us_win_shop_2x1", 1, 6),
            stamp("us_door_lobby_2x1", 3, 6),
        ],
    })

    # 12. Neighborhood laundromat (7x5)
    buildings.append({
        "id": "m034_us_laundromat",
        "nameKo": "동네 코인 런드로맷",
        "nameEn": "Neighborhood Coin Laundromat",
        "category": "commercial",
        "style": "us",
        "interior": "shop",
        "width": 7,
        "height": 5,
        "doorEvents": [{"x": 3, "y": 4, "w": 2, "h": 1}],
        "tags": ["런드로맷", "코인빨래방", "세탁소", "근린상가", "laundromat", "laundry", "coin-laundry"],
        "stamps": [
            deck("us_deck_metal", 0, 0, 7, 2),
            stamp("us_prop_hvac", 1, 0),
            stamp("us_prop_hvac", 3, 0),
            stamp("us_prop_chimney", 5, 0),
            *wall_rows("us_wall_diner", 0, 2, 5, 7, last_is_gf=True),
            stamp("us_win_ribbon", 1, 2),
            stamp("us_sign_diner_2x1", 2, 2),
            stamp("us_win_ribbon", 5, 2),
            stamp("us_awning_blue_2x1", 1, 3),
            stamp("us_awning_blue_2x1", 4, 3),
            stamp("us_win_shop_2x1", 1, 4),
            stamp("us_door_diner_2x1", 3, 4),
            stamp("us_win_ribbon", 5, 4),
        ],
    })

    # 13. Florist & greenhouse shop (7x6)
    buildings.append({
        "id": "m034_us_florist_greenhouse",
        "nameKo": "플로리스트·온실 상점",
        "nameEn": "Florist & Greenhouse Shop",
        "category": "commercial",
        "style": "us",
        "interior": "shop",
        "width": 7,
        "height": 6,
        "doorEvents": [{"x": 4, "y": 5, "w": 2, "h": 1}],
        "tags": ["꽃집", "플로리스트", "온실", "화원", "florist", "flower-shop", "greenhouse"],
        "stamps": [
            deck("us_deck_conc", 0, 0, 7, 2),
            stamp("m034_prop_greenhouse_2x1", 1, 0),
            stamp("m034_prop_greenhouse_2x1", 4, 0),
            *wall_rows("us_wall_clapboard", 0, 2, 6, 7, last_is_gf=True),
            stamp("us_win_bay_2x1", 1, 2),
            stamp("us_win_bay_2x1", 4, 2),
            stamp("m034_sign_pub_2x1", 2, 3),
            stamp("us_awning_green_2x1", 1, 4),
            stamp("us_awning_green_2x1", 4, 4),
            stamp("us_win_shop_2x1", 1, 5),
            stamp("us_door_lobby_2x1", 4, 5),
        ],
    })

    # 14. Irish-American brick pub (7x7)
    buildings.append({
        "id": "m034_us_irish_pub",
        "nameKo": "아이리시 아메리칸 펍",
        "nameEn": "Irish-American Brick Pub",
        "category": "commercial",
        "style": "us",
        "interior": "pub",
        "width": 7,
        "height": 7,
        "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}],
        "tags": ["아이리시펍", "펍", "브릭펍", "호프", "irish-pub", "pub", "tavern", "brick"],
        "stamps": [
            *sloped_roof("us_roof_slate", 0, 0, 7, rows=2),
            *wall_rows("us_wall_brownstone", 0, 2, 7, 7, last_is_gf=True),
            stamp("us_win_arched", 1, 2),
            stamp("us_win_arched", 3, 2),
            stamp("us_win_arched", 5, 2),
            stamp("us_win_sash_lit", 1, 3),
            stamp("us_win_sash_lit", 3, 3),
            stamp("us_win_sash_lit", 5, 3),
            stamp("m034_sign_pub_2x1", 1, 4),
            stamp("m034_sign_pub_2x1", 4, 4),
            stamp("us_awning_green_2x1", 1, 5),
            stamp("us_awning_green_2x1", 4, 5),
            stamp("us_door_stoop_2x1", 1, 6),
            stamp("us_win_shop_2x1", 4, 6),
        ],
    })

    # 15. Tailor & dry cleaner (5x6)
    buildings.append({
        "id": "m034_us_tailor_cleaner",
        "nameKo": "테일러·드라이클리너",
        "nameEn": "Neighborhood Tailor & Dry Cleaner",
        "category": "commercial",
        "style": "us",
        "interior": "shop",
        "width": 5,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 1, "h": 1}],
        "tags": ["양복점", "테일러", "드라이클리닝", "세탁소", "tailor", "dry-cleaner", "mainstreet"],
        "stamps": [
            deck("us_deck_conc", 0, 0, 5, 2),
            stamp("us_prop_hvac", 1, 0),
            stamp("us_prop_chimney", 3, 0),
            *wall_rows("us_wall_artdeco", 0, 2, 6, 5, last_is_gf=True),
            stamp("us_win_sash", 1, 2),
            stamp("us_win_sash", 3, 2),
            stamp("m034_sign_pub_2x1", 1, 3),
            stamp("us_win_sash_lit", 3, 3),
            stamp("us_awning_blue_2x1", 2, 4),
            stamp("us_door_porch_1x1", 1, 5),
            stamp("us_win_shop_2x1", 2, 5),
        ],
    })

    # 16. Small-town brick bank (8x7)
    buildings.append({
        "id": "m034_us_smalltown_bank",
        "nameKo": "스몰타운 브릭 은행",
        "nameEn": "Small-Town Brick & Limestone Bank",
        "category": "civic",
        "style": "us",
        "interior": "office",
        "width": 8,
        "height": 7,
        "doorEvents": [{"x": 3, "y": 6, "w": 2, "h": 1}],
        "tags": ["은행", "스몰타운", "벽돌은행", "메인스트리트", "금융", "bank", "small-town", "civic"],
        "stamps": [
            deck("us_deck_conc", 0, 0, 8, 2),
            stamp("us_prop_hvac", 1, 0),
            stamp("us_prop_skylight_2x1", 3, 0),
            stamp("us_prop_hvac", 6, 0),
            *wall_rows("us_wall_brownstone", 0, 2, 4, 8, last_is_gf=False),
            *wall_rows("us_wall_artdeco", 0, 4, 7, 8, last_is_gf=True),
            stamp("us_win_arched", 1, 2),
            stamp("us_win_arched", 3, 2),
            stamp("us_win_arched", 4, 2),
            stamp("us_win_arched", 6, 2),
            stamp("us_win_arched", 1, 3),
            stamp("us_win_bay_2x1", 3, 3),
            stamp("us_win_arched", 6, 3),
            stamp("us_win_sash", 1, 4),
            stamp("gl_sign_civic_2x1", 3, 4),
            stamp("us_win_sash", 6, 4),
            stamp("us_win_arched", 1, 5),
            stamp("us_win_arched", 6, 5),
            stamp("us_win_shop_2x1", 1, 6),
            stamp("gl_door_civic_2x1", 3, 6),
            stamp("us_win_shop_2x1", 5, 6),
        ],
    })

    # 17. Antique & thrift emporium (8x7, stepped brick hall + clapboard annex)
    buildings.append({
        "id": "m034_us_antique_thrift",
        "nameKo": "앤티크·빈티지 잡화점",
        "nameEn": "Antique & Thrift Emporium",
        "category": "commercial",
        "style": "us",
        "interior": "shop",
        "width": 8,
        "height": 7,
        "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}],
        "tags": ["앤티크", "빈티지샵", "구제샵", "잡화점", "antique", "thrift", "emporium", "vintage"],
        "stamps": [
            # Main 5x7 brick pitched-roof shop (x=0..4, y=0..6)
            *sloped_roof("us_roof_shingle", 0, 0, 5, rows=2),
            *wall_rows("us_wall_brownstone", 0, 2, 7, 5, last_is_gf=True),
            stamp("us_win_sash_lit", 1, 2),
            stamp("us_win_sash_lit", 3, 2),
            stamp("us_win_bay_2x1", 1, 3),
            stamp("m034_sign_pub_2x1", 1, 4),
            stamp("us_awning_green_2x1", 1, 5),
            stamp("us_door_stoop_2x1", 1, 6),
            stamp("us_win_sash_lit", 3, 6),
            # Setback 3x6 clapboard thrift annex (x=5..7, y=1..6)
            deck("us_deck_tar", 5, 1, 3, 2),
            stamp("us_prop_chimney", 6, 1),
            *wall_rows("us_wall_clapboard", 5, 3, 7, 3, last_is_gf=True),
            stamp("us_win_arched", 6, 3),
            stamp("us_win_sash_lit", 6, 4),
            stamp("us_awning_red_2x1", 5, 5),
            stamp("us_win_shop_2x1", 5, 6),
        ],
    })

    # 18. Taco & craft-beer corner shop (7x6)
    buildings.append({
        "id": "m034_us_taco_craftbeer",
        "nameKo": "타코·크래프트비어 샵",
        "nameEn": "Taco & Craft-Beer Corner Shop",
        "category": "commercial",
        "style": "us",
        "interior": "restaurant",
        "width": 7,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
        "tags": ["타코", "수제맥주", "크래프트비어", "코너샵", "taco", "craft-beer", "taqueria", "taproom"],
        "stamps": [
            deck("us_deck_tar", 0, 0, 7, 2),
            stamp("us_prop_hvac", 1, 0),
            stamp("m034_prop_greenhouse_2x1", 3, 0),
            *wall_rows("us_wall_brownstone", 0, 2, 6, 7, last_is_gf=True),
            *[stamp("us_win_ribbon", gx, 2) for gx in range(1, 6)],
            stamp("m034_sign_pizza_2x1", 1, 3),
            stamp("m034_sign_bodega_2x1", 4, 3),
            stamp("m034_awning_bodega_2x1", 1, 4),
            stamp("us_awning_red_2x1", 4, 4),
            stamp("us_door_diner_2x1", 1, 5),
            stamp("us_win_shop_2x1", 4, 5),
        ],
    })

    # 19. 2F Main Street arcade row (10x7, 3 attached Main Street brick & limestone shops)
    buildings.append({
        "id": "m034_us_mainstreet_arcade_row",
        "nameKo": "2층 메인스트리트 아케이드 상가",
        "nameEn": "2F Main Street Brick Arcade Row",
        "category": "commercial",
        "style": "us",
        "interior": "shop",
        "width": 10,
        "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 2, "h": 1},
            {"x": 7, "y": 6, "w": 2, "h": 1},
        ],
        "tags": ["메인스트리트", "아케이드", "연립상가", "상점가", "arcade-row", "mainstreet", "brick-row"],
        "stamps": [
            # Left brick bay (x=0..3)
            deck("us_deck_tar", 0, 0, 4, 2),
            stamp("us_prop_water_tower_2x2", 1, 0),
            *wall_rows("us_wall_brownstone", 0, 2, 7, 4, last_is_gf=True),
            # Center Art-Deco limestone bay (x=4..6)
            deck("us_deck_conc", 4, 0, 3, 2),
            stamp("us_prop_skylight_2x1", 4, 0),
            *wall_rows("us_wall_artdeco", 4, 2, 7, 3, last_is_gf=True),
            # Right brick bay (x=7..9)
            deck("us_deck_tar", 7, 0, 3, 2),
            stamp("us_prop_hvac", 8, 0),
            *wall_rows("us_wall_brownstone", 7, 2, 7, 3, last_is_gf=True),
            # Upper-floor windows & iron fire escape
            stamp("us_win_arched", 1, 2),
            stamp("us_win_arched", 2, 2),
            stamp("us_win_sash_lit", 5, 2),
            stamp("us_win_arched", 8, 2),
            stamp("us_win_sash_lit", 1, 3),
            stamp("us_win_sash_lit", 2, 3),
            stamp("us_prop_fire_escape_1x2", 3, 2),
            stamp("us_win_sash_lit", 5, 3),
            stamp("us_win_sash_lit", 8, 3),
            # 3-storefront fascia signs, awnings & flush doors
            stamp("m034_sign_pizza_2x1", 1, 4),
            stamp("m034_sign_pub_2x1", 4, 4),
            stamp("m034_sign_bodega_2x1", 7, 4),
            stamp("us_awning_red_2x1", 1, 5),
            stamp("us_awning_green_2x1", 4, 5),
            stamp("m034_awning_bodega_2x1", 7, 5),
            stamp("us_door_lobby_2x1", 1, 6),
            stamp("us_win_shop_2x1", 4, 6),
            stamp("us_door_diner_2x1", 7, 6),
        ],
    })

    # 20. Grand brick corner emporium (11x10, 4F brick corner flagship + 3F limestone annex)
    buildings.append({
        "id": "m034_us_grand_brick_emporium",
        "nameKo": "그랜드 브릭 코너 엠포리엄",
        "nameEn": "Grand Brick Corner Emporium",
        "category": "commercial",
        "style": "us",
        "interior": "shop",
        "width": 11,
        "height": 10,
        "doorEvents": [
            {"x": 3, "y": 9, "w": 2, "h": 1},
            {"x": 9, "y": 9, "w": 1, "h": 1},
        ],
        "tags": ["엠포리엄", "백화점", "코너빌딩", "대형상가", "메인스트리트", "emporium", "flagship", "corner-building"],
        "stamps": [
            # Main 4F brick corner flagship block (8x10 at x=0..7, y=0..9)
            deck("us_deck_tar", 0, 0, 8, 2),
            stamp("us_prop_water_tower_2x2", 1, 0),
            stamp("m034_prop_greenhouse_2x1", 3, 0),
            stamp("us_prop_penthouse_2x2", 5, 0),
            *wall_rows("us_wall_brownstone", 0, 2, 9, 8, last_is_gf=False),
            wall_row("us_wall_artdeco", 0, 9, 8, gf=True),
            # Upper architectural bays + iron fire escape
            stamp("us_win_arched", 1, 2),
            stamp("us_win_arched", 3, 2),
            stamp("us_win_arched", 4, 2),
            stamp("us_win_arched", 6, 2),
            stamp("us_win_sash_lit", 1, 3),
            stamp("us_win_sash_lit", 3, 3),
            stamp("us_win_sash_lit", 4, 3),
            stamp("us_win_sash_lit", 6, 3),
            stamp("us_win_bay_2x1", 1, 4),
            stamp("us_prop_fire_escape_1x2", 3, 4),
            stamp("us_win_bay_2x1", 5, 4),
            stamp("us_win_sash_lit", 1, 5),
            stamp("us_win_sash", 2, 5),
            stamp("us_win_sash", 5, 5),
            stamp("us_win_sash_lit", 6, 5),
            stamp("m034_sign_pub_2x1", 1, 6),
            stamp("gl_sign_civic_2x1", 3, 6),
            stamp("m034_sign_bodega_2x1", 5, 6),
            stamp("us_win_shop_2x1", 1, 7),
            stamp("us_win_bay_2x1", 3, 7),
            stamp("us_win_shop_2x1", 5, 7),
            stamp("us_awning_green_2x1", 1, 8),
            stamp("m034_awning_bodega_2x1", 3, 8),
            stamp("us_awning_red_2x1", 5, 8),
            stamp("us_win_shop_2x1", 1, 9),
            stamp("us_door_lobby_2x1", 3, 9),
            stamp("us_win_shop_2x1", 5, 9),
            # Right 3F setback limestone coffee & gallery wing (3x8 at x=8..10, y=2..9)
            deck("us_deck_conc", 8, 2, 3, 2),
            stamp("us_prop_hvac", 9, 2),
            *wall_rows("us_wall_artdeco", 8, 4, 10, 3, last_is_gf=True),
            stamp("us_win_arched", 9, 4),
            stamp("us_win_sash_lit", 9, 5),
            stamp("us_sign_motel_1x2", 9, 6),
            stamp("us_awning_blue_2x1", 8, 8),
            stamp("us_door_porch_1x1", 9, 9),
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
