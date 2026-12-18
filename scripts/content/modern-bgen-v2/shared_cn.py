#!/usr/bin/env python3
"""Regional 16px Modular Building Part Library for China (`cn`).

Generates verified 16px modular PNG parts (all prefixed `cn_`) into:
  tiledata/modern-city/global2000/shared_parts/cn/

Strictly adheres to Global Modern 2,000 Catalog gates:
- Locked `fable-city.json` palette (42 ramps, 260 colors): pv=0
- Binary alpha only (0 or 255): av=0
- Zero pure #000000 pixels
- Top-left directional sunlight, material-colored outlines, grounded 3/4 depth
- Writes `parts_index.json` alongside generated PNGs.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from PIL import Image

from building_gen.modern2000_lib import (
    SHARED_PARTS_ROOT,
    TRANSPARENT,
    ModernPartLibrary,
    ramp,
    rc,
    save_modern_part,
    verify_modern_part,
)
from building_gen.modern_art_primitives import (
    _fill,
    _set,
    make_awning_overlay,
    make_door_overlay,
    make_parapet_deck_9slice,
    make_rooftop_prop,
    make_sloped_roof_set,
    make_wall_set,
    make_window_overlay,
)

OUT_DIR: Path = SHARED_PARTS_ROOT / "cn"


# ---------------------------------------------------------------------------
# Chinese regional enhancements on top of modern_art_primitives
# ---------------------------------------------------------------------------

def _enhance_cn_roof(
    tiles: dict[str, Image.Image],
    *,
    style: str,  # "gold" | "grey" | "crimson"
) -> dict[str, Image.Image]:
    """Add authentic Chinese ridge finials (chiwen/upturned ends) and eave wadang end-caps."""
    if style == "gold":
        r_out, r_mid, r_hi = rc("rooftile", 0), rc("rooftile", 4), rc("yellow", 5)
        eave_dot, eave_beam = rc("yellow", 5), rc("red", 2)
    elif style == "grey":
        r_out, r_mid, r_hi = rc("ibushi", 0), rc("stone", 4), rc("stone", 6)
        eave_dot, eave_beam = rc("stone", 5), rc("ibushi", 1)
    else:  # crimson
        r_out, r_mid, r_hi = rc("aka", 0), rc("brick", 4), rc("yellow", 4)
        eave_dot, eave_beam = rc("rooftile", 5), rc("maple", 1)

    # Upturned ridge finials on ridge_l and ridge_r (strictly connected to ridge body)
    rl = tiles["ridge_l"]
    _fill(rl, 1, 0, 5, 2, TRANSPARENT)
    _set(rl, 2, 0, r_out)
    _set(rl, 3, 0, r_out)
    _set(rl, 1, 1, r_out)
    _set(rl, 2, 1, r_hi)
    _set(rl, 3, 1, r_mid)
    _set(rl, 4, 1, r_out)
    _set(rl, 2, 2, r_hi)
    _set(rl, 3, 2, r_hi)
    _set(rl, 4, 2, r_mid)

    rr = tiles["ridge_r"]
    _fill(rr, 11, 0, 15, 2, TRANSPARENT)
    _set(rr, 12, 0, r_out)
    _set(rr, 13, 0, r_out)
    _set(rr, 11, 1, r_out)
    _set(rr, 12, 1, r_hi)
    _set(rr, 13, 1, r_mid)
    _set(rr, 14, 1, r_out)
    _set(rr, 11, 2, r_mid)
    _set(rr, 12, 2, r_hi)
    _set(rr, 13, 2, r_hi)

    # Circular tile end-caps (wadang) + painted underside beam accent on eave tiles
    for k in ("eave_l", "eave_m", "eave_r"):
        ev = tiles[k]
        x0 = 3 if k == "eave_l" else 1
        x1 = 13 if k == "eave_r" else 15
        _fill(ev, x0 - 1 if k != "eave_l" else 2, 14, x1 + 1 if k != "eave_r" else 14, 15, eave_beam)
        for rx in range(x0, x1, 4):
            _set(ev, rx, 13, eave_dot)
            _set(ev, rx + 1, 13, r_mid)
    return tiles


def _enhance_shikumen_walls(tiles: dict[str, Image.Image]) -> dict[str, Image.Image]:
    """Add Shanghai Shikumen alternating grey-brick band & stone corner quoins."""
    st_lo, st_mid, st_hi = rc("stone", 2), rc("stone", 3), rc("stone", 5)
    for k, im in tiles.items():
        is_gf = k.startswith("gf_")
        side = "l" if k.endswith("_l") or k == "l" else ("r" if k.endswith("_r") or k == "r" else "m")
        # Horizontal grey-brick band course (y=6..8) across upper facade
        band_y0 = 5 if is_gf else 6
        for y in range(band_y0, band_y0 + 3):
            for x in range(16):
                if side == "l" and x < 2:
                    continue
                if side == "r" and x >= 14:
                    continue
                if y == band_y0 + 2 or (x + 2) % 8 == 7:
                    _set(im, x, y, st_lo)
                elif y == band_y0:
                    _set(im, x, y, st_hi if x % 4 != 0 else st_mid)
                else:
                    _set(im, x, y, st_mid)
        # Carved stone corner quoins on left/right outer piers
        if side == "l":
            for qy in (2, 3, 9, 10):
                _fill(im, 1, qy, 4, qy + 1, st_hi if qy in (2, 9) else st_mid)
        elif side == "r":
            for qy in (2, 3, 9, 10):
                _fill(im, 12, qy, 15, qy + 1, st_mid if qy in (2, 9) else st_lo)
    return tiles


# ---------------------------------------------------------------------------
# Bespoke Chinese 16px architectural pixel art overlays & props
# ---------------------------------------------------------------------------

def make_cn_win_lattice() -> Image.Image:
    """16x16 bespoke Chinese geometric lattice window grille (`窗棂` / fretwork)."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    f_out = rc("darkwood", 0)
    f_lac = rc("red", 2)
    f_hi = rc("red", 3)
    lat_dk = rc("darkwood", 2)
    lat_md = rc("cedar", 3)
    pan_sh = rc("cream", 3)
    pan_md = rc("cream", 5)
    pan_hi = rc("cream", 6)
    s_hi, s_md, s_lo = rc("stone", 5), rc("stone", 3), rc("stone", 1)

    # Outer carved timber/lacquer frame
    _fill(im, 2, 1, 14, 13, f_out)
    _fill(im, 3, 2, 13, 12, f_lac)
    _fill(im, 3, 2, 13, 3, f_hi)
    # Warm translucent rice-paper panes
    _fill(im, 4, 3, 12, 11, pan_md)
    _fill(im, 4, 3, 12, 4, pan_sh)
    _set(im, 5, 4, pan_hi)
    _set(im, 10, 4, pan_hi)

    # Traditional Chinese symmetrical fretwork (cross + inner key corners)
    _fill(im, 7, 3, 9, 11, lat_dk)
    _fill(im, 4, 6, 12, 8, lat_dk)
    _fill(im, 7, 3, 8, 11, lat_md)
    _fill(im, 4, 6, 12, 7, lat_md)
    # Corner fretwork brackets (回字纹 accents)
    for cx, cy in ((5, 4), (10, 4), (5, 9), (10, 9)):
        _set(im, cx, cy, lat_dk)
    # Center lattice medallion highlight
    _set(im, 7, 6, rc("yellow", 4))
    _set(im, 8, 7, rc("rooftile", 4))

    # Carved grey stone window sill
    _fill(im, 1, 12, 15, 13, s_hi)
    _fill(im, 1, 13, 15, 14, s_md)
    _fill(im, 2, 14, 14, 15, s_lo)
    return im


