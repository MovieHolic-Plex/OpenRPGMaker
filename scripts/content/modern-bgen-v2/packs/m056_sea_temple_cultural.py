"""Global Modern 2,000 Pack `m056_sea_temple_cultural` (Southeast Asia — Urban Temples, Cultural Halls & Craft Museums).

Generates:
- 6 bespoke `m056_*` 16px modular parts saved to
  `tiledata/modern-city/global2000/packs/m056_sea_temple_cultural/parts/`:
  1. `m056_prop_chofah_ridge_2x1`   — Thai/Lanna gilded chofah upturned ridge horns & flame crest (2x1)
  2. `m056_prop_chedi_stupa_2x2`    — Carved sandstone & gilded bell-shaped chedi stupa crown (2x2)
  3. `m056_door_wat_portal_2x1`     — Gilded Thai Wat sanctuary portal with pointed flame pediment & naga pillars (2x1)
  4. `m056_door_bali_gate_2x1`      — Carved Balinese/Khmer sandstone Paduraksa temple-museum portal (2x1)
  5. `m056_win_gilded_gable_1x1`    — Pointed gilded Southeast Asian Wat/Lanna gable window (1x1)
  6. `m056_prop_temple_banner_2x1`  — Carved teak-and-gold festival gallery balustrade with saffron banners (2x1)
- 20 distinct Southeast Asian urban temples, cultural halls & craft museums
  (widths 6..14, heights 6..12), compiled with
  `build_modern_pack("m056_sea_temple_cultural", "m056", "sea", "동남아 사원·전통 문화관 20종", buildings)`.

Run:
    PYTHONPATH=harness/building-gen python3 scripts/content/modern-bgen-v2/packs/m056_sea_temple_cultural.py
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

from building_gen.assemble import _expand_macro  # noqa: E402
from building_gen.modern2000_lib import (  # noqa: E402
    PACKS_ROOT,
    TRANSPARENT,
    build_modern_pack,
    rc,
    save_modern_part,
    verify_modern_part,
)

PACK_ID = "m056_sea_temple_cultural"
PACK_CODE = "m056"
REGION = "sea"
PACK_TITLE = "동남아 사원·전통 문화관 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# Pixel Helpers & Strict Single-Component Check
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
# 6 Bespoke Southeast Asian Temple & Cultural Parts (`m056_*`)
# ---------------------------------------------------------------------------

def make_m056_prop_chofah_ridge_2x1() -> Image.Image:
    """32x16 Thai/Lanna temple gilded chofah upturned ridge horns & serrated flame crest."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    og_out, og_lo, og_md = rc("orange", 0), rc("orange", 1), rc("orange", 3)
    yl_lo, yl_md, yl_hi, yl_top = rc("yellow", 2), rc("yellow", 3), rc("yellow", 4), rc("yellow", 5)
    rd_out, rd_dk, rd_md, rd_hi = rc("red", 0), rc("red", 1), rc("red", 3), rc("red", 4)
    tl_md, tl_hi = rc("teal", 3), rc("teal", 4)
    wh_top = rc("white", 6)

    # Grounded crimson-and-gold temple ridge saddle beam flush along bottom (y=10..16, x=1..31)
    _fill(im, 1, 10, 31, 16, rd_out)
    _fill(im, 2, 11, 30, 12, yl_top)
    _fill(im, 2, 12, 30, 14, rd_md)
    _fill(im, 2, 14, 30, 15, rd_dk)
    # Emerald-gold glass mosaic frieze inlay along ridge front
    for bx in range(5, 27, 3):
        _set(im, bx, 12, tl_hi)
        _set(im, bx + 1, 12, yl_hi)
        _set(im, bx + 1, 13, tl_md)

    # Serrated gilded bai raka flame teeth along top ridge spine (y=7..11, x=6..26)
    _fill(im, 5, 9, 27, 11, og_out)
    _fill(im, 6, 9, 26, 11, yl_hi)
    for tx in range(7, 25, 3):
        _set(im, tx, 8, og_out)
        _set(im, tx + 1, 8, yl_top)
        _set(im, tx + 1, 7, yl_hi)

    # Left graceful upward-curving chofah horn finial (x=1..7, y=2..11)
    _fill(im, 2, 6, 7, 11, og_out)
    _fill(im, 1, 3, 5, 8, og_out)
    _fill(im, 3, 7, 6, 10, yl_hi)
    _fill(im, 2, 4, 4, 7, yl_top)
    _set(im, 2, 2, wh_top)
    _set(im, 3, 3, yl_top)
    _set(im, 4, 5, rd_hi)
    _set(im, 5, 8, tl_hi)

    # Right graceful upward-curving chofah horn finial (x=25..31, y=2..11)
    _fill(im, 25, 6, 30, 11, og_out)
    _fill(im, 27, 3, 31, 8, og_out)
    _fill(im, 26, 7, 29, 10, yl_md)
    _fill(im, 28, 4, 30, 7, yl_hi)
    _set(im, 29, 2, yl_top)
    _set(im, 28, 3, yl_top)
    _set(im, 27, 5, rd_md)
    _set(im, 26, 8, tl_md)

    # Central sacred gilded lotus flame crown spire (x=12..20, y=1..11)
    _fill(im, 12, 7, 20, 11, rd_out)
    _fill(im, 13, 8, 19, 10, rd_hi)
    _fill(im, 13, 7, 19, 8, yl_top)
    _fill(im, 13, 4, 19, 7, og_out)
    _fill(im, 14, 5, 18, 7, yl_hi)
    _fill(im, 14, 2, 18, 5, og_lo)
    _fill(im, 15, 2, 17, 6, yl_top)
    _set(im, 15, 1, wh_top)
    _set(im, 16, 1, yl_top)
    _set(im, 15, 5, tl_hi)
    _set(im, 16, 5, og_md)
    return im


