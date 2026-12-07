"""Pack m073 (`m073_af_west_markets`) — 20 Distinct West African Colorful Concrete Shops, Tin-Roof Markets & Street Venues.

Region: `af` (Africa — Lagos / Accra / Dakar) · Pack Code: `m073` · Global Modern 2,000 (`modern_city`).

Generates:
  1. 6 bespoke verified 16px modular parts (`m073_*`) in:
       tiledata/modern-city/global2000/packs/m073_af_west_markets/parts/
  2. 20 distinct Lagos / Accra / Dakar West African colorful concrete shops,
     tin-roof markets & street venues (widths 5..13, heights 5..10) compiled to
     true 2-layer RPG Maker tiles + contact sheet + manifest in:
       tiledata/modern-city/global2000/packs/m073_af_west_markets/

Strict guarantees:
  - Locked `fable-city.json` palette (pv=0, av=0, #000000=0px, pixelDiff=0)
  - >= 2 roof rows on every building and wing
  - Grounded props only on solid roof/wall cells, zero floating parts (8-conn gate)
  - Flush bottom-row `doorEvents`, zero opening overlaps

Run:
    PYTHONPATH=harness/building-gen python3 scripts/content/modern-bgen-v2/packs/m073_af_west_markets.py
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

PACK_ID = "m073_af_west_markets"
PACK_CODE = "m073"
REGION = "af"
PACK_TITLE = "아프리카 라고스·아크라 시장·상가 20종"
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
# 6 Bespoke West African (Lagos / Accra / Dakar) Market & Shop Parts (`m073_*`)
# ---------------------------------------------------------------------------

def make_m073_sign_lagos_2x1() -> Image.Image:
    """32x16 Vibrant Lagos/Accra hand-painted yellow-and-emerald commercial fascia signboard."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_lo, st_hi = rc("steel", 1), rc("steel", 5)
    gn_out, gn_dk, gn_md, gn_hi = rc("green", 0), rc("green", 1), rc("green", 3), rc("green", 4)
    yl_md, yl_hi, yl_top = rc("yellow", 3), rc("yellow", 4), rc("yellow", 5)
    rd_md, rd_hi = rc("red", 3), rc("red", 4)
    or_hi = rc("orange", 4)
    cr_hi = rc("cream", 6)

    # Top galvanized steel mounting brackets connected to sign frame
    _fill(im, 5, 1, 7, 3, st_lo)
    _set(im, 5, 1, st_hi)
    _fill(im, 25, 1, 27, 3, st_lo)
    _set(im, 25, 1, st_hi)

    # Painted timber/sheet-metal board housing (x=1..31, y=2..14)
    _fill(im, 1, 2, 31, 14, gn_out)
    _fill(im, 2, 3, 30, 13, yl_hi)
    _fill(im, 2, 3, 30, 4, yl_top)  # sunlit upper bevel

    # Top & bottom vibrant Pan-African emerald/red accent trim stripes
    _fill(im, 2, 3, 12, 5, gn_md)
    _fill(im, 2, 3, 12, 4, gn_hi)
    _fill(im, 2, 12, 30, 13, rd_md)
    _fill(im, 12, 12, 22, 13, gn_md)

    # Left green badge emblem with golden sun/star mark (x=3..10, y=5..11)
    _fill(im, 3, 5, 11, 12, gn_dk)
    _fill(im, 4, 6, 10, 11, gn_md)
    _fill(im, 6, 7, 8, 10, yl_top)
    _fill(im, 5, 8, 9, 9, yl_top)
    _set(im, 7, 8, or_hi)

    # Right bold hand-painted West African commercial block lettering (x=12..29, y=5..11)
    for idx, gx in enumerate((13, 18, 23)):
        ink_col = gn_dk if idx % 2 == 0 else rd_md
        hi_col = gn_md if idx % 2 == 0 else rd_hi
        _fill(im, gx, 5, gx + 4, 6, ink_col)
        _fill(im, gx, 6, gx + 1, 11, ink_col)
        _fill(im, gx + 3, 6, gx + 4, 11, hi_col)
        _fill(im, gx + 1, 8, gx + 3, 9, ink_col)
        if idx == 1:
            _fill(im, gx + 1, 10, gx + 3, 11, rd_hi)
        else:
            _set(im, gx + 2, 6, cr_hi)

    # Underside cast shadow lip
    _fill(im, 2, 14, 30, 15, gn_out)
    return im


def make_m073_sign_barber_1x2() -> Image.Image:
    """16x32 Iconic Accra/Lagos hand-painted vertical street barber/salon/shop blade board."""
    im = Image.new("RGBA", (16, 32), TRANSPARENT)
    st_lo, st_hi = rc("steel", 1), rc("steel", 5)
    rd_out, rd_md, rd_hi = rc("red", 0), rc("red", 3), rc("red", 4)
    yl_md, yl_hi, yl_top = rc("yellow", 3), rc("yellow", 4), rc("yellow", 5)
    gn_dk, gn_md, gn_hi = rc("green", 1), rc("green", 3), rc("green", 4)
    tl_dk, tl_md, tl_hi = rc("teal", 1), rc("teal", 3), rc("teal", 4)
    cr_md, cr_hi = rc("cream", 4), rc("cream", 6)
    dw_md = rc("darkwood", 2)

    # Left wall-mount steel brackets firmly connected to blade frame
    _fill(im, 0, 5, 4, 7, st_lo)
    _fill(im, 0, 5, 4, 6, st_hi)
    _fill(im, 0, 24, 4, 26, st_lo)
    _fill(im, 0, 24, 4, 25, st_hi)

    # Hand-painted timber blade frame (x=3..14, y=1..31)
    _fill(im, 3, 1, 14, 31, rd_out)
    _fill(im, 4, 2, 13, 30, cr_hi)
    _fill(im, 4, 2, 5, 30, yl_top)  # sunlit left bevel

    # Top Pan-African tri-color header stripes (y=2..6)
    _fill(im, 4, 2, 13, 4, rd_hi)
    _fill(im, 4, 4, 13, 5, yl_top)
    _fill(im, 4, 5, 13, 7, gn_md)

    # Center hand-painted teal signboard portrait/emblem panel (y=8..19)
    _fill(im, 5, 8, 12, 19, tl_dk)
    _fill(im, 6, 9, 11, 18, tl_hi)
    # Stylized vintage barber/tailor crest inside panel
    _fill(im, 7, 10, 10, 13, dw_md)
    _fill(im, 7, 11, 10, 14, yl_hi)
    _fill(im, 6, 15, 11, 17, rd_md)
    _set(im, 8, 15, cr_hi)
    _set(im, 7, 10, cr_hi)

    # Lower painted lettering bars on warm yellow field (y=20..29)
    _fill(im, 5, 20, 12, 29, yl_hi)
    for idx, gy in enumerate((21, 24, 27)):
        col = gn_dk if idx % 2 == 0 else rd_md
        _fill(im, 6, gy, 11, gy + 2, col)
        _set(im, 8, gy, cr_md if idx == 1 else yl_top)

    # Crisp emerald footer trim
    _fill(im, 4, 29, 13, 30, gn_hi)
    return im


