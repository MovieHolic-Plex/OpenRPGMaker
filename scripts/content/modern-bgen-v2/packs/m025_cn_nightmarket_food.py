"""Pack m025 (`m025_cn_nightmarket_food`) — 20 Distinct Chinese Dining, Hotpot, Teahouse & Night-Market Buildings.

Region: `cn` (China) · Pack Code: `m025` · Global Modern 2,000 (`modern_city`).

Generates:
  1. 6 bespoke verified 16px modular parts (`m025_*`) in:
       tiledata/modern-city/global2000/packs/m025_cn_nightmarket_food/parts/
  2. 20 distinct Chinese dining, hotpot, teahouse, dim sum & night-market buildings
     (widths 5..12, heights 5..10) compiled to true 2-layer RPG Maker tiles +
     contact sheet + manifest in:
       tiledata/modern-city/global2000/packs/m025_cn_nightmarket_food/

Strict guarantees:
  - Locked `fable-city.json` palette (pv=0, av=0, #000000=0px, pixelDiff=0)
  - >= 2 roof rows on every building and wing
  - Grounded props only on solid roof/wall cells, zero floating parts (8-conn gate)
  - Flush bottom-row `doorEvents`, zero opening overlaps

Run:
    PYTHONPATH=harness/building-gen python3 scripts/content/modern-bgen-v2/packs/m025_cn_nightmarket_food.py
"""
from __future__ import annotations

import sys
from collections import deque
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

REPO = Path(__file__).resolve().parents[4]
if str(REPO / "harness/building-gen") not in sys.path:
    sys.path.insert(0, str(REPO / "harness/building-gen"))

from building_gen.modern2000_lib import (  # noqa: E402
    PACKS_ROOT,
    TRANSPARENT,
    build_modern_pack,
    rc,
    save_modern_part,
)
from building_gen.modern_art_primitives import _fill, _set  # noqa: E402

PACK_ID = "m025_cn_nightmarket_food"
PACK_CODE = "m025"
REGION = "cn"
PACK_TITLE = "중국 객잔·훠궈·야시장 식당 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# Single-Component Sanity Gate for Bespoke Parts
# ---------------------------------------------------------------------------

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
# 6 Bespoke Chinese Dining / Night-Market Modular Parts (`m025_*`)
# ---------------------------------------------------------------------------

def make_m025_sign_hotpot_2x1() -> Image.Image:
    """32x16 Spicy Sichuan hotpot lacquer & neon signboard with yuan-yang cauldron emblem."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    mp_out = rc("maple", 0)
    rd_dk, rd_mid, rd_hi = rc("red", 1), rc("red", 3), rc("red", 4)
    or_mid, or_hi = rc("orange", 3), rc("orange", 4)
    yl_md, yl_hi, yl_top = rc("yellow", 3), rc("yellow", 4), rc("yellow", 5)
    cr_hi = rc("cream", 6)
    st_out, st_hi = rc("steel", 0), rc("steel", 5)
    ink_sh = rc("ink", 1)

    # Top mounting hangers connected directly into plaque frame
    _fill(im, 5, 1, 7, 3, st_out)
    _set(im, 5, 1, st_hi)
    _fill(im, 25, 1, 27, 3, st_out)
    _set(im, 25, 1, st_hi)

    # Ornate dark-maple outer frame + gilded border + fiery crimson face
    _fill(im, 1, 2, 31, 14, mp_out)
    _fill(im, 2, 3, 30, 13, yl_hi)
    _fill(im, 2, 3, 30, 4, yl_top)
    _fill(im, 2, 12, 30, 13, yl_md)
    _fill(im, 3, 4, 29, 12, rd_mid)
    _fill(im, 3, 4, 29, 5, rd_dk)

    # Left bubbling yuan-yang hotpot cauldron crest (x=4..11, y=5..11)
    _fill(im, 4, 5, 11, 11, mp_out)
    _fill(im, 5, 6, 10, 10, or_mid)
    # Yuan-yang twin broth split (left spicy red, right cream bone broth)
    _fill(im, 5, 7, 8, 10, rd_hi)
    _fill(im, 8, 7, 10, 10, cr_hi)
    _set(im, 6, 8, or_hi)
    _set(im, 9, 8, yl_top)
    # Rim handles & rising steam wisps connected to top rim
    _set(im, 4, 8, yl_top)
    _set(im, 10, 8, yl_top)
    _set(im, 6, 5, cr_hi)
    _set(im, 8, 5, yl_top)
    _fill(im, 5, 10, 10, 11, yl_md)  # brass pot base

    # Three bold calligraphic Chinese characters (`火 锅 坊` stroke rhythm, x=13..27)
    glyph_xs = (13, 18, 23)
    for idx, gx in enumerate(glyph_xs):
        _fill(im, gx, 6, gx + 4, 7, yl_top)
        _fill(im, gx + 1, 6, gx + 3, 11, yl_hi)
        if idx == 0:  # fire-like splayed strokes
            _set(im, gx, 8, yl_top)
            _set(im, gx + 3, 8, yl_top)
            _set(im, gx, 10, cr_hi)
            _set(im, gx + 3, 10, cr_hi)
            _set(im, gx + 1, 9, rd_mid)
        elif idx == 1:  # boxed cauldron stroke
            _fill(im, gx, 7, gx + 1, 11, yl_top)
            _fill(im, gx + 3, 7, gx + 4, 11, yl_top)
            _fill(im, gx, 10, gx + 4, 11, yl_hi)
            _set(im, gx + 2, 8, rd_mid)
        else:  # balanced character
            _fill(im, gx, 8, gx + 4, 9, yl_top)
            _set(im, gx, 10, yl_hi)
            _set(im, gx + 3, 10, yl_top)

    # Drop shadow beneath frame
    _fill(im, 2, 14, 30, 15, ink_sh)
    return im


def make_m025_sign_teahouse_2x1() -> Image.Image:
    """32x16 Classical carved darkwood & jade-teal teahouse/dim-sum plaque with teapot crest."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    dw_out, dw_md = rc("darkwood", 0), rc("darkwood", 2)
    cd_hi = rc("cedar", 5)
    t_dk, t_md, t_hi = rc("teal", 1), rc("teal", 2), rc("teal", 4)
    g_lo, g_hi = rc("rooftile", 4), rc("yellow", 5)
    cr_md, cr_hi = rc("cream", 4), rc("cream", 6)
    ink_sh = rc("ink", 1)

    # Top brass brackets connected into plaque
    _fill(im, 6, 1, 8, 3, dw_out)
    _set(im, 6, 1, g_hi)
    _fill(im, 24, 1, 26, 3, dw_out)
    _set(im, 24, 1, g_hi)

    # Carved wooden plaque housing + jade-teal recessed face
    _fill(im, 1, 2, 31, 14, dw_out)
    _fill(im, 2, 3, 30, 13, cd_hi)
    _fill(im, 2, 12, 30, 13, dw_md)
    _fill(im, 3, 4, 29, 12, t_md)
    _fill(im, 3, 4, 29, 5, t_dk)

    # Corner gilded filigree dots
    for cx, cy in ((3, 4), (28, 4), (3, 11), (28, 11)):
        _set(im, cx, cy, g_hi)

    # Left classical ceramic teapot emblem (x=4..11, y=5..11)
    _set(im, 7, 5, g_hi)             # lid finial knob
    _fill(im, 6, 6, 9, 7, cr_hi)     # teapot lid
    _fill(im, 5, 7, 10, 11, cr_md)   # round body
    _fill(im, 6, 7, 9, 10, cr_hi)    # top-left porcelain highlight
    _set(im, 4, 8, cr_hi)            # spout
    _set(im, 4, 7, t_hi)             # subtle tea steam accent
    _set(im, 10, 8, g_hi)            # curved handle
    _set(im, 10, 9, g_lo)

    # Right classical cream-gold calligraphy blocks (`茗 茶 樓`)
    for idx, gx in enumerate((13, 18, 23)):
        _fill(im, gx, 5, gx + 4, 6, g_hi)
        _fill(im, gx + 1, 5, gx + 3, 11, cr_hi)
        if idx % 2 == 0:
            _fill(im, gx, 8, gx + 4, 9, g_hi)
            _set(im, gx, 10, cr_md)
            _set(im, gx + 3, 10, cr_md)
        else:
            _fill(im, gx, 7, gx + 1, 10, cr_hi)
            _fill(im, gx + 3, 7, gx + 4, 10, cr_hi)
            _fill(im, gx, 10, gx + 4, 11, g_hi)

    _fill(im, 2, 14, 30, 15, ink_sh)
    return im


