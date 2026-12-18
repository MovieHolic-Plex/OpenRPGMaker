"""Pack `m022_cn_shikumen_bund` — 중국 상하이 스쿠먼·와이탄 20종 (Global Modern 2,000).

Generates 6 bespoke 16px modular parts (`m022_*`) into:
  tiledata/modern-city/global2000/packs/m022_cn_shikumen_bund/parts/
and compiles 20 distinct Shanghai Shikumen & Bund concession-style buildings
via `build_modern_pack(...)` into:
  tiledata/modern-city/global2000/packs/m022_cn_shikumen_bund/

Strict guarantees:
  - Locked `fable-city.json` palette (pv=0, av=0, #000000=0px, pixelDiff=0)
  - >= 2 roof rows on every volume; grounded rooftop props only on solid roof cells
  - Zero floating 8-connected components; zero opening overlaps
  - Flush bottom-row `doorEvents` matching every entrance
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

PACK_ID = "m022_cn_shikumen_bund"
PACK_CODE = "m022"
REGION = "cn"
PACK_TITLE = "중국 상하이 스쿠먼·와이탄 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# 6 Bespoke Modular Parts (`m022_*`)
# ---------------------------------------------------------------------------

def make_m022_prop_bund_clocktower_2x2() -> Image.Image:
    """32x32 Shanghai Bund neoclassical granite clocktower with green copper pyramid cupola."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    st_out = rc("stone", 0)
    st_lo = rc("stone", 2)
    st_md = rc("stone", 4)
    st_hi = rc("stone", 5)
    st_top = rc("stone", 6)
    tl_out = rc("teal", 0)
    tl_dk = rc("teal", 1)
    tl_lo = rc("teal", 2)
    tl_md = rc("teal", 3)
    tl_hi = rc("teal", 4)
    tl_lt = rc("teal", 5)
    cr_hi = rc("cream", 6)
    cr_md = rc("cream", 4)
    yl_md = rc("yellow", 3)
    yl_hi = rc("yellow", 5)
    nv_dk = rc("navy", 0)

    # 1. Gilded brass spire finial (y=1..4)
    _fill(im, 15, 1, 17, 5, st_out)
    _set(im, 15, 1, yl_hi)
    _set(im, 16, 1, yl_md)
    _fill(im, 14, 3, 18, 5, yl_md)
    _set(im, 15, 3, yl_hi)

    # 2. Verdigris copper pyramid cupola (Peace Hotel / Bund Customs style, y=5..13)
    cupola_spans = [
        (5, 13, 19),
        (6, 12, 20),
        (7, 10, 22),
        (8, 9, 23),
        (9, 8, 24),
        (10, 7, 25),
        (11, 6, 26),
        (12, 5, 27),
    ]
    for y, x0, x1 in cupola_spans:
        _fill(im, x0, y, x1, y + 1, tl_out)
        for x in range(x0 + 1, x1 - 1):
            # Vertical copper standing seams with top-left illumination
            seam = (x - 16) % 3 == 0
            if x < 14:
                col = tl_lt if seam else tl_hi
            elif x < 19:
                col = tl_hi if seam else tl_md
            else:
                col = tl_lo if seam else tl_dk
            _set(im, x, y, col)
    # Gilded copper cornice trim
    _fill(im, 4, 12, 28, 13, tl_out)
    _fill(im, 5, 12, 27, 13, yl_hi)

    # 3. Carved neoclassical granite cornice & clock drum (y=13..27)
    _fill(im, 4, 13, 28, 15, st_out)
    _fill(im, 5, 13, 27, 14, st_top)
    _fill(im, 5, 14, 27, 15, st_md)

    _fill(im, 6, 15, 26, 27, st_out)
    _fill(im, 7, 15, 25, 27, st_md)
    # Corner fluted granite pilasters
    _fill(im, 7, 15, 9, 27, st_hi)
    _fill(im, 7, 15, 8, 27, st_top)
    _fill(im, 23, 15, 25, 27, st_lo)
    _fill(im, 9, 15, 10, 27, st_lo)
    _fill(im, 22, 15, 23, 27, st_out)

    # 4. Illuminated circular Bund clock face (x=11..21, y=16..25)
    _fill(im, 12, 16, 20, 25, st_out)
    _fill(im, 11, 17, 21, 24, st_out)
    _fill(im, 12, 17, 20, 24, cr_hi)
    _fill(im, 13, 18, 19, 23, cr_hi)
    # Subtle warm rim shading inside dial
    _fill(im, 12, 17, 20, 18, cr_md)
    _set(im, 12, 23, cr_md)
    _set(im, 19, 23, cr_md)
    # Cardinal hour ticks (12, 3, 6, 9) & clock hands (10:10 iconic pose)
    for tx, ty in ((15, 17), (16, 17), (15, 23), (16, 23), (12, 20), (19, 20)):
        _set(im, tx, ty, yl_md)
    _set(im, 15, 20, nv_dk)
    _set(im, 16, 20, nv_dk)
    _set(im, 14, 19, nv_dk)
    _set(im, 13, 18, nv_dk)
    _set(im, 17, 19, nv_dk)
    _set(im, 18, 18, nv_dk)

    # 5. Grounded rusticated granite pedestal base (y=27..31)
    _fill(im, 4, 27, 28, 32, st_out)
    _fill(im, 5, 27, 27, 28, st_top)
    _fill(im, 5, 28, 27, 30, st_hi)
    _fill(im, 5, 30, 27, 31, st_lo)
    for jx in (9, 15, 21):
        _fill(im, jx, 28, jx + 1, 31, st_lo)
    return im


