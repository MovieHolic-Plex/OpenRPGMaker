"""Global Modern 2,000 Building Pack — `m002_jp_konbini_retail` (Japan Retail & Konbini, 20 Buildings).

Generates:
- 6 bespoke verified 16px modular parts (`m002_*`) in
  `tiledata/modern-city/global2000/packs/m002_jp_konbini_retail/parts/`
- 20 distinct Japanese konbini & shotengai retail buildings (widths 5..11, heights 5..9)
  compiled through `build_modern_pack(...)` with true 2-layer RPG Maker atlas tiles,
  0px diff, locked `fable-city.json` palette (pv=0, av=0, #000000=0px), >=2 roof rows,
  grounded rooftop props, zero floating components, and flush bottom-row `doorEvents`.

Run:
    PYTHONPATH=harness/building-gen python3 scripts/content/modern-bgen-v2/packs/m002_jp_konbini_retail.py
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

PACK_ID = "m002_jp_konbini_retail"
PACK_CODE = "m002"
REGION = "jp"
PACK_TITLE = "일본 편의점·상점가 리테일 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# Pixel Drawing Helpers & Single-Component Gate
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
# 6 Bespoke Japanese Retail Parts (`m002_*`)
# ---------------------------------------------------------------------------

def _make_sign_konbini_3x1() -> Image.Image:
    """48x16 illuminated Japanese 24h konbini tri-stripe fascia sign (zero brand logos)."""
    im = Image.new("RGBA", (48, 16), TRANSPARENT)
    st_out, st_lo, st_hi = rc("steel", 0), rc("steel", 2), rc("steel", 5)
    wh_lo, wh_mid, wh_hi = rc("white", 4), rc("white", 5), rc("white", 6)
    or_mid, or_hi = rc("orange", 3), rc("orange", 5)
    gr_mid, gr_hi = rc("green", 3), rc("green", 5)
    tl_mid, tl_hi = rc("teal", 3), rc("teal", 5)
    rd_mid, rd_hi = rc("red", 3), rc("red", 4)
    nv_dk = rc("navy", 1)

    # 3/4 lightbox housing (x=1..47, y=2..14)
    _fill(im, 1, 2, 47, 14, st_out)
    _fill(im, 2, 2, 46, 3, st_hi)      # top metal rim highlight
    _fill(im, 2, 3, 46, 13, wh_hi)     # illuminated white signboard face
    _fill(im, 2, 12, 46, 13, wh_lo)    # lower bezel inner shade
    _fill(im, 2, 13, 46, 14, st_lo)    # bottom metal lip

    # Signature horizontal tri-color bands (generic Japanese konbini rhythm)
    _fill(im, 3, 4, 45, 6, or_mid)
    _fill(im, 3, 4, 45, 5, or_hi)
    _fill(im, 3, 6, 45, 8, gr_mid)
    _fill(im, 3, 6, 45, 7, gr_hi)
    _fill(im, 3, 8, 45, 10, tl_mid)
    _fill(im, 3, 8, 45, 9, tl_hi)
    _fill(im, 3, 10, 45, 11, wh_mid)

    # Left geometric 24h emblem badge (abstract diamond/bar, no real brand logo)
    _fill(im, 4, 4, 12, 11, wh_hi)
    _fill(im, 5, 5, 11, 10, rd_mid)
    _fill(im, 6, 6, 10, 9, wh_hi)
    _fill(im, 7, 7, 9, 8, rd_hi)

    # Right subtle abstract typographic pill blocks on white lower bar
    for bx in (15, 20, 25, 30, 35, 40):
        _fill(im, bx, 10, bx + 3, 12, nv_dk)
        _set(im, bx, 10, tl_hi)
    return im


def _make_prop_barber_pole() -> Image.Image:
    """16x16 retro Japanese tokoya wall-mounted spinning red/white/blue barber pole."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    st_out, st_lo, st_mid, st_hi = rc("steel", 0), rc("steel", 2), rc("steel", 4), rc("steel", 6)
    wh_mid, wh_hi = rc("white", 4), rc("white", 6)
    rd_mid, rd_hi = rc("red", 3), rc("red", 4)
    bl_mid, bl_hi = rc("blue", 3), rc("blue", 4)
    gl_hi = rc("glass", 6)

    # Wall-mount steel brackets on right edge connecting cleanly to facade (x=10..14)
    _fill(im, 10, 3, 14, 5, st_out)
    _fill(im, 11, 4, 13, 5, st_hi)
    _fill(im, 10, 12, 14, 14, st_out)
    _fill(im, 11, 13, 13, 14, st_mid)

    # Top chrome finial globe (x=5..11, y=1..4)
    _fill(im, 6, 1, 10, 2, st_out)
    _fill(im, 5, 2, 11, 4, st_out)
    _fill(im, 6, 2, 10, 3, st_hi)
    _fill(im, 6, 3, 10, 4, st_mid)

    # Cylindrical glass tube (x=5..11, y=4..13) with diagonal red/white/blue barber spiral
    _fill(im, 5, 4, 11, 13, st_out)
    for y in range(4, 13):
        for x in range(6, 10):
            phase = (x + y) % 6
            if phase in (0, 1):
                col = rd_hi if x == 6 else rd_mid
            elif phase in (2, 3):
                col = wh_hi if x == 6 else wh_mid
            else:
                col = bl_hi if x == 6 else bl_mid
            _set(im, x, y, col)
        # Crisp vertical glass highlight glint on left side
        if y % 2 == 0:
            _set(im, 6, y, gl_hi)

    # Bottom chrome cup & finial (x=5..11, y=13..16)
    _fill(im, 5, 13, 11, 15, st_out)
    _fill(im, 6, 13, 10, 14, st_hi)
    _fill(im, 6, 14, 10, 15, st_lo)
    _fill(im, 7, 15, 9, 16, st_out)
    return im


