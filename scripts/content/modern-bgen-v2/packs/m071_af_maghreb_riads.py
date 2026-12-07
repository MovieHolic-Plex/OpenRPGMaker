"""Pack `m071_af_maghreb_riads` — African Maghreb Riads, Kasbahs & Hammams (20 Buildings).

Authors 6 bespoke signature hero parts (`m071_*`) into
`tiledata/modern-city/global2000/packs/m071_af_maghreb_riads/parts/` and compiles
20 distinct 3/4 top-down Moroccan / Tunisian / Algerian Maghreb riads, kasbah
terraced homes, workshops & hammams (widths 5..13, heights 5..10) into
`tiledata/modern-city/global2000/packs/m071_af_maghreb_riads/`.

Strict guarantees:
- Locked `fable-city.json` palette (pv=0, av=0, #000000=0px, single 8-connected bespoke parts).
- Genuine 3/4 top-down roof depth (>= 2 roof rows on every building and wing).
- Grounded rooftop props strictly placed on solid roof cells (8-connected gate).
- Zero overlapping windows/doors and flush bottom-row `doorEvents`.

Run:
    PYTHONPATH=harness/building-gen python3 scripts/content/modern-bgen-v2/packs/m071_af_maghreb_riads.py
"""
from __future__ import annotations

import math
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

PACK_ID = "m071_af_maghreb_riads"
PACK_CODE = "m071"
REGION = "af"
PACK_TITLE = "아프리카 마그레브 리아드·카스바 20종"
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
# 6 Bespoke Signature Maghreb Hero Parts (`m071_*`)
# ---------------------------------------------------------------------------

