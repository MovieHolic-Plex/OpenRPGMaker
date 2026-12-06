"""Pack `m033_us_diner_roadside` — American Roadside Diners, Motels & Route-66 Stops (20 Buildings).

Authors 6 bespoke signature hero parts (`m033_*`) into
`tiledata/modern-city/global2000/packs/m033_us_diner_roadside/parts/` and compiles
20 distinct 3/4 top-down American roadside diners, motels, gas stations & Route-66
stops (widths 5..14, heights 5..10) into
`tiledata/modern-city/global2000/packs/m033_us_diner_roadside/`.

Strict guarantees:
- Locked `fable-city.json` palette (pv=0, av=0, #000000=0px, single 8-connected bespoke parts).
- Genuine 3/4 top-down roof depth (>= 2 roof rows on every building and wing).
- Grounded rooftop equipment strictly placed on solid roof deck/wall cells (8-connected gate).
- Zero overlapping windows/doors and flush bottom-row `doorEvents`.

Run:
    PYTHONPATH=harness/building-gen python3 scripts/content/modern-bgen-v2/packs/m033_us_diner_roadside.py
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

PACK_ID = "m033_us_diner_roadside"
PACK_CODE = "m033"
REGION = "us"
PACK_TITLE = "미국 다이너·모텔·로드사이드 20종"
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
# 6 Bespoke Signature Hero Parts (`m033_*`)
# ---------------------------------------------------------------------------

def _make_m033_sign_route66_neon_2x1() -> Image.Image:
    """32x16 Iconic Route-66 highway shield & Googie boomerang neon rooftop/fascia sign."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_lo, st_mid, st_hi = rc("steel", 0), rc("steel", 2), rc("steel", 4), rc("white", 6)
    tl_out, tl_mid, tl_hi = rc("teal", 0), rc("teal", 3), rc("teal", 5)
    rd_out, rd_mid, rd_hi = rc("red", 0), rc("red", 3), rc("red", 4)
    cr_mid, cr_hi = rc("cream", 4), rc("cream", 6)
    yw_hi, or_hi = rc("yellow", 5), rc("orange", 4)
    ink_dk = rc("ink", 1)

    # Grounded steel mounting rail & twin support struts (y=12..15)
    _fill(im, 5, 14, 27, 16, st_out)
    _fill(im, 6, 14, 26, 15, st_mid)
    _fill(im, 7, 11, 9, 15, st_out)
    _fill(im, 8, 11, 9, 14, st_hi)
    _fill(im, 23, 11, 25, 15, st_out)
    _fill(im, 23, 11, 24, 14, st_lo)

    # Googie turquoise boomerang wing backing (x=1..31, y=4..12)
    _fill(im, 1, 5, 31, 12, tl_out)
    _fill(im, 2, 6, 30, 11, tl_mid)
    _fill(im, 2, 6, 30, 7, tl_hi)
    # Tapered boomerang arrow tips on left/right
    _fill(im, 0, 7, 3, 10, st_out)
    _fill(im, 1, 7, 3, 9, rd_hi)
    _fill(im, 29, 7, 32, 10, st_out)
    _fill(im, 29, 7, 31, 9, rd_hi)
    # Neon red accent speed-bars flanking shield
    _fill(im, 4, 8, 11, 10, rd_mid)
    _fill(im, 4, 8, 11, 9, rd_hi)
    _fill(im, 21, 8, 28, 10, rd_mid)
    _fill(im, 21, 8, 28, 9, rd_hi)
    # Chasing neon bulbs along top & bottom edges
    for bx in (4, 7, 24, 27):
        _set(im, bx, 6, yw_hi)
        _set(im, bx, 10, or_hi)

    # Central US Route-66 highway shield medallion (x=11..21, y=1..13)
    _fill(im, 11, 2, 21, 12, st_out)
    _fill(im, 12, 1, 20, 13, st_out)
    _fill(im, 12, 2, 20, 11, cr_hi)
    _fill(im, 13, 11, 19, 12, cr_mid)
    # Top shield crown notch & header bar
    _fill(im, 12, 2, 20, 4, rd_out)
    _fill(im, 13, 2, 19, 3, rd_hi)
    # Crisp "66" pixel numeral cadence inside cream shield
    for sx in (13, 17):
        _fill(im, sx, 5, sx + 2, 10, ink_dk)
        _set(im, sx + 1, 6, cr_hi)
        _set(im, sx, 8, ink_dk)
        _set(im, sx + 1, 8, cr_hi)
    # Top chrome starburst finial above shield
    _fill(im, 15, 0, 17, 2, yw_hi)
    _set(im, 14, 1, st_hi)
    _set(im, 17, 1, st_hi)
    return im


