"""Global Modern 2,000 Pack `m052_sea_tube_houses` — Southeast Asian Narrow Tube Houses (`Nhà Ống`) & Street Shops (20 buildings).

Generates:
- 6 bespoke Hanoi / Ho Chi Minh / Bangkok tube-house 16px modular parts (`m052_*`) in
  `tiledata/modern-city/global2000/packs/m052_sea_tube_houses/parts/`
- 20 distinct Southeast Asian narrow multi-story tube houses (`Nhà Ống`) & street shops
  (widths 4..9, heights 7..12) compiled through `build_modern_pack(...)` into
  2-layer RPG Maker tiles, assembled PNGs, contact sheet, and `manifest.json`.

Run:
    PYTHONPATH=harness/building-gen python3 scripts/content/modern-bgen-v2/packs/m052_sea_tube_houses.py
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
    verify_modern_part,
)

PACK_ID = "m052_sea_tube_houses"
PACK_CODE = "m052"
REGION = "sea"
PACK_TITLE = "동남아 하노이·호치민 튜브하우스 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# Pixel Helpers & Strict Bespoke Part Verification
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
    """Verify opaque pixels of a bespoke part form a single 8-connected island."""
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
# 6 Bespoke Southeast Asian Tube-House Parts (`m052_*`)
# ---------------------------------------------------------------------------

def _make_m052_win_tiger_cage_1x1() -> Image.Image:
    """16x16 iconic Hanoi/Saigon iron-grill 'tiger-cage' (`chuồng cọp`) cantilevered balcony window."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    st_out, st_lo, st_mid, st_hi = rc("steel", 1), rc("steel", 2), rc("steel", 4), rc("steel", 5)
    co_lo, co_mid, co_hi = rc("concrete", 2), rc("concrete", 4), rc("concrete", 6)
    gl_lo, gl_mid, gl_hi = rc("glass", 1), rc("glass", 3), rc("glass", 5)
    yl_mid, yl_hi = rc("yellow", 3), rc("yellow", 5)
    fg_lo, fg_mid, fg_hi = rc("foliage", 2), rc("foliage", 4), rc("foliage", 6)
    rt_mid = rc("rooftile", 4)

    # Top cantilevered tin awning hood over the cage (y=1..3)
    _fill(im, 1, 1, 15, 3, st_out)
    _fill(im, 2, 1, 14, 2, st_hi)
    _fill(im, 2, 2, 14, 3, st_mid)

    # Recessed interior casement window behind the security grill (x=2..14, y=3..12)
    _fill(im, 2, 3, 14, 13, st_out)
    _fill(im, 3, 4, 13, 12, gl_lo)
    _fill(im, 4, 5, 8, 11, gl_mid)
    _fill(im, 8, 5, 12, 11, yl_mid)  # warm interior lamp glow on right pane
    _fill(im, 9, 6, 11, 10, yl_hi)
    _set(im, 5, 7, gl_hi)
    _set(im, 6, 6, gl_hi)

    # Cantilevered welded iron 'tiger-cage' security lattice bars (x=1..15, y=3..13)
    _fill(im, 1, 3, 2, 14, st_out)
    _fill(im, 14, 3, 15, 14, st_out)
    for bx in (4, 7, 10, 12):
        _fill(im, bx, 3, bx + 1, 13, st_mid if bx in (4, 10) else st_lo)
    # Horizontal cross-bars of the security cage
    _fill(im, 1, 6, 15, 7, st_mid)
    _fill(im, 1, 10, 15, 11, st_mid)

    # Tiny terracotta potted herb tucked inside the cage sill (x=2..6, y=9..12)
    _fill(im, 3, 11, 6, 13, rt_mid)
    _set(im, 3, 10, fg_mid)
    _set(im, 4, 9, fg_hi)
    _set(im, 5, 10, fg_lo)

    # Concrete projecting balcony slab & underside cast shadow (y=13..15)
    _fill(im, 1, 13, 15, 14, co_hi)
    _fill(im, 1, 14, 15, 15, co_mid)
    _fill(im, 2, 15, 14, 16, co_lo)
    return im


def _make_m052_win_glass_balc_2x1() -> Image.Image:
    """32x16 modern HCMC / Bangkok sleek glass-balustrade townhouse balcony (2x1)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_lo, st_mid, st_hi = rc("steel", 1), rc("steel", 2), rc("steel", 4), rc("steel", 6)
    wh_mid, wh_hi = rc("white", 4), rc("white", 6)
    gl_lo, gl_mid, gl_hi, gl_top = rc("glass", 1), rc("glass", 3), rc("glass", 5), rc("glass", 6)
    tl_mid, tl_hi = rc("teal", 3), rc("teal", 5)
    yl_hi = rc("yellow", 5)
    fg_lo, fg_mid, fg_hi = rc("foliage", 2), rc("foliage", 4), rc("foliage", 6)
    co_lo, co_mid = rc("concrete", 2), rc("concrete", 4)

    # Crisp white architectural concrete brow lintel (y=1..2)
    _fill(im, 1, 1, 31, 2, wh_hi)
    _fill(im, 1, 2, 31, 3, co_mid)

    # Wide dark-aluminum sliding French balcony doors (x=2..30, y=3..11)
    _fill(im, 2, 3, 30, 12, st_out)
    _fill(im, 3, 3, 29, 11, gl_lo)
    # Three sleek glass sliding panels
    _fill(im, 4, 4, 11, 11, gl_mid)
    _fill(im, 12, 4, 20, 11, gl_mid)
    _fill(im, 21, 4, 28, 11, gl_lo)
    # Warm indoor ceiling light peeking through center bay
    _fill(im, 13, 5, 19, 8, yl_hi)
    # Diagonal specular reflections on glass doors
    for k in range(4):
        _set(im, 5 + k, 8 - k, gl_hi)
        _set(im, 22 + k, 8 - k, gl_hi)
    # Slim vertical aluminum mullions
    _fill(im, 11, 3, 12, 11, st_lo)
    _fill(im, 20, 3, 21, 11, st_lo)

    # Frameless cyan-glass balcony balustrade with brushed steel handrail (y=9..14)
    _fill(im, 1, 9, 31, 10, st_hi)
    _fill(im, 1, 10, 31, 14, tl_mid)
    _fill(im, 2, 10, 30, 11, gl_top)
    _fill(im, 2, 11, 30, 13, gl_hi)
    # Glass panel stanchion dividers
    for sx in (1, 10, 21, 30):
        _fill(im, sx, 9, sx + 1, 14, st_lo)
    # Specular streaks across glass railing
    for sx in (4, 14, 24):
        _set(im, sx, 11, wh_hi)
        _set(im, sx + 1, 12, wh_hi)

    # Corner tropical fern planter on left balcony end (x=2..6, y=7..10)
    _fill(im, 2, 8, 6, 10, fg_lo)
    _fill(im, 3, 7, 6, 9, fg_mid)
    _set(im, 3, 7, fg_hi)
    _set(im, 5, 8, fg_hi)

    # Clean white cantilever slab + cast shadow (y=13..15)
    _fill(im, 1, 13, 31, 14, wh_mid)
    _fill(im, 1, 14, 31, 15, co_lo)
    return im


def _make_m052_sign_pho_red_2x1() -> Image.Image:
    """32x16 classic Vietnamese crimson-and-yellow street eatery signboard (`PHỞ / BÚN CHẢ`)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_lo, st_mid, st_hi = rc("steel", 1), rc("steel", 3), rc("steel", 5)
    rd_out, rd_lo, rd_mid, rd_hi = rc("red", 0), rc("red", 1), rc("red", 3), rc("red", 4)
    yl_mid, yl_hi, yl_top = rc("yellow", 3), rc("yellow", 4), rc("yellow", 5)
    wh_hi = rc("white", 6)
    og_hi = rc("orange", 4)

    # Top mounting brackets & metal signboard casing (x=1..31, y=1..15)
    _fill(im, 4, 1, 7, 3, st_lo)
    _fill(im, 25, 1, 28, 3, st_lo)
    _fill(im, 1, 2, 31, 15, st_lo)
    _fill(im, 2, 2, 30, 3, st_hi)
    _fill(im, 2, 3, 30, 14, rd_lo)

    # Bright golden-yellow inner border trim
    _fill(im, 2, 3, 30, 4, yl_hi)
    _fill(im, 2, 13, 30, 14, yl_mid)
    _fill(im, 2, 4, 3, 13, yl_hi)
    _fill(im, 29, 4, 30, 13, yl_mid)

    # Crimson signboard field (x=3..29, y=4..13)
    _fill(im, 3, 4, 29, 13, rd_mid)
    _fill(im, 3, 4, 29, 6, rd_hi)

    # Left circular steaming pho bowl emblem (x=4..11, y=5..12)
    _fill(im, 4, 5, 11, 12, rd_out)
    _fill(im, 5, 8, 10, 11, wh_hi)   # white noodle bowl
    _fill(im, 6, 11, 9, 12, yl_top)  # bowl foot
    _fill(im, 5, 8, 10, 9, og_hi)    # golden broth rim
    _set(im, 6, 6, wh_hi)            # rising steam wisps
    _set(im, 7, 7, yl_top)
    _set(im, 9, 6, wh_hi)

    # Crisp stylized `PHỞ` bold yellow lettering strokes (x=13..28, y=5..11)
    # 'P'
    _fill(im, 13, 5, 14, 11, yl_top)
    _fill(im, 14, 5, 16, 6, yl_top)
    _fill(im, 16, 5, 17, 8, yl_top)
    _fill(im, 14, 8, 16, 9, yl_top)
    # 'H'
    _fill(im, 18, 5, 19, 11, yl_top)
    _fill(im, 19, 7, 21, 8, yl_top)
    _fill(im, 21, 5, 22, 11, yl_top)
    # 'Ở'
    _fill(im, 24, 6, 28, 11, yl_top)
    _fill(im, 25, 7, 27, 10, rd_mid)
    _set(im, 26, 5, wh_hi)  # diacritic horn/hook accent
    _set(im, 27, 5, yl_top)
    # Bottom thin white sub-line
    _fill(im, 13, 12, 28, 13, wh_hi)
    return im


