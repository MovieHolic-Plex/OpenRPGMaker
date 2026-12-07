"""Pack `m067_kp_civic_halls` — North Korean Municipal Halls, Courthouses, Diplomatic Quarters & Grand Hotels (20 distinct buildings).

Global Modern 2,000 (`modern_city`) pack for region `kp` (`packCode="m067"`).
Generates 6 bespoke strictly architectural `m067_*` 16px modular parts into:
  tiledata/modern-city/global2000/packs/m067_kp_civic_halls/parts/
and compiles 20 distinct North Korean municipal halls, marble courthouses, safety & fire
brigade stations, diplomatic villas, grand international hotels (twin-tower revolving-crown
hotel, riverside island tower, 1960s stone avenue hotel, foreign guest house), national bank,
trade ministry, urban planning institute, press & television broadcast centers, meteorology
observatory, municipal registry, customs harbor office, international conference center, and
grand jade-roofed stone civic palace via `build_modern_pack`.

Architectural scope:
  - Strictly architectural — ZERO political portraits, ZERO real slogans.
  - Locked `fable-city.json` palette (pv=0, av=0, #000000=0px, dark0Ratio<=0.32)
  - True 2-layer compilation (`pixelDiff=0`)
  - >= 2 roof rows on every roof segment
  - Grounded rooftop props only on solid roof cells (zero floating islands)
  - Flush bottom-row `doorEvents`, zero opening overlap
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

PACK_ID = "m067_kp_civic_halls"
PACK_CODE = "m067"
REGION = "kp"
TITLE = "북한 행정청사·국제호텔·공공기관 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# 6 Bespoke Strictly Architectural Civic & Grand Hotel Parts (`m067_*`)
# ---------------------------------------------------------------------------

def _check_single_8conn(im: Image.Image, pid: str) -> None:
    """Verify a bespoke part is a single grounded 8-connected mass (zero floating pixels)."""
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
                    if 0 <= ny < h:
                        for dx in (-1, 0, 1):
                            if dy == 0 and dx == 0:
                                continue
                            nx = x + dx
                            if 0 <= nx < w and mask[ny, nx] and not visited[ny, nx]:
                                visited[ny, nx] = True
                                q.append((ny, nx))
    assert comps == 1, f"{pid}: expected 1 connected component, found {comps}"


def make_m067_prop_revolving_crown_2x2() -> Image.Image:
    """Iconic Pyongyang twin-tower / riverside hotel revolving rooftop lounge crown (32x32, prop_addon)."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    st_out = rc("stone", 0)
    st_lo = rc("stone", 2)
    st_mid = rc("stone", 4)
    cr_mid = rc("cream", 4)
    cr_hi = rc("cream", 5)
    cr_top = rc("cream", 6)
    cw_lo = rc("coolwhite", 1)
    cw_mid = rc("coolwhite", 3)
    cw_top = rc("coolwhite", 5)
    tl_lo = rc("teal", 2)
    tl_mid = rc("teal", 4)
    tl_hi = rc("teal", 5)
    gl_dk = rc("glass", 1)
    gl_mid = rc("glass", 3)
    gl_hi = rc("glass", 5)
    gl_spec = rc("glass", 6)
    yl_lo = rc("yellow", 2)
    yl_mid = rc("yellow", 4)
    yl_hi = rc("yellow", 5)

    # Grounded circular concrete plinth collar (y=25..31, x=4..28)
    _fill(im, 4, 25, 28, 31, st_out)
    _fill(im, 5, 26, 27, 28, cr_hi)
    _fill(im, 5, 28, 27, 30, cr_mid)
    for bx in (8, 12, 16, 20, 24):
        _fill(im, bx, 27, bx + 1, 30, st_mid)
    _fill(im, 5, 30, 27, 31, st_lo)

    # Cantilevered cylindrical revolving panoramic lounge drum (y=13..26, x=2..30)
    _fill(im, 3, 13, 29, 26, st_out)
    _fill(im, 2, 15, 30, 24, st_out)
    # 3/4 elliptical top saucer roof of revolving restaurant (y=14..18)
    _fill(im, 4, 14, 28, 18, cw_top)
    _fill(im, 3, 15, 29, 17, cw_top)
    _fill(im, 6, 15, 26, 17, tl_hi)
    _fill(im, 8, 16, 24, 17, tl_mid)
    # Upper cornice lip + gilded trim rim
    _fill(im, 3, 17, 29, 18, cr_top)
    _fill(im, 3, 18, 29, 19, yl_mid)
    _fill(im, 4, 18, 20, 19, yl_hi)

    # Wraparound curved panoramic observation glass band (y=19..24)
    _fill(im, 3, 19, 29, 24, gl_dk)
    _fill(im, 4, 20, 28, 23, gl_mid)
    _fill(im, 4, 20, 18, 21, gl_hi)
    # Specular curved glass streaks + structural white mullions
    for mx in (6, 11, 16, 21, 26):
        _fill(im, mx, 19, mx + 1, 24, cw_top if mx < 18 else cw_mid)
    for sx in (8, 13, 18):
        _set(im, sx, 20, gl_spec)
        _set(im, sx + 1, 21, gl_hi)
    # Warm interior restaurant glow pips along bottom of glass
    for lx in (8, 13, 18, 23):
        _set(im, lx, 22, yl_hi)
        _set(im, lx + 1, 22, yl_mid)

    # Lower cantilevered pastel-teal soffit ring (y=24..26)
    _fill(im, 3, 24, 29, 25, tl_hi)
    _fill(im, 4, 25, 28, 26, tl_lo)

    # Upper mechanical lantern dome & architectural finial mast (y=3..14)
    _fill(im, 9, 9, 23, 15, st_out)
    _fill(im, 10, 10, 22, 12, cw_top)
    _fill(im, 10, 12, 22, 14, cr_hi)
    for gx in (11, 15, 19):
        _fill(im, gx, 11, gx + 2, 14, tl_lo)
        _set(im, gx, 11, tl_hi)
    # Tapered white & gold architectural beacon spire (y=2..9)
    _fill(im, 13, 6, 19, 10, st_out)
    _fill(im, 14, 7, 18, 9, cw_top)
    _fill(im, 16, 7, 18, 9, cw_lo)
    _fill(im, 14, 3, 18, 7, st_out)
    _fill(im, 15, 3, 17, 7, cw_top)
    _fill(im, 15, 1, 17, 4, yl_lo)
    _set(im, 15, 1, yl_hi)
    _set(im, 16, 2, yl_mid)
    return im


def make_m067_prop_portico_pediment_4x1() -> Image.Image:
    """Monumental granite neoclassical triangular civic pediment & dentil entablature (64x16, prop_addon)."""
    im = Image.new("RGBA", (64, 16), TRANSPARENT)
    st_out = rc("stone", 0)
    st_lo = rc("stone", 2)
    st_mid = rc("stone", 4)
    st_hi = rc("stone", 6)
    cr_mid = rc("cream", 4)
    cr_hi = rc("cream", 5)
    cr_top = rc("cream", 6)
    tl_lo = rc("teal", 2)
    tl_mid = rc("teal", 4)
    yl_lo = rc("yellow", 2)
    yl_mid = rc("yellow", 4)
    yl_hi = rc("yellow", 5)
    wh = rc("white", 6)

    # Full-width horizontal stone architrave & dentil cornice grounded at bottom (y=11..16)
    _fill(im, 1, 11, 63, 16, st_out)
    _fill(im, 2, 11, 62, 12, wh)
    _fill(im, 2, 12, 62, 14, cr_hi)
    for dx in range(4, 60, 4):
        _fill(im, dx, 13, dx + 2, 14, st_mid)
    _fill(im, 2, 14, 62, 15, st_lo)

    # Stepped neoclassical triangular gable pediment rising smoothly from x=2..62 to apex x=32, y=1
    for row_idx in range(10):
        y = 10 - row_idx  # y=10 down to y=1
        inset = 2 + row_idx * 3
        x0 = inset
        x1 = 64 - inset
        if x1 <= x0:
            break
        _fill(im, x0, y, x1, y + 1, st_out)
        if x1 - x0 >= 6:
            # Left sunlit raking cornice, right shaded raking cornice, recessed granite tympanum
            _fill(im, x0 + 1, y, x0 + 3, y + 1, wh if row_idx < 8 else cr_top)
            _fill(im, x1 - 3, y, x1 - 1, y + 1, st_hi if row_idx < 7 else cr_mid)
            if x1 - x0 >= 10:
                _fill(im, x0 + 3, y, x1 - 3, y + 1, cr_mid if y > 5 else cr_hi)

    # Strictly geometric architectural diamond-and-laurel relief in central tympanum (x=25..39, y=5..10)
    _fill(im, 26, 7, 38, 10, tl_lo)
    _fill(im, 28, 6, 36, 10, tl_mid)
    _fill(im, 30, 5, 34, 10, yl_lo)
    _fill(im, 31, 6, 33, 9, yl_hi)
    _set(im, 30, 7, yl_mid)
    _set(im, 33, 7, yl_mid)
    # Flanking geometric architectural horizontal rib accents in tympanum
    for bx in (17, 21, 41, 45):
        _fill(im, bx, 8, bx + 2, 10, st_hi)
        _set(im, bx, 8, wh)
    return im


