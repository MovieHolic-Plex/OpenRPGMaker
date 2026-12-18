"""Pack `m078_af_safari_lodges` — East & Southern Africa Safari Lodges, Eco-Resorts & Park Stations (20 Buildings).

Authors 6 bespoke signature safari-lodge hero parts (`m078_*`) into
`tiledata/modern-city/global2000/packs/m078_af_safari_lodges/parts/` and compiles
20 distinct 3/4 top-down Kenya / Tanzania / Botswana safari lodges, thatched eco-resorts,
conservation stations & park pavilions (widths 5..14, heights 5..10) into
`tiledata/modern-city/global2000/packs/m078_af_safari_lodges/`.

Strict guarantees:
- Locked `fable-city.json` palette (pv=0, av=0, #000000=0px, single 8-connected bespoke parts).
- Genuine 3/4 top-down roof depth (>= 2 roof rows on every building and wing).
- Grounded rooftop props strictly placed on solid roof cells (8-connected gate).
- Zero overlapping windows/doors and flush bottom-row `doorEvents`.

Run:
    PYTHONPATH=harness/building-gen python3 scripts/content/modern-bgen-v2/packs/m078_af_safari_lodges.py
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

PACK_ID = "m078_af_safari_lodges"
PACK_CODE = "m078"
REGION = "af"
PACK_TITLE = "아프리카 사파리 로지·생태 리조트 20종"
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
# 6 Bespoke Signature Safari Lodge Hero Parts (`m078_*`)
# ---------------------------------------------------------------------------

def _make_m078_crown_makuti_cupola_2x2() -> Image.Image:
    """32x32 Conical East African makuti-thatch cupola & raised acacia lookout lantern."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    wd_out, wd_dk, wd_mid, wd_hi = rc("wood", 0), rc("wood", 2), rc("wood", 4), rc("wood", 6)
    cd_mid, cd_hi = rc("cedar", 4), rc("cedar", 6)
    st_out, st_dk, st_mid, st_hi, st_top = (
        rc("straw", 0),
        rc("straw", 1),
        rc("straw", 3),
        rc("straw", 4),
        rc("straw", 5),
    )
    so_dk, so_mid, so_hi = rc("soil", 2), rc("soil", 4), rc("soil", 5)
    yl_dk, yl_mid, yl_hi = rc("yellow", 2), rc("yellow", 4), rc("yellow", 5)
    og_mid = rc("orange", 3)

    # Carved acacia timber finial spire & terracotta crown pot (x=14..18, y=0..6)
    _set(im, 15, 0, cd_hi)
    _set(im, 16, 0, cd_mid)
    _fill(im, 15, 1, 17, 3, cd_hi)
    _fill(im, 14, 2, 18, 5, og_mid)
    _fill(im, 14, 2, 16, 4, yl_hi)
    _fill(im, 13, 5, 19, 6, wd_dk)

    # Conical makuti-thatch upper dome with woven reed courses (y=6..16)
    cone_rows = [
        (6, 12, 20),
        (7, 10, 22),
        (8, 9, 23),
        (9, 8, 24),
        (10, 7, 25),
        (11, 6, 26),
        (12, 5, 27),
        (13, 4, 28),
        (14, 3, 29),
        (15, 3, 29),
    ]
    for y, x0, x1 in cone_rows:
        _fill(im, x0, y, x1, y + 1, st_out)
        mid = (x0 + x1) // 2
        for x in range(x0 + 1, x1 - 1):
            tuft = ((x + y * 2) % 3 == 0)
            band = (y in (9, 12))
            if band:
                col = st_dk if x >= mid else st_mid
            elif x < mid:
                col = st_top if tuft else st_hi
            else:
                col = st_dk if tuft else st_mid
            _set(im, x, y, col)

    # Tufted grass eave fringe & dark acacia ring beam (y=15..17)
    _fill(im, 2, 15, 30, 16, st_dk)
    for x in range(3, 29, 2):
        _set(im, x, 15, st_hi if x < 16 else st_mid)
    _fill(im, 4, 16, 28, 17, wd_out)

    # Open acacia-log clerestory vent gallery with warm safari lodge glow (y=17..23)
    _fill(im, 6, 17, 26, 23, wd_out)
    _fill(im, 7, 17, 25, 23, wd_mid)
    for bx0, bx1 in ((8, 12), (14, 18), (20, 24)):
        _fill(im, bx0, 18, bx1, 22, yl_dk)
        _fill(im, bx0, 18, bx1 - 1, 21, yl_mid)
        _set(im, bx0 + 1, 19, yl_hi)
    for px in (7, 12, 19, 24):
        _fill(im, px, 17, px + 1, 23, wd_hi if px < 16 else wd_dk)

    # Lower sweeping thatch collar skirt & ochre earth-stone base plinth (y=23..32)
    skirt_rows = [
        (23, 5, 27),
        (24, 4, 28),
        (25, 3, 29),
        (26, 2, 30),
        (27, 2, 30),
    ]
    for y, x0, x1 in skirt_rows:
        _fill(im, x0, y, x1, y + 1, st_out)
        mid = (x0 + x1) // 2
        for x in range(x0 + 1, x1 - 1):
            tuft = (x + y) % 3 == 0
            if x < mid:
                col = st_top if tuft else st_hi
            else:
                col = st_dk if tuft else st_mid
            _set(im, x, y, col)
    # Grounded earth-stone & cedar plinth flush at y=28..32
    _fill(im, 2, 28, 30, 29, wd_out)
    _fill(im, 4, 29, 28, 30, so_hi)
    _fill(im, 4, 30, 28, 31, so_mid)
    _fill(im, 4, 31, 28, 32, so_dk)
    return im