def make_cn_win_balc() -> Image.Image:
    """16x16 bespoke Hong Kong / Chinese enclosed security-grille balcony cage (`防盗网`)."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    t_out, t_lo, t_md, t_hi = rc("teal", 0), rc("teal", 1), rc("teal", 3), rc("teal", 4)
    st_out, st_lo, st_md, st_hi = rc("steel", 0), rc("steel", 2), rc("steel", 4), rc("steel", 5)
    gl = ramp("glass")

    # Projecting metal rain hood along top
    _fill(im, 1, 1, 15, 2, t_out)
    _fill(im, 1, 2, 15, 3, t_hi)
    _fill(im, 1, 3, 15, 4, t_lo)

    # Recessed sliding glass panes behind cage
    _fill(im, 2, 4, 14, 12, st_out)
    _fill(im, 3, 4, 13, 11, gl[2])
    _fill(im, 3, 4, 13, 6, gl[1])
    # Subtle warm interior curtain + glass specular streak
    _fill(im, 10, 5, 13, 11, rc("cream", 3))
    _set(im, 4, 8, gl[5])
    _set(im, 5, 7, gl[5])
    _set(im, 7, 6, gl[4])

    # Projecting outer security grille cage (vertical bars + safety rails)
    _fill(im, 1, 4, 2, 13, st_out)
    _fill(im, 14, 4, 15, 13, st_out)
    for bx in (3, 6, 9, 12):
        _fill(im, bx, 4, bx + 1, 12, st_hi)
    _fill(im, 2, 7, 14, 8, st_md)
    _fill(im, 2, 10, 14, 11, st_hi)

    # Concrete / tiled balcony ledge & drop shadow
    _fill(im, 1, 11, 15, 12, rc("concrete", 5))
    _fill(im, 1, 12, 15, 14, t_md)
    _fill(im, 1, 14, 15, 15, t_out)
    return im


def make_cn_door_crimson_2x1() -> Image.Image:
    """32x16 bespoke Chinese double red lacquered wooden portal with brass studs (`朱漆大门`)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_lo, st_md, st_hi = rc("stone", 0), rc("stone", 1), rc("stone", 3), rc("stone", 5)
    dw_out = rc("darkwood", 0)
    r_out, r_lo, r_md, r_hi = rc("red", 0), rc("red", 1), rc("red", 2), rc("red", 3)
    r_spec = rc("red", 4)
    g_lo, g_hi = rc("rooftile", 4), rc("yellow", 5)

    # Projecting carved wooden lintel + imperial painted frieze
    _fill(im, 1, 0, 31, 1, dw_out)
    _fill(im, 1, 1, 31, 2, r_spec)
    _fill(im, 2, 2, 30, 3, rc("teal", 3))
    for gx in range(4, 29, 4):
        _set(im, gx, 2, g_hi)
    _fill(im, 1, 3, 31, 4, dw_out)

    # Stone jamb pilasters flanking the portal
    _fill(im, 2, 4, 5, 15, st_out)
    _fill(im, 3, 4, 5, 14, st_md)
    _fill(im, 3, 4, 4, 14, st_hi)
    _fill(im, 27, 4, 30, 15, st_out)
    _fill(im, 27, 4, 29, 14, st_md)
    _fill(im, 28, 4, 29, 14, st_lo)

    # Double crimson lacquered wooden leaves
    _fill(im, 5, 4, 27, 14, r_md)
    _fill(im, 5, 4, 27, 5, r_out)
    _fill(im, 6, 5, 7, 14, r_hi)
    _fill(im, 17, 5, 18, 14, r_hi)
    # Center vertical meeting stile
    _fill(im, 15, 4, 17, 14, r_out)

    # Traditional brass door studs (`门钉`) in neat 3x3 rows on each leaf
    for sy in (6, 8, 12):
        for sx in (7, 10, 13, 18, 21, 24):
            _set(im, sx, sy, g_hi)
            if sy == 12:
                _set(im, sx, sy + 1, r_lo)

    # Twin gilded brass lion-ring knockers (`铺首`)
    for kx in (12, 18):
        _fill(im, kx, 9, kx + 2, 11, g_lo)
        _set(im, kx, 9, g_hi)
        _set(im, kx + 1, 10, g_hi)

    # Flush granite threshold doorstep (bottom row y=14..15)
    _fill(im, 1, 14, 31, 15, st_hi)
    _fill(im, 1, 15, 31, 16, st_out)
    return im


