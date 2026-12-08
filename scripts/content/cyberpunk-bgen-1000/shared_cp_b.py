"""Cyberpunk 1,000-Building Shared 16px Modular Building Parts — Set B.

Districts authored in Set B (3 districts, 42 verified modular parts each = 126 parts):
1. `neojapan` (`cp_nj_*`) — Neo-Tokyo dark timber & cyber-kawara fusion (`darkwood`/`kawara`/`ibushi`),
   vermilion/amber/teal neon accents (`red`/`orange`/`teal`), cyber-shrine stepped kawara roof parapet,
   glowing ramen & izakaya noren storefronts, shoji-neon & koushi windows, chochin lantern signs,
   and grounded rooftop neo-torii & cyber-pagoda spire masts.
2. `canal_industrial` (`cp_ci_*`) — Corrugated armored steel & brutalist dark concrete (`steel`/`asphalt`/`tarmac`),
   hazard yellow-dark warning chevrons (`yellow`/`orange`/`asphalt`), diamond-plate industrial roof deck,
   heavy roll-up freight shutters, interlocking armored blast portals, cooling pipe manifolds,
   rooftop rotary exhaust turbines, scrubber stacks & cargo jib-crane units.
3. `transit_hub` (`cp_th_*`) — Brushed chrome & architectural concrete station decks (`steel`/`coolwhite`/`glass`),
   aerodynamic flat canopy roof 9-slice with cyan guide LEDs, glass concourse curtain walls,
   wide automatic transit sliding portals & fare turnstiles, illuminated cyan/pink LED departure boards,
   automated ticket kiosk windows, rooftop monorail telemetry antenna & vaulted glass skylight domes.

Strict guarantees:
- Locked `harness/building-gen/palettes/fable-city.json` palette ONLY: pv=0, av=0, #000000=0px.
- Positive multiples of 16px, single 8-connected opaque component per part (`_check_single_component`).
- Full 2-layer `LayeredTileAtlas` composability verified via sample building compilation per district.

Run:
    PYTHONPATH=harness/building-gen python3 scripts/content/cyberpunk-bgen-1000/shared_cp_b.py
"""
from __future__ import annotations

import argparse
import json
from collections import deque
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw

from building_gen.city_bgen_lib import CityPartLibrary
from building_gen.combinator import LayeredTileAtlas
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
    make_door_overlay,
    make_parapet_deck_9slice,
    make_rooftop_prop,
    make_sign_overlay,
    make_wall_set,
    make_window_overlay,
)

SHARED_CP_ROOT = REPO / "tiledata/cyberpunk-city/bgen1000/shared_parts"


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