def _make_m071_prop_mint_tea_canopy_2x1() -> Image.Image:
    """32x16 Moroccan rooftop mint-tea shade canopy with striped Berber fabric, divan & tea tray."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    wd_out, wd_dk, wd_mid, wd_hi = rc("wood", 0), rc("wood", 2), rc("wood", 4), rc("cedar", 5)
    rd_out, rd_dk, rd_mid, rd_hi = rc("red", 0), rc("red", 1), rc("red", 3), rc("red", 4)
    or_mid, or_hi = rc("orange", 3), rc("orange", 5)
    tl_dk, tl_mid, tl_hi = rc("teal", 1), rc("teal", 3), rc("teal", 4)
    cr_mid, cr_hi, cr_top = rc("cream", 3), rc("cream", 5), rc("cream", 6)
    br_mid, br_hi = rc("yellow", 3), rc("yellow", 5)
    st_dk, st_mid = rc("soil", 1), rc("soil", 3)

    # Woven rooftop Berber carpet base & grounded plinth (x=2..30, y=13..16)
    _fill(im, 2, 13, 30, 16, st_dk)
    _fill(im, 3, 13, 29, 15, rd_dk)
    for cx in range(5, 27, 4):
        _fill(im, cx, 13, cx + 2, 15, or_mid)
        _set(im, cx, 14, cr_hi)

    # Four slender cedar canopy poles rising cleanly from carpet corners (x=3, 11, 20, 28)
    for px in (3, 27):
        _fill(im, px, 5, px + 2, 14, wd_out)
        _fill(im, px, 6, px + 1, 13, wd_hi)
        _fill(im, px + 1, 6, px + 2, 13, wd_dk)

    # Cushioned low Berber divan seats flanking a hammered-brass mint-tea table (y=9..14)
    _fill(im, 5, 10, 12, 14, rd_out)
    _fill(im, 6, 10, 11, 13, rd_mid)
    _fill(im, 6, 10, 9, 11, rd_hi)
    _fill(im, 7, 11, 9, 12, tl_hi)

    _fill(im, 20, 10, 27, 14, rd_out)
    _fill(im, 21, 10, 26, 13, rd_mid)
    _fill(im, 21, 10, 24, 11, rd_hi)
    _fill(im, 23, 11, 25, 12, or_hi)

    # Central low brass tea table + teapot & mint-tea glasses (x=13..19, y=10..14)
    _fill(im, 13, 11, 19, 14, wd_out)
    _fill(im, 14, 11, 18, 12, br_hi)
    _fill(im, 14, 12, 18, 13, br_mid)
    _set(im, 15, 10, br_hi)
    _set(im, 16, 10, cr_top)
    _set(im, 17, 10, tl_hi)

    # 3/4 sloped festive Berber striped fabric awning canopy (x=1..31, y=1..8)
    _fill(im, 2, 1, 30, 2, wd_out)
    _fill(im, 1, 2, 31, 7, rd_out)
    for x in range(2, 30):
        band = ((x - 2) // 4) % 4
        if band == 0:
            top_c, mid_c, bot_c = rd_hi, rd_mid, rd_dk
        elif band == 1:
            top_c, mid_c, bot_c = cr_top, cr_hi, cr_mid
        elif band == 2:
            top_c, mid_c, bot_c = tl_hi, tl_mid, tl_dk
        else:
            top_c, mid_c, bot_c = or_hi, or_mid, rd_dk
        _set(im, x, 2, top_c)
        _set(im, x, 3, top_c if x < 16 else mid_c)
        _set(im, x, 4, mid_c)
        _set(im, x, 5, bot_c)
        # Scalloped tassel fringe along front edge (y=6..7)
        if x % 2 == 0:
            _set(im, x, 6, br_hi if band in (0, 2) else cr_hi)
            _set(im, x, 7, rd_out)
        else:
            _set(im, x, 6, bot_c)
    return im


def _make_m071_prop_palm_courtyard_1x2() -> Image.Image:
    """16x32 grounded zellige-tiled planter urn with lush riad date palm fronds."""
    im = Image.new("RGBA", (16, 32), TRANSPARENT)
    fg_out, fg_dk, fg_lo, fg_mid, fg_hi, fg_top = (
        rc("foliage", 0), rc("foliage", 1), rc("foliage", 2),
        rc("foliage", 3), rc("foliage", 4), rc("foliage", 5),
    )
    wd_out, wd_lo, wd_mid, wd_hi = rc("wood", 0), rc("wood", 2), rc("wood", 4), rc("cedar", 5)
    tl_out, tl_mid, tl_hi = rc("teal", 0), rc("teal", 3), rc("teal", 4)
    wh_hi, wh_top = rc("white", 5), rc("white", 6)
    rt_dk, rt_mid, rt_hi = rc("rooftile", 2), rc("rooftile", 3), rc("rooftile", 4)
    st_dk, st_mid = rc("stone", 1), rc("stone", 4)

    # Lush radiating palm frond crown (y=2..14, x=1..15)
    # Central crown core
    _fill(im, 5, 5, 11, 11, fg_out)
    _fill(im, 6, 5, 10, 10, fg_mid)
    _fill(im, 6, 4, 9, 7, fg_hi)
    _set(im, 7, 4, fg_top)

    # Top-left, top-right, left, right, and arching lower fronds
    fronds = [
        # Upper arching fronds
        ((4, 3), (5, 3), (6, 4), (5, 4), (3, 4), (2, 5)),
        ((10, 3), (11, 3), (9, 4), (10, 4), (12, 4), (13, 5)),
        # Wide mid drooping fronds
        ((1, 7), (2, 6), (3, 6), (4, 6), (5, 7), (2, 8), (1, 9)),
        ((14, 7), (13, 6), (12, 6), (11, 6), (10, 7), (13, 8), (14, 9)),
        # Lower lush draping fronds
        ((2, 11), (3, 10), (4, 9), (5, 9), (3, 12), (2, 13)),
        ((13, 11), (12, 10), (11, 9), (10, 9), (12, 12), (13, 13)),
        # Crown spike
        ((7, 2), (8, 2), (7, 3), (8, 3)),
    ]
    for f_pts in fronds:
        for fx, fy in f_pts:
            _fill(im, fx - 1, fy, fx + 2, fy + 2, fg_out)
    for f_pts in fronds:
        for idx, (fx, fy) in enumerate(f_pts):
            if fy <= 5 and fx <= 8:
                col = fg_top if idx % 2 == 0 else fg_hi
            elif fx <= 7:
                col = fg_hi if fy <= 9 else fg_mid
            elif fy <= 8:
                col = fg_mid
            else:
                col = fg_lo
            _set(im, fx, fy, col)
            if fy + 1 < 14:
                _set(im, fx, fy + 1, fg_mid if fx <= 7 else fg_dk)

    # Ringed palm trunk descending solidly into planter (x=6..10, y=10..23)
    _fill(im, 6, 10, 10, 23, wd_out)
    for ty in range(11, 23):
        if ty % 3 == 0:
            _set(im, 7, ty, wd_hi)
            _set(im, 8, ty, wd_mid)
        else:
            _set(im, 7, ty, wd_mid)
            _set(im, 8, ty, wd_lo)

    # Carved terracotta & teal zellige glazed planter urn (x=3..13, y=21..31)
    _fill(im, 2, 21, 14, 24, rt_dk)
    _fill(im, 3, 21, 13, 23, rt_hi)
    _fill(im, 9, 22, 13, 23, rt_mid)
    _fill(im, 3, 24, 13, 30, tl_out)
    _fill(im, 4, 24, 12, 29, wh_hi)
    # Zellige teal diamond mosaic band across urn belly
    for ux in range(4, 12, 2):
        _set(im, ux, 25, tl_hi if ux < 8 else tl_mid)
        _set(im, ux + 1, 26, tl_mid)
        _set(im, ux, 27, tl_hi if ux < 8 else tl_mid)
    _fill(im, 4, 24, 7, 25, wh_top)
    # Grounded stone saucer & shadow flush at y=30..32
    _fill(im, 2, 29, 14, 31, st_mid)
    _fill(im, 2, 31, 14, 32, st_dk)
    return im


def _make_m071_win_zellige_arcade_2x1() -> Image.Image:
    """32x16 Moroccan/Tunisian twin horseshoe-arch loggia window with cobalt/teal zellige tiles."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    bl_out, bl_dk, bl_mid, bl_hi, bl_top = rc("blue", 0), rc("blue", 1), rc("blue", 3), rc("blue", 4), rc("blue", 5)
    tl_dk, tl_mid, tl_hi = rc("teal", 1), rc("teal", 3), rc("teal", 4)
    cr_out, cr_lo, cr_mid, cr_hi, cr_top = rc("cream", 0), rc("cream", 1), rc("cream", 3), rc("cream", 5), rc("cream", 6)
    gl_out, gl_dk, gl_mid, gl_hi = rc("glass", 0), rc("glass", 1), rc("glass", 3), rc("glass", 5)
    yl_hi = rc("yellow", 5)

    # Outer carved stucco rectangular frame (x=1..31, y=0..15)
    _fill(im, 1, 0, 31, 14, cr_out)
    _fill(im, 2, 1, 30, 13, cr_hi)
    _fill(im, 2, 1, 30, 2, cr_top)

    # Geometric cobalt & teal zellige ceramic tile mosaic frieze along top & sides
    for x in range(2, 30, 2):
        _set(im, x, 1, bl_hi if (x // 2) % 2 == 0 else tl_hi)
        _set(im, x + 1, 1, cr_top)
        _set(im, x + 1, 2, bl_mid if (x // 2) % 2 == 0 else tl_mid)
    for y in range(2, 12, 2):
        _set(im, 2, y, bl_hi)
        _set(im, 3, y + 1, tl_mid)
        _set(im, 29, y, bl_dk)
        _set(im, 28, y + 1, tl_dk)

    # Central slender carved marble colonnette separating twin horseshoe arches (x=15..17)
    _fill(im, 15, 2, 17, 13, cr_top)
    _fill(im, 16, 3, 17, 13, cr_mid)
    _set(im, 15, 3, tl_hi)
    _set(im, 16, 3, bl_mid)

    # Twin pointed horseshoe arched loggia bays (left cx=9, right cx=22)
    for ax0 in (5, 18):
        # Pointed apex y=2..3
        _fill(im, ax0 + 3, 2, ax0 + 6, 3, bl_out)
        _fill(im, ax0 + 2, 3, ax0 + 7, 4, bl_out)
        _fill(im, ax0 + 3, 3, ax0 + 6, 4, gl_dk)
        # Wide horseshoe belly y=4..7
        _fill(im, ax0, 4, ax0 + 9, 8, bl_out)
        _fill(im, ax0 + 1, 4, ax0 + 8, 8, gl_dk)
        _fill(im, ax0 + 1, 5, ax0 + 8, 8, gl_mid)
        # Pinched lower shaft y=8..12
        _fill(im, ax0 + 1, 8, ax0 + 8, 13, bl_out)
        _fill(im, ax0 + 2, 8, ax0 + 7, 12, gl_mid)
        # Sunlit mullion lattice & warm interior amber glow glint
        _fill(im, ax0 + 4, 5, ax0 + 5, 12, cr_mid)
        _set(im, ax0 + 2, 6, gl_hi)
        _set(im, ax0 + 6, 6, yl_hi)
        _set(im, ax0 + 3, 9, yl_hi)
        _set(im, ax0 + 5, 10, gl_hi)
        # Carved stucco spandrel corner accents
        _set(im, ax0, 3, tl_hi)
        _set(im, ax0 + 8, 3, bl_top)

    # Carved overhanging limestone balcony sill (y=12..15)
    _fill(im, 1, 12, 31, 13, cr_top)
    _fill(im, 1, 13, 31, 14, cr_mid)
    _fill(im, 2, 14, 30, 15, cr_out)
    return im


def _make_m071_door_cobalt_horseshoe_2x1() -> Image.Image:
    """32x16 iconic Chefchaouen/Marrakech cobalt-blue studded horseshoe portal with brass lantern."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    wh_out, wh_lo, wh_mid, wh_hi, wh_top = rc("white", 0), rc("white", 2), rc("white", 4), rc("white", 5), rc("white", 6)
    bl_out, bl_dk, bl_mid, bl_hi, bl_top = rc("blue", 0), rc("blue", 1), rc("blue", 3), rc("blue", 4), rc("blue", 5)
    tl_dk, tl_mid, tl_hi = rc("teal", 1), rc("teal", 3), rc("teal", 4)
    br_lo, br_mid, br_hi = rc("yellow", 2), rc("yellow", 4), rc("yellow", 5)
    st_hi, st_lo = rc("cream", 5), rc("stone", 1)

    # Carved whitewashed stucco grand portal surround (x=2..30, y=0..15)
    _fill(im, 2, 0, 30, 16, wh_out)
    _fill(im, 3, 1, 29, 14, wh_hi)
    _fill(im, 3, 1, 29, 2, wh_top)

    # Cobalt & teal zellige mosaic alfiz border frame around arch
    for x in range(4, 28, 2):
        _set(im, x, 1, tl_hi if (x // 2) % 2 == 0 else bl_hi)
        _set(im, x + 1, 1, bl_mid if (x // 2) % 2 == 0 else tl_mid)
    for y in range(2, 14, 2):
        _set(im, 4, y, bl_hi)
        _set(im, 4, y + 1, tl_mid)
        _set(im, 27, y, bl_dk)
        _set(im, 27, y + 1, tl_dk)

    # Grand pointed horseshoe arch doorway recess (x=6..26, y=2..14)
    _fill(im, 13, 2, 19, 3, bl_out)
    _fill(im, 10, 3, 22, 4, bl_out)
    _fill(im, 11, 3, 21, 4, bl_dk)
    _fill(im, 7, 4, 25, 8, bl_out)
    _fill(im, 8, 4, 24, 8, bl_mid)
    # Pinched horseshoe lower jambs (x=8..24, y=8..14)
    _fill(im, 8, 8, 24, 14, bl_out)
    _fill(im, 9, 8, 23, 14, bl_mid)

    # Sunlit left door leaf highlight, shaded right leaf & carved center astragal
    _fill(im, 9, 5, 15, 14, bl_hi)
    _fill(im, 9, 5, 11, 14, bl_top)
    _fill(im, 17, 5, 23, 14, bl_dk)
    _fill(im, 15, 4, 17, 14, bl_out)

    # Hanging Moroccan pierced brass lantern glowing at arch apex (x=15..17, y=3..6)
    _set(im, 15, 3, br_mid)
    _set(im, 16, 3, br_mid)
    _fill(im, 15, 4, 17, 6, br_hi)
    _set(im, 15, 5, br_lo)

    # Signature brass nail-stud arch rows & door-ring knockers
    for nx, ny in (
        (10, 5), (12, 5), (19, 5), (21, 5),
        (10, 8), (13, 8), (18, 8), (21, 8),
        (10, 11), (13, 11), (18, 11), (21, 11),
    ):
        _set(im, nx, ny, br_hi if nx < 16 else br_mid)
    _set(im, 14, 10, br_hi)
    _set(im, 17, 10, br_hi)

    # Grounded flush limestone threshold step at y=14..16
    _fill(im, 1, 14, 31, 15, st_hi)
    _fill(im, 1, 15, 31, 16, st_lo)
    return im


def _make_m071_crown_hammam_domes_2x1() -> Image.Image:
    """32x16 traditional Maghreb hammam twin pierced masonry skylight cupolas on roof plinth."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    cr_out, cr_lo, cr_mid, cr_hi, cr_top = rc("cream", 0), rc("cream", 1), rc("cream", 3), rc("cream", 5), rc("cream", 6)
    so_out, so_lo, so_mid = rc("soil", 0), rc("soil", 2), rc("soil", 4)
    tl_mid, tl_hi = rc("teal", 3), rc("teal", 4)
    yl_hi = rc("yellow", 5)
    gl_hi = rc("glass", 5)

    # Continuous grounded adobe/plaster masonry roof plinth (x=1..31, y=11..16)
    _fill(im, 1, 11, 31, 16, so_out)
    _fill(im, 2, 11, 30, 13, cr_hi)
    _fill(im, 2, 13, 30, 15, so_mid)
    _fill(im, 2, 14, 30, 15, so_lo)
    _fill(im, 1, 15, 31, 16, so_out)

    # Twin low hemispherical hammam bathhouse cupolas (left cx=8.5, right cx=22.5)
    px = im.load()
    for cx in (8.5, 22.5):
        cy = 11.2
        rx, ry = 6.6, 8.2
        for y in range(2, 12):
            for x in range(int(cx - 7), int(cx + 8)):
                if not (0 <= x < 32):
                    continue
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                d2 = nx * nx + ny * ny
                if d2 <= 1.0:
                    if d2 > 0.78:
                        col = cr_out
                    else:
                        nz = math.sqrt(max(0.0, 1.0 - d2))
                        light = (-0.55 * nx) + (-0.50 * ny) + (0.65 * nz)
                        if light > 0.72:
                            col = cr_top
                        elif light > 0.42:
                            col = cr_hi
                        elif light > 0.14:
                            col = cr_mid
                        else:
                            col = cr_lo
                    px[x, y] = col
        # Pierced glowing glass oculus star-vents ("gamariyat") across dome crown
        cxi = int(cx)
        _set(im, cxi, 4, tl_hi)
        _set(im, cxi - 2, 6, yl_hi)
        _set(im, cxi + 2, 6, gl_hi)
        _set(im, cxi, 8, yl_hi)
        _set(im, cxi - 3, 9, tl_mid)
        _set(im, cxi + 3, 9, tl_mid)
        # Small terracotta vent knob connected solidly at cupola apex
        _fill(im, cxi, 2, cxi + 2, 5, so_out)
        _set(im, cxi, 2, cr_top)
        _set(im, cxi, 3, cr_hi)
        _set(im, cxi + 1, 3, cr_mid)

    # Central connecting steam-vent chimney flue between cupolas (x=15..17, y=7..12)
    _fill(im, 15, 7, 17, 12, so_out)
    _set(im, 15, 8, cr_hi)
    _set(im, 16, 8, cr_mid)
    _set(im, 15, 9, so_mid)
    return im


def _make_m071_prop_lantern_sign_2x1() -> Image.Image:
    """32x16 ornate Moroccan wrought-iron & pierced brass lantern frieze and zellige riad plaque."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    ir_out, ir_mid = rc("steel", 0), rc("steel", 3)
    br_lo, br_mid, br_hi = rc("yellow", 2), rc("yellow", 4), rc("yellow", 5)
    or_mid, or_hi = rc("orange", 3), rc("orange", 5)
    tl_out, tl_dk, tl_mid, tl_hi = rc("teal", 0), rc("teal", 1), rc("teal", 3), rc("teal", 4)
    cr_hi, cr_top = rc("cream", 5), rc("cream", 6)

    # Horizontal wrought-iron wall mounting rail connecting lanterns & plaque (x=2..30, y=3..5)
    _fill(im, 2, 3, 30, 5, ir_out)
    _fill(im, 3, 3, 29, 4, ir_mid)

    # Central glazed zellige ceramic riad plaque (x=8..24, y=3..13)
    _fill(im, 8, 2, 24, 13, tl_out)
    _fill(im, 9, 3, 23, 12, tl_dk)
    _fill(im, 10, 4, 22, 11, tl_mid)
    # Decorative corner gold studs & calligraphic cream geometric script bars
    for sx, sy in ((9, 3), (22, 3), (9, 11), (22, 11)):
        _set(im, sx, sy, br_hi)
    _fill(im, 11, 5, 21, 6, cr_top)
    _fill(im, 12, 7, 20, 8, br_hi)
    _fill(im, 11, 9, 15, 10, cr_hi)
    _fill(im, 17, 9, 21, 10, cr_hi)
    _set(im, 16, 9, tl_hi)

    # Twin hanging pierced Moroccan brass lanterns on left (x=3..6) and right (x=26..29)
    for lx in (3, 26):
        _fill(im, lx + 1, 5, lx + 2, 7, ir_out)
        _fill(im, lx, 6, lx + 3, 13, ir_out)
        _set(im, lx + 1, 6, br_mid)
        _fill(im, lx + 1, 7, lx + 2, 11, br_hi)
        _set(im, lx, 8, or_mid)
        _set(im, lx + 2, 8, or_mid)
        _set(im, lx, 9, or_hi)
        _set(im, lx + 2, 9, or_hi)
        _set(im, lx + 1, 11, br_lo)
        _set(im, lx + 1, 12, ir_mid)
    return im


def build_bespoke_parts() -> list[str]:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    parts: dict[str, Image.Image] = {
        "m071_prop_mint_tea_canopy_2x1": _make_m071_prop_mint_tea_canopy_2x1(),
        "m071_prop_palm_courtyard_1x2": _make_m071_prop_palm_courtyard_1x2(),
        "m071_win_zellige_arcade_2x1": _make_m071_win_zellige_arcade_2x1(),
        "m071_door_cobalt_horseshoe_2x1": _make_m071_door_cobalt_horseshoe_2x1(),
        "m071_crown_hammam_domes_2x1": _make_m071_crown_hammam_domes_2x1(),
        "m071_prop_lantern_sign_2x1": _make_m071_prop_lantern_sign_2x1(),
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
# 20 Distinct Moroccan / Tunisian / Algerian Maghreb Buildings
# ---------------------------------------------------------------------------

def build_20_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = [
        # 1. Marrakech Warm-Ochre Courtyard Riad (10x7)
        {
            "id": "m071_marrakech_ochre_riad",
            "nameKo": "마라케시 황토 중정 리아드",
            "nameEn": "Marrakech Warm-Ochre Courtyard Riad",
            "category": "residential",
            "style": "af-maghreb-riad",
            "interior": "house",
            "width": 10,
            "height": 7,
            "tags": ["morocco", "marrakech", "riad", "courtyard", "ochre", "마라케시", "리아드", "중정", "모로코"],
            "doorEvents": [{"x": 4, "y": 6, "w": 2, "h": 1}],
            "stamps": [
                # Twin ochre parapet wings framing a recessed central mint-tea courtyard terrace
                flat_deck("af_deck_ochre", 0, 0, 3, 2),
                st("af_prop_crenel_2x1", 0, 0),
                *wall_block("af_wall_adobe", 0, 2, 7, 3),
                flat_deck("af_deck_ochre", 7, 0, 3, 2),
                st("af_prop_crenel_2x1", 8, 0),
                *wall_block("af_wall_adobe", 7, 2, 7, 3),
                flat_deck("af_deck_ochre", 3, 1, 4, 2),
                st("m071_prop_mint_tea_canopy_2x1", 4, 1),
                *wall_block("af_wall_adobe", 3, 3, 7, 4),
                # Arched Maghreb windows, zellige arcade, courtyard palms & horseshoe portal
                st("af_win_arch_maghreb", 1, 2),
                st("af_win_arch_maghreb", 8, 2),
                st("m071_win_zellige_arcade_2x1", 4, 3),
                st("gl_win_mashrabiya", 1, 4),
                st("gl_win_mashrabiya", 8, 4),
                st("m071_prop_lantern_sign_2x1", 4, 5),
                st("m071_prop_palm_courtyard_1x2", 2, 5),
                st("m071_prop_palm_courtyard_1x2", 7, 5),
                st("af_win_casement_lit", 0, 6),
                st("m071_door_cobalt_horseshoe_2x1", 4, 6),
                st("af_win_casement_lit", 9, 6),
            ],
        },

        # 2. Casablanca Whitewashed Blue-Trim House (7x6)
        {
            "id": "m071_casablanca_white_blue_house",
            "nameKo": "카사블랑카 백색 청장식 주택",
            "nameEn": "Casablanca Whitewashed Blue-Trim House",
            "category": "residential",
            "style": "af-maghreb-casablanca",
            "interior": "house",
            "width": 7,
            "height": 6,
            "tags": ["morocco", "casablanca", "whitewashed", "blue-trim", "house", "카사블랑카", "백색주택", "모로코"],
            "doorEvents": [{"x": 2, "y": 5, "w": 2, "h": 1}],
            "stamps": [
                flat_deck("af_deck_white", 0, 0, 7, 2),
                st("af_prop_water_tank", 1, 0),
                st("af_prop_sat_dish", 5, 0),
                *wall_block("af_wall_white", 0, 2, 6, 7),
                st("af_win_arch_maghreb", 1, 2),
                st("af_win_arch_maghreb", 3, 2),
                st("af_win_arch_maghreb", 5, 2),
                st("af_win_casement_lit", 1, 4),
                st("gl_awning_blue_2x1", 2, 4),
                st("af_win_casement_lit", 5, 4),
                st("m071_prop_palm_courtyard_1x2", 0, 4),
                st("m071_door_cobalt_horseshoe_2x1", 2, 5),
                st("af_win_louver", 5, 5),
            ],
        },

        # 3. Chefchaouen Cobalt-and-White Stepped Townhouse (6x7)
        {
            "id": "m071_chefchaouen_cobalt_townhouse",
            "nameKo": "셰프샤우엔 코발트 계단식 타운하우스",
            "nameEn": "Chefchaouen Cobalt-and-White Stepped Townhouse",
            "category": "residential",
            "style": "af-maghreb-chefchaouen",
            "interior": "house",
            "width": 6,
            "height": 7,
            "tags": ["morocco", "chefchaouen", "blue-city", "cobalt", "stepped", "셰프샤우엔", "푸른도시", "타운하우스"],
            "doorEvents": [{"x": 2, "y": 6, "w": 2, "h": 1}],
            "stamps": [
                # Tall left glazed-teal roofed block with white upper & cobalt-teal lower stories
                *sloped_roof("gl_roof_teal", 0, 0, 4, rows=2),
                *wall_block("af_wall_white", 0, 2, 4, 4, bottom_gf=False),
                *wall_block("af_wall_bokaap_teal", 0, 4, 7, 4),
                # Stepped right whitewashed sun terrace annex
                flat_deck("af_deck_white", 4, 2, 2, 2),
                *wall_block("af_wall_bokaap_teal", 4, 4, 7, 2),
                st("af_win_arch_maghreb", 1, 2),
                st("af_win_arch_maghreb", 2, 2),
                st("m071_win_zellige_arcade_2x1", 1, 4),
                st("af_win_casement_lit", 4, 4),
                st("m071_prop_palm_courtyard_1x2", 0, 5),
                st("m071_door_cobalt_horseshoe_2x1", 2, 6),
                st("af_win_arch_maghreb", 4, 6),
            ],
        },

        # 4. Tunisian Zellige-Arch Boutique Hotel (10x8)
        {
            "id": "m071_tunisian_zellige_hotel",
            "nameKo": "튀니지 젤리지 아치 부티크 호텔",
            "nameEn": "Tunisian Zellige-Arch Boutique Hotel",
            "category": "commercial",
            "style": "af-maghreb-tunis",
            "interior": "hotel",
            "width": 10,
            "height": 8,
            "tags": ["tunisia", "tunis", "zellige", "boutique-hotel", "riad", "튀니지", "젤리지", "부티크호텔"],
            "doorEvents": [{"x": 4, "y": 7, "w": 2, "h": 1}],
            "stamps": [
                flat_deck("af_deck_white", 0, 0, 10, 2),
                st("m071_prop_mint_tea_canopy_2x1", 1, 0),
                st("af_prop_dome_2x2", 4, 0),
                st("m071_prop_mint_tea_canopy_2x1", 7, 0),
                *wall_block("af_wall_white", 0, 2, 6, 10, bottom_gf=False),
                *wall_block("gl_wall_sandstone", 0, 6, 8, 10),
                st("m071_win_zellige_arcade_2x1", 1, 2),
                st("m071_win_zellige_arcade_2x1", 4, 2),
                st("m071_win_zellige_arcade_2x1", 7, 2),
                st("m071_win_zellige_arcade_2x1", 1, 4),
                st("m071_prop_lantern_sign_2x1", 4, 4),
                st("m071_win_zellige_arcade_2x1", 7, 4),
                st("af_awning_teal_2x1", 1, 6),
                st("af_awning_teal_2x1", 7, 6),
                st("m071_prop_palm_courtyard_1x2", 0, 6),
                st("m071_prop_palm_courtyard_1x2", 9, 6),
                st("af_win_shop_2x1", 1, 7),
                st("m071_door_cobalt_horseshoe_2x1", 4, 7),
                st("af_win_shop_2x1", 7, 7),
            ],
        },

        # 5. Domed Traditional Hammam Bathhouse (10x6)
        {
            "id": "m071_domed_hammam_bathhouse",
            "nameKo": "전통 돔 하맘 목욕탕",
            "nameEn": "Domed Traditional Hammam Bathhouse",
            "category": "cultural",
            "style": "af-maghreb-hammam",
            "interior": "bathhouse",
            "width": 10,
            "height": 6,
            "tags": ["maghreb", "hammam", "bathhouse", "dome", "spa", "하맘", "목욕탕", "전통돔"],
            "doorEvents": [{"x": 4, "y": 5, "w": 2, "h": 1}],
            "stamps": [
                # Elevated central koubba entrance hall
                flat_deck("af_deck_white", 3, 0, 4, 2),
                st("af_prop_dome_2x2", 4, 0),
                *wall_block("af_wall_white", 3, 2, 6, 4),
                # Flanking pierced-cupola steam bath chambers
                flat_deck("af_deck_ochre", 0, 1, 3, 2),
                st("m071_crown_hammam_domes_2x1", 0, 1),
                *wall_block("af_wall_adobe", 0, 3, 6, 3),
                flat_deck("af_deck_ochre", 7, 1, 3, 2),
                st("m071_crown_hammam_domes_2x1", 8, 1),
                *wall_block("af_wall_adobe", 7, 3, 6, 3),
                st("af_win_breeze", 1, 3),
                st("m071_win_zellige_arcade_2x1", 4, 3),
                st("af_win_breeze", 8, 3),
                st("m071_prop_lantern_sign_2x1", 4, 4),
                st("af_win_arch_maghreb", 1, 5),
                st("m071_door_cobalt_horseshoe_2x1", 4, 5),
                st("af_win_arch_maghreb", 8, 5),
            ],
        },

        # 6. Rooftop Mint-Tea Terrace Cafe (8x6)
        {
            "id": "m071_mint_tea_terrace_cafe",
            "nameKo": "루프탑 민트티 테라스 카페",
            "nameEn": "Rooftop Mint-Tea Terrace Cafe",
            "category": "commercial",
            "style": "af-maghreb-cafe",
            "interior": "cafe",
            "width": 8,
            "height": 6,
            "tags": ["morocco", "mint-tea", "rooftop", "cafe", "terrace", "민트티", "루프탑카페", "테라스"],
            "doorEvents": [{"x": 3, "y": 5, "w": 2, "h": 1}],
            "stamps": [
                flat_deck("af_deck_ochre", 0, 0, 8, 2),
                st("m071_prop_mint_tea_canopy_2x1", 1, 0),
                st("m071_prop_mint_tea_canopy_2x1", 5, 0),
                *wall_block("af_wall_bokaap_orange", 0, 2, 4, 8, bottom_gf=False),
                *wall_block("af_wall_adobe", 0, 4, 6, 8),
                st("af_win_arch_maghreb", 1, 2),
                st("m071_prop_lantern_sign_2x1", 3, 2),
                st("af_win_arch_maghreb", 6, 2),
                st("af_awning_red_2x1", 1, 4),
                st("af_awning_teal_2x1", 5, 4),
                st("af_win_shop_2x1", 1, 5),
                st("af_door_carved_2x1", 3, 5),
                st("af_win_shop_2x1", 5, 5),
            ],
        },

        # 7. Atlas-Style Crenellated Kasbah Residence (10x8)
        {
            "id": "m071_atlas_kasbah_residence",
            "nameKo": "아틀라스 성채형 카스바 주택",
            "nameEn": "Atlas-Style Crenellated Kasbah Residence",
            "category": "residential",
            "style": "af-maghreb-kasbah",
            "interior": "house",
            "width": 10,
            "height": 8,
            "tags": ["morocco", "atlas", "kasbah", "crenellated", "adobe", "아틀라스", "카스바", "성채주택"],
            "doorEvents": [{"x": 4, "y": 7, "w": 2, "h": 1}],
            "stamps": [
                # Twin fortified Atlas corner towers with stepped crenellations
                flat_deck("af_deck_ochre", 0, 0, 3, 2),
                st("af_prop_crenel_2x1", 0, 0),
                *wall_block("af_wall_adobe", 0, 2, 8, 3),
                flat_deck("af_deck_ochre", 7, 0, 3, 2),
                st("af_prop_crenel_2x1", 8, 0),
                *wall_block("af_wall_adobe", 7, 2, 8, 3),
                # Recessed central fortified dwelling block
                flat_deck("af_deck_ochre", 3, 2, 4, 2),
                st("af_prop_crenel_2x1", 3, 2),
                st("af_prop_crenel_2x1", 5, 2),
                *wall_block("af_wall_adobe", 3, 4, 8, 4),
                st("af_win_breeze", 1, 2),
                st("af_win_breeze", 8, 2),
                st("af_win_arch_maghreb", 1, 4),
                st("m071_win_zellige_arcade_2x1", 4, 4),
                st("af_win_arch_maghreb", 8, 4),
                st("af_win_louver", 1, 6),
                st("af_win_louver", 8, 6),
                st("af_door_carved_2x1", 4, 7),
            ],
        },

        # 8. Carved-Door Merchant Riad (8x7)
        {
            "id": "m071_carved_door_merchant_riad",
            "nameKo": "조각문 상인 리아드",
            "nameEn": "Carved-Door Merchant Riad",
            "category": "residential",
            "style": "af-maghreb-merchant",
            "interior": "house",
            "width": 8,
            "height": 7,
            "tags": ["morocco", "fez", "merchant", "riad", "carved-door", "페스", "상인리아드", "조각문"],
            "doorEvents": [{"x": 3, "y": 6, "w": 2, "h": 1}],
            "stamps": [
                # Emerald-glazed Moroccan sloped ceramic roof over warm sandstone merchant riad
                *sloped_roof("gl_roof_teal", 0, 0, 8, rows=2),
                *wall_block("gl_wall_sandstone", 0, 2, 7, 8),
                st("gl_win_mashrabiya", 1, 2),
                st("m071_win_zellige_arcade_2x1", 3, 2),
                st("gl_win_mashrabiya", 6, 2),
                st("af_win_louver", 1, 4),
                st("m071_prop_lantern_sign_2x1", 3, 4),
                st("af_win_louver", 6, 4),
                st("m071_prop_palm_courtyard_1x2", 0, 5),
                st("m071_prop_palm_courtyard_1x2", 7, 5),
                st("af_win_arch_maghreb", 1, 6),
                st("af_door_carved_2x1", 3, 6),
                st("af_win_arch_maghreb", 6, 6),
            ],
        },

        # 9. Narrow Medina Adobe Townhouse (5x5)
        {
            "id": "m071_narrow_medina_adobe_house",
            "nameKo": "메디나 좁은 어도비 타운하우스",
            "nameEn": "Narrow Medina Adobe Townhouse",
            "category": "residential",
            "style": "af-maghreb-medina",
            "interior": "house",
            "width": 5,
            "height": 5,
            "tags": ["morocco", "algeria", "medina", "narrow", "adobe", "메디나", "어도비주택", "골목주택"],
            "doorEvents": [{"x": 2, "y": 4, "w": 1, "h": 1}],
            "stamps": [
                flat_deck("af_deck_ochre", 0, 0, 5, 2),
                st("af_prop_water_tank", 1, 0),
                st("af_prop_sat_dish", 3, 0),
                *wall_block("af_wall_adobe", 0, 2, 5, 5),
                st("af_win_arch_maghreb", 1, 2),
                st("af_win_arch_maghreb", 3, 2),
                st("af_win_louver", 1, 4),
                st("af_door_arch_1x1", 2, 4),
                st("af_win_casement_lit", 3, 4),
            ],
        },

        # 10. Sidi Bou Said White-and-Teal Villa (9x7)
        {
            "id": "m071_sidi_bou_said_villa",
            "nameKo": "시디부사이드 백·청록 빌라",
            "nameEn": "Sidi Bou Said White-and-Teal Villa",
            "category": "residential",
            "style": "af-maghreb-sidibousaid",
            "interior": "house",
            "width": 9,
            "height": 7,
            "tags": ["tunisia", "sidi-bou-said", "white-teal", "villa", "coastal", "시디부사이드", "튀니지빌라"],
            "doorEvents": [{"x": 2, "y": 6, "w": 2, "h": 1}],
            "stamps": [
                # Whitewashed koubba villa wing + glazed teal coastal veranda wing
                flat_deck("af_deck_white", 0, 0, 6, 2),
                st("af_prop_dome_2x2", 2, 0),
                *wall_block("af_wall_white", 0, 2, 7, 6),
                *sloped_roof("gl_roof_teal", 6, 2, 3, rows=2),
                *wall_block("af_wall_white", 6, 4, 7, 3),
                st("m071_win_zellige_arcade_2x1", 1, 2),
                st("af_win_arch_maghreb", 4, 2),
                st("m071_win_zellige_arcade_2x1", 1, 4),
                st("gl_win_mashrabiya", 4, 4),
                st("gl_win_mashrabiya", 7, 4),
                st("af_awning_teal_2x1", 2, 5),
                st("m071_prop_palm_courtyard_1x2", 0, 5),
                st("m071_prop_palm_courtyard_1x2", 8, 5),
                st("m071_door_cobalt_horseshoe_2x1", 2, 6),
                st("af_win_arch_maghreb", 6, 6),
            ],
        },

        # 11. Pottery & Lantern Courtyard Workshop (8x6)
        {
            "id": "m071_pottery_lantern_workshop",
            "nameKo": "도자기·등불 중정 공방",
            "nameEn": "Pottery & Lantern Courtyard Workshop",
            "category": "commercial",
            "style": "af-maghreb-artisan",
            "interior": "workshop",
            "width": 8,
            "height": 6,
            "tags": ["morocco", "fez", "pottery", "lantern", "workshop", "도자기공방", "등불공방", "수공예"],
            "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
            "stamps": [
                *sloped_roof("af_roof_terra", 0, 0, 5, rows=2),
                *wall_block("af_wall_adobe", 0, 2, 6, 5),
                flat_deck("af_deck_ochre", 5, 1, 3, 2),
                st("m071_prop_mint_tea_canopy_2x1", 5, 1),
                *wall_block("gl_wall_sandstone", 5, 3, 6, 3),
                st("af_win_louver", 1, 2),
                st("af_win_louver", 3, 2),
                st("m071_prop_lantern_sign_2x1", 1, 3),
                st("af_win_arch_maghreb", 6, 3),
                st("af_awning_yellow_2x1", 5, 4),
                st("gl_door_souq_2x1", 1, 5),
                st("af_win_casement_lit", 3, 5),
                st("af_win_shop_2x1", 5, 5),
            ],
        },

        # 12. Palm-Terrace Guesthouse Riad (9x7)
        {
            "id": "m071_palm_terrace_guesthouse",
            "nameKo": "야자 테라스 게스트하우스 리아드",
            "nameEn": "Palm-Terrace Guesthouse Riad",
            "category": "commercial",
            "style": "af-maghreb-guesthouse",
            "interior": "hotel",
            "width": 9,
            "height": 7,
            "tags": ["morocco", "guesthouse", "riad", "palm-terrace", "stay", "게스트하우스", "야자테라스", "숙소"],
            "doorEvents": [{"x": 2, "y": 6, "w": 2, "h": 1}],
            "stamps": [
                # Main saffron-terracotta guesthouse wing with shaded tea terrace & solar water heater
                flat_deck("af_deck_ochre", 0, 0, 6, 2),
                st("m071_prop_mint_tea_canopy_2x1", 1, 0),
                st("af_prop_solar_2x1", 3, 0),
                *wall_block("af_wall_bokaap_orange", 0, 2, 5, 6, bottom_gf=False),
                *wall_block("gl_wall_sandstone", 0, 5, 7, 6),
                # Stepped whitewashed palm garden terrace annex
                flat_deck("af_deck_white", 6, 2, 3, 2),
                st("m071_prop_palm_courtyard_1x2", 7, 2),
                *wall_block("af_wall_white", 6, 4, 7, 3),
                st("af_win_arch_maghreb", 1, 2),
                st("af_win_arch_maghreb", 4, 2),
                st("m071_win_zellige_arcade_2x1", 1, 4),
                st("af_win_casement_lit", 4, 4),
                st("af_win_casement_lit", 7, 4),
                st("m071_prop_lantern_sign_2x1", 2, 5),
                st("m071_prop_palm_courtyard_1x2", 0, 5),
                st("m071_door_cobalt_horseshoe_2x1", 2, 6),
                st("af_win_shop_2x1", 6, 6),
            ],
        },

        # 13. 3F Ochre Urban Apartment Block (8x8)
        {
            "id": "m071_ochre_urban_apartment_3f",
            "nameKo": "3층 황토 도심 아파트",
            "nameEn": "3F Ochre Urban Apartment Block",
            "category": "residential",
            "style": "af-maghreb-apartment",
            "interior": "apartment",
            "width": 8,
            "height": 8,
            "tags": ["morocco", "algeria", "rabat", "apartment", "3f", "ochre", "황토아파트", "도심주거", "마그레브"],
            "doorEvents": [{"x": 3, "y": 7, "w": 2, "h": 1}],
            "stamps": [
                flat_deck("af_deck_ochre", 0, 0, 8, 2),
                st("af_prop_water_tank", 1, 0),
                st("af_prop_solar_2x1", 3, 0),
                st("af_prop_sat_dish", 6, 0),
                st("af_prop_hvac", 6, 1),
                *wall_block("af_wall_adobe", 0, 2, 6, 8, bottom_gf=False),
                *wall_block("af_wall_conc", 0, 6, 8, 8),
                # 3F & 2F residential windows with breeze-blocks and louvers
                st("af_win_louver", 1, 2),
                st("af_win_casement_lit", 3, 2),
                st("af_win_casement_lit", 4, 2),
                st("af_win_louver", 6, 2),
                st("af_win_breeze", 1, 4),
                st("af_win_arch_maghreb", 3, 4),
                st("af_win_arch_maghreb", 4, 4),
                st("af_win_breeze", 6, 4),
                # Ground-floor street shops & central lobby
                st("af_awning_red_2x1", 1, 6),
                st("af_awning_teal_2x1", 5, 6),
                st("af_win_shop_2x1", 1, 7),
                st("af_door_glass_2x1", 3, 7),
                st("af_win_shop_2x1", 5, 7),
            ],
        },

        # 14. Corner Bakery & Flatbread Oven House (7x6)
        {
            "id": "m071_corner_bakery_flatbread",
            "nameKo": "코너 베이커리·납작빵 화덕집",
            "nameEn": "Corner Bakery & Flatbread Oven House",
            "category": "commercial",
            "style": "af-maghreb-bakery",
            "interior": "bakery",
            "width": 7,
            "height": 6,
            "tags": ["maghreb", "bakery", "flatbread", "khobz", "oven", "베이커리", "납작빵", "화덕빵집"],
            "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
            "stamps": [
                # Terracotta-roofed corner bakery shop + domed masonry flatbread oven annex
                *sloped_roof("af_roof_terra", 0, 0, 5, rows=2),
                *wall_block("gl_wall_sandstone", 0, 2, 6, 5),
                flat_deck("af_deck_ochre", 5, 1, 2, 2),
                st("m071_crown_hammam_domes_2x1", 5, 1),
                *wall_block("af_wall_adobe", 5, 3, 6, 2),
                st("af_win_arch_maghreb", 1, 2),
                st("af_win_arch_maghreb", 3, 2),
                st("af_sign_market_2x1", 1, 3),
                st("af_win_breeze", 5, 3),
                st("af_awning_yellow_2x1", 1, 4),
                st("af_awning_red_2x1", 3, 4),
                st("af_door_shutter_2x1", 1, 5),
                st("af_win_shop_2x1", 3, 5),
                st("af_win_casement_lit", 5, 5),
            ],
        },

        # 15. Carpet & Textile Weaving Riad (9x7)
        {
            "id": "m071_carpet_textile_riad",
            "nameKo": "카펫·직물 직조 리아드",
            "nameEn": "Carpet & Textile Weaving Riad",
            "category": "commercial",
            "style": "af-maghreb-souq",
            "interior": "shop",
            "width": 9,
            "height": 7,
            "tags": ["morocco", "carpet", "berber-rug", "textile", "weaving", "카펫공방", "직물", "수크상점"],
            "doorEvents": [{"x": 3, "y": 6, "w": 2, "h": 1}],
            "stamps": [
                flat_deck("af_deck_ochre", 0, 0, 9, 2),
                st("af_prop_crenel_2x1", 0, 0),
                st("m071_prop_mint_tea_canopy_2x1", 3, 0),
                st("af_prop_crenel_2x1", 7, 0),
                *wall_block("af_wall_bokaap_orange", 0, 2, 5, 9, bottom_gf=False),
                *wall_block("af_wall_adobe", 0, 5, 7, 9),
                st("m071_win_zellige_arcade_2x1", 1, 2),
                st("af_win_arch_maghreb", 4, 2),
                st("m071_win_zellige_arcade_2x1", 6, 2),
                st("af_awning_red_2x1", 1, 4),
                st("af_awning_yellow_2x1", 3, 4),
                st("af_awning_teal_2x1", 6, 4),
                st("m071_prop_lantern_sign_2x1", 3, 5),
                st("af_win_shop_2x1", 1, 6),
                st("gl_door_souq_2x1", 3, 6),
                st("af_win_shop_2x1", 6, 6),
            ],
        },

        # 16. Modern White-Concrete Maghreb Villa (10x7)
        {
            "id": "m071_modern_white_maghreb_villa",
            "nameKo": "현대 백색 콘크리트 마그레브 빌라",
            "nameEn": "Modern White-Concrete Maghreb Villa",
            "category": "residential",
            "style": "af-maghreb-modern",
            "interior": "house",
            "width": 10,
            "height": 7,
            "tags": ["morocco", "casablanca", "rabat", "modernist", "white-concrete", "villa", "현대빌라", "콘크리트"],
            "doorEvents": [{"x": 2, "y": 6, "w": 2, "h": 1}],
            "stamps": [
                # Crisp modernist white concrete residential mass + glass & breeze-block garden wing
                flat_deck("gl_deck_conc", 0, 0, 6, 2),
                st("af_prop_solar_2x1", 1, 0),
                st("af_prop_hvac", 4, 0),
                *wall_block("gl_wall_civic_white", 0, 2, 7, 6),
                flat_deck("af_deck_white", 6, 2, 4, 2),
                st("m071_prop_palm_courtyard_1x2", 8, 2),
                *wall_block("af_wall_glass", 6, 4, 7, 4),
                st("gl_win_ribbon", 1, 2),
                st("gl_win_ribbon", 2, 2),
                st("gl_win_ribbon", 3, 2),
                st("gl_win_ribbon", 4, 2),
                st("af_win_breeze", 1, 4),
                st("m071_win_zellige_arcade_2x1", 2, 4),
                st("af_win_breeze", 4, 4),
                st("m071_prop_palm_courtyard_1x2", 0, 5),
                st("af_door_glass_2x1", 2, 6),
                st("gl_win_shop_2x1", 6, 6),
            ],
        },

        # 17. Arched-Courtyard Library House (10x8)
        {
            "id": "m071_arched_courtyard_library",
            "nameKo": "아치 중정 도서관 저택",
            "nameEn": "Arched-Courtyard Library House",
            "category": "cultural",
            "style": "af-maghreb-library",
            "interior": "library",
            "width": 10,
            "height": 8,
            "tags": ["morocco", "fez", "library", "madrasa", "courtyard", "arch", "도서관", "아치중정", "문화시설"],
            "doorEvents": [{"x": 4, "y": 7, "w": 2, "h": 1}],
            "stamps": [
                # Tall domed whitewashed central reading rotunda flanked by emerald-glazed sloped wings
                flat_deck("af_deck_white", 3, 0, 4, 2),
                st("gl_prop_dome_2x2", 4, 0),
                *wall_block("af_wall_white", 3, 2, 6, 4, bottom_gf=False),
                *sloped_roof("gl_roof_teal", 0, 1, 3, rows=2),
                *wall_block("gl_wall_sandstone", 0, 3, 6, 3, bottom_gf=False),
                *sloped_roof("gl_roof_teal", 7, 1, 3, rows=2),
                *wall_block("gl_wall_sandstone", 7, 3, 6, 3, bottom_gf=False),
                # Unified sandstone reading hall colonnade base
                *wall_block("gl_wall_sandstone", 0, 6, 8, 10),
                st("m071_win_zellige_arcade_2x1", 4, 2),
                st("gl_win_mashrabiya", 1, 3),
                st("gl_win_mashrabiya", 8, 3),
                st("m071_win_zellige_arcade_2x1", 4, 4),
                st("af_win_arch_maghreb", 1, 5),
                st("af_win_arch_maghreb", 8, 5),
                st("m071_prop_lantern_sign_2x1", 4, 6),
                st("m071_prop_palm_courtyard_1x2", 0, 6),
                st("m071_prop_palm_courtyard_1x2", 9, 6),
                st("af_win_casement_lit", 1, 7),
                st("af_door_carved_2x1", 4, 7),
                st("af_win_casement_lit", 8, 7),
            ],
        },

        # 18. Spice-Garden Rooftop Lounge (9x7)
        {
            "id": "m071_spice_garden_rooftop_lounge",
            "nameKo": "향신료 정원 루프탑 라운지",
            "nameEn": "Spice-Garden Rooftop Lounge",
            "category": "commercial",
            "style": "af-maghreb-lounge",
            "interior": "restaurant",
            "width": 9,
            "height": 7,
            "tags": ["morocco", "marrakech", "spice", "rooftop-lounge", "restaurant", "향신료정원", "루프탑라운지"],
            "doorEvents": [{"x": 3, "y": 6, "w": 2, "h": 1}],
            "stamps": [
                flat_deck("af_deck_ochre", 0, 0, 9, 2),
                st("m071_prop_mint_tea_canopy_2x1", 1, 0),
                st("gl_prop_skylight_2x1", 3, 0),
                st("m071_prop_mint_tea_canopy_2x1", 6, 0),
                *wall_block("af_wall_bokaap_orange", 0, 2, 5, 9, bottom_gf=False),
                *wall_block("af_wall_white", 0, 5, 7, 9),
                st("af_win_arch_maghreb", 1, 2),
                st("af_win_arch_maghreb", 4, 2),
                st("af_win_arch_maghreb", 7, 2),
                st("m071_win_zellige_arcade_2x1", 1, 4),
                st("m071_win_zellige_arcade_2x1", 6, 4),
                st("af_awning_yellow_2x1", 1, 5),
                st("m071_prop_lantern_sign_2x1", 3, 5),
                st("af_awning_red_2x1", 6, 5),
                st("m071_prop_palm_courtyard_1x2", 0, 5),
                st("m071_prop_palm_courtyard_1x2", 8, 5),
                st("af_win_shop_2x1", 1, 6),
                st("gl_door_souq_2x1", 3, 6),
                st("af_win_shop_2x1", 6, 6),
            ],
        },

        # 19. Twin-Dome Desert Oasis Lodge (12x8)
        {
            "id": "m071_twin_dome_oasis_lodge",
            "nameKo": "쌍둥이 돔 사막 오아시스 로지",
            "nameEn": "Twin-Dome Desert Oasis Lodge",
            "category": "commercial",
            "style": "af-maghreb-oasis",
            "interior": "hotel",
            "width": 12,
            "height": 8,
            "tags": ["tunisia", "morocco", "sahara", "oasis", "twin-dome", "lodge", "오아시스로지", "쌍둥이돔", "리조트"],
            "doorEvents": [{"x": 5, "y": 7, "w": 2, "h": 1}],
            "stamps": [
                # Twin symmetrical Saharan adobe dome pavilions linked by a shaded tea courtyard
                flat_deck("gl_deck_sand", 0, 0, 4, 2),
                st("af_prop_dome_2x2", 1, 0),
                *wall_block("af_wall_adobe", 0, 2, 8, 4),
                flat_deck("gl_deck_sand", 8, 0, 4, 2),
                st("af_prop_dome_2x2", 9, 0),
                *wall_block("af_wall_adobe", 8, 2, 8, 4),
                flat_deck("af_deck_ochre", 4, 2, 4, 2),
                st("m071_prop_mint_tea_canopy_2x1", 5, 2),
                *wall_block("gl_wall_sandstone", 4, 4, 8, 4),
                st("af_win_arch_maghreb", 1, 2),
                st("af_win_arch_maghreb", 2, 2),
                st("af_win_arch_maghreb", 9, 2),
                st("af_win_arch_maghreb", 10, 2),
                st("m071_win_zellige_arcade_2x1", 1, 4),
                st("m071_win_zellige_arcade_2x1", 5, 4),
                st("m071_win_zellige_arcade_2x1", 9, 4),
                st("af_win_casement_lit", 2, 6),
                st("m071_prop_lantern_sign_2x1", 5, 6),
                st("af_win_casement_lit", 9, 6),
                st("m071_prop_palm_courtyard_1x2", 0, 6),
                st("m071_prop_palm_courtyard_1x2", 11, 6),
                st("af_win_arch_maghreb", 1, 7),
                st("af_door_carved_2x1", 5, 7),
                st("af_win_arch_maghreb", 10, 7),
            ],
        },

        # 20. Grand Marrakech Palace Riad (13x10)
        {
            "id": "m071_grand_marrakech_palace_riad",
            "nameKo": "그랜드 마라케시 궁전 리아드",
            "nameEn": "Grand Marrakech Palace Riad",
            "category": "cultural",
            "style": "af-maghreb-palace",
            "interior": "palace",
            "width": 13,
            "height": 10,
            "tags": ["morocco", "marrakech", "palace", "riad", "landmark", "royal", "궁전리아드", "마라케시", "랜드마크"],
            "doorEvents": [
                {"x": 4, "y": 9, "w": 2, "h": 1},
                {"x": 7, "y": 9, "w": 2, "h": 1},
            ],
            "stamps": [
                # Central royal emerald-glazed tiled pavilion (x=4..8, y=0..6)
                *sloped_roof("gl_roof_teal", 4, 0, 5, rows=2),
                *wall_block("af_wall_white", 4, 2, 7, 5, bottom_gf=False),
                # Twin fortified crenellated kasbah wings with pierced hammam cupolas (x=0..3, x=9..12)
                flat_deck("af_deck_ochre", 0, 2, 4, 2),
                st("af_prop_crenel_2x1", 0, 2),
                st("af_prop_crenel_2x1", 2, 2),
                st("m071_crown_hammam_domes_2x1", 1, 3),
                *wall_block("af_wall_adobe", 0, 4, 7, 4, bottom_gf=False),
                flat_deck("af_deck_ochre", 9, 2, 4, 2),
                st("af_prop_crenel_2x1", 9, 2),
                st("af_prop_crenel_2x1", 11, 2),
                st("m071_crown_hammam_domes_2x1", 10, 3),
                *wall_block("af_wall_adobe", 9, 4, 7, 4, bottom_gf=False),
                # Full-width monumental carved sandstone palace base (y=7..9)
                *wall_block("gl_wall_sandstone", 0, 7, 10, 13),
                # Royal upper zellige galleries
                st("m071_win_zellige_arcade_2x1", 4, 2),
                st("gl_win_mashrabiya", 6, 2),
                st("m071_win_zellige_arcade_2x1", 7, 2),
                st("m071_win_zellige_arcade_2x1", 1, 4),
                st("m071_win_zellige_arcade_2x1", 4, 4),
                st("af_win_arch_maghreb", 6, 4),
                st("m071_win_zellige_arcade_2x1", 7, 4),
                st("m071_win_zellige_arcade_2x1", 10, 4),
                st("af_win_louver", 1, 6),
                st("af_win_louver", 2, 6),
                st("af_win_arch_maghreb", 4, 6),
                st("af_win_arch_maghreb", 6, 6),
                st("af_win_arch_maghreb", 8, 6),
                st("af_win_louver", 10, 6),
                st("af_win_louver", 11, 6),
                # Palace arcade awnings, lanterns, courtyard palms & twin royal portals
                st("af_awning_teal_2x1", 1, 8),
                st("m071_prop_lantern_sign_2x1", 4, 8),
                st("m071_prop_lantern_sign_2x1", 7, 8),
                st("af_awning_teal_2x1", 10, 8),
                st("m071_prop_palm_courtyard_1x2", 0, 8),
                st("m071_prop_palm_courtyard_1x2", 6, 8),
                st("m071_prop_palm_courtyard_1x2", 12, 8),
                st("af_win_shop_2x1", 1, 9),
                st("m071_door_cobalt_horseshoe_2x1", 4, 9),
                st("m071_door_cobalt_horseshoe_2x1", 7, 9),
                st("af_win_shop_2x1", 10, 9),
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
