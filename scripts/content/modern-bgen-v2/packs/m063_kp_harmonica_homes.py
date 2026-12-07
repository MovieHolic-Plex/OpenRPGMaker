"""Global Modern 2,000 Pack `m063_kp_harmonica_homes` — North Korean Provincial Harmonica Houses & Rural Tiled Homes (20 buildings).

Authors 6 bespoke `m063_*` strictly architectural provincial Korean residential 16px modular parts
(zero political portraits, zero real slogans) + 20 distinct North Korean provincial harmonica houses
(*hamonika-jip*), giwa/slate rural homes, and county cottages (widths 5..12, heights 5..8) into:
    tiledata/modern-city/global2000/packs/m063_kp_harmonica_homes/

Run:
    PYTHONPATH=harness/building-gen python3 scripts/content/modern-bgen-v2/packs/m063_kp_harmonica_homes.py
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

PACK_ID = "m063_kp_harmonica_homes"
PACK_CODE = "m063"
REGION = "kp"
PACK_TITLE = "북한 지방 하모니카집·기와 민가 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# Strict Single-Component Helper for Bespoke Parts
# ---------------------------------------------------------------------------

def _check_single_8conn(im: Image.Image, pid: str) -> None:
    """Verify opaque pixels of a bespoke part form a single 8-connected mass."""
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
    assert comps == 1, f"{pid}: expected 1 8-connected component, got {comps}"


# ---------------------------------------------------------------------------
# 6 Bespoke Strictly Architectural Provincial Korean Residential Parts (`m063_*`)
# ---------------------------------------------------------------------------

def make_m063_prop_coal_chimney_1x1() -> Image.Image:
    """16x16 provincial coal/briquette heating flue chimney with corrugated rain hood."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    st_out, st_lo, st_mid, st_hi = rc("steel", 1), rc("steel", 2), rc("steel", 4), rc("steel", 6)
    co_out, co_lo, co_mid, co_hi = rc("concrete", 0), rc("concrete", 2), rc("concrete", 4), rc("concrete", 6)
    bk_lo, bk_mid, bk_hi = rc("brick", 1), rc("brick", 3), rc("brick", 5)

    # Corrugated metal rain-cap hood (y=1..4, x=3..13)
    _fill(im, 4, 1, 12, 2, st_out)
    _fill(im, 3, 2, 13, 4, st_out)
    _fill(im, 4, 2, 12, 3, st_hi)
    _fill(im, 4, 3, 12, 4, st_mid)
    # Short vertical hood struts (x=5 and x=10, y=4..6)
    _fill(im, 5, 4, 6, 6, st_out)
    _fill(im, 10, 4, 11, 6, st_out)
    # Dark soot flue throat between struts
    _fill(im, 6, 4, 10, 6, st_lo)

    # Flue pipe / plastered concrete chimney shaft (y=5..12, x=4..12)
    _fill(im, 4, 5, 12, 12, co_out)
    _fill(im, 5, 6, 11, 12, co_mid)
    _fill(im, 5, 6, 7, 12, co_hi)     # sunlit left flank
    _fill(im, 10, 6, 11, 12, co_lo)   # shaded right flank
    # Subtle brick mortar band mid-shaft
    _fill(im, 5, 8, 11, 9, co_lo)

    # Grounded brick flashing collar base resting flush on roof slope (y=11..16, x=3..13)
    _fill(im, 3, 11, 13, 16, co_out)
    _fill(im, 4, 12, 12, 15, bk_mid)
    _fill(im, 4, 12, 7, 15, bk_hi)
    _fill(im, 10, 12, 12, 15, bk_lo)
    _fill(im, 3, 15, 13, 16, st_out)
    return im


def make_m063_win_rural_timber_1x1() -> Image.Image:
    """16x16 provincial Korean painted-timber multi-pane casement window with warm interior glow."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    tl_out, tl_lo, tl_mid, tl_hi = rc("teal", 1), rc("teal", 2), rc("teal", 4), rc("teal", 5)
    gl_lo, gl_mid, gl_hi = rc("glass", 1), rc("glass", 3), rc("glass", 5)
    cr_mid, cr_hi = rc("cream", 4), rc("cream", 6)
    yl_mid, yl_hi = rc("yellow", 3), rc("yellow", 5)
    co_lo, co_mid, co_hi = rc("concrete", 1), rc("concrete", 4), rc("concrete", 6)

    # Concrete drip brow lintel (y=2..3)
    _fill(im, 1, 2, 15, 3, co_hi)
    _fill(im, 1, 3, 15, 4, co_lo)

    # Painted mint-teal provincial timber outer frame (x=2..14, y=3..13)
    _fill(im, 2, 3, 14, 13, tl_out)
    _fill(im, 3, 4, 13, 12, tl_mid)
    _fill(im, 3, 4, 13, 5, tl_hi)

    # Four divided wooden-sash window panes (top cool sky reflection, bottom warm paper/curtain glow)
    _fill(im, 4, 5, 7, 8, gl_mid)
    _fill(im, 9, 5, 12, 8, gl_lo)
    _set(im, 4, 5, gl_hi)
    _set(im, 10, 6, gl_hi)
    # Warm lower panes (traditional lined curtains / tungsten glow)
    _fill(im, 4, 9, 7, 11, cr_hi)
    _fill(im, 9, 9, 12, 11, yl_hi)
    _set(im, 6, 10, cr_mid)
    _set(im, 11, 10, yl_mid)

    # Crisp cross wooden mullions
    _fill(im, 7, 4, 9, 12, tl_mid)
    _fill(im, 7, 4, 8, 12, tl_hi)
    _fill(im, 3, 8, 13, 9, tl_lo)

    # Projecting concrete sill & under-sill shadow (y=13..15)
    _fill(im, 1, 13, 15, 14, co_hi)
    _fill(im, 1, 14, 15, 15, co_mid)
    _fill(im, 2, 15, 14, 16, co_lo)
    return im


def make_m063_win_harmonica_twin_2x1() -> Image.Image:
    """32x16 classic harmonica rowhouse paired twin casement window unit with shared drip lintel."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_lo = rc("stone", 1), rc("stone", 2)
    wh_lo, wh_mid, wh_hi = rc("white", 2), rc("white", 4), rc("white", 6)
    gl_lo, gl_mid, gl_hi = rc("glass", 1), rc("glass", 3), rc("glass", 5)
    cr_mid, cr_hi = rc("cream", 4), rc("cream", 6)
    yl_hi = rc("yellow", 5)
    co_lo, co_mid, co_hi = rc("concrete", 1), rc("concrete", 4), rc("concrete", 6)

    # Shared projecting concrete rain brow across both bays (x=1..31, y=2..4)
    _fill(im, 1, 2, 31, 3, co_hi)
    _fill(im, 1, 3, 31, 4, co_lo)

    # Twin timber-framed casement openings joined by a narrow center pier (x=2..30, y=4..13)
    _fill(im, 2, 4, 30, 13, st_out)
    _fill(im, 15, 4, 17, 13, wh_mid)   # central painted plaster mullion pier
    _fill(im, 15, 4, 16, 13, wh_hi)

    for bx, lit in ((3, False), (17, True)):
        # Crisp white-painted wooden sash surround
        _fill(im, bx, 4, bx + 12, 12, wh_hi)
        _fill(im, bx + 1, 5, bx + 11, 11, gl_lo)
        # Left & right casement panes
        if lit:
            _fill(im, bx + 1, 5, bx + 5, 8, gl_mid)
            _fill(im, bx + 7, 5, bx + 11, 8, cr_hi)
            _fill(im, bx + 1, 9, bx + 5, 11, cr_mid)
            _fill(im, bx + 7, 9, bx + 11, 11, yl_hi)
        else:
            _fill(im, bx + 1, 5, bx + 5, 11, gl_mid)
            _fill(im, bx + 7, 5, bx + 11, 11, gl_lo)
            _set(im, bx + 2, 6, gl_hi)
            _set(im, bx + 3, 7, gl_hi)
            _fill(im, bx + 8, 9, bx + 11, 11, cr_mid)  # half-curtain
        # Central vertical casement bar + transom bar
        _fill(im, bx + 5, 5, bx + 7, 11, wh_hi)
        _fill(im, bx + 6, 5, bx + 7, 11, wh_lo)
        _fill(im, bx + 1, 8, bx + 11, 9, wh_mid)

    # Shared continuous concrete sill (y=13..15)
    _fill(im, 1, 13, 31, 14, co_hi)
    _fill(im, 1, 14, 31, 15, co_mid)
    _fill(im, 2, 15, 30, 16, st_lo)
    return im


