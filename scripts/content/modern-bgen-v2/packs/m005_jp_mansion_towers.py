"""Global Modern 2,000 Pack `m005_jp_mansion_towers` — Japan Urban Manshon & Residential Towers (20 buildings).

Generates 6 bespoke `m005_*` 16px modular parts into
`tiledata/modern-city/global2000/packs/m005_jp_mansion_towers/parts/`
and compiles 20 distinct Japanese urban manshon, danchi, setback luxury condos,
and residential towers (widths 6..13, heights 7..13) using `build_modern_pack`.

Run:
    PYTHONPATH=harness/building-gen python3 scripts/content/modern-bgen-v2/packs/m005_jp_mansion_towers.py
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
)

PACK_ID = "m005_jp_mansion_towers"
PACK_CODE = "m005"
REGION = "jp"
PACK_TITLE = "일본 도심 맨션·레지던스 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# Pixel Helpers & Part Integrity Checks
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
    """Verify opaque pixels form a single 8-connected component (zero floating pixels)."""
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
    assert comps == 1, f"{pid}: expected 1 8-connected component, found {comps}"


# ---------------------------------------------------------------------------
# 6 Bespoke `m005_*` Parts (Japanese Urban Manshon & Tower Architecture)
# ---------------------------------------------------------------------------

def _make_m005_door_concierge_2x1() -> Image.Image:
    """32x16 luxury Japanese manshon granite & bronze auto-lock concierge lobby entrance."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_lo, st_mid, st_hi = rc("steel", 0), rc("steel", 1), rc("steel", 3), rc("steel", 5)
    sn_lo, sn_mid, sn_hi = rc("stone", 1), rc("stone", 3), rc("stone", 5)
    gl_dk, gl_mid, gl_hi, gl_top = rc("glass", 1), rc("glass", 3), rc("glass", 5), rc("glass", 6)
    cr_lo, cr_mid, cr_hi = rc("cream", 2), rc("cream", 4), rc("cream", 6)
    yl_mid, yl_hi = rc("yellow", 3), rc("yellow", 5)

    # Outer dark granite surround frame (x=1..31, y=0..16)
    _fill(im, 1, 0, 31, 16, st_out)
    # Cantilevered 3/4 metallic-slate entry canopy (y=0..4)
    _fill(im, 0, 1, 32, 4, st_out)
    _fill(im, 1, 1, 31, 2, st_hi)    # top sunlit canopy edge
    _fill(im, 1, 2, 31, 3, st_mid)   # canopy fascia
    _fill(im, 10, 2, 22, 3, yl_hi)   # subtle warm brushed-brass residence bar
    _fill(im, 1, 3, 31, 4, st_lo)    # canopy soffit shadow

    # Granite side pilasters (x=2..5 and x=27..30, y=4..14)
    _fill(im, 2, 4, 6, 14, sn_mid)
    _fill(im, 2, 4, 3, 14, sn_hi)
    _fill(im, 26, 4, 30, 14, sn_mid)
    _fill(im, 26, 4, 27, 14, sn_hi)
    # Wall-mounted bronze intercom/auto-lock security panel on left pilaster + lobby sconce on right
    _fill(im, 3, 8, 5, 11, st_out)
    _set(im, 4, 8, yl_hi)
    _set(im, 4, 9, gl_hi)
    _set(im, 4, 10, st_hi)
    _fill(im, 27, 6, 29, 9, st_out)
    _set(im, 28, 7, cr_hi)
    _set(im, 28, 8, yl_mid)

    # Recessed double automatic glass lobby doors (x=6..26, y=4..14)
    _fill(im, 6, 4, 26, 14, gl_mid)
    _fill(im, 6, 4, 26, 5, gl_dk)    # recessed header shadow
    # Warm marble concierge vestibule glow visible inside lower half
    _fill(im, 7, 10, 15, 14, cr_lo)
    _fill(im, 17, 10, 25, 14, cr_lo)
    _fill(im, 8, 11, 14, 14, cr_mid)
    _fill(im, 18, 11, 24, 14, cr_mid)
    _fill(im, 10, 11, 13, 12, cr_hi)
    _fill(im, 19, 11, 22, 12, cr_hi)
    # Bronze/steel glass stiles, central seam, and brass push-bars
    _fill(im, 6, 4, 7, 14, st_hi)
    _fill(im, 25, 4, 26, 14, st_hi)
    _fill(im, 15, 4, 17, 14, st_lo)
    _fill(im, 16, 4, 17, 14, st_out)
    _fill(im, 14, 8, 15, 11, yl_mid)
    _fill(im, 17, 8, 18, 11, yl_mid)
    # Crisp diagonal glass highlights
    for k in range(3):
        _set(im, 8 + k, 8 - k, gl_top)
        _set(im, 20 + k, 8 - k, gl_top)

    # Flush granite step threshold & welcome mat (y=14..15)
    _fill(im, 1, 14, 31, 15, sn_hi)
    _fill(im, 8, 14, 24, 15, sn_lo)
    _fill(im, 1, 15, 31, 16, st_out)
    return im