def make_cn_door_shikumen_2x1() -> Image.Image:
    """32x16 bespoke Shanghai Shikumen (`石库门`) stone-framed arched doorway."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_lo, st_md, st_hi, st_top = (
        rc("stone", 0), rc("stone", 1), rc("stone", 3), rc("stone", 5), rc("stone", 6)
    )
    dw_out, dw_lo, dw_md, dw_hi = rc("darkwood", 0), rc("darkwood", 1), rc("darkwood", 2), rc("darkwood", 3)
    brass = rc("yellow", 4)

    # Carved granite pediment / lintel crown + central keystone
    _fill(im, 2, 1, 30, 5, st_out)
    _fill(im, 3, 2, 29, 4, st_md)
    _fill(im, 3, 1, 29, 2, st_hi)
    # Raised keystone emblem at center top
    _fill(im, 13, 0, 19, 4, st_out)
    _fill(im, 14, 1, 18, 4, st_top)
    _fill(im, 15, 2, 17, 3, st_md)

    # Rusticated granite jamb piers
    _fill(im, 2, 4, 6, 15, st_out)
    _fill(im, 3, 4, 6, 14, st_md)
    _fill(im, 3, 4, 4, 14, st_hi)
    _fill(im, 26, 4, 30, 15, st_out)
    _fill(im, 26, 4, 29, 14, st_md)
    for cy in (7, 10, 13):
        _fill(im, 3, cy, 6, cy + 1, st_lo)
        _fill(im, 26, cy, 29, cy + 1, st_lo)

    # Recessed arched stone transom + dark-lacquered double doors
    _fill(im, 6, 4, 26, 14, dw_out)
    _fill(im, 7, 6, 25, 14, dw_md)
    # Carved stone spandrel corners framing the arch
    _fill(im, 6, 4, 9, 6, st_hi)
    _set(im, 6, 6, st_md)
    _fill(im, 23, 4, 26, 6, st_md)
    _set(im, 25, 6, st_lo)
    # Fanlight radial stone ribs in arch transom
    _fill(im, 9, 4, 23, 6, rc("kuro", 2))
    for rx in (11, 15, 16, 20):
        _set(im, rx, 5, st_hi)

    # Recessed wood door panels + vertical center seam + twin brass knockers
    _fill(im, 8, 7, 14, 13, dw_hi)
    _fill(im, 9, 8, 13, 12, dw_lo)
    _fill(im, 18, 7, 24, 13, dw_hi)
    _fill(im, 19, 8, 23, 12, dw_lo)
    _fill(im, 15, 6, 17, 14, dw_out)
    _set(im, 13, 10, brass)
    _set(im, 18, 10, brass)

    # Flush granite threshold doorstep
    _fill(im, 1, 14, 31, 15, st_top)
    _fill(im, 1, 15, 31, 16, st_out)
    return im


def make_cn_sign_gold_red_2x1() -> Image.Image:
    """32x16 bespoke classic Chinese red & gold horizontal plaque signboard (`金字招牌`)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    m_out = rc("maple", 0)
    r_dk, r_md = rc("red", 1), rc("red", 2)
    g_lo, g_md, g_hi = rc("rooftile", 4), rc("yellow", 4), rc("yellow", 5)
    st_out, st_hi = rc("steel", 0), rc("steel", 4)

    # Top mounting brackets connected into frame
    _fill(im, 6, 1, 8, 3, st_out)
    _set(im, 6, 1, st_hi)
    _fill(im, 24, 1, 26, 3, st_out)
    _set(im, 24, 1, st_hi)

    # Ornate gilded frame + deep crimson plaque face
    _fill(im, 1, 2, 31, 14, m_out)
    _fill(im, 2, 3, 30, 13, g_md)
    _fill(im, 2, 3, 30, 4, g_hi)
    _fill(im, 2, 12, 30, 13, g_lo)
    _fill(im, 3, 4, 29, 12, r_md)
    _fill(im, 3, 4, 29, 5, r_dk)

    # Decorative golden corner frets
    for cx, cy in ((3, 4), (28, 4), (3, 11), (28, 11)):
        _set(im, cx, cy, g_hi)

    # Four calligraphic gold glyph blocks (crisp stroke rhythm)
    glyph_xs = (5, 11, 17, 23)
    for idx, gx in enumerate(glyph_xs):
        _fill(im, gx, 6, gx + 4, 7, g_hi)
        _fill(im, gx + 1, 6, gx + 3, 10, g_md)
        if idx % 2 == 0:
            _fill(im, gx, 9, gx + 4, 10, g_hi)
            _set(im, gx + 1, 7, r_md)
        else:
            _set(im, gx, 8, g_hi)
            _set(im, gx + 3, 8, g_hi)
            _fill(im, gx + 1, 10, gx + 3, 11, g_hi)

    # Subtle drop shadow below plaque
    _fill(im, 2, 14, 30, 15, rc("ink", 1))
    return im


