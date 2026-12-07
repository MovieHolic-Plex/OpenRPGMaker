"""Pack `m024_cn_xiaoqu_towers` — Modern Chinese Xiaoqu Residential Compounds & High-Rise Towers (`cn`).

Authors 6 bespoke 16px modular parts (`m024_*`) plus 20 distinct modern Chinese Xiaoqu
residential buildings and compound facilities:
  1. Tile-grid 1990s xiaoqu slab with solar water heaters
  2. High-rise modern residential tower
  3. Twin-wing xiaoqu apartment block
  4. 1F-shop podium residential tower
  5. Red-brick danwei walkup apartment
  6. Pastel-tiled southern apartment
  7. Enclosed-balcony urban highrise
  8. Luxury garden-roof condo tower
  9. Xiaoqu main gatehouse & guard lodge
 10. Community activity clubhouse
 11. Compound convenience & parcel hub
 12. Kindergarten inside xiaoqu
 13. Stepped-terrace residential block
 14. Modern glass-balcony apartment
 15. Riverside high-rise residence
 16. Compact studio apartment tower
 17. Courtyard-plan xiaoqu building
 18. Solar-eco new-town apartment
 19. Neo-Chinese roof-capped luxury tower
 20. Grand residential tower landmark

Run:
    PYTHONPATH=harness/building-gen python3 scripts/content/modern-bgen-v2/packs/m024_cn_xiaoqu_towers.py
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

PACK_ID = "m024_cn_xiaoqu_towers"
PACK_CODE = "m024"
REGION = "cn"
PACK_TITLE = "중국 현대 소구 아파트·주택단지 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# 6 Bespoke Chinese Xiaoqu Parts (`m024_*`)
# ---------------------------------------------------------------------------

def make_m024_prop_xiaoqu_num_1x1() -> Image.Image:
    """16x16 Chinese Xiaoqu block number plaque (`8栋 / 8# 소구 동번호판`)."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    b_out = rc("navy", 0)
    b_mid = rc("blue", 3)
    b_hi = rc("blue", 4)
    r_mid = rc("red", 3)
    r_hi = rc("red", 4)
    w_hi = rc("white", 6)
    cw_mid = rc("coolwhite", 4)
    cw_lo = rc("coolwhite", 2)
    y_hi = rc("yellow", 4)

    # Porcelain-enamel Chinese building block badge (x=2..14, y=2..14)
    _fill(im, 2, 2, 14, 14, b_out)
    _fill(im, 3, 3, 13, 13, w_hi)
    # Red top header bar (classic Chinese community unit plate)
    _fill(im, 3, 3, 13, 5, r_mid)
    _fill(im, 3, 3, 13, 4, r_hi)
    _set(im, 4, 3, y_hi)
    _set(im, 11, 3, y_hi)
    # Subtle inner border & lower bevel
    _fill(im, 3, 12, 13, 13, cw_mid)
    _fill(im, 3, 14, 14, 15, cw_lo)

    # Bold blue '8' numeral (x=4..7, y=6..11)
    _fill(im, 4, 6, 8, 11, b_mid)
    _fill(im, 5, 7, 7, 8, w_hi)
    _fill(im, 5, 9, 7, 10, w_hi)
    _set(im, 4, 6, b_hi)

    # Crisp mini '#' / '栋' glyph block on right (x=9..12, y=6..11)
    _fill(im, 9, 7, 13, 8, r_mid)
    _fill(im, 9, 9, 13, 10, r_mid)
    _fill(im, 10, 6, 11, 11, b_mid)
    _fill(im, 11, 6, 12, 11, b_out)
    return im


def make_m024_win_enclosed_balc_2x1() -> Image.Image:
    """32x16 Chinese Xiaoqu enclosed sunroom balcony (`封闭阳台 2x1`).

    Features aluminum sliding sunroom glazing, lower ceramic-tiled parapet rail,
    laundry/sunroom interior depth, and a compact outdoor AC condenser tucked on the side.
    """
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    c_out = rc("concrete", 0)
    c_lo = rc("concrete", 2)
    c_mid = rc("concrete", 4)
    c_hi = rc("concrete", 5)
    cw_hi = rc("coolwhite", 5)
    w_top = rc("white", 6)
    st_out = rc("steel", 0)
    st_dk = rc("steel", 1)
    st_mid = rc("steel", 3)
    st_hi = rc("steel", 5)
    gl_dk = rc("glass", 1)
    gl_mid = rc("glass", 3)
    gl_lt = rc("glass", 4)
    gl_hi = rc("glass", 5)
    cr_mid = rc("cream", 4)
    cr_hi = rc("cream", 5)
    o_hi = rc("orange", 4)

    # Outer balcony structural surround (x=1..31, y=1..15)
    _fill(im, 1, 1, 31, 15, c_out)
    # Upper sunlit balcony slab lintel (y=1..2)
    _fill(im, 2, 1, 30, 2, w_top)
    _fill(im, 2, 2, 30, 3, c_mid)

    # Enclosed 4-pane aluminum sliding glass sunroom (x=2..24, y=3..10)
    _fill(im, 2, 3, 25, 10, st_out)
    _fill(im, 3, 4, 24, 9, gl_mid)
    _fill(im, 3, 4, 24, 5, gl_dk)   # upper soffit shade inside sunroom
    # Warm sunlit indoor curtain / drying cloth hint inside middle pane
    _fill(im, 10, 5, 13, 9, cr_mid)
    _set(im, 11, 5, cr_hi)
    _fill(im, 18, 6, 20, 9, o_hi)
    # Crisp aluminum vertical sliding mullions
    for mx in (8, 14, 20):
        _fill(im, mx, 3, mx + 1, 10, st_hi)
        _set(im, mx, 3, st_dk)
    # Sky specular glints on glass panes
    _set(im, 4, 7, gl_hi); _set(im, 5, 6, gl_hi)
    _set(im, 15, 7, gl_lt); _set(im, 16, 6, gl_hi)
    _set(im, 21, 7, gl_hi); _set(im, 22, 6, gl_lt)

    # Aluminum handrail & lower tiled balcony balustrade (x=2..25, y=10..14)
    _fill(im, 2, 10, 25, 11, st_hi)
    _fill(im, 2, 11, 25, 14, cw_hi)
    for bx in range(4, 24, 4):
        _fill(im, bx, 11, bx + 1, 14, c_lo)
    _fill(im, 2, 13, 25, 14, c_mid)

    # Right recessed AC condenser cage (x=25..30, y=3..14)
    _fill(im, 25, 3, 30, 14, st_dk)
    _fill(im, 26, 5, 29, 12, cw_hi)
    _fill(im, 26, 6, 29, 7, st_mid)
    _fill(im, 26, 8, 29, 9, st_mid)
    _fill(im, 26, 10, 29, 11, st_mid)
    _set(im, 27, 7, st_out); _set(im, 28, 9, st_out)  # fan louver dark grille

    # Lower concrete balcony drip sill + grounded wall shadow (y=14..15)
    _fill(im, 1, 14, 31, 15, c_hi)
    _fill(im, 2, 15, 30, 16, c_lo)
    return im


