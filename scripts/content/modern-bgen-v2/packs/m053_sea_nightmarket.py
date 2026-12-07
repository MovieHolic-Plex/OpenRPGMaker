"""Pack m053 (`m053_sea_nightmarket`) — 20 Distinct Southeast Asian Night-Market, Street-Food & Tropical Commercial Buildings.

Region: `sea` (Southeast Asia) · Pack Code: `m053` · Global Modern 2,000 (`modern_city`).

Generates:
  1. 6 bespoke verified 16px modular parts (`m053_*`) in:
       tiledata/modern-city/global2000/packs/m053_sea_nightmarket/parts/
  2. 20 distinct Bangkok / Chiang Mai / Kuala Lumpur night-market, street-food &
     tropical commercial buildings (widths 5..12, heights 5..10) compiled to true
     2-layer RPG Maker tiles + contact sheet + manifest in:
       tiledata/modern-city/global2000/packs/m053_sea_nightmarket/

Strict guarantees:
  - Locked `fable-city.json` palette (pv=0, av=0, #000000=0px, pixelDiff=0)
  - >= 2 roof rows on every building and wing
  - Grounded props only on solid roof/wall cells, zero floating parts (8-conn gate)
  - Flush bottom-row `doorEvents`, zero opening overlaps

Run:
    PYTHONPATH=harness/building-gen python3 scripts/content/modern-bgen-v2/packs/m053_sea_nightmarket.py
"""
from __future__ import annotations

import sys
from collections import deque
from pathlib import Path
from typing import Any

import numpy as np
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

PACK_ID = "m053_sea_nightmarket"
PACK_CODE = "m053"
REGION = "sea"
PACK_TITLE = "동남아 야시장·스트리트푸드 상가 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# Single-Component Sanity Gate for Bespoke Parts
# ---------------------------------------------------------------------------

def _check_single_component(im: Image.Image, pid: str) -> None:
    arr = np.asarray(im.convert("RGBA"))
    mask = arr[:, :, 3] == 255
    h, w = mask.shape
    visited = np.zeros((h, w), dtype=np.bool_)
    comps = 0
    for sy in range(h):
        for sx in range(w):
            if not mask[sy, sx] or visited[sy, sx]:
                continue
            comps += 1
            q = deque([(sy, sx)])
            visited[sy, sx] = True
            while q:
                y, x = q.popleft()
                for dy in (-1, 0, 1):
                    ny = y + dy
                    if ny < 0 or ny >= h:
                        continue
                    for dx in (-1, 0, 1):
                        if dy == 0 and dx == 0:
                            continue
                        nx = x + dx
                        if 0 <= nx < w and mask[ny, nx] and not visited[ny, nx]:
                            visited[ny, nx] = True
                            q.append((ny, nx))
    assert comps == 1, f"{pid}: expected 1 8-connected component, got {comps}"


# ---------------------------------------------------------------------------
# 6 Bespoke Southeast Asian Night-Market & Street-Food Modular Parts (`m053_*`)
# ---------------------------------------------------------------------------

