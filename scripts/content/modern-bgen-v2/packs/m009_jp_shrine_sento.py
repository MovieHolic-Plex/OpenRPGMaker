"""Global Modern 2,000 Pack `m009_jp_shrine_sento` (Japan — Shrine, Sento, Ryokan & Cultural Halls).

Generates:
- 6 bespoke `m009_*` 16px modular parts saved to
  `tiledata/modern-city/global2000/packs/m009_jp_shrine_sento/parts/`:
  1. `m009_chimney_sento_1x2`        — Classic Tokyo Showa sento tall red-brick boiler chimney (1x2)
  2. `m009_prop_shrine_ornament_2x1` — Shinto haiden chigi/katsuogi roof crest & shimenawa rope (2x1)
  3. `m009_door_ryokan_2x1`          — Grand hot-spring ryokan & sento noren genkan entrance (2x1)
  4. `m009_door_shrine_2x1`          — Vermilion Shinto haiden / temple sanctuary offering portal (2x1)
  5. `m009_prop_onsen_sign_2x1`      — Illuminated wooden onsen/sento steam-emblem sign with lanterns (2x1)
  6. `m009_prop_pagoda_spire_2x1`    — Buddhist temple / pavilion bronze sorin spire & onigawara ridge (2x1)
- 20 distinct Japanese cultural, shrine, sento, ryokan & museum buildings (widths 6..14, heights 6..12),
  compiled with `build_modern_pack("m009_jp_shrine_sento", "m009", "jp", ...)`.

Run:
    PYTHONPATH=harness/building-gen python3 scripts/content/modern-bgen-v2/packs/m009_jp_shrine_sento.py
"""
from __future__ import annotations

from collections import deque
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

from building_gen.assemble import _expand_macro
from building_gen.modern2000_lib import (
    PACKS_ROOT,
    TRANSPARENT,
    build_modern_pack,
    rc,
    save_modern_part,
    verify_modern_part,
)

PACK_ID = "m009_jp_shrine_sento"
PACK_CODE = "m009"
REGION = "jp"
PACK_TITLE = "일본 신사·센토·료칸·문화관 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# Pixel Helpers & Strict Part Verification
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
    """Assert opaque pixels form a single 8-connected component (zero floating pixels)."""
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
    assert comps == 1, f"{pid}: expected 1 connected component, got {comps}"


# ---------------------------------------------------------------------------
# Bespoke Pack Parts (6 high-craft `m009_*` 16px modular parts)
# ---------------------------------------------------------------------------