def make_m067_prop_broadcast_mast_2x2() -> Image.Image:
    """Television broadcast & meteorology steel lattice mast with radar dish (32x32, prop_addon)."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    c_out = rc("concrete", 0)
    c_lo = rc("concrete", 2)
    c_mid = rc("concrete", 4)
    c_hi = rc("concrete", 6)
    s_out = rc("steel", 0)
    s_lo = rc("steel", 2)
    s_mid = rc("steel", 4)
    s_hi = rc("steel", 6)
    rd_lo = rc("red", 2)
    rd_mid = rc("red", 3)
    rd_hi = rc("red", 4)
    cw_mid = rc("coolwhite", 3)
    cw_top = rc("coolwhite", 5)
    wh = rc("white", 6)
    tl_mid = rc("teal", 3)

    # Grounded concrete transmitter shelter base (y=24..31, x=4..28)
    _fill(im, 4, 24, 28, 31, c_out)
    _fill(im, 5, 25, 27, 27, cw_top)
    _fill(im, 5, 27, 27, 30, c_hi)
    _fill(im, 6, 28, 11, 30, s_lo)
    _fill(im, 21, 28, 26, 30, s_lo)
    _fill(im, 13, 27, 19, 30, tl_mid)
    _fill(im, 5, 30, 27, 31, c_lo)

    # Tapered aviation-striped broadcast lattice tower (x=10..22 at y=24 -> x=15..17 at y=2)
    # Lower tripod legs & bracing (y=17..25)
    _fill(im, 10, 21, 22, 25, s_out)
    _fill(im, 11, 22, 21, 24, s_mid)
    _fill(im, 13, 22, 19, 24, rd_mid)
    _fill(im, 11, 17, 21, 21, s_out)
    _fill(im, 12, 18, 20, 20, cw_top)
    _fill(im, 14, 18, 18, 20, s_hi)

    # Middle dish collar & twin flanking microwave parabolic dishes (y=11..17)
    _fill(im, 12, 12, 20, 17, s_out)
    _fill(im, 13, 13, 19, 16, rd_hi)
    _fill(im, 15, 13, 19, 16, rd_lo)
    # Left parabolic dish attached directly to collar (x=6..13, y=12..18)
    _fill(im, 6, 13, 13, 18, s_out)
    _fill(im, 7, 14, 12, 17, cw_top)
    _fill(im, 8, 14, 10, 16, wh)
    _set(im, 9, 15, rd_mid)
    # Right microwave relay drum attached directly to collar (x=19..26, y=13..18)
    _fill(im, 19, 13, 26, 18, s_out)
    _fill(im, 20, 14, 25, 17, cw_mid)
    _fill(im, 21, 14, 24, 16, cw_top)
    _set(im, 22, 15, s_lo)

    # Upper tapered white-and-red spire shaft & cross-dipole arrays (y=1..12)
    _fill(im, 13, 8, 19, 12, s_out)
    _fill(im, 14, 9, 18, 11, cw_top)
    # Horizontal dipole crossbar at y=8..10
    _fill(im, 9, 9, 23, 10, s_out)
    _fill(im, 10, 8, 22, 9, s_hi)
    _fill(im, 14, 4, 18, 8, s_out)
    _fill(im, 15, 4, 17, 8, rd_hi)
    _fill(im, 15, 1, 17, 5, s_out)
    _fill(im, 15, 1, 16, 4, wh)
    _set(im, 16, 1, rd_hi)
    return im


def make_m067_door_firebay_2x1() -> Image.Image:
    """Fire brigade station twin red-steel engine bay apparatus doors (32x16, door_cavity)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("stone", 0)
    st_mid = rc("stone", 4)
    st_hi = rc("stone", 6)
    rd_out = rc("red", 0)
    rd_lo = rc("red", 1)
    rd_mid = rc("red", 3)
    rd_hi = rc("red", 4)
    gl_dk = rc("glass", 1)
    gl_mid = rc("glass", 3)
    gl_hi = rc("glass", 5)
    yl_mid = rc("yellow", 4)
    yl_hi = rc("yellow", 5)
    c_out = rc("concrete", 0)
    c_mid = rc("concrete", 3)

    # Heavy granite & concrete apparatus bay surround (flush to bottom y=16)
    _fill(im, 0, 1, 32, 16, st_out)
    _fill(im, 1, 1, 31, 3, st_hi)      # sunlit stone lintel
    _fill(im, 1, 3, 31, 4, yl_mid)     # yellow-amber safety clearance strip
    _fill(im, 2, 3, 18, 4, yl_hi)
    # Left, center, and right stone jamb piers
    _fill(im, 1, 4, 3, 15, st_mid)
    _fill(im, 15, 4, 17, 15, st_mid)
    _fill(im, 29, 4, 31, 15, st_mid)
    _fill(im, 1, 4, 2, 15, st_hi)
    _fill(im, 15, 4, 16, 15, st_hi)

    # Twin red folding steel fire-engine bay doors (x=3..15 and x=17..29, y=4..15)
    for bx0 in (3, 17):
        bx1 = bx0 + 12
        _fill(im, bx0, 4, bx1, 15, rd_out)
        _fill(im, bx0 + 1, 5, bx1 - 1, 15, rd_mid)
        # Upper glazed observation panes in door leaf (y=5..8)
        for gx in (bx0 + 2, bx0 + 7):
            _fill(im, gx, 5, gx + 3, 8, gl_dk)
            _fill(im, gx + 1, 6, gx + 2, 7, gl_hi)
            _set(im, gx + 2, 7, gl_mid)
        # Horizontal sectional door ribs (y=9, 11, 13)
        for ry in (9, 11, 13):
            _fill(im, bx0 + 1, ry, bx1 - 1, ry + 1, rd_lo)
            _fill(im, bx0 + 1, ry - 1, bx1 - 1, ry, rd_hi if ry == 9 else rd_mid)
        # Center vertical fold seam
        _fill(im, bx0 + 5, 5, bx0 + 7, 15, rd_lo)
        _set(im, bx0 + 5, 11, yl_hi)
        _set(im, bx0 + 6, 11, yl_mid)

    # Concrete apron threshold flush along bottom y=15
    _fill(im, 0, 15, 32, 16, c_out)
    _fill(im, 2, 15, 30, 16, c_mid)
    return im


def make_m067_prop_colonnade_loggia_2x1() -> Image.Image:
    """Monumental fluted granite colonnade gallery bay with warm-lit civic windows (32x16, prop_addon)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("stone", 0)
    st_lo = rc("stone", 2)
    st_mid = rc("stone", 4)
    cr_mid = rc("cream", 4)
    cr_hi = rc("cream", 5)
    cr_top = rc("cream", 6)
    wh = rc("white", 6)
    gl_dk = rc("glass", 1)
    gl_mid = rc("glass", 3)
    gl_hi = rc("glass", 5)
    yl_mid = rc("yellow", 4)
    yl_hi = rc("yellow", 5)

    # Top stone entablature beam & bottom balustrade plinth (y=0..3 and y=13..16)
    _fill(im, 0, 0, 32, 16, st_out)
    _fill(im, 0, 0, 32, 2, cr_top)
    _fill(im, 0, 2, 32, 3, st_lo)
    _fill(im, 0, 13, 32, 15, cr_hi)
    _fill(im, 0, 15, 32, 16, st_mid)

    # Recessed shadowed loggia glazing between columns (x=5..13 and x=19..27, y=3..13)
    for wx in (5, 19):
        _fill(im, wx, 3, wx + 8, 13, gl_dk)
        _fill(im, wx + 1, 4, wx + 7, 12, gl_mid)
        _fill(im, wx + 1, 4, wx + 4, 7, gl_hi)
        # Warm backlit civic interior accents & transom mullion
        _fill(im, wx + 2, 9, wx + 6, 11, yl_mid)
        _fill(im, wx + 2, 9, wx + 4, 10, yl_hi)
        _fill(im, wx, 7, wx + 8, 8, st_out)
        _fill(im, wx + 3, 3, wx + 5, 13, st_out)
        _fill(im, wx + 3, 4, wx + 4, 12, cr_mid)

    # 3 monumental fluted marble columns (x=0..5, x=13..19, x=27..32)
    for cx0, cw in ((0, 5), (13, 6), (27, 5)):
        cx1 = cx0 + cw
        # Capital & base moldings
        _fill(im, cx0, 3, cx1, 5, cr_top)
        _fill(im, cx0, 12, cx1, 14, cr_top)
        # Fluted shaft with sunlit left highlight, cream core, shaded right groove
        _fill(im, cx0 + 1, 5, cx1 - 1, 12, cr_hi)
        _fill(im, cx0 + 1, 5, cx0 + 2, 12, wh)
        if cw >= 6:
            _fill(im, cx0 + 3, 5, cx0 + 4, 12, st_mid)
        _fill(im, cx1 - 2, 5, cx1 - 1, 12, st_lo)
    return im


def make_m067_sign_hotel_gold_2x1() -> Image.Image:
    """Grand international hotel / diplomatic hall brushed-gold & deep-teal marble fascia plaque (32x16, prop_addon)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    tl_out = rc("teal", 0)
    tl_dk = rc("teal", 1)
    tl_mid = rc("teal", 2)
    tl_hi = rc("teal", 4)
    yl_lo = rc("yellow", 2)
    yl_mid = rc("yellow", 4)
    yl_hi = rc("yellow", 5)
    wh = rc("white", 6)

    # Brushed gold & deep teal architectural marble fascia board
    _fill(im, 1, 2, 31, 14, tl_out)
    _fill(im, 2, 3, 30, 13, yl_lo)
    _fill(im, 2, 3, 30, 4, yl_hi)
    _fill(im, 2, 12, 30, 13, yl_mid)
    _fill(im, 3, 4, 29, 12, tl_dk)
    _fill(im, 4, 5, 28, 11, tl_mid)

    # Purely geometric architectural diamond crest in center & horizontal gold pinstripe rhythm (zero text/slogans)
    _fill(im, 14, 6, 18, 10, yl_mid)
    _fill(im, 15, 5, 17, 11, yl_hi)
    _set(im, 15, 7, wh)
    _set(im, 16, 8, yl_lo)

    for bx in (5, 9, 20, 24):
        _fill(im, bx, 7, bx + 3, 9, yl_hi if bx in (5, 20) else yl_mid)
        _set(im, bx, 7, wh)
        _set(im, bx + 1, 9, tl_hi)

    # Grounded architectural mounting shadow bar
    _fill(im, 3, 14, 29, 15, tl_out)
    return im