def make_m073_awning_ankara_2x1() -> Image.Image:
    """32x16 Vibrant West African Ankara/Kente patchwork tarp awning over galvanized poles."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_lo, st_hi = rc("steel", 1), rc("steel", 4)
    yl_dk, yl_md, yl_hi, yl_top = rc("yellow", 1), rc("yellow", 3), rc("yellow", 4), rc("yellow", 5)
    or_dk, or_md, or_hi = rc("orange", 1), rc("orange", 3), rc("orange", 4)
    gn_dk, gn_md, gn_hi = rc("green", 1), rc("green", 3), rc("green", 4)
    tl_dk, tl_md, tl_hi = rc("teal", 1), rc("teal", 3), rc("teal", 4)
    rd_out, rd_hi = rc("red", 0), rc("red", 4)
    cr_hi = rc("cream", 6)

    # Top steel mounting rail
    _fill(im, 1, 2, 31, 4, st_lo)
    _fill(im, 1, 2, 31, 3, st_hi)

    # Ankara/Kente patterned sloped awning (y=4..11)
    for y in range(4, 11):
        for x in range(1, 31):
            panel = ((x - 1) // 5) % 4
            local_x = (x - 1) % 5
            if panel == 0:
                col = yl_top if y == 4 else (yl_hi if y <= 7 else (yl_md if y <= 9 else yl_dk))
            elif panel == 1:
                col = or_hi if y <= 6 else (or_md if y <= 9 else or_dk)
            elif panel == 2:
                col = gn_hi if y <= 6 else (gn_md if y <= 9 else gn_dk)
            else:
                col = tl_hi if y <= 6 else (tl_md if y <= 9 else tl_dk)
            # Crisp geometric wax-print diamond/chevron dots across mid-slope
            if y in (6, 8) and local_x == 2:
                col = cr_hi if panel in (1, 2, 3) else rd_hi
            elif y == 7 and local_x in (1, 3):
                col = yl_top if panel in (2, 3) else gn_hi
            _set(im, x, y, col)

    # Scalloped valance hem + warm dark underside shadow
    _fill(im, 1, 11, 31, 12, rd_out)
    for x in range(1, 31):
        if (x % 4) in (1, 2):
            _set(im, x, 11, yl_hi if (x // 4) % 2 == 0 else rd_hi)
            _set(im, x, 12, rd_out)
        else:
            _set(im, x, 12, st_lo)
    _fill(im, 2, 13, 30, 14, st_lo)
    return im


def make_m073_win_ankara_2x1() -> Image.Image:
    """32x16 Open-front West African market stall window with hanging Ankara cloth bolts & crates."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    cn_out, cn_lo, cn_md, cn_hi = rc("concrete", 0), rc("concrete", 2), rc("concrete", 4), rc("concrete", 6)
    dw_dk, dw_md, dw_hi = rc("darkwood", 2), rc("darkwood", 3), rc("wood", 5)
    rd_md, rd_hi = rc("red", 3), rc("red", 4)
    yl_md, yl_hi, yl_top = rc("yellow", 3), rc("yellow", 4), rc("yellow", 5)
    tl_md, tl_hi = rc("teal", 3), rc("teal", 4)
    or_md, or_hi = rc("orange", 3), rc("orange", 4)
    gn_md, gn_hi = rc("green", 3), rc("green", 4)
    cr_hi = rc("cream", 6)

    # Concrete stall opening frame (x=1..31, y=1..15)
    _fill(im, 1, 1, 31, 15, cn_out)
    _fill(im, 2, 2, 30, 12, dw_dk)

    # Timber display crossbar at top (y=2..3)
    _fill(im, 2, 2, 30, 4, dw_hi)
    _fill(im, 2, 3, 30, 4, dw_md)

    # Center concrete pier dividing fabric bay (left) and produce/goods counter (right)
    _fill(im, 15, 3, 17, 12, cn_lo)
    _fill(im, 15, 3, 16, 12, cn_hi)

    # Left bay (x=3..14): 4 draped vibrant Ankara/wax-print cloth bolts hanging down
    cloths = [
        (3, 6, rd_hi, rd_md, yl_top),
        (6, 9, tl_hi, tl_md, cr_hi),
        (9, 12, yl_hi, yl_md, gn_hi),
        (12, 15, or_hi, or_md, cr_hi),
    ]
    for x0, x1, c_hi, c_md, c_dot in cloths:
        _fill(im, x0, 4, x1, 11, c_md)
        _fill(im, x0, 4, x0 + 1, 11, c_hi)
        _set(im, x0 + 1, 6, c_dot)
        _set(im, x0 + 1, 9, c_dot)

    # Right bay (x=17..29): stacked market produce baskets, spice bowls & cold bottles
    # Upper shelf with bottles/spices (y=5..7)
    _fill(im, 17, 7, 30, 8, dw_hi)
    for bx, bcol in ((18, gn_hi), (20, or_hi), (22, rd_hi), (24, yl_top), (26, tl_hi), (28, cr_hi)):
        _fill(im, bx, 5, bx + 2, 7, bcol)
    # Lower counter with woven yam/fruit baskets (y=9..12)
    _fill(im, 18, 9, 23, 12, or_md)
    _fill(im, 19, 9, 22, 10, yl_top)
    _fill(im, 24, 9, 29, 12, gn_md)
    _fill(im, 25, 9, 28, 10, rd_hi)

    # Sunlit concrete counter sill along bottom (y=12..15)
    _fill(im, 1, 12, 31, 13, cn_hi)
    _fill(im, 1, 13, 31, 14, cn_md)
    _fill(im, 2, 14, 30, 15, cn_out)
    return im