def make_cn_sign_neon_hk_1x2() -> Image.Image:
    """16x32 bespoke Hong Kong projecting vertical neon signboard (magenta/gold/cyan)."""
    im = Image.new("RGBA", (16, 32), TRANSPARENT)
    st_out, st_md, st_hi = rc("steel", 0), rc("steel", 3), rc("steel", 5)
    nv_out, nv_bg = rc("navy", 0), rc("navy", 1)
    pk_hi, pk_md = rc("pink", 5), rc("red", 4)
    gd_hi, gd_md = rc("yellow", 5), rc("orange", 4)
    cy_hi = rc("teal", 5)

    # Steel wall-mount brackets on left edge (connected into sign frame)
    for by in (5, 23):
        _fill(im, 0, by, 4, by + 3, st_out)
        _fill(im, 0, by + 1, 4, by + 2, st_hi)

    # Vertical neon box housing + glowing neon tube rim
    _fill(im, 3, 1, 15, 31, nv_out)
    _fill(im, 4, 2, 14, 30, pk_md)
    _fill(im, 4, 2, 14, 3, pk_hi)
    _fill(im, 4, 2, 5, 30, pk_hi)
    _fill(im, 5, 3, 13, 29, nv_bg)

    # Stacked glowing golden Chinese neon glyph blocks + cyan dividers
    for idx, gy in enumerate((5, 11, 17, 23)):
        _fill(im, 6, gy, 12, gy + 1, gd_hi)
        _fill(im, 8, gy, 10, gy + 4, gd_md)
        if idx % 2 == 0:
            _fill(im, 6, gy + 2, 12, gy + 3, gd_hi)
            _set(im, 7, gy + 3, gd_hi)
            _set(im, 11, gy + 3, gd_hi)
        else:
            _fill(im, 6, gy + 1, 7, gy + 4, gd_hi)
            _fill(im, 11, gy + 1, 12, gy + 4, gd_hi)
            _fill(im, 7, gy + 3, 11, gy + 4, gd_hi)
        if idx < 3:
            _fill(im, 6, gy + 5, 12, gy + 6, cy_hi)

    # Subtle steel bottom cap
    _fill(im, 5, 29, 13, 30, st_md)
    return im


