"""Pack `m094_gl_panelka_east` — 동유럽·중앙아시아·러시아 파넬카/흐루쇼프카 아파트·상점·문화회관 20종 (Global Modern 2,000).

Generates 6 bespoke 16px modular architectural parts (`m094_*`) into:
  tiledata/modern-city/global2000/packs/m094_gl_panelka_east/parts/
and compiles 20 distinct Eastern European, Russian, and Central Asian precast panelka &
khrushchevka apartment slabs, corner gastronoms, neighborhood polyclinics, concrete
houses of culture, and courtyard residential blocks via `build_modern_pack(...)` into:
  tiledata/modern-city/global2000/packs/m094_gl_panelka_east/

Strict guarantees:
  - Locked `fable-city.json` palette (pv=0, av=0, #000000=0px, dark0Ratio<=0.32, pixelDiff=0)
  - Single 8-connected component on every bespoke part
  - >= 2 roof rows on every volume; grounded rooftop props only on solid roof cells
  - Zero floating 8-connected components; zero opening overlaps
  - Flush bottom-row `doorEvents` matching every entrance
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

PACK_ID = "m094_gl_panelka_east"
PACK_CODE = "m094"
REGION = "global"
PACK_TITLE = "동유럽·중앙아시아·러시아 파넬카/흐루쇼프카 아파트·상점·문화회관 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"

BASE_EEU_TAGS: tuple[str, ...] = (
    "region:global",
    "country:eeu",
    "동유럽",
    "중앙아시아",
    "러시아",
    "파넬카",
    "흐루쇼프카",
    "eastern-europe",
    "central-asia",
    "eurasia",
    "panelka",
)


def _assert_single_component(im: Image.Image, label: str) -> None:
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
                        nx = x + dx
                        if 0 <= nx < w and mask[ny, nx] and not visited[ny, nx]:
                            visited[ny, nx] = True
                            q.append((ny, nx))
    assert comps == 1, f"{label}: expected 1 8-connected component, got {comps}"


# ---------------------------------------------------------------------------
# 6 Bespoke Architectural Modular Parts (`m094_*`)
# ---------------------------------------------------------------------------

def make_m094_win_loggia_panelka_2x1() -> Image.Image:
    """32x16 Prefabricated precast panelka joint-seam glazed loggia balcony window."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    pv_out = rc("pavement", 0)
    pv_dk = rc("pavement", 1)
    pv_md = rc("pavement", 3)
    cn_lo = rc("concrete", 2)
    cn_md = rc("concrete", 4)
    cn_hi = rc("concrete", 5)
    cn_top = rc("concrete", 6)
    cw_hi = rc("coolwhite", 4)
    wh_top = rc("white", 6)
    gl_dk = rc("glass", 1)
    gl_md = rc("glass", 3)
    gl_hi = rc("glass", 5)
    gl_lt = rc("glass", 6)
    tl_lo = rc("teal", 2)
    tl_md = rc("teal", 3)
    tl_hi = rc("teal", 4)
    yl_md = rc("yellow", 3)
    yl_hi = rc("yellow", 5)

    # Outer precast concrete recess & panel seam bevel (x=1..31, y=1..15)
    _fill(im, 1, 1, 31, 15, pv_out)
    _fill(im, 2, 1, 30, 2, cn_hi)  # upper concrete slab overhang
    _fill(im, 2, 2, 30, 3, pv_dk)  # soffit shadow under slab

    # Left & right precast loggia cheek walls
    _fill(im, 2, 3, 4, 14, cn_md)
    _fill(im, 2, 3, 3, 14, cn_hi)
    _fill(im, 28, 3, 30, 14, cn_lo)

    # Upper glazed retrofitted loggia window band (x=4..28, y=3..9)
    _fill(im, 4, 3, 28, 9, gl_dk)
    # Four distinct panes: warm apartment glow on pane 2, cool sky glass on others
    _fill(im, 5, 4, 10, 8, gl_md)
    _fill(im, 11, 4, 16, 8, yl_hi)
    _fill(im, 11, 6, 16, 8, yl_md)
    _fill(im, 17, 4, 22, 8, gl_md)
    _fill(im, 23, 4, 27, 8, gl_md)
    # Crisp glass reflections
    _set(im, 6, 5, gl_lt)
    _set(im, 7, 4, gl_hi)
    _set(im, 18, 5, gl_lt)
    _set(im, 19, 4, gl_hi)
    _set(im, 24, 5, gl_hi)
    # Thin white PVC/wood retrofitted balcony mullions
    for mx in (4, 10, 16, 22, 27):
        _fill(im, mx, 3, mx + 1, 9, wh_top if mx in (4, 16) else cw_hi)

    # Lower concrete & painted-teal corrugated balcony parapet apron (x=4..28, y=9..14)
    _fill(im, 4, 9, 28, 10, cn_top)  # metal sill rail
    _fill(im, 4, 10, 28, 14, tl_lo)
    for x in range(5, 27):
        col = tl_hi if x % 3 == 0 else tl_md
        _fill(im, x, 10, x + 1, 13, col)
    # Precast central seam vertical groove & weathered underside
    _fill(im, 15, 10, 17, 14, pv_md)
    _fill(im, 4, 13, 28, 14, tl_lo)

    # Projecting precast slab drip ledge (y=14..15)
    _fill(im, 1, 14, 31, 15, cn_hi)
    _fill(im, 1, 15, 31, 16, pv_out)
    return im


