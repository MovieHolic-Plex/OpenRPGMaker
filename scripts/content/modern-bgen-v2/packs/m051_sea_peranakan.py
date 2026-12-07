"""Pack m051 (`m051_sea_peranakan`) — 20 Distinct Singapore/Penang/Malacca Peranakan Pastel Shophouses & Five-Foot-Way Arcades.

Region: `sea` (Southeast Asia) · Pack Code: `m051` · Global Modern 2,000 (`modern_city`).

Generates:
  1. 6 bespoke verified 16px modular parts (`m051_*`) in:
       tiledata/modern-city/global2000/packs/m051_sea_peranakan/parts/
  2. 20 distinct Peranakan pastel shophouses, kopi-tiam cafes, Nyonya restaurants,
     heritage hotels, craft rows, glass-attic lofts & grand Straits-Chinese mansions
     compiled to true 2-layer RPG Maker tiles + contact sheet + manifest in:
       tiledata/modern-city/global2000/packs/m051_sea_peranakan/

Strict guarantees:
  - Locked `fable-city.json` palette (pv=0, av=0, #000000=0px, pixelDiff=0)
  - >= 2 roof rows on every building and setback wing
  - Grounded props only on solid roof/wall cells, zero floating parts (8-conn gate)
  - Flush bottom-row `doorEvents`, zero opening overlaps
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

PACK_ID = "m051_sea_peranakan"
PACK_CODE = "m051"
REGION = "sea"
PACK_TITLE = "동남아 페라나칸 파스텔 숍하우스 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# 6 Bespoke Peranakan Shophouse & Five-Foot-Way Modular Parts (`m051_*`)
# ---------------------------------------------------------------------------

def make_m051_sign_kopitiam_2x1() -> Image.Image:
    """32x16 Classic Singapore/Penang Kopi-Tiam gilded gold-on-crimson wooden fascia signboard."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    wd_out = rc("darkwood", 1)
    wd_mid = rc("wood", 3)
    rd_lo = rc("red", 1)
    rd_mid = rc("red", 2)
    rd_hi = rc("red", 3)
    yl_lo = rc("orange", 3)
    yl_mid = rc("yellow", 3)
    yl_hi = rc("yellow", 4)
    yl_top = rc("yellow", 5)
    tl_mid = rc("teal", 3)
    cr_hi = rc("cream", 6)

    # Carved darkwood & gilt outer plaque frame
    _fill(im, 1, 2, 31, 14, wd_out)
    _fill(im, 2, 3, 30, 13, rd_mid)
    _fill(im, 2, 3, 30, 4, yl_hi)     # top gilded rim
    _fill(im, 2, 12, 30, 13, yl_mid)  # lower gilded trim
    _fill(im, 2, 4, 3, 12, yl_mid)    # left gold molding
    _fill(im, 29, 4, 30, 12, yl_lo)   # right shaded gold molding
    _fill(im, 3, 4, 29, 5, rd_hi)     # sunlit crimson top strip
    _fill(im, 3, 11, 29, 12, rd_lo)   # shaded lower crimson edge

    # Corner Peranakan turquoise ceramic tile rosette dots
    for cx, cy in ((3, 4), (28, 4), (3, 11), (28, 11)):
        _set(im, cx, cy, tl_mid)

    # Left traditional floral kopi cup + steam emblem (x=4..9, y=5..11)
    _fill(im, 4, 7, 9, 11, cr_hi)
    _fill(im, 5, 8, 8, 10, tl_mid)    # jade floral band on kopi cup
    _set(im, 9, 8, cr_hi)             # cup handle
    _set(im, 9, 9, cr_hi)
    _fill(im, 4, 10, 9, 11, yl_hi)    # saucer base
    _set(im, 5, 5, yl_top)            # rising kopi steam wisps
    _set(im, 7, 5, yl_top)
    _set(im, 6, 6, cr_hi)

    # Traditional gold-leaf vertical/block shop lettering rhythm ("KOPI TIAM")
    for lx in (11, 15, 19, 23):
        _fill(im, lx, 5, lx + 3, 10, yl_top)
        _set(im, lx + 1, 6, rd_mid)
        _set(im, lx + 1, 8, rd_mid if lx in (11, 19) else yl_hi)
        _set(im, lx + 2, 9, yl_mid)
    _fill(im, 27, 6, 28, 10, yl_hi)

    # Grounded lower mounting bevel
    _fill(im, 2, 14, 30, 15, wd_mid)
    return im


