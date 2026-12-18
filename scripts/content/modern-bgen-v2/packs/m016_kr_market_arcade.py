"""Global Modern 2,000 Pack `m016_kr_market_arcade` (packCode=`m016`, region=`kr`).

Authors 6 bespoke Korean traditional market & arcade 16px modular parts (`m016_*`)
and 20 distinct Korean traditional market & covered arcade buildings (`widths 5..14`,
`heights 5..10`), compiled and strictly verified via `build_modern_pack(...)`.

Run:
    PYTHONPATH=harness/building-gen python3 scripts/content/modern-bgen-v2/packs/m016_kr_market_arcade.py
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

PACK_ID = "m016_kr_market_arcade"
PACK_CODE = "m016"
REGION = "kr"
PACK_TITLE = "한국 전통 재래시장·상가 아케이드 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# 6 Bespoke Korean Traditional Market & Arcade Parts (`m016_*`)
# ---------------------------------------------------------------------------

def make_m016_sign_market_arch_4x1() -> Image.Image:
    """64x16 festive Korean traditional market arched entrance header sign (`전통시장 아치 간판`)."""
    im = Image.new("RGBA", (64, 16), TRANSPARENT)
    st_dk = rc("steel", 1)
    st_mid = rc("steel", 3)
    st_hi = rc("steel", 5)
    r_out = rc("red", 0)
    r_lo = rc("red", 1)
    r_mid = rc("red", 3)
    r_hi = rc("red", 4)
    y_mid = rc("yellow", 3)
    y_hi = rc("yellow", 4)
    y_bright = rc("yellow", 5)
    b_mid = rc("blue", 3)
    b_hi = rc("blue", 4)
    w_hi = rc("white", 6)

    # Bottom steel mounting brackets anchored to wall facade
    _fill(im, 4, 12, 8, 16, st_dk)
    _fill(im, 5, 13, 7, 15, st_mid)
    _fill(im, 56, 12, 60, 16, st_dk)
    _fill(im, 57, 13, 59, 15, st_mid)

    # Stepped arched steel truss frame & gold crown trim
    _fill(im, 2, 4, 62, 14, st_dk)
    _fill(im, 8, 2, 56, 5, st_dk)
    _fill(im, 18, 1, 46, 3, st_dk)
    _fill(im, 26, 0, 38, 2, st_dk)

    # Gold crown rim following arch contour
    _fill(im, 3, 4, 61, 5, y_mid)
    _fill(im, 9, 3, 55, 4, y_hi)
    _fill(im, 19, 2, 45, 3, y_hi)
    _fill(im, 27, 1, 37, 2, y_bright)

    # Vibrant crimson market signboard face
    _fill(im, 4, 5, 60, 13, r_mid)
    _fill(im, 4, 5, 60, 6, r_hi)
    _fill(im, 4, 12, 60, 13, r_lo)

    # Center blue-and-gold traditional market crest medallion
    _fill(im, 29, 2, 35, 6, st_dk)
    _fill(im, 30, 3, 34, 5, b_mid)
    _set(im, 31, 3, b_hi)
    _set(im, 32, 4, y_bright)

    # Flanking glowing arch fairy bulbs
    for bx in (5, 11, 52, 58):
        _set(im, bx, 4, y_bright)
        _set(im, bx, 13, y_hi)

    # 6 crisp Hangul-inspired square syllable blocks across the banner
    glyphs = [
        [(0, 0), (1, 0), (2, 0), (1, 1), (0, 2), (2, 2), (0, 3), (1, 3), (2, 3), (0, 4), (2, 4)],
        [(0, 0), (1, 0), (2, 0), (0, 1), (0, 2), (1, 2), (2, 2), (1, 3), (0, 4), (1, 4), (2, 4)],
        [(0, 0), (1, 0), (2, 0), (2, 1), (0, 2), (1, 2), (2, 2), (0, 3), (2, 3), (0, 4), (1, 4), (2, 4)],
        [(0, 0), (2, 0), (0, 1), (1, 1), (2, 1), (0, 2), (2, 2), (0, 3), (2, 3), (0, 4), (1, 4), (2, 4)],
        [(1, 0), (0, 1), (2, 1), (0, 2), (2, 2), (0, 3), (1, 3), (2, 3), (2, 4)],
        [(0, 0), (1, 0), (2, 0), (0, 1), (2, 1), (0, 2), (1, 2), (2, 2), (1, 3), (0, 4), (1, 4), (2, 4)],
    ]
    xs = (8, 15, 22, 38, 45, 52)
    for gx, pts in zip(xs, glyphs):
        for dx, dy in pts:
            _set(im, gx + dx, 7 + dy, w_hi)

    # Center ornamental vertical divider bars under medallion
    _fill(im, 31, 7, 33, 11, y_bright)
    # Crisp bottom drop shadow
    _fill(im, 8, 14, 56, 15, r_out)
    _set(im, 14, 2, st_hi)
    _set(im, 49, 2, st_hi)
    return im


def make_m016_prop_stall_produce_2x1() -> Image.Image:
    """32x16 Korean market colorful fruit, produce & banchan stall display (`청과·반찬 좌판`)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    dw_out = rc("darkwood", 1)
    wd_lo = rc("wood", 2)
    wd_mid = rc("wood", 4)
    cd_hi = rc("cedar", 4)
    w_tag = rc("white", 6)

    # Wooden stall counter body flush on bottom row (y=9..15)
    _fill(im, 1, 9, 31, 16, dw_out)
    _fill(im, 2, 10, 30, 14, wd_mid)
    _fill(im, 2, 10, 30, 11, cd_hi)
    for sx in (6, 11, 16, 21, 26):
        _fill(im, sx, 11, sx + 1, 14, wd_lo)
    # Recessed under-counter toe kick shadow
    _fill(im, 3, 14, 29, 15, dw_out)
    _fill(im, 2, 14, 4, 15, wd_lo)
    _fill(im, 28, 14, 30, 15, wd_lo)

    # 4 tilted colorful market crates/baskets sitting on the counter (y=3..10)
    crates = [
        # (x0, crate_ramp, fruit_colors)
        (2, "blue", [rc("red", 3), rc("red", 4), rc("red", 5), rc("orange", 4)]),
        (9, "straw", [rc("foliage", 3), rc("foliage", 5), rc("green", 4), rc("foliage", 6)]),
        (16, "green", [rc("yellow", 3), rc("yellow", 4), rc("yellow", 5), rc("orange", 3)]),
        (23, "red", [rc("orange", 3), rc("orange", 4), rc("orange", 5), rc("red", 4)]),
    ]
    for cx, cramp, fcols in crates:
        c_out = rc(cramp, 1)
        c_mid = rc(cramp, 3)
        c_hi = rc(cramp, 4)
        # Crate rim
        _fill(im, cx, 5, cx + 7, 10, c_out)
        _fill(im, cx + 1, 7, cx + 6, 9, c_mid)
        _fill(im, cx + 1, 9, cx + 6, 10, c_hi)
        # Mounded produce pixels
        for dy in range(4):
            for dx in range(5):
                if dy == 0 and dx in (0, 4):
                    continue
                col = fcols[(dx * 3 + dy * 5 + cx) % len(fcols)]
                _set(im, cx + 1 + dx, 4 + dy, col)
        # Specular produce highlight dot
        _set(im, cx + 2, 4, fcols[2])

    # Crisp white Korean market price-tag cards tucked into two crates
    for tx in (6, 20):
        _fill(im, tx, 2, tx + 3, 5, dw_out)
        _fill(im, tx, 2, tx + 2, 4, w_tag)
        _set(im, tx + 1, 3, rc("red", 3))
    return im