def build_bespoke_parts() -> list[str]:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    specs = [
        ("m067_prop_revolving_crown_2x2", make_m067_prop_revolving_crown_2x2()),
        ("m067_prop_portico_pediment_4x1", make_m067_prop_portico_pediment_4x1()),
        ("m067_prop_broadcast_mast_2x2", make_m067_prop_broadcast_mast_2x2()),
        ("m067_door_firebay_2x1", make_m067_door_firebay_2x1()),
        ("m067_prop_colonnade_loggia_2x1", make_m067_prop_colonnade_loggia_2x1()),
        ("m067_sign_hotel_gold_2x1", make_m067_sign_hotel_gold_2x1()),
    ]
    ids: list[str] = []
    for pid, im in specs:
        _check_single_8conn(im, pid)
        save_modern_part(im, PARTS_DIR / f"{pid}.png", check_dark0=True)
        ids.append(pid)
    return ids


# ---------------------------------------------------------------------------
# Modular Stamp Composition Helpers
# ---------------------------------------------------------------------------

def add_deck(stamps: list[dict[str, Any]], deck: str, x: int, y: int, w: int, h: int) -> None:
    assert w >= 2 and h >= 2, f"Deck {deck} must be >= 2x2, got {w}x{h}"
    stamps.append({
        "macro": "deck_9slice",
        "x": x, "y": y, "w": w, "h": h,
        "nw": f"{deck}_nw", "n": f"{deck}_n", "ne": f"{deck}_ne",
        "w_edge": f"{deck}_w", "center": [f"{deck}_cA", f"{deck}_cB"], "e_edge": f"{deck}_e",
        "sw": f"{deck}_sw", "s": f"{deck}_s", "se": f"{deck}_se",
    })


def add_sloped_roof(stamps: list[dict[str, Any]], roof: str, x: int, y: int, w: int, h: int) -> None:
    assert w >= 2 and h >= 2, f"Sloped roof {roof} must have >= 2 rows, got {w}x{h}"
    stamps.append({
        "macro": "wall_span", "x": x, "y": y, "w": w,
        "left": f"{roof}_ridge_l", "mids": [f"{roof}_ridge_m"], "right": f"{roof}_ridge_r",
    })
    for ry in range(y + 1, y + h - 1):
        stamps.append({
            "macro": "wall_span", "x": x, "y": ry, "w": w,
            "left": f"{roof}_slope_l", "mids": [f"{roof}_slope_mA", f"{roof}_slope_mB"], "right": f"{roof}_slope_r",
        })
    stamps.append({
        "macro": "wall_span", "x": x, "y": y + h - 1, "w": w,
        "left": f"{roof}_eave_l", "mids": [f"{roof}_eave_m"], "right": f"{roof}_eave_r",
    })


def add_walls(stamps: list[dict[str, Any]], wall: str, x: int, y: int, w: int, h: int, ground_y: int) -> None:
    for ry in range(y, y + h):
        if ry == ground_y:
            stamps.append({
                "macro": "wall_span", "x": x, "y": ry, "w": w,
                "left": f"{wall}_gf_l", "mids": [f"{wall}_gf_m"], "right": f"{wall}_gf_r",
            })
        else:
            stamps.append({
                "macro": "wall_span", "x": x, "y": ry, "w": w,
                "left": f"{wall}_l", "mids": [f"{wall}_mA", f"{wall}_mB"], "right": f"{wall}_r",
            })


def put(stamps: list[dict[str, Any]], part: str, x: int, y: int) -> None:
    stamps.append({"part": part, "x": x, "y": y})


def put_row(stamps: list[dict[str, Any]], part: str, xs: list[int] | range, y: int) -> None:
    for cx in xs:
        stamps.append({"part": part, "x": cx, "y": y})


# ---------------------------------------------------------------------------
# 20 Distinct North Korean Municipal Halls, Courthouses, Diplomatic Quarters & Grand Hotels
# ---------------------------------------------------------------------------