def _hazard_band(
    im: Image.Image,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    stripe_w: int = 2,
    hi_col: tuple[int, int, int, int] | None = None,
    dk_col: tuple[int, int, int, int] | None = None,
) -> None:
    """Paint crisp 45-degree diagonal yellow/dark industrial hazard stripes."""
    yel = hi_col or rc("yellow", 4)
    drk = dk_col or rc("asphalt", 0)
    for y in range(y0, y1):
        for x in range(x0, x1):
            col = yel if ((x + y) // stripe_w) % 2 == 0 else drk
            _set(im, x, y, col)


def _check_single_component(im: Image.Image, pid: str) -> None:
    """Verify opaque pixels form a single 8-connected component (zero floating pixels)."""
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
    assert comps == 1, f"{pid}: expected 1 8-connected component, found {comps} (floating pixels detected)"


def _deck_role(key: str) -> str:
    if key in ("nw", "ne", "sw", "se"):
        return "deck_corner"
    if key in ("n", "w", "e", "s"):
        return "deck_edge"
    return "deck_fill"


def _wall_role(key: str) -> str:
    if key.endswith("l"):
        return "wall_left"
    if key.endswith("r"):
        return "wall_right"
    return "wall_mid"


# ===========================================================================
# DISTRICT 1: NEOJAPAN (`neojapan`, prefix `cp_nj_`, 42 parts)
# ===========================================================================

def _build_neojapan_deck() -> dict[str, tuple[Image.Image, str, str]]:
    """Cyber-shrine stepped dark kawara & ibushi roof deck with vermilion lacquer & teal nodes."""
    out: dict[str, tuple[Image.Image, str, str]] = {}
    deck = make_parapet_deck_9slice(
        "ibushi", "kawara", deck_style="tile", parapet_thick=3, trim_ramp="kawara",
    )
    kw_out, kw_mid, kw_hi = rc("kawara", 0), rc("kawara", 4), rc("kawara", 6)
    ib_dk, ib_lo, ib_mid = rc("ibushi", 1), rc("ibushi", 2), rc("ibushi", 3)
    rd_mid, rd_hi = rc("red", 3), rc("red", 4)
    tl_mid, tl_hi = rc("teal", 3), rc("teal", 5)

    # Ribbed kawara coping ticks on N and S stepped shrine parapets + vermilion lacquer trim
    for k in ("n", "nw", "ne"):
        im = deck[k]
        x0 = 3 if "w" in k else 0
        x1 = 13 if "e" in k else 16
        for x in range(x0, x1, 4):
            _set(im, x, 1, kw_hi)
            _set(im, min(15, x + 2), 1, kw_mid)
        _fill(im, x0, 2, x1, 3, rd_mid)

    for k in ("s", "sw", "se"):
        im = deck[k]
        x0 = 3 if "w" in k else 0
        x1 = 13 if "e" in k else 16
        # Stepped kawara front eave ribs + glowing vermilion under-cornice line
        for x in range(x0, x1, 4):
            _set(im, x, 12, kw_hi)
            _set(im, min(15, x + 1), 13, kw_mid)
        _fill(im, x0, 14, x1, 15, rd_mid)
        for x in range(x0 + 1, x1, 4):
            _set(im, x, 14, rd_hi)

    # Corner onigawara cyber-endcaps with glowing teal sensor jewel
    for ck, cx, cy in (("nw", 2, 2), ("ne", 13, 2), ("sw", 2, 13), ("se", 13, 13)):
        _set(deck[ck], cx, cy, tl_hi)
        _set(deck[ck], cx + (1 if "w" in ck else -1), cy, kw_out)

    # Cyber-shrine recessed utility hatch on cB
    cB = deck["cB"]
    _fill(cB, 4, 4, 12, 12, ib_dk)
    _fill(cB, 5, 5, 11, 11, ib_mid)
    _fill(cB, 6, 6, 10, 10, ib_lo)
    _set(cB, 6, 6, tl_hi)
    _set(cB, 7, 6, tl_mid)
    _set(cB, 9, 9, rd_hi)

    for k, im in deck.items():
        out[f"cp_nj_deck_{k}"] = (
            im,
            _deck_role(k),
            f"Neo-Japan cyber-shrine stepped kawara parapet roof deck ({k})",
        )
    return out


def _build_neojapan_walls() -> dict[str, tuple[Image.Image, str, str]]:
    out: dict[str, tuple[Image.Image, str, str]] = {}

    # Wall Set 1: Charred Neo-Machiya darkwood & cedar timber with vermilion conduit accents
    timber = make_wall_set("darkwood", "cedar", texture="wood_siding", plinth_ramp="kuro")
    dw_dk, dw_mid, dw_hi = rc("darkwood", 1), rc("darkwood", 3), rc("darkwood", 4)
    cd_lo, cd_mid, cd_hi = rc("cedar", 1), rc("cedar", 3), rc("cedar", 5)
    ib_lo, ib_mid = rc("ibushi", 1), rc("ibushi", 3)
    rd_lo, rd_mid, rd_hi = rc("red", 2), rc("red", 3), rc("red", 4)

    for k, im in timber.items():
        is_gf = k.startswith("gf_")
        y_end = 11 if is_gf else 15
        x0 = 2 if k.endswith("l") else 0
        x1 = 14 if k.endswith("r") else 16
        # Vertical charred yakisugi timber battens (avoiding darkwood[0] fill so dark0Ratio stays low)
        for y in range(2, y_end):
            for x in range(x0, x1):
                if x % 4 == 0:
                    _set(im, x, y, dw_dk)
                elif x % 4 == 1:
                    _set(im, x, y, dw_hi if (x + y) % 6 != 0 else cd_lo)
                else:
                    _set(im, x, y, dw_mid)
        # Upper cedar nuki tie-beam + vermilion lacquer pinstripe
        _fill(im, x0, 1, x1, 2, cd_mid)
        _fill(im, x0, 2, x1, 3, rd_lo)
        if not is_gf:
            _fill(im, x0, 14, x1, 15, ib_lo)
        else:
            # Cut basalt/kuro street foundation stones with vermilion drip edge
            _fill(im, x0, 10, x1, 11, rd_mid)
            _fill(im, x0, 11, x1, 12, rc("kuro", 4))
            for sx in range(x0 + 1, x1, 5):
                _set(im, sx, 12, rc("kuro", 5))
                _set(im, sx, 13, rc("kuro", 1))
        if k == "mB":
            # Vertical cyber-lacquer power conduit post
            _fill(im, 7, 2, 9, 14, ib_mid)
            _fill(im, 7, 3, 8, 13, rd_mid)
            _set(im, 7, 5, rd_hi)
            _set(im, 7, 10, rc("teal", 4))

    for k, im in timber.items():
        out[f"cp_nj_wall_timber_{k}"] = (
            im,
            _wall_role(k),
            f"Neo-Japan charred machiya darkwood & vermilion conduit wall ({k})",
        )

    # Wall Set 2: Cyber-Kawara armored dark ceramic panel cladding with teal fiber-optic seams
    kawara_w = make_wall_set("kawara", "ibushi", texture="tile_grid", plinth_ramp="asphalt")
    kw_lo, kw_mid, kw_hi = rc("kawara", 1), rc("kawara", 2), rc("kawara", 4)
    tl_lo, tl_hi = rc("teal", 2), rc("teal", 4)
    for k, im in kawara_w.items():
        is_gf = k.startswith("gf_")
        y_end = 11 if is_gf else 15
        x0 = 2 if k.endswith("l") else 0
        x1 = 14 if k.endswith("r") else 16
        for y in range(2, y_end):
            for x in range(x0, x1):
                if y % 4 == 3 or x % 8 == 7:
                    _set(im, x, y, kw_lo)
                elif y % 4 == 0 and x % 8 < 6:
                    _set(im, x, y, kw_hi if (x + y) % 5 != 0 else kw_mid)
                else:
                    _set(im, x, y, kw_mid)
        if k == "mB":
            # Vertical recessed teal fiber-optic joint + vermilion node
            _fill(im, 7, 2, 8, y_end, tl_lo)
            _set(im, 7, 4, tl_hi)
            _set(im, 7, 9, tl_hi)
            _set(im, 7, 12, rd_hi)
        if is_gf:
            _fill(im, x0, 10, x1, 11, rc("ibushi", 5))
            _fill(im, x0, 11, x1, 15, rc("asphalt", 2))
            _fill(im, x0, 13, x1, 14, rd_lo)

    for k, im in kawara_w.items():
        out[f"cp_nj_wall_kawara_{k}"] = (
            im,
            _wall_role(k),
            f"Neo-Japan dark cyber-kawara ceramic panel wall ({k})",
        )

    return out


def _build_neojapan_windows() -> dict[str, tuple[Image.Image, str, str]]:
    out: dict[str, tuple[Image.Image, str, str]] = {}

    # 1. Shoji-Neon Vermilion/Amber Window (1x1)
    shoji_v = make_window_overlay("darkwood", "cream", style="shoji", sill_ramp="cedar", lit=True)
    _fill(shoji_v, 2, 1, 14, 2, rc("red", 4))  # glowing vermilion top neon bar
    _fill(shoji_v, 3, 3, 13, 5, rc("orange", 4))
    _set(shoji_v, 4, 4, rc("yellow", 5))
    _set(shoji_v, 11, 4, rc("yellow", 5))
    out["cp_nj_win_shoji_neon"] = (
        shoji_v,
        "window",
        "Neo-Japan warm amber shoji lattice window with vermilion neon lintel",
    )

    # 2. Cyber-Shoji Holographic Teal Window (1x1)
    shoji_c = Image.new("RGBA", (16, 16), TRANSPARENT)
    _fill(shoji_c, 2, 2, 14, 14, rc("kuro", 0))
    _fill(shoji_c, 3, 3, 13, 12, rc("teal", 3))
    _fill(shoji_c, 3, 3, 13, 5, rc("teal", 4))
    _fill(shoji_c, 4, 4, 8, 5, rc("teal", 5))
    # Kumiko dark lattice muntins
    for y in (5, 8, 10):
        _fill(shoji_c, 3, y, 13, y + 1, rc("kuro", 2))
    for x in (6, 9):
        _fill(shoji_c, x, 3, x + 1, 12, rc("kuro", 2))
    _fill(shoji_c, 2, 12, 14, 13, rc("kawara", 5))
    _fill(shoji_c, 2, 13, 14, 14, rc("red", 3))
    out["cp_nj_win_shoji_cyan"] = (
        shoji_c,
        "window",
        "Neo-Japan holographic cyan shoji lattice window",
    )

    # 3. Koushi Timber Grille Window with Warm Izakaya Backlight (1x1)
    koushi = Image.new("RGBA", (16, 16), TRANSPARENT)
    _fill(koushi, 1, 1, 15, 3, rc("darkwood", 1))
    _fill(koushi, 2, 2, 14, 3, rc("cedar", 5))
    _fill(koushi, 2, 3, 14, 14, rc("darkwood", 1))
    _fill(koushi, 3, 4, 13, 13, rc("red", 1))
    _fill(koushi, 4, 6, 12, 11, rc("orange", 3))
    _fill(koushi, 6, 7, 10, 10, rc("yellow", 4))
    for x in range(3, 13, 2):
        _fill(koushi, x, 4, x + 1, 13, rc("cedar", 3))
        _set(koushi, x, 4, rc("cedar", 5))
    _fill(koushi, 3, 8, 13, 9, rc("darkwood", 2))
    _fill(koushi, 1, 13, 15, 14, rc("cedar", 4))
    _fill(koushi, 1, 14, 15, 15, rc("darkwood", 1))
    out["cp_nj_win_koushi_lit"] = (
        koushi,
        "window",
        "Neo-Japan wooden koushi grille window with warm izakaya glow",
    )

    # 4. Neo-Manshon Cyber Balcony Window (1x1)
    balc = Image.new("RGBA", (16, 16), TRANSPARENT)
    _fill(balc, 2, 1, 14, 10, rc("kuro", 1))
    _fill(balc, 3, 2, 13, 9, rc("glass", 2))
    _fill(balc, 4, 4, 7, 9, rc("orange", 4))
    _fill(balc, 7, 2, 9, 9, rc("kawara", 3))
    _set(balc, 10, 4, rc("glass", 6))
    _set(balc, 11, 3, rc("glass", 6))
    # Projecting 3/4 dark kawara & teal-neon balcony rail
    _fill(balc, 0, 8, 16, 15, rc("kuro", 0))
    _fill(balc, 1, 8, 15, 9, rc("kawara", 6))
    _fill(balc, 1, 9, 15, 13, rc("kawara", 2))
    for x in (4, 8, 12):
        _fill(balc, x, 9, x + 1, 13, rc("kuro", 1))
    _fill(balc, 1, 12, 15, 13, rc("teal", 4))
    _fill(balc, 1, 13, 15, 14, rc("red", 3))
    out["cp_nj_win_balc_neon"] = (
        balc,
        "window",
        "Neo-Japan projecting cyber-manshon balcony with teal & vermilion neon rail",
    )

    # 5. Izakaya / Ramen Counter Display Window (2x1)
    iz_win = Image.new("RGBA", (32, 16), TRANSPARENT)
    _fill(iz_win, 1, 1, 31, 3, rc("kawara", 1))
    _fill(iz_win, 2, 1, 30, 2, rc("kawara", 5))  # mini tiled window hood
    _fill(iz_win, 2, 3, 30, 14, rc("darkwood", 1))
    _fill(iz_win, 3, 4, 29, 12, rc("orange", 3))
    _fill(iz_win, 3, 4, 29, 6, rc("red", 2))
    _fill(iz_win, 4, 6, 28, 9, rc("yellow", 4))
    # Bottle silhouettes & counter bar inside window
    _fill(iz_win, 3, 10, 29, 12, rc("cedar", 3))
    for bx, bc in ((6, rc("teal", 4)), (9, rc("green", 4)), (19, rc("red", 4)), (22, rc("teal", 5)), (25, rc("yellow", 5))):
        _fill(iz_win, bx, 8, bx + 2, 10, bc)
    # Timber vertical mullions
    for mx in (11, 15, 16, 21):
        _fill(iz_win, mx, 4, mx + 1, 12, rc("darkwood", 2))
    _fill(iz_win, 1, 12, 31, 13, rc("cedar", 5))
    _fill(iz_win, 1, 13, 31, 14, rc("teal", 3))
    _fill(iz_win, 1, 14, 31, 15, rc("darkwood", 1))
    out["cp_nj_win_izakaya_2x1"] = (
        iz_win,
        "window",
        "Neo-Japan 2x1 glowing ramen/izakaya counter window with kawara lintel",
    )

    return out


def _build_neojapan_doors() -> dict[str, tuple[Image.Image, str, str]]:
    out: dict[str, tuple[Image.Image, str, str]] = {}

    # 1. Glowing Vermilion Ramen Noren Storefront (2x1, flush at y=15)
    noren = Image.new("RGBA", (32, 16), TRANSPARENT)
    dw_dk, dw_mid = rc("darkwood", 1), rc("darkwood", 3)
    cd_lo, cd_mid, cd_hi = rc("cedar", 1), rc("cedar", 3), rc("cedar", 5)
    rd_dk, rd_mid, rd_hi = rc("red", 1), rc("red", 3), rc("red", 4)
    or_hi, yl_hi = rc("orange", 4), rc("yellow", 5)

    # Outer timber portal & threshold flush at y=14..15
    _fill(noren, 1, 0, 31, 16, dw_dk)
    _fill(noren, 2, 2, 30, 14, cd_lo)
    _fill(noren, 1, 14, 31, 15, rc("kuro", 5))
    _fill(noren, 1, 15, 31, 16, rc("kuro", 1))
    # Teal cyber neon bar tucked beneath cedar noren pole (y=1..2)
    _fill(noren, 2, 0, 30, 1, cd_hi)
    _fill(noren, 2, 1, 30, 2, rc("teal", 4))
    # Warm backlit sliding shoji door visible below noren (y=8..14)
    _fill(noren, 3, 8, 29, 14, dw_mid)
    for gx in (4, 8, 12, 18, 22, 26):
        _fill(noren, gx, 9, gx + 2, 12, or_hi)
        _set(noren, gx, 9, yl_hi)
    _fill(noren, 15, 8, 17, 14, dw_dk)
    # 4 vermilion noren curtain flaps (y=2..9)
    for idx, (px0, px1) in enumerate(((3, 9), (10, 16), (17, 23), (24, 29))):
        _fill(noren, px0, 2, px1, 9, rd_mid)
        _fill(noren, px0, 2, px1, 3, rd_hi)
        _fill(noren, px0, 8, px1, 9, rd_dk)
        cx = (px0 + px1) // 2
        # Crisp geometric ramen-spiral / crest dot motif
        _fill(noren, cx - 1, 4, cx + 1, 6, rc("cream", 6))
        if idx in (1, 2):
            _set(noren, cx, 5, or_hi)
        _fill(noren, px0, 9, px1, 10, dw_dk)
    # Glowing amber slits between noren flaps
    for sx in (9, 16, 23):
        _fill(noren, sx, 2, sx + 1, 9, yl_hi)
    out["cp_nj_door_noren_ramen_2x1"] = (
        noren,
        "door",
        "Neo-Japan glowing vermilion ramen noren curtain entrance 2x1",
    )

    # 2. Izakaya Dark Timber & Mini-Chochin Storefront Entrance (2x1)
    iz_door = Image.new("RGBA", (32, 16), TRANSPARENT)
    _fill(iz_door, 1, 0, 31, 16, rc("darkwood", 1))
    # Top dark kawara eave strip
    _fill(iz_door, 1, 0, 31, 2, rc("kawara", 4))
    _fill(iz_door, 1, 2, 31, 3, rc("kawara", 1))
    # Asymmetric cedar kumiko sliding entrance (x=3..22) + glowing lantern alcove (x=23..29)
    _fill(iz_door, 3, 3, 22, 14, cd_mid)
    for gx in (4, 8, 13, 17):
        _fill(iz_door, gx, 4, gx + 3, 10, rc("orange", 4))
        _fill(iz_door, gx, 7, gx + 3, 8, cd_lo)
    _fill(iz_door, 11, 3, 13, 14, rc("darkwood", 1))
    # Side alcove with hanging glowing vermilion lantern
    _fill(iz_door, 22, 3, 30, 14, rc("kuro", 1))
    _fill(iz_door, 25, 3, 27, 5, rc("darkwood", 2))
    _fill(iz_door, 24, 5, 28, 11, rc("red", 3))
    _fill(iz_door, 25, 6, 27, 10, rc("orange", 4))
    _set(iz_door, 25, 7, rc("yellow", 5))
    _fill(iz_door, 25, 11, 27, 12, rc("darkwood", 2))
    # Threshold step
    _fill(iz_door, 1, 14, 31, 15, rc("stone", 5))
    _fill(iz_door, 1, 15, 31, 16, rc("kuro", 1))
    out["cp_nj_door_izakaya_2x1"] = (
        iz_door,
        "door",
        "Neo-Japan izakaya sliding cedar lattice door with alcove chochin lantern 2x1",
    )

    # 3. Cyber-Hikido Alley Sliding Door (1x1)
    hikido = make_door_overlay("darkwood", "cedar", width_tiles=1, style="sliding_jp", canopy_ramp="kawara")
    # Upgrade interior panes to warm neon amber + add teal biometric lock pad on jamb
    for gx in (5, 8):
        _fill(hikido, gx, 4, gx + 2, 7, rc("orange", 4))
        _fill(hikido, gx, 8, gx + 2, 11, rc("orange", 3))
    _set(hikido, 12, 8, rc("teal", 5))
    _set(hikido, 12, 9, rc("red", 4))
    out["cp_nj_door_hikido_1x1"] = (
        hikido,
        "door",
        "Neo-Japan 1x1 cyber-hikido alley door with teal biometric lock",
    )

    # 4. Grand Cyber-Shrine / Neo-Ryokan Torii Portal (2x2, 32x32)
    shrine = make_door_overlay(
        "darkwood", "cedar", width_tiles=2, height_tiles=2, style="sliding_jp", canopy_ramp="kawara",
    )
    # Vermilion torii jamb pillars + kawara stepped lintel + teal cyber emblem
    _fill(shrine, 1, 0, 31, 2, rc("kawara", 5))
    _fill(shrine, 1, 2, 31, 4, rc("red", 3))
    _fill(shrine, 2, 4, 5, 30, rc("red", 3))
    _fill(shrine, 3, 4, 4, 30, rc("red", 4))
    _fill(shrine, 27, 4, 30, 30, rc("red", 3))
    _fill(shrine, 27, 4, 28, 30, rc("red", 4))
    _fill(shrine, 13, 5, 19, 9, rc("kuro", 1))
    _fill(shrine, 14, 6, 18, 8, rc("teal", 5))
    out["cp_nj_door_shrine_2x2"] = (
        shrine,
        "door",
        "Neo-Japan 2x2 grand cyber-shrine vermilion portal with double kumiko doors",
    )

    return out


def _build_neojapan_awnings_signs_props() -> dict[str, tuple[Image.Image, str, str]]:
    out: dict[str, tuple[Image.Image, str, str]] = {}

    # Awnings (2)
    # 1. Traditional dark cyber-kawara tiled eave overhang (hisashi) with vermilion underglow
    kaw_awn = Image.new("RGBA", (32, 16), TRANSPARENT)
    _fill(kaw_awn, 1, 3, 31, 4, rc("kawara", 0))
    for y in range(4, 10):
        for x in range(1, 31):
            rib = x % 4
            col = rc("kawara", 5) if (rib == 1 and y < 7) else (rc("kawara", 1) if rib == 0 else rc("kawara", 3))
            _set(kaw_awn, x, y, col)
    # Round nokimarugawara eave discs + glowing vermilion neon tube beneath fascia
    _fill(kaw_awn, 1, 10, 31, 11, rc("kawara", 1))
    for rx in range(2, 30, 4):
        _set(kaw_awn, rx, 10, rc("kawara", 6))
        _set(kaw_awn, rx + 1, 10, rc("kawara", 4))
    _fill(kaw_awn, 2, 11, 30, 12, rc("red", 4))
    _fill(kaw_awn, 3, 12, 29, 13, rc("darkwood", 1))
    out["cp_nj_awning_kawara_2x1"] = (
        kaw_awn,
        "awning",
        "Neo-Japan projecting dark kawara tiled eave canopy with vermilion neon underglow 2x1",
    )

    # 2. Vermilion & darkwood ribbed Neo-Tokyo shop canopy with teal cyber rim
    verm_awn = make_awning_overlay("red", "darkwood", width_tiles=2, striped=True)
    _fill(verm_awn, 1, 10, 31, 11, rc("teal", 4))
    out["cp_nj_awning_vermilion_2x1"] = (
        verm_awn,
        "awning",
        "Neo-Japan vermilion & darkwood striped shop awning with teal neon trim 2x1",
    )

    # Signs (3)
    # 1. Chochin Lantern Row on continuous darkwood/teal conduit beam (2x1)
    chochin = Image.new("RGBA", (32, 16), TRANSPARENT)
    _fill(chochin, 1, 2, 31, 3, rc("darkwood", 1))
    _fill(chochin, 1, 3, 31, 4, rc("cedar", 5))
    _fill(chochin, 1, 4, 31, 5, rc("teal", 3))
    for idx, cx in enumerate((6, 16, 26)):
        _fill(chochin, cx - 2, 4, cx + 2, 6, rc("kuro", 0))
        _fill(chochin, cx - 3, 6, cx + 3, 13, rc("red", 1))
        _fill(chochin, cx - 2, 6, cx + 2, 13, rc("red", 3))
        _fill(chochin, cx - 3, 7, cx + 3, 12, rc("red", 4))
        _fill(chochin, cx - 1, 7, cx + 1, 11, rc("orange", 4))
        _set(chochin, cx, 8, rc("yellow", 5))
        if idx == 1:
            _set(chochin, cx - 1, 9, rc("teal", 5))
        _fill(chochin, cx - 2, 13, cx + 2, 14, rc("kuro", 0))
        _fill(chochin, cx - 1, 14, cx + 1, 15, rc("red", 4))
    out["cp_nj_sign_chochin_2x1"] = (
        chochin,
        "sign",
        "Neo-Japan row of 3 glowing vermilion chochin lanterns on cyber conduit beam 2x1",
    )

    # 2. Vertical Neo-Tokyo Sode-Kanban Neon Blade Sign (1x2)
    blade = make_sign_overlay("kuro", "orange", width_tiles=1, height_tiles=2, vertical=True)
    _fill(blade, 4, 2, 12, 30, rc("red", 2))
    _fill(blade, 4, 2, 5, 30, rc("red", 4))
    _fill(blade, 11, 2, 12, 30, rc("teal", 5))
    for gy in (5, 10, 15, 20, 25):
        _fill(blade, 6, gy, 10, gy + 3, rc("yellow", 5) if gy % 10 == 5 else rc("orange", 4))
        _set(blade, 7, gy + 1, rc("red", 1))
    # Left wall mounting brackets
    for by in (6, 23):
        _fill(blade, 0, by, 4, by + 3, rc("steel", 1))
        _fill(blade, 1, by + 1, 3, by + 2, rc("steel", 5))
    out["cp_nj_sign_blade_red_1x2"] = (
        blade,
        "sign",
        "Neo-Japan vertical vermilion & teal cyber-kanji blade sign 1x2",
    )

    # 3. Horizontal Ramen/Izakaya Neon Fascia Signboard (2x1)
    ramen_s = make_sign_overlay("kuro", "cream", width_tiles=2, height_tiles=1, vertical=False)
    _fill(ramen_s, 2, 4, 30, 5, rc("red", 4))
    _fill(ramen_s, 2, 11, 30, 12, rc("teal", 4))
    # Abstract glowing ramen bowl icon on left (x=4..10)
    _fill(ramen_s, 4, 8, 10, 10, rc("red", 4))
    _fill(ramen_s, 5, 7, 9, 8, rc("yellow", 5))
    _set(ramen_s, 6, 6, rc("teal", 5))
    _set(ramen_s, 8, 6, rc("teal", 5))
    out["cp_nj_sign_ramen_2x1"] = (
        ramen_s,
        "sign",
        "Neo-Japan illuminated ramen/izakaya neon fascia signboard 2x1",
    )

    # Props (4 — all grounded down to bottom row, single 8-connected component)
    # 1. Signature Rooftop Neo-Torii Cyber-Shrine Signal Mast (2x2, 32x32)
    torii = Image.new("RGBA", (32, 32), TRANSPARENT)
    # Grounded steel & kawara base plinths + connecting conduit deck (y=26..31)
    _fill(torii, 3, 27, 29, 32, rc("kuro", 1))
    _fill(torii, 4, 28, 28, 31, rc("kawara", 3))
    _fill(torii, 5, 25, 11, 31, rc("kuro", 0))
    _fill(torii, 6, 26, 10, 30, rc("ibushi", 4))
    _fill(torii, 21, 25, 27, 31, rc("kuro", 0))
    _fill(torii, 22, 26, 26, 30, rc("ibushi", 4))
    # Twin vermilion torii columns (x=7..10, x=22..25, y=8..26)
    _fill(torii, 7, 8, 10, 26, rc("red", 2))
    _fill(torii, 7, 8, 9, 26, rc("red", 4))
    _fill(torii, 22, 8, 25, 26, rc("red", 2))
    _fill(torii, 22, 8, 24, 26, rc("red", 4))
    # Top curved kasagi lintel (dark kawara cap + vermilion beam) & lower nuki crossbeam
    _fill(torii, 2, 5, 30, 7, rc("kawara", 5))
    _fill(torii, 1, 4, 4, 6, rc("kawara", 6))
    _fill(torii, 28, 4, 31, 6, rc("kawara", 6))
    _fill(torii, 3, 7, 29, 9, rc("red", 4))
    _fill(torii, 5, 12, 27, 14, rc("red", 3))
    # Central holographic teal relay spire rising from base deck through torii center (x=15..17, y=1..28)
    _fill(torii, 15, 1, 17, 28, rc("steel", 2))
    _fill(torii, 15, 2, 16, 27, rc("teal", 4))
    _fill(torii, 13, 9, 19, 12, rc("teal", 5))  # central gakuzuka cyber tablet
    _set(torii, 15, 1, rc("orange", 5))
    _set(torii, 16, 1, rc("yellow", 5))
    out["cp_nj_prop_torii_mast_2x2"] = (
        torii,
        "prop",
        "Neo-Japan grounded rooftop Neo-Torii cyber-shrine signal mast 2x2",
    )

    # 2. Cyber-Pagoda Sorin Spire Mast (1x2, 16x32)
    pagoda = Image.new("RGBA", (16, 32), TRANSPARENT)
    # Grounded ibushi server pedestal (y=23..31)
    _fill(pagoda, 3, 23, 13, 32, rc("kuro", 0))
    _fill(pagoda, 4, 24, 12, 27, rc("kawara", 5))
    _fill(pagoda, 4, 27, 12, 31, rc("ibushi", 3))
    _fill(pagoda, 6, 28, 10, 30, rc("teal", 4))
    # Central mast + 3 tiered dark-kawara & neon pagoda rings
    _fill(pagoda, 7, 1, 9, 24, rc("steel", 2))
    for ry, rw in ((19, 6), (13, 5), (7, 4)):
        _fill(pagoda, 8 - rw, ry, 8 + rw, ry + 2, rc("kawara", 1))
        _fill(pagoda, 8 - rw + 1, ry, 8 + rw - 1, ry + 1, rc("kawara", 5))
        _fill(pagoda, 8 - rw + 1, ry + 2, 8 + rw - 1, ry + 3, rc("red", 4))
    _set(pagoda, 7, 4, rc("teal", 5))
    _set(pagoda, 8, 4, rc("teal", 5))
    _fill(pagoda, 7, 1, 9, 3, rc("orange", 4))
    out["cp_nj_prop_pagoda_spire_1x2"] = (
        pagoda,
        "prop",
        "Neo-Japan grounded rooftop cyber-pagoda tiered relay spire 1x2",
    )

    # 3. Stacked Japanese Shitsugaiki AC Condenser Pair (1x1)
    ac = make_rooftop_prop("hvac", main_ramp="ibushi", accent_ramp="steel")
    _fill(ac, 2, 2, 14, 15, rc("kuro", 1))
    _fill(ac, 3, 3, 13, 5, rc("ibushi", 6))
    for fy in (5, 10):
        _fill(ac, 3, fy, 13, fy + 4, rc("ibushi", 4))
        _fill(ac, 4, fy + 1, 8, fy + 3, rc("kuro", 0))
        _set(ac, 5, fy + 1, rc("steel", 4))
        _set(ac, 10, fy + 1, rc("teal", 4))
        _set(ac, 11, fy + 2, rc("red", 4))
    _fill(ac, 2, 14, 14, 16, rc("kuro", 0))
    out["cp_nj_prop_ac_stack_1x1"] = (
        ac,
        "prop",
        "Neo-Japan grounded twin stacked shitsugaiki AC condenser unit 1x1",
    )

    # 4. Cyber-Hokora Rooftop Utility Shrine & Server Cooler (2x1)
    hokora = Image.new("RGBA", (32, 16), TRANSPARENT)
    _fill(hokora, 2, 12, 30, 16, rc("kuro", 1))
    _fill(hokora, 3, 13, 29, 15, rc("ibushi", 3))
    # Left cyber-hokora mini pitched kawara hood (x=3..16)
    _fill(hokora, 3, 3, 16, 6, rc("kawara", 1))
    _fill(hokora, 4, 2, 15, 5, rc("kawara", 5))
    _fill(hokora, 4, 6, 15, 13, rc("darkwood", 2))
    _fill(hokora, 6, 7, 13, 12, rc("red", 3))
    _fill(hokora, 8, 8, 11, 11, rc("teal", 5))
    # Connecting coolant pipes + right condenser bank (x=15..29)
    _fill(hokora, 15, 9, 19, 12, rc("red", 4))
    _fill(hokora, 18, 4, 29, 13, rc("ibushi", 1))
    _fill(hokora, 19, 5, 28, 8, rc("ibushi", 5))
    _fill(hokora, 19, 8, 28, 12, rc("ibushi", 3))
    for gx in (20, 23, 26):
        _fill(hokora, gx, 9, gx + 2, 11, rc("teal", 4))
    out["cp_nj_prop_holo_shrine_2x1"] = (
        hokora,
        "prop",
        "Neo-Japan grounded rooftop cyber-hokora server shrine & cooler skid 2x1",
    )

    return out


def build_neojapan() -> dict[str, tuple[Image.Image, str, str]]:
    parts: dict[str, tuple[Image.Image, str, str]] = {}
    for fn in (
        _build_neojapan_deck,
        _build_neojapan_walls,
        _build_neojapan_windows,
        _build_neojapan_doors,
        _build_neojapan_awnings_signs_props,
    ):
        parts.update(fn())
    return parts


# ===========================================================================
# DISTRICT 2: CANAL INDUSTRIAL (`canal_industrial`, prefix `cp_ci_`, 42 parts)
# ===========================================================================

def _build_canal_deck() -> dict[str, tuple[Image.Image, str, str]]:
    """Armored steel & dark tarmac industrial roof deck 9-slice with hazard yellow chevrons."""
    out: dict[str, tuple[Image.Image, str, str]] = {}
    deck = make_parapet_deck_9slice(
        "tarmac", "steel", deck_style="metal", parapet_thick=3, trim_ramp="steel",
    )
    st_out, st_mid, st_hi = rc("steel", 0), rc("steel", 3), rc("steel", 5)
    or_mid, or_hi = rc("orange", 3), rc("orange", 4)

    # Rivet studs along north parapet coping
    for k in ("n", "nw", "ne"):
        im = deck[k]
        x0 = 3 if "w" in k else 1
        x1 = 13 if "e" in k else 16
        for rx in range(x0, x1, 4):
            _set(im, rx, 1, st_hi)
            _set(im, min(15, rx + 2), 2, st_mid)

    # Hazard yellow-black warning chevrons along south industrial parapet lip
    for k in ("s", "sw", "se"):
        im = deck[k]
        x0 = 3 if "w" in k else 0
        x1 = 13 if "e" in k else 16
        _hazard_band(im, x0, 13, x1, 15, stripe_w=2)

    # Corner steel bumper plates with orange clearance LEDs
    for ck, cx, cy in (("nw", 2, 2), ("ne", 13, 2), ("sw", 2, 13), ("se", 13, 13)):
        _set(deck[ck], cx, cy, or_hi)

    # Industrial grated furnace-vent hatch on cB
    cB = deck["cB"]
    _fill(cB, 3, 3, 13, 13, st_out)
    _fill(cB, 4, 4, 12, 12, st_mid)
    for gy in (5, 7, 9):
        _fill(cB, 5, gy, 11, gy + 1, rc("asphalt", 0))
    _set(cB, 6, 7, or_hi)
    _set(cB, 9, 7, or_mid)

    for k, im in deck.items():
        out[f"cp_ci_deck_{k}"] = (
            im,
            _deck_role(k),
            f"Canal Industrial armored steel & hazard-striped flat roof deck ({k})",
        )
    return out


def _build_canal_walls() -> dict[str, tuple[Image.Image, str, str]]:
    out: dict[str, tuple[Image.Image, str, str]] = {}

    # Wall Set 1: Corrugated armored steel ribbing with hazard-striped dock plinth
    corr = make_wall_set("steel", "asphalt", texture="corrugated", plinth_ramp="asphalt")
    st_lo, st_mid, st_hi = rc("steel", 1), rc("steel", 2), rc("steel", 4)
    for k, im in corr.items():
        is_gf = k.startswith("gf_")
        y_end = 11 if is_gf else 15
        x0 = 2 if k.endswith("l") else 0
        x1 = 14 if k.endswith("r") else 16
        # Darker industrial armored steel tone
        for y in range(2, y_end):
            for x in range(x0, x1):
                col = st_lo if x % 3 == 0 else (st_hi if x % 3 == 1 else st_mid)
                _set(im, x, y, col)
        # Riveted horizontal girder band at y=1..2
        _fill(im, x0, 1, x1, 2, rc("asphalt", 3))
        for rx in range(x0 + 1, x1, 4):
            _set(im, rx, 1, rc("steel", 5))
        if k == "mB":
            # Rust/coolant weathering patch + orange inspection tag
            _fill(im, 5, 7, 10, 12, rc("cha", 2))
            _set(im, 6, 8, rc("orange", 3))
            _set(im, 8, 10, rc("orange", 2))
        if is_gf:
            _hazard_band(im, x0, 11, x1, 13, stripe_w=2)
            _fill(im, x0, 13, x1, 15, rc("asphalt", 2))
            _fill(im, x0, 15, x1, 16, rc("asphalt", 0))

    for k, im in corr.items():
        out[f"cp_ci_wall_corrugated_{k}"] = (
            im,
            _wall_role(k),
            f"Canal Industrial corrugated armored steel wall with hazard plinth ({k})",
        )

    # Wall Set 2: Dark concrete/tarmac bunker panels with vertical pipe seam & bolt ties
    bunker = make_wall_set("tarmac", "steel", texture="concrete_panel", plinth_ramp="asphalt")
    for k, im in bunker.items():
        is_gf = k.startswith("gf_")
        x0 = 2 if k.endswith("l") else 0
        x1 = 14 if k.endswith("r") else 16
        # Form-tie bolt indentations
        for bx in (x0 + 2, x1 - 3):
            if x0 < bx < x1:
                _set(im, bx, 4, rc("asphalt", 0))
                _set(im, bx, 9, rc("asphalt", 0))
        if k == "mB":
            # Vertical armored conduit pipe + yellow clamp
            _fill(im, 7, 1, 9, 15, rc("steel", 3))
            _fill(im, 7, 1, 8, 15, rc("steel", 5))
            _fill(im, 6, 6, 10, 8, rc("yellow", 4))
        if is_gf:
            _fill(im, x0, 10, x1, 11, rc("steel", 4))
            _fill(im, x0, 11, x1, 15, rc("asphalt", 1))
            _set(im, (x0 + x1) // 2, 12, rc("yellow", 4))

    for k, im in bunker.items():
        out[f"cp_ci_wall_bunker_{k}"] = (
            im,
            _wall_role(k),
            f"Canal Industrial dark concrete bunker slab wall ({k})",
        )

    return out


def _build_canal_windows() -> dict[str, tuple[Image.Image, str, str]]:
    out: dict[str, tuple[Image.Image, str, str]] = {}

    # 1. Heavy Armored Exhaust Louver Vent with Orange Furnace Backlight (1x1)
    louver = make_window_overlay("steel", "glass", style="louver", sill_ramp="asphalt")
    for y in (5, 7, 9, 11):
        _fill(louver, 4, y, 12, y + 1, rc("orange", 3) if y < 9 else rc("orange", 4))
    _hazard_band(louver, 3, 12, 13, 14, stripe_w=2)
    out["cp_ci_win_louver"] = (
        louver,
        "window",
        "Canal Industrial armored steel exhaust louver with furnace glow & hazard sill",
    )

    # 2. Wire-Mesh Factory Foundry Window (1x1)
    wire = Image.new("RGBA", (16, 16), TRANSPARENT)
    _fill(wire, 2, 2, 14, 14, rc("asphalt", 0))
    _fill(wire, 3, 3, 13, 12, rc("orange", 2))
    _fill(wire, 4, 5, 12, 11, rc("orange", 4))
    _fill(wire, 5, 7, 11, 10, rc("yellow", 4))
    # Steel safety mesh cross-bars
    for x in (5, 8, 11):
        _fill(wire, x, 3, x + 1, 12, rc("steel", 2))
    for y in (6, 9):
        _fill(wire, 3, y, 13, y + 1, rc("steel", 2))
    _fill(wire, 2, 12, 14, 13, rc("steel", 4))
    out["cp_ci_win_wireglass"] = (
        wire,
        "window",
        "Canal Industrial wire-mesh foundry safety window",
    )

    # 3. Twin Pressurized Canal-Lock Portholes (1x1)
    port = Image.new("RGBA", (16, 16), TRANSPARENT)
    _fill(port, 1, 4, 15, 12, rc("steel", 1))
    _fill(port, 2, 5, 14, 11, rc("steel", 3))
    for px0 in (2, 9):
        _fill(port, px0, 5, px0 + 5, 11, rc("asphalt", 0))
        _fill(port, px0 + 1, 6, px0 + 4, 10, rc("teal", 3))
        _set(port, px0 + 1, 6, rc("teal", 5))
    out["cp_ci_win_porthole"] = (
        port,
        "window",
        "Canal Industrial twin pressurized bulkhead porthole windows",
    )

    # 4. Wall Cooling-Pipe Manifold & Gauge Slit Window (1x1)
    pipes_w = Image.new("RGBA", (16, 16), TRANSPARENT)
    _fill(pipes_w, 2, 1, 14, 15, rc("asphalt", 0))
    _fill(pipes_w, 3, 2, 13, 14, rc("tarmac", 2))
    # Twin vertical coolant pipes on left + glowing slit gauge on right
    for px0 in (3, 6):
        _fill(pipes_w, px0, 1, px0 + 2, 15, rc("steel", 3))
        _fill(pipes_w, px0, 1, px0 + 1, 15, rc("steel", 5))
    _fill(pipes_w, 3, 7, 8, 9, rc("orange", 4))  # valve wheel
    _fill(pipes_w, 9, 3, 12, 13, rc("orange", 3))
    _fill(pipes_w, 10, 4, 11, 12, rc("yellow", 5))
    out["cp_ci_win_pipes_1x1"] = (
        pipes_w,
        "window",
        "Canal Industrial vertical cooling pipe manifold & lit pressure slit bay",
    )

    # 5. Reinforced Factory Clerestory Ribbon Window (2x1)
    foundry = Image.new("RGBA", (32, 16), TRANSPARENT)
    _fill(foundry, 1, 2, 31, 14, rc("asphalt", 0))
    _fill(foundry, 2, 3, 30, 12, rc("orange", 3))
    _fill(foundry, 2, 3, 30, 5, rc("orange", 1))
    _fill(foundry, 3, 6, 29, 11, rc("yellow", 4))
    for mx in (8, 15, 16, 23):
        _fill(foundry, mx, 3, mx + 1, 12, rc("steel", 2))
    _fill(foundry, 2, 7, 30, 8, rc("steel", 2))
    _fill(foundry, 1, 12, 31, 13, rc("steel", 5))
    _hazard_band(foundry, 1, 13, 31, 14, stripe_w=2)
    out["cp_ci_win_foundry_2x1"] = (
        foundry,
        "window",
        "Canal Industrial 2x1 reinforced factory clerestory window with amber crane-bay glow",
    )

    return out


def _build_canal_doors() -> dict[str, tuple[Image.Image, str, str]]:
    out: dict[str, tuple[Image.Image, str, str]] = {}

    # 1. Heavy Roll-Up Freight Shutter with Hazard Yellow Safety Bar (2x1)
    shutter = make_door_overlay("asphalt", "steel", width_tiles=2, style="shutter", canopy_ramp="steel")
    _hazard_band(shutter, 4, 12, 28, 14, stripe_w=2)
    _fill(shutter, 28, 4, 30, 6, rc("orange", 4))
    out["cp_ci_door_shutter_2x1"] = (
        shutter,
        "door",
        "Canal Industrial 2x1 heavy corrugated freight roll-up shutter with hazard strip",
    )

    # 2. Armored Bulkhead Blast Door with Handwheel (1x1)
    blast1 = Image.new("RGBA", (16, 16), TRANSPARENT)
    _fill(blast1, 1, 0, 15, 16, rc("asphalt", 0))
    _hazard_band(blast1, 2, 1, 14, 3, stripe_w=2)
    _fill(blast1, 3, 3, 13, 14, rc("steel", 3))
    _fill(blast1, 4, 4, 12, 13, rc("tarmac", 3))
    # Central steel locking handwheel + orange beacon
    _fill(blast1, 6, 7, 10, 11, rc("steel", 5))
    _set(blast1, 7, 8, rc("orange", 4))
    _set(blast1, 8, 9, rc("asphalt", 0))
    _fill(blast1, 1, 14, 15, 15, rc("steel", 4))
    _fill(blast1, 1, 15, 15, 16, rc("asphalt", 0))
    out["cp_ci_door_blast_1x1"] = (
        blast1,
        "door",
        "Canal Industrial 1x1 armored bulkhead blast door with locking wheel",
    )

    # 3. Massive Interlocking Armored Blast Portal (2x2, 32x32)
    blast2 = Image.new("RGBA", (32, 32), TRANSPARENT)
    _fill(blast2, 1, 0, 31, 32, rc("asphalt", 0))
    _fill(blast2, 2, 1, 30, 4, rc("steel", 4))
    _hazard_band(blast2, 2, 4, 30, 6, stripe_w=2)
    # Hazard side bollards/jambs
    _hazard_band(blast2, 2, 6, 4, 30, stripe_w=2)
    _hazard_band(blast2, 28, 6, 30, 30, stripe_w=2)
    # Twin interlocking armored blast leaves (x=5..27, y=7..30)
    _fill(blast2, 5, 7, 27, 30, rc("steel", 2))
    _fill(blast2, 6, 8, 15, 29, rc("steel", 3))
    _fill(blast2, 17, 8, 26, 29, rc("steel", 3))
    # Armored amber slit visors + heavy hydraulic cross-bolts
    _fill(blast2, 8, 11, 13, 13, rc("orange", 4))
    _fill(blast2, 19, 11, 24, 13, rc("orange", 4))
    _fill(blast2, 7, 18, 25, 21, rc("steel", 5))
    _fill(blast2, 14, 17, 18, 22, rc("orange", 4))
    _fill(blast2, 1, 30, 31, 31, rc("steel", 5))
    _fill(blast2, 1, 31, 31, 32, rc("asphalt", 0))
    out["cp_ci_door_blast_2x2"] = (
        blast2,
        "door",
        "Canal Industrial 2x2 interlocking armored blast portal with hydraulic lock",
    )

    # 4. Tall Canal Warehouse Freight Bay Shutter with Hazard Bollards (2x2, 32x32)
    freight = make_door_overlay(
        "asphalt", "steel", width_tiles=2, height_tiles=2, style="shutter", canopy_ramp="steel",
    )
    _hazard_band(freight, 4, 24, 28, 26, stripe_w=2)
    # Warm interior loading bay light crack at bottom of shutter (y=26..29) + side yellow bollards
    _fill(freight, 4, 26, 28, 30, rc("orange", 3))
    _fill(freight, 6, 27, 26, 29, rc("yellow", 5))
    _fill(freight, 2, 23, 5, 31, rc("yellow", 4))
    _fill(freight, 27, 23, 30, 31, rc("yellow", 4))
    _fill(freight, 2, 25, 5, 27, rc("asphalt", 0))
    _fill(freight, 27, 25, 30, 27, rc("asphalt", 0))
    out["cp_ci_door_freight_2x2"] = (
        freight,
        "door",
        "Canal Industrial 2x2 tall warehouse freight shutter cracked with warm loading glow",
    )

    return out


def _build_canal_awnings_signs_props() -> dict[str, tuple[Image.Image, str, str]]:
    out: dict[str, tuple[Image.Image, str, str]] = {}

    # Awnings (2)
    # 1. Corrugated Steel Loading-Dock Hood with Hazard Clearance Bar (2x1)
    st_awn = Image.new("RGBA", (32, 16), TRANSPARENT)
    # Diagonal steel tie-rods anchored at y=2..5
    for tx in (5, 26):
        _fill(st_awn, tx, 2, tx + 2, 6, rc("steel", 1))
        _set(st_awn, tx, 2, rc("steel", 5))
    _fill(st_awn, 1, 5, 31, 11, rc("asphalt", 0))
    for y in range(6, 10):
        for x in range(2, 30):
            _set(st_awn, x, y, rc("steel", 5) if x % 3 == 1 else rc("steel", 3))
    _hazard_band(st_awn, 1, 10, 31, 12, stripe_w=2)
    _fill(st_awn, 2, 12, 30, 13, rc("asphalt", 0))
    out["cp_ci_awning_steel_2x1"] = (
        st_awn,
        "awning",
        "Canal Industrial cantilevered corrugated steel dock hood with hazard bar 2x1",
    )

    # 2. Horizontal Cooling-Pipe & Catwalk Grate Canopy (2x1)
    pipe_awn = Image.new("RGBA", (32, 16), TRANSPARENT)
    _fill(pipe_awn, 1, 4, 31, 13, rc("asphalt", 0))
    # Twin horizontal insulated steel pipes + orange valve flanges
    _fill(pipe_awn, 2, 5, 30, 7, rc("steel", 5))
    _fill(pipe_awn, 2, 7, 30, 8, rc("steel", 2))
    _fill(pipe_awn, 2, 9, 30, 11, rc("steel", 4))
    for vx in (8, 16, 24):
        _fill(pipe_awn, vx, 4, vx + 2, 12, rc("orange", 4))
    # Underside floodlight dots
    for lx in (5, 13, 21, 27):
        _set(pipe_awn, lx, 12, rc("yellow", 5))
    out["cp_ci_awning_pipe_2x1"] = (
        pipe_awn,
        "awning",
        "Canal Industrial horizontal cooling-pipe manifold & floodlight canopy 2x1",
    )

    # Signs (3)
    # 1. Hazard-Framed Dock Sector Stencil Board (2x1)
    haz_sign = Image.new("RGBA", (32, 16), TRANSPARENT)
    _fill(haz_sign, 1, 3, 31, 13, rc("asphalt", 0))
    _hazard_band(haz_sign, 2, 4, 30, 5, stripe_w=2)
    _hazard_band(haz_sign, 2, 11, 30, 12, stripe_w=2)
    _fill(haz_sign, 2, 5, 30, 11, rc("tarmac", 0))
    # Glowing orange/yellow industrial sector glyphs
    _fill(haz_sign, 4, 6, 9, 10, rc("orange", 4))
    _fill(haz_sign, 5, 7, 8, 9, rc("yellow", 5))
    for gx in (12, 16, 20, 24):
        _fill(haz_sign, gx, 6, gx + 3, 10, rc("yellow", 4))
        _set(haz_sign, gx + 1, 8, rc("tarmac", 0))
    out["cp_ci_sign_hazard_2x1"] = (
        haz_sign,
        "sign",
        "Canal Industrial hazard-framed dock sector LED stencil board 2x1",
    )

    # 2. Vertical Dockyard Crane-Bay & Pressure Pillar Sign (1x2)
    v_stencil = make_sign_overlay("asphalt", "yellow", width_tiles=1, height_tiles=2, vertical=True)
    _hazard_band(v_stencil, 4, 2, 12, 5, stripe_w=2)
    _hazard_band(v_stencil, 4, 27, 12, 30, stripe_w=2)
    for gy, col in ((7, rc("orange", 4)), (12, rc("yellow", 5)), (17, rc("yellow", 4)), (22, rc("orange", 4))):
        _fill(v_stencil, 5, gy, 11, gy + 3, col)
    for by in (6, 23):
        _fill(v_stencil, 0, by, 4, by + 3, rc("steel", 1))
        _fill(v_stencil, 1, by + 1, 3, by + 2, rc("steel", 4))
    out["cp_ci_sign_stencil_1x2"] = (
        v_stencil,
        "sign",
        "Canal Industrial vertical hazard & pressure-gauge dockyard blade sign 1x2",
    )

    # 3. Caged Rotary Warning Beacon & Klaxon Placard (1x1)
    beacon = Image.new("RGBA", (16, 16), TRANSPARENT)
    _fill(beacon, 3, 3, 13, 13, rc("asphalt", 0))
    _hazard_band(beacon, 4, 4, 12, 12, stripe_w=2)
    _fill(beacon, 5, 5, 11, 11, rc("steel", 1))
    _fill(beacon, 6, 6, 10, 10, rc("orange", 4))
    _fill(beacon, 7, 6, 9, 9, rc("yellow", 5))
    out["cp_ci_sign_beacon_1x1"] = (
        beacon,
        "sign",
        "Canal Industrial caged rotary amber strobe beacon placard 1x1",
    )

    # Props (4 — all grounded & single 8-connected component)
    # 1. Grounded Rooftop Rotary Exhaust Turbine Ventilator (1x1)
    turb = Image.new("RGBA", (16, 16), TRANSPARENT)
    _fill(turb, 2, 12, 14, 16, rc("asphalt", 0))
    _fill(turb, 3, 13, 13, 15, rc("steel", 3))
    _fill(turb, 4, 9, 12, 13, rc("tarmac", 2))
    # Ribbed spherical/cylindrical spinning turbine head (y=2..10)
    _fill(turb, 3, 3, 13, 10, rc("steel", 0))
    _fill(turb, 5, 2, 11, 3, rc("steel", 4))
    for rx in range(4, 12):
        col = rc("steel", 6) if rx % 2 == 0 else rc("steel", 2)
        _fill(turb, rx, 3, rx + 1, 9, col)
    _fill(turb, 4, 9, 12, 10, rc("orange", 3))
    out["cp_ci_prop_turbine_1x1"] = (
        turb,
        "prop",
        "Canal Industrial grounded rooftop rotary exhaust turbine ventilator 1x1",
    )

    # 2. Grounded Cooling-Pipe Stack & Heat-Exchanger Skid (2x1)
    pstack = Image.new("RGBA", (32, 16), TRANSPARENT)
    _fill(pstack, 2, 12, 30, 16, rc("asphalt", 0))
    _hazard_band(pstack, 3, 13, 29, 15, stripe_w=2)
    # Twin horizontal pressurized tanks + vertical riser pipes
    _fill(pstack, 3, 4, 22, 13, rc("steel", 0))
    _fill(pstack, 4, 5, 21, 8, rc("steel", 5))
    _fill(pstack, 4, 8, 21, 12, rc("steel", 3))
    _fill(pstack, 10, 5, 12, 12, rc("yellow", 4))
    # Vertical intake/riser stack on right (x=22..29, y=1..13)
    _fill(pstack, 22, 1, 29, 13, rc("steel", 1))
    _fill(pstack, 23, 2, 28, 12, rc("steel", 4))
    _fill(pstack, 20, 7, 24, 10, rc("orange", 4))  # valve wheel
    out["cp_ci_prop_pipes_2x1"] = (
        pstack,
        "prop",
        "Canal Industrial grounded cooling-pipe stack & heat-exchanger skid 2x1",
    )

    # 3. Grounded Rooftop Cargo Jib-Crane & Winch Unit (2x2, 32x32)
    crane = Image.new("RGBA", (32, 32), TRANSPARENT)
    # Continuous heavy skid base across bottom (x=2..30, y=26..32)
    _fill(crane, 2, 26, 30, 32, rc("asphalt", 0))
    _fill(crane, 3, 27, 29, 30, rc("tarmac", 3))
    _hazard_band(crane, 3, 30, 29, 31, stripe_w=2)
    # Left turntable winch cab with hazard counterweight (x=3..14, y=15..27)
    _fill(crane, 3, 15, 14, 27, rc("asphalt", 0))
    _fill(crane, 4, 16, 13, 20, rc("yellow", 4))
    _fill(crane, 4, 20, 13, 26, rc("yellow", 3))
    _hazard_band(crane, 4, 24, 13, 26, stripe_w=2)
    _fill(crane, 9, 17, 13, 21, rc("glass", 3))
    # Angled steel truss boom rising from cab (x=8..27, y=3..16)
    for step in range(16):
        bx = 9 + step
        by = 15 - (step * 3) // 4
        _fill(crane, bx, by, bx + 4, by + 4, rc("steel", 1))
        _fill(crane, bx + 1, by + 1, bx + 3, by + 3, rc("yellow", 4) if step % 3 != 0 else rc("steel", 5))
    # Continuous vertical hoist cable from boom tip (x=25..27, y=4..21) down to cargo crate on skid!
    _fill(crane, 25, 5, 27, 21, rc("steel", 2))
    _fill(crane, 24, 18, 28, 21, rc("orange", 4))  # crane hook block
    # Cargo container crate resting on right side of skid (x=19..29, y=20..27)
    _fill(crane, 19, 20, 29, 27, rc("asphalt", 0))
    _fill(crane, 20, 21, 28, 26, rc("orange", 3))
    _fill(crane, 20, 21, 28, 23, rc("orange", 4))
    out["cp_ci_prop_crane_2x2"] = (
        crane,
        "prop",
        "Canal Industrial grounded rooftop cargo jib-crane, hoist & crate skid 2x2",
    )

    # 4. Twin Chemical Exhaust Scrubber Smokestacks (2x1)
    scrub = Image.new("RGBA", (32, 16), TRANSPARENT)
    _fill(scrub, 3, 12, 29, 16, rc("asphalt", 0))
    _fill(scrub, 4, 13, 28, 15, rc("tarmac", 3))
    # Connecting mid-level catwalk & cross-pipe (x=6..26, y=7..10)
    _fill(scrub, 6, 7, 26, 10, rc("steel", 2))
    _hazard_band(scrub, 12, 8, 20, 9, stripe_w=2)
    for sx in (5, 20):
        _fill(scrub, sx, 1, sx + 7, 14, rc("asphalt", 0))
        _fill(scrub, sx + 1, 2, sx + 6, 13, rc("steel", 3))
        _fill(scrub, sx + 1, 2, sx + 3, 13, rc("steel", 5))
        _fill(scrub, sx + 1, 2, sx + 6, 4, rc("orange", 4))
        _fill(scrub, sx + 2, 1, sx + 5, 2, rc("asphalt", 1))
    out["cp_ci_prop_scrubber_2x1"] = (
        scrub,
        "prop",
        "Canal Industrial grounded twin exhaust scrubber stacks & catwalk 2x1",
    )

    return out


def build_canal_industrial() -> dict[str, tuple[Image.Image, str, str]]:
    parts: dict[str, tuple[Image.Image, str, str]] = {}
    for fn in (
        _build_canal_deck,
        _build_canal_walls,
        _build_canal_windows,
        _build_canal_doors,
        _build_canal_awnings_signs_props,
    ):
        parts.update(fn())
    return parts


# ===========================================================================
# DISTRICT 3: TRANSIT HUB (`transit_hub`, prefix `cp_th_`, 42 parts)
# ===========================================================================

def _build_transit_deck() -> dict[str, tuple[Image.Image, str, str]]:
    """Brushed chrome & coolwhite concrete station canopy deck 9-slice with cyan guide LEDs."""
    out: dict[str, tuple[Image.Image, str, str]] = {}
    deck = make_parapet_deck_9slice(
        "coolwhite", "steel", deck_style="tile", parapet_thick=3, trim_ramp="white",
    )
    tl_mid, tl_hi = rc("teal", 4), rc("teal", 5)
    pk_hi = rc("pink", 4)
    gl_mid, gl_hi = rc("glass", 4), rc("glass", 6)

    # Sleek cyan LED transit guide line along south aerodynamic parapet lip
    for k in ("s", "sw", "se"):
        im = deck[k]
        x0 = 3 if "w" in k else 0
        x1 = 13 if "e" in k else 16
        _fill(im, x0, 12, x1, 13, rc("white", 6))
        _fill(im, x0, 13, x1, 14, tl_hi)
        _fill(im, x0, 14, x1, 15, rc("steel", 3))

    # Corner navigation beacon dots (cyan/pink)
    for ck, cx, cy, col in (
        ("nw", 2, 2, tl_hi), ("ne", 13, 2, tl_hi), ("sw", 2, 13, pk_hi), ("se", 13, 13, pk_hi),
    ):
        _set(deck[ck], cx, cy, col)

    # Flush frosted skylight roof module on cB
    cB = deck["cB"]
    _fill(cB, 3, 3, 13, 13, rc("steel", 2))
    _fill(cB, 4, 4, 12, 12, gl_mid)
    _fill(cB, 4, 4, 12, 6, gl_hi)
    _fill(cB, 7, 4, 9, 12, rc("coolwhite", 4))
    _set(cB, 5, 9, tl_mid)
    _set(cB, 10, 9, tl_mid)

    for k, im in deck.items():
        out[f"cp_th_deck_{k}"] = (
            im,
            _deck_role(k),
            f"Transit Hub brushed chrome & coolwhite canopy roof deck ({k})",
        )
    return out


def _build_transit_walls() -> dict[str, tuple[Image.Image, str, str]]:
    out: dict[str, tuple[Image.Image, str, str]] = {}

    # Wall Set 1: Brushed Chrome & Coolwhite Composite Station Panel Cladding
    chrome = make_wall_set("coolwhite", "steel", texture="concrete_panel", plinth_ramp="steel")
    for k, im in chrome.items():
        is_gf = k.startswith("gf_")
        x0 = 2 if k.endswith("l") else 0
        x1 = 14 if k.endswith("r") else 16
        # Aerodynamic brushed chrome upper fascia seam + cyan line accent
        _fill(im, x0, 0, x1, 1, rc("white", 6))
        _fill(im, x0, 2, x1, 3, rc("teal", 4))
        if k == "mB":
            # Twin cyan/pink transit line badge strip embedded in panel
            _fill(im, 6, 5, 10, 7, rc("teal", 4))
            _fill(im, 6, 7, 10, 9, rc("pink", 4))
        if is_gf:
            _fill(im, x0, 10, x1, 11, rc("white", 6))
            _fill(im, x0, 11, x1, 14, rc("steel", 3))
            _fill(im, x0, 14, x1, 15, rc("yellow", 4))  # tactile platform safety line
            _fill(im, x0, 15, x1, 16, rc("steel", 0))

    for k, im in chrome.items():
        out[f"cp_th_wall_chrome_{k}"] = (
            im,
            _wall_role(k),
            f"Transit Hub brushed chrome & coolwhite station cladding wall ({k})",
        )

    # Wall Set 2: Glass Concourse Curtain Wall with Brushed Chrome Mullions
    conc = make_wall_set("glass", "coolwhite", texture="curtain_glass", plinth_ramp="steel")
    for k, im in conc.items():
        is_gf = k.startswith("gf_")
        x0 = 2 if k.endswith("l") else 0
        x1 = 14 if k.endswith("r") else 16
        # Bright chrome spandrel beams
        _fill(im, x0, 0, x1, 1, rc("coolwhite", 5))
        if k == "mB":
            # Interior illuminated mezzanine concourse band visible behind glass
            _fill(im, 2, 6, 7, 8, rc("teal", 5))
            _fill(im, 10, 6, 15, 8, rc("pink", 4))
        if is_gf:
            _fill(im, x0, 10, x1, 11, rc("coolwhite", 5))
            _fill(im, x0, 11, x1, 15, rc("steel", 2))
            _fill(im, x0, 13, x1, 14, rc("teal", 4))
            _fill(im, x0, 15, x1, 16, rc("steel", 0))

    for k, im in conc.items():
        out[f"cp_th_wall_concourse_{k}"] = (
            im,
            _wall_role(k),
            f"Transit Hub glass concourse curtain wall ({k})",
        )

    return out


def _build_transit_windows() -> dict[str, tuple[Image.Image, str, str]]:
    out: dict[str, tuple[Image.Image, str, str]] = {}

    # 1. Automated Ticket Kiosk Terminal Window (1x1)
    kiosk1 = Image.new("RGBA", (16, 16), TRANSPARENT)
    _fill(kiosk1, 2, 1, 14, 15, rc("steel", 1))
    _fill(kiosk1, 3, 2, 13, 4, rc("coolwhite", 5))
    _fill(kiosk1, 4, 2, 12, 3, rc("teal", 5))
    # Glowing cyan touch terminal + pink tap reader
    _fill(kiosk1, 4, 5, 10, 10, rc("teal", 4))
    _fill(kiosk1, 5, 6, 9, 8, rc("white", 6))
    _fill(kiosk1, 11, 6, 12, 8, rc("pink", 4))
    _fill(kiosk1, 11, 9, 12, 10, rc("yellow", 4))
    # Stainless dispense tray & sill
    _fill(kiosk1, 4, 11, 12, 13, rc("steel", 4))
    _fill(kiosk1, 5, 12, 9, 13, rc("steel", 0))
    _fill(kiosk1, 2, 13, 14, 14, rc("coolwhite", 5))
    out["cp_th_win_kiosk_1x1"] = (
        kiosk1,
        "window",
        "Transit Hub 1x1 automated cyan/pink ticket kiosk terminal alcove",
    )

    # 2. Dual Transit Ticket Booth & Holo-Fare Kiosk Bay (2x1)
    kiosk2 = Image.new("RGBA", (32, 16), TRANSPARENT)
    _fill(kiosk2, 1, 1, 31, 15, rc("steel", 1))
    _fill(kiosk2, 2, 2, 30, 4, rc("coolwhite", 5))
    _fill(kiosk2, 3, 2, 15, 3, rc("teal", 4))
    _fill(kiosk2, 17, 2, 29, 3, rc("pink", 4))
    # Left glass service counter window (x=3..15)
    _fill(kiosk2, 3, 5, 15, 12, rc("glass", 4))
    _fill(kiosk2, 4, 10, 14, 12, rc("coolwhite", 4))
    _set(kiosk2, 5, 7, rc("glass", 6))
    _set(kiosk2, 6, 6, rc("glass", 6))
    # Right holo-fare map & dual self-serve touchpads (x=17..29)
    _fill(kiosk2, 17, 5, 29, 12, rc("navy", 1))
    _fill(kiosk2, 18, 6, 23, 10, rc("teal", 5))
    _fill(kiosk2, 24, 6, 28, 10, rc("pink", 4))
    _fill(kiosk2, 1, 13, 31, 14, rc("coolwhite", 5))
    out["cp_th_win_kiosk_2x1"] = (
        kiosk2,
        "window",
        "Transit Hub 2x1 ticket counter booth & dual holo-fare kiosk bay",
    )

    # 3. Wide Glass Concourse Viewing Window (2x1)
    cwin = make_window_overlay("coolwhite", "glass", style="shopfront_2x1", sill_ramp="steel")
    _fill(cwin, 3, 4, 29, 5, rc("teal", 4))
    _fill(cwin, 4, 10, 14, 11, rc("pink", 4))
    _fill(cwin, 18, 10, 28, 11, rc("teal", 5))
    out["cp_th_win_concourse_2x1"] = (
        cwin,
        "window",
        "Transit Hub 2x1 wide glass concourse panoramic window",
    )

    # 4. Station Mezzanine Chrome Ribbon Window (1x1)
    rib = make_window_overlay("coolwhite", "glass", style="ribbon", sill_ramp="coolwhite")
    _fill(rib, 0, 4, 16, 5, rc("teal", 5))
    out["cp_th_win_ribbon_cyan"] = (
        rib,
        "window",
        "Transit Hub horizontal chrome mezzanine ribbon window with cyan LED top",
    )

    # 5. Maglev Lounge Rounded Chrome Window (1x1)
    lounge = make_window_overlay("coolwhite", "glass", style="arched", sill_ramp="steel")
    _fill(lounge, 4, 8, 7, 11, rc("pink", 4))
    _fill(lounge, 9, 8, 12, 11, rc("teal", 4))
    out["cp_th_win_lounge_1x1"] = (
        lounge,
        "window",
        "Transit Hub VIP maglev lounge curved chrome window",
    )

    return out


def _build_transit_doors() -> dict[str, tuple[Image.Image, str, str]]:
    out: dict[str, tuple[Image.Image, str, str]] = {}

    # 1. Wide Automatic Transit Sliding Glass Portal (2x1)
    portal = Image.new("RGBA", (32, 16), TRANSPARENT)
    _fill(portal, 1, 0, 31, 16, rc("steel", 1))
    # Brushed chrome fascia with cyan & pink express line ribbons
    _fill(portal, 2, 1, 30, 5, rc("coolwhite", 5))
    _fill(portal, 2, 2, 16, 3, rc("teal", 5))
    _fill(portal, 16, 2, 30, 3, rc("pink", 4))
    _fill(portal, 2, 4, 30, 5, rc("steel", 3))
    # Wide parted automatic glass sliding doors (x=3..29, y=5..14)
    _fill(portal, 3, 5, 13, 14, rc("glass", 4))
    _fill(portal, 19, 5, 29, 14, rc("glass", 4))
    # Dark open concourse passageway in center (x=13..19) with bright floor guide strip
    _fill(portal, 13, 5, 19, 14, rc("navy", 0))
    _fill(portal, 15, 10, 17, 14, rc("teal", 4))
    for k in range(3):
        _set(portal, 5 + k, 9 - k, rc("glass", 6))
        _set(portal, 22 + k, 9 - k, rc("glass", 6))
    # Tactile yellow platform safety strip at threshold y=14..15
    _fill(portal, 1, 14, 31, 15, rc("yellow", 4))
    _fill(portal, 1, 15, 31, 16, rc("steel", 0))
    out["cp_th_door_portal_2x1"] = (
        portal,
        "door",
        "Transit Hub 2x1 wide automatic sliding glass concourse portal",
    )

    # 2. Concourse Fare-Gate Turnstile Portal (2x1)
    gates = Image.new("RGBA", (32, 16), TRANSPARENT)
    _fill(gates, 1, 0, 31, 16, rc("steel", 1))
    _fill(gates, 2, 1, 30, 4, rc("coolwhite", 5))
    _fill(gates, 3, 2, 29, 3, rc("teal", 4))
    _fill(gates, 2, 4, 30, 14, rc("navy", 0))
    # 4 sleek brushed-chrome fare turnstile pods grounded on threshold (x=3, 11, 19, 26)
    for idx, gx in enumerate((3, 11, 19, 26)):
        _fill(gates, gx, 7, gx + 3, 14, rc("coolwhite", 4))
        _fill(gates, gx, 7, gx + 3, 9, rc("white", 6))
        _set(gates, gx + 1, 9, rc("teal", 5) if idx != 2 else rc("pink", 4))
        # Translucent retractable glass paddle flaps between pods
        if gx < 26:
            _fill(gates, gx + 3, 9, gx + 5, 13, rc("glass", 5))
    _fill(gates, 1, 14, 31, 15, rc("coolwhite", 4))
    _fill(gates, 1, 15, 31, 16, rc("steel", 0))
    out["cp_th_door_turnstile_2x1"] = (
        gates,
        "door",
        "Transit Hub 2x1 open concourse entrance with glowing cyan/pink fare turnstiles",
    )

    # 3. Grand 2x2 Metro / Monorail Concourse Main Portal (2x2, 32x32)
    maglev = make_door_overlay(
        "coolwhite", "glass", width_tiles=2, height_tiles=2, style="glass_auto", canopy_ramp="coolwhite",
    )
    _fill(maglev, 2, 1, 30, 3, rc("white", 6))
    _fill(maglev, 4, 5, 28, 7, rc("navy", 0))
    _fill(maglev, 5, 5, 15, 7, rc("teal", 5))
    _fill(maglev, 17, 5, 27, 7, rc("pink", 4))
    _fill(maglev, 1, 30, 31, 31, rc("yellow", 4))
    out["cp_th_door_maglev_2x2"] = (
        maglev,
        "door",
        "Transit Hub 2x2 grand monorail station double-height glass concourse portal",
    )

    # 4. Station Control / Staff Security Door (1x1)
    svc = make_door_overlay("coolwhite", "steel", width_tiles=1, style="steel_apt", canopy_ramp="coolwhite")
    _set(svc, 12, 8, rc("teal", 5))
    _set(svc, 12, 9, rc("pink", 4))
    out["cp_th_door_service_1x1"] = (
        svc,
        "door",
        "Transit Hub 1x1 brushed chrome control-room security door",
    )

    return out


def _build_transit_awnings_signs_props() -> dict[str, tuple[Image.Image, str, str]]:
    out: dict[str, tuple[Image.Image, str, str]] = {}

    # Awnings (2)
    # 1. Brushed-Chrome & Glass Skylight Platform Canopy (2x1)
    canopy2 = Image.new("RGBA", (32, 16), TRANSPARENT)
    _fill(canopy2, 1, 4, 31, 12, rc("steel", 1))
    _fill(canopy2, 2, 5, 30, 10, rc("glass", 4))
    _fill(canopy2, 2, 5, 30, 7, rc("glass", 6))
    for rx in (2, 9, 15, 22, 29):
        _fill(canopy2, rx, 4, rx + 2, 11, rc("coolwhite", 5))
    _fill(canopy2, 1, 10, 31, 11, rc("white", 6))
    _fill(canopy2, 1, 11, 31, 12, rc("teal", 5))
    _fill(canopy2, 2, 12, 30, 13, rc("steel", 1))
    out["cp_th_awning_canopy_2x1"] = (
        canopy2,
        "awning",
        "Transit Hub 2x1 cantilevered chrome & glass platform canopy with cyan LED rim",
    )

    # 2. Wide 3x1 Gull-Wing Express Concourse Canopy (3x1, 48x16)
    canopy3 = Image.new("RGBA", (48, 16), TRANSPARENT)
    _fill(canopy3, 1, 3, 47, 12, rc("steel", 1))
    _fill(canopy3, 2, 4, 46, 9, rc("coolwhite", 5))
    _fill(canopy3, 3, 5, 45, 8, rc("glass", 5))
    for rx in range(8, 44, 8):
        _fill(canopy3, rx, 4, rx + 2, 10, rc("white", 6))
    _fill(canopy3, 2, 9, 24, 10, rc("teal", 5))
    _fill(canopy3, 24, 9, 46, 10, rc("pink", 4))
    _fill(canopy3, 2, 10, 46, 11, rc("coolwhite", 4))
    out["cp_th_awning_express_3x1"] = (
        canopy3,
        "awning",
        "Transit Hub 3x1 wide gull-wing express terminal canopy with cyan/pink trim",
    )

    # Signs (3)
    # 1. Illuminated Cyan/Pink LED Departure Timetable Board (2x1)
    dep = Image.new("RGBA", (32, 16), TRANSPARENT)
    _fill(dep, 1, 2, 31, 14, rc("steel", 1))
    _fill(dep, 2, 3, 30, 4, rc("coolwhite", 5))
    _fill(dep, 2, 4, 30, 13, rc("navy", 0))
    # 3 crisp departure rows: route badge (cyan/pink) + destination ticks + departure time
    rows_cfg = (
        (5, rc("teal", 5), rc("white", 6), rc("teal", 4)),
        (8, rc("pink", 4), rc("white", 6), rc("yellow", 5)),
        (11, rc("teal", 4), rc("coolwhite", 4), rc("pink", 4)),
    )
    for ry, badge_c, txt_c, stat_c in rows_cfg:
        _fill(dep, 3, ry, 7, ry + 2, badge_c)
        for tx in (9, 13, 17):
            _fill(dep, tx, ry, tx + 3, ry + 1, txt_c)
        _fill(dep, 24, ry, 29, ry + 2, stat_c)
    out["cp_th_sign_depart_2x1"] = (
        dep,
        "sign",
        "Transit Hub 2x1 illuminated cyan/pink LED train departure timetable board",
    )

    # 2. Concourse Wayfinding Line & Platform Banner (2x1)
    way = Image.new("RGBA", (32, 16), TRANSPARENT)
    _fill(way, 1, 3, 31, 13, rc("coolwhite", 4))
    _fill(way, 2, 4, 30, 12, rc("navy", 1))
    # Line 1 Cyan pill + Line 2 Pink pill + crisp directional arrow ticks
    _fill(way, 3, 5, 14, 11, rc("teal", 4))
    _fill(way, 4, 6, 8, 10, rc("white", 6))
    _fill(way, 10, 7, 13, 9, rc("teal", 5))
    _fill(way, 17, 5, 29, 11, rc("pink", 3))
    _fill(way, 18, 6, 22, 10, rc("white", 6))
    _fill(way, 24, 7, 28, 9, rc("pink", 5))
    out["cp_th_sign_wayfind_2x1"] = (
        way,
        "sign",
        "Transit Hub 2x1 illuminated cyan/pink platform wayfinding signboard",
    )

    # 3. Vertical Transit Route Map Totem Blade Sign (1x2)
    pylon = make_sign_overlay("coolwhite", "white", width_tiles=1, height_tiles=2, vertical=True)
    _fill(pylon, 4, 2, 12, 30, rc("navy", 0))
    # Vertical cyan & pink transit route lines with white station transfer dots
    _fill(pylon, 6, 4, 8, 28, rc("teal", 4))
    _fill(pylon, 9, 4, 10, 28, rc("pink", 4))
    for sy in (6, 12, 18, 24):
        _fill(pylon, 6, sy, 10, sy + 2, rc("white", 6))
    for by in (6, 23):
        _fill(pylon, 0, by, 4, by + 3, rc("steel", 2))
        _fill(pylon, 1, by + 1, 3, by + 2, rc("coolwhite", 5))
    out["cp_th_sign_pylon_1x2"] = (
        pylon,
        "sign",
        "Transit Hub 1x2 vertical illuminated cyan/pink route-map blade totem",
    )

    # Props (4 — all grounded & single 8-connected component)
    # 1. Grounded Rooftop Monorail Telemetry & Dispatch Antenna Mast (1x2, 16x32)
    ant = Image.new("RGBA", (16, 32), TRANSPARENT)
    _fill(ant, 3, 22, 13, 32, rc("steel", 1))
    _fill(ant, 4, 23, 12, 26, rc("coolwhite", 5))
    _fill(ant, 4, 26, 12, 31, rc("coolwhite", 3))
    _fill(ant, 5, 28, 11, 29, rc("teal", 4))
    # Twin-fin aerodynamic chrome mast (y=1..23)
    _fill(ant, 7, 1, 9, 23, rc("steel", 2))
    _fill(ant, 7, 2, 8, 22, rc("white", 6))
    for cy, w_arm, col in ((6, 5, rc("teal", 5)), (11, 4, rc("pink", 4)), (16, 5, rc("teal", 4))):
        _fill(ant, 8 - w_arm, cy, 8 + w_arm, cy + 2, rc("coolwhite", 5))
        _set(ant, 8 - w_arm, cy, col)
        _set(ant, 8 + w_arm - 1, cy, col)
    _set(ant, 7, 1, rc("pink", 4))
    _set(ant, 8, 1, rc("teal", 5))
    out["cp_th_prop_monorail_ant_1x2"] = (
        ant,
        "prop",
        "Transit Hub grounded rooftop monorail telemetry & dispatch antenna array 1x2",
    )

    # 2. Vaulted Glass Concourse Skylight Dome (2x1)
    sky = make_rooftop_prop("skylight_2x1", main_ramp="coolwhite", accent_ramp="steel")
    _fill(sky, 2, 12, 30, 16, rc("steel", 1))
    _fill(sky, 3, 13, 29, 15, rc("coolwhite", 4))
    _fill(sky, 4, 4, 28, 6, rc("glass", 6))
    _fill(sky, 4, 10, 28, 12, rc("teal", 4))
    for rx in (9, 15, 22):
        _fill(sky, rx, 3, rx + 2, 13, rc("white", 6))
    out["cp_th_prop_skylight_2x1"] = (
        sky,
        "prop",
        "Transit Hub grounded vaulted glass concourse skylight dome 2x1",
    )

    # 3. Geodesic Station Atrium Skylight Dome (2x2, 32x32)
    dome = Image.new("RGBA", (32, 32), TRANSPARENT)
    # Grounded octagonal coolwhite curb base (y=22..31)
    _fill(dome, 3, 23, 29, 32, rc("steel", 1))
    _fill(dome, 4, 24, 28, 31, rc("coolwhite", 4))
    _fill(dome, 4, 29, 28, 30, rc("teal", 4))
    # Vaulted 3/4 faceted glass dome body (y=5..25)
    _fill(dome, 5, 11, 27, 25, rc("steel", 2))
    _fill(dome, 7, 7, 25, 12, rc("steel", 2))
    _fill(dome, 10, 5, 22, 8, rc("coolwhite", 5))
    _fill(dome, 6, 11, 26, 24, rc("glass", 4))
    _fill(dome, 8, 8, 24, 15, rc("glass", 5))
    _fill(dome, 11, 6, 21, 10, rc("glass", 6))
    # Geodesic chrome ribs + soft cyan/pink interior atrium glow along base
    for rx in (11, 16, 21):
        _fill(dome, rx, 7, rx + 1, 24, rc("coolwhite", 5))
    _fill(dome, 6, 16, 26, 17, rc("coolwhite", 5))
    _fill(dome, 7, 22, 15, 24, rc("teal", 4))
    _fill(dome, 17, 22, 25, 24, rc("pink", 4))
    out["cp_th_prop_dome_2x2"] = (
        dome,
        "prop",
        "Transit Hub grounded 2x2 geodesic glass atrium skylight dome",
    )

    # 4. Aerodynamic Enclosed Station Aero-Chiller Unit (2x1)
    chiller = Image.new("RGBA", (32, 16), TRANSPARENT)
    _fill(chiller, 2, 12, 30, 16, rc("steel", 1))
    _fill(chiller, 3, 4, 29, 15, rc("coolwhite", 2))
    _fill(chiller, 4, 3, 28, 8, rc("white", 6))
    _fill(chiller, 4, 8, 28, 13, rc("coolwhite", 4))
    # Twin top turbine fans + front cyan status bar
    for fx in (7, 19):
        _fill(chiller, fx, 4, fx + 6, 7, rc("steel", 1))
        _fill(chiller, fx + 1, 5, fx + 5, 6, rc("steel", 4))
    _fill(chiller, 5, 10, 27, 11, rc("teal", 4))
    _fill(chiller, 24, 10, 27, 11, rc("pink", 4))
    out["cp_th_prop_chiller_2x1"] = (
        chiller,
        "prop",
        "Transit Hub grounded aerodynamic station aero-chiller unit 2x1",
    )

    return out


def build_transit_hub() -> dict[str, tuple[Image.Image, str, str]]:
    parts: dict[str, tuple[Image.Image, str, str]] = {}
    for fn in (
        _build_transit_deck,
        _build_transit_walls,
        _build_transit_windows,
        _build_transit_doors,
        _build_transit_awnings_signs_props,
    ):
        parts.update(fn())
    return parts


# ===========================================================================
# Verification, `LayeredTileAtlas` Smoke-Compile & Index Persistence
# ===========================================================================

def _deck_macro(prefix: str, w: int, h: int) -> dict[str, Any]:
    return {
        "macro": "deck_9slice",
        "x": 0,
        "y": 0,
        "w": w,
        "h": h,
        "nw": f"{prefix}deck_nw",
        "n": f"{prefix}deck_n",
        "ne": f"{prefix}deck_ne",
        "w_edge": f"{prefix}deck_w",
        "center": [f"{prefix}deck_cA", f"{prefix}deck_cB"],
        "e_edge": f"{prefix}deck_e",
        "sw": f"{prefix}deck_sw",
        "s": f"{prefix}deck_s",
        "se": f"{prefix}deck_se",
    }


def _wall_macros(prefix: str, mat: str, y_start: int, floors: int, w: int) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for fy in range(floors - 1):
        rows.append({
            "macro": "wall_span",
            "x": 0,
            "y": y_start + fy,
            "w": w,
            "left": f"{prefix}wall_{mat}_l",
            "mids": [f"{prefix}wall_{mat}_mA", f"{prefix}wall_{mat}_mB"],
            "right": f"{prefix}wall_{mat}_r",
        })
    rows.append({
        "macro": "wall_span",
        "x": 0,
        "y": y_start + floors - 1,
        "w": w,
        "left": f"{prefix}wall_{mat}_gf_l",
        "mids": [f"{prefix}wall_{mat}_gf_m"],
        "right": f"{prefix}wall_{mat}_gf_r",
    })
    return rows


DISTRICT_SPECS: tuple[tuple[str, str, Any, dict[str, Any]], ...] = (
    (
        "neojapan",
        "cp_nj_",
        build_neojapan,
        {
            "id": "qa_sample_neojapan",
            "width": 6,
            "height": 6,
            "doorEvents": [{"x": 2, "y": 5, "w": 2, "h": 1}],
            "stamps": [
                _deck_macro("cp_nj_", 6, 3),
                *_wall_macros("cp_nj_", "timber", 3, 3, 6),
                {"part": "cp_nj_prop_torii_mast_2x2", "x": 2, "y": 0},
                {"part": "cp_nj_win_shoji_neon", "x": 1, "y": 3},
                {"part": "cp_nj_win_shoji_cyan", "x": 4, "y": 3},
                {"part": "cp_nj_win_koushi_lit", "x": 1, "y": 4},
                {"part": "cp_nj_win_balc_neon", "x": 4, "y": 4},
                {"part": "cp_nj_sign_chochin_2x1", "x": 2, "y": 3},
                {"part": "cp_nj_awning_kawara_2x1", "x": 2, "y": 4},
                {"part": "cp_nj_door_noren_ramen_2x1", "x": 2, "y": 5},
            ],
        },
    ),
    (
        "canal_industrial",
        "cp_ci_",
        build_canal_industrial,
        {
            "id": "qa_sample_canal_industrial",
            "width": 6,
            "height": 6,
            "doorEvents": [{"x": 2, "y": 4, "w": 2, "h": 2}],
            "stamps": [
                _deck_macro("cp_ci_", 6, 3),
                *_wall_macros("cp_ci_", "corrugated", 3, 3, 6),
                {"part": "cp_ci_prop_crane_2x2", "x": 1, "y": 0},
                {"part": "cp_ci_prop_turbine_1x1", "x": 4, "y": 1},
                {"part": "cp_ci_win_louver", "x": 1, "y": 3},
                {"part": "cp_ci_win_pipes_1x1", "x": 4, "y": 3},
                {"part": "cp_ci_win_porthole", "x": 1, "y": 4},
                {"part": "cp_ci_win_wireglass", "x": 4, "y": 4},
                {"part": "cp_ci_sign_hazard_2x1", "x": 2, "y": 3},
                {"part": "cp_ci_door_blast_2x2", "x": 2, "y": 4},
            ],
        },
    ),
    (
        "transit_hub",
        "cp_th_",
        build_transit_hub,
        {
            "id": "qa_sample_transit_hub",
            "width": 6,
            "height": 6,
            "doorEvents": [{"x": 2, "y": 5, "w": 2, "h": 1}],
            "stamps": [
                _deck_macro("cp_th_", 6, 3),
                *_wall_macros("cp_th_", "chrome", 3, 3, 6),
                {"part": "cp_th_prop_skylight_2x1", "x": 1, "y": 1},
                {"part": "cp_th_prop_monorail_ant_1x2", "x": 4, "y": 0},
                {"part": "cp_th_sign_depart_2x1", "x": 2, "y": 3},
                {"part": "cp_th_win_ribbon_cyan", "x": 1, "y": 3},
                {"part": "cp_th_win_lounge_1x1", "x": 4, "y": 3},
                {"part": "cp_th_win_kiosk_1x1", "x": 1, "y": 4},
                {"part": "cp_th_win_kiosk_1x1", "x": 4, "y": 4},
                {"part": "cp_th_awning_canopy_2x1", "x": 2, "y": 4},
                {"part": "cp_th_door_portal_2x1", "x": 2, "y": 5},
            ],
        },
    ),
)


def _render_qa_contact_sheet(
    district_results: list[tuple[str, str, dict[str, tuple[Image.Image, str, str]], Image.Image]],
    out_path: Path,
    *,
    scale: int = 2,
) -> Path:
    """Render a crisp 2x contact sheet PNG of all 3 districts + 2-layer sample assemblies."""
    pave = make_pavement_tile()
    cols = 7
    cell_w = 108
    cell_h = 88
    sec_gap = 28

    total_rows = sum((len(parts) + cols - 1) // cols for _, _, parts, _ in district_results)
    sheet_w = cols * cell_w + 220
    sheet_h = total_rows * cell_h + len(district_results) * (sec_gap + 28) + 24
    sheet = Image.new("RGBA", (sheet_w, sheet_h), rc("asphalt", 0))
    draw = ImageDraw.Draw(sheet)

    cy = 12
    for dist_id, prefix, parts, sample_im in district_results:
        draw.text(
            (14, cy),
            f"DISTRICT: {dist_id} ({prefix}*) - {len(parts)} modular parts + 2L sample",
            fill=rc("yellow", 5),
        )
        cy += 22
        start_y = cy
        for idx, (pid, (im, role, _desc)) in enumerate(parts.items()):
            r, c = divmod(idx, cols)
            ox = 12 + c * cell_w
            oy = cy + r * cell_h
            card = Image.new("RGBA", (cell_w - 6, cell_h - 18), rc("pavement", 2))
            for ty in range(0, card.height, 16):
                for tx in range(0, card.width, 16):
                    card.paste(pave, (tx, ty))
            scaled = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
            px = (card.width - scaled.width) // 2
            py = (card.height - scaled.height) // 2
            card.alpha_composite(scaled, (max(2, px), max(2, py)))
            sheet.paste(card, (ox, oy))
            short = pid[len(prefix):]
            draw.text((ox + 2, oy + cell_h - 16), short[:16], fill=rc("white", 6))

        # Paste 2x assembled sample building preview on the right margin of each district section
        sx_panel = 16 + cols * cell_w
        s_scaled = sample_im.resize((sample_im.width * scale, sample_im.height * scale), Image.NEAREST)
        pcard = Image.new("RGBA", (s_scaled.width + 12, s_scaled.height + 12), rc("pavement", 3))
        pcard.alpha_composite(s_scaled, (6, 6))
        sheet.paste(pcard, (sx_panel, start_y))
        draw.text((sx_panel, start_y + pcard.height + 4), f"{dist_id} 2L test", fill=rc("teal", 5))

        rows = (len(parts) + cols - 1) // cols
        cy += rows * cell_h + sec_gap

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path)
    return out_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Build Cyberpunk Shared Modular Parts Set B.")
    parser.add_argument("--qa-sheet", type=Path, default=None, help="Optional output path for 2x QA contact sheet PNG.")
    args = parser.parse_args()

    qa_records: list[tuple[str, str, dict[str, tuple[Image.Image, str, str]], Image.Image]] = []
    grand_total = 0

    for dist_id, prefix, builder_fn, sample_spec in DISTRICT_SPECS:
        out_dir = SHARED_CP_ROOT / dist_id
        out_dir.mkdir(parents=True, exist_ok=True)
        # Clean stale PNGs if re-running so directory matches index 1:1
        for old_png in out_dir.glob("*.png"):
            old_png.unlink()

        parts = builder_fn()
        assert 35 <= len(parts) <= 42, f"{dist_id}: count {len(parts)} outside 35..42"

        allowed_roles = {
            "deck_corner", "deck_edge", "deck_fill",
            "wall_left", "wall_mid", "wall_right",
            "window", "door", "awning", "sign", "prop",
        }
        index_entries: list[dict[str, Any]] = []
        for pid, (im, role, desc) in parts.items():
            assert pid.startswith(prefix), f"{dist_id}: part '{pid}' must start with '{prefix}'"
            assert role in allowed_roles, f"{dist_id}: invalid role '{role}' on '{pid}'"
            _check_single_component(im, pid)
            info = verify_modern_part(im, pid)
            if role in ("window", "door", "awning", "sign", "prop"):
                assert info["opaquePx"] < im.width * im.height, f"{dist_id}: overlay '{pid}' must have transparent background"
            if role in ("door", "prop"):
                arr = np.asarray(im.convert("RGBA"))
                assert bool((arr[-1, :, 3] == 255).any()), f"{dist_id}: '{pid}' ({role}) must be grounded on bottom row"
            out_path = out_dir / f"{pid}.png"
            save_modern_part(im, out_path, check_dark0=True)
            index_entries.append({
                "id": pid,
                "file": f"{pid}.png",
                "role": role,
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
        assert len(families["decks"]) == 10, f"{dist_id}: expected 10 deck parts"
        assert len(families["walls"]) == 14, f"{dist_id}: expected 14 wall parts (2 materials x 7)"
        assert 4 <= len(families["windows"]) <= 6, f"{dist_id}: windows={len(families['windows'])} outside 4..6"
        assert 3 <= len(families["doors"]) <= 4, f"{dist_id}: doors={len(families['doors'])} outside 3..4"
        assert 2 <= len(families["awnings"]) <= 3, f"{dist_id}: awnings={len(families['awnings'])} outside 2..3"
        assert 3 <= len(families["signs"]) <= 4, f"{dist_id}: signs={len(families['signs'])} outside 3..4"
        assert 4 <= len(families["props"]) <= 5, f"{dist_id}: props={len(families['props'])} outside 4..5"

        # Verify ModernPartLibrary registration & full 2-layer LayeredTileAtlas building compilation
        lib = ModernPartLibrary(regions=[], extra_part_dirs=[out_dir])
        missing = [pid for pid in parts if pid not in lib.part_images]
        assert not missing, f"{dist_id}: ModernPartLibrary failed to load: {missing}"
        atlas = LayeredTileAtlas()
        compiled = lib.compile_building(sample_spec, atlas, render_images=True, check_grounding=True)
        assert compiled["pixelDiff"] == 0, f"{dist_id}: 2-layer compile pixelDiff={compiled['pixelDiff']}"

        index_doc = {
            "district": dist_id,
            "region": dist_id,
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

        # Also verify CityPartLibrary loads parts_index.json & compiles 2-layer sample with 0px diff
        city_lib = CityPartLibrary("cyberpunk_city", [dist_id])
        city_atlas = LayeredTileAtlas()
        city_compiled = city_lib.compile_building(sample_spec, city_atlas, render_images=True, check_grounding=True)
        assert city_compiled["pixelDiff"] == 0 and city_compiled["dualCells"] > 0

        grand_total += len(index_entries)
        qa_records.append((dist_id, prefix, parts, compiled["image"]))
        print(f"[shared_cp_b:{dist_id}] Generated & verified {len(index_entries)} parts in {out_dir} (2L tiles={atlas.total_tiles}, diff=0)")
        for fam, ids in families.items():
            if ids:
                print(f"  - {fam}: {len(ids)}")

    if args.qa_sheet is not None:
        sheet_path = _render_qa_contact_sheet(qa_records, args.qa_sheet, scale=2)
        print(f"[shared_cp_b] Rendered 2x QA contact sheet -> {sheet_path}")

    print(f"[shared_cp_b] ALL OK — {grand_total} verified parts across 3 districts, 0 errors.")


if __name__ == "__main__":
    main()
