"""Pack `m064_kp_state_shops` — 북한 국영백화점·기와식당·상점 20종 (Global Modern 2,000).

Generates 6 bespoke 16px modular architectural parts (`m064_*`) into:
  tiledata/modern-city/global2000/packs/m064_kp_state_shops/parts/
and compiles 20 distinct Pyongyang & provincial state department stores, Okryugwan-style
glazed jade-green giwa noodle pavilions, banquet halls, and retro service shops via
`build_modern_pack(...)` into:
  tiledata/modern-city/global2000/packs/m064_kp_state_shops/

Strictly architectural — zero political portraits, zero real slogans.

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

PACK_ID = "m064_kp_state_shops"
PACK_CODE = "m064"
REGION = "kp"
PACK_TITLE = "북한 국영백화점·기와식당·상점 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# 6 Bespoke Architectural Modular Parts (`m064_*`)
# ---------------------------------------------------------------------------

def make_m064_prop_giwa_pavilion_2x2() -> Image.Image:
    """32x32 Okryugwan-inspired jade-green glazed cheonggiwa pavilion lantern belvedere."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    m_out = rc("midori", 0)
    m_dk = rc("midori", 1)
    m_lo = rc("midori", 2)
    m_md = rc("midori", 4)
    m_hi = rc("midori", 6)
    m_top = rc("midori", 7)
    w_out = rc("white", 0)
    w_md = rc("white", 3)
    w_hi = rc("white", 5)
    w_top = rc("white", 6)
    cr_lo = rc("cream", 2)
    cr_md = rc("cream", 4)
    cr_hi = rc("cream", 6)
    st_out = rc("stone", 0)
    st_lo = rc("stone", 2)
    st_md = rc("stone", 4)
    yl_md = rc("yellow", 3)
    yl_hi = rc("yellow", 5)
    or_md = rc("orange", 3)
    cd_lo = rc("cedar", 1)
    cd_md = rc("cedar", 3)

    # 1. Whitewashed yongmaru ridge cap & brass finial knob (y=1..5)
    _fill(im, 14, 1, 18, 3, st_out)
    _set(im, 15, 1, yl_hi)
    _set(im, 16, 1, yl_md)
    _fill(im, 9, 3, 23, 5, w_out)
    _fill(im, 10, 3, 22, 4, w_top)
    _fill(im, 10, 4, 22, 5, w_hi)
    # Upturned ridge end-caps (mangwa)
    _set(im, 8, 2, w_out)
    _set(im, 9, 2, w_top)
    _set(im, 23, 2, w_out)
    _set(im, 22, 2, w_hi)

    # 2. Sweeping curved glazed jade-green cheonggiwa roof (y=5..14)
    roof_spans = [
        (5, 8, 24),
        (6, 7, 25),
        (7, 6, 26),
        (8, 5, 27),
        (9, 4, 28),
        (10, 3, 29),
        (11, 2, 30),
        (12, 1, 31),
        (13, 2, 30),
    ]
    for y, x0, x1 in roof_spans:
        _fill(im, x0, y, x1, y + 1, m_out)
        for x in range(x0 + 1, x1 - 1):
            rib = (x - 16) % 3 == 0
            if y >= 12:
                col = m_hi if rib else m_lo
            elif x < 14:
                col = m_top if rib else m_hi
            elif x < 20:
                col = m_hi if rib else m_md
            else:
                col = m_md if rib else m_dk
            _set(im, x, y, col)
    # Upturned jade eave corner tips
    _set(im, 1, 11, m_out)
    _set(im, 2, 11, m_top)
    _set(im, 30, 11, m_out)
    _set(im, 29, 11, m_hi)

    # 3. Carved cream-granite beam cornice & warm lit hanji pavilion gallery (y=14..26)
    _fill(im, 4, 14, 28, 16, st_out)
    _fill(im, 5, 14, 27, 15, m_hi)
    _fill(im, 5, 15, 27, 16, cr_hi)

    _fill(im, 5, 16, 27, 26, st_out)
    _fill(im, 6, 16, 26, 26, cr_md)
    # Warm backlit wooden lattice pavilion screen bays
    for bx0, bx1 in ((8, 14), (18, 24)):
        _fill(im, bx0, 17, bx1, 25, cd_lo)
        _fill(im, bx0 + 1, 18, bx1 - 1, 24, yl_hi)
        _fill(im, bx0 + 1, 21, bx1 - 1, 24, or_md)
        # Fine wooden mullion cross
        _fill(im, (bx0 + bx1) // 2, 18, (bx0 + bx1) // 2 + 1, 24, cd_md)
        _fill(im, bx0 + 1, 20, bx1 - 1, 21, cd_md)
    # Central luminous double-screen bay
    _fill(im, 14, 17, 18, 25, cd_lo)
    _fill(im, 15, 18, 17, 24, yl_hi)
    _set(im, 15, 20, cd_md)
    _set(im, 16, 20, cd_md)
    # Crisp vertical granite pillars
    for px in (6, 13, 18, 24):
        _fill(im, px, 16, px + 2, 26, w_hi if px < 16 else w_md)
        _fill(im, px, 16, px + 1, 26, w_top if px < 16 else w_hi)

    # 4. Grounded stepped granite terrace plinth (y=26..32)
    _fill(im, 3, 26, 29, 32, st_out)
    _fill(im, 4, 26, 28, 27, w_top)
    _fill(im, 4, 27, 28, 30, cr_hi)
    _fill(im, 4, 30, 28, 31, st_md)
    for rx in (7, 12, 19, 24):
        _fill(im, rx, 27, rx + 1, 31, st_lo)
    _fill(im, 4, 31, 28, 32, cr_lo)
    return im


def make_m064_prop_dept_clock_2x2() -> Image.Image:
    """32x32 Pyongyang state department store monumental granite & pastel-teal clock crown."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    st_out = rc("stone", 0)
    st_lo = rc("stone", 2)
    st_md = rc("stone", 4)
    cr_lo = rc("cream", 2)
    cr_md = rc("cream", 4)
    cr_hi = rc("cream", 6)
    wh_hi = rc("white", 5)
    wh_top = rc("white", 6)
    tl_dk = rc("teal", 1)
    tl_lo = rc("teal", 2)
    tl_md = rc("teal", 4)
    tl_hi = rc("teal", 5)
    yl_lo = rc("yellow", 2)
    yl_md = rc("yellow", 3)
    yl_hi = rc("yellow", 5)
    nv_dk = rc("navy", 0)
    nv_md = rc("navy", 2)

    # 1. Abstract geometric architectural spire needle (y=1..6 — zero symbols)
    _fill(im, 15, 1, 17, 6, st_out)
    _set(im, 15, 1, yl_hi)
    _set(im, 16, 2, yl_md)
    _fill(im, 14, 4, 18, 6, yl_lo)
    _fill(im, 15, 4, 17, 5, yl_hi)

    # 2. Stepped modernist granite & pastel-teal crown cornice (y=6..12)
    _fill(im, 9, 6, 23, 9, st_out)
    _fill(im, 10, 7, 22, 8, wh_top)
    _fill(im, 10, 8, 22, 9, tl_md)
    _fill(im, 6, 9, 26, 12, st_out)
    _fill(im, 7, 10, 25, 11, wh_top)
    _fill(im, 7, 11, 25, 12, cr_hi)

    # 3. Main fluted granite clock housing with pastel-teal side fins (y=12..26)
    _fill(im, 5, 12, 27, 26, st_out)
    _fill(im, 6, 12, 26, 26, cr_hi)
    _fill(im, 6, 12, 10, 26, wh_top)
    _fill(im, 22, 12, 26, 26, cr_md)
    # Flanking pastel-teal ribbed vertical louvers
    for fx in (7, 23):
        _fill(im, fx, 14, fx + 2, 24, tl_dk)
        for fy in range(15, 24):
            _set(im, fx, fy, tl_hi if fy % 2 == 0 else tl_md)
            _set(im, fx + 1, fy, tl_lo if fy % 2 == 0 else tl_dk)

    # 4. Illuminated department store circular clock dial (x=11..21, y=13..24)
    _fill(im, 12, 13, 20, 24, st_out)
    _fill(im, 11, 14, 21, 23, st_out)
    _fill(im, 12, 14, 20, 23, wh_top)
    _fill(im, 12, 14, 20, 15, cr_md)
    # Brass cardinal markers & 10:10 clock hands
    for tx, ty in ((15, 14), (16, 14), (15, 22), (16, 22), (12, 18), (19, 18)):
        _set(im, tx, ty, yl_md)
    _set(im, 15, 18, nv_dk)
    _set(im, 16, 18, nv_dk)
    _set(im, 14, 17, nv_md)
    _set(im, 13, 16, nv_dk)
    _set(im, 17, 17, nv_md)
    _set(im, 18, 16, nv_dk)

    # 5. Grounded stepped granite base plinth (y=26..32)
    _fill(im, 3, 26, 29, 32, st_out)
    _fill(im, 4, 26, 28, 27, wh_top)
    _fill(im, 4, 27, 28, 30, wh_hi)
    _fill(im, 4, 30, 28, 31, st_md)
    for px in (7, 15, 23):
        _fill(im, px, 27, px + 2, 31, st_lo)
    _fill(im, 4, 31, 28, 32, cr_lo)
    return im


def make_m064_win_dept_display_2x1() -> Image.Image:
    """32x16 State department store illuminated ground-floor commercial display vitrine."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("stone", 0)
    st_lo = rc("stone", 2)
    cr_md = rc("cream", 4)
    cr_hi = rc("cream", 6)
    wh_top = rc("white", 6)
    gl_dk = rc("glass", 1)
    gl_md = rc("glass", 3)
    gl_hi = rc("glass", 5)
    gl_lt = rc("glass", 6)
    yl_md = rc("yellow", 3)
    yl_hi = rc("yellow", 5)
    tl_md = rc("teal", 4)
    pk_md = rc("pink", 4)
    or_md = rc("orange", 4)

    # Granite & brass outer frame
    _fill(im, 1, 1, 31, 15, st_out)
    _fill(im, 2, 2, 30, 14, cr_hi)
    # Recessed display glass cavity
    _fill(im, 3, 3, 29, 13, gl_dk)
    _fill(im, 4, 4, 28, 12, gl_md)
    # Warm backlit upper canopy strip inside showcase
    _fill(im, 4, 4, 28, 5, yl_hi)
    # Abstract interior merchandise & shelf silhouettes behind glass
    _fill(im, 5, 9, 11, 12, cr_md)
    _fill(im, 6, 7, 8, 9, pk_md)
    _fill(im, 9, 8, 11, 9, tl_md)
    _fill(im, 14, 10, 19, 12, cr_md)
    _fill(im, 15, 7, 18, 10, or_md)
    _fill(im, 22, 9, 27, 12, cr_md)
    _fill(im, 23, 7, 25, 9, tl_md)
    _fill(im, 25, 8, 27, 9, yl_md)
    # Crisp vertical brass mullion dividers + diagonal glass catchlights
    _fill(im, 12, 3, 13, 13, yl_md)
    _fill(im, 20, 3, 21, 13, yl_md)
    for gx, gy in ((5, 5), (6, 6), (7, 5), (14, 5), (15, 6), (23, 5), (24, 6)):
        _set(im, gx, gy, gl_lt if (gx + gy) % 2 == 0 else gl_hi)
    # Granite window sill ledge
    _fill(im, 1, 13, 31, 15, st_out)
    _fill(im, 2, 13, 30, 14, wh_top)
    _fill(im, 2, 14, 30, 15, st_lo)
    return im


def make_m064_door_giwa_portal_2x1() -> Image.Image:
    """32x16 Okryugwan / Korean banquet hall jade-lintel & carved wood double entrance."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    m_out = rc("midori", 0)
    m_lo = rc("midori", 2)
    m_md = rc("midori", 4)
    m_hi = rc("midori", 6)
    st_out = rc("stone", 0)
    st_lo = rc("stone", 2)
    st_md = rc("stone", 4)
    cr_md = rc("cream", 4)
    cr_hi = rc("cream", 6)
    wh_top = rc("white", 6)
    wd_out = rc("darkwood", 0)
    wd_dk = rc("wood", 1)
    wd_md = rc("wood", 3)
    wd_hi = rc("wood", 5)
    yl_md = rc("yellow", 3)
    yl_hi = rc("yellow", 5)
    or_md = rc("orange", 4)

    # Jade-green glazed ceramic portal lintel (y=0..3)
    _fill(im, 1, 0, 31, 3, m_out)
    _fill(im, 2, 1, 30, 2, m_hi)
    for rx in range(3, 29, 3):
        _set(im, rx, 1, m_md)
        _set(im, rx, 2, m_lo)

    # Flanking carved granite portal pilasters (x=1..5 and x=27..31)
    _fill(im, 1, 3, 31, 16, st_out)
    _fill(im, 2, 3, 5, 14, cr_hi)
    _fill(im, 2, 3, 3, 14, wh_top)
    _fill(im, 27, 3, 30, 14, cr_md)
    _fill(im, 27, 3, 28, 14, cr_hi)

    # Recessed dark timber double doors (x=5..27, y=3..14)
    _fill(im, 5, 3, 27, 14, wd_out)
    _fill(im, 6, 4, 15, 14, wd_md)
    _fill(im, 17, 4, 26, 14, wd_md)
    # Warm backlit Korean geometric lattice upper panes
    for dx0 in (7, 18):
        _fill(im, dx0, 5, dx0 + 7, 10, wd_dk)
        _fill(im, dx0 + 1, 6, dx0 + 6, 9, yl_hi)
        _fill(im, dx0 + 1, 8, dx0 + 6, 9, or_md)
        # Lattice cross-bars
        _fill(im, dx0 + 3, 6, dx0 + 4, 9, wd_md)
        _fill(im, dx0 + 1, 7, dx0 + 6, 8, wd_hi)
        # Lower wood carved panel inset
        _fill(im, dx0 + 1, 11, dx0 + 6, 13, wd_dk)
        _fill(im, dx0 + 2, 11, dx0 + 5, 12, wd_hi)
    # Center seam & twin brass door pull handles
    _fill(im, 15, 4, 17, 14, wd_out)
    _fill(im, 14, 10, 15, 12, yl_hi)
    _fill(im, 17, 10, 18, 12, yl_md)

    # Grounded granite entrance steps (y=14..16, flush to bottom)
    _fill(im, 1, 14, 31, 16, st_out)
    _fill(im, 2, 14, 30, 15, wh_top)
    _fill(im, 2, 15, 30, 16, st_md)
    for sx in (6, 16, 25):
        _set(im, sx, 15, st_lo)
    return im


def make_m064_awning_state_shop_2x1() -> Image.Image:
    """32x16 Retro Pyongyang pastel mint-teal & cream striped commercial canopy awning."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("stone", 0)
    st_md = rc("steel", 4)
    tl_out = rc("teal", 0)
    tl_lo = rc("teal", 2)
    tl_md = rc("teal", 4)
    tl_hi = rc("teal", 5)
    cr_lo = rc("cream", 2)
    cr_md = rc("cream", 4)
    cr_hi = rc("cream", 6)

    # Top steel mounting rail (y=2..4)
    _fill(im, 1, 2, 31, 4, st_out)
    _fill(im, 2, 3, 30, 4, st_md)

    # Sloped striped canopy body (y=4..12)
    _fill(im, 1, 4, 31, 13, tl_out)
    for y in range(4, 12):
        for x in range(2, 30):
            stripe = ((x - 2) // 4) % 2 == 0
            if y < 6:
                col = tl_hi if stripe else cr_hi
            elif y < 10:
                col = tl_md if stripe else cr_md
            else:
                col = tl_lo if stripe else cr_lo
            _set(im, x, y, col)

    # Scalloped valance fringe (y=12..14)
    for x in range(2, 30):
        stripe = ((x - 2) // 4) % 2 == 0
        scallop = (x - 2) % 4 in (1, 2)
        _set(im, x, 12, tl_md if stripe else cr_md)
        if scallop:
            _set(im, x, 13, tl_lo if stripe else cr_lo)
            _set(im, x, 14, tl_out)
        else:
            _set(im, x, 13, tl_out)
    return im


def make_m064_sign_dept_plaque_2x1() -> Image.Image:
    """32x16 Strictly geometric retro modernist state-store fascia plaque (no text/slogans)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("stone", 0)
    cr_hi = rc("cream", 6)
    wh_top = rc("white", 6)
    yl_lo = rc("yellow", 2)
    yl_md = rc("yellow", 3)
    yl_hi = rc("yellow", 5)
    tl_out = rc("teal", 0)
    tl_dk = rc("teal", 1)
    tl_lo = rc("teal", 2)
    tl_md = rc("teal", 3)

    # Outer architectural bronze & cream beveled frame (x=1..31, y=2..14)
    _fill(im, 1, 2, 31, 14, st_out)
    _fill(im, 2, 3, 30, 13, yl_md)
    _fill(im, 2, 3, 30, 4, yl_hi)
    _fill(im, 2, 12, 30, 13, yl_lo)

    # Deep enameled teal signboard field (x=3..29, y=4..12)
    _fill(im, 3, 4, 29, 12, tl_out)
    _fill(im, 4, 5, 28, 11, tl_dk)
    _fill(im, 4, 5, 28, 6, tl_md)
    _fill(im, 4, 10, 28, 11, tl_lo)

    # Abstract modernist geometric relief bars & corner studs (purely decorative)
    for cx, cy in ((5, 6), (5, 9), (26, 6), (26, 9)):
        _set(im, cx, cy, yl_hi)
    # Symmetrical cream-white abstract dash frieze
    _fill(im, 8, 7, 13, 8, wh_top)
    _fill(im, 14, 7, 18, 8, cr_hi)
    _fill(im, 19, 7, 24, 8, wh_top)
    _fill(im, 10, 9, 22, 10, yl_hi)
    return im


def build_bespoke_parts() -> list[Path]:
    creators = {
        "m064_prop_giwa_pavilion_2x2": make_m064_prop_giwa_pavilion_2x2,
        "m064_prop_dept_clock_2x2": make_m064_prop_dept_clock_2x2,
        "m064_win_dept_display_2x1": make_m064_win_dept_display_2x1,
        "m064_door_giwa_portal_2x1": make_m064_door_giwa_portal_2x1,
        "m064_awning_state_shop_2x1": make_m064_awning_state_shop_2x1,
        "m064_sign_dept_plaque_2x1": make_m064_sign_dept_plaque_2x1,
    }
    saved: list[Path] = []
    for pid, fn in creators.items():
        im = fn()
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


# ---------------------------------------------------------------------------
# 20 Distinct Pyongyang & Provincial State Department Stores,
# Okryugwan-Style Giwa Restaurants & Service Shops
# ---------------------------------------------------------------------------

def build_specs() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Okryugwan-inspired riverside green-giwa grand noodle pavilion (14x10)
    buildings.append({
        "id": "m064_okryugwan_noodle_pavilion",
        "nameKo": "옥류관풍 강변 청기와 대형 냉면관",
        "nameEn": "Okryugwan-Style Riverside Green-Giwa Grand Noodle Pavilion",
        "category": "restaurant",
        "style": "kp-giwa-pavilion",
        "interior": "noodle_hall",
        "width": 14,
        "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 6, "y": 9, "w": 2, "h": 1},
            {"x": 11, "y": 9, "w": 2, "h": 1},
        ],
        "tags": ["옥류관", "냉면관", "청기와", "강변식당", "평양냉면", "대형식당", "okryugwan", "noodle-pavilion", "green-giwa", "riverside", "restaurant"],
        "stamps": [
            # Tall central glazed jade-green giwa dining pavilion (x=3..11, y=0..10)
            *sloped_roof("kp_roof_green", 3, 0, 8, 3),
            *wall_rows("kp_wall_cream", 3, 3, 10, 8, ground_row=True),
            # Flanking stepped riverside banquet wings (x=0..3 and x=11..14, y=2..10)
            *sloped_roof("kp_roof_green", 0, 2, 3, 2),
            *wall_rows("kp_wall_cream", 0, 4, 10, 3, ground_row=True),
            *sloped_roof("kp_roof_green", 11, 2, 3, 2),
            *wall_rows("kp_wall_cream", 11, 4, 10, 3, ground_row=True),
            # Monumental arched banquet gallery windows
            *[p("kp_win_monument_arch", x, 4) for x in (4, 6, 7, 9)],
            p("kp_win_monument_arch", 1, 5),
            p("kp_win_monument_arch", 12, 5),
            p("m064_win_dept_display_2x1", 4, 6),
            p("m064_win_dept_display_2x1", 8, 6),
            p("kp_win_casement_lit", 1, 7),
            p("kp_win_casement_lit", 12, 7),
            p("m064_sign_dept_plaque_2x1", 6, 8),
            # Ground-floor ceremonial colonnade & triple jade-lintel portals
            p("m064_door_giwa_portal_2x1", 1, 9),
            p("kp_win_monument_arch", 4, 9),
            p("m064_door_giwa_portal_2x1", 6, 9),
            p("kp_win_monument_arch", 9, 9),
            p("m064_door_giwa_portal_2x1", 11, 9),
        ],
    })

    # 2. Pyongyang No.1 style state department store (14x10)
    buildings.append({
        "id": "m064_pyongyang_no1_dept_store",
        "nameKo": "평양 제1국영백화점풍 대형 상업청사",
        "nameEn": "Pyongyang No.1 Style State Department Store",
        "category": "commercial",
        "style": "kp-monumental-dept",
        "interior": "department_store",
        "width": 14,
        "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 6, "y": 9, "w": 2, "h": 1},
            {"x": 11, "y": 9, "w": 2, "h": 1},
        ],
        "tags": ["국영백화점", "제1백화점", "평양", "백화점", "상업", "시계탑", "department-store", "state-store", "pyongyang", "commercial"],
        "stamps": [
            # Tall central cream-granite clock atrium (x=4..10, y=0..10)
            deck("kp_deck_cream", 4, 0, 6, 3),
            *wall_rows("kp_wall_cream", 4, 3, 10, 6, ground_row=True),
            # Symmetrical pastel-mint precast commercial wings (x=0..4 and x=10..14, y=2..10)
            deck("kp_deck_teal", 0, 2, 4, 2),
            *wall_rows("kp_wall_mint", 0, 4, 10, 4, ground_row=True),
            deck("kp_deck_teal", 10, 2, 4, 2),
            *wall_rows("kp_wall_mint", 10, 4, 10, 4, ground_row=True),
            # Grounded monumental clock crown + twin skylights on solid deck cells
            p("m064_prop_dept_clock_2x2", 6, 0),
            p("gl_prop_skylight_2x1", 1, 2),
            p("gl_prop_skylight_2x1", 11, 2),
            # Rhythmic department-floor facade windows & decorative architectural mosaic frieze
            *[p("kp_win_monument_arch", x, 4) for x in (5, 6, 7, 8)],
            p("kp_win_ribbon", 1, 5),
            p("kp_win_ribbon", 2, 5),
            p("kp_win_ribbon", 11, 5),
            p("kp_win_ribbon", 12, 5),
            p("kp_prop_mosaic_2x1", 6, 6),
            p("m064_win_dept_display_2x1", 1, 7),
            p("m064_win_dept_display_2x1", 11, 7),
            p("m064_sign_dept_plaque_2x1", 6, 8),
            p("m064_awning_state_shop_2x1", 1, 8),
            p("m064_awning_state_shop_2x1", 11, 8),
            # Triple ground-floor entrances & grand vitrines
            p("kp_door_shop_2x1", 1, 9),
            p("kp_win_monument_arch", 4, 9),
            p("kp_door_colonnade_2x1", 6, 9),
            p("kp_win_monument_arch", 9, 9),
            p("kp_door_shop_2x1", 11, 9),
        ],
    })

    # 3. Neighborhood state grocery store (7x6)
    buildings.append({
        "id": "m064_neighborhood_state_grocery",
        "nameKo": "동네 민트 국영식료품상점",
        "nameEn": "Neighborhood State Grocery Store",
        "category": "commercial",
        "style": "kp-neighborhood-shop",
        "interior": "grocery",
        "width": 7,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
        "tags": ["식료품점", "국영상점", "동네상점", "민트", "grocery", "state-shop", "neighborhood", "mint"],
        "stamps": [
            deck("kp_deck_teal", 0, 0, 7, 2),
            *wall_rows("kp_wall_mint", 0, 2, 6, 7, ground_row=True),
            p("kp_prop_hvac", 5, 0),
            p("kp_win_ribbon", 1, 3),
            p("kp_sign_shop_blue_2x1", 2, 3),
            p("kp_win_ribbon", 5, 3),
            p("m064_awning_state_shop_2x1", 1, 4),
            p("m064_awning_state_shop_2x1", 4, 4),
            p("kp_door_shop_2x1", 1, 5),
            p("m064_win_dept_display_2x1", 4, 5),
        ],
    })

    # 4. Provincial general store (9x7)
    buildings.append({
        "id": "m064_provincial_general_store",
        "nameKo": "지방 슬레이트 지붕 종합상점",
        "nameEn": "Provincial General Store",
        "category": "commercial",
        "style": "kp-provincial-shop",
        "interior": "general_store",
        "width": 9,
        "height": 7,
        "doorEvents": [{"x": 3, "y": 6, "w": 2, "h": 1}],
        "tags": ["종합상점", "지방상점", "국영상점", "슬레이트", "general-store", "provincial", "shop"],
        "stamps": [
            *sloped_roof("kp_roof_slate", 0, 0, 9, 2),
            *wall_rows("kp_wall_cream", 0, 2, 5, 9, ground_row=False),
            *wall_rows("kp_wall_rural", 0, 5, 7, 9, ground_row=True),
            p("kp_win_casement", 1, 3),
            p("kp_win_casement_lit", 2, 3),
            p("kp_sign_civic_red_2x1", 3, 3),
            p("kp_win_casement_lit", 6, 3),
            p("kp_win_casement", 7, 3),
            p("kp_awning_teal_2x1", 1, 5),
            p("kp_awning_teal_2x1", 6, 5),
            p("kp_win_shop_2x1", 1, 6),
            p("kp_door_shop_2x1", 3, 6),
            p("kp_win_shop_2x1", 6, 6),
        ],
    })

    # 5. Soft-drink & ice-cream pavilion (7x6)
    buildings.append({
        "id": "m064_soft_drink_icecream_pavilion",
        "nameKo": "청량음료·에스키모 청기와 정자매점",
        "nameEn": "Soft-Drink & Ice-Cream Pavilion",
        "category": "cafe",
        "style": "kp-pastel-pavilion",
        "interior": "ice_cream_shop",
        "width": 7,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
        "tags": ["청량음료", "아이스크림", "에스키모", "매점", "정자", "청기와", "soft-drink", "ice-cream", "pavilion", "cafe"],
        "stamps": [
            *sloped_roof("kp_roof_green", 0, 0, 7, 2),
            *wall_rows("kp_wall_coral", 0, 2, 6, 7, ground_row=True),
            p("kp_win_casement_lit", 1, 3),
            p("m064_sign_dept_plaque_2x1", 2, 3),
            p("kp_win_casement_lit", 5, 3),
            p("m064_awning_state_shop_2x1", 1, 4),
            p("kp_awning_red_2x1", 4, 4),
            p("kp_door_shop_2x1", 1, 5),
            p("m064_win_dept_display_2x1", 4, 5),
        ],
    })

    # 6. Retro state barbershop & bathhouse (10x8)
    buildings.append({
        "id": "m064_retro_barbershop_bathhouse",
        "nameKo": "복고 국영 이발소·대중목욕탕",
        "nameEn": "Retro State Barbershop & Bathhouse",
        "category": "service",
        "style": "kp-pastel-service",
        "interior": "bathhouse",
        "width": 10,
        "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 6, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["이발소", "목욕탕", "편의봉사", "복고", "민트", "굴뚝", "barbershop", "bathhouse", "retro", "service"],
        "stamps": [
            # Left taller boiler-bathhouse block (x=0..4, y=0..8)
            deck("kp_deck_conc", 0, 0, 4, 2),
            *wall_rows("kp_wall_panel", 0, 2, 8, 4, ground_row=True),
            # Right pastel-mint barbershop parlor wing (x=4..10, y=1..8)
            deck("kp_deck_teal", 4, 1, 6, 2),
            *wall_rows("kp_wall_mint", 4, 3, 8, 6, ground_row=True),
            # Grounded bathhouse chimney, water tank, and rooftop solar heater
            p("kp_prop_chimney", 1, 0),
            p("kp_prop_tank", 2, 0),
            p("kp_prop_solar_2x1", 6, 1),
            # Upper parlor & bathhouse clerestory windows
            p("kp_win_ribbon", 1, 3),
            p("kp_win_ribbon", 2, 3),
            p("kp_win_balc_sym", 5, 4),
            p("kp_win_balc_sym", 7, 4),
            p("kp_win_balc_sym", 8, 4),
            p("kp_sign_shop_blue_2x1", 1, 5),
            p("m064_sign_dept_plaque_2x1", 6, 5),
            p("kp_awning_teal_2x1", 6, 6),
            # Twin entrances: bathhouse + barbershop
            p("kp_door_apt_2x1", 1, 7),
            p("kp_win_casement_lit", 4, 7),
            p("kp_door_shop_2x1", 6, 7),
            p("kp_win_casement_lit", 8, 7),
        ],
    })

    # 7. Foreign-language bookshop (8x8)
    buildings.append({
        "id": "m064_foreign_language_bookshop",
        "nameKo": "외국문도서 서점",
        "nameEn": "Foreign-Language Bookshop",
        "category": "commercial",
        "style": "kp-civic-retail",
        "interior": "bookstore",
        "width": 8,
        "height": 8,
        "doorEvents": [{"x": 3, "y": 7, "w": 2, "h": 1}],
        "tags": ["서점", "외국문서점", "책방", "도서", "국영서점", "bookshop", "bookstore", "library-shop"],
        "stamps": [
            deck("kp_deck_cream", 0, 0, 8, 2),
            *wall_rows("kp_wall_coral", 0, 2, 5, 8, ground_row=False),
            *wall_rows("kp_wall_cream", 0, 5, 8, 8, ground_row=True),
            p("gl_prop_skylight_2x1", 3, 0),
            *[p("kp_win_monument_arch", x, 3) for x in (1, 3, 4, 6)],
            p("kp_sign_shop_blue_2x1", 3, 5),
            p("kp_win_casement_lit", 1, 5),
            p("kp_win_casement_lit", 6, 5),
            p("m064_win_dept_display_2x1", 1, 7),
            p("kp_door_colonnade_2x1", 3, 7),
            p("m064_win_dept_display_2x1", 5, 7),
        ],
    })

    # 8. Bakery & confectionery hall (9x7)
    buildings.append({
        "id": "m064_bakery_confectionery_hall",
        "nameKo": "제과·빵집 과자매대 상점",
        "nameEn": "Bakery & Confectionery Hall",
        "category": "cafe",
        "style": "kp-pastel-bakery",
        "interior": "bakery",
        "width": 9,
        "height": 7,
        "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}],
        "tags": ["제과점", "빵집", "과자점", "베이커리", "기와", "bakery", "confectionery", "pastry", "cafe"],
        "stamps": [
            *sloped_roof("kp_roof_giwa", 0, 0, 9, 2),
            *wall_rows("kp_wall_coral", 0, 2, 5, 9, ground_row=False),
            *wall_rows("kp_wall_cream", 0, 5, 7, 9, ground_row=True),
            p("kp_win_casement_lit", 1, 3),
            p("m064_sign_dept_plaque_2x1", 3, 3),
            p("kp_win_casement_lit", 6, 3),
            p("kp_win_casement_lit", 7, 3),
            p("kp_awning_red_2x1", 1, 5),
            p("m064_awning_state_shop_2x1", 4, 5),
            p("kp_awning_red_2x1", 6, 5),
            p("kp_door_shop_2x1", 1, 6),
            p("m064_win_dept_display_2x1", 4, 6),
            p("kp_win_shop_2x1", 6, 6),
        ],
    })

    # 9. Tailoring & sewing service house (6x7)
    buildings.append({
        "id": "m064_tailoring_sewing_house",
        "nameKo": "피복·양복 재봉편의봉사소",
        "nameEn": "Tailoring & Sewing Service House",
        "category": "service",
        "style": "kp-neighborhood-shop",
        "interior": "tailor_shop",
        "width": 6,
        "height": 7,
        "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}],
        "tags": ["양복점", "재봉소", "피복상점", "편의봉사", "수선", "tailor", "sewing", "atelier", "service"],
        "stamps": [
            deck("kp_deck_teal", 0, 0, 6, 2),
            *wall_rows("kp_wall_mint", 0, 2, 7, 6, ground_row=True),
            p("kp_prop_hvac", 4, 0),
            p("kp_win_balc_sym", 1, 3),
            p("kp_win_balc_sym", 4, 3),
            p("m064_sign_dept_plaque_2x1", 2, 4),
            p("m064_awning_state_shop_2x1", 1, 5),
            p("kp_door_shop_2x1", 1, 6),
            p("m064_win_dept_display_2x1", 3, 6),
        ],
    })

    # 10. Watch & radio repair shop (6x6)
    buildings.append({
        "id": "m064_watch_radio_repair_shop",
        "nameKo": "시계·라디오 수리공작소",
        "nameEn": "Watch & Radio Repair Shop",
        "category": "service",
        "style": "kp-retro-workshop",
        "interior": "repair_shop",
        "width": 6,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
        "tags": ["시계수리", "라디오수리", "수리점", "전파사", "수공업", "watch-repair", "radio-repair", "workshop"],
        "stamps": [
            deck("kp_deck_conc", 0, 0, 6, 2),
            *wall_rows("kp_wall_panel", 0, 2, 4, 6, ground_row=False),
            *wall_rows("kp_wall_cream", 0, 4, 6, 6, ground_row=True),
            p("kp_prop_antenna", 1, 0),
            p("kp_prop_antenna", 4, 0),
            p("kp_win_ribbon", 1, 3),
            p("kp_win_ribbon", 2, 3),
            p("kp_win_ribbon", 4, 3),
            p("kp_sign_shop_blue_2x1", 2, 4),
            p("kp_door_shop_2x1", 1, 5),
            p("kp_win_shop_2x1", 3, 5),
        ],
    })

    # 11. Photo & portrait studio shop (7x7)
    buildings.append({
        "id": "m064_photo_portrait_studio",
        "nameKo": "기념사진관·아틀리에",
        "nameEn": "Photo & Portrait Studio Shop",
        "category": "service",
        "style": "kp-pastel-service",
        "interior": "photo_studio",
        "width": 7,
        "height": 7,
        "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}],
        "tags": ["사진관", "스튜디오", "촬영소", "코랄", "천창", "photo-studio", "atelier", "service"],
        "stamps": [
            deck("kp_deck_cream", 0, 0, 7, 2),
            *wall_rows("kp_wall_coral", 0, 2, 7, 7, ground_row=True),
            p("gl_prop_skylight_2x1", 2, 0),
            p("kp_win_monument_arch", 1, 3),
            p("kp_win_monument_arch", 3, 3),
            p("kp_win_monument_arch", 5, 3),
            p("m064_sign_dept_plaque_2x1", 2, 4),
            p("m064_awning_state_shop_2x1", 4, 5),
            p("kp_door_shop_2x1", 1, 6),
            p("m064_win_dept_display_2x1", 4, 6),
        ],
    })

    # 12. Tea & coffee lounge hall (10x7)
    buildings.append({
        "id": "m064_tea_coffee_lounge",
        "nameKo": "청기와 찻집·다방 라운지관",
        "nameEn": "Tea & Coffee Lounge Hall",
        "category": "cafe",
        "style": "kp-giwa-lounge",
        "interior": "teahouse",
        "width": 10,
        "height": 7,
        "doorEvents": [{"x": 4, "y": 6, "w": 2, "h": 1}],
        "tags": ["찻집", "다방", "커피숍", "라운지", "청기와", "정자", "teahouse", "coffee-lounge", "cafe", "giwa"],
        "stamps": [
            # Central pavilion terrace crowned by bespoke jade-green giwa belvedere (x=3..7, y=0..7)
            deck("kp_deck_cream", 3, 0, 4, 2),
            *wall_rows("kp_wall_cream", 3, 2, 7, 4, ground_row=True),
            # Twin lower glazed jade-green roof tea wings (x=0..3 and x=7..10, y=1..7)
            *sloped_roof("kp_roof_green", 0, 1, 3, 2),
            *wall_rows("kp_wall_mint", 0, 3, 7, 3, ground_row=True),
            *sloped_roof("kp_roof_green", 7, 1, 3, 2),
            *wall_rows("kp_wall_mint", 7, 3, 7, 3, ground_row=True),
            # Grounded jade-green giwa pavilion lantern on central terrace deck
            p("m064_prop_giwa_pavilion_2x2", 4, 0),
            # Upper tea lounge windows & striped canopies
            p("kp_win_monument_arch", 4, 3),
            p("kp_win_monument_arch", 5, 3),
            p("kp_win_casement_lit", 1, 4),
            p("kp_win_casement_lit", 8, 4),
            p("m064_sign_dept_plaque_2x1", 4, 5),
            p("m064_awning_state_shop_2x1", 1, 5),
            p("m064_awning_state_shop_2x1", 7, 5),
            # Ground ceremonial giwa portal & tea vitrines
            p("kp_win_shop_2x1", 1, 6),
            p("m064_door_giwa_portal_2x1", 4, 6),
            p("kp_win_shop_2x1", 7, 6),
        ],
    })

    # 13. Seafood & river-fish restaurant (11x8)
    buildings.append({
        "id": "m064_seafood_riverfish_restaurant",
        "nameKo": "대동강풍 수산물·민물어탕 식당",
        "nameEn": "Seafood & River-Fish Restaurant",
        "category": "restaurant",
        "style": "kp-giwa-pavilion",
        "interior": "seafood_restaurant",
        "width": 11,
        "height": 8,
        "doorEvents": [
            {"x": 2, "y": 7, "w": 2, "h": 1},
            {"x": 7, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["수산물식당", "민물어탕", "강변식당", "기와식당", "해산물", "seafood", "river-fish", "restaurant", "giwa"],
        "stamps": [
            *sloped_roof("kp_roof_giwa", 0, 0, 11, 3),
            *wall_rows("kp_wall_mint", 0, 3, 6, 11, ground_row=False),
            *wall_rows("kp_wall_cream", 0, 6, 8, 11, ground_row=True),
            *[p("kp_win_casement_lit", x, 4) for x in (1, 3, 5, 7, 9)],
            p("m064_sign_dept_plaque_2x1", 4, 5),
            p("kp_awning_teal_2x1", 2, 6),
            p("kp_awning_teal_2x1", 7, 6),
            p("m064_door_giwa_portal_2x1", 2, 7),
            p("m064_win_dept_display_2x1", 4, 7),
            p("m064_door_giwa_portal_2x1", 7, 7),
        ],
    })

    # 14. Traditional-eave banquet hall (13x9)
    buildings.append({
        "id": "m064_traditional_eave_banquet_hall",
        "nameKo": "전통 처마 청기와 연회관",
        "nameEn": "Traditional-Eave Banquet Hall",
        "category": "restaurant",
        "style": "kp-giwa-pavilion",
        "interior": "banquet_hall",
        "width": 13,
        "height": 9,
        "doorEvents": [{"x": 5, "y": 8, "w": 2, "h": 1}],
        "tags": ["연회관", "전통처마", "기와", "대형식당", "연회장", "banquet-hall", "traditional-eave", "giwa", "restaurant"],
        "stamps": [
            # Central elevated banquet rotunda deck (x=3..10, y=0..9)
            deck("kp_deck_cream", 3, 0, 7, 2),
            *wall_rows("kp_wall_cream", 3, 2, 9, 7, ground_row=True),
            # Twin dark traditional giwa eave gallery wings (x=0..3 and x=10..13, y=2..9)
            *sloped_roof("kp_roof_giwa", 0, 2, 3, 2),
            *wall_rows("kp_wall_cream", 0, 4, 9, 3, ground_row=True),
            *sloped_roof("kp_roof_giwa", 10, 2, 3, 2),
            *wall_rows("kp_wall_cream", 10, 4, 9, 3, ground_row=True),
            # Crowned by grounded jade-green giwa pavilion lantern
            p("m064_prop_giwa_pavilion_2x2", 5, 0),
            # Symmetrical monumental banquet gallery facade
            *[p("kp_win_monument_arch", x, 3) for x in (4, 6, 8)],
            p("kp_win_monument_arch", 1, 5),
            p("kp_win_monument_arch", 11, 5),
            p("kp_prop_mosaic_2x1", 5, 5),
            p("kp_win_casement_lit", 1, 7),
            p("kp_win_casement_lit", 11, 7),
            p("m064_sign_dept_plaque_2x1", 5, 7),
            # Ground ceremonial entrance & banquet hall windows
            p("kp_win_shop_2x1", 1, 8),
            p("kp_win_monument_arch", 4, 8),
            p("m064_door_giwa_portal_2x1", 5, 8),
            p("kp_win_monument_arch", 8, 8),
            p("kp_win_shop_2x1", 10, 8),
        ],
    })

    # 15. Corner convenience service center (8x6)
    buildings.append({
        "id": "m064_corner_convenience_center",
        "nameKo": "모퉁이 편의봉사 매점센터",
        "nameEn": "Corner Convenience Service Center",
        "category": "commercial",
        "style": "kp-neighborhood-shop",
        "interior": "convenience_store",
        "width": 8,
        "height": 6,
        "doorEvents": [
            {"x": 1, "y": 5, "w": 2, "h": 1},
            {"x": 6, "y": 5, "w": 1, "h": 1},
        ],
        "tags": ["편의봉사", "모퉁이상점", "매점", "생활편의", "corner-shop", "convenience", "service-center"],
        "stamps": [
            # Left 2-story pastel-mint shop (x=0..5, y=0..6)
            deck("kp_deck_teal", 0, 0, 5, 2),
            *wall_rows("kp_wall_mint", 0, 2, 6, 5, ground_row=True),
            # Right 1-story coral-pink annex kiosk (x=5..8, y=2..6)
            deck("kp_deck_cream", 5, 2, 3, 2),
            *wall_rows("kp_wall_coral", 5, 4, 6, 3, ground_row=True),
            # Grounded solar panel on upper deck
            p("kp_prop_solar_2x1", 1, 0),
            p("kp_win_ribbon", 1, 3),
            p("kp_win_ribbon", 3, 3),
            p("m064_awning_state_shop_2x1", 1, 4),
            p("kp_awning_red_2x1", 5, 4),
            p("kp_door_shop_2x1", 1, 5),
            p("kp_win_casement_lit", 3, 5),
            p("kp_door_rural_1x1", 6, 5),
        ],
    })

    # 16. Textile & fabric emporium (10x9)
    buildings.append({
        "id": "m064_textile_fabric_emporium",
        "nameKo": "비단·직물 포목 국영백화관",
        "nameEn": "Textile & Fabric Emporium",
        "category": "commercial",
        "style": "kp-monumental-dept",
        "interior": "department_store",
        "width": 10,
        "height": 9,
        "doorEvents": [{"x": 4, "y": 8, "w": 2, "h": 1}],
        "tags": ["직물", "포목점", "비단", "국영백화점", "코랄", "textile", "fabric", "emporium", "department-store"],
        "stamps": [
            deck("kp_deck_cream", 0, 0, 10, 3),
            *wall_rows("kp_wall_coral", 0, 3, 7, 10, ground_row=False),
            *wall_rows("kp_wall_cream", 0, 7, 9, 10, ground_row=True),
            # Grounded department clock crown + flanking HVAC units on deep deck
            p("m064_prop_dept_clock_2x2", 4, 0),
            p("kp_prop_hvac", 1, 1),
            p("kp_prop_hvac", 8, 1),
            # Upper fabric showroom bays
            *[p("kp_win_balc_sym", x, 4) for x in (1, 3, 6, 8)],
            p("m064_win_dept_display_2x1", 1, 6),
            p("m064_sign_dept_plaque_2x1", 4, 6),
            p("m064_win_dept_display_2x1", 7, 6),
            p("kp_awning_red_2x1", 1, 7),
            p("kp_awning_red_2x1", 7, 7),
            # Ground entrance & grand textile display windows
            p("m064_win_dept_display_2x1", 1, 8),
            p("kp_door_colonnade_2x1", 4, 8),
            p("m064_win_dept_display_2x1", 7, 8),
        ],
    })

    # 17. Bicycle & hardware store (8x6)
    buildings.append({
        "id": "m064_bicycle_hardware_store",
        "nameKo": "자전거·철물 공구상점",
        "nameEn": "Bicycle & Hardware Store",
        "category": "commercial",
        "style": "kp-provincial-shop",
        "interior": "hardware_store",
        "width": 8,
        "height": 6,
        "doorEvents": [
            {"x": 1, "y": 5, "w": 2, "h": 1},
            {"x": 5, "y": 5, "w": 2, "h": 1},
        ],
        "tags": ["자전거점", "철물점", "공구상점", "수리", "슬레이트", "bicycle", "hardware", "store", "workshop"],
        "stamps": [
            *sloped_roof("kp_roof_slate", 0, 0, 8, 2),
            *wall_rows("kp_wall_panel", 0, 2, 6, 8, ground_row=True),
            p("kp_win_ribbon", 1, 3),
            p("kp_sign_shop_blue_2x1", 3, 3),
            p("kp_win_ribbon", 6, 3),
            p("kp_awning_teal_2x1", 1, 4),
            p("kp_door_shop_2x1", 1, 5),
            p("kp_win_casement", 3, 5),
            p("gl_door_loading_2x1", 5, 5),
        ],
    })

    # 18. Pharmacy & herbal shop (5x6)
    buildings.append({
        "id": "m064_pharmacy_herbal_shop",
        "nameKo": "고려약·국영약국",
        "nameEn": "Pharmacy & Herbal Shop",
        "category": "medical",
        "style": "kp-neighborhood-shop",
        "interior": "pharmacy",
        "width": 5,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 1, "h": 1}],
        "tags": ["약국", "고려약", "한약방", "국영약국", "청기와", "pharmacy", "herbal", "medical", "shop"],
        "stamps": [
            *sloped_roof("kp_roof_green", 0, 0, 5, 2),
            *wall_rows("kp_wall_rural", 0, 2, 6, 5, ground_row=True),
            p("gl_sign_hospital_1x1", 1, 3),
            p("kp_win_casement_lit", 3, 3),
            p("m064_awning_state_shop_2x1", 2, 4),
            p("kp_door_rural_1x1", 1, 5),
            p("kp_win_shop_2x1", 2, 5),
        ],
    })

    # 19. Covered municipal market hall (13x7)
    buildings.append({
        "id": "m064_covered_municipal_market",
        "nameKo": "지붕형 시립 종합시장관",
        "nameEn": "Covered Municipal Market Hall",
        "category": "commercial",
        "style": "kp-market-hall",
        "interior": "market_hall",
        "width": 13,
        "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 2, "h": 1},
            {"x": 5, "y": 6, "w": 2, "h": 1},
            {"x": 10, "y": 6, "w": 2, "h": 1},
        ],
        "tags": ["종합시장", "시립시장", "장마당", "지붕시장", "상가", "market-hall", "municipal-market", "covered-market", "bazaar"],
        "stamps": [
            # High central clerestory market hall (x=3..10, y=0..7)
            deck("kp_deck_teal", 3, 0, 7, 2),
            *wall_rows("kp_wall_panel", 3, 2, 7, 7, ground_row=True),
            # Twin lower slate-roofed vendor wings (x=0..3 and x=10..13, y=1..7)
            *sloped_roof("kp_roof_slate", 0, 1, 3, 2),
            *wall_rows("kp_wall_rural", 0, 3, 7, 3, ground_row=True),
            *sloped_roof("kp_roof_slate", 10, 1, 3, 2),
            *wall_rows("kp_wall_rural", 10, 3, 7, 3, ground_row=True),
            # Grounded market hall roof skylights
            p("gl_prop_skylight_2x1", 4, 0),
            p("gl_prop_skylight_2x1", 7, 0),
            # Clerestory windows & commercial banners
            *[p("kp_win_ribbon", x, 3) for x in (4, 5, 7, 8)],
            p("kp_win_casement", 1, 4),
            p("kp_win_casement", 11, 4),
            p("kp_sign_civic_red_2x1", 5, 4),
            p("kp_awning_red_2x1", 1, 5),
            p("m064_awning_state_shop_2x1", 5, 5),
            p("kp_awning_teal_2x1", 10, 5),
            # Triple market hall entrances & display counters
            p("kp_door_shop_2x1", 1, 6),
            p("kp_win_casement_lit", 3, 6),
            p("kp_door_colonnade_2x1", 5, 6),
            p("kp_win_shop_2x1", 8, 6),
            p("kp_door_shop_2x1", 10, 6),
        ],
    })

    # 20. Grand avenue commercial complex (14x10)
    buildings.append({
        "id": "m064_grand_avenue_commercial_complex",
        "nameKo": "대로변 파스텔 상업복합청사",
        "nameEn": "Grand Avenue Commercial Complex",
        "category": "commercial",
        "style": "kp-monumental-dept",
        "interior": "shopping_mall",
        "width": 14,
        "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 6, "y": 9, "w": 2, "h": 1},
            {"x": 11, "y": 9, "w": 2, "h": 1},
        ],
        "tags": ["상업복합청사", "대로변상가", "파스텔", "평양대로", "쇼핑센터", "commercial-complex", "grand-avenue", "pastel", "pyongyang"],
        "stamps": [
            # Twin stepped pastel corner towers (x=0..4 and x=10..14, y=0..10)
            deck("kp_deck_teal", 0, 0, 4, 2),
            *wall_rows("kp_wall_mint", 0, 2, 7, 4, ground_row=False),
            *wall_rows("kp_wall_cream", 0, 7, 10, 4, ground_row=True),
            deck("kp_deck_teal", 10, 0, 4, 2),
            *wall_rows("kp_wall_coral", 10, 2, 7, 4, ground_row=False),
            *wall_rows("kp_wall_cream", 10, 7, 10, 4, ground_row=True),
            # Monumental central cream-granite shopping atrium (x=4..10, y=1..10)
            deck("kp_deck_cream", 4, 1, 6, 2),
            *wall_rows("kp_wall_cream", 4, 3, 10, 6, ground_row=True),
            # Grounded corner mechanical penthouses + central department clock crown
            p("kp_prop_penthouse_2x2", 1, 0),
            p("m064_prop_dept_clock_2x2", 6, 1),
            p("kp_prop_penthouse_2x2", 11, 0),
            # Multi-tier pastel balconies & monumental atrium arches
            p("kp_win_balc_sym", 1, 3),
            p("kp_win_balc_sym", 2, 3),
            p("kp_win_balc_sym", 11, 3),
            p("kp_win_balc_sym", 12, 3),
            *[p("kp_win_monument_arch", x, 4) for x in (5, 6, 7, 8)],
            p("kp_win_balc_sym", 1, 5),
            p("kp_win_balc_sym", 2, 5),
            p("kp_win_balc_sym", 11, 5),
            p("kp_win_balc_sym", 12, 5),
            p("m064_win_dept_display_2x1", 5, 6),
            p("m064_win_dept_display_2x1", 7, 6),
            p("m064_sign_dept_plaque_2x1", 6, 8),
            p("kp_awning_teal_2x1", 1, 8),
            p("kp_awning_red_2x1", 11, 8),
            # Ground-floor avenue arcade entrances & vitrines
            p("kp_door_shop_2x1", 1, 9),
            p("kp_win_monument_arch", 4, 9),
            p("kp_door_colonnade_2x1", 6, 9),
            p("kp_win_monument_arch", 9, 9),
            p("kp_door_shop_2x1", 11, 9),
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