def build_20_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Provincial Administrative Committee Stone Hall (14x9)
    st: list[dict[str, Any]] = []
    add_sloped_roof(st, "kp_roof_giwa", 0, 2, 14, 2)
    add_walls(st, "kp_wall_cream", 0, 4, 14, 5, ground_y=8)
    add_deck(st, "kp_deck_cream", 4, 0, 6, 2)
    add_walls(st, "kp_wall_cream", 4, 2, 6, 7, ground_y=8)
    # Grounded rooftop spire on upper deck + chimneys on sloped wings
    put(st, "kp_prop_spire_2x2", 6, 0)
    put(st, "kp_prop_chimney", 1, 2)
    put(st, "kp_prop_chimney", 12, 2)
    # Central classical pediment & colonnade loggia bays
    put(st, "m067_prop_portico_pediment_4x1", 5, 2)
    put(st, "m067_prop_colonnade_loggia_2x1", 5, 4)
    put(st, "m067_prop_colonnade_loggia_2x1", 7, 4)
    put_row(st, "kp_win_monument_arch", [1, 2, 3, 10, 11, 12], 4)
    put_row(st, "kp_win_monument_arch", [1, 2, 3, 5, 8, 10, 11, 12], 5)
    put(st, "kp_sign_civic_red_2x1", 6, 5)
    put_row(st, "kp_win_casement_lit", [1, 2, 3, 5, 6, 7, 8, 10, 11, 12], 6)
    put_row(st, "kp_win_casement", [1, 3, 5, 8, 10, 12], 7)
    put(st, "kp_prop_mosaic_2x1", 6, 7)
    # 3 flush bottom-row civic portals
    put(st, "kp_door_apt_2x1", 1, 8)
    put(st, "kp_win_casement_lit", 4, 8)
    put(st, "kp_door_colonnade_2x1", 6, 8)
    put(st, "kp_win_casement_lit", 9, 8)
    put(st, "kp_door_apt_2x1", 11, 8)
    buildings.append({
        "id": "m067_kp_provincial_admin_hall",
        "nameKo": "도 행정위원회 석조 청사",
        "nameEn": "Provincial Administrative Committee Stone Hall",
        "category": "civic",
        "style": "kp_monumental_granite_hall",
        "interior": "cityhall",
        "width": 14, "height": 9,
        "doorEvents": [
            {"x": 1, "y": 8, "w": 2, "h": 1},
            {"x": 6, "y": 8, "w": 2, "h": 1},
            {"x": 11, "y": 8, "w": 2, "h": 1},
        ],
        "tags": ["도청사", "행정위원회", "석조청사", "인민위원회", "지방청사", "provincial-hall", "admin-committee", "civic-hall", "civic"],
        "stamps": st,
    })

    # 2. County Municipal Office (8x7)
    st = []
    add_sloped_roof(st, "kp_roof_green", 0, 0, 8, 2)
    add_walls(st, "kp_wall_cream", 0, 2, 8, 5, ground_y=6)
    put(st, "kp_prop_chimney", 1, 0)
    put(st, "kp_prop_antenna", 6, 0)
    put_row(st, "kp_win_monument_arch", [1, 2, 5, 6], 2)
    put(st, "kp_prop_mosaic_2x1", 3, 2)
    put_row(st, "kp_win_casement_lit", [1, 2, 5, 6], 3)
    put(st, "kp_sign_civic_red_2x1", 3, 3)
    put_row(st, "kp_win_casement", [1, 2, 3, 4, 5, 6], 4)
    put_row(st, "kp_win_casement_lit", [1, 6], 5)
    put(st, "kp_awning_red_2x1", 3, 5)
    put(st, "kp_win_casement", 1, 6)
    put(st, "kp_door_colonnade_2x1", 3, 6)
    put(st, "kp_win_casement", 6, 6)
    buildings.append({
        "id": "m067_kp_county_municipal_office",
        "nameKo": "군 행정사무소 청사",
        "nameEn": "County Municipal Office",
        "category": "civic",
        "style": "kp_county_civic_green",
        "interior": "office",
        "width": 8, "height": 7,
        "doorEvents": [{"x": 3, "y": 6, "w": 2, "h": 1}],
        "tags": ["군청", "군행정사무소", "지방관공서", "청기와청사", "county-office", "municipal-office", "town-hall", "civic"],
        "stamps": st,
    })

    # 3. Marble-Column Courthouse (12x9)
    st = []
    add_deck(st, "kp_deck_cream", 0, 2, 12, 2)
    add_walls(st, "gl_wall_civic_white", 0, 4, 12, 5, ground_y=8)
    add_deck(st, "kp_deck_cream", 3, 0, 6, 2)
    add_walls(st, "gl_wall_civic_white", 3, 2, 6, 7, ground_y=8)
    put(st, "gl_prop_dome_2x2", 5, 0)
    put(st, "gl_prop_skylight_2x1", 1, 2)
    put(st, "gl_prop_skylight_2x1", 9, 2)
    put(st, "m067_prop_portico_pediment_4x1", 4, 2)
    # Piano nobile marble colonnade gallery
    put(st, "m067_prop_colonnade_loggia_2x1", 3, 4)
    put(st, "m067_prop_colonnade_loggia_2x1", 5, 4)
    put(st, "m067_prop_colonnade_loggia_2x1", 7, 4)
    put_row(st, "kp_win_monument_arch", [1, 10], 4)
    put_row(st, "kp_win_monument_arch", [1, 3, 4, 7, 8, 10], 5)
    put(st, "gl_sign_civic_2x1", 5, 5)
    put_row(st, "gl_win_arched", [1, 3, 4, 5, 6, 7, 8, 10], 6)
    put_row(st, "kp_win_casement_lit", [1, 3, 8, 10], 7)
    put(st, "m067_prop_colonnade_loggia_2x1", 5, 7)
    put(st, "gl_door_apt_1x1", 1, 8)
    put(st, "kp_win_monument_arch", 3, 8)
    put(st, "gl_door_civic_2x1", 5, 8)
    put(st, "kp_win_monument_arch", 8, 8)
    put(st, "gl_door_apt_1x1", 10, 8)
    buildings.append({
        "id": "m067_kp_marble_courthouse",
        "nameKo": "대리석 열주 재판소",
        "nameEn": "Marble-Column Courthouse",
        "category": "civic",
        "style": "kp_neoclassical_courthouse",
        "interior": "courthouse",
        "width": 12, "height": 9,
        "doorEvents": [
            {"x": 1, "y": 8, "w": 1, "h": 1},
            {"x": 5, "y": 8, "w": 2, "h": 1},
            {"x": 10, "y": 8, "w": 1, "h": 1},
        ],
        "tags": ["재판소", "법원", "대리석열주", "사법청사", "courthouse", "marble-columns", "judiciary", "neoclassical", "civic"],
        "stamps": st,
    })

    # 4. District Safety & Police Bureau (10x8)
    st = []
    add_deck(st, "kp_deck_conc", 0, 0, 10, 2)
    add_walls(st, "kp_wall_panel", 0, 2, 10, 6, ground_y=7)
    put(st, "kp_prop_hvac", 1, 0)
    put(st, "m067_prop_broadcast_mast_2x2", 4, 0)
    put(st, "kp_prop_solar_2x1", 7, 0)
    for ry in (2, 3):
        put_row(st, "kp_win_ribbon", [1, 2, 3, 4, 5, 6, 7, 8], ry)
    put_row(st, "kp_win_casement_lit", [1, 2, 7, 8], 4)
    put(st, "kp_sign_shop_blue_2x1", 4, 4)
    put_row(st, "kp_win_casement", [1, 2, 3, 4, 5, 6, 7, 8], 5)
    put_row(st, "kp_win_casement_lit", [1, 2, 7, 8], 6)
    put(st, "gl_awning_blue_2x1", 4, 6)
    put(st, "gl_door_apt_1x1", 1, 7)
    put(st, "kp_win_casement", 2, 7)
    put(st, "gl_door_civic_2x1", 4, 7)
    put(st, "kp_win_shop_2x1", 7, 7)
    buildings.append({
        "id": "m067_kp_district_safety_bureau",
        "nameKo": "구역 안전·치안국 청사",
        "nameEn": "District Safety & Police Bureau",
        "category": "civic",
        "style": "kp_precast_safety_bureau",
        "interior": "police",
        "width": 10, "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 1, "h": 1},
            {"x": 4, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["안전국", "치안국", "경찰서", "구역보안서", "safety-bureau", "police-bureau", "precinct", "civic"],
        "stamps": st,
    })

    # 5. Fire Brigade Station with Engine Doors (10x7)
    st = []
    # Main apparatus hall right (x=3..9, deck y=2..3, walls y=4..6)
    add_deck(st, "kp_deck_conc", 3, 2, 7, 2)
    add_walls(st, "kp_wall_panel", 3, 4, 7, 3, ground_y=6)
    # Left watch & hose-drying tower (x=0..3, deck y=0..1, coral walls y=2..6)
    add_deck(st, "kp_deck_conc", 0, 0, 4, 2)
    add_walls(st, "kp_wall_coral", 0, 2, 4, 5, ground_y=6)
    put(st, "kp_prop_hvac", 1, 0)
    put(st, "kp_prop_antenna", 2, 0)
    put(st, "kp_prop_solar_2x1", 5, 2)
    put(st, "kp_prop_tank", 8, 2)
    put_row(st, "kp_win_casement_lit", [1, 2], 2)
    put_row(st, "kp_win_casement", [1, 2], 3)
    put_row(st, "kp_win_ribbon", [4, 5, 6, 7, 8], 4)
    put(st, "kp_win_casement_lit", 1, 4)
    put(st, "kp_win_casement", 2, 4)
    put(st, "kp_sign_civic_red_2x1", 5, 5)
    put(st, "kp_win_casement_lit", 1, 5)
    put(st, "kp_win_casement_lit", 8, 5)
    # Twin flush crimson fire-engine apparatus doors + watchtower side door
    put(st, "gl_door_apt_1x1", 1, 6)
    put(st, "m067_door_firebay_2x1", 4, 6)
    put(st, "m067_door_firebay_2x1", 7, 6)
    buildings.append({
        "id": "m067_kp_fire_brigade_station",
        "nameKo": "시립 소방대 차고 청사",
        "nameEn": "Fire Brigade Station with Engine Doors",
        "category": "civic",
        "style": "kp_fire_brigade_hall",
        "interior": "firestation",
        "width": 10, "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 1, "h": 1},
            {"x": 4, "y": 6, "w": 2, "h": 1},
            {"x": 7, "y": 6, "w": 2, "h": 1},
        ],
        "tags": ["소방대", "소방서", "소방차고", "방화청사", "fire-brigade", "fire-station", "engine-house", "emergency", "civic"],
        "stamps": st,
    })

    # 6. Diplomatic Embassy Villa (9x7)
    st = []
    add_sloped_roof(st, "kp_roof_giwa", 0, 0, 9, 2)
    add_walls(st, "kp_wall_cream", 0, 2, 9, 5, ground_y=6)
    put(st, "kp_prop_chimney", 1, 0)
    put(st, "gl_prop_skylight_2x1", 3, 0)
    put(st, "kp_prop_chimney", 7, 0)
    put_row(st, "kp_win_monument_arch", [1, 2, 6, 7], 2)
    put(st, "m067_prop_colonnade_loggia_2x1", 3, 2)
    put_row(st, "kp_win_balc_sym", [1, 2, 6, 7], 3)
    put(st, "m067_sign_hotel_gold_2x1", 3, 3)
    put_row(st, "kp_win_casement_lit", [1, 2, 4, 6, 7], 4)
    put(st, "kp_awning_teal_2x1", 5, 5)
    put_row(st, "kp_win_casement", [1, 2], 5)
    put(st, "kp_win_shop_2x1", 1, 6)
    put(st, "kp_win_monument_arch", 3, 6)
    put(st, "kp_door_colonnade_2x1", 5, 6)
    put(st, "kp_win_casement_lit", 7, 6)
    buildings.append({
        "id": "m067_kp_diplomatic_embassy_villa",
        "nameKo": "외교단 대사관저 빌라",
        "nameEn": "Diplomatic Embassy Villa",
        "category": "civic",
        "style": "kp_diplomatic_quarter_villa",
        "interior": "mansion",
        "width": 9, "height": 7,
        "doorEvents": [{"x": 5, "y": 6, "w": 2, "h": 1}],
        "tags": ["대사관", "외교관저", "외교단지", "영사관", "embassy", "diplomatic-villa", "consulate", "civic"],
        "stamps": st,
    })

    # 7. Foreign Guest House Hotel (12x8)
    st = []
    add_sloped_roof(st, "kp_roof_green", 0, 2, 12, 2)
    add_walls(st, "kp_wall_cream", 0, 4, 12, 4, ground_y=7)
    add_sloped_roof(st, "kp_roof_green", 3, 0, 6, 2)
    add_walls(st, "kp_wall_mint", 3, 2, 6, 6, ground_y=7)
    put(st, "kp_prop_chimney", 1, 2)
    put(st, "kp_prop_chimney", 10, 2)
    put(st, "kp_prop_mosaic_2x1", 5, 2)
    put_row(st, "kp_win_monument_arch", [4, 7], 2)
    put_row(st, "kp_win_balc_sym", [4, 5, 6, 7], 3)
    put_row(st, "kp_win_balc_sym", [1, 2, 9, 10], 4)
    put(st, "m067_prop_colonnade_loggia_2x1", 4, 4)
    put(st, "m067_prop_colonnade_loggia_2x1", 6, 4)
    put_row(st, "kp_win_casement_lit", [1, 2, 4, 7, 9, 10], 5)
    put(st, "m067_sign_hotel_gold_2x1", 5, 5)
    put_row(st, "kp_win_casement", [1, 2, 9, 10], 6)
    put(st, "kp_awning_red_2x1", 5, 6)
    put(st, "kp_win_shop_2x1", 1, 7)
    put(st, "kp_door_colonnade_2x1", 5, 7)
    put(st, "kp_win_shop_2x1", 9, 7)
    buildings.append({
        "id": "m067_kp_foreign_guest_house",
        "nameKo": "대외 영빈관·초대소 호텔",
        "nameEn": "Foreign Guest House Hotel",
        "category": "hotel",
        "style": "kp_jade_guesthouse_hotel",
        "interior": "hotel",
        "width": 12, "height": 8,
        "doorEvents": [{"x": 5, "y": 7, "w": 2, "h": 1}],
        "tags": ["영빈관", "초대소", "외빈호텔", "청기와호텔", "guest-house", "state-hotel", "hospitality", "hotel"],
        "stamps": st,
    })

    # 8. Twin-Tower Koryo-Inspired International Hotel (14x13)
    st = []
    # Wide 3-story lobby podium (x=0..13, deck y=8..9, cream granite walls y=10..12)
    add_deck(st, "kp_deck_cream", 0, 8, 14, 2)
    add_walls(st, "kp_wall_cream", 0, 10, 14, 3, ground_y=12)
    # Central elevated skybridge linking twin towers (x=5..8, deck y=4..5, glass walls y=6..7)
    add_deck(st, "kp_deck_conc", 5, 4, 4, 2)
    add_walls(st, "gl_wall_glass_dubai", 5, 6, 4, 2, ground_y=12)
    # Twin rising pastel-mint hotel towers (left x=1..5, right x=8..12, deck y=0..1, walls y=2..9)
    add_deck(st, "kp_deck_teal", 1, 0, 5, 2)
    add_walls(st, "kp_wall_mint", 1, 2, 5, 8, ground_y=12)
    add_deck(st, "kp_deck_teal", 8, 0, 5, 2)
    add_walls(st, "kp_wall_mint", 8, 2, 5, 8, ground_y=12)
    # Iconic twin revolving rooftop restaurant crowns grounded on tower decks
    put(st, "m067_prop_revolving_crown_2x2", 2, 0)
    put(st, "m067_prop_revolving_crown_2x2", 9, 0)
    put(st, "kp_prop_hvac", 6, 4)
    # Rhythmic symmetrical balcony & ribbon guestroom floors on both towers
    for ry in (2, 4, 6, 8):
        put_row(st, "kp_win_balc_sym", [2, 3, 4, 9, 10, 11], ry)
    for ry in (3, 5, 7, 9):
        put_row(st, "kp_win_ribbon", [2, 3, 4, 9, 10, 11], ry)
    # Skybridge lounge windows
    put_row(st, "kp_win_monument_arch", [6, 7], 6)
    put_row(st, "kp_win_casement_lit", [6, 7], 7)
    # Podium colonnade mezzanine & gold international hotel fascia
    put(st, "m067_prop_colonnade_loggia_2x1", 2, 10)
    put(st, "m067_sign_hotel_gold_2x1", 6, 10)
    put(st, "m067_prop_colonnade_loggia_2x1", 10, 10)
    put_row(st, "kp_win_monument_arch", [1, 4, 9, 12], 10)
    put_row(st, "kp_win_casement_lit", [1, 4, 9, 12], 11)
    put(st, "kp_awning_teal_2x1", 2, 11)
    put(st, "kp_awning_red_2x1", 6, 11)
    put(st, "kp_awning_teal_2x1", 10, 11)
    # 3 flush grand hotel portals
    put(st, "kp_door_shop_2x1", 2, 12)
    put(st, "kp_door_colonnade_2x1", 6, 12)
    put(st, "kp_door_shop_2x1", 10, 12)
    buildings.append({
        "id": "m067_kp_koryo_twin_hotel",
        "nameKo": "쌍둥이 타워 국제호텔",
        "nameEn": "Twin-Tower Koryo-Inspired International Hotel",
        "category": "hotel",
        "style": "kp_twin_tower_grand_hotel",
        "interior": "hotel",
        "width": 14, "height": 13,
        "doorEvents": [
            {"x": 2, "y": 12, "w": 2, "h": 1},
            {"x": 6, "y": 12, "w": 2, "h": 1},
            {"x": 10, "y": 12, "w": 2, "h": 1},
        ],
        "tags": ["쌍둥이호텔", "국제호텔", "고려호텔풍", "회전전망대", "랜드마크호텔", "twin-tower-hotel", "koryo-hotel", "revolving-restaurant", "hotel"],
        "stamps": st,
    })

    # 9. Riverside Island Hotel Tower (10x13)
    st = []
    # Broad riverside banquet podium (x=0..9, deck y=9..10, cream walls y=11..12)
    add_deck(st, "kp_deck_cream", 0, 9, 10, 2)
    add_walls(st, "kp_wall_cream", 0, 11, 10, 2, ground_y=12)
    # Rising slender pastel-coral hotel slab tower (x=2..7, deck y=0..1, coral walls y=2..10)
    add_deck(st, "kp_deck_teal", 2, 0, 6, 2)
    add_walls(st, "kp_wall_coral", 2, 2, 6, 9, ground_y=12)
    # Grounded revolving panoramic lounge crown + podium mechanical accents
    put(st, "m067_prop_revolving_crown_2x2", 4, 0)
    put(st, "kp_prop_hvac", 1, 9)
    put(st, "kp_prop_hvac", 8, 9)
    for ry in (2, 4, 6, 8):
        put_row(st, "kp_win_balc_sym", [3, 4, 5, 6], ry)
    for ry in (3, 5, 7, 9):
        put_row(st, "kp_win_ribbon", [3, 4, 5, 6], ry)
    put(st, "m067_sign_hotel_gold_2x1", 4, 10)
    put_row(st, "kp_win_monument_arch", [1, 2, 7, 8], 11)
    put(st, "kp_awning_teal_2x1", 4, 11)
    put(st, "kp_door_shop_2x1", 1, 12)
    put(st, "kp_door_colonnade_2x1", 4, 12)
    put(st, "kp_door_shop_2x1", 7, 12)
    buildings.append({
        "id": "m067_kp_island_hotel_tower",
        "nameKo": "강변 섬 고층 국제호텔 타워",
        "nameEn": "Riverside Island Hotel Tower",
        "category": "hotel",
        "style": "kp_island_slab_hotel",
        "interior": "hotel",
        "width": 10, "height": 13,
        "doorEvents": [
            {"x": 1, "y": 12, "w": 2, "h": 1},
            {"x": 4, "y": 12, "w": 2, "h": 1},
            {"x": 7, "y": 12, "w": 2, "h": 1},
        ],
        "tags": ["강변호텔", "섬고층호텔", "국제호텔타워", "양각도풍", "island-hotel", "riverside-tower", "highrise-hotel", "hotel"],
        "stamps": st,
    })

    # 10. Classic 1960s Stone Avenue Hotel (10x9)
    st = []
    add_sloped_roof(st, "kp_roof_giwa", 0, 2, 10, 2)
    add_walls(st, "kp_wall_cream", 0, 4, 10, 5, ground_y=8)
    add_deck(st, "kp_deck_cream", 3, 0, 4, 2)
    add_walls(st, "kp_wall_cream", 3, 2, 4, 7, ground_y=8)
    put(st, "kp_prop_penthouse_2x2", 4, 0)
    put(st, "kp_prop_chimney", 1, 2)
    put(st, "kp_prop_chimney", 8, 2)
    put_row(st, "kp_win_monument_arch", [4, 5], 2)
    put_row(st, "kp_win_balc_sym", [4, 5], 3)
    put_row(st, "kp_win_monument_arch", [1, 2, 4, 5, 7, 8], 4)
    put_row(st, "kp_win_casement_lit", [1, 2, 7, 8], 5)
    put(st, "m067_sign_hotel_gold_2x1", 4, 5)
    put_row(st, "kp_win_casement", [1, 2, 4, 5, 7, 8], 6)
    put(st, "kp_win_casement_lit", 1, 7)
    put(st, "kp_awning_red_2x1", 4, 7)
    put(st, "kp_win_casement_lit", 8, 7)
    put(st, "kp_win_shop_2x1", 1, 8)
    put(st, "kp_door_colonnade_2x1", 4, 8)
    put(st, "kp_win_shop_2x1", 7, 8)
    buildings.append({
        "id": "m067_kp_classic_avenue_hotel",
        "nameKo": "1960년대 석조 대로 호텔",
        "nameEn": "Classic 1960s Stone Avenue Hotel",
        "category": "hotel",
        "style": "kp_classic_1960s_hotel",
        "interior": "hotel",
        "width": 10, "height": 9,
        "doorEvents": [{"x": 4, "y": 8, "w": 2, "h": 1}],
        "tags": ["석조호텔", "대로호텔", "클래식호텔", "1960년대호텔", "classic-hotel", "avenue-hotel", "stone-hotel", "hotel"],
        "stamps": st,
    })

    # 11. National Bank Headquarters (12x9)
    st = []
    add_deck(st, "kp_deck_cream", 0, 2, 12, 2)
    add_walls(st, "gl_wall_sandstone", 0, 4, 12, 5, ground_y=8)
    add_deck(st, "kp_deck_cream", 3, 0, 6, 2)
    add_walls(st, "gl_wall_sandstone", 3, 2, 6, 7, ground_y=8)
    put(st, "kp_prop_spire_2x2", 5, 0)
    put(st, "gl_prop_skylight_2x1", 1, 2)
    put(st, "gl_prop_skylight_2x1", 9, 2)
    put(st, "m067_prop_portico_pediment_4x1", 4, 2)
    put(st, "m067_prop_colonnade_loggia_2x1", 4, 4)
    put(st, "m067_prop_colonnade_loggia_2x1", 6, 4)
    put_row(st, "gl_win_arched", [1, 2, 9, 10], 4)
    put_row(st, "gl_win_arched", [1, 2, 4, 7, 9, 10], 5)
    put(st, "m067_sign_hotel_gold_2x1", 5, 5)
    put_row(st, "kp_win_monument_arch", [1, 2, 4, 5, 6, 7, 9, 10], 6)
    put_row(st, "kp_win_casement_lit", [1, 4, 7, 10], 7)
    put(st, "kp_prop_mosaic_2x1", 5, 7)
    put(st, "gl_door_civic_2x1", 1, 8)
    put(st, "kp_door_colonnade_2x1", 5, 8)
    put(st, "gl_door_civic_2x1", 9, 8)
    buildings.append({
        "id": "m067_kp_national_bank_hq",
        "nameKo": "중앙은행 석조 본부",
        "nameEn": "National Bank Headquarters",
        "category": "civic",
        "style": "kp_monumental_central_bank",
        "interior": "bank",
        "width": 12, "height": 9,
        "doorEvents": [
            {"x": 1, "y": 8, "w": 2, "h": 1},
            {"x": 5, "y": 8, "w": 2, "h": 1},
            {"x": 9, "y": 8, "w": 2, "h": 1},
        ],
        "tags": ["중앙은행", "은행본부", "금융청사", "국립은행", "national-bank", "central-bank", "treasury", "finance", "civic"],
        "stamps": st,
    })

    # 12. Trade & Commerce Ministry Building (12x10)
    st = []
    add_deck(st, "kp_deck_teal", 0, 0, 12, 2)
    add_walls(st, "kp_wall_mint", 0, 2, 12, 5, ground_y=9)
    add_walls(st, "kp_wall_cream", 0, 7, 12, 3, ground_y=9)
    put(st, "kp_prop_solar_2x1", 1, 0)
    put(st, "kp_prop_penthouse_2x2", 5, 0)
    put(st, "kp_prop_hvac", 8, 0)
    put(st, "kp_prop_solar_2x1", 9, 0)
    for ry in (2, 3, 5):
        put_row(st, "kp_win_ribbon", [1, 2, 3, 4, 5, 6, 7, 8, 9, 10], ry)
    put_row(st, "kp_win_balc_sym", [1, 2, 9, 10], 4)
    put(st, "kp_prop_mosaic_2x1", 5, 4)
    put_row(st, "kp_win_casement_lit", [3, 4, 7, 8], 4)
    put_row(st, "kp_win_casement_lit", [1, 2, 3, 4, 7, 8, 9, 10], 6)
    put(st, "kp_sign_shop_blue_2x1", 5, 6)
    put_row(st, "kp_win_monument_arch", [1, 2, 4, 5, 6, 7, 9, 10], 7)
    put(st, "gl_awning_blue_2x1", 2, 8)
    put(st, "m067_prop_colonnade_loggia_2x1", 5, 8)
    put(st, "gl_awning_blue_2x1", 8, 8)
    put(st, "gl_door_civic_2x1", 2, 9)
    put(st, "kp_win_shop_2x1", 5, 9)
    put(st, "gl_door_civic_2x1", 8, 9)
    buildings.append({
        "id": "m067_kp_trade_ministry",
        "nameKo": "대외무역·상업성 청사",
        "nameEn": "Trade & Commerce Ministry Building",
        "category": "civic",
        "style": "kp_ministry_mint_block",
        "interior": "office",
        "width": 12, "height": 10,
        "doorEvents": [
            {"x": 2, "y": 9, "w": 2, "h": 1},
            {"x": 8, "y": 9, "w": 2, "h": 1},
        ],
        "tags": ["무역성", "상업성", "정부청사", "행정부처", "trade-ministry", "commerce-ministry", "ministry", "civic"],
        "stamps": st,
    })

    # 13. Urban Planning & Architecture Institute (11x9)
    st = []
    # Main drafting studio wing right (x=0..10, steel deck y=2..3, white walls y=4..8)
    add_deck(st, "gl_deck_steel", 0, 2, 11, 2)
    add_walls(st, "gl_wall_civic_white", 0, 4, 11, 5, ground_y=8)
    # Elevated left design tower (x=0..4, teal deck y=0..1, mint walls y=2..8)
    add_deck(st, "kp_deck_teal", 0, 0, 5, 2)
    add_walls(st, "kp_wall_mint", 0, 2, 5, 7, ground_y=8)
    put(st, "kp_prop_penthouse_2x2", 1, 0)
    put(st, "kp_prop_antenna", 3, 0)
    put(st, "gl_prop_skylight_2x1", 5, 2)
    put(st, "kp_prop_solar_2x1", 8, 2)
    put_row(st, "kp_win_ribbon", [1, 2, 3], 2)
    put_row(st, "kp_win_balc_sym", [1, 2, 3], 3)
    put_row(st, "gl_win_ribbon", [5, 6, 7, 8, 9], 4)
    put_row(st, "kp_win_casement_lit", [1, 2, 3], 4)
    put_row(st, "gl_win_ribbon", [5, 6, 9], 5)
    put(st, "kp_prop_mosaic_2x1", 1, 5)
    put(st, "gl_sign_civic_2x1", 7, 5)
    put_row(st, "gl_win_ribbon", [5, 6, 7, 8, 9], 6)
    put_row(st, "kp_win_casement_lit", [1, 2, 3], 6)
    put(st, "kp_awning_teal_2x1", 6, 7)
    put_row(st, "kp_win_casement", [1, 3, 9], 7)
    put(st, "kp_door_apt_2x1", 1, 8)
    put(st, "gl_door_terminal_2x1", 6, 8)
    put(st, "kp_win_casement_lit", 9, 8)
    buildings.append({
        "id": "m067_kp_urban_planning_institute",
        "nameKo": "도시계획·건축설계 연구원",
        "nameEn": "Urban Planning & Architecture Institute",
        "category": "civic",
        "style": "kp_modernist_design_institute",
        "interior": "office",
        "width": 11, "height": 9,
        "doorEvents": [
            {"x": 1, "y": 8, "w": 2, "h": 1},
            {"x": 6, "y": 8, "w": 2, "h": 1},
        ],
        "tags": ["도시계획", "건축설계연구원", "설계사무소", "공공연구소", "urban-planning", "architecture-institute", "design-bureau", "civic"],
        "stamps": st,
    })

    # 14. Newspaper & Press Headquarters (11x10)
    st = []
    add_deck(st, "kp_deck_conc", 0, 2, 11, 2)
    add_walls(st, "kp_wall_panel", 0, 4, 11, 6, ground_y=9)
    add_deck(st, "kp_deck_conc", 3, 0, 5, 2)
    add_walls(st, "kp_wall_panel", 3, 2, 5, 8, ground_y=9)
    put(st, "m067_prop_broadcast_mast_2x2", 4, 0)
    put(st, "gl_prop_sat_dish", 1, 2)
    put(st, "kp_prop_hvac", 9, 2)
    put_row(st, "kp_win_ribbon", [4, 5, 6], 2)
    put_row(st, "kp_win_casement_lit", [4, 5, 6], 3)
    for ry in (4, 6):
        put_row(st, "kp_win_ribbon", [1, 2, 4, 5, 6, 8, 9], ry)
    put_row(st, "kp_win_casement_lit", [1, 2, 8, 9], 5)
    put(st, "kp_sign_civic_red_2x1", 4, 5)
    put_row(st, "kp_win_casement", [1, 2, 4, 5, 6, 8, 9], 7)
    put(st, "kp_awning_red_2x1", 2, 8)
    put(st, "kp_awning_red_2x1", 6, 8)
    put(st, "kp_door_shop_2x1", 2, 9)
    put(st, "kp_door_colonnade_2x1", 6, 9)
    put(st, "kp_win_casement_lit", 9, 9)
    buildings.append({
        "id": "m067_kp_press_headquarters",
        "nameKo": "중앙신문·출판사 본부",
        "nameEn": "Newspaper & Press Headquarters",
        "category": "civic",
        "style": "kp_press_tower_block",
        "interior": "office",
        "width": 11, "height": 10,
        "doorEvents": [
            {"x": 2, "y": 9, "w": 2, "h": 1},
            {"x": 6, "y": 9, "w": 2, "h": 1},
        ],
        "tags": ["신문사", "출판사", "언론본부", "인쇄회관", "newspaper-hq", "press-building", "publishing-house", "media", "civic"],
        "stamps": st,
    })

    # 15. Television Broadcast Center (13x12)
    st = []
    # Broad studio production base (x=0..12, steel deck y=6..7, white walls y=8..11)
    add_deck(st, "gl_deck_steel", 0, 6, 13, 2)
    add_walls(st, "gl_wall_civic_white", 0, 8, 13, 4, ground_y=11)
    # Central glass-clad broadcast tower (x=3..9, teal deck y=2..3, glass walls y=4..11)
    add_deck(st, "kp_deck_teal", 3, 2, 7, 2)
    add_walls(st, "gl_wall_glass_dubai", 3, 4, 7, 4, ground_y=11)
    add_walls(st, "gl_wall_civic_white", 3, 8, 7, 4, ground_y=11)
    # Upper transmission control penthouse (x=4..8, conc deck y=0..1)
    add_deck(st, "gl_deck_conc", 4, 0, 5, 2)
    # Grounded broadcast mast + flanking satellite dishes on studio wings
    put(st, "m067_prop_broadcast_mast_2x2", 5, 0)
    put(st, "gl_prop_sat_dish", 1, 6)
    put(st, "gl_prop_sat_dish", 11, 6)
    put(st, "kp_prop_hvac", 2, 6)
    put(st, "kp_prop_hvac", 10, 6)
    for ry in (4, 5, 6, 7):
        put_row(st, "gl_win_ribbon", [4, 5, 6, 7, 8], ry)
    put_row(st, "kp_win_ribbon", [1, 2, 4, 5, 6, 7, 8, 10, 11], 8)
    put_row(st, "kp_win_casement_lit", [1, 2, 4, 8, 10, 11], 9)
    put(st, "kp_sign_shop_blue_2x1", 5, 9)
    put(st, "gl_awning_blue_2x1", 1, 10)
    put(st, "m067_prop_colonnade_loggia_2x1", 5, 10)
    put(st, "gl_awning_blue_2x1", 10, 10)
    put(st, "gl_door_terminal_2x1", 1, 11)
    put(st, "gl_door_civic_2x1", 5, 11)
    put(st, "gl_door_terminal_2x1", 10, 11)
    buildings.append({
        "id": "m067_kp_tv_broadcast_center",
        "nameKo": "중앙텔레비전 방송회관",
        "nameEn": "Television Broadcast Center",
        "category": "civic",
        "style": "kp_broadcast_media_complex",
        "interior": "office",
        "width": 13, "height": 12,
        "doorEvents": [
            {"x": 1, "y": 11, "w": 2, "h": 1},
            {"x": 5, "y": 11, "w": 2, "h": 1},
            {"x": 10, "y": 11, "w": 2, "h": 1},
        ],
        "tags": ["방송회관", "텔레비전방송국", "송신탑", "미디어센터", "tv-broadcast", "broadcast-center", "television-station", "media", "civic"],
        "stamps": st,
    })

    # 16. Weather & Meteorology Observatory (8x9)
    st = []
    # Lower data & forecasting wing (x=0..7, conc deck y=4..5, white walls y=6..8)
    add_deck(st, "kp_deck_conc", 0, 4, 8, 2)
    add_walls(st, "gl_wall_civic_white", 0, 6, 8, 3, ground_y=8)
    # Upper radar & observatory instrument tower (x=1..6, steel deck y=0..1, white walls y=2..5)
    add_deck(st, "gl_deck_steel", 1, 0, 6, 2)
    add_walls(st, "gl_wall_civic_white", 1, 2, 6, 4, ground_y=8)
    # Twin side-by-side rooftop weather radar dome & meteorological sensor mast
    put(st, "gl_prop_dome_2x2", 2, 0)
    put(st, "m067_prop_broadcast_mast_2x2", 4, 0)
    put_row(st, "gl_win_ribbon", [2, 3, 4, 5], 2)
    put_row(st, "kp_win_casement_lit", [2, 3, 4, 5], 3)
    put_row(st, "kp_win_ribbon", [2, 3, 4, 5], 4)
    put(st, "kp_sign_shop_blue_2x1", 3, 5)
    put_row(st, "kp_win_casement_lit", [1, 2, 5, 6], 6)
    put(st, "kp_prop_mosaic_2x1", 3, 6)
    put_row(st, "kp_win_casement", [1, 6], 7)
    put(st, "gl_awning_teal_2x1", 3, 7)
    put(st, "kp_win_casement_lit", 1, 8)
    put(st, "gl_door_civic_2x1", 3, 8)
    put(st, "kp_win_casement_lit", 6, 8)
    buildings.append({
        "id": "m067_kp_weather_observatory",
        "nameKo": "기상수문 관측대",
        "nameEn": "Weather & Meteorology Observatory",
        "category": "civic",
        "style": "kp_meteorology_observatory",
        "interior": "lab",
        "width": 8, "height": 9,
        "doorEvents": [{"x": 3, "y": 8, "w": 2, "h": 1}],
        "tags": ["기상대", "기상수문국", "관측소", "레이더돔", "weather-observatory", "meteorology", "radar-dome", "science", "civic"],
        "stamps": st,
    })

    # 17. Municipal Registry Hall (6x6)
    st = []
    add_sloped_roof(st, "kp_roof_giwa", 0, 0, 6, 2)
    add_walls(st, "kp_wall_coral", 0, 2, 6, 4, ground_y=5)
    put(st, "kp_prop_chimney", 1, 0)
    put(st, "kp_prop_antenna", 4, 0)
    put(st, "m067_prop_portico_pediment_4x1", 1, 2)
    put_row(st, "kp_win_monument_arch", [1, 4], 3)
    put(st, "kp_sign_civic_red_2x1", 2, 3)
    put_row(st, "kp_win_casement_lit", [1, 4], 4)
    put(st, "kp_awning_red_2x1", 2, 4)
    put(st, "kp_win_casement", 1, 5)
    put(st, "kp_door_colonnade_2x1", 2, 5)
    put(st, "kp_win_casement", 4, 5)
    buildings.append({
        "id": "m067_kp_municipal_registry_hall",
        "nameKo": "시 등록·공증 회관",
        "nameEn": "Municipal Registry Hall",
        "category": "civic",
        "style": "kp_compact_coral_registry",
        "interior": "office",
        "width": 6, "height": 6,
        "doorEvents": [{"x": 2, "y": 5, "w": 2, "h": 1}],
        "tags": ["등록소", "공증회관", "호적사무소", "동사무소", "registry-hall", "municipal-registry", "civic-annex", "civic"],
        "stamps": st,
    })

    # 18. Customs & Harbor Office (9x8)
    st = []
    # Left maritime customs hall (x=0..8, teal sloped roof y=2..3, cream walls y=4..7)
    add_sloped_roof(st, "gl_roof_teal", 0, 2, 9, 2)
    add_walls(st, "kp_wall_cream", 0, 4, 9, 4, ground_y=7)
    # Right port control & inspection tower (x=5..8, teal deck y=0..1, civic white walls y=2..7)
    add_deck(st, "kp_deck_teal", 5, 0, 4, 2)
    add_walls(st, "gl_wall_civic_white", 5, 2, 4, 6, ground_y=7)
    put(st, "gl_prop_sat_dish", 5, 0)
    put(st, "kp_prop_penthouse_2x2", 6, 0)
    put(st, "kp_prop_hvac", 1, 2)
    put(st, "kp_prop_solar_2x1", 2, 2)
    put_row(st, "gl_win_ribbon", [6, 7], 2)
    put_row(st, "kp_win_casement_lit", [6, 7], 3)
    put_row(st, "kp_win_ribbon", [1, 2, 3, 6, 7], 4)
    put(st, "kp_sign_shop_blue_2x1", 1, 5)
    put_row(st, "kp_win_casement_lit", [6, 7], 5)
    put(st, "gl_awning_blue_2x1", 6, 6)
    put_row(st, "kp_win_casement", [1, 2, 3], 6)
    # Left cargo customs bay + right passenger harbor terminal door
    put(st, "gl_door_loading_2x1", 1, 7)
    put(st, "kp_win_casement_lit", 4, 7)
    put(st, "gl_door_terminal_2x1", 6, 7)
    buildings.append({
        "id": "m067_kp_customs_harbor_office",
        "nameKo": "항만 세관·해운 관리국",
        "nameEn": "Customs & Harbor Office",
        "category": "civic",
        "style": "kp_maritime_customs_house",
        "interior": "office",
        "width": 9, "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 6, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["세관", "항만관리국", "해운청사", "출입국관리소", "customs-office", "harbor-office", "port-authority", "maritime", "civic"],
        "stamps": st,
    })

    # 19. International Conference Center (14x10)
    st = []
    # Broad flanking delegate wings (x=0..13, teal deck y=3..4, mint walls y=5..9)
    add_deck(st, "kp_deck_teal", 0, 3, 14, 2)
    add_walls(st, "kp_wall_mint", 0, 5, 14, 5, ground_y=9)
    # Elevated central plenary hall (x=3..10, steel deck y=0..1, white marble walls y=2..9)
    add_deck(st, "gl_deck_steel", 3, 0, 8, 2)
    add_walls(st, "gl_wall_civic_white", 3, 2, 8, 8, ground_y=9)
    # Grounded conference crown & skylights
    put(st, "gl_prop_skylight_2x1", 4, 0)
    put(st, "m067_prop_revolving_crown_2x2", 6, 0)
    put(st, "gl_prop_skylight_2x1", 8, 0)
    put(st, "kp_prop_solar_2x1", 1, 3)
    put(st, "kp_prop_solar_2x1", 11, 3)
    # Plenary hall upper glass & colonnade gallery
    put(st, "m067_prop_portico_pediment_4x1", 5, 2)
    for ry in (4, 6):
        put_row(st, "gl_win_ribbon", [4, 5, 6, 7, 8, 9], ry)
    put_row(st, "kp_win_balc_sym", [1, 2, 11, 12], 5)
    put(st, "m067_prop_colonnade_loggia_2x1", 4, 5)
    put(st, "m067_prop_colonnade_loggia_2x1", 6, 5)
    put(st, "m067_prop_colonnade_loggia_2x1", 8, 5)
    put_row(st, "kp_win_casement_lit", [1, 2, 11, 12], 6)
    put_row(st, "kp_win_monument_arch", [1, 2, 4, 9, 11, 12], 7)
    put(st, "m067_sign_hotel_gold_2x1", 6, 7)
    put(st, "kp_awning_teal_2x1", 1, 8)
    put(st, "kp_awning_teal_2x1", 6, 8)
    put(st, "kp_awning_teal_2x1", 11, 8)
    put(st, "gl_door_terminal_2x1", 1, 9)
    put(st, "kp_win_shop_2x1", 4, 9)
    put(st, "kp_door_colonnade_2x1", 6, 9)
    put(st, "kp_win_shop_2x1", 8, 9)
    put(st, "gl_door_terminal_2x1", 11, 9)
    buildings.append({
        "id": "m067_kp_intl_conference_center",
        "nameKo": "국제회의·친선교류 회관",
        "nameEn": "International Conference Center",
        "category": "civic",
        "style": "kp_international_symposium_hall",
        "interior": "auditorium",
        "width": 14, "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 6, "y": 9, "w": 2, "h": 1},
            {"x": 11, "y": 9, "w": 2, "h": 1},
        ],
        "tags": ["국제회의장", "교류회관", "컨벤션센터", "대회의실", "conference-center", "convention-hall", "symposium", "diplomacy", "civic"],
        "stamps": st,
    })

    # 20. Grand Stone Civic Palace (15x12)
    st = []
    # Tier 1: Wide outer granite colonnade wings (x=0..14, glazed jade-green roof y=6..7, cream walls y=8..11)
    add_sloped_roof(st, "kp_roof_green", 0, 6, 15, 2)
    add_walls(st, "kp_wall_cream", 0, 8, 15, 4, ground_y=11)
    # Tier 2: Broad elevated middle palace hall (x=2..12, jade-green roof y=3..4, cream walls y=5..11)
    add_sloped_roof(st, "kp_roof_green", 2, 3, 11, 2)
    add_walls(st, "kp_wall_cream", 2, 5, 11, 7, ground_y=11)
    # Tier 3: Crowning central traditional-palace pavilion (x=4..10, jade-green roof y=0..1, white marble walls y=2..11)
    add_sloped_roof(st, "kp_roof_green", 4, 0, 7, 2)
    add_walls(st, "gl_wall_civic_white", 4, 2, 7, 10, ground_y=11)
    # Monumental architectural pediment & ceramic mosaic friezes (strictly architectural)
    put(st, "m067_prop_portico_pediment_4x1", 5, 2)
    put_row(st, "kp_win_monument_arch", [5, 6, 7, 8, 9], 3)
    put_row(st, "kp_win_monument_arch", [5, 9], 4)
    put(st, "kp_prop_mosaic_2x1", 6, 4)
    # Grand continuous marble colonnade across Tier 2 & Tier 3
    put(st, "m067_prop_colonnade_loggia_2x1", 3, 5)
    put(st, "m067_prop_colonnade_loggia_2x1", 5, 5)
    put(st, "m067_prop_colonnade_loggia_2x1", 8, 5)
    put(st, "m067_prop_colonnade_loggia_2x1", 10, 5)
    put(st, "kp_win_monument_arch", 7, 5)
    put_row(st, "kp_win_monument_arch", [3, 4, 5, 6, 7, 8, 9, 10, 11], 6)
    put_row(st, "kp_win_casement_lit", [3, 4, 5, 9, 10, 11], 7)
    put(st, "m067_sign_hotel_gold_2x1", 6, 7)
    # Outer wings & lower gallery
    put(st, "m067_prop_colonnade_loggia_2x1", 1, 8)
    put_row(st, "kp_win_monument_arch", [3, 4, 5, 6, 7, 8, 9, 10, 11], 8)
    put(st, "m067_prop_colonnade_loggia_2x1", 12, 8)
    put_row(st, "kp_win_casement_lit", [1, 2, 3, 4, 5, 9, 10, 11, 12, 13], 9)
    put(st, "kp_prop_mosaic_2x1", 6, 9)
    put(st, "kp_awning_red_2x1", 1, 10)
    put(st, "kp_awning_red_2x1", 5, 10)
    put(st, "kp_awning_red_2x1", 8, 10)
    put(st, "kp_awning_red_2x1", 12, 10)
    # 4 symmetrical grand colonnade portals flush on bottom row (y=11)
    put(st, "kp_door_colonnade_2x1", 1, 11)
    put(st, "kp_win_monument_arch", 3, 11)
    put(st, "kp_door_colonnade_2x1", 5, 11)
    put(st, "kp_win_monument_arch", 7, 11)
    put(st, "kp_door_colonnade_2x1", 8, 11)
    put(st, "kp_win_monument_arch", 11, 11)
    put(st, "kp_door_colonnade_2x1", 12, 11)
    buildings.append({
        "id": "m067_kp_grand_civic_palace",
        "nameKo": "대리석 청기와 종합 인민회당",
        "nameEn": "Grand Stone Civic Palace",
        "category": "civic",
        "style": "kp_grand_jade_civic_palace",
        "interior": "palace",
        "width": 15, "height": 12,
        "doorEvents": [
            {"x": 1, "y": 11, "w": 2, "h": 1},
            {"x": 5, "y": 11, "w": 2, "h": 1},
            {"x": 8, "y": 11, "w": 2, "h": 1},
            {"x": 12, "y": 11, "w": 2, "h": 1},
        ],
        "tags": ["인민회당", "대형석조궁전", "청기와회당", "대리석회당", "랜드마크청사", "civic-palace", "grand-hall", "jade-roof", "landmark", "civic"],
        "stamps": st,
    })

    return buildings


def main() -> dict[str, Any]:
    bespoke = build_bespoke_parts()
    print(f"[{PACK_ID}] generated {len(bespoke)} bespoke parts: {', '.join(bespoke)}")
    buildings = build_20_buildings()
    return build_modern_pack(PACK_ID, PACK_CODE, REGION, TITLE, buildings)


if __name__ == "__main__":
    main()