def make_m025_awning_nightmarket_2x1() -> Image.Image:
    """32x16 Festive crimson & gold striped night-market canopy with 3 integrated glowing lanterns."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    r_out, r_lo, r_md, r_hi = rc("red", 0), rc("red", 1), rc("red", 3), rc("red", 4)
    y_lo, y_md, y_hi, y_top = rc("rooftile", 4), rc("yellow", 3), rc("yellow", 4), rc("yellow", 5)
    or_hi = rc("orange", 4)
    st_out = rc("steel", 0)
    ink_sh = rc("ink", 1)

    # Wall-mount dark header rail (y=2..3)
    _fill(im, 1, 2, 31, 3, st_out)
    _fill(im, 1, 3, 31, 4, r_out)

    # 3/4 sloped festive crimson & golden striped fabric canopy (y=4..10)
    for y in range(4, 10):
        for x in range(1, 31):
            is_gold = ((x - 1) // 3) % 2 == 1
            if y == 4:
                col = y_top if is_gold else r_hi
            elif y >= 8:
                col = y_lo if is_gold else r_lo
            else:
                col = y_hi if is_gold else r_md
            _set(im, x, y, col)

    # Crisp dark outer side trim
    _fill(im, 1, 4, 2, 11, r_out)
    _fill(im, 30, 4, 31, 11, r_out)

    # Scalloped golden-crimson valance fringe (y=10..11)
    for x in range(1, 31):
        is_gold = ((x - 1) // 3) % 2 == 1
        if (x - 1) % 3 == 0:
            _set(im, x, 10, r_out)
            _set(im, x, 11, ink_sh)
        else:
            _set(im, x, 10, y_md if is_gold else r_lo)
            _set(im, x, 11, r_out)

    # Three glowing mini red silk lanterns directly attached under the valance (single 8-conn!)
    for lx in (6, 15, 24):
        _fill(im, lx - 1, 11, lx + 3, 15, r_out)
        _fill(im, lx, 11, lx + 2, 14, r_hi)
        _set(im, lx, 12, y_top)
        _set(im, lx + 1, 12, or_hi)
        _set(im, lx, 13, or_hi)
        _set(im, lx + 1, 14, y_hi)  # tiny brass bottom cap
    return im


def make_m025_door_moon_arch_2x1() -> Image.Image:
    """32x16 Traditional Chinese moon-gate / carved lacquer dining entrance with warm amber glow."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_lo, st_md, st_hi, st_top = (
        rc("stone", 0), rc("stone", 1), rc("stone", 3), rc("stone", 5), rc("stone", 6)
    )
    dw_out, dw_md = rc("darkwood", 0), rc("darkwood", 2)
    r_out, r_lo, r_md, r_hi = rc("red", 0), rc("red", 1), rc("red", 3), rc("red", 4)
    t_md = rc("teal", 3)
    y_md, y_hi, y_top = rc("yellow", 3), rc("yellow", 4), rc("yellow", 5)
    cr_md, cr_hi = rc("cream", 4), rc("cream", 6)

    # Carved painted wooden lintel + imperial jade/gold eave beam (y=0..3)
    _fill(im, 1, 0, 31, 1, dw_out)
    _fill(im, 1, 1, 31, 2, r_hi)
    _fill(im, 2, 2, 30, 3, t_md)
    for gx in range(4, 29, 4):
        _set(im, gx, 2, y_top)
    _fill(im, 1, 3, 31, 4, dw_out)

    # Flanking carved stone & crimson piers (x=2..6 and x=26..30)
    _fill(im, 2, 4, 7, 15, st_out)
    _fill(im, 3, 4, 6, 14, st_md)
    _fill(im, 3, 4, 4, 14, st_hi)
    _fill(im, 25, 4, 30, 15, st_out)
    _fill(im, 26, 4, 29, 14, st_md)
    _fill(im, 28, 4, 29, 14, st_lo)

    # Crimson moon-arch framing spandrels (x=6..26, y=4..14)
    _fill(im, 6, 4, 26, 14, r_out)
    _fill(im, 7, 4, 25, 14, r_md)
    # Circular moon-gate warm lantern-lit interior opening
    arch_rows = [
        (5, 11, 21),
        (6, 9, 23),
        (7, 8, 24),
        (8, 8, 24),
        (9, 8, 24),
        (10, 8, 24),
        (11, 9, 23),
        (12, 9, 23),
        (13, 9, 23),
    ]
    for ay, ax0, ax1 in arch_rows:
        _fill(im, ax0 - 1, ay, ax1 + 1, ay + 1, r_out)
        _fill(im, ax0, ay, ax1, ay + 1, y_md if ay < 10 else dw_md)
    # Warm glowing paper lattice doors inside the moon gate
    _fill(im, 10, 6, 22, 13, cr_md)
    _fill(im, 11, 6, 21, 9, cr_hi)
    _fill(im, 15, 5, 17, 14, r_out)  # center double-door seam
    _fill(im, 9, 9, 23, 10, r_lo)    # mid lattice rail
    # Interior warm pendant lantern glow at top of moon gate
    _fill(im, 14, 5, 18, 7, r_hi)
    _fill(im, 15, 6, 17, 7, y_top)
    # Twin brass ring pulls
    _set(im, 13, 11, y_top)
    _set(im, 18, 11, y_top)

    # Flush granite threshold doorstep (bottom row y=14..15)
    _fill(im, 1, 14, 31, 15, st_top)
    _fill(im, 1, 15, 31, 16, st_out)
    return im


