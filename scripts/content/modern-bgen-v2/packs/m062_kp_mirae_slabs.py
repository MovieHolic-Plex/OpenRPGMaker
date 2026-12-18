"""Pack `m062_kp_mirae_slabs` — Pyongyang Kwangbok & Changjon Apartment Slabs 20-Building Pack (`kp`).

Authors 6 strictly architectural bespoke 16px modular parts (`m062_*`, zero political
portraits or slogans) plus 20 distinct Pyongyang Kwangbok / Changjon brutalist concrete,
pastel precast, and ceramic-mosaic apartment slab blocks (widths 6..15, heights 6..13).

Run:
    PYTHONPATH=harness/building-gen python3 scripts/content/modern-bgen-v2/packs/m062_kp_mirae_slabs.py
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

PACK_ID = "m062_kp_mirae_slabs"
PACK_CODE = "m062"
REGION = "kp"
PACK_TITLE = "북한 평양 광복·창전 아파트 블록 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# 6 Bespoke Strictly Architectural Kwangbok / Changjon Parts (`m062_*`)
# ---------------------------------------------------------------------------

def _check_single_8conn(im: Image.Image, pid: str) -> None:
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
                    if 0 <= ny < h:
                        for dx in (-1, 0, 1):
                            if dy == 0 and dx == 0:
                                continue
                            nx = x + dx
                            if 0 <= nx < w and mask[ny, nx] and not visited[ny, nx]:
                                visited[ny, nx] = True
                                q.append((ny, nx))
    assert comps == 1, f"{pid}: expected 1 connected component, found {comps}"


def make_m062_crown_brutalist_arch_4x2() -> Image.Image:
    """64x32 Monumental brutalist rooftop archway pavilion (`브루탈리스트 옥상 아치관 4x2`).

    Grounded concrete twin-pier rooftop sky-arch with 3/4 slab roof deck, ribbed concrete
    cornice, teal ceramic mosaic spandrel trim, and recessed structural colonnade opening.
    Sits solidly on top of >=2-row flat parapet roof decks.
    """
    im = Image.new("RGBA", (64, 32), TRANSPARENT)
    c_out = rc("concrete", 0)
    c_dk = rc("concrete", 1)
    c_lo = rc("concrete", 2)
    c_mid = rc("concrete", 4)
    c_hi = rc("concrete", 5)
    c_top = rc("concrete", 6)
    cw_hi = rc("coolwhite", 5)
    tl_lo = rc("teal", 2)
    tl_mid = rc("teal", 4)
    tl_hi = rc("teal", 5)
    st_dk = rc("stone", 1)
    st_mid = rc("stone", 4)
    gl_dk = rc("glass", 1)
    gl_mid = rc("glass", 3)
    gl_hi = rc("glass", 5)

    # 1. Grounded 3/4 rooftop concrete slab cap (x=2..62, y=2..11)
    _fill(im, 2, 2, 62, 12, c_out)
    _fill(im, 3, 3, 61, 4, cw_hi)      # sunlit north coping edge
    _fill(im, 3, 4, 61, 8, c_mid)      # flat top deck surface
    for sx in range(11, 56, 8):
        _fill(im, sx, 4, sx + 1, 8, c_lo)
    _fill(im, 3, 8, 61, 9, c_top)      # crisp front cornice lip
    _fill(im, 3, 9, 61, 11, tl_mid)    # geometric teal ceramic fascia ribbon
    for tx in range(5, 60, 4):
        _set(im, tx, 9, tl_hi)
        _set(im, tx + 2, 10, tl_lo)

    # 2. Monumental brutalist twin piers + deep arched central span (x=4..60, y=12..30)
    _fill(im, 4, 12, 60, 30, c_out)
    _fill(im, 5, 12, 59, 29, c_mid)
    _fill(im, 5, 12, 59, 14, c_lo)     # under-cornice shadow

    # Sunlit left & shaded right massive vertical piers (x=5..16 and x=48..59)
    _fill(im, 5, 14, 16, 29, c_hi)
    _fill(im, 5, 14, 7, 29, cw_hi)
    _fill(im, 14, 14, 16, 29, c_lo)
    _fill(im, 48, 14, 59, 29, c_mid)
    _fill(im, 48, 14, 50, 29, c_hi)
    _fill(im, 57, 14, 59, 29, c_dk)

    # Vertical fluted architectural ribs on both piers
    for rx in (9, 12, 52, 55):
        _fill(im, rx, 15, rx + 1, 28, c_lo)
        _fill(im, rx + 1, 15, rx + 2, 28, c_top if rx < 20 else c_hi)

    # Recessed monumental arch void + setback glazed stairwell bay (x=17..47, y=14..29)
    _fill(im, 17, 14, 47, 29, c_out)
    _fill(im, 18, 16, 46, 29, c_dk)
    # Stepped semi-circular concrete arch spandrel corners
    for ax0, ax1, ay in ((17, 22, 14), (42, 47, 14), (17, 20, 15), (44, 47, 15), (17, 19, 16), (45, 47, 16)):
        _fill(im, ax0, ay, ax1, ay + 1, c_hi if ax0 < 30 else c_mid)
    # Arch ring highlight
    _fill(im, 22, 14, 42, 15, c_top)
    _fill(im, 20, 15, 22, 16, c_top)
    _fill(im, 42, 15, 44, 16, c_hi)
    # Setback glazed sky-lounge curtain wall inside the arch (x=21..43, y=18..28)
    _fill(im, 21, 18, 43, 28, gl_mid)
    _fill(im, 21, 18, 43, 20, gl_dk)
    for mx in (26, 32, 38):
        _fill(im, mx, 18, mx + 1, 28, c_lo)
    for gx in (23, 29, 35, 40):
        _set(im, gx, 21, gl_hi)
        _set(im, gx + 1, 22, gl_hi)
    # Continuous grounded sill & concrete plinth across full width (y=28..31)
    _fill(im, 4, 28, 60, 29, st_mid)
    _fill(im, 3, 29, 61, 31, st_dk)
    _fill(im, 3, 30, 61, 31, c_out)
    return im


def make_m062_win_recessed_loggia_1x1() -> Image.Image:
    """16x16 Brutalist precast recessed concrete balcony/loggia (`브루탈리스트 오목 로지아 1x1`)."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    c_out = rc("concrete", 0)
    c_dk = rc("concrete", 1)
    c_lo = rc("concrete", 2)
    c_mid = rc("concrete", 4)
    c_hi = rc("concrete", 5)
    cw_hi = rc("coolwhite", 5)
    gl_dk = rc("glass", 1)
    gl_mid = rc("glass", 3)
    gl_hi = rc("glass", 5)
    tl_mid = rc("teal", 3)

    # Outer brutalist precast loggia box frame (x=1..15, y=1..15)
    _fill(im, 1, 1, 15, 15, c_out)
    # Bold projecting upper concrete brow slab
    _fill(im, 2, 2, 14, 3, cw_hi)
    _fill(im, 2, 3, 14, 4, c_lo)
    # Deep recessed loggia shadow cavity + setback balcony glass door
    _fill(im, 2, 4, 14, 10, c_dk)
    _fill(im, 3, 4, 4, 10, c_lo)      # left reveal wall
    _fill(im, 4, 5, 12, 10, gl_mid)
    _fill(im, 4, 5, 12, 6, gl_dk)     # deep ceiling shadow across glass
    _fill(im, 8, 5, 9, 10, c_mid)     # vertical window mullion
    _set(im, 5, 7, gl_hi)
    _set(im, 10, 7, gl_hi)
    # Solid ribbed concrete balcony parapet railing (y=10..14)
    _fill(im, 2, 10, 14, 11, cw_hi)   # coping handrail catchlight
    _fill(im, 2, 11, 14, 14, c_hi)
    for rx in (4, 7, 10, 12):
        _fill(im, rx, 11, rx + 1, 14, c_lo)
    # Subtle teal inlay strip along lower parapet recess
    _fill(im, 3, 13, 13, 14, tl_mid)
    # Grounded shadow ledge beneath balcony slab
    _fill(im, 2, 14, 14, 15, c_out)
    return im


