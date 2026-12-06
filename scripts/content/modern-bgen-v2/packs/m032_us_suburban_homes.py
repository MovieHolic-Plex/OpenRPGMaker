"""Global Modern 2,000 Pack `m032_us_suburban_homes` — American Suburban Houses & Residential Neighborhoods (20 buildings).

Generates 6 bespoke American suburban residential 16px modular parts (`m032_*`) into
`tiledata/modern-city/global2000/packs/m032_us_suburban_homes/parts/` and compiles 20 distinct
American suburban houses & residential neighborhood buildings (`widths 6..12`, `heights 5..9`)
using shared `us_*` and `gl_*` parts + bespoke `m032_*` parts.

Strict guarantees:
- Locked `fable-city.json` palette: pv=0, av=0, #000000=0px, pixelDiff=0.
- Every building has >= 2 roof rows, grounded rooftop props on solid roof cells only,
  zero floating parts (8-connected grounding gate), and flush bottom-row `doorEvents`.

Run:
    PYTHONPATH=harness/building-gen python3 scripts/content/modern-bgen-v2/packs/m032_us_suburban_homes.py
"""
from __future__ import annotations

from collections import deque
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

PACK_ID = "m032_us_suburban_homes"
PACK_CODE = "m032"
REGION = "us"
TITLE = "미국 교외 목조주택·방갈로 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# Pixel helpers + single-component sanity check for bespoke parts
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
    assert comps == 1, f"{pid}: expected 1 8-connected component, found {comps}"


# ---------------------------------------------------------------------------
# 6 Bespoke American Suburban Residential Parts (`m032_*`)
# ---------------------------------------------------------------------------

def _make_m032_door_porch_2x1() -> Image.Image:
    """32x16 covered American columned front porch portico with paneled door, sidelights & steps."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    w_out, w_lo, w_mid, w_hi = rc("coolwhite", 0), rc("coolwhite", 2), rc("white", 4), rc("white", 6)
    as_out, as_lo, as_mid = rc("asphalt", 0), rc("asphalt", 2), rc("asphalt", 4)
    br_out, br_lo, rd_mid, rd_hi = rc("brick", 0), rc("brick", 2), rc("red", 2), rc("red", 3)
    wd_dk, wd_mid = rc("wood", 1), rc("wood", 3)
    gl_dk, gl_mid, gl_hi = rc("glass", 1), rc("glass", 3), rc("glass", 5)
    st_out, st_lo, st_mid, st_hi = rc("stone", 0), rc("stone", 2), rc("stone", 4), rc("stone", 6)
    yl_hi, or_mid = rc("yellow", 5), rc("orange", 3)

    # Covered porch portico roof cap & white pediment fascia (y=0..3)
    _fill(im, 2, 0, 30, 1, as_out)
    _fill(im, 1, 1, 31, 2, as_mid)
    _fill(im, 1, 2, 31, 3, w_hi)
    _fill(im, 1, 3, 31, 4, w_out)
    for dx in range(4, 29, 4):
        _set(im, dx, 2, w_lo)

    # Shaded porch recess cavity (x=2..30, y=4..13)
    _fill(im, 2, 4, 30, 14, wd_dk)
    _fill(im, 4, 4, 28, 13, wd_mid)

    # Left & right white turned portico columns (x=2..4 and x=28..30)
    _fill(im, 2, 4, 5, 14, w_out)
    _fill(im, 2, 4, 4, 13, w_hi)
    _fill(im, 4, 4, 5, 13, w_lo)
    _fill(im, 27, 4, 30, 14, w_out)
    _fill(im, 27, 4, 29, 13, w_mid)
    _fill(im, 29, 4, 30, 13, w_lo)

    # White door surround + warm glazed sidelights (x=9..23, y=4..13)
    _fill(im, 9, 4, 23, 13, w_hi)
    _fill(im, 10, 5, 12, 12, gl_dk)
    _set(im, 10, 6, gl_hi)
    _set(im, 11, 9, gl_mid)
    _fill(im, 20, 5, 22, 12, gl_dk)
    _set(im, 20, 6, gl_hi)
    _set(im, 21, 9, gl_mid)

    # Classic colonial red front door with warm fanlight transom (x=12..20, y=4..13)
    _fill(im, 12, 4, 20, 13, br_out)
    _fill(im, 13, 4, 19, 6, gl_dk)
    _fill(im, 14, 4, 18, 6, yl_hi)
    _fill(im, 13, 6, 19, 13, rd_mid)
    _fill(im, 14, 7, 18, 9, br_lo)
    _fill(im, 14, 10, 18, 12, br_lo)
    _set(im, 14, 7, rd_hi)
    _set(im, 18, 9, yl_hi)  # brass knob

    # Twin warm coach lanterns flanking door
    _set(im, 7, 6, yl_hi)
    _set(im, 7, 7, or_mid)
    _set(im, 24, 6, yl_hi)
    _set(im, 24, 7, or_mid)

    # White porch railings flanking central entrance steps (y=9..13)
    for rx0, rx1 in ((4, 10), (22, 28)):
        _fill(im, rx0, 9, rx1, 10, w_hi)
        _fill(im, rx0, 10, rx1, 11, w_lo)
        for bx in range(rx0 + 1, rx1, 2):
            _fill(im, bx, 10, bx + 1, 13, w_hi)
        _fill(im, rx0, 12, rx1, 13, w_mid)

    # Flush concrete/stone front porch steps at y=13..15
    _fill(im, 1, 13, 31, 14, st_hi)
    _fill(im, 1, 14, 31, 15, st_mid)
    _fill(im, 10, 13, 22, 14, w_hi)
    _fill(im, 10, 14, 22, 15, st_lo)
    _fill(im, 1, 15, 31, 16, st_out)
    return im


def _make_m032_win_shuttered_1x1() -> Image.Image:
    """16x16 American 6-over-6 white sash window with forest-green louvered shutters & flowerbox."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    w_out, w_lo, w_hi = rc("coolwhite", 0), rc("coolwhite", 2), rc("white", 6)
    gr_out, gr_lo, gr_mid, gr_hi = rc("green", 0), rc("green", 1), rc("green", 2), rc("green", 3)
    gl_dk, gl_mid, gl_hi = rc("glass", 1), rc("glass", 3), rc("glass", 5)
    br_lo, br_mid, br_hi = rc("brick", 1), rc("brick", 3), rc("brick", 5)
    fg_dk, fg_mid, fg_hi = rc("foliage", 1), rc("foliage", 3), rc("foliage", 5)
    rd_hi, yl_hi = rc("red", 4), rc("yellow", 4)

    # White colonial window header lintel (y=1..2)
    _fill(im, 1, 1, 15, 2, w_out)
    _fill(im, 2, 2, 14, 3, w_hi)

    # Left & right forest-green louvered shutters (x=1..4 and x=12..15, y=2..12)
    for sx0, sx1 in ((1, 4), (12, 15)):
        _fill(im, sx0, 2, sx1, 13, gr_out)
        for y in range(3, 12):
            col = gr_hi if y % 2 == 1 else gr_lo
            _fill(im, sx0 + 1, y, sx1 - 1, y + 1, col)
        _set(im, sx0 + 1, 2, gr_mid)

    # Center white sash frame (x=4..12, y=2..12)
    _fill(im, 4, 2, 12, 13, w_hi)
    _fill(im, 5, 3, 11, 11, gl_mid)
    _fill(im, 5, 3, 11, 5, gl_dk)
    # 6-over-6 crisp white muntins
    _fill(im, 5, 7, 11, 8, w_hi)
    _fill(im, 7, 3, 9, 11, w_hi)
    _fill(im, 8, 3, 9, 11, w_lo)
    # Glass specular highlights
    _set(im, 5, 8, gl_hi)
    _set(im, 6, 9, gl_hi)
    _set(im, 9, 8, gl_hi)

    # White sill & terracotta blooming window flowerbox (y=11..15)
    _fill(im, 3, 11, 13, 13, fg_dk)
    _fill(im, 4, 11, 12, 13, fg_mid)
    _set(im, 5, 11, rd_hi)
    _set(im, 7, 11, fg_hi)
    _set(im, 8, 11, yl_hi)
    _set(im, 10, 11, rd_hi)
    _fill(im, 3, 13, 13, 15, br_lo)
    _fill(im, 4, 13, 12, 14, br_hi)
    _fill(im, 4, 14, 12, 15, br_mid)
    _fill(im, 3, 15, 13, 16, rc("brick", 0))
    return im


