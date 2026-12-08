#!/usr/bin/env python3
"""Steampunk Shared 16px Modular Building Parts Set B (`shared_sp_b.py`).

Authors 3 Victorian Steampunk districts (41 parts each = 123 parts total):
  1. `clockwork_guild` (`sp_cg_*`) -> tiledata/steampunk-city/bgen1000/shared_parts/clockwork_guild/
  2. `greenhouse_estate` (`sp_ge_*`) -> tiledata/steampunk-city/bgen1000/shared_parts/greenhouse_estate/
  3. `rail_foundry` (`sp_rf_*`) -> tiledata/steampunk-city/bgen1000/shared_parts/rail_foundry/

Strict guarantees:
- Locked `harness/building-gen/palettes/fable-city.json` palette ONLY:
  pv=0, av=0, #000000=0px, multiple of 16px, single 8-connected component per part.
- Cool Victorian antique-bronze (`cha`/`cedar`), oxidized verdigris copper (`midori`/`teal`),
  charcoal slate & wrought-iron (`kuro`/`ibushi`/`kawara`/`steel`), carved pale limestone &
  ivory-slate (`stone`/`coolwhite`/`concrete`/`cream`), crystal conservatory (`glass`),
  botanical foliage (`foliage`/`green`), and foundry soot-brick (`brick`/`pavement`).
- ZERO garish saturated yellow/orange (`yellow` and `orange` ramps strictly 0px!).
- Verified 2-layer `LayeredTileAtlas` + `ModernPartLibrary` assembly compatibility.

Run:
    PYTHONPATH=harness/building-gen python3 scripts/content/steampunk-bgen-1000/shared_sp_b.py
"""
from __future__ import annotations

import argparse
import json
from collections import deque
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw

from building_gen.combinator import LayeredTileAtlas
from building_gen.modern2000_lib import (
    RAMPS_RGBA,
    REPO,
    TRANSPARENT,
    ModernPartLibrary,
    make_pavement_tile,
    ramp,
    rc,
    save_modern_part,
    verify_modern_part,
)
from building_gen.modern_art_primitives import (
    _fill,
    _set,
    make_sloped_roof_set,
    make_wall_set,
)

SP_SHARED_ROOT = REPO / "tiledata/steampunk-city/bgen1000/shared_parts"

# Strictly forbid saturated yellow/orange ramps (Rule 1: ZERO garish saturated yellow!)
FORBIDDEN_RGB: set[tuple[int, int, int]] = set()
for _bad_ramp in ("yellow", "orange"):
    for _rgba in RAMPS_RGBA[_bad_ramp]:
        FORBIDDEN_RGB.add(_rgba[:3])


def _check_single_component(im: Image.Image, pid: str) -> None:
    """Verify opaque pixels form a single 8-connected component (no floating pixels)."""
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
    assert comps == 1, f"{pid}: expected 1 8-connected component, found {comps} (floating pixels)"


def _check_no_garish_yellow(im: Image.Image, pid: str) -> None:
    """Ensure zero pixels come from garish saturated yellow/orange ramps."""
    arr = np.asarray(im.convert("RGBA"))
    mask = arr[:, :, 3] == 255
    if not mask.any():
        return
    uniq = set(map(tuple, arr[mask, :3].tolist()))
    bad = uniq & FORBIDDEN_RGB
    assert not bad, f"{pid}: forbidden saturated yellow/orange RGB detected: {list(bad)[:4]}"


# ===========================================================================
# DISTRICT 1: CLOCKWORK GUILD (`clockwork_guild`, prefix `sp_cg_`, 41 parts)
# Carved pale limestone & antique bronze masonry, oxidized verdigris copper
# roofs, ornate rose-gear & clockface windows, grand arched guildhall doors,
# bronze frieze signs, rooftop observatory domes & clock spires.
# ===========================================================================


def _build_cg_roofs() -> list[tuple[str, Image.Image, str, str, str]]:
    out: list[tuple[str, Image.Image, str, str, str]] = []
    # Oxidized verdigris copper standing-seam mansard roof with antique-bronze cresting
    tiles = make_sloped_roof_set("midori", "cha", pattern="mansard")
    bz_out, bz_lo, bz_mid, bz_hi = rc("cha", 1), rc("cha", 3), rc("cha", 5), rc("cha", 7)
    tl_mid, tl_hi = rc("teal", 3), rc("teal", 5)
    md_out, md_hi = rc("midori", 0), rc("midori", 6)

    # Ornate antique-bronze gear-scroll ridge finials on ridge_l / ridge_r / ridge_m
    rl = tiles["ridge_l"]
    _fill(rl, 1, 2, 6, 7, md_out)
    _fill(rl, 2, 2, 5, 6, bz_mid)
    _set(rl, 2, 2, bz_hi)
    _set(rl, 3, 3, bz_hi)
    _set(rl, 4, 5, bz_lo)

    rr = tiles["ridge_r"]
    _fill(rr, 10, 2, 15, 7, md_out)
    _fill(rr, 11, 2, 14, 6, bz_mid)
    _set(rr, 12, 2, bz_hi)
    _set(rr, 13, 5, bz_lo)

    rm = tiles["ridge_m"]
    for cx in (3, 11):
        _fill(rm, cx, 2, cx + 2, 6, bz_mid)
        _set(rm, cx, 2, bz_hi)
        _set(rm, cx + 1, 5, bz_lo)

    # Verdigris teal patina streaks + riveted bronze seam battens on slope_mB
    smb = tiles["slope_mB"]
    for sx in (1, 7, 13):
        _set(smb, sx, 3, bz_hi)
        _set(smb, sx, 10, bz_mid)
        if sx + 2 < 16:
            _set(smb, sx + 2, 5, tl_hi)
            _set(smb, sx + 2, 6, tl_mid)
            _set(smb, sx + 2, 11, md_hi)

    # Antique-bronze eave brackets & verdigris drip trim along eaves
    for key in ("eave_l", "eave_m", "eave_r"):
        im = tiles[key]
        x0 = 3 if key == "eave_l" else 1
        x1 = 13 if key == "eave_r" else 15
        for bx in range(x0, x1, 4):
            _set(im, bx, 12, tl_hi)
            _set(im, bx, 13, bz_hi)
            _set(im, bx + 1, 13, bz_mid)
            _set(im, bx, 14, bz_out)

    for suf, im in tiles.items():
        out.append((
            f"sp_cg_roof_verdigris_{suf}",
            im,
            "structural",
            "roof",
            "Clockwork Guild oxidized verdigris copper & antique-bronze sloped roof",
        ))
    return out


def _build_cg_walls() -> list[tuple[str, Image.Image, str, str, str]]:
    out: list[tuple[str, Image.Image, str, str, str]] = []

    # Wall A: Carved pale limestone ashlar with antique-bronze cornice & pilaster quoins
    lime = make_wall_set("stone", "cha", texture="stone_ashlar", plinth_ramp="ibushi")
    st_hi, st_lo = rc("stone", 6), rc("stone", 2)
    cr_hi = rc("cream", 5)
    bz_lo, bz_mid, bz_hi = rc("cha", 2), rc("cha", 5), rc("cha", 6)

    for k in ("l", "gf_l"):
        im = lime[k]
        max_y = 10 if k.startswith("gf") else 14
        for qy in (2, 7, 12):
            if qy + 2 <= max_y:
                _fill(im, 1, qy, 4, qy + 2, cr_hi)
                _set(im, 1, qy, st_hi)
                _fill(im, 1, qy + 2, 4, qy + 3, st_lo)
    for k in ("r", "gf_r"):
        im = lime[k]
        max_y = 10 if k.startswith("gf") else 14
        for qy in (2, 7, 12):
            if qy + 2 <= max_y:
                _fill(im, 12, qy, 15, qy + 2, rc("stone", 5))
                _fill(im, 12, qy + 2, 15, qy + 3, st_lo)
    # Bronze stringcourse & recessed horological rosette medallion on mB
    for k, im in lime.items():
        x0 = 2 if k.endswith("_l") else 0
        x1 = 14 if k.endswith("_r") else 16
        _fill(im, x0, 0, x1, 1, bz_hi)
        _fill(im, x0, 1, x1, 2, bz_lo)
    mb = lime["mB"]
    _fill(mb, 6, 6, 10, 10, st_lo)
    _fill(mb, 7, 7, 9, 9, bz_mid)
    _set(mb, 7, 7, bz_hi)
    for suf, im in lime.items():
        out.append((
            f"sp_cg_wall_limestone_{suf}",
            im,
            "structural",
            "wall",
            "Carved pale limestone guild masonry wall with antique-bronze trim",
        ))

    # Wall B: Charcoal-slate (ibushi) & riveted antique-bronze (cha) paneled guild wall
    brz = make_wall_set("ibushi", "cha", texture="concrete_panel", plinth_ramp="kuro")
    ib_lo, ib_mid, ib_hi = rc("ibushi", 2), rc("ibushi", 4), rc("ibushi", 6)
    md_pat = rc("midori", 4)
    for k, im in brz.items():
        is_gf = k.startswith("gf_")
        y_end = 11 if is_gf else 15
        x0 = 2 if k.endswith("_l") else 0
        x1 = 14 if k.endswith("_r") else 16
        # Antique-bronze cornice & vertical riveted pilaster rib at x=7..8
        _fill(im, x0, 0, x1, 1, bz_hi)
        _fill(im, x0, 1, x1, 2, bz_lo)
        _fill(im, 7, 2, 9, y_end, bz_lo)
        _fill(im, 7, 2, 8, y_end, bz_mid)
        for ry in range(3, y_end - 1, 4):
            _set(im, 7, ry, bz_hi)
            if x0 <= 2:
                _set(im, 2, ry, ib_hi)
            if x1 >= 14:
                _set(im, 13, ry, ib_lo)
        if k == "mB":
            # Subtle verdigris patina bleed around bronze panel rivets
            _set(im, 6, 5, md_pat)
            _set(im, 9, 9, md_pat)
            _fill(im, 2, 5, 6, 10, ib_mid)
            _fill(im, 10, 5, 14, 10, ib_mid)
    for suf, im in brz.items():
        out.append((
            f"sp_cg_wall_bronze_{suf}",
            im,
            "structural",
            "wall",
            "Charcoal-slate & riveted antique-bronze guild pilaster wall",
        ))

    return out


def _make_cg_win_rose_gear() -> Image.Image:
    """16x16 circular rose-gear oculus window in antique bronze & pale limestone."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    st_out, st_mid, st_hi = rc("stone", 0), rc("stone", 4), rc("stone", 6)
    bz_out, bz_lo, bz_mid, bz_hi = rc("cha", 1), rc("cha", 3), rc("cha", 5), rc("cha", 7)
    gl_dk, gl_mid, gl_hi = rc("glass", 1), rc("glass", 3), rc("glass", 6)

    # Outer carved stone bezel + 8 projecting gear teeth (all 8-connected!)
    _fill(im, 4, 2, 12, 13, st_out)
    _fill(im, 3, 3, 13, 12, st_out)
    _fill(im, 2, 5, 14, 10, st_out)
    # Cardinal & diagonal gear cogs
    _fill(im, 7, 1, 9, 3, bz_mid)
    _set(im, 7, 1, bz_hi)
    _fill(im, 1, 7, 3, 9, bz_mid)
    _set(im, 1, 7, bz_hi)
    _fill(im, 13, 7, 15, 9, bz_lo)
    # Bronze ring bezel
    _fill(im, 4, 3, 12, 12, bz_mid)
    _fill(im, 3, 4, 13, 11, bz_mid)
    _fill(im, 4, 3, 11, 4, bz_hi)
    _fill(im, 3, 4, 4, 10, bz_hi)
    # Deep cool glass interior circle
    _fill(im, 5, 4, 11, 11, gl_mid)
    _fill(im, 4, 5, 12, 10, gl_mid)
    _fill(im, 5, 4, 11, 6, gl_dk)
    # Bronze gear spokes + central hub
    _fill(im, 7, 4, 9, 11, bz_lo)
    _fill(im, 4, 7, 12, 8, bz_lo)
    _fill(im, 7, 6, 9, 9, bz_hi)
    _set(im, 8, 7, bz_out)
    _set(im, 5, 9, gl_hi)
    _set(im, 10, 5, gl_hi)
    # Carved limestone corbel sill (y=12..14)
    _fill(im, 3, 12, 13, 13, st_hi)
    _fill(im, 4, 13, 12, 14, st_mid)
    _fill(im, 5, 14, 11, 15, st_out)
    return im


def _make_cg_win_clockface() -> Image.Image:
    """16x16 parchment-ivory astronomical clockface window in antique-bronze ring."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    bz_out, bz_lo, bz_mid, bz_hi = rc("cha", 0), rc("cha", 3), rc("cha", 5), rc("cha", 7)
    cr_lo, cr_mid, cr_hi = rc("cream", 3), rc("cream", 5), rc("cream", 6)
    ku_dk = rc("kuro", 0)
    md_hi = rc("midori", 5)

    # Outer bronze & verdigris circular housing
    _fill(im, 4, 1, 12, 14, bz_out)
    _fill(im, 2, 3, 14, 12, bz_out)
    _fill(im, 3, 2, 13, 13, bz_mid)
    _fill(im, 4, 2, 12, 3, bz_hi)
    _set(im, 3, 3, md_hi)
    _set(im, 12, 3, md_hi)

    # Parchment ivory dial (x=4..12, y=3..11)
    _fill(im, 4, 3, 12, 11, cr_mid)
    _fill(im, 5, 4, 11, 10, cr_hi)
    _fill(im, 4, 10, 12, 11, cr_lo)

    # Cardinal ticks + hands at 10:10
    _set(im, 8, 3, ku_dk)
    _set(im, 8, 10, ku_dk)
    _set(im, 4, 7, ku_dk)
    _set(im, 11, 7, ku_dk)
    # Hands meeting at center (8, 7)
    _set(im, 8, 7, ku_dk)
    _set(im, 7, 6, ku_dk)
    _set(im, 6, 5, ku_dk)
    _set(im, 9, 6, ku_dk)
    _set(im, 10, 5, ku_dk)

    # Limestone & bronze apron sill
    _fill(im, 2, 12, 14, 13, rc("stone", 6))
    _fill(im, 3, 13, 13, 14, bz_lo)
    _fill(im, 4, 14, 12, 15, bz_out)
    return im


def _make_cg_win_lancet(lit: bool = False) -> Image.Image:
    """16x16 Gothic-arched bronze-mullioned guild lancet window (day or soft ivory-lit)."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    st_out, st_mid, st_hi = rc("stone", 0), rc("stone", 4), rc("stone", 6)
    bz_lo, bz_mid, bz_hi = rc("cha", 2), rc("cha", 5), rc("cha", 7)
    if lit:
        # Soft Victorian gaslamp ivory-champagne glow (cream/cha — ZERO yellow!)
        g_dk, g_mid, g_hi = rc("cha", 5), rc("cream", 4), rc("cream", 6)
    else:
        g_dk, g_mid, g_hi = rc("glass", 1), rc("glass", 3), rc("glass", 6)

    # Pointed limestone hood-moulding arch
    _fill(im, 6, 1, 10, 2, st_out)
    _fill(im, 4, 2, 12, 4, st_out)
    _fill(im, 3, 4, 13, 13, st_out)
    _fill(im, 5, 2, 11, 3, st_hi)
    _fill(im, 4, 3, 5, 12, st_hi)
    _fill(im, 11, 3, 12, 12, st_mid)

    # Arched glass opening
    _fill(im, 6, 3, 10, 4, g_dk)
    _fill(im, 5, 4, 11, 12, g_mid)
    _fill(im, 5, 4, 11, 6, g_dk)
    # Antique-bronze tracery mullions + tiny gear ring in upper arch
    _fill(im, 7, 4, 9, 12, bz_lo)
    _fill(im, 8, 4, 9, 12, bz_mid)
    _fill(im, 5, 8, 11, 9, bz_mid)
    _set(im, 7, 5, bz_hi)
    _set(im, 6, 10, g_hi)
    _set(im, 6, 9, g_hi)
    _set(im, 10, 6, g_hi)

    # Moulded stone sill + cast shadow
    _fill(im, 2, 12, 14, 13, st_hi)
    _fill(im, 2, 13, 14, 14, st_mid)
    _fill(im, 3, 14, 13, 15, st_out)
    return im


def _make_cg_win_oriel_2x1() -> Image.Image:
    """32x16 guildhall horologist projecting bay window with verdigris hood & bronze reliefs."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    bz_out, bz_lo, bz_mid, bz_hi = rc("cha", 0), rc("cha", 3), rc("cha", 5), rc("cha", 7)
    md_out, md_mid, md_hi = rc("midori", 0), rc("midori", 4), rc("midori", 6)
    tl_hi = rc("teal", 4)
    gl_dk, gl_mid, gl_hi = rc("glass", 1), rc("glass", 3), rc("glass", 6)

    # Sloped verdigris copper bay hood (y=1..4)
    _fill(im, 3, 1, 29, 2, md_out)
    _fill(im, 2, 2, 30, 3, md_hi)
    _fill(im, 2, 3, 30, 4, md_mid)
    for rx in range(5, 28, 4):
        _set(im, rx, 2, tl_hi)

    # Bronze-framed triple leaded window bay (y=4..12)
    _fill(im, 2, 4, 30, 13, bz_out)
    _fill(im, 3, 4, 29, 12, bz_mid)
    for px0, px1 in ((4, 10), (12, 20), (22, 28)):
        _fill(im, px0, 5, px1, 11, gl_mid)
        _fill(im, px0, 5, px1, 7, gl_dk)
        _set(im, px0 + 1, 9, gl_hi)
        _set(im, px0 + 2, 8, gl_hi)
        _set(im, px0 + 3, 7, gl_hi)
    # Bronze mullions & central miniature gear emblem
    _fill(im, 10, 4, 12, 12, bz_hi)
    _fill(im, 20, 4, 22, 12, bz_lo)
    _fill(im, 15, 7, 17, 9, bz_hi)

    # Carved stone & bronze corbelled apron (y=12..15)
    _fill(im, 2, 12, 30, 13, bz_hi)
    _fill(im, 3, 13, 29, 14, rc("stone", 4))
    _fill(im, 5, 14, 27, 15, bz_out)
    return im


