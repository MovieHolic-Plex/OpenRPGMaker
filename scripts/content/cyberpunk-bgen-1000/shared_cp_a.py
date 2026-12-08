"""Cyberpunk Shared 16px Modular Building Part Library — Set A (`megacorp`, `kowloon`, `neon_arcade`).

Generates verified 16px modular PNG parts + `parts_index.json` for 3 districts:
  1. `tiledata/cyberpunk-city/bgen1000/shared_parts/megacorp/`    (`cp_mc_*`, 42 parts)
  2. `tiledata/cyberpunk-city/bgen1000/shared_parts/kowloon/`     (`cp_kw_*`, 42 parts)
  3. `tiledata/cyberpunk-city/bgen1000/shared_parts/neon_arcade/` (`cp_na_*`, 42 parts)

Strict architectural & technical guarantees:
- 100% flat-roof / stepped-parapet 3/4 cyberpunk architecture (ZERO pitched Victorian
  gables, ZERO brick chimneys, ZERO gothic dormers, ZERO garish yellow mud).
- Locked `harness/building-gen/palettes/fable-city.json` palette ONLY:
  pv=0, av=0, #000000=0px, dimensions multiple of 16px, single 8-connected component per part.
- Complete composable 2-layer `LayeredTileAtlas` kit per district:
  9-slice flat roof deck (10), 2 distinct wall material sets w/ 1F plinths (14),
  transparent windows (5), grounded doors/portals/shutters (4), cantilevered awnings (2),
  neon fascia/blade signs (3), and grounded rooftop mechanical/holo props (4).

Run:
    PYTHONPATH=harness/building-gen python3 scripts/content/cyberpunk-bgen-1000/shared_cp_a.py
"""
from __future__ import annotations

import json
from collections import deque
from pathlib import Path
from typing import Any, Callable

import numpy as np
from PIL import Image

from building_gen.combinator import LayeredTileAtlas
from building_gen.modern2000_lib import (
    REPO,
    TRANSPARENT,
    ModernPartLibrary,
    rc,
    save_modern_part,
    verify_modern_part,
)
from building_gen.modern_art_primitives import (
    make_parapet_deck_9slice,
    make_wall_set,
)

SHARED_CP_ROOT = REPO / "tiledata/cyberpunk-city/bgen1000/shared_parts"

Color = tuple[int, int, int, int]


# ---------------------------------------------------------------------------
# Low-level Pixel Helpers & Connectivity Gate
# ---------------------------------------------------------------------------

def _fill(im: Image.Image, x0: int, y0: int, x1: int, y1: int, col: Color) -> None:
    px = im.load()
    w, h = im.size
    for y in range(max(0, y0), min(h, y1)):
        for x in range(max(0, x0), min(w, x1)):
            px[x, y] = col


def _set(im: Image.Image, x: int, y: int, col: Color) -> None:
    w, h = im.size
    if 0 <= x < w and 0 <= y < h:
        im.putpixel((x, y), col)


def _hline(im: Image.Image, x0: int, x1: int, y: int, col: Color) -> None:
    _fill(im, x0, y, x1, y + 1, col)


def _vline(im: Image.Image, x: int, y0: int, y1: int, col: Color) -> None:
    _fill(im, x, y0, x + 1, y1, col)


def _frame(im: Image.Image, x0: int, y0: int, x1: int, y1: int, col: Color) -> None:
    """Draw 1px rectangle outline inside [x0, x1) x [y0, y1)."""
    _fill(im, x0, y0, x1, y0 + 1, col)
    _fill(im, x0, y1 - 1, x1, y1, col)
    _fill(im, x0, y0, x0 + 1, y1, col)
    _fill(im, x1 - 1, y0, x1, y1, col)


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


def _deck_role(key: str) -> str:
    if key in ("nw", "ne", "sw", "se"):
        return "deck_corner"
    if key in ("n", "w", "e", "s"):
        return "deck_edge"
    return "deck_fill"


def _wall_role(key: str) -> str:
    if key.endswith("_l") or key == "l":
        return "wall_left"
    if key.endswith("_r") or key == "r":
        return "wall_right"
    return "wall_mid"


# ===========================================================================
# DISTRICT 1: MEGACORP (`megacorp`, prefix `cp_mc_`)
# Anodized gunmetal (`kuro`/`steel`), reflective cyan curtain glass (`glass`/`teal`),
# chrome trim, neon-rimmed roof deck, corporate glass portals, holo-spire, helipad.
# ===========================================================================

