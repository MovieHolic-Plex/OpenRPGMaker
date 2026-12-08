"""Beodeul City 400-Building Fantasy Shared Modular Building Parts (`beodeul_city`).

Generates 160 verified 16px modular PNG parts across 4 medieval-fantasy districts
(40 parts per district, each with its own `parts_index.json`):

  1. `arcane_academy` (`bd_aa_*`, 40 parts)
     Deep indigo/blue glazed slate roofs (`navy`/`tile`), pale carved limestone
     & ivy-accented masonry (`stone`/`coolwhite`/`concrete`/`foliage`), glowing
     arcane stained-glass & lancet windows (`glass`/`teal`/`pink`), arched
     academy portals, hanging rune banners, rooftop observatory cupolas & crystal spires.

  2. `harbor_shipyard` (`bd_hs_*`, 40 parts)
     Weathered cedar & tarred plank timber walls (`wood`/`darkwood`/`cedar`),
     sea-slate & verdigris copper roofs (`kawara`/`midori`), wide boatyard double
     timber doors, porthole & shuttered tavern windows, nautical canvas awnings,
     anchor/fish hanging signs, rooftop lookout crow's-nests & cargo pulleys.

  3. `noble_manor` (`bd_nm_*`, 40 parts)
     Warm terracotta & royal burgundy clay tile roofs (`rooftile`/`brick`/`aka`),
     refined cream plaster & half-timbered stone walls (`cream`/`kinari`/`stone`),
     tall mullioned bow windows with flower boxes, grand arched stone manor doors,
     gilded crests & banners, rooftop brick-stone chimneys & dormers.

  4. `mountain_forge` (`bd_mf_*`, 40 parts)
     Dark slate & hammered iron sloped roofs (`kuro`/`steel`/`ibushi`), rugged
     ashlar stone & soot-brick walls (`stone`/`flagstone`/`brick`), heavy
     iron-banded smithy double doors, forge-glow shuttered windows (`orange`),
     anvil/hammer guild signs, stone forge chimneys & mechanical bellows vents.

Strict guarantees:
- Locked `fable-city.json` palette: pv=0, av=0, #000000=0px, multiple of 16px.
- Single 8-connected opaque component per part (`_check_single_component`).
- Full 2-layer `LayeredTileAtlas` + `CityPartLibrary("beodeul_city")` verification
  with 0px flat-vs-layered diff and grounded 8-connected building silhouettes.

Run:
    PYTHONPATH=harness/building-gen python3 scripts/content/beodeul-bgen-400/shared_bd_all.py --qa-sheet /tmp/qa_shared_bd_all.png
"""
from __future__ import annotations

import argparse
import json
from collections import deque
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from building_gen.city_bgen_lib import CityPartLibrary
from building_gen.combinator import OVERLAY_ONLY_ROLES, LayeredTileAtlas
from building_gen.modern2000_lib import (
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
    make_awning_overlay,
    make_sloped_roof_set,
    make_wall_set,
)

BEODEUL_SHARED_ROOT = REPO / "tiledata/beodeul-city/bgen400/shared_parts"


def _fill(
    im: Image.Image,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    col: tuple[int, int, int, int],
) -> None:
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
    assert comps == 1, f"{pid}: expected 1 8-connected component, found {comps} (possible floating pixels)"


def _check_overlay_has_transparency(im: Image.Image, pid: str) -> None:
    """Ensure upper-layer overlays have transparent border pixels so walls show behind."""
    arr = np.asarray(im.convert("RGBA"))
    assert int((arr[:, :, 3] == 0).sum()) > 0, f"{pid}: overlay part has 0 transparent pixels"


# ===========================================================================
# DISTRICT 1: ARCANE ACADEMY (`bd_aa_*` — 40 parts)
# ===========================================================================


