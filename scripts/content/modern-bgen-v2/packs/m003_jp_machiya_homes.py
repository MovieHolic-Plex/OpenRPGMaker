"""Global Modern 2,000 Pack `m003_jp_machiya_homes` — Japanese Machiya & Timber Residences (20 buildings).

Generates 6 bespoke Kyoto/traditional-modern timber parts (`m003_*`) into
`tiledata/modern-city/global2000/packs/m003_jp_machiya_homes/parts/` and compiles
20 distinct Japanese machiya & timber residences via `build_modern_pack`.

Run:
    PYTHONPATH=harness/building-gen python3 scripts/content/modern-bgen-v2/packs/m003_jp_machiya_homes.py
"""
from __future__ import annotations

from collections import deque
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

from building_gen.assemble import _expand_macro
from building_gen.modern2000_lib import (
    PACKS_ROOT,
    TRANSPARENT,
    build_modern_pack,
    rc,
    save_modern_part,
)

PACK_ID = "m003_jp_machiya_homes"
PACK_CODE = "m003"
REGION = "jp"
TITLE = "일본 마치야·기왓집 민가 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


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


def _assert_single_component(im: Image.Image, label: str) -> None:
    arr = np.asarray(im.convert("RGBA"))
    mask = arr[:, :, 3] == 255
    h, w = mask.shape
    vis = np.zeros((h, w), dtype=np.bool_)
    comps = 0
    for sy in range(h):
        for sx in range(w):
            if not mask[sy, sx] or vis[sy, sx]:
                continue
            comps += 1
            q = deque([(sy, sx)])
            vis[sy, sx] = True
            while q:
                y, x = q.popleft()
                for dy in (-1, 0, 1):
                    ny = y + dy
                    if not (0 <= ny < h):
                        continue
                    for dx in (-1, 0, 1):
                        if dy == 0 and dx == 0:
                            continue
                        nx = x + dx
                        if 0 <= nx < w and mask[ny, nx] and not vis[ny, nx]:
                            vis[ny, nx] = True
                            q.append((ny, nx))
    assert comps == 1, f"{label}: expected 1 connected component, found {comps}"


# ---------------------------------------------------------------------------
# Bespoke Machiya Parts (`m003_*`, 6 parts)
# ---------------------------------------------------------------------------

def _make_mushiko_window() -> Image.Image:
    """16x16 Kyoto 2F mushiko-mado plaster-ribbed vertical-slat attic window."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    cr_out, cr_lo, cr_mid, cr_hi, cr_top = (
        rc("cream", 0), rc("cream", 2), rc("cream", 4), rc("cream", 5), rc("cream", 6)
    )
    dw_dk, dw_mid = rc("darkwood", 1), rc("darkwood", 3)
    cd_lo, cd_mid, cd_hi = rc("cedar", 1), rc("cedar", 3), rc("cedar", 5)

    # Outer timber lintel & recessed plaster frame (x=1..15, y=2..14)
    _fill(im, 1, 2, 15, 4, dw_dk)
    _fill(im, 2, 3, 14, 4, cd_hi)
    _fill(im, 2, 4, 14, 13, cr_out)
    _fill(im, 3, 4, 13, 12, cr_mid)
    _fill(im, 3, 4, 13, 5, cr_top)

    # Recessed plaster-coated lattice opening (x=4..12, y=5..11)
    _fill(im, 4, 5, 12, 11, dw_dk)
    for x in (4, 6, 8, 10):
        _fill(im, x, 5, x + 1, 11, cr_hi)
        _set(im, x, 5, cr_top)
        _set(im, x, 10, cr_lo)
    # Center subtle horizontal bar inside grille
    _fill(im, 4, 8, 12, 9, cr_mid)
    for x in (5, 7, 9, 11):
        _set(im, x, 8, dw_mid)

    # Projecting timber window sill + cast shadow
    _fill(im, 1, 12, 15, 13, cd_hi)
    _fill(im, 1, 13, 15, 14, cd_lo)
    _fill(im, 2, 14, 14, 15, dw_dk)
    return im


def _make_hisashi_kawara_2x1() -> Image.Image:
    """32x16 seamless Kyoto ibushi-kawara mid-floor projecting sub-eave (hisashi)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    k_out, k_dk, k_mid = rc("kuro", 0), rc("kuro", 2), rc("kuro", 4)
    ib_dk, ib_lo, ib_mid, ib_hi, ib_top = (
        rc("ibushi", 1), rc("ibushi", 2), rc("ibushi", 4), rc("ibushi", 6), rc("ibushi", 7)
    )
    dw_dk, cd_lo, cd_mid, cd_hi = rc("darkwood", 1), rc("cedar", 1), rc("cedar", 3), rc("cedar", 5)

    # Top flashing line against upper wall (y=5..6)
    _fill(im, 0, 5, 32, 6, k_out)
    _fill(im, 0, 6, 32, 7, ib_hi)

    # Sloped kawara ribbed clay tiles (y=7..12), 4px rib period -> seamless on 16px shift
    px = im.load()
    for y in range(7, 12):
        for x in range(32):
            rib = x % 4
            if y == 9:
                col = ib_dk if rib != 1 else ib_lo
            elif rib == 0:
                col = ib_lo
            elif rib == 1:
                col = ib_hi if y < 9 else ib_mid
            elif rib == 2:
                col = ib_mid
            else:
                col = ib_lo
            px[x, y] = col

    # Round nokimarugawara eave tiles + fascia (y=12..13)
    _fill(im, 0, 12, 32, 13, k_dk)
    for rx in range(1, 32, 4):
        _set(im, rx, 12, ib_top)
        _set(im, rx + 1, 12, ib_hi)

    # Exposed warm cedar rafter teeth (taruki) & underside cast shadow (y=13..15)
    _fill(im, 0, 13, 32, 14, dw_dk)
    for rx in range(1, 32, 4):
        _fill(im, rx, 13, rx + 2, 14, cd_mid)
        _set(im, rx, 13, cd_hi)
    _fill(im, 0, 14, 32, 15, cd_lo)
    for rx in range(0, 32, 4):
        _set(im, rx, 14, dw_dk)
    _fill(im, 0, 15, 32, 16, k_out)
    return im


