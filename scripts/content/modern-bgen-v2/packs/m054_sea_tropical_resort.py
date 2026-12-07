"""Pack `m054_sea_tropical_resort` — Southeast Asia Bali / Phuket / Da Nang Tropical Resorts & Villas (20 Buildings).

Authors 6 bespoke signature hero parts (`m054_*`) into
`tiledata/modern-city/global2000/packs/m054_sea_tropical_resort/parts/` and compiles
20 distinct 3/4 top-down tropical teak resorts, thatched pavilions & beach villas
(widths 5..13, heights 5..10) into
`tiledata/modern-city/global2000/packs/m054_sea_tropical_resort/`.

Strict guarantees:
- Locked `fable-city.json` palette (pv=0, av=0, #000000=0px, single 8-connected bespoke parts).
- Genuine 3/4 top-down roof depth (>= 2 roof rows on every building and wing).
- Grounded rooftop props strictly placed on solid roof cells (8-connected gate).
- Zero overlapping windows/doors and flush bottom-row `doorEvents`.

Run:
    PYTHONPATH=harness/building-gen python3 scripts/content/modern-bgen-v2/packs/m054_sea_tropical_resort.py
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

PACK_ID = "m054_sea_tropical_resort"
PACK_CODE = "m054"
REGION = "sea"
PACK_TITLE = "동남아 발리·열대 리조트·빌라 20종"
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
# 6 Bespoke Signature Tropical Resort Hero Parts (`m054_*`)
# ---------------------------------------------------------------------------

def _make_m054_crown_bali_finial_2x2() -> Image.Image:
    """32x32 Balinese tiered thatched wantilan cupola with golden memolo lotus finial."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    wd_out, wd_dk, wd_mid, wd_hi = rc("wood", 0), rc("wood", 2), rc("wood", 4), rc("wood", 6)
    st_out, st_dk, st_mid, st_hi, st_top = (
        rc("straw", 0),
        rc("straw", 1),
        rc("straw", 3),
        rc("straw", 4),
        rc("straw", 5),
    )
    yl_dk, yl_mid, yl_hi = rc("yellow", 2), rc("yellow", 4), rc("yellow", 5)
    cd_mid, cd_hi = rc("cedar", 4), rc("cedar", 6)
    sn_dk, sn_mid, sn_hi = rc("stone", 1), rc("stone", 4), rc("stone", 5)

    # Golden Balinese memolo lotus crown finial (x=14..18, y=0..6)
    _set(im, 15, 0, yl_hi)
    _set(im, 16, 0, yl_mid)
    _fill(im, 15, 1, 17, 3, yl_hi)
    _set(im, 14, 2, yl_mid)
    _set(im, 17, 2, yl_dk)
    _fill(im, 13, 3, 19, 5, wd_out)
    _fill(im, 14, 3, 18, 5, yl_mid)
    _fill(im, 14, 3, 16, 4, yl_hi)
    _fill(im, 12, 5, 20, 6, cd_mid)
    _fill(im, 13, 5, 17, 6, cd_hi)

    # Upper pyramidal alang-alang thatch tier (y=6..15)
    upper_rows = [
        (6, 11, 21),
        (7, 10, 22),
        (8, 9, 23),
        (9, 8, 24),
        (10, 7, 25),
        (11, 6, 26),
        (12, 5, 27),
        (13, 4, 28),
        (14, 4, 28),
    ]
    for y, x0, x1 in upper_rows:
        _fill(im, x0, y, x1, y + 1, st_out)
        mid = (x0 + x1) // 2
        for x in range(x0 + 1, x1 - 1):
            stripe = (x + y) % 3 == 0
            if x < mid:
                col = st_top if stripe else st_hi
            else:
                col = st_dk if stripe else st_mid
            _set(im, x, y, col)
    # Tufted bamboo overhang eave at y=14..15
    _fill(im, 3, 14, 29, 15, wd_dk)
    for x in range(4, 28, 2):
        _set(im, x, 14, st_mid if x < 16 else st_dk)
    _fill(im, 4, 15, 28, 16, wd_out)

    # Carved open teak lantern clerestory neck (y=16..22, x=7..25)
    _fill(im, 7, 16, 25, 22, wd_out)
    _fill(im, 8, 16, 24, 22, wd_mid)
    # Glowing amber resort clerestory lattice bays
    for bx0, bx1 in ((9, 13), (14, 18), (19, 23)):
        _fill(im, bx0, 17, bx1, 21, yl_dk)
        _fill(im, bx0, 17, bx1 - 1, 20, yl_mid)
        _set(im, bx0 + 1, 18, yl_hi)
    # Teak vertical corner posts catching top-left light
    for px in (8, 13, 18, 23):
        _fill(im, px, 16, px + 1, 22, wd_hi if px < 16 else wd_dk)

    # Lower sweeping thatch skirt & carved volcanic stone base plinth (y=22..32)
    lower_rows = [
        (22, 5, 27),
        (23, 4, 28),
        (24, 3, 29),
        (25, 2, 30),
        (26, 2, 30),
    ]
    for y, x0, x1 in lower_rows:
        _fill(im, x0, y, x1, y + 1, st_out)
        mid = (x0 + x1) // 2
        for x in range(x0 + 1, x1 - 1):
            tuft = (x + y * 2) % 3 == 0
            if x < mid:
                col = st_top if tuft else st_hi
            else:
                col = st_dk if tuft else st_mid
            _set(im, x, y, col)
    # Dark teak fascia shadow & solid grounded base flush at y=27..32
    _fill(im, 2, 27, 30, 28, wd_out)
    _fill(im, 4, 28, 28, 30, sn_hi)
    _fill(im, 4, 30, 28, 31, sn_mid)
    _fill(im, 4, 31, 28, 32, sn_dk)
    return im


