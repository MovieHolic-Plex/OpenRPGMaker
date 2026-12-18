"""Global Modern 2,000 Pack `m008_jp_station_transit` — Japan Transit & Public-Service Facilities (20 buildings).

Generates 6 bespoke verified 16px modular parts (`m008_*`) into
`tiledata/modern-city/global2000/packs/m008_jp_station_transit/parts/` and compiles
20 distinct Japanese railway, transit, police, fire, postal, and civic-service buildings
using `jp_*`, `gl_*`, and `m008_*` parts via `build_modern_pack`.

Run:
    PYTHONPATH=harness/building-gen python3 scripts/content/modern-bgen-v2/packs/m008_jp_station_transit.py
"""
from __future__ import annotations

from collections import deque
from pathlib import Path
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

PACK_ID = "m008_jp_station_transit"
PACK_CODE = "m008"
REGION = "jp"
PACK_TITLE = "일본 전철역·공공·치안 시설 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# Pixel Drawing & Verification Helpers (locked fable-city.json palette only)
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
# 6 Bespoke Japanese Transit & Civic-Service Parts (`m008_*`)
# ---------------------------------------------------------------------------

def _make_m008_sign_station_2x1() -> Image.Image:
    """32x16 Japanese JR/commuter illuminated railway station signboard with mini clock."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_mid, st_hi = rc("steel", 0), rc("steel", 3), rc("steel", 5)
    wh_mid, wh_hi = rc("white", 4), rc("white", 6)
    gr_dk, gr_mid, gr_hi = rc("green", 1), rc("green", 3), rc("green", 4)
    nv_dk, nv_mid = rc("navy", 1), rc("navy", 2)
    or_hi = rc("orange", 4)
    yl_hi = rc("yellow", 5)

    # Top steel mounting brackets connected to frame
    _fill(im, 4, 1, 7, 3, st_out)
    _set(im, 5, 1, st_hi)
    _fill(im, 25, 1, 28, 3, st_out)
    _set(im, 26, 1, st_hi)

    # Main illuminated lightbox housing (x=1..31, y=2..14)
    _fill(im, 1, 2, 31, 14, st_out)
    _fill(im, 2, 3, 30, 13, st_hi)
    _fill(im, 3, 4, 29, 12, wh_hi)

    # Bottom iconic JR emerald railway band (y=10..12)
    _fill(im, 3, 10, 29, 12, gr_mid)
    _fill(im, 3, 10, 29, 11, gr_hi)
    _fill(im, 3, 12, 29, 13, gr_dk)

    # Left railway line-code square emblem (x=4..9, y=5..9)
    _fill(im, 4, 5, 9, 9, gr_dk)
    _fill(im, 5, 6, 8, 8, or_hi)
    _set(im, 6, 6, wh_hi)

    # Abstract crisp Japanese station lettering strokes (x=11..22, y=5..9)
    _fill(im, 11, 5, 22, 7, nv_dk)
    _set(im, 14, 5, wh_hi)
    _set(im, 18, 6, wh_hi)
    _fill(im, 11, 8, 20, 9, nv_mid)
    _fill(im, 21, 8, 22, 9, wh_mid)

    # Right mini circular station clock face (x=23..29, y=4..10)
    _fill(im, 24, 4, 28, 10, nv_dk)
    _fill(im, 23, 5, 29, 9, nv_dk)
    _fill(im, 24, 5, 28, 9, wh_hi)
    _set(im, 26, 6, nv_dk)  # clock hand up
    _set(im, 27, 7, nv_dk)  # clock hand right
    _set(im, 26, 7, yl_hi)  # brass pivot

    # Subtle lower drop bevel shadow
    _fill(im, 2, 14, 30, 15, st_mid)
    return im


def _make_m008_sign_koban_1x1() -> Image.Image:
    """16x16 Iconic Japanese Koban glowing red globe lamp (akato) + golden police crest plaque."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    st_out, st_mid, st_hi = rc("steel", 0), rc("steel", 3), rc("steel", 5)
    rd_out, rd_dk, rd_mid, rd_hi = rc("red", 0), rc("red", 1), rc("red", 3), rc("red", 4)
    or_hi, yl_mid, yl_hi = rc("orange", 4), rc("yellow", 3), rc("yellow", 5)
    nv_out, nv_dk, nv_mid = rc("navy", 0), rc("navy", 1), rc("navy", 2)
    wh_hi = rc("white", 6)

    # Glowing spherical red koban beacon globe on top (x=5..11, y=1..7)
    _fill(im, 6, 1, 10, 7, rd_out)
    _fill(im, 5, 2, 11, 6, rd_out)
    _fill(im, 6, 2, 10, 6, rd_mid)
    _fill(im, 6, 2, 9, 5, rd_hi)
    _set(im, 7, 2, or_hi)
    _set(im, 7, 3, yl_hi)
    _set(im, 9, 5, rd_dk)

    # Metal collar connecting globe directly to police plaque below
    _fill(im, 5, 6, 11, 8, st_out)
    _fill(im, 6, 6, 10, 7, st_hi)

    # Crisp dark-navy KOBAN signboard plaque (x=2..14, y=7..15)
    _fill(im, 2, 7, 14, 15, nv_out)
    _fill(im, 3, 8, 13, 14, wh_hi)
    _fill(im, 4, 9, 12, 13, nv_dk)

    # Golden police star emblem (asahikage) centered on plaque
    _set(im, 8, 9, yl_hi)
    _fill(im, 7, 10, 10, 11, yl_hi)
    _set(im, 8, 10, or_hi)
    _set(im, 7, 11, yl_mid)
    _set(im, 9, 11, yl_mid)
    # Tiny white text bar on left/right of badge
    _set(im, 5, 10, wh_hi)
    _set(im, 5, 12, nv_mid)
    _set(im, 11, 10, wh_hi)
    _set(im, 11, 12, nv_mid)

    # Bottom bevel edge
    _fill(im, 3, 15, 13, 16, st_mid)
    return im


