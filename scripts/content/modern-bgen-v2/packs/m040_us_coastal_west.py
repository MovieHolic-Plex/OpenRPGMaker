"""Pack `m040_us_coastal_west` — US West Coast, Miami, New Orleans & Southwest Regional Architecture (20 Buildings).

Authors 6 bespoke signature hero parts (`m040_*`) into
`tiledata/modern-city/global2000/packs/m040_us_coastal_west/parts/` and compiles
20 distinct 3/4 top-down US regional buildings (widths 6..13, heights 5..11)
into `tiledata/modern-city/global2000/packs/m040_us_coastal_west/`.

Strict guarantees:
- Locked `fable-city.json` palette (pv=0, av=0, #000000=0px, single 8-connected bespoke parts).
- Genuine 3/4 top-down roof depth (>= 2 roof rows on every building and wing).
- Grounded rooftop equipment strictly placed on solid roof cells (8-connected gate).
- Zero overlapping windows/doors and flush bottom-row `doorEvents`.

Run:
    PYTHONPATH=harness/building-gen python3 scripts/content/modern-bgen-v2/packs/m040_us_coastal_west.py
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
    verify_modern_part,
)

PACK_ID = "m040_us_coastal_west"
PACK_CODE = "m040"
REGION = "us"
PACK_TITLE = "미국 서부·마이애미·지역 건축 20종"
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
# 6 Bespoke Signature Hero Parts (`m040_*`)
# ---------------------------------------------------------------------------

def _make_m040_sign_miami_neon_2x1() -> Image.Image:
    """32x16 Miami Beach pastel pink & aqua-teal Art Deco neon sign with chrome crest."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    ink = rc("ink", 1)
    st_dk, st_mid, st_hi = rc("steel", 1), rc("steel", 4), rc("coolwhite", 5)
    pk_dk, pk_mid, pk_hi, pk_top = rc("pink", 1), rc("pink", 3), rc("pink", 4), rc("pink", 5)
    tl_dk, tl_mid, tl_hi, tl_top = rc("teal", 1), rc("teal", 3), rc("teal", 4), rc("teal", 5)
    yl_hi = rc("yellow", 5)

    # Stepped Art Deco sunburst chrome crown (y=0..3, x=9..23)
    _fill(im, 13, 0, 19, 1, ink)
    _fill(im, 11, 1, 21, 2, st_hi)
    _fill(im, 14, 1, 18, 2, yl_hi)
    _fill(im, 9, 2, 23, 3, st_mid)
    _fill(im, 10, 2, 22, 3, tl_hi)

    # Main streamlined deco sign housing (x=2..30, y=3..14)
    _fill(im, 2, 3, 30, 14, ink)
    _fill(im, 3, 4, 29, 13, tl_dk)
    # Chrome speed-fins flanking left & right (x=1..3, x=29..31)
    for sy in (5, 8, 11):
        _fill(im, 1, sy, 3, sy + 1, st_hi)
        _fill(im, 29, sy, 31, sy + 1, st_hi)
        _set(im, 1, sy + 1, st_dk)
        _set(im, 30, sy + 1, st_dk)

    # Outer glowing aqua-teal neon tube border
    _fill(im, 4, 4, 28, 5, tl_top)
    _fill(im, 4, 12, 28, 13, tl_hi)
    _fill(im, 3, 5, 4, 12, tl_hi)
    _fill(im, 28, 5, 29, 12, tl_mid)

    # Inner dark backdrop + glowing pastel-pink neon lettering bars
    _fill(im, 5, 5, 27, 12, pk_dk)
    _fill(im, 6, 6, 26, 7, pk_top)
    _fill(im, 6, 7, 26, 8, pk_hi)
    # Stylized deco letter pulses along center row
    for lx in (7, 10, 13, 17, 20, 23):
        _fill(im, lx, 9, lx + 2, 11, pk_top)
        _set(im, lx, 9, yl_hi)
    _set(im, 15, 9, tl_top)
    _set(im, 16, 10, tl_top)

    # Bottom chrome mounting bar & cast shadow (y=13..16)
    _fill(im, 4, 13, 28, 14, st_mid)
    _fill(im, 5, 14, 27, 15, st_dk)
    _fill(im, 7, 15, 25, 16, ink)
    return im


def _make_m040_balc_nola_iron_2x1() -> Image.Image:
    """32x16 New Orleans French Quarter wrought-iron lacework balcony with fern planters."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    ir_out, ir_dk, ir_mid, ir_hi = rc("steel", 0), rc("steel", 1), rc("steel", 3), rc("steel", 5)
    fl_dk, fl_mid, fl_hi, fl_top = rc("foliage", 1), rc("foliage", 3), rc("foliage", 4), rc("foliage", 5)
    pk_hi = rc("pink", 4)
    yl_mid, yl_hi = rc("yellow", 3), rc("yellow", 5)
    cd_lo, cd_mid = rc("cedar", 1), rc("cedar", 3)

    # Full-width top iron handrail (y=2..4)
    _fill(im, 0, 2, 32, 3, ir_hi)
    _fill(im, 0, 3, 32, 4, ir_out)

    # Wrought-iron filigree scrollwork railing (y=4..12)
    for x in range(1, 32, 3):
        _fill(im, x, 4, x + 1, 12, ir_dk)
    # Horizontal mid lacework rail & decorative diamond scrolls
    _fill(im, 0, 7, 32, 8, ir_out)
    for cx in (4, 10, 16, 22, 28):
        _set(im, cx, 5, ir_mid)
        _set(im, cx - 1, 6, ir_dk)
        _set(im, cx + 1, 6, ir_dk)
        _set(im, cx - 1, 9, ir_dk)
        _set(im, cx + 1, 9, ir_dk)
        _set(im, cx, 10, ir_mid)

    # Twin warm brass carriage sconces on left/right corner posts (x=0..3, x=29..32)
    for sx in (1, 30):
        _fill(im, sx - 1, 0, sx + 2, 3, ir_dk)
        _set(im, sx, 1, yl_hi)
        _set(im, sx, 2, yl_mid)

    # Twin hanging fern & bougainvillea planter boxes tucked onto rail (x=4..10, x=22..28)
    for px0 in (4, 22):
        # Terracotta/cedar planter box hanging on railing
        _fill(im, px0, 4, px0 + 6, 7, cd_lo)
        _fill(im, px0 + 1, 4, px0 + 5, 6, cd_mid)
        # Lush overflowing ferns & blossoms above/over box
        _fill(im, px0 - 1, 1, px0 + 7, 4, fl_dk)
        _fill(im, px0, 1, px0 + 6, 3, fl_mid)
        _set(im, px0 + 1, 1, fl_top)
        _set(im, px0 + 4, 1, fl_hi)
        _set(im, px0 + 2, 2, pk_hi)
        _set(im, px0 + 5, 2, pk_hi)
        _set(im, px0, 4, fl_hi)
        _set(im, px0 + 5, 4, fl_mid)

    # Balcony deck slab + cast-iron scrolled brackets underneath (y=11..16)
    _fill(im, 0, 11, 32, 12, ir_mid)
    _fill(im, 0, 12, 32, 14, ir_out)
    for bx in (2, 10, 20, 28):
        _fill(im, bx, 14, bx + 2, 16, ir_dk)
        _set(im, bx, 14, ir_mid)
    return im


def _make_m040_win_sf_bay_2x1() -> Image.Image:
    """32x16 San Francisco Painted Lady projecting 3-sided Victorian bay window."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    ink = rc("ink", 1)
    wh_lo, wh_mid, wh_hi = rc("white", 2), rc("white", 4), rc("white", 6)
    cr_lo, cr_mid, cr_hi = rc("cream", 2), rc("cream", 4), rc("cream", 6)
    pk_lo, pk_mid, pk_hi = rc("pink", 2), rc("pink", 3), rc("pink", 4)
    tl_dk, tl_mid, tl_hi = rc("teal", 1), rc("teal", 3), rc("teal", 4)
    gl_dk, gl_mid, gl_hi = rc("glass", 1), rc("glass", 3), rc("glass", 5)
    yl_mid, yl_hi = rc("yellow", 3), rc("yellow", 5)

    # Ornate projecting Victorian crown cornice (y=0..4, x=1..31)
    _fill(im, 1, 0, 31, 1, ink)
    _fill(im, 1, 1, 31, 2, wh_hi)
    _fill(im, 2, 2, 30, 3, pk_hi)
    for dx in range(3, 29, 3):
        _set(im, dx, 2, cr_hi)  # Victorian dentil trim
    _fill(im, 2, 3, 30, 4, tl_dk)

    # Projecting 3-facet bay frame (y=4..12, x=2..30)
    _fill(im, 2, 4, 30, 12, ink)
    _fill(im, 3, 4, 29, 12, wh_mid)
    # Painted Lady decorative corner pilasters (x=3, x=9, x=22, x=28)
    for px in (3, 9, 22, 28):
        _fill(im, px, 4, px + 1, 12, wh_hi)
    _fill(im, 2, 4, 3, 12, tl_mid)
    _fill(im, 29, 4, 30, 12, tl_dk)

    # Three faceted bay glass panes: left canted (4..9), center broad (10..22), right canted (23..28)
    for x0, x1 in ((4, 9), (10, 22), (23, 28)):
        _fill(im, x0, 4, x1, 11, gl_dk)
        # Upper cool sky reflection & stained-glass transom strip
        _fill(im, x0, 4, x1, 5, tl_hi)
        _fill(im, x0, 5, x1, 7, gl_mid)
        _set(im, x0, 5, gl_hi)
        # Warm lit parlor interior lower sash
        _fill(im, x0, 8, x1, 11, yl_mid)
        _fill(im, x0 + 1, 8, x1 - 1, 10, yl_hi)
        # Crisp white sash cross-bar (y=7)
        _fill(im, x0, 7, x1, 8, wh_hi)
    # Center bay vertical mullion
    _fill(im, 15, 4, 17, 11, wh_hi)
    _set(im, 16, 5, wh_lo)
    _set(im, 16, 9, wh_lo)

    # Projecting apron sill & decorative pastel recessed panels (y=11..16)
    _fill(im, 1, 11, 31, 12, wh_hi)
    _fill(im, 2, 12, 30, 15, pk_lo)
    _fill(im, 4, 13, 9, 14, cr_mid)
    _fill(im, 11, 13, 21, 14, cr_hi)
    _fill(im, 23, 13, 28, 14, cr_lo)
    _fill(im, 3, 15, 29, 16, ink)
    return im