def make_m025_win_steamer_2x1() -> Image.Image:
    """32x16 Street-facing xiaolongbao bamboo-steamer & roast-duck display kitchen window."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    dw_out, dw_md = rc("darkwood", 0), rc("darkwood", 2)
    r_lo, r_md, r_hi = rc("red", 1), rc("red", 3), rc("red", 4)
    cd_lo, cd_md, cd_hi = rc("cedar", 1), rc("cedar", 4), rc("cedar", 6)
    gl_hi = rc("glass", 5)
    y_lo, y_md, y_hi, y_top = rc("yellow", 2), rc("yellow", 3), rc("yellow", 4), rc("yellow", 5)
    or_md, or_hi = rc("orange", 2), rc("orange", 4)
    cr_md, cr_hi = rc("cream", 4), rc("cream", 6)
    st_lo, st_md, st_hi = rc("stone", 1), rc("stone", 3), rc("stone", 5)

    # Outer crimson-lacquered Chinese timber storefront frame (x=1..31, y=1..14)
    _fill(im, 1, 1, 31, 14, dw_out)
    _fill(im, 2, 2, 30, 13, r_md)
    _fill(im, 2, 2, 30, 3, r_hi)

    # Warm amber illuminated kitchen showcase interior (x=3..29, y=3..12)
    _fill(im, 3, 3, 29, 12, y_lo)
    _fill(im, 4, 4, 28, 11, cr_md)
    # Center timber mullion dividing steamer stall (left) and roast-duck rail (right)
    _fill(im, 15, 3, 17, 12, r_lo)
    _fill(im, 16, 3, 17, 12, dw_out)

    # Left bay (x=4..15): stacked bamboo xiaolongbao steamers + warm steam clouds
    _fill(im, 4, 10, 15, 12, st_md)  # counter ledge
    # Two bamboo steamer stacks (x=5..9 and x=10..14)
    for sx0 in (5, 10):
        _fill(im, sx0, 6, sx0 + 4, 11, dw_md)
        _fill(im, sx0, 6, sx0 + 4, 7, cd_hi)   # lid top
        _fill(im, sx0, 7, sx0 + 4, 8, cd_lo)   # tier 1 seam
        _fill(im, sx0, 8, sx0 + 4, 9, cd_md)   # tier 2 bamboo body
        _fill(im, sx0, 9, sx0 + 4, 10, cd_lo)  # tier 2 seam
        _fill(im, sx0, 10, sx0 + 4, 11, cd_md) # tier 3 base
        # Rising warm steam wisps above lid
        _set(im, sx0 + 1, 4, cr_hi)
        _set(im, sx0 + 2, 5, cr_hi)

    # Right bay (x=17..28): hanging glazed Peking/Cantonese roast ducks on brass bar
    _fill(im, 17, 4, 29, 5, y_hi)    # hanging brass rail
    for dx in (19, 24):
        _set(im, dx + 1, 5, dw_md)   # hook
        _fill(im, dx, 6, dx + 3, 10, or_md)   # lacquered roast silhouette
        _set(im, dx + 1, 6, or_hi)
        _set(im, dx + 1, 7, y_top)   # glossy caramel glaze specular
        _fill(im, dx, 9, dx + 3, 10, r_lo)    # bottom shading
    # Warm lower chopping-block counter
    _fill(im, 17, 10, 29, 12, cd_md)
    _fill(im, 17, 10, 29, 11, cd_hi)

    # Crisp glass reflection diagonals across both panes
    _set(im, 4, 4, gl_hi)
    _set(im, 18, 5, gl_hi)
    _set(im, 27, 4, gl_hi)

    # Projecting carved granite windowsill + underside shadow (y=12..15)
    _fill(im, 1, 12, 31, 13, st_hi)
    _fill(im, 1, 13, 31, 14, st_md)
    _fill(im, 2, 14, 30, 15, st_lo)
    return im


def make_m025_prop_wok_exhaust_1x1() -> Image.Image:
    """16x16 Grounded Chinese restaurant rooftop wok exhaust flue & pagoda vent cap."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    st_out, st_dk, st_lo, st_md, st_hi, st_top = (
        rc("steel", 0), rc("steel", 1), rc("steel", 2), rc("steel", 4), rc("steel", 5), rc("steel", 6)
    )
    br_out, br_md, br_hi = rc("brick", 0), rc("brick", 3), rc("brick", 5)
    w_spec = rc("white", 6)

    # Grounded brick/terracotta roof curb base (y=12..16)
    _fill(im, 2, 12, 14, 16, br_out)
    _fill(im, 3, 13, 13, 15, br_md)
    _fill(im, 3, 12, 13, 13, br_hi)

    # Vertical galvanized wok exhaust duct shaft (x=5..11, y=7..13)
    _fill(im, 5, 7, 11, 13, st_out)
    for y in range(7, 13):
        _set(im, 6, y, st_hi)
        _set(im, 7, y, w_spec)
        _set(im, 8, y, st_md)
        _set(im, 9, y, st_lo)
        _set(im, 10, y, st_dk)
    _fill(im, 6, 9, 10, 10, st_lo)  # crimped duct collar seam
    _set(im, 7, 9, st_top)

    # 3/4 flared Chinese-eave louvered stainless rain hood (x=2..14, y=3..8)
    _fill(im, 4, 3, 12, 5, st_out)
    _fill(im, 5, 3, 11, 4, st_top)
    _fill(im, 6, 3, 8, 4, w_spec)
    _fill(im, 2, 5, 14, 8, st_out)
    _fill(im, 3, 5, 13, 6, st_hi)
    _fill(im, 4, 5, 7, 6, w_spec)
    # Dark front exhaust louver slats
    _fill(im, 3, 6, 13, 7, st_dk)
    for gx in (4, 6, 8, 10, 12):
        _set(im, gx, 6, st_md)
    return im


def build_bespoke_parts() -> list[Path]:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    builders = {
        "m025_sign_hotpot_2x1": make_m025_sign_hotpot_2x1,
        "m025_sign_teahouse_2x1": make_m025_sign_teahouse_2x1,
        "m025_awning_nightmarket_2x1": make_m025_awning_nightmarket_2x1,
        "m025_door_moon_arch_2x1": make_m025_door_moon_arch_2x1,
        "m025_win_steamer_2x1": make_m025_win_steamer_2x1,
        "m025_prop_wok_exhaust_1x1": make_m025_prop_wok_exhaust_1x1,
    }
    saved: list[Path] = []
    for pid, fn in builders.items():
        im = fn()
        _check_single_component(im, pid)
        saved.append(save_modern_part(im, PARTS_DIR / f"{pid}.png", check_dark0=True))
    return saved


# ---------------------------------------------------------------------------
# Macro Recipe Helpers
# ---------------------------------------------------------------------------

def deck(prefix: str, x: int, y: int, w: int, h: int) -> dict[str, Any]:
    assert h >= 2, f"Deck must have >= 2 roof rows (got h={h})"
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
        "center": [f"{prefix}_cA", f"{prefix}_cB"],
        "e_edge": f"{prefix}_e",
        "sw": f"{prefix}_sw",
        "s": f"{prefix}_s",
        "se": f"{prefix}_se",
    }


