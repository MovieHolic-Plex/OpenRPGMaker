"""Global Modern 2,000 Pack `m028_cn_temple_garden` (China — Urban Temples, Garden Pavilions & Heritage Cultural Halls).

Generates:
- 6 bespoke `m028_*` 16px modular parts saved to
  `tiledata/modern-city/global2000/packs/m028_cn_temple_garden/parts/`:
  1. `m028_prop_chiwen_ridge_2x1`  — Imperial Chinese glazed-gold dragon chiwen ridge crest & flaming lotus finial (2x1)
  2. `m028_prop_octa_cap_2x2`      — Suzhou octagonal-inspired ibushi-grey flying-eave pavilion cupola crown (2x2)
  3. `m028_door_temple_gate_2x1`   — Monumental vermilion temple portal with teal-gold dougong lintel, drum stones & incense sanctuary (2x1)
  4. `m028_door_moon_gate_2x1`     — Classical Suzhou scholar-garden circular moon gate with bamboo courtyard glimpse (2x1)
  5. `m028_win_moon_lattice_1x1`   — Classical Suzhou circular flower-lattice leaking window (`漏窗`) (1x1)
  6. `m028_prop_veranda_rail_2x1`  — Traditional vermilion carved meirenkao veranda balustrade with palace lanterns (2x1)
- 20 distinct modern urban Chinese temples, garden pavilions & heritage cultural halls
  (widths 6..14, heights 6..12), compiled with
  `build_modern_pack("m028_cn_temple_garden", "m028", "cn", "중국 사찰·정원·전통 문화관 20종", buildings)`.

Run:
    PYTHONPATH=harness/building-gen python3 scripts/content/modern-bgen-v2/packs/m028_cn_temple_garden.py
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

PACK_ID = "m028_cn_temple_garden"
PACK_CODE = "m028"
REGION = "cn"
PACK_TITLE = "중국 사찰·정원·전통 문화관 20종"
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
# 6 Bespoke Chinese Temple & Garden Parts (`m028_*`)
# ---------------------------------------------------------------------------

def make_m028_prop_chiwen_ridge_2x1() -> Image.Image:
    """32x16 Chinese temple main ridge ornament: twin upturned chiwen dragon finials + flaming lotus pearl."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    rt_out, rt_lo, rt_md = rc("rooftile", 0), rc("rooftile", 3), rc("rooftile", 4)
    y_lo, y_md, y_hi, y_top = rc("yellow", 2), rc("yellow", 3), rc("yellow", 4), rc("yellow", 5)
    r_out, r_dk, r_md, r_hi = rc("red", 0), rc("red", 1), rc("red", 3), rc("red", 4)
    t_md, t_hi = rc("teal", 3), rc("teal", 4)

    # Grounded ornamental roof ridge beam flush along bottom (y=10..16, x=1..31)
    _fill(im, 1, 10, 31, 16, rt_out)
    _fill(im, 2, 11, 30, 12, y_top)
    _fill(im, 2, 12, 30, 14, y_hi)
    _fill(im, 2, 14, 30, 15, rt_lo)
    # Jade-teal & crimson imperial lotus relief frieze along ridge face
    for bx in range(6, 26, 4):
        _set(im, bx, 12, t_hi)
        _set(im, bx + 1, 12, t_md)
        _set(im, bx + 2, 13, r_md)

    # Left upturned chiwen dragon-tail finial (x=1..7, y=4..11)
    _fill(im, 2, 6, 7, 11, rt_out)
    _fill(im, 1, 4, 5, 8, rt_out)
    _fill(im, 2, 5, 4, 7, y_top)
    _set(im, 3, 4, y_top)
    _fill(im, 3, 7, 6, 10, y_hi)
    _set(im, 4, 8, r_hi)
    _set(im, 5, 9, t_hi)

    # Right upturned chiwen dragon-tail finial (x=25..31, y=4..11)
    _fill(im, 25, 6, 30, 11, rt_out)
    _fill(im, 27, 4, 31, 8, rt_out)
    _fill(im, 28, 5, 30, 7, y_hi)
    _set(im, 28, 4, y_top)
    _fill(im, 26, 7, 29, 10, y_md)
    _set(im, 27, 8, r_md)
    _set(im, 26, 9, t_md)

    # Central gilded lotus pedestal & flaming sacred baoding pearl (x=12..20, y=1..11)
    _fill(im, 11, 8, 21, 11, r_out)
    _fill(im, 12, 9, 20, 10, r_hi)
    _fill(im, 13, 8, 19, 9, y_top)
    # Lotus stem & twin flames
    _fill(im, 13, 5, 19, 8, rt_out)
    _fill(im, 14, 6, 18, 8, y_hi)
    _fill(im, 14, 3, 18, 6, r_out)
    _fill(im, 15, 2, 17, 6, y_top)
    _set(im, 15, 1, y_top)
    _set(im, 16, 1, r_hi)
    _set(im, 14, 4, r_hi)
    _set(im, 17, 4, r_md)
    _set(im, 15, 4, y_top)
    _set(im, 16, 5, y_lo)
    return im