def _make_m040_prop_palm_terrace_1x2() -> Image.Image:
    """16x32 Coastal / Miami / LA potted architectural palm in terracotta urn (single 8-conn)."""
    im = Image.new("RGBA", (16, 32), TRANSPARENT)
    fl_out, fl_dk, fl_mid, fl_hi, fl_top = (
        rc("foliage", 0),
        rc("foliage", 2),
        rc("foliage", 3),
        rc("foliage", 4),
        rc("foliage", 5),
    )
    cd_dk, cd_mid, cd_hi = rc("cedar", 1), rc("cedar", 3), rc("cedar", 5)
    br_out, br_dk, br_mid, br_hi = rc("brick", 1), rc("brick", 3), rc("brick", 4), rc("brick", 5)
    cr_hi = rc("cream", 5)
    st_dk, st_mid = rc("stone", 1), rc("stone", 4)

    # Lush radiating palm frond crown centered at (7..8, 7..9)
    _fill(im, 5, 5, 11, 11, fl_out)
    _fill(im, 6, 6, 10, 10, fl_mid)
    # Top-left & top-right rising fronds
    for x, y, c in [
        (5, 4, fl_hi), (4, 3, fl_top), (3, 2, fl_top), (2, 2, fl_hi), (1, 3, fl_mid), (1, 4, fl_dk),
        (6, 3, fl_top), (7, 2, fl_top), (8, 1, fl_top), (9, 2, fl_hi), (10, 3, fl_mid),
        (10, 4, fl_hi), (11, 3, fl_hi), (12, 2, fl_mid), (13, 2, fl_mid), (14, 3, fl_dk), (14, 4, fl_out),
    ]:
        _set(im, x, y, c)
        _set(im, x, y + 1, fl_dk if c != fl_top else fl_hi)
    # Wide sweeping left & right arching fronds (y=6..12)
    _fill(im, 2, 6, 14, 9, fl_dk)
    _fill(im, 3, 6, 12, 8, fl_hi)
    _fill(im, 4, 5, 10, 7, fl_top)
    # Drooping frond tips
    for fx, fy, fc in [
        (1, 7, fl_mid), (1, 8, fl_dk), (2, 9, fl_dk), (3, 10, fl_out), (4, 10, fl_mid), (4, 11, fl_dk),
        (14, 7, fl_dk), (14, 8, fl_out), (13, 9, fl_out), (12, 10, fl_dk), (11, 10, fl_out), (11, 11, fl_out),
        (5, 11, fl_dk), (6, 12, fl_out), (9, 12, fl_out), (10, 11, fl_dk),
    ]:
        _set(im, fx, fy, fc)

    # Ringed palm trunk connecting crown to urn (x=6..10, y=10..23)
    _fill(im, 6, 10, 10, 23, cd_dk)
    _fill(im, 7, 10, 9, 23, cd_mid)
    for ty in range(11, 22, 2):
        _set(im, 7, ty, cd_hi)
        _set(im, 9, ty + 1, cd_dk)

    # Terracotta Spanish urn & stone pedestal (y=22..32)
    _fill(im, 3, 22, 13, 24, br_out)
    _fill(im, 4, 22, 12, 23, cr_hi)  # sunlit urn rim
    _fill(im, 4, 24, 12, 30, br_out)
    _fill(im, 5, 24, 11, 29, br_mid)
    _fill(im, 5, 24, 8, 28, br_hi)   # top-left sunlight
    _fill(im, 9, 25, 11, 29, br_dk)
    # Grounded stone base flush at y=30..32
    _fill(im, 3, 29, 13, 31, st_mid)
    _fill(im, 3, 31, 13, 32, st_dk)
    return im


