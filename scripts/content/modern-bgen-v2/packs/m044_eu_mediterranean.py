"""Pack `m044_eu_mediterranean` — European Mediterranean Villas, Cafes & Piazza Buildings (20 Buildings).

Authors 6 bespoke signature hero parts (`m044_*`) into
`tiledata/modern-city/global2000/packs/m044_eu_mediterranean/parts/` and compiles
20 distinct 3/4 top-down Italian/Spanish/Greek/Portuguese Mediterranean buildings
(widths 5..12, heights 5..10) into
`tiledata/modern-city/global2000/packs/m044_eu_mediterranean/`.

Strict guarantees:
- Locked `fable-city.json` palette (pv=0, av=0, #000000=0px, single 8-connected bespoke parts).
- Genuine 3/4 top-down roof depth (>= 2 roof rows on every building and wing).
- Grounded rooftop props strictly placed on solid roof cells (8-connected gate).
- Zero overlapping windows/doors and flush bottom-row `doorEvents`.

Run:
    PYTHONPATH=harness/building-gen python3 scripts/content/modern-bgen-v2/packs/m044_eu_mediterranean.py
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

PACK_ID = "m044_eu_mediterranean"
PACK_CODE = "m044"
REGION = "eu"
PACK_TITLE = "유럽 지중해 빌라·광장 카페 20종"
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
# 6 Bespoke Signature Mediterranean Hero Parts (`m044_*`)
# ---------------------------------------------------------------------------

def _make_m044_crown_aegean_dome_2x2() -> Image.Image:
    """32x32 Cycladic Santorini cobalt-blue ribbed dome on whitewashed drum with finial."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    bl_out, bl_dk, bl_mid, bl_hi, bl_top = rc("blue", 0), rc("blue", 1), rc("blue", 3), rc("blue", 4), rc("blue", 5)
    nv_dk = rc("navy", 1)
    wh_lo, wh_mid, wh_hi, wh_top = rc("white", 2), rc("white", 4), rc("white", 5), rc("white", 6)
    st_dk, st_mid = rc("stone", 1), rc("stone", 3)
    gd_mid, gd_hi = rc("yellow", 3), rc("yellow", 5)
    gl_dk, gl_mid = rc("glass", 1), rc("glass", 4)

    # Whitewashed & gilded cross finial (y=1..6, x=14..18) nested into dome crown
    _fill(im, 15, 1, 17, 7, wh_top)
    _fill(im, 14, 2, 18, 3, wh_top)
    _set(im, 15, 1, gd_hi)
    _set(im, 16, 1, gd_mid)
    _set(im, 16, 2, gd_hi)
    _fill(im, 13, 5, 19, 7, bl_out)
    _fill(im, 14, 5, 18, 6, wh_hi)

    # Cobalt-blue hemispherical Cycladic dome (y=6..19)
    cx, cy = 15.5, 18.5
    for y in range(6, 19):
        for x in range(4, 28):
            dx = (x - cx) / 11.2
            dy = (y - cy) / 12.8
            r2 = dx * dx + dy * dy
            if r2 <= 1.0:
                if r2 > 0.84 or y == 18:
                    col = bl_out
                elif x < 12:
                    col = bl_top if y < 12 else bl_hi
                elif x < 19:
                    col = bl_hi if y < 11 else bl_mid
                elif x < 24:
                    col = bl_mid if y < 13 else bl_dk
                else:
                    col = nv_dk
                _set(im, x, y, col)

    # Crisp highlight specular & subtle curved rib lines on dome
    for ry, rx in ((8, 11), (9, 10), (10, 9), (11, 9), (12, 8)):
        _set(im, rx, ry, wh_top if ry <= 9 else bl_top)
    for rx in (11, 16, 21):
        for ry in range(8, 18):
            if im.getpixel((rx, ry))[3] == 255:
                _set(im, rx, ry, bl_dk if rx >= 16 else bl_mid)

    # Whitewashed Cycladic drum collar & arched blue lantern windows (y=18..28)
    _fill(im, 4, 18, 28, 19, wh_top)
    _fill(im, 4, 19, 28, 20, wh_lo)
    _fill(im, 5, 20, 27, 28, st_dk)
    _fill(im, 6, 20, 26, 28, wh_hi)
    _fill(im, 6, 20, 12, 28, wh_top)
    _fill(im, 21, 20, 26, 28, wh_mid)

    # Three tiny arched Cycladic drum windows
    for wx in (8, 14, 20):
        _fill(im, wx, 22, wx + 4, 27, bl_out)
        _fill(im, wx + 1, 21, wx + 3, 22, bl_out)
        _fill(im, wx + 1, 22, wx + 3, 26, gl_dk)
        _set(im, wx + 1, 23, gl_mid)
        _fill(im, wx, 26, wx + 4, 27, bl_hi)

    # Grounded stepped whitewashed roof plinth & shadow (y=28..32)
    _fill(im, 3, 28, 29, 29, wh_top)
    _fill(im, 3, 29, 29, 31, wh_mid)
    _fill(im, 3, 31, 29, 32, st_mid)
    _fill(im, 4, 31, 28, 32, st_dk)
    return im