def make_m028_prop_octa_cap_2x2() -> Image.Image:
    """32x32 Suzhou octagonal-inspired ibushi-grey flying-eave garden pavilion cupola crown."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    ib_out, ib_dk, ib_lo, ib_md, ib_hi, ib_top = (
        rc("ibushi", 0), rc("ibushi", 1), rc("ibushi", 2),
        rc("ibushi", 4), rc("ibushi", 5), rc("ibushi", 7),
    )
    y_out, y_md, y_hi, y_top = rc("rooftile", 0), rc("yellow", 3), rc("yellow", 4), rc("yellow", 5)
    r_out, r_dk, r_md, r_hi = rc("red", 0), rc("red", 1), rc("red", 3), rc("red", 4)
    t_out, t_md, t_hi = rc("teal", 0), rc("teal", 3), rc("teal", 4)
    st_out, st_lo, st_md, st_hi, st_top = (
        rc("stone", 0), rc("stone", 2), rc("stone", 4), rc("stone", 5), rc("stone", 6),
    )
    cav = rc("darkwood", 1)
    glow = rc("orange", 4)

    # 1. Golden bronze lotus gourd spire (x=14..18, y=1..6)
    _fill(im, 15, 1, 17, 6, y_out)
    _set(im, 15, 1, y_top)
    _fill(im, 14, 3, 18, 5, y_out)
    _fill(im, 15, 2, 17, 5, y_hi)
    _set(im, 15, 3, y_top)

    # 2. Faceted octagonal-inspired ibushi-grey sweeping tiled roof with pronounced hip ribs (y=5..17)
    roof_spans = [
        (5, 13, 19),
        (6, 11, 21),
        (7, 9, 23),
        (8, 8, 24),
        (9, 7, 25),
        (10, 5, 27),
        (11, 4, 28),
        (12, 2, 30),
        (13, 1, 31),
        (14, 1, 31),
        (15, 2, 30),
        (16, 4, 28),
    ]
    for y, x0, x1 in roof_spans:
        _fill(im, x0, y, x1, y + 1, ib_out)
        if x1 - x0 > 2:
            # Faceted octagon hip ridge diagonals radiating from (16, 5)
            d = y - 5
            hip_l = 16 - max(1, (d * 2) // 3)
            hip_r = 16 + max(1, (d * 2) // 3)
            for x in range(x0 + 1, x1 - 1):
                if x in (hip_l, hip_r):
                    col = ib_top if x <= 16 else ib_hi
                elif x < hip_l:
                    col = ib_hi if (x + y) % 2 == 0 else ib_md
                elif x > hip_r:
                    col = ib_dk if (x + y) % 2 == 0 else ib_lo
                else:
                    col = ib_md if (x % 2 == 0) else ib_lo
                _set(im, x, y, col)
        # Dramatic flying upturned Suzhou eave tips at y=12..14
        if y == 12:
            _set(im, 1, 12, ib_out)
            _set(im, 2, 12, ib_top)
            _set(im, 30, 12, ib_out)
            _set(im, 29, 12, ib_hi)
        elif y == 13:
            _set(im, 2, 13, ib_top)
            _set(im, 29, 13, ib_hi)

    # Crisp white-stone eave fascia trim + underside shadow (y=15..17)
    _fill(im, 3, 15, 29, 16, ib_top)
    _fill(im, 4, 16, 28, 17, ib_out)

    # 3. Painted jade-teal & gold eave frieze (y=17..19)
    _fill(im, 5, 17, 27, 19, t_out)
    _fill(im, 6, 17, 26, 19, t_md)
    for bx in range(7, 26, 3):
        _set(im, bx, 17, t_hi)
        _set(im, bx + 1, 18, y_hi)

    # 4. Open octagonal pavilion gallery with 4 crimson pillars & glowing central lantern (y=19..27)
    _fill(im, 5, 19, 27, 27, r_out)
    _fill(im, 6, 19, 26, 27, cav)
    # Warm glowing silk lantern hung under center lintel
    _fill(im, 14, 20, 18, 24, r_out)
    _fill(im, 15, 21, 17, 23, glow)
    _set(im, 15, 21, y_top)
    _set(im, 16, 20, y_hi)
    # Four crimson lacquered pavilion columns
    for cx in (6, 11, 19, 24):
        _fill(im, cx, 19, cx + 2, 27, r_md)
        _fill(im, cx, 19, cx + 1, 27, r_hi)
    # Carved wooden meirenkao lattice railings on outer bays
    for rx0, rx1 in ((8, 11), (21, 24)):
        _fill(im, rx0, 23, rx1, 24, r_hi)
        _fill(im, rx0, 24, rx1, 27, r_dk)
        _fill(im, rx0 + 1, 24, rx0 + 2, 27, y_md)

    # 5. Grounded carved Suzhou granite octagonal base plinth & steps (y=27..32)
    _fill(im, 3, 27, 29, 32, st_out)
    _fill(im, 4, 27, 28, 28, st_top)
    _fill(im, 4, 28, 28, 30, st_md)
    _fill(im, 4, 30, 28, 31, st_lo)
    # Central stone steps
    _fill(im, 13, 27, 19, 31, st_hi)
    _fill(im, 14, 28, 18, 29, st_lo)
    _fill(im, 14, 30, 18, 31, st_lo)
    return im


def make_m028_door_temple_gate_2x1() -> Image.Image:
    """32x16 monumental Chinese temple sanctuary portal with dougong frieze, drum-stones & incense glow."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    r_out, r_dk, r_md, r_hi = rc("red", 0), rc("red", 1), rc("red", 3), rc("red", 4)
    t_out, t_md, t_hi = rc("teal", 0), rc("teal", 3), rc("teal", 4)
    y_lo, y_md, y_hi, y_top = rc("rooftile", 3), rc("yellow", 3), rc("yellow", 4), rc("yellow", 5)
    dw_out, dw_lo = rc("darkwood", 0), rc("darkwood", 1)
    or_glow = rc("orange", 4)
    st_out, st_lo, st_md, st_hi, st_top = (
        rc("stone", 0), rc("stone", 1), rc("stone", 3), rc("stone", 5), rc("stone", 6),
    )

    # Outer frame & carved teal/gold dougong bracket lintel (y=0..4)
    _fill(im, 1, 0, 31, 16, r_out)
    _fill(im, 1, 0, 31, 4, t_out)
    _fill(im, 2, 1, 30, 3, t_md)
    for gx in range(3, 29, 3):
        _set(im, gx, 1, t_hi)
        _set(im, gx + 1, 2, y_hi)
    # Centered gilded temple name plaque beneath lintel (x=11..21, y=1..4)
    _fill(im, 11, 1, 21, 4, r_out)
    _fill(im, 12, 1, 20, 3, y_hi)
    _fill(im, 13, 2, 19, 3, r_dk)
    for px in (14, 16, 18):
        _set(im, px, 2, y_top)

    # Twin lacquered vermilion sanctuary columns (x=2..5 & x=27..30, y=4..14)
    for px0 in (2, 27):
        _fill(im, px0, 4, px0 + 3, 14, r_md)
        _fill(im, px0, 4, px0 + 1, 14, r_hi)
        _fill(im, px0 + 2, 4, px0 + 3, 14, r_dk)
        _fill(im, px0, 4, px0 + 3, 5, y_hi)

    # Solemn recessed sanctuary interior with warm altar candlelight & bronze incense cauldron
    _fill(im, 5, 4, 27, 14, dw_lo)
    _fill(im, 6, 5, 26, 11, dw_out)
    # Hanging twin mini red lanterns inside open sanctuary eaves
    for lx in (8, 22):
        _fill(im, lx, 5, lx + 2, 8, r_hi)
        _set(im, lx, 6, or_glow)
        _set(im, lx + 1, 5, y_top)
    # Warm golden bronze incense cauldron + rising ember glow at center (x=13..19, y=8..14)
    _fill(im, 14, 7, 18, 9, or_glow)
    _set(im, 15, 7, y_top)
    _set(im, 16, 6, y_hi)
    _fill(im, 13, 9, 19, 13, y_lo)
    _fill(im, 14, 9, 18, 12, y_md)
    _fill(im, 14, 9, 18, 10, y_top)
    _fill(im, 14, 12, 15, 14, y_lo)
    _fill(im, 17, 12, 18, 14, y_lo)

    # Carved marble drum-stones (`抱鼓石`) flanking portal base (x=5..8 & x=24..27, y=10..14)
    for dx0 in (5, 24):
        _fill(im, dx0, 10, dx0 + 3, 14, st_out)
        _fill(im, dx0 + 1, 11, dx0 + 2, 13, st_top)
        _set(im, dx0, 11, st_hi)
        _set(im, dx0 + 2, 12, st_md)

    # Flush dressed granite temple threshold step (y=14..16)
    _fill(im, 1, 14, 31, 15, st_top)
    _fill(im, 4, 14, 28, 15, st_hi)
    _fill(im, 1, 15, 31, 16, st_lo)
    return im


