"""Global Modern 2,000 Pack `m043_eu_amsterdam_canal` — Amsterdam & Bruges Canal Houses.

Authors 6 bespoke `m043_*` Dutch/Flemish canal-house 16px modular parts
(stepped gable crown, bell/neck gable crown, Bruges Gothic gable crown,
hoist beam & attic hatch, tall Dutch sash window, canal shopfront signboard)
+ 20 distinct Amsterdam/Bruges gabled canal houses & shops into:
    tiledata/modern-city/global2000/packs/m043_eu_amsterdam_canal/

Run:
    PYTHONPATH=harness/building-gen python3 scripts/content/modern-bgen-v2/packs/m043_eu_amsterdam_canal.py
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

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

PACK_ID = "m043_eu_amsterdam_canal"
PACK_CODE = "m043"
REGION = "eu"
PACK_TITLE = "유럽 암스테르담 운하 박공주택 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# 6 Bespoke Amsterdam / Bruges Canal-House Parts (`m043_*`)
# ---------------------------------------------------------------------------

def make_m043_prop_gable_step_3x2() -> Image.Image:
    """48x32 classic Amsterdam dark-brick stepped gable (`Trapgevel`) with hoist beam."""
    im = Image.new("RGBA", (48, 32), TRANSPARENT)
    # Dark Amsterdam canal brick (`cha`), sandstone coping (`cream`/`white`),
    # heritage Dutch green shutters (`midori`), hoist timber (`darkwood`/`wood`), iron (`steel`).
    br_out = rc("cha", 1)
    br_dk = rc("cha", 2)
    br_md = rc("cha", 3)
    br_lt = rc("cha", 4)
    cr_lo = rc("cream", 2)
    cr_md = rc("cream", 4)
    cr_hi = rc("cream", 6)
    wh_hi = rc("white", 6)
    st_out = rc("stone", 1)
    st_md = rc("stone", 4)
    md_out = rc("midori", 0)
    md_dk = rc("midori", 2)
    md_lt = rc("midori", 4)
    dw_out = rc("darkwood", 1)
    wd_hi = rc("wood", 5)
    sr_out = rc("steel", 1)
    sr_hi = rc("steel", 5)
    gl_md = rc("glass", 3)
    gl_hi = rc("glass", 5)

    # 4 stepped brick tiers from top crown down to full eave cornice (y=2..31)
    tiers = [
        (2, 7, 18, 30),    # top crown step
        (7, 13, 12, 36),   # upper step
        (13, 20, 6, 42),   # mid step
        (20, 29, 2, 46),   # lower wide base
    ]
    for y0, y1, x0, x1 in tiers:
        _fill(im, x0, y0, x1, y1, br_out)
        _fill(im, x0 + 1, y0 + 1, x1 - 1, y1, br_md)
        # Subtle sunlit brick courses & Flemish bond mortar rhythm
        for by in range(y0 + 1, y1, 2):
            _fill(im, x0 + 1, by, x1 - 1, by + 1, br_lt if by % 4 == 1 else br_dk)
            off = 2 if (by // 2) % 2 else 0
            for bx in range(x0 + 2 + off, x1 - 2, 4):
                _set(im, bx, by, br_out)

    # Crisp white/cream sandstone coping caps on every stepped shoulder
    copings = [
        (17, 31, 1),   # apex cap
        (11, 19, 6),   # left upper shoulder
        (29, 37, 6),   # right upper shoulder
        (5, 13, 12),   # left mid shoulder
        (35, 43, 12),  # right mid shoulder
        (1, 7, 19),    # left lower shoulder
        (41, 47, 19),  # right lower shoulder
    ]
    for cx0, cx1, cy in copings:
        _fill(im, cx0, cy, cx1, cy + 2, st_out)
        _fill(im, cx0 + 1, cy, cx1 - 1, cy + 1, wh_hi)
        _fill(im, cx0 + 1, cy + 1, cx1 - 1, cy + 2, cr_md)

    # Central apex stone finial & date tablet
    _fill(im, 22, 0, 26, 2, wh_hi)
    _set(im, 21, 1, st_out)
    _set(im, 26, 1, st_out)

    # Projecting timber hoist beam (`Hijsbalk`) + wrought-iron pulley hook (y=4..10)
    _fill(im, 22, 4, 26, 7, dw_out)
    _fill(im, 23, 4, 25, 6, wd_hi)
    _fill(im, 23, 7, 25, 9, sr_out)
    _set(im, 23, 9, sr_hi)
    _set(im, 24, 9, sr_out)
    _set(im, 25, 8, sr_hi)

    # Central attic loading shutter & glazed fanlight transom (x=18..30, y=11..27)
    _fill(im, 18, 11, 30, 28, st_out)
    _fill(im, 19, 12, 29, 27, wh_hi)
    # Upper glazed transom pane (y=13..16)
    _fill(im, 20, 13, 28, 16, gl_md)
    _set(im, 21, 14, gl_hi)
    _set(im, 22, 13, gl_hi)
    _fill(im, 23, 13, 25, 16, cr_hi)
    # Dark-green Dutch planked loading shutters (y=17..26)
    _fill(im, 20, 17, 28, 26, md_out)
    _fill(im, 21, 18, 23, 25, md_lt)
    _fill(im, 25, 18, 27, 25, md_dk)
    _fill(im, 23, 17, 25, 26, cr_md)
    # Small flanking attic casement slits (x=10..14 and x=34..38, y=21..27)
    for sx in (10, 34):
        _fill(im, sx, 21, sx + 4, 27, st_out)
        _fill(im, sx + 1, 22, sx + 3, 26, gl_md)
        _set(im, sx + 1, 23, gl_hi)
        _fill(im, sx, 26, sx + 4, 27, cr_hi)

    # Full-width grounded sandstone cornice band at y=28..32
    _fill(im, 1, 28, 47, 32, st_out)
    _fill(im, 2, 28, 46, 29, wh_hi)
    _fill(im, 2, 29, 46, 31, cr_md)
    for dx in range(3, 45, 3):
        _set(im, dx, 30, cr_lo)
    _fill(im, 1, 31, 47, 32, st_md)
    return im


def make_m043_prop_gable_bell_3x2() -> Image.Image:
    """48x32 Amsterdam Baroque bell/neck gable (`Klokgevel`) with sandstone scrolls & hoist."""
    im = Image.new("RGBA", (48, 32), TRANSPARENT)
    br_out = rc("brick", 1)
    br_dk = rc("brick", 2)
    br_md = rc("brick", 3)
    br_lt = rc("brick", 4)
    cr_lo = rc("cream", 2)
    cr_md = rc("cream", 4)
    cr_hi = rc("cream", 6)
    wh_hi = rc("white", 6)
    st_out = rc("stone", 1)
    st_md = rc("stone", 4)
    gd_md = rc("yellow", 3)
    gd_hi = rc("yellow", 5)
    dw_out = rc("darkwood", 1)
    wd_hi = rc("wood", 5)
    sr_out = rc("steel", 1)
    gl_dk = rc("glass", 1)
    gl_md = rc("glass", 3)
    gl_hi = rc("glass", 5)

    # Bell-shaped silhouette spans (y, x0, x1)
    bell_spans = [
        (2, 18, 30),
        (3, 16, 32),
        (4, 15, 33),
        (5, 14, 34),
        (6, 14, 34),
        (7, 14, 34),
        (8, 13, 35),
        (9, 13, 35),
        (10, 12, 36),
        (11, 11, 37),
        (12, 10, 38),
        (13, 9, 39),
        (14, 8, 40),
        (15, 7, 41),
        (16, 6, 42),
        (17, 5, 43),
        (18, 4, 44),
        (19, 3, 45),
    ]
    for y, x0, x1 in bell_spans:
        _fill(im, x0, y, x1, y + 1, st_out)
        # Carved cream sandstone outer scroll rim (2px thick on each side)
        _fill(im, x0 + 1, y, x0 + 3, y + 1, wh_hi if y < 12 else cr_hi)
        _fill(im, x1 - 3, y, x1 - 1, y + 1, cr_md)
        # Warm red-brick inner core
        if x1 - x0 > 6:
            _fill(im, x0 + 3, y, x1 - 3, y + 1, br_md if y % 2 == 0 else br_lt)
            if y % 2 == 1:
                for bx in range(x0 + 4, x1 - 4, 4):
                    _set(im, bx, y, br_dk)

    # Lower full-width attic body (y=20..28)
    _fill(im, 2, 20, 46, 29, br_out)
    _fill(im, 3, 20, 45, 28, br_md)
    for y in (21, 23, 25, 27):
        _fill(im, 3, y, 45, y + 1, br_lt)
        for bx in range(5 + (y % 3), 43, 4):
            _set(im, bx, y, br_dk)
    # Sandstone volute scroll curls flanking the bell waist (x=3..8 and x=40..45)
    for sx in (3, 40):
        _fill(im, sx, 19, sx + 5, 27, st_out)
        _fill(im, sx + 1, 20, sx + 4, 26, cr_hi)
        _set(im, sx + 2, 22, cr_lo)
        _set(im, sx + 2, 24, wh_hi)

    # Top curved Baroque crest pediment & gilded finial orb (y=0..4)
    _fill(im, 22, 0, 26, 2, gd_hi)
    _set(im, 23, 0, wh_hi)
    _fill(im, 17, 1, 31, 3, st_out)
    _fill(im, 18, 2, 30, 3, wh_hi)
    _fill(im, 20, 3, 28, 4, gd_md)

    # Timber hoist beam & iron hook protruding beneath pediment (y=5..10)
    _fill(im, 22, 5, 26, 8, dw_out)
    _fill(im, 23, 5, 25, 7, wd_hi)
    _fill(im, 23, 8, 25, 10, sr_out)
    _set(im, 24, 10, cr_hi)

    # Carved sandstone date-stone cartouche (y=11..13)
    _fill(im, 19, 11, 29, 14, st_out)
    _fill(im, 20, 12, 28, 13, cr_hi)
    _set(im, 22, 12, gd_md)
    _set(im, 25, 12, gd_md)

    # Tall arched Amsterdam attic window with white cross-sash (x=18..30, y=15..27)
    _fill(im, 18, 15, 30, 28, st_out)
    _fill(im, 19, 16, 29, 27, wh_hi)
    _fill(im, 20, 17, 28, 26, gl_md)
    _fill(im, 20, 17, 28, 19, gl_dk)
    _fill(im, 23, 17, 25, 26, wh_hi)
    _fill(im, 20, 21, 28, 22, wh_hi)
    _set(im, 21, 23, gl_hi)
    _set(im, 26, 20, gl_hi)

    # Grounded limestone dentil cornice along y=28..32
    _fill(im, 1, 28, 47, 32, st_out)
    _fill(im, 2, 28, 46, 29, wh_hi)
    _fill(im, 2, 29, 46, 31, cr_md)
    for dx in range(4, 45, 4):
        _set(im, dx, 30, cr_lo)
    _fill(im, 1, 31, 47, 32, st_md)
    return im


def make_m043_prop_gable_bruges_3x2() -> Image.Image:
    """48x32 Bruges/Antwerp Flemish red-brick stepped guild gable with Gothic blind arches."""
    im = Image.new("RGBA", (48, 32), TRANSPARENT)
    ak_out = rc("aka", 0)
    ak_dk = rc("aka", 2)
    ak_md = rc("aka", 3)
    ak_lt = rc("aka", 4)
    cr_md = rc("cream", 4)
    cr_hi = rc("cream", 6)
    kn_md = rc("kinari", 4)
    st_out = rc("stone", 1)
    st_md = rc("stone", 4)
    gd_md = rc("yellow", 3)
    gd_hi = rc("yellow", 5)
    yl_hi = rc("yellow", 4)
    or_md = rc("orange", 3)
    gl_dk = rc("glass", 1)

    # 5 crisp Flemish stepped guild tiers
    tiers = [
        (3, 7, 19, 29),
        (7, 12, 14, 34),
        (12, 17, 9, 39),
        (17, 22, 5, 43),
        (22, 29, 2, 46),
    ]
    for y0, y1, x0, x1 in tiers:
        _fill(im, x0, y0, x1, y1, ak_out)
        _fill(im, x0 + 1, y0 + 1, x1 - 1, y1, ak_md)
        for by in range(y0 + 1, y1, 2):
            _fill(im, x0 + 1, by, x1 - 1, by + 1, ak_lt if by % 4 == 1 else ak_dk)

    # Gilded Bruges guild pinnacle spire at apex (y=0..4)
    _fill(im, 23, 0, 25, 3, gd_hi)
    _fill(im, 21, 2, 27, 4, st_out)
    _fill(im, 22, 2, 26, 3, cr_hi)
    _set(im, 24, 1, gd_md)

    # Saddle-stone coping caps on all 5 stepped shoulders
    for cx0, cx1, cy in (
        (13, 20, 6), (28, 35, 6),
        (8, 15, 11), (33, 40, 11),
        (4, 10, 16), (38, 44, 16),
        (1, 6, 21), (42, 47, 21),
    ):
        _fill(im, cx0, cy, cx1, cy + 2, st_out)
        _fill(im, cx0 + 1, cy, cx1 - 1, cy + 1, cr_hi)
        _fill(im, cx0 + 1, cy + 1, cx1 - 1, cy + 2, cr_md)

    # 3 Bruges Gothic recessed blind lancet arches (left, tall lit center, right)
    # Left & right blind plaster arches
    for ax in (10, 32):
        _fill(im, ax, 17, ax + 6, 28, ak_out)
        _fill(im, ax + 2, 16, ax + 4, 17, ak_out)
        _fill(im, ax + 1, 18, ax + 5, 27, kn_md)
        _fill(im, ax + 2, 17, ax + 4, 18, cr_hi)
        # Subtle recessed brick mullion
        _fill(im, ax + 2, 20, ax + 4, 27, cr_md)
        _fill(im, ax + 1, 27, ax + 5, 28, cr_hi)

    # Tall central pointed-arch guild window with warm backlit leaded panes (x=19..29, y=9..28)
    _fill(im, 19, 11, 29, 28, st_out)
    _fill(im, 21, 9, 27, 11, st_out)
    _fill(im, 22, 10, 26, 12, cr_hi)
    _fill(im, 20, 12, 28, 27, cr_md)
    _fill(im, 21, 13, 27, 26, gl_dk)
    _fill(im, 21, 15, 27, 25, or_md)
    _fill(im, 22, 16, 26, 24, yl_hi)
    # Stone gothic tracery cross
    _fill(im, 23, 13, 25, 26, cr_hi)
    _fill(im, 21, 19, 27, 20, cr_hi)

    # Grounded stone frieze cornice along y=28..32
    _fill(im, 1, 28, 47, 32, st_out)
    _fill(im, 2, 28, 46, 29, cr_hi)
    _fill(im, 2, 29, 46, 31, st_md)
    for dx in range(3, 45, 3):
        _set(im, dx, 29, cr_md)
    _fill(im, 1, 31, 47, 32, ak_out)
    return im


def make_m043_prop_hoist_beam_1x1() -> Image.Image:
    """16x16 Amsterdam canal hoist beam (`Hijsbalk`) + iron hook + green attic hatch."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    st_out = rc("stone", 1)
    cr_md = rc("cream", 4)
    cr_hi = rc("cream", 6)
    wh_hi = rc("white", 6)
    dw_out = rc("darkwood", 1)
    wd_md = rc("wood", 4)
    wd_hi = rc("wood", 6)
    sr_out = rc("steel", 1)
    sr_hi = rc("steel", 5)
    md_out = rc("midori", 0)
    md_dk = rc("midori", 2)
    md_lt = rc("midori", 4)
    gd_hi = rc("yellow", 4)

    # Carved stone lintel & cream hood (y=1..4)
    _fill(im, 2, 1, 14, 4, st_out)
    _fill(im, 3, 2, 13, 3, wh_hi)

    # Projecting darkwood hoist beam (x=6..10, y=0..4) + iron pulley hook (y=4..7)
    _fill(im, 6, 0, 10, 4, dw_out)
    _fill(im, 7, 1, 9, 3, wd_hi)
    _set(im, 7, 0, wd_md)
    _fill(im, 7, 4, 9, 6, sr_out)
    _set(im, 8, 6, sr_hi)
    _set(im, 7, 6, sr_out)

    # Heritage Dutch forest-green attic loading hatch beneath hoist (x=3..13, y=5..15)
    _fill(im, 3, 5, 13, 15, st_out)
    _fill(im, 4, 6, 12, 14, wh_hi)
    _fill(im, 5, 7, 11, 13, md_out)
    _fill(im, 5, 7, 8, 13, md_lt)
    _fill(im, 8, 7, 11, 13, md_dk)
    # Center seam + brass latch
    _fill(im, 7, 7, 9, 13, md_out)
    _set(im, 7, 10, gd_hi)
    _set(im, 8, 10, gd_hi)
    # Grounded sill at y=14..16
    _fill(im, 2, 14, 14, 15, cr_hi)
    _fill(im, 2, 15, 14, 16, cr_md)
    return im


