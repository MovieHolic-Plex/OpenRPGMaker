"""Pack `m027_cn_civic_palace` — Chinese Civic, High-Speed Rail & Cultural Palace Buildings (20 distinct buildings).

Global Modern 2,000 (`modern_city`) pack for region `cn` (`packCode="m027"`).
Generates 6 bespoke `m027_*` 16px modular parts into:
  tiledata/modern-city/global2000/packs/m027_cn_civic_palace/parts/
and compiles 20 distinct Chinese civic, high-speed rail (Gaotie), transit,
museum, theater, courthouse, broadcast, customs, and cultural palace buildings
via `build_modern_pack`.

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

PACK_ID = "m027_cn_civic_palace"
PACK_CODE = "m027"
REGION = "cn"
TITLE = "중국 관공서·고속철역·문화궁전 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# 6 Bespoke Chinese Civic, High-Speed Rail & Cultural Palace Parts (`m027_*`)
# ---------------------------------------------------------------------------

def make_m027_sign_gaotie_3x1() -> Image.Image:
    """China Railway High-Speed (CRH / 高铁站) grand fascia signboard (48x16, prop_addon)."""
    im = Image.new("RGBA", (48, 16), TRANSPARENT)
    st_out = rc("steel", 0)
    st_dk = rc("steel", 1)
    st_hi = rc("steel", 5)
    cw_lo = rc("coolwhite", 3)
    cw_hi = rc("coolwhite", 5)
    wh = rc("white", 6)
    bl_lo = rc("blue", 1)
    bl_mid = rc("blue", 3)
    bl_hi = rc("blue", 4)
    rd_lo = rc("red", 1)
    rd_mid = rc("red", 3)
    rd_hi = rc("red", 4)
    yl_hi = rc("yellow", 5)

    # Wide brushed-aluminum aerodynamic signboard housing (x=1..47, y=2..14)
    _fill(im, 1, 2, 47, 14, st_out)
    _fill(im, 2, 3, 46, 13, wh)
    _fill(im, 2, 3, 46, 4, cw_hi)
    _fill(im, 2, 11, 46, 13, bl_mid)
    _fill(im, 2, 11, 46, 12, bl_hi)

    # Left circular China Railway (CR) red wheel-and-rail emblem (x=4..11, y=4..10)
    _fill(im, 5, 4, 10, 10, rd_lo)
    _fill(im, 4, 5, 11, 9, rd_lo)
    _fill(im, 5, 5, 10, 9, rd_hi)
    _fill(im, 6, 6, 9, 7, wh)
    _set(im, 7, 7, wh)
    _fill(im, 6, 8, 9, 9, yl_hi)

    # Center bold red Chinese station name glyphs (4 balanced strokes at x=14..38, y=4..10)
    glyphs = [
        # 高
        [(2, 0), (0, 1), (1, 1), (2, 1), (3, 1), (4, 1), (1, 2), (2, 2), (3, 2),
         (0, 3), (4, 3), (0, 4), (2, 4), (4, 4), (0, 5), (4, 5)],
        # 铁
        [(1, 0), (3, 0), (0, 1), (1, 1), (2, 1), (3, 1), (4, 1), (1, 2), (3, 2),
         (0, 3), (1, 3), (2, 3), (3, 3), (4, 3), (1, 4), (2, 4), (4, 4), (0, 5), (4, 5)],
        # 站
        [(1, 0), (3, 0), (0, 1), (1, 1), (2, 1), (3, 1), (4, 1), (1, 2), (3, 2),
         (0, 3), (2, 3), (3, 3), (4, 3), (0, 4), (1, 4), (3, 4), (4, 4), (3, 5), (4, 5)],
        # 东/南
        [(2, 0), (0, 1), (1, 1), (2, 1), (3, 1), (4, 1), (0, 2), (2, 2), (4, 2),
         (0, 3), (1, 3), (2, 3), (3, 3), (4, 3), (0, 4), (2, 4), (4, 4), (0, 5), (4, 5)],
    ]
    for idx, pts in enumerate(glyphs):
        gx = 14 + idx * 6
        for dx, dy in pts:
            _set(im, gx + dx, 4 + dy, rd_mid if dy % 2 == 0 else rd_lo)

    # Right streamlined CRH bullet nose chevron stripe (x=39..45)
    _fill(im, 40, 5, 45, 7, bl_hi)
    _fill(im, 39, 7, 45, 9, bl_lo)
    _fill(im, 41, 6, 44, 7, cw_lo)
    _set(im, 43, 8, yl_hi)

    # Under-sign crisp shadow lip
    _fill(im, 2, 14, 46, 15, st_dk)
    _fill(im, 3, 2, 45, 3, st_hi)
    return im


def make_m027_sign_metro_2x1() -> Image.Image:
    """Chinese Metro (`地铁站`) exit signboard with circular red/blue emblem (32x16, prop_addon)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("steel", 0)
    st_dk = rc("steel", 1)
    st_hi = rc("steel", 5)
    tl_dk = rc("teal", 1)
    tl_mid = rc("teal", 3)
    tl_hi = rc("teal", 4)
    rd_lo = rc("red", 2)
    rd_hi = rc("red", 4)
    yl_mid = rc("yellow", 4)
    yl_hi = rc("yellow", 5)
    wh = rc("white", 6)

    # Brushed steel housing + deep metro teal face
    _fill(im, 1, 2, 31, 14, st_out)
    _fill(im, 2, 3, 30, 13, tl_dk)
    _fill(im, 2, 3, 30, 4, st_hi)
    _fill(im, 2, 12, 30, 13, tl_mid)

    # Left circular red Chinese Metro emblem badge (x=3..10, y=5..11)
    _fill(im, 4, 5, 9, 11, rd_hi)
    _fill(im, 3, 6, 10, 10, rd_hi)
    _fill(im, 5, 6, 8, 10, rd_lo)
    # Stylized 'M/D' tunnel arch inside emblem
    _fill(im, 5, 6, 8, 7, wh)
    _set(im, 5, 7, wh)
    _set(im, 7, 7, wh)
    _fill(im, 5, 8, 8, 9, wh)
    _set(im, 6, 9, tl_hi)

    # Center white Hanzi rhythm (`地铁`) at x=12..22
    glyphs = [
        [(1, 0), (3, 0), (0, 1), (1, 1), (2, 1), (3, 1), (4, 1), (1, 2), (3, 2), (0, 4), (1, 4), (3, 4), (4, 4)],
        [(1, 0), (3, 0), (0, 1), (1, 1), (2, 1), (3, 1), (4, 1), (1, 2), (2, 2), (3, 2), (0, 3), (3, 3), (1, 4), (4, 4)],
    ]
    for idx, pts in enumerate(glyphs):
        gx = 12 + idx * 6
        for dx, dy in pts:
            _set(im, gx + dx, 5 + dy, wh)

    # Right golden exit square badge 'A' (x=24..29, y=5..11)
    _fill(im, 24, 5, 29, 11, yl_mid)
    _fill(im, 24, 5, 29, 6, yl_hi)
    _fill(im, 26, 6, 27, 7, tl_dk)
    _set(im, 25, 7, tl_dk)
    _set(im, 27, 7, tl_dk)
    _fill(im, 25, 8, 28, 9, tl_dk)
    _set(im, 25, 9, tl_dk)
    _set(im, 27, 9, tl_dk)

    _fill(im, 2, 14, 30, 15, st_dk)
    return im


