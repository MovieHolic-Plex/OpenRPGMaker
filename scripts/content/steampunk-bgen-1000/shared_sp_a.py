"""Steampunk 1,000-Building Shared Modular Building Parts — Set A.

Districts authored in Set A (16px grid, locked `fable-city.json` palette):
  1. `victorian_town`    (`sp_vt_*`, 42 parts) — charcoal slate mansard roofs,
     weathered terracotta brick & quoined limestone walls, arched antique-bronze
     & bay windows, gaslamp tavern/townhouse portals, wrought-iron awnings,
     hanging brass guild signs, double brick chimneys & verdigris cupolas.
  2. `boiler_industrial` (`sp_bi_*`, 42 parts) — riveted dark-iron & oxidized
     verdigris copper parapet roof decks, cast-iron & soot-stained kiln brick
     walls, foundry blast doors, multi-pane steel factory & furnace windows,
     steam pipe manifolds, boiler smokestacks & pressure-gauge rooftop units.
  3. `airship_dock`      (`sp_ad_*`, 42 parts) — verdigris/slate arched hangar
     roofs with riveted steel ribs, dark-timber & iron X-truss walls, wide
     cargo hangar gantry doors, brass observation portholes, dockside canvas/
     hoist awnings, Fresnel signal lamps, rooftop mooring masts & wind-vanes.

Strict guarantees:
- Cool Victorian antique-bronze (`cha`/`wood`/`darkwood`), oxidized verdigris
  copper (`midori`/`teal`), charcoal slate (`kawara`/`kuro`/`steel`), and
  weathered masonry (`brick`/`stone`/`concrete`/`ibushi`) palette.
- ZERO garish yellow (`yellow` & `straw` ramps strictly 0px across all parts);
  subtle warm gaslamp/furnace glow (`orange`) used sparingly on lit panes only.
- Locked `fable-city.json` palette: pv=0, av=0, #000000=0px, multiple of 16px,
  single 8-connected component per part, 2-layer `LayeredTileAtlas` verified.

Run:
    PYTHONPATH=harness/building-gen python3 scripts/content/steampunk-bgen-1000/shared_sp_a.py
"""
from __future__ import annotations

import argparse
import json
from collections import deque
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from building_gen.combinator import OVERLAY_ONLY_ROLES, LayeredTileAtlas
from building_gen.modern2000_lib import (
    REPO,
    TRANSPARENT,
    ModernPartLibrary,
    ramp,
    rc,
    save_modern_part,
    verify_modern_part,
)
from building_gen.modern_art_primitives import (
    make_awning_overlay,
    make_parapet_deck_9slice,
    make_sloped_roof_set,
    make_wall_set,
)

STEAMPUNK_SHARED_ROOT = REPO / "tiledata/steampunk-city/bgen1000/shared_parts"

FORBIDDEN_YELLOW_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2])
    for rname in ("yellow", "straw")
    for c in ramp(rname)
}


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
    assert comps == 1, f"{pid}: expected 1 8-connected component, found {comps}"


def _check_zero_yellow(im: Image.Image, pid: str) -> None:
    """Enforce cool antique-bronze/verdigris/slate cohesion (zero yellow/straw mud)."""
    arr = np.asarray(im.convert("RGBA"))
    mask = arr[:, :, 3] == 255
    if not mask.any():
        return
    uniq = set(map(tuple, arr[mask, :3].tolist()))
    hits = uniq & FORBIDDEN_YELLOW_RGB
    assert not hits, f"{pid}: forbidden saturated yellow/straw pixels detected: {hits}"


def _check_overlay_has_transparency(im: Image.Image, pid: str) -> None:
    """Ensure every 16x16 cell of an overlay has >=1 transparent pixel for 2-layer separation."""
    arr = np.asarray(im.convert("RGBA"))
    th, tw = im.height // 16, im.width // 16
    for cy in range(th):
        for cx in range(tw):
            cell = arr[cy * 16 : (cy + 1) * 16, cx * 16 : (cx + 1) * 16, 3]
            if cell.any():
                assert not (cell == 255).all(), (
                    f"{pid}: overlay cell ({cx},{cy}) is 100% opaque; keep >=1px margin so lower structural tile stays intact"
                )


# ===========================================================================
# DISTRICT 1: VICTORIAN TOWN (`victorian_town`, prefix `sp_vt_`, 42 parts)
# ===========================================================================