def _make_m044_prop_pergola_vine_2x1() -> Image.Image:
    """32x16 Mediterranean timber sun-terrace pergola draped with grapevines & bougainvillea."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    wd_out, wd_dk, wd_mid, wd_hi = rc("wood", 0), rc("wood", 2), rc("wood", 4), rc("wood", 6)
    cd_hi = rc("cedar", 5)
    fg_out, fg_dk, fg_mid, fg_hi, fg_top = (
        rc("foliage", 0), rc("foliage", 2), rc("foliage", 3), rc("foliage", 4), rc("foliage", 5)
    )
    pk_dk, pk_hi, pk_top = rc("pink", 2), rc("pink", 4), rc("pink", 5)
    rd_hi = rc("red", 4)
    st_dk, st_mid = rc("stone", 1), rc("stone", 4)

    # Overhead cedar rafters & crossbeams (y=1..6, x=1..31)
    _fill(im, 1, 1, 31, 2, wd_out)
    _fill(im, 1, 2, 31, 4, wd_mid)
    _fill(im, 1, 2, 31, 3, cd_hi)
    for rx in range(2, 31, 4):
        _fill(im, rx, 0, rx + 2, 5, wd_hi)
        _set(im, rx, 0, wd_out)
        _set(im, rx + 1, 4, wd_dk)
    _fill(im, 1, 4, 31, 6, wd_dk)

    # Four slender supporting timber posts + grounded stone bases (x=3, 11, 20, 28)
    for px in (3, 11, 20, 28):
        _fill(im, px, 5, px + 2, 15, wd_out)
        _fill(im, px, 6, px + 1, 14, wd_hi)
        _fill(im, px + 1, 6, px + 2, 14, wd_dk)
        _fill(im, px - 1, 14, px + 3, 16, st_dk)
        _fill(im, px, 14, px + 2, 15, st_mid)

    # Grounded terrace shadow bar connecting posts cleanly (single 8-connected footprint)
    _fill(im, 2, 14, 30, 16, st_dk)
    _fill(im, 3, 14, 29, 15, st_mid)

    # Lush Mediterranean grapevine & bougainvillea canopy draped over rafters (y=1..10)
    vine_spans = ((2, 10, 8), (9, 19, 9), (18, 29, 8))
    for vx0, vx1, vy_bot in vine_spans:
        _fill(im, vx0, 2, vx1, 6, fg_dk)
        _fill(im, vx0 + 1, 1, vx1 - 1, 5, fg_mid)
        for x in range(vx0 + 1, vx1 - 1, 2):
            _set(im, x, 1, fg_top)
            _set(im, x + 1, 3, fg_hi)
        # Hanging vine tendrils along posts
        _fill(im, vx0 + 1, 6, vx0 + 3, vy_bot, fg_out)
        _set(im, vx0 + 1, 6, fg_hi)
        _set(im, vx0 + 2, 7, fg_mid)

    # Vibrant magenta-pink bougainvillea blossom clusters
    for bx, by, col in (
        (5, 2, pk_top), (6, 3, pk_hi), (7, 2, pk_dk),
        (13, 1, pk_hi), (14, 2, pk_top), (15, 3, rd_hi),
        (22, 2, pk_top), (23, 3, pk_hi), (25, 2, rd_hi),
        (12, 6, pk_hi), (21, 6, pk_top),
    ):
        _set(im, bx, by, col)
    return im


def _make_m044_win_azulejo_balc_2x1() -> Image.Image:
    """32x16 Lisbon/Barcelona blue-and-white azulejo tiled double arched balcony window."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    bl_out, bl_dk, bl_mid, bl_hi, bl_top = rc("blue", 0), rc("blue", 1), rc("blue", 3), rc("blue", 4), rc("blue", 5)
    wh_lo, wh_mid, wh_hi, wh_top = rc("white", 2), rc("white", 4), rc("white", 5), rc("white", 6)
    gl_dk, gl_mid, gl_hi = rc("glass", 1), rc("glass", 3), rc("glass", 5)
    yl_mid, yl_hi = rc("yellow", 3), rc("yellow", 5)
    ir_out, ir_mid = rc("steel", 0), rc("steel", 4)
    rt_mid, rt_hi = rc("rooftile", 3), rc("rooftile", 5)

    # Azulejo ceramic tiled outer rectangular surround (x=1..31, y=0..14)
    _fill(im, 1, 0, 31, 14, bl_out)
    _fill(im, 2, 1, 30, 13, wh_top)
    # Checkerboard blue-and-white Portuguese azulejo tile border pattern
    for x in range(2, 30, 2):
        _set(im, x, 1, bl_hi if (x // 2) % 2 == 0 else bl_mid)
        _set(im, x + 1, 2, bl_mid if (x // 2) % 2 == 0 else wh_hi)
    for y in range(2, 12, 2):
        _set(im, 2, y, bl_hi)
        _set(im, 3, y + 1, bl_mid)
        _set(im, 29, y, bl_hi)
        _set(im, 28, y + 1, bl_mid)
    # Center tiled mullion pilaster (x=14..18)
    _fill(im, 14, 2, 18, 12, wh_hi)
    for y in range(2, 12, 2):
        _set(im, 15, y, bl_hi)
        _set(im, 16, y + 1, bl_mid)

    # Twin arched French balcony glass doors (left x=5..13, right x=19..27)
    for x0, x1 in ((5, 13), (19, 27)):
        _fill(im, x0, 3, x1, 12, bl_out)
        _fill(im, x0 + 1, 2, x1 - 1, 3, bl_out)
        _fill(im, x0 + 1, 3, x1 - 1, 11, gl_dk)
        _fill(im, x0 + 1, 4, x1 - 1, 7, gl_mid)
        _set(im, x0 + 2, 4, gl_hi)
        # Warm lit Mediterranean room lower glass glow
        _fill(im, x0 + 1, 8, x1 - 1, 11, yl_mid)
        _fill(im, x0 + 2, 8, x1 - 2, 10, yl_hi)
        # Crisp white French muntins
        _fill(im, x0 + 3, 3, x0 + 5, 11, wh_top)
        _fill(im, x0 + 1, 7, x1 - 1, 8, wh_hi)

    # Wrought-iron Juliette balcony rail + terracotta cornice sill (y=10..16)
    _fill(im, 1, 10, 31, 11, ir_mid)
    _fill(im, 1, 11, 31, 13, ir_out)
    for rx in range(3, 30, 3):
        _set(im, rx, 11, bl_top)
        _set(im, rx, 12, ir_mid)
    _fill(im, 1, 13, 31, 14, wh_top)
    _fill(im, 1, 14, 31, 15, rt_hi)
    _fill(im, 2, 15, 30, 16, rt_mid)
    return im


def _make_m044_prop_lemon_pot_1x2() -> Image.Image:
    """16x32 Sicilian potted lemon tree in a hand-thrown terracotta amphora urn."""
    im = Image.new("RGBA", (16, 32), TRANSPARENT)
    fg_out, fg_dk, fg_mid, fg_hi, fg_top = (
        rc("foliage", 0), rc("foliage", 2), rc("foliage", 3), rc("foliage", 4), rc("foliage", 6)
    )
    gr_hi = rc("green", 4)
    yl_mid, yl_hi, yl_top = rc("yellow", 3), rc("yellow", 4), rc("yellow", 5)
    wd_dk, wd_mid, wd_hi = rc("wood", 1), rc("wood", 3), rc("wood", 5)
    rt_out, rt_dk, rt_mid, rt_hi, rt_top = (
        rc("rooftile", 0), rc("rooftile", 2), rc("rooftile", 3), rc("rooftile", 4), rc("rooftile", 5)
    )
    st_dk = rc("stone", 1)

    # Rounded Mediterranean citrus crown (y=2..17, x=2..14)
    cx, cy = 7.5, 9.5
    for y in range(2, 18):
        for x in range(2, 14):
            dx = (x - cx) / 5.8
            dy = (y - cy) / 7.2
            r2 = dx * dx + dy * dy
            if r2 <= 1.0:
                if r2 > 0.78:
                    col = fg_out
                elif y < 7 and x < 9:
                    col = fg_top if (x + y) % 2 == 0 else fg_hi
                elif y < 12:
                    col = fg_hi if x < 8 else fg_mid
                else:
                    col = fg_mid if x < 7 else fg_dk
                _set(im, x, y, col)
    # Leaf texture sparkle
    for lx, ly in ((4, 6), (6, 4), (9, 6), (5, 11), (10, 10)):
        _set(im, lx, ly, gr_hi)

    # Bright Sicilian golden lemons nestled in foliage
    for bx, by in ((5, 6), (10, 7), (4, 11), (8, 12), (11, 12), (7, 8)):
        _set(im, bx, by, yl_top)
        _set(im, bx + 1, by, yl_hi)
        _set(im, bx, by + 1, yl_mid)

    # Slender woody citrus trunk (y=17..22, x=7..9)
    _fill(im, 7, 17, 9, 23, wd_dk)
    _fill(im, 7, 17, 8, 22, wd_hi)
    _set(im, 8, 19, wd_mid)

    # Hand-thrown Sicilian terracotta urn/planter (y=21..32, x=3..13)
    # Rolled rim (y=21..23)
    _fill(im, 3, 21, 13, 24, rt_out)
    _fill(im, 4, 21, 12, 22, rt_top)
    _fill(im, 4, 22, 12, 23, rt_hi)
    # Tapered amphora body (y=24..30)
    _fill(im, 4, 24, 12, 29, rt_out)
    _fill(im, 5, 24, 11, 29, rt_mid)
    _fill(im, 5, 24, 7, 29, rt_hi)
    _fill(im, 9, 24, 11, 29, rt_dk)
    # Cream/blue decorative band around terracotta urn
    _fill(im, 5, 25, 11, 26, rc("cream", 5))
    _set(im, 6, 25, rc("blue", 4))
    _set(im, 9, 25, rc("blue", 4))
    # Pedestal foot + grounded shadow (y=29..32)
    _fill(im, 4, 29, 12, 31, rt_out)
    _fill(im, 5, 29, 11, 30, rt_hi)
    _fill(im, 3, 31, 13, 32, st_dk)
    return im


def _make_m044_sign_trattoria_2x1() -> Image.Image:
    """32x16 Mediterranean wrought-iron & ceramic plaque signboard with warm brass lanterns."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    ir_out, ir_dk, ir_mid = rc("steel", 0), rc("steel", 1), rc("steel", 3)
    rt_dk, rt_mid, rt_hi = rc("rooftile", 1), rc("rooftile", 3), rc("rooftile", 5)
    cr_mid, cr_hi, cr_top = rc("cream", 3), rc("cream", 5), rc("cream", 6)
    gd_mid, gd_hi, gd_top = rc("yellow", 2), rc("yellow", 4), rc("yellow", 5)
    rd_mid, rd_hi = rc("red", 2), rc("red", 4)
    fg_mid = rc("foliage", 4)

    # Ornate wrought-iron top scroll crest (y=0..3, x=11..21)
    _fill(im, 13, 0, 19, 2, ir_out)
    _fill(im, 14, 1, 18, 2, gd_hi)
    _fill(im, 10, 2, 22, 3, ir_dk)
    _set(im, 11, 1, ir_mid)
    _set(im, 20, 1, ir_mid)

    # Twin glowing brass wall lanterns flanking plaque (x=1..4, x=28..31)
    for lx in (1, 28):
        _fill(im, lx, 3, lx + 3, 12, ir_out)
        _fill(im, lx + 1, 5, lx + 2, 10, gd_top)
        _set(im, lx + 1, 4, gd_mid)
        _set(im, lx + 1, 10, rt_hi)
    # Iron horizontal mounting arms connecting lanterns to plaque
    _fill(im, 3, 5, 29, 6, ir_out)
    _fill(im, 3, 10, 29, 11, ir_out)

    # Ceramic cream & terracotta signboard plaque (x=4..28, y=3..14)
    _fill(im, 4, 3, 28, 14, ir_out)
    _fill(im, 5, 4, 27, 13, rt_mid)
    _fill(im, 6, 5, 26, 12, cr_top)
    # Decorative corner olive/wine dots
    _set(im, 6, 5, fg_mid)
    _set(im, 25, 5, fg_mid)
    _set(im, 6, 11, rd_hi)
    _set(im, 25, 11, rd_hi)
    # Crisp crimson/espresso calligraphy lettering strokes (y=6..10)
    for lx in (8, 11, 14, 17, 20, 22):
        _fill(im, lx, 6, lx + 2, 10, rd_mid)
        _set(im, lx, 6, rd_hi)
    _fill(im, 9, 8, 23, 9, rt_dk)
    _fill(im, 7, 11, 25, 12, cr_mid)

    # Lower iron frame & subtle cast shadow (y=13..16)
    _fill(im, 5, 13, 27, 14, ir_mid)
    _fill(im, 6, 14, 26, 15, ir_dk)
    _fill(im, 8, 15, 24, 16, ir_out)
    return im


def _make_m044_win_venetian_loggia_2x1() -> Image.Image:
    """32x16 Venetian Gothic marble trefoil triple-arch palazzo loggia window."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_dk, st_mid, st_hi = rc("stone", 0), rc("stone", 2), rc("stone", 4), rc("stone", 6)
    cr_mid, cr_hi, cr_top = rc("cream", 4), rc("cream", 5), rc("cream", 6)
    wh_top = rc("white", 6)
    gl_out, gl_dk, gl_mid, gl_hi = rc("glass", 0), rc("glass", 1), rc("glass", 3), rc("glass", 5)
    gd_hi = rc("yellow", 4)
    rd_dk = rc("red", 1)

    # Carved Istrian white-marble rectangular loggia frame (x=1..31, y=0..15)
    _fill(im, 1, 0, 31, 15, st_out)
    _fill(im, 2, 1, 30, 14, cr_hi)
    _fill(im, 2, 1, 30, 2, wh_top)

    # Pierced Venetian quatrefoil tracery frieze along upper spandrel (y=2..5)
    _fill(im, 3, 2, 29, 5, st_dk)
    for qx in (6, 12, 19, 25):
        _fill(im, qx - 1, 2, qx + 2, 5, cr_top)
        _set(im, qx, 3, gl_out)
        _set(im, qx, 2, wh_top)

    # Three pointed Venetian Gothic loggia bays (x=3..11, 12..20, 21..29)
    for bx0, bx1 in ((3, 11), (12, 20), (21, 29)):
        _fill(im, bx0, 5, bx1, 13, gl_dk)
        _fill(im, bx0 + 1, 5, bx1 - 1, 12, gl_mid)
        # Warm velvet/gold palazzo interior depth behind arched mullions
        _fill(im, bx0 + 2, 9, bx1 - 2, 12, rd_dk)
        _set(im, bx0 + 3, 10, gd_hi)
        _set(im, bx0 + 2, 6, gl_hi)
        # Carved marble pointed trefoil cusp corners at top of each arch
        _set(im, bx0, 5, cr_top)
        _set(im, bx1 - 1, 5, cr_top)
        _set(im, bx0, 6, cr_mid)
        _set(im, bx1 - 1, 6, cr_mid)

    # Slender Istrian marble colonnettes with capitals separating bays (x=11, x=20)
    for cx in (11, 20):
        _fill(im, cx, 4, cx + 1, 13, wh_top)
        _fill(im, cx - 1, 5, cx + 2, 6, cr_top)  # carved Gothic capital
        _set(im, cx, 12, st_mid)

    # Carved marble balustrade & projecting sill (y=12..16)
    _fill(im, 2, 12, 30, 13, wh_top)
    for rx in range(3, 29, 2):
        _set(im, rx, 13, st_dk)
        _set(im, rx + 1, 13, cr_hi)
    _fill(im, 1, 14, 31, 15, st_hi)
    _fill(im, 2, 15, 30, 16, st_dk)
    return im


def build_bespoke_parts() -> list[str]:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    parts: dict[str, Image.Image] = {
        "m044_crown_aegean_dome_2x2": _make_m044_crown_aegean_dome_2x2(),
        "m044_prop_pergola_vine_2x1": _make_m044_prop_pergola_vine_2x1(),
        "m044_win_azulejo_balc_2x1": _make_m044_win_azulejo_balc_2x1(),
        "m044_prop_lemon_pot_1x2": _make_m044_prop_lemon_pot_1x2(),
        "m044_sign_trattoria_2x1": _make_m044_sign_trattoria_2x1(),
        "m044_win_venetian_loggia_2x1": _make_m044_win_venetian_loggia_2x1(),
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
# 20 Distinct Mediterranean Villas, Cafes & Piazza Buildings
# ---------------------------------------------------------------------------

def build_20_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = [
        # 1. Tuscan Terracotta-Roof Ochre Villa (9x7)
        {
            "id": "m044_tuscan_ochre_villa",
            "nameKo": "토스카나 테라코타 지붕 황토 빌라",
            "nameEn": "Tuscan Terracotta-Roof Ochre Villa",
            "category": "residential",
            "style": "eu-med-tuscan",
            "interior": "house",
            "width": 9,
            "height": 7,
            "tags": ["italy", "tuscany", "villa", "terracotta", "ochre", "이탈리아", "토스카나", "빌라", "지중해"],
            "doorEvents": [{"x": 2, "y": 6, "w": 2, "h": 1}],
            "stamps": [
                # Main Tuscan villa wing (x=0..5, y=1..6)
                *sloped_roof("eu_roof_terra", 0, 1, 6, rows=2),
                st("eu_prop_chimney_pots", 1, 2),
                *wall_block("eu_wall_ochre", 0, 3, 7, 6),
                # Attached stone-base Tuscan belvedere tower (x=6..8, y=0..6)
                *sloped_roof("eu_roof_terra", 6, 0, 3, rows=2),
                *wall_block("eu_wall_ochre", 6, 2, 7, 3),
                # Shuttered & arched Tuscan windows + flowerboxes + potted lemon urns
                st("eu_win_shutter", 1, 3),
                st("eu_win_shutter", 4, 3),
                st("eu_win_arched", 7, 2),
                st("eu_prop_flowerbox_1x1", 1, 4),
                st("eu_prop_flowerbox_1x1", 4, 4),
                st("eu_win_arched", 7, 4),
                st("m044_prop_pergola_vine_2x1", 2, 5),
                st("m044_prop_lemon_pot_1x2", 0, 5),
                st("m044_prop_lemon_pot_1x2", 8, 5),
                st("eu_door_haussmann_2x1", 2, 6),
                st("eu_win_casement_lit", 4, 6),
                st("eu_win_casement_lit", 7, 6),
            ],
        },

        # 2. Roman Corner Trattoria & Wine Bar (8x7)
        {
            "id": "m044_roman_trattoria",
            "nameKo": "로마 코너 트라토리아·와인바",
            "nameEn": "Roman Corner Trattoria & Wine Bar",
            "category": "commercial",
            "style": "eu-med-roman",
            "interior": "restaurant",
            "width": 8,
            "height": 7,
            "tags": ["italy", "rome", "trattoria", "wine-bar", "restaurant", "로마", "트라토리아", "와인바", "식당"],
            "doorEvents": [{"x": 2, "y": 6, "w": 2, "h": 1}],
            "stamps": [
                # Main corner ochre trattoria block (x=0..5, y=0..6)
                *sloped_roof("eu_roof_terra", 0, 0, 6, rows=2),
                st("eu_prop_chimney_pots", 4, 1),
                *wall_block("eu_wall_ochre", 0, 2, 7, 6),
                # Lower corner wine-bar terrace annex (x=6..7, y=2..6)
                flat_deck("eu_deck_terra", 6, 2, 2, 2),
                *wall_block("eu_wall_haussmann", 6, 4, 7, 2),
                # Upper residential shuttered windows & French balcony
                st("eu_win_shutter", 1, 2),
                st("eu_win_french_balc", 3, 2),
                st("eu_win_shutter", 4, 2),
                st("eu_win_casement_lit", 1, 4),
                st("m044_sign_trattoria_2x1", 2, 4),
                st("eu_win_casement_lit", 4, 4),
                st("eu_win_arched", 6, 4),
                # Street-level bistro awnings & arched trattoria entrance
                st("eu_awning_bistro_2x1", 2, 5),
                st("eu_awning_cafe_2x1", 4, 5),
                st("m044_prop_lemon_pot_1x2", 0, 5),
                st("eu_door_pub_2x1", 2, 6),
                st("eu_win_shop_2x1", 4, 6),
                st("eu_win_casement_lit", 6, 6),
            ],
        },

        # 3. Italian Gelateria with Teal Awning (7x6)
        {
            "id": "m044_italian_gelateria",
            "nameKo": "이탈리아 틸 어닝 젤라테리아",
            "nameEn": "Italian Gelateria with Teal Awning",
            "category": "commercial",
            "style": "eu-med-italian",
            "interior": "cafe",
            "width": 7,
            "height": 6,
            "tags": ["italy", "gelateria", "gelato", "cafe", "teal-awning", "이탈리아", "젤라테리아", "젤라또", "카페"],
            "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
            "stamps": [
                *sloped_roof("eu_roof_terra", 0, 0, 7, rows=2),
                st("eu_prop_chimney_pots", 5, 1),
                *wall_block("eu_wall_med", 0, 2, 6, 7),
                st("eu_win_shutter", 1, 2),
                st("eu_win_french_balc", 3, 2),
                st("eu_win_shutter", 5, 2),
                st("m044_sign_trattoria_2x1", 2, 3),
                st("eu_prop_flowerbox_1x1", 5, 3),
                # Signature teal-and-white gelato awnings spanning storefront
                st("eu_awning_gelato_2x1", 1, 4),
                st("eu_awning_gelato_2x1", 4, 4),
                st("eu_door_glass_2x1", 1, 5),
                st("eu_win_shop_2x1", 4, 5),
            ],
        },

        # 4. Spanish Tapas Tavern (8x6)
        {
            "id": "m044_spanish_tapas_tavern",
            "nameKo": "스페인 타파스 타번",
            "nameEn": "Spanish Tapas Tavern",
            "category": "commercial",
            "style": "eu-med-spanish",
            "interior": "tavern",
            "width": 8,
            "height": 6,
            "tags": ["spain", "madrid", "seville", "tapas", "tavern", "스페인", "타파스", "타번", "주점"],
            "doorEvents": [{"x": 3, "y": 5, "w": 2, "h": 1}],
            "stamps": [
                *sloped_roof("eu_roof_red", 0, 0, 8, rows=2),
                st("eu_prop_chimney_pots", 1, 1),
                st("eu_prop_chimney_pots", 6, 1),
                *wall_block("eu_wall_victorian", 0, 2, 6, 8),
                # Castilian wrought-iron French balconies & warm casements
                st("eu_win_french_balc", 1, 2),
                st("eu_win_arched", 3, 2),
                st("eu_win_arched", 4, 2),
                st("eu_win_french_balc", 6, 2),
                st("m044_sign_trattoria_2x1", 3, 3),
                st("eu_prop_flowerbox_1x1", 1, 3),
                st("eu_prop_flowerbox_1x1", 6, 3),
                st("eu_awning_bistro_2x1", 1, 4),
                st("eu_awning_bistro_2x1", 5, 4),
                st("eu_win_shop_2x1", 1, 5),
                st("eu_door_pub_2x1", 3, 5),
                st("eu_win_shop_2x1", 5, 5),
            ],
        },

        # 5. Barcelona Modernist Corner Apartment (10x9)
        {
            "id": "m044_barcelona_modernist_apt",
            "nameKo": "바르셀로나 모더니즘 코너 아파트",
            "nameEn": "Barcelona Modernist Corner Apartment",
            "category": "residential",
            "style": "eu-med-catalan",
            "interior": "apartment",
            "width": 10,
            "height": 9,
            "tags": ["spain", "barcelona", "modernisme", "eixample", "apartment", "바르셀로나", "모더니즘", "아파트"],
            "doorEvents": [{"x": 4, "y": 8, "w": 2, "h": 1}],
            "stamps": [
                # Central Catalan Modernisme crowned corner pavilion (x=2..7, y=0..8)
                flat_deck("eu_deck_terra", 2, 0, 6, 2),
                st("eu_prop_cupola_2x2", 4, 0),
                *wall_block("eu_wall_haussmann", 2, 2, 9, 6),
                # Flanking Eixample balcony wings (x=0..1, x=8..9, y=1..8)
                flat_deck("eu_deck_terra", 0, 1, 2, 2),
                *wall_block("eu_wall_ochre", 0, 3, 9, 2),
                flat_deck("eu_deck_terra", 8, 1, 2, 2),
                *wall_block("eu_wall_ochre", 8, 3, 9, 2),
                # Expressive azulejo tile balconies & sculptural Venetian/Gothic triple loggias
                st("eu_win_arched", 2, 2),
                st("m044_win_azulejo_balc_2x1", 4, 2),
                st("eu_win_arched", 7, 2),
                st("eu_win_french_balc", 1, 3),
                st("eu_win_french_balc", 8, 3),
                st("eu_win_arched", 2, 4),
                st("m044_win_venetian_loggia_2x1", 4, 4),
                st("eu_win_arched", 7, 4),
                st("eu_win_arched", 1, 5),
                st("eu_win_arched", 8, 5),
                st("eu_win_french_balc", 2, 6),
                st("m044_win_azulejo_balc_2x1", 4, 6),
                st("eu_win_french_balc", 7, 6),
                st("eu_awning_cafe_2x1", 1, 7),
                st("eu_awning_cafe_2x1", 7, 7),
                st("m044_prop_lemon_pot_1x2", 0, 7),
                st("m044_prop_lemon_pot_1x2", 9, 7),
                st("eu_win_shop_2x1", 1, 8),
                st("eu_door_haussmann_2x1", 4, 8),
                st("eu_win_shop_2x1", 7, 8),
            ],
        },

        # 6. Greek Whitewashed Blue-Shutter House (6x6)
        {
            "id": "m044_greek_whitewashed_house",
            "nameKo": "그리스 화이트워시 파란덧창 주택",
            "nameEn": "Greek Whitewashed Blue-Shutter House",
            "category": "residential",
            "style": "eu-med-greek",
            "interior": "house",
            "width": 6,
            "height": 6,
            "tags": ["greece", "cyclades", "whitewashed", "blue-shutter", "house", "그리스", "에게해", "주택"],
            "doorEvents": [{"x": 2, "y": 5, "w": 1, "h": 1}],
            "stamps": [
                # Flat sun-bleached Aegean roof deck crowned with iconic cobalt dome
                flat_deck("gl_deck_sand", 0, 0, 6, 2),
                st("m044_crown_aegean_dome_2x2", 2, 0),
                *wall_block("gl_wall_civic_white", 0, 2, 6, 6),
                st("eu_win_shutter", 1, 2),
                st("eu_win_shutter", 4, 2),
                st("eu_prop_flowerbox_1x1", 1, 3),
                st("eu_prop_flowerbox_1x1", 4, 3),
                st("gl_awning_blue_2x1", 2, 4),
                st("m044_prop_lemon_pot_1x2", 0, 4),
                st("eu_door_med_1x1", 2, 5),
                st("eu_win_shutter", 4, 5),
            ],
        },

        # 7. Santorini Sun-Terrace Boutique Hotel (10x8)
        {
            "id": "m044_santorini_boutique_hotel",
            "nameKo": "산토리니 선테라스 부티크 호텔",
            "nameEn": "Santorini Sun-Terrace Boutique Hotel",
            "category": "commercial",
            "style": "eu-med-santorini",
            "interior": "hotel",
            "width": 10,
            "height": 8,
            "tags": ["greece", "santorini", "boutique-hotel", "sun-terrace", "aegean", "산토리니", "부티크호텔", "테라스"],
            "doorEvents": [{"x": 4, "y": 7, "w": 2, "h": 1}],
            "stamps": [
                # Stepped Cycladic cliffside volumes: left & right domed pavilions + central sun terrace
                flat_deck("gl_deck_sand", 0, 0, 3, 2),
                st("m044_crown_aegean_dome_2x2", 0, 0),
                *wall_block("gl_wall_civic_white", 0, 2, 8, 3),
                flat_deck("gl_deck_sand", 7, 0, 3, 2),
                st("m044_crown_aegean_dome_2x2", 8, 0),
                *wall_block("gl_wall_civic_white", 7, 2, 8, 3),
                # Central lower sun-terrace lounge with vine pergola (x=3..6, y=2..7)
                flat_deck("gl_deck_sand", 3, 2, 4, 2),
                st("m044_prop_pergola_vine_2x1", 4, 2),
                *wall_block("eu_wall_med", 3, 4, 8, 4),
                # Blue shutters, arched caldera suite windows & cobalt awnings
                st("eu_win_shutter", 1, 2),
                st("eu_win_shutter", 8, 2),
                st("eu_win_arched", 1, 4),
                st("eu_win_arched", 4, 4),
                st("eu_win_arched", 5, 4),
                st("eu_win_arched", 8, 4),
                st("eu_prop_flowerbox_1x1", 1, 5),
                st("eu_prop_flowerbox_1x1", 8, 5),
                st("gl_awning_blue_2x1", 4, 6),
                st("m044_prop_lemon_pot_1x2", 0, 6),
                st("m044_prop_lemon_pot_1x2", 9, 6),
                st("eu_win_shutter", 1, 7),
                st("eu_door_glass_2x1", 4, 7),
                st("eu_win_shutter", 8, 7),
            ],
        },

        # 8. Lisbon Tiled-Facade Townhouse (7x8)
        {
            "id": "m044_lisbon_azulejo_townhouse",
            "nameKo": "리스본 아줄레주 타일 타운하우스",
            "nameEn": "Lisbon Tiled-Facade Townhouse",
            "category": "residential",
            "style": "eu-med-lisbon",
            "interior": "apartment",
            "width": 7,
            "height": 8,
            "tags": ["portugal", "lisbon", "azulejo", "townhouse", "tiles", "리스본", "아줄레주", "타운하우스"],
            "doorEvents": [{"x": 1, "y": 7, "w": 1, "h": 1}],
            "stamps": [
                *sloped_roof("eu_roof_terra", 0, 0, 7, rows=2),
                st("eu_prop_chimney_pots", 5, 1),
                *wall_block("eu_wall_med", 0, 2, 8, 7),
                # Rhythmic Lisbon azulejo ceramic balcony windows stacked across 3 stories
                st("m044_win_azulejo_balc_2x1", 1, 2),
                st("m044_win_azulejo_balc_2x1", 4, 2),
                st("m044_win_azulejo_balc_2x1", 1, 4),
                st("m044_win_azulejo_balc_2x1", 4, 4),
                st("eu_prop_flowerbox_1x1", 2, 5),
                st("eu_prop_flowerbox_1x1", 5, 5),
                st("gl_awning_blue_2x1", 3, 6),
                st("eu_door_med_1x1", 1, 7),
                st("eu_win_shop_2x1", 3, 7),
                st("eu_win_casement_lit", 5, 7),
            ],
        },

        # 9. Sicilian Lemon-Courtyard Home (8x6)
        {
            "id": "m044_sicilian_lemon_home",
            "nameKo": "시칠리아 레몬 중정 주택",
            "nameEn": "Sicilian Lemon-Courtyard Home",
            "category": "residential",
            "style": "eu-med-sicilian",
            "interior": "house",
            "width": 8,
            "height": 6,
            "tags": ["italy", "sicily", "lemon", "courtyard", "villa", "시칠리아", "레몬", "중정", "주택"],
            "doorEvents": [{"x": 3, "y": 5, "w": 2, "h": 1}],
            "stamps": [
                # Twin pitched terracotta pavilions (x=0..2, x=5..7) framing sunny pergola court (x=3..4)
                *sloped_roof("eu_roof_terra", 0, 0, 3, rows=2),
                *wall_block("gl_wall_sandstone", 0, 2, 6, 3),
                *sloped_roof("eu_roof_terra", 5, 0, 3, rows=2),
                *wall_block("gl_wall_sandstone", 5, 2, 6, 3),
                flat_deck("eu_deck_terra", 3, 1, 2, 2),
                st("m044_prop_pergola_vine_2x1", 3, 1),
                *wall_block("eu_wall_ochre", 3, 3, 6, 2),
                # Warm shuttered windows, vine trellis & potted Sicilian lemon trees
                st("eu_win_shutter", 1, 2),
                st("eu_win_shutter", 6, 2),
                st("eu_win_arched", 3, 3),
                st("eu_win_arched", 4, 3),
                st("m044_prop_lemon_pot_1x2", 0, 4),
                st("m044_prop_lemon_pot_1x2", 2, 4),
                st("m044_prop_lemon_pot_1x2", 5, 4),
                st("m044_prop_lemon_pot_1x2", 7, 4),
                st("eu_win_casement_lit", 1, 5),
                st("gl_door_souq_2x1", 3, 5),
                st("eu_win_casement_lit", 6, 5),
            ],
        },

        # 10. Neapolitan Pizzeria Corner Block (8x7)
        {
            "id": "m044_neapolitan_pizzeria",
            "nameKo": "나폴리 화덕 피제리아 코너",
            "nameEn": "Neapolitan Pizzeria Corner Block",
            "category": "commercial",
            "style": "eu-med-naples",
            "interior": "restaurant",
            "width": 8,
            "height": 7,
            "tags": ["italy", "naples", "pizzeria", "pizza", "corner-shop", "나폴리", "피제리아", "화덕피자", "식당"],
            "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}],
            "stamps": [
                # Classic terracotta tiled Naples roof with wood-fired oven chimney pots
                *sloped_roof("eu_roof_red", 0, 0, 8, rows=2),
                st("eu_prop_chimney_pots", 1, 1),
                st("eu_prop_chimney_pots", 2, 1),
                st("eu_prop_chimney_pots", 6, 1),
                *wall_block("eu_wall_ochre", 0, 2, 5, 8, bottom_gf=False),
                *wall_block("eu_wall_victorian", 0, 5, 7, 8),
                # Upper residential shuttered apartments above pizzeria
                st("eu_win_shutter", 1, 2),
                st("eu_win_french_balc", 3, 2),
                st("eu_win_french_balc", 4, 2),
                st("eu_win_shutter", 6, 2),
                st("eu_prop_flowerbox_1x1", 1, 3),
                st("eu_prop_flowerbox_1x1", 6, 3),
                st("eu_win_casement_lit", 1, 4),
                st("m044_sign_trattoria_2x1", 3, 4),
                st("eu_win_casement_lit", 6, 4),
                # Red-and-white striped pizzeria awnings & corner dining windows
                st("eu_awning_bistro_2x1", 1, 5),
                st("eu_awning_bistro_2x1", 4, 5),
                st("eu_door_pub_2x1", 1, 6),
                st("eu_win_shop_2x1", 4, 6),
                st("eu_win_casement_lit", 6, 6),
            ],
        },

        # 11. Venetian Canal-Front Palazzo (10x9)
        {
            "id": "m044_venetian_canal_palazzo",
            "nameKo": "베네치아 운하변 고딕 팔라초",
            "nameEn": "Venetian Canal-Front Palazzo",
            "category": "residential",
            "style": "eu-med-venetian",
            "interior": "mansion",
            "width": 10,
            "height": 9,
            "tags": ["italy", "venice", "palazzo", "canal", "gothic", "베네치아", "팔라초", "운하", "저택"],
            "doorEvents": [{"x": 4, "y": 8, "w": 2, "h": 1}],
            "stamps": [
                # Classic Venetian low-pitched terracotta hip roof + rooftop altana deck
                *sloped_roof("eu_roof_terra", 0, 0, 10, rows=2),
                st("eu_prop_chimney_pots", 1, 1),
                st("eu_prop_chimney_pots", 8, 1),
                st("eu_prop_skylight_2x1", 4, 1),
                # Upper ochre plaster piano nobile over Istrian stone watergate base
                *wall_block("eu_wall_ochre", 0, 2, 7, 10, bottom_gf=False),
                *wall_block("eu_wall_haussmann", 0, 7, 9, 10),
                # Iconic Venetian Gothic triple-arch loggias centered on 3F & 2F
                st("eu_win_arched", 1, 2),
                st("m044_win_venetian_loggia_2x1", 3, 2),
                st("m044_win_venetian_loggia_2x1", 5, 2),
                st("eu_win_arched", 8, 2),
                st("eu_win_french_balc", 1, 4),
                st("m044_win_venetian_loggia_2x1", 3, 4),
                st("m044_win_venetian_loggia_2x1", 5, 4),
                st("eu_win_french_balc", 8, 4),
                st("eu_win_arched", 1, 6),
                st("eu_win_arched", 3, 6),
                st("eu_win_arched", 6, 6),
                st("eu_win_arched", 8, 6),
                # Ground-floor watergate archway & canal lanterns
                st("m044_prop_lemon_pot_1x2", 0, 7),
                st("m044_prop_lemon_pot_1x2", 9, 7),
                st("eu_win_arched", 2, 8),
                st("eu_door_haussmann_2x1", 4, 8),
                st("eu_win_arched", 7, 8),
            ],
        },

        # 12. Andalusian Patio Townhouse (9x7)
        {
            "id": "m044_andalusian_patio_house",
            "nameKo": "안달루시아 파티오 타운하우스",
            "nameEn": "Andalusian Patio Townhouse",
            "category": "residential",
            "style": "eu-med-andalusian",
            "interior": "house",
            "width": 9,
            "height": 7,
            "tags": ["spain", "andalusia", "seville", "cordoba", "patio", "moorish", "안달루시아", "파티오", "주택"],
            "doorEvents": [{"x": 3, "y": 6, "w": 2, "h": 1}],
            "stamps": [
                # Whitewashed Andalusian main volume (x=0..5, y=0..6) + sun-terrace patio wing (x=6..8, y=2..6)
                *sloped_roof("gl_roof_terra", 0, 0, 6, rows=2),
                st("eu_prop_chimney_pots", 1, 1),
                *wall_block("eu_wall_med", 0, 2, 7, 6),
                flat_deck("eu_deck_terra", 6, 2, 3, 2),
                st("m044_prop_pergola_vine_2x1", 6, 2),
                *wall_block("gl_wall_sandstone", 6, 4, 7, 3),
                # Moorish mashrabiya latticework, azulejo balcony & lush courtyard flowerboxes
                st("gl_win_mashrabiya", 1, 2),
                st("m044_win_azulejo_balc_2x1", 3, 2),
                st("eu_prop_flowerbox_1x1", 1, 3),
                st("gl_win_arched", 1, 4),
                st("gl_win_arched", 3, 4),
                st("gl_win_mashrabiya", 7, 4),
                st("eu_prop_flowerbox_1x1", 4, 4),
                st("m044_prop_lemon_pot_1x2", 0, 5),
                st("m044_prop_lemon_pot_1x2", 8, 5),
                st("eu_win_casement_lit", 1, 6),
                st("gl_door_souq_2x1", 3, 6),
                st("gl_win_arched", 7, 6),
            ],
        },

        # 13. Mediterranean Olive-Oil & Deli Shop (6x6)
        {
            "id": "m044_med_olive_deli",
            "nameKo": "지중해 올리브오일·델리 상점",
            "nameEn": "Mediterranean Olive-Oil & Deli Shop",
            "category": "commercial",
            "style": "eu-med-deli",
            "interior": "shop",
            "width": 6,
            "height": 6,
            "tags": ["mediterranean", "olive-oil", "deli", "grocery", "market", "올리브오일", "델리", "식료품점"],
            "doorEvents": [{"x": 1, "y": 5, "w": 1, "h": 1}],
            "stamps": [
                *sloped_roof("gl_roof_terra", 0, 0, 6, rows=2),
                st("eu_prop_chimney_pots", 4, 1),
                *wall_block("gl_wall_sandstone", 0, 2, 6, 6),
                st("eu_win_shutter", 1, 2),
                st("eu_win_shutter", 4, 2),
                st("m044_sign_trattoria_2x1", 2, 3),
                st("eu_awning_cafe_2x1", 1, 4),
                st("eu_awning_cafe_2x1", 3, 4),
                st("m044_prop_lemon_pot_1x2", 0, 4),
                st("m044_prop_lemon_pot_1x2", 5, 4),
                st("eu_door_med_1x1", 1, 5),
                st("eu_win_shop_2x1", 3, 5),
            ],
        },

        # 14. Coastal Seafood Osteria (9x6)
        {
            "id": "m044_coastal_seafood_osteria",
            "nameKo": "지중해 해안 해산물 오스테리아",
            "nameEn": "Coastal Seafood Osteria",
            "category": "commercial",
            "style": "eu-med-coastal",
            "interior": "restaurant",
            "width": 9,
            "height": 6,
            "tags": ["mediterranean", "coastal", "seafood", "osteria", "amalfi", "해산물", "오스테리아", "식당"],
            "doorEvents": [{"x": 3, "y": 5, "w": 2, "h": 1}],
            "stamps": [
                # Coastal teal-tiled roof wing (x=0..5, y=0..5) + open vine-pergola sea terrace (x=6..8, y=1..5)
                *sloped_roof("gl_roof_teal", 0, 0, 6, rows=2),
                st("eu_prop_chimney_pots", 1, 1),
                *wall_block("gl_wall_civic_white", 0, 2, 6, 6),
                flat_deck("gl_deck_sand", 6, 1, 3, 2),
                st("m044_prop_pergola_vine_2x1", 6, 1),
                *wall_block("eu_wall_med", 6, 3, 6, 3),
                # Coastal shuttered windows, seaside signage & blue/teal awnings
                st("eu_win_shutter", 1, 2),
                st("m044_sign_trattoria_2x1", 2, 2),
                st("eu_win_shutter", 4, 2),
                st("eu_win_arched", 7, 3),
                st("eu_awning_gelato_2x1", 1, 4),
                st("gl_awning_blue_2x1", 3, 4),
                st("eu_awning_gelato_2x1", 6, 4),
                st("m044_prop_lemon_pot_1x2", 0, 4),
                st("eu_win_shop_2x1", 1, 5),
                st("eu_door_glass_2x1", 3, 5),
                st("eu_win_shop_2x1", 6, 5),
            ],
        },

        # 15. Hilltop Stone-and-Stucco Cottage (5x5)
        {
            "id": "m044_hilltop_stone_cottage",
            "nameKo": "언덕 위 석조·스터코 코티지",
            "nameEn": "Hilltop Stone-and-Stucco Cottage",
            "category": "residential",
            "style": "eu-med-hilltop",
            "interior": "house",
            "width": 5,
            "height": 5,
            "tags": ["mediterranean", "hilltop", "cottage", "stone", "provence", "언덕", "코티지", "석조주택"],
            "doorEvents": [{"x": 2, "y": 4, "w": 1, "h": 1}],
            "stamps": [
                *sloped_roof("eu_roof_terra", 0, 0, 5, rows=2),
                st("eu_prop_chimney_pots", 3, 1),
                *wall_block("gl_wall_sandstone", 0, 2, 5, 5),
                st("eu_win_shutter", 1, 2),
                st("eu_win_shutter", 3, 2),
                st("eu_prop_flowerbox_1x1", 1, 3),
                st("eu_prop_flowerbox_1x1", 3, 3),
                st("m044_prop_lemon_pot_1x2", 0, 3),
                st("eu_door_med_1x1", 2, 4),
                st("eu_win_casement_lit", 3, 4),
            ],
        },

        # 16. Piazza Espresso Bar (6x5)
        {
            "id": "m044_piazza_espresso_bar",
            "nameKo": "피아짜 에스프레소 바",
            "nameEn": "Piazza Espresso Bar",
            "category": "commercial",
            "style": "eu-med-piazza",
            "interior": "cafe",
            "width": 6,
            "height": 5,
            "tags": ["italy", "piazza", "espresso", "coffee", "bar", "cafe", "광장", "에스프레소바", "카페"],
            "doorEvents": [{"x": 2, "y": 4, "w": 2, "h": 1}],
            "stamps": [
                # Flat terracotta piazza roof terrace shaded by vine pergola
                flat_deck("eu_deck_terra", 0, 0, 6, 2),
                st("m044_prop_pergola_vine_2x1", 2, 0),
                *wall_block("eu_wall_haussmann", 0, 2, 5, 6),
                st("eu_win_arched", 1, 2),
                st("m044_sign_trattoria_2x1", 2, 2),
                st("eu_win_arched", 4, 2),
                st("eu_awning_cafe_2x1", 1, 3),
                st("eu_awning_cafe_2x1", 3, 3),
                st("m044_prop_lemon_pot_1x2", 0, 3),
                st("m044_prop_lemon_pot_1x2", 5, 3),
                st("eu_win_casement_lit", 1, 4),
                st("eu_door_glass_2x1", 2, 4),
                st("eu_win_casement_lit", 4, 4),
            ],
        },

        # 17. Boutique Ceramics Studio (7x6)
        {
            "id": "m044_ceramics_studio",
            "nameKo": "지중해 도자기 부티크 아틀리에",
            "nameEn": "Boutique Ceramics Studio",
            "category": "commercial",
            "style": "eu-med-artisan",
            "interior": "shop",
            "width": 7,
            "height": 6,
            "tags": ["mediterranean", "ceramics", "majolica", "azulejo", "boutique", "studio", "도자기", "공방", "아틀리에"],
            "doorEvents": [{"x": 2, "y": 5, "w": 1, "h": 1}],
            "stamps": [
                *sloped_roof("eu_roof_terra", 0, 0, 7, rows=2),
                st("eu_prop_skylight_2x1", 2, 1),
                *wall_block("eu_wall_med", 0, 2, 6, 7),
                # Showpiece ceramic azulejo balcony windows + kiln flowerboxes
                st("m044_win_azulejo_balc_2x1", 1, 2),
                st("m044_win_azulejo_balc_2x1", 4, 2),
                st("eu_prop_flowerbox_1x1", 1, 3),
                st("eu_prop_flowerbox_1x1", 5, 3),
                st("eu_awning_gelato_2x1", 1, 4),
                st("gl_awning_blue_2x1", 4, 4),
                st("m044_prop_lemon_pot_1x2", 0, 4),
                st("eu_door_med_1x1", 2, 5),
                st("eu_win_shop_2x1", 4, 5),
            ],
        },

        # 18. Terracotta Apartment Block (10x9)
        {
            "id": "m044_terracotta_apt_block",
            "nameKo": "지중해 테라코타 아파트 블록",
            "nameEn": "Terracotta Apartment Block",
            "category": "residential",
            "style": "eu-med-residential",
            "interior": "apartment",
            "width": 10,
            "height": 9,
            "tags": ["mediterranean", "italy", "spain", "terracotta", "apartment", "block", "테라코타", "아파트", "연립주택"],
            "doorEvents": [
                {"x": 2, "y": 8, "w": 2, "h": 1},
                {"x": 6, "y": 8, "w": 2, "h": 1},
            ],
            "stamps": [
                # Twin stepped Mediterranean apartment blocks sharing a terracotta roofline
                *sloped_roof("eu_roof_terra", 0, 0, 5, rows=2),
                st("eu_prop_chimney_pots", 1, 1),
                *wall_block("eu_wall_ochre", 0, 2, 9, 5),
                *sloped_roof("eu_roof_red", 5, 1, 5, rows=2),
                st("eu_prop_chimney_pots", 8, 2),
                *wall_block("eu_wall_victorian", 5, 3, 9, 5),
                # Left ochre block windows & flowerboxes
                st("eu_win_shutter", 1, 2),
                st("eu_win_french_balc", 3, 2),
                st("eu_win_shutter", 1, 4),
                st("eu_win_french_balc", 3, 4),
                st("eu_prop_flowerbox_1x1", 1, 5),
                st("eu_win_casement_lit", 1, 6),
                st("eu_win_casement_lit", 3, 6),
                st("eu_awning_cafe_2x1", 2, 7),
                st("eu_door_haussmann_2x1", 2, 8),
                # Right terracotta-brick block windows & balconies
                st("eu_win_french_balc", 6, 3),
                st("eu_win_shutter", 8, 3),
                st("eu_win_french_balc", 6, 5),
                st("eu_win_shutter", 8, 5),
                st("eu_prop_flowerbox_1x1", 8, 6),
                st("eu_awning_bistro_2x1", 6, 7),
                st("eu_door_haussmann_2x1", 6, 8),
                st("eu_win_casement_lit", 8, 8),
            ],
        },

        # 19. Sunlit Rooftop-Terrace Hotel (11x9)
        {
            "id": "m044_rooftop_terrace_hotel",
            "nameKo": "지중해 루프탑 테라스 호텔",
            "nameEn": "Sunlit Rooftop-Terrace Hotel",
            "category": "commercial",
            "style": "eu-med-hotel",
            "interior": "hotel",
            "width": 11,
            "height": 9,
            "tags": ["mediterranean", "hotel", "rooftop-terrace", "pergola", "resort", "루프탑호텔", "테라스", "리조트"],
            "doorEvents": [
                {"x": 3, "y": 8, "w": 2, "h": 1},
                {"x": 6, "y": 8, "w": 2, "h": 1},
            ],
            "stamps": [
                # Twin ochre tower wings (x=0..2, x=8..10, y=0..8) framing recessed rooftop pergola deck (x=3..7, y=1..8)
                *sloped_roof("eu_roof_terra", 0, 0, 3, rows=2),
                *wall_block("eu_wall_ochre", 0, 2, 7, 3, bottom_gf=False),
                *sloped_roof("eu_roof_terra", 8, 0, 3, rows=2),
                *wall_block("eu_wall_ochre", 8, 2, 7, 3, bottom_gf=False),
                flat_deck("eu_deck_terra", 3, 1, 5, 2),
                st("m044_prop_pergola_vine_2x1", 3, 1),
                st("m044_prop_pergola_vine_2x1", 6, 1),
                *wall_block("eu_wall_med", 3, 3, 7, 5, bottom_gf=False),
                # Full-width rusticated limestone ground arcade (y=7..8)
                *wall_block("eu_wall_haussmann", 0, 7, 9, 11),
                # Mirror-symmetric suite loggias, shuttered balconies & twin hotel portals
                st("eu_win_shutter", 1, 2),
                st("eu_win_shutter", 9, 2),
                st("m044_win_venetian_loggia_2x1", 3, 3),
                st("m044_win_venetian_loggia_2x1", 6, 3),
                st("eu_win_french_balc", 1, 4),
                st("eu_win_french_balc", 9, 4),
                st("m044_win_azulejo_balc_2x1", 3, 5),
                st("m044_win_azulejo_balc_2x1", 6, 5),
                st("eu_win_casement_lit", 1, 6),
                st("eu_win_casement_lit", 9, 6),
                st("eu_awning_gelato_2x1", 1, 7),
                st("eu_awning_cafe_2x1", 3, 7),
                st("eu_awning_cafe_2x1", 6, 7),
                st("eu_awning_gelato_2x1", 8, 7),
                st("m044_prop_lemon_pot_1x2", 0, 7),
                st("m044_prop_lemon_pot_1x2", 10, 7),
                st("eu_win_shop_2x1", 1, 8),
                st("eu_door_glass_2x1", 3, 8),
                st("eu_win_arched", 5, 8),
                st("eu_door_glass_2x1", 6, 8),
                st("eu_win_shop_2x1", 8, 8),
            ],
        },

        # 20. Grand Mediterranean Piazza Palazzo (12x10)
        {
            "id": "m044_grand_piazza_palazzo",
            "nameKo": "그랜드 지중해 피아짜 팔라초",
            "nameEn": "Grand Mediterranean Piazza Palazzo",
            "category": "cultural",
            "style": "eu-med-palazzo",
            "interior": "palace",
            "width": 12,
            "height": 10,
            "tags": ["mediterranean", "italy", "piazza", "palazzo", "landmark", "civic", "피아짜", "팔라초", "랜드마크"],
            "doorEvents": [
                {"x": 3, "y": 9, "w": 2, "h": 1},
                {"x": 7, "y": 9, "w": 2, "h": 1},
            ],
            "stamps": [
                # Central monumental palazzo pavilion (x=3..8, y=0..9) crowned with piazza clock & dome
                flat_deck("eu_deck_terra", 3, 0, 6, 2),
                st("eu_prop_clock_2x2", 5, 0),
                st("eu_prop_chimney_pots", 3, 1),
                st("eu_prop_chimney_pots", 8, 1),
                *wall_block("eu_wall_ochre", 3, 2, 8, 6, bottom_gf=False),
                # Twin symmetrical terracotta sloped wings (x=0..2 and x=9..11, y=2..9)
                *sloped_roof("eu_roof_terra", 0, 2, 3, rows=2),
                *wall_block("eu_wall_ochre", 0, 4, 8, 3, bottom_gf=False),
                *sloped_roof("eu_roof_terra", 9, 2, 3, rows=2),
                *wall_block("eu_wall_ochre", 9, 4, 8, 3, bottom_gf=False),
                # Rusticated cream limestone piazza colonnade base across full 12-tile width (y=8..9)
                *wall_block("eu_wall_haussmann", 0, 8, 10, 12),
                # Upper clerestory arched gallery (y=2..3)
                st("eu_win_arched", 4, 2),
                st("eu_win_arched", 5, 2),
                st("eu_win_arched", 6, 2),
                st("eu_win_arched", 7, 2),
                # Piano nobile Venetian marble loggias & side French balconies (y=4..6)
                st("eu_win_french_balc", 1, 4),
                st("m044_win_venetian_loggia_2x1", 4, 4),
                st("m044_win_venetian_loggia_2x1", 6, 4),
                st("eu_win_french_balc", 10, 4),
                st("eu_win_shutter", 1, 6),
                st("m044_win_azulejo_balc_2x1", 4, 6),
                st("m044_win_azulejo_balc_2x1", 6, 6),
                st("eu_win_shutter", 10, 6),
                # Ground-floor piazza colonnade awnings, lemon trees & twin grand arched portals
                st("eu_awning_cafe_2x1", 1, 8),
                st("m044_prop_pergola_vine_2x1", 5, 8),
                st("eu_awning_cafe_2x1", 9, 8),
                st("m044_prop_lemon_pot_1x2", 0, 8),
                st("m044_prop_lemon_pot_1x2", 11, 8),
                st("eu_win_shop_2x1", 1, 9),
                st("eu_door_haussmann_2x1", 3, 9),
                st("eu_win_arched", 5, 9),
                st("eu_win_arched", 6, 9),
                st("eu_door_haussmann_2x1", 7, 9),
                st("eu_win_shop_2x1", 9, 9),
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