def make_m027_prop_emblem_2x1() -> Image.Image:
    """Monumental Chinese civic red-and-gold National Emblem plaque (`国徽` entablature, 32x16, prop_addon)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    m_out = rc("maple", 0)
    rd_dk = rc("red", 1)
    rd_md = rc("red", 3)
    rd_hi = rc("red", 4)
    rt_lo = rc("rooftile", 3)
    rt_md = rc("rooftile", 4)
    yl_md = rc("yellow", 3)
    yl_hi = rc("yellow", 5)
    st_out = rc("stone", 1)
    st_md = rc("stone", 4)
    st_hi = rc("stone", 6)

    # Carved white-stone flanking civic entablature tablet (x=2..30, y=3..13)
    _fill(im, 2, 3, 30, 13, st_out)
    _fill(im, 3, 4, 29, 12, st_md)
    _fill(im, 3, 4, 29, 5, st_hi)

    # Flanking golden horizontal relief bars & laurel dots
    _fill(im, 4, 6, 10, 7, yl_hi)
    _fill(im, 4, 9, 10, 10, rt_md)
    _fill(im, 22, 6, 28, 7, yl_hi)
    _fill(im, 22, 9, 28, 10, rt_md)
    _set(im, 5, 7, rd_md)
    _set(im, 8, 7, rd_md)
    _set(im, 23, 7, rd_md)
    _set(im, 26, 7, rd_md)

    # Central circular red-and-gold Chinese civic emblem medallion (x=10..22, y=1..14)
    _fill(im, 12, 1, 20, 14, m_out)
    _fill(im, 11, 2, 21, 13, m_out)
    _fill(im, 10, 4, 22, 11, m_out)

    # Outer golden wheat-wreath ring
    _fill(im, 12, 2, 20, 13, yl_md)
    _fill(im, 11, 4, 21, 11, yl_hi)
    _fill(im, 12, 12, 20, 13, rt_lo)

    # Inner deep crimson medallion disc
    _fill(im, 13, 3, 19, 11, rd_md)
    _fill(im, 12, 4, 20, 10, rd_md)
    _fill(im, 13, 3, 19, 4, rd_dk)

    # Golden central star & ceremonial gate pavilion motif inside disc
    _fill(im, 15, 4, 17, 6, yl_hi)
    _set(im, 13, 5, yl_hi)
    _set(im, 18, 5, yl_hi)
    _fill(im, 13, 7, 19, 9, yl_hi)
    _fill(im, 14, 8, 18, 10, rt_md)
    _set(im, 15, 9, rd_hi)
    _set(im, 16, 9, rd_hi)
    # Bottom golden cogwheel accent
    _fill(im, 14, 11, 18, 12, yl_hi)

    # Subtle bottom grounding shadow bar
    _fill(im, 3, 13, 29, 14, st_out)
    return im


def make_m027_prop_cn_flagpole_2x1() -> Image.Image:
    """Grounded marble plinth with dual Chinese civic flagpoles (`五星红旗` + teal banner, 32x16, prop_addon)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("steel", 0)
    st_md = rc("steel", 4)
    st_hi = rc("steel", 6)
    wh_lo = rc("white", 2)
    wh_md = rc("white", 4)
    wh_hi = rc("white", 6)
    rd_out = rc("red", 0)
    rd_lo = rc("red", 2)
    rd_md = rc("red", 3)
    rd_hi = rc("red", 4)
    tl_dk = rc("teal", 1)
    tl_md = rc("teal", 3)
    tl_hi = rc("teal", 4)
    yl_md = rc("yellow", 4)
    yl_hi = rc("yellow", 5)

    # Grounded carved white-marble terrace pedestal (x=3..29, y=12..16)
    _fill(im, 3, 12, 29, 16, st_out)
    _fill(im, 4, 12, 28, 13, wh_hi)
    _fill(im, 4, 13, 28, 14, wh_md)
    _fill(im, 4, 14, 28, 15, wh_lo)

    # Left stainless flagpole (x=6..8, y=1..13) + golden finial orb
    _fill(im, 6, 2, 8, 13, st_out)
    _fill(im, 7, 2, 8, 12, st_hi)
    _fill(im, 6, 1, 8, 2, yl_hi)

    # Five-Starred Red Flag (`五星红旗`) flying right (x=8..18, y=2..9)
    _fill(im, 8, 2, 18, 9, rd_out)
    _fill(im, 8, 2, 17, 8, rd_md)
    _fill(im, 8, 2, 17, 4, rd_hi)
    _fill(im, 8, 7, 17, 8, rd_lo)
    # Golden stars in upper-left canton
    _fill(im, 9, 3, 11, 5, yl_hi)
    _set(im, 12, 3, yl_hi)
    _set(im, 12, 5, yl_md)
    _set(im, 11, 6, yl_md)

    # Right stainless flagpole (x=20..22, y=2..13) + golden finial orb
    _fill(im, 20, 3, 22, 13, st_out)
    _fill(im, 21, 3, 22, 12, st_md)
    _fill(im, 20, 2, 22, 3, yl_hi)

    # Cultural/municipal jade-teal & gold banner flying right (x=22..30, y=3..9)
    _fill(im, 22, 3, 30, 9, tl_dk)
    _fill(im, 22, 3, 29, 8, tl_md)
    _fill(im, 22, 3, 29, 5, tl_hi)
    _fill(im, 24, 5, 27, 7, yl_hi)
    _set(im, 25, 5, rd_hi)
    return im