def make_m043_win_dutch_tall_1x1() -> Image.Image:
    """16x16 iconic Amsterdam tall multi-pane white-sash & green-trim canal window."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    st_out = rc("stone", 1)
    cr_md = rc("cream", 4)
    cr_hi = rc("cream", 6)
    wh_hi = rc("white", 6)
    md_out = rc("midori", 0)
    md_md = rc("midori", 3)
    gl_dk = rc("glass", 1)
    gl_md = rc("glass", 3)
    gl_hi = rc("glass", 5)

    # Sandstone lintel keystone header (y=0..2)
    _fill(im, 2, 0, 14, 2, st_out)
    _fill(im, 3, 1, 13, 2, cr_md)
    _fill(im, 7, 0, 9, 2, cr_hi)

    # Heritage Dutch forest-green outer casing (x=2..14, y=2..14)
    _fill(im, 2, 2, 14, 14, md_out)
    _fill(im, 3, 2, 13, 13, md_md)

    # Crisp white inner wooden sash frame (x=3..13, y=3..13)
    _fill(im, 3, 3, 13, 13, wh_hi)

    # Deep blue-grey reflective glazing (x=4..12, y=4..12)
    _fill(im, 4, 4, 12, 12, gl_md)
    _fill(im, 4, 4, 12, 6, gl_dk)
    # Diagonal sky glints
    _set(im, 5, 7, gl_hi)
    _set(im, 6, 6, gl_hi)
    _set(im, 10, 10, gl_hi)
    _set(im, 11, 9, gl_hi)

    # Iconic 6-pane Dutch cross-mullions (`Kruiskozijn`)
    _fill(im, 7, 4, 9, 12, wh_hi)
    _fill(im, 4, 6, 12, 7, wh_hi)
    _fill(im, 4, 9, 12, 10, cr_hi)

    # Projecting sandstone sill + drop shadow (y=13..16)
    _fill(im, 1, 13, 15, 14, cr_hi)
    _fill(im, 2, 14, 14, 15, cr_md)
    _fill(im, 2, 15, 14, 16, st_out)
    return im


def make_m043_prop_canal_sign_2x1() -> Image.Image:
    """32x16 Dutch canal-house wrought-iron & forest-green shop signboard with twin lanterns."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    sr_out = rc("steel", 1)
    sr_md = rc("steel", 3)
    md_out = rc("midori", 0)
    md_dk = rc("midori", 2)
    md_lt = rc("midori", 3)
    cr_hi = rc("cream", 6)
    gd_md = rc("yellow", 3)
    gd_hi = rc("yellow", 5)
    or_hi = rc("orange", 4)
    rd_md = rc("red", 3)

    # Wrought-iron top mounting brackets (y=1..3, 8-connected to board)
    _fill(im, 6, 1, 8, 3, sr_out)
    _fill(im, 24, 1, 26, 3, sr_out)
    _set(im, 7, 1, sr_md)
    _set(im, 25, 1, sr_md)

    # Main forest-green & gilded Dutch shop fascia board (x=4..28, y=3..14)
    _fill(im, 4, 3, 28, 14, md_out)
    _fill(im, 5, 4, 27, 13, gd_md)
    _fill(im, 6, 5, 26, 12, md_dk)
    _fill(im, 6, 5, 26, 6, md_lt)

    # Decorative cream/gold lettering & central Dutch tulip/cheese emblem medallion
    _fill(im, 14, 6, 18, 11, gd_hi)
    _fill(im, 15, 7, 17, 10, rd_md)
    _set(im, 15, 7, or_hi)
    for lx in (8, 11, 20, 23):
        _fill(im, lx, 7, lx + 2, 10, cr_hi)
        _set(im, lx + 1, 8, gd_hi)

    # Twin warm brass canal coach-lanterns mounted on left & right ends (x=1..4, x=28..31)
    for lx in (1, 28):
        _fill(im, lx, 4, lx + 3, 12, sr_out)
        _fill(im, lx + 1, 5, lx + 2, 10, gd_hi)
        _set(im, lx + 1, 8, or_hi)
        _set(im, lx + 1, 4, gd_md)

    # Crisp wall cast shadow under signboard (y=14..15)
    _fill(im, 5, 14, 27, 15, sr_out)
    return im


