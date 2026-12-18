"""Pack `m046_eu_nordic_modern` — Scandinavian & Nordic Modern Timber, Eco & Urban Architecture (20 Buildings).

Authors 6 bespoke signature hero parts (`m046_*`) into
`tiledata/modern-city/global2000/packs/m046_eu_nordic_modern/parts/` and compiles
20 distinct 3/4 top-down Scandinavian / Nordic buildings (widths 5..13, heights 5..11)
into `tiledata/modern-city/global2000/packs/m046_eu_nordic_modern/`.

Strict guarantees:
- Locked `fable-city.json` palette (pv=0, av=0, #000000=0px, single 8-connected bespoke parts).
- Genuine 3/4 top-down roof depth (>= 2 roof rows on every building and wing).
- Grounded rooftop equipment strictly placed on solid roof cells (8-connected gate).
- Zero overlapping windows/doors and flush bottom-row `doorEvents`.

Run:
    PYTHONPATH=harness/building-gen python3 scripts/content/modern-bgen-v2/packs/m046_eu_nordic_modern.py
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

PACK_ID = "m046_eu_nordic_modern"
PACK_CODE = "m046"
REGION = "eu"
PACK_TITLE = "유럽 북유럽 목조·친환경 모던 20종"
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
# 6 Bespoke Nordic Signature Hero Parts (`m046_*`)
# ---------------------------------------------------------------------------

def _make_m046_win_nordic_glass_2x1() -> Image.Image:
    """32x16 Scandinavian panoramic cedar-slat & triple-glazed timber window with warm hygge glow."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    ink = rc("ink", 1)
    st_dk, st_mid, st_hi = rc("steel", 1), rc("steel", 3), rc("steel", 5)
    cd_dk, cd_mid, cd_hi, cd_top = rc("cedar", 1), rc("cedar", 3), rc("cedar", 5), rc("cedar", 6)
    cw_mid, cw_hi = rc("coolwhite", 3), rc("coolwhite", 5)
    gl_dk, gl_mid, gl_hi, gl_top = rc("glass", 1), rc("glass", 3), rc("glass", 5), rc("glass", 6)
    yl_mid, yl_hi = rc("yellow", 3), rc("yellow", 5)

    # Crisp architectural lintel & dark recessed frame (y=1..14, x=1..31)
    _fill(im, 1, 1, 31, 14, ink)
    _fill(im, 1, 1, 31, 2, cw_hi)
    _fill(im, 2, 2, 30, 13, st_dk)

    # Vertical Nordic cedar-slat louver cheeks flanking left & right (x=1..5, x=27..31)
    for sx0, sx1 in ((1, 5), (27, 31)):
        _fill(im, sx0, 2, sx1, 13, cd_mid)
        _fill(im, sx0, 2, sx0 + 1, 13, cd_hi)
        _fill(im, sx1 - 1, 2, sx1, 13, cd_dk)
        for sy in (3, 6, 9, 12):
            _fill(im, sx0 + 1, sy, sx1 - 1, sy + 1, cd_top)

    # Triple-glazed panoramic glass bays (left 6..12, center 13..19, right 20..26)
    for gx0, gx1 in ((6, 12), (13, 19), (20, 26)):
        _fill(im, gx0, 3, gx1, 12, gl_dk)
        _fill(im, gx0, 4, gx1, 8, gl_mid)
        # Diagonal sky sheen
        _set(im, gx0 + 1, 4, gl_top)
        _set(im, gx0 + 2, 5, gl_hi)
        _set(im, gx0 + 1, 5, gl_hi)
        # Warm Nordic interior pendant glow in lower half
        _fill(im, gx0 + 1, 8, gx1 - 1, 12, yl_mid)
        _fill(im, gx0 + 2, 9, gx1 - 2, 11, yl_hi)
        # Subtle transom bar
        _fill(im, gx0, 7, gx1, 8, st_mid)

    # Slim dark-steel & warm-timber vertical mullions
    _fill(im, 5, 2, 6, 13, st_hi)
    _fill(im, 12, 2, 13, 13, cd_hi)
    _fill(im, 19, 2, 20, 13, cd_hi)
    _fill(im, 26, 2, 27, 13, st_hi)

    # Projecting minimalist white-concrete sill & shadow (y=13..16)
    _fill(im, 1, 13, 31, 14, cw_hi)
    _fill(im, 1, 14, 31, 15, cw_mid)
    _fill(im, 2, 15, 30, 16, ink)
    return im


def _make_m046_balc_nordic_cedar_2x1() -> Image.Image:
    """32x16 Scandinavian cantilevered cedar-and-glass balcony with birch herb planter."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    ink = rc("ink", 1)
    st_dk, st_mid, st_hi = rc("steel", 1), rc("steel", 3), rc("steel", 5)
    cd_dk, cd_mid, cd_hi, cd_top = rc("cedar", 1), rc("cedar", 3), rc("cedar", 5), rc("cedar", 6)
    gl_dk, gl_mid, gl_hi, gl_top = rc("glass", 2), rc("glass", 4), rc("glass", 5), rc("glass", 6)
    fl_dk, fl_mid, fl_hi, fl_top = rc("foliage", 1), rc("foliage", 3), rc("foliage", 4), rc("foliage", 6)
    cw_hi = rc("coolwhite", 5)

    # Top sleek brushed-steel handrail (y=2..4)
    _fill(im, 0, 2, 32, 3, cw_hi)
    _fill(im, 0, 3, 32, 4, st_dk)

    # Glass balustrade panels across y=4..11 with cedar vertical end privacy slats
    _fill(im, 0, 4, 32, 11, gl_mid)
    _fill(im, 0, 4, 32, 5, gl_dk)
    # Glass sky glare diagonal streaks
    for gx in (7, 13, 21):
        _set(im, gx, 5, gl_top)
        _set(im, gx + 1, 6, gl_hi)
        _set(im, gx + 2, 7, gl_hi)
        _set(im, gx + 1, 8, gl_top)
    # Slim vertical steel stanchions
    for px in (0, 5, 11, 16, 21, 26, 31):
        _fill(im, px, 3, px + 1, 11, st_dk)
    # Warm Nordic cedar privacy slat end panels (x=1..5 and x=27..31)
    for sx0, sx1 in ((1, 5), (27, 31)):
        _fill(im, sx0, 4, sx1, 11, cd_mid)
        _fill(im, sx0, 4, sx0 + 1, 11, cd_hi)
        _fill(im, sx0 + 2, 4, sx0 + 3, 11, cd_dk)

    # Nordic green herb & birch foliage planter box tucked at center-right (x=17..26, y=0..6)
    _fill(im, 17, 1, 26, 4, fl_dk)
    _fill(im, 18, 0, 25, 4, fl_mid)
    _set(im, 19, 1, fl_top)
    _set(im, 21, 0, fl_hi)
    _set(im, 23, 1, fl_top)
    _set(im, 24, 2, fl_hi)
    _fill(im, 17, 4, 26, 7, cd_dk)
    _fill(im, 18, 4, 25, 6, cd_top)

    # Cantilevered warm-cedar timber deck fascia + dark steel shadow underside (y=11..16)
    _fill(im, 0, 11, 32, 12, cd_top)
    _fill(im, 0, 12, 32, 14, cd_mid)
    for bx in range(2, 30, 4):
        _set(im, bx, 13, cd_dk)
    _fill(im, 0, 14, 32, 15, st_dk)
    _fill(im, 1, 15, 31, 16, ink)
    return im


def _make_m046_prop_sedum_roof_2x1() -> Image.Image:
    """32x16 Nordic living green-roof sedum & wildflower meadow module with cedar curb & eco-vent."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    ink = rc("ink", 1)
    cd_dk, cd_mid, cd_hi, cd_top = rc("cedar", 1), rc("cedar", 3), rc("cedar", 5), rc("cedar", 6)
    ms_dk, ms_mid, ms_hi, ms_top = rc("moss", 1), rc("moss", 3), rc("moss", 4), rc("moss", 5)
    fl_dk, fl_mid, fl_hi, fl_top = rc("foliage", 1), rc("foliage", 3), rc("foliage", 4), rc("foliage", 6)
    yl_hi = rc("yellow", 5)
    pk_hi = rc("pink", 4)
    wh_hi = rc("white", 5)
    st_dk, st_mid, st_hi = rc("steel", 1), rc("steel", 3), rc("steel", 5)
    gl_hi = rc("glass", 5)

    # Outer cedar retaining tray border (x=1..31, y=2..15)
    _fill(im, 1, 2, 31, 15, ink)
    _fill(im, 2, 3, 30, 14, cd_dk)
    # 3/4 top-down front & side cedar rim thickness
    _fill(im, 2, 11, 30, 13, cd_hi)
    _fill(im, 2, 13, 30, 14, cd_mid)
    _fill(im, 2, 2, 30, 3, cd_top)
    _fill(im, 1, 3, 2, 14, cd_mid)
    _fill(im, 30, 3, 31, 14, cd_dk)

    # Lush layered sedum & Nordic meadow turf filling the tray (x=3..29, y=2..11)
    _fill(im, 3, 3, 29, 11, ms_dk)
    _fill(im, 3, 3, 29, 10, fl_mid)
    # Organic billowing sedum mounds rising slightly over rear edge (y=1..9)
    for mx, my, mw, col in (
        (4, 2, 5, fl_hi), (10, 1, 6, ms_hi), (17, 2, 5, fl_hi),
        (5, 5, 7, ms_mid), (13, 4, 7, fl_hi), (8, 7, 8, ms_hi),
        (4, 8, 5, fl_top), (15, 7, 6, ms_top), (11, 3, 4, fl_top),
    ):
        _fill(im, mx, my, mx + mw, my + 3, col)
    # Subtle Nordic meadow wildflowers (clover, buttercup, heather)
    for fx, fy, fcol in (
        (6, 4, yl_hi), (12, 3, wh_hi), (15, 6, pk_hi),
        (9, 8, yl_hi), (18, 4, wh_hi), (7, 7, pk_hi),
    ):
        _set(im, fx, fy, fcol)

    # Integrated circular Nordic heat-recovery eco-skylight/vent on right third (x=22..28, y=4..10)
    _fill(im, 22, 4, 28, 10, st_dk)
    _fill(im, 23, 5, 27, 9, st_hi)
    _fill(im, 24, 6, 26, 8, gl_hi)
    _set(im, 23, 5, wh_hi)
    _fill(im, 22, 9, 28, 10, st_mid)

    # Ground shadow lip
    _fill(im, 2, 14, 30, 15, cd_dk)
    _fill(im, 3, 15, 29, 16, ink)
    return im