def build_megacorp_parts() -> dict[str, tuple[Image.Image, str, str]]:
    out: dict[str, tuple[Image.Image, str, str]] = {}

    # 1. Flat Neon-Rimmed Roof Deck 9-Slice (10 parts)
    deck = make_parapet_deck_9slice(
        "kuro", "steel", deck_style="metal", parapet_thick=3, trim_ramp="coolwhite",
    )
    # Polish standing-seam gunmetal armor panels + recessed cyan neon perimeter strip
    for k, im in deck.items():
        # Crisp modular cross-seam & rivet glints
        if k in ("cA", "cB"):
            _hline(im, 0, 16, 8, rc("kuro", 2))
            for rx in (2, 6, 10, 14):
                _set(im, rx, 7, rc("steel", 5))
        if k == "cB":
            # Flush armored telemetry hatch with dual cyan status LEDs
            _fill(im, 4, 4, 12, 12, rc("kuro", 1))
            _fill(im, 5, 5, 11, 11, rc("steel", 3))
            _fill(im, 5, 5, 11, 6, rc("steel", 5))
            _set(im, 6, 8, rc("teal", 5))
            _set(im, 9, 8, rc("glass", 6))
        # Glowing cyan neon trace tucked along inner parapet rim
        if "n" in k:
            x0 = 3 if "w" in k else 0
            x1 = 13 if "e" in k else 16
            _fill(im, x0, 3, x1, 4, rc("teal", 4))
            for nx in range(x0 + 1, x1, 4):
                _set(im, nx, 3, rc("glass", 6))
        if "s" in k:
            x0 = 3 if "w" in k else 0
            x1 = 13 if "e" in k else 16
            _fill(im, x0, 13, x1, 14, rc("teal", 4))
            for nx in range(x0 + 2, x1, 4):
                _set(im, nx, 13, rc("teal", 5))
        if "w" in k:
            y0 = 3 if "n" in k else 0
            y1 = 13 if "s" in k else 16
            _fill(im, 3, y0, 4, y1, rc("teal", 3))
        if "e" in k:
            y0 = 3 if "n" in k else 0
            y1 = 13 if "s" in k else 16
            _fill(im, 12, y0, 13, y1, rc("teal", 3))
        out[f"cp_mc_deck_{k}"] = (
            im,
            _deck_role(k),
            f"Megacorp anodized gunmetal flat roof deck ({k}) with chrome parapet & cyan neon rim",
        )

    # 2. Two Distinct Wall Material Sets (14 parts)
    # 2a. Anodized gunmetal armor cladding (`kuro` + `steel` chrome trim)
    gun = make_wall_set("kuro", "steel", texture="concrete_panel", plinth_ramp="steel")
    for k, im in gun.items():
        is_gf = k.startswith("gf_")
        x0 = 2 if k.endswith("l") else 0
        x1 = 14 if k.endswith("r") else 16
        y_lim = 11 if is_gf else 15
        # Sleek brushed chrome upper spandrel & recessed dark armor bevels
        _fill(im, x0, 0, x1, 1, rc("steel", 5))
        _fill(im, x0, 1, x1, 2, rc("kuro", 1))
        _fill(im, x0, 7, x1, 8, rc("kuro", 2))
        if k == "mB":
            # Subtle vertical cyan fiber-optic conduit seam
            _fill(im, 8, 2, 9, y_lim, rc("teal", 2))
            _set(im, 8, 4, rc("teal", 5))
            _set(im, 8, 10, rc("teal", 4))
        if is_gf:
            _fill(im, x0, 11, x1, 12, rc("coolwhite", 4))
            _fill(im, x0, 12, x1, 14, rc("kuro", 2))
            _fill(im, x0, 14, x1, 15, rc("teal", 2))
            _fill(im, x0, 15, x1, 16, rc("kuro", 0))
        out[f"cp_mc_wall_gunmetal_{k}"] = (
            im,
            _wall_role(k),
            f"Megacorp anodized gunmetal armor panel wall ({k}) with chrome spandrel",
        )

    # 2b. Reflective cyan corporate curtain glass (`glass`/`teal` + `steel`/`kuro` mullions)
    curt = make_wall_set("glass", "steel", texture="curtain_glass", plinth_ramp="kuro")
    for k, im in curt.items():
        is_gf = k.startswith("gf_")
        x0 = 2 if k.endswith("l") else 0
        x1 = 14 if k.endswith("r") else 16
        y_lim = 11 if is_gf else 14
        # Crisp anodized gunmetal mullions + cyan glass specular bands
        _fill(im, x0, 0, x1, 1, rc("steel", 5))
        _fill(im, x0, 1, x1, 2, rc("kuro", 1))
        for gx in (0, 8):
            if x0 <= gx < x1:
                _fill(im, gx, 1, gx + 1, y_lim, rc("kuro", 2))
                if gx + 1 < x1:
                    _fill(im, gx + 1, 2, gx + 2, y_lim, rc("steel", 4))
        # Cyan reflective sheen
        for d in range(4):
            sx = 3 + d
            sy = 7 - d
            if x0 <= sx < x1 and 2 <= sy < y_lim:
                _set(im, sx, sy, rc("teal", 5))
            if k == "mB" and x0 <= sx + 7 < x1 and 2 <= sy + 2 < y_lim:
                _set(im, sx + 7, sy + 2, rc("glass", 6))
        if is_gf:
            _fill(im, x0, 10, x1, 11, rc("steel", 6))
            _fill(im, x0, 11, x1, 14, rc("kuro", 2))
            _fill(im, x0, 14, x1, 15, rc("steel", 3))
            _fill(im, x0, 15, x1, 16, rc("kuro", 0))
        else:
            _fill(im, x0, 14, x1, 15, rc("steel", 4))
            _fill(im, x0, 15, x1, 16, rc("kuro", 1))
        if k.endswith("l"):
            _fill(im, 0, 0, 1, 16, rc("kuro", 0))
            _fill(im, 1, 0, 2, 16, rc("steel", 5))
        elif k.endswith("r"):
            _fill(im, 14, 0, 15, 16, rc("kuro", 2))
            _fill(im, 15, 0, 16, 16, rc("kuro", 0))
        out[f"cp_mc_wall_curtain_{k}"] = (
            im,
            _wall_role(k),
            f"Megacorp reflective cyan curtain-glass wall ({k}) with chrome mullions",
        )

    # 3. Windows (5 transparent overlays, role `window`)
    # 3a. Corporate horizontal ribbon window 1x1
    w_rib = Image.new("RGBA", (16, 16), TRANSPARENT)
    _fill(w_rib, 1, 3, 15, 13, rc("kuro", 0))
    _fill(w_rib, 1, 3, 15, 4, rc("steel", 6))
    _fill(w_rib, 2, 4, 14, 11, rc("glass", 3))
    _fill(w_rib, 2, 4, 14, 6, rc("glass", 1))
    _fill(w_rib, 7, 4, 9, 11, rc("steel", 3))
    for d in range(3):
        _set(w_rib, 3 + d, 9 - d, rc("glass", 6))
        _set(w_rib, 10 + d, 9 - d, rc("teal", 5))
    _fill(w_rib, 1, 11, 15, 12, rc("coolwhite", 4))
    _fill(w_rib, 1, 12, 15, 13, rc("kuro", 1))
    out["cp_mc_win_ribbon_1x1"] = (w_rib, "window", "Megacorp chrome-framed cyan ribbon window 1x1")

    # 3b. Glowing cyan corporate server/office window 1x1
    w_lit = Image.new("RGBA", (16, 16), TRANSPARENT)
    _fill(w_lit, 2, 2, 14, 14, rc("kuro", 0))
    _fill(w_lit, 2, 2, 14, 3, rc("steel", 5))
    _fill(w_lit, 3, 3, 13, 12, rc("teal", 3))
    _fill(w_lit, 4, 4, 12, 11, rc("teal", 4))
    # Bright vertical data-rack glow columns + center chrome mullion
    _fill(w_lit, 4, 5, 6, 10, rc("teal", 5))
    _fill(w_lit, 10, 5, 12, 10, rc("glass", 6))
    _fill(w_lit, 7, 3, 9, 12, rc("kuro", 2))
    _set(w_lit, 5, 6, rc("white", 6))
    _set(w_lit, 10, 6, rc("white", 6))
    _fill(w_lit, 2, 12, 14, 13, rc("steel", 6))
    _fill(w_lit, 2, 13, 14, 14, rc("kuro", 1))
    out["cp_mc_win_cyan_lit_1x1"] = (w_lit, "window", "Megacorp glowing cyan telemetry office window 1x1")

    # 3c. Executive armored vertical-fin slit window 1x1
    w_fin = Image.new("RGBA", (16, 16), TRANSPARENT)
    _fill(w_fin, 2, 1, 14, 15, rc("kuro", 1))
    _frame(w_fin, 2, 1, 14, 15, rc("kuro", 0))
    _fill(w_fin, 3, 2, 13, 3, rc("steel", 6))
    for fx in (4, 8, 11):
        _fill(w_fin, fx, 3, fx + 1, 13, rc("steel", 5))
        _fill(w_fin, fx + 1, 3, min(13, fx + 3), 13, rc("teal", 4) if fx != 8 else rc("glass", 5))
    _fill(w_fin, 2, 13, 14, 14, rc("steel", 4))
    out["cp_mc_win_exec_fin_1x1"] = (w_fin, "window", "Megacorp armored chrome brise-soleil fin window 1x1")

    # 3d. Glowing cyan lobby window 2x1
    w_lob = Image.new("RGBA", (32, 16), TRANSPARENT)
    _fill(w_lob, 1, 1, 31, 15, rc("kuro", 0))
    _fill(w_lob, 1, 1, 31, 3, rc("steel", 5))
    _fill(w_lob, 2, 2, 30, 3, rc("coolwhite", 5))
    _fill(w_lob, 2, 3, 30, 13, rc("glass", 3))
    _fill(w_lob, 3, 4, 29, 12, rc("teal", 4))
    _fill(w_lob, 4, 6, 14, 11, rc("teal", 5))
    _fill(w_lob, 18, 6, 28, 11, rc("teal", 5))
    # Interior lobby holo-console silhouette & specular streaks
    _fill(w_lob, 6, 9, 12, 12, rc("kuro", 3))
    _fill(w_lob, 7, 8, 11, 9, rc("white", 6))
    _fill(w_lob, 20, 9, 26, 12, rc("kuro", 3))
    _fill(w_lob, 21, 8, 25, 9, rc("glass", 6))
    _fill(w_lob, 15, 3, 17, 13, rc("kuro", 2))
    _fill(w_lob, 15, 3, 16, 13, rc("steel", 5))
    for d in range(5):
        _set(w_lob, 4 + d, 9 - d, rc("white", 6))
        _set(w_lob, 19 + d, 9 - d, rc("white", 6))
    _fill(w_lob, 1, 13, 31, 14, rc("steel", 6))
    _fill(w_lob, 1, 14, 31, 15, rc("kuro", 1))
    out["cp_mc_win_lobby_2x1"] = (w_lob, "window", "Megacorp glowing cyan panoramic lobby window 2x1")

    # 3e. Corporate holographic HUD atrium bay window 2x1
    w_holo = Image.new("RGBA", (32, 16), TRANSPARENT)
    _fill(w_holo, 1, 2, 31, 14, rc("kuro", 0))
    _fill(w_holo, 2, 2, 30, 3, rc("steel", 6))
    _fill(w_holo, 2, 3, 30, 12, rc("glass", 2))
    for gx in (10, 16, 21):
        _fill(w_holo, gx, 3, gx + 1, 12, rc("steel", 3))
    # Glowing cyan HUD telemetry graph lines inside dark tinted glass
    _hline(w_holo, 4, 28, 7, rc("teal", 4))
    for hx, hy in ((5, 6), (6, 5), (7, 6), (12, 8), (13, 6), (14, 5), (18, 6), (19, 5), (24, 6), (25, 4), (26, 5)):
        _set(w_holo, hx, hy, rc("teal", 5))
    _set(w_holo, 25, 4, rc("white", 6))
    _fill(w_holo, 1, 12, 31, 13, rc("steel", 5))
    _fill(w_holo, 1, 13, 31, 14, rc("kuro", 1))
    out["cp_mc_win_holo_bay_2x1"] = (w_holo, "window", "Megacorp tinted atrium window with cyan HUD graph 2x1")

    # 4. Doors / Portals (4 grounded overlays, role `door`)
    # 4a. Grand 2-tile-tall corporate sliding glass portal 2x2 (32x32)
    d_p22 = Image.new("RGBA", (32, 32), TRANSPARENT)
    _fill(d_p22, 1, 0, 31, 32, rc("kuro", 0))
    _fill(d_p22, 2, 1, 30, 4, rc("steel", 5))
    _fill(d_p22, 2, 2, 30, 3, rc("coolwhite", 5))
    # Glowing cyan security scanner header bar (y=4..7)
    _fill(d_p22, 3, 4, 29, 8, rc("kuro", 2))
    _fill(d_p22, 4, 5, 28, 7, rc("teal", 4))
    _fill(d_p22, 11, 5, 21, 7, rc("glass", 6))
    # Chrome pilasters left & right
    _fill(d_p22, 2, 4, 4, 30, rc("steel", 4))
    _fill(d_p22, 2, 4, 3, 30, rc("steel", 6))
    _fill(d_p22, 28, 4, 30, 30, rc("steel", 3))
    # Tall automatic cyan-tinted glass leaves (y=9..29)
    _fill(d_p22, 4, 9, 28, 30, rc("glass", 2))
    _fill(d_p22, 5, 10, 15, 27, rc("glass", 3))
    _fill(d_p22, 17, 10, 27, 27, rc("glass", 3))
    _fill(d_p22, 6, 13, 14, 24, rc("teal", 3))
    _fill(d_p22, 18, 13, 26, 24, rc("teal", 3))
    # Center sliding seam + twin brushed chrome vertical handles + cyan safety band
    _fill(d_p22, 15, 9, 17, 30, rc("kuro", 1))
    _fill(d_p22, 13, 17, 14, 24, rc("coolwhite", 5))
    _fill(d_p22, 18, 17, 19, 24, rc("coolwhite", 5))
    _fill(d_p22, 5, 20, 13, 21, rc("teal", 5))
    _fill(d_p22, 19, 20, 27, 21, rc("teal", 5))
    for d in range(6):
        _set(d_p22, 6 + d, 18 - d, rc("glass", 6))
        _set(d_p22, 19 + d, 18 - d, rc("glass", 6))
    # Kickplate & flush steel threshold at y=30..31
    _fill(d_p22, 4, 27, 28, 30, rc("steel", 2))
    _fill(d_p22, 1, 30, 31, 31, rc("steel", 6))
    _fill(d_p22, 1, 31, 31, 32, rc("kuro", 0))
    out["cp_mc_door_portal_2x2"] = (d_p22, "door", "Megacorp 2-tile tall chrome & cyan sliding glass portal 2x2")

    # 4b. 1-tile-tall corporate sliding glass portal 2x1 (32x16)
    d_p21 = Image.new("RGBA", (32, 16), TRANSPARENT)
    _fill(d_p21, 1, 0, 31, 16, rc("kuro", 0))
    _fill(d_p21, 2, 1, 30, 3, rc("steel", 6))
    _fill(d_p21, 3, 3, 29, 4, rc("teal", 5))
    _fill(d_p21, 2, 4, 4, 14, rc("steel", 4))
    _fill(d_p21, 28, 4, 30, 14, rc("steel", 3))
    _fill(d_p21, 4, 4, 28, 14, rc("glass", 3))
    _fill(d_p21, 5, 6, 15, 13, rc("teal", 3))
    _fill(d_p21, 17, 6, 27, 13, rc("teal", 3))
    _fill(d_p21, 15, 4, 17, 14, rc("kuro", 1))
    _fill(d_p21, 5, 9, 15, 10, rc("teal", 5))
    _fill(d_p21, 17, 9, 27, 10, rc("teal", 5))
    for d in range(3):
        _set(d_p21, 7 + d, 8 - d, rc("white", 6))
        _set(d_p21, 20 + d, 8 - d, rc("white", 6))
    _fill(d_p21, 1, 14, 31, 15, rc("steel", 5))
    _fill(d_p21, 1, 15, 31, 16, rc("kuro", 0))
    out["cp_mc_door_sliding_2x1"] = (d_p21, "door", "Megacorp automatic cyan-tinted glass lobby portal 2x1")

    # 4c. Biometric armored security door 1x1 (16x16)
    d_sec = Image.new("RGBA", (16, 16), TRANSPARENT)
    _fill(d_sec, 2, 1, 14, 16, rc("kuro", 0))
    _fill(d_sec, 2, 1, 14, 3, rc("steel", 5))
    _fill(d_sec, 3, 3, 13, 14, rc("steel", 3))
    _fill(d_sec, 4, 4, 11, 14, rc("kuro", 3))
    _fill(d_sec, 5, 5, 10, 7, rc("teal", 4))
    _set(d_sec, 6, 5, rc("glass", 6))
    _fill(d_sec, 5, 9, 10, 13, rc("kuro", 2))
    # Glowing cyan biometric pad on right jamb
    _set(d_sec, 12, 8, rc("teal", 5))
    _set(d_sec, 12, 9, rc("glass", 6))
    _fill(d_sec, 1, 14, 15, 15, rc("steel", 5))
    _fill(d_sec, 1, 15, 15, 16, rc("kuro", 0))
    out["cp_mc_door_sec_1x1"] = (d_sec, "door", "Megacorp gunmetal biometric security access door 1x1")

    # 4d. Armored mag-lock logistics shutter 2x1 (32x16)
    d_sh = Image.new("RGBA", (32, 16), TRANSPARENT)
    _fill(d_sh, 1, 1, 31, 16, rc("kuro", 0))
    _fill(d_sh, 2, 1, 30, 3, rc("steel", 5))
    _fill(d_sh, 3, 3, 29, 14, rc("kuro", 3))
    for sy in range(4, 13, 2):
        _fill(d_sh, 3, sy, 29, sy + 1, rc("steel", 4))
    _fill(d_sh, 3, 8, 29, 9, rc("teal", 4))
    _fill(d_sh, 13, 8, 19, 9, rc("glass", 6))
    _fill(d_sh, 1, 14, 31, 15, rc("steel", 5))
    _fill(d_sh, 1, 15, 31, 16, rc("kuro", 0))
    out["cp_mc_door_shutter_2x1"] = (d_sh, "door", "Megacorp armored gunmetal mag-lock cargo shutter 2x1")

    # 5. Awnings / Canopies (2 transparent overlays, role `awning`)
    def _mc_canopy(wt: int) -> Image.Image:
        w = wt * 16
        im = Image.new("RGBA", (w, 16), TRANSPARENT)
        # Upper steel tension brackets attached to wall
        for bx in (4, w - 6):
            _fill(im, bx, 2, bx + 2, 6, rc("kuro", 0))
            _set(im, bx + 1, 3, rc("steel", 5))
        # Sleek 3/4 cantilevered chrome-framed glass visor (y=5..12)
        _fill(im, 1, 5, w - 1, 12, rc("kuro", 0))
        _fill(im, 2, 5, w - 2, 6, rc("coolwhite", 5))
        _fill(im, 2, 6, w - 2, 10, rc("glass", 3))
        for rx in range(6, w - 5, 6):
            _fill(im, rx, 6, rx + 1, 10, rc("steel", 5))
            _set(im, rx + 2, 7, rc("glass", 6))
        # Glowing cyan front fascia LED bar + dark under-shadow
        _fill(im, 2, 10, w - 2, 11, rc("teal", 5))
        _fill(im, 6, 10, w - 6, 11, rc("glass", 6))
        _fill(im, 2, 12, w - 2, 13, rc("kuro", 1))
        return im

    out["cp_mc_awning_chrome_2x1"] = (_mc_canopy(2), "awning", "Megacorp cantilevered chrome & cyan-LED glass canopy 2x1")
    out["cp_mc_awning_chrome_3x1"] = (_mc_canopy(3), "awning", "Megacorp wide executive chrome & cyan-LED glass canopy 3x1")

    # 6. Corporate Neon / Holo Signs (3 transparent overlays, role `sign`)
    # 6a. Corporate horizontal fascia sign 2x1
    s_f2 = Image.new("RGBA", (32, 16), TRANSPARENT)
    _fill(s_f2, 1, 3, 31, 13, rc("kuro", 0))
    _frame(s_f2, 2, 4, 30, 12, rc("steel", 5))
    _fill(s_f2, 3, 5, 29, 11, rc("kuro", 2))
    # Abstract cyan geometric chevron emblem on left + crisp white/cyan pixel bars
    _fill(s_f2, 5, 6, 9, 10, rc("teal", 4))
    _set(s_f2, 6, 7, rc("white", 6))
    _set(s_f2, 7, 8, rc("white", 6))
    for gx in (12, 16, 20, 24):
        _fill(s_f2, gx, 6, gx + 2, 9, rc("coolwhite", 5))
        _fill(s_f2, gx, 9, gx + 3, 10, rc("teal", 5))
    out["cp_mc_sign_fascia_2x1"] = (s_f2, "sign", "Megacorp brushed-chrome & cyan holographic fascia sign 2x1")

    # 6b. Wide flagship corporate fascia sign 3x1
    s_f3 = Image.new("RGBA", (48, 16), TRANSPARENT)
    _fill(s_f3, 1, 3, 47, 13, rc("kuro", 0))
    _frame(s_f3, 2, 4, 46, 12, rc("coolwhite", 4))
    _fill(s_f3, 3, 5, 45, 11, rc("navy", 1))
    _fill(s_f3, 3, 5, 45, 6, rc("teal", 4))
    # Central glowing diamond core + symmetrical corporate glyph blocks
    _fill(s_f3, 22, 6, 26, 10, rc("teal", 5))
    _fill(s_f3, 23, 7, 25, 9, rc("white", 6))
    for gx in (6, 10, 14, 18, 28, 32, 36, 40):
        _fill(s_f3, gx, 7, gx + 2, 10, rc("coolwhite", 5))
    out["cp_mc_sign_fascia_3x1"] = (s_f3, "sign", "Megacorp flagship headquarters chrome & cyan fascia sign 3x1")

    # 6c. Vertical corporate blade sign 1x2
    s_bl = Image.new("RGBA", (16, 32), TRANSPARENT)
    for by in (6, 23):
        _fill(s_bl, 0, by, 4, by + 3, rc("kuro", 0))
        _fill(s_bl, 1, by + 1, 4, by + 2, rc("steel", 5))
    _fill(s_bl, 3, 1, 14, 30, rc("kuro", 0))
    _frame(s_bl, 4, 2, 13, 29, rc("steel", 5))
    _fill(s_bl, 5, 3, 12, 28, rc("kuro", 2))
    _fill(s_bl, 11, 3, 12, 28, rc("teal", 5))
    # Abstract vertical corporate emblem + crisp cyan/white glyph ticks
    _fill(s_bl, 6, 4, 10, 8, rc("teal", 4))
    _fill(s_bl, 7, 5, 9, 7, rc("white", 6))
    for gy in range(10, 26, 4):
        _fill(s_bl, 6, gy, 10, gy + 2, rc("coolwhite", 5))
        _set(s_bl, 6, gy + 2, rc("teal", 4))
    out["cp_mc_sign_blade_1x2"] = (s_bl, "sign", "Megacorp vertical gunmetal & cyan neon blade sign 1x2")

    # 7. Grounded Rooftop Mechanical & Holo Props (4 transparent overlays, role `prop`)
    # 7a. Rooftop holo-antenna spire 1x2 (16x32)
    p_sp = Image.new("RGBA", (16, 32), TRANSPARENT)
    # Grounded telemetry cabinet base (y=21..31)
    _fill(p_sp, 3, 21, 13, 31, rc("kuro", 0))
    _fill(p_sp, 4, 22, 12, 25, rc("steel", 5))
    _fill(p_sp, 4, 25, 12, 30, rc("kuro", 3))
    _fill(p_sp, 5, 26, 11, 28, rc("teal", 4))
    _fill(p_sp, 2, 30, 14, 32, rc("kuro", 0))
    _fill(p_sp, 3, 30, 13, 31, rc("steel", 4))
    # Chrome spire mast (y=2..22) + directly connected glowing cyan holo-rings
    _fill(p_sp, 7, 1, 9, 22, rc("kuro", 0))
    _fill(p_sp, 7, 2, 8, 22, rc("coolwhite", 5))
    for ry, rw in ((6, 4), (11, 5), (16, 6)):
        _fill(p_sp, 8 - rw, ry, 8 + rw, ry + 2, rc("teal", 4))
        _fill(p_sp, 9 - rw, ry, 7 + rw, ry + 1, rc("glass", 6))
    _fill(p_sp, 7, 1, 9, 3, rc("white", 6))
    out["cp_mc_prop_holo_spire_1x2"] = (p_sp, "prop", "Megacorp grounded rooftop holo-antenna telemetry spire 1x2")

    # 7b. Helipad beacon deck 2x2 (32x32)
    p_hp = Image.new("RGBA", (32, 32), TRANSPARENT)
    # Octagonal raised armored pad grounded with dark steel curb & shadow
    _fill(p_hp, 4, 2, 28, 30, rc("kuro", 0))
    _fill(p_hp, 2, 4, 30, 28, rc("kuro", 0))
    _fill(p_hp, 5, 3, 27, 28, rc("steel", 4))
    _fill(p_hp, 3, 5, 29, 26, rc("steel", 4))
    _fill(p_hp, 5, 4, 27, 26, rc("asphalt", 2))
    _fill(p_hp, 4, 6, 28, 25, rc("asphalt", 2))
    # Front 3/4 raised deck bevel at bottom (y=27..30)
    _fill(p_hp, 5, 27, 27, 29, rc("kuro", 3))
    # Glowing cyan perimeter landing ring & corner beacons
    _frame(p_hp, 7, 6, 25, 23, rc("teal", 4))
    for bx, by in ((5, 5), (26, 5), (5, 25), (26, 25)):
        _fill(p_hp, bx, by, bx + 2, by + 2, rc("glass", 6))
    # Crisp central 'H' landing emblem
    _fill(p_hp, 11, 9, 14, 20, rc("coolwhite", 5))
    _fill(p_hp, 18, 9, 21, 20, rc("coolwhite", 5))
    _fill(p_hp, 14, 13, 18, 16, rc("coolwhite", 5))
    out["cp_mc_prop_helipad_2x2"] = (p_hp, "prop", "Megacorp raised octagonal rooftop helipad beacon deck 2x2")

    # 7c. Corporate armored HVAC pod 1x1 (16x16)
    p_hv = Image.new("RGBA", (16, 16), TRANSPARENT)
    _fill(p_hv, 2, 3, 14, 15, rc("kuro", 0))
    _fill(p_hv, 3, 4, 13, 8, rc("coolwhite", 4))
    _fill(p_hv, 5, 5, 11, 7, rc("kuro", 2))
    _set(p_hv, 7, 6, rc("steel", 5))
    _fill(p_hv, 3, 8, 13, 14, rc("steel", 3))
    _fill(p_hv, 4, 9, 9, 13, rc("kuro", 2))
    _set(p_hv, 11, 9, rc("teal", 5))
    _set(p_hv, 11, 11, rc("teal", 4))
    _fill(p_hv, 1, 14, 15, 16, rc("kuro", 0))
    _fill(p_hv, 2, 14, 14, 15, rc("steel", 4))
    out["cp_mc_prop_hvac_pod_1x1"] = (p_hv, "prop", "Megacorp armored rooftop HVAC condenser pod 1x1")

    # 7d. Twin-fan cryo-cooler bank 2x1 (32x16)
    p_cr = Image.new("RGBA", (32, 16), TRANSPARENT)
    _fill(p_cr, 2, 3, 30, 15, rc("kuro", 0))
    _fill(p_cr, 3, 4, 29, 8, rc("steel", 5))
    for fx in (5, 16):
        _fill(p_cr, fx, 5, fx + 7, 7, rc("kuro", 2))
        _fill(p_cr, fx + 2, 5, fx + 5, 7, rc("steel", 4))
    _fill(p_cr, 3, 8, 29, 14, rc("kuro", 3))
    _fill(p_cr, 4, 9, 24, 11, rc("teal", 4))
    _fill(p_cr, 5, 9, 23, 10, rc("glass", 6))
    _fill(p_cr, 25, 6, 28, 13, rc("steel", 4))
    _fill(p_cr, 1, 14, 31, 16, rc("kuro", 0))
    _fill(p_cr, 2, 14, 30, 15, rc("steel", 3))
    out["cp_mc_prop_cryo_hvac_2x1"] = (p_cr, "prop", "Megacorp twin-turbine cryo-HVAC rooftop chiller bank 2x1")

    return out