def make_m027_prop_broadcast_tower_2x2() -> Image.Image:
    """Grounded futuristic Chinese TV broadcast spire & pearl observation pod (32x32, prop_addon)."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    st_out = rc("steel", 0)
    st_lo = rc("steel", 2)
    st_md = rc("steel", 4)
    st_hi = rc("steel", 6)
    gl_dk = rc("glass", 1)
    gl_md = rc("glass", 3)
    gl_hi = rc("glass", 5)
    gl_top = rc("glass", 6)
    rd_lo = rc("red", 2)
    rd_hi = rc("red", 4)
    yl_hi = rc("yellow", 5)
    cw_hi = rc("coolwhite", 5)

    # 1. Grounded hexagonal steel equipment podium base (x=5..27, y=26..31)
    _fill(im, 5, 26, 27, 31, st_out)
    _fill(im, 6, 26, 26, 27, st_hi)
    _fill(im, 6, 27, 26, 29, st_md)
    _fill(im, 6, 29, 26, 30, st_lo)
    # Recessed dark service louver vents on base
    for vx in (8, 13, 19, 23):
        _fill(im, vx, 28, vx + 2, 30, st_out)

    # 2. Angled tripod support struts + central steel shaft (y=17..27)
    _fill(im, 13, 16, 19, 27, st_out)
    _fill(im, 14, 16, 18, 27, st_md)
    _fill(im, 14, 16, 16, 27, st_hi)
    # Left diagonal strut
    for step in range(8):
        _fill(im, 8 + step // 2, 26 - step, 11 + step // 2, 27 - step, st_out)
        _set(im, 9 + step // 2, 26 - step, st_hi)
    # Right diagonal strut
    for step in range(8):
        _fill(im, 21 - step // 2, 26 - step, 24 - step // 2, 27 - step, st_out)
        _set(im, 22 - step // 2, 26 - step, st_md)

    # 3. Iconic Oriental-Pearl style glazed observation sphere pod (x=9..23, y=10..19)
    _fill(im, 11, 10, 21, 19, st_out)
    _fill(im, 9, 12, 23, 17, st_out)
    _fill(im, 11, 11, 21, 18, gl_md)
    _fill(im, 10, 12, 22, 17, gl_md)
    # Upper-left glass specular highlight
    _fill(im, 11, 11, 16, 14, gl_hi)
    _fill(im, 12, 11, 14, 13, gl_top)
    # Lower-right deep glass shadow
    _fill(im, 17, 15, 21, 18, gl_dk)
    # Crimson broadcast beacon ring wrapping equator of sphere
    _fill(im, 10, 14, 22, 16, rd_lo)
    _fill(im, 10, 14, 22, 15, rd_hi)
    _set(im, 12, 14, yl_hi)
    _set(im, 16, 14, yl_hi)
    _set(im, 20, 14, yl_hi)

    # 4. Upper communications mast + twin microwave dishes + red aviation tip (y=1..11)
    _fill(im, 14, 5, 18, 11, st_out)
    _fill(im, 15, 5, 17, 11, st_hi)
    _fill(im, 15, 1, 17, 6, st_out)
    _set(im, 15, 2, cw_hi)
    _set(im, 15, 4, cw_hi)
    # Red aviation warning beacon at tip
    _fill(im, 15, 1, 17, 2, rd_hi)
    # Connected flanking microwave dishes at y=7..9
    _fill(im, 11, 7, 15, 9, st_out)
    _fill(im, 12, 7, 14, 8, cw_hi)
    _fill(im, 17, 7, 21, 9, st_out)
    _fill(im, 18, 7, 20, 8, cw_hi)
    return im


def make_m027_door_palace_colonnade_2x1() -> Image.Image:
    """Grand Chinese civic palace colonnade portal with marble columns & bronze doors (32x16, door_cavity)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("stone", 0)
    st_lo = rc("stone", 2)
    st_md = rc("stone", 4)
    st_hi = rc("stone", 6)
    wh_md = rc("white", 4)
    wh_hi = rc("white", 6)
    rd_out = rc("red", 0)
    rd_md = rc("red", 2)
    rd_hi = rc("red", 4)
    yl_md = rc("yellow", 3)
    yl_hi = rc("yellow", 5)
    dw_out = rc("darkwood", 0)
    dw_md = rc("darkwood", 2)
    gl_dk = rc("glass", 1)
    gl_md = rc("glass", 3)
    gl_hi = rc("glass", 5)

    # Grand crimson-and-gold ceremonial lintel / entablature (y=0..4)
    _fill(im, 1, 0, 31, 4, rd_out)
    _fill(im, 2, 1, 30, 3, rd_md)
    _fill(im, 2, 1, 30, 2, rd_hi)
    # Gold dougong bracket rhythm along lintel underside
    for bx in range(3, 29, 4):
        _fill(im, bx, 2, bx + 2, 3, yl_hi)
    _fill(im, 2, 3, 30, 4, yl_md)

    # Recessed monumental bronze-and-glass double doors (x=7..25, y=4..14)
    _fill(im, 6, 4, 26, 14, dw_out)
    _fill(im, 7, 4, 25, 14, dw_md)
    # Left & right tall glass door panels with warm interior reflection
    for dx0 in (8, 17):
        _fill(im, dx0, 5, dx0 + 7, 13, gl_dk)
        _fill(im, dx0 + 1, 6, dx0 + 6, 12, gl_md)
        _fill(im, dx0 + 1, 6, dx0 + 3, 9, gl_hi)
        # Golden horizontal push-bar
        _fill(im, dx0 + 1, 9, dx0 + 6, 10, yl_hi)
    # Center vertical brass mullion
    _fill(im, 15, 4, 17, 14, dw_out)
    _set(im, 15, 9, yl_hi)
    _set(im, 16, 9, yl_hi)

    # Twin flanking carved white-marble columns (x=2..6 and x=26..30, y=4..14)
    for cx in (2, 26):
        _fill(im, cx, 4, cx + 4, 14, st_out)
        _fill(im, cx + 1, 4, cx + 3, 14, wh_md)
        _fill(im, cx + 1, 4, cx + 2, 14, wh_hi)
        # Column capital & base plinth ring
        _fill(im, cx, 4, cx + 4, 5, yl_hi)
        _fill(im, cx, 13, cx + 4, 14, st_hi)

    # Flush stepped granite civic threshold at y=14..15
    _fill(im, 1, 14, 31, 15, st_hi)
    _fill(im, 2, 14, 30, 15, st_md)
    _fill(im, 1, 15, 31, 16, st_out)
    _fill(im, 7, 14, 25, 15, st_lo)
    return im