def make_m062_prop_vertical_fin_1x2() -> Image.Image:
    """16x32 Brutalist precast concrete vertical structural fin (`브루탈리스트 수직 리브 핀 1x2`)."""
    im = Image.new("RGBA", (16, 32), TRANSPARENT)
    c_out = rc("concrete", 0)
    c_dk = rc("concrete", 1)
    c_lo = rc("concrete", 2)
    c_mid = rc("concrete", 4)
    c_hi = rc("concrete", 5)
    cw_hi = rc("coolwhite", 5)
    tl_lo = rc("teal", 2)
    tl_mid = rc("teal", 4)

    # Full-height 3/4 sculptural concrete vertical fin (x=4..12, y=0..32)
    _fill(im, 4, 0, 12, 32, c_out)
    _fill(im, 5, 0, 7, 32, cw_hi)      # crisp sunlit left bevel
    _fill(im, 7, 0, 10, 32, c_hi)      # main precast concrete face
    _fill(im, 10, 0, 11, 32, c_lo)     # right return shade
    # Subtle recessed vertical teal ceramic reveal line down fin spine
    _fill(im, 8, 1, 9, 15, tl_mid)
    _fill(im, 8, 17, 9, 31, tl_mid)
    # Floor-slab tie joints at y=0, 15, 16, 31
    for jy, col in ((0, cw_hi), (15, c_dk), (16, cw_hi), (31, c_dk)):
        _fill(im, 4, jy, 12, jy + 1, col)
    # Subtle side cast shadow onto wall behind fin
    _fill(im, 12, 0, 13, 32, c_dk)
    _fill(im, 12, 15, 13, 16, tl_lo)
    return im


def make_m062_porch_plinth_arcade_3x1() -> Image.Image:
    """48x16 Monumental stone-plinth ground arcade bay (`기단 석재 열주 아케이드 3x1`, 100% opaque)."""
    im = Image.new("RGBA", (48, 16), rc("stone", 2))
    st_out = rc("stone", 0)
    st_dk = rc("stone", 1)
    st_lo = rc("stone", 2)
    st_mid = rc("stone", 4)
    st_hi = rc("stone", 5)
    cr_top = rc("cream", 6)
    cr_mid = rc("cream", 4)
    gl_dk = rc("glass", 1)
    gl_mid = rc("glass", 3)
    gl_lt = rc("glass", 4)
    gl_hi = rc("glass", 5)
    pv_lo = rc("pavement", 2)
    pv_mid = rc("pavement", 4)
    c_dk = rc("concrete", 1)

    # Heavy carved granite transfer entablature (y=0..4)
    _fill(im, 0, 0, 48, 1, st_out)
    _fill(im, 0, 1, 48, 2, cr_top)
    _fill(im, 0, 2, 48, 3, st_hi)
    _fill(im, 0, 3, 48, 4, st_out)

    # Recessed colonnade gallery shadow + 2 symmetrical glazed state-shop bays
    _fill(im, 0, 4, 48, 13, c_dk)
    _fill(im, 0, 4, 48, 6, st_out)     # deep coffered soffit shadow
    for bx0, bx1 in ((8, 22), (26, 40)):
        _fill(im, bx0, 6, bx1, 13, st_out)
        _fill(im, bx0 + 1, 7, bx1 - 1, 12, gl_mid)
        _fill(im, bx0 + 1, 7, bx1 - 1, 8, gl_dk)
        _fill(im, bx0 + 6, 7, bx0 + 8, 12, cr_mid)  # central display mullion
        _set(im, bx0 + 2, 9, gl_hi)
        _set(im, bx0 + 3, 8, gl_lt)
        _set(im, bx0 + 10, 9, gl_hi)

    # Stone sidewalk step & curb along bottom (y=13..16)
    _fill(im, 0, 13, 48, 14, pv_lo)
    _fill(im, 0, 14, 48, 15, pv_mid)
    for sx in range(6, 48, 8):
        _set(im, sx, 14, pv_lo)
    _fill(im, 0, 15, 48, 16, st_out)

    # Three monumental fluted granite columns (left 0..7, center 21..27, right 41..48)
    for cx0, cx1 in ((0, 7), (21, 27), (41, 48)):
        _fill(im, cx0, 3, cx1, 15, st_out)
        _fill(im, cx0 + 1, 4, cx1 - 1, 14, st_mid)
        _fill(im, cx0 + 1, 4, cx0 + 3, 14, cr_top)  # sunlit left edge
        _fill(im, cx1 - 2, 4, cx1 - 1, 14, st_lo)   # shaded right edge
        # Capital & granite base plinth
        _fill(im, cx0, 4, cx1, 5, st_hi)
        _fill(im, cx0, 13, cx1, 15, st_dk)
        _fill(im, cx0 + 1, 13, cx1 - 1, 14, st_hi)
    return im


def make_m062_prop_mosaic_frieze_3x1() -> Image.Image:
    """48x16 Purely geometric Pyongyang ceramic mosaic architectural frieze (`기하학 모자이크 띠장 3x1`)."""
    im = Image.new("RGBA", (48, 16), TRANSPARENT)
    st_out = rc("stone", 0)
    st_mid = rc("stone", 4)
    st_hi = rc("stone", 6)
    tl_lo = rc("teal", 2)
    tl_mid = rc("teal", 4)
    tl_hi = rc("teal", 5)
    pk_mid = rc("pink", 4)
    pk_hi = rc("pink", 5)
    cr_mid = rc("cream", 4)
    cr_top = rc("cream", 6)
    y_mid = rc("yellow", 4)

    # Stone architectural molding frame (x=1..47, y=2..14)
    _fill(im, 1, 2, 47, 14, st_out)
    _fill(im, 2, 3, 46, 13, st_hi)
    _fill(im, 3, 4, 45, 12, tl_lo)

    # Stepped geometric chevron/diamond ceramic tile pattern (pure ornament, zero text)
    px = im.load()
    for y in range(4, 12):
        by = y - 4
        for x in range(3, 45):
            bx = (x - 3) % 7
            d = abs(bx - 3) + abs(by - 3.5)
            cell_idx = (x - 3) // 7
            if d <= 1.2:
                px[x, y] = y_mid if cell_idx % 2 == 0 else pk_hi
            elif d <= 2.2:
                px[x, y] = cr_top if by <= 3 else (pk_mid if cell_idx % 2 == 1 else cr_mid)
            elif d <= 3.3:
                px[x, y] = tl_hi if by <= 3 else tl_mid
            else:
                px[x, y] = tl_lo

    # Grounded lower cornice trim
    _fill(im, 1, 13, 47, 14, st_mid)
    _fill(im, 2, 14, 46, 15, st_out)
    return im


def make_m062_crown_twin_core_3x2() -> Image.Image:
    """48x32 Monumental brutalist concrete elevator/staircase rooftop headhouse (`옥상 계단실·기계실 3x2`)."""
    im = Image.new("RGBA", (48, 32), TRANSPARENT)
    c_out = rc("concrete", 0)
    c_dk = rc("concrete", 1)
    c_lo = rc("concrete", 2)
    c_mid = rc("concrete", 4)
    c_hi = rc("concrete", 5)
    c_top = rc("concrete", 6)
    cw_hi = rc("coolwhite", 5)
    s_out = rc("steel", 0)
    s_lo = rc("steel", 2)
    s_mid = rc("steel", 4)
    s_hi = rc("steel", 5)
    tl_mid = rc("teal", 4)

    # Outer grounded mass (x=2..46, y=3..31)
    _fill(im, 2, 3, 46, 31, c_out)

    # 1. 3/4 Parapet concrete roof deck with recessed gravel pan (y=4..15)
    _fill(im, 3, 4, 45, 15, cw_hi)
    _fill(im, 4, 5, 44, 14, c_mid)
    _fill(im, 5, 6, 43, 13, c_lo)
    _fill(im, 7, 7, 41, 12, c_mid)
    # Central mechanical skylight / vent hatch
    _fill(im, 16, 8, 32, 12, s_out)
    _fill(im, 17, 9, 31, 11, s_hi)
    _fill(im, 23, 8, 25, 12, s_lo)

    # 2. Front brutalist ribbed facade (y=15..29)
    _fill(im, 3, 15, 45, 16, cw_hi)
    _fill(im, 3, 16, 45, 17, tl_mid)   # crisp teal coping accent line
    _fill(im, 3, 17, 45, 29, c_hi)
    _fill(im, 3, 17, 6, 29, c_top)     # sunlit left pilaster
    _fill(im, 42, 17, 45, 29, c_lo)    # right shadow pilaster
    _fill(im, 3, 27, 45, 29, c_lo)     # base skirt

    # Symmetrical triple louvered concrete ventilation bays
    for vx in (8, 19, 30):
        _fill(im, vx, 19, vx + 10, 26, s_out)
        _fill(im, vx + 1, 20, vx + 9, 25, s_lo)
        for ly in (20, 22, 24):
            _fill(im, vx + 1, ly, vx + 9, ly + 1, s_mid)
        _fill(im, vx, 26, vx + 10, 27, cw_hi)

    # 3. Grounded contact base on host roof deck (y=29..31)
    _fill(im, 2, 29, 46, 30, c_dk)
    _fill(im, 1, 30, 47, 31, c_out)
    return im