def sloped_roof(prefix: str, x: int, y: int, w: int, rows: int = 2) -> list[dict[str, Any]]:
    assert rows >= 2, f"Sloped roof must have >= 2 roof rows (got rows={rows})"
    ops: list[dict[str, Any]] = [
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
    for ry in range(1, rows - 1):
        ops.append({
            "macro": "wall_span",
            "x": x,
            "y": y + ry,
            "w": w,
            "left": f"{prefix}_slope_l",
            "mids": [f"{prefix}_slope_mA", f"{prefix}_slope_mB"],
            "right": f"{prefix}_slope_r",
        })
    ops.append({
        "macro": "wall_span",
        "x": x,
        "y": y + rows - 1,
        "w": w,
        "left": f"{prefix}_eave_l",
        "mids": [f"{prefix}_eave_m"],
        "right": f"{prefix}_eave_r",
    })
    return ops


def wall_row(prefix: str, x: int, y: int, w: int, *, gf: bool = False) -> dict[str, Any]:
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


def wall_rows(prefix: str, x: int, y0: int, y1_excl: int, w: int, *, last_is_gf: bool = True) -> list[dict[str, Any]]:
    ops: list[dict[str, Any]] = []
    for y in range(y0, y1_excl):
        ops.append(wall_row(prefix, x, y, w, gf=(last_is_gf and y == y1_excl - 1)))
    return ops


def stamp(part: str, x: int, y: int) -> dict[str, Any]:
    return {"part": part, "x": x, "y": y}


# ---------------------------------------------------------------------------
# 20 Distinct Chinese Dining, Hotpot, Teahouse & Night-Market Buildings
# ---------------------------------------------------------------------------

def make_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Sichuan spicy hotpot multi-story restaurant (9x8)
    buildings.append({
        "id": "m025_cn_sichuan_hotpot",
        "nameKo": "사천 마라 훠궈 3층 식당",
        "nameEn": "Sichuan Spicy Hotpot Multi-Story Restaurant",
        "category": "commercial",
        "style": "cn",
        "interior": "restaurant",
        "width": 9,
        "height": 8,
        "doorEvents": [{"x": 3, "y": 7, "w": 2, "h": 1}],
        "tags": ["훠궈", "사천", "마라", "식당", "중식", "hotpot", "sichuan", "spicy", "restaurant"],
        "stamps": [
            *sloped_roof("cn_roof_crimson", 0, 0, 9, rows=3),
            *wall_rows("cn_wall_hutong", 0, 3, 8, 9),
            # 3F lattice dining rooms + hanging lanterns
            stamp("cn_win_lattice", 1, 3),
            stamp("cn_win_lattice", 3, 3),
            stamp("cn_win_lattice", 5, 3),
            stamp("cn_win_lattice", 7, 3),
            stamp("cn_prop_lanterns_2x1", 1, 4),
            stamp("m025_sign_hotpot_2x1", 3, 4),
            stamp("cn_prop_lanterns_2x1", 6, 4),
            # 2F glowing rooms + flanking vertical neon signs
            stamp("cn_sign_neon_teal_1x2", 0, 4),
            stamp("cn_sign_neon_hk_1x2", 8, 4),
            stamp("cn_win_casement_lit", 2, 5),
            stamp("cn_sign_gold_red_2x1", 4, 5),
            stamp("cn_win_casement_lit", 6, 5),
            # 1F festive awnings + grand crimson portal + steamer & glass bays
            stamp("m025_awning_nightmarket_2x1", 1, 6),
            stamp("cn_awning_red_2x1", 3, 6),
            stamp("m025_awning_nightmarket_2x1", 6, 6),
            stamp("m025_win_steamer_2x1", 1, 7),
            stamp("cn_door_crimson_2x1", 3, 7),
            stamp("cn_win_shop_2x1", 6, 7),
        ],
    })

    # 2. Peking duck heritage restaurant (10x7, stepped brick roast-oven wing)
    buildings.append({
        "id": "m025_cn_peking_duck",
        "nameKo": "북경 오리구이 노포 객잔",
        "nameEn": "Peking Duck Heritage Restaurant",
        "category": "commercial",
        "style": "cn",
        "interior": "restaurant",
        "width": 10,
        "height": 7,
        "doorEvents": [{"x": 2, "y": 6, "w": 2, "h": 1}],
        "tags": ["북경오리", "카오야", "노포", "객잔", "중식", "peking-duck", "roast-duck", "heritage"],
        "stamps": [
            # Left 2F heritage banquet hall (7x7)
            *sloped_roof("cn_roof_gold", 0, 0, 7, rows=3),
            *wall_rows("cn_wall_hutong", 0, 3, 7, 7),
            stamp("cn_win_lattice", 1, 3),
            stamp("cn_sign_gold_red_2x1", 2, 3),
            stamp("cn_win_lattice", 5, 3),
            stamp("cn_prop_lanterns_2x1", 1, 4),
            stamp("cn_prop_lanterns_2x1", 4, 4),
            stamp("cn_awning_red_2x1", 2, 5),
            stamp("cn_win_lattice", 1, 6),
            stamp("m025_door_moon_arch_2x1", 2, 6),
            stamp("cn_win_shop_2x1", 4, 6),
            # Right 1F roast-duck oven wing (3x5 at x=7..9, y=2..6)
            deck("cn_deck_tile", 7, 2, 3, 2),
            stamp("m025_prop_wok_exhaust_1x1", 8, 2),
            *wall_rows("cn_wall_hutong", 7, 4, 7, 3),
            stamp("cn_win_lattice", 8, 4),
            stamp("cn_awning_red_2x1", 7, 5),
            stamp("m025_win_steamer_2x1", 7, 6),
        ],
    })

    # 3. Crimson-lantern night-market food hall (11x7, rooftop pavilion crown + twin entrances)
    buildings.append({
        "id": "m025_cn_nightmarket_hall",
        "nameKo": "홍등 야시장 푸드홀",
        "nameEn": "Crimson-Lantern Night-Market Food Hall",
        "category": "commercial",
        "style": "cn",
        "interior": "market",
        "width": 11,
        "height": 7,
        "doorEvents": [
            {"x": 2, "y": 6, "w": 2, "h": 1},
            {"x": 7, "y": 6, "w": 2, "h": 1},
        ],
        "tags": ["야시장", "홍등", "푸드홀", "먹자골목", "night-market", "lantern", "food-hall"],
        "stamps": [
            deck("cn_deck_tile", 0, 0, 11, 2),
            stamp("m025_prop_wok_exhaust_1x1", 1, 0),
            stamp("cn_prop_pavilion_2x2", 4, 0),
            stamp("m025_prop_wok_exhaust_1x1", 9, 0),
            *wall_rows("cn_wall_tonglau", 0, 2, 7, 11),
            stamp("cn_win_arched", 1, 2),
            stamp("cn_win_arched", 3, 2),
            stamp("cn_win_arched", 5, 2),
            stamp("cn_win_arched", 7, 2),
            stamp("cn_win_arched", 9, 2),
            stamp("cn_prop_lanterns_2x1", 1, 3),
            stamp("m025_sign_hotpot_2x1", 4, 3),
            stamp("cn_sign_gold_red_2x1", 7, 3),
            stamp("cn_prop_lanterns_2x1", 2, 4),
            stamp("cn_prop_lanterns_2x1", 5, 4),
            stamp("cn_prop_lanterns_2x1", 8, 4),
            stamp("m025_awning_nightmarket_2x1", 2, 5),
            stamp("m025_awning_nightmarket_2x1", 4, 5),
            stamp("m025_awning_nightmarket_2x1", 7, 5),
            stamp("cn_prop_arcade_col_1x1", 0, 6),
            stamp("cn_win_casement_lit", 1, 6),
            stamp("cn_door_shop_2x1", 2, 6),
            stamp("m025_win_steamer_2x1", 4, 6),
            stamp("cn_win_casement_lit", 6, 6),
            stamp("cn_door_shop_2x1", 7, 6),
            stamp("cn_win_casement_lit", 9, 6),
            stamp("cn_prop_arcade_col_1x1", 10, 6),
        ],
    })

    # 4. Cantonese dim sum palace (10x8)
    buildings.append({
        "id": "m025_cn_dimsum_palace",
        "nameKo": "광둥 딤섬·얌차 주루",
        "nameEn": "Cantonese Dim Sum Palace",
        "category": "commercial",
        "style": "cn",
        "interior": "restaurant",
        "width": 10,
        "height": 8,
        "doorEvents": [{"x": 4, "y": 7, "w": 2, "h": 1}],
        "tags": ["딤섬", "얌차", "광둥", "주루", "중식당", "dim-sum", "cantonese", "yum-cha"],
        "stamps": [
            *sloped_roof("cn_roof_gold", 0, 0, 10, rows=3),
            *wall_rows("cn_wall_tonglau", 0, 3, 8, 10),
            # Upper arched dim-sum dining salons
            stamp("cn_win_arched", 1, 3),
            stamp("cn_win_arched", 3, 3),
            stamp("cn_win_arched", 6, 3),
            stamp("cn_win_arched", 8, 3),
            stamp("m025_sign_teahouse_2x1", 4, 3),
            # Mid floor signage & neon pair
            stamp("cn_sign_neon_teal_1x2", 0, 4),
            stamp("cn_sign_neon_hk_1x2", 9, 4),
            stamp("cn_win_balc", 2, 4),
            stamp("cn_sign_gold_red_2x1", 4, 4),
            stamp("cn_win_balc", 7, 4),
            stamp("cn_prop_lanterns_2x1", 1, 5),
            stamp("cn_prop_lanterns_2x1", 4, 5),
            stamp("cn_prop_lanterns_2x1", 7, 5),
            # Ground floor arcade awnings + grand crimson entry + twin steamer bays
            stamp("cn_awning_teal_2x1", 1, 6),
            stamp("cn_awning_red_2x1", 4, 6),
            stamp("cn_awning_teal_2x1", 7, 6),
            stamp("m025_win_steamer_2x1", 1, 7),
            stamp("cn_door_crimson_2x1", 4, 7),
            stamp("m025_win_steamer_2x1", 7, 7),
        ],
    })

    # 5. Hand-pulled lamian noodle shop (6x6)
    buildings.append({
        "id": "m025_cn_lamian_noodle",
        "nameKo": "란저우 수타 라멘·우육면집",
        "nameEn": "Hand-Pulled Lamian Noodle Shop",
        "category": "commercial",
        "style": "cn",
        "interior": "restaurant",
        "width": 6,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
        "tags": ["라멘", "우육면", "수타면", "국수집", "식당", "lamian", "noodle", "beef-noodle"],
        "stamps": [
            *sloped_roof("cn_roof_grey", 0, 0, 6, rows=2),
            *wall_rows("cn_wall_hutong", 0, 2, 6, 6),
            stamp("cn_win_casement_lit", 1, 2),
            stamp("cn_win_casement_lit", 4, 2),
            stamp("cn_sign_gold_red_2x1", 2, 3),
            stamp("m025_awning_nightmarket_2x1", 1, 4),
            stamp("cn_awning_teal_2x1", 3, 4),
            stamp("cn_door_shop_2x1", 1, 5),
            stamp("m025_win_steamer_2x1", 3, 5),
        ],
    })

    # 6. Xiaolongbao steamer house (7x6)
    buildings.append({
        "id": "m025_cn_xiaolongbao_house",
        "nameKo": "상하이 샤오롱바오 만두가게",
        "nameEn": "Xiaolongbao Steamer House",
        "category": "commercial",
        "style": "cn",
        "interior": "restaurant",
        "width": 7,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
        "tags": ["샤오롱바오", "만두", "소룡포", "상하이", "식당", "xiaolongbao", "dumpling", "steamer"],
        "stamps": [
            *sloped_roof("cn_roof_grey", 0, 0, 7, rows=2),
            *wall_rows("cn_wall_shikumen", 0, 2, 6, 7),
            stamp("cn_win_arched", 1, 2),
            stamp("cn_win_arched", 3, 2),
            stamp("cn_win_arched", 5, 2),
            stamp("m025_sign_teahouse_2x1", 1, 3),
            stamp("cn_prop_lanterns_2x1", 4, 3),
            stamp("cn_awning_red_2x1", 1, 4),
            stamp("cn_awning_red_2x1", 4, 4),
            stamp("cn_door_shikumen_2x1", 1, 5),
            stamp("m025_win_steamer_2x1", 4, 5),
        ],
    })

    # 7. Bubble-tea & dessert shop (6x6)
    buildings.append({
        "id": "m025_cn_bubbletea_dessert",
        "nameKo": "밀크티·타피오카 디저트숍",
        "nameEn": "Bubble-Tea & Dessert Shop",
        "category": "commercial",
        "style": "cn",
        "interior": "cafe",
        "width": 6,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
        "tags": ["밀크티", "버블티", "디저트", "카페", "bubble-tea", "boba", "dessert", "cafe"],
        "stamps": [
            deck("cn_deck_garden", 0, 0, 6, 2),
            stamp("gl_prop_skylight_2x1", 2, 0),
            *wall_rows("cn_wall_xiaoqu", 0, 2, 6, 6),
            stamp("cn_win_ribbon", 1, 2),
            stamp("cn_win_ribbon", 2, 2),
            stamp("cn_win_ribbon", 3, 2),
            stamp("cn_win_ribbon", 4, 2),
            stamp("cn_sign_neon_teal_1x2", 0, 3),
            stamp("m025_sign_teahouse_2x1", 2, 3),
            stamp("cn_awning_teal_2x1", 1, 4),
            stamp("cn_awning_teal_2x1", 3, 4),
            stamp("cn_door_shop_2x1", 1, 5),
            stamp("cn_win_shop_2x1", 3, 5),
        ],
    })

    # 8. Traditional gongfu teahouse (8x7, stepped side tea-garden annex)
    buildings.append({
        "id": "m025_cn_gongfu_teahouse",
        "nameKo": "전통 공푸 찻집·다루",
        "nameEn": "Traditional Gongfu Teahouse",
        "category": "commercial",
        "style": "cn",
        "interior": "cafe",
        "width": 8,
        "height": 7,
        "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}],
        "tags": ["찻집", "다루", "공푸차", "보이차", "전통카페", "teahouse", "gongfu-tea", "tea"],
        "stamps": [
            # Left 2F traditional teahouse (5x7)
            *sloped_roof("cn_roof_grey", 0, 0, 5, rows=3),
            *wall_rows("cn_wall_hutong", 0, 3, 7, 5),
            stamp("cn_win_lattice", 1, 3),
            stamp("cn_win_lattice", 3, 3),
            stamp("m025_sign_teahouse_2x1", 1, 4),
            stamp("cn_prop_lanterns_2x1", 1, 5),
            stamp("m025_door_moon_arch_2x1", 1, 6),
            stamp("cn_win_lattice", 3, 6),
            # Right 1F tea-garden pavilion terrace wing (3x5 at x=5..7, y=2..6)
            deck("cn_deck_garden", 5, 2, 3, 2),
            *wall_rows("cn_wall_hutong", 5, 4, 7, 3),
            stamp("cn_win_lattice", 6, 4),
            stamp("cn_awning_teal_2x1", 5, 5),
            stamp("cn_win_shop_2x1", 5, 6),
        ],
    })

    # 9. Skewer & BBQ late-night tavern (7x6)
    buildings.append({
        "id": "m025_cn_skewer_bbq_tavern",
        "nameKo": "양꼬치·마라 숯불 야식 주점",
        "nameEn": "Skewer & BBQ Late-Night Tavern",
        "category": "commercial",
        "style": "cn",
        "interior": "pub",
        "width": 7,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
        "tags": ["양꼬치", "꼬치구이", "야식", "주점", "마라", "skewer", "bbq", "tavern", "chuanr"],
        "stamps": [
            deck("cn_deck_conc", 0, 0, 7, 2),
            stamp("m025_prop_wok_exhaust_1x1", 1, 0),
            stamp("cn_prop_hvac", 5, 0),
            *wall_rows("cn_wall_shikumen", 0, 2, 6, 7),
            stamp("cn_win_casement_lit", 1, 2),
            stamp("cn_win_casement_lit", 3, 2),
            stamp("cn_win_casement_lit", 5, 2),
            stamp("m025_sign_hotpot_2x1", 1, 3),
            stamp("cn_prop_lanterns_2x1", 4, 3),
            stamp("cn_sign_neon_hk_1x2", 6, 2),
            stamp("m025_awning_nightmarket_2x1", 1, 4),
            stamp("m025_awning_nightmarket_2x1", 4, 4),
            stamp("cn_door_shop_2x1", 1, 5),
            stamp("cn_win_shop_2x1", 4, 5),
        ],
    })

    # 10. Modern fusion Chinese bistro (8x7)
    buildings.append({
        "id": "m025_cn_modern_fusion_bistro",
        "nameKo": "모던 중식 퓨전 비스트로",
        "nameEn": "Modern Fusion Chinese Bistro",
        "category": "commercial",
        "style": "cn",
        "interior": "restaurant",
        "width": 8,
        "height": 7,
        "doorEvents": [{"x": 3, "y": 6, "w": 2, "h": 1}],
        "tags": ["퓨전중식", "비스트로", "모던식당", "다이닝", "fusion", "bistro", "modern-chinese"],
        "stamps": [
            deck("cn_deck_garden", 0, 0, 8, 2),
            stamp("gl_prop_skylight_2x1", 2, 0),
            stamp("cn_prop_hvac", 6, 0),
            *wall_rows("cn_wall_glass", 0, 2, 7, 8),
            stamp("cn_win_ribbon", 1, 2),
            stamp("cn_win_ribbon", 2, 2),
            stamp("cn_win_ribbon", 3, 2),
            stamp("cn_win_ribbon", 4, 2),
            stamp("cn_win_ribbon", 5, 2),
            stamp("cn_win_ribbon", 6, 2),
            stamp("m025_sign_teahouse_2x1", 1, 3),
            stamp("cn_sign_gold_red_2x1", 5, 3),
            stamp("cn_win_ribbon", 1, 4),
            stamp("cn_win_ribbon", 2, 4),
            stamp("cn_win_ribbon", 5, 4),
            stamp("cn_win_ribbon", 6, 4),
            stamp("cn_prop_lanterns_2x1", 3, 4),
            stamp("cn_awning_teal_2x1", 1, 5),
            stamp("cn_awning_red_2x1", 3, 5),
            stamp("cn_awning_teal_2x1", 5, 5),
            stamp("cn_win_shop_2x1", 1, 6),
            stamp("cn_door_shop_2x1", 3, 6),
            stamp("cn_win_shop_2x1", 5, 6),
        ],
    })

    # 11. Sichuan opera tea theater (10x9)
    buildings.append({
        "id": "m025_cn_opera_tea_theater",
        "nameKo": "쓰촨 변검·경극 다관 극장",
        "nameEn": "Sichuan Opera Tea Theater",
        "category": "culture",
        "style": "cn",
        "interior": "theater",
        "width": 10,
        "height": 9,
        "doorEvents": [
            {"x": 1, "y": 8, "w": 2, "h": 1},
            {"x": 4, "y": 8, "w": 2, "h": 1},
        ],
        "tags": ["경극", "변검", "다관", "극장", "공연장", "sichuan-opera", "tea-theater", "opera"],
        "stamps": [
            *sloped_roof("cn_roof_crimson", 0, 0, 10, rows=3),
            *wall_rows("cn_wall_hutong", 0, 3, 9, 10),
            # 3F opera gallery windows + imperial plaque
            stamp("cn_win_lattice", 1, 3),
            stamp("cn_win_lattice", 3, 3),
            stamp("cn_sign_gold_red_2x1", 4, 3),
            stamp("cn_win_lattice", 6, 3),
            stamp("cn_win_lattice", 8, 3),
            # Lantern band across 3F eaves
            stamp("cn_prop_lanterns_2x1", 1, 4),
            stamp("cn_prop_lanterns_2x1", 4, 4),
            stamp("cn_prop_lanterns_2x1", 7, 4),
            # 2F arched balcony boxes + flanking neon banners
            stamp("cn_sign_neon_teal_1x2", 0, 5),
            stamp("cn_sign_neon_hk_1x2", 9, 5),
            stamp("cn_win_arched", 2, 5),
            stamp("m025_sign_teahouse_2x1", 4, 5),
            stamp("cn_win_arched", 7, 5),
            stamp("cn_win_lattice", 2, 6),
            stamp("cn_prop_lanterns_2x1", 4, 6),
            stamp("cn_win_lattice", 7, 6),
            # 1F grand theater entrance + ticket arch + showcase
            stamp("cn_awning_red_2x1", 1, 7),
            stamp("m025_awning_nightmarket_2x1", 4, 7),
            stamp("cn_awning_red_2x1", 7, 7),
            stamp("cn_door_shikumen_2x1", 1, 8),
            stamp("cn_door_crimson_2x1", 4, 8),
            stamp("cn_win_shop_2x1", 7, 8),
        ],
    })

    # 12. Sweet-bun baozi corner shop (5x5)
    buildings.append({
        "id": "m025_cn_baozi_corner",
        "nameKo": "아침 찐빵·바오즈 코너점",
        "nameEn": "Sweet-Bun Baozi Corner Shop",
        "category": "commercial",
        "style": "cn",
        "interior": "shop",
        "width": 5,
        "height": 5,
        "doorEvents": [{"x": 1, "y": 4, "w": 1, "h": 1}],
        "tags": ["바오즈", "찐빵", "만두", "아침", "코너점", "baozi", "steamed-bun", "snack"],
        "stamps": [
            *sloped_roof("cn_roof_grey", 0, 0, 5, rows=2),
            *wall_rows("cn_wall_hutong", 0, 2, 5, 5),
            stamp("cn_prop_lanterns_2x1", 1, 2),
            stamp("cn_win_lattice", 3, 2),
            stamp("m025_awning_nightmarket_2x1", 1, 3),
            stamp("cn_door_apt_1x1", 1, 4),
            stamp("m025_win_steamer_2x1", 2, 4),
        ],
    })

    # 13. Seafood banquet restaurant (11x8, rooftop pavilion + solar + twin neon)
    buildings.append({
        "id": "m025_cn_seafood_banquet",
        "nameKo": "해산물 연회·대배당 주루",
        "nameEn": "Seafood Banquet Restaurant",
        "category": "commercial",
        "style": "cn",
        "interior": "restaurant",
        "width": 11,
        "height": 8,
        "doorEvents": [
            {"x": 4, "y": 7, "w": 2, "h": 1},
            {"x": 8, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["해산물", "연회", "대배당", "홍콩", "주루", "seafood", "banquet", "dai-pai-dong"],
        "stamps": [
            deck("cn_deck_conc", 0, 0, 11, 2),
            stamp("cn_prop_pavilion_2x2", 1, 0),
            stamp("m025_prop_wok_exhaust_1x1", 5, 0),
            stamp("cn_prop_solar_2x1", 7, 0),
            stamp("cn_prop_tank", 9, 0),
            *wall_rows("cn_wall_xiaoqu", 0, 2, 8, 11),
            # 3F banquet cages / windows
            stamp("cn_win_balc", 1, 2),
            stamp("cn_win_balc", 3, 2),
            stamp("cn_win_balc", 5, 2),
            stamp("cn_win_balc", 7, 2),
            stamp("cn_win_balc", 9, 2),
            # Huge twin facade plaques + HK neon vertical towers
            stamp("cn_sign_neon_teal_1x2", 0, 3),
            stamp("cn_sign_neon_hk_1x2", 10, 3),
            stamp("cn_sign_gold_red_2x1", 2, 3),
            stamp("m025_sign_hotpot_2x1", 7, 3),
            stamp("cn_win_casement_lit", 2, 4),
            stamp("cn_win_casement_lit", 4, 4),
            stamp("cn_win_casement_lit", 6, 4),
            stamp("cn_win_casement_lit", 8, 4),
            stamp("cn_prop_lanterns_2x1", 4, 5),
            stamp("cn_awning_teal_2x1", 1, 6),
            stamp("cn_awning_red_2x1", 4, 6),
            stamp("cn_awning_teal_2x1", 8, 6),
            stamp("cn_win_shop_2x1", 1, 7),
            stamp("cn_door_crimson_2x1", 4, 7),
            stamp("cn_door_shop_2x1", 8, 7),
        ],
    })

    # 14. Tofu & soy-milk breakfast diner (6x5)
    buildings.append({
        "id": "m025_cn_tofu_breakfast",
        "nameKo": "두유·요우티아오 아침식당",
        "nameEn": "Tofu & Soy-Milk Breakfast Diner",
        "category": "commercial",
        "style": "cn",
        "interior": "restaurant",
        "width": 6,
        "height": 5,
        "doorEvents": [{"x": 1, "y": 4, "w": 2, "h": 1}],
        "tags": ["두유", "두부", "요우티아오", "아침식당", "tofu", "soy-milk", "breakfast", "diner"],
        "stamps": [
            deck("cn_deck_tile", 0, 0, 6, 2),
            stamp("cn_prop_solar_2x1", 1, 0),
            stamp("m025_prop_wok_exhaust_1x1", 4, 0),
            *wall_rows("cn_wall_tonglau", 0, 2, 5, 6),
            stamp("cn_win_casement_lit", 1, 2),
            stamp("cn_sign_gold_red_2x1", 2, 2),
            stamp("cn_win_casement_lit", 4, 2),
            stamp("cn_awning_teal_2x1", 1, 3),
            stamp("cn_awning_teal_2x1", 3, 3),
            stamp("cn_door_shop_2x1", 1, 4),
            stamp("m025_win_steamer_2x1", 3, 4),
        ],
    })

    # 15. Lantern-draped alley izakaya-bar (6x7)
    buildings.append({
        "id": "m025_cn_lantern_alley_bar",
        "nameKo": "홍등 골목 심야 주점",
        "nameEn": "Lantern-Draped Alley Izakaya-Bar",
        "category": "commercial",
        "style": "cn",
        "interior": "pub",
        "width": 6,
        "height": 7,
        "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}],
        "tags": ["홍등", "골목주점", "심야바", "객잔바", "alley-bar", "lantern", "izakaya", "pub"],
        "stamps": [
            *sloped_roof("cn_roof_crimson", 0, 0, 6, rows=2),
            *wall_rows("cn_wall_shikumen", 0, 2, 7, 6),
            stamp("cn_win_casement_lit", 1, 2),
            stamp("cn_win_casement_lit", 4, 2),
            stamp("cn_prop_lanterns_2x1", 2, 3),
            stamp("cn_sign_neon_hk_1x2", 5, 3),
            stamp("m025_sign_hotpot_2x1", 1, 4),
            stamp("m025_awning_nightmarket_2x1", 1, 5),
            stamp("cn_prop_lanterns_2x1", 3, 5),
            stamp("m025_door_moon_arch_2x1", 1, 6),
            stamp("cn_win_lattice", 4, 6),
        ],
    })

    # 16. Spice & tea merchant shop (7x6)
    buildings.append({
        "id": "m025_cn_spice_tea_merchant",
        "nameKo": "차엽·향신료 전문 상회",
        "nameEn": "Spice & Tea Merchant Shop",
        "category": "commercial",
        "style": "cn",
        "interior": "shop",
        "width": 7,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
        "tags": ["향신료", "차엽", "화자오", "팔각", "상회", "spice", "tea-merchant", "shop"],
        "stamps": [
            *sloped_roof("cn_roof_grey", 0, 0, 7, rows=2),
            *wall_rows("cn_wall_shikumen", 0, 2, 6, 7),
            stamp("cn_win_lattice", 1, 2),
            stamp("cn_win_lattice", 3, 2),
            stamp("cn_win_lattice", 5, 2),
            stamp("m025_sign_teahouse_2x1", 2, 3),
            stamp("cn_awning_teal_2x1", 1, 4),
            stamp("cn_awning_teal_2x1", 4, 4),
            stamp("cn_door_shikumen_2x1", 1, 5),
            stamp("cn_win_shop_2x1", 4, 5),
        ],
    })

    # 17. Pastry & mooncake bakery (7x6)
    buildings.append({
        "id": "m025_cn_mooncake_bakery",
        "nameKo": "월병·중화 과자점",
        "nameEn": "Pastry & Mooncake Bakery",
        "category": "commercial",
        "style": "cn",
        "interior": "bakery",
        "width": 7,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
        "tags": ["월병", "과자점", "에그타르트", "베이커리", "mooncake", "pastry", "bakery"],
        "stamps": [
            *sloped_roof("cn_roof_gold", 0, 0, 7, rows=2),
            *wall_rows("cn_wall_tonglau", 0, 2, 6, 7),
            stamp("cn_win_arched", 1, 2),
            stamp("cn_win_arched", 3, 2),
            stamp("cn_win_arched", 5, 2),
            stamp("cn_sign_gold_red_2x1", 1, 3),
            stamp("cn_prop_lanterns_2x1", 4, 3),
            stamp("cn_awning_red_2x1", 1, 4),
            stamp("cn_awning_red_2x1", 4, 4),
            stamp("cn_door_shop_2x1", 1, 5),
            stamp("m025_win_steamer_2x1", 4, 5),
        ],
    })

    # 18. Corner street-food stall arcade (12x6, wide 3-bay qilou arcade)
    buildings.append({
        "id": "m025_cn_streetfood_arcade",
        "nameKo": "야시장 포장마차 아케이드",
        "nameEn": "Corner Street-Food Stall Arcade",
        "category": "commercial",
        "style": "cn",
        "interior": "market",
        "width": 12,
        "height": 6,
        "doorEvents": [
            {"x": 1, "y": 5, "w": 2, "h": 1},
            {"x": 9, "y": 5, "w": 2, "h": 1},
        ],
        "tags": ["포장마차", "아케이드", "기루", "야시장", "길거리음식", "street-food", "arcade", "qilou"],
        "stamps": [
            deck("cn_deck_conc", 0, 0, 12, 2),
            stamp("m025_prop_wok_exhaust_1x1", 2, 0),
            stamp("cn_prop_hvac", 5, 0),
            stamp("cn_prop_solar_2x1", 7, 0),
            stamp("m025_prop_wok_exhaust_1x1", 10, 0),
            *wall_rows("cn_wall_tonglau", 0, 2, 6, 12),
            stamp("cn_win_balc", 1, 2),
            stamp("cn_win_balc", 3, 2),
            stamp("cn_win_balc", 6, 2),
            stamp("cn_win_balc", 8, 2),
            stamp("cn_win_balc", 10, 2),
            stamp("m025_sign_hotpot_2x1", 1, 3),
            stamp("cn_sign_gold_red_2x1", 5, 3),
            stamp("m025_sign_teahouse_2x1", 9, 3),
            stamp("m025_awning_nightmarket_2x1", 1, 4),
            stamp("m025_awning_nightmarket_2x1", 5, 4),
            stamp("m025_awning_nightmarket_2x1", 9, 4),
            # Ground-floor colonnade bays
            stamp("cn_prop_arcade_col_1x1", 0, 5),
            stamp("cn_door_shutter_2x1", 1, 5),
            stamp("cn_win_casement_lit", 3, 5),
            stamp("cn_prop_arcade_col_1x1", 4, 5),
            stamp("m025_win_steamer_2x1", 5, 5),
            stamp("cn_win_casement_lit", 7, 5),
            stamp("cn_prop_arcade_col_1x1", 8, 5),
            stamp("cn_door_shop_2x1", 9, 5),
            stamp("cn_prop_arcade_col_1x1", 11, 5),
        ],
    })

    # 19. 3F banquet pavilion restaurant (10x9, two-tier pagoda pavilion silhouette)
    buildings.append({
        "id": "m025_cn_banquet_pavilion_3f",
        "nameKo": "3층 중화 연회 누각 식당",
        "nameEn": "3F Banquet Pavilion Restaurant",
        "category": "commercial",
        "style": "cn",
        "interior": "restaurant",
        "width": 10,
        "height": 9,
        "doorEvents": [{"x": 4, "y": 8, "w": 2, "h": 1}],
        "tags": ["누각", "연회장", "3층식당", "중화요리", "객잔", "pavilion", "banquet", "3f-restaurant"],
        "stamps": [
            # Upper 3F golden-roofed banquet pavilion tower (6x5 at x=2..7, y=0..4; wall seats into lower eave)
            *sloped_roof("cn_roof_gold", 2, 0, 6, rows=2),
            *wall_rows("cn_wall_hutong", 2, 2, 5, 6, last_is_gf=False),
            stamp("cn_win_lattice", 3, 2),
            stamp("cn_sign_gold_red_2x1", 4, 2),
            stamp("cn_win_lattice", 6, 2),
            stamp("cn_prop_lanterns_2x1", 4, 3),
            # Lower broad 2F-1F crimson-eave banquet hall podium (10x5 at x=0..9, y=4..8)
            *sloped_roof("cn_roof_crimson", 0, 4, 10, rows=2),
            *wall_rows("cn_wall_hutong", 0, 6, 9, 10),
            stamp("cn_win_lattice", 1, 6),
            stamp("cn_win_lattice", 3, 6),
            stamp("m025_sign_hotpot_2x1", 4, 6),
            stamp("cn_win_lattice", 6, 6),
            stamp("cn_win_lattice", 8, 6),
            stamp("cn_prop_lanterns_2x1", 1, 7),
            stamp("m025_awning_nightmarket_2x1", 4, 7),
            stamp("cn_prop_lanterns_2x1", 7, 7),
            stamp("m025_win_steamer_2x1", 1, 8),
            stamp("cn_door_crimson_2x1", 4, 8),
            stamp("m025_win_steamer_2x1", 7, 8),
        ],
    })

    # 20. Grand crimson-eave culinary hall (12x10, flagship symmetrical 3-wing landmark)
    buildings.append({
        "id": "m025_cn_grand_culinary_hall",
        "nameKo": "대형 주홍 처마 미식전당",
        "nameEn": "Grand Crimson-Eave Culinary Hall",
        "category": "commercial",
        "style": "cn",
        "interior": "restaurant",
        "width": 12,
        "height": 10,
        "doorEvents": [{"x": 5, "y": 9, "w": 2, "h": 1}],
        "tags": ["미식전당", "주홍처마", "대형식당", "중화객잔", "랜드마크", "culinary-hall", "crimson-eave", "landmark"],
        "stamps": [
            # Central 3F crimson-roofed main culinary hall (6x10 at x=3..8, y=0..9)
            *sloped_roof("cn_roof_crimson", 3, 0, 6, rows=3),
            *wall_rows("cn_wall_hutong", 3, 3, 10, 6),
            stamp("cn_win_lattice", 4, 3),
            stamp("cn_sign_gold_red_2x1", 5, 3),
            stamp("cn_win_lattice", 7, 3),
            stamp("cn_prop_lanterns_2x1", 5, 4),
            stamp("cn_win_arched", 4, 5),
            stamp("m025_sign_hotpot_2x1", 5, 5),
            stamp("cn_win_arched", 7, 5),
            stamp("cn_win_lattice", 4, 6),
            stamp("m025_sign_teahouse_2x1", 5, 6),
            stamp("cn_win_lattice", 7, 6),
            stamp("cn_prop_lanterns_2x1", 4, 7),
            stamp("cn_prop_lanterns_2x1", 6, 7),
            stamp("m025_awning_nightmarket_2x1", 4, 8),
            stamp("m025_awning_nightmarket_2x1", 6, 8),
            stamp("cn_prop_arcade_col_1x1", 3, 9),
            stamp("cn_win_lattice", 4, 9),
            stamp("cn_door_crimson_2x1", 5, 9),
            stamp("cn_win_lattice", 7, 9),
            stamp("cn_prop_arcade_col_1x1", 8, 9),
            # Left 2F golden-eave dining wing (3x7 at x=0..2, y=3..9)
            *sloped_roof("cn_roof_gold", 0, 3, 3, rows=2),
            *wall_rows("cn_wall_hutong", 0, 5, 10, 3),
            stamp("cn_win_lattice", 1, 5),
            stamp("cn_sign_neon_teal_1x2", 0, 6),
            stamp("cn_win_casement_lit", 1, 7),
            stamp("cn_awning_red_2x1", 1, 8),
            stamp("m025_win_steamer_2x1", 1, 9),
            # Right 2F golden-eave dining wing (3x7 at x=9..11, y=3..9)
            *sloped_roof("cn_roof_gold", 9, 3, 3, rows=2),
            *wall_rows("cn_wall_hutong", 9, 5, 10, 3),
            stamp("cn_win_lattice", 10, 5),
            stamp("cn_sign_neon_hk_1x2", 11, 6),
            stamp("cn_win_casement_lit", 10, 7),
            stamp("cn_awning_red_2x1", 9, 8),
            stamp("m025_win_steamer_2x1", 9, 9),
        ],
    })

    return buildings


def main() -> None:
    saved = build_bespoke_parts()
    print(f"[{PACK_ID}] saved {len(saved)} bespoke parts in {PARTS_DIR}")
    buildings = make_buildings()
    build_modern_pack(PACK_ID, PACK_CODE, REGION, PACK_TITLE, buildings)


if __name__ == "__main__":
    main()