def make_m016_prop_stall_seafood_2x1() -> Image.Image:
    """32x16 Korean fish & seafood wet-market stall (`수산·어물전 수조 & 빨간 다라이`)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("steel", 0)
    st_dk = rc("steel", 1)
    st_mid = rc("steel", 3)
    st_hi = rc("steel", 5)
    cw_mid = rc("coolwhite", 4)
    cw_hi = rc("coolwhite", 5)
    w_ice = rc("white", 6)
    gl_lo = rc("glass", 2)
    gl_mid = rc("glass", 4)
    gl_hi = rc("glass", 6)
    r_out = rc("red", 1)
    r_mid = rc("red", 3)
    r_hi = rc("red", 4)
    t_mid = rc("tile", 4)
    t_hi = rc("tile", 6)
    y_hi = rc("yellow", 5)
    o_mid = rc("orange", 4)

    # Tiled stainless wet-market counter base flush on bottom (y=10..15)
    _fill(im, 1, 10, 31, 16, st_dk)
    _fill(im, 2, 11, 30, 15, cw_mid)
    _fill(im, 2, 11, 30, 12, cw_hi)
    for tx in (6, 11, 16, 21, 26):
        _fill(im, tx, 11, tx + 1, 15, st_mid)
    _fill(im, 1, 15, 31, 16, st_out)

    # Left: glass live-fish aquarium tank (x=2..14, y=4..11)
    _fill(im, 2, 4, 15, 11, st_dk)
    _fill(im, 3, 5, 14, 10, gl_mid)
    _fill(im, 3, 5, 14, 6, gl_hi)
    _fill(im, 3, 9, 14, 10, gl_lo)
    # Tiny silver fish & air bubbles inside tank
    _fill(im, 5, 7, 8, 8, st_hi)
    _set(im, 8, 7, t_mid)
    _fill(im, 10, 8, 12, 9, t_hi)
    _set(im, 4, 6, w_ice)
    _set(im, 12, 6, w_ice)

    # Center-back thin steel lamp post + warm glowing bare market bulb (grounded to counter!)
    _fill(im, 15, 1, 17, 11, st_dk)
    _fill(im, 16, 1, 22, 2, st_mid)
    _fill(im, 20, 2, 23, 3, st_dk)
    _fill(im, 20, 3, 23, 5, o_mid)
    _set(im, 21, 3, y_hi)
    _set(im, 21, 4, w_ice)

    # Right: iconic Korean red rubber basin (`빨간 다라이`) packed with crushed ice & fish (x=17..30, y=5..11)
    _fill(im, 17, 6, 30, 11, r_out)
    _fill(im, 18, 7, 29, 10, r_mid)
    _fill(im, 18, 7, 29, 8, r_hi)
    # Crushed ice mound
    _fill(im, 19, 5, 28, 7, cw_hi)
    _fill(im, 20, 4, 27, 6, w_ice)
    # Silver mackerel / squid silhouettes arranged on ice
    _fill(im, 20, 5, 23, 6, t_mid)
    _set(im, 21, 5, st_hi)
    _fill(im, 24, 5, 27, 6, st_mid)
    _set(im, 25, 5, t_hi)
    _set(im, 22, 6, r_hi)  # crab/shrimp accent
    return im


def make_m016_prop_arcade_vault_2x1() -> Image.Image:
    """32x16 Korean covered market polycarbonate barrel-vault skylight truss (`아케이드 채광 돔`)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("steel", 1)
    st_lo = rc("steel", 2)
    st_mid = rc("steel", 4)
    st_hi = rc("steel", 6)
    gl_lo = rc("glass", 2)
    gl_mid = rc("glass", 4)
    gl_hi = rc("glass", 5)
    gl_spec = rc("glass", 6)
    cw_hi = rc("coolwhite", 5)

    # Grounded steel mounting curb along bottom (y=12..15)
    _fill(im, 1, 12, 31, 15, st_out)
    _fill(im, 2, 12, 30, 14, st_mid)
    _fill(im, 2, 14, 30, 15, st_lo)

    # Curved barrel-vault polycarbonate dome body (y=2..12)
    _fill(im, 2, 4, 30, 12, st_out)
    _fill(im, 4, 2, 28, 5, st_out)
    _fill(im, 3, 5, 29, 12, gl_mid)
    _fill(im, 5, 3, 27, 6, gl_hi)
    # Upper-left sunlit polycarbonate highlight streak
    _fill(im, 5, 3, 27, 4, cw_hi)
    _fill(im, 4, 5, 28, 6, gl_spec)
    # Subtle lower internal vault shade
    _fill(im, 3, 10, 29, 12, gl_lo)

    # Crisp arched structural steel truss ribs every 6px
    for rx in (3, 9, 15, 21, 27):
        _fill(im, rx, 3, rx + 2, 13, st_out)
        _fill(im, rx, 3, rx + 1, 12, st_hi)
    # Longitudinal purlin spine
    _fill(im, 4, 7, 28, 8, st_lo)
    _fill(im, 5, 2, 27, 3, st_hi)
    return im