def _make_m033_prop_gas_pump_1x1() -> Image.Image:
    """16x16 Classic 1950s red-and-cream Americana gas pump with illuminated top globe."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    st_out, st_lo, st_mid, st_hi = rc("steel", 0), rc("steel", 2), rc("steel", 4), rc("white", 6)
    rd_out, rd_dk, rd_mid, rd_hi = rc("red", 0), rc("red", 1), rc("red", 3), rc("red", 4)
    cr_mid, cr_hi = rc("cream", 4), rc("cream", 6)
    yw_hi, gl_dk = rc("yellow", 5), rc("glass", 2)
    c_hi, c_lo = rc("concrete", 5), rc("concrete", 1)

    # Illuminated circular top brand globe (x=5..11, y=0..4)
    _fill(im, 6, 0, 10, 4, rd_out)
    _fill(im, 5, 1, 11, 4, rd_out)
    _fill(im, 6, 1, 10, 3, cr_hi)
    _fill(im, 7, 1, 9, 3, yw_hi)
    _set(im, 8, 2, rd_hi)

    # Rounded retro steel pump body (x=4..12, y=4..14)
    _fill(im, 4, 4, 12, 14, rd_out)
    _fill(im, 5, 4, 11, 14, rd_mid)
    _fill(im, 5, 4, 7, 13, rd_hi)   # top-left sunlight bevel
    _fill(im, 10, 5, 11, 13, rd_dk)  # right shade

    # Chrome bezel & cream price/gallon dial window (x=5..11, y=5..9)
    _fill(im, 5, 5, 11, 9, st_hi)
    _fill(im, 6, 6, 10, 8, cr_hi)
    _set(im, 7, 6, gl_dk)
    _set(im, 9, 6, gl_dk)
    _fill(im, 6, 7, 10, 8, cr_mid)

    # Center chrome trim strip & emblem badge (y=9..13)
    _fill(im, 5, 9, 11, 10, st_hi)
    _fill(im, 7, 11, 9, 13, cr_hi)
    _set(im, 8, 11, rd_hi)

    # Rubber nozzle & fuel hose loop attached on right side (x=11..14, y=6..13)
    _fill(im, 11, 6, 14, 8, st_out)
    _set(im, 12, 6, st_hi)  # silver nozzle trigger
    _fill(im, 13, 8, 14, 13, st_out)
    _fill(im, 12, 12, 14, 13, st_lo)
    _fill(im, 11, 12, 13, 14, st_out)

    # Grounded concrete pump island curb flush at bottom (y=14..15)
    _fill(im, 2, 14, 14, 15, c_hi)
    _fill(im, 2, 15, 14, 16, c_lo)
    _fill(im, 4, 14, 12, 15, st_mid)
    return im


def _make_m033_prop_motel_balcony_2x1() -> Image.Image:
    """32x16 Exterior 2F motel walkway slab & painted turquoise/white steel balustrade."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_mid, st_hi = rc("steel", 0), rc("steel", 3), rc("white", 6)
    tl_out, tl_mid, tl_hi = rc("teal", 0), rc("teal", 3), rc("teal", 5)
    c_hi, c_mid, c_lo, c_out = rc("concrete", 6), rc("concrete", 4), rc("concrete", 2), rc("concrete", 0)
    yw_hi, or_hi = rc("yellow", 5), rc("orange", 4)

    # Top horizontal handrail (y=7..8) leaving upper y=0..6 open for 2F motel windows
    _fill(im, 0, 7, 32, 8, tl_out)
    _fill(im, 0, 8, 32, 9, tl_hi)

    # Vertical steel pickets & diagonal mid-century X-brace motif (y=8..13)
    for px in range(1, 32, 3):
        _fill(im, px, 8, px + 1, 13, st_out)
        if px + 1 < 32:
            _set(im, px + 1, 9, st_hi)
    # Turquoise mid-rail accent band
    _fill(im, 0, 11, 32, 12, tl_mid)
    _fill(im, 0, 12, 32, 13, tl_out)

    # Twin balcony corner posts with tiny glowing warm motel walkway sconces (x=1..3 & x=29..31)
    for lx in (1, 29):
        _fill(im, lx, 4, lx + 2, 13, st_out)
        _fill(im, lx, 5, lx + 1, 12, st_hi)
        _set(im, lx + 1, 5, yw_hi)
        _set(im, lx + 1, 6, or_hi)

    # Projecting concrete 2F corridor floor slab & underside fascia drop shadow (y=13..15)
    _fill(im, 0, 13, 32, 14, c_hi)
    _fill(im, 0, 14, 32, 15, c_mid)
    _fill(im, 0, 15, 32, 16, c_out)
    # Subtle structural beam brackets under slab
    for bx in (4, 15, 26):
        _fill(im, bx, 14, bx + 2, 16, c_lo)
    return im


def _make_m033_win_drive_thru_2x1() -> Image.Image:
    """32x16 Retro stainless-steel drive-thru & diner service counter window with menu glow."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_lo, st_mid, st_hi = rc("steel", 0), rc("steel", 2), rc("steel", 4), rc("white", 6)
    rd_out, rd_mid, rd_hi = rc("red", 0), rc("red", 3), rc("red", 4)
    gl_dk, gl_mid, gl_hi, gl_sp = rc("glass", 1), rc("glass", 3), rc("glass", 5), rc("glass", 6)
    yw_lo, yw_mid, yw_hi = rc("yellow", 2), rc("yellow", 4), rc("yellow", 5)
    cr_hi = rc("cream", 6)

    # Red-and-white striped stainless mini-visor canopy across top (y=0..3)
    _fill(im, 1, 0, 31, 1, st_out)
    for x in range(1, 31):
        stripe_hi = rd_hi if ((x - 1) // 3) % 2 == 0 else st_hi
        stripe_lo = rd_mid if ((x - 1) // 3) % 2 == 0 else rc("coolwhite", 3)
        _set(im, x, 1, stripe_hi)
        _set(im, x, 2, stripe_lo)
    _fill(im, 1, 3, 31, 4, st_out)

    # Stainless outer service window frame (x=2..30, y=3..13)
    _fill(im, 2, 3, 30, 13, st_out)
    _fill(im, 3, 4, 29, 12, st_mid)
    _fill(im, 3, 4, 4, 12, st_hi)
    _fill(im, 28, 4, 29, 12, st_lo)

    # Left warm illuminated order pickup opening (x=4..18, y=4..12)
    _fill(im, 4, 4, 18, 12, yw_lo)
    _fill(im, 5, 5, 17, 11, yw_mid)
    # Hanging fluorescent kitchen light bar + backlit menu board
    _fill(im, 6, 5, 16, 6, cr_hi)
    _fill(im, 7, 7, 12, 9, rd_mid)  # retro red menu board inside
    _fill(im, 8, 7, 11, 8, yw_hi)
    # Milkshake/soda cup silhouette on pass-through counter
    _fill(im, 14, 9, 16, 11, cr_hi)
    _set(im, 15, 8, rd_hi)

    # Right sliding chrome glass pane (x=18..28, y=4..12)
    _fill(im, 18, 4, 19, 12, st_hi)
    _fill(im, 19, 4, 28, 12, gl_mid)
    _fill(im, 19, 4, 28, 6, gl_dk)
    _set(im, 21, 6, gl_sp)
    _set(im, 22, 7, gl_hi)
    _set(im, 25, 8, gl_hi)
    _fill(im, 19, 9, 28, 10, rd_mid)  # red decal stripe on sliding glass

    # Projecting brushed-steel drive-thru service shelf + drop shadow (y=12..15)
    _fill(im, 1, 12, 31, 13, st_hi)
    _fill(im, 1, 13, 31, 14, st_mid)
    _fill(im, 2, 14, 30, 15, st_out)
    _fill(im, 4, 14, 6, 16, st_lo)
    _fill(im, 26, 14, 28, 16, st_lo)
    return im


def _make_m033_door_service_bay_2x1() -> Image.Image:
    """32x16 American auto-repair & gas station half-raised glazed service bay entrance."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    c_out, c_lo, c_mid, c_hi = rc("concrete", 0), rc("concrete", 2), rc("concrete", 4), rc("concrete", 6)
    st_out, st_lo, st_mid, st_hi = rc("steel", 0), rc("steel", 2), rc("steel", 4), rc("white", 6)
    rd_out, rd_mid, rd_hi = rc("red", 0), rc("red", 3), rc("red", 4)
    gl_dk, gl_mid, gl_hi = rc("glass", 1), rc("glass", 3), rc("glass", 5)
    as_dk, as_mid = rc("asphalt", 1), rc("asphalt", 2)
    yw_hi = rc("yellow", 4)

    # Cream/red painted garage header lintel + overhead industrial lamp (y=0..3)
    _fill(im, 1, 0, 31, 3, c_out)
    _fill(im, 2, 1, 30, 2, rd_hi)
    _fill(im, 2, 2, 30, 3, rd_mid)
    _fill(im, 14, 0, 18, 2, st_out)
    _fill(im, 15, 1, 17, 2, rc("yellow", 5))

    # Concrete garage bay jambs (x=2..30, y=3..15)
    _fill(im, 2, 3, 30, 15, c_out)
    _fill(im, 3, 3, 5, 14, c_hi)
    _fill(im, 27, 3, 29, 14, c_mid)

    # Raised top glazed sectional garage door (x=5..27, y=3..8)
    _fill(im, 5, 3, 27, 8, st_out)
    _fill(im, 6, 3, 26, 7, st_hi)
    for gx in (7, 12, 17, 22):
        _fill(im, gx, 4, gx + 4, 7, gl_mid)
        _set(im, gx, 4, gl_hi)
        _set(im, gx + 3, 6, gl_dk)
    _fill(im, 5, 7, 27, 8, rd_out)  # bottom rubber weatherstrip of raised door

    # Open recessed mechanic bay interior (x=5..27, y=8..14)
    _fill(im, 5, 8, 27, 14, as_dk)
    _fill(im, 6, 12, 26, 14, as_mid)  # garage concrete floor
    # Yellow hydraulic 2-post car lift pillars inside bay
    _fill(im, 8, 8, 10, 14, yw_hi)
    _fill(im, 22, 8, 24, 14, yw_hi)
    _fill(im, 9, 8, 10, 14, rc("orange", 3))
    _fill(im, 23, 8, 24, 14, rc("orange", 3))
    # Red rolling mechanic tool chest on left interior wall
    _fill(im, 11, 10, 15, 14, rd_mid)
    _fill(im, 11, 10, 15, 11, rd_hi)
    _fill(im, 12, 12, 14, 13, st_hi)
    # Warm interior shop worklight glow at back wall
    _fill(im, 15, 8, 18, 9, rc("yellow", 5))
    _fill(im, 14, 9, 19, 11, rc("steel", 1))

    # Yellow/black safety warning stripes on outer jamb bases + flush driveway apron (y=14..15)
    for bx in (3, 27):
        _fill(im, bx, 10, bx + 2, 14, as_dk)
        _fill(im, bx, 10, bx + 2, 11, yw_hi)
        _fill(im, bx, 12, bx + 2, 13, yw_hi)
    _fill(im, 1, 14, 31, 15, c_hi)
    _fill(im, 1, 15, 31, 16, c_out)
    return im