def make_m024_prop_xiaoqu_gate_sign_3x1() -> Image.Image:
    """48x16 Gilded Chinese Xiaoqu compound gate plaque (`幸福小区 정문 현판 3x1`)."""
    im = Image.new("RGBA", (48, 16), TRANSPARENT)
    r_out = rc("aka", 0)
    r_dk = rc("red", 1)
    r_mid = rc("red", 2)
    r_hi = rc("red", 3)
    y_dk = rc("yellow", 2)
    y_mid = rc("yellow", 3)
    y_hi = rc("yellow", 4)
    y_top = rc("yellow", 5)
    st_out = rc("stone", 0)
    st_mid = rc("stone", 3)
    st_hi = rc("stone", 5)
    st_lo = rc("stone", 1)

    # Carved stone & gold-framed horizontal entrance plaque (x=2..46, y=2..14)
    _fill(im, 2, 2, 46, 14, st_out)
    _fill(im, 3, 3, 45, 13, st_mid)
    _fill(im, 3, 3, 45, 4, st_hi)
    # Decorative traditional fretwork end brackets (x=3..7 and x=41..45)
    for bx0 in (3, 41):
        _fill(im, bx0, 4, bx0 + 4, 12, y_dk)
        _fill(im, bx0 + 1, 5, bx0 + 3, 11, y_hi)
        _set(im, bx0 + 2, 8, r_dk)
    # Inner crimson lacquer signboard field (x=8..40, y=4..12)
    _fill(im, 8, 4, 40, 12, r_out)
    _fill(im, 9, 5, 39, 11, r_mid)
    _fill(im, 9, 5, 39, 6, r_hi)
    # Thin gilded top & bottom trim inside frame
    _fill(im, 8, 4, 40, 5, y_mid)
    _fill(im, 8, 11, 40, 12, y_dk)

    # 4 crisp gilded stylized Hanzi emblem glyphs ("幸 福 小 区") across x=11..37, y=6..10
    glyph_xs = (11, 18, 25, 32)
    for idx, gx in enumerate(glyph_xs):
        if idx == 0:
            # Glyph 1
            _fill(im, gx + 1, 6, gx + 4, 7, y_top)
            _fill(im, gx + 2, 6, gx + 3, 10, y_hi)
            _fill(im, gx, 8, gx + 5, 9, y_hi)
        elif idx == 1:
            # Glyph 2
            _fill(im, gx, 6, gx + 2, 10, y_hi)
            _fill(im, gx + 2, 6, gx + 5, 7, y_top)
            _fill(im, gx + 3, 8, gx + 5, 10, y_hi)
            _set(im, gx + 4, 9, r_mid)
        elif idx == 2:
            # Glyph 3 ("小")
            _fill(im, gx + 2, 6, gx + 3, 10, y_top)
            _set(im, gx, 8, y_hi); _set(im, gx, 9, y_hi)
            _set(im, gx + 4, 8, y_hi); _set(im, gx + 4, 9, y_hi)
        else:
            # Glyph 4 ("区")
            _fill(im, gx, 6, gx + 5, 7, y_top)
            _fill(im, gx, 6, gx + 1, 10, y_hi)
            _fill(im, gx, 9, gx + 5, 10, y_hi)
            _set(im, gx + 2, 8, y_hi); _set(im, gx + 3, 7, y_top)

    # Grounded drop shadow onto wall below
    _fill(im, 3, 14, 45, 15, st_lo)
    return im


def make_m024_crown_neo_cn_cap_4x2() -> Image.Image:
    """64x32 Neo-Chinese tiered hip roof rooftop mechanical crown (`新中式 옥상 지붕캡 4x2`).

    Sits solidly grounded on flat parapet roof decks (`cn_deck_tile` / `cn_deck_conc`),
    evoking modern Neo-Chinese luxury residential high-rise rooftop pavilions with
    upturned ibushi-grey tile eaves, gold ridge line, crimson bracket band, and stone plinth.
    """
    im = Image.new("RGBA", (64, 32), TRANSPARENT)
    ib_out = rc("ibushi", 0)
    ib_dk = rc("ibushi", 1)
    ib_lo = rc("ibushi", 2)
    ib_mid = rc("ibushi", 3)
    ib_hi = rc("ibushi", 4)
    ib_top = rc("ibushi", 5)

    y_mid = rc("yellow", 3)
    y_hi = rc("yellow", 5)
    r_dk = rc("red", 1)
    r_mid = rc("red", 2)
    r_hi = rc("red", 3)

    st_out = rc("stone", 0)
    st_lo = rc("stone", 2)
    st_mid = rc("stone", 4)
    st_hi = rc("stone", 5)
    cr_hi = rc("cream", 5)
    dw_dk = rc("darkwood", 2)
    cd_mid = rc("cedar", 3)

    # 1. Sweeping Neo-Chinese hip roof with slight upturned corner eaves (y=2..18)
    for y in range(2, 19):
        t = (y - 2) / 16.0
        inset = int(round((1.0 - t) * 10))
        x0 = 2 + inset
        x1 = 62 - inset
        if y == 2:
            # Upturned chiwen finials at ridge ends + gold ridge crest
            _fill(im, x0 + 1, y, x1 - 1, y + 1, ib_out)
            _set(im, x0, y, ib_out); _set(im, x1 - 1, y, ib_out)
        elif y == 3:
            _set(im, x0, y, ib_out); _set(im, x1 - 1, y, ib_out)
            _fill(im, x0 + 1, y, x1 - 1, y + 1, y_hi)
            _set(im, x0 + 1, y, y_mid); _set(im, x1 - 2, y, y_mid)
        elif y == 4:
            _set(im, x0, y, ib_out); _set(im, x1 - 1, y, ib_out)
            _fill(im, x0 + 1, y, x1 - 1, y + 1, ib_top)
        elif y == 17:
            # Upturned wing tips at far left/right + bright fascia eave
            _set(im, 1, 16, ib_out); _set(im, 2, 16, ib_hi)
            _set(im, 62, 16, ib_out); _set(im, 61, 16, ib_mid)
            _fill(im, 1, y, 63, y + 1, ib_out)
            _fill(im, 2, y, 62, y + 1, y_hi)
            for rx in range(4, 60, 4):
                _set(im, rx, y, ib_dk)
        elif y == 18:
            _fill(im, 2, y, 62, y + 1, ib_out)
        else:
            _set(im, x0, y, ib_out)
            _set(im, x1 - 1, y, ib_out)
            for x in range(x0 + 1, x1 - 1):
                in_left = (x - x0) < (y - 2) // 2 + 3
                in_right = (x1 - 1 - x) < (y - 2) // 2 + 3
                if y % 3 == 0:
                    col = ib_dk if in_right else ib_lo
                elif x % 4 == 0:
                    col = ib_dk if in_right else ib_mid
                elif in_left:
                    col = ib_top if y < 10 else ib_hi
                elif in_right:
                    col = ib_lo
                else:
                    col = ib_hi if y < 10 else ib_mid
                _set(im, x, y, col)

    # 2. Crimson Neo-Chinese bracket frieze (y=19..21) under eaves
    _fill(im, 7, 19, 57, 22, st_out)
    _fill(im, 8, 19, 56, 21, r_dk)
    _fill(im, 8, 20, 56, 21, r_mid)
    for bx in range(10, 55, 6):
        _fill(im, bx, 19, bx + 2, 21, r_hi)
        _set(im, bx, 20, y_mid)

    # 3. Cream-stone penthouse elevator machine room body (x=8..56, y=21..29)
    _fill(im, 7, 21, 57, 30, st_out)
    _fill(im, 8, 21, 56, 29, st_mid)
    _fill(im, 8, 21, 11, 29, cr_hi)     # sunlit left corner pier
    _fill(im, 53, 21, 56, 29, st_lo)    # shaded right pier
    _fill(im, 8, 21, 56, 22, st_lo)     # shadow cast from bracket band

    # 3 Neo-Chinese wooden lattice mechanical grilles (x=14..24, 27..37, 40..50)
    for vx in (14, 27, 40):
        _fill(im, vx, 23, vx + 10, 28, dw_dk)
        _fill(im, vx + 1, 24, vx + 9, 27, cd_mid)
        _fill(im, vx + 1, 25, vx + 9, 26, dw_dk)
        _fill(im, vx + 3, 24, vx + 4, 27, dw_dk)
        _fill(im, vx + 6, 24, vx + 7, 27, dw_dk)
        _fill(im, vx, 28, vx + 10, 29, st_hi)

    # 4. Grounded granite plinth & roof deck contact shadow (y=29..32)
    _fill(im, 5, 29, 59, 31, st_mid)
    _fill(im, 6, 29, 58, 30, st_hi)
    _fill(im, 4, 31, 60, 32, rc("concrete", 1))
    return im


