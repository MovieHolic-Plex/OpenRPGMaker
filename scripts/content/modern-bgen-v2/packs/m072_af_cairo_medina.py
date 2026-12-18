"""Pack `m072_af_cairo_medina` — Cairo, Alexandria & Fez Arched Medina Bazaars, Spice Shops, Cafes & Historic Flats (20 Buildings).

Authors 6 bespoke signature hero parts (`m072_*`) into
`tiledata/modern-city/global2000/packs/m072_af_cairo_medina/parts/` and compiles
20 distinct 3/4 top-down North African medina bazaars, workshops, cafes & historic flats
(widths 5..13, heights 5..11) into
`tiledata/modern-city/global2000/packs/m072_af_cairo_medina/`.

Strict guarantees:
- Locked `fable-city.json` palette (pv=0, av=0, #000000=0px, single 8-connected bespoke parts).
- Genuine 3/4 top-down roof depth (>= 2 roof rows on every building and wing).
- Grounded rooftop props strictly placed on solid roof cells (8-connected gate).
- Zero overlapping windows/doors and flush bottom-row `doorEvents`.

Run:
    PYTHONPATH=harness/building-gen python3 scripts/content/modern-bgen-v2/packs/m072_af_cairo_medina.py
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

PACK_ID = "m072_af_cairo_medina"
PACK_CODE = "m072"
REGION = "af"
PACK_TITLE = "아프리카 카이로·페스 메디나 상가 20종"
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
# 6 Bespoke Signature Cairo / Fez / Alexandria Medina Parts (`m072_*`)
# ---------------------------------------------------------------------------

def _make_m072_win_mashrabiya_bay_2x1() -> Image.Image:
    """32x16 Cairo Fatimid/Mamluk projecting carved cedar mashrabiya oriel bay window."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    wd_out, wd_dk, wd_lo, wd_mid, wd_hi, wd_top = (
        rc("wood", 0), rc("wood", 1), rc("wood", 2), rc("wood", 4), rc("wood", 5), rc("wood", 6)
    )
    cd_mid, cd_hi, cd_top = rc("cedar", 3), rc("cedar", 5), rc("cedar", 6)
    gl_dk, gl_mid = rc("glass", 1), rc("glass", 2)
    yl_mid, yl_hi, yl_top = rc("yellow", 3), rc("yellow", 4), rc("yellow", 5)
    st_dk = rc("stone", 1)

    # Projecting overhanging scalloped wooden eave cap (y=0..3, x=1..31)
    _fill(im, 1, 0, 31, 3, wd_out)
    _fill(im, 2, 1, 30, 2, cd_top)
    _fill(im, 2, 2, 30, 3, cd_mid)
    # Sunlit left edge & right shadow on cap
    _fill(im, 2, 1, 12, 2, cd_top)
    _fill(im, 23, 1, 30, 2, wd_mid)

    # Main carved projecting timber bay housing (x=2..30, y=3..13)
    _fill(im, 2, 3, 30, 13, wd_out)
    _fill(im, 3, 3, 29, 12, wd_mid)
    # Top-left directional lighting across side bay chamfers
    _fill(im, 3, 3, 7, 12, cd_hi)
    _fill(im, 25, 3, 29, 12, wd_lo)

    # Intricate turned-wood mashrabiya diamond latticework across 3 bays (x=4..9, 11..21, 23..28)
    bays = ((4, 9), (11, 21), (23, 28))
    for bx0, bx1 in bays:
        _fill(im, bx0, 4, bx1, 11, wd_dk)
        for y in range(4, 11):
            for x in range(bx0, bx1):
                if (x + y) % 2 == 0:
                    _set(im, x, y, cd_hi if x < 16 else wd_hi)
                else:
                    _set(im, x, y, gl_dk if y < 7 else wd_dk)

    # Twin warm lantern-lit arched peep openings inside central mashrabiya bay
    for lx in (13, 17):
        _fill(im, lx, 5, lx + 2, 9, yl_mid)
        _set(im, lx, 6, yl_top)
        _set(im, lx + 1, 7, yl_hi)
        _set(im, lx, 5, wd_out)

    # Side miniature glowing lantern slits
    _set(im, 6, 7, yl_hi)
    _set(im, 25, 7, yl_mid)

    # Carved vertical bay mullions
    for mx in (9, 10, 21, 22):
        _fill(im, mx, 3, mx + 1, 12, wd_out if mx in (10, 21) else cd_hi)

    # Lower sill band & 4 carved timber corbel brackets supporting the projecting bay (y=12..16)
    _fill(im, 2, 12, 30, 13, cd_hi)
    _fill(im, 3, 13, 29, 14, wd_out)
    _fill(im, 4, 14, 28, 15, st_dk)
    for cx in (4, 11, 19, 26):
        _fill(im, cx, 13, cx + 2, 16, wd_out)
        _set(im, cx, 13, cd_mid)
        _set(im, cx, 14, wd_hi)
    return im