def _make_m054_balc_teak_veranda_2x1() -> Image.Image:
    """32x16 Tropical teakwood resort veranda balcony with linen drapes and hibiscus boxes."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    wd_out, wd_dk, wd_mid, wd_hi = rc("wood", 0), rc("wood", 2), rc("wood", 4), rc("wood", 6)
    cd_mid, cd_hi = rc("cedar", 4), rc("cedar", 6)
    wh_lo, wh_mid, wh_hi = rc("white", 3), rc("white", 5), rc("white", 6)
    yl_mid, yl_hi = rc("yellow", 3), rc("yellow", 5)
    fl_dk, fl_mid, fl_hi = rc("foliage", 1), rc("foliage", 3), rc("foliage", 5)
    pk_hi = rc("pink", 4)
    og_hi = rc("orange", 4)

    # Top teak veranda beam (y=0..2, x=1..31)
    _fill(im, 1, 0, 31, 1, wd_out)
    _fill(im, 1, 1, 31, 2, cd_hi)
    _fill(im, 2, 2, 30, 12, wd_out)

    # Warm resort interior glow behind veranda opening (x=3..29, y=2..11)
    _fill(im, 3, 2, 29, 11, wd_dk)
    _fill(im, 8, 3, 24, 10, yl_mid)
    _fill(im, 10, 4, 22, 9, yl_hi)
    # Teak French-door center mullion & transom
    _fill(im, 15, 2, 17, 11, wd_mid)
    _fill(im, 8, 5, 24, 6, wd_mid)

    # Billowing white resort linen curtains tied on left (x=3..8) & right (x=24..29)
    _fill(im, 3, 2, 8, 10, wh_mid)
    _fill(im, 3, 2, 6, 9, wh_hi)
    _fill(im, 7, 3, 9, 6, wh_lo)
    _fill(im, 24, 2, 29, 10, wh_mid)
    _fill(im, 26, 2, 29, 9, wh_lo)
    _fill(im, 23, 3, 25, 6, wh_hi)

    # Carved teak top handrail & turned wooden balusters (y=8..13)
    _fill(im, 0, 8, 32, 9, cd_hi)
    _fill(im, 0, 9, 32, 10, wd_out)
    for bx in range(2, 31, 3):
        _fill(im, bx, 10, bx + 2, 13, wd_mid)
        _set(im, bx, 10, wd_hi)
    # Flanking tropical hibiscus & plumeria planter troughs on railing ends
    for px0, bloom in ((1, pk_hi), (25, og_hi)):
        _fill(im, px0, 7, px0 + 6, 10, fl_dk)
        _fill(im, px0 + 1, 7, px0 + 5, 9, fl_mid)
        _set(im, px0 + 1, 7, fl_hi)
        _set(im, px0 + 2, 8, bloom)
        _set(im, px0 + 4, 7, bloom)

    # Projecting teak balcony deck slab & carved brackets (y=12..16)
    _fill(im, 0, 12, 32, 13, cd_mid)
    _fill(im, 0, 13, 32, 15, wd_dk)
    for kx in (2, 10, 20, 28):
        _fill(im, kx, 14, kx + 2, 16, wd_out)
        _set(im, kx, 14, wd_hi)
    return im


def _make_m054_awning_bamboo_pergola_2x1() -> Image.Image:
    """32x16 Natural bamboo & palm-thatch shade pergola overhang with warm resort fairy lights."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    wd_out, wd_dk, wd_mid = rc("wood", 0), rc("wood", 2), rc("wood", 4)
    st_dk, st_mid, st_hi, st_top = rc("straw", 1), rc("straw", 3), rc("straw", 4), rc("straw", 5)
    cd_mid, cd_hi = rc("cedar", 3), rc("cedar", 5)
    fl_dk, fl_mid, fl_hi = rc("foliage", 1), rc("foliage", 3), rc("foliage", 5)
    yl_hi = rc("yellow", 5)
    og_hi = rc("orange", 4)

    # Top bamboo wall ledger pole (y=2..4, x=1..31)
    _fill(im, 1, 2, 31, 3, wd_out)
    _fill(im, 1, 3, 31, 4, cd_hi)

    # Sloped woven bamboo & palm-leaf pergola slats (y=4..10, x=1..31)
    for y in range(4, 10):
        for x in range(1, 31):
            rafter = (x % 4 == 1)
            if y == 4:
                col = st_top if rafter else st_hi
            elif y >= 8:
                col = cd_mid if rafter else st_dk
            else:
                col = st_hi if rafter else st_mid
            _set(im, x, y, col)
    # Lush trailing tropical vine clusters draped over top-left & top-right of pergola
    for vx0 in (2, 23):
        _fill(im, vx0, 2, vx0 + 7, 5, fl_dk)
        _fill(im, vx0 + 1, 2, vx0 + 6, 4, fl_mid)
        _set(im, vx0 + 2, 2, fl_hi)
        _set(im, vx0 + 5, 3, fl_hi)
        _set(im, vx0 + 1, 5, fl_mid)
        _set(im, vx0 + 5, 5, fl_dk)

    # Bamboo front valance beam (y=10..12) + warm glowing string-light bulbs
    _fill(im, 0, 10, 32, 11, cd_hi)
    _fill(im, 0, 11, 32, 12, wd_out)
    for lx in (4, 10, 16, 22, 27):
        _set(im, lx, 12, yl_hi if (lx // 6) % 2 == 0 else og_hi)
        _set(im, lx + 1, 12, wd_dk)

    # Sturdy teak diagonal wall-support brackets on left, center, right (y=12..15)
    for bx in (2, 15, 28):
        _fill(im, bx, 12, bx + 2, 15, wd_out)
        _set(im, bx, 12, wd_mid)
        _set(im, bx, 13, cd_mid)
    return im


def _make_m054_sign_resort_carved_2x1() -> Image.Image:
    """32x16 Hand-carved Balinese teak resort plaque with stone scroll frame & frangipani accents."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    wd_out, wd_dk, wd_mid, wd_hi = rc("wood", 0), rc("wood", 2), rc("wood", 3), rc("wood", 5)
    cd_mid, cd_hi = rc("cedar", 4), rc("cedar", 6)
    sn_dk, sn_mid, sn_hi = rc("stone", 1), rc("stone", 4), rc("stone", 6)
    yl_mid, yl_hi = rc("yellow", 3), rc("yellow", 5)
    cr_hi = rc("cream", 6)
    pk_hi = rc("pink", 4)

    # Ornate carved Balinese crest crown at top center (y=1..3, x=11..21)
    _fill(im, 12, 1, 20, 3, wd_out)
    _fill(im, 13, 1, 19, 2, sn_hi)
    _fill(im, 15, 1, 17, 2, yl_hi)

    # Outer volcanic stone scroll border & dark teak recessed plaque (x=1..31, y=3..14)
    _fill(im, 1, 3, 31, 14, wd_out)
    _fill(im, 2, 3, 30, 13, sn_mid)
    _fill(im, 2, 3, 30, 4, sn_hi)
    _fill(im, 3, 4, 29, 12, wd_dk)
    _fill(im, 4, 5, 28, 11, wd_mid)
    _fill(im, 4, 5, 28, 6, cd_mid)

    # Twin carved golden frangipani / lotus corner medallions
    for fx in (5, 25):
        _fill(im, fx, 6, fx + 2, 10, pk_hi)
        _set(im, fx, 7, cr_hi)
        _set(im, fx + 1, 8, yl_hi)

    # Crisp inlaid warm-gold resort name glyph bars across center (x=9..23, y=6..10)
    for gx0, gx1 in ((9, 13), (14, 18), (19, 23)):
        _fill(im, gx0, 6, gx1, 8, yl_hi)
        _fill(im, gx0, 9, gx1 - 1, 10, cr_hi)
    _set(im, 11, 7, wd_dk)
    _set(im, 16, 7, wd_dk)
    _set(im, 21, 7, wd_dk)

    # Bottom carved teak ledge & drop shadow (y=13..15)
    _fill(im, 2, 13, 30, 14, cd_hi)
    _fill(im, 3, 14, 29, 15, sn_dk)
    return im


def _make_m054_prop_tiki_umbrella_2x1() -> Image.Image:
    """32x16 Tropical thatched beach parasol & twin turquoise-cushioned teak sun loungers."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    wd_out, wd_dk, wd_mid, wd_hi = rc("wood", 0), rc("wood", 2), rc("wood", 4), rc("wood", 6)
    st_out, st_dk, st_mid, st_hi, st_top = (
        rc("straw", 0),
        rc("straw", 1),
        rc("straw", 3),
        rc("straw", 4),
        rc("straw", 5),
    )
    tl_dk, tl_mid, tl_hi, tl_top = rc("teal", 1), rc("teal", 3), rc("teal", 4), rc("teal", 5)
    wh_hi = rc("white", 6)
    yl_hi = rc("yellow", 5)

    # Unified teak terrace sun-deck mat base (y=12..15, x=1..31) — keeps entire 2x1 prop 8-connected!
    _fill(im, 1, 12, 31, 15, wd_out)
    _fill(im, 2, 12, 30, 14, wd_mid)
    _fill(im, 2, 12, 30, 13, wd_hi)
    for sx in range(4, 29, 4):
        _set(im, sx, 13, wd_dk)

    # Left & right teak sun loungers with aqua-teal resort cushions & white pillows
    for lx0 in (2, 22):
        _fill(im, lx0, 9, lx0 + 8, 13, wd_out)
        _fill(im, lx0 + 1, 9, lx0 + 7, 12, tl_mid)
        _fill(im, lx0 + 1, 9, lx0 + 5, 11, tl_hi)
        _fill(im, lx0 + 1, 9, lx0 + 3, 10, wh_hi)  # crisp white headrest pillow
        _fill(im, lx0 + 5, 11, lx0 + 7, 12, tl_dk)
        _set(im, lx0 + 2, 10, tl_top)

    # Center bamboo umbrella pole & small cocktail side table (x=13..19, y=8..13)
    _fill(im, 13, 10, 19, 13, wd_out)
    _fill(im, 14, 10, 18, 12, wd_hi)
    _set(im, 15, 10, yl_hi)  # tropical drink glass accent
    _fill(im, 15, 7, 17, 12, wd_dk)
    _set(im, 15, 8, wd_hi)

    # Wide conical thatched tiki sun-umbrella canopy (y=1..8, x=7..25)
    canopy = [
        (1, 14, 18),
        (2, 12, 20),
        (3, 10, 22),
        (4, 9, 23),
        (5, 8, 24),
        (6, 7, 25),
        (7, 7, 25),
    ]
    for y, x0, x1 in canopy:
        _fill(im, x0, y, x1, y + 1, st_out)
        mid = (x0 + x1) // 2
        for x in range(x0 + 1, x1 - 1):
            tuft = (x + y) % 2 == 0
            if x < mid:
                col = st_top if tuft else st_hi
            else:
                col = st_dk if tuft else st_mid
            _set(im, x, y, col)
    # Umbrella top bamboo finial cap
    _fill(im, 15, 0, 17, 2, wd_dk)
    _set(im, 15, 0, yl_hi)
    return im


def _make_m054_prop_palm_frangipani_1x2() -> Image.Image:
    """16x32 Lush tropical coconut palm & pink frangipani tree in carved Bali stone urn."""
    im = Image.new("RGBA", (16, 32), TRANSPARENT)
    fl_out, fl_dk, fl_mid, fl_hi, fl_top = (
        rc("foliage", 0),
        rc("foliage", 2),
        rc("foliage", 3),
        rc("foliage", 4),
        rc("foliage", 6),
    )
    cd_dk, cd_mid, cd_hi = rc("cedar", 1), rc("cedar", 3), rc("cedar", 5)
    sn_out, sn_dk, sn_mid, sn_hi = rc("stone", 0), rc("stone", 2), rc("stone", 4), rc("stone", 6)
    pk_mid, pk_hi = rc("pink", 3), rc("pink", 5)
    cr_hi = rc("cream", 6)
    yl_hi = rc("yellow", 5)

    # Full radiating tropical palm & frangipani canopy (y=1..14)
    _fill(im, 4, 4, 12, 11, fl_out)
    _fill(im, 5, 5, 11, 10, fl_mid)
    # Arching palm fronds
    fronds = [
        (7, 1, fl_top), (8, 1, fl_hi), (6, 2, fl_top), (7, 2, fl_top), (8, 2, fl_hi), (9, 2, fl_mid),
        (5, 3, fl_top), (6, 3, fl_hi), (9, 3, fl_hi), (10, 3, fl_mid),
        (2, 3, fl_hi), (3, 2, fl_top), (4, 2, fl_top), (1, 4, fl_mid), (2, 4, fl_hi), (3, 3, fl_hi), (4, 3, fl_hi),
        (12, 2, fl_mid), (13, 3, fl_mid), (14, 4, fl_dk), (11, 3, fl_hi), (12, 3, fl_mid),
        (1, 6, fl_mid), (2, 6, fl_hi), (3, 5, fl_top), (4, 5, fl_hi), (1, 7, fl_dk), (2, 7, fl_mid), (3, 7, fl_dk),
        (14, 6, fl_dk), (13, 6, fl_mid), (12, 5, fl_hi), (11, 5, fl_mid), (14, 7, fl_out), (13, 7, fl_dk),
        (2, 9, fl_dk), (3, 9, fl_mid), (4, 9, fl_dk), (3, 10, fl_out),
        (13, 9, fl_out), (12, 9, fl_dk), (11, 9, fl_dk), (12, 10, fl_out),
        (5, 11, fl_dk), (6, 11, fl_mid), (9, 11, fl_dk), (10, 11, fl_out),
    ]
    for fx, fy, fc in fronds:
        _set(im, fx, fy, fc)
    # Vibrant pink & cream Balinese frangipani / plumeria blooms nestled in foliage
    for bx, by, bc in ((4, 6, pk_hi), (5, 6, cr_hi), (10, 5, pk_hi), (11, 6, pk_mid), (6, 8, cr_hi), (7, 8, yl_hi)):
        _set(im, bx, by, bc)

    # Ringed curving coconut trunk (x=6..10, y=10..23)
    _fill(im, 6, 10, 10, 23, cd_dk)
    _fill(im, 7, 10, 9, 23, cd_mid)
    for ty in range(11, 22, 2):
        _set(im, 7, ty, cd_hi)
        _set(im, 9, ty + 1, cd_dk)

    # Carved Bali volcanic-stone lotus planter urn & flush plinth (y=22..32)
    _fill(im, 3, 22, 13, 24, sn_out)
    _fill(im, 4, 22, 12, 23, sn_hi)
    _fill(im, 4, 24, 12, 30, sn_out)
    _fill(im, 5, 24, 11, 29, sn_mid)
    _fill(im, 5, 24, 8, 28, sn_hi)
    # Carved lotus relief band on planter
    for rx in (5, 7, 9):
        _set(im, rx, 26, sn_dk)
        _set(im, rx + 1, 26, sn_hi)
    # Grounded wide pedestal flush at y=29..32
    _fill(im, 2, 29, 14, 31, sn_mid)
    _fill(im, 2, 29, 8, 30, sn_hi)
    _fill(im, 2, 31, 14, 32, sn_dk)
    return im


def build_bespoke_parts() -> list[str]:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    parts: dict[str, Image.Image] = {
        "m054_crown_bali_finial_2x2": _make_m054_crown_bali_finial_2x2(),
        "m054_balc_teak_veranda_2x1": _make_m054_balc_teak_veranda_2x1(),
        "m054_awning_bamboo_pergola_2x1": _make_m054_awning_bamboo_pergola_2x1(),
        "m054_sign_resort_carved_2x1": _make_m054_sign_resort_carved_2x1(),
        "m054_prop_tiki_umbrella_2x1": _make_m054_prop_tiki_umbrella_2x1(),
        "m054_prop_palm_frangipani_1x2": _make_m054_prop_palm_frangipani_1x2(),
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
# 20 Distinct Bali / Phuket / Da Nang Tropical Resorts, Pavilions & Villas
# ---------------------------------------------------------------------------

def build_20_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = [
        # 1. Balinese Thatched-Roof Garden Bungalow (5x5)
        {
            "id": "m054_bali_garden_bungalow",
            "nameKo": "발리 초가지붕 가든 방갈로",
            "nameEn": "Balinese Thatched-Roof Garden Bungalow",
            "category": "residential",
            "style": "sea-bali-thatch",
            "interior": "house",
            "width": 5,
            "height": 5,
            "tags": ["bali", "bungalow", "thatch", "garden", "resort", "발리", "방갈로", "초가지붕", "리조트"],
            "doorEvents": [{"x": 1, "y": 4, "w": 2, "h": 1}],
            "stamps": [
                *sloped_roof("sea_roof_thatch", 0, 0, 5, rows=2),
                *wall_block("sea_wall_teak", 0, 2, 5, 5),
                st("sea_win_breeze", 1, 2),
                st("sea_win_louver", 3, 2),
                st("m054_awning_bamboo_pergola_2x1", 1, 3),
                st("sea_win_casement_lit", 3, 3),
                st("sea_prop_palm_planter_1x1", 0, 4),
                st("sea_door_teak_2x1", 1, 4),
                st("sea_prop_palm_planter_1x1", 4, 4),
            ],
        },

        # 2. 2F Teakwood Tropical Resort Villa (7x7)
        {
            "id": "m054_teak_resort_villa_2f",
            "nameKo": "2층 티크목 열대 리조트 빌라",
            "nameEn": "2F Teakwood Tropical Resort Villa",
            "category": "residential",
            "style": "sea-tropical-teak",
            "interior": "hotel",
            "width": 7,
            "height": 7,
            "tags": ["bali", "phuket", "teak", "villa", "resort", "2f", "티크목", "빌라", "리조트"],
            "doorEvents": [{"x": 2, "y": 6, "w": 2, "h": 1}],
            "stamps": [
                *sloped_roof("sea_roof_thatch", 0, 0, 7, rows=3),
                st("m054_crown_bali_finial_2x2", 2, 0),
                *wall_block("sea_wall_teak", 0, 3, 7, 7),
                st("sea_win_louver", 1, 3),
                st("m054_balc_teak_veranda_2x1", 2, 3),
                st("sea_win_louver", 5, 3),
                st("sea_win_casement_lit", 1, 5),
                st("m054_awning_bamboo_pergola_2x1", 2, 5),
                st("sea_win_casement_lit", 5, 5),
                st("m054_prop_palm_frangipani_1x2", 0, 5),
                st("m054_prop_palm_frangipani_1x2", 6, 5),
                st("sea_door_teak_2x1", 2, 6),
                st("sea_win_breeze", 4, 6),
            ],
        },

        # 3. Open-Breeze Beachside Cafe Pavilion (8x6)
        {
            "id": "m054_beachside_cafe_pavilion",
            "nameKo": "해변 오픈에어 카페 파빌리온",
            "nameEn": "Open-Breeze Beachside Cafe Pavilion",
            "category": "commercial",
            "style": "sea-beach-pavilion",
            "interior": "cafe",
            "width": 8,
            "height": 6,
            "tags": ["beach", "cafe", "pavilion", "phuket", "danang", "해변", "카페", "파빌리온"],
            "doorEvents": [{"x": 3, "y": 5, "w": 2, "h": 1}],
            "stamps": [
                *sloped_roof("sea_roof_thatch", 0, 0, 8, rows=2),
                *wall_block("gl_wall_civic_white", 0, 2, 4, 8, bottom_gf=False),
                *wall_block("sea_wall_teak", 0, 4, 6, 8),
                st("sea_win_breeze", 1, 2),
                st("m054_sign_resort_carved_2x1", 3, 2),
                st("sea_win_breeze", 6, 2),
                st("sea_awning_striped_2x1", 1, 4),
                st("m054_awning_bamboo_pergola_2x1", 3, 4),
                st("sea_awning_striped_2x1", 5, 4),
                st("sea_prop_palm_planter_1x1", 0, 5),
                st("sea_win_shop_2x1", 1, 5),
                st("sea_door_glass_2x1", 3, 5),
                st("sea_win_shop_2x1", 5, 5),
                st("sea_prop_palm_planter_1x1", 7, 5),
            ],
        },

        # 4. Luxury Infinity-Terrace Resort Lodge (10x8)
        {
            "id": "m054_infinity_terrace_lodge",
            "nameKo": "럭셔리 인피니티 테라스 리조트 롯지",
            "nameEn": "Luxury Infinity-Terrace Resort Lodge",
            "category": "commercial",
            "style": "sea-modern-resort",
            "interior": "hotel",
            "width": 10,
            "height": 8,
            "tags": ["luxury", "infinity", "terrace", "danang", "uluwatu", "villa", "인피니티", "테라스", "리조트"],
            "doorEvents": [
                {"x": 2, "y": 7, "w": 2, "h": 1},
                {"x": 7, "y": 7, "w": 2, "h": 1},
            ],
            "stamps": [
                # Left tall luxury garden-deck lodge volume (x=0..5, y=0..7)
                flat_deck("sea_deck_garden", 0, 0, 6, 3),
                st("sea_prop_palm_planter_1x1", 1, 0),
                st("m054_prop_tiki_umbrella_2x1", 3, 1),
                *wall_block("gl_wall_sandstone", 0, 3, 6, 6, bottom_gf=False),
                # Right cantilevered sunset infinity terrace wing (x=6..9, y=2..7)
                flat_deck("sea_deck_conc", 6, 2, 4, 2),
                st("m054_prop_tiki_umbrella_2x1", 7, 2),
                *wall_block("gl_wall_glass_dubai", 6, 4, 6, 4, bottom_gf=False),
                # Unified lower warm teak resort podium across full 10-tile width (y=6..7)
                *wall_block("sea_wall_teak", 0, 6, 8, 10),
                # Upper suite fenestration & verandas
                st("m054_balc_teak_veranda_2x1", 1, 3),
                st("sea_win_casement_lit", 4, 3),
                st("gl_win_ribbon", 7, 4),
                st("gl_win_ribbon", 8, 4),
                st("m054_sign_resort_carved_2x1", 2, 5),
                # Ground promenade pergola, palms & twin entrances
                st("m054_awning_bamboo_pergola_2x1", 2, 6),
                st("m054_awning_bamboo_pergola_2x1", 7, 6),
                st("m054_prop_palm_frangipani_1x2", 0, 6),
                st("m054_prop_palm_frangipani_1x2", 9, 6),
                st("sea_door_glass_2x1", 2, 7),
                st("sea_win_shop_2x1", 4, 7),
                st("sea_door_teak_2x1", 7, 7),
            ],
        },

        # 5. Tropical Wellness & Yoga Retreat Hall (8x7)
        {
            "id": "m054_yoga_retreat_hall",
            "nameKo": "우붓 웰니스·요가 리트리트 홀",
            "nameEn": "Tropical Wellness & Yoga Retreat Hall",
            "category": "civic",
            "style": "sea-ubud-shala",
            "interior": "hall",
            "width": 8,
            "height": 7,
            "tags": ["ubud", "yoga", "wellness", "retreat", "shala", "bali", "우붓", "요가", "웰니스"],
            "doorEvents": [{"x": 3, "y": 6, "w": 2, "h": 1}],
            "stamps": [
                *sloped_roof("sea_roof_thatch", 0, 0, 8, rows=3),
                st("m054_crown_bali_finial_2x2", 3, 0),
                *wall_block("gl_wall_sandstone", 0, 3, 5, 8, bottom_gf=False),
                *wall_block("sea_wall_teak", 0, 5, 7, 8),
                st("sea_win_breeze", 1, 3),
                st("m054_balc_teak_veranda_2x1", 3, 3),
                st("sea_win_breeze", 6, 3),
                st("sea_win_arched", 1, 5),
                st("m054_awning_bamboo_pergola_2x1", 3, 5),
                st("sea_win_arched", 6, 5),
                st("m054_prop_palm_frangipani_1x2", 0, 5),
                st("m054_prop_palm_frangipani_1x2", 7, 5),
                st("sea_win_breeze", 2, 6),
                st("sea_door_teak_2x1", 3, 6),
                st("sea_win_breeze", 5, 6),
            ],
        },

        # 6. Bamboo-and-Teak Surf Shack (6x5)
        {
            "id": "m054_bamboo_surf_shack",
            "nameKo": "대나무·티크 비치 서핑 샵",
            "nameEn": "Bamboo-and-Teak Surf Shack",
            "category": "commercial",
            "style": "sea-surf-shack",
            "interior": "shop",
            "width": 6,
            "height": 5,
            "tags": ["surf", "shack", "beach", "canggu", "phuket", "bamboo", "서핑", "비치샵", "대나무"],
            "doorEvents": [{"x": 1, "y": 4, "w": 2, "h": 1}],
            "stamps": [
                *sloped_roof("sea_roof_tin_blue", 0, 0, 6, rows=2),
                st("sea_prop_solar_2x1", 2, 0),
                *wall_block("sea_wall_teak", 0, 2, 5, 6),
                st("sea_win_louver", 1, 2),
                st("sea_win_breeze", 3, 2),
                st("sea_sign_vert_1x2", 5, 2),
                st("sea_awning_tarp_orange_2x1", 1, 3),
                st("m054_awning_bamboo_pergola_2x1", 3, 3),
                st("sea_prop_palm_planter_1x1", 0, 4),
                st("sea_door_shutter_2x1", 1, 4),
                st("sea_win_shop_2x1", 3, 4),
            ],
        },

        # 7. Palm-Courtyard Spa Sanctuary (11x7)
        {
            "id": "m054_palm_spa_sanctuary",
            "nameKo": "야자 정원 발리 스파 생추어리",
            "nameEn": "Palm-Courtyard Spa Sanctuary",
            "category": "commercial",
            "style": "sea-bali-spa",
            "interior": "spa",
            "width": 11,
            "height": 7,
            "tags": ["spa", "sanctuary", "bali", "palm", "courtyard", "wellness", "스파", "야자", "리조트"],
            "doorEvents": [{"x": 4, "y": 6, "w": 2, "h": 1}],
            "stamps": [
                # Center ceremonial spa reception pavilion (x=3..7, y=0..6)
                *sloped_roof("sea_roof_thatch", 3, 0, 5, rows=2),
                *wall_block("gl_wall_sandstone", 3, 2, 5, 5, bottom_gf=False),
                # Left & right symmetrical thatched treatment cabanas (x=0..2 and x=8..10, y=1..6)
                *sloped_roof("sea_roof_thatch", 0, 1, 3, rows=2),
                *wall_block("sea_wall_teak", 0, 3, 5, 3, bottom_gf=False),
                *sloped_roof("sea_roof_thatch", 8, 1, 3, rows=2),
                *wall_block("sea_wall_teak", 8, 3, 5, 3, bottom_gf=False),
                # Full-width volcanic sandstone spa sanctuary base (y=5..6)
                *wall_block("gl_wall_sandstone", 0, 5, 7, 11),
                # Windows, signs & palms
                st("m054_sign_resort_carved_2x1", 4, 2),
                st("sea_win_arched", 1, 3),
                st("sea_win_breeze", 4, 4),
                st("sea_win_breeze", 6, 4),
                st("sea_win_arched", 9, 3),
                st("m054_awning_bamboo_pergola_2x1", 1, 5),
                st("m054_awning_bamboo_pergola_2x1", 4, 5),
                st("m054_awning_bamboo_pergola_2x1", 8, 5),
                st("m054_prop_palm_frangipani_1x2", 0, 5),
                st("m054_prop_palm_frangipani_1x2", 10, 5),
                st("sea_win_casement_lit", 2, 6),
                st("sea_door_teak_2x1", 4, 6),
                st("sea_win_casement_lit", 7, 6),
                st("sea_win_casement_lit", 8, 6),
            ],
        },

        # 8. Boutique Coastal Eco-Resort (9x8)
        {
            "id": "m054_coastal_eco_resort",
            "nameKo": "부티크 해안 에코 리조트",
            "nameEn": "Boutique Coastal Eco-Resort",
            "category": "commercial",
            "style": "sea-eco-resort",
            "interior": "hotel",
            "width": 9,
            "height": 8,
            "tags": ["eco", "boutique", "resort", "green-roof", "solar", "coastal", "에코리조트", "부티크"],
            "doorEvents": [{"x": 3, "y": 7, "w": 2, "h": 1}],
            "stamps": [
                flat_deck("sea_deck_garden", 0, 0, 9, 3),
                st("sea_prop_solar_2x1", 1, 0),
                st("m054_prop_tiki_umbrella_2x1", 4, 1),
                st("sea_prop_palm_planter_1x1", 7, 0),
                *wall_block("gl_wall_civic_white", 0, 3, 6, 9, bottom_gf=False),
                *wall_block("sea_wall_teak", 0, 6, 8, 9),
                st("sea_win_louver", 1, 3),
                st("m054_balc_teak_veranda_2x1", 3, 3),
                st("sea_win_louver", 6, 3),
                st("sea_win_louver", 7, 3),
                st("sea_win_breeze", 1, 5),
                st("m054_sign_resort_carved_2x1", 3, 5),
                st("sea_win_breeze", 7, 5),
                st("m054_awning_bamboo_pergola_2x1", 3, 6),
                st("m054_prop_palm_frangipani_1x2", 0, 6),
                st("m054_prop_palm_frangipani_1x2", 8, 6),
                st("sea_win_shop_2x1", 1, 7),
                st("sea_door_glass_2x1", 3, 7),
                st("sea_win_shop_2x1", 6, 7),
            ],
        },

        # 9. Hillside Terracotta Resort House (7x8)
        {
            "id": "m054_hillside_terra_resort",
            "nameKo": "언덕 테라코타 지붕 리조트 하우스",
            "nameEn": "Hillside Terracotta Resort House",
            "category": "residential",
            "style": "sea-colonial-resort",
            "interior": "house",
            "width": 7,
            "height": 8,
            "tags": ["phuket", "hoian", "hillside", "terracotta", "resort", "villa", "테라코타", "언덕빌라"],
            "doorEvents": [
                {"x": 1, "y": 7, "w": 2, "h": 1},
                {"x": 5, "y": 7, "w": 1, "h": 1},
            ],
            "stamps": [
                # Left tall hillside house tower (x=0..3, y=0..7)
                *sloped_roof("sea_roof_terra", 0, 0, 4, rows=2),
                *wall_block("sea_wall_yellow", 0, 2, 8, 4),
                # Right stepped garden veranda wing (x=4..6, y=2..7)
                *sloped_roof("sea_roof_terra", 4, 2, 3, rows=2),
                *wall_block("sea_wall_yellow", 4, 4, 8, 3),
                # Upper arched & louvered windows
                st("sea_win_arched", 1, 2),
                st("sea_win_arched", 2, 2),
                st("sea_win_balc", 1, 4),
                st("sea_win_louver", 2, 4),
                st("sea_win_louver", 5, 4),
                st("sea_win_casement_lit", 1, 5),
                st("sea_win_casement_lit", 5, 5),
                st("sea_awning_tarp_orange_2x1", 1, 6),
                st("sea_door_fivefoot_2x1", 1, 7),
                st("sea_prop_palm_planter_1x1", 4, 7),
                st("sea_door_wood_1x1", 5, 7),
            ],
        },

        # 10. Ubud Rice-Terrace Artisan Gallery (9x6)
        {
            "id": "m054_ubud_artisan_gallery",
            "nameKo": "우붓 계단식 논 공방 갤러리",
            "nameEn": "Ubud Rice-Terrace Artisan Gallery",
            "category": "commercial",
            "style": "sea-ubud-gallery",
            "interior": "gallery",
            "width": 9,
            "height": 6,
            "tags": ["ubud", "bali", "artisan", "gallery", "craft", "terracotta", "우붓", "공방", "갤러리"],
            "doorEvents": [{"x": 2, "y": 5, "w": 2, "h": 1}],
            "stamps": [
                # Main terracotta sloped gallery hall (x=0..5, y=0..5)
                *sloped_roof("sea_roof_terra", 0, 0, 6, rows=2),
                *wall_block("gl_wall_sandstone", 0, 2, 6, 6),
                # Right stepped botanical courtyard terrace (x=6..8, y=1..5)
                flat_deck("sea_deck_garden", 6, 1, 3, 2),
                st("sea_prop_palm_planter_1x1", 7, 1),
                *wall_block("sea_wall_teak", 6, 3, 6, 3),
                # Gallery displays & carved teak signage
                st("sea_win_arched", 1, 2),
                st("m054_sign_resort_carved_2x1", 2, 2),
                st("sea_win_arched", 4, 2),
                st("sea_win_breeze", 7, 3),
                st("m054_awning_bamboo_pergola_2x1", 2, 4),
                st("sea_prop_palm_planter_1x1", 0, 5),
                st("sea_door_teak_2x1", 2, 5),
                st("sea_win_shop_2x1", 4, 5),
                st("sea_win_shop_2x1", 6, 5),
            ],
        },

        # 11. Tropical Pool-Bar Lounge Pavilion (10x6)
        {
            "id": "m054_pool_bar_pavilion",
            "nameKo": "트로피컬 풀바 라운지 파빌리온",
            "nameEn": "Tropical Pool-Bar Lounge Pavilion",
            "category": "commercial",
            "style": "sea-pool-lounge",
            "interior": "bar",
            "width": 10,
            "height": 6,
            "tags": ["pool-bar", "lounge", "resort", "cabana", "umbrella", "phuket", "풀바", "라운지"],
            "doorEvents": [{"x": 4, "y": 5, "w": 2, "h": 1}],
            "stamps": [
                # Wide concrete rooftop pool sun-deck with twin tiki umbrellas & central bar crown
                flat_deck("sea_deck_conc", 0, 0, 10, 2),
                st("m054_prop_tiki_umbrella_2x1", 1, 0),
                st("m054_crown_bali_finial_2x2", 4, 0),
                st("m054_prop_tiki_umbrella_2x1", 7, 0),
                *wall_block("sea_wall_teal", 0, 2, 4, 10, bottom_gf=False),
                *wall_block("sea_wall_teak", 0, 4, 6, 10),
                st("sea_win_breeze", 1, 2),
                st("sea_win_breeze", 2, 2),
                st("m054_sign_resort_carved_2x1", 4, 2),
                st("sea_win_breeze", 7, 2),
                st("sea_win_breeze", 8, 2),
                st("m054_awning_bamboo_pergola_2x1", 1, 4),
                st("sea_awning_tarp_blue_2x1", 4, 4),
                st("m054_awning_bamboo_pergola_2x1", 7, 4),
                st("sea_prop_palm_planter_1x1", 0, 5),
                st("sea_win_shop_2x1", 1, 5),
                st("sea_door_glass_2x1", 4, 5),
                st("sea_win_shop_2x1", 7, 5),
                st("sea_prop_palm_planter_1x1", 9, 5),
            ],
        },

        # 12. Teakwood Seafood Sunset Restaurant (11x7)
        {
            "id": "m054_seafood_sunset_restaurant",
            "nameKo": "티크목 해산물 선셋 레스토랑",
            "nameEn": "Teakwood Seafood Sunset Restaurant",
            "category": "commercial",
            "style": "sea-seafood-dining",
            "interior": "restaurant",
            "width": 11,
            "height": 7,
            "tags": ["seafood", "restaurant", "jimbaran", "phuket", "sunset", "teak", "해산물", "레스토랑"],
            "doorEvents": [{"x": 4, "y": 6, "w": 2, "h": 1}],
            "stamps": [
                # Central grand thatched dining hall (x=2..8, y=0..6)
                *sloped_roof("sea_roof_thatch", 2, 0, 7, rows=3),
                *wall_block("sea_wall_teak", 2, 3, 4, 7, bottom_gf=False),
                # Left & right open-air terracotta side dining decks (x=0..1 and x=9..10, y=2..6)
                *sloped_roof("sea_roof_terra", 0, 2, 2, rows=2),
                *sloped_roof("sea_roof_terra", 9, 2, 2, rows=2),
                # Continuous full-width lower teakwood dining facade (y=4..6)
                *wall_block("sea_wall_teak", 0, 4, 7, 11),
                # Upper dining verandas & signage
                st("m054_balc_teak_veranda_2x1", 3, 3),
                st("m054_balc_teak_veranda_2x1", 6, 3),
                st("sea_win_casement_lit", 1, 4),
                st("m054_sign_resort_carved_2x1", 4, 4),
                st("sea_win_casement_lit", 9, 4),
                st("sea_awning_tarp_orange_2x1", 1, 5),
                st("m054_awning_bamboo_pergola_2x1", 4, 5),
                st("sea_awning_tarp_orange_2x1", 8, 5),
                st("sea_prop_palm_planter_1x1", 0, 6),
                st("sea_win_shop_2x1", 1, 6),
                st("sea_door_teak_2x1", 4, 6),
                st("sea_win_breeze", 6, 6),
                st("sea_win_shop_2x1", 8, 6),
                st("sea_prop_palm_planter_1x1", 10, 6),
            ],
        },

        # 13. Twin-Roof Family Resort Villa (10x7)
        {
            "id": "m054_twin_roof_family_villa",
            "nameKo": "쌍둥이 지붕 패밀리 리조트 빌라",
            "nameEn": "Twin-Roof Family Resort Villa",
            "category": "residential",
            "style": "sea-twin-pavilion",
            "interior": "hotel",
            "width": 10,
            "height": 7,
            "tags": ["family", "villa", "twin-roof", "bali", "thatch", "resort", "패밀리빌라", "리조트"],
            "doorEvents": [
                {"x": 1, "y": 6, "w": 2, "h": 1},
                {"x": 7, "y": 6, "w": 2, "h": 1},
            ],
            "stamps": [
                # Twin symmetrical 5-wide Balinese thatch villas (x=0..4 and x=5..9)
                *sloped_roof("sea_roof_thatch", 0, 0, 5, rows=3),
                *sloped_roof("sea_roof_thatch", 5, 0, 5, rows=3),
                *wall_block("sea_wall_teak", 0, 3, 5, 5, bottom_gf=False),
                *wall_block("sea_wall_teak", 5, 3, 5, 5, bottom_gf=False),
                # Shared sandstone garden-courtyard lower podium (y=5..6)
                *wall_block("gl_wall_sandstone", 0, 5, 7, 10),
                st("m054_balc_teak_veranda_2x1", 1, 3),
                st("sea_win_louver", 3, 3),
                st("sea_win_louver", 6, 3),
                st("m054_balc_teak_veranda_2x1", 7, 3),
                st("m054_awning_bamboo_pergola_2x1", 1, 5),
                st("sea_win_arched", 4, 5),
                st("sea_win_arched", 5, 5),
                st("m054_awning_bamboo_pergola_2x1", 7, 5),
                st("m054_prop_palm_frangipani_1x2", 0, 5),
                st("m054_prop_palm_frangipani_1x2", 9, 5),
                st("sea_door_teak_2x1", 1, 6),
                st("sea_win_shop_2x1", 4, 6),
                st("sea_door_teak_2x1", 7, 6),
            ],
        },

        # 14. Dive-Shop & Boat Charter House (7x6)
        {
            "id": "m054_dive_charter_house",
            "nameKo": "스쿠버 다이빙·보트 차터 하우스",
            "nameEn": "Dive-Shop & Boat Charter House",
            "category": "commercial",
            "style": "sea-marine-charter",
            "interior": "shop",
            "width": 7,
            "height": 6,
            "tags": ["dive", "scuba", "boat", "charter", "phuket", "marine", "다이빙", "보트차터", "마린"],
            "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
            "stamps": [
                *sloped_roof("sea_roof_tin_blue", 0, 0, 7, rows=2),
                st("sea_prop_water_tank", 1, 0),
                st("sea_prop_sat_dish", 5, 0),
                *wall_block("sea_wall_teal", 0, 2, 4, 7, bottom_gf=False),
                *wall_block("gl_wall_civic_white", 0, 4, 6, 7),
                st("sea_sign_vert_1x2", 0, 2),
                st("sea_win_casement_lit", 2, 2),
                st("sea_win_louver", 4, 2),
                st("sea_win_louver", 5, 2),
                st("sea_awning_tarp_blue_2x1", 1, 4),
                st("sea_awning_striped_2x1", 4, 4),
                st("sea_door_shutter_2x1", 1, 5),
                st("sea_win_shop_2x1", 4, 5),
                st("sea_prop_palm_planter_1x1", 6, 5),
            ],
        },

        # 15. Tropical Botanical Conservatory Cafe (8x7)
        {
            "id": "m054_botanical_conservatory_cafe",
            "nameKo": "열대 식물원 온실 보태니컬 카페",
            "nameEn": "Tropical Botanical Conservatory Cafe",
            "category": "commercial",
            "style": "sea-botanical-glass",
            "interior": "cafe",
            "width": 8,
            "height": 7,
            "tags": ["botanical", "conservatory", "orchid", "cafe", "glasshouse", "식물원", "온실카페"],
            "doorEvents": [{"x": 3, "y": 6, "w": 2, "h": 1}],
            "stamps": [
                flat_deck("sea_deck_garden", 0, 0, 8, 2),
                st("sea_prop_palm_planter_1x1", 1, 0),
                st("gl_prop_skylight_2x1", 3, 0),
                st("sea_prop_palm_planter_1x1", 6, 0),
                *wall_block("gl_wall_glass_dubai", 0, 2, 4, 8, bottom_gf=False),
                *wall_block("sea_wall_teak", 0, 4, 7, 8),
                st("gl_win_ribbon", 1, 2),
                st("gl_win_ribbon", 3, 2),
                st("gl_win_ribbon", 4, 2),
                st("gl_win_ribbon", 6, 2),
                st("sea_win_breeze", 1, 4),
                st("m054_sign_resort_carved_2x1", 3, 4),
                st("sea_win_breeze", 6, 4),
                st("m054_awning_bamboo_pergola_2x1", 1, 5),
                st("m054_awning_bamboo_pergola_2x1", 5, 5),
                st("m054_prop_palm_frangipani_1x2", 0, 5),
                st("m054_prop_palm_frangipani_1x2", 7, 5),
                st("sea_win_shop_2x1", 1, 6),
                st("sea_door_glass_2x1", 3, 6),
                st("sea_win_shop_2x1", 5, 6),
            ],
        },

        # 16. Coconut-Grove Boutique Inn (9x8)
        {
            "id": "m054_coconut_grove_inn",
            "nameKo": "코코넛 숲 부티크 게스트하우스",
            "nameEn": "Coconut-Grove Boutique Inn",
            "category": "commercial",
            "style": "sea-pastel-boutique",
            "interior": "hotel",
            "width": 9,
            "height": 8,
            "tags": ["inn", "boutique", "coconut", "guesthouse", "pastel", "phuket", "게스트하우스", "부티크인"],
            "doorEvents": [{"x": 3, "y": 7, "w": 2, "h": 1}],
            "stamps": [
                *sloped_roof("sea_roof_terra", 0, 0, 9, rows=2),
                *wall_block("sea_wall_pink", 0, 2, 6, 9, bottom_gf=False),
                *wall_block("gl_wall_sandstone", 0, 6, 8, 9),
                st("sea_win_louver", 1, 2),
                st("sea_win_arched", 3, 2),
                st("sea_win_arched", 5, 2),
                st("sea_win_louver", 7, 2),
                st("sea_win_balc", 1, 4),
                st("m054_balc_teak_veranda_2x1", 3, 4),
                st("sea_win_balc", 7, 4),
                st("m054_awning_bamboo_pergola_2x1", 1, 6),
                st("m054_sign_resort_carved_2x1", 3, 6),
                st("m054_awning_bamboo_pergola_2x1", 6, 6),
                st("m054_prop_palm_frangipani_1x2", 0, 6),
                st("m054_prop_palm_frangipani_1x2", 8, 6),
                st("sea_win_shop_2x1", 1, 7),
                st("sea_door_fivefoot_2x1", 3, 7),
                st("sea_win_shop_2x1", 6, 7),
            ],
        },

        # 17. Modern Concrete-and-Teak Tropical Villa (11x8)
        {
            "id": "m054_modern_concrete_teak_villa",
            "nameKo": "모던 콘크리트·티크 트로피컬 빌라",
            "nameEn": "Modern Concrete-and-Teak Tropical Villa",
            "category": "residential",
            "style": "sea-modern-minimal",
            "interior": "house",
            "width": 11,
            "height": 8,
            "tags": ["modern", "concrete", "teak", "villa", "architectural", "danang", "모던빌라", "콘크리트"],
            "doorEvents": [
                {"x": 2, "y": 7, "w": 2, "h": 1},
                {"x": 8, "y": 7, "w": 2, "h": 1},
            ],
            "stamps": [
                # Left architectural concrete & glass upper box (x=0..6, y=0..7)
                flat_deck("gl_deck_sand", 0, 0, 7, 2),
                st("gl_prop_solar_2x1", 1, 0),
                st("sea_prop_ac_unit", 5, 0),
                *wall_block("sea_wall_conc", 0, 2, 5, 7, bottom_gf=False),
                # Right recessed tropical roof-garden lounge wing (x=7..10, y=2..7)
                flat_deck("sea_deck_garden", 7, 2, 4, 2),
                st("m054_prop_tiki_umbrella_2x1", 8, 2),
                *wall_block("gl_wall_glass_dubai", 7, 4, 5, 4, bottom_gf=False),
                # Continuous lower warm teak timber ground story across full 11 tiles (y=5..7)
                *wall_block("sea_wall_teak", 0, 5, 8, 11),
                # Crisp modern glazing & veranda accents
                st("gl_win_ribbon", 1, 2),
                st("gl_win_ribbon", 2, 2),
                st("m054_balc_teak_veranda_2x1", 4, 2),
                st("sea_win_breeze", 1, 4),
                st("sea_win_breeze", 5, 4),
                st("gl_win_ribbon", 8, 4),
                st("sea_win_casement_lit", 1, 5),
                st("m054_balc_teak_veranda_2x1", 4, 5),
                st("m054_awning_bamboo_pergola_2x1", 8, 6),
                st("m054_prop_palm_frangipani_1x2", 0, 6),
                st("sea_door_glass_2x1", 2, 7),
                st("sea_win_shop_2x1", 5, 7),
                st("sea_door_teak_2x1", 8, 7),
                st("sea_prop_palm_planter_1x1", 10, 7),
            ],
        },

        # 18. Cliffside Sunset Terrace Bar (9x9)
        {
            "id": "m054_cliffside_sunset_bar",
            "nameKo": "울루와뚜 절벽 선셋 테라스 바",
            "nameEn": "Cliffside Sunset Terrace Bar",
            "category": "commercial",
            "style": "sea-cliff-bar",
            "interior": "bar",
            "width": 9,
            "height": 9,
            "tags": ["cliffside", "sunset", "bar", "uluwatu", "terrace", "rooftop", "절벽바", "선셋테라스"],
            "doorEvents": [{"x": 3, "y": 8, "w": 2, "h": 1}],
            "stamps": [
                # Upper sunset observation terrace tower (x=1..7, y=0..8)
                flat_deck("sea_deck_conc", 1, 0, 7, 2),
                st("m054_prop_tiki_umbrella_2x1", 2, 0),
                st("m054_prop_tiki_umbrella_2x1", 5, 0),
                *wall_block("gl_wall_civic_white", 1, 2, 5, 7, bottom_gf=False),
                # Flanking thatched cliffside side cabanas (x=0..1 and x=7..8, y=3..8)
                *sloped_roof("sea_roof_thatch", 0, 3, 2, rows=2),
                *sloped_roof("sea_roof_thatch", 7, 3, 2, rows=2),
                # Full-width terraced limestone cliff base (y=5..8)
                *wall_block("gl_wall_sandstone", 0, 5, 9, 9),
                # Upper sunset bar glazing, verandas & entrance
                st("sea_win_arched", 2, 2),
                st("m054_balc_teak_veranda_2x1", 3, 2),
                st("sea_win_arched", 6, 2),
                st("m054_sign_resort_carved_2x1", 3, 4),
                st("sea_win_casement_lit", 1, 5),
                st("sea_win_breeze", 3, 5),
                st("sea_win_breeze", 5, 5),
                st("sea_win_casement_lit", 7, 5),
                st("m054_awning_bamboo_pergola_2x1", 3, 7),
                st("m054_prop_palm_frangipani_1x2", 0, 7),
                st("m054_prop_palm_frangipani_1x2", 8, 7),
                st("sea_win_shop_2x1", 1, 8),
                st("sea_door_glass_2x1", 3, 8),
                st("sea_win_shop_2x1", 6, 8),
            ],
        },

        # 19. Honeymoon Thatched Suite Lodge (6x6)
        {
            "id": "m054_honeymoon_suite_lodge",
            "nameKo": "허니문 풀빌라 초가 스위트",
            "nameEn": "Honeymoon Thatched Suite Lodge",
            "category": "residential",
            "style": "sea-honeymoon-suite",
            "interior": "hotel",
            "width": 6,
            "height": 6,
            "tags": ["honeymoon", "suite", "thatch", "bali", "pool-villa", "romantic", "허니문", "풀빌라", "스위트"],
            "doorEvents": [{"x": 2, "y": 5, "w": 2, "h": 1}],
            "stamps": [
                *sloped_roof("sea_roof_thatch", 0, 0, 6, rows=3),
                st("m054_crown_bali_finial_2x2", 2, 0),
                *wall_block("sea_wall_teak", 0, 3, 6, 6),
                st("sea_win_casement_lit", 1, 3),
                st("m054_balc_teak_veranda_2x1", 2, 3),
                st("sea_win_casement_lit", 4, 3),
                st("m054_awning_bamboo_pergola_2x1", 2, 4),
                st("sea_prop_palm_planter_1x1", 0, 5),
                st("sea_door_teak_2x1", 2, 5),
                st("sea_prop_palm_planter_1x1", 5, 5),
            ],
        },

        # 20. Grand Tropical Beach Resort Lobby (13x10)
        {
            "id": "m054_grand_beach_resort_lobby",
            "nameKo": "그랜드 열대 비치 리조트 메인 로비",
            "nameEn": "Grand Tropical Beach Resort Lobby",
            "category": "landmark",
            "style": "sea-grand-resort",
            "interior": "hotel",
            "width": 13,
            "height": 10,
            "tags": ["grand", "resort", "lobby", "pendopo", "bali", "phuket", "danang", "landmark", "그랜드리조트", "메인로비"],
            "doorEvents": [
                {"x": 4, "y": 9, "w": 2, "h": 1},
                {"x": 7, "y": 9, "w": 2, "h": 1},
            ],
            "stamps": [
                # Monumental central Balinese pendopo pavilion (x=3..9, y=0..9) with twin lotus finials
                *sloped_roof("sea_roof_thatch", 3, 0, 7, rows=3),
                st("m054_crown_bali_finial_2x2", 4, 0),
                st("m054_crown_bali_finial_2x2", 7, 0),
                *wall_block("sea_wall_teak", 3, 3, 7, 7, bottom_gf=False),
                # Symmetrical terracotta ocean-view guest wings (x=0..2 and x=10..12, y=2..9)
                *sloped_roof("sea_roof_terra", 0, 2, 3, rows=2),
                *wall_block("gl_wall_sandstone", 0, 4, 7, 3, bottom_gf=False),
                *sloped_roof("sea_roof_terra", 10, 2, 3, rows=2),
                *wall_block("gl_wall_sandstone", 10, 4, 7, 3, bottom_gf=False),
                # Sweeping 13-tile grand sandstone & teak resort arrival colonnade (y=7..9)
                *wall_block("gl_wall_sandstone", 0, 7, 10, 13),
                # Upper pavilion grand verandas & arched gallery windows
                st("m054_balc_teak_veranda_2x1", 4, 3),
                st("m054_balc_teak_veranda_2x1", 7, 3),
                st("sea_win_arched", 1, 4),
                st("sea_win_arched", 11, 4),
                st("sea_win_casement_lit", 4, 5),
                st("sea_win_arched", 6, 5),
                st("sea_win_casement_lit", 8, 5),
                st("sea_win_breeze", 1, 6),
                st("sea_win_breeze", 11, 6),
                # Grand arrival signage, mezzanine windows & bamboo porte-cochere pergolas
                st("sea_win_arched", 1, 7),
                st("m054_sign_resort_carved_2x1", 4, 7),
                st("m054_sign_resort_carved_2x1", 7, 7),
                st("sea_win_arched", 11, 7),
                st("m054_awning_bamboo_pergola_2x1", 1, 8),
                st("m054_awning_bamboo_pergola_2x1", 4, 8),
                st("m054_awning_bamboo_pergola_2x1", 7, 8),
                st("m054_awning_bamboo_pergola_2x1", 10, 8),
                # Palm-lined grand arrival promenade & twin carved teak double doors
                st("m054_prop_palm_frangipani_1x2", 0, 8),
                st("m054_prop_palm_frangipani_1x2", 12, 8),
                st("sea_win_shop_2x1", 1, 9),
                st("sea_door_teak_2x1", 4, 9),
                st("sea_win_arched", 6, 9),
                st("sea_door_teak_2x1", 7, 9),
                st("sea_win_shop_2x1", 10, 9),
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