def _make_m032_win_dormer_1x1() -> Image.Image:
    """16x16 pitched-gable American attic roof dormer window for sloped shingle/slate roofs."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    as_out, as_lo, as_mid, as_hi = rc("asphalt", 0), rc("asphalt", 2), rc("asphalt", 3), rc("asphalt", 4)
    w_out, w_lo, w_mid, w_hi = rc("coolwhite", 0), rc("coolwhite", 2), rc("white", 4), rc("white", 6)
    or_dk, yl_mid, yl_hi = rc("orange", 2), rc("yellow", 4), rc("yellow", 5)

    # Miniature pitched gable dormer roof cap (y=0..6)
    _fill(im, 6, 0, 10, 1, as_out)
    _fill(im, 5, 1, 11, 2, as_out)
    _fill(im, 6, 1, 10, 2, as_hi)
    _fill(im, 3, 2, 13, 3, as_out)
    _fill(im, 4, 2, 12, 3, as_mid)
    _fill(im, 2, 3, 14, 4, as_out)
    _fill(im, 3, 3, 13, 4, as_lo)
    _fill(im, 1, 4, 15, 6, as_out)
    _fill(im, 2, 4, 14, 5, as_mid)
    # Crisp white gable bargeboard & tympanum triangle
    _fill(im, 6, 2, 10, 3, w_hi)
    _fill(im, 4, 3, 12, 4, w_hi)
    _fill(im, 3, 4, 13, 5, w_mid)
    _fill(im, 2, 5, 14, 6, w_hi)

    # White clapboard dormer cheek wall (x=3..13, y=6..14)
    _fill(im, 2, 6, 14, 15, w_out)
    _fill(im, 3, 6, 13, 14, w_hi)
    _fill(im, 11, 6, 13, 14, w_mid)

    # Cozy warm-lit 4-pane attic window (x=5..11, y=7..13)
    _fill(im, 5, 7, 11, 13, w_lo)
    _fill(im, 5, 7, 11, 12, yl_mid)
    _fill(im, 5, 7, 11, 8, or_dk)
    _set(im, 6, 9, yl_hi)
    _set(im, 9, 9, yl_hi)
    # Crisp window crossbars
    _fill(im, 7, 7, 9, 12, w_hi)
    _fill(im, 5, 9, 11, 10, w_hi)

    # Grounded dormer sill + shadow apron blending onto roof slope (y=13..15)
    _fill(im, 3, 13, 13, 14, w_hi)
    _fill(im, 2, 14, 14, 15, as_lo)
    _fill(im, 2, 15, 14, 16, as_out)
    return im


def _make_m032_win_timber_2x1() -> Image.Image:
    """32x16 Mid-Century Modern / Pacific Northwest / Craftsman cedar-framed picture window."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    wd_out, cd_lo, cd_mid, cd_hi = rc("wood", 0), rc("cedar", 1), rc("cedar", 3), rc("cedar", 5)
    gl_dk, gl_mid, gl_hi, gl_sp = rc("glass", 1), rc("glass", 3), rc("glass", 5), rc("glass", 6)
    cr_mid, yl_mid = rc("cream", 4), rc("yellow", 4)

    # Heavy overhanging cedar lintel beam (y=0..3)
    _fill(im, 1, 0, 31, 1, wd_out)
    _fill(im, 1, 1, 31, 2, cd_hi)
    _fill(im, 1, 2, 31, 3, cd_mid)
    _fill(im, 1, 3, 31, 4, wd_out)

    # Outer cedar surround frame (x=1..31, y=4..14)
    _fill(im, 1, 4, 31, 15, wd_out)
    _fill(im, 2, 4, 30, 14, cd_mid)
    _fill(im, 2, 4, 3, 14, cd_hi)
    _fill(im, 29, 4, 30, 14, cd_lo)

    # 3 expansive modern picture panes with warm interior hint + diagonal sky glints
    for px0, px1, warm in ((3, 10, False), (12, 20, True), (22, 29, False)):
        _fill(im, px0, 4, px1, 13, gl_mid)
        _fill(im, px0, 4, px1, 6, gl_dk)
        if warm:
            _fill(im, px0 + 1, 8, px1 - 1, 13, cr_mid)
            _fill(im, px0 + 2, 9, px1 - 2, 12, yl_mid)
        else:
            _set(im, px0 + 1, 7, gl_sp)
            _set(im, px0 + 2, 8, gl_hi)
            _set(im, px0 + 4, 10, gl_hi)

    # Two structural vertical cedar mullions (x=10..12 and x=20..22)
    for mx in (10, 20):
        _fill(im, mx, 4, mx + 2, 14, cd_lo)
        _fill(im, mx, 4, mx + 1, 14, cd_hi)

    # Projecting cedar sill & cast shadow at y=13..15
    _fill(im, 1, 13, 31, 14, cd_hi)
    _fill(im, 1, 14, 31, 15, cd_lo)
    _fill(im, 2, 15, 30, 16, wd_out)
    return im