def _make_m072_win_fez_zellige_2x1() -> Image.Image:
    """32x16 Fez cobalt-blue & turquoise zellige tiled twin horseshoe-arch window."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    bl_out, bl_dk, bl_mid, bl_hi, bl_top = (
        rc("blue", 0), rc("blue", 1), rc("blue", 3), rc("blue", 4), rc("blue", 5)
    )
    tl_dk, tl_mid, tl_hi, tl_top = rc("teal", 1), rc("teal", 3), rc("teal", 4), rc("teal", 5)
    cr_lo, cr_mid, cr_hi, cr_top = rc("cream", 1), rc("cream", 3), rc("cream", 5), rc("cream", 6)
    wh_top = rc("white", 6)
    gl_out, gl_dk, gl_mid, gl_hi = rc("glass", 0), rc("glass", 1), rc("glass", 3), rc("glass", 5)
    yl_hi = rc("yellow", 4)

    # Outer carved gypsum-stucco surround & zellige ceramic frame (x=1..31, y=0..14)
    _fill(im, 1, 0, 31, 14, bl_out)
    _fill(im, 2, 1, 30, 13, cr_top)

    # Mosaic geometric cobalt & turquoise zellige tile border frieze (top & sides)
    for x in range(2, 30, 2):
        _set(im, x, 1, bl_hi if (x // 2) % 2 == 0 else tl_hi)
        _set(im, x + 1, 1, wh_top if (x // 2) % 2 == 0 else bl_mid)
        _set(im, x, 2, tl_mid if (x // 2) % 2 == 0 else bl_dk)
    for y in range(2, 12, 2):
        _set(im, 2, y, bl_hi)
        _set(im, 3, y + 1, tl_hi)
        _set(im, 29, y, bl_mid)
        _set(im, 28, y + 1, tl_mid)

    # Twin pointed Maghreb horseshoe arches (left x=5..14, right x=18..27)
    for x0, x1 in ((5, 14), (18, 27)):
        # Arch crown & pointed apex
        _fill(im, x0 + 3, 2, x1 - 3, 3, bl_out)
        _fill(im, x0 + 1, 3, x1 - 1, 4, bl_out)
        _fill(im, x0 + 2, 3, x1 - 2, 4, gl_dk)
        # Horseshoe arch belly (y=4..7)
        _fill(im, x0, 4, x1, 7, bl_out)
        _fill(im, x0 + 1, 4, x1 - 1, 7, gl_mid)
        _fill(im, x0 + 1, 4, x1 - 1, 5, gl_dk)
        # Pinched horseshoe shaft (y=7..12)
        _fill(im, x0 + 1, 7, x1 - 1, 12, bl_out)
        _fill(im, x0 + 2, 7, x1 - 2, 12, gl_mid)
        # Warm interior sunlit glint & carved wood lattice crossbar
        _set(im, x0 + 2, 5, gl_hi)
        _set(im, x0 + 3, 9, yl_hi)
        _set(im, x0 + 5, 10, yl_hi)
        _fill(im, x0 + 4, 4, x0 + 5, 12, cr_mid)
        _fill(im, x0 + 2, 8, x1 - 2, 9, cr_hi)
        # Carved stucco spandrel shoulder highlights
        _set(im, x0, 7, wh_top)
        _set(im, x1 - 1, 7, cr_hi)

    # Central slender marble colonnette & carved capital between the two arches (x=15..17)
    _fill(im, 15, 3, 17, 13, wh_top)
    _fill(im, 16, 4, 17, 13, cr_mid)
    _fill(im, 14, 5, 18, 6, tl_top)
    _fill(im, 14, 6, 18, 7, bl_hi)

    # Projecting glazed cobalt & cream tiled window sill (y=12..16)
    _fill(im, 1, 12, 31, 13, wh_top)
    _fill(im, 1, 13, 31, 14, tl_hi)
    for x in range(2, 30, 3):
        _set(im, x, 13, bl_top)
    _fill(im, 1, 14, 31, 15, cr_lo)
    _fill(im, 2, 15, 30, 16, bl_out)
    return im


def _make_m072_sign_souq_lantern_2x1() -> Image.Image:
    """32x16 Khan el-Khalili hanging brass fanous lanterns & cobalt zellige souq signboard."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_dk, st_mid = rc("steel", 0), rc("steel", 1), rc("steel", 4)
    bl_out, bl_dk, bl_mid, bl_hi = rc("blue", 0), rc("blue", 1), rc("blue", 3), rc("blue", 4)
    tl_mid, tl_hi = rc("teal", 3), rc("teal", 4)
    gd_dk, gd_mid, gd_hi, gd_top = rc("yellow", 1), rc("yellow", 3), rc("yellow", 4), rc("yellow", 5)
    or_mid, or_hi = rc("orange", 2), rc("orange", 4)
    cr_top = rc("cream", 6)

    # Ornate wrought-iron overhead mounting crossbar & central arabesque finial (y=0..3)
    _fill(im, 13, 0, 19, 2, st_out)
    _fill(im, 14, 1, 18, 2, gd_hi)
    _fill(im, 2, 2, 30, 3, st_out)
    _fill(im, 3, 2, 29, 3, st_mid)
    _set(im, 15, 0, gd_top)
    _set(im, 16, 0, gd_top)

    # Twin hanging Cairo perforated-brass fanous lanterns (left x=1..5, right x=27..31)
    for lx in (1, 27):
        # Suspension chain & domed brass cap
        _fill(im, lx + 1, 3, lx + 3, 5, st_out)
        _set(im, lx + 2, 4, gd_mid)
        # Flared octagonal glowing brass lantern body (y=5..12)
        _fill(im, lx, 5, lx + 4, 12, gd_dk)
        _fill(im, lx + 1, 6, lx + 3, 11, gd_top)
        _set(im, lx + 1, 6, cr_top)
        _set(im, lx + 2, 8, or_hi)
        _set(im, lx + 1, 10, gd_hi)
        # Tapered brass finial base
        _fill(im, lx + 1, 12, lx + 3, 14, st_out)
        _set(im, lx + 1, 12, gd_mid)

    # Horizontal iron stay-bars linking lanterns cleanly to central plaque (single component!)
    _fill(im, 4, 6, 28, 7, st_out)
    _fill(im, 4, 11, 28, 12, st_out)

    # Central Fez cobalt-blue & gold zellige medina souq signboard plaque (x=6..26, y=3..14)
    _fill(im, 6, 3, 26, 14, bl_out)
    _fill(im, 7, 4, 25, 13, bl_dk)
    # Turquoise & gold inlaid tile border corners
    _fill(im, 7, 4, 25, 5, tl_hi)
    _fill(im, 7, 12, 25, 13, tl_mid)
    for cx, cy in ((7, 4), (24, 4), (7, 12), (24, 12)):
        _set(im, cx, cy, gd_top)

    # Flowing Arabic-inspired golden calligraphic script strokes (abstract, no brand text)
    _fill(im, 9, 9, 23, 10, gd_hi)
    for gx, gh in ((9, 6), (11, 7), (14, 6), (16, 7), (19, 6), (22, 7)):
        _fill(im, gx, gh, gx + 1, 10, gd_top)
    _set(im, 12, 6, cr_top)
    _set(im, 17, 6, cr_top)
    _set(im, 20, 7, gd_hi)
    _set(im, 15, 10, or_hi)

    # Lower iron frame lip & cast shadow
    _fill(im, 7, 13, 25, 14, bl_mid)
    _fill(im, 8, 14, 24, 15, st_dk)
    return im