def _make_m046_sign_fika_nordic_2x1() -> Image.Image:
    """32x16 Minimalist Scandinavian timber & matte-slate fascia signboard with warm fika emblem."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    ink = rc("ink", 1)
    tl_dk, tl_mid = rc("tile", 0), rc("tile", 1)
    cd_dk, cd_mid, cd_hi, cd_top = rc("cedar", 1), rc("cedar", 3), rc("cedar", 5), rc("cedar", 6)
    cr_mid, cr_hi = rc("cream", 4), rc("cream", 6)
    yl_mid, yl_hi = rc("yellow", 3), rc("yellow", 5)
    st_mid = rc("steel", 3)

    # Warm cedar wood sign casing (x=2..30, y=2..14)
    _fill(im, 2, 2, 30, 14, ink)
    _fill(im, 2, 2, 30, 4, cd_top)
    _fill(im, 2, 12, 30, 14, cd_mid)
    _fill(im, 2, 3, 4, 13, cd_hi)
    _fill(im, 28, 3, 30, 13, cd_dk)

    # Matte Scandinavian slate fascia face (x=4..28, y=4..12)
    _fill(im, 4, 4, 28, 12, tl_dk)
    _fill(im, 5, 5, 27, 11, tl_mid)

    # Left warm golden fika coffee-cup / bakery emblem (x=6..11, y=5..11)
    _fill(im, 6, 7, 10, 10, yl_mid)
    _fill(im, 7, 7, 9, 9, yl_hi)
    _set(im, 10, 8, yl_hi)  # cup handle
    _set(im, 7, 5, cr_hi)   # steam wisp
    _set(im, 9, 6, cr_mid)

    # Crisp Nordic minimalist sans-serif lettering bars (x=13..26)
    _fill(im, 13, 6, 26, 7, cr_hi)
    _fill(im, 13, 7, 15, 10, cr_hi)
    _fill(im, 17, 8, 20, 9, cr_mid)
    _fill(im, 21, 7, 23, 10, cr_hi)
    _fill(im, 24, 8, 26, 10, yl_hi)
    # Subtle Scandinavian geometric dot divider
    _set(im, 16, 9, yl_hi)

    # Bottom steel bracket pins & shadow (y=14..16)
    _fill(im, 5, 14, 8, 15, st_mid)
    _fill(im, 24, 14, 27, 15, st_mid)
    _fill(im, 3, 14, 29, 15, cd_dk)
    _fill(im, 4, 15, 28, 16, ink)
    return im


def _make_m046_prop_bike_shelter_2x1() -> Image.Image:
    """32x16 Scandinavian timber-canopy commuter bicycle rack with 3 parked Nordic bikes."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    ink = rc("ink", 1)
    cd_dk, cd_mid, cd_hi, cd_top = rc("cedar", 1), rc("cedar", 3), rc("cedar", 5), rc("cedar", 6)
    gl_mid, gl_hi, gl_top = rc("glass", 3), rc("glass", 5), rc("glass", 6)
    st_dk, st_mid, st_hi = rc("steel", 1), rc("steel", 3), rc("steel", 5)
    pv_dk, pv_mid, pv_hi = rc("pavement", 2), rc("pavement", 4), rc("pavement", 5)
    tl_hi = rc("teal", 4)
    rd_hi = rc("red", 4)
    yl_hi = rc("yellow", 4)

    # Sloped 3/4 cedar & tempered-glass bicycle shelter canopy (y=0..5, x=1..31)
    _fill(im, 1, 0, 31, 5, ink)
    _fill(im, 2, 1, 30, 4, gl_mid)
    _fill(im, 2, 1, 30, 2, cd_top)
    _fill(im, 2, 4, 30, 5, cd_hi)
    # Glass skylight ribs across canopy
    for rx in (6, 12, 18, 24):
        _fill(im, rx, 1, rx + 1, 5, cd_mid)
        _set(im, rx + 2, 2, gl_top)
        _set(im, rx + 3, 3, gl_hi)

    # Three sturdy timber shelter columns (x=2, x=15, x=29, y=5..14)
    for px in (2, 15, 29):
        _fill(im, px, 5, px + 2, 14, cd_dk)
        _fill(im, px, 5, px + 1, 14, cd_hi)

    # Rear galvanized bicycle rack rail (y=8..10)
    _fill(im, 3, 8, 29, 9, st_hi)
    _fill(im, 3, 9, 29, 10, st_dk)

    # Three parked Nordic commuter bicycles (x=5..10, x=11..15, x=19..27)
    for bx, col in ((5, tl_hi), (10, rd_hi), (19, yl_hi), (24, tl_hi)):
        # Handlebar & frame
        _fill(im, bx, 7, bx + 3, 8, st_hi)
        _fill(im, bx + 1, 8, bx + 2, 12, col)
        _set(im, bx, 9, col)
        _set(im, bx + 2, 9, col)
        # Tire grounded into concrete rack pad
        _fill(im, bx, 10, bx + 3, 14, st_dk)
        _set(im, bx + 1, 11, st_mid)
        _set(im, bx + 1, 12, col)

    # Grounded concrete bicycle pad & curb (y=13..16)
    _fill(im, 1, 13, 31, 15, pv_mid)
    _fill(im, 1, 13, 31, 14, pv_hi)
    _fill(im, 1, 15, 31, 16, pv_dk)
    return im


