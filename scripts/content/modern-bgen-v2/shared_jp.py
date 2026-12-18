"""Regional Shared 16px Modular Building Part Library — Japan (`jp`).

Generates 121 verified 16px modular PNG parts (all prefixed `jp_*`) into
`tiledata/modern-city/global2000/shared_parts/jp/` plus `parts_index.json`.

Strict guarantees:
- Locked `fable-city.json` palette: pv=0, av=0, #000000=0px, multiple of 16px.
- Zero real brand logos, zero floating/detached pixels.
- Authentic Japanese 3/4 top-down pixel craft (kawara & onigawara eaves,
  ao-gawara glazed blue roofs, verdigris shrine copper roofs, zakkyo-biru
  tile walls, Kyoto machiya cedar lattice, Meiji/Showa akarenga brick,
  mansion balconies, koushi grilles, indigo/red noren curtains, konbini doors,
  street vending machines, glowing red chochin lanterns, grounded rooftop billboards).

Run:
    PYTHONPATH=harness/building-gen python3 scripts/content/modern-bgen-v2/shared_jp.py
"""
from __future__ import annotations

import json
from collections import deque
from pathlib import Path
from typing import Any

import numpy as np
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
    make_awning_overlay,
    make_door_overlay,
    make_parapet_deck_9slice,
    make_rooftop_prop,
    make_sign_overlay,
    make_sloped_roof_set,
    make_wall_set,
    make_window_overlay,
)

OUT_DIR = SHARED_PARTS_ROOT / "jp"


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


# ---------------------------------------------------------------------------
# 1. Flat Parapet Roof Decks (9-slice x 3 = 30 tiles)
# ---------------------------------------------------------------------------

def build_decks() -> dict[str, tuple[Image.Image, str, str]]:
    out: dict[str, tuple[Image.Image, str, str]] = {}

    # 1a. Concrete commercial waterproof roof deck with crisp coolwhite parapet
    conc = make_parapet_deck_9slice(
        "concrete", "coolwhite", deck_style="concrete", parapet_thick=3, trim_ramp="white",
    )
    # Add subtle coping seam ticks along north/south parapet edges
    for k in ("n", "s"):
        im = conc[k]
        y_cop = 1 if k == "n" else 12
        _set(im, 7, y_cop, rc("coolwhite", 2))
        _set(im, 15, y_cop, rc("coolwhite", 2))
    # Subtle maintenance hatch detail on cB
    _fill(conc["cB"], 4, 4, 12, 12, rc("concrete", 2))
    _fill(conc["cB"], 5, 5, 11, 11, rc("concrete", 4))
    _fill(conc["cB"], 6, 6, 10, 10, rc("concrete", 3))
    _set(conc["cB"], 7, 7, rc("concrete", 1))
    _set(conc["cB"], 8, 8, rc("concrete", 5))
    for k, im in conc.items():
        out[f"jp_deck_conc_{k}"] = (im, "structural", "Japanese concrete commercial flat roof deck")

    # 1b. Standing-seam steel metal deck with concrete parapet
    metal = make_parapet_deck_9slice(
        "steel", "concrete", deck_style="metal", parapet_thick=3, trim_ramp="coolwhite",
    )
    # Add subtle standing-seam rivet glints on cB
    for x in (1, 5, 9, 13):
        _set(metal["cB"], x, 3, rc("steel", 6))
        _set(metal["cB"], x, 11, rc("steel", 6))
    for k, im in metal.items():
        out[f"jp_deck_metal_{k}"] = (im, "structural", "Japanese standing-seam steel roof deck")

    # 1c. Okujou rooftop garden deck with stone planter curbing & blossom accents
    garden = make_parapet_deck_9slice(
        "concrete", "concrete", deck_style="garden", parapet_thick=3, trim_ramp="stone",
    )
    # Enhance cB with stepping stone slab + subtle cherry/sakura & marigold flecks
    _fill(garden["cB"], 5, 5, 11, 11, rc("stone", 4))
    _fill(garden["cB"], 6, 6, 10, 10, rc("stone", 5))
    _set(garden["cB"], 3, 4, rc("pink", 4))
    _set(garden["cB"], 12, 3, rc("yellow", 4))
    _set(garden["cB"], 4, 12, rc("pink", 5))
    _set(garden["cB"], 12, 12, rc("foliage", 6))
    for k, im in garden.items():
        out[f"jp_deck_garden_{k}"] = (im, "structural", "Japanese okujou rooftop garden deck")

    return out


# ---------------------------------------------------------------------------
# 2. Sloped 3/4 Roofs (10 tiles x 3 = 30 tiles)
# ---------------------------------------------------------------------------