def _make_m072_prop_spice_baskets_2x1() -> Image.Image:
    """32x16 Cairo/Fez souq overflowing woven reed spice baskets (saffron, paprika, turmeric, mint)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_dk, st_mid, st_hi = rc("straw", 0), rc("straw", 1), rc("straw", 3), rc("straw", 5)
    wd_out, wd_dk, wd_mid = rc("wood", 0), rc("wood", 1), rc("wood", 3)
    # Vivid spice cone ramps
    spices = (
        # (cx, top_y, dark, mid, bright)
        (5, 3, rc("red", 1), rc("red", 3), rc("red", 5)),          # crimson sumac / paprika
        (12, 2, rc("yellow", 2), rc("yellow", 4), rc("yellow", 5)),  # golden saffron
        (19, 3, rc("orange", 2), rc("orange", 4), rc("orange", 5)),  # vibrant turmeric
        (26, 4, rc("foliage", 2), rc("foliage", 4), rc("foliage", 6)),  # dried mint & henna
    )

    # Grounded wooden low bazaar display bench/plinth tying all 4 baskets into 1 solid silhouette
    _fill(im, 1, 12, 31, 16, wd_out)
    _fill(im, 2, 12, 30, 14, wd_mid)
    _fill(im, 2, 14, 30, 15, wd_dk)

    # Draw four overflowing conical spice mounds inside woven reed souq baskets
    for cx, top_y, c_dk, c_mid, c_hi in spices:
        # Conical heaped spice mound (y=top_y..8)
        for y in range(top_y, 9):
            half_w = min(3, (y - top_y) // 1 + 1)
            for x in range(cx - half_w, cx + half_w + 1):
                if x < cx:
                    col = c_hi if (x + y) % 2 == 0 else c_mid
                elif x == cx:
                    col = c_hi if y == top_y else c_mid
                else:
                    col = c_dk if x == cx + half_w else c_mid
                _set(im, x, y, col)
        # Woven reed basket rim & ribbed body (x=cx-3..cx+4, y=8..14)
        _fill(im, cx - 3, 8, cx + 4, 14, st_out)
        _fill(im, cx - 2, 8, cx + 3, 9, st_hi)
        _fill(im, cx - 2, 9, cx + 3, 13, st_mid)
        for rx in range(cx - 2, cx + 3, 2):
            _set(im, rx, 10, st_hi)
            _set(im, rx + 1, 11, st_dk)
        _fill(im, cx + 1, 9, cx + 3, 13, st_dk)

    # Tiny glazed terracotta spice scoop & brass bowl tucked at front edge
    _fill(im, 15, 11, 17, 14, rc("rooftile", 4))
    _set(im, 15, 11, rc("yellow", 5))
    return im


def _make_m072_crown_mamluk_dome_2x2() -> Image.Image:
    """32x32 Cairo Mamluk carved-limestone chevron-ribbed dome on octagonal drum with gilded finial."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    cr_out, cr_lo, cr_mid, cr_hi, cr_top = (
        rc("cream", 0), rc("cream", 1), rc("cream", 3), rc("cream", 5), rc("cream", 6)
    )
    so_dk, so_mid, so_hi = rc("soil", 1), rc("soil", 3), rc("soil", 5)
    st_dk, st_mid = rc("stone", 1), rc("stone", 3)
    gd_dk, gd_mid, gd_hi, gd_top = rc("yellow", 1), rc("yellow", 3), rc("yellow", 4), rc("yellow", 5)
    gl_dk, gl_mid = rc("glass", 1), rc("glass", 3)
    tl_mid, tl_hi = rc("teal", 3), rc("teal", 4)

    # Gilded Mamluk crescent-and-orb brass finial spire (y=0..6, x=14..18)
    _fill(im, 15, 0, 17, 6, gd_dk)
    _set(im, 15, 0, gd_top)
    _set(im, 14, 1, gd_hi)
    _set(im, 17, 1, gd_mid)
    _fill(im, 14, 2, 18, 3, gd_top)
    _fill(im, 15, 3, 17, 5, gd_hi)
    _fill(im, 13, 5, 19, 7, cr_out)
    _fill(im, 14, 5, 18, 6, gd_mid)

    # Pointed Mamluk ogee sandstone dome with carved chevron flutes (y=6..19)
    cx, cy = 15.5, 18.8
    for y in range(6, 19):
        # Pointed profile tapers gracefully near top
        t = (y - 6) / 13.0
        half_w = 2.0 + 10.2 * (t ** 0.62)
        for x in range(3, 29):
            dist = abs(x - cx)
            if dist <= half_w:
                if dist >= half_w - 1.1 or y == 18:
                    col = cr_out
                else:
                    # Iconic Mamluk carved limestone chevron/zigzag ribs!
                    rib = (int(x - cx + 16) + (y % 2)) % 3 == 0
                    if x < 12:
                        col = cr_top if (y < 12 and not rib) else (cr_hi if not rib else cr_mid)
                    elif x < 19:
                        col = cr_hi if not rib else so_hi
                    elif x < 24:
                        col = cr_mid if not rib else so_mid
                    else:
                        col = so_mid if not rib else so_dk
                _set(im, x, y, col)

    # Crisp carved muqarnas / teal-accented transitional collar (y=18..20)
    _fill(im, 4, 18, 28, 19, cr_top)
    _fill(im, 4, 19, 28, 20, tl_mid)
    _fill(im, 4, 19, 14, 20, tl_hi)

    # Octagonal Mamluk limestone drum with 3 pointed arched clerestory windows (y=20..29)
    _fill(im, 4, 20, 28, 29, cr_out)
    _fill(im, 5, 20, 27, 29, cr_hi)
    _fill(im, 5, 20, 12, 29, cr_top)
    _fill(im, 20, 20, 27, 29, cr_mid)
    _fill(im, 24, 20, 27, 29, so_mid)

    for wx in (7, 14, 21):
        _fill(im, wx, 22, wx + 4, 27, cr_out)
        _fill(im, wx + 1, 21, wx + 3, 22, cr_out)
        _fill(im, wx + 1, 22, wx + 3, 26, gl_dk)
        _set(im, wx + 1, 23, gl_mid)
        _fill(im, wx, 26, wx + 4, 27, cr_lo)

    # Stepped grounded sandstone roof plinth & shadow (y=28..32)
    _fill(im, 3, 28, 29, 29, cr_top)
    _fill(im, 3, 29, 29, 31, cr_mid)
    _fill(im, 3, 31, 29, 32, st_mid)
    _fill(im, 4, 31, 28, 32, st_dk)
    return im