def make_m022_prop_artdeco_crown_2x1() -> Image.Image:
    """32x16 1930s Shanghai Art Deco stepped granite & gold sunburst parapet crest."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("stone", 0)
    st_lo = rc("stone", 2)
    st_md = rc("stone", 4)
    st_hi = rc("stone", 5)
    st_top = rc("stone", 6)
    yl_lo = rc("rooftile", 4)
    yl_md = rc("yellow", 4)
    yl_hi = rc("yellow", 5)
    cr_hi = rc("cream", 5)
    br_lo = rc("brick", 2)

    # Grounded continuous stone plinth base (x=1..31, y=12..16)
    _fill(im, 1, 12, 31, 16, st_out)
    _fill(im, 2, 12, 30, 13, st_top)
    _fill(im, 2, 13, 30, 15, st_md)
    _fill(im, 2, 14, 30, 15, st_lo)

    # Stepped Art Deco ziggurat silhouette
    # Outer low piers (x=2..8 and x=24..30, y=7..12)
    _fill(im, 2, 7, 9, 12, st_out)
    _fill(im, 3, 8, 8, 12, st_hi)
    _fill(im, 5, 8, 6, 12, st_lo)
    _fill(im, 23, 7, 30, 12, st_out)
    _fill(im, 24, 8, 29, 12, st_md)
    _fill(im, 26, 8, 27, 12, st_lo)

    # Mid setback piers (x=8..13 and x=19..24, y=4..12)
    _fill(im, 7, 4, 13, 12, st_out)
    _fill(im, 8, 5, 12, 12, st_top)
    _fill(im, 10, 5, 11, 12, st_md)
    _fill(im, 19, 4, 25, 12, st_out)
    _fill(im, 20, 5, 24, 12, st_hi)
    _fill(im, 22, 5, 23, 12, st_lo)

    # Central stepped Art Deco sunburst peak (x=12..20, y=1..12)
    _fill(im, 12, 2, 20, 12, st_out)
    _fill(im, 14, 1, 18, 3, st_out)
    _fill(im, 15, 1, 17, 3, yl_hi)
    _fill(im, 13, 3, 19, 12, cr_hi)
    _fill(im, 13, 3, 15, 12, st_top)
    # Recessed terracotta & gilded chevron sunburst plaque
    _fill(im, 14, 5, 18, 11, br_lo)
    _fill(im, 15, 4, 17, 11, yl_md)
    _set(im, 15, 5, yl_hi)
    _set(im, 16, 5, yl_hi)
    _set(im, 14, 7, yl_hi)
    _set(im, 17, 7, yl_hi)
    _fill(im, 14, 9, 18, 10, yl_lo)
    # Gold chevron accents on mid piers
    _fill(im, 9, 7, 11, 8, yl_hi)
    _fill(im, 21, 7, 23, 8, yl_md)
    return im


def make_m022_win_shikumen_bay_2x1() -> Image.Image:
    """32x16 Shanghai Shikumen & French Concession twin arched windows with olive shutters."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("stone", 0)
    st_lo = rc("stone", 2)
    st_md = rc("stone", 4)
    st_hi = rc("stone", 5)
    st_top = rc("stone", 6)
    gr_out = rc("midori", 0)
    gr_lo = rc("midori", 2)
    gr_md = rc("midori", 3)
    gr_hi = rc("midori", 4)
    gl_dk = rc("glass", 1)
    gl_md = rc("glass", 3)
    gl_hi = rc("glass", 5)
    cr_hi = rc("cream", 5)
    yl_md = rc("yellow", 4)
    ir_out = rc("steel", 0)
    ir_hi = rc("steel", 4)

    # Carved granite lintel hood with twin keystones (y=0..3)
    _fill(im, 1, 1, 31, 3, st_out)
    _fill(im, 2, 1, 30, 2, st_top)
    _fill(im, 2, 2, 30, 3, st_md)
    for kx in (8, 22):
        _fill(im, kx, 0, kx + 2, 3, st_top)
        _set(im, kx + 1, 1, st_hi)

    # Twin window bays (left x=2..15, right x=17..30)
    for bx in (2, 17):
        # Flanking olive-green French wooden louvered shutters (3px each side)
        for sx in (bx, bx + 10):
            _fill(im, sx, 3, sx + 3, 13, gr_out)
            _fill(im, sx + 1, 3, sx + 2, 12, gr_md)
            for ly in (4, 6, 8, 10):
                _set(im, sx + 1, ly, gr_hi)
                _set(im, sx + 1, ly + 1, gr_lo)

        # Recessed tall mullioned window glass (width 7px: bx+3..bx+10)
        _fill(im, bx + 3, 3, bx + 10, 13, st_out)
        _fill(im, bx + 4, 4, bx + 9, 12, gl_md)
        _fill(im, bx + 4, 4, bx + 9, 6, gl_dk)
        # Warm interior glow in lower panes + diagonal daylight specular
        _fill(im, bx + 4, 8, bx + 9, 11, cr_hi)
        _fill(im, bx + 5, 9, bx + 8, 11, yl_md)
        _set(im, bx + 5, 5, gl_hi)
        _set(im, bx + 6, 6, gl_hi)
        # Classic white/cream wooden muntin crossbars
        _fill(im, bx + 6, 4, bx + 7, 12, st_top)
        _fill(im, bx + 4, 7, bx + 9, 8, st_top)

        # Delicate wrought-iron Juliet balcony rail along lower sash (y=10..12)
        _fill(im, bx + 3, 10, bx + 10, 11, ir_out)
        _set(im, bx + 5, 11, ir_hi)
        _set(im, bx + 7, 11, ir_hi)

    # Continuous carved granite sill + underside shadow (y=13..16)
    _fill(im, 1, 13, 31, 14, st_top)
    _fill(im, 1, 14, 31, 15, st_md)
    _fill(im, 2, 15, 30, 16, st_lo)
    return im