def _build_aa_roofs() -> dict[str, tuple[Image.Image, str, str, str]]:
    out: dict[str, tuple[Image.Image, str, str, str]] = {}
    tiles = make_sloped_roof_set("navy", "tile", pattern="slate")
    nv_out, nv_dk, nv_mid, nv_hi = rc("navy", 0), rc("navy", 1), rc("navy", 3), rc("navy", 5)
    tl_mid, tl_hi, tl_top = rc("tile", 3), rc("tile", 5), rc("tile", 6)
    cw_mid, cw_hi = rc("coolwhite", 3), rc("coolwhite", 5)
    st_lo = rc("stone", 1)

    # Enhance overlapping diamond/scalloped glazed indigo-blue slate texture & arcane sheen
    for key, im in tiles.items():
        x0 = 3 if key.endswith("_l") else 0
        x1 = 13 if key.endswith("_r") else 16
        y0 = 8 if key.startswith("ridge") else 0
        y1 = 12 if key.startswith("eave") else 16
        for y in range(y0, y1):
            row_off = ((y // 4) % 2) * 3
            for x in range(x0, x1):
                if y % 4 == 3:
                    _set(im, x, y, nv_dk)
                elif (x + row_off) % 6 == 0:
                    _set(im, x, y, nv_out if y % 4 == 2 else rc("navy", 2))
                elif y % 4 == 0 and (x + row_off) % 6 in (1, 2):
                    _set(im, x, y, tl_hi if key == "slope_mB" and (x + y) % 4 == 0 else nv_hi)

    # Carved silver-stone & crystal ridge finials on ridge_l / ridge_r / ridge_m
    rl = tiles["ridge_l"]
    _fill(rl, 1, 0, 5, 7, nv_out)
    _fill(rl, 2, 1, 4, 6, cw_mid)
    _set(rl, 2, 1, cw_hi)
    _set(rl, 3, 2, rc("teal", 4))

    rr = tiles["ridge_r"]
    _fill(rr, 11, 0, 15, 7, nv_out)
    _fill(rr, 12, 1, 14, 6, cw_mid)
    _set(rr, 12, 1, cw_hi)
    _set(rr, 12, 2, rc("teal", 4))

    rm = tiles["ridge_m"]
    _fill(rm, 6, 2, 10, 6, nv_out)
    _fill(rm, 7, 3, 9, 5, tl_top)
    _set(rm, 7, 3, cw_hi)

    # Carved limestone corbel brackets along indigo eaves
    for key in ("eave_l", "eave_m", "eave_r"):
        im = tiles[key]
        xs = 3 if key == "eave_l" else 1
        xe = 13 if key == "eave_r" else 15
        _fill(im, xs, 12, xe, 13, tl_mid)
        for cx in range(xs + 1, xe - 1, 4):
            _fill(im, cx, 13, cx + 2, 15, cw_mid)
            _set(im, cx, 13, cw_hi)
            _set(im, cx + 1, 14, st_lo)
    _ = nv_mid

    for k, im in tiles.items():
        out[f"bd_aa_roof_indigo_{k}"] = (
            im,
            "structural",
            "roof",
            f"Arcane Academy glazed indigo-slate 3/4 sloped roof ({k})",
        )
    return out


def _build_aa_walls() -> dict[str, tuple[Image.Image, str, str, str]]:
    out: dict[str, tuple[Image.Image, str, str, str]] = {}

    # Wall 1: Pale carved limestone ashlar with gothic stringcourse & quoins
    lime = make_wall_set("coolwhite", "stone", texture="stone_ashlar", plinth_ramp="stone")
    cw_lo, cw_mid, cw_hi = rc("coolwhite", 2), rc("coolwhite", 4), rc("coolwhite", 5)
    st_out, st_lo, st_mid, st_hi = rc("stone", 0), rc("stone", 2), rc("stone", 4), rc("stone", 6)
    for k, im in lime.items():
        is_gf = k.startswith("gf_")
        x0 = 2 if k.endswith("_l") else 0
        x1 = 14 if k.endswith("_r") else 16
        y_max = 11 if is_gf else 15
        for y in range(2, y_max):
            course = y // 4
            off = (course % 2) * 5
            for x in range(x0, x1):
                if y % 4 == 3 or (x + off) % 8 == 7:
                    _set(im, x, y, cw_lo)
                elif y % 4 == 0:
                    _set(im, x, y, cw_hi)
                else:
                    _set(im, x, y, cw_mid if (x + y) % 9 != 0 else st_hi)
        # Gothic carved upper stringcourse with subtle teal rune dot on mB
        _fill(im, x0, 0, x1, 1, cw_hi)
        _fill(im, x0, 1, x1, 2, st_mid)
        if k == "mB":
            _fill(im, 6, 5, 10, 9, cw_lo)
            _fill(im, 7, 6, 9, 8, cw_hi)
            _set(im, 7, 6, rc("teal", 4))
        if k.endswith("_l"):
            for qy in range(2, y_max - 1, 4):
                _fill(im, 1, qy, 4, min(qy + 3, y_max), cw_hi)
                _set(im, 3, qy + 1, st_mid)
        if k.endswith("_r"):
            for qy in range(2, y_max - 1, 4):
                _fill(im, 12, qy, 15, min(qy + 3, y_max), st_hi)
                _set(im, 14, qy + 1, st_lo)
        if is_gf:
            _fill(im, x0, 11, x1, 12, cw_hi)
            _fill(im, x0, 12, x1, 14, st_mid)
            _fill(im, x0, 14, x1, 15, st_lo)
            _fill(im, 0, 15, 16, 16, st_out)
            for sx in range(x0 + 3, x1, 6):
                _fill(im, sx, 12, sx + 1, 15, st_lo)
    for k, im in lime.items():
        out[f"bd_aa_wall_limestone_{k}"] = (
            im,
            "structural",
            "wall",
            f"Arcane Academy pale carved limestone masonry wall ({k})",
        )

    # Wall 2: Ivy-accented weathered stone masonry
    ivy = make_wall_set("stone", "concrete", texture="stone_ashlar", plinth_ramp="concrete")
    fl_dk, fl_mid, fl_hi = rc("foliage", 1), rc("foliage", 3), rc("foliage", 5)
    ms_mid, ms_hi = rc("moss", 3), rc("moss", 4)
    for k, im in ivy.items():
        is_gf = k.startswith("gf_")
        # Add climbing ivy tendrils — denser on mB and ground-floor plinths
        if k == "mB":
            vines = [
                (3, 2), (4, 3), (4, 4), (5, 5), (4, 6), (5, 7), (6, 8), (5, 9), (6, 10), (5, 11), (4, 12),
                (11, 3), (12, 4), (11, 5), (10, 6), (11, 7), (12, 8), (11, 9), (12, 10), (13, 11),
            ]
            for vx, vy in vines:
                _set(im, vx, vy, fl_mid)
                _set(im, vx + 1, vy, fl_dk)
                if (vx + vy) % 2 == 0:
                    _set(im, vx, max(2, vy - 1), fl_hi)
        elif k in ("mA", "l", "r"):
            bx = 3 if k == "l" else (11 if k == "r" else 9)
            for dy in range(3):
                _set(im, bx + (dy % 2), 3 + dy, fl_mid)
                _set(im, bx, 3 + dy, ms_hi if dy == 0 else fl_dk)
        if is_gf:
            x0 = 2 if k == "gf_l" else 0
            x1 = 14 if k == "gf_r" else 16
            for mx in range(x0 + 1, x1 - 1, 3):
                _set(im, mx, 10, fl_hi if mx % 2 == 0 else ms_hi)
                _set(im, mx, 11, fl_mid)
                _set(im, mx + 1, 11, fl_dk)
                _set(im, mx, 12, ms_mid)
    for k, im in ivy.items():
        out[f"bd_aa_wall_ivy_{k}"] = (
            im,
            "structural",
            "wall",
            f"Arcane Academy ivy-draped limestone ashlar wall ({k})",
        )
    return out


def _make_aa_win_lancet() -> Image.Image:
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    st_out, st_lo, st_mid = rc("stone", 0), rc("stone", 2), rc("stone", 4)
    cw_hi = rc("coolwhite", 5)
    gl_dk, gl_mid, gl_hi = rc("glass", 1), rc("glass", 3), rc("glass", 5)
    tl_mid, tl_hi = rc("teal", 3), rc("teal", 5)

    # Pointed gothic arch stone frame (1 component)
    _fill(im, 6, 1, 10, 2, st_out)
    _fill(im, 4, 2, 12, 4, st_out)
    _fill(im, 3, 4, 13, 13, st_out)
    _fill(im, 2, 12, 14, 15, st_out)
    # Carved pale limestone archivolt bevel
    _fill(im, 6, 2, 10, 3, cw_hi)
    _fill(im, 4, 3, 12, 12, st_mid)
    _fill(im, 4, 3, 5, 12, cw_hi)
    # Glowing arcane lancet glass pane
    _fill(im, 6, 3, 10, 4, gl_dk)
    _fill(im, 5, 4, 11, 12, gl_mid)
    _fill(im, 6, 5, 10, 10, tl_mid)
    _set(im, 7, 4, tl_hi)
    _set(im, 6, 7, gl_hi)
    _set(im, 9, 9, tl_hi)
    # Stone tracery central mullion + trefoil bar
    _fill(im, 7, 5, 9, 12, st_lo)
    _set(im, 8, 5, tl_hi)
    # Molded stone sill
    _fill(im, 3, 12, 13, 13, cw_hi)
    _fill(im, 3, 13, 13, 14, st_lo)
    return im


def _make_aa_win_stained() -> Image.Image:
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    st_out, st_lo, st_mid = rc("stone", 0), rc("stone", 2), rc("stone", 4)
    cw_hi = rc("coolwhite", 5)

    # Gothic pointed arch stained-glass window
    _fill(im, 5, 1, 11, 2, st_out)
    _fill(im, 3, 2, 13, 13, st_out)
    _fill(im, 2, 12, 14, 15, st_out)
    _fill(im, 4, 2, 12, 12, cw_hi)
    _fill(im, 11, 3, 12, 12, st_mid)

    # Jewel-toned arcane stained glass mosaic (teal, pink, glass, blue)
    _fill(im, 5, 3, 11, 12, rc("navy", 1))
    # Upper rose-pink trefoil
    _fill(im, 6, 3, 10, 6, rc("pink", 3))
    _set(im, 7, 4, rc("pink", 5))
    _set(im, 8, 4, rc("teal", 5))
    # Left & right glowing lancets separated by dark lead cames
    for y in range(6, 12):
        _set(im, 5, y, rc("teal", 4) if y % 2 == 0 else rc("glass", 4))
        _set(im, 6, y, rc("teal", 5) if y == 8 else rc("blue", 4))
        _set(im, 7, y, rc("navy", 0))  # lead came mullion
        _set(im, 8, y, rc("navy", 0))
        _set(im, 9, y, rc("pink", 4) if y % 2 == 0 else rc("teal", 3))
        _set(im, 10, y, rc("glass", 5) if y == 7 else rc("pink", 3))
    _fill(im, 5, 6, 11, 7, rc("navy", 0))
    # Sill
    _fill(im, 3, 12, 13, 13, cw_hi)
    _fill(im, 3, 13, 13, 14, st_lo)
    return im


def _make_aa_win_rose() -> Image.Image:
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    st_out, st_lo, st_mid = rc("stone", 0), rc("stone", 2), rc("stone", 4)
    cw_hi = rc("coolwhite", 5)

    # Circular stone oculus / gothic rose window (radius ~6)
    for y in range(2, 14):
        for x in range(2, 14):
            dx = x - 7.5
            dy = y - 7.5
            d2 = dx * dx + dy * dy
            if d2 <= 36.0:
                if d2 >= 24.0:
                    _set(im, x, y, st_out)
                elif d2 >= 15.0:
                    _set(im, x, y, cw_hi if (dx + dy) < 0 else st_mid)
                else:
                    # Stained-glass wheel petals
                    if abs(dx) < 0.8 or abs(dy) < 0.8:
                        _set(im, x, y, st_lo)
                    elif (x + y) % 2 == 0:
                        _set(im, x, y, rc("teal", 4))
                    else:
                        _set(im, x, y, rc("pink", 4))
    # Glowing arcane astral core
    _fill(im, 7, 7, 9, 9, rc("teal", 5))
    _set(im, 7, 7, rc("glass", 6))
    return im


def _make_aa_win_triptych_2x1() -> Image.Image:
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_lo, st_mid = rc("stone", 0), rc("stone", 2), rc("stone", 4)
    cw_mid, cw_hi = rc("coolwhite", 3), rc("coolwhite", 5)
    tl_mid, tl_hi = rc("teal", 3), rc("teal", 5)
    pk_mid, pk_hi = rc("pink", 3), rc("pink", 5)
    gl_dk, gl_mid, gl_hi = rc("glass", 1), rc("glass", 3), rc("glass", 6)

    # Continuous carved stone arcade frame across 32x16
    _fill(im, 2, 2, 30, 14, st_out)
    _fill(im, 5, 1, 27, 3, st_out)
    _fill(im, 1, 12, 31, 15, st_out)
    _fill(im, 3, 2, 29, 13, cw_mid)
    _fill(im, 3, 2, 29, 3, cw_hi)

    # Three pointed lancet bays: x=4..10, x=12..20 (taller central), x=22..28
    bays = [(4, 10, False), (12, 20, True), (22, 28, False)]
    for bx0, bx1, is_center in bays:
        _fill(im, bx0, 3 if is_center else 4, bx1, 12, gl_mid)
        _fill(im, bx0, 3 if is_center else 4, bx1, 5, gl_dk)
        if is_center:
            # Central arcane stained medallion
            _fill(im, 14, 4, 18, 8, pk_mid)
            _fill(im, 15, 5, 17, 7, tl_hi)
            _set(im, 15, 5, pk_hi)
            _fill(im, 15, 8, 17, 12, tl_mid)
        else:
            _fill(im, bx0 + 1, 6, bx1 - 1, 10, tl_mid)
            _set(im, bx0 + 1, 7, gl_hi)
            _set(im, bx0 + 2, 6, tl_hi)

    # Twin carved limestone colonnettes between bays
    for cx in (10, 20):
        _fill(im, cx, 3, cx + 2, 12, st_mid)
        _fill(im, cx, 3, cx + 1, 12, cw_hi)
        _fill(im, cx, 4, cx + 2, 5, st_lo)

    # Continuous carved stone sill
    _fill(im, 2, 12, 30, 13, cw_hi)
    _fill(im, 2, 13, 30, 14, st_lo)
    return im


def _make_aa_door_portal_2x2() -> Image.Image:
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    st_out, st_lo, st_mid = rc("stone", 0), rc("stone", 2), rc("stone", 4)
    cw_mid, cw_hi = rc("coolwhite", 3), rc("coolwhite", 5)
    nv_out, nv_lo, nv_mid, nv_hi = rc("navy", 0), rc("navy", 1), rc("navy", 2), rc("navy", 4)
    tl_mid, tl_hi = rc("teal", 3), rc("teal", 5)
    pk_mid = rc("pink", 4)

    # Grand gothic stepped archivolt stone portal (x=2..30, y=1..32)
    _fill(im, 8, 0, 24, 2, st_out)
    _fill(im, 5, 2, 27, 5, st_out)
    _fill(im, 2, 5, 30, 32, st_out)
    _fill(im, 9, 1, 23, 3, cw_hi)
    _fill(im, 6, 3, 26, 6, cw_mid)
    _fill(im, 3, 6, 29, 30, cw_mid)
    # Flanking carved stone pilasters (x=3..6 and x=26..29)
    _fill(im, 3, 6, 6, 30, cw_hi)
    _fill(im, 5, 6, 6, 30, st_lo)
    _fill(im, 26, 6, 29, 30, st_mid)
    _fill(im, 28, 6, 29, 30, st_lo)

    # Glowing rune keystone at top arch apex (x=14..18, y=1..6)
    _fill(im, 14, 1, 18, 6, st_out)
    _fill(im, 15, 2, 17, 5, tl_hi)
    _set(im, 15, 2, rc("glass", 6))

    # Stained-glass gothic tympanum fanlight (x=7..25, y=6..12)
    _fill(im, 6, 6, 26, 13, nv_out)
    _fill(im, 7, 7, 25, 11, rc("glass", 2))
    _fill(im, 10, 7, 22, 11, tl_mid)
    _fill(im, 14, 7, 18, 11, pk_mid)
    _set(im, 15, 8, tl_hi)
    _set(im, 16, 9, rc("glass", 6))
    # Stone transom bar (y=11..13)
    _fill(im, 6, 11, 26, 12, cw_hi)
    _fill(im, 6, 12, 26, 13, st_out)

    # Tall iron-bound indigo-lacquered oak double doors (x=7..25, y=13..29)
    _fill(im, 7, 13, 25, 30, nv_mid)
    _fill(im, 15, 13, 17, 30, nv_out)  # center seam
    for lx0, lx1 in ((8, 14), (18, 24)):
        _fill(im, lx0, 14, lx1, 20, nv_hi)
        _fill(im, lx0 + 1, 15, lx1 - 1, 19, nv_lo)
        _fill(im, lx0, 22, lx1, 28, nv_lo)
        # Silver-stone gothic hinge straps
        _fill(im, lx0, 15, lx1, 16, rc("steel", 5))
        _fill(im, lx0, 25, lx1, 26, rc("steel", 4))
    # Glowing arcane ring knockers
    _fill(im, 13, 20, 15, 22, tl_hi)
    _fill(im, 17, 20, 19, 22, tl_hi)

    # Flush carved limestone threshold steps at y=30..31
    _fill(im, 1, 29, 31, 32, st_out)
    _fill(im, 2, 30, 30, 31, cw_hi)
    _fill(im, 4, 29, 28, 30, st_mid)
    return im


def _make_aa_door_scholar_1x2() -> Image.Image:
    im = Image.new("RGBA", (16, 32), TRANSPARENT)
    st_out, st_lo, st_mid = rc("stone", 0), rc("stone", 2), rc("stone", 4)
    cw_mid, cw_hi = rc("coolwhite", 3), rc("coolwhite", 5)
    dw_out, dw_lo, dw_mid, dw_hi = rc("wood", 0), rc("darkwood", 2), rc("wood", 3), rc("wood", 5)

    # Arched stone scholar doorway (16x32)
    _fill(im, 4, 1, 12, 4, st_out)
    _fill(im, 2, 4, 14, 32, st_out)
    _fill(im, 5, 2, 11, 5, cw_hi)
    _fill(im, 3, 5, 13, 30, cw_mid)
    _fill(im, 3, 5, 4, 30, cw_hi)

    # Stained-glass fanlight (y=5..10)
    _fill(im, 4, 5, 12, 11, dw_out)
    _fill(im, 5, 6, 11, 10, rc("pink", 3))
    _fill(im, 7, 6, 9, 10, rc("teal", 4))
    _set(im, 7, 7, rc("teal", 5))
    _fill(im, 4, 10, 12, 11, cw_hi)

    # Carved dark-oak door leaf (y=12..29)
    _fill(im, 5, 12, 11, 30, dw_mid)
    _fill(im, 6, 13, 10, 19, dw_hi)
    _fill(im, 7, 14, 9, 18, rc("teal", 4))  # small glowing rune glass insert
    _fill(im, 6, 21, 10, 28, dw_lo)
    _set(im, 9, 20, rc("yellow", 5))

    # Threshold step flush at y=30..31
    _fill(im, 1, 30, 15, 32, st_out)
    _fill(im, 2, 30, 14, 31, cw_hi)
    _ = st_lo
    return im


def _make_aa_door_sanctum_2x1() -> Image.Image:
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_mid = rc("stone", 0), rc("stone", 4)
    cw_hi = rc("coolwhite", 5)
    nv_out, nv_lo, nv_mid, nv_hi = rc("navy", 0), rc("navy", 1), rc("navy", 2), rc("navy", 4)
    tl_hi = rc("teal", 5)

    # Compact 1-row arched courtyard sanctum double door (flush bottom)
    _fill(im, 4, 0, 28, 2, st_out)
    _fill(im, 2, 2, 30, 16, st_out)
    _fill(im, 5, 1, 27, 3, cw_hi)
    _fill(im, 3, 3, 29, 15, st_mid)
    _fill(im, 3, 3, 5, 14, cw_hi)
    # Rune lintel strip
    _fill(im, 6, 2, 26, 4, nv_out)
    for rx in (9, 13, 18, 22):
        _set(im, rx, 3, tl_hi)
    # Double doors
    _fill(im, 6, 4, 26, 14, nv_mid)
    _fill(im, 15, 4, 17, 14, nv_out)
    _fill(im, 8, 5, 14, 12, nv_hi)
    _fill(im, 9, 6, 13, 11, nv_lo)
    _fill(im, 18, 5, 24, 12, nv_hi)
    _fill(im, 19, 6, 23, 11, nv_lo)
    _set(im, 14, 9, tl_hi)
    _set(im, 17, 9, tl_hi)
    # Flush threshold
    _fill(im, 1, 14, 31, 16, st_out)
    _fill(im, 2, 14, 30, 15, cw_hi)
    return im


def _make_aa_awning_indigo_2x1() -> Image.Image:
    im = make_awning_overlay("navy", "coolwhite", width_tiles=2, striped=True)
    # Add silver-stone mounting bar along y=3..4 and arcane teal tassel gems on valance (connected!)
    _fill(im, 1, 3, 31, 4, rc("stone", 0))
    _fill(im, 2, 4, 30, 5, rc("coolwhite", 5))
    for tx in range(3, 29, 6):
        _set(im, tx, 11, rc("teal", 5))
    return im


def _make_aa_awning_stone_2x1() -> Image.Image:
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_lo, st_mid = rc("stone", 0), rc("stone", 2), rc("stone", 4)
    cw_mid, cw_hi = rc("coolwhite", 3), rc("coolwhite", 5)

    # Carved gothic limestone arcade hood-mold canopy with rune frieze & end corbels
    _fill(im, 1, 3, 31, 13, st_out)
    _fill(im, 2, 4, 30, 6, cw_hi)
    _fill(im, 2, 6, 30, 9, cw_mid)
    _fill(im, 3, 7, 29, 8, rc("navy", 2))
    for rx in range(5, 28, 4):
        _set(im, rx, 7, rc("teal", 5))
    _fill(im, 2, 9, 30, 11, st_mid)
    _fill(im, 2, 11, 30, 12, st_lo)
    # Twin carved end corbel drops (connected to y=12)
    _fill(im, 2, 12, 6, 15, st_out)
    _fill(im, 3, 12, 5, 14, cw_mid)
    _fill(im, 26, 12, 30, 15, st_out)
    _fill(im, 27, 12, 29, 14, st_mid)
    return im


def _make_aa_sign_banner_1x2() -> Image.Image:
    im = Image.new("RGBA", (16, 32), TRANSPARENT)
    st_out, st_hi = rc("stone", 0), rc("coolwhite", 5)
    nv_out, nv_dk, nv_mid, nv_hi = rc("navy", 0), rc("navy", 1), rc("navy", 3), rc("navy", 4)
    tl_mid, tl_hi = rc("teal", 3), rc("teal", 5)
    pk_hi = rc("pink", 4)

    # Top stone & iron crossbar bracket (x=1..15, y=2..5)
    _fill(im, 1, 2, 15, 5, st_out)
    _fill(im, 2, 3, 14, 4, st_hi)
    # Hanging royal indigo silk rune banner (x=3..13, y=5..28) with swallowtail cut
    _fill(im, 3, 5, 13, 25, nv_out)
    _fill(im, 4, 5, 12, 24, nv_mid)
    _fill(im, 4, 5, 5, 24, nv_hi)
    _fill(im, 11, 5, 12, 24, nv_dk)
    # Swallowtail tails (connected!)
    _fill(im, 3, 25, 7, 29, nv_out)
    _fill(im, 4, 25, 6, 28, nv_mid)
    _fill(im, 9, 25, 13, 29, nv_out)
    _fill(im, 10, 25, 12, 28, nv_dk)
    # Glowing arcane astral star & crescent sigil in center
    _fill(im, 6, 10, 10, 18, nv_dk)
    _fill(im, 7, 9, 9, 19, tl_mid)
    _fill(im, 5, 13, 11, 15, tl_mid)
    _fill(im, 7, 13, 9, 15, tl_hi)
    _set(im, 7, 13, rc("glass", 6))
    _set(im, 6, 20, pk_hi)
    _set(im, 9, 20, pk_hi)
    return im


def _make_aa_sign_tome_1x1() -> Image.Image:
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    kr_out = rc("kuro", 0)
    st_hi = rc("steel", 5)
    cw_mid, cw_hi = rc("coolwhite", 4), rc("coolwhite", 5)

    # Wall bracket + hanging open arcane grimoire sign (1 single component)
    _fill(im, 1, 2, 14, 4, kr_out)
    _fill(im, 2, 3, 13, 4, st_hi)
    _fill(im, 1, 2, 3, 8, kr_out)
    # Hanging chains (x=5 and x=10, y=4..6)
    _fill(im, 5, 4, 7, 6, kr_out)
    _fill(im, 10, 4, 12, 6, kr_out)
    # Open spellbook board (x=3..14, y=6..14)
    _fill(im, 3, 6, 14, 14, kr_out)
    _fill(im, 4, 7, 13, 13, rc("navy", 2))
    _fill(im, 5, 7, 8, 12, cw_hi)   # left open page
    _fill(im, 9, 7, 12, 12, cw_mid)  # right open page
    _set(im, 6, 9, rc("teal", 4))
    _set(im, 10, 9, rc("pink", 4))
    _set(im, 10, 10, rc("teal", 5))
    return im


def _make_aa_sign_frieze_2x1() -> Image.Image:
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_mid = rc("stone", 0), rc("stone", 4)
    cw_mid, cw_hi = rc("coolwhite", 3), rc("coolwhite", 5)
    nv_dk, nv_mid = rc("navy", 1), rc("navy", 2)
    tl_hi = rc("teal", 5)

    # Carved limestone & lapis-lazuli academy fascia tablet (x=1..31, y=3..13)
    _fill(im, 1, 3, 31, 13, st_out)
    _fill(im, 2, 4, 30, 12, cw_mid)
    _fill(im, 2, 4, 30, 5, cw_hi)
    _fill(im, 3, 11, 29, 12, st_mid)
    _fill(im, 4, 5, 28, 11, nv_dk)
    _fill(im, 5, 6, 27, 10, nv_mid)
    # Central pink/teal astral diamond + flanking rune glyphs
    _fill(im, 14, 6, 18, 10, rc("pink", 4))
    _fill(im, 15, 7, 17, 9, tl_hi)
    for gx in (6, 9, 19, 22, 25):
        _fill(im, gx, 7, gx + 2, 9, tl_hi if gx % 2 == 0 else cw_hi)
    return im


def _make_aa_prop_cupola_2x2() -> Image.Image:
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    st_out, st_lo, st_mid = rc("stone", 0), rc("stone", 2), rc("stone", 4)
    cw_mid, cw_hi = rc("coolwhite", 3), rc("coolwhite", 5)
    nv_out, nv_lo, nv_mid, nv_hi = rc("navy", 0), rc("navy", 1), rc("navy", 3), rc("navy", 5)
    tl_mid, tl_hi = rc("teal", 3), rc("teal", 5)
    ch_mid, ch_hi = rc("cha", 5), rc("cha", 6)

    # Top brass finial spire (x=15..17, y=1..5)
    _fill(im, 15, 1, 17, 6, nv_out)
    _set(im, 15, 2, tl_hi)
    _fill(im, 14, 4, 18, 6, ch_hi)

    # Rounded 3/4 indigo-glazed observatory dome (y=5..18)
    _fill(im, 9, 5, 23, 8, nv_out)
    _fill(im, 6, 8, 26, 12, nv_out)
    _fill(im, 4, 12, 28, 18, nv_out)
    _fill(im, 10, 6, 22, 9, nv_mid)
    _fill(im, 7, 9, 25, 13, nv_mid)
    _fill(im, 5, 13, 27, 17, nv_lo)
    # Top-left glazed dome highlight
    _fill(im, 10, 6, 15, 9, nv_hi)
    _fill(im, 7, 9, 13, 14, nv_hi)
    _fill(im, 8, 9, 11, 12, rc("tile", 5))
    # Brass-rimmed observatory telescope shutter aperture & protruding brass lens!
    _fill(im, 15, 7, 21, 17, nv_out)
    _fill(im, 16, 8, 20, 16, ch_mid)
    _fill(im, 17, 9, 19, 15, rc("glass", 2))
    _fill(im, 17, 11, 22, 14, nv_out)
    _fill(im, 18, 11, 21, 13, ch_hi)
    _set(im, 21, 12, tl_hi)

    # Octagonal carved limestone drum + lancet windows (y=17..28)
    _fill(im, 3, 17, 29, 28, st_out)
    _fill(im, 4, 18, 28, 19, cw_hi)
    _fill(im, 4, 19, 28, 27, cw_mid)
    _fill(im, 4, 19, 9, 27, cw_hi)
    _fill(im, 23, 19, 28, 27, st_mid)
    for wx in (7, 14, 21):
        _fill(im, wx, 20, wx + 4, 26, st_out)
        _fill(im, wx + 1, 21, wx + 3, 25, tl_mid)
        _set(im, wx + 1, 21, tl_hi)

    # Grounded stepped stone roof curb flush to y=31
    _fill(im, 1, 27, 31, 32, st_out)
    _fill(im, 2, 28, 30, 29, cw_hi)
    _fill(im, 2, 29, 30, 31, st_lo)
    return im


def _make_aa_prop_spire_1x2() -> Image.Image:
    im = Image.new("RGBA", (16, 32), TRANSPARENT)
    st_out, st_lo, st_mid = rc("stone", 0), rc("stone", 2), rc("stone", 4)
    cw_mid, cw_hi = rc("coolwhite", 3), rc("coolwhite", 5)
    tl_lo, tl_mid, tl_hi = rc("teal", 2), rc("teal", 4), rc("teal", 5)
    gl_top = rc("glass", 6)

    # Faceted glowing arcane crystal spire (y=1..15) cradled cleanly in stone prongs (1 component!)
    _fill(im, 7, 1, 9, 4, st_out)
    _fill(im, 6, 4, 10, 7, st_out)
    _fill(im, 5, 7, 11, 15, st_out)
    _set(im, 7, 2, gl_top)
    _fill(im, 7, 3, 9, 7, tl_hi)
    _fill(im, 6, 7, 10, 14, tl_mid)
    _fill(im, 6, 7, 8, 13, tl_hi)
    _fill(im, 8, 9, 10, 14, tl_lo)
    _set(im, 7, 8, gl_top)
    _set(im, 7, 11, rc("pink", 5))

    # Carved limestone pronged cradle & octagonal pinnacle base (y=13..31)
    _fill(im, 3, 13, 6, 19, st_out)
    _fill(im, 10, 13, 13, 19, st_out)
    _fill(im, 4, 14, 5, 18, cw_hi)
    _fill(im, 11, 14, 12, 18, st_mid)
    _fill(im, 4, 16, 12, 27, st_out)
    _fill(im, 5, 17, 11, 26, cw_mid)
    _fill(im, 5, 17, 7, 26, cw_hi)
    _fill(im, 7, 20, 9, 24, tl_mid)  # glowing rune slit in pedestal
    # Grounded roof flashing base flush to y=31
    _fill(im, 2, 26, 14, 32, st_out)
    _fill(im, 3, 27, 13, 28, cw_hi)
    _fill(im, 3, 28, 13, 31, st_lo)
    return im


def _make_aa_prop_orrery_1x1() -> Image.Image:
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    st_out, st_lo = rc("stone", 0), rc("stone", 2)
    cw_hi = rc("coolwhite", 5)
    ch_lo, ch_mid, ch_hi = rc("cha", 3), rc("cha", 5), rc("cha", 6)

    # Bronze armillary sphere / arcane astrolabe on grounded limestone plinth
    _fill(im, 4, 1, 12, 11, st_out)
    _fill(im, 5, 2, 11, 10, ch_mid)
    _fill(im, 6, 3, 10, 9, rc("navy", 1))
    # Intersecting brass celestial rings + glowing teal core star
    _fill(im, 5, 5, 11, 7, ch_hi)
    _fill(im, 7, 2, 9, 10, ch_lo)
    _fill(im, 7, 5, 9, 7, rc("teal", 5))
    _set(im, 7, 5, rc("glass", 6))
    # Grounded carved stone pedestal flush to y=15
    _fill(im, 3, 11, 13, 16, st_out)
    _fill(im, 4, 11, 12, 13, cw_hi)
    _fill(im, 4, 13, 12, 15, st_lo)
    return im


def _make_aa_prop_gable_1x1() -> Image.Image:
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    nv_out, nv_mid, nv_hi = rc("navy", 0), rc("navy", 3), rc("navy", 5)
    st_out, st_lo = rc("stone", 0), rc("stone", 2)
    cw_mid, cw_hi = rc("coolwhite", 3), rc("coolwhite", 5)

    # Gothic indigo-slate rooftop dormer with glowing arcane lancet
    _fill(im, 7, 1, 9, 3, nv_out)
    _fill(im, 5, 3, 11, 5, nv_out)
    _fill(im, 3, 5, 13, 8, nv_out)
    _fill(im, 2, 8, 14, 16, st_out)
    # Pitched indigo gable cap
    _fill(im, 6, 4, 10, 6, nv_hi)
    _fill(im, 4, 6, 12, 8, nv_mid)
    _set(im, 7, 2, cw_hi)
    # Pale limestone dormer cheek walls + glowing teal lancet window
    _fill(im, 3, 8, 13, 15, cw_mid)
    _fill(im, 3, 8, 5, 14, cw_hi)
    _fill(im, 6, 8, 10, 14, st_out)
    _fill(im, 7, 9, 9, 13, rc("teal", 4))
    _set(im, 7, 9, rc("teal", 5))
    _fill(im, 3, 14, 13, 15, st_lo)
    return im


def _build_arcane_academy() -> dict[str, tuple[Image.Image, str, str, str]]:
    out: dict[str, tuple[Image.Image, str, str, str]] = {}
    out.update(_build_aa_roofs())
    out.update(_build_aa_walls())
    out["bd_aa_win_lancet"] = (_make_aa_win_lancet(), "window", "win", "Pointed gothic stone lancet window with arcane cyan glass")
    out["bd_aa_win_stained"] = (_make_aa_win_stained(), "window", "win", "Glowing arcane stained-glass gothic window")
    out["bd_aa_win_rose"] = (_make_aa_win_rose(), "window", "win", "Circular stone gothic rose oculus window with star core")
    out["bd_aa_win_triptych_2x1"] = (_make_aa_win_triptych_2x1(), "window", "win", "Wide 3-lancet arcane library stained-glass window 2x1")
    out["bd_aa_door_portal_2x2"] = (_make_aa_door_portal_2x2(), "door_cavity", "door", "Grand arched Arcane Academy stone double portal 2x2")
    out["bd_aa_door_scholar_1x2"] = (_make_aa_door_scholar_1x2(), "door_cavity", "door", "Arched faculty single doorway with stained-glass fanlight 1x2")
    out["bd_aa_door_sanctum_2x1"] = (_make_aa_door_sanctum_2x1(), "door_cavity", "door", "Compact arched sanctum double doorway with rune lintel 2x1")
    out["bd_aa_awning_indigo_2x1"] = (_make_aa_awning_indigo_2x1(), "prop_addon", "awning", "Royal indigo & silver-white scalloped fabric canopy 2x1")
    out["bd_aa_awning_stone_2x1"] = (_make_aa_awning_stone_2x1(), "prop_addon", "awning", "Carved gothic limestone hood-mold canopy with rune frieze 2x1")
    out["bd_aa_sign_banner_1x2"] = (_make_aa_sign_banner_1x2(), "prop_addon", "sign", "Hanging royal indigo silk rune banner with astral sigil 1x2")
    out["bd_aa_sign_tome_1x1"] = (_make_aa_sign_tome_1x1(), "prop_addon", "sign", "Wrought-iron hanging arcane spellbook sign 1x1")
    out["bd_aa_sign_frieze_2x1"] = (_make_aa_sign_frieze_2x1(), "prop_addon", "sign", "Carved limestone & lapis horizontal rune plaque 2x1")
    out["bd_aa_prop_cupola_2x2"] = (_make_aa_prop_cupola_2x2(), "prop_addon", "prop", "Grounded rooftop astronomical observatory dome cupola 2x2")
    out["bd_aa_prop_spire_1x2"] = (_make_aa_prop_spire_1x2(), "prop_addon", "prop", "Grounded limestone pedestal with faceted arcane crystal spire 1x2")
    out["bd_aa_prop_orrery_1x1"] = (_make_aa_prop_orrery_1x1(), "prop_addon", "prop", "Grounded bronze celestial armillary sphere on stone plinth 1x1")
    out["bd_aa_prop_gable_1x1"] = (_make_aa_prop_gable_1x1(), "prop_addon", "prop", "Grounded indigo-slate gothic dormer skylight 1x1")
    return out


# ===========================================================================
# DISTRICT 2: HARBOR SHIPYARD (`bd_hs_*` — 40 parts)
# ===========================================================================


def _build_hs_roofs() -> dict[str, tuple[Image.Image, str, str, str]]:
    out: dict[str, tuple[Image.Image, str, str, str]] = {}
    tiles = make_sloped_roof_set("kawara", "midori", pattern="shingle")
    kw_out, kw_dk, kw_mid, kw_hi = rc("kawara", 0), rc("kawara", 1), rc("kawara", 3), rc("kawara", 5)
    md_out, md_lo, md_mid, md_hi = rc("midori", 0), rc("midori", 2), rc("midori", 4), rc("midori", 6)
    ch_mid, ch_hi = rc("cha", 4), rc("cha", 6)

    # Sea-slate shingles strapped with oxidized verdigris copper storm-seams
    for key, im in tiles.items():
        x0 = 3 if key.endswith("_l") else 0
        x1 = 13 if key.endswith("_r") else 16
        y0 = 8 if key.startswith("ridge") else 0
        y1 = 12 if key.startswith("eave") else 16
        for x in range(x0, x1):
            if x % 8 == 3:
                for y in range(y0, y1):
                    _set(im, x, y, md_mid if y % 4 != 3 else md_lo)
                    if x + 1 < x1:
                        _set(im, x + 1, y, md_hi if y % 4 == 0 else kw_dk)
        if key == "slope_mB":
            # Copper patch plate weathered on harbour roof
            _fill(im, 9, 5, 14, 10, md_lo)
            _fill(im, 10, 6, 13, 9, md_mid)
            _set(im, 10, 6, md_hi)

    # Verdigris copper & bronze ship-prow ridge caps on ridge_l / ridge_r / ridge_m
    rl = tiles["ridge_l"]
    _fill(rl, 1, 1, 5, 7, md_out)
    _fill(rl, 2, 2, 4, 6, md_mid)
    _set(rl, 2, 2, md_hi)
    _set(rl, 3, 3, ch_hi)

    rr = tiles["ridge_r"]
    _fill(rr, 11, 1, 15, 7, md_out)
    _fill(rr, 12, 2, 14, 6, md_mid)
    _set(rr, 12, 2, md_hi)
    _set(rr, 13, 3, ch_mid)

    rm = tiles["ridge_m"]
    _fill(rm, 0, 3, 16, 5, md_hi)
    _fill(rm, 0, 5, 16, 7, md_mid)
    _fill(rm, 7, 3, 9, 7, ch_mid)
    _set(rm, 7, 3, ch_hi)

    # Verdigris copper eave gutter & timber rafter tails
    for key in ("eave_l", "eave_m", "eave_r"):
        im = tiles[key]
        xs = 3 if key == "eave_l" else 0
        xe = 13 if key == "eave_r" else 16
        _fill(im, xs, 12, xe, 13, md_hi)
        _fill(im, xs, 13, xe, 14, md_lo)
        for rx in range(xs + 1, xe - 1, 4):
            _set(im, rx, 14, rc("cedar", 4))
            _set(im, rx + 1, 14, rc("darkwood", 2))
    _ = (kw_out, kw_mid, kw_hi)

    for k, im in tiles.items():
        out[f"bd_hs_roof_seacopper_{k}"] = (
            im,
            "structural",
            "roof",
            f"Harbor Shipyard sea-slate & verdigris copper sloped roof ({k})",
        )
    return out


def _build_hs_walls() -> dict[str, tuple[Image.Image, str, str, str]]:
    out: dict[str, tuple[Image.Image, str, str, str]] = {}

    # Wall 1: Weathered cedar horizontal ship-lap siding on granite quay plinth
    cedar_w = make_wall_set("cedar", "wood", texture="wood_siding", plinth_ramp="flagstone")
    cd_lo, cd_mid, cd_hi = rc("cedar", 2), rc("cedar", 4), rc("cedar", 5)
    wd_lo, wd_mid = rc("wood", 2), rc("wood", 4)
    fg_out, fg_lo, fg_mid, fg_hi = rc("flagstone", 0), rc("flagstone", 1), rc("flagstone", 3), rc("flagstone", 4)
    for k, im in cedar_w.items():
        is_gf = k.startswith("gf_")
        x0 = 2 if k.endswith("_l") else 0
        x1 = 14 if k.endswith("_r") else 16
        y_max = 11 if is_gf else 15
        for y in range(2, y_max):
            if y % 3 == 2:
                for x in range(x0, x1):
                    _set(im, x, y, wd_lo)
            elif y % 3 == 0:
                for x in range(x0, x1):
                    _set(im, x, y, cd_hi if (x + y) % 7 != 0 else cd_mid)
            else:
                for x in range(x0, x1):
                    _set(im, x, y, cd_mid if (x * 3 + y) % 11 != 0 else cd_lo)
        # Vertical timber post & iron peg detail on mB
        if k == "mB":
            _fill(im, 7, 2, 9, y_max, wd_mid)
            _set(im, 7, 4, rc("steel", 5))
            _set(im, 7, 10, rc("steel", 5))
        if is_gf:
            _fill(im, x0, 11, x1, 12, fg_hi)
            _fill(im, x0, 12, x1, 14, fg_mid)
            _fill(im, x0, 14, x1, 15, fg_lo)
            _fill(im, 0, 15, 16, 16, fg_out)
            for sx in range(x0 + 2, x1 - 1, 5):
                _set(im, sx, 12, rc("moss", 3))
                _set(im, sx + 1, 13, fg_lo)
    for k, im in cedar_w.items():
        out[f"bd_hs_wall_cedar_{k}"] = (
            im,
            "structural",
            "wall",
            f"Harbor Shipyard salt-weathered cedar plank wall ({k})",
        )

    # Wall 2: Tarred ship-hull darkwood & cedar timber-frame wall with iron rivets
    tarred = make_wall_set("wood", "cedar", texture="wood_siding", plinth_ramp="flagstone")
    dw_out, dw_lo, dw_mid, dw_hi = rc("wood", 0), rc("darkwood", 2), rc("darkwood", 3), rc("darkwood", 5)
    for k, im in tarred.items():
        is_gf = k.startswith("gf_")
        x0 = 2 if k.endswith("_l") else 0
        x1 = 14 if k.endswith("_r") else 16
        y_max = 11 if is_gf else 15
        for y in range(2, y_max):
            for x in range(x0, x1):
                if x % 4 == 0:
                    _set(im, x, y, dw_lo)
                elif x % 4 == 1:
                    _set(im, x, y, dw_hi if (x + y) % 4 != 0 else rc("wood", 3))
                else:
                    _set(im, x, y, dw_mid)
        # Heavy cedar cross-beam & iron bolt heads
        _fill(im, x0, 1, x1, 3, rc("cedar", 3))
        _fill(im, x0, 0, x1, 1, rc("cedar", 5))
        for rx in range(x0 + 2, x1 - 1, 4):
            _set(im, rx, 2, rc("steel", 5))
        if k == "mB":
            # Diagonal shipwright timber knee brace
            for d in range(min(8, y_max - 3)):
                _set(im, 4 + d, 3 + d, rc("cedar", 4))
                _set(im, 5 + d, 3 + d, rc("cedar", 2))
        if k.endswith("_l"):
            _fill(im, 0, 0, 1, 16, dw_out)
            _fill(im, 1, 0, 2, y_max, rc("cedar", 4))
        elif k.endswith("_r"):
            _fill(im, 14, 0, 15, y_max, rc("cedar", 2))
            _fill(im, 15, 0, 16, 16, dw_out)
        if is_gf:
            _fill(im, x0, 11, x1, 12, fg_hi)
            _fill(im, x0, 12, x1, 15, fg_mid)
            _fill(im, 0, 15, 16, 16, fg_out)
    for k, im in tarred.items():
        out[f"bd_hs_wall_tarred_{k}"] = (
            im,
            "structural",
            "wall",
            f"Harbor Shipyard tarred hull-plank & cedar timber-frame wall ({k})",
        )
    return out


def _make_hs_win_porthole() -> Image.Image:
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    dw_out = rc("wood", 0)
    ch_lo, ch_mid, ch_hi = rc("cha", 3), rc("cha", 5), rc("cha", 6)
    gl_dk, gl_mid, gl_hi = rc("glass", 1), rc("glass", 3), rc("glass", 6)

    # Heavy riveted bronze circular ship's porthole
    for y in range(2, 14):
        for x in range(2, 14):
            dx = x - 7.5
            dy = y - 7.5
            d2 = dx * dx + dy * dy
            if d2 <= 32.0:
                if d2 >= 21.0:
                    _set(im, x, y, dw_out)
                elif d2 >= 11.0:
                    _set(im, x, y, ch_hi if (dx + dy) < 0 else ch_lo)
                else:
                    _set(im, x, y, gl_dk if dy < -1.0 else gl_mid)
    # Brass rivets & crisp sea-glass gleam
    for rx, ry in ((7, 3), (12, 7), (7, 12), (3, 7)):
        _set(im, rx, ry, ch_mid)
    _set(im, 6, 7, gl_hi)
    _set(im, 7, 6, gl_hi)
    return im


def _make_hs_win_tavern_lit() -> Image.Image:
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    dw_out, dw_mid = rc("wood", 0), rc("wood", 3)
    md_lo, md_mid, md_hi = rc("midori", 2), rc("midori", 4), rc("midori", 6)
    or_mid, or_hi = rc("orange", 3), rc("orange", 5)
    yl_hi = rc("yellow", 5)

    # Open verdigris-painted wooden shutters flanking a warm lantern-lit tavern casement (1 component!)
    _fill(im, 1, 2, 15, 14, dw_out)
    _fill(im, 3, 1, 13, 2, dw_out)
    _fill(im, 4, 2, 12, 3, rc("cedar", 5))
    # Left & right open louvered shutters (x=1..4 and x=12..15)
    _fill(im, 2, 3, 4, 13, md_mid)
    _fill(im, 12, 3, 14, 13, md_lo)
    for sy in (4, 7, 10):
        _set(im, 2, sy, md_hi)
        _set(im, 13, sy, md_mid)
    # Warm glowing diamond-leaded tavern panes (x=5..11, y=3..12)
    _fill(im, 5, 3, 11, 12, or_mid)
    _fill(im, 6, 4, 10, 11, or_hi)
    _set(im, 6, 5, yl_hi)
    _set(im, 9, 8, yl_hi)
    _fill(im, 7, 3, 9, 12, dw_mid)
    _fill(im, 5, 7, 11, 8, dw_mid)
    # Heavy cedar window sill
    _fill(im, 2, 12, 14, 13, rc("cedar", 5))
    _fill(im, 2, 13, 14, 14, rc("wood", 2))
    return im


def _make_hs_win_shutter() -> Image.Image:
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    dw_out, dw_lo = rc("wood", 0), rc("darkwood", 2)
    cd_mid, cd_hi = rc("cedar", 4), rc("cedar", 5)
    gl_dk, gl_mid, gl_hi = rc("glass", 1), rc("glass", 3), rc("glass", 5)
    md_mid, md_hi = rc("midori", 3), rc("midori", 5)

    # Timber-framed sea-breeze loft window with half-closed sea-green shutters
    _fill(im, 2, 2, 14, 14, dw_out)
    _fill(im, 3, 2, 13, 3, cd_hi)
    _fill(im, 3, 3, 13, 12, gl_mid)
    _fill(im, 3, 3, 13, 5, gl_dk)
    # Left shutter folded partly across
    _fill(im, 3, 3, 6, 12, md_mid)
    _fill(im, 3, 3, 4, 12, md_hi)
    _fill(im, 10, 3, 13, 12, md_mid)
    _fill(im, 7, 3, 9, 12, dw_lo)
    _set(im, 6, 8, gl_hi)
    _set(im, 9, 6, gl_hi)
    # Sill with coiled rope tie
    _fill(im, 2, 12, 14, 13, cd_hi)
    _fill(im, 2, 13, 14, 14, cd_mid)
    return im


def _make_hs_win_chandler_2x1() -> Image.Image:
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    dw_out, dw_lo = rc("wood", 0), rc("darkwood", 2)
    cd_lo, cd_mid, cd_hi = rc("cedar", 2), rc("cedar", 4), rc("cedar", 6)
    gl_dk, gl_mid, gl_hi = rc("glass", 1), rc("glass", 3), rc("glass", 6)

    # Wide 2x1 ship-chandler display window framed in cedar beams
    _fill(im, 1, 1, 31, 15, dw_out)
    _fill(im, 2, 2, 30, 3, cd_hi)
    _fill(im, 2, 3, 30, 13, cd_mid)
    _fill(im, 3, 3, 29, 12, gl_mid)
    _fill(im, 3, 3, 29, 5, gl_dk)
    # Interior nautical goods display: brass lantern (left) + coiled hemp rope & green glass float (right)
    _fill(im, 6, 8, 10, 12, rc("cha", 5))
    _fill(im, 7, 9, 9, 11, rc("orange", 5))
    _fill(im, 19, 9, 23, 12, cd_hi)
    _fill(im, 24, 9, 27, 12, rc("teal", 4))
    # Mullions
    _fill(im, 15, 3, 17, 12, dw_lo)
    _fill(im, 9, 3, 10, 12, cd_lo)
    _fill(im, 22, 3, 23, 12, cd_lo)
    for k in range(4):
        _set(im, 4 + k, 8 - k, gl_hi)
        _set(im, 18 + k, 8 - k, gl_hi)
    # Heavy driftwood sill
    _fill(im, 2, 12, 30, 13, cd_hi)
    _fill(im, 2, 13, 30, 14, cd_lo)
    return im


def _make_hs_door_boatyard_2x2() -> Image.Image:
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    dw_out, dw_lo, dw_mid = rc("wood", 0), rc("darkwood", 2), rc("darkwood", 4)
    wd_lo, wd_mid, wd_hi = rc("wood", 2), rc("wood", 4), rc("wood", 6)
    cd_mid, cd_hi = rc("cedar", 4), rc("cedar", 6)
    st_lo, st_mid, st_hi = rc("steel", 2), rc("steel", 4), rc("steel", 6)
    fg_lo, fg_hi = rc("flagstone", 1), rc("flagstone", 4)

    # Heavy timber gantry lintel & boatyard double cargo frame (x=1..31, y=0..32)
    _fill(im, 1, 0, 31, 4, dw_out)
    _fill(im, 2, 1, 30, 3, cd_hi)
    _fill(im, 2, 3, 30, 4, wd_lo)
    _fill(im, 2, 4, 30, 32, dw_out)
    _fill(im, 3, 4, 5, 30, cd_mid)
    _fill(im, 27, 4, 29, 30, wd_mid)

    # Upper ventilation louver transom & iron hoist hook (y=4..10)
    _fill(im, 5, 4, 27, 10, dw_lo)
    for gx in range(6, 26, 3):
        _fill(im, gx, 5, gx + 2, 9, rc("glass", 2))
    _fill(im, 14, 3, 18, 8, dw_out)
    _fill(im, 15, 4, 17, 7, st_hi)
    _fill(im, 5, 9, 27, 11, cd_mid)

    # Wide planked double boatyard doors with diagonal X-bracing & iron strap hinges (y=11..29)
    _fill(im, 5, 11, 27, 30, wd_mid)
    for px in range(6, 27, 3):
        _fill(im, px, 11, px + 1, 30, wd_lo)
    _fill(im, 15, 11, 17, 30, dw_out)  # center seam
    # Left & right cedar X-brace rails
    for lx0, lx1 in ((6, 15), (17, 26)):
        _fill(im, lx0, 12, lx1, 14, cd_hi)
        _fill(im, lx0, 26, lx1, 28, cd_mid)
        for d in range(min(lx1 - lx0, 12)):
            _set(im, lx0 + d, 14 + d, cd_hi)
            _set(im, lx1 - 1 - d, 14 + d, wd_hi)
    # Forged iron strap hinges & ring handles
    for hy in (14, 25):
        _fill(im, 5, hy, 11, hy + 2, st_mid)
        _set(im, 6, hy, st_hi)
        _fill(im, 21, hy, 27, hy + 2, st_lo)
        _set(im, 25, hy, st_mid)
    _fill(im, 13, 20, 15, 22, rc("cha", 6))
    _fill(im, 17, 20, 19, 22, rc("cha", 5))

    # Grounded quay flagstone threshold flush at y=30..31
    _fill(im, 1, 30, 31, 32, dw_out)
    _fill(im, 2, 30, 30, 31, fg_hi)
    _fill(im, 2, 29, 30, 30, fg_lo)
    _ = dw_mid
    return im


def _make_hs_door_tavern_1x2() -> Image.Image:
    im = Image.new("RGBA", (16, 32), TRANSPARENT)
    dw_out, dw_lo = rc("wood", 0), rc("darkwood", 2)
    cd_lo, cd_mid, cd_hi = rc("cedar", 2), rc("cedar", 4), rc("cedar", 6)
    ch_mid, ch_hi = rc("cha", 5), rc("cha", 6)

    # Captain's tavern plank doorway with glowing brass porthole window (16x32)
    _fill(im, 1, 0, 15, 4, dw_out)
    _fill(im, 2, 1, 14, 3, cd_hi)
    _fill(im, 2, 4, 14, 32, dw_out)
    _fill(im, 3, 4, 13, 30, cd_lo)
    _fill(im, 4, 5, 12, 30, cd_mid)
    for px in (6, 9):
        _fill(im, px, 5, px + 1, 30, dw_lo)
    # Brass porthole in upper door leaf with warm tavern lantern glow
    _fill(im, 5, 8, 11, 14, dw_out)
    _fill(im, 6, 9, 10, 13, ch_hi)
    _fill(im, 7, 10, 9, 12, rc("orange", 5))
    # Iron strap hinges + brass latch
    _fill(im, 4, 16, 8, 17, rc("steel", 4))
    _fill(im, 4, 25, 8, 26, rc("steel", 4))
    _set(im, 10, 20, ch_hi)
    _set(im, 10, 21, ch_mid)
    # Stone threshold step flush at y=30..31
    _fill(im, 1, 30, 15, 32, dw_out)
    _fill(im, 2, 30, 14, 31, rc("flagstone", 4))
    return im


def _make_hs_door_hatch_2x1() -> Image.Image:
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    dw_out, dw_lo = rc("wood", 0), rc("darkwood", 2)
    wd_mid, wd_hi = rc("wood", 4), rc("wood", 5)
    cd_hi = rc("cedar", 5)
    st_mid, st_hi = rc("steel", 4), rc("steel", 6)

    # Compact 1-row wharf storehouse double timber hatch doors
    _fill(im, 1, 0, 31, 3, dw_out)
    _fill(im, 2, 1, 30, 2, cd_hi)
    _fill(im, 2, 3, 30, 16, dw_out)
    _fill(im, 3, 3, 29, 14, wd_mid)
    for px in range(5, 28, 4):
        _fill(im, px, 3, px + 1, 14, dw_lo)
    _fill(im, 15, 3, 17, 14, dw_out)
    _fill(im, 4, 5, 14, 6, wd_hi)
    _fill(im, 18, 5, 28, 6, wd_hi)
    # Iron strap hinges & ring pulls
    _fill(im, 3, 7, 8, 8, st_mid)
    _fill(im, 24, 7, 29, 8, st_mid)
    _set(im, 13, 9, st_hi)
    _set(im, 18, 9, st_hi)
    # Flush quay threshold
    _fill(im, 1, 14, 31, 16, dw_out)
    _fill(im, 2, 14, 30, 15, rc("flagstone", 4))
    return im


def _make_hs_awning_canvas_2x1() -> Image.Image:
    im = make_awning_overlay("navy", "cream", width_tiles=2, striped=True)
    # Add cedar spar pole across y=3..4 with rope lashings
    _fill(im, 1, 3, 31, 4, rc("wood", 0))
    _fill(im, 2, 4, 30, 5, rc("cedar", 5))
    for rx in range(4, 29, 4):
        _set(im, rx, 4, rc("cream", 6))
    return im


def _make_hs_awning_net_2x1() -> Image.Image:
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    dw_out = rc("wood", 0)
    cd_mid, cd_hi = rc("cedar", 4), rc("cedar", 6)
    md_lo, md_mid, md_hi = rc("midori", 2), rc("midori", 4), rc("midori", 6)

    # Driftwood & sea-green weathered tarp canopy draped with cork floats (1 component!)
    _fill(im, 1, 3, 31, 13, dw_out)
    _fill(im, 2, 4, 30, 5, cd_hi)
    for y in range(5, 11):
        for x in range(2, 30):
            if (x + y) % 4 == 0:
                _set(im, x, y, cd_mid)  # hemp net cord
            elif y == 5:
                _set(im, x, y, md_hi)
            elif y >= 9:
                _set(im, x, y, md_lo)
            else:
                _set(im, x, y, md_mid)
    # Hanging orange/wood cork floats along valance y=11
    for fx in (5, 11, 17, 23, 27):
        _fill(im, fx, 10, fx + 2, 12, rc("orange", 4))
        _set(im, fx, 10, rc("orange", 5))
    return im


def _make_hs_sign_anchor_1x1() -> Image.Image:
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    dw_out, cd_hi = rc("wood", 0), rc("cedar", 5)
    st_lo, st_mid, st_hi = rc("steel", 2), rc("steel", 4), rc("steel", 6)

    # Timber wall gibbet arm + hanging forged iron anchor sign (1 component!)
    _fill(im, 1, 2, 14, 4, dw_out)
    _fill(im, 2, 2, 13, 3, cd_hi)
    _fill(im, 1, 2, 3, 9, dw_out)
    # Chain + plaque background
    _fill(im, 7, 4, 10, 6, dw_out)
    _fill(im, 4, 6, 13, 15, dw_out)
    _fill(im, 5, 7, 12, 14, rc("navy", 1))
    # Crisp iron anchor silhouette inside plaque
    _fill(im, 8, 7, 9, 13, st_hi)    # vertical shank
    _fill(im, 6, 8, 11, 9, st_mid)   # cross stock
    _fill(im, 6, 12, 11, 13, st_hi)  # bottom crown
    _set(im, 5, 11, st_hi)           # left fluke
    _set(im, 11, 11, st_lo)          # right fluke
    return im


def _make_hs_sign_fish_1x1() -> Image.Image:
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    dw_out = rc("wood", 0)
    cd_mid, cd_hi = rc("cedar", 4), rc("cedar", 6)
    tl_mid, tl_hi = rc("tile", 4), rc("tile", 6)
    cw_hi = rc("coolwhite", 5)

    # Cedar hanging bracket + carved sea-bream fish tavern sign
    _fill(im, 1, 2, 15, 4, dw_out)
    _fill(im, 2, 2, 14, 3, cd_hi)
    _fill(im, 5, 4, 7, 7, dw_out)
    _fill(im, 11, 4, 13, 7, dw_out)
    # Carved fish body (x=2..15, y=6..13)
    _fill(im, 3, 6, 13, 13, dw_out)
    _fill(im, 12, 7, 15, 12, dw_out)  # forked tail outline
    _fill(im, 4, 7, 11, 12, tl_mid)
    _fill(im, 5, 7, 10, 9, tl_hi)
    _fill(im, 5, 10, 10, 12, cw_hi)   # silver belly
    _fill(im, 12, 8, 14, 11, cd_mid)  # tail fin
    _set(im, 5, 8, dw_out)            # fish eye
    return im


def _make_hs_sign_board_2x1() -> Image.Image:
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    dw_out, dw_lo = rc("wood", 0), rc("darkwood", 2)
    cd_mid, cd_hi = rc("cedar", 4), rc("cedar", 6)
    cr_hi = rc("cream", 6)
    md_hi = rc("midori", 6)

    # Driftwood & brass-riveted shipyard signboard (x=1..31, y=3..13)
    _fill(im, 1, 3, 31, 13, dw_out)
    _fill(im, 2, 4, 30, 12, cd_mid)
    _fill(im, 2, 4, 30, 5, cd_hi)
    _fill(im, 3, 5, 29, 11, dw_lo)
    # Brass corner rivets
    for rx, ry in ((3, 5), (28, 5), (3, 10), (28, 10)):
        _set(im, rx, ry, rc("cha", 6))
    # Ship wheel / compass rose emblem on left + crisp painted lettering blocks
    _fill(im, 5, 6, 10, 10, md_hi)
    _fill(im, 6, 7, 9, 9, cr_hi)
    _set(im, 7, 8, dw_out)
    for gx in (12, 16, 20, 24):
        _fill(im, gx, 7, gx + 3, 9, cr_hi)
    return im


def _make_hs_prop_crowsnest_1x2() -> Image.Image:
    im = Image.new("RGBA", (16, 32), TRANSPARENT)
    dw_out, dw_lo = rc("wood", 0), rc("darkwood", 2)
    wd_mid = rc("wood", 4)
    cd_mid, cd_hi = rc("cedar", 4), rc("cedar", 6)
    md_mid, md_hi = rc("midori", 4), rc("midori", 6)

    # Top masthead + sea-green wind pennant (y=1..9)
    _fill(im, 7, 1, 9, 28, dw_out)
    _fill(im, 7, 2, 8, 27, cd_hi)
    _fill(im, 9, 2, 15, 6, dw_out)
    _fill(im, 9, 3, 14, 5, md_hi)
    _set(im, 12, 4, md_mid)

    # Wooden barrel crow's-nest lookout tub (x=3..13, y=9..17)
    _fill(im, 3, 9, 13, 17, dw_out)
    _fill(im, 4, 10, 12, 11, cd_hi)
    _fill(im, 4, 11, 12, 16, wd_mid)
    for sx in (5, 7, 9, 11):
        _fill(im, sx, 11, sx + 1, 16, dw_lo)
    _fill(im, 4, 13, 12, 14, rc("steel", 4))  # iron barrel hoop

    # Diagonal rope shrouds leading continuously down into grounded timber mast step (1 component!)
    for d in range(10):
        lx = max(3, 6 - d // 3)
        rx = min(12, 9 + d // 3)
        _fill(im, lx, 17 + d, rx + 1, 18 + d, dw_out)
        _set(im, lx + 1, 17 + d, cd_mid)
        _set(im, 7, 17 + d, cd_hi)
        _set(im, 8, 17 + d, wd_mid)

    # Grounded heavy timber & iron mast-partner roof base flush to y=31
    _fill(im, 2, 27, 14, 32, dw_out)
    _fill(im, 3, 28, 13, 29, cd_hi)
    _fill(im, 3, 29, 13, 31, wd_mid)
    _set(im, 4, 28, rc("steel", 5))
    _set(im, 11, 28, rc("steel", 5))
    return im


def _make_hs_prop_pulley_2x1() -> Image.Image:
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    dw_out, dw_lo = rc("wood", 0), rc("darkwood", 2)
    wd_mid = rc("wood", 4)
    cd_mid, cd_hi = rc("cedar", 4), rc("cedar", 6)
    st_mid, st_hi = rc("steel", 4), rc("steel", 6)

    # Grounded rooftop timber skid frame flush to y=15
    _fill(im, 3, 11, 29, 16, dw_out)
    _fill(im, 4, 12, 28, 13, cd_hi)
    _fill(im, 4, 13, 28, 15, wd_mid)

    # Cantilevered shipwright hoist jib beam & A-frame (x=4..28, y=2..12)
    _fill(im, 4, 3, 27, 7, dw_out)
    _fill(im, 5, 4, 26, 6, cd_hi)
    _fill(im, 8, 6, 24, 12, dw_out)
    _fill(im, 9, 6, 12, 12, cd_mid)
    # Coiled hemp rope winch drum inside A-frame (x=13..21, y=7..11)
    for cx in range(13, 21):
        _fill(im, cx, 7, cx + 1, 11, cd_hi if cx % 2 == 0 else dw_lo)
    # Hanging iron pulley block & hook on left overhang (x=4..9, y=7..12, touching skid at y=11!)
    _fill(im, 5, 7, 9, 12, dw_out)
    _fill(im, 6, 8, 8, 10, st_hi)
    _set(im, 6, 11, st_mid)
    return im


def _make_hs_prop_bell_1x1() -> Image.Image:
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    dw_out = rc("wood", 0)
    cd_mid, cd_hi = rc("cedar", 4), rc("cedar", 6)
    md_mid, md_hi = rc("midori", 4), rc("midori", 6)
    ch_mid, ch_hi = rc("cha", 5), rc("cha", 6)

    # Grounded harbor watch-bell under verdigris copper hood
    _fill(im, 3, 2, 13, 5, dw_out)
    _fill(im, 4, 3, 12, 4, md_hi)
    _fill(im, 5, 2, 11, 3, md_mid)
    # Timber posts + brass bell in center (all connected!)
    _fill(im, 3, 5, 13, 16, dw_out)
    _fill(im, 4, 5, 5, 13, cd_hi)
    _fill(im, 11, 5, 12, 13, cd_mid)
    _fill(im, 6, 6, 10, 11, ch_mid)
    _fill(im, 6, 6, 8, 10, ch_hi)
    _fill(im, 5, 10, 11, 11, ch_hi)
    _set(im, 8, 12, rc("orange", 5))
    # Grounded timber curb flush to y=15
    _fill(im, 3, 13, 13, 15, cd_mid)
    _fill(im, 3, 13, 13, 14, cd_hi)
    return im


def _make_hs_prop_vent_1x1() -> Image.Image:
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    kw_out, kw_mid = rc("kawara", 0), rc("kawara", 3)
    md_lo, md_mid, md_hi = rc("midori", 2), rc("midori", 4), rc("midori", 6)
    ch_mid, ch_hi = rc("cha", 4), rc("cha", 6)

    # Ship-style brass & verdigris cowl ventilator hood grounded on slate curb
    _fill(im, 4, 2, 12, 8, kw_out)
    _fill(im, 5, 3, 11, 7, md_mid)
    _fill(im, 5, 3, 9, 5, md_hi)
    # Open brass cowl mouth facing right/front
    _fill(im, 8, 4, 12, 7, ch_hi)
    _fill(im, 9, 5, 11, 7, ch_mid)
    # Neck + grounded curb flush to y=15
    _fill(im, 5, 8, 11, 12, kw_out)
    _fill(im, 6, 8, 10, 12, md_lo)
    _set(im, 6, 9, md_hi)
    _fill(im, 3, 12, 13, 16, kw_out)
    _fill(im, 4, 13, 12, 15, kw_mid)
    return im


def _build_harbor_shipyard() -> dict[str, tuple[Image.Image, str, str, str]]:
    out: dict[str, tuple[Image.Image, str, str, str]] = {}
    out.update(_build_hs_roofs())
    out.update(_build_hs_walls())
    out["bd_hs_win_porthole"] = (_make_hs_win_porthole(), "window", "win", "Bronze-rimmed circular ship porthole window")
    out["bd_hs_win_tavern_lit"] = (_make_hs_win_tavern_lit(), "window", "win", "Verdigris-shuttered warm lantern-lit harbor tavern window")
    out["bd_hs_win_shutter"] = (_make_hs_win_shutter(), "window", "win", "Timber sea-breeze shuttered shipyard loft window")
    out["bd_hs_win_chandler_2x1"] = (_make_hs_win_chandler_2x1(), "window", "win", "Wide 2x1 ship-chandler display window with lantern & rope")
    out["bd_hs_door_boatyard_2x2"] = (_make_hs_door_boatyard_2x2(), "door_cavity", "door", "Wide X-braced boatyard double timber cargo doors 2x2")
    out["bd_hs_door_tavern_1x2"] = (_make_hs_door_tavern_1x2(), "door_cavity", "door", "Weathered captain tavern plank door with brass porthole 1x2")
    out["bd_hs_door_hatch_2x1"] = (_make_hs_door_hatch_2x1(), "door_cavity", "door", "Compact wharf storehouse double timber doors 2x1")
    out["bd_hs_awning_canvas_2x1"] = (_make_hs_awning_canvas_2x1(), "prop_addon", "awning", "Nautical navy & sailcloth striped canvas awning 2x1")
    out["bd_hs_awning_net_2x1"] = (_make_hs_awning_net_2x1(), "prop_addon", "awning", "Sea-green dock canopy draped with hemp net & cork floats 2x1")
    out["bd_hs_sign_anchor_1x1"] = (_make_hs_sign_anchor_1x1(), "prop_addon", "sign", "Hanging forged-iron ship anchor tavern/guild sign 1x1")
    out["bd_hs_sign_fish_1x1"] = (_make_hs_sign_fish_1x1(), "prop_addon", "sign", "Carved silver-blue sea bream hanging fishmonger sign 1x1")
    out["bd_hs_sign_board_2x1"] = (_make_hs_sign_board_2x1(), "prop_addon", "sign", "Driftwood & brass-riveted shipyard fascia signboard 2x1")
    out["bd_hs_prop_crowsnest_1x2"] = (_make_hs_prop_crowsnest_1x2(), "prop_addon", "prop", "Grounded rooftop timber lookout crow's-nest mast & pennant 1x2")
    out["bd_hs_prop_pulley_2x1"] = (_make_hs_prop_pulley_2x1(), "prop_addon", "prop", "Grounded rooftop shipwright A-frame cargo hoist & pulley 2x1")
    out["bd_hs_prop_bell_1x1"] = (_make_hs_prop_bell_1x1(), "prop_addon", "prop", "Grounded harbor watch-bell under verdigris copper hood 1x1")
    out["bd_hs_prop_vent_1x1"] = (_make_hs_prop_vent_1x1(), "prop_addon", "prop", "Grounded ship-style brass & verdigris cowl ventilator 1x1")
    return out


# ===========================================================================
# DISTRICT 3: NOBLE MANOR (`bd_nm_*` — 40 parts)
# ===========================================================================


def _build_nm_roofs() -> dict[str, tuple[Image.Image, str, str, str]]:
    out: dict[str, tuple[Image.Image, str, str, str]] = {}
    tiles = make_sloped_roof_set("rooftile", "aka", pattern="terracotta")
    rt_out, rt_lo, rt_mid, rt_hi = rc("rooftile", 0), rc("rooftile", 2), rc("rooftile", 4), rc("rooftile", 5)
    ak_out, ak_lo, ak_mid, ak_hi = rc("aka", 0), rc("aka", 2), rc("aka", 4), rc("aka", 6)
    br_mid = rc("brick", 4)
    yl_mid, yl_hi = rc("yellow", 3), rc("yellow", 5)
    cr_mid, cr_hi = rc("cream", 4), rc("cream", 6)

    # Interleave warm terracotta & royal burgundy clay barrel tiles
    for key, im in tiles.items():
        x0 = 3 if key.endswith("_l") else 0
        x1 = 13 if key.endswith("_r") else 16
        y0 = 8 if key.startswith("ridge") else 0
        y1 = 12 if key.startswith("eave") else 16
        for y in range(y0, y1):
            course = y % 5
            for x in range(x0, x1):
                rib = x % 4
                is_burgundy = ((x // 4 + y // 5) % 3 == 0)
                if course == 4:
                    _set(im, x, y, ak_lo if is_burgundy else rt_lo)
                elif rib == 1:
                    _set(im, x, y, ak_hi if is_burgundy else rt_hi)
                elif rib == 2:
                    _set(im, x, y, br_mid if is_burgundy else rt_mid)

    # Gilded fleur-de-lis finials on ridge_l / ridge_r & burgundy cresting on ridge_m
    rl = tiles["ridge_l"]
    _fill(rl, 1, 0, 5, 7, ak_out)
    _fill(rl, 2, 1, 4, 6, yl_mid)
    _set(rl, 2, 1, yl_hi)
    _set(rl, 3, 2, yl_hi)

    rr = tiles["ridge_r"]
    _fill(rr, 11, 0, 15, 7, ak_out)
    _fill(rr, 12, 1, 14, 6, yl_mid)
    _set(rr, 12, 1, yl_hi)

    rm = tiles["ridge_m"]
    _fill(rm, 0, 3, 16, 5, ak_hi)
    _fill(rm, 0, 5, 16, 7, ak_mid)
    _fill(rm, 7, 2, 9, 5, yl_mid)
    _set(rm, 7, 2, yl_hi)

    # Classical carved cream dentil cornice along eaves
    for key in ("eave_l", "eave_m", "eave_r"):
        im = tiles[key]
        xs = 3 if key == "eave_l" else 0
        xe = 13 if key == "eave_r" else 16
        _fill(im, xs, 12, xe, 13, cr_hi)
        for dx in range(xs + 1, xe - 1, 3):
            _set(im, dx, 13, cr_mid)
            _set(im, dx + 1, 13, rc("stone", 3))
    _ = rt_out

    for k, im in tiles.items():
        out[f"bd_nm_roof_terracotta_{k}"] = (
            im,
            "structural",
            "roof",
            f"Noble Manor warm terracotta & burgundy barrel-tile sloped roof ({k})",
        )
    return out


def _build_nm_walls() -> dict[str, tuple[Image.Image, str, str, str]]:
    out: dict[str, tuple[Image.Image, str, str, str]] = {}

    # Wall 1: Refined cream & kinari lime plaster with dressed limestone quoins
    plaster = make_wall_set("cream", "stone", texture="stucco", plinth_ramp="stone")
    cr_lo, cr_mid, cr_hi = rc("cream", 3), rc("cream", 5), rc("cream", 6)
    kn_mid = rc("kinari", 4)
    st_out, st_lo, st_mid, st_hi = rc("stone", 0), rc("stone", 2), rc("stone", 4), rc("stone", 6)
    for k, im in plaster.items():
        is_gf = k.startswith("gf_")
        x0 = 2 if k.endswith("_l") else 0
        x1 = 14 if k.endswith("_r") else 16
        y_max = 11 if is_gf else 15
        for y in range(2, y_max):
            for x in range(x0, x1):
                h = (x * 11 + y * 19) % 17
                _set(im, x, y, cr_hi if h == 0 else (kn_mid if h == 7 else cr_mid))
        # Classical molded upper frieze
        _fill(im, x0, 0, x1, 1, cr_hi)
        _fill(im, x0, 1, x1, 2, cr_lo)
        if k == "mB":
            # Subtle recessed classical pilaster strip
            _fill(im, 7, 2, 9, y_max, cr_hi)
            _fill(im, 9, 2, 10, y_max, cr_lo)
        if k.endswith("_l"):
            for qy in range(2, y_max - 1, 4):
                _fill(im, 1, qy, 4, min(qy + 3, y_max), st_hi)
                _set(im, 3, qy + 2, st_mid)
        if k.endswith("_r"):
            for qy in range(2, y_max - 1, 4):
                _fill(im, 12, qy, 15, min(qy + 3, y_max), st_mid)
                _set(im, 14, qy + 2, st_lo)
        if is_gf:
            _fill(im, x0, 11, x1, 12, st_hi)
            _fill(im, x0, 12, x1, 14, st_mid)
            _fill(im, x0, 14, x1, 15, st_lo)
            _fill(im, 0, 15, 16, 16, st_out)
    for k, im in plaster.items():
        out[f"bd_nm_wall_plaster_{k}"] = (
            im,
            "structural",
            "wall",
            f"Noble Manor refined cream plaster & stone-quoin wall ({k})",
        )

    # Wall 2: Aristocratic Beodeul half-timbered walnut-and-cream plaster over ashlar stone 1F base
    ht = make_wall_set("kinari", "wood", texture="stucco", plinth_ramp="stone")
    wd_out, wd_lo, wd_mid, wd_hi = rc("wood", 0), rc("wood", 2), rc("wood", 4), rc("wood", 5)
    kn_lo, kn_hi = rc("kinari", 3), rc("kinari", 5)
    for k, im in ht.items():
        is_gf = k.startswith("gf_")
        x0 = 2 if k.endswith("_l") else 0
        x1 = 14 if k.endswith("_r") else 16
        if not is_gf:
            _fill(im, x0, 2, x1, 14, kn_hi)
            # Top & bottom horizontal walnut wall-plates + central stud
            _fill(im, x0, 0, x1, 2, wd_mid)
            _fill(im, x0, 0, x1, 1, wd_hi)
            _fill(im, x0, 14, x1, 16, wd_lo)
            _fill(im, 7, 2, 9, 14, wd_mid)
            _fill(im, 7, 2, 8, 14, wd_hi)
            if k == "mB":
                # Tudor diagonal walnut struts forming rich half-timber pattern
                for d in range(5):
                    _set(im, 2 + d, 12 - d * 2, wd_mid)
                    _set(im, 3 + d, 12 - d * 2, wd_lo)
                    _set(im, 13 - d, 12 - d * 2, wd_mid)
                    _set(im, 12 - d, 12 - d * 2, wd_lo)
        else:
            # Ground-floor dressed limestone ashlar under heavy timber jetty bressummer beam!
            _fill(im, x0, 0, x1, 2, wd_mid)
            _fill(im, x0, 2, x1, 3, wd_lo)
            for y in range(3, 12):
                off = ((y // 4) % 2) * 5
                for x in range(x0, x1):
                    if y % 4 == 3 or (x + off) % 8 == 7:
                        _set(im, x, y, st_lo)
                    elif y % 4 == 0:
                        _set(im, x, y, st_hi)
                    else:
                        _set(im, x, y, st_mid)
            _fill(im, x0, 12, x1, 14, st_mid)
            _fill(im, x0, 14, x1, 15, st_lo)
            _fill(im, 0, 15, 16, 16, st_out)
        if k.endswith("_l"):
            _fill(im, 0, 0, 1, 16, wd_out if not is_gf else st_out)
            _fill(im, 1, 0, 2, 15, wd_hi if not is_gf else st_hi)
        elif k.endswith("_r"):
            _fill(im, 14, 0, 15, 15, wd_lo if not is_gf else st_lo)
            _fill(im, 15, 0, 16, 16, wd_out if not is_gf else st_out)
    _ = kn_lo
    for k, im in ht.items():
        out[f"bd_nm_wall_halftimber_{k}"] = (
            im,
            "structural",
            "wall",
            f"Noble Manor walnut half-timber & ashlar stone base wall ({k})",
        )
    return out


def _make_nm_win_flowerbox() -> Image.Image:
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    st_out, st_mid = rc("stone", 0), rc("stone", 4)
    cr_hi = rc("cream", 6)
    gl_dk, gl_mid, gl_hi = rc("glass", 1), rc("glass", 3), rc("glass", 6)
    wd_out, wd_mid, wd_hi = rc("wood", 0), rc("wood", 4), rc("cedar", 5)

    # Carved cream-stone mullioned window with blooming flower box
    _fill(im, 3, 1, 13, 12, st_out)
    _fill(im, 4, 2, 12, 3, cr_hi)
    _fill(im, 4, 3, 12, 11, gl_mid)
    _fill(im, 4, 3, 12, 5, gl_dk)
    _fill(im, 7, 3, 9, 11, cr_hi)
    _fill(im, 4, 6, 12, 7, st_mid)
    _set(im, 5, 8, gl_hi)
    _set(im, 10, 5, gl_hi)
    # Overflowing cedar flower box at y=10..15 (1 connected component!)
    _fill(im, 2, 10, 14, 15, wd_out)
    _fill(im, 3, 10, 13, 12, rc("foliage", 4))
    for fx, col in ((3, rc("foliage", 6)), (5, rc("red", 4)), (7, rc("yellow", 5)), (9, rc("pink", 5)), (11, rc("red", 5))):
        _set(im, fx, 10, col)
        _set(im, fx + 1, 11, rc("foliage", 5))
    _fill(im, 3, 12, 13, 14, wd_mid)
    _fill(im, 3, 12, 13, 13, wd_hi)
    return im


def _make_nm_win_bow_2x1() -> Image.Image:
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_lo, st_mid = rc("stone", 0), rc("stone", 2), rc("stone", 4)
    cr_mid, cr_hi = rc("cream", 5), rc("cream", 6)
    rt_mid, rt_hi = rc("rooftile", 3), rc("rooftile", 5)
    gl_dk, gl_mid, gl_hi = rc("glass", 1), rc("glass", 3), rc("glass", 6)

    # Projecting 3/4 noble mullioned bow window with terracotta hipped hood & flower planter
    _fill(im, 3, 0, 29, 3, st_out)
    _fill(im, 4, 1, 28, 3, rt_mid)
    _fill(im, 5, 1, 20, 2, rt_hi)
    _fill(im, 2, 3, 30, 15, st_out)
    _fill(im, 3, 3, 29, 4, cr_hi)
    # 4 faceted bow-window glass bays (angled side panes + wide center panes)
    bays = [(4, 8), (10, 15), (17, 22), (24, 28)]
    for idx, (bx0, bx1) in enumerate(bays):
        _fill(im, bx0, 4, bx1, 11, gl_mid)
        _fill(im, bx0, 4, bx1, 6, gl_dk)
        _set(im, bx0 + 1, 8, gl_hi)
        if idx in (1, 2):
            _fill(im, bx0 + 1, 9, bx1 - 1, 11, rc("yellow", 4))  # warm salon glow inside
    # Cream limestone mullions
    for mx in (8, 15, 22):
        _fill(im, mx, 4, mx + 2, 11, cr_mid)
        _fill(im, mx, 4, mx + 1, 11, cr_hi)
    # Continuous blooming flower ledge & carved corbel base (y=11..14)
    _fill(im, 3, 11, 29, 12, rc("foliage", 4))
    for fx, c in ((5, rc("pink", 5)), (9, rc("yellow", 5)), (14, rc("red", 4)), (19, rc("pink", 4)), (24, rc("yellow", 5))):
        _set(im, fx, 11, c)
    _fill(im, 3, 12, 29, 13, cr_hi)
    _fill(im, 3, 13, 29, 14, st_mid)
    _ = st_lo
    return im


def _make_nm_win_balcony() -> Image.Image:
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    st_out, st_lo = rc("stone", 0), rc("stone", 2)
    cr_hi = rc("cream", 6)
    kr_out = rc("kuro", 0)
    yl_mid, yl_hi = rc("yellow", 3), rc("yellow", 5)

    # Arched French window with warm chandelier light + gilded wrought-iron balustrade
    _fill(im, 4, 1, 12, 3, st_out)
    _fill(im, 3, 3, 13, 11, st_out)
    _fill(im, 4, 2, 12, 10, cr_hi)
    _fill(im, 5, 3, 11, 10, rc("orange", 3))
    _fill(im, 6, 4, 10, 9, yl_hi)
    _fill(im, 7, 3, 9, 10, st_lo)
    # Projecting gilded wrought-iron balcony railing (y=9..15)
    _fill(im, 1, 9, 15, 15, kr_out)
    _fill(im, 2, 9, 14, 10, yl_hi)
    for bx in range(3, 14, 2):
        _fill(im, bx, 10, bx + 1, 13, yl_mid)
    _fill(im, 2, 13, 14, 14, cr_hi)
    return im


def _make_nm_win_mullion_lit() -> Image.Image:
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    st_out, st_lo = rc("stone", 0), rc("stone", 2)
    cr_hi = rc("cream", 6)
    ak_mid, ak_hi = rc("aka", 3), rc("aka", 5)
    yl_mid, yl_hi = rc("yellow", 4), rc("yellow", 5)

    # Warm gold-lit manor window with draped royal burgundy curtains
    _fill(im, 2, 2, 14, 14, st_out)
    _fill(im, 3, 2, 13, 3, cr_hi)
    _fill(im, 3, 3, 13, 12, yl_mid)
    _fill(im, 5, 4, 11, 11, yl_hi)
    # Burgundy velvet side drapes inside top corners
    _fill(im, 3, 3, 5, 9, ak_mid)
    _set(im, 4, 4, ak_hi)
    _fill(im, 11, 3, 13, 9, ak_mid)
    # Leaded stone cross mullions
    _fill(im, 7, 3, 9, 12, st_lo)
    _fill(im, 3, 7, 13, 8, st_lo)
    _fill(im, 2, 12, 14, 13, cr_hi)
    return im


def _make_nm_door_manor_2x2() -> Image.Image:
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    st_out, st_lo, st_mid = rc("stone", 0), rc("stone", 2), rc("stone", 4)
    cr_mid, cr_hi = rc("cream", 5), rc("cream", 6)
    ak_out, ak_lo, ak_mid, ak_hi = rc("aka", 0), rc("aka", 2), rc("aka", 4), rc("aka", 5)
    yl_mid, yl_hi = rc("yellow", 4), rc("yellow", 5)

    # Classical portico pediment & twin cream-limestone columns (x=1..31, y=0..32)
    _fill(im, 6, 0, 26, 2, st_out)
    _fill(im, 2, 2, 30, 5, st_out)
    _fill(im, 1, 5, 31, 32, st_out)
    _fill(im, 7, 1, 25, 3, cr_hi)
    _fill(im, 3, 3, 29, 5, cr_mid)
    # Gilded crest keystone in pediment
    _fill(im, 14, 1, 18, 5, yl_mid)
    _fill(im, 15, 2, 17, 4, yl_hi)

    # Twin fluted cream columns on left (x=2..6) and right (x=26..30)
    _fill(im, 2, 5, 6, 30, cr_hi)
    _fill(im, 4, 5, 5, 30, cr_mid)
    _fill(im, 5, 5, 6, 30, st_mid)
    _fill(im, 26, 5, 30, 30, cr_mid)
    _fill(im, 26, 5, 27, 30, cr_hi)
    _fill(im, 29, 5, 30, 30, st_lo)

    # Arched leaded crystal fanlight above manor doors (x=7..25, y=6..11)
    _fill(im, 6, 5, 26, 12, ak_out)
    _fill(im, 7, 6, 25, 10, rc("glass", 4))
    _fill(im, 11, 6, 21, 10, yl_hi)
    for rx in (11, 15, 16, 20):
        _fill(im, rx, 6, rx + 1, 10, cr_hi)
    _fill(im, 6, 10, 26, 11, cr_hi)

    # Royal burgundy-lacquered & gilded double manor doors (x=7..25, y=12..29)
    _fill(im, 7, 12, 25, 30, ak_mid)
    _fill(im, 15, 12, 17, 30, ak_out)
    for lx0, lx1 in ((8, 14), (18, 24)):
        _fill(im, lx0, 13, lx1, 20, ak_hi)
        _fill(im, lx0 + 1, 14, lx1 - 1, 19, ak_lo)
        _fill(im, lx0, 22, lx1, 28, ak_lo)
    # Gilded lion-head ring knockers
    _fill(im, 12, 20, 14, 22, yl_hi)
    _fill(im, 18, 20, 20, 22, yl_hi)

    # Polished cream marble threshold steps flush at y=30..31
    _fill(im, 1, 29, 31, 32, st_out)
    _fill(im, 2, 30, 30, 31, cr_hi)
    _fill(im, 3, 29, 29, 30, cr_mid)
    return im


def _make_nm_door_townhouse_1x2() -> Image.Image:
    im = Image.new("RGBA", (16, 32), TRANSPARENT)
    st_out, st_mid = rc("stone", 0), rc("stone", 4)
    cr_mid, cr_hi = rc("cream", 5), rc("cream", 6)
    wd_out, wd_lo, wd_mid, wd_hi = rc("wood", 0), rc("wood", 2), rc("wood", 4), rc("wood", 6)

    # Refined noble townhouse arched single doorway (16x32)
    _fill(im, 4, 1, 12, 3, st_out)
    _fill(im, 2, 3, 14, 32, st_out)
    _fill(im, 5, 2, 11, 4, cr_hi)
    _fill(im, 3, 4, 13, 30, cr_mid)
    _fill(im, 3, 4, 4, 30, cr_hi)
    # Warm fanlight transom
    _fill(im, 4, 5, 12, 10, wd_out)
    _fill(im, 5, 6, 11, 9, rc("yellow", 5))
    _fill(im, 7, 6, 9, 9, cr_hi)
    _fill(im, 4, 10, 12, 11, cr_hi)
    # Paneled walnut door with gilded knocker
    _fill(im, 4, 11, 12, 30, wd_out)
    _fill(im, 5, 12, 11, 30, wd_mid)
    _fill(im, 6, 13, 10, 19, wd_hi)
    _fill(im, 6, 21, 10, 28, wd_lo)
    _set(im, 9, 20, rc("yellow", 5))
    # Marble threshold flush at y=30..31
    _fill(im, 1, 30, 15, 32, st_out)
    _fill(im, 2, 30, 14, 31, cr_hi)
    _ = st_mid
    return im


def _make_nm_door_garden_2x1() -> Image.Image:
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_mid = rc("stone", 0), rc("stone", 4)
    cr_mid, cr_hi = rc("cream", 5), rc("cream", 6)
    gl_mid, gl_hi = rc("glass", 4), rc("glass", 6)
    yl_hi = rc("yellow", 5)

    # 1-row French conservatory double glass doors framed in cream stone
    _fill(im, 3, 0, 29, 2, st_out)
    _fill(im, 2, 2, 30, 16, st_out)
    _fill(im, 4, 1, 28, 3, cr_hi)
    _fill(im, 3, 3, 29, 14, cr_mid)
    _fill(im, 6, 3, 15, 14, gl_mid)
    _fill(im, 17, 3, 26, 14, gl_mid)
    for gx in (8, 12, 19, 23):
        _set(im, gx, 6, gl_hi)
        _set(im, gx, 10, yl_hi)
    _fill(im, 6, 8, 26, 9, cr_hi)
    _set(im, 14, 9, yl_hi)
    _set(im, 17, 9, yl_hi)
    _fill(im, 1, 14, 31, 16, st_out)
    _fill(im, 2, 14, 30, 15, cr_hi)
    _ = st_mid
    return im


def _make_nm_awning_burgundy_2x1() -> Image.Image:
    im = make_awning_overlay("aka", "cream", width_tiles=2, striped=True)
    # Gilded brass wall bar & gold tassel dots on scalloped fringe
    _fill(im, 1, 3, 31, 4, rc("aka", 0))
    _fill(im, 2, 4, 30, 5, rc("yellow", 4))
    for tx in range(2, 30, 4):
        _set(im, tx, 11, rc("yellow", 5))
    return im


def _make_nm_awning_balustrade_2x1() -> Image.Image:
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_lo, st_mid = rc("stone", 0), rc("stone", 2), rc("stone", 4)
    cr_mid, cr_hi = rc("cream", 5), rc("cream", 6)
    yl_mid, yl_hi = rc("yellow", 3), rc("yellow", 5)

    # Carved cream-stone classical cornice overhang with gilded Juliette rail
    _fill(im, 1, 3, 31, 13, st_out)
    _fill(im, 2, 4, 30, 5, yl_hi)
    for bx in range(3, 29, 3):
        _fill(im, bx, 5, bx + 2, 8, cr_mid if bx % 2 == 0 else yl_mid)
    _fill(im, 2, 8, 30, 10, cr_hi)
    _fill(im, 2, 10, 30, 12, st_mid)
    # End stone scroll brackets
    _fill(im, 2, 12, 6, 15, st_out)
    _fill(im, 3, 12, 5, 14, cr_mid)
    _fill(im, 26, 12, 30, 15, st_out)
    _fill(im, 27, 12, 29, 14, st_lo)
    return im


def _make_nm_sign_crest_1x1() -> Image.Image:
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    st_out = rc("stone", 0)
    cr_hi = rc("cream", 6)
    yl_lo, yl_mid, yl_hi = rc("yellow", 2), rc("yellow", 4), rc("yellow", 5)
    ak_mid, nv_mid = rc("aka", 4), rc("navy", 3)

    # Gilded noble heraldic coat-of-arms shield on carved stone escutcheon
    _fill(im, 3, 2, 13, 13, st_out)
    _fill(im, 5, 13, 11, 15, st_out)
    _fill(im, 4, 3, 12, 12, yl_mid)
    _fill(im, 4, 3, 12, 4, yl_hi)
    _fill(im, 6, 12, 10, 14, yl_lo)
    # Quartered burgundy & royal-blue heraldry + gold cross
    _fill(im, 5, 4, 11, 11, ak_mid)
    _fill(im, 8, 4, 11, 8, nv_mid)
    _fill(im, 5, 8, 8, 11, nv_mid)
    _fill(im, 7, 4, 9, 11, yl_hi)
    _fill(im, 5, 7, 11, 8, yl_hi)
    _set(im, 7, 2, cr_hi)
    return im


def _make_nm_sign_banner_1x2() -> Image.Image:
    im = Image.new("RGBA", (16, 32), TRANSPARENT)
    ak_out, ak_lo, ak_mid, ak_hi = rc("aka", 0), rc("aka", 2), rc("aka", 4), rc("aka", 5)
    yl_mid, yl_hi = rc("yellow", 4), rc("yellow", 5)

    # Gilded lance crossbar + royal burgundy silk house banner trimmed in gold
    _fill(im, 1, 2, 15, 5, ak_out)
    _fill(im, 2, 3, 14, 4, yl_hi)
    _fill(im, 3, 5, 13, 27, ak_out)
    _fill(im, 6, 27, 10, 30, ak_out)
    _fill(im, 4, 5, 12, 26, ak_mid)
    _fill(im, 4, 5, 5, 26, yl_mid)
    _fill(im, 11, 5, 12, 26, yl_mid)
    _fill(im, 5, 6, 6, 25, ak_hi)
    _fill(im, 10, 6, 11, 25, ak_lo)
    _fill(im, 7, 26, 9, 29, yl_hi)
    # Gilded fleur-de-lis crest in center
    _fill(im, 7, 10, 9, 18, yl_hi)
    _fill(im, 6, 13, 10, 15, yl_hi)
    _set(im, 6, 12, yl_mid)
    _set(im, 9, 12, yl_mid)
    return im


def _make_nm_sign_plaque_2x1() -> Image.Image:
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    ak_out, ak_lo, ak_mid = rc("aka", 0), rc("aka", 2), rc("aka", 4)
    yl_mid, yl_hi = rc("yellow", 4), rc("yellow", 5)
    cr_hi = rc("cream", 6)

    # Gilded frame & royal burgundy enamel salon/guild nameplate (x=1..31, y=3..13)
    _fill(im, 1, 3, 31, 13, ak_out)
    _fill(im, 2, 4, 30, 12, yl_mid)
    _fill(im, 2, 4, 30, 5, yl_hi)
    _fill(im, 3, 5, 29, 11, ak_lo)
    _fill(im, 4, 6, 28, 10, ak_mid)
    # Central crown emblem + crisp cream/gold serif blocks
    _fill(im, 14, 6, 18, 9, yl_hi)
    _set(im, 15, 7, ak_lo)
    for gx in (5, 9, 20, 24):
        _fill(im, gx, 7, gx + 3, 9, cr_hi)
    return im


def _make_nm_prop_dormer_1x1() -> Image.Image:
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    rt_out, rt_mid, rt_hi = rc("rooftile", 0), rc("rooftile", 4), rc("rooftile", 5)
    st_out, st_mid = rc("stone", 0), rc("stone", 4)
    cr_mid, cr_hi = rc("cream", 5), rc("cream", 6)
    yl_hi = rc("yellow", 5)

    # Grounded noble terracotta gabled dormer with gilded finial & warm window
    _fill(im, 7, 1, 9, 3, rt_out)
    _set(im, 7, 1, yl_hi)
    _fill(im, 4, 3, 12, 6, rt_out)
    _fill(im, 2, 6, 14, 16, st_out)
    _fill(im, 5, 4, 11, 6, rt_hi)
    _fill(im, 3, 6, 13, 8, rt_mid)
    _fill(im, 3, 8, 13, 15, cr_mid)
    _fill(im, 3, 8, 5, 14, cr_hi)
    _fill(im, 6, 8, 10, 14, st_out)
    _fill(im, 7, 9, 9, 13, yl_hi)
    _fill(im, 3, 14, 13, 15, st_mid)
    return im


def _make_nm_prop_chimney_1x2() -> Image.Image:
    im = Image.new("RGBA", (16, 32), TRANSPARENT)
    br_out, br_lo, br_mid, br_hi = rc("brick", 0), rc("brick", 2), rc("brick", 4), rc("brick", 5)
    st_mid, cr_hi = rc("stone", 4), rc("cream", 6)
    rt_mid, rt_hi = rc("rooftile", 4), rc("rooftile", 5)

    # Twin terracotta chimney pots atop dressed-stone & warm-brick manor stack (16x32)
    _fill(im, 4, 2, 7, 7, br_out)
    _fill(im, 9, 2, 12, 7, br_out)
    _fill(im, 5, 3, 6, 7, rt_hi)
    _fill(im, 10, 3, 11, 7, rt_mid)
    # Corbeled cream-limestone chimney crown (x=3..13, y=7..11)
    _fill(im, 3, 7, 13, 11, br_out)
    _fill(im, 4, 8, 12, 9, cr_hi)
    _fill(im, 4, 9, 12, 10, st_mid)
    # Tall brick chimney shaft with stone corner quoins (x=4..12, y=11..27)
    _fill(im, 4, 11, 12, 27, br_out)
    for y in range(11, 27):
        for x in range(5, 11):
            if y % 3 == 2:
                _set(im, x, y, br_lo)
            elif x == 5:
                _set(im, x, y, cr_hi if (y // 3) % 2 == 0 else br_hi)
            else:
                _set(im, x, y, br_mid)
    # Grounded stepped limestone roof flashing collar flush to y=31
    _fill(im, 2, 27, 14, 32, br_out)
    _fill(im, 3, 28, 13, 29, cr_hi)
    _fill(im, 3, 29, 13, 31, st_mid)
    return im


def _make_nm_prop_skylight_2x1() -> Image.Image:
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_mid = rc("stone", 0), rc("stone", 4)
    cr_hi = rc("cream", 6)
    yl_mid, yl_hi = rc("yellow", 4), rc("yellow", 5)
    gl_mid, gl_hi = rc("glass", 4), rc("glass", 6)

    # Grounded conservatory leaded-glass & gilded-ridge rooftop skylight (32x16)
    _fill(im, 2, 3, 30, 16, st_out)
    _fill(im, 3, 4, 29, 6, yl_hi)
    _fill(im, 3, 6, 29, 13, gl_mid)
    for mx in range(7, 27, 4):
        _fill(im, mx, 6, mx + 1, 13, yl_mid)
        _set(im, mx - 2, 8, gl_hi)
    _fill(im, 3, 13, 29, 14, cr_hi)
    _fill(im, 3, 14, 29, 15, st_mid)
    return im


def _make_nm_prop_weathervane_1x1() -> Image.Image:
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    st_out, st_mid = rc("stone", 0), rc("stone", 4)
    rt_mid, rt_hi = rc("rooftile", 4), rc("rooftile", 5)
    yl_mid, yl_hi = rc("yellow", 4), rc("yellow", 5)

    # Gilded sun/banner weathervane on grounded terracotta turret pinnacle
    _fill(im, 7, 1, 9, 11, st_out)
    _fill(im, 4, 3, 13, 7, st_out)
    _fill(im, 5, 4, 12, 6, yl_hi)
    _set(im, 8, 2, yl_hi)
    _set(im, 11, 5, yl_mid)
    # Grounded terracotta & cream-stone turret cap flush to y=15
    _fill(im, 3, 10, 13, 16, st_out)
    _fill(im, 4, 11, 12, 13, rt_hi)
    _fill(im, 4, 13, 12, 14, rc("cream", 6))
    _fill(im, 4, 14, 12, 15, st_mid)
    _ = rt_mid
    return im


def _build_noble_manor() -> dict[str, tuple[Image.Image, str, str, str]]:
    out: dict[str, tuple[Image.Image, str, str, str]] = {}
    out.update(_build_nm_roofs())
    out.update(_build_nm_walls())
    out["bd_nm_win_flowerbox"] = (_make_nm_win_flowerbox(), "window", "win", "Mullioned cream-stone casement window with blooming flower box")
    out["bd_nm_win_bow_2x1"] = (_make_nm_win_bow_2x1(), "window", "win", "Grand projecting mullioned bow window with flower ledge 2x1")
    out["bd_nm_win_balcony"] = (_make_nm_win_balcony(), "window", "win", "Arched lit French window with gilded Juliette balcony")
    out["bd_nm_win_mullion_lit"] = (_make_nm_win_mullion_lit(), "window", "win", "Warm gold-lit leaded manor window with burgundy drapes")
    out["bd_nm_door_manor_2x2"] = (_make_nm_door_manor_2x2(), "door_cavity", "door", "Grand arched limestone & burgundy double manor portal 2x2")
    out["bd_nm_door_townhouse_1x2"] = (_make_nm_door_townhouse_1x2(), "door_cavity", "door", "Refined noble townhouse arched single doorway 1x2")
    out["bd_nm_door_garden_2x1"] = (_make_nm_door_garden_2x1(), "door_cavity", "door", "Arched cream-stone French conservatory double doors 2x1")
    out["bd_nm_awning_burgundy_2x1"] = (_make_nm_awning_burgundy_2x1(), "prop_addon", "awning", "Royal burgundy & cream striped velvet awning with gold fringe 2x1")
    out["bd_nm_awning_balustrade_2x1"] = (_make_nm_awning_balustrade_2x1(), "prop_addon", "awning", "Carved limestone cornice overhang with gilded balustrade 2x1")
    out["bd_nm_sign_crest_1x1"] = (_make_nm_sign_crest_1x1(), "prop_addon", "sign", "Gilded noble coat-of-arms heraldic shield crest 1x1")
    out["bd_nm_sign_banner_1x2"] = (_make_nm_sign_banner_1x2(), "prop_addon", "sign", "Royal burgundy & gold silk house banner 1x2")
    out["bd_nm_sign_plaque_2x1"] = (_make_nm_sign_plaque_2x1(), "prop_addon", "sign", "Gilded royal burgundy horizontal manor/guild plaque 2x1")
    out["bd_nm_prop_dormer_1x1"] = (_make_nm_prop_dormer_1x1(), "prop_addon", "prop", "Grounded terracotta gabled manor dormer with gilded finial 1x1")
    out["bd_nm_prop_chimney_1x2"] = (_make_nm_prop_chimney_1x2(), "prop_addon", "prop", "Grounded twin-pot brick & limestone manor chimney stack 1x2")
    out["bd_nm_prop_skylight_2x1"] = (_make_nm_prop_skylight_2x1(), "prop_addon", "prop", "Grounded leaded-glass & gilded conservatory ridge skylight 2x1")
    out["bd_nm_prop_weathervane_1x1"] = (_make_nm_prop_weathervane_1x1(), "prop_addon", "prop", "Grounded terracotta turret pinnacle with gilded weathervane 1x1")
    return out


# ===========================================================================
# DISTRICT 4: MOUNTAIN FORGE (`bd_mf_*` — 40 parts)
# ===========================================================================


def _build_mf_roofs() -> dict[str, tuple[Image.Image, str, str, str]]:
    out: dict[str, tuple[Image.Image, str, str, str]] = {}
    tiles = make_sloped_roof_set("kuro", "steel", pattern="mansard")
    kr_out, kr_dk, kr_mid, kr_hi = rc("kuro", 0), rc("kuro", 2), rc("kuro", 4), rc("kuro", 6)
    st_lo, st_mid, st_hi = rc("steel", 2), rc("steel", 4), rc("steel", 6)
    ib_mid, ib_hi = rc("ibushi", 4), rc("ibushi", 6)

    # Heavy dark mountain slate plates clamped with riveted hammered-iron ribs
    for key, im in tiles.items():
        x0 = 3 if key.endswith("_l") else 0
        x1 = 13 if key.endswith("_r") else 16
        y0 = 8 if key.startswith("ridge") else 0
        y1 = 12 if key.startswith("eave") else 16
        for y in range(y0, y1):
            for x in range(x0, x1):
                if x % 6 == 0:
                    _set(im, x, y, kr_dk)
                elif x % 6 == 1:
                    _set(im, x, y, st_hi if y % 4 == 1 else st_mid)
                elif y % 4 == 3:
                    _set(im, x, y, kr_dk)
                elif y % 4 == 0 and (x + y) % 5 == 0:
                    _set(im, x, y, ib_hi)
                else:
                    _set(im, x, y, kr_mid if (x + y) % 3 != 0 else ib_mid)

    # Hammered iron anvil-horn ridge caps & rivets on ridge_l / ridge_r / ridge_m
    rl = tiles["ridge_l"]
    _fill(rl, 1, 1, 5, 7, kr_out)
    _fill(rl, 2, 2, 4, 6, st_mid)
    _set(rl, 2, 2, st_hi)
    _set(rl, 3, 4, st_lo)

    rr = tiles["ridge_r"]
    _fill(rr, 11, 1, 15, 7, kr_out)
    _fill(rr, 12, 2, 14, 6, st_mid)
    _set(rr, 12, 2, st_hi)

    rm = tiles["ridge_m"]
    _fill(rm, 0, 3, 16, 5, st_hi)
    _fill(rm, 0, 5, 16, 7, st_mid)
    for rx in (2, 7, 12):
        _set(rm, rx, 4, kr_dk)
        _set(rm, rx + 1, 4, ib_hi)

    # Riveted iron snow-guard & spark-deflector eaves
    for key in ("eave_l", "eave_m", "eave_r"):
        im = tiles[key]
        xs = 3 if key == "eave_l" else 0
        xe = 13 if key == "eave_r" else 16
        _fill(im, xs, 12, xe, 13, st_hi)
        _fill(im, xs, 13, xe, 15, kr_dk)
        for rx in range(xs + 1, xe - 1, 3):
            _set(im, rx, 13, st_mid)
    _ = kr_hi

    for k, im in tiles.items():
        out[f"bd_mf_roof_ironslate_{k}"] = (
            im,
            "structural",
            "roof",
            f"Mountain Forge dark slate & riveted iron sloped roof ({k})",
        )
    return out


def _build_mf_walls() -> dict[str, tuple[Image.Image, str, str, str]]:
    out: dict[str, tuple[Image.Image, str, str, str]] = {}

    # Wall 1: Rugged mountain Cyclopean ashlar stone with iron tie-plates
    ashlar = make_wall_set("flagstone", "stone", texture="stone_ashlar", plinth_ramp="kuro")
    fg_out, fg_lo, fg_mid, fg_hi = rc("flagstone", 0), rc("flagstone", 1), rc("flagstone", 3), rc("flagstone", 5)
    st_mid, st_hi = rc("stone", 4), rc("stone", 5)
    ir_lo, ir_mid, ir_hi = rc("steel", 2), rc("steel", 4), rc("steel", 6)
    for k, im in ashlar.items():
        is_gf = k.startswith("gf_")
        x0 = 2 if k.endswith("_l") else 0
        x1 = 14 if k.endswith("_r") else 16
        y_max = 11 if is_gf else 15
        for y in range(2, y_max):
            row = y // 5
            off = (row % 2) * 5
            for x in range(x0, x1):
                if y % 5 == 4 or (x + off) % 9 == 8:
                    _set(im, x, y, fg_lo)
                elif y % 5 == 0:
                    _set(im, x, y, fg_hi if (x + row) % 3 != 0 else st_hi)
                else:
                    _set(im, x, y, fg_mid if (x + y) % 5 != 0 else st_mid)
        # Riveted iron tie-bar cornice along top
        _fill(im, x0, 0, x1, 1, ir_hi)
        _fill(im, x0, 1, x1, 2, ir_lo)
        if k == "mB":
            # Forged iron star/cross wall anchor plate
            _fill(im, 6, 6, 10, 10, fg_out)
            _fill(im, 7, 7, 9, 9, ir_mid)
            _set(im, 7, 7, ir_hi)
        if is_gf:
            _fill(im, x0, 11, x1, 12, ir_mid)
            _fill(im, x0, 12, x1, 14, rc("kuro", 3))
            _fill(im, x0, 14, x1, 15, fg_lo)
            _fill(im, 0, 15, 16, 16, fg_out)
    for k, im in ashlar.items():
        out[f"bd_mf_wall_ashlar_{k}"] = (
            im,
            "structural",
            "wall",
            f"Mountain Forge rugged Cyclopean ashlar stone wall ({k})",
        )

    # Wall 2: Soot-stained kiln brick banded with riveted iron girders
    soot = make_wall_set("brick", "steel", texture="brick", plinth_ramp="flagstone")
    br_lo, br_mid, br_hi = rc("brick", 1), rc("brick", 3), rc("brick", 5)
    kr_lo, kr_mid = rc("kuro", 2), rc("kuro", 3)
    for k, im in soot.items():
        is_gf = k.startswith("gf_")
        x0 = 2 if k.endswith("_l") else 0
        x1 = 14 if k.endswith("_r") else 16
        y_max = 11 if is_gf else 15
        for y in range(2, y_max):
            row = y // 4
            off = (row % 2) * 4
            for x in range(x0, x1):
                if y % 4 == 3 or (x + off) % 8 == 7:
                    _set(im, x, y, kr_lo)
                elif (x * 3 + y * 5) % 11 == 0:
                    _set(im, x, y, kr_mid)  # forge soot scorch brick
                elif y % 4 == 0:
                    _set(im, x, y, br_hi)
                else:
                    _set(im, x, y, br_mid if (x + row) % 4 != 0 else br_lo)
        # Riveted horizontal iron strap girder at mid-wall (y=7..9)
        if not is_gf:
            _fill(im, x0, 7, x1, 9, ir_lo)
            for rx in range(x0 + 1, x1, 4):
                _set(im, rx, 7, ir_hi)
        else:
            _fill(im, x0, 11, x1, 12, fg_hi)
            _fill(im, x0, 12, x1, 15, kr_mid)
            _fill(im, 0, 15, 16, 16, fg_out)
    for k, im in soot.items():
        out[f"bd_mf_wall_sootbrick_{k}"] = (
            im,
            "structural",
            "wall",
            f"Mountain Forge soot-stained kiln brick & iron-band wall ({k})",
        )
    return out


def _make_mf_win_forge_glow() -> Image.Image:
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    kr_out, kr_lo, kr_mid = rc("kuro", 0), rc("kuro", 2), rc("kuro", 4)
    st_mid, st_hi = rc("steel", 4), rc("steel", 6)
    rd_mid, or_mid, or_hi, yl_hi = rc("red", 3), rc("orange", 3), rc("orange", 5), rc("yellow", 5)

    # Heavy iron-shuttered smithy window radiating molten furnace glow
    _fill(im, 1, 2, 15, 14, kr_out)
    _fill(im, 3, 1, 13, 2, kr_out)
    _fill(im, 4, 2, 12, 3, st_hi)
    # Open riveted iron shutters on left & right (x=2..4, x=12..14)
    _fill(im, 2, 3, 4, 13, kr_mid)
    _fill(im, 12, 3, 14, 13, kr_lo)
    _set(im, 2, 4, st_hi)
    _set(im, 2, 11, st_hi)
    _set(im, 13, 4, st_mid)
    _set(im, 13, 11, st_mid)
    # Molten forge fire glow behind heavy iron grate bars (x=5..11, y=3..12)
    _fill(im, 5, 3, 11, 6, rd_mid)
    _fill(im, 5, 6, 11, 10, or_mid)
    _fill(im, 5, 9, 11, 12, or_hi)
    _fill(im, 6, 10, 10, 12, yl_hi)
    # Vertical iron bars
    _fill(im, 6, 3, 7, 12, kr_out)
    _fill(im, 9, 3, 10, 12, kr_out)
    _fill(im, 5, 7, 11, 8, st_mid)
    # Heavy stone/iron sill
    _fill(im, 2, 12, 14, 13, st_hi)
    _fill(im, 2, 13, 14, 14, kr_lo)
    return im


def _make_mf_win_iron_grille() -> Image.Image:
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    fg_out, fg_mid, fg_hi = rc("flagstone", 0), rc("flagstone", 3), rc("flagstone", 5)
    kr_out = rc("kuro", 0)
    st_mid, st_hi = rc("steel", 4), rc("steel", 6)

    # Recessed stone embrasure window crossed by forged iron grille over dim ember warmth
    _fill(im, 2, 2, 14, 14, fg_out)
    _fill(im, 3, 2, 13, 3, fg_hi)
    _fill(im, 3, 3, 13, 12, rc("kuro", 1))
    _fill(im, 4, 8, 12, 12, rc("orange", 2))
    _set(im, 7, 10, rc("orange", 4))
    for bx in (5, 8, 11):
        _fill(im, bx, 3, bx + 1, 12, st_mid)
        _set(im, bx, 4, st_hi)
    for by in (6, 9):
        _fill(im, 3, by, 13, by + 1, kr_out)
    _fill(im, 2, 12, 14, 13, fg_hi)
    _fill(im, 2, 13, 14, 14, fg_mid)
    return im


def _make_mf_win_furnace_2x1() -> Image.Image:
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    kr_out, kr_lo = rc("kuro", 0), rc("kuro", 2)
    fg_mid, fg_hi = rc("flagstone", 3), rc("flagstone", 5)
    st_mid, st_hi = rc("steel", 4), rc("steel", 6)

    # Wide 2x1 foundry blast-hearth archway window showing glowing coals behind iron grating
    _fill(im, 4, 1, 28, 3, kr_out)
    _fill(im, 2, 3, 30, 15, kr_out)
    _fill(im, 5, 2, 27, 4, fg_hi)
    _fill(im, 3, 4, 29, 13, fg_mid)
    # Glowing hearth chamber (x=5..27, y=4..12)
    _fill(im, 5, 4, 27, 7, rc("red", 2))
    _fill(im, 5, 7, 27, 10, rc("orange", 3))
    _fill(im, 5, 10, 27, 12, rc("orange", 5))
    for cx in range(7, 26, 4):
        _set(im, cx, 11, rc("yellow", 5))
    # Heavy riveted iron grating bars
    for gx in range(7, 27, 3):
        _fill(im, gx, 4, gx + 1, 12, kr_out)
    _fill(im, 5, 8, 27, 9, st_mid)
    _fill(im, 15, 3, 17, 13, st_hi)
    # Stone sill
    _fill(im, 2, 12, 30, 13, fg_hi)
    _fill(im, 2, 13, 30, 14, kr_lo)
    return im


def _make_mf_win_slit() -> Image.Image:
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    fg_out, fg_mid, fg_hi = rc("flagstone", 0), rc("flagstone", 3), rc("flagstone", 5)
    st_hi = rc("steel", 6)

    # Thick-walled armory ventilation slit with beveled ashlar splay & warm forge gleam
    _fill(im, 4, 2, 12, 14, fg_out)
    _fill(im, 5, 3, 11, 13, fg_mid)
    _fill(im, 5, 3, 7, 13, fg_hi)
    _fill(im, 7, 4, 9, 12, fg_out)
    _fill(im, 7, 5, 8, 11, rc("orange", 4))
    _set(im, 7, 8, rc("orange", 5))
    _fill(im, 5, 7, 11, 8, st_hi)
    return im


def _make_mf_door_smithy_2x2() -> Image.Image:
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    kr_out, kr_lo, kr_mid = rc("kuro", 0), rc("kuro", 2), rc("kuro", 4)
    fg_lo, fg_mid, fg_hi = rc("flagstone", 1), rc("flagstone", 3), rc("flagstone", 5)
    st_lo, st_mid, st_hi = rc("steel", 2), rc("steel", 4), rc("steel", 6)
    dw_lo, wd_mid, wd_hi = rc("darkwood", 2), rc("wood", 3), rc("wood", 5)

    # Massive Cyclopean stone arch & iron-girder smithy double doorway (32x32)
    _fill(im, 5, 0, 27, 3, kr_out)
    _fill(im, 2, 3, 30, 32, kr_out)
    _fill(im, 6, 1, 26, 4, fg_hi)
    _fill(im, 3, 4, 29, 30, fg_mid)
    _fill(im, 3, 4, 6, 30, fg_hi)
    _fill(im, 26, 4, 29, 30, fg_lo)
    # Stone keystone with stamped iron anvil mark
    _fill(im, 14, 0, 18, 5, kr_out)
    _fill(im, 15, 1, 17, 4, st_hi)

    # Glowing orange forge-vent transom grille (x=6..26, y=5..10)
    _fill(im, 6, 5, 26, 11, kr_out)
    _fill(im, 7, 6, 25, 10, rc("orange", 4))
    _fill(im, 9, 8, 23, 10, rc("orange", 5))
    for gx in range(8, 25, 3):
        _fill(im, gx, 6, gx + 1, 10, kr_out)
    _fill(im, 6, 10, 26, 12, st_hi)
    _fill(im, 6, 11, 26, 12, kr_out)

    # Heavy iron-banded scorched-oak double smithy doors (x=7..25, y=12..29)
    _fill(im, 7, 12, 25, 30, wd_mid)
    for px in range(8, 25, 3):
        _fill(im, px, 12, px + 1, 30, dw_lo)
    _fill(im, 15, 12, 17, 30, kr_out)
    # Three heavy riveted horizontal iron bands across both leaves
    for by in (14, 20, 26):
        _fill(im, 7, by, 15, by + 2, st_mid)
        _fill(im, 17, by, 25, by + 2, st_lo)
        for rx in (8, 12, 19, 23):
            _set(im, rx, by, st_hi)
    # Heavy iron pull-rings
    _fill(im, 12, 19, 14, 22, st_hi)
    _fill(im, 18, 19, 20, 22, st_hi)

    # Heavy iron-shod stone threshold flush at y=30..31
    _fill(im, 1, 30, 31, 32, kr_out)
    _fill(im, 2, 30, 30, 31, fg_hi)
    _ = (kr_lo, kr_mid, wd_hi)
    return im


def _make_mf_door_armory_1x2() -> Image.Image:
    im = Image.new("RGBA", (16, 32), TRANSPARENT)
    kr_out, kr_lo, kr_mid = rc("kuro", 0), rc("kuro", 2), rc("kuro", 4)
    fg_mid, fg_hi = rc("flagstone", 3), rc("flagstone", 5)
    st_lo, st_mid, st_hi = rc("steel", 2), rc("steel", 4), rc("steel", 6)

    # Riveted iron-plate armory vault single doorway (16x32)
    _fill(im, 3, 1, 13, 3, kr_out)
    _fill(im, 2, 3, 14, 32, kr_out)
    _fill(im, 3, 3, 13, 30, fg_mid)
    _fill(im, 3, 3, 4, 30, fg_hi)
    # Solid riveted steel door leaf (x=5..11, y=5..29)
    _fill(im, 4, 4, 12, 30, kr_out)
    _fill(im, 5, 5, 11, 30, kr_mid)
    _fill(im, 5, 5, 6, 30, st_mid)
    # Barred peep-grille glowing with inner forge light
    _fill(im, 6, 8, 10, 12, kr_out)
    _fill(im, 7, 9, 9, 11, rc("orange", 4))
    # Rivet rows & cross-bar latch
    _fill(im, 5, 16, 11, 18, st_mid)
    _fill(im, 5, 24, 11, 26, st_lo)
    for ry in (6, 14, 21, 28):
        _set(im, 6, ry, st_hi)
        _set(im, 10, ry, st_mid)
    # Stone threshold flush at y=30..31
    _fill(im, 1, 30, 15, 32, kr_out)
    _fill(im, 2, 30, 14, 31, fg_hi)
    _ = kr_lo
    return im


def _make_mf_door_foundry_2x1() -> Image.Image:
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    kr_out, kr_mid = rc("kuro", 0), rc("kuro", 3)
    fg_hi = rc("flagstone", 5)
    st_mid, st_hi = rc("steel", 4), rc("steel", 6)
    dw_mid = rc("wood", 3)

    # Compact 1-row iron-strapped double foundry/coal-cellar doors
    _fill(im, 1, 0, 31, 3, kr_out)
    _fill(im, 2, 1, 30, 2, fg_hi)
    _fill(im, 2, 3, 30, 16, kr_out)
    _fill(im, 4, 3, 28, 14, dw_mid)
    _fill(im, 15, 3, 17, 14, kr_out)
    for by in (5, 11):
        _fill(im, 4, by, 15, by + 2, st_mid)
        _fill(im, 17, by, 28, by + 2, kr_mid)
        _set(im, 6, by, st_hi)
        _set(im, 25, by, st_hi)
    _set(im, 13, 8, rc("orange", 4))
    _set(im, 18, 8, rc("orange", 4))
    _fill(im, 1, 14, 31, 16, kr_out)
    _fill(im, 2, 14, 30, 15, fg_hi)
    return im


def _make_mf_awning_iron_2x1() -> Image.Image:
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    kr_out, kr_lo, kr_mid = rc("kuro", 0), rc("kuro", 2), rc("kuro", 4)
    st_mid, st_hi = rc("steel", 4), rc("steel", 6)

    # Riveted hammered-iron cantilevered smithy spark-hood canopy (1 component!)
    _fill(im, 1, 3, 31, 13, kr_out)
    _fill(im, 2, 4, 30, 6, st_hi)
    for x in range(2, 30):
        col = st_mid if x % 4 == 0 else (kr_mid if x % 4 in (1, 2) else kr_lo)
        _fill(im, x, 6, x + 1, 11, col)
    _fill(im, 2, 10, 30, 12, st_mid)
    for rx in range(3, 29, 4):
        _set(im, rx, 10, st_hi)
    # Forged iron end gusset brackets
    _fill(im, 2, 12, 6, 15, kr_out)
    _fill(im, 3, 12, 5, 14, st_mid)
    _fill(im, 26, 12, 30, 15, kr_out)
    _fill(im, 27, 12, 29, 14, kr_lo)
    return im


def _make_mf_awning_slate_2x1() -> Image.Image:
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    kr_out, kr_lo = rc("kuro", 0), rc("kuro", 2)
    ib_mid, ib_hi = rc("ibushi", 4), rc("ibushi", 6)
    ch_mid, ch_hi = rc("cha", 4), rc("cha", 6)

    # Sloped mountain-slate & bronze-strapped shelter hood on stone corbels
    _fill(im, 1, 4, 31, 13, kr_out)
    _fill(im, 2, 5, 30, 6, ch_hi)
    _fill(im, 2, 6, 30, 10, ib_mid)
    for sx in range(4, 29, 5):
        _fill(im, sx, 6, sx + 1, 10, kr_lo)
        _set(im, sx + 1, 7, ib_hi)
    _fill(im, 2, 10, 30, 12, ch_mid)
    _fill(im, 3, 12, 7, 15, kr_out)
    _fill(im, 4, 12, 6, 14, rc("flagstone", 4))
    _fill(im, 25, 12, 29, 15, kr_out)
    _fill(im, 26, 12, 28, 14, rc("flagstone", 3))
    return im


def _make_mf_sign_anvil_1x1() -> Image.Image:
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    kr_out, kr_mid = rc("kuro", 0), rc("kuro", 4)
    st_mid, st_hi = rc("steel", 4), rc("steel", 6)

    # Forged iron wall bracket + hanging blacksmith anvil & hot-spark emblem sign
    _fill(im, 1, 2, 15, 4, kr_out)
    _fill(im, 2, 2, 14, 3, st_hi)
    _fill(im, 1, 2, 3, 9, kr_out)
    _fill(im, 6, 4, 8, 7, kr_out)
    _fill(im, 11, 4, 13, 7, kr_out)
    # Hanging anvil silhouette (x=3..15, y=6..14)
    _fill(im, 3, 6, 15, 14, kr_out)
    _fill(im, 4, 7, 14, 10, st_hi)     # anvil face + horn pointing left
    _fill(im, 6, 10, 12, 12, kr_mid)   # anvil waist
    _fill(im, 5, 12, 13, 13, st_mid)   # anvil base feet
    _set(im, 9, 6, rc("orange", 5))    # glowing hot iron bar on anvil face!
    _set(im, 10, 6, rc("yellow", 5))
    return im


def _make_mf_sign_hammer_1x2() -> Image.Image:
    im = Image.new("RGBA", (16, 32), TRANSPARENT)
    kr_out, kr_mid = rc("kuro", 0), rc("kuro", 3)
    st_mid, st_hi = rc("steel", 4), rc("steel", 6)
    br_lo, br_mid = rc("brick", 2), rc("brick", 4)

    # Iron-bound Guild of Smiths vertical shield banner with great warhammer emblem
    _fill(im, 1, 2, 15, 5, kr_out)
    _fill(im, 2, 3, 14, 4, st_hi)
    _fill(im, 3, 5, 13, 27, kr_out)
    _fill(im, 5, 27, 11, 29, kr_out)
    _fill(im, 4, 5, 12, 26, st_mid)
    _fill(im, 5, 6, 11, 25, br_mid)
    _fill(im, 9, 6, 11, 25, br_lo)
    _fill(im, 6, 26, 10, 28, kr_mid)
    # Steel warhammer silhouette + glowing ember rune on hammer head
    _fill(im, 5, 9, 11, 14, kr_out)
    _fill(im, 6, 10, 10, 13, st_hi)
    _set(im, 8, 11, rc("orange", 5))
    _fill(im, 7, 14, 9, 23, rc("cedar", 5))
    return im


def _make_mf_sign_guild_2x1() -> Image.Image:
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    kr_out, kr_lo, kr_mid = rc("kuro", 0), rc("kuro", 2), rc("kuro", 4)
    st_mid, st_hi = rc("steel", 4), rc("steel", 6)
    ch_hi = rc("cha", 6)
    or_hi = rc("orange", 5)

    # Heavy riveted iron & bronze foundry fascia plaque with glowing forge runes
    _fill(im, 1, 3, 31, 13, kr_out)
    _fill(im, 2, 4, 30, 12, st_mid)
    _fill(im, 2, 4, 30, 5, st_hi)
    _fill(im, 3, 5, 29, 11, kr_lo)
    _fill(im, 4, 6, 28, 10, kr_mid)
    for rx, ry in ((3, 5), (28, 5), (3, 10), (28, 10)):
        _set(im, rx, ry, ch_hi)
    # Central hammer-and-flame emblem + glowing orange stamped glyph blocks
    _fill(im, 14, 6, 18, 10, or_hi)
    _fill(im, 15, 7, 17, 9, rc("yellow", 5))
    for gx in (6, 10, 20, 24):
        _fill(im, gx, 7, gx + 3, 9, st_hi if gx in (6, 24) else or_hi)
    return im


def _make_mf_prop_chimney_1x2() -> Image.Image:
    im = Image.new("RGBA", (16, 32), TRANSPARENT)
    kr_out, kr_lo, kr_mid = rc("kuro", 0), rc("kuro", 2), rc("kuro", 4)
    fg_lo, fg_mid, fg_hi = rc("flagstone", 1), rc("flagstone", 3), rc("flagstone", 5)
    st_mid, st_hi = rc("steel", 4), rc("steel", 6)

    # Massive tapered ashlar-stone & iron-strapped forge chimney with glowing ember throat (16x32)
    _fill(im, 3, 2, 13, 8, kr_out)
    _fill(im, 4, 3, 12, 5, rc("orange", 4))   # glowing furnace flue throat!
    _fill(im, 6, 3, 10, 4, rc("yellow", 5))
    _fill(im, 4, 5, 12, 7, st_hi)             # heavy iron rim band
    # Tapered stone shaft (x=4..12, y=8..27) with iron reinforcing bands
    _fill(im, 4, 8, 12, 27, kr_out)
    for y in range(8, 27):
        for x in range(5, 11):
            if y in (13, 14, 21, 22):
                _set(im, x, y, st_hi if x == 5 else st_mid)
            elif y % 4 == 3:
                _set(im, x, y, fg_lo)
            elif x <= 6:
                _set(im, x, y, fg_hi)
            else:
                _set(im, x, y, fg_mid)
    # Grounded heavy stone & iron roof collar flush to y=31
    _fill(im, 2, 26, 14, 32, kr_out)
    _fill(im, 3, 27, 13, 28, st_hi)
    _fill(im, 3, 28, 13, 31, kr_mid)
    _ = kr_lo
    return im


def _make_mf_prop_bellows_2x1() -> Image.Image:
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    kr_out, kr_lo, kr_mid = rc("kuro", 0), rc("kuro", 2), rc("kuro", 4)
    st_mid, st_hi = rc("steel", 4), rc("steel", 6)
    ch_lo, ch_mid, ch_hi = rc("cha", 3), rc("cha", 5), rc("cha", 6)
    wd_mid, wd_hi = rc("wood", 4), rc("cedar", 5)

    # Grounded rooftop mechanical leather-and-timber forge bellows & iron blast duct (32x16)
    _fill(im, 2, 11, 30, 16, kr_out)
    _fill(im, 3, 12, 29, 15, kr_mid)
    _fill(im, 3, 12, 29, 13, st_mid)

    # Accordion leather & oak bellows body on left/center (x=4..20, y=3..12)
    _fill(im, 4, 3, 21, 12, kr_out)
    _fill(im, 5, 4, 19, 6, wd_hi)     # upper timber paddle
    _fill(im, 5, 10, 19, 11, wd_mid)  # lower timber paddle
    # Pleated leather folds between paddles
    for px in range(6, 19):
        _fill(im, px, 6, px + 1, 10, ch_hi if px % 2 == 0 else ch_lo)
    _fill(im, 5, 6, 7, 10, ch_mid)

    # Iron nozzle & blast intake manifold hood on right (x=20..28, y=4..12)
    _fill(im, 20, 5, 28, 12, kr_out)
    _fill(im, 21, 6, 27, 11, st_mid)
    _fill(im, 21, 6, 27, 7, st_hi)
    _fill(im, 24, 8, 27, 10, rc("orange", 4))
    _ = kr_lo
    return im


def _make_mf_prop_smokestack_1x1() -> Image.Image:
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    kr_out, kr_lo, kr_mid = rc("kuro", 0), rc("kuro", 2), rc("kuro", 4)
    st_mid, st_hi = rc("steel", 4), rc("steel", 6)

    # Grounded riveted iron smelting flue pipe with conical spark-arrestor hood
    _fill(im, 3, 1, 13, 5, kr_out)
    _fill(im, 4, 2, 12, 4, st_mid)
    _fill(im, 5, 2, 10, 3, st_hi)
    # Glowing ember slot directly beneath spark hood (connected by central flue struts!)
    _fill(im, 5, 5, 11, 12, kr_out)
    _fill(im, 6, 5, 10, 7, rc("orange", 5))
    _fill(im, 6, 7, 10, 12, kr_mid)
    _fill(im, 6, 7, 7, 12, st_hi)
    # Grounded bolted flange collar flush to y=15
    _fill(im, 3, 12, 13, 16, kr_out)
    _fill(im, 4, 13, 12, 15, kr_lo)
    _set(im, 5, 13, st_hi)
    _set(im, 10, 13, st_mid)
    return im


def _make_mf_prop_coalhopper_1x1() -> Image.Image:
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    kr_out, kr_lo, kr_mid = rc("kuro", 0), rc("kuro", 2), rc("kuro", 4)
    fg_mid, fg_hi = rc("flagstone", 3), rc("flagstone", 5)
    st_mid, st_hi = rc("steel", 4), rc("steel", 6)

    # Grounded iron-bound stone ore/coal hopper & damper hatch on roof
    _fill(im, 2, 3, 14, 16, kr_out)
    _fill(im, 3, 4, 13, 8, st_hi)
    _fill(im, 4, 5, 12, 7, kr_lo)    # dark coal bed inside hopper top
    _set(im, 6, 6, rc("orange", 4))  # live ember gleam
    _set(im, 9, 5, kr_mid)
    _fill(im, 3, 8, 13, 13, fg_mid)
    _fill(im, 3, 8, 5, 13, fg_hi)
    _fill(im, 3, 10, 13, 11, st_mid)
    _fill(im, 3, 13, 13, 15, kr_mid)
    return im


def _build_mountain_forge() -> dict[str, tuple[Image.Image, str, str, str]]:
    out: dict[str, tuple[Image.Image, str, str, str]] = {}
    out.update(_build_mf_roofs())
    out.update(_build_mf_walls())
    out["bd_mf_win_forge_glow"] = (_make_mf_win_forge_glow(), "window", "win", "Iron-shuttered smithy window radiating molten orange forge glow")
    out["bd_mf_win_iron_grille"] = (_make_mf_win_iron_grille(), "window", "win", "Recessed ashlar stone window with forged iron grille bars")
    out["bd_mf_win_furnace_2x1"] = (_make_mf_win_furnace_2x1(), "window", "win", "Wide 2x1 foundry blast-hearth window with glowing coals & grating")
    out["bd_mf_win_slit"] = (_make_mf_win_slit(), "window", "win", "Beveled mountain-stone armory slit with inner forge gleam")
    out["bd_mf_door_smithy_2x2"] = (_make_mf_door_smithy_2x2(), "door_cavity", "door", "Heavy iron-banded smithy double oak doors in stone arch 2x2")
    out["bd_mf_door_armory_1x2"] = (_make_mf_door_armory_1x2(), "door_cavity", "door", "Riveted iron-plate armory vault single doorway 1x2")
    out["bd_mf_door_foundry_2x1"] = (_make_mf_door_foundry_2x1(), "door_cavity", "door", "Compact iron-strapped double foundry/coal-cellar doors 2x1")
    out["bd_mf_awning_iron_2x1"] = (_make_mf_awning_iron_2x1(), "prop_addon", "awning", "Riveted hammered-iron cantilevered smithy spark-hood canopy 2x1")
    out["bd_mf_awning_slate_2x1"] = (_make_mf_awning_slate_2x1(), "prop_addon", "awning", "Mountain-slate & bronze-strapped shelter hood on stone corbels 2x1")
    out["bd_mf_sign_anvil_1x1"] = (_make_mf_sign_anvil_1x1(), "prop_addon", "sign", "Hanging forged-iron blacksmith anvil & hot-iron emblem sign 1x1")
    out["bd_mf_sign_hammer_1x2"] = (_make_mf_sign_hammer_1x2(), "prop_addon", "sign", "Iron-bound Guild of Smiths vertical warhammer shield banner 1x2")
    out["bd_mf_sign_guild_2x1"] = (_make_mf_sign_guild_2x1(), "prop_addon", "sign", "Riveted iron & bronze foundry fascia plaque with ember runes 2x1")
    out["bd_mf_prop_chimney_1x2"] = (_make_mf_prop_chimney_1x2(), "prop_addon", "prop", "Grounded ashlar-stone & iron-banded forge chimney with ember throat 1x2")
    out["bd_mf_prop_bellows_2x1"] = (_make_mf_prop_bellows_2x1(), "prop_addon", "prop", "Grounded rooftop mechanical leather-and-oak forge bellows 2x1")
    out["bd_mf_prop_smokestack_1x1"] = (_make_mf_prop_smokestack_1x1(), "prop_addon", "prop", "Grounded riveted iron smelting flue with spark-arrestor hood 1x1")
    out["bd_mf_prop_coalhopper_1x1"] = (_make_mf_prop_coalhopper_1x1(), "prop_addon", "prop", "Grounded iron-bound stone coal/ore hopper hatch 1x1")
    return out


# ===========================================================================
# 2-Layer `LayeredTileAtlas` + `CityPartLibrary` Smoke Assembly & Verification
# ===========================================================================


def _build_smoke_specs(district: str) -> list[dict[str, Any]]:
    """Return 2 distinct 2-layer smoke building recipes per district exercising all families."""
    if district == "arcane_academy":
        return [
            {
                "id": "smoke_aa_observatory_hall",
                "label": "Arcane Observatory Hall (7x6)",
                "width": 7,
                "height": 6,
                "stamps": [
                    {"macro": "wall_span", "x": 0, "y": 0, "w": 7, "left": "bd_aa_roof_indigo_ridge_l", "mids": ["bd_aa_roof_indigo_ridge_m"], "right": "bd_aa_roof_indigo_ridge_r"},
                    {"macro": "wall_span", "x": 0, "y": 1, "w": 7, "left": "bd_aa_roof_indigo_slope_l", "mids": ["bd_aa_roof_indigo_slope_mA", "bd_aa_roof_indigo_slope_mB"], "right": "bd_aa_roof_indigo_slope_r"},
                    {"macro": "wall_span", "x": 0, "y": 2, "w": 7, "left": "bd_aa_roof_indigo_eave_l", "mids": ["bd_aa_roof_indigo_eave_m"], "right": "bd_aa_roof_indigo_eave_r"},
                    {"macro": "wall_span", "x": 0, "y": 3, "w": 7, "left": "bd_aa_wall_limestone_l", "mids": ["bd_aa_wall_limestone_mA", "bd_aa_wall_limestone_mB"], "right": "bd_aa_wall_limestone_r"},
                    {"macro": "wall_span", "x": 0, "y": 4, "w": 7, "left": "bd_aa_wall_limestone_l", "mids": ["bd_aa_wall_limestone_mA", "bd_aa_wall_limestone_mB"], "right": "bd_aa_wall_limestone_r"},
                    {"macro": "wall_span", "x": 0, "y": 5, "w": 7, "left": "bd_aa_wall_limestone_gf_l", "mids": ["bd_aa_wall_limestone_gf_m"], "right": "bd_aa_wall_limestone_gf_r"},
                    {"part": "bd_aa_prop_cupola_2x2", "x": 2, "y": 0},
                    {"part": "bd_aa_prop_spire_1x2", "x": 5, "y": 0},
                    {"part": "bd_aa_win_rose", "x": 1, "y": 3},
                    {"part": "bd_aa_awning_stone_2x1", "x": 2, "y": 3},
                    {"part": "bd_aa_win_triptych_2x1", "x": 4, "y": 3},
                    {"part": "bd_aa_sign_banner_1x2", "x": 0, "y": 4},
                    {"part": "bd_aa_door_portal_2x2", "x": 2, "y": 4},
                    {"part": "bd_aa_win_stained", "x": 5, "y": 4},
                ],
                "doorEvents": [{"x": 2, "y": 4, "w": 2, "h": 2}],
            },
            {
                "id": "smoke_aa_ivy_library",
                "label": "Ivy Scriptorium Wing (6x5)",
                "width": 6,
                "height": 5,
                "stamps": [
                    {"macro": "wall_span", "x": 0, "y": 0, "w": 6, "left": "bd_aa_roof_indigo_ridge_l", "mids": ["bd_aa_roof_indigo_ridge_m"], "right": "bd_aa_roof_indigo_ridge_r"},
                    {"macro": "wall_span", "x": 0, "y": 1, "w": 6, "left": "bd_aa_roof_indigo_eave_l", "mids": ["bd_aa_roof_indigo_eave_m"], "right": "bd_aa_roof_indigo_eave_r"},
                    {"macro": "wall_span", "x": 0, "y": 2, "w": 6, "left": "bd_aa_wall_ivy_l", "mids": ["bd_aa_wall_ivy_mA", "bd_aa_wall_ivy_mB"], "right": "bd_aa_wall_ivy_r"},
                    {"macro": "wall_span", "x": 0, "y": 3, "w": 6, "left": "bd_aa_wall_ivy_l", "mids": ["bd_aa_wall_ivy_mA", "bd_aa_wall_ivy_mB"], "right": "bd_aa_wall_ivy_r"},
                    {"macro": "wall_span", "x": 0, "y": 4, "w": 6, "left": "bd_aa_wall_ivy_gf_l", "mids": ["bd_aa_wall_ivy_gf_m"], "right": "bd_aa_wall_ivy_gf_r"},
                    {"part": "bd_aa_prop_gable_1x1", "x": 1, "y": 1},
                    {"part": "bd_aa_prop_orrery_1x1", "x": 4, "y": 0},
                    {"part": "bd_aa_win_lancet", "x": 1, "y": 2},
                    {"part": "bd_aa_win_stained", "x": 4, "y": 2},
                    {"part": "bd_aa_sign_frieze_2x1", "x": 2, "y": 2},
                    {"part": "bd_aa_sign_tome_1x1", "x": 1, "y": 3},
                    {"part": "bd_aa_door_scholar_1x2", "x": 3, "y": 3},
                ],
                "doorEvents": [{"x": 3, "y": 3, "w": 1, "h": 2}],
            },
        ]
    if district == "harbor_shipyard":
        return [
            {
                "id": "smoke_hs_boatyard_hall",
                "label": "Harbor Boatyard Hall (7x6)",
                "width": 7,
                "height": 6,
                "stamps": [
                    {"macro": "wall_span", "x": 0, "y": 0, "w": 7, "left": "bd_hs_roof_seacopper_ridge_l", "mids": ["bd_hs_roof_seacopper_ridge_m"], "right": "bd_hs_roof_seacopper_ridge_r"},
                    {"macro": "wall_span", "x": 0, "y": 1, "w": 7, "left": "bd_hs_roof_seacopper_slope_l", "mids": ["bd_hs_roof_seacopper_slope_mA", "bd_hs_roof_seacopper_slope_mB"], "right": "bd_hs_roof_seacopper_slope_r"},
                    {"macro": "wall_span", "x": 0, "y": 2, "w": 7, "left": "bd_hs_roof_seacopper_eave_l", "mids": ["bd_hs_roof_seacopper_eave_m"], "right": "bd_hs_roof_seacopper_eave_r"},
                    {"macro": "wall_span", "x": 0, "y": 3, "w": 7, "left": "bd_hs_wall_tarred_l", "mids": ["bd_hs_wall_tarred_mA", "bd_hs_wall_tarred_mB"], "right": "bd_hs_wall_tarred_r"},
                    {"macro": "wall_span", "x": 0, "y": 4, "w": 7, "left": "bd_hs_wall_tarred_l", "mids": ["bd_hs_wall_tarred_mA", "bd_hs_wall_tarred_mB"], "right": "bd_hs_wall_tarred_r"},
                    {"macro": "wall_span", "x": 0, "y": 5, "w": 7, "left": "bd_hs_wall_tarred_gf_l", "mids": ["bd_hs_wall_tarred_gf_m"], "right": "bd_hs_wall_tarred_gf_r"},
                    {"part": "bd_hs_prop_crowsnest_1x2", "x": 1, "y": 0},
                    {"part": "bd_hs_prop_pulley_2x1", "x": 3, "y": 1},
                    {"part": "bd_hs_win_porthole", "x": 1, "y": 3},
                    {"part": "bd_hs_win_shutter", "x": 5, "y": 3},
                    {"part": "bd_hs_sign_board_2x1", "x": 2, "y": 3},
                    {"part": "bd_hs_sign_anchor_1x1", "x": 1, "y": 4},
                    {"part": "bd_hs_door_boatyard_2x2", "x": 2, "y": 4},
                    {"part": "bd_hs_win_tavern_lit", "x": 5, "y": 4},
                ],
                "doorEvents": [{"x": 2, "y": 4, "w": 2, "h": 2}],
            },
            {
                "id": "smoke_hs_quayside_tavern",
                "label": "Quayside Cedar Tavern (6x5)",
                "width": 6,
                "height": 5,
                "stamps": [
                    {"macro": "wall_span", "x": 0, "y": 0, "w": 6, "left": "bd_hs_roof_seacopper_ridge_l", "mids": ["bd_hs_roof_seacopper_ridge_m"], "right": "bd_hs_roof_seacopper_ridge_r"},
                    {"macro": "wall_span", "x": 0, "y": 1, "w": 6, "left": "bd_hs_roof_seacopper_eave_l", "mids": ["bd_hs_roof_seacopper_eave_m"], "right": "bd_hs_roof_seacopper_eave_r"},
                    {"macro": "wall_span", "x": 0, "y": 2, "w": 6, "left": "bd_hs_wall_cedar_l", "mids": ["bd_hs_wall_cedar_mA", "bd_hs_wall_cedar_mB"], "right": "bd_hs_wall_cedar_r"},
                    {"macro": "wall_span", "x": 0, "y": 3, "w": 6, "left": "bd_hs_wall_cedar_l", "mids": ["bd_hs_wall_cedar_mA", "bd_hs_wall_cedar_mB"], "right": "bd_hs_wall_cedar_r"},
                    {"macro": "wall_span", "x": 0, "y": 4, "w": 6, "left": "bd_hs_wall_cedar_gf_l", "mids": ["bd_hs_wall_cedar_gf_m"], "right": "bd_hs_wall_cedar_gf_r"},
                    {"part": "bd_hs_prop_bell_1x1", "x": 1, "y": 0},
                    {"part": "bd_hs_prop_vent_1x1", "x": 4, "y": 0},
                    {"part": "bd_hs_win_tavern_lit", "x": 1, "y": 2},
                    {"part": "bd_hs_win_tavern_lit", "x": 4, "y": 2},
                    {"part": "bd_hs_awning_canvas_2x1", "x": 1, "y": 3},
                    {"part": "bd_hs_win_chandler_2x1", "x": 1, "y": 4},
                    {"part": "bd_hs_sign_fish_1x1", "x": 3, "y": 3},
                    {"part": "bd_hs_door_tavern_1x2", "x": 4, "y": 3},
                ],
                "doorEvents": [{"x": 4, "y": 3, "w": 1, "h": 2}],
            },
        ]
    if district == "noble_manor":
        return [
            {
                "id": "smoke_nm_grand_manor",
                "label": "Grand Cream Manor (7x6)",
                "width": 7,
                "height": 6,
                "stamps": [
                    {"macro": "wall_span", "x": 0, "y": 0, "w": 7, "left": "bd_nm_roof_terracotta_ridge_l", "mids": ["bd_nm_roof_terracotta_ridge_m"], "right": "bd_nm_roof_terracotta_ridge_r"},
                    {"macro": "wall_span", "x": 0, "y": 1, "w": 7, "left": "bd_nm_roof_terracotta_slope_l", "mids": ["bd_nm_roof_terracotta_slope_mA", "bd_nm_roof_terracotta_slope_mB"], "right": "bd_nm_roof_terracotta_slope_r"},
                    {"macro": "wall_span", "x": 0, "y": 2, "w": 7, "left": "bd_nm_roof_terracotta_eave_l", "mids": ["bd_nm_roof_terracotta_eave_m"], "right": "bd_nm_roof_terracotta_eave_r"},
                    {"macro": "wall_span", "x": 0, "y": 3, "w": 7, "left": "bd_nm_wall_plaster_l", "mids": ["bd_nm_wall_plaster_mA", "bd_nm_wall_plaster_mB"], "right": "bd_nm_wall_plaster_r"},
                    {"macro": "wall_span", "x": 0, "y": 4, "w": 7, "left": "bd_nm_wall_plaster_l", "mids": ["bd_nm_wall_plaster_mA", "bd_nm_wall_plaster_mB"], "right": "bd_nm_wall_plaster_r"},
                    {"macro": "wall_span", "x": 0, "y": 5, "w": 7, "left": "bd_nm_wall_plaster_gf_l", "mids": ["bd_nm_wall_plaster_gf_m"], "right": "bd_nm_wall_plaster_gf_r"},
                    {"part": "bd_nm_prop_chimney_1x2", "x": 1, "y": 0},
                    {"part": "bd_nm_prop_skylight_2x1", "x": 3, "y": 0},
                    {"part": "bd_nm_prop_dormer_1x1", "x": 5, "y": 2},
                    {"part": "bd_nm_win_balcony", "x": 1, "y": 3},
                    {"part": "bd_nm_sign_crest_1x1", "x": 3, "y": 3},
                    {"part": "bd_nm_win_balcony", "x": 5, "y": 3},
                    {"part": "bd_nm_sign_banner_1x2", "x": 0, "y": 4},
                    {"part": "bd_nm_door_manor_2x2", "x": 2, "y": 4},
                    {"part": "bd_nm_win_bow_2x1", "x": 4, "y": 4},
                ],
                "doorEvents": [{"x": 2, "y": 4, "w": 2, "h": 2}],
            },
            {
                "id": "smoke_nm_halftimber_boutique",
                "label": "Half-Timber Townhouse (6x5)",
                "width": 6,
                "height": 5,
                "stamps": [
                    {"macro": "wall_span", "x": 0, "y": 0, "w": 6, "left": "bd_nm_roof_terracotta_ridge_l", "mids": ["bd_nm_roof_terracotta_ridge_m"], "right": "bd_nm_roof_terracotta_ridge_r"},
                    {"macro": "wall_span", "x": 0, "y": 1, "w": 6, "left": "bd_nm_roof_terracotta_eave_l", "mids": ["bd_nm_roof_terracotta_eave_m"], "right": "bd_nm_roof_terracotta_eave_r"},
                    {"macro": "wall_span", "x": 0, "y": 2, "w": 6, "left": "bd_nm_wall_halftimber_l", "mids": ["bd_nm_wall_halftimber_mA", "bd_nm_wall_halftimber_mB"], "right": "bd_nm_wall_halftimber_r"},
                    {"macro": "wall_span", "x": 0, "y": 3, "w": 6, "left": "bd_nm_wall_halftimber_l", "mids": ["bd_nm_wall_halftimber_mA", "bd_nm_wall_halftimber_mB"], "right": "bd_nm_wall_halftimber_r"},
                    {"macro": "wall_span", "x": 0, "y": 4, "w": 6, "left": "bd_nm_wall_halftimber_gf_l", "mids": ["bd_nm_wall_halftimber_gf_m"], "right": "bd_nm_wall_halftimber_gf_r"},
                    {"part": "bd_nm_prop_weathervane_1x1", "x": 1, "y": 0},
                    {"part": "bd_nm_prop_dormer_1x1", "x": 4, "y": 1},
                    {"part": "bd_nm_win_flowerbox", "x": 1, "y": 2},
                    {"part": "bd_nm_sign_plaque_2x1", "x": 2, "y": 2},
                    {"part": "bd_nm_win_mullion_lit", "x": 4, "y": 2},
                    {"part": "bd_nm_awning_burgundy_2x1", "x": 1, "y": 3},
                    {"part": "bd_nm_door_garden_2x1", "x": 1, "y": 4},
                    {"part": "bd_nm_door_townhouse_1x2", "x": 4, "y": 3},
                ],
                "doorEvents": [{"x": 1, "y": 4, "w": 2, "h": 1}, {"x": 4, "y": 3, "w": 1, "h": 2}],
            },
        ]
    # mountain_forge
    return [
        {
            "id": "smoke_mf_great_smithy",
            "label": "Mountain Great Smithy (7x6)",
            "width": 7,
            "height": 6,
            "stamps": [
                {"macro": "wall_span", "x": 0, "y": 0, "w": 7, "left": "bd_mf_roof_ironslate_ridge_l", "mids": ["bd_mf_roof_ironslate_ridge_m"], "right": "bd_mf_roof_ironslate_ridge_r"},
                {"macro": "wall_span", "x": 0, "y": 1, "w": 7, "left": "bd_mf_roof_ironslate_slope_l", "mids": ["bd_mf_roof_ironslate_slope_mA", "bd_mf_roof_ironslate_slope_mB"], "right": "bd_mf_roof_ironslate_slope_r"},
                {"macro": "wall_span", "x": 0, "y": 2, "w": 7, "left": "bd_mf_roof_ironslate_eave_l", "mids": ["bd_mf_roof_ironslate_eave_m"], "right": "bd_mf_roof_ironslate_eave_r"},
                {"macro": "wall_span", "x": 0, "y": 3, "w": 7, "left": "bd_mf_wall_ashlar_l", "mids": ["bd_mf_wall_ashlar_mA", "bd_mf_wall_ashlar_mB"], "right": "bd_mf_wall_ashlar_r"},
                {"macro": "wall_span", "x": 0, "y": 4, "w": 7, "left": "bd_mf_wall_ashlar_l", "mids": ["bd_mf_wall_ashlar_mA", "bd_mf_wall_ashlar_mB"], "right": "bd_mf_wall_ashlar_r"},
                {"macro": "wall_span", "x": 0, "y": 5, "w": 7, "left": "bd_mf_wall_ashlar_gf_l", "mids": ["bd_mf_wall_ashlar_gf_m"], "right": "bd_mf_wall_ashlar_gf_r"},
                {"part": "bd_mf_prop_chimney_1x2", "x": 1, "y": 0},
                {"part": "bd_mf_prop_bellows_2x1", "x": 3, "y": 1},
                {"part": "bd_mf_prop_smokestack_1x1", "x": 5, "y": 0},
                {"part": "bd_mf_win_iron_grille", "x": 1, "y": 3},
                {"part": "bd_mf_sign_guild_2x1", "x": 2, "y": 3},
                {"part": "bd_mf_win_slit", "x": 5, "y": 3},
                {"part": "bd_mf_sign_hammer_1x2", "x": 0, "y": 4},
                {"part": "bd_mf_door_smithy_2x2", "x": 2, "y": 4},
                {"part": "bd_mf_win_furnace_2x1", "x": 4, "y": 4},
            ],
            "doorEvents": [{"x": 2, "y": 4, "w": 2, "h": 2}],
        },
        {
            "id": "smoke_mf_kiln_armory",
            "label": "Soot-Brick Kiln Armory (6x5)",
            "width": 6,
            "height": 5,
            "stamps": [
                {"macro": "wall_span", "x": 0, "y": 0, "w": 6, "left": "bd_mf_roof_ironslate_ridge_l", "mids": ["bd_mf_roof_ironslate_ridge_m"], "right": "bd_mf_roof_ironslate_ridge_r"},
                {"macro": "wall_span", "x": 0, "y": 1, "w": 6, "left": "bd_mf_roof_ironslate_eave_l", "mids": ["bd_mf_roof_ironslate_eave_m"], "right": "bd_mf_roof_ironslate_eave_r"},
                {"macro": "wall_span", "x": 0, "y": 2, "w": 6, "left": "bd_mf_wall_sootbrick_l", "mids": ["bd_mf_wall_sootbrick_mA", "bd_mf_wall_sootbrick_mB"], "right": "bd_mf_wall_sootbrick_r"},
                {"macro": "wall_span", "x": 0, "y": 3, "w": 6, "left": "bd_mf_wall_sootbrick_l", "mids": ["bd_mf_wall_sootbrick_mA", "bd_mf_wall_sootbrick_mB"], "right": "bd_mf_wall_sootbrick_r"},
                {"macro": "wall_span", "x": 0, "y": 4, "w": 6, "left": "bd_mf_wall_sootbrick_gf_l", "mids": ["bd_mf_wall_sootbrick_gf_m"], "right": "bd_mf_wall_sootbrick_gf_r"},
                {"part": "bd_mf_prop_coalhopper_1x1", "x": 1, "y": 0},
                {"part": "bd_mf_prop_smokestack_1x1", "x": 4, "y": 0},
                {"part": "bd_mf_win_forge_glow", "x": 1, "y": 2},
                {"part": "bd_mf_win_forge_glow", "x": 4, "y": 2},
                {"part": "bd_mf_awning_iron_2x1", "x": 1, "y": 3},
                {"part": "bd_mf_door_foundry_2x1", "x": 1, "y": 4},
                {"part": "bd_mf_sign_anvil_1x1", "x": 3, "y": 3},
                {"part": "bd_mf_door_armory_1x2", "x": 4, "y": 3},
            ],
            "doorEvents": [{"x": 1, "y": 4, "w": 2, "h": 1}, {"x": 4, "y": 3, "w": 1, "h": 2}],
        },
    ]


def _verify_composable_2layer(district: str) -> list[tuple[str, str, Image.Image, int]]:
    """Compile 2 smoke buildings per district via `CityPartLibrary('beodeul_city')` + `LayeredTileAtlas`."""
    lib = CityPartLibrary("beodeul_city", districts=[district])
    atlas = LayeredTileAtlas()
    rendered: list[tuple[str, str, Image.Image, int]] = []
    for spec in _build_smoke_specs(district):
        compiled = lib.compile_building(spec, atlas, render_images=True, check_grounding=True)
        assert compiled["pixelDiff"] == 0, f"{spec['id']}: 2-layer pixelDiff != 0"
        assert compiled["dualCells"] > 0, f"{spec['id']}: expected dualCells > 0"
        rendered.append((spec["id"], spec["label"], compiled["image"], compiled["dualCells"]))
    return rendered


def _write_district(
    district: str,
    prefix: str,
    parts: dict[str, tuple[Image.Image, str, str, str]],
) -> tuple[dict[str, Any], list[tuple[str, str, Image.Image, int]]]:
    assert 36 <= len(parts) <= 40, f"{district}: expected 36..40 parts, got {len(parts)}"
    out_dir = BEODEUL_SHARED_ROOT / district
    out_dir.mkdir(parents=True, exist_ok=True)
    for stale in out_dir.glob("*.png"):
        stale.unlink()

    index_entries: list[dict[str, Any]] = []
    for pid, (im, role, category, desc) in parts.items():
        assert pid.startswith(prefix), f"Part ID '{pid}' must start with '{prefix}'"
        _check_single_component(im, pid)
        if role in OVERLAY_ONLY_ROLES:
            _check_overlay_has_transparency(im, pid)
        info = verify_modern_part(im, pid)
        out_path = out_dir / f"{pid}.png"
        save_modern_part(im, out_path, check_dark0=True)
        index_entries.append({
            "id": pid,
            "file": f"{pid}.png",
            "role": role,
            "category": category,
            "w": info["w"],
            "h": info["h"],
            "pxSize": [im.width, im.height],
            "opaquePx": info["opaquePx"],
            "dark0Ratio": info["dark0Ratio"],
            "description": desc,
        })

    families = {
        "decks": [e["id"] for e in index_entries if e["id"].startswith(f"{prefix}deck_")],
        "roofs": [e["id"] for e in index_entries if e["id"].startswith(f"{prefix}roof_")],
        "walls": [e["id"] for e in index_entries if e["id"].startswith(f"{prefix}wall_")],
        "windows": [e["id"] for e in index_entries if e["id"].startswith(f"{prefix}win_")],
        "doors": [e["id"] for e in index_entries if e["id"].startswith(f"{prefix}door_")],
        "awnings": [e["id"] for e in index_entries if e["id"].startswith(f"{prefix}awning_")],
        "signs": [e["id"] for e in index_entries if e["id"].startswith(f"{prefix}sign_")],
        "props": [e["id"] for e in index_entries if e["id"].startswith(f"{prefix}prop_")],
    }
    assert len(families["roofs"]) == 10, f"{district}: expected 10 sloped roof tiles"
    assert len(families["walls"]) == 14, f"{district}: expected 14 wall tiles (2 sets x 7)"
    assert 4 <= len(families["windows"]) <= 5, f"{district}: expected 4..5 windows"
    assert 3 <= len(families["doors"]) <= 4, f"{district}: expected 3..4 doors"
    assert len(families["awnings"]) == 2, f"{district}: expected 2 awnings"
    assert len(families["signs"]) == 3, f"{district}: expected 3 signs"
    assert len(families["props"]) == 4, f"{district}: expected 4 grounded rooftop props"

    index_doc = {
        "city": "beodeul_city",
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

    # Cross-check with both ModernPartLibrary (name inference) & CityPartLibrary (index loading)
    mlib = ModernPartLibrary(regions=[], extra_part_dirs=[out_dir])
    missing = [pid for pid in parts if pid not in mlib.part_images]
    assert not missing, f"{district}: ModernPartLibrary failed to load: {missing}"
    for pid, (_im, expected_role, _cat, _desc) in parts.items():
        inferred = mlib.part_roles[pid]
        assert inferred == expected_role, f"{pid}: role mismatch index={expected_role} vs inferred={inferred}"

    smokes = _verify_composable_2layer(district)

    print(f"[shared_bd_all:{district}] Generated & verified {len(index_entries)} parts in {out_dir}")
    for fam, ids in families.items():
        if ids:
            print(f"  - {fam}: {len(ids)}")
    return index_doc, smokes


def render_contact_sheet_2x(
    districts: list[tuple[str, str, dict[str, tuple[Image.Image, str, str, str]]]],
    smoke_map: dict[str, list[tuple[str, str, Image.Image, int]]],
    out_png: Path,
) -> None:
    """Render a 2x nearest-neighbor QA contact sheet with 2-layer smoke buildings + all 160 parts."""
    scale = 2
    cols = 8
    cell_w, cell_h = 116, 90
    pad = 16
    header_h = 28
    smoke_band_h = 264

    sheet_w = pad * 2 + cols * cell_w
    total_h = pad + header_h + smoke_band_h * 2 + pad
    district_rows: list[int] = []
    for _dname, _pref, parts in districts:
        nrows = (len(parts) + cols - 1) // cols
        district_rows.append(nrows)
        total_h += header_h + nrows * cell_h + pad

    sheet = Image.new("RGBA", (sheet_w, total_h), (24, 23, 34, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()
    pave = make_pavement_tile()

    # Top Section: 8 2-layer assembled smoke buildings (2 per district, 4 per row)
    cy = pad
    draw.rectangle([pad, cy, sheet_w - pad, cy + 22], fill=(48, 42, 68, 255))
    draw.text(
        (pad + 8, cy + 5),
        "BEODEUL FANTASY 2-LAYER LAYEREDTILEATLAS SMOKE ASSEMBLIES (4 Districts x 2 Buildings @ 2x)",
        fill=(238, 232, 244, 255),
        font=font,
    )
    cy += header_h

    all_smokes: list[tuple[str, str, str, Image.Image, int]] = []
    for dname, _pref, _parts in districts:
        for sid, slabel, sim, dual in smoke_map[dname]:
            all_smokes.append((dname, sid, slabel, sim, dual))

    smoke_card_w = (cols * cell_w) // 4
    for idx, (dname, _sid, slabel, sim, dual) in enumerate(all_smokes):
        sr, sc = divmod(idx, 4)
        bx = pad + sc * smoke_card_w
        by = cy + sr * smoke_band_h
        card = Image.new("RGBA", (smoke_card_w - 8, smoke_band_h - 32), rc("pavement", 4))
        for ty in range(0, card.height, 16):
            for tx in range(0, card.width, 16):
                card.paste(pave, (tx, ty))
        sw, sh = sim.width * scale, sim.height * scale
        scaled = sim.resize((sw, sh), Image.Resampling.NEAREST)
        px = (card.width - sw) // 2
        py = max(4, card.height - sh - 8)
        card.alpha_composite(scaled, (px, py))
        sheet.paste(card, (bx + 4, by + 4))
        draw.rectangle([bx + 4, by + 4, bx + smoke_card_w - 4, by + smoke_band_h - 32], outline=(76, 72, 98, 255))
        draw.text((bx + 6, by + smoke_band_h - 28), f"[{dname}] dual={dual}", fill=(156, 206, 188, 255), font=font)
        draw.text((bx + 6, by + smoke_band_h - 15), f"{slabel[:34]}", fill=(224, 222, 236, 255), font=font)

    cy += smoke_band_h * 2 + pad

    # District-by-District 2x Part Grids
    for (dname, pref, parts), nrows in zip(districts, district_rows):
        draw.rectangle([pad, cy, sheet_w - pad, cy + 22], fill=(42, 46, 66, 255))
        draw.text(
            (pad + 8, cy + 5),
            f"{dname.upper()} ({pref}*) - {len(parts)} verified parts [2x nearest-neighbor, pv=0, av=0, 1-comp]",
            fill=(226, 232, 240, 255),
            font=font,
        )
        cy += header_h
        for idx, (pid, (im, _role, cat, _desc)) in enumerate(parts.items()):
            r, c = divmod(idx, cols)
            bx = pad + c * cell_w
            by = cy + r * cell_h
            draw.rectangle(
                [bx + 2, by + 2, bx + cell_w - 4, by + cell_h - 4],
                fill=(33, 35, 48, 255),
                outline=(62, 68, 86, 255),
            )
            sw, sh = im.width * scale, im.height * scale
            scaled = im.resize((sw, sh), Image.Resampling.NEAREST)
            sx0 = bx + (cell_w - sw) // 2
            sy0 = by + 12 + (64 - sh) // 2
            for py in range(0, sh, 8):
                for px in range(0, sw, 8):
                    chk = (46, 50, 66, 255) if ((px // 8 + py // 8) % 2 == 0) else (36, 39, 52, 255)
                    draw.rectangle(
                        [sx0 + px, sy0 + py, min(sx0 + px + 8, sx0 + sw), min(sy0 + py + 8, sy0 + sh)],
                        fill=chk,
                    )
            sheet.alpha_composite(scaled, (sx0, sy0))
            short = pid[len(pref) :]
            draw.text((bx + 5, by + cell_h - 16), f"{short[:17]}", fill=(198, 206, 218, 255), font=font)
            draw.text((bx + 5, by + 4), f"{cat} {im.width//16}x{im.height//16}", fill=(124, 188, 170, 255), font=font)
        cy += nrows * cell_h + pad

    out_png.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_png)
    print(f"[shared_bd_all] Wrote 2x QA contact sheet -> {out_png} ({sheet.width}x{sheet.height})")


def main() -> None:
    parser = argparse.ArgumentParser(description="Build Beodeul City 400 Fantasy Shared Modular Parts.")
    parser.add_argument(
        "--qa-sheet",
        type=Path,
        default=Path("/tmp/qa_shared_bd_all.png"),
        help="Output path for the 2x QA contact sheet PNG (with 2-layer smoke previews).",
    )
    args = parser.parse_args()

    districts = [
        ("arcane_academy", "bd_aa_", _build_arcane_academy()),
        ("harbor_shipyard", "bd_hs_", _build_harbor_shipyard()),
        ("noble_manor", "bd_nm_", _build_noble_manor()),
        ("mountain_forge", "bd_mf_", _build_mountain_forge()),
    ]
    total = 0
    smoke_map: dict[str, list[tuple[str, str, Image.Image, int]]] = {}
    for dname, pref, parts in districts:
        doc, smokes = _write_district(dname, pref, parts)
        total += doc["count"]
        smoke_map[dname] = smokes

    # Full-city cross-district load check via CityPartLibrary("beodeul_city")
    full_lib = CityPartLibrary("beodeul_city")
    assert len(full_lib.part_images) == total, (
        f"CityPartLibrary('beodeul_city') loaded {len(full_lib.part_images)} != {total}"
    )

    print(
        f"[shared_bd_all] ALL 4 Beodeul districts verified: {total} total parts, "
        f"0 errors (pv=0, av=0, #000000=0px, 1-comp, 2-layer pixelDiff=0)."
    )
    if args.qa_sheet is not None:
        render_contact_sheet_2x(districts, smoke_map, args.qa_sheet)


if __name__ == "__main__":
    main()