def make_sento_chimney_1x2() -> Image.Image:
    """16x32 classic Tokyo Showa sento tall brick boiler chimney with iron hoops & grounded plinth."""
    im = Image.new("RGBA", (16, 32), TRANSPARENT)
    br_out, br_dk, br_lo, br_mid, br_hi, br_top = (
        rc("brick", 0), rc("brick", 1), rc("brick", 2), rc("brick", 3), rc("brick", 4), rc("brick", 5),
    )
    st_out, st_mid, st_hi = rc("steel", 0), rc("steel", 3), rc("steel", 5)
    co_lo, co_mid, co_hi = rc("concrete", 1), rc("concrete", 3), rc("concrete", 5)
    wh_lo, wh_hi = rc("coolwhite", 4), rc("white", 6)

    # Subtle grounded steam plume attached cleanly to top flue rim (y=0..3)
    _fill(im, 6, 0, 11, 2, wh_hi)
    _fill(im, 5, 1, 10, 3, wh_lo)
    _set(im, 7, 0, wh_hi)
    _set(im, 10, 0, wh_lo)

    # Top chimney collar & 3/4 oval soot-rimmed flue opening (y=2..6)
    _fill(im, 4, 2, 12, 6, br_out)
    _fill(im, 5, 3, 11, 5, rc("asphalt", 1))
    _fill(im, 5, 4, 11, 5, rc("asphalt", 2))
    _fill(im, 5, 5, 11, 6, br_top)
    _set(im, 5, 3, br_hi)
    _set(im, 10, 3, br_dk)

    # Upper tapered brick shaft (y=6..14, x=4..12)
    for y in range(6, 14):
        _set(im, 4, y, br_out)
        _set(im, 11, y, br_out)
        for x in range(5, 11):
            mortar = (y % 2 == 0) and ((x + (y // 2)) % 3 == 0)
            if x == 5:
                col = br_top if not mortar else br_hi
            elif x == 6:
                col = br_hi if not mortar else br_mid
            elif x in (7, 8):
                col = br_mid if not mortar else br_lo
            elif x == 9:
                col = br_lo if not mortar else br_dk
            else:
                col = br_dk
            _set(im, x, y, col)

    # Lower wider brick shaft (y=14..24, x=3..13)
    for y in range(14, 24):
        _set(im, 3, y, br_out)
        _set(im, 12, y, br_out)
        for x in range(4, 12):
            mortar = (y % 2 == 0) and ((x + (y // 2)) % 3 == 0)
            if x == 4:
                col = br_top if not mortar else br_hi
            elif x in (5, 6):
                col = br_hi if not mortar else br_mid
            elif x in (7, 8, 9):
                col = br_mid if not mortar else br_lo
            elif x == 10:
                col = br_lo if not mortar else br_dk
            else:
                col = br_dk
            _set(im, x, y, col)

    # Iron tension banding rings wrapping horizontally (y=8, 15, 21)
    for hy, x0, x1 in ((8, 4, 12), (15, 3, 13), (21, 3, 13)):
        _fill(im, x0, hy, x1, hy + 1, st_out)
        _fill(im, x0 + 1, hy, x0 + 3, hy + 1, st_hi)
        _fill(im, x0 + 3, hy, x1 - 2, hy + 1, st_mid)

    # Grounded concrete & brick boiler plinth saddle (y=24..32, x=2..14)
    _fill(im, 2, 24, 14, 32, br_out)
    _fill(im, 3, 25, 13, 27, co_hi)
    _fill(im, 3, 26, 13, 27, co_mid)
    _fill(im, 3, 27, 13, 30, br_mid)
    _fill(im, 3, 27, 6, 30, br_hi)
    _fill(im, 10, 27, 13, 30, br_dk)
    # Flush grounded mortar flashing & cast shadow edge at y=30..31
    _fill(im, 2, 30, 14, 31, co_lo)
    _fill(im, 1, 31, 15, 32, st_out)
    return im


def make_shrine_ornament_2x1() -> Image.Image:
    """32x16 Shinto haiden roof ornament: golden chigi horns, katsuogi logs & shimenawa rope."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    rd_out, rd_dk, rd_mid, rd_hi = rc("red", 0), rc("red", 1), rc("red", 3), rc("red", 4)
    yl_out, yl_lo, yl_mid, yl_hi = rc("yellow", 0), rc("yellow", 2), rc("yellow", 4), rc("yellow", 5)
    cd_lo, cd_mid, cd_hi = rc("cedar", 2), rc("cedar", 4), rc("cedar", 6)
    st_lo, st_mid, st_hi = rc("straw", 1), rc("straw", 3), rc("straw", 5)
    wh_mid, wh_hi = rc("white", 4), rc("white", 6)

    # Grounded vermilion & hinoki gable ridge saddle beam (y=9..15, x=1..31)
    _fill(im, 1, 9, 31, 15, rd_out)
    _fill(im, 2, 10, 30, 11, cd_hi)
    _fill(im, 2, 11, 30, 13, rd_mid)
    _fill(im, 2, 11, 14, 12, rd_hi)
    _fill(im, 2, 13, 30, 14, rd_dk)
    # Gold end-cap fittings on beam
    _fill(im, 2, 10, 4, 14, yl_mid)
    _fill(im, 28, 10, 30, 14, yl_lo)
    _set(im, 2, 10, yl_hi)

    # Crossed golden-bronze chigi finial horns rising left & right of center (y=1..10)
    for step in range(8):
        # Left arm going up-left from center (x=15-step//1 -> up)
        lx = 11 + step
        rx = 20 - step
        y = 1 + step
        _fill(im, lx - 1, y, lx + 2, y + 2, yl_out)
        _set(im, lx, y, yl_hi if step < 4 else yl_mid)
        _set(im, lx + 1, y + 1, yl_lo)
        _fill(im, rx - 1, y, rx + 2, y + 2, yl_out)
        _set(im, rx, y, yl_mid if step < 4 else yl_lo)
        _set(im, rx - 1, y + 1, yl_hi)

    # Central sacred sun-crest boss where chigi cross (x=14..18, y=5..9)
    _fill(im, 14, 5, 18, 9, rd_out)
    _fill(im, 15, 6, 17, 8, yl_hi)

    # Twin horizontal katsuogi golden ridge billets flanking center (x=4..9 & x=23..28, y=6..10)
    for bx in (4, 23):
        _fill(im, bx, 6, bx + 5, 10, yl_out)
        _fill(im, bx + 1, 7, bx + 4, 8, yl_hi)
        _fill(im, bx + 1, 8, bx + 4, 9, cd_mid)
        _set(im, bx + 1, 8, yl_mid)

    # Sacred braided shimenawa straw rope draped across bottom (y=12..15) + 3 white shide paper zigzags
    for x in range(5, 27):
        sag = 1 if 10 <= x <= 21 else 0
        ry = 12 + sag
        _set(im, x, ry - 1, st_lo)
        _set(im, x, ry, st_hi if (x % 2 == 0) else st_mid)
        _set(im, x, ry + 1, st_lo)
    for sx in (8, 15, 22):
        _fill(im, sx, 13, sx + 2, 15, wh_hi)
        _set(im, sx + 1, 14, wh_mid)
        _set(im, sx + 1, 15, wh_hi)
    return im


def make_ryokan_door_2x1() -> Image.Image:
    """32x16 grand Japanese hot-spring ryokan & sento wooden genkan entrance with noren curtain."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    dw_out, dw_lo, dw_mid = rc("darkwood", 0), rc("darkwood", 2), rc("darkwood", 4)
    cd_lo, cd_mid, cd_hi = rc("cedar", 2), rc("cedar", 4), rc("cedar", 6)
    kw_out, kw_mid, kw_hi = rc("kawara", 0), rc("kawara", 3), rc("kawara", 5)
    nv_out, nv_mid, nv_hi = rc("navy", 0), rc("navy", 2), rc("navy", 4)
    cr_mid, cr_hi = rc("cream", 4), rc("cream", 6)
    yl_hi, or_mid = rc("yellow", 5), rc("orange", 3)
    st_lo, st_mid, st_hi = rc("stone", 1), rc("stone", 3), rc("stone", 5)

    # Outer timber doorway frame (x=1..31, y=0..16)
    _fill(im, 1, 0, 31, 16, dw_out)

    # Projecting mini kawara tiled entrance canopy (y=0..3)
    _fill(im, 1, 0, 31, 3, kw_out)
    for x in range(2, 30):
        _set(im, x, 1, kw_hi if x % 3 == 1 else kw_mid)
        _set(im, x, 2, kw_mid if x % 3 == 1 else kw_out)
    _fill(im, 2, 3, 30, 4, cd_hi)  # hinoki lintel beam

    # Cedar side posts with warm glowing wall lanterns (x=2..5 & x=27..30)
    _fill(im, 2, 4, 5, 14, cd_mid)
    _fill(im, 27, 4, 30, 14, cd_lo)
    for lx in (2, 28):
        _fill(im, lx, 6, lx + 2, 10, dw_out)
        _set(im, lx, 7, yl_hi)
        _set(im, lx + 1, 7, or_mid)
        _set(im, lx, 8, or_mid)
        _set(im, lx + 1, 8, yl_hi)

    # Warm lit shoji sliding vestibule visible in lower opening (x=5..27, y=4..14)
    _fill(im, 5, 4, 27, 14, cr_mid)
    _fill(im, 6, 9, 26, 13, cr_hi)
    # Sliding door lattice mullions
    for mx in (5, 11, 16, 21, 26):
        _fill(im, mx, 8, mx + 1, 14, dw_mid)
    _fill(im, 5, 11, 27, 12, cd_lo)
    _fill(im, 5, 13, 27, 14, dw_lo)

    # 4-panel deep indigo noren curtain hanging across upper doorway (x=5..27, y=4..9)
    for i, px0 in enumerate((6, 11, 16, 21)):
        _fill(im, px0, 4, px0 + 4, 9, nv_mid)
        _fill(im, px0, 4, px0 + 4, 5, nv_hi)
        _fill(im, px0, 8, px0 + 4, 9, nv_out)
        # Subtle round cream crest emblem centered on each noren panel
        _set(im, px0 + 1, 6, cr_hi)
        _set(im, px0 + 2, 6, cr_hi)
        _set(im, px0 + 1, 7, cr_mid if i % 2 == 0 else rc("red", 4))

    # Flush dressed granite entrance threshold step (y=14..16)
    _fill(im, 1, 14, 31, 15, st_hi)
    _fill(im, 4, 14, 28, 15, st_mid)
    _fill(im, 1, 15, 31, 16, st_lo)
    return im


def make_shrine_door_2x1() -> Image.Image:
    """32x16 vermilion Shinto haiden / temple sanctuary entrance with bell rope & offering box."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    rd_out, rd_dk, rd_mid, rd_hi = rc("red", 0), rc("red", 1), rc("red", 3), rc("red", 4)
    dw_out, dw_lo, dw_mid = rc("darkwood", 0), rc("darkwood", 1), rc("darkwood", 3)
    cd_lo, cd_mid, cd_hi = rc("cedar", 2), rc("cedar", 4), rc("cedar", 6)
    yl_lo, yl_mid, yl_hi = rc("yellow", 2), rc("yellow", 4), rc("yellow", 5)
    wh_hi = rc("white", 6)
    st_lo, st_mid, st_hi = rc("stone", 1), rc("stone", 3), rc("stone", 5)

    # Outer sanctuary frame
    _fill(im, 1, 0, 31, 16, rd_out)

    # Heavy vermilion & gold header beam (y=0..4)
    _fill(im, 1, 0, 31, 4, rd_dk)
    _fill(im, 2, 1, 30, 3, rd_mid)
    _fill(im, 2, 1, 20, 2, rd_hi)
    _fill(im, 2, 3, 30, 4, cd_hi)

    # Twin vermilion lacquered sanctuary pillars with gold base/capital collars
    for px0 in (2, 27):
        _fill(im, px0, 4, px0 + 3, 14, rd_mid)
        _fill(im, px0, 4, px0 + 1, 14, rd_hi)
        _fill(im, px0 + 2, 4, px0 + 3, 14, rd_dk)
        _fill(im, px0, 4, px0 + 3, 5, yl_mid)
        _fill(im, px0, 13, px0 + 3, 14, yl_lo)

    # Solemn recessed sanctuary interior chamber (x=5..27, y=4..14)
    _fill(im, 5, 4, 27, 14, dw_lo)
    _fill(im, 6, 5, 26, 10, dw_out)
    # Subtle warm altar glow deep inside chamber
    _fill(im, 13, 6, 19, 9, rc("orange", 2))
    _fill(im, 14, 7, 18, 8, yl_mid)

    # Golden suzu shrine bell & braided red-and-white bell-pull rope (suzu-o) at center
    _fill(im, 14, 3, 18, 6, yl_lo)
    _fill(im, 15, 3, 17, 5, yl_hi)
    for y in range(6, 10):
        _set(im, 15, y, rd_hi if y % 2 == 0 else wh_hi)
        _set(im, 16, y, wh_hi if y % 2 == 0 else rd_mid)

    # Slatted wooden saisen-bako offering box across lower opening (x=7..25, y=10..14)
    _fill(im, 7, 10, 25, 14, dw_out)
    _fill(im, 8, 10, 24, 11, cd_hi)
    for x in range(8, 24, 2):
        _set(im, x, 11, cd_mid)
        _set(im, x + 1, 11, dw_mid)
    _fill(im, 8, 12, 24, 14, cd_lo)
    _fill(im, 9, 12, 23, 13, cd_mid)

    # Flush granite temple threshold step (y=14..16)
    _fill(im, 1, 14, 31, 15, st_hi)
    _fill(im, 3, 14, 29, 15, st_mid)
    _fill(im, 1, 15, 31, 16, st_lo)
    return im


def make_onsen_sign_2x1() -> Image.Image:
    """32x16 illuminated Japanese sento/onsen wooden signboard with steam-bowl emblem & side lanterns."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    wd_out, wd_dk, wd_mid = rc("wood", 0), rc("wood", 1), rc("wood", 3)
    cd_mid, cd_hi = rc("cedar", 3), rc("cedar", 5)
    kw_out, kw_mid, kw_hi = rc("kawara", 0), rc("kawara", 3), rc("kawara", 5)
    cr_mid, cr_hi = rc("cream", 4), rc("cream", 6)
    rd_dk, rd_mid, rd_hi = rc("red", 1), rc("red", 3), rc("red", 4)
    or_mid, yl_hi = rc("orange", 4), rc("yellow", 5)

    # Mini pitched tile rooflet header over sign (y=1..4, x=2..30)
    _fill(im, 2, 1, 30, 4, kw_out)
    for x in range(3, 29):
        _set(im, x, 2, kw_hi if x % 3 == 1 else kw_mid)
    _fill(im, 1, 3, 31, 5, wd_out)
    _fill(im, 2, 4, 30, 5, cd_hi)

    # Main timber signboard backing (x=1..31, y=4..14)
    _fill(im, 1, 4, 31, 14, wd_dk)
    _fill(im, 6, 5, 26, 13, cd_mid)
    # Bright warm cream illuminated face (x=7..25, y=5..12)
    _fill(im, 7, 5, 25, 12, cr_hi)
    _fill(im, 7, 11, 25, 12, cr_mid)

    # Iconic pixel-art crimson hot-spring bath basin + 3 rising steam wisps (zero trademark/text)
    _fill(im, 12, 9, 20, 11, rd_mid)
    _fill(im, 11, 9, 13, 10, rd_dk)
    _fill(im, 19, 9, 21, 10, rd_dk)
    _fill(im, 13, 10, 19, 11, rd_hi)
    # 3 wavy vertical steam lines at x=13, 16, 19
    for sx, dy in ((13, 0), (16, -1), (19, 0)):
        _set(im, sx, 8 + dy, rd_mid)
        _set(im, sx + 1, 7 + dy, rd_hi)
        _set(im, sx, 6 + dy, rd_mid)

    # Flanking glowing orange/red paper lanterns firmly bracketed to sign frame (x=2..6 & x=26..30)
    for lx in (2, 26):
        _fill(im, lx, 5, lx + 4, 13, wd_out)
        _fill(im, lx + 1, 6, lx + 3, 12, rd_mid)
        _fill(im, lx + 1, 7, lx + 3, 11, or_mid)
        _set(im, lx + 1, 8, yl_hi)
        _fill(im, lx + 1, 12, lx + 3, 13, wd_mid)

    # Bottom wooden bracket sill
    _fill(im, 5, 13, 27, 15, wd_out)
    _fill(im, 6, 13, 26, 14, wd_mid)
    return im


def make_pagoda_spire_2x1() -> Image.Image:
    """32x16 Buddhist temple / pavilion bronze sorin spire & onigawara ridge-end ornaments."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    kw_out, kw_lo, kw_mid, kw_hi = rc("kawara", 0), rc("kawara", 2), rc("kawara", 4), rc("kawara", 6)
    md_out, md_mid, md_hi = rc("midori", 0), rc("midori", 3), rc("midori", 5)
    yl_out, yl_lo, yl_mid, yl_hi = rc("yellow", 0), rc("yellow", 2), rc("yellow", 4), rc("yellow", 5)

    # Grounded ridge saddle beam flush along y=10..16
    _fill(im, 1, 10, 31, 16, kw_out)
    _fill(im, 2, 11, 30, 12, kw_hi)
    _fill(im, 2, 12, 30, 14, kw_mid)
    _fill(im, 2, 14, 30, 15, kw_lo)
    for x in range(5, 27, 4):
        _set(im, x, 12, md_hi)
        _set(im, x + 1, 13, md_mid)

    # Upturned onigawara ridge-end ear ornaments (left x=2..6, right x=26..30)
    _fill(im, 2, 6, 6, 11, kw_out)
    _fill(im, 3, 7, 5, 10, kw_hi)
    _set(im, 3, 6, kw_hi)
    _set(im, 4, 8, yl_mid)

    _fill(im, 26, 6, 30, 11, kw_out)
    _fill(im, 27, 7, 29, 10, kw_mid)
    _set(im, 28, 6, kw_hi)
    _set(im, 27, 8, yl_lo)

    # Central tiered bronze/gold sorin finial spire (x=12..20, y=1..11)
    _fill(im, 12, 8, 20, 11, md_out)
    _fill(im, 13, 9, 19, 10, md_hi)
    _fill(im, 14, 5, 18, 9, yl_out)
    _fill(im, 15, 2, 17, 9, yl_mid)
    _set(im, 15, 1, yl_hi)
    _set(im, 16, 1, yl_mid)
    # 3 concentric sacred bronze rings (y=4, 6, 8)
    for ry, half in ((4, 2), (6, 2), (8, 3)):
        _fill(im, 16 - half, ry, 16 + half, ry + 1, yl_out)
        _fill(im, 16 - half + 1, ry, 16 + half - 1, ry + 1, yl_hi if ry < 8 else yl_mid)
    return im


def build_bespoke_parts() -> dict[str, dict[str, int]]:
    """Build, verify, and persist all 6 bespoke `m009_*` parts."""
    specs = {
        "m009_chimney_sento_1x2": make_sento_chimney_1x2(),
        "m009_prop_shrine_ornament_2x1": make_shrine_ornament_2x1(),
        "m009_door_ryokan_2x1": make_ryokan_door_2x1(),
        "m009_door_shrine_2x1": make_shrine_door_2x1(),
        "m009_prop_onsen_sign_2x1": make_onsen_sign_2x1(),
        "m009_prop_pagoda_spire_2x1": make_pagoda_spire_2x1(),
    }
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    meta: dict[str, dict[str, int]] = {}
    for pid, im in specs.items():
        _check_single_component(im, pid)
        info = verify_modern_part(im, pid)
        assert info["dark0Ratio"] <= 0.32, f"{pid}: dark0Ratio={info['dark0Ratio']} > 0.32"
        save_modern_part(im, PARTS_DIR / f"{pid}.png", check_dark0=True)
        meta[pid] = {"w": info["w"], "h": info["h"]}
    return meta


# ---------------------------------------------------------------------------
# Modular Stamp Composition Helpers
# ---------------------------------------------------------------------------

def sloped_roof(prefix: str, x: int, y: int, w: int, h: int) -> list[dict[str, Any]]:
    """Sloped pitched roof span (`h >= 2`): ridge + (h-2) slope rows + eave."""
    assert w >= 2 and h >= 2, f"sloped_roof requires w>=2, h>=2 (got {w}x{h})"
    stamps: list[dict[str, Any]] = [
        {
            "macro": "wall_span",
            "x": x, "y": y, "w": w,
            "left": f"{prefix}_ridge_l",
            "mids": [f"{prefix}_ridge_m"],
            "right": f"{prefix}_ridge_r",
        },
    ]
    for dy in range(1, h - 1):
        stamps.append({
            "macro": "wall_span",
            "x": x, "y": y + dy, "w": w,
            "left": f"{prefix}_slope_l",
            "mids": [f"{prefix}_slope_mA", f"{prefix}_slope_mB"],
            "right": f"{prefix}_slope_r",
        })
    stamps.append({
        "macro": "wall_span",
        "x": x, "y": y + h - 1, "w": w,
        "left": f"{prefix}_eave_l",
        "mids": [f"{prefix}_eave_m"],
        "right": f"{prefix}_eave_r",
    })
    return stamps


def flat_deck(prefix: str, x: int, y: int, w: int, h: int) -> list[dict[str, Any]]:
    """9-slice flat parapet roof deck (`h >= 2`)."""
    assert w >= 2 and h >= 2, f"flat_deck requires w>=2, h>=2 (got {w}x{h})"
    return [{
        "macro": "deck_9slice",
        "x": x, "y": y, "w": w, "h": h,
        "nw": f"{prefix}_nw",
        "n": f"{prefix}_n",
        "ne": f"{prefix}_ne",
        "w_edge": f"{prefix}_w",
        "center": [f"{prefix}_cA", f"{prefix}_cB"],
        "e_edge": f"{prefix}_e",
        "sw": f"{prefix}_sw",
        "s": f"{prefix}_s",
        "se": f"{prefix}_se",
    }]


def wall_block(prefix: str, x: int, y: int, w: int, h: int, *, ground: bool = True) -> list[dict[str, Any]]:
    """Stacked modular wall rows with optional ground-floor plinth row."""
    assert w >= 2 and h >= 1, f"wall_block requires w>=2, h>=1 (got {w}x{h})"
    stamps: list[dict[str, Any]] = []
    upper_rows = h - 1 if ground else h
    for dy in range(upper_rows):
        stamps.append({
            "macro": "wall_span",
            "x": x, "y": y + dy, "w": w,
            "left": f"{prefix}_l",
            "mids": [f"{prefix}_mA", f"{prefix}_mB"],
            "right": f"{prefix}_r",
        })
    if ground:
        stamps.append({
            "macro": "wall_span",
            "x": x, "y": y + h - 1, "w": w,
            "left": f"{prefix}_gf_l",
            "mids": [f"{prefix}_gf_m"],
            "right": f"{prefix}_gf_r",
        })
    return stamps


def win_row(part: str, xs: list[int], y: int) -> list[dict[str, Any]]:
    return [{"part": part, "x": x, "y": y} for x in xs]


def p(part: str, x: int, y: int) -> dict[str, Any]:
    return {"part": part, "x": x, "y": y}


# ---------------------------------------------------------------------------
# 20 Distinct Japanese Shrine, Sento, Ryokan & Cultural Buildings
# ---------------------------------------------------------------------------

def build_20_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Urban Shinto Haiden Shrine (10x7)
    # Stepped verdigris copper pitched roof (3 rows), stucco upper + machiya base,
    # chigi/shimenawa haiden ornament centered on roof, grand offering sanctuary entrance.
    buildings.append({
        "id": "m009_urban_shinto_haiden",
        "nameKo": "도심 신사 배전",
        "nameEn": "Urban Shinto Haiden Shrine",
        "category": "culture",
        "style": "jp",
        "interior": "shrine",
        "width": 10,
        "height": 7,
        "doorEvents": [{"x": 4, "y": 6, "w": 2, "h": 1}],
        "tags": ["신사", "배전", "전통", "종교", "shinto", "shrine", "haiden", "torii", "cultural"],
        "stamps": [
            # Flanking lower side sanctuary wings (x=0..10, y=1..7)
            *sloped_roof("jp_roof_copper", 0, 1, 10, 2),
            *wall_block("jp_wall_stucco", 0, 3, 10, 2, ground=False),
            *wall_block("jp_wall_machiya", 0, 5, 10, 2, ground=True),
            # Taller central haiden gable roof (x=2..8, y=0..3 — 3 roof rows)
            *sloped_roof("jp_roof_copper", 2, 0, 6, 3),
            p("m009_prop_shrine_ornament_2x1", 4, 0),
            # Upper lattice clerestory + glowing ritual lanterns
            *win_row("jp_win_lattice", [1, 3, 6, 8], 4),
            p("jp_prop_lanterns_2x1", 1, 5),
            p("jp_prop_lanterns_2x1", 7, 5),
            p("m009_door_shrine_2x1", 4, 6),
            *win_row("jp_win_shoji", [1, 8], 6),
        ],
    })

    # 2. Shrine Shamusho Office (7x6)
    # Compact verdigris copper roof office with omamori charm counter window & red awning.
    buildings.append({
        "id": "m009_shrine_shamusho",
        "nameKo": "신사 사무소",
        "nameEn": "Shrine Shamusho Office",
        "category": "culture",
        "style": "jp",
        "interior": "shrine",
        "width": 7,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 1, "h": 1}],
        "tags": ["신사", "사무소", "부적", "종교", "shamusho", "shrine-office", "omamori"],
        "stamps": [
            *sloped_roof("jp_roof_copper", 0, 0, 7, 2),
            *wall_block("jp_wall_stucco", 0, 2, 7, 2, ground=False),
            *wall_block("jp_wall_machiya", 0, 4, 7, 2, ground=True),
            p("m009_prop_shrine_ornament_2x1", 2, 0),
            *win_row("jp_win_shoji", [1, 3, 5], 3),
            p("jp_awning_red_2x1", 3, 4),
            p("jp_door_sliding_1x1", 1, 5),
            p("jp_win_shop_2x1", 3, 5),
            p("jp_win_lattice", 5, 5),
        ],
    })

    # 3. Neighborhood Buddhist Temple Hall (12x8)
    # Monumental ibushi kawara tiled hondo with raised central pavilion + bronze sorin finial.
    buildings.append({
        "id": "m009_neighborhood_temple_hall",
        "nameKo": "동네 사찰 본당",
        "nameEn": "Neighborhood Buddhist Temple Hall",
        "category": "culture",
        "style": "jp",
        "interior": "temple",
        "width": 12,
        "height": 8,
        "doorEvents": [{"x": 5, "y": 7, "w": 2, "h": 1}],
        "tags": ["사찰", "절", "본당", "불교", "전통", "temple", "buddhist", "hondo", "kawara"],
        "stamps": [
            # Full-width lower hondo mass (2-row kawara roof y=2..4)
            *sloped_roof("jp_roof_kawara", 0, 2, 12, 2),
            *wall_block("jp_wall_stucco", 0, 4, 12, 2, ground=False),
            *wall_block("jp_wall_machiya", 0, 6, 12, 2, ground=True),
            # Raised central sanctuary pavilion (x=2..10, 3-row kawara roof y=0..3)
            *sloped_roof("jp_roof_kawara", 2, 0, 8, 3),
            *wall_block("jp_wall_stucco", 2, 3, 8, 2, ground=False),
            p("m009_prop_pagoda_spire_2x1", 5, 0),
            *win_row("jp_win_lattice", [3, 5, 6, 8], 4),
            *win_row("jp_win_shoji", [1, 10], 5),
            p("jp_prop_lanterns_2x1", 2, 6),
            p("jp_prop_lanterns_2x1", 8, 6),
            p("m009_door_shrine_2x1", 5, 7),
            *win_row("jp_win_lattice", [1, 3, 8, 10], 7),
        ],
    })

    # 4. Modern Concrete Temple Annex (8x8)
    # Contemporary Japanese concrete-and-plaster urban temple hall with rooftop skylight & garden deck.
    buildings.append({
        "id": "m009_modern_temple_annex",
        "nameKo": "현대 사찰 별관",
        "nameEn": "Modern Concrete Temple Annex",
        "category": "culture",
        "style": "jp",
        "interior": "temple",
        "width": 8,
        "height": 8,
        "doorEvents": [{"x": 3, "y": 7, "w": 2, "h": 1}],
        "tags": ["사찰", "별관", "현대", "콘크리트", "temple-annex", "modern-temple", "concrete"],
        "stamps": [
            *flat_deck("jp_deck_conc", 0, 0, 8, 3),
            p("gl_prop_skylight_2x1", 2, 1),
            p("jp_prop_hvac", 6, 1),
            *wall_block("gl_wall_civic_white", 0, 3, 8, 3, ground=False),
            *wall_block("jp_wall_stucco", 0, 6, 8, 2, ground=True),
            *win_row("jp_win_ribbon", [1, 2, 5, 6], 4),
            *win_row("jp_win_shoji", [1, 3, 4, 6], 5),
            p("gl_sign_civic_2x1", 3, 6),
            p("gl_door_civic_2x1", 3, 7),
            *win_row("jp_win_lattice", [1, 6], 7),
        ],
    })

    # 5. Classic Sento Public Bathhouse with Brick Chimney (10x8)
    # Iconic Showa neighborhood bathhouse: tall brick smokestack grounded on 3-row kawara roof,
    # steam-emblem sign, ryokan/sento noren entrance, and classic post-bath milk vending machine.
    buildings.append({
        "id": "m009_classic_sento_bathhouse",
        "nameKo": "클래식 굴뚝 센토",
        "nameEn": "Classic Sento Public Bathhouse",
        "category": "service",
        "style": "jp",
        "interior": "sento",
        "width": 10,
        "height": 8,
        "doorEvents": [{"x": 4, "y": 7, "w": 2, "h": 1}],
        "tags": ["센토", "목욕탕", "온천", "굴뚝", "쇼와", "sento", "bathhouse", "chimney", "onsen"],
        "stamps": [
            *sloped_roof("jp_roof_kawara", 0, 0, 10, 3),
            # Grounded tall brick boiler chimney firmly seated on solid roof cells (x=7, y=0..1)
            p("m009_chimney_sento_1x2", 7, 0),
            *wall_block("jp_wall_stucco", 0, 3, 10, 2, ground=False),
            *wall_block("jp_wall_tile", 0, 5, 10, 3, ground=True),
            # High bath-hall steam clerestory windows
            *win_row("jp_win_casement_lit", [1, 2, 4, 5, 7, 8], 4),
            p("m009_prop_onsen_sign_2x1", 4, 5),
            *win_row("jp_win_lattice", [1, 8], 6),
            p("m009_door_ryokan_2x1", 4, 7),
            p("jp_prop_vending_1x1", 2, 7),
            p("jp_win_lattice", 7, 7),
        ],
    })

    # 6. Super-Sento Spa Building (12x9)
    # Multi-story urban hot-spring spa complex with rooftop garden deck, boiler chimney, penthouse & 2 entrances.
    buildings.append({
        "id": "m009_super_sento_spa",
        "nameKo": "슈퍼 센토 스파관",
        "nameEn": "Super-Sento Spa Building",
        "category": "service",
        "style": "jp",
        "interior": "sento",
        "width": 12,
        "height": 9,
        "doorEvents": [
            {"x": 3, "y": 8, "w": 2, "h": 1},
            {"x": 8, "y": 8, "w": 2, "h": 1},
        ],
        "tags": ["슈퍼센토", "스파", "온천", "목욕탕", "super-sento", "spa", "onsen", "bathhouse"],
        "stamps": [
            *flat_deck("jp_deck_garden", 0, 0, 12, 3),
            p("jp_prop_penthouse_2x2", 1, 0),
            p("m009_chimney_sento_1x2", 9, 0),
            p("jp_prop_tank", 5, 1),
            p("jp_prop_hvac", 6, 1),
            *wall_block("jp_wall_tile", 0, 3, 12, 4, ground=False),
            *wall_block("jp_wall_machiya", 0, 7, 12, 2, ground=True),
            *win_row("jp_win_ribbon", [1, 2, 4, 5, 7, 8, 10], 4),
            *win_row("jp_win_casement_lit", [1, 3, 5, 7, 9, 10], 6),
            p("m009_prop_onsen_sign_2x1", 3, 7),
            p("jp_sign_horiz_2x1", 8, 7),
            p("m009_door_ryokan_2x1", 3, 8),
            p("jp_door_konbini_2x1", 8, 8),
            p("jp_prop_vending_1x1", 1, 8),
            p("jp_prop_vending_1x1", 10, 8),
        ],
    })

    # 7. Hot-Spring Ryokan Inn (11x9)
    # Grand 3-story traditional onsen ryokan with 3-row kawara roof, shoji & balcony guestrooms.
    buildings.append({
        "id": "m009_hotspring_ryokan_inn",
        "nameKo": "온천 료칸 여관",
        "nameEn": "Hot-Spring Ryokan Inn",
        "category": "hospitality",
        "style": "jp",
        "interior": "ryokan",
        "width": 11,
        "height": 9,
        "doorEvents": [{"x": 4, "y": 8, "w": 2, "h": 1}],
        "tags": ["료칸", "온천", "여관", "숙박", "전통", "ryokan", "onsen", "inn", "hot-spring"],
        "stamps": [
            *sloped_roof("jp_roof_kawara", 0, 0, 11, 3),
            p("m009_prop_pagoda_spire_2x1", 4, 0),
            *wall_block("jp_wall_stucco", 0, 3, 11, 3, ground=False),
            *wall_block("jp_wall_machiya", 0, 6, 11, 3, ground=True),
            *win_row("jp_win_shoji", [1, 3, 5, 7, 9], 4),
            *win_row("jp_win_balc", [1, 3, 5, 7, 9], 6),
            p("m009_prop_onsen_sign_2x1", 4, 7),
            p("jp_prop_lanterns_2x1", 1, 7),
            p("jp_prop_lanterns_2x1", 8, 7),
            p("m009_door_ryokan_2x1", 4, 8),
            *win_row("jp_win_lattice", [1, 2, 8, 9], 8),
        ],
    })

    # 8. Riverside Wooden Ryokan (9x8)
    # Atmospheric glazed-blue ao-gawara roof Kyoto/Kinosaki wooden ryokan with noren & chochin eaves.
    buildings.append({
        "id": "m009_riverside_wood_ryokan",
        "nameKo": "강변 목조 료칸",
        "nameEn": "Riverside Wooden Ryokan",
        "category": "hospitality",
        "style": "jp",
        "interior": "ryokan",
        "width": 9,
        "height": 8,
        "doorEvents": [{"x": 3, "y": 7, "w": 2, "h": 1}],
        "tags": ["료칸", "목조", "강변", "여관", "ryokan", "wooden-inn", "riverside", "machiya"],
        "stamps": [
            *sloped_roof("jp_roof_blue", 0, 0, 9, 3),
            *wall_block("jp_wall_machiya", 0, 3, 9, 5, ground=True),
            *win_row("jp_win_shoji", [1, 3, 5, 7], 4),
            *win_row("jp_win_lattice", [1, 3, 5, 7], 5),
            p("jp_prop_lanterns_2x1", 1, 6),
            p("jp_awning_navy_2x1", 6, 6),
            p("m009_door_ryokan_2x1", 3, 7),
            p("jp_win_lattice", 1, 7),
            p("jp_win_shop_2x1", 6, 7),
        ],
    })

    # 9. Tea Ceremony Pavilion (6x6)
    # Intimate serene chashitsu tea house with verdigris copper roof, sorin crest, shoji & hikido door.
    buildings.append({
        "id": "m009_tea_ceremony_pavilion",
        "nameKo": "다도 다실 정자",
        "nameEn": "Tea Ceremony Pavilion",
        "category": "culture",
        "style": "jp",
        "interior": "teahouse",
        "width": 6,
        "height": 6,
        "doorEvents": [{"x": 2, "y": 5, "w": 1, "h": 1}],
        "tags": ["다실", "다도", "찻집", "정자", "전통", "chashitsu", "tea-pavilion", "teahouse"],
        "stamps": [
            *sloped_roof("jp_roof_copper", 0, 0, 6, 2),
            p("m009_prop_pagoda_spire_2x1", 2, 0),
            *wall_block("jp_wall_stucco", 0, 2, 6, 2, ground=False),
            *wall_block("jp_wall_machiya", 0, 4, 6, 2, ground=True),
            *win_row("jp_win_shoji", [1, 4], 3),
            p("jp_prop_lanterns_2x1", 2, 4),
            p("jp_door_sliding_1x1", 2, 5),
            *win_row("jp_win_lattice", [1, 4], 5),
        ],
    })

    # 10. Kabuki / Noh Theater Hall (13x10)
    # Monumental Kabuki-za inspired theater: stepped 3-row kawara roof, chigi gable crest,
    # red/blue vertical playbill banners, glowing festival lantern rows, dual grand entrances.
    buildings.append({
        "id": "m009_kabuki_noh_theater",
        "nameKo": "가부키·노 전통극장",
        "nameEn": "Kabuki & Noh Theater Hall",
        "category": "culture",
        "style": "jp",
        "interior": "theater",
        "width": 13,
        "height": 10,
        "doorEvents": [
            {"x": 4, "y": 9, "w": 2, "h": 1},
            {"x": 7, "y": 9, "w": 2, "h": 1},
        ],
        "tags": ["가부키", "노극장", "전통극장", "공연장", "kabuki", "noh", "theater", "landmark"],
        "stamps": [
            # Lower full-width theater wings (y=2..10)
            *sloped_roof("jp_roof_kawara", 0, 2, 13, 2),
            *wall_block("jp_wall_stucco", 0, 4, 13, 3, ground=False),
            *wall_block("jp_wall_machiya", 0, 7, 13, 3, ground=True),
            # Grand raised central gable theater flytower (x=2..11, y=0..3)
            *sloped_roof("jp_roof_kawara", 2, 0, 9, 3),
            *wall_block("jp_wall_stucco", 2, 3, 9, 3, ground=False),
            p("m009_prop_shrine_ornament_2x1", 5, 0),
            # Vertical theatrical playbill signs flanking upper facade
            p("jp_sign_neon_v_1x2", 1, 5),
            p("jp_sign_neon_v_1x2", 11, 5),
            *win_row("jp_win_shoji", [3, 5, 7, 9], 4),
            *win_row("jp_win_lattice", [3, 5, 7, 9], 6),
            # Continuous row of red chochin lanterns across grand lobby eave
            p("jp_prop_lanterns_2x1", 2, 8),
            p("jp_prop_lanterns_2x1", 5, 8),
            p("jp_prop_lanterns_2x1", 9, 8),
            p("m009_door_ryokan_2x1", 4, 9),
            p("jp_door_noren_2x1", 7, 9),
            *win_row("jp_win_lattice", [1, 2, 10, 11], 9),
        ],
    })

    # 11. Contemporary Art Museum (12x9)
    # Sleek standing-seam metal roof deck with twin skylights & solar array, glass atrium & white stone wings.
    buildings.append({
        "id": "m009_contemporary_art_museum",
        "nameKo": "현대 미술관",
        "nameEn": "Contemporary Art Museum",
        "category": "culture",
        "style": "jp",
        "interior": "museum",
        "width": 12,
        "height": 9,
        "doorEvents": [{"x": 5, "y": 8, "w": 2, "h": 1}],
        "tags": ["미술관", "현대미술", "갤러리", "전시관", "art-museum", "contemporary", "gallery"],
        "stamps": [
            *flat_deck("jp_deck_metal", 0, 0, 12, 3),
            p("gl_prop_skylight_2x1", 2, 1),
            p("gl_prop_skylight_2x1", 5, 1),
            p("jp_prop_solar_2x1", 8, 1),
            *wall_block("gl_wall_civic_white", 0, 3, 12, 6, ground=True),
            # Central glass gallery atrium inset (x=3..9, y=3..9)
            *wall_block("jp_wall_glass", 3, 3, 6, 6, ground=True),
            *win_row("jp_win_ribbon", [1, 4, 5, 6, 7, 10], 4),
            *win_row("jp_win_ribbon", [1, 4, 5, 6, 7, 10], 6),
            p("gl_sign_civic_2x1", 5, 7),
            p("gl_door_civic_2x1", 5, 8),
            p("jp_win_shop_2x1", 1, 8),
            p("jp_win_shop_2x1", 9, 8),
        ],
    })

    # 12. Local History Museum (10x8)
    # Meiji/Taisho red-brick & verdigris copper pitched heritage museum with arched windows.
    buildings.append({
        "id": "m009_local_history_museum",
        "nameKo": "향토 역사 박물관",
        "nameEn": "Local History Museum",
        "category": "culture",
        "style": "jp",
        "interior": "museum",
        "width": 10,
        "height": 8,
        "doorEvents": [{"x": 4, "y": 7, "w": 2, "h": 1}],
        "tags": ["박물관", "역사", "향토관", "메이지", "벽돌", "history-museum", "brick", "heritage"],
        "stamps": [
            *sloped_roof("jp_roof_copper", 0, 0, 10, 3),
            p("m009_prop_pagoda_spire_2x1", 4, 0),
            *wall_block("jp_wall_brick", 0, 3, 10, 5, ground=True),
            *win_row("gl_win_arched", [1, 3, 6, 8], 4),
            *win_row("gl_win_arched", [1, 3, 6, 8], 5),
            p("gl_sign_civic_2x1", 4, 6),
            p("gl_door_civic_2x1", 4, 7),
            *win_row("gl_win_arched", [1, 2, 7, 8], 7),
        ],
    })

    # 13. Sumo / Kendo Dojo Hall (10x7)
    # Traditional timber-and-plaster budo dojo with broad 3-row kawara roof & haiden crest.
    buildings.append({
        "id": "m009_sumo_kendo_dojo",
        "nameKo": "스모·검도 도장",
        "nameEn": "Sumo & Kendo Dojo Hall",
        "category": "culture",
        "style": "jp",
        "interior": "dojo",
        "width": 10,
        "height": 7,
        "doorEvents": [{"x": 4, "y": 6, "w": 2, "h": 1}],
        "tags": ["도장", "검도", "스모", "무도관", "전통", "dojo", "kendo", "sumo", "martial-arts"],
        "stamps": [
            *sloped_roof("jp_roof_kawara", 0, 0, 10, 3),
            p("m009_prop_shrine_ornament_2x1", 4, 0),
            *wall_block("jp_wall_stucco", 0, 3, 10, 2, ground=False),
            *wall_block("jp_wall_machiya", 0, 5, 10, 2, ground=True),
            *win_row("jp_win_shoji", [1, 3, 6, 8], 4),
            p("jp_prop_lanterns_2x1", 1, 5),
            p("jp_prop_lanterns_2x1", 7, 5),
            p("m009_door_ryokan_2x1", 4, 6),
            *win_row("jp_win_lattice", [1, 2, 7, 8], 6),
        ],
    })

    # 14. Judo Martial Arts Gym (9x7)
    # Municipal modern judo hall: glazed ao-gawara blue pitched roof (2 rows), tile/stucco walls, high ribbon windows.
    buildings.append({
        "id": "m009_judo_martial_gym",
        "nameKo": "유도 무도관",
        "nameEn": "Judo Martial Arts Gym",
        "category": "culture",
        "style": "jp",
        "interior": "dojo",
        "width": 9,
        "height": 7,
        "doorEvents": [{"x": 3, "y": 6, "w": 2, "h": 1}],
        "tags": ["유도", "무도관", "체육관", "도장", "judo", "martial-arts", "gym", "budokan"],
        "stamps": [
            *sloped_roof("jp_roof_blue", 0, 0, 9, 2),
            *wall_block("jp_wall_stucco", 0, 2, 9, 2, ground=False),
            *wall_block("jp_wall_tile", 0, 4, 9, 3, ground=True),
            *win_row("jp_win_ribbon", [1, 2, 4, 6, 7], 3),
            *win_row("jp_win_casement", [1, 7], 5),
            p("gl_sign_civic_2x1", 3, 5),
            p("gl_door_civic_2x1", 3, 6),
            p("jp_prop_vending_1x1", 1, 6),
            p("jp_win_casement_lit", 7, 6),
        ],
    })

    # 15. Matsuri Float Storehouse (6x8)
    # Tall fireproof kura / dashi-gura storehouse for festival mikoshi floats with wide roll-up shutter.
    buildings.append({
        "id": "m009_matsuri_float_storehouse",
        "nameKo": "마쓰리 가마 보관고",
        "nameEn": "Matsuri Float Storehouse",
        "category": "culture",
        "style": "jp",
        "interior": "warehouse",
        "width": 6,
        "height": 8,
        "doorEvents": [{"x": 2, "y": 7, "w": 2, "h": 1}],
        "tags": ["마쓰리", "가마", "창고", "쿠라", "축제", "matsuri", "kura", "float-storehouse"],
        "stamps": [
            *sloped_roof("jp_roof_kawara", 0, 0, 6, 2),
            p("m009_prop_pagoda_spire_2x1", 2, 0),
            *wall_block("jp_wall_stucco", 0, 2, 6, 4, ground=False),
            *wall_block("jp_wall_machiya", 0, 6, 6, 2, ground=True),
            *win_row("jp_win_lattice", [1, 4], 3),
            *win_row("jp_win_lattice", [1, 4], 5),
            p("jp_prop_lanterns_2x1", 2, 6),
            p("jp_door_shutter_2x1", 2, 7),
        ],
    })

    # 16. Community Cultural Hall (11x8)
    # Japanese neighborhood kominkan with rooftop garden deck, solar panels, green awning & civic foyer.
    buildings.append({
        "id": "m009_community_cultural_hall",
        "nameKo": "지역 문화회관",
        "nameEn": "Community Cultural Hall",
        "category": "civic",
        "style": "jp",
        "interior": "civic",
        "width": 11,
        "height": 8,
        "doorEvents": [{"x": 4, "y": 7, "w": 2, "h": 1}],
        "tags": ["문화회관", "주민센터", "공민관", "공공", "kominkan", "cultural-hall", "community"],
        "stamps": [
            *flat_deck("jp_deck_garden", 0, 0, 11, 3),
            p("jp_prop_penthouse_2x2", 1, 0),
            p("jp_prop_solar_2x1", 5, 1),
            p("jp_prop_hvac", 8, 1),
            *wall_block("jp_wall_tile", 0, 3, 11, 3, ground=False),
            *wall_block("gl_wall_civic_white", 0, 6, 11, 2, ground=True),
            *win_row("jp_win_ribbon", [1, 2, 4, 5, 7, 8, 9], 4),
            *win_row("jp_win_casement_lit", [1, 3, 5, 7, 9], 5),
            p("gl_sign_civic_2x1", 4, 6),
            p("jp_awning_green_2x1", 7, 6),
            p("gl_door_civic_2x1", 4, 7),
            p("jp_prop_vending_1x1", 2, 7),
            p("jp_win_shop_2x1", 7, 7),
        ],
    })

    # 17. Bonsai Greenhouse Gallery (8x8)
    # Sunlit glass-and-timber Japanese bonsai gallery with 3-row garden roof deck & recessed twin skylights.
    buildings.append({
        "id": "m009_bonsai_greenhouse_gallery",
        "nameKo": "분재 온실 갤러리",
        "nameEn": "Bonsai Greenhouse Gallery",
        "category": "culture",
        "style": "jp",
        "interior": "gallery",
        "width": 8,
        "height": 8,
        "doorEvents": [{"x": 3, "y": 7, "w": 2, "h": 1}],
        "tags": ["분재", "온실", "갤러리", "정원", "bonsai", "greenhouse", "gallery", "botanical"],
        "stamps": [
            *flat_deck("jp_deck_garden", 0, 0, 8, 3),
            p("gl_prop_skylight_2x1", 1, 1),
            p("gl_prop_skylight_2x1", 5, 1),
            *wall_block("jp_wall_glass", 0, 3, 8, 3, ground=False),
            *wall_block("jp_wall_machiya", 0, 6, 8, 2, ground=True),
            *win_row("jp_win_ribbon", [1, 2, 5, 6], 4),
            *win_row("jp_win_shoji", [1, 3, 4, 6], 5),
            p("jp_awning_green_2x1", 3, 6),
            p("jp_door_noren_2x1", 3, 7),
            *win_row("jp_win_lattice", [1, 6], 7),
        ],
    })

    # 18. Craft Pottery Museum (8x7)
    # Artisan ceramics & kiln gallery: 3-row kawara roof with grounded kiln brick chimney, brick & wood facade.
    buildings.append({
        "id": "m009_craft_pottery_museum",
        "nameKo": "전통 도예 공예관",
        "nameEn": "Craft Pottery Museum",
        "category": "culture",
        "style": "jp",
        "interior": "museum",
        "width": 8,
        "height": 7,
        "doorEvents": [{"x": 2, "y": 6, "w": 2, "h": 1}],
        "tags": ["도예", "공예관", "박물관", "가마", "전통", "pottery", "ceramics", "craft-museum", "kiln"],
        "stamps": [
            *sloped_roof("jp_roof_kawara", 0, 0, 8, 3),
            p("m009_chimney_sento_1x2", 6, 0),
            *wall_block("jp_wall_brick", 0, 3, 8, 2, ground=False),
            *wall_block("jp_wall_machiya", 0, 5, 8, 2, ground=True),
            *win_row("jp_win_casement_lit", [1, 3, 5], 4),
            p("jp_awning_navy_2x1", 2, 5),
            p("jp_door_noren_2x1", 2, 6),
            p("jp_win_shop_2x1", 5, 6),
        ],
    })

    # 19. Lantern Festival Pavilion (9x8)
    # Two-tier festive matsuri lantern pavilion with double verdigris copper roofs (>=2 rows each) & glowing lanterns.
    buildings.append({
        "id": "m009_lantern_festival_pavilion",
        "nameKo": "등불 축제 누각",
        "nameEn": "Lantern Festival Pavilion",
        "category": "culture",
        "style": "jp",
        "interior": "pavilion",
        "width": 9,
        "height": 8,
        "doorEvents": [{"x": 3, "y": 7, "w": 2, "h": 1}],
        "tags": ["등불", "축제", "누각", "마쓰리", "전통", "lantern-festival", "pavilion", "matsuri"],
        "stamps": [
            # Lower full-width pavilion hall (2-row copper roof y=3..5)
            *sloped_roof("jp_roof_copper", 0, 3, 9, 2),
            *wall_block("jp_wall_machiya", 0, 5, 9, 3, ground=True),
            # Upper tiered lantern belfry pavilion (x=2..7, 2-row copper roof y=0..2)
            *sloped_roof("jp_roof_copper", 2, 0, 5, 2),
            *wall_block("jp_wall_stucco", 2, 2, 5, 2, ground=False),
            p("m009_prop_pagoda_spire_2x1", 3, 0),
            *win_row("jp_win_casement_lit", [3, 5], 2),
            p("jp_prop_lanterns_2x1", 1, 5),
            p("jp_prop_lanterns_2x1", 6, 5),
            p("jp_prop_lanterns_2x1", 3, 6),
            p("m009_door_shrine_2x1", 3, 7),
            *win_row("jp_win_shoji", [1, 7], 7),
        ],
    })

    # 20. Grand Civic Concert Hall (14x12)
    # Landmark symphony & cultural concert hall: stepped concrete terrace + raised metal flytower dome,
    # panoramic glass atrium & civic masonry wings, dual grand foyer entrances.
    buildings.append({
        "id": "m009_grand_civic_concert_hall",
        "nameKo": "대형 시민 콘서트홀",
        "nameEn": "Grand Civic Concert Hall",
        "category": "culture",
        "style": "jp",
        "interior": "concert_hall",
        "width": 14,
        "height": 12,
        "doorEvents": [
            {"x": 4, "y": 11, "w": 2, "h": 1},
            {"x": 8, "y": 11, "w": 2, "h": 1},
        ],
        "tags": ["콘서트홀", "공연장", "문화회관", "오페라", "랜드마크", "concert-hall", "symphony", "civic", "landmark"],
        "stamps": [
            # Lower full-width civic concourse mass (3-row concrete roof deck y=2..5)
            *flat_deck("jp_deck_conc", 0, 2, 14, 3),
            *wall_block("gl_wall_civic_white", 0, 5, 14, 7, ground=True),
            # Raised central acoustic auditorium & flytower (x=3..11, 3-row metal deck y=0..3)
            *flat_deck("jp_deck_metal", 3, 0, 8, 3),
            *wall_block("jp_wall_glass", 3, 3, 8, 9, ground=True),
            # Grounded rooftop acoustic dome, skylights, penthouse & HVAC units (all on solid deck cells)
            p("gl_prop_dome_2x2", 6, 0),
            p("gl_prop_skylight_2x1", 4, 1),
            p("jp_prop_solar_2x1", 8, 1),
            p("jp_prop_hvac", 1, 3),
            p("jp_prop_hvac", 12, 3),
            # Grand upper facade glazing & arched side gallery windows
            *win_row("jp_win_ribbon", [4, 5, 6, 7, 8, 9], 4),
            *win_row("jp_win_ribbon", [4, 5, 6, 7, 8, 9], 6),
            *win_row("jp_win_ribbon", [4, 5, 6, 7, 8, 9], 8),
            *win_row("gl_win_arched", [1, 12], 6),
            *win_row("gl_win_arched", [1, 12], 8),
            # Civic concert marquee & dual grand lobby entrances
            p("gl_sign_civic_2x1", 6, 10),
            p("gl_door_civic_2x1", 4, 11),
            p("gl_door_civic_2x1", 8, 11),
            p("jp_win_shop_2x1", 1, 11),
            p("jp_win_shop_2x1", 11, 11),
        ],
    })

    return buildings


# ---------------------------------------------------------------------------
# Strict Pack Self-Checks (roof depth >= 2, grounded props on solid roof)
# ---------------------------------------------------------------------------

ROOF_PROP_SIZES: dict[str, tuple[int, int]] = {
    "m009_chimney_sento_1x2": (1, 2),
    "m009_prop_shrine_ornament_2x1": (2, 1),
    "m009_prop_pagoda_spire_2x1": (2, 1),
    "jp_prop_penthouse_2x2": (2, 2),
    "jp_prop_hvac": (1, 1),
    "jp_prop_tank": (1, 1),
    "jp_prop_solar_2x1": (2, 1),
    "jp_prop_antenna": (1, 1),
    "gl_prop_skylight_2x1": (2, 1),
    "gl_prop_dome_2x2": (2, 2),
}


def validate_specs(buildings: list[dict[str, Any]]) -> None:
    assert len(buildings) == 20, f"Expected 20 buildings, got {len(buildings)}"
    for b in buildings:
        bid = b["id"]
        w, h = int(b["width"]), int(b["height"])
        assert 6 <= w <= 14, f"{bid}: width {w} outside 6..14"
        assert 6 <= h <= 12, f"{bid}: height {h} outside 6..12"
        expanded = [st for op in b["stamps"] for st in _expand_macro(op)]
        roof_cells: set[tuple[int, int]] = set()
        for st in expanded:
            pid = st["part"]
            if "_roof_" in pid or "_deck_" in pid:
                roof_cells.add((int(st["x"]), int(st["y"])))
        roof_rows = {y for _, y in roof_cells}
        assert len(roof_rows) >= 2, f"{bid}: roof rows {sorted(roof_rows)} < 2"
        for st in expanded:
            pid = st["part"]
            if pid in ROOF_PROP_SIZES:
                pw, ph = ROOF_PROP_SIZES[pid]
                sx, sy = int(st["x"]), int(st["y"])
                for dy in range(ph):
                    for dx in range(pw):
                        assert (sx + dx, sy + dy) in roof_cells, (
                            f"{bid}: rooftop prop {pid} cell ({sx+dx},{sy+dy}) is NOT on a solid roof cell!"
                        )


def main() -> None:
    part_meta = build_bespoke_parts()
    print(f"[{PACK_ID}] Verified {len(part_meta)} bespoke parts: {', '.join(part_meta)}")
    buildings = build_20_buildings()
    validate_specs(buildings)
    manifest = build_modern_pack(
        PACK_ID,
        PACK_CODE,
        REGION,
        PACK_TITLE,
        buildings,
    )
    print(
        f"[{PACK_ID}] Manifest ready: count={manifest['count']}, "
        f"uniqueTilesInPack={manifest['uniqueTilesInPack']}"
    )


if __name__ == "__main__":
    main()