def make_m073_door_market_2x1() -> Image.Image:
    """32x16 Painted corrugated-steel double market shop doors swung open onto a warm shop interior."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    cn_out, cn_md, cn_hi = rc("concrete", 0), rc("concrete", 3), rc("concrete", 5)
    dw_dk, dw_md = rc("darkwood", 2), rc("darkwood", 3)
    yl_dk, yl_md, yl_hi, yl_top = rc("yellow", 1), rc("yellow", 3), rc("yellow", 4), rc("yellow", 5)
    tl_dk, tl_md, tl_hi = rc("teal", 1), rc("teal", 3), rc("teal", 4)
    or_md, or_hi = rc("orange", 3), rc("orange", 4)
    st_lo, st_hi = rc("steel", 1), rc("steel", 5)

    # Concrete door lintel & outer surround (x=1..31, y=0..16)
    _fill(im, 1, 0, 31, 16, cn_out)
    _fill(im, 1, 0, 31, 2, cn_hi)
    _fill(im, 2, 1, 30, 2, cn_md)

    # Deep warm shaded shop doorway cavity (x=9..23, y=2..14)
    _fill(im, 9, 2, 23, 14, dw_dk)
    # Subtle warm lit shop counter & shelving glow inside
    _fill(im, 11, 4, 21, 5, yl_top)
    _fill(im, 11, 5, 21, 7, or_md)
    _fill(im, 12, 8, 20, 11, dw_md)
    _fill(im, 13, 9, 19, 10, or_hi)

    # Left swung-open painted corrugated metal leaf (x=2..9, y=2..14)
    _fill(im, 2, 2, 9, 14, yl_dk)
    for x in range(3, 8):
        col = yl_top if x % 2 == 1 else yl_md
        _fill(im, x, 3, x + 1, 13, col)
    # Teal painted steel horizontal brace bars + hinge bolts
    _fill(im, 3, 5, 8, 6, tl_hi)
    _fill(im, 3, 10, 8, 11, tl_md)
    _set(im, 2, 4, st_hi)
    _set(im, 2, 11, st_hi)

    # Right swung-open painted corrugated metal leaf (x=23..30, y=2..14)
    _fill(im, 23, 2, 30, 14, yl_dk)
    for x in range(24, 29):
        col = yl_hi if x % 2 == 0 else yl_md
        _fill(im, x, 3, x + 1, 13, col)
    _fill(im, 24, 5, 29, 6, tl_hi)
    _fill(im, 24, 10, 29, 11, tl_md)
    _set(im, 29, 4, st_lo)
    _set(im, 29, 11, st_lo)

    # Flush concrete threshold step across bottom row (y=14..16)
    _fill(im, 1, 14, 31, 15, cn_hi)
    _fill(im, 1, 15, 31, 16, cn_md)
    return im


def make_m073_prop_balc_2x1() -> Image.Image:
    """32x16 West African concrete breeze-block & teal iron-rail verandah balcony."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    cn_out, cn_lo, cn_md, cn_hi, cn_top = (
        rc("concrete", 0), rc("concrete", 2), rc("concrete", 3), rc("concrete", 5), rc("concrete", 6)
    )
    tl_out, tl_md, tl_hi = rc("teal", 0), rc("teal", 3), rc("teal", 4)
    cr_md, cr_hi = rc("cream", 4), rc("cream", 6)
    st_lo = rc("steel", 1)

    # Top painted iron/teal verandah handrail (x=1..31, y=3..5)
    _fill(im, 1, 3, 31, 5, tl_out)
    _fill(im, 1, 3, 31, 4, tl_hi)

    # End concrete corner piers (x=1..4 and x=28..31, y=3..12)
    _fill(im, 1, 3, 4, 12, cn_out)
    _fill(im, 2, 4, 3, 11, cr_hi)
    _fill(im, 28, 3, 31, 12, cn_out)
    _fill(im, 29, 4, 30, 11, cr_md)

    # Center concrete pilaster (x=15..17, y=4..12)
    _fill(im, 15, 4, 17, 12, cn_out)
    _fill(im, 15, 4, 16, 11, cr_hi)

    # Rhythmic concrete breeze-block & iron balusters (y=5..11)
    for bx in (5, 7, 9, 11, 13, 18, 20, 22, 24, 26):
        _fill(im, bx, 5, bx + 1, 11, tl_md if bx % 4 == 1 else cr_hi)
    # Mid decorative horizontal breeze-block bar (y=7..9)
    _fill(im, 4, 7, 15, 9, cn_md)
    _fill(im, 17, 7, 28, 9, cn_md)
    for dx in (6, 10, 19, 23):
        _fill(im, dx, 7, dx + 2, 9, st_lo)  # crisp dark breeze-block vent holes

    # Projecting sunlit concrete verandah floor slab (x=0..32, y=10..14)
    _fill(im, 0, 10, 32, 14, cn_out)
    _fill(im, 1, 10, 31, 12, cn_top)
    _fill(im, 1, 12, 31, 13, cn_hi)

    # Cast underside shadow lip grounded under slab (y=14..15)
    _fill(im, 1, 14, 31, 15, cn_lo)
    return im