def make_m094_door_podezd_canopy_2x1() -> Image.Image:
    """32x16 Recessed concrete stairwell entryway (`podezd`) with heavy cantilevered visor canopy."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    pv_out = rc("pavement", 0)
    pv_dk = rc("pavement", 1)
    pv_md = rc("pavement", 3)
    cn_lo = rc("concrete", 2)
    cn_md = rc("concrete", 4)
    cn_hi = rc("concrete", 5)
    cn_top = rc("concrete", 6)
    st_out = rc("steel", 0)
    st_dk = rc("steel", 1)
    st_md = rc("steel", 3)
    st_hi = rc("steel", 5)
    gl_md = rc("glass", 3)
    gl_hi = rc("glass", 5)
    yl_md = rc("yellow", 3)
    yl_hi = rc("yellow", 5)
    bl_md = rc("blue", 3)

    # Heavy cantilevered precast concrete visor canopy (kozyryok, x=1..31, y=0..4)
    _fill(im, 1, 0, 31, 4, pv_out)
    _fill(im, 2, 0, 30, 1, cn_top)  # 3/4 top edge of concrete visor
    _fill(im, 2, 1, 30, 3, cn_hi)
    _fill(im, 2, 3, 30, 4, pv_dk)  # deep soffit shadow under visor
    # Small glowing entrance lamp centered under visor soffit
    _fill(im, 14, 3, 18, 4, yl_hi)

    # Structural concrete side cheek walls flanking recessed vestibule (y=4..14)
    _fill(im, 2, 4, 30, 16, pv_out)
    _fill(im, 3, 4, 6, 14, cn_md)
    _fill(im, 3, 4, 4, 14, cn_hi)
    _fill(im, 26, 4, 29, 14, cn_lo)
    _fill(im, 26, 4, 27, 14, cn_md)
    # Blue enameled apartment-number / stairwell plaque on left cheek wall
    _fill(im, 3, 6, 6, 9, bl_md)
    _set(im, 4, 7, cn_top)

    # Recessed vestibule: dark steel armored double door + frosted stairwell sidelight
    _fill(im, 6, 4, 26, 14, st_out)
    # Left frosted glass block stairwell sidelight (x=7..12)
    _fill(im, 7, 5, 12, 13, gl_md)
    for gy in (5, 7, 9, 11):
        _fill(im, 7, gy, 12, gy + 1, cn_hi)
    for gx in (9, 10):
        _fill(im, gx, 5, gx + 1, 13, gl_hi)
    # Heavy ribbed steel apartment entry door (x=13..24)
    _fill(im, 13, 5, 24, 14, st_dk)
    _fill(im, 14, 5, 23, 13, st_md)
    _fill(im, 15, 6, 22, 9, st_hi)  # upper pressed steel door panel
    _fill(im, 15, 10, 22, 13, st_dk)
    _fill(im, 16, 10, 21, 12, st_md)
    # Door handle + intercom keypad beside jamb
    _fill(im, 14, 9, 16, 11, cn_top)
    _fill(im, 24, 8, 26, 11, st_dk)
    _set(im, 24, 9, yl_md)
    _set(im, 25, 9, yl_hi)

    # Concrete entry porch steps flush to bottom row (y=14..15)
    _fill(im, 1, 14, 31, 15, cn_top)
    _fill(im, 1, 15, 31, 16, pv_md)
    for sx in (6, 16, 25):
        _set(im, sx, 15, pv_dk)
    return im


def make_m094_prop_mosaic_frieze_2x1() -> Image.Image:
    """32x16 Soviet/Eurasian modernist geometric ceramic-mosaic House of Culture wall frieze."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("stone", 0)
    cn_lo = rc("concrete", 2)
    cn_hi = rc("concrete", 5)
    cn_top = rc("concrete", 6)
    bl_dk = rc("blue", 1)
    bl_md = rc("blue", 3)
    bl_hi = rc("blue", 5)
    tl_md = rc("teal", 3)
    tl_hi = rc("teal", 5)
    rd_md = rc("red", 3)
    rd_hi = rc("red", 4)
    yl_md = rc("yellow", 3)
    yl_hi = rc("yellow", 5)
    or_md = rc("orange", 4)
    cr_hi = rc("cream", 6)

    # Carved concrete architectural relief bezel (x=1..31, y=2..14)
    _fill(im, 1, 2, 31, 14, st_out)
    _fill(im, 2, 2, 30, 3, cn_top)
    _fill(im, 2, 3, 30, 13, cn_hi)
    _fill(im, 2, 13, 30, 14, cn_lo)

    # Recessed mosaic tessera field (x=3..29, y=4..12)
    _fill(im, 3, 4, 29, 12, bl_dk)
    # Flowing cobalt & turquoise modernist wave backdrop
    for y in range(4, 12):
        for x in range(3, 29):
            wave = (x + y * 2) % 6
            if wave in (0, 1):
                col = bl_md
            elif wave == 2:
                col = tl_md
            elif wave == 3:
                col = tl_hi if y < 8 else bl_hi
            else:
                col = bl_dk
            _set(im, x, y, col)

    # Stylized central sun-burst & flanking geometric diamond tesserae (purely abstract)
    # Central warm ochre/gold diamond sun (x=13..19, y=5..11)
    for dy in range(-3, 4):
        span = 3 - abs(dy)
        for dx in range(-span, span + 1):
            col = yl_hi if abs(dx) + abs(dy) <= 1 else (or_md if abs(dx) + abs(dy) == 2 else rd_hi)
            _set(im, 16 + dx, 8 + dy, col)
    # Flanking symmetrical terracotta/cream chevron accents
    for cx in (7, 25):
        _fill(im, cx - 2, 7, cx + 3, 9, rd_md)
        _fill(im, cx - 1, 6, cx + 2, 10, rd_hi)
        _set(im, cx, 7, cr_hi)
        _set(im, cx, 8, yl_hi)
    # Crisp cream vertical ceramic divider lines
    for dx in (11, 21):
        _fill(im, dx, 4, dx + 1, 12, cr_hi)
    return im


def make_m094_prop_dormer_vent_2x1() -> Image.Image:
    """32x16 Pitched snow-guard galvanized steel attic dormer vent (`slukhovoye okno`)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("steel", 0)
    st_dk = rc("steel", 1)
    st_lo = rc("steel", 2)
    st_md = rc("steel", 4)
    st_hi = rc("steel", 5)
    cw_hi = rc("coolwhite", 4)
    cw_top = rc("coolwhite", 5)
    as_dk = rc("asphalt", 1)
    cn_md = rc("concrete", 4)
    cn_hi = rc("concrete", 5)

    # 3/4 pitched galvanized sheet-metal dormer hood (y=2..7, centered x=6..26)
    _fill(im, 8, 2, 24, 3, st_out)
    _fill(im, 7, 3, 25, 4, st_out)
    _fill(im, 9, 3, 23, 4, cw_top)
    _fill(im, 6, 4, 26, 7, st_out)
    _fill(im, 7, 4, 25, 6, st_hi)
    for rx in range(9, 24, 3):
        _fill(im, rx, 4, rx + 1, 6, st_lo)  # standing-seam metal ribs
    _fill(im, 7, 6, 25, 7, st_dk)  # hood eave shadow

    # Dormer cheek box & louvered attic vent shutter (x=8..24, y=7..13)
    _fill(im, 8, 7, 24, 13, st_out)
    _fill(im, 9, 7, 23, 12, cn_hi)
    _fill(im, 21, 7, 23, 12, cn_md)
    # Recessed dark louvered wooden/metal attic vent slats (x=11..21, y=8..12)
    _fill(im, 11, 8, 21, 12, as_dk)
    for ly in (8, 10):
        _fill(im, 12, ly, 20, ly + 1, st_md)
    _fill(im, 15, 8, 17, 12, st_hi)  # central mullion

    # Grounded steel flashing apron + tubular snow-guard rail extending left & right (y=12..15)
    _fill(im, 2, 12, 30, 15, st_out)
    _fill(im, 3, 13, 29, 14, st_hi)
    _fill(im, 3, 12, 29, 13, cw_hi)  # snow-guard upper bar
    # Bracket stanchions tying snow-guard bar into flashing apron
    for bx in (4, 8, 15, 23, 27):
        _fill(im, bx, 12, bx + 2, 15, st_dk)
        _set(im, bx, 12, cw_top)
    _fill(im, 3, 14, 29, 15, st_lo)
    return im


def make_m094_prop_lift_aerial_2x2() -> Image.Image:
    """32x32 Rooftop precast concrete elevator machine-room penthouse & grounded TV dipole aerial."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    pv_out = rc("pavement", 0)
    pv_dk = rc("pavement", 1)
    pv_md = rc("pavement", 3)
    cn_lo = rc("concrete", 2)
    cn_md = rc("concrete", 4)
    cn_hi = rc("concrete", 5)
    cn_top = rc("concrete", 6)
    st_out = rc("steel", 0)
    st_dk = rc("steel", 1)
    st_md = rc("steel", 3)
    st_hi = rc("steel", 5)
    cw_hi = rc("coolwhite", 4)
    cw_top = rc("coolwhite", 5)
    as_dk = rc("asphalt", 1)
    as_md = rc("asphalt", 3)
    rd_md = rc("red", 4)

    # 1. Grounded TV dipole aerial mast rising directly from roof cap (x=20..29, y=1..14)
    # Main vertical galvanized steel mast (x=24..26, y=1..15)
    _fill(im, 24, 1, 26, 15, st_out)
    _fill(im, 24, 1, 25, 14, cw_top)
    _set(im, 24, 1, rd_md)  # tiny aviation obstruction tip
    # Upper & lower horizontal TV dipole cross-arms (strictly connected to x=24..25)
    _fill(im, 20, 3, 30, 4, st_out)
    _fill(im, 21, 3, 29, 4, cw_hi)
    _fill(im, 19, 6, 31, 7, st_out)
    _fill(im, 20, 6, 30, 7, st_hi)
    # Vertical dipole end-tips connected to cross-arms
    _fill(im, 20, 2, 21, 5, st_md)
    _fill(im, 29, 2, 30, 5, st_md)
    _fill(im, 19, 5, 20, 8, st_md)
    _fill(im, 30, 5, 31, 8, st_md)
    # Diagonal guy strut connecting mast down to penthouse roof
    _set(im, 23, 9, st_hi)
    _set(im, 22, 10, st_md)
    _set(im, 21, 11, st_dk)
    _set(im, 20, 12, st_out)

    # 2. 3/4 Top tarred parapet cap of elevator machine room (x=3..28, y=11..19)
    _fill(im, 3, 11, 28, 19, pv_out)
    _fill(im, 4, 12, 27, 18, cn_hi)  # concrete coping border
    _fill(im, 5, 13, 26, 17, as_md)  # tarred bitumen roof membrane
    _fill(im, 5, 13, 26, 14, as_dk)  # inner north parapet shadow
    # Steel mounting collar around mast base on roof deck
    _fill(im, 22, 13, 27, 16, st_dk)
    _fill(im, 23, 13, 26, 15, st_hi)
    # Concrete roof vent cap on left side of deck
    _fill(im, 8, 13, 12, 16, st_out)
    _fill(im, 9, 13, 11, 15, cn_top)

    # 3. Precast concrete machine-room front elevation (x=3..28, y=19..29)
    _fill(im, 3, 19, 28, 30, pv_out)
    _fill(im, 4, 19, 27, 20, cn_top)  # overhang drip edge
    _fill(im, 4, 20, 27, 29, cn_md)
    _fill(im, 4, 20, 8, 29, cn_hi)  # left sun highlight
    _fill(im, 23, 20, 27, 29, cn_lo)  # right shade
    # Precast panel vertical seam
    _fill(im, 15, 20, 16, 29, pv_dk)
    _fill(im, 16, 20, 17, 29, cn_hi)
    # Recessed galvanized steel maintenance door (left half, x=7..13, y=21..29)
    _fill(im, 7, 21, 13, 29, st_out)
    _fill(im, 8, 22, 12, 28, st_md)
    _fill(im, 9, 23, 11, 25, st_hi)
    _set(im, 11, 26, cn_top)  # handle
    # Horizontal machine-room exhaust louver (right half, x=18..25, y=22..27)
    _fill(im, 18, 22, 25, 27, as_dk)
    for ly in (23, 25):
        _fill(im, 19, ly, 24, ly + 1, st_hi)

    # 4. Grounded concrete flashing curb & roof contact shadow (y=29..32)
    _fill(im, 2, 29, 29, 31, pv_md)
    _fill(im, 3, 29, 28, 30, cn_hi)
    _fill(im, 2, 31, 29, 32, pv_out)
    return im