def _make_cg_door_guild_arch_2x2() -> Image.Image:
    """32x32 grand RPG-scale arched guildhall portal with bronze gear tympanum & double doors."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    st_out, st_lo, st_mid, st_hi = rc("stone", 0), rc("stone", 2), rc("stone", 4), rc("stone", 6)
    cr_hi = rc("cream", 5)
    bz_out, bz_lo, bz_mid, bz_hi = rc("cha", 0), rc("cha", 3), rc("cha", 5), rc("cha", 7)
    dw_lo, dw_mid = rc("darkwood", 2), rc("darkwood", 4)
    md_mid, tl_hi = rc("midori", 4), rc("teal", 4)
    gl_dk, gl_mid, gl_hi = rc("glass", 1), rc("glass", 3), rc("glass", 6)

    # Grand carved limestone archivolts & side pilasters (x=2..30, y=1..32)
    _fill(im, 8, 1, 24, 3, st_out)
    _fill(im, 5, 3, 27, 5, st_out)
    _fill(im, 3, 5, 29, 8, st_out)
    _fill(im, 2, 8, 30, 32, st_out)

    _fill(im, 9, 2, 23, 4, cr_hi)
    _fill(im, 6, 4, 26, 6, st_hi)
    _fill(im, 4, 6, 28, 9, st_hi)
    _fill(im, 3, 9, 7, 30, st_hi)
    _fill(im, 25, 9, 29, 30, st_mid)
    # Pilaster bronze capitals at y=11..13
    _fill(im, 3, 11, 7, 13, bz_hi)
    _fill(im, 25, 11, 29, 13, bz_mid)
    # Bronze keystone crest at apex
    _fill(im, 14, 1, 18, 5, bz_mid)
    _fill(im, 15, 1, 17, 4, bz_hi)

    # Arched verdigris & crystal gear fanlight tympanum (y=5..12)
    _fill(im, 9, 5, 23, 12, bz_out)
    _fill(im, 7, 7, 25, 12, bz_out)
    _fill(im, 10, 6, 22, 11, gl_mid)
    _fill(im, 8, 8, 24, 11, gl_mid)
    _fill(im, 10, 6, 22, 8, gl_dk)
    # Radial bronze clock/gear spokes in fanlight
    _fill(im, 15, 6, 17, 11, bz_mid)
    _fill(im, 13, 9, 19, 11, bz_hi)
    _set(im, 11, 9, tl_hi)
    _set(im, 20, 9, md_mid)
    _set(im, 12, 8, gl_hi)
    # Heavy bronze transom beam (y=12..14)
    _fill(im, 7, 12, 25, 13, bz_out)
    _fill(im, 7, 13, 25, 14, bz_hi)

    # Tall double walnut & antique-bronze guild doors (x=7..25, y=14..30)
    _fill(im, 7, 14, 25, 30, dw_mid)
    _fill(im, 15, 14, 17, 30, bz_out)
    for px0, px1 in ((8, 15), (17, 24)):
        _fill(im, px0, 15, px1, 21, bz_mid)
        _fill(im, px0 + 1, 16, px1 - 1, 20, dw_lo)
        _set(im, px0 + 2, 17, bz_hi)
        _fill(im, px0, 22, px1, 28, bz_lo)
        _fill(im, px0 + 1, 23, px1 - 1, 27, dw_lo)
    # Antique-bronze ring handles (cha[7] — zero yellow!)
    _fill(im, 13, 21, 15, 23, bz_hi)
    _fill(im, 17, 21, 19, 23, bz_hi)

    # Flush carved limestone threshold step (y=30..31)
    _fill(im, 1, 30, 31, 31, st_hi)
    _fill(im, 1, 31, 31, 32, st_lo)
    _set(im, 1, 31, st_out)
    _set(im, 30, 31, st_out)
    return im


def _make_cg_door_guild_2x1() -> Image.Image:
    """32x16 compact 2x1 arched guildhall double door with bronze gear header."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_mid, st_hi = rc("stone", 0), rc("stone", 4), rc("stone", 6)
    bz_out, bz_lo, bz_mid, bz_hi = rc("cha", 0), rc("cha", 3), rc("cha", 5), rc("cha", 7)
    dw_lo, dw_mid = rc("darkwood", 2), rc("darkwood", 4)
    gl_mid, gl_hi = rc("glass", 3), rc("glass", 6)

    _fill(im, 3, 1, 29, 3, st_out)
    _fill(im, 2, 3, 30, 16, st_out)
    _fill(im, 4, 2, 28, 4, st_hi)
    _fill(im, 3, 4, 6, 14, st_hi)
    _fill(im, 26, 4, 29, 14, st_mid)
    # Bronze keystone & transom fanlight strip
    _fill(im, 14, 1, 18, 4, bz_hi)
    _fill(im, 6, 4, 26, 6, gl_mid)
    _set(im, 9, 4, gl_hi)
    _set(im, 21, 4, gl_hi)
    _fill(im, 6, 6, 26, 7, bz_hi)
    # Double bronze-paneled timber leaves
    _fill(im, 6, 7, 26, 14, dw_mid)
    _fill(im, 15, 7, 17, 14, bz_out)
    _fill(im, 8, 8, 14, 13, bz_mid)
    _fill(im, 9, 9, 13, 12, dw_lo)
    _fill(im, 18, 8, 24, 13, bz_lo)
    _fill(im, 19, 9, 23, 12, dw_lo)
    _set(im, 14, 10, bz_hi)
    _set(im, 17, 10, bz_hi)
    # Flush threshold
    _fill(im, 1, 14, 31, 15, st_hi)
    _fill(im, 1, 15, 31, 16, st_out)
    return im


def _make_cg_door_bronze_1x1() -> Image.Image:
    """16x16 antique-bronze & carved limestone side guild portal."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    st_out, st_mid, st_hi = rc("stone", 0), rc("stone", 4), rc("stone", 6)
    bz_out, bz_lo, bz_mid, bz_hi = rc("cha", 0), rc("cha", 3), rc("cha", 5), rc("cha", 7)
    gl_mid, gl_hi = rc("glass", 3), rc("glass", 6)

    _fill(im, 3, 1, 13, 2, st_out)
    _fill(im, 2, 2, 14, 16, st_out)
    _fill(im, 3, 2, 13, 4, st_hi)
    _fill(im, 3, 4, 5, 14, st_hi)
    _fill(im, 11, 4, 13, 14, st_mid)
    # Bronze door leaf with leaded oculus peep window
    _fill(im, 5, 4, 11, 14, bz_mid)
    _fill(im, 6, 5, 10, 8, bz_out)
    _fill(im, 7, 6, 9, 7, gl_mid)
    _set(im, 7, 6, gl_hi)
    _fill(im, 6, 9, 10, 13, bz_lo)
    _set(im, 9, 9, bz_hi)
    # Threshold
    _fill(im, 1, 14, 15, 15, st_hi)
    _fill(im, 1, 15, 15, 16, st_out)
    return im


def _make_cg_awning_verdigris_2x1() -> Image.Image:
    """32x16 ribbed verdigris copper marquee awning with antique-bronze trim."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    md_out, md_lo, md_mid, md_hi = rc("midori", 0), rc("midori", 2), rc("midori", 4), rc("midori", 6)
    tl_mid, tl_hi = rc("teal", 3), rc("teal", 5)
    bz_lo, bz_mid, bz_hi = rc("cha", 3), rc("cha", 5), rc("cha", 7)

    # Top bronze wall ledger bar (y=3..5)
    _fill(im, 1, 3, 31, 4, md_out)
    _fill(im, 1, 4, 31, 5, bz_hi)
    # Sloped standing-seam verdigris copper canopy (y=5..11)
    for y in range(5, 11):
        for x in range(1, 31):
            if x in (1, 30):
                col = md_out
            elif x % 4 == 0:
                col = bz_mid if y < 8 else bz_lo
            elif x % 4 == 1:
                col = tl_hi if y < 7 else md_hi
            else:
                col = md_mid if y < 9 else md_lo
            _set(im, x, y, col)
    # Scalloped bronze & verdigris valance + underside shadow (y=11..13)
    for x in range(1, 31):
        _set(im, x, 11, bz_hi if x % 4 == 0 else tl_mid)
        _set(im, x, 12, md_out if x % 2 == 0 else bz_lo)
    _fill(im, 2, 13, 30, 14, rc("ink", 1))
    return im


def _make_cg_awning_bronze_glass_2x1() -> Image.Image:
    """32x16 cantilevered antique-bronze & leaded crystal glass guild canopy."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    bz_out, bz_lo, bz_mid, bz_hi = rc("cha", 0), rc("cha", 3), rc("cha", 5), rc("cha", 7)
    gl_lo, gl_mid, gl_hi = rc("glass", 2), rc("glass", 4), rc("glass", 6)

    _fill(im, 1, 4, 31, 5, bz_out)
    _fill(im, 1, 5, 31, 11, bz_mid)
    for px0 in range(3, 27, 6):
        _fill(im, px0, 6, px0 + 4, 10, gl_mid)
        _fill(im, px0, 6, px0 + 4, 7, gl_hi)
        _fill(im, px0, 9, px0 + 4, 10, gl_lo)
    _fill(im, 1, 10, 31, 11, bz_hi)
    _fill(im, 1, 11, 31, 12, bz_out)
    # Twin side wrought-bronze scroll brackets touching bottom of canopy
    _fill(im, 2, 12, 5, 14, bz_lo)
    _fill(im, 27, 12, 30, 14, bz_lo)
    _fill(im, 5, 12, 27, 13, rc("ink", 1))
    return im


def _make_cg_sign_frieze_2x1() -> Image.Image:
    """32x16 carved limestone & antique-bronze guildhall frieze tablet with gear emblem."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_mid, st_hi = rc("stone", 0), rc("stone", 4), rc("stone", 6)
    ib_dk = rc("ibushi", 1)
    bz_lo, bz_mid, bz_hi = rc("cha", 3), rc("cha", 5), rc("cha", 7)
    md_hi = rc("midori", 5)

    _fill(im, 1, 3, 31, 13, st_out)
    _fill(im, 2, 4, 30, 12, bz_mid)
    _fill(im, 2, 4, 30, 5, bz_hi)
    _fill(im, 3, 5, 29, 11, ib_dk)
    # Central raised antique-bronze gear & verdigris jewel medallion (x=13..19)
    _fill(im, 13, 4, 19, 12, bz_lo)
    _fill(im, 14, 5, 18, 11, bz_hi)
    _fill(im, 15, 7, 17, 9, md_hi)
    # Crisp bronze Roman-frieze glyph blocks left and right
    for gx in (5, 8, 11, 20, 23, 26):
        _fill(im, gx, 6, gx + 2, 10, bz_hi)
        _set(im, gx + 1, 8, bz_lo)
    _fill(im, 2, 11, 30, 12, st_hi)
    _fill(im, 3, 12, 29, 13, st_mid)
    return im


def _make_cg_sign_astro_clock_1x1() -> Image.Image:
    """16x16 projecting wrought-iron & bronze bracketed street turret clock."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    ku_out, ku_mid = rc("kuro", 0), rc("kuro", 3)
    bz_mid, bz_hi = rc("cha", 5), rc("cha", 7)
    md_mid, md_hi = rc("midori", 4), rc("midori", 6)
    cr_mid, cr_hi = rc("cream", 5), rc("cream", 6)

    # Left iron wall-mount bracket (x=0..4, y=3..13) connected to clock drum
    _fill(im, 0, 3, 2, 13, ku_out)
    _fill(im, 1, 4, 5, 6, ku_mid)
    _fill(im, 1, 10, 5, 11, ku_out)
    # Verdigris hood cap over clock (x=4..14, y=2..5)
    _fill(im, 5, 2, 13, 4, md_mid)
    _fill(im, 6, 2, 12, 3, md_hi)
    # Circular antique-bronze clock bezel + ivory dial (x=4..14, y=4..13)
    _fill(im, 4, 4, 14, 13, ku_out)
    _fill(im, 5, 4, 13, 12, bz_mid)
    _fill(im, 5, 4, 12, 5, bz_hi)
    _fill(im, 6, 5, 12, 11, cr_hi)
    _fill(im, 6, 10, 12, 11, cr_mid)
    # Clock hands
    _set(im, 9, 8, ku_out)
    _set(im, 9, 6, ku_out)
    _set(im, 9, 7, ku_out)
    _set(im, 11, 8, ku_out)
    # Bottom bronze finial drop
    _fill(im, 8, 13, 10, 15, bz_mid)
    _set(im, 8, 13, bz_hi)
    return im


def _make_cg_sign_guild_banner_1x2() -> Image.Image:
    """16x32 vertical verdigris & antique-bronze guild blade banner on iron brackets."""
    im = Image.new("RGBA", (16, 32), TRANSPARENT)
    ku_out, ku_hi = rc("kuro", 0), rc("kuro", 5)
    bz_lo, bz_mid, bz_hi = rc("cha", 3), rc("cha", 5), rc("cha", 7)
    md_dk, md_mid, md_hi = rc("midori", 1), rc("midori", 4), rc("midori", 6)
    cr_hi = rc("cream", 6)

    # Wall brackets on left side (x=0..4)
    for by in (5, 23):
        _fill(im, 0, by, 5, by + 3, ku_out)
        _fill(im, 1, by + 1, 4, by + 2, ku_hi)

    # Vertical bronze-framed verdigris banner body (x=4..14, y=2..29)
    _fill(im, 4, 2, 14, 29, ku_out)
    _fill(im, 5, 3, 13, 28, bz_mid)
    _fill(im, 5, 3, 13, 4, bz_hi)
    _fill(im, 6, 5, 12, 26, md_dk)
    _fill(im, 6, 5, 12, 7, md_mid)
    # Upper gear crest + vertical ivory/bronze glyph bars
    _fill(im, 7, 7, 11, 11, bz_hi)
    _fill(im, 8, 8, 10, 10, md_hi)
    for gy in (13, 17, 21):
        _fill(im, 7, gy, 11, gy + 2, cr_hi)
        _set(im, 9, gy + 1, bz_lo)
    # Swallowtail finial bottom (y=29..31)
    _fill(im, 7, 29, 11, 31, bz_lo)
    _set(im, 8, 29, bz_hi)
    return im


def _make_cg_prop_obs_dome_2x2() -> Image.Image:
    """32x32 grounded oxidized verdigris copper astronomical observatory dome on limestone drum."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    md = ramp("midori")
    tl = ramp("teal")
    bz = ramp("cha")
    st = ramp("stone")
    cr = ramp("cream")
    ku = ramp("kuro")
    gl = ramp("glass")

    # Top bronze weathervane/astrolabe finial (y=1..4, touching dome at y=4)
    _fill(im, 15, 1, 17, 4, bz[7])
    _fill(im, 14, 2, 18, 3, bz[5])

    # Curved verdigris copper hemisphere (y=4..18) with dark open telescope shutter slit
    spans = [
        (4, 12, 20), (5, 10, 22), (6, 8, 24), (7, 7, 25),
        (8, 6, 26), (9, 5, 27), (10, 5, 27), (11, 4, 28),
        (12, 4, 28), (13, 4, 28), (14, 3, 29), (15, 3, 29),
        (16, 3, 29), (17, 3, 29),
    ]
    for y, x0, x1 in spans:
        _fill(im, x0, y, x1, y + 1, md[0])
        for x in range(x0 + 1, x1 - 1):
            frac = (x - x0) / max(1, x1 - x0 - 1)
            if frac < 0.28:
                col = tl[5] if y < 11 else md[6]
            elif frac < 0.58:
                col = md[5] if y < 12 else md[4]
            elif frac < 0.82:
                col = tl[2]
            else:
                col = md[2]
            _set(im, x, y, col)
        # Copper standing ribs
        for rx in (9, 22):
            if x0 + 1 < rx < x1 - 1:
                _set(im, rx, y, md[1])

    # Brass-framed telescope shutter slot & gleaming glass lens (x=14..19, y=6..17)
    _fill(im, 14, 6, 19, 17, bz[5])
    _fill(im, 14, 6, 15, 17, bz[7])
    _fill(im, 15, 7, 18, 17, ku[1])
    # Brass refractor telescope barrel peeking from slit
    _fill(im, 15, 10, 18, 14, bz[6])
    _fill(im, 16, 10, 18, 12, gl[6])

    # Antique-bronze rotation ring rail (y=18..20)
    _fill(im, 2, 18, 30, 20, bz[1])
    _fill(im, 3, 18, 29, 19, bz[7])
    _fill(im, 3, 19, 29, 20, bz[4])

    # Octagonal carved limestone drum base with porthole windows (y=20..30)
    _fill(im, 3, 20, 29, 30, st[0])
    _fill(im, 4, 20, 28, 29, st[5])
    _fill(im, 4, 20, 10, 29, cr[5])
    _fill(im, 22, 20, 28, 29, st[3])
    for wx in (7, 14, 21):
        _fill(im, wx, 22, wx + 4, 26, bz[2])
        _fill(im, wx + 1, 23, wx + 3, 25, gl[4])
        _set(im, wx + 1, 23, gl[6])

    # Grounded plinth & roof contact shadow (y=29..32)
    _fill(im, 2, 29, 30, 30, st[6])
    _fill(im, 2, 30, 30, 31, st[2])
    _fill(im, 2, 31, 30, 32, st[0])
    return im