def _polish_kawara_eaves(tiles: dict[str, Image.Image], body_ramp: str, cap_ramp: str) -> None:
    """Add authentic Japanese onigawara ridge ends and nokimarugawara round eave tiles."""
    b_hi = rc(body_ramp, -2)
    b_top = rc(body_ramp, -1)
    c_out = rc(cap_ramp, 0)
    c_mid = rc(cap_ramp, len(ramp(cap_ramp)) // 2)
    c_hi = rc(cap_ramp, -1)

    # Onigawara ornamental end-caps on ridge_l and ridge_r
    rl = tiles["ridge_l"]
    _fill(rl, 1, 1, 5, 7, c_out)
    _fill(rl, 2, 2, 4, 6, c_mid)
    _set(rl, 2, 2, c_hi)
    _set(rl, 3, 3, b_top)

    rr = tiles["ridge_r"]
    _fill(rr, 11, 1, 15, 7, c_out)
    _fill(rr, 12, 2, 14, 6, c_mid)
    _set(rr, 12, 2, c_hi)
    _set(rr, 13, 3, b_hi)

    # Round nokimarugawara eave discs on eave_l / eave_m / eave_r
    for key in ("eave_l", "eave_m", "eave_r"):
        im = tiles[key]
        x_start = 3 if key == "eave_l" else 1
        x_end = 13 if key == "eave_r" else 15
        for rx in range(x_start, x_end, 4):
            _set(im, rx, 13, b_top)
            _set(im, rx + 1, 13, c_hi)
            _set(im, rx, 14, c_mid)
            _set(im, rx + 1, 14, c_out)


def build_roofs() -> dict[str, tuple[Image.Image, str, str]]:
    out: dict[str, tuple[Image.Image, str, str]] = {}

    # 2a. Traditional ibushi/kuro clay kawara roof
    kawara = make_sloped_roof_set("ibushi", "kuro", pattern="kawara")
    _polish_kawara_eaves(kawara, "ibushi", "kuro")
    for k, im in kawara.items():
        out[f"jp_roof_kawara_{k}"] = (im, "structural", "Traditional Japanese ibushi clay kawara sloped roof")

    # 2b. Glazed blue ao-gawara suburban residential roof
    blue = make_sloped_roof_set("tile", "steel", pattern="kawara")
    _polish_kawara_eaves(blue, "tile", "steel")
    # Crisp glazed specular highlights on slope_mB
    for rx in (1, 5, 9, 13):
        _set(blue["slope_mB"], rx, 2, rc("tile", 6))
        _set(blue["slope_mB"], rx, 8, rc("tile", 6))
    for k, im in blue.items():
        out[f"jp_roof_blue_{k}"] = (im, "structural", "Japanese glazed blue ao-gawara sloped roof")

    # 2c. Patinated verdigris copper shrine/temple/retro roof (teal/midori)
    copper = make_sloped_roof_set("teal", "midori", pattern="mansard")
    # Brass/gold kazari-kanagu ornamental ridge fittings on ridge_l / ridge_r / ridge_m
    gold_hi, gold_mid, gold_dk = rc("yellow", 5), rc("yellow", 3), rc("yellow", 1)
    _fill(copper["ridge_l"], 1, 1, 5, 7, rc("midori", 0))
    _fill(copper["ridge_l"], 2, 2, 4, 6, gold_mid)
    _set(copper["ridge_l"], 2, 2, gold_hi)
    _fill(copper["ridge_r"], 11, 1, 15, 7, rc("midori", 0))
    _fill(copper["ridge_r"], 12, 2, 14, 6, gold_mid)
    _set(copper["ridge_r"], 12, 2, gold_hi)
    # Subtle brass ridge clasp on ridge_m
    _fill(copper["ridge_m"], 7, 3, 9, 6, gold_mid)
    _set(copper["ridge_m"], 7, 3, gold_hi)
    _set(copper["ridge_m"], 8, 5, gold_dk)
    # Copper patina highlights along eaves
    for key in ("eave_l", "eave_m", "eave_r"):
        im = copper[key]
        x0 = 3 if key == "eave_l" else 0
        x1 = 13 if key == "eave_r" else 16
        for x in range(x0, x1, 6):
            _set(im, x + 1, 12, rc("midori", 7))
            _set(im, x + 1, 13, rc("teal", 4))
    for k, im in copper.items():
        out[f"jp_roof_copper_{k}"] = (im, "structural", "Japanese patinated copper shrine/retro sloped roof")

    return out


# ---------------------------------------------------------------------------
# 3. Wall Sets (7 tiles x 5 = 35 tiles)
# ---------------------------------------------------------------------------

def build_walls() -> dict[str, tuple[Image.Image, str, str]]:
    out: dict[str, tuple[Image.Image, str, str]] = {}

    # 3a. Kinari/concrete Japanese commercial ceramic tile-grid wall (zakkyo-biru)
    tile_w = make_wall_set("kinari", "concrete", texture="tile_grid", plinth_ramp="stone")
    # Subtle warm glazed tile shimmer on mB + clean floor spandrel
    for y in (4, 8):
        for x in (0, 8):
            _set(tile_w["mB"], x, y, rc("kinari", 5))
            _set(tile_w["mB"], x + 1, y + 1, rc("kinari", 4))
    for k, im in tile_w.items():
        out[f"jp_wall_tile_{k}"] = (im, "structural", "Japanese commercial ceramic tile-grid wall")

    # 3b. Traditional machiya charred darkwood + cedar vertical timber wall
    machiya = make_wall_set("darkwood", "cedar", texture="wood_siding", plinth_ramp="stone")
    # Enhance with authentic vertical machiya wood batten rhythm + warm cedar beams
    dw_lo, dw_mid, dw_hi = rc("darkwood", 1), rc("darkwood", 3), rc("darkwood", 4)
    cd_lo, cd_mid, cd_hi = rc("cedar", 1), rc("cedar", 3), rc("cedar", 5)
    for k, im in machiya.items():
        is_gf = k.startswith("gf_")
        y_end = 11 if is_gf else 15
        x_start = 2 if k.endswith("_l") else 0
        x_end = 14 if k.endswith("_r") else 16
        # Vertical cedar/darkwood shitami-ita battens
        for y in range(2, y_end):
            for x in range(x_start, x_end):
                if x % 4 == 0:
                    _set(im, x, y, dw_lo)
                elif x % 4 == 1:
                    _set(im, x, y, dw_hi if (y + x) % 5 != 0 else cd_lo)
                else:
                    _set(im, x, y, dw_mid)
        # Cedar horizontal nuki beam accent
        _fill(im, x_start, 2, x_end, 3, cd_mid)
        if not is_gf:
            _fill(im, x_start, 13, x_end, 14, cd_lo)
        else:
            # Cut granite foundation stones along bottom plinth
            for sx in range(x_start, x_end, 5):
                _set(im, sx, 12, rc("stone", 5))
                _set(im, sx, 13, rc("stone", 1))
        if k == "mB":
            # Subtle decorative cedar vertical strut
            _fill(im, 7, 2, 9, 14, cd_mid)
            _fill(im, 7, 2, 8, 14, cd_hi)
    for k, im in machiya.items():
        out[f"jp_wall_machiya_{k}"] = (im, "structural", "Traditional Japanese machiya darkwood/cedar wall")

    # 3c. Cream/concrete suburban mortar stucco house wall
    stucco = make_wall_set("cream", "concrete", texture="stucco", plinth_ramp="concrete")
    for k, im in stucco.items():
        out[f"jp_wall_stucco_{k}"] = (im, "structural", "Japanese suburban cream mortar stucco wall")

    # 3d. Tokyo office tower glass curtain wall with steel mullions
    glass_w = make_wall_set("glass", "steel", texture="curtain_glass", plinth_ramp="steel")
    # Crisp sky reflection streaks on mB and polished granite lobby base on gf_*
    for k_idx in range(4):
        _set(glass_w["mB"], 2 + k_idx, 9 - k_idx, rc("glass", 6))
        _set(glass_w["mB"], 10 + k_idx, 8 - k_idx, rc("glass", 6))
    for k in ("gf_l", "gf_m", "gf_r"):
        im = glass_w[k]
        x0 = 2 if k == "gf_l" else 0
        x1 = 14 if k == "gf_r" else 16
        _fill(im, x0, 10, x1, 11, rc("steel", 5))
        _fill(im, x0, 11, x1, 15, rc("steel", 2))
        _fill(im, x0, 15, x1, 16, rc("steel", 0))
    for k, im in glass_w.items():
        out[f"jp_wall_glass_{k}"] = (im, "structural", "Tokyo office tower curtain-glass wall")

    # 3e. Retro Meiji/Showa akarenga red brick + stone trim wall
    brick_w = make_wall_set("brick", "stone", texture="brick", plinth_ramp="stone")
    # Add Meiji-style white/stone horizontal band & corner quoining on l/r
    for k in ("l", "gf_l"):
        im = brick_w[k]
        for qy in (2, 6, 10):
            if qy + 2 <= (11 if k.startswith("gf") else 15):
                _fill(im, 1, qy, 4, qy + 2, rc("stone", 5))
                _set(im, 1, qy, rc("stone", 6))
    for k in ("r", "gf_r"):
        im = brick_w[k]
        for qy in (2, 6, 10):
            if qy + 2 <= (11 if k.startswith("gf") else 15):
                _fill(im, 12, qy, 15, qy + 2, rc("stone", 4))
                _set(im, 14, qy + 1, rc("stone", 2))
    for k, im in brick_w.items():
        out[f"jp_wall_brick_{k}"] = (im, "structural", "Retro Meiji/Showa red brick and stone wall")

    return out


# ---------------------------------------------------------------------------
# 4. Windows (7 transparent overlays)
# ---------------------------------------------------------------------------

def _make_jp_balcony() -> Image.Image:
    """Bespoke 16x16 Japanese manshon (apartment) balcony with glass rail & cast shadow."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    st_out, st_lo, st_mid, st_hi = rc("steel", 0), rc("steel", 2), rc("steel", 4), rc("steel", 6)
    cw_lo, cw_mid, cw_hi = rc("coolwhite", 1), rc("coolwhite", 3), rc("coolwhite", 5)
    gl_dk, gl_mid, gl_hi = rc("glass", 1), rc("glass", 3), rc("glass", 5)

    # Recessed sliding terrace window behind railing (y=1..10)
    _fill(im, 2, 1, 14, 10, st_out)
    _fill(im, 3, 2, 13, 9, gl_mid)
    _fill(im, 3, 2, 13, 4, gl_dk)
    _fill(im, 7, 2, 9, 9, st_mid)  # center sliding sash stile
    _set(im, 4, 6, gl_hi)
    _set(im, 5, 5, gl_hi)
    _set(im, 10, 6, gl_hi)

    # 3/4 projecting balcony deck + frosted glass/concrete handrail (y=8..15)
    _fill(im, 0, 8, 16, 9, st_out)       # top handrail outline
    _fill(im, 1, 9, 15, 10, cw_hi)       # top bright metal handrail
    _fill(im, 0, 9, 1, 15, st_out)       # left side post
    _fill(im, 15, 9, 16, 15, st_out)     # right side post
    # Frosted balcony privacy panel with crisp vertical aluminum mullions
    _fill(im, 1, 10, 15, 14, cw_mid)
    for x in (4, 8, 12):
        _fill(im, x, 10, x + 1, 14, st_lo)
    _fill(im, 1, 10, 15, 11, gl_hi)      # glass rail upper reflection
    # Concrete slab front lip + underside cast shadow
    _fill(im, 0, 13, 16, 15, cw_lo)
    _fill(im, 1, 13, 15, 14, cw_hi)
    _fill(im, 0, 15, 16, 16, st_out)
    return im


def _make_jp_lattice_window() -> Image.Image:
    """Bespoke 16x16 traditional machiya koushi (wood grille) window."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    dw_out, dw_dk, dw_mid = rc("darkwood", 0), rc("darkwood", 1), rc("darkwood", 3)
    cd_lo, cd_mid, cd_hi = rc("cedar", 1), rc("cedar", 3), rc("cedar", 5)

    # Recessed outer timber frame + top overhang lintel
    _fill(im, 1, 1, 15, 3, dw_out)
    _fill(im, 2, 2, 14, 3, cd_hi)
    _fill(im, 2, 3, 14, 14, dw_out)
    # Warm shadowy interior behind koushi slats
    _fill(im, 3, 4, 13, 13, rc("cha", 1))
    # Subtle warm interior glow sliver near middle
    _fill(im, 4, 6, 12, 10, rc("cha", 2))
    # Fine vertical cedar koushi slats (1px wide, every 2px)
    for x in range(3, 13, 2):
        _fill(im, x, 4, x + 1, 13, cd_mid)
        _set(im, x, 4, cd_hi)
    # Horizontal cross-bars (nuki)
    _fill(im, 3, 7, 13, 8, cd_lo)
    _fill(im, 3, 11, 13, 12, cd_lo)
    # Grounded window sill
    _fill(im, 1, 13, 15, 14, cd_hi)
    _fill(im, 1, 14, 15, 15, dw_dk)
    return im


def build_windows() -> dict[str, tuple[Image.Image, str, str]]:
    out: dict[str, tuple[Image.Image, str, str]] = {}

    # 4a. Shoji window (enhanced with warm washi gradient & lintel shadow)
    shoji = make_window_overlay("darkwood", "cream", style="shoji", sill_ramp="cedar")
    _fill(shoji, 3, 3, 13, 4, rc("cream", 4))
    _set(shoji, 4, 4, rc("cream", 6))
    _set(shoji, 7, 4, rc("cream", 6))
    _set(shoji, 10, 4, rc("cream", 6))
    out["jp_win_shoji"] = (shoji, "window", "Japanese shoji washi lattice window")

    # 4b. Aluminum-sash casement / sliding window
    casement = make_window_overlay("steel", "glass", style="casement", sill_ramp="coolwhite", lit=False)
    out["jp_win_casement"] = (casement, "window", "Japanese aluminum-sash window")

    # 4c. Warm lit evening window
    casement_lit = make_window_overlay("steel", "glass", style="casement", sill_ramp="coolwhite", lit=True)
    # Add warm orange lower interior curtain warmth
    _fill(casement_lit, 4, 9, 7, 12, rc("orange", 4))
    _fill(casement_lit, 9, 9, 12, 12, rc("orange", 4))
    out["jp_win_casement_lit"] = (casement_lit, "window", "Lit Japanese evening window")

    # 4d. Commercial ribbon window
    ribbon = make_window_overlay("steel", "glass", style="ribbon", sill_ramp="coolwhite", lit=False)
    out["jp_win_ribbon"] = (ribbon, "window", "Japanese commercial horizontal ribbon window")

    # 4e. Mansion apartment balcony
    out["jp_win_balc"] = (_make_jp_balcony(), "window", "Japanese manshon apartment balcony window")

    # 4f. Konbini / cafe 2x1 wide shopfront window
    shop = make_window_overlay("steel", "glass", style="shopfront_2x1", sill_ramp="coolwhite", lit=False)
    # Subtle warm interior display shelves visible behind lower glass
    _fill(shop, 4, 9, 14, 12, rc("cream", 3))
    _fill(shop, 5, 10, 13, 11, rc("orange", 4))
    _fill(shop, 18, 9, 28, 12, rc("cream", 3))
    _fill(shop, 19, 10, 27, 11, rc("teal", 3))
    # Crisp glass specular diagonal over shelves
    for k in range(6):
        _set(shop, 6 + k, 11 - k, rc("glass", 6))
        _set(shop, 19 + k, 11 - k, rc("glass", 6))
    out["jp_win_shop_2x1"] = (shop, "window", "Japanese konbini/cafe 2x1 display window")

    # 4g. Machiya koushi wooden grille window
    out["jp_win_lattice"] = (_make_jp_lattice_window(), "window", "Traditional machiya koushi wooden grille window")

    return out


# ---------------------------------------------------------------------------
# 5. Doors (5 transparent flush bottom-row overlays)
# ---------------------------------------------------------------------------

def _make_jp_noren_door_2x1() -> Image.Image:
    """Bespoke 32x16 Japanese sliding wood shop door with hanging indigo/red noren curtain!"""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    dw_out, dw_lo, dw_mid = rc("darkwood", 0), rc("darkwood", 2), rc("darkwood", 4)
    cd_lo, cd_mid, cd_hi = rc("cedar", 1), rc("cedar", 3), rc("cedar", 5)
    nv_out, nv_dk, nv_mid, nv_hi = rc("navy", 0), rc("navy", 1), rc("navy", 3), rc("navy", 4)
    rd_mid, rd_hi = rc("red", 3), rc("red", 4)
    cr_lo, cr_mid, cr_hi = rc("cream", 3), rc("cream", 5), rc("cream", 6)

    # Timber door jamb & recessed warm sliding wood door (x=2..30, y=1..16)
    _fill(im, 2, 1, 30, 16, dw_out)
    _fill(im, 3, 2, 29, 15, cd_lo)
    # Sliding wooden door panels below curtain (y=8..14) with glowing shoji lower-mid band
    _fill(im, 4, 8, 28, 14, dw_mid)
    for gx in (5, 9, 13, 17, 21, 25):
        _fill(im, gx, 8, gx + 2, 11, cr_mid)
        _set(im, gx, 8, cr_hi)
    _fill(im, 4, 11, 28, 12, cd_mid)
    _fill(im, 15, 8, 17, 14, dw_out)  # center sliding overlap stile

    # Stone threshold step flush at y=14..15
    _fill(im, 1, 14, 31, 15, rc("stone", 5))
    _fill(im, 1, 15, 31, 16, rc("stone", 1))

    # Bamboo/cedar noren hanging pole across top (y=0..2)
    _fill(im, 1, 0, 31, 1, dw_out)
    _fill(im, 1, 1, 31, 2, cd_hi)
    _fill(im, 1, 2, 31, 3, cd_lo)

    # 4-panel split indigo noren fabric curtain (y=2..9) with crimson lower trim & abstract white crest dots
    panels = [(3, 9), (10, 16), (17, 23), (24, 29)]
    for idx, (px0, px1) in enumerate(panels):
        # Hanging cloth loops on pole
        _set(im, px0 + 1, 1, nv_out)
        _set(im, px1 - 2, 1, nv_out)
        # Main indigo curtain flap
        _fill(im, px0, 2, px1, 9, nv_mid)
        _fill(im, px0, 2, px1, 3, nv_hi)
        _fill(im, px0, 7, px1, 8, rd_mid)    # crimson accent band
        _fill(im, px0, 8, px1, 9, nv_dk)     # hem shadow
        # Subtle white geometric crest/stripe emblem (abstract, zero brand logos)
        cx = (px0 + px1) // 2
        if idx in (1, 2):
            _fill(im, cx - 1, 4, cx + 1, 6, cr_hi)
            _set(im, cx, 5, rd_hi)
        else:
            _set(im, cx, 4, cr_hi)
            _set(im, cx - 1, 5, cr_lo)
            _set(im, cx + 1, 5, cr_lo)
        # Cast shadow directly under curtain onto door behind
        _fill(im, px0, 9, px1, 10, dw_out)

    # Warm glowing interior peek inside the 3 narrow vertical slits between flaps
    for slit_x in (9, 16, 23):
        _fill(im, slit_x, 3, slit_x + 1, 9, cr_lo)
        _set(im, slit_x, 3, dw_out)

    return im


def _make_jp_konbini_door_2x1() -> Image.Image:
    """Bespoke 32x16 Japanese 24h konbini auto sliding glass door with crisp white/teal fascia."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_lo, st_mid, st_hi = rc("steel", 0), rc("steel", 2), rc("steel", 4), rc("steel", 6)
    wh_mid, wh_hi = rc("white", 4), rc("white", 6)
    tl_dk, tl_mid, tl_hi = rc("teal", 1), rc("teal", 3), rc("teal", 5)
    gl_dk, gl_mid, gl_hi, gl_top = rc("glass", 1), rc("glass", 3), rc("glass", 5), rc("glass", 6)

    # Outer aluminum storefront portal
    _fill(im, 1, 0, 31, 16, st_out)
    # Bright white illuminated fascia header with signature teal/green stripe (generic, zero logos)
    _fill(im, 2, 1, 30, 5, wh_hi)
    _fill(im, 2, 2, 30, 3, tl_mid)
    _fill(im, 2, 3, 30, 4, rc("green", 4))
    _fill(im, 2, 4, 30, 5, wh_mid)
    _fill(im, 2, 5, 30, 6, st_lo)  # motion-sensor bar

    # Automatic double sliding glass leaves (x=3..29, y=6..14)
    _fill(im, 3, 6, 29, 14, gl_mid)
    _fill(im, 3, 6, 29, 7, gl_dk)
    # Bright warm interior floor/aisle hint visible through lower glass
    _fill(im, 4, 11, 14, 14, rc("cream", 4))
    _fill(im, 18, 11, 28, 14, rc("cream", 4))
    # Aluminum door frames & center seam + safety horizontal decal line
    _fill(im, 3, 6, 4, 14, st_hi)
    _fill(im, 28, 6, 29, 14, st_hi)
    _fill(im, 15, 6, 17, 14, st_mid)
    _fill(im, 16, 6, 17, 14, st_out)
    _fill(im, 4, 9, 15, 10, tl_hi)
    _fill(im, 17, 9, 28, 10, tl_hi)
    # Crisp glass reflections
    for k in range(3):
        _set(im, 6 + k, 8 - k, gl_top)
        _set(im, 20 + k, 8 - k, gl_top)

    # Flush metal entrance mat & threshold at y=14..15
    _fill(im, 1, 14, 31, 15, st_hi)
    _fill(im, 6, 14, 26, 15, tl_dk)
    _fill(im, 1, 15, 31, 16, st_out)
    return im


def build_doors() -> dict[str, tuple[Image.Image, str, str]]:
    out: dict[str, tuple[Image.Image, str, str]] = {}

    # 5a. 1x1 Traditional Japanese sliding wood door (hikido)
    sliding = make_door_overlay(
        "darkwood", "cedar", width_tiles=1, style="sliding_jp", canopy_ramp="darkwood",
    )
    out["jp_door_sliding_1x1"] = (sliding, "door_cavity", "Traditional Japanese hikido sliding wood door")

    # 5b. 2x1 Bespoke indigo/red noren shop curtain over sliding wood door
    out["jp_door_noren_2x1"] = (
        _make_jp_noren_door_2x1(),
        "door_cavity",
        "Japanese noren curtain shop entrance over sliding wood door",
    )

    # 5c. 2x1 Bespoke konbini auto sliding glass entrance
    out["jp_door_konbini_2x1"] = (
        _make_jp_konbini_door_2x1(),
        "door_cavity",
        "Japanese konbini automatic glass door with white/teal fascia",
    )

    # 5d. 2x1 Shotengai corrugated roll-up steel shutter door
    shutter = make_door_overlay(
        "steel", "coolwhite", width_tiles=2, style="shutter", canopy_ramp="steel",
    )
    # Add central chrome pull-handle recess near bottom of shutter
    _fill(shutter, 14, 11, 18, 13, rc("steel", 1))
    _fill(shutter, 15, 11, 17, 12, rc("coolwhite", 5))
    out["jp_door_shutter_2x1"] = (shutter, "door_cavity", "Japanese shotengai roll-up steel shutter 2x1")

    # 5e. 1x1 Modern manshon/apartment steel entry door
    apt = make_door_overlay(
        "coolwhite", "navy", width_tiles=1, style="steel_apt", canopy_ramp="concrete",
    )
    # Add tiny brass intercom/mailbox plate on left jamb
    _set(apt, 3, 8, rc("yellow", 4))
    _set(apt, 3, 9, rc("steel", 1))
    out["jp_door_apt_1x1"] = (apt, "door_cavity", "Japanese manshon/apartment steel entry door")

    return out


# ---------------------------------------------------------------------------
# 6. Awnings, Signs & Rooftop/Street Props (14 transparent overlays)
# ---------------------------------------------------------------------------

def _make_jp_vending_1x1() -> Image.Image:
    """Bespoke 16x16 Japanese street-side beverage vending machine (jidohanbaiki)."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    st_out, st_lo, st_mid = rc("steel", 0), rc("steel", 2), rc("steel", 4)
    wh_lo, wh_mid, wh_hi = rc("coolwhite", 2), rc("coolwhite", 4), rc("white", 6)
    rd_lo, rd_mid, rd_hi = rc("red", 2), rc("red", 3), rc("red", 4)
    gl_hi = rc("glass", 6)

    # Grounded 3/4 vending cabinet body (x=2..14, y=1..16)
    _fill(im, 2, 1, 14, 15, st_out)
    # 3/4 top surface cap (y=2..4)
    _fill(im, 3, 2, 13, 4, wh_hi)
    _fill(im, 3, 3, 13, 4, wh_mid)
    # Side vertical crimson accent strip & main white front face
    _fill(im, 3, 4, 13, 14, wh_lo)
    _fill(im, 12, 4, 13, 14, rd_mid)
    _set(im, 12, 4, rd_hi)
    # Illuminated upper drink display window (x=4..11, y=4..9)
    _fill(im, 4, 4, 12, 10, st_lo)
    _fill(im, 4, 5, 11, 9, gl_hi)
    # Two rows of crisp tiny colorful drink cans/bottles
    row1 = [rd_mid, rc("blue", 4), rc("green", 4), rc("orange", 4), rd_hi, rc("teal", 4), rc("yellow", 4)]
    row2 = [rc("blue", 3), rc("yellow", 4), rd_mid, rc("green", 3), rc("blue", 4), rc("orange", 3), rc("pink", 4)]
    for i, c in enumerate(row1):
        _set(im, 4 + i, 5, c)
        _set(im, 4 + i, 6, c)
    for i, c in enumerate(row2):
        _set(im, 4 + i, 7, c)
        _set(im, 4 + i, 8, c)
    # Price/selection button bar (y=9) + coin slot
    _fill(im, 4, 9, 11, 10, rc("white", 5))
    _set(im, 5, 9, rd_hi)
    _set(im, 7, 9, rc("blue", 4))
    _set(im, 9, 9, rd_hi)
    _set(im, 11, 10, rc("yellow", 4))
    # Lower recessed pickup bin chute (x=4..11, y=11..14)
    _fill(im, 4, 11, 11, 14, st_out)
    _fill(im, 5, 12, 10, 13, st_mid)
    # Grounded steel base feet & cast shadow at y=14..15
    _fill(im, 2, 14, 14, 15, rd_lo)
    _fill(im, 2, 15, 14, 16, st_out)
    return im


def _make_jp_lanterns_2x1() -> Image.Image:
    """Bespoke 32x16 glowing red izakaya chochin lanterns hung on a continuous cedar beam."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    dw_out, dw_mid = rc("darkwood", 0), rc("darkwood", 2)
    cd_mid, cd_hi = rc("cedar", 3), rc("cedar", 5)
    rd_out, rd_dk, rd_mid, rd_hi = rc("red", 0), rc("red", 1), rc("red", 3), rc("red", 4)
    or_hi, yl_hi = rc("orange", 4), rc("yellow", 5)

    # Continuous cedar eave rail across top (y=2..4) — guarantees 1 single 8-connected component!
    _fill(im, 1, 2, 31, 3, dw_out)
    _fill(im, 1, 3, 31, 4, cd_hi)
    _fill(im, 1, 4, 31, 5, cd_mid)

    # Three plump ribbed glowing red paper lanterns hanging at x centers 6, 16, 26
    for cx in (6, 16, 26):
        # Hanging cord & top black lacquer cap
        _fill(im, cx - 1, 4, cx + 1, 6, dw_out)
        _fill(im, cx - 2, 5, cx + 2, 6, dw_out)
        # Oval glowing paper body (y=6..13)
        _fill(im, cx - 3, 6, cx + 3, 13, rd_out)
        _fill(im, cx - 2, 6, cx + 2, 13, rd_mid)
        _fill(im, cx - 3, 7, cx + 3, 12, rd_mid)
        # Warm inner candle glow & horizontal bamboo rib rings
        _fill(im, cx - 2, 7, cx + 2, 11, rd_hi)
        _fill(im, cx - 1, 8, cx + 1, 11, or_hi)
        _set(im, cx - 1, 8, yl_hi)
        _set(im, cx, 9, yl_hi)
        # Subtle dark paper rib lines
        for ry in (7, 10):
            _set(im, cx - 3, ry, rd_dk)
            _set(im, cx + 2, ry, rd_dk)
        # Bottom wooden cap + tiny tassel
        _fill(im, cx - 2, 13, cx + 2, 14, dw_out)
        _fill(im, cx - 1, 14, cx + 1, 15, dw_mid)
    return im


def _make_jp_billboard_2x1() -> Image.Image:
    """Bespoke 32x16 Japanese rooftop steel-framed billboard firmly grounded on posts."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_lo, st_mid, st_hi = rc("steel", 0), rc("steel", 2), rc("steel", 4), rc("steel", 6)
    rd_out, rd_mid, rd_hi = rc("red", 1), rc("red", 3), rc("red", 4)
    wh_mid, wh_hi = rc("white", 4), rc("white", 6)
    yl_hi = rc("yellow", 5)

    # Top floodlight hood brackets (y=0..2)
    for lx in (7, 23):
        _fill(im, lx, 0, lx + 3, 2, st_out)
        _set(im, lx + 1, 1, yl_hi)

    # Outer steel billboard frame (x=2..30, y=1..12)
    _fill(im, 2, 1, 30, 12, st_out)
    _fill(im, 3, 2, 29, 11, st_hi)
    # Illuminated signboard face: vibrant crimson left emblem block + bright white graphic band
    _fill(im, 4, 3, 28, 10, wh_hi)
    _fill(im, 4, 3, 12, 10, rd_mid)
    _fill(im, 4, 3, 12, 4, rd_hi)
    _fill(im, 6, 5, 10, 8, yl_hi)      # geometric sun/diamond accent (no brand logo)
    _set(im, 7, 6, rd_out)
    # Abstract crisp horizontal display bars on right half
    _fill(im, 14, 4, 26, 6, rc("navy", 2))
    _fill(im, 14, 7, 22, 8, rd_mid)
    _fill(im, 23, 7, 26, 8, rc("teal", 3))
    _fill(im, 14, 9, 27, 10, wh_mid)

    # Twin grounded steel I-beam support posts + diagonal cross-bracing down to y=15!
    _fill(im, 5, 12, 8, 16, st_out)
    _fill(im, 6, 12, 7, 15, st_mid)
    _fill(im, 24, 12, 27, 16, st_out)
    _fill(im, 25, 12, 26, 15, st_mid)
    # Cross brace bar & grounded base plates (flush at y=15)
    _fill(im, 8, 13, 24, 14, st_lo)
    _fill(im, 4, 14, 9, 16, st_out)
    _fill(im, 5, 14, 8, 15, st_hi)
    _fill(im, 23, 14, 28, 16, st_out)
    _fill(im, 24, 14, 27, 15, st_hi)
    return im


def _make_jp_neon_vertical(bg_ramp: str, text_ramp: str, accent_ramp: str) -> Image.Image:
    """Enhanced 16x32 Japanese sode-kanban vertical neon blade sign with mounting brackets."""
    im = make_sign_overlay(bg_ramp, text_ramp, width_tiles=1, height_tiles=2, vertical=True)
    st_out, st_hi = rc("steel", 0), rc("steel", 5)
    ac_hi = rc(accent_ramp, -1)
    # Side steel wall-mounting brackets on left side (x=0..3) at y=6 and y=24
    for by in (6, 24):
        _fill(im, 0, by, 4, by + 3, st_out)
        _fill(im, 1, by + 1, 3, by + 2, st_hi)
    # Neon glowing right edge highlight strip
    _fill(im, 11, 3, 12, 29, ac_hi)
    return im


def _make_jp_hvac() -> Image.Image:
    """Authentic Japanese shitsugaiki AC condenser unit with circular front fan grille."""
    im = make_rooftop_prop("hvac", main_ramp="coolwhite", accent_ramp="steel")
    st_out, st_lo, st_mid = rc("steel", 0), rc("steel", 2), rc("steel", 4)
    # Replace front vertical grille with iconic circular Japanese condenser fan + right control panel
    _fill(im, 4, 9, 10, 13, st_out)
    _fill(im, 5, 10, 9, 12, st_lo)
    _set(im, 6, 10, st_mid)
    _set(im, 7, 11, st_mid)
    _fill(im, 11, 10, 12, 12, rc("coolwhite", 2))
    # Two grounded rubber mounting feet
    _fill(im, 3, 14, 6, 15, st_out)
    _fill(im, 10, 14, 13, 15, st_out)
    return im


def build_awnings_signs_props() -> dict[str, tuple[Image.Image, str, str]]:
    out: dict[str, tuple[Image.Image, str, str]] = {}

    # Awnings (3)
    out["jp_awning_red_2x1"] = (
        make_awning_overlay("red", "white", width_tiles=2, striped=True),
        "prop_addon",
        "Japanese red/white striped shop awning 2x1",
    )
    out["jp_awning_navy_2x1"] = (
        make_awning_overlay("navy", "cream", width_tiles=2, striped=True),
        "prop_addon",
        "Japanese navy/cream striped shop awning 2x1",
    )
    out["jp_awning_green_2x1"] = (
        make_awning_overlay("green", "white", width_tiles=2, striped=True),
        "prop_addon",
        "Japanese green/white kissaten shop awning 2x1",
    )

    # Signs (3)
    out["jp_sign_neon_v_1x2"] = (
        _make_jp_neon_vertical("red", "yellow", "orange"),
        "prop_addon",
        "Tokyo vertical red/yellow neon blade sign 1x2",
    )
    out["jp_sign_neon_v2_1x2"] = (
        _make_jp_neon_vertical("blue", "white", "glass"),
        "prop_addon",
        "Tokyo vertical blue/white neon blade sign 1x2",
    )
    horiz = make_sign_overlay("white", "red", width_tiles=2, height_tiles=1, vertical=False)
    # Add crisp navy outline accents & top rim highlight on horizontal lightbox sign
    _fill(horiz, 2, 4, 30, 5, rc("red", 3))
    _fill(horiz, 2, 11, 30, 12, rc("navy", 2))
    out["jp_sign_horiz_2x1"] = (
        horiz,
        "prop_addon",
        "Japanese illuminated horizontal shopfront sign 2x1",
    )

    # Street & Rooftop Props (8)
    out["jp_prop_vending_1x1"] = (
        _make_jp_vending_1x1(),
        "prop_addon",
        "Japanese beverage vending machine alcove 1x1",
    )
    out["jp_prop_lanterns_2x1"] = (
        _make_jp_lanterns_2x1(),
        "prop_addon",
        "Japanese glowing red chochin izakaya lanterns 2x1",
    )
    out["jp_prop_hvac"] = (
        _make_jp_hvac(),
        "prop_addon",
        "Japanese rooftop/wall AC condenser unit (shitsugaiki)",
    )
    out["jp_prop_tank"] = (
        make_rooftop_prop("water_tank", main_ramp="steel", accent_ramp="coolwhite"),
        "prop_addon",
        "Japanese elevated rooftop FRP water tank",
    )
    out["jp_prop_penthouse_2x2"] = (
        make_rooftop_prop("penthouse_2x2", main_ramp="steel", accent_ramp="concrete"),
        "prop_addon",
        "Japanese rooftop stair/elevator penthouse (touya) 2x2",
    )
    out["jp_prop_antenna"] = (
        make_rooftop_prop("antenna_unit", main_ramp="steel", accent_ramp="coolwhite"),
        "prop_addon",
        "Japanese grounded rooftop TV/cell antenna mast",
    )
    out["jp_prop_solar_2x1"] = (
        make_rooftop_prop("solar", main_ramp="steel", accent_ramp="concrete"),
        "prop_addon",
        "Japanese rooftop solar panel array 2x1",
    )
    out["jp_prop_billboard_2x1"] = (
        _make_jp_billboard_2x1(),
        "prop_addon",
        "Japanese rooftop steel-framed billboard grounded on posts 2x1",
    )

    return out


# ---------------------------------------------------------------------------
# Main Build & Verification
# ---------------------------------------------------------------------------

def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    all_parts: dict[str, tuple[Image.Image, str, str]] = {}
    for builder in (
        build_decks,
        build_roofs,
        build_walls,
        build_windows,
        build_doors,
        build_awnings_signs_props,
    ):
        batch = builder()
        for pid, val in batch.items():
            assert pid.startswith("jp_"), f"Part ID '{pid}' must start with 'jp_'"
            assert pid not in all_parts, f"Duplicate part ID '{pid}'"
            all_parts[pid] = val

    index_entries: list[dict[str, Any]] = []
    for pid, (im, role, desc) in all_parts.items():
        _check_single_component(im, pid)
        info = verify_modern_part(im, pid)
        out_path = OUT_DIR / f"{pid}.png"
        save_modern_part(im, out_path)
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

    # Cross-check with ModernPartLibrary role inference
    lib = ModernPartLibrary(regions=["jp"])
    missing = [pid for pid in all_parts if pid not in lib.part_images]
    assert not missing, f"ModernPartLibrary failed to load: {missing}"

    index_doc = {
        "region": "jp",
        "prefix": "jp_",
        "count": len(index_entries),
        "palette": "harness/building-gen/palettes/fable-city.json",
        "families": {
            "decks": [e["id"] for e in index_entries if e["id"].startswith("jp_deck_")],
            "roofs": [e["id"] for e in index_entries if e["id"].startswith("jp_roof_")],
            "walls": [e["id"] for e in index_entries if e["id"].startswith("jp_wall_")],
            "windows": [e["id"] for e in index_entries if e["id"].startswith("jp_win_")],
            "doors": [e["id"] for e in index_entries if e["id"].startswith("jp_door_")],
            "awnings": [e["id"] for e in index_entries if e["id"].startswith("jp_awning_")],
            "signs": [e["id"] for e in index_entries if e["id"].startswith("jp_sign_")],
            "props": [e["id"] for e in index_entries if e["id"].startswith("jp_prop_")],
        },
        "parts": index_entries,
    }
    index_path = OUT_DIR / "parts_index.json"
    index_path.write_text(json.dumps(index_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"[shared_jp] Generated & verified {len(index_entries)} parts in {OUT_DIR}")
    for fam, ids in index_doc["families"].items():
        print(f"  - {fam}: {len(ids)}")


if __name__ == "__main__":
    main()