def _make_m052_sign_tube_vert_1x2() -> Image.Image:
    """16x32 vertical Southeast Asian blue/teal & yellow illuminated street-shop blade sign."""
    im = Image.new("RGBA", (16, 32), TRANSPARENT)
    st_lo, st_mid, st_hi = rc("steel", 1), rc("steel", 3), rc("steel", 5)
    bl_lo, bl_mid, bl_hi, bl_top = rc("blue", 1), rc("blue", 2), rc("blue", 4), rc("blue", 5)
    tl_hi = rc("teal", 5)
    yl_hi, yl_top = rc("yellow", 4), rc("yellow", 5)
    wh_hi = rc("white", 6)

    # Dual iron wall-mounting side brackets (y=6..8 and y=23..25)
    for by in (6, 23):
        _fill(im, 0, by, 4, by + 3, st_lo)
        _fill(im, 1, by + 1, 3, by + 2, st_hi)
        _fill(im, 13, by + 1, 16, by + 3, st_lo)
        _fill(im, 13, by + 1, 15, by + 2, st_mid)

    # Tall rectangular aluminum-framed lightbox (x=3..14, y=1..31)
    _fill(im, 3, 1, 14, 31, st_lo)
    _fill(im, 4, 2, 13, 30, bl_lo)

    # Top glowing yellow header crown (y=2..6)
    _fill(im, 4, 2, 13, 6, yl_hi)
    _fill(im, 5, 3, 12, 5, yl_top)
    _fill(im, 6, 3, 11, 4, wh_hi)

    # Cobalt-blue illuminated vertical field with bright teal edge trim (y=6..28)
    _fill(im, 4, 6, 13, 28, bl_mid)
    _fill(im, 4, 6, 5, 28, tl_hi)
    _fill(im, 12, 6, 13, 28, bl_hi)

    # Stacked crisp white & yellow street-shop lettering bands (y=8..26)
    for idx, gy in enumerate((8, 13, 18, 23)):
        col = wh_hi if idx % 2 == 0 else yl_top
        _fill(im, 6, gy, 11, gy + 1, col)
        _fill(im, 7, gy + 1, 10, gy + 3, col)
        _set(im, 8, gy + 2, bl_mid)

    # Bottom yellow/steel cap (y=28..30)
    _fill(im, 4, 28, 13, 30, yl_hi)
    _fill(im, 5, 28, 12, 29, wh_hi)
    return im