def build_bespoke_parts() -> list[str]:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    parts: list[tuple[str, Image.Image]] = [
        ("m062_crown_brutalist_arch_4x2", make_m062_crown_brutalist_arch_4x2()),
        ("m062_win_recessed_loggia_1x1", make_m062_win_recessed_loggia_1x1()),
        ("m062_prop_vertical_fin_1x2", make_m062_prop_vertical_fin_1x2()),
        ("m062_porch_plinth_arcade_3x1", make_m062_porch_plinth_arcade_3x1()),
        ("m062_prop_mosaic_frieze_3x1", make_m062_prop_mosaic_frieze_3x1()),
        ("m062_crown_twin_core_3x2", make_m062_crown_twin_core_3x2()),
    ]
    ids: list[str] = []
    for pid, im in parts:
        _check_single_8conn(im, pid)
        save_modern_part(im, PARTS_DIR / f"{pid}.png", check_dark0=True)
        ids.append(pid)
    return ids


# ---------------------------------------------------------------------------
# Modular Stamp Helpers
# ---------------------------------------------------------------------------

def deck(prefix: str, x: int, y: int, w: int, h: int) -> dict[str, Any]:
    assert w >= 2 and h >= 2, f"deck {prefix} must be >= 2x2 (got {w}x{h})"
    return {
        "macro": "deck_9slice",
        "x": x, "y": y, "w": w, "h": h,
        "nw": f"{prefix}_nw", "n": f"{prefix}_n", "ne": f"{prefix}_ne",
        "w_edge": f"{prefix}_w", "center": [f"{prefix}_cA", f"{prefix}_cB"], "e_edge": f"{prefix}_e",
        "sw": f"{prefix}_sw", "s": f"{prefix}_s", "se": f"{prefix}_se",
    }


def sloped_roof(prefix: str, x: int, y: int, w: int, h: int) -> list[dict[str, Any]]:
    assert h >= 2 and w >= 2, f"sloped_roof {prefix} needs w>=2, h>=2"
    ops: list[dict[str, Any]] = [
        {
            "macro": "wall_span", "x": x, "y": y, "w": w,
            "left": f"{prefix}_ridge_l", "mids": [f"{prefix}_ridge_m"], "right": f"{prefix}_ridge_r",
        },
    ]
    for ry in range(y + 1, y + h - 1):
        ops.append({
            "macro": "wall_span", "x": x, "y": ry, "w": w,
            "left": f"{prefix}_slope_l",
            "mids": [f"{prefix}_slope_mA", f"{prefix}_slope_mB"],
            "right": f"{prefix}_slope_r",
        })
    ops.append({
        "macro": "wall_span", "x": x, "y": y + h - 1, "w": w,
        "left": f"{prefix}_eave_l", "mids": [f"{prefix}_eave_m"], "right": f"{prefix}_eave_r",
    })
    return ops


def walls(prefix: str, x: int, y0: int, y1: int, w: int, *, ground_row: bool = True) -> list[dict[str, Any]]:
    """Fill vertical wall rows from y0..y1 inclusive (gf row at y1 if ground_row)."""
    ops: list[dict[str, Any]] = []
    for gy in range(y0, y1 + 1):
        if ground_row and gy == y1:
            ops.append({
                "macro": "wall_span", "x": x, "y": gy, "w": w,
                "left": f"{prefix}_gf_l", "mids": [f"{prefix}_gf_m"], "right": f"{prefix}_gf_r",
            })
        else:
            mids = [f"{prefix}_mA", f"{prefix}_mB"] if gy % 2 == 0 else [f"{prefix}_mB", f"{prefix}_mA"]
            ops.append({
                "macro": "wall_span", "x": x, "y": gy, "w": w,
                "left": f"{prefix}_l", "mids": mids, "right": f"{prefix}_r",
            })
    return ops


def st(part: str, x: int, y: int) -> dict[str, Any]:
    return {"part": part, "x": x, "y": y}


# ---------------------------------------------------------------------------
# 20 Distinct Pyongyang Kwangbok / Changjon Apartment Slab Blocks
# ---------------------------------------------------------------------------