def _make_m008_sign_post_2x1() -> Image.Image:
    """32x16 Iconic Japanese Post Office (Yubinkyoku) red-and-white fascia signboard with 〒 mark."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_hi = rc("steel", 0), rc("steel", 5)
    rd_out, rd_dk, rd_mid, rd_hi = rc("red", 0), rc("red", 1), rc("red", 3), rc("red", 4)
    wh_mid, wh_hi = rc("white", 4), rc("white", 6)
    nv_dk = rc("navy", 1)

    # Mounting brackets
    _fill(im, 4, 1, 7, 3, st_out)
    _fill(im, 25, 1, 28, 3, st_out)

    # Outer frame (x=1..31, y=2..14)
    _fill(im, 1, 2, 31, 14, rd_out)
    _fill(im, 2, 3, 30, 13, st_hi)
    # Left crimson emblem block (x=2..12) + right bright white fascia (x=12..30)
    _fill(im, 2, 3, 12, 13, rd_mid)
    _fill(im, 2, 3, 12, 4, rd_hi)
    _fill(im, 12, 3, 30, 13, wh_hi)

    # Crisp white Japanese postal mark `〒` inside crimson block (x=4..10, y=4..12)
    _fill(im, 4, 4, 10, 5, wh_hi)   # top horizontal bar
    _fill(im, 4, 6, 10, 7, wh_hi)   # second horizontal bar
    _fill(im, 6, 7, 8, 12, wh_hi)   # vertical stem
    _set(im, 6, 11, wh_mid)

    # Bold postal crimson stripe & dark lettering bars on white fascia
    _fill(im, 13, 4, 29, 6, rd_mid)
    _fill(im, 14, 7, 27, 9, nv_dk)
    _set(im, 17, 7, wh_hi)
    _set(im, 22, 8, wh_hi)
    _fill(im, 13, 10, 29, 12, rd_mid)
    _fill(im, 13, 12, 29, 13, rd_dk)

    # Lower shadow lip
    _fill(im, 2, 14, 30, 15, rd_out)
    return im


def _make_m008_door_firebay_2x1() -> Image.Image:
    """32x16 Wide Japanese fire-station / depot overhead vehicle bay door with hazard jambs."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_lo, st_mid, st_hi = rc("steel", 0), rc("steel", 2), rc("steel", 4), rc("steel", 6)
    rd_out, rd_dk, rd_mid, rd_hi = rc("red", 0), rc("red", 1), rc("red", 3), rc("red", 4)
    as_dk, as_lo, as_mid = rc("asphalt", 0), rc("asphalt", 1), rc("asphalt", 2)
    yl_hi, or_hi = rc("yellow", 4), rc("orange", 4)
    wh_hi = rc("white", 6)

    # Red fire-station header canopy & emergency light bar (y=0..4)
    _fill(im, 0, 0, 32, 4, rd_out)
    _fill(im, 1, 1, 31, 3, rd_mid)
    _fill(im, 1, 1, 31, 2, rd_hi)
    # Twin glowing warning beacons on header
    _fill(im, 4, 1, 8, 3, or_hi)
    _set(im, 5, 1, yl_hi)
    _fill(im, 24, 1, 28, 3, or_hi)
    _set(im, 25, 1, yl_hi)
    _fill(im, 13, 1, 19, 3, wh_hi)
    _fill(im, 14, 2, 18, 3, rd_dk)
    _fill(im, 0, 3, 32, 4, st_out)

    # Left & right safety chevron jambs (x=0..4, x=28..32, y=4..16)
    _fill(im, 0, 4, 4, 16, st_out)
    _fill(im, 28, 4, 32, 16, st_out)
    for y in range(4, 15):
        c1 = yl_hi if (y // 2) % 2 == 0 else as_lo
        c2 = as_lo if (y // 2) % 2 == 0 else yl_hi
        _set(im, 1, y, c1)
        _set(im, 2, y, c2)
        _set(im, 29, y, c1)
        _set(im, 30, y, c2)

    # Raised corrugated steel shutter slats at top of bay (x=4..28, y=4..8)
    for y in range(4, 8):
        col = st_hi if y % 2 == 0 else st_mid
        _fill(im, 4, y, 28, y + 1, col)
    _fill(im, 4, 7, 28, 8, st_lo)

    # Deep shadowed interior engine bay (x=4..28, y=8..15)
    _fill(im, 4, 8, 28, 15, as_dk)
    _fill(im, 5, 9, 27, 14, as_lo)
    # Subtle silhouette of parked red fire-engine cab & headlights inside bay
    _fill(im, 9, 9, 23, 14, rd_dk)
    _fill(im, 10, 10, 22, 13, rd_mid)
    _fill(im, 11, 10, 21, 11, rc("glass", 4))  # windshield glint
    _fill(im, 10, 12, 12, 13, yl_hi)          # left headlight
    _fill(im, 20, 12, 22, 13, yl_hi)          # right headlight
    _fill(im, 13, 12, 19, 13, st_hi)          # chrome bumper grille

    # Ground concrete threshold flush at y=15
    _fill(im, 0, 15, 32, 16, as_mid)
    _fill(im, 4, 15, 28, 16, st_lo)
    return im


def _make_m008_door_ticket_2x1() -> Image.Image:
    """32x16 Japanese train station automatic entrance & IC ticket-gate concourse portal."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_lo, st_mid, st_hi = rc("steel", 0), rc("steel", 2), rc("steel", 4), rc("steel", 6)
    gr_dk, gr_mid, gr_hi = rc("green", 1), rc("green", 3), rc("green", 4)
    gl_lo, gl_mid, gl_hi = rc("glass", 2), rc("glass", 4), rc("glass", 6)
    cr_mid, cr_hi = rc("cream", 3), rc("cream", 5)
    nv_dk, nv_mid = rc("navy", 1), rc("navy", 3)
    tl_hi = rc("teal", 5)
    wh_hi = rc("white", 6)

    # Modern station steel-and-green header fascia (y=0..4)
    _fill(im, 0, 0, 32, 4, st_out)
    _fill(im, 1, 1, 31, 3, wh_hi)
    _fill(im, 1, 2, 31, 3, gr_mid)
    _fill(im, 2, 1, 30, 2, gr_hi)
    _fill(im, 11, 1, 21, 2, wh_hi)  # illuminated entrance header strip
    _fill(im, 0, 3, 32, 4, gr_dk)

    # Outer stainless-steel portal piers (x=0..3, x=29..32)
    _fill(im, 0, 4, 3, 16, st_out)
    _fill(im, 1, 4, 2, 15, st_hi)
    _fill(im, 29, 4, 32, 16, st_out)
    _fill(im, 30, 4, 31, 15, st_mid)

    # Warm lit station concourse interior behind wide sliding glass doors (x=3..29, y=4..15)
    _fill(im, 3, 4, 29, 15, cr_mid)
    _fill(im, 5, 5, 27, 13, cr_hi)
    # Recessed sliding glass side panels at left & right
    _fill(im, 3, 4, 7, 15, gl_lo)
    _fill(im, 4, 5, 6, 14, gl_mid)
    _set(im, 4, 6, gl_hi)
    _fill(im, 25, 4, 29, 15, gl_lo)
    _fill(im, 26, 5, 28, 14, gl_mid)
    _set(im, 26, 6, gl_hi)

    # Overhead concourse LED guidance board inside portal (y=5..7)
    _fill(im, 9, 5, 23, 7, nv_dk)
    _fill(im, 10, 6, 15, 7, gr_hi)
    _fill(im, 17, 6, 22, 7, rc("orange", 4))

    # Three iconic Japanese automatic IC ticket gates (kaisatsu) at x=7..10, 14..18, 22..25
    for gx0, gx1 in ((7, 10), (14, 18), (22, 25)):
        _fill(im, gx0, 9, gx1, 15, st_out)
        _fill(im, gx0 + 1, 9, gx1 - 1, 14, st_hi)
        _fill(im, gx0 + 1, 10, gx1 - 1, 11, tl_hi)  # glowing IC card touch pad
        _fill(im, gx0 + 1, 12, gx1 - 1, 14, nv_mid)

    # Bright tactile floor guide strip & concrete threshold (y=14..15)
    _fill(im, 3, 14, 29, 15, rc("yellow", 4))
    _fill(im, 0, 15, 32, 16, st_lo)
    return im


def _make_m008_prop_clock_tower_2x2() -> Image.Image:
    """32x32 Grounded 3/4 Japanese heritage station/civic rooftop clock cupola (tokeidai)."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    st_out, st_lo, st_mid, st_hi = rc("steel", 0), rc("steel", 2), rc("steel", 4), rc("steel", 6)
    tl_out, tl_dk, tl_mid, tl_hi = rc("teal", 0), rc("teal", 1), rc("teal", 3), rc("teal", 4)
    md_hi = rc("midori", 6)
    wh_lo, wh_mid, wh_hi = rc("white", 2), rc("white", 4), rc("white", 6)
    cn_lo, cn_mid = rc("concrete", 2), rc("concrete", 4)
    nv_out = rc("navy", 0)
    yl_mid, yl_hi = rc("yellow", 3), rc("yellow", 5)

    # Brass spire finial at top (x=15..17, y=0..4)
    _fill(im, 15, 0, 17, 4, yl_mid)
    _set(im, 15, 0, yl_hi)
    _set(im, 15, 1, yl_hi)

    # Patinated copper stepped pyramidal cupola roof (y=3..11)
    for dy, half_w in ((3, 3), (4, 5), (5, 7), (6, 9), (7, 10), (8, 12), (9, 13), (10, 14)):
        x0, x1 = 16 - half_w, 16 + half_w
        _fill(im, x0, dy, x1, dy + 1, tl_out)
        if half_w >= 4:
            _fill(im, x0 + 1, dy, x1 - 1, dy + 1, tl_mid)
            # Top-left bright copper patina sheen
            _fill(im, x0 + 1, dy, 16, dy + 1, tl_hi if dy % 2 == 0 else md_hi)
            # Right shadow slope
            _fill(im, 19, dy, x1 - 1, dy + 1, tl_dk)
    # Crisp roof cornice fascia (y=10..12)
    _fill(im, 2, 10, 30, 12, st_out)
    _fill(im, 3, 10, 29, 11, wh_hi)

    # Stone-and-white clock housing body (x=4..28, y=12..27)
    _fill(im, 4, 12, 28, 27, st_out)
    _fill(im, 5, 12, 27, 26, wh_mid)
    # Top-left sunlit face + stone pilasters on left/right corners
    _fill(im, 5, 12, 8, 26, wh_hi)
    _fill(im, 24, 12, 27, 26, wh_lo)
    _fill(im, 8, 12, 24, 14, cn_mid)  # cornice shadow band

    # Circular clock face bezel & dial centered at (16, 19), radius 5
    for y in range(13, 26):
        for x in range(10, 23):
            d2 = (x - 16) ** 2 + (y - 19) ** 2
            if d2 <= 28:
                _set(im, x, y, st_out)
            if d2 <= 20:
                _set(im, x, y, wh_hi)
    # 12/3/6/9 hour tick marks
    for tx, ty in ((16, 15), (16, 23), (12, 19), (20, 19)):
        _set(im, tx, ty, nv_out)
    # Crisp 10:10 clock hands + gold pivot
    for hx, hy in ((15, 18), (14, 17), (17, 18), (18, 17), (19, 16)):
        _set(im, hx, hy, nv_out)
    _set(im, 16, 19, yl_hi)

    # Grounded stepped stone plinth base flush to y=31 (x=2..30, y=26..32)
    _fill(im, 3, 26, 29, 29, st_out)
    _fill(im, 4, 27, 28, 28, wh_hi)
    _fill(im, 2, 28, 30, 31, st_out)
    _fill(im, 3, 29, 29, 30, cn_mid)
    _fill(im, 3, 30, 29, 31, cn_lo)
    _fill(im, 2, 31, 30, 32, st_out)
    return im


def build_bespoke_parts() -> list[str]:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    parts: dict[str, Image.Image] = {
        "m008_sign_station_2x1": _make_m008_sign_station_2x1(),
        "m008_sign_koban_1x1": _make_m008_sign_koban_1x1(),
        "m008_sign_post_2x1": _make_m008_sign_post_2x1(),
        "m008_door_firebay_2x1": _make_m008_door_firebay_2x1(),
        "m008_door_ticket_2x1": _make_m008_door_ticket_2x1(),
        "m008_prop_clock_tower_2x2": _make_m008_prop_clock_tower_2x2(),
    }
    created: list[str] = []
    for pid, im in parts.items():
        _check_single_component(im, pid)
        verify_modern_part(im, pid)
        save_modern_part(im, PARTS_DIR / f"{pid}.png")
        created.append(pid)
    return created


# ---------------------------------------------------------------------------
# Modular Structural Macro Helpers
# ---------------------------------------------------------------------------

def add_deck(stamps: list[dict[str, Any]], prefix: str, x: int, y: int, w: int, h: int) -> None:
    """Emit a 9-slice flat roof deck (strictly >= 2 roof rows)."""
    assert h >= 2 and w >= 2, f"deck {prefix} must be >= 2x2, got {w}x{h}"
    stamps.append({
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
    })


def add_sloped_roof(stamps: list[dict[str, Any]], prefix: str, x: int, y: int, w: int, h: int) -> None:
    """Emit a 3/4 sloped roof (ridge + optional slope rows + eave; strictly >= 2 rows)."""
    assert h >= 2 and w >= 2, f"sloped roof {prefix} must be >= 2x2, got {w}x{h}"
    stamps.append({
        "macro": "wall_span",
        "x": x,
        "y": y,
        "w": w,
        "left": f"{prefix}_ridge_l",
        "mids": [f"{prefix}_ridge_m"],
        "right": f"{prefix}_ridge_r",
    })
    for ry in range(y + 1, y + h - 1):
        stamps.append({
            "macro": "wall_span",
            "x": x,
            "y": ry,
            "w": w,
            "left": f"{prefix}_slope_l",
            "mids": [f"{prefix}_slope_mA", f"{prefix}_slope_mB"],
            "right": f"{prefix}_slope_r",
        })
    stamps.append({
        "macro": "wall_span",
        "x": x,
        "y": y + h - 1,
        "w": w,
        "left": f"{prefix}_eave_l",
        "mids": [f"{prefix}_eave_m"],
        "right": f"{prefix}_eave_r",
    })


def add_walls(
    stamps: list[dict[str, Any]],
    prefix: str,
    x: int,
    y: int,
    w: int,
    h: int,
    *,
    gf_bottom: bool = True,
) -> None:
    """Emit stacked wall rows with ground-floor plinth on the bottom row."""
    assert h >= 1 and w >= 2, f"walls {prefix} must be >= 2x1, got {w}x{h}"
    for i in range(h):
        ry = y + i
        if gf_bottom and i == h - 1:
            stamps.append({
                "macro": "wall_span",
                "x": x,
                "y": ry,
                "w": w,
                "left": f"{prefix}_gf_l",
                "mids": [f"{prefix}_gf_m"],
                "right": f"{prefix}_gf_r",
            })
        else:
            stamps.append({
                "macro": "wall_span",
                "x": x,
                "y": ry,
                "w": w,
                "left": f"{prefix}_l",
                "mids": [f"{prefix}_mA", f"{prefix}_mB"],
                "right": f"{prefix}_r",
            })


def stamp(stamps: list[dict[str, Any]], part: str, x: int, y: int) -> None:
    stamps.append({"part": part, "x": x, "y": y})


# ---------------------------------------------------------------------------
# 20 Distinct Japanese Transit & Public-Service Buildings
# ---------------------------------------------------------------------------

def build_20_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Suburban JR Wooden Station House (8x6)
    s: list[dict[str, Any]] = []
    add_sloped_roof(s, "jp_roof_kawara", 0, 0, 8, 3)
    add_walls(s, "jp_wall_machiya", 0, 3, 8, 3)
    for wx in (1, 6):
        stamp(s, "jp_win_shoji", wx, 3)
        stamp(s, "jp_win_lattice", wx, 4)
    stamp(s, "m008_sign_station_2x1", 3, 3)
    stamp(s, "jp_awning_green_2x1", 3, 4)
    stamp(s, "jp_win_shop_2x1", 1, 5)
    stamp(s, "m008_door_ticket_2x1", 3, 5)
    stamp(s, "jp_prop_vending_1x1", 5, 5)
    stamp(s, "jp_prop_vending_1x1", 6, 5)
    buildings.append({
        "id": "m008_jr_wooden_station",
        "nameKo": "교외 목조 JR 역사",
        "nameEn": "Suburban JR Wooden Station House",
        "category": "transit",
        "style": "jp_traditional_transit",
        "interior": "station",
        "width": 8,
        "height": 6,
        "doorEvents": [{"x": 3, "y": 5, "w": 2, "h": 1}],
        "tags": ["역사", "기차역", "JR", "목조역", "전철역", "station", "jr-station", "wooden-station", "railway"],
        "stamps": s,
    })

    # 2. Modern Glass Commuter Station (12x7)
    s = []
    add_deck(s, "jp_deck_metal", 0, 0, 12, 3)
    stamp(s, "jp_prop_solar_2x1", 1, 1)
    stamp(s, "gl_prop_skylight_2x1", 4, 1)
    stamp(s, "gl_prop_skylight_2x1", 7, 1)
    stamp(s, "jp_prop_hvac", 10, 1)
    add_walls(s, "jp_wall_glass", 0, 3, 12, 4)
    for wx in range(1, 11):
        stamp(s, "jp_win_ribbon", wx, 3)
    for wx in (1, 2, 3, 4, 7, 8, 9, 10):
        stamp(s, "jp_win_ribbon", wx, 4)
    stamp(s, "m008_sign_station_2x1", 5, 4)
    for wx in (1, 2, 3, 8, 9, 10):
        stamp(s, "jp_win_casement_lit", wx, 5)
    stamp(s, "gl_awning_teal_2x1", 4, 5)
    stamp(s, "gl_awning_teal_2x1", 6, 5)
    stamp(s, "jp_win_shop_2x1", 1, 6)
    stamp(s, "jp_prop_vending_1x1", 3, 6)
    stamp(s, "m008_door_ticket_2x1", 4, 6)
    stamp(s, "m008_door_ticket_2x1", 6, 6)
    stamp(s, "jp_prop_vending_1x1", 8, 6)
    stamp(s, "jp_win_shop_2x1", 9, 6)
    buildings.append({
        "id": "m008_glass_commuter_station",
        "nameKo": "현대 유리 통근 전철역",
        "nameEn": "Modern Glass Commuter Station",
        "category": "transit",
        "style": "jp_modern_transit",
        "interior": "station",
        "width": 12,
        "height": 7,
        "doorEvents": [{"x": 4, "y": 6, "w": 4, "h": 1}],
        "tags": ["전철역", "통근역", "유리역사", "지하철", "역", "commuter-station", "train-station", "glass"],
        "stamps": s,
    })

    # 3. Tokyo Red-Brick Heritage Station (14x8)
    s = []
    # Stepped palace roofs: flanking copper-domed turrets (y=1..2) + central clock pavilion (y=0..2)
    add_deck(s, "jp_deck_metal", 0, 1, 4, 2)
    add_deck(s, "jp_deck_metal", 10, 1, 4, 2)
    add_deck(s, "jp_deck_conc", 4, 0, 6, 3)
    stamp(s, "gl_prop_dome_2x2", 1, 1)
    stamp(s, "gl_prop_dome_2x2", 11, 1)
    stamp(s, "m008_prop_clock_tower_2x2", 6, 0)
    add_walls(s, "jp_wall_brick", 0, 3, 14, 5)
    for ry in (3, 4):
        for wx in (1, 2, 4, 5, 8, 9, 11, 12):
            stamp(s, "gl_win_arched", wx, ry)
    stamp(s, "gl_sign_civic_2x1", 6, 3)
    for wx in (1, 2, 4, 5, 8, 9, 11, 12):
        stamp(s, "gl_win_arched", wx, 5)
    stamp(s, "m008_sign_station_2x1", 6, 5)
    for wx in (1, 2, 4, 5, 8, 9, 11, 12):
        stamp(s, "jp_win_casement_lit", wx, 6)
    stamp(s, "jp_awning_navy_2x1", 6, 6)
    stamp(s, "m008_door_ticket_2x1", 1, 7)
    stamp(s, "jp_win_casement_lit", 4, 7)
    stamp(s, "jp_win_casement_lit", 5, 7)
    stamp(s, "gl_door_civic_2x1", 6, 7)
    stamp(s, "jp_win_casement_lit", 8, 7)
    stamp(s, "jp_win_casement_lit", 9, 7)
    stamp(s, "m008_door_ticket_2x1", 11, 7)
    buildings.append({
        "id": "m008_tokyo_brick_station",
        "nameKo": "도쿄 적벽돌 근대 역사",
        "nameEn": "Tokyo Red-Brick Heritage Station",
        "category": "transit",
        "style": "jp_meiji_brick",
        "interior": "station",
        "width": 14,
        "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 6, "y": 7, "w": 2, "h": 1},
            {"x": 11, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["도쿄역", "적벽돌", "근대역사", "랜드마크", "기차역", "tokyo-station", "red-brick", "heritage-station"],
        "stamps": s,
    })

    # 4. Subway Entrance Kiosk (5x5)
    s = []
    add_deck(s, "jp_deck_metal", 0, 0, 5, 2)
    stamp(s, "gl_prop_skylight_2x1", 1, 0)
    stamp(s, "jp_prop_antenna", 3, 0)
    add_walls(s, "jp_wall_glass", 0, 2, 5, 3)
    stamp(s, "jp_sign_neon_v2_1x2", 0, 2)
    stamp(s, "m008_sign_station_2x1", 1, 2)
    stamp(s, "jp_win_ribbon", 3, 2)
    stamp(s, "jp_win_ribbon", 1, 3)
    stamp(s, "jp_win_ribbon", 2, 3)
    stamp(s, "jp_win_ribbon", 3, 3)
    stamp(s, "m008_door_ticket_2x1", 1, 4)
    stamp(s, "jp_prop_vending_1x1", 3, 4)
    buildings.append({
        "id": "m008_subway_entrance_kiosk",
        "nameKo": "지하철 출입구 키오스크",
        "nameEn": "Subway Entrance Kiosk",
        "category": "transit",
        "style": "jp_modern_transit",
        "interior": "station",
        "width": 5,
        "height": 5,
        "doorEvents": [{"x": 1, "y": 4, "w": 2, "h": 1}],
        "tags": ["지하철", "출입구", "지하철역", "메트로", "subway", "metro-entrance", "kiosk"],
        "stamps": s,
    })

    # 5. Highway Bus Terminal (12x7)
    s = []
    add_deck(s, "jp_deck_conc", 0, 0, 12, 3)
    stamp(s, "jp_prop_penthouse_2x2", 1, 0)
    stamp(s, "jp_prop_solar_2x1", 4, 1)
    stamp(s, "jp_prop_billboard_2x1", 7, 0)
    stamp(s, "jp_prop_hvac", 10, 1)
    add_walls(s, "jp_wall_tile", 0, 3, 12, 2, gf_bottom=False)
    add_walls(s, "gl_wall_civic_white", 0, 5, 12, 2, gf_bottom=True)
    for wx in range(1, 11):
        stamp(s, "jp_win_ribbon", wx, 3)
    for wx in (1, 2, 3, 4, 7, 8, 9, 10):
        stamp(s, "jp_win_ribbon", wx, 4)
    stamp(s, "m008_sign_station_2x1", 5, 4)
    stamp(s, "gl_awning_blue_2x1", 1, 5)
    stamp(s, "jp_win_casement_lit", 3, 5)
    stamp(s, "jp_win_casement_lit", 4, 5)
    stamp(s, "gl_awning_blue_2x1", 5, 5)
    stamp(s, "jp_win_casement_lit", 7, 5)
    stamp(s, "jp_win_casement_lit", 8, 5)
    stamp(s, "gl_awning_blue_2x1", 9, 5)
    stamp(s, "jp_door_shutter_2x1", 1, 6)
    stamp(s, "jp_prop_vending_1x1", 3, 6)
    stamp(s, "gl_door_terminal_2x1", 5, 6)
    stamp(s, "jp_prop_vending_1x1", 8, 6)
    stamp(s, "jp_door_shutter_2x1", 9, 6)
    buildings.append({
        "id": "m008_highway_bus_terminal",
        "nameKo": "고속버스 터미널",
        "nameEn": "Highway Bus Terminal",
        "category": "transit",
        "style": "jp_modern_transit",
        "interior": "terminal",
        "width": 12,
        "height": 7,
        "doorEvents": [{"x": 5, "y": 6, "w": 2, "h": 1}],
        "tags": ["버스터미널", "고속버스", "정류장", "터미널", "bus-terminal", "highway-bus", "transit"],
        "stamps": s,
    })

    # 6. Taxi Dispatch Office (7x5)
    s = []
    add_deck(s, "jp_deck_conc", 0, 0, 7, 2)
    stamp(s, "jp_prop_antenna", 1, 0)
    stamp(s, "jp_prop_billboard_2x1", 2, 0)
    stamp(s, "jp_prop_hvac", 5, 0)
    add_walls(s, "jp_wall_stucco", 0, 2, 7, 3)
    stamp(s, "jp_win_casement_lit", 1, 2)
    stamp(s, "jp_win_casement_lit", 2, 2)
    stamp(s, "jp_sign_horiz_2x1", 4, 2)
    stamp(s, "jp_win_casement", 1, 3)
    stamp(s, "jp_win_casement", 2, 3)
    stamp(s, "jp_awning_navy_2x1", 4, 3)
    stamp(s, "jp_door_konbini_2x1", 1, 4)
    stamp(s, "jp_door_shutter_2x1", 4, 4)
    buildings.append({
        "id": "m008_taxi_dispatch_office",
        "nameKo": "택시 배차 영업소",
        "nameEn": "Taxi Dispatch Office",
        "category": "transit",
        "style": "jp_showa_commercial",
        "interior": "office",
        "width": 7,
        "height": 5,
        "doorEvents": [{"x": 1, "y": 4, "w": 2, "h": 1}],
        "tags": ["택시", "영업소", "차고지", "배차", "taxi", "taxi-office", "dispatch"],
        "stamps": s,
    })

    # 7. Multi-Story Bicycle Parking Building (7x8)
    s = []
    add_deck(s, "jp_deck_metal", 0, 0, 7, 2)
    stamp(s, "jp_prop_solar_2x1", 1, 0)
    stamp(s, "jp_prop_solar_2x1", 4, 0)
    add_walls(s, "gl_wall_industrial", 0, 2, 7, 6)
    for ry in (2, 3, 4, 5):
        for wx in (1, 2, 3, 4):
            stamp(s, "jp_win_ribbon", wx, ry)
    stamp(s, "jp_sign_neon_v2_1x2", 5, 2)
    stamp(s, "jp_sign_neon_v2_1x2", 5, 4)
    stamp(s, "jp_win_casement", 1, 6)
    stamp(s, "jp_awning_green_2x1", 2, 6)
    stamp(s, "jp_win_casement_lit", 5, 6)
    stamp(s, "jp_win_casement_lit", 1, 7)
    stamp(s, "m008_door_ticket_2x1", 2, 7)
    stamp(s, "jp_prop_vending_1x1", 5, 7)
    buildings.append({
        "id": "m008_bicycle_parking_tower",
        "nameKo": "다층 자전거 주차장",
        "nameEn": "Multi-Story Bicycle Parking Building",
        "category": "transit",
        "style": "jp_modern_transit",
        "interior": "garage",
        "width": 7,
        "height": 8,
        "doorEvents": [{"x": 2, "y": 7, "w": 2, "h": 1}],
        "tags": ["자전거주차장", "주차빌딩", "역앞", "주륜장", "bicycle-parking", "churinjo", "parking"],
        "stamps": s,
    })

    # 8. Koban Police Box (5x5)
    s = []
    add_sloped_roof(s, "jp_roof_blue", 0, 0, 5, 2)
    add_walls(s, "gl_wall_civic_white", 0, 2, 5, 3)
    stamp(s, "jp_win_casement_lit", 1, 2)
    stamp(s, "m008_sign_koban_1x1", 2, 2)
    stamp(s, "jp_win_casement_lit", 3, 2)
    stamp(s, "jp_win_shop_2x1", 1, 3)
    stamp(s, "jp_win_casement_lit", 3, 3)
    stamp(s, "jp_door_konbini_2x1", 1, 4)
    stamp(s, "jp_win_casement_lit", 3, 4)
    buildings.append({
        "id": "m008_koban_police_box",
        "nameKo": "일본 파출소·코반",
        "nameEn": "Koban Police Box",
        "category": "police",
        "style": "jp_civic",
        "interior": "koban",
        "width": 5,
        "height": 5,
        "doorEvents": [{"x": 1, "y": 4, "w": 2, "h": 1}],
        "tags": ["파출소", "코반", "경찰", "치안", "koban", "police-box", "police"],
        "stamps": s,
    })

    # 9. District Police Station (10x9)
    s = []
    add_deck(s, "jp_deck_conc", 0, 0, 10, 3)
    stamp(s, "jp_prop_penthouse_2x2", 1, 0)
    stamp(s, "gl_prop_helipad_3x3", 4, 0)
    stamp(s, "gl_prop_sat_dish", 8, 1)
    stamp(s, "jp_prop_antenna", 8, 0)
    add_walls(s, "gl_wall_civic_white", 0, 3, 10, 6)
    for ry in (3, 4, 5):
        for wx in range(1, 9):
            stamp(s, "jp_win_casement_lit" if (wx + ry) % 3 == 0 else "jp_win_casement", wx, ry)
    for wx in (1, 2, 7, 8):
        stamp(s, "jp_win_casement", wx, 6)
    stamp(s, "gl_sign_civic_2x1", 4, 6)
    for wx in (1, 2, 7, 8):
        stamp(s, "jp_win_casement_lit", wx, 7)
    stamp(s, "m008_sign_koban_1x1", 3, 7)
    stamp(s, "gl_awning_blue_2x1", 4, 7)
    stamp(s, "m008_sign_koban_1x1", 6, 7)
    stamp(s, "jp_door_shutter_2x1", 1, 8)
    stamp(s, "gl_door_civic_2x1", 4, 8)
    stamp(s, "jp_door_shutter_2x1", 7, 8)
    buildings.append({
        "id": "m008_district_police_station",
        "nameKo": "구 경찰서 본청",
        "nameEn": "District Police Station",
        "category": "police",
        "style": "jp_civic",
        "interior": "police_station",
        "width": 10,
        "height": 9,
        "doorEvents": [{"x": 4, "y": 8, "w": 2, "h": 1}],
        "tags": ["경찰서", "경찰청", "치안", "공공기관", "police-station", "police-hq", "civic"],
        "stamps": s,
    })

    # 10. Fire Station with Engine Bays (11x8)
    s = []
    # Right drill/hose watchtower (x=8..10, y=0..7) + Left 2-bay engine house (x=0..7, y=2..7)
    add_deck(s, "jp_deck_conc", 8, 0, 3, 2)
    stamp(s, "jp_prop_antenna", 9, 0)
    add_walls(s, "jp_wall_tile", 8, 2, 3, 6)
    add_deck(s, "jp_deck_conc", 0, 2, 8, 2)
    stamp(s, "jp_prop_hvac", 1, 2)
    stamp(s, "jp_prop_solar_2x1", 3, 2)
    stamp(s, "jp_prop_tank", 6, 2)
    add_walls(s, "gl_wall_civic_white", 0, 4, 8, 4)
    for ry in (2, 3, 4, 5, 6):
        stamp(s, "jp_win_casement_lit" if ry % 2 == 0 else "jp_win_casement", 9, ry)
    for wx in range(1, 7):
        stamp(s, "jp_win_ribbon", wx, 4)
    for wx in (1, 2, 5, 6):
        stamp(s, "jp_win_casement_lit", wx, 5)
    stamp(s, "jp_sign_horiz_2x1", 3, 5)
    stamp(s, "jp_awning_red_2x1", 1, 6)
    stamp(s, "jp_win_casement", 3, 6)
    stamp(s, "jp_win_casement", 4, 6)
    stamp(s, "jp_awning_red_2x1", 5, 6)
    stamp(s, "m008_door_firebay_2x1", 1, 7)
    stamp(s, "m008_door_firebay_2x1", 5, 7)
    stamp(s, "jp_door_apt_1x1", 9, 7)
    buildings.append({
        "id": "m008_fire_station_hq",
        "nameKo": "소방서 차고·망루 본부",
        "nameEn": "Fire Station with Engine Bays",
        "category": "fire",
        "style": "jp_civic",
        "interior": "fire_station",
        "width": 11,
        "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 5, "y": 7, "w": 2, "h": 1},
            {"x": 9, "y": 7, "w": 1, "h": 1},
        ],
        "tags": ["소방서", "소방차", "방재", "망루", "공공기관", "fire-station", "firehouse", "emergency"],
        "stamps": s,
    })

    # 11. Neighborhood Post Office (6x6)
    s = []
    add_deck(s, "jp_deck_conc", 0, 0, 6, 2)
    stamp(s, "jp_prop_hvac", 1, 0)
    stamp(s, "jp_prop_solar_2x1", 3, 0)
    add_walls(s, "jp_wall_tile", 0, 2, 6, 4)
    for wx in (1, 2, 3, 4):
        stamp(s, "jp_win_casement", wx, 2)
    stamp(s, "jp_win_casement_lit", 1, 3)
    stamp(s, "m008_sign_post_2x1", 2, 3)
    stamp(s, "jp_win_casement_lit", 4, 3)
    stamp(s, "jp_win_casement", 1, 4)
    stamp(s, "jp_awning_red_2x1", 2, 4)
    stamp(s, "jp_win_casement", 4, 4)
    stamp(s, "jp_win_casement_lit", 1, 5)
    stamp(s, "jp_door_konbini_2x1", 2, 5)
    stamp(s, "jp_prop_vending_1x1", 4, 5)
    buildings.append({
        "id": "m008_neighborhood_post_office",
        "nameKo": "동네 우체국",
        "nameEn": "Neighborhood Post Office",
        "category": "post",
        "style": "jp_civic",
        "interior": "post_office",
        "width": 6,
        "height": 6,
        "doorEvents": [{"x": 2, "y": 5, "w": 2, "h": 1}],
        "tags": ["우체국", "우편", "유빈쿄쿠", "공공시설", "post-office", "japan-post", "mail"],
        "stamps": s,
    })

    # 12. Central Post Hub (12x9)
    s = []
    add_deck(s, "jp_deck_conc", 0, 0, 12, 3)
    stamp(s, "jp_prop_penthouse_2x2", 1, 0)
    stamp(s, "m008_prop_clock_tower_2x2", 5, 0)
    stamp(s, "jp_prop_solar_2x1", 8, 1)
    stamp(s, "jp_prop_hvac", 10, 1)
    add_walls(s, "gl_wall_civic_white", 0, 3, 12, 3, gf_bottom=False)
    add_walls(s, "jp_wall_tile", 0, 6, 12, 3, gf_bottom=True)
    for ry in (3, 4):
        for wx in range(1, 11):
            stamp(s, "jp_win_ribbon", wx, ry)
    for wx in range(1, 11):
        stamp(s, "jp_win_casement_lit" if wx % 2 == 0 else "jp_win_casement", wx, 5)
    stamp(s, "jp_sign_neon_v_1x2", 0, 4)
    for wx in (1, 2, 3, 4, 7, 8, 9, 10):
        stamp(s, "jp_win_casement", wx, 6)
    stamp(s, "m008_sign_post_2x1", 5, 6)
    stamp(s, "jp_win_shop_2x1", 1, 7)
    stamp(s, "jp_win_casement_lit", 3, 7)
    stamp(s, "jp_win_casement_lit", 4, 7)
    stamp(s, "jp_awning_red_2x1", 5, 7)
    stamp(s, "jp_win_casement_lit", 7, 7)
    stamp(s, "jp_win_casement_lit", 8, 7)
    stamp(s, "jp_win_shop_2x1", 9, 7)
    stamp(s, "gl_door_loading_2x1", 1, 8)
    stamp(s, "jp_prop_vending_1x1", 3, 8)
    stamp(s, "gl_door_civic_2x1", 5, 8)
    stamp(s, "jp_prop_vending_1x1", 8, 8)
    stamp(s, "gl_door_loading_2x1", 9, 8)
    buildings.append({
        "id": "m008_central_post_hub",
        "nameKo": "중앙 우체국·물류 허브",
        "nameEn": "Central Post Hub",
        "category": "post",
        "style": "jp_civic",
        "interior": "post_office",
        "width": 12,
        "height": 9,
        "doorEvents": [{"x": 5, "y": 8, "w": 2, "h": 1}],
        "tags": ["중앙우체국", "우편국", "물류허브", "공공기관", "central-post", "post-hub", "mail-center"],
        "stamps": s,
    })

    # 13. Ferry Terminal Hall (12x7)
    s = []
    # Flanking coastal teal sloped wings (y=2..3) + central glass observation bridge (y=0..6)
    add_sloped_roof(s, "gl_roof_teal", 0, 2, 3, 2)
    add_sloped_roof(s, "gl_roof_teal", 9, 2, 3, 2)
    add_walls(s, "gl_wall_civic_white", 0, 4, 3, 3)
    add_walls(s, "gl_wall_civic_white", 9, 4, 3, 3)
    add_deck(s, "jp_deck_metal", 3, 0, 6, 2)
    stamp(s, "gl_prop_sat_dish", 4, 0)
    stamp(s, "jp_prop_antenna", 7, 0)
    add_walls(s, "jp_wall_glass", 3, 2, 6, 5)
    for ry in (2, 3):
        for wx in (4, 5, 6, 7):
            stamp(s, "jp_win_ribbon", wx, ry)
    stamp(s, "jp_win_casement_lit", 1, 4)
    stamp(s, "jp_win_casement_lit", 10, 4)
    stamp(s, "jp_win_ribbon", 4, 4)
    stamp(s, "m008_sign_station_2x1", 5, 4)
    stamp(s, "jp_win_ribbon", 7, 4)
    stamp(s, "jp_win_casement", 1, 5)
    stamp(s, "jp_win_casement", 10, 5)
    stamp(s, "jp_win_casement_lit", 4, 5)
    stamp(s, "gl_awning_teal_2x1", 5, 5)
    stamp(s, "jp_win_casement_lit", 7, 5)
    stamp(s, "jp_door_apt_1x1", 1, 6)
    stamp(s, "jp_win_shop_2x1", 3, 6)
    stamp(s, "gl_door_terminal_2x1", 5, 6)
    stamp(s, "jp_win_shop_2x1", 7, 6)
    stamp(s, "jp_prop_vending_1x1", 10, 6)
    buildings.append({
        "id": "m008_ferry_terminal_hall",
        "nameKo": "항구 페리 여객터미널",
        "nameEn": "Ferry Terminal Hall",
        "category": "transit",
        "style": "jp_maritime_transit",
        "interior": "terminal",
        "width": 12,
        "height": 7,
        "doorEvents": [{"x": 5, "y": 6, "w": 2, "h": 1}],
        "tags": ["페리터미널", "여객터미널", "항구", "선착장", "ferry-terminal", "port", "maritime"],
        "stamps": s,
    })

    # 14. Monorail Station Building (10x9)
    s = []
    add_deck(s, "gl_deck_steel", 0, 0, 10, 3)
    stamp(s, "gl_prop_skylight_2x1", 1, 1)
    stamp(s, "gl_prop_skylight_2x1", 4, 1)
    stamp(s, "gl_prop_skylight_2x1", 7, 1)
    stamp(s, "jp_prop_antenna", 8, 0)
    add_walls(s, "jp_wall_glass", 0, 3, 10, 3, gf_bottom=False)
    add_walls(s, "gl_wall_civic_white", 0, 6, 10, 3, gf_bottom=True)
    for ry in (3, 4):
        for wx in range(1, 9):
            stamp(s, "jp_win_ribbon", wx, ry)
    for wx in (1, 2, 3, 6, 7, 8):
        stamp(s, "jp_win_ribbon", wx, 5)
    stamp(s, "m008_sign_station_2x1", 4, 5)
    for wx in (1, 2, 3, 6, 7, 8):
        stamp(s, "jp_win_casement_lit", wx, 6)
    stamp(s, "gl_sign_civic_2x1", 4, 6)
    stamp(s, "jp_win_shop_2x1", 1, 7)
    stamp(s, "gl_awning_blue_2x1", 4, 7)
    stamp(s, "jp_win_shop_2x1", 7, 7)
    stamp(s, "jp_win_shop_2x1", 1, 8)
    stamp(s, "jp_prop_vending_1x1", 3, 8)
    stamp(s, "m008_door_ticket_2x1", 4, 8)
    stamp(s, "jp_prop_vending_1x1", 6, 8)
    stamp(s, "jp_win_shop_2x1", 7, 8)
    buildings.append({
        "id": "m008_monorail_station",
        "nameKo": "모노레일 고가 역사",
        "nameEn": "Monorail Station Building",
        "category": "transit",
        "style": "jp_modern_transit",
        "interior": "station",
        "width": 10,
        "height": 9,
        "doorEvents": [{"x": 4, "y": 8, "w": 2, "h": 1}],
        "tags": ["모노레일", "고가역사", "전철역", "경전철", "monorail", "elevated-station", "transit"],
        "stamps": s,
    })

    # 15. Tourist Info Pavilion (6x5)
    s = []
    add_sloped_roof(s, "jp_roof_copper", 0, 0, 6, 2)
    add_walls(s, "jp_wall_machiya", 0, 2, 6, 3)
    stamp(s, "jp_win_shoji", 1, 2)
    stamp(s, "gl_sign_civic_2x1", 2, 2)
    stamp(s, "jp_win_shoji", 4, 2)
    stamp(s, "jp_win_casement_lit", 1, 3)
    stamp(s, "jp_prop_lanterns_2x1", 2, 3)
    stamp(s, "jp_win_casement_lit", 4, 3)
    stamp(s, "jp_win_lattice", 1, 4)
    stamp(s, "jp_door_noren_2x1", 2, 4)
    stamp(s, "jp_prop_vending_1x1", 4, 4)
    buildings.append({
        "id": "m008_tourist_info_pavilion",
        "nameKo": "역앞 관광안내소 파빌리온",
        "nameEn": "Tourist Info Pavilion",
        "category": "civic",
        "style": "jp_traditional_civic",
        "interior": "lobby",
        "width": 6,
        "height": 5,
        "doorEvents": [{"x": 2, "y": 4, "w": 2, "h": 1}],
        "tags": ["관광안내소", "안내소", "파빌리온", "역앞", "tourist-info", "visitor-center", "pavilion"],
        "stamps": s,
    })

    # 16. Parcel Delivery Depot (10x6)
    s = []
    add_sloped_roof(s, "gl_roof_steel", 0, 0, 10, 2)
    add_walls(s, "gl_wall_industrial", 0, 2, 10, 4)
    stamp(s, "gl_win_factory_2x1", 1, 2)
    stamp(s, "gl_win_factory_2x1", 4, 2)
    stamp(s, "gl_win_factory_2x1", 7, 2)
    stamp(s, "jp_win_casement", 1, 3)
    stamp(s, "jp_win_casement", 2, 3)
    stamp(s, "jp_sign_horiz_2x1", 4, 3)
    stamp(s, "jp_win_casement", 7, 3)
    stamp(s, "jp_win_casement", 8, 3)
    stamp(s, "jp_win_casement_lit", 1, 4)
    stamp(s, "jp_awning_green_2x1", 4, 4)
    stamp(s, "jp_win_casement_lit", 8, 4)
    stamp(s, "gl_door_loading_2x1", 1, 5)
    stamp(s, "jp_door_konbini_2x1", 4, 5)
    stamp(s, "gl_door_loading_2x1", 7, 5)
    buildings.append({
        "id": "m008_parcel_delivery_depot",
        "nameKo": "택배 물류 집하장",
        "nameEn": "Parcel Delivery Depot",
        "category": "industrial",
        "style": "jp_industrial",
        "interior": "depot",
        "width": 10,
        "height": 6,
        "doorEvents": [{"x": 4, "y": 5, "w": 2, "h": 1}],
        "tags": ["택배", "물류", "집하장", "배송센터", "parcel-depot", "delivery", "logistics"],
        "stamps": s,
    })

    # 17. Parking Tower Garage (6x11)
    s = []
    add_deck(s, "jp_deck_conc", 0, 0, 6, 2)
    stamp(s, "jp_prop_hvac", 1, 0)
    stamp(s, "jp_prop_billboard_2x1", 3, 0)
    add_walls(s, "jp_wall_tile", 0, 2, 6, 9)
    for ry in (2, 3, 4, 5, 6, 7, 8):
        stamp(s, "jp_win_ribbon", 1, ry)
        stamp(s, "jp_win_ribbon", 2, ry)
    stamp(s, "jp_sign_neon_v2_1x2", 4, 2)
    stamp(s, "jp_sign_neon_v2_1x2", 4, 4)
    stamp(s, "jp_sign_neon_v2_1x2", 4, 6)
    stamp(s, "jp_win_casement_lit", 1, 9)
    stamp(s, "jp_awning_navy_2x1", 2, 9)
    stamp(s, "jp_door_apt_1x1", 1, 10)
    stamp(s, "m008_door_firebay_2x1", 2, 10)
    stamp(s, "jp_prop_vending_1x1", 4, 10)
    buildings.append({
        "id": "m008_parking_tower_garage",
        "nameKo": "기계식 타워 주차장",
        "nameEn": "Parking Tower Garage",
        "category": "transit",
        "style": "jp_modern_urban",
        "interior": "garage",
        "width": 6,
        "height": 11,
        "doorEvents": [{"x": 2, "y": 10, "w": 2, "h": 1}],
        "tags": ["주차타워", "기계식주차장", "주차장", "도심주차", "parking-tower", "garage", "parking"],
        "stamps": s,
    })

    # 18. Gas Station Canopy-Office (10x6)
    s = []
    add_deck(s, "jp_deck_metal", 0, 0, 10, 2)
    stamp(s, "jp_prop_solar_2x1", 1, 0)
    stamp(s, "jp_prop_billboard_2x1", 4, 0)
    stamp(s, "jp_prop_hvac", 8, 0)
    add_walls(s, "jp_wall_stucco", 0, 2, 10, 4)
    for wx in range(1, 9):
        stamp(s, "jp_win_ribbon", wx, 2)
    for wx in (1, 2, 7, 8):
        stamp(s, "jp_win_casement_lit", wx, 3)
    stamp(s, "jp_sign_horiz_2x1", 4, 3)
    stamp(s, "jp_awning_red_2x1", 1, 4)
    stamp(s, "jp_awning_red_2x1", 4, 4)
    stamp(s, "jp_awning_red_2x1", 7, 4)
    stamp(s, "m008_door_firebay_2x1", 1, 5)
    stamp(s, "jp_prop_vending_1x1", 3, 5)
    stamp(s, "jp_door_konbini_2x1", 4, 5)
    stamp(s, "jp_prop_vending_1x1", 6, 5)
    stamp(s, "jp_door_shutter_2x1", 7, 5)
    buildings.append({
        "id": "m008_gas_station_canopy",
        "nameKo": "도심 주유소·서비스 스테이션",
        "nameEn": "Gas Station Canopy-Office",
        "category": "commercial",
        "style": "jp_modern_commercial",
        "interior": "shop",
        "width": 10,
        "height": 6,
        "doorEvents": [{"x": 4, "y": 5, "w": 2, "h": 1}],
        "tags": ["주유소", "정비소", "세차장", "서비스스테이션", "gas-station", "petrol", "service-station"],
        "stamps": s,
    })

    # 19. Railway Depot Shed (13x7)
    s = []
    add_deck(s, "gl_deck_steel", 0, 0, 13, 3)
    stamp(s, "gl_prop_skylight_2x1", 2, 1)
    stamp(s, "gl_prop_skylight_2x1", 5, 1)
    stamp(s, "gl_prop_skylight_2x1", 8, 1)
    stamp(s, "gl_prop_cooling_tower_2x2", 10, 0)
    add_walls(s, "gl_wall_industrial", 0, 3, 13, 4)
    for wx in (1, 4, 7, 10):
        stamp(s, "gl_win_factory_2x1", wx, 3)
    stamp(s, "gl_win_factory_2x1", 1, 4)
    stamp(s, "m008_sign_station_2x1", 4, 4)
    stamp(s, "gl_win_factory_2x1", 7, 4)
    stamp(s, "gl_win_factory_2x1", 10, 4)
    stamp(s, "jp_win_casement_lit", 1, 5)
    stamp(s, "jp_win_casement_lit", 11, 5)
    stamp(s, "jp_door_apt_1x1", 1, 6)
    stamp(s, "m008_door_firebay_2x1", 2, 6)
    stamp(s, "gl_door_loading_2x1", 6, 6)
    stamp(s, "m008_door_firebay_2x1", 9, 6)
    buildings.append({
        "id": "m008_railway_depot_shed",
        "nameKo": "철도 차량기지 정비고",
        "nameEn": "Railway Depot Shed",
        "category": "industrial",
        "style": "jp_industrial_transit",
        "interior": "depot",
        "width": 13,
        "height": 7,
        "doorEvents": [
            {"x": 2, "y": 6, "w": 2, "h": 1},
            {"x": 6, "y": 6, "w": 2, "h": 1},
            {"x": 9, "y": 6, "w": 2, "h": 1},
        ],
        "tags": ["차량기지", "철도정비고", "전철차고", "철도", "railway-depot", "train-shed", "rail-yard"],
        "stamps": s,
    })

    # 20. Grand Shinkansen Terminal (15x10)
    s = []
    # Stepped 3-volume flagship terminal: central high concourse tower (x=3..11, y=0..9) + garden terrace wings (y=3..9)
    add_deck(s, "jp_deck_metal", 3, 0, 9, 3)
    stamp(s, "jp_prop_solar_2x1", 4, 1)
    stamp(s, "gl_prop_helipad_3x3", 6, 0)
    stamp(s, "jp_prop_solar_2x1", 9, 1)
    add_deck(s, "jp_deck_garden", 0, 3, 3, 2)
    add_deck(s, "jp_deck_garden", 12, 3, 3, 2)
    stamp(s, "jp_prop_hvac", 1, 3)
    stamp(s, "jp_prop_hvac", 13, 3)
    add_walls(s, "jp_wall_glass", 3, 3, 9, 5, gf_bottom=False)
    add_walls(s, "jp_wall_tile", 0, 5, 3, 3, gf_bottom=False)
    add_walls(s, "jp_wall_tile", 12, 5, 3, 3, gf_bottom=False)
    add_walls(s, "gl_wall_civic_white", 0, 8, 15, 2, gf_bottom=True)
    for ry in (3, 4, 5, 6):
        for wx in range(4, 11):
            stamp(s, "jp_win_ribbon", wx, ry)
    stamp(s, "jp_sign_neon_v2_1x2", 3, 4)
    stamp(s, "jp_sign_neon_v_1x2", 11, 4)
    for ry in (5, 6, 7):
        stamp(s, "jp_win_casement_lit", 1, ry)
        stamp(s, "jp_win_casement_lit", 13, ry)
    stamp(s, "jp_win_ribbon", 4, 7)
    stamp(s, "m008_sign_station_2x1", 5, 7)
    stamp(s, "jp_win_ribbon", 7, 7)
    stamp(s, "m008_sign_station_2x1", 8, 7)
    stamp(s, "jp_win_ribbon", 10, 7)
    stamp(s, "jp_win_casement_lit", 1, 8)
    stamp(s, "gl_awning_blue_2x1", 2, 8)
    stamp(s, "jp_win_casement_lit", 4, 8)
    stamp(s, "gl_awning_teal_2x1", 5, 8)
    stamp(s, "jp_win_casement_lit", 7, 8)
    stamp(s, "gl_awning_teal_2x1", 8, 8)
    stamp(s, "jp_win_casement_lit", 10, 8)
    stamp(s, "gl_awning_blue_2x1", 11, 8)
    stamp(s, "jp_win_casement_lit", 13, 8)
    stamp(s, "jp_win_casement_lit", 1, 9)
    stamp(s, "m008_door_ticket_2x1", 2, 9)
    stamp(s, "jp_prop_vending_1x1", 4, 9)
    stamp(s, "gl_door_terminal_2x1", 5, 9)
    stamp(s, "gl_door_terminal_2x1", 8, 9)
    stamp(s, "jp_prop_vending_1x1", 10, 9)
    stamp(s, "m008_door_ticket_2x1", 11, 9)
    stamp(s, "jp_win_casement_lit", 13, 9)
    buildings.append({
        "id": "m008_grand_shinkansen_terminal",
        "nameKo": "신칸센 대역사 터미널",
        "nameEn": "Grand Shinkansen Terminal",
        "category": "transit",
        "style": "jp_modern_landmark",
        "interior": "terminal",
        "width": 15,
        "height": 10,
        "doorEvents": [
            {"x": 2, "y": 9, "w": 2, "h": 1},
            {"x": 5, "y": 9, "w": 2, "h": 1},
            {"x": 8, "y": 9, "w": 2, "h": 1},
            {"x": 11, "y": 9, "w": 2, "h": 1},
        ],
        "tags": ["신칸센", "대역사", "중앙역", "고속철도", "터미널", "shinkansen", "bullet-train", "grand-terminal"],
        "stamps": s,
    })

    return buildings


def main() -> None:
    bespoke = build_bespoke_parts()
    print(f"[{PACK_ID}] Built {len(bespoke)} bespoke parts: {', '.join(bespoke)}")
    buildings = build_20_buildings()
    manifest = build_modern_pack(PACK_ID, PACK_CODE, REGION, PACK_TITLE, buildings)
    print(
        f"[{PACK_ID}] Complete: count={manifest['count']}, "
        f"uniqueTilesInPack={manifest['uniqueTilesInPack']}"
    )


if __name__ == "__main__":
    main()