def _make_m005_win_balc_glass_2x1() -> Image.Image:
    """32x16 modern Japanese tower-manshon frosted-glass balustrade double balcony."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_lo, st_mid, st_hi = rc("steel", 0), rc("steel", 2), rc("steel", 4), rc("steel", 6)
    cw_lo, cw_mid, cw_hi = rc("coolwhite", 2), rc("coolwhite", 4), rc("coolwhite", 6)
    gl_dk, gl_mid, gl_hi, gl_top = rc("glass", 1), rc("glass", 3), rc("glass", 5), rc("glass", 6)
    cr_mid = rc("cream", 4)

    # Recessed shadowed loggia opening behind balcony (x=1..31, y=1..14)
    _fill(im, 1, 1, 31, 15, st_out)
    # Top concrete slab soffit shadow + recessed sliding patio glass doors (y=2..9)
    _fill(im, 2, 2, 30, 3, st_lo)
    _fill(im, 2, 3, 30, 9, gl_dk)
    _fill(im, 3, 3, 14, 9, gl_mid)
    _fill(im, 18, 3, 29, 9, gl_mid)
    # Warm subtle interior glow on left apartment pane + cool reflection on right
    _fill(im, 5, 5, 12, 8, cr_mid)
    _set(im, 4, 4, gl_hi)
    _set(im, 20, 4, gl_top)
    _set(im, 21, 5, gl_hi)
    # Center aluminum partition column & evacuation board seam (x=15..17)
    _fill(im, 15, 2, 17, 13, cw_mid)
    _fill(im, 16, 2, 17, 13, st_lo)

    # Projecting frosted-glass balcony balustrade across front (x=0..32, y=8..14)
    _fill(im, 0, 8, 32, 15, st_out)
    # Sunlit aluminum handrail cap (y=8)
    _fill(im, 1, 8, 31, 9, cw_hi)
    # Semi-opaque frosted sky-glass panels (y=9..13) with vertical aluminum mullions
    _fill(im, 1, 9, 31, 13, gl_hi)
    _fill(im, 1, 9, 31, 10, gl_top)
    _fill(im, 1, 12, 31, 13, gl_mid)
    for mx in (1, 8, 15, 16, 23, 30):
        _fill(im, mx, 9, mx + 1, 13, st_mid)
    # Concrete balcony floor slab edge & cast bottom shadow (y=13..15)
    _fill(im, 0, 13, 32, 14, cw_lo)
    _fill(im, 1, 13, 31, 14, cw_mid)
    _fill(im, 0, 14, 32, 15, st_out)
    return im


def _make_m005_win_balc_danchi_2x1() -> Image.Image:
    """32x16 classic Japanese danchi/manshon concrete veranda with sliding sash & AC condenser."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    cn_out, cn_lo, cn_mid, cn_hi = rc("concrete", 0), rc("concrete", 2), rc("concrete", 4), rc("concrete", 6)
    st_out, st_lo, st_mid, st_hi = rc("steel", 0), rc("steel", 2), rc("steel", 4), rc("steel", 6)
    gl_dk, gl_mid, gl_hi = rc("glass", 1), rc("glass", 3), rc("glass", 5)
    cw_hi = rc("coolwhite", 5)

    # Recessed veranda opening (x=1..31, y=1..15)
    _fill(im, 1, 1, 31, 15, st_out)
    # Top lintel shadow & recessed concrete veranda back wall
    _fill(im, 2, 2, 30, 3, cn_out)
    _fill(im, 2, 3, 30, 9, cn_lo)

    # Twin sliding aluminum-sash apartment doors (x=3..13 and x=15..25, y=3..9)
    for wx0, wx1 in ((3, 13), (15, 25)):
        _fill(im, wx0, 3, wx1, 9, st_mid)
        _fill(im, wx0 + 1, 4, wx1 - 1, 8, gl_mid)
        _fill(im, wx0 + 1, 4, wx0 + 2, 8, gl_hi)
        _fill(im, (wx0 + wx1) // 2, 3, (wx0 + wx1) // 2 + 1, 9, st_hi)
        _fill(im, wx0 + 1, 7, wx1 - 1, 8, gl_dk)

    # Compact tucked veranda AC condenser (shitsugaiki) on far right (x=26..30, y=5..9)
    _fill(im, 26, 5, 30, 9, cw_hi)
    _fill(im, 27, 6, 29, 8, st_lo)
    _set(im, 27, 6, st_mid)

    # Classic slatted aluminum handrail & solid concrete balcony apron (y=8..15)
    _fill(im, 0, 8, 32, 9, st_hi)
    # Open vertical rail bars at y=9
    _fill(im, 0, 9, 32, 10, st_out)
    for bx in range(2, 31, 3):
        _set(im, bx, 9, cw_hi)
    # Solid textured concrete veranda parapet wall (y=10..14)
    _fill(im, 0, 10, 32, 14, cn_mid)
    _fill(im, 0, 10, 32, 11, cn_hi)
    _fill(im, 0, 13, 32, 14, cn_lo)
    # Vertical panel joints + drainage weep hole
    for jx in (0, 15, 31):
        _fill(im, jx, 10, jx + 1, 14, cn_out)
    _set(im, 7, 12, cn_lo)
    _set(im, 23, 12, cn_lo)
    # Cast shadow under veranda slab (y=14..15)
    _fill(im, 0, 14, 32, 15, st_out)
    return im


def _make_m005_win_balc_corner_1x1() -> Image.Image:
    """16x16 Japanese corner wrap balcony with vertical privacy louver & potted greenery."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    st_out, st_lo, st_mid, st_hi = rc("steel", 0), rc("steel", 2), rc("steel", 4), rc("steel", 6)
    cd_lo, cd_mid, cd_hi = rc("cedar", 1), rc("cedar", 3), rc("cedar", 5)
    gl_mid, gl_hi, gl_top = rc("glass", 3), rc("glass", 5), rc("glass", 6)
    fl_lo, fl_mid, fl_hi = rc("foliage", 2), rc("foliage", 4), rc("foliage", 6)
    cw_mid, cw_hi = rc("coolwhite", 4), rc("coolwhite", 6)

    # Outer balcony cavity frame (x=1..15, y=1..15)
    _fill(im, 1, 1, 15, 15, st_out)
    # Recessed window opening (x=2..11, y=2..9)
    _fill(im, 2, 2, 11, 9, gl_mid)
    _fill(im, 2, 2, 11, 3, st_lo)
    _fill(im, 3, 3, 5, 7, gl_hi)
    _set(im, 3, 3, gl_top)
    _fill(im, 6, 3, 7, 9, st_hi)

    # Right-side architectural cedar vertical privacy louver slats (x=11..14, y=2..13)
    _fill(im, 11, 2, 14, 13, cd_lo)
    for lx in (11, 13):
        _fill(im, lx, 2, lx + 1, 13, cd_hi)
    _fill(im, 12, 2, 13, 13, cd_mid)

    # Tiny potted balcony greenery peeking above rail on left (x=2..5, y=6..9)
    _fill(im, 2, 7, 5, 9, fl_mid)
    _set(im, 3, 6, fl_hi)
    _set(im, 4, 7, fl_lo)

    # Front glass-and-aluminum wrap railing + concrete slab lip (x=1..15, y=9..15)
    _fill(im, 1, 9, 15, 10, cw_hi)
    _fill(im, 1, 10, 11, 13, gl_hi)
    _fill(im, 1, 10, 11, 11, gl_top)
    _fill(im, 5, 10, 6, 13, st_mid)
    _fill(im, 1, 13, 15, 14, cw_mid)
    _fill(im, 1, 14, 15, 15, st_out)
    return im


def _make_m005_prop_pergola_2x1() -> Image.Image:
    """32x16 grounded 3/4 Japanese okujou rooftop garden timber pergola & twin planters."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    dw_out, dw_mid = rc("darkwood", 0), rc("darkwood", 2)
    cd_lo, cd_mid, cd_hi = rc("cedar", 2), rc("cedar", 4), rc("cedar", 6)
    sn_lo, sn_mid, sn_hi = rc("stone", 1), rc("stone", 3), rc("stone", 5)
    fl_dk, fl_mid, fl_hi = rc("foliage", 2), rc("foliage", 4), rc("foliage", 6)
    pk_hi, yl_hi = rc("pink", 5), rc("yellow", 5)

    # Top slatted 3/4 timber pergola canopy (x=2..30, y=1..7)
    _fill(im, 2, 1, 30, 7, dw_out)
    _fill(im, 3, 2, 29, 6, cd_mid)
    _fill(im, 3, 2, 29, 3, cd_hi)  # sunlit north crossbeam
    # Slatted louver openings showing shaded wood slats across top
    for sx in range(4, 28, 3):
        _fill(im, sx, 3, sx + 2, 5, cd_hi)
        _fill(im, sx + 2, 3, sx + 3, 5, dw_mid)
    _fill(im, 3, 5, 29, 6, cd_lo)  # front beam bevel

    # Four grounded pergola posts (x=4..6 and x=26..28) extending cleanly down to y=15
    for px0 in (4, 26):
        _fill(im, px0, 7, px0 + 2, 15, dw_out)
        _fill(im, px0, 7, px0 + 1, 14, cd_mid)

    # Central wooden bench under the pergola connecting both sides (x=6..26, y=10..14)
    _fill(im, 8, 10, 24, 13, dw_out)
    _fill(im, 9, 10, 23, 12, cd_hi)
    _fill(im, 9, 12, 23, 13, cd_lo)
    _fill(im, 9, 13, 11, 15, dw_out)
    _fill(im, 21, 13, 23, 15, dw_out)

    # Twin lush rooftop stone planter boxes flanking the posts (x=2..9 and x=23..30, y=9..15)
    for bx0 in (2, 23):
        # Foliage shrubs with sakura/marigold blossom dots
        _fill(im, bx0, 8, bx0 + 7, 12, fl_dk)
        _fill(im, bx0 + 1, 8, bx0 + 6, 11, fl_mid)
        _set(im, bx0 + 2, 8, fl_hi)
        _set(im, bx0 + 4, 9, fl_hi)
        _set(im, bx0 + 3, 9, pk_hi if bx0 == 2 else yl_hi)
        # Stone planter curb grounded at y=11..15
        _fill(im, bx0, 11, bx0 + 7, 15, sn_lo)
        _fill(im, bx0 + 1, 11, bx0 + 6, 12, sn_hi)
        _fill(im, bx0 + 1, 12, bx0 + 6, 14, sn_mid)
        _fill(im, bx0, 14, bx0 + 7, 15, dw_out)

    # Continuous subtle ground deck shadow bar linking planters & bench (y=14..15)
    _fill(im, 2, 14, 30, 15, sn_lo)
    _fill(im, 3, 15, 29, 16, dw_out)
    return im


def _make_m005_prop_sign_manshon_2x1() -> Image.Image:
    """32x16 refined Japanese manshon slate-and-brass architectural lobby nameplate fascia."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_lo, st_mid, st_hi = rc("steel", 0), rc("steel", 1), rc("steel", 3), rc("steel", 5)
    nv_lo, nv_mid = rc("navy", 1), rc("navy", 2)
    yl_lo, yl_mid, yl_hi = rc("yellow", 2), rc("yellow", 4), rc("yellow", 5)
    cr_hi = rc("cream", 6)

    # Grounded architectural plaque mounted cleanly centered on fascia (x=2..30, y=3..13)
    _fill(im, 2, 3, 30, 13, st_out)
    # Sunlit top metal cornice bevel + subtle bottom drop shadow
    _fill(im, 3, 4, 29, 5, st_hi)
    _fill(im, 3, 5, 29, 11, nv_lo)
    _fill(im, 4, 5, 28, 10, nv_mid)
    # Brushed-brass left architectural crest diamond + horizontal abstract lettering bars
    _fill(im, 5, 6, 9, 10, yl_mid)
    _fill(im, 6, 7, 8, 9, yl_hi)
    _set(im, 6, 6, cr_hi)
    # Clean abstract horizontal title bars (zero brand logos)
    _fill(im, 11, 6, 26, 7, cr_hi)
    _fill(im, 11, 8, 22, 9, yl_hi)
    _fill(im, 24, 8, 27, 9, yl_lo)
    # Bottom beveled lip & subtle brass corner pins
    _fill(im, 3, 11, 29, 12, st_mid)
    _fill(im, 2, 12, 30, 13, st_out)
    _set(im, 3, 5, yl_lo)
    _set(im, 28, 5, yl_lo)
    return im


def build_bespoke_parts() -> list[str]:
    """Generate, verify, and save all 6 bespoke `m005_*` parts."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    builders = {
        "m005_door_concierge_2x1": _make_m005_door_concierge_2x1,
        "m005_win_balc_glass_2x1": _make_m005_win_balc_glass_2x1,
        "m005_win_balc_danchi_2x1": _make_m005_win_balc_danchi_2x1,
        "m005_win_balc_corner_1x1": _make_m005_win_balc_corner_1x1,
        "m005_prop_pergola_2x1": _make_m005_prop_pergola_2x1,
        "m005_prop_sign_manshon_2x1": _make_m005_prop_sign_manshon_2x1,
    }
    created: list[str] = []
    for pid, fn in builders.items():
        im = fn()
        _check_single_component(im, pid)
        save_modern_part(im, PARTS_DIR / f"{pid}.png", check_dark0=True)
        created.append(pid)
    return created