def build_bespoke_parts() -> list[str]:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    parts: list[tuple[str, Image.Image]] = [
        ("m043_prop_gable_step_3x2", make_m043_prop_gable_step_3x2()),
        ("m043_prop_gable_bell_3x2", make_m043_prop_gable_bell_3x2()),
        ("m043_prop_gable_bruges_3x2", make_m043_prop_gable_bruges_3x2()),
        ("m043_prop_hoist_beam_1x1", make_m043_prop_hoist_beam_1x1()),
        ("m043_win_dutch_tall_1x1", make_m043_win_dutch_tall_1x1()),
        ("m043_prop_canal_sign_2x1", make_m043_prop_canal_sign_2x1()),
    ]
    ids: list[str] = []
    for pid, im in parts:
        save_modern_part(im, PARTS_DIR / f"{pid}.png")
        ids.append(pid)
    return ids


# ---------------------------------------------------------------------------
# Blueprint Stamp Helpers
# ---------------------------------------------------------------------------

def deck(prefix: str, x: int, y: int, w: int, h: int) -> dict[str, Any]:
    assert h >= 2, f"Deck height must be >= 2 (got {h})"
    return {
        "macro": "deck_9slice",
        "x": x, "y": y, "w": w, "h": h,
        "nw": f"{prefix}_nw", "n": f"{prefix}_n", "ne": f"{prefix}_ne",
        "w_edge": f"{prefix}_w", "center": [f"{prefix}_cA", f"{prefix}_cB"], "e_edge": f"{prefix}_e",
        "sw": f"{prefix}_sw", "s": f"{prefix}_s", "se": f"{prefix}_se",
    }


def sloped_roof(prefix: str, x: int, y: int, w: int, h: int) -> list[dict[str, Any]]:
    assert h >= 2, f"Sloped roof height must be >= 2 (got {h})"
    ops: list[dict[str, Any]] = [
        {
            "macro": "wall_span", "x": x, "y": y, "w": w,
            "left": f"{prefix}_ridge_l", "mids": [f"{prefix}_ridge_m"], "right": f"{prefix}_ridge_r",
        }
    ]
    for dy in range(1, h - 1):
        ops.append({
            "macro": "wall_span", "x": x, "y": y + dy, "w": w,
            "left": f"{prefix}_slope_l",
            "mids": [f"{prefix}_slope_mA", f"{prefix}_slope_mB"],
            "right": f"{prefix}_slope_r",
        })
    ops.append({
        "macro": "wall_span", "x": x, "y": y + h - 1, "w": w,
        "left": f"{prefix}_eave_l", "mids": [f"{prefix}_eave_m"], "right": f"{prefix}_eave_r",
    })
    return ops


def walls(prefix: str, x: int, y0: int, y1: int, w: int, *, include_gf: bool = True) -> list[dict[str, Any]]:
    """Stamp wall spans from y0..y1 (inclusive); bottom row y1 uses gf_ plinth if include_gf."""
    ops: list[dict[str, Any]] = []
    for gy in range(y0, y1 + 1):
        if include_gf and gy == y1:
            ops.append({
                "macro": "wall_span", "x": x, "y": gy, "w": w,
                "left": f"{prefix}_gf_l", "mids": [f"{prefix}_gf_m"], "right": f"{prefix}_gf_r",
            })
        else:
            ops.append({
                "macro": "wall_span", "x": x, "y": gy, "w": w,
                "left": f"{prefix}_l",
                "mids": [f"{prefix}_mA", f"{prefix}_mB"] if gy % 2 == 0 else [f"{prefix}_mB", f"{prefix}_mA"],
                "right": f"{prefix}_r",
            })
    return ops


def st(part: str, x: int, y: int) -> dict[str, Any]:
    return {"part": part, "x": x, "y": y}


# ---------------------------------------------------------------------------
# 20 Distinct Amsterdam / Bruges Canal Houses & Shops
# ---------------------------------------------------------------------------