def _make_prop_florist_stand_2x1() -> Image.Image:
    """32x16 lush tiered Japanese florist outdoor wooden display rack (flush y=15)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    dw_out, dw_lo = rc("darkwood", 0), rc("darkwood", 2)
    cd_lo, cd_mid, cd_hi = rc("cedar", 1), rc("cedar", 3), rc("cedar", 5)
    fg_dk, fg_mid, fg_hi = rc("foliage", 1), rc("foliage", 3), rc("foliage", 5)
    tr_lo, tr_mid, tr_hi = rc("brick", 1), rc("brick", 3), rc("brick", 4)

    # Wooden tiered shelf frame (x=1..31, y=4..16)
    _fill(im, 1, 4, 31, 16, dw_out)
    _fill(im, 2, 5, 30, 15, cd_lo)
    # Upper shelf ledge (y=8..9) and lower shelf ledge (y=13..15)
    _fill(im, 2, 8, 30, 10, cd_mid)
    _fill(im, 2, 8, 30, 9, cd_hi)
    _fill(im, 2, 13, 30, 15, cd_mid)
    _fill(im, 2, 13, 30, 14, cd_hi)
    # Continuous bottom grounding bar at y=15
    _fill(im, 1, 15, 31, 16, dw_out)

    # Upper tier lush flowers (y=2..8): sakura pink, yellow sunflowers, crimson roses, white lilies
    upper_clusters = [
        (3, rc("pink", 4), rc("pink", 5)),
        (8, rc("yellow", 4), rc("yellow", 5)),
        (13, rc("red", 3), rc("red", 4)),
        (18, rc("white", 5), rc("white", 6)),
        (23, rc("orange", 4), rc("yellow", 5)),
        (27, rc("pink", 3), rc("pink", 5)),
    ]
    for cx, c_mid, c_hi in upper_clusters:
        # Foliage base
        _fill(im, cx - 1, 4, cx + 3, 8, fg_dk)
        _fill(im, cx, 4, cx + 2, 7, fg_mid)
        _set(im, cx - 1, 5, fg_hi)
        # Blossom crown rising gently to y=2..3
        _fill(im, cx - 1, 3, cx + 2, 6, c_mid)
        _set(im, cx, 2, c_hi)
        _set(im, cx + 1, 3, c_hi)
        _set(im, cx - 1, 4, c_hi)

    # Lower tier terracotta pots & leafy bouquet buckets (y=9..14)
    lower_pots = [
        (4, rc("red", 4), rc("yellow", 5)),
        (10, rc("blue", 4), rc("white", 6)),
        (16, rc("pink", 4), rc("pink", 5)),
        (22, rc("yellow", 4), rc("orange", 5)),
        (27, rc("red", 3), rc("pink", 5)),
    ]
    for cx, c1, c2 in lower_pots:
        # Terracotta pot
        _fill(im, cx - 1, 11, cx + 2, 14, tr_lo)
        _fill(im, cx, 11, cx + 2, 13, tr_mid)
        _set(im, cx, 11, tr_hi)
        # Leafy bouquet + blossoms on top
        _fill(im, cx - 1, 9, cx + 2, 11, fg_mid)
        _set(im, cx - 1, 9, c1)
        _set(im, cx, 10, c2)
        _set(im, cx + 1, 9, c2)
        _set(im, cx + 1, 10, fg_hi)

    # Side wooden struts
    _fill(im, 1, 4, 2, 16, dw_out)
    _fill(im, 30, 4, 31, 16, dw_out)
    _set(im, 2, 5, dw_lo)
    return im


def _make_win_laundry_2x1() -> Image.Image:
    """32x16 Japanese 24h coin-laundry window showing 3 front-loading drum washers."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_lo, st_mid, st_hi = rc("steel", 0), rc("steel", 2), rc("steel", 4), rc("steel", 6)
    wh_lo, wh_mid, wh_hi = rc("coolwhite", 2), rc("coolwhite", 4), rc("white", 6)
    bl_dk, bl_mid, bl_hi = rc("blue", 1), rc("blue", 3), rc("blue", 5)
    tl_mid, tl_hi = rc("teal", 3), rc("teal", 5)
    gl_mid, gl_hi, gl_top = rc("glass", 3), rc("glass", 5), rc("glass", 6)

    # Crisp aluminum storefront window surround (x=1..31, y=1..15)
    _fill(im, 1, 1, 31, 15, st_out)
    # Bright clean aqua/white coin-laundry upper header strip (y=2..4)
    _fill(im, 2, 2, 30, 4, wh_hi)
    _fill(im, 2, 3, 30, 4, tl_mid)
    _fill(im, 6, 2, 26, 3, bl_hi)

    # Interior bright fluorescent wall behind glass (x=2..30, y=4..13)
    _fill(im, 2, 4, 30, 13, gl_hi)
    _fill(im, 2, 4, 30, 5, gl_mid)

    # Three front-loading stainless washing machines side by side (x=3..10, 12..19, 21..28)
    for mx in (3, 12, 21):
        # Machine white/stainless body
        _fill(im, mx, 5, mx + 8, 13, st_lo)
        _fill(im, mx + 1, 5, mx + 7, 13, wh_mid)
        _fill(im, mx + 1, 5, mx + 7, 6, wh_hi)
        # Tiny coin slot / LED control strip at top of machine
        _fill(im, mx + 1, 6, mx + 7, 7, tl_hi)
        _set(im, mx + 6, 6, rc("red", 4))
        # Circular stainless drum porthole (5x5 rounded square)
        _fill(im, mx + 2, 7, mx + 6, 12, st_out)
        _fill(im, mx + 1, 8, mx + 7, 11, st_out)
        _fill(im, mx + 2, 8, mx + 6, 11, bl_mid)
        _fill(im, mx + 2, 8, mx + 6, 9, bl_dk)
        # Swirling suds/water specular inside drum
        _set(im, mx + 3, 9, gl_top)
        _set(im, mx + 4, 10, wh_hi)
        _set(im, mx + 5, 9, tl_hi)
        _set(im, mx + 2, 10, bl_hi)

    # Subtle outer storefront glass diagonal glare across window
    for k in range(4):
        _set(im, 4 + k, 8 - k, gl_top)
        _set(im, 23 + k, 8 - k, gl_top)

    # Lower sill & baseboard
    _fill(im, 1, 13, 31, 14, wh_lo)
    _fill(im, 1, 14, 31, 15, st_mid)
    _fill(im, 1, 15, 31, 16, st_out)
    return im