def make_m051_sign_peranakan_2x1() -> Image.Image:
    """32x16 Ornate Straits-Chinese teal-and-gold lacquer Peranakan boutique/clan fascia plaque."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    tl_out = rc("teal", 0)
    tl_lo = rc("teal", 1)
    tl_mid = rc("teal", 2)
    tl_hi = rc("teal", 4)
    pk_mid = rc("pink", 3)
    pk_hi = rc("pink", 4)
    yl_mid = rc("yellow", 3)
    yl_hi = rc("yellow", 4)
    yl_top = rc("yellow", 5)
    cr_hi = rc("cream", 6)

    # Scalloped Straits-Chinese scroll plaque body
    _fill(im, 2, 1, 30, 15, tl_out)
    _fill(im, 1, 3, 31, 13, tl_out)
    _fill(im, 2, 3, 30, 13, tl_mid)
    _fill(im, 3, 2, 29, 14, tl_mid)

    # Gold baroque inner border
    _fill(im, 3, 2, 29, 3, yl_hi)
    _fill(im, 3, 13, 29, 14, yl_mid)
    _fill(im, 2, 4, 3, 12, yl_hi)
    _fill(im, 29, 4, 30, 12, yl_mid)

    # Center-left pink lotus / Nyonya porcelain medallion (x=4..9, y=5..11)
    _fill(im, 5, 5, 9, 11, pk_mid)
    _fill(im, 4, 6, 10, 10, pk_hi)
    _fill(im, 6, 7, 8, 9, yl_top)
    _set(im, 5, 6, cr_hi)

    # Crisp cream & gold Straits-Chinese serif lettering blocks (x=12..27)
    for lx in (12, 15, 18, 21, 24):
        _fill(im, lx, 5, lx + 2, 11, cr_hi)
        if lx in (12, 18, 24):
            _set(im, lx + 1, 7, tl_lo)
            _set(im, lx, 5, yl_top)
        else:
            _set(im, lx + 1, 9, tl_hi)
            _set(im, lx + 1, 6, yl_hi)
    _fill(im, 27, 6, 28, 10, pk_hi)

    # Bottom decorative drop shadow
    _fill(im, 4, 14, 28, 15, tl_lo)
    return im


def make_m051_awning_peranakan_2x1() -> Image.Image:
    """32x16 Pastel Peranakan pink, teal & cream striped scalloped verandah awning."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    pk_out = rc("pink", 0)
    pk_lo = rc("pink", 2)
    pk_mid = rc("pink", 3)
    pk_hi = rc("pink", 4)
    tl_lo = rc("teal", 2)
    tl_mid = rc("teal", 3)
    tl_hi = rc("teal", 4)
    cr_mid = rc("cream", 4)
    cr_hi = rc("cream", 6)
    yl_hi = rc("yellow", 4)
    ink_sh = rc("ink", 1)

    # Top mounting valance rod with brass finials
    _fill(im, 1, 2, 31, 4, pk_out)
    _fill(im, 2, 3, 30, 4, cr_hi)
    _set(im, 1, 3, yl_hi)
    _set(im, 30, 3, yl_hi)

    # Sloped alternating pastel pink / cream / teal tropical canvas bands (y=4..10)
    for y in range(4, 11):
        for x in range(1, 31):
            phase = (x - 1) % 6
            if phase in (0, 1):
                col = pk_hi if y <= 5 else (pk_lo if y >= 9 else pk_mid)
            elif phase == 2:
                col = cr_hi if y <= 7 else cr_mid
            elif phase in (3, 4):
                col = tl_hi if y <= 5 else (tl_lo if y >= 9 else tl_mid)
            else:
                col = cr_hi if y <= 7 else cr_mid
            _set(im, x, y, col)

    # Scalloped trim fringe & cast shadow underneath (y=11..14)
    _fill(im, 1, 11, 31, 12, pk_out)
    _fill(im, 2, 11, 30, 12, yl_hi)
    for x in range(1, 31):
        flap = (x % 3) != 0
        band_pink = ((x // 3) % 2) == 0
        _set(im, x, 12, pk_mid if band_pink else tl_mid)
        _set(im, x, 13, pk_out if flap else ink_sh)
        if flap:
            _set(im, x, 14, ink_sh)
    return im


def make_m051_win_peranakan_2x1() -> Image.Image:
    """32x16 Iconic twin Peranakan louvered shutter bay with stained-glass fanlights & majolica tile dado."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    wh = rc("white", 6)
    cr_lo = rc("cream", 2)
    cr_mid = rc("cream", 4)
    cr_hi = rc("cream", 5)
    wd_out = rc("wood", 1)
    tl_out = rc("teal", 0)
    tl_lo = rc("teal", 2)
    tl_mid = rc("teal", 3)
    tl_hi = rc("teal", 4)
    gr_lo = rc("green", 1)
    gr_mid = rc("green", 3)
    gr_hi = rc("green", 4)
    pk_hi = rc("pink", 4)
    yl_hi = rc("yellow", 4)
    gl_hi = rc("glass", 5)

    # Outer cream plaster architrave & molded top hood (y=0..15)
    _fill(im, 1, 0, 31, 15, cr_lo)
    _fill(im, 1, 0, 31, 2, wh)       # crisp top molded hood cornice
    _fill(im, 2, 2, 30, 14, cr_hi)
    _fill(im, 2, 2, 3, 14, wh)       # left plaster pilaster highlight
    _fill(im, 15, 2, 17, 14, wh)     # center Corinthian stucco pier
    _fill(im, 16, 2, 17, 14, cr_mid)

    # Twin arched Peranakan openings (left x=3..14, right x=17..28)
    for bx in (3, 17):
        # Recessed dark wood frame
        _fill(im, bx, 2, bx + 12, 12, wd_out)
        # Stained-glass fanlight transom (y=3..5): jewel pink / gold / turquoise panes
        _fill(im, bx + 1, 3, bx + 4, 5, pk_hi)
        _fill(im, bx + 4, 3, bx + 8, 5, yl_hi)
        _fill(im, bx + 8, 3, bx + 11, 5, gl_hi)
        _fill(im, bx + 1, 5, bx + 11, 6, wh)  # white transom bar

        # Twin emerald/teal wooden louvered shutters (y=6..11)
        _fill(im, bx + 1, 6, bx + 6, 11, gr_mid if bx == 3 else tl_mid)
        _fill(im, bx + 6, 6, bx + 11, 11, gr_mid if bx == 3 else tl_mid)
        _fill(im, bx + 5, 6, bx + 7, 11, tl_out)  # center shutter seam
        for sy in (7, 9):
            _fill(im, bx + 2, sy, bx + 5, sy + 1, gr_hi if bx == 3 else tl_hi)
            _fill(im, bx + 2, sy + 1, bx + 5, sy + 2, gr_lo if bx == 3 else tl_lo)
            _fill(im, bx + 7, sy, bx + 10, sy + 1, gr_hi if bx == 3 else tl_hi)
            _fill(im, bx + 7, sy + 1, bx + 10, sy + 2, gr_lo if bx == 3 else tl_lo)

    # Continuous Peranakan glazed majolica floral tile sill & dado apron (y=12..15)
    _fill(im, 1, 12, 31, 13, wh)
    for tx in range(2, 30):
        c = pk_hi if (tx % 4 == 0) else (tl_hi if (tx % 4 == 2) else (yl_hi if tx % 4 == 1 else cr_hi))
        _set(im, tx, 13, c)
    _fill(im, 1, 14, 31, 15, wd_out)
    return im


def make_m051_prop_gable_crest_2x1() -> Image.Image:
    """32x16 Ornate Straits-Chinese Baroque stucco parapet pediment crest (grounded onto roof ridge)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    cr_out = rc("cream", 1)
    cr_lo = rc("cream", 2)
    cr_mid = rc("cream", 4)
    cr_hi = rc("cream", 5)
    wh = rc("white", 6)
    pk_mid = rc("pink", 3)
    pk_hi = rc("pink", 4)
    tl_mid = rc("teal", 3)
    tl_hi = rc("teal", 4)
    yl_hi = rc("yellow", 4)
    yl_top = rc("yellow", 5)

    # Wide grounded cornice base spanning x=1..31, y=11..15 (solidly merges into roof tiles below)
    _fill(im, 1, 11, 31, 16, cr_out)
    _fill(im, 2, 11, 30, 12, wh)
    _fill(im, 2, 12, 30, 15, cr_hi)
    _fill(im, 2, 14, 30, 15, cr_lo)

    # Stepped Baroque stucco volutes & central arched pediment (y=2..11)
    _fill(im, 4, 8, 28, 12, cr_out)
    _fill(im, 5, 9, 27, 12, cr_hi)
    _fill(im, 8, 5, 24, 9, cr_out)
    _fill(im, 9, 6, 23, 11, cr_hi)
    _fill(im, 12, 3, 20, 6, cr_out)
    _fill(im, 13, 4, 19, 8, wh)
    # Finial orb crown at peak (y=1..3, 100% 8-connected)
    _fill(im, 14, 1, 18, 4, cr_out)
    _fill(im, 15, 2, 17, 4, yl_top)

    # Top-left sunlit white volute highlights
    _fill(im, 5, 8, 9, 9, wh)
    _fill(im, 9, 5, 13, 6, wh)
    _fill(im, 13, 3, 19, 4, wh)

    # Central Peranakan floral porcelain medallion (x=13..19, y=6..11)
    _fill(im, 13, 6, 19, 11, tl_mid)
    _fill(im, 14, 7, 18, 10, pk_hi)
    _fill(im, 15, 8, 17, 9, yl_top)

    # Flanking turquoise & rose ceramic frieze accents along base & scrolls
    for fx in (6, 9, 22, 25):
        _fill(im, fx, 10, fx + 2, 12, tl_hi if fx in (6, 25) else pk_mid)
    for fx in range(4, 28, 4):
        _set(im, fx, 13, tl_mid if (fx // 4) % 2 == 0 else yl_hi)
    _fill(im, 26, 9, 27, 12, cr_mid)
    return im


def make_m051_prop_lantern_pair_1x1() -> Image.Image:
    """16x16 Wall-mounted Peranakan crimson-and-gold silk five-foot-way hanging lantern & timber bracket."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    wd_out = rc("darkwood", 1)
    wd_mid = rc("wood", 3)
    rd_out = rc("red", 0)
    rd_lo = rc("red", 1)
    rd_mid = rc("red", 3)
    rd_hi = rc("red", 4)
    og_hi = rc("orange", 4)
    yl_hi = rc("yellow", 4)
    yl_top = rc("yellow", 5)

    # Carved darkwood wall mounting bracket (grounded to left/top facade wall, x=2..12, y=1..5)
    _fill(im, 2, 1, 4, 9, wd_out)
    _fill(im, 3, 2, 4, 8, wd_mid)
    _fill(im, 3, 2, 12, 4, wd_out)
    _fill(im, 4, 2, 11, 3, yl_hi)     # gilt bracket arm top
    _set(im, 4, 4, wd_mid)
    _set(im, 5, 4, wd_out)

    # Hanging suspension rod (x=8..10, y=3..5)
    _fill(im, 8, 3, 10, 5, wd_out)
    _fill(im, 7, 4, 11, 6, yl_hi)     # top brass lantern cap

    # Glowing ribbed silk globe (x=5..13, y=5..12)
    _fill(im, 6, 5, 12, 12, rd_out)
    _fill(im, 5, 6, 13, 11, rd_out)
    _fill(im, 6, 6, 12, 11, rd_mid)
    _fill(im, 7, 6, 11, 11, rd_hi)
    _fill(im, 7, 7, 10, 10, og_hi)
    _fill(im, 8, 7, 9, 9, yl_top)     # warm inner candle core
    # Subtle dark silk vertical ribs
    _set(im, 6, 8, rd_lo)
    _set(im, 11, 8, rd_lo)

    # Bottom brass collar + red-gold silk tassel (y=11..15, 100% 8-connected)
    _fill(im, 7, 11, 11, 13, yl_hi)
    _fill(im, 8, 13, 10, 15, rd_mid)
    _set(im, 8, 14, yl_hi)
    _set(im, 9, 15, rd_out)
    return im


def build_bespoke_parts() -> list[Path]:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    builders = {
        "m051_sign_kopitiam_2x1": make_m051_sign_kopitiam_2x1,
        "m051_sign_peranakan_2x1": make_m051_sign_peranakan_2x1,
        "m051_awning_peranakan_2x1": make_m051_awning_peranakan_2x1,
        "m051_win_peranakan_2x1": make_m051_win_peranakan_2x1,
        "m051_prop_gable_crest_2x1": make_m051_prop_gable_crest_2x1,
        "m051_prop_lantern_pair_1x1": make_m051_prop_lantern_pair_1x1,
    }
    saved: list[Path] = []
    for pid, fn in builders.items():
        im = fn()
        saved.append(save_modern_part(im, PARTS_DIR / f"{pid}.png", check_dark0=True))
    return saved


# ---------------------------------------------------------------------------
# Macro Recipe Helpers
# ---------------------------------------------------------------------------

def deck(prefix: str, x: int, y: int, w: int, h: int) -> dict[str, Any]:
    assert h >= 2, f"Deck must have >= 2 roof rows (got h={h})"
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
        "center": [f"{prefix}_cA", f"{prefix}_cB"],
        "e_edge": f"{prefix}_e",
        "sw": f"{prefix}_sw",
        "s": f"{prefix}_s",
        "se": f"{prefix}_se",
    }


def sloped_roof(prefix: str, x: int, y: int, w: int, rows: int = 2) -> list[dict[str, Any]]:
    assert rows >= 2, f"Sloped roof must have >= 2 roof rows (got rows={rows})"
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


def wall_row(prefix: str, x: int, y: int, w: int, *, gf: bool = False) -> dict[str, Any]:
    if gf:
        return {
            "macro": "wall_span",
            "x": x,
            "y": y,
            "w": w,
            "left": f"{prefix}_gf_l",
            "mids": [f"{prefix}_gf_m"],
            "right": f"{prefix}_gf_r",
        }
    return {
        "macro": "wall_span",
        "x": x,
        "y": y,
        "w": w,
        "left": f"{prefix}_l",
        "mids": [f"{prefix}_mA", f"{prefix}_mB"],
        "right": f"{prefix}_r",
    }


def wall_rows(prefix: str, x: int, y0: int, y1_excl: int, w: int, *, last_is_gf: bool = True) -> list[dict[str, Any]]:
    ops: list[dict[str, Any]] = []
    for y in range(y0, y1_excl):
        ops.append(wall_row(prefix, x, y, w, gf=(last_is_gf and y == y1_excl - 1)))
    return ops


def stamp(part: str, x: int, y: int) -> dict[str, Any]:
    return {"part": part, "x": x, "y": y}


# ---------------------------------------------------------------------------
# 20 Distinct Singapore/Penang/Malacca Peranakan Pastel Shophouses & Arcades
# ---------------------------------------------------------------------------

def make_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Classic pink 2F Peranakan shophouse (5x6)
    buildings.append({
        "id": "m051_sea_pink_peranakan_2f",
        "nameKo": "클래식 핑크 2층 페라나칸 숍하우스",
        "nameEn": "Classic Pink 2F Peranakan Shophouse",
        "category": "residential",
        "style": "sea",
        "interior": "house",
        "width": 5,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
        "tags": ["페라나칸", "숍하우스", "싱가포르", "페낭", "말라카", "핑크", "오피트웨이", "peranakan", "shophouse", "pastel-pink", "five-foot-way", "singapore"],
        "stamps": [
            *sloped_roof("sea_roof_terra", 0, 0, 5, rows=2),
            stamp("m051_prop_gable_crest_2x1", 1, 0),
            *wall_rows("sea_wall_pink", 0, 2, 6, 5, last_is_gf=True),
            stamp("m051_win_peranakan_2x1", 1, 2),
            stamp("sea_win_louver", 3, 2),
            stamp("sea_win_breeze", 1, 3),
            stamp("sea_win_arched", 3, 3),
            stamp("m051_awning_peranakan_2x1", 1, 4),
            stamp("m051_prop_lantern_pair_1x1", 3, 4),
            stamp("sea_door_fivefoot_2x1", 1, 5),
            stamp("sea_prop_palm_planter_1x1", 3, 5),
        ],
    })

    # 2. Teal-plaster louvered shophouse (6x6)
    buildings.append({
        "id": "m051_sea_teal_louver_shophouse",
        "nameKo": "민트 틸 루버 페라나칸 숍하우스",
        "nameEn": "Teal-Plaster Louvered Peranakan Shophouse",
        "category": "commercial",
        "style": "sea",
        "interior": "shop",
        "width": 6,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
        "tags": ["페라나칸", "숍하우스", "민트", "루버창", "아케이드", "peranakan", "shophouse", "teal", "louver-shutters", "penang"],
        "stamps": [
            *sloped_roof("sea_roof_terra", 0, 0, 6, rows=2),
            stamp("m051_prop_gable_crest_2x1", 2, 0),
            *wall_rows("sea_wall_teal", 0, 2, 6, 6, last_is_gf=True),
            stamp("sea_win_louver", 1, 2),
            stamp("m051_win_peranakan_2x1", 2, 2),
            stamp("sea_win_louver", 4, 2),
            stamp("m051_sign_peranakan_2x1", 2, 3),
            stamp("sea_win_breeze", 1, 3),
            stamp("sea_win_breeze", 4, 3),
            stamp("m051_awning_peranakan_2x1", 1, 4),
            stamp("sea_awning_striped_2x1", 3, 4),
            stamp("sea_door_fivefoot_2x1", 1, 5),
            stamp("sea_win_shop_2x1", 3, 5),
        ],
    })

    # 3. Golden-yellow corner shophouse (7x7)
    buildings.append({
        "id": "m051_sea_yellow_corner_shophouse",
        "nameKo": "골든 옐로 코너 페라나칸 숍하우스",
        "nameEn": "Golden-Yellow Corner Peranakan Shophouse",
        "category": "commercial",
        "style": "sea",
        "interior": "shop",
        "width": 7,
        "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 2, "h": 1},
            {"x": 5, "y": 6, "w": 1, "h": 1},
        ],
        "tags": ["코너숍하우스", "페라나칸", "골든옐로", "오피트웨이", "corner-shophouse", "yellow-stucco", "peranakan", "malacca"],
        "stamps": [
            # Main 4-wide sloped terracotta corner block (x=0..3, y=0..6)
            *sloped_roof("sea_roof_terra", 0, 0, 4, rows=2),
            stamp("m051_prop_gable_crest_2x1", 1, 0),
            *wall_rows("sea_wall_yellow", 0, 2, 7, 4, last_is_gf=True),
            # Right 3-wide corner terrace wing (x=4..6, y=1..6, 2 roof rows!)
            deck("sea_deck_conc", 4, 1, 3, 2),
            stamp("sea_prop_water_tank", 5, 1),
            *wall_rows("sea_wall_yellow", 4, 3, 7, 3, last_is_gf=True),
            # Upper windows & corner signage
            stamp("m051_win_peranakan_2x1", 1, 2),
            stamp("sea_win_arched", 1, 3),
            stamp("sea_win_arched", 2, 3),
            stamp("sea_win_balc", 5, 3),
            stamp("sea_sign_vert_1x2", 3, 3),
            stamp("m051_sign_peranakan_2x1", 1, 4),
            stamp("sea_win_louver", 5, 4),
            stamp("sea_awning_tarp_orange_2x1", 1, 5),
            stamp("m051_prop_lantern_pair_1x1", 4, 5),
            stamp("sea_door_fivefoot_2x1", 1, 6),
            stamp("sea_door_wood_1x1", 5, 6),
        ],
    })

    # 4. Twin pastel heritage row-shophouses (10x6)
    buildings.append({
        "id": "m051_sea_twin_pastel_row",
        "nameKo": "트윈 파스텔 헤리티지 연립 숍하우스",
        "nameEn": "Twin Pastel Heritage Row-Shophouses",
        "category": "residential",
        "style": "sea",
        "interior": "house",
        "width": 10,
        "height": 6,
        "doorEvents": [
            {"x": 1, "y": 5, "w": 2, "h": 1},
            {"x": 7, "y": 5, "w": 2, "h": 1},
        ],
        "tags": ["연립숍하우스", "트윈", "파스텔", "페라나칸", "주치앗", "twin-shophouse", "pastel-row", "joo-chiat", "peranakan"],
        "stamps": [
            # Left pink Peranakan unit (x=0..4)
            *sloped_roof("sea_roof_terra", 0, 0, 5, rows=2),
            stamp("m051_prop_gable_crest_2x1", 1, 0),
            *wall_rows("sea_wall_pink", 0, 2, 6, 5, last_is_gf=True),
            # Right teal Peranakan unit (x=5..9)
            *sloped_roof("sea_roof_tin_blue", 5, 0, 5, rows=2),
            stamp("m051_prop_gable_crest_2x1", 7, 0),
            *wall_rows("sea_wall_teal", 5, 2, 6, 5, last_is_gf=True),
            # Upper Peranakan facade bays
            stamp("m051_win_peranakan_2x1", 1, 2),
            stamp("sea_win_louver", 3, 2),
            stamp("sea_win_louver", 6, 2),
            stamp("m051_win_peranakan_2x1", 7, 2),
            stamp("sea_win_balc", 1, 3),
            stamp("sea_win_arched", 3, 3),
            stamp("sea_win_arched", 6, 3),
            stamp("sea_win_balc", 8, 3),
            # Continuous five-foot-way awnings & lanterns
            stamp("m051_awning_peranakan_2x1", 1, 4),
            stamp("m051_prop_lantern_pair_1x1", 4, 4),
            stamp("m051_prop_lantern_pair_1x1", 5, 4),
            stamp("sea_awning_striped_2x1", 7, 4),
            stamp("sea_door_fivefoot_2x1", 1, 5),
            stamp("sea_win_shop_2x1", 4, 5),
            stamp("sea_door_fivefoot_2x1", 7, 5),
        ],
    })

    # 5. Kopi-tiam traditional coffee shophouse (6x6)
    buildings.append({
        "id": "m051_sea_kopitiam_coffee",
        "nameKo": "코피티암 전통 커피 숍하우스",
        "nameEn": "Kopi-Tiam Traditional Coffee Shophouse",
        "category": "commercial",
        "style": "sea",
        "interior": "cafe",
        "width": 6,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
        "tags": ["코피티암", "커피숍", "카페", "전통찻집", "페라나칸", "kopitiam", "coffee-shop", "cafe", "singapore", "peranakan"],
        "stamps": [
            deck("sea_deck_conc", 0, 0, 6, 2),
            stamp("sea_prop_water_tank", 1, 0),
            stamp("sea_prop_ac_unit", 4, 0),
            *wall_rows("sea_wall_yellow", 0, 2, 6, 6, last_is_gf=True),
            stamp("sea_win_louver", 1, 2),
            stamp("sea_win_casement_lit", 2, 2),
            stamp("sea_win_casement_lit", 3, 2),
            stamp("sea_win_louver", 4, 2),
            stamp("m051_sign_kopitiam_2x1", 2, 3),
            stamp("m051_prop_lantern_pair_1x1", 1, 3),
            stamp("m051_prop_lantern_pair_1x1", 4, 3),
            stamp("m051_awning_peranakan_2x1", 1, 4),
            stamp("sea_awning_tarp_orange_2x1", 3, 4),
            stamp("sea_door_fivefoot_2x1", 1, 5),
            stamp("sea_door_shutter_2x1", 3, 5),
        ],
    })

    # 6. Nyonya cuisine restaurant shophouse (7x7)
    buildings.append({
        "id": "m051_sea_nyonya_restaurant",
        "nameKo": "뇨냐 요리 레스토랑 숍하우스",
        "nameEn": "Nyonya Cuisine Restaurant Shophouse",
        "category": "commercial",
        "style": "sea",
        "interior": "restaurant",
        "width": 7,
        "height": 7,
        "doorEvents": [{"x": 2, "y": 6, "w": 2, "h": 1}],
        "tags": ["뇨냐요리", "페라나칸식당", "레스토랑", "말라카", "싱가포르", "nyonya", "restaurant", "peranakan-cuisine", "shophouse"],
        "stamps": [
            *sloped_roof("sea_roof_terra", 0, 0, 7, rows=2),
            stamp("m051_prop_gable_crest_2x1", 2, 0),
            stamp("sea_prop_ac_unit", 5, 0),
            *wall_rows("sea_wall_pink", 0, 2, 7, 7, last_is_gf=True),
            stamp("sea_win_balc", 1, 2),
            stamp("m051_win_peranakan_2x1", 2, 2),
            stamp("sea_win_balc", 5, 2),
            stamp("sea_win_casement_lit", 1, 3),
            stamp("sea_win_arched", 3, 3),
            stamp("sea_win_casement_lit", 5, 3),
            stamp("m051_prop_lantern_pair_1x1", 1, 4),
            stamp("m051_sign_peranakan_2x1", 2, 4),
            stamp("m051_prop_lantern_pair_1x1", 5, 4),
            stamp("m051_awning_peranakan_2x1", 2, 5),
            stamp("sea_awning_striped_2x1", 4, 5),
            stamp("sea_prop_palm_planter_1x1", 1, 6),
            stamp("sea_door_fivefoot_2x1", 2, 6),
            stamp("sea_win_shop_2x1", 4, 6),
        ],
    })

    # 7. Boutique Peranakan heritage hotel (9x8)
    buildings.append({
        "id": "m051_sea_peranakan_hotel",
        "nameKo": "부티크 페라나칸 헤리티지 호텔",
        "nameEn": "Boutique Peranakan Heritage Hotel",
        "category": "hospitality",
        "style": "sea",
        "interior": "hotel",
        "width": 9,
        "height": 8,
        "doorEvents": [{"x": 2, "y": 7, "w": 2, "h": 1}],
        "tags": ["부티크호텔", "헤리티지호텔", "페라나칸", "숙소", "싱가포르", "페낭", "boutique-hotel", "heritage-hotel", "peranakan"],
        "stamps": [
            # Main 6-wide 3F boutique heritage hotel block (x=0..5, y=0..7)
            *sloped_roof("sea_roof_terra", 0, 0, 6, rows=2),
            stamp("m051_prop_gable_crest_2x1", 2, 0),
            *wall_rows("sea_wall_teal", 0, 2, 7, 6, last_is_gf=False),
            wall_row("gl_wall_civic_white", 0, 7, 6, gf=True),
            # Right 3-wide rooftop garden lounge wing (x=6..8, y=2..7, 2 roof rows!)
            deck("sea_deck_garden", 6, 2, 3, 2),
            stamp("sea_prop_palm_planter_1x1", 7, 2),
            *wall_rows("sea_wall_pink", 6, 4, 8, 3, last_is_gf=True),
            # Main facade 3F & 2F ornate windows & balconies
            stamp("sea_win_arched", 1, 2),
            stamp("m051_win_peranakan_2x1", 2, 2),
            stamp("sea_win_arched", 4, 2),
            stamp("sea_win_balc", 1, 3),
            stamp("sea_win_balc", 2, 3),
            stamp("sea_win_balc", 3, 3),
            stamp("sea_win_balc", 4, 3),
            stamp("sea_win_louver", 1, 4),
            stamp("m051_sign_peranakan_2x1", 2, 4),
            stamp("sea_win_louver", 4, 4),
            stamp("sea_win_balc", 7, 4),
            stamp("m051_prop_lantern_pair_1x1", 1, 5),
            stamp("sea_win_casement_lit", 2, 5),
            stamp("sea_win_casement_lit", 3, 5),
            stamp("m051_prop_lantern_pair_1x1", 4, 5),
            stamp("sea_win_arched", 7, 5),
            stamp("m051_awning_peranakan_2x1", 2, 6),
            stamp("sea_awning_striped_2x1", 6, 6),
            # Ground-floor grand teak lobby + five-foot-way windows
            stamp("sea_prop_palm_planter_1x1", 1, 7),
            stamp("sea_door_teak_2x1", 2, 7),
            stamp("sea_prop_palm_planter_1x1", 4, 7),
            stamp("sea_win_shop_2x1", 6, 7),
        ],
    })

    # 8. Batik & textile arcade shop (6x5)
    buildings.append({
        "id": "m051_sea_batik_textile_shop",
        "nameKo": "바틱·직물 아케이드 숍하우스",
        "nameEn": "Batik & Textile Arcade Shophouse",
        "category": "commercial",
        "style": "sea",
        "interior": "shop",
        "width": 6,
        "height": 5,
        "doorEvents": [{"x": 1, "y": 4, "w": 2, "h": 1}],
        "tags": ["바틱", "직물점", "의류점", "아케이드", "페라나칸", "batik", "textile-shop", "arcade", "shophouse"],
        "stamps": [
            *sloped_roof("sea_roof_tin_blue", 0, 0, 6, rows=2),
            stamp("m051_prop_gable_crest_2x1", 2, 0),
            *wall_rows("sea_wall_teal", 0, 2, 5, 6, last_is_gf=True),
            stamp("m051_win_peranakan_2x1", 1, 2),
            stamp("m051_sign_peranakan_2x1", 3, 2),
            stamp("sea_awning_tarp_orange_2x1", 1, 3),
            stamp("m051_awning_peranakan_2x1", 3, 3),
            stamp("sea_door_fivefoot_2x1", 1, 4),
            stamp("sea_win_shop_2x1", 3, 4),
        ],
    })

    # 9. Spice & tea merchant shophouse (5x7)
    buildings.append({
        "id": "m051_sea_spice_tea_merchant",
        "nameKo": "향신료·차 상인 숍하우스",
        "nameEn": "Spice & Tea Merchant Shophouse",
        "category": "commercial",
        "style": "sea",
        "interior": "shop",
        "width": 5,
        "height": 7,
        "doorEvents": [{"x": 2, "y": 6, "w": 2, "h": 1}],
        "tags": ["향신료", "찻집", "상인", "무역상가", "페라나칸", "spice-merchant", "tea-house", "shophouse", "penang"],
        "stamps": [
            *sloped_roof("sea_roof_terra", 0, 0, 5, rows=2),
            stamp("m051_prop_gable_crest_2x1", 1, 0),
            *wall_rows("sea_wall_yellow", 0, 2, 7, 5, last_is_gf=True),
            stamp("sea_win_breeze", 1, 2),
            stamp("sea_win_breeze", 2, 2),
            stamp("sea_win_breeze", 3, 2),
            stamp("m051_win_peranakan_2x1", 1, 3),
            stamp("sea_win_louver", 3, 3),
            stamp("m051_sign_kopitiam_2x1", 1, 4),
            stamp("m051_prop_lantern_pair_1x1", 3, 4),
            stamp("sea_awning_tarp_orange_2x1", 2, 5),
            stamp("sea_prop_palm_planter_1x1", 1, 6),
            stamp("sea_door_shutter_2x1", 2, 6),
        ],
    })

    # 10. Antique & porcelain gallery (6x7)
    buildings.append({
        "id": "m051_sea_antique_porcelain_gallery",
        "nameKo": "골동품·페라나칸 도자기 갤러리",
        "nameEn": "Antique & Peranakan Porcelain Gallery",
        "category": "culture",
        "style": "sea",
        "interior": "gallery",
        "width": 6,
        "height": 7,
        "doorEvents": [{"x": 2, "y": 6, "w": 2, "h": 1}],
        "tags": ["골동품", "도자기", "갤러리", "페라나칸", "박물관", "antique", "porcelain", "gallery", "nyonya-ware", "malacca"],
        "stamps": [
            *sloped_roof("sea_roof_terra", 0, 0, 6, rows=2),
            stamp("m051_prop_gable_crest_2x1", 2, 0),
            *wall_rows("gl_wall_civic_white", 0, 2, 7, 6, last_is_gf=True),
            stamp("sea_win_arched", 1, 2),
            stamp("sea_win_arched", 2, 2),
            stamp("sea_win_arched", 3, 2),
            stamp("sea_win_arched", 4, 2),
            stamp("m051_win_peranakan_2x1", 2, 3),
            stamp("m051_prop_lantern_pair_1x1", 1, 3),
            stamp("m051_prop_lantern_pair_1x1", 4, 3),
            stamp("m051_sign_peranakan_2x1", 2, 4),
            stamp("sea_awning_striped_2x1", 2, 5),
            stamp("sea_prop_palm_planter_1x1", 1, 6),
            stamp("sea_door_fivefoot_2x1", 2, 6),
            stamp("sea_prop_palm_planter_1x1", 4, 6),
        ],
    })

    # 11. Modern glass-attic renovated shophouse (7x8)
    buildings.append({
        "id": "m051_sea_glass_attic_shophouse",
        "nameKo": "모던 글래스 아틱 리모델링 숍하우스",
        "nameEn": "Modern Glass-Attic Renovated Shophouse",
        "category": "office",
        "style": "sea",
        "interior": "office",
        "width": 7,
        "height": 8,
        "doorEvents": [{"x": 1, "y": 7, "w": 2, "h": 1}],
        "tags": ["리모델링", "글래스아틱", "모던숍하우스", "싱가포르", "스튜디오", "renovated-shophouse", "glass-attic", "conservation", "singapore"],
        "stamps": [
            # Setback modern steel-and-glass rooftop attic (x=1..5, y=0..3, 2 roof rows!)
            deck("sea_deck_metal", 1, 0, 5, 2),
            stamp("sea_prop_solar_2x1", 2, 0),
            *wall_rows("gl_wall_glass_dubai", 1, 2, 4, 5, last_is_gf=False),
            stamp("gl_win_ribbon", 2, 2),
            stamp("gl_win_ribbon", 3, 2),
            stamp("gl_win_ribbon", 4, 2),
            # Lower heritage Peranakan shophouse body (x=0..6, y=3..7, 2 roof rows at y=3..4 on outer shoulders!)
            *sloped_roof("sea_roof_terra", 0, 3, 7, rows=2),
            stamp("m051_prop_gable_crest_2x1", 2, 3),
            *wall_rows("sea_wall_pink", 0, 5, 8, 7, last_is_gf=True),
            stamp("m051_win_peranakan_2x1", 1, 5),
            stamp("m051_win_peranakan_2x1", 4, 5),
            stamp("m051_awning_peranakan_2x1", 1, 6),
            stamp("gl_awning_teal_2x1", 4, 6),
            stamp("sea_door_glass_2x1", 1, 7),
            stamp("sea_win_shop_2x1", 4, 7),
        ],
    })

    # 12. Tropical bakery & kaya-toast cafe (6x6)
    buildings.append({
        "id": "m051_sea_kaya_toast_cafe",
        "nameKo": "카야토스트·트로피컬 베이커리 카페",
        "nameEn": "Tropical Bakery & Kaya-Toast Cafe Shophouse",
        "category": "commercial",
        "style": "sea",
        "interior": "cafe",
        "width": 6,
        "height": 6,
        "doorEvents": [{"x": 3, "y": 5, "w": 2, "h": 1}],
        "tags": ["카야토스트", "베이커리", "카페", "빵집", "페라나칸", "kaya-toast", "bakery", "cafe", "tropical", "shophouse"],
        "stamps": [
            *sloped_roof("sea_roof_tin_red", 0, 0, 6, rows=2),
            stamp("sea_prop_ac_unit", 1, 0),
            stamp("m051_prop_gable_crest_2x1", 2, 0),
            *wall_rows("sea_wall_yellow", 0, 2, 6, 6, last_is_gf=True),
            stamp("sea_win_balc", 1, 2),
            stamp("sea_win_casement_lit", 2, 2),
            stamp("sea_win_casement_lit", 3, 2),
            stamp("sea_win_balc", 4, 2),
            stamp("m051_sign_kopitiam_2x1", 2, 3),
            stamp("m051_prop_lantern_pair_1x1", 1, 3),
            stamp("sea_awning_striped_2x1", 1, 4),
            stamp("m051_awning_peranakan_2x1", 3, 4),
            stamp("sea_win_shop_2x1", 1, 5),
            stamp("sea_door_glass_2x1", 3, 5),
        ],
    })

    # 13. 3F corner arcade shophouse (8x8)
    buildings.append({
        "id": "m051_sea_3f_corner_arcade",
        "nameKo": "3층 코너 아케이드 페라나칸 숍하우스",
        "nameEn": "3F Corner Five-Foot-Way Arcade Shophouse",
        "category": "commercial",
        "style": "sea",
        "interior": "shop",
        "width": 8,
        "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 5, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["3층숍하우스", "코너아케이드", "오피트웨이", "페라나칸", "싱가포르", "3f-shophouse", "corner-arcade", "five-foot-way"],
        "stamps": [
            deck("sea_deck_conc", 0, 0, 8, 2),
            stamp("gl_prop_skylight_2x1", 1, 0),
            stamp("m051_prop_gable_crest_2x1", 3, 0),
            stamp("sea_prop_water_tank", 6, 0),
            *wall_rows("sea_wall_teal", 0, 2, 8, 8, last_is_gf=True),
            # 3F arched & Peranakan windows
            stamp("sea_win_arched", 1, 2),
            stamp("m051_win_peranakan_2x1", 3, 2),
            stamp("sea_win_arched", 6, 2),
            # 2F louvered shutters + vertical corner sign
            stamp("m051_win_peranakan_2x1", 1, 3),
            stamp("sea_win_balc", 4, 3),
            stamp("sea_win_louver", 6, 3),
            stamp("sea_sign_vert_1x2", 3, 4),
            stamp("sea_win_casement_lit", 1, 4),
            stamp("sea_win_casement_lit", 2, 4),
            stamp("m051_sign_peranakan_2x1", 5, 4),
            stamp("m051_sign_kopitiam_2x1", 1, 5),
            stamp("sea_win_breeze", 5, 5),
            stamp("sea_win_breeze", 6, 5),
            stamp("m051_awning_peranakan_2x1", 1, 6),
            stamp("sea_awning_tarp_blue_2x1", 5, 6),
            stamp("sea_door_fivefoot_2x1", 1, 7),
            stamp("sea_prop_palm_planter_1x1", 4, 7),
            stamp("sea_door_fivefoot_2x1", 5, 7),
        ],
    })

    # 14. Heritage clan-association hall (9x8)
    buildings.append({
        "id": "m051_sea_clan_association_hall",
        "nameKo": "페라나칸 헤리티지 회관(공시)",
        "nameEn": "Heritage Straits-Chinese Clan-Association Hall",
        "category": "civic",
        "style": "sea",
        "interior": "hall",
        "width": 9,
        "height": 8,
        "doorEvents": [{"x": 3, "y": 7, "w": 2, "h": 1}],
        "tags": ["회관", "공시", "종친회관", "페라나칸", "페낭", "문화유산", "clan-hall", "kongsi", "heritage", "straits-chinese"],
        "stamps": [
            # Stepped terracotta roof + ornate gilded roof finial center (y=0..2, 3 roof rows!)
            *sloped_roof("sea_roof_terra", 0, 0, 9, rows=3),
            stamp("m051_prop_gable_crest_2x1", 1, 0),
            stamp("sea_prop_spire_2x2", 3, 0),
            stamp("m051_prop_gable_crest_2x1", 6, 0),
            *wall_rows("gl_wall_civic_white", 0, 3, 7, 9, last_is_gf=False),
            wall_row("sea_wall_pink", 0, 7, 9, gf=True),
            # Ceremonial upper balcony & Peranakan stained-glass bays
            stamp("sea_win_arched", 1, 3),
            stamp("m051_win_peranakan_2x1", 3, 3),
            stamp("sea_win_arched", 6, 3),
            stamp("sea_win_arched", 7, 3),
            stamp("m051_prop_lantern_pair_1x1", 1, 4),
            stamp("sea_win_balc", 2, 4),
            stamp("m051_sign_peranakan_2x1", 3, 4),
            stamp("sea_win_balc", 6, 4),
            stamp("m051_prop_lantern_pair_1x1", 7, 4),
            stamp("sea_win_breeze", 1, 5),
            stamp("sea_win_louver", 2, 5),
            stamp("sea_win_casement_lit", 3, 5),
            stamp("sea_win_casement_lit", 4, 5),
            stamp("sea_win_louver", 6, 5),
            stamp("sea_win_breeze", 7, 5),
            stamp("m051_prop_lantern_pair_1x1", 2, 6),
            stamp("m051_awning_peranakan_2x1", 3, 6),
            stamp("m051_prop_lantern_pair_1x1", 5, 6),
            # Grand carved teak ceremonial entrance + potted palms
            stamp("sea_prop_palm_planter_1x1", 1, 7),
            stamp("sea_door_teak_2x1", 3, 7),
            stamp("sea_win_shop_2x1", 6, 7),
        ],
    })

    # 15. Bookshop & vinyl shophouse (5x6)
    buildings.append({
        "id": "m051_sea_bookshop_vinyl",
        "nameKo": "독립서점·바이닐 숍하우스",
        "nameEn": "Bookshop & Vinyl Records Shophouse",
        "category": "commercial",
        "style": "sea",
        "interior": "shop",
        "width": 5,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
        "tags": ["서점", "바이닐", "레코드샵", "독립서점", "페라나칸", "bookshop", "vinyl", "records", "indie-shop", "shophouse"],
        "stamps": [
            *sloped_roof("sea_roof_tin_blue", 0, 0, 5, rows=2),
            stamp("sea_prop_sat_dish", 1, 0),
            stamp("sea_prop_ac_unit", 3, 0),
            *wall_rows("sea_wall_teal", 0, 2, 5, 5, last_is_gf=False),
            wall_row("sea_wall_teak", 0, 5, 5, gf=True),
            stamp("sea_win_casement_lit", 1, 2),
            stamp("sea_win_casement_lit", 2, 2),
            stamp("sea_win_louver", 3, 2),
            stamp("m051_sign_peranakan_2x1", 1, 3),
            stamp("sea_sign_vert_1x2", 3, 3),
            stamp("m051_awning_peranakan_2x1", 1, 4),
            stamp("sea_door_glass_2x1", 1, 5),
            stamp("sea_prop_palm_planter_1x1", 3, 5),
        ],
    })

    # 16. Tailors & goldsmith row (10x7)
    buildings.append({
        "id": "m051_sea_tailors_goldsmith_row",
        "nameKo": "양복점·금은방 페라나칸 상가열",
        "nameEn": "Bespoke Tailors & Straits Goldsmith Row",
        "category": "commercial",
        "style": "sea",
        "interior": "shop",
        "width": 10,
        "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 2, "h": 1},
            {"x": 6, "y": 6, "w": 2, "h": 1},
        ],
        "tags": ["양복점", "금은방", "공방상가", "연립숍하우스", "페라나칸", "tailor", "goldsmith", "craft-row", "shophouse"],
        "stamps": [
            # Left bespoke tailor bay (yellow stucco, x=0..4)
            *sloped_roof("sea_roof_terra", 0, 0, 5, rows=2),
            stamp("m051_prop_gable_crest_2x1", 1, 0),
            *wall_rows("sea_wall_yellow", 0, 2, 7, 5, last_is_gf=True),
            # Right Straits goldsmith bay (pink stucco, x=5..9)
            *sloped_roof("sea_roof_tin_red", 5, 0, 5, rows=2),
            stamp("m051_prop_gable_crest_2x1", 7, 0),
            *wall_rows("sea_wall_pink", 5, 2, 7, 5, last_is_gf=True),
            # Upper floors
            stamp("m051_win_peranakan_2x1", 1, 2),
            stamp("sea_win_arched", 3, 2),
            stamp("sea_win_arched", 6, 2),
            stamp("m051_win_peranakan_2x1", 7, 2),
            stamp("sea_win_louver", 1, 3),
            stamp("sea_win_breeze", 2, 3),
            stamp("sea_win_louver", 3, 3),
            stamp("sea_win_casement_lit", 6, 3),
            stamp("sea_win_breeze", 7, 3),
            stamp("sea_win_casement_lit", 8, 3),
            # Storefront signboards, awnings & dual entrances
            stamp("m051_sign_peranakan_2x1", 1, 4),
            stamp("m051_prop_lantern_pair_1x1", 4, 4),
            stamp("m051_sign_kopitiam_2x1", 6, 4),
            stamp("sea_awning_tarp_blue_2x1", 1, 5),
            stamp("m051_awning_peranakan_2x1", 6, 5),
            stamp("sea_door_fivefoot_2x1", 1, 6),
            stamp("sea_win_shop_2x1", 3, 6),
            stamp("sea_door_shutter_2x1", 6, 6),
            stamp("sea_prop_palm_planter_1x1", 8, 6),
        ],
    })

    # 17. Tropical cocktail bar shophouse (6x7)
    buildings.append({
        "id": "m051_sea_tropical_cocktail_bar",
        "nameKo": "트로피컬 칵테일 바 숍하우스",
        "nameEn": "Tropical Cocktail Bar & Lounge Shophouse",
        "category": "commercial",
        "style": "sea",
        "interior": "bar",
        "width": 6,
        "height": 7,
        "doorEvents": [{"x": 2, "y": 6, "w": 2, "h": 1}],
        "tags": ["칵테일바", "라운지", "나이트라이프", "페라나칸", "싱가포르", "cocktail-bar", "lounge", "tropical-bar", "shophouse"],
        "stamps": [
            deck("sea_deck_garden", 0, 0, 6, 2),
            stamp("sea_prop_palm_planter_1x1", 1, 0),
            stamp("sea_prop_palm_planter_1x1", 4, 0),
            *wall_rows("sea_wall_pink", 0, 2, 6, 6, last_is_gf=False),
            wall_row("sea_wall_teak", 0, 6, 6, gf=True),
            stamp("sea_win_balc", 1, 2),
            stamp("sea_win_casement_lit", 2, 2),
            stamp("sea_win_casement_lit", 3, 2),
            stamp("sea_win_balc", 4, 2),
            stamp("m051_prop_lantern_pair_1x1", 1, 3),
            stamp("m051_win_peranakan_2x1", 2, 3),
            stamp("m051_prop_lantern_pair_1x1", 4, 3),
            stamp("m051_sign_peranakan_2x1", 2, 4),
            stamp("sea_sign_vert_1x2", 4, 4),
            stamp("m051_awning_peranakan_2x1", 2, 5),
            stamp("sea_prop_palm_planter_1x1", 1, 6),
            stamp("sea_door_teak_2x1", 2, 6),
        ],
    })

    # 18. Rooftop-garden shophouse loft (8x7)
    buildings.append({
        "id": "m051_sea_rooftop_garden_loft",
        "nameKo": "루프탑 가든 숍하우스 로프트",
        "nameEn": "Rooftop-Garden Eco Shophouse Loft",
        "category": "residential",
        "style": "sea",
        "interior": "house",
        "width": 8,
        "height": 7,
        "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}],
        "tags": ["루프탑가든", "로프트", "친환경", "페라나칸", "싱가포르", "rooftop-garden", "shophouse-loft", "eco-modern", "tropical"],
        "stamps": [
            deck("sea_deck_garden", 0, 0, 8, 2),
            stamp("sea_prop_palm_planter_1x1", 1, 0),
            stamp("gl_prop_skylight_2x1", 2, 0),
            stamp("sea_prop_solar_2x1", 4, 0),
            stamp("sea_prop_palm_planter_1x1", 6, 0),
            *wall_rows("sea_wall_teal", 0, 2, 5, 8, last_is_gf=False),
            *wall_rows("sea_wall_conc", 0, 5, 7, 8, last_is_gf=True),
            # Lush tropical loft windows & breeze-block walls
            stamp("sea_win_balc", 1, 2),
            stamp("sea_win_breeze", 2, 2),
            stamp("m051_win_peranakan_2x1", 3, 2),
            stamp("sea_win_breeze", 5, 2),
            stamp("sea_win_balc", 6, 2),
            stamp("sea_win_casement_lit", 1, 3),
            stamp("gl_win_ribbon", 3, 3),
            stamp("gl_win_ribbon", 4, 3),
            stamp("sea_win_casement_lit", 6, 3),
            stamp("sea_win_breeze", 1, 4),
            stamp("sea_win_breeze", 2, 4),
            stamp("m051_sign_peranakan_2x1", 4, 4),
            stamp("gl_awning_teal_2x1", 1, 5),
            stamp("m051_awning_peranakan_2x1", 4, 5),
            stamp("sea_door_glass_2x1", 1, 6),
            stamp("sea_win_shop_2x1", 4, 6),
            stamp("sea_prop_palm_planter_1x1", 6, 6),
        ],
    })

    # 19. Triple-bay colorful shophouse terrace (12x7)
    buildings.append({
        "id": "m051_sea_triple_bay_terrace",
        "nameKo": "3연립 컬러풀 페라나칸 테라스",
        "nameEn": "Triple-Bay Colorful Peranakan Shophouse Terrace",
        "category": "residential",
        "style": "sea",
        "interior": "house",
        "width": 12,
        "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 2, "h": 1},
            {"x": 5, "y": 6, "w": 2, "h": 1},
            {"x": 9, "y": 6, "w": 2, "h": 1},
        ],
        "tags": ["3연립", "파스텔테라스", "주치앗", "에메랄드힐", "페라나칸", "오피트웨이", "triple-bay", "rainbow-shophouses", "joo-chiat", "katong"],
        "stamps": [
            # Bay 1: Pink Peranakan shophouse (x=0..3)
            *sloped_roof("sea_roof_terra", 0, 0, 4, rows=2),
            stamp("m051_prop_gable_crest_2x1", 1, 0),
            *wall_rows("sea_wall_pink", 0, 2, 7, 4, last_is_gf=True),
            # Bay 2: Teal Peranakan shophouse (x=4..7)
            *sloped_roof("sea_roof_tin_blue", 4, 0, 4, rows=2),
            stamp("m051_prop_gable_crest_2x1", 5, 0),
            *wall_rows("sea_wall_teal", 4, 2, 7, 4, last_is_gf=True),
            # Bay 3: Yellow Peranakan shophouse (x=8..11)
            *sloped_roof("sea_roof_terra", 8, 0, 4, rows=2),
            stamp("m051_prop_gable_crest_2x1", 9, 0),
            *wall_rows("sea_wall_yellow", 8, 2, 7, 4, last_is_gf=True),
            # Upper ornate Peranakan windows across all 3 bays
            stamp("m051_win_peranakan_2x1", 1, 2),
            stamp("m051_win_peranakan_2x1", 5, 2),
            stamp("m051_win_peranakan_2x1", 9, 2),
            stamp("sea_win_balc", 1, 3),
            stamp("sea_win_louver", 2, 3),
            stamp("sea_win_arched", 5, 3),
            stamp("sea_win_arched", 6, 3),
            stamp("sea_win_louver", 9, 3),
            stamp("sea_win_balc", 10, 3),
            # Signboards & hanging lanterns
            stamp("m051_sign_peranakan_2x1", 1, 4),
            stamp("m051_sign_kopitiam_2x1", 5, 4),
            stamp("sea_sign_market_2x1", 9, 4),
            # Triple verandah awnings & continuous five-foot-way colonnade
            stamp("m051_awning_peranakan_2x1", 1, 5),
            stamp("sea_awning_striped_2x1", 5, 5),
            stamp("sea_awning_tarp_orange_2x1", 9, 5),
            stamp("sea_door_fivefoot_2x1", 1, 6),
            stamp("sea_door_fivefoot_2x1", 5, 6),
            stamp("sea_door_fivefoot_2x1", 9, 6),
        ],
    })

    # 20. Grand Straits-Chinese mansion shophouse (12x10)
    buildings.append({
        "id": "m051_sea_straits_chinese_mansion",
        "nameKo": "그랜드 해협중국인 바바뇨냐 대저택",
        "nameEn": "Grand Straits-Chinese Baba-Nyonya Mansion Shophouse",
        "category": "landmark",
        "style": "sea",
        "interior": "mansion",
        "width": 12,
        "height": 10,
        "doorEvents": [
            {"x": 5, "y": 9, "w": 2, "h": 1},
            {"x": 1, "y": 9, "w": 2, "h": 1},
        ],
        "tags": ["바바뇨냐", "대저택", "해협중국인", "랜드마크", "페낭", "말라카", "페라나칸", "straits-chinese", "baba-nyonya", "mansion", "landmark", "penang"],
        "stamps": [
            # Central 6-wide 4F grand mansion pavilion (x=3..8, y=0..9)
            *sloped_roof("sea_roof_terra", 3, 0, 6, rows=2),
            stamp("m051_prop_gable_crest_2x1", 4, 0),
            stamp("m051_prop_gable_crest_2x1", 6, 0),
            *wall_rows("gl_wall_civic_white", 3, 2, 9, 6, last_is_gf=False),
            wall_row("sea_wall_teal", 3, 9, 6, gf=True),
            # Left 3-wide pastel pink garden-terrace wing (x=0..2, y=2..9, 2 roof rows!)
            deck("sea_deck_garden", 0, 2, 3, 2),
            stamp("sea_prop_palm_planter_1x1", 1, 2),
            *wall_rows("sea_wall_pink", 0, 4, 10, 3, last_is_gf=True),
            # Right 3-wide golden-yellow terracotta-roof wing (x=9..11, y=2..9, 2 roof rows!)
            *sloped_roof("sea_roof_terra", 9, 2, 3, rows=2),
            stamp("sea_prop_water_tank", 10, 2),
            *wall_rows("sea_wall_yellow", 9, 4, 10, 3, last_is_gf=True),
            # Central pavilion upper facade (y=2..8)
            stamp("sea_win_arched", 4, 2),
            stamp("m051_win_peranakan_2x1", 5, 2),
            stamp("sea_win_arched", 7, 2),
            stamp("sea_win_balc", 4, 3),
            stamp("sea_win_balc", 5, 3),
            stamp("sea_win_balc", 6, 3),
            stamp("sea_win_balc", 7, 3),
            # Wings & pavilion mid floors (y=4..7)
            stamp("sea_win_balc", 1, 4),
            stamp("m051_win_peranakan_2x1", 4, 4),
            stamp("m051_win_peranakan_2x1", 6, 4),
            stamp("sea_win_balc", 10, 4),
            stamp("sea_win_louver", 1, 5),
            stamp("m051_prop_lantern_pair_1x1", 4, 5),
            stamp("m051_sign_peranakan_2x1", 5, 5),
            stamp("m051_prop_lantern_pair_1x1", 7, 5),
            stamp("sea_win_louver", 10, 5),
            stamp("sea_win_breeze", 1, 6),
            stamp("sea_win_casement_lit", 4, 6),
            stamp("sea_win_arched", 5, 6),
            stamp("sea_win_arched", 6, 6),
            stamp("sea_win_casement_lit", 7, 6),
            stamp("sea_win_breeze", 10, 6),
            stamp("m051_prop_lantern_pair_1x1", 1, 7),
            stamp("sea_win_louver", 4, 7),
            stamp("sea_win_louver", 7, 7),
            stamp("m051_prop_lantern_pair_1x1", 10, 7),
            # Ground-floor awnings, colonnade & grand teak mansion entrance
            stamp("m051_awning_peranakan_2x1", 1, 8),
            stamp("sea_awning_striped_2x1", 5, 8),
            stamp("sea_awning_tarp_orange_2x1", 9, 8),
            stamp("sea_door_fivefoot_2x1", 1, 9),
            stamp("sea_prop_palm_planter_1x1", 4, 9),
            stamp("sea_door_teak_2x1", 5, 9),
            stamp("sea_prop_palm_planter_1x1", 7, 9),
            stamp("sea_win_shop_2x1", 9, 9),
        ],
    })

    return buildings


def main() -> dict[str, Any]:
    saved_parts = build_bespoke_parts()
    print(f"[{PACK_ID}] generated {len(saved_parts)} bespoke parts in {PARTS_DIR}")
    buildings = make_buildings()
    return build_modern_pack(PACK_ID, PACK_CODE, REGION, PACK_TITLE, buildings)


if __name__ == "__main__":
    main()