def _make_m032_prop_picket_mailbox_2x1() -> Image.Image:
    """32x16 grounded white picket fence + trimmed green hedge + American roadside mailbox with red flag."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    w_out, w_lo, w_mid, w_hi = rc("coolwhite", 0), rc("coolwhite", 2), rc("white", 4), rc("white", 6)
    fg_out, fg_dk, fg_mid, fg_hi = rc("foliage", 0), rc("foliage", 2), rc("foliage", 4), rc("foliage", 5)
    wd_out, cd_lo, cd_mid, cd_hi = rc("wood", 0), rc("cedar", 1), rc("cedar", 3), rc("cedar", 5)
    bl_out, bl_lo, bl_mid, bl_hi = rc("blue", 0), rc("blue", 2), rc("blue", 3), rc("blue", 5)
    rd_mid, rd_hi = rc("red", 3), rc("red", 4)
    cn_lo, cn_hi = rc("concrete", 1), rc("concrete", 4)

    # Trimmed green suburban lawn hedge behind pickets (x=1..24, y=9..15)
    _fill(im, 1, 9, 24, 15, fg_out)
    _fill(im, 2, 9, 23, 14, fg_dk)
    for hx in range(2, 23, 2):
        _set(im, hx, 9, fg_hi)
        _set(im, hx + 1, 10, fg_mid)
    _fill(im, 2, 11, 23, 14, fg_mid)

    # White horizontal fence rails (y=9..10 and y=12..13)
    _fill(im, 1, 9, 23, 10, w_mid)
    _fill(im, 1, 12, 23, 13, w_mid)

    # Crisp pointed white pickets spaced cleanly (x=2, 5, 8, 11, 14, 17, 20)
    for px0 in (2, 5, 8, 11, 14, 17, 20):
        _set(im, px0, 6, w_out)
        _set(im, px0 + 1, 6, w_out)
        _fill(im, px0, 7, px0 + 2, 14, w_hi)
        _fill(im, px0 + 1, 8, px0 + 2, 14, w_mid)
        _set(im, px0, 7, w_hi)
        _set(im, px0 + 1, 13, w_lo)

    # Cedar mailbox post on right (x=26..29, y=7..15)
    _fill(im, 25, 7, 29, 15, wd_out)
    _fill(im, 26, 7, 28, 14, cd_mid)
    _fill(im, 26, 7, 27, 14, cd_hi)

    # Iconic rounded American arched blue-steel mailbox (x=23..31, y=3..8)
    _fill(im, 24, 2, 30, 3, bl_out)
    _fill(im, 23, 3, 31, 8, bl_out)
    _fill(im, 24, 3, 30, 7, bl_mid)
    _fill(im, 24, 3, 29, 4, bl_hi)
    _fill(im, 23, 4, 25, 7, bl_lo)  # front flap door
    # Bright red raised mail flag on side
    _fill(im, 28, 1, 31, 3, rd_hi)
    _fill(im, 29, 3, 30, 6, rd_mid)

    # Continuous grounded sidewalk/lawn curb strip flush at y=14..15 tying fence + mailbox
    _fill(im, 1, 14, 31, 15, cn_hi)
    _fill(im, 1, 15, 31, 16, cn_lo)
    return im


def _make_m032_prop_porch_swing_2x1() -> Image.Image:
    """32x16 covered American veranda / wrap-around porch bay with columns, railing & porch swing."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    w_out, w_lo, w_mid, w_hi = rc("coolwhite", 0), rc("coolwhite", 2), rc("white", 4), rc("white", 6)
    wd_out, wd_dk, cd_lo, cd_mid, cd_hi = (
        rc("wood", 0), rc("wood", 1), rc("cedar", 1), rc("cedar", 3), rc("cedar", 5),
    )
    st_mid, st_hi = rc("steel", 3), rc("steel", 5)
    sn_out, sn_mid, sn_hi = rc("stone", 0), rc("stone", 3), rc("stone", 5)
    yl_hi = rc("yellow", 5)

    # Top white porch frieze & soffit beam (x=0..32, y=0..2)
    _fill(im, 0, 0, 32, 1, w_out)
    _fill(im, 0, 1, 32, 2, w_hi)
    _fill(im, 0, 2, 32, 3, w_lo)

    # Warm shaded open porch backing (x=1..31, y=3..13)
    _fill(im, 1, 3, 31, 13, wd_dk)

    # Hanging globe porch light at center top (x=15..17, y=2..4)
    _fill(im, 15, 2, 17, 4, yl_hi)
    _set(im, 15, 2, st_mid)

    # Steel chains suspending classic wooden porch swing (x=8 and x=23, y=3..7)
    _fill(im, 8, 3, 9, 7, st_hi)
    _fill(im, 23, 3, 24, 7, st_hi)

    # Wooden slatted porch swing bench (x=7..25, y=6..11)
    _fill(im, 7, 6, 25, 11, wd_out)
    _fill(im, 8, 6, 24, 8, cd_hi)
    _fill(im, 8, 8, 24, 9, cd_lo)
    _fill(im, 8, 9, 24, 10, cd_mid)

    # Left & right white veranda columns (x=0..3 and x=29..32)
    _fill(im, 0, 2, 3, 14, w_out)
    _fill(im, 1, 2, 3, 13, w_hi)
    _fill(im, 29, 2, 32, 14, w_out)
    _fill(im, 29, 2, 31, 13, w_mid)

    # Crisp white porch balustrade & balusters across front (y=9..13)
    _fill(im, 0, 9, 32, 10, w_hi)
    _fill(im, 0, 10, 32, 11, w_lo)
    for bx in range(4, 29, 3):
        _fill(im, bx, 10, bx + 1, 13, w_hi)
    _fill(im, 0, 12, 32, 13, w_mid)

    # Wood porch deck fascia & stone base flush at y=13..15
    _fill(im, 0, 13, 32, 14, sn_hi)
    _fill(im, 0, 14, 32, 15, sn_mid)
    _fill(im, 0, 15, 32, 16, sn_out)
    return im


def build_bespoke_parts() -> list[str]:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    builders = {
        "m032_door_porch_2x1": _make_m032_door_porch_2x1,
        "m032_win_shuttered_1x1": _make_m032_win_shuttered_1x1,
        "m032_win_dormer_1x1": _make_m032_win_dormer_1x1,
        "m032_win_timber_2x1": _make_m032_win_timber_2x1,
        "m032_prop_picket_mailbox_2x1": _make_m032_prop_picket_mailbox_2x1,
        "m032_prop_porch_swing_2x1": _make_m032_prop_porch_swing_2x1,
    }
    created: list[str] = []
    for pid, fn in builders.items():
        im = fn()
        _check_single_component(im, pid)
        save_modern_part(im, PARTS_DIR / f"{pid}.png", check_dark0=True)
        created.append(pid)
    return created


# ---------------------------------------------------------------------------
# Reusable Stamp Macro Builders
# ---------------------------------------------------------------------------

def sloped_roof(prefix: str, x: int, y: int, w: int, rows: int) -> list[dict[str, Any]]:
    """Sloped 3/4 roof span with >= 2 rows (ridge + optional slope rows + eave)."""
    assert rows >= 2, f"Sloped roof must have >= 2 rows, got {rows}"
    out: list[dict[str, Any]] = [
        {
            "macro": "wall_span", "x": x, "y": y, "w": w,
            "left": f"{prefix}_ridge_l", "mids": [f"{prefix}_ridge_m"], "right": f"{prefix}_ridge_r",
        },
    ]
    for ry in range(y + 1, y + rows - 1):
        out.append({
            "macro": "wall_span", "x": x, "y": ry, "w": w,
            "left": f"{prefix}_slope_l",
            "mids": [f"{prefix}_slope_mA", f"{prefix}_slope_mB"],
            "right": f"{prefix}_slope_r",
        })
    out.append({
        "macro": "wall_span", "x": x, "y": y + rows - 1, "w": w,
        "left": f"{prefix}_eave_l", "mids": [f"{prefix}_eave_m"], "right": f"{prefix}_eave_r",
    })
    return out