def _make_cg_prop_clock_spire_2x2() -> Image.Image:
    """32x32 grounded Victorian verdigris clock-turret spire with antique-bronze trim."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    md = ramp("midori")
    tl = ramp("teal")
    bz = ramp("cha")
    st = ramp("stone")
    cr = ramp("cream")
    ku = ramp("kuro")

    # Spire finial & steep verdigris pyramidal roof (y=0..14)
    _fill(im, 15, 0, 17, 3, bz[7])
    for y in range(3, 14):
        half = 2 + (y - 3)
        x0, x1 = 16 - half, 16 + half
        _fill(im, x0, y, x1, y + 1, md[0])
        for x in range(x0 + 1, x1 - 1):
            if x < 16 - half // 3:
                _set(im, x, y, tl[5] if y < 9 else md[6])
            elif x < 16 + half // 3:
                _set(im, x, y, md[4])
            else:
                _set(im, x, y, md[2])
        if y in (7, 11):
            _set(im, 16, y, bz[6])

    # Projecting bronze eave cornice (y=14..16)
    _fill(im, 4, 14, 28, 16, bz[1])
    _fill(im, 5, 14, 27, 15, bz[7])

    # Limestone & bronze clock turret housing (x=6..26, y=16..28)
    _fill(im, 6, 16, 26, 29, st[0])
    _fill(im, 7, 16, 25, 28, st[5])
    _fill(im, 7, 16, 10, 28, cr[5])
    _fill(im, 22, 16, 25, 28, st[3])
    # Prominent central circular parchment clock dial (x=11..21, y=17..26)
    _fill(im, 11, 17, 21, 26, bz[2])
    _fill(im, 12, 17, 20, 25, bz[6])
    _fill(im, 12, 18, 20, 25, cr[6])
    _set(im, 16, 18, ku[0])
    _set(im, 16, 24, ku[0])
    _set(im, 13, 21, ku[0])
    _set(im, 19, 21, ku[0])
    _set(im, 16, 21, ku[0])
    _set(im, 16, 19, ku[0])
    _set(im, 16, 20, ku[0])
    _set(im, 18, 21, ku[0])

    # Grounded stepped masonry base (y=28..32)
    _fill(im, 4, 28, 28, 30, st[6])
    _fill(im, 4, 30, 28, 31, st[2])
    _fill(im, 4, 31, 28, 32, st[0])
    return im


def _make_cg_prop_orrery_turret_1x2() -> Image.Image:
    """16x32 grounded antique-bronze armillary sphere / celestial spire on limestone pedestal."""
    im = Image.new("RGBA", (16, 32), TRANSPARENT)
    bz = ramp("cha")
    md = ramp("midori")
    tl = ramp("teal")
    st = ramp("stone")

    # Spire tip (y=1..5)
    _fill(im, 7, 1, 9, 5, bz[7])
    _fill(im, 6, 3, 10, 4, bz[5])
    # Armillary bronze rings around glowing verdigris core (y=5..15)
    _fill(im, 4, 5, 12, 14, bz[1])
    _fill(im, 3, 7, 13, 12, bz[1])
    _fill(im, 5, 6, 11, 13, bz[6])
    _fill(im, 6, 7, 10, 12, md[1])
    # Diagonal ecliptic band + central teal/bronze planet core
    for k in range(5):
        _set(im, 5 + k, 11 - k, bz[7])
    _fill(im, 7, 8, 9, 11, tl[5])
    # Pedestal neck & verdigris collar (y=14..19)
    _fill(im, 6, 14, 10, 17, bz[4])
    _fill(im, 4, 17, 12, 19, md[5])
    _fill(im, 4, 17, 12, 18, tl[5])
    # Grounded carved limestone plinth (y=19..32)
    _fill(im, 3, 19, 13, 30, st[0])
    _fill(im, 4, 19, 12, 29, st[5])
    _fill(im, 4, 19, 6, 29, st[6])
    _fill(im, 6, 22, 10, 27, bz[4])
    _fill(im, 2, 29, 14, 31, st[6])
    _fill(im, 2, 31, 14, 32, st[0])
    return im


def _make_cg_prop_steam_chimney_1x1() -> Image.Image:
    """16x16 grounded limestone & bronze-banded guild chimney with verdigris louver cap."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    st = ramp("stone")
    bz = ramp("cha")
    md = ramp("midori")

    # Verdigris conical cap (y=1..5)
    _fill(im, 6, 1, 10, 2, md[0])
    _fill(im, 4, 2, 12, 5, md[0])
    _fill(im, 5, 2, 11, 4, md[5])
    _fill(im, 5, 2, 9, 3, md[6])
    # Bronze louver neck (y=5..8)
    _fill(im, 5, 5, 11, 8, bz[1])
    _fill(im, 6, 5, 10, 7, bz[6])
    # Limestone shaft with bronze collar (y=8..15)
    _fill(im, 4, 8, 12, 15, st[0])
    _fill(im, 5, 8, 11, 14, st[5])
    _fill(im, 5, 8, 7, 14, st[6])
    _fill(im, 5, 10, 11, 11, bz[5])
    # Grounded base collar (y=14..16)
    _fill(im, 3, 14, 13, 15, st[4])
    _fill(im, 3, 15, 13, 16, st[0])
    return im


def build_clockwork_guild() -> list[tuple[str, Image.Image, str, str, str]]:
    parts: list[tuple[str, Image.Image, str, str, str]] = []
    parts.extend(_build_cg_roofs())   # 10
    parts.extend(_build_cg_walls())   # 14
    # 5 Windows
    parts.extend([
        ("sp_cg_win_rose_gear", _make_cg_win_rose_gear(), "window", "window", "Ornate antique-bronze rose-gear oculus window"),
        ("sp_cg_win_clockface", _make_cg_win_clockface(), "window", "window", "Astronomical parchment clockface guild window"),
        ("sp_cg_win_lancet_arch", _make_cg_win_lancet(False), "window", "window", "Gothic-arched bronze-mullioned guild window"),
        ("sp_cg_win_lancet_lit", _make_cg_win_lancet(True), "window", "window", "Softly gaslit ivory-champagne guild lancet window"),
        ("sp_cg_win_oriel_2x1", _make_cg_win_oriel_2x1(), "window", "window", "Wide 2x1 horologist leaded bay window with verdigris hood"),
    ])
    # 3 Doors
    parts.extend([
        ("sp_cg_door_guild_arch_2x2", _make_cg_door_guild_arch_2x2(), "door_cavity", "door", "Grand 2x2 arched guildhall double portal with gear fanlight"),
        ("sp_cg_door_guild_2x1", _make_cg_door_guild_2x1(), "door_cavity", "door", "Arched 2x1 limestone & antique-bronze guildhall entrance"),
        ("sp_cg_door_bronze_1x1", _make_cg_door_bronze_1x1(), "door_cavity", "door", "1x1 antique-bronze & stone guild side portal"),
    ])
    # 2 Awnings
    parts.extend([
        ("sp_cg_awning_verdigris_2x1", _make_cg_awning_verdigris_2x1(), "prop_addon", "awning", "Oxidized verdigris copper & bronze scalloped marquee 2x1"),
        ("sp_cg_awning_bronze_glass_2x1", _make_cg_awning_bronze_glass_2x1(), "prop_addon", "awning", "Cantilevered antique-bronze & leaded glass canopy 2x1"),
    ])
    # 3 Signs
    parts.extend([
        ("sp_cg_sign_frieze_2x1", _make_cg_sign_frieze_2x1(), "prop_addon", "sign", "Antique-bronze & slate guildhall frieze signboard with gear crest"),
        ("sp_cg_sign_astro_clock_1x1", _make_cg_sign_astro_clock_1x1(), "prop_addon", "sign", "Projecting wrought-iron & bronze turret clock sign"),
        ("sp_cg_sign_guild_banner_1x2", _make_cg_sign_guild_banner_1x2(), "prop_addon", "sign", "Vertical verdigris & bronze guild emblem blade sign 1x2"),
    ])
    # 4 Grounded Rooftop Props
    parts.extend([
        ("sp_cg_prop_obs_dome_2x2", _make_cg_prop_obs_dome_2x2(), "prop_addon", "prop", "Grounded 2x2 verdigris copper astronomical observatory dome"),
        ("sp_cg_prop_clock_spire_2x2", _make_cg_prop_clock_spire_2x2(), "prop_addon", "prop", "Grounded 2x2 Victorian verdigris clock-turret spire"),
        ("sp_cg_prop_orrery_turret_1x2", _make_cg_prop_orrery_turret_1x2(), "prop_addon", "prop", "Grounded 1x2 antique-bronze armillary sphere rooftop turret"),
        ("sp_cg_prop_steam_chimney_1x1", _make_cg_prop_steam_chimney_1x1(), "prop_addon", "prop", "Grounded 1x1 limestone & verdigris-louver guild chimney"),
    ])
    return parts


# ===========================================================================
# DISTRICT 2: GREENHOUSE ESTATE (`greenhouse_estate`, prefix `sp_ge_`, 41 parts)
# Iron-ribbed crystal conservatory glass walls & roofs, refined ivory-slate
# manor stone, conservatory arched doors, botanical window boxes, ornate
# glass lantern cupolas & rooftop skylights.
# ===========================================================================


def _build_ge_roofs() -> list[tuple[str, Image.Image, str, str, str]]:
    out: list[tuple[str, Image.Image, str, str, str]] = []
    # Iron-ribbed crystal conservatory glass roof with patinated teal filigree ridge
    tiles = make_sloped_roof_set("glass", "teal", pattern="mansard")
    st_out, st_mid, st_hi = rc("steel", 0), rc("steel", 3), rc("steel", 6)
    gl_dk, gl_mid, gl_hi, gl_spec = rc("glass", 2), rc("glass", 4), rc("glass", 5), rc("glass", 6)
    tl_lo, tl_mid, tl_hi = rc("teal", 1), rc("teal", 3), rc("teal", 5)
    fl_mid, fl_hi = rc("foliage", 3), rc("foliage", 5)

    for key, im in tiles.items():
        is_ridge = key.startswith("ridge_")
        is_eave = key.startswith("eave_")
        x0 = 2 if key.endswith("_l") else 0
        x1 = 14 if key.endswith("_r") else 16
        y0 = 7 if is_ridge else 0
        y1 = 12 if is_eave else 16

        # Repaint slope body as faceted crystal conservatory glass with wrought-iron ribs
        for y in range(y0, y1):
            for x in range(x0, x1):
                if x % 4 == 0:
                    col = st_out if y % 5 == 4 else st_mid
                elif y % 5 == 0:
                    col = st_hi
                elif (x + y) % 6 in (0, 1):
                    col = gl_spec
                elif y > 10 and key == "slope_mB" and x % 4 in (2, 3):
                    # Subtle lush palm canopy visible beneath crystal glass!
                    col = fl_hi if (x + y) % 2 == 0 else fl_mid
                else:
                    col = gl_hi if y < 8 else gl_mid
                _set(im, x, y, col)

        if is_ridge:
            # Patinated teal filigree ridge cresting
            rx0 = 2 if key == "ridge_l" else 0
            rx1 = 14 if key == "ridge_r" else 16
            _fill(im, rx0, 2, rx1, 3, tl_lo)
            for rx in range(rx0, rx1):
                _set(im, rx, 3, tl_hi if rx % 2 == 0 else st_hi)
            _fill(im, rx0, 4, rx1, 6, tl_mid)
            _fill(im, rx0, 6, rx1, 7, st_out)

        if is_eave:
            ex0 = 2 if key == "eave_l" else 0
            ex1 = 14 if key == "eave_r" else 16
            _fill(im, ex0, 12, ex1, 13, st_hi)
            _fill(im, ex0, 13, ex1, 15, tl_lo)
            for ex in range(ex0 + 1, ex1 - 1, 4):
                _set(im, ex, 13, tl_hi)
            _fill(im, ex0, 15, ex1, 16, st_out)

    for suf, im in tiles.items():
        out.append((
            f"sp_ge_roof_conservatory_{suf}",
            im,
            "structural",
            "roof",
            "Iron-ribbed crystal conservatory sloped glass roof with teal cresting",
        ))
    return out


def _build_ge_walls() -> list[tuple[str, Image.Image, str, str, str]]:
    out: list[tuple[str, Image.Image, str, str, str]] = []

    # Wall A: Iron-ribbed crystal conservatory curtain wall with lush indoor botanical hints
    crys = make_wall_set("glass", "steel", texture="curtain_glass", plinth_ramp="coolwhite")
    st_out, st_mid, st_hi = rc("steel", 0), rc("steel", 3), rc("steel", 5)
    tl_mid, tl_hi = rc("teal", 3), rc("teal", 5)
    cw_lo, cw_mid, cw_hi = rc("coolwhite", 1), rc("coolwhite", 3), rc("coolwhite", 5)
    fl_dk, fl_mid, fl_hi = rc("foliage", 2), rc("foliage", 4), rc("green", 4)
    gl_spec = rc("glass", 6)

    for k, im in crys.items():
        is_gf = k.startswith("gf_")
        x0 = 2 if k.endswith("_l") else 0
        x1 = 14 if k.endswith("_r") else 16
        # Wrought-iron top spandrel & patinated teal arch filigree at y=1..3
        _fill(im, x0, 0, x1, 1, st_hi)
        _fill(im, x0, 1, x1, 2, tl_mid)
        for ax in range(x0 + 1, x1 - 1, 4):
            _set(im, ax, 2, tl_hi)
        # Fine vertical iron mullions at x=4, 8, 12
        y_bot = 10 if is_gf else 15
        for mx in (4, 8, 12):
            if x0 <= mx < x1:
                _fill(im, mx, 1, mx + 1, y_bot, st_mid)
        # Lush indoor botanical silhouettes behind lower glass on mB and gf_*
        if k == "mB" or is_gf:
            fy0 = 6 if is_gf else 9
            for y in range(fy0, y_bot):
                for x in range(x0 + 1, x1 - 1):
                    if x in (4, 8, 12):
                        continue
                    if (x * 3 + y * 5) % 4 == 0:
                        _set(im, x, y, fl_hi)
                    elif (x + y) % 2 == 0:
                        _set(im, x, y, fl_mid)
                    else:
                        _set(im, x, y, fl_dk)
            # Re-stroke crisp glass specular streak over foliage so it reads behind glass!
            for s in range(4):
                sx = x0 + 2 + s
                sy = fy0 + 3 - s
                if sx < x1 and sy < y_bot:
                    _set(im, sx, sy, gl_spec)
        if is_gf:
            # Refined ivory-slate conservatory dwarf-wall plinth (y=10..16)
            _fill(im, x0, 10, x1, 11, cw_hi)
            _fill(im, x0, 11, x1, 14, cw_mid)
            _fill(im, x0, 14, x1, 15, cw_lo)
            _fill(im, x0, 15, x1, 16, st_out)

    for suf, im in crys.items():
        out.append((
            f"sp_ge_wall_crystal_{suf}",
            im,
            "structural",
            "wall",
            "Iron-ribbed crystal conservatory glass wall with indoor foliage & stone plinth",
        ))

    # Wall B: Refined ivory-slate Victorian manor stone (coolwhite + concrete)
    manor = make_wall_set("coolwhite", "concrete", texture="stone_ashlar", plinth_ramp="concrete")
    co_lo, co_mid, co_hi = rc("concrete", 1), rc("concrete", 3), rc("concrete", 5)
    wh_hi = rc("white", 6)
    for k in ("l", "gf_l"):
        im = manor[k]
        max_y = 10 if k.startswith("gf") else 14
        for qy in (2, 7, 12):
            if qy + 2 <= max_y:
                _fill(im, 1, qy, 4, qy + 2, wh_hi)
                _fill(im, 1, qy + 2, 4, qy + 3, co_mid)
    for k in ("r", "gf_r"):
        im = manor[k]
        max_y = 10 if k.startswith("gf") else 14
        for qy in (2, 7, 12):
            if qy + 2 <= max_y:
                _fill(im, 12, qy, 15, qy + 2, cw_mid)
                _fill(im, 12, qy + 2, 15, qy + 3, co_lo)
    # Subtle carved teal-patinated botanical relief medallion on mB
    _fill(manor["mB"], 6, 6, 10, 10, co_mid)
    _fill(manor["mB"], 7, 7, 9, 9, tl_hi)
    _set(manor["mB"], 7, 7, wh_hi)
    for suf, im in manor.items():
        out.append((
            f"sp_ge_wall_manor_{suf}",
            im,
            "structural",
            "wall",
            "Refined ivory-slate Victorian conservatory manor stone wall",
        ))

    return out