def make_cn_sign_neon_teal_1x2() -> Image.Image:
    """16x32 bespoke HK/Shanghai jade-teal vertical neon signboard with crimson seal cap (right-mounted)."""
    im = Image.new("RGBA", (16, 32), TRANSPARENT)
    st_out, st_hi = rc("steel", 0), rc("steel", 5)
    t_out, t_bg, t_md, t_hi = rc("teal", 0), rc("teal", 1), rc("teal", 4), rc("teal", 5)
    w_hi, w_md = rc("white", 6), rc("coolwhite", 4)
    r_md, r_hi = rc("red", 3), rc("red", 4)

    # Wall-mount brackets on right edge (pairs cleanly with left-mounted cn_sign_neon_hk_1x2)
    for by in (6, 22):
        _fill(im, 12, by, 16, by + 3, st_out)
        _fill(im, 12, by + 1, 16, by + 2, st_hi)

    # Housing + jade-teal glowing neon border
    _fill(im, 1, 1, 13, 31, t_out)
    _fill(im, 2, 2, 12, 30, t_md)
    _fill(im, 2, 2, 3, 30, t_hi)
    _fill(im, 2, 2, 12, 3, t_hi)
    _fill(im, 3, 3, 11, 29, t_bg)

    # Crimson top seal emblem
    _fill(im, 4, 4, 10, 8, r_md)
    _fill(im, 5, 5, 9, 7, r_hi)
    _set(im, 6, 5, rc("yellow", 5))
    _set(im, 7, 6, rc("yellow", 5))

    # Crisp luminous white vertical glyph motifs
    for idx, gy in enumerate((10, 16, 22)):
        _fill(im, 4, gy, 10, gy + 1, w_hi)
        _fill(im, 6, gy, 8, gy + 4, w_hi)
        if idx == 1:
            _fill(im, 4, gy + 2, 10, gy + 3, w_md)
        else:
            _set(im, 4, gy + 2, w_hi)
            _set(im, 9, gy + 2, w_hi)
            _fill(im, 4, gy + 3, 10, gy + 4, w_md)
    return im


def make_cn_prop_lanterns_2x1() -> Image.Image:
    """32x16 bespoke twin hanging round red Chinese silk lanterns (`大红灯笼`)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    dw_out, dw_md, dw_hi = rc("darkwood", 0), rc("darkwood", 2), rc("cedar", 3)
    r_out, r_lo, r_md, r_hi = rc("red", 0), rc("red", 1), rc("red", 3), rc("red", 4)
    glow = rc("orange", 4)
    g_lo, g_hi = rc("rooftile", 4), rc("yellow", 5)

    # Continuous horizontal hanging rod (ensures 8-connected grounding across both lanterns)
    _fill(im, 1, 1, 31, 3, dw_out)
    _fill(im, 2, 1, 30, 2, dw_hi)
    _fill(im, 2, 2, 30, 3, dw_md)
    _set(im, 1, 1, g_hi)
    _set(im, 30, 1, g_hi)

    for cx in (9, 22):
        # Short brass suspension wire
        _set(im, cx, 3, g_hi)
        # Upper brass collar
        _fill(im, cx - 2, 4, cx + 3, 5, r_out)
        _fill(im, cx - 1, 4, cx + 2, 5, g_hi)

        # Plump round lantern silhouette (y=5..11)
        _fill(im, cx - 3, 5, cx + 4, 12, r_out)
        _fill(im, cx - 4, 6, cx + 5, 11, r_out)

        # Curved glowing red silk body with vertical lantern ribs
        _fill(im, cx - 2, 5, cx + 3, 11, r_md)
        _fill(im, cx - 3, 6, cx + 4, 10, r_md)
        # Bright warm candlelit center
        _fill(im, cx - 1, 6, cx + 2, 10, r_hi)
        _fill(im, cx - 1, 7, cx + 1, 9, glow)
        _set(im, cx, 7, g_hi)
        # Curved silk rib shadows
        for ry in (6, 7, 8, 9):
            _set(im, cx - 2, ry, r_lo)
            _set(im, cx + 2, ry, r_lo)
        _fill(im, cx - 2, 10, cx + 3, 11, r_lo)

        # Lower brass collar + hanging silk tassel
        _fill(im, cx - 1, 11, cx + 2, 12, g_lo)
        _set(im, cx, 11, g_hi)
        _set(im, cx, 12, g_hi)
        _fill(im, cx - 1, 13, cx + 2, 15, r_md)
        _set(im, cx, 13, r_hi)
        _set(im, cx - 1, 14, r_lo)
        _set(im, cx + 1, 14, r_lo)
        _set(im, cx, 15, r_out)
    return im


def make_cn_prop_pavilion_2x2() -> Image.Image:
    """32x32 bespoke rooftop Chinese pavilion crown (`屋顶中式亭`) with upturned gold hip roof."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    rt_out, rt_lo, rt_md = rc("rooftile", 0), rc("rooftile", 3), rc("rooftile", 4)
    y_md, y_hi, y_top = rc("yellow", 3), rc("yellow", 4), rc("yellow", 5)
    t_out, t_md, t_hi = rc("teal", 0), rc("teal", 3), rc("teal", 4)
    r_out, r_lo, r_md, r_hi = rc("red", 0), rc("red", 1), rc("red", 3), rc("red", 4)
    st_out, st_lo, st_md, st_hi, st_top = (
        rc("stone", 0), rc("stone", 2), rc("stone", 4), rc("stone", 5), rc("stone", 6)
    )
    cav = rc("darkwood", 1)

    # 1. Gleaming golden lotus finial spire (y=1..5)
    _fill(im, 15, 1, 17, 6, rt_out)
    _set(im, 15, 1, y_top)
    _fill(im, 14, 3, 18, 5, rt_out)
    _fill(im, 15, 2, 17, 5, y_hi)
    _set(im, 15, 3, y_top)

    # 2. Broad sweeping 3/4 upturned glazed golden hip roof (y=5..17)
    roof_spans = [
        (5, 13, 19),
        (6, 11, 21),
        (7, 9, 23),
        (8, 8, 24),
        (9, 7, 25),
        (10, 6, 26),
        (11, 5, 27),
        (12, 3, 29),
        (13, 2, 30),
        (14, 1, 31),
        (15, 2, 30),
        (16, 3, 29),
    ]
    for y, x0, x1 in roof_spans:
        _fill(im, x0, y, x1, y + 1, rt_out)
        if x1 - x0 > 2:
            for x in range(x0 + 1, x1 - 1):
                # Ribbed glazed golden tiles with top-left highlight
                rib = (x - 16) % 3
                if y <= 7 or (x < 16 and rib == 0):
                    col = y_top if (y + x) % 2 == 0 else y_hi
                elif rib == 0:
                    col = y_hi
                elif rib == 1:
                    col = y_md if x < 18 else rt_md
                else:
                    col = rt_lo
                _set(im, x, y, col)
        # Upturned corner wing tips at y=13..14
        if y == 13:
            _set(im, 1, 13, rt_out)
            _set(im, 2, 13, y_top)
            _set(im, 30, 13, rt_out)
            _set(im, 29, 13, y_hi)

    # Eave fascia highlight & underside shadow
    _fill(im, 3, 15, 29, 16, y_hi)
    _fill(im, 4, 16, 28, 17, rt_out)

    # 3. Imperial jade-teal painted dougong frieze band (y=17..19)
    _fill(im, 5, 17, 27, 19, t_out)
    _fill(im, 6, 17, 26, 19, t_md)
    for bx in range(7, 26, 3):
        _set(im, bx, 17, t_hi)
        _set(im, bx + 1, 18, y_hi)

    # 4. Open shadowed pavilion interior + 4 vermilion lacquered columns (y=19..27)
    _fill(im, 5, 19, 27, 27, r_out)
    _fill(im, 6, 19, 26, 27, cav)
    # Four crimson columns
    for cx in (6, 12, 18, 24):
        _fill(im, cx, 19, cx + 2, 27, r_md)
        _fill(im, cx, 19, cx + 1, 27, r_hi)

    # Traditional crimson & gold lattice railings (between outer bays, open center arch)
    for rx0, rx1 in ((8, 12), (20, 24)):
        _fill(im, rx0, 23, rx1, 24, y_hi)
        _fill(im, rx0, 24, rx1, 27, r_lo)
        for sx in range(rx0, rx1, 2):
            _fill(im, sx, 24, sx + 1, 27, r_hi)

    # 5. Grounded carved stone terrace pedestal + central mini-steps (y=27..31)
    _fill(im, 3, 27, 29, 31, st_out)
    _fill(im, 4, 27, 28, 28, st_top)
    _fill(im, 4, 28, 28, 30, st_md)
    _fill(im, 4, 29, 28, 30, st_lo)
    # Central stone steps
    _fill(im, 13, 27, 19, 31, st_hi)
    _fill(im, 14, 28, 18, 29, st_lo)
    _fill(im, 14, 30, 18, 31, st_lo)
    _fill(im, 3, 30, 29, 31, st_out)
    return im