def flat_deck(prefix: str, x: int, y: int, w: int, h: int) -> list[dict[str, Any]]:
    """Flat 3/4 parapet roof deck with >= 2 rows."""
    assert h >= 2, f"Flat deck must have >= 2 rows, got {h}"
    return [{
        "macro": "deck_9slice", "x": x, "y": y, "w": w, "h": h,
        "nw": f"{prefix}_nw", "n": f"{prefix}_n", "ne": f"{prefix}_ne",
        "w_edge": f"{prefix}_w", "center": [f"{prefix}_cA", f"{prefix}_cB"], "e_edge": f"{prefix}_e",
        "sw": f"{prefix}_sw", "s": f"{prefix}_s", "se": f"{prefix}_se",
    }]


def wall_rows(prefix: str, x: int, y_start: int, y_end_excl: int, w: int, *, ground_floor: bool = False) -> list[dict[str, Any]]:
    """Wall block from y_start to y_end_excl - 1; bottom row uses gf_* if ground_floor=True."""
    out: list[dict[str, Any]] = []
    for ry in range(y_start, y_end_excl):
        if ground_floor and ry == y_end_excl - 1:
            out.append({
                "macro": "wall_span", "x": x, "y": ry, "w": w,
                "left": f"{prefix}_gf_l", "mids": [f"{prefix}_gf_m"], "right": f"{prefix}_gf_r",
            })
        else:
            out.append({
                "macro": "wall_span", "x": x, "y": ry, "w": w,
                "left": f"{prefix}_l", "mids": [f"{prefix}_mA", f"{prefix}_mB"], "right": f"{prefix}_r",
            })
    return out


def p(part: str, x: int, y: int) -> dict[str, Any]:
    return {"part": part, "x": x, "y": y}


# ---------------------------------------------------------------------------
# 20 Distinct American Suburban Houses & Residential Neighborhoods
# ---------------------------------------------------------------------------