def make_m024_prop_parcel_locker_2x1() -> Image.Image:
    """32x16 Chinese Xiaoqu smart express parcel locker bank (`丰巢/菜鸟 스마트 택배함 2x1`)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("steel", 0)
    st_dk = rc("steel", 1)
    st_mid = rc("steel", 3)
    st_hi = rc("steel", 5)
    o_dk = rc("orange", 1)
    o_mid = rc("orange", 3)
    o_hi = rc("orange", 4)
    y_hi = rc("yellow", 4)
    y_top = rc("yellow", 5)
    gl_mid = rc("glass", 3)
    gl_hi = rc("glass", 5)
    cw_hi = rc("coolwhite", 5)
    c_lo = rc("concrete", 1)

    # Protective canopy overhang top (x=1..31, y=1..4)
    _fill(im, 1, 1, 31, 4, st_out)
    _fill(im, 2, 2, 30, 3, y_hi)
    _fill(im, 2, 2, 14, 3, y_top)   # sunlit left roof bevel
    _fill(im, 2, 3, 30, 4, o_mid)

    # Main locker cabinet bank (x=2..30, y=4..15)
    _fill(im, 2, 4, 30, 15, st_out)
    _fill(im, 3, 4, 29, 14, cw_hi)

    # Left & Right locker cubby columns (x=3..12 and x=20..29)
    for col_x0, col_x1 in ((3, 12), (20, 29)):
        _fill(im, col_x0, 5, col_x1, 14, o_mid if col_x0 == 3 else y_hi)
        _fill(im, col_x0, 5, col_x0 + 2, 14, o_hi if col_x0 == 3 else y_top)
        # Grid dividers for individual parcel compartments
        for gy in (7, 10, 12):
            _fill(im, col_x0, gy, col_x1, gy + 1, o_dk)
        for gx in (col_x0 + 3, col_x0 + 6):
            _fill(im, gx, 5, gx + 1, 14, o_dk)
        # Tiny locker handles
        for hy in (6, 8, 11):
            _set(im, col_x0 + 2, hy, st_dk)
            _set(im, col_x0 + 5, hy, st_dk)
            _set(im, col_x0 + 8, hy, st_dk)

    # Central smart touchscreen kiosk terminal (x=12..20, y=4..14)
    _fill(im, 12, 4, 20, 14, st_dk)
    _fill(im, 13, 5, 19, 14, st_mid)
    _fill(im, 14, 5, 18, 9, gl_mid)     # glowing blue pickup screen
    _set(im, 15, 6, gl_hi); _set(im, 16, 6, gl_hi)
    _fill(im, 14, 10, 18, 12, st_hi)    # barcode scanner & keypad
    _set(im, 16, 11, rc("green", 4))    # active scanner LED

    # Grounded steel base plinth (y=14..16)
    _fill(im, 2, 14, 30, 15, st_dk)
    _fill(im, 1, 15, 31, 16, c_lo)
    return im


def make_m024_prop_kinder_awning_3x1() -> Image.Image:
    """48x16 Colorful Chinese Xiaoqu kindergarten scalloped canopy (`유치원 레인보우 차양 3x1`)."""
    im = Image.new("RGBA", (48, 16), TRANSPARENT)
    out = rc("ink", 1)
    r_mid, r_hi = rc("red", 3), rc("red", 4)
    y_mid, y_hi = rc("yellow", 3), rc("yellow", 5)
    t_mid, t_hi = rc("teal", 3), rc("teal", 4)
    b_mid, b_hi = rc("blue", 3), rc("blue", 4)
    w_hi = rc("white", 6)
    sh = rc("concrete", 2)

    # Top mounting fascia rail (y=2..4)
    _fill(im, 1, 2, 47, 4, out)
    _fill(im, 2, 3, 46, 4, w_hi)

    # Sloped colorful striped awning fabric (x=1..47, y=4..11)
    stripes = [
        (r_mid, r_hi),
        (y_mid, y_hi),
        (t_mid, t_hi),
        (b_mid, b_hi),
    ]
    _fill(im, 1, 4, 47, 12, out)
    for x in range(2, 46):
        s_idx = ((x - 2) // 4) % len(stripes)
        c_mid, c_hi = stripes[s_idx]
        for y in range(4, 11):
            if y in (4, 5):
                col = c_hi
            elif y == 10:
                col = out if (x - 2) % 4 == 3 else c_mid
            else:
                col = c_hi if (x - 2) % 4 == 0 else c_mid
            _set(im, x, y, col)

    # Scalloped bottom valance edge (y=11..13) + soft cast shadow (y=13..15)
    for x in range(2, 46):
        phase = (x - 2) % 4
        s_idx = ((x - 2) // 4) % len(stripes)
        c_mid, _ = stripes[s_idx]
        if phase in (1, 2):
            _set(im, x, 11, c_mid)
            _set(im, x, 12, out)
            _set(im, x, 13, sh)
        else:
            _set(im, x, 11, out)
            _set(im, x, 12, sh)
    return im


def build_bespoke_parts() -> list[str]:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    parts: list[tuple[str, Image.Image]] = [
        ("m024_prop_xiaoqu_num_1x1", make_m024_prop_xiaoqu_num_1x1()),
        ("m024_win_enclosed_balc_2x1", make_m024_win_enclosed_balc_2x1()),
        ("m024_prop_xiaoqu_gate_sign_3x1", make_m024_prop_xiaoqu_gate_sign_3x1()),
        ("m024_crown_neo_cn_cap_4x2", make_m024_crown_neo_cn_cap_4x2()),
        ("m024_prop_parcel_locker_2x1", make_m024_prop_parcel_locker_2x1()),
        ("m024_prop_kinder_awning_3x1", make_m024_prop_kinder_awning_3x1()),
    ]
    ids: list[str] = []
    for pid, im in parts:
        save_modern_part(im, PARTS_DIR / f"{pid}.png", check_dark0=True)
        ids.append(pid)
    return ids


# ---------------------------------------------------------------------------
# Modular Stamp Helpers
# ---------------------------------------------------------------------------

def deck(prefix: str, x: int, y: int, w: int, h: int) -> dict[str, Any]:
    assert w >= 2 and h >= 2, f"deck {prefix} must be >= 2x2 (got {w}x{h})"
    return {
        "macro": "deck_9slice",
        "x": x, "y": y, "w": w, "h": h,
        "nw": f"{prefix}_nw", "n": f"{prefix}_n", "ne": f"{prefix}_ne",
        "w_edge": f"{prefix}_w", "center": [f"{prefix}_cA", f"{prefix}_cB"], "e_edge": f"{prefix}_e",
        "sw": f"{prefix}_sw", "s": f"{prefix}_s", "se": f"{prefix}_se",
    }


def sloped_roof(prefix: str, x: int, y: int, w: int, h: int) -> list[dict[str, Any]]:
    assert h >= 2 and w >= 2, f"sloped_roof {prefix} needs w>=2, h>=2"
    ops: list[dict[str, Any]] = [
        {"macro": "wall_span", "x": x, "y": y, "w": w,
         "left": f"{prefix}_ridge_l", "mids": [f"{prefix}_ridge_m"], "right": f"{prefix}_ridge_r"},
    ]
    for ry in range(y + 1, y + h - 1):
        ops.append({
            "macro": "wall_span", "x": x, "y": ry, "w": w,
            "left": f"{prefix}_slope_l",
            "mids": [f"{prefix}_slope_mA", f"{prefix}_slope_mB"],
            "right": f"{prefix}_slope_r",
        })
    ops.append({
        "macro": "wall_span", "x": x, "y": y + h - 1, "w": w,
        "left": f"{prefix}_eave_l", "mids": [f"{prefix}_eave_m"], "right": f"{prefix}_eave_r",
    })
    return ops


def walls(prefix: str, x: int, y0: int, y1: int, w: int, *, ground_row: bool = True) -> list[dict[str, Any]]:
    """Fill vertical wall rows from y0..y1 inclusive (gf row at y1 if ground_row)."""
    ops: list[dict[str, Any]] = []
    for gy in range(y0, y1 + 1):
        if ground_row and gy == y1:
            ops.append({
                "macro": "wall_span", "x": x, "y": gy, "w": w,
                "left": f"{prefix}_gf_l", "mids": [f"{prefix}_gf_m"], "right": f"{prefix}_gf_r",
            })
        else:
            mids = [f"{prefix}_mA", f"{prefix}_mB"] if gy % 2 == 0 else [f"{prefix}_mB", f"{prefix}_mA"]
            ops.append({
                "macro": "wall_span", "x": x, "y": gy, "w": w,
                "left": f"{prefix}_l", "mids": mids, "right": f"{prefix}_r",
            })
    return ops


def st(part: str, x: int, y: int) -> dict[str, Any]:
    return {"part": part, "x": x, "y": y}


# ---------------------------------------------------------------------------
# 20 Distinct Modern Chinese Xiaoqu Residential Compounds & High-Rise Towers
# ---------------------------------------------------------------------------

def build_20_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Tile-grid 1990s xiaoqu slab with solar water heaters (13x9)
    s1: list[dict[str, Any]] = [
        deck("cn_deck_conc", 0, 0, 13, 2),
        *walls("cn_wall_xiaoqu", 0, 2, 8, 13, ground_row=True),
        # Classic 1990s rooftop row of Chinese vacuum-tube solar water heaters + tank
        st("cn_prop_solar_2x1", 1, 0),
        st("cn_prop_solar_2x1", 4, 0),
        st("cn_prop_tank", 7, 0),
        st("cn_prop_solar_2x1", 9, 0),
        st("cn_prop_sat_dish", 11, 0),
        # Xiaoqu block number plaques on upper facade corners
        st("m024_prop_xiaoqu_num_1x1", 1, 2),
        st("m024_prop_xiaoqu_num_1x1", 11, 2),
    ]
    for wx in (2, 4, 8, 10):
        s1.append(st("cn_win_casement_lit" if wx in (4, 8) else "cn_win_casement", wx, 2))
    s1.append(st("m024_win_enclosed_balc_2x1", 5, 2))
    for wy in range(3, 8):
        s1.append(st("m024_win_enclosed_balc_2x1", 1, wy))
        s1.append(st("cn_win_casement_lit" if wy % 2 == 0 else "cn_win_casement", 4, wy))
        s1.append(st("m024_win_enclosed_balc_2x1", 5, wy))
        s1.append(st("cn_win_casement", 8, wy))
        s1.append(st("m024_win_enclosed_balc_2x1", 10, wy))
    s1.extend([
        st("cn_win_casement", 1, 8),
        st("cn_door_apt_1x1", 3, 8),
        st("m024_prop_parcel_locker_2x1", 5, 8),
        st("cn_win_casement_lit", 8, 8),
        st("cn_door_apt_1x1", 10, 8),
        st("cn_win_casement", 11, 8),
    ])
    buildings.append({
        "id": "m024_xiaoqu_slab_1990s",
        "nameKo": "90년대 타일 외벽 소구 아파트",
        "nameEn": "1990s Tile-Grid Xiaoqu Slab with Solar Heaters",
        "category": "residential",
        "interior": "apartment",
        "width": 13, "height": 9,
        "doorEvents": [{"x": 3, "y": 8, "w": 1, "h": 1}, {"x": 10, "y": 8, "w": 1, "h": 1}],
        "tags": ["소구", "중국아파트", "태양열온수기", "90년대", "판상형", "xiaoqu", "slab", "solar-heater", "1990s"],
        "stamps": s1,
    })

    # 2. High-rise modern residential tower (9x13)
    s2: list[dict[str, Any]] = [
        deck("cn_deck_tile", 0, 0, 9, 3),
        *walls("gl_wall_sandstone", 0, 3, 10, 9, ground_row=False),
        *walls("cn_wall_hutong", 0, 11, 12, 9, ground_row=True),
        # Grounded rooftop mechanical penthouse + HVAC + antenna
        st("gl_prop_penthouse_2x2", 3, 0),
        st("cn_prop_hvac", 1, 1),
        st("gl_prop_antenna", 7, 0),
        st("m024_prop_xiaoqu_num_1x1", 4, 3),
    ]
    for wx in (1, 2, 6, 7):
        s2.append(st("cn_win_ribbon", wx, 3))
    for wy in range(4, 11):
        s2.append(st("m024_win_enclosed_balc_2x1", 1, wy))
        s2.append(st("cn_win_ribbon" if wy % 2 == 0 else "cn_win_balc", 4, wy))
        s2.append(st("m024_win_enclosed_balc_2x1", 6, wy))
    for wx in (1, 2, 4, 6, 7):
        s2.append(st("cn_win_casement_lit" if wx == 4 else "cn_win_arched", wx, 11))
    s2.extend([
        st("cn_win_shop_2x1", 1, 12),
        st("gl_door_civic_2x1", 4, 12),
        st("m024_prop_parcel_locker_2x1", 6, 12),
    ])
    buildings.append({
        "id": "m024_modern_highrise_tower",
        "nameKo": "현대 고층 소구 주거타워",
        "nameEn": "High-Rise Modern Residential Tower",
        "category": "residential",
        "interior": "apartment",
        "width": 9, "height": 13,
        "doorEvents": [{"x": 4, "y": 12, "w": 2, "h": 1}],
        "tags": ["소구", "고층아파트", "주거타워", "현대아파트", "xiaoqu", "highrise", "tower", "residential"],
        "stamps": s2,
    })

    # 3. Twin-wing xiaoqu apartment block (14x11)
    s3: list[dict[str, Any]] = [
        # Left & right tall wings (x=0..4 and x=9..13, roof y=0..1)
        deck("cn_deck_conc", 0, 0, 5, 2),
        deck("cn_deck_conc", 9, 0, 5, 2),
        *walls("cn_wall_xiaoqu", 0, 2, 10, 5, ground_row=True),
        *walls("cn_wall_xiaoqu", 9, 2, 10, 5, ground_row=True),
        # Recessed central elevator core bridge (x=5..8, roof y=1..2)
        deck("cn_deck_tile", 5, 1, 4, 2),
        *walls("cn_wall_tonglau", 5, 3, 10, 4, ground_row=True),
        # Strictly grounded rooftop props on solid roof cells
        st("cn_prop_solar_2x1", 1, 0),
        st("cn_prop_solar_2x1", 11, 0),
        st("cn_prop_tank", 6, 1),
        st("cn_prop_hvac", 7, 1),
        st("m024_prop_xiaoqu_num_1x1", 2, 2),
        st("m024_prop_xiaoqu_num_1x1", 11, 2),
    ]
    for wy in range(3, 10):
        s3.append(st("m024_win_enclosed_balc_2x1", 1, wy))
        s3.append(st("cn_win_casement_lit" if wy % 2 == 1 else "cn_win_casement", 3, wy))
        s3.append(st("cn_win_ribbon", 6, wy))
        s3.append(st("cn_win_ribbon", 7, wy))
        s3.append(st("cn_win_casement", 10, wy))
        s3.append(st("m024_win_enclosed_balc_2x1", 11, wy))
    s3.extend([
        st("cn_win_casement", 1, 10),
        st("cn_door_apt_1x1", 3, 10),
        st("m024_prop_parcel_locker_2x1", 6, 10),
        st("cn_door_apt_1x1", 10, 10),
        st("cn_win_casement", 12, 10),
    ])
    buildings.append({
        "id": "m024_twin_wing_xiaoqu",
        "nameKo": "쌍익형 대단지 소구 아파트",
        "nameEn": "Twin-Wing Xiaoqu Apartment Block",
        "category": "residential",
        "interior": "apartment",
        "width": 14, "height": 11,
        "doorEvents": [{"x": 3, "y": 10, "w": 1, "h": 1}, {"x": 10, "y": 10, "w": 1, "h": 1}],
        "tags": ["소구", "쌍익아파트", "대단지", "주택단지", "xiaoqu", "twin-wing", "apartment"],
        "stamps": s3,
    })

    # 4. 1F-shop podium residential tower (12x12)
    s4: list[dict[str, Any]] = [
        # Upper residential shaft (x=2..9, roof y=0..1, walls y=2..8)
        deck("cn_deck_conc", 2, 0, 8, 2),
        *walls("gl_wall_sandstone", 2, 2, 8, 8, ground_row=False),
        # Side podium decks (x=0..1 and x=10..11, roof y=7..8)
        deck("cn_deck_tile", 0, 7, 2, 2),
        deck("cn_deck_tile", 10, 7, 2, 2),
        # Full-width 2F commercial podium (x=0..11, y=9..11)
        *walls("cn_wall_xiaoqu", 0, 9, 11, 12, ground_row=True),
        # Rooftop solar & HVAC strictly inside x=2..9, y=0..1
        st("cn_prop_solar_2x1", 3, 0),
        st("cn_prop_hvac", 5, 0),
        st("cn_prop_solar_2x1", 7, 0),
        st("m024_prop_xiaoqu_num_1x1", 3, 2),
        st("cn_sign_gold_red_2x1", 5, 9),
    ]
    for wx in (4, 5, 7, 8):
        s4.append(st("cn_win_balc", wx, 2))
    for wy in range(3, 9):
        s4.append(st("m024_win_enclosed_balc_2x1", 3, wy))
        s4.append(st("cn_win_casement_lit" if wy % 2 == 0 else "cn_win_casement", 6, wy))
        s4.append(st("m024_win_enclosed_balc_2x1", 7, wy))
    # 2F podium windows (y=9) + shopfront awnings (y=10)
    for wx in (1, 3, 8, 10):
        s4.append(st("cn_win_casement_lit", wx, 9))
    s4.extend([
        st("cn_awning_red_2x1", 1, 10),
        st("cn_awning_teal_2x1", 4, 10),
        st("cn_awning_red_2x1", 9, 10),
        # Ground floor street shops + residential side unit door (y=11)
        st("cn_door_shop_2x1", 1, 11),
        st("cn_win_shop_2x1", 4, 11),
        st("cn_door_apt_1x1", 7, 11),
        st("cn_door_shutter_2x1", 9, 11),
    ])
    buildings.append({
        "id": "m024_podium_shop_tower",
        "nameKo": "1층 상가 저층부 소구 타워",
        "nameEn": "1F-Shop Podium Residential Tower",
        "category": "mixed",
        "interior": "apartment",
        "width": 12, "height": 12,
        "doorEvents": [
            {"x": 1, "y": 11, "w": 2, "h": 1},
            {"x": 7, "y": 11, "w": 1, "h": 1},
            {"x": 9, "y": 11, "w": 2, "h": 1},
        ],
        "tags": ["소구", "주상복합", "1층상가", "상가아파트", "xiaoqu", "podium", "shop-residential", "mixed-use"],
        "stamps": s4,
    })

    # 5. Red-brick danwei walkup apartment (12x8)
    s5: list[dict[str, Any]] = [
        *sloped_roof("cn_roof_crimson", 0, 0, 12, 3),
        *walls("cn_wall_shikumen", 0, 3, 7, 12, ground_row=True),
        st("m024_prop_xiaoqu_num_1x1", 1, 3),
        st("m024_prop_xiaoqu_num_1x1", 10, 3),
    ]
    for wx in (2, 3, 5, 6, 8, 9):
        s5.append(st("cn_win_casement_lit" if wx in (3, 8) else "cn_win_casement", wx, 3))
    for wy in range(4, 7):
        s5.append(st("cn_win_balc", 1, wy))
        s5.append(st("cn_win_casement", 2, wy))
        s5.append(st("cn_win_casement_lit" if wy == 5 else "cn_win_casement", 4, wy))
        s5.append(st("cn_win_balc", 5, wy))
        s5.append(st("cn_win_balc", 6, wy))
        s5.append(st("cn_win_casement_lit" if wy == 4 else "cn_win_casement", 7, wy))
        s5.append(st("cn_win_casement", 9, wy))
        s5.append(st("cn_win_balc", 10, wy))
    s5.extend([
        st("cn_win_casement", 1, 7),
        st("cn_door_apt_1x1", 3, 7),
        st("cn_win_casement", 5, 7),
        st("cn_win_casement", 6, 7),
        st("cn_door_apt_1x1", 8, 7),
        st("cn_win_casement", 10, 7),
    ])
    buildings.append({
        "id": "m024_danwei_brick_walkup",
        "nameKo": "적벽돌 단웨이 저층 아파트",
        "nameEn": "Red-Brick Danwei Walkup Apartment",
        "category": "residential",
        "interior": "apartment",
        "width": 12, "height": 8,
        "doorEvents": [{"x": 3, "y": 7, "w": 1, "h": 1}, {"x": 8, "y": 7, "w": 1, "h": 1}],
        "tags": ["단웨이", "적벽돌", "저층아파트", "소구", "복고", "danwei", "red-brick", "walkup", "retro"],
        "stamps": s5,
    })

    # 6. Pastel-tiled southern apartment (10x10)
    s6: list[dict[str, Any]] = [
        deck("cn_deck_tile", 0, 0, 10, 2),
        *walls("cn_wall_tonglau", 0, 2, 9, 10, ground_row=True),
        st("cn_prop_solar_2x1", 1, 0),
        st("cn_prop_hvac", 4, 0),
        st("cn_prop_solar_2x1", 6, 0),
        st("cn_prop_sat_dish", 8, 0),
        st("m024_prop_xiaoqu_num_1x1", 1, 2),
        st("cn_awning_teal_2x1", 4, 8),
        st("cn_prop_arcade_col_1x1", 0, 9),
        st("cn_prop_arcade_col_1x1", 9, 9),
    ]
    for wx in (2, 3, 5, 6, 7, 8):
        s6.append(st("cn_win_balc" if wx in (2, 5, 8) else "cn_win_casement", wx, 2))
    for wy in range(3, 8):
        s6.append(st("m024_win_enclosed_balc_2x1", 1, wy))
        s6.append(st("cn_win_balc", 4, wy))
        s6.append(st("cn_win_casement_lit" if wy % 2 == 0 else "cn_win_casement", 5, wy))
        s6.append(st("m024_win_enclosed_balc_2x1", 7, wy))
    for wx in (1, 2, 7, 8):
        s6.append(st("cn_win_casement_lit", wx, 8))
    s6.extend([
        st("cn_door_apt_1x1", 2, 9),
        st("cn_door_shop_2x1", 4, 9),
        st("cn_win_shop_2x1", 7, 9),
    ])
    buildings.append({
        "id": "m024_southern_pastel_apt",
        "nameKo": "남방 파스텔 타일 소구 아파트",
        "nameEn": "Pastel-Tiled Southern Apartment",
        "category": "residential",
        "interior": "apartment",
        "width": 10, "height": 10,
        "doorEvents": [{"x": 2, "y": 9, "w": 1, "h": 1}, {"x": 4, "y": 9, "w": 2, "h": 1}],
        "tags": ["남방아파트", "광저우", "파스텔", "소구", "아케이드", "southern-china", "pastel", "apartment", "xiaoqu"],
        "stamps": s6,
    })

    # 7. Enclosed-balcony urban highrise (10x13)
    s7: list[dict[str, Any]] = [
        deck("cn_deck_conc", 0, 0, 10, 3),
        *walls("cn_wall_xiaoqu", 0, 3, 11, 10, ground_row=False),
        *walls("cn_wall_hutong", 0, 12, 12, 10, ground_row=True),
        st("gl_prop_cooling_tower_2x2", 1, 0),
        st("cn_prop_solar_2x1", 4, 0),
        st("cn_prop_solar_2x1", 7, 0),
        st("cn_prop_hvac", 4, 1),
        st("cn_prop_tank", 8, 1),
        st("m024_prop_xiaoqu_num_1x1", 1, 3),
        st("m024_prop_xiaoqu_num_1x1", 8, 3),
    ]
    for wx in (2, 4, 6):
        s7.append(st("m024_win_enclosed_balc_2x1", wx, 3))
    for wy in range(4, 12):
        s7.append(st("m024_win_enclosed_balc_2x1", 1, wy))
        s7.append(st("m024_win_enclosed_balc_2x1", 4, wy))
        s7.append(st("m024_win_enclosed_balc_2x1", 7, wy))
    s7.extend([
        st("m024_prop_parcel_locker_2x1", 1, 12),
        st("gl_door_civic_2x1", 4, 12),
        st("cn_win_shop_2x1", 7, 12),
    ])
    buildings.append({
        "id": "m024_enclosed_balc_highrise",
        "nameKo": "폐쇄형 발코니 도심 고층 아파트",
        "nameEn": "Enclosed-Balcony Urban Highrise",
        "category": "residential",
        "interior": "apartment",
        "width": 10, "height": 13,
        "doorEvents": [{"x": 4, "y": 12, "w": 2, "h": 1}],
        "tags": ["발코니", "폐쇄형발코니", "도심고층", "소구", "enclosed-balcony", "highrise", "urban", "xiaoqu"],
        "stamps": s7,
    })

    # 8. Luxury garden-roof condo tower (11x12)
    s8: list[dict[str, Any]] = [
        deck("cn_deck_garden", 0, 0, 11, 3),
        *walls("gl_wall_civic_white", 0, 3, 9, 11, ground_row=False),
        *walls("cn_wall_hutong", 0, 10, 11, 11, ground_row=True),
        # Lush garden roof pavilion + skylight strictly on 11x3 deck
        st("cn_prop_pavilion_2x2", 2, 0),
        st("gl_prop_skylight_2x1", 5, 1),
        st("cn_prop_pavilion_2x2", 7, 0),
        st("m024_prop_xiaoqu_gate_sign_3x1", 4, 10),
    ]
    for wx in (1, 3, 5, 7, 9):
        s8.append(st("cn_win_arched", wx, 3))
    for wy in range(4, 10):
        s8.append(st("m024_win_enclosed_balc_2x1", 1, wy))
        s8.append(st("cn_win_ribbon", 4, wy))
        s8.append(st("cn_win_ribbon", 5, wy))
        s8.append(st("cn_win_ribbon", 6, wy))
        s8.append(st("m024_win_enclosed_balc_2x1", 8, wy))
    for wx in (1, 2, 8, 9):
        s8.append(st("cn_win_arched", wx, 10))
    s8.extend([
        st("cn_win_shop_2x1", 1, 11),
        st("gl_door_terminal_2x1", 4, 11),
        st("cn_door_apt_1x1", 6, 11),
        st("cn_win_shop_2x1", 8, 11),
    ])
    buildings.append({
        "id": "m024_garden_roof_condo",
        "nameKo": "옥상정원 고급 콘도 타워",
        "nameEn": "Luxury Garden-Roof Condo Tower",
        "category": "residential",
        "interior": "apartment",
        "width": 11, "height": 12,
        "doorEvents": [{"x": 4, "y": 11, "w": 2, "h": 1}, {"x": 6, "y": 11, "w": 1, "h": 1}],
        "tags": ["고급아파트", "옥상정원", "콘도", "정자", "소구", "luxury", "garden-roof", "condo", "xiaoqu"],
        "stamps": s8,
    })

    # 9. Xiaoqu main gatehouse & guard lodge (11x6)
    s9: list[dict[str, Any]] = [
        *sloped_roof("cn_roof_grey", 0, 0, 11, 3),
        *walls("cn_wall_hutong", 0, 3, 5, 11, ground_row=True),
        # Symmetrical gated community plaque & festive flanking lanterns
        st("m024_prop_xiaoqu_gate_sign_3x1", 4, 3),
        st("cn_prop_lanterns_2x1", 1, 3),
        st("cn_prop_lanterns_2x1", 8, 3),
        # Guard lodge glowing windows + parcel locker + grand crimson main gate + pedestrian gate
        st("cn_win_casement_lit", 1, 4),
        st("cn_win_lattice", 2, 4),
        st("cn_win_arched", 5, 4),
        st("cn_win_lattice", 8, 4),
        st("cn_win_casement_lit", 9, 4),
        st("m024_prop_parcel_locker_2x1", 1, 5),
        st("cn_door_crimson_2x1", 4, 5),
        st("cn_door_apt_1x1", 6, 5),
        st("cn_win_shop_2x1", 8, 5),
    ]
    buildings.append({
        "id": "m024_xiaoqu_main_gatehouse",
        "nameKo": "소구 정문 게이트하우스·경비실",
        "nameEn": "Xiaoqu Main Gatehouse & Guard Lodge",
        "category": "civic",
        "interior": "guardhouse",
        "width": 11, "height": 6,
        "doorEvents": [{"x": 4, "y": 5, "w": 2, "h": 1}, {"x": 6, "y": 5, "w": 1, "h": 1}],
        "tags": ["소구정문", "경비실", "게이트하우스", "단지출입구", "xiaoqu", "gatehouse", "guard-lodge", "entrance"],
        "stamps": s9,
    })

    # 10. Community activity clubhouse (11x7)
    s10: list[dict[str, Any]] = [
        *sloped_roof("cn_roof_grey", 0, 0, 11, 3),
        *walls("gl_wall_civic_white", 0, 3, 5, 11, ground_row=False),
        *walls("cn_wall_hutong", 0, 6, 6, 11, ground_row=True),
        st("m024_prop_xiaoqu_gate_sign_3x1", 4, 3),
        st("cn_prop_lanterns_2x1", 1, 3),
        st("cn_prop_lanterns_2x1", 8, 3),
    ]
    for wx in (1, 2, 4, 6, 8, 9):
        s10.append(st("cn_win_lattice" if wx in (2, 8) else "cn_win_arched", wx, 4))
    for wx in (1, 3, 5, 7, 9):
        s10.append(st("cn_win_casement_lit" if wx % 2 == 1 else "cn_win_lattice", wx, 5))
    s10.extend([
        st("cn_win_shop_2x1", 1, 6),
        st("gl_door_civic_2x1", 4, 6),
        st("cn_door_apt_1x1", 6, 6),
        st("cn_win_shop_2x1", 8, 6),
    ])
    buildings.append({
        "id": "m024_community_clubhouse",
        "nameKo": "소구 커뮤니티 활동 회관",
        "nameEn": "Community Activity Clubhouse",
        "category": "civic",
        "interior": "clubhouse",
        "width": 11, "height": 7,
        "doorEvents": [{"x": 4, "y": 6, "w": 2, "h": 1}, {"x": 6, "y": 6, "w": 1, "h": 1}],
        "tags": ["커뮤니티센터", "주민회관", "클럽하우스", "소구", "clubhouse", "community", "activity-center", "xiaoqu"],
        "stamps": s10,
    })

    # 11. Compound convenience & parcel hub (9x6)
    s11: list[dict[str, Any]] = [
        deck("cn_deck_conc", 0, 0, 9, 2),
        *walls("cn_wall_xiaoqu", 0, 2, 5, 9, ground_row=True),
        st("cn_prop_solar_2x1", 1, 0),
        st("cn_prop_hvac", 4, 0),
        st("cn_prop_sat_dish", 6, 0),
        st("cn_sign_gold_red_2x1", 1, 2),
        st("gl_sign_civic_2x1", 5, 2),
        # Upper utility room windows (y=3)
        st("cn_win_casement_lit", 1, 3),
        st("cn_win_casement", 3, 3),
        st("cn_win_casement_lit", 5, 3),
        st("cn_win_casement", 7, 3),
        # Shopfront canopies (y=4)
        st("cn_awning_red_2x1", 1, 4),
        st("cn_awning_teal_2x1", 6, 4),
        # Ground floor: convenience store entrance + HiveBox/Cainiao smart parcel locker + delivery shutter
        st("cn_door_shop_2x1", 1, 5),
        st("m024_prop_parcel_locker_2x1", 4, 5),
        st("cn_door_shutter_2x1", 6, 5),
    ]
    buildings.append({
        "id": "m024_compound_parcel_hub",
        "nameKo": "소구 편의점·택배 스테이션",
        "nameEn": "Compound Convenience & Parcel Hub",
        "category": "commercial",
        "interior": "shop",
        "width": 9, "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}, {"x": 6, "y": 5, "w": 2, "h": 1}],
        "tags": ["택배보관함", "차이냐오", "편의점", "소구상가", "parcel-hub", "convenience", "locker", "xiaoqu"],
        "stamps": s11,
    })

    # 12. Kindergarten inside xiaoqu (11x7)
    s12: list[dict[str, Any]] = [
        *sloped_roof("gl_roof_terra", 0, 0, 11, 3),
        *walls("cn_wall_tonglau", 0, 3, 5, 11, ground_row=False),
        *walls("gl_wall_sandstone", 0, 6, 6, 11, ground_row=True),
        # Cheerful rainbow kindergarten awnings on 2F/1F
        st("m024_prop_kinder_awning_3x1", 1, 5),
        st("m024_prop_kinder_awning_3x1", 7, 5),
        st("gl_sign_civic_2x1", 4, 3),
    ]
    for wx in (1, 2, 7, 8, 9):
        s12.append(st("cn_win_arched", wx, 3))
    for wx in (1, 3, 5, 7, 9):
        s12.append(st("cn_win_casement_lit" if wx % 2 == 1 else "cn_win_arched", wx, 4))
    s12.extend([
        st("cn_win_shop_2x1", 1, 6),
        st("gl_door_civic_2x1", 4, 6),
        st("cn_win_shop_2x1", 8, 6),
    ])
    buildings.append({
        "id": "m024_xiaoqu_kindergarten",
        "nameKo": "소구 단지 내 유치원",
        "nameEn": "Kindergarten Inside Xiaoqu",
        "category": "education",
        "interior": "school",
        "width": 11, "height": 7,
        "doorEvents": [{"x": 4, "y": 6, "w": 2, "h": 1}],
        "tags": ["유치원", "어린이집", "소구교육", "보육시설", "kindergarten", "school", "xiaoqu", "education"],
        "stamps": s12,
    })

    # 13. Stepped-terrace residential block (13x10)
    s13: list[dict[str, Any]] = [
        # Cascading 3-tier garden-terrace massing (each tier has 2 solid roof rows)
        deck("cn_deck_garden", 0, 0, 7, 2),
        *walls("gl_wall_sandstone", 0, 2, 8, 7, ground_row=False),
        deck("cn_deck_garden", 7, 2, 3, 2),
        *walls("gl_wall_sandstone", 7, 4, 8, 3, ground_row=False),
        deck("cn_deck_garden", 10, 4, 3, 2),
        *walls("gl_wall_sandstone", 10, 6, 8, 3, ground_row=False),
        # Unified stone ground plinth (x=0..12, y=9)
        *walls("cn_wall_hutong", 0, 9, 9, 13, ground_row=True),
        # Grounded rooftop props on each tier deck
        st("cn_prop_solar_2x1", 1, 0),
        st("gl_prop_skylight_2x1", 4, 0),
        st("cn_prop_hvac", 8, 2),
        st("cn_prop_hvac", 11, 4),
        st("m024_prop_xiaoqu_num_1x1", 1, 2),
    ]
    for wx in (3, 5):
        s13.append(st("cn_win_balc", wx, 2))
    for wy in (3, 4, 5, 6, 7, 8):
        s13.append(st("m024_win_enclosed_balc_2x1", 1, wy))
        s13.append(st("m024_win_enclosed_balc_2x1", 4, wy))
        if wy >= 4:
            s13.append(st("cn_win_balc", 8, wy))
        if wy >= 6:
            s13.append(st("cn_win_balc", 11, wy))
    s13.extend([
        st("cn_win_shop_2x1", 1, 9),
        st("gl_door_civic_2x1", 4, 9),
        st("m024_prop_parcel_locker_2x1", 7, 9),
        st("cn_door_apt_1x1", 10, 9),
        st("cn_win_casement_lit", 11, 9),
    ])
    buildings.append({
        "id": "m024_stepped_terrace_block",
        "nameKo": "계단식 테라스 가든 아파트",
        "nameEn": "Stepped-Terrace Residential Block",
        "category": "residential",
        "interior": "apartment",
        "width": 13, "height": 10,
        "doorEvents": [{"x": 4, "y": 9, "w": 2, "h": 1}, {"x": 10, "y": 9, "w": 1, "h": 1}],
        "tags": ["테라스하우스", "계단식아파트", "가든아파트", "소구", "stepped-terrace", "garden", "xiaoqu"],
        "stamps": s13,
    })

    # 14. Modern glass-balcony apartment (10x12)
    s14: list[dict[str, Any]] = [
        deck("gl_deck_steel", 0, 0, 10, 3),
        *walls("cn_wall_glass", 0, 3, 9, 10, ground_row=False),
        *walls("gl_wall_civic_white", 0, 10, 11, 10, ground_row=True),
        st("gl_prop_penthouse_2x2", 4, 0),
        st("gl_prop_solar_2x1", 1, 1),
        st("gl_prop_solar_2x1", 7, 1),
        st("m024_prop_xiaoqu_num_1x1", 1, 3),
    ]
    for wx in (2, 4, 6, 8):
        s14.append(st("cn_win_ribbon", wx, 3))
    for wy in range(4, 10):
        s14.append(st("m024_win_enclosed_balc_2x1", 1, wy))
        s14.append(st("cn_win_ribbon", 4, wy))
        s14.append(st("cn_win_ribbon", 5, wy))
        s14.append(st("m024_win_enclosed_balc_2x1", 7, wy))
    for wx in (1, 3, 5, 7, 8):
        s14.append(st("cn_win_ribbon", wx, 10))
    s14.extend([
        st("cn_win_shop_2x1", 1, 11),
        st("gl_door_terminal_2x1", 4, 11),
        st("cn_win_shop_2x1", 7, 11),
    ])
    buildings.append({
        "id": "m024_glass_balcony_apt",
        "nameKo": "현대 유리발코니 커튼월 아파트",
        "nameEn": "Modern Glass-Balcony Apartment",
        "category": "residential",
        "interior": "apartment",
        "width": 10, "height": 12,
        "doorEvents": [{"x": 4, "y": 11, "w": 2, "h": 1}],
        "tags": ["유리발코니", "커튼월", "현대아파트", "소구", "glass-balcony", "modern", "curtain-wall", "xiaoqu"],
        "stamps": s14,
    })

    # 15. Riverside high-rise residence (11x13)
    s15: list[dict[str, Any]] = [
        deck("gl_deck_conc", 0, 0, 11, 3),
        *walls("gl_wall_glass_dubai", 0, 3, 10, 11, ground_row=False),
        *walls("gl_wall_civic_white", 0, 11, 12, 11, ground_row=True),
        st("gl_prop_helipad_3x3", 4, 0),
        st("gl_prop_antenna", 2, 0),
        st("cn_prop_hvac", 8, 1),
        st("m024_prop_xiaoqu_num_1x1", 5, 3),
    ]
    for wx in (1, 2, 3, 7, 8, 9):
        s15.append(st("cn_win_ribbon", wx, 3))
    for wy in range(4, 11):
        for wx in range(1, 10):
            s15.append(st("cn_win_balc" if wx in (2, 5, 8) else "cn_win_ribbon", wx, wy))
    for wx in (1, 3, 5, 7, 9):
        s15.append(st("cn_win_arched", wx, 11))
    s15.extend([
        st("cn_win_shop_2x1", 1, 12),
        st("gl_door_terminal_2x1", 4, 12),
        st("cn_win_shop_2x1", 8, 12),
    ])
    buildings.append({
        "id": "m024_riverside_highrise",
        "nameKo": "강변 초고층 리버뷰 레지던스",
        "nameEn": "Riverside High-Rise Residence",
        "category": "residential",
        "interior": "apartment",
        "width": 11, "height": 13,
        "doorEvents": [{"x": 4, "y": 12, "w": 2, "h": 1}],
        "tags": ["강변아파트", "리버뷰", "초고층", "레지던스", "헬기장", "riverside", "highrise", "residence"],
        "stamps": s15,
    })

    # 16. Compact studio apartment tower (6x11)
    s16: list[dict[str, Any]] = [
        deck("cn_deck_tile", 0, 0, 6, 2),
        *walls("gl_wall_panelka", 0, 2, 8, 6, ground_row=False),
        *walls("cn_wall_xiaoqu", 0, 9, 10, 6, ground_row=True),
        st("cn_prop_hvac", 1, 0),
        st("cn_prop_tank", 3, 0),
        st("gl_prop_antenna", 4, 0),
        st("cn_sign_neon_teal_1x2", 5, 7),
    ]
    for wy in range(2, 9):
        for wx in range(1, 5):
            if wy % 3 == 0 and wx in (1, 4):
                s16.append(st("cn_win_balc", wx, wy))
            else:
                s16.append(st("cn_win_casement_lit" if (wx + wy) % 2 == 0 else "cn_win_casement", wx, wy))
    s16.extend([
        st("cn_sign_gold_red_2x1", 1, 9),
        st("cn_door_shop_2x1", 1, 10),
        st("m024_prop_parcel_locker_2x1", 3, 10),
    ])
    buildings.append({
        "id": "m024_compact_studio_tower",
        "nameKo": "도심 소형 원룸·로프트 타워",
        "nameEn": "Compact Studio Apartment Tower",
        "category": "residential",
        "interior": "officetel",
        "width": 6, "height": 11,
        "doorEvents": [{"x": 1, "y": 10, "w": 2, "h": 1}],
        "tags": ["원룸", "로프트", "스튜디오", "소형아파트", "소구", "studio", "compact", "loft", "apartment"],
        "stamps": s16,
    })

    # 17. Courtyard-plan xiaoqu building (14x9)
    s17: list[dict[str, Any]] = [
        # Left & right pitched traditional-modern residential wings (x=0..4 and x=9..13, roof y=0..2)
        *sloped_roof("cn_roof_grey", 0, 0, 5, 3),
        *sloped_roof("cn_roof_grey", 9, 0, 5, 3),
        *walls("cn_wall_shikumen", 0, 3, 8, 5, ground_row=True),
        *walls("cn_wall_shikumen", 9, 3, 8, 5, ground_row=True),
        # Central courtyard garden gallery link (x=5..8, roof y=1..2)
        deck("cn_deck_garden", 5, 1, 4, 2),
        *walls("gl_wall_civic_white", 5, 3, 8, 4, ground_row=True),
        # Rooftop courtyard garden pavilion strictly on x=5..8, y=1..2
        st("cn_prop_pavilion_2x2", 6, 1),
        st("cn_prop_lanterns_2x1", 6, 3),
        st("m024_prop_xiaoqu_num_1x1", 1, 3),
        st("m024_prop_xiaoqu_num_1x1", 12, 3),
    ]
    for wy in range(4, 8):
        s17.append(st("m024_win_enclosed_balc_2x1", 1, wy))
        s17.append(st("cn_win_lattice", 3, wy))
        s17.append(st("cn_win_lattice", 6, wy))
        s17.append(st("cn_win_lattice", 7, wy))
        s17.append(st("cn_win_lattice", 10, wy))
        s17.append(st("m024_win_enclosed_balc_2x1", 11, wy))
    s17.extend([
        st("cn_door_apt_1x1", 2, 8),
        st("cn_door_shikumen_2x1", 6, 8),
        st("cn_door_apt_1x1", 11, 8),
    ])
    buildings.append({
        "id": "m024_courtyard_xiaoqu",
        "nameKo": "중정 회랑형 신중식 소구 주택",
        "nameEn": "Courtyard-Plan Xiaoqu Building",
        "category": "residential",
        "interior": "apartment",
        "width": 14, "height": 9,
        "doorEvents": [
            {"x": 2, "y": 8, "w": 1, "h": 1},
            {"x": 6, "y": 8, "w": 2, "h": 1},
            {"x": 11, "y": 8, "w": 1, "h": 1},
        ],
        "tags": ["중정형", "원락", "소구", "신중식", "정원아파트", "courtyard", "xiaoqu", "neo-chinese"],
        "stamps": s17,
    })

    # 18. Solar-eco new-town apartment (12x10)
    s18: list[dict[str, Any]] = [
        deck("cn_deck_garden", 0, 0, 12, 3),
        *walls("gl_wall_civic_white", 0, 3, 9, 12, ground_row=True),
        # Symmetrical eco rooftop solar water-heater & PV array strictly on 12x3 garden deck
        st("cn_prop_solar_2x1", 1, 0),
        st("cn_prop_solar_2x1", 5, 0),
        st("cn_prop_solar_2x1", 9, 0),
        st("gl_prop_solar_2x1", 2, 1),
        st("gl_prop_skylight_2x1", 5, 1),
        st("gl_prop_solar_2x1", 8, 1),
        st("m024_prop_xiaoqu_num_1x1", 1, 3),
        st("m024_prop_xiaoqu_num_1x1", 10, 3),
    ]
    for wx in (2, 4, 6, 8):
        s18.append(st("m024_win_enclosed_balc_2x1", wx, 3))
    for wy in range(4, 9):
        s18.append(st("m024_win_enclosed_balc_2x1", 1, wy))
        s18.append(st("cn_win_balc", 4, wy))
        s18.append(st("m024_win_enclosed_balc_2x1", 5, wy))
        s18.append(st("cn_win_balc", 8, wy))
        s18.append(st("m024_win_enclosed_balc_2x1", 9, wy))
    s18.extend([
        st("m024_prop_parcel_locker_2x1", 1, 9),
        st("gl_door_civic_2x1", 5, 9),
        st("cn_win_shop_2x1", 9, 9),
    ])
    buildings.append({
        "id": "m024_solar_eco_newtown",
        "nameKo": "친환경 태양광 신도시 아파트",
        "nameEn": "Solar-Eco New-Town Apartment",
        "category": "residential",
        "interior": "apartment",
        "width": 12, "height": 10,
        "doorEvents": [{"x": 5, "y": 9, "w": 2, "h": 1}],
        "tags": ["친환경", "태양광", "신도시", "에코아파트", "소구", "solar", "eco", "new-town", "xiaoqu"],
        "stamps": s18,
    })

    # 19. Neo-Chinese roof-capped luxury tower (10x13)
    s19: list[dict[str, Any]] = [
        deck("cn_deck_tile", 0, 0, 10, 3),
        *walls("gl_wall_sandstone", 0, 3, 10, 10, ground_row=False),
        *walls("cn_wall_hutong", 0, 11, 12, 10, ground_row=True),
        # Signature Neo-Chinese rooftop hip-roof pavilion crown grounded on 10x3 tile deck
        st("m024_crown_neo_cn_cap_4x2", 3, 0),
        st("cn_prop_hvac", 1, 1),
        st("cn_prop_hvac", 8, 1),
        st("cn_sign_gold_red_2x1", 4, 11),
        st("cn_prop_lanterns_2x1", 1, 11),
        st("cn_prop_lanterns_2x1", 7, 11),
    ]
    for wx in (1, 3, 4, 5, 6, 8):
        s19.append(st("cn_win_lattice", wx, 3))
    for wy in range(4, 11):
        s19.append(st("m024_win_enclosed_balc_2x1", 1, wy))
        s19.append(st("cn_win_lattice" if wy % 2 == 0 else "cn_win_ribbon", 4, wy))
        s19.append(st("cn_win_lattice" if wy % 2 == 0 else "cn_win_ribbon", 5, wy))
        s19.append(st("m024_win_enclosed_balc_2x1", 7, wy))
    s19.extend([
        st("cn_win_shop_2x1", 1, 12),
        st("cn_door_crimson_2x1", 4, 12),
        st("cn_win_shop_2x1", 7, 12),
    ])
    buildings.append({
        "id": "m024_neo_cn_luxury_tower",
        "nameKo": "신중식 기와캡 고급 주상타워",
        "nameEn": "Neo-Chinese Roof-Capped Luxury Tower",
        "category": "residential",
        "interior": "apartment",
        "width": 10, "height": 13,
        "doorEvents": [{"x": 4, "y": 12, "w": 2, "h": 1}],
        "tags": ["신중식", "고급타워", "기와캡", "호화아파트", "소구", "neo-chinese", "luxury", "tower", "xiaoqu"],
        "stamps": s19,
    })

    # 20. Grand residential tower landmark (14x13)
    s20: list[dict[str, Any]] = [
        # Central landmark high-rise tower (x=3..10, roof y=0..2, walls y=3..10)
        deck("cn_deck_tile", 3, 0, 8, 3),
        *walls("cn_wall_glass", 3, 3, 10, 8, ground_row=False),
        # Stepped flanking residential wings (x=0..2 and x=11..13, roof y=3..4, walls y=5..10)
        deck("cn_deck_garden", 0, 3, 3, 2),
        deck("cn_deck_garden", 11, 3, 3, 2),
        *walls("gl_wall_sandstone", 0, 5, 10, 3, ground_row=False),
        *walls("gl_wall_sandstone", 11, 5, 10, 3, ground_row=False),
        # Unified grand 2F stone & civic podium (x=0..13, y=11..12)
        *walls("cn_wall_hutong", 0, 11, 12, 14, ground_row=True),
        # Neo-Chinese rooftop crown + antennas + side garden props grounded on solid decks
        st("m024_crown_neo_cn_cap_4x2", 5, 0),
        st("gl_prop_antenna", 4, 0),
        st("gl_prop_antenna", 9, 0),
        st("cn_prop_hvac", 1, 3),
        st("cn_prop_hvac", 12, 3),
        # Grand entrance compound plaque & festive lanterns (symmetric on 14-wide podium)
        st("cn_sign_gold_red_2x1", 6, 11),
        st("cn_prop_lanterns_2x1", 1, 11),
        st("cn_prop_lanterns_2x1", 11, 11),
        st("m024_prop_xiaoqu_num_1x1", 4, 3),
        st("m024_prop_xiaoqu_num_1x1", 9, 3),
    ]
    for wx in (5, 6, 7, 8):
        s20.append(st("cn_win_lattice", wx, 3))
    for wy in range(4, 11):
        s20.append(st("m024_win_enclosed_balc_2x1", 4, wy))
        s20.append(st("cn_win_ribbon", 6, wy))
        s20.append(st("cn_win_ribbon", 7, wy))
        s20.append(st("m024_win_enclosed_balc_2x1", 8, wy))
    for wy in range(5, 11):
        s20.append(st("cn_win_balc", 1, wy))
        s20.append(st("cn_win_balc", 12, wy))
    for wx in (3, 4, 9, 10):
        s20.append(st("cn_win_arched", wx, 11))
    s20.extend([
        st("gl_door_terminal_2x1", 1, 12),
        st("cn_win_shop_2x1", 3, 12),
        st("cn_door_crimson_2x1", 6, 12),
        st("cn_win_shop_2x1", 9, 12),
        st("gl_door_terminal_2x1", 11, 12),
    ])
    buildings.append({
        "id": "m024_grand_xiaoqu_landmark",
        "nameKo": "소구 랜드마크 초고층 대타워",
        "nameEn": "Grand Residential Tower Landmark",
        "category": "residential",
        "interior": "apartment",
        "width": 14, "height": 13,
        "doorEvents": [
            {"x": 1, "y": 12, "w": 2, "h": 1},
            {"x": 6, "y": 12, "w": 2, "h": 1},
            {"x": 11, "y": 12, "w": 2, "h": 1},
        ],
        "tags": ["랜드마크", "초고층", "신중식", "소구", "고급단지", "landmark", "grand-tower", "xiaoqu", "flagship"],
        "stamps": s20,
    })

    return buildings


def main() -> None:
    bespoke = build_bespoke_parts()
    print(f"[{PACK_ID}] generated {len(bespoke)} bespoke parts: {', '.join(bespoke)}")
    buildings = build_20_buildings()
    build_modern_pack(PACK_ID, PACK_CODE, REGION, PACK_TITLE, buildings)


if __name__ == "__main__":
    main()