def _make_m040_sign_marquee_2x1() -> Image.Image:
    """32x16 Retro Hollywood / Austin illuminated theater & live-music marquee canopy."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    ink = rc("ink", 1)
    rd_dk, rd_mid, rd_hi = rc("red", 1), rc("red", 3), rc("red", 4)
    yl_mid, yl_hi = rc("yellow", 3), rc("yellow", 5)
    or_hi = rc("orange", 4)
    cr_mid, cr_hi = rc("cream", 5), rc("cream", 6)
    st_dk, st_mid = rc("steel", 1), rc("steel", 3)

    # Stepped deco crimson crest top (y=0..3)
    _fill(im, 8, 0, 24, 1, ink)
    _fill(im, 9, 1, 23, 2, rd_hi)
    _fill(im, 13, 1, 19, 2, yl_hi)
    _fill(im, 1, 2, 31, 3, ink)

    # Main marquee casing (x=0..32, y=3..13)
    _fill(im, 0, 3, 32, 13, rd_dk)
    _fill(im, 1, 3, 31, 4, rd_hi)
    _fill(im, 1, 11, 31, 12, rd_mid)

    # Chasing golden bulbs along top (y=3) and bottom (y=11) & sides
    for bx in range(1, 31, 2):
        _set(im, bx, 3, yl_hi if (bx // 2) % 2 == 0 else or_hi)
        _set(im, bx, 11, yl_hi if (bx // 2) % 2 == 1 else or_hi)
    for by in (5, 7, 9):
        _set(im, 1, by, yl_hi)
        _set(im, 30, by, yl_hi)

    # Bright backlit cream letterboard (x=3..29, y=4..11)
    _fill(im, 3, 4, 29, 11, cr_hi)
    _fill(im, 3, 10, 29, 11, cr_mid)
    # Crisp 2-line show-bill typography dashes
    for tx0, tx1 in ((5, 11), (13, 21), (23, 27)):
        _fill(im, tx0, 5, tx1, 7, ink)
    for tx0, tx1 in ((7, 14), (16, 25)):
        _fill(im, tx0, 8, tx1, 10, rd_mid)

    # Angled canopy underside soffit with warm downlights (y=12..16)
    _fill(im, 1, 12, 31, 14, st_mid)
    _fill(im, 2, 14, 30, 15, st_dk)
    _fill(im, 3, 15, 29, 16, ink)
    for lx in (6, 12, 19, 25):
        _fill(im, lx, 13, lx + 2, 14, yl_mid)
        _set(im, lx, 13, yl_hi)
    return im


def _make_m040_crown_cupola_2x2() -> Image.Image:
    """32x32 Coastal lighthouse lantern / mission bell-tower / grand hotel verdigris cupola."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    ink = rc("ink", 1)
    tl_out, tl_dk, tl_mid, tl_hi, tl_top = (
        rc("teal", 0),
        rc("teal", 1),
        rc("teal", 2),
        rc("teal", 4),
        rc("teal", 5),
    )
    wh_lo, wh_mid, wh_hi = rc("white", 2), rc("white", 4), rc("white", 6)
    yl_mid, yl_hi = rc("yellow", 3), rc("yellow", 5)
    gl_dk, gl_hi = rc("glass", 2), rc("glass", 5)
    st_dk, st_mid, st_hi = rc("stone", 1), rc("stone", 4), rc("stone", 6)

    # Golden finial spire (x=15..17, y=0..5)
    _set(im, 16, 0, yl_hi)
    _fill(im, 15, 1, 18, 3, yl_mid)
    _set(im, 15, 1, yl_hi)
    _fill(im, 14, 3, 19, 5, tl_out)
    _fill(im, 15, 3, 18, 5, yl_hi)

    # Octagonal verdigris copper dome (y=4..13)
    dome_rows = [
        (4, 13, 19),
        (5, 11, 21),
        (6, 9, 23),
        (7, 8, 24),
        (8, 7, 25),
        (9, 6, 26),
        (10, 5, 27),
        (11, 5, 27),
        (12, 4, 28),
    ]
    for y, x0, x1 in dome_rows:
        _fill(im, x0, y, x1, y + 1, tl_out)
        if x1 - x0 > 2:
            mid = (x0 + x1) // 2
            _fill(im, x0 + 1, y, mid, y + 1, tl_hi)
            _fill(im, mid, y, x1 - 1, y + 1, tl_mid)
            if x0 + 2 < mid:
                _fill(im, x0 + 2, y, x0 + 4, y + 1, tl_top)
            if x1 - 3 > mid:
                _fill(im, x1 - 3, y, x1 - 1, y + 1, tl_dk)

    # Crisp white overhanging cupola cornice (y=12..15, x=3..29)
    _fill(im, 3, 12, 29, 13, wh_hi)
    _fill(im, 4, 13, 28, 14, wh_mid)
    _fill(im, 5, 14, 27, 15, ink)

    # White lantern colonnade & glowing beacon glass openings (y=15..26, x=6..26)
    _fill(im, 6, 15, 26, 26, ink)
    _fill(im, 7, 15, 25, 26, wh_mid)
    # Sunlit left pilasters
    for px in (7, 12, 19, 24):
        _fill(im, px, 15, px + 1, 26, wh_hi)
    # 3 arched glowing beacon openings (left 8..12, center 13..19, right 20..24)
    for ox0, ox1 in ((8, 12), (13, 19), (20, 24)):
        _fill(im, ox0, 16, ox1, 25, gl_dk)
        _fill(im, ox0, 17, ox1, 24, yl_mid)
        _fill(im, ox0 + 1, 18, ox1 - 1, 23, yl_hi)
        _set(im, ox0, 17, gl_hi)
        _fill(im, ox0, 20, ox1, 21, wh_lo)  # lantern muntin bar

    # Gallery walkway rail & solid grounded stone plinth base (y=25..32)
    _fill(im, 4, 25, 28, 26, wh_hi)
    _fill(im, 4, 26, 28, 28, wh_lo)
    for rx in range(5, 27, 3):
        _set(im, rx, 26, ink)
    _fill(im, 3, 28, 29, 30, st_hi)
    _fill(im, 3, 30, 29, 31, st_mid)
    _fill(im, 3, 31, 29, 32, st_dk)
    return im