def make_m022_door_bund_arch_2x1() -> Image.Image:
    """32x16 Bund Neoclassical / Art Deco rusticated granite arched bronze portal."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("stone", 0)
    st_lo = rc("stone", 2)
    st_md = rc("stone", 4)
    st_hi = rc("stone", 5)
    st_top = rc("stone", 6)
    brz_out = rc("wood", 1)
    brz_lo = rc("wood", 3)
    brz_md = rc("rooftile", 4)
    brz_hi = rc("yellow", 4)
    brz_top = rc("yellow", 5)
    gl_dk = rc("glass", 1)
    cr_hi = rc("cream", 5)
    or_hi = rc("orange", 4)

    # Molded neoclassical cornice pediment & keystone (y=0..4)
    _fill(im, 1, 0, 31, 4, st_out)
    _fill(im, 2, 0, 30, 1, st_top)
    _fill(im, 2, 1, 30, 3, st_hi)
    _fill(im, 2, 2, 30, 3, st_md)
    _fill(im, 14, 0, 18, 4, st_top)
    _fill(im, 15, 1, 17, 3, brz_hi)

    # Rusticated granite jamb pilasters (left x=2..6, right x=26..30)
    _fill(im, 2, 4, 6, 15, st_out)
    _fill(im, 3, 4, 6, 14, st_hi)
    _fill(im, 3, 4, 4, 14, st_top)
    _fill(im, 26, 4, 30, 15, st_out)
    _fill(im, 26, 4, 29, 14, st_md)
    _fill(im, 28, 4, 29, 14, st_lo)
    for ry in (6, 9, 12):
        _fill(im, 3, ry, 6, ry + 1, st_lo)
        _fill(im, 26, ry, 29, ry + 1, st_lo)

    # Recessed arched Art Deco bronze fanlight & warm amber double lobby doors
    _fill(im, 6, 4, 26, 14, brz_out)
    # Stone spandrel arch corners
    _fill(im, 6, 4, 9, 6, st_hi)
    _set(im, 6, 6, st_md)
    _fill(im, 23, 4, 26, 6, st_md)
    _set(im, 25, 6, st_lo)
    # Radial bronze Art Deco fanlight grille (y=4..7)
    _fill(im, 9, 4, 23, 7, gl_dk)
    for gx in (11, 14, 17, 20):
        _fill(im, gx, 4, gx + 1, 7, brz_hi)
    _fill(im, 8, 6, 24, 7, brz_top)

    # Twin glazed bronze hotel/bank doors with warm lobby glow (y=7..14)
    _fill(im, 7, 7, 25, 14, brz_lo)
    _fill(im, 8, 8, 14, 13, or_hi)
    _fill(im, 9, 8, 13, 12, cr_hi)
    _fill(im, 18, 8, 24, 13, or_hi)
    _fill(im, 19, 8, 23, 12, cr_hi)
    # Center bronze mullion & push handles
    _fill(im, 15, 7, 17, 14, brz_md)
    _set(im, 14, 10, brz_top)
    _set(im, 17, 10, brz_top)

    # Flush granite threshold doorstep (y=14..15)
    _fill(im, 1, 14, 31, 15, st_top)
    _fill(im, 1, 15, 31, 16, st_out)
    return im


def make_m022_sign_shanghai_marquee_2x1() -> Image.Image:
    """32x16 1930s Old Shanghai Art Deco illuminated crimson-gold marquee sign."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    nv_out = rc("navy", 0)
    nv_bg = rc("navy", 1)
    rd_dk = rc("red", 1)
    rd_md = rc("red", 2)
    rd_hi = rc("red", 4)
    yl_lo = rc("rooftile", 4)
    yl_md = rc("yellow", 4)
    yl_hi = rc("yellow", 5)
    cr_hi = rc("cream", 6)
    st_out = rc("steel", 0)
    st_hi = rc("steel", 4)

    # Cast drop shadow beneath marquee
    _fill(im, 2, 14, 30, 15, nv_out)
    # Top iron hanging rods grounded into frame
    _fill(im, 6, 0, 8, 2, st_out)
    _set(im, 6, 0, st_hi)
    _fill(im, 24, 0, 26, 2, st_out)
    _set(im, 24, 0, st_hi)

    # Art Deco stepped brass marquee box (x=1..31, y=2..14)
    _fill(im, 1, 2, 31, 14, nv_out)
    _fill(im, 2, 2, 30, 13, yl_lo)
    _fill(im, 2, 2, 30, 3, yl_hi)
    _fill(im, 3, 4, 29, 12, nv_bg)
    # Crimson velvet inner marquee band
    _fill(im, 4, 5, 28, 11, rd_dk)
    _fill(im, 5, 5, 27, 10, rd_md)

    # Warm glowing bulb dots along upper & lower brass rails
    for bx in range(3, 29, 3):
        _set(im, bx, 3, cr_hi)
        _set(im, bx, 12, yl_hi)

    # Retro Art Deco golden-ivory lettering bars (Shanghai jazz/cinema motif)
    _fill(im, 6, 6, 10, 7, cr_hi)
    _fill(im, 6, 8, 9, 9, yl_hi)
    _fill(im, 6, 6, 7, 10, cr_hi)
    _fill(im, 12, 6, 15, 7, yl_hi)
    _fill(im, 13, 6, 14, 10, cr_hi)
    _fill(im, 12, 9, 15, 10, yl_hi)
    _fill(im, 17, 6, 20, 7, cr_hi)
    _fill(im, 17, 8, 20, 9, yl_hi)
    _fill(im, 19, 6, 20, 10, cr_hi)
    _fill(im, 22, 6, 26, 7, yl_hi)
    _fill(im, 22, 6, 23, 10, cr_hi)
    _fill(im, 25, 6, 26, 10, rd_hi)
    _fill(im, 22, 9, 26, 10, yl_hi)
    return im


