"""Pack `m048_eu_civic_stations` — European Civic Halls, Central Train Stations & Public Institutions (20 distinct buildings).

Global Modern 2,000 (`modern_city`) pack for region `eu` (`packCode="m048"`).
Generates 6 bespoke `m048_*` 16px modular parts into:
  tiledata/modern-city/global2000/packs/m048_eu_civic_stations/parts/
and compiles 20 distinct European central train stations, metro pavilions, city halls,
courthouses, post offices, brick fire stations, police headquarters, fine-arts museums,
classical public libraries, covered market halls, river cruise terminals, archives,
embassies, opera houses, conservatories, stock exchanges, heritage centers, registry
offices, and a flagship European Grand Central Hall via `build_modern_pack`.

Strict guarantees:
  - Locked `fable-city.json` palette (pv=0, av=0, #000000=0px, dark0Ratio<=0.32)
  - True 2-layer compilation (`pixelDiff=0`)
  - >= 2 roof rows on every roof segment
  - Grounded rooftop props only on solid roof cells (zero floating islands)
  - Flush bottom-row `doorEvents`, zero opening overlap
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

PACK_ID = "m048_eu_civic_stations"
PACK_CODE = "m048"
REGION = "eu"
TITLE = "유럽 시청·중앙역·박물관·관공서 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# 6 Bespoke European Civic, Station & Cultural Parts (`m048_*`)
# ---------------------------------------------------------------------------

def make_m048_prop_vault_arch_4x2() -> Image.Image:
    """Grand European iron-and-glass vaulted train shed / market hall lunette arch (64x32, prop_addon)."""
    im = Image.new("RGBA", (64, 32), TRANSPARENT)
    st_out = rc("stone", 0)
    st_lo = rc("stone", 2)
    st_mid = rc("stone", 4)
    st_hi = rc("stone", 6)
    cr_mid = rc("cream", 4)
    cr_hi = rc("cream", 6)
    sr_out = rc("steel", 0)
    sr_dk = rc("steel", 2)
    sr_mid = rc("steel", 4)
    sr_hi = rc("steel", 6)
    tl_dk = rc("teal", 1)
    tl_mid = rc("teal", 3)
    tl_hi = rc("teal", 4)
    gl_dk = rc("glass", 1)
    gl_lo = rc("glass", 2)
    gl_mid = rc("glass", 4)
    gl_hi = rc("glass", 5)
    gl_spec = rc("glass", 6)
    yl_lo = rc("yellow", 2)
    yl_mid = rc("yellow", 4)
    yl_hi = rc("yellow", 5)
    wh = rc("white", 6)

    cx = 31.5
    cy = 26.5
    rx_outer = 29.5
    ry_outer = 23.0

    # Gilded apex cresting finial touching top of arch (y=1..4)
    _fill(im, 31, 1, 33, 4, yl_hi)
    _fill(im, 30, 2, 34, 4, yl_mid)
    _set(im, 31, 1, wh)

    for y in range(3, 27):
        dy = (cy - y) / ry_outer
        if dy > 1.0:
            continue
        span = rx_outer * ((1.0 - dy * dy) ** 0.5)
        x0 = max(2, int(round(cx - span)))
        x1 = min(62, int(round(cx + span)))
        if x1 <= x0:
            continue
        _fill(im, x0, y, x1, y + 1, sr_out)
        if x1 - x0 >= 4:
            for x in range(x0 + 1, x1 - 1):
                nx = (x - cx) / rx_outer
                ny = (cy - y) / ry_outer
                r2 = nx * nx + ny * ny
                if r2 >= 0.78:
                    col = tl_hi if nx < -0.15 else (tl_mid if nx < 0.35 else tl_dk)
                    if (x + y) % 5 == 0 and r2 < 0.90:
                        col = sr_hi if nx < 0 else sr_dk
                    _set(im, x, y, col)
                elif r2 >= 0.68:
                    _set(im, x, y, sr_dk if nx < 0.2 else sr_out)
                else:
                    if y < 11:
                        gcol = gl_hi if nx < 0.1 else gl_mid
                    elif y < 18:
                        gcol = gl_mid if nx < 0.25 else gl_lo
                    else:
                        gcol = gl_lo if nx < 0.3 else gl_dk
                    if (x - y) in (-8, -7, 4, 5, 16) and y < 22:
                        gcol = gl_spec if y < 14 else gl_hi
                    _set(im, x, y, gcol)

    for mx in (12, 18, 24, 31, 32, 39, 45, 51):
        for y in range(6, 27):
            nx = (mx - cx) / rx_outer
            ny = (cy - y) / ry_outer
            if nx * nx + ny * ny < 0.72:
                _set(im, mx, y, sr_dk if mx not in (31, 32) else sr_out)
                if mx == 31 and y > 8:
                    _set(im, mx, y, sr_mid)

    for x in range(6, 58):
        nx = (x - cx) / rx_outer
        ny = (cy - 17) / ry_outer
        if nx * nx + ny * ny < 0.72:
            _set(im, x, 16, sr_out)
            _set(im, x, 17, sr_mid if x < 34 else sr_dk)

    # Central gilded station clock rosette inside lunette (x=27..37, y=12..22)
    _fill(im, 28, 12, 36, 22, yl_lo)
    _fill(im, 27, 13, 37, 21, yl_lo)
    _fill(im, 29, 13, 35, 21, yl_hi)
    _fill(im, 28, 14, 36, 20, yl_mid)
    _fill(im, 29, 14, 35, 20, wh)
    _fill(im, 30, 14, 34, 15, cr_hi)
    _set(im, 31, 17, sr_out)
    _set(im, 32, 17, sr_out)
    _set(im, 30, 16, sr_out)
    _set(im, 33, 16, sr_out)
    _set(im, 34, 15, sr_out)
    _set(im, 31, 14, yl_lo)
    _set(im, 31, 19, yl_lo)

    # Flanking carved limestone pier turrets at both springings
    for px0, lit in ((1, True), (58, False)):
        _fill(im, px0, 20, px0 + 5, 31, st_out)
        _fill(im, px0 + 1, 21, px0 + 4, 30, cr_hi if lit else st_mid)
        _fill(im, px0 + 1, 21, px0 + 4, 22, wh if lit else cr_mid)
        _fill(im, px0 + 1, 24, px0 + 4, 25, st_lo)
        _fill(im, px0 + 1, 18, px0 + 4, 20, st_out)
        _fill(im, px0 + 2, 19, px0 + 3, 20, yl_hi)

    # Solid grounded limestone concourse cornice plinth flush at bottom (y=27..32)
    _fill(im, 1, 27, 63, 32, st_out)
    _fill(im, 2, 27, 62, 28, cr_hi)
    _fill(im, 2, 28, 62, 30, cr_mid)
    for dx in range(4, 60, 4):
        _fill(im, dx, 29, dx + 2, 30, st_hi)
    _fill(im, 2, 30, 62, 31, st_lo)
    _fill(im, 1, 31, 63, 32, st_out)
    return im


def make_m048_prop_pediment_4x1() -> Image.Image:
    """European neoclassical limestone triangular pediment frieze with gilded crest & corbels (64x16, prop_addon)."""
    im = Image.new("RGBA", (64, 16), TRANSPARENT)
    st_out = rc("stone", 0)
    st_lo = rc("stone", 2)
    st_mid = rc("stone", 4)
    cr_lo = rc("cream", 2)
    cr_mid = rc("cream", 4)
    cr_hi = rc("cream", 6)
    wh_hi = rc("white", 6)
    yl_lo = rc("yellow", 2)
    yl_mid = rc("yellow", 4)
    yl_hi = rc("yellow", 5)

    for row in range(9):
        y = 1 + row
        inset = 2 + (8 - row) * 3
        x0 = max(2, inset)
        x1 = min(62, 64 - inset)
        _fill(im, x0, y, x1, y + 1, st_out)
        if x1 - x0 >= 6:
            _fill(im, x0 + 1, y, x1 - 1, y + 1, cr_hi if row < 2 else cr_mid)
            _fill(im, x0 + 1, y, min(x0 + 4, x1 - 1), y + 1, wh_hi)
            _fill(im, max(x0 + 1, x1 - 4), y, x1 - 1, y + 1, cr_lo)

    for row in range(6):
        y = 4 + row
        inset = 6 + (5 - row) * 3
        x0 = max(6, inset)
        x1 = min(58, 64 - inset)
        if x1 > x0:
            _fill(im, x0, y, x1, y + 1, st_mid if row == 0 else cr_mid)

    # Central gilded European civic laurel wreath & heraldic crest
    _fill(im, 28, 5, 36, 9, yl_lo)
    _fill(im, 29, 5, 35, 8, yl_hi)
    _fill(im, 25, 7, 39, 9, yl_mid)
    _fill(im, 30, 6, 34, 8, cr_hi)
    _set(im, 31, 6, yl_hi)
    _set(im, 32, 7, yl_hi)
    for gx in (19, 42):
        _fill(im, gx, 7, gx + 3, 9, cr_hi)
        _set(im, gx + 1, 8, st_mid)

    # Horizontal dentil cornice & architrave beam
    _fill(im, 1, 10, 63, 15, st_out)
    _fill(im, 2, 10, 62, 11, wh_hi)
    _fill(im, 2, 11, 62, 12, cr_hi)
    for dx in range(3, 61, 3):
        _fill(im, dx, 12, dx + 2, 13, wh_hi)
    _fill(im, 2, 13, 62, 14, cr_lo)
    _fill(im, 2, 14, 62, 15, st_lo)

    for cx in (6, 21, 38, 53):
        _fill(im, cx, 13, cx + 5, 16, st_out)
        _fill(im, cx + 1, 13, cx + 4, 15, cr_hi)
        _set(im, cx + 1, 14, wh_hi)
        _set(im, cx + 3, 14, st_mid)
    return im


def make_m048_sign_metro_2x1() -> Image.Image:
    """Parisian Art Nouveau Guimard green wrought-iron 'METRO' arch signboard with amber globe lamps (32x16, prop_addon)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    md_out = rc("midori", 0)
    md_dk = rc("midori", 2)
    md_mid = rc("midori", 4)
    md_hi = rc("midori", 6)
    tl_mid = rc("teal", 3)
    cr_mid = rc("cream", 4)
    cr_hi = rc("cream", 6)
    wh = rc("white", 6)
    rd_mid = rc("red", 3)
    or_hi = rc("orange", 5)
    yl_hi = rc("yellow", 5)

    for gx, left_side in ((1, True), (27, False)):
        px_post = gx + 1 if left_side else gx + 2
        _fill(im, px_post, 2, px_post + 2, 16, md_out)
        _fill(im, px_post + (0 if left_side else 1), 3, px_post + (1 if left_side else 2), 15, md_mid)
        _fill(im, gx, 1, gx + 4, 6, md_out)
        _fill(im, gx + 1, 2, gx + 3, 5, rd_mid)
        _set(im, gx + 1, 2, yl_hi)
        _set(im, gx + 2, 3, or_hi)
        _fill(im, gx + 1, 5, gx + 3, 6, md_hi)

    _fill(im, 4, 2, 28, 4, md_out)
    _fill(im, 5, 3, 27, 4, tl_mid)
    _fill(im, 12, 1, 20, 3, md_out)
    _fill(im, 13, 2, 19, 3, md_hi)

    _fill(im, 4, 4, 28, 13, md_out)
    _fill(im, 5, 5, 27, 12, cr_hi)
    _fill(im, 5, 5, 27, 6, wh)
    _fill(im, 5, 11, 27, 12, cr_mid)

    glyphs = [
        [(0, 0), (0, 1), (0, 2), (0, 3), (1, 1), (2, 0), (2, 1), (2, 2), (2, 3)],  # M
        [(0, 0), (1, 0), (0, 1), (1, 1), (0, 2), (0, 3), (1, 3)],  # E
        [(0, 0), (1, 0), (2, 0), (1, 1), (1, 2), (1, 3)],  # T
        [(0, 0), (1, 0), (0, 1), (1, 1), (0, 2), (1, 2), (0, 3), (1, 3)],  # R
        [(0, 0), (1, 0), (0, 1), (1, 1), (0, 2), (1, 2), (0, 3), (1, 3)],  # O
    ]
    gx = 7
    for idx, pts in enumerate(glyphs):
        w_g = max(dx for dx, _ in pts) + 1
        for dx, dy in pts:
            col = md_out if idx != 3 or (dx, dy) != (1, 2) else md_dk
            _set(im, gx + dx, 6 + dy, col)
        gx += w_g + 1

    _fill(im, 3, 13, 29, 15, md_out)
    _fill(im, 4, 13, 28, 14, md_mid)
    for sx in (8, 15, 22):
        _set(im, sx, 13, md_hi)
    return im