# ---------------------------------------------------------------------------
# Modular Stamp Helpers (Strict >= 2 Roof Rows & Grounded Construction)
# ---------------------------------------------------------------------------

def deck_box(deck_prefix: str, x: int, y: int, w: int, h: int) -> dict[str, Any]:
    """Emit a 9-slice parapet roof deck macro; strictly enforces h >= 2 roof rows."""
    assert w >= 2 and h >= 2, f"deck_box({deck_prefix}) requires w>=2, h>=2, got {w}x{h}"
    return {
        "macro": "deck_9slice",
        "x": x,
        "y": y,
        "w": w,
        "h": h,
        "nw": f"{deck_prefix}_nw",
        "n": f"{deck_prefix}_n",
        "ne": f"{deck_prefix}_ne",
        "w_edge": f"{deck_prefix}_w",
        "e_edge": f"{deck_prefix}_e",
        "sw": f"{deck_prefix}_sw",
        "s": f"{deck_prefix}_s",
        "se": f"{deck_prefix}_se",
        "center": [f"{deck_prefix}_cA", f"{deck_prefix}_cB"],
    }


def wall_box(
    wall_prefix: str,
    x: int,
    y: int,
    w: int,
    h: int,
    *,
    ground_bottom: bool = True,
) -> list[dict[str, Any]]:
    """Emit `h` rows of wall_span macros, using `_gf_*` plinth row at bottom if grounded."""
    assert w >= 2 and h >= 1
    out: list[dict[str, Any]] = []
    for dy in range(h):
        gy = y + dy
        if ground_bottom and dy == h - 1:
            out.append({
                "macro": "wall_span",
                "x": x,
                "y": gy,
                "w": w,
                "left": f"{wall_prefix}_gf_l",
                "mids": [f"{wall_prefix}_gf_m"],
                "right": f"{wall_prefix}_gf_r",
            })
        else:
            mids = (
                [f"{wall_prefix}_mA", f"{wall_prefix}_mB"]
                if dy % 2 == 0
                else [f"{wall_prefix}_mB", f"{wall_prefix}_mA"]
            )
            out.append({
                "macro": "wall_span",
                "x": x,
                "y": gy,
                "w": w,
                "left": f"{wall_prefix}_l",
                "mids": mids,
                "right": f"{wall_prefix}_r",
            })
    return out


def st(part: str, x: int, y: int) -> dict[str, Any]:
    return {"part": part, "x": x, "y": y}


def bspec(
    bid: str,
    name_ko: str,
    name_en: str,
    w: int,
    h: int,
    stamps: list[dict[str, Any]],
    doors: list[dict[str, int]],
    *,
    category: str = "residential",
    interior: str = "apartment",
    tags: list[str] | None = None,
) -> dict[str, Any]:
    assert 6 <= w <= 13, f"{bid}: width {w} outside 6..13"
    assert 7 <= h <= 13, f"{bid}: height {h} outside 7..13"
    return {
        "id": bid,
        "nameKo": name_ko,
        "nameEn": name_en,
        "category": category,
        "style": "jp",
        "interior": interior,
        "width": w,
        "height": h,
        "doorEvents": doors,
        "tags": ["manshon", "맨션", "주거", "아파트", "레지던스", *(tags or [])],
        "stamps": stamps,
    }


# ---------------------------------------------------------------------------
# 20 Distinct Japanese Urban Manshon & Residential Towers
# ---------------------------------------------------------------------------