def _make_m052_door_scooter_bay_2x1() -> Image.Image:
    """32x16 wide street-level tube-house roller-shutter workshop / cafe bay (flush bottom y=15)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_lo, st_mid, st_hi = rc("steel", 0), rc("steel", 2), rc("steel", 4), rc("steel", 5)
    tl_lo, tl_mid, tl_hi = rc("teal", 1), rc("teal", 3), rc("teal", 5)
    co_lo, co_mid, co_hi = rc("concrete", 2), rc("concrete", 4), rc("concrete", 6)
    ik_lo, ik_mid = rc("ink", 0), rc("ink", 1)
    yl_mid, yl_hi = rc("yellow", 3), rc("yellow", 5)
    rd_mid, rd_hi = rc("red", 3), rc("red", 4)
    bl_hi = rc("blue", 4)
    wh_hi = rc("white", 6)

    # Outer concrete jambs & rolled-up teal metal shutter hood (y=0..4)
    _fill(im, 1, 0, 31, 16, co_lo)
    _fill(im, 1, 0, 31, 4, tl_lo)
    _fill(im, 2, 1, 30, 3, tl_mid)
    _fill(im, 2, 1, 30, 2, tl_hi)  # sunlit top shutter slat
    # Vertical side jamb columns (x=1..3 and x=29..31)
    _fill(im, 1, 4, 3, 15, co_hi)
    _fill(im, 29, 4, 31, 15, co_mid)

    # Deep recessed street-level shop interior (x=3..29, y=4..14)
    _fill(im, 3, 4, 29, 14, ik_mid)
    # Warm fluorescent shop ceiling tube glow (y=4..6)
    _fill(im, 8, 5, 24, 6, yl_hi)
    _fill(im, 11, 5, 21, 6, wh_hi)
    # Illuminated warm tiled rear wall inside bay (x=6..26, y=6..12)
    _fill(im, 6, 6, 26, 12, yl_mid)
    _fill(im, 7, 7, 25, 11, co_hi)
    # Side shadow walls for authentic 3/4 depth
    _fill(im, 3, 4, 6, 14, ik_lo)
    _fill(im, 26, 4, 29, 14, ik_lo)

    # Parked mini red motor-scooter silhouette on left side (x=7..14, y=9..14)
    _fill(im, 8, 9, 12, 10, st_hi)    # handlebars
    _fill(im, 9, 10, 12, 13, rd_mid)  # red legshield/chassis
    _set(im, 10, 10, wh_hi)           # headlight
    _set(im, 10, 11, rd_hi)
    _fill(im, 8, 12, 13, 14, st_out)  # wheel/tire base
    _set(im, 10, 13, st_mid)

    # Iconic Vietnamese low blue & red plastic sidewalk stools on right (x=17..24, y=11..14)
    _fill(im, 17, 11, 20, 12, bl_hi)
    _set(im, 17, 12, st_lo)
    _set(im, 19, 12, st_lo)
    _fill(im, 21, 11, 24, 12, rd_hi)
    _set(im, 21, 12, st_lo)
    _set(im, 23, 12, st_lo)

    # Checkered tiled street-ramp threshold flush on bottom row (y=14..16)
    _fill(im, 1, 14, 31, 16, co_mid)
    for tx in range(2, 30, 2):
        _set(im, tx, 14, co_hi)
        _set(im, tx + 1, 15, st_lo)
    return im


def _make_m052_prop_inox_tank_1x1() -> Image.Image:
    """16x16 iconic Vietnamese horizontal stainless-steel ('Inox') rooftop water tank on steel tripod."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    st_out, st_lo, st_mid, st_hi = rc("steel", 1), rc("steel", 2), rc("steel", 4), rc("steel", 5)
    cw_lo, cw_mid, cw_hi = rc("coolwhite", 2), rc("coolwhite", 4), rc("coolwhite", 5)
    wh_hi = rc("white", 6)
    bl_mid = rc("blue", 3)

    # Angled stainless steel cradle stand & cross-brace grounded at y=10..15
    _fill(im, 3, 10, 5, 15, st_out)
    _fill(im, 11, 10, 13, 15, st_out)
    _fill(im, 4, 10, 5, 14, st_mid)
    _fill(im, 11, 10, 12, 14, st_lo)
    _fill(im, 4, 12, 12, 13, st_mid)  # horizontal tie-bar
    _fill(im, 3, 14, 6, 15, st_lo)    # left foot pad
    _fill(im, 10, 14, 13, 15, st_lo)  # right foot pad

    # Horizontal cylindrical ribbed Inox tank body (x=1..15, y=4..11)
    _fill(im, 2, 4, 14, 11, st_out)
    _fill(im, 1, 5, 15, 10, st_out)   # rounded domed end caps
    _fill(im, 2, 5, 14, 10, cw_mid)
    # Cylindrical top-left bright specular strip & lower curvature shade
    _fill(im, 3, 5, 13, 6, wh_hi)
    _fill(im, 2, 6, 14, 7, cw_hi)
    _fill(im, 2, 8, 14, 9, st_mid)
    _fill(im, 3, 9, 13, 10, cw_lo)
    # Domed left/right end highlights
    _fill(im, 2, 6, 3, 9, cw_hi)
    _fill(im, 13, 6, 14, 9, st_lo)
    # Vertical reinforcing Inox crimp ribs + tiny brand stripe
    for rx in (5, 10):
        _fill(im, rx, 5, rx + 1, 10, st_lo)
        _set(im, rx, 5, st_hi)
    _fill(im, 7, 7, 9, 8, bl_mid)  # subtle blue brand decal (Sơn Hà / Tân Á style)

    # Top circular inspection hatch cap (x=6..10, y=2..5)
    _fill(im, 6, 3, 10, 5, st_out)
    _fill(im, 7, 3, 9, 4, wh_hi)
    return im


def build_bespoke_parts() -> list[str]:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    builders = {
        "m052_win_tiger_cage_1x1": _make_m052_win_tiger_cage_1x1,
        "m052_win_glass_balc_2x1": _make_m052_win_glass_balc_2x1,
        "m052_sign_pho_red_2x1": _make_m052_sign_pho_red_2x1,
        "m052_sign_tube_vert_1x2": _make_m052_sign_tube_vert_1x2,
        "m052_door_scooter_bay_2x1": _make_m052_door_scooter_bay_2x1,
        "m052_prop_inox_tank_1x1": _make_m052_prop_inox_tank_1x1,
    }
    created: list[str] = []
    for pid, fn in builders.items():
        im = fn()
        _check_single_component(im, pid)
        info = verify_modern_part(im, pid)
        assert info["dark0Ratio"] <= 0.32, f"{pid}: dark0Ratio={info['dark0Ratio']} > 0.32"
        save_modern_part(im, PARTS_DIR / f"{pid}.png", check_dark0=True)
        created.append(pid)
    return created


# ---------------------------------------------------------------------------
# Recipe Macro Helpers (Guaranteed >= 2 Roof Rows & Clean 3/4 Layering)
# ---------------------------------------------------------------------------

def deck_block(prefix: str, x: int, y: int, w: int, h: int) -> dict[str, Any]:
    assert h >= 2, f"Roof deck at ({x},{y}) must have >= 2 rows (got {h})"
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


def sloped_roof_block(prefix: str, x: int, y: int, w: int, h: int = 2) -> list[dict[str, Any]]:
    assert h >= 2, f"Sloped roof at ({x},{y}) must have >= 2 rows (got {h})"
    ops: list[dict[str, Any]] = [
        {
            "macro": "wall_span", "x": x, "y": y, "w": w,
            "left": f"{prefix}_ridge_l", "mids": [f"{prefix}_ridge_m"], "right": f"{prefix}_ridge_r",
        },
    ]
    for ry in range(y + 1, y + h - 1):
        ops.append({
            "macro": "wall_span", "x": x, "y": ry, "w": w,
            "left": f"{prefix}_slope_l", "mids": [f"{prefix}_slope_mA", f"{prefix}_slope_mB"], "right": f"{prefix}_slope_r",
        })
    ops.append({
        "macro": "wall_span", "x": x, "y": y + h - 1, "w": w,
        "left": f"{prefix}_eave_l", "mids": [f"{prefix}_eave_m"], "right": f"{prefix}_eave_r",
    })
    return ops


def wall_rows(prefix: str, x: int, y0: int, y1: int, w: int, *, ground_floor: bool = False) -> list[dict[str, Any]]:
    """Build wall spans for y in [y0, y1). If ground_floor=True, uses `_gf_` on y1 - 1."""
    ops: list[dict[str, Any]] = []
    for y in range(y0, y1):
        if ground_floor and y == y1 - 1:
            ops.append({
                "macro": "wall_span", "x": x, "y": y, "w": w,
                "left": f"{prefix}_gf_l", "mids": [f"{prefix}_gf_m"], "right": f"{prefix}_gf_r",
            })
        else:
            ops.append({
                "macro": "wall_span", "x": x, "y": y, "w": w,
                "left": f"{prefix}_l", "mids": [f"{prefix}_mA", f"{prefix}_mB"], "right": f"{prefix}_r",
            })
    return ops


def p(part: str, x: int, y: int) -> dict[str, Any]:
    return {"part": part, "x": x, "y": y}


def win_row(part: str, xs: list[int], y: int) -> list[dict[str, Any]]:
    return [p(part, x, y) for x in xs]