def make_m056_prop_chedi_stupa_2x2() -> Image.Image:
    """32x32 carved sandstone & gilded Southeast Asian bell-shaped chedi stupa crown."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    sn_out, sn_dk, sn_lo, sn_md, sn_hi, sn_top = (
        rc("stone", 0), rc("stone", 1), rc("stone", 2),
        rc("stone", 4), rc("stone", 5), rc("stone", 6),
    )
    og_out, og_lo, og_md = rc("orange", 0), rc("orange", 1), rc("orange", 3)
    yl_lo, yl_md, yl_hi, yl_top = rc("yellow", 2), rc("yellow", 3), rc("yellow", 4), rc("yellow", 5)
    rd_dk, rd_md = rc("red", 1), rc("red", 3)
    tl_md, tl_hi = rc("teal", 3), rc("teal", 4)
    wh_top = rc("white", 6)

    # 1. Grounded carved sandstone stepped lotus plinth (y=24..32, x=3..29)
    _fill(im, 3, 27, 29, 32, sn_out)
    _fill(im, 4, 27, 28, 28, sn_top)
    _fill(im, 4, 28, 28, 30, sn_md)
    _fill(im, 4, 28, 12, 30, sn_hi)
    _fill(im, 4, 30, 28, 31, sn_lo)
    # Recessed upper carved pedestal tier (y=23..27, x=5..27)
    _fill(im, 5, 23, 27, 27, sn_out)
    _fill(im, 6, 23, 26, 24, sn_top)
    _fill(im, 6, 24, 26, 26, sn_hi)
    _fill(im, 16, 24, 26, 26, sn_md)
    # Carved lotus niche frieze along sandstone pedestal
    for nx in range(7, 25, 3):
        _fill(im, nx, 24, nx + 2, 26, rd_dk)
        _set(im, nx, 24, yl_hi)
        _set(im, nx + 1, 25, tl_md)

    # 2. Gilded circular lotus cushion collar (y=20..23, x=7..25)
    _fill(im, 7, 20, 25, 23, og_out)
    _fill(im, 8, 21, 24, 22, yl_hi)
    _fill(im, 8, 21, 15, 22, yl_top)
    for lx in range(9, 23, 3):
        _set(im, lx, 22, og_md)

    # 3. Gleaming golden bell-shaped stupa dome (y=12..21)
    bell_spans = [
        (20, 8, 24),
        (19, 8, 24),
        (18, 9, 23),
        (17, 9, 23),
        (16, 10, 22),
        (15, 10, 22),
        (14, 11, 21),
        (13, 12, 20),
        (12, 13, 19),
    ]
    for y, x0, x1 in bell_spans:
        _fill(im, x0, y, x1, y + 1, og_out)
        for x in range(x0 + 1, x1 - 1):
            frac = (x - x0) / max(1, (x1 - x0 - 1))
            if frac < 0.28:
                col = yl_top if y <= 17 else yl_hi
            elif frac < 0.55:
                col = yl_hi
            elif frac < 0.78:
                col = yl_md
            else:
                col = yl_lo
            _set(im, x, y, col)
    # Specular highlight streak on bell shoulder
    _set(im, 11, 15, wh_top)
    _set(im, 10, 16, wh_top)
    _set(im, 10, 17, yl_top)
    # Horizontal molded relief bands on bell
    _fill(im, 10, 18, 22, 19, og_md)
    _fill(im, 10, 18, 14, 19, yl_hi)

    # 4. Square jeweled harmika relic throne (y=9..12, x=12..20)
    _fill(im, 12, 9, 20, 12, og_out)
    _fill(im, 13, 10, 19, 11, rd_md)
    _set(im, 14, 10, tl_hi)
    _set(im, 16, 10, yl_top)
    _set(im, 17, 10, tl_hi)

    # 5. Tapered ringed golden chatra umbrella spire (y=1..9, strictly 8-connected)
    _fill(im, 13, 7, 19, 9, og_out)
    _fill(im, 14, 7, 18, 9, yl_hi)
    _fill(im, 14, 7, 16, 9, yl_top)
    _fill(im, 14, 5, 18, 7, og_lo)
    _fill(im, 14, 5, 17, 7, yl_hi)
    _fill(im, 15, 1, 17, 5, yl_hi)
    _set(im, 15, 1, wh_top)
    _set(im, 15, 2, wh_top)
    _set(im, 15, 3, yl_top)
    _set(im, 16, 4, og_md)
    return im


def make_m056_door_wat_portal_2x1() -> Image.Image:
    """32x16 gilded Thai/Lanna Wat sanctuary portal with flame pediment, naga pillars & crimson doors."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    rd_out, rd_dk, rd_md, rd_hi = rc("red", 0), rc("red", 1), rc("red", 3), rc("red", 4)
    og_out, og_md = rc("orange", 0), rc("orange", 3)
    yl_lo, yl_md, yl_hi, yl_top = rc("yellow", 2), rc("yellow", 3), rc("yellow", 4), rc("yellow", 5)
    tl_md, tl_hi = rc("teal", 3), rc("teal", 4)
    wh_hi, cr_hi, cr_md = rc("white", 6), rc("cream", 5), rc("cream", 3)
    sn_lo, sn_md, sn_hi = rc("stone", 1), rc("stone", 4), rc("stone", 6)

    # Outer sanctuary frame (x=1..31, y=0..16)
    _fill(im, 1, 2, 31, 16, rd_out)

    # Pointed gilded mondop flame pediment lintel (y=0..4)
    _fill(im, 1, 2, 31, 5, og_out)
    _fill(im, 2, 2, 30, 4, yl_hi)
    _fill(im, 6, 1, 26, 3, og_out)
    _fill(im, 7, 1, 25, 3, yl_top)
    _fill(im, 12, 0, 20, 2, og_out)
    _fill(im, 13, 0, 19, 2, yl_top)
    _fill(im, 15, 0, 17, 1, wh_hi)
    # Emerald-crimson inlaid pediment tympanum
    _fill(im, 9, 2, 23, 4, rd_md)
    for gx in (11, 15, 19):
        _set(im, gx, 2, tl_hi)
        _set(im, gx + 1, 3, yl_top)

    # Twin white-and-gold naga entrance pilasters (x=2..6 & x=26..30, y=4..14)
    for px0, hi_side in ((2, True), (26, False)):
        _fill(im, px0, 4, px0 + 4, 14, cr_hi if hi_side else cr_md)
        _fill(im, px0, 4, px0 + 1, 14, wh_hi if hi_side else cr_hi)
        _fill(im, px0 + 3, 4, px0 + 4, 14, sn_md)
        # Gold capital & emerald mosaic base band
        _fill(im, px0, 4, px0 + 4, 6, yl_hi)
        _set(im, px0 + 1, 4, yl_top)
        _fill(im, px0 + 1, 11, px0 + 3, 13, tl_md)
        _set(im, px0 + 1, 11, yl_top)

    # Twin crimson-and-gold lacquer sanctuary doors (x=6..26, y=4..14)
    _fill(im, 6, 4, 26, 14, rd_dk)
    # Upper warm temple altar candle arch glow inside transom (y=4..6)
    _fill(im, 10, 4, 22, 6, yl_hi)
    _fill(im, 12, 4, 20, 5, yl_top)
    # Carved double crimson door leaves with gilt floral panels (x=7..15 & x=17..25, y=6..14)
    for dx0 in (7, 17):
        _fill(im, dx0, 6, dx0 + 8, 14, rd_md)
        _fill(im, dx0 + 1, 7, dx0 + 7, 13, rd_hi)
        _fill(im, dx0 + 2, 8, dx0 + 6, 12, rd_dk)
        # Gilded Lai Thai floral vine centerpiece on each leaf
        _set(im, dx0 + 3, 8, yl_top); _set(im, dx0 + 4, 8, yl_hi)
        _set(im, dx0 + 3, 10, yl_hi); _set(im, dx0 + 4, 10, yl_top)
        _set(im, dx0 + 3, 11, og_md); _set(im, dx0 + 4, 9, yl_md)
    # Center seam + brass sanctuary pull rings
    _fill(im, 15, 6, 17, 14, rd_out)
    _set(im, 14, 10, yl_top)
    _set(im, 17, 10, yl_top)

    # Flush stepped marble/sandstone temple threshold (y=14..16)
    _fill(im, 1, 14, 31, 15, sn_hi)
    _fill(im, 6, 14, 26, 15, wh_hi)
    _fill(im, 1, 15, 31, 16, sn_lo)
    return im


def make_m056_door_bali_gate_2x1() -> Image.Image:
    """32x16 carved Balinese/Khmer sandstone Paduraksa ceremonial temple & museum portal."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    sn_out, sn_dk, sn_lo, sn_md, sn_hi, sn_top = (
        rc("stone", 0), rc("stone", 1), rc("stone", 2),
        rc("stone", 4), rc("stone", 5), rc("stone", 6),
    )
    fg_lo, fg_md, fg_hi = rc("flagstone", 1), rc("flagstone", 3), rc("flagstone", 5)
    wd_out, wd_dk, wd_md, wd_hi = rc("wood", 0), rc("wood", 2), rc("wood", 4), rc("wood", 5)
    yl_md, yl_hi, yl_top = rc("yellow", 3), rc("yellow", 4), rc("yellow", 5)
    rd_md = rc("red", 3)

    # Stepped carved volcanic-sandstone Paduraksa gate surround (x=1..31, y=0..16)
    _fill(im, 1, 1, 31, 16, sn_out)
    _fill(im, 5, 0, 27, 2, sn_out)

    # Tiered carved stone lintel & central Kala guardian mask relief (y=0..5)
    _fill(im, 6, 1, 26, 2, sn_top)
    _fill(im, 2, 2, 30, 4, sn_hi)
    _fill(im, 2, 4, 30, 5, sn_lo)
    # Horizontal stone carving notches
    for cx in range(4, 28, 3):
        _set(im, cx, 2, sn_top)
        _set(im, cx + 1, 3, fg_lo)
    # Central carved Kala relief boss with glowing gold eyes (x=12..20, y=1..5)
    _fill(im, 12, 1, 20, 5, sn_dk)
    _fill(im, 13, 1, 19, 4, sn_top)
    _set(im, 14, 2, yl_top); _set(im, 17, 2, yl_top)  # Kala eyes
    _fill(im, 15, 3, 17, 4, rd_md)  # carved crown gem

    # Massive stepped sandstone flank piers (x=2..8 & x=24..30, y=5..14)
    for px0, sunlit in ((2, True), (24, False)):
        _fill(im, px0, 5, px0 + 6, 14, sn_hi if sunlit else sn_md)
        _fill(im, px0, 5, px0 + 2, 14, sn_top if sunlit else sn_hi)
        _fill(im, px0 + 4, 5, px0 + 6, 14, sn_lo)
        # Stepped horizontal Balinese relief bands
        for by in (6, 9, 12):
            _fill(im, px0, by, px0 + 6, by + 1, fg_lo)
            _fill(im, px0 + 1, by - 1, px0 + 4, by, fg_hi)

    # Recessed carved teak double ceremonial doors (x=8..24, y=5..14)
    _fill(im, 8, 5, 24, 14, wd_out)
    for dx0 in (9, 17):
        _fill(im, dx0, 6, dx0 + 6, 14, wd_md)
        _fill(im, dx0 + 1, 7, dx0 + 5, 13, wd_hi)
        _fill(im, dx0 + 2, 8, dx0 + 4, 12, wd_dk)
        _set(im, dx0 + 2, 9, yl_hi)
        _set(im, dx0 + 3, 10, yl_top)
    _fill(im, 15, 6, 17, 14, wd_out)
    _set(im, 14, 10, yl_top)
    _set(im, 17, 10, yl_top)

    # Flush dressed sandstone entrance stairs (y=14..16)
    _fill(im, 1, 14, 31, 15, sn_top)
    _fill(im, 8, 14, 24, 15, fg_hi)
    _fill(im, 1, 15, 31, 16, fg_lo)
    return im


def make_m056_win_gilded_gable_1x1() -> Image.Image:
    """16x16 pointed gilded Southeast Asian Wat / Lanna ornamental gable window."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    og_out, og_md = rc("orange", 0), rc("orange", 3)
    yl_md, yl_hi, yl_top = rc("yellow", 3), rc("yellow", 4), rc("yellow", 5)
    rd_out, rd_dk, rd_md, rd_hi = rc("red", 0), rc("red", 1), rc("red", 3), rc("red", 4)
    tl_lo, tl_md, tl_hi = rc("teal", 1), rc("teal", 3), rc("teal", 4)
    dw_lo = rc("darkwood", 1)
    cr_hi = rc("cream", 5)

    # Pointed Thai flame pediment crown (y=0..4, centered at x=7..8)
    _fill(im, 7, 0, 9, 2, og_out)
    _set(im, 7, 0, yl_top)
    _fill(im, 5, 1, 11, 3, og_out)
    _fill(im, 6, 1, 10, 3, yl_top)
    _fill(im, 3, 2, 13, 5, og_out)
    _fill(im, 4, 3, 12, 4, yl_hi)
    _fill(im, 6, 3, 10, 4, rd_hi)

    # Molded gilded-and-crimson window frame (x=2..14, y=4..14)
    _fill(im, 2, 4, 14, 14, rd_out)
    _fill(im, 3, 4, 13, 13, yl_hi)
    _fill(im, 3, 4, 4, 13, yl_top)
    _fill(im, 12, 4, 13, 13, yl_md)

    # Recessed crimson-gold & emerald stained-glass / shuttered panes (x=4..12, y=5..13)
    _fill(im, 4, 5, 12, 13, dw_lo)
    # Twin pointed emerald-glass upper lancets + warm gold lower panels
    _fill(im, 5, 6, 7, 10, tl_md)
    _set(im, 5, 6, tl_hi)
    _fill(im, 9, 6, 11, 10, tl_lo)
    _set(im, 9, 6, tl_md)
    _fill(im, 7, 5, 9, 13, rd_md)  # central gilded mullion
    _set(im, 7, 7, yl_top); _set(im, 8, 9, yl_hi)
    # Warm interior gold glow slats at bottom of panes
    _fill(im, 5, 10, 7, 12, og_md)
    _set(im, 5, 10, yl_top)
    _fill(im, 9, 10, 11, 12, rd_dk)
    _set(im, 9, 10, yl_hi)

    # Molded cream-gold projecting sill (y=13..15)
    _fill(im, 2, 13, 14, 15, rd_out)
    _fill(im, 2, 13, 14, 14, cr_hi)
    _fill(im, 3, 14, 13, 15, yl_md)
    return im