def _make_m078_balc_safari_deck_2x1() -> Image.Image:
    """32x16 Elevated acacia-timber savanna observation veranda with canvas drapes & camp lantern."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    wd_out, wd_dk, wd_mid, wd_hi = rc("wood", 0), rc("wood", 2), rc("wood", 4), rc("wood", 6)
    cd_mid, cd_hi = rc("cedar", 4), rc("cedar", 6)
    cr_lo, cr_mid, cr_hi = rc("cream", 2), rc("cream", 4), rc("cream", 6)
    yl_mid, yl_hi = rc("yellow", 3), rc("yellow", 5)
    og_mid = rc("orange", 3)
    st_mid = rc("steel", 4)

    # Top rough-hewn acacia timber beam (y=0..2)
    _fill(im, 1, 0, 31, 1, wd_out)
    _fill(im, 1, 1, 31, 2, cd_hi)
    _fill(im, 2, 2, 30, 12, wd_out)

    # Warm amber lodge interior behind open savanna doorway (x=3..29, y=2..11)
    _fill(im, 3, 2, 29, 11, wd_dk)
    _fill(im, 8, 3, 24, 10, yl_mid)
    _fill(im, 10, 4, 22, 9, yl_hi)
    # Center acacia timber mullion & warm hanging safari lantern
    _fill(im, 15, 2, 17, 11, wd_mid)
    _fill(im, 14, 4, 18, 7, og_mid)
    _fill(im, 15, 5, 17, 6, yl_hi)

    # Parted khaki-cream safari canvas curtains on left (x=3..8) & right (x=24..29)
    _fill(im, 3, 2, 8, 10, cr_mid)
    _fill(im, 3, 2, 6, 9, cr_hi)
    _fill(im, 7, 3, 9, 6, cr_lo)
    _fill(im, 24, 2, 29, 10, cr_mid)
    _fill(im, 26, 2, 29, 9, cr_lo)
    _fill(im, 23, 3, 25, 6, cr_hi)

    # Acacia log handrail & vertical pole balusters (y=8..13)
    _fill(im, 0, 8, 32, 9, cd_hi)
    _fill(im, 0, 9, 32, 10, wd_out)
    for bx in range(2, 31, 3):
        _fill(im, bx, 10, bx + 2, 13, wd_mid)
        _set(im, bx, 10, wd_hi)
    # Brass spotting telescope mounted on right railing for wildlife viewing
    _fill(im, 25, 6, 30, 8, st_mid)
    _fill(im, 26, 6, 29, 7, yl_hi)
    _fill(im, 27, 7, 29, 9, wd_mid)

    # Cantilevered timber observation deck & knee braces (y=12..16)
    _fill(im, 0, 12, 32, 13, cd_mid)
    _fill(im, 0, 13, 32, 15, wd_dk)
    for kx in (2, 10, 20, 28):
        _fill(im, kx, 14, kx + 2, 16, wd_out)
        _set(im, kx, 14, wd_hi)
    return im


def _make_m078_awning_canvas_shade_2x1() -> Image.Image:
    """32x16 Khaki safari canvas & acacia-pole sun-shade veranda canopy with brass camp lanterns."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    wd_out, wd_dk, wd_mid, wd_hi = rc("wood", 0), rc("wood", 2), rc("wood", 4), rc("wood", 6)
    cr_dk, cr_mid, cr_hi, cr_top = rc("cream", 1), rc("cream", 3), rc("cream", 4), rc("cream", 6)
    og_dk, og_mid, og_hi = rc("orange", 1), rc("orange", 3), rc("orange", 4)
    cd_mid, cd_hi = rc("cedar", 3), rc("cedar", 5)
    yl_hi = rc("yellow", 5)

    # Wall-mounted acacia ledger beam (y=2..4)
    _fill(im, 1, 2, 31, 3, wd_out)
    _fill(im, 1, 3, 31, 4, cd_hi)

    # Sloped khaki canvas awning with warm terracotta/ochre safari stripe ribs (y=4..10)
    for y in range(4, 10):
        for x in range(1, 31):
            stripe = ((x - 1) // 4) % 2 == 1
            pole = (x in (1, 11, 20, 30))
            if pole:
                col = cd_hi if y < 7 else cd_mid
            elif stripe:
                col = og_hi if y < 6 else (og_mid if y < 8 else og_dk)
            else:
                col = cr_top if y < 6 else (cr_hi if y < 8 else cr_mid)
            _set(im, x, y, col)

    # Scalloped canvas valance hem & timber fascia trim (y=10..12)
    _fill(im, 1, 10, 31, 11, wd_dk)
    for x in range(1, 31):
        if x % 3 != 0:
            _set(im, x, 11, cr_dk if ((x - 1) // 4) % 2 == 0 else og_dk)
        else:
            _set(im, x, 11, wd_out)

    # Twin acacia side struts & glowing brass camp lanterns tucked under valance (y=11..15)
    for px in (2, 28):
        _fill(im, px, 11, px + 2, 15, wd_mid)
        _set(im, px, 11, wd_hi)
    for lx in (8, 15, 22):
        _fill(im, lx, 11, lx + 2, 14, og_mid)
        _set(im, lx, 12, yl_hi)
        _set(im, lx + 1, 13, wd_out)
    return im


def _make_m078_sign_safari_lodge_2x1() -> Image.Image:
    """32x16 Hand-carved acacia safari lodge signboard with sunset emblem & Maasai bead trim."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    wd_out, wd_dk, wd_mid, wd_hi = rc("wood", 0), rc("wood", 2), rc("wood", 4), rc("wood", 6)
    cd_mid, cd_hi = rc("cedar", 4), rc("cedar", 6)
    rd_mid, rd_hi = rc("red", 3), rc("red", 4)
    tl_mid, tl_hi = rc("teal", 3), rc("teal", 4)
    og_mid, og_hi = rc("orange", 3), rc("orange", 4)
    yl_mid, yl_hi = rc("yellow", 3), rc("yellow", 5)
    cr_hi = rc("cream", 6)

    # Carved acacia plank frame with iron-wood end cleats (x=1..31, y=2..14)
    _fill(im, 1, 2, 31, 14, wd_out)
    _fill(im, 2, 3, 30, 13, wd_dk)
    _fill(im, 2, 3, 30, 4, cd_hi)
    _fill(im, 2, 12, 30, 13, wd_mid)

    # Maasai-inspired geometric beadwork border trim on left & right ends (x=3..6, x=26..29)
    for bx in (3, 26):
        _fill(im, bx, 4, bx + 3, 12, rd_mid)
        _fill(im, bx + 1, 5, bx + 2, 11, tl_hi)
        _set(im, bx, 6, yl_hi)
        _set(im, bx + 2, 6, yl_hi)
        _set(im, bx, 9, cr_hi)
        _set(im, bx + 2, 9, cr_hi)

    # Warm savanna sunset disc & acacia emblem on left-center (x=8..13, y=5..11)
    _fill(im, 8, 5, 13, 11, og_mid)
    _fill(im, 9, 5, 12, 8, yl_hi)
    _fill(im, 8, 7, 13, 8, wd_dk)  # flat-top acacia silhouette
    _fill(im, 10, 8, 11, 11, wd_dk)

    # Bold carved cream/gold lodge lettering glyphs (x=15..25, y=5..11)
    glyph_px = [
        # S-like
        (15, 5), (16, 5), (15, 6), (15, 7), (16, 7), (16, 8), (15, 9), (16, 9),
        # A-like
        (18, 5), (19, 5), (18, 6), (19, 6), (18, 7), (19, 7), (18, 8), (19, 8), (18, 9), (19, 9),
        # F-like
        (21, 5), (22, 5), (21, 6), (21, 7), (22, 7), (21, 8), (21, 9),
        # bar accent
        (24, 5), (24, 6), (24, 7), (24, 8), (24, 9),
    ]
    for gx, gy in glyph_px:
        _set(im, gx, gy, cr_hi if gy <= 6 else yl_mid)
    # Bottom carved underline & sturdy wall mounting brackets (y=13..15)
    _fill(im, 8, 10, 25, 11, og_hi)
    _fill(im, 5, 14, 8, 16, wd_mid)
    _fill(im, 24, 14, 27, 16, wd_mid)
    _set(im, 5, 14, cd_mid)
    _set(im, 24, 14, cd_mid)
    return im


def _make_m078_prop_acacia_planter_1x2() -> Image.Image:
    """16x32 Flat-topped savanna umbrella acacia & aloe in a terracotta-stone safari planter urn."""
    im = Image.new("RGBA", (16, 32), TRANSPARENT)
    fl_out, fl_dk, fl_mid, fl_hi, fl_top = (
        rc("foliage", 0),
        rc("foliage", 2),
        rc("foliage", 3),
        rc("foliage", 5),
        rc("foliage", 6),
    )
    ms_mid, ms_hi = rc("moss", 3), rc("moss", 5)
    wd_out, wd_dk, wd_mid, wd_hi = rc("wood", 0), rc("wood", 2), rc("wood", 4), rc("wood", 6)
    br_dk, br_mid, br_hi = rc("brick", 2), rc("brick", 4), rc("brick", 6)
    sn_dk, sn_mid, sn_hi = rc("stone", 2), rc("stone", 4), rc("stone", 5)
    og_hi = rc("orange", 4)

    # Signature flat-topped African umbrella acacia crown (y=2..11, x=0..16)
    _fill(im, 2, 2, 14, 4, fl_top)
    _fill(im, 1, 3, 15, 6, fl_hi)
    _fill(im, 0, 5, 16, 8, fl_mid)
    _fill(im, 1, 8, 15, 10, fl_dk)
    _fill(im, 3, 10, 13, 11, fl_out)
    # Sunlit olive-moss dappled highlights along flat top-left canopy
    for hx, hy in ((2, 2), (4, 2), (6, 2), (3, 3), (5, 3), (8, 3), (10, 3), (2, 4), (7, 4)):
        _set(im, hx, hy, fl_top if hx < 8 else ms_hi)
    for sx, sy in ((12, 6), (13, 7), (14, 6), (10, 8), (11, 9)):
        _set(im, sx, sy, fl_dk)

    # Spreading V-forked dark acacia branches & slender trunk (y=10..22)
    _fill(im, 4, 10, 7, 13, wd_dk)
    _fill(im, 9, 10, 12, 13, wd_dk)
    _fill(im, 6, 12, 10, 22, wd_out)
    _fill(im, 7, 12, 9, 22, wd_mid)
    _fill(im, 7, 12, 8, 21, wd_hi)

    # Terracotta safari planter rim with spiky savanna aloe leaves at base (y=19..24)
    for ax, ay, ac in ((3, 20, ms_hi), (4, 21, fl_hi), (5, 20, ms_mid), (11, 20, fl_hi), (12, 21, ms_mid), (10, 21, fl_mid)):
        _set(im, ax, ay, ac)
    _fill(im, 3, 22, 13, 24, wd_out)
    _fill(im, 4, 22, 12, 23, br_hi)
    # Rounded ochre-terracotta urn body with painted tribal stripe (y=24..30)
    _fill(im, 4, 24, 12, 30, wd_out)
    _fill(im, 5, 24, 11, 29, br_mid)
    _fill(im, 5, 24, 8, 29, br_hi)
    for rx in (5, 7, 9):
        _set(im, rx, 26, og_hi)
        _set(im, rx + 1, 26, br_dk)

    # Wide grounded river-stone base plinth flush at y=29..32
    _fill(im, 2, 29, 14, 31, sn_mid)
    _fill(im, 2, 29, 8, 30, sn_hi)
    _fill(im, 2, 31, 14, 32, sn_dk)
    return im


def _make_m078_prop_canvas_tent_2x1() -> Image.Image:
    """32x16 Rooftop khaki safari canvas shade-pavilion / stargazing pergola grounded on timber sill."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    wd_out, wd_dk, wd_mid, wd_hi = rc("wood", 0), rc("wood", 2), rc("wood", 4), rc("wood", 6)
    cd_mid, cd_hi = rc("cedar", 4), rc("cedar", 6)
    cr_dk, cr_mid, cr_hi, cr_top = rc("cream", 1), rc("cream", 3), rc("cream", 5), rc("cream", 6)
    so_mid = rc("soil", 4)
    yl_mid, yl_hi = rc("yellow", 3), rc("yellow", 5)
    og_mid = rc("orange", 3)

    # Ridge finial poles & pitched khaki safari canvas canopy (y=0..8)
    _fill(im, 8, 0, 24, 2, cd_hi)
    _fill(im, 7, 1, 25, 2, wd_out)
    canopy_rows = [
        (2, 6, 26),
        (3, 5, 27),
        (4, 4, 28),
        (5, 3, 29),
        (6, 2, 30),
        (7, 2, 30),
    ]
    for y, x0, x1 in canopy_rows:
        _fill(im, x0, y, x1, y + 1, wd_out)
        mid = (x0 + x1) // 2
        for x in range(x0 + 1, x1 - 1):
            seam = (x in (9, 16, 22))
            if seam:
                col = cr_dk
            elif x < mid:
                col = cr_top if y < 5 else cr_hi
            else:
                col = cr_hi if y < 5 else cr_mid
            _set(im, x, y, col)
    # Under-eave shadow band (y=8)
    _fill(im, 2, 8, 30, 9, wd_dk)

    # Open side poles, warm hanging camp lantern & cushioned daybed silhouettes (y=9..14)
    _fill(im, 4, 9, 28, 14, wd_out)
    _fill(im, 5, 9, 27, 13, wd_dk)
    # Warm glow under tent canopy + brass lantern
    _fill(im, 9, 9, 23, 13, so_mid)
    _fill(im, 14, 9, 18, 12, og_mid)
    _fill(im, 15, 9, 17, 11, yl_hi)
    # Twin side safari cushions / star-bed bolsters
    _fill(im, 7, 11, 13, 13, cr_mid)
    _fill(im, 19, 11, 25, 13, cr_mid)
    _set(im, 8, 11, yl_mid)
    _set(im, 20, 11, yl_mid)
    # Corner acacia timber posts
    for px in (4, 26):
        _fill(im, px, 9, px + 2, 14, wd_mid)
        _set(im, px, 9, wd_hi)

    # Solid timber deck base sill flush at y=13..16 for clean rooftop grounding
    _fill(im, 2, 13, 30, 15, cd_mid)
    _fill(im, 2, 13, 16, 14, cd_hi)
    _fill(im, 2, 15, 30, 16, wd_out)
    return im


def build_bespoke_parts() -> list[str]:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    parts: dict[str, Image.Image] = {
        "m078_crown_makuti_cupola_2x2": _make_m078_crown_makuti_cupola_2x2(),
        "m078_balc_safari_deck_2x1": _make_m078_balc_safari_deck_2x1(),
        "m078_awning_canvas_shade_2x1": _make_m078_awning_canvas_shade_2x1(),
        "m078_sign_safari_lodge_2x1": _make_m078_sign_safari_lodge_2x1(),
        "m078_prop_acacia_planter_1x2": _make_m078_prop_acacia_planter_1x2(),
        "m078_prop_canvas_tent_2x1": _make_m078_prop_canvas_tent_2x1(),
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
# 20 Distinct Kenya / Tanzania / Botswana Safari Lodges & Park Stations
# ---------------------------------------------------------------------------

def build_20_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = [
        # 1. Serengeti Thatched-Roof Main Safari Lodge (10x7)
        {
            "id": "m078_serengeti_main_lodge",
            "nameKo": "세렝게티 초가지붕 메인 사파리 로지",
            "nameEn": "Serengeti Thatched-Roof Main Safari Lodge",
            "category": "commercial",
            "style": "af-safari-lodge",
            "interior": "hotel",
            "width": 10,
            "height": 7,
            "tags": ["safari", "lodge", "serengeti", "tanzania", "thatch", "makuti", "세렝게티", "사파리로지", "초가지붕"],
            "doorEvents": [{"x": 4, "y": 6, "w": 2, "h": 1}],
            "stamps": [
                *sloped_roof("af_roof_thatch", 0, 0, 10, rows=3),
                st("m078_crown_makuti_cupola_2x2", 4, 0),
                *wall_block("af_wall_adobe", 0, 3, 5, 10, bottom_gf=False),
                *wall_block("gl_wall_sandstone", 0, 5, 7, 10),
                st("m078_balc_safari_deck_2x1", 1, 3),
                st("m078_sign_safari_lodge_2x1", 4, 3),
                st("m078_balc_safari_deck_2x1", 7, 3),
                st("af_win_louver", 1, 5),
                st("af_win_louver", 2, 5),
                st("m078_awning_canvas_shade_2x1", 4, 5),
                st("af_win_louver", 7, 5),
                st("af_win_louver", 8, 5),
                st("m078_prop_acacia_planter_1x2", 0, 5),
                st("af_win_shop_2x1", 1, 6),
                st("af_door_carved_2x1", 4, 6),
                st("af_win_shop_2x1", 7, 6),
                st("m078_prop_acacia_planter_1x2", 9, 5),
            ],
        },

        # 2. Adobe-and-Thatch Eco-Bungalow (5x5)
        {
            "id": "m078_adobe_thatch_bungalow",
            "nameKo": "어도비 초가 생태 방갈로",
            "nameEn": "Adobe-and-Thatch Eco-Bungalow",
            "category": "residential",
            "style": "af-safari-banda",
            "interior": "house",
            "width": 5,
            "height": 5,
            "tags": ["safari", "bungalow", "banda", "adobe", "thatch", "eco", "방갈로", "초가", "어도비"],
            "doorEvents": [{"x": 1, "y": 4, "w": 2, "h": 1}],
            "stamps": [
                *sloped_roof("af_roof_thatch", 0, 0, 5, rows=2),
                *wall_block("af_wall_adobe", 0, 2, 5, 5),
                st("af_win_breeze", 1, 2),
                st("af_win_casement_lit", 3, 2),
                st("m078_awning_canvas_shade_2x1", 1, 3),
                st("af_door_carved_2x1", 1, 4),
                st("m078_prop_acacia_planter_1x2", 4, 3),
            ],
        },

        # 3. 2F Savanna Observation Deck Lodge (10x8)
        {
            "id": "m078_savanna_obs_lodge_2f",
            "nameKo": "2층 사바나 전망 데크 로지",
            "nameEn": "2F Savanna Observation Deck Lodge",
            "category": "commercial",
            "style": "af-safari-lookout",
            "interior": "hotel",
            "width": 10,
            "height": 8,
            "tags": ["safari", "observation", "deck", "savanna", "lookout", "kenya", "전망로지", "사바나", "데크"],
            "doorEvents": [{"x": 4, "y": 7, "w": 2, "h": 1}],
            "stamps": [
                # Central 2F ochre rooftop observation deck (x=2..7, y=0..2)
                flat_deck("af_deck_ochre", 2, 0, 6, 3),
                st("m078_prop_canvas_tent_2x1", 3, 1),
                st("af_prop_solar_2x1", 5, 1),
                *wall_block("af_wall_adobe", 2, 3, 6, 6, bottom_gf=False),
                # Flanking thatched ground wings (x=0..1 and x=8..9, y=4..7)
                *sloped_roof("af_roof_thatch", 0, 4, 2, rows=2),
                *sloped_roof("af_roof_thatch", 8, 4, 2, rows=2),
                *wall_block("gl_wall_sandstone", 0, 6, 8, 10),
                # 2F panoramic verandas & windows
                st("m078_balc_safari_deck_2x1", 3, 3),
                st("m078_balc_safari_deck_2x1", 5, 3),
                st("af_win_casement_lit", 3, 5),
                st("m078_sign_safari_lodge_2x1", 4, 5),
                st("af_win_casement_lit", 6, 5),
                # Ground arrival shaded porch
                st("m078_awning_canvas_shade_2x1", 1, 6),
                st("m078_awning_canvas_shade_2x1", 4, 6),
                st("m078_awning_canvas_shade_2x1", 7, 6),
                st("m078_prop_acacia_planter_1x2", 0, 6),
                st("af_win_shop_2x1", 1, 7),
                st("af_door_carved_2x1", 4, 7),
                st("af_win_shop_2x1", 7, 7),
                st("m078_prop_acacia_planter_1x2", 9, 6),
            ],
        },

        # 4. National Park Ranger Headquarters (9x7)
        {
            "id": "m078_park_ranger_hq",
            "nameKo": "국립공원 레인저 본부",
            "nameEn": "National Park Ranger Headquarters",
            "category": "civic",
            "style": "af-park-ranger",
            "interior": "office",
            "width": 9,
            "height": 7,
            "tags": ["ranger", "park", "hq", "kenya", "tanzania", "wildlife", "국립공원", "레인저", "본부"],
            "doorEvents": [
                {"x": 2, "y": 6, "w": 2, "h": 1},
                {"x": 6, "y": 6, "w": 2, "h": 1},
            ],
            "stamps": [
                # Left main ranger office hall (x=0..5, y=0..6)
                *sloped_roof("af_roof_tin_blue", 0, 0, 6, rows=2),
                st("af_prop_solar_2x1", 1, 0),
                *wall_block("gl_wall_civic_white", 0, 2, 7, 6),
                # Right radio-comms & patrol garage wing (x=6..8, y=0..6)
                flat_deck("af_deck_conc", 6, 0, 3, 2),
                st("af_prop_antenna", 6, 0),
                st("af_prop_sat_dish", 8, 0),
                *wall_block("af_wall_conc", 6, 2, 7, 3),
                # Office facade & signage
                st("af_win_casement", 1, 2),
                st("gl_sign_civic_2x1", 2, 2),
                st("af_win_casement", 4, 2),
                st("af_win_louver", 7, 2),
                st("af_win_casement_lit", 1, 4),
                st("af_win_casement_lit", 4, 4),
                st("af_win_breeze", 7, 4),
                st("af_awning_teal_2x1", 2, 5),
                st("af_door_glass_2x1", 2, 6),
                st("af_door_shutter_2x1", 6, 6),
                st("m078_prop_acacia_planter_1x2", 0, 5),
            ],
        },

        # 5. Wildlife Conservation Research Station (10x7)
        {
            "id": "m078_wildlife_research_station",
            "nameKo": "야생동물 보전 연구소",
            "nameEn": "Wildlife Conservation Research Station",
            "category": "civic",
            "style": "af-eco-research",
            "interior": "lab",
            "width": 10,
            "height": 7,
            "tags": ["wildlife", "conservation", "research", "science", "solar", "야생동물", "보전", "연구소"],
            "doorEvents": [{"x": 4, "y": 6, "w": 2, "h": 1}],
            "stamps": [
                flat_deck("gl_deck_conc", 0, 0, 10, 3),
                st("af_prop_solar_2x1", 1, 0),
                st("gl_prop_skylight_2x1", 4, 0),
                st("af_prop_solar_2x1", 7, 0),
                st("af_prop_water_tank", 1, 2),
                st("af_prop_sat_dish", 8, 2),
                *wall_block("gl_wall_civic_white", 0, 3, 5, 10, bottom_gf=False),
                *wall_block("af_wall_adobe", 0, 5, 7, 10),
                st("gl_win_ribbon", 1, 3),
                st("gl_win_ribbon", 2, 3),
                st("gl_sign_civic_2x1", 4, 3),
                st("gl_win_ribbon", 7, 3),
                st("gl_win_ribbon", 8, 3),
                st("af_win_louver", 1, 4),
                st("af_win_louver", 8, 4),
                st("af_awning_teal_2x1", 4, 5),
                st("af_win_shop_2x1", 1, 6),
                st("af_door_glass_2x1", 4, 6),
                st("af_win_shop_2x1", 7, 6),
                st("m078_prop_acacia_planter_1x2", 0, 5),
                st("m078_prop_acacia_planter_1x2", 9, 5),
            ],
        },

        # 6. Bush-Camp Timber Dining Pavilion (8x6)
        {
            "id": "m078_bush_dining_pavilion",
            "nameKo": "부시캠프 목조 다이닝 파빌리온",
            "nameEn": "Bush-Camp Timber Dining Pavilion",
            "category": "commercial",
            "style": "af-bush-boma",
            "interior": "restaurant",
            "width": 8,
            "height": 6,
            "tags": ["bush", "dining", "pavilion", "boma", "safari", "restaurant", "부시캠프", "다이닝", "파빌리온"],
            "doorEvents": [{"x": 3, "y": 5, "w": 2, "h": 1}],
            "stamps": [
                *sloped_roof("af_roof_thatch", 0, 0, 8, rows=3),
                st("m078_crown_makuti_cupola_2x2", 3, 0),
                *wall_block("af_wall_adobe", 0, 3, 6, 8),
                st("af_win_casement_lit", 1, 3),
                st("m078_sign_safari_lodge_2x1", 3, 3),
                st("af_win_casement_lit", 6, 3),
                st("m078_awning_canvas_shade_2x1", 1, 4),
                st("m078_awning_canvas_shade_2x1", 3, 4),
                st("m078_awning_canvas_shade_2x1", 5, 4),
                st("m078_prop_acacia_planter_1x2", 0, 4),
                st("af_win_shop_2x1", 1, 5),
                st("af_door_carved_2x1", 3, 5),
                st("af_win_shop_2x1", 5, 5),
                st("m078_prop_acacia_planter_1x2", 7, 4),
            ],
        },

        # 7. Luxury Tented-Stone Eco-Villa (7x6)
        {
            "id": "m078_luxury_tented_villa",
            "nameKo": "럭셔리 텐트·석조 에코 빌라",
            "nameEn": "Luxury Tented-Stone Eco-Villa",
            "category": "residential",
            "style": "af-glamping-villa",
            "interior": "hotel",
            "width": 7,
            "height": 6,
            "tags": ["glamping", "tented", "villa", "luxury", "botswana", "eco", "럭셔리텐트", "에코빌라", "글램핑"],
            "doorEvents": [{"x": 2, "y": 5, "w": 2, "h": 1}],
            "stamps": [
                flat_deck("af_deck_ochre", 0, 0, 7, 3),
                st("m078_prop_canvas_tent_2x1", 1, 1),
                st("m078_prop_canvas_tent_2x1", 4, 1),
                *wall_block("gl_wall_sandstone", 0, 3, 6, 7),
                st("m078_balc_safari_deck_2x1", 1, 3),
                st("m078_balc_safari_deck_2x1", 4, 3),
                st("m078_awning_canvas_shade_2x1", 2, 4),
                st("af_win_casement_lit", 5, 4),
                st("m078_prop_acacia_planter_1x2", 0, 4),
                st("af_door_carved_2x1", 2, 5),
                st("af_win_breeze", 4, 5),
                st("m078_prop_acacia_planter_1x2", 6, 4),
            ],
        },

        # 8. Solar-Powered Off-Grid Safari Cabin (6x5)
        {
            "id": "m078_solar_safari_cabin",
            "nameKo": "태양광 오프그리드 사파리 캐빈",
            "nameEn": "Solar-Powered Off-Grid Safari Cabin",
            "category": "residential",
            "style": "af-offgrid-cabin",
            "interior": "house",
            "width": 6,
            "height": 5,
            "tags": ["solar", "offgrid", "cabin", "eco", "safari", "태양광", "오프그리드", "사파리캐빈"],
            "doorEvents": [{"x": 2, "y": 4, "w": 1, "h": 1}],
            "stamps": [
                *sloped_roof("af_roof_tin_rust", 0, 0, 6, rows=2),
                st("af_prop_solar_2x1", 1, 0),
                st("af_prop_water_tank", 4, 0),
                *wall_block("af_wall_adobe", 0, 2, 5, 6),
                st("af_win_breeze", 1, 2),
                st("af_win_casement_lit", 4, 2),
                st("m078_awning_canvas_shade_2x1", 2, 3),
                st("af_win_louver", 1, 4),
                st("af_door_arch_1x1", 2, 4),
                st("af_win_casement_lit", 4, 4),
                st("m078_prop_acacia_planter_1x2", 5, 3),
            ],
        },

        # 9. Crater-Rim Stone-and-Thatch Lodge (12x8)
        {
            "id": "m078_crater_rim_lodge",
            "nameKo": "분화구 능선 석조·초가 로지",
            "nameEn": "Crater-Rim Stone-and-Thatch Lodge",
            "category": "commercial",
            "style": "af-ngorongoro-lodge",
            "interior": "hotel",
            "width": 12,
            "height": 8,
            "tags": ["crater", "ngorongoro", "tanzania", "stone", "thatch", "lodge", "분화구", "응고롱고로", "석조로지"],
            "doorEvents": [{"x": 5, "y": 7, "w": 2, "h": 1}],
            "stamps": [
                # Central elevated stone & makuti hall (x=3..8, y=0..7)
                *sloped_roof("af_roof_thatch", 3, 0, 6, rows=3),
                st("m078_crown_makuti_cupola_2x2", 5, 0),
                *wall_block("gl_wall_sandstone", 3, 3, 6, 6, bottom_gf=False),
                # Left & right crater-overlook sunset terrace wings (x=0..2 and x=9..11, y=2..7)
                flat_deck("af_deck_ochre", 0, 2, 3, 2),
                st("m078_prop_canvas_tent_2x1", 1, 2),
                *wall_block("af_wall_adobe", 0, 4, 6, 3, bottom_gf=False),
                flat_deck("af_deck_ochre", 9, 2, 3, 2),
                st("m078_prop_canvas_tent_2x1", 9, 2),
                *wall_block("af_wall_adobe", 9, 4, 6, 3, bottom_gf=False),
                # Unified volcanic-stone lower lodge podium (x=0..11, y=6..7)
                *wall_block("gl_wall_sandstone", 0, 6, 8, 12),
                # Upper balcony verandas & arched mountain windows
                st("m078_balc_safari_deck_2x1", 4, 3),
                st("m078_balc_safari_deck_2x1", 6, 3),
                st("af_win_arch_maghreb", 1, 4),
                st("af_win_arch_maghreb", 10, 4),
                st("m078_sign_safari_lodge_2x1", 5, 5),
                st("af_win_casement_lit", 3, 5),
                st("af_win_casement_lit", 8, 5),
                # Ground arrival promenade
                st("m078_awning_canvas_shade_2x1", 1, 6),
                st("m078_awning_canvas_shade_2x1", 5, 6),
                st("m078_awning_canvas_shade_2x1", 9, 6),
                st("m078_prop_acacia_planter_1x2", 0, 6),
                st("af_win_shop_2x1", 1, 7),
                st("af_door_carved_2x1", 5, 7),
                st("af_win_shop_2x1", 9, 7),
                st("m078_prop_acacia_planter_1x2", 11, 6),
            ],
        },

        # 10. River-Camp Boat & Kayak House (8x6)
        {
            "id": "m078_river_camp_boathouse",
            "nameKo": "리버캠프 보트·카약 하우스",
            "nameEn": "River-Camp Boat & Kayak House",
            "category": "commercial",
            "style": "af-delta-boathouse",
            "interior": "shop",
            "width": 8,
            "height": 6,
            "tags": ["river", "okavango", "botswana", "boathouse", "kayak", "mokoro", "리버캠프", "보트하우스", "카약"],
            "doorEvents": [
                {"x": 1, "y": 5, "w": 2, "h": 1},
                {"x": 5, "y": 5, "w": 2, "h": 1},
            ],
            "stamps": [
                *sloped_roof("af_roof_tin_blue", 0, 0, 8, rows=2),
                st("af_prop_solar_2x1", 3, 0),
                *wall_block("af_wall_bokaap_teal", 0, 2, 4, 8, bottom_gf=False),
                *wall_block("gl_wall_sandstone", 0, 4, 6, 8),
                st("af_win_breeze", 1, 2),
                st("m078_sign_safari_lodge_2x1", 3, 2),
                st("af_win_breeze", 6, 2),
                st("af_awning_yellow_2x1", 1, 4),
                st("m078_awning_canvas_shade_2x1", 5, 4),
                st("m078_prop_acacia_planter_1x2", 0, 4),
                st("af_door_shutter_2x1", 1, 5),
                st("af_win_casement_lit", 3, 5),
                st("af_win_casement_lit", 4, 5),
                st("af_door_glass_2x1", 5, 5),
                st("m078_prop_acacia_planter_1x2", 7, 4),
            ],
        },

        # 11. Artisan Beadwork & Craft Gallery Lodge (7x6)
        {
            "id": "m078_artisan_craft_gallery",
            "nameKo": "원주민 비즈·공예 갤러리 로지",
            "nameEn": "Artisan Beadwork & Craft Gallery Lodge",
            "category": "commercial",
            "style": "af-artisan-gallery",
            "interior": "shop",
            "width": 7,
            "height": 6,
            "tags": ["artisan", "beadwork", "maasai", "craft", "gallery", "shop", "공예", "비즈", "갤러리"],
            "doorEvents": [{"x": 2, "y": 5, "w": 2, "h": 1}],
            "stamps": [
                *sloped_roof("af_roof_terra", 0, 0, 7, rows=2),
                *wall_block("af_wall_bokaap_orange", 0, 2, 4, 7, bottom_gf=False),
                *wall_block("af_wall_adobe", 0, 4, 6, 7),
                st("af_win_arch_maghreb", 1, 2),
                st("af_sign_market_2x1", 2, 2),
                st("af_win_arch_maghreb", 5, 2),
                st("af_awning_red_2x1", 2, 4),
                st("af_awning_teal_2x1", 4, 4),
                st("m078_prop_acacia_planter_1x2", 0, 4),
                st("af_win_breeze", 1, 5),
                st("af_door_carved_2x1", 2, 5),
                st("af_win_shop_2x1", 4, 5),
                st("m078_prop_acacia_planter_1x2", 6, 4),
            ],
        },

        # 12. Bush Airstrip Terminal Pavilion (11x7)
        {
            "id": "m078_bush_airstrip_terminal",
            "nameKo": "부시 에어스트립 경비행장 터미널",
            "nameEn": "Bush Airstrip Terminal Pavilion",
            "category": "civic",
            "style": "af-bush-airstrip",
            "interior": "station",
            "width": 11,
            "height": 7,
            "tags": ["airstrip", "airport", "terminal", "bush", "safari", "flight", "에어스트립", "경비행장", "터미널"],
            "doorEvents": [
                {"x": 3, "y": 6, "w": 2, "h": 1},
                {"x": 9, "y": 6, "w": 1, "h": 1},
            ],
            "stamps": [
                # Left thatched safari passenger lounge (x=0..7, y=2..6)
                *sloped_roof("af_roof_thatch", 0, 2, 8, rows=2),
                st("af_prop_solar_2x1", 1, 2),
                *wall_block("gl_wall_sandstone", 0, 4, 7, 8),
                # Right ATC flight control tower (x=8..10, y=0..6)
                flat_deck("gl_deck_steel", 8, 0, 3, 2),
                st("af_prop_antenna", 8, 0),
                st("af_prop_sat_dish", 10, 0),
                *wall_block("af_wall_glass", 8, 2, 4, 3, bottom_gf=False),
                *wall_block("af_wall_conc", 8, 4, 7, 3),
                # Terminal signage, awnings & arrival doors
                st("m078_sign_safari_lodge_2x1", 3, 4),
                st("af_win_louver", 1, 4),
                st("af_win_louver", 6, 4),
                st("m078_awning_canvas_shade_2x1", 3, 5),
                st("af_win_casement", 9, 4),
                st("m078_prop_acacia_planter_1x2", 0, 5),
                st("af_win_shop_2x1", 1, 6),
                st("gl_door_terminal_2x1", 3, 6),
                st("af_win_shop_2x1", 5, 6),
                st("gl_door_apt_1x1", 9, 6),
            ],
        },

        # 13. Spa & Sunset Terrace Eco-Resort (10x7)
        {
            "id": "m078_spa_sunset_resort",
            "nameKo": "스파·선셋 테라스 에코 리조트",
            "nameEn": "Spa & Sunset Terrace Eco-Resort",
            "category": "commercial",
            "style": "af-spa-resort",
            "interior": "hotel",
            "width": 10,
            "height": 7,
            "tags": ["spa", "wellness", "sunset", "terrace", "eco", "resort", "스파", "선셋테라스", "에코리조트"],
            "doorEvents": [{"x": 4, "y": 6, "w": 2, "h": 1}],
            "stamps": [
                flat_deck("af_deck_white", 0, 0, 10, 3),
                st("m078_prop_canvas_tent_2x1", 1, 1),
                st("af_prop_dome_2x2", 4, 0),
                st("m078_prop_canvas_tent_2x1", 7, 1),
                *wall_block("af_wall_white", 0, 3, 7, 10),
                st("m078_balc_safari_deck_2x1", 1, 3),
                st("af_win_arch_maghreb", 4, 3),
                st("af_win_arch_maghreb", 5, 3),
                st("m078_balc_safari_deck_2x1", 7, 3),
                st("af_win_casement_lit", 2, 5),
                st("m078_awning_canvas_shade_2x1", 4, 5),
                st("af_win_casement_lit", 7, 5),
                st("m078_prop_acacia_planter_1x2", 0, 5),
                st("af_win_shop_2x1", 1, 6),
                st("af_door_glass_2x1", 4, 6),
                st("af_win_shop_2x1", 7, 6),
                st("m078_prop_acacia_planter_1x2", 9, 5),
            ],
        },

        # 14. Botanical Acacia Greenhouse Lodge (9x6)
        {
            "id": "m078_botanical_acacia_greenhouse",
            "nameKo": "아카시아 식물 온실 로지",
            "nameEn": "Botanical Acacia Greenhouse Lodge",
            "category": "civic",
            "style": "af-botanical-glass",
            "interior": "shop",
            "width": 9,
            "height": 6,
            "tags": ["botanical", "greenhouse", "acacia", "garden", "conservatory", "식물원", "온실", "아카시아"],
            "doorEvents": [{"x": 2, "y": 5, "w": 2, "h": 1}],
            "stamps": [
                # Left glass conservatory wing (x=0..5, y=0..5)
                *sloped_roof("gl_roof_teal", 0, 0, 6, rows=2),
                st("gl_prop_skylight_2x1", 2, 0),
                *wall_block("af_wall_glass", 0, 2, 5, 6, bottom_gf=False),
                *wall_block("gl_wall_sandstone", 0, 5, 6, 6),
                # Right thatched seed-bank & potting lodge (x=6..8, y=1..5)
                *sloped_roof("af_roof_thatch", 6, 1, 3, rows=2),
                *wall_block("af_wall_adobe", 6, 3, 6, 3),
                # Botanical glass details & lush acacia urns
                st("gl_win_arched", 1, 2),
                st("gl_win_arched", 4, 2),
                st("af_win_louver", 7, 3),
                st("m078_awning_canvas_shade_2x1", 2, 4),
                st("af_win_breeze", 7, 5),
                st("m078_prop_acacia_planter_1x2", 0, 4),
                st("af_door_glass_2x1", 2, 5),
                st("m078_prop_acacia_planter_1x2", 5, 4),
                st("m078_prop_acacia_planter_1x2", 8, 4),
            ],
        },

        # 15. Family Twin-Thatch Safari Suite (10x6)
        {
            "id": "m078_twin_thatch_family_suite",
            "nameKo": "패밀리 쌍둥이 초가 사파리 스위트",
            "nameEn": "Family Twin-Thatch Safari Suite",
            "category": "residential",
            "style": "af-twin-banda",
            "interior": "hotel",
            "width": 10,
            "height": 6,
            "tags": ["family", "suite", "twin", "thatch", "safari", "resort", "패밀리스위트", "쌍둥이초가", "사파리"],
            "doorEvents": [
                {"x": 1, "y": 5, "w": 2, "h": 1},
                {"x": 7, "y": 5, "w": 2, "h": 1},
            ],
            "stamps": [
                # Left thatched rondavel suite (x=0..3, y=0..5)
                *sloped_roof("af_roof_thatch", 0, 0, 4, rows=3),
                st("m078_crown_makuti_cupola_2x2", 1, 0),
                *wall_block("af_wall_adobe", 0, 3, 6, 4),
                # Right thatched rondavel suite (x=6..9, y=0..5)
                *sloped_roof("af_roof_thatch", 6, 0, 4, rows=3),
                st("m078_crown_makuti_cupola_2x2", 7, 0),
                *wall_block("af_wall_adobe", 6, 3, 6, 4),
                # Central shaded veranda breezeway connector (x=4..5, y=2..5)
                flat_deck("af_deck_ochre", 4, 2, 2, 2),
                *wall_block("gl_wall_sandstone", 4, 4, 6, 2),
                # Openings & family veranda shade
                st("af_win_casement_lit", 1, 3),
                st("af_win_casement_lit", 2, 3),
                st("af_win_casement_lit", 7, 3),
                st("af_win_casement_lit", 8, 3),
                st("m078_awning_canvas_shade_2x1", 1, 4),
                st("m078_awning_canvas_shade_2x1", 4, 4),
                st("m078_awning_canvas_shade_2x1", 7, 4),
                st("m078_prop_acacia_planter_1x2", 0, 4),
                st("af_door_carved_2x1", 1, 5),
                st("af_win_shop_2x1", 4, 5),
                st("af_door_carved_2x1", 7, 5),
                st("m078_prop_acacia_planter_1x2", 9, 4),
            ],
        },

        # 16. Eco-Village Cooperative Clinic (8x6)
        {
            "id": "m078_ecovillage_coop_clinic",
            "nameKo": "에코빌리지 협동조합 클리닉",
            "nameEn": "Eco-Village Cooperative Clinic",
            "category": "civic",
            "style": "af-rural-clinic",
            "interior": "hospital",
            "width": 8,
            "height": 6,
            "tags": ["clinic", "medical", "ecovillage", "cooperative", "solar", "클리닉", "보건소", "협동조합"],
            "doorEvents": [{"x": 3, "y": 5, "w": 2, "h": 1}],
            "stamps": [
                *sloped_roof("af_roof_terra", 0, 0, 8, rows=2),
                st("af_prop_solar_2x1", 1, 0),
                st("af_prop_water_tank", 6, 0),
                *wall_block("af_wall_white", 0, 2, 6, 8),
                st("gl_sign_hospital_1x1", 1, 2),
                st("gl_sign_civic_2x1", 3, 2),
                st("af_win_casement", 6, 2),
                st("af_win_casement_lit", 1, 4),
                st("af_awning_red_2x1", 3, 4),
                st("af_win_casement_lit", 6, 4),
                st("m078_prop_acacia_planter_1x2", 0, 4),
                st("af_win_breeze", 1, 5),
                st("af_door_glass_2x1", 3, 5),
                st("af_win_breeze", 6, 5),
                st("m078_prop_acacia_planter_1x2", 7, 4),
            ],
        },

        # 17. Rural Coffee-Estate Guesthouse (8x7)
        {
            "id": "m078_coffee_estate_guesthouse",
            "nameKo": "고원 커피 농장 게스트하우스",
            "nameEn": "Rural Coffee-Estate Guesthouse",
            "category": "residential",
            "style": "af-highland-estate",
            "interior": "hotel",
            "width": 8,
            "height": 7,
            "tags": ["coffee", "estate", "guesthouse", "kilimanjaro", "arusha", "kenya", "커피농장", "게스트하우스", "고원"],
            "doorEvents": [{"x": 3, "y": 6, "w": 2, "h": 1}],
            "stamps": [
                *sloped_roof("af_roof_terra", 0, 0, 8, rows=3),
                *wall_block("af_wall_white", 0, 3, 5, 8, bottom_gf=False),
                *wall_block("gl_wall_sandstone", 0, 5, 7, 8),
                st("m078_balc_safari_deck_2x1", 1, 3),
                st("af_win_arch_maghreb", 3, 3),
                st("af_win_arch_maghreb", 4, 3),
                st("m078_balc_safari_deck_2x1", 5, 3),
                st("m078_awning_canvas_shade_2x1", 1, 5),
                st("af_awning_yellow_2x1", 3, 5),
                st("m078_awning_canvas_shade_2x1", 5, 5),
                st("m078_prop_acacia_planter_1x2", 0, 5),
                st("af_win_shop_2x1", 1, 6),
                st("af_door_carved_2x1", 3, 6),
                st("af_win_shop_2x1", 5, 6),
                st("m078_prop_acacia_planter_1x2", 7, 5),
            ],
        },

        # 18. Mountain Highland Timber Lodge (6x8)
        {
            "id": "m078_highland_timber_lodge",
            "nameKo": "고산 하이랜드 목조 로지",
            "nameEn": "Mountain Highland Timber Lodge",
            "category": "residential",
            "style": "af-mountain-lodge",
            "interior": "hotel",
            "width": 6,
            "height": 8,
            "tags": ["mountain", "highland", "timber", "kilimanjaro", "mtkenya", "lodge", "고산로지", "하이랜드", "목조로지"],
            "doorEvents": [{"x": 2, "y": 7, "w": 2, "h": 1}],
            "stamps": [
                *sloped_roof("af_roof_tin_rust", 0, 0, 6, rows=3),
                st("af_prop_solar_2x1", 2, 0),
                *wall_block("af_wall_adobe", 0, 3, 6, 6, bottom_gf=False),
                *wall_block("gl_wall_sandstone", 0, 6, 8, 6),
                st("af_win_casement_lit", 1, 3),
                st("m078_balc_safari_deck_2x1", 2, 3),
                st("af_win_casement_lit", 4, 3),
                st("af_win_louver", 1, 5),
                st("m078_sign_safari_lodge_2x1", 2, 5),
                st("af_win_louver", 4, 5),
                st("m078_awning_canvas_shade_2x1", 2, 6),
                st("m078_prop_acacia_planter_1x2", 0, 6),
                st("af_win_casement_lit", 1, 7),
                st("af_door_carved_2x1", 2, 7),
                st("af_win_casement_lit", 4, 7),
                st("m078_prop_acacia_planter_1x2", 5, 6),
            ],
        },

        # 19. Star-Gazing Rooftop Adobe Lodge (8x7)
        {
            "id": "m078_stargazing_adobe_lodge",
            "nameKo": "별빛 관측 루프탑 어도비 로지",
            "nameEn": "Star-Gazing Rooftop Adobe Lodge",
            "category": "residential",
            "style": "af-stargazing-adobe",
            "interior": "hotel",
            "width": 8,
            "height": 7,
            "tags": ["stargazing", "observatory", "rooftop", "adobe", "kalahari", "botswana", "별빛관측", "루프탑로지", "천문대"],
            "doorEvents": [{"x": 3, "y": 6, "w": 2, "h": 1}],
            "stamps": [
                flat_deck("af_deck_ochre", 0, 0, 8, 3),
                st("m078_prop_canvas_tent_2x1", 1, 1),
                st("af_prop_dome_2x2", 5, 0),
                st("af_prop_crenel_2x1", 1, 2),
                st("af_prop_crenel_2x1", 3, 2),
                st("af_prop_crenel_2x1", 5, 2),
                *wall_block("af_wall_adobe", 0, 3, 7, 8),
                st("af_win_arch_maghreb", 1, 3),
                st("m078_balc_safari_deck_2x1", 3, 3),
                st("af_win_arch_maghreb", 6, 3),
                st("m078_awning_canvas_shade_2x1", 3, 5),
                st("m078_prop_acacia_planter_1x2", 0, 5),
                st("af_win_casement_lit", 1, 6),
                st("af_door_carved_2x1", 3, 6),
                st("af_win_casement_lit", 6, 6),
                st("m078_prop_acacia_planter_1x2", 7, 5),
            ],
        },

        # 20. Grand Okavango / Serengeti Flagship Safari Lodge (14x10)
        {
            "id": "m078_grand_okavango_flagship_lodge",
            "nameKo": "그랜드 오카방고·세렝게티 플래그십 사파리 로지",
            "nameEn": "Grand Okavango / Serengeti Flagship Safari Lodge",
            "category": "commercial",
            "style": "af-grand-safari-flagship",
            "interior": "hotel",
            "width": 14,
            "height": 10,
            "tags": [
                "grand", "flagship", "okavango", "serengeti", "botswana", "tanzania",
                "safari", "lodge", "resort", "landmark", "오카방고", "세렝게티", "플래그십로지",
            ],
            "doorEvents": [
                {"x": 4, "y": 9, "w": 2, "h": 1},
                {"x": 8, "y": 9, "w": 2, "h": 1},
            ],
            "stamps": [
                # Monumental central makuti-thatch boma hall (x=3..10, y=0..6) with twin cupolas
                *sloped_roof("af_roof_thatch", 3, 0, 8, rows=3),
                st("m078_crown_makuti_cupola_2x2", 4, 0),
                st("m078_crown_makuti_cupola_2x2", 8, 0),
                *wall_block("af_wall_adobe", 3, 3, 7, 8, bottom_gf=False),
                # Symmetrical left & right sunset-terrace observation wings (x=0..2 & x=11..13, y=2..6)
                flat_deck("af_deck_ochre", 0, 2, 3, 2),
                st("m078_prop_canvas_tent_2x1", 1, 2),
                *wall_block("gl_wall_sandstone", 0, 4, 7, 3, bottom_gf=False),
                flat_deck("af_deck_ochre", 11, 2, 3, 2),
                st("m078_prop_canvas_tent_2x1", 11, 2),
                *wall_block("gl_wall_sandstone", 11, 4, 7, 3, bottom_gf=False),
                # Sweeping 14-tile sandstone flagship arrival colonnade (x=0..13, y=7..9)
                *wall_block("gl_wall_sandstone", 0, 7, 10, 14),
                # Upper grand verandas & savanna gallery bays
                st("m078_balc_safari_deck_2x1", 4, 3),
                st("af_win_arch_maghreb", 6, 3),
                st("af_win_arch_maghreb", 7, 3),
                st("m078_balc_safari_deck_2x1", 8, 3),
                st("af_win_arch_maghreb", 1, 4),
                st("af_win_arch_maghreb", 12, 4),
                st("af_win_casement_lit", 4, 5),
                st("m078_sign_safari_lodge_2x1", 6, 5),
                st("af_win_casement_lit", 9, 5),
                st("af_win_louver", 1, 6),
                st("af_win_louver", 12, 6),
                # Mezzanine arrival signage & canvas veranda canopies
                st("af_win_casement_lit", 1, 7),
                st("m078_sign_safari_lodge_2x1", 4, 7),
                st("m078_sign_safari_lodge_2x1", 8, 7),
                st("af_win_casement_lit", 12, 7),
                st("m078_awning_canvas_shade_2x1", 1, 8),
                st("m078_awning_canvas_shade_2x1", 4, 8),
                st("m078_awning_canvas_shade_2x1", 8, 8),
                st("m078_awning_canvas_shade_2x1", 11, 8),
                # Acacia-lined grand arrival promenade & twin carved double portals
                st("m078_prop_acacia_planter_1x2", 0, 8),
                st("af_win_shop_2x1", 1, 9),
                st("af_door_carved_2x1", 4, 9),
                st("af_win_arch_maghreb", 6, 9),
                st("af_win_arch_maghreb", 7, 9),
                st("af_door_carved_2x1", 8, 9),
                st("af_win_shop_2x1", 11, 9),
                st("m078_prop_acacia_planter_1x2", 13, 8),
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