def _build_victorian_town() -> dict[str, tuple[Image.Image, str, str, str]]:
    """Return {part_id: (image, role, category, description)} for `victorian_town`."""
    out: dict[str, tuple[Image.Image, str, str, str]] = {}

    # --- 1. Charcoal Slate Mansard/Sloped Roof Set (10 parts) ---
    slate = make_sloped_roof_set("kawara", "kuro", pattern="slate")
    kr_out, kr_mid, kr_hi = rc("kuro", 0), rc("kuro", 3), rc("kuro", 6)
    kw_dk, kw_hi = rc("kawara", 1), rc("kawara", 6)
    ch_lo, ch_mid, ch_hi = rc("cha", 3), rc("cha", 5), rc("cha", 6)
    md_lo, md_mid, md_hi = rc("midori", 2), rc("midori", 4), rc("midori", 6)

    # Add Victorian wrought-iron & antique-bronze ridge cresting + standing mansard ribs
    for rk in ("ridge_l", "ridge_m", "ridge_r"):
        im = slate[rk]
        x0 = 2 if rk == "ridge_l" else 0
        x1 = 14 if rk == "ridge_r" else 16
        for rx in range(x0 + 1, x1 - 1, 4):
            _set(im, rx, 2, kr_out)
            _set(im, rx, 3, ch_hi)
            _set(im, rx + 1, 4, ch_mid)
            _set(im, rx, 6, md_mid)
    # Subtle mansard standing rib & slate overlap glint on slope_mB
    _fill(slate["slope_mB"], 7, 0, 8, 16, kw_dk)
    _fill(slate["slope_mB"], 8, 0, 9, 16, kw_hi)
    _set(slate["slope_mB"], 8, 5, ch_mid)
    _set(slate["slope_mB"], 8, 11, ch_mid)
    # Oxidized verdigris copper rain-gutter & stone dentil corbels along eaves
    for ek in ("eave_l", "eave_m", "eave_r"):
        im = slate[ek]
        x0 = 2 if ek == "eave_l" else 0
        x1 = 14 if ek == "eave_r" else 16
        _fill(im, x0, 12, x1, 13, md_hi)
        _fill(im, x0, 13, x1, 14, md_lo)
        for cx in range(x0 + 1, x1 - 1, 4):
            _set(im, cx, 14, rc("stone", 5))
            _set(im, cx + 1, 14, kr_mid)

    for k, im in slate.items():
        out[f"sp_vt_roof_slate_{k}"] = (
            im,
            "structural",
            "roof",
            "Victorian charcoal slate sloped roof with bronze cresting & verdigris gutter",
        )

    # --- 2. Two Distinct Wall Material Sets (7 x 2 = 14 parts) ---
    # 2a. Weathered terracotta brick with limestone corner quoins & soot patina
    brick_w = make_wall_set("brick", "stone", texture="brick", plinth_ramp="stone")
    for k in ("l", "gf_l"):
        im = brick_w[k]
        max_y = 11 if k.startswith("gf") else 15
        for idx, qy in enumerate(range(2, max_y - 1, 3)):
            qw = 4 if idx % 2 == 0 else 3
            _fill(im, 1, qy, 1 + qw, min(qy + 2, max_y), rc("stone", 5))
            _set(im, 1, qy, rc("stone", 6))
            _set(im, qw, min(qy + 1, max_y - 1), rc("stone", 2))
    for k in ("r", "gf_r"):
        im = brick_w[k]
        max_y = 11 if k.startswith("gf") else 15
        for idx, qy in enumerate(range(2, max_y - 1, 3)):
            qw = 4 if idx % 2 == 0 else 3
            _fill(im, 15 - qw, qy, 15, min(qy + 2, max_y), rc("stone", 4))
            _set(im, 14, min(qy + 1, max_y - 1), rc("stone", 2))
    # Iron S-tie anchor plate on mB + dressed limestone plinth joints on gf_*
    _fill(brick_w["mB"], 7, 6, 9, 9, kr_out)
    _set(brick_w["mB"], 7, 7, ch_mid)
    for k in ("gf_l", "gf_m", "gf_r"):
        im = brick_w[k]
        for sx in (4, 10):
            _fill(im, sx, 12, sx + 1, 15, rc("stone", 1))
            _set(im, sx + 1, 12, rc("stone", 6))
    for k, im in brick_w.items():
        out[f"sp_vt_wall_brick_{k}"] = (
            im,
            "structural",
            "wall",
            "Weathered Victorian terracotta brick wall with limestone corner quoins",
        )

    # 2b. Cool Victorian ashlar limestone & soot-aged masonry with charcoal slate plinth
    stone_w = make_wall_set("stone", "concrete", texture="stone_ashlar", plinth_ramp="kawara")
    # Add carved string-course molding & subtle ibushi weathering + bronze rosette stud on mB
    for k, im in stone_w.items():
        x0 = 2 if k.endswith("l") else 0
        x1 = 14 if k.endswith("r") else 16
        _fill(im, x0, 2, x1, 3, rc("concrete", 5))
        if not k.startswith("gf"):
            _set(im, (x0 + x1) // 2, 8, rc("ibushi", 2))
        else:
            for sx in range(x0 + 3, x1 - 1, 6):
                _fill(im, sx, 12, sx + 1, 15, rc("kawara", 1))
                _set(im, sx + 1, 12, rc("kawara", 5))
    _fill(stone_w["mB"], 6, 5, 10, 8, rc("ibushi", 3))
    _fill(stone_w["mB"], 7, 6, 9, 7, ch_mid)
    for k, im in stone_w.items():
        out[f"sp_vt_wall_stone_{k}"] = (
            im,
            "structural",
            "wall",
            "Victorian soot-aged ashlar limestone wall with charcoal slate plinth",
        )

    # --- 3. Windows (5 parts) ---
    out["sp_vt_win_arch_brass"] = (
        _make_vt_win_arch(lit=False),
        "window",
        "window",
        "Arched Victorian antique-bronze framed sash window with cool leaded glass",
    )
    out["sp_vt_win_arch_lit"] = (
        _make_vt_win_arch(lit=True),
        "window",
        "window",
        "Arched Victorian antique-bronze window with subtle warm gaslamp interior glow",
    )
    out["sp_vt_win_bay_2x1"] = (
        _make_vt_win_bay_2x1(),
        "window",
        "window",
        "Projecting 3/4 Victorian antique-bronze bay window with verdigris copper hood 2x1",
    )
    out["sp_vt_win_balcony"] = (
        _make_vt_win_balcony(),
        "window",
        "window",
        "Victorian French casement window with wrought-iron filigree balcony",
    )
    out["sp_vt_win_rose"] = (
        _make_vt_win_rose(),
        "window",
        "window",
        "Circular Victorian clockwork stained-glass rose window in limestone surround",
    )

    # --- 4. Ground-Floor Portals / Doors (4 parts) ---
    out["sp_vt_door_townhouse_1x2"] = (
        _make_vt_door_townhouse_1x2(),
        "door_cavity",
        "door",
        "Victorian darkwood townhouse entrance with arched fanlight & stone steps 1x2",
    )
    out["sp_vt_door_tavern_2x2"] = (
        _make_vt_door_tavern_2x2(),
        "door_cavity",
        "door",
        "Victorian gaslamp tavern double portal with flanking sconces & bronze trim 2x2",
    )
    out["sp_vt_door_shop_2x1"] = (
        _make_vt_door_shop_2x1(),
        "door_cavity",
        "door",
        "Victorian clockmaker/apothecary double shopfront entrance 2x1",
    )
    out["sp_vt_door_iron_1x1"] = (
        _make_vt_door_iron_1x1(),
        "door_cavity",
        "door",
        "Victorian wrought-iron & oak arched service door 1x1",
    )

    # --- 5. Awnings / Canopies (2 parts) ---
    out["sp_vt_awning_iron_2x1"] = (
        _make_vt_awning_iron_2x1(),
        "prop_addon",
        "awning",
        "Victorian wrought-iron, verdigris copper & glass marquee canopy 2x1",
    )
    cloth_aw = make_awning_overlay("aka", "kinari", width_tiles=2, striped=True)
    # Add antique-bronze mounting rod along top (y=3..4) & iron side scroll tips
    _fill(cloth_aw, 1, 3, 31, 4, rc("darkwood", 0))
    _set(cloth_aw, 2, 3, ch_hi)
    _set(cloth_aw, 15, 3, ch_hi)
    _set(cloth_aw, 29, 3, ch_hi)
    out["sp_vt_awning_cloth_2x1"] = (
        cloth_aw,
        "prop_addon",
        "awning",
        "Victorian claret-burgundy & parchment striped shopfront awning 2x1",
    )

    # --- 6. Victorian Signs / Lamps / Gears (3 parts) ---
    out["sp_vt_sign_brass_2x1"] = (
        _make_vt_sign_brass_2x1(),
        "prop_addon",
        "sign",
        "Hanging antique-bronze & darkwood Victorian guild fascia signboard 2x1",
    )
    out["sp_vt_sign_gaslamp_1x2"] = (
        _make_vt_sign_gaslamp_1x2(),
        "prop_addon",
        "sign",
        "Wall-mounted wrought-iron Victorian street gaslamp & hanging bronze shield 1x2",
    )
    out["sp_vt_sign_clockgear_1x1"] = (
        _make_vt_sign_clockgear_1x1(),
        "prop_addon",
        "sign",
        "Ornate horologist antique-bronze cogwheel & clock-dial wall crest 1x1",
    )

    # --- 7. Grounded Rooftop Chimneys / Skylights / Cupolas (4 parts) ---
    out["sp_vt_prop_chimney_brick"] = (
        _make_vt_prop_chimney_brick(),
        "prop_addon",
        "prop",
        "Grounded Victorian brick chimney stack with twin terracotta chimney pots 1x1",
    )
    out["sp_vt_prop_dormer_1x1"] = (
        _make_vt_prop_dormer_1x1(),
        "prop_addon",
        "prop",
        "Grounded 3/4 charcoal-slate mansard dormer skylight window 1x1",
    )
    out["sp_vt_prop_skylight_2x1"] = (
        _make_vt_prop_skylight_2x1(),
        "prop_addon",
        "prop",
        "Grounded wrought-iron & verdigris copper pitched roof skylight 2x1",
    )
    out["sp_vt_prop_cupola_1x2"] = (
        _make_vt_prop_cupola_1x2(),
        "prop_addon",
        "prop",
        "Grounded oxidized verdigris copper rooftop cupola bell-vent & finial 1x2",
    )

    return out


def _make_vt_win_arch(*, lit: bool) -> Image.Image:
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    st_lo, st_mid, st_hi = rc("stone", 1), rc("stone", 4), rc("stone", 6)
    ch_out, ch_lo, ch_mid, ch_hi = rc("cha", 0), rc("cha", 2), rc("cha", 5), rc("cha", 6)

    # Carved limestone arch hood & keystone (y=1..4) + jambs (x=2..14, y=2..13)
    _fill(im, 4, 1, 12, 2, ch_out)
    _fill(im, 3, 2, 13, 13, ch_out)
    _fill(im, 3, 2, 13, 3, st_mid)
    _fill(im, 7, 1, 9, 3, st_hi)  # keystone
    # Antique-bronze inner sash frame
    _fill(im, 4, 3, 12, 12, ch_mid)
    if not lit:
        gl_dk, gl_mid, gl_hi, gl_spec = rc("glass", 1), rc("glass", 3), rc("glass", 5), rc("glass", 6)
        _fill(im, 5, 3, 11, 12, gl_mid)
        _fill(im, 5, 3, 11, 5, gl_dk)
        _set(im, 6, 9, gl_hi)
        _set(im, 6, 8, gl_spec)
        _set(im, 10, 7, gl_hi)
    else:
        # Subtle warm gaslamp glow: antique amber-bronze drape + tiny orange gas core
        _fill(im, 5, 3, 11, 12, rc("cha", 4))
        _fill(im, 5, 3, 11, 5, rc("cha", 2))
        _fill(im, 6, 6, 10, 11, rc("cha", 6))
        _fill(im, 6, 8, 10, 11, rc("orange", 4))
        _set(im, 7, 9, rc("orange", 5))
    # Bronze cross mullions
    _fill(im, 7, 3, 9, 12, ch_lo)
    _fill(im, 8, 4, 9, 12, ch_hi)
    _fill(im, 5, 7, 11, 8, ch_mid)
    # Stone projecting sill + cast shadow (y=12..14)
    _fill(im, 2, 12, 14, 13, st_hi)
    _fill(im, 2, 13, 14, 14, st_lo)
    _fill(im, 3, 14, 13, 15, ch_out)
    return im


def _make_vt_win_bay_2x1() -> Image.Image:
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    dw_out, dw_lo, dw_mid = rc("darkwood", 0), rc("darkwood", 2), rc("darkwood", 4)
    ch_mid, ch_hi = rc("cha", 4), rc("cha", 6)
    md_out, md_lo, md_mid, md_hi = rc("midori", 0), rc("midori", 2), rc("midori", 4), rc("midori", 6)
    gl_dk, gl_mid, gl_hi = rc("glass", 1), rc("glass", 3), rc("glass", 6)
    st_lo, st_hi = rc("stone", 1), rc("stone", 5)

    # Sloped 3/4 oxidized verdigris copper bay hood (y=1..5)
    _fill(im, 3, 1, 29, 2, md_out)
    _fill(im, 2, 2, 30, 4, md_mid)
    _fill(im, 3, 2, 29, 3, md_hi)
    for sx in range(5, 28, 5):
        _fill(im, sx, 2, sx + 1, 4, md_lo)
    _fill(im, 1, 4, 31, 5, dw_out)

    # Projecting 3-facet bay body (left angled x=2..8, center x=9..23, right angled x=24..30)
    _fill(im, 2, 5, 30, 13, dw_out)
    # Left facet (brighter top-left catch)
    _fill(im, 3, 5, 8, 12, gl_mid)
    _fill(im, 3, 5, 8, 6, gl_dk)
    _set(im, 4, 8, gl_hi)
    _set(im, 5, 7, gl_hi)
    # Center wide facet (2 leaded panes)
    _fill(im, 9, 5, 23, 12, gl_mid)
    _fill(im, 9, 5, 23, 7, gl_dk)
    _fill(im, 15, 5, 17, 12, dw_mid)
    _fill(im, 16, 5, 17, 12, ch_hi)
    _fill(im, 3, 8, 29, 9, ch_mid)  # horizontal brass transom bar
    for k in range(3):
        _set(im, 11 + k, 11 - k, gl_hi)
        _set(im, 19 + k, 11 - k, gl_hi)
    # Right facet (shaded side)
    _fill(im, 24, 5, 29, 12, rc("glass", 2))
    _fill(im, 24, 5, 29, 7, gl_dk)
    # Facet corner bronze mullions
    _fill(im, 8, 5, 9, 13, ch_hi)
    _fill(im, 23, 5, 24, 13, dw_lo)

    # Lower paneled apron & stone corbel sill (y=12..15)
    _fill(im, 1, 12, 31, 13, st_hi)
    _fill(im, 2, 13, 30, 14, st_lo)
    _fill(im, 4, 14, 28, 15, dw_out)
    return im


def _make_vt_win_balcony() -> Image.Image:
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    kr_out, kr_mid, kr_hi = rc("kuro", 0), rc("kuro", 3), rc("kuro", 6)
    ch_mid, ch_hi = rc("cha", 4), rc("cha", 6)
    gl_dk, gl_mid, gl_hi = rc("glass", 1), rc("glass", 3), rc("glass", 6)

    # Tall French window (y=1..12)
    _fill(im, 3, 1, 13, 12, kr_out)
    _fill(im, 4, 2, 12, 11, gl_mid)
    _fill(im, 4, 2, 12, 4, gl_dk)
    _fill(im, 7, 2, 9, 11, ch_mid)
    _set(im, 5, 6, gl_hi)
    _set(im, 10, 6, gl_hi)

    # Wrought-iron filigree balcony railing projecting across y=8..15
    _fill(im, 1, 8, 15, 9, kr_out)
    _set(im, 1, 8, ch_hi)
    _set(im, 14, 8, ch_hi)
    _fill(im, 2, 9, 14, 10, kr_hi)
    _fill(im, 1, 9, 2, 14, kr_out)
    _fill(im, 14, 9, 15, 14, kr_out)
    for bx in range(3, 14, 2):
        _fill(im, bx, 10, bx + 1, 13, kr_out)
        if bx in (5, 9):
            _set(im, bx, 11, ch_mid)
    # Stone balcony slab + underside shadow
    _fill(im, 1, 13, 15, 14, rc("stone", 5))
    _fill(im, 2, 14, 14, 15, kr_out)
    return im


def _make_vt_win_rose() -> Image.Image:
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    st_out, st_mid, st_hi = rc("stone", 0), rc("stone", 4), rc("stone", 6)
    ch_lo, ch_mid, ch_hi = rc("cha", 2), rc("cha", 5), rc("cha", 6)
    tl_mid, tl_hi = rc("teal", 3), rc("teal", 5)
    gl_dk, gl_hi = rc("glass", 1), rc("glass", 5)

    # Octagonal/circular carved stone outer ring (radius ~6 around center 7.5,7.5)
    _fill(im, 5, 2, 11, 14, st_out)
    _fill(im, 2, 5, 14, 11, st_out)
    _fill(im, 3, 3, 13, 13, st_out)
    _fill(im, 5, 3, 11, 13, st_mid)
    _fill(im, 3, 5, 13, 11, st_mid)
    _fill(im, 4, 4, 12, 6, st_hi)
    # Inner stained-glass clockwork wheel
    _fill(im, 5, 4, 11, 12, gl_dk)
    _fill(im, 4, 5, 12, 11, gl_dk)
    for px_x, px_y, col in (
        (6, 5, tl_hi), (9, 5, gl_hi),
        (5, 6, gl_hi), (10, 6, tl_mid),
        (5, 9, tl_mid), (10, 9, gl_hi),
        (6, 10, gl_hi), (9, 10, tl_mid),
    ):
        _set(im, px_x, px_y, col)
    # Antique-bronze cross spokes & center hub
    _fill(im, 7, 4, 9, 12, ch_lo)
    _fill(im, 4, 7, 12, 9, ch_lo)
    _fill(im, 7, 7, 9, 9, ch_hi)
    _set(im, 8, 8, ch_mid)
    return im


def _make_vt_door_townhouse_1x2() -> Image.Image:
    im = Image.new("RGBA", (16, 32), TRANSPARENT)
    st_out, st_lo, st_mid, st_hi = rc("stone", 0), rc("stone", 2), rc("stone", 4), rc("stone", 6)
    dw_out, dw_lo, dw_mid, dw_hi = rc("darkwood", 0), rc("darkwood", 2), rc("darkwood", 4), rc("wood", 5)
    ch_mid, ch_hi = rc("cha", 5), rc("cha", 6)
    gl_dk, gl_mid, gl_hi = rc("glass", 1), rc("glass", 3), rc("glass", 6)

    # Carved limestone cornice entablature (y=1..5)
    _fill(im, 1, 1, 15, 2, st_out)
    _fill(im, 1, 2, 15, 4, st_hi)
    _fill(im, 2, 4, 14, 5, st_lo)
    # Stone pilasters (x=2..14, y=5..30)
    _fill(im, 2, 5, 14, 30, st_out)
    _fill(im, 3, 5, 4, 30, st_hi)
    _fill(im, 12, 5, 13, 30, st_mid)

    # Arched leaded-glass fanlight transom (y=6..11)
    _fill(im, 4, 6, 12, 11, gl_mid)
    _fill(im, 4, 6, 12, 7, gl_dk)
    _fill(im, 7, 6, 9, 11, ch_mid)
    _set(im, 5, 9, gl_hi)
    _set(im, 10, 8, gl_hi)
    _fill(im, 4, 11, 12, 12, dw_out)

    # Tall Victorian mahogany 4-panel door (y=12..29)
    _fill(im, 4, 12, 12, 30, dw_mid)
    for py0, py1 in ((13, 19), (22, 28)):
        _fill(im, 5, py0, 7, py1, dw_lo)
        _set(im, 5, py0, dw_hi)
        _fill(im, 9, py0, 11, py1, dw_lo)
        _set(im, 9, py0, dw_hi)
    # Antique-bronze lion knocker, letterplate & handle (zero yellow!)
    _set(im, 7, 17, ch_hi)
    _fill(im, 7, 20, 9, 21, ch_mid)
    _set(im, 10, 21, ch_hi)

    # Flush granite threshold steps (y=29..31)
    _fill(im, 1, 29, 15, 30, st_hi)
    _fill(im, 1, 30, 15, 31, st_mid)
    _fill(im, 1, 31, 15, 32, st_out)
    return im


def _make_vt_door_tavern_2x2() -> Image.Image:
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    dw_out, dw_lo, dw_mid, dw_hi = rc("darkwood", 0), rc("darkwood", 2), rc("darkwood", 4), rc("wood", 5)
    md_out, md_mid, md_hi = rc("midori", 0), rc("midori", 4), rc("midori", 6)
    ch_lo, ch_mid, ch_hi = rc("cha", 3), rc("cha", 5), rc("cha", 6)
    st_out, st_mid, st_hi = rc("stone", 0), rc("stone", 4), rc("stone", 6)
    kr_out, kr_mid = rc("kuro", 0), rc("kuro", 3)

    # Verdigris-copper & darkwood tavern entablature cornice (y=1..5)
    _fill(im, 2, 1, 30, 2, md_out)
    _fill(im, 2, 2, 30, 4, md_mid)
    _fill(im, 3, 2, 29, 3, md_hi)
    _fill(im, 1, 4, 31, 6, dw_out)
    _fill(im, 2, 5, 30, 6, ch_mid)

    # Recessed darkwood storefront surround (x=2..30, y=6..30)
    _fill(im, 2, 6, 30, 30, dw_out)
    _fill(im, 3, 6, 6, 30, dw_mid)
    _fill(im, 26, 6, 29, 30, dw_lo)

    # Twin integrated wrought-iron pilaster gas sconces (x=3..5 and x=27..29, y=10..16)
    for lx in (3, 27):
        _fill(im, lx, 10, lx + 2, 16, kr_out)
        _set(im, lx, 12, rc("orange", 4))
        _set(im, lx + 1, 12, rc("orange", 5))
        _set(im, lx, 13, ch_hi)

    # Arched leaded-glass transom glowing softly with warm tavern hearth ambiance (y=6..11)
    _fill(im, 6, 6, 26, 11, ch_lo)
    _fill(im, 7, 7, 25, 10, ch_mid)
    for gx in (9, 15, 21):
        _fill(im, gx, 7, gx + 2, 10, rc("orange", 4))
        _fill(im, gx - 1, 6, gx, 11, dw_out)
    _fill(im, 6, 11, 26, 12, dw_out)

    # Double heavy timber & etched-glass tavern doors (x=6..26, y=12..29)
    _fill(im, 6, 12, 26, 29, dw_mid)
    _fill(im, 15, 12, 17, 29, dw_out)  # center seam
    for px0, px1 in ((8, 14), (18, 24)):
        # Etched upper glass window in door leaf
        _fill(im, px0, 13, px1, 21, rc("glass", 2))
        _fill(im, px0 + 1, 14, px1 - 1, 20, ch_mid)
        _set(im, px0 + 2, 16, rc("orange", 4))
        # Lower carved wood + antique-bronze kickplate
        _fill(im, px0, 22, px1, 26, dw_lo)
        _set(im, px0, 22, dw_hi)
        _fill(im, px0, 27, px1, 29, ch_mid)
    # Bronze push handles
    _fill(im, 13, 19, 14, 23, ch_hi)
    _fill(im, 18, 19, 19, 23, ch_hi)

    # Flush stone threshold (y=29..31)
    _fill(im, 1, 29, 31, 30, st_hi)
    _fill(im, 1, 30, 31, 31, st_mid)
    _fill(im, 1, 31, 31, 32, st_out)
    _ = kr_mid
    return im


def _make_vt_door_shop_2x1() -> Image.Image:
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    dw_out, dw_lo, dw_mid = rc("darkwood", 0), rc("darkwood", 2), rc("darkwood", 4)
    ch_mid, ch_hi = rc("cha", 5), rc("cha", 6)
    gl_dk, gl_mid, gl_hi = rc("glass", 1), rc("glass", 3), rc("glass", 6)
    st_out, st_hi = rc("stone", 0), rc("stone", 6)

    # Bronze-trimmed darkwood shopfront lintel (y=0..3)
    _fill(im, 1, 0, 31, 1, dw_out)
    _fill(im, 1, 1, 31, 3, dw_mid)
    _fill(im, 2, 1, 30, 2, ch_hi)
    # Main shopfront frame (x=2..30, y=3..14)
    _fill(im, 2, 3, 30, 15, dw_out)
    # Flanking display sidelights (x=3..10 and x=22..29)
    for sx0, sx1 in ((3, 10), (22, 29)):
        _fill(im, sx0, 4, sx1, 12, gl_mid)
        _fill(im, sx0, 4, sx1, 5, gl_dk)
        _set(im, sx0 + 1, 8, gl_hi)
        _set(im, sx0 + 2, 7, gl_hi)
        _fill(im, sx0, 12, sx1, 14, ch_mid)
    # Central recessed double shop door (x=11..21, y=4..14)
    _fill(im, 11, 4, 21, 14, dw_lo)
    _fill(im, 12, 5, 15, 10, gl_mid)
    _fill(im, 17, 5, 20, 10, gl_mid)
    _fill(im, 15, 4, 17, 14, dw_out)
    _set(im, 14, 10, ch_hi)
    _set(im, 17, 10, ch_hi)

    # Flush stone threshold (y=14..15)
    _fill(im, 1, 14, 31, 15, st_hi)
    _fill(im, 1, 15, 31, 16, st_out)
    return im


def _make_vt_door_iron_1x1() -> Image.Image:
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    st_out, st_mid, st_hi = rc("stone", 0), rc("stone", 4), rc("stone", 6)
    kr_out, kr_mid, kr_hi = rc("kuro", 0), rc("kuro", 3), rc("kuro", 5)
    dw_lo, dw_mid = rc("darkwood", 1), rc("darkwood", 3)
    ch_hi = rc("cha", 6)

    # Stone arch surround
    _fill(im, 3, 1, 13, 2, st_out)
    _fill(im, 2, 2, 14, 15, st_out)
    _fill(im, 3, 2, 13, 4, st_hi)
    _fill(im, 3, 4, 4, 14, st_mid)
    _fill(im, 12, 4, 13, 14, st_mid)
    # Recessed oak plank door crossed by wrought-iron grille bars
    _fill(im, 4, 3, 12, 14, dw_mid)
    _fill(im, 4, 3, 12, 5, dw_lo)
    for ix in (5, 7, 9, 11):
        _fill(im, ix, 4, ix + 1, 14, kr_out)
    _fill(im, 4, 6, 12, 7, kr_mid)
    _fill(im, 4, 11, 12, 12, kr_mid)
    _set(im, 5, 6, kr_hi)
    _set(im, 10, 9, ch_hi)  # bronze lock escutcheon
    # Flush stone sill
    _fill(im, 1, 14, 15, 15, st_hi)
    _fill(im, 1, 15, 15, 16, st_out)
    return im


def _make_vt_awning_iron_2x1() -> Image.Image:
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    kr_out, kr_lo, kr_hi = rc("kuro", 0), rc("kuro", 2), rc("kuro", 6)
    md_lo, md_mid, md_hi = rc("midori", 2), rc("midori", 4), rc("midori", 6)
    gl_mid, gl_hi = rc("glass", 3), rc("glass", 6)
    ch_hi = rc("cha", 6)

    # Verdigris & bronze crest rail against wall (y=3..5)
    _fill(im, 1, 3, 31, 5, kr_out)
    _fill(im, 2, 3, 30, 4, md_hi)
    for fx in range(4, 29, 6):
        _set(im, fx, 2, kr_out)
        _set(im, fx, 3, ch_hi)
    # Sloped glass-and-iron conservatory marquee panels (y=5..10)
    _fill(im, 1, 5, 31, 11, kr_out)
    for px0 in range(2, 29, 5):
        pw = min(4, 30 - px0)
        _fill(im, px0, 5, px0 + pw, 10, gl_mid)
        _set(im, px0, 5, gl_hi)
        _set(im, min(px0 + 1, 29), 6, gl_hi)
    # Wrought-iron front valance beam & side scroll brackets (y=10..14)
    _fill(im, 1, 10, 31, 11, md_mid)
    _fill(im, 1, 11, 31, 12, kr_hi)
    for sx in range(2, 30, 4):
        _set(im, sx, 12, kr_out)
    # Left & right wrought-iron wall scroll brackets
    _fill(im, 2, 12, 5, 15, kr_out)
    _set(im, 3, 13, md_lo)
    _fill(im, 27, 12, 30, 15, kr_out)
    _set(im, 28, 13, md_lo)
    _fill(im, 5, 12, 27, 13, kr_lo)
    return im


def _make_vt_sign_brass_2x1() -> Image.Image:
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    kr_out, kr_hi = rc("kuro", 0), rc("kuro", 5)
    dw_out, dw_mid = rc("darkwood", 0), rc("darkwood", 2)
    ch_lo, ch_mid, ch_hi = rc("cha", 3), rc("cha", 5), rc("cha", 6)
    cw_hi = rc("coolwhite", 5)

    # Continuous wrought-iron top scroll hanger bar (y=2..4)
    _fill(im, 2, 2, 30, 3, kr_out)
    _set(im, 4, 1, kr_out)
    _set(im, 27, 1, kr_out)
    _fill(im, 5, 3, 7, 5, kr_hi)
    _fill(im, 25, 3, 27, 5, kr_hi)

    # Antique-bronze framed darkwood Victorian guild fascia board (x=2..30, y=4..13)
    _fill(im, 2, 4, 30, 13, dw_out)
    _fill(im, 3, 5, 29, 12, ch_mid)
    _fill(im, 3, 5, 29, 6, ch_hi)
    _fill(im, 4, 6, 28, 11, dw_mid)
    # Bronze corner rosettes & crisp cool-white serif glyph rhythm
    for rx in (4, 27):
        _set(im, rx, 6, ch_hi)
        _set(im, rx, 10, ch_lo)
    for gx in (7, 11, 15, 19, 23):
        _fill(im, gx, 7, gx + 2, 10, cw_hi)
        _set(im, gx + 2, 8, ch_hi)
    return im


def _make_vt_sign_gaslamp_1x2() -> Image.Image:
    im = Image.new("RGBA", (16, 32), TRANSPARENT)
    kr_out, kr_mid, kr_hi = rc("kuro", 0), rc("kuro", 3), rc("kuro", 6)
    ch_lo, ch_mid, ch_hi = rc("cha", 2), rc("cha", 5), rc("cha", 6)
    md_mid, md_hi = rc("midori", 4), rc("midori", 6)
    gl_mid, gl_hi = rc("glass", 3), rc("glass", 5)

    # Left wall mounting plate & scroll iron arm (x=1..12, y=4..27) — 1 connected component!
    _fill(im, 1, 6, 3, 25, kr_out)
    _fill(im, 2, 7, 3, 24, kr_mid)
    # Horizontal cantilevered iron arm at y=11..13 + diagonal scroll brace
    _fill(im, 3, 11, 13, 13, kr_out)
    _fill(im, 3, 11, 12, 12, kr_hi)
    _fill(im, 3, 14, 7, 16, kr_out)
    _fill(im, 5, 13, 9, 15, kr_mid)

    # Hexagonal Victorian glass gaslamp perched above arm (x=7..14, y=2..11)
    _fill(im, 9, 2, 12, 4, md_mid)
    _set(im, 10, 2, md_hi)
    _fill(im, 7, 4, 14, 5, kr_out)
    _fill(im, 8, 5, 13, 10, kr_out)
    _fill(im, 9, 5, 12, 10, gl_mid)
    _set(im, 9, 6, gl_hi)
    # Sparing warm gas flame core inside lantern glass pane
    _fill(im, 10, 7, 12, 9, rc("orange", 4))
    _set(im, 10, 8, rc("orange", 5))
    _fill(im, 8, 10, 13, 11, ch_mid)

    # Hanging antique-bronze guild crest shield suspended below iron arm (x=6..13, y=13..25)
    _fill(im, 7, 13, 8, 15, kr_out)
    _fill(im, 11, 13, 12, 15, kr_out)
    _fill(im, 6, 15, 13, 23, kr_out)
    _fill(im, 7, 16, 12, 22, ch_mid)
    _fill(im, 7, 16, 12, 17, ch_hi)
    _fill(im, 8, 18, 11, 20, ch_lo)
    _set(im, 9, 19, rc("coolwhite", 5))
    _fill(im, 8, 23, 11, 25, kr_out)
    _set(im, 9, 23, ch_mid)
    return im


def _make_vt_sign_clockgear_1x1() -> Image.Image:
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    kr_out, kr_mid = rc("kuro", 0), rc("kuro", 3)
    ch_lo, ch_mid, ch_hi = rc("cha", 2), rc("cha", 5), rc("cha", 6)
    cw_mid, cw_hi = rc("coolwhite", 3), rc("coolwhite", 5)

    # Outer bronze cogwheel teeth + iron backing ring
    _fill(im, 4, 2, 12, 14, kr_out)
    _fill(im, 2, 4, 14, 12, kr_out)
    for tx, ty in ((7, 1), (8, 1), (7, 14), (8, 14), (1, 7), (1, 8), (14, 7), (14, 8), (3, 3), (12, 3), (3, 12), (12, 12)):
        _set(im, tx, ty, ch_mid)
    _fill(im, 4, 3, 12, 13, ch_mid)
    _fill(im, 3, 4, 13, 12, ch_mid)
    _fill(im, 4, 3, 11, 4, ch_hi)
    _fill(im, 3, 4, 4, 11, ch_hi)
    # Inner enameled cool-white clock face with iron hands
    _fill(im, 5, 5, 11, 11, cw_hi)
    _fill(im, 5, 10, 11, 11, cw_mid)
    _fill(im, 7, 5, 8, 9, kr_out)   # minute hand (12 o'clock)
    _fill(im, 7, 8, 10, 9, kr_mid)  # hour hand (3 o'clock)
    _set(im, 7, 8, ch_lo)
    return im


def _make_vt_prop_chimney_brick() -> Image.Image:
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    br_out, br_lo, br_mid, br_hi = rc("brick", 0), rc("brick", 2), rc("brick", 4), rc("brick", 5)
    st_mid, st_hi = rc("stone", 4), rc("stone", 6)
    ch_mid, ch_hi = rc("cha", 4), rc("cha", 6)
    kr_out, kr_lo = rc("kuro", 0), rc("kuro", 1)

    # Twin octagonal terracotta chimney pots on top (x=4..7 and x=9..12, y=1..5)
    for px0 in (4, 9):
        _fill(im, px0, 1, px0 + 3, 5, kr_out)
        _fill(im, px0 + 1, 2, px0 + 2, 5, ch_mid)
        _set(im, px0, 2, ch_hi)
        _set(im, px0 + 1, 1, kr_lo)  # flue opening

    # Stone corbel crown (y=5..7)
    _fill(im, 2, 5, 14, 7, br_out)
    _fill(im, 3, 5, 13, 6, st_hi)
    _fill(im, 3, 6, 13, 7, st_mid)

    # Grounded 3/4 brick chimney shaft + base flashing (y=7..15)
    _fill(im, 3, 7, 13, 15, br_out)
    _fill(im, 4, 7, 12, 14, br_mid)
    _fill(im, 4, 7, 6, 14, br_hi)  # top-left lit face
    for by in (9, 11, 13):
        _fill(im, 4, by, 12, by + 1, br_lo)
    _fill(im, 2, 14, 14, 15, kr_out)
    return im


def _make_vt_prop_dormer_1x1() -> Image.Image:
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    kw_out, kw_lo, kw_mid, kw_hi = rc("kawara", 0), rc("kawara", 2), rc("kawara", 4), rc("kawara", 6)
    ch_mid, ch_hi = rc("cha", 4), rc("cha", 6)
    gl_dk, gl_mid, gl_hi = rc("glass", 1), rc("glass", 3), rc("glass", 6)

    # Stepped 3/4 pitched charcoal-slate dormer gable hood (y=1..7)
    _fill(im, 6, 1, 10, 3, kw_out)
    _set(im, 7, 1, ch_hi)  # bronze gable finial
    _fill(im, 4, 3, 12, 5, kw_out)
    _fill(im, 5, 3, 11, 5, kw_hi)
    _fill(im, 2, 5, 14, 8, kw_out)
    _fill(im, 3, 5, 8, 7, kw_hi)
    _fill(im, 8, 5, 13, 7, kw_mid)

    # Dormer cheek walls & brass-framed casement window (y=7..15)
    _fill(im, 3, 7, 13, 15, kw_out)
    _fill(im, 4, 7, 12, 14, kw_lo)
    _fill(im, 5, 7, 11, 13, ch_mid)
    _fill(im, 6, 8, 10, 12, gl_mid)
    _fill(im, 6, 8, 10, 9, gl_dk)
    _set(im, 6, 11, gl_hi)
    _fill(im, 2, 13, 14, 14, rc("stone", 5))
    _fill(im, 2, 14, 14, 15, kw_out)
    return im


def _make_vt_prop_skylight_2x1() -> Image.Image:
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    kr_out, kr_mid = rc("kuro", 0), rc("kuro", 3)
    md_lo, md_mid, md_hi = rc("midori", 2), rc("midori", 4), rc("midori", 6)
    gl_dk, gl_mid, gl_hi, gl_spec = rc("glass", 1), rc("glass", 3), rc("glass", 5), rc("glass", 6)
    ch_hi = rc("cha", 6)

    # Grounded 3/4 conservatory skylight curb & verdigris ridge spine (x=2..30, y=2..15)
    _fill(im, 2, 3, 30, 15, kr_out)
    # Raised verdigris ridge cap at y=2..5
    _fill(im, 3, 2, 29, 5, kr_out)
    _fill(im, 4, 3, 28, 4, md_hi)
    _set(im, 4, 2, ch_hi)
    _set(im, 27, 2, ch_hi)
    # Sloped upper & front glass panes divided by wrought-iron & verdigris ribs
    _fill(im, 3, 5, 29, 12, gl_mid)
    _fill(im, 3, 5, 29, 6, gl_hi)
    _fill(im, 3, 10, 29, 12, gl_dk)
    for rx in range(7, 28, 5):
        _fill(im, rx, 4, rx + 1, 12, kr_out)
        _fill(im, rx + 1, 5, rx + 2, 12, md_mid)
    for gx in (5, 10, 15, 20, 25):
        _set(im, gx, 8, gl_spec)
        _set(im, gx + 1, 7, gl_spec)
    # Grounded stone/verdigris base curb (y=12..14)
    _fill(im, 3, 12, 29, 13, md_lo)
    _fill(im, 3, 13, 29, 14, kr_mid)
    return im


def _make_vt_prop_cupola_1x2() -> Image.Image:
    im = Image.new("RGBA", (16, 32), TRANSPARENT)
    md_out, md_lo, md_mid, md_hi = rc("midori", 0), rc("midori", 2), rc("midori", 4), rc("midori", 6)
    tl_hi = rc("teal", 5)
    kw_out, kw_lo, kw_mid, kw_hi = rc("kawara", 0), rc("kawara", 2), rc("kawara", 4), rc("kawara", 6)
    ch_mid, ch_hi = rc("cha", 4), rc("cha", 6)

    # Antique-bronze lightning finial spire (x=7..9, y=1..7)
    _fill(im, 7, 1, 9, 7, md_out)
    _fill(im, 7, 2, 8, 7, ch_hi)
    _fill(im, 6, 5, 10, 6, ch_mid)

    # Oxidized verdigris octagonal dome (y=7..16)
    _fill(im, 5, 7, 11, 9, md_out)
    _fill(im, 3, 9, 13, 15, md_out)
    _fill(im, 2, 14, 14, 16, md_out)
    _fill(im, 6, 8, 10, 9, md_hi)
    _fill(im, 4, 9, 8, 14, md_hi)
    _fill(im, 5, 10, 7, 13, tl_hi)
    _fill(im, 8, 9, 12, 14, md_mid)
    _fill(im, 10, 10, 12, 14, md_lo)
    _fill(im, 3, 14, 13, 15, ch_mid)  # bronze cornice ring

    # Louvered charcoal-slate belfry drum (y=16..26) + grounded curb plinth (y=26..31)
    _fill(im, 3, 16, 13, 27, kw_out)
    _fill(im, 4, 16, 12, 26, kw_mid)
    _fill(im, 4, 16, 6, 26, kw_hi)
    for ly in range(18, 25, 2):
        _fill(im, 6, ly, 10, ly + 1, kw_out)
    _fill(im, 2, 26, 14, 31, kw_out)
    _fill(im, 3, 27, 13, 28, rc("stone", 5))
    _fill(im, 3, 28, 13, 30, kw_lo)
    return im


# ===========================================================================
# DISTRICT 2: BOILER INDUSTRIAL (`boiler_industrial`, prefix `sp_bi_`, 42 parts)
# ===========================================================================


def _build_boiler_industrial() -> dict[str, tuple[Image.Image, str, str, str]]:
    """Return {part_id: (image, role, category, description)} for `boiler_industrial`."""
    out: dict[str, tuple[Image.Image, str, str, str]] = {}

    # --- 1. Riveted Iron & Oxidized Verdigris Parapet Roof Deck (10 parts) ---
    deck = make_parapet_deck_9slice(
        "tarmac", "midori", deck_style="metal", parapet_thick=3, trim_ramp="teal",
    )
    kr_out, kr_lo, kr_hi = rc("kuro", 0), rc("kuro", 2), rc("kuro", 6)
    st_lo, st_mid, st_hi = rc("steel", 2), rc("steel", 4), rc("steel", 6)
    md_lo, md_mid = rc("midori", 2), rc("midori", 4)
    ch_mid, ch_hi = rc("cha", 4), rc("cha", 6)

    # Add riveted iron plate seams & corner cast-iron gussets to deck tiles
    for k, im in deck.items():
        if k in ("cA", "cB"):
            _fill(im, 0, 7, 16, 8, kr_lo)
            for rx in (2, 6, 10, 14):
                _set(im, rx, 6, st_hi)
                _set(im, rx, 9, st_lo)
        if k in ("n", "s"):
            y_riv = 1 if k == "n" else 13
            for rx in (3, 7, 11, 15):
                _set(im, rx, y_riv, md_lo)
        if k in ("nw", "ne", "sw", "se"):
            gx0 = 1 if "w" in k else 12
            gy0 = 1 if "n" in k else 12
            _fill(im, gx0, gy0, gx0 + 3, gy0 + 3, st_mid)
            _set(im, gx0 + 1, gy0 + 1, ch_hi)

    # Raised circular riveted boiler access hatch on cB
    _fill(deck["cB"], 4, 4, 12, 12, kr_out)
    _fill(deck["cB"], 5, 5, 11, 11, st_mid)
    _fill(deck["cB"], 5, 5, 10, 6, st_hi)
    _fill(deck["cB"], 7, 7, 9, 9, ch_mid)
    _set(deck["cB"], 7, 7, ch_hi)

    for k, im in deck.items():
        out[f"sp_bi_deck_iron_{k}"] = (
            im,
            "structural",
            "deck",
            "Riveted dark-iron factory flat roof deck with oxidized verdigris copper parapet",
        )

    # --- 2. Two Distinct Wall Material Sets (7 x 2 = 14 parts) ---
    # 2a. Heavy riveted dark cast-iron & steel plate wall
    iron_w = make_wall_set("kuro", "steel", texture="concrete_panel", plinth_ramp="kuro")
    for k, im in iron_w.items():
        is_gf = k.startswith("gf_")
        y_max = 11 if is_gf else 15
        x0 = 2 if k.endswith("l") else 0
        x1 = 14 if k.endswith("r") else 16
        # Rivet dots along top/side steel plate seams
        for rx in range(x0 + 2, x1 - 1, 3):
            _set(im, rx, 2, st_hi)
            if not is_gf:
                _set(im, rx, 13, kr_lo)
        for ry in range(3, y_max - 1, 3):
            if x0 + 1 < x1:
                _set(im, x0 + 1, ry, st_hi)
        if is_gf:
            _fill(im, x0, 11, x1, 12, st_mid)
            for bx in range(x0 + 2, x1 - 1, 4):
                _set(im, bx, 13, st_hi)
    # Bronze steam-conduit flange boss on mB
    _fill(iron_w["mB"], 5, 5, 11, 10, kr_out)
    _fill(iron_w["mB"], 6, 6, 10, 9, md_mid)
    _fill(iron_w["mB"], 7, 7, 9, 8, ch_hi)
    for k, im in iron_w.items():
        out[f"sp_bi_wall_iron_{k}"] = (
            im,
            "structural",
            "wall",
            "Riveted dark cast-iron & steel boiler-house plate wall",
        )

    # 2b. Soot-darkened industrial kiln brick wall with iron tie-plates & basalt plinth
    soot_w = make_wall_set("brick", "ibushi", texture="brick", plinth_ramp="kuro")
    for k, im in soot_w.items():
        is_gf = k.startswith("gf_")
        x0 = 2 if k.endswith("l") else 0
        x1 = 14 if k.endswith("r") else 16
        # Dark soot patina band beneath upper cornice + iron mortar darkening
        _fill(im, x0, 1, x1, 3, rc("kuro", 2))
        for sy in range(4, 11 if is_gf else 14, 4):
            for sx in range(x0 + (sy % 3), x1, 5):
                _set(im, sx, sy, rc("ibushi", 2))
        if k.endswith("l"):
            _fill(im, 1, 0, 2, 11 if is_gf else 15, rc("kuro", 4))
        elif k.endswith("r"):
            _fill(im, 14, 0, 15, 11 if is_gf else 15, rc("kuro", 1))
    # Cast-iron star tie-rod washer on mB
    _fill(soot_w["mB"], 6, 6, 10, 10, kr_out)
    _fill(soot_w["mB"], 7, 5, 9, 11, st_mid)
    _fill(soot_w["mB"], 5, 7, 11, 9, st_mid)
    _set(soot_w["mB"], 7, 7, ch_hi)
    for k, im in soot_w.items():
        out[f"sp_bi_wall_sootbrick_{k}"] = (
            im,
            "structural",
            "wall",
            "Soot-stained industrial kiln brick wall with cast-iron tie plates",
        )

    # --- 3. Windows (5 parts) ---
    out["sp_bi_win_factory"] = (
        _make_bi_win_factory(lit=False),
        "window",
        "window",
        "Multi-pane steel-grid industrial factory casement window",
    )
    out["sp_bi_win_furnace_lit"] = (
        _make_bi_win_factory(lit=True),
        "window",
        "window",
        "Foundry multi-pane iron window with deep furnace ember glow",
    )
    out["sp_bi_win_clerestory_2x1"] = (
        _make_bi_win_clerestory_2x1(),
        "window",
        "window",
        "Riveted steel & wire-glass factory clerestory ribbon window 2x1",
    )
    out["sp_bi_win_louver"] = (
        _make_bi_win_louver(),
        "window",
        "window",
        "Cast-iron & oxidized verdigris boiler exhaust louver shutter",
    )
    out["sp_bi_win_sightglass"] = (
        _make_bi_win_sightglass(),
        "window",
        "window",
        "Bolted antique-bronze circular boiler sight-glass inspection port",
    )

    # --- 4. Ground-Floor Portals / Doors (4 parts) ---
    out["sp_bi_door_foundry_2x2"] = (
        _make_bi_door_foundry_2x2(),
        "door_cavity",
        "door",
        "Riveted dark-iron foundry double blast-door with furnace grate transom 2x2",
    )
    out["sp_bi_door_furnace_1x2"] = (
        _make_bi_door_furnace_1x2(),
        "door_cavity",
        "door",
        "Heavy riveted boiler-room bulkhead iron door with bronze valve wheel 1x2",
    )
    out["sp_bi_door_shutter_2x1"] = (
        _make_bi_door_shutter_2x1(),
        "door_cavity",
        "door",
        "Corrugated dark-steel freight shutter under verdigris drum hood 2x1",
    )
    out["sp_bi_door_bulkhead_1x1"] = (
        _make_bi_door_bulkhead_1x1(),
        "door_cavity",
        "door",
        "Compact riveted steel & antique-bronze maintenance hatch door 1x1",
    )

    # --- 5. Awnings / Canopies (2 parts) ---
    out["sp_bi_awning_verdigris_2x1"] = (
        _make_bi_awning_verdigris_2x1(),
        "prop_addon",
        "awning",
        "Corrugated oxidized verdigris copper loading-bay canopy on iron brackets 2x1",
    )
    out["sp_bi_awning_ironhood_2x1"] = (
        _make_bi_awning_ironhood_2x1(),
        "prop_addon",
        "awning",
        "Riveted dark-steel & antique-bronze industrial exhaust hood canopy 2x1",
    )

    # --- 6. Industrial Signs / Gauges / Lamps (3 parts) ---
    out["sp_bi_sign_gears_2x1"] = (
        _make_bi_sign_gears_2x1(),
        "prop_addon",
        "sign",
        "Riveted iron foundry fascia mounted with twin interlocking bronze cogwheels 2x1",
    )
    out["sp_bi_sign_gauges_1x1"] = (
        _make_bi_sign_gauges_1x1(),
        "prop_addon",
        "sign",
        "Wall-mounted antique-bronze steam manifold & twin pressure-gauge dials 1x1",
    )
    out["sp_bi_sign_cagelamp_1x1"] = (
        _make_bi_sign_cagelamp_1x1(),
        "prop_addon",
        "sign",
        "Industrial iron wire-caged bulkhead lamp on cast-iron bracket 1x1",
    )

    # --- 7. Grounded Rooftop Smokestacks / Pipes / Gauge Units (4 parts) ---
    out["sp_bi_prop_smokestack_1x2"] = (
        _make_bi_prop_smokestack_1x2(),
        "prop_addon",
        "prop",
        "Grounded riveted black-iron & soot-brick boiler smokestack with bronze rings 1x2",
    )
    out["sp_bi_prop_steampipes_2x1"] = (
        _make_bi_prop_steampipes_2x1(),
        "prop_addon",
        "prop",
        "Grounded antique-bronze & steel twin steam-pipe vent manifold 2x1",
    )
    out["sp_bi_prop_gauge_unit_1x1"] = (
        _make_bi_prop_gauge_unit_1x1(),
        "prop_addon",
        "prop",
        "Grounded pressurized verdigris boiler drum & pressure-gauge stand 1x1",
    )
    out["sp_bi_prop_verdigris_monitor_2x1"] = (
        _make_bi_prop_verdigris_monitor_2x1(),
        "prop_addon",
        "prop",
        "Grounded oxidized verdigris copper vaulted boiler-roof monitor hood 2x1",
    )

    return out


def _make_bi_win_factory(*, lit: bool) -> Image.Image:
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    kr_out, kr_lo, kr_mid = rc("kuro", 0), rc("kuro", 2), rc("kuro", 4)
    st_mid, st_hi = rc("steel", 4), rc("steel", 6)

    # Riveted steel lintel & outer frame (x=2..14, y=1..14)
    _fill(im, 2, 1, 14, 3, kr_out)
    _fill(im, 3, 1, 13, 2, st_hi)
    _fill(im, 2, 3, 14, 13, kr_out)
    if not lit:
        gl_dk, gl_mid, gl_hi = rc("glass", 1), rc("glass", 3), rc("glass", 5)
        _fill(im, 3, 3, 13, 12, gl_mid)
        _fill(im, 3, 3, 13, 5, gl_dk)
        _set(im, 4, 10, gl_hi)
        _set(im, 8, 7, gl_hi)
        _set(im, 11, 4, gl_hi)
    else:
        # Deep foundry ember glow (antique cha + sparing lower orange furnace core)
        _fill(im, 3, 3, 13, 12, rc("cha", 3))
        _fill(im, 3, 3, 13, 5, rc("cha", 1))
        _fill(im, 4, 7, 12, 12, rc("cha", 5))
        _fill(im, 4, 9, 12, 12, rc("orange", 3))
        _set(im, 5, 10, rc("orange", 4))
        _set(im, 10, 10, rc("orange", 4))
    # 3x3 heavy steel factory grid mullions
    for mx in (6, 9):
        _fill(im, mx, 3, mx + 1, 12, kr_lo)
    for my in (6, 9):
        _fill(im, 3, my, 13, my + 1, kr_mid)
    # Heavy steel sill
    _fill(im, 1, 12, 15, 13, st_mid)
    _fill(im, 1, 13, 15, 14, kr_out)
    return im


def _make_bi_win_clerestory_2x1() -> Image.Image:
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    kr_out, kr_lo = rc("kuro", 0), rc("kuro", 2)
    st_mid, st_hi = rc("steel", 4), rc("steel", 6)
    md_mid, md_hi = rc("midori", 4), rc("midori", 6)
    gl_dk, gl_mid, gl_hi = rc("glass", 1), rc("glass", 3), rc("glass", 6)

    # Oxidized verdigris drip flashing + riveted steel ribbon frame (x=1..31, y=2..14)
    _fill(im, 1, 2, 31, 4, kr_out)
    _fill(im, 2, 2, 30, 3, md_hi)
    _fill(im, 2, 3, 30, 4, md_mid)
    _fill(im, 1, 4, 31, 13, kr_out)
    _fill(im, 2, 5, 30, 12, gl_mid)
    _fill(im, 2, 5, 30, 6, gl_dk)
    for mx in range(6, 28, 4):
        _fill(im, mx, 4, mx + 1, 12, kr_lo)
    _fill(im, 15, 4, 17, 13, st_mid)  # central heavy I-mullion
    for gx in (4, 12, 20, 27):
        _set(im, gx, 9, gl_hi)
        _set(im, gx + 1, 8, gl_hi)
    _fill(im, 1, 12, 31, 13, st_hi)
    _fill(im, 1, 13, 31, 14, kr_out)
    return im


def _make_bi_win_louver() -> Image.Image:
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    kr_out, kr_lo, kr_mid = rc("kuro", 0), rc("kuro", 1), rc("kuro", 3)
    st_mid, st_hi = rc("steel", 4), rc("steel", 6)
    md_mid = rc("midori", 4)

    _fill(im, 2, 2, 14, 14, kr_out)
    _fill(im, 3, 2, 13, 3, md_mid)
    _fill(im, 3, 3, 13, 13, kr_mid)
    for y in range(4, 12, 2):
        _fill(im, 4, y, 12, y + 1, st_mid)
        _fill(im, 4, y + 1, 12, y + 2, kr_lo)
    _set(im, 3, 4, st_hi)
    _set(im, 12, 4, st_hi)
    _set(im, 3, 11, st_hi)
    _set(im, 12, 11, st_hi)
    _fill(im, 2, 13, 14, 14, st_hi)
    _fill(im, 2, 14, 14, 15, kr_out)
    return im


def _make_bi_win_sightglass() -> Image.Image:
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    kr_out = rc("kuro", 0)
    ch_lo, ch_mid, ch_hi = rc("cha", 2), rc("cha", 5), rc("cha", 6)
    tl_dk, tl_mid, tl_hi = rc("teal", 1), rc("teal", 3), rc("teal", 5)
    gl_spec = rc("glass", 6)

    # Bolted bronze circular flange + right-side gauge conduit stub
    _fill(im, 12, 7, 15, 10, kr_out)
    _fill(im, 12, 8, 14, 9, ch_mid)
    _fill(im, 4, 2, 12, 14, kr_out)
    _fill(im, 2, 4, 14, 12, kr_out)
    _fill(im, 3, 3, 13, 13, kr_out)
    _fill(im, 4, 3, 12, 13, ch_mid)
    _fill(im, 3, 4, 13, 12, ch_mid)
    for rx, ry in ((5, 3), (10, 3), (3, 6), (12, 6), (5, 12), (10, 12)):
        _set(im, rx, ry, ch_hi)
    # Pressurized cool verdigris-tinted glass sight core
    _fill(im, 5, 5, 11, 11, tl_mid)
    _fill(im, 5, 5, 11, 7, tl_dk)
    _fill(im, 5, 9, 11, 10, ch_lo)  # water-level gauge meniscus line
    _set(im, 6, 7, tl_hi)
    _set(im, 7, 6, gl_spec)
    return im


def _make_bi_door_foundry_2x2() -> Image.Image:
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    kr_out, kr_lo, kr_mid = rc("kuro", 0), rc("kuro", 2), rc("kuro", 4)
    st_lo, st_mid, st_hi = rc("steel", 2), rc("steel", 4), rc("steel", 6)
    md_out, md_mid, md_hi = rc("midori", 0), rc("midori", 4), rc("midori", 6)
    ch_mid, ch_hi = rc("cha", 5), rc("cha", 6)

    # Oxidized verdigris & riveted I-beam header gantry (y=1..6)
    _fill(im, 1, 1, 31, 2, md_out)
    _fill(im, 1, 2, 31, 4, md_mid)
    _fill(im, 2, 2, 30, 3, md_hi)
    _fill(im, 1, 4, 31, 6, kr_out)
    for rx in range(3, 30, 4):
        _set(im, rx, 5, st_hi)

    # Heavy riveted steel door jambs (x=2..30, y=6..30)
    _fill(im, 2, 6, 30, 30, kr_out)
    _fill(im, 3, 6, 5, 30, st_mid)
    _fill(im, 27, 6, 29, 30, st_lo)

    # Grated furnace firebox fanlight (y=6..11) — subtle ember glow behind iron bars
    _fill(im, 5, 6, 27, 11, rc("cha", 2))
    _fill(im, 7, 8, 25, 10, rc("orange", 3))
    for gx in range(6, 27, 3):
        _fill(im, gx, 6, gx + 1, 11, kr_out)
    _fill(im, 5, 11, 27, 12, kr_out)

    # Twin heavy sliding iron blast-door leaves (x=5..27, y=12..29)
    _fill(im, 5, 12, 27, 29, kr_mid)
    _fill(im, 15, 12, 17, 29, kr_out)
    for lx0, lx1 in ((6, 15), (17, 26)):
        _fill(im, lx0, 13, lx1, 28, st_lo)
        _fill(im, lx0, 13, lx1, 14, st_hi)
        _fill(im, lx0, 20, lx1, 22, kr_lo)
        # Diagonal iron stiffener strap
        for d in range(7):
            _set(im, lx0 + 1 + d, 14 + d, st_mid)
            _set(im, lx0 + 1 + d, 22 + min(d, 5), st_mid)
    # Twin antique-bronze locking handwheels
    for wx in (11, 18):
        _fill(im, wx, 19, wx + 3, 22, ch_mid)
        _set(im, wx + 1, 20, kr_out)
        _set(im, wx, 19, ch_hi)

    # Flush steel tread-plate threshold (y=29..31)
    _fill(im, 1, 29, 31, 30, st_hi)
    _fill(im, 1, 30, 31, 31, st_mid)
    _fill(im, 1, 31, 31, 32, kr_out)
    return im


def _make_bi_door_furnace_1x2() -> Image.Image:
    im = Image.new("RGBA", (16, 32), TRANSPARENT)
    kr_out, kr_lo, kr_mid = rc("kuro", 0), rc("kuro", 2), rc("kuro", 4)
    st_lo, st_mid, st_hi = rc("steel", 2), rc("steel", 4), rc("steel", 6)
    ch_mid, ch_hi = rc("cha", 5), rc("cha", 6)

    # Heavy bolted steel architrave (x=2..14, y=1..30)
    _fill(im, 1, 1, 15, 4, kr_out)
    _fill(im, 2, 2, 14, 3, st_hi)
    _fill(im, 2, 4, 14, 30, kr_out)
    _fill(im, 3, 4, 4, 30, st_mid)
    _fill(im, 12, 4, 13, 30, st_lo)

    # Bulkhead iron door leaf (x=4..12, y=5..29)
    _fill(im, 4, 5, 12, 29, kr_mid)
    _fill(im, 5, 6, 11, 12, kr_out)
    # Armored furnace peep-slit (y=8..10)
    _fill(im, 6, 8, 10, 10, rc("cha", 3))
    _set(im, 7, 9, rc("orange", 4))
    _set(im, 8, 9, rc("orange", 4))
    # Lower riveted plate + circular bronze valve wheel latch
    _fill(im, 5, 14, 11, 28, kr_lo)
    _fill(im, 7, 17, 10, 20, ch_mid)
    _set(im, 8, 18, kr_out)
    _set(im, 7, 17, ch_hi)
    for ry in (15, 22, 26):
        _set(im, 5, ry, st_hi)
        _set(im, 10, ry, st_mid)

    # Flush iron threshold (y=29..31)
    _fill(im, 1, 29, 15, 30, st_hi)
    _fill(im, 1, 30, 15, 31, st_lo)
    _fill(im, 1, 31, 15, 32, kr_out)
    return im


def _make_bi_door_shutter_2x1() -> Image.Image:
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    kr_out, kr_lo = rc("kuro", 0), rc("kuro", 2)
    st_lo, st_mid, st_hi = rc("steel", 2), rc("steel", 4), rc("steel", 6)
    md_out, md_mid, md_hi = rc("midori", 0), rc("midori", 4), rc("midori", 6)
    ch_hi = rc("cha", 6)

    # Oxidized verdigris roller-drum hood (y=0..4)
    _fill(im, 1, 0, 31, 4, md_out)
    _fill(im, 2, 1, 30, 3, md_mid)
    _fill(im, 2, 1, 30, 2, md_hi)
    # Steel jambs & corrugated dark-iron shutter slats (y=4..14)
    _fill(im, 2, 4, 30, 15, kr_out)
    _fill(im, 3, 4, 4, 14, st_mid)
    _fill(im, 28, 4, 29, 14, st_lo)
    for y in range(4, 13):
        _fill(im, 4, y, 28, y + 1, st_mid if y % 2 == 0 else kr_lo)
    # Bronze central lift-handle bar
    _fill(im, 13, 12, 19, 14, kr_out)
    _fill(im, 14, 12, 18, 13, ch_hi)
    # Flush iron sill
    _fill(im, 1, 14, 31, 15, st_hi)
    _fill(im, 1, 15, 31, 16, kr_out)
    return im


def _make_bi_door_bulkhead_1x1() -> Image.Image:
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    kr_out, kr_lo, kr_mid = rc("kuro", 0), rc("kuro", 2), rc("kuro", 4)
    st_mid, st_hi = rc("steel", 4), rc("steel", 6)
    ch_mid, ch_hi = rc("cha", 5), rc("cha", 6)

    _fill(im, 2, 1, 14, 15, kr_out)
    _fill(im, 3, 2, 13, 3, st_hi)
    _fill(im, 3, 3, 13, 14, kr_mid)
    _fill(im, 4, 4, 12, 13, kr_lo)
    for rx, ry in ((4, 4), (11, 4), (4, 12), (11, 12)):
        _set(im, rx, ry, st_hi)
    # Bronze dog-latch wheel
    _fill(im, 8, 7, 11, 10, ch_mid)
    _set(im, 9, 8, kr_out)
    _set(im, 8, 7, ch_hi)
    _fill(im, 1, 14, 15, 15, st_mid)
    _fill(im, 1, 15, 15, 16, kr_out)
    return im


def _make_bi_awning_verdigris_2x1() -> Image.Image:
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    kr_out, kr_mid = rc("kuro", 0), rc("kuro", 3)
    st_hi = rc("steel", 6)
    md_out, md_lo, md_mid, md_hi = rc("midori", 0), rc("midori", 2), rc("midori", 4), rc("midori", 6)
    tl_mid = rc("teal", 3)

    # Iron tie-rod chains anchored at top corners (y=2..5) connected to canopy
    _fill(im, 3, 2, 5, 5, kr_out)
    _set(im, 3, 2, st_hi)
    _fill(im, 27, 2, 29, 5, kr_out)
    _set(im, 28, 2, st_hi)

    # Corrugated oxidized verdigris copper sloped canopy (y=4..12)
    _fill(im, 1, 4, 31, 12, md_out)
    for x in range(2, 30):
        rib = x % 3
        top_c = md_hi if rib == 1 else (tl_mid if rib == 2 else md_mid)
        mid_c = md_mid if rib == 1 else md_lo
        _fill(im, x, 5, x + 1, 7, top_c)
        _fill(im, x, 7, x + 1, 11, mid_c)
    # Riveted dark-iron front fascia lip & side gussets
    _fill(im, 1, 11, 31, 13, kr_out)
    for rx in range(3, 30, 5):
        _set(im, rx, 11, st_hi)
    _fill(im, 2, 13, 5, 15, kr_mid)
    _fill(im, 27, 13, 30, 15, kr_mid)
    return im


def _make_bi_awning_ironhood_2x1() -> Image.Image:
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    kr_out, kr_lo, kr_mid = rc("kuro", 0), rc("kuro", 2), rc("kuro", 4)
    st_mid, st_hi = rc("steel", 4), rc("steel", 6)
    ch_mid, ch_hi = rc("cha", 4), rc("cha", 6)

    # Heavy riveted steel exhaust-hood canopy with antique-bronze trim bands
    _fill(im, 1, 3, 31, 13, kr_out)
    _fill(im, 2, 4, 30, 6, st_hi)
    _fill(im, 2, 6, 30, 10, kr_mid)
    for bx in (8, 15, 23):
        _fill(im, bx, 4, bx + 2, 11, ch_mid)
        _set(im, bx, 4, ch_hi)
    _fill(im, 2, 10, 30, 12, kr_lo)
    for rx in range(4, 29, 4):
        _set(im, rx, 11, st_mid)
    _fill(im, 3, 13, 29, 14, kr_lo)
    return im


def _make_bi_sign_gears_2x1() -> Image.Image:
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    kr_out, kr_lo, kr_mid = rc("kuro", 0), rc("kuro", 2), rc("kuro", 4)
    st_mid, st_hi = rc("steel", 4), rc("steel", 6)
    ch_lo, ch_mid, ch_hi = rc("cha", 3), rc("cha", 5), rc("cha", 6)
    md_hi = rc("midori", 6)

    # Riveted dark-iron foundry signboard (x=1..31, y=3..13)
    _fill(im, 1, 3, 31, 13, kr_out)
    _fill(im, 2, 4, 30, 12, kr_lo)
    _fill(im, 2, 4, 30, 5, st_mid)
    # Left large antique-bronze cogwheel + interlocking steel secondary gear (x=4..15, y=2..14)
    _fill(im, 5, 2, 11, 14, kr_out)
    _fill(im, 3, 5, 13, 11, kr_out)
    _fill(im, 5, 4, 11, 12, ch_mid)
    _fill(im, 4, 5, 12, 11, ch_mid)
    _set(im, 6, 4, ch_hi)
    _set(im, 5, 5, ch_hi)
    _fill(im, 7, 7, 9, 9, kr_out)
    # Interlocking smaller steel gear at x=12..17, y=6..11
    _fill(im, 12, 6, 17, 11, st_mid)
    _set(im, 13, 6, st_hi)
    _set(im, 14, 8, kr_out)
    # Right stenciled brass/verdigris industrial plate bars
    _fill(im, 19, 6, 28, 8, ch_hi)
    _fill(im, 19, 9, 25, 10, md_hi)
    _fill(im, 26, 9, 28, 10, ch_lo)
    _ = kr_mid
    return im


def _make_bi_sign_gauges_1x1() -> Image.Image:
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    kr_out = rc("kuro", 0)
    ch_lo, ch_mid, ch_hi = rc("cha", 3), rc("cha", 5), rc("cha", 6)
    cw_hi = rc("coolwhite", 5)
    ak_hi = rc("aka", 4)

    # Iron backing plate & bronze manifold pipe connecting twin pressure dials
    _fill(im, 1, 3, 15, 13, kr_out)
    _fill(im, 2, 10, 14, 12, ch_mid)
    _fill(im, 2, 10, 14, 11, ch_hi)
    # Twin circular pressure-gauge dials (left x=2..7, right x=9..14, y=4..10)
    for gx in (2, 9):
        _fill(im, gx, 4, gx + 5, 9, ch_mid)
        _set(im, gx, 4, ch_hi)
        _fill(im, gx + 1, 5, gx + 4, 8, cw_hi)
        _set(im, gx + 2, 6, ak_hi)
        _set(im, gx + 3, 5, kr_out)
    _fill(im, 7, 11, 9, 14, ch_lo)
    return im


def _make_bi_sign_cagelamp_1x1() -> Image.Image:
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    kr_out, kr_mid = rc("kuro", 0), rc("kuro", 4)
    st_mid, st_hi = rc("steel", 4), rc("steel", 6)
    ch_mid = rc("cha", 5)

    # Heavy cast-iron wall flange & gooseneck hood
    _fill(im, 5, 2, 11, 5, kr_out)
    _fill(im, 6, 3, 10, 4, st_hi)
    _fill(im, 4, 5, 12, 6, ch_mid)
    # Wire-caged bulkhead glass globe (y=6..13)
    _fill(im, 4, 6, 12, 13, kr_out)
    _fill(im, 5, 6, 11, 12, rc("glass", 3))
    # Sparing warm furnace-lamp core behind iron cage bars
    _fill(im, 6, 7, 10, 11, rc("orange", 4))
    _set(im, 7, 8, rc("orange", 5))
    # Protective iron cage cross-wires
    _fill(im, 7, 6, 9, 13, kr_mid)
    _fill(im, 4, 9, 12, 10, kr_mid)
    _set(im, 7, 9, st_mid)
    _fill(im, 6, 13, 10, 14, kr_out)
    return im


def _make_bi_prop_smokestack_1x2() -> Image.Image:
    im = Image.new("RGBA", (16, 32), TRANSPARENT)
    kr_out, kr_lo, kr_mid, kr_hi = rc("kuro", 0), rc("kuro", 1), rc("kuro", 3), rc("kuro", 5)
    st_mid, st_hi = rc("steel", 4), rc("steel", 6)
    ch_mid, ch_hi = rc("cha", 4), rc("cha", 6)
    br_lo, br_mid = rc("brick", 2), rc("brick", 3)

    # Flared cast-iron crown & dark flue rim (y=1..6)
    _fill(im, 3, 1, 13, 5, kr_out)
    _fill(im, 4, 2, 12, 4, st_mid)
    _fill(im, 5, 2, 11, 3, kr_lo)  # dark soot opening (not #000000!)
    _set(im, 4, 2, st_hi)

    # Tapered riveted dark-iron cylinder shaft with antique-bronze tension rings (y=5..23)
    _fill(im, 4, 5, 12, 23, kr_out)
    _fill(im, 5, 5, 7, 23, kr_hi)
    _fill(im, 7, 5, 10, 23, kr_mid)
    _fill(im, 10, 5, 11, 23, kr_lo)
    for by in (8, 14, 20):
        _fill(im, 4, by, 12, by + 2, ch_mid)
        _set(im, 5, by, ch_hi)

    # Grounded soot-brick & bolted steel pedestal base (y=23..31)
    _fill(im, 2, 23, 14, 31, kr_out)
    _fill(im, 3, 23, 13, 25, st_hi)
    _fill(im, 3, 25, 13, 29, br_mid)
    _fill(im, 3, 27, 13, 28, br_lo)
    _fill(im, 2, 29, 14, 30, st_mid)
    return im


def _make_bi_prop_steampipes_2x1() -> Image.Image:
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    kr_out, kr_lo = rc("kuro", 0), rc("kuro", 2)
    st_mid, st_hi = rc("steel", 4), rc("steel", 6)
    ch_lo, ch_mid, ch_hi = rc("cha", 3), rc("cha", 5), rc("cha", 6)
    md_mid, md_hi = rc("midori", 4), rc("midori", 6)

    # Vertical pressure-relief risers at x=6..10 and x=22..26 (y=2..7)
    for vx in (6, 22):
        _fill(im, vx, 2, vx + 4, 7, kr_out)
        _fill(im, vx + 1, 3, vx + 3, 7, md_mid)
        _set(im, vx + 1, 3, md_hi)

    # Twin horizontal antique-bronze & steel steam manifold pipes (x=2..30, y=5..13)
    _fill(im, 2, 5, 30, 14, kr_out)
    # Upper antique-bronze high-pressure pipe (y=6..9)
    _fill(im, 3, 6, 29, 7, ch_hi)
    _fill(im, 3, 7, 29, 9, ch_mid)
    # Lower steel return pipe (y=10..13)
    _fill(im, 3, 10, 29, 11, st_hi)
    _fill(im, 3, 11, 29, 13, st_mid)
    # Bolted flange collars + grounded deck cradles (y=13..15)
    for fx in (5, 15, 25):
        _fill(im, fx, 5, fx + 2, 15, kr_out)
        _fill(im, fx, 6, fx + 1, 14, ch_lo)
    _fill(im, 3, 14, 29, 15, kr_lo)
    return im


def _make_bi_prop_gauge_unit_1x1() -> Image.Image:
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    kr_out, kr_mid = rc("kuro", 0), rc("kuro", 3)
    md_lo, md_mid, md_hi = rc("midori", 2), rc("midori", 4), rc("midori", 6)
    ch_mid, ch_hi = rc("cha", 5), rc("cha", 6)
    cw_hi = rc("coolwhite", 5)

    # Grounded pressurized verdigris accumulator tank + top dial gauge
    _fill(im, 5, 1, 11, 6, kr_out)
    _fill(im, 6, 2, 10, 5, cw_hi)
    _set(im, 8, 3, rc("aka", 4))
    _set(im, 5, 2, ch_hi)

    _fill(im, 3, 5, 13, 15, kr_out)
    _fill(im, 4, 6, 12, 8, md_hi)
    _fill(im, 4, 8, 12, 13, md_mid)
    _fill(im, 10, 8, 12, 13, md_lo)
    _fill(im, 4, 9, 12, 10, ch_mid)  # bronze girth strap
    _fill(im, 3, 13, 13, 14, kr_mid)
    return im


def _make_bi_prop_verdigris_monitor_2x1() -> Image.Image:
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    kr_out, kr_lo = rc("kuro", 0), rc("kuro", 2)
    md_out, md_lo, md_mid, md_hi = rc("midori", 0), rc("midori", 2), rc("midori", 4), rc("midori", 6)
    tl_hi = rc("teal", 5)
    ch_mid, ch_hi = rc("cha", 5), rc("cha", 6)

    # Vaulted oxidized verdigris copper boiler-roof clerestory monitor (x=2..30, y=2..15)
    _fill(im, 3, 2, 29, 4, md_out)
    _fill(im, 2, 4, 30, 15, kr_out)
    _fill(im, 4, 3, 28, 5, md_hi)
    _fill(im, 5, 3, 27, 4, tl_hi)
    _fill(im, 3, 5, 29, 9, md_mid)
    for sx in range(6, 28, 5):
        _fill(im, sx, 3, sx + 1, 9, md_lo)
    _fill(im, 3, 8, 29, 9, ch_mid)
    _set(im, 4, 8, ch_hi)
    # Clerestory louver/glass band + grounded iron curb (y=9..14)
    for wx in range(4, 28, 4):
        _fill(im, wx, 10, wx + 3, 13, rc("glass", 3))
    _fill(im, 3, 13, 29, 14, kr_lo)
    return im


# ===========================================================================
# DISTRICT 3: AIRSHIP DOCK (`airship_dock`, prefix `sp_ad_`, 42 parts)
# ===========================================================================


def _build_airship_dock() -> dict[str, tuple[Image.Image, str, str, str]]:
    """Return {part_id: (image, role, category, description)} for `airship_dock`."""
    out: dict[str, tuple[Image.Image, str, str, str]] = {}

    # --- 1. Verdigris & Charcoal-Slate Arched Hangar Roof Set (10 parts) ---
    hangar = make_sloped_roof_set("midori", "steel", pattern="mansard")
    kr_out, kr_mid = rc("kuro", 0), rc("kuro", 3)
    kw_lo, kw_mid = rc("kawara", 2), rc("kawara", 4)
    st_lo, st_mid, st_hi = rc("steel", 2), rc("steel", 4), rc("steel", 6)
    md_hi = rc("midori", 6)
    ch_mid, ch_hi = rc("cha", 5), rc("cha", 6)

    # Overlay riveted steel hangar arch-ribs (x=0..1 and x=8..9) + slate/verdigris alternation
    for k, im in hangar.items():
        is_ridge = k.startswith("ridge")
        is_eave = k.startswith("eave")
        y0 = 7 if is_ridge else 0
        y1 = 12 if is_eave else 16
        x_min = 3 if k.endswith("_l") else 0
        x_max = 13 if k.endswith("_r") else 16
        # Alternating charcoal-slate inlay strips alongside verdigris copper sheets
        for y in range(y0, y1):
            for x in range(x_min, x_max):
                if (x % 8) in (4, 5, 6):
                    _set(im, x, y, kw_lo if y % 4 == 3 else kw_mid)
        # Riveted steel arch-rib girders at x=7..8
        if x_min <= 7 and 8 < x_max:
            _fill(im, 7, y0, 8, y1, kr_out)
            _fill(im, 8, y0, 9, y1, st_mid)
            for ry in range(y0 + 1, y1, 3):
                _set(im, 8, ry, st_hi)
        if is_ridge:
            rx0 = 2 if k == "ridge_l" else 0
            rx1 = 14 if k == "ridge_r" else 16
            _fill(im, rx0, 4, rx1, 5, ch_mid)
            if rx0 + 3 < rx1:
                _set(im, rx0 + 3, 3, ch_hi)
                _set(im, min(rx1 - 3, 12), 3, md_hi)
        if is_eave:
            ex0 = 2 if k == "eave_l" else 0
            ex1 = 14 if k == "eave_r" else 16
            _fill(im, ex0, 12, ex1, 13, st_hi)
            _fill(im, ex0, 13, ex1, 15, st_lo)
            for bx in range(ex0 + 2, ex1 - 1, 4):
                _set(im, bx, 13, ch_hi)

    for k, im in hangar.items():
        out[f"sp_ad_roof_hangar_{k}"] = (
            im,
            "structural",
            "roof",
            "Verdigris copper & charcoal-slate arched airship hangar roof with steel ribs",
        )

    # --- 2. Two Distinct Wall Material Sets (7 x 2 = 14 parts) ---
    # 2a. Dark timber dockhouse planking with bolted iron corner straps
    timber_w = make_wall_set("darkwood", "wood", texture="wood_siding", plinth_ramp="stone")
    for k, im in timber_w.items():
        is_gf = k.startswith("gf_")
        y_max = 11 if is_gf else 15
        x0 = 2 if k.endswith("l") else 0
        x1 = 14 if k.endswith("r") else 16
        # Bolted horizontal iron strap band at top & bottom of wall course
        _fill(im, x0, 1, x1, 2, st_mid)
        for bx in range(x0 + 2, x1 - 1, 4):
            _set(im, bx, 1, st_hi)
        if k.endswith("l"):
            _fill(im, 1, 0, 3, y_max, kr_out)
            _fill(im, 1, 0, 2, y_max, st_mid)
        elif k.endswith("r"):
            _fill(im, 13, 0, 15, y_max, kr_out)
            _fill(im, 13, 0, 14, y_max, st_lo)
    # Iron gusset & antique-bronze mooring tie-ring on mB
    _fill(timber_w["mB"], 6, 5, 10, 10, kr_out)
    _fill(timber_w["mB"], 7, 6, 9, 9, st_mid)
    _set(timber_w["mB"], 7, 7, ch_hi)
    for k, im in timber_w.items():
        out[f"sp_ad_wall_timber_{k}"] = (
            im,
            "structural",
            "wall",
            "Dark-timber airship dockhouse planking reinforced with bolted iron straps",
        )

    # 2b. Riveted steel X-truss girder & charcoal-slate infill hangar wall
    truss_w = make_wall_set("kawara", "steel", texture="concrete_panel", plinth_ramp="concrete")
    for k, im in truss_w.items():
        is_gf = k.startswith("gf_")
        y_max = 11 if is_gf else 15
        x0 = 2 if k.endswith("l") else 0
        x1 = 14 if k.endswith("r") else 16
        # Outer steel box-girder frame
        _fill(im, x0, 0, x1, 2, st_mid)
        _fill(im, x0, 0, x1, 1, st_hi)
        # Diagonal riveted steel X-truss lattice across charcoal-slate bay
        for d in range(2, y_max - 1):
            tx1 = x0 + 1 + ((d - 2) * (x1 - x0 - 3)) // max(1, (y_max - 4))
            tx2 = x1 - 2 - ((d - 2) * (x1 - x0 - 3)) // max(1, (y_max - 4))
            _set(im, tx1, d, st_mid)
            _set(im, min(tx1 + 1, x1 - 1), d, kr_mid)
            _set(im, tx2, d, st_lo)
        if k == "mB":
            _fill(im, 6, 5, 10, 8, kr_out)
            _fill(im, 7, 6, 9, 7, ch_hi)
    for k, im in truss_w.items():
        out[f"sp_ad_wall_truss_{k}"] = (
            im,
            "structural",
            "wall",
            "Riveted iron X-truss girder & charcoal-slate infill hangar wall",
        )

    # --- 3. Windows (5 parts) ---
    out["sp_ad_win_porthole"] = (
        _make_ad_win_porthole(lit=False),
        "window",
        "window",
        "Riveted antique-bronze airship observation porthole window",
    )
    out["sp_ad_win_porthole_lit"] = (
        _make_ad_win_porthole(lit=True),
        "window",
        "window",
        "Antique-bronze observation porthole with warm chart-room lantern glow",
    )
    out["sp_ad_win_obs_2x1"] = (
        _make_ad_win_obs_2x1(),
        "window",
        "window",
        "Flight-control panoramic observation gallery window with verdigris visor 2x1",
    )
    out["sp_ad_win_truss_arch"] = (
        _make_ad_win_truss_arch(),
        "window",
        "window",
        "Arched iron-truss hangar clerestory window",
    )
    out["sp_ad_win_loft"] = (
        _make_ad_win_loft(),
        "window",
        "window",
        "Dark-timber & iron-strapped dockyard cargo loft casement window",
    )

    # --- 4. Ground-Floor Portals / Hangar Doors (4 parts) ---
    out["sp_ad_door_hangar_2x2"] = (
        _make_ad_door_hangar_2x2(),
        "door_cavity",
        "door",
        "Wide arched airship-cargo hangar double gantry door with iron truss leaves 2x2",
    )
    out["sp_ad_door_cargo_2x1"] = (
        _make_ad_door_cargo_2x1(),
        "door_cavity",
        "door",
        "Sliding dark-timber & iron X-braced dockside freight bay door 2x1",
    )
    out["sp_ad_door_crew_1x2"] = (
        _make_ad_door_crew_1x2(),
        "door_cavity",
        "door",
        "Riveted steel & timber airship crew boarding door with brass porthole 1x2",
    )
    out["sp_ad_door_hatch_1x1"] = (
        _make_ad_door_hatch_1x1(),
        "door_cavity",
        "door",
        "Bolted steel & darkwood pier rigging-locker bulkhead door 1x1",
    )

    # --- 5. Dockside Awnings / Canopies (2 parts) ---
    out["sp_ad_awning_dock_2x1"] = (
        _make_ad_awning_dock_2x1(),
        "prop_addon",
        "awning",
        "Teal-verdigris & kinari sailcloth dockside rigging awning on timber spar 2x1",
    )
    out["sp_ad_awning_gantry_2x1"] = (
        _make_ad_awning_gantry_2x1(),
        "prop_addon",
        "awning",
        "Cantilevered riveted-steel & dark-timber cargo hoist gantry canopy 2x1",
    )

    # --- 6. Signal Lamps & Berth Signs (3 parts) ---
    out["sp_ad_sign_signal_1x2"] = (
        _make_ad_sign_signal_1x2(),
        "prop_addon",
        "sign",
        "Dockside iron semaphore & twin emerald/amber Fresnel signal-lamp mast 1x2",
    )
    out["sp_ad_sign_berth_2x1"] = (
        _make_ad_sign_berth_2x1(),
        "prop_addon",
        "sign",
        "Dark-timber & brass airship berth schedule signboard with propeller crest 2x1",
    )
    out["sp_ad_sign_lantern_1x1"] = (
        _make_ad_sign_lantern_1x1(),
        "prop_addon",
        "sign",
        "Gimbaled antique-bronze & verdigris dockside storm signal lantern 1x1",
    )

    # --- 7. Grounded Rooftop Mooring Masts / Wind-Vane Spires / Winches (4 parts) ---
    out["sp_ad_prop_mooring_1x2"] = (
        _make_ad_prop_mooring_1x2(),
        "prop_addon",
        "prop",
        "Grounded riveted steel lattice rooftop airship mooring mast & nose cone 1x2",
    )
    out["sp_ad_prop_windvane_1x2"] = (
        _make_ad_prop_windvane_1x2(),
        "prop_addon",
        "prop",
        "Grounded verdigris & antique-bronze dirigible weathervane & anemometer spire 1x2",
    )
    out["sp_ad_prop_winch_2x1"] = (
        _make_ad_prop_winch_2x1(),
        "prop_addon",
        "prop",
        "Grounded cast-iron & timber mooring-cable capstan winch & gear housing 2x1",
    )
    out["sp_ad_prop_beacon_dome_1x1"] = (
        _make_ad_prop_beacon_dome_1x1(),
        "prop_addon",
        "prop",
        "Grounded verdigris copper & brass navigation beacon dome 1x1",
    )

    return out


def _make_ad_win_porthole(*, lit: bool) -> Image.Image:
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    kr_out = rc("kuro", 0)
    st_mid, st_hi = rc("steel", 3), rc("steel", 6)
    ch_lo, ch_mid, ch_hi = rc("cha", 3), rc("cha", 5), rc("cha", 6)

    # Square iron backing gusset + thick riveted antique-bronze porthole bezel
    _fill(im, 3, 3, 13, 13, kr_out)
    _fill(im, 4, 2, 12, 14, kr_out)
    _fill(im, 2, 4, 14, 12, kr_out)
    _set(im, 3, 3, st_hi)
    _set(im, 12, 3, st_mid)
    _fill(im, 4, 3, 12, 13, ch_mid)
    _fill(im, 3, 4, 13, 12, ch_mid)
    for rx, ry in ((5, 3), (10, 3), (3, 7), (12, 7), (5, 12), (10, 12)):
        _set(im, rx, ry, ch_hi)

    if not lit:
        gl_dk, gl_mid, gl_hi, gl_spec = rc("glass", 1), rc("glass", 3), rc("glass", 5), rc("glass", 6)
        _fill(im, 5, 5, 11, 11, gl_mid)
        _fill(im, 5, 5, 11, 7, gl_dk)
        _set(im, 6, 9, gl_hi)
        _set(im, 7, 8, gl_spec)
        _set(im, 8, 7, gl_hi)
    else:
        _fill(im, 5, 5, 11, 11, ch_lo)
        _fill(im, 6, 6, 10, 10, ch_hi)
        _fill(im, 6, 8, 10, 10, rc("orange", 4))
        _set(im, 7, 8, rc("orange", 5))
    # Brass cross-brace bar across porthole glass
    _fill(im, 7, 5, 8, 11, ch_lo)
    return im


def _make_ad_win_obs_2x1() -> Image.Image:
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    kr_out = rc("kuro", 0)
    st_lo, st_mid, st_hi = rc("steel", 2), rc("steel", 4), rc("steel", 6)
    md_mid, md_hi = rc("midori", 4), rc("midori", 6)
    ch_mid, ch_hi = rc("cha", 5), rc("cha", 6)
    gl_dk, gl_mid, gl_hi = rc("glass", 1), rc("glass", 4), rc("glass", 6)

    # Sloped verdigris anti-glare control-tower visor (y=1..5)
    _fill(im, 2, 1, 30, 3, kr_out)
    _fill(im, 3, 2, 29, 4, md_mid)
    _fill(im, 3, 2, 29, 3, md_hi)
    # Angled panoramic observation gallery panes (x=1..31, y=4..14)
    _fill(im, 1, 4, 31, 14, kr_out)
    _fill(im, 2, 5, 30, 12, gl_mid)
    _fill(im, 2, 5, 30, 6, gl_dk)
    for mx in (8, 15, 23):
        _fill(im, mx, 4, mx + 2, 12, ch_mid)
        _fill(im, mx, 4, mx + 1, 12, ch_hi)
    for gx in (4, 11, 19, 26):
        _set(im, gx, 10, gl_hi)
        _set(im, gx + 1, 9, gl_hi)
    # Riveted steel instrument-ledge sill
    _fill(im, 1, 12, 31, 13, st_hi)
    _fill(im, 2, 13, 30, 14, st_lo)
    _ = st_mid
    return im


def _make_ad_win_truss_arch() -> Image.Image:
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    kr_out = rc("kuro", 0)
    st_lo, st_mid, st_hi = rc("steel", 2), rc("steel", 4), rc("steel", 6)
    gl_dk, gl_mid, gl_hi = rc("glass", 1), rc("glass", 3), rc("glass", 6)

    _fill(im, 4, 1, 12, 2, kr_out)
    _fill(im, 2, 2, 14, 13, kr_out)
    _fill(im, 3, 2, 13, 3, st_hi)
    _fill(im, 3, 3, 13, 12, gl_mid)
    _fill(im, 3, 3, 13, 5, gl_dk)
    # Diagonal steel truss mullions inside arch
    for d in range(8):
        _set(im, 4 + d, 4 + d, st_mid)
        _set(im, 11 - d, 4 + d, st_lo)
    _set(im, 5, 9, gl_hi)
    _set(im, 10, 9, gl_hi)
    _fill(im, 2, 12, 14, 13, st_hi)
    _fill(im, 2, 13, 14, 14, kr_out)
    return im


def _make_ad_win_loft() -> Image.Image:
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    dw_out, dw_lo, dw_mid = rc("darkwood", 0), rc("darkwood", 2), rc("wood", 4)
    st_mid, st_hi = rc("steel", 4), rc("steel", 6)
    gl_dk, gl_mid, gl_hi = rc("glass", 1), rc("glass", 3), rc("glass", 5)

    # Darkwood frame with side hinged timber wings & central steel-strapped glass
    _fill(im, 1, 2, 15, 14, dw_out)
    _fill(im, 2, 2, 14, 3, st_mid)
    # Open side timber shutters (x=2..4 and x=12..14)
    _fill(im, 2, 3, 4, 12, dw_mid)
    _fill(im, 12, 3, 14, 12, dw_lo)
    for hy in (5, 10):
        _fill(im, 2, hy, 5, hy + 1, st_hi)
        _fill(im, 11, hy, 14, hy + 1, st_mid)
    # Center glass casement (x=5..11)
    _fill(im, 5, 3, 11, 12, gl_mid)
    _fill(im, 5, 3, 11, 5, gl_dk)
    _fill(im, 7, 3, 9, 12, dw_out)
    _set(im, 6, 8, gl_hi)
    _fill(im, 2, 12, 14, 13, dw_mid)
    _fill(im, 2, 13, 14, 14, dw_out)
    return im


def _make_ad_door_hangar_2x2() -> Image.Image:
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    kr_out, kr_lo = rc("kuro", 0), rc("kuro", 2)
    st_lo, st_mid, st_hi = rc("steel", 2), rc("steel", 4), rc("steel", 6)
    dw_out, dw_lo, dw_mid = rc("darkwood", 0), rc("darkwood", 2), rc("wood", 4)
    md_mid, md_hi = rc("midori", 4), rc("midori", 6)
    ch_mid, ch_hi = rc("cha", 5), rc("cha", 6)

    # Overhead steel gantry roller track & verdigris arch hood (y=1..6)
    _fill(im, 1, 1, 31, 6, kr_out)
    _fill(im, 2, 2, 30, 3, md_hi)
    _fill(im, 2, 3, 30, 4, md_mid)
    _fill(im, 2, 4, 30, 6, st_mid)
    for rx in (5, 11, 20, 26):
        _fill(im, rx, 4, rx + 2, 7, ch_mid)  # trolley rollers

    # Riveted steel hangar portal pillars (x=1..31, y=6..30)
    _fill(im, 1, 6, 31, 30, kr_out)
    _fill(im, 2, 6, 4, 30, st_hi)
    _fill(im, 28, 6, 30, 30, st_lo)

    # Arched hangar clerestory fanlight (y=6..12)
    _fill(im, 4, 6, 28, 12, rc("glass", 2))
    _fill(im, 4, 6, 7, 8, st_lo)
    _fill(im, 25, 6, 28, 8, st_lo)
    for gx in (9, 15, 21):
        _fill(im, gx, 6, gx + 2, 12, st_mid)
    _set(im, 7, 10, rc("glass", 6))
    _set(im, 19, 10, rc("glass", 6))
    _fill(im, 4, 12, 28, 13, kr_out)

    # Wide twin sliding dark-timber & steel-truss hangar doors (x=4..28, y=13..29)
    _fill(im, 4, 13, 28, 29, dw_mid)
    _fill(im, 15, 13, 17, 29, kr_out)
    for lx0, lx1 in ((5, 15), (17, 27)):
        for px in range(lx0, lx1, 3):
            _fill(im, px, 13, px + 1, 29, dw_lo)
        # Steel perimeter band + X-brace
        _fill(im, lx0, 13, lx1, 14, st_mid)
        _fill(im, lx0, 20, lx1, 22, st_mid)
        for d in range(7):
            _set(im, lx0 + 1 + d, 14 + d, st_hi)
            _set(im, lx1 - 2 - d, 22 + min(d, 6), st_lo)
    _set(im, 14, 21, ch_hi)
    _set(im, 17, 21, ch_hi)

    # Flush pier deck rail threshold (y=29..31)
    _fill(im, 1, 29, 31, 30, st_hi)
    _fill(im, 1, 30, 31, 31, kr_lo)
    _fill(im, 1, 31, 31, 32, dw_out)
    return im


def _make_ad_door_cargo_2x1() -> Image.Image:
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    dw_out, dw_lo, dw_mid = rc("darkwood", 0), rc("darkwood", 2), rc("wood", 4)
    st_lo, st_mid, st_hi = rc("steel", 2), rc("steel", 4), rc("steel", 6)
    ch_hi = rc("cha", 6)

    # Overhead steel sliding track bar (y=0..3)
    _fill(im, 1, 0, 31, 3, dw_out)
    _fill(im, 2, 1, 30, 2, st_hi)
    # Double sliding timber cargo doors with iron X-straps (x=2..30, y=3..14)
    _fill(im, 2, 3, 30, 15, dw_out)
    _fill(im, 3, 3, 29, 14, dw_mid)
    _fill(im, 15, 3, 17, 14, dw_out)
    for lx0, lx1 in ((4, 15), (17, 28)):
        _fill(im, lx0, 4, lx1, 5, dw_lo)
        for d in range(8):
            _set(im, lx0 + 1 + d, 5 + d, st_mid)
            _set(im, lx1 - 2 - d, 5 + d, st_lo)
    _set(im, 14, 9, ch_hi)
    _set(im, 17, 9, ch_hi)
    _fill(im, 1, 14, 31, 15, st_hi)
    _fill(im, 1, 15, 31, 16, dw_out)
    return im


def _make_ad_door_crew_1x2() -> Image.Image:
    im = Image.new("RGBA", (16, 32), TRANSPARENT)
    kr_out = rc("kuro", 0)
    st_lo, st_mid, st_hi = rc("steel", 2), rc("steel", 4), rc("steel", 6)
    dw_lo, dw_mid = rc("darkwood", 2), rc("wood", 4)
    ch_mid, ch_hi = rc("cha", 5), rc("cha", 6)

    # Riveted steel airlock portal frame (x=2..14, y=1..30)
    _fill(im, 1, 1, 15, 4, kr_out)
    _fill(im, 2, 2, 14, 3, st_hi)
    _fill(im, 2, 4, 14, 30, kr_out)
    _fill(im, 3, 4, 4, 30, st_mid)
    _fill(im, 12, 4, 13, 30, st_lo)

    # Darkwood & steel-plated crew boarding door (x=4..12, y=5..29)
    _fill(im, 4, 5, 12, 29, dw_mid)
    _fill(im, 4, 21, 12, 29, st_lo)
    # Circular antique-bronze porthole window in upper leaf (y=8..15)
    _fill(im, 5, 8, 11, 14, kr_out)
    _fill(im, 6, 8, 10, 14, ch_mid)
    _fill(im, 5, 9, 11, 13, ch_mid)
    _fill(im, 6, 9, 10, 13, rc("glass", 4))
    _set(im, 7, 10, rc("glass", 6))
    # Lower timber panel & brass latch lever
    _fill(im, 5, 16, 11, 20, dw_lo)
    _fill(im, 9, 18, 11, 19, ch_hi)

    _fill(im, 1, 29, 15, 30, st_hi)
    _fill(im, 1, 30, 15, 31, st_mid)
    _fill(im, 1, 31, 15, 32, kr_out)
    return im


def _make_ad_door_hatch_1x1() -> Image.Image:
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    kr_out = rc("kuro", 0)
    st_lo, st_mid, st_hi = rc("steel", 2), rc("steel", 4), rc("steel", 6)
    dw_lo, dw_mid = rc("darkwood", 2), rc("wood", 3)
    ch_hi = rc("cha", 6)

    _fill(im, 2, 1, 14, 15, kr_out)
    _fill(im, 3, 2, 13, 3, st_hi)
    _fill(im, 3, 3, 13, 14, dw_mid)
    _fill(im, 4, 4, 12, 13, dw_lo)
    _fill(im, 3, 8, 13, 9, st_mid)
    _set(im, 10, 8, ch_hi)
    _fill(im, 1, 14, 15, 15, st_lo)
    _fill(im, 1, 15, 15, 16, kr_out)
    return im


def _make_ad_awning_dock_2x1() -> Image.Image:
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    dw_out, dw_mid, dw_hi = rc("darkwood", 0), rc("darkwood", 3), rc("wood", 5)
    st_mid, st_hi = rc("steel", 4), rc("steel", 6)
    tl_lo, tl_mid, tl_hi = rc("teal", 1), rc("teal", 3), rc("teal", 4)
    kn_lo, kn_hi = rc("kinari", 2), rc("kinari", 5)

    # Iron stay-rods & continuous darkwood rigging spar at top (y=2..5)
    _fill(im, 3, 2, 5, 5, dw_out)
    _set(im, 3, 2, st_hi)
    _fill(im, 27, 2, 29, 5, dw_out)
    _set(im, 28, 2, st_hi)
    _fill(im, 1, 4, 31, 5, dw_out)
    _fill(im, 2, 4, 30, 5, dw_hi)

    # Striped teal-verdigris & kinari sailcloth canopy (y=5..12)
    for y in range(5, 11):
        for x in range(1, 31):
            is_sail = (x // 4) % 2 == 1
            if y == 5:
                col = kn_hi if is_sail else tl_hi
            elif y >= 9:
                col = kn_lo if is_sail else tl_lo
            else:
                col = kn_hi if is_sail else tl_mid
            _set(im, x, y, col)
    # Front timber boom & rope lashings (y=11..13)
    _fill(im, 1, 11, 31, 13, dw_out)
    _fill(im, 2, 11, 30, 12, dw_mid)
    for rx in range(4, 29, 4):
        _set(im, rx, 11, st_mid)
    return im


def _make_ad_awning_gantry_2x1() -> Image.Image:
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    kr_out = rc("kuro", 0)
    st_lo, st_mid, st_hi = rc("steel", 2), rc("steel", 4), rc("steel", 6)
    dw_lo, dw_mid = rc("darkwood", 2), rc("wood", 4)
    ch_mid, ch_hi = rc("cha", 5), rc("cha", 6)

    # Cantilevered steel truss & timber deck cargo hoist canopy (x=1..31, y=3..15)
    _fill(im, 1, 3, 31, 11, kr_out)
    _fill(im, 2, 4, 30, 6, st_hi)
    _fill(im, 2, 6, 30, 9, dw_mid)
    for px in range(4, 29, 4):
        _fill(im, px, 6, px + 1, 9, dw_lo)
    _fill(im, 2, 9, 30, 11, st_mid)
    for rx in range(3, 30, 5):
        _set(im, rx, 9, st_hi)
    # Central bronze cargo pulley block hanging under beam (x=14..18, y=11..15)
    _fill(im, 14, 11, 18, 15, kr_out)
    _fill(im, 15, 11, 17, 13, ch_mid)
    _set(im, 15, 11, ch_hi)
    _set(im, 16, 14, st_lo)
    return im


def _make_ad_sign_signal_1x2() -> Image.Image:
    im = Image.new("RGBA", (16, 32), TRANSPARENT)
    kr_out, kr_mid = rc("kuro", 0), rc("kuro", 3)
    st_mid, st_hi = rc("steel", 4), rc("steel", 6)
    ch_mid, ch_hi = rc("cha", 5), rc("cha", 6)

    # Vertical riveted iron wall mast & side brackets (x=1..9, y=2..29)
    _fill(im, 4, 2, 7, 29, kr_out)
    _fill(im, 5, 3, 6, 28, st_mid)
    for by in (6, 24):
        _fill(im, 1, by, 5, by + 3, kr_out)
        _fill(im, 2, by + 1, 4, by + 2, st_hi)

    # Angled semaphore signal blade at top-right (x=7..15, y=4..8)
    _fill(im, 7, 4, 15, 8, kr_out)
    _fill(im, 7, 5, 11, 7, rc("aka", 4))
    _fill(im, 11, 5, 14, 7, rc("coolwhite", 5))

    # Upper Fresnel emerald-teal "Clear to Dock" lantern (x=7..13, y=10..17)
    _fill(im, 7, 10, 13, 17, kr_out)
    _fill(im, 8, 10, 12, 11, ch_hi)
    _fill(im, 8, 11, 12, 16, rc("teal", 3))
    _fill(im, 9, 12, 11, 15, rc("teal", 5))

    # Lower Fresnel warm-orange "Berth Occupied" lantern (x=7..13, y=19..26)
    _fill(im, 7, 19, 13, 26, kr_out)
    _fill(im, 8, 19, 12, 20, ch_mid)
    _fill(im, 8, 20, 12, 25, rc("cha", 3))
    _fill(im, 9, 21, 11, 24, rc("orange", 4))
    _set(im, 9, 22, rc("orange", 5))
    _ = kr_mid
    return im


def _make_ad_sign_berth_2x1() -> Image.Image:
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    dw_out, dw_lo, dw_mid = rc("darkwood", 0), rc("darkwood", 2), rc("wood", 3)
    ch_lo, ch_mid, ch_hi = rc("cha", 3), rc("cha", 5), rc("cha", 6)
    kw_lo, kw_hi = rc("kawara", 1), rc("kawara", 6)
    cw_hi = rc("coolwhite", 5)

    # Brass-bound darkwood airship berth fascia board (x=1..31, y=3..13)
    _fill(im, 1, 3, 31, 13, dw_out)
    _fill(im, 2, 4, 30, 12, ch_mid)
    _fill(im, 2, 4, 30, 5, ch_hi)
    _fill(im, 3, 5, 29, 11, dw_lo)

    # Left winged airship-propeller brass emblem (x=4..13, y=6..10)
    _fill(im, 4, 7, 13, 9, ch_hi)
    _fill(im, 7, 6, 10, 10, ch_mid)
    _set(im, 8, 8, dw_out)
    _set(im, 5, 6, ch_lo)
    _set(im, 11, 6, ch_lo)

    # Right slate split-flap berth schedule slats (x=15..28, y=6..10)
    _fill(im, 15, 6, 28, 10, kw_lo)
    for gx in (16, 20, 24):
        _fill(im, gx, 7, gx + 3, 9, cw_hi)
        _set(im, gx + 1, 8, kw_hi)
    _ = dw_mid
    return im


def _make_ad_sign_lantern_1x1() -> Image.Image:
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    kr_out = rc("kuro", 0)
    md_mid, md_hi = rc("midori", 4), rc("midori", 6)
    ch_mid, ch_hi = rc("cha", 5), rc("cha", 6)

    # Iron wall gimbal ring & verdigris hood storm lantern
    _fill(im, 3, 3, 13, 5, kr_out)
    _fill(im, 5, 2, 11, 5, md_mid)
    _set(im, 6, 2, md_hi)
    _fill(im, 4, 5, 12, 13, kr_out)
    _fill(im, 5, 5, 11, 6, ch_hi)
    _fill(im, 5, 6, 11, 11, rc("glass", 3))
    _fill(im, 6, 7, 10, 10, rc("orange", 4))
    _set(im, 7, 8, rc("orange", 5))
    _fill(im, 5, 11, 11, 13, ch_mid)
    _fill(im, 6, 13, 10, 14, kr_out)
    return im


def _make_ad_prop_mooring_1x2() -> Image.Image:
    im = Image.new("RGBA", (16, 32), TRANSPARENT)
    kr_out, kr_mid = rc("kuro", 0), rc("kuro", 3)
    st_lo, st_mid, st_hi = rc("steel", 2), rc("steel", 4), rc("steel", 6)
    ch_lo, ch_mid, ch_hi = rc("cha", 3), rc("cha", 5), rc("cha", 6)

    # Top warning beacon + antique-bronze swivel airship nose-cone docking cup (y=1..10)
    _fill(im, 7, 1, 9, 4, kr_out)
    _set(im, 7, 1, rc("orange", 4))
    _fill(im, 4, 4, 12, 9, kr_out)
    _fill(im, 5, 5, 11, 8, ch_mid)
    _fill(im, 5, 5, 10, 6, ch_hi)
    _fill(im, 6, 7, 10, 9, ch_lo)

    # Observation catwalk ring (y=9..12)
    _fill(im, 3, 9, 13, 12, kr_out)
    _fill(im, 4, 10, 12, 11, st_hi)

    # Tapered riveted steel lattice tower legs + X-bracing (y=12..27) — single 8-conn component!
    _fill(im, 4, 12, 12, 27, kr_out)
    _fill(im, 5, 12, 6, 27, st_hi)
    _fill(im, 10, 12, 11, 27, st_lo)
    for ty in range(13, 26, 4):
        _fill(im, 6, ty, 10, ty + 1, st_mid)
        _fill(im, 6, ty + 1, 10, ty + 3, kr_mid)
        _set(im, 7, ty + 1, st_mid)
        _set(im, 8, ty + 2, st_mid)

    # Grounded heavy bolted steel pier base plate (y=27..31)
    _fill(im, 2, 27, 14, 31, kr_out)
    _fill(im, 3, 28, 13, 29, st_hi)
    _fill(im, 3, 29, 13, 30, st_mid)
    _set(im, 4, 28, ch_hi)
    _set(im, 11, 28, ch_hi)
    return im


def _make_ad_prop_windvane_1x2() -> Image.Image:
    im = Image.new("RGBA", (16, 32), TRANSPARENT)
    kr_out = rc("kuro", 0)
    st_mid, st_hi = rc("steel", 4), rc("steel", 6)
    md_lo, md_mid, md_hi = rc("midori", 2), rc("midori", 4), rc("midori", 6)
    ch_lo, ch_mid, ch_hi = rc("cha", 3), rc("cha", 5), rc("cha", 6)

    # Spire tip & antique-bronze dirigible-silhouette weathervane (y=1..12)
    _fill(im, 7, 1, 9, 24, kr_out)
    _fill(im, 7, 2, 8, 23, st_hi)
    # Dirigible hull vane pointing left (x=2..14, y=5..10)
    _fill(im, 2, 6, 14, 10, kr_out)
    _fill(im, 3, 7, 12, 9, ch_mid)
    _fill(im, 4, 6, 10, 7, ch_hi)
    _fill(im, 11, 5, 14, 11, ch_lo)  # tail fins

    # Spinning 3-cup anemometer cross-arm (x=3..13, y=14..17)
    _fill(im, 3, 15, 13, 17, kr_out)
    _fill(im, 4, 15, 12, 16, st_mid)
    _fill(im, 2, 14, 5, 17, md_hi)
    _fill(im, 11, 14, 14, 17, md_mid)

    # Grounded octagonal oxidized-verdigris roof pedestal (y=22..31)
    _fill(im, 4, 22, 12, 26, kr_out)
    _fill(im, 5, 23, 11, 26, md_mid)
    _fill(im, 5, 23, 8, 26, md_hi)
    _fill(im, 2, 26, 14, 31, kr_out)
    _fill(im, 3, 27, 13, 28, ch_mid)
    _fill(im, 3, 28, 13, 30, md_lo)
    return im


def _make_ad_prop_winch_2x1() -> Image.Image:
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    kr_out, kr_lo, kr_mid = rc("kuro", 0), rc("kuro", 2), rc("kuro", 4)
    st_mid, st_hi = rc("steel", 4), rc("steel", 6)
    wd_lo, wd_mid, wd_hi = rc("darkwood", 2), rc("wood", 4), rc("wood", 6)
    ch_mid, ch_hi = rc("cha", 5), rc("cha", 6)

    # Grounded bolted steel deck skid frame (x=2..30, y=11..15)
    _fill(im, 2, 11, 30, 15, kr_out)
    _fill(im, 3, 12, 29, 14, st_mid)
    _fill(im, 3, 12, 29, 13, st_hi)

    # Left cast-iron A-frame + coiled cable timber drum (x=4..20, y=3..12)
    _fill(im, 4, 3, 20, 12, kr_out)
    _fill(im, 5, 4, 7, 12, st_mid)
    _fill(im, 17, 4, 19, 12, kr_mid)
    # Coiled steel hawser/rope windings on barrel (x=7..17, y=4..11)
    for cx in range(7, 17):
        _fill(im, cx, 4, cx + 1, 6, wd_hi if cx % 2 == 0 else st_hi)
        _fill(im, cx, 6, cx + 1, 11, wd_mid if cx % 2 == 0 else wd_lo)

    # Right antique-bronze reduction gear housing & flywheel (x=20..28, y=4..12)
    _fill(im, 20, 4, 28, 12, kr_out)
    _fill(im, 21, 5, 26, 11, ch_mid)
    _fill(im, 21, 5, 26, 6, ch_hi)
    _fill(im, 26, 3, 29, 11, kr_out)
    _fill(im, 27, 4, 28, 10, kr_lo)
    _set(im, 27, 4, st_hi)
    return im


def _make_ad_prop_beacon_dome_1x1() -> Image.Image:
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    kr_out = rc("kuro", 0)
    md_lo, md_mid, md_hi = rc("midori", 2), rc("midori", 4), rc("midori", 6)
    ch_mid, ch_hi = rc("cha", 5), rc("cha", 6)

    # Grounded verdigris & brass rooftop navigation beacon dome
    _fill(im, 6, 1, 10, 4, kr_out)
    _fill(im, 7, 2, 9, 4, md_hi)
    _fill(im, 4, 4, 12, 11, kr_out)
    _fill(im, 5, 4, 11, 5, ch_hi)
    _fill(im, 5, 5, 11, 10, rc("glass", 4))
    _fill(im, 6, 6, 10, 9, rc("orange", 4))
    _set(im, 7, 7, rc("orange", 5))
    _fill(im, 7, 5, 8, 10, ch_mid)
    # Grounded octagonal verdigris curb (y=10..15)
    _fill(im, 2, 10, 14, 15, kr_out)
    _fill(im, 3, 11, 13, 12, md_hi)
    _fill(im, 3, 12, 13, 14, md_lo)
    _set(im, 4, 12, md_mid)
    return im


# ===========================================================================
# Verification, `LayeredTileAtlas` Smoke Assembly & Contact Sheet
# ===========================================================================


def _verify_composable_2layer(district: str, prefix: str, out_dir: Path) -> None:
    """Smoke-compile a 6x5 2-layer building using `ModernPartLibrary` + `LayeredTileAtlas`."""
    lib = ModernPartLibrary(regions=[], extra_part_dirs=[out_dir])

    if district == "boiler_industrial":
        roof_stamps: list[dict[str, Any]] = [{
            "macro": "deck_9slice",
            "x": 0, "y": 0, "w": 6, "h": 2,
            "nw": f"{prefix}deck_iron_nw",
            "n": [f"{prefix}deck_iron_n"],
            "ne": f"{prefix}deck_iron_ne",
            "w_edge": [f"{prefix}deck_iron_w"],
            "center": [f"{prefix}deck_iron_cA", f"{prefix}deck_iron_cB"],
            "e_edge": [f"{prefix}deck_iron_e"],
            "sw": f"{prefix}deck_iron_sw",
            "s": [f"{prefix}deck_iron_s"],
            "se": f"{prefix}deck_iron_se",
        }]
        wall = f"{prefix}wall_iron"
        win = f"{prefix}win_factory"
        door = f"{prefix}door_foundry_2x2"
        awn = f"{prefix}awning_verdigris_2x1"
        prop = f"{prefix}prop_gauge_unit_1x1"
    elif district == "victorian_town":
        roof_stamps = [
            {"macro": "wall_span", "x": 0, "y": 0, "w": 6, "left": f"{prefix}roof_slate_ridge_l", "mids": [f"{prefix}roof_slate_ridge_m"], "right": f"{prefix}roof_slate_ridge_r"},
            {"macro": "wall_span", "x": 0, "y": 1, "w": 6, "left": f"{prefix}roof_slate_eave_l", "mids": [f"{prefix}roof_slate_eave_m"], "right": f"{prefix}roof_slate_eave_r"},
        ]
        wall = f"{prefix}wall_brick"
        win = f"{prefix}win_arch_brass"
        door = f"{prefix}door_tavern_2x2"
        awn = f"{prefix}awning_iron_2x1"
        prop = f"{prefix}prop_chimney_brick"
    else:
        roof_stamps = [
            {"macro": "wall_span", "x": 0, "y": 0, "w": 6, "left": f"{prefix}roof_hangar_ridge_l", "mids": [f"{prefix}roof_hangar_ridge_m"], "right": f"{prefix}roof_hangar_ridge_r"},
            {"macro": "wall_span", "x": 0, "y": 1, "w": 6, "left": f"{prefix}roof_hangar_eave_l", "mids": [f"{prefix}roof_hangar_eave_m"], "right": f"{prefix}roof_hangar_eave_r"},
        ]
        wall = f"{prefix}wall_timber"
        win = f"{prefix}win_porthole"
        door = f"{prefix}door_hangar_2x2"
        awn = f"{prefix}awning_dock_2x1"
        prop = f"{prefix}prop_beacon_dome_1x1"

    spec = {
        "id": f"smoke_{district}",
        "width": 6,
        "height": 5,
        "stamps": [
            *roof_stamps,
            {"macro": "wall_span", "x": 0, "y": 2, "w": 6, "left": f"{wall}_l", "mids": [f"{wall}_mA", f"{wall}_mB"], "right": f"{wall}_r"},
            {"macro": "wall_span", "x": 0, "y": 3, "w": 6, "left": f"{wall}_l", "mids": [f"{wall}_mA", f"{wall}_mB"], "right": f"{wall}_r"},
            {"macro": "wall_span", "x": 0, "y": 4, "w": 6, "left": f"{wall}_gf_l", "mids": [f"{wall}_gf_m"], "right": f"{wall}_gf_r"},
            {"part": prop, "x": 1, "y": 0},
            {"part": win, "x": 1, "y": 2},
            {"part": win, "x": 4, "y": 2},
            {"part": awn, "x": 2, "y": 2},
            {"part": door, "x": 2, "y": 3},
        ],
        "doorEvents": [{"x": 2, "y": 3, "w": 2, "h": 2}],
    }
    atlas = LayeredTileAtlas()
    compiled = lib.compile_building(spec, atlas, render_images=True, check_grounding=True)
    assert compiled["pixelDiff"] == 0, f"{district}: 2-layer pixelDiff != 0"
    assert compiled["dualCells"] > 0, f"{district}: expected dual-layer overlay cells > 0"


def _write_district(
    district: str,
    prefix: str,
    parts: dict[str, tuple[Image.Image, str, str, str]],
) -> dict[str, Any]:
    assert 35 <= len(parts) <= 42, f"{district}: expected 35..42 parts, got {len(parts)}"
    out_dir = STEAMPUNK_SHARED_ROOT / district
    out_dir.mkdir(parents=True, exist_ok=True)
    for stale in out_dir.glob(f"{prefix}*.png"):
        stale.unlink()

    index_entries: list[dict[str, Any]] = []
    for pid, (im, role, category, desc) in parts.items():
        assert pid.startswith(prefix), f"Part ID '{pid}' must start with '{prefix}'"
        _check_single_component(im, pid)
        _check_zero_yellow(im, pid)
        if role in OVERLAY_ONLY_ROLES:
            _check_overlay_has_transparency(im, pid)
        info = verify_modern_part(im, pid)
        out_path = out_dir / f"{pid}.png"
        save_modern_part(im, out_path)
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

    # Verify ModernPartLibrary role inference & 2-layer LayeredTileAtlas assembly
    lib = ModernPartLibrary(regions=[], extra_part_dirs=[out_dir])
    missing = [pid for pid in parts if pid not in lib.part_images]
    assert not missing, f"{district}: ModernPartLibrary failed to load: {missing}"
    for pid, (_im, expected_role, _cat, _desc) in parts.items():
        inferred = lib.part_roles[pid]
        if expected_role == "structural":
            assert inferred == "structural", f"{pid}: expected structural, inferred {inferred}"
        elif expected_role == "window":
            assert inferred == "window", f"{pid}: expected window, inferred {inferred}"
        elif expected_role == "door_cavity":
            assert inferred == "door_cavity", f"{pid}: expected door_cavity, inferred {inferred}"
        else:
            assert inferred in OVERLAY_ONLY_ROLES, f"{pid}: expected overlay role, inferred {inferred}"

    _verify_composable_2layer(district, prefix, out_dir)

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
    # Assert Rule 4 category quotas per district
    assert len(families["roofs"]) + len(families["decks"]) >= 10, f"{district}: missing roof/deck set"
    assert len(families["walls"]) == 14, f"{district}: expected 14 wall tiles (2 sets x 7)"
    assert 4 <= len(families["windows"]) <= 6, f"{district}: expected 4..6 windows"
    assert 3 <= len(families["doors"]) <= 4, f"{district}: expected 3..4 doors"
    assert 2 <= len(families["awnings"]) <= 3, f"{district}: expected 2..3 awnings"
    assert 3 <= len(families["signs"]) <= 4, f"{district}: expected 3..4 signs"
    assert 4 <= len(families["props"]) <= 5, f"{district}: expected 4..5 props"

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
    print(f"[shared_sp_a:{district}] Generated & verified {len(index_entries)} parts in {out_dir}")
    for fam, ids in families.items():
        if ids:
            print(f"  - {fam}: {len(ids)}")
    return index_doc


def render_contact_sheet_2x(
    districts: list[tuple[str, str, dict[str, tuple[Image.Image, str, str, str]]]],
    out_png: Path,
) -> None:
    """Render a crisp 2x nearest-neighbor contact sheet PNG across all 3 Set A districts."""
    scale = 2
    cols = 7
    cell_w, cell_h = 124, 92
    pad = 16
    header_h = 30

    total_h = pad
    district_rows: list[int] = []
    for _dname, _pref, parts in districts:
        nrows = (len(parts) + cols - 1) // cols
        district_rows.append(nrows)
        total_h += header_h + nrows * cell_h + pad

    sheet_w = pad * 2 + cols * cell_w
    sheet = Image.new("RGBA", (sheet_w, total_h), (24, 24, 34, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    cy = pad
    for (dname, pref, parts), nrows in zip(districts, district_rows):
        draw.rectangle([pad, cy, sheet_w - pad, cy + 22], fill=(42, 46, 62, 255))
        draw.text(
            (pad + 8, cy + 5),
            f"{dname.upper()} ({pref}*) - {len(parts)} parts [2x nearest-neighbor]",
            fill=(220, 226, 232, 255),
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
            # Subtle checkerboard inside sprite bounds to verify clean binary alpha
            sx0 = bx + (cell_w - sw) // 2
            sy0 = by + 6 + (64 - sh) // 2
            for py in range(0, sh, 8):
                for px in range(0, sw, 8):
                    chk = (44, 48, 62, 255) if ((px // 8 + py // 8) % 2 == 0) else (36, 39, 52, 255)
                    draw.rectangle([sx0 + px, sy0 + py, min(sx0 + px + 8, sx0 + sw), min(sy0 + py + 8, sy0 + sh)], fill=chk)
            sheet.alpha_composite(scaled, (sx0, sy0))
            short = pid[len(pref) :]
            draw.text((bx + 6, by + cell_h - 18), f"{short[:18]}", fill=(196, 204, 216, 255), font=font)
            draw.text((bx + 6, by + 4), cat, fill=(116, 178, 160, 255), font=font)
        cy += nrows * cell_h + pad

    out_png.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_png)
    print(f"[shared_sp_a] Wrote 2x QA contact sheet -> {out_png} ({sheet.width}x{sheet.height})")


def main() -> None:
    parser = argparse.ArgumentParser(description="Build Steampunk Shared Modular Parts Set A.")
    parser.add_argument(
        "--qa-sheet",
        type=Path,
        default=None,
        help="Optional path to render a 2x nearest-neighbor QA contact sheet PNG.",
    )
    args = parser.parse_args()

    districts = [
        ("victorian_town", "sp_vt_", _build_victorian_town()),
        ("boiler_industrial", "sp_bi_", _build_boiler_industrial()),
        ("airship_dock", "sp_ad_", _build_airship_dock()),
    ]
    total = 0
    for dname, pref, parts in districts:
        doc = _write_district(dname, pref, parts)
        total += doc["count"]

    print(f"[shared_sp_a] ALL 3 Set A districts verified: {total} total parts, 0 errors (pv=0, av=0, #000000=0px, yellow=0px).")
    if args.qa_sheet is not None:
        render_contact_sheet_2x(districts, args.qa_sheet)


if __name__ == "__main__":
    main()