def _make_m072_prop_brass_canopy_2x1() -> Image.Image:
    """32x16 Cairo ahwa / medina striped woven fabric awning with hanging brass lanterns."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    rd_out, rd_dk, rd_mid, rd_hi = rc("red", 0), rc("red", 1), rc("red", 3), rc("red", 4)
    cr_mid, cr_hi, cr_top = rc("cream", 3), rc("cream", 5), rc("cream", 6)
    tl_dk, tl_mid, tl_hi = rc("teal", 1), rc("teal", 3), rc("teal", 4)
    gd_dk, gd_mid, gd_hi, gd_top = rc("yellow", 1), rc("yellow", 3), rc("yellow", 4), rc("yellow", 5)
    st_out = rc("steel", 0)

    # Top wall-mounted awning header bar (y=1..3, x=1..31)
    _fill(im, 1, 1, 31, 3, rd_out)
    _fill(im, 2, 1, 30, 2, gd_hi)

    # Sloped North African woven kilim-striped awning canvas (y=3..11, x=1..31)
    for y in range(3, 11):
        for x in range(1, 31):
            if x == 1 or x == 30:
                col = rd_out
            else:
                stripe = ((x - 2) // 4) % 3
                if stripe == 0:
                    col = rd_hi if y < 6 else (rd_mid if y < 9 else rd_dk)
                elif stripe == 1:
                    col = cr_top if y < 6 else (cr_hi if y < 9 else cr_mid)
                else:
                    col = tl_hi if y < 6 else (tl_mid if y < 9 else tl_dk)
            _set(im, x, y, col)

    # Gold geometric diamond weave trim line along front valance (y=10..12)
    _fill(im, 1, 10, 31, 11, rd_out)
    _fill(im, 1, 11, 31, 13, rd_dk)
    for x in range(2, 30, 2):
        _set(im, x, 11, gd_top if (x // 2) % 2 == 0 else cr_top)
        _set(im, x + 1, 12, gd_mid if (x // 2) % 2 == 0 else rd_out)

    # Twin glowing hanging brass drop-lanterns suspended cleanly from valance (x=5..8, x=24..27)
    for lx in (5, 24):
        _fill(im, lx, 12, lx + 3, 16, st_out)
        _set(im, lx + 1, 13, gd_top)
        _set(im, lx + 1, 14, gd_hi)
        _set(im, lx + 1, 15, gd_dk)

    # Central tasseled fringe scallop connecting cleanly along y=13
    for fx in range(9, 24, 3):
        _set(im, fx, 13, gd_hi)
        _set(im, fx + 1, 13, rd_out)
    return im


def build_bespoke_parts() -> list[str]:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    parts: dict[str, Image.Image] = {
        "m072_win_mashrabiya_bay_2x1": _make_m072_win_mashrabiya_bay_2x1(),
        "m072_win_fez_zellige_2x1": _make_m072_win_fez_zellige_2x1(),
        "m072_sign_souq_lantern_2x1": _make_m072_sign_souq_lantern_2x1(),
        "m072_prop_spice_baskets_2x1": _make_m072_prop_spice_baskets_2x1(),
        "m072_crown_mamluk_dome_2x2": _make_m072_crown_mamluk_dome_2x2(),
        "m072_prop_brass_canopy_2x1": _make_m072_prop_brass_canopy_2x1(),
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
# 20 Distinct Cairo, Alexandria & Fez Medina Bazaars, Shops, Cafes & Flats
# ---------------------------------------------------------------------------

def build_20_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = [
        # 1. Cairo Arched Spice & Perfume Souq Shop (7x6)
        {
            "id": "m072_cairo_spice_souq",
            "nameKo": "카이로 아치 향신료·향수 수크 상점",
            "nameEn": "Cairo Arched Spice & Perfume Souq Shop",
            "category": "commercial",
            "style": "af-cairo-souq",
            "interior": "shop",
            "width": 7,
            "height": 6,
            "tags": ["cairo", "egypt", "souq", "spice", "perfume", "bazaar", "카이로", "수크", "향신료", "향수", "상점"],
            "doorEvents": [{"x": 2, "y": 5, "w": 2, "h": 1}],
            "stamps": [
                flat_deck("af_deck_ochre", 0, 0, 7, 2),
                st("af_prop_crenel_2x1", 0, 0),
                st("af_prop_crenel_2x1", 5, 0),
                st("af_prop_sat_dish", 3, 0),
                *wall_block("gl_wall_sandstone", 0, 2, 6, 7),
                st("m072_win_mashrabiya_bay_2x1", 1, 2),
                st("m072_win_fez_zellige_2x1", 4, 2),
                st("m072_sign_souq_lantern_2x1", 2, 3),
                st("m072_prop_brass_canopy_2x1", 2, 4),
                st("af_awning_yellow_2x1", 4, 4),
                st("m072_prop_spice_baskets_2x1", 0, 5),
                st("gl_door_souq_2x1", 2, 5),
                st("m072_prop_spice_baskets_2x1", 5, 5),
            ],
        },

        # 2. Fez Blue-Tile Pottery Workshop (8x6)
        {
            "id": "m072_fez_pottery_workshop",
            "nameKo": "페스 청자 타일 도자기 공방",
            "nameEn": "Fez Blue-Tile Pottery Workshop",
            "category": "commercial",
            "style": "af-fez-medina",
            "interior": "workshop",
            "width": 8,
            "height": 6,
            "tags": ["fez", "morocco", "pottery", "zellige", "ceramic", "workshop", "페스", "모로코", "도자기", "공방", "타일"],
            "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
            "stamps": [
                # Left main whitewashed Fez workshop (x=0..4, y=0..5)
                flat_deck("af_deck_white", 0, 0, 5, 2),
                st("af_prop_crenel_2x1", 0, 0),
                st("af_prop_water_tank", 3, 0),
                *wall_block("af_wall_white", 0, 2, 5, 5, bottom_gf=False),
                wall_span("af_wall_bokaap_teal", 0, 5, 5, gf=True),
                # Right stepped terracotta kiln wing (x=5..7, y=1..5)
                *sloped_roof("af_roof_terra", 5, 1, 3, rows=2),
                *wall_block("af_wall_white", 5, 3, 6, 3),
                # Zellige tile windows, souq sign & pottery display
                st("m072_win_fez_zellige_2x1", 1, 2),
                st("af_win_arch_maghreb", 3, 2),
                st("m072_sign_souq_lantern_2x1", 1, 3),
                st("af_win_louver", 6, 3),
                st("af_awning_teal_2x1", 1, 4),
                st("af_door_carved_2x1", 1, 5),
                st("af_win_shop_2x1", 5, 5),
            ],
        },

        # 3. Alexandria Mediterranean-Maghreb Corner Apartment (9x8)
        {
            "id": "m072_alexandria_corner_apt",
            "nameKo": "알렉산드리아 지중해·마그레브 코너 아파트",
            "nameEn": "Alexandria Mediterranean-Maghreb Corner Apartment",
            "category": "residential",
            "style": "af-alexandria-med",
            "interior": "apartment",
            "width": 9,
            "height": 8,
            "tags": ["alexandria", "egypt", "mediterranean", "maghreb", "corner", "apartment", "알렉산드리아", "아파트", "지중해"],
            "doorEvents": [
                {"x": 1, "y": 7, "w": 2, "h": 1},
                {"x": 5, "y": 7, "w": 2, "h": 1},
            ],
            "stamps": [
                # Left corner sloped terracotta turret wing (x=0..3, y=0..7)
                *sloped_roof("af_roof_terra", 0, 0, 4, rows=2),
                *wall_block("gl_wall_civic_white", 0, 2, 8, 4),
                # Right flat-terrace Maghreb sun wing (x=4..8, y=1..7)
                flat_deck("af_deck_white", 4, 1, 5, 2),
                st("af_prop_sat_dish", 5, 1),
                st("af_prop_hvac", 7, 1),
                *wall_block("gl_wall_sandstone", 4, 3, 8, 5),
                # Upper shuttered balconies & mashrabiya bay
                st("af_win_louver", 1, 2),
                st("af_win_louver", 2, 2),
                st("m072_win_mashrabiya_bay_2x1", 5, 3),
                st("af_win_louver", 7, 3),
                st("af_win_arch_maghreb", 1, 4),
                st("af_win_arch_maghreb", 2, 4),
                st("af_win_casement_lit", 5, 5),
                st("af_win_casement_lit", 7, 5),
                # Street-level corner cafe awnings & twin entrances
                st("gl_awning_blue_2x1", 1, 6),
                st("m072_prop_brass_canopy_2x1", 5, 6),
                st("af_door_carved_2x1", 1, 7),
                st("af_door_glass_2x1", 5, 7),
                st("af_win_casement_lit", 7, 7),
            ],
        },

        # 4. Brass-Lantern Artisan Shop (6x6)
        {
            "id": "m072_brass_lantern_shop",
            "nameKo": "황동 랜턴 장인 공방 상점",
            "nameEn": "Brass-Lantern Artisan Shop",
            "category": "commercial",
            "style": "af-cairo-artisan",
            "interior": "shop",
            "width": 6,
            "height": 6,
            "tags": ["cairo", "lantern", "brass", "fanous", "artisan", "khan-el-khalili", "황동", "랜턴", "장인", "상점"],
            "doorEvents": [{"x": 2, "y": 5, "w": 2, "h": 1}],
            "stamps": [
                flat_deck("af_deck_ochre", 0, 0, 6, 2),
                st("af_prop_crenel_2x1", 0, 0),
                st("af_prop_water_tank", 4, 0),
                *wall_block("af_wall_adobe", 0, 2, 6, 6),
                st("m072_win_mashrabiya_bay_2x1", 2, 2),
                st("gl_win_mashrabiya", 0, 2),
                st("gl_win_mashrabiya", 5, 2),
                st("m072_sign_souq_lantern_2x1", 2, 3),
                st("m072_prop_brass_canopy_2x1", 2, 4),
                st("gl_door_souq_2x1", 2, 5),
                st("af_win_arch_maghreb", 0, 5),
                st("af_win_arch_maghreb", 4, 5),
            ],
        },

        # 5. Traditional Ahwa Coffeehouse (8x6)
        {
            "id": "m072_ahwa_coffeehouse",
            "nameKo": "전통 아화 커피하우스·찻집",
            "nameEn": "Traditional Ahwa Coffeehouse",
            "category": "commercial",
            "style": "af-cairo-ahwa",
            "interior": "cafe",
            "width": 8,
            "height": 6,
            "tags": ["cairo", "ahwa", "coffeehouse", "tea", "cafe", "medina", "아화", "커피하우스", "찻집", "카페"],
            "doorEvents": [{"x": 2, "y": 5, "w": 2, "h": 1}],
            "stamps": [
                # Main 2-story sandstone ahwa house (x=0..5, y=0..5)
                flat_deck("gl_deck_sand", 0, 0, 6, 2),
                st("af_prop_crenel_2x1", 2, 0),
                st("af_prop_sat_dish", 0, 0),
                *wall_block("gl_wall_sandstone", 0, 2, 6, 6),
                # Attached lower shaded tea-patio annex (x=6..7, y=2..5)
                flat_deck("af_deck_ochre", 6, 2, 2, 2),
                *wall_block("af_wall_bokaap_orange", 6, 4, 6, 2),
                # Mashrabiya upper lounge & glowing brass canopies
                st("af_win_arch_maghreb", 1, 2),
                st("m072_win_mashrabiya_bay_2x1", 2, 2),
                st("af_win_arch_maghreb", 4, 2),
                st("m072_sign_souq_lantern_2x1", 2, 3),
                st("m072_prop_brass_canopy_2x1", 2, 4),
                st("af_awning_red_2x1", 4, 4),
                st("af_awning_yellow_2x1", 6, 4),
                st("gl_door_souq_2x1", 2, 5),
                st("af_win_shop_2x1", 4, 5),
                st("af_win_casement_lit", 6, 5),
            ],
        },

        # 6. Leather & Rug Bazaar Building (9x7)
        {
            "id": "m072_leather_rug_bazaar",
            "nameKo": "페스 가죽·카펫 바자르 상가",
            "nameEn": "Leather & Rug Bazaar Building",
            "category": "commercial",
            "style": "af-fez-souq",
            "interior": "shop",
            "width": 9,
            "height": 7,
            "tags": ["fez", "morocco", "leather", "rug", "carpet", "bazaar", "souq", "가죽", "카펫", "바자르", "시장"],
            "doorEvents": [{"x": 2, "y": 6, "w": 2, "h": 1}],
            "stamps": [
                # Main terracotta-ochre tannery & carpet showroom (x=0..5, y=0..6)
                flat_deck("gl_deck_sand", 0, 0, 6, 2),
                st("af_prop_crenel_2x1", 0, 0),
                st("af_prop_solar_2x1", 3, 0),
                *wall_block("af_wall_bokaap_orange", 0, 2, 6, 6, bottom_gf=False),
                wall_span("af_wall_adobe", 0, 6, 6, gf=True),
                # Right stepped merchant drying terrace wing (x=6..8, y=1..6)
                flat_deck("af_deck_ochre", 6, 1, 3, 2),
                st("af_prop_water_tank", 7, 1),
                *wall_block("af_wall_adobe", 6, 3, 7, 3),
                # Ornate Fez zellige gallery & vibrant bazaar awnings
                st("m072_win_fez_zellige_2x1", 1, 2),
                st("m072_win_fez_zellige_2x1", 3, 2),
                st("af_win_arch_maghreb", 7, 3),
                st("m072_sign_souq_lantern_2x1", 2, 4),
                st("af_win_louver", 7, 4),
                st("af_awning_red_2x1", 2, 5),
                st("af_awning_yellow_2x1", 4, 5),
                st("m072_prop_brass_canopy_2x1", 6, 5),
                st("m072_prop_spice_baskets_2x1", 0, 6),
                st("af_door_carved_2x1", 2, 6),
                st("af_win_shop_2x1", 4, 6),
                st("af_win_arch_maghreb", 7, 6),
            ],
        },

        # 7. Brick-and-Limestone Cairo Walkup Apartment (8x9)
        {
            "id": "m072_cairo_walkup_apt",
            "nameKo": "카이로 벽돌·석회암 워크업 아파트",
            "nameEn": "Brick-and-Limestone Cairo Walkup Apartment",
            "category": "residential",
            "style": "af-cairo-walkup",
            "interior": "apartment",
            "width": 8,
            "height": 9,
            "tags": ["cairo", "egypt", "walkup", "apartment", "limestone", "residential", "카이로", "아파트", "연립주택"],
            "doorEvents": [
                {"x": 1, "y": 8, "w": 1, "h": 1},
                {"x": 4, "y": 8, "w": 2, "h": 1},
            ],
            "stamps": [
                flat_deck("af_deck_conc", 0, 0, 8, 2),
                st("af_prop_water_tank", 1, 0),
                st("af_prop_sat_dish", 3, 0),
                st("af_prop_antenna", 5, 0),
                st("af_prop_hvac", 6, 0),
                # Upper weathered concrete/brick residential stories (y=2..6)
                *wall_block("af_wall_conc", 0, 2, 7, 8, bottom_gf=False),
                # Limestone ground-level podium (y=7..8)
                *wall_block("gl_wall_sandstone", 0, 7, 9, 8),
                # Multi-story Cairo shutters, breeze blocks & mashrabiya bay
                st("af_win_louver", 1, 2),
                st("af_win_breeze", 3, 2),
                st("af_win_breeze", 4, 2),
                st("af_win_louver", 6, 2),
                st("af_win_casement_lit", 1, 4),
                st("m072_win_mashrabiya_bay_2x1", 3, 4),
                st("af_win_casement", 6, 4),
                st("af_win_louver", 1, 6),
                st("af_win_casement_lit", 3, 6),
                st("af_win_casement_lit", 4, 6),
                st("af_win_louver", 6, 6),
                # Street-level arched residential door + rolling shopfront shutter
                st("af_awning_teal_2x1", 4, 7),
                st("af_door_arch_1x1", 1, 8),
                st("af_door_shutter_2x1", 4, 8),
                st("af_win_casement_lit", 6, 8),
            ],
        },

        # 8. Historic Corner Bookshop & Calligraphy House (7x7)
        {
            "id": "m072_corner_bookshop_calligraphy",
            "nameKo": "고서점·아랍 서예 공방 코너 하우스",
            "nameEn": "Historic Corner Bookshop & Calligraphy House",
            "category": "cultural",
            "style": "af-cairo-historic",
            "interior": "bookstore",
            "width": 7,
            "height": 7,
            "tags": ["cairo", "fez", "bookshop", "calligraphy", "historic", "manuscript", "고서점", "서예", "책방", "문화"],
            "doorEvents": [{"x": 2, "y": 6, "w": 2, "h": 1}],
            "stamps": [
                flat_deck("gl_deck_sand", 0, 0, 7, 2),
                st("af_prop_dome_2x2", 2, 0),
                st("af_prop_crenel_2x1", 5, 0),
                *wall_block("gl_wall_civic_white", 0, 2, 7, 7),
                st("gl_win_mashrabiya", 1, 2),
                st("m072_win_fez_zellige_2x1", 2, 2),
                st("gl_win_mashrabiya", 5, 2),
                st("af_win_arch_maghreb", 1, 4),
                st("m072_sign_souq_lantern_2x1", 2, 4),
                st("af_win_arch_maghreb", 5, 4),
                st("af_awning_teal_2x1", 2, 5),
                st("af_door_carved_2x1", 2, 6),
                st("af_win_shop_2x1", 4, 6),
            ],
        },

        # 9. Rooftop-Antenna Cairo Residential Block (10x10)
        {
            "id": "m072_cairo_antenna_block",
            "nameKo": "옥상 안테나 카이로 주거 블록",
            "nameEn": "Rooftop-Antenna Cairo Residential Block",
            "category": "residential",
            "style": "af-cairo-modern",
            "interior": "apartment",
            "width": 10,
            "height": 10,
            "tags": ["cairo", "egypt", "apartment", "antenna", "satellite", "residential", "카이로", "주거블록", "아파트", "안테나"],
            "doorEvents": [
                {"x": 1, "y": 9, "w": 2, "h": 1},
                {"x": 7, "y": 9, "w": 2, "h": 1},
            ],
            "stamps": [
                # Left taller Cairo slab (x=0..5, y=0..9)
                flat_deck("af_deck_conc", 0, 0, 6, 2),
                st("gl_prop_penthouse_2x2", 1, 0),
                st("af_prop_antenna", 3, 0),
                st("af_prop_sat_dish", 4, 0),
                *wall_block("gl_wall_sandstone", 0, 2, 10, 6),
                # Right stepped wing (x=6..9, y=1..9)
                flat_deck("gl_deck_conc", 6, 1, 4, 2),
                st("af_prop_water_tank", 6, 1),
                st("af_prop_hvac", 7, 1),
                st("gl_prop_antenna", 8, 1),
                *wall_block("af_wall_adobe", 6, 3, 10, 4),
                # Dense Cairo residential balconies, louvers & breeze blocks
                st("af_win_louver", 1, 2),
                st("af_win_breeze", 2, 2),
                st("af_win_breeze", 3, 2),
                st("af_win_louver", 4, 2),
                st("af_win_casement_lit", 7, 3),
                st("af_win_louver", 8, 3),
                st("m072_win_mashrabiya_bay_2x1", 1, 4),
                st("af_win_casement_lit", 4, 4),
                st("af_win_breeze", 7, 5),
                st("af_win_casement", 8, 5),
                st("af_win_louver", 1, 6),
                st("af_win_casement_lit", 3, 6),
                st("af_win_louver", 4, 6),
                st("af_win_casement_lit", 7, 7),
                st("af_win_casement", 8, 7),
                # Ground-floor shops & twin Cairo lobby portals
                st("af_awning_yellow_2x1", 1, 8),
                st("af_awning_red_2x1", 4, 8),
                st("gl_awning_teal_2x1", 7, 8),
                st("gl_door_souq_2x1", 1, 9),
                st("af_win_shop_2x1", 4, 9),
                st("af_door_shutter_2x1", 7, 9),
            ],
        },

        # 10. Falafel & Koshary Street Eatery (6x5)
        {
            "id": "m072_falafel_koshary_eatery",
            "nameKo": "팔라펠·코샤리 길거리 식당",
            "nameEn": "Falafel & Koshary Street Eatery",
            "category": "commercial",
            "style": "af-cairo-streetfood",
            "interior": "restaurant",
            "width": 6,
            "height": 5,
            "tags": ["cairo", "egypt", "falafel", "koshary", "eatery", "streetfood", "팔라펠", "코샤리", "식당", "길거리음식"],
            "doorEvents": [{"x": 1, "y": 4, "w": 2, "h": 1}],
            "stamps": [
                flat_deck("af_deck_ochre", 0, 0, 6, 2),
                st("af_prop_hvac", 1, 0),
                st("af_prop_sat_dish", 4, 0),
                wall_span("af_wall_white", 0, 2, 6, gf=False),
                wall_span("af_wall_bokaap_teal", 0, 3, 6, gf=False),
                wall_span("af_wall_bokaap_teal", 0, 4, 6, gf=True),
                st("af_sign_market_2x1", 2, 2),
                st("af_win_casement_lit", 0, 2),
                st("af_win_casement_lit", 5, 2),
                st("af_awning_yellow_2x1", 1, 3),
                st("af_awning_red_2x1", 3, 3),
                st("af_door_shutter_2x1", 1, 4),
                st("af_win_shop_2x1", 3, 4),
            ],
        },

        # 11. Domed Community Prayer & Study Hall (10x8)
        {
            "id": "m072_domed_prayer_study_hall",
            "nameKo": "돔 지붕 커뮤니티 기도·학당 홀",
            "nameEn": "Domed Community Prayer & Study Hall",
            "category": "cultural",
            "style": "af-cairo-mamluk",
            "interior": "library",
            "width": 10,
            "height": 8,
            "tags": ["cairo", "mamluk", "dome", "prayer", "study", "madrasa", "zawiya", "돔", "학당", "기도실", "문화"],
            "doorEvents": [{"x": 4, "y": 7, "w": 2, "h": 1}],
            "stamps": [
                # Central symmetric Mamluk domed pavilion (x=2..7, y=0..7)
                flat_deck("gl_deck_sand", 2, 0, 6, 2),
                st("af_prop_crenel_2x1", 2, 0),
                st("m072_crown_mamluk_dome_2x2", 4, 0),
                st("af_prop_crenel_2x1", 6, 0),
                *wall_block("gl_wall_sandstone", 2, 2, 8, 6),
                # Flanking lower arched study wings (x=0..1 and x=8..9, y=2..7)
                flat_deck("af_deck_ochre", 0, 2, 2, 2),
                *wall_block("gl_wall_sandstone", 0, 4, 8, 2),
                flat_deck("af_deck_ochre", 8, 2, 2, 2),
                *wall_block("gl_wall_sandstone", 8, 4, 8, 2),
                # Symmetric clerestory & zellige arches
                st("gl_win_arched", 3, 2),
                st("gl_win_arched", 6, 2),
                st("m072_win_fez_zellige_2x1", 4, 3),
                st("af_win_arch_maghreb", 0, 4),
                st("af_win_arch_maghreb", 9, 4),
                st("gl_win_mashrabiya", 2, 5),
                st("gl_win_mashrabiya", 7, 5),
                st("m072_sign_souq_lantern_2x1", 4, 5),
                st("af_win_arch_maghreb", 0, 6),
                st("af_win_arch_maghreb", 9, 6),
                # Grand carved portal centered flush on bottom row
                st("gl_door_souq_2x1", 4, 7),
                st("gl_win_arched", 2, 7),
                st("gl_win_arched", 7, 7),
            ],
        },

        # 12. Zellige Mosaic Gallery (8x7)
        {
            "id": "m072_zellige_mosaic_gallery",
            "nameKo": "젤리지 모자이크 공예 갤러리",
            "nameEn": "Zellige Mosaic Gallery",
            "category": "cultural",
            "style": "af-fez-zellige",
            "interior": "gallery",
            "width": 8,
            "height": 7,
            "tags": ["fez", "morocco", "zellige", "mosaic", "gallery", "art", "젤리지", "모자이크", "갤러리", "전시관"],
            "doorEvents": [{"x": 3, "y": 6, "w": 2, "h": 1}],
            "stamps": [
                flat_deck("af_deck_white", 0, 0, 8, 2),
                st("af_prop_crenel_2x1", 0, 0),
                st("gl_prop_skylight_2x1", 3, 0),
                st("af_prop_crenel_2x1", 6, 0),
                *wall_block("af_wall_white", 0, 2, 7, 8),
                # Twin showcase Fez cobalt-blue zellige arches
                st("m072_win_fez_zellige_2x1", 1, 2),
                st("m072_win_fez_zellige_2x1", 5, 2),
                st("af_win_arch_maghreb", 1, 4),
                st("m072_sign_souq_lantern_2x1", 3, 4),
                st("af_win_arch_maghreb", 6, 4),
                st("af_awning_teal_2x1", 3, 5),
                st("af_win_shop_2x1", 1, 6),
                st("af_door_carved_2x1", 3, 6),
                st("af_win_shop_2x1", 5, 6),
            ],
        },

        # 13. Brass-Teapot & Tea Merchant Building (7x7)
        {
            "id": "m072_tea_merchant_house",
            "nameKo": "황동 주전자·민트티 상인관",
            "nameEn": "Brass-Teapot & Tea Merchant Building",
            "category": "commercial",
            "style": "af-maghreb-merchant",
            "interior": "shop",
            "width": 7,
            "height": 7,
            "tags": ["fez", "cairo", "tea", "teapot", "brass", "merchant", "mint-tea", "차", "황동주전자", "상인관"],
            "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}],
            "stamps": [
                # Left terracotta-roofed merchant wing (x=0..3, y=0..6)
                *sloped_roof("af_roof_terra", 0, 0, 4, rows=2),
                *wall_block("af_wall_adobe", 0, 2, 6, 4, bottom_gf=False),
                wall_span("gl_wall_sandstone", 0, 6, 4, gf=True),
                # Right flat ochre sun terrace (x=4..6, y=1..6)
                flat_deck("af_deck_ochre", 4, 1, 3, 2),
                st("af_prop_water_tank", 5, 1),
                *wall_block("gl_wall_sandstone", 4, 3, 7, 3),
                # Mashrabiya bay, tea canopy & spice/tea leaf baskets
                st("m072_win_mashrabiya_bay_2x1", 1, 2),
                st("af_win_arch_maghreb", 5, 3),
                st("m072_sign_souq_lantern_2x1", 1, 4),
                st("af_win_louver", 5, 4),
                st("m072_prop_brass_canopy_2x1", 1, 5),
                st("af_awning_yellow_2x1", 4, 5),
                st("gl_door_souq_2x1", 1, 6),
                st("m072_prop_spice_baskets_2x1", 4, 6),
            ],
        },

        # 14. Narrow Medina Fabric Shop (5x6)
        {
            "id": "m072_narrow_fabric_shop",
            "nameKo": "좁은 골목 메디나 직물 상점",
            "nameEn": "Narrow Medina Fabric Shop",
            "category": "commercial",
            "style": "af-fez-narrow",
            "interior": "shop",
            "width": 5,
            "height": 6,
            "tags": ["fez", "medina", "fabric", "silk", "textile", "narrow", "alley", "직물", "비단", "골목상점"],
            "doorEvents": [{"x": 2, "y": 5, "w": 1, "h": 1}],
            "stamps": [
                flat_deck("af_deck_white", 0, 0, 5, 2),
                st("af_prop_crenel_2x1", 0, 0),
                st("af_prop_sat_dish", 3, 0),
                *wall_block("af_wall_bokaap_teal", 0, 2, 5, 5, bottom_gf=False),
                wall_span("af_wall_white", 0, 5, 5, gf=True),
                st("af_win_arch_maghreb", 1, 2),
                st("af_win_arch_maghreb", 3, 2),
                st("m072_sign_souq_lantern_2x1", 1, 3),
                st("m072_prop_brass_canopy_2x1", 1, 4),
                st("af_door_arch_1x1", 2, 5),
                st("af_win_casement_lit", 0, 5),
                st("af_win_casement_lit", 4, 5),
            ],
        },

        # 15. Alexandria Seafront Colonial Cafe (10x7)
        {
            "id": "m072_alexandria_colonial_cafe",
            "nameKo": "알렉산드리아 해안 콜로니얼 카페",
            "nameEn": "Alexandria Seafront Colonial Cafe",
            "category": "commercial",
            "style": "af-alexandria-colonial",
            "interior": "cafe",
            "width": 10,
            "height": 7,
            "tags": ["alexandria", "egypt", "corniche", "seafront", "colonial", "cafe", "알렉산드리아", "해안카페", "콜로니얼"],
            "doorEvents": [{"x": 4, "y": 6, "w": 2, "h": 1}],
            "stamps": [
                # Central Belle-Époque terracotta-roofed cafe pavilion (x=2..7, y=0..6)
                *sloped_roof("af_roof_terra", 2, 0, 6, rows=2),
                *wall_block("gl_wall_civic_white", 2, 2, 5, 6, bottom_gf=False),
                # Twin whitewashed Corniche veranda wings (x=0..1 and x=8..9, y=1..6)
                flat_deck("af_deck_white", 0, 1, 2, 2),
                *wall_block("gl_wall_civic_white", 0, 3, 5, 2, bottom_gf=False),
                flat_deck("af_deck_white", 8, 1, 2, 2),
                *wall_block("gl_wall_civic_white", 8, 3, 5, 2, bottom_gf=False),
                # Full-width unified Corniche colonial promenade ground arcade (y=5..6)
                *wall_block("gl_wall_civic_white", 0, 5, 7, 10),
                # Arched seafront windows & shaded promenade awnings
                st("gl_win_arched", 3, 2),
                st("gl_win_arched", 4, 2),
                st("gl_win_arched", 5, 2),
                st("gl_win_arched", 6, 2),
                st("af_win_louver", 0, 3),
                st("af_win_louver", 9, 3),
                st("m072_sign_souq_lantern_2x1", 4, 4),
                st("af_win_casement_lit", 2, 4),
                st("af_win_casement_lit", 7, 4),
                st("gl_awning_blue_2x1", 1, 5),
                st("m072_prop_brass_canopy_2x1", 4, 5),
                st("gl_awning_blue_2x1", 7, 5),
                st("af_win_shop_2x1", 1, 6),
                st("af_door_glass_2x1", 4, 6),
                st("af_win_shop_2x1", 7, 6),
            ],
        },

        # 16. Corner Bakery & Pastry Shop (7x6)
        {
            "id": "m072_medina_bakery_pastry",
            "nameKo": "메디나 코너 베이커리·페이스트리",
            "nameEn": "Corner Bakery & Pastry Shop",
            "category": "commercial",
            "style": "af-cairo-bakery",
            "interior": "bakery",
            "width": 7,
            "height": 6,
            "tags": ["cairo", "bakery", "pastry", "baklava", "flatbread", "corner", "베이커리", "빵집", "바클라바"],
            "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
            "stamps": [
                # Left terracotta-roofed pastry shop (x=0..4, y=0..5)
                *sloped_roof("af_roof_terra", 0, 0, 5, rows=2),
                *wall_block("af_wall_bokaap_orange", 0, 2, 5, 5, bottom_gf=False),
                wall_span("gl_wall_sandstone", 0, 5, 5, gf=True),
                # Right flat oven-exhaust terrace wing (x=5..6, y=1..5)
                flat_deck("af_deck_ochre", 5, 1, 2, 2),
                st("af_prop_hvac", 5, 1),
                *wall_block("gl_wall_sandstone", 5, 3, 6, 2),
                # Warm glowing bakery windows, sign & red striped awning
                st("af_win_casement_lit", 1, 2),
                st("af_win_casement_lit", 3, 2),
                st("m072_sign_souq_lantern_2x1", 1, 3),
                st("af_win_arch_maghreb", 5, 3),
                st("af_awning_red_2x1", 1, 4),
                st("af_awning_yellow_2x1", 5, 4),
                st("af_door_glass_2x1", 1, 5),
                st("af_win_arch_maghreb", 3, 5),
                st("af_win_shop_2x1", 5, 5),
            ],
        },

        # 17. Old-Quarter Apothecary (6x7)
        {
            "id": "m072_old_quarter_apothecary",
            "nameKo": "구시가지 약초·향유 약방",
            "nameEn": "Old-Quarter Apothecary",
            "category": "commercial",
            "style": "af-medina-apothecary",
            "interior": "pharmacy",
            "width": 6,
            "height": 7,
            "tags": ["cairo", "fez", "apothecary", "herbalist", "perfume", "pharmacy", "약방", "약초", "향유", "구시가지"],
            "doorEvents": [{"x": 2, "y": 6, "w": 2, "h": 1}],
            "stamps": [
                flat_deck("af_deck_ochre", 0, 0, 6, 2),
                st("af_prop_dome_2x2", 2, 0),
                *wall_block("gl_wall_sandstone", 0, 2, 6, 6, bottom_gf=False),
                wall_span("af_wall_bokaap_teal", 0, 6, 6, gf=True),
                st("gl_win_mashrabiya", 1, 2),
                st("gl_win_mashrabiya", 4, 2),
                st("m072_win_mashrabiya_bay_2x1", 2, 3),
                st("m072_sign_souq_lantern_2x1", 2, 4),
                st("af_awning_teal_2x1", 2, 5),
                st("m072_prop_spice_baskets_2x1", 0, 6),
                st("af_door_carved_2x1", 2, 6),
                st("m072_prop_spice_baskets_2x1", 4, 6),
            ],
        },

        # 18. Twin-Arch Bazaar Arcade Row (11x7)
        {
            "id": "m072_twin_arch_bazaar_row",
            "nameKo": "쌍아치 바자르 아케이드 상가열",
            "nameEn": "Twin-Arch Bazaar Arcade Row",
            "category": "commercial",
            "style": "af-cairo-arcade",
            "interior": "market",
            "width": 11,
            "height": 7,
            "tags": ["cairo", "fez", "bazaar", "arcade", "souq", "twin-arch", "market", "아케이드", "바자르", "상가열"],
            "doorEvents": [
                {"x": 1, "y": 6, "w": 2, "h": 1},
                {"x": 7, "y": 6, "w": 2, "h": 1},
            ],
            "stamps": [
                # Left ochre sandstone bazaar bay (x=0..5, y=0..6)
                flat_deck("af_deck_ochre", 0, 0, 6, 2),
                st("af_prop_crenel_2x1", 0, 0),
                st("af_prop_solar_2x1", 3, 0),
                *wall_block("gl_wall_sandstone", 0, 2, 7, 6),
                # Right stepped whitewashed Fez bazaar bay (x=6..10, y=1..6)
                flat_deck("af_deck_white", 6, 1, 5, 2),
                st("af_prop_water_tank", 7, 1),
                st("af_prop_sat_dish", 9, 1),
                *wall_block("af_wall_white", 6, 3, 7, 5),
                # Rich alternating mashrabiya & zellige upper facades
                st("m072_win_mashrabiya_bay_2x1", 1, 2),
                st("af_win_arch_maghreb", 4, 2),
                st("m072_win_fez_zellige_2x1", 7, 3),
                st("m072_sign_souq_lantern_2x1", 1, 4),
                st("af_win_casement_lit", 4, 4),
                st("af_sign_market_2x1", 7, 4),
                # Continuous shaded bazaar awnings & twin souq arch entrances
                st("m072_prop_brass_canopy_2x1", 1, 5),
                st("af_awning_yellow_2x1", 4, 5),
                st("af_awning_teal_2x1", 7, 5),
                st("gl_door_souq_2x1", 1, 6),
                st("m072_prop_spice_baskets_2x1", 4, 6),
                st("gl_door_souq_2x1", 7, 6),
                st("af_win_arch_maghreb", 9, 6),
            ],
        },

        # 19. Historic Nile-Side Boutique Hotel (12x9)
        {
            "id": "m072_nile_boutique_hotel",
            "nameKo": "나일강변 역사 부티크 호텔",
            "nameEn": "Historic Nile-Side Boutique Hotel",
            "category": "commercial",
            "style": "af-cairo-hotel",
            "interior": "hotel",
            "width": 12,
            "height": 9,
            "tags": ["cairo", "nile", "zamalek", "hotel", "boutique", "riad", "heritage", "나일강", "부티크호텔", "호텔"],
            "doorEvents": [
                {"x": 3, "y": 8, "w": 2, "h": 1},
                {"x": 7, "y": 8, "w": 2, "h": 1},
            ],
            "stamps": [
                # Twin side terracotta-roofed belvedere towers (x=0..2 and x=9..11, y=0..8)
                *sloped_roof("af_roof_terra", 0, 0, 3, rows=2),
                *wall_block("gl_wall_civic_white", 0, 2, 7, 3, bottom_gf=False),
                *sloped_roof("af_roof_terra", 9, 0, 3, rows=2),
                *wall_block("gl_wall_civic_white", 9, 2, 7, 3, bottom_gf=False),
                # Recessed central whitewashed terrace deck crowned with Mamluk dome (x=3..8, y=1..8)
                flat_deck("af_deck_white", 3, 1, 6, 2),
                st("m072_crown_mamluk_dome_2x2", 5, 1),
                st("af_prop_crenel_2x1", 3, 1),
                st("af_prop_crenel_2x1", 7, 1),
                *wall_block("gl_wall_sandstone", 3, 3, 7, 6, bottom_gf=False),
                # Full-width rusticated limestone ground arcade podium (y=7..8)
                *wall_block("gl_wall_sandstone", 0, 7, 9, 12),
                # Upper suite loggias, mashrabiya bays & zellige windows
                st("af_win_louver", 1, 2),
                st("af_win_louver", 10, 2),
                st("m072_win_fez_zellige_2x1", 3, 3),
                st("m072_win_fez_zellige_2x1", 7, 3),
                st("af_win_arch_maghreb", 1, 4),
                st("af_win_arch_maghreb", 10, 4),
                st("m072_win_mashrabiya_bay_2x1", 3, 5),
                st("m072_win_mashrabiya_bay_2x1", 7, 5),
                st("af_win_casement_lit", 1, 6),
                st("m072_sign_souq_lantern_2x1", 5, 6),
                st("af_win_casement_lit", 10, 6),
                # Ground-floor boutique arcade awnings & twin portals
                st("af_awning_teal_2x1", 1, 7),
                st("m072_prop_brass_canopy_2x1", 3, 7),
                st("m072_prop_brass_canopy_2x1", 7, 7),
                st("af_awning_teal_2x1", 9, 7),
                st("af_win_shop_2x1", 1, 8),
                st("gl_door_civic_2x1", 3, 8),
                st("af_win_arch_maghreb", 5, 8),
                st("af_win_arch_maghreb", 6, 8),
                st("gl_door_civic_2x1", 7, 8),
                st("af_win_shop_2x1", 9, 8),
            ],
        },

        # 20. Grand Cairo Khan-el-Khalili Bazaar Hall (13x11)
        {
            "id": "m072_khan_el_khalili_hall",
            "nameKo": "그랜드 카이로 칸 엘 칼릴리 바자르 홀",
            "nameEn": "Grand Cairo Khan-el-Khalili Bazaar Hall",
            "category": "commercial",
            "style": "af-cairo-landmark",
            "interior": "market",
            "width": 13,
            "height": 11,
            "tags": ["cairo", "khan-el-khalili", "bazaar", "souq", "hall", "landmark", "mamluk", "칸엘칼릴리", "바자르홀", "랜드마크"],
            "doorEvents": [
                {"x": 2, "y": 10, "w": 2, "h": 1},
                {"x": 6, "y": 10, "w": 1, "h": 1},
                {"x": 9, "y": 10, "w": 2, "h": 1},
            ],
            "stamps": [
                # Central monumental Mamluk twin-domed pavilion (x=3..9, y=0..10)
                flat_deck("gl_deck_sand", 3, 0, 7, 3),
                st("m072_crown_mamluk_dome_2x2", 4, 0),
                st("m072_crown_mamluk_dome_2x2", 7, 0),
                st("af_prop_crenel_2x1", 3, 2),
                st("af_prop_crenel_2x1", 8, 2),
                *wall_block("gl_wall_sandstone", 3, 3, 8, 7, bottom_gf=False),
                # Twin stepped adobe souq flank wings (x=0..2 and x=10..12, y=2..10)
                flat_deck("af_deck_ochre", 0, 2, 3, 2),
                st("af_prop_crenel_2x1", 0, 2),
                *wall_block("af_wall_adobe", 0, 4, 8, 3, bottom_gf=False),
                flat_deck("af_deck_ochre", 10, 2, 3, 2),
                st("af_prop_crenel_2x1", 11, 2),
                *wall_block("af_wall_adobe", 10, 4, 8, 3, bottom_gf=False),
                # Full-width 13-tile carved limestone bazaar arcade base (y=8..10)
                *wall_block("gl_wall_sandstone", 0, 8, 11, 13),
                # Upper clerestory arched row on central hall (y=3..4)
                st("gl_win_arched", 4, 3),
                st("af_win_arch_maghreb", 6, 3),
                st("gl_win_arched", 8, 3),
                # Grand second-floor Fez zellige & mashrabiya galleries (y=4..7)
                st("gl_win_mashrabiya", 1, 4),
                st("gl_win_mashrabiya", 11, 4),
                st("m072_win_fez_zellige_2x1", 4, 5),
                st("m072_win_fez_zellige_2x1", 7, 5),
                st("af_win_arch_maghreb", 1, 6),
                st("af_win_arch_maghreb", 11, 6),
                st("m072_win_mashrabiya_bay_2x1", 4, 7),
                st("m072_win_mashrabiya_bay_2x1", 7, 7),
                # Illuminated Khan el-Khalili bazaar sign & festive canopies (y=8..9)
                st("m072_sign_souq_lantern_2x1", 2, 8),
                st("m072_sign_souq_lantern_2x1", 5, 8),
                st("m072_sign_souq_lantern_2x1", 9, 8),
                st("m072_prop_brass_canopy_2x1", 2, 9),
                st("af_awning_red_2x1", 5, 9),
                st("af_awning_yellow_2x1", 7, 9),
                st("m072_prop_brass_canopy_2x1", 9, 9),
                # Street-level spice displays & 3 symmetric grand souq portals (y=10)
                st("m072_prop_spice_baskets_2x1", 0, 10),
                st("gl_door_souq_2x1", 2, 10),
                st("af_win_shop_2x1", 4, 10),
                st("af_door_arch_1x1", 6, 10),
                st("af_win_shop_2x1", 7, 10),
                st("gl_door_souq_2x1", 9, 10),
                st("m072_prop_spice_baskets_2x1", 11, 10),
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