def make_m056_prop_temple_banner_2x1() -> Image.Image:
    """32x16 carved teak-and-gold gallery balustrade with marigold garlands & saffron banners."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    wd_out, wd_dk, wd_md, wd_hi = rc("wood", 0), rc("wood", 2), rc("wood", 4), rc("wood", 5)
    og_out, og_lo, og_md, og_hi = rc("orange", 0), rc("orange", 1), rc("orange", 3), rc("orange", 4)
    yl_hi, yl_top = rc("yellow", 4), rc("yellow", 5)
    rd_out, rd_md, rd_hi = rc("red", 0), rc("red", 3), rc("red", 4)
    tl_md, tl_hi = rc("teal", 3), rc("teal", 4)

    # Continuous carved teak-and-gold upper gallery beam (y=2..5, x=1..31)
    _fill(im, 1, 2, 31, 5, wd_out)
    _fill(im, 2, 3, 30, 4, yl_hi)
    _fill(im, 2, 3, 16, 4, yl_top)
    _fill(im, 2, 4, 30, 5, wd_hi)

    # Continuous lower carved balustrade rail (y=11..14, x=1..31) — keeps entire piece 1 connected component
    _fill(im, 1, 11, 31, 14, wd_out)
    _fill(im, 2, 12, 30, 13, wd_md)
    for gx in range(3, 29, 4):
        _set(im, gx, 12, yl_hi)
        _set(im, gx + 1, 12, tl_hi)

    # Vertical teak-and-gold gallery posts (x=2..4, 15..17, 28..30)
    for px0 in (2, 15, 28):
        _fill(im, px0, 2, px0 + 2, 14, wd_out)
        _fill(im, px0, 3, px0 + 1, 13, wd_hi)
        _set(im, px0, 3, yl_top)
        _set(im, px0, 12, yl_hi)

    # Hanging saffron-orange & crimson temple festival banners (left bay x=5..14, right bay x=18..27)
    for bx0 in (5, 10, 18, 23):
        is_crimson = bx0 in (10, 18)
        bg = rd_md if is_crimson else og_md
        hi = rd_hi if is_crimson else og_hi
        out = rd_out if is_crimson else og_out
        _fill(im, bx0, 5, bx0 + 4, 12, out)
        _fill(im, bx0 + 1, 5, bx0 + 3, 11, bg)
        _set(im, bx0 + 1, 6, hi)
        _set(im, bx0 + 1, 8, yl_top)
        _set(im, bx0 + 2, 8, yl_hi)
        _set(im, bx0 + 2, 10, tl_md if is_crimson else yl_top)

    # Draped golden marigold garland swags connecting posts across y=5..7
    for x in range(4, 28):
        if x in (15, 16):
            continue
        sag = 1 if (x % 13) in (7, 8, 9, 10) else 0
        _set(im, x, 5 + sag, og_lo)
        _set(im, x, 6 + sag, yl_top if x % 2 == 0 else og_hi)
    return im


def build_bespoke_parts() -> dict[str, dict[str, int]]:
    specs: dict[str, Image.Image] = {
        "m056_prop_chofah_ridge_2x1": make_m056_prop_chofah_ridge_2x1(),
        "m056_prop_chedi_stupa_2x2": make_m056_prop_chedi_stupa_2x2(),
        "m056_door_wat_portal_2x1": make_m056_door_wat_portal_2x1(),
        "m056_door_bali_gate_2x1": make_m056_door_bali_gate_2x1(),
        "m056_win_gilded_gable_1x1": make_m056_win_gilded_gable_1x1(),
        "m056_prop_temple_banner_2x1": make_m056_prop_temple_banner_2x1(),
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
# 20 Distinct Southeast Asian Urban Temples, Cultural Halls & Craft Museums
# ---------------------------------------------------------------------------

def build_20_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Bangkok Golden-Spire Wat Sanctuary Hall (12x9)
    # Royal Rattanakosin ubosot with crimson-terracotta tiered roofs, central golden Mondop spire & white marble walls.
    buildings.append({
        "id": "m056_bangkok_wat_sanctuary",
        "nameKo": "방콕 황금 첨탑 왓 대법당",
        "nameEn": "Bangkok Golden-Spire Wat Sanctuary Hall",
        "category": "culture",
        "style": "sea",
        "interior": "temple",
        "width": 12,
        "height": 9,
        "doorEvents": [{"x": 5, "y": 8, "w": 2, "h": 1}],
        "tags": ["방콕", "왓", "태국사원", "황금첨탑", "대법당", "bangkok", "wat", "golden-spire", "sanctuary", "thai-temple"],
        "stamps": [
            # Full-width lower royal Wat cloister hall (2-row terracotta roof y=3..5)
            *sloped_roof("sea_roof_terra", 0, 3, 12, 2),
            *wall_block("gl_wall_civic_white", 0, 5, 12, 2, ground=False),
            *wall_block("gl_wall_sandstone", 0, 7, 12, 2, ground=True),
            # Raised central royal crimson-roofed sanctuary (x=2..10, 3-row roof y=0..3)
            *sloped_roof("sea_roof_tin_red", 2, 0, 8, 3),
            *wall_block("gl_wall_civic_white", 2, 3, 8, 2, ground=False),
            # Golden Thai Mondop spire centered on solid top roof + chofah ridge crests flanking it
            p("sea_prop_spire_2x2", 5, 0),
            p("m056_prop_chofah_ridge_2x1", 3, 0),
            p("m056_prop_chofah_ridge_2x1", 7, 0),
            # Ornate gilded gable windows, festival banners & royal Wat portal
            *win_row("m056_win_gilded_gable_1x1", [3, 5, 6, 8], 4),
            p("m056_prop_temple_banner_2x1", 1, 5),
            p("m056_prop_temple_banner_2x1", 9, 5),
            *win_row("m056_win_gilded_gable_1x1", [1, 3, 8, 10], 6),
            p("m056_prop_temple_banner_2x1", 5, 6),
            p("m056_door_wat_portal_2x1", 5, 8),
            *win_row("m056_win_gilded_gable_1x1", [1, 3, 8, 10], 8),
        ],
    })

    # 2. Chiang Mai Lanna Tiered-Roof Temple (10x9)
    # Northern Thai Lanna viharn with sweeping 3-tier terracotta roofs over carved teak & ochre plaster.
    buildings.append({
        "id": "m056_chiangmai_lanna_temple",
        "nameKo": "치앙마이 란나 다층지붕 사원",
        "nameEn": "Chiang Mai Lanna Tiered-Roof Temple",
        "category": "culture",
        "style": "sea",
        "interior": "temple",
        "width": 10,
        "height": 9,
        "doorEvents": [{"x": 4, "y": 8, "w": 2, "h": 1}],
        "tags": ["치앙마이", "란나", "다층지붕", "태국사원", "티크목조", "chiang-mai", "lanna", "tiered-roof", "viharn"],
        "stamps": [
            # Wide sweeping lower Lanna roof tier (y=4..6)
            *sloped_roof("sea_roof_terra", 0, 4, 10, 2),
            *wall_block("sea_wall_yellow", 0, 6, 10, 3, ground=True),
            # Mid teak clerestory tier (x=1..9, 2-row terracotta roof y=2..4)
            *sloped_roof("sea_roof_terra", 1, 2, 8, 2),
            *wall_block("sea_wall_teak", 1, 4, 8, 2, ground=False),
            # Top ridge pavilion tier (x=2..8, 2-row terracotta roof y=0..2 + teak clerestory y=2..3)
            *sloped_roof("sea_roof_terra", 2, 0, 6, 2),
            *wall_block("sea_wall_teak", 2, 2, 6, 1, ground=False),
            p("m056_prop_chofah_ridge_2x1", 4, 0),
            # Upper carved teak gallery, banners & sanctuary portal
            *win_row("m056_win_gilded_gable_1x1", [3, 6], 2),
            *win_row("m056_win_gilded_gable_1x1", [2, 4, 5, 7], 5),
            p("m056_prop_temple_banner_2x1", 1, 6),
            p("m056_prop_temple_banner_2x1", 7, 6),
            *win_row("sea_win_louver", [1, 3, 6, 8], 7),
            p("m056_door_wat_portal_2x1", 4, 8),
            *win_row("m056_win_gilded_gable_1x1", [1, 8], 8),
        ],
    })

    # 3. Urban Buddhist Meditation Center (9x8)
    # Serene contemporary-traditional urban Dharma hall with lush garden roof terrace & gilded stupa sanctuary.
    buildings.append({
        "id": "m056_urban_meditation_center",
        "nameKo": "도심 불교 명상 센터",
        "nameEn": "Urban Buddhist Meditation Center",
        "category": "culture",
        "style": "sea",
        "interior": "temple",
        "width": 9,
        "height": 8,
        "doorEvents": [{"x": 3, "y": 7, "w": 2, "h": 1}],
        "tags": ["불교", "명상센터", "도심사원", "옥상정원", "스투파", "meditation-center", "buddhist", "dharma", "garden-roof"],
        "stamps": [
            # Full-width meditation garden deck (y=2..4) over crisp white stucco & concrete plinth
            *flat_deck("sea_deck_garden", 0, 2, 9, 2),
            *wall_block("gl_wall_civic_white", 0, 4, 9, 2, ground=False),
            *wall_block("sea_wall_conc", 0, 6, 9, 2, ground=True),
            # Left-offset sacred stupa terrace pavilion (x=1..5, 2-row sandstone deck y=0..2)
            *flat_deck("gl_deck_sand", 1, 0, 4, 2),
            *wall_block("gl_wall_civic_white", 1, 2, 4, 2, ground=False),
            p("m056_prop_chedi_stupa_2x2", 2, 0),
            # Tropical palms grounded on solid garden deck right wing
            p("sea_prop_palm_planter_1x1", 6, 2),
            p("sea_prop_palm_planter_1x1", 7, 3),
            # Breeze-block tropical ventilation facade + warm meditation hall entrance
            *win_row("sea_win_breeze", [2, 3], 3),
            *win_row("sea_win_louver", [1, 3, 5, 7], 5),
            p("gl_sign_civic_2x1", 3, 6),
            p("sea_door_teak_2x1", 3, 7),
            *win_row("sea_win_breeze", [1, 6, 7], 7),
        ],
    })

    # 4. Balinese Carved Sandstone Temple Pavilion (10x8)
    # Balinese Pura meru pavilion: tiered tropical thatch roofs over carved volcanic sandstone & Paduraksa portal.
    buildings.append({
        "id": "m056_balinese_sandstone_pavilion",
        "nameKo": "발리 조각 사암 사원 누각",
        "nameEn": "Balinese Carved Sandstone Temple Pavilion",
        "category": "culture",
        "style": "sea",
        "interior": "temple",
        "width": 10,
        "height": 8,
        "doorEvents": [{"x": 4, "y": 7, "w": 2, "h": 1}],
        "tags": ["발리", "사암", "푸라", "전통누각", "초가지붕", "bali", "balinese", "pura", "sandstone", "paduraksa"],
        "stamps": [
            # Full-width lower tropical thatch eave pavilion (y=3..5) over carved sandstone sanctuary
            *sloped_roof("sea_roof_thatch", 0, 3, 10, 2),
            *wall_block("gl_wall_sandstone", 0, 5, 10, 3, ground=True),
            # Stepped upper meru thatch crown (x=2..8, 3-row thatch roof y=0..3)
            *sloped_roof("sea_roof_thatch", 2, 0, 6, 3),
            *wall_block("sea_wall_teak", 2, 3, 6, 2, ground=False),
            p("m056_prop_chedi_stupa_2x2", 4, 0),
            # Teak carvings, ceremonial banners & Paduraksa stone portal
            p("m056_prop_temple_banner_2x1", 4, 3),
            *win_row("sea_win_louver", [3, 6], 4),
            p("m056_prop_temple_banner_2x1", 1, 5),
            p("m056_prop_temple_banner_2x1", 7, 5),
            *win_row("m056_win_gilded_gable_1x1", [1, 3, 6, 8], 6),
            p("m056_door_bali_gate_2x1", 4, 7),
            *win_row("sea_win_arched", [1, 8], 7),
        ],
    })

    # 5. Khmer-Inspired Cultural Museum Hall (12x9)
    # Angkor-revival / Phnom Penh National Museum: ochre-terracotta galleries crowned by soaring central spire.
    buildings.append({
        "id": "m056_khmer_cultural_museum",
        "nameKo": "크메르 양식 문화 박물관",
        "nameEn": "Khmer-Inspired Cultural Museum Hall",
        "category": "culture",
        "style": "sea",
        "interior": "museum",
        "width": 12,
        "height": 9,
        "doorEvents": [{"x": 5, "y": 8, "w": 2, "h": 1}],
        "tags": ["크메르", "캄보디아", "문화박물관", "프놈펜", "전통건축", "khmer", "cambodia", "museum", "terracotta"],
        "stamps": [
            # Wide museum gallery wings (2-row terracotta roof y=3..5) over ochre-sandstone gallery walls
            *sloped_roof("sea_roof_terra", 0, 3, 12, 2),
            *wall_block("sea_wall_yellow", 0, 5, 12, 2, ground=False),
            *wall_block("gl_wall_sandstone", 0, 7, 12, 2, ground=True),
            # Soaring central Khmer sanctuary-museum tower (x=3..9, 3-row terracotta roof y=0..3)
            *sloped_roof("sea_roof_terra", 3, 0, 6, 3),
            *wall_block("gl_wall_sandstone", 3, 3, 6, 2, ground=False),
            p("sea_prop_spire_2x2", 5, 0),
            # Rhythmic colonnaded gallery windows, civic museum plaque & Paduraksa stone portal
            *win_row("m056_win_gilded_gable_1x1", [4, 7], 4),
            p("m056_prop_temple_banner_2x1", 5, 4),
            *win_row("sea_win_arched", [1, 2, 4, 7, 9, 10], 6),
            p("gl_sign_civic_2x1", 5, 6),
            *win_row("m056_win_gilded_gable_1x1", [1, 3, 8, 10], 7),
            p("m056_door_bali_gate_2x1", 5, 8),
            *win_row("sea_win_arched", [1, 3, 8, 10], 8),
        ],
    })

    # 6. Malay Geometric-Arch Cultural Gallery (10x8)
    # Indo-Saracenic & Malay cultural gallery: teal dome cupola, mashrabiya lattice & Peranakan arched colonnade.
    buildings.append({
        "id": "m056_malay_arch_gallery",
        "nameKo": "말레이 아치 문양 문화 갤러리",
        "nameEn": "Malay Geometric-Arch Cultural Gallery",
        "category": "culture",
        "style": "sea",
        "interior": "gallery",
        "width": 10,
        "height": 8,
        "doorEvents": [{"x": 4, "y": 7, "w": 2, "h": 1}],
        "tags": ["말레이", "갤러리", "아치", "기하문양", "쿠알라룸푸르", "malay", "islamic-arch", "gallery", "dome", "mashrabiya"],
        "stamps": [
            # Lower sandstone roof deck terrace (y=2..4) over teal upper hall + crisp white colonnade base
            *flat_deck("gl_deck_sand", 0, 2, 10, 2),
            *wall_block("sea_wall_teal", 0, 4, 10, 2, ground=False),
            *wall_block("gl_wall_civic_white", 0, 6, 10, 2, ground=True),
            # Raised central domed gallery drum (x=3..7, 2-row teal roof y=0..2)
            *sloped_roof("gl_roof_teal", 3, 0, 4, 2),
            *wall_block("gl_wall_civic_white", 3, 2, 4, 2, ground=False),
            p("gl_prop_dome_2x2", 4, 0),
            # Grounded courtyard palm planters on flat sandstone deck wings
            p("sea_prop_palm_planter_1x1", 1, 2),
            p("sea_prop_palm_planter_1x1", 8, 2),
            # Geometric mashrabiya screens, pointed arches & five-foot arched gallery entrance
            *win_row("gl_win_mashrabiya", [4, 5], 3),
            *win_row("gl_win_mashrabiya", [1, 3, 6, 8], 5),
            p("gl_sign_civic_2x1", 4, 5),
            p("gl_awning_teal_2x1", 1, 6),
            p("gl_awning_teal_2x1", 7, 6),
            p("sea_door_fivefoot_2x1", 4, 7),
            *win_row("gl_win_arched", [1, 2, 7, 8], 7),
        ],
    })

    # 7. Traditional Shadow-Puppet Theater (10x7)
    # Javanese Wayang Kulit / Thai Nang Talung playhouse with joglo tiered terracotta roof & glowing teak stage hall.
    buildings.append({
        "id": "m056_shadow_puppet_theater",
        "nameKo": "전통 그림자극장 와양 홀",
        "nameEn": "Traditional Shadow-Puppet Theater",
        "category": "culture",
        "style": "sea",
        "interior": "theater",
        "width": 10,
        "height": 7,
        "doorEvents": [{"x": 4, "y": 6, "w": 2, "h": 1}],
        "tags": ["그림자극", "와양", "전통극장", "공연장", "자바", "shadow-puppet", "wayang", "theater", "joglo"],
        "stamps": [
            # Full-width lower joglo terracotta roof (y=2..4) over rich teak upper stage & yellow foyer base
            *sloped_roof("sea_roof_terra", 0, 2, 10, 2),
            *wall_block("sea_wall_teak", 0, 4, 10, 2, ground=False),
            *wall_block("sea_wall_yellow", 0, 6, 10, 1, ground=True),
            # Raised central joglo fly-roof crown (x=2..8, 2-row terracotta roof y=0..2 + teak neck y=2..3)
            *sloped_roof("sea_roof_terra", 2, 0, 6, 2),
            *wall_block("sea_wall_teak", 2, 2, 6, 1, ground=False),
            p("m056_prop_chofah_ridge_2x1", 4, 0),
            # Warm illuminated puppet-screen casements, saffron banners & carved teak double doors
            *win_row("sea_win_casement_lit", [3, 6], 2),
            *win_row("sea_win_casement_lit", [1, 3, 6, 8], 4),
            p("m056_prop_temple_banner_2x1", 1, 5),
            p("m056_prop_temple_banner_2x1", 7, 5),
            p("sea_sign_market_2x1", 4, 5),
            p("sea_door_teak_2x1", 4, 6),
            *win_row("sea_win_casement_lit", [1, 2, 7, 8], 6),
        ],
    })

    # 8. Batik & Silk Weaving Museum (10x7)
    # Peranakan-Indonesian heritage textile museum: pastel pink & teal gallery with sunlit dye-drying studio wing.
    buildings.append({
        "id": "m056_batik_silk_museum",
        "nameKo": "바틱·실크 직조 공예 박물관",
        "nameEn": "Batik & Silk Weaving Museum",
        "category": "culture",
        "style": "sea",
        "interior": "museum",
        "width": 10,
        "height": 7,
        "doorEvents": [{"x": 2, "y": 6, "w": 2, "h": 1}],
        "tags": ["바틱", "실크", "직조", "공예박물관", "페라나칸", "batik", "silk-weaving", "textile-museum", "peranakan"],
        "stamps": [
            # Right weaving-loom studio wing with flat skylight roof deck (x=5..10, y=1..3)
            *flat_deck("sea_deck_conc", 5, 1, 5, 2),
            *wall_block("sea_wall_teal", 5, 3, 5, 4, ground=True),
            p("gl_prop_skylight_2x1", 7, 1),
            # Left taller Peranakan exhibition gallery with terracotta roof (x=0..6, y=0..2)
            *sloped_roof("sea_roof_terra", 0, 0, 6, 2),
            *wall_block("sea_wall_pink", 0, 2, 6, 5, ground=True),
            # Textile showcase windows, colorful awnings, decorative banners & five-foot-way portal
            *win_row("sea_win_balc", [1, 3, 4], 3),
            *win_row("sea_win_louver", [6, 8], 4),
            p("m056_prop_temple_banner_2x1", 1, 4),
            p("sea_awning_striped_2x1", 6, 5),
            p("sea_sign_market_2x1", 2, 5),
            p("sea_door_fivefoot_2x1", 2, 6),
            p("sea_win_shop_2x1", 6, 6),
            p("sea_win_arched", 8, 6),
        ],
    })

    # 9. Tropical Dance & Music Auditorium (12x8)
    # Grand gamelan & classical dance auditorium: sweeping emerald-teal fly tower, terracotta foyers & dual portals.
    buildings.append({
        "id": "m056_tropical_dance_auditorium",
        "nameKo": "열대 전통 무용·음악 공연장",
        "nameEn": "Tropical Dance & Music Auditorium",
        "category": "culture",
        "style": "sea",
        "interior": "theater",
        "width": 12,
        "height": 8,
        "doorEvents": [
            {"x": 3, "y": 7, "w": 2, "h": 1},
            {"x": 7, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["전통무용", "가믈란", "음악당", "공연장", "열대문화", "dance-auditorium", "gamelan", "music-hall", "performing-arts"],
        "stamps": [
            # Full-width lower foyer wings (2-row terracotta roof y=2..4)
            *sloped_roof("sea_roof_terra", 0, 2, 12, 2),
            *wall_block("gl_wall_civic_white", 0, 4, 12, 2, ground=False),
            *wall_block("sea_wall_teak", 0, 6, 12, 2, ground=True),
            # Raised central acoustic auditorium hall (x=2..10, 2-row emerald-teal roof y=0..2)
            *sloped_roof("gl_roof_teal", 2, 0, 8, 2),
            *wall_block("gl_wall_civic_white", 2, 2, 8, 2, ground=False),
            p("m056_prop_chofah_ridge_2x1", 5, 0),
            # Festive banners, arched acoustic bays, civic auditorium banner & dual ceremonial entrances
            *win_row("m056_win_gilded_gable_1x1", [3, 5, 6, 8], 3),
            p("m056_prop_temple_banner_2x1", 1, 4),
            p("m056_prop_temple_banner_2x1", 9, 4),
            p("gl_sign_civic_2x1", 5, 4),
            *win_row("sea_win_arched", [1, 3, 8, 10], 5),
            p("m056_prop_temple_banner_2x1", 5, 6),
            p("m056_door_wat_portal_2x1", 3, 7),
            p("sea_door_teak_2x1", 7, 7),
            *win_row("sea_win_casement_lit", [1, 10], 7),
        ],
    })

    # 10. Wooden Stilt Heritage Hall (8x8)
    # Traditional Malay/Thai raised teak Rumah Panggung heritage hall with steep thatch roof & breezy undercroft.
    buildings.append({
        "id": "m056_wooden_stilt_heritage_hall",
        "nameKo": "목조 고상식 전통 문화관",
        "nameEn": "Wooden Stilt Heritage Hall",
        "category": "culture",
        "style": "sea",
        "interior": "hall",
        "width": 8,
        "height": 8,
        "doorEvents": [{"x": 3, "y": 7, "w": 2, "h": 1}],
        "tags": ["고상식", "목조가옥", "전통문화관", "티크", "초가지붕", "stilt-house", "rumah-panggung", "teak", "heritage-hall"],
        "stamps": [
            # Steep 3-row tropical thatch roof (y=0..3) crowned with chofah gable ornament
            *sloped_roof("sea_roof_thatch", 0, 0, 8, 3),
            p("m056_prop_chofah_ridge_2x1", 3, 0),
            # Elevated carved teak ceremonial piano-nobile hall (y=3..6)
            *wall_block("sea_wall_teak", 0, 3, 8, 3, ground=False),
            # Shaded concrete-and-pier ventilated stilt undercroft (y=6..8)
            *wall_block("sea_wall_conc", 0, 6, 8, 2, ground=True),
            # Louvered timber windows, festival veranda railing & breezy lower entry
            *win_row("sea_win_balc", [1, 3, 4, 6], 4),
            p("m056_prop_temple_banner_2x1", 1, 5),
            p("m056_prop_temple_banner_2x1", 5, 5),
            *win_row("sea_win_breeze", [1, 6], 6),
            p("sea_door_teak_2x1", 3, 7),
            *win_row("sea_win_breeze", [1, 6], 7),
        ],
    })

    # 11. Lacquerware & Craft Guild Building (8x7)
    # Artisan Burmese/Northern Thai lacquerware craft guildhouse with crimson tin roof & ochre workshop facade.
    buildings.append({
        "id": "m056_lacquerware_craft_guild",
        "nameKo": "칠기·전통 공예 길드관",
        "nameEn": "Lacquerware & Craft Guild Building",
        "category": "commercial",
        "style": "sea",
        "interior": "craft_shop",
        "width": 8,
        "height": 7,
        "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}],
        "tags": ["칠기", "공예길드", "수공예", "공방", "바간", "lacquerware", "craft-guild", "artisan", "workshop"],
        "stamps": [
            # 2-row crimson corrugated heritage roof (y=0..2)
            *sloped_roof("sea_roof_tin_red", 0, 0, 8, 2),
            # Warm ochre plaster guild offices (y=2..5) over dark teak showroom (y=5..7)
            *wall_block("sea_wall_yellow", 0, 2, 8, 3, ground=False),
            *wall_block("sea_wall_teak", 0, 5, 8, 2, ground=True),
            *win_row("sea_win_louver", [1, 3, 4, 6], 3),
            p("sea_sign_market_2x1", 1, 4),
            p("m056_prop_temple_banner_2x1", 4, 4),
            p("sea_awning_tarp_orange_2x1", 4, 5),
            p("sea_door_teak_2x1", 1, 6),
            p("sea_win_shop_2x1", 4, 6),
            p("sea_win_casement_lit", 6, 6),
        ],
    })

    # 12. Incense & Offering Shop-Hall (6x6)
    # Compact bustling temple-street incense, marigold garland & Buddha-offering shophouse.
    buildings.append({
        "id": "m056_incense_offering_shophall",
        "nameKo": "향·공양물 사원 상점관",
        "nameEn": "Incense & Offering Shop-Hall",
        "category": "commercial",
        "style": "sea",
        "interior": "shop",
        "width": 6,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 1, "h": 1}],
        "tags": ["향가게", "공양물", "사원상점", "꽃목걸이", "구도심", "incense", "offering-shop", "temple-street", "shophouse"],
        "stamps": [
            *sloped_roof("sea_roof_terra", 0, 0, 6, 2),
            *wall_block("sea_wall_pink", 0, 2, 6, 2, ground=False),
            *wall_block("sea_wall_yellow", 0, 4, 6, 2, ground=True),
            *win_row("m056_win_gilded_gable_1x1", [1, 4], 2),
            p("m056_prop_temple_banner_2x1", 2, 3),
            p("sea_sign_market_2x1", 2, 4),
            p("sea_door_wood_1x1", 1, 5),
            p("sea_win_shop_2x1", 3, 5),
        ],
    })

    # 13. Gilded Pagoda Library Pavilion (8x10)
    # Tall 3-tier Buddhist Ho Trai scripture library tower topped with golden Mondop spire.
    buildings.append({
        "id": "m056_gilded_pagoda_library",
        "nameKo": "황금 파고다 경전 도서관",
        "nameEn": "Gilded Pagoda Library Pavilion",
        "category": "culture",
        "style": "sea",
        "interior": "library",
        "width": 8,
        "height": 10,
        "doorEvents": [{"x": 3, "y": 9, "w": 2, "h": 1}],
        "tags": ["파고다", "경전도서관", "호트라이", "탑", "불교도서관", "pagoda", "ho-trai", "scripture-library", "tower"],
        "stamps": [
            # Ground sandstone cloister podium (2-row terracotta roof y=6..8, sandstone base y=8..10)
            *sloped_roof("sea_roof_terra", 0, 6, 8, 2),
            *wall_block("gl_wall_sandstone", 0, 8, 8, 2, ground=True),
            # Mid scripture archive hall (x=1..7, 2-row crimson roof y=3..5, white gallery y=5..7)
            *sloped_roof("sea_roof_tin_red", 1, 3, 6, 2),
            *wall_block("gl_wall_civic_white", 1, 5, 6, 2, ground=False),
            # Top gilded reliquary deck & teak drum (x=2..6, sandstone deck y=0..2, teak drum y=2..4)
            *flat_deck("gl_deck_sand", 2, 0, 4, 2),
            *wall_block("sea_wall_teak", 2, 2, 4, 2, ground=False),
            p("sea_prop_spire_2x2", 3, 0),
            # Vertical stacked pagoda fenestration, gilded banners & Wat portal
            p("m056_prop_temple_banner_2x1", 3, 2),
            *win_row("m056_win_gilded_gable_1x1", [2, 5], 5),
            p("m056_prop_temple_banner_2x1", 3, 5),
            *win_row("m056_win_gilded_gable_1x1", [1, 6], 8),
            p("m056_prop_temple_banner_2x1", 3, 8),
            p("m056_door_wat_portal_2x1", 3, 9),
            *win_row("sea_win_arched", [1, 6], 9),
        ],
    })

    # 14. Modern Concrete-and-Gold Cultural Center (12x9)
    # Contemporary tropical modernist arts center: cantilevered concrete decks, curtain-wall atrium & golden stupa accent.
    buildings.append({
        "id": "m056_modern_gold_cultural_center",
        "nameKo": "현대 콘크리트·황금 문화센터",
        "nameEn": "Modern Concrete-and-Gold Cultural Center",
        "category": "culture",
        "style": "sea",
        "interior": "museum",
        "width": 12,
        "height": 9,
        "doorEvents": [
            {"x": 2, "y": 8, "w": 2, "h": 1},
            {"x": 8, "y": 8, "w": 2, "h": 1},
        ],
        "tags": ["현대문화센터", "콘크리트", "황금장식", "아트센터", "방콕", "modern-cultural-center", "concrete-gold", "art-center"],
        "stamps": [
            # Full-width modernist exhibition podium (2-row concrete roof deck y=3..5, concrete walls y=5..9)
            *flat_deck("sea_deck_conc", 0, 3, 12, 2),
            *wall_block("sea_wall_conc", 0, 5, 12, 4, ground=True),
            # Right cantilevered glass-and-gold museum cube (x=5..12, 2-row concrete deck y=0..2, glass walls y=2..5)
            *flat_deck("gl_deck_conc", 5, 0, 7, 2),
            *wall_block("gl_wall_glass_dubai", 5, 2, 7, 3, ground=False),
            # Sculptural golden chedi monument on upper deck + skylights & solar thermal array on lower terrace
            p("m056_prop_chedi_stupa_2x2", 7, 0),
            p("gl_prop_skylight_2x1", 1, 3),
            p("sea_prop_solar_2x1", 3, 3),
            p("sea_prop_palm_planter_1x1", 10, 0),
            # Modern ribbon glazing, tropical breeze screens, gold banners & dual glass/civic portals
            *win_row("gl_win_ribbon", [6, 8, 10], 3),
            p("m056_prop_temple_banner_2x1", 7, 4),
            *win_row("sea_win_breeze", [1, 3, 5, 7, 9, 10], 6),
            p("gl_sign_civic_2x1", 5, 7),
            p("sea_door_glass_2x1", 2, 8),
            p("gl_door_civic_2x1", 8, 8),
            p("sea_win_shop_2x1", 5, 8),
        ],
    })

    # 15. Southeast Asian Spice & Botanical Museum (11x8)
    # Tropical heritage botanical & spice museum with yellow-stucco main wing + lush garden-roof conservatory.
    buildings.append({
        "id": "m056_spice_botanical_museum",
        "nameKo": "동남아 향신료·식물 박물관",
        "nameEn": "Southeast Asian Spice & Botanical Museum",
        "category": "culture",
        "style": "sea",
        "interior": "museum",
        "width": 11,
        "height": 8,
        "doorEvents": [{"x": 2, "y": 7, "w": 2, "h": 1}],
        "tags": ["향신료", "식물박물관", "열대정원", "온실", "페낭", "spice-museum", "botanical-museum", "tropical-garden", "conservatory"],
        "stamps": [
            # Right tropical greenhouse wing with lush rooftop botanical garden deck (x=5..11, y=2..4)
            *flat_deck("sea_deck_garden", 5, 2, 6, 2),
            *wall_block("sea_wall_teal", 5, 4, 6, 4, ground=True),
            p("gl_prop_skylight_2x1", 7, 2),
            p("sea_prop_palm_planter_1x1", 6, 2),
            p("sea_prop_palm_planter_1x1", 9, 2),
            # Left taller heritage spice-trade wing with emerald-teal sloped roof (x=0..6, y=0..2)
            *sloped_roof("gl_roof_teal", 0, 0, 6, 2),
            *wall_block("sea_wall_yellow", 0, 2, 6, 6, ground=True),
            # Tropical balconies, arched botanical galleries, striped shade awning & colonnade portal
            *win_row("sea_win_balc", [1, 3, 4], 3),
            *win_row("sea_win_arched", [1, 4, 6, 8, 9], 5),
            p("gl_sign_civic_2x1", 2, 5),
            p("sea_awning_striped_2x1", 6, 6),
            p("sea_door_fivefoot_2x1", 2, 7),
            p("sea_win_shop_2x1", 6, 7),
            p("sea_win_arched", 9, 7),
        ],
    })

    # 16. Community Festival Hall (12x7)
    # Open-hearted Southeast Asian Balai Raya neighborhood festival hall with blue-tin roof & vibrant banners.
    buildings.append({
        "id": "m056_community_festival_hall",
        "nameKo": "지역 공동체 축제 문화회관",
        "nameEn": "Community Festival Hall",
        "category": "civic",
        "style": "sea",
        "interior": "hall",
        "width": 12,
        "height": 7,
        "doorEvents": [{"x": 5, "y": 6, "w": 2, "h": 1}],
        "tags": ["축제회관", "지역문화관", "커뮤니티", "발라이라야", "청색지붕", "festival-hall", "community-center", "balai-raya"],
        "stamps": [
            # Broad 3-row blue corrugated tropical hall roof (y=0..3) with gilded festival ridge crest
            *sloped_roof("sea_roof_tin_blue", 0, 0, 12, 3),
            p("m056_prop_chofah_ridge_2x1", 5, 0),
            # Crisp white upper hall + vibrant teal lower facade
            *wall_block("gl_wall_civic_white", 0, 3, 12, 2, ground=False),
            *wall_block("sea_wall_teal", 0, 5, 12, 2, ground=True),
            *win_row("sea_win_breeze", [1, 3, 8, 10], 3),
            p("gl_sign_civic_2x1", 5, 3),
            p("m056_prop_temple_banner_2x1", 1, 4),
            p("m056_prop_temple_banner_2x1", 9, 4),
            p("sea_awning_tarp_orange_2x1", 1, 5),
            p("sea_awning_tarp_blue_2x1", 9, 5),
            p("gl_door_civic_2x1", 5, 6),
            *win_row("sea_win_casement_lit", [1, 2, 9, 10], 6),
        ],
    })

    # 17. Riverside Ceremonial Pavilion (8x8)
    # Chao Phraya waterfront royal Sala ceremonial pavilion with double crimson-gold roofs & sandstone quay base.
    buildings.append({
        "id": "m056_riverside_ceremonial_pavilion",
        "nameKo": "강변 의례용 살라 정자관",
        "nameEn": "Riverside Ceremonial Pavilion",
        "category": "culture",
        "style": "sea",
        "interior": "pavilion",
        "width": 8,
        "height": 8,
        "doorEvents": [{"x": 3, "y": 7, "w": 2, "h": 1}],
        "tags": ["강변정자", "살라", "의례관", "차오프라야", "수변누각", "riverside-pavilion", "sala", "ceremonial", "waterfront"],
        "stamps": [
            # Lower riverside pavilion roof (2-row crimson roof y=3..5) over white plaster & sandstone embankment
            *sloped_roof("sea_roof_tin_red", 0, 3, 8, 2),
            *wall_block("gl_wall_civic_white", 0, 5, 8, 1, ground=False),
            *wall_block("gl_wall_sandstone", 0, 6, 8, 2, ground=True),
            # Raised ceremonial upper Sala roof (x=1..7, 3-row crimson roof y=0..3)
            *sloped_roof("sea_roof_tin_red", 1, 0, 6, 3),
            *wall_block("gl_wall_civic_white", 1, 3, 6, 2, ground=False),
            p("m056_prop_chofah_ridge_2x1", 3, 0),
            # Gilded ceremonial windows, festival garlands & Wat riverside portal
            *win_row("m056_win_gilded_gable_1x1", [2, 5], 4),
            p("m056_prop_temple_banner_2x1", 3, 4),
            p("m056_prop_temple_banner_2x1", 1, 5),
            p("m056_prop_temple_banner_2x1", 5, 5),
            *win_row("m056_win_gilded_gable_1x1", [1, 6], 6),
            p("m056_door_wat_portal_2x1", 3, 7),
            *win_row("sea_win_arched", [1, 6], 7),
        ],
    })

    # 18. Artisan Woodcarving Studio Hall (7x7)
    # Ubud / Chiang Mai master woodcarver studio combining a thatch workshop & terracotta sandstone gallery annex.
    buildings.append({
        "id": "m056_artisan_woodcarving_studio",
        "nameKo": "전통 목조각 장인 공방관",
        "nameEn": "Artisan Woodcarving Studio Hall",
        "category": "commercial",
        "style": "sea",
        "interior": "workshop",
        "width": 7,
        "height": 7,
        "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}],
        "tags": ["목조각", "장인공방", "우붓", "전통공예", "티크", "woodcarving", "artisan-studio", "ubud", "teak-craft"],
        "stamps": [
            # Right sandstone sculpture showroom annex (x=4..7, 2-row terracotta roof y=2..4)
            *sloped_roof("sea_roof_terra", 4, 2, 3, 2),
            *wall_block("gl_wall_sandstone", 4, 4, 3, 3, ground=True),
            # Left taller master woodcarving timber hall (x=0..4, 3-row thatch roof y=0..3)
            *sloped_roof("sea_roof_thatch", 0, 0, 4, 3),
            *wall_block("sea_wall_teak", 0, 3, 4, 4, ground=True),
            # Vertical guild blade sign, louvers, showroom vitrine & carved Balinese portal
            *win_row("sea_win_louver", [1, 2], 4),
            p("sea_sign_vert_1x2", 3, 4),
            p("m056_prop_temple_banner_2x1", 1, 5),
            p("sea_awning_tarp_orange_2x1", 4, 5),
            p("m056_door_bali_gate_2x1", 1, 6),
            p("sea_win_shop_2x1", 4, 6),
        ],
    })

    # 19. Heritage Courtyard Shrine (8x7)
    # Intimate old-quarter guardian courtyard shrine with terracotta roof, gilded stupa crown & pastel-sandstone base.
    buildings.append({
        "id": "m056_heritage_courtyard_shrine",
        "nameKo": "구도심 안뜰 수호 사당",
        "nameEn": "Heritage Courtyard Shrine",
        "category": "culture",
        "style": "sea",
        "interior": "shrine",
        "width": 8,
        "height": 7,
        "doorEvents": [{"x": 3, "y": 6, "w": 2, "h": 1}],
        "tags": ["사당", "안뜰사당", "수호신", "구도심", "전통신당", "courtyard-shrine", "guardian-shrine", "san-phra-phum"],
        "stamps": [
            # 2-row terracotta shrine roof (y=0..2) crowned directly by centered gilded chedi stupa
            *sloped_roof("sea_roof_terra", 0, 0, 8, 2),
            p("m056_prop_chedi_stupa_2x2", 3, 0),
            # Heritage pastel-pink upper shrine walls over carved sandstone base
            *wall_block("sea_wall_pink", 0, 2, 8, 2, ground=False),
            *wall_block("gl_wall_sandstone", 0, 4, 8, 3, ground=True),
            *win_row("m056_win_gilded_gable_1x1", [1, 6], 3),
            p("m056_prop_temple_banner_2x1", 3, 4),
            *win_row("m056_win_gilded_gable_1x1", [1, 6], 5),
            p("m056_door_wat_portal_2x1", 3, 6),
            *win_row("sea_win_arched", [1, 6], 6),
        ],
    })

    # 20. Grand Gilded Wat Complex Hall (14x12)
    # Landmark Wat Phra Kaew / Grand Palace royal temple complex: lush stepped courtyard cloister with
    # twin flanking gilded chedi stupas, soaring double-eave royal crimson-terracotta sanctuary crowned
    # by the golden Mondop spire & chofah horns, and dual ceremonial portals (Wat portal + Paduraksa gate).
    buildings.append({
        "id": "m056_grand_gilded_wat_complex",
        "nameKo": "대형 황금 왓 대사원 복합관",
        "nameEn": "Grand Gilded Wat Complex Hall",
        "category": "culture",
        "style": "sea",
        "interior": "temple_complex",
        "width": 14,
        "height": 12,
        "doorEvents": [
            {"x": 4, "y": 11, "w": 2, "h": 1},
            {"x": 8, "y": 11, "w": 2, "h": 1},
        ],
        "tags": ["대사원", "왓프라깨우", "황금사원", "랜드마크", "복합사원", "grand-wat", "wat-phra-kaew", "temple-complex", "landmark"],
        "stamps": [
            # Full-width stepped tropical garden cloister terrace (3-row garden deck y=5..8)
            *flat_deck("sea_deck_garden", 0, 5, 14, 3),
            *wall_block("gl_wall_civic_white", 0, 8, 14, 2, ground=False),
            *wall_block("gl_wall_sandstone", 0, 10, 14, 2, ground=True),
            # Twin flanking sacred gilded chedi stupas & courtyard palms grounded on solid garden deck
            p("m056_prop_chedi_stupa_2x2", 1, 5),
            p("m056_prop_chedi_stupa_2x2", 11, 5),
            p("sea_prop_palm_planter_1x1", 0, 7),
            p("sea_prop_palm_planter_1x1", 13, 7),
            # Soaring central double-tiered royal Wat sanctuary (x=3..11)
            *sloped_roof("sea_roof_terra", 3, 3, 8, 2),
            *wall_block("gl_wall_civic_white", 3, 5, 8, 3, ground=False),
            *sloped_roof("sea_roof_tin_red", 4, 0, 6, 3),
            *wall_block("gl_wall_civic_white", 4, 3, 6, 1, ground=False),
            # Royal golden Mondop spire + flanking chofah ridge horns on solid crimson top roof
            p("sea_prop_spire_2x2", 6, 0),
            p("m056_prop_chofah_ridge_2x1", 4, 0),
            p("m056_prop_chofah_ridge_2x1", 8, 0),
            # Upper sanctuary gilded gable clerestory & banners
            *win_row("m056_win_gilded_gable_1x1", [5, 8], 3),
            p("m056_prop_temple_banner_2x1", 6, 3),
            *win_row("m056_win_gilded_gable_1x1", [4, 6, 7, 9], 6),
            p("m056_prop_temple_banner_2x1", 4, 7),
            p("m056_prop_temple_banner_2x1", 8, 7),
            # Cloister gallery facade with rich Southeast Asian rhythmic fenestration
            *win_row("m056_win_gilded_gable_1x1", [1, 2, 11, 12], 8),
            p("gl_sign_civic_2x1", 6, 8),
            p("m056_prop_temple_banner_2x1", 1, 9),
            p("m056_prop_temple_banner_2x1", 11, 9),
            *win_row("sea_win_arched", [4, 5, 8, 9], 10),
            p("m056_prop_temple_banner_2x1", 6, 10),
            # Dual grand ceremonial entrances flush on bottom row (y=11)
            p("m056_door_wat_portal_2x1", 4, 11),
            p("m056_door_bali_gate_2x1", 8, 11),
            *win_row("m056_win_gilded_gable_1x1", [1, 2, 11, 12], 11),
        ],
    })

    return buildings


# ---------------------------------------------------------------------------
# Strict Pack Self-Checks (roof depth >= 2, grounded props on solid roof/wall)
# ---------------------------------------------------------------------------

ROOF_PROP_SIZES: dict[str, tuple[int, int]] = {
    "m056_prop_chofah_ridge_2x1": (2, 1),
    "m056_prop_chedi_stupa_2x2": (2, 2),
    "sea_prop_spire_2x2": (2, 2),
    "sea_prop_palm_planter_1x1": (1, 1),
    "sea_prop_solar_2x1": (2, 1),
    "sea_prop_penthouse_2x2": (2, 2),
    "sea_prop_water_tank": (1, 1),
    "sea_prop_ac_unit": (1, 1),
    "sea_prop_sat_dish": (1, 1),
    "gl_prop_dome_2x2": (2, 2),
    "gl_prop_skylight_2x1": (2, 1),
    "gl_prop_solar_2x1": (2, 1),
    "gl_prop_penthouse_2x2": (2, 2),
}

WALL_OVERLAY_SIZES: dict[str, tuple[int, int]] = {
    "m056_prop_temple_banner_2x1": (2, 1),
    "m056_door_wat_portal_2x1": (2, 1),
    "m056_door_bali_gate_2x1": (2, 1),
    "m056_win_gilded_gable_1x1": (1, 1),
    "sea_door_fivefoot_2x1": (2, 1),
    "sea_door_shutter_2x1": (2, 1),
    "sea_door_teak_2x1": (2, 1),
    "sea_door_glass_2x1": (2, 1),
    "sea_door_wood_1x1": (1, 1),
    "gl_door_civic_2x1": (2, 1),
    "gl_door_souq_2x1": (2, 1),
    "gl_door_terminal_2x1": (2, 1),
    "gl_door_apt_1x1": (1, 1),
    "sea_win_louver": (1, 1),
    "sea_win_breeze": (1, 1),
    "sea_win_arched": (1, 1),
    "sea_win_balc": (1, 1),
    "sea_win_casement_lit": (1, 1),
    "sea_win_shop_2x1": (2, 1),
    "gl_win_mashrabiya": (1, 1),
    "gl_win_arched": (1, 1),
    "gl_win_ribbon": (1, 1),
    "gl_win_casement": (1, 1),
    "gl_win_casement_lit": (1, 1),
    "gl_win_shop_2x1": (2, 1),
    "sea_awning_tarp_blue_2x1": (2, 1),
    "sea_awning_tarp_orange_2x1": (2, 1),
    "sea_awning_striped_2x1": (2, 1),
    "gl_awning_teal_2x1": (2, 1),
    "gl_awning_blue_2x1": (2, 1),
    "gl_awning_red_2x1": (2, 1),
    "sea_sign_market_2x1": (2, 1),
    "sea_sign_vert_1x2": (1, 2),
    "gl_sign_civic_2x1": (2, 1),
}


def validate_specs(buildings: list[dict[str, Any]]) -> None:
    assert len(buildings) == 20, f"Expected 20 buildings, got {len(buildings)}"
    for b in buildings:
        bid = b["id"]
        w, h = int(b["width"]), int(b["height"])
        assert 6 <= w <= 14, f"{bid}: width {w} outside 6..14"
        assert 6 <= h <= 12, f"{bid}: height {h} outside 6..12"
        expanded = [st for op in b["stamps"] for st in _expand_macro(op)]
        top_layer: dict[tuple[int, int], str] = {}
        roof_cells_any: set[tuple[int, int]] = set()
        door_positions: set[tuple[int, int]] = set()

        for st in expanded:
            pid = st["part"]
            sx, sy = int(st["x"]), int(st["y"])
            if "_roof_" in pid or "_deck_" in pid:
                top_layer[(sx, sy)] = "roof"
                roof_cells_any.add((sx, sy))
            elif "_wall_" in pid:
                top_layer[(sx, sy)] = "wall"
            if "_door_" in pid:
                door_positions.add((sx, sy))

        roof_rows = {y for _, y in roof_cells_any}
        assert len(roof_rows) >= 2, f"{bid}: roof rows {sorted(roof_rows)} < 2"

        for st in expanded:
            pid = st["part"]
            sx, sy = int(st["x"]), int(st["y"])
            if pid in ROOF_PROP_SIZES:
                pw, ph = ROOF_PROP_SIZES[pid]
                for dy in range(ph):
                    for dx in range(pw):
                        cell = (sx + dx, sy + dy)
                        assert top_layer.get(cell) == "roof", (
                            f"{bid}: rooftop prop {pid} cell {cell} is NOT on a solid top roof cell (found {top_layer.get(cell)})!"
                        )
            elif pid in WALL_OVERLAY_SIZES:
                pw, ph = WALL_OVERLAY_SIZES[pid]
                for dy in range(ph):
                    for dx in range(pw):
                        cell = (sx + dx, sy + dy)
                        assert top_layer.get(cell) == "wall", (
                            f"{bid}: wall overlay {pid} cell {cell} is NOT on a solid top wall cell (found {top_layer.get(cell)})!"
                        )

        for dev in b["doorEvents"]:
            dx, dy = int(dev["x"]), int(dev["y"])
            dh = int(dev.get("h", 1))
            assert dy + dh == h, f"{bid}: doorEvent not flush on bottom row"
            assert (dx, dy) in door_positions, f"{bid}: doorEvent ({dx},{dy}) has no matching door stamp"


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