def make_m053_sign_neon_night_2x1() -> Image.Image:
    """32x16 Vibrant Bangkok/Khao San neon pink & tropical cyan night-market signboard."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    nv_out, nv_dk = rc("navy", 0), rc("navy", 1)
    pk_md, pk_hi, pk_top = rc("pink", 3), rc("pink", 4), rc("pink", 5)
    tl_md, tl_hi, tl_top = rc("teal", 3), rc("teal", 4), rc("teal", 5)
    yl_hi, yl_top = rc("yellow", 4), rc("yellow", 5)
    or_hi = rc("orange", 4)
    st_out, st_hi = rc("steel", 1), rc("steel", 5)

    # Twin top steel mounting brackets connected directly into frame
    _fill(im, 5, 1, 7, 3, st_out)
    _set(im, 5, 1, st_hi)
    _fill(im, 25, 1, 27, 3, st_out)
    _set(im, 25, 1, st_hi)

    # Neon-tubed dark-indigo housing with bright pink-and-cyan perimeter tube
    _fill(im, 1, 2, 31, 14, nv_out)
    _fill(im, 2, 3, 30, 13, pk_hi)
    _fill(im, 2, 3, 16, 4, pk_top)
    _fill(im, 16, 3, 30, 4, tl_top)
    _fill(im, 2, 12, 30, 13, tl_hi)
    _fill(im, 3, 4, 29, 12, nv_dk)

    # Left glowing tropical chili/wok bowl crest (x=4..11, y=5..11)
    _fill(im, 5, 8, 10, 11, or_hi)
    _fill(im, 6, 9, 9, 11, yl_hi)
    _set(im, 4, 8, yl_top)   # wok handle left
    _set(im, 10, 8, yl_top)  # wok handle right
    # Rising neon steam / flame arcs
    _set(im, 6, 6, pk_top)
    _set(im, 7, 5, yl_top)
    _set(im, 8, 6, tl_top)
    _set(im, 7, 7, or_hi)
    _set(im, 8, 7, yl_hi)

    # Right luminous Thai-style script neon bars (x=13..27, y=5..11)
    for idx, gx in enumerate((13, 18, 23)):
        bar_col = yl_top if idx == 0 else (tl_top if idx == 1 else pk_top)
        mid_col = yl_hi if idx == 0 else (tl_hi if idx == 1 else pk_hi)
        _fill(im, gx, 5, gx + 4, 6, bar_col)
        _fill(im, gx, 6, gx + 1, 11, mid_col)
        _fill(im, gx + 3, 6, gx + 4, 11, bar_col)
        _fill(im, gx + 1, 8, gx + 3, 9, mid_col)
        if idx == 1:
            _fill(im, gx, 10, gx + 4, 11, tl_md)
        else:
            _set(im, gx + 2, 10, bar_col)

    # Subtle bottom frame underside shadow
    _fill(im, 2, 14, 30, 15, nv_out)
    return im


def make_m053_sign_thai_vert_1x2() -> Image.Image:
    """16x32 Vertical neon-gold & magenta Bangkok/KL street blade sign with wall brackets."""
    im = Image.new("RGBA", (16, 32), TRANSPARENT)
    st_lo, st_hi = rc("steel", 1), rc("steel", 5)
    pk_out, pk_dk, pk_md, pk_hi, pk_top = (
        rc("pink", 0), rc("pink", 1), rc("pink", 2), rc("pink", 4), rc("pink", 5)
    )
    yl_md, yl_hi, yl_top = rc("yellow", 3), rc("yellow", 4), rc("yellow", 5)
    tl_hi, tl_top = rc("teal", 4), rc("teal", 5)
    or_hi = rc("orange", 4)

    # Left wall-mount steel struts connected firmly to blade body
    _fill(im, 0, 5, 4, 7, st_lo)
    _fill(im, 0, 5, 4, 6, st_hi)
    _fill(im, 0, 24, 4, 26, st_lo)
    _fill(im, 0, 24, 4, 25, st_hi)

    # Main illuminated vertical blade box (x=3..14, y=1..31)
    _fill(im, 3, 1, 14, 31, pk_out)
    _fill(im, 4, 2, 13, 30, pk_md)
    _fill(im, 4, 2, 5, 30, pk_hi)
    # Glowing amber-gold top lotus crown header (y=2..7)
    _fill(im, 4, 2, 13, 7, yl_hi)
    _fill(im, 5, 3, 12, 6, or_hi)
    _fill(im, 7, 3, 10, 5, yl_top)

    # Recessed night-glow panel with neon vertical script glyphs (y=8..28)
    _fill(im, 5, 8, 12, 29, pk_dk)
    for idx, gy in enumerate((9, 14, 19, 24)):
        g_col = yl_top if idx % 2 == 0 else tl_top
        a_col = yl_md if idx % 2 == 0 else tl_hi
        _fill(im, 6, gy, 11, gy + 1, g_col)
        _fill(im, 6, gy + 1, 8, gy + 3, a_col)
        _fill(im, 9, gy + 1, 11, gy + 3, g_col)
        _set(im, 8, gy + 2, pk_top)

    # Lower cyan neon accent footer
    _fill(im, 4, 29, 13, 30, tl_top)
    return im


def make_m053_awning_bazaar_2x1() -> Image.Image:
    """32x16 Festive SE Asian night-market patchwork tarp canopy with hanging warm bulb string."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_lo, st_hi = rc("steel", 1), rc("steel", 4)
    rd_out, rd_md, rd_hi = rc("red", 0), rc("red", 3), rc("red", 4)
    or_md, or_hi = rc("orange", 3), rc("orange", 4)
    tl_md, tl_hi = rc("teal", 3), rc("teal", 4)
    yl_hi, yl_top = rc("yellow", 4), rc("yellow", 5)
    cr_hi = rc("cream", 6)
    ink_sh = rc("ink", 1)

    # Top galvanized pipe rail mounted on wall
    _fill(im, 1, 2, 31, 4, st_lo)
    _fill(im, 1, 2, 31, 3, st_hi)

    # Vibrant striped night-market canopy slope (red / amber-orange / teal panels)
    for y in range(4, 11):
        for x in range(1, 31):
            band = ((x - 1) // 5) % 3
            if band == 0:
                col = rd_hi if y <= 6 else (rd_md if y <= 9 else rd_out)
            elif band == 1:
                col = or_hi if y <= 6 else (or_md if y <= 9 else rd_out)
            else:
                col = tl_hi if y <= 6 else (tl_md if y <= 9 else st_lo)
            if y == 4:
                col = cr_hi if (x % 5 == 1) else col
            _set(im, x, y, col)

    # Scalloped valance trim + warm string-light wire & bulbs connected continuously
    _fill(im, 1, 11, 31, 12, rd_out)
    _fill(im, 2, 12, 30, 13, ink_sh)
    for bx in (4, 10, 16, 22, 28):
        _set(im, bx, 11, yl_hi)
        _fill(im, bx - 1, 12, bx + 1, 14, yl_hi)
        _set(im, bx, 12, cr_hi)
        _set(im, bx, 13, yl_top)
    return im


def make_m053_win_foodstall_2x1() -> Image.Image:
    """32x16 Open-front tropical street-food counter window with wok hood, noodle pot & satay display."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_lo, st_md, st_hi, st_top = (
        rc("steel", 0), rc("steel", 2), rc("steel", 4), rc("steel", 5), rc("steel", 6)
    )
    dw_dk, dw_md = rc("darkwood", 1), rc("darkwood", 3)
    or_md, or_hi = rc("orange", 3), rc("orange", 4)
    rd_md, rd_hi = rc("red", 3), rc("red", 4)
    yl_hi, yl_top = rc("yellow", 4), rc("yellow", 5)
    gn_hi = rc("green", 4)
    cr_md, cr_hi = rc("cream", 4), rc("cream", 6)
    tl_md = rc("teal", 3)

    # Stainless & darkwood open counter surround (x=1..31, y=1..15)
    _fill(im, 1, 1, 31, 15, st_out)
    _fill(im, 2, 2, 30, 12, dw_dk)

    # Top warm fluorescent & stainless range hood bar (y=2..4)
    _fill(im, 2, 2, 30, 4, st_md)
    _fill(im, 3, 2, 29, 3, st_top)
    _fill(im, 6, 3, 14, 4, yl_top)   # glowing left food-warmer tube
    _fill(im, 18, 3, 26, 4, cr_hi)   # glowing right display tube

    # Center stainless partition pillar
    _fill(im, 15, 4, 17, 12, st_lo)
    _fill(im, 15, 4, 16, 12, st_hi)

    # Left bay (x=3..14): steaming wok / noodle-soup brass kettle & ladle
    _fill(im, 4, 7, 13, 11, st_lo)
    _fill(im, 5, 7, 12, 10, st_hi)
    _fill(im, 6, 7, 11, 8, or_hi)    # bubbling curry/broth rim
    _set(im, 7, 5, cr_hi)            # rising steam wisp
    _set(im, 8, 6, cr_md)
    _set(im, 10, 5, cr_hi)
    _set(im, 10, 6, yl_top)
    _fill(im, 4, 10, 14, 12, st_md)  # steel prep deck

    # Right bay (x=17..29): glass showcase of tropical mangoes, skewers & herbs
    _fill(im, 17, 5, 29, 11, dw_md)
    # Skewers / mango / chili trays
    _fill(im, 18, 7, 21, 10, yl_hi)  # golden mangoes
    _set(im, 19, 7, yl_top)
    _fill(im, 22, 7, 25, 10, or_md)  # satay grill skewers
    _set(im, 23, 7, rd_hi)
    _set(im, 24, 8, yl_top)
    _fill(im, 26, 7, 29, 10, gn_hi)  # fresh pandan / lime greens
    _set(im, 27, 7, cr_hi)
    _fill(im, 17, 10, 29, 12, rd_md) # red lacquer tray rim

    # Tiled front serving counter sill (y=12..15)
    _fill(im, 1, 12, 31, 13, st_top)
    _fill(im, 1, 13, 31, 14, tl_md)
    _fill(im, 2, 14, 30, 15, st_lo)
    return im


def make_m053_door_arcade_2x1() -> Image.Image:
    """32x16 Ornate SE Asian Peranakan/Thai arched shophouse arcade entrance, flush on bottom."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    cr_lo, cr_md, cr_hi = rc("cream", 2), rc("cream", 4), rc("cream", 6)
    tl_out, tl_md, tl_hi = rc("teal", 0), rc("teal", 3), rc("teal", 4)
    yl_md, yl_hi, yl_top = rc("yellow", 3), rc("yellow", 4), rc("yellow", 5)
    or_hi = rc("orange", 4)
    wd_dk, wd_md, wd_hi = rc("wood", 1), rc("wood", 3), rc("wood", 5)
    st_lo, st_hi = rc("stone", 1), rc("stone", 5)

    # Outer ornate plastered shophouse archway frame (x=1..31, y=0..16)
    _fill(im, 1, 0, 31, 16, tl_out)
    _fill(im, 2, 1, 30, 15, cr_md)
    _fill(im, 2, 1, 30, 2, cr_hi)
    # Flanking Peranakan teal-tile pilasters (x=2..5 and x=26..29)
    _fill(im, 2, 3, 6, 15, tl_md)
    _fill(im, 2, 3, 4, 15, tl_hi)
    _fill(im, 26, 3, 30, 15, tl_md)
    _fill(im, 26, 3, 28, 15, tl_hi)
    # Gilded lotus keystone & arch trim
    _fill(im, 6, 1, 26, 3, yl_hi)
    _fill(im, 14, 1, 18, 3, yl_top)
    _fill(im, 6, 3, 26, 4, yl_md)

    # Recessed warm-lit open interior archway cavity (x=6..26, y=4..14)
    _fill(im, 6, 4, 26, 14, wd_dk)
    # Stepped arch corners
    _fill(im, 6, 4, 8, 6, cr_lo)
    _fill(im, 24, 4, 26, 6, cr_lo)
    # Warm golden night-market interior glow + carved wood swing-doors on sides
    _fill(im, 9, 5, 23, 14, or_hi)
    _fill(im, 11, 6, 21, 13, yl_hi)
    _fill(im, 13, 6, 19, 10, yl_top)
    # Folded teak louvered shop doors flanking the open doorway
    _fill(im, 7, 6, 10, 14, wd_md)
    _fill(im, 8, 7, 9, 13, wd_hi)
    _fill(im, 22, 6, 25, 14, wd_md)
    _fill(im, 23, 7, 24, 13, wd_hi)

    # Flush granite sidewalk threshold along y=14..16
    _fill(im, 1, 14, 31, 15, st_hi)
    _fill(im, 1, 15, 31, 16, st_lo)
    return im


def make_m053_prop_exhaust_fan_1x1() -> Image.Image:
    """16x16 Grounded SE Asian rooftop wok-kitchen rotary turbine vent & stainless exhaust hood."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    st_out, st_dk, st_lo, st_md, st_hi, st_top = (
        rc("steel", 0), rc("steel", 1), rc("steel", 2), rc("steel", 4), rc("steel", 5), rc("steel", 6)
    )
    co_dk, co_md, co_hi = rc("concrete", 1), rc("concrete", 4), rc("concrete", 5)
    w_spec = rc("white", 6)

    # Grounded concrete roof flashing plinth (y=12..16)
    _fill(im, 2, 12, 14, 16, co_dk)
    _fill(im, 3, 13, 13, 15, co_md)
    _fill(im, 3, 12, 13, 13, co_hi)

    # Stainless cylindrical exhaust neck (x=5..11, y=8..13)
    _fill(im, 5, 8, 11, 13, st_out)
    for y in range(8, 13):
        _set(im, 6, y, st_hi)
        _set(im, 7, y, w_spec)
        _set(im, 8, y, st_md)
        _set(im, 9, y, st_lo)
        _set(im, 10, y, st_dk)

    # Iconic ribbed bulbous rotary whirlybird turbine dome (x=3..13, y=2..9)
    _fill(im, 4, 2, 12, 4, st_out)
    _fill(im, 5, 2, 11, 3, st_top)
    _fill(im, 6, 2, 9, 3, w_spec)
    _fill(im, 3, 4, 13, 9, st_out)
    _fill(im, 4, 4, 12, 8, st_md)
    # Vertical curved turbine fins with crisp sunlit specular highlights
    for fx in (4, 6, 8, 10, 12):
        col = w_spec if fx == 6 else (st_top if fx in (4, 8) else st_lo)
        _fill(im, fx, 4, fx + 1, 8, col)
    # Dark shadowed intake slots between fins
    for sx in (5, 7, 9, 11):
        _fill(im, sx, 5, sx + 1, 8, st_dk)
    # Lower turbine skirt collar
    _fill(im, 4, 8, 12, 9, st_hi)
    _fill(im, 6, 8, 9, 9, w_spec)
    return im


def build_bespoke_parts() -> list[Path]:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    builders = {
        "m053_sign_neon_night_2x1": make_m053_sign_neon_night_2x1,
        "m053_sign_thai_vert_1x2": make_m053_sign_thai_vert_1x2,
        "m053_awning_bazaar_2x1": make_m053_awning_bazaar_2x1,
        "m053_win_foodstall_2x1": make_m053_win_foodstall_2x1,
        "m053_door_arcade_2x1": make_m053_door_arcade_2x1,
        "m053_prop_exhaust_fan_1x1": make_m053_prop_exhaust_fan_1x1,
    }
    saved: list[Path] = []
    for pid, fn in builders.items():
        im = fn()
        _check_single_component(im, pid)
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
# 20 Distinct SEA Night-Market, Street-Food & Tropical Commercial Buildings
# ---------------------------------------------------------------------------

def make_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Bangkok pad-thai & wok corner shop (7x6)
    buildings.append({
        "id": "m053_sea_padthai_corner",
        "nameKo": "방콕 팟타이·웍 코너 식당",
        "nameEn": "Bangkok Pad-Thai & Wok Corner Shop",
        "category": "commercial",
        "style": "sea",
        "interior": "restaurant",
        "width": 7,
        "height": 6,
        "doorEvents": [{"x": 3, "y": 5, "w": 2, "h": 1}],
        "tags": ["방콕", "팟타이", "웍", "태국식당", "야시장", "bangkok", "pad-thai", "wok", "street-food"],
        "stamps": [
            *sloped_roof("sea_roof_tin_red", 0, 0, 7, rows=2),
            stamp("m053_prop_exhaust_fan_1x1", 5, 0),
            *wall_rows("sea_wall_yellow", 0, 2, 6, 7),
            stamp("sea_win_louver", 1, 2),
            stamp("m053_sign_neon_night_2x1", 2, 2),
            stamp("sea_win_louver", 5, 2),
            stamp("m053_sign_thai_vert_1x2", 6, 2),
            stamp("sea_win_balc", 1, 3),
            stamp("sea_win_balc", 4, 3),
            stamp("sea_awning_tarp_orange_2x1", 1, 4),
            stamp("m053_awning_bazaar_2x1", 3, 4),
            stamp("m053_win_foodstall_2x1", 1, 5),
            stamp("sea_door_shutter_2x1", 3, 5),
            stamp("sea_prop_palm_planter_1x1", 5, 5),
        ],
    })

    # 2. Chiang Mai night-bazaar craft hall (10x7)
    buildings.append({
        "id": "m053_sea_chiangmai_craft",
        "nameKo": "치앙마이 나이트바자 공예관",
        "nameEn": "Chiang Mai Night-Bazaar Craft Hall",
        "category": "commercial",
        "style": "sea",
        "interior": "market",
        "width": 10,
        "height": 7,
        "doorEvents": [{"x": 4, "y": 6, "w": 2, "h": 1}],
        "tags": ["치앙마이", "나이트바자", "공예관", "수공예", "티크", "chiang-mai", "night-bazaar", "craft-hall"],
        "stamps": [
            *sloped_roof("sea_roof_terra", 0, 0, 10, rows=3),
            stamp("sea_prop_spire_2x2", 4, 0),
            *wall_rows("sea_wall_teak", 0, 3, 7, 10),
            stamp("sea_win_arched", 1, 3),
            stamp("sea_win_arched", 3, 3),
            stamp("sea_win_arched", 6, 3),
            stamp("sea_win_arched", 8, 3),
            stamp("sea_sign_market_2x1", 4, 3),
            stamp("sea_win_louver", 2, 4),
            stamp("m053_sign_neon_night_2x1", 4, 4),
            stamp("sea_win_louver", 7, 4),
            stamp("m053_awning_bazaar_2x1", 1, 5),
            stamp("sea_awning_tarp_orange_2x1", 4, 5),
            stamp("m053_awning_bazaar_2x1", 7, 5),
            stamp("sea_win_shop_2x1", 1, 6),
            stamp("sea_door_teak_2x1", 4, 6),
            stamp("sea_win_shop_2x1", 7, 6),
        ],
    })

    # 3. Tropical mango & durian fruit market building (9x6, stepped produce terrace wing)
    buildings.append({
        "id": "m053_sea_fruit_market",
        "nameKo": "열대 망고·두리안 과일시장",
        "nameEn": "Tropical Mango & Durian Fruit Market",
        "category": "commercial",
        "style": "sea",
        "interior": "market",
        "width": 9,
        "height": 6,
        "doorEvents": [{"x": 2, "y": 5, "w": 2, "h": 1}],
        "tags": ["망고", "두리안", "과일시장", "열대과일", "청과", "mango", "durian", "fruit-market", "tropical"],
        "stamps": [
            # Left 2F main fruit hall (6x6 at x=0..5, y=0..5)
            *sloped_roof("sea_roof_tin_blue", 0, 0, 6, rows=2),
            *wall_rows("sea_wall_yellow", 0, 2, 6, 6),
            stamp("sea_win_breeze", 1, 2),
            stamp("sea_sign_market_2x1", 2, 2),
            stamp("sea_win_breeze", 4, 2),
            stamp("sea_win_louver", 1, 3),
            stamp("sea_win_louver", 4, 3),
            stamp("sea_awning_striped_2x1", 1, 4),
            stamp("sea_awning_tarp_orange_2x1", 3, 4),
            stamp("sea_prop_palm_planter_1x1", 0, 5),
            stamp("sea_door_fivefoot_2x1", 2, 5),
            stamp("m053_win_foodstall_2x1", 4, 5),
            # Right 1F cold-storage & produce shed wing (3x4 at x=6..8, y=2..5)
            deck("sea_deck_conc", 6, 2, 3, 2),
            stamp("sea_prop_ac_unit", 7, 2),
            *wall_rows("sea_wall_conc", 6, 4, 6, 3),
            stamp("sea_awning_striped_2x1", 6, 4),
            stamp("sea_win_shop_2x1", 6, 5),
        ],
    })

    # 4. Thai massage & spa shophouse (6x7)
    buildings.append({
        "id": "m053_sea_thai_massage",
        "nameKo": "타이 마사지·아로마 스파 상가",
        "nameEn": "Thai Massage & Spa Shophouse",
        "category": "commercial",
        "style": "sea",
        "interior": "spa",
        "width": 6,
        "height": 7,
        "doorEvents": [{"x": 2, "y": 6, "w": 2, "h": 1}],
        "tags": ["타이마사지", "스파", "아로마", "상가주택", "방콕", "thai-massage", "spa", "shophouse"],
        "stamps": [
            *sloped_roof("sea_roof_terra", 0, 0, 6, rows=2),
            *wall_rows("sea_wall_pink", 0, 2, 7, 6),
            stamp("sea_win_arched", 1, 2),
            stamp("sea_win_arched", 3, 2),
            stamp("sea_sign_vert_1x2", 5, 2),
            stamp("sea_win_louver", 1, 3),
            stamp("sea_win_louver", 3, 3),
            stamp("sea_win_balc", 1, 4),
            stamp("sea_sign_market_2x1", 2, 4),
            stamp("sea_awning_striped_2x1", 2, 5),
            stamp("sea_prop_palm_planter_1x1", 0, 6),
            stamp("sea_win_casement_lit", 1, 6),
            stamp("sea_door_teak_2x1", 2, 6),
            stamp("sea_win_casement_lit", 4, 6),
            stamp("sea_prop_palm_planter_1x1", 5, 6),
        ],
    })

    # 5. Khao San neon backpacker pub (7x8)
    buildings.append({
        "id": "m053_sea_khaosan_pub",
        "nameKo": "카오산 네온 백패커 펍",
        "nameEn": "Khao San Neon Backpacker Pub",
        "category": "commercial",
        "style": "sea",
        "interior": "bar",
        "width": 7,
        "height": 8,
        "doorEvents": [{"x": 1, "y": 7, "w": 2, "h": 1}],
        "tags": ["카오산", "네온", "백패커", "펍", "방콕", "나이트라이프", "khao-san", "neon", "pub", "backpacker"],
        "stamps": [
            deck("sea_deck_conc", 0, 0, 7, 2),
            stamp("sea_prop_water_tank", 1, 0),
            stamp("sea_prop_ac_unit", 3, 0),
            stamp("sea_prop_sat_dish", 5, 0),
            *wall_rows("sea_wall_teal", 0, 2, 8, 7),
            stamp("m053_sign_thai_vert_1x2", 0, 2),
            stamp("m053_sign_neon_night_2x1", 2, 2),
            stamp("sea_win_casement_lit", 5, 2),
            stamp("sea_win_balc", 1, 3),
            stamp("sea_win_balc", 4, 3),
            stamp("sea_sign_vert_1x2", 6, 3),
            stamp("sea_win_louver", 1, 4),
            stamp("m053_sign_neon_night_2x1", 2, 4),
            stamp("sea_win_casement_lit", 1, 5),
            stamp("sea_win_casement_lit", 4, 5),
            stamp("m053_awning_bazaar_2x1", 1, 6),
            stamp("sea_awning_tarp_blue_2x1", 4, 6),
            stamp("sea_door_glass_2x1", 1, 7),
            stamp("sea_win_shop_2x1", 4, 7),
        ],
    })

    # 6. Hawker-center open-front food court hall (11x7, twin colonnade entrances)
    buildings.append({
        "id": "m053_sea_hawker_center",
        "nameKo": "호커센터 개방형 푸드코트 홀",
        "nameEn": "Hawker-Center Open-Front Food Court Hall",
        "category": "commercial",
        "style": "sea",
        "interior": "food_court",
        "width": 11,
        "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 2, "h": 1},
            {"x": 8, "y": 6, "w": 2, "h": 1},
        ],
        "tags": ["호커센터", "푸드코트", "야시장", "싱가포르", "쿠알라룸푸르", "hawker-center", "food-court", "street-food"],
        "stamps": [
            *sloped_roof("sea_roof_tin_blue", 0, 0, 11, rows=3),
            stamp("m053_prop_exhaust_fan_1x1", 2, 1),
            stamp("gl_prop_skylight_2x1", 4, 1),
            stamp("m053_prop_exhaust_fan_1x1", 8, 1),
            *wall_rows("sea_wall_conc", 0, 3, 7, 11),
            stamp("sea_win_breeze", 1, 3),
            stamp("sea_win_breeze", 3, 3),
            stamp("m053_sign_neon_night_2x1", 4, 3),
            stamp("sea_win_breeze", 7, 3),
            stamp("sea_win_breeze", 9, 3),
            stamp("sea_sign_market_2x1", 1, 4),
            stamp("sea_win_breeze", 4, 4),
            stamp("sea_win_breeze", 6, 4),
            stamp("sea_sign_market_2x1", 8, 4),
            stamp("sea_awning_tarp_orange_2x1", 1, 5),
            stamp("m053_awning_bazaar_2x1", 3, 5),
            stamp("m053_awning_bazaar_2x1", 6, 5),
            stamp("sea_awning_tarp_blue_2x1", 8, 5),
            stamp("sea_door_fivefoot_2x1", 1, 6),
            stamp("m053_win_foodstall_2x1", 3, 6),
            stamp("m053_win_foodstall_2x1", 6, 6),
            stamp("sea_door_fivefoot_2x1", 8, 6),
        ],
    })

    # 7. Satay & night-grill shophouse (6x6)
    buildings.append({
        "id": "m053_sea_satay_grill",
        "nameKo": "사테·숯불 꼬치 야시장 식당",
        "nameEn": "Satay & Night-Grill Shophouse",
        "category": "commercial",
        "style": "sea",
        "interior": "restaurant",
        "width": 6,
        "height": 6,
        "doorEvents": [{"x": 3, "y": 5, "w": 2, "h": 1}],
        "tags": ["사테", "꼬치구이", "야시장", "말레이시아", "그릴", "satay", "grill", "bbq", "shophouse"],
        "stamps": [
            deck("sea_deck_conc", 0, 0, 6, 2),
            stamp("m053_prop_exhaust_fan_1x1", 1, 0),
            stamp("sea_prop_water_tank", 4, 0),
            *wall_rows("sea_wall_conc", 0, 2, 6, 6),
            stamp("sea_win_breeze", 1, 2),
            stamp("sea_win_louver", 4, 2),
            stamp("m053_sign_neon_night_2x1", 2, 3),
            stamp("sea_awning_tarp_orange_2x1", 1, 4),
            stamp("m053_awning_bazaar_2x1", 3, 4),
            stamp("m053_win_foodstall_2x1", 1, 5),
            stamp("sea_door_shutter_2x1", 3, 5),
        ],
    })

    # 8. Tropical bubble-tea & iced-coffee stall-building (5x5, compact garden roof)
    buildings.append({
        "id": "m053_sea_boba_coffee",
        "nameKo": "열대 버블티·타이밀크티 가게",
        "nameEn": "Tropical Bubble-Tea & Iced-Coffee Stall",
        "category": "commercial",
        "style": "sea",
        "interior": "cafe",
        "width": 5,
        "height": 5,
        "doorEvents": [{"x": 1, "y": 4, "w": 2, "h": 1}],
        "tags": ["버블티", "타이밀크티", "아이스커피", "카페", "음료점", "bubble-tea", "iced-coffee", "cafe"],
        "stamps": [
            deck("sea_deck_garden", 0, 0, 5, 2),
            stamp("sea_prop_ac_unit", 3, 0),
            *wall_rows("sea_wall_pink", 0, 2, 5, 5),
            stamp("sea_win_casement_lit", 1, 2),
            stamp("m053_sign_neon_night_2x1", 2, 2),
            stamp("sea_awning_striped_2x1", 1, 3),
            stamp("sea_door_glass_2x1", 1, 4),
            stamp("sea_win_casement_lit", 3, 4),
        ],
    })

    # 9. Batik & souvenir market shop (7x7)
    buildings.append({
        "id": "m053_sea_batik_souvenir",
        "nameKo": "바틱 직물·기념품 마켓 상점",
        "nameEn": "Batik & Souvenir Market Shop",
        "category": "commercial",
        "style": "sea",
        "interior": "shop",
        "width": 7,
        "height": 7,
        "doorEvents": [{"x": 4, "y": 6, "w": 2, "h": 1}],
        "tags": ["바틱", "기념품", "직물", "페라나칸", "상점", "batik", "souvenir", "textile", "shop"],
        "stamps": [
            *sloped_roof("sea_roof_terra", 0, 0, 7, rows=2),
            *wall_rows("sea_wall_teal", 0, 2, 7, 7),
            stamp("sea_win_arched", 1, 2),
            stamp("sea_win_arched", 3, 2),
            stamp("sea_win_arched", 5, 2),
            stamp("sea_win_balc", 1, 3),
            stamp("sea_sign_market_2x1", 2, 3),
            stamp("sea_win_balc", 5, 3),
            stamp("sea_win_louver", 1, 4),
            stamp("sea_win_louver", 5, 4),
            stamp("m053_awning_bazaar_2x1", 1, 5),
            stamp("sea_awning_tarp_orange_2x1", 4, 5),
            stamp("sea_win_shop_2x1", 1, 6),
            stamp("m053_door_arcade_2x1", 4, 6),
        ],
    })

    # 10. Spice & curry grocer building (8x6)
    buildings.append({
        "id": "m053_sea_spice_grocer",
        "nameKo": "향신료·커리 식료품 상회",
        "nameEn": "Spice & Curry Grocer Building",
        "category": "commercial",
        "style": "sea",
        "interior": "shop",
        "width": 8,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
        "tags": ["향신료", "커리", "식료품", "리틀인디아", "잡화점", "spice", "curry", "grocer", "market"],
        "stamps": [
            *sloped_roof("sea_roof_tin_red", 0, 0, 8, rows=2),
            *wall_rows("gl_wall_sandstone", 0, 2, 6, 8),
            stamp("sea_win_louver", 1, 2),
            stamp("sea_win_louver", 3, 2),
            stamp("sea_win_louver", 5, 2),
            stamp("sea_sign_vert_1x2", 7, 2),
            stamp("sea_sign_market_2x1", 2, 3),
            stamp("sea_awning_tarp_orange_2x1", 1, 4),
            stamp("sea_awning_striped_2x1", 4, 4),
            stamp("gl_door_souq_2x1", 1, 5),
            stamp("sea_win_shop_2x1", 4, 5),
            stamp("sea_prop_palm_planter_1x1", 6, 5),
        ],
    })

    # 11. Tuk-tuk & scooter rental garage (8x6, stepped office + repair bay)
    buildings.append({
        "id": "m053_sea_tuktuk_garage",
        "nameKo": "툭툭·스쿠터 대여 정비 차고",
        "nameEn": "Tuk-Tuk & Scooter Rental Garage",
        "category": "commercial",
        "style": "sea",
        "interior": "garage",
        "width": 8,
        "height": 6,
        "doorEvents": [
            {"x": 1, "y": 5, "w": 1, "h": 1},
            {"x": 4, "y": 5, "w": 2, "h": 1},
        ],
        "tags": ["툭툭", "스쿠터", "오토바이", "대여점", "차고", "정비소", "tuk-tuk", "scooter", "rental", "garage"],
        "stamps": [
            # Left 2F rental counter tower (3x6 at x=0..2, y=0..5)
            deck("sea_deck_metal", 0, 0, 3, 2),
            stamp("sea_prop_ac_unit", 1, 0),
            *wall_rows("sea_wall_conc", 0, 2, 6, 3),
            stamp("sea_win_casement_lit", 1, 2),
            stamp("sea_sign_vert_1x2", 0, 3),
            stamp("sea_door_wood_1x1", 1, 5),
            # Right wide corrugated tin tuk-tuk bay (5x5 at x=3..7, y=1..5)
            *sloped_roof("sea_roof_tin_blue", 3, 1, 5, rows=2),
            *wall_rows("gl_wall_industrial", 3, 3, 6, 5),
            stamp("sea_win_breeze", 4, 3),
            stamp("sea_win_breeze", 6, 3),
            stamp("m053_sign_neon_night_2x1", 4, 4),
            stamp("gl_door_loading_2x1", 4, 5),
            stamp("sea_prop_ac_unit", 6, 5),
        ],
    })

    # 12. Neon rooftop sky-bar shophouse (8x9, lush tropical sky-garden lounge)
    buildings.append({
        "id": "m053_sea_rooftop_skybar",
        "nameKo": "네온 루프탑 스카이바 상가",
        "nameEn": "Neon Rooftop Sky-Bar Shophouse",
        "category": "commercial",
        "style": "sea",
        "interior": "bar",
        "width": 8,
        "height": 9,
        "doorEvents": [{"x": 4, "y": 8, "w": 2, "h": 1}],
        "tags": ["루프탑", "스카이바", "네온", "방콕", "칵테일바", "rooftop", "sky-bar", "neon", "lounge"],
        "stamps": [
            deck("sea_deck_garden", 0, 0, 8, 2),
            stamp("sea_prop_palm_planter_1x1", 1, 0),
            stamp("sea_prop_palm_planter_1x1", 3, 0),
            stamp("sea_prop_penthouse_2x2", 5, 0),
            *wall_rows("sea_wall_conc", 0, 2, 9, 8),
            stamp("m053_sign_thai_vert_1x2", 0, 2),
            stamp("m053_sign_neon_night_2x1", 3, 2),
            stamp("sea_win_balc", 2, 3),
            stamp("sea_win_balc", 5, 3),
            stamp("sea_win_casement_lit", 1, 4),
            stamp("sea_win_casement_lit", 3, 4),
            stamp("sea_win_casement_lit", 5, 4),
            stamp("m053_sign_thai_vert_1x2", 7, 4),
            stamp("sea_win_balc", 2, 5),
            stamp("sea_win_balc", 4, 5),
            stamp("m053_sign_neon_night_2x1", 3, 6),
            stamp("gl_awning_teal_2x1", 1, 7),
            stamp("m053_awning_bazaar_2x1", 4, 7),
            stamp("sea_win_shop_2x1", 1, 8),
            stamp("sea_door_glass_2x1", 4, 8),
            stamp("sea_prop_palm_planter_1x1", 6, 8),
        ],
    })

    # 13. Chinatown gold & dimsum corner block (9x8, Yaowarat / Petaling St stepped corner)
    buildings.append({
        "id": "m053_sea_chinatown_gold",
        "nameKo": "차이나타운 금은방·딤섬 코너 상가",
        "nameEn": "Chinatown Gold & Dimsum Corner Block",
        "category": "commercial",
        "style": "sea",
        "interior": "restaurant",
        "width": 9,
        "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 6, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["차이나타운", "야오와랏", "금은방", "딤섬", "방콕", "chinatown", "yaowarat", "gold-shop", "dimsum"],
        "stamps": [
            # Left 3F main Yaowarat shophouse block (6x8 at x=0..5, y=0..7)
            *sloped_roof("sea_roof_terra", 0, 0, 6, rows=2),
            *wall_rows("sea_wall_pink", 0, 2, 8, 6),
            stamp("sea_sign_market_2x1", 2, 2),
            stamp("m053_sign_thai_vert_1x2", 0, 3),
            stamp("sea_win_arched", 1, 3),
            stamp("sea_win_arched", 3, 3),
            stamp("sea_sign_vert_1x2", 5, 3),
            stamp("sea_win_casement_lit", 1, 4),
            stamp("sea_win_casement_lit", 3, 4),
            stamp("m053_sign_neon_night_2x1", 2, 5),
            stamp("gl_awning_red_2x1", 1, 6),
            stamp("sea_awning_tarp_orange_2x1", 3, 6),
            stamp("m053_door_arcade_2x1", 1, 7),
            stamp("m053_win_foodstall_2x1", 3, 7),
            # Right 2F dimsum corner annex (3x6 at x=6..8, y=2..7)
            deck("sea_deck_conc", 6, 2, 3, 2),
            stamp("sea_prop_ac_unit", 7, 2),
            *wall_rows("sea_wall_yellow", 6, 4, 8, 3),
            stamp("sea_win_louver", 7, 4),
            stamp("sea_win_casement_lit", 7, 5),
            stamp("m053_awning_bazaar_2x1", 6, 6),
            stamp("sea_door_fivefoot_2x1", 6, 7),
        ],
    })

    # 14. Seafood-grill market pavilion (10x6, broad tropical thatch roof)
    buildings.append({
        "id": "m053_sea_seafood_pavilion",
        "nameKo": "해산물 그릴 야시장 파빌리온",
        "nameEn": "Seafood-Grill Market Pavilion",
        "category": "commercial",
        "style": "sea",
        "interior": "restaurant",
        "width": 10,
        "height": 6,
        "doorEvents": [{"x": 4, "y": 5, "w": 2, "h": 1}],
        "tags": ["해산물", "씨푸드", "그릴", "초가지붕", "야시장", "seafood", "grill", "pavilion", "thatch"],
        "stamps": [
            *sloped_roof("sea_roof_thatch", 0, 0, 10, rows=3),
            stamp("m053_prop_exhaust_fan_1x1", 2, 1),
            stamp("m053_prop_exhaust_fan_1x1", 7, 1),
            *wall_rows("sea_wall_teak", 0, 3, 6, 10),
            stamp("sea_win_breeze", 1, 3),
            stamp("sea_win_breeze", 2, 3),
            stamp("m053_sign_neon_night_2x1", 4, 3),
            stamp("sea_win_breeze", 7, 3),
            stamp("sea_win_breeze", 8, 3),
            stamp("sea_awning_tarp_blue_2x1", 1, 4),
            stamp("m053_awning_bazaar_2x1", 4, 4),
            stamp("sea_awning_tarp_blue_2x1", 7, 4),
            stamp("m053_win_foodstall_2x1", 1, 5),
            stamp("sea_door_fivefoot_2x1", 4, 5),
            stamp("m053_win_foodstall_2x1", 7, 5),
        ],
    })

    # 15. Live-music reggae beach pub (7x6, thatch + teak tropical bar)
    buildings.append({
        "id": "m053_sea_reggae_pub",
        "nameKo": "라이브뮤직 레게 비치 펍",
        "nameEn": "Live-Music Reggae Beach Pub",
        "category": "commercial",
        "style": "sea",
        "interior": "bar",
        "width": 7,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
        "tags": ["레게", "라이브뮤직", "비치펍", "바", "열대", "reggae", "live-music", "beach-pub", "bar"],
        "stamps": [
            *sloped_roof("sea_roof_thatch", 0, 0, 7, rows=2),
            *wall_rows("sea_wall_teak", 0, 2, 6, 7),
            stamp("sea_win_balc", 1, 2),
            stamp("m053_sign_neon_night_2x1", 2, 2),
            stamp("sea_win_balc", 5, 2),
            stamp("sea_win_casement_lit", 1, 3),
            stamp("sea_win_casement_lit", 3, 3),
            stamp("sea_win_casement_lit", 5, 3),
            stamp("m053_awning_bazaar_2x1", 1, 4),
            stamp("sea_awning_striped_2x1", 4, 4),
            stamp("sea_prop_palm_planter_1x1", 0, 5),
            stamp("sea_door_teak_2x1", 1, 5),
            stamp("sea_win_shop_2x1", 4, 5),
            stamp("sea_prop_palm_planter_1x1", 6, 5),
        ],
    })

    # 16. 24h mini-mart corner shop (6x6, modern bright convenience store)
    buildings.append({
        "id": "m053_sea_minimart_24h",
        "nameKo": "24시 열대 미니마트 편의점",
        "nameEn": "24h Mini-Mart Corner Shop",
        "category": "commercial",
        "style": "sea",
        "interior": "convenience_store",
        "width": 6,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
        "tags": ["미니마트", "편의점", "24시", "방콕", "코너샵", "mini-mart", "convenience-store", "24h"],
        "stamps": [
            deck("sea_deck_metal", 0, 0, 6, 2),
            stamp("sea_prop_ac_unit", 1, 0),
            stamp("gl_prop_hvac", 4, 0),
            *wall_rows("gl_wall_civic_white", 0, 2, 6, 6),
            stamp("gl_win_ribbon", 1, 2),
            stamp("gl_win_ribbon", 2, 2),
            stamp("gl_win_ribbon", 3, 2),
            stamp("gl_win_ribbon", 4, 2),
            stamp("sea_sign_vert_1x2", 5, 2),
            stamp("gl_sign_civic_2x1", 2, 3),
            stamp("sea_awning_striped_2x1", 1, 4),
            stamp("sea_awning_tarp_orange_2x1", 3, 4),
            stamp("sea_door_glass_2x1", 1, 5),
            stamp("gl_win_shop_2x1", 3, 5),
        ],
    })

    # 17. Local noodle & soup shophouse (5x7, narrow tall boat-noodle house)
    buildings.append({
        "id": "m053_sea_noodle_shophouse",
        "nameKo": "로컬 쌀국수·보트누들 상가",
        "nameEn": "Local Noodle & Soup Shophouse",
        "category": "commercial",
        "style": "sea",
        "interior": "restaurant",
        "width": 5,
        "height": 7,
        "doorEvents": [{"x": 3, "y": 6, "w": 1, "h": 1}],
        "tags": ["쌀국수", "보트누들", "국수집", "노포", "상가", "noodle", "soup", "boat-noodle", "shophouse"],
        "stamps": [
            *sloped_roof("sea_roof_tin_red", 0, 0, 5, rows=2),
            *wall_rows("sea_wall_teal", 0, 2, 7, 5),
            stamp("sea_win_louver", 1, 2),
            stamp("sea_win_louver", 3, 2),
            stamp("sea_win_balc", 1, 3),
            stamp("sea_win_balc", 3, 3),
            stamp("sea_sign_vert_1x2", 4, 3),
            stamp("sea_sign_market_2x1", 1, 4),
            stamp("sea_awning_tarp_orange_2x1", 1, 5),
            stamp("m053_win_foodstall_2x1", 1, 6),
            stamp("sea_door_wood_1x1", 3, 6),
        ],
    })

    # 18. Tropical bakery & roti shop (6x6)
    buildings.append({
        "id": "m053_sea_roti_bakery",
        "nameKo": "열대 로티·코코넛 베이커리",
        "nameEn": "Tropical Bakery & Roti Shop",
        "category": "commercial",
        "style": "sea",
        "interior": "bakery",
        "width": 6,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
        "tags": ["로티", "베이커리", "빵집", "디저트", "코코넛", "roti", "bakery", "pastry", "tropical"],
        "stamps": [
            *sloped_roof("sea_roof_terra", 0, 0, 6, rows=2),
            *wall_rows("sea_wall_yellow", 0, 2, 6, 6),
            stamp("sea_win_arched", 1, 2),
            stamp("sea_win_arched", 4, 2),
            stamp("sea_sign_market_2x1", 2, 3),
            stamp("sea_awning_striped_2x1", 1, 4),
            stamp("sea_awning_tarp_orange_2x1", 3, 4),
            stamp("m053_door_arcade_2x1", 1, 5),
            stamp("sea_win_shop_2x1", 3, 5),
        ],
    })

    # 19. Covered tin-roof wet market hall (12x7, clerestory monitor + broad tin shed)
    buildings.append({
        "id": "m053_sea_wet_market",
        "nameKo": "양철지붕 재래시장·웻마켓 홀",
        "nameEn": "Covered Tin-Roof Wet Market Hall",
        "category": "commercial",
        "style": "sea",
        "interior": "market",
        "width": 12,
        "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 2, "h": 1},
            {"x": 5, "y": 6, "w": 2, "h": 1},
            {"x": 9, "y": 6, "w": 2, "h": 1},
        ],
        "tags": ["재래시장", "웻마켓", "양철지붕", "시장홀", "식재료", "wet-market", "tin-roof", "market-hall"],
        "stamps": [
            # Upper ventilated monitor clerestory (6x4 at x=3..8, y=0..3; seats into broad lower roof)
            *sloped_roof("sea_roof_tin_red", 3, 0, 6, rows=2),
            *wall_rows("sea_wall_conc", 3, 2, 4, 6, last_is_gf=False),
            stamp("sea_win_breeze", 4, 2),
            stamp("sea_win_breeze", 5, 2),
            stamp("sea_win_breeze", 6, 2),
            stamp("sea_win_breeze", 7, 2),
            # Broad lower tin-roof wet market hall (12x4 at x=0..11, y=3..6)
            *sloped_roof("sea_roof_tin_blue", 0, 3, 12, rows=2),
            stamp("m053_prop_exhaust_fan_1x1", 1, 3),
            stamp("m053_prop_exhaust_fan_1x1", 10, 3),
            *wall_rows("sea_wall_conc", 0, 5, 7, 12),
            stamp("sea_awning_tarp_blue_2x1", 1, 5),
            stamp("sea_sign_market_2x1", 5, 5),
            stamp("sea_awning_tarp_orange_2x1", 9, 5),
            stamp("sea_door_shutter_2x1", 1, 6),
            stamp("m053_win_foodstall_2x1", 3, 6),
            stamp("sea_door_fivefoot_2x1", 5, 6),
            stamp("sea_win_shop_2x1", 7, 6),
            stamp("sea_door_shutter_2x1", 9, 6),
        ],
    })

    # 20. Grand night-market arcade building (12x10, flagship symmetrical 3-wing landmark)
    buildings.append({
        "id": "m053_sea_grand_nightmarket",
        "nameKo": "대형 동남아 야시장 아케이드",
        "nameEn": "Grand Night-Market Arcade Building",
        "category": "commercial",
        "style": "sea",
        "interior": "market",
        "width": 12,
        "height": 10,
        "doorEvents": [{"x": 5, "y": 9, "w": 2, "h": 1}],
        "tags": ["야시장", "아케이드", "랜드마크", "방콕", "쿠알라룸푸르", "치앙마이", "night-market", "arcade", "landmark"],
        "stamps": [
            # Central 4F ornate Thai-spired night-market main hall (6x10 at x=3..8, y=0..9)
            *sloped_roof("sea_roof_terra", 3, 0, 6, rows=3),
            stamp("sea_prop_spire_2x2", 5, 0),
            *wall_rows("sea_wall_yellow", 3, 3, 10, 6),
            stamp("sea_win_arched", 4, 3),
            stamp("m053_sign_neon_night_2x1", 5, 3),
            stamp("sea_win_arched", 7, 3),
            stamp("sea_win_balc", 4, 4),
            stamp("sea_sign_market_2x1", 5, 4),
            stamp("sea_win_balc", 7, 4),
            stamp("sea_win_louver", 4, 5),
            stamp("sea_win_arched", 5, 5),
            stamp("sea_win_arched", 6, 5),
            stamp("sea_win_louver", 7, 5),
            stamp("m053_sign_thai_vert_1x2", 3, 6),
            stamp("m053_sign_neon_night_2x1", 5, 6),
            stamp("m053_sign_thai_vert_1x2", 8, 6),
            stamp("sea_win_casement_lit", 4, 7),
            stamp("sea_win_casement_lit", 7, 7),
            stamp("m053_awning_bazaar_2x1", 4, 8),
            stamp("m053_awning_bazaar_2x1", 6, 8),
            stamp("sea_prop_palm_planter_1x1", 3, 9),
            stamp("sea_win_casement_lit", 4, 9),
            stamp("m053_door_arcade_2x1", 5, 9),
            stamp("sea_win_casement_lit", 7, 9),
            stamp("sea_prop_palm_planter_1x1", 8, 9),
            # Left 2F Peranakan-teal food wing (3x7 at x=0..2, y=3..9)
            deck("sea_deck_garden", 0, 3, 3, 2),
            stamp("m053_prop_exhaust_fan_1x1", 1, 3),
            *wall_rows("sea_wall_teal", 0, 5, 10, 3),
            stamp("sea_sign_vert_1x2", 0, 5),
            stamp("sea_win_arched", 1, 5),
            stamp("sea_win_balc", 1, 7),
            stamp("sea_awning_tarp_orange_2x1", 1, 8),
            stamp("m053_win_foodstall_2x1", 1, 9),
            # Right 2F Peranakan-pink craft/food wing (3x7 at x=9..11, y=3..9)
            deck("sea_deck_garden", 9, 3, 3, 2),
            stamp("sea_prop_water_tank", 10, 3),
            *wall_rows("sea_wall_pink", 9, 5, 10, 3),
            stamp("sea_win_arched", 10, 5),
            stamp("sea_sign_vert_1x2", 11, 5),
            stamp("sea_win_balc", 10, 7),
            stamp("sea_awning_tarp_blue_2x1", 9, 8),
            stamp("m053_win_foodstall_2x1", 9, 9),
        ],
    })

    return buildings


def main() -> None:
    saved = build_bespoke_parts()
    print(f"[{PACK_ID}] saved {len(saved)} bespoke parts in {PARTS_DIR}")
    buildings = make_buildings()
    build_modern_pack(PACK_ID, PACK_CODE, REGION, PACK_TITLE, buildings)


if __name__ == "__main__":
    main()