def make_m094_win_gastronom_bay_2x1() -> Image.Image:
    """32x16 Retro corner gastronom / bakery illuminated street-level display vitrine bay."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("stone", 0)
    st_lo = rc("stone", 2)
    st_md = rc("stone", 4)
    cn_hi = rc("concrete", 5)
    cn_top = rc("concrete", 6)
    gl_dk = rc("glass", 1)
    gl_md = rc("glass", 3)
    gl_hi = rc("glass", 5)
    gl_lt = rc("glass", 6)
    tl_dk = rc("teal", 1)
    tl_md = rc("teal", 3)
    tl_hi = rc("teal", 4)
    rd_md = rc("red", 3)
    or_md = rc("orange", 4)
    yl_md = rc("yellow", 3)
    yl_hi = rc("yellow", 5)
    cr_hi = rc("cream", 6)
    cd_md = rc("cedar", 4)

    # Outer retro enameled fascia & granite storefront surround (x=1..31, y=1..15)
    _fill(im, 1, 1, 31, 15, st_out)
    # Top retro teal & cream shopfront transom fascia bar (y=1..4)
    _fill(im, 2, 1, 30, 3, tl_md)
    _fill(im, 2, 1, 30, 2, tl_hi)
    for fx in range(4, 29, 4):
        _fill(im, fx, 2, fx + 2, 3, cr_hi)  # abstract retro geometric dash band
    _fill(im, 2, 3, 30, 4, tl_dk)

    # Large recessed gastronom glass display bay (x=2..30, y=4..13)
    _fill(im, 2, 4, 30, 13, gl_dk)
    _fill(im, 3, 5, 29, 12, gl_md)
    # Warm backlit overhead fluorescent valance inside shop window
    _fill(im, 3, 5, 29, 6, yl_hi)
    # Bakery & gastronom display silhouettes (loaves, jars, fruit crates)
    _fill(im, 4, 10, 11, 12, cr_hi)  # counter shelf
    _fill(im, 5, 8, 8, 10, or_md)  # round bread loaf
    _fill(im, 9, 9, 11, 10, yl_md)
    _fill(im, 14, 10, 19, 12, cr_hi)
    _fill(im, 15, 8, 18, 10, rd_md)  # red produce/jar display
    _fill(im, 21, 10, 28, 12, cr_hi)
    _fill(im, 22, 8, 25, 10, cd_md)  # stacked bakery loaves
    _fill(im, 26, 9, 28, 10, tl_hi)

    # Brushed bronze/anodized vertical mullions + diagonal glass specular catchlights
    _fill(im, 12, 4, 13, 13, cd_md)
    _fill(im, 20, 4, 21, 13, cd_md)
    for gx, gy in ((5, 6), (6, 7), (15, 6), (16, 7), (23, 6), (24, 7)):
        _set(im, gx, gy, gl_lt if (gx + gy) % 2 == 1 else gl_hi)

    # Concrete stallriser plinth sill flush along bottom of vitrine (y=13..15)
    _fill(im, 1, 13, 31, 15, st_out)
    _fill(im, 2, 13, 30, 14, cn_top)
    _fill(im, 2, 14, 30, 15, st_md)
    _set(im, 12, 14, st_lo)
    _set(im, 20, 14, st_lo)
    return im


def build_bespoke_parts() -> list[Path]:
    creators = {
        "m094_win_loggia_panelka_2x1": make_m094_win_loggia_panelka_2x1,
        "m094_door_podezd_canopy_2x1": make_m094_door_podezd_canopy_2x1,
        "m094_prop_mosaic_frieze_2x1": make_m094_prop_mosaic_frieze_2x1,
        "m094_prop_dormer_vent_2x1": make_m094_prop_dormer_vent_2x1,
        "m094_prop_lift_aerial_2x2": make_m094_prop_lift_aerial_2x2,
        "m094_win_gastronom_bay_2x1": make_m094_win_gastronom_bay_2x1,
    }
    saved: list[Path] = []
    for pid, fn in creators.items():
        im = fn()
        _assert_single_component(im, pid)
        saved.append(save_modern_part(im, PARTS_DIR / f"{pid}.png", check_dark0=True))
    return saved


# ---------------------------------------------------------------------------
# Compact Composition Helpers
# ---------------------------------------------------------------------------

def deck(prefix: str, x: int, y: int, w: int, h: int) -> dict[str, Any]:
    assert h >= 2 and w >= 2, f"deck {prefix} must be >= 2x2"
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


def sloped_roof(prefix: str, x: int, y: int, w: int, rows: int) -> list[dict[str, Any]]:
    assert rows >= 2 and w >= 2, f"sloped_roof {prefix} must be >= 2 rows"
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
    for ry in range(1, rows - 1):
        out.append({
            "macro": "wall_span",
            "x": x,
            "y": y + ry,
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


def wall_rows(prefix: str, x: int, y0: int, y1_excl: int, w: int, *, ground_row: bool = False) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for y in range(y0, y1_excl):
        if ground_row and y == y1_excl - 1:
            out.append({
                "macro": "wall_span",
                "x": x,
                "y": y,
                "w": w,
                "left": f"{prefix}_gf_l",
                "mids": [f"{prefix}_gf_m"],
                "right": f"{prefix}_gf_r",
            })
        else:
            out.append({
                "macro": "wall_span",
                "x": x,
                "y": y,
                "w": w,
                "left": f"{prefix}_l",
                "mids": [f"{prefix}_mA", f"{prefix}_mB"],
                "right": f"{prefix}_r",
            })
    return out


def p(part: str, x: int, y: int) -> dict[str, Any]:
    return {"part": part, "x": x, "y": y}


def eeu_tags(*extra: str) -> list[str]:
    return [*BASE_EEU_TAGS, *extra]


# ---------------------------------------------------------------------------
# 20 Distinct Eastern European / Central Asian / Russian Panelka,
# Khrushchevka, Corner Gastronom, Polyclinic & House of Culture Buildings
# ---------------------------------------------------------------------------

def build_specs() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Classic 5-Story Khrushchevka Precast Panel Slab (12x8)
    buildings.append({
        "id": "m094_khrushchevka_5f_slab",
        "nameKo": "5층 흐루쇼프카 파넬 아파트",
        "nameEn": "5-Story Khrushchevka Precast Panel Slab",
        "category": "residential",
        "style": "eeu-khrushchevka",
        "interior": "apartment",
        "width": 12,
        "height": 8,
        "doorEvents": [
            {"x": 2, "y": 7, "w": 2, "h": 1},
            {"x": 8, "y": 7, "w": 2, "h": 1},
        ],
        "tags": eeu_tags("아파트", "주거", "판상형", "발코니", "khrushchevka", "apartment", "slab", "precast", "residential"),
        "stamps": [
            deck("gl_deck_conc", 0, 0, 12, 2),
            *wall_rows("gl_wall_panelka", 0, 2, 8, 12, ground_row=True),
            # Grounded rooftop elevator shack, satellite dish & HVAC
            p("gl_prop_sat_dish", 1, 0),
            p("m094_prop_lift_aerial_2x2", 5, 0),
            p("gl_prop_hvac", 10, 0),
            # Rhythmic glazed loggias + stairwell vertical casements
            *[p("m094_win_loggia_panelka_2x1", x, y) for y in (3, 5) for x in (1, 5, 9)],
            *[p("gl_win_casement_lit", x, 3) for x in (3, 7)],
            *[p("gl_win_casement", x, 4) for x in (3, 7)],
            *[p("gl_win_casement_lit", x, 5) for x in (3, 7)],
            # Ground floor twin recessed podezd entrances + flanking flats
            p("gl_win_casement", 0, 7),
            p("m094_door_podezd_canopy_2x1", 2, 7),
            p("gl_win_casement_lit", 5, 7),
            p("gl_win_casement", 6, 7),
            p("m094_door_podezd_canopy_2x1", 8, 7),
            p("gl_win_casement_lit", 11, 7),
        ],
    })

    # 2. 9-Story Brezhnevka Panelka Point Tower (8x12)
    buildings.append({
        "id": "m094_brezhnevka_9f_tower",
        "nameKo": "9층 브레즈네프카 파넬카 타워",
        "nameEn": "9-Story Brezhnevka Panelka Point Tower",
        "category": "residential",
        "style": "eeu-brezhnevka",
        "interior": "apartment",
        "width": 8,
        "height": 12,
        "doorEvents": [
            {"x": 3, "y": 11, "w": 2, "h": 1},
        ],
        "tags": eeu_tags("브레즈네프카", "고층아파트", "타워형", "파넬아파트", "brezhnevka", "point-tower", "highrise", "apartment"),
        "stamps": [
            deck("gl_deck_conc", 0, 0, 8, 2),
            *wall_rows("gl_wall_civic_white", 0, 2, 4, 8, ground_row=False),
            *wall_rows("gl_wall_panelka", 0, 4, 12, 8, ground_row=True),
            # Grounded rooftop elevator penthouse + antenna + HVAC
            p("gl_prop_antenna", 1, 0),
            p("m094_prop_lift_aerial_2x2", 3, 0),
            p("gl_prop_hvac", 6, 0),
            # Upper civic white ribbon band
            *[p("gl_win_ribbon", x, 2) for x in (1, 2, 5, 6)],
            # Stacked glazed loggias on 4 residential tiers
            *[p("m094_win_loggia_panelka_2x1", x, y) for y in (4, 6, 8) for x in (1, 5)],
            *[p("gl_win_casement_lit", 3, y) for y in (4, 7, 9)],
            *[p("gl_win_casement", 4, y) for y in (4, 6, 9)],
            p("gl_win_casement_lit", 1, 10),
            p("gl_win_casement", 6, 10),
            # Ground-floor central podezd entry
            p("gl_win_casement", 1, 11),
            p("m094_door_podezd_canopy_2x1", 3, 11),
            p("gl_win_casement_lit", 6, 11),
        ],
    })

    # 3. Panelka Ground-Floor Corner Gastronom (11x10)
    buildings.append({
        "id": "m094_panelka_corner_gastronom",
        "nameKo": "파넬카 1층 코너 가스트로놈 식료품점",
        "nameEn": "Panelka Ground-Floor Corner Gastronom",
        "category": "commercial",
        "style": "eeu-panelka-gastronom",
        "interior": "grocery",
        "width": 11,
        "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 5, "y": 9, "w": 2, "h": 1},
        ],
        "tags": eeu_tags("가스트로놈", "식료품점", "주상복합", "코너상점", "gastronom", "grocery", "corner-shop", "mixed-use"),
        "stamps": [
            # Main 8-wide residential precast slab (x=0..8, y=0..10)
            deck("gl_deck_conc", 0, 0, 8, 2),
            *wall_rows("gl_wall_panelka", 0, 2, 7, 8, ground_row=False),
            *wall_rows("gl_wall_civic_white", 0, 7, 10, 8, ground_row=True),
            # Side stepped corner gastronom annex (x=8..11, y=5..10)
            deck("gl_deck_steel", 8, 5, 3, 2),
            *wall_rows("gl_wall_civic_white", 8, 7, 10, 3, ground_row=True),
            # Rooftop machine room & annex HVAC
            p("m094_prop_lift_aerial_2x2", 3, 0),
            p("gl_prop_sat_dish", 6, 0),
            p("gl_prop_hvac", 9, 5),
            # Residential loggias & casements
            p("m094_win_loggia_panelka_2x1", 1, 3),
            p("gl_win_casement_lit", 4, 3),
            p("m094_win_loggia_panelka_2x1", 5, 3),
            p("m094_win_loggia_panelka_2x1", 1, 5),
            p("gl_win_casement", 4, 5),
            p("m094_win_loggia_panelka_2x1", 5, 5),
            # Commercial podium fascia & awnings
            p("gl_sign_civic_2x1", 5, 7),
            p("gl_awning_red_2x1", 5, 8),
            p("gl_awning_teal_2x1", 8, 8),
            # Ground-floor resident podezd + gastronom entry + illuminated display bay
            p("m094_door_podezd_canopy_2x1", 1, 9),
            p("gl_win_casement_lit", 3, 9),
            p("gl_door_terminal_2x1", 5, 9),
            p("m094_win_gastronom_bay_2x1", 8, 9),
        ],
    })

    # 4. Mosaic-Frieze Concrete House of Culture (14x10)
    buildings.append({
        "id": "m094_house_of_culture_mosaic",
        "nameKo": "모자이크 프리즈 문화회관 (돔 쿨투리)",
        "nameEn": "Mosaic-Frieze Concrete House of Culture",
        "category": "cultural",
        "style": "eeu-house-of-culture",
        "interior": "cultural_center",
        "width": 14,
        "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 6, "y": 9, "w": 2, "h": 1},
            {"x": 11, "y": 9, "w": 2, "h": 1},
        ],
        "tags": eeu_tags("문화회관", "돔쿨투리", "모자이크", "공연장", "시민회관", "house-of-culture", "dom-kultury", "mosaic", "civic-hall"),
        "stamps": [
            # Tall central auditorium volume (x=4..10, y=0..10)
            deck("gl_deck_conc", 4, 0, 6, 3),
            *wall_rows("gl_wall_civic_white", 4, 3, 10, 6, ground_row=True),
            # Symmetrical flanking concrete club wings (x=0..4 and x=10..14, y=2..10)
            deck("gl_deck_steel", 0, 2, 4, 2),
            *wall_rows("gl_wall_panelka", 0, 4, 10, 4, ground_row=True),
            deck("gl_deck_steel", 10, 2, 4, 2),
            *wall_rows("gl_wall_panelka", 10, 4, 10, 4, ground_row=True),
            # Rooftop auditorium skylights & HVAC on solid deck cells
            p("gl_prop_skylight_2x1", 6, 1),
            p("gl_prop_hvac", 1, 2),
            p("gl_prop_hvac", 12, 2),
            # Signature twin ceramic-mosaic cultural friezes across central attic wall
            p("m094_prop_mosaic_frieze_2x1", 5, 4),
            p("m094_prop_mosaic_frieze_2x1", 7, 4),
            # Tall foyer glazing & club wing ribbon windows
            p("gl_win_factory_2x1", 1, 5),
            p("gl_win_factory_2x1", 11, 5),
            p("gl_win_factory_2x1", 5, 6),
            p("gl_win_factory_2x1", 7, 6),
            p("gl_sign_civic_2x1", 6, 8),
            p("gl_win_ribbon", 1, 7),
            p("gl_win_ribbon", 2, 7),
            p("gl_win_ribbon", 11, 7),
            p("gl_win_ribbon", 12, 7),
            # Triple civic & auditorium entrances
            p("gl_door_civic_2x1", 1, 9),
            p("gl_win_casement_lit", 4, 9),
            p("gl_door_terminal_2x1", 6, 9),
            p("gl_win_casement_lit", 9, 9),
            p("gl_door_civic_2x1", 11, 9),
        ],
    })

    # 5. District Polyclinic & Medical Center (12x9)
    buildings.append({
        "id": "m094_polyclinic_district",
        "nameKo": "지구 보건소·폴리클리니카 진료소",
        "nameEn": "District Polyclinic & Medical Center",
        "category": "civic",
        "style": "eeu-polyclinic",
        "interior": "clinic",
        "width": 12,
        "height": 9,
        "doorEvents": [
            {"x": 3, "y": 8, "w": 2, "h": 1},
            {"x": 9, "y": 8, "w": 2, "h": 1},
        ],
        "tags": eeu_tags("보건소", "진료소", "폴리클리니카", "병원", "의원", "polyclinic", "clinic", "hospital", "medical"),
        "stamps": [
            # Main 8-wide clinical slab (x=0..8, y=0..9)
            deck("gl_deck_conc", 0, 0, 8, 2),
            *wall_rows("gl_wall_civic_white", 0, 2, 9, 8, ground_row=True),
            # Lower 4-wide diagnostic wing (x=8..12, y=2..9)
            deck("gl_deck_conc", 8, 2, 4, 2),
            *wall_rows("gl_wall_panelka", 8, 4, 9, 4, ground_row=True),
            # Grounded rooftop penthouse & cooling/HVAC
            p("gl_prop_penthouse_2x2", 1, 0),
            p("gl_prop_skylight_2x1", 5, 0),
            p("gl_prop_hvac", 10, 2),
            # Clinical ribbon & lab windows
            *[p("gl_win_ribbon", x, 3) for x in (1, 2, 3, 4, 5, 6)],
            p("gl_win_factory_2x1", 1, 5),
            p("gl_win_factory_2x1", 5, 5),
            p("gl_win_factory_2x1", 9, 5),
            # Bold medical cross + civic clinic plaque
            p("gl_sign_hospital_1x1", 3, 6),
            p("gl_sign_civic_2x1", 4, 6),
            p("gl_awning_blue_2x1", 9, 7),
            # Patient lobby & ambulance/emergency entrances
            p("gl_win_shop_2x1", 1, 8),
            p("gl_door_terminal_2x1", 3, 8),
            p("gl_win_shop_2x1", 5, 8),
            p("gl_door_civic_2x1", 9, 8),
        ],
    })

    # 6. Pitched-Steel Roof Khrushchevka Walk-Up (10x8)
    buildings.append({
        "id": "m094_khrushchevka_pitched_steel",
        "nameKo": "강판 박공지붕 흐루쇼프카 연립아파트",
        "nameEn": "Pitched-Steel Roof Khrushchevka Walk-Up",
        "category": "residential",
        "style": "eeu-khrushchevka-pitched",
        "interior": "apartment",
        "width": 10,
        "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 7, "y": 7, "w": 2, "h": 1},
        ],
        "tags": eeu_tags("연립아파트", "강판지붕", "박공지붕", "도머창", "눈막이", "khrushchevka", "pitched-roof", "dormer", "walk-up"),
        "stamps": [
            *sloped_roof("gl_roof_steel", 0, 0, 10, 3),
            *wall_rows("gl_wall_panelka", 0, 3, 8, 10, ground_row=True),
            # Twin grounded snow-guard steel dormer vents on roof slope row y=1
            p("m094_prop_dormer_vent_2x1", 2, 1),
            p("m094_prop_dormer_vent_2x1", 6, 1),
            # Symmetrical glazed loggias + warm casements
            p("m094_win_loggia_panelka_2x1", 1, 4),
            p("gl_win_casement_lit", 4, 4),
            p("gl_win_casement", 5, 4),
            p("m094_win_loggia_panelka_2x1", 7, 4),
            p("gl_win_casement_lit", 1, 5),
            p("m094_win_loggia_panelka_2x1", 4, 5),
            p("gl_win_casement", 8, 5),
            # Twin recessed podezd doors
            p("m094_door_podezd_canopy_2x1", 1, 7),
            p("gl_win_casement", 4, 7),
            p("gl_win_casement_lit", 5, 7),
            p("m094_door_podezd_canopy_2x1", 7, 7),
        ],
    })

    # 7. Central Asian Seismic-Braced Panelka Block (11x11)
    buildings.append({
        "id": "m094_central_asia_seismic_panelka",
        "nameKo": "중앙아시아 내진 파넬카 아파트",
        "nameEn": "Central Asian Seismic-Braced Panelka Block",
        "category": "residential",
        "style": "ca-seismic-panelka",
        "interior": "apartment",
        "width": 11,
        "height": 11,
        "doorEvents": [
            {"x": 2, "y": 10, "w": 2, "h": 1},
            {"x": 8, "y": 10, "w": 1, "h": 1},
        ],
        "tags": eeu_tags("알마티", "타슈켄트", "내진아파트", "모자이크아파트", "almaty", "tashkent", "seismic-panelka", "sun-screen"),
        "stamps": [
            deck("gl_deck_sand", 0, 0, 11, 2),
            *wall_rows("gl_wall_sandstone", 0, 2, 8, 11, ground_row=False),
            *wall_rows("gl_wall_panelka", 0, 8, 11, 11, ground_row=True),
            # Grounded lift machine room + rooftop solar water heater
            p("m094_prop_lift_aerial_2x2", 2, 0),
            p("gl_prop_solar_2x1", 7, 0),
            # Ethnic-modernist ceramic mosaic gable accent band
            p("m094_prop_mosaic_frieze_2x1", 4, 2),
            # Shaded mashrabiya sun-screen windows + glazed loggias
            p("m094_win_loggia_panelka_2x1", 1, 4),
            p("gl_win_mashrabiya", 4, 4),
            p("gl_win_mashrabiya", 6, 4),
            p("m094_win_loggia_panelka_2x1", 8, 4),
            p("m094_win_loggia_panelka_2x1", 1, 6),
            p("gl_win_arched", 4, 6),
            p("gl_win_arched", 6, 6),
            p("m094_win_loggia_panelka_2x1", 8, 6),
            p("gl_win_casement_lit", 1, 8),
            p("m094_win_loggia_panelka_2x1", 4, 8),
            p("gl_win_casement", 9, 8),
            # Ground floor podezd + secondary courtyard stair door
            p("m094_door_podezd_canopy_2x1", 2, 10),
            p("gl_win_shop_2x1", 5, 10),
            p("gl_door_apt_1x1", 8, 10),
        ],
    })

    # 8. Neighborhood Bulochnaya Corner Bakery (7x6)
    buildings.append({
        "id": "m094_bulochaya_corner_bakery",
        "nameKo": "동유럽 골목 불로치나야 빵집·카페",
        "nameEn": "Neighborhood Bulochnaya Corner Bakery",
        "category": "cafe",
        "style": "eeu-bakery-shop",
        "interior": "bakery",
        "width": 7,
        "height": 6,
        "doorEvents": [
            {"x": 1, "y": 5, "w": 2, "h": 1},
        ],
        "tags": eeu_tags("빵집", "불로치나야", "제과점", "골목상점", "카페", "bulochnaya", "bakery", "cafe", "corner-shop"),
        "stamps": [
            *sloped_roof("gl_roof_teal", 0, 0, 7, 2),
            *wall_rows("gl_wall_sandstone", 0, 2, 4, 7, ground_row=False),
            *wall_rows("gl_wall_civic_white", 0, 4, 6, 7, ground_row=True),
            # Grounded snow-guard attic dormer nestled on copper-teal roof eave slope
            p("m094_prop_dormer_vent_2x1", 2, 1),
            # Upper baker's flat windows
            p("gl_win_casement_lit", 1, 2),
            p("gl_win_arched", 3, 2),
            p("gl_win_casement_lit", 5, 2),
            # Storefront awnings & warm bakery vitrine
            p("gl_awning_teal_2x1", 1, 4),
            p("gl_awning_red_2x1", 4, 4),
            p("gl_door_civic_2x1", 1, 5),
            p("m094_win_gastronom_bay_2x1", 4, 5),
        ],
    })

    # 9. Dvor U-Shaped Courtyard Panelka Block (14x10)
    buildings.append({
        "id": "m094_dvor_courtyard_u_block",
        "nameKo": "드보르 중정형 ㄷ자 파넬카 단지동",
        "nameEn": "Dvor U-Shaped Courtyard Panelka Block",
        "category": "residential",
        "style": "eeu-dvor-courtyard",
        "interior": "apartment",
        "width": 14,
        "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 6, "y": 9, "w": 2, "h": 1},
            {"x": 11, "y": 9, "w": 2, "h": 1},
        ],
        "tags": eeu_tags("드보르", "중정아파트", "단지아파트", "대단지", "dvor", "courtyard-block", "microdistrict", "apartment"),
        "stamps": [
            # Twin taller outer residential wings (x=0..4 and x=10..14, y=0..10)
            deck("gl_deck_conc", 0, 0, 4, 2),
            *wall_rows("gl_wall_panelka", 0, 2, 10, 4, ground_row=True),
            deck("gl_deck_conc", 10, 0, 4, 2),
            *wall_rows("gl_wall_panelka", 10, 2, 10, 4, ground_row=True),
            # Recessed central courtyard connector block (x=4..10, y=2..10)
            deck("gl_deck_steel", 4, 2, 6, 2),
            *wall_rows("gl_wall_civic_white", 4, 4, 10, 6, ground_row=True),
            # Grounded mechanical penthouses & skylight
            p("m094_prop_lift_aerial_2x2", 1, 0),
            p("gl_prop_penthouse_2x2", 11, 0),
            p("gl_prop_skylight_2x1", 6, 2),
            # Multi-story loggias across all three sections
            *[p("m094_win_loggia_panelka_2x1", 1, y) for y in (3, 5, 7)],
            *[p("m094_win_loggia_panelka_2x1", 11, y) for y in (3, 5, 7)],
            p("m094_win_loggia_panelka_2x1", 5, 5),
            p("m094_win_loggia_panelka_2x1", 7, 5),
            p("gl_win_casement_lit", 5, 7),
            p("m094_prop_mosaic_frieze_2x1", 6, 7),
            p("gl_win_casement", 8, 7),
            # Three ground-floor podezd stairwell portals
            p("m094_door_podezd_canopy_2x1", 1, 9),
            p("gl_win_casement", 4, 9),
            p("m094_door_podezd_canopy_2x1", 6, 9),
            p("gl_win_casement_lit", 9, 9),
            p("m094_door_podezd_canopy_2x1", 11, 9),
        ],
    })

    # 10. Univermag Municipal Department Store (12x9)
    buildings.append({
        "id": "m094_univermag_dept_store",
        "nameKo": "우니베르마그 시영 백화점",
        "nameEn": "Univermag Municipal Department Store",
        "category": "commercial",
        "style": "eeu-univermag",
        "interior": "department_store",
        "width": 12,
        "height": 9,
        "doorEvents": [
            {"x": 2, "y": 8, "w": 2, "h": 1},
            {"x": 8, "y": 8, "w": 2, "h": 1},
        ],
        "tags": eeu_tags("우니베르마그", "백화점", "시영백화점", "대형상가", "univermag", "department-store", "modernist-retail"),
        "stamps": [
            deck("gl_deck_steel", 0, 0, 12, 2),
            *wall_rows("gl_wall_civic_white", 0, 2, 9, 12, ground_row=True),
            # Grounded cooling tower, skylight, HVAC
            p("gl_prop_cooling_tower_2x2", 1, 0),
            p("gl_prop_skylight_2x1", 5, 0),
            p("gl_prop_hvac", 9, 0),
            # Continuous modernist curtain-ribbon shopping floors
            *[p("gl_win_factory_2x1", x, 3) for x in (1, 3, 5, 7, 9)],
            *[p("gl_win_ribbon", x, 5) for x in (1, 2, 3, 4, 7, 8, 9, 10)],
            p("m094_prop_mosaic_frieze_2x1", 5, 5),
            p("gl_sign_civic_2x1", 5, 7),
            p("gl_awning_teal_2x1", 2, 7),
            p("gl_awning_teal_2x1", 8, 7),
            # Ground-floor entrances & triple vitrine showcases
            p("gl_door_terminal_2x1", 2, 8),
            p("m094_win_gastronom_bay_2x1", 5, 8),
            p("gl_door_terminal_2x1", 8, 8),
        ],
    })

    # 11. Kinoteatr Retro Modernist Cinema (11x8)
    buildings.append({
        "id": "m094_kinoteatr_modernist_cinema",
        "nameKo": "키노테아트르 복고 현대식 영화관",
        "nameEn": "Kinoteatr Retro Modernist Cinema",
        "category": "cultural",
        "style": "eeu-kinoteatr",
        "interior": "cinema",
        "width": 11,
        "height": 8,
        "doorEvents": [
            {"x": 2, "y": 7, "w": 2, "h": 1},
            {"x": 8, "y": 7, "w": 2, "h": 1},
        ],
        "tags": eeu_tags("영화관", "키노테아트르", "극장", "모자이크", "kinoteatr", "cinema", "theater", "retro-modernist"),
        "stamps": [
            # Tall auditorium screen hall box (x=0..7, y=0..8)
            deck("gl_deck_conc", 0, 0, 7, 2),
            *wall_rows("gl_wall_panelka", 0, 2, 8, 7, ground_row=True),
            # Stepped glazed ticket foyer & cafe wing (x=7..11, y=2..8)
            deck("gl_deck_steel", 7, 2, 4, 2),
            *wall_rows("gl_wall_civic_white", 7, 4, 8, 4, ground_row=True),
            # Rooftop projection exhaust & antenna
            p("gl_prop_hvac", 1, 0),
            p("gl_prop_skylight_2x1", 4, 0),
            p("gl_prop_antenna", 9, 2),
            # Large geometric cinema mosaic murals on solid auditorium facade
            p("m094_prop_mosaic_frieze_2x1", 1, 3),
            p("m094_prop_mosaic_frieze_2x1", 4, 3),
            p("gl_sign_civic_2x1", 2, 5),
            # Glazed foyer upper & awnings
            p("gl_win_factory_2x1", 8, 5),
            p("gl_awning_red_2x1", 2, 6),
            p("gl_awning_red_2x1", 8, 6),
            # Cinema lobby & box-office doors + poster bay
            p("gl_door_terminal_2x1", 2, 7),
            p("gl_win_shop_2x1", 4, 7),
            p("gl_door_civic_2x1", 8, 7),
        ],
    })

    # 12. 12-Story Stepped Precast High-Rise Slab (10x13)
    buildings.append({
        "id": "m094_panelka_stepped_tower_13h",
        "nameKo": "12층 계단식 파넬카 고층 아파트",
        "nameEn": "12-Story Stepped Precast High-Rise Slab",
        "category": "residential",
        "style": "eeu-panelka-highrise",
        "interior": "apartment",
        "width": 10,
        "height": 13,
        "doorEvents": [
            {"x": 2, "y": 12, "w": 2, "h": 1},
            {"x": 7, "y": 12, "w": 2, "h": 1},
        ],
        "tags": eeu_tags("고층파넬카", "계단식아파트", "초고층주거", "P-44", "highrise-panelka", "stepped-tower", "apartment"),
        "stamps": [
            # Taller 6-wide primary slab (x=0..6, y=0..13)
            deck("gl_deck_conc", 0, 0, 6, 2),
            *wall_rows("gl_wall_panelka", 0, 2, 13, 6, ground_row=True),
            # Lower 4-wide stepped residential wing (x=6..10, y=3..13)
            deck("gl_deck_conc", 6, 3, 4, 2),
            *wall_rows("gl_wall_panelka", 6, 5, 13, 4, ground_row=True),
            # Grounded elevator machine room, dish, HVAC, antenna (inset inside parapets)
            p("m094_prop_lift_aerial_2x2", 2, 0),
            p("gl_prop_sat_dish", 1, 0),
            p("gl_prop_hvac", 7, 3),
            p("gl_prop_antenna", 8, 3),
            # Dense vertical loggia stacks on main tower
            *[p("m094_win_loggia_panelka_2x1", 1, y) for y in (3, 5, 7, 9)],
            *[p("m094_win_loggia_panelka_2x1", 3, y) for y in (3, 5, 7, 9)],
            # Stepped right wing loggias + stairwell casements
            *[p("m094_win_loggia_panelka_2x1", 7, y) for y in (6, 8, 10)],
            p("gl_win_casement_lit", 1, 11),
            p("gl_win_casement", 4, 11),
            # Twin ground-floor podezd portals
            p("m094_door_podezd_canopy_2x1", 2, 12),
            p("gl_win_casement_lit", 5, 12),
            p("m094_door_podezd_canopy_2x1", 7, 12),
        ],
    })

    # 13. Apteka Neighborhood Pharmacy & Flats (6x7)
    buildings.append({
        "id": "m094_apteka_neighborhood_pharmacy",
        "nameKo": "아프테카 동네 약국·주거복합",
        "nameEn": "Apteka Neighborhood Pharmacy & Flats",
        "category": "commercial",
        "style": "eeu-apteka",
        "interior": "pharmacy",
        "width": 6,
        "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 2, "h": 1},
        ],
        "tags": eeu_tags("아프테카", "약국", "동네약국", "테라코타지붕", "apteka", "pharmacy", "drugstore", "corner-flats"),
        "stamps": [
            *sloped_roof("gl_roof_terra", 0, 0, 6, 2),
            *wall_rows("gl_wall_sandstone", 0, 2, 5, 6, ground_row=False),
            *wall_rows("gl_wall_civic_white", 0, 5, 7, 6, ground_row=True),
            p("m094_prop_dormer_vent_2x1", 2, 1),
            # Upper apartment windows
            p("gl_win_casement_lit", 1, 3),
            p("gl_win_casement", 2, 3),
            p("gl_win_casement_lit", 4, 3),
            # Pharmacy cross sign + teal awning
            p("gl_sign_hospital_1x1", 4, 4),
            p("gl_awning_teal_2x1", 1, 5),
            # Ground floor pharmacy door & display bay
            p("gl_door_civic_2x1", 1, 6),
            p("m094_win_gastronom_bay_2x1", 3, 6),
        ],
    })

    # 14. Central Asian Domed House of Culture (12x10)
    buildings.append({
        "id": "m094_central_asia_cultural_dom",
        "nameKo": "중앙아시아 돔 지붕 문화궁전",
        "nameEn": "Central Asian Domed House of Culture",
        "category": "cultural",
        "style": "ca-dom-kultury",
        "interior": "cultural_center",
        "width": 12,
        "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 1, "h": 1},
            {"x": 5, "y": 9, "w": 2, "h": 1},
            {"x": 10, "y": 9, "w": 1, "h": 1},
        ],
        "tags": eeu_tags("문화궁전", "청록돔", "중앙아시아건축", "타슈켄트", "비슈케크", "domed-palace", "central-asian-modernism", "cultural-center"),
        "stamps": [
            # Tall central domed sanctuary hall (x=3..9, y=0..10)
            deck("gl_deck_sand", 3, 0, 6, 3),
            *wall_rows("gl_wall_sandstone", 3, 3, 10, 6, ground_row=True),
            # Symmetrical copper-teal sloped pavilion wings (x=0..3 and x=9..12, y=3..10)
            *sloped_roof("gl_roof_teal", 0, 3, 3, 2),
            *wall_rows("gl_wall_civic_white", 0, 5, 10, 3, ground_row=True),
            *sloped_roof("gl_roof_teal", 9, 3, 3, 2),
            *wall_rows("gl_wall_civic_white", 9, 5, 10, 3, ground_row=True),
            # Grounded central turquoise dome on solid deck cells
            p("gl_prop_dome_2x2", 5, 0),
            # Ceramic mosaic cultural frieze & arched gallery
            p("m094_prop_mosaic_frieze_2x1", 5, 4),
            *[p("gl_win_arched", x, 6) for x in (4, 5, 6, 7)],
            p("gl_win_mashrabiya", 1, 6),
            p("gl_win_mashrabiya", 10, 6),
            p("gl_sign_civic_2x1", 5, 7),
            # Ground-floor grand central portal + flanking doors
            p("gl_door_apt_1x1", 1, 9),
            p("gl_win_arched", 3, 9),
            p("gl_door_civic_2x1", 5, 9),
            p("gl_win_arched", 8, 9),
            p("gl_door_apt_1x1", 10, 9),
        ],
    })

    # 15. District Post & Telegraph Office (Pochta) (9x8)
    buildings.append({
        "id": "m094_post_telegraph_office",
        "nameKo": "우체국·전신국 통신청사 (포치타)",
        "nameEn": "District Post & Telegraph Office (Pochta)",
        "category": "civic",
        "style": "eeu-post-office",
        "interior": "post_office",
        "width": 9,
        "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 6, "y": 7, "w": 2, "h": 1},
        ],
        "tags": eeu_tags("우체국", "포치타", "전신국", "통신청사", "관공서", "pochta", "post-office", "telegraph", "civic"),
        "stamps": [
            deck("gl_deck_steel", 0, 0, 9, 2),
            *wall_rows("gl_wall_civic_white", 0, 2, 5, 9, ground_row=False),
            *wall_rows("gl_wall_panelka", 0, 5, 8, 9, ground_row=True),
            # Rooftop communications dish, antenna & telemetry penthouse
            p("gl_prop_sat_dish", 1, 0),
            p("gl_prop_penthouse_2x2", 3, 0),
            p("gl_prop_antenna", 7, 0),
            # Ribbon office windows + civic post plaque
            *[p("gl_win_ribbon", x, 3) for x in (1, 2, 3, 5, 6, 7)],
            p("gl_sign_civic_2x1", 1, 5),
            p("gl_win_shop_2x1", 4, 5),
            p("gl_awning_blue_2x1", 1, 6),
            # Public counter portal + parcel loading dock
            p("gl_door_civic_2x1", 1, 7),
            p("gl_win_casement_lit", 4, 7),
            p("gl_door_loading_2x1", 6, 7),
        ],
    })

    # 16. Terracotta-Roof Stalinka Apartment Block (11x10)
    buildings.append({
        "id": "m094_stalinist_terra_apt",
        "nameKo": "테라코타 지붕 스탈린카 아파트",
        "nameEn": "Terracotta-Roof Stalinka Apartment Block",
        "category": "residential",
        "style": "eeu-stalinka",
        "interior": "apartment",
        "width": 11,
        "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 8, "y": 9, "w": 2, "h": 1},
        ],
        "tags": eeu_tags("스탈린카", "고전아파트", "석조아파트", "테라코타", "stalinka", "neoclassical-apt", "masonry", "apartment"),
        "stamps": [
            *sloped_roof("gl_roof_terra", 0, 0, 11, 3),
            *wall_rows("gl_wall_sandstone", 0, 3, 8, 11, ground_row=False),
            *wall_rows("gl_wall_panelka", 0, 8, 11, 11, ground_row=True),
            # Twin snow-guard attic dormers on terracotta roof slope
            p("m094_prop_dormer_vent_2x1", 2, 1),
            p("m094_prop_dormer_vent_2x1", 7, 1),
            # Arched piano-nobile windows & glazed loggias
            *[p("gl_win_arched", x, 4) for x in (1, 3, 5, 7, 9)],
            p("m094_win_loggia_panelka_2x1", 1, 6),
            p("gl_win_casement_lit", 4, 6),
            p("gl_win_casement_lit", 6, 6),
            p("m094_win_loggia_panelka_2x1", 8, 6),
            p("gl_awning_red_2x1", 4, 8),
            # Ground floor civic/residential portals + ground deli showcase
            p("gl_door_civic_2x1", 1, 9),
            p("m094_win_gastronom_bay_2x1", 4, 9),
            p("gl_win_casement", 6, 9),
            p("m094_door_podezd_canopy_2x1", 8, 9),
        ],
    })

    # 17. Microdistrict Panelka Kindergarten & School (11x7)
    buildings.append({
        "id": "m094_panelka_kindergarten_school",
        "nameKo": "단지 내 유치원·초등 보육원",
        "nameEn": "Microdistrict Panelka Kindergarten & School",
        "category": "civic",
        "style": "eeu-det-sad",
        "interior": "school",
        "width": 11,
        "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 2, "h": 1},
            {"x": 7, "y": 6, "w": 2, "h": 1},
        ],
        "tags": eeu_tags("유치원", "보육원", "초등학교", "단지학교", "kindergarten", "det-sad", "school", "microdistrict"),
        "stamps": [
            # Left 5-wide wing (x=0..5, y=0..7)
            deck("gl_deck_conc", 0, 0, 5, 2),
            *wall_rows("gl_wall_civic_white", 0, 2, 7, 5, ground_row=True),
            # Right 6-wide stepped wing (x=5..11, y=1..7)
            deck("gl_deck_conc", 5, 1, 6, 2),
            *wall_rows("gl_wall_civic_white", 5, 3, 7, 6, ground_row=True),
            # Skylight & solar collector on solid roof decks
            p("gl_prop_skylight_2x1", 1, 0),
            p("gl_prop_solar_2x1", 7, 1),
            # Cheerful geometric mosaic + sunlit wide classroom windows
            p("m094_prop_mosaic_frieze_2x1", 1, 2),
            p("gl_win_factory_2x1", 1, 4),
            p("gl_win_factory_2x1", 6, 4),
            p("gl_win_factory_2x1", 8, 4),
            p("gl_awning_teal_2x1", 7, 5),
            # Twin entrances + classroom ground windows
            p("m094_door_podezd_canopy_2x1", 1, 6),
            p("gl_win_shop_2x1", 4, 6),
            p("gl_door_terminal_2x1", 7, 6),
            p("gl_win_casement_lit", 9, 6),
        ],
    })

    # 18. District Public Banya & Heating House (9x8)
    buildings.append({
        "id": "m094_district_heating_banya",
        "nameKo": "지구 대중목욕탕·지역난방 보일러동 (바냐)",
        "nameEn": "District Public Banya & Heating House",
        "category": "service",
        "style": "eeu-banya-boiler",
        "interior": "bathhouse",
        "width": 9,
        "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 6, "y": 7, "w": 2, "h": 1},
        ],
        "tags": eeu_tags("바냐", "대중목욕탕", "지역난방", "보일러실", "banya", "bathhouse", "heating-plant", "utility"),
        "stamps": [
            # Left taller industrial heating/boiler block (x=0..4, y=0..8)
            deck("gl_deck_steel", 0, 0, 4, 2),
            *wall_rows("gl_wall_industrial", 0, 2, 8, 4, ground_row=True),
            # Right copper-teal roofed bathhouse pavilion (x=4..9, y=2..8)
            *sloped_roof("gl_roof_teal", 4, 2, 5, 2),
            *wall_rows("gl_wall_panelka", 4, 4, 8, 5, ground_row=True),
            # Grounded steam cooling tower + bathhouse attic vent dormer nestled on roof slope
            p("gl_prop_cooling_tower_2x2", 1, 0),
            p("m094_prop_dormer_vent_2x1", 5, 3),
            # Boiler clerestory & bathhouse warm windows
            p("gl_win_factory_2x1", 1, 3),
            p("gl_win_casement_lit", 5, 5),
            p("gl_win_casement_lit", 7, 5),
            p("gl_sign_civic_2x1", 5, 6),
            # Boiler service bay + public banya podezd entrance
            p("gl_door_loading_2x1", 1, 7),
            p("gl_win_casement", 4, 7),
            p("m094_door_podezd_canopy_2x1", 6, 7),
        ],
    })

    # 19. Terraced Mid-Rise Precast Panelka Flats (8x9)
    buildings.append({
        "id": "m094_panelka_terrace_duplex",
        "nameKo": "발코니 계단형 중소 파넬카 주택",
        "nameEn": "Terraced Mid-Rise Precast Panelka Flats",
        "category": "residential",
        "style": "eeu-panelka-stepped",
        "interior": "apartment",
        "width": 8,
        "height": 9,
        "doorEvents": [
            {"x": 1, "y": 8, "w": 2, "h": 1},
            {"x": 6, "y": 8, "w": 1, "h": 1},
        ],
        "tags": eeu_tags("중소아파트", "계단형파넬카", "발코니주택", "연립", "midrise-panelka", "terraced-flats", "apartment"),
        "stamps": [
            # Taller 5-wide primary residential volume (x=0..5, y=0..9)
            deck("gl_deck_conc", 0, 0, 5, 2),
            *wall_rows("gl_wall_panelka", 0, 2, 9, 5, ground_row=True),
            # Stepped 3-wide terrace wing (x=5..8, y=2..9)
            deck("gl_deck_conc", 5, 2, 3, 2),
            *wall_rows("gl_wall_panelka", 5, 4, 9, 3, ground_row=True),
            # Grounded elevator machine room + terrace satellite dish
            p("m094_prop_lift_aerial_2x2", 2, 0),
            p("gl_prop_sat_dish", 6, 2),
            # Glazed loggias + warm casements
            p("m094_win_loggia_panelka_2x1", 1, 3),
            p("gl_win_casement_lit", 3, 3),
            p("m094_win_loggia_panelka_2x1", 1, 5),
            p("gl_win_casement", 3, 5),
            p("gl_win_casement_lit", 6, 5),
            p("gl_win_casement_lit", 1, 7),
            p("gl_win_casement", 3, 7),
            p("gl_win_casement", 6, 7),
            # Ground-floor main podezd + wing entry
            p("m094_door_podezd_canopy_2x1", 1, 8),
            p("gl_win_casement_lit", 4, 8),
            p("gl_door_apt_1x1", 6, 8),
        ],
    })

    # 20. Eurasian Microdistrict Trade Center & Arcade (13x9)
    buildings.append({
        "id": "m094_eurasian_trade_arcade",
        "nameKo": "유라시아 지구 종합상가·아케이드",
        "nameEn": "Eurasian Microdistrict Trade Center & Arcade",
        "category": "commercial",
        "style": "eeu-trade-arcade",
        "interior": "shopping_mall",
        "width": 13,
        "height": 9,
        "doorEvents": [
            {"x": 1, "y": 8, "w": 2, "h": 1},
            {"x": 6, "y": 8, "w": 2, "h": 1},
            {"x": 10, "y": 8, "w": 2, "h": 1},
        ],
        "tags": eeu_tags("종합상가", "우니베르삼", "지구상가", "아케이드", "쇼핑센터", "universam", "trade-center", "arcade", "commercial"),
        "stamps": [
            deck("gl_deck_conc", 0, 0, 13, 2),
            *wall_rows("gl_wall_panelka", 0, 2, 6, 13, ground_row=False),
            *wall_rows("gl_wall_civic_white", 0, 6, 9, 13, ground_row=True),
            # Grounded cooling tower, twin skylights, HVAC
            p("gl_prop_cooling_tower_2x2", 1, 0),
            p("gl_prop_skylight_2x1", 5, 0),
            p("gl_prop_skylight_2x1", 8, 0),
            p("gl_prop_hvac", 11, 0),
            # Upper modernist gallery & ceramic mosaic emblem
            p("gl_win_factory_2x1", 1, 3),
            p("m094_prop_mosaic_frieze_2x1", 5, 3),
            p("gl_sign_civic_2x1", 7, 3),
            p("gl_win_factory_2x1", 10, 3),
            *[p("gl_win_ribbon", x, 5) for x in (1, 2, 4, 5, 7, 8, 10, 11)],
            # Lower arcade awnings
            p("gl_awning_blue_2x1", 1, 7),
            p("gl_awning_red_2x1", 4, 7),
            p("gl_awning_blue_2x1", 6, 7),
            # Triple ground-floor entrances & gastronom display bays
            p("gl_door_terminal_2x1", 1, 8),
            p("m094_win_gastronom_bay_2x1", 4, 8),
            p("gl_door_terminal_2x1", 6, 8),
            p("m094_win_gastronom_bay_2x1", 8, 8),
            p("gl_door_loading_2x1", 10, 8),
        ],
    })

    return buildings


def main() -> None:
    saved_parts = build_bespoke_parts()
    print(f"[{PACK_ID}] Generated {len(saved_parts)} bespoke parts -> {PARTS_DIR.relative_to(REPO)}")
    buildings = build_specs()
    build_modern_pack(PACK_ID, PACK_CODE, REGION, PACK_TITLE, buildings)


if __name__ == "__main__":
    main()