# ===========================================================================
# DISTRICT 2: KOWLOON (`kowloon`, prefix `cp_kw_`)
# Weathered slate ferroconcrete (`ibushi`/`kawara`), grimy dark brick (`brick`/`rooftile`),
# warm amber windows (`orange`), exposed conduits, caged balconies, rusted shutters,
# vertical blade signs, elevated rooftop water tank & tangled AC chillers.
# ===========================================================================

def build_kowloon_parts() -> dict[str, tuple[Image.Image, str, str]]:
    out: dict[str, tuple[Image.Image, str, str]] = {}

    # 1. Flat Weathered Ferroconcrete Parapet Deck 9-Slice (10 parts)
    deck = make_parapet_deck_9slice(
        "ibushi", "kawara", deck_style="concrete", parapet_thick=3, trim_ramp="ibushi",
    )
    for k, im in deck.items():
        # Subtle rain-stain weathering & expansion tar line without yellow mud
        if k in ("cA", "cB"):
            for x in range(0, 16, 2):
                _set(im, x, 7, rc("ibushi", 2))
        if k == "cB":
            # Dark tar repair patch + iron roof drain grate
            _fill(im, 3, 3, 12, 11, rc("ibushi", 2))
            _fill(im, 4, 4, 11, 10, rc("asphalt", 2))
            _fill(im, 6, 6, 9, 9, rc("kuro", 1))
            _set(im, 7, 7, rc("steel", 4))
        if "n" in k:
            for cx in (5, 11):
                if 2 <= cx <= 13:
                    _set(im, cx, 1, rc("ibushi", 4))
                    _set(im, cx + 1, 2, rc("kawara", 2))
        if "s" in k:
            for cx in (4, 10):
                if 2 <= cx <= 13:
                    _set(im, cx, 13, rc("ibushi", 4))
        out[f"cp_kw_deck_{k}"] = (
            im,
            _deck_role(k),
            f"Kowloon weathered ferroconcrete flat roof parapet deck ({k})",
        )

    # 2. Two Distinct Wall Material Sets (14 parts)
    # 2a. Weathered slate ferroconcrete (`ibushi`/`kawara`) + exposed conduit pipe on mB
    ferro = make_wall_set("ibushi", "kawara", texture="concrete_panel", plinth_ramp="pavement")
    for k, im in ferro.items():
        is_gf = k.startswith("gf_")
        x0 = 2 if k.endswith("l") else 0
        x1 = 14 if k.endswith("r") else 16
        y_lim = 11 if is_gf else 15
        # Formwork tie-rod pits & vertical damp streaks
        for ty in (4, 10):
            if ty < y_lim:
                for tx in (3, 11):
                    if x0 <= tx < x1:
                        _set(im, tx, ty, rc("kawara", 1))
        for sx in (5, 13):
            if x0 <= sx < x1:
                _fill(im, sx, 2, sx + 1, min(7, y_lim), rc("ibushi", 3))
        if k == "mB":
            # Exposed vertical galvanized conduit pipe + rusted iron clamps
            _fill(im, 11, 0, 13, 16, rc("steel", 2))
            _fill(im, 11, 0, 12, 16, rc("steel", 5))
            for cy in (3, 9, 13):
                _fill(im, 10, cy, 14, cy + 1, rc("brick", 2))
        if is_gf:
            _fill(im, x0, 11, x1, 12, rc("ibushi", 5))
            _fill(im, x0, 12, x1, 15, rc("kawara", 1))
            _fill(im, x0, 15, x1, 16, rc("kuro", 0))
        out[f"cp_kw_wall_ferro_{k}"] = (
            im,
            _wall_role(k),
            f"Kowloon weathered slate ferroconcrete wall ({k}) with formwork & conduit detail",
        )

    # 2b. Grimy dark industrial brick (`brick`/`rooftile` + dark slate `ibushi` lintel bands)
    brk = make_wall_set("brick", "ibushi", texture="brick", plinth_ramp="ibushi")
    for k, im in brk.items():
        is_gf = k.startswith("gf_")
        x0 = 2 if k.endswith("l") else 0
        x1 = 14 if k.endswith("r") else 16
        y_lim = 11 if is_gf else 15
        # Darken overly bright brick highlights into authentic grimy Kowloon soot-stained brick
        px = im.load()
        for y in range(2, y_lim):
            for x in range(x0, x1):
                if px[x, y] in (rc("brick", 4), rc("brick", 5), rc("brick", 6)):
                    px[x, y] = rc("brick", 3) if (x + y) % 3 else rc("rooftile", 2)
                elif px[x, y] == rc("brick", 3) and (x * 5 + y * 3) % 7 == 0:
                    px[x, y] = rc("brick", 1)
        # Concrete floor tie-beam at top
        _fill(im, x0, 0, x1, 1, rc("ibushi", 4))
        _fill(im, x0, 1, x1, 2, rc("ibushi", 2))
        if is_gf:
            _fill(im, x0, 11, x1, 12, rc("ibushi", 4))
            _fill(im, x0, 12, x1, 15, rc("ibushi", 1))
            _fill(im, x0, 15, x1, 16, rc("kuro", 0))
        out[f"cp_kw_wall_brick_{k}"] = (
            im,
            _wall_role(k),
            f"Kowloon grimy soot-stained dark brick wall ({k}) with ferroconcrete tie-beams",
        )

    # 3. Windows (5 transparent overlays, role `window`)
    # 3a. Warm amber lit tenement window 1x1
    w_amb = Image.new("RGBA", (16, 16), TRANSPARENT)
    _fill(w_amb, 2, 2, 14, 14, rc("kuro", 0))
    _fill(w_amb, 2, 2, 14, 3, rc("ibushi", 5))
    _fill(w_amb, 3, 3, 13, 12, rc("orange", 3))
    _fill(w_amb, 4, 4, 12, 10, rc("orange", 4))
    _fill(w_amb, 4, 4, 7, 8, rc("orange", 5))
    _fill(w_amb, 7, 3, 9, 12, rc("ibushi", 1))
    _fill(w_amb, 3, 7, 13, 8, rc("ibushi", 1))
    _fill(w_amb, 2, 12, 14, 13, rc("ibushi", 4))
    _fill(w_amb, 2, 13, 14, 14, rc("kawara", 0))
    out["cp_kw_win_amber_1x1"] = (w_amb, "window", "Kowloon warm amber lit apartment casement window 1x1")

    # 3b. Caged balcony apartment window 1x1
    w_cg = Image.new("RGBA", (16, 16), TRANSPARENT)
    # Recessed amber lit apartment window
    _fill(w_cg, 2, 1, 14, 13, rc("kuro", 0))
    _fill(w_cg, 3, 2, 13, 12, rc("orange", 3))
    _fill(w_cg, 4, 3, 12, 10, rc("orange", 4))
    _set(w_cg, 5, 4, rc("orange", 5))
    # Projecting 3/4 rusted iron security cage (x=1..15, y=3..15)
    _fill(w_cg, 1, 3, 15, 4, rc("steel", 4))
    _fill(w_cg, 1, 3, 2, 14, rc("kuro", 0))
    _fill(w_cg, 14, 3, 15, 14, rc("kuro", 0))
    for bx in range(3, 14, 2):
        _fill(w_cg, bx, 4, bx + 1, 13, rc("steel", 2) if bx % 4 == 3 else rc("brick", 2))
    _fill(w_cg, 1, 8, 15, 9, rc("steel", 3))
    _fill(w_cg, 1, 13, 15, 14, rc("brick", 3))
    _fill(w_cg, 1, 14, 15, 15, rc("kuro", 0))
    out["cp_kw_win_cage_1x1"] = (w_cg, "window", "Kowloon rusted iron-caged balcony over warm amber window 1x1")

    # 3c. Wide 2x1 caged balcony + external bolted AC unit
    w_cg2 = Image.new("RGBA", (32, 16), TRANSPARENT)
    _fill(w_cg2, 1, 1, 31, 14, rc("kuro", 0))
    _fill(w_cg2, 2, 2, 20, 12, rc("orange", 3))
    _fill(w_cg2, 3, 3, 18, 10, rc("orange", 4))
    _fill(w_cg2, 4, 4, 9, 8, rc("orange", 5))
    # Iron cage bars across left 20px
    _fill(w_cg2, 1, 2, 21, 3, rc("steel", 4))
    for bx in range(3, 20, 2):
        _fill(w_cg2, bx, 3, bx + 1, 13, rc("steel", 2))
    _fill(w_cg2, 1, 8, 21, 9, rc("brick", 2))
    # Bolted window-mount AC condenser unit on right (x=21..30, y=4..14)
    _fill(w_cg2, 21, 4, 30, 14, rc("kuro", 0))
    _fill(w_cg2, 22, 5, 29, 7, rc("coolwhite", 3))
    _fill(w_cg2, 22, 7, 29, 13, rc("ibushi", 5))
    _fill(w_cg2, 23, 8, 27, 12, rc("kuro", 2))
    _set(w_cg2, 24, 9, rc("steel", 4))
    _fill(w_cg2, 1, 13, 31, 15, rc("kuro", 0))
    _fill(w_cg2, 2, 13, 21, 14, rc("ibushi", 4))
    out["cp_kw_win_cage_ac_2x1"] = (w_cg2, "window", "Kowloon 2x1 caged apartment bay with bolted external AC unit")

    # 3d. Stairwell louver window with exposed conduit pipe 1x1
    w_cd = Image.new("RGBA", (16, 16), TRANSPARENT)
    # Continuous conduit pipe + window frame connected together
    _fill(w_cd, 2, 1, 5, 15, rc("kuro", 0))
    _fill(w_cd, 3, 1, 4, 15, rc("steel", 4))
    _fill(w_cd, 4, 3, 14, 13, rc("kuro", 0))
    _fill(w_cd, 5, 4, 13, 12, rc("ibushi", 2))
    for ly in (5, 7, 9, 11):
        _fill(w_cd, 6, ly, 12, ly + 1, rc("orange", 3) if ly in (7, 9) else rc("kuro", 1))
    _fill(w_cd, 2, 6, 5, 8, rc("brick", 3))
    _set(w_cd, 3, 7, rc("orange", 5))
    out["cp_kw_win_conduit_1x1"] = (w_cd, "window", "Kowloon stairwell louver window with clamped conduit pipe 1x1")

    # 3e. Street-level noodle/cyber-pawnshop vitrine 2x1
    w_sh = Image.new("RGBA", (32, 16), TRANSPARENT)
    _fill(w_sh, 1, 1, 31, 15, rc("kuro", 0))
    _fill(w_sh, 2, 2, 30, 3, rc("ibushi", 4))
    _fill(w_sh, 2, 3, 16, 13, rc("orange", 4))
    _fill(w_sh, 4, 4, 14, 8, rc("orange", 5))
    # Right bay has CRT green/teal pawnshop monitors
    _fill(w_sh, 17, 3, 30, 13, rc("kawara", 1))
    _fill(w_sh, 19, 5, 23, 9, rc("teal", 4))
    _fill(w_sh, 24, 6, 28, 10, rc("orange", 4))
    # Security grille bars & concrete sill
    for gx in range(5, 29, 4):
        _fill(w_sh, gx, 3, gx + 1, 13, rc("kuro", 1))
    _fill(w_sh, 15, 2, 17, 13, rc("ibushi", 3))
    _fill(w_sh, 1, 13, 31, 14, rc("ibushi", 5))
    _fill(w_sh, 1, 14, 31, 15, rc("kuro", 0))
    out["cp_kw_win_shop_2x1"] = (w_sh, "window", "Kowloon cyber-pawnshop & noodle bar barred display window 2x1")

    # 4. Doors / Shutters (4 grounded overlays, role `door`)
    # 4a. Rusted corrugated shutter bay 2x1 (32x16)
    d_rs1 = Image.new("RGBA", (32, 16), TRANSPARENT)
    _fill(d_rs1, 1, 0, 31, 16, rc("kuro", 0))
    _fill(d_rs1, 2, 1, 30, 4, rc("ibushi", 4))
    _fill(d_rs1, 3, 2, 29, 3, rc("steel", 4))
    _fill(d_rs1, 3, 4, 29, 14, rc("steel", 2))
    for sy in range(5, 13, 2):
        _fill(d_rs1, 3, sy, 29, sy + 1, rc("ibushi", 3))
    # Authentic rust oxidation streaks (`brick`/`rooftile`)
    _fill(d_rs1, 5, 4, 9, 8, rc("brick", 2))
    _fill(d_rs1, 21, 9, 27, 13, rc("rooftile", 2))
    _fill(d_rs1, 23, 11, 26, 13, rc("rooftile", 3))
    # Bottom pull handle & worn concrete threshold
    _fill(d_rs1, 13, 12, 19, 13, rc("kuro", 0))
    _fill(d_rs1, 1, 14, 31, 15, rc("ibushi", 4))
    _fill(d_rs1, 1, 15, 31, 16, rc("kuro", 0))
    out["cp_kw_door_shutter_2x1"] = (d_rs1, "door", "Kowloon rusted corrugated roll-up iron shutter bay 2x1")

    # 4b. Tall 2-tile RPG rusted Kowloon shutter bay 2x2 (32x32)
    d_rs2 = Image.new("RGBA", (32, 32), TRANSPARENT)
    _fill(d_rs2, 1, 0, 31, 32, rc("kuro", 0))
    # Heavy drum hood + conduit junction box at top (y=1..8)
    _fill(d_rs2, 2, 1, 30, 7, rc("ibushi", 3))
    _fill(d_rs2, 2, 1, 30, 3, rc("ibushi", 5))
    _fill(d_rs2, 4, 3, 9, 6, rc("brick", 2))
    _set(d_rs2, 6, 4, rc("orange", 5))
    # Warm amber transom peek slit under shutter hood (y=8..10)
    _fill(d_rs2, 4, 8, 28, 10, rc("orange", 4))
    for gx in range(6, 28, 4):
        _fill(d_rs2, gx, 8, gx + 1, 10, rc("kuro", 0))
    # Corrugated rusted steel slats (y=10..29)
    _fill(d_rs2, 2, 7, 4, 30, rc("ibushi", 2))
    _fill(d_rs2, 28, 7, 30, 30, rc("ibushi", 2))
    _fill(d_rs2, 4, 10, 28, 30, rc("steel", 2))
    for sy in range(11, 29, 2):
        _fill(d_rs2, 4, sy, 28, sy + 1, rc("steel", 3))
    _fill(d_rs2, 5, 11, 11, 16, rc("brick", 2))
    _fill(d_rs2, 6, 12, 9, 14, rc("rooftile", 3))
    _fill(d_rs2, 19, 21, 27, 28, rc("brick", 2))
    _fill(d_rs2, 21, 23, 26, 27, rc("rooftile", 3))
    # Worn amber/dark bottom warning lip + threshold
    for wx in range(4, 28, 4):
        _fill(d_rs2, wx, 28, wx + 2, 30, rc("orange", 3))
    _fill(d_rs2, 1, 30, 31, 31, rc("ibushi", 4))
    _fill(d_rs2, 1, 31, 31, 32, rc("kuro", 0))
    out["cp_kw_door_shutter_2x2"] = (d_rs2, "door", "Kowloon tall 2-tile rusted shutter bay with amber transom slit 2x2")

    # 4c. Tenement iron grille security door 1x1 (16x16)
    d_ten = Image.new("RGBA", (16, 16), TRANSPARENT)
    _fill(d_ten, 2, 1, 14, 16, rc("kuro", 0))
    _fill(d_ten, 2, 1, 14, 3, rc("ibushi", 4))
    _fill(d_ten, 3, 3, 13, 14, rc("orange", 3))
    _fill(d_ten, 4, 4, 12, 9, rc("orange", 4))
    # Iron gate bars over glowing stairwell
    for bx in (4, 6, 8, 10, 12):
        _fill(d_ten, bx, 3, bx + 1, 14, rc("steel", 2))
    _fill(d_ten, 3, 8, 13, 9, rc("brick", 2))
    _set(d_ten, 13, 7, rc("orange", 5))
    _fill(d_ten, 1, 14, 15, 15, rc("ibushi", 4))
    _fill(d_ten, 1, 15, 15, 16, rc("kuro", 0))
    out["cp_kw_door_tenement_1x1"] = (d_ten, "door", "Kowloon iron-barred tenement stairwell entrance 1x1")

    # 4d. Kowloon noodle/ripperdoc curtain & grille shop entrance 2x1 (32x16)
    d_shp = Image.new("RGBA", (32, 16), TRANSPARENT)
    _fill(d_shp, 1, 0, 31, 16, rc("kuro", 0))
    _fill(d_shp, 2, 1, 30, 3, rc("ibushi", 4))
    _fill(d_shp, 3, 3, 29, 14, rc("orange", 3))
    _fill(d_shp, 5, 8, 27, 13, rc("orange", 4))
    # Split weathered crimson/rust shop curtain flaps across top (y=3..9)
    for px0, px1 in ((3, 10), (11, 16), (17, 22), (23, 29)):
        _fill(d_shp, px0, 3, px1, 9, rc("red", 2))
        _fill(d_shp, px0, 3, px1, 4, rc("red", 3))
        _fill(d_shp, px0 + 1, 5, px1 - 1, 7, rc("orange", 5))
    _fill(d_shp, 15, 3, 17, 14, rc("kuro", 1))
    _fill(d_shp, 1, 14, 31, 15, rc("ibushi", 4))
    _fill(d_shp, 1, 15, 31, 16, rc("kuro", 0))
    out["cp_kw_door_shop_2x1"] = (d_shp, "door", "Kowloon late-night alley shop curtain & warm amber entrance 2x1")

    # 5. Awnings / Canopies (2 transparent overlays, role `awning`)
    # 5a. Patched corrugated sheet-metal awning 2x1
    a_tin = Image.new("RGBA", (32, 16), TRANSPARENT)
    _fill(a_tin, 1, 4, 31, 13, rc("kuro", 0))
    for x in range(2, 30):
        col = rc("ibushi", 5) if x % 3 == 0 else (rc("ibushi", 3) if x % 3 == 1 else rc("kawara", 2))
        _fill(a_tin, x, 5, x + 1, 11, col)
    # Rusted sheet metal repair patch + glowing bare bulb underneath
    _fill(a_tin, 18, 6, 25, 10, rc("brick", 3))
    _fill(a_tin, 19, 6, 24, 8, rc("rooftile", 3))
    _fill(a_tin, 2, 11, 30, 12, rc("kuro", 1))
    _fill(a_tin, 14, 11, 18, 12, rc("orange", 5))
    out["cp_kw_awning_tin_2x1"] = (a_tin, "awning", "Kowloon patched corrugated tin & rust alley awning 2x1")

    # 5b. Wide 3w corrugated iron & dark crimson market canopy 3x1
    a_tarp = Image.new("RGBA", (48, 16), TRANSPARENT)
    _fill(a_tarp, 1, 3, 47, 13, rc("kuro", 0))
    # Top conduit rail
    _fill(a_tarp, 2, 3, 46, 4, rc("steel", 4))
    for x in range(2, 46):
        stripe = (x // 4) % 2 == 0
        c_hi = rc("brick", 3) if stripe else rc("ibushi", 4)
        c_lo = rc("brick", 1) if stripe else rc("ibushi", 2)
        _fill(a_tarp, x, 4, x + 1, 8, c_hi)
        _fill(a_tarp, x, 8, x + 1, 11, c_lo)
    _fill(a_tarp, 2, 11, 46, 12, rc("orange", 4))
    for lx in range(6, 44, 8):
        _fill(a_tarp, lx, 11, lx + 2, 12, rc("orange", 5))
    out["cp_kw_awning_tarp_3x1"] = (a_tarp, "awning", "Kowloon night-market weathered crimson/slate canopy 3x1")

    # 6. Vertical Blade & Fascia Signs (3 transparent overlays, role `sign`)
    # 6a. Overhanging warm-amber Kowloon vertical blade sign 1x2
    s_amb = Image.new("RGBA", (16, 32), TRANSPARENT)
    for by in (5, 24):
        _fill(s_amb, 0, by, 5, by + 2, rc("kuro", 0))
        _fill(s_amb, 1, by, 4, by + 1, rc("brick", 2))
    _fill(s_amb, 4, 1, 15, 30, rc("kuro", 0))
    _frame(s_amb, 5, 2, 14, 29, rc("red", 3))
    _fill(s_amb, 6, 3, 13, 28, rc("brick", 1))
    for gy in (4, 9, 14, 19, 24):
        _fill(s_amb, 7, gy, 12, gy + 3, rc("orange", 4))
        _fill(s_amb, 8, gy + 1, 11, gy + 2, rc("orange", 5))
    out["cp_kw_sign_blade_amber_1x2"] = (s_amb, "sign", "Kowloon iron-bracketed crimson & warm amber neon blade sign 1x2")

    # 6b. Pawnshop/clinic jade-teal & amber vertical blade sign 1x2
    s_tl = Image.new("RGBA", (16, 32), TRANSPARENT)
    for by in (6, 23):
        _fill(s_tl, 0, by, 5, by + 2, rc("kuro", 0))
        _fill(s_tl, 1, by, 4, by + 1, rc("steel", 3))
    _fill(s_tl, 4, 2, 14, 29, rc("kuro", 0))
    _frame(s_tl, 5, 3, 13, 28, rc("teal", 4))
    _fill(s_tl, 6, 4, 12, 27, rc("teal", 1))
    # Pawnshop bat-coin style abstract emblem + glyph blocks
    _fill(s_tl, 7, 5, 11, 9, rc("orange", 5))
    _set(s_tl, 9, 7, rc("teal", 1))
    for gy in (11, 16, 21):
        _fill(s_tl, 7, gy, 11, gy + 3, rc("teal", 5))
    out["cp_kw_sign_blade_teal_1x2"] = (s_tl, "sign", "Kowloon pawnshop teal & amber neon blade sign 1x2")

    # 6c. Sheet-metal strapped lightbox fascia sign 2x1
    s_hz = Image.new("RGBA", (32, 16), TRANSPARENT)
    _fill(s_hz, 1, 3, 31, 13, rc("kuro", 0))
    _frame(s_hz, 2, 4, 30, 12, rc("ibushi", 4))
    _fill(s_hz, 3, 5, 29, 11, rc("brick", 1))
    _fill(s_hz, 4, 6, 9, 10, rc("red", 4))
    _fill(s_hz, 5, 7, 8, 9, rc("orange", 5))
    for gx in (11, 16, 21, 25):
        _fill(s_hz, gx, 6, gx + 3, 10, rc("orange", 4))
        _set(s_hz, gx + 1, 7, rc("orange", 5))
    out["cp_kw_sign_fascia_2x1"] = (s_hz, "sign", "Kowloon weathered metal lightbox amber/red fascia sign 2x1")

    # 7. Grounded Rooftop Mechanical Props (4 transparent overlays, role `prop`)
    # 7a. Elevated cylindrical rooftop water tank on iron trestle 1x2 (16x32)
    p_wt = Image.new("RGBA", (16, 32), TRANSPARENT)
    # Riveted cylindrical barrel (y=2..19)
    _fill(p_wt, 3, 2, 13, 20, rc("kuro", 0))
    _fill(p_wt, 4, 3, 12, 7, rc("ibushi", 6))
    _fill(p_wt, 4, 7, 12, 19, rc("ibushi", 4))
    _fill(p_wt, 4, 7, 6, 19, rc("ibushi", 5))
    _fill(p_wt, 10, 7, 12, 19, rc("ibushi", 2))
    # Rusted hoop bands around barrel
    for hy in (8, 13, 17):
        _fill(p_wt, 3, hy, 13, hy + 1, rc("brick", 2))
    # Cross-braced steel trestle legs + vertical down-pipe grounded to y=31
    _fill(p_wt, 3, 20, 5, 31, rc("kuro", 0))
    _fill(p_wt, 4, 20, 5, 30, rc("steel", 3))
    _fill(p_wt, 11, 20, 13, 31, rc("kuro", 0))
    _fill(p_wt, 11, 20, 12, 30, rc("steel", 3))
    _fill(p_wt, 7, 20, 9, 31, rc("brick", 2))
    _fill(p_wt, 4, 24, 12, 26, rc("steel", 2))
    _fill(p_wt, 2, 30, 14, 32, rc("kuro", 0))
    _fill(p_wt, 3, 30, 13, 31, rc("ibushi", 3))
    out["cp_kw_prop_water_tank_1x2"] = (p_wt, "prop", "Kowloon elevated rooftop cylindrical water tank on iron trestle 1x2")

    # 7b. Tangled AC chillers & coolant pipes 2x1 (32x16)
    p_ac = Image.new("RGBA", (32, 16), TRANSPARENT)
    # Left chiller unit + right stacked double condenser + connecting conduit pipes
    _fill(p_ac, 2, 4, 14, 15, rc("kuro", 0))
    _fill(p_ac, 3, 5, 13, 8, rc("coolwhite", 3))
    _fill(p_ac, 3, 8, 13, 14, rc("ibushi", 4))
    _fill(p_ac, 4, 9, 9, 13, rc("kuro", 2))
    _set(p_ac, 6, 10, rc("steel", 4))
    # Tangled copper/steel conduit bridge (x=13..18, y=7..14)
    _fill(p_ac, 13, 7, 19, 14, rc("kuro", 0))
    _fill(p_ac, 14, 8, 18, 9, rc("rooftile", 4))
    _fill(p_ac, 14, 11, 18, 12, rc("steel", 4))
    # Right taller weathered chiller box (x=18..30, y=2..15)
    _fill(p_ac, 18, 2, 30, 15, rc("kuro", 0))
    _fill(p_ac, 19, 3, 29, 6, rc("ibushi", 5))
    _fill(p_ac, 19, 6, 29, 14, rc("ibushi", 3))
    _fill(p_ac, 20, 7, 25, 12, rc("kuro", 2))
    _fill(p_ac, 26, 8, 28, 11, rc("brick", 2))
    _fill(p_ac, 1, 14, 31, 16, rc("kuro", 0))
    out["cp_kw_prop_ac_tangle_2x1"] = (p_ac, "prop", "Kowloon tangled rooftop AC chillers & copper coolant pipes 2x1")

    # 7c. Exposed conduit pipe manifold & transformer rack 2x1 (32x16)
    p_cm = Image.new("RGBA", (32, 16), TRANSPARENT)
    _fill(p_cm, 2, 4, 30, 15, rc("kuro", 0))
    # Transformer cabinet on left + horizontal pipe rack across right
    _fill(p_cm, 3, 5, 12, 14, rc("ibushi", 3))
    _fill(p_cm, 3, 5, 12, 7, rc("ibushi", 5))
    _fill(p_cm, 5, 8, 10, 11, rc("brick", 3))
    _set(p_cm, 7, 9, rc("orange", 5))
    for py, col in ((6, rc("steel", 5)), (9, rc("rooftile", 3)), (12, rc("ibushi", 4))):
        _fill(p_cm, 12, py, 29, py + 2, col)
    for sx in (15, 22, 27):
        _fill(p_cm, sx, 5, sx + 2, 15, rc("steel", 2))
    _fill(p_cm, 1, 14, 31, 16, rc("kuro", 0))
    out["cp_kw_prop_conduit_rack_2x1"] = (p_cm, "prop", "Kowloon exposed industrial conduit manifold & transformer 2x1")

    # 7d. Makeshift rooftop piracy dish & antenna mast 1x1 (16x16)
    p_ds = Image.new("RGBA", (16, 16), TRANSPARENT)
    _fill(p_ds, 4, 10, 12, 15, rc("kuro", 0))
    _fill(p_ds, 5, 11, 11, 14, rc("ibushi", 4))
    _fill(p_ds, 7, 2, 9, 11, rc("kuro", 0))
    _fill(p_ds, 3, 3, 11, 10, rc("kuro", 0))
    _fill(p_ds, 4, 4, 10, 9, rc("ibushi", 5))
    _fill(p_ds, 5, 5, 9, 8, rc("ibushi", 3))
    _set(p_ds, 9, 5, rc("orange", 5))
    _fill(p_ds, 10, 2, 13, 4, rc("steel", 4))
    _fill(p_ds, 3, 14, 13, 16, rc("kuro", 0))
    out["cp_kw_prop_dish_mast_1x1"] = (p_ds, "prop", "Kowloon grounded concrete-ballast satellite dish cluster 1x1")

    return out


# ===========================================================================
# DISTRICT 3: NEON ARCADE (`neon_arcade`, prefix `cp_na_`)
# Deep midnight indigo (`kawara`/`navy`), vivid neon magenta & cyan marquee strips
# (`pink`/`teal`), pachinko/BD club glowing facades, neon-edge deck, cantilevered
# glowing 2w/3w awnings, stacked vertical blade signs, giant holo-billboard frames.
# ===========================================================================

def build_neon_arcade_parts() -> dict[str, tuple[Image.Image, str, str]]:
    out: dict[str, tuple[Image.Image, str, str]] = {}

    # 1. Flat Neon-Edge Roof Deck 9-Slice (10 parts)
    deck = make_parapet_deck_9slice(
        "kawara", "navy", deck_style="tile", parapet_thick=3, trim_ramp="pink",
    )
    for k, im in deck.items():
        # Deepen deck floor to rich midnight slate (`kawara[1..3]`) so neon rim pops!
        px = im.load()
        for y in range(16):
            for x in range(16):
                c = px[x, y]
                if c in (rc("kawara", 4), rc("kawara", 5)):
                    px[x, y] = rc("kawara", 2) if (x + y) % 2 == 0 else rc("kawara", 3)
        if k == "cB":
            # Glowing neon bass-vent / club skylight hatch
            _fill(im, 4, 4, 12, 12, rc("navy", 0))
            _frame(im, 5, 5, 11, 11, rc("pink", 4))
            _fill(im, 6, 6, 10, 10, rc("teal", 3))
            _fill(im, 7, 7, 9, 9, rc("teal", 5))
        # Dual magenta + cyan neon edge tubing along parapet coping
        if "n" in k:
            x0 = 2 if "w" in k else 0
            x1 = 14 if "e" in k else 16
            _fill(im, x0, 1, x1, 2, rc("pink", 5))
            _fill(im, x0, 2, x1, 3, rc("teal", 4))
        if "s" in k:
            x0 = 2 if "w" in k else 0
            x1 = 14 if "e" in k else 16
            _fill(im, x0, 12, x1, 13, rc("pink", 5))
            _fill(im, x0, 13, x1, 14, rc("teal", 4))
        if "w" in k:
            y0 = 2 if "n" in k else 0
            y1 = 13 if "s" in k else 16
            _fill(im, 1, y0, 2, y1, rc("pink", 4))
        if "e" in k:
            y0 = 2 if "n" in k else 0
            y1 = 13 if "s" in k else 16
            _fill(im, 14, y0, 15, y1, rc("teal", 4))
        out[f"cp_na_deck_{k}"] = (
            im,
            _deck_role(k),
            f"Neon Arcade midnight-indigo flat roof deck ({k}) with magenta/cyan neon parapet rim",
        )

    # 2. Two Distinct Wall Material Sets (14 parts)
    # 2a. Deep midnight indigo fluted club cladding (`navy`/`kawara` + magenta neon spandrel)
    ind = make_wall_set("navy", "kawara", texture="concrete_panel", plinth_ramp="kuro")
    for k, im in ind.items():
        is_gf = k.startswith("gf_")
        x0 = 2 if k.endswith("l") else 0
        x1 = 14 if k.endswith("r") else 16
        y_lim = 11 if is_gf else 15
        for y in range(2, y_lim):
            for x in range(x0, x1):
                col = rc("navy", 1) if x % 4 == 0 else (rc("navy", 3) if x % 4 == 1 else rc("kawara", 2))
                _set(im, x, y, col)
        # Vivid magenta neon cornice tube along top spandrel
        _fill(im, x0, 0, x1, 1, rc("pink", 4))
        _fill(im, x0, 1, x1, 2, rc("navy", 0))
        if k == "mB":
            # Vertical cyan LED pulse strip
            _fill(im, 7, 2, 9, y_lim, rc("navy", 0))
            _fill(im, 8, 3, 9, y_lim - 1, rc("teal", 4))
            _set(im, 8, 5, rc("teal", 5))
        if is_gf:
            _fill(im, x0, 11, x1, 12, rc("teal", 4))
            _fill(im, x0, 12, x1, 15, rc("kuro", 2))
            _fill(im, x0, 15, x1, 16, rc("navy", 0))
        else:
            _fill(im, x0, 15, x1, 16, rc("navy", 0))
        out[f"cp_na_wall_indigo_{k}"] = (
            im,
            _wall_role(k),
            f"Neon Arcade midnight-indigo fluted club facade wall ({k}) with magenta spandrel",
        )

    # 2b. Pachinko / Braindance glowing marquee matrix wall (`navy`/`kuro` + `pink`/`teal` strips)
    mrq = make_wall_set("kawara", "navy", texture="tile_grid", plinth_ramp="kuro")
    for k, im in mrq.items():
        is_gf = k.startswith("gf_")
        x0 = 2 if k.endswith("l") else 0
        x1 = 14 if k.endswith("r") else 16
        y_lim = 11 if is_gf else 15
        _fill(im, x0, 0, x1, y_lim, rc("navy", 1))
        # Glowing horizontal neon marquee channels at y=1, y=6, y=10
        _fill(im, x0, 0, x1, 1, rc("teal", 5))
        if 5 < y_lim:
            _fill(im, x0, 5, x1, 6, rc("pink", 4))
            for mx in range(x0 + 1, x1, 4):
                _set(im, mx, 5, rc("pink", 5))
        if 9 < y_lim:
            _fill(im, x0, 9, x1, 10, rc("teal", 4))
            for mx in range(x0 + 2, x1, 4):
                _set(im, mx, 9, rc("glass", 6))
        # Subtle backlit arcade matrix cells between strips
        for bx in range(x0 + 1, x1 - 1, 4):
            _fill(im, bx, 2, min(x1, bx + 2), 4, rc("navy", 3) if k != "mB" else rc("pink", 3))
        if is_gf:
            _fill(im, x0, 11, x1, 12, rc("pink", 4))
            _fill(im, x0, 12, x1, 15, rc("kuro", 2))
            _fill(im, x0, 15, x1, 16, rc("navy", 0))
        else:
            _fill(im, x0, 14, x1, 15, rc("navy", 2))
            _fill(im, x0, 15, x1, 16, rc("navy", 0))
        if k.endswith("l"):
            _fill(im, 0, 0, 1, 16, rc("navy", 0))
            _fill(im, 1, 0, 2, 16, rc("pink", 4))
        elif k.endswith("r"):
            _fill(im, 14, 0, 15, 16, rc("teal", 3))
            _fill(im, 15, 0, 16, 16, rc("navy", 0))
        out[f"cp_na_wall_marquee_{k}"] = (
            im,
            _wall_role(k),
            f"Neon Arcade pachinko/BD club glowing magenta & cyan marquee strip wall ({k})",
        )

    # 3. Windows (5 transparent overlays, role `window`)
    # 3a. Pachinko / arcade parlor display window 2x1
    w_pk = Image.new("RGBA", (32, 16), TRANSPARENT)
    _fill(w_pk, 1, 1, 31, 15, rc("navy", 0))
    _frame(w_pk, 2, 2, 30, 14, rc("pink", 4))
    _fill(w_pk, 3, 3, 29, 13, rc("navy", 1))
    # Row of glowing arcade/pachinko cabinets visible inside
    cabs = [
        (4, rc("teal", 5), rc("pink", 4)),
        (9, rc("pink", 5), rc("yellow", 5)),
        (18, rc("teal", 5), rc("orange", 4)),
        (23, rc("pink", 5), rc("teal", 4)),
    ]
    for cx, c_scr, c_top in cabs:
        _fill(w_pk, cx, 4, cx + 4, 12, rc("kuro", 2))
        _fill(w_pk, cx, 4, cx + 4, 5, c_top)
        _fill(w_pk, cx + 1, 6, cx + 3, 9, c_scr)
    _fill(w_pk, 15, 3, 17, 13, rc("navy", 0))
    _fill(w_pk, 15, 3, 16, 13, rc("teal", 5))
    _fill(w_pk, 1, 13, 31, 14, rc("teal", 4))
    out["cp_na_win_pachinko_2x1"] = (w_pk, "window", "Neon Arcade pachinko & arcade cabinet parlor window 2x1")

    # 3b. Braindance VIP capsule viewport 1x1
    w_bd = Image.new("RGBA", (16, 16), TRANSPARENT)
    _fill(w_bd, 3, 2, 13, 14, rc("navy", 0))
    _fill(w_bd, 2, 3, 14, 13, rc("navy", 0))
    _fill(w_bd, 4, 3, 12, 13, rc("pink", 4))
    _fill(w_bd, 3, 4, 13, 12, rc("pink", 4))
    _set(w_bd, 5, 3, rc("pink", 5))
    _set(w_bd, 6, 3, rc("pink", 5))
    _fill(w_bd, 4, 4, 12, 12, rc("navy", 1))
    _fill(w_bd, 5, 5, 11, 11, rc("teal", 3))
    _fill(w_bd, 6, 6, 9, 9, rc("teal", 5))
    _set(w_bd, 7, 7, rc("white", 6))
    out["cp_na_win_bd_pod_1x1"] = (w_bd, "window", "Neon Arcade Braindance octagonal magenta-halo viewport 1x1")

    # 3c. Club neon equalizer strip window 1x1
    w_eq = Image.new("RGBA", (16, 16), TRANSPARENT)
    _fill(w_eq, 2, 2, 14, 14, rc("navy", 0))
    _frame(w_eq, 3, 3, 13, 13, rc("navy", 3))
    _fill(w_eq, 4, 4, 12, 12, rc("kuro", 1))
    bars = [(4, 7, "pink"), (6, 5, "teal"), (8, 6, "pink"), (10, 4, "teal")]
    for bx, top_y, rname in bars:
        _fill(w_eq, bx, top_y, bx + 1, 12, rc(rname, 4))
        _set(w_eq, bx, top_y, rc(rname, 5))
    out["cp_na_win_equalizer_1x1"] = (w_eq, "window", "Neon Arcade synth-club glowing magenta/cyan equalizer window 1x1")

    # 3d. Synthwave lounge display window 2x1
    w_lg = Image.new("RGBA", (32, 16), TRANSPARENT)
    _fill(w_lg, 1, 2, 31, 14, rc("navy", 0))
    _frame(w_lg, 2, 3, 30, 13, rc("teal", 4))
    _fill(w_lg, 3, 4, 29, 12, rc("navy", 2))
    # Synthwave sunset/neon horizon bands inside tinted lounge glass
    _fill(w_lg, 4, 6, 28, 7, rc("pink", 5))
    _fill(w_lg, 4, 8, 28, 9, rc("pink", 3))
    _fill(w_lg, 4, 10, 28, 11, rc("teal", 4))
    _fill(w_lg, 12, 5, 20, 8, rc("orange", 5))
    _fill(w_lg, 15, 3, 17, 13, rc("navy", 0))
    out["cp_na_win_lounge_2x1"] = (w_lg, "window", "Neon Arcade synth-bar panoramic neon lounge window 2x1")

    # 3e. LED marquee diamond pulse window 1x1
    w_mx = Image.new("RGBA", (16, 16), TRANSPARENT)
    _fill(w_mx, 2, 2, 14, 14, rc("navy", 0))
    _fill(w_mx, 3, 3, 13, 13, rc("navy", 1))
    _frame(w_mx, 3, 3, 13, 13, rc("pink", 3))
    _fill(w_mx, 6, 5, 10, 11, rc("teal", 4))
    _fill(w_mx, 5, 6, 11, 10, rc("teal", 4))
    _fill(w_mx, 7, 7, 9, 9, rc("pink", 5))
    out["cp_na_win_matrix_1x1"] = (w_mx, "window", "Neon Arcade LED matrix diamond-pulse tile window 1x1")

    # 4. Glowing Club & Arcade Entrance Doors (4 grounded overlays, role `door`)
    # 4a. Grand 2-tile-tall Braindance Nightclub neon portal 2x2 (32x32)
    d_cl2 = Image.new("RGBA", (32, 32), TRANSPARENT)
    _fill(d_cl2, 1, 0, 31, 32, rc("navy", 0))
    # Concentric magenta + cyan neon archway frame
    _frame(d_cl2, 2, 1, 30, 30, rc("pink", 5))
    _frame(d_cl2, 3, 2, 29, 30, rc("pink", 3))
    _frame(d_cl2, 4, 3, 28, 30, rc("teal", 5))
    # Marquee header sign box (y=4..10)
    _fill(d_cl2, 5, 4, 27, 10, rc("navy", 1))
    for mx in range(7, 25, 4):
        _fill(d_cl2, mx, 6, mx + 2, 9, rc("pink", 5) if (mx // 4) % 2 else rc("teal", 5))
    _fill(d_cl2, 5, 10, 27, 11, rc("pink", 4))
    # Deep indigo double club doors with glowing neon chevron & chrome kickplates (y=11..29)
    _fill(d_cl2, 5, 11, 27, 30, rc("kuro", 2))
    _fill(d_cl2, 6, 12, 15, 27, rc("navy", 2))
    _fill(d_cl2, 17, 12, 26, 27, rc("navy", 2))
    _fill(d_cl2, 15, 11, 17, 30, rc("navy", 0))
    # Neon cyber-chevron windows on door leaves
    for d in range(4):
        _set(d_cl2, 9 + d, 16 + d, rc("pink", 5))
        _set(d_cl2, 9 + d, 23 - d, rc("teal", 5))
        _set(d_cl2, 22 - d, 16 + d, rc("pink", 5))
        _set(d_cl2, 22 - d, 23 - d, rc("teal", 5))
    _fill(d_cl2, 13, 19, 14, 23, rc("coolwhite", 5))
    _fill(d_cl2, 18, 19, 19, 23, rc("coolwhite", 5))
    # Neon-lit threshold step flush at y=30..31
    _fill(d_cl2, 1, 30, 31, 31, rc("teal", 5))
    _fill(d_cl2, 8, 30, 24, 31, rc("pink", 5))
    _fill(d_cl2, 1, 31, 31, 32, rc("navy", 0))
    out["cp_na_door_club_2x2"] = (d_cl2, "door", "Neon Arcade 2-tile tall Braindance club magenta/cyan neon portal 2x2")

    # 4b. 1-tile-tall glowing club entrance 2x1 (32x16)
    d_cl1 = Image.new("RGBA", (32, 16), TRANSPARENT)
    _fill(d_cl1, 1, 0, 31, 16, rc("navy", 0))
    _fill(d_cl1, 2, 1, 30, 2, rc("pink", 5))
    _fill(d_cl1, 2, 2, 30, 4, rc("teal", 4))
    _fill(d_cl1, 2, 4, 4, 14, rc("pink", 4))
    _fill(d_cl1, 28, 4, 30, 14, rc("pink", 4))
    _fill(d_cl1, 4, 4, 28, 14, rc("navy", 2))
    _fill(d_cl1, 6, 6, 14, 12, rc("teal", 4))
    _fill(d_cl1, 18, 6, 26, 12, rc("pink", 4))
    _fill(d_cl1, 15, 4, 17, 14, rc("navy", 0))
    _fill(d_cl1, 1, 14, 31, 15, rc("teal", 5))
    _fill(d_cl1, 1, 15, 31, 16, rc("navy", 0))
    out["cp_na_door_club_2x1"] = (d_cl1, "door", "Neon Arcade glowing magenta & cyan club double entrance 2x1")

    # 4c. Pachinko parlor bright jackpot entrance 2x1 (32x16)
    d_pk = Image.new("RGBA", (32, 16), TRANSPARENT)
    _fill(d_pk, 1, 0, 31, 16, rc("navy", 0))
    _fill(d_pk, 2, 1, 30, 4, rc("pink", 5))
    for bx in range(3, 29, 4):
        _fill(d_pk, bx, 2, bx + 2, 3, rc("yellow", 5))
    _fill(d_pk, 3, 4, 29, 14, rc("glass", 4))
    _fill(d_pk, 4, 6, 14, 14, rc("pink", 4))
    _fill(d_pk, 18, 6, 28, 14, rc("teal", 5))
    _fill(d_pk, 15, 4, 17, 14, rc("steel", 5))
    _fill(d_pk, 1, 14, 31, 15, rc("coolwhite", 5))
    _fill(d_pk, 1, 15, 31, 16, rc("navy", 0))
    out["cp_na_door_pachinko_2x1"] = (d_pk, "door", "Neon Arcade illuminated pachinko parlor automatic entrance 2x1")

    # 4d. VIP synth-bar neon door 1x1 (16x16)
    d_vip = Image.new("RGBA", (16, 16), TRANSPARENT)
    _fill(d_vip, 2, 1, 14, 16, rc("navy", 0))
    _frame(d_vip, 3, 2, 13, 14, rc("pink", 5))
    _fill(d_vip, 4, 3, 12, 14, rc("kuro", 2))
    _fill(d_vip, 6, 5, 10, 8, rc("teal", 5))
    _set(d_vip, 7, 6, rc("white", 6))
    _set(d_vip, 10, 10, rc("pink", 5))
    _fill(d_vip, 1, 14, 15, 15, rc("teal", 4))
    _fill(d_vip, 1, 15, 15, 16, rc("navy", 0))
    out["cp_na_door_vip_1x1"] = (d_vip, "door", "Neon Arcade VIP synth-bar armored neon door 1x1")

    # 5. Cantilevered Glowing 2w/3w Awnings (2 transparent overlays, role `awning`)
    # 5a. Cantilevered 2w neon visor awning 2x1
    a_n2 = Image.new("RGBA", (32, 16), TRANSPARENT)
    _fill(a_n2, 1, 4, 31, 13, rc("navy", 0))
    _fill(a_n2, 2, 5, 30, 10, rc("navy", 2))
    for rx in range(4, 29, 6):
        _fill(a_n2, rx, 5, rx + 2, 10, rc("teal", 4))
    _fill(a_n2, 2, 5, 30, 6, rc("pink", 4))
    _fill(a_n2, 2, 10, 30, 12, rc("pink", 5))
    for bx in range(3, 29, 4):
        _set(a_n2, bx, 11, rc("teal", 5))
    out["cp_na_awning_neon_2x1"] = (a_n2, "awning", "Neon Arcade cantilevered glowing magenta/cyan visor awning 2x1")

    # 5b. Cantilevered 3w pachinko/BD marquee awning 3x1
    a_n3 = Image.new("RGBA", (48, 16), TRANSPARENT)
    _fill(a_n3, 1, 3, 47, 14, rc("navy", 0))
    _fill(a_n3, 2, 4, 46, 9, rc("navy", 2))
    _fill(a_n3, 2, 4, 46, 5, rc("teal", 5))
    for rx in range(5, 44, 6):
        _fill(a_n3, rx, 5, rx + 3, 9, rc("pink", 4))
    # Stepped front glowing marquee valance (y=9..12)
    _fill(a_n3, 2, 9, 46, 12, rc("navy", 1))
    for mx in range(3, 45, 3):
        col = rc("pink", 5) if (mx // 3) % 2 == 0 else rc("teal", 5)
        _fill(a_n3, mx, 10, mx + 2, 12, col)
    _fill(a_n3, 3, 12, 45, 13, rc("pink", 4))
    out["cp_na_awning_marquee_3x1"] = (a_n3, "awning", "Neon Arcade cantilevered 3w glowing marquee bulb canopy 3x1")

    # 6. Stacked Vertical Neon Blade & Marquee Signs (3 transparent overlays, role `sign`)
    # 6a. Stacked dual vertical neon blade signs 1x2 (16x32)
    s_st2 = Image.new("RGBA", (16, 32), TRANSPARENT)
    # Continuous vertical mounting spine at x=2..4 so stacked boxes form 1 connected component
    _fill(s_st2, 2, 2, 5, 30, rc("navy", 0))
    _fill(s_st2, 3, 3, 4, 29, rc("steel", 4))
    for by in (6, 23):
        _fill(s_st2, 0, by, 4, by + 3, rc("navy", 0))
        _set(s_st2, 1, by + 1, rc("steel", 5))
    # Upper magenta BD-club box (y=1..15)
    _fill(s_st2, 4, 1, 15, 15, rc("navy", 0))
    _frame(s_st2, 5, 2, 14, 14, rc("pink", 5))
    _fill(s_st2, 6, 3, 13, 13, rc("navy", 1))
    _fill(s_st2, 7, 4, 12, 7, rc("pink", 5))
    _fill(s_st2, 7, 9, 12, 12, rc("teal", 5))
    # Lower electric-cyan arcade box (y=16..30)
    _fill(s_st2, 4, 16, 14, 30, rc("navy", 0))
    _frame(s_st2, 5, 17, 13, 29, rc("teal", 5))
    _fill(s_st2, 6, 18, 12, 28, rc("navy", 1))
    _fill(s_st2, 7, 19, 11, 22, rc("teal", 5))
    _fill(s_st2, 7, 24, 11, 27, rc("pink", 4))
    out["cp_na_sign_blade_stack_1x2"] = (s_st2, "sign", "Neon Arcade stacked dual magenta & cyan vertical blade signs 1x2")

    # 6b. Towering 3-stage stacked vertical neon blade sign 1x3 (16x48)
    s_st3 = Image.new("RGBA", (16, 48), TRANSPARENT)
    _fill(s_st3, 2, 2, 5, 46, rc("navy", 0))
    _fill(s_st3, 3, 3, 4, 45, rc("steel", 4))
    for by in (7, 23, 39):
        _fill(s_st3, 0, by, 4, by + 3, rc("navy", 0))
        _set(s_st3, 1, by + 1, rc("steel", 5))
    boxes = [
        (1, 15, 15, "pink", "teal"),
        (16, 31, 14, "teal", "yellow"),
        (32, 46, 15, "pink", "orange"),
    ]
    for y0, y1, x1, rim_r, gl_r in boxes:
        _fill(s_st3, 4, y0, x1, y1, rc("navy", 0))
        _frame(s_st3, 5, y0 + 1, x1 - 1, y1 - 1, rc(rim_r, 5))
        _fill(s_st3, 6, y0 + 2, x1 - 2, y1 - 2, rc("navy", 1))
        _fill(s_st3, 7, y0 + 3, x1 - 3, y0 + 6, rc(gl_r, 5))
        _fill(s_st3, 7, y0 + 8, x1 - 3, y1 - 3, rc(rim_r, 4))
    out["cp_na_sign_blade_stack_1x3"] = (s_st3, "sign", "Neon Arcade 3-tier stacked vertical entertainment neon blade sign 1x3")

    # 6c. Wide pachinko/club marquee fascia sign 3x1 (48x16)
    s_mq = Image.new("RGBA", (48, 16), TRANSPARENT)
    _fill(s_mq, 1, 2, 47, 14, rc("navy", 0))
    _frame(s_mq, 2, 3, 46, 13, rc("pink", 5))
    _frame(s_mq, 3, 4, 45, 12, rc("teal", 4))
    _fill(s_mq, 4, 5, 44, 11, rc("navy", 1))
    for gx in range(6, 42, 5):
        col = rc("pink", 5) if (gx // 5) % 2 == 0 else rc("teal", 5)
        _fill(s_mq, gx, 6, gx + 3, 10, col)
        _set(s_mq, gx + 1, 7, rc("white", 6))
    out["cp_na_sign_marquee_3x1"] = (s_mq, "sign", "Neon Arcade glowing double-neon marquee fascia signboard 3x1")

    # 7. Grounded Rooftop Holo-Billboards & Props (4 transparent overlays, role `prop`)
    # 7a. Giant rooftop holo-billboard frame 3x2 (48x32)
    p_bb3 = Image.new("RGBA", (48, 32), TRANSPARENT)
    # Top projector floodlight hoods
    for lx in (9, 22, 35):
        _fill(p_bb3, lx, 0, lx + 4, 3, rc("navy", 0))
        _fill(p_bb3, lx + 1, 1, lx + 3, 2, rc("teal", 5))
    # Heavy dark steel truss frame & vivid holographic screen (x=2..46, y=2..23)
    _fill(p_bb3, 2, 2, 46, 23, rc("navy", 0))
    _frame(p_bb3, 3, 3, 45, 22, rc("steel", 4))
    _frame(p_bb3, 4, 4, 44, 21, rc("pink", 5))
    _fill(p_bb3, 5, 5, 43, 20, rc("navy", 1))
    # Synthwave cyber-sun/diamond left graphic + glowing cyan/magenta holo-bars
    _fill(p_bb3, 8, 7, 18, 17, rc("pink", 4))
    _fill(p_bb3, 9, 8, 17, 13, rc("orange", 5))
    _fill(p_bb3, 8, 11, 18, 12, rc("navy", 1))
    _fill(p_bb3, 8, 14, 18, 15, rc("navy", 1))
    _fill(p_bb3, 21, 7, 40, 10, rc("teal", 5))
    _fill(p_bb3, 21, 12, 35, 14, rc("pink", 5))
    _fill(p_bb3, 21, 16, 41, 18, rc("coolwhite", 5))
    # Grounded steel truss stanchions + cross-brace bar down to y=31
    for sx in (6, 22, 38):
        _fill(p_bb3, sx, 23, sx + 4, 31, rc("navy", 0))
        _fill(p_bb3, sx + 1, 23, sx + 3, 30, rc("steel", 4))
        _fill(p_bb3, sx - 1, 29, sx + 5, 32, rc("navy", 0))
        _fill(p_bb3, sx, 29, sx + 4, 31, rc("steel", 5))
    _fill(p_bb3, 9, 26, 39, 28, rc("kuro", 2))
    out["cp_na_prop_holo_billboard_3x2"] = (p_bb3, "prop", "Neon Arcade giant rooftop steel-truss holo-billboard frame 3x2")

    # 7b. Compact rooftop holo-billboard frame 2x2 (32x32)
    p_bb2 = Image.new("RGBA", (32, 32), TRANSPARENT)
    _fill(p_bb2, 2, 2, 30, 23, rc("navy", 0))
    _frame(p_bb2, 3, 3, 29, 22, rc("teal", 5))
    _fill(p_bb2, 4, 4, 28, 21, rc("navy", 1))
    # Diagonal cyan & magenta neon wave emblem
    _fill(p_bb2, 6, 6, 15, 15, rc("pink", 5))
    _fill(p_bb2, 8, 8, 13, 13, rc("navy", 1))
    _fill(p_bb2, 17, 7, 26, 10, rc("teal", 5))
    _fill(p_bb2, 17, 12, 24, 14, rc("pink", 4))
    _fill(p_bb2, 6, 17, 26, 19, rc("teal", 4))
    for sx in (5, 23):
        _fill(p_bb2, sx, 23, sx + 4, 31, rc("navy", 0))
        _fill(p_bb2, sx + 1, 23, sx + 3, 30, rc("steel", 4))
        _fill(p_bb2, sx - 1, 29, sx + 5, 32, rc("navy", 0))
        _fill(p_bb2, sx, 29, sx + 4, 31, rc("steel", 5))
    _fill(p_bb2, 8, 26, 24, 28, rc("kuro", 2))
    out["cp_na_prop_holo_billboard_2x2"] = (p_bb2, "prop", "Neon Arcade rooftop dual-neon holo-billboard frame 2x2")

    # 7c. Grounded rooftop sky-beacon / holo-projector turret 1x1 (16x16)
    p_pj = Image.new("RGBA", (16, 16), TRANSPARENT)
    _fill(p_pj, 3, 8, 13, 15, rc("navy", 0))
    _fill(p_pj, 4, 9, 12, 14, rc("kuro", 3))
    _fill(p_pj, 4, 2, 12, 9, rc("navy", 0))
    _fill(p_pj, 5, 3, 11, 8, rc("pink", 5))
    _fill(p_pj, 6, 4, 10, 7, rc("teal", 5))
    _fill(p_pj, 7, 4, 9, 6, rc("white", 6))
    _fill(p_pj, 2, 14, 14, 16, rc("navy", 0))
    _fill(p_pj, 3, 14, 13, 15, rc("steel", 4))
    out["cp_na_prop_holo_projector_1x1"] = (p_pj, "prop", "Neon Arcade grounded rooftop holo-projector beacon pod 1x1")

    # 7d. Nightclub neon-trimmed rooftop chiller & bass exhaust 2x1 (32x16)
    p_ch = Image.new("RGBA", (32, 16), TRANSPARENT)
    _fill(p_ch, 2, 3, 30, 15, rc("navy", 0))
    _fill(p_ch, 3, 4, 29, 8, rc("kawara", 3))
    _fill(p_ch, 3, 8, 29, 14, rc("navy", 2))
    # Twin glowing neon fan rings on front face
    for fx, rname in ((5, "pink"), (18, "teal")):
        _fill(p_ch, fx, 8, fx + 8, 13, rc("navy", 0))
        _frame(p_ch, fx + 1, 9, fx + 7, 13, rc(rname, 5))
        _fill(p_ch, fx + 3, 10, fx + 5, 12, rc(rname, 4))
    _fill(p_ch, 1, 14, 31, 16, rc("navy", 0))
    _fill(p_ch, 2, 14, 30, 15, rc("steel", 4))
    out["cp_na_prop_club_chiller_2x1"] = (p_ch, "prop", "Neon Arcade nightclub neon-ringed rooftop exhaust chiller 2x1")

    return out


# ===========================================================================
# Verification, `parts_index.json` Persistence & 2-Layer Assembly Smoke Check
# ===========================================================================

DISTRICT_SPECS: tuple[tuple[str, str, str, str, Callable[[], dict[str, tuple[Image.Image, str, str]]]], ...] = (
    ("megacorp", "cp_mc_", "gunmetal", "curtain", build_megacorp_parts),
    ("kowloon", "cp_kw_", "ferro", "brick", build_kowloon_parts),
    ("neon_arcade", "cp_na_", "indigo", "marquee", build_neon_arcade_parts),
)


def _smoke_test_layered_assembly(district: str, pfx: str, mat1: str, mat2: str, out_dir: Path, entries: list[dict[str, Any]]) -> int:
    """Verify the district's parts assemble cleanly in a 2-layer `LayeredTileAtlas` with 0px diff."""
    lib = ModernPartLibrary(regions=[], extra_part_dirs=[out_dir])
    missing = [e["id"] for e in entries if e["id"] not in lib.part_images]
    assert not missing, f"[{district}] ModernPartLibrary failed to load: {missing}"

    wins_1x1 = [e["id"] for e in entries if e["role"] == "window" and e["w"] == 1 and e["h"] == 1]
    doors_2x2 = [e["id"] for e in entries if e["role"] == "door" and e["w"] == 2 and e["h"] == 2]
    awnings_2w = [e["id"] for e in entries if e["role"] == "awning" and e["w"] == 2]
    signs = [e["id"] for e in entries if e["role"] == "sign" and e["h"] == 1]
    props_1h = [e["id"] for e in entries if e["role"] == "prop" and e["h"] <= 2 and e["w"] <= 2]

    stamps: list[dict[str, Any]] = []
    # 6x7 flat-roof cyberpunk building using deck 9-slice (rows 0..2) + 2 wall materials (rows 3..6)
    for x in range(6):
        k_top = "nw" if x == 0 else ("ne" if x == 5 else "n")
        k_mid = "w" if x == 0 else ("e" if x == 5 else ("cA" if x % 2 == 0 else "cB"))
        k_bot = "sw" if x == 0 else ("se" if x == 5 else "s")
        stamps.append({"part": f"{pfx}deck_{k_top}", "x": x, "y": 0})
        stamps.append({"part": f"{pfx}deck_{k_mid}", "x": x, "y": 1})
        stamps.append({"part": f"{pfx}deck_{k_bot}", "x": x, "y": 2})

    for y in (3, 4, 5):
        mat = mat1 if y in (3, 4) else mat2
        for x in range(6):
            wk = "l" if x == 0 else ("r" if x == 5 else ("mA" if x % 2 == 0 else "mB"))
            stamps.append({"part": f"{pfx}wall_{mat}_{wk}", "x": x, "y": y})
    for x in range(6):
        wk = "gf_l" if x == 0 else ("gf_r" if x == 5 else "gf_m")
        stamps.append({"part": f"{pfx}wall_{mat2}_{wk}", "x": x, "y": 6})

    if props_1h:
        stamps.append({"part": props_1h[0], "x": 1, "y": 0})
    for wx in (1, 4):
        stamps.append({"part": wins_1x1[0], "x": wx, "y": 3})
        stamps.append({"part": wins_1x1[min(1, len(wins_1x1) - 1)], "x": wx, "y": 4})
    if signs:
        stamps.append({"part": signs[0], "x": 2, "y": 3})
    if awnings_2w:
        stamps.append({"part": awnings_2w[0], "x": 2, "y": 4})
    stamps.append({"part": doors_2x2[0], "x": 2, "y": 5})

    spec = {
        "id": f"smoke_{district}",
        "width": 6,
        "height": 7,
        "stamps": stamps,
        "doorEvents": [{"x": 2, "y": 5, "w": 2, "h": 2}],
    }
    atlas = LayeredTileAtlas()
    compiled = lib.compile_building(spec, atlas, render_images=True, check_grounding=True)
    assert compiled["pixelDiff"] == 0
    assert compiled["dualCells"] > 0
    return atlas.total_tiles


def build_district(
    district: str,
    prefix: str,
    mat1: str,
    mat2: str,
    builder: Callable[[], dict[str, tuple[Image.Image, str, str]]],
) -> dict[str, Any]:
    out_dir = SHARED_CP_ROOT / district
    out_dir.mkdir(parents=True, exist_ok=True)

    # Remove stale PNGs if re-running so directory stays strictly synchronized with index
    for old_png in out_dir.glob("*.png"):
        old_png.unlink()

    all_parts = builder()
    assert 35 <= len(all_parts) <= 42, f"[{district}] expected 35..42 parts, got {len(all_parts)}"

    allowed_roles = {
        "deck_corner", "deck_edge", "deck_fill",
        "wall_left", "wall_mid", "wall_right",
        "window", "door", "awning", "sign", "prop",
    }

    index_entries: list[dict[str, Any]] = []
    for pid, (im, role, desc) in all_parts.items():
        assert pid.startswith(prefix), f"[{district}] Part ID '{pid}' must start with '{prefix}'"
        assert role in allowed_roles, f"[{district}] Invalid role '{role}' on '{pid}'"
        _check_single_component(im, pid)
        info = verify_modern_part(im, pid)
        if role in ("window", "awning", "sign", "prop"):
            assert info["opaquePx"] < im.width * im.height, f"[{district}] Overlay '{pid}' must have transparent background"
        if role == "door":
            arr = np.asarray(im.convert("RGBA"))
            assert bool((arr[-1, :, 3] == 255).any()), f"[{district}] Door '{pid}' must be grounded on bottom row"
        save_modern_part(im, out_dir / f"{pid}.png", check_dark0=True)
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

    smoke_tiles = _smoke_test_layered_assembly(district, prefix, mat1, mat2, out_dir, index_entries)

    families = {
        "decks": [e["id"] for e in index_entries if e["id"].startswith(f"{prefix}deck_")],
        "walls": [e["id"] for e in index_entries if e["id"].startswith(f"{prefix}wall_")],
        "windows": [e["id"] for e in index_entries if e["id"].startswith(f"{prefix}win_")],
        "doors": [e["id"] for e in index_entries if e["id"].startswith(f"{prefix}door_")],
        "awnings": [e["id"] for e in index_entries if e["id"].startswith(f"{prefix}awning_")],
        "signs": [e["id"] for e in index_entries if e["id"].startswith(f"{prefix}sign_")],
        "props": [e["id"] for e in index_entries if e["id"].startswith(f"{prefix}prop_")],
    }
    assert len(families["decks"]) == 10, f"[{district}] expected 10 9-slice deck parts"
    assert len(families["walls"]) == 14, f"[{district}] expected 14 wall parts (2 material sets)"
    assert 4 <= len(families["windows"]) <= 6, f"[{district}] expected 4..6 windows"
    assert 3 <= len(families["doors"]) <= 4, f"[{district}] expected 3..4 doors"
    assert 2 <= len(families["awnings"]) <= 3, f"[{district}] expected 2..3 awnings"
    assert 3 <= len(families["signs"]) <= 4, f"[{district}] expected 3..4 signs"
    assert 4 <= len(families["props"]) <= 5, f"[{district}] expected 4..5 props"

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

    print(
        f"[shared_cp_a:{district}] OK: {len(index_entries)} parts verified "
        f"(pv=0, av=0, #000000=0px, 1-comp, 2L smoke={smoke_tiles} tiles) -> {out_dir}"
    )
    for fam, ids in families.items():
        print(f"  - {fam}: {len(ids)}")
    return index_doc


def main() -> None:
    total = 0
    for district, prefix, mat1, mat2, builder in DISTRICT_SPECS:
        doc = build_district(district, prefix, mat1, mat2, builder)
        total += doc["count"]
    print(f"[shared_cp_a] ALL DONE: {total} total verified cyberpunk modular parts across 3 districts, 0 errors.")


if __name__ == "__main__":
    main()