def make_m048_door_firebay_2x1() -> Image.Image:
    """European red fire brigade arched engine-bay doors with cream limestone keystone arch (32x16, door_cavity)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("stone", 0)
    st_lo = rc("stone", 2)
    cr_mid = rc("cream", 4)
    cr_hi = rc("cream", 6)
    rd_out = rc("red", 0)
    rd_dk = rc("red", 1)
    rd_lo = rc("red", 2)
    rd_mid = rc("red", 3)
    rd_hi = rc("red", 4)
    gl_dk = rc("glass", 1)
    gl_mid = rc("glass", 4)
    gl_hi = rc("glass", 6)
    yl_hi = rc("yellow", 5)
    pv_mid = rc("pavement", 4)
    pv_out = rc("pavement", 0)

    _fill(im, 1, 0, 31, 4, st_out)
    _fill(im, 2, 1, 30, 3, cr_mid)
    _fill(im, 2, 1, 30, 2, cr_hi)
    _fill(im, 14, 0, 18, 4, st_out)
    _fill(im, 15, 1, 17, 3, cr_hi)
    _fill(im, 4, 1, 6, 3, rd_hi)
    _set(im, 4, 1, yl_hi)
    _fill(im, 26, 1, 28, 3, rd_hi)
    _set(im, 27, 1, yl_hi)

    _fill(im, 1, 3, 4, 15, st_out)
    _fill(im, 2, 3, 3, 14, cr_hi)
    _set(im, 2, 7, st_lo)
    _set(im, 2, 11, st_lo)
    _fill(im, 28, 3, 31, 15, st_out)
    _fill(im, 29, 3, 30, 14, cr_mid)
    _set(im, 29, 7, st_lo)
    _set(im, 29, 11, st_lo)

    _fill(im, 3, 3, 29, 14, rd_out)
    _fill(im, 4, 4, 15, 14, rd_mid)
    _fill(im, 17, 4, 28, 14, rd_mid)
    _fill(im, 4, 4, 15, 5, rd_hi)
    _fill(im, 17, 4, 28, 5, rd_hi)
    _fill(im, 15, 3, 17, 14, rd_out)
    _fill(im, 16, 4, 17, 14, rd_dk)

    for px0 in (5, 9, 18, 22):
        _fill(im, px0, 5, px0 + 4, 9, rd_out)
        _fill(im, px0 + 1, 6, px0 + 3, 8, gl_mid)
        _set(im, px0 + 1, 6, gl_dk)
        _set(im, px0 + 2, 7, gl_hi)

    for lx0, lx1 in ((5, 14), (18, 27)):
        _fill(im, lx0, 10, lx1, 13, rd_lo)
        _fill(im, lx0 + 1, 10, lx1 - 1, 11, rd_hi)
        _fill(im, lx0 + 1, 12, lx1 - 1, 13, rd_dk)
    _set(im, 14, 10, yl_hi)
    _set(im, 17, 10, yl_hi)

    _fill(im, 1, 14, 31, 15, pv_mid)
    _fill(im, 1, 15, 31, 16, pv_out)
    return im


def make_m048_prop_eu_flagpole_2x1() -> Image.Image:
    """Twin European civic flagpoles on stone plinth — EU blue gold-star flag & tricolor municipal flag (32x16, prop_addon)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("stone", 0)
    st_mid = rc("stone", 4)
    cr_mid = rc("cream", 4)
    cr_hi = rc("cream", 6)
    sr_out = rc("steel", 0)
    sr_mid = rc("steel", 4)
    sr_hi = rc("steel", 6)
    nv = rc("navy", 1)
    bl = rc("blue", 2)
    bl_hi = rc("blue", 3)
    yl_mid = rc("yellow", 4)
    yl_hi = rc("yellow", 5)
    rd_mid = rc("red", 3)
    rd_hi = rc("red", 4)
    wh = rc("white", 6)

    _fill(im, 3, 12, 29, 16, st_out)
    _fill(im, 4, 12, 28, 13, cr_hi)
    _fill(im, 4, 13, 28, 15, cr_mid)
    for bx in (6, 11, 16, 21, 25):
        _set(im, bx, 14, st_mid)

    _fill(im, 6, 2, 8, 13, sr_out)
    _fill(im, 7, 2, 8, 12, sr_hi)
    _fill(im, 6, 1, 8, 2, yl_hi)

    _fill(im, 8, 2, 18, 9, nv)
    _fill(im, 8, 2, 17, 8, bl)
    _fill(im, 9, 2, 16, 4, bl_hi)
    for sx, sy in ((12, 3), (14, 3), (11, 4), (15, 4), (11, 6), (15, 6), (12, 7), (14, 7)):
        _set(im, sx, sy, yl_hi)
    _set(im, 13, 3, yl_mid)
    _set(im, 13, 7, yl_mid)

    _fill(im, 19, 3, 21, 13, sr_out)
    _fill(im, 20, 3, 21, 12, sr_mid)
    _fill(im, 19, 2, 21, 3, yl_hi)

    _fill(im, 21, 3, 30, 9, nv)
    _fill(im, 21, 3, 24, 8, bl_hi)
    _fill(im, 24, 3, 27, 8, wh)
    _fill(im, 27, 3, 29, 8, rd_hi)
    _fill(im, 29, 3, 30, 8, rd_mid)
    _set(im, 25, 5, yl_hi)
    return im