def _make_sign_pachinko_3x1() -> Image.Image:
    """48x16 dazzling Japanese pachinko/arcade neon marquee with chasing bulbs."""
    im = Image.new("RGBA", (48, 16), TRANSPARENT)
    nv_out, nv_dk, nv_mid = rc("navy", 0), rc("navy", 1), rc("navy", 2)
    rd_dk, rd_mid, rd_hi = rc("red", 1), rc("red", 3), rc("red", 4)
    yl_mid, yl_hi = rc("yellow", 3), rc("yellow", 5)
    or_hi = rc("orange", 4)
    pk_mid, pk_hi = rc("pink", 3), rc("pink", 5)
    gl_hi = rc("glass", 6)
    st_out = rc("steel", 0)

    # Outer dark housing & beveled marquee frame (x=1..47, y=1..15)
    _fill(im, 1, 1, 47, 15, st_out)
    _fill(im, 2, 2, 46, 14, rd_dk)
    _fill(im, 3, 3, 45, 13, nv_dk)

    # Top and bottom chasing marquee light bulbs every 3px
    for bx in range(3, 45, 3):
        col = yl_hi if (bx // 3) % 2 == 0 else or_hi
        _set(im, bx, 2, col)
        _set(im, bx + 1, 2, yl_mid)
        _set(im, bx, 13, col)
        _set(im, bx + 1, 13, yl_mid)
    # Left & right vertical neon bulb studs
    for by in (4, 7, 10):
        _set(im, 2, by, yl_hi)
        _set(im, 45, by, yl_hi)

    # Vibrant multi-panel electric inner banner (x=4..44, y=4..12)
    _fill(im, 4, 4, 44, 12, nv_mid)
    _fill(im, 4, 4, 15, 12, rd_mid)
    _fill(im, 33, 4, 44, 12, rd_mid)
    _fill(im, 15, 4, 33, 5, pk_hi)
    _fill(im, 15, 11, 33, 12, pk_mid)

    # Glowing geometric starbursts on left & right wings (generic, no real logos)
    for cx in (9, 38):
        _fill(im, cx - 2, 7, cx + 3, 9, yl_hi)
        _fill(im, cx, 5, cx + 1, 11, yl_hi)
        _set(im, cx, 7, gl_hi)
        _set(im, cx - 1, 6, rd_hi)
        _set(im, cx + 1, 9, rd_hi)

    # Center glowing neon bar rhythm
    for bx in (17, 21, 25, 29):
        _fill(im, bx, 6, bx + 2, 10, gl_hi)
        _set(im, bx, 6, yl_hi)
        _set(im, bx + 1, 9, pk_hi)
    _fill(im, 16, 12, 32, 13, nv_out)
    return im


def _make_prop_bikerack_2x1() -> Image.Image:
    """32x16 Japanese mamachari bicycle display/parking rack with 2 bikes (flush y=15)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_lo, st_mid, st_hi = rc("steel", 0), rc("steel", 2), rc("steel", 4), rc("steel", 6)
    as_dk = rc("asphalt", 1)
    cd_mid, cd_hi = rc("cedar", 3), rc("cedar", 5)
    cr_hi = rc("cream", 6)

    # Grounded continuous steel wheel-stop rail across bottom (x=1..31, y=13..16)
    _fill(im, 1, 14, 31, 16, st_out)
    _fill(im, 2, 14, 30, 15, st_hi)
    _fill(im, 3, 13, 29, 14, st_mid)

    # Helper to draw a detailed 3/4 mamachari commuter bicycle resting on rail
    def draw_bike(ox: int, frame_mid: tuple[int, int, int, int], frame_hi: tuple[int, int, int, int]) -> None:
        # Rear wheel (ox+1..ox+5, y=9..14) & Front wheel (ox+9..ox+13, y=9..14)
        for wx in (ox + 1, ox + 9):
            _fill(im, wx, 10, wx + 4, 14, as_dk)
            _fill(im, wx + 1, 9, wx + 3, 14, as_dk)
            _fill(im, wx + 1, 10, wx + 3, 13, st_hi)   # rim & hub
            _set(im, wx + 2, 11, st_lo)
        # Step-through frame tubes & rear rack
        _fill(im, ox + 2, 8, ox + 6, 9, st_mid)        # rear luggage rack
        _fill(im, ox + 4, 8, ox + 6, 11, frame_mid)    # seat tube
        _fill(im, ox + 5, 11, ox + 10, 12, frame_mid)  # lower frame bar
        _fill(im, ox + 6, 10, ox + 10, 11, frame_hi)   # upper step-through bar
        _fill(im, ox + 9, 6, ox + 11, 11, frame_mid)   # head tube / fork
        _set(im, ox + 10, 7, frame_hi)
        # Saddle (cream/darkwood)
        _fill(im, ox + 3, 7, ox + 6, 8, rc("darkwood", 1))
        _set(im, ox + 4, 7, cr_hi)
        # Swept handlebars
        _fill(im, ox + 8, 5, ox + 11, 6, st_out)
        _fill(im, ox + 9, 5, ox + 11, 6, st_hi)
        # Iconic Japanese front wicker basket (ox+11..ox+14, y=6..9)
        _fill(im, ox + 11, 6, ox + 14, 9, rc("darkwood", 0))
        _fill(im, ox + 11, 7, ox + 13, 8, cd_mid)
        _set(im, ox + 12, 6, cd_hi)

    draw_bike(1, rc("red", 3), rc("red", 4))
    draw_bike(16, rc("blue", 3), rc("blue", 5))
    return im


def build_bespoke_parts() -> list[str]:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    parts: dict[str, Image.Image] = {
        "m002_sign_konbini_3x1": _make_sign_konbini_3x1(),
        "m002_prop_barber_pole": _make_prop_barber_pole(),
        "m002_prop_florist_stand_2x1": _make_prop_florist_stand_2x1(),
        "m002_win_laundry_2x1": _make_win_laundry_2x1(),
        "m002_sign_pachinko_3x1": _make_sign_pachinko_3x1(),
        "m002_prop_bikerack_2x1": _make_prop_bikerack_2x1(),
    }
    created: list[str] = []
    for pid, im in parts.items():
        _check_single_component(im, pid)
        info = verify_modern_part(im, pid)
        assert info["dark0Ratio"] <= 0.32, f"{pid}: dark0Ratio {info['dark0Ratio']} > 0.32"
        save_modern_part(im, PARTS_DIR / f"{pid}.png", check_dark0=True)
        created.append(pid)
    return created


# ---------------------------------------------------------------------------
# Modular Stamp Composition Helpers
# ---------------------------------------------------------------------------

def deck(prefix: str, x: int, y: int, w: int, h: int) -> dict[str, Any]:
    """9-slice 3/4 flat roof deck macro (requires h >= 2 for deep 3/4 roof)."""
    assert h >= 2, f"Deck {prefix} must have h >= 2 rows (got {h})"
    assert w >= 2, f"Deck {prefix} must have w >= 2 cols (got {w})"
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
    """Sloped 3/4 roof (ridge + optional slope rows + eave; rows >= 2)."""
    assert rows >= 2, f"Sloped roof {prefix} must have >= 2 rows (got {rows})"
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


def wall_span(prefix: str, x: int, y: int, w: int, *, gf: bool = False) -> dict[str, Any]:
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


def wall_block(prefix: str, x: int, y0: int, y1_excl: int, w: int, *, include_gf: bool = False) -> list[dict[str, Any]]:
    ops: list[dict[str, Any]] = []
    for y in range(y0, y1_excl):
        is_gf = include_gf and (y == y1_excl - 1)
        ops.append(wall_span(prefix, x, y, w, gf=is_gf))
    return ops


def st(part: str, x: int, y: int) -> dict[str, Any]:
    return {"part": part, "x": x, "y": y}


# ---------------------------------------------------------------------------
# 20 Distinct Japanese Konbini & Shotengai Retail Buildings
# ---------------------------------------------------------------------------

def build_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Corner Konbini (8x5) — Classic 24h Japanese roadside convenience store
    buildings.append({
        "id": "m002_jp_corner_konbini",
        "nameKo": "코너 편의점",
        "nameEn": "Japanese Corner Konbini",
        "category": "commercial",
        "style": "jp_modern",
        "interior": "konbini",
        "width": 8,
        "height": 5,
        "doorEvents": [{"x": 1, "y": 4, "w": 2, "h": 1, "kind": "main"}],
        "tags": ["konbini", "convenience-store", "편의점", "24시", "retail", "store"],
        "stamps": [
            deck("jp_deck_conc", 0, 0, 8, 2),
            *wall_block("jp_wall_tile", 0, 2, 5, 8, include_gf=True),
            # Grounded rooftop equipment on solid deck (y=0..1)
            st("jp_prop_hvac", 1, 0),
            st("jp_prop_hvac", 2, 0),
            st("jp_prop_antenna", 6, 0),
            # Bright tri-stripe fascia & storefront awnings
            st("m002_sign_konbini_3x1", 1, 2),
            st("jp_sign_horiz_2x1", 5, 2),
            st("jp_win_ribbon", 1, 3),
            st("jp_win_ribbon", 2, 3),
            st("jp_win_ribbon", 3, 3),
            st("jp_win_ribbon", 4, 3),
            st("jp_win_ribbon", 5, 3),
            st("jp_win_ribbon", 6, 3),
            # Ground floor: auto sliding door, display window, mamachari bike rack, vending machine
            st("jp_door_konbini_2x1", 1, 4),
            st("jp_win_shop_2x1", 3, 4),
            st("m002_prop_bikerack_2x1", 5, 4),
            st("jp_prop_vending_1x1", 7, 4),
        ],
    })

    # 2. 2F Konbini Over Flats (9x8) — Stepped L-mass apartment block over 1F konbini
    buildings.append({
        "id": "m002_jp_konbini_flats",
        "nameKo": "2층 원룸 편의점",
        "nameEn": "2F Konbini Over Flats",
        "category": "mixed",
        "style": "jp_modern",
        "interior": "konbini",
        "width": 9,
        "height": 8,
        "doorEvents": [
            {"x": 0, "y": 7, "w": 1, "h": 1, "kind": "residential"},
            {"x": 2, "y": 7, "w": 2, "h": 1, "kind": "main"},
        ],
        "tags": ["konbini", "apartments", "mixed-use", "원룸", "편의점", "주상복합", "retail"],
        "stamps": [
            # Left 3F residential block (x=0..5, y=0..5)
            deck("jp_deck_conc", 0, 0, 6, 2),
            *wall_block("jp_wall_stucco", 0, 2, 6, 6, include_gf=False),
            # Right 1F konbini wing roof deck (x=6..8, y=4..5)
            deck("jp_deck_metal", 6, 4, 3, 2),
            # Full-width 1F commercial podium (x=0..8, y=6..7)
            *wall_block("jp_wall_tile", 0, 6, 8, 9, include_gf=True),
            # Grounded rooftop units
            st("jp_prop_tank", 1, 0),
            st("jp_prop_hvac", 4, 0),
            st("jp_prop_hvac", 7, 4),
            # Upper manshon balconies & lit windows
            st("jp_win_balc", 1, 2),
            st("jp_win_balc", 2, 2),
            st("jp_win_balc", 4, 2),
            st("jp_win_balc", 1, 4),
            st("jp_win_casement_lit", 3, 4),
            st("jp_win_balc", 4, 4),
            # 1F konbini fascia + awning
            st("m002_sign_konbini_3x1", 2, 6),
            st("jp_awning_green_2x1", 6, 6),
            # Ground floor: side apartment stair door + konbini entrance + shop window + vending
            st("jp_door_apt_1x1", 0, 7),
            st("jp_door_konbini_2x1", 2, 7),
            st("jp_win_shop_2x1", 4, 7),
            st("jp_prop_vending_1x1", 7, 7),
        ],
    })

    # 3. Japanese Drugstore (9x7) — Bright pharmacy chain block with cross sign & neon blade
    buildings.append({
        "id": "m002_jp_drugstore",
        "nameKo": "일본 드럭스토어",
        "nameEn": "Japanese Drugstore",
        "category": "commercial",
        "style": "jp_modern",
        "interior": "shop",
        "width": 9,
        "height": 7,
        "doorEvents": [{"x": 3, "y": 6, "w": 2, "h": 1, "kind": "main"}],
        "tags": ["drugstore", "pharmacy", "드럭스토어", "약국", "쇼핑", "retail"],
        "stamps": [
            deck("jp_deck_conc", 0, 0, 9, 2),
            *wall_block("gl_wall_civic_white", 0, 2, 7, 9, include_gf=True),
            # Grounded rooftop billboard, solar & HVAC
            st("jp_prop_billboard_2x1", 1, 0),
            st("jp_prop_solar_2x1", 4, 0),
            st("jp_prop_hvac", 7, 0),
            # 2F bright commercial ribbon windows + vertical blue blade sign
            st("jp_win_ribbon", 1, 2),
            st("jp_win_ribbon", 2, 2),
            st("jp_win_ribbon", 4, 2),
            st("jp_win_ribbon", 5, 2),
            st("jp_win_ribbon", 6, 2),
            st("jp_sign_neon_v2_1x2", 8, 2),
            # 2F pharmacy sign band
            st("gl_sign_hospital_1x1", 1, 4),
            st("jp_sign_horiz_2x1", 3, 4),
            st("gl_sign_civic_2x1", 6, 4),
            # 1F blue awning + wide bright storefront
            st("gl_awning_blue_2x1", 1, 5),
            st("gl_awning_blue_2x1", 6, 5),
            st("jp_win_shop_2x1", 1, 6),
            st("jp_door_konbini_2x1", 3, 6),
            st("jp_win_shop_2x1", 6, 6),
        ],
    })

    # 4. Secondhand Bookshop (6x6) — Jinbocho sloped kawara machiya koshoten
    buildings.append({
        "id": "m002_jp_bookshop",
        "nameKo": "고서점",
        "nameEn": "Secondhand Bookshop",
        "category": "commercial",
        "style": "jp_traditional",
        "interior": "shop",
        "width": 6,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1, "kind": "main"}],
        "tags": ["bookshop", "bookstore", "jinbocho", "고서점", "책방", "서점", "machiya"],
        "stamps": [
            *sloped_roof("jp_roof_kawara", 0, 0, 6, rows=3),
            *wall_block("jp_wall_machiya", 0, 3, 6, 6, include_gf=True),
            # 2F shoji & koushi book loft windows
            st("jp_win_shoji", 1, 3),
            st("jp_win_lattice", 2, 3),
            st("jp_win_shoji", 4, 3),
            # 1F navy awning + horizontal wooden signboard
            st("jp_awning_navy_2x1", 1, 4),
            st("jp_sign_horiz_2x1", 3, 4),
            # Ground floor noren door + wooden lattice display window
            st("jp_door_noren_2x1", 1, 5),
            st("jp_win_lattice", 4, 5),
        ],
    })

    # 5. Vinyl Record Shop (5x7) — Narrow Shimokitazawa retro red-brick pencil shop
    buildings.append({
        "id": "m002_jp_vinyl_shop",
        "nameKo": "바이닐 레코드숍",
        "nameEn": "Vinyl Record Shop",
        "category": "commercial",
        "style": "jp_retro",
        "interior": "shop",
        "width": 5,
        "height": 7,
        "doorEvents": [{"x": 1, "y": 6, "w": 1, "h": 1, "kind": "main"}],
        "tags": ["vinyl", "record-shop", "music", "레코드숍", "음반가게", "시모키타자와", "retro"],
        "stamps": [
            deck("jp_deck_metal", 0, 0, 5, 2),
            *wall_block("jp_wall_brick", 0, 2, 7, 5, include_gf=True),
            # Rooftop antenna & satellite dish
            st("jp_prop_antenna", 1, 0),
            st("gl_prop_sat_dish", 3, 0),
            # 3F & 2F arched/lit retro listening room windows + neon blade
            st("gl_win_arched", 1, 2),
            st("gl_win_arched", 2, 2),
            st("jp_win_casement_lit", 1, 4),
            st("jp_win_casement_lit", 2, 4),
            st("jp_sign_neon_v_1x2", 4, 3),
            # 1F red striped awning & cozy entrance + display window
            st("jp_awning_red_2x1", 1, 5),
            st("jp_door_sliding_1x1", 1, 6),
            st("jp_win_shop_2x1", 2, 6),
        ],
    })

    # 6. Stationery Store (6x7) — Clean Japanese bunguya cream stucco shop
    buildings.append({
        "id": "m002_jp_stationery",
        "nameKo": "문구점",
        "nameEn": "Japanese Stationery Store",
        "category": "commercial",
        "style": "jp_modern",
        "interior": "shop",
        "width": 6,
        "height": 7,
        "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1, "kind": "main"}],
        "tags": ["stationery", "bunguya", "문구점", "팬시", "상점가", "retail"],
        "stamps": [
            deck("jp_deck_conc", 0, 0, 6, 2),
            *wall_block("jp_wall_stucco", 0, 2, 7, 6, include_gf=True),
            # Rooftop skylight & HVAC
            st("gl_prop_skylight_2x1", 1, 0),
            st("jp_prop_hvac", 4, 0),
            # Upper floors bright craft & paper gallery windows
            st("jp_win_casement", 1, 2),
            st("jp_win_casement_lit", 3, 2),
            st("jp_win_casement", 4, 2),
            st("jp_win_ribbon", 1, 4),
            st("jp_win_ribbon", 2, 4),
            st("jp_sign_horiz_2x1", 3, 4),
            # Ground floor green awning + glass entry + display window
            st("jp_awning_green_2x1", 3, 5),
            st("jp_door_konbini_2x1", 1, 6),
            st("jp_win_shop_2x1", 3, 6),
        ],
    })

    # 7. Neighborhood Florist (6x5) — Patinated copper roof flower cottage with tiered flower rack
    buildings.append({
        "id": "m002_jp_florist",
        "nameKo": "동네 꽃집",
        "nameEn": "Neighborhood Florist",
        "category": "commercial",
        "style": "jp_retro",
        "interior": "shop",
        "width": 6,
        "height": 5,
        "doorEvents": [{"x": 1, "y": 4, "w": 1, "h": 1, "kind": "main"}],
        "tags": ["florist", "flower-shop", "꽃집", "화원", "상점가", "retail"],
        "stamps": [
            *sloped_roof("jp_roof_copper", 0, 0, 6, rows=2),
            *wall_block("jp_wall_stucco", 0, 2, 5, 6, include_gf=True),
            # Attic dormers & green striped shop awnings
            st("jp_win_casement_lit", 1, 2),
            st("jp_win_casement", 4, 2),
            st("jp_awning_green_2x1", 1, 3),
            st("jp_awning_green_2x1", 3, 3),
            # Ground floor timber door, overflowing flower rack & lit window
            st("jp_door_sliding_1x1", 1, 4),
            st("m002_prop_florist_stand_2x1", 2, 4),
            st("jp_win_casement_lit", 4, 4),
        ],
    })

    # 8. Coin Laundry (6x5) — Crisp 24h laundromat with bespoke drum-washer window
    buildings.append({
        "id": "m002_jp_coin_laundry",
        "nameKo": "코인 세탁소",
        "nameEn": "Japanese Coin Laundry",
        "category": "service",
        "style": "jp_modern",
        "interior": "shop",
        "width": 6,
        "height": 5,
        "doorEvents": [{"x": 1, "y": 4, "w": 2, "h": 1, "kind": "main"}],
        "tags": ["coin-laundry", "laundromat", "코인세탁소", "빨래방", "24시", "service"],
        "stamps": [
            deck("jp_deck_metal", 0, 0, 6, 2),
            *wall_block("gl_wall_civic_white", 0, 2, 5, 6, include_gf=True),
            # Dryer vents / condensers & hot-water tank on solid roof deck
            st("jp_prop_hvac", 1, 0),
            st("jp_prop_hvac", 2, 0),
            st("jp_prop_tank", 4, 0),
            # Clean fascia sign & teal awning
            st("jp_sign_horiz_2x1", 1, 2),
            st("gl_awning_teal_2x1", 3, 3),
            st("jp_win_ribbon", 1, 3),
            st("jp_win_ribbon", 2, 3),
            # Ground floor: auto glass door + bespoke 3-drum front-load washer window
            st("jp_door_konbini_2x1", 1, 4),
            st("m002_win_laundry_2x1", 3, 4),
        ],
    })

    # 9. Retro Barber Shop (5x6) — Showa glazed-blue roof & brick tokoya with barber pole
    buildings.append({
        "id": "m002_jp_barber_shop",
        "nameKo": "레트로 이발소",
        "nameEn": "Retro Barber Shop",
        "category": "service",
        "style": "jp_retro",
        "interior": "shop",
        "width": 5,
        "height": 6,
        "doorEvents": [{"x": 2, "y": 5, "w": 1, "h": 1, "kind": "main"}],
        "tags": ["barber", "tokoya", "barbershop", "이발소", "이용원", "레트로", "service"],
        "stamps": [
            *sloped_roof("jp_roof_blue", 0, 0, 5, rows=2),
            *wall_block("jp_wall_brick", 0, 2, 6, 5, include_gf=True),
            # 2F residence windows
            st("jp_win_casement_lit", 1, 2),
            st("jp_win_casement", 3, 2),
            # 1F red/white striped awning & signboard
            st("jp_sign_horiz_2x1", 1, 3),
            st("jp_awning_red_2x1", 2, 4),
            # Ground floor: iconic spinning barber pole + sliding door + lit window
            st("m002_prop_barber_pole", 1, 5),
            st("jp_door_sliding_1x1", 2, 5),
            st("jp_win_casement_lit", 3, 5),
        ],
    })

    # 10. Manga Kissa (6x9) — Tall narrow 4F Tokyo zakkyo-biru with dual neon blades
    buildings.append({
        "id": "m002_jp_manga_kissa",
        "nameKo": "만화카페",
        "nameEn": "Manga Kissa Cafe",
        "category": "entertainment",
        "style": "jp_modern",
        "interior": "cafe",
        "width": 6,
        "height": 9,
        "doorEvents": [{"x": 2, "y": 8, "w": 2, "h": 1, "kind": "main"}],
        "tags": ["manga-kissa", "internet-cafe", "만화카페", "만화방", "아키하바라", "neon"],
        "stamps": [
            deck("jp_deck_conc", 0, 0, 6, 2),
            *wall_block("jp_wall_tile", 0, 2, 9, 6, include_gf=True),
            # Grounded rooftop billboard, HVAC & antenna
            st("jp_prop_billboard_2x1", 1, 0),
            st("jp_prop_hvac", 3, 0),
            st("jp_prop_antenna", 4, 0),
            # 4F, 3F, 2F glowing booths & dual neon sode-kanban blades
            st("jp_win_ribbon", 1, 2),
            st("jp_win_ribbon", 2, 2),
            st("jp_win_casement_lit", 4, 2),
            st("jp_sign_neon_v_1x2", 0, 3),
            st("jp_win_casement_lit", 1, 4),
            st("jp_win_casement_lit", 2, 4),
            st("jp_win_casement_lit", 3, 4),
            st("jp_sign_neon_v2_1x2", 5, 4),
            st("jp_win_ribbon", 1, 6),
            st("jp_win_ribbon", 2, 6),
            st("jp_win_ribbon", 3, 6),
            # Bright electric 1F marquee & auto glass entry + vending machine
            st("m002_sign_pachinko_3x1", 1, 7),
            st("jp_door_konbini_2x1", 2, 8),
            st("jp_prop_vending_1x1", 4, 8),
        ],
    })

    # 11. Pachinko Parlor (10x8) — Grand symmetric stepped neon entertainment hall
    buildings.append({
        "id": "m002_jp_pachinko",
        "nameKo": "파칭코 홀",
        "nameEn": "Japanese Pachinko Parlor",
        "category": "entertainment",
        "style": "jp_modern",
        "interior": "arcade",
        "width": 10,
        "height": 8,
        "doorEvents": [{"x": 4, "y": 7, "w": 2, "h": 1, "kind": "main"}],
        "tags": ["pachinko", "parlor", "arcade", "파칭코", "오락실", "네온", "entertainment"],
        "stamps": [
            # Raised center crown tower (x=2..7, y=0..3)
            deck("jp_deck_metal", 2, 0, 6, 2),
            *wall_block("jp_wall_glass", 2, 2, 4, 6, include_gf=False),
            # Lower flanking wings (x=0..1 and x=8..9, deck y=2..3)
            deck("jp_deck_conc", 0, 2, 2, 2),
            deck("jp_deck_conc", 8, 2, 2, 2),
            # Full-width glittering podium (x=0..9, y=4..7)
            *wall_block("jp_wall_tile", 0, 4, 8, 10, include_gf=True),
            # Grounded rooftop penthouse & HVACs (strictly inside central deck x=2..7)
            st("jp_prop_penthouse_2x2", 4, 0),
            st("jp_prop_hvac", 3, 0),
            st("jp_prop_hvac", 6, 0),
            # Center tower glowing neon blades & ribbon glass
            st("jp_win_ribbon", 3, 2),
            st("jp_win_ribbon", 4, 2),
            st("jp_win_ribbon", 5, 2),
            st("jp_win_ribbon", 6, 2),
            st("jp_sign_neon_v_1x2", 0, 4),
            st("jp_sign_neon_v2_1x2", 9, 4),
            # Twin dazzling pachinko marquees across facade
            st("m002_sign_pachinko_3x1", 1, 5),
            st("m002_sign_pachinko_3x1", 6, 5),
            st("jp_sign_horiz_2x1", 4, 4),
            # Ground floor: grand glass terminal entrance + flanking display windows
            st("jp_win_shop_2x1", 1, 7),
            st("gl_door_terminal_2x1", 4, 7),
            st("jp_win_shop_2x1", 7, 7),
        ],
    })

    # 12. Bicycle Shop (7x6) — Asymmetric 2F shop-house + 1F steel-deck bike repair bay
    buildings.append({
        "id": "m002_jp_bicycle_shop",
        "nameKo": "자전거 수리점",
        "nameEn": "Neighborhood Bicycle Shop",
        "category": "service",
        "style": "jp_suburban",
        "interior": "workshop",
        "width": 7,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1, "kind": "main"}],
        "tags": ["bicycle-shop", "bike-repair", "자전거포", "자전거수리점", "상점가", "service"],
        "stamps": [
            # Left 2F house/shop mass (x=0..3, sloped blue roof y=0..1, upper wall y=2..3)
            *sloped_roof("jp_roof_blue", 0, 0, 4, rows=2),
            *wall_block("jp_wall_stucco", 0, 2, 4, 4, include_gf=False),
            # Right 1F repair bay roof deck (x=4..6, y=2..3)
            deck("jp_deck_metal", 4, 2, 3, 2),
            # Unified 1F shop front (x=0..6, y=4..5)
            *wall_block("jp_wall_stucco", 0, 4, 6, 7, include_gf=True),
            # Grounded HVAC on lower deck
            st("jp_prop_hvac", 5, 2),
            # 2F windows
            st("jp_win_casement", 1, 2),
            st("jp_win_casement_lit", 2, 2),
            # 1F awning & signboard
            st("jp_awning_navy_2x1", 1, 4),
            st("jp_sign_horiz_2x1", 4, 4),
            # Ground floor: roll-up repair shutter + parked mamachari bike rack
            st("jp_door_shutter_2x1", 1, 5),
            st("m002_prop_bikerack_2x1", 4, 5),
        ],
    })

    # 13. Kimono Boutique (7x7) — Refined Kyoto machiya gofukuya with deep kawara roof
    buildings.append({
        "id": "m002_jp_kimono_boutique",
        "nameKo": "기모노 부티크",
        "nameEn": "Kimono Boutique",
        "category": "commercial",
        "style": "jp_traditional",
        "interior": "shop",
        "width": 7,
        "height": 7,
        "doorEvents": [{"x": 2, "y": 6, "w": 2, "h": 1, "kind": "main"}],
        "tags": ["kimono", "boutique", "gofukuya", "machiya", "기모노", "의상실", "전통상점"],
        "stamps": [
            *sloped_roof("jp_roof_kawara", 0, 0, 7, rows=3),
            *wall_block("jp_wall_machiya", 0, 3, 7, 7, include_gf=True),
            # 2F traditional shoji & koushi gallery
            st("jp_win_lattice", 1, 3),
            st("jp_win_shoji", 2, 3),
            st("jp_win_shoji", 4, 3),
            st("jp_win_lattice", 5, 3),
            # Warm chochin lanterns under eave
            st("jp_prop_lanterns_2x1", 2, 5),
            # Ground floor: indigo noren shop curtain + flanking cedar grilles
            st("jp_win_lattice", 1, 6),
            st("jp_door_noren_2x1", 2, 6),
            st("jp_win_lattice", 5, 6),
        ],
    })

    # 14. Camera Shop (7x8) — Shinjuku/Akihabara glass-curtain optics & camera flagship
    buildings.append({
        "id": "m002_jp_camera_shop",
        "nameKo": "카메라·전자상가",
        "nameEn": "Camera & Optics Shop",
        "category": "commercial",
        "style": "jp_modern",
        "interior": "shop",
        "width": 7,
        "height": 8,
        "doorEvents": [{"x": 1, "y": 7, "w": 2, "h": 1, "kind": "main"}],
        "tags": ["camera-shop", "electronics", "akihabara", "카메라", "전자상가", "광학", "retail"],
        "stamps": [
            deck("jp_deck_conc", 0, 0, 7, 2),
            *wall_block("jp_wall_glass", 0, 2, 6, 7, include_gf=False),
            *wall_block("gl_wall_civic_white", 0, 6, 8, 7, include_gf=True),
            # Grounded rooftop billboard, water tank & satellite dish
            st("jp_prop_billboard_2x1", 1, 0),
            st("jp_prop_tank", 4, 0),
            st("gl_prop_sat_dish", 5, 0),
            # 3F & 2F wide camera showroom ribbon windows + blue neon blade
            st("jp_win_ribbon", 1, 2),
            st("jp_win_ribbon", 2, 2),
            st("jp_win_ribbon", 3, 2),
            st("jp_win_ribbon", 4, 2),
            st("jp_win_ribbon", 1, 4),
            st("jp_win_ribbon", 2, 4),
            st("jp_win_ribbon", 3, 4),
            st("jp_win_ribbon", 4, 4),
            st("jp_sign_neon_v2_1x2", 6, 3),
            # 1F fascia & blue awning + terminal glass door + display showcase
            st("jp_sign_horiz_2x1", 1, 6),
            st("gl_awning_blue_2x1", 4, 6),
            st("gl_door_terminal_2x1", 1, 7),
            st("jp_win_shop_2x1", 4, 7),
        ],
    })

    # 15. Hardware Store (8x6) — Stepped two-level kanamonoya & supply depot
    buildings.append({
        "id": "m002_jp_hardware_store",
        "nameKo": "철물점",
        "nameEn": "Neighborhood Hardware Store",
        "category": "commercial",
        "style": "jp_industrial",
        "interior": "shop",
        "width": 8,
        "height": 6,
        "doorEvents": [
            {"x": 1, "y": 5, "w": 2, "h": 1, "kind": "main"},
            {"x": 5, "y": 5, "w": 2, "h": 1, "kind": "loading"},
        ],
        "tags": ["hardware-store", "tools", "kanamonoya", "철물점", "공구상", "상점가"],
        "stamps": [
            # Main left workshop/store mass (x=0..4, deck y=0..1, walls y=2..3)
            deck("jp_deck_metal", 0, 0, 5, 2),
            *wall_block("gl_wall_industrial", 0, 2, 4, 5, include_gf=False),
            # Stepped right loading bay roof (x=5..7, deck y=1..2, wall y=3)
            deck("jp_deck_conc", 5, 1, 3, 2),
            *wall_block("gl_wall_industrial", 5, 3, 4, 3, include_gf=False),
            # Unified ground commercial block (x=0..7, y=4..5)
            *wall_block("gl_wall_industrial", 0, 4, 6, 8, include_gf=True),
            # Grounded rooftop units
            st("jp_prop_hvac", 1, 0),
            st("jp_prop_tank", 3, 0),
            st("jp_prop_solar_2x1", 5, 1),
            # Upper factory windows & hardware sign
            st("gl_win_factory_2x1", 1, 2),
            st("jp_win_casement", 6, 3),
            st("jp_sign_horiz_2x1", 1, 4),
            st("gl_sign_civic_2x1", 5, 4),
            # Ground floor: roll-up shop shutter + freight loading bay door
            st("jp_door_shutter_2x1", 1, 5),
            st("gl_door_loading_2x1", 5, 5),
        ],
    })

    # 16. Liquor Store (6x6) — Traditional Japanese sakaya with brick upper & machiya base
    buildings.append({
        "id": "m002_jp_liquor_store",
        "nameKo": "사케·주류 상점",
        "nameEn": "Sake & Liquor Store",
        "category": "commercial",
        "style": "jp_traditional",
        "interior": "shop",
        "width": 6,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1, "kind": "main"}],
        "tags": ["liquor-store", "sake", "sakaya", "주류상점", "사케", "술가게", "retail"],
        "stamps": [
            *sloped_roof("jp_roof_kawara", 0, 0, 6, rows=2),
            *wall_block("jp_wall_brick", 0, 2, 4, 6, include_gf=False),
            *wall_block("jp_wall_machiya", 0, 4, 6, 6, include_gf=True),
            # 2F traditional storehouse windows
            st("jp_win_shoji", 1, 2),
            st("jp_win_shoji", 4, 2),
            # Glowing red chochin lanterns & signage
            st("jp_prop_lanterns_2x1", 1, 4),
            st("jp_sign_horiz_2x1", 3, 4),
            # Ground floor: noren entrance + iconic street beverage/sake vending machine
            st("jp_door_noren_2x1", 1, 5),
            st("jp_prop_vending_1x1", 4, 5),
        ],
    })

    # 17. Pet Shop (7x6) — Friendly okujou-garden-roof neighborhood pet & grooming boutique
    buildings.append({
        "id": "m002_jp_pet_shop",
        "nameKo": "펫숍",
        "nameEn": "Japanese Pet Shop",
        "category": "commercial",
        "style": "jp_modern",
        "interior": "shop",
        "width": 7,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1, "kind": "main"}],
        "tags": ["pet-shop", "grooming", "펫숍", "애견숍", "반려동물", "상점가"],
        "stamps": [
            deck("jp_deck_garden", 0, 0, 7, 2),
            *wall_block("jp_wall_stucco", 0, 2, 6, 7, include_gf=True),
            # Rooftop skylight & AC condenser on lush garden deck
            st("gl_prop_skylight_2x1", 1, 0),
            st("jp_prop_hvac", 5, 0),
            # 2F cozy grooming studio windows & balcony
            st("jp_win_casement_lit", 1, 2),
            st("jp_win_balc", 3, 2),
            st("jp_win_casement_lit", 5, 2),
            # Playful dual-tone awnings
            st("jp_awning_red_2x1", 1, 4),
            st("gl_awning_teal_2x1", 3, 4),
            # Ground floor: auto glass door + display window + vending alcove
            st("jp_door_konbini_2x1", 1, 5),
            st("jp_win_shop_2x1", 3, 5),
            st("jp_prop_vending_1x1", 5, 5),
        ],
    })

    # 18. Optician (5x7) — Minimalist Tokyo glass-facade boutique eyewear shop
    buildings.append({
        "id": "m002_jp_optician",
        "nameKo": "안경점",
        "nameEn": "Boutique Optician",
        "category": "commercial",
        "style": "jp_modern",
        "interior": "shop",
        "width": 5,
        "height": 7,
        "doorEvents": [{"x": 1, "y": 6, "w": 1, "h": 1, "kind": "main"}],
        "tags": ["optician", "eyewear", "안경점", "안경원", "부티크", "retail"],
        "stamps": [
            deck("jp_deck_conc", 0, 0, 5, 2),
            *wall_block("jp_wall_glass", 0, 2, 7, 5, include_gf=True),
            # Minimalist rooftop condenser & antenna
            st("jp_prop_hvac", 1, 0),
            st("jp_prop_antenna", 3, 0),
            # Sleek glass upper bays + slim blue neon blade sign
            st("jp_win_ribbon", 1, 2),
            st("jp_win_ribbon", 2, 2),
            st("jp_win_casement_lit", 1, 4),
            st("jp_win_casement_lit", 2, 4),
            st("jp_sign_neon_v2_1x2", 4, 2),
            # Ground floor blue awning + boutique door + eyewear showcase window
            st("gl_awning_blue_2x1", 2, 5),
            st("jp_door_sliding_1x1", 1, 6),
            st("jp_win_shop_2x1", 2, 6),
        ],
    })

    # 19. Mini Supermarket (10x6) — Broad neighborhood grocery with deep 3-row roof deck
    buildings.append({
        "id": "m002_jp_mini_super",
        "nameKo": "동네 미니 마트",
        "nameEn": "Neighborhood Mini Supermarket",
        "category": "commercial",
        "style": "jp_modern",
        "interior": "supermarket",
        "width": 10,
        "height": 6,
        "doorEvents": [{"x": 4, "y": 5, "w": 2, "h": 1, "kind": "main"}],
        "tags": ["supermarket", "grocery", "mini-mart", "슈퍼마켓", "마트", "식료품", "retail"],
        "stamps": [
            # Deep 3-row 3/4 flat roof deck (y=0..2)
            deck("jp_deck_conc", 0, 0, 10, 3),
            *wall_block("jp_wall_tile", 0, 3, 6, 10, include_gf=True),
            # Grounded rooftop penthouse, solar panels, HVAC & water tank
            st("jp_prop_penthouse_2x2", 7, 0),
            st("jp_prop_solar_2x1", 1, 1),
            st("jp_prop_hvac", 4, 1),
            st("jp_prop_tank", 5, 1),
            # Bold supermarket tri-stripe fascia & colorful market awnings
            st("m002_sign_konbini_3x1", 3, 3),
            st("jp_sign_horiz_2x1", 7, 3),
            st("jp_awning_green_2x1", 1, 4),
            st("jp_awning_red_2x1", 6, 4),
            # Ground floor: display showcase, central auto sliding doors, fresh produce/flower rack, vending
            st("jp_win_shop_2x1", 1, 5),
            st("jp_door_konbini_2x1", 4, 5),
            st("m002_prop_florist_stand_2x1", 6, 5),
            st("jp_prop_vending_1x1", 8, 5),
        ],
    })

    # 20. Shotengai Arcade Retail Block (11x9) — Grand stepped multi-tenant shopping complex
    buildings.append({
        "id": "m002_jp_arcade_block",
        "nameKo": "상점가 아케이드 빌딩",
        "nameEn": "Shotengai Arcade Retail Block",
        "category": "commercial",
        "style": "jp_modern",
        "interior": "mall",
        "width": 11,
        "height": 9,
        "doorEvents": [
            {"x": 1, "y": 8, "w": 2, "h": 1, "kind": "main"},
            {"x": 8, "y": 8, "w": 2, "h": 1, "kind": "east"},
        ],
        "tags": ["arcade", "shotengai", "retail-block", "shopping", "상점가", "아케이드", "복합상가"],
        "stamps": [
            # Left/center 4F main block with rooftop okujou garden (x=0..7, y=0..5)
            deck("jp_deck_garden", 0, 0, 8, 2),
            *wall_block("jp_wall_tile", 0, 2, 6, 8, include_gf=False),
            # Right 3F stepped glass annex (x=8..10, deck y=2..3, wall y=4..5)
            deck("jp_deck_conc", 8, 2, 3, 2),
            *wall_block("jp_wall_glass", 8, 4, 6, 3, include_gf=False),
            # Full-width 11-tile shotengai retail podium (x=0..10, y=6..8)
            *wall_block("jp_wall_tile", 0, 6, 9, 11, include_gf=True),
            # Grounded rooftop penthouse, billboard & HVACs
            st("jp_prop_penthouse_2x2", 1, 0),
            st("jp_prop_billboard_2x1", 4, 0),
            st("jp_prop_hvac", 6, 0),
            st("jp_prop_hvac", 9, 2),
            # Upper floors commercial gallery windows + dual neon blade signs
            st("jp_win_ribbon", 1, 2),
            st("jp_win_ribbon", 2, 2),
            st("jp_win_ribbon", 3, 2),
            st("jp_win_balc", 5, 2),
            st("jp_win_balc", 6, 2),
            st("jp_sign_neon_v_1x2", 0, 3),
            st("jp_win_casement_lit", 2, 4),
            st("jp_win_casement_lit", 3, 4),
            st("jp_win_casement_lit", 5, 4),
            st("jp_win_ribbon", 8, 4),
            st("jp_win_ribbon", 9, 4),
            st("jp_sign_neon_v2_1x2", 10, 4),
            # Podium vibrant marquees & multi-tenant striped awnings
            st("m002_sign_pachinko_3x1", 1, 6),
            st("jp_sign_horiz_2x1", 4, 6),
            st("m002_sign_konbini_3x1", 7, 6),
            st("jp_awning_red_2x1", 1, 7),
            st("jp_awning_navy_2x1", 4, 7),
            st("jp_awning_green_2x1", 8, 7),
            # Ground floor: twin shop entrances, vending machine, display window, mamachari bike rack
            st("gl_door_terminal_2x1", 1, 8),
            st("jp_prop_vending_1x1", 3, 8),
            st("jp_win_shop_2x1", 4, 8),
            st("m002_prop_bikerack_2x1", 6, 8),
            st("jp_door_konbini_2x1", 8, 8),
        ],
    })

    return buildings


def main() -> None:
    bespoke = build_bespoke_parts()
    print(f"[{PACK_ID}] Built & verified {len(bespoke)} bespoke parts: {', '.join(bespoke)}")
    buildings = build_buildings()
    manifest = build_modern_pack(PACK_ID, PACK_CODE, REGION, PACK_TITLE, buildings)
    print(f"[{PACK_ID}] Done: {manifest['count']} buildings, {manifest['uniqueTilesInPack']} unique tiles")


if __name__ == "__main__":
    main()