def _make_m033_sign_bowling_marquee_2x1() -> Image.Image:
    """32x16 Retro 1950s Googie trapezoid neon marquee sign with chasing bulbs & emblem."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_lo, st_mid, st_hi = rc("steel", 0), rc("steel", 2), rc("steel", 4), rc("white", 6)
    rd_out, rd_mid, rd_hi = rc("red", 0), rc("red", 3), rc("red", 4)
    tl_out, tl_mid, tl_hi = rc("teal", 0), rc("teal", 3), rc("teal", 5)
    cr_mid, cr_hi = rc("cream", 4), rc("cream", 6)
    yw_hi, or_hi = rc("yellow", 5), rc("orange", 4)
    bl_mid = rc("blue", 3)

    # Twin grounded steel mounting posts + bottom rail (y=13..15)
    _fill(im, 6, 14, 26, 16, st_out)
    _fill(im, 7, 14, 25, 15, st_mid)
    _fill(im, 8, 12, 10, 15, st_out)
    _fill(im, 22, 12, 24, 15, st_out)

    # Googie angled trapezoid marquee cabinet (wider at top y=2..4, tapered to y=13)
    _fill(im, 1, 2, 31, 7, tl_out)
    _fill(im, 2, 7, 30, 10, tl_out)
    _fill(im, 4, 10, 28, 13, tl_out)
    _fill(im, 2, 3, 30, 7, tl_mid)
    _fill(im, 3, 7, 29, 10, tl_mid)
    _fill(im, 5, 10, 27, 12, tl_mid)
    # Bright teal neon top rim
    _fill(im, 2, 2, 30, 3, tl_hi)

    # Inner backlit cream marquee board with red header stripe
    _fill(im, 4, 4, 28, 11, rd_out)
    _fill(im, 5, 4, 27, 6, rd_hi)
    _fill(im, 5, 6, 27, 10, cr_hi)
    _fill(im, 5, 9, 27, 10, cr_mid)

    # Retro bowling pin / diamond star crest on left + glowing letter blocks across center
    _fill(im, 7, 5, 9, 10, st_hi)
    _set(im, 7, 6, rd_hi)
    _set(im, 8, 6, rd_hi)
    for gx in (11, 14, 17, 20, 23):
        _fill(im, gx, 6, gx + 2, 9, bl_mid)
        _set(im, gx, 6, rd_mid)

    # Chasing warm golden marquee bulbs around top crown & angled sides
    for bx in range(3, 30, 3):
        _set(im, bx, 2, yw_hi)
    _set(im, 2, 5, or_hi)
    _set(im, 29, 5, or_hi)
    _set(im, 3, 8, yw_hi)
    _set(im, 28, 8, yw_hi)
    # Center neon arrow starburst peaking at y=0..2
    _fill(im, 14, 0, 18, 2, rd_out)
    _fill(im, 15, 0, 17, 2, yw_hi)
    _set(im, 13, 1, st_hi)
    _set(im, 18, 1, st_hi)
    return im


def build_bespoke_parts() -> list[str]:
    parts: dict[str, Image.Image] = {
        "m033_sign_route66_neon_2x1": _make_m033_sign_route66_neon_2x1(),
        "m033_prop_gas_pump_1x1": _make_m033_prop_gas_pump_1x1(),
        "m033_prop_motel_balcony_2x1": _make_m033_prop_motel_balcony_2x1(),
        "m033_win_drive_thru_2x1": _make_m033_win_drive_thru_2x1(),
        "m033_door_service_bay_2x1": _make_m033_door_service_bay_2x1(),
        "m033_sign_bowling_marquee_2x1": _make_m033_sign_bowling_marquee_2x1(),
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
# 20 Distinct American Roadside Diners, Motels, Gas Stations & Route-66 Stops
# ---------------------------------------------------------------------------

def build_20_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = [
        # 1. Classic Chrome-and-Red 1950s American Diner (9x6)
        {
            "id": "m033_classic_1950s_diner",
            "nameKo": "1950년대 크롬 다이너",
            "nameEn": "Classic 1950s Chrome Diner",
            "category": "commercial",
            "style": "us-roadside",
            "interior": "restaurant",
            "width": 9,
            "height": 6,
            "tags": ["diner", "roadside", "route66", "retro", "chrome", "food", "다이너", "식당", "로드사이드"],
            "doorEvents": [{"x": 3, "y": 5, "w": 2, "h": 1}],
            "stamps": [
                flat_deck("us_deck_metal", 0, 0, 9, 2),
                st("m033_sign_route66_neon_2x1", 3, 0),
                st("us_prop_skylight_2x1", 6, 0),
                st("us_prop_hvac", 1, 1),
                *wall_block("us_wall_diner", 0, 2, 6, 9),
                st("us_win_ribbon", 1, 2),
                st("us_win_ribbon", 2, 2),
                st("us_win_ribbon", 3, 2),
                st("us_win_ribbon", 5, 2),
                st("us_win_ribbon", 6, 2),
                st("us_win_ribbon", 7, 2),
                st("us_sign_diner_2x1", 3, 3),
                st("us_awning_red_2x1", 1, 4),
                st("us_awning_red_2x1", 3, 4),
                st("us_awning_red_2x1", 6, 4),
                st("us_win_shop_2x1", 1, 5),
                st("us_door_diner_2x1", 3, 5),
                st("m033_win_drive_thru_2x1", 6, 5),
            ],
        },

        # 2. 2F Route-66 Neon Roadside Motel (11x7)
        {
            "id": "m033_route66_neon_motel",
            "nameKo": "루트66 2층 네온 모텔",
            "nameEn": "2F Route-66 Neon Roadside Motel",
            "category": "residential",
            "style": "us-roadside",
            "interior": "inn",
            "width": 11,
            "height": 7,
            "tags": ["motel", "inn", "route66", "neon", "roadside", "숙박", "모텔", "루트66"],
            "doorEvents": [
                {"x": 1, "y": 6, "w": 2, "h": 1},
                {"x": 6, "y": 6, "w": 1, "h": 1},
            ],
            "stamps": [
                flat_deck("us_deck_conc", 0, 0, 11, 2),
                st("m033_sign_route66_neon_2x1", 4, 0),
                st("gl_prop_solar_2x1", 7, 0),
                st("us_prop_hvac", 1, 1),
                st("us_prop_hvac", 9, 1),
                *wall_block("us_wall_suburb_blue", 0, 2, 5, 11, bottom_gf=False),
                *wall_block("us_wall_clapboard", 0, 5, 7, 11),
                st("us_win_sash_lit", 1, 2),
                st("us_win_sash_lit", 3, 2),
                st("us_win_sash_lit", 5, 2),
                st("us_win_sash_lit", 7, 2),
                st("us_sign_motel_1x2", 10, 2),
                st("us_win_sash", 2, 3),
                st("us_win_sash_lit", 4, 3),
                st("us_win_sash", 6, 3),
                st("us_win_sash_lit", 8, 3),
                st("us_win_sash_lit", 1, 4),
                st("us_win_sash_lit", 3, 4),
                st("us_win_sash_lit", 5, 4),
                st("us_win_sash_lit", 7, 4),
                st("m033_prop_motel_balcony_2x1", 1, 4),
                st("m033_prop_motel_balcony_2x1", 3, 4),
                st("m033_prop_motel_balcony_2x1", 5, 4),
                st("m033_prop_motel_balcony_2x1", 7, 4),
                st("gl_awning_teal_2x1", 1, 5),
                st("us_awning_red_2x1", 4, 5),
                st("gl_awning_teal_2x1", 7, 5),
                st("us_door_diner_2x1", 1, 6),
                st("us_win_shop_2x1", 3, 6),
                st("us_door_porch_1x1", 6, 6),
                st("us_win_sash_lit", 7, 6),
                st("us_door_porch_1x1", 8, 6),
                st("us_win_sash", 9, 6),
            ],
        },

        # 3. L-Shaped Motor Lodge (12x8)
        {
            "id": "m033_l_shaped_motor_lodge",
            "nameKo": "L자형 모터 로지",
            "nameEn": "L-Shaped Motor Lodge",
            "category": "residential",
            "style": "us-roadside",
            "interior": "inn",
            "width": 12,
            "height": 8,
            "tags": ["motel", "lodge", "motor-lodge", "route66", "roadside", "모터로지", "모텔", "여관"],
            "doorEvents": [
                {"x": 1, "y": 7, "w": 1, "h": 1},
                {"x": 8, "y": 7, "w": 2, "h": 1},
            ],
            "stamps": [
                # Left 2F guest wing (x=0..7, y=0..8)
                *sloped_roof("us_roof_shingle", 0, 0, 7, rows=2),
                st("us_prop_chimney", 1, 1),
                *wall_block("us_wall_clapboard", 0, 2, 8, 7),
                # Right 1F check-in & lounge wing (x=7..12, y=2..8)
                *sloped_roof("gl_roof_teal", 7, 2, 5, rows=2),
                *wall_block("us_wall_artdeco", 7, 4, 8, 5),
                # Left wing openings & 2F motel walkway
                st("us_win_sash_lit", 1, 2),
                st("us_win_sash_lit", 3, 2),
                st("us_win_sash_lit", 5, 2),
                st("us_win_sash_lit", 1, 4),
                st("us_win_sash_lit", 3, 4),
                st("us_win_sash_lit", 5, 4),
                st("m033_prop_motel_balcony_2x1", 1, 4),
                st("m033_prop_motel_balcony_2x1", 3, 4),
                st("m033_prop_motel_balcony_2x1", 5, 4),
                st("us_awning_blue_2x1", 1, 6),
                st("us_awning_blue_2x1", 4, 6),
                st("us_door_porch_1x1", 1, 7),
                st("us_win_bay_2x1", 2, 7),
                st("us_door_porch_1x1", 4, 7),
                st("us_win_sash_lit", 5, 7),
                # Right wing check-in lobby & neon signs
                st("m033_sign_route66_neon_2x1", 8, 4),
                st("us_sign_motel_1x2", 11, 4),
                st("gl_awning_teal_2x1", 8, 6),
                st("us_door_lobby_2x1", 8, 7),
                st("us_win_sash_lit", 10, 7),
            ],
        },

        # 4. Gas Station with Mart & Service Bay (11x6)
        {
            "id": "m033_gas_station_mart",
            "nameKo": "주유소·편의점·정비베이",
            "nameEn": "Gas Station with Mart & Service Bay",
            "category": "commercial",
            "style": "us-roadside",
            "interior": "shop",
            "width": 11,
            "height": 6,
            "tags": ["gas-station", "fuel", "mart", "service-bay", "route66", "주유소", "편의점", "정비소"],
            "doorEvents": [
                {"x": 1, "y": 5, "w": 2, "h": 1},
                {"x": 8, "y": 5, "w": 2, "h": 1},
            ],
            "stamps": [
                # Left mart & forecourt wing (x=0..7, y=0..6)
                flat_deck("us_deck_metal", 0, 0, 7, 2),
                st("m033_sign_route66_neon_2x1", 2, 0),
                st("us_prop_hvac", 5, 1),
                *wall_block("us_wall_clapboard", 0, 2, 6, 7),
                # Right stepped service bay annex (x=7..11, y=1..6)
                flat_deck("gl_deck_steel", 7, 1, 4, 2),
                *wall_block("gl_wall_industrial", 7, 3, 6, 4),
                # Facade details
                st("us_sign_diner_2x1", 2, 2),
                st("us_win_ribbon", 5, 2),
                st("us_win_ribbon", 1, 3),
                st("us_win_ribbon", 2, 3),
                st("us_win_ribbon", 4, 3),
                st("us_win_ribbon", 5, 3),
                st("gl_win_factory_2x1", 8, 3),
                st("us_awning_red_2x1", 1, 4),
                st("us_awning_red_2x1", 4, 4),
                st("gl_awning_red_2x1", 8, 4),
                st("m033_prop_gas_pump_1x1", 0, 5),
                st("us_door_diner_2x1", 1, 5),
                st("us_win_shop_2x1", 3, 5),
                st("m033_prop_gas_pump_1x1", 5, 5),
                st("m033_door_service_bay_2x1", 8, 5),
            ],
        },

        # 5. Drive-Thru Burger Joint (7x6)
        {
            "id": "m033_drive_thru_burger",
            "nameKo": "드라이브스루 버거집",
            "nameEn": "Drive-Thru Burger Joint",
            "category": "commercial",
            "style": "us-roadside",
            "interior": "restaurant",
            "width": 7,
            "height": 6,
            "tags": ["burger", "drive-thru", "fastfood", "diner", "roadside", "버거", "드라이브스루", "패스트푸드"],
            "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
            "stamps": [
                *sloped_roof("gl_roof_teal", 0, 0, 7, rows=2),
                *wall_block("us_wall_diner", 0, 2, 6, 7),
                st("m033_sign_route66_neon_2x1", 2, 2),
                st("us_win_ribbon", 5, 2),
                st("us_win_ribbon", 1, 3),
                st("us_win_ribbon", 2, 3),
                st("us_win_ribbon", 4, 3),
                st("us_win_ribbon", 5, 3),
                st("us_awning_red_2x1", 1, 4),
                st("us_awning_red_2x1", 4, 4),
                st("us_door_diner_2x1", 1, 5),
                st("m033_win_drive_thru_2x1", 4, 5),
            ],
        },

        # 6. Pancake & Waffle House (8x6)
        {
            "id": "m033_pancake_waffle_house",
            "nameKo": "팬케이크·와플 하우스",
            "nameEn": "Pancake & Waffle House",
            "category": "commercial",
            "style": "us-roadside",
            "interior": "restaurant",
            "width": 8,
            "height": 6,
            "tags": ["pancake", "waffle", "breakfast", "diner", "roadside", "팬케이크", "와플", "브런치"],
            "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
            "stamps": [
                *sloped_roof("us_roof_red", 0, 0, 8, rows=3),
                st("us_prop_chimney", 6, 1),
                *wall_block("us_wall_clapboard", 0, 3, 5, 8, bottom_gf=False),
                wall_span("us_wall_brownstone", 0, 5, 8, gf=True),
                st("us_win_arched", 1, 3),
                st("m033_sign_bowling_marquee_2x1", 3, 3),
                st("us_win_arched", 6, 3),
                st("us_awning_blue_2x1", 1, 4),
                st("us_awning_blue_2x1", 5, 4),
                st("us_door_diner_2x1", 1, 5),
                st("us_win_bay_2x1", 3, 5),
                st("us_win_shop_2x1", 5, 5),
            ],
        },

        # 7. Retro Neon Bowling Alley (12x7)
        {
            "id": "m033_retro_bowling_alley",
            "nameKo": "레트로 네온 볼링장",
            "nameEn": "Retro Neon Bowling Alley",
            "category": "entertainment",
            "style": "us-roadside",
            "interior": "arcade",
            "width": 12,
            "height": 7,
            "tags": ["bowling", "neon", "retro", "entertainment", "googie", "볼링장", "오락", "네온"],
            "doorEvents": [{"x": 5, "y": 6, "w": 2, "h": 1}],
            "stamps": [
                # Central marquee hall (x=3..9, y=0..7)
                flat_deck("us_deck_metal", 3, 0, 6, 2),
                st("m033_sign_bowling_marquee_2x1", 5, 0),
                st("us_prop_hvac", 4, 1),
                st("us_prop_antenna", 7, 1),
                *wall_block("us_wall_artdeco", 3, 2, 7, 6),
                # Left lane wing (x=0..3, y=2..7)
                flat_deck("gl_deck_conc", 0, 2, 3, 2),
                *wall_block("gl_wall_industrial", 0, 4, 7, 3),
                # Right lane wing (x=9..12, y=2..7)
                flat_deck("gl_deck_conc", 9, 2, 3, 2),
                *wall_block("gl_wall_industrial", 9, 4, 7, 3),
                # Facade openings & signage
                st("us_win_ribbon", 4, 2),
                st("us_win_ribbon", 5, 2),
                st("us_win_ribbon", 6, 2),
                st("us_sign_motel_1x2", 8, 2),
                st("us_win_arched", 4, 3),
                st("us_win_arched", 6, 3),
                st("us_win_ribbon", 1, 4),
                st("us_win_ribbon", 4, 4),
                st("us_win_ribbon", 6, 4),
                st("us_win_ribbon", 10, 4),
                st("gl_awning_teal_2x1", 1, 5),
                st("us_awning_red_2x1", 5, 5),
                st("gl_awning_teal_2x1", 9, 5),
                st("us_win_shop_2x1", 1, 6),
                st("us_door_lobby_2x1", 5, 6),
                st("us_win_shop_2x1", 9, 6),
            ],
        },

        # 8. Auto Repair & Tire Garage (10x6)
        {
            "id": "m033_auto_repair_garage",
            "nameKo": "자동차 정비·타이어 개러지",
            "nameEn": "Auto Repair & Tire Garage",
            "category": "industrial",
            "style": "us-roadside",
            "interior": "garage",
            "width": 10,
            "height": 6,
            "tags": ["auto-repair", "garage", "tire", "mechanic", "roadside", "정비소", "타이어", "카센터"],
            "doorEvents": [
                {"x": 1, "y": 5, "w": 1, "h": 1},
                {"x": 4, "y": 5, "w": 2, "h": 1},
                {"x": 7, "y": 5, "w": 2, "h": 1},
            ],
            "stamps": [
                flat_deck("us_deck_tar", 0, 0, 10, 2),
                st("gl_prop_skylight_2x1", 2, 0),
                st("us_prop_hvac", 6, 0),
                st("us_prop_hvac", 8, 1),
                *wall_block("us_wall_brownstone", 0, 2, 6, 4),
                *wall_block("gl_wall_industrial", 4, 2, 6, 6),
                st("us_win_sash", 1, 2),
                st("us_win_sash", 2, 2),
                st("gl_win_factory_2x1", 5, 2),
                st("gl_win_factory_2x1", 7, 2),
                st("us_sign_diner_2x1", 1, 3),
                st("m033_sign_route66_neon_2x1", 6, 3),
                st("us_awning_blue_2x1", 1, 4),
                st("us_door_porch_1x1", 1, 5),
                st("us_win_sash_lit", 2, 5),
                st("m033_door_service_bay_2x1", 4, 5),
                st("m033_door_service_bay_2x1", 7, 5),
            ],
        },

        # 9. Car Wash & Lube Shop (9x6)
        {
            "id": "m033_car_wash_lube",
            "nameKo": "자동 세차·오일교환소",
            "nameEn": "Car Wash & Lube Shop",
            "category": "commercial",
            "style": "us-roadside",
            "interior": "garage",
            "width": 9,
            "height": 6,
            "tags": ["car-wash", "lube", "auto", "roadside", "세차장", "오일교환", "정비"],
            "doorEvents": [
                {"x": 1, "y": 5, "w": 2, "h": 1},
                {"x": 4, "y": 5, "w": 2, "h": 1},
            ],
            "stamps": [
                *sloped_roof("gl_roof_teal", 0, 0, 9, rows=2),
                *wall_block("gl_wall_civic_white", 0, 2, 5, 9, bottom_gf=False),
                wall_span("us_wall_diner", 0, 5, 9, gf=True),
                st("gl_win_ribbon", 1, 2),
                st("m033_sign_bowling_marquee_2x1", 3, 2),
                st("gl_win_ribbon", 6, 2),
                st("gl_win_ribbon", 7, 2),
                st("gl_win_ribbon", 1, 3),
                st("gl_win_ribbon", 2, 3),
                st("gl_win_ribbon", 4, 3),
                st("gl_win_ribbon", 6, 3),
                st("gl_win_ribbon", 7, 3),
                st("gl_awning_teal_2x1", 1, 4),
                st("gl_awning_teal_2x1", 4, 4),
                st("gl_awning_teal_2x1", 6, 4),
                st("m033_prop_gas_pump_1x1", 0, 5),
                st("m033_door_service_bay_2x1", 1, 5),
                st("us_door_warehouse_2x1", 4, 5),
                st("us_win_shop_2x1", 6, 5),
            ],
        },

        # 10. Roadside BBQ Smokehouse (8x7)
        {
            "id": "m033_roadside_bbq_smokehouse",
            "nameKo": "로드사이드 바비큐 훈연소",
            "nameEn": "Roadside BBQ Smokehouse",
            "category": "commercial",
            "style": "us-roadside",
            "interior": "restaurant",
            "width": 8,
            "height": 7,
            "tags": ["bbq", "smokehouse", "ribs", "roadside", "restaurant", "바비큐", "훈연", "고기집"],
            "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}],
            "stamps": [
                *sloped_roof("us_roof_shingle", 0, 0, 8, rows=3),
                st("us_prop_chimney", 1, 1),
                st("us_prop_chimney", 6, 1),
                *wall_block("us_wall_brownstone", 0, 3, 7, 8),
                st("us_win_sash_lit", 1, 3),
                st("us_win_sash_lit", 3, 3),
                st("us_win_sash_lit", 4, 3),
                st("us_win_sash_lit", 6, 3),
                st("us_sign_diner_2x1", 3, 4),
                st("us_awning_red_2x1", 1, 5),
                st("us_awning_red_2x1", 5, 5),
                st("us_door_stoop_2x1", 1, 6),
                st("m033_win_drive_thru_2x1", 4, 6),
                st("us_win_sash_lit", 6, 6),
            ],
        },

        # 11. Ice-Cream & Milkshake Parlor (6x6)
        {
            "id": "m033_ice_cream_parlor",
            "nameKo": "아이스크림·밀크셰이크 팔러",
            "nameEn": "Ice-Cream & Milkshake Parlor",
            "category": "commercial",
            "style": "us-roadside",
            "interior": "cafe",
            "width": 6,
            "height": 6,
            "tags": ["ice-cream", "milkshake", "parlor", "dessert", "retro", "아이스크림", "밀크셰이크", "디저트"],
            "doorEvents": [{"x": 1, "y": 5, "w": 1, "h": 1}],
            "stamps": [
                *sloped_roof("us_roof_red", 0, 0, 6, rows=2),
                *wall_block("us_wall_suburb_blue", 0, 2, 6, 6),
                st("us_win_arched", 1, 2),
                st("us_win_arched", 4, 2),
                st("m033_sign_bowling_marquee_2x1", 2, 3),
                st("us_awning_red_2x1", 1, 4),
                st("us_awning_blue_2x1", 3, 4),
                st("us_door_porch_1x1", 1, 5),
                st("m033_win_drive_thru_2x1", 3, 5),
            ],
        },

        # 12. Truck-Stop Travel Plaza (14x8)
        {
            "id": "m033_truck_stop_plaza",
            "nameKo": "고속도로 트럭스톱 트래블 플라자",
            "nameEn": "Truck-Stop Travel Plaza",
            "category": "commercial",
            "style": "us-roadside",
            "interior": "mall",
            "width": 14,
            "height": 8,
            "tags": ["truck-stop", "travel-plaza", "highway", "gas", "diner", "트럭스톱", "휴게소", "주유소"],
            "doorEvents": [
                {"x": 5, "y": 7, "w": 2, "h": 1},
                {"x": 11, "y": 7, "w": 2, "h": 1},
            ],
            "stamps": [
                # Central 2F travel mart & highway diner (x=3..11, y=0..8)
                flat_deck("us_deck_metal", 3, 0, 8, 2),
                st("us_prop_penthouse_2x2", 4, 0),
                st("m033_sign_route66_neon_2x1", 7, 0),
                st("gl_prop_sat_dish", 9, 1),
                *wall_block("us_wall_artdeco", 3, 2, 5, 8, bottom_gf=False),
                *wall_block("us_wall_diner", 3, 5, 8, 8),
                # Left fuel canopy office wing (x=0..3, y=3..8)
                flat_deck("gl_deck_steel", 0, 3, 3, 2),
                *wall_block("gl_wall_civic_white", 0, 5, 8, 3),
                # Right diesel repair bay wing (x=11..14, y=3..8)
                flat_deck("gl_deck_steel", 11, 3, 3, 2),
                *wall_block("gl_wall_industrial", 11, 5, 8, 3),
                # Facade openings & signage
                st("us_win_ribbon", 4, 2),
                st("us_win_ribbon", 5, 2),
                st("us_win_ribbon", 6, 2),
                st("us_win_ribbon", 8, 2),
                st("us_win_ribbon", 9, 2),
                st("us_sign_diner_2x1", 6, 3),
                st("us_win_sash_lit", 4, 4),
                st("us_win_sash_lit", 5, 4),
                st("us_win_sash_lit", 8, 4),
                st("us_win_sash_lit", 9, 4),
                st("gl_win_ribbon", 1, 5),
                st("us_sign_motel_1x2", 10, 5),
                st("gl_win_factory_2x1", 11, 5),
                st("gl_awning_red_2x1", 0, 6),
                st("us_awning_red_2x1", 4, 6),
                st("us_awning_red_2x1", 7, 6),
                st("gl_awning_red_2x1", 11, 6),
                st("m033_prop_gas_pump_1x1", 0, 7),
                st("m033_prop_gas_pump_1x1", 2, 7),
                st("us_win_shop_2x1", 3, 7),
                st("us_door_diner_2x1", 5, 7),
                st("m033_win_drive_thru_2x1", 7, 7),
                st("m033_door_service_bay_2x1", 11, 7),
            ],
        },

        # 13. Country General Store (7x6)
        {
            "id": "m033_country_general_store",
            "nameKo": "컨트리 제너럴 스토어",
            "nameEn": "Country General Store",
            "category": "commercial",
            "style": "us-roadside",
            "interior": "shop",
            "width": 7,
            "height": 6,
            "tags": ["general-store", "country", "grocery", "roadside", "잡화점", "시골상점", "로드사이드"],
            "doorEvents": [{"x": 2, "y": 5, "w": 1, "h": 1}],
            "stamps": [
                *sloped_roof("us_roof_shingle", 0, 0, 7, rows=2),
                st("us_prop_chimney", 5, 1),
                *wall_block("us_wall_clapboard", 0, 2, 6, 7),
                st("us_win_sash", 1, 2),
                st("us_win_sash_lit", 3, 2),
                st("us_win_sash", 5, 2),
                st("m033_sign_route66_neon_2x1", 2, 3),
                st("us_awning_green_2x1", 1, 4),
                st("us_awning_green_2x1", 4, 4),
                st("m033_prop_gas_pump_1x1", 0, 5),
                st("us_door_porch_1x1", 2, 5),
                st("us_win_shop_2x1", 4, 5),
            ],
        },

        # 14. Pawn & Antique Roadside Shop (6x6)
        {
            "id": "m033_pawn_antique_shop",
            "nameKo": "로드사이드 전당포·앤티크숍",
            "nameEn": "Pawn & Antique Roadside Shop",
            "category": "commercial",
            "style": "us-roadside",
            "interior": "shop",
            "width": 6,
            "height": 6,
            "tags": ["pawn", "antique", "vintage", "roadside", "shop", "전당포", "앤티크", "골동품"],
            "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
            "stamps": [
                flat_deck("us_deck_tar", 0, 0, 6, 2),
                st("us_prop_hvac", 1, 1),
                st("us_prop_antenna", 4, 1),
                *wall_block("us_wall_brownstone", 0, 2, 6, 6),
                st("us_win_sash", 1, 2),
                st("us_win_sash_lit", 3, 2),
                st("us_sign_motel_1x2", 5, 2),
                st("us_win_sash_lit", 1, 3),
                st("us_win_sash", 3, 3),
                st("us_awning_green_2x1", 1, 4),
                st("us_awning_green_2x1", 3, 4),
                st("us_door_stoop_2x1", 1, 5),
                st("us_win_shop_2x1", 3, 5),
            ],
        },

        # 15. Retro Roller-Skating Rink (12x7)
        {
            "id": "m033_roller_skating_rink",
            "nameKo": "레트로 롤러스케이트장",
            "nameEn": "Retro Roller-Skating Rink",
            "category": "entertainment",
            "style": "us-roadside",
            "interior": "arcade",
            "width": 12,
            "height": 7,
            "tags": ["roller-rink", "skating", "retro", "neon", "entertainment", "롤러장", "스케이트장", "레트로"],
            "doorEvents": [{"x": 5, "y": 6, "w": 2, "h": 1}],
            "stamps": [
                flat_deck("us_deck_conc", 0, 0, 12, 2),
                st("us_prop_skylight_2x1", 2, 0),
                st("us_prop_skylight_2x1", 8, 0),
                st("us_prop_hvac", 5, 1),
                *wall_block("us_wall_artdeco", 0, 2, 7, 4),
                *wall_block("us_wall_glass", 4, 2, 7, 4),
                *wall_block("us_wall_artdeco", 8, 2, 7, 4),
                st("us_win_arched", 1, 2),
                st("us_win_arched", 2, 2),
                st("us_win_arched", 9, 2),
                st("us_win_arched", 10, 2),
                st("us_win_ribbon", 1, 3),
                st("m033_sign_bowling_marquee_2x1", 5, 3),
                st("us_win_ribbon", 10, 3),
                st("us_win_ribbon", 4, 4),
                st("us_win_ribbon", 5, 4),
                st("us_win_ribbon", 6, 4),
                st("us_win_ribbon", 7, 4),
                st("gl_awning_teal_2x1", 1, 5),
                st("us_awning_red_2x1", 5, 5),
                st("gl_awning_teal_2x1", 9, 5),
                st("us_win_shop_2x1", 1, 6),
                st("us_door_lobby_2x1", 5, 6),
                st("us_win_shop_2x1", 9, 6),
            ],
        },

        # 16. Laundromat & Car-Stop Plaza (9x6)
        {
            "id": "m033_laundromat_plaza",
            "nameKo": "코인 세탁소·카스톱 플라자",
            "nameEn": "Laundromat & Car-Stop Plaza",
            "category": "commercial",
            "style": "us-roadside",
            "interior": "shop",
            "width": 9,
            "height": 6,
            "tags": ["laundromat", "plaza", "strip-mall", "roadside", "코인세탁소", "빨래방", "상가"],
            "doorEvents": [{"x": 3, "y": 5, "w": 2, "h": 1}],
            "stamps": [
                flat_deck("us_deck_conc", 0, 0, 9, 2),
                st("us_prop_hvac", 1, 0),
                st("gl_prop_solar_2x1", 4, 0),
                st("us_prop_hvac", 7, 1),
                *wall_block("us_wall_suburb_blue", 0, 2, 4, 9, bottom_gf=False),
                *wall_block("us_wall_clapboard", 0, 4, 6, 9),
                st("us_win_ribbon", 1, 2),
                st("us_win_ribbon", 2, 2),
                st("us_win_ribbon", 4, 2),
                st("us_win_ribbon", 6, 2),
                st("us_win_ribbon", 7, 2),
                st("us_sign_diner_2x1", 1, 3),
                st("m033_sign_route66_neon_2x1", 5, 3),
                st("gl_awning_blue_2x1", 1, 4),
                st("gl_awning_blue_2x1", 4, 4),
                st("gl_awning_blue_2x1", 6, 4),
                st("us_win_shop_2x1", 1, 5),
                st("us_door_diner_2x1", 3, 5),
                st("us_win_bay_2x1", 5, 5),
                st("us_win_sash_lit", 7, 5),
            ],
        },

        # 17. Donut & Coffee Corner Shop (5x5)
        {
            "id": "m033_donut_coffee_shop",
            "nameKo": "도넛·커피 코너숍",
            "nameEn": "Donut & Coffee Corner Shop",
            "category": "commercial",
            "style": "us-roadside",
            "interior": "cafe",
            "width": 5,
            "height": 5,
            "tags": ["donut", "coffee", "cafe", "corner-shop", "roadside", "도넛", "커피", "카페"],
            "doorEvents": [{"x": 1, "y": 4, "w": 1, "h": 1}],
            "stamps": [
                *sloped_roof("gl_roof_teal", 0, 0, 5, rows=2),
                *wall_block("us_wall_clapboard", 0, 2, 5, 5),
                st("us_sign_diner_2x1", 1, 2),
                st("us_awning_red_2x1", 1, 3),
                st("us_win_sash_lit", 3, 3),
                st("us_door_porch_1x1", 1, 4),
                st("m033_win_drive_thru_2x1", 2, 4),
            ],
        },

        # 18. Vintage Roadside Steakhouse (9x7)
        {
            "id": "m033_vintage_steakhouse",
            "nameKo": "빈티지 로드사이드 스테이크하우스",
            "nameEn": "Vintage Roadside Steakhouse",
            "category": "commercial",
            "style": "us-roadside",
            "interior": "restaurant",
            "width": 9,
            "height": 7,
            "tags": ["steakhouse", "vintage", "dining", "roadside", "route66", "스테이크", "레스토랑", "식당"],
            "doorEvents": [{"x": 3, "y": 6, "w": 2, "h": 1}],
            "stamps": [
                *sloped_roof("us_roof_slate", 0, 0, 9, rows=3),
                st("us_prop_chimney", 7, 1),
                *wall_block("us_wall_brownstone", 0, 3, 7, 9),
                st("us_win_arched", 1, 3),
                st("us_win_arched", 3, 3),
                st("us_win_arched", 5, 3),
                st("us_win_arched", 7, 3),
                st("m033_sign_bowling_marquee_2x1", 3, 4),
                st("us_awning_red_2x1", 1, 5),
                st("us_awning_red_2x1", 3, 5),
                st("us_awning_red_2x1", 6, 5),
                st("us_win_bay_2x1", 1, 6),
                st("us_door_stoop_2x1", 3, 6),
                st("us_win_bay_2x1", 6, 6),
            ],
        },

        # 19. Desert Highway Trading Post (9x6)
        {
            "id": "m033_desert_trading_post",
            "nameKo": "사막 하이웨이 트레이딩 포스트",
            "nameEn": "Desert Highway Trading Post",
            "category": "commercial",
            "style": "us-southwest",
            "interior": "shop",
            "width": 9,
            "height": 6,
            "tags": ["desert", "trading-post", "southwest", "route66", "souvenir", "사막", "트레이딩포스트", "기념품점"],
            "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
            "stamps": [
                # Main adobe flat-deck trading hall (x=0..6, y=0..6)
                flat_deck("gl_deck_sand", 0, 0, 6, 2),
                st("gl_prop_solar_2x1", 1, 0),
                st("us_prop_hvac", 4, 1),
                *wall_block("gl_wall_sandstone", 0, 2, 6, 6),
                # Right terracotta-roofed desert fuel & curio annex (x=6..9, y=2..6)
                *sloped_roof("gl_roof_terra", 6, 2, 3, rows=2),
                *wall_block("gl_wall_sandstone", 6, 4, 6, 3),
                # Facade details
                st("m033_sign_route66_neon_2x1", 2, 2),
                st("gl_win_arched", 1, 3),
                st("gl_win_arched", 4, 3),
                st("gl_awning_red_2x1", 1, 4),
                st("gl_awning_red_2x1", 3, 4),
                st("gl_win_arched", 7, 4),
                st("gl_door_souq_2x1", 1, 5),
                st("gl_win_shop_2x1", 3, 5),
                st("m033_prop_gas_pump_1x1", 7, 5),
            ],
        },

        # 20. Grand Route-66 Resort Motel (14x10)
        {
            "id": "m033_grand_route66_resort_motel",
            "nameKo": "그랜드 루트66 리조트 모텔",
            "nameEn": "Grand Route-66 Resort Motel",
            "category": "residential",
            "style": "us-southwest",
            "interior": "hotel",
            "width": 14,
            "height": 10,
            "tags": ["resort", "motel", "hotel", "route66", "landmark", "southwest", "리조트", "모텔", "호텔"],
            "doorEvents": [
                {"x": 1, "y": 9, "w": 1, "h": 1},
                {"x": 6, "y": 9, "w": 2, "h": 1},
                {"x": 12, "y": 9, "w": 1, "h": 1},
            ],
            "stamps": [
                # Central 3-story tower (x=4..10, y=0..10)
                flat_deck("gl_deck_sand", 4, 0, 6, 2),
                st("us_prop_water_tower_2x2", 5, 0),
                st("us_prop_antenna", 8, 0),
                *wall_block("us_wall_artdeco", 4, 2, 6, 6, bottom_gf=False),
                *wall_block("gl_wall_sandstone", 4, 6, 10, 6),
                # Left 2-story guest wing (x=0..4, y=3..10)
                *sloped_roof("gl_roof_terra", 0, 3, 4, rows=2),
                *wall_block("gl_wall_sandstone", 0, 5, 10, 4),
                # Right 2-story guest wing (x=10..14, y=3..10)
                *sloped_roof("gl_roof_terra", 10, 3, 4, rows=2),
                *wall_block("gl_wall_sandstone", 10, 5, 10, 4),
                # Central tower openings, neon signs & 2F balcony
                st("us_win_arched", 5, 2),
                st("us_win_arched", 7, 2),
                st("us_win_arched", 8, 2),
                st("m033_sign_route66_neon_2x1", 6, 3),
                st("us_win_sash_lit", 5, 4),
                st("us_win_sash_lit", 7, 4),
                st("us_sign_motel_1x2", 9, 4),
                st("us_win_sash_lit", 5, 7),
                st("us_win_sash_lit", 6, 7),
                st("us_win_sash_lit", 7, 7),
                st("us_win_sash_lit", 8, 7),
                st("m033_prop_motel_balcony_2x1", 5, 7),
                st("m033_prop_motel_balcony_2x1", 7, 7),
                st("gl_awning_teal_2x1", 6, 8),
                st("gl_win_arched", 5, 9),
                st("us_door_lobby_2x1", 6, 9),
                st("gl_win_arched", 8, 9),
                # Left wing rooms & 2F exterior walkway
                st("us_win_sash_lit", 1, 5),
                st("us_win_sash_lit", 2, 5),
                st("us_win_sash_lit", 1, 7),
                st("us_win_sash_lit", 2, 7),
                st("m033_prop_motel_balcony_2x1", 1, 7),
                st("us_awning_red_2x1", 1, 8),
                st("us_door_porch_1x1", 1, 9),
                st("us_win_sash_lit", 2, 9),
                # Right wing rooms & 2F exterior walkway
                st("us_win_sash", 11, 5),
                st("us_win_sash_lit", 12, 5),
                st("us_win_sash_lit", 11, 7),
                st("us_win_sash_lit", 12, 7),
                st("m033_prop_motel_balcony_2x1", 11, 7),
                st("us_awning_red_2x1", 11, 8),
                st("us_win_sash_lit", 11, 9),
                st("us_door_porch_1x1", 12, 9),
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