def build_20_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Classic Kwangbok Street wide brutalist concrete slab (14x10)
    s1: list[dict[str, Any]] = [
        deck("kp_deck_conc", 0, 0, 14, 3),
        *walls("kp_wall_panel", 0, 3, 9, 14, ground_row=True),
        # Grounded rooftop headhouses & mechanical props on 3-row solid deck
        st("m062_crown_twin_core_3x2", 2, 0),
        st("m062_crown_twin_core_3x2", 9, 0),
        st("kp_prop_hvac", 6, 1),
        st("kp_prop_tank", 7, 1),
        # Monumental vertical brutalist concrete fins
        st("m062_prop_vertical_fin_1x2", 0, 3),
        st("m062_prop_vertical_fin_1x2", 0, 5),
        st("m062_prop_vertical_fin_1x2", 0, 7),
        st("m062_prop_vertical_fin_1x2", 13, 3),
        st("m062_prop_vertical_fin_1x2", 13, 5),
        st("m062_prop_vertical_fin_1x2", 13, 7),
    ]
    for wy in range(3, 9):
        for wx in range(1, 13):
            if wx in (4, 9):
                s1.append(st("kp_win_ribbon", wx, wy))
            else:
                s1.append(st("m062_win_recessed_loggia_1x1" if wy % 2 == 1 else "kp_win_balc_sym", wx, wy))
    s1.extend([
        st("kp_win_casement", 1, 9),
        st("kp_door_apt_2x1", 3, 9),
        st("kp_win_casement_lit", 6, 9),
        st("kp_win_casement", 7, 9),
        st("kp_door_apt_2x1", 9, 9),
        st("kp_win_casement", 12, 9),
    ])
    buildings.append({
        "id": "m062_kwangbok_brutalist_slab",
        "nameKo": "광복거리 광폭 브루탈리스트 콘크리트 아파트",
        "nameEn": "Classic Kwangbok Street Wide Brutalist Concrete Slab",
        "category": "residential",
        "interior": "apartment",
        "width": 14, "height": 10,
        "doorEvents": [{"x": 3, "y": 9, "w": 2, "h": 1}, {"x": 9, "y": 9, "w": 2, "h": 1}],
        "tags": ["광복거리", "브루탈리즘", "콘크리트", "판상형", "아파트", "kwangbok", "brutalist", "concrete", "slab", "apartment"],
        "stamps": s1,
    })

    # 2. Symmetrical recessed-balcony block (12x10)
    s2: list[dict[str, Any]] = [
        deck("kp_deck_conc", 0, 0, 12, 3),
        *walls("kp_wall_panel", 0, 3, 9, 12, ground_row=True),
        st("kp_prop_penthouse_2x2", 5, 0),
        st("kp_prop_hvac", 2, 1),
        st("kp_prop_hvac", 9, 1),
        st("kp_prop_antenna", 1, 0),
        st("kp_prop_antenna", 10, 0),
        st("kp_prop_mosaic_2x1", 5, 3),
    ]
    for wx in (1, 2, 3, 4, 7, 8, 9, 10):
        s2.append(st("m062_win_recessed_loggia_1x1", wx, 3))
    for wy in range(4, 9):
        for wx in range(1, 11):
            if wx in (5, 6):
                s2.append(st("kp_win_ribbon" if wy % 2 == 0 else "kp_win_casement_lit", wx, wy))
            else:
                s2.append(st("m062_win_recessed_loggia_1x1", wx, wy))
    s2.extend([
        st("kp_win_casement", 1, 9),
        st("kp_win_casement_lit", 2, 9),
        st("kp_win_casement", 3, 9),
        st("kp_door_apt_2x1", 5, 9),
        st("kp_win_casement", 8, 9),
        st("kp_win_casement_lit", 9, 9),
        st("kp_win_casement", 10, 9),
    ])
    buildings.append({
        "id": "m062_sym_recessed_balc_block",
        "nameKo": "대칭 오목 발코니 아파트 블록",
        "nameEn": "Symmetrical Recessed-Balcony Apartment Block",
        "category": "residential",
        "interior": "apartment",
        "width": 12, "height": 10,
        "doorEvents": [{"x": 5, "y": 9, "w": 2, "h": 1}],
        "tags": ["대칭", "발코니", "로지아", "브루탈리즘", "아파트", "symmetrical", "recessed-balcony", "loggia", "slab"],
        "stamps": s2,
    })

    # 3. Teal-mosaic-trimmed apartment slab (13x11)
    s3: list[dict[str, Any]] = [
        deck("kp_deck_teal", 0, 0, 13, 3),
        *walls("kp_wall_mint", 0, 3, 9, 13, ground_row=False),
        *walls("kp_wall_cream", 0, 10, 10, 13, ground_row=True),
        st("m062_crown_twin_core_3x2", 5, 0),
        st("kp_prop_hvac", 2, 1),
        st("kp_prop_tank", 10, 1),
        # Signature geometric teal/cream ceramic mosaic frieze ribbons
        st("m062_prop_mosaic_frieze_3x1", 1, 3),
        st("m062_prop_mosaic_frieze_3x1", 5, 3),
        st("m062_prop_mosaic_frieze_3x1", 9, 3),
        st("m062_prop_mosaic_frieze_3x1", 5, 9),
    ]
    for wy in range(4, 9):
        for wx in range(1, 12):
            if wx == 6:
                s3.append(st("kp_win_monument_arch", wx, wy))
            else:
                s3.append(st("kp_win_balc_sym" if (wx + wy) % 2 == 0 else "m062_win_recessed_loggia_1x1", wx, wy))
    for wx in (1, 2, 3, 9, 10, 11):
        s3.append(st("kp_win_casement_lit" if wx % 2 == 1 else "kp_win_casement", wx, 9))
    s3.extend([
        st("kp_win_casement", 1, 10),
        st("kp_door_apt_2x1", 2, 10),
        st("m062_porch_plinth_arcade_3x1", 5, 10),
        st("kp_door_apt_2x1", 9, 10),
        st("kp_win_casement", 11, 10),
    ])
    buildings.append({
        "id": "m062_teal_mosaic_slab",
        "nameKo": "청록 모자이크 띠장 아파트",
        "nameEn": "Teal-Mosaic-Trimmed Apartment Slab",
        "category": "residential",
        "interior": "apartment",
        "width": 13, "height": 11,
        "doorEvents": [{"x": 2, "y": 10, "w": 2, "h": 1}, {"x": 9, "y": 10, "w": 2, "h": 1}],
        "tags": ["청록", "모자이크", "타일", "파스텔", "광복거리", "teal", "mosaic", "ceramic", "apartment", "slab"],
        "stamps": s3,
    })

    # 4. 1F-state-shop podium concrete block (13x10)
    s4: list[dict[str, Any]] = [
        # Upper 9-wide residential slab (x=2..10, deck y=0..1, walls y=2..7)
        deck("kp_deck_conc", 2, 0, 9, 2),
        *walls("kp_wall_panel", 2, 2, 7, 9, ground_row=False),
        # Flanking 2-wide podium terrace roofs (x=0..1 and x=11..12, y=6..7)
        deck("kp_deck_cream", 0, 6, 2, 2),
        deck("kp_deck_cream", 11, 6, 2, 2),
        # Unified 13-wide 2-story state-shop podium (x=0..12, y=8..9)
        *walls("kp_wall_cream", 0, 8, 9, 13, ground_row=True),
        # Grounded rooftop props on upper solid deck
        st("kp_prop_hvac", 3, 0),
        st("kp_prop_tank", 6, 0),
        st("kp_prop_antenna", 9, 0),
        # Geometric architectural shop fascia banners (no real slogans)
        st("kp_sign_shop_blue_2x1", 2, 8),
        st("kp_prop_mosaic_2x1", 5, 8),
        st("kp_sign_shop_blue_2x1", 9, 8),
    ]
    for wy in range(2, 8):
        for wx in range(3, 10):
            s4.append(st("m062_win_recessed_loggia_1x1" if wx in (4, 6, 8) else "kp_win_casement", wx, wy))
    for wx in (0, 1, 4, 8, 11, 12):
        if wx in (1, 11):
            s4.append(st("kp_win_casement_lit", wx, 8))
    s4.extend([
        st("kp_win_shop_2x1", 1, 9),
        st("kp_awning_teal_2x1", 1, 9),
        st("kp_door_shop_2x1", 4, 9),
        st("kp_door_apt_2x1", 7, 9),
        st("kp_win_shop_2x1", 10, 9),
        st("kp_awning_teal_2x1", 10, 9),
    ])
    buildings.append({
        "id": "m062_state_shop_podium_block",
        "nameKo": "1층 국영상점 포디움 콘크리트 아파트",
        "nameEn": "1F State-Shop Podium Concrete Block",
        "category": "commercial",
        "interior": "shop",
        "width": 13, "height": 10,
        "doorEvents": [{"x": 4, "y": 9, "w": 2, "h": 1}, {"x": 7, "y": 9, "w": 2, "h": 1}],
        "tags": ["국영상점", "상점포디움", "주상복합", "콘크리트", "광복거리", "state-shop", "podium", "mixed-use", "concrete"],
        "stamps": s4,
    })

    # 5. Stepped-terrace brutalist residence (14x12)
    s5: list[dict[str, Any]] = [
        # Top center tier (x=4..9, w=6, deck y=0..1, walls y=2..3)
        deck("kp_deck_conc", 4, 0, 6, 2),
        *walls("kp_wall_panel", 4, 2, 3, 6, ground_row=False),
        # Middle stepped wings (x=2..3 and x=10..11, decks y=2..3) + unified walls x=2..11 y=4..6
        deck("kp_deck_teal", 2, 2, 2, 2),
        deck("kp_deck_teal", 10, 2, 2, 2),
        *walls("kp_wall_panel", 2, 4, 6, 10, ground_row=False),
        # Lower stepped wings (x=0..1 and x=12..13, decks y=5..6) + unified base x=0..13 y=7..11
        deck("kp_deck_conc", 0, 5, 2, 2),
        deck("kp_deck_conc", 12, 5, 2, 2),
        *walls("kp_wall_panel", 0, 7, 10, 14, ground_row=False),
        *walls("kp_wall_cream", 0, 11, 11, 14, ground_row=True),
        # Grounded rooftop props on top deck
        st("kp_prop_hvac", 5, 0),
        st("kp_prop_tank", 7, 0),
        st("kp_prop_antenna", 8, 0),
        st("kp_prop_mosaic_2x1", 6, 7),
    ]
    for wx in (5, 6, 7, 8):
        s5.append(st("m062_win_recessed_loggia_1x1", wx, 2))
        s5.append(st("kp_win_balc_sym", wx, 3))
    for wy in range(4, 7):
        for wx in range(3, 11):
            s5.append(st("m062_win_recessed_loggia_1x1" if wy % 2 == 0 else "kp_win_balc_sym", wx, wy))
    for wy in range(7, 11):
        for wx in range(1, 13):
            if wy == 7 and wx in (6, 7):
                continue
            s5.append(st("m062_win_recessed_loggia_1x1" if (wx + wy) % 2 == 0 else "kp_win_ribbon", wx, wy))
    s5.extend([
        st("m062_porch_plinth_arcade_3x1", 1, 11),
        st("kp_door_colonnade_2x1", 6, 11),
        st("m062_porch_plinth_arcade_3x1", 10, 11),
    ])
    buildings.append({
        "id": "m062_stepped_terrace_residence",
        "nameKo": "계단식 테라스 브루탈리스트 아파트",
        "nameEn": "Stepped-Terrace Brutalist Residence",
        "category": "residential",
        "interior": "apartment",
        "width": 14, "height": 12,
        "doorEvents": [{"x": 6, "y": 11, "w": 2, "h": 1}],
        "tags": ["계단식", "테라스", "브루탈리즘", "광복거리", "아파트", "stepped", "terrace", "brutalist", "ziggurat"],
        "stamps": s5,
    })

    # 6. Twin-core monumental apartment slab (15x11)
    s6: list[dict[str, Any]] = [
        deck("kp_deck_cream", 0, 0, 15, 3),
        *walls("kp_wall_cream", 0, 3, 10, 15, ground_row=True),
        # Twin monumental staircase/elevator headhouses on solid 3-row roof
        st("m062_crown_twin_core_3x2", 2, 0),
        st("m062_crown_twin_core_3x2", 10, 0),
        st("kp_prop_hvac", 7, 1),
        st("kp_prop_antenna", 6, 0),
        st("kp_prop_antenna", 8, 0),
        # Vertical concrete structural fins framing the two vertical cores
        st("m062_prop_vertical_fin_1x2", 1, 3),
        st("m062_prop_vertical_fin_1x2", 1, 5),
        st("m062_prop_vertical_fin_1x2", 1, 7),
        st("m062_prop_vertical_fin_1x2", 5, 3),
        st("m062_prop_vertical_fin_1x2", 5, 5),
        st("m062_prop_vertical_fin_1x2", 5, 7),
        st("m062_prop_vertical_fin_1x2", 9, 3),
        st("m062_prop_vertical_fin_1x2", 9, 5),
        st("m062_prop_vertical_fin_1x2", 9, 7),
        st("m062_prop_vertical_fin_1x2", 13, 3),
        st("m062_prop_vertical_fin_1x2", 13, 5),
        st("m062_prop_vertical_fin_1x2", 13, 7),
        st("m062_prop_mosaic_frieze_3x1", 6, 3),
    ]
    for wy in range(3, 10):
        for wx in (2, 3, 4, 6, 7, 8, 10, 11, 12):
            if wy == 3 and wx in (6, 7, 8):
                continue
            if wx in (3, 11):
                s6.append(st("kp_win_monument_arch", wx, wy))
            else:
                s6.append(st("m062_win_recessed_loggia_1x1" if wy % 2 == 0 else "kp_win_balc_sym", wx, wy))
    s6.extend([
        st("kp_win_casement", 1, 10),
        st("kp_door_colonnade_2x1", 2, 10),
        st("m062_porch_plinth_arcade_3x1", 6, 10),
        st("kp_door_colonnade_2x1", 11, 10),
        st("kp_win_casement", 13, 10),
    ])
    buildings.append({
        "id": "m062_twin_core_monumental",
        "nameKo": "쌍코어 기념비적 대단지 아파트",
        "nameEn": "Twin-Core Monumental Apartment Slab",
        "category": "residential",
        "interior": "apartment",
        "width": 15, "height": 11,
        "doorEvents": [{"x": 2, "y": 10, "w": 2, "h": 1}, {"x": 11, "y": 10, "w": 2, "h": 1}],
        "tags": ["쌍코어", "기념비적", "대형아파트", "광복거리", "석재기단", "twin-core", "monumental", "slab"],
        "stamps": s6,
    })

    # 7. Cream-precast 8F residential block (10x11)
    s7: list[dict[str, Any]] = [
        deck("kp_deck_cream", 0, 0, 10, 2),
        *walls("kp_wall_cream", 0, 2, 10, 10, ground_row=True),
        st("kp_prop_penthouse_2x2", 4, 0),
        st("kp_prop_hvac", 1, 0),
        st("kp_prop_tank", 8, 0),
    ]
    for wy in range(2, 10):
        for wx in range(1, 9):
            if wx in (4, 5):
                s7.append(st("kp_win_ribbon" if wy % 2 == 0 else "kp_win_casement_lit", wx, wy))
            else:
                s7.append(st("kp_win_balc_sym" if wy % 2 == 0 else "kp_win_casement", wx, wy))
    s7.extend([
        st("kp_win_casement", 1, 10),
        st("kp_win_casement_lit", 2, 10),
        st("kp_door_apt_2x1", 4, 10),
        st("kp_win_casement", 7, 10),
        st("kp_win_casement_lit", 8, 10),
    ])
    buildings.append({
        "id": "m062_cream_precast_8f",
        "nameKo": "크림 프리캐스트 8층 주거동",
        "nameEn": "Cream-Precast 8F Residential Block",
        "category": "residential",
        "interior": "apartment",
        "width": 10, "height": 11,
        "doorEvents": [{"x": 4, "y": 10, "w": 2, "h": 1}],
        "tags": ["크림", "프리캐스트", "8층", "아파트", "평양", "cream", "precast", "8f", "residential"],
        "stamps": s7,
    })

    # 8. Corner-bay brutalist housing block (11x10)
    s8: list[dict[str, Any]] = [
        # Taller left corner bastion (x=0..4, w=5, deck y=0..1, walls y=2..9)
        deck("kp_deck_conc", 0, 0, 5, 2),
        *walls("kp_wall_panel", 0, 2, 9, 5, ground_row=True),
        # Lower stepped right residential wing (x=5..10, w=6, deck y=2..3, walls y=4..9)
        deck("kp_deck_conc", 5, 2, 6, 2),
        *walls("kp_wall_panel", 5, 4, 9, 6, ground_row=True),
        # Grounded rooftop props on both solid decks
        st("kp_prop_hvac", 1, 0),
        st("kp_prop_antenna", 3, 0),
        st("kp_prop_solar_2x1", 7, 2),
        # Corner bastion brutalist fins
        st("m062_prop_vertical_fin_1x2", 0, 2),
        st("m062_prop_vertical_fin_1x2", 0, 4),
        st("m062_prop_vertical_fin_1x2", 0, 6),
        st("m062_prop_vertical_fin_1x2", 4, 2),
        st("m062_prop_vertical_fin_1x2", 4, 4),
        st("m062_prop_vertical_fin_1x2", 4, 6),
    ]
    for wy in range(2, 9):
        for wx in (1, 2, 3):
            s8.append(st("m062_win_recessed_loggia_1x1" if wy % 2 == 0 else "kp_win_ribbon", wx, wy))
    for wy in range(4, 9):
        for wx in range(6, 10):
            s8.append(st("kp_win_balc_sym" if (wx + wy) % 2 == 0 else "kp_win_casement_lit", wx, wy))
    s8.extend([
        st("kp_door_apt_2x1", 1, 9),
        st("kp_win_casement", 6, 9),
        st("kp_door_apt_2x1", 7, 9),
    ])
    buildings.append({
        "id": "m062_corner_bay_brutalist",
        "nameKo": "코너 베이 브루탈리스트 주거 블록",
        "nameEn": "Corner-Bay Brutalist Housing Block",
        "category": "residential",
        "interior": "apartment",
        "width": 11, "height": 10,
        "doorEvents": [{"x": 1, "y": 9, "w": 2, "h": 1}, {"x": 7, "y": 9, "w": 2, "h": 1}],
        "tags": ["코너형", "브루탈리즘", "단차", "콘크리트", "아파트", "corner-bay", "brutalist", "housing"],
        "stamps": s8,
    })

    # 9. Narrow 6-wide concrete walkup flat (6x8)
    s9: list[dict[str, Any]] = [
        deck("kp_deck_conc", 0, 0, 6, 2),
        *walls("kp_wall_panel", 0, 2, 7, 6, ground_row=True),
        st("kp_prop_chimney", 1, 0),
        st("kp_prop_tank", 3, 0),
        st("kp_prop_antenna", 4, 0),
    ]
    for wy in range(2, 7):
        for wx in range(1, 5):
            if wy % 2 == 0 and wx in (1, 4):
                s9.append(st("m062_win_recessed_loggia_1x1", wx, wy))
            else:
                s9.append(st("kp_win_casement_lit" if (wx + wy) % 3 == 0 else "kp_win_casement", wx, wy))
    s9.extend([
        st("kp_win_casement", 1, 7),
        st("kp_door_apt_2x1", 2, 7),
        st("kp_win_casement", 4, 7),
    ])
    buildings.append({
        "id": "m062_narrow_concrete_walkup",
        "nameKo": "협폭 6칸 콘크리트 공동주택",
        "nameEn": "Narrow 6-Wide Concrete Walkup Flat",
        "category": "residential",
        "interior": "apartment",
        "width": 6, "height": 8,
        "doorEvents": [{"x": 2, "y": 7, "w": 2, "h": 1}],
        "tags": ["협폭", "소형아파트", "콘크리트", "워크업", "공동주택", "narrow", "walkup", "concrete", "flat"],
        "stamps": s9,
    })

    # 10. Coral-accent Changjon apartment (10x12)
    s10: list[dict[str, Any]] = [
        deck("kp_deck_cream", 0, 0, 10, 3),
        *walls("kp_wall_coral", 0, 3, 10, 10, ground_row=False),
        *walls("kp_wall_cream", 0, 11, 11, 10, ground_row=True),
        # Grounded rooftop spire & mechanical props on 3-row solid deck
        st("kp_prop_spire_2x2", 4, 0),
        st("kp_prop_hvac", 1, 1),
        st("kp_prop_hvac", 8, 1),
        st("kp_prop_mosaic_2x1", 4, 3),
        st("m062_prop_vertical_fin_1x2", 0, 4),
        st("m062_prop_vertical_fin_1x2", 0, 6),
        st("m062_prop_vertical_fin_1x2", 0, 8),
        st("m062_prop_vertical_fin_1x2", 9, 4),
        st("m062_prop_vertical_fin_1x2", 9, 6),
        st("m062_prop_vertical_fin_1x2", 9, 8),
    ]
    for wx in (1, 2, 7, 8):
        s10.append(st("kp_win_balc_sym", wx, 3))
    for wy in range(4, 11):
        for wx in range(1, 9):
            if wx in (4, 5):
                s10.append(st("kp_win_ribbon", wx, wy))
            else:
                s10.append(st("kp_win_balc_sym" if wy % 2 == 0 else "m062_win_recessed_loggia_1x1", wx, wy))
    s10.extend([
        st("m062_porch_plinth_arcade_3x1", 1, 11),
        st("kp_door_colonnade_2x1", 4, 11),
        st("m062_porch_plinth_arcade_3x1", 6, 11),
    ])
    buildings.append({
        "id": "m062_changjon_coral_apt",
        "nameKo": "창전거리 코랄 파스텔 고층 아파트",
        "nameEn": "Coral-Accent Changjon Apartment",
        "category": "residential",
        "interior": "apartment",
        "width": 10, "height": 12,
        "doorEvents": [{"x": 4, "y": 11, "w": 2, "h": 1}],
        "tags": ["창전거리", "코랄", "살구색", "파스텔", "고층아파트", "changjon", "coral", "pastel", "apartment"],
        "stamps": s10,
    })

    # 11. Wide symmetrical courtyard block (15x9)
    s11: list[dict[str, Any]] = [
        # Flanking taller end wings (x=0..3 and x=11..14, deck y=0..1, walls y=2..8)
        deck("kp_deck_conc", 0, 0, 4, 2),
        deck("kp_deck_conc", 11, 0, 4, 2),
        *walls("kp_wall_panel", 0, 2, 8, 4, ground_row=True),
        *walls("kp_wall_panel", 11, 2, 8, 4, ground_row=True),
        # Central recessed-height courtyard wing (x=4..10, deck y=1..2, walls y=3..8)
        deck("kp_deck_cream", 4, 1, 7, 2),
        *walls("kp_wall_cream", 4, 3, 8, 7, ground_row=True),
        # Grounded rooftop props on all three solid decks
        st("kp_prop_hvac", 1, 0),
        st("kp_prop_tank", 13, 0),
        st("m062_crown_twin_core_3x2", 6, 1),
        st("m062_prop_mosaic_frieze_3x1", 6, 3),
    ]
    for wy in range(2, 8):
        for wx in (1, 2, 12, 13):
            s11.append(st("m062_win_recessed_loggia_1x1" if wy % 2 == 0 else "kp_win_balc_sym", wx, wy))
    for wy in range(4, 8):
        for wx in range(5, 10):
            s11.append(st("kp_win_casement_lit" if (wx + wy) % 2 == 0 else "kp_win_balc_sym", wx, wy))
    s11.extend([
        st("kp_door_apt_2x1", 1, 8),
        st("kp_win_casement", 4, 8),
        st("m062_porch_plinth_arcade_3x1", 6, 8),
        st("kp_win_casement", 10, 8),
        st("kp_door_apt_2x1", 12, 8),
    ])
    buildings.append({
        "id": "m062_sym_courtyard_block",
        "nameKo": "대칭 중정형 광폭 아파트 블록",
        "nameEn": "Wide Symmetrical Courtyard Block",
        "category": "residential",
        "interior": "apartment",
        "width": 15, "height": 9,
        "doorEvents": [{"x": 1, "y": 8, "w": 2, "h": 1}, {"x": 12, "y": 8, "w": 2, "h": 1}],
        "tags": ["중정형", "대칭", "광폭", "브루탈리즘", "아파트", "courtyard", "symmetrical", "wide", "block"],
        "stamps": s11,
    })

    # 12. Brutalist vertical-fin residential tower (8x13)
    s12: list[dict[str, Any]] = [
        deck("kp_deck_conc", 0, 0, 8, 3),
        *walls("kp_wall_panel", 0, 3, 11, 8, ground_row=False),
        *walls("kp_wall_cream", 0, 12, 12, 8, ground_row=True),
        st("kp_prop_penthouse_2x2", 3, 0),
        st("kp_prop_antenna", 1, 0),
        st("kp_prop_antenna", 6, 0),
        # Full-height rhythmic vertical concrete fins down columns 0, 3, 4, 7? Use 0 and 7 + inner piers 3, 4?
        # Even better: outer fins at 0 and 7, and twin center fins? Let's place fins on cols 0, 7 and 3/4 alternating?
        # Putting continuous fins on x=0 and x=7 plus bold window rhythm across x=1..6 gives super crisp tower silhouette!
        st("m062_prop_vertical_fin_1x2", 0, 3),
        st("m062_prop_vertical_fin_1x2", 0, 5),
        st("m062_prop_vertical_fin_1x2", 0, 7),
        st("m062_prop_vertical_fin_1x2", 0, 9),
        st("m062_prop_vertical_fin_1x2", 7, 3),
        st("m062_prop_vertical_fin_1x2", 7, 5),
        st("m062_prop_vertical_fin_1x2", 7, 7),
        st("m062_prop_vertical_fin_1x2", 7, 9),
        # Central vertical concrete fin ribs on col 3 & 4 at upper crown & mid-height
        st("m062_prop_vertical_fin_1x2", 3, 3),
        st("m062_prop_vertical_fin_1x2", 4, 3),
        st("m062_prop_vertical_fin_1x2", 3, 7),
        st("m062_prop_vertical_fin_1x2", 4, 7),
    ]
    for wy in range(3, 12):
        for wx in range(1, 7):
            if wx in (3, 4) and wy in (3, 4, 7, 8):
                continue
            if wx in (3, 4):
                s12.append(st("kp_win_ribbon", wx, wy))
            else:
                s12.append(st("m062_win_recessed_loggia_1x1" if wy % 2 == 1 else "kp_win_balc_sym", wx, wy))
    s12.extend([
        st("kp_win_casement", 1, 12),
        st("kp_door_colonnade_2x1", 3, 12),
        st("kp_win_casement", 6, 12),
    ])
    buildings.append({
        "id": "m062_brutalist_fin_tower",
        "nameKo": "브루탈리스트 수직 핀 고층 주거타워",
        "nameEn": "Brutalist Vertical-Fin Residential Tower",
        "category": "residential",
        "interior": "apartment",
        "width": 8, "height": 13,
        "doorEvents": [{"x": 3, "y": 12, "w": 2, "h": 1}],
        "tags": ["수직핀", "타워형", "브루탈리즘", "고층", "창전거리", "vertical-fin", "brutalist", "tower"],
        "stamps": s12,
    })

    # 13. Rooftop-archway apartment block (12x11)
    s13: list[dict[str, Any]] = [
        deck("kp_deck_teal", 0, 0, 12, 3),
        *walls("kp_wall_mint", 0, 3, 9, 12, ground_row=False),
        *walls("kp_wall_cream", 0, 10, 10, 12, ground_row=True),
        # Signature 4x2 brutalist rooftop archway centered on 3-row solid deck
        st("m062_crown_brutalist_arch_4x2", 4, 0),
        st("kp_prop_hvac", 1, 1),
        st("kp_prop_tank", 10, 1),
        st("kp_prop_mosaic_2x1", 5, 3),
        st("kp_prop_mosaic_2x1", 5, 9),
    ]
    for wx in (1, 2, 3, 8, 9, 10):
        s13.append(st("kp_win_monument_arch", wx, 3))
    for wy in range(4, 9):
        for wx in range(1, 11):
            s13.append(st("kp_win_balc_sym" if (wx + wy) % 2 == 0 else "m062_win_recessed_loggia_1x1", wx, wy))
    for wx in (1, 2, 3, 8, 9, 10):
        s13.append(st("kp_win_ribbon", wx, 9))
    s13.extend([
        st("m062_porch_plinth_arcade_3x1", 1, 10),
        st("kp_door_colonnade_2x1", 5, 10),
        st("m062_porch_plinth_arcade_3x1", 8, 10),
    ])
    buildings.append({
        "id": "m062_rooftop_archway_block",
        "nameKo": "옥상 아치 조형관 아파트 블록",
        "nameEn": "Rooftop-Archway Apartment Block",
        "category": "residential",
        "interior": "apartment",
        "width": 12, "height": 11,
        "doorEvents": [{"x": 5, "y": 10, "w": 2, "h": 1}],
        "tags": ["옥상아치", "아치조형", "민트", "창전거리", "광복거리", "rooftop-archway", "arch", "apartment"],
        "stamps": s13,
    })

    # 14. Concrete-and-green-tile hybrid residence (11x10)
    s14: list[dict[str, Any]] = [
        # Glazed jade-green Korean tile hip/sloped roof (3 rows y=0..2)
        *sloped_roof("kp_roof_green", 0, 0, 11, 3),
        # Modernist concrete & cream hybrid body (y=3..9)
        *walls("kp_wall_cream", 0, 3, 5, 11, ground_row=False),
        *walls("kp_wall_panel", 0, 6, 9, 11, ground_row=True),
        st("m062_prop_mosaic_frieze_3x1", 4, 6),
    ]
    for wx in range(1, 10):
        s14.append(st("kp_win_monument_arch", wx, 3))
    for wy in (4, 5):
        for wx in range(1, 10):
            s14.append(st("kp_win_balc_sym" if wx % 2 == 1 else "kp_win_casement_lit", wx, wy))
    for wy in (6, 7, 8):
        for wx in range(1, 10):
            if wy == 6 and wx in (4, 5, 6):
                continue
            s14.append(st("m062_win_recessed_loggia_1x1" if wy == 7 else "kp_win_casement", wx, wy))
    s14.extend([
        st("m062_porch_plinth_arcade_3x1", 1, 9),
        st("kp_door_colonnade_2x1", 4, 9),
        st("m062_porch_plinth_arcade_3x1", 7, 9),
    ])
    buildings.append({
        "id": "m062_conc_green_tile_hybrid",
        "nameKo": "청기와 절충형 콘크리트 아파트",
        "nameEn": "Concrete-and-Green-Tile Hybrid Residence",
        "category": "residential",
        "interior": "apartment",
        "width": 11, "height": 10,
        "doorEvents": [{"x": 4, "y": 9, "w": 2, "h": 1}],
        "tags": ["청기와", "절충식", "콘크리트", "전통지붕", "평양", "green-tile", "hybrid", "concrete", "residence"],
        "stamps": s14,
    })

    # 15. Compact mid-rise workers' flat (8x6)
    s15: list[dict[str, Any]] = [
        deck("kp_deck_conc", 0, 0, 8, 2),
        *walls("kp_wall_panel", 0, 2, 5, 8, ground_row=True),
        st("kp_prop_chimney", 1, 0),
        st("kp_prop_hvac", 4, 0),
        st("kp_prop_tank", 6, 0),
    ]
    for wy in range(2, 5):
        for wx in range(1, 7):
            s15.append(st("kp_win_casement_lit" if (wx + wy) % 3 == 0 else "kp_win_casement", wx, wy))
    s15.extend([
        st("kp_win_casement", 1, 5),
        st("kp_door_apt_2x1", 3, 5),
        st("kp_win_casement", 6, 5),
    ])
    buildings.append({
        "id": "m062_compact_workers_flat",
        "nameKo": "중층 노동자 콘크리트 연립주택",
        "nameEn": "Compact Mid-Rise Workers' Flat",
        "category": "residential",
        "interior": "apartment",
        "width": 8, "height": 6,
        "doorEvents": [{"x": 3, "y": 5, "w": 2, "h": 1}],
        "tags": ["중층", "연립주택", "노동자주택", "콘크리트", "컴팩트", "compact", "mid-rise", "workers-flat"],
        "stamps": s15,
    })

    # 16. Double-wing symmetrical slab (14x10)
    s16: list[dict[str, Any]] = [
        # Elevated central mint spine (x=5..8, w=4, deck y=0..1, walls y=2..9)
        deck("kp_deck_teal", 5, 0, 4, 2),
        *walls("kp_wall_mint", 5, 2, 9, 4, ground_row=True),
        # Symmetrical flanking concrete apartment wings (x=0..4 & x=9..13, deck y=1..2, walls y=3..9)
        deck("kp_deck_conc", 0, 1, 5, 2),
        deck("kp_deck_conc", 9, 1, 5, 2),
        *walls("kp_wall_panel", 0, 3, 9, 5, ground_row=True),
        *walls("kp_wall_panel", 9, 3, 9, 5, ground_row=True),
        # Grounded rooftop props on all solid decks
        st("kp_prop_penthouse_2x2", 6, 0),
        st("kp_prop_solar_2x1", 1, 1),
        st("kp_prop_solar_2x1", 11, 1),
        st("kp_prop_mosaic_2x1", 6, 2),
    ]
    for wy in range(3, 9):
        for wx in (6, 7):
            s16.append(st("kp_win_ribbon" if wy % 2 == 0 else "kp_win_balc_sym", wx, wy))
        for wx in (1, 2, 3, 10, 11, 12):
            s16.append(st("m062_win_recessed_loggia_1x1" if wy % 2 == 1 else "kp_win_balc_sym", wx, wy))
    s16.extend([
        st("kp_door_apt_2x1", 2, 9),
        st("kp_win_casement_lit", 6, 9),
        st("kp_win_casement", 7, 9),
        st("kp_door_apt_2x1", 10, 9),
    ])
    buildings.append({
        "id": "m062_double_wing_sym_slab",
        "nameKo": "쌍익 대칭형 판상 아파트",
        "nameEn": "Double-Wing Symmetrical Slab",
        "category": "residential",
        "interior": "apartment",
        "width": 14, "height": 10,
        "doorEvents": [{"x": 2, "y": 9, "w": 2, "h": 1}, {"x": 10, "y": 9, "w": 2, "h": 1}],
        "tags": ["쌍익", "대칭형", "판상형", "광복거리", "아파트", "double-wing", "symmetrical", "slab"],
        "stamps": s16,
    })

    # 17. Stone-plinth monumental apartment (12x11)
    s17: list[dict[str, Any]] = [
        deck("kp_deck_cream", 0, 0, 12, 3),
        *walls("kp_wall_panel", 0, 3, 8, 12, ground_row=False),
        *walls("kp_wall_cream", 0, 9, 10, 12, ground_row=True),
        # Grounded monumental archway crown on solid 3-row cream deck
        st("m062_crown_brutalist_arch_4x2", 4, 0),
        st("kp_prop_hvac", 1, 1),
        st("kp_prop_hvac", 10, 1),
        # Continuous mosaic belt separating concrete upper body from 2F stone podium
        st("m062_prop_mosaic_frieze_3x1", 1, 8),
        st("m062_prop_mosaic_frieze_3x1", 8, 8),
    ]
    for wy in range(3, 8):
        for wx in range(1, 11):
            s17.append(st("m062_win_recessed_loggia_1x1" if (wx + wy) % 2 == 0 else "kp_win_balc_sym", wx, wy))
    for wx in (4, 5, 6, 7):
        s17.append(st("kp_win_ribbon", wx, 8))
    for wx in range(1, 11):
        s17.append(st("kp_win_monument_arch", wx, 9))
    s17.extend([
        st("m062_porch_plinth_arcade_3x1", 1, 10),
        st("kp_door_colonnade_2x1", 5, 10),
        st("m062_porch_plinth_arcade_3x1", 8, 10),
    ])
    buildings.append({
        "id": "m062_stone_plinth_monumental",
        "nameKo": "석재 기단 기념비적 아파트",
        "nameEn": "Stone-Plinth Monumental Apartment",
        "category": "residential",
        "interior": "apartment",
        "width": 12, "height": 11,
        "doorEvents": [{"x": 5, "y": 10, "w": 2, "h": 1}],
        "tags": ["석재기단", "열주", "기념비적", "아케이드", "평양", "stone-plinth", "monumental", "colonnade"],
        "stamps": s17,
    })

    # 18. Solar-panel retrofitted slab block (11x9)
    s18: list[dict[str, Any]] = [
        deck("kp_deck_conc", 0, 0, 11, 3),
        *walls("kp_wall_panel", 0, 3, 8, 11, ground_row=True),
        # Dense solar retrofit array strictly on solid 3-row roof deck
        st("kp_prop_solar_2x1", 1, 0),
        st("kp_prop_solar_2x1", 4, 0),
        st("kp_prop_solar_2x1", 7, 0),
        st("kp_prop_solar_2x1", 2, 1),
        st("kp_prop_solar_2x1", 6, 1),
        st("kp_prop_tank", 9, 1),
        st("kp_prop_antenna", 9, 0),
    ]
    for wy in range(3, 8):
        for wx in range(1, 10):
            if wx == 5:
                s18.append(st("kp_win_ribbon", wx, wy))
            else:
                s18.append(st("kp_win_balc_sym" if wy % 2 == 0 else "kp_win_casement_lit", wx, wy))
    s18.extend([
        st("kp_win_casement", 1, 8),
        st("kp_win_casement_lit", 2, 8),
        st("kp_door_apt_2x1", 4, 8),
        st("kp_win_casement_lit", 7, 8),
        st("kp_win_casement", 9, 8),
    ])
    buildings.append({
        "id": "m062_solar_retrofit_slab",
        "nameKo": "태양광 패널 개조 콘크리트 아파트",
        "nameEn": "Solar-Panel Retrofitted Slab Block",
        "category": "residential",
        "interior": "apartment",
        "width": 11, "height": 9,
        "doorEvents": [{"x": 4, "y": 8, "w": 2, "h": 1}],
        "tags": ["태양광", "개조", "콘크리트", "판상형", "평양", "solar", "retrofitted", "slab", "apartment"],
        "stamps": s18,
    })

    # 19. Corner shop-and-flat concrete block (9x8)
    s19: list[dict[str, Any]] = [
        deck("kp_deck_conc", 0, 0, 9, 2),
        *walls("kp_wall_panel", 0, 2, 6, 9, ground_row=False),
        *walls("kp_wall_cream", 0, 7, 7, 9, ground_row=True),
        st("kp_prop_chimney", 1, 0),
        st("kp_prop_hvac", 4, 0),
        st("kp_prop_tank", 7, 0),
        # Shop fascia sign on 2F above corner retail storefront
        st("kp_sign_shop_blue_2x1", 1, 6),
    ]
    for wy in range(2, 6):
        for wx in range(1, 8):
            s19.append(st("m062_win_recessed_loggia_1x1" if wx in (2, 5) else "kp_win_casement", wx, wy))
    for wx in (4, 5, 6, 7):
        s19.append(st("kp_win_casement_lit" if wx % 2 == 0 else "kp_win_casement", wx, 6))
    s19.extend([
        st("kp_door_shop_2x1", 1, 7),
        st("kp_win_shop_2x1", 3, 7),
        st("kp_awning_red_2x1", 3, 7),
        st("kp_door_apt_2x1", 6, 7),
    ])
    buildings.append({
        "id": "m062_corner_shop_flat_block",
        "nameKo": "모퉁이 상가·주택 복합 콘크리트 블록",
        "nameEn": "Corner Shop-and-Flat Concrete Block",
        "category": "commercial",
        "interior": "shop",
        "width": 9, "height": 8,
        "doorEvents": [{"x": 1, "y": 7, "w": 2, "h": 1}, {"x": 6, "y": 7, "w": 2, "h": 1}],
        "tags": ["모퉁이상가", "상가주택", "복합건물", "콘크리트", "평양", "corner-shop", "mixed-use", "concrete"],
        "stamps": s19,
    })

    # 20. Flagship Kwangbok Avenue mega-slab (15x13)
    s20: list[dict[str, Any]] = [
        # Elevated symmetrical center tower (x=4..10, w=7, deck y=0..2, walls y=3..10)
        deck("kp_deck_teal", 4, 0, 7, 3),
        *walls("kp_wall_mint", 4, 3, 10, 7, ground_row=False),
        # Flanking wide brutalist apartment wings (x=0..3 and x=11..14, deck y=3..4, walls y=5..10)
        deck("kp_deck_conc", 0, 3, 4, 2),
        deck("kp_deck_conc", 11, 3, 4, 2),
        *walls("kp_wall_panel", 0, 5, 10, 4, ground_row=False),
        *walls("kp_wall_panel", 11, 5, 10, 4, ground_row=False),
        # Unified monumental 2-story granite-plinth podium (x=0..14, y=11..12)
        *walls("kp_wall_cream", 0, 11, 12, 15, ground_row=True),
        # Grounded landmark rooftop silhouettes strictly on solid decks
        st("m062_crown_twin_core_3x2", 6, 0),
        st("kp_prop_antenna", 4, 0),
        st("kp_prop_antenna", 10, 0),
        st("kp_prop_hvac", 5, 1),
        st("kp_prop_hvac", 9, 1),
        st("m062_crown_brutalist_arch_4x2", 0, 3),
        st("m062_crown_brutalist_arch_4x2", 11, 3),
        # Monumental vertical brutalist fins & geometric mosaic friezes
        st("m062_prop_vertical_fin_1x2", 4, 3),
        st("m062_prop_vertical_fin_1x2", 4, 5),
        st("m062_prop_vertical_fin_1x2", 4, 7),
        st("m062_prop_vertical_fin_1x2", 4, 9),
        st("m062_prop_vertical_fin_1x2", 10, 3),
        st("m062_prop_vertical_fin_1x2", 10, 5),
        st("m062_prop_vertical_fin_1x2", 10, 7),
        st("m062_prop_vertical_fin_1x2", 10, 9),
        st("m062_prop_mosaic_frieze_3x1", 6, 3),
        st("m062_prop_mosaic_frieze_3x1", 6, 10),
    ]
    for wy in range(4, 10):
        for wx in range(5, 10):
            if wx == 7:
                s20.append(st("kp_win_monument_arch", wx, wy))
            else:
                s20.append(st("kp_win_balc_sym" if wy % 2 == 0 else "m062_win_recessed_loggia_1x1", wx, wy))
    for wy in range(5, 11):
        for wx in (1, 2, 12, 13):
            s20.append(st("m062_win_recessed_loggia_1x1" if wy % 2 == 1 else "kp_win_balc_sym", wx, wy))
    for wx in (1, 2, 4, 5, 7, 9, 10, 12, 13):
        s20.append(st("kp_win_monument_arch" if wx in (4, 7, 10) else "kp_win_casement_lit", wx, 11))
    s20.extend([
        st("kp_win_casement", 1, 12),
        st("kp_door_colonnade_2x1", 3, 12),
        st("m062_porch_plinth_arcade_3x1", 6, 12),
        st("kp_door_colonnade_2x1", 10, 12),
        st("kp_win_casement", 13, 12),
    ])
    buildings.append({
        "id": "m062_kwangbok_flagship_megaslab",
        "nameKo": "광복대로 플래그십 대형 아파트 단지",
        "nameEn": "Flagship Kwangbok Avenue Mega-Slab",
        "category": "residential",
        "interior": "apartment",
        "width": 15, "height": 13,
        "doorEvents": [{"x": 3, "y": 12, "w": 2, "h": 1}, {"x": 10, "y": 12, "w": 2, "h": 1}],
        "tags": ["광복대로", "플래그십", "대형아파트", "메가슬랩", "브루탈리즘", "아치", "flagship", "kwangbok", "mega-slab", "landmark"],
        "stamps": s20,
    })

    return buildings


def main() -> None:
    bespoke = build_bespoke_parts()
    print(f"[{PACK_ID}] generated {len(bespoke)} bespoke parts: {', '.join(bespoke)}")
    buildings = build_20_buildings()
    build_modern_pack(PACK_ID, PACK_CODE, REGION, PACK_TITLE, buildings)


if __name__ == "__main__":
    main()