def make_cn_prop_solar_2x1() -> Image.Image:
    """32x16 bespoke Chinese rooftop solar water heater (`太阳能热水器`)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_lo, st_md, st_hi = rc("steel", 0), rc("steel", 1), rc("steel", 3), rc("steel", 5)
    cw_md, cw_hi, w_top = rc("coolwhite", 3), rc("coolwhite", 5), rc("white", 6)
    b_out, b_dk, b_md, b_hi = rc("blue", 0), rc("blue", 1), rc("blue", 2), rc("blue", 4)
    gl_hi = rc("glass", 5)
    r_acc = rc("red", 3)

    # Grounded steel support legs along bottom (y=12..15)
    for lx in (5, 15, 25):
        _fill(im, lx, 11, lx + 2, 15, st_out)
        _set(im, lx, 12, st_md)
        _set(im, lx, 13, st_md)

    # Tilted vacuum-tube solar collector panel (y=6..13)
    _fill(im, 3, 6, 29, 13, st_out)
    _fill(im, 4, 7, 28, 12, b_dk)
    for tx in range(5, 28, 2):
        _fill(im, tx, 7, tx + 1, 12, b_md)
        _set(im, tx, 7, gl_hi)
        _set(im, tx, 8, b_hi)
    _fill(im, 4, 12, 28, 13, st_lo)

    # Horizontal insulated hot-water drum across top (y=2..7)
    _fill(im, 3, 2, 29, 7, st_out)
    _fill(im, 4, 3, 28, 6, cw_hi)
    _fill(im, 4, 3, 28, 4, w_top)
    _fill(im, 4, 5, 28, 6, cw_md)
    # Iconic Chinese solar heater red/steel end-cap bands
    _fill(im, 5, 3, 7, 6, r_acc)
    _fill(im, 25, 3, 27, 6, r_acc)
    _fill(im, 4, 2, 5, 7, st_hi)
    _fill(im, 27, 2, 28, 7, st_lo)
    return im


def make_cn_prop_arcade_col_1x1() -> Image.Image:
    """16x16 bespoke ground-floor Cantonese/HK Qilou (`骑楼`) arcade pier overlay."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    st_out, st_lo, st_md, st_hi = rc("stone", 0), rc("stone", 1), rc("stone", 3), rc("stone", 5)
    c_lo, c_md, c_hi, c_top = rc("cream", 2), rc("cream", 4), rc("cream", 5), rc("cream", 6)
    t_md, t_hi = rc("teal", 3), rc("teal", 4)

    # Top capital + decorative Cantonese teal frieze band (y=0..3)
    _fill(im, 3, 0, 13, 4, st_out)
    _fill(im, 4, 0, 12, 2, c_top)
    _fill(im, 4, 2, 12, 3, t_md)
    _fill(im, 4, 2, 7, 3, t_hi)

    # Fluted cream plaster arcade pillar shaft (y=4..12)
    _fill(im, 4, 4, 12, 12, st_out)
    _fill(im, 5, 4, 11, 12, c_md)
    _fill(im, 5, 4, 6, 12, c_hi)
    _fill(im, 7, 4, 8, 12, c_lo)   # left flute groove
    _fill(im, 9, 4, 10, 12, c_lo)  # right flute groove
    _fill(im, 10, 4, 11, 12, c_lo)

    # Molded granite pedestal base grounded flush to bottom row (y=12..16)
    _fill(im, 3, 12, 13, 16, st_out)
    _fill(im, 4, 12, 12, 13, st_hi)
    _fill(im, 4, 13, 12, 15, st_md)
    _fill(im, 4, 14, 12, 15, st_lo)
    return im