def make_m028_door_moon_gate_2x1() -> Image.Image:
    """32x16 classical Suzhou garden circular Moon Gate (`月洞门`) with bamboo courtyard glimpse."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    w_lo, w_md, w_hi, w_top = rc("white", 2), rc("white", 3), rc("white", 5), rc("white", 6)
    st_out, st_lo, st_md, st_hi, st_top = (
        rc("stone", 0), rc("stone", 1), rc("stone", 3), rc("stone", 5), rc("stone", 6),
    )
    fg_dk, fg_md, fg_hi, fg_top = (
        rc("foliage", 1), rc("foliage", 3), rc("foliage", 4), rc("foliage", 5),
    )
    gr_hi = rc("green", 4)
    cr_hi, cr_md = rc("cream", 6), rc("cream", 4)

    # Suzhou whitewashed masonry surround with grey coping tile strip at top (x=2..30, y=0..14)
    _fill(im, 2, 0, 30, 14, st_out)
    _fill(im, 3, 1, 29, 14, w_hi)
    _fill(im, 3, 1, 29, 2, w_top)
    _fill(im, 2, 0, 30, 1, st_md)  # grey tile coping top

    # Circular grey-stone Moon Gate arch ring centered at (15.5, 8.5), outer radius ~6.8, inner ~5.2
    cx, cy = 15.5, 8.5
    for y in range(1, 14):
        for x in range(4, 28):
            dist2 = (x - cx) ** 2 + (y - cy) ** 2
            if dist2 <= 25.0:
                # Inner sunlit scholar garden view: warm sunlit courtyard + graceful bamboo stalks
                if y >= 11:
                    col = cr_md if (x + y) % 2 == 0 else cr_hi
                elif x in (11, 12, 19, 20):
                    col = fg_hi if y % 3 != 0 else gr_hi
                elif (x in (13, 18) and y in (5, 6, 8, 9)) or (x in (14, 17) and y in (4, 5)):
                    col = fg_top
                elif y <= 5:
                    col = fg_dk
                else:
                    col = fg_md if (x + y) % 3 == 0 else fg_dk
                _set(im, x, y, col)
            elif dist2 <= 43.0:
                # Carved grey-granite circular moon-gate trim ring
                if dist2 >= 36.0:
                    col = st_out
                elif y < 8 and x < 16:
                    col = st_top
                elif y < 10:
                    col = st_hi
                else:
                    col = st_md
                _set(im, x, y, col)
            else:
                # Subtle white-plaster shading near outer corners
                if x <= 5 or y >= 12:
                    _set(im, x, y, w_md)
                elif x >= 26:
                    _set(im, x, y, w_lo)

    # Flush dressed granite flagstone threshold at bottom row (y=14..16)
    _fill(im, 1, 14, 31, 15, st_top)
    _fill(im, 8, 14, 24, 15, st_hi)
    _fill(im, 1, 15, 31, 16, st_lo)
    return im


def make_m028_win_moon_lattice_1x1() -> Image.Image:
    """16x16 classical Suzhou circular flower-lattice leaking window (`漏窗 / 花窗`)."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    st_out, st_lo, st_md, st_hi, st_top = (
        rc("stone", 0), rc("stone", 1), rc("stone", 3), rc("stone", 5), rc("stone", 6),
    )
    dw_lo, dw_md = rc("darkwood", 1), rc("darkwood", 3)
    cd_md, cd_hi = rc("cedar", 3), rc("cedar", 5)
    cr_md, cr_hi = rc("cream", 4), rc("cream", 6)
    yl_hi = rc("yellow", 4)

    # Circular carved stone oculus surround centered at (7.5, 7.5)
    cx, cy = 7.5, 7.5
    for y in range(1, 15):
        for x in range(1, 15):
            d2 = (x - cx) ** 2 + (y - cy) ** 2
            if d2 <= 21.0:
                # Warm translucent paper / shadowed garden aperture
                if d2 <= 6.5:
                    col = cr_hi
                elif y <= 5:
                    col = cr_md
                else:
                    col = dw_lo if (x + y) % 2 == 0 else cr_md
                _set(im, x, y, col)
            elif d2 <= 38.0:
                if d2 >= 31.0:
                    col = st_out
                elif y < 7 and x < 8:
                    col = st_top
                elif y < 9:
                    col = st_hi
                else:
                    col = st_md
                _set(im, x, y, col)

    # Delicate geometric Suzhou wooden fretwork cross + octagonal diamond lattice inside circle
    for k in range(3, 13):
        _set(im, 7, k, dw_md)
        _set(im, 8, k, cd_md)
        _set(im, k, 7, dw_md)
        _set(im, k, 8, cd_md)
    for dx, dy in ((5, 5), (10, 5), (5, 10), (10, 10), (6, 4), (9, 4), (6, 11), (9, 11)):
        _set(im, dx, dy, cd_hi)
    # Warm golden flower-medallion center
    _set(im, 7, 7, yl_hi)
    _set(im, 8, 8, yl_hi)

    # Compact stone drip-sill anchored along bottom rim (y=13..15)
    _fill(im, 4, 13, 12, 14, st_hi)
    _fill(im, 3, 14, 13, 15, st_lo)
    return im


