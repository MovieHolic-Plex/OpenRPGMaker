#!/usr/bin/env python3
"""Category 02 (`cat02_shops_market` — 상점·시장·공방 10종) Builder for Catalog100.

Authors 10 category-signature 16px-grid RPG shopfront & hanging pictogram sign parts
(`c02_*`, strictly locked to `beodeul-city.json` 91 colors, binary alpha, 0px `#000000`,
transparent sub-cell edges for pure `upper` layer compilation) and assembles 10
unmistakably distinct medieval RPG shop & market buildings (`cat: "town"`, `interior: ["shop"]`).
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / "harness/building-gen"))

from building_gen.catalog100_lib import (  # noqa: E402
    BGEN_ROOT,
    UnifiedPartLibrary,
    emit_pack_outputs,
    pal_color,
    save_verified_part,
)

PACK_SLUG = "cat02_shops_market"
PACK_TITLE = "상점·시장·공방 10종"
OUT_DIR = BGEN_ROOT / "catalog100" / PACK_SLUG
PARTS_DIR = OUT_DIR / "parts"

TR = (0, 0, 0, 0)

# Locked 91-color palette tokens (`beodeul-city.json`, ZERO #000000)
SHD = pal_color("#22150c")   # crisp 1px wall drop shadow
DK0 = pal_color("#130d06")   # deepest warm umber
DK1 = pal_color("#1e150a")   # dark espresso backing
DK2 = pal_color("#23160c")   # dark walnut

# Wood / Oak / Bread-Crust ramp
W1 = pal_color("#312210")
W2 = pal_color("#452a17")
W3 = pal_color("#573921")
W4 = pal_color("#6f4725")
W5 = pal_color("#885a26")
W6 = pal_color("#ae6930")
W7 = pal_color("#c69250")

# Gold / Warm Candlelight / Cheese / Wheat Bread ramp
GLD0 = pal_color("#ba7033")
GLD1 = pal_color("#c97a33")
GLD2 = pal_color("#fbc10d")
GLD3 = pal_color("#f0df97")

# Stone / Steel / Silver Blade ramp
I0 = pal_color("#262729")
I1 = pal_color("#37383c")
I2 = pal_color("#4b4b52")
I3 = pal_color("#5a5b62")
I4 = pal_color("#797a84")
S5 = pal_color("#929391")
S6 = pal_color("#a8aaa7")
S7 = pal_color("#c5c7c4")
S8 = pal_color("#dee0dd")
S9 = pal_color("#f7fdff")

# Cream / Parchment / Sack / Plaster ramp
P0 = pal_color("#867972")
P1 = pal_color("#9a8c81")
P2 = pal_color("#ad9d94")
P3 = pal_color("#c8b5a8")
P4 = pal_color("#e5d4c3")
P5 = pal_color("#f4ddcc")

# Crimson / Berry / Terracotta Awning / Apple ramp
R0 = pal_color("#341826")
R1 = pal_color("#502120")
R2 = pal_color("#6b2c2b")
R3 = pal_color("#7f3433")
R4 = pal_color("#923b3a")
R5 = pal_color("#a40100")
TC_JAR = pal_color("#b85530")

# Royal Indigo / Slate Glass / Sapphire Gem ramp
B0 = pal_color("#071528")
B1 = pal_color("#201e45")
B2 = pal_color("#212d42")
B3 = pal_color("#2e2b66")
B4 = pal_color("#524cb1")
B5 = pal_color("#cbc6e5")
TEAL0 = pal_color("#374243")
TEAL1 = pal_color("#3fa2ae")

# Fresh Market Greens (Cabbage / Apple Leaf / Awning Stripe)
G0 = pal_color("#3f723e")
G1 = pal_color("#618c3b")
G2 = pal_color("#729c44")
G3 = pal_color("#7aa34b")
G4 = pal_color("#8bb14e")


def px(a: np.ndarray, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= y < a.shape[0] and 0 <= x < a.shape[1]:
        a[y, x] = col


def rect(a: np.ndarray, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
    x0 = max(0, x0)
    y0 = max(0, y0)
    x1 = min(a.shape[1], x1)
    y1 = min(a.shape[0], y1)
    if x1 > x0 and y1 > y0:
        a[y0:y1, x0:x1] = col


def add_wall_shadow(a: np.ndarray, *, max_x: int | None = None, max_y: int | None = None) -> None:
    """Add crisp 1px right & bottom drop shadow onto transparent pixels adjacent to opaque art."""
    h, w, _ = a.shape
    lim_x = w if max_x is None else min(w, max_x)
    lim_y = h if max_y is None else min(h, max_y)
    orig = a[:, :, 3] == 255
    for y in range(lim_y):
        for x in range(lim_x):
            if orig[y, x]:
                continue
            if (x > 0 and orig[y, x - 1]) or (y > 0 and orig[y - 1, x]):
                a[y, x] = SHD


def assert_all_cells_non_opaque(im: Image.Image, label: str) -> None:
    """Guarantee every 16x16 sub-tile has transparent edge pixels so it compiles into `upper`."""
    arr = np.asarray(im)
    for ty in range(im.height // 16):
        for tx in range(im.width // 16):
            cell_a = arr[ty * 16 : (ty + 1) * 16, tx * 16 : (tx + 1) * 16, 3]
            assert not bool((cell_a == 255).all()), (
                f"{label}: cell ({tx},{ty}) is 100% opaque and would overwrite `lower` wall!"
            )


def _make_sign_base(
    bg_fill: tuple[int, int, int, int],
    rim_col: tuple[int, int, int, int],
    rim_hi: tuple[int, int, int, int],
) -> np.ndarray:
    """Create a 16x16 hanging wrought-iron bracket & chamfered shield signboard (`x=1..13, y=1..13`)."""
    a = np.zeros((16, 16, 4), dtype=np.uint8)
    # Left wall mounting plate (`x=1, y=1..5`) + wrought-iron horizontal scroll bar (`x=1..14, y=2`)
    rect(a, 1, 1, 2, 6, I0)
    px(a, 1, 1, I3)
    px(a, 1, 5, I2)
    rect(a, 2, 2, 14, 3, I0)
    rect(a, 3, 1, 13, 2, I2)
    px(a, 13, 1, I4)  # iron finial curl tip
    px(a, 14, 2, I1)
    # Diagonal iron brace (`x=2..3, y=3..4`) + twin hanging chain links (`x=5, x=11, y=3..4`)
    px(a, 2, 3, I1)
    px(a, 3, 4, I0)
    px(a, 5, 3, I3)
    px(a, 5, 4, I1)
    px(a, 11, 3, I3)
    px(a, 11, 4, I1)

    # Chamfered hanging shield plaque (`x=3..13, y=5..13`, width=11, height=9)
    rect(a, 4, 5, 13, 14, rim_col)
    rect(a, 3, 6, 14, 13, rim_col)
    # Top highlight bevel on plaque frame
    rect(a, 4, 5, 13, 6, rim_hi)
    px(a, 3, 6, rim_hi)
    # Dark high-contrast interior field (`x=4..12, y=6..12`)
    rect(a, 4, 6, 13, 13, bg_fill)
    return a


def author_c02_parts() -> list[Path]:
    """Author 10 category-signature 16px shop signs, showcase windows & market stalls."""
    saved: list[Path] = []

    def _save(name: str, arr: np.ndarray) -> None:
        im = Image.fromarray(arr, mode="RGBA")
        assert_all_cells_non_opaque(im, name)
        fp = save_verified_part(im, PARTS_DIR / name)
        saved.append(fp)

    # -------------------------------------------------------------------------
    # 1. `c02_sign_bakery_1x1` (1x1): Hanging bracket sign with golden bread loaf icon
    # -------------------------------------------------------------------------
    s_bak = _make_sign_base(DK1, W4, W6)
    # Plump golden artisan boule/loaf (`x=4..12, y=7..11`) with diagonal baker's score slashes
    rect(s_bak, 5, 7, 12, 8, GLD3)
    rect(s_bak, 4, 8, 13, 11, GLD2)
    rect(s_bak, 5, 11, 12, 12, W6)
    # Toasted bottom/right crust shading & diagonal score slashes
    px(s_bak, 4, 10, W7)
    px(s_bak, 12, 8, GLD1)
    px(s_bak, 12, 9, W6)
    px(s_bak, 12, 10, W4)
    # Crisp baker's score cuts across top of loaf + specular highlight
    px(s_bak, 6, 8, W5)
    px(s_bak, 7, 9, W6)
    px(s_bak, 9, 8, W5)
    px(s_bak, 10, 9, W6)
    px(s_bak, 6, 7, P5)
    px(s_bak, 8, 7, P5)
    add_wall_shadow(s_bak, max_x=15, max_y=15)
    _save("c02_sign_bakery_1x1.png", s_bak)

    # -------------------------------------------------------------------------
    # 2. `c02_sign_tailor_1x1` (1x1): Hanging bracket sign with gleaming scissors & thread
    # -------------------------------------------------------------------------
    s_tai = _make_sign_base(B0, W5, GLD2)
    # Open silver-steel tailor's shears: blades crossing right-upward + golden finger loops on left
    # Golden finger loops (`x=4..6, y=7..8` and `x=4..6, y=10..11`)
    rect(s_tai, 4, 6, 7, 8, GLD2)
    px(s_tai, 5, 7, B0)
    rect(s_tai, 4, 10, 7, 12, GLD2)
    px(s_tai, 5, 11, B0)
    # Crossed steel blades (`x=7..12, y=6..12`) + brass pivot screw at `(8, 9)`
    px(s_tai, 7, 8, S7)
    px(s_tai, 8, 9, GLD3)  # brass pivot
    px(s_tai, 9, 8, S9)
    px(s_tai, 10, 7, S9)
    px(s_tai, 11, 6, S8)
    px(s_tai, 12, 6, S9)
    px(s_tai, 7, 10, S6)
    px(s_tai, 9, 10, S8)
    px(s_tai, 10, 11, S9)
    px(s_tai, 11, 12, S7)
    px(s_tai, 12, 12, S8)
    # Tiny crimson silk spool accent on right (`x=11..12, y=9`)
    px(s_tai, 11, 9, R5)
    px(s_tai, 12, 9, R4)
    add_wall_shadow(s_tai, max_x=15, max_y=15)
    _save("c02_sign_tailor_1x1.png", s_tai)

    # -------------------------------------------------------------------------
    # 3. `c02_sign_jeweler_1x1` (1x1): Hanging bracket sign with faceted sapphire/gem ring
    # -------------------------------------------------------------------------
    s_jew = _make_sign_base(R0, W6, GLD3)
    # Golden ring band (`x=6..10, y=9..12`)
    rect(s_jew, 6, 9, 11, 13, GLD2)
    rect(s_jew, 7, 10, 10, 12, R0)
    px(s_jew, 6, 9, GLD3)
    px(s_jew, 10, 12, W5)
    # Faceted sapphire/aqua diamond crown (`x=6..10, y=6..9`) with bright white sparkle
    rect(s_jew, 7, 6, 10, 7, S9)
    rect(s_jew, 6, 7, 11, 9, TEAL1)
    px(s_jew, 6, 7, S9)
    px(s_jew, 7, 7, B5)
    px(s_jew, 9, 8, B4)
    px(s_jew, 10, 8, B4)
    px(s_jew, 8, 9, TEAL1)
    # Starburst glint pixel
    px(s_jew, 5, 6, GLD3)
    add_wall_shadow(s_jew, max_x=15, max_y=15)
    _save("c02_sign_jeweler_1x1.png", s_jew)

    # -------------------------------------------------------------------------
    # 4. `c02_sign_bookshop_1x1` (1x1): Hanging bracket sign with open parchment tome
    # -------------------------------------------------------------------------
    s_bk = _make_sign_base(B2, W4, W7)
    # Leather book cover & gilded corner clasps (`x=4..12, y=7..12`)
    rect(s_bk, 4, 7, 13, 12, R3)
    px(s_bk, 4, 7, GLD2)
    px(s_bk, 12, 7, GLD2)
    px(s_bk, 4, 11, GLD2)
    px(s_bk, 12, 11, GLD2)
    # Arched open cream parchment pages (`x=5..7` and `x=9..11`, curved top at `y=6`) + spine `x=8`
    rect(s_bk, 5, 7, 8, 11, P5)
    rect(s_bk, 6, 6, 8, 7, P5)
    rect(s_bk, 9, 7, 12, 11, P4)
    rect(s_bk, 9, 6, 11, 7, P4)
    rect(s_bk, 8, 7, 9, 11, P0)  # center binding gutter
    # Subtle horizontal text lines (never resembling numerals)
    rect(s_bk, 6, 8, 8, 9, P1)
    rect(s_bk, 6, 10, 8, 11, P1)
    rect(s_bk, 9, 8, 11, 9, P1)
    rect(s_bk, 9, 10, 11, 11, P1)
    # Hanging crimson bookmark ribbon (`x=8, y=11..12`)
    px(s_bk, 8, 11, R5)
    px(s_bk, 8, 12, R5)
    add_wall_shadow(s_bk, max_x=15, max_y=15)
    _save("c02_sign_bookshop_1x1.png", s_bk)

    # -------------------------------------------------------------------------
    # 5. `c02_sign_grocer_1x1` (1x1): Hanging bracket sign with golden cheese wedge & red apple
    # -------------------------------------------------------------------------
    s_gr = _make_sign_base(DK1, W4, W6)
    # Left: Golden cheese wheel/wedge (`x=4..8, y=7..11`)
    rect(s_gr, 4, 8, 9, 12, GLD2)
    rect(s_gr, 5, 7, 9, 8, GLD3)
    px(s_gr, 6, 9, W6)   # cheese eye hole
    px(s_gr, 4, 11, W6)  # cheese rind
    px(s_gr, 8, 11, GLD1)
    # Right: Crisp red apple with green leaf (`x=9..12, y=7..11`)
    rect(s_gr, 9, 8, 13, 12, R5)
    px(s_gr, 9, 8, P5)   # glossy apple highlight
    px(s_gr, 12, 10, R3)
    px(s_gr, 12, 11, R2)
    px(s_gr, 10, 7, G4)  # fresh green leaf
    px(s_gr, 11, 7, G2)
    add_wall_shadow(s_gr, max_x=15, max_y=15)
    _save("c02_sign_grocer_1x1.png", s_gr)

    # -------------------------------------------------------------------------
    # 6. `c02_win_bakery_display_2w` (2x2 = 32x32): Warm illuminated bakery showcase
    # -------------------------------------------------------------------------
    wb = np.zeros((32, 32, 4), dtype=np.uint8)
    # Keep outer 2px border (`0..1` and `30..31`) transparent so all 4 quadrants are `upper`!
    # 3/4 Sloped Terracotta & Cream Striped Baker's Valance (`x=2..28, y=2..8`)
    for x in range(2, 29):
        is_red = ((x - 2) // 3) % 2 == 0
        c_top = R4 if is_red else P5
        c_mid = R3 if is_red else P4
        c_bot = R2 if is_red else P3
        px(wb, x, 2, W2)
        rect(wb, x, 3, x + 1, 5, c_top)
        rect(wb, x, 5, x + 1, 7, c_mid)
        if (x % 3) != 2:
            px(wb, x, 7, c_bot)
        px(wb, x, 8, DK1)  # crisp awning underside shadow

    # Heavy oak showcase frame (`x=3..27, y=9..25`)
    rect(wb, 3, 9, 28, 25, W2)
    rect(wb, 4, 9, 27, 10, W4)
    # Warm golden bakery hearth glow inside glass (`x=5..26, y=10..24`)
    for y in range(10, 24):
        for x in range(5, 26):
            dist = abs(x - 15.0) / 11.0 + abs(y - 16.5) / 8.0
            if dist < 0.55:
                wb[y, x] = GLD3
            elif dist < 0.95:
                wb[y, x] = GLD2
            else:
                wb[y, x] = W7 if y < 18 else GLD0

    # Upper hanging baker's shelf (`y=15`, `x=6..25`) with golden pretzels / croissants (`y=12..14`)
    rect(wb, 5, 15, 26, 16, W3)
    for bx in (7, 14, 21):
        rect(wb, bx, 12, bx + 4, 15, W6)
        rect(wb, bx + 1, 12, bx + 3, 14, GLD2)
        px(wb, bx + 1, 12, P5)

    # Lower wooden display counter (`y=22..24`) packed with 3 plump crusty bread loaves (`y=18..22`)!
    rect(wb, 5, 22, 26, 24, W4)
    for lx in (6, 13, 20):
        rect(wb, lx, 19, lx + 5, 22, W6)
        rect(wb, lx + 1, 18, lx + 4, 21, GLD2)
        px(wb, lx + 1, 18, P5)
        px(wb, lx + 2, 19, W4)  # score mark
        px(wb, lx + 4, 21, W3)

    # Slender vertical oak mullions (`x=11, x=19`)
    rect(wb, 11, 10, 12, 24, W3)
    rect(wb, 19, 10, 20, 24, W3)

    # Projecting stone counter sill (`x=2..28, y=25..28`) + corbels (`y=28`)
    rect(wb, 2, 25, 29, 26, P5)
    rect(wb, 2, 26, 29, 27, P3)
    rect(wb, 2, 27, 29, 28, P1)
    rect(wb, 4, 28, 7, 29, W2)
    rect(wb, 24, 28, 27, 29, W2)
    add_wall_shadow(wb, max_x=30, max_y=30)
    _save("c02_win_bakery_display_2w.png", wb)

    # -------------------------------------------------------------------------
    # 7. `c02_win_tailor_display_2w` (2x2 = 32x32): Boutique dress form & silk bolts showcase
    # -------------------------------------------------------------------------
    wt = np.zeros((32, 32, 4), dtype=np.uint8)
    # Molded slate & brass boutique cornice (`x=2..28, y=2..6`)
    rect(wt, 2, 2, 29, 3, B5)
    rect(wt, 2, 3, 29, 5, B4)
    rect(wt, 3, 5, 28, 6, GLD2)  # gilded boutique trim bar

    # Dark parlor frame (`x=3..27, y=6..25`)
    rect(wt, 3, 6, 28, 25, I0)
    rect(wt, 4, 6, 27, 7, I2)
    # Illuminated parlor backdrop (`x=5..26, y=7..24`)
    for y in range(7, 24):
        for x in range(5, 26):
            wt[y, x] = P4 if (x + y) % 7 != 0 else P5
            if y <= 8:
                wt[y, x] = P2

    # Draped crimson velvet swags in upper corners (`y=7..11`)
    for dx, dy_lim in ((5, 12), (6, 11), (7, 9), (25, 12), (24, 11), (23, 9)):
        rect(wt, dx, 7, dx + 1, dy_lim, R4 if dx in (6, 24) else R2)

    # Left showcase bay (`x=6..14`): Tailored Royal-Blue & Gold Dress Form Mannequin!
    px(wt, 10, 10, W3)                 # wooden neck finial
    rect(wt, 9, 11, 12, 12, P5)        # white lace collar
    rect(wt, 8, 12, 13, 16, B4)        # fitted royal-blue bodice
    px(wt, 9, 13, B5)                  # bodice highlight
    rect(wt, 8, 15, 13, 16, GLD2)      # golden waist sash
    rect(wt, 7, 16, 14, 21, B3)        # flared gown skirt
    rect(wt, 8, 16, 12, 21, B4)
    px(wt, 9, 17, B5)
    rect(wt, 10, 21, 11, 24, W2)       # turned wooden stand post
    rect(wt, 8, 23, 13, 24, W3)

    # Center slender brass mullion (`x=15`)
    rect(wt, 15, 7, 16, 24, W6)

    # Right showcase bay (`x=17..25`): 3 Upright Rolled Bolts of Fine Cloth on oak rack!
    rect(wt, 17, 22, 26, 24, W3)
    # Bolt 1: Crimson velvet (`x=17..19, y=13..22`)
    rect(wt, 17, 13, 20, 22, R4)
    rect(wt, 17, 13, 18, 22, R5)
    px(wt, 18, 13, P5)
    # Bolt 2: Emerald silk (`x=20..22, y=11..22`)
    rect(wt, 20, 11, 23, 22, G2)
    rect(wt, 20, 11, 21, 22, G4)
    px(wt, 21, 11, P5)
    # Bolt 3: Golden brocade (`x=23..25, y=14..22`)
    rect(wt, 23, 14, 26, 22, GLD1)
    rect(wt, 23, 14, 24, 22, GLD2)
    px(wt, 24, 14, GLD3)

    # Molded limestone sill (`x=2..28, y=25..28`) + corbels
    rect(wt, 2, 25, 29, 26, S9)
    rect(wt, 2, 26, 29, 27, S7)
    rect(wt, 2, 27, 29, 28, S5)
    rect(wt, 4, 28, 7, 29, I1)
    rect(wt, 24, 28, 27, 29, I1)
    add_wall_shadow(wt, max_x=30, max_y=30)
    _save("c02_win_tailor_display_2w.png", wt)

    # -------------------------------------------------------------------------
    # 8. `c02_win_book_display_2w` (2x2 = 32x32): Antiquarian book & map showcase window
    # -------------------------------------------------------------------------
    wk = np.zeros((32, 32, 4), dtype=np.uint8)
    # Heavy carved scholar oak lintel (`x=2..28, y=2..5`)
    rect(wk, 2, 2, 29, 3, W6)
    rect(wk, 2, 3, 29, 5, W3)
    rect(wk, 3, 5, 28, 25, W1)

    # Upper diamond-leaded transom (`x=5..26, y=6..11`)
    for y in range(6, 11):
        for x in range(5, 26):
            if (x + y) % 4 == 0 or (x - y) % 4 == 0:
                wk[y, x] = I2
            else:
                wk[y, x] = B2 if y < 9 else TEAL0
    rect(wk, 4, 11, 27, 12, W4)  # horizontal oak transom bar

    # Lower warm candlelit bookshop parlor (`x=5..26, y=12..24`)
    for y in range(12, 24):
        for x in range(5, 26):
            wk[y, x] = GLD3 if (18 <= x <= 23 and 14 <= y <= 20) else (W7 if y < 16 else GLD0)

    # Bookshelf tier (`x=5..17`): row of colorful leather-bound grimoire spines + gold bands
    rect(wk, 5, 22, 26, 24, W3)
    book_cols = [
        (6, 14, R3, GLD2),
        (8, 13, B3, GLD3),
        (10, 15, G0, GLD2),
        (12, 13, W4, GLD3),
        (14, 14, R2, GLD2),
        (16, 15, B1, S8),
    ]
    for bx, top_y, bcol, trim in book_cols:
        rect(wk, bx, top_y, bx + 2, 22, bcol)
        px(wk, bx, top_y + 2, trim)
        px(wk, bx, top_y + 5, trim)

    # Right side (`x=19..25`): Open angled folio + rolled parchment map scroll + brass candle!
    rect(wk, 19, 19, 23, 22, P5)       # open folio on lectern
    px(wk, 21, 20, R5)                 # illuminated capital letter
    rect(wk, 23, 16, 25, 22, P4)       # rolled map scroll
    px(wk, 23, 19, R5)                 # red scroll ribbon
    rect(wk, 20, 16, 21, 19, GLD2)     # candle wax/holder
    px(wk, 20, 14, S9)                 # bright candle flame core
    px(wk, 20, 15, GLD2)

    # Weathered mossy-stone sill (`x=2..28, y=25..28`)
    rect(wk, 2, 25, 29, 26, S7)
    rect(wk, 2, 26, 29, 27, S5)
    rect(wk, 2, 27, 29, 28, I2)
    px(wk, 6, 26, G1)                  # subtle scholar-street moss fleck
    px(wk, 23, 26, G1)
    rect(wk, 4, 28, 7, 29, I0)
    rect(wk, 24, 28, 27, 29, I0)
    add_wall_shadow(wk, max_x=30, max_y=30)
    _save("c02_win_book_display_2w.png", wk)

    # -------------------------------------------------------------------------
    # 9. `c02_addon_produce_stall_2x2` (2x2 = 32x32): Striped awning fruit/veg stall
    # -------------------------------------------------------------------------
    ps = np.zeros((32, 32, 4), dtype=np.uint8)
    # Keep `x=0..1` and `x=30..31` + `y=0..1` transparent -> all 4 cells cleanly `upper`!
    # 3/4 Sloped Tri-Color Market Awning (`x=2..29, y=2..12`: Green / Cream / Berry-Red stripes)
    rect(ps, 2, 2, 30, 3, W2)  # wooden ledger bar bolted to shop wall
    stripe_sets = [
        (G2, G1, G0),
        (P5, P4, P2),
        (R5, R4, R2),
        (P5, P4, P2),
    ]
    for x in range(2, 30):
        hi, mid, lo = stripe_sets[((x - 2) // 4) % len(stripe_sets)]
        rect(ps, x, 3, x + 1, 6, hi)
        rect(ps, x, 6, x + 1, 10, mid)
        rect(ps, x, 10, x + 1, 11, lo)
        if (x % 4) != 3:
            px(ps, x, 11, lo)
        px(ps, x, 12, DK0)

    # Side oak awning posts (`x=2..3` and `x=28..29`, `y=11..30`) + shaded stall interior (`y=13..16`)
    rect(ps, 3, 13, 29, 17, DK1)
    rect(ps, 2, 11, 4, 30, W3)
    rect(ps, 2, 11, 3, 30, W5)
    rect(ps, 28, 11, 30, 30, W2)
    rect(ps, 28, 11, 29, 30, W4)

    # Slanted 3-bin wooden produce display rack (`x=3..28, y=16..26`)
    rect(ps, 3, 16, 29, 26, W3)
    rect(ps, 3, 24, 29, 26, W5)  # front wooden lip rail
    rect(ps, 11, 16, 12, 25, W4)  # divider 1
    rect(ps, 20, 16, 21, 25, W4)  # divider 2

    # Bin 1 (`x=4..10, y=16..23`): Glossy Red Apples!
    for ax, ay in ((4, 20), (7, 20), (9, 21), (5, 17), (8, 18), (6, 22)):
        rect(ps, ax, ay, ax + 3, ay + 3, R5)
        px(ps, ax, ay, P5)
        px(ps, ax + 2, ay + 2, R2)

    # Bin 2 (`x=12..19, y=16..23`): Crisp Leafy Green Cabbages & Melons!
    for gx, gy in ((12, 19), (16, 19), (14, 16), (17, 16), (13, 21)):
        rect(ps, gx, gy, gx + 3, gy + 3, G3)
        px(ps, gx + 1, gy, G4)
        px(ps, gx + 2, gy + 2, G0)

    # Bin 3 (`x=21..27, y=16..23`): Bright Golden Oranges, Lemons & Squash!
    for ox, oy in ((21, 20), (24, 20), (22, 17), (25, 17), (23, 21)):
        rect(ps, ox, oy, ox + 3, oy + 3, GLD2)
        px(ps, ox, oy, GLD3)
        px(ps, ox + 2, oy + 2, GLD0)

    # Under-rack woven harvest baskets & crates (`x=4..27, y=26..30`)
    rect(ps, 4, 26, 28, 30, DK0)
    rect(ps, 5, 26, 13, 30, W6)   # left wicker basket
    rect(ps, 6, 27, 12, 29, W7)
    rect(ps, 15, 26, 22, 30, P3)  # middle grain sack
    rect(ps, 23, 26, 27, 30, W4)  # right crate
    rect(ps, 2, 30, 30, 31, SHD)
    _save("c02_addon_produce_stall_2x2.png", ps)

    # -------------------------------------------------------------------------
    # 10. `c02_addon_goods_crates_2x1` (2x1 = 32x16): Merchant display crates & sacks
    # -------------------------------------------------------------------------
    gc = np.zeros((16, 32, 4), dtype=np.uint8)
    # Keep `x=0..1, x=30..31, y=0..1` transparent -> fits cleanly inside `_r` wall margins too!
    # Left (`x=2..13, y=3..14`): 3/4 Slatted Oak Merchant Crate
    rect(gc, 2, 3, 14, 6, W7)     # 3/4 top lid plane
    rect(gc, 3, 4, 13, 5, W6)
    rect(gc, 2, 6, 14, 15, W4)    # front plank face
    rect(gc, 3, 7, 13, 14, W5)
    rect(gc, 3, 10, 13, 11, W3)   # horizontal slat seam
    # Diagonal crate brace
    for d in range(6):
        px(gc, 4 + d, 8 + d, W6)
    px(gc, 3, 7, I0)
    px(gc, 12, 7, I0)

    # Center (`x=13..22, y=2..14`): Plump Tied Burlap Flour/Grain Sack
    rect(gc, 15, 2, 19, 4, P4)    # ruffled sack ears above cord
    rect(gc, 15, 4, 19, 5, R4)    # crimson tie cord
    rect(gc, 13, 5, 22, 14, P3)   # rounded burlap body
    rect(gc, 14, 6, 20, 13, P4)
    rect(gc, 15, 7, 18, 11, P5)   # sunlit highlight
    rect(gc, 13, 13, 22, 15, P1)  # shaded sack bottom

    # Right (`x=21..28, y=6..14`): Glazed Terracotta Olive/Spice Jar + Waxed Cheese Wheel!
    rect(gc, 22, 6, 26, 7, P5)    # cork/parchment stopper
    rect(gc, 21, 7, 27, 14, TC_JAR)
    rect(gc, 22, 8, 25, 13, GLD1)
    px(gc, 22, 8, GLD3)
    # Small golden cheese wheel leaning in front (`x=24..28, y=10..14`)
    rect(gc, 24, 10, 29, 15, GLD2)
    rect(gc, 25, 10, 28, 11, GLD3)
    px(gc, 28, 13, W6)

    # Crisp ground contact shadow (`y=15, x=2..29`)
    rect(gc, 2, 15, 30, 16, SHD)
    _save("c02_addon_goods_crates_2x1.png", gc)

    # -------------------------------------------------------------------------
    # 11. `c02_win_jeweler_display_2w` (2x2 = 32x32): Royal velvet jeweler & watch showcase
    # -------------------------------------------------------------------------
    wj = np.zeros((32, 32, 4), dtype=np.uint8)
    # Royal-blue & gilded brass boutique canopy cornice (`x=2..28, y=2..7`)
    rect(wj, 2, 2, 29, 3, GLD3)
    rect(wj, 2, 3, 29, 5, B4)
    rect(wj, 2, 5, 29, 6, B3)
    for sx in range(3, 28, 4):
        px(wj, sx, 4, GLD2)
        px(wj, sx + 1, 6, GLD2)
    rect(wj, 3, 7, 28, 8, DK1)

    # Carved dark-iron & brass showcase frame (`x=3..27, y=8..25`)
    rect(wj, 3, 8, 28, 25, I0)
    rect(wj, 4, 8, 27, 9, GLD1)
    # Deep burgundy/crimson velvet jewelry parlor interior (`x=5..26, y=9..24`)
    for y in range(9, 24):
        for x in range(5, 26):
            wj[y, x] = R1 if (y < 13 or y > 21) else (R2 if (x + y) % 5 != 0 else R3)
    # Central brass mullion (`x=15..16`)
    rect(wj, 15, 9, 16, 24, GLD1)
    rect(wj, 16, 9, 17, 24, W2)

    # Left Velvet Bust (`x=6..14`): Sapphire & Diamond Royal Necklace + Ring Cushion!
    rect(wj, 7, 13, 13, 21, B1)        # midnight-velvet jewelry bust
    rect(wj, 8, 12, 12, 14, B2)
    # Gleaming gold & sapphire necklace arc (`x=8..11, y=14..18`)
    px(wj, 8, 14, GLD3)
    px(wj, 11, 14, GLD3)
    px(wj, 8, 15, GLD2)
    px(wj, 11, 15, GLD2)
    rect(wj, 9, 16, 11, 18, TEAL1)     # faceted sapphire pendant
    px(wj, 9, 16, S9)                  # diamond glint
    rect(wj, 6, 21, 14, 24, W3)        # showcase counter
    px(wj, 7, 20, GLD2)                # ring band on cushion
    px(wj, 7, 19, S9)

    # Right Display (`x=17..25`): Golden Pocket Watch on Stand + Ruby Tiara!
    rect(wj, 17, 21, 26, 24, W3)
    # Ornate golden pocket-watch / mantle clock (`x=18..23, y=13..21`)
    rect(wj, 19, 12, 22, 13, GLD3)     # top watch bow ring
    rect(wj, 18, 13, 24, 20, GLD2)     # golden case
    rect(wj, 19, 14, 23, 19, P5)       # ivory clock dial
    px(wj, 21, 15, I0)                 # minute hand
    px(wj, 21, 16, I0)                 # center arbor
    px(wj, 22, 16, I0)                 # hour hand
    rect(wj, 19, 20, 23, 21, W5)       # wooden pedestal
    # Ruby gem accent on side cushion (`x=24..25, y=18..20`)
    px(wj, 24, 19, R5)
    px(wj, 24, 18, S9)

    # Molded white-marble sill (`x=2..28, y=25..28`) + corbels
    rect(wj, 2, 25, 29, 26, S9)
    rect(wj, 2, 26, 29, 27, S7)
    rect(wj, 2, 27, 29, 28, S5)
    rect(wj, 4, 28, 7, 29, I1)
    rect(wj, 24, 28, 27, 29, I1)
    add_wall_shadow(wj, max_x=30, max_y=30)
    _save("c02_win_jeweler_display_2w.png", wj)

    # -------------------------------------------------------------------------
    # 12. `c02_tower_watchmaker_base_4x2` (4x2 = 64x32): Grounded Stone Watchmaker Tower Base
    #     Matches `cg_tower_clock_shaft_4w` (`x=8..55`) + stepped plinth (`x=6..57`, `y=0..31`)
    #     so ground baseline aligns to the exact pixel (`y=31`) with `rm_wall_rustic1f_*`!
    # -------------------------------------------------------------------------
    tb = np.zeros((32, 64, 4), dtype=np.uint8)
    C_ST_DK = pal_color("#777579")
    C_ST_MD = pal_color("#867972")
    C_ST_WM = pal_color("#9a8c81")
    C_ST_LT = pal_color("#ad9d94")
    C_ST_HI = pal_color("#c5c7c4")
    # Coursed ashlar tower masonry shaft (`x=8..55, y=0..27`)
    for y in range(0, 28):
        row_band = y // 5
        for x in range(8, 56):
            if x in (8, 55):
                tb[y, x] = I1
            elif x in (9, 10):
                tb[y, x] = C_ST_HI if (row_band % 2 == 0) else C_ST_LT
            elif x in (53, 54):
                tb[y, x] = I3 if x == 54 else C_ST_DK
            elif y % 5 == 0:
                tb[y, x] = I2
            elif ((x + (row_band % 2) * 5) % 10) == 0:
                tb[y, x] = C_ST_DK
            else:
                tb[y, x] = C_ST_LT if ((x + y) % 7 == 0) else (C_ST_WM if x < 32 else C_ST_MD)
    # Top cornice shadow under `cg_tower_belfry_frieze_4w` (`y=0..1`)
    rect(tb, 9, 0, 55, 1, I2)
    # Stepped grounded granite plinth (`x=6..57, y=28..32`) matching `y=31` ground baseline!
    rect(tb, 7, 27, 57, 28, S7)
    rect(tb, 6, 28, 58, 30, S5)
    rect(tb, 6, 30, 58, 31, I2)
    rect(tb, 6, 31, 58, 32, I0)
    px(tb, 6, 28, S8)
    px(tb, 57, 28, I1)

    # Central Horology Brass Pendulum & Gear Showcase Window (`x=18..45, y=4..25`)
    rect(tb, 17, 3, 47, 5, S8)         # carved stone lintel
    rect(tb, 18, 5, 46, 24, I0)        # iron window frame
    # Warm golden candlelit watchmaker workshop glow (`x=20..44, y=6..23`)
    for y in range(6, 23):
        for x in range(20, 44):
            tb[y, x] = W3 if y < 9 else (GLD0 if (x < 24 or x > 39) else GLD2)
    # Swinging brass pendulum in center bay (`x=31..32, y=7..19`) + bob (`x=30..33, y=16..19`)
    rect(tb, 31, 7, 33, 16, W5)
    rect(tb, 30, 16, 34, 20, GLD3)
    px(tb, 31, 17, S9)
    # Interlocking brass clockwork gears on left (`x=22..26, y=11..16`) & right (`x=37..41, y=12..17`)
    rect(tb, 22, 11, 27, 16, GLD1)
    rect(tb, 23, 12, 26, 15, GLD3)
    px(tb, 24, 13, W2)
    rect(tb, 37, 12, 42, 17, GLD1)
    rect(tb, 38, 13, 41, 16, GLD3)
    px(tb, 39, 14, W2)
    # Wooden watchmaker workbench (`y=20..23`) + window mullions (`x=28, x=35`) + stone sill (`y=24..26`)
    rect(tb, 20, 20, 44, 23, W4)
    rect(tb, 28, 6, 29, 23, I1)
    rect(tb, 35, 6, 36, 23, I1)
    rect(tb, 17, 24, 47, 25, S8)
    rect(tb, 17, 25, 47, 26, I2)
    saved.append(save_verified_part(Image.fromarray(tb, mode="RGBA"), PARTS_DIR / "c02_tower_watchmaker_base_4x2.png"))

    # -------------------------------------------------------------------------
    # 13. `c02_tower_hyphen_link_2x7` (2x7 = 32x112): Recessed Stone/Slate Hyphen Link
    #     Placed at `(x=3..4, y=2..8)` behind both the 4w Clock Tower (`x<=55/57`) and
    #     the 6w Classical Marble Hall (`x>=64/66`), bridging `global x=54..68` with
    #     mansard slate, aligned cornices, rusticated base & 3/4 east cast AO shadow!
    # -------------------------------------------------------------------------
    hy = np.zeros((112, 32, 4), dtype=np.uint8)
    # Upper mansard slate link (`y=1..27`, corresponding to `global y=33..59`, `local x=6..23`)
    # Tucks seamlessly right under `cg_tower_slate_clock_top` eave (`y=32`) and behind `rm_roof_l`!
    for y in range(1, 28):
        x_lim = 23 if y < 6 else 19
        for x in range(6, x_lim):
            if x <= 9 or y <= 2:
                hy[y, x] = B0          # deep 3/4 east & eave shadow cast by tower belfry
            elif y % 4 == 0:
                hy[y, x] = B1
            else:
                hy[y, x] = B2 if (x + y) % 3 == 0 else B3
    # White-marble mansard eave cornice (`y=26..31`, matching `rm_roof_l` bottom cornice!)
    rect(hy, 6, 26, 19, 27, I1)
    rect(hy, 6, 27, 19, 29, S8)
    rect(hy, 6, 29, 19, 31, P3)
    rect(hy, 6, 31, 19, 32, P1)
    rect(hy, 7, 26, 10, 32, I1)

    # 2F Ivory Marble Hyphen (`y=32..63`, `global y=64..95`) + 3/4 East Tower Shadow (`x=7..11`)
    for y in range(32, 64):
        for x in range(6, 20):
            if x <= 9:
                hy[y, x] = DK1 if x <= 8 else SHD
            elif x <= 11:
                hy[y, x] = P0
            elif y % 6 == 0:
                hy[y, x] = P1
            else:
                hy[y, x] = P3 if (x + y) % 4 == 0 else P4

    # Aligned Row-6 Classical Cornice Band (`y=64..79`, matching `rm_band_l` row-for-row!)
    rect(hy, 6, 64, 20, 66, S8)
    rect(hy, 6, 66, 20, 68, P2)
    rect(hy, 6, 68, 20, 71, P4)
    for dx in (11, 15):
        rect(hy, dx, 66, dx + 2, 68, S9)
    rect(hy, 6, 71, 20, 78, P3)
    px(hy, 13, 74, GLD2)
    rect(hy, 6, 78, 20, 80, P1)
    rect(hy, 6, 64, 10, 80, I1)

    # 1F Rusticated Ashlar Hyphen + Grounded Plinth (`y=80..111`, `global y=112..143`)
    for y in range(80, 108):
        for x in range(8, 20):
            if x <= 10:
                hy[y, x] = DK1 if x <= 9 else I1
            elif x == 11:
                hy[y, x] = I3
            elif y % 5 == 0:
                hy[y, x] = I2
            else:
                hy[y, x] = S6 if (y // 5) % 2 == 0 else P2
    rect(hy, 8, 108, 20, 110, S5)
    rect(hy, 8, 110, 20, 111, I2)
    rect(hy, 8, 111, 20, 112, I0)
    saved.append(save_verified_part(Image.fromarray(hy, mode="RGBA"), PARTS_DIR / "c02_tower_hyphen_link_2x7.png"))

    return saved


def _stamp_nr_span(
    stamps: list[dict[str, Any]],
    *,
    x0: int,
    w: int,
    y: int,
    prefix: str,
    left_party: bool,
    right_party: bool,
    has_ab: bool = True,
) -> None:
    """Stamp `07_narrow_rowhouses` wall/band span with airtight party-wall edges where connected."""
    l_id = f"{prefix}_party_l" if left_party else f"{prefix}_l"
    r_id = f"{prefix}_party_r" if right_party else f"{prefix}_r"
    stamps.append({"part": l_id, "x": x0, "y": y})
    for i in range(1, w - 1):
        m_id = (f"{prefix}_mA" if (i % 2 == 1) else f"{prefix}_mB") if has_ab else f"{prefix}_m"
        stamps.append({"part": m_id, "x": x0 + i, "y": y})
    stamps.append({"part": r_id, "x": x0 + w - 1, "y": y})


def build_10_shop_buildings() -> list[dict[str, Any]]:
    """Assemble 10 unmistakably distinct RPG shop, workshop & market buildings."""
    buildings: list[dict[str, Any]] = []

    # =========================================================================
    # 1. `c02_village_bakery` — 마을 빵집(사다리 별채) (10x10, 2 doors -> medium)
    #    Broad 6w terracotta front gable + rooster weathervane + red brick bread-oven
    #    chimney + bakery bread showcase + bread sign + lower 4w side annex with 1x4 ladder!
    # =========================================================================
    st_bakery: list[dict[str, Any]] = [
        # Right 4w stepped lower terracotta annex (`x=5..9, y=3..9`)
        {"part": "ci_roof_hip_mA", "x": 5, "y": 3},
        {"part": "ci_roof_hip_mB", "x": 6, "y": 3},
        {"part": "ci_roof_hip_mA", "x": 7, "y": 3},
        {"part": "ci_roof_hip_r", "x": 8, "y": 3},
        {"part": "ci_dormer_terracotta_1w", "x": 7, "y": 3},
        {
            "macro": "wall_span", "x": 5, "y": 6, "w": 5,
            "left": "ci_wall_plaster2f_mA",
            "mids": ["ci_wall_plaster2f_mB", "ci_wall_plaster2f_mA", "ci_wall_plaster2f_mB"],
            "right": "ci_wall_plaster2f_r",
        },
        {
            "macro": "wall_span", "x": 5, "y": 8, "w": 5,
            "left": "ci_wall_plaster1f_mA",
            "mids": ["ci_wall_plaster1f_mB", "ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"],
            "right": "ci_wall_plaster1f_r",
        },
        {"part": "ci_addon_roof_ladder_1x4", "x": 6, "y": 6},
        {"part": "ci_win_green_shutter_2w", "x": 7, "y": 6},
        {"part": "c02_addon_goods_crates_2x1", "x": 6, "y": 9},
        {"part": "cavity_single_1x2", "x": 8, "y": 8},

        # Left 6w broad front-gable village bakery (`x=0..5, y=0..9`) + brick bread-oven chimney
        {"part": "ci_gable_valley_6w", "x": 0, "y": 1},
        {"part": "ci_crown_weathervane_2x2", "x": 2, "y": 0},
        {"part": "ci_gable_front_6w", "x": 0, "y": 2},
        {"part": "ci_chimney_hearth_2x2", "x": 5, "y": 2},
        {
            "macro": "wall_span", "x": 0, "y": 5, "w": 6,
            "left": "ci_wall_plaster2f_l",
            "mids": ["ci_wall_plaster2f_mA", "ci_wall_plaster2f_mB", "ci_wall_plaster2f_mA", "ci_wall_plaster2f_mB"],
            "right": "ci_wall_plaster2f_r",
        },
        {"part": "ci_win_green_flowerbox_2w", "x": 1, "y": 5},
        {"part": "ci_win_green_flowerbox_2w", "x": 3, "y": 5},
        {
            "macro": "band_span", "x": 0, "y": 7, "w": 6,
            "left": "tc_band_oak_l", "mids": ["tc_band_oak_m"], "right": "tc_band_oak_r",
        },
        {
            "macro": "wall_span", "x": 0, "y": 8, "w": 6,
            "left": "ci_wall_plaster1f_l",
            "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB", "ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"],
            "right": "ci_wall_plaster1f_r",
        },
        {"part": "c02_sign_bakery_1x1", "x": 0, "y": 8},
        {"part": "c02_win_bakery_display_2w", "x": 1, "y": 8},
        {"part": "cavity_arch_2x2", "x": 3, "y": 8},
        {"part": "ci_addon_twin_lamp_1w", "x": 5, "y": 8},
    ]
    buildings.append({
        "id": "c02_village_bakery",
        "name": "마을 빵집(사다리 별채)",
        "enName": "Village Bakery & Oven Annex",
        "description": "구운 빵 진열창과 황금 식빵 간판, 화덕 벽돌 굴뚝, 우측 지붕 사다리 별채를 갖춘 정겨운 마을 빵집.",
        "cat": "town",
        "interior": ["shop"],
        "tags": [
            "상점", "가게", "시장", "빵집", "베이커리", "제과점", "화덕", "밀가루",
            "shop", "store", "market", "bakery", "bread", "pastry", "oven",
        ],
        "width": 10,
        "height": 10,
        "stamps": st_bakery,
        "doorEvents": [
            {"x": 3, "y": 8, "w": 2, "h": 2, "cavity": "cavity_arch_2x2", "doorClosed": "door_arch_iron_f0", "doorStrip": "door_arch_iron_strip"},
            {"x": 8, "y": 8, "w": 1, "h": 2, "cavity": "cavity_single_1x2", "doorClosed": "door_oak_single_f0", "doorStrip": "door_oak_single_strip"},
        ],
    })

    # =========================================================================
    # 2. `c02_produce_greengrocer` — 과일·채소 청과상 (10x6, 1 door -> medium)
    #    Golden straw-thatch cottage roof + thatch dormer + left open barrel shed +
    #    colorful striped produce stall + shop awning + fruit/cheese sign + crates!
    # =========================================================================
    st_grocer: list[dict[str, Any]] = [
        # Main 8w golden thatched cottage (`x=2..9, y=0..5`, opaque left join at `x=2` behind barrel lean-to!)
        {"part": "tg_chimney_stone_2x2", "x": 3, "y": 0},
        {
            "macro": "ridge_span", "x": 2, "y": 1, "w": 8,
            "left": "tg_roof_l",
            "mids": ["tg_roof_mA", "tg_roof_mB", "tg_roof_mA", "tg_roof_mB"],
            "right": "tg_roof_r",
        },
        {"part": "tg_dormer_thatch_2w", "x": 6, "y": 1},
        {
            "macro": "wall_span", "x": 2, "y": 4, "w": 8,
            "left": "tg_wall_farm1f_mA",
            "mids": ["tg_wall_farm1f_mB", "tg_wall_farm1f_mA"],
            "right": "tg_wall_farm1f_r",
        },
        # Left 2w open timber barrel lean-to (`x=0..1, y=1..5`)
        {"part": "lf_leanto_roof_l_2w", "x": 0, "y": 1},
        {"part": "lf_leanto_barrels_l_2w", "x": 0, "y": 4},
        # Rich 1F Greengrocer Market Front (`x=2..9, y=4..5`)
        {"part": "c02_addon_produce_stall_2x2", "x": 2, "y": 4},
        {"part": "cavity_double_2x2", "x": 4, "y": 4},
        {"part": "tc_win_shop_awning_2w", "x": 6, "y": 4},
        {"part": "c02_sign_grocer_1x1", "x": 8, "y": 4},
        {"part": "c02_addon_goods_crates_2x1", "x": 8, "y": 5},
    ]
    buildings.append({
        "id": "c02_produce_greengrocer",
        "name": "과일·채소 청과상",
        "enName": "Fresh Produce Greengrocer",
        "description": "삼색 줄무늬 차양의 사과·배추·오렌지 가판대와 오크통 처마 창고, 식료품 자루가 놓인 시골 청과상.",
        "cat": "town",
        "interior": ["shop"],
        "tags": [
            "상점", "가게", "시장", "청과상", "과일가게", "채소가게", "농산물", "식료품점",
            "shop", "store", "market", "greengrocer", "produce", "fruit", "vegetable", "stall",
        ],
        "width": 10,
        "height": 6,
        "stamps": st_grocer,
        "doorEvents": [
            {"x": 4, "y": 4, "w": 2, "h": 2, "cavity": "cavity_double_2x2", "doorClosed": "door_tavern_double_f0", "doorStrip": "door_tavern_double_strip"},
        ],
    })

    # =========================================================================
    # 3. `c02_brick_narrow_shop` — 적벽돌 좁은 상점 (4x9, 1 door -> area=36 small!)
    #    Vertical 4w Flemish crow-stepped red-brick merchant shop with brick chimney,
    #    paired arched merchant windows, rusticated dark-slate 1F, sign & arch door!
    # =========================================================================
    st_brick: list[dict[str, Any]] = [
        {"part": "bg_roof_l", "x": 0, "y": 1},
        {"part": "bg_roof_r", "x": 2, "y": 1},
        {"part": "bg_chimney_2x2", "x": 2, "y": 0},
        {"part": "bg_stepped_gable_4w", "x": 0, "y": 1},
        {
            "macro": "wall_span", "x": 0, "y": 4, "w": 4,
            "left": "bg_wall_brick2f_l",
            "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
            "right": "bg_wall_brick2f_r",
        },
        {"part": "bg_win_merchant_1w", "x": 1, "y": 4},
        {"part": "bg_win_merchant_1w", "x": 2, "y": 4},
        {
            "macro": "band_span", "x": 0, "y": 6, "w": 4,
            "left": "bg_band_l", "mids": ["bg_band_m"], "right": "bg_band_r",
        },
        {
            "macro": "wall_span", "x": 0, "y": 7, "w": 4,
            "left": "bg_wall_slate1f_l",
            "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
            "right": "bg_wall_slate1f_r",
        },
        {"part": "c02_sign_jeweler_1x1", "x": 0, "y": 7},
        {"part": "bg_win_merchant_1w", "x": 1, "y": 7},
        {"part": "cavity_arch_2x2", "x": 2, "y": 7},
    ]
    buildings.append({
        "id": "c02_brick_narrow_shop",
        "name": "적벽돌 좁은 상점",
        "enName": "Narrow Flemish Brick Shop",
        "description": "플랑드르식 계단 박공과 적벽돌 상인 창문, 점판암 1층 아치 출입구가 조화를 이루는 좁은 길드 상점.",
        "cat": "town",
        "interior": ["shop"],
        "tags": [
            "상점", "가게", "시장", "적벽돌상점", "소품점", "만물상", "길드상점", "공방",
            "shop", "store", "market", "brick", "narrow", "merchant", "guild",
        ],
        "width": 4,
        "height": 9,
        "stamps": st_brick,
        "doorEvents": [
            {"x": 2, "y": 7, "w": 2, "h": 2, "cavity": "cavity_arch_2x2", "doorClosed": "door_arch_iron_f0", "doorStrip": "door_arch_iron_strip"},
        ],
    })

    # =========================================================================
    # 4. `c02_rowhouse_trio_shops` — 3색 연립 상가 블록 (18x12, 3 doors -> area=72 large!)
    #    Connected staggered 3-color narrow medieval rowhouse street block:
    #    - Left 2w barrel lean-to (`x=0..1`) + West 5w Warm Wood Bakery/Grocer (`x=2..6, y=2..11`)
    #    - Center 6w Tall 3-Story Slate-Blue Guild Boutique (`x=7..12, y=0..11`)
    #    - East 5w Terracotta Book & Curio Shop (`x=13..17, y=2..11`)
    #    With 3 distinct entrances, 3 roof colors, and 3 hanging signs!
    # =========================================================================
    st_trio: list[dict[str, Any]] = []

    # West 5w Warm Wood Rowhouse (`x=2..6, y=2..11`, party wall on right `x=6`, party wall on left `x=2` at 1F!)
    st_trio.append({"part": "nr_gable_cap_wood_5w", "x": 2, "y": 2})
    st_trio.append({"part": "nr_gable_slope_wood_5w", "x": 2, "y": 4})
    st_trio.append({"part": "nr_gable_front_wood_5w", "x": 2, "y": 5})
    _stamp_nr_span(st_trio, x0=2, w=5, y=8, prefix="nr_wall_timber2f", left_party=True, right_party=True, has_ab=True)
    _stamp_nr_span(st_trio, x0=2, w=5, y=9, prefix="nr_band_oak", left_party=True, right_party=True, has_ab=False)
    _stamp_nr_span(st_trio, x0=2, w=5, y=10, prefix="nr_wall_stone1f", left_party=True, right_party=True, has_ab=True)
    # Left 2w Open Timber Market Barrel Shed (`x=0..1, y=7..11`) tucked against `x=2` party wall!
    st_trio.append({"part": "lf_leanto_roof_l_2w", "x": 0, "y": 7})
    st_trio.append({"part": "lf_leanto_barrels_l_2w", "x": 0, "y": 10})

    # Center 6w Taller Slate-Blue Guild Rowhouse (`x=7..12, y=0..11`, rising 2 tiles higher!)
    st_trio.append({"part": "nr_gable_cap_slate_6w", "x": 7, "y": 0})
    st_trio.append({"part": "nr_gable_slope_slate_6w", "x": 7, "y": 2})
    st_trio.append({"part": "nr_gable_front_slate_6w", "x": 7, "y": 3})
    _stamp_nr_span(st_trio, x0=7, w=6, y=6, prefix="nr_band_oak", left_party=False, right_party=False, has_ab=False)
    _stamp_nr_span(st_trio, x0=7, w=6, y=7, prefix="nr_wall_plank2f", left_party=True, right_party=True, has_ab=True)
    _stamp_nr_span(st_trio, x0=7, w=6, y=9, prefix="nr_band_oak", left_party=True, right_party=True, has_ab=False)
    _stamp_nr_span(st_trio, x0=7, w=6, y=10, prefix="nr_wall_stone1f", left_party=True, right_party=True, has_ab=True)

    # East 5w Terracotta Rowhouse (`x=13..17, y=2..11`, party wall on left `x=13`)
    st_trio.append({"part": "nr_gable_cap_terra_5w", "x": 13, "y": 2})
    st_trio.append({"part": "nr_gable_slope_terra_5w", "x": 13, "y": 4})
    st_trio.append({"part": "nr_gable_front_terra_5w", "x": 13, "y": 5})
    _stamp_nr_span(st_trio, x0=13, w=5, y=8, prefix="nr_wall_timber2f", left_party=True, right_party=False, has_ab=True)
    _stamp_nr_span(st_trio, x0=13, w=5, y=9, prefix="nr_band_oak", left_party=True, right_party=False, has_ab=False)
    _stamp_nr_span(st_trio, x0=13, w=5, y=10, prefix="nr_wall_stone1f", left_party=True, right_party=False, has_ab=True)

    # Note: West & East `y=7..8` need full 2-tile 2F walls: let's stamp 2F at `y=7` (`y=7..8`) right below `y=5..7` gable?
    # Wait: `nr_gable_front_*_5w` is `5x3` (`y=5..7` -> occupies rows 5, 6, 7!), so below row 7 is row 8 (`1` row if band is row 9)!
    # Let's place West & East gables at `y=1` (`cap y=1..2`, `slope y=3`, `front y=4..6`), `2F` at `y=7..8`, `band` at `y=9`, `1F` at `y=10..11`!
    st_trio.clear()
    # Rebuild cleanly with exact 2-tile 2F walls on ALL 3 units (`West y=1..11`, `Center y=0..11`, `East y=1..11`)!
    # West 5w Warm Wood (`x=2..6, y=1..11`)
    st_trio.append({"part": "nr_gable_cap_wood_5w", "x": 2, "y": 1})
    st_trio.append({"part": "nr_gable_slope_wood_5w", "x": 2, "y": 3})
    st_trio.append({"part": "nr_gable_front_wood_5w", "x": 2, "y": 4})
    _stamp_nr_span(st_trio, x0=2, w=5, y=7, prefix="nr_wall_timber2f", left_party=True, right_party=True, has_ab=True)
    _stamp_nr_span(st_trio, x0=2, w=5, y=9, prefix="nr_band_oak", left_party=True, right_party=True, has_ab=False)
    _stamp_nr_span(st_trio, x0=2, w=5, y=10, prefix="nr_wall_stone1f", left_party=True, right_party=True, has_ab=True)
    # Left 2w Open Barrel Lean-To (`x=0..1, y=7..11`)
    st_trio.append({"part": "lf_leanto_roof_l_2w", "x": 0, "y": 7})
    st_trio.append({"part": "lf_leanto_barrels_l_2w", "x": 0, "y": 10})

    # Center 6w Tall Slate-Blue (`x=7..12, y=0..11`, 1 tile higher ridge!)
    st_trio.append({"part": "nr_gable_cap_slate_6w", "x": 7, "y": 0})
    st_trio.append({"part": "nr_gable_slope_slate_6w", "x": 7, "y": 2})
    st_trio.append({"part": "nr_gable_front_slate_6w", "x": 7, "y": 3})
    _stamp_nr_span(st_trio, x0=7, w=6, y=6, prefix="nr_band_oak", left_party=True, right_party=True, has_ab=False)
    _stamp_nr_span(st_trio, x0=7, w=6, y=7, prefix="nr_wall_plank2f", left_party=True, right_party=True, has_ab=True)
    _stamp_nr_span(st_trio, x0=7, w=6, y=9, prefix="nr_band_oak", left_party=True, right_party=True, has_ab=False)
    _stamp_nr_span(st_trio, x0=7, w=6, y=10, prefix="nr_wall_stone1f", left_party=True, right_party=True, has_ab=True)

    # East 5w Terracotta (`x=13..17, y=1..11`)
    st_trio.append({"part": "nr_gable_cap_terra_5w", "x": 13, "y": 1})
    st_trio.append({"part": "nr_gable_slope_terra_5w", "x": 13, "y": 3})
    st_trio.append({"part": "nr_gable_front_terra_5w", "x": 13, "y": 4})
    _stamp_nr_span(st_trio, x0=13, w=5, y=7, prefix="nr_wall_timber2f", left_party=True, right_party=False, has_ab=True)
    _stamp_nr_span(st_trio, x0=13, w=5, y=9, prefix="nr_band_oak", left_party=True, right_party=False, has_ab=False)
    _stamp_nr_span(st_trio, x0=13, w=5, y=10, prefix="nr_wall_stone1f", left_party=True, right_party=False, has_ab=True)

    # Chimneys across all 3 roofs
    st_trio.append({"part": "nr_chimney_stone_2x2", "x": 5, "y": 1})
    st_trio.append({"part": "nr_chimney_twinpot_2x2", "x": 11, "y": 0})
    st_trio.append({"part": "nr_chimney_stone_2x2", "x": 16, "y": 1})

    # 2F Windows across all 3 rowhouses
    st_trio.append({"part": "tc_win_casement_lit_1w", "x": 3, "y": 7})
    st_trio.append({"part": "tc_win_casement_lit_1w", "x": 5, "y": 7})
    st_trio.append({"part": "tc_win_oriel_bay_2w", "x": 8, "y": 7})
    st_trio.append({"part": "tc_win_flowerbox_lit_2w", "x": 10, "y": 7})
    st_trio.append({"part": "nr_win_mullion_3w", "x": 14, "y": 7})

    # Overhanging entry hoods on `y=9` band
    st_trio.append({"part": "nr_hood_wood_2w", "x": 4, "y": 9})
    st_trio.append({"part": "nr_hood_slate_2w", "x": 8, "y": 9})
    st_trio.append({"part": "nr_hood_terra_2w", "x": 14, "y": 9})

    # 1F Shopfronts: 3 Doors + 3 Shop Windows + 3 Hanging Signs!
    # West Shop (`x=2..6`): Bakery showcase (`2..3`) + Door #1 (`4..5`) + Bakery Sign (`6`)
    st_trio.append({"part": "c02_win_bakery_display_2w", "x": 2, "y": 10})
    st_trio.append({"part": "cavity_arch_2x2", "x": 4, "y": 10})
    st_trio.append({"part": "c02_sign_bakery_1x1", "x": 6, "y": 10})
    # Center Shop (`x=7..12`): Tailor Sign (`7`) + Double Door #2 (`8..9`) + Tailor Display (`10..11`) + Lantern (`12`)
    st_trio.append({"part": "c02_sign_tailor_1x1", "x": 7, "y": 10})
    st_trio.append({"part": "cavity_double_2x2", "x": 8, "y": 10})
    st_trio.append({"part": "c02_win_tailor_display_2w", "x": 10, "y": 10})
    st_trio.append({"part": "addon_lantern_lit", "x": 12, "y": 10})
    # East Shop (`x=13..17`): Book Sign (`13`) + Door #3 (`14..15`) + Awning Shop Window (`16..17`)
    st_trio.append({"part": "c02_sign_bookshop_1x1", "x": 13, "y": 10})
    st_trio.append({"part": "cavity_arch_2x2", "x": 14, "y": 10})
    st_trio.append({"part": "tc_win_shop_awning_2w", "x": 16, "y": 10})

    buildings.append({
        "id": "c02_rowhouse_trio_shops",
        "name": "3색 연립 상가 블록",
        "enName": "Three-Color Rowhouse Shop Block",
        "description": "목재·슬레이트·테라코타 3색 세로박공 연립 상가가 나란히 이어져 빵집·의상점·잡화점 3개의 출입구를 이루는 번화가 상가 블록.",
        "cat": "town",
        "interior": ["shop"],
        "tags": [
            "상점", "가게", "시장", "연립상가", "상점가", "번화가", "빵집", "의상점", "서점", "잡화점",
            "shop", "store", "market", "rowhouse", "shopping_street", "bazaar", "trio",
        ],
        "width": 18,
        "height": 12,
        "stamps": st_trio,
        "doorEvents": [
            {"x": 4, "y": 10, "w": 2, "h": 2, "cavity": "cavity_arch_2x2", "doorClosed": "door_arch_iron_f0", "doorStrip": "door_arch_iron_strip"},
            {"x": 8, "y": 10, "w": 2, "h": 2, "cavity": "cavity_double_2x2", "doorClosed": "door_tavern_double_f0", "doorStrip": "door_tavern_double_strip"},
            {"x": 14, "y": 10, "w": 2, "h": 2, "cavity": "cavity_arch_2x2", "doorClosed": "door_arch_iron_f0", "doorStrip": "door_arch_iron_strip"},
        ],
    })

    # =========================================================================
    # 5. `c02_oriel_general_store` — 오리엘 퇴창 잡화점 (7x9, 1 door -> area=63 medium!)
    #    Classic half-timber 2F general goods store with elevated 4w cross-gable,
    #    twin stone chimneys, prominent projecting 2F Oriel Bay window, 1F awning & crates!
    # =========================================================================
    st_oriel: list[dict[str, Any]] = [
        {
            "macro": "ridge_span", "x": 0, "y": 1, "w": 7,
            "left": "tc_roof_hip_l",
            "mids": ["tc_roof_hip_mA", "tc_roof_hip_mB", "tc_roof_hip_mA"],
            "right": "tc_roof_hip_r",
        },
        {"part": "rd_gable_cap_4x2", "x": 1, "y": 0},
        {"part": "tc_gable_front_4w", "x": 1, "y": 2},
        {"part": "tc_addon_chimney_pair", "x": 5, "y": 0},
        {
            "macro": "wall_span", "x": 0, "y": 4, "w": 7,
            "left": "tc_wall_timber2f_l",
            "mids": ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB"],
            "right": "tc_wall_timber2f_r",
        },
        {"part": "tc_win_oriel_bay_2w", "x": 1, "y": 4},
        {"part": "tc_win_flowerbox_lit_2w", "x": 4, "y": 4},
        {
            "macro": "band_span", "x": 0, "y": 6, "w": 7,
            "left": "tc_band_oak_l", "mids": ["tc_band_oak_m"], "right": "tc_band_oak_r",
        },
        {
            "macro": "wall_span", "x": 0, "y": 7, "w": 7,
            "left": "tc_wall_stone1f_l",
            "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"],
            "right": "tc_wall_stone1f_r",
        },
        {"part": "addon_lantern_lit", "x": 0, "y": 7},
        {"part": "tc_win_shop_awning_2w", "x": 1, "y": 7},
        {"part": "cavity_double_2x2", "x": 3, "y": 7},
        {"part": "c02_sign_grocer_1x1", "x": 5, "y": 7},
        {"part": "c02_addon_goods_crates_2x1", "x": 5, "y": 8},
    ]
    buildings.append({
        "id": "c02_oriel_general_store",
        "name": "오리엘 퇴창 잡화점",
        "enName": "Oriel Bay General Goods Store",
        "description": "돌출된 2층 오리엘 퇴창과 반목조 박공, 줄무늬 상점 차양과 화물 상자가 어우러진 모험가용 만물 잡화점.",
        "cat": "town",
        "interior": ["shop"],
        "tags": [
            "상점", "가게", "시장", "잡화점", "도구점", "만물상", "모험가상점", "아이템샵",
            "shop", "store", "market", "general_store", "item_shop", "sundries", "oriel",
        ],
        "width": 7,
        "height": 9,
        "stamps": st_oriel,
        "doorEvents": [
            {"x": 3, "y": 7, "w": 2, "h": 2, "cavity": "cavity_double_2x2", "doorClosed": "door_tavern_double_f0", "doorStrip": "door_tavern_double_strip"},
        ],
    })

    # =========================================================================
    # 6. `c02_tailor_boutique` — 의상·재봉사 부티크 (6x11, 1 door -> area=66 medium!)
    #    Slender 6w steep slate-blue/teal-accented narrow-gable boutique with dark
    #    plank 2F atelier, Juliette balcony + airing textiles, dress-form showcase & scissors sign!
    # =========================================================================
    st_tailor: list[dict[str, Any]] = [
        {"part": "nr_gable_cap_slate_6w", "x": 0, "y": 0},
        {"part": "nr_gable_slope_slate_6w", "x": 0, "y": 2},
        {"part": "nr_gable_front_slate_6w", "x": 0, "y": 3},
        {"part": "nr_chimney_twinpot_2x2", "x": 4, "y": 0},
    ]
    _stamp_nr_span(st_tailor, x0=0, w=6, y=6, prefix="nr_wall_plank2f", left_party=False, right_party=False, has_ab=True)
    st_tailor.append({"part": "rm_win_juliette_lit_2w", "x": 1, "y": 6})
    st_tailor.append({"part": "tc_win_ajar_laundry_2w", "x": 3, "y": 6})
    _stamp_nr_span(st_tailor, x0=0, w=6, y=8, prefix="nr_band_oak", left_party=False, right_party=False, has_ab=False)
    st_tailor.append({"part": "nr_hood_slate_2w", "x": 3, "y": 8})
    st_tailor.append({
        "macro": "wall_span", "x": 0, "y": 9, "w": 6,
        "left": "bg_wall_slate1f_l",
        "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
        "right": "bg_wall_slate1f_r",
    })
    st_tailor.append({"part": "c02_sign_tailor_1x1", "x": 0, "y": 9})
    st_tailor.append({"part": "c02_win_tailor_display_2w", "x": 1, "y": 9})
    st_tailor.append({"part": "cavity_arch_2x2", "x": 3, "y": 9})
    st_tailor.append({"part": "addon_lantern_lit", "x": 5, "y": 9})

    buildings.append({
        "id": "c02_tailor_boutique",
        "name": "의상·재봉사 부티크",
        "enName": "Tailor & Clothier Boutique",
        "description": "급경사 슬레이트 박공 아래 마네킹·비단 원단 진열창과 은빛 가위 간판이 걸린 고급 의상·방어구 재봉 부티크.",
        "cat": "town",
        "interior": ["shop"],
        "tags": [
            "상점", "가게", "시장", "의상점", "재봉소", "부티크", "포목점", "옷가게", "방어구점",
            "shop", "store", "market", "tailor", "boutique", "clothier", "fashion", "armor",
        ],
        "width": 6,
        "height": 11,
        "stamps": st_tailor,
        "doorEvents": [
            {"x": 3, "y": 9, "w": 2, "h": 2, "cavity": "cavity_arch_2x2", "doorClosed": "door_arch_iron_f0", "doorStrip": "door_arch_iron_strip"},
        ],
    })

    # =========================================================================
    # 7. `c02_jeweler_watchmaker` — 보석·시계 세공점 (10x9, 1 door -> area=90 large!)
    #    Non-colliding 4w Slate & Gold Watchmaker Clock Tower (`cols 0..3`) + recessed
    #    masonry hyphen + full 6w Classical Ivory-Marble Jeweler Hall (`cols 4..9`) with
    #    intact left/right pilasters, centered 4w pediment, aligned ground & showcase!
    # =========================================================================
    st_jeweler: list[dict[str, Any]] = [
        # Recessed Masonry/Slate Hyphen Link (`x=3..4, y=2..8`) with 3/4 east tower cast shadow
        {"part": "c02_tower_hyphen_link_2x7", "x": 3, "y": 2},
        # Right 6w Symmetric Classical Marble & French Mansard Jeweler Hall (`x=4..9, y=1..8`, ground=row 8!)
        {"part": "rm_roof_l", "x": 4, "y": 1},
        {"part": "rm_roof_mA", "x": 6, "y": 1},
        {"part": "rm_roof_mA", "x": 7, "y": 1},
        {"part": "rm_roof_r", "x": 8, "y": 1},
        {"part": "rm_pediment_4w", "x": 5, "y": 2},
        {
            "macro": "wall_span", "x": 4, "y": 4, "w": 6,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mB", "rm_wall_marble2f_mA", "rm_wall_marble2f_mA", "rm_wall_marble2f_mB"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "rs_win_arcane_arch", "x": 6, "y": 4},
        {
            "macro": "band_span", "x": 4, "y": 6, "w": 6,
            "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r",
        },
        {
            "macro": "wall_span", "x": 4, "y": 7, "w": 6,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB", "rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "c02_sign_jeweler_1x1", "x": 4, "y": 7},
        {"part": "c02_win_jeweler_display_2w", "x": 5, "y": 7},
        {"part": "rm_cavity_marble_2x2", "x": 7, "y": 7},
        {"part": "c39_sign_corner_clock_1x2", "x": 9, "y": 7},
        # Left 4w Slate & Gold Watchmaker's Clock Tower (`x=0..3, y=0..8`, aligned ground=row 8!)
        {"part": "c02_tower_watchmaker_base_4x2", "x": 0, "y": 7},
        {"part": "cg_tower_belfry_frieze_4w", "x": 0, "y": 6},
        {"part": "cg_tower_clock_shaft_4w", "x": 0, "y": 4},
        {"part": "cg_tower_slate_clock_top", "x": 0, "y": 0},
    ]
    buildings.append({
        "id": "c02_jeweler_watchmaker",
        "name": "보석·시계 세공점",
        "enName": "Royal Jeweler & Watchmaker",
        "description": "황금 시계탑과 백대리석 박공 파사드, 금장 아치창과 보석 반지 간판이 빛나는 귀금속·시계 세공 공방.",
        "cat": "town",
        "interior": ["shop"],
        "tags": [
            "상점", "가게", "시장", "보석상", "시계방", "세공점", "장신구점", "귀금속", "공방",
            "shop", "store", "market", "jeweler", "watchmaker", "clockmaker", "accessory", "gem",
        ],
        "width": 10,
        "height": 9,
        "stamps": st_jeweler,
        "doorEvents": [
            {"x": 7, "y": 7, "w": 2, "h": 2, "cavity": "rm_cavity_marble_2x2", "doorClosed": "door_arch_iron_f0", "doorStrip": "door_arch_iron_strip"},
        ],
    })

    # =========================================================================
    # 8. `c02_old_bookshop` — 고서적·지도 상점 (7x9, 1 door -> area=63 medium!)
    #    Mossy cobble & warm stucco scholar-street bookshop with climbing ivy,
    #    pointed attic dormer, leaded glass, open-tome sign & grimoire/map display!
    # =========================================================================
    st_book: list[dict[str, Any]] = [
        {"part": "mc_chimney_1x2", "x": 1, "y": 0},
        {
            "macro": "ridge_span", "x": 0, "y": 1, "w": 7,
            "left": "mc_roof_l",
            "mids": ["mc_roof_mB", "mc_roof_mA", "mc_roof_mB"],
            "right": "mc_roof_r",
        },
        {"part": "lf_dormer_pointed_2w", "x": 3, "y": 1},
        {
            "macro": "wall_span", "x": 0, "y": 4, "w": 7,
            "left": "mc_wall_stucco2f_l",
            "mids": ["mc_wall_stucco2f_mB", "mc_wall_stucco2f_mA"],
            "right": "mc_wall_stucco2f_r",
        },
        {"part": "mc_win_ivy_lit_2w", "x": 1, "y": 4},
        {"part": "mc_addon_ivy_wall_1x2", "x": 3, "y": 4},
        {"part": "tc_win_leaded_tavern_2w", "x": 4, "y": 4},
        {
            "macro": "band_span", "x": 0, "y": 6, "w": 7,
            "left": "mc_band_l", "mids": ["mc_band_m"], "right": "mc_band_r",
        },
        {
            "macro": "wall_span", "x": 0, "y": 7, "w": 7,
            "left": "mc_wall_field1f_l",
            "mids": ["mc_wall_field1f_mB", "mc_wall_field1f_mA"],
            "right": "mc_wall_field1f_r",
        },
        {"part": "mc_addon_ivy_wall_1x2", "x": 0, "y": 7},
        {"part": "c02_win_book_display_2w", "x": 1, "y": 7},
        {"part": "c02_sign_bookshop_1x1", "x": 3, "y": 7},
        {"part": "cavity_arch_2x2", "x": 4, "y": 7},
        {"part": "addon_lantern_lit", "x": 6, "y": 7},
    ]
    buildings.append({
        "id": "c02_old_bookshop",
        "name": "고서적·지도 상점",
        "enName": "Antiquarian Book & Map Shop",
        "description": "이끼 낀 자연석과 덩굴 외벽에 고서적·양피지 지도 진열창과 펼친 책 간판이 달린 학자 거리의 서점.",
        "cat": "town",
        "interior": ["shop"],
        "tags": [
            "상점", "가게", "시장", "서점", "책방", "고서점", "지도상점", "마법서점", "스크롤상점",
            "shop", "store", "market", "bookshop", "bookstore", "cartographer", "scroll", "tome",
        ],
        "width": 7,
        "height": 9,
        "stamps": st_book,
        "doorEvents": [
            {"x": 4, "y": 7, "w": 2, "h": 2, "cavity": "cavity_arch_2x2", "doorClosed": "door_arch_iron_f0", "doorStrip": "door_arch_iron_strip"},
        ],
    })

    # =========================================================================
    # 9. `c02_arcade_market_hall` — 아케이드 중앙 시장홀 (16x10, 1 double door -> xlarge!)
    #    Grand 16w civic market hall with open ground-floor market colonnade arcades
    #    (`tc_arcade_market_bayA` & `bayB`), twin dormers, guild banners, central
    #    belfry cupola (`tc_crown_belfry_cupola`) & forward-stepping double entrance!
    # =========================================================================
    st_market: list[dict[str, Any]] = [
        # 16w Main Hip Roof (`y=1..3`) + Twin Terracotta Dormers
        {
            "macro": "ridge_span", "x": 0, "y": 1, "w": 16,
            "left": "tc_roof_hip_l",
            "mids": ["tc_roof_hip_mA", "tc_roof_hip_mB"],
            "right": "tc_roof_hip_r",
        },
        {"part": "ci_dormer_terracotta_2x2", "x": 2, "y": 1},
        {"part": "ci_dormer_terracotta_2x2", "x": 12, "y": 1},

        # 2F Plaster & Guild-Arch Merchant Gallery (`y=4..5`) + Banners
        {
            "macro": "wall_span", "x": 0, "y": 4, "w": 16,
            "left": "tc2_wall_plaster2f_l",
            "mids": ["tc2_wall_plaster2f_mA", "tc2_wall_plaster2f_mB"],
            "right": "tc2_wall_plaster2f_r",
        },
        {"part": "tc2_win_guild_arch_2w", "x": 1, "y": 4},
        {"part": "tc2_win_guild_arch_2w", "x": 3, "y": 4},
        {"part": "tc2_banner_guild_1x2", "x": 5, "y": 4},
        {"part": "tc2_banner_crest_alt_1x2", "x": 10, "y": 4},
        {"part": "tc2_win_guild_arch_2w", "x": 11, "y": 4},
        {"part": "tc2_win_guild_arch_2w", "x": 13, "y": 4},

        # Oak Cornice Band (`y=6`) + 1F Open Market Arcade Colonnades (`y=7..8`)
        {
            "macro": "band_span", "x": 0, "y": 6, "w": 16,
            "left": "tc_band_oak_l", "mids": ["tc_band_oak_m"], "right": "tc_band_oak_r",
        },
        {
            "macro": "wall_span", "x": 0, "y": 7, "w": 16,
            "left": "tc_wall_stone1f_l",
            "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"],
            "right": "tc_wall_stone1f_r",
        },
        {"part": "tc_arcade_market_bayA", "x": 1, "y": 7},
        {"part": "tc_arcade_market_bayB", "x": 11, "y": 7},

        # Central 4w Forward-Stepping Market Hall Pavilion (`x=6..9, y=0..9`, +1 tile south!)
        {
            "macro": "gable_wing", "x": 6, "y": 2,
            "valley": "tc_gable_valley_4w", "slope": "tc_gable_slope_4w", "slopeRows": 0, "front": "tc_gable_front_4w",
        },
        {"part": "tc_crown_belfry_cupola", "x": 6, "y": 0},
        {
            "macro": "wall_span", "x": 6, "y": 6, "w": 4,
            "left": "tc2_wall_plaster2f_l",
            "mids": ["tc2_wall_plaster2f_mA", "tc2_wall_plaster2f_mB"],
            "right": "tc2_wall_plaster2f_r",
        },
        {"part": "tc2_win_guild_flower_2w", "x": 7, "y": 6},
        {
            "macro": "wall_span", "x": 6, "y": 8, "w": 4,
            "left": "tc_wall_stone1f_l",
            "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"],
            "right": "tc_wall_stone1f_r",
        },
        {"part": "c02_sign_grocer_1x1", "x": 6, "y": 8},
        {"part": "cavity_double_2x2", "x": 7, "y": 8},
        {"part": "c02_sign_bakery_1x1", "x": 9, "y": 8},
    ]
    buildings.append({
        "id": "c02_arcade_market_hall",
        "name": "아케이드 중앙 시장홀",
        "enName": "Grand Arcade Market Hall",
        "description": "종탑 큐폴라와 박공 지붕창 아래 과일·빵·화물 아케이드 회랑이 양옆으로 펼쳐진 도시 중앙 대시장홀.",
        "cat": "town",
        "interior": ["shop"],
        "tags": [
            "상점", "가게", "시장", "중앙시장", "대시장", "시장홀", "아케이드", "교역소", "경매장",
            "shop", "store", "market", "market_hall", "arcade", "bazaar", "emporium", "exchange",
        ],
        "width": 16,
        "height": 10,
        "stamps": st_market,
        "doorEvents": [
            {"x": 7, "y": 8, "w": 2, "h": 2, "cavity": "cavity_double_2x2", "doorClosed": "door_tavern_double_f0", "doorStrip": "door_tavern_double_strip"},
        ],
    })

    # =========================================================================
    # 10. `c02_cheese_corner_shop` — 치즈·식료품 코너숍 (13x9, 2 doors -> area=58.5 medium!)
    #     L-stepped shingle corner delicatessen with left open oak-barrel shed,
    #     forward steep 6w corner gable + grocer cheese sign + crates, and recessed
    #     right 5w L-wing with striped side shop awning & side delivery door!
    # =========================================================================
    st_corner: list[dict[str, Any]] = [
        # Recessed Right 5w L-Wing (`x=8..12, y=2..7`, ground=row 7) with Side Awning!
        {"part": "lf_annex_roof_join_l", "x": 8, "y": 2},
        {"part": "lf_roof_shingle_mA", "x": 10, "y": 2},
        {"part": "lf_roof_shingle_r", "x": 11, "y": 2},
        {"part": "lf_wall_frieze_mA", "x": 8, "y": 5},
        {"part": "lf_wall_frieze_mB", "x": 9, "y": 5},
        {"part": "lf_wall_frieze_mA", "x": 10, "y": 5},
        {"part": "lf_wall_frieze_mB", "x": 11, "y": 5},
        {"part": "lf_wall_frieze_r", "x": 12, "y": 5},
        {"part": "lf_wall_plaster1f_mA", "x": 8, "y": 6},
        {"part": "lf_wall_plaster1f_mB", "x": 9, "y": 6},
        {"part": "lf_wall_plaster1f_mA", "x": 10, "y": 6},
        {"part": "lf_wall_plaster1f_mB", "x": 11, "y": 6},
        {"part": "lf_wall_plaster1f_r", "x": 12, "y": 6},
        {"part": "lf_ao_wing_seam_1x3", "x": 8, "y": 5},
        {"part": "tc_win_shop_awning_2w", "x": 9, "y": 6},
        {"part": "cavity_single_1x2", "x": 11, "y": 6},

        # Forward Center 6w Steep Corner Gable (`x=2..7, y=0..8`, +1 tile south to row 8!)
        {"part": "lf_gable_ridge_6w", "x": 2, "y": 0},
        {"part": "lf_chimney_stone_2x2", "x": 3, "y": 0},
        {"part": "lf_gable_tympanum_6w", "x": 2, "y": 3},
        {"part": "lf_gable_junc_r_1x1", "x": 7, "y": 5},
        {"part": "lf_win_attic_oculus_2w", "x": 4, "y": 3},
        {"part": "lf_wall_junc_frieze_l", "x": 2, "y": 6},
        {"part": "lf_wall_frieze_mA", "x": 3, "y": 6},
        {"part": "lf_wall_frieze_mB", "x": 4, "y": 6},
        {"part": "lf_wall_frieze_mA", "x": 5, "y": 6},
        {"part": "lf_wall_frieze_mB", "x": 6, "y": 6},
        {"part": "lf_wall_junc_frieze_r", "x": 7, "y": 6},
        {"part": "lf_wall_junc_plaster1f_l", "x": 2, "y": 7},
        {"part": "lf_wall_plaster1f_mB", "x": 3, "y": 7},
        {"part": "lf_wall_plaster1f_mA", "x": 4, "y": 7},
        {"part": "lf_wall_plaster1f_mB", "x": 5, "y": 7},
        {"part": "lf_wall_plaster1f_mA", "x": 6, "y": 7},
        {"part": "lf_wall_step_plaster1f_r", "x": 7, "y": 7},

        # Left 2w Open Timber Cheese & Wine Barrel Shed (`x=0..1, y=4..8`, flush against `x=2`!)
        {"part": "lf_leanto_roof_l_2w", "x": 0, "y": 4},
        {"part": "lf_leanto_barrels_l_2w", "x": 0, "y": 7},

        # Corner Delicatessen Shopfront (`x=2..7, y=6..8`)
        {"part": "addon_lantern_lit", "x": 2, "y": 7},
        {"part": "cavity_double_2x2", "x": 3, "y": 7},
        {"part": "c02_sign_grocer_1x1", "x": 5, "y": 7},
        {"part": "lf_win_hood_flower_2w", "x": 6, "y": 6},
        {"part": "c02_addon_goods_crates_2x1", "x": 5, "y": 8},
    ]
    buildings.append({
        "id": "c02_cheese_corner_shop",
        "name": "치즈·식료품 코너숍",
        "enName": "Corner Cheese & Delicatessen",
        "description": "숙성 오크통 처마 창고와 측면 줄무늬 차양, 황금 치즈 간판이 달린 L자 단차 모퉁이 식료품·치즈 전문점.",
        "cat": "town",
        "interior": ["shop"],
        "tags": [
            "상점", "가게", "시장", "치즈가게", "식료품점", "델리카트슨", "정육점", "주류상", "코너숍",
            "shop", "store", "market", "deli", "cheese", "grocer", "provisions", "corner_shop",
        ],
        "width": 13,
        "height": 9,
        "stamps": st_corner,
        "doorEvents": [
            {"x": 3, "y": 7, "w": 2, "h": 2, "cavity": "cavity_double_2x2", "doorClosed": "door_tavern_double_f0", "doorStrip": "door_tavern_double_strip"},
            {"x": 11, "y": 6, "w": 1, "h": 2, "cavity": "cavity_single_1x2", "doorClosed": "door_oak_single_f0", "doorStrip": "door_oak_single_strip"},
        ],
    })

    return buildings


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    PARTS_DIR.mkdir(parents=True, exist_ok=True)

    saved_parts = author_c02_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])
    buildings = build_10_shop_buildings()

    doc = emit_pack_outputs(
        PACK_SLUG,
        PACK_TITLE,
        OUT_DIR,
        buildings,
        lib,
        featured_gif_index=0,
    )
    tiers = {b["id"]: b["tier"] for b in doc["buildings"]}
    print(
        f"[{PACK_SLUG}] OK: newParts={len(saved_parts)}, types={doc['typesCount']}, "
        f"unique2LayerTiles={doc['unique2LayerTiles']}, pv={doc['pvErrors']}, "
        f"overlap={doc['overlapErrors']}\n  tiers={tiers}"
    )


if __name__ == "__main__":
    main()