def _make_m046_crown_nordic_gable_2x2() -> Image.Image:
    """32x32 Nordic pitched standing-seam copper & cedar rooftop clerestory atrium lantern."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    ink = rc("ink", 1)
    tl_dk, tl_mid, tl_hi, tl_top = rc("teal", 1), rc("teal", 2), rc("teal", 4), rc("teal", 5)
    cd_dk, cd_mid, cd_hi, cd_top = rc("cedar", 1), rc("cedar", 3), rc("cedar", 5), rc("cedar", 6)
    cw_mid, cw_hi = rc("coolwhite", 3), rc("coolwhite", 5)
    st_dk, st_mid, st_hi = rc("steel", 1), rc("steel", 3), rc("steel", 5)
    gl_dk, gl_mid, gl_hi = rc("glass", 1), rc("glass", 3), rc("glass", 5)
    yl_mid, yl_hi = rc("yellow", 3), rc("yellow", 5)

    # Pitched standing-seam patinated copper gable roof (y=2..14)
    for row in range(12):
        y = 2 + row
        half = 2 + row  # x goes from 16-half .. 16+half -> at row=11, half=13 -> x=3..29
        x0 = max(1, 16 - half)
        x1 = min(31, 16 + half)
        _fill(im, x0, y, x1, y + 1, ink)
        if x1 - x0 > 2:
            _fill(im, x0 + 1, y, x1 - 1, y + 1, tl_mid)
            # Sunlit left slope vs shaded right slope
            _fill(im, x0 + 1, y, 16, y + 1, tl_hi)
            # Standing-seam vertical copper ribs
            for sx in range(x0 + 2, x1 - 1, 3):
                _set(im, sx, y, tl_dk if sx >= 16 else tl_top)
        # Crisp white-trimmed bargeboard edge
        _set(im, x0 + 1, y, cw_hi)
        _set(im, x1 - 2, y, st_mid)

    # Copper ridge cap finial (y=1..3, x=14..18)
    _fill(im, 14, 1, 18, 2, tl_top)
    _fill(im, 13, 2, 19, 3, cw_hi)

    # Main cedar-and-glass Nordic clerestory lantern body (x=3..29, y=13..27)
    _fill(im, 3, 13, 29, 27, ink)
    _fill(im, 4, 13, 28, 26, cd_mid)
    _fill(im, 4, 13, 6, 26, cd_hi)
    _fill(im, 26, 13, 28, 26, cd_dk)

    # Triangular apex clerestory glass tucked inside gable (y=7..13)
    for row in range(6):
        y = 7 + row
        half = 1 + row
        _fill(im, 16 - half, y, 16 + half, y + 1, gl_mid)
        if half >= 3:
            _fill(im, 16 - half + 1, y, 16 + half - 1, y + 1, yl_hi)
    _fill(im, 15, 7, 17, 14, cw_hi)  # center mullion spine

    # Wide multi-pane warm backlit clerestory windows (x=6..26, y=15..25)
    for gx0, gx1 in ((6, 11), (12, 20), (21, 26)):
        _fill(im, gx0, 15, gx1, 25, gl_dk)
        _fill(im, gx0, 15, gx1, 18, gl_mid)
        _set(im, gx0 + 1, 16, gl_hi)
        _fill(im, gx0, 19, gx1, 25, yl_mid)
        _fill(im, gx0 + 1, 20, gx1 - 1, 24, yl_hi)
        _fill(im, gx0, 18, gx1, 19, cw_hi)
    _fill(im, 15, 15, 17, 25, cw_hi)  # central vertical frame post

    # Grounded architectural concrete & zinc flashing curb base (x=2..30, y=26..31)
    _fill(im, 2, 26, 30, 31, ink)
    _fill(im, 3, 26, 29, 28, cw_hi)
    _fill(im, 3, 28, 29, 30, st_mid)
    for dx in range(4, 28, 4):
        _set(im, dx, 29, st_dk)
    _fill(im, 2, 30, 30, 31, st_dk)
    return im


def build_bespoke_parts() -> list[str]:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    for stale in PARTS_DIR.glob("m046_*.png"):
        stale.unlink()

    makers = [
        ("m046_win_nordic_glass_2x1", _make_m046_win_nordic_glass_2x1),
        ("m046_balc_nordic_cedar_2x1", _make_m046_balc_nordic_cedar_2x1),
        ("m046_prop_sedum_roof_2x1", _make_m046_prop_sedum_roof_2x1),
        ("m046_sign_fika_nordic_2x1", _make_m046_sign_fika_nordic_2x1),
        ("m046_prop_bike_shelter_2x1", _make_m046_prop_bike_shelter_2x1),
        ("m046_crown_nordic_gable_2x2", _make_m046_crown_nordic_gable_2x2),
    ]
    saved: list[str] = []
    for pid, fn in makers:
        im = fn()
        _check_single_component(im, pid)
        info = verify_modern_part(im, pid)
        assert info["dark0Ratio"] <= 0.32, f"{pid}: dark0Ratio={info['dark0Ratio']} > 0.32"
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
# 20 Distinct Scandinavian / Nordic Modern Timber, Eco & Urban Buildings
# ---------------------------------------------------------------------------

def build_20_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = [
        # 1. Copenhagen Nyhavn Colorful Harbor Townhouse (5x8)
        {
            "id": "m046_nyhavn_harbor_townhouse",
            "nameKo": "코펜하겐 뉘하운 운하 타운하우스",
            "nameEn": "Copenhagen Nyhavn Harbor Townhouse",
            "category": "residential",
            "style": "eu-nordic-nyhavn",
            "interior": "house",
            "width": 5,
            "height": 8,
            "tags": ["copenhagen", "nyhavn", "denmark", "harbor", "townhouse", "nordic", "코펜하겐", "뉘하운", "타운하우스", "북유럽"],
            "doorEvents": [{"x": 1, "y": 7, "w": 1, "h": 1}],
            "stamps": [
                *sloped_roof("eu_roof_red", 0, 0, 5, rows=3),
                st("eu_win_dormer", 2, 1),
                st("eu_prop_chimney_pots", 4, 1),
                *wall_block("eu_wall_ochre", 0, 3, 7, 5, bottom_gf=False),
                *wall_block("eu_wall_victorian", 0, 7, 8, 5, bottom_gf=True),
                st("eu_win_shutter", 1, 3),
                st("eu_win_casement_lit", 3, 3),
                st("eu_win_casement_lit", 1, 4),
                st("eu_win_shutter", 3, 4),
                st("eu_win_casement", 1, 5),
                st("eu_win_casement_lit", 3, 5),
                st("eu_prop_flowerbox_1x1", 1, 6),
                st("eu_awning_cafe_2x1", 2, 6),
                st("eu_door_med_1x1", 1, 7),
                st("eu_win_shop_2x1", 2, 7),
            ],
        },

        # 2. Stockholm Gamla Stan Ochre Townhouse (6x8)
        {
            "id": "m046_gamla_stan_townhouse",
            "nameKo": "스톡홀름 감라스탄 황토 타운하우스",
            "nameEn": "Stockholm Gamla Stan Ochre Townhouse",
            "category": "residential",
            "style": "eu-nordic-stockholm",
            "interior": "apartment",
            "width": 6,
            "height": 8,
            "tags": ["stockholm", "gamla-stan", "sweden", "ochre", "townhouse", "nordic", "스톡홀름", "감라스탄", "타운하우스"],
            "doorEvents": [{"x": 2, "y": 7, "w": 2, "h": 1}],
            "stamps": [
                *sloped_roof("eu_roof_slate", 0, 0, 6, rows=3),
                st("m046_crown_nordic_gable_2x2", 2, 0),
                st("eu_prop_chimney_pots", 5, 1),
                *wall_block("eu_wall_ochre", 0, 3, 7, 6, bottom_gf=False),
                *wall_block("eu_wall_haussmann", 0, 7, 8, 6, bottom_gf=True),
                st("eu_win_casement_lit", 1, 3),
                st("eu_win_casement", 4, 3),
                st("eu_win_french_balc", 1, 4),
                st("eu_win_french_balc", 4, 4),
                st("eu_win_casement_lit", 1, 5),
                st("eu_win_casement_lit", 2, 5),
                st("eu_win_casement", 4, 5),
                st("eu_prop_flowerbox_1x1", 1, 6),
                st("eu_prop_flowerbox_1x1", 4, 6),
                st("eu_win_arched", 1, 7),
                st("eu_door_haussmann_2x1", 2, 7),
                st("eu_win_arched", 4, 7),
            ],
        },

        # 3. Modern Cedar-and-Glass Nordic Eco-House (7x6)
        {
            "id": "m046_nordic_cedar_eco_house",
            "nameKo": "북유럽 시더·글라스 친환경 주택",
            "nameEn": "Modern Cedar-and-Glass Nordic Eco-House",
            "category": "residential",
            "style": "eu-nordic-eco",
            "interior": "house",
            "width": 7,
            "height": 6,
            "tags": ["nordic", "cedar", "glass", "eco-house", "timber", "scandinavian", "친환경주택", "목조주택", "시더"],
            "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
            "stamps": [
                # Left 2-story cedar eco volume (x=0..3, y=0..5)
                flat_deck("eu_deck_nordic", 0, 0, 4, 2),
                st("m046_prop_sedum_roof_2x1", 1, 0),
                *wall_block("eu_wall_nordic", 0, 2, 6, 4),
                # Right stepped glass pavilion wing (x=4..6, y=1..5)
                flat_deck("eu_deck_zinc", 4, 1, 3, 2),
                st("eu_prop_solar_2x1", 4, 1),
                *wall_block("gl_wall_glass_dubai", 4, 3, 6, 3),
                # Facade windows, balcony & timber entrance
                st("m046_win_nordic_glass_2x1", 1, 2),
                st("m046_balc_nordic_cedar_2x1", 1, 3),
                st("gl_win_ribbon", 4, 3),
                st("gl_win_ribbon", 5, 3),
                st("m046_win_nordic_glass_2x1", 4, 4),
                st("eu_door_glass_2x1", 1, 5),
                st("eu_win_shop_2x1", 4, 5),
            ],
        },

        # 4. Oslo Fjord-Side Timber Apartment (9x9)
        {
            "id": "m046_oslo_fjord_timber_apt",
            "nameKo": "오슬로 피오르 목조 아파트",
            "nameEn": "Oslo Fjord-Side Timber Apartment",
            "category": "residential",
            "style": "eu-nordic-timber",
            "interior": "apartment",
            "width": 9,
            "height": 9,
            "tags": ["oslo", "norway", "fjord", "timber", "apartment", "mass-timber", "오슬로", "목조아파트", "피오르"],
            "doorEvents": [{"x": 3, "y": 8, "w": 2, "h": 1}],
            "stamps": [
                # Central 9-row mass-timber core (x=2..6, y=0..8)
                flat_deck("eu_deck_nordic", 2, 0, 5, 2),
                st("m046_prop_sedum_roof_2x1", 2, 0),
                st("eu_prop_skylight_2x1", 4, 0),
                *wall_block("eu_wall_nordic", 2, 2, 8, 5, bottom_gf=False),
                # Stepped side terrace wings (x=0..1 and x=7..8, y=2..8)
                flat_deck("eu_deck_nordic", 0, 2, 2, 2),
                *wall_block("eu_wall_nordic", 0, 4, 8, 2, bottom_gf=False),
                flat_deck("eu_deck_nordic", 7, 2, 2, 2),
                *wall_block("eu_wall_nordic", 7, 4, 8, 2, bottom_gf=False),
                # Ground-floor architectural concrete podium (x=0..8, y=8)
                *wall_block("gl_wall_panelka", 0, 8, 9, 9, bottom_gf=True),
                # Timber balconies & panoramic glazing
                st("m046_win_nordic_glass_2x1", 3, 2),
                st("m046_balc_nordic_cedar_2x1", 3, 3),
                st("eu_win_casement_lit", 0, 4),
                st("m046_win_nordic_glass_2x1", 2, 4),
                st("m046_win_nordic_glass_2x1", 5, 4),
                st("eu_win_casement_lit", 8, 4),
                st("m046_balc_nordic_cedar_2x1", 0, 5),
                st("m046_balc_nordic_cedar_2x1", 3, 5),
                st("m046_balc_nordic_cedar_2x1", 7, 5),
                st("eu_win_casement", 1, 6),
                st("m046_win_nordic_glass_2x1", 3, 6),
                st("eu_win_casement_lit", 7, 6),
                st("m046_balc_nordic_cedar_2x1", 3, 7),
                st("eu_win_shop_2x1", 1, 8),
                st("eu_door_glass_2x1", 3, 8),
                st("m046_prop_bike_shelter_2x1", 6, 8),
            ],
        },

        # 5. Scandinavian Fika Bakery & Coffee Roaster (7x6)
        {
            "id": "m046_scandi_fika_bakery",
            "nameKo": "스칸디나비아 피카 베이커리 & 로스터리",
            "nameEn": "Scandinavian Fika Bakery & Coffee Roaster",
            "category": "commercial",
            "style": "eu-nordic-cafe",
            "interior": "cafe",
            "width": 7,
            "height": 6,
            "tags": ["fika", "bakery", "coffee", "roaster", "cafe", "nordic", "sweden", "피카", "베이커리", "카페"],
            "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
            "stamps": [
                *sloped_roof("eu_roof_slate", 0, 0, 7, rows=2),
                st("eu_prop_skylight_2x1", 1, 0),
                st("eu_prop_chimney_pots", 5, 0),
                *wall_block("eu_wall_haussmann", 0, 2, 4, 7, bottom_gf=False),
                *wall_block("eu_wall_nordic", 0, 4, 6, 7, bottom_gf=True),
                st("eu_win_casement_lit", 1, 2),
                st("eu_win_casement_lit", 3, 2),
                st("eu_win_casement", 5, 2),
                st("m046_sign_fika_nordic_2x1", 2, 3),
                st("eu_prop_flowerbox_1x1", 5, 3),
                st("eu_awning_cafe_2x1", 1, 4),
                st("eu_awning_cafe_2x1", 4, 4),
                st("eu_door_glass_2x1", 1, 5),
                st("eu_win_shop_2x1", 4, 5),
            ],
        },

        # 6. Nordic Minimalist Furniture Showroom (9x7)
        {
            "id": "m046_nordic_furniture_showroom",
            "nameKo": "북유럽 미니멀 가구 쇼룸",
            "nameEn": "Nordic Minimalist Furniture Showroom",
            "category": "commercial",
            "style": "eu-nordic-design",
            "interior": "shop",
            "width": 9,
            "height": 7,
            "tags": ["furniture", "showroom", "minimalist", "design", "nordic", "scandinavian", "가구쇼룸", "미니멀", "디자인"],
            "doorEvents": [{"x": 3, "y": 6, "w": 2, "h": 1}],
            "stamps": [
                flat_deck("eu_deck_zinc", 0, 0, 9, 2),
                st("eu_prop_skylight_2x1", 1, 0),
                st("m046_prop_sedum_roof_2x1", 3, 0),
                st("eu_prop_skylight_2x1", 6, 0),
                *wall_block("gl_wall_civic_white", 0, 2, 5, 9, bottom_gf=False),
                *wall_block("eu_wall_nordic", 0, 5, 7, 9, bottom_gf=True),
                st("m046_win_nordic_glass_2x1", 1, 2),
                st("m046_win_nordic_glass_2x1", 3, 2),
                st("m046_win_nordic_glass_2x1", 6, 2),
                st("gl_win_ribbon", 1, 3),
                st("gl_win_ribbon", 2, 3),
                st("m046_balc_nordic_cedar_2x1", 3, 3),
                st("gl_win_ribbon", 6, 3),
                st("gl_win_ribbon", 7, 3),
                st("m046_sign_fika_nordic_2x1", 3, 4),
                st("eu_win_shop_2x1", 1, 5),
                st("eu_win_shop_2x1", 6, 5),
                st("eu_win_shop_2x1", 1, 6),
                st("eu_door_glass_2x1", 3, 6),
                st("eu_win_shop_2x1", 6, 6),
            ],
        },

        # 7. Green-Roof Eco-Housing Block (10x8)
        {
            "id": "m046_green_roof_ecoblock",
            "nameKo": "그린루프 친환경 주거 블록",
            "nameEn": "Green-Roof Eco-Housing Block",
            "category": "residential",
            "style": "eu-nordic-eco",
            "interior": "apartment",
            "width": 10,
            "height": 8,
            "tags": ["green-roof", "eco-housing", "sedum", "sustainable", "nordic", "apartment", "그린루프", "친환경", "주거블록"],
            "doorEvents": [
                {"x": 2, "y": 7, "w": 2, "h": 1},
                {"x": 6, "y": 7, "w": 1, "h": 1},
            ],
            "stamps": [
                # Left main eco-living block (x=0..5, y=0..7)
                flat_deck("eu_deck_nordic", 0, 0, 6, 2),
                st("m046_prop_sedum_roof_2x1", 1, 0),
                st("m046_prop_sedum_roof_2x1", 3, 0),
                *wall_block("eu_wall_nordic", 0, 2, 8, 6),
                # Right stepped green-terrace wing (x=6..9, y=2..7)
                flat_deck("eu_deck_nordic", 6, 2, 4, 2),
                st("m046_prop_sedum_roof_2x1", 7, 2),
                *wall_block("gl_wall_civic_white", 6, 4, 8, 4),
                # Facade windows, cedar balconies & bike rack
                st("m046_win_nordic_glass_2x1", 1, 2),
                st("m046_win_nordic_glass_2x1", 3, 2),
                st("m046_balc_nordic_cedar_2x1", 1, 3),
                st("m046_balc_nordic_cedar_2x1", 3, 3),
                st("eu_win_casement_lit", 1, 4),
                st("m046_win_nordic_glass_2x1", 3, 4),
                st("m046_win_nordic_glass_2x1", 7, 4),
                st("m046_balc_nordic_cedar_2x1", 1, 5),
                st("eu_win_casement_lit", 4, 5),
                st("m046_balc_nordic_cedar_2x1", 7, 5),
                st("eu_win_casement", 1, 6),
                st("eu_win_casement_lit", 3, 6),
                st("eu_win_casement_lit", 7, 6),
                st("eu_door_glass_2x1", 2, 7),
                st("gl_door_apt_1x1", 6, 7),
                st("m046_prop_bike_shelter_2x1", 7, 7),
            ],
        },

        # 8. Solar-Roof Passive Townhouse (8x7)
        {
            "id": "m046_solar_passive_townhouse",
            "nameKo": "태양광 패시브하우스 연립주택",
            "nameEn": "Solar-Roof Passive Townhouse",
            "category": "residential",
            "style": "eu-nordic-passive",
            "interior": "house",
            "width": 8,
            "height": 7,
            "tags": ["solar", "passive-house", "eco", "townhouse", "nordic", "태양광", "패시브하우스", "연립주택"],
            "doorEvents": [
                {"x": 1, "y": 6, "w": 2, "h": 1},
                {"x": 5, "y": 6, "w": 1, "h": 1},
            ],
            "stamps": [
                *sloped_roof("gl_roof_steel", 0, 0, 8, rows=3),
                st("eu_prop_skylight_2x1", 3, 0),
                st("eu_prop_solar_2x1", 1, 1),
                st("eu_prop_solar_2x1", 5, 1),
                *wall_block("eu_wall_nordic", 0, 3, 7, 8),
                st("m046_win_nordic_glass_2x1", 1, 3),
                st("m046_win_nordic_glass_2x1", 5, 3),
                st("m046_balc_nordic_cedar_2x1", 1, 4),
                st("m046_balc_nordic_cedar_2x1", 5, 4),
                st("eu_win_casement_lit", 1, 5),
                st("eu_win_casement", 3, 5),
                st("eu_win_casement_lit", 5, 5),
                st("eu_door_glass_2x1", 1, 6),
                st("eu_door_med_1x1", 5, 6),
                st("eu_prop_flowerbox_1x1", 6, 6),
            ],
        },

        # 9. Red-Timber Nordic Family Cottage (6x5)
        {
            "id": "m046_falu_red_nordic_cottage",
            "nameKo": "북유럽 팔루 레드 목조 패밀리 코티지",
            "nameEn": "Red-Timber Nordic Family Cottage",
            "category": "residential",
            "style": "eu-nordic-cottage",
            "interior": "house",
            "width": 6,
            "height": 5,
            "tags": ["falu-red", "cottage", "sweden", "norway", "family-home", "nordic", "코티지", "빨간목조주택", "북유럽주택"],
            "doorEvents": [{"x": 2, "y": 4, "w": 1, "h": 1}],
            "stamps": [
                *sloped_roof("eu_roof_slate", 0, 0, 6, rows=2),
                st("eu_prop_chimney_pots", 4, 0),
                st("eu_win_dormer", 2, 1),
                *wall_block("eu_wall_victorian", 0, 2, 5, 6),
                st("eu_win_casement_lit", 1, 2),
                st("eu_win_casement_lit", 4, 2),
                st("eu_win_shutter", 1, 3),
                st("eu_win_shutter", 4, 3),
                st("eu_door_med_1x1", 2, 4),
                st("eu_prop_flowerbox_1x1", 4, 4),
            ],
        },

        # 10. Helsinki Functionalist White Apartment (9x9)
        {
            "id": "m046_helsinki_func_white_apt",
            "nameKo": "헬싱키 기능주의 화이트 아파트",
            "nameEn": "Helsinki Functionalist White Apartment",
            "category": "residential",
            "style": "eu-nordic-functionalist",
            "interior": "apartment",
            "width": 9,
            "height": 9,
            "tags": ["helsinki", "finland", "functionalist", "white", "modernist", "apartment", "헬싱키", "기능주의", "아파트"],
            "doorEvents": [{"x": 3, "y": 8, "w": 2, "h": 1}],
            "stamps": [
                flat_deck("eu_deck_zinc", 0, 0, 9, 2),
                st("eu_prop_skylight_2x1", 1, 0),
                st("gl_prop_penthouse_2x2", 6, 0),
                *wall_block("gl_wall_civic_white", 0, 2, 9, 9),
                # Crisp horizontal ribbon windows + warm cedar functionalist balconies
                st("gl_win_ribbon", 1, 2),
                st("gl_win_ribbon", 2, 2),
                st("gl_win_ribbon", 3, 2),
                st("gl_win_ribbon", 4, 2),
                st("gl_win_ribbon", 5, 2),
                st("gl_win_ribbon", 7, 2),
                st("m046_balc_nordic_cedar_2x1", 1, 3),
                st("gl_win_ribbon", 4, 3),
                st("gl_win_ribbon", 5, 3),
                st("m046_balc_nordic_cedar_2x1", 6, 3),
                st("gl_win_ribbon", 1, 4),
                st("gl_win_ribbon", 2, 4),
                st("gl_win_ribbon", 3, 4),
                st("gl_win_ribbon", 4, 4),
                st("gl_win_ribbon", 5, 4),
                st("gl_win_ribbon", 7, 4),
                st("m046_balc_nordic_cedar_2x1", 1, 5),
                st("m046_win_nordic_glass_2x1", 4, 5),
                st("m046_balc_nordic_cedar_2x1", 6, 5),
                st("gl_win_ribbon", 1, 6),
                st("gl_win_ribbon", 2, 6),
                st("gl_win_ribbon", 4, 6),
                st("gl_win_ribbon", 5, 6),
                st("gl_win_ribbon", 7, 6),
                st("eu_win_casement_lit", 1, 7),
                st("eu_win_casement_lit", 4, 7),
                st("eu_win_casement", 7, 7),
                st("eu_win_shop_2x1", 1, 8),
                st("eu_door_glass_2x1", 3, 8),
                st("m046_prop_bike_shelter_2x1", 6, 8),
            ],
        },

        # 11. Design Studio & Architecture Office (8x7)
        {
            "id": "m046_nordic_design_studio",
            "nameKo": "북유럽 건축·디자인 스튜디오",
            "nameEn": "Nordic Design Studio & Architecture Office",
            "category": "commercial",
            "style": "eu-nordic-studio",
            "interior": "office",
            "width": 8,
            "height": 7,
            "tags": ["design-studio", "architecture", "office", "nordic", "atelier", "디자인스튜디오", "건축사무소", "오피스"],
            "doorEvents": [{"x": 3, "y": 6, "w": 2, "h": 1}],
            "stamps": [
                flat_deck("eu_deck_zinc", 0, 0, 8, 2),
                st("eu_prop_skylight_2x1", 1, 0),
                st("m046_crown_nordic_gable_2x2", 3, 0),
                st("eu_prop_solar_2x1", 5, 0),
                *wall_block("gl_wall_glass_dubai", 0, 2, 5, 8, bottom_gf=False),
                *wall_block("eu_wall_nordic", 0, 5, 7, 8, bottom_gf=True),
                st("m046_win_nordic_glass_2x1", 1, 2),
                st("m046_win_nordic_glass_2x1", 5, 2),
                st("gl_win_ribbon", 1, 3),
                st("gl_win_ribbon", 2, 3),
                st("gl_win_ribbon", 3, 3),
                st("gl_win_ribbon", 4, 3),
                st("gl_win_ribbon", 5, 3),
                st("gl_win_ribbon", 6, 3),
                st("m046_win_nordic_glass_2x1", 1, 4),
                st("m046_win_nordic_glass_2x1", 5, 4),
                st("m046_sign_fika_nordic_2x1", 3, 5),
                st("eu_win_shop_2x1", 1, 6),
                st("eu_door_glass_2x1", 3, 6),
                st("eu_win_shop_2x1", 5, 6),
            ],
        },

        # 12. Lakeside Sauna & Bathhouse Pavilion (7x5)
        {
            "id": "m046_lakeside_sauna_pavilion",
            "nameKo": "호숫가 북유럽 사우나 & 목욕 파빌리온",
            "nameEn": "Lakeside Sauna & Bathhouse Pavilion",
            "category": "civic",
            "style": "eu-nordic-sauna",
            "interior": "bathhouse",
            "width": 7,
            "height": 5,
            "tags": ["sauna", "bathhouse", "lakeside", "finland", "timber", "pavilion", "사우나", "호숫가", "파빌리온"],
            "doorEvents": [{"x": 1, "y": 4, "w": 2, "h": 1}],
            "stamps": [
                *sloped_roof("eu_roof_slate", 0, 0, 7, rows=2),
                st("eu_prop_skylight_2x1", 1, 0),
                st("eu_prop_chimney_pots", 5, 0),
                *wall_block("eu_wall_nordic", 0, 2, 5, 7),
                st("eu_win_casement_lit", 1, 2),
                st("m046_win_nordic_glass_2x1", 3, 2),
                st("m046_balc_nordic_cedar_2x1", 3, 3),
                st("eu_door_glass_2x1", 1, 4),
                st("m046_win_nordic_glass_2x1", 4, 4),
            ],
        },

        # 13. Bike-Commuter Residential Courtyard (11x8)
        {
            "id": "m046_bike_commuter_courtyard",
            "nameKo": "자전거 통근자 친환경 중정 주택",
            "nameEn": "Bike-Commuter Residential Courtyard",
            "category": "residential",
            "style": "eu-nordic-courtyard",
            "interior": "apartment",
            "width": 11,
            "height": 8,
            "tags": ["bike", "courtyard", "copenhagen", "commuter", "eco", "apartment", "자전거", "중정주택", "친환경아파트"],
            "doorEvents": [{"x": 4, "y": 7, "w": 2, "h": 1}],
            "stamps": [
                # Left pitched courtyard wing (x=0..3, y=0..7)
                *sloped_roof("eu_roof_red", 0, 0, 4, rows=2),
                st("eu_prop_chimney_pots", 1, 0),
                *wall_block("eu_wall_ochre", 0, 2, 8, 4),
                # Recessed central green-roof bike courtyard gallery (x=4..6, y=2..7)
                flat_deck("eu_deck_nordic", 4, 2, 3, 2),
                st("m046_prop_sedum_roof_2x1", 4, 2),
                *wall_block("eu_wall_nordic", 4, 4, 8, 3),
                # Right pitched courtyard wing (x=7..10, y=0..7)
                *sloped_roof("eu_roof_red", 7, 0, 4, rows=2),
                st("eu_prop_chimney_pots", 9, 0),
                *wall_block("eu_wall_ochre", 7, 2, 8, 4),
                # Windows, balconies & twin commuter bike shelters
                st("eu_win_casement_lit", 1, 2),
                st("eu_win_casement", 2, 2),
                st("eu_win_casement", 8, 2),
                st("eu_win_casement_lit", 9, 2),
                st("m046_balc_nordic_cedar_2x1", 1, 4),
                st("m046_win_nordic_glass_2x1", 4, 4),
                st("m046_balc_nordic_cedar_2x1", 8, 4),
                st("eu_win_casement_lit", 1, 5),
                st("eu_win_casement_lit", 2, 5),
                st("m046_balc_nordic_cedar_2x1", 4, 5),
                st("eu_win_casement_lit", 8, 5),
                st("eu_win_casement", 9, 5),
                st("m046_prop_bike_shelter_2x1", 1, 7),
                st("eu_door_glass_2x1", 4, 7),
                st("m046_prop_bike_shelter_2x1", 8, 7),
            ],
        },

        # 14. Modern Nordic Public Library (11x8)
        {
            "id": "m046_nordic_public_library",
            "nameKo": "북유럽 모던 공공 도서관",
            "nameEn": "Modern Nordic Public Library",
            "category": "civic",
            "style": "eu-nordic-civic",
            "interior": "library",
            "width": 11,
            "height": 8,
            "tags": ["library", "civic", "oodi", "nordic", "timber", "cultural", "도서관", "공공도서관", "북유럽"],
            "doorEvents": [{"x": 4, "y": 7, "w": 2, "h": 1}],
            "stamps": [
                *sloped_roof("gl_roof_teal", 0, 0, 11, rows=2),
                st("eu_prop_skylight_2x1", 1, 0),
                st("m046_crown_nordic_gable_2x2", 4, 0),
                st("eu_prop_skylight_2x1", 8, 0),
                # Cantilevered warm timber upper reading hall (y=2..4)
                *wall_block("eu_wall_nordic", 0, 2, 5, 11, bottom_gf=False),
                # Bright white civic glass foyer base (y=5..7)
                *wall_block("gl_wall_civic_white", 0, 5, 8, 11, bottom_gf=True),
                st("m046_win_nordic_glass_2x1", 1, 2),
                st("m046_win_nordic_glass_2x1", 4, 2),
                st("m046_win_nordic_glass_2x1", 8, 2),
                st("m046_balc_nordic_cedar_2x1", 1, 3),
                st("m046_balc_nordic_cedar_2x1", 4, 3),
                st("m046_balc_nordic_cedar_2x1", 8, 3),
                st("gl_win_ribbon", 1, 5),
                st("gl_win_ribbon", 2, 5),
                st("gl_sign_civic_2x1", 4, 5),
                st("gl_win_ribbon", 8, 5),
                st("gl_win_ribbon", 9, 5),
                st("eu_win_shop_2x1", 1, 7),
                st("gl_door_civic_2x1", 4, 7),
                st("eu_win_shop_2x1", 8, 7),
            ],
        },

        # 15. Waterfront Seafood Market Hall (10x6)
        {
            "id": "m046_waterfront_seafood_hall",
            "nameKo": "항구 수산물 마켓 홀",
            "nameEn": "Waterfront Seafood Market Hall",
            "category": "commercial",
            "style": "eu-nordic-harbor",
            "interior": "market",
            "width": 10,
            "height": 6,
            "tags": ["seafood", "market-hall", "harbor", "waterfront", "bergen", "nordic", "수산시장", "마켓홀", "항구"],
            "doorEvents": [{"x": 4, "y": 5, "w": 2, "h": 1}],
            "stamps": [
                *sloped_roof("gl_roof_teal", 0, 0, 10, rows=3),
                st("m046_crown_nordic_gable_2x2", 4, 0),
                st("eu_prop_skylight_2x1", 1, 1),
                st("eu_prop_skylight_2x1", 7, 1),
                *wall_block("eu_wall_med", 0, 3, 6, 10),
                st("eu_win_arched", 1, 3),
                st("eu_win_arched", 2, 3),
                st("m046_sign_fika_nordic_2x1", 4, 3),
                st("eu_win_arched", 7, 3),
                st("eu_win_arched", 8, 3),
                st("gl_awning_blue_2x1", 1, 4),
                st("gl_awning_blue_2x1", 7, 4),
                st("eu_win_shop_2x1", 1, 5),
                st("eu_door_glass_2x1", 4, 5),
                st("eu_win_shop_2x1", 7, 5),
            ],
        },

        # 16. Eco-Kindergarten Timber Hall (9x6)
        {
            "id": "m046_eco_kindergarten_hall",
            "nameKo": "친환경 목조 숲속 유치원",
            "nameEn": "Eco-Kindergarten Timber Hall",
            "category": "civic",
            "style": "eu-nordic-eco",
            "interior": "school",
            "width": 9,
            "height": 6,
            "tags": ["kindergarten", "school", "eco", "timber", "green-roof", "nordic", "유치원", "친환경", "목조"],
            "doorEvents": [{"x": 4, "y": 5, "w": 2, "h": 1}],
            "stamps": [
                flat_deck("eu_deck_nordic", 0, 0, 9, 2),
                st("m046_prop_sedum_roof_2x1", 1, 0),
                st("m046_prop_sedum_roof_2x1", 4, 0),
                st("m046_prop_sedum_roof_2x1", 6, 0),
                *wall_block("eu_wall_nordic", 0, 2, 6, 9),
                st("m046_win_nordic_glass_2x1", 1, 2),
                st("eu_win_casement_lit", 4, 2),
                st("m046_win_nordic_glass_2x1", 6, 2),
                st("eu_prop_flowerbox_1x1", 3, 3),
                st("eu_prop_flowerbox_1x1", 5, 3),
                st("eu_awning_gelato_2x1", 1, 4),
                st("eu_awning_gelato_2x1", 6, 4),
                st("m046_prop_bike_shelter_2x1", 1, 5),
                st("eu_door_glass_2x1", 4, 5),
                st("eu_win_shop_2x1", 6, 5),
            ],
        },

        # 17. Organic Grocery & Deli (8x6)
        {
            "id": "m046_organic_grocery_deli",
            "nameKo": "북유럽 오가닉 식료품 & 델리",
            "nameEn": "Nordic Organic Grocery & Deli",
            "category": "commercial",
            "style": "eu-nordic-retail",
            "interior": "shop",
            "width": 8,
            "height": 6,
            "tags": ["organic", "grocery", "deli", "market", "nordic", "eco", "오가닉", "식료품점", "델리"],
            "doorEvents": [{"x": 3, "y": 5, "w": 2, "h": 1}],
            "stamps": [
                flat_deck("eu_deck_nordic", 0, 0, 8, 2),
                st("eu_prop_solar_2x1", 1, 0),
                st("m046_prop_sedum_roof_2x1", 5, 0),
                *wall_block("eu_wall_ochre", 0, 2, 4, 8, bottom_gf=False),
                *wall_block("eu_wall_nordic", 0, 4, 6, 8, bottom_gf=True),
                st("eu_win_casement_lit", 1, 2),
                st("eu_win_casement_lit", 3, 2),
                st("eu_win_casement", 4, 2),
                st("eu_win_casement_lit", 6, 2),
                st("m046_sign_fika_nordic_2x1", 3, 3),
                st("eu_awning_gelato_2x1", 1, 4),
                st("eu_awning_cafe_2x1", 5, 4),
                st("eu_win_shop_2x1", 1, 5),
                st("eu_door_glass_2x1", 3, 5),
                st("eu_win_shop_2x1", 5, 5),
            ],
        },

        # 18. Boutique Nordic Design Hotel (10x10)
        {
            "id": "m046_boutique_nordic_hotel",
            "nameKo": "부티크 북유럽 디자인 호텔",
            "nameEn": "Boutique Nordic Design Hotel",
            "category": "commercial",
            "style": "eu-nordic-hotel",
            "interior": "hotel",
            "width": 10,
            "height": 10,
            "tags": ["boutique-hotel", "design-hotel", "nordic", "scandinavian", "hotel", "부티크호텔", "디자인호텔"],
            "doorEvents": [{"x": 4, "y": 9, "w": 2, "h": 1}],
            "stamps": [
                # Central 10-row boutique tower (x=2..7, y=0..9)
                flat_deck("eu_deck_zinc", 2, 0, 6, 2),
                st("m046_crown_nordic_gable_2x2", 4, 0),
                st("eu_prop_solar_2x1", 2, 0),
                st("eu_prop_solar_2x1", 6, 0),
                *wall_block("eu_wall_haussmann", 2, 2, 8, 6, bottom_gf=False),
                # Flanking stepped wings (x=0..1 and x=8..9, y=2..9)
                flat_deck("eu_deck_nordic", 0, 2, 2, 2),
                *wall_block("eu_wall_haussmann", 0, 4, 8, 2, bottom_gf=False),
                flat_deck("eu_deck_nordic", 8, 2, 2, 2),
                *wall_block("eu_wall_haussmann", 8, 4, 8, 2, bottom_gf=False),
                # Warm timber ground podium lobby (x=0..9, y=8..9)
                *wall_block("eu_wall_nordic", 0, 8, 10, 10, bottom_gf=True),
                # Upper suite glazing & cedar terraces
                st("m046_win_nordic_glass_2x1", 3, 2),
                st("m046_win_nordic_glass_2x1", 5, 2),
                st("m046_balc_nordic_cedar_2x1", 4, 3),
                st("eu_win_french_balc", 1, 4),
                st("m046_win_nordic_glass_2x1", 3, 4),
                st("m046_win_nordic_glass_2x1", 5, 4),
                st("eu_win_french_balc", 8, 4),
                st("eu_win_casement_lit", 1, 6),
                st("m046_balc_nordic_cedar_2x1", 3, 6),
                st("m046_balc_nordic_cedar_2x1", 5, 6),
                st("eu_win_casement_lit", 8, 6),
                st("m046_sign_fika_nordic_2x1", 4, 8),
                st("eu_awning_cafe_2x1", 1, 8),
                st("eu_awning_cafe_2x1", 7, 8),
                st("eu_win_shop_2x1", 1, 9),
                st("eu_door_glass_2x1", 4, 9),
                st("eu_win_shop_2x1", 7, 9),
            ],
        },

        # 19. Twin Timber-Concrete Loft Block (12x9)
        {
            "id": "m046_twin_timber_concrete_loft",
            "nameKo": "트윈 목조·콘크리트 로프트 블록",
            "nameEn": "Twin Timber-Concrete Loft Block",
            "category": "residential",
            "style": "eu-nordic-loft",
            "interior": "apartment",
            "width": 12,
            "height": 9,
            "tags": ["twin-loft", "timber", "concrete", "malmo", "oslo", "waterfront", "로프트", "목조콘크리트", "트윈블록"],
            "doorEvents": [
                {"x": 1, "y": 8, "w": 2, "h": 1},
                {"x": 9, "y": 8, "w": 2, "h": 1},
            ],
            "stamps": [
                # Left mass-timber loft tower (x=0..4, y=0..8)
                flat_deck("eu_deck_nordic", 0, 0, 5, 2),
                st("m046_prop_sedum_roof_2x1", 1, 0),
                st("eu_prop_skylight_2x1", 3, 0),
                *wall_block("eu_wall_nordic", 0, 2, 9, 5),
                # Central recessed glazed atrium connector (x=5..6, y=3..8)
                flat_deck("gl_deck_conc", 5, 3, 2, 2),
                *wall_block("gl_wall_glass_dubai", 5, 5, 9, 2),
                # Right architectural-concrete loft tower (x=7..11, y=0..8)
                flat_deck("gl_deck_conc", 7, 0, 5, 2),
                st("eu_prop_solar_2x1", 8, 0),
                st("gl_prop_hvac", 10, 0),
                *wall_block("gl_wall_panelka", 7, 2, 9, 5),
                # Left timber loft facade
                st("m046_win_nordic_glass_2x1", 1, 2),
                st("m046_balc_nordic_cedar_2x1", 1, 3),
                st("m046_win_nordic_glass_2x1", 1, 4),
                st("m046_balc_nordic_cedar_2x1", 2, 5),
                st("m046_win_nordic_glass_2x1", 1, 6),
                st("eu_door_glass_2x1", 1, 8),
                # Center glazed connector
                st("gl_win_ribbon", 5, 5),
                st("gl_win_ribbon", 6, 5),
                st("m046_win_nordic_glass_2x1", 5, 6),
                st("m046_prop_bike_shelter_2x1", 5, 8),
                # Right concrete loft facade
                st("gl_win_ribbon", 8, 2),
                st("gl_win_ribbon", 9, 2),
                st("gl_win_ribbon", 10, 2),
                st("m046_balc_nordic_cedar_2x1", 8, 3),
                st("m046_win_nordic_glass_2x1", 8, 4),
                st("m046_balc_nordic_cedar_2x1", 9, 5),
                st("m046_win_nordic_glass_2x1", 8, 6),
                st("eu_door_glass_2x1", 9, 8),
            ],
        },

        # 20. Flagship Nordic Cultural Center (13x11)
        {
            "id": "m046_flagship_nordic_cultural_center",
            "nameKo": "북유럽 플래그십 문화센터",
            "nameEn": "Flagship Nordic Cultural Center",
            "category": "civic",
            "style": "eu-nordic-landmark",
            "interior": "museum",
            "width": 13,
            "height": 11,
            "tags": ["cultural-center", "landmark", "museum", "concert-hall", "nordic", "scandinavian", "문화센터", "랜드마크", "미술관"],
            "doorEvents": [
                {"x": 4, "y": 10, "w": 2, "h": 1},
                {"x": 7, "y": 10, "w": 2, "h": 1},
            ],
            "stamps": [
                # Central monumental timber-and-glass cultural drum (x=3..9, y=0..10)
                flat_deck("eu_deck_nordic", 3, 0, 7, 2),
                st("m046_prop_sedum_roof_2x1", 3, 0),
                st("m046_crown_nordic_gable_2x2", 5, 0),
                st("m046_prop_sedum_roof_2x1", 8, 0),
                *wall_block("gl_wall_glass_dubai", 3, 2, 5, 7, bottom_gf=False),
                *wall_block("eu_wall_nordic", 3, 5, 8, 7, bottom_gf=False),
                # Symmetrical stepped patinated-copper gallery wings (x=0..2 and x=10..12, y=2..7)
                *sloped_roof("gl_roof_teal", 0, 2, 3, rows=2),
                *wall_block("gl_wall_civic_white", 0, 4, 8, 3, bottom_gf=False),
                *sloped_roof("gl_roof_teal", 10, 2, 3, rows=2),
                *wall_block("gl_wall_civic_white", 10, 4, 8, 3, bottom_gf=False),
                # Full-width 13-tile white Nordic civic podium foyer (y=8..10)
                *wall_block("gl_wall_civic_white", 0, 8, 11, 13, bottom_gf=True),
                # Upper panoramic glass hall
                st("m046_win_nordic_glass_2x1", 4, 2),
                st("m046_win_nordic_glass_2x1", 7, 2),
                st("gl_win_ribbon", 4, 3),
                st("gl_win_ribbon", 5, 3),
                st("gl_win_ribbon", 6, 3),
                st("gl_win_ribbon", 7, 3),
                st("gl_win_ribbon", 8, 3),
                # Flanking white exhibition wings & central timber balconies
                st("m046_win_nordic_glass_2x1", 1, 4),
                st("m046_win_nordic_glass_2x1", 10, 4),
                st("m046_balc_nordic_cedar_2x1", 4, 5),
                st("m046_balc_nordic_cedar_2x1", 7, 5),
                st("eu_win_arched", 1, 6),
                st("m046_win_nordic_glass_2x1", 4, 6),
                st("m046_win_nordic_glass_2x1", 7, 6),
                st("eu_win_arched", 11, 6),
                # Grand civic foyer signage, gallery glass & commuter bike shelters
                st("gl_win_ribbon", 1, 8),
                st("gl_win_ribbon", 2, 8),
                st("gl_sign_civic_2x1", 5, 8),
                st("gl_win_ribbon", 10, 8),
                st("gl_win_ribbon", 11, 8),
                st("m046_win_nordic_glass_2x1", 1, 9),
                st("gl_awning_teal_2x1", 4, 9),
                st("gl_awning_teal_2x1", 7, 9),
                st("m046_win_nordic_glass_2x1", 10, 9),
                st("m046_prop_bike_shelter_2x1", 0, 10),
                st("eu_win_shop_2x1", 2, 10),
                st("gl_door_civic_2x1", 4, 10),
                st("gl_door_civic_2x1", 7, 10),
                st("eu_win_shop_2x1", 9, 10),
                st("m046_prop_bike_shelter_2x1", 11, 10),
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
