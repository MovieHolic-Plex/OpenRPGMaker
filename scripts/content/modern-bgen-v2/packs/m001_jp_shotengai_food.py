"""Pack `m001_jp_shotengai_food` — Japanese Showa Shotengai Food & Dining (20 Buildings).

Authors 6 bespoke signature hero parts (`m001_*`) into
`tiledata/modern-city/global2000/packs/m001_jp_shotengai_food/parts/` and compiles
20 distinct 3/4 top-down Japanese food & dining buildings (widths 5..10, heights 5..9)
into `tiledata/modern-city/global2000/packs/m001_jp_shotengai_food/`.

Strict guarantees:
- Locked `fable-city.json` palette (pv=0, av=0, #000000=0px, single 8-connected bespoke parts).
- Genuine 3/4 top-down roof depth (>= 2 roof rows on every building and wing).
- Grounded rooftop equipment strictly placed on solid roof deck cells (8-connected gate).
- Zero overlapping windows/doors and flush bottom-row `doorEvents`.

Run:
    PYTHONPATH=harness/building-gen python3 scripts/content/modern-bgen-v2/packs/m001_jp_shotengai_food.py
"""
from __future__ import annotations

from collections import deque
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

from building_gen.modern2000_lib import (
    PACKS_ROOT,
    TRANSPARENT,
    build_modern_pack,
    rc,
    save_modern_part,
    verify_modern_part,
)

PACK_ID = "m001_jp_shotengai_food"
PACK_CODE = "m001"
REGION = "jp"
PACK_TITLE = "일본 쇼와 상점가·식당가 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# Pixel Drawing Helpers & Single-Component Sanity Check
# ---------------------------------------------------------------------------