def make_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. 5F Tiled Manshon (8x8) — classic Tokyo ceramic-tiled mid-rise manshon
    s: list[dict[str, Any]] = [
        deck_box("jp_deck_conc", 0, 0, 8, 2),
        *wall_box("jp_wall_tile", 0, 2, 8, 6, ground_bottom=True),
        # Grounded rooftop mechanicals on y=0..1
        st("jp_prop_penthouse_2x2", 1, 0),
        st("jp_prop_tank", 5, 0),
        st("jp_prop_hvac", 6, 1),
        st("jp_prop_antenna", 4, 0),
    ]
    for ry in (2, 3, 4, 5):
        s.extend([
            st("m005_win_balc_danchi_2x1", 1, ry),
            st("jp_win_casement_lit" if ry % 2 == 0 else "jp_win_casement", 3, ry),
            st("jp_win_balc", 4, ry),
            st("m005_win_balc_danchi_2x1", 5, ry),
        ])
    s.extend([
        st("jp_win_balc", 1, 6),
        st("m005_prop_sign_manshon_2x1", 3, 6),
        st("jp_win_balc", 6, 6),
        # 1F entrance + vending alcove + side window
        st("jp_win_casement", 1, 7),
        st("jp_door_apt_1x1", 3, 7),
        st("jp_prop_vending_1x1", 6, 7),
    ])
    buildings.append(bspec(
        "m005_tiled_manshon_5f",
        "5층 타일 맨션",
        "5F Tiled Manshon",
        8, 8, s,
        [{"x": 3, "y": 7, "w": 1, "h": 1}],
        tags=["5층", "타일맨션", "tiled-manshon", "midrise"],
    ))

    # 2. Corner Balcony Manshon (8x9) — main block + stepped-down corner balcony wing
    s = [
        # Lower right corner wing (x=4..7, y=2..8) stamped first
        deck_box("jp_deck_garden", 4, 2, 4, 2),
        *wall_box("jp_wall_tile", 4, 4, 4, 5, ground_bottom=True),
        # Main left residence tower (x=0..4, y=0..8) stamped on top
        deck_box("jp_deck_conc", 0, 0, 5, 2),
        *wall_box("jp_wall_tile", 0, 2, 5, 7, ground_bottom=True),
        # Grounded rooftop props
        st("jp_prop_hvac", 1, 0),
        st("jp_prop_antenna", 3, 0),
        st("jp_prop_hvac", 6, 2),
    ]
    for ry in (2, 3, 4, 5, 6):
        s.append(st("m005_win_balc_glass_2x1", 1, ry))
        s.append(st("m005_win_balc_corner_1x1", 3, ry))
    for ry in (4, 5, 6, 7):
        s.append(st("jp_win_balc", 5, ry))
        s.append(st("m005_win_balc_corner_1x1", 6, ry))
    s.extend([
        st("m005_prop_sign_manshon_2x1", 1, 7),
        st("m005_door_concierge_2x1", 1, 8),
        st("jp_win_casement_lit", 5, 8),
    ])
    buildings.append(bspec(
        "m005_corner_balc_manshon",
        "코너 발코니 맨션",
        "Corner Balcony Manshon",
        8, 9, s,
        [{"x": 1, "y": 8, "w": 2, "h": 1}],
        tags=["코너발코니", "발코니맨션", "corner-balcony"],
    ))

    # 3. Setback Luxury Condo (10x11) — stepped-back wedding-cake Tokyo luxury residence
    s = [
        # Wide lower base podium (x=0..9, y=5..10) with 2-row garden terrace roof
        deck_box("jp_deck_garden", 0, 5, 10, 2),
        *wall_box("gl_wall_sandstone", 0, 7, 10, 4, ground_bottom=True),
        # Upper setback tower (x=2..7, y=0..6) seamlessly meeting lower facade
        deck_box("jp_deck_conc", 2, 0, 6, 2),
        *wall_box("gl_wall_sandstone", 2, 2, 6, 5, ground_bottom=False),
        # Grounded roof props
        st("jp_prop_penthouse_2x2", 5, 0),
        st("jp_prop_hvac", 3, 0),
        st("jp_prop_antenna", 3, 1),
    ]
    for ry in (2, 3, 4, 5, 6):
        s.extend([
            st("m005_win_balc_glass_2x1", 3, ry),
            st("m005_win_balc_glass_2x1", 5, ry),
        ])
    for ry in (7, 8):
        s.extend([
            st("m005_win_balc_corner_1x1", 1, ry),
            st("m005_win_balc_glass_2x1", 3, ry),
            st("m005_win_balc_glass_2x1", 5, ry),
            st("m005_win_balc_corner_1x1", 8, ry),
        ])
    s.extend([
        st("m005_win_balc_corner_1x1", 1, 9),
        st("m005_prop_sign_manshon_2x1", 4, 9),
        st("m005_win_balc_corner_1x1", 8, 9),
        # Ground floor luxury lobby
        st("jp_win_shop_2x1", 1, 10),
        st("m005_door_concierge_2x1", 4, 10),
        st("jp_win_shop_2x1", 7, 10),
    ])
    buildings.append(bspec(
        "m005_setback_luxury_condo",
        "셋백 고급 콘도",
        "Setback Luxury Condo",
        10, 11, s,
        [{"x": 4, "y": 10, "w": 2, "h": 1}],
        interior="condo",
        tags=["고급콘도", "셋백", "setback", "luxury-condo"],
    ))

    # 4. Mixed-Use 1F-Shop Manshon (9x9) — 1F konbini/retail podium + apartments above
    s = [
        deck_box("jp_deck_conc", 0, 0, 9, 2),
        *wall_box("jp_wall_tile", 0, 2, 9, 5, ground_bottom=False),
        *wall_box("jp_wall_glass", 0, 7, 9, 2, ground_bottom=True),
        # Grounded rooftop billboard + tank + hvac
        st("jp_prop_billboard_2x1", 1, 0),
        st("jp_prop_tank", 5, 0),
        st("jp_prop_hvac", 7, 0),
        st("jp_prop_hvac", 7, 1),
    ]
    for ry in (2, 3, 4, 5):
        s.extend([
            st("m005_win_balc_danchi_2x1", 1, ry),
            st("jp_win_balc", 3, ry),
            st("m005_win_balc_danchi_2x1", 4, ry),
            st("jp_win_casement_lit" if ry % 2 == 1 else "jp_win_casement", 7, ry),
        ])
    s.extend([
        st("jp_win_ribbon", 1, 6),
        st("jp_win_ribbon", 2, 6),
        st("jp_win_ribbon", 4, 6),
        st("jp_win_ribbon", 5, 6),
        st("jp_win_casement", 7, 6),
        # Commercial 1F signage & awnings on y=7, doors & shop window on y=8
        st("jp_sign_horiz_2x1", 1, 7),
        st("jp_awning_navy_2x1", 4, 7),
        st("jp_door_konbini_2x1", 1, 8),
        st("jp_win_shop_2x1", 4, 8),
        st("jp_door_apt_1x1", 7, 8),
    ])
    buildings.append(bspec(
        "m005_mixed_use_shop_manshon",
        "1층 상가 주상복합 맨션",
        "Mixed-Use 1F-Shop Manshon",
        9, 9, s,
        [{"x": 1, "y": 8, "w": 2, "h": 1}, {"x": 7, "y": 8, "w": 1, "h": 1}],
        category="mixed",
        interior="shop",
        tags=["주상복합", "1층상가", "mixed-use", "konbini"],
    ))

    # 5. Danchi Mid-Rise Block (12x8) — iconic horizontal Japanese public housing slab
    s = [
        deck_box("jp_deck_conc", 0, 0, 12, 2),
        *wall_box("jp_wall_stucco", 0, 2, 12, 6, ground_bottom=True),
        # Twin stairwell penthouses + rooftop water tank & antenna
        st("jp_prop_penthouse_2x2", 2, 0),
        st("jp_prop_tank", 5, 0),
        st("jp_prop_antenna", 6, 0),
        st("jp_prop_penthouse_2x2", 8, 0),
    ]
    for ry in (2, 3, 4, 5, 6):
        s.extend([
            st("m005_win_balc_danchi_2x1", 1, ry),
            st("jp_win_casement_lit" if ry in (3, 5) else "jp_win_casement", 3, ry),
            st("m005_win_balc_danchi_2x1", 4, ry),
            st("m005_win_balc_danchi_2x1", 6, ry),
            st("jp_win_casement_lit" if ry in (2, 4) else "jp_win_casement", 8, ry),
            st("m005_win_balc_danchi_2x1", 9, ry),
        ])
    s.extend([
        st("jp_win_casement", 1, 7),
        st("jp_door_apt_1x1", 3, 7),
        st("jp_win_casement", 5, 7),
        st("jp_win_casement", 6, 7),
        st("jp_door_apt_1x1", 8, 7),
        st("jp_prop_vending_1x1", 10, 7),
    ])
    buildings.append(bspec(
        "m005_danchi_midrise_block",
        "중층 단지 아파트",
        "Danchi Mid-Rise Block",
        12, 8, s,
        [{"x": 3, "y": 7, "w": 1, "h": 1}, {"x": 8, "y": 7, "w": 1, "h": 1}],
        tags=["단지", "공공아파트", "danchi", "slab-block"],
    ))

    # 6. Twin-Core Residential Tower (12x12) — twin slender cores rising from sky-garden podium
    s = [
        # Shared central lobby podium (x=0..11, y=7..11) with sky-garden deck at y=7..8
        deck_box("jp_deck_garden", 0, 7, 12, 2),
        *wall_box("gl_wall_civic_white", 0, 9, 12, 3, ground_bottom=True),
        # Left residential tower core (x=0..4, y=0..11)
        deck_box("jp_deck_metal", 0, 0, 5, 2),
        *wall_box("gl_wall_civic_white", 0, 2, 5, 10, ground_bottom=True),
        # Right residential tower core (x=7..11, y=0..11)
        deck_box("jp_deck_metal", 7, 0, 5, 2),
        *wall_box("gl_wall_civic_white", 7, 2, 5, 10, ground_bottom=True),
        # Rooftop mechanicals on left & right cores + central podium pergola
        st("jp_prop_penthouse_2x2", 1, 0),
        st("jp_prop_antenna", 3, 0),
        st("gl_prop_cooling_tower_2x2", 8, 0),
        st("gl_prop_sat_dish", 10, 0),
        st("m005_prop_pergola_2x1", 5, 7),
    ]
    for ry in (2, 3, 4, 5, 6, 7, 8, 9, 10):
        s.extend([
            st("m005_win_balc_glass_2x1", 1, ry),
            st("m005_win_balc_corner_1x1", 3, ry),
            st("m005_win_balc_corner_1x1", 8, ry),
            st("m005_win_balc_glass_2x1", 9, ry),
        ])
    s.extend([
        st("jp_win_ribbon", 5, 9),
        st("jp_win_ribbon", 6, 9),
        st("m005_prop_sign_manshon_2x1", 5, 10),
        # Ground floor dual wing windows + grand central concierge portal
        st("jp_win_shop_2x1", 1, 11),
        st("m005_door_concierge_2x1", 5, 11),
        st("jp_win_shop_2x1", 9, 11),
    ])
    buildings.append(bspec(
        "m005_twin_core_tower",
        "트윈코어 레지던스 타워",
        "Twin-Core Residential Tower",
        12, 12, s,
        [{"x": 5, "y": 11, "w": 2, "h": 1}],
        interior="condo",
        tags=["트윈타워", "초고층", "twin-core", "tower-manshon"],
    ))

    # 7. Rooftop-Garden Manshon (9x8) — generous 3-row okujou garden deck with pergola & skylight
    s = [
        deck_box("jp_deck_garden", 0, 0, 9, 3),
        *wall_box("jp_wall_tile", 0, 3, 9, 5, ground_bottom=True),
        # Grounded rooftop garden amenities strictly within y=0..2
        st("m005_prop_pergola_2x1", 1, 1),
        st("gl_prop_skylight_2x1", 3, 1),
        st("jp_prop_penthouse_2x2", 6, 0),
    ]
    for ry in (3, 4, 5):
        s.extend([
            st("m005_win_balc_corner_1x1", 1, ry),
            st("m005_win_balc_glass_2x1", 2, ry),
            st("m005_win_balc_glass_2x1", 5, ry),
            st("m005_win_balc_corner_1x1", 7, ry),
        ])
    s.extend([
        st("jp_win_balc", 1, 6),
        st("m005_prop_sign_manshon_2x1", 3, 6),
        st("jp_win_balc", 7, 6),
        st("jp_win_casement_lit", 1, 7),
        st("m005_door_concierge_2x1", 3, 7),
        st("jp_prop_vending_1x1", 7, 7),
    ])
    buildings.append(bspec(
        "m005_rooftop_garden_manshon",
        "옥상정원 맨션",
        "Rooftop-Garden Manshon",
        9, 8, s,
        [{"x": 3, "y": 7, "w": 2, "h": 1}],
        tags=["옥상정원", "오쿠조", "rooftop-garden", "okujou"],
    ))

    # 8. Riverside Terrace Condo (10x9) — sleek teal glass body with lower riverside garden terrace
    s = [
        # Lower right riverside terrace wing (x=5..9, y=3..8) stamped first
        deck_box("jp_deck_garden", 5, 3, 5, 2),
        *wall_box("gl_wall_glass_dubai", 5, 5, 5, 4, ground_bottom=True),
        # Tall left main glass condo block (x=0..5, y=0..8) stamped over junction
        deck_box("jp_deck_metal", 0, 0, 6, 2),
        *wall_box("gl_wall_glass_dubai", 0, 2, 6, 7, ground_bottom=True),
        # Grounded rooftop solar + hvac + terrace pergola
        st("jp_prop_solar_2x1", 1, 0),
        st("jp_prop_hvac", 4, 0),
        st("m005_prop_pergola_2x1", 7, 3),
    ]
    for ry in (2, 3, 4, 5, 6):
        s.extend([
            st("m005_win_balc_glass_2x1", 1, ry),
            st("m005_win_balc_glass_2x1", 3, ry),
        ])
    for ry in (5, 6, 7):
        s.extend([
            st("m005_win_balc_glass_2x1", 6, ry),
            st("m005_win_balc_corner_1x1", 8, ry),
        ])
    s.extend([
        st("m005_prop_sign_manshon_2x1", 2, 7),
        st("m005_door_concierge_2x1", 2, 8),
        st("jp_win_shop_2x1", 6, 8),
    ])
    buildings.append(bspec(
        "m005_riverside_terrace_condo",
        "리버사이드 테라스 콘도",
        "Riverside Terrace Condo",
        10, 9, s,
        [{"x": 2, "y": 8, "w": 2, "h": 1}],
        interior="condo",
        tags=["리버사이드", "강변콘도", "테라스", "riverside"],
    ))

    # 9. Narrow Vertical Studio Manshon (6x11) — slender Tokyo 1R/1K pencil manshon
    s = [
        deck_box("jp_deck_conc", 0, 0, 6, 2),
        *wall_box("gl_wall_civic_white", 0, 2, 6, 9, ground_bottom=True),
        # Grounded rooftop tank + antenna + condenser
        st("jp_prop_tank", 1, 0),
        st("jp_prop_antenna", 4, 0),
        st("jp_prop_hvac", 2, 1),
    ]
    for ry in (2, 3, 4, 5, 6, 7, 8):
        s.extend([
            st("m005_win_balc_glass_2x1" if ry % 2 == 0 else "m005_win_balc_danchi_2x1", 1, ry),
            st("jp_win_casement_lit" if ry in (3, 6, 8) else "jp_win_casement", 4, ry),
        ])
    s.extend([
        st("m005_prop_sign_manshon_2x1", 2, 9),
        st("jp_door_apt_1x1", 2, 10),
        st("jp_prop_vending_1x1", 4, 10),
    ])
    buildings.append(bspec(
        "m005_narrow_studio_manshon",
        "협소 원룸 맨션",
        "Narrow Vertical Studio Manshon",
        6, 11, s,
        [{"x": 2, "y": 10, "w": 1, "h": 1}],
        tags=["원룸맨션", "협소주택", "펜슬빌딩", "studio-manshon"],
    ))

    # 10. Brick-Clad Designer Condo (8x9) — Aoyama/Daikanyama red-brick boutique condo
    s = [
        deck_box("jp_deck_metal", 0, 0, 8, 2),
        *wall_box("jp_wall_brick", 0, 2, 8, 7, ground_bottom=True),
        # Grounded rooftop skylight + dual HVAC
        st("gl_prop_skylight_2x1", 3, 0),
        st("jp_prop_hvac", 1, 1),
        st("jp_prop_hvac", 6, 1),
    ]
    for ry in (2, 3, 4, 5, 6):
        s.extend([
            st("m005_win_balc_corner_1x1", 1, ry),
            st("m005_win_balc_glass_2x1", 3, ry),
            st("m005_win_balc_corner_1x1", 6, ry),
        ])
    s.extend([
        st("jp_win_casement_lit", 1, 7),
        st("m005_prop_sign_manshon_2x1", 3, 7),
        st("jp_win_casement_lit", 6, 7),
        st("jp_win_casement", 1, 8),
        st("m005_door_concierge_2x1", 3, 8),
        st("jp_win_casement", 6, 8),
    ])
    buildings.append(bspec(
        "m005_brick_designer_condo",
        "적벽돌 디자이너스 콘도",
        "Brick-Clad Designer Condo",
        8, 9, s,
        [{"x": 3, "y": 8, "w": 2, "h": 1}],
        interior="condo",
        tags=["적벽돌", "디자이너스", "brick-condo", "boutique"],
    ))

    # 11. Glass-Balcony Tower Manshon (8x13) — tall Minato/Toyosu tawaman with rooftop helipad
    s = [
        deck_box("jp_deck_metal", 0, 0, 8, 3),
        *wall_box("jp_wall_glass", 0, 3, 8, 10, ground_bottom=True),
        # Grounded rooftop helipad (3x3 fits cleanly inside y=0..2) + antenna + hvac
        st("gl_prop_helipad_3x3", 2, 0),
        st("jp_prop_antenna", 1, 0),
        st("jp_prop_hvac", 6, 1),
    ]
    for ry in range(3, 11):
        s.extend([
            st("m005_win_balc_glass_2x1", 1, ry),
            st("m005_win_balc_glass_2x1", 3, ry),
            st("m005_win_balc_glass_2x1", 5, ry),
        ])
    s.extend([
        st("jp_win_ribbon", 1, 11),
        st("m005_prop_sign_manshon_2x1", 3, 11),
        st("jp_win_ribbon", 6, 11),
        # 1F glass lobby
        st("jp_win_shop_2x1", 1, 12),
        st("m005_door_concierge_2x1", 3, 12),
        st("jp_win_casement_lit", 6, 12),
    ])
    buildings.append(bspec(
        "m005_glass_balc_tower",
        "유리발코니 타워 맨션",
        "Glass-Balcony Tower Manshon",
        8, 13, s,
        [{"x": 3, "y": 12, "w": 2, "h": 1}],
        interior="condo",
        tags=["타워맨션", "타와만", "유리발코니", "helipad", "tawaman"],
    ))

    # 12. L-Wing Urban Residence (10x9) — asymmetric tall west core + lower east garden wing
    s = [
        # Lower east garden wing (x=4..9, y=3..8) stamped first
        deck_box("jp_deck_garden", 4, 3, 6, 2),
        *wall_box("jp_wall_tile", 4, 5, 6, 4, ground_bottom=True),
        # Tall west residence wing (x=0..4, y=0..8) stamped cleanly on top
        deck_box("jp_deck_conc", 0, 0, 5, 2),
        *wall_box("jp_wall_tile", 0, 2, 5, 7, ground_bottom=True),
        # Grounded rooftop props
        st("jp_prop_penthouse_2x2", 1, 0),
        st("jp_prop_tank", 3, 0),
        st("m005_prop_pergola_2x1", 6, 3),
    ]
    for ry in (2, 3, 4, 5, 6, 7):
        s.extend([
            st("m005_win_balc_danchi_2x1", 1, ry),
            st("m005_win_balc_corner_1x1", 3, ry),
        ])
    for ry in (5, 6):
        s.extend([
            st("m005_win_balc_glass_2x1", 5, ry),
            st("m005_win_balc_glass_2x1", 7, ry),
        ])
    s.extend([
        st("m005_prop_sign_manshon_2x1", 6, 7),
        # Entrances: west side apt door + main east concierge lobby
        st("jp_door_apt_1x1", 1, 8),
        st("jp_win_casement", 3, 8),
        st("m005_door_concierge_2x1", 6, 8),
    ])
    buildings.append(bspec(
        "m005_lwing_urban_residence",
        "L자형 도심 레지던스",
        "L-Wing Urban Residence",
        10, 9, s,
        [{"x": 6, "y": 8, "w": 2, "h": 1}, {"x": 1, "y": 8, "w": 1, "h": 1}],
        tags=["L자형", "도심레지던스", "l-wing"],
    ))

    # 13. Stepped-Terrace Apartments (11x10) — 3-tier cascading hillside/urban terrace apartments
    s = [
        # Tier 3 lowest right (x=0..10, y=5..9)
        deck_box("jp_deck_garden", 0, 5, 11, 2),
        *wall_box("jp_wall_stucco", 0, 7, 11, 3, ground_bottom=True),
        # Tier 2 middle (x=0..7, y=3..9)
        deck_box("jp_deck_garden", 0, 3, 8, 2),
        *wall_box("jp_wall_stucco", 0, 5, 8, 5, ground_bottom=True),
        # Tier 1 highest left (x=0..4, y=0..9)
        deck_box("jp_deck_conc", 0, 0, 5, 2),
        *wall_box("jp_wall_stucco", 0, 2, 5, 8, ground_bottom=True),
        # Grounded rooftop props across all 3 stepped roof planes
        st("jp_prop_solar_2x1", 1, 0),
        st("jp_prop_antenna", 3, 0),
        st("m005_prop_pergola_2x1", 5, 3),
        st("jp_prop_hvac", 9, 5),
    ]
    for ry in (2, 3, 4, 5, 6, 7):
        s.extend([
            st("m005_win_balc_glass_2x1", 1, ry),
            st("jp_win_balc", 3, ry),
        ])
    for ry in (5, 6, 7, 8):
        s.append(st("m005_win_balc_glass_2x1", 5, ry))
    for ry in (7, 8):
        s.append(st("m005_win_balc_corner_1x1", 8, ry))
        s.append(st("jp_win_balc", 9, ry))
    s.extend([
        st("m005_prop_sign_manshon_2x1", 1, 8),
        st("m005_door_concierge_2x1", 1, 9),
        st("jp_win_casement_lit", 5, 9),
        st("jp_door_apt_1x1", 8, 9),
    ])
    buildings.append(bspec(
        "m005_stepped_terrace_apts",
        "계단식 테라스 아파트",
        "Stepped-Terrace Apartments",
        11, 10, s,
        [{"x": 1, "y": 9, "w": 2, "h": 1}, {"x": 8, "y": 9, "w": 1, "h": 1}],
        tags=["계단식", "테라스아파트", "stepped-terrace"],
    ))

    # 14. Concrete Brutalist Designer Flats (8x7) — exposed concrete uchippanashi designer flats
    s = [
        deck_box("gl_deck_conc", 0, 0, 8, 2),
        *wall_box("gl_wall_panelka", 0, 2, 8, 5, ground_bottom=True),
        # Grounded rooftop skylight + condensers
        st("gl_prop_skylight_2x1", 1, 0),
        st("jp_prop_hvac", 5, 0),
        st("jp_prop_hvac", 6, 1),
    ]
    for ry in (2, 3, 4):
        s.extend([
            st("jp_win_ribbon", 1, ry),
            st("jp_win_ribbon", 2, ry),
            st("m005_win_balc_glass_2x1", 3, ry),
            st("jp_win_casement_lit" if ry == 3 else "jp_win_casement", 6, ry),
        ])
    s.extend([
        st("jp_win_ribbon", 1, 5),
        st("m005_prop_sign_manshon_2x1", 3, 5),
        st("jp_win_ribbon", 6, 5),
        st("jp_win_casement", 1, 6),
        st("gl_door_civic_2x1", 3, 6),
        st("jp_win_casement", 6, 6),
    ])
    buildings.append(bspec(
        "m005_brutalist_concrete_flats",
        "노출콘크리트 디자이너스 빌라",
        "Concrete Brutalist Designer Flats",
        8, 7, s,
        [{"x": 3, "y": 6, "w": 2, "h": 1}],
        tags=["노출콘크리트", "브루탈리즘", "디자이너스", "brutalist"],
    ))

    # 15. Concierge Lobby Residence (10x11) — Azabu/Roppongi flagship stone-podium concierge residence
    s = [
        deck_box("jp_deck_metal", 0, 0, 10, 2),
        *wall_box("gl_wall_civic_white", 0, 2, 10, 7, ground_bottom=False),
        *wall_box("gl_wall_sandstone", 0, 9, 10, 2, ground_bottom=True),
        # Grounded rooftop penthouse + solar + sat dish
        st("gl_prop_solar_2x1", 1, 0),
        st("jp_prop_penthouse_2x2", 4, 0),
        st("gl_prop_sat_dish", 8, 0),
        st("jp_prop_hvac", 7, 1),
    ]
    for ry in (2, 3, 4, 5, 6, 7, 8):
        s.extend([
            st("m005_win_balc_glass_2x1", 1, ry),
            st("m005_win_balc_glass_2x1", 4, ry),
            st("m005_win_balc_glass_2x1", 7, ry),
        ])
    s.extend([
        st("jp_win_ribbon", 1, 9),
        st("jp_win_ribbon", 2, 9),
        st("m005_prop_sign_manshon_2x1", 4, 9),
        st("jp_win_ribbon", 7, 9),
        st("jp_win_ribbon", 8, 9),
        # Grand 1F concierge lobby
        st("jp_win_shop_2x1", 1, 10),
        st("m005_door_concierge_2x1", 4, 10),
        st("jp_win_shop_2x1", 7, 10),
    ])
    buildings.append(bspec(
        "m005_concierge_lobby_residence",
        "컨시어지 로비 레지던스",
        "Concierge Lobby Residence",
        10, 11, s,
        [{"x": 4, "y": 10, "w": 2, "h": 1}],
        interior="condo",
        tags=["컨시어지", "호텔식로비", "고급레지던스", "concierge"],
    ))

    # 16. Compact Station-Front Manshon (7x9) — ekimae manshon with 1F noren shop + side blade sign
    s = [
        deck_box("jp_deck_conc", 0, 0, 7, 2),
        *wall_box("jp_wall_tile", 0, 2, 7, 7, ground_bottom=True),
        # Grounded rooftop billboard + tank + hvac
        st("jp_prop_billboard_2x1", 1, 0),
        st("jp_prop_tank", 4, 0),
        st("jp_prop_hvac", 5, 1),
    ]
    for ry in (2, 3, 4, 5, 6):
        s.extend([
            st("m005_win_balc_danchi_2x1", 1, ry),
            st("jp_win_balc", 3, ry),
            st("jp_win_casement_lit" if ry % 2 == 0 else "jp_win_casement", 4, ry),
        ])
    s.extend([
        # Vertical neon blade sign mounted flush on solid right facade wall
        st("jp_sign_neon_v2_1x2", 5, 4),
        st("jp_awning_red_2x1", 1, 7),
        st("jp_win_casement", 4, 7),
        # 1F station-front eatery + resident door
        st("jp_door_noren_2x1", 1, 8),
        st("jp_prop_vending_1x1", 3, 8),
        st("jp_door_apt_1x1", 5, 8),
    ])
    buildings.append(bspec(
        "m005_station_front_manshon",
        "역세권 컴팩트 맨션",
        "Compact Station-Front Manshon",
        7, 9, s,
        [{"x": 1, "y": 8, "w": 2, "h": 1}, {"x": 5, "y": 8, "w": 1, "h": 1}],
        category="mixed",
        interior="shop",
        tags=["역세권", "에키마에", "컴팩트맨션", "station-front"],
    ))

    # 17. Courtyard-Recessed Condo (12x9) — U-shaped wings flanking a recessed central courtyard bay
    s = [
        # Recessed central brick courtyard bay (x=3..8, y=2..8) stamped first
        deck_box("jp_deck_garden", 3, 2, 6, 2),
        *wall_box("jp_wall_brick", 3, 4, 6, 5, ground_bottom=True),
        # Projecting left wing (x=0..3, y=0..8)
        deck_box("jp_deck_conc", 0, 0, 4, 2),
        *wall_box("jp_wall_tile", 0, 2, 4, 7, ground_bottom=True),
        # Projecting right wing (x=8..11, y=0..8)
        deck_box("jp_deck_conc", 8, 0, 4, 2),
        *wall_box("jp_wall_tile", 8, 2, 4, 7, ground_bottom=True),
        # Grounded rooftop props on wings + recessed garden pergola
        st("jp_prop_hvac", 1, 0),
        st("jp_prop_antenna", 2, 0),
        st("jp_prop_tank", 9, 0),
        st("jp_prop_hvac", 10, 1),
        st("m005_prop_pergola_2x1", 5, 2),
    ]
    for ry in (2, 3, 4, 5, 6, 7):
        s.extend([
            st("m005_win_balc_glass_2x1", 1, ry),
            st("m005_win_balc_glass_2x1", 9, ry),
        ])
    for ry in (4, 5, 6):
        s.append(st("m005_win_balc_glass_2x1", 5, ry))
    s.extend([
        st("m005_prop_sign_manshon_2x1", 5, 7),
        st("jp_win_casement_lit", 1, 8),
        st("m005_door_concierge_2x1", 5, 8),
        st("jp_win_casement_lit", 10, 8),
    ])
    buildings.append(bspec(
        "m005_courtyard_recessed_condo",
        "중정 리세스 콘도",
        "Courtyard-Recessed Condo",
        12, 9, s,
        [{"x": 5, "y": 8, "w": 2, "h": 1}],
        interior="condo",
        tags=["중정", "U자형", "리세스콘도", "courtyard"],
    ))

    # 18. Penthouse-Crowned Manshon (9x11) — luxury glass rooftop penthouse pavilion atop terrace deck
    s = [
        # Main manshon body (x=0..8, y=3..10) with wraparound rooftop garden deck at y=3..4
        deck_box("jp_deck_garden", 0, 3, 9, 2),
        *wall_box("jp_wall_tile", 0, 5, 9, 6, ground_bottom=True),
        # Crowning glass penthouse pavilion (x=2..6, y=0..3) sitting solidly on main deck
        deck_box("jp_deck_metal", 2, 0, 5, 2),
        *wall_box("jp_wall_glass", 2, 2, 5, 2, ground_bottom=False),
        # Grounded skylight & antenna on penthouse roof
        st("gl_prop_skylight_2x1", 3, 0),
        st("jp_prop_antenna", 5, 0),
    ]
    # Penthouse panoramic glass ribbons + full-width terrace balcony
    s.extend([
        st("jp_win_ribbon", 3, 2),
        st("jp_win_ribbon", 4, 2),
        st("jp_win_ribbon", 5, 2),
        st("m005_win_balc_glass_2x1", 3, 3),
        st("m005_win_balc_corner_1x1", 5, 3),
    ])
    for ry in (5, 6, 7, 8):
        s.extend([
            st("m005_win_balc_corner_1x1", 1, ry),
            st("m005_win_balc_glass_2x1", 2, ry),
            st("m005_win_balc_glass_2x1", 5, ry),
            st("m005_win_balc_corner_1x1", 7, ry),
        ])
    s.extend([
        st("jp_win_balc", 1, 9),
        st("m005_prop_sign_manshon_2x1", 3, 9),
        st("jp_win_balc", 7, 9),
        st("jp_win_casement", 1, 10),
        st("m005_door_concierge_2x1", 3, 10),
        st("jp_win_casement_lit", 7, 10),
    ])
    buildings.append(bspec(
        "m005_penthouse_crowned_manshon",
        "펜트하우스 크라운 맨션",
        "Penthouse-Crowned Manshon",
        9, 11, s,
        [{"x": 3, "y": 10, "w": 2, "h": 1}],
        interior="condo",
        tags=["펜트하우스", "최상층", "penthouse"],
    ))

    # 19. Solar-Roof Eco Manshon (9x8) — ZEH-M eco manshon with full solar roof array
    s = [
        deck_box("jp_deck_metal", 0, 0, 9, 3),
        *wall_box("gl_wall_civic_white", 0, 3, 9, 5, ground_bottom=True),
        # Grounded aligned solar arrays on 3-row roof deck (all inside x=1..7, y=0..1)
        st("jp_prop_solar_2x1", 1, 0),
        st("gl_prop_solar_2x1", 3, 0),
        st("jp_prop_solar_2x1", 5, 0),
        st("jp_prop_solar_2x1", 1, 1),
        st("gl_prop_solar_2x1", 3, 1),
        st("jp_prop_hvac", 6, 1),
        st("jp_prop_hvac", 7, 1),
    ]
    for ry in (3, 4, 5):
        s.extend([
            st("m005_win_balc_corner_1x1", 1, ry),
            st("m005_win_balc_glass_2x1", 2, ry),
            st("m005_win_balc_glass_2x1", 5, ry),
            st("m005_win_balc_corner_1x1", 7, ry),
        ])
    s.extend([
        st("jp_win_ribbon", 1, 6),
        st("m005_prop_sign_manshon_2x1", 3, 6),
        st("jp_win_ribbon", 7, 6),
        st("jp_win_casement_lit", 1, 7),
        st("m005_door_concierge_2x1", 3, 7),
        st("jp_prop_vending_1x1", 7, 7),
    ])
    buildings.append(bspec(
        "m005_solar_eco_manshon",
        "태양광 에코 맨션",
        "Solar-Roof Eco Manshon",
        9, 8, s,
        [{"x": 3, "y": 7, "w": 2, "h": 1}],
        tags=["태양광", "친환경", "에코맨션", "solar", "eco"],
    ))

    # 20. Grand Tokyo Residence Block (13x12) — flagship monumental brick-and-stone residence block
    s = [
        # Wide lower brick residence block (x=0..12, y=4..11) with twin 3x2 garden shoulder terraces
        deck_box("jp_deck_garden", 0, 4, 13, 2),
        *wall_box("jp_wall_brick", 0, 6, 13, 6, ground_bottom=True),
        # Commanding central sandstone residence tower (x=3..9, y=0..5)
        deck_box("jp_deck_metal", 3, 0, 7, 2),
        *wall_box("gl_wall_sandstone", 3, 2, 7, 4, ground_bottom=False),
        # Grounded rooftop crown + twin shoulder pergolas
        st("jp_prop_hvac", 4, 0),
        st("jp_prop_penthouse_2x2", 5, 0),
        st("gl_prop_sat_dish", 8, 0),
        st("m005_prop_pergola_2x1", 1, 4),
        st("m005_prop_pergola_2x1", 10, 4),
    ]
    for ry in (2, 3, 4, 5):
        s.extend([
            st("m005_win_balc_glass_2x1", 4, ry),
            st("jp_win_casement_lit" if ry % 2 == 0 else "jp_win_casement", 6, ry),
            st("m005_win_balc_glass_2x1", 7, ry),
        ])
    for ry in (6, 7, 8, 9):
        s.extend([
            st("m005_win_balc_glass_2x1", 1, ry),
            st("m005_win_balc_corner_1x1", 3, ry),
            st("m005_win_balc_glass_2x1", 4, ry),
            st("jp_win_casement_lit" if ry in (6, 8) else "jp_win_casement", 6, ry),
            st("m005_win_balc_glass_2x1", 7, ry),
            st("m005_win_balc_corner_1x1", 9, ry),
            st("m005_win_balc_glass_2x1", 10, ry),
        ])
    s.extend([
        st("jp_win_balc", 1, 10),
        st("jp_win_casement_lit", 3, 10),
        st("m005_prop_sign_manshon_2x1", 5, 10),
        st("jp_win_casement_lit", 9, 10),
        st("jp_win_balc", 11, 10),
        # Grand ground-floor facade with central concierge lobby + dual side resident wings
        st("jp_door_apt_1x1", 1, 11),
        st("jp_win_shop_2x1", 2, 11),
        st("m005_door_concierge_2x1", 5, 11),
        st("jp_win_shop_2x1", 9, 11),
        st("jp_door_apt_1x1", 11, 11),
    ])
    buildings.append(bspec(
        "m005_grand_tokyo_residence",
        "그랜드 도쿄 레지던스",
        "Grand Tokyo Residence Block",
        13, 12, s,
        [
            {"x": 5, "y": 11, "w": 2, "h": 1},
            {"x": 1, "y": 11, "w": 1, "h": 1},
            {"x": 11, "y": 11, "w": 1, "h": 1},
        ],
        interior="condo",
        tags=["그랜드레지던스", "도쿄타워", "랜드마크", "grand-residence"],
    ))

    return buildings


def main() -> None:
    parts = build_bespoke_parts()
    print(f"[{PACK_ID}] Built {len(parts)} bespoke parts: {', '.join(parts)}")
    buildings = make_buildings()
    build_modern_pack(PACK_ID, PACK_CODE, REGION, PACK_TITLE, buildings)


if __name__ == "__main__":
    main()