def build_specs() -> list[dict[str, Any]]:
    return [
        # 01. Classic white-clapboard colonial 2F house with front porch (8x6)
        {
            "id": "m032_01_colonial_clapboard",
            "nameKo": "화이트 클랩보드 콜로니얼 주택",
            "nameEn": "Classic White-Clapboard Colonial 2F House",
            "category": "residential",
            "style": "us_suburban",
            "interior": "house",
            "width": 8,
            "height": 6,
            "doorEvents": [{"x": 3, "y": 5, "w": 2, "h": 1}],
            "tags": ["콜로니얼", "클랩보드", "목조주택", "현관포치", "colonial", "clapboard", "suburban-house", "porch"],
            "stamps": [
                *sloped_roof("us_roof_shingle", 0, 0, 8, 3),
                *wall_rows("us_wall_clapboard", 0, 3, 6, 8, ground_floor=True),
                # Solid roof slope dormers + brick chimney
                p("m032_win_dormer_1x1", 2, 1),
                p("m032_win_dormer_1x1", 4, 1),
                p("us_prop_chimney", 6, 1),
                # Symmetric 2F colonial shuttered & sash windows
                p("m032_win_shuttered_1x1", 1, 3),
                p("us_win_sash_lit", 3, 3),
                p("us_win_sash", 4, 3),
                p("m032_win_shuttered_1x1", 6, 3),
                # 1F centered covered portico + flanking shuttered parlor windows
                p("m032_win_shuttered_1x1", 1, 5),
                p("m032_door_porch_2x1", 3, 5),
                p("m032_win_shuttered_1x1", 6, 5),
            ],
        },

        # 02. Suburban house with attached 2-car garage (11x7)
        {
            "id": "m032_02_attached_garage_home",
            "nameKo": "2대 차고 부착형 교외 주택",
            "nameEn": "Suburban House with Attached 2-Car Garage",
            "category": "residential",
            "style": "us_suburban",
            "interior": "house",
            "width": 11,
            "height": 7,
            "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}],
            "tags": ["차고주택", "교외주택", "단독주택", "attached-garage", "two-car-garage", "suburban-home"],
            "stamps": [
                # Main 2F clapboard house on left (x=0..4, y=0..6) with generous 3-row shingle roof
                *sloped_roof("us_roof_shingle", 0, 0, 5, 3),
                *wall_rows("us_wall_clapboard", 0, 3, 7, 5, ground_floor=True),
                # Attached 1.5F 2-car garage wing on right (x=5..10, y=2..6)
                *sloped_roof("us_roof_shingle", 5, 2, 6, 2),
                *wall_rows("us_wall_clapboard", 5, 4, 7, 6, ground_floor=True),
                # Chimney + dormer on main roof slope
                p("us_prop_chimney", 1, 1),
                p("m032_win_dormer_1x1", 3, 1),
                # Main 2F bedroom windows aligned cleanly with garage bonus room at y=4
                p("m032_win_shuttered_1x1", 1, 4),
                p("us_win_sash_lit", 3, 4),
                # Main 1F covered front porch + parlor window
                p("m032_door_porch_2x1", 1, 6),
                p("us_win_sash", 3, 6),
                # Attached garage wing: bonus room window above + twin sectional garage doors
                p("us_win_sash_lit", 7, 4),
                p("us_win_garage_2x1", 6, 6),
                p("us_win_garage_2x1", 8, 6),
            ],
        },

        # 03. Cape Cod shingle cottage (7x5)
        {
            "id": "m032_03_cape_cod_cottage",
            "nameKo": "케이프코드 슁글 코티지",
            "nameEn": "Cape Cod Shingle Cottage",
            "category": "residential",
            "style": "us_suburban",
            "interior": "house",
            "width": 7,
            "height": 5,
            "doorEvents": [{"x": 3, "y": 4, "w": 1, "h": 1}],
            "tags": ["케이프코드", "코티지", "슁글지붕", "소형주택", "cape-cod", "shingle-cottage", "cottage"],
            "stamps": [
                *sloped_roof("us_roof_shingle", 0, 0, 7, 3),
                *wall_rows("us_wall_clapboard", 0, 3, 5, 7, ground_floor=True),
                # Signature Cape Cod twin attic dormers flanking central brick chimney
                p("m032_win_dormer_1x1", 1, 1),
                p("us_prop_chimney", 3, 1),
                p("m032_win_dormer_1x1", 5, 1),
                # Cozy 1F centered red porch door + shuttered cottage windows
                p("m032_win_shuttered_1x1", 1, 4),
                p("us_door_porch_1x1", 3, 4),
                p("m032_win_shuttered_1x1", 5, 4),
            ],
        },

        # 04. Blue coastal New England house (8x6)
        {
            "id": "m032_04_new_england_blue",
            "nameKo": "뉴잉글랜드 블루 해안 주택",
            "nameEn": "Blue Coastal New England House",
            "category": "residential",
            "style": "us_suburban",
            "interior": "house",
            "width": 8,
            "height": 6,
            "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
            "tags": ["뉴잉글랜드", "해안주택", "블루사이딩", "슬레이트지붕", "new-england", "coastal-house", "blue-siding"],
            "stamps": [
                *sloped_roof("us_roof_slate", 0, 0, 8, 3),
                *wall_rows("us_wall_suburb_blue", 0, 3, 6, 8, ground_floor=True),
                # Slate roof chimney + twin dormers
                p("us_prop_chimney", 1, 1),
                p("m032_win_dormer_1x1", 3, 1),
                p("m032_win_dormer_1x1", 5, 1),
                # 2F projecting bay + crisp sash windows
                p("us_win_sash", 1, 3),
                p("us_win_bay_2x1", 3, 3),
                p("us_win_sash_lit", 6, 3),
                # 1F front portico + veranda porch swing + shuttered side window
                p("m032_door_porch_2x1", 1, 5),
                p("m032_prop_porch_swing_2x1", 3, 5),
                p("m032_win_shuttered_1x1", 6, 5),
            ],
        },

        # 05. Midwest craftsman bungalow (8x6)
        {
            "id": "m032_05_craftsman_bungalow",
            "nameKo": "중서부 크래프츠맨 방갈로",
            "nameEn": "Midwest Craftsman Bungalow",
            "category": "residential",
            "style": "us_suburban",
            "interior": "house",
            "width": 8,
            "height": 6,
            "doorEvents": [{"x": 3, "y": 5, "w": 2, "h": 1}],
            "tags": ["크래프츠맨", "방갈로", "중서부", "목조방갈로", "craftsman", "bungalow", "midwest"],
            "stamps": [
                *sloped_roof("us_roof_shingle", 0, 0, 8, 3),
                *wall_rows("gl_wall_sandstone", 0, 3, 4, 8, ground_floor=False),
                *wall_rows("us_wall_brownstone", 0, 4, 6, 8, ground_floor=True),
                # Centered Craftsman attic dormer + brick fireplace chimney
                p("m032_win_dormer_1x1", 3, 1),
                p("us_prop_chimney", 6, 1),
                # Upper gable cedar timber window
                p("m032_win_timber_2x1", 3, 3),
                # Broad front Craftsman veranda, central portico & warm timber picture window
                p("m032_prop_porch_swing_2x1", 1, 5),
                p("m032_door_porch_2x1", 3, 5),
                p("m032_win_timber_2x1", 5, 5),
            ],
        },

        # 06. California mid-century modern flat-roof house (9x6)
        {
            "id": "m032_06_midcentury_modern",
            "nameKo": "캘리포니아 미드센추리 모던 주택",
            "nameEn": "California Mid-Century Modern Flat-Roof House",
            "category": "residential",
            "style": "us_suburban",
            "interior": "house",
            "width": 9,
            "height": 6,
            "doorEvents": [{"x": 1, "y": 5, "w": 1, "h": 1}],
            "tags": ["미드센추리", "캘리포니아", "평지붕", "모던주택", "mid-century-modern", "california", "flat-roof"],
            "stamps": [
                *flat_deck("us_deck_conc", 0, 0, 9, 3),
                *wall_rows("gl_wall_civic_white", 0, 3, 6, 9, ground_floor=True),
                # Grounded rooftop skylight & solar panel inside flat concrete roof deck
                p("us_prop_skylight_2x1", 2, 1),
                p("gl_prop_solar_2x1", 5, 1),
                # Signature Eichler clerestory ribbon band
                p("us_win_ribbon", 1, 3),
                p("us_win_ribbon", 2, 3),
                p("us_win_ribbon", 3, 3),
                p("us_win_ribbon", 4, 3),
                p("us_win_ribbon", 5, 3),
                p("us_win_ribbon", 6, 3),
                p("us_win_ribbon", 7, 3),
                # Ground floor: bold red entry door + floor-to-ceiling cedar picture glass + garage
                p("us_door_porch_1x1", 1, 5),
                p("m032_win_timber_2x1", 2, 5),
                p("m032_win_timber_2x1", 4, 5),
                p("us_win_garage_2x1", 6, 5),
            ],
        },

        # 07. Split-level suburban home (10x7)
        {
            "id": "m032_07_split_level_home",
            "nameKo": "스플릿레벨 복층 교외 주택",
            "nameEn": "Split-Level Suburban Home",
            "category": "residential",
            "style": "us_suburban",
            "interior": "house",
            "width": 10,
            "height": 7,
            "doorEvents": [{"x": 5, "y": 6, "w": 2, "h": 1}],
            "tags": ["스플릿레벨", "교외주택", "복층주택", "split-level", "suburban-home"],
            "stamps": [
                # Left upper sleeping wing over tuck-under garage (x=0..4, y=0..6)
                *sloped_roof("us_roof_shingle", 0, 0, 5, 3),
                *wall_rows("us_wall_suburb_blue", 0, 3, 5, 5, ground_floor=False),
                *wall_rows("us_wall_brownstone", 0, 5, 7, 5, ground_floor=True),
                # Right half-stepped main living wing (x=5..9, y=1..6)
                *sloped_roof("us_roof_shingle", 5, 1, 5, 2),
                *wall_rows("us_wall_suburb_blue", 5, 3, 7, 5, ground_floor=True),
                # Solid-roof brick chimney on upper wing slope
                p("us_prop_chimney", 3, 1),
                # Left upper bedrooms (y=4) + lower tuck-under garage & den window (y=6)
                p("m032_win_shuttered_1x1", 1, 4),
                p("us_win_sash_lit", 3, 4),
                p("us_win_garage_2x1", 1, 6),
                p("us_win_sash", 3, 6),
                # Right mid-level picture bay + front portico + picket fence mailbox
                p("us_win_bay_2x1", 6, 4),
                p("m032_door_porch_2x1", 5, 6),
                p("m032_prop_picket_mailbox_2x1", 7, 6),
            ],
        },

        # 08. Brick-and-siding family house (9x6)
        {
            "id": "m032_08_brick_siding_family",
            "nameKo": "벽돌·사이딩 혼합 가족 주택",
            "nameEn": "Brick-and-Siding Family House",
            "category": "residential",
            "style": "us_suburban",
            "interior": "house",
            "width": 9,
            "height": 6,
            "doorEvents": [{"x": 3, "y": 5, "w": 2, "h": 1}],
            "tags": ["벽돌주택", "사이딩", "가족주택", "brick-and-siding", "family-house", "suburban"],
            "stamps": [
                *sloped_roof("us_roof_slate", 0, 0, 9, 3),
                *wall_rows("us_wall_clapboard", 0, 3, 4, 9, ground_floor=False),
                *wall_rows("us_wall_brownstone", 0, 4, 6, 9, ground_floor=True),
                # Slate roof chimney + centered attic dormer
                p("us_prop_chimney", 1, 1),
                p("m032_win_dormer_1x1", 4, 1),
                # 2F clapboard upper story windows
                p("m032_win_shuttered_1x1", 1, 3),
                p("us_win_sash_lit", 3, 3),
                p("us_win_sash", 5, 3),
                p("m032_win_shuttered_1x1", 7, 3),
                # 1F brick ground story: bay window, covered porch entry, integrated garage
                p("us_win_bay_2x1", 1, 5),
                p("m032_door_porch_2x1", 3, 5),
                p("us_win_garage_2x1", 6, 5),
            ],
        },

        # 09. Red-roof country farmhouse (9x6)
        {
            "id": "m032_09_country_farmhouse",
            "nameKo": "붉은 지붕 컨트리 팜하우스",
            "nameEn": "Red-Roof Country Farmhouse",
            "category": "residential",
            "style": "us_suburban",
            "interior": "house",
            "width": 9,
            "height": 6,
            "doorEvents": [{"x": 3, "y": 5, "w": 2, "h": 1}],
            "tags": ["팜하우스", "붉은지붕", "컨트리주택", "전원주택", "farmhouse", "red-roof", "country-home"],
            "stamps": [
                *sloped_roof("us_roof_red", 0, 0, 9, 3),
                *wall_rows("us_wall_clapboard", 0, 3, 6, 9, ground_floor=True),
                # Twin dormers + brick chimney on crisp red shingle roof
                p("m032_win_dormer_1x1", 2, 1),
                p("m032_win_dormer_1x1", 5, 1),
                p("us_prop_chimney", 7, 1),
                # 2F farmhouse sash & shuttered windows
                p("m032_win_shuttered_1x1", 1, 3),
                p("us_win_sash_lit", 4, 3),
                p("m032_win_shuttered_1x1", 7, 3),
                # 1F veranda swing + front farmhouse portico + picket fence & mailbox
                p("m032_prop_porch_swing_2x1", 1, 5),
                p("m032_door_porch_2x1", 3, 5),
                p("m032_prop_picket_mailbox_2x1", 6, 5),
            ],
        },

        # 10. Southern wrap-around porch home (10x7)
        {
            "id": "m032_10_southern_wrap_porch",
            "nameKo": "남부 랩어라운드 포치 저택",
            "nameEn": "Southern Wrap-Around Porch Home",
            "category": "residential",
            "style": "us_suburban",
            "interior": "house",
            "width": 10,
            "height": 7,
            "doorEvents": [{"x": 4, "y": 6, "w": 2, "h": 1}],
            "tags": ["남부주택", "랩어라운드포치", "베란다저택", "southern-home", "wrap-around-porch", "veranda"],
            "stamps": [
                *sloped_roof("us_roof_slate", 0, 0, 10, 3),
                *wall_rows("gl_wall_civic_white", 0, 3, 5, 10, ground_floor=False),
                *wall_rows("us_wall_clapboard", 0, 5, 7, 10, ground_floor=True),
                # Symmetrical twin end chimneys + twin slate roof dormers
                p("us_prop_chimney", 1, 1),
                p("m032_win_dormer_1x1", 3, 1),
                p("m032_win_dormer_1x1", 6, 1),
                p("us_prop_chimney", 8, 1),
                # 2F stately arched & shuttered Southern windows
                p("m032_win_shuttered_1x1", 1, 3),
                p("us_win_arched", 3, 3),
                p("us_win_arched", 6, 3),
                p("m032_win_shuttered_1x1", 8, 3),
                # Green sun awnings sheltering left & right wrap-around porch bays
                p("us_awning_green_2x1", 1, 5),
                p("us_awning_green_2x1", 7, 5),
                # Full-facade wrap-around veranda with twin porch swings & grand central portico
                p("m032_prop_porch_swing_2x1", 1, 6),
                p("m032_door_porch_2x1", 4, 6),
                p("m032_prop_porch_swing_2x1", 7, 6),
            ],
        },

        # 11. Tudor-accent suburban villa (9x8)
        {
            "id": "m032_11_tudor_suburban_villa",
            "nameKo": "튜더 양식 교외 빌라",
            "nameEn": "Tudor-Accent Suburban Villa",
            "category": "residential",
            "style": "us_suburban",
            "interior": "house",
            "width": 9,
            "height": 8,
            "doorEvents": [{"x": 2, "y": 7, "w": 2, "h": 1}],
            "tags": ["튜더", "교외빌라", "아치창", "벽돌빌라", "tudor", "suburban-villa", "tudor-revival"],
            "stamps": [
                # Left taller 2.5F Tudor main volume (x=0..5, y=0..7)
                *sloped_roof("us_roof_slate", 0, 0, 6, 3),
                *wall_rows("gl_wall_sandstone", 0, 3, 6, 6, ground_floor=False),
                *wall_rows("us_wall_brownstone", 0, 6, 8, 6, ground_floor=True),
                # Right stepped gable wing (x=6..8, y=1..7)
                *sloped_roof("us_roof_slate", 6, 1, 3, 3),
                *wall_rows("gl_wall_sandstone", 6, 4, 6, 3, ground_floor=False),
                *wall_rows("us_wall_brownstone", 6, 6, 8, 3, ground_floor=True),
                # Tall Tudor chimney + roof dormer
                p("us_prop_chimney", 1, 1),
                p("m032_win_dormer_1x1", 3, 1),
                # Upper arched & timber-mullion Tudor casements
                p("us_win_arched", 1, 3),
                p("m032_win_timber_2x1", 3, 3),
                p("us_win_arched", 7, 4),
                # Mid-story warm parlor windows
                p("us_win_sash_lit", 1, 5),
                p("us_win_sash", 4, 5),
                # Ground floor stone-arched stoop doorway + right cedar bay window
                p("us_door_stoop_2x1", 2, 7),
                p("m032_win_timber_2x1", 6, 7),
            ],
        },

        # 12. Duplex suburban rental (10x6)
        {
            "id": "m032_12_duplex_suburban",
            "nameKo": "교외 듀플렉스 임대주택",
            "nameEn": "Suburban Duplex Rental Home",
            "category": "residential",
            "style": "us_suburban",
            "interior": "house",
            "width": 10,
            "height": 6,
            "doorEvents": [{"x": 2, "y": 5, "w": 1, "h": 1}, {"x": 7, "y": 5, "w": 1, "h": 1}],
            "tags": ["듀플렉스", "임대주택", "다가구", "교외연립", "duplex", "suburban-rental"],
            "stamps": [
                *sloped_roof("us_roof_shingle", 0, 0, 10, 3),
                *wall_rows("us_wall_suburb_blue", 0, 3, 6, 10, ground_floor=True),
                # Twin mirrored unit chimneys + shared roof TV antenna
                p("us_prop_chimney", 2, 1),
                p("us_prop_antenna", 5, 1),
                p("us_prop_chimney", 7, 1),
                # Mirrored 2F unit windows
                p("m032_win_shuttered_1x1", 1, 3),
                p("us_win_sash_lit", 3, 3),
                p("us_win_sash", 6, 3),
                p("m032_win_shuttered_1x1", 8, 3),
                # Mirrored 1F dual porch doors + twin picket fence mailboxes
                p("us_win_sash", 1, 5),
                p("us_door_porch_1x1", 2, 5),
                p("m032_prop_picket_mailbox_2x1", 3, 5),
                p("m032_prop_picket_mailbox_2x1", 5, 5),
                p("us_door_porch_1x1", 7, 5),
                p("us_win_sash_lit", 8, 5),
            ],
        },

        # 13. Corner bay-window clapboard house (8x6)
        {
            "id": "m032_13_corner_bay_clapboard",
            "nameKo": "코너 베이윈도우 목조주택",
            "nameEn": "Corner Bay-Window Clapboard House",
            "category": "residential",
            "style": "us_suburban",
            "interior": "house",
            "width": 8,
            "height": 6,
            "doorEvents": [{"x": 4, "y": 5, "w": 2, "h": 1}],
            "tags": ["베이윈도우", "코너주택", "클랩보드", "bay-window", "corner-house", "clapboard"],
            "stamps": [
                *sloped_roof("us_roof_red", 0, 0, 8, 3),
                *wall_rows("us_wall_clapboard", 0, 3, 6, 8, ground_floor=True),
                # Red roof dormer + right brick chimney
                p("m032_win_dormer_1x1", 2, 1),
                p("us_prop_chimney", 6, 1),
                # 2F projecting corner bay + lit study + shuttered bedroom
                p("us_win_bay_2x1", 1, 3),
                p("us_win_sash_lit", 4, 3),
                p("m032_win_shuttered_1x1", 6, 3),
                # 1F stacked corner bay window + covered front porch entry + side sash
                p("us_win_bay_2x1", 1, 5),
                p("m032_door_porch_2x1", 4, 5),
                p("us_win_sash", 6, 5),
            ],
        },

        # 14. Modern Pacific Northwest timber-glass home (9x7)
        {
            "id": "m032_14_pnw_timber_glass",
            "nameKo": "태평양 북서부 목재·유리 모던 주택",
            "nameEn": "Modern Pacific Northwest Timber-Glass Home",
            "category": "residential",
            "style": "us_suburban",
            "interior": "house",
            "width": 9,
            "height": 7,
            "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}],
            "tags": ["북서부", "목재유리주택", "시애틀", "모던주택", "pacific-northwest", "timber-glass", "modern-home"],
            "stamps": [
                # Left 2F main steel-roofed cedar-glass volume (x=0..4, y=0..6)
                *sloped_roof("gl_roof_steel", 0, 0, 5, 3),
                *wall_rows("us_wall_glass", 0, 3, 5, 5, ground_floor=False),
                *wall_rows("gl_wall_sandstone", 0, 5, 7, 5, ground_floor=True),
                # Right stepped studio/garage wing (x=5..8, y=1..6)
                *sloped_roof("gl_roof_steel", 5, 1, 4, 2),
                *wall_rows("us_wall_glass", 5, 3, 5, 4, ground_floor=False),
                *wall_rows("us_wall_brownstone", 5, 5, 7, 4, ground_floor=True),
                # Solid roof skylight on steel slope
                p("us_prop_skylight_2x1", 1, 1),
                # Upper timber-framed panoramic glass & ribbon windows
                p("m032_win_timber_2x1", 1, 3),
                p("us_win_ribbon", 3, 3),
                p("m032_win_timber_2x1", 6, 3),
                # Ground floor: covered porch entry + cedar dining glass (cleanly inside left wing) + garage bay
                p("m032_door_porch_2x1", 1, 6),
                p("m032_win_timber_2x1", 3, 6),
                p("us_win_garage_2x1", 6, 6),
            ],
        },

        # 15. Solar-roof eco suburb house (8x6)
        {
            "id": "m032_15_solar_eco_suburb",
            "nameKo": "태양광 에코 교외 주택",
            "nameEn": "Solar-Roof Eco Suburb House",
            "category": "residential",
            "style": "us_suburban",
            "interior": "house",
            "width": 8,
            "height": 6,
            "doorEvents": [{"x": 1, "y": 5, "w": 1, "h": 1}],
            "tags": ["태양광", "에코주택", "친환경", "solar-roof", "eco-house", "suburban"],
            "stamps": [
                *sloped_roof("gl_roof_steel", 0, 0, 8, 3),
                *wall_rows("gl_wall_civic_white", 0, 3, 4, 8, ground_floor=False),
                *wall_rows("us_wall_suburb_blue", 0, 4, 6, 8, ground_floor=True),
                # Twin solar arrays grounded squarely on solid steel slope cells
                p("gl_prop_solar_2x1", 1, 1),
                p("gl_prop_solar_2x1", 5, 1),
                # 2F passive-solar glazing
                p("m032_win_timber_2x1", 1, 3),
                p("us_win_ribbon", 4, 3),
                p("us_win_sash_lit", 6, 3),
                # 1F front entry + white picket mailbox + EV garage
                p("us_door_porch_1x1", 1, 5),
                p("m032_prop_picket_mailbox_2x1", 2, 5),
                p("us_win_garage_2x1", 5, 5),
            ],
        },

        # 16. Townhouse triplex row (12x8)
        {
            "id": "m032_16_townhouse_triplex",
            "nameKo": "교외 3세대 타운하우스 연립",
            "nameEn": "Suburban Townhouse Triplex Row",
            "category": "residential",
            "style": "us_suburban",
            "interior": "house",
            "width": 12,
            "height": 8,
            "doorEvents": [
                {"x": 1, "y": 7, "w": 1, "h": 1},
                {"x": 5, "y": 7, "w": 1, "h": 1},
                {"x": 9, "y": 7, "w": 1, "h": 1},
            ],
            "tags": ["타운하우스", "트리플렉스", "연립주택", "townhouse", "triplex", "rowhouse"],
            "stamps": [
                *sloped_roof("us_roof_slate", 0, 0, 12, 3),
                # Three distinct adjacent unit facades (brownstone, white clapboard, coastal blue)
                *wall_rows("us_wall_brownstone", 0, 3, 8, 4, ground_floor=True),
                *wall_rows("us_wall_clapboard", 4, 3, 8, 4, ground_floor=True),
                *wall_rows("us_wall_suburb_blue", 8, 3, 8, 4, ground_floor=True),
                # 3 roof dormers + 2 party-wall chimneys grounded on solid slope row
                p("m032_win_dormer_1x1", 1, 1),
                p("us_prop_chimney", 3, 1),
                p("m032_win_dormer_1x1", 5, 1),
                p("us_prop_chimney", 7, 1),
                p("m032_win_dormer_1x1", 9, 1),
                # 3F bedrooms across all 3 townhouse units
                p("m032_win_shuttered_1x1", 1, 3),
                p("us_win_sash", 2, 3),
                p("us_win_sash_lit", 5, 3),
                p("m032_win_shuttered_1x1", 6, 3),
                p("m032_win_shuttered_1x1", 9, 3),
                p("us_win_sash_lit", 10, 3),
                # 2F rhythmic projecting bay windows
                p("us_win_bay_2x1", 1, 5),
                p("us_win_bay_2x1", 5, 5),
                p("us_win_bay_2x1", 9, 5),
                # 1F three individual front porch doors + parlor windows
                p("us_door_porch_1x1", 1, 7),
                p("us_win_sash_lit", 2, 7),
                p("us_door_porch_1x1", 5, 7),
                p("us_win_sash", 6, 7),
                p("us_door_porch_1x1", 9, 7),
                p("us_win_sash_lit", 10, 7),
            ],
        },

        # 17. Lakeside cabin-modern house (8x6)
        {
            "id": "m032_17_lakeside_cabin_modern",
            "nameKo": "호숫가 모던 캐빈 하우스",
            "nameEn": "Lakeside Cabin-Modern House",
            "category": "residential",
            "style": "us_suburban",
            "interior": "house",
            "width": 8,
            "height": 6,
            "doorEvents": [{"x": 3, "y": 5, "w": 2, "h": 1}],
            "tags": ["호숫가주택", "캐빈", "별장", "목조캐빈", "lakeside", "cabin-modern", "lake-house"],
            "stamps": [
                *sloped_roof("gl_roof_terra", 0, 0, 8, 3),
                *wall_rows("gl_wall_sandstone", 0, 3, 5, 8, ground_floor=False),
                *wall_rows("us_wall_brownstone", 0, 5, 6, 8, ground_floor=True),
                # Warm cedar-terracotta roof skylight + stone fireplace chimney
                p("us_prop_skylight_2x1", 2, 1),
                p("us_prop_chimney", 6, 1),
                # 2F twin panoramic timber lake-view windows
                p("m032_win_timber_2x1", 1, 3),
                p("m032_win_timber_2x1", 5, 3),
                # 1F lakeside porch swing + covered portico + cedar deck window
                p("m032_prop_porch_swing_2x1", 1, 5),
                p("m032_door_porch_2x1", 3, 5),
                p("m032_win_timber_2x1", 5, 5),
            ],
        },

        # 18. Cul-de-sac L-wing family residence (11x7)
        {
            "id": "m032_18_culdesac_lwing",
            "nameKo": "컬드삭 L자형 가족 주택",
            "nameEn": "Cul-de-Sac L-Wing Family Residence",
            "category": "residential",
            "style": "us_suburban",
            "interior": "house",
            "width": 11,
            "height": 7,
            "doorEvents": [{"x": 6, "y": 6, "w": 2, "h": 1}],
            "tags": ["컬드삭", "L자주택", "가족주택", "교외주택", "cul-de-sac", "l-wing", "family-residence"],
            "stamps": [
                # Left forward-projecting 1.5F garage & den wing (x=0..4, y=1..6)
                *sloped_roof("us_roof_shingle", 0, 1, 5, 2),
                *wall_rows("us_wall_clapboard", 0, 3, 7, 5, ground_floor=True),
                # Right taller 2F main residential wing (x=5..10, y=0..6)
                *sloped_roof("us_roof_shingle", 5, 0, 6, 3),
                *wall_rows("us_wall_clapboard", 5, 3, 7, 6, ground_floor=True),
                # Main roof dormer + right chimney
                p("m032_win_dormer_1x1", 7, 1),
                p("us_prop_chimney", 9, 1),
                # Left wing upper windows (y=4) + 1F garage & picket mailbox (y=6)
                p("m032_win_shuttered_1x1", 1, 4),
                p("us_win_sash", 3, 4),
                p("us_win_garage_2x1", 1, 6),
                p("m032_prop_picket_mailbox_2x1", 3, 6),
                # Right main 2F bay + shuttered window (y=4), 1F front portico + parlor window (y=6)
                p("us_win_bay_2x1", 6, 4),
                p("m032_win_shuttered_1x1", 9, 4),
                p("m032_door_porch_2x1", 6, 6),
                p("m032_win_shuttered_1x1", 9, 6),
            ],
        },

        # 19. White-picket-trim cottage (6x5)
        {
            "id": "m032_19_white_picket_cottage",
            "nameKo": "하얀 울타리 정원 코티지",
            "nameEn": "White-Picket-Trim Cottage",
            "category": "residential",
            "style": "us_suburban",
            "interior": "house",
            "width": 6,
            "height": 5,
            "doorEvents": [{"x": 1, "y": 4, "w": 1, "h": 1}],
            "tags": ["화이트피켓", "울타리코티지", "소형주택", "정원주택", "white-picket", "cottage", "storybook"],
            "stamps": [
                *sloped_roof("gl_roof_teal", 0, 0, 6, 3),
                *wall_rows("us_wall_clapboard", 0, 3, 5, 6, ground_floor=True),
                # Storybook teal roof dormer + brick chimney
                p("m032_win_dormer_1x1", 2, 1),
                p("us_prop_chimney", 4, 1),
                # Cozy 1F porch entry + white picket fence & roadside mailbox + shuttered window
                p("us_door_porch_1x1", 1, 4),
                p("m032_prop_picket_mailbox_2x1", 2, 4),
                p("m032_win_shuttered_1x1", 4, 4),
            ],
        },

        # 20. Grand suburban estate home (12x9)
        {
            "id": "m032_20_grand_suburban_estate",
            "nameKo": "그랜드 교외 저택",
            "nameEn": "Grand Suburban Estate Home",
            "category": "residential",
            "style": "us_suburban",
            "interior": "house",
            "width": 12,
            "height": 9,
            "doorEvents": [{"x": 5, "y": 8, "w": 2, "h": 1}],
            "tags": ["대저택", "교외저택", "조지안", "고급주택", "grand-estate", "suburban-mansion", "georgian"],
            "stamps": [
                # Central 3F brick Georgian estate core (x=3..8, y=0..8) with majestic 4-row slate roof
                *sloped_roof("us_roof_slate", 3, 0, 6, 4),
                *wall_rows("us_wall_brownstone", 3, 4, 9, 6, ground_floor=True),
                # Left symmetrical 2F clapboard garage wing (x=0..2, y=2..8)
                *sloped_roof("us_roof_slate", 0, 2, 3, 2),
                *wall_rows("us_wall_clapboard", 0, 4, 9, 3, ground_floor=True),
                # Right symmetrical 2F clapboard conservatory wing (x=9..11, y=2..8)
                *sloped_roof("us_roof_slate", 9, 2, 3, 2),
                *wall_rows("us_wall_clapboard", 9, 4, 9, 3, ground_floor=True),
                # Symmetrical twin brick chimneys + centered slate roof skylight on upper slope
                p("us_prop_chimney", 4, 1),
                p("us_prop_skylight_2x1", 5, 1),
                p("us_prop_chimney", 7, 1),
                # Core 3F arched clerestory & central bay (y=4)
                p("us_win_arched", 4, 4),
                p("us_win_bay_2x1", 5, 4),
                p("us_win_arched", 7, 4),
                # Core 2F shuttered & warmly lit Georgian sash array (y=6)
                p("m032_win_shuttered_1x1", 4, 6),
                p("us_win_sash_lit", 5, 6),
                p("us_win_sash_lit", 6, 6),
                p("m032_win_shuttered_1x1", 7, 6),
                # Core 1F grand columned front portico + flanking lit windows (y=8)
                p("us_win_sash_lit", 4, 8),
                p("m032_door_porch_2x1", 5, 8),
                p("us_win_sash_lit", 7, 8),
                # Left wing 2F shuttered bedroom + mid sash + 1F carriage garage (aligned y=4,6,8)
                p("m032_win_shuttered_1x1", 1, 4),
                p("us_win_sash", 1, 6),
                p("us_win_garage_2x1", 1, 8),
                # Right wing 2F shuttered suite + mid sash + 1F garden veranda swing (aligned y=4,6,8)
                p("m032_win_shuttered_1x1", 10, 4),
                p("us_win_sash_lit", 10, 6),
                p("m032_prop_porch_swing_2x1", 9, 8),
            ],
        },
    ]


def main() -> None:
    created_parts = build_bespoke_parts()
    print(f"[{PACK_ID}] Created {len(created_parts)} bespoke parts: {', '.join(created_parts)}")
    specs = build_specs()
    build_modern_pack(PACK_ID, PACK_CODE, REGION, TITLE, specs)


if __name__ == "__main__":
    main()
