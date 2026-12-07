"""Global Modern 2,000 Pack `m006_jp_zatsukyo_neon` — Japan Neon Zatsukyo & Arcade (20 buildings).

Generates:
- 6 bespoke neon/arcade/billboard/rooftop-terrace 16px modular parts (`m006_*`) in
  `tiledata/modern-city/global2000/packs/m006_jp_zatsukyo_neon/parts/`
- 20 distinct Shinjuku/Shibuya/Akihabara zatsukyo neon buildings (widths 5..11, heights 7..13)
  compiled through `build_modern_pack(...)` into 2-layer RPG Maker tiles, assembled PNGs,
  contact sheet, and `manifest.json`.

Run:
    PYTHONPATH=harness/building-gen python3 scripts/content/modern-bgen-v2/packs/m006_jp_zatsukyo_neon.py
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

PACK_ID = "m006_jp_zatsukyo_neon"
PACK_CODE = "m006"
REGION = "jp"
PACK_TITLE = "일본 네온 잡거빌딩·아케이드 20종"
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
# 6 Bespoke Parts (`m006_*`)
# ---------------------------------------------------------------------------

def _make_m006_sign_neon_pink_1x3() -> Image.Image:
    """16x48 tall Shinjuku magenta-pink & cyan vertical sode-kanban neon blade sign."""
    im = Image.new("RGBA", (16, 48), TRANSPARENT)
    st_out, st_mid, st_hi = rc("steel", 0), rc("steel", 3), rc("steel", 5)
    pk_out, pk_dk, pk_mid, pk_hi, pk_top = rc("pink", 0), rc("pink", 1), rc("pink", 3), rc("pink", 4), rc("pink", 5)
    tl_mid, tl_hi, tl_top = rc("teal", 3), rc("teal", 4), rc("teal", 5)
    wh_hi = rc("white", 6)
    yl_hi = rc("yellow", 5)

    # Three heavy steel wall-mounting brackets on left side (x=0..3)
    for by in (7, 23, 39):
        _fill(im, 0, by, 4, by + 3, st_out)
        _fill(im, 1, by + 1, 3, by + 2, st_hi)

    # Tall neon blade cabinet (x=3..14, y=1..47)
    _fill(im, 3, 1, 14, 47, pk_out)
    _fill(im, 4, 2, 13, 46, pk_dk)
    # Glowing pink neon rim tube
    _fill(im, 4, 2, 13, 3, pk_top)
    _fill(im, 4, 45, 13, 46, pk_hi)
    _fill(im, 4, 3, 5, 45, pk_hi)
    _fill(im, 12, 3, 13, 45, tl_hi)  # dual-tone cyan neon accent edge

    # Top glowing diamond header (y=4..10)
    _fill(im, 5, 4, 12, 11, tl_mid)
    _fill(im, 6, 5, 11, 10, tl_top)
    _fill(im, 7, 6, 10, 9, yl_hi)
    _set(im, 8, 7, pk_mid)

    # Vertical glowing abstract katakana glyph blocks (y=13..43)
    glyph_ys = (13, 19, 25, 31, 37)
    for idx, gy in enumerate(glyph_ys):
        _fill(im, 6, gy, 11, gy + 4, pk_mid)
        if idx % 2 == 0:
            _fill(im, 6, gy, 11, gy + 1, wh_hi)
            _fill(im, 8, gy + 1, 10, gy + 4, wh_hi)
            _set(im, 6, gy + 3, pk_top)
        else:
            _fill(im, 6, gy, 11, gy + 1, yl_hi)
            _fill(im, 6, gy + 2, 11, gy + 3, wh_hi)
            _set(im, 10, gy + 1, tl_top)
    # Bottom neon bar
    _fill(im, 5, 42, 12, 44, tl_hi)
    _fill(im, 6, 43, 11, 44, wh_hi)
    _fill(im, 13, 3, 14, 45, st_mid)
    return im


def _make_m006_sign_neon_gold_1x2() -> Image.Image:
    """16x32 warm gold/amber & crimson karaoke/izakaya vertical neon blade sign."""
    im = Image.new("RGBA", (16, 32), TRANSPARENT)
    st_out, st_hi = rc("steel", 0), rc("steel", 5)
    rd_out, rd_mid, rd_hi = rc("red", 0), rc("red", 3), rc("red", 4)
    or_mid, or_hi = rc("orange", 3), rc("orange", 4)
    yl_mid, yl_hi, yl_top = rc("yellow", 3), rc("yellow", 4), rc("yellow", 5)

    # Right-side steel wall brackets (pairs nicely on right edge of facades!)
    for by in (6, 22):
        _fill(im, 12, by, 16, by + 3, st_out)
        _fill(im, 13, by + 1, 15, by + 2, st_hi)

    # Cabinet (x=2..13, y=1..31)
    _fill(im, 2, 1, 13, 31, rd_out)
    _fill(im, 3, 2, 12, 30, rd_mid)
    # Glowing amber-gold neon perimeter
    _fill(im, 3, 2, 12, 3, yl_top)
    _fill(im, 3, 29, 12, 30, or_hi)
    _fill(im, 3, 3, 4, 29, yl_hi)
    _fill(im, 11, 3, 12, 29, or_mid)

    # Illuminated chevron / star topper (y=4..8)
    _fill(im, 5, 4, 10, 8, yl_mid)
    _fill(im, 6, 5, 9, 7, yl_top)
    _set(im, 7, 6, rd_hi)

    # Abstract neon stroke bars (y=10..27)
    for idx, gy in enumerate((10, 15, 20, 25)):
        _fill(im, 5, gy, 10, gy + 3, yl_top if idx % 2 == 0 else rc("white", 6))
        _set(im, 6 + (idx % 3), gy + 1, rd_mid)
    return im


def _make_m006_sign_marquee_3x1() -> Image.Image:
    """48x16 wide illuminated Shinjuku/Akihabara arcade/cinema/livehouse marquee fascia."""
    im = Image.new("RGBA", (48, 16), TRANSPARENT)
    st_out, st_lo, st_mid, st_hi = rc("steel", 0), rc("steel", 2), rc("steel", 4), rc("steel", 6)
    nv_dk, nv_mid = rc("navy", 0), rc("navy", 2)
    pk_mid, pk_hi, pk_top = rc("pink", 3), rc("pink", 4), rc("pink", 5)
    tl_mid, tl_hi, tl_top = rc("teal", 3), rc("teal", 4), rc("teal", 5)
    yl_hi, yl_top = rc("yellow", 4), rc("yellow", 5)
    rd_mid, rd_hi = rc("red", 3), rc("red", 4)
    wh_hi = rc("white", 6)

    # Top 3/4 bevel cornice cap (y=1..3)
    _fill(im, 1, 1, 47, 15, st_out)
    _fill(im, 2, 2, 46, 4, st_hi)
    _fill(im, 2, 3, 46, 4, st_mid)

    # Deep navy backlit display box (x=2..46, y=4..13)
    _fill(im, 2, 4, 46, 13, nv_dk)
    _fill(im, 3, 5, 45, 12, nv_mid)

    # Chasing marquee bulb rim along top & bottom edges (y=4 and y=12)
    for bx in range(3, 45, 3):
        c = yl_top if (bx // 3) % 2 == 0 else pk_top
        _set(im, bx, 4, c)
        _set(im, bx, 12, tl_top if (bx // 3) % 2 == 0 else yl_hi)

    # Left crimson emblem block (x=4..12)
    _fill(im, 4, 6, 12, 11, rd_mid)
    _fill(im, 5, 7, 11, 10, rd_hi)
    _fill(im, 7, 7, 9, 10, yl_top)

    # Center vibrant white/cyan/pink abstract neon letter blocks (x=14..35)
    for idx, gx in enumerate(range(14, 34, 4)):
        col = wh_hi if idx % 3 == 0 else (tl_top if idx % 3 == 1 else pk_top)
        _fill(im, gx, 6, gx + 3, 11, col)
        _set(im, gx + 1, 8, nv_mid)
        _set(im, gx + 1, 9, nv_mid if idx % 2 == 0 else yl_hi)

    # Right neon teal badge block (x=36..44)
    _fill(im, 36, 6, 44, 11, tl_mid)
    _fill(im, 37, 7, 43, 10, tl_hi)
    _fill(im, 39, 8, 42, 9, yl_top)

    # Underside steel shadow rim (y=13..15)
    _fill(im, 2, 13, 46, 14, st_lo)
    _fill(im, 3, 14, 45, 15, st_out)
    return im


def _make_m006_prop_rooftop_billboard_3x2() -> Image.Image:
    """48x32 giant grounded Shinjuku/Akihabara steel-truss rooftop neon billboard."""
    im = Image.new("RGBA", (48, 32), TRANSPARENT)
    st_out, st_lo, st_mid, st_hi = rc("steel", 0), rc("steel", 2), rc("steel", 4), rc("steel", 6)
    nv_dk, nv_mid = rc("navy", 0), rc("navy", 2)
    rd_mid, rd_hi = rc("red", 3), rc("red", 4)
    pk_mid, pk_hi, pk_top = rc("pink", 3), rc("pink", 4), rc("pink", 5)
    tl_mid, tl_hi, tl_top = rc("teal", 3), rc("teal", 4), rc("teal", 5)
    yl_hi, yl_top = rc("yellow", 4), rc("yellow", 5)
    wh_hi = rc("white", 6)

    # 3 top floodlight bracket hoods (y=0..3)
    for lx in (9, 22, 35):
        _fill(im, lx, 0, lx + 4, 3, st_out)
        _fill(im, lx + 1, 1, lx + 3, 2, st_hi)
        _set(im, lx + 1, 2, yl_top)
        _set(im, lx + 2, 2, yl_top)

    # Outer steel billboard housing (x=2..46, y=2..23)
    _fill(im, 2, 2, 46, 23, st_out)
    _fill(im, 3, 3, 45, 22, st_hi)
    _fill(im, 4, 4, 44, 21, nv_dk)

    # Top glowing neon accent strip
    _fill(im, 4, 4, 44, 5, pk_top)
    _fill(im, 4, 20, 44, 21, tl_top)

    # Left graphic emblem panel (x=5..16, y=6..19): radiant crimson + yellow geometric starburst
    _fill(im, 5, 6, 17, 19, rd_mid)
    _fill(im, 6, 7, 16, 18, rd_hi)
    _fill(im, 8, 9, 14, 16, yl_hi)
    _fill(im, 9, 10, 13, 15, yl_top)
    _fill(im, 10, 11, 12, 14, pk_mid)

    # Main right illuminated display screen (x=18..43, y=6..19)
    _fill(im, 18, 6, 43, 19, nv_mid)
    # Upper bold white/gold headline blocks
    for gx in (20, 25, 30, 35, 39):
        _fill(im, gx, 7, gx + 3, 12, wh_hi if gx != 35 else yl_top)
        _set(im, gx + 1, 9, nv_mid)
    # Lower glowing pink/cyan neon ribbon bar
    _fill(im, 20, 14, 31, 17, pk_hi)
    _fill(im, 21, 15, 30, 16, wh_hi)
    _fill(im, 32, 14, 42, 17, tl_hi)
    _fill(im, 33, 15, 41, 16, tl_top)

    # Heavy grounded steel I-beam legs + X-truss bracing down to y=31 (flush on roof deck!)
    for leg_x in (6, 22, 39):
        _fill(im, leg_x, 23, leg_x + 3, 31, st_out)
        _fill(im, leg_x + 1, 23, leg_x + 2, 30, st_mid)
        # Wide grounded steel baseplate touching y=31
        _fill(im, leg_x - 1, 29, leg_x + 4, 32, st_out)
        _fill(im, leg_x, 29, leg_x + 3, 31, st_hi)

    # Horizontal catwalk bar & diagonal truss braces connecting all 3 legs
    _fill(im, 8, 24, 40, 26, st_out)
    _fill(im, 8, 25, 40, 26, st_lo)
    for k in range(6):
        # Left bay X-brace
        _set(im, 9 + k * 2, 26 + k // 2, st_mid)
        _set(im, 21 - k * 2, 26 + k // 2, st_mid)
        # Right bay X-brace
        _set(im, 25 + k * 2, 26 + k // 2, st_mid)
        _set(im, 38 - k * 2, 26 + k // 2, st_mid)
    _fill(im, 9, 28, 39, 29, st_lo)
    return im


def _make_m006_door_arcade_2x1() -> Image.Image:
    """32x16 glowing Akihabara/Shinjuku game-center & neon arcade entrance (flush bottom)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_lo, st_mid, st_hi = rc("steel", 0), rc("steel", 2), rc("steel", 4), rc("steel", 6)
    nv_dk, nv_mid = rc("navy", 0), rc("navy", 2)
    pk_mid, pk_hi, pk_top = rc("pink", 3), rc("pink", 4), rc("pink", 5)
    tl_mid, tl_hi, tl_top = rc("teal", 3), rc("teal", 4), rc("teal", 5)
    yl_hi, yl_top = rc("yellow", 4), rc("yellow", 5)
    gl_mid, gl_hi = rc("glass", 3), rc("glass", 5)

    # Outer illuminated neon entrance portal frame (x=1..31, y=0..16)
    _fill(im, 1, 0, 31, 16, st_out)
    # Top glowing neon canopy header (y=1..4)
    _fill(im, 2, 1, 30, 4, pk_mid)
    _fill(im, 3, 1, 29, 2, pk_top)
    for bx in range(4, 28, 4):
        _fill(im, bx, 2, bx + 2, 3, yl_top if (bx // 4) % 2 == 0 else tl_top)
    _fill(im, 2, 4, 30, 5, st_out)

    # Flanking glowing cyan neon jamb pillars (x=2..5 and x=27..30)
    _fill(im, 2, 5, 5, 14, tl_mid)
    _fill(im, 3, 5, 4, 14, tl_top)
    _fill(im, 27, 5, 30, 14, tl_mid)
    _fill(im, 28, 5, 29, 14, tl_top)

    # Wide double automatic glass doors revealing bright arcade interior glow (x=5..27, y=5..14)
    _fill(im, 5, 5, 27, 14, nv_dk)
    _fill(im, 6, 5, 26, 14, nv_mid)
    # Warm glowing interior arcade cabinet screens visible inside!
    _fill(im, 7, 7, 11, 11, gl_mid)
    _fill(im, 8, 8, 10, 10, pk_hi)
    _fill(im, 12, 7, 15, 11, tl_mid)
    _fill(im, 13, 8, 14, 10, yl_hi)
    _fill(im, 17, 7, 20, 11, tl_mid)
    _fill(im, 18, 8, 19, 10, pk_top)
    _fill(im, 21, 7, 25, 11, gl_mid)
    _fill(im, 22, 8, 24, 10, tl_top)
    # Center sliding glass door mullion & diagonal glass shine
    _fill(im, 15, 5, 17, 14, st_mid)
    _set(im, 8, 6, gl_hi)
    _set(im, 9, 5, gl_hi)
    _set(im, 22, 6, gl_hi)
    _set(im, 23, 5, gl_hi)

    # Flush bright metal entrance threshold & red carpet runner at bottom (y=14..16)
    _fill(im, 1, 14, 31, 15, st_hi)
    _fill(im, 10, 14, 22, 15, rc("red", 3))
    _fill(im, 1, 15, 31, 16, st_out)
    _fill(im, 11, 15, 21, 16, rc("red", 2))
    return im


def _make_m006_prop_beergarden_2x1() -> Image.Image:
    """32x16 grounded rooftop beer-garden pergola with warm string lights & tables."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    wd_out, wd_mid, wd_hi = rc("wood", 0), rc("wood", 3), rc("wood", 5)
    cd_mid, cd_hi = rc("cedar", 3), rc("cedar", 5)
    rd_mid, rd_hi = rc("red", 3), rc("red", 4)
    wh_mid, wh_hi = rc("white", 4), rc("white", 6)
    yl_hi, yl_top = rc("yellow", 4), rc("yellow", 5)
    fg_mid, fg_hi = rc("foliage", 3), rc("foliage", 5)

    # Grounded continuous wooden deck platform runner (x=1..31, y=12..16)
    _fill(im, 1, 12, 31, 16, wd_out)
    _fill(im, 2, 12, 30, 15, cd_mid)
    _fill(im, 2, 12, 30, 13, cd_hi)

    # Twin timber pergola posts (x=2..4 and x=28..30, y=2..14) + top beam (y=2..4)
    _fill(im, 2, 2, 5, 14, wd_out)
    _fill(im, 3, 3, 4, 13, wd_hi)
    _fill(im, 27, 2, 30, 14, wd_out)
    _fill(im, 28, 3, 29, 13, wd_hi)
    _fill(im, 2, 2, 30, 4, wd_out)
    _fill(im, 3, 2, 29, 3, cd_hi)

    # Glowing warm beer-garden festoon string lights draped under top beam (y=4..5)
    for lx in range(6, 27, 4):
        _set(im, lx, 4, yl_top)
        _set(im, lx + 1, 4, yl_hi)
        if lx + 2 < 27:
            _set(im, lx + 2, 4, wd_mid)

    # Two striped terrace umbrella tables grounded onto the wooden deck (centered x=10, x=22)
    for cx in (10, 22):
        # Striped umbrella canopy (y=5..9)
        _fill(im, cx - 4, 5, cx + 4, 9, wd_out)
        for ux in range(cx - 3, cx + 3):
            stripe = (ux - cx) % 2 == 0
            _set(im, ux, 6, rd_hi if stripe else wh_hi)
            _set(im, ux, 7, rd_mid if stripe else wh_hi)
            _set(im, ux, 8, rd_mid if stripe else wh_mid)
        # Central pole & table top down to deck
        _fill(im, cx - 1, 9, cx + 1, 13, wd_out)
        _fill(im, cx - 3, 10, cx + 3, 12, wd_out)
        _fill(im, cx - 2, 10, cx + 2, 11, wh_hi)
        _set(im, cx - 1, 10, yl_top)  # tiny glowing beer mug / lantern on table

    # Corner potted greenery planters grounded at outer edges of deck
    _fill(im, 4, 9, 7, 13, fg_mid)
    _set(im, 5, 9, fg_hi)
    _fill(im, 25, 9, 28, 13, fg_mid)
    _set(im, 26, 9, fg_hi)
    return im


def build_bespoke_parts() -> list[str]:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    builders = {
        "m006_sign_neon_pink_1x3": _make_m006_sign_neon_pink_1x3,
        "m006_sign_neon_gold_1x2": _make_m006_sign_neon_gold_1x2,
        "m006_sign_marquee_3x1": _make_m006_sign_marquee_3x1,
        "m006_prop_rooftop_billboard_3x2": _make_m006_prop_rooftop_billboard_3x2,
        "m006_door_arcade_2x1": _make_m006_door_arcade_2x1,
        "m006_prop_beergarden_2x1": _make_m006_prop_beergarden_2x1,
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
        {"macro": "wall_span", "x": x, "y": y, "w": w, "left": f"{prefix}_ridge_l", "mids": [f"{prefix}_ridge_m"], "right": f"{prefix}_ridge_r"},
    ]
    for ry in range(y + 1, y + h - 1):
        ops.append(
            {"macro": "wall_span", "x": x, "y": ry, "w": w, "left": f"{prefix}_slope_l", "mids": [f"{prefix}_slope_mA", f"{prefix}_slope_mB"], "right": f"{prefix}_slope_r"}
        )
    ops.append(
        {"macro": "wall_span", "x": x, "y": y + h - 1, "w": w, "left": f"{prefix}_eave_l", "mids": [f"{prefix}_eave_m"], "right": f"{prefix}_eave_r"}
    )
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
# 20 Distinct Shinjuku / Shibuya / Akihabara Zatsukyo Neon Buildings
# ---------------------------------------------------------------------------

def build_20_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Narrow 5-wide vertical karaoke tower (5x12)
    b1_stamps = [
        deck_block("jp_deck_conc", 0, 0, 5, 2),
        *wall_rows("jp_wall_tile", 0, 2, 12, 5, ground_floor=True),
        # Rooftop grounded props on y=0..1 (keeping outer parapet corners crisp)
        p("jp_prop_billboard_2x1", 1, 0),
        p("jp_prop_antenna", 3, 0),
        p("jp_prop_hvac", 3, 1),
        # Dense lit karaoke floor windows (columns 1..3)
        *win_row("jp_win_casement_lit", [1, 2, 3], 3),
        *win_row("jp_win_ribbon", [1, 2, 3], 5),
        *win_row("jp_win_casement_lit", [1, 2, 3], 7),
        *win_row("jp_win_ribbon", [1, 2, 3], 9),
        # Vertical neon sode-kanban blade signs flanking tower walls
        p("m006_sign_neon_pink_1x3", 0, 2),
        p("jp_sign_neon_v2_1x2", 4, 3),
        p("m006_sign_neon_gold_1x2", 4, 6),
        p("jp_sign_neon_v_1x2", 0, 7),
        p("jp_sign_horiz_2x1", 1, 10),
        # Flush neon arcade/karaoke lobby entrance + vending machine
        p("m006_door_arcade_2x1", 1, 11),
        p("jp_prop_vending_1x1", 3, 11),
    ]
    buildings.append({
        "id": "m006_01_karaoke_tower",
        "nameKo": "네온 가라오케 펜슬 타워",
        "nameEn": "Shinjuku Vertical Karaoke Tower",
        "category": "entertainment",
        "style": "jp_neon_zatsukyo",
        "interior": "karaoke",
        "width": 5, "height": 12,
        "doorEvents": [{"x": 1, "y": 11, "w": 2, "h": 1}],
        "tags": ["가라오케", "노래방", "잡거빌딩", "네온", "신주쿠", "karaoke", "zatsukyo", "neon", "shinjuku", "pencil-tower"],
        "stamps": b1_stamps,
    })

    # 2. Game center arcade hall (9x9)
    b2_stamps = [
        deck_block("jp_deck_metal", 0, 0, 9, 3),
        *wall_rows("jp_wall_glass", 0, 3, 6, 9, ground_floor=False),
        *wall_rows("jp_wall_tile", 0, 6, 9, 9, ground_floor=True),
        # Grounded rooftop billboard + equipment on y=0..2
        p("m006_prop_rooftop_billboard_3x2", 3, 0),
        p("jp_prop_hvac", 1, 1),
        p("jp_prop_hvac", 7, 1),
        p("jp_prop_antenna", 1, 0),
        # Upper bright game-floor windows
        *win_row("jp_win_ribbon", [1, 2, 3, 5, 6, 7], 4),
        *win_row("jp_win_casement_lit", [1, 3, 5, 7], 6),
        # Marquee + flanking neon signs
        p("m006_sign_marquee_3x1", 3, 7),
        p("m006_sign_neon_pink_1x3", 0, 3),
        p("jp_sign_neon_v2_1x2", 8, 3),
        p("m006_sign_neon_gold_1x2", 8, 6),
        # Twin glowing arcade entrances + vending alcoves
        p("m006_door_arcade_2x1", 2, 8),
        p("m006_door_arcade_2x1", 5, 8),
        p("jp_prop_vending_1x1", 0, 8),
        p("jp_prop_vending_1x1", 8, 8),
    ]
    buildings.append({
        "id": "m006_02_game_center_arcade",
        "nameKo": "아케이드 게임센터 홀",
        "nameEn": "Tokyo Game Center Arcade Hall",
        "category": "entertainment",
        "style": "jp_neon_arcade",
        "interior": "arcade",
        "width": 9, "height": 9,
        "doorEvents": [{"x": 2, "y": 8, "w": 2, "h": 1}, {"x": 5, "y": 8, "w": 2, "h": 1}],
        "tags": ["게임센터", "오락실", "아케이드", "네온", "아키하바라", "arcade", "game-center", "neon", "akihabara"],
        "stamps": b2_stamps,
    })

    # 3. Akihabara electronics multi-tenant building (8x11)
    b3_stamps = [
        deck_block("jp_deck_conc", 0, 0, 8, 2),
        *wall_rows("jp_wall_tile", 0, 2, 11, 8, ground_floor=True),
        # Central vertical glass showcase spine on upper floors
        *wall_rows("gl_wall_glass_dubai", 2, 2, 9, 4, ground_floor=False),
        # Grounded rooftop billboard + antenna + hvac
        p("m006_prop_rooftop_billboard_3x2", 2, 0),
        p("jp_prop_antenna", 6, 0),
        p("jp_prop_hvac", 1, 1),
        # Multi-tenant windows
        *win_row("jp_win_ribbon", [2, 3, 4, 5], 3),
        *win_row("jp_win_casement_lit", [1, 6], 4),
        *win_row("jp_win_ribbon", [2, 3, 4, 5], 5),
        *win_row("jp_win_casement_lit", [1, 6], 6),
        *win_row("jp_win_ribbon", [2, 3, 4, 5], 7),
        p("jp_win_shop_2x1", 5, 9),
        # Stacked multi-tenant neon signs
        p("jp_sign_neon_v2_1x2", 0, 2),
        p("jp_sign_neon_v_1x2", 0, 5),
        p("m006_sign_neon_gold_1x2", 7, 3),
        p("jp_sign_neon_v2_1x2", 7, 6),
        p("jp_sign_horiz_2x1", 3, 8),
        # Ground floor electronics shop entrance + clean awning over left showcase + vending
        p("jp_awning_navy_2x1", 1, 9),
        p("jp_door_konbini_2x1", 3, 10),
        p("jp_win_shop_2x1", 1, 10),
        p("jp_prop_vending_1x1", 6, 10),
    ]
    buildings.append({
        "id": "m006_03_akiba_electronics",
        "nameKo": "아키하바라 전자 잡거빌딩",
        "nameEn": "Akihabara Electronics Multi-Tenant Building",
        "category": "commercial",
        "style": "jp_neon_zatsukyo",
        "interior": "electronics_shop",
        "width": 8, "height": 11,
        "doorEvents": [{"x": 3, "y": 10, "w": 2, "h": 1}],
        "tags": ["아키하바라", "전자상가", "잡거빌딩", "네온", "상가", "akihabara", "electronics", "multi-tenant", "neon"],
        "stamps": b3_stamps,
    })

    # 4. Shibuya fashion boutique block (7x9)
    b4_stamps = [
        deck_block("jp_deck_garden", 0, 0, 7, 2),
        *wall_rows("jp_wall_glass", 0, 2, 6, 7, ground_floor=False),
        *wall_rows("jp_wall_stucco", 0, 6, 9, 7, ground_floor=True),
        # Rooftop stair penthouse + solar on garden deck
        p("jp_prop_penthouse_2x2", 1, 0),
        p("jp_prop_solar_2x1", 4, 0),
        # Sleek curtain-wall & boutique display windows
        *win_row("jp_win_ribbon", [1, 2, 3, 4, 5], 3),
        *win_row("jp_win_ribbon", [1, 2, 3, 4, 5], 5),
        p("jp_win_shop_2x1", 1, 7),
        # Chic marquee + pink neon blade + awning cleanly above right showcase window
        p("m006_sign_marquee_3x1", 2, 6),
        p("m006_sign_neon_pink_1x3", 0, 2),
        p("jp_awning_red_2x1", 4, 7),
        p("gl_door_civic_2x1", 2, 8),
        p("jp_win_shop_2x1", 4, 8),
    ]
    buildings.append({
        "id": "m006_04_shibuya_boutique",
        "nameKo": "시부야 패션 부티크 빌딩",
        "nameEn": "Shibuya Fashion Boutique Block",
        "category": "commercial",
        "style": "jp_shibuya_modern",
        "interior": "boutique",
        "width": 7, "height": 9,
        "doorEvents": [{"x": 2, "y": 8, "w": 2, "h": 1}],
        "tags": ["시부야", "패션", "부티크", "의류매장", "네온", "shibuya", "fashion", "boutique", "shopping"],
        "stamps": b4_stamps,
    })

    # 5. Neon izakaya vertical building (6x11)
    b5_stamps = [
        deck_block("jp_deck_conc", 0, 0, 6, 2),
        *wall_rows("jp_wall_stucco", 0, 2, 9, 6, ground_floor=False),
        *wall_rows("jp_wall_machiya", 0, 9, 11, 6, ground_floor=True),
        # Rooftop tank + hvac + billboard
        p("jp_prop_tank", 1, 0),
        p("jp_prop_billboard_2x1", 3, 0),
        p("jp_prop_hvac", 1, 1),
        # Warm lit izakaya dining floor windows
        *win_row("jp_win_casement_lit", [1, 2, 3, 4], 3),
        *win_row("jp_win_shoji", [1, 2, 3, 4], 5),
        *win_row("jp_win_casement_lit", [1, 2, 3, 4], 7),
        *win_row("jp_win_lattice", [1, 4], 9),
        # Hanging glowing chochin lanterns + warm neon signs
        p("jp_prop_lanterns_2x1", 2, 9),
        p("jp_sign_neon_v_1x2", 0, 2),
        p("m006_sign_neon_gold_1x2", 5, 3),
        p("jp_sign_neon_v_1x2", 0, 6),
        p("jp_sign_horiz_2x1", 2, 8),
        # Ground floor noren curtain entrance
        p("jp_door_noren_2x1", 2, 10),
        p("jp_prop_vending_1x1", 4, 10),
    ]
    buildings.append({
        "id": "m006_05_neon_izakaya_tower",
        "nameKo": "네온 이자카야 잡거타워",
        "nameEn": "Kabukicho Neon Izakaya Vertical Building",
        "category": "dining",
        "style": "jp_neon_zatsukyo",
        "interior": "izakaya",
        "width": 6, "height": 11,
        "doorEvents": [{"x": 2, "y": 10, "w": 2, "h": 1}],
        "tags": ["이자카야", "술집", "선술집", "잡거빌딩", "네온", "초롱", "izakaya", "dining", "neon", "kabukicho"],
        "stamps": b5_stamps,
    })

    # 6. Hobby & figure mall (8x10)
    b6_stamps = [
        deck_block("jp_deck_metal", 0, 0, 8, 2),
        *wall_rows("jp_wall_tile", 0, 2, 10, 8, ground_floor=True),
        # Rooftop giant billboard + hvac
        p("m006_prop_rooftop_billboard_3x2", 2, 0),
        p("jp_prop_hvac", 6, 1),
        p("jp_prop_hvac", 1, 1),
        # Display showcase windows across floors
        p("jp_win_shop_2x1", 1, 3),
        p("jp_win_shop_2x1", 5, 3),
        *win_row("jp_win_casement_lit", [1, 2, 3, 4, 5, 6], 5),
        p("jp_win_shop_2x1", 1, 7),
        p("jp_win_shop_2x1", 5, 7),
        # Bold Akiba marquee + dual neon blades
        p("m006_sign_marquee_3x1", 2, 8),
        p("m006_sign_neon_pink_1x3", 0, 2),
        p("jp_sign_neon_v2_1x2", 7, 2),
        p("m006_sign_neon_gold_1x2", 7, 5),
        # Wide bright storefront ground floor
        p("jp_win_shop_2x1", 1, 9),
        p("jp_door_konbini_2x1", 3, 9),
        p("jp_win_shop_2x1", 5, 9),
        p("jp_prop_vending_1x1", 7, 9),
    ]
    buildings.append({
        "id": "m006_06_hobby_figure_mall",
        "nameKo": "하비·피규어 전문몰",
        "nameEn": "Akihabara Hobby & Figure Mall",
        "category": "commercial",
        "style": "jp_akiba_neon",
        "interior": "hobby_shop",
        "width": 8, "height": 10,
        "doorEvents": [{"x": 3, "y": 9, "w": 2, "h": 1}],
        "tags": ["피규어", "하비샵", "프라모델", "아키하바라", "네온", "hobby", "figure", "akihabara", "mall"],
        "stamps": b6_stamps,
    })

    # 7. Anime goods tower (6x13)
    b7_stamps = [
        deck_block("jp_deck_metal", 0, 0, 6, 2),
        *wall_rows("gl_wall_glass_dubai", 0, 2, 11, 6, ground_floor=False),
        *wall_rows("jp_wall_tile", 0, 11, 13, 6, ground_floor=True),
        # Rooftop billboard + antenna mast on 6x2 deck
        p("m006_prop_rooftop_billboard_3x2", 1, 0),
        p("jp_prop_antenna", 4, 0),
        p("jp_prop_hvac", 4, 1),
        # Vertical ribbon glass tower floors
        *win_row("jp_win_ribbon", [1, 2, 3, 4], 3),
        *win_row("jp_win_ribbon", [1, 2, 3, 4], 5),
        *win_row("jp_win_casement_lit", [1, 2, 3, 4], 7),
        *win_row("jp_win_ribbon", [1, 2, 3, 4], 9),
        # Multi-tier vivid neon blades
        p("m006_sign_neon_pink_1x3", 0, 2),
        p("m006_sign_neon_pink_1x3", 0, 7),
        p("jp_sign_neon_v2_1x2", 5, 3),
        p("m006_sign_neon_gold_1x2", 5, 6),
        p("jp_sign_neon_v_1x2", 5, 9),
        p("m006_sign_marquee_3x1", 1, 11),
        # Arcade/anime tower entrance + vending
        p("m006_door_arcade_2x1", 2, 12),
        p("jp_prop_vending_1x1", 4, 12),
    ]
    buildings.append({
        "id": "m006_07_anime_goods_tower",
        "nameKo": "애니 굿즈 멀티 타워",
        "nameEn": "Akihabara Anime Goods Tower",
        "category": "commercial",
        "style": "jp_akiba_neon",
        "interior": "anime_shop",
        "width": 6, "height": 13,
        "doorEvents": [{"x": 2, "y": 12, "w": 2, "h": 1}],
        "tags": ["애니", "굿즈", "만화", "아키하바라", "타워", "네온", "anime", "goods", "tower", "akihabara"],
        "stamps": b7_stamps,
    })

    # 8. Jazz club brick building (7x8) — retro verdigris copper sloped roof!
    b8_stamps = [
        *sloped_roof_block("jp_roof_copper", 0, 0, 7, 2),
        *wall_rows("jp_wall_brick", 0, 2, 8, 7, ground_floor=True),
        # Arched retro upper windows + warm glowing lounge windows
        *win_row("gl_win_arched", [1, 3, 5], 3),
        *win_row("jp_win_casement_lit", [1, 2, 4, 5], 5),
        # Moody jazz neon blade + horizontal signboard + navy striped awning
        p("m006_sign_neon_gold_1x2", 6, 3),
        p("jp_sign_horiz_2x1", 2, 6),
        p("jp_awning_navy_2x1", 4, 6),
        # Intimate club entrance + warm window
        p("gl_door_civic_2x1", 2, 7),
        p("jp_win_shop_2x1", 4, 7),
    ]
    buildings.append({
        "id": "m006_08_jazz_club_brick",
        "nameKo": "재즈 클럽 벽돌 빌딩",
        "nameEn": "Shinjuku Brick Jazz Club Building",
        "category": "entertainment",
        "style": "jp_retro_brick",
        "interior": "jazz_club",
        "width": 7, "height": 8,
        "doorEvents": [{"x": 2, "y": 7, "w": 2, "h": 1}],
        "tags": ["재즈", "재즈클럽", "벽돌", "바", "신주쿠", "jazz", "club", "brick", "bar", "retro"],
        "stamps": b8_stamps,
    })

    # 9. Livehouse venue (8x8)
    b9_stamps = [
        deck_block("jp_deck_metal", 0, 0, 8, 2),
        *wall_rows("gl_wall_industrial", 0, 2, 6, 8, ground_floor=False),
        *wall_rows("jp_wall_brick", 0, 6, 8, 8, ground_floor=True),
        # Rooftop mechanical penthouse + dual hvac
        p("jp_prop_penthouse_2x2", 1, 0),
        p("jp_prop_hvac", 4, 0),
        p("jp_prop_hvac", 5, 0),
        p("jp_prop_antenna", 6, 0),
        # Acoustic industrial venue upper windows (sparingly lit sound booths)
        *win_row("jp_win_casement_lit", [2, 5], 3),
        *win_row("jp_win_ribbon", [2, 3, 4, 5], 5),
        # Giant livehouse marquee + pink neon blade
        p("m006_sign_marquee_3x1", 2, 6),
        p("m006_sign_neon_pink_1x3", 0, 2),
        p("jp_sign_neon_v_1x2", 7, 3),
        # Main neon stage entry + side gear load-in shutter
        p("m006_door_arcade_2x1", 2, 7),
        p("jp_door_shutter_2x1", 5, 7),
    ]
    buildings.append({
        "id": "m006_09_livehouse_venue",
        "nameKo": "라이브하우스 공연장",
        "nameEn": "Shimokitazawa Livehouse Venue",
        "category": "entertainment",
        "style": "jp_livehouse",
        "interior": "livehouse",
        "width": 8, "height": 8,
        "doorEvents": [{"x": 2, "y": 7, "w": 2, "h": 1}],
        "tags": ["라이브하우스", "공연장", "밴드", "인디", "네온", "livehouse", "music", "venue", "concert"],
        "stamps": b9_stamps,
    })

    # 10. Capsule hotel tower (6x12)
    b10_stamps = [
        deck_block("jp_deck_conc", 0, 0, 6, 2),
        *wall_rows("gl_wall_civic_white", 0, 2, 10, 6, ground_floor=False),
        *wall_rows("jp_wall_tile", 0, 10, 12, 6, ground_floor=True),
        # Rooftop billboard + water tank + hvac (inset inside parapet corners)
        p("jp_prop_billboard_2x1", 1, 0),
        p("jp_prop_tank", 4, 0),
        p("jp_prop_hvac", 4, 1),
        # Dense modular capsule/cabin window grid
        *win_row("jp_win_balc", [1, 2, 3, 4], 3),
        *win_row("jp_win_casement_lit", [1, 2, 3, 4], 5),
        *win_row("jp_win_balc", [1, 2, 3, 4], 7),
        *win_row("jp_win_casement_lit", [1, 2, 3, 4], 9),
        # Crisp blue/white hotel neon blade signs
        p("jp_sign_neon_v2_1x2", 0, 2),
        p("jp_sign_neon_v2_1x2", 5, 5),
        p("jp_sign_horiz_2x1", 2, 10),
        # 24h lobby entrance + vending machine
        p("jp_door_konbini_2x1", 2, 11),
        p("jp_prop_vending_1x1", 4, 11),
    ]
    buildings.append({
        "id": "m006_10_capsule_hotel_tower",
        "nameKo": "캡슐호텔 네온 타워",
        "nameEn": "Shinjuku Capsule Hotel Tower",
        "category": "hospitality",
        "style": "jp_capsule_hotel",
        "interior": "hotel",
        "width": 6, "height": 12,
        "doorEvents": [{"x": 2, "y": 11, "w": 2, "h": 1}],
        "tags": ["캡슐호텔", "호텔", "숙박", "신주쿠", "네온", "capsule-hotel", "hotel", "lodging", "tower"],
        "stamps": b10_stamps,
    })

    # 11. Internet cafe building (7x10)
    b11_stamps = [
        deck_block("jp_deck_conc", 0, 0, 7, 2),
        *wall_rows("jp_wall_stucco", 0, 2, 8, 7, ground_floor=False),
        *wall_rows("jp_wall_tile", 0, 8, 10, 7, ground_floor=True),
        # Rooftop billboard + hvac + antenna
        p("jp_prop_billboard_2x1", 2, 0),
        p("jp_prop_hvac", 5, 1),
        p("jp_prop_antenna", 1, 0),
        # Booth windows
        *win_row("jp_win_ribbon", [1, 2, 3, 4, 5], 3),
        *win_row("jp_win_casement_lit", [1, 2, 4, 5], 5),
        *win_row("jp_win_ribbon", [1, 2, 3, 4, 5], 7),
        # Multi-floor 24h manga/net-cafe signs
        p("jp_sign_neon_v_1x2", 0, 2),
        p("m006_sign_neon_gold_1x2", 6, 3),
        p("jp_sign_neon_v2_1x2", 0, 6),
        p("jp_sign_horiz_2x1", 2, 8),
        # Ground entry + showcase + vending
        p("jp_door_konbini_2x1", 2, 9),
        p("jp_win_shop_2x1", 4, 9),
        p("jp_prop_vending_1x1", 1, 9),
    ]
    buildings.append({
        "id": "m006_11_internet_cafe_bldg",
        "nameKo": "만화·인터넷카페 빌딩",
        "nameEn": "24h Manga & Internet Cafe Building",
        "category": "entertainment",
        "style": "jp_neon_zatsukyo",
        "interior": "internet_cafe",
        "width": 7, "height": 10,
        "doorEvents": [{"x": 2, "y": 9, "w": 2, "h": 1}],
        "tags": ["인터넷카페", "만화카페", "PC방", "잡거빌딩", "네온", "internet-cafe", "manga-cafe", "24h"],
        "stamps": b11_stamps,
    })

    # 12. Rooftop beer-garden building (9x9)
    b12_stamps = [
        deck_block("jp_deck_garden", 0, 0, 9, 3),
        *wall_rows("jp_wall_brick", 0, 3, 7, 9, ground_floor=False),
        *wall_rows("jp_wall_tile", 0, 7, 9, 9, ground_floor=True),
        # Lush 9x3 rooftop beer garden with twin pergolas + stair penthouse!
        p("jp_prop_penthouse_2x2", 1, 0),
        p("m006_prop_beergarden_2x1", 4, 1),
        p("m006_prop_beergarden_2x1", 6, 1),
        # Warm glowing restaurant windows
        *win_row("jp_win_casement_lit", [1, 2, 3, 5, 6, 7], 4),
        *win_row("jp_win_balc", [1, 2, 3, 5, 6, 7], 6),
        # Festive lanterns, green kissaten awning & vertical red neon
        p("jp_prop_lanterns_2x1", 3, 7),
        p("jp_awning_green_2x1", 6, 7),
        p("jp_sign_neon_v_1x2", 0, 3),
        p("m006_sign_neon_gold_1x2", 8, 4),
        # Ground entrance & wide dining window
        p("jp_door_noren_2x1", 3, 8),
        p("jp_win_shop_2x1", 6, 8),
        p("jp_win_shop_2x1", 1, 8),
    ]
    buildings.append({
        "id": "m006_12_rooftop_beergarden",
        "nameKo": "옥상 비어가든 빌딩",
        "nameEn": "Shinjuku Rooftop Beer-Garden Building",
        "category": "dining",
        "style": "jp_rooftop_garden",
        "interior": "beer_garden",
        "width": 9, "height": 9,
        "doorEvents": [{"x": 3, "y": 8, "w": 2, "h": 1}],
        "tags": ["비어가든", "옥상", "루프탑", "레스토랑", "이자카야", "beer-garden", "rooftop", "dining", "terrace"],
        "stamps": b12_stamps,
    })

    # 13. Bowling & billiards hall (10x8)
    b13_stamps = [
        deck_block("jp_deck_metal", 0, 0, 10, 2),
        *wall_rows("jp_wall_tile", 0, 2, 8, 10, ground_floor=True),
        # Rooftop billboard + skylight + dual hvac on 10x2 deck
        p("m006_prop_rooftop_billboard_3x2", 3, 0),
        p("gl_prop_skylight_2x1", 1, 1),
        p("jp_prop_hvac", 7, 1),
        p("jp_prop_hvac", 8, 1),
        # Long bowling-lane floor ribbon windows
        *win_row("jp_win_ribbon", [1, 2, 3, 4, 5, 6, 7, 8], 3),
        *win_row("jp_win_casement_lit", [1, 3, 5, 7, 8], 5),
        # Bold retro-neon marquee + side blades
        p("m006_sign_marquee_3x1", 3, 6),
        p("jp_sign_neon_v2_1x2", 0, 2),
        p("m006_sign_neon_gold_1x2", 9, 2),
        p("jp_sign_horiz_2x1", 7, 6),
        # Ground arcade + billiards double entrances
        p("m006_door_arcade_2x1", 2, 7),
        p("jp_win_shop_2x1", 4, 7),
        p("jp_door_konbini_2x1", 7, 7),
        p("jp_prop_vending_1x1", 0, 7),
    ]
    buildings.append({
        "id": "m006_13_bowling_billiards",
        "nameKo": "볼링·당구 레저홀",
        "nameEn": "Shibuya Bowling & Billiards Hall",
        "category": "entertainment",
        "style": "jp_neon_arcade",
        "interior": "bowling_alley",
        "width": 10, "height": 8,
        "doorEvents": [{"x": 2, "y": 7, "w": 2, "h": 1}, {"x": 7, "y": 7, "w": 2, "h": 1}],
        "tags": ["볼링장", "당구장", "레저", "네온", "시부야", "bowling", "billiards", "entertainment", "arcade"],
        "stamps": b13_stamps,
    })

    # 14. Corner billboard commercial block (8x10) — asymmetric stepped billboard tower!
    b14_stamps = [
        # Lower podium (full width 8, roof terrace y=4..5, walls y=6..9)
        deck_block("jp_deck_conc", 0, 4, 8, 2),
        *wall_rows("jp_wall_tile", 0, 6, 10, 8, ground_floor=True),
        # Upper corner tower (left 5 cols x=0..4, roof y=0..1, walls y=2..4)
        deck_block("jp_deck_metal", 0, 0, 5, 2),
        *wall_rows("jp_wall_glass", 0, 2, 5, 5, ground_floor=False),
        # Twin grounded billboards — giant crown billboard + mid-terrace billboard!
        p("m006_prop_rooftop_billboard_3x2", 1, 0),
        p("jp_prop_billboard_2x1", 5, 4),
        p("jp_prop_hvac", 7, 5),
        # Glass tower & commercial podium windows
        *win_row("jp_win_ribbon", [1, 2, 3], 3),
        *win_row("jp_win_casement_lit", [1, 2, 3, 4, 5, 6], 6),
        *win_row("jp_win_ribbon", [1, 2, 5, 6], 8),
        # Dense Shibuya crossing neon stack
        p("m006_sign_neon_pink_1x3", 0, 2),
        p("m006_sign_neon_gold_1x2", 4, 2),
        p("jp_sign_neon_v2_1x2", 7, 6),
        p("m006_sign_marquee_3x1", 2, 7),
        # Corner retail ground floor
        p("jp_win_shop_2x1", 1, 9),
        p("jp_door_konbini_2x1", 3, 9),
        p("jp_win_shop_2x1", 5, 9),
    ]
    buildings.append({
        "id": "m006_14_corner_billboard_block",
        "nameKo": "교차로 대형간판 상업블록",
        "nameEn": "Shibuya Corner Billboard Commercial Block",
        "category": "commercial",
        "style": "jp_shibuya_neon",
        "interior": "shop",
        "width": 8, "height": 10,
        "doorEvents": [{"x": 3, "y": 9, "w": 2, "h": 1}],
        "tags": ["교차로", "전광판", "대형간판", "시부야", "상업빌딩", "네온", "billboard", "corner", "shibuya", "neon"],
        "stamps": b14_stamps,
    })

    # 15. Retro movie theater (9x8)
    b15_stamps = [
        deck_block("jp_deck_conc", 0, 0, 9, 2),
        *wall_rows("jp_wall_brick", 0, 2, 8, 9, ground_floor=True),
        # Rooftop projector penthouse + retro cinema billboard
        p("jp_prop_penthouse_2x2", 1, 0),
        p("jp_prop_billboard_2x1", 4, 0),
        p("jp_prop_hvac", 7, 1),
        # Upper mezzanine cinema windows
        *win_row("gl_win_arched", [1, 3, 5, 7], 3),
        *win_row("jp_win_casement_lit", [1, 7], 5),
        # Grand central theater marquee + flanking red movie poster awnings
        p("m006_sign_marquee_3x1", 3, 5),
        p("jp_sign_neon_v_1x2", 0, 3),
        p("m006_sign_neon_gold_1x2", 8, 3),
        p("jp_awning_red_2x1", 1, 6),
        p("jp_awning_red_2x1", 6, 6),
        # Box-office showcase windows + grand glowing cinema entrance
        p("jp_win_shop_2x1", 1, 7),
        p("m006_door_arcade_2x1", 3, 7),
        p("jp_win_shop_2x1", 6, 7),
    ]
    buildings.append({
        "id": "m006_15_retro_movie_theater",
        "nameKo": "레트로 명화극장",
        "nameEn": "Showa Retro Movie Theater",
        "category": "entertainment",
        "style": "jp_retro_cinema",
        "interior": "cinema",
        "width": 9, "height": 8,
        "doorEvents": [{"x": 3, "y": 7, "w": 2, "h": 1}],
        "tags": ["영화관", "명화극장", "극장", "레트로", "네온", "cinema", "movie-theater", "retro", "marquee"],
        "stamps": b15_stamps,
    })

    # 16. Comedy club building (7x9)
    b16_stamps = [
        deck_block("jp_deck_conc", 0, 0, 7, 2),
        *wall_rows("jp_wall_stucco", 0, 2, 7, 7, ground_floor=False),
        *wall_rows("jp_wall_brick", 0, 7, 9, 7, ground_floor=True),
        # Rooftop billboard + hvac + antenna
        p("jp_prop_billboard_2x1", 2, 0),
        p("jp_prop_hvac", 5, 1),
        p("jp_prop_antenna", 1, 0),
        # Upper rehearsal/stage windows
        *win_row("jp_win_casement_lit", [1, 2, 4, 5], 3),
        *win_row("jp_win_balc", [1, 3, 5], 5),
        # Lively marquee + lanterns + gold/red neon signs
        p("m006_sign_marquee_3x1", 2, 6),
        p("jp_sign_neon_v_1x2", 0, 2),
        p("m006_sign_neon_gold_1x2", 6, 2),
        p("jp_prop_lanterns_2x1", 1, 7),
        p("jp_awning_red_2x1", 4, 7),
        # Yose/comedy hall entrance + ticket window
        p("jp_door_noren_2x1", 2, 8),
        p("jp_win_shop_2x1", 4, 8),
    ]
    buildings.append({
        "id": "m006_16_comedy_club_bldg",
        "nameKo": "코미디·요세 극장 빌딩",
        "nameEn": "Tokyo Comedy Club & Yose Building",
        "category": "entertainment",
        "style": "jp_yose_neon",
        "interior": "theater",
        "width": 7, "height": 9,
        "doorEvents": [{"x": 2, "y": 8, "w": 2, "h": 1}],
        "tags": ["코미디클럽", "요세", "소극장", "공연장", "네온", "comedy-club", "theater", "yose", "entertainment"],
        "stamps": b16_stamps,
    })

    # 17. Late-night dining tower (7x12)
    b17_stamps = [
        deck_block("jp_deck_conc", 0, 0, 7, 2),
        *wall_rows("jp_wall_tile", 0, 2, 9, 7, ground_floor=False),
        *wall_rows("jp_wall_machiya", 0, 9, 12, 7, ground_floor=True),
        # Rooftop tank + hvac + billboard
        p("jp_prop_tank", 1, 0),
        p("jp_prop_billboard_2x1", 3, 0),
        p("jp_prop_hvac", 5, 1),
        # Multi-floor ramen/yakiniku/izakaya windows
        *win_row("jp_win_balc", [1, 2, 3, 4, 5], 3),
        *win_row("jp_win_casement_lit", [1, 2, 4, 5], 5),
        *win_row("jp_win_balc", [1, 2, 3, 4, 5], 7),
        *win_row("jp_win_shoji", [1, 2, 4, 5], 9),
        # Stacked glowing lanterns & neon blades
        p("jp_prop_lanterns_2x1", 1, 10),
        p("jp_prop_lanterns_2x1", 4, 10),
        p("jp_sign_neon_v_1x2", 0, 2),
        p("m006_sign_neon_gold_1x2", 6, 3),
        p("jp_sign_neon_v2_1x2", 0, 6),
        p("jp_sign_neon_v_1x2", 6, 6),
        p("jp_sign_horiz_2x1", 2, 8),
        # Twin late-night restaurant entrances
        p("jp_door_noren_2x1", 1, 11),
        p("jp_door_sliding_1x1", 4, 11),
        p("jp_prop_vending_1x1", 5, 11),
    ]
    buildings.append({
        "id": "m006_17_latenight_dining_tower",
        "nameKo": "심야 미식 타워",
        "nameEn": "Shinjuku Late-Night Dining Tower",
        "category": "dining",
        "style": "jp_neon_zatsukyo",
        "interior": "restaurant",
        "width": 7, "height": 12,
        "doorEvents": [{"x": 1, "y": 11, "w": 2, "h": 1}, {"x": 4, "y": 11, "w": 1, "h": 1}],
        "tags": ["심야식당", "미식타워", "라멘", "야키니쿠", "이자카야", "잡거빌딩", "dining", "late-night", "tower", "neon"],
        "stamps": b17_stamps,
    })

    # 18. Youth fashion complex (10x11) — stepped Shibuya/Harajuku terrace flagship!
    b18_stamps = [
        # Lower podium (full width 10, roof terrace y=5..6, walls y=7..10)
        deck_block("jp_deck_conc", 0, 5, 10, 2),
        *wall_rows("gl_wall_civic_white", 0, 7, 11, 10, ground_floor=True),
        # Upper stepped glass wing (left 7 cols x=0..6, garden roof y=0..1, walls y=2..5)
        deck_block("jp_deck_garden", 0, 0, 7, 2),
        *wall_rows("jp_wall_glass", 0, 2, 6, 7, ground_floor=False),
        # Grounded props on upper roof + open right terrace (x=7..9, y=5..6)!
        p("m006_prop_rooftop_billboard_3x2", 2, 0),
        p("jp_prop_hvac", 5, 1),
        p("m006_prop_beergarden_2x1", 7, 5),
        # Curtain-wall upper floors + showcase podium
        *win_row("jp_win_ribbon", [1, 2, 3, 4, 5], 3),
        *win_row("jp_win_ribbon", [1, 2, 3, 4, 5], 5),
        *win_row("jp_win_casement_lit", [1, 2, 4, 5, 7, 8], 7),
        p("jp_win_shop_2x1", 7, 9),
        # Neon marquee + pink vertical blade + navy awning cleanly above left showcase
        p("m006_sign_marquee_3x1", 3, 8),
        p("m006_sign_neon_pink_1x3", 0, 2),
        p("jp_sign_neon_v2_1x2", 9, 7),
        p("jp_awning_navy_2x1", 1, 9),
        # Dual shopping entrances + ground showcases
        p("gl_door_terminal_2x1", 3, 10),
        p("jp_door_konbini_2x1", 6, 10),
        p("jp_win_shop_2x1", 1, 10),
    ]
    buildings.append({
        "id": "m006_18_youth_fashion_complex",
        "nameKo": "유스 패션 복합몰",
        "nameEn": "Shibuya Youth Fashion Complex",
        "category": "commercial",
        "style": "jp_shibuya_modern",
        "interior": "fashion_mall",
        "width": 10, "height": 11,
        "doorEvents": [{"x": 3, "y": 10, "w": 2, "h": 1}, {"x": 6, "y": 10, "w": 2, "h": 1}],
        "tags": ["패션몰", "복합몰", "시부야", "하라주쿠", "쇼핑몰", "네온", "fashion-complex", "shibuya", "harajuku", "mall"],
        "stamps": b18_stamps,
    })

    # 19. Bowling-alley plaza building (11x9)
    b19_stamps = [
        deck_block("jp_deck_metal", 0, 0, 11, 3),
        *wall_rows("jp_wall_glass", 0, 3, 6, 11, ground_floor=False),
        *wall_rows("jp_wall_tile", 0, 6, 9, 11, ground_floor=True),
        # Broad 11x3 rooftop with giant billboard, penthouse, solar & hvac
        p("jp_prop_penthouse_2x2", 1, 0),
        p("m006_prop_rooftop_billboard_3x2", 4, 0),
        p("jp_prop_solar_2x1", 8, 0),
        p("jp_prop_hvac", 8, 1),
        p("jp_prop_hvac", 9, 1),
        # Wide glass leisure facade
        *win_row("jp_win_ribbon", [1, 2, 3, 4, 5, 6, 7, 8, 9], 4),
        *win_row("jp_win_casement_lit", [1, 3, 5, 7, 9], 6),
        # Twin glowing marquees + side neon blades
        p("m006_sign_marquee_3x1", 1, 7),
        p("m006_sign_marquee_3x1", 7, 7),
        p("m006_sign_neon_pink_1x3", 0, 3),
        p("jp_sign_neon_v2_1x2", 10, 3),
        # Grand plaza entrances + vending machines + showcase
        p("m006_door_arcade_2x1", 2, 8),
        p("jp_win_shop_2x1", 4, 8),
        p("gl_door_terminal_2x1", 7, 8),
        p("jp_prop_vending_1x1", 0, 8),
        p("jp_prop_vending_1x1", 10, 8),
    ]
    buildings.append({
        "id": "m006_19_bowling_plaza_bldg",
        "nameKo": "볼링 아케이드 플라자",
        "nameEn": "Shinjuku Bowling-Alley Plaza Building",
        "category": "entertainment",
        "style": "jp_neon_plaza",
        "interior": "bowling_plaza",
        "width": 11, "height": 9,
        "doorEvents": [{"x": 2, "y": 8, "w": 2, "h": 1}, {"x": 7, "y": 8, "w": 2, "h": 1}],
        "tags": ["볼링", "플라자", "복합오락", "아케이드", "네온", "bowling-plaza", "entertainment", "arcade", "shinjuku"],
        "stamps": b19_stamps,
    })

    # 20. Shinjuku flagship neon tower (11x13) — grand stepped Kabukicho centerpiece!
    b20_stamps = [
        # Broad podium (full width 11, roof terrace y=6..7, walls y=8..12)
        deck_block("jp_deck_conc", 0, 6, 11, 2),
        *wall_rows("jp_wall_glass", 0, 8, 11, 11, ground_floor=False),
        *wall_rows("jp_wall_tile", 0, 11, 13, 11, ground_floor=True),
        # Centered tall flagship tower (x=2..8, width=7, roof y=0..1, walls y=2..6)
        deck_block("jp_deck_metal", 2, 0, 7, 2),
        *wall_rows("gl_wall_glass_dubai", 2, 2, 7, 7, ground_floor=False),
        # Crown rooftop props strictly on solid roof cells (x=2..8, y=0..1)
        p("m006_prop_rooftop_billboard_3x2", 4, 0),
        p("jp_prop_antenna", 2, 0),
        p("gl_prop_sat_dish", 7, 0),
        p("jp_prop_hvac", 7, 1),
        # Stepped podium flank terrace props strictly on solid roof cells (x=0..1 and x=9..10, y=6..7)
        p("m006_prop_beergarden_2x1", 0, 6),
        p("jp_prop_billboard_2x1", 9, 6),
        # Upper glass tower windows
        *win_row("jp_win_ribbon", [3, 4, 5, 6, 7], 3),
        *win_row("jp_win_ribbon", [3, 4, 5, 6, 7], 5),
        # Podium entertainment & retail windows
        *win_row("jp_win_ribbon", [1, 2, 3, 4, 5, 6, 7, 8, 9], 8),
        *win_row("jp_win_casement_lit", [1, 2, 4, 5, 6, 8, 9], 10),
        # Iconic multi-layered Shinjuku neon signage
        p("m006_sign_neon_pink_1x3", 2, 2),
        p("m006_sign_neon_gold_1x2", 8, 2),
        p("jp_sign_neon_v2_1x2", 0, 8),
        p("m006_sign_neon_pink_1x3", 10, 8),
        p("m006_sign_marquee_3x1", 4, 11),
        p("jp_sign_horiz_2x1", 1, 11),
        p("jp_sign_horiz_2x1", 8, 11),
        # Grand dual entrances + showcase + vending
        p("m006_door_arcade_2x1", 2, 12),
        p("gl_door_terminal_2x1", 5, 12),
        p("jp_win_shop_2x1", 7, 12),
        p("jp_prop_vending_1x1", 0, 12),
        p("jp_prop_vending_1x1", 10, 12),
    ]
    buildings.append({
        "id": "m006_20_shinjuku_flagship_tower",
        "nameKo": "신주쿠 플래그십 네온 타워",
        "nameEn": "Shinjuku Flagship Neon Tower",
        "category": "landmark",
        "style": "jp_shinjuku_flagship",
        "interior": "entertainment_tower",
        "width": 11, "height": 13,
        "doorEvents": [{"x": 2, "y": 12, "w": 2, "h": 1}, {"x": 5, "y": 12, "w": 2, "h": 1}],
        "tags": ["신주쿠", "가부키초", "플래그십", "네온타워", "랜드마크", "복합타워", "shinjuku", "kabukicho", "flagship", "landmark", "neon"],
        "stamps": b20_stamps,
    })

    # Sanity-check dimensions requested (widths 5..11, heights 7..13, 20 distinct)
    assert len(buildings) == 20
    for b in buildings:
        w, h = b["width"], b["height"]
        assert 5 <= w <= 11, f"{b['id']}: width {w} outside 5..11"
        assert 7 <= h <= 13, f"{b['id']}: height {h} outside 7..13"
    return buildings


def main() -> None:
    created_parts = build_bespoke_parts()
    print(f"[{PACK_ID}] Verified {len(created_parts)} bespoke parts: {', '.join(created_parts)}")
    buildings = build_20_buildings()
    manifest = build_modern_pack(PACK_ID, PACK_CODE, REGION, PACK_TITLE, buildings)
    print(
        f"[{PACK_ID}] DONE: count={manifest['count']}, "
        f"uniqueTilesInPack={manifest['uniqueTilesInPack']}, "
        f"bespokeParts={len(created_parts)}"
    )


if __name__ == "__main__":
    main()