def build_bespoke_parts() -> list[str]:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    parts: dict[str, Image.Image] = {
        "m040_sign_miami_neon_2x1": _make_m040_sign_miami_neon_2x1(),
        "m040_balc_nola_iron_2x1": _make_m040_balc_nola_iron_2x1(),
        "m040_win_sf_bay_2x1": _make_m040_win_sf_bay_2x1(),
        "m040_prop_palm_terrace_1x2": _make_m040_prop_palm_terrace_1x2(),
        "m040_sign_marquee_2x1": _make_m040_sign_marquee_2x1(),
        "m040_crown_cupola_2x2": _make_m040_crown_cupola_2x2(),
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
# 20 Distinct US West Coast, Miami, New Orleans & Southwest Buildings
# ---------------------------------------------------------------------------

def build_20_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = [
        # 1. San Francisco Bay-Window Victorian House (6x7)
        {
            "id": "m040_sf_victorian_house",
            "nameKo": "샌프란시스코 빅토리안 베이윈도우 주택",
            "nameEn": "San Francisco Bay-Window Victorian House",
            "category": "residential",
            "style": "us-victorian",
            "interior": "house",
            "width": 6,
            "height": 7,
            "tags": ["san-francisco", "victorian", "bay-window", "west-coast", "샌프란시스코", "빅토리안", "주택"],
            "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}],
            "stamps": [
                *sloped_roof("gl_roof_teal", 0, 0, 6, rows=3),
                st("us_prop_chimney", 4, 1),
                *wall_block("us_wall_suburb_blue", 0, 3, 7, 6),
                st("m040_win_sf_bay_2x1", 1, 3),
                st("us_win_sash_lit", 4, 3),
                st("us_win_sash", 1, 4),
                st("m040_win_sf_bay_2x1", 3, 4),
                st("us_win_sash_lit", 1, 5),
                st("us_win_sash_lit", 4, 5),
                st("us_door_stoop_2x1", 1, 6),
                st("m040_win_sf_bay_2x1", 3, 6),
            ],
        },

        # 2. SF Twin Painted-Lady Rowhouse (10x8)
        {
            "id": "m040_sf_painted_ladies",
            "nameKo": "샌프란시스코 페인티드 레이디스 연립주택",
            "nameEn": "SF Twin Painted-Lady Rowhouse",
            "category": "residential",
            "style": "us-victorian",
            "interior": "apartment",
            "width": 10,
            "height": 8,
            "tags": ["san-francisco", "painted-ladies", "rowhouse", "victorian", "샌프란시스코", "연립주택", "빅토리안"],
            "doorEvents": [
                {"x": 1, "y": 7, "w": 2, "h": 1},
                {"x": 6, "y": 7, "w": 2, "h": 1},
            ],
            "stamps": [
                # Left Painted Lady (x=0..4, y=0..7)
                *sloped_roof("gl_roof_teal", 0, 0, 5, rows=2),
                st("us_prop_chimney", 1, 1),
                *wall_block("us_wall_suburb_blue", 0, 2, 8, 5),
                # Right stepped Painted Lady (x=5..9, y=1..7)
                *sloped_roof("us_roof_red", 5, 1, 5, rows=2),
                st("us_prop_chimney", 8, 2),
                *wall_block("us_wall_clapboard", 5, 3, 8, 5),
                # Left house facade bays & windows
                st("m040_win_sf_bay_2x1", 1, 2),
                st("us_win_sash_lit", 3, 2),
                st("us_win_sash_lit", 1, 4),
                st("m040_win_sf_bay_2x1", 2, 4),
                st("m040_win_sf_bay_2x1", 2, 5),
                st("us_door_stoop_2x1", 1, 7),
                st("us_win_sash_lit", 3, 7),
                # Right house facade bays & windows
                st("m040_win_sf_bay_2x1", 6, 3),
                st("us_win_sash", 8, 3),
                st("us_win_sash_lit", 6, 5),
                st("m040_win_sf_bay_2x1", 7, 5),
                st("us_door_stoop_2x1", 6, 7),
                st("us_win_sash_lit", 8, 7),
            ],
        },

        # 3. Miami Beach Pastel Art Deco Hotel (10x9)
        {
            "id": "m040_miami_artdeco_hotel",
            "nameKo": "마이애미 비치 파스텔 아르데코 호텔",
            "nameEn": "Miami Beach Pastel Art Deco Hotel",
            "category": "commercial",
            "style": "us-miami-deco",
            "interior": "hotel",
            "width": 10,
            "height": 9,
            "tags": ["miami", "art-deco", "hotel", "beach", "pastel", "마이애미", "아르데코", "호텔"],
            "doorEvents": [{"x": 4, "y": 8, "w": 2, "h": 1}],
            "stamps": [
                # Central Art Deco ziggurat tower (x=2..7, y=0..8)
                flat_deck("gl_deck_sand", 2, 0, 6, 2),
                st("us_prop_penthouse_2x2", 4, 0),
                *wall_block("gl_wall_civic_white", 2, 2, 9, 6),
                # Flanking lower deco wings (x=0..1, x=8..9, y=2..8)
                flat_deck("gl_deck_sand", 0, 2, 2, 2),
                *wall_block("us_wall_artdeco", 0, 4, 9, 2),
                flat_deck("gl_deck_sand", 8, 2, 2, 2),
                *wall_block("us_wall_artdeco", 8, 4, 9, 2),
                # Iconic neon crest & streamlined eyebrow ribbon windows
                st("m040_sign_miami_neon_2x1", 4, 2),
                st("us_win_ribbon", 2, 3),
                st("us_win_ribbon", 3, 3),
                st("us_win_ribbon", 6, 3),
                st("us_win_ribbon", 7, 3),
                st("us_win_arched", 1, 4),
                st("us_win_ribbon", 3, 4),
                st("us_win_ribbon", 4, 4),
                st("us_win_ribbon", 5, 4),
                st("us_win_ribbon", 6, 4),
                st("us_win_arched", 8, 4),
                st("us_win_sash_lit", 1, 6),
                st("us_win_ribbon", 3, 6),
                st("us_win_ribbon", 4, 6),
                st("us_win_ribbon", 5, 6),
                st("us_win_ribbon", 6, 6),
                st("us_win_sash_lit", 8, 6),
                st("gl_awning_teal_2x1", 2, 7),
                st("m040_sign_miami_neon_2x1", 4, 7),
                st("gl_awning_teal_2x1", 6, 7),
                st("m040_prop_palm_terrace_1x2", 0, 7),
                st("m040_prop_palm_terrace_1x2", 9, 7),
                st("us_win_shop_2x1", 2, 8),
                st("us_door_lobby_2x1", 4, 8),
                st("us_win_shop_2x1", 6, 8),
            ],
        },

        # 4. Miami Ocean Drive Neon Cafe (8x6)
        {
            "id": "m040_miami_neon_cafe",
            "nameKo": "마이애미 오션드라이브 네온 카페",
            "nameEn": "Miami Ocean Drive Neon Cafe",
            "category": "commercial",
            "style": "us-miami-deco",
            "interior": "cafe",
            "width": 8,
            "height": 6,
            "tags": ["miami", "ocean-drive", "neon", "cafe", "art-deco", "마이애미", "네온", "카페"],
            "doorEvents": [{"x": 3, "y": 5, "w": 2, "h": 1}],
            "stamps": [
                flat_deck("gl_deck_sand", 0, 0, 8, 2),
                st("us_prop_hvac", 1, 0),
                st("gl_prop_solar_2x1", 5, 0),
                *wall_block("us_wall_artdeco", 0, 2, 6, 8),
                st("us_win_ribbon", 1, 2),
                st("m040_sign_miami_neon_2x1", 3, 2),
                st("us_win_ribbon", 6, 2),
                st("us_win_sash_lit", 1, 3),
                st("us_win_ribbon", 3, 3),
                st("us_win_ribbon", 4, 3),
                st("us_win_sash_lit", 6, 3),
                st("gl_awning_teal_2x1", 1, 4),
                st("gl_awning_teal_2x1", 5, 4),
                st("m040_prop_palm_terrace_1x2", 0, 4),
                st("m040_prop_palm_terrace_1x2", 7, 4),
                st("us_win_shop_2x1", 1, 5),
                st("us_door_diner_2x1", 3, 5),
                st("us_win_shop_2x1", 5, 5),
            ],
        },

        # 5. New Orleans French Quarter Wrought-Iron Balcony House (8x8)
        {
            "id": "m040_nola_french_quarter",
            "nameKo": "뉴올리언스 프렌치쿼터 철제발코니 주택",
            "nameEn": "New Orleans French Quarter Balcony House",
            "category": "residential",
            "style": "us-new-orleans",
            "interior": "apartment",
            "width": 8,
            "height": 8,
            "tags": ["new-orleans", "french-quarter", "balcony", "wrought-iron", "뉴올리언스", "프렌치쿼터", "발코니"],
            "doorEvents": [{"x": 3, "y": 7, "w": 2, "h": 1}],
            "stamps": [
                *sloped_roof("us_roof_red", 0, 0, 8, rows=2),
                st("us_prop_chimney", 1, 1),
                st("us_prop_chimney", 6, 1),
                *wall_block("us_wall_brownstone", 0, 2, 8, 8),
                # 3F arched French windows + full-width iron lacework gallery
                st("us_win_arched", 1, 3),
                st("us_win_arched", 3, 3),
                st("us_win_arched", 4, 3),
                st("us_win_arched", 6, 3),
                st("m040_balc_nola_iron_2x1", 0, 4),
                st("m040_balc_nola_iron_2x1", 2, 4),
                st("m040_balc_nola_iron_2x1", 4, 4),
                st("m040_balc_nola_iron_2x1", 6, 4),
                # 2F warm lit French windows + lower gallery
                st("us_win_sash_lit", 1, 5),
                st("us_win_arched", 3, 5),
                st("us_win_arched", 4, 5),
                st("us_win_sash_lit", 6, 5),
                st("m040_balc_nola_iron_2x1", 0, 6),
                st("m040_balc_nola_iron_2x1", 2, 6),
                st("m040_balc_nola_iron_2x1", 4, 6),
                st("m040_balc_nola_iron_2x1", 6, 6),
                # Ground floor brick storefront & central stoop
                st("us_win_shop_2x1", 1, 7),
                st("us_door_stoop_2x1", 3, 7),
                st("us_win_shop_2x1", 5, 7),
            ],
        },

        # 6. New Orleans Corner Jazz Hall (9x8)
        {
            "id": "m040_nola_jazz_hall",
            "nameKo": "뉴올리언스 코너 재즈홀",
            "nameEn": "New Orleans Corner Jazz Hall",
            "category": "commercial",
            "style": "us-new-orleans",
            "interior": "tavern",
            "width": 9,
            "height": 8,
            "tags": ["new-orleans", "jazz", "music", "club", "bourbon-street", "뉴올리언스", "재즈홀", "공연장"],
            "doorEvents": [{"x": 2, "y": 7, "w": 2, "h": 1}],
            "stamps": [
                # Main jazz club hall (x=0..6, y=0..7)
                flat_deck("us_deck_tar", 0, 0, 7, 2),
                st("us_prop_hvac", 1, 0),
                st("us_prop_skylight_2x1", 4, 0),
                *wall_block("us_wall_brownstone", 0, 2, 8, 7),
                # Stepped corner lounge annex (x=7..8, y=2..7)
                flat_deck("us_deck_tar", 7, 2, 2, 2),
                *wall_block("us_wall_artdeco", 7, 4, 8, 2),
                # Upper arched club windows + iron balcony + corner vertical neon
                st("us_win_arched", 1, 3),
                st("us_win_arched", 3, 3),
                st("us_win_arched", 5, 3),
                st("m040_balc_nola_iron_2x1", 1, 4),
                st("m040_balc_nola_iron_2x1", 4, 4),
                st("us_sign_motel_1x2", 7, 4),
                st("us_win_sash_lit", 1, 5),
                st("us_win_sash_lit", 3, 5),
                st("us_win_sash_lit", 5, 5),
                st("m040_sign_marquee_2x1", 2, 6),
                st("us_awning_red_2x1", 4, 6),
                st("us_door_lobby_2x1", 2, 7),
                st("us_win_shop_2x1", 4, 7),
                st("us_win_sash_lit", 7, 7),
            ],
        },

        # 7. Seattle Cedar-and-Glass Coffee Roaster (8x7)
        {
            "id": "m040_seattle_coffee_roaster",
            "nameKo": "시애틀 시더·글라스 커피 로스터리",
            "nameEn": "Seattle Cedar-and-Glass Coffee Roaster",
            "category": "commercial",
            "style": "us-pacific-nw",
            "interior": "cafe",
            "width": 8,
            "height": 7,
            "tags": ["seattle", "coffee", "roaster", "pacific-northwest", "cafe", "시애틀", "커피", "로스터리"],
            "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}],
            "stamps": [
                # Main pitched corrugated steel roaster hall (x=0..5, y=0..6)
                *sloped_roof("gl_roof_steel", 0, 0, 6, rows=2),
                st("us_prop_chimney", 1, 1),
                *wall_block("us_wall_glass", 0, 2, 5, 6, bottom_gf=False),
                *wall_block("us_wall_brownstone", 0, 5, 7, 6),
                # Side tasting-room glass annex (x=6..7, y=1..6)
                flat_deck("us_deck_metal", 6, 1, 2, 2),
                st("us_prop_hvac", 6, 1),
                *wall_block("us_wall_glass", 6, 3, 7, 2),
                # Large industrial cafe glazing & espresso-green awnings
                st("us_win_ribbon", 1, 2),
                st("us_win_ribbon", 2, 2),
                st("us_win_ribbon", 3, 2),
                st("us_win_ribbon", 4, 2),
                st("gl_win_factory_2x1", 1, 3),
                st("gl_win_factory_2x1", 3, 3),
                st("us_win_ribbon", 6, 4),
                st("us_awning_green_2x1", 1, 5),
                st("us_awning_green_2x1", 3, 5),
                st("us_door_lobby_2x1", 1, 6),
                st("us_win_shop_2x1", 3, 6),
                st("us_win_sash_lit", 6, 6),
            ],
        },

        # 8. Portland Craft Food-Hall Building (11x7)
        {
            "id": "m040_portland_food_hall",
            "nameKo": "포틀랜드 크래프트 푸드홀",
            "nameEn": "Portland Craft Food-Hall Building",
            "category": "commercial",
            "style": "us-pacific-nw",
            "interior": "market",
            "width": 11,
            "height": 7,
            "tags": ["portland", "food-hall", "craft", "market", "warehouse", "포틀랜드", "푸드홀", "마켓"],
            "doorEvents": [
                {"x": 2, "y": 6, "w": 2, "h": 1},
                {"x": 7, "y": 6, "w": 2, "h": 1},
            ],
            "stamps": [
                # Wide converted warehouse roof deck (y=1..2) + central raised clerestory monitor (y=0..1)
                flat_deck("us_deck_tar", 0, 1, 11, 2),
                *sloped_roof("gl_roof_steel", 3, 0, 5, rows=2),
                st("us_prop_skylight_2x1", 1, 1),
                st("us_prop_skylight_2x1", 8, 1),
                *wall_block("us_wall_brownstone", 0, 3, 7, 11),
                # Industrial loft windows across 2F
                st("gl_win_factory_2x1", 1, 3),
                st("gl_win_factory_2x1", 4, 3),
                st("gl_win_factory_2x1", 8, 3),
                st("m040_sign_marquee_2x1", 4, 4),
                # Colorful local vendor stall awnings aligned over doors & center stall
                st("us_awning_green_2x1", 2, 5),
                st("us_awning_red_2x1", 4, 5),
                st("us_awning_blue_2x1", 7, 5),
                # Dual entrances & wide market stall windows
                st("us_win_sash_lit", 1, 6),
                st("us_door_warehouse_2x1", 2, 6),
                st("us_win_shop_2x1", 4, 6),
                st("us_door_diner_2x1", 7, 6),
                st("us_win_sash_lit", 9, 6),
            ],
        },

        # 9. California Spanish-Mission Stucco Villa (9x7)
        {
            "id": "m040_ca_mission_villa",
            "nameKo": "캘리포니아 스패니시 미션 스터코 빌라",
            "nameEn": "California Spanish-Mission Stucco Villa",
            "category": "residential",
            "style": "us-spanish-mission",
            "interior": "house",
            "width": 9,
            "height": 7,
            "tags": ["california", "spanish-mission", "stucco", "villa", "terracotta", "캘리포니아", "스패니시", "빌라"],
            "doorEvents": [{"x": 2, "y": 6, "w": 2, "h": 1}],
            "stamps": [
                # Main terracotta hacienda wing (x=0..6, y=1..6)
                *sloped_roof("gl_roof_terra", 0, 1, 7, rows=2),
                *wall_block("gl_wall_sandstone", 0, 3, 7, 7),
                # Attached Spanish bell-tower turret (x=7..8, y=0..6) — cupola centered cleanly on w=2 deck
                flat_deck("gl_deck_sand", 7, 0, 2, 2),
                st("m040_crown_cupola_2x2", 7, 0),
                *wall_block("gl_wall_sandstone", 7, 2, 7, 2),
                # Arched mission windows, wrought-iron balcony & palms
                st("gl_win_arched", 1, 3),
                st("gl_win_arched", 3, 3),
                st("gl_win_arched", 5, 3),
                st("gl_win_arched", 7, 3),
                st("m040_balc_nola_iron_2x1", 2, 4),
                st("gl_win_arched", 7, 5),
                st("m040_prop_palm_terrace_1x2", 0, 5),
                st("m040_prop_palm_terrace_1x2", 8, 5),
                st("gl_door_souq_2x1", 2, 6),
                st("us_win_bay_2x1", 4, 6),
            ],
        },

        # 10. Los Angeles Palm-Trim Courtyard Apartment (10x8)
        {
            "id": "m040_la_courtyard_apt",
            "nameKo": "로스앤젤레스 야자수 중정 아파트",
            "nameEn": "Los Angeles Palm-Trim Courtyard Apartment",
            "category": "residential",
            "style": "us-la-courtyard",
            "interior": "apartment",
            "width": 10,
            "height": 8,
            "tags": ["los-angeles", "courtyard", "apartment", "palm", "california", "로스앤젤레스", "중정", "아파트"],
            "doorEvents": [{"x": 4, "y": 7, "w": 2, "h": 1}],
            "stamps": [
                # Twin terracotta wings (x=0..3, x=6..9) flanking recessed courtyard bridge (x=4..5)
                *sloped_roof("gl_roof_terra", 0, 0, 4, rows=2),
                *wall_block("gl_wall_sandstone", 0, 2, 8, 4),
                *sloped_roof("gl_roof_terra", 6, 0, 4, rows=2),
                *wall_block("gl_wall_sandstone", 6, 2, 8, 4),
                flat_deck("gl_deck_sand", 4, 1, 2, 2),
                *wall_block("us_wall_artdeco", 4, 3, 8, 2),
                # Arched Spanish windows, Juliet balconies & courtyard palms
                st("us_win_arched", 1, 2),
                st("us_win_arched", 2, 2),
                st("us_win_arched", 7, 2),
                st("us_win_arched", 8, 2),
                st("us_win_sash_lit", 1, 4),
                st("us_win_sash_lit", 2, 4),
                st("gl_win_arched", 4, 4),
                st("gl_win_arched", 5, 4),
                st("us_win_sash_lit", 7, 4),
                st("us_win_sash_lit", 8, 4),
                st("m040_balc_nola_iron_2x1", 1, 5),
                st("m040_balc_nola_iron_2x1", 7, 5),
                st("gl_awning_teal_2x1", 4, 6),
                st("m040_prop_palm_terrace_1x2", 0, 6),
                st("m040_prop_palm_terrace_1x2", 9, 6),
                st("us_win_bay_2x1", 1, 7),
                st("us_door_lobby_2x1", 4, 7),
                st("us_win_bay_2x1", 7, 7),
            ],
        },

        # 11. Santa Fe Adobe-Modern Gallery (9x6)
        {
            "id": "m040_santafe_adobe_gallery",
            "nameKo": "산타페 어도비 모던 갤러리",
            "nameEn": "Santa Fe Adobe-Modern Gallery",
            "category": "cultural",
            "style": "us-southwest-adobe",
            "interior": "gallery",
            "width": 9,
            "height": 6,
            "tags": ["santa-fe", "adobe", "southwest", "gallery", "new-mexico", "산타페", "어도비", "갤러리"],
            "doorEvents": [{"x": 3, "y": 5, "w": 2, "h": 1}],
            "stamps": [
                # Stepped Pueblo Revival adobe masses: flanking terrace wings + raised central pueblo block
                flat_deck("gl_deck_sand", 0, 1, 3, 2),
                *wall_block("gl_wall_sandstone", 0, 3, 6, 3),
                flat_deck("gl_deck_sand", 6, 1, 3, 2),
                *wall_block("gl_wall_sandstone", 6, 3, 6, 3),
                flat_deck("gl_deck_sand", 2, 0, 5, 2),
                st("gl_prop_solar_2x1", 3, 0),
                *wall_block("gl_wall_sandstone", 2, 2, 6, 5),
                # Southwest carved lattice & turquoise accents
                st("gl_win_mashrabiya", 3, 2),
                st("gl_win_mashrabiya", 5, 2),
                st("us_win_sash_lit", 1, 3),
                st("us_win_sash_lit", 7, 3),
                st("gl_awning_teal_2x1", 3, 4),
                st("gl_win_shop_2x1", 1, 5),
                st("gl_door_souq_2x1", 3, 5),
                st("gl_win_shop_2x1", 6, 5),
            ],
        },

        # 12. Texas Stone-and-Porch Ranch House (10x6)
        {
            "id": "m040_texas_ranch_house",
            "nameKo": "텍사스 스톤 포치 랜치 하우스",
            "nameEn": "Texas Stone-and-Porch Ranch House",
            "category": "residential",
            "style": "us-texas-ranch",
            "interior": "house",
            "width": 10,
            "height": 6,
            "tags": ["texas", "ranch", "stone", "porch", "southwest", "텍사스", "랜치하우스", "석조주택"],
            "doorEvents": [{"x": 4, "y": 5, "w": 2, "h": 1}],
            "stamps": [
                *sloped_roof("us_roof_shingle", 0, 0, 10, rows=3),
                st("us_prop_chimney", 2, 1),
                st("us_prop_chimney", 7, 1),
                *wall_block("gl_wall_sandstone", 0, 3, 6, 10),
                st("us_win_sash_lit", 1, 3),
                st("us_win_sash", 3, 3),
                st("us_win_sash", 6, 3),
                st("us_win_sash_lit", 8, 3),
                # Wide shaded Texas porch awnings
                st("us_awning_red_2x1", 1, 4),
                st("us_awning_red_2x1", 4, 4),
                st("us_awning_red_2x1", 7, 4),
                st("us_win_bay_2x1", 1, 5),
                st("us_door_stoop_2x1", 4, 5),
                st("us_win_bay_2x1", 7, 5),
            ],
        },

        # 13. Austin Live-Music Honky-Tonk Hall (10x7)
        {
            "id": "m040_austin_honkytonk",
            "nameKo": "오스틴 라이브뮤직 홍키통크 홀",
            "nameEn": "Austin Live-Music Honky-Tonk Hall",
            "category": "commercial",
            "style": "us-texas-music",
            "interior": "tavern",
            "width": 10,
            "height": 7,
            "tags": ["austin", "texas", "live-music", "honky-tonk", "neon", "오스틴", "라이브뮤직", "공연장"],
            "doorEvents": [{"x": 4, "y": 6, "w": 2, "h": 1}],
            "stamps": [
                # Barn-red hall roof with centered Western false-front parapet wall
                *sloped_roof("us_roof_red", 0, 1, 10, rows=2),
                flat_deck("us_deck_tar", 2, 0, 6, 2),
                st("us_prop_hvac", 3, 0),
                *wall_block("us_wall_brownstone", 2, 2, 3, 6, bottom_gf=False),
                *wall_block("us_wall_brownstone", 0, 3, 5, 10, bottom_gf=False),
                *wall_block("us_wall_clapboard", 0, 5, 7, 10),
                # Neon honky-tonk marquee + twin vertical motel/club blades
                st("m040_sign_marquee_2x1", 4, 2),
                st("us_sign_motel_1x2", 0, 3),
                st("us_win_sash_lit", 2, 3),
                st("us_win_sash_lit", 4, 3),
                st("us_win_sash_lit", 5, 3),
                st("us_win_sash_lit", 7, 3),
                st("us_sign_motel_1x2", 9, 3),
                st("us_sign_diner_2x1", 4, 4),
                st("us_awning_red_2x1", 1, 5),
                st("us_awning_red_2x1", 7, 5),
                st("us_win_shop_2x1", 1, 6),
                st("us_door_diner_2x1", 4, 6),
                st("us_win_shop_2x1", 7, 6),
            ],
        },

        # 14. Coastal Surf & Board Rental Shop (7x5)
        {
            "id": "m040_coastal_surf_shop",
            "nameKo": "해변 서핑·보드 대여샵",
            "nameEn": "Coastal Surf & Board Rental Shop",
            "category": "commercial",
            "style": "us-coastal",
            "interior": "shop",
            "width": 7,
            "height": 5,
            "tags": ["surf", "beach", "coastal", "california", "shop", "서핑샵", "해변", "상점"],
            "doorEvents": [{"x": 2, "y": 4, "w": 1, "h": 1}],
            "stamps": [
                *sloped_roof("us_roof_slate", 0, 0, 7, rows=2),
                st("gl_prop_solar_2x1", 2, 1),
                *wall_block("us_wall_suburb_blue", 0, 2, 5, 7),
                st("m040_sign_miami_neon_2x1", 2, 2),
                st("gl_awning_teal_2x1", 1, 3),
                st("us_awning_blue_2x1", 4, 3),
                st("m040_prop_palm_terrace_1x2", 0, 3),
                st("m040_prop_palm_terrace_1x2", 6, 3),
                st("us_door_porch_1x1", 2, 4),
                st("us_win_shop_2x1", 3, 4),
            ],
        },

        # 15. Cape Cod Lighthouse-Keeper Cottage (8x8)
        {
            "id": "m040_capecod_lighthouse_cottage",
            "nameKo": "케이프코드 등대지기 코티지",
            "nameEn": "Cape Cod Lighthouse-Keeper Cottage",
            "category": "residential",
            "style": "us-coastal-newengland",
            "interior": "house",
            "width": 8,
            "height": 8,
            "tags": ["cape-cod", "lighthouse", "cottage", "coastal", "new-england", "케이프코드", "등대", "코티지"],
            "doorEvents": [
                {"x": 3, "y": 7, "w": 1, "h": 1},
                {"x": 6, "y": 7, "w": 1, "h": 1},
            ],
            "stamps": [
                # Attached white coastal lighthouse beacon tower (x=6..7, y=0..7) — cupola dead-centered!
                flat_deck("gl_deck_conc", 6, 0, 2, 2),
                st("m040_crown_cupola_2x2", 6, 0),
                *wall_block("gl_wall_civic_white", 6, 2, 8, 2),
                # Connected Cape Cod blue-shingle keeper's cottage (x=0..5, y=3..7)
                *sloped_roof("us_roof_slate", 0, 3, 6, rows=2),
                st("us_prop_chimney", 1, 4),
                *wall_block("us_wall_suburb_blue", 0, 5, 8, 6),
                # Tower arched windows & cottage sashes
                st("us_win_arched", 6, 3),
                st("us_win_arched", 6, 5),
                st("us_win_sash_lit", 1, 5),
                st("us_win_sash_lit", 4, 5),
                st("us_win_bay_2x1", 1, 7),
                st("us_door_porch_1x1", 3, 7),
                st("us_win_sash_lit", 4, 7),
                st("gl_door_apt_1x1", 6, 7),
            ],
        },

        # 16. Fisherman's Wharf Seafood House (10x7)
        {
            "id": "m040_wharf_seafood_house",
            "nameKo": "피셔맨스 워프 해산물 식당",
            "nameEn": "Fisherman's Wharf Seafood House",
            "category": "commercial",
            "style": "us-waterfront",
            "interior": "restaurant",
            "width": 10,
            "height": 7,
            "tags": ["wharf", "seafood", "san-francisco", "restaurant", "waterfront", "피셔맨스워프", "해산물", "식당"],
            "doorEvents": [{"x": 4, "y": 6, "w": 2, "h": 1}],
            "stamps": [
                # Waterfront barn-red gable hall + dead-centered maritime cupola lantern deck
                *sloped_roof("us_roof_red", 0, 1, 10, rows=2),
                flat_deck("us_deck_metal", 3, 0, 4, 2),
                st("m040_crown_cupola_2x2", 4, 0),
                *wall_block("us_wall_clapboard", 0, 3, 7, 10),
                st("us_win_bay_2x1", 1, 3),
                st("us_win_bay_2x1", 7, 3),
                st("us_sign_diner_2x1", 4, 4),
                st("us_awning_blue_2x1", 1, 5),
                st("us_awning_blue_2x1", 7, 5),
                st("us_win_shop_2x1", 1, 6),
                st("us_door_diner_2x1", 4, 6),
                st("us_win_shop_2x1", 7, 6),
            ],
        },

        # 17. Hollywood Retro Neon Theater (10x9)
        {
            "id": "m040_hollywood_neon_theater",
            "nameKo": "할리우드 레트로 네온 극장",
            "nameEn": "Hollywood Retro Neon Theater",
            "category": "cultural",
            "style": "us-hollywood-deco",
            "interior": "cinema",
            "width": 10,
            "height": 9,
            "tags": ["hollywood", "theater", "cinema", "retro", "neon", "art-deco", "할리우드", "극장", "네온"],
            "doorEvents": [{"x": 4, "y": 8, "w": 2, "h": 1}],
            "stamps": [
                # Central Art Deco fly-tower (x=2..7, y=0..8)
                flat_deck("us_deck_conc", 2, 0, 6, 2),
                st("us_prop_antenna", 2, 0),
                st("us_prop_penthouse_2x2", 4, 0),
                *wall_block("us_wall_artdeco", 2, 2, 9, 6),
                # Flanking symmetrical poster wings (x=0..1, x=8..9, y=2..8)
                flat_deck("us_deck_conc", 0, 2, 2, 2),
                *wall_block("gl_wall_civic_white", 0, 4, 9, 2),
                flat_deck("us_deck_conc", 8, 2, 2, 2),
                *wall_block("gl_wall_civic_white", 8, 4, 9, 2),
                # Neon theater sign, vertical deco blades & grand 4-tile illuminated marquee
                st("m040_sign_miami_neon_2x1", 4, 3),
                st("us_sign_motel_1x2", 2, 4),
                st("us_sign_motel_1x2", 7, 4),
                st("us_win_arched", 4, 5),
                st("us_win_arched", 5, 5),
                st("m040_sign_marquee_2x1", 3, 7),
                st("m040_sign_marquee_2x1", 5, 7),
                st("m040_prop_palm_terrace_1x2", 0, 7),
                st("m040_prop_palm_terrace_1x2", 9, 7),
                st("us_win_shop_2x1", 2, 8),
                st("gl_door_civic_2x1", 4, 8),
                st("us_win_shop_2x1", 6, 8),
            ],
        },

        # 18. Silicon Valley Glass-Timber Tech Office (11x8)
        {
            "id": "m040_silicon_valley_office",
            "nameKo": "실리콘밸리 글라스·팀버 테크 오피스",
            "nameEn": "Silicon Valley Glass-Timber Tech Office",
            "category": "commercial",
            "style": "us-silicon-valley",
            "interior": "office",
            "width": 11,
            "height": 8,
            "tags": ["silicon-valley", "tech", "office", "campus", "solar", "glass", "실리콘밸리", "테크오피스", "사옥"],
            "doorEvents": [{"x": 4, "y": 7, "w": 2, "h": 1}],
            "stamps": [
                # Solar-paneled cantilevered steel campus roof
                flat_deck("gl_deck_steel", 0, 0, 11, 2),
                st("gl_prop_solar_2x1", 1, 0),
                st("gl_prop_solar_2x1", 4, 0),
                st("gl_prop_solar_2x1", 7, 0),
                st("gl_prop_skylight_2x1", 4, 1),
                st("gl_prop_hvac", 9, 1),
                # Sleek glass upper campus floors over warm stone/timber atrium base
                *wall_block("gl_wall_glass_dubai", 0, 2, 6, 11, bottom_gf=False),
                *wall_block("gl_wall_sandstone", 0, 6, 8, 11),
                # Continuous horizontal ribbon glazing
                *[st("gl_win_ribbon", x, 2) for x in range(1, 10)],
                *[st("gl_win_ribbon", x, 4) for x in range(1, 10)],
                st("gl_sign_civic_2x1", 4, 5),
                st("gl_awning_teal_2x1", 4, 6),
                st("m040_prop_palm_terrace_1x2", 0, 6),
                st("m040_prop_palm_terrace_1x2", 10, 6),
                st("gl_win_shop_2x1", 1, 7),
                st("gl_door_terminal_2x1", 4, 7),
                st("gl_win_shop_2x1", 7, 7),
            ],
        },

        # 19. Pacific Beachside Hotel (10x10)
        {
            "id": "m040_pacific_beach_hotel",
            "nameKo": "태평양 비치사이드 리조트 호텔",
            "nameEn": "Pacific Beachside Resort Hotel",
            "category": "commercial",
            "style": "us-pacific-resort",
            "interior": "hotel",
            "width": 10,
            "height": 10,
            "tags": ["pacific", "beach", "resort", "hotel", "california", "oceanfront", "태평양", "비치호텔", "리조트"],
            "doorEvents": [{"x": 4, "y": 9, "w": 2, "h": 1}],
            "stamps": [
                # Stepped oceanfront resort tower (x=2..7, y=0..9) + terrace wings (x=0..1, x=8..9, y=2..9)
                flat_deck("gl_deck_sand", 2, 0, 6, 2),
                st("gl_prop_penthouse_2x2", 4, 0),
                st("gl_prop_hvac", 2, 0),
                *wall_block("gl_wall_civic_white", 2, 2, 8, 6, bottom_gf=False),
                flat_deck("gl_deck_sand", 0, 2, 2, 2),
                *wall_block("gl_wall_civic_white", 0, 4, 8, 2, bottom_gf=False),
                flat_deck("gl_deck_sand", 8, 2, 2, 2),
                *wall_block("gl_wall_civic_white", 8, 4, 8, 2, bottom_gf=False),
                # Full-width Art Deco sunlit lobby base (y=8..9)
                *wall_block("us_wall_artdeco", 0, 8, 10, 10),
                # Neon resort crest, ocean-view balconies & palm-lined entrance (100% symmetrical!)
                st("m040_sign_miami_neon_2x1", 4, 2),
                st("us_win_ribbon", 2, 3),
                st("us_win_ribbon", 3, 3),
                st("us_win_ribbon", 6, 3),
                st("us_win_ribbon", 7, 3),
                st("m040_balc_nola_iron_2x1", 2, 4),
                st("m040_balc_nola_iron_2x1", 6, 4),
                st("us_win_sash_lit", 1, 5),
                st("us_win_ribbon", 3, 5),
                st("us_win_ribbon", 4, 5),
                st("us_win_ribbon", 5, 5),
                st("us_win_ribbon", 6, 5),
                st("us_win_sash_lit", 8, 5),
                st("m040_balc_nola_iron_2x1", 2, 6),
                st("m040_balc_nola_iron_2x1", 6, 6),
                st("gl_awning_blue_2x1", 4, 8),
                st("m040_prop_palm_terrace_1x2", 0, 8),
                st("m040_prop_palm_terrace_1x2", 9, 8),
                st("us_win_shop_2x1", 2, 9),
                st("us_door_lobby_2x1", 4, 9),
                st("us_win_shop_2x1", 6, 9),
            ],
        },

        # 20. Grand Western Landmark Hotel (13x11)
        {
            "id": "m040_grand_western_hotel",
            "nameKo": "그랜드 웨스턴 랜드마크 호텔",
            "nameEn": "Grand Western Landmark Hotel",
            "category": "commercial",
            "style": "us-western-landmark",
            "interior": "hotel",
            "width": 13,
            "height": 11,
            "tags": ["landmark", "grand-hotel", "western", "california", "resort", "historic", "랜드마크", "그랜드호텔"],
            "doorEvents": [
                {"x": 4, "y": 10, "w": 2, "h": 1},
                {"x": 7, "y": 10, "w": 2, "h": 1},
            ],
            "stamps": [
                # Central monumental pavilion (x=3..9, y=0..10) crowned by twin symmetrical verdigris cupolas
                flat_deck("gl_deck_sand", 3, 0, 7, 2),
                st("m040_crown_cupola_2x2", 4, 0),
                st("m040_crown_cupola_2x2", 7, 0),
                *wall_block("us_wall_artdeco", 3, 2, 8, 7, bottom_gf=False),
                # Twin symmetrical terracotta sloped-roof wings (x=0..2 and x=10..12, y=2..10)
                *sloped_roof("gl_roof_terra", 0, 2, 3, rows=2),
                *wall_block("us_wall_artdeco", 0, 4, 8, 3, bottom_gf=False),
                *sloped_roof("gl_roof_terra", 10, 2, 3, rows=2),
                *wall_block("us_wall_artdeco", 10, 4, 8, 3, bottom_gf=False),
                # Rusticated sandstone grand colonnade base across full 13-tile width (y=8..10)
                *wall_block("gl_wall_sandstone", 0, 8, 11, 13),
                # Upper pavilion grand bays & arched suite windows
                st("us_win_arched", 4, 2),
                st("us_win_arched", 6, 2),
                st("us_win_arched", 8, 2),
                st("m040_win_sf_bay_2x1", 4, 4),
                st("m040_win_sf_bay_2x1", 7, 4),
                st("us_win_arched", 1, 4),
                st("us_win_arched", 11, 4),
                st("us_win_sash_lit", 1, 6),
                st("m040_balc_nola_iron_2x1", 4, 6),
                st("m040_balc_nola_iron_2x1", 7, 6),
                st("us_win_sash_lit", 11, 6),
                # Mezzanine arched ballroom gallery (y=8)
                st("us_win_arched", 1, 8),
                st("us_win_arched", 3, 8),
                st("us_win_arched", 5, 8),
                st("us_win_arched", 7, 8),
                st("us_win_arched", 9, 8),
                st("us_win_arched", 11, 8),
                # Grand porte-cochere marquee, awnings & palm promenade (y=9..10)
                st("us_awning_red_2x1", 1, 9),
                st("m040_sign_marquee_2x1", 4, 9),
                st("m040_sign_marquee_2x1", 7, 9),
                st("us_awning_red_2x1", 10, 9),
                st("m040_prop_palm_terrace_1x2", 0, 9),
                st("m040_prop_palm_terrace_1x2", 12, 9),
                st("us_win_shop_2x1", 1, 10),
                st("gl_door_civic_2x1", 4, 10),
                st("us_win_arched", 6, 10),
                st("gl_door_civic_2x1", 7, 10),
                st("us_win_shop_2x1", 10, 10),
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