def make_m048_prop_belfry_spire_2x2() -> Image.Image:
    """European civic clock-tower belfry turret with verdigris-slate spire & golden clock dial (32x32, prop_addon)."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    st_out = rc("stone", 0)
    st_lo = rc("stone", 2)
    st_mid = rc("stone", 4)
    cr_mid = rc("cream", 4)
    cr_hi = rc("cream", 6)
    wh = rc("white", 6)
    md_out = rc("midori", 0)
    md_dk = rc("midori", 2)
    md_mid = rc("midori", 4)
    md_hi = rc("midori", 6)
    tl_hi = rc("teal", 4)
    yl_lo = rc("yellow", 2)
    yl_mid = rc("yellow", 4)
    yl_hi = rc("yellow", 5)
    sr_out = rc("steel", 0)
    gl_dk = rc("glass", 1)
    gl_mid = rc("glass", 3)

    _fill(im, 15, 0, 17, 4, yl_hi)
    _fill(im, 13, 1, 19, 2, yl_mid)
    _set(im, 15, 0, wh)

    spire_rows = [
        (4, 14, 18),
        (5, 13, 19),
        (6, 13, 19),
        (7, 12, 20),
        (8, 11, 21),
        (9, 10, 22),
        (10, 9, 23),
        (11, 8, 24),
        (12, 7, 25),
        (13, 6, 26),
    ]
    for y, x0, x1 in spire_rows:
        _fill(im, x0, y, x1, y + 1, md_out)
        if x1 - x0 >= 4:
            mid = 16
            _fill(im, x0 + 1, y, mid, y + 1, tl_hi if y < 9 else md_hi)
            _fill(im, mid, y, x1 - 1, y + 1, md_mid if y < 10 else md_dk)
            _set(im, mid, y, md_out)

    _fill(im, 5, 14, 27, 16, st_out)
    _fill(im, 6, 14, 26, 15, yl_hi)
    _fill(im, 6, 15, 26, 16, cr_hi)

    _fill(im, 6, 16, 26, 27, st_out)
    _fill(im, 7, 16, 25, 27, cr_mid)
    _fill(im, 7, 16, 11, 27, cr_hi)
    _fill(im, 21, 16, 25, 27, st_mid)

    for bx in (8, 21):
        _fill(im, bx, 18, bx + 3, 25, st_out)
        _fill(im, bx + 1, 19, bx + 2, 24, gl_dk)
        _set(im, bx + 1, 20, gl_mid)
        _set(im, bx + 1, 22, gl_mid)

    _fill(im, 12, 18, 20, 24, yl_lo)
    _fill(im, 13, 17, 19, 25, yl_lo)
    _fill(im, 13, 18, 19, 24, yl_hi)
    _fill(im, 14, 19, 18, 23, wh)
    _set(im, 15, 21, sr_out)
    _set(im, 16, 21, sr_out)
    _set(im, 16, 20, sr_out)
    _set(im, 17, 20, sr_out)

    _fill(im, 4, 27, 28, 32, st_out)
    _fill(im, 5, 27, 27, 28, wh)
    _fill(im, 5, 28, 27, 30, cr_hi)
    for gx in range(6, 26, 3):
        _fill(im, gx, 29, gx + 2, 30, st_lo)
    _fill(im, 4, 30, 28, 32, st_out)
    _fill(im, 5, 30, 27, 31, st_mid)
    return im


def build_bespoke_parts() -> list[str]:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    specs = [
        ("m048_prop_vault_arch_4x2", make_m048_prop_vault_arch_4x2()),
        ("m048_prop_pediment_4x1", make_m048_prop_pediment_4x1()),
        ("m048_sign_metro_2x1", make_m048_sign_metro_2x1()),
        ("m048_door_firebay_2x1", make_m048_door_firebay_2x1()),
        ("m048_prop_eu_flagpole_2x1", make_m048_prop_eu_flagpole_2x1()),
        ("m048_prop_belfry_spire_2x2", make_m048_prop_belfry_spire_2x2()),
    ]
    ids: list[str] = []
    for pid, im in specs:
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
# 20 Distinct European Civic Halls, Central Train Stations & Public Institutions
# ---------------------------------------------------------------------------

def build_20_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Grand European Vaulted Central Train Station (14x11)
    st: list[dict[str, Any]] = []
    add_sloped_roof(st, "eu_roof_mansard", 0, 2, 14, 2)
    add_walls(st, "eu_wall_haussmann", 0, 4, 14, 7, ground_y=10)
    add_deck(st, "eu_deck_zinc", 3, 0, 8, 2)
    add_walls(st, "eu_wall_haussmann", 3, 2, 8, 9, ground_y=10)
    # Symmetrical vaulted train shed arch centered at x=5..9 with inset chimneys & wing flags
    put(st, "eu_prop_chimney_pots", 4, 0)
    put(st, "m048_prop_vault_arch_4x2", 5, 0)
    put(st, "eu_prop_chimney_pots", 9, 0)
    put(st, "m048_prop_eu_flagpole_2x1", 1, 2)
    put(st, "m048_prop_eu_flagpole_2x1", 11, 2)
    put(st, "eu_win_dormer", 1, 3)
    put(st, "eu_win_dormer", 12, 3)
    for ry in (3, 4, 5):
        put_row(st, "eu_win_arched", [4, 5, 6, 7, 8, 9], ry)
    put_row(st, "eu_win_french_balc", [1, 2, 11, 12], 5)
    put_row(st, "eu_win_arched", [1, 2, 4, 5, 8, 9, 11, 12], 6)
    put(st, "gl_sign_civic_2x1", 6, 6)
    put_row(st, "eu_win_french_balc", [4, 5, 6, 7, 8, 9], 7)
    put_row(st, "eu_win_casement_lit", [1, 2, 11, 12], 7)
    put_row(st, "eu_win_arched", [1, 4, 9, 12], 8)
    put(st, "gl_awning_blue_2x1", 1, 9)
    put(st, "gl_awning_teal_2x1", 6, 9)
    put(st, "gl_awning_blue_2x1", 11, 9)
    put(st, "gl_door_terminal_2x1", 1, 10)
    put(st, "eu_win_shop_2x1", 4, 10)
    put(st, "eu_door_haussmann_2x1", 6, 10)
    put(st, "eu_win_shop_2x1", 8, 10)
    put(st, "gl_door_terminal_2x1", 11, 10)
    buildings.append({
        "id": "m048_eu_central_train_station",
        "nameKo": "유럽 아치형 중앙 기차역",
        "nameEn": "Grand European Vaulted Central Train Station",
        "category": "transit",
        "style": "eu_beaux_arts_station",
        "interior": "station",
        "width": 14, "height": 11,
        "doorEvents": [
            {"x": 1, "y": 10, "w": 2, "h": 1},
            {"x": 6, "y": 10, "w": 2, "h": 1},
            {"x": 11, "y": 10, "w": 2, "h": 1},
        ],
        "tags": ["유럽중앙역", "기차역", "아치형역사", "철도역", "central-station", "train-station", "gare", "hauptbahnhof", "transit"],
        "stamps": st,
    })

    # 2. Suburban Stone Rail Station (11x8)
    st = []
    add_sloped_roof(st, "eu_roof_red", 3, 2, 8, 2)
    add_walls(st, "eu_wall_haussmann", 3, 4, 8, 4, ground_y=7)
    add_deck(st, "eu_deck_zinc", 0, 0, 4, 2)
    add_walls(st, "eu_wall_nordic", 0, 2, 4, 6, ground_y=7)
    put(st, "eu_prop_clock_2x2", 1, 0)
    put(st, "eu_prop_chimney_pots", 5, 2)
    put(st, "eu_prop_skylight_2x1", 7, 2)
    put(st, "eu_win_dormer", 4, 3)
    put(st, "eu_win_dormer", 9, 3)
    put_row(st, "eu_win_arched", [1, 2], 2)
    put_row(st, "eu_win_casement_lit", [1, 2], 4)
    put_row(st, "eu_win_arched", [4, 5, 8, 9], 4)
    put(st, "m048_sign_metro_2x1", 6, 4)
    put_row(st, "eu_win_casement", [1, 2], 5)
    put_row(st, "eu_win_shutter", [4, 9], 5)
    put(st, "eu_win_casement_lit", 6, 5)
    put(st, "eu_win_casement_lit", 7, 5)
    put(st, "eu_awning_cafe_2x1", 6, 6)
    put(st, "eu_prop_flowerbox_1x1", 1, 6)
    put(st, "eu_door_med_1x1", 2, 7)
    put(st, "eu_win_casement_lit", 4, 7)
    put(st, "gl_door_terminal_2x1", 6, 7)
    put(st, "eu_win_casement_lit", 9, 7)
    buildings.append({
        "id": "m048_eu_suburban_rail_station",
        "nameKo": "유럽 교외 석조 기차역",
        "nameEn": "Suburban Stone Rail Station",
        "category": "transit",
        "style": "eu_suburban_station",
        "interior": "station",
        "width": 11, "height": 8,
        "doorEvents": [
            {"x": 2, "y": 7, "w": 1, "h": 1},
            {"x": 6, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["교외기차역", "석조역사", "유럽기차역", "철도역", "suburban-station", "rail-station", "commuter", "transit"],
        "stamps": st,
    })

    # 3. Paris Metro / Tram Entrance Pavilion (6x6)
    st = []
    add_sloped_roof(st, "gl_roof_teal", 0, 0, 6, 2)
    add_walls(st, "eu_wall_haussmann", 0, 2, 6, 4, ground_y=5)
    put(st, "eu_prop_skylight_2x1", 2, 0)
    put(st, "m048_sign_metro_2x1", 2, 2)
    put_row(st, "eu_win_arched", [1, 4], 3)
    put(st, "eu_win_shop_2x1", 2, 3)
    put(st, "gl_awning_teal_2x1", 2, 4)
    put(st, "eu_prop_flowerbox_1x1", 1, 4)
    put(st, "eu_prop_flowerbox_1x1", 4, 4)
    put(st, "eu_win_casement_lit", 1, 5)
    put(st, "gl_door_terminal_2x1", 2, 5)
    put(st, "eu_win_casement_lit", 4, 5)
    buildings.append({
        "id": "m048_eu_paris_metro_pavilion",
        "nameKo": "파리 메트로·트램 출입구 정자",
        "nameEn": "Paris Metro & Tram Entrance Pavilion",
        "category": "transit",
        "style": "eu_art_nouveau_metro",
        "interior": "station",
        "width": 6, "height": 6,
        "doorEvents": [{"x": 2, "y": 5, "w": 2, "h": 1}],
        "tags": ["파리메트로", "지하철출입구", "트램정류장", "아르누보", "paris-metro", "metropolitain", "tram", "pavilion", "transit"],
        "stamps": st,
    })

    # 4. European Square Clock-Tower City Hall (14x12)
    st = []
    add_sloped_roof(st, "eu_roof_slate", 0, 4, 14, 2)
    add_walls(st, "eu_wall_ochre", 0, 6, 14, 6, ground_y=11)
    add_deck(st, "eu_deck_zinc", 5, 0, 4, 2)
    add_walls(st, "eu_wall_haussmann", 5, 2, 4, 10, ground_y=11)
    put(st, "m048_prop_belfry_spire_2x2", 6, 0)
    put(st, "m048_prop_eu_flagpole_2x1", 1, 4)
    put(st, "m048_prop_eu_flagpole_2x1", 11, 4)
    put(st, "eu_win_dormer", 3, 5)
    put(st, "eu_win_dormer", 10, 5)
    put_row(st, "eu_win_arched", [6, 7], 3)
    put_row(st, "eu_win_french_balc", [6, 7], 5)
    put_row(st, "eu_win_arched", [1, 2, 3, 4, 9, 10, 11, 12], 6)
    put_row(st, "eu_win_french_balc", [1, 2, 3, 6, 7, 10, 11, 12], 7)
    put(st, "gl_sign_civic_2x1", 6, 8)
    put_row(st, "eu_win_casement_lit", [1, 2, 3, 4, 9, 10, 11, 12], 8)
    put_row(st, "eu_win_arched", [1, 3, 6, 7, 10, 12], 9)
    put(st, "eu_prop_flowerbox_1x1", 2, 10)
    put(st, "eu_prop_flowerbox_1x1", 11, 10)
    put(st, "gl_awning_blue_2x1", 6, 10)
    put(st, "eu_door_med_1x1", 2, 11)
    put(st, "eu_win_casement_lit", 4, 11)
    put(st, "eu_door_haussmann_2x1", 6, 11)
    put(st, "eu_win_casement_lit", 9, 11)
    put(st, "eu_door_med_1x1", 11, 11)
    buildings.append({
        "id": "m048_eu_clock_tower_city_hall",
        "nameKo": "유럽 광장 시계탑 시청",
        "nameEn": "European Square Clock-Tower City Hall",
        "category": "civic",
        "style": "eu_rathaus_baroque",
        "interior": "cityhall",
        "width": 14, "height": 12,
        "doorEvents": [
            {"x": 2, "y": 11, "w": 1, "h": 1},
            {"x": 6, "y": 11, "w": 2, "h": 1},
            {"x": 11, "y": 11, "w": 1, "h": 1},
        ],
        "tags": ["유럽시청", "시계탑시청", "광장시청", "라트하우스", "city-hall", "rathaus", "hotel-de-ville", "clock-tower", "civic"],
        "stamps": st,
    })

    # 5. Neoclassical Municipal Courthouse (14x10)
    st = []
    add_deck(st, "gl_deck_conc", 0, 3, 14, 2)
    add_walls(st, "gl_wall_civic_white", 0, 5, 14, 5, ground_y=9)
    add_deck(st, "eu_deck_zinc", 3, 0, 8, 2)
    add_walls(st, "gl_wall_civic_white", 3, 2, 8, 8, ground_y=9)
    put(st, "eu_prop_skylight_2x1", 4, 1)
    put(st, "eu_prop_cupola_2x2", 6, 0)
    put(st, "eu_prop_skylight_2x1", 8, 1)
    put(st, "m048_prop_eu_flagpole_2x1", 1, 3)
    put(st, "m048_prop_eu_flagpole_2x1", 11, 3)
    put(st, "m048_prop_pediment_4x1", 5, 2)
    put_row(st, "eu_win_arched", [4, 5, 6, 7, 8, 9], 4)
    put_row(st, "gl_win_arched", [1, 2, 4, 5, 6, 7, 8, 9, 11, 12], 5)
    put_row(st, "eu_win_arched", [1, 2, 4, 5, 8, 9, 11, 12], 6)
    put(st, "gl_sign_civic_2x1", 6, 6)
    put_row(st, "eu_win_casement_lit", [1, 2, 4, 5, 6, 7, 8, 9, 11, 12], 7)
    put_row(st, "eu_win_arched", [1, 4, 9, 12], 8)
    put(st, "gl_awning_blue_2x1", 6, 8)
    put(st, "eu_door_haussmann_2x1", 1, 9)
    put_row(st, "eu_win_arched", [4, 9], 9)
    put(st, "gl_door_civic_2x1", 6, 9)
    put(st, "eu_door_haussmann_2x1", 11, 9)
    buildings.append({
        "id": "m048_eu_neoclassical_courthouse",
        "nameKo": "유럽 신고전주의 시립 법원",
        "nameEn": "Neoclassical Municipal Courthouse",
        "category": "civic",
        "style": "eu_neoclassical_justice",
        "interior": "courthouse",
        "width": 14, "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 6, "y": 9, "w": 2, "h": 1},
            {"x": 11, "y": 9, "w": 2, "h": 1},
        ],
        "tags": ["유럽법원", "시립법원", "재판소", "신고전주의", "courthouse", "palais-de-justice", "neoclassical", "civic"],
        "stamps": st,
    })

    # 6. Heritage Stone Post Office (10x8)
    st = []
    add_sloped_roof(st, "eu_roof_mansard", 0, 0, 10, 3)
    add_walls(st, "eu_wall_ochre", 0, 3, 10, 5, ground_y=7)
    put(st, "eu_prop_chimney_pots", 1, 0)
    put(st, "eu_prop_clock_2x2", 4, 0)
    put(st, "eu_prop_chimney_pots", 8, 0)
    put(st, "eu_win_dormer", 2, 2)
    put(st, "eu_win_dormer", 7, 2)
    put_row(st, "eu_win_french_balc", [1, 2, 4, 5, 7, 8], 3)
    put_row(st, "eu_win_arched", [1, 2, 7, 8], 4)
    put(st, "gl_sign_civic_2x1", 4, 4)
    put_row(st, "eu_win_casement_lit", [1, 2, 4, 5, 7, 8], 5)
    put(st, "gl_awning_blue_2x1", 4, 6)
    put(st, "eu_prop_flowerbox_1x1", 2, 6)
    put(st, "eu_prop_flowerbox_1x1", 7, 6)
    put(st, "eu_win_shop_2x1", 1, 7)
    put(st, "eu_door_haussmann_2x1", 4, 7)
    put(st, "eu_win_shop_2x1", 7, 7)
    buildings.append({
        "id": "m048_eu_heritage_post_office",
        "nameKo": "유럽 석조 중앙 우체국",
        "nameEn": "Heritage Stone Post Office",
        "category": "civic",
        "style": "eu_imperial_post",
        "interior": "postoffice",
        "width": 10, "height": 8,
        "doorEvents": [{"x": 4, "y": 7, "w": 2, "h": 1}],
        "tags": ["유럽우체국", "중앙우체국", "우편국", "석조우체국", "post-office", "la-poste", "postamt", "civic"],
        "stamps": st,
    })

    # 7. European Brick Fire Station (11x9)
    st = []
    add_sloped_roof(st, "eu_roof_slate", 0, 2, 7, 2)
    add_walls(st, "eu_wall_victorian", 0, 4, 7, 5, ground_y=8)
    add_deck(st, "eu_deck_zinc", 7, 0, 4, 2)
    add_walls(st, "eu_wall_victorian", 7, 2, 4, 7, ground_y=8)
    put(st, "eu_prop_skylight_2x1", 1, 2)
    put(st, "eu_prop_chimney_pots", 5, 2)
    put(st, "eu_win_dormer", 3, 3)
    put(st, "m048_prop_belfry_spire_2x2", 8, 0)
    put_row(st, "eu_win_arched", [8, 9], 2)
    put_row(st, "eu_win_casement_lit", [8, 9], 4)
    put_row(st, "eu_win_arched", [1, 2, 4, 5], 4)
    put_row(st, "eu_win_casement_lit", [1, 2, 4, 5], 5)
    put(st, "gl_sign_civic_2x1", 8, 5)
    put_row(st, "eu_win_casement", [1, 2, 4, 5, 8, 9], 6)
    put(st, "gl_awning_red_2x1", 1, 7)
    put(st, "gl_awning_red_2x1", 4, 7)
    put(st, "eu_win_casement_lit", 8, 7)
    put(st, "m048_door_firebay_2x1", 1, 8)
    put(st, "m048_door_firebay_2x1", 4, 8)
    put(st, "eu_door_med_1x1", 8, 8)
    put(st, "eu_win_casement_lit", 9, 8)
    buildings.append({
        "id": "m048_eu_brick_fire_station",
        "nameKo": "유럽 벽돌 소방서",
        "nameEn": "European Brick Fire Station",
        "category": "safety",
        "style": "eu_victorian_firehouse",
        "interior": "firestation",
        "width": 11, "height": 9,
        "doorEvents": [
            {"x": 1, "y": 8, "w": 2, "h": 1},
            {"x": 4, "y": 8, "w": 2, "h": 1},
            {"x": 8, "y": 8, "w": 1, "h": 1},
        ],
        "tags": ["유럽소방서", "벽돌소방서", "소방차고", "119", "fire-station", "firehouse", "feuerwehr", "safety"],
        "stamps": st,
    })

    # 8. Metropolitan Police Headquarters (12x10)
    st = []
    add_sloped_roof(st, "eu_roof_slate", 0, 2, 12, 2)
    add_walls(st, "gl_wall_panelka", 0, 4, 12, 6, ground_y=9)
    add_deck(st, "eu_deck_zinc", 3, 0, 6, 2)
    add_walls(st, "gl_wall_panelka", 3, 2, 6, 8, ground_y=9)
    put(st, "gl_prop_antenna", 4, 0)
    put(st, "m048_prop_eu_flagpole_2x1", 5, 0)
    put(st, "gl_prop_sat_dish", 7, 0)
    put(st, "eu_prop_chimney_pots", 1, 2)
    put(st, "eu_prop_chimney_pots", 10, 2)
    put_row(st, "eu_win_casement", [4, 5, 6, 7], 2)
    put_row(st, "eu_win_casement_lit", [4, 5, 6, 7], 3)
    for ry in (4, 5):
        put_row(st, "eu_win_arched", [1, 2, 4, 5, 6, 7, 9, 10], ry)
    put_row(st, "eu_win_casement_lit", [1, 2, 9, 10], 6)
    put(st, "gl_sign_civic_2x1", 5, 6)
    put_row(st, "eu_win_casement", [1, 2, 4, 5, 6, 7, 9, 10], 7)
    put(st, "gl_awning_blue_2x1", 5, 8)
    put(st, "eu_win_casement", 1, 8)
    put(st, "eu_win_casement", 10, 8)
    put(st, "eu_door_glass_2x1", 1, 9)
    put(st, "gl_door_civic_2x1", 5, 9)
    put(st, "eu_win_shop_2x1", 9, 9)
    buildings.append({
        "id": "m048_eu_metro_police_hq",
        "nameKo": "유럽 광역 경찰청 본부",
        "nameEn": "Metropolitan Police Headquarters",
        "category": "safety",
        "style": "eu_civic_fortress",
        "interior": "police",
        "width": 12, "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 5, "y": 9, "w": 2, "h": 1},
        ],
        "tags": ["유럽경찰청", "경찰본부", "치안청사", "경찰서", "police-hq", "metropolitan-police", "polizei", "safety"],
        "stamps": st,
    })

    # 9. National Fine-Arts Museum (14x10)
    st = []
    add_sloped_roof(st, "eu_roof_mansard", 0, 2, 14, 2)
    add_walls(st, "eu_wall_haussmann", 0, 4, 14, 6, ground_y=9)
    add_deck(st, "eu_deck_zinc", 3, 0, 8, 2)
    add_walls(st, "eu_wall_haussmann", 3, 2, 8, 8, ground_y=9)
    put(st, "eu_prop_skylight_2x1", 4, 1)
    put(st, "gl_prop_dome_2x2", 6, 0)
    put(st, "eu_prop_skylight_2x1", 8, 1)
    put(st, "m048_prop_eu_flagpole_2x1", 1, 2)
    put(st, "m048_prop_eu_flagpole_2x1", 11, 2)
    put(st, "eu_win_dormer", 1, 3)
    put(st, "eu_win_dormer", 12, 3)
    put(st, "m048_prop_pediment_4x1", 5, 2)
    put_row(st, "eu_win_arched", [4, 5, 6, 7, 8, 9], 4)
    put_row(st, "eu_win_arched", [1, 2, 4, 5, 6, 7, 8, 9, 11, 12], 5)
    put_row(st, "eu_win_french_balc", [1, 2, 4, 9, 11, 12], 6)
    put(st, "gl_sign_civic_2x1", 6, 6)
    put_row(st, "eu_win_arched", [1, 2, 4, 5, 6, 7, 8, 9, 11, 12], 7)
    put_row(st, "eu_prop_flowerbox_1x1", [2, 11], 8)
    put(st, "eu_door_glass_2x1", 1, 9)
    put(st, "eu_win_arched", 4, 9)
    put(st, "eu_door_haussmann_2x1", 6, 9)
    put(st, "eu_win_arched", 9, 9)
    put(st, "eu_door_glass_2x1", 11, 9)
    buildings.append({
        "id": "m048_eu_national_art_museum",
        "nameKo": "유럽 국립 미술관",
        "nameEn": "National Fine-Arts Museum",
        "category": "culture",
        "style": "eu_beaux_arts_museum",
        "interior": "museum",
        "width": 14, "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 6, "y": 9, "w": 2, "h": 1},
            {"x": 11, "y": 9, "w": 2, "h": 1},
        ],
        "tags": ["국립미술관", "박물관", "미술관", "갤러리", "art-museum", "fine-arts", "louvre", "gallery", "culture"],
        "stamps": st,
    })

    # 10. Grand Classical Public Library (12x9)
    st = []
    add_sloped_roof(st, "eu_roof_slate", 0, 0, 12, 3)
    add_walls(st, "gl_wall_sandstone", 0, 3, 12, 6, ground_y=8)
    put(st, "eu_prop_skylight_2x1", 2, 1)
    put(st, "eu_prop_cupola_2x2", 5, 0)
    put(st, "eu_prop_skylight_2x1", 8, 1)
    put(st, "eu_win_dormer", 1, 2)
    put(st, "eu_win_dormer", 10, 2)
    put(st, "m048_prop_pediment_4x1", 4, 3)
    put_row(st, "eu_win_arched", [1, 2, 4, 5, 6, 7, 9, 10], 4)
    put_row(st, "gl_win_arched", [1, 2, 4, 7, 9, 10], 5)
    put(st, "gl_sign_civic_2x1", 5, 5)
    put_row(st, "eu_win_casement_lit", [1, 2, 4, 5, 6, 7, 9, 10], 6)
    put_row(st, "eu_prop_flowerbox_1x1", [2, 9], 7)
    put(st, "eu_win_shop_2x1", 1, 8)
    put(st, "eu_win_arched", 4, 8)
    put(st, "gl_door_civic_2x1", 5, 8)
    put(st, "eu_win_arched", 7, 8)
    put(st, "eu_win_shop_2x1", 9, 8)
    buildings.append({
        "id": "m048_eu_classical_public_library",
        "nameKo": "유럽 고전 공공도서관",
        "nameEn": "Grand Classical Public Library",
        "category": "civic",
        "style": "eu_classical_sandstone",
        "interior": "library",
        "width": 12, "height": 9,
        "doorEvents": [{"x": 5, "y": 8, "w": 2, "h": 1}],
        "tags": ["유럽도서관", "공공도서관", "고전도서관", "열람실", "public-library", "bibliotheque", "classical", "civic"],
        "stamps": st,
    })

    # 11. Historic Covered Market Hall (14x8)
    st = []
    add_sloped_roof(st, "eu_roof_red", 0, 2, 14, 2)
    add_walls(st, "eu_wall_victorian", 0, 4, 14, 4, ground_y=7)
    add_deck(st, "gl_deck_steel", 3, 0, 8, 2)
    add_walls(st, "eu_wall_victorian", 3, 2, 8, 6, ground_y=7)
    put(st, "eu_prop_chimney_pots", 4, 0)
    put(st, "m048_prop_vault_arch_4x2", 5, 0)
    put(st, "eu_prop_chimney_pots", 9, 0)
    put(st, "eu_prop_skylight_2x1", 1, 2)
    put(st, "eu_prop_skylight_2x1", 11, 2)
    put_row(st, "eu_win_arched", [4, 5, 6, 7, 8, 9], 3)
    put_row(st, "eu_win_arched", [1, 2, 4, 5, 8, 9, 11, 12], 4)
    put(st, "eu_sign_bistro_2x1", 6, 4)
    put_row(st, "eu_win_casement_lit", [1, 2, 4, 5, 6, 7, 8, 9, 11, 12], 5)
    put(st, "eu_awning_bistro_2x1", 1, 6)
    put(st, "eu_awning_cafe_2x1", 6, 6)
    put(st, "eu_awning_gelato_2x1", 11, 6)
    put(st, "eu_door_glass_2x1", 1, 7)
    put(st, "eu_win_shop_2x1", 4, 7)
    put(st, "eu_door_glass_2x1", 6, 7)
    put(st, "eu_win_shop_2x1", 8, 7)
    put(st, "eu_door_glass_2x1", 11, 7)
    buildings.append({
        "id": "m048_eu_covered_market_hall",
        "nameKo": "유럽 아치형 중앙 시장홀",
        "nameEn": "Historic Covered Market Hall",
        "category": "commercial",
        "style": "eu_iron_market_hall",
        "interior": "market",
        "width": 14, "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 6, "y": 7, "w": 2, "h": 1},
            {"x": 11, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["중앙시장", "아치시장홀", "실내시장", "유럽시장", "market-hall", "markthalle", "les-halles", "mercado", "commercial"],
        "stamps": st,
    })

    # 12. River Cruise & Ferry Terminal (12x8)
    st = []
    add_sloped_roof(st, "gl_roof_teal", 0, 2, 12, 2)
    add_walls(st, "eu_wall_nordic", 0, 4, 12, 4, ground_y=7)
    add_deck(st, "gl_deck_steel", 3, 0, 6, 2)
    add_walls(st, "eu_wall_nordic", 3, 2, 6, 6, ground_y=7)
    put(st, "m048_prop_vault_arch_4x2", 4, 0)
    put(st, "eu_prop_skylight_2x1", 1, 2)
    put(st, "eu_prop_skylight_2x1", 9, 2)
    put_row(st, "gl_win_ribbon", [4, 5, 6, 7], 3)
    put_row(st, "eu_win_arched", [1, 2, 9, 10], 4)
    put(st, "m048_sign_metro_2x1", 5, 4)
    put_row(st, "gl_win_ribbon", [1, 2, 4, 5, 6, 7, 9, 10], 5)
    put(st, "gl_awning_teal_2x1", 1, 6)
    put(st, "gl_awning_blue_2x1", 5, 6)
    put(st, "gl_awning_teal_2x1", 9, 6)
    put(st, "gl_door_terminal_2x1", 1, 7)
    put(st, "gl_door_terminal_2x1", 5, 7)
    put(st, "gl_door_terminal_2x1", 9, 7)
    buildings.append({
        "id": "m048_eu_river_ferry_terminal",
        "nameKo": "유럽 강변 크루즈·페리 터미널",
        "nameEn": "River Cruise & Ferry Terminal",
        "category": "transit",
        "style": "eu_waterfront_terminal",
        "interior": "station",
        "width": 12, "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 5, "y": 7, "w": 2, "h": 1},
            {"x": 9, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["크루즈터미널", "페리터미널", "강변선착장", "유람선", "river-cruise", "ferry-terminal", "waterfront", "transit"],
        "stamps": st,
    })

    # 13. Municipal Archives Building (10x9)
    st = []
    add_deck(st, "eu_deck_zinc", 0, 0, 10, 2)
    add_walls(st, "gl_wall_sandstone", 0, 2, 10, 7, ground_y=8)
    put(st, "eu_prop_chimney_pots", 1, 0)
    put(st, "eu_prop_skylight_2x1", 3, 1)
    put(st, "eu_prop_skylight_2x1", 5, 1)
    put(st, "eu_prop_chimney_pots", 8, 0)
    for ry in (2, 3, 4):
        put_row(st, "gl_win_arched", [1, 2, 4, 5, 7, 8], ry)
    put_row(st, "eu_win_casement", [1, 2, 7, 8], 5)
    put(st, "gl_sign_civic_2x1", 4, 5)
    put_row(st, "eu_win_arched", [1, 2, 4, 5, 7, 8], 6)
    put_row(st, "eu_win_casement_lit", [1, 2, 7, 8], 7)
    put(st, "eu_win_arched", 1, 8)
    put(st, "eu_win_arched", 2, 8)
    put(st, "eu_door_haussmann_2x1", 4, 8)
    put(st, "eu_win_arched", 7, 8)
    put(st, "eu_win_arched", 8, 8)
    buildings.append({
        "id": "m048_eu_municipal_archives",
        "nameKo": "유럽 시립 공문서·기록보관소",
        "nameEn": "Municipal Archives Building",
        "category": "civic",
        "style": "eu_stone_archives",
        "interior": "library",
        "width": 10, "height": 9,
        "doorEvents": [{"x": 4, "y": 8, "w": 2, "h": 1}],
        "tags": ["공문서관", "기록보관소", "아카이브", "시립기록원", "archives", "municipal-archives", "records", "civic"],
        "stamps": st,
    })

    # 14. Diplomatic Embassy Palace (12x9)
    st = []
    add_sloped_roof(st, "eu_roof_mansard", 0, 0, 12, 3)
    add_walls(st, "eu_wall_haussmann", 0, 3, 12, 6, ground_y=8)
    put(st, "m048_prop_eu_flagpole_2x1", 1, 0)
    put(st, "eu_prop_skylight_2x1", 5, 0)
    put(st, "m048_prop_eu_flagpole_2x1", 9, 0)
    put(st, "eu_win_dormer", 2, 2)
    put(st, "eu_win_dormer", 5, 2)
    put(st, "eu_win_dormer", 6, 2)
    put(st, "eu_win_dormer", 9, 2)
    put(st, "m048_prop_pediment_4x1", 4, 3)
    put_row(st, "eu_win_french_balc", [1, 2, 4, 5, 6, 7, 9, 10], 4)
    put_row(st, "eu_win_french_balc", [1, 2, 9, 10], 5)
    put(st, "gl_sign_civic_2x1", 5, 5)
    put_row(st, "eu_win_arched", [1, 2, 4, 5, 6, 7, 9, 10], 6)
    put_row(st, "eu_prop_flowerbox_1x1", [1, 4, 7, 10], 7)
    put(st, "eu_door_med_1x1", 2, 8)
    put(st, "eu_door_haussmann_2x1", 5, 8)
    put(st, "eu_win_shop_2x1", 9, 8)
    buildings.append({
        "id": "m048_eu_diplomatic_embassy",
        "nameKo": "유럽 대사관 저택 청사",
        "nameEn": "Diplomatic Embassy Palace",
        "category": "civic",
        "style": "eu_haussmann_embassy",
        "interior": "embassy",
        "width": 12, "height": 9,
        "doorEvents": [
            {"x": 2, "y": 8, "w": 1, "h": 1},
            {"x": 5, "y": 8, "w": 2, "h": 1},
        ],
        "tags": ["유럽대사관", "외교관저", "대사관저택", "영사관", "embassy", "diplomatic", "consulate", "palace", "civic"],
        "stamps": st,
    })

    # 15. European Opera & Symphony House (14x12)
    st = []
    add_deck(st, "eu_deck_zinc", 0, 4, 14, 2)
    add_walls(st, "eu_wall_ochre", 0, 6, 14, 6, ground_y=11)
    add_deck(st, "eu_deck_zinc", 3, 0, 8, 2)
    add_walls(st, "eu_wall_haussmann", 3, 2, 8, 10, ground_y=11)
    put(st, "eu_prop_skylight_2x1", 4, 1)
    put(st, "eu_prop_cupola_2x2", 6, 0)
    put(st, "eu_prop_skylight_2x1", 8, 1)
    put(st, "eu_prop_chimney_pots", 1, 4)
    put(st, "eu_prop_chimney_pots", 12, 4)
    put(st, "m048_prop_pediment_4x1", 5, 2)
    put_row(st, "eu_win_arched", [4, 5, 6, 7, 8, 9], 4)
    put_row(st, "eu_win_french_balc", [4, 5, 6, 7, 8, 9], 5)
    put_row(st, "eu_win_arched", [1, 2, 4, 5, 8, 9, 11, 12], 6)
    put(st, "gl_sign_civic_2x1", 6, 6)
    put_row(st, "eu_win_french_balc", [1, 2, 4, 5, 6, 7, 8, 9, 11, 12], 7)
    put_row(st, "eu_win_arched", [1, 2, 4, 5, 6, 7, 8, 9, 11, 12], 8)
    put_row(st, "eu_win_casement_lit", [1, 2, 4, 9, 11, 12], 9)
    put(st, "gl_awning_red_2x1", 6, 10)
    put(st, "eu_prop_flowerbox_1x1", 4, 10)
    put(st, "eu_prop_flowerbox_1x1", 9, 10)
    put(st, "eu_door_haussmann_2x1", 1, 11)
    put(st, "eu_win_arched", 4, 11)
    put(st, "eu_door_haussmann_2x1", 6, 11)
    put(st, "eu_win_arched", 9, 11)
    put(st, "eu_door_haussmann_2x1", 11, 11)
    buildings.append({
        "id": "m048_eu_opera_symphony_house",
        "nameKo": "유럽 오페라·심포니 하우스",
        "nameEn": "European Opera & Symphony House",
        "category": "culture",
        "style": "eu_baroque_opera",
        "interior": "theater",
        "width": 14, "height": 12,
        "doorEvents": [
            {"x": 1, "y": 11, "w": 2, "h": 1},
            {"x": 6, "y": 11, "w": 2, "h": 1},
            {"x": 11, "y": 11, "w": 2, "h": 1},
        ],
        "tags": ["오페라하우스", "심포니홀", "공연장", "국립극장", "opera-house", "symphony", "palais-garnier", "theater", "culture"],
        "stamps": st,
    })

    # 16. Municipal Concert Conservatory (10x9)
    st = []
    add_sloped_roof(st, "eu_roof_terra", 0, 0, 10, 3)
    add_walls(st, "eu_wall_med", 0, 3, 10, 6, ground_y=8)
    put(st, "eu_prop_chimney_pots", 1, 1)
    put(st, "eu_prop_skylight_2x1", 4, 1)
    put(st, "eu_prop_chimney_pots", 8, 1)
    put(st, "m048_prop_pediment_4x1", 3, 3)
    put_row(st, "eu_win_arched", [1, 2, 4, 5, 7, 8], 4)
    put_row(st, "eu_win_shutter", [1, 2, 7, 8], 5)
    put(st, "gl_sign_civic_2x1", 4, 5)
    put_row(st, "eu_win_casement_lit", [1, 2, 4, 5, 7, 8], 6)
    put_row(st, "eu_prop_flowerbox_1x1", [1, 2, 7, 8], 7)
    put(st, "eu_awning_bistro_2x1", 4, 7)
    put(st, "eu_door_med_1x1", 1, 8)
    put(st, "eu_win_casement_lit", 2, 8)
    put(st, "eu_door_haussmann_2x1", 4, 8)
    put(st, "eu_win_shop_2x1", 7, 8)
    buildings.append({
        "id": "m048_eu_concert_conservatory",
        "nameKo": "유럽 시립 음악원·콘서트홀",
        "nameEn": "Municipal Concert Conservatory",
        "category": "culture",
        "style": "eu_med_conservatory",
        "interior": "theater",
        "width": 10, "height": 9,
        "doorEvents": [
            {"x": 1, "y": 8, "w": 1, "h": 1},
            {"x": 4, "y": 8, "w": 2, "h": 1},
        ],
        "tags": ["음악원", "콘서트홀", "연주회장", "시립음악당", "conservatory", "concert-hall", "music-hall", "culture"],
        "stamps": st,
    })

    # 17. Historic Stock Exchange Hall (12x10)
    st = []
    add_sloped_roof(st, "eu_roof_slate", 0, 2, 12, 2)
    add_walls(st, "gl_wall_sandstone", 0, 4, 12, 6, ground_y=9)
    add_deck(st, "eu_deck_zinc", 3, 0, 6, 2)
    add_walls(st, "gl_wall_sandstone", 3, 2, 6, 8, ground_y=9)
    put(st, "eu_prop_chimney_pots", 4, 0)
    put(st, "gl_prop_dome_2x2", 5, 0)
    put(st, "eu_prop_chimney_pots", 7, 0)
    put(st, "eu_prop_skylight_2x1", 1, 2)
    put(st, "eu_prop_skylight_2x1", 9, 2)
    put(st, "m048_prop_pediment_4x1", 4, 2)
    for ry in (4, 5, 6):
        put_row(st, "gl_win_arched", [1, 2, 4, 5, 6, 7, 9, 10], ry)
    put_row(st, "eu_win_arched", [1, 2, 9, 10], 7)
    put(st, "gl_sign_civic_2x1", 5, 7)
    put_row(st, "eu_win_casement_lit", [1, 2, 4, 7, 9, 10], 8)
    put(st, "eu_win_arched", 1, 9)
    put(st, "gl_door_civic_2x1", 3, 9)
    put(st, "eu_win_shop_2x1", 5, 9)
    put(st, "gl_door_civic_2x1", 7, 9)
    put(st, "eu_win_arched", 10, 9)
    buildings.append({
        "id": "m048_eu_historic_stock_exchange",
        "nameKo": "유럽 역사 증권거래소",
        "nameEn": "Historic Stock Exchange Hall",
        "category": "civic",
        "style": "eu_bourse_classical",
        "interior": "bank",
        "width": 12, "height": 10,
        "doorEvents": [
            {"x": 3, "y": 9, "w": 2, "h": 1},
            {"x": 7, "y": 9, "w": 2, "h": 1},
        ],
        "tags": ["증권거래소", "금융거래소", "부르스", "역사거래소", "stock-exchange", "bourse", "beurs", "finance", "civic"],
        "stamps": st,
    })

    # 18. Civic Tourist & Heritage Center (8x7)
    st = []
    add_sloped_roof(st, "eu_roof_terra", 0, 0, 8, 2)
    add_walls(st, "eu_wall_med", 0, 2, 8, 5, ground_y=6)
    put(st, "eu_prop_chimney_pots", 1, 0)
    put(st, "m048_prop_eu_flagpole_2x1", 3, 0)
    put(st, "eu_prop_solar_2x1", 5, 0)
    put_row(st, "eu_win_shutter", [1, 2, 5, 6], 2)
    put(st, "m048_sign_metro_2x1", 3, 3)
    put(st, "eu_win_casement_lit", 1, 3)
    put(st, "eu_win_casement_lit", 6, 3)
    put_row(st, "eu_win_arched", [1, 2, 5, 6], 4)
    put(st, "eu_prop_flowerbox_1x1", 1, 5)
    put(st, "eu_awning_cafe_2x1", 3, 5)
    put(st, "eu_prop_flowerbox_1x1", 6, 5)
    put(st, "eu_win_shop_2x1", 1, 6)
    put(st, "eu_door_glass_2x1", 3, 6)
    put(st, "eu_win_casement_lit", 6, 6)
    buildings.append({
        "id": "m048_eu_tourist_heritage_center",
        "nameKo": "유럽 관광안내·문화유산 센터",
        "nameEn": "Civic Tourist & Heritage Center",
        "category": "civic",
        "style": "eu_heritage_pavilion",
        "interior": "office",
        "width": 8, "height": 7,
        "doorEvents": [{"x": 3, "y": 6, "w": 2, "h": 1}],
        "tags": ["관광안내소", "문화유산센터", "방문자센터", "안내센터", "tourist-center", "heritage-center", "visitor-info", "civic"],
        "stamps": st,
    })

    # 19. District Registry Office (10x8)
    st = []
    add_sloped_roof(st, "eu_roof_mansard", 0, 0, 10, 2)
    add_walls(st, "eu_wall_ochre", 0, 2, 10, 6, ground_y=7)
    put(st, "eu_prop_chimney_pots", 1, 0)
    put(st, "eu_prop_clock_2x2", 4, 0)
    put(st, "eu_prop_chimney_pots", 8, 0)
    put(st, "eu_win_dormer", 2, 1)
    put(st, "eu_win_dormer", 7, 1)
    put_row(st, "eu_win_french_balc", [1, 2, 7, 8], 3)
    put(st, "gl_sign_civic_2x1", 4, 3)
    put_row(st, "eu_win_arched", [1, 2, 4, 5, 7, 8], 4)
    put_row(st, "eu_win_casement_lit", [1, 2, 7, 8], 5)
    put(st, "eu_prop_flowerbox_1x1", 2, 6)
    put(st, "gl_awning_blue_2x1", 4, 6)
    put(st, "eu_prop_flowerbox_1x1", 7, 6)
    put(st, "eu_win_shop_2x1", 1, 7)
    put(st, "eu_door_haussmann_2x1", 4, 7)
    put(st, "eu_win_shop_2x1", 7, 7)
    buildings.append({
        "id": "m048_eu_district_registry_office",
        "nameKo": "유럽 구청·혼인등기소",
        "nameEn": "District Registry Office",
        "category": "civic",
        "style": "eu_mairie_ochre",
        "interior": "office",
        "width": 10, "height": 8,
        "doorEvents": [{"x": 4, "y": 7, "w": 2, "h": 1}],
        "tags": ["구청", "혼인등기소", "등기소", "행정사무소", "registry-office", "mairie", "standesamt", "civic"],
        "stamps": st,
    })

    # 20. Flagship European Grand Central Hall (16x13)
    st = []
    add_sloped_roof(st, "eu_roof_mansard", 0, 5, 16, 2)
    add_walls(st, "eu_wall_haussmann", 0, 7, 16, 6, ground_y=12)
    add_deck(st, "gl_deck_steel", 4, 2, 8, 2)
    add_walls(st, "gl_wall_civic_white", 4, 4, 8, 9, ground_y=12)
    add_deck(st, "eu_deck_zinc", 2, 0, 4, 2)
    add_walls(st, "eu_wall_haussmann", 2, 2, 4, 11, ground_y=12)
    add_deck(st, "eu_deck_zinc", 10, 0, 4, 2)
    add_walls(st, "eu_wall_haussmann", 10, 2, 4, 11, ground_y=12)
    put(st, "m048_prop_belfry_spire_2x2", 3, 0)
    put(st, "m048_prop_belfry_spire_2x2", 11, 0)
    put(st, "m048_prop_vault_arch_4x2", 6, 2)
    put(st, "m048_prop_eu_flagpole_2x1", 0, 5)
    put(st, "m048_prop_eu_flagpole_2x1", 14, 5)
    put_row(st, "eu_win_arched", [3, 4, 11, 12], 3)
    put_row(st, "eu_win_french_balc", [3, 4, 11, 12], 4)
    put(st, "m048_prop_pediment_4x1", 6, 4)
    for ry in (5, 6):
        put_row(st, "eu_win_arched", [3, 4, 6, 7, 8, 9, 11, 12], ry)
    for ry in (7, 8):
        put_row(st, "eu_win_arched", [1, 3, 4, 6, 7, 8, 9, 11, 12, 14], ry)
    put_row(st, "eu_win_french_balc", [1, 3, 4, 11, 12, 14], 9)
    put(st, "gl_sign_civic_2x1", 7, 9)
    put_row(st, "eu_win_casement_lit", [1, 3, 4, 6, 9, 11, 12, 14], 10)
    put(st, "gl_awning_blue_2x1", 3, 11)
    put(st, "gl_awning_teal_2x1", 6, 11)
    put(st, "gl_awning_teal_2x1", 8, 11)
    put(st, "gl_awning_blue_2x1", 11, 11)
    put(st, "eu_prop_flowerbox_1x1", 1, 11)
    put(st, "eu_prop_flowerbox_1x1", 14, 11)
    put(st, "eu_win_casement_lit", 1, 12)
    put(st, "gl_door_terminal_2x1", 3, 12)
    put(st, "eu_door_haussmann_2x1", 6, 12)
    put(st, "eu_door_haussmann_2x1", 8, 12)
    put(st, "gl_door_terminal_2x1", 11, 12)
    put(st, "eu_win_casement_lit", 14, 12)
    buildings.append({
        "id": "m048_eu_flagship_grand_central",
        "nameKo": "유럽 플래그십 그랜드 센트럴 홀",
        "nameEn": "Flagship European Grand Central Hall",
        "category": "transit",
        "style": "eu_flagship_terminus",
        "interior": "station",
        "width": 16, "height": 13,
        "doorEvents": [
            {"x": 3, "y": 12, "w": 2, "h": 1},
            {"x": 6, "y": 12, "w": 2, "h": 1},
            {"x": 8, "y": 12, "w": 2, "h": 1},
            {"x": 11, "y": 12, "w": 2, "h": 1},
        ],
        "tags": ["그랜드센트럴", "유럽중앙홀", "플래그십역사", "랜드마크역", "grand-central", "flagship-station", "antwerp-central", "landmark", "transit"],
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