# ---------------------------------------------------------------------------
# Main generator
# ---------------------------------------------------------------------------

def build_cn_shared_parts(out_dir: Path = OUT_DIR) -> dict[str, Any]:
    out_dir.mkdir(parents=True, exist_ok=True)
    # Clean stale PNGs if re-running
    for old in out_dir.glob("cn_*.png"):
        old.unlink()

    parts: dict[str, tuple[str, Image.Image]] = {}

    def reg(pid: str, family: str, im: Image.Image) -> None:
        assert pid.startswith("cn_"), f"Part ID must start with cn_: {pid}"
        assert pid not in parts, f"Duplicate part ID: {pid}"
        parts[pid] = (family, im)

    # 1. Flat parapet roof decks (9-slice: 10 tiles each)
    deck_specs = [
        ("cn_deck_conc", "concrete", "cream", "concrete", "white"),
        ("cn_deck_tile", "pavement", "brick", "tile", "stone"),
        ("cn_deck_garden", "stone", "stone", "garden", "cream"),
    ]
    for prefix, d_ramp, p_ramp, d_style, t_ramp in deck_specs:
        tiles = make_parapet_deck_9slice(
            d_ramp, p_ramp, deck_style=d_style, parapet_thick=3, trim_ramp=t_ramp
        )
        for suf, im in tiles.items():
            reg(f"{prefix}_{suf}", "decks", im)

    # 2. Sloped 3/4 roofs (10 tiles each) with Chinese ridge & eave craftsmanship
    roof_specs = [
        ("cn_roof_gold", "yellow", "rooftile", "terracotta", "gold"),
        ("cn_roof_grey", "ibushi", "stone", "kawara", "grey"),
        ("cn_roof_crimson", "aka", "brick", "terracotta", "crimson"),
    ]
    for prefix, r_ramp, g_ramp, pat, cn_style in roof_specs:
        tiles = make_sloped_roof_set(r_ramp, g_ramp, pattern=pat)
        tiles = _enhance_cn_roof(tiles, style=cn_style)
        for suf, im in tiles.items():
            reg(f"{prefix}_{suf}", "roofs", im)

    # 3. Wall sets (7 tiles each: l, mA, mB, r, gf_l, gf_m, gf_r)
    wall_specs = [
        ("cn_wall_hutong", "stone", "concrete", "stone_ashlar", "ibushi", False),
        ("cn_wall_shikumen", "brick", "stone", "brick", "stone", True),
        ("cn_wall_tonglau", "cream", "teal", "stucco", "stone", False),
        ("cn_wall_xiaoqu", "coolwhite", "concrete", "tile_grid", "pavement", False),
        ("cn_wall_glass", "blue", "steel", "curtain_glass", "steel", False),
    ]
    for prefix, w_ramp, t_ramp, tex, p_ramp, is_shikumen in wall_specs:
        tiles = make_wall_set(w_ramp, t_ramp, texture=tex, plinth_ramp=p_ramp)
        if is_shikumen:
            tiles = _enhance_shikumen_walls(tiles)
        for suf, im in tiles.items():
            reg(f"{prefix}_{suf}", "walls", im)

    # 4. Windows (7 parts)
    reg("cn_win_lattice", "windows", make_cn_win_lattice())
    reg(
        "cn_win_casement",
        "windows",
        make_window_overlay("steel", "glass", style="casement", sill_ramp="concrete", lit=False),
    )
    reg(
        "cn_win_casement_lit",
        "windows",
        make_window_overlay("steel", "glass", style="casement", sill_ramp="concrete", lit=True),
    )
    reg("cn_win_balc", "windows", make_cn_win_balc())
    reg(
        "cn_win_ribbon",
        "windows",
        make_window_overlay("steel", "glass", style="ribbon", sill_ramp="coolwhite"),
    )
    reg(
        "cn_win_arched",
        "windows",
        make_window_overlay("stone", "glass", style="arched", sill_ramp="cream"),
    )
    reg(
        "cn_win_shop_2x1",
        "windows",
        make_window_overlay("steel", "glass", style="shopfront_2x1", sill_ramp="concrete"),
    )

    # 5. Doors (5 parts)
    reg("cn_door_crimson_2x1", "doors", make_cn_door_crimson_2x1())
    reg("cn_door_shikumen_2x1", "doors", make_cn_door_shikumen_2x1())
    reg(
        "cn_door_shop_2x1",
        "doors",
        make_door_overlay("steel", "glass", width_tiles=2, style="glass_auto", canopy_ramp="red"),
    )
    reg(
        "cn_door_shutter_2x1",
        "doors",
        make_door_overlay("concrete", "steel", width_tiles=2, style="shutter", canopy_ramp="teal"),
    )
    reg(
        "cn_door_apt_1x1",
        "doors",
        make_door_overlay("concrete", "steel", width_tiles=1, style="steel_apt", canopy_ramp="concrete"),
    )

    # 6. Awnings, Signs & Props (12 parts)
    reg(
        "cn_awning_red_2x1",
        "awnings_signs_props",
        make_awning_overlay("red", "cream", width_tiles=2, striped=True),
    )
    reg(
        "cn_awning_teal_2x1",
        "awnings_signs_props",
        make_awning_overlay("teal", "white", width_tiles=2, striped=True),
    )
    reg("cn_sign_gold_red_2x1", "awnings_signs_props", make_cn_sign_gold_red_2x1())
    reg("cn_sign_neon_hk_1x2", "awnings_signs_props", make_cn_sign_neon_hk_1x2())
    reg("cn_sign_neon_teal_1x2", "awnings_signs_props", make_cn_sign_neon_teal_1x2())
    reg("cn_prop_lanterns_2x1", "awnings_signs_props", make_cn_prop_lanterns_2x1())
    reg("cn_prop_pavilion_2x2", "awnings_signs_props", make_cn_prop_pavilion_2x2())
    reg("cn_prop_hvac", "awnings_signs_props", make_rooftop_prop("hvac", "steel", "concrete"))
    reg("cn_prop_tank", "awnings_signs_props", make_rooftop_prop("water_tank", "steel", "coolwhite"))
    reg("cn_prop_solar_2x1", "awnings_signs_props", make_cn_prop_solar_2x1())
    reg("cn_prop_sat_dish", "awnings_signs_props", make_rooftop_prop("sat_dish", "steel", "white"))
    reg("cn_prop_arcade_col_1x1", "awnings_signs_props", make_cn_prop_arcade_col_1x1())

    # Save & verify every part
    role_helper = ModernPartLibrary(regions=[])
    index_entries: list[dict[str, Any]] = []
    families_map: dict[str, list[str]] = {}

    for pid, (family, im) in parts.items():
        out_path = out_dir / f"{pid}.png"
        save_modern_part(im, out_path)
        meta = verify_modern_part(im, pid)
        role = role_helper._infer_role(pid)
        families_map.setdefault(family, []).append(pid)
        index_entries.append({
            "id": pid,
            "file": out_path.name,
            "family": family,
            "role": role,
            "w": meta["w"],
            "h": meta["h"],
            "opaquePx": meta["opaquePx"],
            "dark0Ratio": meta["dark0Ratio"],
        })

    index_doc = {
        "region": "cn",
        "palette": "fable-city.json",
        "count": len(index_entries),
        "families": families_map,
        "parts": index_entries,
    }
    (out_dir / "parts_index.json").write_text(
        json.dumps(index_doc, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    # Sanity-check loading via ModernPartLibrary
    lib = ModernPartLibrary(regions=["cn"])
    missing = [pid for pid in parts if pid not in lib.part_images]
    assert not missing, f"ModernPartLibrary failed to load: {missing}"

    print(
        f"[shared_cn] OK: {len(index_entries)} verified parts written to {out_dir} "
        f"(decks={len(families_map['decks'])}, roofs={len(families_map['roofs'])}, "
        f"walls={len(families_map['walls'])}, windows={len(families_map['windows'])}, "
        f"doors={len(families_map['doors'])}, props={len(families_map['awnings_signs_props'])})"
    )
    return index_doc


if __name__ == "__main__":
    build_cn_shared_parts()