def make_m016_sign_market_banner_2x1() -> Image.Image:
    """32x16 iconic Korean yellow-and-red '원조/맛집' market signboard (`재래시장 노란 간판`)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    r_out = rc("red", 1)
    r_mid = rc("red", 3)
    r_hi = rc("red", 4)
    y_mid = rc("yellow", 4)
    y_hi = rc("yellow", 5)
    o_lo = rc("orange", 3)
    txt = rc("brick", 0)
    w_hi = rc("white", 6)

    # Bold red outer casing
    _fill(im, 1, 2, 31, 14, r_out)
    _fill(im, 2, 3, 30, 13, r_mid)
    _fill(im, 2, 3, 30, 4, r_hi)

    # Bright warm yellow face
    _fill(im, 3, 4, 29, 12, y_mid)
    _fill(im, 3, 4, 29, 5, y_hi)
    _fill(im, 3, 11, 29, 12, o_lo)

    # Left circular '원조' red stamp badge
    _fill(im, 4, 5, 9, 11, r_mid)
    _set(im, 4, 5, y_mid)
    _set(im, 8, 5, y_mid)
    _set(im, 4, 10, y_mid)
    _set(im, 8, 10, y_mid)
    _fill(im, 5, 6, 8, 10, r_hi)
    _set(im, 6, 7, w_hi)
    _set(im, 6, 8, w_hi)

    # 3 bold dark Hangul-rhythm syllable blocks
    glyphs = [
        [(0, 0), (1, 0), (2, 0), (0, 1), (2, 1), (0, 2), (1, 2), (2, 2), (1, 3), (0, 4), (1, 4), (2, 4)],
        [(1, 0), (0, 1), (2, 1), (0, 2), (1, 2), (2, 2), (0, 3), (2, 3), (0, 4), (1, 4), (2, 4)],
        [(0, 0), (1, 0), (2, 0), (2, 1), (0, 2), (1, 2), (2, 2), (0, 3), (0, 4), (1, 4), (2, 4)],
    ]
    for idx, pts in enumerate(glyphs):
        gx = 11 + idx * 6
        for dx, dy in pts:
            _set(im, gx + dx, 5 + dy, txt)
    # Bottom contact shadow
    _fill(im, 2, 14, 30, 15, r_out)
    return im


def make_m016_prop_lantern_string_2x1() -> Image.Image:
    """32x16 festive Korean market hanging lanterns & pennant string (`시장 초롱등·만국기`)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    wire = rc("steel", 1)
    cap = rc("darkwood", 2)
    pennants = [rc("white", 6), rc("yellow", 4), rc("green", 4), rc("red", 4)]

    # Graceful catenary wire from (0,2) -> (16,5) -> (31,2)
    for x in range(32):
        dist = abs(x - 15.5) / 15.5
        wy = int(round(5 - 3 * (dist * dist)))
        _set(im, x, wy, wire)
        # Tiny triangular festive pennants between lanterns
        if x in (1, 7, 13, 19, 25, 30):
            pc = pennants[(x // 6) % len(pennants)]
            _set(im, x, wy + 1, pc)
            _set(im, x + (1 if x < 31 else 0), wy + 1, pc)
            _set(im, x, wy + 2, pc)

    # 5 glowing alternating traditional paper lanterns anchored to wire
    lantern_styles = [
        (4, rc("red", 2), rc("red", 4), rc("yellow", 5)),
        (10, rc("orange", 2), rc("orange", 4), rc("yellow", 5)),
        (16, rc("blue", 2), rc("blue", 4), rc("coolwhite", 5)),
        (22, rc("red", 2), rc("red", 4), rc("yellow", 5)),
        (28, rc("orange", 2), rc("orange", 4), rc("yellow", 5)),
    ]
    for lx, c_lo, c_mid, c_core in lantern_styles:
        dist = abs(lx - 15.5) / 15.5
        wy = int(round(5 - 3 * (dist * dist)))
        # Top cap attached to wire
        _fill(im, lx - 1, wy + 1, lx + 2, wy + 2, cap)
        # Lantern globe (3x4 with warm bright core)
        _fill(im, lx - 1, wy + 2, lx + 2, wy + 6, c_lo)
        _fill(im, lx - 1, wy + 3, lx + 2, wy + 5, c_mid)
        _set(im, lx, wy + 3, c_core)
        _set(im, lx, wy + 4, c_core)
        # Bottom wooden cap & tassel pixel
        _fill(im, lx - 1, wy + 6, lx + 2, wy + 7, cap)
        _set(im, lx, wy + 7, rc("yellow", 3))
    return im


def build_bespoke_parts() -> None:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    parts: list[tuple[str, Image.Image]] = [
        ("m016_sign_market_arch_4x1", make_m016_sign_market_arch_4x1()),
        ("m016_prop_stall_produce_2x1", make_m016_prop_stall_produce_2x1()),
        ("m016_prop_stall_seafood_2x1", make_m016_prop_stall_seafood_2x1()),
        ("m016_prop_arcade_vault_2x1", make_m016_prop_arcade_vault_2x1()),
        ("m016_sign_market_banner_2x1", make_m016_sign_market_banner_2x1()),
        ("m016_prop_lantern_string_2x1", make_m016_prop_lantern_string_2x1()),
    ]
    for pid, im in parts:
        save_modern_part(im, PARTS_DIR / f"{pid}.png", check_dark0=True)
    print(f"[{PACK_ID}] generated {len(parts)} verified bespoke parts in {PARTS_DIR}")


# ---------------------------------------------------------------------------
# Stamp Assembly Helpers
# ---------------------------------------------------------------------------

def st(part: str, x: int, y: int) -> dict[str, Any]:
    return {"part": part, "x": x, "y": y}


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


def roof_sloped(prefix: str, x: int, y: int, w: int, rows: int = 2) -> list[dict[str, Any]]:
    assert rows >= 2 and w >= 2, f"sloped roof {prefix} must have >=2 rows and >=2 width"
    ops: list[dict[str, Any]] = [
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
        ops.append({
            "macro": "wall_span",
            "x": x,
            "y": y + ry,
            "w": w,
            "left": f"{prefix}_slope_l",
            "mids": [f"{prefix}_slope_mA", f"{prefix}_slope_mB"],
            "right": f"{prefix}_slope_r",
        })
    ops.append({
        "macro": "wall_span",
        "x": x,
        "y": y + rows - 1,
        "w": w,
        "left": f"{prefix}_eave_l",
        "mids": [f"{prefix}_eave_m"],
        "right": f"{prefix}_eave_r",
    })
    return ops


def wall_block(prefix: str, x: int, y: int, w: int, h: int, *, has_gf: bool = True) -> list[dict[str, Any]]:
    assert h >= 1 and w >= 2
    ops: list[dict[str, Any]] = []
    for dy in range(h):
        is_gf = has_gf and (dy == h - 1)
        if is_gf:
            ops.append({
                "macro": "wall_span",
                "x": x,
                "y": y + dy,
                "w": w,
                "left": f"{prefix}_gf_l",
                "mids": [f"{prefix}_gf_m"],
                "right": f"{prefix}_gf_r",
            })
        else:
            ops.append({
                "macro": "wall_span",
                "x": x,
                "y": y + dy,
                "w": w,
                "left": f"{prefix}_l",
                "mids": [f"{prefix}_mA", f"{prefix}_mB"],
                "right": f"{prefix}_r",
            })
    return ops


# ---------------------------------------------------------------------------
# 20 Distinct Korean Traditional Market & Arcade Buildings
# ---------------------------------------------------------------------------

def make_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Traditional market arched gate building (10x7)
    buildings.append({
        "id": "m016_market_arch_gate",
        "nameKo": "전통시장 아치형 입구 상가",
        "nameEn": "Traditional Market Arched Gate Building",
        "category": "commercial",
        "style": "kr",
        "interior": "market",
        "width": 10,
        "height": 7,
        "doorEvents": [{"x": 4, "y": 6, "w": 2, "h": 1}],
        "tags": ["재래시장", "전통시장", "시장입구", "아치", "상가", "market", "gate", "arcade"],
        "stamps": [
            # Left & right lower stall wings (2 roof rows + 3 wall rows)
            *roof_sloped("kr_roof_metal_green", 0, 2, 2, rows=2),
            *wall_block("kr_wall_sangga", 0, 4, 2, 3),
            *roof_sloped("kr_roof_metal_green", 8, 2, 2, rows=2),
            *wall_block("kr_wall_sangga", 8, 4, 2, 3),
            # Central raised hanok market gate pavilion (2 roof rows + 5 wall rows)
            *roof_sloped("kr_roof_hanok", 2, 0, 6, rows=2),
            *wall_block("kr_wall_hanok", 2, 2, 6, 5),
            # Openings & bespoke market entrance decorations
            st("kr_win_hanok_lattice", 2, 2),
            st("kr_win_hanok_lattice", 7, 2),
            st("m016_sign_market_arch_4x1", 3, 3),
            st("m016_prop_lantern_string_2x1", 2, 5),
            st("m016_prop_lantern_string_2x1", 6, 5),
            st("kr_awning_red_2x1", 0, 5),
            st("kr_awning_blue_2x1", 8, 5),
            st("m016_prop_stall_produce_2x1", 0, 6),
            st("m016_prop_stall_seafood_2x1", 8, 6),
            st("gl_door_souq_2x1", 4, 6),
        ],
    })

    # 2. Fruit & produce corner stall-building (7x5)
    buildings.append({
        "id": "m016_fruit_produce_stall",
        "nameKo": "청과·과일 모퉁이 시장상가",
        "nameEn": "Fruit & Produce Corner Stall-Building",
        "category": "commercial",
        "style": "kr",
        "interior": "shop",
        "width": 7,
        "height": 5,
        "doorEvents": [{"x": 2, "y": 4, "w": 2, "h": 1}],
        "tags": ["청과", "과일가게", "채소가게", "재래시장", "좌판", "fruit", "produce", "market"],
        "stamps": [
            *roof_sloped("kr_roof_terracotta", 0, 0, 7, rows=2),
            *wall_block("kr_wall_sangga", 0, 2, 7, 3),
            st("kr_win_casement_lit", 1, 2),
            st("kr_win_casement", 5, 2),
            st("kr_sign_sangga_green_2x1", 2, 2),
            st("kr_awning_orange_2x1", 0, 3),
            st("kr_awning_red_2x1", 5, 3),
            st("m016_prop_stall_produce_2x1", 0, 4),
            st("m016_prop_stall_produce_2x1", 5, 4),
            st("kr_door_sangga_2x1", 2, 4),
        ],
    })

    # 3. Seafood & fish market hall (11x7)
    buildings.append({
        "id": "m016_seafood_fish_hall",
        "nameKo": "수산·활어 어시장관",
        "nameEn": "Seafood & Fish Market Hall",
        "category": "commercial",
        "style": "kr",
        "interior": "market",
        "width": 11,
        "height": 7,
        "doorEvents": [{"x": 4, "y": 6, "w": 2, "h": 1}],
        "tags": ["수산시장", "어시장", "활어", "횟집", "재래시장", "seafood", "fish", "market"],
        "stamps": [
            deck("gl_deck_steel", 0, 0, 11, 3),
            *wall_block("kr_wall_apt", 0, 3, 11, 4),
            # Grounded rooftop skylight vaults & water tank inside solid roof deck
            st("kr_prop_tank_steel", 1, 1),
            st("m016_prop_arcade_vault_2x1", 3, 1),
            st("m016_prop_arcade_vault_2x1", 6, 1),
            st("kr_prop_hvac", 9, 1),
            # Facade windows, signs, awnings & wet seafood stalls
            st("gl_win_factory_2x1", 1, 3),
            st("kr_win_ribbon", 4, 3),
            st("kr_win_ribbon", 6, 3),
            st("gl_win_factory_2x1", 8, 3),
            st("kr_sign_sangga_blue_2x1", 4, 4),
            st("kr_sign_vert_1x2", 10, 3),
            st("kr_awning_blue_2x1", 1, 5),
            st("gl_awning_teal_2x1", 8, 5),
            st("m016_prop_stall_seafood_2x1", 1, 6),
            st("m016_prop_stall_seafood_2x1", 8, 6),
            st("kr_door_shutter_2x1", 4, 6),
        ],
    })

    # 4. Butcher & meat shop building (6x6)
    buildings.append({
        "id": "m016_butcher_meat_shop",
        "nameKo": "정육점·축산물 직판 상가",
        "nameEn": "Butcher & Meat Shop Building",
        "category": "commercial",
        "style": "kr",
        "interior": "shop",
        "width": 6,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
        "tags": ["정육점", "축산물", "한우", "재래시장", "상가", "butcher", "meat", "shop"],
        "stamps": [
            deck("kr_deck_green", 0, 0, 6, 2),
            *wall_block("kr_wall_brick", 0, 2, 6, 4),
            st("kr_prop_tank_steel", 1, 0),
            st("kr_prop_hvac", 4, 0),
            st("kr_win_veranda", 1, 2),
            st("kr_win_veranda", 4, 2),
            st("kr_sign_sangga_red_2x1", 2, 3),
            st("kr_sign_vert_1x2", 5, 2),
            st("kr_awning_red_2x1", 1, 4),
            st("kr_awning_red_2x1", 3, 4),
            st("kr_win_shop_2x1", 3, 5),
            st("kr_door_sangga_2x1", 1, 5),
        ],
    })

    # 5. Rice-cake tteokjip shop (6x5)
    buildings.append({
        "id": "m016_tteokjip_ricecake",
        "nameKo": "전통 떡집·방앗간 상가",
        "nameEn": "Rice-Cake Tteokjip Shop",
        "category": "commercial",
        "style": "kr",
        "interior": "bakery",
        "width": 6,
        "height": 5,
        "doorEvents": [{"x": 1, "y": 4, "w": 2, "h": 1}],
        "tags": ["떡집", "떡방앗간", "한과", "재래시장", "전통", "tteok", "rice-cake", "bakery"],
        "stamps": [
            *roof_sloped("kr_roof_hanok", 0, 0, 6, rows=2),
            *wall_block("kr_wall_hanok", 0, 2, 6, 3),
            st("kr_prop_chimney", 4, 1),
            st("kr_win_hanok_lattice", 1, 2),
            st("kr_win_hanok_lattice", 4, 2),
            st("m016_sign_market_banner_2x1", 2, 2),
            st("m016_prop_lantern_string_2x1", 2, 3),
            st("m016_prop_stall_produce_2x1", 3, 4),
            st("kr_door_hanok_2x1", 1, 4),
        ],
    })

    # 6. Sesame-oil & grain mill shop (5x5)
    buildings.append({
        "id": "m016_sesame_grain_mill",
        "nameKo": "참기름집·곡물 방앗간",
        "nameEn": "Sesame-Oil & Grain Mill Shop",
        "category": "commercial",
        "style": "kr",
        "interior": "shop",
        "width": 5,
        "height": 5,
        "doorEvents": [{"x": 1, "y": 4, "w": 2, "h": 1}],
        "tags": ["기름집", "참기름", "방앗간", "곡물", "재래시장", "mill", "sesame-oil", "market"],
        "stamps": [
            *roof_sloped("kr_roof_metal_green", 0, 0, 5, rows=2),
            *wall_block("kr_wall_sangga", 0, 2, 5, 3),
            st("kr_prop_chimney", 3, 1),
            st("kr_win_casement_lit", 1, 2),
            st("kr_win_casement", 3, 2),
            st("m016_sign_market_banner_2x1", 1, 3),
            st("kr_awning_orange_2x1", 3, 3),
            st("m016_prop_stall_produce_2x1", 3, 4),
            st("kr_door_shutter_2x1", 1, 4),
        ],
    })

    # 7. Kimchi & banchan side-dish shop (7x5)
    buildings.append({
        "id": "m016_kimchi_banchan_shop",
        "nameKo": "김치·반찬 전문 시장상가",
        "nameEn": "Kimchi & Banchan Side-Dish Shop",
        "category": "commercial",
        "style": "kr",
        "interior": "shop",
        "width": 7,
        "height": 5,
        "doorEvents": [{"x": 2, "y": 4, "w": 2, "h": 1}],
        "tags": ["김치", "반찬가게", "젓갈", "재래시장", "상가", "kimchi", "banchan", "deli"],
        "stamps": [
            deck("kr_deck_green", 0, 0, 7, 2),
            *wall_block("kr_wall_sangga", 0, 2, 7, 3),
            st("kr_prop_hvac", 1, 0),
            st("kr_prop_tank_steel", 5, 0),
            st("kr_win_veranda", 1, 2),
            st("kr_win_veranda", 5, 2),
            st("kr_sign_sangga_red_2x1", 2, 2),
            st("kr_awning_red_2x1", 0, 3),
            st("kr_awning_orange_2x1", 5, 3),
            st("m016_prop_stall_produce_2x1", 0, 4),
            st("m016_prop_stall_produce_2x1", 5, 4),
            st("kr_door_sangga_2x1", 2, 4),
        ],
    })

    # 8. Sundae & jokbal market diner (8x6)
    buildings.append({
        "id": "m016_sundae_jokbal_diner",
        "nameKo": "순대·족발 시장 골목 식당",
        "nameEn": "Sundae & Jokbal Market Diner",
        "category": "commercial",
        "style": "kr",
        "interior": "restaurant",
        "width": 8,
        "height": 6,
        "doorEvents": [{"x": 2, "y": 5, "w": 2, "h": 1}],
        "tags": ["순대국", "족발", "시장식당", "국밥", "맛집", "diner", "restaurant", "market"],
        "stamps": [
            deck("kr_deck_green", 0, 0, 8, 2),
            *wall_block("kr_wall_brick", 0, 2, 8, 4),
            st("kr_prop_chimney", 1, 1),
            st("kr_prop_hvac", 3, 0),
            st("kr_prop_oktapbang_2x2", 5, 0),
            st("kr_win_casement_lit", 1, 2),
            st("kr_win_casement_lit", 3, 2),
            st("kr_win_casement_lit", 5, 2),
            st("m016_sign_market_banner_2x1", 1, 3),
            st("kr_sign_sangga_red_2x1", 4, 3),
            st("kr_sign_vert_1x2", 7, 2),
            st("kr_awning_red_2x1", 1, 4),
            st("m016_prop_lantern_string_2x1", 4, 4),
            st("kr_win_shop_2x1", 5, 5),
            st("kr_door_sangga_2x1", 2, 5),
        ],
    })

    # 9. Street-food hotteok / bindaetteok shop (6x5)
    buildings.append({
        "id": "m016_hotteok_bindaetteok",
        "nameKo": "호떡·빈대떡 먹거리 상가",
        "nameEn": "Street-Food Hotteok & Bindaetteok Shop",
        "category": "commercial",
        "style": "kr",
        "interior": "restaurant",
        "width": 6,
        "height": 5,
        "doorEvents": [{"x": 3, "y": 4, "w": 2, "h": 1}],
        "tags": ["호떡", "빈대떡", "분식", "길거리음식", "먹거리", "street-food", "snack", "market"],
        "stamps": [
            *roof_sloped("kr_roof_terracotta", 0, 0, 6, rows=2),
            *wall_block("kr_wall_brick", 0, 2, 6, 3),
            st("kr_win_casement_lit", 1, 2),
            st("kr_win_casement_lit", 4, 2),
            st("m016_sign_market_banner_2x1", 2, 2),
            st("kr_awning_orange_2x1", 0, 3),
            st("m016_prop_lantern_string_2x1", 3, 3),
            st("m016_prop_stall_produce_2x1", 0, 4),
            st("kr_door_shutter_2x1", 3, 4),
        ],
    })

    # 10. Bedding & textile market building (8x7)
    buildings.append({
        "id": "m016_bedding_textile_mart",
        "nameKo": "이불·침구 혼수 시장상가",
        "nameEn": "Bedding & Textile Market Building",
        "category": "commercial",
        "style": "kr",
        "interior": "shop",
        "width": 8,
        "height": 7,
        "doorEvents": [{"x": 2, "y": 6, "w": 2, "h": 1}],
        "tags": ["이불", "침구", "혼수", "직물", "원단", "bedding", "textile", "market"],
        "stamps": [
            deck("kr_deck_tile", 0, 0, 8, 2),
            *wall_block("kr_wall_sangga", 0, 2, 8, 5),
            st("kr_prop_solar_2x1", 1, 0),
            st("kr_prop_tank_steel", 5, 0),
            st("kr_prop_antenna", 6, 1),
            st("kr_win_veranda", 1, 2),
            st("kr_win_veranda", 3, 2),
            st("kr_win_veranda", 5, 2),
            st("kr_sign_sangga_blue_2x1", 1, 3),
            st("kr_sign_sangga_green_2x1", 4, 3),
            st("kr_sign_vert_1x2", 7, 2),
            st("kr_win_shop_2x1", 1, 4),
            st("kr_win_shop_2x1", 5, 4),
            st("kr_awning_blue_2x1", 1, 5),
            st("kr_awning_blue_2x1", 5, 5),
            st("kr_win_shop_2x1", 5, 6),
            st("kr_door_sangga_2x1", 2, 6),
        ],
    })

    # 11. Hanbok & fabric arcade (10x7)
    buildings.append({
        "id": "m016_hanbok_fabric_arcade",
        "nameKo": "한복·주단 포목 아케이드",
        "nameEn": "Hanbok & Fabric Arcade",
        "category": "commercial",
        "style": "kr",
        "interior": "shop",
        "width": 10,
        "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 2, "h": 1},
            {"x": 7, "y": 6, "w": 2, "h": 1},
        ],
        "tags": ["한복", "주단", "포목", "실크", "전통시장", "hanbok", "fabric", "arcade"],
        "stamps": [
            *roof_sloped("kr_roof_hanok", 0, 0, 10, rows=3),
            *wall_block("kr_wall_hanok", 0, 3, 10, 4),
            st("kr_win_hanok_lattice", 1, 3),
            st("kr_win_hanok_lattice", 3, 3),
            st("kr_win_hanok_lattice", 6, 3),
            st("kr_win_hanok_lattice", 8, 3),
            st("m016_sign_market_arch_4x1", 3, 4),
            st("m016_prop_lantern_string_2x1", 1, 5),
            st("m016_prop_lantern_string_2x1", 7, 5),
            st("kr_win_shop_2x1", 4, 6),
            st("kr_door_hanok_2x1", 1, 6),
            st("kr_door_hanok_2x1", 7, 6),
        ],
    })

    # 12. Dried-seafood wholesale building (9x7)
    buildings.append({
        "id": "m016_dried_seafood_wholesale",
        "nameKo": "건어물·멸치 도매상가",
        "nameEn": "Dried-Seafood Wholesale Building",
        "category": "commercial",
        "style": "kr",
        "interior": "warehouse",
        "width": 9,
        "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 2, "h": 1},
            {"x": 4, "y": 6, "w": 2, "h": 1},
        ],
        "tags": ["건어물", "멸치", "도매시장", "수산물", "상가", "dried-seafood", "wholesale", "market"],
        "stamps": [
            deck("kr_deck_conc", 0, 0, 9, 2),
            *wall_block("gl_wall_panelka", 0, 2, 9, 5),
            st("kr_prop_oktapbang_2x2", 1, 0),
            st("kr_prop_hvac", 5, 0),
            st("kr_prop_tank_steel", 7, 0),
            st("kr_win_casement", 1, 2),
            st("kr_win_casement", 3, 2),
            st("kr_win_casement", 6, 2),
            st("kr_sign_sangga_blue_2x1", 4, 3),
            st("kr_sign_vert_1x2", 8, 2),
            st("gl_win_factory_2x1", 1, 4),
            st("kr_win_casement_lit", 6, 4),
            st("m016_sign_market_banner_2x1", 1, 5),
            st("kr_awning_blue_2x1", 4, 5),
            st("m016_prop_stall_seafood_2x1", 6, 6),
            st("gl_door_loading_2x1", 1, 6),
            st("kr_door_shutter_2x1", 4, 6),
        ],
    })

    # 13. Herbal medicine yakryeongsi shop (8x6)
    buildings.append({
        "id": "m016_yakryeongsi_herbal",
        "nameKo": "약령시 한약재·인삼 상가",
        "nameEn": "Herbal Medicine Yakryeongsi Shop",
        "category": "commercial",
        "style": "kr",
        "interior": "shop",
        "width": 8,
        "height": 6,
        "doorEvents": [{"x": 2, "y": 5, "w": 2, "h": 1}],
        "tags": ["약령시", "한약방", "한약재", "인삼", "경동시장", "herbal", "medicine", "traditional"],
        "stamps": [
            *roof_sloped("kr_roof_hanok", 0, 0, 8, rows=2),
            *wall_block("kr_wall_hanok", 0, 2, 8, 4),
            st("kr_win_hanok_lattice", 1, 2),
            st("kr_win_hanok_lattice", 3, 2),
            st("kr_win_hanok_lattice", 4, 2),
            st("kr_win_hanok_lattice", 6, 2),
            st("kr_sign_sangga_green_2x1", 1, 3),
            st("m016_sign_market_banner_2x1", 5, 3),
            st("gl_awning_teal_2x1", 2, 4),
            st("m016_prop_lantern_string_2x1", 5, 4),
            st("kr_win_shop_2x1", 5, 5),
            st("kr_door_hanok_2x1", 2, 5),
        ],
    })

    # 14. Kitchenware & hardware market shop (7x6)
    buildings.append({
        "id": "m016_kitchenware_hardware",
        "nameKo": "주방그릇·철물 종합상가",
        "nameEn": "Kitchenware & Hardware Market Shop",
        "category": "commercial",
        "style": "kr",
        "interior": "shop",
        "width": 7,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
        "tags": ["주방용품", "그릇도매", "철물점", "공구상가", "재래시장", "kitchenware", "hardware", "shop"],
        "stamps": [
            deck("kr_deck_conc", 0, 0, 7, 2),
            *wall_block("gl_wall_industrial", 0, 2, 7, 4),
            st("kr_prop_hvac", 1, 0),
            st("kr_prop_tank_steel", 3, 0),
            st("kr_prop_antenna", 5, 0),
            st("gl_win_factory_2x1", 1, 2),
            st("gl_win_factory_2x1", 4, 2),
            st("kr_sign_sangga_blue_2x1", 1, 3),
            st("kr_sign_sangga_red_2x1", 4, 3),
            st("gl_awning_blue_2x1", 1, 4),
            st("kr_awning_orange_2x1", 4, 4),
            st("kr_win_shop_2x1", 4, 5),
            st("kr_door_shutter_2x1", 1, 5),
        ],
    })

    # 15. 2F market merchant union hall (10x8)
    buildings.append({
        "id": "m016_merchant_union_hall",
        "nameKo": "2층 전통시장 상인회관",
        "nameEn": "2F Market Merchant Union Hall",
        "category": "civic",
        "style": "kr",
        "interior": "office",
        "width": 10,
        "height": 8,
        "doorEvents": [{"x": 4, "y": 7, "w": 2, "h": 1}],
        "tags": ["상인회관", "시장조합", "관리사무소", "회관", "재래시장", "union-hall", "civic", "market"],
        "stamps": [
            # Stepped side office wings (2 roof rows + 4 wall rows)
            deck("kr_deck_conc", 0, 2, 2, 2),
            *wall_block("gl_wall_civic_white", 0, 4, 2, 4),
            deck("kr_deck_conc", 8, 2, 2, 2),
            *wall_block("gl_wall_civic_white", 8, 4, 2, 4),
            # Raised central civic hall tower (2 roof rows + 6 wall rows)
            deck("kr_deck_green", 2, 0, 6, 2),
            *wall_block("gl_wall_civic_white", 2, 2, 6, 6),
            # Grounded rooftop units on solid center deck
            st("kr_prop_solar_2x1", 3, 0),
            st("kr_prop_hvac", 6, 0),
            # Facade ribbon windows, signs & civic entry
            st("kr_win_ribbon", 3, 2),
            st("kr_win_ribbon", 4, 2),
            st("kr_win_ribbon", 5, 2),
            st("kr_win_ribbon", 6, 2),
            st("kr_sign_sangga_green_2x1", 4, 3),
            st("kr_win_casement_lit", 1, 4),
            st("kr_win_casement_lit", 3, 4),
            st("kr_win_casement_lit", 6, 4),
            st("kr_win_casement_lit", 8, 4),
            st("gl_sign_civic_2x1", 4, 5),
            st("kr_win_casement", 1, 6),
            st("kr_win_casement", 8, 6),
            st("kr_win_casement_lit", 3, 7),
            st("kr_win_casement_lit", 6, 7),
            st("gl_door_civic_2x1", 4, 7),
        ],
    })

    # 16. Covered steel-roof market arcade hall (12x7)
    buildings.append({
        "id": "m016_steel_arcade_hall",
        "nameKo": "철골 아케이드 지붕 시장관",
        "nameEn": "Covered Steel-Roof Market Arcade Hall",
        "category": "commercial",
        "style": "kr",
        "interior": "market",
        "width": 12,
        "height": 7,
        "doorEvents": [
            {"x": 3, "y": 6, "w": 2, "h": 1},
            {"x": 7, "y": 6, "w": 2, "h": 1},
        ],
        "tags": ["아케이드", "철골지붕", "현대화시장", "재래시장", "채광지붕", "arcade", "steel-roof", "market"],
        "stamps": [
            *roof_sloped("gl_roof_steel", 0, 0, 12, rows=3),
            *wall_block("kr_wall_sangga", 0, 3, 12, 4),
            # Grounded barrel-vault skylight trusses along mid slope row
            st("m016_prop_arcade_vault_2x1", 2, 1),
            st("m016_prop_arcade_vault_2x1", 5, 1),
            st("m016_prop_arcade_vault_2x1", 8, 1),
            # Facade openings & arcade market signage
            st("gl_win_factory_2x1", 1, 3),
            st("kr_win_ribbon", 4, 3),
            st("kr_win_ribbon", 7, 3),
            st("gl_win_factory_2x1", 9, 3),
            st("m016_sign_market_arch_4x1", 4, 4),
            st("kr_awning_blue_2x1", 1, 5),
            st("kr_awning_red_2x1", 9, 5),
            st("m016_prop_stall_produce_2x1", 1, 6),
            st("kr_win_shop_2x1", 5, 6),
            st("m016_prop_stall_seafood_2x1", 9, 6),
            st("gl_door_terminal_2x1", 3, 6),
            st("gl_door_terminal_2x1", 7, 6),
        ],
    })

    # 17. Wholesale agricultural depot (13x8)
    buildings.append({
        "id": "m016_wholesale_agri_depot",
        "nameKo": "농수산물 도매 물류 창고관",
        "nameEn": "Wholesale Agricultural Depot",
        "category": "industrial",
        "style": "kr",
        "interior": "warehouse",
        "width": 13,
        "height": 8,
        "doorEvents": [
            {"x": 2, "y": 7, "w": 2, "h": 1},
            {"x": 9, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["농수산물", "도매시장", "청과경매장", "가락시장", "물류창고", "wholesale", "agricultural", "depot"],
        "stamps": [
            deck("gl_deck_steel", 0, 0, 13, 3),
            *wall_block("gl_wall_industrial", 0, 3, 13, 5),
            # Grounded industrial rooftop equipment
            st("gl_prop_cooling_tower_2x2", 1, 0),
            st("m016_prop_arcade_vault_2x1", 4, 1),
            st("m016_prop_arcade_vault_2x1", 7, 1),
            st("kr_prop_hvac", 10, 1),
            st("kr_prop_tank_steel", 11, 0),
            # Clerestory warehouse windows, signs & dual loading docks
            st("gl_win_factory_2x1", 1, 3),
            st("gl_win_factory_2x1", 4, 3),
            st("gl_win_factory_2x1", 7, 3),
            st("gl_win_factory_2x1", 10, 3),
            st("kr_sign_sangga_green_2x1", 2, 5),
            st("kr_win_ribbon", 5, 5),
            st("kr_win_ribbon", 6, 5),
            st("kr_win_ribbon", 7, 5),
            st("kr_sign_sangga_blue_2x1", 9, 5),
            st("kr_awning_orange_2x1", 4, 6),
            st("kr_awning_orange_2x1", 7, 6),
            st("m016_prop_stall_produce_2x1", 4, 7),
            st("m016_prop_stall_produce_2x1", 7, 7),
            st("gl_door_loading_2x1", 2, 7),
            st("gl_door_loading_2x1", 9, 7),
        ],
    })

    # 18. Vintage clothing market block (10x8)
    buildings.append({
        "id": "m016_vintage_clothing_block",
        "nameKo": "구제·빈티지 의류 시장상가동",
        "nameEn": "Vintage Clothing Market Block",
        "category": "commercial",
        "style": "kr",
        "interior": "shop",
        "width": 10,
        "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 7, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["구제시장", "빈티지", "동묘", "의류상가", "재래시장", "vintage", "clothing", "market"],
        "stamps": [
            deck("kr_deck_green", 0, 0, 10, 2),
            *wall_block("kr_wall_brick", 0, 2, 10, 6),
            st("kr_prop_tank_steel", 1, 0),
            st("kr_prop_hvac", 3, 1),
            st("kr_prop_antenna", 5, 0),
            st("kr_prop_oktapbang_2x2", 7, 0),
            # Multi-story urban market shop windows & dense Korean sangga signage
            st("kr_win_balc", 1, 2),
            st("kr_win_balc", 3, 2),
            st("kr_win_balc", 5, 2),
            st("kr_win_balc", 7, 2),
            st("kr_sign_sangga_red_2x1", 1, 3),
            st("m016_sign_market_banner_2x1", 4, 3),
            st("kr_sign_sangga_blue_2x1", 7, 3),
            st("kr_sign_vert_1x2", 9, 3),
            st("kr_win_shop_2x1", 1, 4),
            st("kr_win_shop_2x1", 4, 4),
            st("kr_win_shop_2x1", 7, 4),
            st("kr_awning_orange_2x1", 1, 6),
            st("kr_awning_blue_2x1", 7, 6),
            st("kr_win_shop_2x1", 4, 7),
            st("kr_door_sangga_2x1", 1, 7),
            st("kr_door_shutter_2x1", 7, 7),
        ],
    })

    # 19. Night-market food hall (12x8)
    buildings.append({
        "id": "m016_night_market_foodhall",
        "nameKo": "야시장 먹자골목 푸드홀",
        "nameEn": "Night-Market Food Hall",
        "category": "commercial",
        "style": "kr",
        "interior": "restaurant",
        "width": 12,
        "height": 8,
        "doorEvents": [
            {"x": 3, "y": 7, "w": 2, "h": 1},
            {"x": 7, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["야시장", "먹자골목", "포장마차", "푸드홀", "전통시장", "night-market", "food-hall", "dining"],
        "stamps": [
            *roof_sloped("kr_roof_terracotta", 0, 0, 12, rows=3),
            *wall_block("kr_wall_brick", 0, 3, 12, 5),
            st("kr_prop_chimney", 2, 1),
            st("kr_prop_chimney", 9, 1),
            # Warm glowing 2F dining windows
            st("kr_win_casement_lit", 1, 3),
            st("kr_win_casement_lit", 3, 3),
            st("kr_win_casement_lit", 5, 3),
            st("kr_win_casement_lit", 6, 3),
            st("kr_win_casement_lit", 8, 3),
            st("kr_win_casement_lit", 10, 3),
            # Arch header, banners, festive hanging lanterns & food stalls
            st("m016_sign_market_banner_2x1", 1, 4),
            st("m016_sign_market_arch_4x1", 4, 4),
            st("kr_sign_sangga_red_2x1", 9, 4),
            st("m016_prop_lantern_string_2x1", 1, 5),
            st("m016_prop_lantern_string_2x1", 5, 5),
            st("m016_prop_lantern_string_2x1", 9, 5),
            st("kr_awning_red_2x1", 1, 6),
            st("kr_awning_orange_2x1", 9, 6),
            st("m016_prop_stall_produce_2x1", 1, 7),
            st("kr_win_shop_2x1", 5, 7),
            st("m016_prop_stall_seafood_2x1", 9, 7),
            st("gl_door_souq_2x1", 3, 7),
            st("gl_door_souq_2x1", 7, 7),
        ],
    })

    # 20. Grand Namdaemun / Gwangjang style market hall (14x10)
    buildings.append({
        "id": "m016_grand_gwangjang_hall",
        "nameKo": "남대문·광장 대형 전통시장관",
        "nameEn": "Grand Namdaemun-Gwangjang Market Hall",
        "category": "commercial",
        "style": "kr",
        "interior": "market",
        "width": 14,
        "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 6, "y": 9, "w": 2, "h": 1},
            {"x": 11, "y": 9, "w": 2, "h": 1},
        ],
        "tags": ["남대문시장", "광장시장", "대형시장", "전통시장", "랜드마크", "아케이드", "gwangjang", "namdaemun", "grand-market", "landmark"],
        "stamps": [
            # Flanking traditional hanok corner pavilions (2 roof rows + 6 wall rows each)
            *roof_sloped("kr_roof_hanok", 0, 2, 3, rows=2),
            *wall_block("kr_wall_hanok", 0, 4, 3, 6),
            *roof_sloped("kr_roof_hanok", 11, 2, 3, rows=2),
            *wall_block("kr_wall_hanok", 11, 4, 3, 6),
            # Grand raised central arcade atrium (3 roof deck rows + 7 wall rows)
            deck("kr_deck_tile", 3, 0, 8, 3),
            *wall_block("kr_wall_sangga", 3, 3, 8, 7),
            # Triple skylight barrel vaults crowning central roof deck
            st("m016_prop_arcade_vault_2x1", 4, 1),
            st("m016_prop_arcade_vault_2x1", 6, 1),
            st("m016_prop_arcade_vault_2x1", 8, 1),
            # Upper clerestory ribbon gallery & hanok wing lattice windows
            st("kr_win_ribbon", 4, 3),
            st("kr_win_ribbon", 5, 3),
            st("kr_win_ribbon", 6, 3),
            st("kr_win_ribbon", 7, 3),
            st("kr_win_ribbon", 8, 3),
            st("kr_win_ribbon", 9, 3),
            st("kr_win_hanok_lattice", 1, 5),
            st("kr_win_hanok_lattice", 12, 5),
            st("kr_win_shop_2x1", 4, 5),
            st("kr_win_shop_2x1", 8, 5),
            # Multi-tier Korean market signage, arch crest & lantern garlands
            st("kr_sign_sangga_red_2x1", 4, 4),
            st("kr_sign_sangga_blue_2x1", 8, 4),
            st("m016_sign_market_arch_4x1", 5, 6),
            st("m016_sign_market_banner_2x1", 1, 7),
            st("m016_prop_lantern_string_2x1", 4, 7),
            st("m016_prop_lantern_string_2x1", 6, 7),
            st("m016_prop_lantern_string_2x1", 8, 7),
            st("m016_sign_market_banner_2x1", 11, 7),
            st("kr_awning_red_2x1", 1, 8),
            st("kr_awning_orange_2x1", 3, 8),
            st("kr_awning_blue_2x1", 9, 8),
            st("kr_awning_red_2x1", 11, 8),
            # Ground-floor bustling stalls & triple entrances
            st("m016_prop_stall_produce_2x1", 3, 9),
            st("m016_prop_stall_seafood_2x1", 9, 9),
            st("kr_door_hanok_2x1", 1, 9),
            st("gl_door_souq_2x1", 6, 9),
            st("kr_door_hanok_2x1", 11, 9),
        ],
    })

    return buildings


def main() -> None:
    build_bespoke_parts()
    buildings = make_buildings()
    build_modern_pack(PACK_ID, PACK_CODE, REGION, PACK_TITLE, buildings)


if __name__ == "__main__":
    main()