def make_m063_win_veranda_2x1() -> Image.Image:
    """32x16 renovated rural 2F model-house recessed veranda window with pastel-teal balustrade."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_lo = rc("stone", 1), rc("stone", 2)
    wh_mid, wh_hi = rc("white", 4), rc("white", 6)
    tl_out, tl_lo, tl_mid, tl_hi = rc("teal", 1), rc("teal", 2), rc("teal", 4), rc("teal", 5)
    gl_lo, gl_mid, gl_hi = rc("glass", 1), rc("glass", 3), rc("glass", 5)
    yl_hi = rc("yellow", 5)
    fg_lo, fg_mid, fg_hi = rc("foliage", 2), rc("foliage", 4), rc("foliage", 6)
    rt_mid = rc("rooftile", 4)
    co_lo, co_mid, co_hi = rc("concrete", 2), rc("concrete", 4), rc("concrete", 6)

    # Top whitewashed concrete canopy lintel (y=1..3)
    _fill(im, 1, 1, 31, 2, wh_hi)
    _fill(im, 1, 2, 31, 3, co_mid)

    # Recessed sliding veranda glass doors (x=2..30, y=3..11)
    _fill(im, 2, 3, 30, 11, st_out)
    _fill(im, 3, 3, 29, 10, wh_hi)
    _fill(im, 4, 4, 15, 10, gl_mid)
    _fill(im, 17, 4, 28, 10, gl_lo)
    _fill(im, 18, 5, 24, 9, yl_hi)    # warm lamp inside right room
    _set(im, 6, 5, gl_hi)
    _set(im, 7, 6, gl_hi)
    _fill(im, 15, 3, 17, 10, wh_mid)  # center mullion

    # Pastel-teal provincial balustrade & vertical pickets (y=9..14)
    _fill(im, 1, 9, 31, 10, wh_hi)    # crisp white top handrail
    _fill(im, 1, 10, 31, 14, tl_out)
    _fill(im, 2, 10, 30, 13, tl_mid)
    for px in range(4, 29, 3):
        _fill(im, px, 10, px + 1, 13, tl_hi)
        _fill(im, px + 1, 10, px + 2, 13, tl_lo)

    # Small sunlit window-box flowers on left railing corner (x=3..9, y=7..10)
    _fill(im, 3, 9, 9, 11, rt_mid)
    _fill(im, 4, 8, 8, 9, fg_mid)
    _set(im, 4, 7, fg_hi)
    _set(im, 6, 7, fg_hi)
    _set(im, 7, 8, fg_lo)

    # Projecting concrete veranda slab & cast shadow (y=13..15)
    _fill(im, 1, 13, 31, 14, co_hi)
    _fill(im, 1, 14, 31, 15, co_mid)
    _fill(im, 2, 15, 30, 16, co_lo)
    return im


def make_m063_door_harmonica_1x1() -> Image.Image:
    """16x16 harmonica rowhouse unit timber door with corrugated slate rain hood & stone step (flush bottom)."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    sl_out, sl_mid, sl_hi = rc("kawara", 1), rc("kawara", 3), rc("kawara", 5)
    tl_out, tl_lo, tl_mid, tl_hi = rc("teal", 1), rc("teal", 2), rc("teal", 3), rc("teal", 4)
    dw_out, wd_mid = rc("darkwood", 1), rc("wood", 4)
    gl_mid, gl_hi = rc("glass", 3), rc("glass", 5)
    st_out, st_mid, st_hi = rc("stone", 1), rc("stone", 4), rc("stone", 6)
    yl_hi = rc("yellow", 5)

    # Sloped corrugated slate mini-hood over entrance (y=0..3, x=1..15)
    _fill(im, 1, 0, 15, 3, sl_out)
    _fill(im, 2, 0, 14, 1, sl_hi)
    _fill(im, 2, 1, 14, 2, sl_mid)
    for rx in (3, 6, 9, 12):
        _set(im, rx, 1, sl_hi)

    # Outer timber doorframe (x=2..14, y=3..14)
    _fill(im, 2, 3, 14, 14, dw_out)
    _fill(im, 3, 4, 13, 14, tl_out)

    # Painted teal-green rural wooden door leaf (x=4..12, y=4..14)
    _fill(im, 4, 4, 12, 14, tl_mid)
    _fill(im, 4, 4, 6, 14, tl_hi)
    _fill(im, 10, 4, 12, 14, tl_lo)
    # Upper glazed transom pane with subtle glass sheen
    _fill(im, 5, 5, 11, 8, gl_mid)
    _set(im, 6, 6, gl_hi)
    _set(im, 9, 6, gl_hi)
    # Lower recessed wood panel & brass knob
    _fill(im, 5, 9, 11, 13, tl_lo)
    _fill(im, 6, 10, 10, 12, wd_mid)
    _set(im, 11, 9, yl_hi)

    # Flush stone threshold step touching bottom edge (y=14..16)
    _fill(im, 1, 14, 15, 15, st_hi)
    _fill(im, 1, 15, 15, 16, st_out)
    _fill(im, 2, 15, 14, 16, st_mid)
    return im