def _fill(im: Image.Image, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
    px = im.load()
    w, h = im.size
    for y in range(max(0, y0), min(h, y1)):
        for x in range(max(0, x0), min(w, x1)):
            px[x, y] = col


def _set(im: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    w, h = im.size
    if 0 <= x < w and 0 <= y < h:
        im.putpixel((x, y), col)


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
# 6 Bespoke Signature Hero Parts (`m001_*`)
# ---------------------------------------------------------------------------

def _make_m001_door_ramen_noren_2x1() -> Image.Image:
    """32x16 Showa ramen shop entrance with crimson 4-panel noren & warm amber interior."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    dw_out, dw_mid = rc("darkwood", 0), rc("darkwood", 2)
    cd_lo, cd_mid, cd_hi = rc("cedar", 1), rc("cedar", 3), rc("cedar", 5)
    rd_out, rd_dk, rd_mid, rd_hi = rc("red", 0), rc("red", 1), rc("red", 3), rc("red", 4)
    cr_lo, cr_mid, cr_hi = rc("cream", 3), rc("cream", 5), rc("cream", 6)
    yl_mid, yl_hi = rc("yellow", 3), rc("yellow", 5)

    # Outer timber jamb & recessed sliding wood door
    _fill(im, 2, 1, 30, 16, dw_out)
    _fill(im, 3, 2, 29, 15, cd_lo)
    # Warm glowing interior frosted glass panes visible beneath curtain (y=8..14)
    _fill(im, 4, 8, 28, 14, dw_mid)
    for gx in (5, 9, 13, 18, 22, 26):
        _fill(im, gx, 9, gx + 2, 13, yl_mid)
        _set(im, gx, 9, yl_hi)
    _fill(im, 4, 11, 28, 12, cd_mid)
    _fill(im, 15, 8, 17, 14, dw_out)

    # Flush stone threshold step (y=14..15)
    _fill(im, 1, 14, 31, 15, rc("stone", 5))
    _fill(im, 1, 15, 31, 16, rc("stone", 1))

    # Bamboo hanging pole across top (y=0..2)
    _fill(im, 1, 0, 31, 1, dw_out)
    _fill(im, 1, 1, 31, 2, cd_hi)
    _fill(im, 1, 2, 31, 3, cd_lo)

    # 4 crimson ramen noren flaps (y=2..9) with cream hem and abstract bowl/swirl motif
    flaps = [(3, 9), (10, 16), (17, 23), (24, 29)]
    for idx, (x0, x1) in enumerate(flaps):
        _set(im, x0 + 1, 1, rd_out)
        _set(im, x1 - 2, 1, rd_out)
        _fill(im, x0, 2, x1, 9, rd_mid)
        _fill(im, x0, 2, x1, 3, rd_hi)
        _fill(im, x0, 7, x1, 8, cr_mid)  # cream lower border band
        _fill(im, x0, 8, x1, 9, rd_dk)   # bottom hem shadow
        cx = (x0 + x1) // 2
        if idx in (1, 2):
            # Abstract cream ramen bowl/swirl crest
            _fill(im, cx - 1, 4, cx + 1, 6, cr_hi)
            _set(im, cx, 5, yl_hi)
        else:
            _set(im, cx, 4, cr_hi)
            _set(im, cx, 5, cr_lo)
        _fill(im, x0, 9, x1, 10, dw_out)  # cast shadow under curtain

    # Warm amber interior light peeking through vertical slits
    for sx in (9, 16, 23):
        _fill(im, sx, 3, sx + 1, 9, yl_mid)
        _set(im, sx, 3, dw_out)
    return im


def _make_m001_door_izakaya_chochin_2x1() -> Image.Image:
    """32x16 Izakaya entrance with indigo half-noren + twin glowing red chochin lanterns."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    dw_out, dw_lo, dw_mid = rc("darkwood", 0), rc("darkwood", 1), rc("darkwood", 3)
    cd_mid, cd_hi = rc("cedar", 3), rc("cedar", 5)
    nv_dk, nv_mid, nv_hi = rc("navy", 1), rc("navy", 2), rc("navy", 4)
    rd_out, rd_mid, rd_hi = rc("red", 0), rc("red", 3), rc("red", 4)
    or_hi, yl_hi = rc("orange", 4), rc("yellow", 5)
    cr_mid, cr_hi = rc("cream", 4), rc("cream", 6)

    # Continuous darkwood eave header beam across full width (y=0..3)
    _fill(im, 1, 0, 31, 1, dw_out)
    _fill(im, 1, 1, 31, 2, cd_hi)
    _fill(im, 1, 2, 31, 3, dw_mid)

    # Main central recessed timber doorway (x=6..26, y=2..16)
    _fill(im, 6, 2, 26, 16, dw_out)
    _fill(im, 7, 3, 25, 14, dw_lo)
    # Warm glowing shoji koushi door panels behind short noren (y=7..14)
    for gx in (8, 11, 14, 17, 20, 23):
        _fill(im, gx, 7, gx + 2, 13, cr_mid)
        _set(im, gx, 7, yl_hi)
    _fill(im, 7, 10, 25, 11, dw_mid)
    _fill(im, 15, 7, 17, 14, dw_out)

    # 3-panel short indigo izakaya noren (x=7..25, y=2..7)
    for px0, px1 in ((7, 12), (13, 19), (20, 25)):
        _fill(im, px0, 2, px1, 7, nv_mid)
        _fill(im, px0, 2, px1, 3, nv_hi)
        _fill(im, px0, 6, px1, 7, nv_dk)
        _set(im, (px0 + px1) // 2, 4, cr_hi)
        _fill(im, px0, 7, px1, 8, dw_out)

    # Side wooden posts & twin glowing red chochin lanterns at x=1..6 and x=26..31
    _fill(im, 5, 2, 7, 15, dw_out)
    _fill(im, 25, 2, 27, 15, dw_out)
    for lx in (3, 28):
        # Bracket connecting to header beam
        _fill(im, lx - 1, 2, lx + 2, 4, dw_out)
        # Oval glowing paper lantern (y=4..11)
        _fill(im, lx - 2, 4, lx + 3, 11, rd_out)
        _fill(im, lx - 1, 4, lx + 2, 11, rd_mid)
        _fill(im, lx - 2, 5, lx + 3, 10, rd_mid)
        _fill(im, lx - 1, 5, lx + 2, 9, rd_hi)
        _fill(im, lx, 6, lx + 1, 9, or_hi)
        _set(im, lx, 6, yl_hi)
        # Bottom lacquer cap & tiny lantern tassel
        _fill(im, lx - 1, 11, lx + 2, 12, dw_out)
        _set(im, lx, 12, dw_mid)

    # Flush stone step across entrance (y=14..15)
    _fill(im, 5, 14, 27, 15, rc("stone", 5))
    _fill(im, 5, 15, 27, 16, rc("stone", 1))
    return im


def _make_m001_win_sushi_counter_2x1() -> Image.Image:
    """32x16 Hinoki cedar sushi/tempura display & counter window with warm interior glow."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    dw_out, dw_mid = rc("darkwood", 0), rc("darkwood", 2)
    cd_lo, cd_mid, cd_hi, cd_top = rc("cedar", 1), rc("cedar", 3), rc("cedar", 5), rc("cedar", 6)
    gl_dk, gl_mid, gl_hi = rc("glass", 1), rc("glass", 3), rc("glass", 5)
    yl_lo, yl_mid, yl_hi = rc("yellow", 2), rc("yellow", 4), rc("yellow", 5)
    cr_mid, cr_hi = rc("cream", 4), rc("cream", 6)

    # Outer hinoki timber frame (x=1..31, y=1..14)
    _fill(im, 1, 1, 31, 14, dw_out)
    _fill(im, 2, 2, 30, 13, cd_mid)
    _fill(im, 2, 2, 30, 3, cd_top)  # top-left sunlight on cedar brow

    # Flanking vertical koushi wooden lattice side panes (x=3..7 and x=25..29)
    for sx0, sx1 in ((3, 7), (25, 29)):
        _fill(im, sx0, 3, sx1, 12, yl_lo)
        for lx in range(sx0, sx1, 2):
            _fill(im, lx, 3, lx + 1, 12, cd_lo)
        _fill(im, sx0, 7, sx1, 8, cd_mid)

    # Central warm illuminated counter showcase glass (x=8..24, y=3..12)
    _fill(im, 7, 3, 8, 12, dw_out)
    _fill(im, 24, 3, 25, 12, dw_out)
    _fill(im, 8, 3, 24, 12, gl_dk)
    # Warm golden ambient interior backdrop + pendant lamp glow
    _fill(im, 8, 4, 24, 11, yl_lo)
    _fill(im, 9, 5, 23, 10, cr_mid)
    # Two warm interior hanging lamps
    for lamp_x in (12, 19):
        _set(im, lamp_x, 4, dw_mid)
        _fill(im, lamp_x - 1, 5, lamp_x + 2, 6, yl_hi)
        _set(im, lamp_x, 6, cr_hi)
    # Hinoki wooden sushi counter bar inside lower window (y=9..12)
    _fill(im, 8, 9, 24, 10, cd_top)
    _fill(im, 8, 10, 24, 12, cd_lo)
    # Tiny crisp display accents on counter (neta case / dishes)
    _fill(im, 10, 8, 14, 9, gl_hi)
    _set(im, 16, 8, rc("red", 4))
    _set(im, 18, 8, rc("green", 4))
    _set(im, 21, 8, cr_hi)
    # Subtle glass specular diagonal streak
    _set(im, 9, 4, gl_hi)
    _set(im, 10, 5, gl_mid)

    # Cantilevered hinoki exterior windowsill + underside drop shadow (y=12..15)
    _fill(im, 1, 12, 31, 13, cd_hi)
    _fill(im, 1, 13, 31, 14, cd_lo)
    _fill(im, 2, 14, 30, 15, dw_out)
    return im


def _make_m001_awning_bakery_cream_2x1() -> Image.Image:
    """32x16 Warm terracotta-orange & cream scalloped Japanese bakery/patisserie awning."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    br_out, br_lo, br_mid, br_hi = rc("orange", 0), rc("orange", 1), rc("orange", 3), rc("orange", 4)
    cr_lo, cr_mid, cr_hi = rc("cream", 3), rc("cream", 5), rc("cream", 6)
    st_out, st_mid = rc("steel", 0), rc("steel", 3)

    # Iron wall mounting header bar (y=3..4)
    _fill(im, 1, 3, 31, 4, st_out)
    _fill(im, 2, 4, 30, 5, br_out)

    # 3/4 sloped striped canopy (y=5..11)
    for y in range(5, 11):
        for x in range(1, 31):
            is_cream = ((x - 1) // 3) % 2 == 1
            if y == 5:
                col = cr_hi if is_cream else br_hi
            elif y >= 9:
                col = cr_lo if is_cream else br_lo
            else:
                col = cr_mid if is_cream else br_mid
            _set(im, x, y, col)

    # Crisp dark side trim edges & mounting brackets
    _fill(im, 1, 5, 2, 12, br_out)
    _fill(im, 30, 5, 31, 12, br_out)
    _set(im, 2, 11, st_mid)
    _set(im, 29, 11, st_mid)

    # Scalloped valance fringe (y=11..12) + crisp cast shadow (y=13)
    for x in range(1, 31):
        is_cream = ((x - 1) // 3) % 2 == 1
        if (x - 1) % 3 == 0:
            _set(im, x, 11, br_out)
        else:
            _set(im, x, 11, cr_lo if is_cream else br_lo)
            _set(im, x, 12, br_out)
    _fill(im, 2, 13, 30, 14, rc("ink", 1))
    return im


def _make_m001_sign_ramen_bowl_2x1() -> Image.Image:
    """32x16 Iconic Japanese illuminated noodle/donburi shop signboard with pixel bowl emblem."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_mid, st_hi = rc("steel", 0), rc("steel", 3), rc("steel", 5)
    rd_out, rd_dk, rd_mid, rd_hi = rc("red", 0), rc("red", 1), rc("red", 3), rc("red", 4)
    yl_mid, yl_hi = rc("yellow", 3), rc("yellow", 5)
    cr_mid, cr_hi = rc("cream", 4), rc("cream", 6)
    wh_hi = rc("white", 6)

    # Outer steel lightbox frame (x=1..31, y=2..14) + top mounting lugs
    _fill(im, 5, 1, 8, 2, st_out)
    _fill(im, 24, 1, 27, 2, st_out)
    _fill(im, 1, 2, 31, 14, st_out)
    _fill(im, 2, 3, 30, 13, st_hi)
    _fill(im, 2, 12, 30, 13, st_mid)

    # Left crimson emblem medallion (x=3..12, y=3..12) with steaming pixel bowl
    _fill(im, 3, 3, 13, 12, rd_dk)
    _fill(im, 3, 3, 13, 4, rd_hi)
    # Twin tiny steam curls (y=4..6)
    _set(im, 6, 4, cr_hi); _set(im, 7, 5, cr_mid)
    _set(im, 9, 4, cr_hi); _set(im, 10, 5, cr_mid)
    # Golden broth top rim (y=7) + white porcelain bowl body (y=8..10) + foot (y=11)
    _fill(im, 5, 7, 11, 8, yl_hi)
    _fill(im, 4, 8, 12, 10, wh_hi)
    _fill(im, 5, 9, 11, 10, rd_mid)  # decorative red bowl stripe
    _fill(im, 6, 10, 10, 11, cr_mid)

    # Right warm backlit ivory fascia (x=13..29, y=3..12) with abstract bold brush strokes
    _fill(im, 13, 3, 29, 12, cr_hi)
    _fill(im, 13, 3, 29, 4, yl_mid)
    # Abstract crisp glyph rhythm (zero real brand logos)
    _fill(im, 15, 5, 18, 10, rd_out)
    _set(im, 16, 7, cr_hi)
    _fill(im, 20, 5, 23, 10, rd_mid)
    _set(im, 21, 6, cr_hi)
    _fill(im, 25, 5, 27, 10, rd_out)
    _fill(im, 15, 10, 27, 11, rd_hi)
    return im


def _make_m001_prop_exhaust_1x1() -> Image.Image:
    """16x16 Grounded stainless-steel commercial kitchen exhaust hood/duct for flat rooftops."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    st_out, st_dk, st_lo, st_mid, st_hi = (
        rc("steel", 0), rc("steel", 1), rc("steel", 2), rc("steel", 4), rc("steel", 6)
    )
    cw_hi = rc("coolwhite", 5)

    # Grounded steel base mounting flange (x=3..13, y=11..15)
    _fill(im, 3, 11, 13, 15, st_out)
    _fill(im, 4, 12, 12, 14, st_mid)
    _set(im, 4, 12, st_hi)
    _set(im, 11, 13, st_dk)

    # Galvanized duct neck (x=5..11, y=7..12)
    _fill(im, 5, 7, 11, 12, st_out)
    _fill(im, 6, 8, 10, 12, st_lo)
    _fill(im, 6, 8, 8, 12, st_mid)

    # 3/4 angled overhanging exhaust cowl hood (x=2..14, y=2..9)
    _fill(im, 2, 2, 14, 9, st_out)
    # Top sloped galvanized lid (y=3..5) catching top-left sunlight
    _fill(im, 3, 3, 13, 5, cw_hi)
    _fill(im, 3, 5, 13, 6, st_hi)
    # Front louvered discharge vent face (y=6..8)
    _fill(im, 3, 6, 13, 8, st_dk)
    for gx in (4, 6, 8, 10):
        _set(im, gx, 6, st_mid)
        _set(im, gx + 1, 7, st_lo)
    return im


def build_bespoke_parts() -> list[str]:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    parts: dict[str, Image.Image] = {
        "m001_door_ramen_noren_2x1": _make_m001_door_ramen_noren_2x1(),
        "m001_door_izakaya_chochin_2x1": _make_m001_door_izakaya_chochin_2x1(),
        "m001_win_sushi_counter_2x1": _make_m001_win_sushi_counter_2x1(),
        "m001_awning_bakery_cream_2x1": _make_m001_awning_bakery_cream_2x1(),
        "m001_sign_ramen_bowl_2x1": _make_m001_sign_ramen_bowl_2x1(),
        "m001_prop_exhaust_1x1": _make_m001_prop_exhaust_1x1(),
    }
    saved: list[str] = []
    for pid, im in parts.items():
        _check_single_component(im, pid)
        verify_modern_part(im, pid)
        save_modern_part(im, PARTS_DIR / f"{pid}.png", check_dark0=True)
        saved.append(pid)
    return saved


# ---------------------------------------------------------------------------
# Architectural Stamp Helpers (Guaranteed >= 2-row 3/4 Roof Depth)
# ---------------------------------------------------------------------------

def flat_deck(prefix: str, x: int, y: int, w: int, h: int) -> dict[str, Any]:
    assert h >= 2 and w >= 2, f"flat_deck requires w>=2, h>=2 (got {w}x{h})"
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


def sloped_roof(prefix: str, x: int, y: int, w: int, rows: int = 2) -> list[dict[str, Any]]:
    assert rows >= 2 and w >= 2, f"sloped_roof requires rows>=2, w>=2 (got rows={rows}, w={w})"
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
    for ry in range(y + 1, y + rows - 1):
        out.append({
            "macro": "wall_span",
            "x": x,
            "y": ry,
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


def wall_span(prefix: str, x: int, y: int, w: int, *, gf: bool = False) -> dict[str, Any]:
    assert w >= 2, f"wall_span requires w>=2 (got {w})"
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


def wall_block(prefix: str, x: int, y0: int, y1_excl: int, w: int, *, bottom_gf: bool = True) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for y in range(y0, y1_excl):
        out.append(wall_span(prefix, x, y, w, gf=(bottom_gf and y == y1_excl - 1)))
    return out


def st(part: str, x: int, y: int) -> dict[str, Any]:
    return {"part": part, "x": x, "y": y}


# ---------------------------------------------------------------------------
# 20 Distinct Japanese Shotengai Food & Dining Buildings
# ---------------------------------------------------------------------------

def build_20_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = [
        # 1. Ramen Shop (6x6) — Showa tiled facade, concrete roof deck, rooftop billboard & exhaust
        {
            "id": "m001_ramen_shop",
            "nameKo": "쇼와 라멘집",
            "nameEn": "Showa Ramen Shop",
            "category": "commercial",
            "style": "jp-shotengai",
            "interior": "restaurant",
            "width": 6,
            "height": 6,
            "tags": ["food", "dining", "ramen", "shotengai", "라멘", "식당", "상점가"],
            "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
            "stamps": [
                flat_deck("jp_deck_conc", 0, 0, 6, 2),
                st("jp_prop_billboard_2x1", 2, 0),
                st("m001_prop_exhaust_1x1", 1, 1),
                st("jp_prop_hvac", 4, 1),
                *wall_block("jp_wall_tile", 0, 2, 6, 6),
                st("jp_win_casement_lit", 1, 2),
                st("jp_win_casement", 3, 2),
                st("jp_sign_neon_v_1x2", 5, 2),
                st("m001_sign_ramen_bowl_2x1", 1, 3),
                st("jp_awning_red_2x1", 1, 4),
                st("jp_prop_lanterns_2x1", 3, 4),
                st("jp_prop_vending_1x1", 0, 5),
                st("m001_door_ramen_noren_2x1", 1, 5),
                st("jp_win_shop_2x1", 3, 5),
            ],
        },

        # 2. Izakaya (7x6) — Stepped 2F kawara machiya + 1F flat-metal side kitchen annex
        {
            "id": "m001_izakaya",
            "nameKo": "뒷골목 이자카야",
            "nameEn": "Alleyway Izakaya",
            "category": "commercial",
            "style": "jp-machiya",
            "interior": "tavern",
            "width": 7,
            "height": 6,
            "tags": ["food", "dining", "izakaya", "bar", "이자카야", "선술집", "상점가"],
            "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
            "stamps": [
                *sloped_roof("jp_roof_kawara", 0, 0, 5, rows=2),
                *wall_block("jp_wall_machiya", 0, 2, 6, 5),
                flat_deck("jp_deck_metal", 5, 2, 2, 2),
                st("m001_prop_exhaust_1x1", 5, 2),
                *wall_block("jp_wall_machiya", 5, 4, 6, 2),
                st("jp_win_shoji", 1, 2),
                st("jp_win_lattice", 2, 2),
                st("jp_sign_neon_v_1x2", 4, 2),
                st("jp_sign_horiz_2x1", 1, 3),
                st("jp_prop_lanterns_2x1", 1, 4),
                st("jp_prop_lanterns_2x1", 3, 4),
                st("m001_door_izakaya_chochin_2x1", 1, 5),
                st("m001_win_sushi_counter_2x1", 3, 5),
                st("jp_prop_vending_1x1", 5, 5),
            ],
        },

        # 3. Sushi Bar (6x6) — Deep 3-row verdigris copper sloped roof over refined hinoki timber
        {
            "id": "m001_sushi_bar",
            "nameKo": "히노키 스시바",
            "nameEn": "Hinoki Sushi Bar",
            "category": "commercial",
            "style": "jp-traditional",
            "interior": "restaurant",
            "width": 6,
            "height": 6,
            "tags": ["food", "dining", "sushi", "스시", "초밥", "일식당"],
            "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
            "stamps": [
                *sloped_roof("jp_roof_copper", 0, 0, 6, rows=3),
                *wall_block("jp_wall_machiya", 0, 3, 6, 6),
                st("jp_win_lattice", 1, 3),
                st("jp_win_shoji", 2, 3),
                st("jp_win_shoji", 3, 3),
                st("jp_win_lattice", 4, 3),
                st("jp_awning_navy_2x1", 1, 4),
                st("jp_awning_navy_2x1", 3, 4),
                st("jp_door_noren_2x1", 1, 5),
                st("m001_win_sushi_counter_2x1", 3, 5),
            ],
        },

        # 4. Udon/Soba House (7x7) — 3-row kawara roof, stucco 2F over machiya 1F (kura-zukuri)
        {
            "id": "m001_udon_soba",
            "nameKo": "전통 우동·소바집",
            "nameEn": "Traditional Udon & Soba House",
            "category": "commercial",
            "style": "jp-machiya",
            "interior": "restaurant",
            "width": 7,
            "height": 7,
            "tags": ["food", "dining", "udon", "soba", "우동", "소바", "면요리"],
            "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}],
            "stamps": [
                *sloped_roof("jp_roof_kawara", 0, 0, 7, rows=3),
                *wall_block("jp_wall_stucco", 0, 3, 5, 7, bottom_gf=False),
                *wall_block("jp_wall_machiya", 0, 5, 7, 7),
                st("jp_win_shoji", 1, 3),
                st("jp_win_shoji", 3, 3),
                st("jp_win_shoji", 5, 3),
                st("m001_sign_ramen_bowl_2x1", 2, 4),
                st("jp_awning_navy_2x1", 1, 5),
                st("jp_prop_lanterns_2x1", 4, 5),
                st("jp_door_noren_2x1", 1, 6),
                st("m001_win_sushi_counter_2x1", 4, 6),
            ],
        },

        # 5. Yakitori Alley Shop (5x5) — Narrow brick alley shop, metal roof deck + exhaust vent
        {
            "id": "m001_yakitori_shop",
            "nameKo": "숯불 야키토리집",
            "nameEn": "Charcoal Yakitori Shop",
            "category": "commercial",
            "style": "jp-shotengai",
            "interior": "tavern",
            "width": 5,
            "height": 5,
            "tags": ["food", "dining", "yakitori", "alley", "야키토리", "꼬치구이"],
            "doorEvents": [{"x": 1, "y": 4, "w": 2, "h": 1}],
            "stamps": [
                flat_deck("jp_deck_metal", 0, 0, 5, 2),
                st("m001_prop_exhaust_1x1", 1, 0),
                st("jp_prop_hvac", 3, 1),
                *wall_block("jp_wall_brick", 0, 2, 5, 5),
                st("jp_win_casement_lit", 1, 2),
                st("jp_win_casement", 2, 2),
                st("jp_sign_neon_v_1x2", 4, 2),
                st("jp_prop_lanterns_2x1", 1, 3),
                st("m001_door_izakaya_chochin_2x1", 1, 4),
                st("jp_win_lattice", 3, 4),
            ],
        },

        # 6. Takoyaki Stand-Shop (5x5) — Compact blue ao-gawara roof, bright red/white awnings
        {
            "id": "m001_takoyaki_shop",
            "nameKo": "타코야키 코너점",
            "nameEn": "Takoyaki Corner Shop",
            "category": "commercial",
            "style": "jp-shotengai",
            "interior": "shop",
            "width": 5,
            "height": 5,
            "tags": ["food", "streetfood", "takoyaki", "타코야키", "분식", "간식"],
            "doorEvents": [{"x": 1, "y": 4, "w": 1, "h": 1}],
            "stamps": [
                *sloped_roof("jp_roof_blue", 0, 0, 5, rows=2),
                *wall_block("jp_wall_stucco", 0, 2, 5, 5),
                st("jp_sign_horiz_2x1", 1, 2),
                st("jp_win_casement_lit", 3, 2),
                st("jp_awning_red_2x1", 1, 3),
                st("jp_awning_red_2x1", 3, 3),
                st("jp_door_sliding_1x1", 1, 4),
                st("jp_win_shop_2x1", 2, 4),
            ],
        },

        # 7. Kissaten Cafe (6x7) — Akarenga red brick Showa coffeehouse, green awning & skylight
        {
            "id": "m001_kissaten_cafe",
            "nameKo": "레트로 킷사텐 다방",
            "nameEn": "Retro Kissaten Cafe",
            "category": "commercial",
            "style": "jp-showa-brick",
            "interior": "cafe",
            "width": 6,
            "height": 7,
            "tags": ["food", "cafe", "coffee", "kissaten", "킷사텐", "카페", "다방"],
            "doorEvents": [{"x": 1, "y": 6, "w": 1, "h": 1}],
            "stamps": [
                flat_deck("jp_deck_conc", 0, 0, 6, 2),
                st("gl_prop_skylight_2x1", 1, 0),
                st("jp_prop_antenna", 4, 1),
                *wall_block("jp_wall_brick", 0, 2, 7, 6),
                st("gl_win_arched", 1, 2),
                st("jp_win_casement_lit", 2, 2),
                st("gl_win_arched", 4, 2),
                st("jp_win_casement_lit", 1, 4),
                st("jp_win_casement_lit", 3, 4),
                st("jp_sign_neon_v2_1x2", 5, 3),
                st("jp_awning_green_2x1", 1, 5),
                st("jp_awning_green_2x1", 3, 5),
                st("jp_door_sliding_1x1", 1, 6),
                st("jp_win_shop_2x1", 2, 6),
                st("jp_win_casement_lit", 4, 6),
            ],
        },

        # 8. Wagashi Sweets Shop (7x6) — Deep 3-row blue ao-gawara roof & Kyoto koushi lattice
        {
            "id": "m001_wagashi_shop",
            "nameKo": "화과자 노포",
            "nameEn": "Wagashi Sweets Shop",
            "category": "commercial",
            "style": "jp-machiya",
            "interior": "shop",
            "width": 7,
            "height": 6,
            "tags": ["food", "sweets", "wagashi", "화과자", "디저트", "전통과자"],
            "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
            "stamps": [
                *sloped_roof("jp_roof_blue", 0, 0, 7, rows=3),
                *wall_block("jp_wall_machiya", 0, 3, 6, 7),
                st("jp_win_lattice", 1, 3),
                st("jp_win_lattice", 2, 3),
                st("jp_win_lattice", 4, 3),
                st("jp_win_lattice", 5, 3),
                st("jp_awning_green_2x1", 1, 4),
                st("jp_awning_green_2x1", 4, 4),
                st("jp_door_noren_2x1", 1, 5),
                st("m001_win_sushi_counter_2x1", 4, 5),
            ],
        },

        # 9. Tonkatsu Eatery (6x6) — Stucco 2F eatery with recessed balconies, tank & exhaust
        {
            "id": "m001_tonkatsu_eatery",
            "nameKo": "돈카츠 전문점",
            "nameEn": "Tonkatsu Eatery",
            "category": "commercial",
            "style": "jp-shotengai",
            "interior": "restaurant",
            "width": 6,
            "height": 6,
            "tags": ["food", "dining", "tonkatsu", "돈카츠", "돈가스", "정식"],
            "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
            "stamps": [
                flat_deck("jp_deck_conc", 0, 0, 6, 2),
                st("jp_prop_tank", 1, 0),
                st("jp_prop_billboard_2x1", 2, 0),
                st("m001_prop_exhaust_1x1", 4, 0),
                *wall_block("jp_wall_stucco", 0, 2, 6, 6),
                st("jp_win_balc", 1, 2),
                st("jp_win_casement_lit", 3, 2),
                st("jp_win_balc", 4, 2),
                st("m001_sign_ramen_bowl_2x1", 2, 3),
                st("jp_awning_navy_2x1", 1, 4),
                st("jp_awning_navy_2x1", 3, 4),
                st("m001_door_ramen_noren_2x1", 1, 5),
                st("jp_win_shop_2x1", 3, 5),
            ],
        },

        # 10. Curry House (6x7) — 3F Jinbocho brick-over-stucco curry house with solar + warm awning
        {
            "id": "m001_curry_house",
            "nameKo": "쇼와 카레하우스",
            "nameEn": "Showa Curry House",
            "category": "commercial",
            "style": "jp-shotengai",
            "interior": "restaurant",
            "width": 6,
            "height": 7,
            "tags": ["food", "dining", "curry", "카레", "경양식", "식당"],
            "doorEvents": [{"x": 1, "y": 6, "w": 1, "h": 1}],
            "stamps": [
                flat_deck("jp_deck_metal", 0, 0, 6, 2),
                st("jp_prop_solar_2x1", 1, 0),
                st("m001_prop_exhaust_1x1", 4, 1),
                *wall_block("jp_wall_brick", 0, 2, 5, 6, bottom_gf=False),
                *wall_block("jp_wall_stucco", 0, 5, 7, 6),
                st("jp_win_casement", 1, 2),
                st("jp_win_casement_lit", 3, 2),
                st("jp_win_ribbon", 1, 3),
                st("jp_win_ribbon", 2, 3),
                st("jp_win_ribbon", 3, 3),
                st("jp_sign_neon_v_1x2", 5, 2),
                st("jp_sign_horiz_2x1", 1, 4),
                st("m001_awning_bakery_cream_2x1", 1, 5),
                st("m001_awning_bakery_cream_2x1", 3, 5),
                st("jp_door_sliding_1x1", 1, 6),
                st("jp_win_shop_2x1", 2, 6),
                st("jp_prop_vending_1x1", 4, 6),
            ],
        },

        # 11. Bakery (7x6) — Terracotta sloped roof pan-ya with arched windows & cream awnings
        {
            "id": "m001_bakery",
            "nameKo": "상점가 베이커리",
            "nameEn": "Shotengai Bakery",
            "category": "commercial",
            "style": "jp-western",
            "interior": "bakery",
            "width": 7,
            "height": 6,
            "tags": ["food", "bakery", "bread", "빵집", "베이커리", "제과점"],
            "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
            "stamps": [
                *sloped_roof("gl_roof_terra", 0, 0, 7, rows=2),
                *wall_block("jp_wall_stucco", 0, 2, 6, 7),
                st("gl_win_arched", 1, 2),
                st("gl_win_arched", 3, 2),
                st("gl_win_arched", 5, 2),
                st("jp_sign_horiz_2x1", 2, 3),
                st("m001_awning_bakery_cream_2x1", 1, 4),
                st("m001_awning_bakery_cream_2x1", 4, 4),
                st("gl_door_civic_2x1", 1, 5),
                st("jp_win_shop_2x1", 4, 5),
            ],
        },

        # 12. Okonomiyaki Grill (7x7) — Stepped 2.5F Osaka teppan building with dual neon blades
        {
            "id": "m001_okonomiyaki_grill",
            "nameKo": "철판 오코노미야키집",
            "nameEn": "Teppan Okonomiyaki Grill",
            "category": "commercial",
            "style": "jp-shotengai",
            "interior": "restaurant",
            "width": 7,
            "height": 7,
            "tags": ["food", "dining", "okonomiyaki", "teppan", "오코노미야키", "철판요리"],
            "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}],
            "stamps": [
                flat_deck("jp_deck_conc", 0, 0, 5, 2),
                st("jp_prop_billboard_2x1", 1, 0),
                st("m001_prop_exhaust_1x1", 3, 1),
                *wall_block("jp_wall_tile", 0, 2, 7, 5),
                flat_deck("jp_deck_conc", 5, 2, 2, 2),
                st("jp_prop_hvac", 5, 2),
                *wall_block("jp_wall_tile", 5, 4, 7, 2),
                st("jp_win_casement_lit", 1, 2),
                st("jp_win_casement", 2, 2),
                st("jp_sign_neon_v_1x2", 4, 2),
                st("jp_win_balc", 1, 4),
                st("jp_win_balc", 2, 4),
                st("jp_sign_neon_v2_1x2", 6, 4),
                st("jp_awning_red_2x1", 1, 5),
                st("jp_prop_lanterns_2x1", 3, 5),
                st("m001_door_ramen_noren_2x1", 1, 6),
                st("jp_win_shop_2x1", 3, 6),
                st("jp_prop_vending_1x1", 5, 6),
            ],
        },

        # 13. Matcha Teahouse (8x7) — Copper roof pavilion + okujou rooftop garden wing
        {
            "id": "m001_matcha_teahouse",
            "nameKo": "말차 찻집",
            "nameEn": "Matcha Teahouse",
            "category": "commercial",
            "style": "jp-traditional",
            "interior": "cafe",
            "width": 8,
            "height": 7,
            "tags": ["food", "tea", "matcha", "cafe", "말차", "찻집", "다실"],
            "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}],
            "stamps": [
                *sloped_roof("jp_roof_copper", 0, 0, 5, rows=3),
                *wall_block("jp_wall_machiya", 0, 3, 7, 5),
                flat_deck("jp_deck_garden", 5, 2, 3, 2),
                *wall_block("jp_wall_machiya", 5, 4, 7, 3),
                st("jp_win_shoji", 1, 3),
                st("jp_win_shoji", 2, 3),
                st("jp_win_shoji", 3, 3),
                st("jp_win_lattice", 6, 4),
                st("jp_awning_green_2x1", 1, 5),
                st("jp_awning_green_2x1", 5, 5),
                st("jp_door_noren_2x1", 1, 6),
                st("m001_win_sushi_counter_2x1", 3, 6),
                st("jp_win_shoji", 6, 6),
            ],
        },

        # 14. Bento Shop (5x6) — Compact modern tile bento storefront with konbini auto door
        {
            "id": "m001_bento_shop",
            "nameKo": "도시락 전문점",
            "nameEn": "Daily Bento Shop",
            "category": "commercial",
            "style": "jp-modern",
            "interior": "shop",
            "width": 5,
            "height": 6,
            "tags": ["food", "bento", "takeout", "도시락", "벤또", "반찬"],
            "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
            "stamps": [
                flat_deck("jp_deck_conc", 0, 0, 5, 2),
                st("jp_prop_tank", 1, 0),
                st("jp_prop_hvac", 3, 1),
                *wall_block("jp_wall_tile", 0, 2, 6, 5),
                st("jp_win_ribbon", 1, 2),
                st("jp_win_ribbon", 2, 2),
                st("jp_win_ribbon", 3, 2),
                st("jp_sign_horiz_2x1", 1, 3),
                st("jp_awning_green_2x1", 1, 4),
                st("jp_door_konbini_2x1", 1, 5),
                st("jp_prop_vending_1x1", 3, 5),
            ],
        },

        # 15. Craft Sake Bar (6x7) — Modern glass upper lounge over machiya timber lower bar
        {
            "id": "m001_sake_bar",
            "nameKo": "크래프트 사케바",
            "nameEn": "Craft Sake Bar",
            "category": "commercial",
            "style": "jp-modern-fusion",
            "interior": "tavern",
            "width": 6,
            "height": 7,
            "tags": ["food", "bar", "sake", "craft", "사케바", "주점", "양조"],
            "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}],
            "stamps": [
                flat_deck("jp_deck_metal", 0, 0, 6, 2),
                st("jp_prop_antenna", 1, 0),
                st("jp_prop_hvac", 4, 0),
                *wall_block("jp_wall_glass", 0, 2, 4, 6, bottom_gf=False),
                *wall_block("jp_wall_machiya", 0, 4, 7, 6),
                st("jp_win_ribbon", 1, 2),
                st("jp_win_ribbon", 2, 2),
                st("jp_win_ribbon", 3, 2),
                st("jp_win_balc", 1, 3),
                st("jp_win_balc", 3, 3),
                st("jp_sign_neon_v2_1x2", 5, 2),
                st("jp_prop_lanterns_2x1", 1, 5),
                st("jp_awning_navy_2x1", 3, 5),
                st("m001_door_izakaya_chochin_2x1", 1, 6),
                st("m001_win_sushi_counter_2x1", 3, 6),
            ],
        },

        # 16. Gyoza Diner (6x5) — Bustling low 1.5F kawara-roofed gyoza & chuka diner
        {
            "id": "m001_gyoza_diner",
            "nameKo": "야키교자 식당",
            "nameEn": "Yaki-Gyoza Diner",
            "category": "commercial",
            "style": "jp-shotengai",
            "interior": "restaurant",
            "width": 6,
            "height": 5,
            "tags": ["food", "dining", "gyoza", "교자", "만두", "중화식당"],
            "doorEvents": [{"x": 1, "y": 4, "w": 2, "h": 1}],
            "stamps": [
                *sloped_roof("jp_roof_kawara", 0, 0, 6, rows=2),
                *wall_block("jp_wall_stucco", 0, 2, 5, 6),
                st("m001_sign_ramen_bowl_2x1", 1, 2),
                st("jp_sign_horiz_2x1", 3, 2),
                st("jp_awning_red_2x1", 1, 3),
                st("jp_prop_lanterns_2x1", 3, 3),
                st("m001_door_ramen_noren_2x1", 1, 4),
                st("jp_win_shop_2x1", 3, 4),
            ],
        },

        # 17. Tempura House (7x6) — Symmetric Asakusa kawara-roofed tempura dining house
        {
            "id": "m001_tempura_house",
            "nameKo": "덴푸라 정식집",
            "nameEn": "Tempura House",
            "category": "commercial",
            "style": "jp-traditional",
            "interior": "restaurant",
            "width": 7,
            "height": 6,
            "tags": ["food", "dining", "tempura", "덴푸라", "튀김", "정식"],
            "doorEvents": [{"x": 2, "y": 5, "w": 2, "h": 1}],
            "stamps": [
                *sloped_roof("jp_roof_kawara", 0, 0, 7, rows=2),
                *wall_block("jp_wall_machiya", 0, 2, 6, 7),
                st("jp_win_shoji", 1, 2),
                st("jp_win_shoji", 3, 2),
                st("jp_win_shoji", 5, 2),
                st("jp_win_lattice", 2, 3),
                st("jp_win_lattice", 4, 3),
                st("jp_awning_navy_2x1", 1, 4),
                st("jp_awning_navy_2x1", 4, 4),
                st("jp_win_lattice", 1, 5),
                st("jp_door_noren_2x1", 2, 5),
                st("m001_win_sushi_counter_2x1", 4, 5),
            ],
        },

        # 18. Oyakodon Shop (5x6) — Cozy copper-roofed donburi house with bowl signage
        {
            "id": "m001_oyakodon_shop",
            "nameKo": "오야코동 덮밥집",
            "nameEn": "Oyakodon Rice Bowl Shop",
            "category": "commercial",
            "style": "jp-machiya",
            "interior": "restaurant",
            "width": 5,
            "height": 6,
            "tags": ["food", "dining", "oyakodon", "donburi", "오야코동", "덮밥"],
            "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
            "stamps": [
                *sloped_roof("jp_roof_copper", 0, 0, 5, rows=2),
                *wall_block("jp_wall_stucco", 0, 2, 4, 5, bottom_gf=False),
                *wall_block("jp_wall_machiya", 0, 4, 6, 5),
                st("jp_win_shoji", 1, 2),
                st("jp_win_shoji", 3, 2),
                st("m001_sign_ramen_bowl_2x1", 1, 3),
                st("jp_prop_lanterns_2x1", 1, 4),
                st("jp_door_noren_2x1", 1, 5),
                st("jp_win_lattice", 3, 5),
            ],
        },

        # 19. Patisserie (8x7) — Stepped teal-roofed brick salon + right garden-terrace glass cafe
        {
            "id": "m001_patisserie",
            "nameKo": "양과자 파티스리",
            "nameEn": "Japanese Patisserie",
            "category": "commercial",
            "style": "jp-western",
            "interior": "bakery",
            "width": 8,
            "height": 7,
            "tags": ["food", "sweets", "patisserie", "cake", "파티스리", "케이크", "양과자"],
            "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}],
            "stamps": [
                *sloped_roof("gl_roof_teal", 0, 0, 5, rows=2),
                *wall_block("jp_wall_brick", 0, 2, 7, 5),
                flat_deck("jp_deck_garden", 5, 2, 3, 2),
                *wall_block("jp_wall_glass", 5, 4, 7, 3),
                st("gl_win_arched", 1, 2),
                st("gl_win_arched", 3, 2),
                st("jp_win_balc", 1, 3),
                st("jp_win_balc", 3, 3),
                st("jp_win_ribbon", 5, 4),
                st("jp_win_ribbon", 6, 4),
                st("m001_awning_bakery_cream_2x1", 1, 5),
                st("m001_awning_bakery_cream_2x1", 5, 5),
                st("gl_door_civic_2x1", 1, 6),
                st("jp_win_shop_2x1", 3, 6),
                st("jp_win_shop_2x1", 5, 6),
            ],
        },

        # 20. 3F Corner Food Arcade (10x9) — Flagship multi-tenant shotengai food hall with penthouse deck
        {
            "id": "m001_corner_food_arcade",
            "nameKo": "3층 코너 먹자 아케이드",
            "nameEn": "3F Corner Food Arcade",
            "category": "commercial",
            "style": "jp-shotengai",
            "interior": "food-hall",
            "width": 10,
            "height": 9,
            "tags": ["food", "arcade", "yokocho", "foodhall", "먹자골목", "아케이드", "상가"],
            "doorEvents": [
                {"x": 1, "y": 8, "w": 2, "h": 1},
                {"x": 5, "y": 8, "w": 2, "h": 1},
            ],
            "stamps": [
                flat_deck("jp_deck_conc", 0, 0, 10, 3),
                st("jp_prop_penthouse_2x2", 1, 0),
                st("jp_prop_billboard_2x1", 4, 0),
                st("jp_prop_tank", 7, 0),
                st("jp_prop_antenna", 8, 0),
                st("jp_prop_hvac", 4, 1),
                st("jp_prop_hvac", 6, 1),
                st("m001_prop_exhaust_1x1", 8, 1),
                *wall_block("jp_wall_glass", 0, 3, 5, 10, bottom_gf=False),
                *wall_block("jp_wall_tile", 0, 5, 9, 10),
                st("jp_sign_neon_v_1x2", 0, 3),
                st("jp_win_ribbon", 1, 3),
                st("jp_win_ribbon", 2, 3),
                st("jp_win_ribbon", 3, 3),
                st("jp_win_ribbon", 5, 3),
                st("jp_win_ribbon", 6, 3),
                st("jp_win_ribbon", 7, 3),
                st("jp_sign_neon_v2_1x2", 9, 3),
                st("jp_win_balc", 1, 4),
                st("jp_win_balc", 3, 4),
                st("jp_win_balc", 5, 4),
                st("jp_win_balc", 7, 4),
                st("jp_win_casement_lit", 1, 5),
                st("jp_win_casement_lit", 3, 5),
                st("jp_win_casement_lit", 5, 5),
                st("jp_win_casement_lit", 7, 5),
                st("m001_sign_ramen_bowl_2x1", 1, 6),
                st("jp_sign_horiz_2x1", 4, 6),
                st("jp_prop_lanterns_2x1", 7, 6),
                st("jp_awning_red_2x1", 1, 7),
                st("jp_awning_navy_2x1", 4, 7),
                st("m001_awning_bakery_cream_2x1", 7, 7),
                st("m001_door_ramen_noren_2x1", 1, 8),
                st("jp_win_shop_2x1", 3, 8),
                st("jp_door_konbini_2x1", 5, 8),
                st("m001_win_sushi_counter_2x1", 7, 8),
                st("jp_prop_vending_1x1", 9, 8),
            ],
        },
    ]
    return buildings


def main() -> None:
    bespoke = build_bespoke_parts()
    print(f"[{PACK_ID}] Built {len(bespoke)} bespoke hero parts: {', '.join(bespoke)}")
    buildings = build_20_buildings()
    build_modern_pack(PACK_ID, PACK_CODE, REGION, PACK_TITLE, buildings)


if __name__ == "__main__":
    main()