# ---------------------------------------------------------------------------
# 20 Distinct Hanoi / Ho Chi Minh / Bangkok Tube Houses (`Nhà Ống`) & Street Shops
# ---------------------------------------------------------------------------

def build_20_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. 4-wide tall Hanoi concrete tube house (4x11)
    b01_stamps = [
        deck_block("sea_deck_conc", 0, 0, 4, 2),
        *wall_rows("sea_wall_conc", 0, 2, 11, 4, ground_floor=True),
        # Grounded rooftop Inox tank & satellite dish on solid deck (y=0..1)
        p("m052_prop_inox_tank_1x1", 1, 0),
        p("sea_prop_sat_dish", 2, 1),
        # Tall narrow 4-wide Hanoi tiger-cage & breeze-block facade
        *win_row("m052_win_tiger_cage_1x1", [1, 2], 3),
        *win_row("sea_win_breeze", [1, 2], 5),
        *win_row("m052_win_tiger_cage_1x1", [1, 2], 7),
        p("sea_prop_ac_unit", 3, 6),
        p("sea_awning_tarp_blue_2x1", 1, 9),
        # Ground metal roller shutter (y=10)
        p("sea_door_shutter_2x1", 1, 10),
    ]
    buildings.append({
        "id": "m052_01_hanoi_concrete_tube",
        "nameKo": "하노이 협소 콘크리트 튜브하우스",
        "nameEn": "4-Wide Tall Hanoi Concrete Tube House",
        "category": "residential",
        "style": "hanoi_tube_house",
        "interior": "house",
        "width": 4, "height": 11,
        "doorEvents": [{"x": 1, "y": 10, "w": 2, "h": 1}],
        "tags": ["하노이", "베트남", "튜브하우스", "냐옹", "협소주택", "hanoi", "vietnam", "tube-house", "nha-ong", "narrow"],
        "stamps": b01_stamps,
    })

    # 2. Pho noodle ground-floor tube house (5x9)
    b02_stamps = [
        *sloped_roof_block("sea_roof_tin_red", 0, 0, 5, 2),
        *wall_rows("sea_wall_yellow", 0, 2, 9, 5, ground_floor=True),
        # Classic yellow plaster upper living quarters
        *win_row("sea_win_louver", [1, 3], 3),
        p("sea_win_casement_lit", 2, 3),
        *win_row("sea_win_balc", [1, 3], 5),
        # Iconic red-yellow PHỞ signboard, side blade & orange tarp awning
        p("sea_sign_vert_1x2", 4, 3),
        p("m052_sign_pho_red_2x1", 1, 6),
        p("sea_awning_tarp_orange_2x1", 1, 7),
        p("sea_prop_ac_unit", 3, 7),
        # Ground open noodle bay with stools & potted palm (y=8)
        p("m052_door_scooter_bay_2x1", 1, 8),
        p("sea_prop_palm_planter_1x1", 3, 8),
    ]
    buildings.append({
        "id": "m052_02_pho_noodle_tube",
        "nameKo": "베트남 쌀국수(퍼) 튜브하우스",
        "nameEn": "Pho Noodle Ground-Floor Tube House",
        "category": "dining",
        "style": "hanoi_pho_shop",
        "interior": "restaurant",
        "width": 5, "height": 9,
        "doorEvents": [{"x": 1, "y": 8, "w": 2, "h": 1}],
        "tags": ["쌀국수", "퍼", "하노이", "베트남", "식당", "튜브하우스", "pho", "noodle", "vietnam", "street-food"],
        "stamps": b02_stamps,
    })

    # 3. Banh mi & egg-coffee narrow shop (5x8)
    b03_stamps = [
        *sloped_roof_block("sea_roof_terra", 0, 0, 5, 2),
        *wall_rows("sea_wall_teal", 0, 2, 8, 5, ground_floor=True),
        # Colonial-era arched & bougainvillea balcony cafe facade
        *win_row("sea_win_arched", [1, 3], 3),
        p("sea_win_casement_lit", 2, 3),
        *win_row("sea_win_balc", [1, 2, 3], 5),
        # Cafe signage & striped veranda awning
        p("m052_sign_tube_vert_1x2", 0, 3),
        p("sea_sign_market_2x1", 1, 2),
        p("sea_awning_striped_2x1", 1, 6),
        # Ground arched colonial cafe entrance + palm planter (y=7)
        p("sea_door_fivefoot_2x1", 1, 7),
        p("sea_prop_palm_planter_1x1", 3, 7),
    ]
    buildings.append({
        "id": "m052_03_banhmi_egg_coffee",
        "nameKo": "반미·에그커피 협소 카페",
        "nameEn": "Banh Mi & Egg-Coffee Narrow Shop",
        "category": "dining",
        "style": "hanoi_cafe_tube",
        "interior": "cafe",
        "width": 5, "height": 8,
        "doorEvents": [{"x": 1, "y": 7, "w": 2, "h": 1}],
        "tags": ["반미", "에그커피", "베트남카페", "하노이", "호치민", "banh-mi", "egg-coffee", "cafe", "vietnam"],
        "stamps": b03_stamps,
    })

    # 4. Motor-scooter repair tube house (5x7)
    b04_stamps = [
        deck_block("sea_deck_metal", 0, 0, 5, 2),
        *wall_rows("sea_wall_conc", 0, 2, 7, 5, ground_floor=True),
        # Grounded rooftop Inox tank & condenser
        p("m052_prop_inox_tank_1x1", 1, 0),
        p("sea_prop_ac_unit", 3, 0),
        # Workshop ventilation breeze-blocks & upper tiger-cage living room
        *win_row("sea_win_breeze", [1, 2, 3], 2),
        *win_row("m052_win_tiger_cage_1x1", [1, 3], 4),
        p("m052_sign_tube_vert_1x2", 4, 2),
        p("sea_awning_tarp_blue_2x1", 1, 5),
        # Ground open scooter workshop bay + side living entrance (y=6)
        p("m052_door_scooter_bay_2x1", 1, 6),
        p("sea_door_wood_1x1", 3, 6),
    ]
    buildings.append({
        "id": "m052_04_scooter_repair_tube",
        "nameKo": "오토바이 수리점 튜브하우스",
        "nameEn": "Motor-Scooter Repair Tube House",
        "category": "commercial",
        "style": "sea_workshop_tube",
        "interior": "workshop",
        "width": 5, "height": 7,
        "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}, {"x": 3, "y": 6, "w": 1, "h": 1}],
        "tags": ["오토바이", "스쿠터", "수리점", "정비소", "튜브하우스", "scooter", "motorbike", "repair", "workshop"],
        "stamps": b04_stamps,
    })

    # 5. Breeze-block modernist Saigon tube house (6x10)
    b05_stamps = [
        deck_block("sea_deck_conc", 0, 0, 6, 2),
        *wall_rows("gl_wall_civic_white", 0, 2, 8, 6, ground_floor=False),
        *wall_rows("sea_wall_conc", 0, 8, 10, 6, ground_floor=True),
        # Grounded rooftop solar water heater, Inox tank & terrace palm
        p("sea_prop_solar_2x1", 1, 0),
        p("m052_prop_inox_tank_1x1", 4, 0),
        p("sea_prop_palm_planter_1x1", 3, 1),
        # Saigon mid-century modernist full breeze-block & staggered glass balconies
        *win_row("sea_win_breeze", [1, 2, 3, 4], 3),
        p("m052_win_glass_balc_2x1", 1, 5),
        *win_row("sea_win_breeze", [3, 4], 5),
        *win_row("sea_win_breeze", [1, 2], 7),
        p("m052_win_glass_balc_2x1", 3, 7),
        # Ground minimalist glass entry & gallery display window (y=9)
        p("sea_door_glass_2x1", 1, 9),
        p("sea_win_shop_2x1", 3, 9),
    ]
    buildings.append({
        "id": "m052_05_saigon_breeze_modernist",
        "nameKo": "사이공 브리즈블록 모더니스트 주택",
        "nameEn": "Breeze-Block Modernist Saigon Tube House",
        "category": "residential",
        "style": "saigon_modernist",
        "interior": "modern_house",
        "width": 6, "height": 10,
        "doorEvents": [{"x": 1, "y": 9, "w": 2, "h": 1}],
        "tags": ["사이공", "호치민", "브리즈블록", "모더니즘", "튜브하우스", "saigon", "hcmc", "breeze-block", "modernist"],
        "stamps": b05_stamps,
    })

    # 6. Pastel yellow 4F narrow residence (4x10)
    b06_stamps = [
        *sloped_roof_block("sea_roof_terra", 0, 0, 4, 2),
        *wall_rows("sea_wall_yellow", 0, 2, 10, 4, ground_floor=True),
        # Classic French-Indochina ochre-yellow 4F facade
        *win_row("sea_win_arched", [1, 2], 3),
        *win_row("sea_win_balc", [1, 2], 5),
        *win_row("sea_win_louver", [1, 2], 7),
        p("sea_awning_striped_2x1", 1, 8),
        # Ground teak double-leaf residence door (y=9)
        p("sea_door_teak_2x1", 1, 9),
    ]
    buildings.append({
        "id": "m052_06_pastel_yellow_4f",
        "nameKo": "파스텔 옐로 4층 협소 주택",
        "nameEn": "Pastel Yellow 4F Narrow Residence",
        "category": "residential",
        "style": "hanoi_colonial_tube",
        "interior": "house",
        "width": 4, "height": 10,
        "doorEvents": [{"x": 1, "y": 9, "w": 2, "h": 1}],
        "tags": ["파스텔옐로", "하노이구시가지", "4층주택", "협소주택", "튜브하우스", "pastel-yellow", "hanoi", "residence", "narrow"],
        "stamps": b06_stamps,
    })

    # 7. Rooftop-garden terrace tube house (6x9)
    b07_stamps = [
        # Full-width lower volume with lush rooftop garden terrace (x=0..5, roof y=3..4)
        deck_block("sea_deck_garden", 0, 3, 6, 2),
        *wall_rows("gl_wall_civic_white", 0, 5, 7, 6, ground_floor=False),
        *wall_rows("sea_wall_teak", 0, 7, 9, 6, ground_floor=True),
        # Stepped upper-left tropical pavilion tower (x=0..3, roof y=0..1, walls y=2..5)
        deck_block("sea_deck_garden", 0, 0, 4, 2),
        *wall_rows("gl_wall_civic_white", 0, 2, 5, 4, ground_floor=False),
        # Grounded tropical garden planters strictly on solid garden deck cells
        p("sea_prop_palm_planter_1x1", 1, 0),
        p("sea_prop_palm_planter_1x1", 2, 0),
        p("sea_prop_palm_planter_1x1", 4, 3),
        p("sea_prop_ac_unit", 5, 4),
        # Upper tower & lower terrace windows (clean 1-row slab separation)
        *win_row("sea_win_breeze", [1, 2], 3),
        p("m052_win_glass_balc_2x1", 1, 5),
        p("sea_win_balc", 4, 5),
        *win_row("sea_win_casement_lit", [1, 4], 7),
        # Ground teak courtyard doorway & garden window (y=8)
        p("sea_door_teak_2x1", 1, 8),
        p("sea_win_shop_2x1", 3, 8),
    ]
    buildings.append({
        "id": "m052_07_rooftop_garden_tube",
        "nameKo": "옥상 정원 테라스 튜브하우스",
        "nameEn": "Rooftop-Garden Terrace Tube House",
        "category": "residential",
        "style": "tropical_green_tube",
        "interior": "modern_house",
        "width": 6, "height": 9,
        "doorEvents": [{"x": 1, "y": 8, "w": 2, "h": 1}],
        "tags": ["옥상정원", "테라스", "에코하우스", "호치민", "방콕", "rooftop-garden", "terrace", "eco-house", "tropical"],
        "stamps": b07_stamps,
    })

    # 8. Corner alley convenience tube house (6x8)
    b08_stamps = [
        deck_block("sea_deck_conc", 0, 0, 6, 2),
        *wall_rows("sea_wall_teal", 0, 2, 6, 6, ground_floor=False),
        *wall_rows("gl_wall_civic_white", 0, 6, 8, 6, ground_floor=True),
        # Grounded rooftop tank, AC & dish
        p("sea_prop_water_tank", 1, 0),
        p("sea_prop_ac_unit", 3, 0),
        p("sea_prop_sat_dish", 4, 1),
        # Lived-in flats above bustling alley mini-mart
        *win_row("m052_win_tiger_cage_1x1", [1, 4], 3),
        *win_row("sea_win_casement_lit", [2, 3], 3),
        *win_row("sea_win_louver", [1, 2, 4], 5),
        # Dual vertical signs & twin blue/orange tarps
        p("m052_sign_tube_vert_1x2", 0, 3),
        p("sea_sign_vert_1x2", 5, 3),
        p("sea_awning_tarp_blue_2x1", 1, 6),
        p("sea_awning_tarp_orange_2x1", 3, 6),
        # Dual corner mini-mart doors (y=7)
        p("sea_door_glass_2x1", 1, 7),
        p("sea_door_shutter_2x1", 3, 7),
    ]
    buildings.append({
        "id": "m052_08_corner_alley_mart",
        "nameKo": "골목 코너 편의점 튜브하우스",
        "nameEn": "Corner Alley Convenience Tube House",
        "category": "commercial",
        "style": "sea_corner_mart",
        "interior": "convenience_store",
        "width": 6, "height": 8,
        "doorEvents": [{"x": 1, "y": 7, "w": 2, "h": 1}, {"x": 3, "y": 7, "w": 2, "h": 1}],
        "tags": ["골목상점", "편의점", "잡화점", "방콕", "호치민", "convenience", "alley-mart", "corner-shop", "tap-hoa"],
        "stamps": b08_stamps,
    })

    # 9. Tailor & ao-dai boutique tube house (5x9)
    b09_stamps = [
        *sloped_roof_block("sea_roof_terra", 0, 0, 5, 2),
        *wall_rows("sea_wall_pink", 0, 2, 9, 5, ground_floor=True),
        # Pastel rose silk-tailor facade with arched & balcony bays
        *win_row("sea_win_arched", [1, 2, 3], 3),
        *win_row("sea_win_balc", [1, 3], 5),
        p("sea_win_casement_lit", 2, 5),
        # Boutique signboard, blade & striped awning
        p("sea_sign_vert_1x2", 0, 4),
        p("sea_sign_market_2x1", 1, 6),
        p("sea_awning_striped_2x1", 1, 7),
        # Ground ornate arched boutique entrance & potted palm (y=8)
        p("sea_door_fivefoot_2x1", 1, 8),
        p("sea_prop_palm_planter_1x1", 3, 8),
    ]
    buildings.append({
        "id": "m052_09_aodai_tailor_boutique",
        "nameKo": "아오자이 양장점·부티크 튜브하우스",
        "nameEn": "Tailor & Ao-Dai Boutique Tube House",
        "category": "commercial",
        "style": "vietnam_boutique_tube",
        "interior": "boutique",
        "width": 5, "height": 9,
        "doorEvents": [{"x": 1, "y": 8, "w": 2, "h": 1}],
        "tags": ["아오자이", "양장점", "부티크", "의상실", "베트남", "ao-dai", "tailor", "boutique", "silk"],
        "stamps": b09_stamps,
    })

    # 10. Printing & photocopy street shop (5x8)
    b10_stamps = [
        deck_block("sea_deck_metal", 0, 0, 5, 2),
        *wall_rows("gl_wall_panelka", 0, 2, 6, 5, ground_floor=False),
        *wall_rows("sea_wall_conc", 0, 6, 8, 5, ground_floor=True),
        # Grounded rooftop Inox tank & AC unit
        p("m052_prop_inox_tank_1x1", 1, 0),
        p("sea_prop_ac_unit", 3, 1),
        # Utilitarian print-shop windows & breeze blocks
        *win_row("gl_win_casement", [1, 2, 3], 3),
        *win_row("sea_win_breeze", [1, 3], 5),
        p("sea_win_casement_lit", 2, 5),
        # Twin vertical commercial lightboxes & blue tarp
        p("m052_sign_tube_vert_1x2", 0, 3),
        p("m052_sign_tube_vert_1x2", 4, 3),
        p("gl_sign_civic_2x1", 1, 2),
        p("sea_awning_tarp_blue_2x1", 1, 6),
        # Ground shuttered print counter + side stairwell door (y=7)
        p("sea_door_shutter_2x1", 1, 7),
        p("gl_door_apt_1x1", 3, 7),
    ]
    buildings.append({
        "id": "m052_10_print_photocopy_shop",
        "nameKo": "인쇄·복사 골목 상가 튜브하우스",
        "nameEn": "Printing & Photocopy Street Shop",
        "category": "commercial",
        "style": "sea_print_shop",
        "interior": "shop",
        "width": 5, "height": 8,
        "doorEvents": [{"x": 1, "y": 7, "w": 2, "h": 1}, {"x": 3, "y": 7, "w": 1, "h": 1}],
        "tags": ["인쇄소", "복사점", "카피숍", "대학가", "튜브하우스", "printing", "photocopy", "copy-shop", "street-shop"],
        "stamps": b10_stamps,
    })

    # 11. 3F blue-tin-roof tube home (4x8)
    b11_stamps = [
        *sloped_roof_block("sea_roof_tin_blue", 0, 0, 4, 2),
        *wall_rows("sea_wall_teal", 0, 2, 8, 4, ground_floor=True),
        # Authentic 3F narrow family home with tiger-cage & wooden louvers
        *win_row("m052_win_tiger_cage_1x1", [1, 2], 3),
        *win_row("sea_win_louver", [1, 2], 5),
        p("sea_prop_ac_unit", 3, 4),
        p("sea_awning_tarp_blue_2x1", 1, 6),
        # Ground accordion-shutter family entry (y=7)
        p("sea_door_shutter_2x1", 1, 7),
    ]
    buildings.append({
        "id": "m052_11_blue_tin_3f_home",
        "nameKo": "파란 양철지붕 3층 튜브홈",
        "nameEn": "3F Blue-Tin-Roof Tube Home",
        "category": "residential",
        "style": "sea_tin_roof_home",
        "interior": "house",
        "width": 4, "height": 8,
        "doorEvents": [{"x": 1, "y": 7, "w": 2, "h": 1}],
        "tags": ["양철지붕", "함석지붕", "3층주택", "튜브하우스", "베트남", "blue-tin-roof", "corrugated", "3f-home"],
        "stamps": b11_stamps,
    })

    # 12. Glass-balcony modern HCMC townhouse (5x11)
    b12_stamps = [
        deck_block("sea_deck_conc", 0, 0, 5, 2),
        *wall_rows("gl_wall_civic_white", 0, 2, 9, 5, ground_floor=False),
        *wall_rows("sea_wall_teak", 0, 9, 11, 5, ground_floor=True),
        # Grounded rooftop stair penthouse & tropical palm planter (x=1..3, y=0..1)
        p("sea_prop_penthouse_2x2", 2, 0),
        p("sea_prop_palm_planter_1x1", 1, 1),
        # Contemporary staggered HCMC glass-balustrade balconies & breeze accents
        p("m052_win_glass_balc_2x1", 1, 3),
        p("sea_win_breeze", 3, 3),
        p("sea_win_breeze", 1, 5),
        p("m052_win_glass_balc_2x1", 2, 5),
        p("m052_win_glass_balc_2x1", 1, 7),
        p("sea_win_breeze", 3, 7),
        # Ground sleek glass townhouse entrance & palm accent (y=10)
        p("sea_door_glass_2x1", 1, 10),
        p("sea_prop_palm_planter_1x1", 3, 10),
    ]
    buildings.append({
        "id": "m052_12_hcmc_glass_townhouse",
        "nameKo": "호치민 글라스 발코니 모던 타운하우스",
        "nameEn": "Glass-Balcony Modern HCMC Townhouse",
        "category": "residential",
        "style": "hcmc_modern_townhouse",
        "interior": "modern_house",
        "width": 5, "height": 11,
        "doorEvents": [{"x": 1, "y": 10, "w": 2, "h": 1}],
        "tags": ["호치민", "타운하우스", "유리발코니", "모던주택", "튜브하우스", "hcmc", "glass-balcony", "townhouse", "modern"],
        "stamps": b12_stamps,
    })

    # 13. Electronics & phone repair tube house (5x9)
    b13_stamps = [
        deck_block("sea_deck_metal", 0, 0, 5, 2),
        *wall_rows("sea_wall_conc", 0, 2, 7, 5, ground_floor=False),
        *wall_rows("gl_wall_industrial", 0, 7, 9, 5, ground_floor=True),
        # Grounded rooftop comms antenna, dish & AC
        p("gl_prop_antenna", 1, 0),
        p("sea_prop_sat_dish", 3, 0),
        p("sea_prop_ac_unit", 2, 1),
        # Ribbon glass & security-cage upper tech workshop floors
        *win_row("gl_win_ribbon", [1, 2, 3], 3),
        *win_row("m052_win_tiger_cage_1x1", [1, 3], 5),
        p("sea_win_casement_lit", 2, 5),
        # Dense blue/yellow tech signage & awning
        p("m052_sign_tube_vert_1x2", 0, 2),
        p("m052_sign_tube_vert_1x2", 4, 4),
        p("gl_awning_blue_2x1", 1, 7),
        # Ground electronics shop entrance + side door (y=8)
        p("sea_door_glass_2x1", 1, 8),
        p("sea_door_wood_1x1", 3, 8),
    ]
    buildings.append({
        "id": "m052_13_phone_repair_tube",
        "nameKo": "전자·스마트폰 수리 튜브상가",
        "nameEn": "Electronics & Phone Repair Tube House",
        "category": "commercial",
        "style": "sea_tech_tube",
        "interior": "electronics_shop",
        "width": 5, "height": 9,
        "doorEvents": [{"x": 1, "y": 8, "w": 2, "h": 1}, {"x": 3, "y": 8, "w": 1, "h": 1}],
        "tags": ["전자상가", "스마트폰수리", "휴대폰가게", "방콕", "하노이", "electronics", "phone-repair", "mobile-shop"],
        "stamps": b13_stamps,
    })

    # 14. Street-food bun-cha eatery (6x7)
    b14_stamps = [
        *sloped_roof_block("sea_roof_tin_red", 0, 0, 6, 2),
        *wall_rows("sea_wall_yellow", 0, 2, 7, 6, ground_floor=True),
        # Cozy 2F dining room louvers & lit windows
        *win_row("sea_win_louver", [1, 4], 3),
        *win_row("sea_win_casement_lit", [2, 3], 3),
        # Crimson street-eatery banner & wide twin orange tarps
        p("m052_sign_pho_red_2x1", 2, 4),
        p("sea_awning_tarp_orange_2x1", 1, 5),
        p("sea_awning_tarp_orange_2x1", 3, 5),
        # Ground open grilled-pork eatery bay & display counter (y=6)
        p("m052_door_scooter_bay_2x1", 1, 6),
        p("sea_win_shop_2x1", 3, 6),
    ]
    buildings.append({
        "id": "m052_14_buncha_eatery_tube",
        "nameKo": "하노이 분짜 노포 튜브식당",
        "nameEn": "Street-Food Bun-Cha Eatery",
        "category": "dining",
        "style": "hanoi_eatery_tube",
        "interior": "restaurant",
        "width": 6, "height": 7,
        "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}],
        "tags": ["분짜", "하노이맛집", "노포", "길거리음식", "베트남식당", "bun-cha", "street-food", "eatery", "hanoi"],
        "stamps": b14_stamps,
    })

    # 15. Narrow boutique hostel (6x11)
    b15_stamps = [
        deck_block("sea_deck_garden", 0, 0, 6, 2),
        *wall_rows("sea_wall_pink", 0, 2, 9, 6, ground_floor=False),
        *wall_rows("sea_wall_teak", 0, 9, 11, 6, ground_floor=True),
        # Grounded rooftop bar stair-head penthouse & tropical palms (y=0..1)
        p("sea_prop_penthouse_2x2", 1, 0),
        p("sea_prop_palm_planter_1x1", 4, 0),
        p("sea_prop_palm_planter_1x1", 3, 1),
        # Multi-story traveler balconies & colonial arched rooms
        *win_row("sea_win_balc", [1, 2, 3, 4], 3),
        p("m052_win_glass_balc_2x1", 1, 5),
        *win_row("sea_win_arched", [3, 4], 5),
        *win_row("sea_win_arched", [1, 2], 7),
        p("m052_win_glass_balc_2x1", 3, 7),
        # Flanking boutique hostel vertical signs & striped awning
        p("sea_sign_vert_1x2", 0, 4),
        p("sea_sign_vert_1x2", 5, 4),
        p("sea_awning_striped_2x1", 2, 9),
        # Ground warm teak hostel lobby entrance & cafe window (y=10)
        p("sea_door_teak_2x1", 1, 10),
        p("sea_win_shop_2x1", 3, 10),
    ]
    buildings.append({
        "id": "m052_15_narrow_boutique_hostel",
        "nameKo": "구시가지 협소 부티크 호스텔",
        "nameEn": "Narrow Boutique Hostel",
        "category": "hospitality",
        "style": "sea_boutique_hostel",
        "interior": "hotel",
        "width": 6, "height": 11,
        "doorEvents": [{"x": 1, "y": 10, "w": 2, "h": 1}],
        "tags": ["호스텔", "게스트하우스", "부티크호텔", "하노이", "방콕", "hostel", "boutique-hotel", "backpacker"],
        "stamps": b15_stamps,
    })

    # 16. Barber & salon narrow block (4x9)
    b16_stamps = [
        deck_block("sea_deck_conc", 0, 0, 4, 2),
        *wall_rows("sea_wall_pink", 0, 2, 7, 4, ground_floor=False),
        *wall_rows("gl_wall_civic_white", 0, 7, 9, 4, ground_floor=True),
        # Grounded rooftop Inox tank & AC unit
        p("m052_prop_inox_tank_1x1", 1, 0),
        p("sea_prop_ac_unit", 2, 1),
        # Chic salon arched top floor & 2F glass-balcony studio
        *win_row("sea_win_arched", [1, 2], 3),
        p("m052_win_glass_balc_2x1", 1, 5),
        # Salon vertical blade & red street awning
        p("m052_sign_tube_vert_1x2", 0, 3),
        p("gl_awning_red_2x1", 1, 7),
        # Ground bright glass barber & salon door (y=8)
        p("sea_door_glass_2x1", 1, 8),
    ]
    buildings.append({
        "id": "m052_16_barber_salon_tube",
        "nameKo": "이발소·헤어살롱 협소 튜브빌딩",
        "nameEn": "Barber & Salon Narrow Block",
        "category": "commercial",
        "style": "sea_salon_tube",
        "interior": "salon",
        "width": 4, "height": 9,
        "doorEvents": [{"x": 1, "y": 8, "w": 2, "h": 1}],
        "tags": ["이발소", "미용실", "헤어살롱", "바버숍", "튜브하우스", "barber", "salon", "hair-salon", "narrow"],
        "stamps": b16_stamps,
    })

    # 17. Herbal tea & fruit-juice shop (5x7)
    b17_stamps = [
        *sloped_roof_block("sea_roof_tin_blue", 0, 0, 5, 2),
        *wall_rows("sea_wall_teak", 0, 2, 4, 5, ground_floor=False),
        *wall_rows("sea_wall_yellow", 0, 4, 7, 5, ground_floor=True),
        # Tropical upper balcony & timber shuttered window
        *win_row("sea_win_balc", [1, 3], 2),
        p("sea_win_louver", 2, 2),
        # Colorful herbal-tea market board & striped canopy
        p("sea_sign_market_2x1", 1, 4),
        p("sea_awning_striped_2x1", 1, 5),
        # Ground open juice-bar bay & tropical palm planter (y=6)
        p("m052_door_scooter_bay_2x1", 1, 6),
        p("sea_prop_palm_planter_1x1", 3, 6),
    ]
    buildings.append({
        "id": "m052_17_herbal_tea_juice_shop",
        "nameKo": "허브티·생과일주스 튜브상점",
        "nameEn": "Herbal Tea & Fruit-Juice Shop",
        "category": "dining",
        "style": "sea_juice_shop",
        "interior": "cafe",
        "width": 5, "height": 7,
        "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}],
        "tags": ["생과일주스", "사탕수수주스", "허브티", "음료가게", "동남아", "herbal-tea", "fruit-juice", "smoothie", "nuoc-mia"],
        "stamps": b17_stamps,
    })

    # 18. Twin narrow tube-house row (8x10)
    b18_stamps = [
        # Left tube house (x=0..3, height 10, sloped red tin roof y=0..1)
        *sloped_roof_block("sea_roof_tin_red", 0, 0, 4, 2),
        *wall_rows("sea_wall_yellow", 0, 2, 10, 4, ground_floor=True),
        # Right tube house (x=4..7, staggered height 8 at y=2..9, flat concrete deck y=2..3)
        deck_block("sea_deck_conc", 4, 2, 4, 2),
        *wall_rows("sea_wall_teal", 4, 4, 10, 4, ground_floor=True),
        # Grounded rooftop Inox tank & AC on right tube house deck (y=2..3)
        p("m052_prop_inox_tank_1x1", 5, 2),
        p("sea_prop_ac_unit", 6, 3),
        # Left tube house windows & street eatery awning
        *win_row("sea_win_louver", [1, 2], 3),
        *win_row("m052_win_tiger_cage_1x1", [1, 2], 5),
        p("m052_sign_pho_red_2x1", 1, 7),
        p("sea_awning_tarp_orange_2x1", 1, 8),
        # Right tube house breeze blocks, glass balcony & blue awning
        *win_row("sea_win_breeze", [5, 6], 5),
        p("m052_win_glass_balc_2x1", 5, 7),
        p("sea_awning_tarp_blue_2x1", 5, 8),
        # Ground paired street-level shopfronts (y=9)
        p("m052_door_scooter_bay_2x1", 1, 9),
        p("sea_door_shutter_2x1", 5, 9),
    ]
    buildings.append({
        "id": "m052_18_twin_tube_house_row",
        "nameKo": "쌍둥이 협소 튜브하우스 연립",
        "nameEn": "Twin Narrow Tube-House Row",
        "category": "residential",
        "style": "sea_twin_tube_row",
        "interior": "shophouse",
        "width": 8, "height": 10,
        "doorEvents": [{"x": 1, "y": 9, "w": 2, "h": 1}, {"x": 5, "y": 9, "w": 2, "h": 1}],
        "tags": ["쌍둥이주택", "연립튜브하우스", "하노이", "호치민", "주상복합", "twin-tube-house", "rowhouse", "nha-ong"],
        "stamps": b18_stamps,
    })

    # 19. Retro tiled Saigon narrow building (6x9)
    b19_stamps = [
        deck_block("sea_deck_conc", 0, 0, 6, 2),
        *wall_rows("sea_wall_teal", 0, 2, 5, 6, ground_floor=False),
        *wall_rows("sea_wall_pink", 0, 5, 7, 6, ground_floor=False),
        *wall_rows("sea_wall_conc", 0, 7, 9, 6, ground_floor=True),
        # Grounded rooftop tank, solar heater & AC unit
        p("sea_prop_water_tank", 1, 0),
        p("sea_prop_solar_2x1", 3, 0),
        p("sea_prop_ac_unit", 2, 1),
        # 1970s retro polychrome Saigon apartment bays
        *win_row("sea_win_breeze", [1, 4], 3),
        *win_row("sea_win_arched", [2, 3], 3),
        *win_row("m052_win_tiger_cage_1x1", [1, 2, 3, 4], 5),
        *win_row("sea_win_louver", [1, 4], 7),
        # Retro striped awning & vertical signboard
        p("sea_awning_striped_2x1", 2, 7),
        p("sea_sign_vert_1x2", 5, 4),
        # Ground five-foot arched arcade entry & shop window (y=8)
        p("sea_door_fivefoot_2x1", 1, 8),
        p("sea_win_shop_2x1", 3, 8),
    ]
    buildings.append({
        "id": "m052_19_retro_saigon_tiled",
        "nameKo": "레트로 타일 사이공 협소 빌딩",
        "nameEn": "Retro Tiled Saigon Narrow Building",
        "category": "residential",
        "style": "saigon_retro_tube",
        "interior": "apartment",
        "width": 6, "height": 9,
        "doorEvents": [{"x": 1, "y": 8, "w": 2, "h": 1}],
        "tags": ["사이공", "레트로", "빈티지타일", "호치민", "협소빌딩", "retro", "saigon", "vintage-tiled", "narrow-building"],
        "stamps": b19_stamps,
    })

    # 20. Corner 5F urban tube tower (9x12)
    b20_stamps = [
        # Lower full-width 3F urban commercial podium (x=0..8, garden terrace deck y=5..6)
        deck_block("sea_deck_garden", 0, 5, 9, 2),
        *wall_rows("sea_wall_yellow", 0, 7, 10, 9, ground_floor=False),
        *wall_rows("sea_wall_conc", 0, 10, 12, 9, ground_floor=True),
        # Tall 5F urban corner tube tower on left/center (x=0..5, conc roof y=0..1, walls y=2..7)
        deck_block("sea_deck_conc", 0, 0, 6, 2),
        *wall_rows("gl_wall_civic_white", 0, 2, 7, 6, ground_floor=False),
        # Grounded rooftop equipment strictly on solid deck cells
        p("sea_prop_penthouse_2x2", 1, 0),
        p("gl_prop_antenna", 3, 0),
        p("m052_prop_inox_tank_1x1", 4, 0),
        p("sea_prop_ac_unit", 4, 1),
        p("sea_prop_palm_planter_1x1", 7, 5),
        p("sea_prop_ac_unit", 6, 6),
        # Upper 5F tower glass-balcony & breeze-block rhythm (even 2-row spacing: y=3,5,7,9,11)
        p("m052_win_glass_balc_2x1", 1, 3),
        *win_row("sea_win_breeze", [3, 4], 3),
        *win_row("sea_win_breeze", [1, 2], 5),
        p("m052_win_glass_balc_2x1", 3, 5),
        # Podium living/commercial floors
        *win_row("sea_win_balc", [1, 3, 5, 7], 7),
        *win_row("m052_win_tiger_cage_1x1", [1, 4, 7], 9),
        *win_row("sea_win_casement_lit", [2, 3, 5, 6], 9),
        # Multi-story layered Southeast Asian corner signage & awnings
        p("m052_sign_tube_vert_1x2", 0, 2),
        p("sea_sign_vert_1x2", 5, 2),
        p("m052_sign_tube_vert_1x2", 8, 7),
        p("m052_sign_pho_red_2x1", 1, 10),
        p("sea_awning_tarp_blue_2x1", 3, 10),
        p("sea_awning_tarp_orange_2x1", 6, 10),
        # Ground dual-frontage urban corner entrances & storefront (y=11)
        p("sea_door_glass_2x1", 1, 11),
        p("sea_win_shop_2x1", 3, 11),
        p("m052_door_scooter_bay_2x1", 6, 11),
    ]
    buildings.append({
        "id": "m052_20_corner_5f_tube_tower",
        "nameKo": "코너 5층 도심 튜브타워",
        "nameEn": "Corner 5F Urban Tube Tower",
        "category": "commercial",
        "style": "sea_urban_tube_tower",
        "interior": "commercial_tower",
        "width": 9, "height": 12,
        "doorEvents": [{"x": 1, "y": 11, "w": 2, "h": 1}, {"x": 6, "y": 11, "w": 2, "h": 1}],
        "tags": ["코너빌딩", "5층타워", "도심상가", "하노이", "호치민", "방콕", "corner-tower", "5f-tube", "urban", "mixed-use"],
        "stamps": b20_stamps,
    })

    return buildings


def main() -> None:
    created = build_bespoke_parts()
    print(f"[{PACK_ID}] Bespoke parts verified: {len(created)} ({', '.join(created)})")
    buildings = build_20_buildings()
    build_modern_pack(PACK_ID, PACK_CODE, REGION, PACK_TITLE, buildings)


if __name__ == "__main__":
    main()