def build_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = [
        # 1. Narrow 5-wide dark-brick canal house (5x9)
        {
            "id": "m043_01_narrow_brick_house",
            "nameKo": "좁은 적벽돌 운하 박공주택",
            "nameEn": "Narrow 5-Wide Dark-Brick Canal House",
            "category": "residential",
            "style": "eu_amsterdam_canal",
            "interior": "townhouse",
            "width": 5,
            "height": 9,
            "doorEvents": [{"x": 2, "y": 8, "w": 1, "h": 1, "label": "운하 주택 현관"}],
            "tags": ["암스테르담", "운하주택", "계단박공", "협소주택", "적벽돌", "amsterdam", "canal-house", "stepped-gable", "narrow"],
            "stamps": [
                *sloped_roof("eu_roof_slate", 0, 0, 5, 2),
                *walls("eu_wall_victorian", 0, 2, 8, 5),
                # Stepped Dutch gable crown grounded on solid roof cells (x=1..3, y=0..1)
                st("m043_prop_gable_step_3x2", 1, 0),
                # Tall Amsterdam 3-bay Dutch sash window rhythm (rows 2..7)
                st("m043_win_dutch_tall_1x1", 1, 2),
                st("eu_win_casement_lit", 2, 2),
                st("m043_win_dutch_tall_1x1", 3, 2),
                st("m043_win_dutch_tall_1x1", 1, 3),
                st("m043_win_dutch_tall_1x1", 2, 3),
                st("m043_win_dutch_tall_1x1", 3, 3),
                st("eu_win_casement_lit", 1, 4),
                st("m043_win_dutch_tall_1x1", 2, 4),
                st("m043_win_dutch_tall_1x1", 3, 4),
                st("m043_win_dutch_tall_1x1", 1, 5),
                st("eu_win_casement_lit", 2, 5),
                st("m043_win_dutch_tall_1x1", 3, 5),
                st("m043_win_dutch_tall_1x1", 1, 6),
                st("m043_win_dutch_tall_1x1", 2, 6),
                st("eu_win_casement_lit", 3, 6),
                st("eu_prop_flowerbox_1x1", 1, 7),
                st("eu_win_arched", 2, 7),
                st("eu_prop_flowerbox_1x1", 3, 7),
                # Ground floor canal stoop entry (row 8)
                st("m043_win_dutch_tall_1x1", 1, 8),
                st("eu_door_med_1x1", 2, 8),
                st("eu_win_casement_lit", 3, 8),
            ],
        },

        # 2. Twin stepped-gable Dutch townhouses (10x9)
        {
            "id": "m043_02_twin_stepped_townhouses",
            "nameKo": "쌍둥이 계단박공 운하 타운하우스",
            "nameEn": "Twin Stepped-Gable Dutch Townhouses",
            "category": "residential",
            "style": "eu_amsterdam_canal",
            "interior": "townhouse",
            "width": 10,
            "height": 9,
            "doorEvents": [
                {"x": 2, "y": 8, "w": 1, "h": 1, "label": "좌측 운하 주택 현관"},
                {"x": 7, "y": 8, "w": 1, "h": 1, "label": "우측 운하 주택 현관"},
            ],
            "tags": ["쌍둥이주택", "계단박공", "암스테르담", "연립주택", "타운하우스", "twin-gable", "amsterdam", "townhouse"],
            "stamps": [
                # Left taller brick townhouse (x=0..4, roof y=0..1)
                *sloped_roof("eu_roof_slate", 0, 0, 5, 2),
                *walls("eu_wall_victorian", 0, 2, 8, 5),
                # Right slightly shorter warm ochre townhouse (x=5..9, roof y=1..2)
                *sloped_roof("eu_roof_red", 5, 1, 5, 2),
                *walls("eu_wall_ochre", 5, 3, 8, 5),
                # Twin authentic Dutch gable crowns on solid roof cells
                st("m043_prop_gable_step_3x2", 1, 0),
                st("m043_prop_gable_bell_3x2", 6, 1),
                # Left townhouse facade (rows 2..7)
                st("m043_win_dutch_tall_1x1", 1, 2),
                st("m043_win_dutch_tall_1x1", 3, 2),
                st("m043_win_dutch_tall_1x1", 1, 3),
                st("eu_win_casement_lit", 2, 3),
                st("m043_win_dutch_tall_1x1", 3, 3),
                st("eu_win_casement_lit", 1, 4),
                st("m043_win_dutch_tall_1x1", 2, 4),
                st("m043_win_dutch_tall_1x1", 3, 4),
                st("m043_win_dutch_tall_1x1", 1, 5),
                st("m043_win_dutch_tall_1x1", 3, 5),
                st("eu_win_french_balc", 1, 6),
                st("eu_win_french_balc", 3, 6),
                st("eu_prop_flowerbox_1x1", 1, 7),
                st("eu_win_casement_lit", 2, 7),
                st("eu_prop_flowerbox_1x1", 3, 7),
                # Right townhouse facade (rows 3..7)
                st("eu_win_shutter", 6, 3),
                st("eu_win_casement_lit", 7, 3),
                st("eu_win_shutter", 8, 3),
                st("m043_win_dutch_tall_1x1", 6, 4),
                st("m043_win_dutch_tall_1x1", 7, 4),
                st("m043_win_dutch_tall_1x1", 8, 4),
                st("eu_win_casement_lit", 6, 5),
                st("eu_win_arched", 7, 5),
                st("eu_win_casement", 8, 5),
                st("m043_win_dutch_tall_1x1", 6, 6),
                st("m043_win_dutch_tall_1x1", 8, 6),
                st("eu_prop_flowerbox_1x1", 6, 7),
                st("eu_win_arched", 7, 7),
                st("eu_prop_flowerbox_1x1", 8, 7),
                # Ground floor twin entrances (row 8)
                st("m043_win_dutch_tall_1x1", 1, 8),
                st("eu_door_med_1x1", 2, 8),
                st("eu_win_casement_lit", 3, 8),
                st("eu_win_casement_lit", 6, 8),
                st("gl_door_apt_1x1", 7, 8),
                st("m043_win_dutch_tall_1x1", 8, 8),
            ],
        },

        # 3. Amsterdam brown-cafe pub (7x8)
        {
            "id": "m043_03_brown_cafe_pub",
            "nameKo": "암스테르담 브라운카페 펍",
            "nameEn": "Amsterdam Brown-Cafe Pub",
            "category": "commercial",
            "style": "eu_amsterdam_canal",
            "interior": "pub",
            "width": 7,
            "height": 8,
            "doorEvents": [{"x": 1, "y": 7, "w": 2, "h": 1, "label": "브라운카페 펍 입구"}],
            "tags": ["브라운카페", "펍", "암스테르담", "선술집", "운하카페", "brown-cafe", "pub", "bruin-cafe", "amsterdam"],
            "stamps": [
                *sloped_roof("eu_roof_slate", 0, 0, 7, 2),
                *walls("eu_wall_victorian", 0, 2, 7, 7),
                # Bell gable crown + brick chimney pots grounded on roof
                st("eu_prop_chimney_pots", 1, 0),
                st("m043_prop_gable_bell_3x2", 2, 0),
                st("eu_prop_chimney_pots", 5, 0),
                # Upper residential/parlor floors (rows 2..5)
                st("m043_win_dutch_tall_1x1", 1, 2),
                st("eu_win_casement_lit", 3, 2),
                st("m043_win_dutch_tall_1x1", 5, 2),
                st("eu_win_casement_lit", 1, 3),
                st("m043_win_dutch_tall_1x1", 2, 3),
                st("m043_win_dutch_tall_1x1", 4, 3),
                st("eu_win_casement_lit", 5, 3),
                st("eu_win_arched", 1, 4),
                st("eu_win_casement_lit", 3, 4),
                st("eu_win_arched", 5, 4),
                st("eu_prop_flowerbox_1x1", 1, 5),
                st("m043_prop_canal_sign_2x1", 2, 5),
                st("eu_prop_flowerbox_1x1", 5, 5),
                # Awning & pub signage band (row 6)
                st("eu_awning_bistro_2x1", 1, 6),
                st("eu_win_casement_lit", 3, 6),
                st("eu_awning_bistro_2x1", 4, 6),
                # Ground floor classic darkwood pub entrance & display window (row 7)
                st("eu_door_pub_2x1", 1, 7),
                st("eu_win_shop_2x1", 4, 7),
            ],
        },

        # 4. Dutch cheese & bakery shop (6x8)
        {
            "id": "m043_04_cheese_bakery_shop",
            "nameKo": "네덜란드 치즈·베이커리 상점",
            "nameEn": "Dutch Cheese & Bakery Shop",
            "category": "commercial",
            "style": "eu_amsterdam_canal",
            "interior": "bakery",
            "width": 6,
            "height": 8,
            "doorEvents": [{"x": 4, "y": 7, "w": 1, "h": 1, "label": "치즈·베이커리 입구"}],
            "tags": ["치즈상점", "베이커리", "고다치즈", "빵집", "네덜란드", "cheese-shop", "bakery", "dutch", "gouda"],
            "stamps": [
                *sloped_roof("eu_roof_terra", 0, 0, 6, 2),
                *walls("eu_wall_ochre", 0, 2, 7, 6),
                # Stepped gable + chimney grounded on terracotta roof
                st("m043_prop_gable_step_3x2", 1, 0),
                st("eu_prop_chimney_pots", 4, 0),
                # Upper bakery living quarters (rows 2..5)
                st("m043_win_dutch_tall_1x1", 1, 2),
                st("m043_prop_hoist_beam_1x1", 4, 2),
                st("eu_win_casement_lit", 1, 3),
                st("m043_win_dutch_tall_1x1", 2, 3),
                st("m043_win_dutch_tall_1x1", 4, 3),
                st("m043_win_dutch_tall_1x1", 1, 4),
                st("eu_win_casement_lit", 3, 4),
                st("m043_win_dutch_tall_1x1", 4, 4),
                st("eu_prop_flowerbox_1x1", 1, 5),
                st("m043_prop_canal_sign_2x1", 2, 5),
                st("eu_prop_flowerbox_1x1", 4, 5),
                # Cafe awning over display window (row 6)
                st("eu_awning_cafe_2x1", 1, 6),
                st("eu_win_casement_lit", 4, 6),
                # Ground floor display showcase + arched shop door (row 7)
                st("eu_win_shop_2x1", 1, 7),
                st("eu_door_med_1x1", 4, 7),
            ],
        },

        # 5. Canal-side art gallery (7x9)
        {
            "id": "m043_05_canal_art_gallery",
            "nameKo": "운하변 아트 갤러리",
            "nameEn": "Canal-Side Art Gallery",
            "category": "cultural",
            "style": "eu_amsterdam_canal",
            "interior": "gallery",
            "width": 7,
            "height": 9,
            "doorEvents": [{"x": 4, "y": 8, "w": 2, "h": 1, "label": "아트 갤러리 출입구"}],
            "tags": ["아트갤러리", "미술관", "화랑", "운하", "암스테르담", "art-gallery", "canal", "museum", "culture"],
            "stamps": [
                *sloped_roof("eu_roof_mansard", 0, 0, 7, 3),
                *walls("eu_wall_haussmann", 0, 3, 8, 7),
                # Central bell gable flush with wall eave + flanking dormers & chimneys on 3-row mansard roof
                st("eu_prop_chimney_pots", 1, 0),
                st("eu_prop_chimney_pots", 5, 0),
                st("m043_prop_gable_bell_3x2", 2, 1),
                st("eu_win_dormer", 1, 1),
                st("eu_win_dormer", 5, 1),
                # Tall cream limestone exhibition floors (rows 3..7)
                st("eu_win_arched", 1, 3),
                st("eu_win_arched", 3, 3),
                st("eu_win_arched", 5, 3),
                st("eu_win_french_balc", 1, 4),
                st("eu_win_french_balc", 3, 4),
                st("eu_win_french_balc", 5, 4),
                st("m043_win_dutch_tall_1x1", 1, 5),
                st("eu_win_casement_lit", 3, 5),
                st("m043_win_dutch_tall_1x1", 5, 5),
                st("eu_win_arched", 1, 6),
                st("eu_sign_bistro_2x1", 2, 6),
                st("eu_win_arched", 5, 6),
                st("eu_win_casement_lit", 1, 7),
                st("eu_win_casement_lit", 2, 7),
                st("eu_awning_cafe_2x1", 4, 7),
                # Ground floor gallery display window + glass entrance (row 8)
                st("eu_win_shop_2x1", 1, 8),
                st("eu_door_glass_2x1", 4, 8),
            ],
        },

        # 6. Bicycle rental & repair shop (6x7)
        {
            "id": "m043_06_bicycle_rental_shop",
            "nameKo": "암스테르담 자전거 대여·수리점",
            "nameEn": "Bicycle Rental & Repair Shop",
            "category": "commercial",
            "style": "eu_amsterdam_canal",
            "interior": "shop",
            "width": 6,
            "height": 7,
            "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1, "label": "자전거 대여점 출입구"}],
            "tags": ["자전거대여", "자전거수리", "암스테르담", "운하상점", "bicycle-rental", "bike-shop", "fiets", "amsterdam"],
            "stamps": [
                *sloped_roof("eu_roof_red", 0, 0, 6, 2),
                *walls("eu_wall_victorian", 0, 2, 6, 6),
                # Stepped gable + chimney grounded on red roof
                st("m043_prop_gable_step_3x2", 1, 0),
                st("eu_prop_chimney_pots", 4, 0),
                # Upper workshop & owner flat (rows 2..4)
                st("m043_win_dutch_tall_1x1", 1, 2),
                st("m043_win_dutch_tall_1x1", 2, 2),
                st("eu_win_casement_lit", 4, 2),
                st("m043_win_dutch_tall_1x1", 1, 3),
                st("eu_win_casement_lit", 3, 3),
                st("m043_win_dutch_tall_1x1", 4, 3),
                st("m043_prop_canal_sign_2x1", 1, 4),
                st("eu_prop_flowerbox_1x1", 4, 4),
                # Bright teal awnings above roll-in bay & display window (row 5)
                st("eu_awning_gelato_2x1", 1, 5),
                st("eu_awning_gelato_2x1", 3, 5),
                # Ground floor wide roll-in bike door + bike display showcase (row 6)
                st("gl_door_loading_2x1", 1, 6),
                st("eu_win_shop_2x1", 3, 6),
            ],
        },

        # 7. Flower-bulb & greenhouse boutique (7x7)
        {
            "id": "m043_07_flower_bulb_boutique",
            "nameKo": "튤립 구근·온실 플라워 부티크",
            "nameEn": "Flower-Bulb & Greenhouse Boutique",
            "category": "commercial",
            "style": "eu_amsterdam_canal",
            "interior": "shop",
            "width": 7,
            "height": 7,
            "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1, "label": "플라워 부티크 입구"}],
            "tags": ["튤립", "꽃집", "온실", "블루멘마르크트", "플라워부티크", "flower-shop", "tulip", "greenhouse", "bloemenmarkt"],
            "stamps": [
                deck("eu_deck_nordic", 0, 0, 7, 2),
                *walls("eu_wall_med", 0, 2, 6, 7),
                # Rooftop garden deck with greenhouse skylight & bell gable crown
                st("m043_prop_gable_bell_3x2", 1, 0),
                st("eu_prop_skylight_2x1", 4, 0),
                st("eu_prop_flowerbox_1x1", 5, 1),
                # Bright sunlit white stucco florist facade with abundant geranium boxes (rows 2..5)
                st("eu_win_shutter", 1, 2),
                st("eu_win_casement_lit", 3, 2),
                st("eu_win_shutter", 5, 2),
                st("m043_win_dutch_tall_1x1", 1, 3),
                st("gl_win_factory_2x1", 2, 3),
                st("m043_win_dutch_tall_1x1", 5, 3),
                st("eu_prop_flowerbox_1x1", 1, 4),
                st("m043_prop_canal_sign_2x1", 2, 4),
                st("eu_prop_flowerbox_1x1", 4, 4),
                st("eu_prop_flowerbox_1x1", 5, 4),
                st("eu_awning_gelato_2x1", 1, 5),
                st("eu_awning_gelato_2x1", 4, 5),
                # Ground floor glass greenhouse entrance + display window (row 6)
                st("eu_door_glass_2x1", 1, 6),
                st("eu_win_shop_2x1", 4, 6),
            ],
        },

        # 8. Bruges red-roof merchant house (7x9)
        {
            "id": "m043_08_bruges_merchant_house",
            "nameKo": "브뤼헤 적색지붕 상인 주택",
            "nameEn": "Bruges Red-Roof Merchant House",
            "category": "residential",
            "style": "eu_bruges_flemish",
            "interior": "townhouse",
            "width": 7,
            "height": 9,
            "doorEvents": [{"x": 2, "y": 8, "w": 2, "h": 1, "label": "상인 저택 대문"}],
            "tags": ["브뤼헤", "플랑드르", "상인주택", "적색지붕", "고딕박공", "bruges", "merchant-house", "flemish", "red-roof"],
            "stamps": [
                *sloped_roof("eu_roof_red", 0, 0, 7, 3),
                *walls("eu_wall_victorian", 0, 3, 8, 7),
                # Bruges Gothic stepped gable flush with front wall + twin brick chimneys on steep 3-row red roof
                st("eu_prop_chimney_pots", 1, 0),
                st("eu_prop_chimney_pots", 5, 0),
                st("m043_prop_gable_bruges_3x2", 2, 1),
                # Upper storage loft & merchant living floors (rows 3..7)
                st("eu_win_arched", 1, 3),
                st("m043_prop_hoist_beam_1x1", 3, 3),
                st("eu_win_arched", 5, 3),
                st("m043_win_dutch_tall_1x1", 1, 4),
                st("eu_win_casement_lit", 2, 4),
                st("eu_win_casement_lit", 4, 4),
                st("m043_win_dutch_tall_1x1", 5, 4),
                st("eu_win_shutter", 1, 5),
                st("eu_win_arched", 3, 5),
                st("eu_win_shutter", 5, 5),
                st("m043_win_dutch_tall_1x1", 1, 6),
                st("m043_win_dutch_tall_1x1", 3, 6),
                st("m043_win_dutch_tall_1x1", 5, 6),
                st("eu_prop_flowerbox_1x1", 1, 7),
                st("eu_win_casement_lit", 3, 7),
                st("eu_prop_flowerbox_1x1", 5, 7),
                # Ground floor carved limestone arched merchant entrance (row 8)
                st("eu_win_arched", 1, 8),
                st("eu_door_haussmann_2x1", 2, 8),
                st("eu_win_arched", 5, 8),
            ],
        },

        # 9. Canal boutique hotel (9x10)
        {
            "id": "m043_09_canal_boutique_hotel",
            "nameKo": "운하 부티크 호텔",
            "nameEn": "Canal Boutique Hotel",
            "category": "hospitality",
            "style": "eu_amsterdam_canal",
            "interior": "hotel",
            "width": 9,
            "height": 10,
            "doorEvents": [{"x": 3, "y": 9, "w": 2, "h": 1, "label": "부티크 호텔 로비"}],
            "tags": ["부티크호텔", "운하호텔", "암스테르담", "숙박", "호텔", "boutique-hotel", "canal-hotel", "amsterdam"],
            "stamps": [
                *sloped_roof("eu_roof_mansard", 0, 0, 9, 3),
                *walls("eu_wall_haussmann", 0, 3, 9, 9),
                # Central bell gable flush with wall eave flanked by twin dormers & ridge chimneys
                st("eu_prop_chimney_pots", 2, 0),
                st("eu_prop_chimney_pots", 6, 0),
                st("m043_prop_gable_bell_3x2", 3, 1),
                st("eu_win_dormer", 1, 1),
                st("eu_win_dormer", 7, 1),
                # Guestroom floors (rows 3..7)
                st("m043_win_dutch_tall_1x1", 1, 3),
                st("eu_win_casement_lit", 3, 3),
                st("eu_win_casement", 5, 3),
                st("m043_win_dutch_tall_1x1", 7, 3),
                st("m043_win_dutch_tall_1x1", 1, 4),
                st("m043_win_dutch_tall_1x1", 3, 4),
                st("eu_win_casement_lit", 5, 4),
                st("m043_win_dutch_tall_1x1", 7, 4),
                st("eu_win_french_balc", 1, 5),
                st("eu_win_french_balc", 3, 5),
                st("eu_win_french_balc", 5, 5),
                st("eu_win_french_balc", 7, 5),
                st("eu_win_arched", 1, 6),
                st("eu_win_casement_lit", 3, 6),
                st("eu_win_casement_lit", 5, 6),
                st("eu_win_arched", 7, 6),
                st("eu_prop_flowerbox_1x1", 1, 7),
                st("eu_sign_bistro_2x1", 3, 7),
                st("eu_prop_flowerbox_1x1", 7, 7),
                # 2F lounge bay + canopy over grand lobby (row 8)
                st("eu_win_arched", 1, 8),
                st("eu_awning_cafe_2x1", 3, 8),
                st("eu_win_arched", 7, 8),
                # Ground floor lobby portal flanked by concierge lounge windows (row 9)
                st("eu_win_shop_2x1", 1, 9),
                st("eu_door_haussmann_2x1", 3, 9),
                st("eu_win_shop_2x1", 6, 9),
            ],
        },

        # 10. Antique map & bookshop (6x8)
        {
            "id": "m043_10_antique_map_bookshop",
            "nameKo": "고지도·고서점 운하 상가",
            "nameEn": "Antique Map & Bookshop",
            "category": "commercial",
            "style": "eu_amsterdam_canal",
            "interior": "bookshop",
            "width": 6,
            "height": 8,
            "doorEvents": [{"x": 1, "y": 7, "w": 2, "h": 1, "label": "고서점 출입구"}],
            "tags": ["고서점", "고지도", "서점", "앤티크", "운하상점", "bookshop", "antique-maps", "antiquariaat", "canal"],
            "stamps": [
                *sloped_roof("eu_roof_slate", 0, 0, 6, 2),
                *walls("eu_wall_nordic", 0, 2, 7, 6),
                # Bruges/Flemish dark gable + chimney grounded on slate roof
                st("m043_prop_gable_bruges_3x2", 1, 0),
                st("eu_prop_chimney_pots", 4, 0),
                # Warm wood-paneled antiquarian bookshop upper floors (rows 2..5)
                st("eu_win_shutter", 1, 2),
                st("eu_win_casement_lit", 3, 2),
                st("eu_win_shutter", 4, 2),
                st("m043_win_dutch_tall_1x1", 1, 3),
                st("m043_win_dutch_tall_1x1", 2, 3),
                st("eu_win_casement_lit", 4, 3),
                st("eu_win_arched", 1, 4),
                st("eu_win_casement_lit", 2, 4),
                st("eu_win_arched", 4, 4),
                st("m043_prop_canal_sign_2x1", 1, 5),
                st("eu_prop_flowerbox_1x1", 4, 5),
                # Navy & cream striped cafe awning above darkwood bookshop entrance (row 6)
                st("eu_awning_cafe_2x1", 1, 6),
                st("eu_awning_cafe_2x1", 3, 6),
                # Ground floor classic mahogany entrance + display showcase (row 7)
                st("eu_door_pub_2x1", 1, 7),
                st("eu_win_shop_2x1", 3, 7),
            ],
        },

        # 11. Antwerp brick guild-style office (8x10)
        {
            "id": "m043_11_antwerp_guild_office",
            "nameKo": "안트베르펜 벽돌 길드형 오피스",
            "nameEn": "Antwerp Brick Guild-Style Office",
            "category": "office",
            "style": "eu_bruges_flemish",
            "interior": "office",
            "width": 8,
            "height": 10,
            "doorEvents": [{"x": 3, "y": 9, "w": 2, "h": 1, "label": "길드 오피스 정문"}],
            "tags": ["안트베르펜", "길드하우스", "오피스", "적벽돌", "시계탑", "antwerp", "guild-house", "office", "flemish"],
            "stamps": [
                *sloped_roof("eu_roof_red", 0, 0, 8, 3),
                *walls("eu_wall_victorian", 0, 3, 9, 8),
                # Flemish Bruges guild gable + guild clock pediment flush with wall eave + ridge chimney
                st("eu_prop_chimney_pots", 4, 0),
                st("m043_prop_gable_bruges_3x2", 1, 1),
                st("eu_prop_clock_2x2", 5, 1),
                # Stately guild office floors (rows 3..8)
                st("eu_win_arched", 1, 3),
                st("m043_win_dutch_tall_1x1", 3, 3),
                st("m043_win_dutch_tall_1x1", 4, 3),
                st("eu_win_arched", 6, 3),
                st("m043_win_dutch_tall_1x1", 1, 4),
                st("eu_win_casement_lit", 3, 4),
                st("eu_win_casement_lit", 4, 4),
                st("m043_win_dutch_tall_1x1", 6, 4),
                st("eu_win_french_balc", 1, 5),
                st("eu_win_arched", 3, 5),
                st("eu_win_arched", 4, 5),
                st("eu_win_french_balc", 6, 5),
                st("m043_win_dutch_tall_1x1", 1, 6),
                st("m043_win_dutch_tall_1x1", 3, 6),
                st("m043_win_dutch_tall_1x1", 4, 6),
                st("m043_win_dutch_tall_1x1", 6, 6),
                st("eu_win_casement_lit", 1, 7),
                st("gl_sign_civic_2x1", 3, 7),
                st("eu_win_casement_lit", 6, 7),
                st("eu_win_arched", 1, 8),
                st("eu_win_arched", 2, 8),
                st("eu_win_arched", 5, 8),
                st("eu_win_arched", 6, 8),
                # Ground floor grand arched guild portal (row 9)
                st("eu_win_arched", 1, 9),
                st("eu_door_haussmann_2x1", 3, 9),
                st("eu_win_arched", 6, 9),
            ],
        },

        # 12. 3-gable canal row block (11x9)
        {
            "id": "m043_12_three_gable_canal_row",
            "nameKo": "3연동 암스테르담 운하 박공 연립동",
            "nameEn": "3-Gable Canal Row Block",
            "category": "residential",
            "style": "eu_amsterdam_canal",
            "interior": "townhouse",
            "width": 11,
            "height": 9,
            "doorEvents": [
                {"x": 1, "y": 8, "w": 1, "h": 1, "label": "좌측 운하 주택 현관"},
                {"x": 5, "y": 8, "w": 1, "h": 1, "label": "중앙 운하 주택 현관"},
                {"x": 9, "y": 8, "w": 1, "h": 1, "label": "우측 운하 주택 현관"},
            ],
            "tags": ["3연동", "운하연립", "박공주택", "암스테르담", "프린센흐라흐트", "canal-row", "three-gable", "rowhouse", "amsterdam"],
            "stamps": [
                # Left brick canal house (x=0..3, roof y=1..2)
                *sloped_roof("eu_roof_slate", 0, 1, 4, 2),
                *walls("eu_wall_victorian", 0, 3, 8, 4),
                # Center taller ochre canal house (x=4..6, roof y=0..1)
                *sloped_roof("eu_roof_red", 4, 0, 3, 2),
                *walls("eu_wall_ochre", 4, 2, 8, 3),
                # Right cream stone canal house (x=7..10, roof y=1..2)
                *sloped_roof("eu_roof_terra", 7, 1, 4, 2),
                *walls("eu_wall_haussmann", 7, 3, 8, 4),
                # 3 distinct Dutch/Flemish gable crowns grounded on solid roofs + twin chimneys
                st("m043_prop_gable_step_3x2", 0, 1),
                st("eu_prop_chimney_pots", 3, 1),
                st("m043_prop_gable_bell_3x2", 4, 0),
                st("eu_prop_chimney_pots", 7, 1),
                st("m043_prop_gable_bruges_3x2", 8, 1),
                # Left unit windows (cols 1..2, rows 3..7)
                st("m043_win_dutch_tall_1x1", 1, 3),
                st("eu_win_casement_lit", 2, 3),
                st("m043_win_dutch_tall_1x1", 1, 4),
                st("m043_win_dutch_tall_1x1", 2, 4),
                st("eu_win_casement_lit", 1, 5),
                st("m043_win_dutch_tall_1x1", 2, 5),
                st("m043_win_dutch_tall_1x1", 1, 6),
                st("m043_win_dutch_tall_1x1", 2, 6),
                st("eu_prop_flowerbox_1x1", 1, 7),
                st("eu_win_casement_lit", 2, 7),
                # Center taller unit windows (col 5, rows 2..7)
                st("m043_win_dutch_tall_1x1", 5, 2),
                st("eu_win_casement_lit", 5, 3),
                st("eu_win_french_balc", 5, 4),
                st("m043_win_dutch_tall_1x1", 5, 5),
                st("eu_win_arched", 5, 6),
                st("eu_prop_flowerbox_1x1", 5, 7),
                # Right unit windows (cols 8..9, rows 3..7)
                st("eu_win_arched", 8, 3),
                st("eu_win_arched", 9, 3),
                st("m043_win_dutch_tall_1x1", 8, 4),
                st("eu_win_casement_lit", 9, 4),
                st("eu_win_french_balc", 8, 5),
                st("eu_win_french_balc", 9, 5),
                st("m043_win_dutch_tall_1x1", 8, 6),
                st("m043_win_dutch_tall_1x1", 9, 6),
                st("eu_win_casement_lit", 8, 7),
                st("eu_prop_flowerbox_1x1", 9, 7),
                # Ground floor 3 flush canal stoop entrances (row 8)
                st("eu_door_med_1x1", 1, 8),
                st("m043_win_dutch_tall_1x1", 2, 8),
                st("gl_door_apt_1x1", 5, 8),
                st("m043_win_dutch_tall_1x1", 8, 8),
                st("eu_door_med_1x1", 9, 8),
            ],
        },

        # 13. Pancake & waffle house (6x7)
        {
            "id": "m043_13_pancake_waffle_house",
            "nameKo": "네덜란드 팬케이크·와플 하우스",
            "nameEn": "Pancake & Waffle House",
            "category": "commercial",
            "style": "eu_amsterdam_canal",
            "interior": "cafe",
            "width": 6,
            "height": 7,
            "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1, "label": "팬케이크 하우스 입구"}],
            "tags": ["팬케이크", "와플", "네덜란드맛집", "카페", "파넨쿠켄", "pancake-house", "waffle", "cafe", "pannenkoek"],
            "stamps": [
                *sloped_roof("eu_roof_terra", 0, 0, 6, 2),
                *walls("eu_wall_med", 0, 2, 6, 6),
                # Bell gable + chimney grounded on warm terracotta roof
                st("m043_prop_gable_bell_3x2", 1, 0),
                st("eu_prop_chimney_pots", 4, 0),
                # Crisp white stucco upper dining & cozy loft (rows 2..4)
                st("eu_win_shutter", 1, 2),
                st("eu_win_casement_lit", 3, 2),
                st("eu_win_shutter", 4, 2),
                st("m043_win_dutch_tall_1x1", 1, 3),
                st("eu_win_casement_lit", 2, 3),
                st("eu_win_casement_lit", 4, 3),
                st("eu_prop_flowerbox_1x1", 1, 4),
                st("m043_prop_canal_sign_2x1", 2, 4),
                st("eu_prop_flowerbox_1x1", 4, 4),
                # Cheerful red & white bistro awnings (row 5)
                st("eu_awning_bistro_2x1", 1, 5),
                st("eu_awning_bistro_2x1", 3, 5),
                # Ground floor warm wooden entrance + pastry/waffle display window (row 6)
                st("eu_door_pub_2x1", 1, 6),
                st("eu_win_shop_2x1", 3, 6),
            ],
        },

        # 14. Craft beer cellar pub (7x8)
        {
            "id": "m043_14_craft_beer_cellar_pub",
            "nameKo": "브뤼헤 크래프트 맥주 셀러 펍",
            "nameEn": "Craft Beer Cellar Pub",
            "category": "commercial",
            "style": "eu_bruges_flemish",
            "interior": "pub",
            "width": 7,
            "height": 8,
            "doorEvents": [{"x": 2, "y": 7, "w": 2, "h": 1, "label": "맥주 셀러 펍 입구"}],
            "tags": ["크래프트맥주", "벨기에맥주", "브뤼헤", "양조장펍", "셀러펍", "craft-beer", "brewery", "cellar-pub", "bruges"],
            "stamps": [
                *sloped_roof("eu_roof_red", 0, 0, 7, 2),
                *walls("gl_wall_industrial", 0, 2, 7, 7),
                # Bruges guild gable + twin chimney pots on red roof
                st("eu_prop_chimney_pots", 1, 0),
                st("m043_prop_gable_bruges_3x2", 2, 0),
                st("eu_prop_chimney_pots", 5, 0),
                # Historic brick brewhouse loft with keg hoist beam (rows 2..6)
                st("eu_win_arched", 1, 2),
                st("m043_prop_hoist_beam_1x1", 3, 2),
                st("eu_win_arched", 5, 2),
                st("eu_win_casement_lit", 1, 3),
                st("eu_win_arched", 3, 3),
                st("eu_win_casement_lit", 5, 3),
                st("m043_win_dutch_tall_1x1", 1, 4),
                st("eu_win_casement_lit", 2, 4),
                st("eu_win_casement_lit", 4, 4),
                st("m043_win_dutch_tall_1x1", 5, 4),
                st("eu_prop_flowerbox_1x1", 1, 5),
                st("eu_sign_bistro_2x1", 2, 5),
                st("eu_prop_flowerbox_1x1", 5, 5),
                st("eu_win_casement_lit", 1, 6),
                st("eu_awning_bistro_2x1", 2, 6),
                st("eu_win_casement_lit", 5, 6),
                # Ground floor timber cellar pub portal flanked by warm lit tasting windows (row 7)
                st("eu_win_casement_lit", 1, 7),
                st("eu_door_pub_2x1", 2, 7),
                st("eu_win_shop_2x1", 4, 7),
            ],
        },

        # 15. Modern glass-annex canal house (9x9)
        {
            "id": "m043_15_modern_glass_annex",
            "nameKo": "현대 유리 별관 결합 운하 주택",
            "nameEn": "Modern Glass-Annex Canal House",
            "category": "mixed",
            "style": "eu_amsterdam_modern",
            "interior": "loft",
            "width": 9,
            "height": 9,
            "doorEvents": [
                {"x": 2, "y": 8, "w": 1, "h": 1, "label": "구관 운하 현관"},
                {"x": 6, "y": 8, "w": 2, "h": 1, "label": "유리 별관 입구"},
            ],
            "tags": ["유리별관", "현대건축", "신구결합", "암스테르담", "운하로프트", "glass-annex", "modern-canal", "contemporary"],
            "stamps": [
                # Left historic 5-wide dark-brick stepped-gable house (x=0..4, roof y=0..1)
                *sloped_roof("eu_roof_slate", 0, 0, 5, 2),
                *walls("eu_wall_victorian", 0, 2, 8, 5),
                # Right contemporary 4-wide glass curtain-wall annex (x=5..8, zinc deck y=1..2)
                deck("eu_deck_zinc", 5, 1, 4, 2),
                *walls("gl_wall_glass_dubai", 5, 3, 8, 4),
                # Historic stepped gable on left + rooftop solar panel on right modern deck
                st("m043_prop_gable_step_3x2", 1, 0),
                st("eu_prop_solar_2x1", 6, 1),
                # Left historic Dutch facade (rows 2..7)
                st("m043_win_dutch_tall_1x1", 1, 2),
                st("eu_win_casement_lit", 2, 2),
                st("m043_win_dutch_tall_1x1", 3, 2),
                st("m043_win_dutch_tall_1x1", 1, 3),
                st("m043_win_dutch_tall_1x1", 3, 3),
                st("eu_win_casement_lit", 1, 4),
                st("m043_win_dutch_tall_1x1", 2, 4),
                st("m043_win_dutch_tall_1x1", 3, 4),
                st("m043_win_dutch_tall_1x1", 1, 5),
                st("m043_win_dutch_tall_1x1", 3, 5),
                st("eu_win_french_balc", 1, 6),
                st("eu_win_french_balc", 3, 6),
                st("eu_prop_flowerbox_1x1", 1, 7),
                st("eu_win_casement_lit", 2, 7),
                st("eu_prop_flowerbox_1x1", 3, 7),
                # Right sleek modern glass-ribbon annex (rows 3..7)
                st("gl_win_ribbon", 6, 3),
                st("gl_win_ribbon", 7, 3),
                st("gl_win_ribbon", 6, 4),
                st("gl_win_ribbon", 7, 4),
                st("gl_win_ribbon", 6, 5),
                st("gl_win_ribbon", 7, 5),
                st("gl_win_ribbon", 6, 6),
                st("gl_win_ribbon", 7, 6),
                st("gl_win_ribbon", 6, 7),
                st("gl_win_ribbon", 7, 7),
                # Ground floor dual historic + glass entrances (row 8)
                st("m043_win_dutch_tall_1x1", 1, 8),
                st("eu_door_med_1x1", 2, 8),
                st("eu_win_casement_lit", 3, 8),
                st("eu_door_glass_2x1", 6, 8),
            ],
        },

        # 16. Corner canal pharmacy (7x8)
        {
            "id": "m043_16_corner_canal_pharmacy",
            "nameKo": "운하 코너 아포테이크 약국",
            "nameEn": "Corner Canal Pharmacy",
            "category": "medical",
            "style": "eu_amsterdam_canal",
            "interior": "pharmacy",
            "width": 7,
            "height": 8,
            "doorEvents": [{"x": 1, "y": 7, "w": 2, "h": 1, "label": "운하 약국 입구"}],
            "tags": ["약국", "아포테이크", "운하코너", "의료", "암스테르담", "pharmacy", "apotheek", "corner", "medical"],
            "stamps": [
                *sloped_roof("eu_roof_mansard", 0, 0, 7, 2),
                *walls("eu_wall_haussmann", 0, 2, 7, 7),
                # Stepped gable + chimney pots grounded on mansard roof
                st("eu_prop_chimney_pots", 1, 0),
                st("m043_prop_gable_step_3x2", 2, 0),
                st("eu_prop_chimney_pots", 5, 0),
                # Upper residential/clinic floors (rows 2..5)
                st("m043_win_dutch_tall_1x1", 1, 2),
                st("m043_win_dutch_tall_1x1", 3, 2),
                st("m043_win_dutch_tall_1x1", 5, 2),
                st("eu_win_french_balc", 1, 3),
                st("eu_win_casement_lit", 3, 3),
                st("eu_win_french_balc", 5, 3),
                st("m043_win_dutch_tall_1x1", 1, 4),
                st("m043_win_dutch_tall_1x1", 3, 4),
                st("m043_win_dutch_tall_1x1", 5, 4),
                # Pharmacy emblem cross + canal shop sign (row 5)
                st("gl_sign_hospital_1x1", 1, 5),
                st("m043_prop_canal_sign_2x1", 2, 5),
                st("eu_prop_flowerbox_1x1", 5, 5),
                # Clean teal/white pharmacy awnings (row 6)
                st("eu_awning_gelato_2x1", 1, 6),
                st("eu_awning_gelato_2x1", 4, 6),
                # Ground floor modern glass apotheek door + showcase window (row 7)
                st("eu_door_glass_2x1", 1, 7),
                st("eu_win_shop_2x1", 4, 7),
            ],
        },

        # 17. Maritime museum townhouse (10x10)
        {
            "id": "m043_17_maritime_museum_house",
            "nameKo": "해양 박물관 운하 저택",
            "nameEn": "Maritime Museum Townhouse",
            "category": "cultural",
            "style": "eu_amsterdam_canal",
            "interior": "museum",
            "width": 10,
            "height": 10,
            "doorEvents": [{"x": 4, "y": 9, "w": 2, "h": 1, "label": "해양 박물관 정문"}],
            "tags": ["해양박물관", "박물관", "네덜란드", "동인도회사", "운하저택", "maritime-museum", "museum", "voc", "amsterdam"],
            "stamps": [
                *sloped_roof("eu_roof_slate", 0, 0, 10, 3),
                *walls("eu_wall_victorian", 0, 3, 9, 10),
                # Centered copper-green cupola lantern on slate roof + symmetrical dormers & chimneys
                st("eu_prop_chimney_pots", 1, 0),
                st("eu_prop_cupola_2x2", 4, 0),
                st("eu_prop_chimney_pots", 8, 0),
                st("eu_win_dormer", 1, 1),
                st("eu_win_dormer", 8, 1),
                # Warehouse-era twin attic hoist hatches (row 3)
                st("m043_prop_hoist_beam_1x1", 1, 3),
                st("eu_win_arched", 3, 3),
                st("eu_win_arched", 4, 3),
                st("eu_win_arched", 5, 3),
                st("eu_win_arched", 6, 3),
                st("m043_prop_hoist_beam_1x1", 8, 3),
                # Symmetrical maritime exhibition hall windows (rows 4..7)
                st("m043_win_dutch_tall_1x1", 1, 4),
                st("m043_win_dutch_tall_1x1", 3, 4),
                st("m043_win_dutch_tall_1x1", 6, 4),
                st("m043_win_dutch_tall_1x1", 8, 4),
                st("eu_win_casement_lit", 1, 5),
                st("eu_win_arched", 3, 5),
                st("eu_win_casement_lit", 4, 5),
                st("eu_win_casement_lit", 5, 5),
                st("eu_win_arched", 6, 5),
                st("eu_win_casement_lit", 8, 5),
                st("m043_win_dutch_tall_1x1", 1, 6),
                st("eu_win_casement_lit", 3, 6),
                st("eu_win_casement_lit", 6, 6),
                st("m043_win_dutch_tall_1x1", 8, 6),
                st("eu_win_arched", 1, 7),
                st("gl_sign_civic_2x1", 4, 7),
                st("eu_win_arched", 8, 7),
                st("eu_win_arched", 1, 8),
                st("eu_win_arched", 2, 8),
                st("eu_win_arched", 7, 8),
                st("eu_win_arched", 8, 8),
                # Ground floor centered civic museum portal flanked by exhibition bay windows (row 9)
                st("eu_win_shop_2x1", 1, 9),
                st("gl_door_civic_2x1", 4, 9),
                st("eu_win_shop_2x1", 7, 9),
            ],
        },

        # 18. Rooftop-terrace canal loft (8x8)
        {
            "id": "m043_18_rooftop_terrace_loft",
            "nameKo": "루프탑 테라스 운하 로프트",
            "nameEn": "Rooftop-Terrace Canal Loft",
            "category": "residential",
            "style": "eu_amsterdam_modern",
            "interior": "loft",
            "width": 8,
            "height": 8,
            "doorEvents": [{"x": 3, "y": 7, "w": 2, "h": 1, "label": "운하 로프트 현관"}],
            "tags": ["루프탑", "테라스", "운하로프트", "창고개조", "암스테르담", "rooftop-terrace", "canal-loft", "warehouse-loft"],
            "stamps": [
                # 3-row landscaped Nordic garden rooftop terrace deck
                deck("eu_deck_nordic", 0, 0, 8, 3),
                *walls("eu_wall_ochre", 0, 3, 7, 8),
                # Grounded rooftop terrace skylight, solar array, chimney & flower planters
                st("eu_prop_skylight_2x1", 1, 0),
                st("eu_prop_solar_2x1", 4, 0),
                st("eu_prop_chimney_pots", 6, 0),
                st("eu_prop_flowerbox_1x1", 1, 1),
                st("eu_prop_flowerbox_1x1", 6, 1),
                # Wide symmetrical loft & Dutch canal windows (rows 3..6)
                st("m043_win_dutch_tall_1x1", 1, 3),
                st("eu_win_casement_lit", 3, 3),
                st("eu_win_casement_lit", 4, 3),
                st("m043_win_dutch_tall_1x1", 6, 3),
                st("gl_win_factory_2x1", 1, 4),
                st("eu_win_casement_lit", 3, 4),
                st("gl_win_factory_2x1", 5, 4),
                st("gl_win_factory_2x1", 1, 5),
                st("eu_win_casement_lit", 4, 5),
                st("gl_win_factory_2x1", 5, 5),
                st("eu_win_french_balc", 1, 6),
                st("eu_win_casement_lit", 3, 6),
                st("eu_win_casement_lit", 4, 6),
                st("eu_win_french_balc", 6, 6),
                # Ground floor modern glass loft entrance + wide glazing (row 7)
                st("eu_win_shop_2x1", 1, 7),
                st("eu_door_glass_2x1", 3, 7),
                st("eu_win_shop_2x1", 5, 7),
            ],
        },

        # 19. Designer studio gable house (5x8)
        {
            "id": "m043_19_designer_studio_gable",
            "nameKo": "디자이너 스튜디오 박공 주택",
            "nameEn": "Designer Studio Gable House",
            "category": "office",
            "style": "eu_amsterdam_modern",
            "interior": "studio",
            "width": 5,
            "height": 8,
            "doorEvents": [{"x": 1, "y": 7, "w": 2, "h": 1, "label": "스튜디오 출입구"}],
            "tags": ["디자이너스튜디오", "아틀리에", "박공주택", "모던운하", "암스테르담", "designer-studio", "atelier", "gable-house"],
            "stamps": [
                *sloped_roof("eu_roof_slate", 0, 0, 5, 2),
                *walls("gl_wall_civic_white", 0, 2, 7, 5),
                # Crisp white minimalist canal house topped with classic bell gable
                st("m043_prop_gable_bell_3x2", 1, 0),
                # Sleek modern studio ribbon & tall Dutch window mix (rows 2..6)
                st("gl_win_ribbon", 1, 2),
                st("gl_win_ribbon", 2, 2),
                st("gl_win_ribbon", 3, 2),
                st("m043_win_dutch_tall_1x1", 1, 3),
                st("eu_win_casement_lit", 2, 3),
                st("m043_win_dutch_tall_1x1", 3, 3),
                st("gl_win_ribbon", 1, 4),
                st("gl_win_ribbon", 2, 4),
                st("gl_win_ribbon", 3, 4),
                st("m043_win_dutch_tall_1x1", 1, 5),
                st("m043_win_dutch_tall_1x1", 3, 5),
                st("eu_prop_flowerbox_1x1", 1, 6),
                st("eu_win_casement_lit", 2, 6),
                st("eu_prop_flowerbox_1x1", 3, 6),
                # Ground floor sleek glass studio entrance + display window (row 7)
                st("eu_door_glass_2x1", 1, 7),
                st("m043_win_dutch_tall_1x1", 3, 7),
            ],
        },

        # 20. Grand Herengracht canal mansion (12x11)
        {
            "id": "m043_20_herengracht_mansion",
            "nameKo": "헤렌흐라흐트 대운하 저택",
            "nameEn": "Grand Herengracht Canal Mansion",
            "category": "residential",
            "style": "eu_amsterdam_canal",
            "interior": "mansion",
            "width": 12,
            "height": 11,
            "doorEvents": [{"x": 5, "y": 10, "w": 2, "h": 1, "label": "대운하 저택 정문"}],
            "tags": ["헤렌흐라흐트", "대저택", "황금의굽이", "암스테르담", "귀족저택", "herengracht", "canal-mansion", "patrician", "landmark"],
            "stamps": [
                *sloped_roof("eu_roof_mansard", 0, 0, 12, 3),
                *walls("eu_wall_haussmann", 0, 3, 10, 12),
                # Monumental Golden-Bend roof: central copper cupola on ridge flanked by twin flush bell gables & chimneys
                st("eu_prop_chimney_pots", 2, 0),
                st("eu_prop_cupola_2x2", 5, 0),
                st("eu_prop_chimney_pots", 9, 0),
                st("m043_prop_gable_bell_3x2", 1, 1),
                st("eu_win_dormer", 4, 1),
                st("eu_win_dormer", 7, 1),
                st("m043_prop_gable_bell_3x2", 8, 1),
                # Upper attic & servants' floor (row 3)
                st("m043_win_dutch_tall_1x1", 1, 3),
                st("m043_win_dutch_tall_1x1", 3, 3),
                st("eu_win_arched", 5, 3),
                st("eu_win_arched", 6, 3),
                st("m043_win_dutch_tall_1x1", 8, 3),
                st("m043_win_dutch_tall_1x1", 10, 3),
                # Upper salon floor (row 4)
                st("m043_win_dutch_tall_1x1", 1, 4),
                st("eu_win_casement_lit", 3, 4),
                st("m043_win_dutch_tall_1x1", 5, 4),
                st("m043_win_dutch_tall_1x1", 6, 4),
                st("eu_win_casement_lit", 8, 4),
                st("m043_win_dutch_tall_1x1", 10, 4),
                # Grand Piano Nobile with ornate French balconies (row 5)
                st("eu_win_french_balc", 1, 5),
                st("eu_win_french_balc", 3, 5),
                st("eu_win_french_balc", 5, 5),
                st("eu_win_french_balc", 6, 5),
                st("eu_win_french_balc", 8, 5),
                st("eu_win_french_balc", 10, 5),
                # Formal reception rooms (rows 6..7)
                st("eu_win_arched", 1, 6),
                st("eu_win_arched", 3, 6),
                st("eu_win_casement_lit", 5, 6),
                st("eu_win_casement_lit", 6, 6),
                st("eu_win_arched", 8, 6),
                st("eu_win_arched", 10, 6),
                st("m043_win_dutch_tall_1x1", 1, 7),
                st("eu_win_casement_lit", 3, 7),
                st("eu_win_arched", 5, 7),
                st("eu_win_arched", 6, 7),
                st("eu_win_casement_lit", 8, 7),
                st("m043_win_dutch_tall_1x1", 10, 7),
                # Mezzanine & ornate stone frieze with flowerboxes (row 8)
                st("eu_prop_flowerbox_1x1", 1, 8),
                st("eu_win_arched", 3, 8),
                st("gl_sign_civic_2x1", 5, 8),
                st("eu_win_arched", 8, 8),
                st("eu_prop_flowerbox_1x1", 10, 8),
                # Elevated bel-etage windows flanking central canopy (row 9)
                st("eu_win_arched", 1, 9),
                st("eu_win_casement_lit", 3, 9),
                st("eu_awning_cafe_2x1", 5, 9),
                st("eu_win_casement_lit", 8, 9),
                st("eu_win_arched", 10, 9),
                # Ground floor grand arched carriage portal & symmetrical limestone parlors (row 10)
                st("eu_win_shop_2x1", 1, 10),
                st("eu_win_arched", 3, 10),
                st("eu_door_haussmann_2x1", 5, 10),
                st("eu_win_arched", 8, 10),
                st("eu_win_shop_2x1", 9, 10),
            ],
        },
    ]
    return buildings


def main() -> None:
    part_ids = build_bespoke_parts()
    print(f"[{PACK_ID}] generated {len(part_ids)} bespoke parts: {', '.join(part_ids)}")
    buildings = build_buildings()
    build_modern_pack(PACK_ID, PACK_CODE, REGION, PACK_TITLE, buildings)


if __name__ == "__main__":
    main()