def _make_ge_win_botanical_box() -> Image.Image:
    """16x16 arched ivory-stone window with lush overflowing botanical planter box."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    st_out, st_mid = rc("steel", 0), rc("steel", 3)
    cw_mid, cw_hi = rc("coolwhite", 3), rc("coolwhite", 5)
    tl_lo, tl_mid, tl_hi = rc("teal", 1), rc("teal", 3), rc("teal", 5)
    gl_dk, gl_mid, gl_hi = rc("glass", 1), rc("glass", 4), rc("glass", 6)
    fl_dk, fl_mid, fl_hi = rc("foliage", 2), rc("foliage", 4), rc("green", 5)
    pk_hi, wh_hi = rc("pink", 4), rc("white", 6)

    # Arched ivory-slate window surround (y=1..11)
    _fill(im, 5, 1, 11, 2, st_out)
    _fill(im, 3, 2, 13, 12, st_out)
    _fill(im, 4, 2, 12, 3, cw_hi)
    _fill(im, 4, 3, 12, 11, gl_mid)
    _fill(im, 4, 3, 12, 5, gl_dk)
    _fill(im, 7, 3, 9, 11, st_mid)
    _fill(im, 4, 6, 12, 7, st_mid)
    _set(im, 5, 8, gl_hi)
    _set(im, 6, 7, gl_hi)
    _set(im, 10, 5, gl_hi)

    # Lush botanical foliage + pale orchid blooms spilling above planter (y=9..13)
    _fill(im, 2, 10, 14, 12, fl_mid)
    _fill(im, 3, 9, 6, 11, fl_hi)
    _fill(im, 9, 9, 13, 11, fl_hi)
    _set(im, 4, 10, pk_hi)
    _set(im, 8, 10, wh_hi)
    _set(im, 11, 10, pk_hi)
    _set(im, 2, 12, fl_dk)
    _set(im, 13, 12, fl_dk)

    # Patinated teal copper trough planter & ivory corbels (y=11..15)
    _fill(im, 2, 11, 14, 14, tl_lo)
    _fill(im, 3, 11, 13, 12, tl_hi)
    _fill(im, 3, 12, 13, 13, tl_mid)
    _fill(im, 3, 14, 5, 15, cw_mid)
    _fill(im, 11, 14, 13, 15, cw_mid)
    return im


def _make_ge_win_conservatory_arch() -> Image.Image:
    """16x16 tall Gothic-arched crystal conservatory window with spiderweb iron tracery."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    st_out, st_mid, st_hi = rc("steel", 0), rc("steel", 3), rc("steel", 5)
    tl_mid, tl_hi = rc("teal", 3), rc("teal", 5)
    cw_hi = rc("coolwhite", 5)
    gl_dk, gl_mid, gl_hi = rc("glass", 2), rc("glass", 4), rc("glass", 6)

    _fill(im, 6, 1, 10, 2, st_out)
    _fill(im, 4, 2, 12, 4, st_out)
    _fill(im, 3, 4, 13, 14, st_out)
    _fill(im, 6, 2, 10, 3, tl_hi)
    _fill(im, 4, 3, 12, 13, gl_mid)
    _fill(im, 5, 3, 11, 5, gl_dk)
    # Spiderweb iron & teal fanlight muntins
    _fill(im, 7, 3, 9, 13, st_mid)
    _fill(im, 4, 6, 12, 7, tl_mid)
    _fill(im, 4, 10, 12, 11, st_mid)
    _set(im, 5, 4, st_hi)
    _set(im, 10, 4, st_hi)
    _set(im, 5, 9, gl_hi)
    _set(im, 6, 8, gl_hi)
    _set(im, 10, 8, gl_hi)
    # Ivory sill
    _fill(im, 2, 13, 14, 14, cw_hi)
    _fill(im, 2, 14, 14, 15, st_out)
    return im


def _make_ge_win_oriel_bay_2x1() -> Image.Image:
    """32x16 projecting crystal Wardian-case bay window displaying exotic ferns."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_mid, st_hi = rc("steel", 0), rc("steel", 3), rc("steel", 5)
    tl_lo, tl_mid, tl_hi = rc("teal", 1), rc("teal", 3), rc("teal", 5)
    cw_mid, cw_hi = rc("coolwhite", 3), rc("coolwhite", 5)
    gl_mid, gl_hi = rc("glass", 4), rc("glass", 6)
    fl_dk, fl_mid, fl_hi = rc("foliage", 2), rc("foliage", 4), rc("green", 5)

    # Curved teal & glass upper dome hood (y=1..4)
    _fill(im, 4, 1, 28, 2, st_out)
    _fill(im, 2, 2, 30, 4, tl_mid)
    _fill(im, 3, 2, 29, 3, tl_hi)

    # Faceted 4-pane crystal glass bay (y=4..12)
    _fill(im, 2, 4, 30, 13, st_out)
    _fill(im, 3, 4, 29, 12, gl_mid)
    for mx in (9, 15, 22):
        _fill(im, mx, 4, mx + 2, 12, st_mid)
    # Potted conservatory ferns & palms inside lower half of bay
    for px in (5, 12, 18, 25):
        _fill(im, px, 8, px + 3, 11, fl_mid)
        _set(im, px + 1, 7, fl_hi)
        _set(im, px, 10, fl_dk)
    # Crisp glass highlights across top
    for gx in (4, 11, 18, 24):
        _set(im, gx, 5, gl_hi)
        _set(im, gx + 1, 6, gl_hi)

    # Ivory-slate corbel apron (y=12..15)
    _fill(im, 2, 12, 30, 13, cw_hi)
    _fill(im, 3, 13, 29, 14, cw_mid)
    _fill(im, 5, 14, 27, 15, tl_lo)
    _set(im, 6, 13, st_hi)
    _set(im, 25, 13, st_hi)
    return im


def _make_ge_win_manor_casement() -> Image.Image:
    """16x16 refined ivory-stone manor casement window with wrought-iron mullions."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    cw_lo, cw_mid, cw_hi = rc("coolwhite", 1), rc("coolwhite", 3), rc("coolwhite", 5)
    st_out, st_mid = rc("steel", 0), rc("steel", 3)
    gl_dk, gl_mid, gl_hi = rc("glass", 1), rc("glass", 4), rc("glass", 6)

    _fill(im, 2, 1, 14, 3, cw_lo)
    _fill(im, 2, 2, 14, 3, cw_hi)
    _fill(im, 3, 3, 13, 13, st_out)
    _fill(im, 4, 4, 12, 12, gl_mid)
    _fill(im, 4, 4, 12, 6, gl_dk)
    _fill(im, 7, 4, 9, 12, st_mid)
    _fill(im, 4, 8, 12, 9, st_mid)
    _set(im, 5, 10, gl_hi)
    _set(im, 6, 9, gl_hi)
    _set(im, 10, 6, gl_hi)
    _fill(im, 2, 12, 14, 13, cw_hi)
    _fill(im, 2, 13, 14, 14, cw_mid)
    _fill(im, 3, 14, 13, 15, st_out)
    return im