def _make_hisashi_copper_2x1() -> Image.Image:
    """32x16 seamless patinated verdigris copper mid-floor projecting sub-eave (douban hisashi)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    md_out, md_dk, md_mid, md_hi, md_top = (
        rc("midori", 0), rc("midori", 2), rc("midori", 4), rc("midori", 6), rc("midori", 7)
    )
    tl_lo, tl_mid, tl_hi = rc("teal", 1), rc("teal", 3), rc("teal", 5)
    dw_dk, cd_mid, cd_hi = rc("darkwood", 1), rc("cedar", 3), rc("cedar", 5)
    yl_hi = rc("yellow", 4)

    # Top flashing line (y=5..6)
    _fill(im, 0, 5, 32, 6, md_out)
    _fill(im, 0, 6, 32, 7, md_top)

    # Standing-seam patinated copper slope (y=7..12), 4px seam period
    px = im.load()
    for y in range(7, 12):
        for x in range(32):
            seam = x % 4
            if seam == 0:
                col = md_dk
            elif seam == 1:
                col = tl_hi if y < 10 else md_hi
            elif y == 11:
                col = tl_lo
            else:
                col = tl_mid
            px[x, y] = col

    # Brass eave bead + cedar rafters + cast shadow (y=12..15)
    _fill(im, 0, 12, 32, 13, md_hi)
    for rx in range(2, 32, 4):
        _set(im, rx, 12, yl_hi)
    _fill(im, 0, 13, 32, 14, dw_dk)
    for rx in range(1, 32, 4):
        _fill(im, rx, 13, rx + 2, 14, cd_mid)
        _set(im, rx, 13, cd_hi)
    _fill(im, 0, 14, 32, 15, md_dk)
    _fill(im, 0, 15, 32, 16, md_out)
    return im


def _make_kura_machiya_door_2x1() -> Image.Image:
    """32x16 Kyoto grand double sliding koushi-do / kura residential entrance (flush bottom)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    dw_dk, dw_lo, dw_mid, dw_hi = rc("darkwood", 1), rc("darkwood", 2), rc("darkwood", 3), rc("darkwood", 5)
    cd_lo, cd_mid, cd_hi, cd_top = rc("cedar", 1), rc("cedar", 3), rc("cedar", 5), rc("cedar", 6)
    cr_mid, cr_hi = rc("cream", 4), rc("cream", 6)
    st_dk, st_mid, st_hi = rc("stone", 1), rc("stone", 3), rc("stone", 5)
    yl_hi = rc("yellow", 4)

    # Top cedar lintel canopy (y=0..2)
    _fill(im, 1, 0, 31, 1, dw_dk)
    _fill(im, 1, 1, 31, 2, cd_hi)
    _fill(im, 2, 2, 30, 3, cd_lo)

    # Heavy timber jambs & recessed sliding double door leaves (x=2..30, y=3..14)
    _fill(im, 2, 3, 30, 15, dw_dk)
    _fill(im, 3, 3, 29, 14, dw_mid)

    # Upper shoji/koushi lattice panel on each sliding leaf (y=4..9)
    for lx0, lx1 in ((4, 15), (17, 28)):
        _fill(im, lx0, 4, lx1, 9, cr_mid)
        _fill(im, lx0, 4, lx1, 5, cr_hi)
        # Fine vertical cedar koushi muntins
        for gx in range(lx0 + 2, lx1, 3):
            _fill(im, gx, 4, gx + 1, 9, cd_mid)
        _fill(im, lx0, 6, lx1, 7, cd_lo)
        # Lower solid charred cedar wainscot panels (y=10..14)
        _fill(im, lx0, 9, lx1, 10, cd_hi)
        _fill(im, lx0, 10, lx1, 14, dw_hi)
        _fill(im, lx0 + 1, 11, lx1 - 1, 13, dw_lo)

    # Center sliding overlap stile + brass pull handles
    _fill(im, 15, 3, 17, 14, dw_dk)
    _fill(im, 15, 3, 16, 14, cd_mid)
    _set(im, 14, 10, yl_hi)
    _set(im, 17, 10, yl_hi)

    # Flush cut granite threshold step (y=14..15)
    _fill(im, 1, 14, 31, 15, st_hi)
    _fill(im, 1, 15, 31, 16, st_dk)
    _set(im, 15, 14, st_mid)
    _set(im, 16, 14, st_mid)
    return im


def _make_kanban_sign_1x2() -> Image.Image:
    """16x32 traditional carved vertical hinoki cedar signboard (kanban) on iron brackets."""
    im = Image.new("RGBA", (16, 32), TRANSPARENT)
    st_out, st_mid, st_hi = rc("steel", 0), rc("steel", 3), rc("steel", 5)
    dw_dk, dw_mid = rc("darkwood", 1), rc("darkwood", 3)
    cd_lo, cd_mid, cd_hi, cd_top = rc("cedar", 2), rc("cedar", 4), rc("cedar", 5), rc("cedar", 6)
    ink_dk, ink_mid = rc("ink", 1), rc("ink", 2)
    rd_mid, yl_hi = rc("red", 3), rc("yellow", 4)

    # Wrought-iron wall mounting brackets (top & bottom)
    _fill(im, 1, 4, 15, 6, st_out)
    _fill(im, 2, 4, 14, 5, st_hi)
    _fill(im, 1, 26, 15, 28, st_out)
    _fill(im, 2, 26, 14, 27, st_mid)

    # Carved cedar board frame (x=3..13, y=2..30)
    _fill(im, 3, 2, 13, 30, dw_dk)
    _fill(im, 4, 3, 12, 29, cd_mid)
    _fill(im, 4, 3, 12, 5, cd_top)
    _fill(im, 4, 3, 5, 29, cd_hi)
    _fill(im, 11, 3, 12, 29, cd_lo)

    # Top ornamental brass cap + bottom bevel
    _fill(im, 4, 2, 12, 4, st_out)
    _fill(im, 5, 3, 11, 4, yl_hi)
    _fill(im, 4, 28, 12, 29, dw_mid)

    # Abstract calligraphic brush strokes (zero real brand logos)
    _fill(im, 6, 7, 10, 8, ink_dk)
    _fill(im, 7, 6, 9, 12, ink_dk)
    _fill(im, 6, 10, 10, 11, ink_mid)

    _fill(im, 6, 14, 10, 15, ink_dk)
    _fill(im, 8, 14, 9, 19, ink_dk)
    _fill(im, 6, 17, 10, 18, ink_mid)

    _fill(im, 6, 21, 10, 22, ink_dk)
    _fill(im, 7, 21, 8, 25, ink_dk)
    _set(im, 9, 23, ink_mid)
    # Tiny red hanko seal stamp at bottom-left
    _fill(im, 5, 25, 7, 27, rd_mid)
    return im