def build_bespoke_parts() -> list[str]:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    specs = [
        ("m027_sign_gaotie_3x1", make_m027_sign_gaotie_3x1()),
        ("m027_sign_metro_2x1", make_m027_sign_metro_2x1()),
        ("m027_prop_emblem_2x1", make_m027_prop_emblem_2x1()),
        ("m027_prop_cn_flagpole_2x1", make_m027_prop_cn_flagpole_2x1()),
        ("m027_prop_broadcast_tower_2x2", make_m027_prop_broadcast_tower_2x2()),
        ("m027_door_palace_colonnade_2x1", make_m027_door_palace_colonnade_2x1()),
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
# 20 Distinct Chinese Civic, High-Speed Rail & Cultural Palace Buildings
# ---------------------------------------------------------------------------

def build_20_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Modern High-Speed Rail (Gaotie) Terminal (15x10)
    st: list[dict[str, Any]] = []
    add_deck(st, "gl_deck_steel", 0, 3, 15, 2)
    add_walls(st, "gl_wall_civic_white", 0, 5, 15, 5, ground_y=9)
    add_sloped_roof(st, "gl_roof_steel", 3, 0, 9, 3)
    add_walls(st, "cn_wall_glass", 3, 3, 9, 7, ground_y=9)
    # Grounded wing roof skylights
    put(st, "gl_prop_skylight_2x1", 1, 3)
    put(st, "gl_prop_skylight_2x1", 12, 3)
    # Sweeping high glass departure hall facade
    put_row(st, "gl_win_ribbon", range(4, 11), 3)
    put_row(st, "gl_win_ribbon", range(4, 11), 4)
    put(st, "gl_win_ribbon", 4, 5)
    put(st, "m027_sign_gaotie_3x1", 6, 5)
    put(st, "gl_win_ribbon", 10, 5)
    put_row(st, "cn_win_ribbon", [1, 2, 12, 13], 6)
    put_row(st, "gl_win_ribbon", range(4, 11), 6)
    put_row(st, "cn_win_casement_lit", [1, 2, 12, 13], 7)
    put(st, "gl_win_shop_2x1", 4, 7)
    put(st, "gl_win_shop_2x1", 9, 7)
    put(st, "gl_awning_blue_2x1", 1, 8)
    put(st, "gl_awning_blue_2x1", 5, 8)
    put(st, "gl_awning_blue_2x1", 8, 8)
    put(st, "gl_awning_blue_2x1", 12, 8)
    put(st, "gl_door_terminal_2x1", 1, 9)
    put(st, "gl_door_terminal_2x1", 5, 9)
    put(st, "gl_door_terminal_2x1", 8, 9)
    put(st, "gl_door_terminal_2x1", 12, 9)
    buildings.append({
        "id": "m027_cn_gaotie_terminal",
        "nameKo": "중국 고속철도역 (고철역)",
        "nameEn": "Modern High-Speed Rail (Gaotie) Terminal",
        "category": "transit",
        "style": "cn_modern_transit",
        "interior": "station",
        "width": 15, "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 5, "y": 9, "w": 2, "h": 1},
            {"x": 8, "y": 9, "w": 2, "h": 1},
            {"x": 12, "y": 9, "w": 2, "h": 1},
        ],
        "tags": ["고속철역", "고철", "기차역", "철도역", "터미널", "gaotie", "crh", "high-speed-rail", "train-station"],
        "stamps": st,
    })

    # 2. Heritage Brick-and-Tiled Train Station (13x9)
    st = []
    add_sloped_roof(st, "cn_roof_crimson", 0, 2, 13, 2)
    add_walls(st, "cn_wall_shikumen", 0, 4, 13, 5, ground_y=8)
    add_sloped_roof(st, "cn_roof_gold", 3, 0, 7, 3)
    add_walls(st, "cn_wall_shikumen", 3, 3, 7, 6, ground_y=8)
    put_row(st, "cn_win_arched", [4, 5, 6, 7, 8], 3)
    put(st, "m027_sign_gaotie_3x1", 5, 4)
    put_row(st, "cn_win_arched", [1, 2, 10, 11], 5)
    put_row(st, "cn_win_casement_lit", [4, 5, 6, 7, 8], 5)
    put_row(st, "cn_win_arched", [1, 2, 10, 11], 6)
    put_row(st, "cn_win_arched", [4, 6, 8], 6)
    put(st, "cn_awning_red_2x1", 1, 7)
    put(st, "cn_prop_lanterns_2x1", 4, 7)
    put(st, "cn_prop_lanterns_2x1", 7, 7)
    put(st, "cn_awning_red_2x1", 10, 7)
    put(st, "cn_door_shikumen_2x1", 1, 8)
    put(st, "m027_door_palace_colonnade_2x1", 4, 8)
    put(st, "cn_win_arched", 6, 8)
    put(st, "m027_door_palace_colonnade_2x1", 7, 8)
    put(st, "cn_door_shikumen_2x1", 10, 8)
    buildings.append({
        "id": "m027_cn_heritage_train_station",
        "nameKo": "근대 적벽돌 기차역",
        "nameEn": "Heritage Brick-and-Tiled Train Station",
        "category": "transit",
        "style": "cn_heritage_rail",
        "interior": "station",
        "width": 13, "height": 9,
        "doorEvents": [
            {"x": 1, "y": 8, "w": 2, "h": 1},
            {"x": 4, "y": 8, "w": 2, "h": 1},
            {"x": 7, "y": 8, "w": 2, "h": 1},
            {"x": 10, "y": 8, "w": 2, "h": 1},
        ],
        "tags": ["구기차역", "적벽돌역사", "근대역사", "기차역", "heritage-station", "train-station", "brick-station"],
        "stamps": st,
    })

    # 3. Metro Station Entrance Pavilion (6x6)
    st = []
    add_deck(st, "gl_deck_steel", 0, 0, 6, 2)
    add_walls(st, "cn_wall_glass", 0, 2, 6, 4, ground_y=5)
    put(st, "gl_prop_skylight_2x1", 2, 0)
    put(st, "cn_prop_hvac", 1, 1)
    put(st, "m027_sign_metro_2x1", 2, 2)
    put_row(st, "cn_win_ribbon", [1, 2, 3, 4], 3)
    put(st, "gl_awning_teal_2x1", 2, 4)
    put(st, "cn_win_casement_lit", 1, 5)
    put(st, "gl_door_terminal_2x1", 2, 5)
    put(st, "cn_win_casement_lit", 4, 5)
    buildings.append({
        "id": "m027_cn_metro_pavilion",
        "nameKo": "중국 지하철 출입구",
        "nameEn": "Metro Station Entrance Pavilion",
        "category": "transit",
        "style": "cn_modern_transit",
        "interior": "station",
        "width": 6, "height": 6,
        "doorEvents": [{"x": 2, "y": 5, "w": 2, "h": 1}],
        "tags": ["지하철", "지하철역", "지하철출입구", "메트로", "metro", "subway", "exit-pavilion"],
        "stamps": st,
    })

    # 4. Municipal Government Hall (14x11)
    st = []
    add_deck(st, "cn_deck_conc", 0, 3, 14, 2)
    add_walls(st, "gl_wall_civic_white", 0, 5, 14, 6, ground_y=10)
    add_deck(st, "cn_deck_conc", 3, 0, 8, 3)
    add_walls(st, "gl_wall_civic_white", 3, 3, 8, 8, ground_y=10)
    # Grounded rooftop civic flagpoles & mechanical penthouse
    put(st, "gl_prop_penthouse_2x2", 6, 0)
    put(st, "m027_prop_cn_flagpole_2x1", 4, 1)
    put(st, "m027_prop_cn_flagpole_2x1", 8, 1)
    put(st, "cn_prop_hvac", 1, 3)
    put(st, "cn_prop_sat_dish", 12, 3)
    # Formal symmetrical administrative rows
    put_row(st, "gl_win_ribbon", range(4, 10), 4)
    put_row(st, "gl_win_ribbon", [4, 5, 8, 9], 5)
    put(st, "m027_prop_emblem_2x1", 6, 5)
    for ry in (6, 7, 8):
        put_row(st, "gl_win_casement", [1, 2, 11, 12], ry)
        put_row(st, "gl_win_ribbon", range(4, 10), ry)
    put_row(st, "gl_win_casement_lit", [1, 2, 11, 12], 9)
    put(st, "gl_win_casement_lit", 4, 9)
    put(st, "gl_sign_civic_2x1", 6, 9)
    put(st, "gl_win_casement_lit", 9, 9)
    put(st, "gl_door_civic_2x1", 1, 10)
    put(st, "gl_win_shop_2x1", 4, 10)
    put(st, "m027_door_palace_colonnade_2x1", 6, 10)
    put(st, "gl_win_shop_2x1", 8, 10)
    put(st, "gl_door_civic_2x1", 11, 10)
    buildings.append({
        "id": "m027_cn_municipal_hall",
        "nameKo": "인민정부 청사 (시청)",
        "nameEn": "Municipal Government Hall",
        "category": "civic",
        "style": "cn_civic",
        "interior": "office",
        "width": 14, "height": 11,
        "doorEvents": [
            {"x": 1, "y": 10, "w": 2, "h": 1},
            {"x": 6, "y": 10, "w": 2, "h": 1},
            {"x": 11, "y": 10, "w": 2, "h": 1},
        ],
        "tags": ["인민정부", "시청", "관공서", "행정청사", "municipal-hall", "city-hall", "government"],
        "stamps": st,
    })

    # 5. People's Grand Theater (16x11)
    st = []
    add_deck(st, "cn_deck_tile", 0, 3, 16, 2)
    add_walls(st, "gl_wall_sandstone", 0, 5, 16, 6, ground_y=10)
    add_deck(st, "gl_deck_steel", 3, 0, 10, 3)
    add_walls(st, "gl_wall_glass_dubai", 3, 3, 10, 8, ground_y=10)
    # Grounded grand theater dome + symmetric flanking skylights + flags
    put(st, "gl_prop_dome_2x2", 7, 0)
    put(st, "gl_prop_skylight_2x1", 4, 1)
    put(st, "gl_prop_skylight_2x1", 10, 1)
    put(st, "m027_prop_cn_flagpole_2x1", 1, 3)
    put(st, "m027_prop_cn_flagpole_2x1", 13, 3)
    for ry in (4, 5, 6):
        put_row(st, "gl_win_ribbon", range(4, 12), ry)
    for ry in (6, 7, 8):
        put_row(st, "gl_win_arched", [1, 2, 13, 14], ry)
    put_row(st, "gl_win_ribbon", [4, 5, 10, 11], 7)
    put(st, "cn_sign_gold_red_2x1", 7, 7)
    put(st, "cn_prop_lanterns_2x1", 4, 8)
    put(st, "m027_prop_emblem_2x1", 7, 8)
    put(st, "cn_prop_lanterns_2x1", 10, 8)
    put(st, "cn_awning_red_2x1", 1, 9)
    put(st, "cn_awning_red_2x1", 4, 9)
    put(st, "cn_awning_red_2x1", 7, 9)
    put(st, "cn_awning_red_2x1", 10, 9)
    put(st, "cn_awning_red_2x1", 13, 9)
    put(st, "gl_win_shop_2x1", 1, 10)
    put(st, "m027_door_palace_colonnade_2x1", 4, 10)
    put(st, "m027_door_palace_colonnade_2x1", 7, 10)
    put(st, "m027_door_palace_colonnade_2x1", 10, 10)
    put(st, "gl_win_shop_2x1", 13, 10)
    buildings.append({
        "id": "m027_cn_grand_theater",
        "nameKo": "인민대극원 (대극장)",
        "nameEn": "People's Grand Theater",
        "category": "cultural",
        "style": "cn_cultural_palace",
        "interior": "hall",
        "width": 16, "height": 11,
        "doorEvents": [
            {"x": 4, "y": 10, "w": 2, "h": 1},
            {"x": 7, "y": 10, "w": 2, "h": 1},
            {"x": 10, "y": 10, "w": 2, "h": 1},
        ],
        "tags": ["대극원", "대극장", "오페라하우스", "공연장", "grand-theater", "opera", "performing-arts"],
        "stamps": st,
    })

    # 6. National History Museum (14x10)
    st = []
    add_sloped_roof(st, "cn_roof_gold", 0, 3, 14, 2)
    add_walls(st, "gl_wall_sandstone", 0, 5, 14, 5, ground_y=9)
    add_sloped_roof(st, "cn_roof_gold", 3, 0, 8, 3)
    add_walls(st, "gl_wall_civic_white", 3, 3, 8, 7, ground_y=9)
    put_row(st, "cn_win_lattice", range(4, 10), 4)
    put(st, "cn_win_lattice", 4, 5)
    put(st, "m027_prop_emblem_2x1", 6, 5)
    put(st, "cn_win_lattice", 9, 5)
    for ry in (6, 7):
        put_row(st, "gl_win_arched", [1, 2, 11, 12], ry)
        put_row(st, "gl_win_arched", [4, 5, 8, 9], ry)
    put(st, "cn_sign_gold_red_2x1", 6, 7)
    put(st, "cn_prop_lanterns_2x1", 1, 8)
    put(st, "cn_prop_lanterns_2x1", 6, 8)
    put(st, "cn_prop_lanterns_2x1", 11, 8)
    put(st, "cn_door_crimson_2x1", 1, 9)
    put(st, "gl_win_arched", 4, 9)
    put(st, "m027_door_palace_colonnade_2x1", 6, 9)
    put(st, "gl_win_arched", 9, 9)
    put(st, "cn_door_crimson_2x1", 11, 9)
    buildings.append({
        "id": "m027_cn_history_museum",
        "nameKo": "국립역사박물관",
        "nameEn": "National History Museum",
        "category": "cultural",
        "style": "cn_imperial_civic",
        "interior": "museum",
        "width": 14, "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 6, "y": 9, "w": 2, "h": 1},
            {"x": 11, "y": 9, "w": 2, "h": 1},
        ],
        "tags": ["역사박물관", "국립박물관", "박물관", "유리기와", "history-museum", "national-museum", "cultural"],
        "stamps": st,
    })

    # 7. Contemporary Art Museum (12x9)
    st = []
    add_deck(st, "gl_deck_steel", 6, 3, 6, 2)
    add_walls(st, "cn_wall_glass", 6, 5, 6, 4, ground_y=8)
    add_deck(st, "cn_deck_garden", 0, 0, 7, 2)
    add_walls(st, "gl_wall_civic_white", 0, 2, 7, 7, ground_y=8)
    put(st, "gl_prop_skylight_2x1", 1, 0)
    put(st, "gl_prop_skylight_2x1", 4, 0)
    put(st, "gl_prop_skylight_2x1", 8, 3)
    put(st, "cn_prop_hvac", 10, 4)
    put_row(st, "gl_win_ribbon", [1, 2, 3, 4], 3)
    put(st, "cn_sign_neon_teal_1x2", 5, 3)
    put_row(st, "gl_win_ribbon", [1, 2, 3, 4], 4)
    put_row(st, "cn_win_ribbon", [7, 8, 9, 10], 5)
    put(st, "gl_win_shop_2x1", 1, 6)
    put(st, "gl_sign_civic_2x1", 3, 6)
    put_row(st, "cn_win_ribbon", [7, 8, 9, 10], 6)
    put(st, "gl_awning_teal_2x1", 2, 7)
    put(st, "gl_win_shop_2x1", 8, 7)
    put(st, "cn_win_casement_lit", 1, 8)
    put(st, "gl_door_terminal_2x1", 2, 8)
    put(st, "cn_win_casement_lit", 5, 8)
    put(st, "gl_door_terminal_2x1", 8, 8)
    buildings.append({
        "id": "m027_cn_contemporary_art_museum",
        "nameKo": "현대미술관",
        "nameEn": "Contemporary Art Museum",
        "category": "cultural",
        "style": "cn_modern_cultural",
        "interior": "museum",
        "width": 12, "height": 9,
        "doorEvents": [
            {"x": 2, "y": 8, "w": 2, "h": 1},
            {"x": 8, "y": 8, "w": 2, "h": 1},
        ],
        "tags": ["현대미술관", "미술관", "아트센터", "갤러리", "art-museum", "contemporary-art", "gallery"],
        "stamps": st,
    })

    # 8. Science & Tech Dome Center (14x10)
    st = []
    add_deck(st, "gl_deck_steel", 0, 4, 14, 2)
    add_walls(st, "gl_wall_industrial", 0, 6, 14, 4, ground_y=9)
    add_deck(st, "gl_deck_steel", 3, 0, 8, 3)
    add_walls(st, "gl_wall_glass_dubai", 3, 3, 8, 7, ground_y=9)
    # Central geodesic-style planetarium dome + roof tech props
    put(st, "gl_prop_dome_2x2", 6, 0)
    put(st, "cn_prop_sat_dish", 4, 1)
    put(st, "gl_prop_antenna", 9, 1)
    put(st, "cn_prop_solar_2x1", 1, 4)
    put(st, "cn_prop_solar_2x1", 11, 4)
    for ry in (3, 4, 5):
        put_row(st, "gl_win_ribbon", range(4, 10), ry)
    put_row(st, "gl_win_ribbon", [4, 5, 8, 9], 6)
    put(st, "gl_sign_civic_2x1", 6, 6)
    put_row(st, "gl_win_ribbon", [1, 2, 11, 12], 7)
    put_row(st, "gl_win_ribbon", range(4, 10), 7)
    put(st, "gl_awning_blue_2x1", 1, 8)
    put(st, "gl_awning_teal_2x1", 6, 8)
    put(st, "gl_awning_blue_2x1", 11, 8)
    put(st, "gl_win_shop_2x1", 1, 9)
    put(st, "gl_win_ribbon", 4, 9)
    put(st, "gl_door_terminal_2x1", 6, 9)
    put(st, "gl_win_ribbon", 9, 9)
    put(st, "gl_win_shop_2x1", 11, 9)
    buildings.append({
        "id": "m027_cn_science_dome",
        "nameKo": "과학기술관 (천문돔)",
        "nameEn": "Science & Tech Dome Center",
        "category": "cultural",
        "style": "cn_futuristic_civic",
        "interior": "museum",
        "width": 14, "height": 10,
        "doorEvents": [{"x": 6, "y": 9, "w": 2, "h": 1}],
        "tags": ["과학기술관", "과학관", "천문관", "돔", "science-center", "planetarium", "dome"],
        "stamps": st,
    })

    # 9. Public Library Hall (12x9)
    st = []
    add_deck(st, "cn_deck_garden", 0, 2, 12, 2)
    add_walls(st, "gl_wall_sandstone", 0, 4, 12, 5, ground_y=8)
    add_sloped_roof(st, "gl_roof_teal", 3, 0, 6, 2)
    add_walls(st, "cn_wall_glass", 3, 2, 6, 7, ground_y=8)
    put(st, "cn_prop_solar_2x1", 1, 2)
    put(st, "cn_prop_solar_2x1", 9, 2)
    put_row(st, "cn_win_ribbon", [4, 5, 6, 7], 3)
    put_row(st, "cn_win_ribbon", [4, 5, 6, 7], 4)
    put_row(st, "gl_win_arched", [1, 2, 9, 10], 5)
    put(st, "gl_sign_civic_2x1", 5, 5)
    put_row(st, "gl_win_arched", [1, 2, 9, 10], 6)
    put_row(st, "cn_win_ribbon", [4, 5, 6, 7], 6)
    put_row(st, "cn_win_casement_lit", [1, 2, 9, 10], 7)
    put(st, "cn_win_casement_lit", 4, 7)
    put(st, "gl_awning_teal_2x1", 5, 7)
    put(st, "cn_win_casement_lit", 7, 7)
    put(st, "gl_win_shop_2x1", 1, 8)
    put(st, "m027_door_palace_colonnade_2x1", 5, 8)
    put(st, "gl_win_shop_2x1", 9, 8)
    buildings.append({
        "id": "m027_cn_public_library",
        "nameKo": "시립공공도서관",
        "nameEn": "Public Library Hall",
        "category": "civic",
        "style": "cn_civic",
        "interior": "library",
        "width": 12, "height": 9,
        "doorEvents": [{"x": 5, "y": 8, "w": 2, "h": 1}],
        "tags": ["도서관", "시립도서관", "공공도서관", "열람실", "library", "public-library", "civic"],
        "stamps": st,
    })

    # 10. Exhibition & Convention Palace (16x10)
    st = []
    add_deck(st, "gl_deck_steel", 0, 3, 16, 2)
    add_walls(st, "gl_wall_civic_white", 0, 5, 16, 5, ground_y=9)
    add_sloped_roof(st, "gl_roof_steel", 4, 0, 8, 3)
    add_walls(st, "gl_wall_glass_dubai", 4, 3, 8, 7, ground_y=9)
    put(st, "m027_prop_cn_flagpole_2x1", 1, 3)
    put(st, "m027_prop_cn_flagpole_2x1", 13, 3)
    put_row(st, "gl_win_ribbon", range(5, 11), 3)
    put_row(st, "gl_win_ribbon", range(5, 11), 4)
    put(st, "gl_win_ribbon", 5, 5)
    put(st, "gl_sign_civic_2x1", 7, 5)
    put(st, "gl_win_ribbon", 10, 5)
    put_row(st, "gl_win_ribbon", [1, 2, 3, 12, 13, 14], 6)
    put_row(st, "gl_win_ribbon", range(5, 11), 6)
    put_row(st, "gl_win_arched", [1, 2, 3, 12, 13, 14], 7)
    put(st, "gl_win_shop_2x1", 5, 7)
    put(st, "gl_win_shop_2x1", 9, 7)
    put(st, "gl_awning_blue_2x1", 1, 8)
    put(st, "cn_awning_red_2x1", 7, 8)
    put(st, "gl_awning_blue_2x1", 13, 8)
    put(st, "gl_door_terminal_2x1", 1, 9)
    put(st, "gl_win_shop_2x1", 5, 9)
    put(st, "m027_door_palace_colonnade_2x1", 7, 9)
    put(st, "gl_win_shop_2x1", 9, 9)
    put(st, "gl_door_terminal_2x1", 13, 9)
    buildings.append({
        "id": "m027_cn_exhibition_palace",
        "nameKo": "국제컨벤션·전시궁전",
        "nameEn": "Exhibition & Convention Palace",
        "category": "civic",
        "style": "cn_modern_landmark",
        "interior": "hall",
        "width": 16, "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 7, "y": 9, "w": 2, "h": 1},
            {"x": 13, "y": 9, "w": 2, "h": 1},
        ],
        "tags": ["컨벤션센터", "전시장", "박람회장", "전시궁전", "exhibition", "convention-center", "expo"],
        "stamps": st,
    })

    # 11. Grand Post & Telecom Building (10x11)
    st = []
    add_deck(st, "cn_deck_conc", 0, 4, 10, 2)
    add_walls(st, "gl_wall_sandstone", 0, 6, 10, 5, ground_y=10)
    add_deck(st, "cn_deck_tile", 2, 0, 6, 3)
    add_walls(st, "cn_wall_xiaoqu", 2, 3, 6, 8, ground_y=10)
    # Broadcast & telecom tower spire grounded on upper tower deck
    put(st, "m027_prop_broadcast_tower_2x2", 4, 0)
    put(st, "cn_prop_sat_dish", 3, 1)
    put(st, "cn_prop_hvac", 1, 4)
    put(st, "gl_prop_antenna", 8, 4)
    for ry in (4, 5, 6):
        put_row(st, "cn_win_arched", [3, 4, 5, 6], ry)
    put(st, "cn_win_casement_lit", 1, 7)
    put(st, "gl_sign_civic_2x1", 4, 7)
    put(st, "cn_win_casement_lit", 8, 7)
    put_row(st, "cn_win_arched", [1, 3, 4, 5, 6, 8], 8)
    put(st, "cn_awning_teal_2x1", 4, 9)
    put_row(st, "cn_win_casement_lit", [1, 3, 6, 8], 10)
    put(st, "gl_door_civic_2x1", 4, 10)
    buildings.append({
        "id": "m027_cn_post_telecom",
        "nameKo": "중앙우체국·전신빌딩",
        "nameEn": "Grand Post & Telecom Building",
        "category": "civic",
        "style": "cn_heritage_civic",
        "interior": "office",
        "width": 10, "height": 11,
        "doorEvents": [
            {"x": 4, "y": 10, "w": 2, "h": 1},
        ],
        "tags": ["우체국", "전신국", "통신빌딩", "우정국", "post-office", "telecom", "civic"],
        "stamps": st,
    })

    # 12. District Courthouse (12x10)
    st = []
    add_deck(st, "cn_deck_conc", 0, 2, 12, 2)
    add_walls(st, "gl_wall_civic_white", 0, 4, 12, 6, ground_y=9)
    add_deck(st, "cn_deck_conc", 3, 0, 6, 2)
    add_walls(st, "gl_wall_civic_white", 3, 2, 6, 8, ground_y=9)
    put(st, "m027_prop_cn_flagpole_2x1", 5, 0)
    put(st, "cn_prop_hvac", 1, 2)
    put(st, "cn_prop_hvac", 10, 2)
    put_row(st, "gl_win_arched", [4, 5, 6, 7], 3)
    put(st, "gl_win_arched", 4, 4)
    put(st, "m027_prop_emblem_2x1", 5, 4)
    put(st, "gl_win_arched", 7, 4)
    for ry in (5, 6, 7):
        put_row(st, "gl_win_arched", [1, 2, 9, 10], ry)
        put_row(st, "gl_win_arched", [4, 5, 6, 7], ry)
    put_row(st, "gl_win_casement_lit", [1, 2, 9, 10], 8)
    put(st, "gl_sign_civic_2x1", 5, 8)
    put(st, "gl_win_casement", 1, 9)
    put(st, "gl_win_casement", 2, 9)
    put(st, "m027_door_palace_colonnade_2x1", 5, 9)
    put(st, "gl_win_casement", 9, 9)
    put(st, "gl_win_casement", 10, 9)
    buildings.append({
        "id": "m027_cn_district_courthouse",
        "nameKo": "인민법원 청사",
        "nameEn": "District Courthouse",
        "category": "civic",
        "style": "cn_civic",
        "interior": "office",
        "width": 12, "height": 10,
        "doorEvents": [{"x": 5, "y": 9, "w": 2, "h": 1}],
        "tags": ["법원", "인민법원", "지방법원", "관공서", "courthouse", "court", "justice"],
        "stamps": st,
    })

    # 13. City Planning Museum (10x9)
    st = []
    add_deck(st, "gl_deck_steel", 0, 2, 10, 2)
    add_walls(st, "cn_wall_glass", 0, 4, 10, 5, ground_y=8)
    add_deck(st, "cn_deck_garden", 2, 0, 6, 2)
    add_walls(st, "gl_wall_civic_white", 2, 2, 6, 7, ground_y=8)
    put(st, "gl_prop_dome_2x2", 4, 0)
    put(st, "cn_prop_sat_dish", 3, 1)
    put(st, "gl_prop_antenna", 6, 1)
    put(st, "cn_prop_hvac", 1, 2)
    put(st, "cn_prop_sat_dish", 8, 2)
    put_row(st, "gl_win_ribbon", [3, 4, 5, 6], 3)
    put_row(st, "gl_win_ribbon", [3, 4, 5, 6], 4)
    put_row(st, "cn_win_ribbon", [1, 8], 5)
    put(st, "gl_sign_civic_2x1", 4, 5)
    put_row(st, "cn_win_ribbon", [1, 3, 4, 5, 6, 8], 6)
    put(st, "cn_win_casement_lit", 1, 7)
    put(st, "gl_awning_teal_2x1", 4, 7)
    put(st, "cn_win_casement_lit", 8, 7)
    put(st, "gl_win_shop_2x1", 1, 8)
    put(st, "gl_door_terminal_2x1", 4, 8)
    put(st, "gl_win_shop_2x1", 7, 8)
    buildings.append({
        "id": "m027_cn_city_planning_museum",
        "nameKo": "도시계획전시관",
        "nameEn": "City Planning Museum",
        "category": "cultural",
        "style": "cn_modern_cultural",
        "interior": "museum",
        "width": 10, "height": 9,
        "doorEvents": [{"x": 4, "y": 8, "w": 2, "h": 1}],
        "tags": ["도시계획전시관", "전시관", "박물관", "상하이전시관", "city-planning", "urban-museum", "exhibition"],
        "stamps": st,
    })

    # 14. Ferry & River Cruise Terminal (14x8)
    st = []
    add_deck(st, "gl_deck_conc", 0, 2, 14, 2)
    add_walls(st, "gl_wall_civic_white", 0, 4, 14, 4, ground_y=7)
    add_sloped_roof(st, "gl_roof_teal", 2, 0, 10, 2)
    add_walls(st, "cn_wall_glass", 2, 2, 10, 6, ground_y=7)
    put(st, "cn_prop_sat_dish", 1, 2)
    put(st, "gl_prop_antenna", 12, 2)
    put_row(st, "gl_win_ribbon", range(3, 11), 3)
    put(st, "cn_win_casement_lit", 1, 4)
    put_row(st, "gl_win_ribbon", [3, 4, 9, 10], 4)
    put(st, "gl_sign_civic_2x1", 6, 4)
    put_row(st, "cn_win_ribbon", [1, 3, 4, 5, 6, 7, 8, 9, 10, 12], 5)
    put(st, "gl_awning_blue_2x1", 3, 6)
    put(st, "gl_win_shop_2x1", 6, 6)
    put(st, "gl_awning_blue_2x1", 9, 6)
    put(st, "cn_win_casement_lit", 1, 7)
    put(st, "gl_door_terminal_2x1", 3, 7)
    put(st, "gl_win_shop_2x1", 6, 7)
    put(st, "gl_door_terminal_2x1", 9, 7)
    put(st, "cn_win_casement_lit", 12, 7)
    buildings.append({
        "id": "m027_cn_ferry_cruise_terminal",
        "nameKo": "강변 페리·크루즈 터미널",
        "nameEn": "Ferry & River Cruise Terminal",
        "category": "transit",
        "style": "cn_modern_transit",
        "interior": "station",
        "width": 14, "height": 8,
        "doorEvents": [
            {"x": 3, "y": 7, "w": 2, "h": 1},
            {"x": 9, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["페리터미널", "크루즈터미널", "여객선부두", "선착장", "ferry-terminal", "river-cruise", "pier"],
        "stamps": st,
    })

    # 15. Long-Distance Bus Terminal (12x8)
    st = []
    add_deck(st, "gl_deck_steel", 7, 2, 5, 2)
    add_walls(st, "gl_wall_industrial", 7, 4, 5, 4, ground_y=7)
    add_deck(st, "cn_deck_conc", 0, 0, 8, 2)
    add_walls(st, "cn_wall_xiaoqu", 0, 2, 8, 6, ground_y=7)
    put(st, "cn_prop_solar_2x1", 1, 0)
    put(st, "cn_prop_hvac", 4, 0)
    put(st, "cn_prop_tank", 6, 0)
    put(st, "gl_prop_skylight_2x1", 9, 2)
    put_row(st, "cn_win_ribbon", [1, 2, 3, 4, 5, 6], 3)
    put(st, "m027_sign_metro_2x1", 2, 4)
    put(st, "cn_sign_gold_red_2x1", 5, 4)
    put(st, "gl_win_factory_2x1", 9, 4)
    put_row(st, "cn_win_casement_lit", [1, 2, 3, 4, 5, 6], 5)
    put(st, "gl_win_factory_2x1", 9, 5)
    put(st, "gl_awning_blue_2x1", 2, 6)
    put(st, "gl_awning_teal_2x1", 5, 6)
    put(st, "cn_win_casement_lit", 1, 7)
    put(st, "gl_door_terminal_2x1", 2, 7)
    put(st, "gl_door_terminal_2x1", 5, 7)
    put(st, "gl_door_loading_2x1", 9, 7)
    buildings.append({
        "id": "m027_cn_bus_terminal",
        "nameKo": "장거리 고속버스터미널",
        "nameEn": "Long-Distance Bus Terminal",
        "category": "transit",
        "style": "cn_modern_transit",
        "interior": "station",
        "width": 12, "height": 8,
        "doorEvents": [
            {"x": 2, "y": 7, "w": 2, "h": 1},
            {"x": 5, "y": 7, "w": 2, "h": 1},
            {"x": 9, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["버스터미널", "고속버스터미널", "시외버스", "객운역", "bus-terminal", "coach-station", "transit"],
        "stamps": st,
    })

    # 16. Cultural Palace with Glazed Roof (14x11)
    st = []
    add_sloped_roof(st, "cn_roof_crimson", 0, 4, 14, 2)
    add_walls(st, "cn_wall_tonglau", 0, 6, 14, 5, ground_y=10)
    add_sloped_roof(st, "cn_roof_gold", 4, 0, 6, 3)
    add_walls(st, "gl_wall_civic_white", 4, 3, 6, 8, ground_y=10)
    put_row(st, "cn_win_lattice", [5, 6, 7, 8], 4)
    put_row(st, "cn_win_lattice", [5, 6, 7, 8], 5)
    put(st, "cn_win_lattice", 5, 6)
    put(st, "cn_sign_gold_red_2x1", 6, 6)
    put(st, "cn_win_lattice", 8, 6)
    for ry in (7, 8):
        put_row(st, "cn_win_lattice", [1, 2, 11, 12], ry)
        put_row(st, "cn_win_arched", [5, 6, 7, 8], ry)
    put(st, "cn_prop_lanterns_2x1", 1, 9)
    put(st, "cn_prop_lanterns_2x1", 6, 9)
    put(st, "cn_prop_lanterns_2x1", 11, 9)
    put(st, "cn_door_crimson_2x1", 1, 10)
    put(st, "m027_door_palace_colonnade_2x1", 6, 10)
    put(st, "cn_door_crimson_2x1", 11, 10)
    buildings.append({
        "id": "m027_cn_cultural_palace",
        "nameKo": "유리기와 문화궁전",
        "nameEn": "Cultural Palace with Glazed Roof",
        "category": "cultural",
        "style": "cn_imperial_civic",
        "interior": "hall",
        "width": 14, "height": 11,
        "doorEvents": [
            {"x": 1, "y": 10, "w": 2, "h": 1},
            {"x": 6, "y": 10, "w": 2, "h": 1},
            {"x": 11, "y": 10, "w": 2, "h": 1},
        ],
        "tags": ["문화궁전", "민족문화궁", "유리기와", "문화회관", "cultural-palace", "glazed-roof", "palace"],
        "stamps": st,
    })

    # 17. Sports & Gymnastics Arena (14x9)
    st = []
    add_deck(st, "gl_deck_conc", 0, 2, 14, 2)
    add_walls(st, "gl_wall_panelka", 0, 4, 14, 5, ground_y=8)
    add_sloped_roof(st, "gl_roof_steel", 2, 0, 10, 3)
    add_walls(st, "cn_wall_glass", 2, 3, 10, 6, ground_y=8)
    put(st, "gl_prop_antenna", 1, 2)
    put(st, "cn_prop_sat_dish", 12, 2)
    put_row(st, "gl_win_ribbon", range(3, 11), 4)
    put(st, "gl_win_ribbon", 3, 5)
    put(st, "gl_win_ribbon", 4, 5)
    put(st, "gl_sign_civic_2x1", 6, 5)
    put(st, "gl_win_ribbon", 9, 5)
    put(st, "gl_win_ribbon", 10, 5)
    put_row(st, "cn_win_casement_lit", [1, 12], 6)
    put_row(st, "gl_win_ribbon", range(3, 11), 6)
    put(st, "gl_awning_red_2x1", 2, 7)
    put(st, "gl_awning_red_2x1", 6, 7)
    put(st, "gl_awning_red_2x1", 10, 7)
    put(st, "gl_door_terminal_2x1", 2, 8)
    put(st, "gl_win_shop_2x1", 4, 8)
    put(st, "gl_door_terminal_2x1", 6, 8)
    put(st, "gl_win_shop_2x1", 8, 8)
    put(st, "gl_door_terminal_2x1", 10, 8)
    buildings.append({
        "id": "m027_cn_sports_arena",
        "nameKo": "실내 체육관·체조 아레나",
        "nameEn": "Sports & Gymnastics Arena",
        "category": "civic",
        "style": "cn_modern_landmark",
        "interior": "hall",
        "width": 14, "height": 9,
        "doorEvents": [
            {"x": 2, "y": 8, "w": 2, "h": 1},
            {"x": 6, "y": 8, "w": 2, "h": 1},
            {"x": 10, "y": 8, "w": 2, "h": 1},
        ],
        "tags": ["체육관", "아레나", "체조경기장", "스포츠센터", "sports-arena", "gymnasium", "stadium"],
        "stamps": st,
    })

    # 18. Television Broadcast Center (10x13)
    st = []
    add_deck(st, "gl_deck_steel", 0, 7, 10, 2)
    add_walls(st, "gl_wall_industrial", 0, 9, 10, 4, ground_y=12)
    add_deck(st, "gl_deck_steel", 2, 0, 6, 3)
    add_walls(st, "gl_wall_glass_dubai", 2, 3, 6, 10, ground_y=12)
    # Iconic grounded broadcast tower spire + satellite dishes
    put(st, "m027_prop_broadcast_tower_2x2", 4, 0)
    put(st, "cn_prop_sat_dish", 3, 1)
    put(st, "gl_prop_antenna", 6, 1)
    put(st, "cn_prop_hvac", 1, 7)
    put(st, "cn_prop_sat_dish", 8, 7)
    for ry in (4, 5, 6, 7, 8):
        put_row(st, "gl_win_ribbon", [3, 4, 5], ry)
    put(st, "cn_sign_neon_teal_1x2", 6, 4)
    put(st, "cn_sign_neon_teal_1x2", 6, 7)
    put(st, "gl_win_ribbon", 3, 9)
    put(st, "gl_sign_civic_2x1", 4, 9)
    put(st, "gl_win_ribbon", 6, 9)
    put_row(st, "cn_win_casement_lit", [1, 8], 10)
    put_row(st, "gl_win_ribbon", [3, 4, 5, 6], 10)
    put(st, "cn_win_casement_lit", 1, 11)
    put(st, "gl_awning_blue_2x1", 4, 11)
    put(st, "cn_win_casement_lit", 8, 11)
    put(st, "cn_win_casement", 1, 12)
    put(st, "gl_door_terminal_2x1", 4, 12)
    put(st, "cn_win_casement", 8, 12)
    buildings.append({
        "id": "m027_cn_tv_broadcast_center",
        "nameKo": "중앙방송국·TV 센터",
        "nameEn": "Television Broadcast Center",
        "category": "civic",
        "style": "cn_modern_landmark",
        "interior": "office",
        "width": 10, "height": 13,
        "doorEvents": [{"x": 4, "y": 12, "w": 2, "h": 1}],
        "tags": ["방송국", "TV센터", "텔레비전", "송신탑", "broadcast-center", "tv-tower", "media"],
        "stamps": st,
    })

    # 19. International Customs Center (12x11)
    st = []
    add_deck(st, "cn_deck_conc", 0, 4, 12, 2)
    add_walls(st, "gl_wall_sandstone", 0, 6, 12, 5, ground_y=10)
    add_deck(st, "cn_deck_tile", 3, 0, 6, 3)
    add_walls(st, "gl_wall_civic_white", 3, 3, 6, 8, ground_y=10)
    # Bund-style rooftop pavilion crown + telecom antennas
    put(st, "cn_prop_pavilion_2x2", 5, 0)
    put(st, "cn_prop_sat_dish", 4, 1)
    put(st, "gl_prop_antenna", 7, 1)
    put(st, "m027_prop_cn_flagpole_2x1", 1, 4)
    put(st, "cn_prop_hvac", 10, 4)
    put_row(st, "gl_win_arched", [4, 5, 6, 7], 4)
    put(st, "gl_win_arched", 4, 5)
    put(st, "m027_prop_emblem_2x1", 5, 5)
    put(st, "gl_win_arched", 7, 5)
    for ry in (6, 7, 8):
        put_row(st, "gl_win_arched", [1, 2, 9, 10], ry)
        put_row(st, "gl_win_arched", [4, 5, 6, 7], ry)
    put_row(st, "cn_win_casement_lit", [1, 2, 9, 10], 9)
    put(st, "gl_sign_civic_2x1", 5, 9)
    put(st, "gl_door_civic_2x1", 1, 10)
    put(st, "m027_door_palace_colonnade_2x1", 5, 10)
    put(st, "gl_door_civic_2x1", 9, 10)
    buildings.append({
        "id": "m027_cn_customs_center",
        "nameKo": "국제세관청사",
        "nameEn": "International Customs Center",
        "category": "civic",
        "style": "cn_heritage_civic",
        "interior": "office",
        "width": 12, "height": 11,
        "doorEvents": [
            {"x": 1, "y": 10, "w": 2, "h": 1},
            {"x": 5, "y": 10, "w": 2, "h": 1},
            {"x": 9, "y": 10, "w": 2, "h": 1},
        ],
        "tags": ["세관", "국제세관", "해관", "와이탄", "customs-house", "customs-center", "civic"],
        "stamps": st,
    })

    # 20. Grand Civic Square Hall (16x11)
    st = []
    add_deck(st, "cn_deck_tile", 0, 3, 16, 2)
    add_walls(st, "gl_wall_civic_white", 0, 5, 16, 6, ground_y=10)
    add_deck(st, "cn_deck_tile", 3, 0, 10, 3)
    add_walls(st, "gl_wall_civic_white", 3, 3, 10, 8, ground_y=10)
    # Monumental central golden pavilion crown flanked by dual Chinese civic flagpoles
    put(st, "cn_prop_pavilion_2x2", 7, 0)
    put(st, "m027_prop_cn_flagpole_2x1", 4, 1)
    put(st, "m027_prop_cn_flagpole_2x1", 10, 1)
    put(st, "gl_prop_skylight_2x1", 1, 3)
    put(st, "gl_prop_skylight_2x1", 13, 3)
    # Ceremonial emblem & symmetrical colonnaded arched bays
    put_row(st, "gl_win_arched", [4, 5, 6, 9, 10, 11], 4)
    put(st, "m027_prop_emblem_2x1", 7, 4)
    for ry in (5, 6, 7):
        put_row(st, "gl_win_arched", [1, 2, 13, 14], ry)
        put_row(st, "gl_win_arched", range(4, 12), ry)
    put_row(st, "cn_win_casement_lit", [1, 2, 13, 14], 8)
    put_row(st, "gl_win_arched", [4, 5, 10, 11], 8)
    put(st, "cn_sign_gold_red_2x1", 7, 8)
    put(st, "cn_prop_lanterns_2x1", 1, 9)
    put(st, "cn_prop_lanterns_2x1", 5, 9)
    put(st, "cn_prop_lanterns_2x1", 9, 9)
    put(st, "cn_prop_lanterns_2x1", 13, 9)
    put(st, "gl_door_civic_2x1", 1, 10)
    put(st, "gl_win_shop_2x1", 4, 10)
    put(st, "m027_door_palace_colonnade_2x1", 7, 10)
    put(st, "gl_win_shop_2x1", 10, 10)
    put(st, "gl_door_civic_2x1", 13, 10)
    buildings.append({
        "id": "m027_cn_civic_square_hall",
        "nameKo": "인민대회당·시민광장 홀",
        "nameEn": "Grand Civic Square Hall",
        "category": "civic",
        "style": "cn_imperial_civic",
        "interior": "hall",
        "width": 16, "height": 11,
        "doorEvents": [
            {"x": 1, "y": 10, "w": 2, "h": 1},
            {"x": 7, "y": 10, "w": 2, "h": 1},
            {"x": 13, "y": 10, "w": 2, "h": 1},
        ],
        "tags": ["인민대회당", "시민광장", "대회당", "광장홀", "civic-square", "great-hall", "landmark"],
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