def _make_ge_win_herbarium_lit() -> Image.Image:
    """16x16 softly lit evening botanical study window (cool teal/ivory glow + fern silhouette)."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    st_out, st_mid = rc("steel", 0), rc("steel", 3)
    cw_mid, cw_hi = rc("coolwhite", 3), rc("coolwhite", 5)
    tl_mid, tl_hi = rc("teal", 3), rc("teal", 5)
    cr_mid, cr_hi = rc("cream", 4), rc("cream", 6)
    fl_dk = rc("foliage", 1)

    _fill(im, 3, 2, 13, 13, st_out)
    _fill(im, 4, 2, 12, 3, tl_mid)
    # Soft parchment-ivory & verdigris-aqua glow (zero yellow!)
    _fill(im, 4, 3, 12, 12, cr_mid)
    _fill(im, 5, 4, 11, 9, cr_hi)
    _fill(im, 4, 3, 12, 4, tl_hi)
    # Silhouetted fern frond inside lit window
    _fill(im, 5, 9, 7, 12, fl_dk)
    _set(im, 6, 8, fl_dk)
    _set(im, 10, 10, fl_dk)
    _set(im, 9, 11, fl_dk)
    # Iron mullions
    _fill(im, 7, 3, 9, 12, st_mid)
    _fill(im, 4, 7, 12, 8, st_mid)
    # Sill
    _fill(im, 2, 12, 14, 13, cw_hi)
    _fill(im, 2, 13, 14, 14, cw_mid)
    return im


def _make_ge_door_conservatory_2x2() -> Image.Image:
    """32x32 grand RPG-scale arched crystal conservatory entrance revealing indoor palms."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    st_out, st_lo, st_mid, st_hi = rc("steel", 0), rc("steel", 2), rc("steel", 4), rc("steel", 6)
    cw_lo, cw_mid, cw_hi = rc("coolwhite", 1), rc("coolwhite", 3), rc("coolwhite", 5)
    tl_lo, tl_mid, tl_hi = rc("teal", 1), rc("teal", 3), rc("teal", 5)
    gl_dk, gl_mid, gl_hi = rc("glass", 2), rc("glass", 4), rc("glass", 6)
    fl_dk, fl_mid, fl_hi = rc("foliage", 2), rc("foliage", 4), rc("green", 4)

    # Arched ivory-slate & patinated-teal conservatory portal surround
    _fill(im, 8, 1, 24, 3, st_out)
    _fill(im, 5, 3, 27, 6, st_out)
    _fill(im, 2, 6, 30, 32, st_out)

    _fill(im, 9, 2, 23, 4, tl_hi)
    _fill(im, 6, 4, 26, 7, cw_hi)
    _fill(im, 3, 7, 7, 30, cw_hi)
    _fill(im, 25, 7, 29, 30, cw_mid)
    # Teal botanical capitals on stone piers
    _fill(im, 3, 11, 7, 13, tl_mid)
    _fill(im, 25, 11, 29, 13, tl_lo)

    # Radial crystal glass fanlight dome (y=4..12)
    _fill(im, 9, 4, 23, 12, gl_mid)
    _fill(im, 7, 7, 25, 12, gl_mid)
    _fill(im, 15, 4, 17, 12, st_mid)
    for k in range(5):
        _set(im, 10 + k, 6 + k, st_mid)
        _set(im, 21 - k, 6 + k, st_mid)
        _set(im, 9 + k, 9 - k // 2, gl_hi)
    # Transom bar (y=12..14)
    _fill(im, 7, 12, 25, 13, st_out)
    _fill(im, 7, 13, 25, 14, tl_hi)

    # Tall double wrought-iron & crystal doors (x=7..25, y=14..30)
    _fill(im, 7, 14, 25, 30, gl_mid)
    _fill(im, 7, 14, 25, 16, gl_dk)
    # Lush palms/ferns glimpsed through lower conservatory door panes
    for px0, px1 in ((8, 15), (17, 24)):
        _fill(im, px0, 19, px1, 26, fl_mid)
        _fill(im, px0 + 1, 18, px1 - 1, 22, fl_hi)
        _fill(im, px0, 24, px1, 26, fl_dk)
        # Diagonal crystal specular streak across glass leaf
        for s in range(5):
            _set(im, px0 + 1 + s, 21 - s, gl_hi)
        # Lower patinated teal kickplate (y=26..30)
        _fill(im, px0, 26, px1, 30, tl_mid)
        _fill(im, px0, 26, px1, 27, tl_hi)
    # Center iron meeting stiles & silvered handles
    _fill(im, 15, 14, 17, 30, st_out)
    _fill(im, 13, 21, 14, 24, st_hi)
    _fill(im, 18, 21, 19, 24, st_hi)

    # Flush ivory-marble step (y=30..32)
    _fill(im, 1, 30, 31, 31, cw_hi)
    _fill(im, 1, 31, 31, 32, cw_lo)
    return im


def _make_ge_door_conservatory_2x1() -> Image.Image:
    """32x16 arched conservatory glass double entrance."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_mid, st_hi = rc("steel", 0), rc("steel", 3), rc("steel", 6)
    cw_lo, cw_hi = rc("coolwhite", 1), rc("coolwhite", 5)
    tl_mid, tl_hi = rc("teal", 3), rc("teal", 5)
    gl_mid, gl_hi = rc("glass", 4), rc("glass", 6)
    fl_mid, fl_hi = rc("foliage", 3), rc("green", 4)

    _fill(im, 4, 1, 28, 3, st_out)
    _fill(im, 2, 3, 30, 16, st_out)
    _fill(im, 5, 2, 27, 4, tl_hi)
    _fill(im, 3, 4, 6, 14, cw_hi)
    _fill(im, 26, 4, 29, 14, rc("coolwhite", 3))
    # Glazed double conservatory doors
    _fill(im, 6, 4, 26, 14, gl_mid)
    _fill(im, 7, 9, 14, 12, fl_mid)
    _set(im, 9, 8, fl_hi)
    _fill(im, 18, 9, 25, 12, fl_mid)
    _set(im, 21, 8, fl_hi)
    _fill(im, 6, 12, 26, 14, tl_mid)
    _fill(im, 15, 4, 17, 14, st_mid)
    _set(im, 8, 6, gl_hi)
    _set(im, 9, 5, gl_hi)
    _set(im, 19, 6, gl_hi)
    _set(im, 14, 9, st_hi)
    _set(im, 17, 9, st_hi)
    # Threshold
    _fill(im, 1, 14, 31, 15, cw_hi)
    _fill(im, 1, 15, 31, 16, cw_lo)
    return im


def _make_ge_door_manor_1x1() -> Image.Image:
    """16x16 ivory-stone manor garden door with oval crystal glass & teal hood."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    st_out, st_hi = rc("steel", 0), rc("steel", 5)
    cw_lo, cw_mid, cw_hi = rc("coolwhite", 1), rc("coolwhite", 3), rc("coolwhite", 5)
    tl_mid, tl_hi = rc("teal", 3), rc("teal", 5)
    gl_mid, gl_hi = rc("glass", 4), rc("glass", 6)

    _fill(im, 2, 0, 14, 2, tl_mid)
    _fill(im, 3, 1, 13, 2, tl_hi)
    _fill(im, 2, 2, 14, 16, st_out)
    _fill(im, 3, 3, 5, 14, cw_hi)
    _fill(im, 11, 3, 13, 14, cw_mid)
    _fill(im, 5, 3, 11, 14, tl_mid)
    _fill(im, 6, 4, 10, 9, gl_mid)
    _set(im, 7, 5, gl_hi)
    _set(im, 9, 10, st_hi)
    _fill(im, 1, 14, 15, 15, cw_hi)
    _fill(im, 1, 15, 15, 16, cw_lo)
    return im


def _make_ge_awning_crystal_fan_2x1() -> Image.Image:
    """32x16 Victorian curved crystal-glass & wrought-iron marquise canopy."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_mid, st_hi = rc("steel", 0), rc("steel", 3), rc("steel", 6)
    tl_mid, tl_hi = rc("teal", 3), rc("teal", 5)
    gl_lo, gl_mid, gl_hi = rc("glass", 3), rc("glass", 5), rc("glass", 6)

    # Arched crest rail (y=3..5)
    _fill(im, 4, 3, 28, 4, st_out)
    _fill(im, 2, 4, 30, 5, tl_hi)
    # Ribbed crystal glass canopy (y=5..11)
    for y in range(5, 11):
        for x in range(1, 31):
            if x in (1, 30):
                col = st_out
            elif x % 4 == 0:
                col = st_mid
            elif y == 5 or (x + y) % 5 == 0:
                col = gl_hi
            elif y >= 9:
                col = gl_lo
            else:
                col = gl_mid
            _set(im, x, y, col)
    # Filigree wrought-iron & teal valance + cast shadow
    for x in range(1, 31):
        _set(im, x, 11, st_hi if x % 3 == 0 else tl_mid)
        _set(im, x, 12, st_out if x % 2 == 0 else tl_hi)
    _fill(im, 3, 13, 29, 14, rc("ink", 1))
    return im


def _make_ge_awning_trellis_vine_2x1() -> Image.Image:
    """32x16 wrought-iron pergola trellis canopy draped with conservatory vines."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_mid, st_hi = rc("steel", 0), rc("steel", 3), rc("steel", 5)
    fl_dk, fl_mid, fl_hi = rc("foliage", 2), rc("foliage", 4), rc("green", 5)
    pk_hi, wh_hi = rc("pink", 4), rc("white", 6)

    # Iron pergola ledger & cross slats (y=4..10)
    _fill(im, 1, 4, 31, 10, st_out)
    _fill(im, 2, 5, 30, 9, st_mid)
    for x in range(3, 29, 4):
        _fill(im, x, 4, x + 2, 10, st_hi)
    # Cascading botanical vines & blossoms interwoven across trellis (y=5..13)
    for y in range(5, 12):
        for x in range(2, 30):
            if (x * 5 + y * 3) % 3 != 0:
                _set(im, x, y, fl_hi if y < 8 and (x + y) % 2 == 0 else fl_mid)
            elif y >= 9:
                _set(im, x, y, fl_dk)
    for bx in (5, 11, 18, 25):
        _set(im, bx, 7, pk_hi)
        _set(im, bx + 2, 8, wh_hi)
        # Hanging vine tendrils connected at y=12
        _fill(im, bx, 12, bx + 2, 13, fl_mid)
    return im


def _make_ge_sign_estate_crest_2x1() -> Image.Image:
    """32x16 carved ivory-stone & patinated-teal botanical estate frieze sign."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    cw_lo, cw_mid, cw_hi = rc("coolwhite", 1), rc("coolwhite", 3), rc("coolwhite", 5)
    tl_lo, tl_mid, tl_hi = rc("teal", 1), rc("teal", 3), rc("teal", 5)
    fl_hi = rc("green", 4)
    wh_hi = rc("white", 6)

    _fill(im, 1, 3, 31, 13, cw_lo)
    _fill(im, 2, 4, 30, 12, cw_hi)
    _fill(im, 3, 5, 29, 11, tl_lo)
    # Central crystal-and-fern botanical crest medallion
    _fill(im, 13, 4, 19, 12, tl_mid)
    _fill(im, 14, 5, 18, 11, rc("glass", 5))
    _fill(im, 15, 6, 17, 10, fl_hi)
    _set(im, 15, 6, wh_hi)
    # Silvered serif plaque bars
    for gx in (5, 8, 11, 20, 23, 26):
        _fill(im, gx, 7, gx + 2, 9, wh_hi)
        _set(im, gx, 6, tl_hi)
    _fill(im, 2, 11, 30, 12, cw_mid)
    return im


def _make_ge_sign_hanging_terrarium_1x1() -> Image.Image:
    """16x16 wrought-iron scroll bracket suspending a glowing crystal Wardian terrarium."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    st_out, st_mid, st_hi = rc("steel", 0), rc("steel", 3), rc("steel", 5)
    tl_mid, tl_hi = rc("teal", 3), rc("teal", 5)
    gl_mid, gl_hi = rc("glass", 4), rc("glass", 6)
    fl_mid, fl_hi = rc("foliage", 3), rc("green", 5)

    # Wall plate & top scroll arm (x=0..11, y=2..12)
    _fill(im, 0, 2, 2, 12, st_out)
    _fill(im, 1, 3, 11, 5, st_out)
    _fill(im, 2, 3, 10, 4, st_hi)
    _fill(im, 2, 5, 4, 7, st_mid)
    # Hanging chain & teal lantern cap at x=8..10
    _fill(im, 8, 5, 10, 7, st_out)
    _fill(im, 6, 6, 12, 8, tl_mid)
    _fill(im, 7, 6, 11, 7, tl_hi)
    # Crystal Wardian globe with glowing emerald fern inside (x=5..13, y=8..14)
    _fill(im, 5, 8, 13, 13, st_out)
    _fill(im, 6, 8, 12, 12, gl_mid)
    _fill(im, 7, 9, 11, 12, fl_mid)
    _set(im, 8, 9, fl_hi)
    _set(im, 9, 10, fl_hi)
    _set(im, 6, 8, gl_hi)
    _set(im, 7, 8, gl_hi)
    # Bottom teal finial
    _fill(im, 7, 13, 11, 14, tl_mid)
    _fill(im, 8, 14, 10, 15, st_out)
    return im


def _make_ge_sign_botanical_blade_1x2() -> Image.Image:
    """16x32 vertical wrought-iron & patinated-teal conservatory blade sign."""
    im = Image.new("RGBA", (16, 32), TRANSPARENT)
    st_out, st_hi = rc("steel", 0), rc("steel", 5)
    tl_lo, tl_mid, tl_hi = rc("teal", 1), rc("teal", 3), rc("teal", 5)
    fl_hi = rc("green", 5)
    wh_hi = rc("white", 6)

    for by in (5, 23):
        _fill(im, 0, by, 5, by + 3, st_out)
        _fill(im, 1, by + 1, 4, by + 2, st_hi)

    _fill(im, 4, 2, 14, 29, st_out)
    _fill(im, 5, 3, 13, 28, tl_mid)
    _fill(im, 5, 3, 13, 4, tl_hi)
    _fill(im, 6, 5, 12, 26, tl_lo)
    # Botanical leaf emblem + crisp ivory lettering blocks
    _fill(im, 7, 6, 11, 11, fl_hi)
    _set(im, 8, 6, wh_hi)
    for gy in (13, 17, 21):
        _fill(im, 7, gy, 11, gy + 2, wh_hi)
    _fill(im, 7, 29, 11, 31, st_hi)
    return im


def _make_ge_prop_lantern_cupola_2x2() -> Image.Image:
    """32x32 grounded Kew-style iron-and-crystal Palm-House lantern cupola."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    st = ramp("steel")
    gl = ramp("glass")
    tl = ramp("teal")
    cw = ramp("coolwhite")
    fl = ramp("foliage")
    gr = ramp("green")

    # Teal spire finial (y=1..4)
    _fill(im, 15, 1, 17, 4, tl[5])
    _fill(im, 14, 3, 18, 4, tl[3])

    # Upper bell-curved crystal dome (y=4..14)
    spans = [
        (4, 12, 20), (5, 10, 22), (6, 8, 24), (7, 7, 25),
        (8, 6, 26), (9, 5, 27), (10, 5, 27), (11, 4, 28),
        (12, 4, 28), (13, 3, 29),
    ]
    for y, x0, x1 in spans:
        _fill(im, x0, y, x1, y + 1, st[0])
        for x in range(x0 + 1, x1 - 1):
            if (x - 16) % 4 == 0:
                col = st[3]
            elif x < 13:
                col = gl[6] if y < 9 else gl[5]
            elif x < 20:
                col = gl[4]
            else:
                col = gl[2]
            _set(im, x, y, col)

    # Patinated teal clerestory gallery ring (y=14..16)
    _fill(im, 2, 14, 30, 16, st[0])
    _fill(im, 3, 14, 29, 15, tl[5])
    _fill(im, 3, 15, 29, 16, tl[3])

    # Glazed conservatory drum housing tall tropical palm crown inside (y=16..27)
    _fill(im, 3, 16, 29, 28, st[0])
    _fill(im, 4, 16, 28, 27, gl[4])
    # Tropical tree canopy glimpsed inside crystal drum
    _fill(im, 8, 19, 24, 27, fl[3])
    _fill(im, 10, 18, 22, 24, fl[5])
    _fill(im, 12, 17, 19, 21, gr[4])
    # Iron mullions & glass diagonal reflections in front of foliage
    for mx in (8, 12, 16, 20, 24):
        _fill(im, mx, 16, mx + 1, 27, st[3])
    for s in range(6):
        _set(im, 5 + s, 23 - s, gl[6])
        _set(im, 17 + s, 23 - s, gl[6])

    # Grounded ivory-slate masonry base curb (y=27..32)
    _fill(im, 2, 27, 30, 29, cw[5])
    _fill(im, 2, 29, 30, 31, cw[2])
    _fill(im, 2, 31, 30, 32, st[0])
    return im


def _make_ge_prop_ridge_skylight_2x1() -> Image.Image:
    """32x16 grounded pitched crystal conservatory skylight with teal cresting."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_mid, st_hi = rc("steel", 0), rc("steel", 3), rc("steel", 5)
    tl_mid, tl_hi = rc("teal", 3), rc("teal", 5)
    cw_mid, cw_hi = rc("coolwhite", 3), rc("coolwhite", 5)
    gl_lo, gl_mid, gl_hi = rc("glass", 3), rc("glass", 5), rc("glass", 6)

    # Teal filigree ridge crest (y=2..4)
    _fill(im, 3, 2, 29, 4, tl_mid)
    for rx in range(4, 28, 2):
        _set(im, rx, 2, tl_hi)
    # Pitched crystal skylight panes (y=4..12)
    _fill(im, 2, 4, 30, 13, st_out)
    _fill(im, 3, 4, 29, 12, gl_mid)
    _fill(im, 3, 4, 29, 6, gl_hi)
    _fill(im, 3, 10, 29, 12, gl_lo)
    for mx in range(7, 28, 4):
        _fill(im, mx, 4, mx + 1, 12, st_mid)
    # Grounded ivory-stone curb (y=12..16)
    _fill(im, 1, 12, 31, 13, cw_hi)
    _fill(im, 1, 13, 31, 15, cw_mid)
    _fill(im, 1, 15, 31, 16, st_out)
    _set(im, 2, 12, st_hi)
    return im


def _make_ge_prop_oct_gazebo_1x2() -> Image.Image:
    """16x32 grounded slender octagonal glass belvedere turret with teal spire."""
    im = Image.new("RGBA", (16, 32), TRANSPARENT)
    tl = ramp("teal")
    st = ramp("steel")
    gl = ramp("glass")
    cw = ramp("coolwhite")
    fl = ramp("foliage")

    # Teal copper spire cap (y=1..11)
    _fill(im, 7, 1, 9, 4, tl[5])
    for y in range(4, 11):
        half = 2 + (y - 4) * 4 // 6
        _fill(im, 8 - half, y, 8 + half, y + 1, tl[0])
        _fill(im, 8 - half + 1, y, 8, y + 1, tl[5])
        _fill(im, 8, y, 8 + half - 1, y + 1, tl[3])

    # Glazed octagonal lantern body (y=11..24)
    _fill(im, 3, 11, 13, 25, st[0])
    _fill(im, 4, 11, 12, 12, cw[5])
    _fill(im, 4, 12, 12, 24, gl[4])
    _fill(im, 6, 18, 10, 24, fl[4])
    _fill(im, 7, 12, 9, 24, st[3])
    _set(im, 5, 14, gl[6])
    _set(im, 5, 15, gl[6])

    # Grounded ivory-slate plinth (y=24..32)
    _fill(im, 2, 24, 14, 31, cw[2])
    _fill(im, 3, 24, 13, 26, cw[5])
    _fill(im, 3, 26, 7, 30, cw[4])
    _fill(im, 2, 31, 14, 32, st[0])
    return im


def _make_ge_prop_steam_humidifier_1x1() -> Image.Image:
    """16x16 grounded antique-bronze & teal conservatory steam-humidifier dome vent."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    tl = ramp("teal")
    bz = ramp("cha")
    cw = ramp("coolwhite")
    st = ramp("steel")

    _fill(im, 6, 2, 10, 4, tl[5])
    _fill(im, 4, 4, 12, 8, tl[0])
    _fill(im, 5, 4, 11, 7, tl[4])
    _set(im, 5, 4, tl[5])
    # Bronze condenser cylinder & gauge
    _fill(im, 5, 8, 11, 13, bz[2])
    _fill(im, 6, 8, 10, 12, bz[5])
    _set(im, 6, 9, bz[7])
    _set(im, 8, 10, rc("glass", 6))
    # Grounded stone pad
    _fill(im, 3, 13, 13, 15, cw[4])
    _fill(im, 3, 15, 13, 16, st[0])
    return im


def build_greenhouse_estate() -> list[tuple[str, Image.Image, str, str, str]]:
    parts: list[tuple[str, Image.Image, str, str, str]] = []
    parts.extend(_build_ge_roofs())   # 10
    parts.extend(_build_ge_walls())   # 14
    # 5 Windows
    parts.extend([
        ("sp_ge_win_botanical_box", _make_ge_win_botanical_box(), "window", "window", "Arched conservatory manor window with lush botanical flowerbox"),
        ("sp_ge_win_conservatory_arch", _make_ge_win_conservatory_arch(), "window", "window", "Gothic-arched crystal conservatory window with iron tracery"),
        ("sp_ge_win_oriel_bay_2x1", _make_ge_win_oriel_bay_2x1(), "window", "window", "Projecting 2x1 Wardian crystal bay window with indoor ferns"),
        ("sp_ge_win_manor_casement", _make_ge_win_manor_casement(), "window", "window", "Refined ivory-slate Victorian manor casement window"),
        ("sp_ge_win_herbarium_lit", _make_ge_win_herbarium_lit(), "window", "window", "Softly illuminated evening herbarium study window with fern silhouette"),
    ])
    # 3 Doors
    parts.extend([
        ("sp_ge_door_conservatory_2x2", _make_ge_door_conservatory_2x2(), "door_cavity", "door", "Grand 2x2 arched crystal conservatory double portal"),
        ("sp_ge_door_conservatory_2x1", _make_ge_door_conservatory_2x1(), "door_cavity", "door", "Arched 2x1 iron-and-glass conservatory double entrance"),
        ("sp_ge_door_manor_1x1", _make_ge_door_manor_1x1(), "door_cavity", "door", "1x1 ivory-stone & patinated-teal garden door"),
    ])
    # 2 Awnings
    parts.extend([
        ("sp_ge_awning_crystal_fan_2x1", _make_ge_awning_crystal_fan_2x1(), "prop_addon", "awning", "Curved crystal glass & wrought-iron marquise canopy 2x1"),
        ("sp_ge_awning_trellis_vine_2x1", _make_ge_awning_trellis_vine_2x1(), "prop_addon", "awning", "Wrought-iron trellis pergola canopy draped with vines 2x1"),
    ])
    # 3 Signs
    parts.extend([
        ("sp_ge_sign_estate_crest_2x1", _make_ge_sign_estate_crest_2x1(), "prop_addon", "sign", "Carved ivory-stone & teal botanical estate plaque 2x1"),
        ("sp_ge_sign_hanging_terrarium_1x1", _make_ge_sign_hanging_terrarium_1x1(), "prop_addon", "sign", "Bracketed crystal Wardian lantern terrarium sign 1x1"),
        ("sp_ge_sign_botanical_blade_1x2", _make_ge_sign_botanical_blade_1x2(), "prop_addon", "sign", "Vertical patinated-teal conservatory blade sign 1x2"),
    ])
    # 4 Grounded Rooftop Props
    parts.extend([
        ("sp_ge_prop_lantern_cupola_2x2", _make_ge_prop_lantern_cupola_2x2(), "prop_addon", "prop", "Grounded 2x2 crystal-and-iron Palm-House lantern cupola"),
        ("sp_ge_prop_ridge_skylight_2x1", _make_ge_prop_ridge_skylight_2x1(), "prop_addon", "prop", "Grounded 2x1 pitched crystal conservatory rooftop skylight"),
        ("sp_ge_prop_oct_gazebo_1x2", _make_ge_prop_oct_gazebo_1x2(), "prop_addon", "prop", "Grounded 1x2 octagonal crystal belvedere rooftop turret"),
        ("sp_ge_prop_steam_humidifier_1x1", _make_ge_prop_steam_humidifier_1x1(), "prop_addon", "prop", "Grounded 1x1 bronze & teal conservatory steam-mister vent"),
    ])
    return parts


# ===========================================================================
# DISTRICT 3: RAIL FOUNDRY (`rail_foundry`, prefix `sp_rf_`, 41 parts)
# Arched iron-and-glass Victorian train-shed roofs, heavy foundry stone &
# soot brick, wide roundhouse arched rolling doors, tall industrial windows,
# station clock signboards, rooftop water towers & clerestory vents.
# ===========================================================================


def _build_rf_roofs() -> list[tuple[str, Image.Image, str, str, str]]:
    out: list[tuple[str, Image.Image, str, str, str]] = []
    # Arched iron-and-glass Victorian train-shed roof (kawara + steel + smoky glass)
    tiles = make_sloped_roof_set("kawara", "steel", pattern="corrugated")
    st_out, st_lo, st_mid, st_hi = rc("steel", 1), rc("steel", 2), rc("steel", 4), rc("steel", 6)
    kw_lo, kw_mid, kw_hi = rc("kawara", 2), rc("kawara", 4), rc("kawara", 6)
    gl_dk, gl_mid, gl_hi = rc("glass", 1), rc("glass", 3), rc("glass", 5)

    for key, im in tiles.items():
        is_ridge = key.startswith("ridge_")
        is_eave = key.startswith("eave_")
        x0 = 2 if key.endswith("_l") else 0
        x1 = 14 if key.endswith("_r") else 16
        y0 = 7 if is_ridge else 0
        y1 = 12 if is_eave else 16

        # Heavy riveted cast-iron arch ribs every 5px + smoky clerestory glass bays on slope_mA/mB
        for y in range(y0, y1):
            for x in range(x0, x1):
                if x % 5 == 0:
                    col = st_lo
                elif x % 5 == 1:
                    col = st_hi if y % 4 != 0 else kw_hi
                elif key in ("slope_mA", "slope_mB") and 2 <= y <= 13:
                    # Smoky industrial train-shed skylight bays!
                    col = gl_hi if (x + y) % 5 == 0 else (gl_dk if y < 5 else gl_mid)
                else:
                    col = kw_mid if y % 3 != 0 else kw_lo
                _set(im, x, y, col)

        if is_ridge:
            rx0 = 2 if key == "ridge_l" else 0
            rx1 = 14 if key == "ridge_r" else 16
            _fill(im, rx0, 2, rx1, 3, st_out)
            _fill(im, rx0, 3, rx1, 5, st_hi)
            for rx in range(rx0 + 1, rx1 - 1, 3):
                _set(im, rx, 4, st_lo)  # raised clerestory monitor rivets
            _fill(im, rx0, 5, rx1, 7, kw_mid)

        if is_eave:
            ex0 = 2 if key == "eave_l" else 0
            ex1 = 14 if key == "eave_r" else 16
            _fill(im, ex0, 12, ex1, 13, st_hi)
            _fill(im, ex0, 13, ex1, 15, st_lo)
            for ex in range(ex0 + 1, ex1 - 1, 4):
                _set(im, ex, 13, st_mid)
            _fill(im, ex0, 15, ex1, 16, st_out)

    for suf, im in tiles.items():
        out.append((
            f"sp_rf_roof_trainshed_{suf}",
            im,
            "structural",
            "roof",
            "Victorian arched iron-and-glass train-shed roof with riveted ribs",
        ))
    return out


def _build_rf_walls() -> list[tuple[str, Image.Image, str, str, str]]:
    out: list[tuple[str, Image.Image, str, str, str]] = []

    # Wall A: Heavy soot-weathered foundry brick (`brick` + `pavement` + iron tie-plates)
    soot = make_wall_set("brick", "pavement", texture="brick", plinth_ramp="pavement")
    pv_lo, pv_mid, pv_hi = rc("pavement", 1), rc("pavement", 3), rc("pavement", 5)
    ku_lo, ku_mid = rc("kuro", 2), rc("kuro", 4)
    st_hi = rc("steel", 5)

    for k in ("l", "gf_l"):
        im = soot[k]
        max_y = 10 if k.startswith("gf") else 14
        for qy in (2, 6, 10):
            if qy + 2 <= max_y:
                _fill(im, 1, qy, 4, qy + 2, pv_hi)
                _set(im, 3, qy + 1, pv_mid)
    for k in ("r", "gf_r"):
        im = soot[k]
        max_y = 10 if k.startswith("gf") else 14
        for qy in (2, 6, 10):
            if qy + 2 <= max_y:
                _fill(im, 12, qy, 15, qy + 2, pv_mid)
                _set(im, 14, qy + 1, pv_lo)
    # Cast-iron tie-rod star anchor plate & soot weathering on mB
    mb = soot["mB"]
    _fill(mb, 6, 6, 10, 10, ku_lo)
    _fill(mb, 7, 5, 9, 11, ku_mid)
    _fill(mb, 5, 7, 11, 9, ku_mid)
    _set(mb, 7, 7, st_hi)
    for suf, im in soot.items():
        out.append((
            f"sp_rf_wall_sootbrick_{suf}",
            im,
            "structural",
            "wall",
            "Soot-weathered Victorian foundry brick wall with iron tie-plates & basalt plinth",
        ))

    # Wall B: Charcoal-slate foundry stone & riveted cast-iron girder wall (`kuro`/`pavement`/`steel`)
    # Carefully balanced mid-tones (kuro[3..6], pavement[2..5]) so dark0Ratio stays low & crisp!
    iron = make_wall_set("pavement", "steel", texture="stone_ashlar", plinth_ramp="kuro")
    ku_edge, ku_sh, ku_body, ku_hi = rc("kuro", 1), rc("kuro", 2), rc("kuro", 4), rc("kuro", 6)
    st_lo, st_mid = rc("steel", 2), rc("steel", 4)
    for k, im in iron.items():
        is_gf = k.startswith("gf_")
        y_end = 11 if is_gf else 15
        x0 = 2 if k.endswith("_l") else 0
        x1 = 14 if k.endswith("_r") else 16
        # Riveted cast-iron horizontal top girder flange
        _fill(im, x0, 0, x1, 1, st_hi)
        _fill(im, x0, 1, x1, 2, st_lo)
        for rx in range(x0 + 1, x1 - 1, 3):
            _set(im, rx, 1, ku_hi)
        if k == "mB":
            # Vertical riveted steel I-beam column at x=7..9
            _fill(im, 6, 2, 10, y_end, ku_sh)
            _fill(im, 7, 2, 9, y_end, st_mid)
            for ry in range(3, y_end - 1, 3):
                _set(im, 7, ry, st_hi)
                _set(im, 8, ry, ku_body)
        if is_gf:
            _fill(im, x0, 11, x1, 12, st_hi)
            _fill(im, x0, 12, x1, 15, ku_body)
            _fill(im, x0, 14, x1, 15, ku_sh)
            _fill(im, x0, 15, x1, 16, ku_edge)
    for suf, im in iron.items():
        out.append((
            f"sp_rf_wall_ironstone_{suf}",
            im,
            "structural",
            "wall",
            "Heavy charcoal-slate foundry masonry & riveted cast-iron I-beam wall",
        ))

    return out


def _make_rf_win_tall_arch_1x2() -> Image.Image:
    """16x32 tall industrial arched foundry multipane window."""
    im = Image.new("RGBA", (16, 32), TRANSPARENT)
    ku_out, ku_lo, ku_mid = rc("kuro", 1), rc("kuro", 2), rc("kuro", 4)
    pv_hi = rc("pavement", 5)
    st_mid, st_hi = rc("steel", 3), rc("steel", 5)
    gl_dk, gl_mid, gl_hi = rc("glass", 1), rc("glass", 3), rc("glass", 5)

    # Tall arched iron-and-stone window frame (x=2..14, y=1..30)
    _fill(im, 5, 1, 11, 3, ku_out)
    _fill(im, 3, 3, 13, 6, ku_out)
    _fill(im, 2, 6, 14, 29, ku_out)
    # Stone keystone & arch trim
    _fill(im, 7, 1, 9, 3, pv_hi)
    _fill(im, 4, 3, 12, 5, ku_mid)
    # Tall multi-pane smoky glass field (x=4..12, y=5..27)
    _fill(im, 4, 5, 12, 27, gl_mid)
    _fill(im, 4, 5, 12, 8, gl_dk)
    # Cast-iron grid muntins
    for mx in (6, 9):
        _fill(im, mx, 5, mx + 1, 27, st_mid)
    for my in (9, 13, 17, 21, 24):
        _fill(im, 4, my, 12, my + 1, ku_lo)
    # Specular glints
    for s in range(4):
        _set(im, 5 + s, 16 - s, gl_hi)
        _set(im, 5 + s, 23 - s, gl_hi)
    # Heavy stone & iron sill (y=27..30)
    _fill(im, 1, 27, 15, 28, st_hi)
    _fill(im, 1, 28, 15, 29, ku_mid)
    _fill(im, 2, 29, 14, 30, ku_out)
    return im


def _make_rf_win_foundry_arch() -> Image.Image:
    """16x16 arched cast-iron multi-pane factory window."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    ku_out, ku_mid = rc("kuro", 1), rc("kuro", 4)
    st_mid, st_hi = rc("steel", 3), rc("steel", 5)
    gl_dk, gl_mid, gl_hi = rc("glass", 1), rc("glass", 3), rc("glass", 5)

    _fill(im, 4, 1, 12, 3, ku_out)
    _fill(im, 3, 3, 13, 13, ku_out)
    _fill(im, 5, 2, 11, 3, st_hi)
    _fill(im, 4, 3, 12, 12, gl_mid)
    _fill(im, 4, 3, 12, 5, gl_dk)
    _fill(im, 7, 3, 9, 12, st_mid)
    _fill(im, 4, 7, 12, 8, st_mid)
    _set(im, 5, 10, gl_hi)
    _set(im, 6, 9, gl_hi)
    _set(im, 10, 6, gl_hi)
    _fill(im, 2, 12, 14, 13, st_hi)
    _fill(im, 2, 13, 14, 14, ku_mid)
    _fill(im, 3, 14, 13, 15, ku_out)
    return im


def _make_rf_win_furnace_glow() -> Image.Image:
    """16x16 arched foundry window with muted copper-crimson furnace reflection (zero yellow/orange!)."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    ku_out, ku_mid = rc("kuro", 1), rc("kuro", 3)
    st_hi = rc("steel", 5)
    # Use brick/aka copper-rose ember tones — strictly zero yellow/orange!
    em_dk, em_mid, em_hi = rc("brick", 2), rc("aka", 5), rc("aka", 7)

    _fill(im, 4, 1, 12, 3, ku_out)
    _fill(im, 3, 3, 13, 13, ku_out)
    _fill(im, 4, 3, 12, 12, em_mid)
    _fill(im, 4, 3, 12, 5, em_dk)
    _fill(im, 5, 8, 11, 12, em_hi)
    # Iron grid bars silhouetted over furnace hearth glow
    _fill(im, 7, 3, 9, 12, ku_out)
    _fill(im, 4, 7, 12, 8, ku_out)
    _fill(im, 2, 12, 14, 13, st_hi)
    _fill(im, 2, 13, 14, 14, ku_mid)
    return im


def _make_rf_win_clerestory_2x1() -> Image.Image:
    """32x16 wide train-shed riveted iron-and-glass clerestory ribbon window."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    ku_out = rc("kuro", 1)
    st_lo, st_mid, st_hi = rc("steel", 2), rc("steel", 4), rc("steel", 6)
    gl_dk, gl_mid, gl_hi = rc("glass", 1), rc("glass", 3), rc("glass", 5)

    _fill(im, 1, 2, 31, 14, ku_out)
    _fill(im, 2, 3, 30, 4, st_hi)
    _fill(im, 2, 4, 30, 12, gl_mid)
    _fill(im, 2, 4, 30, 6, gl_dk)
    for mx in (8, 15, 23):
        _fill(im, mx, 3, mx + 2, 13, st_mid)
        _set(im, mx, 3, st_hi)
        _set(im, mx, 12, st_hi)
    for gx in (4, 11, 18, 26):
        _set(im, gx, 10, gl_hi)
        _set(im, gx + 1, 9, gl_hi)
    _fill(im, 1, 12, 31, 13, st_hi)
    _fill(im, 1, 13, 31, 14, st_lo)
    return im


def _make_rf_win_iron_louver() -> Image.Image:
    """16x16 heavy riveted cast-iron foundry exhaust louver window."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    ku_out, ku_lo = rc("kuro", 1), rc("kuro", 2)
    st_mid, st_hi = rc("steel", 3), rc("steel", 5)

    _fill(im, 2, 2, 14, 14, ku_out)
    _fill(im, 3, 3, 13, 13, st_mid)
    for y in range(4, 12, 2):
        _fill(im, 4, y, 12, y + 1, ku_lo)
        _fill(im, 4, y + 1, 12, y + 2, st_hi)
    _set(im, 3, 3, st_hi)
    _set(im, 12, 3, st_hi)
    _fill(im, 2, 13, 14, 14, st_hi)
    _fill(im, 3, 14, 13, 15, ku_out)
    return im


def _make_rf_door_roundhouse_2x2() -> Image.Image:
    """32x32 wide arched locomotive roundhouse rolling portal with iron rail tracks."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    ku_out, ku_lo, ku_mid = rc("kuro", 1), rc("kuro", 2), rc("kuro", 4)
    pv_mid, pv_hi = rc("pavement", 3), rc("pavement", 5)
    st_lo, st_mid, st_hi = rc("steel", 2), rc("steel", 4), rc("steel", 6)
    bz_mid, bz_hi = rc("cha", 4), rc("cha", 6)
    gl_dk, gl_mid, gl_hi = rc("glass", 1), rc("glass", 3), rc("glass", 5)

    # Massive roundhouse stone & riveted steel arch surround (x=1..31, y=1..32)
    _fill(im, 7, 1, 25, 3, ku_out)
    _fill(im, 4, 3, 28, 6, ku_out)
    _fill(im, 1, 6, 31, 32, ku_out)

    _fill(im, 8, 2, 24, 4, pv_hi)
    _fill(im, 5, 4, 27, 7, pv_hi)
    _fill(im, 2, 7, 6, 30, pv_hi)
    _fill(im, 26, 7, 30, 30, pv_mid)
    # Riveted steel keystone & haunch plates
    _fill(im, 14, 1, 18, 5, st_hi)
    _fill(im, 15, 2, 17, 4, bz_mid)

    # Smoky industrial radial fanlight transom (y=5..11)
    _fill(im, 8, 5, 24, 11, gl_mid)
    _fill(im, 6, 7, 26, 11, gl_mid)
    _fill(im, 8, 5, 24, 7, gl_dk)
    for mx in (11, 15, 20):
        _fill(im, mx, 5, mx + 1, 11, ku_lo)
    _set(im, 9, 9, gl_hi)
    _set(im, 10, 8, gl_hi)
    _set(im, 22, 8, gl_hi)

    # Heavy riveted steel rolling-door header beam (y=11..14)
    _fill(im, 6, 11, 26, 14, st_lo)
    _fill(im, 6, 12, 26, 13, st_hi)
    for rx in range(7, 25, 3):
        _set(im, rx, 12, ku_out)

    # Wide corrugated & iron-braced roundhouse double rolling doors (x=6..26, y=14..30)
    _fill(im, 6, 14, 26, 30, st_mid)
    for y in range(15, 29, 2):
        _fill(im, 6, y, 26, y + 1, st_lo)
    # Central meeting seam + antique-bronze lock wheel + small wired-glass inspection ports
    _fill(im, 15, 14, 17, 30, ku_out)
    for wx in (9, 20):
        _fill(im, wx, 16, wx + 3, 19, ku_out)
        _fill(im, wx + 1, 17, wx + 2, 18, gl_hi)
    _fill(im, 13, 22, 15, 24, bz_hi)
    _fill(im, 17, 22, 19, 24, bz_mid)

    # Flush granite threshold with twin gleaming steel locomotive rail tracks at x=10, 21!
    _fill(im, 1, 30, 31, 32, ku_mid)
    _fill(im, 1, 30, 31, 31, pv_mid)
    _fill(im, 9, 29, 11, 32, st_hi)
    _fill(im, 21, 29, 23, 32, st_hi)
    return im


def _make_rf_door_rolling_bay_2x1() -> Image.Image:
    """32x16 industrial riveted steel rolling freight shutter door."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    ku_out, ku_mid = rc("kuro", 1), rc("kuro", 4)
    st_lo, st_mid, st_hi = rc("steel", 2), rc("steel", 4), rc("steel", 6)
    bz_hi = rc("cha", 6)

    _fill(im, 2, 1, 30, 16, ku_out)
    _fill(im, 3, 2, 29, 5, st_lo)
    _fill(im, 3, 2, 29, 3, st_hi)
    for rx in range(5, 28, 4):
        _set(im, rx, 3, st_hi)
    _fill(im, 4, 5, 28, 14, st_mid)
    for y in range(6, 14, 2):
        _fill(im, 4, y, 28, y + 1, st_lo)
    _fill(im, 14, 11, 18, 13, bz_hi)
    _fill(im, 1, 14, 31, 15, st_hi)
    _fill(im, 1, 15, 31, 16, ku_mid)
    return im


def _make_rf_door_station_1x1() -> Image.Image:
    """16x16 heavy riveted iron & wired-glass station master door."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    ku_out, ku_mid = rc("kuro", 1), rc("kuro", 4)
    st_lo, st_mid, st_hi = rc("steel", 2), rc("steel", 4), rc("steel", 6)
    bz_hi = rc("cha", 6)
    gl_mid, gl_hi = rc("glass", 3), rc("glass", 5)

    _fill(im, 2, 0, 14, 2, st_lo)
    _fill(im, 3, 1, 13, 2, st_hi)
    _fill(im, 2, 2, 14, 16, ku_out)
    _fill(im, 3, 3, 5, 14, st_mid)
    _fill(im, 11, 3, 13, 14, st_lo)
    _fill(im, 5, 3, 11, 14, ku_mid)
    _fill(im, 6, 4, 10, 8, gl_mid)
    _set(im, 7, 5, gl_hi)
    _set(im, 9, 9, bz_hi)
    _fill(im, 1, 14, 15, 15, st_hi)
    _fill(im, 1, 15, 15, 16, ku_out)
    return im


def _make_rf_awning_platform_2x1() -> Image.Image:
    """32x16 Victorian railway platform iron-and-glass canopy with sawtooth valance."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    ku_out = rc("kuro", 1)
    st_lo, st_mid, st_hi = rc("steel", 2), rc("steel", 4), rc("steel", 6)
    cw_hi = rc("coolwhite", 5)
    gl_mid, gl_hi = rc("glass", 3), rc("glass", 5)

    _fill(im, 1, 4, 31, 5, ku_out)
    for y in range(5, 10):
        for x in range(1, 31):
            if x in (1, 30) or x % 5 == 0:
                col = st_lo if y > 7 else st_mid
            elif y == 5 or (x + y) % 4 == 0:
                col = gl_hi
            else:
                col = gl_mid
            _set(im, x, y, col)
    # Classic Victorian station white/steel sawtooth daggerboard valance (y=10..12)
    _fill(im, 1, 10, 31, 11, st_hi)
    for x in range(1, 31):
        _set(im, x, 11, cw_hi if x % 2 == 0 else st_mid)
        if x % 2 == 0:
            _set(im, x, 12, ku_out)
    _fill(im, 3, 12, 29, 13, ku_out)
    return im


def _make_rf_awning_corrugated_2x1() -> Image.Image:
    """32x16 heavy riveted corrugated iron loading-dock hood with stay chains."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    ku_out, ku_mid = rc("kuro", 1), rc("kuro", 3)
    st_lo, st_mid, st_hi = rc("steel", 2), rc("steel", 4), rc("steel", 6)

    # Diagonal stay-rod chains anchored at x=4, 27 (y=2..5, touching canopy at y=5)
    for cx in (4, 27):
        _fill(im, cx, 2, cx + 2, 5, ku_out)
        _set(im, cx, 2, st_hi)
        _set(im, cx + 1, 3, st_mid)

    _fill(im, 1, 5, 31, 12, ku_out)
    for y in range(6, 11):
        for x in range(2, 30):
            if x % 3 == 0:
                col = st_lo
            elif x % 3 == 1:
                col = st_hi if y < 8 else st_mid
            else:
                col = ku_mid
            _set(im, x, y, col)
    _fill(im, 2, 11, 30, 12, st_hi)
    _fill(im, 3, 12, 29, 13, ku_out)
    return im


def _make_rf_sign_station_clock_2x1() -> Image.Image:
    """32x16 Victorian railway terminus signboard with central station clock & bronze wings."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    ku_out, ku_mid = rc("kuro", 0), rc("kuro", 3)
    st_mid, st_hi = rc("steel", 4), rc("steel", 6)
    bz_lo, bz_mid, bz_hi = rc("cha", 3), rc("cha", 5), rc("cha", 7)
    cr_mid, cr_hi = rc("cream", 5), rc("cream", 6)

    # Horizontal cast-iron & bronze winged fascia board (x=1..31, y=4..12)
    _fill(im, 1, 4, 31, 12, ku_out)
    _fill(im, 2, 5, 30, 11, ku_mid)
    _fill(im, 2, 5, 30, 6, st_hi)
    # Winged antique-bronze destination bars on left & right
    for gx in (4, 7, 10, 21, 24, 27):
        _fill(im, gx, 7, gx + 2, 9, bz_hi)
    _fill(im, 3, 9, 11, 10, bz_lo)
    _fill(im, 21, 9, 29, 10, bz_lo)

    # Central projecting circular station clock (x=12..20, y=2..14)
    _fill(im, 12, 2, 20, 14, ku_out)
    _fill(im, 13, 3, 19, 13, bz_mid)
    _fill(im, 13, 3, 19, 4, bz_hi)
    _fill(im, 14, 4, 18, 12, cr_hi)
    _fill(im, 14, 11, 18, 12, cr_mid)
    _set(im, 16, 5, ku_out)
    _set(im, 16, 8, ku_out)
    _set(im, 16, 7, ku_out)
    _set(im, 17, 8, ku_out)
    _set(im, 11, 8, st_mid)
    _set(im, 20, 8, st_mid)
    return im


def _make_rf_sign_foundry_plaque_2x1() -> Image.Image:
    """32x16 riveted charcoal-iron & antique-bronze foundry nameplate."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    ku_out, ku_lo, ku_mid = rc("kuro", 0), rc("kuro", 2), rc("kuro", 4)
    st_hi = rc("steel", 6)
    bz_lo, bz_mid, bz_hi = rc("cha", 3), rc("cha", 5), rc("cha", 7)

    _fill(im, 1, 3, 31, 13, ku_out)
    _fill(im, 2, 4, 30, 12, ku_mid)
    _fill(im, 3, 5, 29, 11, ku_lo)
    # Corner steel rivets
    for rx in (3, 28):
        _set(im, rx, 5, st_hi)
        _set(im, rx, 10, st_hi)
    # Raised antique-bronze locomotive wheel emblem & foundry lettering bars
    _fill(im, 5, 6, 9, 10, bz_mid)
    _set(im, 6, 6, bz_hi)
    _set(im, 7, 8, ku_out)
    for gx in (11, 15, 19, 23, 26):
        _fill(im, gx, 6, gx + 2, 10, bz_hi)
        _set(im, gx + 1, 9, bz_lo)
    return im


def _make_rf_sign_platform_clock_1x1() -> Image.Image:
    """16x16 bracketed double-sided railway platform clock."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    ku_out = rc("kuro", 0)
    st_mid, st_hi = rc("steel", 4), rc("steel", 6)
    bz_mid, bz_hi = rc("cha", 5), rc("cha", 7)
    cr_hi = rc("cream", 6)

    # Top/left iron girder bracket (x=0..11, y=2..12)
    _fill(im, 0, 2, 2, 11, ku_out)
    _fill(im, 1, 2, 12, 4, ku_out)
    _fill(im, 2, 2, 11, 3, st_hi)
    _fill(im, 8, 4, 10, 6, st_mid)
    # Round bronze-bezel station clock (x=4..14, y=5..14)
    _fill(im, 4, 5, 14, 14, ku_out)
    _fill(im, 5, 5, 13, 13, bz_mid)
    _fill(im, 6, 5, 12, 6, bz_hi)
    _fill(im, 6, 6, 12, 12, cr_hi)
    _set(im, 9, 9, ku_out)
    _set(im, 9, 7, ku_out)
    _set(im, 9, 8, ku_out)
    _set(im, 11, 9, ku_out)
    return im


def _make_rf_prop_water_tower_2x2() -> Image.Image:
    """32x32 grounded Victorian railway riveted-iron & dark-timber elevated water tower."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    kw = ramp("kawara")
    st = ramp("steel")
    ku = ramp("kuro")
    bz = ramp("cha")
    dw = ramp("darkwood")
    pv = ramp("pavement")

    # Conical slate-iron roof cap & finial (y=1..9)
    _fill(im, 15, 1, 17, 3, st[6])
    for y in range(3, 9):
        half = 3 + (y - 3) * 2
        x0, x1 = max(4, 16 - half), min(28, 16 + half)
        _fill(im, x0, y, x1, y + 1, ku[1])
        for x in range(x0 + 1, x1 - 1):
            _set(im, x, y, kw[6] if x < 14 else (kw[4] if x < 20 else kw[2]))

    # Cylindrical dark-timber & bronze-stave tank bound with riveted steel hoops (x=6..26, y=9..21)
    _fill(im, 6, 9, 26, 21, ku[1])
    for y in range(9, 20):
        for x in range(7, 25):
            if y in (11, 15, 18):
                col = st[5] if x < 16 else st[3]  # steel tension hoops
            elif x % 3 == 0:
                col = dw[2]
            elif x < 13:
                col = bz[5]
            elif x < 19:
                col = bz[4]
            else:
                col = dw[3]
            _set(im, x, y, col)
    # Water-level gauge board on front of tank
    _fill(im, 15, 10, 17, 19, st[6])
    _set(im, 15, 13, rc("aka", 5))

    # Grounded steel trestle legs + cross-bracing + central supply standpipe (y=21..32)
    _fill(im, 5, 20, 27, 22, st[4])
    # Left leg, center standpipe, right leg
    _fill(im, 7, 22, 10, 31, ku[1])
    _fill(im, 8, 22, 9, 30, st[5])
    _fill(im, 14, 22, 18, 31, ku[1])
    _fill(im, 15, 22, 17, 30, st[4])
    _fill(im, 22, 22, 25, 31, ku[1])
    _fill(im, 23, 22, 24, 30, st[3])
    # Horizontal cross-girts connecting legs into 1 solid component
    _fill(im, 9, 25, 23, 27, st[3])
    # Grounded masonry footing pads at y=30..32
    _fill(im, 5, 30, 27, 31, pv[5])
    _fill(im, 5, 31, 27, 32, ku[1])
    return im


def _make_rf_prop_clerestory_vent_2x1() -> Image.Image:
    """32x16 grounded train-shed rooftop clerestory monitor vent."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    ku_out, ku_lo = rc("kuro", 1), rc("kuro", 2)
    st_lo, st_mid, st_hi = rc("steel", 2), rc("steel", 4), rc("steel", 6)
    kw_mid, kw_hi = rc("kawara", 4), rc("kawara", 6)
    gl_mid, gl_hi = rc("glass", 3), rc("glass", 5)

    # Pitched steel monitor roof cap (y=3..7)
    _fill(im, 3, 3, 29, 4, ku_out)
    _fill(im, 2, 4, 30, 6, kw_hi)
    _fill(im, 2, 6, 30, 7, kw_mid)
    # Clerestory glass & exhaust louver band (y=7..13)
    _fill(im, 3, 7, 29, 13, ku_out)
    for px0 in (4, 11, 18, 24):
        _fill(im, px0, 8, px0 + 4, 12, gl_mid)
        _set(im, px0, 8, gl_hi)
    for mx in (9, 16, 22):
        _fill(im, mx, 7, mx + 2, 13, st_mid)
    # Grounded riveted curb flange (y=13..16)
    _fill(im, 2, 13, 30, 14, st_hi)
    _fill(im, 2, 14, 30, 15, st_lo)
    _fill(im, 2, 15, 30, 16, ku_lo)
    return im


def _make_rf_prop_smokestack_1x2() -> Image.Image:
    """16x32 grounded foundry soot-brick & iron-banded smokestack (zero floating smoke!)."""
    im = Image.new("RGBA", (16, 32), TRANSPARENT)
    ku = ramp("kuro")
    st = ramp("steel")
    br = ramp("brick")
    bz = ramp("cha")
    pv = ramp("pavement")

    # Flared cast-iron crown & dark flue mouth (y=1..7)
    _fill(im, 3, 1, 13, 5, ku[1])
    _fill(im, 4, 2, 12, 4, st[5])
    _fill(im, 5, 2, 11, 3, ku[0])
    _fill(im, 4, 5, 12, 7, bz[5])

    # Tall tapered brick & iron-hooped stack shaft (y=7..27)
    _fill(im, 4, 7, 12, 27, ku[1])
    for y in range(7, 27):
        for x in range(5, 11):
            if y in (11, 17, 22):
                col = st[5] if x < 8 else st[3]
            elif x < 7:
                col = br[5] if (x + y) % 3 != 0 else br[4]
            elif x < 9:
                col = br[3]
            else:
                col = br[2]
            _set(im, x, y, col)

    # Heavy grounded foundry masonry pedestal (y=27..32)
    _fill(im, 2, 27, 14, 32, ku[1])
    _fill(im, 3, 27, 13, 28, pv[5])
    _fill(im, 3, 28, 13, 31, pv[3])
    _fill(im, 3, 28, 7, 31, pv[4])
    return im


def _make_rf_prop_turbine_vent_1x1() -> Image.Image:
    """16x16 grounded heavy cast-iron rotary foundry exhaust ventilator."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    ku_out = rc("kuro", 1)
    st_lo, st_mid, st_hi = rc("steel", 2), rc("steel", 4), rc("steel", 6)
    kw_mid = rc("kawara", 4)

    _fill(im, 6, 2, 10, 3, ku_out)
    _fill(im, 3, 3, 13, 10, ku_out)
    for x in range(4, 12):
        col = st_hi if x % 2 == 0 and x < 9 else (kw_mid if x % 2 == 0 else st_lo)
        _fill(im, x, 4, x + 1, 9, col)
    _fill(im, 5, 4, 11, 5, st_hi)
    # Flanged cylindrical neck & grounded roof plate
    _fill(im, 5, 10, 11, 14, ku_out)
    _fill(im, 6, 10, 10, 13, st_mid)
    _fill(im, 3, 13, 13, 15, st_hi)
    _fill(im, 3, 14, 13, 16, ku_out)
    return im


def build_rail_foundry() -> list[tuple[str, Image.Image, str, str, str]]:
    parts: list[tuple[str, Image.Image, str, str, str]] = []
    parts.extend(_build_rf_roofs())   # 10
    parts.extend(_build_rf_walls())   # 14
    # 5 Windows
    parts.extend([
        ("sp_rf_win_tall_arch_1x2", _make_rf_win_tall_arch_1x2(), "window", "window", "Tall 1x2 arched cast-iron multi-pane foundry window"),
        ("sp_rf_win_foundry_arch", _make_rf_win_foundry_arch(), "window", "window", "1x1 arched cast-iron factory multipane window"),
        ("sp_rf_win_furnace_glow", _make_rf_win_furnace_glow(), "window", "window", "Arched foundry window with muted copper-rose furnace reflection"),
        ("sp_rf_win_clerestory_2x1", _make_rf_win_clerestory_2x1(), "window", "window", "Wide 2x1 riveted steel train-shed clerestory ribbon window"),
        ("sp_rf_win_iron_louver", _make_rf_win_iron_louver(), "window", "window", "Heavy cast-iron industrial exhaust louver shutter window"),
    ])
    # 3 Doors
    parts.extend([
        ("sp_rf_door_roundhouse_2x2", _make_rf_door_roundhouse_2x2(), "door_cavity", "door", "Wide 2x2 arched locomotive roundhouse rolling portal with rail tracks"),
        ("sp_rf_door_rolling_bay_2x1", _make_rf_door_rolling_bay_2x1(), "door_cavity", "door", "2x1 riveted steel rolling freight shutter door"),
        ("sp_rf_door_station_1x1", _make_rf_door_station_1x1(), "door_cavity", "door", "1x1 riveted iron & wired-glass station master door"),
    ])
    # 2 Awnings
    parts.extend([
        ("sp_rf_awning_platform_2x1", _make_rf_awning_platform_2x1(), "prop_addon", "awning", "Victorian railway platform iron-and-glass sawtooth canopy 2x1"),
        ("sp_rf_awning_corrugated_2x1", _make_rf_awning_corrugated_2x1(), "prop_addon", "awning", "Heavy corrugated iron loading-dock hood with stay chains 2x1"),
    ])
    # 3 Signs
    parts.extend([
        ("sp_rf_sign_station_clock_2x1", _make_rf_sign_station_clock_2x1(), "prop_addon", "sign", "Victorian railway terminus signboard with central station clock 2x1"),
        ("sp_rf_sign_foundry_plaque_2x1", _make_rf_sign_foundry_plaque_2x1(), "prop_addon", "sign", "Riveted charcoal-iron & antique-bronze foundry nameplate 2x1"),
        ("sp_rf_sign_platform_clock_1x1", _make_rf_sign_platform_clock_1x1(), "prop_addon", "sign", "Bracketed railway platform station clock 1x1"),
    ])
    # 4 Grounded Rooftop Props
    parts.extend([
        ("sp_rf_prop_water_tower_2x2", _make_rf_prop_water_tower_2x2(), "prop_addon", "prop", "Grounded 2x2 riveted-iron & dark-timber railway water tower"),
        ("sp_rf_prop_clerestory_vent_2x1", _make_rf_prop_clerestory_vent_2x1(), "prop_addon", "prop", "Grounded 2x1 train-shed rooftop clerestory monitor vent"),
        ("sp_rf_prop_smokestack_1x2", _make_rf_prop_smokestack_1x2(), "prop_addon", "prop", "Grounded 1x2 soot-brick & iron-banded foundry smokestack"),
        ("sp_rf_prop_turbine_vent_1x1", _make_rf_prop_turbine_vent_1x1(), "prop_addon", "prop", "Grounded 1x1 cast-iron rotary foundry exhaust ventilator"),
    ])
    return parts


# ===========================================================================
# Persist, Verify & 2-Layer Assembly Smoke Test + 2x QA Contact Sheet
# ===========================================================================


def _persist_district(
    district: str,
    prefix: str,
    parts: list[tuple[str, Image.Image, str, str, str]],
) -> tuple[dict[str, Any], ModernPartLibrary]:
    assert 35 <= len(parts) <= 42, f"{district}: expected 35..42 parts, got {len(parts)}"
    out_dir = SP_SHARED_ROOT / district
    out_dir.mkdir(parents=True, exist_ok=True)

    # Remove stale PNGs if script is re-run after renaming any part
    expected_files = {f"{pid}.png" for pid, *_ in parts}
    for old_png in out_dir.glob("*.png"):
        if old_png.name not in expected_files:
            old_png.unlink()

    seen: set[str] = set()
    index_entries: list[dict[str, Any]] = []
    for pid, im, role, cat, desc in parts:
        assert pid.startswith(prefix), f"{district}: part '{pid}' must start with '{prefix}'"
        assert pid not in seen, f"{district}: duplicate part '{pid}'"
        seen.add(pid)

        _check_single_component(im, pid)
        _check_no_garish_yellow(im, pid)
        info = verify_modern_part(im, pid)
        assert info["dark0Ratio"] <= 0.32, f"{pid}: dark0Ratio={info['dark0Ratio']} exceeds 0.32"
        save_modern_part(im, out_dir / f"{pid}.png", check_dark0=True)

        index_entries.append({
            "id": pid,
            "file": f"{pid}.png",
            "role": role,
            "category": cat,
            "w": info["w"],
            "h": info["h"],
            "pxSize": [im.width, im.height],
            "opaquePx": info["opaquePx"],
            "dark0Ratio": info["dark0Ratio"],
            "description": desc,
        })

    # Verify loading & role inference via ModernPartLibrary
    lib = ModernPartLibrary(regions=[], extra_part_dirs=[out_dir])
    for entry in index_entries:
        pid = entry["id"]
        assert pid in lib.part_images, f"{district}: ModernPartLibrary failed to load '{pid}'"
        assert lib.part_roles[pid] == entry["role"], (
            f"{pid}: role mismatch index='{entry['role']}' vs inferred='{lib.part_roles[pid]}'"
        )

    families = {
        "decks": [e["id"] for e in index_entries if e["category"] == "deck"],
        "roofs": [e["id"] for e in index_entries if e["category"] == "roof"],
        "walls": [e["id"] for e in index_entries if e["category"] == "wall"],
        "windows": [e["id"] for e in index_entries if e["category"] == "window"],
        "doors": [e["id"] for e in index_entries if e["category"] == "door"],
        "awnings": [e["id"] for e in index_entries if e["category"] == "awning"],
        "signs": [e["id"] for e in index_entries if e["category"] == "sign"],
        "props": [e["id"] for e in index_entries if e["category"] == "prop"],
    }

    index_doc = {
        "district": district,
        "region": district,
        "prefix": prefix,
        "count": len(index_entries),
        "palette": "harness/building-gen/palettes/fable-city.json",
        "families": families,
        "parts": index_entries,
    }
    (out_dir / "parts_index.json").write_text(
        json.dumps(index_doc, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return index_doc, lib


def _row_stamps(left_p: str, mids: list[str], right_p: str, y: int, w: int) -> list[dict[str, Any]]:
    st: list[dict[str, Any]] = [{"part": left_p, "x": 0, "y": y}]
    for idx, x in enumerate(range(1, w - 1)):
        st.append({"part": mids[idx % len(mids)], "x": x, "y": y})
    st.append({"part": right_p, "x": w - 1, "y": y})
    return st


def _smoke_test_2layer_assembly(libs: dict[str, ModernPartLibrary]) -> list[tuple[str, Image.Image]]:
    """Verify full 2-layer LayeredTileAtlas compilation on 1 showcase building per district."""
    atlas = LayeredTileAtlas()
    samples: list[tuple[str, str, dict[str, Any]]] = [
        (
            "clockwork_guild",
            "QA Sample: Clockwork Guildhall (6x7)",
            {
                "id": "qa_sp_cg_guildhall",
                "width": 6,
                "height": 7,
                "doorEvents": [{"x": 2, "y": 5, "w": 2, "h": 2}],
                "stamps": [
                    *_row_stamps("sp_cg_roof_verdigris_ridge_l", ["sp_cg_roof_verdigris_ridge_m"], "sp_cg_roof_verdigris_ridge_r", 1, 6),
                    *_row_stamps("sp_cg_roof_verdigris_slope_l", ["sp_cg_roof_verdigris_slope_mA", "sp_cg_roof_verdigris_slope_mB"], "sp_cg_roof_verdigris_slope_r", 2, 6),
                    *_row_stamps("sp_cg_roof_verdigris_eave_l", ["sp_cg_roof_verdigris_eave_m"], "sp_cg_roof_verdigris_eave_r", 3, 6),
                    *_row_stamps("sp_cg_wall_limestone_l", ["sp_cg_wall_limestone_mA", "sp_cg_wall_limestone_mB"], "sp_cg_wall_limestone_r", 4, 6),
                    *_row_stamps("sp_cg_wall_bronze_l", ["sp_cg_wall_bronze_mA", "sp_cg_wall_bronze_mB"], "sp_cg_wall_bronze_r", 5, 6),
                    *_row_stamps("sp_cg_wall_bronze_gf_l", ["sp_cg_wall_bronze_gf_m"], "sp_cg_wall_bronze_gf_r", 6, 6),
                    {"part": "sp_cg_prop_obs_dome_2x2", "x": 2, "y": 0},
                    {"part": "sp_cg_prop_steam_chimney_1x1", "x": 4, "y": 1},
                    {"part": "sp_cg_win_rose_gear", "x": 1, "y": 4},
                    {"part": "sp_cg_sign_frieze_2x1", "x": 2, "y": 4},
                    {"part": "sp_cg_win_clockface", "x": 4, "y": 4},
                    {"part": "sp_cg_win_lancet_lit", "x": 1, "y": 5},
                    {"part": "sp_cg_win_lancet_arch", "x": 4, "y": 5},
                    {"part": "sp_cg_door_guild_arch_2x2", "x": 2, "y": 5},
                ],
            },
        ),
        (
            "greenhouse_estate",
            "QA Sample: Conservatory Estate (6x7)",
            {
                "id": "qa_sp_ge_conservatory",
                "width": 6,
                "height": 7,
                "doorEvents": [{"x": 2, "y": 5, "w": 2, "h": 2}],
                "stamps": [
                    *_row_stamps("sp_ge_roof_conservatory_ridge_l", ["sp_ge_roof_conservatory_ridge_m"], "sp_ge_roof_conservatory_ridge_r", 1, 6),
                    *_row_stamps("sp_ge_roof_conservatory_slope_l", ["sp_ge_roof_conservatory_slope_mA", "sp_ge_roof_conservatory_slope_mB"], "sp_ge_roof_conservatory_slope_r", 2, 6),
                    *_row_stamps("sp_ge_roof_conservatory_eave_l", ["sp_ge_roof_conservatory_eave_m"], "sp_ge_roof_conservatory_eave_r", 3, 6),
                    *_row_stamps("sp_ge_wall_crystal_l", ["sp_ge_wall_crystal_mB", "sp_ge_wall_crystal_mA"], "sp_ge_wall_crystal_r", 4, 6),
                    *_row_stamps("sp_ge_wall_manor_l", ["sp_ge_wall_manor_mA", "sp_ge_wall_manor_mB"], "sp_ge_wall_manor_r", 5, 6),
                    *_row_stamps("sp_ge_wall_manor_gf_l", ["sp_ge_wall_manor_gf_m"], "sp_ge_wall_manor_gf_r", 6, 6),
                    {"part": "sp_ge_prop_lantern_cupola_2x2", "x": 2, "y": 0},
                    {"part": "sp_ge_sign_estate_crest_2x1", "x": 2, "y": 4},
                    {"part": "sp_ge_win_botanical_box", "x": 1, "y": 5},
                    {"part": "sp_ge_win_botanical_box", "x": 4, "y": 5},
                    {"part": "sp_ge_door_conservatory_2x2", "x": 2, "y": 5},
                ],
            },
        ),
        (
            "rail_foundry",
            "QA Sample: Rail Foundry Roundhouse (6x7)",
            {
                "id": "qa_sp_rf_roundhouse",
                "width": 6,
                "height": 7,
                "doorEvents": [{"x": 2, "y": 5, "w": 2, "h": 2}],
                "stamps": [
                    *_row_stamps("sp_rf_roof_trainshed_ridge_l", ["sp_rf_roof_trainshed_ridge_m"], "sp_rf_roof_trainshed_ridge_r", 1, 6),
                    *_row_stamps("sp_rf_roof_trainshed_slope_l", ["sp_rf_roof_trainshed_slope_mA", "sp_rf_roof_trainshed_slope_mB"], "sp_rf_roof_trainshed_slope_r", 2, 6),
                    *_row_stamps("sp_rf_roof_trainshed_eave_l", ["sp_rf_roof_trainshed_eave_m"], "sp_rf_roof_trainshed_eave_r", 3, 6),
                    *_row_stamps("sp_rf_wall_sootbrick_l", ["sp_rf_wall_sootbrick_mB", "sp_rf_wall_sootbrick_mA"], "sp_rf_wall_sootbrick_r", 4, 6),
                    *_row_stamps("sp_rf_wall_ironstone_l", ["sp_rf_wall_ironstone_mB", "sp_rf_wall_ironstone_mA"], "sp_rf_wall_ironstone_r", 5, 6),
                    *_row_stamps("sp_rf_wall_ironstone_gf_l", ["sp_rf_wall_ironstone_gf_m"], "sp_rf_wall_ironstone_gf_r", 6, 6),
                    {"part": "sp_rf_prop_water_tower_2x2", "x": 0, "y": 0},
                    {"part": "sp_rf_prop_smokestack_1x2", "x": 5, "y": 0},
                    {"part": "sp_rf_prop_clerestory_vent_2x1", "x": 2, "y": 1},
                    {"part": "sp_rf_sign_station_clock_2x1", "x": 2, "y": 4},
                    {"part": "sp_rf_win_tall_arch_1x2", "x": 1, "y": 5},
                    {"part": "sp_rf_win_furnace_glow", "x": 4, "y": 5},
                    {"part": "sp_rf_door_roundhouse_2x2", "x": 2, "y": 5},
                ],
            },
        ),
    ]

    rendered: list[tuple[str, Image.Image]] = []
    for dist, title, spec in samples:
        res = libs[dist].compile_building(spec, atlas, render_images=True, check_grounding=True)
        assert res["pixelDiff"] == 0, f"{dist}: 2-layer pixelDiff={res['pixelDiff']}"
        _check_no_garish_yellow(res["image"], spec["id"])
        rendered.append((title, res["image"]))
    return rendered


def render_qa_contact_sheet(
    districts_data: list[tuple[str, list[tuple[str, Image.Image, str, str, str]]]],
    assembled_samples: list[tuple[str, Image.Image]],
    out_path: Path,
    *,
    scale: int = 2,
) -> Path:
    """Render a 2x contact sheet displaying all 123 parts + 3 assembled 2-layer buildings."""
    cols = 9
    cell_w = 132
    cell_h = 92
    header_h = 30
    sample_row_h = 285

    total_h = 16 + sample_row_h
    for _dist, parts in districts_data:
        rows = (len(parts) + cols - 1) // cols
        total_h += header_h + rows * cell_h + 12

    sheet_w = cols * cell_w + 24
    sheet = Image.new("RGBA", (sheet_w, total_h), rc("asphalt", 1))
    draw = ImageDraw.Draw(sheet)
    pave = make_pavement_tile()

    # Top row: 3 assembled 2-layer showcase buildings on pavement
    draw.text((14, 8), "STEAMPUNK SHARED PARTS SET B — 2-LAYER LAYEREDTILEATLAS SHOWCASE (2x)", fill=rc("coolwhite", 5))
    card_w = (sheet_w - 48) // 3
    for idx, (title, bim) in enumerate(assembled_samples):
        ox = 12 + idx * (card_w + 12)
        oy = 28
        card = Image.new("RGBA", (card_w, sample_row_h - 36), rc("pavement", 3))
        for ty in range(0, card.height, 16):
            for tx in range(0, card.width, 16):
                card.paste(pave, (tx, ty))
        sc = bim.resize((bim.width * scale, bim.height * scale), Image.NEAREST)
        px = (card.width - sc.width) // 2
        py = card.height - sc.height - 10
        card.alpha_composite(sc, (px, max(6, py)))
        sheet.paste(card, (ox, oy))
        draw.text((ox + 6, oy + card.height + 3), title, fill=rc("cream", 6))

    cur_y = 16 + sample_row_h
    for dist, parts in districts_data:
        draw.rectangle([12, cur_y, sheet_w - 12, cur_y + header_h - 4], fill=rc("kuro", 2))
        draw.text(
            (18, cur_y + 6),
            f"DISTRICT: {dist} ({len(parts)} verified parts | pv=0 av=0 #000000=0px yellow=0px)",
            fill=rc("teal", 5),
        )
        cur_y += header_h
        rows = (len(parts) + cols - 1) // cols
        for idx, (pid, im, _role, cat, _desc) in enumerate(parts):
            r, c = divmod(idx, cols)
            ox = 12 + c * cell_w
            oy = cur_y + r * cell_h
            # Checkerboard neutral slate backdrop so alpha silhouettes stand out cleanly
            box = Image.new("RGBA", (cell_w - 6, cell_h - 20), rc("asphalt", 2))
            bpx = box.load()
            c_alt = rc("asphalt", 3)
            for by in range(box.height):
                for bx in range(box.width):
                    if ((bx // 8) + (by // 8)) % 2 == 1:
                        bpx[bx, by] = c_alt
            sc = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
            px = (box.width - sc.width) // 2
            py = (box.height - sc.height) // 2
            box.alpha_composite(sc, (max(0, px), max(0, py)))
            sheet.paste(box, (ox + 3, oy + 2))
            short = pid.replace("sp_cg_", "").replace("sp_ge_", "").replace("sp_rf_", "")
            draw.text((ox + 4, oy + cell_h - 17), f"{short[:18]} [{cat[0].upper()}]", fill=rc("coolwhite", 4))
        cur_y += rows * cell_h + 12

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path)
    return out_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Build Steampunk Shared Modular Parts Set B.")
    parser.add_argument(
        "--qa-sheet",
        type=Path,
        default=Path("/tmp/qa_shared_sp_b.png"),
        help="Output path for 2x visual QA contact sheet (default: /tmp/qa_shared_sp_b.png)",
    )
    args = parser.parse_args()

    districts_spec = [
        ("clockwork_guild", "sp_cg_", build_clockwork_guild()),
        ("greenhouse_estate", "sp_ge_", build_greenhouse_estate()),
        ("rail_foundry", "sp_rf_", build_rail_foundry()),
    ]

    libs: dict[str, ModernPartLibrary] = {}
    districts_for_sheet: list[tuple[str, list[tuple[str, Image.Image, str, str, str]]]] = []
    total_count = 0

    for district, prefix, parts in districts_spec:
        index_doc, lib = _persist_district(district, prefix, parts)
        libs[district] = lib
        districts_for_sheet.append((district, parts))
        total_count += index_doc["count"]
        print(f"[shared_sp_b:{district}] OK: {index_doc['count']} parts -> {SP_SHARED_ROOT / district}")
        for fam, ids in index_doc["families"].items():
            if ids:
                print(f"  - {fam}: {len(ids)}")

    samples = _smoke_test_2layer_assembly(libs)
    print(f"[shared_sp_b] 2-layer LayeredTileAtlas smoke test OK across {len(samples)} showcase buildings (0px diff)")

    if args.qa_sheet:
        sheet_path = render_qa_contact_sheet(districts_for_sheet, samples, args.qa_sheet, scale=2)
        print(f"[shared_sp_b] Rendered 2x QA contact sheet -> {sheet_path} ({total_count} total parts)")


if __name__ == "__main__":
    main()