def _make_machiya_planter_1x1() -> Image.Image:
    """16x16 street-front cedar inuyarai rain-guard + ceramic maple/bamboo planter (flush bottom)."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    dw_dk, cd_lo, cd_mid, cd_hi = rc("darkwood", 1), rc("cedar", 1), rc("cedar", 3), rc("cedar", 5)
    ib_dk, ib_mid, ib_hi = rc("ibushi", 1), rc("ibushi", 3), rc("ibushi", 5)
    fg_out, fg_dk, fg_mid, fg_hi, fg_top = (
        rc("foliage", 0), rc("foliage", 2), rc("foliage", 4), rc("foliage", 5), rc("foliage", 6)
    )
    mp_mid, mp_hi = rc("maple", 4), rc("maple", 5)

    # Curved cedar inuyarai slatted curb barrier on left (x=1..10, y=9..16)
    _fill(im, 1, 9, 10, 16, dw_dk)
    _fill(im, 2, 10, 9, 15, cd_mid)
    _fill(im, 2, 10, 9, 11, cd_hi)
    for x in (3, 5, 7):
        _fill(im, x, 10, x + 1, 15, cd_lo)
    _fill(im, 1, 15, 10, 16, dw_dk)

    # Glazed ceramic pot on right overlapping barrier edge (x=8..15, y=10..16)
    _fill(im, 8, 10, 15, 16, ib_dk)
    _fill(im, 9, 10, 14, 11, ib_hi)
    _fill(im, 9, 11, 14, 15, ib_mid)
    _fill(im, 10, 12, 12, 14, ib_hi)
    _fill(im, 8, 15, 15, 16, dw_dk)

    # Clipped Japanese green foliage + subtle autumn maple tips (x=7..15, y=3..11)
    _fill(im, 8, 4, 14, 10, fg_out)
    _fill(im, 7, 5, 15, 10, fg_dk)
    _fill(im, 8, 5, 14, 9, fg_mid)
    _fill(im, 9, 4, 13, 7, fg_hi)
    _set(im, 10, 4, fg_top)
    _set(im, 12, 5, fg_top)
    _set(im, 9, 6, mp_hi)
    _set(im, 13, 7, mp_mid)
    _set(im, 11, 8, mp_hi)
    return im


def build_bespoke_parts() -> dict[str, Path]:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    parts: dict[str, Image.Image] = {
        "m003_win_mushiko": _make_mushiko_window(),
        "m003_prop_hisashi_2x1": _make_hisashi_kawara_2x1(),
        "m003_prop_hisashi_copper_2x1": _make_hisashi_copper_2x1(),
        "m003_door_kura_2x1": _make_kura_machiya_door_2x1(),
        "m003_sign_kanban_1x2": _make_kanban_sign_1x2(),
        "m003_prop_planter_1x1": _make_machiya_planter_1x1(),
    }
    saved: dict[str, Path] = {}
    for pid, im in parts.items():
        _assert_single_component(im, pid)
        saved[pid] = save_modern_part(im, PARTS_DIR / f"{pid}.png", check_dark0=True)
    return saved


# ---------------------------------------------------------------------------
# Stamp Construction Helpers
# ---------------------------------------------------------------------------

def sloped_roof(
    prefix: str,
    x: int,
    y: int,
    w: int,
    rows: int = 2,
    *,
    abut_left: bool = False,
    abut_right: bool = False,
) -> list[dict[str, Any]]:
    """Build a >=2 row 3/4 sloped roof span with optional flush abutment against a taller wing."""
    assert rows >= 2, f"sloped_roof requires rows >= 2, got {rows}"
    assert w >= 2, f"sloped_roof requires w >= 2, got {w}"
    out: list[dict[str, Any]] = []
    # Top ridge row
    for dx in range(w):
        if dx == 0 and not abut_left:
            suf = "ridge_l"
        elif dx == w - 1 and not abut_right:
            suf = "ridge_r"
        else:
            suf = "ridge_m"
        out.append({"part": f"{prefix}_{suf}", "x": x + dx, "y": y})
    # Middle slope rows (if rows >= 3)
    for dy in range(1, rows - 1):
        for dx in range(w):
            if dx == 0 and not abut_left:
                suf = "slope_l"
            elif dx == w - 1 and not abut_right:
                suf = "slope_r"
            else:
                suf = "slope_mA" if (dx + dy) % 2 == 0 else "slope_mB"
            out.append({"part": f"{prefix}_{suf}", "x": x + dx, "y": y + dy})
    # Bottom eave row
    ey = y + rows - 1
    for dx in range(w):
        if dx == 0 and not abut_left:
            suf = "eave_l"
        elif dx == w - 1 and not abut_right:
            suf = "eave_r"
        else:
            suf = "eave_m"
        out.append({"part": f"{prefix}_{suf}", "x": x + dx, "y": ey})
    return out


def deck_roof(prefix: str, x: int, y: int, w: int, h: int = 2) -> list[dict[str, Any]]:
    """Build a >=2 row 3/4 flat parapet roof deck using deck_9slice."""
    assert h >= 2 and w >= 2, f"deck_roof requires w>=2 and h>=2, got {w}x{h}"
    return [{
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
    }]


def wall_row(prefix: str, x: int, y: int, w: int, *, gf: bool = False) -> list[dict[str, Any]]:
    """Build a 1-row wall span (upper or ground-floor plinth)."""
    assert w >= 2
    out: list[dict[str, Any]] = []
    for dx in range(w):
        if gf:
            suf = "gf_l" if dx == 0 else ("gf_r" if dx == w - 1 else "gf_m")
        else:
            if dx == 0:
                suf = "l"
            elif dx == w - 1:
                suf = "r"
            else:
                suf = "mA" if (dx + y) % 2 == 0 else "mB"
        out.append({"part": f"{prefix}_{suf}", "x": x + dx, "y": y})
    return out


def wall_block(prefix: str, x: int, y0: int, w: int, y1_incl: int, *, gf_bottom: bool = True) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for y in range(y0, y1_incl + 1):
        out.extend(wall_row(prefix, x, y, w, gf=(gf_bottom and y == y1_incl)))
    return out


def hisashi_span(part: str, x: int, y: int, w: int) -> list[dict[str, Any]]:
    """Cover an exact width `w >= 2` with seamless 2x1 hisashi eaves (zero overshoot)."""
    assert w >= 2
    out: list[dict[str, Any]] = []
    cx = x
    while cx + 2 <= x + w:
        out.append({"part": part, "x": cx, "y": y})
        cx += 2
    if cx < x + w:
        out.append({"part": part, "x": x + w - 2, "y": y})
    return out


def p(part: str, x: int, y: int) -> dict[str, Any]:
    return {"part": part, "x": x, "y": y}


# ---------------------------------------------------------------------------
# 20 Distinct Japanese Machiya & Timber Residences
# ---------------------------------------------------------------------------

def build_specs() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Kyoto Narrow Machiya (5x7)
    buildings.append({
        "id": "m003_kyoto_narrow_machiya",
        "nameKo": "교토 협소 마치야",
        "nameEn": "Kyoto Narrow Machiya",
        "category": "residential",
        "style": "jp_machiya",
        "interior": "machiya",
        "width": 5,
        "height": 7,
        "doorEvents": [{"x": 1, "y": 6, "w": 1, "h": 1}],
        "tags": ["마치야", "교토", "협소주택", "전통주택", "기와집", "machiya", "kyoto", "townhouse", "narrow-house"],
        "stamps": [
            *sloped_roof("jp_roof_kawara", 0, 0, 5, rows=2),
            *wall_row("jp_wall_stucco", 0, 2, 5),
            *wall_block("jp_wall_machiya", 0, 3, 5, 6),
            p("m003_win_mushiko", 1, 2),
            p("m003_win_mushiko", 3, 2),
            *hisashi_span("m003_prop_hisashi_2x1", 0, 3, 5),
            p("m003_sign_kanban_1x2", 0, 4),
            p("jp_win_shoji", 1, 4),
            p("jp_win_lattice", 3, 4),
            p("jp_win_lattice", 2, 5),
            p("jp_win_lattice", 3, 5),
            p("jp_door_sliding_1x1", 1, 6),
            p("jp_win_lattice", 2, 6),
            p("jp_win_lattice", 3, 6),
            p("m003_prop_planter_1x1", 4, 6),
        ],
    })

    # 2. 2F Koushi Townhouse (6x7)
    buildings.append({
        "id": "m003_koushi_townhouse_2f",
        "nameKo": "2층 격자 마치야 주택",
        "nameEn": "2F Koushi Townhouse",
        "category": "residential",
        "style": "jp_machiya",
        "interior": "machiya",
        "width": 6,
        "height": 7,
        "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}],
        "tags": ["마치야", "격자창", "2층주택", "기와집", "koushi", "machiya", "townhouse", "wooden-house"],
        "stamps": [
            *sloped_roof("jp_roof_kawara", 0, 0, 6, rows=3),
            *wall_block("jp_wall_machiya", 0, 3, 6, 6),
            p("jp_win_lattice", 1, 3),
            p("jp_win_lattice", 2, 3),
            p("jp_win_lattice", 3, 3),
            p("jp_win_lattice", 4, 3),
            *hisashi_span("m003_prop_hisashi_2x1", 0, 4, 6),
            p("jp_win_shoji", 1, 5),
            p("jp_win_lattice", 2, 5),
            p("jp_win_lattice", 3, 5),
            p("jp_win_shoji", 4, 5),
            p("m003_door_kura_2x1", 1, 6),
            p("jp_win_lattice", 3, 6),
            p("jp_win_lattice", 4, 6),
            p("m003_prop_planter_1x1", 5, 6),
        ],
    })

    # 3. Renovated Machiya Cafe (7x6)
    buildings.append({
        "id": "m003_machiya_cafe",
        "nameKo": "개조 마치야 카페",
        "nameEn": "Renovated Machiya Cafe",
        "category": "commercial",
        "style": "jp_machiya",
        "interior": "cafe",
        "width": 7,
        "height": 6,
        "doorEvents": [{"x": 4, "y": 5, "w": 2, "h": 1}],
        "tags": ["마치야카페", "카페", "개조주택", "찻집", "machiya-cafe", "cafe", "coffee", "renovated"],
        "stamps": [
            *sloped_roof("jp_roof_kawara", 0, 0, 7, rows=2),
            *wall_row("jp_wall_stucco", 0, 2, 7),
            *wall_block("jp_wall_machiya", 0, 3, 7, 5),
            p("jp_win_casement_lit", 1, 2),
            p("jp_win_shoji", 3, 2),
            p("jp_win_casement_lit", 5, 2),
            *hisashi_span("m003_prop_hisashi_2x1", 0, 3, 7),
            p("jp_awning_green_2x1", 1, 4),
            p("jp_sign_horiz_2x1", 4, 4),
            p("m003_prop_planter_1x1", 0, 5),
            p("jp_win_shop_2x1", 1, 5),
            p("jp_door_noren_2x1", 4, 5),
            p("m003_prop_planter_1x1", 6, 5),
        ],
    })

    # 4. Merchant Kura Storehouse-Home (7x7)
    buildings.append({
        "id": "m003_merchant_kura_home",
        "nameKo": "상인 구라 창고주택",
        "nameEn": "Merchant Kura Storehouse-Home",
        "category": "residential",
        "style": "jp_machiya",
        "interior": "machiya",
        "width": 7,
        "height": 7,
        "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}],
        "tags": ["구라", "창고주택", "상인주택", "마치야", "kura", "storehouse", "merchant-home", "plaster"],
        "stamps": [
            # Left tall white-plaster kura storehouse (x=0..3, y=0..6)
            *sloped_roof("jp_roof_kawara", 0, 0, 4, rows=2),
            *wall_block("jp_wall_stucco", 0, 2, 4, 6),
            # Right lower darkwood living wing (x=4..6, y=2..6)
            *sloped_roof("jp_roof_kawara", 4, 2, 3, rows=2, abut_left=True),
            *wall_block("jp_wall_machiya", 4, 4, 3, 6),
            p("m003_win_mushiko", 1, 2),
            p("m003_win_mushiko", 2, 2),
            *hisashi_span("m003_prop_hisashi_2x1", 0, 3, 4),
            p("jp_win_lattice", 1, 4),
            p("jp_win_lattice", 2, 4),
            p("jp_win_shoji", 5, 4),
            *hisashi_span("m003_prop_hisashi_2x1", 4, 5, 3),
            p("m003_door_kura_2x1", 1, 6),
            p("jp_win_lattice", 4, 6),
            p("m003_prop_planter_1x1", 5, 6),
        ],
    })

    # 5. Kawara Courtyard Residence (9x8)
    buildings.append({
        "id": "m003_kawara_courtyard_res",
        "nameKo": "기와 중정 주택",
        "nameEn": "Kawara Courtyard Residence",
        "category": "residential",
        "style": "jp_machiya",
        "interior": "house",
        "width": 9,
        "height": 8,
        "doorEvents": [{"x": 4, "y": 7, "w": 1, "h": 1}],
        "tags": ["중정주택", "기와저택", "마치야", "저택", "courtyard", "kawara", "residence", "estate"],
        "stamps": [
            # Left tall wing (x=0..2, y=0..7)
            *sloped_roof("jp_roof_kawara", 0, 0, 3, rows=3),
            *wall_block("jp_wall_machiya", 0, 3, 3, 7),
            # Right tall wing (x=6..8, y=0..7)
            *sloped_roof("jp_roof_kawara", 6, 0, 3, rows=3),
            *wall_block("jp_wall_machiya", 6, 3, 3, 7),
            # Recessed central courtyard pavilion (x=3..5, y=2..7)
            *sloped_roof("jp_roof_kawara", 3, 2, 3, rows=2, abut_left=True, abut_right=True),
            *wall_row("jp_wall_stucco", 3, 4, 3),
            *wall_block("jp_wall_machiya", 3, 5, 3, 7),
            p("m003_win_mushiko", 1, 3),
            p("m003_win_mushiko", 7, 3),
            *hisashi_span("m003_prop_hisashi_2x1", 0, 4, 3),
            p("jp_win_shoji", 4, 4),
            *hisashi_span("m003_prop_hisashi_2x1", 6, 4, 3),
            p("jp_win_shoji", 1, 5),
            *hisashi_span("m003_prop_hisashi_copper_2x1", 3, 5, 3),
            p("jp_win_shoji", 7, 5),
            p("jp_win_lattice", 1, 6),
            p("jp_prop_lanterns_2x1", 3, 6),
            p("jp_win_lattice", 7, 6),
            p("m003_prop_planter_1x1", 1, 7),
            p("jp_win_lattice", 3, 7),
            p("jp_door_sliding_1x1", 4, 7),
            p("jp_win_lattice", 5, 7),
            p("m003_prop_planter_1x1", 7, 7),
        ],
    })

    # 6. Corner Machiya Tea Shop (6x6)
    buildings.append({
        "id": "m003_corner_machiya_tea",
        "nameKo": "모퉁이 마치야 찻집",
        "nameEn": "Corner Machiya Tea Shop",
        "category": "commercial",
        "style": "jp_machiya",
        "interior": "cafe",
        "width": 6,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
        "tags": ["찻집", "말차", "모퉁이마치야", "전통상가", "tea-shop", "matcha", "corner-machiya", "noren"],
        "stamps": [
            # Main 2F corner wing (x=0..3, y=0..5)
            *sloped_roof("jp_roof_kawara", 0, 0, 4, rows=2),
            *wall_block("jp_wall_machiya", 0, 2, 4, 5),
            # Stepped side copper-eave tea counter wing (x=4..5, y=2..5)
            *sloped_roof("jp_roof_copper", 4, 2, 2, rows=2, abut_left=True),
            *wall_row("jp_wall_stucco", 4, 4, 2),
            *wall_row("jp_wall_machiya", 4, 5, 2, gf=True),
            p("jp_win_shoji", 1, 2),
            p("jp_win_shoji", 2, 2),
            *hisashi_span("m003_prop_hisashi_2x1", 0, 3, 4),
            p("jp_prop_lanterns_2x1", 1, 4),
            p("jp_win_lattice", 4, 4),
            p("m003_sign_kanban_1x2", 5, 4),
            p("jp_door_noren_2x1", 1, 5),
            p("m003_prop_planter_1x1", 4, 5),
        ],
    })

    # 7. Traditional Kimono Workshop-Home (8x7)
    buildings.append({
        "id": "m003_kimono_workshop_home",
        "nameKo": "기모노 공방 마치야",
        "nameEn": "Traditional Kimono Workshop-Home",
        "category": "commercial",
        "style": "jp_machiya",
        "interior": "workshop",
        "width": 8,
        "height": 7,
        "doorEvents": [{"x": 4, "y": 6, "w": 2, "h": 1}],
        "tags": ["기모노", "공방", "직물점", "마치야", "kimono", "workshop", "textile", "artisan"],
        "stamps": [
            *sloped_roof("jp_roof_kawara", 0, 0, 8, rows=3),
            *wall_row("jp_wall_stucco", 0, 3, 8),
            *wall_block("jp_wall_machiya", 0, 4, 8, 6),
            p("m003_win_mushiko", 1, 3),
            p("m003_win_mushiko", 3, 3),
            p("m003_win_mushiko", 5, 3),
            p("jp_win_shoji", 6, 3),
            *hisashi_span("m003_prop_hisashi_2x1", 0, 4, 8),
            p("jp_win_lattice", 1, 5),
            p("jp_win_lattice", 2, 5),
            p("jp_sign_horiz_2x1", 4, 5),
            p("m003_sign_kanban_1x2", 7, 5),
            p("m003_prop_planter_1x1", 0, 6),
            p("jp_win_shop_2x1", 1, 6),
            p("jp_door_noren_2x1", 4, 6),
            p("m003_prop_planter_1x1", 6, 6),
        ],
    })

    # 8. Wooden Corner Inn (8x8)
    buildings.append({
        "id": "m003_wooden_corner_inn",
        "nameKo": "목조 모퉁이 료칸 민박",
        "nameEn": "Wooden Corner Inn",
        "category": "hospitality",
        "style": "jp_machiya",
        "interior": "inn",
        "width": 8,
        "height": 8,
        "doorEvents": [{"x": 2, "y": 7, "w": 2, "h": 1}],
        "tags": ["료칸", "민박", "목조여관", "여관", "ryokan", "inn", "wooden-inn", "corner"],
        "stamps": [
            # Main 3-tier inn block (x=0..5, y=0..7)
            *sloped_roof("jp_roof_kawara", 0, 0, 6, rows=2),
            *wall_row("jp_wall_stucco", 0, 2, 6),
            *wall_block("jp_wall_machiya", 0, 3, 6, 7),
            # Right stepped annex (x=6..7, y=3..7)
            *sloped_roof("jp_roof_kawara", 6, 3, 2, rows=2, abut_left=True),
            *wall_row("jp_wall_stucco", 6, 5, 2),
            *wall_block("jp_wall_machiya", 6, 6, 2, 7),
            p("jp_win_shoji", 1, 2),
            p("jp_win_shoji", 2, 2),
            p("jp_win_shoji", 3, 2),
            p("jp_win_shoji", 4, 2),
            *hisashi_span("m003_prop_hisashi_2x1", 0, 3, 6),
            p("jp_win_casement_lit", 1, 4),
            p("jp_win_shoji", 2, 4),
            p("jp_win_shoji", 3, 4),
            p("jp_win_casement_lit", 4, 4),
            *hisashi_span("m003_prop_hisashi_copper_2x1", 0, 5, 6),
            p("m003_win_mushiko", 6, 5),
            p("m003_sign_kanban_1x2", 7, 5),
            p("jp_win_lattice", 1, 6),
            p("jp_prop_lanterns_2x1", 2, 6),
            p("jp_win_lattice", 4, 6),
            p("m003_prop_planter_1x1", 0, 7),
            p("jp_door_noren_2x1", 2, 7),
            p("m003_prop_planter_1x1", 5, 7),
            p("jp_win_lattice", 6, 7),
        ],
    })

    # 9. Blue-Tile Gable Home (6x7)
    buildings.append({
        "id": "m003_blue_tile_gable_home",
        "nameKo": "청기와 박공 목조주택",
        "nameEn": "Blue-Tile Gable Home",
        "category": "residential",
        "style": "jp_machiya",
        "interior": "house",
        "width": 6,
        "height": 7,
        "doorEvents": [{"x": 2, "y": 6, "w": 1, "h": 1}],
        "tags": ["청기와", "아오가와라", "단독주택", "목조주택", "blue-tile", "ao-gawara", "gable-home", "residential"],
        "stamps": [
            *sloped_roof("jp_roof_blue", 0, 0, 6, rows=3),
            *wall_row("jp_wall_stucco", 0, 3, 6),
            *wall_block("jp_wall_machiya", 0, 4, 6, 6),
            p("jp_win_shoji", 1, 3),
            p("jp_win_casement_lit", 3, 3),
            p("jp_win_shoji", 4, 3),
            *hisashi_span("m003_prop_hisashi_2x1", 0, 4, 6),
            p("jp_win_lattice", 1, 5),
            p("jp_win_lattice", 2, 5),
            p("jp_win_lattice", 4, 5),
            p("jp_win_lattice", 1, 6),
            p("jp_door_sliding_1x1", 2, 6),
            p("m003_prop_planter_1x1", 3, 6),
            p("jp_win_lattice", 4, 6),
            p("m003_prop_planter_1x1", 5, 6),
        ],
    })

    # 10. L-Shaped Garden Villa (9x7)
    buildings.append({
        "id": "m003_l_shaped_garden_villa",
        "nameKo": "ㄱ자 정원 별채 주택",
        "nameEn": "L-Shaped Garden Villa",
        "category": "residential",
        "style": "jp_machiya",
        "interior": "house",
        "width": 9,
        "height": 7,
        "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}],
        "tags": ["정원주택", "별채", "ㄱ자주택", "옥상정원", "garden-villa", "l-shaped", "villa", "machiya"],
        "stamps": [
            # Main 2F left house (x=0..4, y=0..6)
            *sloped_roof("jp_roof_kawara", 0, 0, 5, rows=2),
            *wall_row("jp_wall_stucco", 0, 2, 5),
            *wall_block("jp_wall_machiya", 0, 3, 5, 6),
            # Right 1F garden wing with 2-row rooftop garden terrace (x=5..8, y=3..6)
            *deck_roof("jp_deck_garden", 5, 3, 4, 2),
            *wall_block("jp_wall_machiya", 5, 5, 4, 6),
            p("jp_win_shoji", 1, 2),
            p("jp_win_shoji", 3, 2),
            *hisashi_span("m003_prop_hisashi_2x1", 0, 3, 5),
            p("jp_win_shoji", 1, 4),
            p("jp_win_casement_lit", 3, 4),
            p("jp_win_lattice", 1, 5),
            p("jp_win_shoji", 6, 5),
            p("jp_win_shoji", 7, 5),
            p("m003_door_kura_2x1", 1, 6),
            p("m003_prop_planter_1x1", 4, 6),
            p("jp_win_lattice", 6, 6),
            p("m003_prop_planter_1x1", 7, 6),
        ],
    })

    # 11. Tatami Guesthouse (7x8)
    buildings.append({
        "id": "m003_tatami_guesthouse",
        "nameKo": "다다미 게스트하우스",
        "nameEn": "Tatami Guesthouse",
        "category": "hospitality",
        "style": "jp_machiya",
        "interior": "inn",
        "width": 7,
        "height": 8,
        "doorEvents": [{"x": 2, "y": 7, "w": 2, "h": 1}],
        "tags": ["게스트하우스", "다다미", "민박", "마치야숙소", "tatami", "guesthouse", "hostel", "machiya"],
        "stamps": [
            *sloped_roof("jp_roof_kawara", 0, 0, 7, rows=2),
            *wall_row("jp_wall_stucco", 0, 2, 7),
            *wall_block("jp_wall_machiya", 0, 3, 7, 7),
            p("jp_win_shoji", 1, 2),
            p("jp_win_shoji", 3, 2),
            p("jp_win_shoji", 5, 2),
            *hisashi_span("m003_prop_hisashi_2x1", 0, 3, 7),
            p("jp_win_shoji", 1, 4),
            p("jp_win_shoji", 2, 4),
            p("jp_win_shoji", 4, 4),
            p("jp_win_shoji", 5, 4),
            *hisashi_span("m003_prop_hisashi_2x1", 0, 5, 7),
            p("jp_win_lattice", 1, 6),
            p("jp_prop_lanterns_2x1", 2, 6),
            p("jp_win_lattice", 5, 6),
            p("jp_win_lattice", 1, 7),
            p("jp_door_noren_2x1", 2, 7),
            p("m003_prop_planter_1x1", 4, 7),
            p("m003_prop_planter_1x1", 5, 7),
        ],
    })

    # 12. Riverfront Machiya (8x7)
    buildings.append({
        "id": "m003_riverfront_machiya",
        "nameKo": "강변 마치야 주택",
        "nameEn": "Riverfront Machiya",
        "category": "residential",
        "style": "jp_machiya",
        "interior": "machiya",
        "width": 8,
        "height": 7,
        "doorEvents": [{"x": 3, "y": 6, "w": 2, "h": 1}],
        "tags": ["강변주택", "가모가와", "마치야", "수변주택", "riverfront", "kamogawa", "machiya", "veranda"],
        "stamps": [
            *sloped_roof("jp_roof_blue", 0, 0, 8, rows=2),
            *wall_block("jp_wall_machiya", 0, 2, 8, 3, gf_bottom=False),
            *wall_row("jp_wall_stucco", 0, 4, 8),
            *wall_row("jp_wall_machiya", 0, 5, 8),
            *wall_row("jp_wall_brick", 0, 6, 8, gf=True),
            p("jp_win_shoji", 1, 2),
            p("jp_win_shoji", 2, 2),
            p("jp_win_shoji", 3, 2),
            p("jp_win_shoji", 4, 2),
            p("jp_win_shoji", 5, 2),
            p("jp_win_shoji", 6, 2),
            *hisashi_span("m003_prop_hisashi_copper_2x1", 0, 3, 8),
            p("jp_win_casement_lit", 1, 4),
            p("jp_win_lattice", 3, 4),
            p("jp_win_lattice", 4, 4),
            p("jp_win_casement_lit", 6, 4),
            p("jp_prop_lanterns_2x1", 3, 5),
            p("jp_win_lattice", 1, 6),
            p("m003_prop_planter_1x1", 2, 6),
            p("m003_door_kura_2x1", 3, 6),
            p("m003_prop_planter_1x1", 5, 6),
            p("jp_win_lattice", 6, 6),
        ],
    })

    # 13. Pottery Studio Home (7x6)
    buildings.append({
        "id": "m003_pottery_studio_home",
        "nameKo": "도예 공방 주택",
        "nameEn": "Pottery Studio Home",
        "category": "commercial",
        "style": "jp_machiya",
        "interior": "workshop",
        "width": 7,
        "height": 6,
        "doorEvents": [{"x": 4, "y": 5, "w": 1, "h": 1}],
        "tags": ["도예공방", "도자기", "공방주택", "벽돌마치야", "pottery", "ceramics", "studio", "craft"],
        "stamps": [
            *sloped_roof("jp_roof_kawara", 0, 0, 7, rows=2),
            *wall_row("jp_wall_machiya", 0, 2, 7),
            *wall_row("jp_wall_stucco", 0, 3, 7),
            *wall_block("jp_wall_brick", 0, 4, 7, 5),
            p("m003_win_mushiko", 1, 2),
            p("m003_win_mushiko", 3, 2),
            p("m003_win_mushiko", 5, 2),
            *hisashi_span("m003_prop_hisashi_2x1", 0, 3, 7),
            p("jp_win_shop_2x1", 1, 4),
            p("jp_win_lattice", 4, 4),
            p("m003_sign_kanban_1x2", 6, 4),
            p("jp_win_lattice", 1, 5),
            p("jp_win_lattice", 2, 5),
            p("m003_prop_planter_1x1", 3, 5),
            p("jp_door_sliding_1x1", 4, 5),
            p("m003_prop_planter_1x1", 5, 5),
        ],
    })

    # 14. Calligraphy School Home (6x7)
    buildings.append({
        "id": "m003_calligraphy_school",
        "nameKo": "서예 학원 마치야",
        "nameEn": "Calligraphy School Home",
        "category": "civic",
        "style": "jp_machiya",
        "interior": "school",
        "width": 6,
        "height": 7,
        "doorEvents": [{"x": 2, "y": 6, "w": 2, "h": 1}],
        "tags": ["서예학원", "서도", "공부방", "마치야", "calligraphy", "shodo", "school", "dojo"],
        "stamps": [
            *sloped_roof("jp_roof_kawara", 0, 0, 6, rows=2),
            *wall_block("jp_wall_stucco", 0, 2, 6, 3, gf_bottom=False),
            *wall_block("jp_wall_machiya", 0, 4, 6, 6),
            p("m003_win_mushiko", 1, 2),
            p("jp_win_shoji", 2, 2),
            p("jp_win_shoji", 3, 2),
            p("m003_win_mushiko", 4, 2),
            *hisashi_span("m003_prop_hisashi_2x1", 0, 3, 6),
            p("jp_win_shoji", 1, 4),
            p("jp_win_shoji", 2, 4),
            p("jp_win_shoji", 3, 4),
            p("m003_sign_kanban_1x2", 5, 4),
            p("jp_win_lattice", 1, 5),
            p("jp_win_lattice", 2, 5),
            p("jp_win_lattice", 3, 5),
            p("m003_prop_planter_1x1", 0, 6),
            p("m003_door_kura_2x1", 2, 6),
            p("m003_prop_planter_1x1", 4, 6),
        ],
    })

    # 15. Copper-Eave Residence (7x7)
    buildings.append({
        "id": "m003_copper_eave_res",
        "nameKo": "동판 처마 주택",
        "nameEn": "Copper-Eave Residence",
        "category": "residential",
        "style": "jp_machiya",
        "interior": "house",
        "width": 7,
        "height": 7,
        "doorEvents": [{"x": 3, "y": 6, "w": 1, "h": 1}],
        "tags": ["동판지붕", "청동처마", "전통저택", "고급주택", "copper-roof", "copper-eave", "verdigris", "residence"],
        "stamps": [
            *sloped_roof("jp_roof_copper", 0, 0, 7, rows=3),
            *wall_row("jp_wall_tile", 0, 3, 7),
            *wall_block("jp_wall_machiya", 0, 4, 7, 6),
            p("jp_win_shoji", 1, 3),
            p("jp_win_shoji", 3, 3),
            p("jp_win_shoji", 5, 3),
            *hisashi_span("m003_prop_hisashi_copper_2x1", 0, 4, 7),
            p("jp_win_casement_lit", 1, 5),
            p("jp_win_lattice", 3, 5),
            p("jp_win_casement_lit", 5, 5),
            p("jp_win_lattice", 1, 6),
            p("m003_prop_planter_1x1", 2, 6),
            p("jp_door_sliding_1x1", 3, 6),
            p("m003_prop_planter_1x1", 4, 6),
            p("jp_win_lattice", 5, 6),
        ],
    })

    # 16. Twin Machiya Rowhouse (10x6, 2 entrances)
    buildings.append({
        "id": "m003_twin_machiya_rowhouse",
        "nameKo": "쌍둥이 마치야 연립",
        "nameEn": "Twin Machiya Rowhouse",
        "category": "residential",
        "style": "jp_machiya",
        "interior": "machiya",
        "width": 10,
        "height": 6,
        "doorEvents": [
            {"x": 2, "y": 5, "w": 1, "h": 1},
            {"x": 7, "y": 5, "w": 1, "h": 1},
        ],
        "tags": ["나가야", "연립마치야", "쌍둥이주택", "골목주택", "nagaya", "rowhouse", "twin-machiya", "terraced"],
        "stamps": [
            *sloped_roof("jp_roof_kawara", 0, 0, 10, rows=2),
            *wall_block("jp_wall_machiya", 0, 2, 10, 5),
            p("m003_win_mushiko", 1, 2),
            p("m003_win_mushiko", 3, 2),
            p("jp_win_shoji", 4, 2),
            p("jp_win_shoji", 5, 2),
            p("m003_win_mushiko", 6, 2),
            p("m003_win_mushiko", 8, 2),
            *hisashi_span("m003_prop_hisashi_2x1", 0, 3, 10),
            p("jp_win_lattice", 1, 4),
            p("jp_win_lattice", 2, 4),
            p("jp_win_lattice", 3, 4),
            p("jp_win_lattice", 6, 4),
            p("jp_win_lattice", 7, 4),
            p("jp_win_lattice", 8, 4),
            p("m003_prop_planter_1x1", 0, 5),
            p("jp_win_lattice", 1, 5),
            p("jp_door_sliding_1x1", 2, 5),
            p("jp_win_lattice", 3, 5),
            p("jp_win_lattice", 4, 5),
            p("jp_win_lattice", 5, 5),
            p("jp_win_lattice", 6, 5),
            p("jp_door_sliding_1x1", 7, 5),
            p("jp_win_lattice", 8, 5),
            p("m003_prop_planter_1x1", 9, 5),
        ],
    })

    # 17. Modern Wood-Slat Townhouse (5x8)
    buildings.append({
        "id": "m003_modern_wood_slat_house",
        "nameKo": "현대 목재 루버 타운하우스",
        "nameEn": "Modern Wood-Slat Townhouse",
        "category": "residential",
        "style": "jp_modern_timber",
        "interior": "house",
        "width": 5,
        "height": 8,
        "doorEvents": [{"x": 1, "y": 7, "w": 1, "h": 1}],
        "tags": ["모던주택", "목재루버", "협소주택", "타운하우스", "modern-timber", "wood-slat", "townhouse", "architectural"],
        "stamps": [
            *deck_roof("jp_deck_metal", 0, 0, 5, 2),
            # Grounded solar panel & HVAC on solid flat deck cells
            p("jp_prop_solar_2x1", 1, 0),
            p("jp_prop_hvac", 3, 1),
            *wall_row("jp_wall_stucco", 0, 2, 5),
            *wall_row("jp_wall_machiya", 0, 3, 5),
            *wall_row("jp_wall_stucco", 0, 4, 5),
            *wall_block("jp_wall_machiya", 0, 5, 5, 7),
            p("jp_win_balc", 1, 2),
            p("jp_win_casement_lit", 3, 2),
            p("jp_win_ribbon", 1, 3),
            p("jp_win_ribbon", 2, 3),
            p("jp_win_ribbon", 3, 3),
            p("jp_win_lattice", 1, 4),
            p("jp_win_balc", 2, 4),
            p("jp_win_balc", 3, 4),
            *hisashi_span("m003_prop_hisashi_copper_2x1", 0, 5, 5),
            p("jp_win_lattice", 1, 6),
            p("jp_win_lattice", 2, 6),
            p("jp_win_lattice", 3, 6),
            p("jp_door_apt_1x1", 1, 7),
            p("jp_win_lattice", 2, 7),
            p("jp_win_lattice", 3, 7),
            p("m003_prop_planter_1x1", 4, 7),
        ],
    })

    # 18. Antique Gallery Machiya (8x6)
    buildings.append({
        "id": "m003_antique_gallery_machiya",
        "nameKo": "골동품 갤러리 마치야",
        "nameEn": "Antique Gallery Machiya",
        "category": "commercial",
        "style": "jp_machiya",
        "interior": "gallery",
        "width": 8,
        "height": 6,
        "doorEvents": [{"x": 4, "y": 5, "w": 2, "h": 1}],
        "tags": ["골동품", "갤러리", "화랑", "마치야상가", "antique", "gallery", "curio", "machiya"],
        "stamps": [
            *sloped_roof("jp_roof_blue", 0, 0, 8, rows=2),
            *wall_row("jp_wall_stucco", 0, 2, 8),
            *wall_block("jp_wall_machiya", 0, 3, 8, 5),
            p("m003_win_mushiko", 1, 2),
            p("jp_win_shoji", 3, 2),
            p("jp_win_shoji", 4, 2),
            p("m003_win_mushiko", 6, 2),
            *hisashi_span("m003_prop_hisashi_2x1", 0, 3, 8),
            p("jp_awning_navy_2x1", 1, 4),
            p("jp_prop_lanterns_2x1", 4, 4),
            p("m003_sign_kanban_1x2", 7, 4),
            p("m003_prop_planter_1x1", 0, 5),
            p("jp_win_shop_2x1", 1, 5),
            p("jp_door_noren_2x1", 4, 5),
            p("m003_prop_planter_1x1", 6, 5),
        ],
    })

    # 19. Cedar-Gable Family House (7x7)
    buildings.append({
        "id": "m003_cedar_gable_family",
        "nameKo": "삼나무 박공 가족주택",
        "nameEn": "Cedar-Gable Family House",
        "category": "residential",
        "style": "jp_machiya",
        "interior": "house",
        "width": 7,
        "height": 7,
        "doorEvents": [{"x": 2, "y": 6, "w": 1, "h": 1}],
        "tags": ["삼나무주택", "가족주택", "박공지붕", "목조주택", "cedar-house", "family-home", "gable", "timber"],
        "stamps": [
            # Main 2F timber block (x=0..4, y=0..6)
            *sloped_roof("jp_roof_kawara", 0, 0, 5, rows=2),
            *wall_row("jp_wall_stucco", 0, 2, 5),
            *wall_block("jp_wall_machiya", 0, 3, 5, 6),
            # Lower copper-roofed study wing (x=5..6, y=2..6)
            *sloped_roof("jp_roof_copper", 5, 2, 2, rows=2, abut_left=True),
            *wall_block("jp_wall_machiya", 5, 4, 2, 6),
            p("jp_win_casement_lit", 1, 2),
            p("jp_win_shoji", 3, 2),
            *hisashi_span("m003_prop_hisashi_2x1", 0, 3, 5),
            p("jp_win_shoji", 1, 4),
            p("jp_win_shoji", 2, 4),
            p("jp_win_shoji", 3, 4),
            p("jp_win_casement_lit", 5, 4),
            p("jp_win_lattice", 1, 5),
            p("jp_win_lattice", 3, 5),
            *hisashi_span("m003_prop_hisashi_copper_2x1", 5, 5, 2),
            p("m003_prop_planter_1x1", 0, 6),
            p("jp_win_lattice", 1, 6),
            p("jp_door_sliding_1x1", 2, 6),
            p("jp_win_lattice", 3, 6),
            p("m003_prop_planter_1x1", 5, 6),
        ],
    })

    # 20. Traditional Townhouse Block (10x8, 2 entrances)
    buildings.append({
        "id": "m003_townhouse_block",
        "nameKo": "전통 마치야 상가 연립",
        "nameEn": "Traditional Townhouse Block",
        "category": "commercial",
        "style": "jp_machiya",
        "interior": "shop",
        "width": 10,
        "height": 8,
        "doorEvents": [
            {"x": 4, "y": 7, "w": 2, "h": 1},
            {"x": 8, "y": 7, "w": 1, "h": 1},
        ],
        "tags": ["마치야거리", "전통상가", "연립타운하우스", "교토거리", "townhouse-block", "machiya-street", "shophouse", "historic"],
        "stamps": [
            # Central tall 2.5F merchant bay (x=3..6, y=0..7)
            *sloped_roof("jp_roof_kawara", 3, 0, 4, rows=2),
            *wall_row("jp_wall_stucco", 3, 2, 4),
            *wall_block("jp_wall_machiya", 3, 3, 4, 7),
            # Left 2F kawara townhouse bay (x=0..2, y=2..7)
            *sloped_roof("jp_roof_kawara", 0, 2, 3, rows=2, abut_right=True),
            *wall_block("jp_wall_machiya", 0, 4, 3, 7),
            # Right 2F blue-tile residential bay (x=7..9, y=2..7)
            *sloped_roof("jp_roof_blue", 7, 2, 3, rows=2, abut_left=True),
            *wall_row("jp_wall_stucco", 7, 4, 3),
            *wall_block("jp_wall_machiya", 7, 5, 3, 7),
            # Windows, eaves, lanterns, signage & entrances
            p("m003_win_mushiko", 4, 2),
            p("m003_win_mushiko", 5, 2),
            *hisashi_span("m003_prop_hisashi_2x1", 3, 3, 4),
            p("jp_win_lattice", 1, 4),
            p("jp_win_shoji", 4, 4),
            p("jp_win_shoji", 5, 4),
            p("jp_win_casement_lit", 8, 4),
            *hisashi_span("m003_prop_hisashi_2x1", 0, 5, 3),
            *hisashi_span("m003_prop_hisashi_copper_2x1", 3, 5, 4),
            *hisashi_span("m003_prop_hisashi_2x1", 7, 5, 3),
            p("jp_win_shoji", 1, 6),
            p("jp_prop_lanterns_2x1", 4, 6),
            p("jp_win_lattice", 7, 6),
            p("m003_sign_kanban_1x2", 9, 6),
            p("m003_prop_planter_1x1", 0, 7),
            p("jp_win_lattice", 1, 7),
            p("m003_prop_planter_1x1", 3, 7),
            p("jp_door_noren_2x1", 4, 7),
            p("m003_prop_planter_1x1", 6, 7),
            p("jp_win_lattice", 7, 7),
            p("jp_door_sliding_1x1", 8, 7),
        ],
    })

    return buildings


def audit_specs(buildings: list[dict[str, Any]]) -> None:
    """Strict pre-compile structural audit: bounds, roof depth >= 2, door flush."""
    assert len(buildings) == 20, f"Expected 20 buildings, got {len(buildings)}"
    for b in buildings:
        bid = b["id"]
        w, h = int(b["width"]), int(b["height"])
        assert 5 <= w <= 10 and 5 <= h <= 9, f"{bid}: size {w}x{h} outside 5..10 x 5..9"
        roof_rows: set[int] = set()
        for op in b["stamps"]:
            for st in _expand_macro(op):
                pid = st["part"]
                sx, sy = int(st["x"]), int(st["y"])
                pw = 2 if "_2x1" in pid or "_2x2" in pid else 1
                ph = 2 if "_1x2" in pid or "_2x2" in pid else 1
                assert 0 <= sx and sx + pw <= w and 0 <= sy and sy + ph <= h, (
                    f"{bid}: stamp {pid} ({pw}x{ph}) at ({sx},{sy}) exceeds {w}x{h}"
                )
                if "_roof_" in pid or "_deck_" in pid:
                    for ry in range(sy, sy + ph):
                        roof_rows.add(ry)
        assert len(roof_rows) >= 2, f"{bid}: roof spans {len(roof_rows)} rows (< 2)"


def main() -> None:
    bespoke = build_bespoke_parts()
    print(f"[{PACK_ID}] Saved {len(bespoke)} bespoke parts in {PARTS_DIR}: {sorted(bespoke)}")
    buildings = build_specs()
    audit_specs(buildings)
    manifest = build_modern_pack(PACK_ID, PACK_CODE, REGION, TITLE, buildings)
    print(
        f"[{PACK_ID}] Manifest verified: count={manifest['count']}, "
        f"uniqueTilesInPack={manifest['uniqueTilesInPack']}"
    )


if __name__ == "__main__":
    main()