def make_m022_prop_plane_planter_2x1() -> Image.Image:
    """32x16 French Concession rooftop stone balustrade with Shanghai plane-tree planters & bistro lantern."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("stone", 0)
    st_lo = rc("stone", 2)
    st_md = rc("stone", 4)
    st_hi = rc("stone", 5)
    st_top = rc("stone", 6)
    br_out = rc("brick", 0)
    br_md = rc("brick", 3)
    br_hi = rc("brick", 4)
    fg_out = rc("foliage", 0)
    fg_lo = rc("foliage", 2)
    fg_md = rc("foliage", 3)
    fg_hi = rc("foliage", 4)
    fg_lt = rc("foliage", 5)
    gr_hi = rc("green", 5)
    yl_hi = rc("yellow", 5)
    yl_md = rc("yellow", 3)

    # Continuous grounded limestone terrace plinth (x=1..31, y=10..16)
    _fill(im, 1, 10, 31, 16, st_out)
    _fill(im, 2, 10, 30, 11, st_top)
    _fill(im, 2, 11, 30, 14, st_hi)
    _fill(im, 2, 14, 30, 15, st_lo)
    # Recessed terracotta planter box inlays on left & right
    for px0 in (3, 19):
        _fill(im, px0, 11, px0 + 9, 14, br_out)
        _fill(im, px0 + 1, 11, px0 + 8, 13, br_md)
        _fill(im, px0 + 1, 11, px0 + 8, 12, br_hi)

    # Lush sculpted Shanghai plane-tree (`梧桐`) foliage clusters on left & right planters
    for cx, cy, rad in ((6, 6, 4), (10, 7, 3), (22, 7, 3), (26, 6, 4)):
        for y in range(max(1, cy - rad), min(12, cy + rad + 1)):
            for x in range(max(2, cx - rad), min(30, cx + rad + 1)):
                d2 = (x - cx) ** 2 + (y - cy) ** 2
                if d2 <= rad * rad:
                    if d2 >= (rad - 1) ** 2 + 2:
                        col = fg_out
                    elif y < cy - 1 and x <= cx:
                        col = fg_lt if (x + y) % 2 == 0 else gr_hi
                    elif y <= cy:
                        col = fg_hi
                    else:
                        col = fg_md if (x + y) % 2 == 0 else fg_lo
                    _set(im, x, y, col)

    # Central French Concession wrought-iron & brass terrace lamp post (x=14..18, y=3..11)
    _fill(im, 15, 5, 17, 11, st_out)
    _fill(im, 14, 3, 18, 7, st_out)
    _fill(im, 15, 4, 17, 6, yl_hi)
    _set(im, 15, 3, yl_md)
    _set(im, 16, 3, yl_md)
    # Small warm blossom highlights on foliage
    _set(im, 5, 5, yl_hi)
    _set(im, 25, 5, yl_hi)
    return im


def build_bespoke_parts() -> list[Path]:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    builders = {
        "m022_prop_bund_clocktower_2x2": make_m022_prop_bund_clocktower_2x2,
        "m022_prop_artdeco_crown_2x1": make_m022_prop_artdeco_crown_2x1,
        "m022_win_shikumen_bay_2x1": make_m022_win_shikumen_bay_2x1,
        "m022_door_bund_arch_2x1": make_m022_door_bund_arch_2x1,
        "m022_sign_shanghai_marquee_2x1": make_m022_sign_shanghai_marquee_2x1,
        "m022_prop_plane_planter_2x1": make_m022_prop_plane_planter_2x1,
    }
    saved: list[Path] = []
    for name, fn in builders.items():
        im = fn()
        saved.append(save_modern_part(im, PARTS_DIR / f"{name}.png", check_dark0=True))
    return saved


# ---------------------------------------------------------------------------
# Stamp Helpers (Clean, Composable, Zero Floating Parts)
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


# ---------------------------------------------------------------------------
# 20 Distinct Shanghai Shikumen & Bund Concession-Style Buildings
# ---------------------------------------------------------------------------

def build_specs() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Classic red-grey brick shikumen rowhouse (8x7)
    buildings.append({
        "id": "m022_shikumen_rowhouse",
        "nameKo": "상하이 스쿠먼 적회벽돌 주택",
        "nameEn": "Classic Red-Grey Brick Shikumen Rowhouse",
        "category": "residential",
        "style": "cn-shikumen",
        "interior": "house",
        "width": 8,
        "height": 7,
        "doorEvents": [{"x": 3, "y": 6, "w": 2, "h": 1}],
        "tags": ["스쿠먼", "석고문", "상하이", "적벽돌", "리농", "주택", "shikumen", "shanghai", "rowhouse", "brick"],
        "stamps": [
            *sloped_roof("cn_roof_grey", 0, 0, 8, 3),
            *wall_rows("cn_wall_shikumen", 0, 3, 7, 8, ground_row=True),
            p("m022_win_shikumen_bay_2x1", 1, 4),
            p("m022_win_shikumen_bay_2x1", 5, 4),
            p("cn_prop_lanterns_2x1", 3, 5),
            p("cn_win_lattice", 1, 6),
            p("cn_door_shikumen_2x1", 3, 6),
            p("cn_win_lattice", 6, 6),
        ],
    })

    # 2. Xintiandi renovated cafe shikumen (9x7)
    buildings.append({
        "id": "m022_xintiandi_cafe",
        "nameKo": "신톈디 리노베이션 스쿠먼 카페",
        "nameEn": "Xintiandi Renovated Cafe Shikumen",
        "category": "cafe",
        "style": "cn-shikumen",
        "interior": "cafe",
        "width": 9,
        "height": 7,
        "doorEvents": [{"x": 2, "y": 6, "w": 2, "h": 1}],
        "tags": ["신톈디", "스쿠먼", "카페", "상하이", "테라스", "xintiandi", "shikumen", "cafe", "terrace"],
        "stamps": [
            # Left classic shikumen gabled house (0..6) + right renovated garden-deck glass wing (6..9)
            *sloped_roof("cn_roof_grey", 0, 0, 6, 3),
            *wall_rows("cn_wall_shikumen", 0, 3, 7, 6, ground_row=True),
            deck("cn_deck_garden", 6, 1, 3, 2),
            *wall_rows("cn_wall_glass", 6, 3, 7, 3, ground_row=True),
            p("m022_prop_plane_planter_2x1", 6, 1),
            p("m022_win_shikumen_bay_2x1", 1, 4),
            p("cn_win_casement_lit", 4, 4),
            p("cn_win_ribbon", 7, 4),
            p("cn_awning_teal_2x1", 2, 5),
            p("cn_awning_teal_2x1", 6, 5),
            p("cn_win_casement_lit", 1, 6),
            p("cn_door_shikumen_2x1", 2, 6),
            p("cn_win_shop_2x1", 6, 6),
        ],
    })

    # 3. Bund neoclassical granite bank (12x10)
    buildings.append({
        "id": "m022_bund_granite_bank",
        "nameKo": "와이탄 신고전주의 화강암 은행",
        "nameEn": "Bund Neoclassical Granite Bank",
        "category": "civic",
        "style": "cn-bund",
        "interior": "bank",
        "width": 12,
        "height": 10,
        "doorEvents": [{"x": 5, "y": 9, "w": 2, "h": 1}],
        "tags": ["와이탄", "은행", "신고전주의", "화강암", "상하이", "bund", "bank", "neoclassical", "granite"],
        "stamps": [
            deck("gl_deck_conc", 0, 0, 12, 3),
            *wall_rows("gl_wall_sandstone", 0, 3, 10, 12, ground_row=True),
            # Monumental neoclassical dome + Art Deco stone parapets on solid roof
            p("m022_prop_artdeco_crown_2x1", 2, 1),
            p("gl_prop_dome_2x2", 5, 0),
            p("m022_prop_artdeco_crown_2x1", 8, 1),
            # Symmetrical arched upper banking hall windows
            *[p("gl_win_arched", x, 4) for x in (1, 3, 5, 6, 8, 10)],
            *[p("cn_win_arched", x, 6) for x in (1, 3, 5, 6, 8, 10)],
            p("gl_sign_civic_2x1", 5, 8),
            # Ground-floor colonnade & bronze granite portal
            p("cn_prop_arcade_col_1x1", 1, 9),
            p("cn_win_shop_2x1", 2, 9),
            p("cn_prop_arcade_col_1x1", 4, 9),
            p("m022_door_bund_arch_2x1", 5, 9),
            p("cn_prop_arcade_col_1x1", 7, 9),
            p("cn_win_shop_2x1", 8, 9),
            p("cn_prop_arcade_col_1x1", 10, 9),
        ],
    })

    # 4. Art Deco Shanghai apartment block (10x11)
    buildings.append({
        "id": "m022_artdeco_apartment",
        "nameKo": "상하이 아르데코 맨션 아파트",
        "nameEn": "Art Deco Shanghai Apartment Block",
        "category": "residential",
        "style": "cn-artdeco",
        "interior": "apartment",
        "width": 10,
        "height": 11,
        "doorEvents": [{"x": 4, "y": 10, "w": 2, "h": 1}],
        "tags": ["아르데코", "맨션", "아파트", "상하이", "와이탄", "art-deco", "apartment", "shanghai", "mansion"],
        "stamps": [
            # Stepped ziggurat central tower (2..8, roof y=0..2) + setback wings (0..2 & 8..10, roof y=2..3)
            deck("cn_deck_conc", 2, 0, 6, 3),
            *wall_rows("cn_wall_xiaoqu", 2, 3, 9, 6, ground_row=False),
            deck("cn_deck_conc", 0, 2, 2, 2),
            *wall_rows("cn_wall_xiaoqu", 0, 4, 9, 2, ground_row=False),
            deck("cn_deck_conc", 8, 2, 2, 2),
            *wall_rows("cn_wall_xiaoqu", 8, 4, 9, 2, ground_row=False),
            # Rusticated granite lobby podium (y=9..10)
            *wall_rows("gl_wall_sandstone", 0, 9, 11, 10, ground_row=True),
            # Stepped Art Deco sunburst crown grounded on central roof y=1
            p("m022_prop_artdeco_crown_2x1", 4, 1),
            p("cn_prop_hvac", 2, 1),
            p("cn_prop_hvac", 7, 1),
            # Vertical Art Deco window bays & balconies
            p("cn_win_ribbon", 3, 4),
            p("cn_win_ribbon", 4, 4),
            p("cn_win_ribbon", 5, 4),
            p("cn_win_ribbon", 6, 4),
            p("cn_win_balc", 1, 5),
            p("cn_win_casement_lit", 3, 6),
            p("cn_win_casement_lit", 6, 6),
            p("cn_win_balc", 8, 5),
            p("cn_win_balc", 1, 7),
            p("cn_win_ribbon", 4, 6),
            p("cn_win_ribbon", 5, 6),
            p("cn_win_casement_lit", 3, 8),
            p("cn_win_casement_lit", 6, 8),
            p("cn_win_balc", 8, 7),
            p("gl_sign_civic_2x1", 4, 9),
            p("cn_win_shop_2x1", 1, 10),
            p("m022_door_bund_arch_2x1", 4, 10),
            p("cn_win_shop_2x1", 7, 10),
        ],
    })

    # 5. French-concession plane-tree villa (10x8)
    buildings.append({
        "id": "m022_french_concession_villa",
        "nameKo": "프랑스 조계지 플라타너스 빌라",
        "nameEn": "French-Concession Plane-Tree Villa",
        "category": "residential",
        "style": "cn-concession",
        "interior": "villa",
        "width": 10,
        "height": 8,
        "doorEvents": [{"x": 3, "y": 7, "w": 2, "h": 1}],
        "tags": ["프랑스조계지", "조계지", "플라타너스", "빌라", "양옥", "상하이", "french-concession", "villa", "garden"],
        "stamps": [
            # Main terracotta-roofed French villa (0..7) + right garden terrace wing (7..10)
            *sloped_roof("gl_roof_terra", 0, 0, 7, 3),
            *wall_rows("cn_wall_tonglau", 0, 3, 8, 7, ground_row=True),
            deck("cn_deck_garden", 7, 1, 3, 2),
            *wall_rows("cn_wall_tonglau", 7, 3, 8, 3, ground_row=True),
            p("m022_prop_plane_planter_2x1", 7, 1),
            p("m022_win_shikumen_bay_2x1", 1, 4),
            p("m022_win_shikumen_bay_2x1", 4, 4),
            p("cn_win_arched", 8, 4),
            p("cn_win_arched", 1, 6),
            p("cn_win_arched", 5, 6),
            p("cn_win_arched", 8, 6),
            p("gl_awning_teal_2x1", 3, 6),
            p("cn_win_casement_lit", 1, 7),
            p("m022_door_bund_arch_2x1", 3, 7),
            p("cn_win_shop_2x1", 7, 7),
        ],
    })

    # 6. Jazz club brick corner building (8x9)
    buildings.append({
        "id": "m022_jazz_club_corner",
        "nameKo": "올드 상하이 벽돌 재즈 클럽",
        "nameEn": "Jazz Club Brick Corner Building",
        "category": "entertainment",
        "style": "cn-shikumen",
        "interior": "club",
        "width": 8,
        "height": 9,
        "doorEvents": [{"x": 3, "y": 8, "w": 2, "h": 1}],
        "tags": ["재즈클럽", "상하이", "벽돌", "코너", "나이트라이프", "네온", "jazz-club", "shanghai", "brick", "retro"],
        "stamps": [
            deck("cn_deck_tile", 0, 0, 8, 3),
            *wall_rows("cn_wall_shikumen", 0, 3, 9, 8, ground_row=True),
            p("cn_prop_hvac", 1, 1),
            p("m022_prop_artdeco_crown_2x1", 3, 1),
            p("cn_prop_tank", 6, 1),
            p("m022_win_shikumen_bay_2x1", 1, 4),
            p("cn_win_arched", 4, 4),
            p("cn_sign_neon_hk_1x2", 6, 4),
            p("cn_win_casement_lit", 1, 6),
            p("m022_sign_shanghai_marquee_2x1", 3, 6),
            p("cn_awning_red_2x1", 1, 7),
            p("cn_awning_red_2x1", 5, 7),
            p("cn_win_shop_2x1", 1, 8),
            p("m022_door_bund_arch_2x1", 3, 8),
            p("cn_win_shop_2x1", 5, 8),
        ],
    })

    # 7. Luxury boutique shikumen (8x7)
    buildings.append({
        "id": "m022_luxury_boutique_shikumen",
        "nameKo": "신톈디 럭셔리 부티크 스쿠먼",
        "nameEn": "Luxury Boutique Shikumen",
        "category": "commercial",
        "style": "cn-shikumen",
        "interior": "boutique",
        "width": 8,
        "height": 7,
        "doorEvents": [{"x": 3, "y": 6, "w": 2, "h": 1}],
        "tags": ["부티크", "명품", "스쿠먼", "신톈디", "상점", "luxury", "boutique", "shikumen", "flagship"],
        "stamps": [
            *sloped_roof("cn_roof_grey", 0, 0, 8, 3),
            *wall_rows("cn_wall_shikumen", 0, 3, 6, 8, ground_row=False),
            *wall_rows("gl_wall_sandstone", 0, 6, 7, 8, ground_row=True),
            p("m022_win_shikumen_bay_2x1", 1, 4),
            p("m022_win_shikumen_bay_2x1", 5, 4),
            p("m022_sign_shanghai_marquee_2x1", 3, 5),
            p("cn_win_shop_2x1", 1, 6),
            p("cn_door_shikumen_2x1", 3, 6),
            p("cn_win_shop_2x1", 5, 6),
        ],
    })

    # 8. Tailor & qipao shop (6x6)
    buildings.append({
        "id": "m022_tailor_qipao_shop",
        "nameKo": "상하이 맞춤 치파오 양복점",
        "nameEn": "Tailor & Qipao Shop",
        "category": "commercial",
        "style": "cn-shikumen",
        "interior": "shop",
        "width": 6,
        "height": 6,
        "doorEvents": [{"x": 2, "y": 5, "w": 2, "h": 1}],
        "tags": ["치파오", "양복점", "재단사", "스쿠먼", "상하이", "tailor", "qipao", "bespoke", "shop"],
        "stamps": [
            *sloped_roof("cn_roof_crimson", 0, 0, 6, 2),
            *wall_rows("cn_wall_shikumen", 0, 2, 6, 6, ground_row=True),
            p("cn_win_lattice", 1, 3),
            p("m022_win_shikumen_bay_2x1", 2, 3),
            p("cn_win_lattice", 4, 3),
            p("cn_sign_gold_red_2x1", 2, 4),
            p("cn_win_casement_lit", 1, 5),
            p("cn_door_shikumen_2x1", 2, 5),
            p("cn_win_casement_lit", 4, 5),
        ],
    })

    # 9. Bakery & patisserie shikumen (7x7)
    buildings.append({
        "id": "m022_bakery_patisserie",
        "nameKo": "상하이 스쿠먼 베이커리·파티스리",
        "nameEn": "Bakery & Patisserie Shikumen",
        "category": "cafe",
        "style": "cn-concession",
        "interior": "bakery",
        "width": 7,
        "height": 7,
        "doorEvents": [{"x": 4, "y": 6, "w": 2, "h": 1}],
        "tags": ["베이커리", "파티스리", "빵집", "스쿠먼", "조계지", "bakery", "patisserie", "cafe", "shanghai"],
        "stamps": [
            *sloped_roof("gl_roof_terra", 0, 0, 7, 3),
            *wall_rows("cn_wall_shikumen", 0, 3, 5, 7, ground_row=False),
            *wall_rows("cn_wall_tonglau", 0, 5, 7, 7, ground_row=True),
            p("m022_win_shikumen_bay_2x1", 1, 4),
            p("m022_win_shikumen_bay_2x1", 4, 4),
            p("cn_awning_red_2x1", 1, 5),
            p("cn_awning_teal_2x1", 4, 5),
            p("cn_win_shop_2x1", 1, 6),
            p("cn_door_shop_2x1", 4, 6),
        ],
    })

    # 10. Gallery loft shikumen (10x8)
    buildings.append({
        "id": "m022_gallery_loft_shikumen",
        "nameKo": "톈즈팡 스쿠먼 갤러리 로프트",
        "nameEn": "Gallery Loft Shikumen",
        "category": "cultural",
        "style": "cn-shikumen",
        "interior": "gallery",
        "width": 10,
        "height": 8,
        "doorEvents": [{"x": 4, "y": 7, "w": 2, "h": 1}],
        "tags": ["갤러리", "로프트", "톈즈팡", "스쿠먼", "미술관", "gallery", "loft", "art", "shikumen"],
        "stamps": [
            deck("gl_deck_steel", 0, 0, 10, 3),
            *wall_rows("cn_wall_shikumen", 0, 3, 8, 10, ground_row=True),
            p("gl_prop_skylight_2x1", 2, 1),
            p("gl_prop_skylight_2x1", 6, 1),
            p("gl_win_factory_2x1", 1, 4),
            p("gl_win_factory_2x1", 4, 4),
            p("gl_win_factory_2x1", 7, 4),
            p("m022_win_shikumen_bay_2x1", 1, 6),
            p("gl_sign_civic_2x1", 4, 6),
            p("m022_win_shikumen_bay_2x1", 7, 6),
            p("cn_win_shop_2x1", 1, 7),
            p("cn_door_shikumen_2x1", 4, 7),
            p("cn_win_shop_2x1", 7, 7),
        ],
    })

    # 11. Heritage post office (12x9)
    buildings.append({
        "id": "m022_heritage_post_office",
        "nameKo": "상하이 근대 우체국 청사",
        "nameEn": "Heritage Post Office",
        "category": "civic",
        "style": "cn-bund",
        "interior": "post_office",
        "width": 12,
        "height": 9,
        "doorEvents": [{"x": 5, "y": 8, "w": 2, "h": 1}],
        "tags": ["우체국", "근대건축", "와이탄", "공공청사", "시계탑", "post-office", "heritage", "bund", "civic"],
        "stamps": [
            deck("gl_deck_sand", 0, 0, 12, 3),
            *wall_rows("gl_wall_civic_white", 0, 3, 7, 12, ground_row=False),
            *wall_rows("gl_wall_sandstone", 0, 7, 9, 12, ground_row=True),
            # Symmetrical Bund clocktower crown & flanking skylights
            p("gl_prop_skylight_2x1", 2, 1),
            p("m022_prop_bund_clocktower_2x2", 5, 0),
            p("gl_prop_skylight_2x1", 8, 1),
            # Classical arched post office hall facade
            *[p("gl_win_arched", x, 4) for x in (1, 3, 5, 6, 8, 10)],
            *[p("cn_win_arched", x, 6) for x in (1, 3, 5, 6, 8, 10)],
            p("gl_sign_civic_2x1", 5, 7),
            p("cn_prop_arcade_col_1x1", 1, 8),
            p("cn_win_shop_2x1", 2, 8),
            p("cn_prop_arcade_col_1x1", 4, 8),
            p("m022_door_bund_arch_2x1", 5, 8),
            p("cn_prop_arcade_col_1x1", 7, 8),
            p("cn_win_shop_2x1", 8, 8),
            p("cn_prop_arcade_col_1x1", 10, 8),
        ],
    })

    # 12. Bund riverfront hotel (12x11)
    buildings.append({
        "id": "m022_bund_riverfront_hotel",
        "nameKo": "와이탄 리버프론트 그랜드 호텔",
        "nameEn": "Bund Riverfront Hotel",
        "category": "hospitality",
        "style": "cn-bund",
        "interior": "hotel",
        "width": 12,
        "height": 11,
        "doorEvents": [{"x": 5, "y": 10, "w": 2, "h": 1}],
        "tags": ["와이탄", "호텔", "평화반점", "그랜드호텔", "리버프론트", "bund", "hotel", "grand-hotel", "art-deco"],
        "stamps": [
            # Central Art Deco Peace Hotel style tower (3..9) + verdigris copper wings (0..3 & 9..12)
            deck("gl_deck_conc", 3, 0, 6, 3),
            *wall_rows("gl_wall_sandstone", 3, 3, 11, 6, ground_row=True),
            *sloped_roof("gl_roof_teal", 0, 2, 3, 2),
            *wall_rows("gl_wall_sandstone", 0, 4, 11, 3, ground_row=True),
            *sloped_roof("gl_roof_teal", 9, 2, 3, 2),
            *wall_rows("gl_wall_sandstone", 9, 4, 11, 3, ground_row=True),
            # Iconic central verdigris copper clocktower pyramid grounded on y=0..1
            p("m022_prop_bund_clocktower_2x2", 5, 0),
            # Upper hotel suites
            *[p("cn_win_casement_lit", x, 4) for x in (4, 5, 6, 7)],
            *[p("gl_win_arched", x, 6) for x in (1, 4, 5, 6, 7, 10)],
            *[p("cn_win_casement_lit", x, 8) for x in (1, 4, 5, 6, 7, 10)],
            p("m022_sign_shanghai_marquee_2x1", 5, 9),
            p("cn_win_shop_2x1", 1, 10),
            p("cn_prop_arcade_col_1x1", 3, 10),
            p("m022_door_bund_arch_2x1", 5, 10),
            p("cn_prop_arcade_col_1x1", 8, 10),
            p("cn_win_shop_2x1", 9, 10),
        ],
    })

    # 13. Twin-portal shikumen lane block (12x7)
    buildings.append({
        "id": "m022_twin_portal_shikumen",
        "nameKo": "리농 쌍문 스쿠먼 연립주택",
        "nameEn": "Twin-Portal Shikumen Lane Block",
        "category": "residential",
        "style": "cn-shikumen",
        "interior": "house",
        "width": 12,
        "height": 7,
        "doorEvents": [
            {"x": 2, "y": 6, "w": 2, "h": 1},
            {"x": 8, "y": 6, "w": 2, "h": 1},
        ],
        "tags": ["리농", "스쿠먼", "연립주택", "쌍문", "골목", "상하이", "shikumen", "lilong", "twin-portal", "lane"],
        "stamps": [
            # Left & right grey-tile shikumen rowhouse units divided by central stone party-wall parapet
            *sloped_roof("cn_roof_grey", 0, 0, 5, 3),
            *wall_rows("cn_wall_shikumen", 0, 3, 7, 5, ground_row=True),
            deck("cn_deck_tile", 5, 0, 2, 3),
            *wall_rows("gl_wall_sandstone", 5, 3, 7, 2, ground_row=True),
            *sloped_roof("cn_roof_grey", 7, 0, 5, 3),
            *wall_rows("cn_wall_shikumen", 7, 3, 7, 5, ground_row=True),
            p("m022_prop_artdeco_crown_2x1", 5, 1),
            p("m022_win_shikumen_bay_2x1", 1, 4),
            p("cn_win_casement_lit", 3, 4),
            p("cn_win_casement_lit", 8, 4),
            p("m022_win_shikumen_bay_2x1", 9, 4),
            p("cn_prop_lanterns_2x1", 2, 5),
            p("cn_prop_lanterns_2x1", 8, 5),
            p("cn_win_lattice", 1, 6),
            p("cn_door_shikumen_2x1", 2, 6),
            p("cn_win_lattice", 5, 6),
            p("cn_win_lattice", 6, 6),
            p("cn_door_shikumen_2x1", 8, 6),
            p("cn_win_lattice", 10, 6),
        ],
    })

    # 14. Vintage cinema theater (12x10)
    buildings.append({
        "id": "m022_vintage_cinema",
        "nameKo": "올드 상하이 아르데코 극장",
        "nameEn": "Vintage Cinema Theater",
        "category": "entertainment",
        "style": "cn-artdeco",
        "interior": "cinema",
        "width": 12,
        "height": 10,
        "doorEvents": [
            {"x": 2, "y": 9, "w": 2, "h": 1},
            {"x": 8, "y": 9, "w": 2, "h": 1},
        ],
        "tags": ["극장", "영화관", "아르데코", "올드상하이", "네온", "cinema", "theater", "vintage", "art-deco"],
        "stamps": [
            deck("cn_deck_conc", 0, 0, 12, 3),
            *wall_rows("cn_wall_tonglau", 0, 3, 7, 12, ground_row=False),
            *wall_rows("cn_wall_shikumen", 0, 7, 10, 12, ground_row=True),
            p("gl_prop_penthouse_2x2", 1, 0),
            p("m022_prop_artdeco_crown_2x1", 5, 1),
            p("cn_prop_hvac", 9, 1),
            # Grand movie palace signage & symmetrical vertical Shanghai neon blades
            p("m022_sign_shanghai_marquee_2x1", 5, 4),
            p("cn_sign_neon_hk_1x2", 1, 5),
            p("cn_sign_neon_teal_1x2", 10, 5),
            *[p("cn_win_ribbon", x, 6) for x in (3, 4, 5, 6, 7, 8)],
            p("cn_awning_red_2x1", 2, 8),
            p("m022_sign_shanghai_marquee_2x1", 5, 8),
            p("cn_awning_red_2x1", 8, 8),
            p("m022_door_bund_arch_2x1", 2, 9),
            p("cn_win_shop_2x1", 5, 9),
            p("m022_door_bund_arch_2x1", 8, 9),
        ],
    })

    # 15. Rooftop-garden shikumen bistro (9x8)
    buildings.append({
        "id": "m022_rooftop_shikumen_bistro",
        "nameKo": "루프탑 가든 스쿠먼 비스트로",
        "nameEn": "Rooftop-Garden Shikumen Bistro",
        "category": "restaurant",
        "style": "cn-shikumen",
        "interior": "bistro",
        "width": 9,
        "height": 8,
        "doorEvents": [{"x": 3, "y": 7, "w": 2, "h": 1}],
        "tags": ["루프탑", "가든", "비스트로", "스쿠먼", "레스토랑", "신톈디", "rooftop-garden", "bistro", "shikumen"],
        "stamps": [
            deck("cn_deck_garden", 0, 0, 9, 3),
            *wall_rows("cn_wall_shikumen", 0, 3, 8, 9, ground_row=True),
            # Plane-tree rooftop planters flanking skylight
            p("m022_prop_plane_planter_2x1", 1, 1),
            p("gl_prop_skylight_2x1", 3, 1),
            p("m022_prop_plane_planter_2x1", 6, 1),
            # Warm sunlit bistro facade
            p("m022_win_shikumen_bay_2x1", 1, 4),
            p("cn_win_arched", 4, 4),
            p("m022_win_shikumen_bay_2x1", 6, 4),
            p("cn_prop_lanterns_2x1", 1, 6),
            p("m022_sign_shanghai_marquee_2x1", 3, 6),
            p("cn_awning_red_2x1", 6, 6),
            p("cn_win_shop_2x1", 1, 7),
            p("cn_door_shikumen_2x1", 3, 7),
            p("cn_win_shop_2x1", 6, 7),
        ],
    })

    # 16. Colonial customs house (13x11)
    buildings.append({
        "id": "m022_colonial_customs_house",
        "nameKo": "와이탄 강해관 시계탑 세관",
        "nameEn": "Colonial Customs House",
        "category": "civic",
        "style": "cn-bund",
        "interior": "government",
        "width": 13,
        "height": 11,
        "doorEvents": [
            {"x": 4, "y": 10, "w": 2, "h": 1},
            {"x": 7, "y": 10, "w": 2, "h": 1},
        ],
        "tags": ["세관", "강해관", "시계탑", "와이탄", "근대건축", "랜드마크", "customs-house", "clocktower", "bund"],
        "stamps": [
            # Tall central customs clocktower volume (3..10, roof y=0..2) + symmetrical granite wings (0..3 & 10..13, roof y=2..3)
            deck("gl_deck_sand", 3, 0, 7, 3),
            *wall_rows("gl_wall_sandstone", 3, 3, 11, 7, ground_row=True),
            deck("gl_deck_conc", 0, 2, 3, 2),
            *wall_rows("gl_wall_sandstone", 0, 4, 11, 3, ground_row=True),
            deck("gl_deck_conc", 10, 2, 3, 2),
            *wall_rows("gl_wall_sandstone", 10, 4, 11, 3, ground_row=True),
            # Iconic Bund Customs clocktower + Art Deco flank crests
            p("m022_prop_artdeco_crown_2x1", 3, 1),
            p("m022_prop_bund_clocktower_2x2", 5, 0),
            p("m022_prop_artdeco_crown_2x1", 8, 1),
            # Monumental neoclassical window rhythm
            *[p("gl_win_arched", x, 4) for x in (4, 6, 8)],
            *[p("cn_win_arched", x, 6) for x in (1, 4, 6, 8, 11)],
            *[p("gl_win_arched", x, 8) for x in (1, 4, 6, 8, 11)],
            p("gl_sign_civic_2x1", 5, 9),
            # Ceremonial twin arched portals & granite colonnade
            p("cn_prop_arcade_col_1x1", 1, 10),
            p("cn_win_casement_lit", 2, 10),
            p("m022_door_bund_arch_2x1", 4, 10),
            p("cn_prop_arcade_col_1x1", 6, 10),
            p("m022_door_bund_arch_2x1", 7, 10),
            p("cn_win_casement_lit", 10, 10),
            p("cn_prop_arcade_col_1x1", 11, 10),
        ],
    })

    # 17. Bookshop & tea lounge (8x7)
    buildings.append({
        "id": "m022_bookshop_tea_lounge",
        "nameKo": "조계지 고서점·찻집 라운지",
        "nameEn": "Bookshop & Tea Lounge",
        "category": "cultural",
        "style": "cn-shikumen",
        "interior": "bookshop",
        "width": 8,
        "height": 7,
        "doorEvents": [{"x": 3, "y": 6, "w": 2, "h": 1}],
        "tags": ["서점", "찻집", "티라운지", "조계지", "스쿠먼", "bookshop", "tea-lounge", "culture", "shanghai"],
        "stamps": [
            *sloped_roof("cn_roof_crimson", 0, 0, 8, 3),
            *wall_rows("cn_wall_hutong", 0, 3, 7, 8, ground_row=True),
            p("m022_win_shikumen_bay_2x1", 1, 4),
            p("cn_win_lattice", 3, 4),
            p("cn_win_lattice", 4, 4),
            p("m022_win_shikumen_bay_2x1", 5, 4),
            p("cn_prop_lanterns_2x1", 1, 5),
            p("cn_sign_gold_red_2x1", 3, 5),
            p("cn_prop_lanterns_2x1", 5, 5),
            p("cn_win_shop_2x1", 1, 6),
            p("cn_door_crimson_2x1", 3, 6),
            p("cn_win_shop_2x1", 5, 6),
        ],
    })

    # 18. Watchmaker arcade block (10x8)
    buildings.append({
        "id": "m022_watchmaker_arcade",
        "nameKo": "난징루 시계방 아케이드 상가",
        "nameEn": "Watchmaker Arcade Block",
        "category": "commercial",
        "style": "cn-bund",
        "interior": "shop",
        "width": 10,
        "height": 8,
        "doorEvents": [{"x": 5, "y": 7, "w": 2, "h": 1}],
        "tags": ["시계방", "아케이드", "난징루", "기루", "상가", "상하이", "watchmaker", "arcade", "commercial"],
        "stamps": [
            *sloped_roof("gl_roof_teal", 0, 0, 10, 3),
            *wall_rows("gl_wall_civic_white", 0, 3, 8, 10, ground_row=True),
            p("m022_prop_artdeco_crown_2x1", 4, 1),
            p("cn_win_arched", 1, 4),
            p("cn_win_arched", 3, 4),
            p("cn_win_arched", 5, 4),
            p("cn_win_arched", 7, 4),
            p("cn_sign_neon_teal_1x2", 8, 4),
            p("m022_sign_shanghai_marquee_2x1", 4, 5),
            p("cn_awning_teal_2x1", 2, 6),
            p("cn_prop_arcade_col_1x1", 1, 7),
            p("cn_win_shop_2x1", 2, 7),
            p("cn_prop_arcade_col_1x1", 4, 7),
            p("m022_door_bund_arch_2x1", 5, 7),
            p("cn_prop_arcade_col_1x1", 8, 7),
        ],
    })

    # 19. Grand Shanghai mansion (12x9)
    buildings.append({
        "id": "m022_grand_shanghai_mansion",
        "nameKo": "상하이 구조계 대저택 양옥",
        "nameEn": "Grand Shanghai Mansion",
        "category": "residential",
        "style": "cn-concession",
        "interior": "mansion",
        "width": 12,
        "height": 9,
        "doorEvents": [{"x": 5, "y": 8, "w": 2, "h": 1}],
        "tags": ["대저택", "양옥", "공관", "프랑스조계지", "상하이", "grand-mansion", "estate", "shanghai", "villa"],
        "stamps": [
            # Grand crimson-roofed central villa (3..9) + symmetrical garden terrace loggias (0..3 & 9..12)
            *sloped_roof("cn_roof_crimson", 3, 0, 6, 3),
            *wall_rows("cn_wall_tonglau", 3, 3, 7, 6, ground_row=False),
            deck("cn_deck_garden", 0, 2, 3, 2),
            *wall_rows("cn_wall_tonglau", 0, 4, 7, 3, ground_row=False),
            deck("cn_deck_garden", 9, 2, 3, 2),
            *wall_rows("cn_wall_tonglau", 9, 4, 7, 3, ground_row=False),
            # Unified granite estate ground floor (y=7..8)
            *wall_rows("gl_wall_sandstone", 0, 7, 9, 12, ground_row=True),
            # Plane-tree garden terrace planters grounded on side decks y=2
            p("m022_prop_plane_planter_2x1", 1, 2),
            p("m022_prop_plane_planter_2x1", 9, 2),
            # Noble upper bay windows & arched estate openings
            p("m022_win_shikumen_bay_2x1", 4, 4),
            p("m022_win_shikumen_bay_2x1", 6, 4),
            p("gl_win_arched", 1, 5),
            p("gl_win_arched", 4, 6),
            p("gl_win_arched", 7, 6),
            p("gl_win_arched", 10, 5),
            p("cn_prop_arcade_col_1x1", 1, 8),
            p("m022_win_shikumen_bay_2x1", 2, 8),
            p("cn_prop_arcade_col_1x1", 4, 8),
            p("m022_door_bund_arch_2x1", 5, 8),
            p("cn_prop_arcade_col_1x1", 7, 8),
            p("m022_win_shikumen_bay_2x1", 8, 8),
            p("cn_prop_arcade_col_1x1", 10, 8),
        ],
    })

    # 20. Bund landmark hall (13x11)
    buildings.append({
        "id": "m022_bund_landmark_hall",
        "nameKo": "와이탄 돔 랜드마크 회관",
        "nameEn": "Bund Landmark Hall",
        "category": "cultural",
        "style": "cn-bund",
        "interior": "landmark_hall",
        "width": 13,
        "height": 11,
        "doorEvents": [
            {"x": 3, "y": 10, "w": 2, "h": 1},
            {"x": 8, "y": 10, "w": 2, "h": 1},
        ],
        "tags": ["와이탄", "랜드마크", "회관", "돔", "신고전주의", "상하이", "bund", "landmark", "rotunda", "hall"],
        "stamps": [
            deck("gl_deck_conc", 0, 0, 13, 3),
            *wall_rows("gl_wall_sandstone", 0, 3, 7, 13, ground_row=False),
            *wall_rows("gl_wall_civic_white", 0, 7, 11, 13, ground_row=True),
            # Monumental neoclassical Bund dome flanked by Art Deco crests & skylights
            p("m022_prop_artdeco_crown_2x1", 2, 1),
            p("gl_prop_dome_2x2", 5, 0),
            p("m022_prop_artdeco_crown_2x1", 9, 1),
            # Grand tri-tier Bund neoclassical facade
            *[p("gl_win_arched", x, 4) for x in (1, 3, 5, 7, 9, 11)],
            p("m022_win_shikumen_bay_2x1", 1, 6),
            *[p("gl_win_arched", x, 6) for x in (5, 6, 7)],
            p("m022_win_shikumen_bay_2x1", 10, 6),
            *[p("cn_win_arched", x, 8) for x in (1, 3, 9, 11)],
            p("gl_sign_civic_2x1", 5, 8),
            # Ceremonial colonnade & twin Bund bronze portals
            p("cn_prop_arcade_col_1x1", 1, 10),
            p("m022_door_bund_arch_2x1", 3, 10),
            p("cn_prop_arcade_col_1x1", 5, 10),
            p("cn_win_arched", 6, 10),
            p("cn_prop_arcade_col_1x1", 7, 10),
            p("m022_door_bund_arch_2x1", 8, 10),
            p("cn_prop_arcade_col_1x1", 11, 10),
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