def make_m028_prop_veranda_rail_2x1() -> Image.Image:
    """32x16 traditional Chinese vermilion carved veranda balustrade (`朱红栏杆`) with palace lanterns."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    r_out, r_dk, r_md, r_hi = rc("red", 0), rc("red", 1), rc("red", 3), rc("red", 4)
    t_out, t_md, t_hi = rc("teal", 0), rc("teal", 3), rc("teal", 4)
    y_md, y_hi, y_top = rc("yellow", 3), rc("yellow", 4), rc("yellow", 5)
    or_glow = rc("orange", 4)
    st_lo, st_hi = rc("stone", 1), rc("stone", 5)

    # Top vermilion handrail & carved newel caps (y=4..7, x=0..32)
    _fill(im, 0, 4, 32, 7, r_out)
    _fill(im, 1, 5, 31, 6, r_hi)
    # Raised golden lotus post finials at x=1..4, 14..18, 28..31
    for px0 in (1, 15, 28):
        _fill(im, px0, 2, px0 + 3, 6, r_out)
        _fill(im, px0 + 1, 3, px0 + 2, 5, y_top)
        _set(im, px0 + 1, 2, y_hi)

    # Twin glowing palace lantern globes mounted on left/right inner posts (x=6..10 & x=22..26, y=2..7)
    for lx in (6, 22):
        _fill(im, lx, 2, lx + 4, 7, r_out)
        _fill(im, lx + 1, 3, lx + 3, 6, or_glow)
        _set(im, lx + 1, 3, y_top)
        _set(im, lx + 2, 4, r_hi)

    # Carved wooden Wanzi/fretwork balustrade rails (y=7..13)
    _fill(im, 1, 7, 31, 13, r_out)
    _fill(im, 2, 7, 30, 12, r_dk)
    # Vertical crimson balusters + jade-teal & gold diamond fret accents
    for bx in range(2, 30, 4):
        _fill(im, bx, 7, bx + 2, 12, r_md)
        _set(im, bx, 7, r_hi)
        _set(im, bx, 9, y_md)
        if bx + 2 < 29:
            _set(im, bx + 2, 8, t_hi)
            _set(im, bx + 3, 9, t_md)
            _set(im, bx + 2, 10, t_hi)

    # Lower painted jade-teal beam fascia & stone floor sill (y=12..16)
    _fill(im, 0, 12, 32, 14, t_out)
    _fill(im, 1, 12, 31, 13, t_md)
    for tx in range(3, 30, 4):
        _set(im, tx, 12, t_hi)
        _set(im, tx + 1, 13, y_hi)
    _fill(im, 0, 14, 32, 15, st_hi)
    _fill(im, 0, 15, 32, 16, st_lo)
    return im


def build_bespoke_parts() -> dict[str, dict[str, int]]:
    """Build, verify, and persist all 6 bespoke `m028_*` parts."""
    specs = {
        "m028_prop_chiwen_ridge_2x1": make_m028_prop_chiwen_ridge_2x1(),
        "m028_prop_octa_cap_2x2": make_m028_prop_octa_cap_2x2(),
        "m028_door_temple_gate_2x1": make_m028_door_temple_gate_2x1(),
        "m028_door_moon_gate_2x1": make_m028_door_moon_gate_2x1(),
        "m028_win_moon_lattice_1x1": make_m028_win_moon_lattice_1x1(),
        "m028_prop_veranda_rail_2x1": make_m028_prop_veranda_rail_2x1(),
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
# 20 Distinct Modern Urban Chinese Temples, Garden Pavilions & Cultural Halls
# ---------------------------------------------------------------------------

def build_20_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Urban Buddhist Hall with Gold-Glazed Roof (12x8)
    # Double-eave imperial gold-glazed Mahavira hall (大雄宝殿) over crimson-brick & stone plinth.
    buildings.append({
        "id": "m028_urban_buddhist_hall",
        "nameKo": "도심 황금기와 대웅전",
        "nameEn": "Urban Buddhist Hall with Gold-Glazed Roof",
        "category": "culture",
        "style": "cn",
        "interior": "temple",
        "width": 12,
        "height": 8,
        "doorEvents": [{"x": 5, "y": 7, "w": 2, "h": 1}],
        "tags": ["사찰", "불교", "대웅전", "황금기와", "중국사찰", "buddhist-temple", "mahavira", "gold-roof", "heritage"],
        "stamps": [
            # Lower full-width temple hall mass (2-row gold roof y=2..4)
            *sloped_roof("cn_roof_gold", 0, 2, 12, 2),
            *wall_block("cn_wall_shikumen", 0, 4, 12, 2, ground=False),
            *wall_block("cn_wall_hutong", 0, 6, 12, 2, ground=True),
            # Raised central sanctuary double-eave crown (x=2..10, 3-row gold roof y=0..3)
            *sloped_roof("cn_roof_gold", 2, 0, 8, 3),
            *wall_block("cn_wall_shikumen", 2, 3, 8, 2, ground=False),
            p("m028_prop_chiwen_ridge_2x1", 5, 0),
            # Upper clerestory fretwork + crimson veranda gallery + lanterns
            *win_row("cn_win_lattice", [3, 5, 6, 8], 4),
            p("m028_prop_veranda_rail_2x1", 1, 5),
            p("m028_prop_veranda_rail_2x1", 9, 5),
            p("cn_sign_gold_red_2x1", 5, 5),
            p("cn_prop_lanterns_2x1", 2, 6),
            p("cn_prop_lanterns_2x1", 8, 6),
            p("m028_door_temple_gate_2x1", 5, 7),
            *win_row("cn_win_lattice", [1, 3, 8, 10], 7),
        ],
    })

    # 2. Taoist Temple Pavilion (10x9)
    # Jade-teal glazed double-tier Taoist sanctuary (道观) with circular oculus windows & chiwen crest.
    buildings.append({
        "id": "m028_taoist_temple_pavilion",
        "nameKo": "도교 청기와 도관 누각",
        "nameEn": "Taoist Temple Pavilion",
        "category": "culture",
        "style": "cn",
        "interior": "temple",
        "width": 10,
        "height": 9,
        "doorEvents": [{"x": 4, "y": 8, "w": 2, "h": 1}],
        "tags": ["도교", "도관", "청기와", "사찰", "누각", "taoist-temple", "daoism", "teal-roof", "pavilion"],
        "stamps": [
            # Lower sanctuary hall (2-row jade-teal roof y=3..5)
            *sloped_roof("gl_roof_teal", 0, 3, 10, 2),
            *wall_block("cn_wall_hutong", 0, 5, 10, 4, ground=True),
            # Raised upper Taoist pavilion tier (x=2..8, 2-row jade-teal roof y=0..2)
            *sloped_roof("gl_roof_teal", 2, 0, 6, 2),
            *wall_block("cn_wall_tonglau", 2, 2, 6, 2, ground=False),
            p("m028_prop_chiwen_ridge_2x1", 4, 0),
            *win_row("m028_win_moon_lattice_1x1", [3, 6], 2),
            p("m028_prop_veranda_rail_2x1", 3, 3),
            p("m028_prop_veranda_rail_2x1", 5, 3),
            *win_row("cn_win_lattice", [1, 3, 6, 8], 6),
            p("cn_prop_lanterns_2x1", 1, 7),
            p("cn_prop_lanterns_2x1", 7, 7),
            p("cn_sign_gold_red_2x1", 4, 7),
            p("m028_door_temple_gate_2x1", 4, 8),
            *win_row("m028_win_moon_lattice_1x1", [1, 8], 8),
        ],
    })

    # 3. Confucius Academy Hall (12x9)
    # Formal Dacheng Confucian academy (文庙·书院): imperial gold roof over scholar colonnade & courtyard terrace.
    buildings.append({
        "id": "m028_confucius_academy_hall",
        "nameKo": "공자 묘·서원 대성전",
        "nameEn": "Confucius Academy Hall",
        "category": "culture",
        "style": "cn",
        "interior": "academy",
        "width": 12,
        "height": 9,
        "doorEvents": [{"x": 5, "y": 8, "w": 2, "h": 1}],
        "tags": ["공자묘", "서원", "대성전", "유교", "문화유산", "confucius", "academy", "wenmiao", "heritage"],
        "stamps": [
            # Full-width grey-tiled scholar terrace plinth (2-row grey roof y=4..6)
            *sloped_roof("cn_roof_grey", 0, 4, 12, 2),
            *wall_block("cn_wall_hutong", 0, 6, 12, 3, ground=True),
            # Raised imperial gold-roofed Dacheng hall (x=1..11, 3-row gold roof y=0..3)
            *sloped_roof("cn_roof_gold", 1, 0, 10, 3),
            *wall_block("cn_wall_shikumen", 1, 3, 10, 2, ground=False),
            p("m028_prop_chiwen_ridge_2x1", 5, 0),
            *win_row("cn_win_lattice", [2, 4, 7, 9], 3),
            p("cn_sign_gold_red_2x1", 5, 6),
            p("m028_prop_veranda_rail_2x1", 1, 6),
            p("m028_prop_veranda_rail_2x1", 9, 6),
            *win_row("cn_win_lattice", [1, 3, 8, 10], 7),
            p("cn_prop_arcade_col_1x1", 4, 8),
            p("cn_prop_arcade_col_1x1", 7, 8),
            p("cn_door_crimson_2x1", 5, 8),
            *win_row("cn_win_arched", [1, 10], 8),
        ],
    })

    # 4. Classical Suzhou Garden Teahouse (9x7)
    # Asymmetric white-plaster & grey-tile Jiangnan teahouse (粉墙黛瓦) with moon gate & flower windows.
    buildings.append({
        "id": "m028_suzhou_garden_teahouse",
        "nameKo": "쑤저우 고전 정원 찻집",
        "nameEn": "Classical Suzhou Garden Teahouse",
        "category": "food",
        "style": "cn",
        "interior": "teahouse",
        "width": 9,
        "height": 7,
        "doorEvents": [{"x": 2, "y": 6, "w": 2, "h": 1}],
        "tags": ["쑤저우", "정원", "찻집", "다실", "강남", "suzhou", "garden-teahouse", "jiangnan", "moon-gate"],
        "stamps": [
            # Right lower veranda tea wing (x=5..9, 2-row grey roof y=2..4)
            *sloped_roof("cn_roof_grey", 5, 2, 4, 2),
            *wall_block("cn_wall_tonglau", 5, 4, 4, 3, ground=True),
            # Left taller main teahouse pavilion (x=0..6, 2-row grey roof y=0..2)
            *sloped_roof("cn_roof_grey", 0, 0, 6, 2),
            *wall_block("gl_wall_civic_white", 0, 2, 6, 5, ground=True),
            # Suzhou circular windows, lakeside veranda rail & Moon Gate entrance
            *win_row("m028_win_moon_lattice_1x1", [1, 4], 3),
            p("m028_prop_veranda_rail_2x1", 6, 4),
            p("cn_prop_lanterns_2x1", 2, 4),
            p("cn_awning_teal_2x1", 6, 5),
            p("m028_door_moon_gate_2x1", 2, 6),
            p("m028_win_moon_lattice_1x1", 6, 6),
        ],
    })

    # 5. Tiered Octagonal-Inspired Roof Pavilion (8x10)
    # 3-tier Jiangnan garden pavilion topped by bespoke octagonal flying-eave cupola on tiled roof deck.
    buildings.append({
        "id": "m028_octagonal_tiered_pavilion",
        "nameKo": "팔각 중층 정자 누각",
        "nameEn": "Tiered Octagonal-Inspired Roof Pavilion",
        "category": "culture",
        "style": "cn",
        "interior": "pavilion",
        "width": 8,
        "height": 10,
        "doorEvents": [{"x": 3, "y": 9, "w": 2, "h": 1}],
        "tags": ["정자", "팔각정", "육각정", "누각", "정원", "octagonal", "hexagonal", "tiered-pavilion", "garden"],
        "stamps": [
            # Base pavilion mass (x=0..8, 2-row grey roof y=6..8, stone base y=8..10)
            *sloped_roof("cn_roof_grey", 0, 6, 8, 2),
            *wall_block("cn_wall_hutong", 0, 8, 8, 2, ground=True),
            # Mid crimson-eaved octagonal gallery (x=1..7, 2-row crimson roof y=3..5, brick gallery y=5..7)
            *sloped_roof("cn_roof_crimson", 1, 3, 6, 2),
            *wall_block("cn_wall_shikumen", 1, 5, 6, 2, ground=False),
            # Top tiled crown deck + crimson-timber lantern drum (x=2..6, deck y=0..2, drum wall y=2..4)
            *flat_deck("cn_deck_tile", 2, 0, 4, 2),
            *wall_block("cn_wall_shikumen", 2, 2, 4, 2, ground=False),
            p("m028_prop_octa_cap_2x2", 3, 0),
            # Veranda balustrades, moon windows, lanterns & grand temple entrance
            p("m028_prop_veranda_rail_2x1", 3, 2),
            p("cn_prop_lanterns_2x1", 3, 3),
            p("m028_prop_veranda_rail_2x1", 3, 5),
            *win_row("m028_win_moon_lattice_1x1", [2, 5], 5),
            p("cn_sign_gold_red_2x1", 3, 6),
            *win_row("m028_win_moon_lattice_1x1", [1, 6], 8),
            p("cn_prop_lanterns_2x1", 3, 8),
            p("m028_door_temple_gate_2x1", 3, 9),
            *win_row("cn_win_lattice", [1, 6], 9),
        ],
    })

    # 6. Crimson Incense Courtyard Gatehouse (10x7)
    # Traditional temple mountain gate (山门): 3-row crimson glazed roof, red lanterns & sanctuary portal.
    buildings.append({
        "id": "m028_crimson_incense_gatehouse",
        "nameKo": "주홍 향로 사찰 산문",
        "nameEn": "Crimson Incense Courtyard Gatehouse",
        "category": "culture",
        "style": "cn",
        "interior": "gatehouse",
        "width": 10,
        "height": 7,
        "doorEvents": [{"x": 4, "y": 6, "w": 2, "h": 1}],
        "tags": ["산문", "사찰문", "향로", "주홍", "전통문", "gatehouse", "incense", "courtyard-gate", "temple"],
        "stamps": [
            *sloped_roof("cn_roof_crimson", 0, 0, 10, 3),
            p("m028_prop_chiwen_ridge_2x1", 4, 0),
            *wall_block("cn_wall_shikumen", 0, 3, 10, 2, ground=False),
            *wall_block("cn_wall_hutong", 0, 5, 10, 2, ground=True),
            *win_row("cn_win_lattice", [1, 8], 4),
            p("cn_sign_gold_red_2x1", 4, 4),
            p("cn_prop_lanterns_2x1", 1, 5),
            p("cn_prop_lanterns_2x1", 7, 5),
            p("m028_door_temple_gate_2x1", 4, 6),
            *win_row("m028_win_moon_lattice_1x1", [1, 8], 6),
        ],
    })

    # 7. Opera Stage Hall (11x8)
    # Historic Chinese Peking-opera theater pavilion (戏楼) with continuous red veranda balcony & dual portals.
    buildings.append({
        "id": "m028_opera_stage_hall",
        "nameKo": "경극·전통 희대 공연관",
        "nameEn": "Opera Stage Hall",
        "category": "culture",
        "style": "cn",
        "interior": "theater",
        "width": 11,
        "height": 8,
        "doorEvents": [
            {"x": 2, "y": 7, "w": 2, "h": 1},
            {"x": 7, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["경극", "희대", "공연관", "전통극장", "오페라", "opera-stage", "theater", "xilou", "cultural"],
        "stamps": [
            *sloped_roof("cn_roof_crimson", 0, 0, 11, 3),
            p("m028_prop_chiwen_ridge_2x1", 4, 0),
            *wall_block("cn_wall_shikumen", 0, 3, 11, 3, ground=False),
            *wall_block("cn_wall_tonglau", 0, 6, 11, 2, ground=True),
            # Upper stage gallery with glowing lanterns & veranda balustrade
            *win_row("cn_win_lattice", [1, 3, 7, 9], 4),
            p("cn_sign_gold_red_2x1", 4, 4),
            p("m028_prop_veranda_rail_2x1", 1, 5),
            p("m028_prop_veranda_rail_2x1", 4, 5),
            p("m028_prop_veranda_rail_2x1", 8, 5),
            p("cn_prop_lanterns_2x1", 2, 6),
            p("cn_prop_lanterns_2x1", 7, 6),
            p("cn_door_crimson_2x1", 2, 7),
            p("cn_door_crimson_2x1", 7, 7),
            p("cn_prop_arcade_col_1x1", 5, 7),
        ],
    })

    # 8. Calligraphy & Painting Museum (11x8)
    # Contemporary Suzhou-inspired museum (书画美术馆): grey tile roofs framing a sunlit modern glass gallery.
    buildings.append({
        "id": "m028_calligraphy_painting_museum",
        "nameKo": "서화·수묵 미술관",
        "nameEn": "Calligraphy & Painting Museum",
        "category": "culture",
        "style": "cn",
        "interior": "museum",
        "width": 11,
        "height": 8,
        "doorEvents": [{"x": 4, "y": 7, "w": 2, "h": 1}],
        "tags": ["서화", "수묵화", "미술관", "박물관", "현대중국", "calligraphy", "painting", "museum", "gallery"],
        "stamps": [
            # Full-width white stone museum wings with 2-row grey tile roof (y=2..4)
            *sloped_roof("cn_roof_grey", 0, 2, 11, 2),
            *wall_block("gl_wall_civic_white", 0, 4, 11, 4, ground=True),
            # Central raised skylight gallery block (x=3..8, 2-row grey roof y=0..2, glass atrium y=2..6)
            *sloped_roof("cn_roof_grey", 3, 0, 5, 2),
            *wall_block("cn_wall_glass", 3, 2, 5, 4, ground=False),
            *win_row("cn_win_ribbon", [4, 5, 6], 3),
            *win_row("m028_win_moon_lattice_1x1", [1, 9], 5),
            p("gl_sign_civic_2x1", 4, 6),
            p("gl_door_civic_2x1", 4, 7),
            p("cn_win_shop_2x1", 1, 7),
            p("cn_win_shop_2x1", 8, 7),
        ],
    })

    # 9. Traditional Pharmacy Hall (8x7)
    # Historic Chinese herbal medicine hall (老字号中药堂): grey roof, red-gold plaque & apothecary display.
    buildings.append({
        "id": "m028_traditional_pharmacy_hall",
        "nameKo": "전통 한약방·당약국",
        "nameEn": "Traditional Pharmacy Hall",
        "category": "commercial",
        "style": "cn",
        "interior": "pharmacy",
        "width": 8,
        "height": 7,
        "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}],
        "tags": ["한약방", "당약국", "전통약국", "노포", "상점", "pharmacy", "tcm", "herbal", "heritage-shop"],
        "stamps": [
            *sloped_roof("cn_roof_grey", 0, 0, 8, 2),
            p("m028_prop_chiwen_ridge_2x1", 3, 0),
            *wall_block("cn_wall_shikumen", 0, 2, 8, 3, ground=False),
            *wall_block("cn_wall_hutong", 0, 5, 8, 2, ground=True),
            *win_row("cn_win_lattice", [1, 3, 6], 3),
            p("cn_sign_gold_red_2x1", 3, 4),
            p("cn_prop_lanterns_2x1", 1, 5),
            p("cn_awning_teal_2x1", 4, 5),
            p("cn_door_crimson_2x1", 1, 6),
            p("cn_win_shop_2x1", 4, 6),
        ],
    })

    # 10. Lantern-Street Heritage Shop (6x7)
    # Narrow old-town pedestrian-street souvenir & lantern shop (古街红灯笼老店) with vivid red eaves.
    buildings.append({
        "id": "m028_lantern_street_heritage_shop",
        "nameKo": "홍등가 전통 공예·기념품점",
        "nameEn": "Lantern-Street Heritage Shop",
        "category": "commercial",
        "style": "cn",
        "interior": "shop",
        "width": 6,
        "height": 7,
        "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}],
        "tags": ["홍등가", "전통상점", "기념품점", "고거리", "lantern-street", "heritage-shop", "souvenir"],
        "stamps": [
            *sloped_roof("cn_roof_crimson", 0, 0, 6, 2),
            *wall_block("cn_wall_tonglau", 0, 2, 6, 3, ground=False),
            *wall_block("cn_wall_shikumen", 0, 5, 6, 2, ground=True),
            *win_row("cn_win_lattice", [1, 4], 3),
            p("cn_sign_gold_red_2x1", 2, 4),
            p("cn_prop_lanterns_2x1", 1, 5),
            p("cn_awning_red_2x1", 3, 5),
            p("cn_door_shop_2x1", 1, 6),
            p("m028_win_moon_lattice_1x1", 4, 6),
        ],
    })

    # 11. Riverside Scenic Tower (8x12)
    # 3-tier golden-roofed riverside landmark belvedere (黄鹤楼/岳阳楼-inspired tower) with crimson verandas.
    buildings.append({
        "id": "m028_riverside_scenic_tower",
        "nameKo": "강변 고루 전망 누각",
        "nameEn": "Riverside Scenic Tower",
        "category": "culture",
        "style": "cn",
        "interior": "tower",
        "width": 8,
        "height": 12,
        "doorEvents": [{"x": 3, "y": 11, "w": 2, "h": 1}],
        "tags": ["강변", "전망대", "고루", "누각", "랜드마크", "riverside-tower", "scenic-tower", "pagoda", "landmark"],
        "stamps": [
            # Tier 1 base fortress plinth (x=0..8, 2-row gold roof y=7..9, stone base y=9..12)
            *sloped_roof("cn_roof_gold", 0, 7, 8, 2),
            *wall_block("cn_wall_hutong", 0, 9, 8, 3, ground=True),
            # Tier 2 middle sightseeing gallery (x=1..7, 2-row gold roof y=3..5, brick gallery y=5..8)
            *sloped_roof("cn_roof_gold", 1, 3, 6, 2),
            *wall_block("cn_wall_shikumen", 1, 5, 6, 3, ground=False),
            # Tier 3 crowning belvedere (x=2..6, 2-row gold roof y=0..2, timber tower y=2..4)
            *sloped_roof("cn_roof_gold", 2, 0, 4, 2),
            *wall_block("cn_wall_shikumen", 2, 2, 4, 2, ground=False),
            p("m028_prop_chiwen_ridge_2x1", 3, 0),
            # Stacked viewing balustrades & lattice windows
            p("m028_prop_veranda_rail_2x1", 3, 2),
            *win_row("cn_win_lattice", [2, 5], 5),
            p("m028_prop_veranda_rail_2x1", 3, 6),
            p("cn_sign_gold_red_2x1", 3, 9),
            *win_row("m028_win_moon_lattice_1x1", [1, 6], 10),
            p("m028_door_temple_gate_2x1", 3, 11),
            p("cn_prop_arcade_col_1x1", 1, 11),
            p("cn_prop_arcade_col_1x1", 6, 11),
        ],
    })

    # 12. Lotus-Garden Veranda Hall (11x7)
    # Waterside Shuixie lotus pavilion (荷花水榭) with jade-teal double roof, continuous veranda & moon gate.
    buildings.append({
        "id": "m028_lotus_garden_veranda_hall",
        "nameKo": "연못 정원 수榭 회랑관",
        "nameEn": "Lotus-Garden Veranda Hall",
        "category": "culture",
        "style": "cn",
        "interior": "pavilion",
        "width": 11,
        "height": 7,
        "doorEvents": [{"x": 4, "y": 6, "w": 2, "h": 1}],
        "tags": ["연못", "연꽃", "정원", "회랑", "수사", "lotus-garden", "veranda", "shuixie", "pavilion"],
        "stamps": [
            # Full-width waterside pavilion (2-row jade-teal roof y=1..3)
            *sloped_roof("gl_roof_teal", 0, 1, 11, 2),
            *wall_block("gl_wall_civic_white", 0, 3, 11, 2, ground=False),
            *wall_block("cn_wall_tonglau", 0, 5, 11, 2, ground=True),
            # Raised central viewing clerestory (x=3..8, 2-row jade-teal roof y=0..2)
            *sloped_roof("gl_roof_teal", 3, 0, 5, 2),
            *win_row("m028_win_moon_lattice_1x1", [1, 3, 7, 9], 4),
            p("cn_prop_lanterns_2x1", 4, 4),
            p("m028_prop_veranda_rail_2x1", 1, 5),
            p("m028_prop_veranda_rail_2x1", 8, 5),
            p("m028_door_moon_gate_2x1", 4, 6),
            *win_row("cn_win_lattice", [1, 8], 6),
        ],
    })

    # 13. Bamboo-Court Cultural Center (10x8)
    # Modern urban Chinese cultural center with lush rooftop garden deck, pavilion crown & twin skylights.
    buildings.append({
        "id": "m028_bamboo_court_cultural_center",
        "nameKo": "죽림 중정 문화센터",
        "nameEn": "Bamboo-Court Cultural Center",
        "category": "civic",
        "style": "cn",
        "interior": "civic",
        "width": 10,
        "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 5, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["죽림", "대나무", "문화센터", "중정", "옥상정원", "bamboo-court", "cultural-center", "rooftop-garden"],
        "stamps": [
            # 3-row lush rooftop garden terrace (y=0..3) with grounded pavilion & skylights
            *flat_deck("cn_deck_garden", 0, 0, 10, 3),
            p("cn_prop_pavilion_2x2", 4, 0),
            p("gl_prop_skylight_2x1", 1, 1),
            p("gl_prop_skylight_2x1", 7, 1),
            # Crisp modern stone & glass lower gallery
            *wall_block("gl_wall_civic_white", 0, 3, 10, 3, ground=False),
            *wall_block("cn_wall_hutong", 0, 6, 10, 2, ground=True),
            *win_row("cn_win_ribbon", [1, 2, 4, 5, 7, 8], 4),
            *win_row("m028_win_moon_lattice_1x1", [1, 8], 5),
            p("gl_sign_civic_2x1", 4, 6),
            p("m028_door_moon_gate_2x1", 1, 7),
            p("gl_door_civic_2x1", 5, 7),
            p("cn_win_lattice", 8, 7),
        ],
    })

    # 14. Bell & Drum Heritage Tower (9x11)
    # Xi'an / Beijing-style monumental Bell & Drum Tower (钟鼓楼): stone bastion + crimson double-eave belfry.
    buildings.append({
        "id": "m028_bell_drum_heritage_tower",
        "nameKo": "종루·고루 전통 누각",
        "nameEn": "Bell & Drum Heritage Tower",
        "category": "culture",
        "style": "cn",
        "interior": "tower",
        "width": 9,
        "height": 11,
        "doorEvents": [{"x": 3, "y": 10, "w": 2, "h": 1}],
        "tags": ["종루", "고루", "누각", "전통탑", "랜드마크", "bell-tower", "drum-tower", "zhonggulou", "heritage"],
        "stamps": [
            # Massive stone bastion plinth (x=0..9, 2-row grey roof apron y=5..7, ashlar masonry y=7..11)
            *sloped_roof("cn_roof_grey", 0, 5, 9, 2),
            *wall_block("cn_wall_hutong", 0, 7, 9, 4, ground=True),
            # Raised crimson-roofed timber belfry (x=1..8, 3-row crimson roof y=0..3, crimson hall y=3..6)
            *sloped_roof("cn_roof_crimson", 1, 0, 7, 3),
            *wall_block("cn_wall_shikumen", 1, 3, 7, 3, ground=False),
            p("m028_prop_chiwen_ridge_2x1", 3, 0),
            # Upper belfry gallery & stone bastion arch
            *win_row("cn_win_lattice", [2, 4, 6], 4),
            p("m028_prop_veranda_rail_2x1", 2, 5),
            p("m028_prop_veranda_rail_2x1", 5, 5),
            p("cn_sign_gold_red_2x1", 3, 8),
            p("cn_prop_lanterns_2x1", 1, 9),
            p("cn_prop_lanterns_2x1", 6, 9),
            p("cn_door_shikumen_2x1", 3, 10),
            *win_row("cn_win_arched", [1, 7], 10),
        ],
    })

    # 15. Tea Ceremony Hall (8x7)
    # Refined traditional tea-culture sanctuary (茶道文化馆): 3-row grey roof, cream plaster & moon gate.
    buildings.append({
        "id": "m028_tea_ceremony_hall",
        "nameKo": "다도 예절·차문화관",
        "nameEn": "Tea Ceremony Hall",
        "category": "culture",
        "style": "cn",
        "interior": "teahouse",
        "width": 8,
        "height": 7,
        "doorEvents": [{"x": 3, "y": 6, "w": 2, "h": 1}],
        "tags": ["다도", "차문화관", "찻집", "전통문화", "tea-ceremony", "tea-hall", "chadao", "cultural"],
        "stamps": [
            *sloped_roof("cn_roof_grey", 0, 0, 8, 3),
            *wall_block("cn_wall_tonglau", 0, 3, 8, 2, ground=False),
            *wall_block("gl_wall_civic_white", 0, 5, 8, 2, ground=True),
            *win_row("m028_win_moon_lattice_1x1", [1, 6], 3),
            p("m028_prop_veranda_rail_2x1", 3, 4),
            p("cn_awning_teal_2x1", 1, 5),
            p("cn_awning_teal_2x1", 5, 5),
            p("m028_door_moon_gate_2x1", 3, 6),
            *win_row("cn_win_lattice", [1, 6], 6),
        ],
    })

    # 16. Ancestral Clan Hall (10x8)
    # Dignified Lingnan / Cantonese clan temple (宗祠) with stepped grey-tile hall & red-gold shrine doors.
    buildings.append({
        "id": "m028_ancestral_clan_hall",
        "nameKo": "종친 사당·조상 전각",
        "nameEn": "Ancestral Clan Hall",
        "category": "culture",
        "style": "cn",
        "interior": "temple",
        "width": 10,
        "height": 8,
        "doorEvents": [{"x": 4, "y": 7, "w": 2, "h": 1}],
        "tags": ["사당", "종친회관", "조상전각", "전통건축", "ancestral-hall", "clan-hall", "zongci", "heritage"],
        "stamps": [
            # Lower full-width courtyard hall (2-row grey roof y=2..4)
            *sloped_roof("cn_roof_grey", 0, 2, 10, 2),
            *wall_block("cn_wall_hutong", 0, 4, 10, 4, ground=True),
            # Raised central clan shrine roof (x=2..8, 3-row grey roof y=0..3)
            *sloped_roof("cn_roof_grey", 2, 0, 6, 3),
            p("m028_prop_chiwen_ridge_2x1", 4, 0),
            *win_row("cn_win_lattice", [1, 3, 6, 8], 5),
            p("cn_sign_gold_red_2x1", 4, 5),
            p("cn_prop_lanterns_2x1", 1, 6),
            p("cn_prop_lanterns_2x1", 7, 6),
            p("cn_prop_arcade_col_1x1", 3, 7),
            p("cn_prop_arcade_col_1x1", 6, 7),
            p("cn_door_crimson_2x1", 4, 7),
            *win_row("m028_win_moon_lattice_1x1", [1, 8], 7),
        ],
    })

    # 17. Jade & Lacquerware Gallery (9x8)
    # Upscale heritage craft museum (玉器漆器馆): jade-teal roof, light stone upper gallery & crimson brick base.
    buildings.append({
        "id": "m028_jade_lacquerware_gallery",
        "nameKo": "옥기·칠기 전통 갤러리",
        "nameEn": "Jade & Lacquerware Gallery",
        "category": "culture",
        "style": "cn",
        "interior": "gallery",
        "width": 9,
        "height": 8,
        "doorEvents": [{"x": 2, "y": 7, "w": 2, "h": 1}],
        "tags": ["옥기", "칠기", "갤러리", "공예관", "전통예술", "jade", "lacquerware", "gallery", "craft"],
        "stamps": [
            *sloped_roof("gl_roof_teal", 0, 0, 9, 2),
            *wall_block("cn_wall_xiaoqu", 0, 2, 9, 3, ground=False),
            *wall_block("cn_wall_shikumen", 0, 5, 9, 3, ground=True),
            *win_row("cn_win_arched", [1, 4, 7], 3),
            *win_row("m028_win_moon_lattice_1x1", [2, 6], 4),
            p("cn_sign_gold_red_2x1", 3, 5),
            p("cn_awning_teal_2x1", 5, 6),
            p("cn_prop_lanterns_2x1", 2, 6),
            p("cn_door_shop_2x1", 2, 7),
            p("cn_win_shop_2x1", 5, 7),
        ],
    })

    # 18. Folk-Art Workshop Hall (8x6)
    # Warm neighborhood folk-craft studio (民俗工艺坊): crimson roof, lit windows & Shikumen arched door.
    buildings.append({
        "id": "m028_folk_art_workshop_hall",
        "nameKo": "민속 공예·전통 공방관",
        "nameEn": "Folk-Art Workshop Hall",
        "category": "culture",
        "style": "cn",
        "interior": "workshop",
        "width": 8,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
        "tags": ["민속공예", "공방", "전통공예", "체험관", "folk-art", "workshop", "artisan", "heritage"],
        "stamps": [
            *sloped_roof("cn_roof_crimson", 0, 0, 8, 2),
            *wall_block("cn_wall_tonglau", 0, 2, 8, 2, ground=False),
            *wall_block("cn_wall_shikumen", 0, 4, 8, 2, ground=True),
            *win_row("cn_win_casement_lit", [1, 3, 6], 3),
            p("cn_prop_lanterns_2x1", 1, 4),
            p("cn_awning_red_2x1", 4, 4),
            p("cn_door_shikumen_2x1", 1, 5),
            p("cn_win_shop_2x1", 4, 5),
        ],
    })

    # 19. Stone-Plinth Heritage Gate (10x8)
    # Monumental old-city wall ceremonial gatehouse (古城门楼): sandstone bastion terrace + gold-roofed watch pavilion.
    buildings.append({
        "id": "m028_stone_plinth_heritage_gate",
        "nameKo": "석조 기단 패루·유적 문루",
        "nameEn": "Stone-Plinth Heritage Gate",
        "category": "culture",
        "style": "cn",
        "interior": "gatehouse",
        "width": 10,
        "height": 8,
        "doorEvents": [{"x": 4, "y": 7, "w": 2, "h": 1}],
        "tags": ["성문", "문루", "패루", "석조기단", "유적", "heritage-gate", "city-gate", "stone-plinth", "landmark"],
        "stamps": [
            # Full-width sandstone wall bastion with 2-row tiled parapet walkway (y=3..5)
            *flat_deck("cn_deck_tile", 0, 3, 10, 2),
            *wall_block("gl_wall_sandstone", 0, 5, 10, 3, ground=True),
            # Surmounting central imperial gold-roofed wooden gate pavilion (x=2..8, 2-row gold roof y=0..2)
            *sloped_roof("cn_roof_gold", 2, 0, 6, 2),
            *wall_block("cn_wall_shikumen", 2, 2, 6, 2, ground=False),
            p("m028_prop_chiwen_ridge_2x1", 4, 0),
            p("m028_prop_veranda_rail_2x1", 4, 3),
            *win_row("cn_win_lattice", [3, 6], 2),
            p("cn_sign_gold_red_2x1", 4, 5),
            p("cn_prop_lanterns_2x1", 1, 6),
            p("cn_prop_lanterns_2x1", 7, 6),
            p("cn_prop_arcade_col_1x1", 3, 7),
            p("cn_prop_arcade_col_1x1", 6, 7),
            p("cn_door_shikumen_2x1", 4, 7),
            *win_row("cn_win_arched", [1, 8], 7),
        ],
    })

    # 20. Grand Chinese Garden Complex (14x12)
    # Landmark Yu Garden / Summer Palace-inspired complex: stepped lush garden deck with twin corner
    # pavilions (imperial gold + Suzhou octagonal grey), soaring double-eave central golden hall,
    # red veranda galleries & dual ceremonial portals (temple sanctuary gate + Suzhou moon gate).
    buildings.append({
        "id": "m028_grand_chinese_garden_complex",
        "nameKo": "대형 중국 고전 정원 복합관",
        "nameEn": "Grand Chinese Garden Complex",
        "category": "culture",
        "style": "cn",
        "interior": "garden_complex",
        "width": 14,
        "height": 12,
        "doorEvents": [
            {"x": 4, "y": 11, "w": 2, "h": 1},
            {"x": 8, "y": 11, "w": 2, "h": 1},
        ],
        "tags": ["고전정원", "예원", "정원복합관", "대형누각", "랜드마크", "grand-garden", "yu-garden", "palace-garden", "landmark"],
        "stamps": [
            # Full-width lower garden courtyard terrace (3-row garden deck y=5..8, white plaster + stone base y=8..12)
            *flat_deck("cn_deck_garden", 0, 5, 14, 3),
            *wall_block("gl_wall_civic_white", 0, 8, 14, 2, ground=False),
            *wall_block("cn_wall_hutong", 0, 10, 14, 2, ground=True),
            # Grounded flanking corner garden pavilions sitting squarely on solid cn_deck_garden (y=5..7)
            p("cn_prop_pavilion_2x2", 1, 5),
            p("m028_prop_octa_cap_2x2", 11, 5),
            # Soaring central double-eave imperial gold sanctuary (x=3..11)
            *sloped_roof("cn_roof_gold", 3, 3, 8, 2),
            *wall_block("cn_wall_shikumen", 3, 5, 8, 3, ground=False),
            *sloped_roof("cn_roof_gold", 4, 0, 6, 3),
            *wall_block("cn_wall_shikumen", 4, 3, 6, 1, ground=False),
            p("m028_prop_chiwen_ridge_2x1", 6, 0),
            # Upper sanctuary veranda & oculus windows on y=3
            *win_row("m028_win_moon_lattice_1x1", [5, 8], 3),
            p("m028_prop_veranda_rail_2x1", 6, 3),
            # Rich multi-story garden facade: lattice windows, crimson verandas, plaques & lanterns
            *win_row("cn_win_lattice", [4, 6, 7, 9], 6),
            p("m028_prop_veranda_rail_2x1", 4, 7),
            p("m028_prop_veranda_rail_2x1", 8, 7),
            *win_row("m028_win_moon_lattice_1x1", [1, 2, 11, 12], 8),
            p("cn_sign_gold_red_2x1", 6, 8),
            p("m028_prop_veranda_rail_2x1", 1, 9),
            p("m028_prop_veranda_rail_2x1", 11, 9),
            p("cn_prop_lanterns_2x1", 4, 10),
            p("cn_prop_lanterns_2x1", 8, 10),
            # Dual grand ceremonial entrances on flush bottom row (y=11)
            p("m028_door_temple_gate_2x1", 4, 11),
            p("m028_door_moon_gate_2x1", 8, 11),
            p("cn_prop_arcade_col_1x1", 6, 11),
            p("cn_prop_arcade_col_1x1", 7, 11),
            *win_row("m028_win_moon_lattice_1x1", [1, 2, 11, 12], 11),
        ],
    })

    return buildings


# ---------------------------------------------------------------------------
# Strict Pack Self-Checks (roof depth >= 2, grounded props on solid roof/wall)
# ---------------------------------------------------------------------------

ROOF_PROP_SIZES: dict[str, tuple[int, int]] = {
    "m028_prop_chiwen_ridge_2x1": (2, 1),
    "m028_prop_octa_cap_2x2": (2, 2),
    "cn_prop_pavilion_2x2": (2, 2),
    "cn_prop_hvac": (1, 1),
    "cn_prop_tank": (1, 1),
    "cn_prop_solar_2x1": (2, 1),
    "cn_prop_sat_dish": (1, 1),
    "gl_prop_skylight_2x1": (2, 1),
    "gl_prop_dome_2x2": (2, 2),
    "gl_prop_penthouse_2x2": (2, 2),
}

WALL_OVERLAY_SIZES: dict[str, tuple[int, int]] = {
    "m028_prop_veranda_rail_2x1": (2, 1),
    "m028_door_temple_gate_2x1": (2, 1),
    "m028_door_moon_gate_2x1": (2, 1),
    "m028_win_moon_lattice_1x1": (1, 1),
    "cn_door_crimson_2x1": (2, 1),
    "cn_door_shikumen_2x1": (2, 1),
    "cn_door_shop_2x1": (2, 1),
    "cn_door_shutter_2x1": (2, 1),
    "cn_door_apt_1x1": (1, 1),
    "gl_door_civic_2x1": (2, 1),
    "cn_win_lattice": (1, 1),
    "cn_win_casement": (1, 1),
    "cn_win_casement_lit": (1, 1),
    "cn_win_ribbon": (1, 1),
    "cn_win_arched": (1, 1),
    "cn_win_shop_2x1": (2, 1),
    "cn_sign_gold_red_2x1": (2, 1),
    "gl_sign_civic_2x1": (2, 1),
    "cn_prop_lanterns_2x1": (2, 1),
    "cn_awning_red_2x1": (2, 1),
    "cn_awning_teal_2x1": (2, 1),
    "cn_prop_arcade_col_1x1": (1, 1),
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
        wall_cells: set[tuple[int, int]] = set()
        door_positions: set[tuple[int, int]] = set()

        for st in expanded:
            pid = st["part"]
            sx, sy = int(st["x"]), int(st["y"])
            if "_roof_" in pid or "_deck_" in pid:
                roof_cells.add((sx, sy))
            elif "_wall_" in pid:
                wall_cells.add((sx, sy))
            if "_door_" in pid:
                door_positions.add((sx, sy))

        roof_rows = {y for _, y in roof_cells}
        assert len(roof_rows) >= 2, f"{bid}: roof rows {sorted(roof_rows)} < 2"

        for st in expanded:
            pid = st["part"]
            sx, sy = int(st["x"]), int(st["y"])
            if pid in ROOF_PROP_SIZES:
                pw, ph = ROOF_PROP_SIZES[pid]
                for dy in range(ph):
                    for dx in range(pw):
                        assert (sx + dx, sy + dy) in roof_cells, (
                            f"{bid}: rooftop prop {pid} cell ({sx+dx},{sy+dy}) is NOT on a solid roof cell!"
                        )
            elif pid in WALL_OVERLAY_SIZES:
                pw, ph = WALL_OVERLAY_SIZES[pid]
                for dy in range(ph):
                    for dx in range(pw):
                        assert (sx + dx, sy + dy) in wall_cells, (
                            f"{bid}: wall overlay {pid} cell ({sx+dx},{sy+dy}) is NOT on a solid wall cell!"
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