def make_m063_prop_woodstack_niche_1x1() -> Image.Image:
    """16x16 provincial winter firewood & coal-briquette lean-to rack flush on ground-floor plinth."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    sl_out, sl_mid, sl_hi = rc("kawara", 1), rc("kawara", 3), rc("kawara", 5)
    dw_out, wd_lo, wd_mid, wd_hi = rc("darkwood", 1), rc("wood", 2), rc("wood", 4), rc("wood", 6)
    cd_mid, cd_hi = rc("cedar", 4), rc("cedar", 6)
    st_out, st_mid, st_hi = rc("stone", 1), rc("stone", 4), rc("stone", 6)

    # Small sloped slate rain shelter roof over the firewood rack (y=4..7, x=1..15)
    _fill(im, 1, 4, 15, 7, sl_out)
    _fill(im, 2, 4, 14, 5, sl_hi)
    _fill(im, 2, 5, 14, 6, sl_mid)

    # Timber side posts & dark interior recess (y=7..14, x=2..14)
    _fill(im, 2, 7, 14, 14, dw_out)
    _fill(im, 2, 7, 3, 14, wd_mid)
    _fill(im, 13, 7, 14, 14, wd_lo)

    # Neatly stacked split firewood logs (2 rows of cut log ends, y=8..14)
    for ly in (8, 11):
        for lx in (4, 7, 10):
            _fill(im, lx, ly, lx + 2, ly + 2, cd_mid)
            _set(im, lx, ly, cd_hi)
            _set(im, lx + 1, ly + 1, wd_hi)
        _set(im, 3, ly + 1, wd_mid)
        _set(im, 12, ly, wd_mid)

    # Dressed stone ground-floor base pad flush at y=14..16
    _fill(im, 1, 14, 15, 15, st_hi)
    _fill(im, 1, 15, 15, 16, st_out)
    _fill(im, 2, 15, 14, 16, st_mid)
    return im


def build_bespoke_parts() -> None:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    builders = {
        "m063_prop_coal_chimney_1x1": make_m063_prop_coal_chimney_1x1,
        "m063_win_rural_timber_1x1": make_m063_win_rural_timber_1x1,
        "m063_win_harmonica_twin_2x1": make_m063_win_harmonica_twin_2x1,
        "m063_win_veranda_2x1": make_m063_win_veranda_2x1,
        "m063_door_harmonica_1x1": make_m063_door_harmonica_1x1,
        "m063_prop_woodstack_niche_1x1": make_m063_prop_woodstack_niche_1x1,
    }
    for pid, fn in builders.items():
        im = fn()
        _check_single_8conn(im, pid)
        save_modern_part(im, PARTS_DIR / f"{pid}.png", check_dark0=True)


# ---------------------------------------------------------------------------
# Stamp Macro Helpers
# ---------------------------------------------------------------------------

def sloped_roof(x: int, y: int, w: int, rows: int = 2, prefix: str = "kp_roof_slate") -> list[dict[str, Any]]:
    """Emit >=2 rows of 3/4 sloped roof (ridge + 0..N slopes + eave)."""
    assert rows >= 2, "Roof must have >= 2 rows"
    out: list[dict[str, Any]] = [
        {
            "macro": "wall_span", "x": x, "y": y, "w": w,
            "left": f"{prefix}_ridge_l", "mids": [f"{prefix}_ridge_m"], "right": f"{prefix}_ridge_r",
        },
    ]
    for r in range(1, rows - 1):
        out.append({
            "macro": "wall_span", "x": x, "y": y + r, "w": w,
            "left": f"{prefix}_slope_l", "mids": [f"{prefix}_slope_mA", f"{prefix}_slope_mB"], "right": f"{prefix}_slope_r",
        })
    out.append({
        "macro": "wall_span", "x": x, "y": y + rows - 1, "w": w,
        "left": f"{prefix}_eave_l", "mids": [f"{prefix}_eave_m"], "right": f"{prefix}_eave_r",
    })
    return out


def flat_deck(x: int, y: int, w: int, h: int, prefix: str = "kp_deck_conc") -> dict[str, Any]:
    """Emit >=2-row 9-slice parapet roof deck."""
    assert h >= 2 and w >= 2, "Deck must be >= 2x2"
    return {
        "macro": "deck_9slice", "x": x, "y": y, "w": w, "h": h,
        "nw": f"{prefix}_nw", "n": f"{prefix}_n", "ne": f"{prefix}_ne",
        "w_edge": f"{prefix}_w", "center": [f"{prefix}_cA", f"{prefix}_cB"], "e_edge": f"{prefix}_e",
        "sw": f"{prefix}_sw", "s": f"{prefix}_s", "se": f"{prefix}_se",
    }


def wall_block(x: int, y0: int, y1: int, w: int, prefix: str = "kp_wall_rural", *, has_gf: bool = True) -> list[dict[str, Any]]:
    """Emit opaque wall rows from y0..y1 inclusive (with ground-floor plinth on y1 if has_gf)."""
    out: list[dict[str, Any]] = []
    for gy in range(y0, y1 + 1):
        if has_gf and gy == y1:
            out.append({
                "macro": "wall_span", "x": x, "y": gy, "w": w,
                "left": f"{prefix}_gf_l", "mids": [f"{prefix}_gf_m"], "right": f"{prefix}_gf_r",
            })
        else:
            out.append({
                "macro": "wall_span", "x": x, "y": gy, "w": w,
                "left": f"{prefix}_l", "mids": [f"{prefix}_mA", f"{prefix}_mB"], "right": f"{prefix}_r",
            })
    return out


def st(part: str, x: int, y: int) -> dict[str, Any]:
    return {"part": part, "x": x, "y": y}


# ---------------------------------------------------------------------------
# 20 Distinct North Korean Provincial Harmonica Houses & Rural Tiled Homes
# ---------------------------------------------------------------------------

def build_20_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Classic 4-unit whitewashed harmonica rowhouse with slate roof (12x5)
    buildings.append({
        "id": "m063_harmonica_4unit_slate",
        "nameKo": "백회 슬레이트 4세대 하모니카집",
        "nameEn": "Classic 4-Unit Whitewashed Harmonica Rowhouse",
        "category": "residential",
        "style": "kp-harmonica",
        "interior": "house",
        "width": 12,
        "height": 5,
        "doorEvents": [
            {"x": 1, "y": 4, "w": 1, "h": 1},
            {"x": 4, "y": 4, "w": 1, "h": 1},
            {"x": 7, "y": 4, "w": 1, "h": 1},
            {"x": 10, "y": 4, "w": 1, "h": 1},
        ],
        "tags": ["harmonica-house", "hamonika-jip", "rowhouse", "slate-roof", "whitewash", "하모니카집", "연립주택", "슬레이트지붕", "백회벽"],
        "stamps": [
            *sloped_roof(0, 0, 12, rows=2, prefix="kp_roof_slate"),
            *wall_block(0, 2, 4, 12, "kp_wall_rural"),
            # 4 coal chimneys grounded squarely on solid roof eave row 1
            st("m063_prop_coal_chimney_1x1", 2, 1),
            st("m063_prop_coal_chimney_1x1", 5, 1),
            st("m063_prop_coal_chimney_1x1", 8, 1),
            st("m063_prop_coal_chimney_1x1", 10, 1),
            # Repeating 4-unit harmonica window rhythm on row 2
            st("m063_win_harmonica_twin_2x1", 1, 2),
            st("m063_win_harmonica_twin_2x1", 4, 2),
            st("m063_win_harmonica_twin_2x1", 7, 2),
            st("m063_win_harmonica_twin_2x1", 9, 2),
            # Ground-row doors + individual unit timber windows & firewood racks
            st("m063_door_harmonica_1x1", 1, 4),
            st("m063_win_rural_timber_1x1", 2, 4),
            st("m063_door_harmonica_1x1", 4, 4),
            st("kp_win_casement_lit", 5, 4),
            st("m063_door_harmonica_1x1", 7, 4),
            st("m063_win_rural_timber_1x1", 8, 4),
            st("m063_door_harmonica_1x1", 10, 4),
            st("m063_prop_woodstack_niche_1x1", 3, 4),
            st("m063_prop_woodstack_niche_1x1", 6, 4),
        ],
    })

    # 2. Single-story giwa-roof provincial home (6x5)
    buildings.append({
        "id": "m063_giwa_provincial_home",
        "nameKo": "지방 단층 기와 민가",
        "nameEn": "Single-Story Giwa-Roof Provincial Home",
        "category": "residential",
        "style": "kp-rural-giwa",
        "interior": "house",
        "width": 6,
        "height": 5,
        "doorEvents": [{"x": 2, "y": 4, "w": 1, "h": 1}],
        "tags": ["giwa", "tiled-roof", "rural-home", "provincial", "기와민가", "단층주택", "농촌가옥"],
        "stamps": [
            *sloped_roof(0, 0, 6, rows=3, prefix="kp_roof_giwa"),
            *wall_block(0, 3, 4, 6, "kp_wall_rural"),
            st("kp_prop_chimney", 4, 1),
            st("m063_win_rural_timber_1x1", 1, 3),
            st("kp_win_casement_lit", 3, 3),
            st("m063_win_rural_timber_1x1", 4, 3),
            st("kp_door_rural_1x1", 2, 4),
            st("m063_prop_woodstack_niche_1x1", 4, 4),
        ],
    })

    # 3. 2F whitewashed county townhouse (7x7)
    buildings.append({
        "id": "m063_county_2f_townhouse",
        "nameKo": "군청소재지 2층 백회 살림집",
        "nameEn": "2F Whitewashed County Townhouse",
        "category": "residential",
        "style": "kp-county-town",
        "interior": "house",
        "width": 7,
        "height": 7,
        "doorEvents": [{"x": 2, "y": 6, "w": 2, "h": 1}],
        "tags": ["county", "townhouse", "2f", "whitewash", "살림집", "군소재지", "2층민가"],
        "stamps": [
            *sloped_roof(0, 0, 7, rows=2, prefix="kp_roof_slate"),
            *wall_block(0, 2, 5, 7, "kp_wall_rural", has_gf=False),
            *wall_block(0, 6, 6, 7, "kp_wall_cream", has_gf=True),
            st("kp_prop_solar_2x1", 1, 1),
            st("kp_prop_antenna", 5, 1),
            st("m063_win_harmonica_twin_2x1", 1, 2),
            st("m063_win_harmonica_twin_2x1", 4, 2),
            st("kp_win_casement_lit", 1, 4),
            st("m063_win_rural_timber_1x1", 3, 4),
            st("kp_win_casement", 5, 4),
            st("kp_awning_teal_2x1", 2, 5),
            st("m063_prop_woodstack_niche_1x1", 1, 6),
            st("kp_door_apt_2x1", 2, 6),
            st("m063_prop_woodstack_niche_1x1", 5, 6),
        ],
    })

    # 4. Hillside stepped rural harmonica block (11x7)
    buildings.append({
        "id": "m063_hillside_stepped_harmonica",
        "nameKo": "비탈길 계단식 농촌 하모니카동",
        "nameEn": "Hillside Stepped Rural Harmonica Block",
        "category": "residential",
        "style": "kp-harmonica",
        "interior": "house",
        "width": 11,
        "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 1, "h": 1},
            {"x": 4, "y": 6, "w": 1, "h": 1},
            {"x": 8, "y": 6, "w": 1, "h": 1},
        ],
        "tags": ["hillside", "stepped", "harmonica", "slope-village", "비탈마을", "계단식주택", "하모니카동"],
        "stamps": [
            # Lower east terraced wing (cols 5..10, rows 2..6) stamped first
            *sloped_roof(5, 2, 6, rows=2, prefix="kp_roof_slate"),
            *wall_block(5, 4, 6, 6, "kp_wall_rural"),
            # Upper west hillside block (cols 0..5, rows 0..6) stepped higher
            *sloped_roof(0, 0, 6, rows=2, prefix="kp_roof_slate"),
            *wall_block(0, 2, 6, 6, "kp_wall_rural"),
            st("m063_prop_coal_chimney_1x1", 2, 1),
            st("m063_prop_coal_chimney_1x1", 8, 3),
            # Upper tier windows
            st("m063_win_harmonica_twin_2x1", 1, 2),
            st("kp_win_casement_lit", 4, 2),
            st("m063_win_rural_timber_1x1", 1, 4),
            st("m063_win_harmonica_twin_2x1", 3, 4),
            # Lower east tier windows
            st("m063_win_harmonica_twin_2x1", 6, 4),
            st("kp_win_casement", 9, 4),
            # Ground-row entrances + winter woodstacks
            st("m063_door_harmonica_1x1", 1, 6),
            st("m063_win_rural_timber_1x1", 2, 6),
            st("m063_door_harmonica_1x1", 4, 6),
            st("m063_prop_woodstack_niche_1x1", 6, 6),
            st("m063_door_harmonica_1x1", 8, 6),
            st("kp_win_casement_lit", 9, 6),
        ],
    })

    # 5. Coal-chimney winter cottage (5x5)
    buildings.append({
        "id": "m063_coal_chimney_winter_cottage",
        "nameKo": "연탄 굴뚝 겨울 민가",
        "nameEn": "Coal-Chimney Winter Cottage",
        "category": "residential",
        "style": "kp-rural-giwa",
        "interior": "house",
        "width": 5,
        "height": 5,
        "doorEvents": [{"x": 2, "y": 4, "w": 1, "h": 1}],
        "tags": ["winter", "coal-chimney", "cottage", "rural", "연탄굴뚝", "겨울민가", "시골집"],
        "stamps": [
            *sloped_roof(0, 0, 5, rows=2, prefix="kp_roof_giwa"),
            *wall_block(0, 2, 4, 5, "kp_wall_cream"),
            st("m063_prop_coal_chimney_1x1", 1, 1),
            st("kp_prop_chimney", 3, 1),
            st("m063_win_rural_timber_1x1", 1, 2),
            st("kp_win_casement_lit", 3, 2),
            st("m063_prop_woodstack_niche_1x1", 1, 4),
            st("m063_door_harmonica_1x1", 2, 4),
            st("m063_prop_woodstack_niche_1x1", 3, 4),
        ],
    })

    # 6. Fishing-village slate-roof house (7x5)
    buildings.append({
        "id": "m063_fishing_village_slate_house",
        "nameKo": "어촌 슬레이트 지붕 살림집",
        "nameEn": "Fishing-Village Slate-Roof House",
        "category": "residential",
        "style": "kp-coastal-rural",
        "interior": "house",
        "width": 7,
        "height": 5,
        "doorEvents": [
            {"x": 1, "y": 4, "w": 1, "h": 1},
            {"x": 5, "y": 4, "w": 1, "h": 1},
        ],
        "tags": ["fishing-village", "coastal", "slate-roof", "shed", "어촌민가", "해안가옥", "슬레이트집"],
        "stamps": [
            # Attached east gear-shed wing (cols 4..6, rows 1..4) stamped first
            *sloped_roof(4, 1, 3, rows=2, prefix="kp_roof_slate"),
            *wall_block(4, 3, 4, 3, "kp_wall_panel"),
            # Main coastal living quarters (cols 0..4, rows 0..4)
            *sloped_roof(0, 0, 5, rows=2, prefix="kp_roof_slate"),
            *wall_block(0, 2, 4, 5, "kp_wall_rural"),
            st("kp_prop_tank", 1, 1),
            st("m063_prop_coal_chimney_1x1", 3, 1),
            st("m063_win_harmonica_twin_2x1", 2, 2),
            st("kp_door_rural_1x1", 1, 4),
            st("kp_win_casement_lit", 3, 4),
            st("m063_door_harmonica_1x1", 5, 4),
        ],
    })

    # 7. Green-roof model-village 2F house (8x7)
    buildings.append({
        "id": "m063_green_roof_model_2f",
        "nameKo": "청기와 문화마을 2층 살림집",
        "nameEn": "Green-Roof Model-Village 2F House",
        "category": "residential",
        "style": "kp-model-village",
        "interior": "house",
        "width": 8,
        "height": 7,
        "doorEvents": [{"x": 3, "y": 6, "w": 2, "h": 1}],
        "tags": ["model-village", "green-roof", "2f", "rural-modern", "문화주택", "청기와", "모범농촌"],
        "stamps": [
            *sloped_roof(0, 0, 8, rows=3, prefix="kp_roof_green"),
            *wall_block(0, 3, 6, 8, "kp_wall_rural"),
            st("kp_prop_solar_2x1", 2, 1),
            st("kp_prop_chimney", 6, 1),
            # 2F central veranda & flanking casements
            st("kp_win_casement_lit", 1, 3),
            st("m063_win_veranda_2x1", 3, 3),
            st("kp_win_casement", 6, 3),
            # 1F windows, entrance awning & grounded plinth
            st("m063_win_rural_timber_1x1", 1, 5),
            st("kp_awning_teal_2x1", 3, 5),
            st("m063_win_rural_timber_1x1", 6, 5),
            st("m063_prop_woodstack_niche_1x1", 1, 6),
            st("kp_door_apt_2x1", 3, 6),
            st("m063_prop_woodstack_niche_1x1", 6, 6),
        ],
    })

    # 8. Twin-family cream rural duplex (9x6)
    buildings.append({
        "id": "m063_cream_rural_duplex",
        "nameKo": "미색 2세대 농촌 쌍둥이 주택",
        "nameEn": "Twin-Family Cream Rural Duplex",
        "category": "residential",
        "style": "kp-rural-duplex",
        "interior": "house",
        "width": 9,
        "height": 6,
        "doorEvents": [
            {"x": 2, "y": 5, "w": 1, "h": 1},
            {"x": 6, "y": 5, "w": 1, "h": 1},
        ],
        "tags": ["duplex", "twin-family", "cream-wall", "rural", "2세대주택", "농촌연립", "미색민가"],
        "stamps": [
            *sloped_roof(0, 0, 9, rows=2, prefix="kp_roof_giwa"),
            *wall_block(0, 2, 5, 9, "kp_wall_cream"),
            st("m063_prop_coal_chimney_1x1", 1, 1),
            st("kp_prop_solar_2x1", 3, 1),
            st("m063_prop_coal_chimney_1x1", 7, 1),
            # Symmetrical twin-family windows
            st("m063_win_harmonica_twin_2x1", 1, 2),
            st("kp_win_casement", 4, 2),
            st("m063_win_harmonica_twin_2x1", 6, 2),
            st("kp_win_casement_lit", 1, 4),
            st("kp_win_casement_lit", 7, 4),
            # Ground-row mirrored entries & woodstacks
            st("m063_prop_woodstack_niche_1x1", 1, 5),
            st("m063_door_harmonica_1x1", 2, 5),
            st("m063_win_rural_timber_1x1", 4, 5),
            st("m063_door_harmonica_1x1", 6, 5),
            st("m063_prop_woodstack_niche_1x1", 7, 5),
        ],
    })

    # 9. Stone-plinth mountain village house (7x6)
    buildings.append({
        "id": "m063_mountain_stone_plinth_house",
        "nameKo": "산간 석축 기단 기와집",
        "nameEn": "Stone-Plinth Mountain Village House",
        "category": "residential",
        "style": "kp-mountain-rural",
        "interior": "house",
        "width": 7,
        "height": 6,
        "doorEvents": [{"x": 3, "y": 5, "w": 1, "h": 1}],
        "tags": ["mountain-village", "stone-plinth", "giwa", "highland", "산간민가", "석축기단", "산골집"],
        "stamps": [
            *sloped_roof(0, 0, 7, rows=3, prefix="kp_roof_giwa"),
            *wall_block(0, 3, 4, 7, "kp_wall_rural", has_gf=False),
            *wall_block(0, 5, 5, 7, "gl_wall_sandstone", has_gf=True),
            st("kp_prop_chimney", 1, 1),
            st("m063_prop_coal_chimney_1x1", 5, 1),
            st("m063_win_rural_timber_1x1", 1, 3),
            st("m063_win_harmonica_twin_2x1", 2, 3),
            st("kp_win_casement_lit", 5, 3),
            st("m063_prop_woodstack_niche_1x1", 1, 5),
            st("kp_door_rural_1x1", 3, 5),
            st("m063_prop_woodstack_niche_1x1", 5, 5),
        ],
    })

    # 10. Solar-panel rural farmhouse (8x6)
    buildings.append({
        "id": "m063_solar_rural_farmhouse",
        "nameKo": "태양광 패널 농촌 살림집",
        "nameEn": "Solar-Panel Rural Farmhouse",
        "category": "residential",
        "style": "kp-rural-modern",
        "interior": "house",
        "width": 8,
        "height": 6,
        "doorEvents": [{"x": 3, "y": 5, "w": 1, "h": 1}],
        "tags": ["solar-panel", "farmhouse", "rural", "slate-roof", "태양광주택", "농가", "지방살림집"],
        "stamps": [
            *sloped_roof(0, 0, 8, rows=3, prefix="kp_roof_slate"),
            *wall_block(0, 3, 5, 8, "kp_wall_rural"),
            # Twin rooftop solar panels + antenna grounded on solid roof slope row 1
            st("kp_prop_solar_2x1", 1, 1),
            st("kp_prop_solar_2x1", 4, 1),
            st("kp_prop_antenna", 6, 1),
            st("m063_win_harmonica_twin_2x1", 1, 3),
            st("kp_win_casement_lit", 4, 3),
            st("m063_win_rural_timber_1x1", 6, 3),
            st("m063_win_harmonica_twin_2x1", 1, 5),
            st("kp_door_rural_1x1", 3, 5),
            st("m063_win_rural_timber_1x1", 5, 5),
            st("m063_prop_woodstack_niche_1x1", 6, 5),
        ],
    })

    # 11. Corner village courtyard home (8x7)
    buildings.append({
        "id": "m063_corner_courtyard_home",
        "nameKo": "마을 모퉁이 안마당 기와집",
        "nameEn": "Corner Village Courtyard Home",
        "category": "residential",
        "style": "kp-rural-giwa",
        "interior": "house",
        "width": 8,
        "height": 7,
        "doorEvents": [
            {"x": 2, "y": 6, "w": 1, "h": 1},
            {"x": 5, "y": 6, "w": 1, "h": 1},
        ],
        "tags": ["courtyard", "corner-house", "giwa", "village", "모퉁이집", "마당주택", "지방기와집"],
        "stamps": [
            # Lower east courtyard annex (cols 4..7, rows 2..6) stamped first
            *sloped_roof(4, 2, 4, rows=2, prefix="kp_roof_giwa"),
            *wall_block(4, 4, 6, 4, "kp_wall_cream"),
            # Main taller west hall (cols 0..4, rows 0..6)
            *sloped_roof(0, 0, 5, rows=2, prefix="kp_roof_giwa"),
            *wall_block(0, 2, 6, 5, "kp_wall_rural"),
            st("m063_prop_coal_chimney_1x1", 2, 1),
            st("kp_prop_tank", 6, 3),
            # Main wing openings
            st("m063_win_rural_timber_1x1", 1, 2),
            st("kp_win_casement_lit", 3, 2),
            st("m063_win_harmonica_twin_2x1", 1, 4),
            st("kp_door_rural_1x1", 2, 6),
            st("m063_win_rural_timber_1x1", 1, 6),
            # Courtyard wing openings
            st("m063_win_rural_timber_1x1", 5, 4),
            st("kp_win_casement", 6, 4),
            st("m063_door_harmonica_1x1", 5, 6),
            st("m063_prop_woodstack_niche_1x1", 6, 6),
        ],
    })

    # 12. Terraced 3-unit low-rise rowhouse (10x6)
    buildings.append({
        "id": "m063_terraced_3unit_rowhouse",
        "nameKo": "평지붕 3세대 저층 연립주택",
        "nameEn": "Terraced 3-Unit Low-Rise Rowhouse",
        "category": "residential",
        "style": "kp-county-terrace",
        "interior": "apartment",
        "width": 10,
        "height": 6,
        "doorEvents": [
            {"x": 2, "y": 5, "w": 1, "h": 1},
            {"x": 5, "y": 5, "w": 1, "h": 1},
            {"x": 8, "y": 5, "w": 1, "h": 1},
        ],
        "tags": ["terraced", "3-unit", "rowhouse", "low-rise", "flat-roof", "저층연립", "3세대주택", "지방아파트"],
        "stamps": [
            flat_deck(0, 0, 10, 2, "kp_deck_conc"),
            *wall_block(0, 2, 5, 10, "kp_wall_panel"),
            # Rooftop solar, dual flues & TV antenna grounded on solid 2-row concrete deck
            st("kp_prop_solar_2x1", 1, 0),
            st("kp_prop_chimney", 4, 0),
            st("kp_prop_chimney", 7, 0),
            st("kp_prop_antenna", 8, 0),
            # 3 repeating terrace bays
            st("m063_win_harmonica_twin_2x1", 1, 2),
            st("m063_win_harmonica_twin_2x1", 4, 2),
            st("m063_win_harmonica_twin_2x1", 7, 2),
            st("m063_win_rural_timber_1x1", 1, 5),
            st("m063_door_harmonica_1x1", 2, 5),
            st("m063_win_rural_timber_1x1", 4, 5),
            st("m063_door_harmonica_1x1", 5, 5),
            st("m063_win_rural_timber_1x1", 7, 5),
            st("m063_door_harmonica_1x1", 8, 5),
        ],
    })

    # 13. Pastel-mint provincial modern cottage (6x6)
    buildings.append({
        "id": "m063_pastel_mint_cottage",
        "nameKo": "연두 파스텔 지방 문화주택",
        "nameEn": "Pastel-Mint Provincial Modern Cottage",
        "category": "residential",
        "style": "kp-model-village",
        "interior": "house",
        "width": 6,
        "height": 6,
        "doorEvents": [{"x": 2, "y": 5, "w": 2, "h": 1}],
        "tags": ["pastel-mint", "cottage", "modern-rural", "green-roof", "파스텔민가", "연두색주택", "문화주택"],
        "stamps": [
            *sloped_roof(0, 0, 6, rows=2, prefix="kp_roof_green"),
            *wall_block(0, 2, 5, 6, "kp_wall_mint"),
            st("kp_prop_solar_2x1", 2, 1),
            st("m063_win_veranda_2x1", 2, 2),
            st("kp_win_casement_lit", 1, 4),
            st("kp_win_casement", 4, 4),
            st("kp_door_apt_2x1", 2, 5),
            st("m063_prop_woodstack_niche_1x1", 4, 5),
        ],
    })

    # 14. Brick-chimney valley home (7x6)
    buildings.append({
        "id": "m063_brick_chimney_valley_home",
        "nameKo": "붉은 굴뚝 산골 골짜기 민가",
        "nameEn": "Brick-Chimney Valley Home",
        "category": "residential",
        "style": "kp-valley-rural",
        "interior": "house",
        "width": 7,
        "height": 6,
        "doorEvents": [{"x": 3, "y": 5, "w": 1, "h": 1}],
        "tags": ["brick-chimney", "valley", "terracotta-roof", "farmhouse", "골짜기민가", "벽돌굴뚝", "농촌주택"],
        "stamps": [
            *sloped_roof(0, 0, 7, rows=3, prefix="gl_roof_terra"),
            *wall_block(0, 3, 5, 7, "kp_wall_cream"),
            st("kp_prop_chimney", 1, 1),
            st("m063_prop_coal_chimney_1x1", 3, 1),
            st("kp_prop_chimney", 5, 1),
            st("m063_win_rural_timber_1x1", 1, 3),
            st("kp_win_casement_lit", 3, 3),
            st("m063_win_rural_timber_1x1", 5, 3),
            st("m063_win_harmonica_twin_2x1", 1, 5),
            st("kp_door_rural_1x1", 3, 5),
            st("m063_prop_woodstack_niche_1x1", 5, 5),
        ],
    })

    # 15. Small township multi-family flat (9x8)
    buildings.append({
        "id": "m063_township_multifamily_flat",
        "nameKo": "읍내 3층 다세대 살림집",
        "nameEn": "Small Township Multi-Family Flat",
        "category": "residential",
        "style": "kp-township-flat",
        "interior": "apartment",
        "width": 9,
        "height": 8,
        "doorEvents": [{"x": 3, "y": 7, "w": 2, "h": 1}],
        "tags": ["township", "multi-family", "flat", "coral-pastel", "3f", "읍내아파트", "다세대주택", "저층살림집"],
        "stamps": [
            flat_deck(0, 0, 9, 2, "kp_deck_teal"),
            *wall_block(0, 2, 7, 9, "kp_wall_coral"),
            # Rooftop stairhead penthouse, tank & solar grounded on solid 2-row deck
            st("kp_prop_penthouse_2x2", 3, 0),
            st("kp_prop_tank", 1, 0),
            st("kp_prop_solar_2x1", 6, 0),
            # 3F balconies & casements
            st("kp_win_balc_sym", 1, 2),
            st("kp_win_casement", 2, 2),
            st("kp_win_casement_lit", 6, 2),
            st("kp_win_balc_sym", 7, 2),
            # 2F central veranda & flanking balconies
            st("kp_win_balc_sym", 1, 4),
            st("m063_win_veranda_2x1", 3, 4),
            st("kp_win_balc_sym", 7, 4),
            # 1F decorative ceramic tile frieze over entry + ground-row windows
            st("kp_prop_mosaic_2x1", 3, 6),
            st("kp_win_casement_lit", 1, 7),
            st("kp_door_apt_2x1", 3, 7),
            st("kp_win_casement", 6, 7),
            st("kp_win_casement_lit", 7, 7),
        ],
    })

    # 16. L-plan rural family house (9x7)
    buildings.append({
        "id": "m063_lplan_rural_family_house",
        "nameKo": "ㄱ자형 농촌 대가족 기와집",
        "nameEn": "L-Plan Rural Family House",
        "category": "residential",
        "style": "kp-rural-giwa",
        "interior": "house",
        "width": 9,
        "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 1, "h": 1},
            {"x": 6, "y": 6, "w": 1, "h": 1},
        ],
        "tags": ["l-plan", "giwa", "family-house", "rural", "ㄱ자집", "농촌한옥풍", "기와살림집"],
        "stamps": [
            # Main taller east hall (cols 3..8, rows 0..6) stamped first
            *sloped_roof(3, 0, 6, rows=3, prefix="kp_roof_giwa"),
            *wall_block(3, 3, 6, 6, "kp_wall_rural"),
            # Projecting west L-wing (cols 0..4, rows 2..6) stepped forward
            *sloped_roof(0, 2, 5, rows=2, prefix="kp_roof_giwa"),
            *wall_block(0, 4, 6, 5, "kp_wall_rural"),
            st("m063_prop_coal_chimney_1x1", 7, 1),
            st("kp_prop_chimney", 1, 3),
            # East main hall windows & door
            st("m063_win_harmonica_twin_2x1", 5, 3),
            st("kp_win_casement_lit", 7, 4),
            st("kp_door_rural_1x1", 6, 6),
            st("m063_prop_woodstack_niche_1x1", 7, 6),
            # West projecting wing windows & door
            st("m063_win_rural_timber_1x1", 1, 4),
            st("kp_win_casement", 2, 4),
            st("m063_door_harmonica_1x1", 1, 6),
            st("m063_win_rural_timber_1x1", 2, 6),
            st("m063_prop_woodstack_niche_1x1", 3, 6),
        ],
    })

    # 17. Riverside county cottage (6x6)
    buildings.append({
        "id": "m063_riverside_county_cottage",
        "nameKo": "강변 군내 석기단 민가",
        "nameEn": "Riverside County Cottage",
        "category": "residential",
        "style": "kp-county-town",
        "interior": "house",
        "width": 6,
        "height": 6,
        "doorEvents": [{"x": 2, "y": 5, "w": 1, "h": 1}],
        "tags": ["riverside", "cottage", "county", "slate-roof", "강변민가", "군내주택", "석기단집"],
        "stamps": [
            *sloped_roof(0, 0, 6, rows=3, prefix="kp_roof_slate"),
            *wall_block(0, 3, 4, 6, "kp_wall_cream", has_gf=False),
            *wall_block(0, 5, 5, 6, "kp_wall_panel", has_gf=True),
            st("kp_prop_antenna", 1, 1),
            st("m063_prop_coal_chimney_1x1", 4, 1),
            st("m063_win_veranda_2x1", 2, 3),
            st("kp_win_casement_lit", 1, 4),
            st("kp_win_casement", 4, 4),
            st("m063_prop_woodstack_niche_1x1", 1, 5),
            st("m063_door_harmonica_1x1", 2, 5),
            st("m063_win_rural_timber_1x1", 4, 5),
        ],
    })

    # 18. Renovated rural model townhouse (10x7)
    buildings.append({
        "id": "m063_renovated_model_townhouse",
        "nameKo": "개건 현대화 농촌 연립 문화주택",
        "nameEn": "Renovated Rural Model Townhouse",
        "category": "residential",
        "style": "kp-model-village",
        "interior": "house",
        "width": 10,
        "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 1, "h": 1},
            {"x": 4, "y": 6, "w": 2, "h": 1},
            {"x": 8, "y": 6, "w": 1, "h": 1},
        ],
        "tags": ["renovated", "model-townhouse", "green-roof", "mint-wall", "문화주택", "개건주택", "농촌연립"],
        "stamps": [
            # Left & right lower mint-pastel wings (rows 1..6) stamped first
            *sloped_roof(0, 1, 4, rows=2, prefix="kp_roof_green"),
            *wall_block(0, 3, 6, 4, "kp_wall_mint"),
            *sloped_roof(6, 1, 4, rows=2, prefix="kp_roof_green"),
            *wall_block(6, 3, 6, 4, "kp_wall_mint"),
            # Elevated central whitewashed gable bay (cols 3..6, rows 0..6)
            *sloped_roof(3, 0, 4, rows=2, prefix="kp_roof_green"),
            *wall_block(3, 2, 6, 4, "kp_wall_rural"),
            st("m063_prop_coal_chimney_1x1", 4, 1),
            st("kp_prop_solar_2x1", 1, 2),
            st("kp_prop_solar_2x1", 7, 2),
            # Central bay veranda + ceramic frieze + main entry
            st("m063_win_veranda_2x1", 4, 3),
            st("kp_prop_mosaic_2x1", 4, 5),
            st("kp_door_apt_2x1", 4, 6),
            # Flanking wing openings (clean 2F twin windows + 1F unit entries & woodstacks)
            st("m063_win_harmonica_twin_2x1", 1, 3),
            st("m063_win_harmonica_twin_2x1", 7, 3),
            st("m063_door_harmonica_1x1", 1, 6),
            st("m063_prop_woodstack_niche_1x1", 2, 6),
            st("m063_prop_woodstack_niche_1x1", 7, 6),
            st("m063_door_harmonica_1x1", 8, 6),
        ],
    })

    # 19. Long 5-bay harmonica terrace (12x6)
    buildings.append({
        "id": "m063_harmonica_5bay_terrace",
        "nameKo": "장방형 5칸 하모니카 연립동",
        "nameEn": "Long 5-Bay Harmonica Terrace",
        "category": "residential",
        "style": "kp-harmonica",
        "interior": "house",
        "width": 12,
        "height": 6,
        "doorEvents": [
            {"x": 1, "y": 5, "w": 1, "h": 1},
            {"x": 3, "y": 5, "w": 1, "h": 1},
            {"x": 5, "y": 5, "w": 1, "h": 1},
            {"x": 7, "y": 5, "w": 1, "h": 1},
            {"x": 9, "y": 5, "w": 1, "h": 1},
        ],
        "tags": ["harmonica-house", "5-bay", "terrace", "rowhouse", "long-block", "5세대하모니카", "장방형연립", "슬레이트연립"],
        "stamps": [
            *sloped_roof(0, 0, 12, rows=2, prefix="kp_roof_slate"),
            *wall_block(0, 2, 5, 12, "kp_wall_rural"),
            # Rhythm of coal chimneys + shared solar panel grounded on solid roof row 1
            st("m063_prop_coal_chimney_1x1", 1, 1),
            st("m063_prop_coal_chimney_1x1", 4, 1),
            st("kp_prop_solar_2x1", 5, 1),
            st("m063_prop_coal_chimney_1x1", 8, 1),
            st("m063_prop_coal_chimney_1x1", 10, 1),
            # 5 continuous upper harmonica twin-window bays on row 2
            st("m063_win_harmonica_twin_2x1", 1, 2),
            st("m063_win_harmonica_twin_2x1", 3, 2),
            st("m063_win_harmonica_twin_2x1", 5, 2),
            st("m063_win_harmonica_twin_2x1", 7, 2),
            st("m063_win_harmonica_twin_2x1", 9, 2),
            # 5 distinct harmonica unit doors alternating with ground-floor casements on row 5
            st("m063_door_harmonica_1x1", 1, 5),
            st("m063_win_rural_timber_1x1", 2, 5),
            st("m063_door_harmonica_1x1", 3, 5),
            st("kp_win_casement_lit", 4, 5),
            st("m063_door_harmonica_1x1", 5, 5),
            st("m063_win_rural_timber_1x1", 6, 5),
            st("m063_door_harmonica_1x1", 7, 5),
            st("kp_win_casement_lit", 8, 5),
            st("m063_door_harmonica_1x1", 9, 5),
            st("m063_prop_woodstack_niche_1x1", 10, 5),
        ],
    })

    # 20. County residential cluster house (10x8)
    buildings.append({
        "id": "m063_county_residential_cluster",
        "nameKo": "군내 복합 주거 단지형 살림집",
        "nameEn": "County Residential Cluster House",
        "category": "residential",
        "style": "kp-county-cluster",
        "interior": "apartment",
        "width": 10,
        "height": 8,
        "doorEvents": [
            {"x": 2, "y": 7, "w": 2, "h": 1},
            {"x": 6, "y": 7, "w": 1, "h": 1},
        ],
        "tags": ["county", "cluster-house", "compound", "mixed-roof", "복합살림집", "군내주거", "연립단지"],
        "stamps": [
            # Attached pitched-roof green-tile family annex (cols 5..9, rows 2..7) stamped first
            *sloped_roof(5, 2, 5, rows=2, prefix="kp_roof_green"),
            *wall_block(5, 4, 7, 5, "kp_wall_rural"),
            # Main 3F cream-granite flat-deck residential block (cols 0..5, rows 0..7)
            flat_deck(0, 0, 6, 2, "kp_deck_cream"),
            *wall_block(0, 2, 7, 6, "kp_wall_cream"),
            # Grounded rooftop props on solid deck & annex roof
            st("kp_prop_solar_2x1", 1, 0),
            st("kp_prop_tank", 4, 0),
            st("m063_prop_coal_chimney_1x1", 7, 3),
            # Main block balconies & veranda
            st("kp_win_balc_sym", 1, 2),
            st("kp_win_casement", 2, 2),
            st("kp_win_balc_sym", 4, 2),
            st("m063_win_veranda_2x1", 1, 4),
            st("kp_win_casement_lit", 4, 4),
            st("kp_awning_teal_2x1", 2, 6),
            st("m063_win_rural_timber_1x1", 1, 7),
            st("kp_door_apt_2x1", 2, 7),
            # Annex openings
            st("m063_win_harmonica_twin_2x1", 6, 4),
            st("kp_win_casement_lit", 8, 6),
            st("m063_door_harmonica_1x1", 6, 7),
            st("m063_prop_woodstack_niche_1x1", 8, 7),
        ],
    })

    return buildings


def main() -> None:
    build_bespoke_parts()
    buildings = build_20_buildings()
    build_modern_pack(PACK_ID, PACK_CODE, REGION, PACK_TITLE, buildings)


if __name__ == "__main__":
    main()