def build_bespoke_parts() -> list[Path]:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    builders = {
        "m073_sign_lagos_2x1": make_m073_sign_lagos_2x1,
        "m073_sign_barber_1x2": make_m073_sign_barber_1x2,
        "m073_awning_ankara_2x1": make_m073_awning_ankara_2x1,
        "m073_win_ankara_2x1": make_m073_win_ankara_2x1,
        "m073_door_market_2x1": make_m073_door_market_2x1,
        "m073_prop_balc_2x1": make_m073_prop_balc_2x1,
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
# 20 Distinct West African (Lagos / Accra / Dakar) Market & Street Buildings
# ---------------------------------------------------------------------------

def make_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Lagos yellow-and-concrete 2F commercial block (8x7)
    buildings.append({
        "id": "m073_af_lagos_commercial",
        "nameKo": "라고스 옐로·콘크리트 2층 상가",
        "nameEn": "Lagos Yellow-and-Concrete 2F Commercial Block",
        "category": "commercial",
        "style": "af",
        "interior": "shop",
        "width": 8,
        "height": 7,
        "doorEvents": [{"x": 3, "y": 6, "w": 2, "h": 1}],
        "tags": ["라고스", "나이지리아", "콘크리트상가", "옐로상가", "상업블록", "lagos", "nigeria", "commercial-block"],
        "stamps": [
            deck("af_deck_conc", 0, 0, 8, 2),
            stamp("af_prop_water_tank", 1, 0),
            stamp("af_prop_hvac", 3, 0),
            stamp("af_prop_sat_dish", 6, 0),
            *wall_rows("af_wall_conc", 0, 2, 7, 8),
            stamp("af_win_breeze", 1, 2),
            stamp("af_win_casement_lit", 3, 2),
            stamp("af_win_casement_lit", 4, 2),
            stamp("af_win_breeze", 6, 2),
            stamp("m073_prop_balc_2x1", 1, 3),
            stamp("m073_sign_lagos_2x1", 3, 3),
            stamp("m073_prop_balc_2x1", 5, 3),
            stamp("af_win_louver", 1, 4),
            stamp("af_win_louver", 6, 4),
            stamp("af_awning_yellow_2x1", 1, 5),
            stamp("af_awning_red_2x1", 3, 5),
            stamp("af_awning_yellow_2x1", 5, 5),
            stamp("af_win_shop_2x1", 1, 6),
            stamp("m073_door_market_2x1", 3, 6),
            stamp("m073_win_ankara_2x1", 5, 6),
        ],
    })

    # 2. Accra painted tailoring & ankara fabric shop (7x6)
    buildings.append({
        "id": "m073_af_accra_tailor",
        "nameKo": "아크라 앙카라 원단·양복점",
        "nameEn": "Accra Painted Tailoring & Ankara Fabric Shop",
        "category": "commercial",
        "style": "af",
        "interior": "shop",
        "width": 7,
        "height": 6,
        "doorEvents": [{"x": 2, "y": 5, "w": 2, "h": 1}],
        "tags": ["아크라", "가나", "앙카라", "원단", "양복점", "테일러", "accra", "ghana", "ankara", "tailor", "fabric"],
        "stamps": [
            *sloped_roof("af_roof_tin_blue", 0, 0, 7, rows=2),
            *wall_rows("af_wall_bokaap_teal", 0, 2, 6, 7),
            stamp("af_win_louver", 1, 2),
            stamp("m073_sign_lagos_2x1", 2, 2),
            stamp("af_win_louver", 5, 2),
            stamp("m073_sign_barber_1x2", 0, 3),
            stamp("af_win_casement_lit", 2, 3),
            stamp("af_win_casement_lit", 4, 3),
            stamp("m073_awning_ankara_2x1", 2, 4),
            stamp("m073_awning_ankara_2x1", 4, 4),
            stamp("m073_door_market_2x1", 2, 5),
            stamp("m073_win_ankara_2x1", 4, 5),
        ],
    })

    # 3. Dakar colorful corner bakery & cafe (7x7, stepped coastal terrace wing)
    buildings.append({
        "id": "m073_af_dakar_bakery",
        "nameKo": "다카르 컬러풀 코너 베이커리·카페",
        "nameEn": "Dakar Colorful Corner Bakery & Cafe",
        "category": "commercial",
        "style": "af",
        "interior": "cafe",
        "width": 7,
        "height": 7,
        "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}],
        "tags": ["다카르", "세네갈", "베이커리", "카페", "코너상가", "dakar", "senegal", "bakery", "cafe"],
        "stamps": [
            # Left 2F warm orange corner bakery block (4x7 at x=0..3, y=0..6)
            deck("af_deck_white", 0, 0, 4, 2),
            stamp("af_prop_sat_dish", 1, 0),
            *wall_rows("af_wall_bokaap_orange", 0, 2, 7, 4),
            stamp("af_win_arch_maghreb", 1, 2),
            stamp("af_win_arch_maghreb", 2, 2),
            stamp("m073_prop_balc_2x1", 1, 3),
            stamp("af_sign_market_2x1", 1, 4),
            stamp("af_awning_teal_2x1", 1, 5),
            stamp("af_door_glass_2x1", 1, 6),
            # Right 1F whitewashed cafe seating wing (3x5 at x=4..6, y=2..6)
            deck("af_deck_white", 4, 2, 3, 2),
            stamp("af_prop_hvac", 5, 2),
            *wall_rows("af_wall_white", 4, 4, 7, 3),
            stamp("af_win_casement_lit", 5, 4),
            stamp("af_awning_yellow_2x1", 4, 5),
            stamp("af_win_shop_2x1", 4, 6),
        ],
    })

    # 4. Corrugated-tin bustling market hall (11x7, clerestory monitor + broad rusted-tin shed)
    buildings.append({
        "id": "m073_af_tin_market_hall",
        "nameKo": "함석지붕 서아프리카 재래시장 홀",
        "nameEn": "Corrugated-Tin Bustling Market Hall",
        "category": "commercial",
        "style": "af",
        "interior": "market",
        "width": 11,
        "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 2, "h": 1},
            {"x": 5, "y": 6, "w": 2, "h": 1},
            {"x": 8, "y": 6, "w": 2, "h": 1},
        ],
        "tags": ["함석지붕", "시장홀", "재래시장", "마콜라", "발로군", "tin-roof", "market-hall", "bazaar"],
        "stamps": [
            # Ventilated upper clerestory monitor (5x4 at x=3..7, y=0..3; seats into broad lower roof)
            *sloped_roof("af_roof_tin_blue", 3, 0, 5, rows=2),
            *wall_rows("af_wall_conc", 3, 2, 4, 5, last_is_gf=False),
            stamp("af_win_breeze", 4, 2),
            stamp("af_win_breeze", 5, 2),
            stamp("af_win_breeze", 6, 2),
            # Broad corrugated-tin bustling market roof & wall (11x4 at x=0..10, y=3..6)
            *sloped_roof("af_roof_tin_rust", 0, 3, 11, rows=2),
            *wall_rows("af_wall_adobe", 0, 5, 7, 11),
            stamp("m073_awning_ankara_2x1", 1, 5),
            stamp("m073_sign_lagos_2x1", 5, 5),
            stamp("af_awning_yellow_2x1", 8, 5),
            stamp("af_door_shutter_2x1", 1, 6),
            stamp("m073_win_ankara_2x1", 3, 6),
            stamp("m073_door_market_2x1", 5, 6),
            stamp("af_door_shutter_2x1", 8, 6),
        ],
    })

    # 5. Roadside suya-grill & jollof diner (6x5)
    buildings.append({
        "id": "m073_af_suya_diner",
        "nameKo": "길거리 수야그릴·졸로프 식당",
        "nameEn": "Roadside Suya-Grill & Jollof Diner",
        "category": "commercial",
        "style": "af",
        "interior": "restaurant",
        "width": 6,
        "height": 5,
        "doorEvents": [{"x": 1, "y": 4, "w": 2, "h": 1}],
        "tags": ["수야", "졸로프", "길거리식당", "그릴", "촙바", "suya", "jollof", "diner", "chop-bar"],
        "stamps": [
            *sloped_roof("af_roof_tin_rust", 0, 0, 6, rows=2),
            *wall_rows("af_wall_bokaap_orange", 0, 2, 5, 6),
            stamp("af_win_breeze", 1, 2),
            stamp("m073_sign_lagos_2x1", 2, 2),
            stamp("af_win_breeze", 4, 2),
            stamp("af_awning_red_2x1", 1, 3),
            stamp("m073_awning_ankara_2x1", 3, 3),
            stamp("af_door_shutter_2x1", 1, 4),
            stamp("m073_win_ankara_2x1", 3, 4),
        ],
    })

    # 6. West African barbershop & salon (5x6)
    buildings.append({
        "id": "m073_af_barber_salon",
        "nameKo": "서아프리카 이발소·헤어살롱",
        "nameEn": "West African Barbershop & Salon",
        "category": "commercial",
        "style": "af",
        "interior": "shop",
        "width": 5,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
        "tags": ["이발소", "바버샵", "헤어살롱", "브레이딩", "아크라", "barbershop", "salon", "hand-painted"],
        "stamps": [
            *sloped_roof("af_roof_tin_blue", 0, 0, 5, rows=2),
            *wall_rows("af_wall_white", 0, 2, 6, 5),
            stamp("m073_sign_barber_1x2", 0, 2),
            stamp("af_win_casement_lit", 2, 2),
            stamp("m073_sign_barber_1x2", 4, 2),
            stamp("af_sign_market_2x1", 1, 3),
            stamp("af_awning_teal_2x1", 1, 4),
            stamp("m073_door_market_2x1", 1, 5),
            stamp("af_win_louver", 3, 5),
        ],
    })

    # 7. Mobile-money & electronics corner shop (6x6)
    buildings.append({
        "id": "m073_af_mobile_money",
        "nameKo": "모바일머니·전자기기 코너샵",
        "nameEn": "Mobile-Money & Electronics Corner Shop",
        "category": "commercial",
        "style": "af",
        "interior": "shop",
        "width": 6,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
        "tags": ["모바일머니", "통신사", "전자상가", "휴대폰", "라고스", "mobile-money", "telecom", "electronics"],
        "stamps": [
            deck("af_deck_conc", 0, 0, 6, 2),
            stamp("af_prop_antenna", 1, 0),
            stamp("af_prop_sat_dish", 4, 0),
            *wall_rows("af_wall_conc", 0, 2, 6, 6),
            stamp("af_win_breeze", 1, 2),
            stamp("m073_sign_lagos_2x1", 2, 2),
            stamp("af_win_breeze", 4, 2),
            stamp("af_win_casement_lit", 1, 3),
            stamp("af_win_casement_lit", 4, 3),
            stamp("af_awning_yellow_2x1", 1, 4),
            stamp("af_awning_yellow_2x1", 3, 4),
            stamp("af_door_glass_2x1", 1, 5),
            stamp("af_win_shop_2x1", 3, 5),
        ],
    })

    # 8. Motorbike & auto-parts garage (9x6, workshop + stepped parts office wing)
    buildings.append({
        "id": "m073_af_moto_garage",
        "nameKo": "오토바이·자동차 부품 정비소",
        "nameEn": "Motorbike & Auto-Parts Garage",
        "category": "industrial",
        "style": "af",
        "interior": "garage",
        "width": 9,
        "height": 6,
        "doorEvents": [
            {"x": 1, "y": 5, "w": 2, "h": 1},
            {"x": 3, "y": 5, "w": 2, "h": 1},
        ],
        "tags": ["오토바이", "오카다", "정비소", "자동차부품", "공업사", "motorbike", "garage", "auto-parts"],
        "stamps": [
            # Left main tin-roof repair bay (6x6 at x=0..5, y=0..5)
            *sloped_roof("af_roof_tin_rust", 0, 0, 6, rows=2),
            *wall_rows("gl_wall_industrial", 0, 2, 6, 6),
            stamp("gl_win_factory_2x1", 1, 2),
            stamp("gl_win_factory_2x1", 3, 2),
            stamp("m073_sign_lagos_2x1", 2, 3),
            stamp("af_awning_red_2x1", 1, 4),
            stamp("af_awning_yellow_2x1", 3, 4),
            stamp("gl_door_loading_2x1", 1, 5),
            stamp("af_door_shutter_2x1", 3, 5),
            # Right stepped concrete spare-parts office wing (3x4 at x=6..8, y=2..5)
            deck("af_deck_conc", 6, 2, 3, 2),
            stamp("af_prop_hvac", 7, 2),
            *wall_rows("af_wall_conc", 6, 4, 6, 3),
            stamp("af_win_breeze", 7, 4),
            stamp("af_win_shop_2x1", 6, 5),
        ],
    })

    # 9. Music-studio & afrobeat lounge (8x8, bold stepped vibrant facade)
    buildings.append({
        "id": "m073_af_afrobeat_lounge",
        "nameKo": "아프로비트 음악스튜디오·라운지",
        "nameEn": "Music-Studio & Afrobeat Lounge",
        "category": "commercial",
        "style": "af",
        "interior": "club",
        "width": 8,
        "height": 8,
        "doorEvents": [{"x": 2, "y": 7, "w": 2, "h": 1}],
        "tags": ["아프로비트", "음악스튜디오", "라운지", "클럽", "라고스", "afrobeat", "music-studio", "lounge"],
        "stamps": [
            # Main 3F teal sound-studio tower (5x8 at x=0..4, y=0..7)
            deck("af_deck_white", 0, 0, 5, 2),
            stamp("af_prop_antenna", 1, 0),
            stamp("af_prop_sat_dish", 3, 0),
            *wall_rows("af_wall_bokaap_teal", 0, 2, 8, 5),
            stamp("m073_sign_lagos_2x1", 1, 2),
            stamp("af_win_casement_lit", 3, 2),
            stamp("m073_sign_barber_1x2", 0, 3),
            stamp("af_win_casement_lit", 2, 3),
            stamp("af_win_casement_lit", 3, 3),
            stamp("m073_prop_balc_2x1", 2, 4),
            stamp("af_win_breeze", 1, 5),
            stamp("af_sign_market_2x1", 2, 5),
            stamp("m073_awning_ankara_2x1", 2, 6),
            stamp("af_win_casement_lit", 1, 7),
            stamp("af_door_glass_2x1", 2, 7),
            # Right 2F orange rooftop-bar annex (3x6 at x=5..7, y=2..7)
            deck("af_deck_ochre", 5, 2, 3, 2),
            stamp("af_prop_hvac", 6, 2),
            *wall_rows("af_wall_bokaap_orange", 5, 4, 8, 3),
            stamp("af_win_casement_lit", 6, 4),
            stamp("af_win_louver", 6, 5),
            stamp("af_awning_yellow_2x1", 5, 6),
            stamp("af_win_shop_2x1", 5, 7),
        ],
    })

    # 10. Corner pharmacy & chemist (6x7)
    buildings.append({
        "id": "m073_af_corner_pharmacy",
        "nameKo": "코너 약국·케미스트 상가",
        "nameEn": "Corner Pharmacy & Chemist",
        "category": "civic",
        "style": "af",
        "interior": "pharmacy",
        "width": 6,
        "height": 7,
        "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}],
        "tags": ["약국", "케미스트", "의약품", "코너상가", "pharmacy", "chemist", "clinic"],
        "stamps": [
            deck("af_deck_white", 0, 0, 6, 2),
            stamp("af_prop_water_tank", 1, 0),
            stamp("af_prop_hvac", 4, 0),
            *wall_rows("af_wall_white", 0, 2, 7, 6),
            stamp("af_win_louver", 1, 2),
            stamp("af_win_louver", 4, 2),
            stamp("gl_sign_hospital_1x1", 2, 3),
            stamp("af_win_casement_lit", 4, 3),
            stamp("af_win_breeze", 1, 4),
            stamp("gl_sign_civic_2x1", 2, 4),
            stamp("af_awning_teal_2x1", 1, 5),
            stamp("af_awning_teal_2x1", 3, 5),
            stamp("af_door_glass_2x1", 1, 6),
            stamp("af_win_shop_2x1", 3, 6),
        ],
    })

    # 11. Tin-roof produce & yam warehouse (10x6)
    buildings.append({
        "id": "m073_af_yam_warehouse",
        "nameKo": "함석지붕 얌·농산물 도매창고",
        "nameEn": "Tin-Roof Produce & Yam Warehouse",
        "category": "industrial",
        "style": "af",
        "interior": "warehouse",
        "width": 10,
        "height": 6,
        "doorEvents": [
            {"x": 2, "y": 5, "w": 2, "h": 1},
            {"x": 6, "y": 5, "w": 2, "h": 1},
        ],
        "tags": ["얌", "농산물", "도매창고", "청과창고", "함석지붕", "yam", "produce", "warehouse", "depot"],
        "stamps": [
            *sloped_roof("af_roof_tin_rust", 0, 0, 10, rows=3),
            *wall_rows("af_wall_adobe", 0, 3, 6, 10),
            stamp("af_win_breeze", 1, 3),
            stamp("af_win_breeze", 3, 3),
            stamp("af_sign_market_2x1", 4, 3),
            stamp("af_win_breeze", 6, 3),
            stamp("af_win_breeze", 8, 3),
            stamp("af_awning_red_2x1", 2, 4),
            stamp("m073_awning_ankara_2x1", 6, 4),
            stamp("gl_door_loading_2x1", 2, 5),
            stamp("m073_win_ankara_2x1", 4, 5),
            stamp("af_door_shutter_2x1", 6, 5),
        ],
    })

    # 12. Pastel coastal verandah townhouse (7x8)
    buildings.append({
        "id": "m073_af_coastal_verandah",
        "nameKo": "해안 파스텔 베란다 타운하우스",
        "nameEn": "Pastel Coastal Verandah Townhouse",
        "category": "residential",
        "style": "af",
        "interior": "house",
        "width": 7,
        "height": 8,
        "doorEvents": [{"x": 2, "y": 7, "w": 2, "h": 1}],
        "tags": ["베란다", "타운하우스", "해안주택", "다카르", "생루이", "케이프코스트", "verandah", "townhouse", "coastal"],
        "stamps": [
            *sloped_roof("af_roof_terra", 0, 0, 7, rows=2),
            *wall_rows("af_wall_bokaap_teal", 0, 2, 8, 7),
            stamp("af_win_louver", 1, 2),
            stamp("af_win_casement_lit", 3, 2),
            stamp("af_win_louver", 5, 2),
            stamp("m073_prop_balc_2x1", 1, 3),
            stamp("m073_prop_balc_2x1", 4, 3),
            stamp("af_win_arch_maghreb", 1, 4),
            stamp("af_win_casement", 3, 4),
            stamp("af_win_arch_maghreb", 5, 4),
            stamp("m073_prop_balc_2x1", 1, 5),
            stamp("m073_prop_balc_2x1", 4, 5),
            stamp("af_awning_yellow_2x1", 2, 6),
            stamp("af_win_louver", 1, 7),
            stamp("af_door_carved_2x1", 2, 7),
            stamp("af_win_louver", 5, 7),
        ],
    })

    # 13. Concrete 3F mixed-use market plaza (10x9, main 3F concrete block + stepped orange wing)
    buildings.append({
        "id": "m073_af_market_plaza_3f",
        "nameKo": "콘크리트 3층 복합 마켓 플라자",
        "nameEn": "Concrete 3F Mixed-Use Market Plaza",
        "category": "commercial",
        "style": "af",
        "interior": "mall",
        "width": 10,
        "height": 9,
        "doorEvents": [
            {"x": 1, "y": 8, "w": 2, "h": 1},
            {"x": 4, "y": 8, "w": 2, "h": 1},
        ],
        "tags": ["플라자", "복합상가", "3층상가", "라고스", "아비장", "market-plaza", "mixed-use", "concrete"],
        "stamps": [
            # Main 3F concrete plaza (7x9 at x=0..6, y=0..8)
            deck("af_deck_conc", 0, 0, 7, 2),
            stamp("af_prop_water_tank", 1, 0),
            stamp("af_prop_solar_2x1", 2, 0),
            stamp("af_prop_hvac", 5, 0),
            *wall_rows("af_wall_conc", 0, 2, 9, 7),
            stamp("af_win_breeze", 1, 2),
            stamp("af_win_casement", 2, 2),
            stamp("af_win_casement_lit", 4, 2),
            stamp("af_win_breeze", 5, 2),
            stamp("m073_prop_balc_2x1", 1, 3),
            stamp("m073_prop_balc_2x1", 4, 3),
            stamp("af_win_louver", 1, 4),
            stamp("m073_sign_lagos_2x1", 2, 4),
            stamp("af_win_louver", 5, 4),
            stamp("af_win_casement_lit", 1, 5),
            stamp("af_win_casement", 3, 5),
            stamp("af_win_casement_lit", 5, 5),
            stamp("m073_prop_balc_2x1", 1, 6),
            stamp("m073_prop_balc_2x1", 4, 6),
            stamp("af_awning_yellow_2x1", 1, 7),
            stamp("m073_awning_ankara_2x1", 4, 7),
            stamp("m073_door_market_2x1", 1, 8),
            stamp("af_door_glass_2x1", 4, 8),
            # Right 2F colorful orange annex wing (3x6 at x=7..9, y=3..8)
            deck("af_deck_ochre", 7, 3, 3, 2),
            stamp("af_prop_sat_dish", 8, 3),
            *wall_rows("af_wall_bokaap_orange", 7, 5, 9, 3),
            stamp("af_win_louver", 8, 5),
            stamp("m073_sign_barber_1x2", 9, 5),
            stamp("af_awning_teal_2x1", 7, 7),
            stamp("m073_win_ankara_2x1", 7, 8),
        ],
    })

    # 14. Roadside fuel-and-mart kiosk building (9x5)
    buildings.append({
        "id": "m073_af_fuel_mart",
        "nameKo": "도로변 주유소 마트·키오스크",
        "nameEn": "Roadside Fuel-and-Mart Kiosk Building",
        "category": "commercial",
        "style": "af",
        "interior": "shop",
        "width": 9,
        "height": 5,
        "doorEvents": [
            {"x": 1, "y": 4, "w": 2, "h": 1},
            {"x": 6, "y": 4, "w": 2, "h": 1},
        ],
        "tags": ["주유소", "키오스크", "편의점", "도로변", "미니마트", "fuel-station", "mart", "kiosk", "roadside"],
        "stamps": [
            deck("gl_deck_steel", 0, 0, 9, 2),
            stamp("af_prop_solar_2x1", 1, 0),
            stamp("af_prop_hvac", 4, 0),
            stamp("af_prop_water_tank", 7, 0),
            *wall_rows("af_wall_white", 0, 2, 5, 5),
            *wall_rows("gl_wall_industrial", 5, 2, 5, 4),
            stamp("m073_sign_lagos_2x1", 1, 2),
            stamp("af_sign_market_2x1", 6, 2),
            stamp("af_awning_red_2x1", 1, 3),
            stamp("af_awning_yellow_2x1", 3, 3),
            stamp("af_awning_red_2x1", 6, 3),
            stamp("af_door_glass_2x1", 1, 4),
            stamp("af_win_shop_2x1", 3, 4),
            stamp("af_door_shutter_2x1", 6, 4),
        ],
    })

    # 15. Timber & hardware yard building (8x6, rusted tin yard + blue tin tool shed)
    buildings.append({
        "id": "m073_af_timber_hardware",
        "nameKo": "목재·철물 자재상 건물",
        "nameEn": "Timber & Hardware Yard Building",
        "category": "industrial",
        "style": "af",
        "interior": "warehouse",
        "width": 8,
        "height": 6,
        "doorEvents": [
            {"x": 1, "y": 5, "w": 2, "h": 1},
            {"x": 5, "y": 5, "w": 2, "h": 1},
        ],
        "tags": ["목재상", "철물점", "건자재", "시멘트", "창고", "timber", "hardware", "lumber-yard"],
        "stamps": [
            # Left main sandstone & tin hardware store (5x6 at x=0..4, y=0..5)
            *sloped_roof("af_roof_tin_rust", 0, 0, 5, rows=2),
            *wall_rows("gl_wall_sandstone", 0, 2, 6, 5),
            stamp("af_win_breeze", 1, 2),
            stamp("af_win_breeze", 3, 2),
            stamp("m073_sign_lagos_2x1", 1, 3),
            stamp("af_awning_yellow_2x1", 1, 4),
            stamp("m073_door_market_2x1", 1, 5),
            stamp("af_win_louver", 3, 5),
            # Right stepped blue-tin timber bay (3x5 at x=5..7, y=1..5)
            *sloped_roof("af_roof_tin_blue", 5, 1, 3, rows=2),
            *wall_rows("gl_wall_industrial", 5, 3, 6, 3),
            stamp("af_win_breeze", 6, 3),
            stamp("af_awning_red_2x1", 5, 4),
            stamp("gl_door_loading_2x1", 5, 5),
        ],
    })

    # 16. Neighborhood internet & print center (6x7)
    buildings.append({
        "id": "m073_af_internet_print",
        "nameKo": "동네 인터넷카페·복사 출력센터",
        "nameEn": "Neighborhood Internet & Print Center",
        "category": "commercial",
        "style": "af",
        "interior": "office",
        "width": 6,
        "height": 7,
        "doorEvents": [{"x": 2, "y": 6, "w": 2, "h": 1}],
        "tags": ["인터넷카페", "사이버카페", "복사", "출력센터", "비즈니스센터", "internet-cafe", "print-shop", "cybercafe"],
        "stamps": [
            deck("af_deck_conc", 0, 0, 6, 2),
            stamp("af_prop_sat_dish", 1, 0),
            stamp("af_prop_solar_2x1", 2, 0),
            stamp("af_prop_antenna", 4, 0),
            *wall_rows("af_wall_bokaap_teal", 0, 2, 7, 6),
            stamp("gl_win_ribbon", 1, 2),
            stamp("gl_win_ribbon", 2, 2),
            stamp("gl_win_ribbon", 3, 2),
            stamp("gl_win_ribbon", 4, 2),
            stamp("m073_sign_lagos_2x1", 1, 3),
            stamp("m073_sign_barber_1x2", 5, 3),
            stamp("af_win_casement_lit", 1, 4),
            stamp("af_win_casement_lit", 3, 4),
            stamp("af_awning_yellow_2x1", 2, 5),
            stamp("af_win_louver", 1, 6),
            stamp("af_door_glass_2x1", 2, 6),
            stamp("af_win_casement_lit", 4, 6),
        ],
    })

    # 17. Street-corner cold-drink bar (6x6, tropical thatch roof over vibrant orange wall)
    buildings.append({
        "id": "m073_af_cold_drink_bar",
        "nameKo": "길모퉁이 콜드드링크·야자주 바",
        "nameEn": "Street-Corner Cold-Drink Bar",
        "category": "commercial",
        "style": "af",
        "interior": "bar",
        "width": 6,
        "height": 6,
        "doorEvents": [{"x": 2, "y": 5, "w": 2, "h": 1}],
        "tags": ["드링크바", "스팟", "음료점", "초가지붕", "거리바", "cold-drink", "bar", "spot", "palm-wine"],
        "stamps": [
            *sloped_roof("af_roof_thatch", 0, 0, 6, rows=2),
            *wall_rows("af_wall_bokaap_orange", 0, 2, 6, 6),
            stamp("af_win_louver", 1, 2),
            stamp("af_sign_market_2x1", 2, 2),
            stamp("af_win_louver", 4, 2),
            stamp("m073_sign_barber_1x2", 0, 3),
            stamp("af_win_casement_lit", 2, 3),
            stamp("af_win_casement_lit", 4, 3),
            stamp("m073_awning_ankara_2x1", 1, 4),
            stamp("af_awning_teal_2x1", 3, 4),
            stamp("m073_door_market_2x1", 2, 5),
            stamp("af_win_casement_lit", 4, 5),
        ],
    })

    # 18. Textile & bead craft cooperative (9x7)
    buildings.append({
        "id": "m073_af_textile_coop",
        "nameKo": "직물·비즈 공예 협동조합관",
        "nameEn": "Textile & Bead Craft Cooperative",
        "category": "cultural",
        "style": "af",
        "interior": "market",
        "width": 9,
        "height": 7,
        "doorEvents": [{"x": 3, "y": 6, "w": 2, "h": 1}],
        "tags": ["직물", "비즈", "공예협동조합", "켄테", "앙카라", "수공예", "textile", "beads", "craft", "cooperative"],
        "stamps": [
            deck("af_deck_ochre", 0, 0, 9, 2),
            stamp("af_prop_crenel_2x1", 1, 0),
            stamp("af_prop_solar_2x1", 4, 0),
            stamp("af_prop_crenel_2x1", 6, 0),
            *wall_rows("af_wall_adobe", 0, 2, 7, 9),
            stamp("af_win_arch_maghreb", 1, 2),
            stamp("af_win_breeze", 3, 2),
            stamp("af_win_breeze", 5, 2),
            stamp("af_win_arch_maghreb", 7, 2),
            stamp("m073_prop_balc_2x1", 1, 3),
            stamp("af_sign_market_2x1", 3, 3),
            stamp("m073_prop_balc_2x1", 6, 3),
            stamp("af_win_louver", 2, 4),
            stamp("m073_sign_lagos_2x1", 4, 4),
            stamp("af_win_louver", 7, 4),
            stamp("m073_awning_ankara_2x1", 1, 5),
            stamp("af_awning_yellow_2x1", 3, 5),
            stamp("m073_awning_ankara_2x1", 6, 5),
            stamp("m073_win_ankara_2x1", 1, 6),
            stamp("af_door_carved_2x1", 3, 6),
            stamp("m073_win_ankara_2x1", 6, 6),
        ],
    })

    # 19. Covered bus-park market arcade (12x7, transit monitor + sprawling blue-tin arcade)
    buildings.append({
        "id": "m073_af_buspark_arcade",
        "nameKo": "버스파크 지붕형 시장 아케이드",
        "nameEn": "Covered Bus-Park Market Arcade",
        "category": "transit",
        "style": "af",
        "interior": "station",
        "width": 12,
        "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 2, "h": 1},
            {"x": 5, "y": 6, "w": 2, "h": 1},
            {"x": 9, "y": 6, "w": 2, "h": 1},
        ],
        "tags": ["버스파크", "터미널", "단포", "트로트로", "시장아케이드", "bus-park", "arcade", "transit-market"],
        "stamps": [
            # Upper dispatch & signboard clerestory (6x3 at x=3..8, y=0..2; sits over broad tin roof)
            deck("af_deck_conc", 3, 0, 6, 2),
            stamp("af_prop_antenna", 4, 0),
            stamp("af_prop_water_tank", 7, 0),
            *wall_rows("af_wall_conc", 3, 2, 4, 6, last_is_gf=False),
            stamp("af_win_breeze", 4, 2),
            stamp("m073_sign_lagos_2x1", 5, 2),
            stamp("af_win_breeze", 7, 2),
            # Broad covered blue-tin bus-park arcade roof & concourse (12x4 at x=0..11, y=3..6)
            *sloped_roof("af_roof_tin_blue", 0, 3, 12, rows=2),
            *wall_rows("af_wall_conc", 0, 5, 7, 12),
            stamp("af_awning_yellow_2x1", 1, 5),
            stamp("m073_sign_lagos_2x1", 5, 5),
            stamp("m073_awning_ankara_2x1", 9, 5),
            stamp("gl_door_terminal_2x1", 1, 6),
            stamp("m073_win_ankara_2x1", 3, 6),
            stamp("m073_door_market_2x1", 5, 6),
            stamp("af_win_shop_2x1", 7, 6),
            stamp("gl_door_terminal_2x1", 9, 6),
        ],
    })

    # 20. Grand West African trade market hall (13x10, flagship symmetrical 3-wing landmark)
    buildings.append({
        "id": "m073_af_grand_trade_hall",
        "nameKo": "대형 서아프리카 교역 대시장 홀",
        "nameEn": "Grand West African Trade Market Hall",
        "category": "commercial",
        "style": "af",
        "interior": "market",
        "width": 13,
        "height": 10,
        "doorEvents": [
            {"x": 4, "y": 9, "w": 2, "h": 1},
            {"x": 7, "y": 9, "w": 2, "h": 1},
        ],
        "tags": ["대시장", "교역홀", "랜드마크", "라고스", "아크라", "다카르", "grand-market", "trade-hall", "landmark"],
        "stamps": [
            # Central 4F orange trade market hall (7x10 at x=3..9, y=0..9)
            deck("af_deck_ochre", 3, 0, 7, 3),
            stamp("af_prop_crenel_2x1", 3, 0),
            stamp("af_prop_antenna", 6, 0),
            stamp("af_prop_crenel_2x1", 8, 0),
            stamp("af_prop_water_tank", 4, 1),
            stamp("af_prop_solar_2x1", 6, 1),
            *wall_rows("af_wall_bokaap_orange", 3, 3, 10, 7),
            stamp("af_win_arch_maghreb", 4, 3),
            stamp("af_win_breeze", 6, 3),
            stamp("af_win_arch_maghreb", 8, 3),
            stamp("m073_prop_balc_2x1", 4, 4),
            stamp("m073_prop_balc_2x1", 7, 4),
            stamp("af_win_louver", 4, 5),
            stamp("m073_sign_lagos_2x1", 5, 5),
            stamp("af_win_louver", 8, 5),
            stamp("af_win_casement_lit", 4, 6),
            stamp("af_win_casement_lit", 6, 6),
            stamp("af_win_casement_lit", 8, 6),
            stamp("m073_prop_balc_2x1", 4, 7),
            stamp("m073_prop_balc_2x1", 7, 7),
            stamp("m073_awning_ankara_2x1", 4, 8),
            stamp("m073_awning_ankara_2x1", 7, 8),
            stamp("m073_door_market_2x1", 4, 9),
            stamp("af_win_breeze", 6, 9),
            stamp("m073_door_market_2x1", 7, 9),
            # Left 2F teal Ankara textile wing (3x7 at x=0..2, y=3..9)
            *sloped_roof("af_roof_tin_blue", 0, 3, 3, rows=2),
            *wall_rows("af_wall_bokaap_teal", 0, 5, 10, 3),
            stamp("m073_sign_barber_1x2", 0, 5),
            stamp("af_win_louver", 1, 5),
            stamp("af_win_casement_lit", 1, 7),
            stamp("af_awning_yellow_2x1", 1, 8),
            stamp("m073_win_ankara_2x1", 1, 9),
            # Right 2F whitewashed produce & craft wing (3x7 at x=10..12, y=3..9)
            *sloped_roof("af_roof_tin_rust", 10, 3, 3, rows=2),
            *wall_rows("af_wall_white", 10, 5, 10, 3),
            stamp("af_win_louver", 11, 5),
            stamp("m073_sign_barber_1x2", 12, 5),
            stamp("af_win_casement_lit", 11, 7),
            stamp("af_awning_red_2x1", 10, 8),
            stamp("af_win_shop_2x1", 10, 9),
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
