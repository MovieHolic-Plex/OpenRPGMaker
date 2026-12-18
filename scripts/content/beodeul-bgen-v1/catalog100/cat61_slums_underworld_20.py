#!/usr/bin/env python3
"""Category 61 (`cat61_slums_underworld_20` — 뒷골목 판자촌·전당포·밀수단·암흑가 소굴 20종) Builder.

Built strictly to the `building-gen-v2` 2-Layer Modular Architecture & Spatial Depth Laws (`SD1`–`SD5`)
and Mandatory Anti-Prosecutor Zero-Defect Rules:
- Part A: Authors 6 brand-new razor-crisp gritty lower-ward signature parts (`c61_*`) on the 16px grid,
  strictly locked to `beodeul-city.json` (`pv=0`, `av=0`, `#000000=0px`):
    1. `c61_slab_corrugated_tin_1x1` (`1x1` opaque galvanized & rust-streaked corrugated sheet-tin roof slab)
    2. `c61_addon_tin_canopy_3x2` (`3x2` corrugated sheet-tin lean-to canopy sheltering street counter & crate)
    3. `c61_crown_shack_dormer_2x2` (`2x2` makeshift wooden rooftop lookout shack dormer with tin roof)
    4. `c61_win_barred_counter_2w` (`2x2` wrought-iron barred black-market deal window with vial & coins)
    5. `c61_addon_drying_rags_3x1` (`3x1` hanging back-alley drying-rags clothesline with 5 patched garments)
    6. `c61_addon_brazier_scrap_2x2` (`2x2` glowing perforated rusted oil-drum fire brazier & scrap pile)
- Part B: Assembles EXACTLY 20 genuinely diverse lower-ward slums, crowded tenements, pawnshops,
  black-market dens, canal squats, and underworld compounds (`4×6` to `14×11`, spanning `small`,
  `medium`, `large`, and `xlarge` kit tiers) with `>=16px` 3/4 roof decks (`deck_rows >= 2`),
  zero overhanging roofs, zero floating ladders/doors, `C_NO_OPENING_OVERLAP == 0`, and `pixelDiff == 0`.
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO_ROOT / "harness/building-gen"))

from building_gen.catalog100_lib import (  # noqa: E402
    UnifiedPartLibrary,
    emit_pack_outputs,
    pal_color,
    save_verified_part,
)
from building_gen.combinator import LayeredTileAtlas  # noqa: E402

OUT_DIR = REPO_ROOT / "tiledata/beodeul-city/bgen-v1/catalog100/cat61_slums_underworld_20"
PARTS_DIR = OUT_DIR / "parts"

CANONICAL_INTERIORS = frozenset({
    "house",
    "shop",
    "tavern",
    "inn",
    "warehouse",
    "storeroom",
    "workshop",
    "cellar",
})

# =============================================================================
# Locked 91-Color Beodeul City Palette Tokens (`beodeul-city.json`, zero #000000)
# =============================================================================

# Deep Iron / Soot / Galvanized Tin / Slate Greys
I0 = pal_color("#262729")
I1 = pal_color("#37383c")
I2 = pal_color("#4b4b52")
I3 = pal_color("#595b58")
I4 = pal_color("#777579")
I5 = pal_color("#797a84")
I6 = pal_color("#929391")
I7 = pal_color("#a8aaa7")
I8 = pal_color("#c4c6c3")
S_TAUPE = pal_color("#8d8c84")
S_LIME = pal_color("#d9d2be")
S_CREAM = pal_color("#dee0dd")
S_WHITE = pal_color("#f7fdff")

# Weathered Plaster / Burlap / Rag Cloth Neutrals
P_DK0 = pal_color("#867972")
P_DK1 = pal_color("#9a8c81")
P_MD0 = pal_color("#ad9d94")
P_SHD = pal_color("#bcaaa0")
P_BASE = pal_color("#c8b5a8")
P_LT0 = pal_color("#e5d4c3")
P_LT1 = pal_color("#ebd5c5")
P_SUN = pal_color("#f4ddcc")

# Seasoned Shanty Timber / Driftwood / Rust-Ochre Ramp
W0 = pal_color("#22150c")
W1 = pal_color("#312210")
W2 = pal_color("#452a17")
W3 = pal_color("#573921")
W4 = pal_color("#653f23")
W5 = pal_color("#744c2a")
W6 = pal_color("#885a26")
T_MD0 = pal_color("#9b5d2b")
T_CLAY = pal_color("#b85530")
T_OCHRE = pal_color("#ae6930")
T_HI0 = pal_color("#ba7033")
T_HI1 = pal_color("#c87937")
T_SUN = pal_color("#c69250")

# Oxidized Rust / Ember Crimson / Rag Red
R_OUT = pal_color("#341826")
R_DK = pal_color("#6b2c2b")
R_BRICK0 = pal_color("#793130")
R_BRICK1 = pal_color("#8a3837")
R_CRIMSON = pal_color("#a40100")

# Firelight / Brass Coin / Lantern Gold
G_GOLD = pal_color("#fbc10d")
G_SOFT = pal_color("#f0df97")

# Faded Teal / Night Interior / Vial Green Accents
TL_DK = pal_color("#374243")
TL_SLATE = pal_color("#5b6667")
TL_HI = pal_color("#3fa2ae")
B_NIGHT = pal_color("#071528")
B_DEEP = pal_color("#201e45")
B_SLATE = pal_color("#212d42")
B_PERI = pal_color("#524cb1")

M0 = pal_color("#3f723e")
M1 = pal_color("#618c3b")
M2 = pal_color("#729c44")
M_HI = pal_color("#8bb14e")


class GridCanvas:
    """Deterministic 16px-grid RGBA pixel canvas with strict 2-layer assertions."""

    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.wt = w_tiles
        self.ht = h_tiles
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.arr = np.zeros((self.h, self.w, 4), dtype=np.uint8)

    def px(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.arr[y, x] = col

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def to_opaque_image(self) -> Image.Image:
        assert bool((self.arr[:, :, 3] == 255).all()), "Base slab part must be 100% opaque"
        return Image.fromarray(self.arr, mode="RGBA")

    def to_overlay_image(self) -> Image.Image:
        for ty in range(self.ht):
            for tx in range(self.wt):
                sub = self.arr[ty * 16 : (ty + 1) * 16, tx * 16 : (tx + 1) * 16, 3]
                assert not bool((sub == 255).all()), (
                    f"Overlay sub-cell ({tx},{ty}) is 100% opaque; must keep transparent pixels"
                )
        return Image.fromarray(self.arr, mode="RGBA")


# =============================================================================
# PART A — AUTHOR 6 SIGNATURE `c61_*` LOWER-WARD & UNDERWORLD PARTS
# =============================================================================


def _make_slab_corrugated_tin_1x1() -> Image.Image:
    """`1x1` (`16x16`) Galvanized & rust-weathered corrugated sheet-tin shanty roof slab."""
    cv = GridCanvas(1, 1)

    # Four 4px-wide vertical corrugated metal ribs (`x % 4 == 0: crest`, `1: slope`, `2: trough`, `3: rise`)
    for y in range(16):
        sheet_shift = 0 if y < 8 else 2  # staggered upper/lower tin sheet overlap
        for x in range(16):
            rib = (x + sheet_shift) % 4
            if rib == 0:
                col = I8 if y in (0, 8) else I7
            elif rib == 1:
                col = I5
            elif rib == 2:
                col = I2
            else:
                col = I4
            cv.px(x, y, col)

    # Horizontal overlapping sheet seam across `y=7..8` + bottom sheet shadow `y=15`
    for x in range(16):
        cv.px(x, 7, I1 if (x % 4 == 2) else I2)
        if x % 4 == 0:
            cv.px(x, 8, S_CREAM)  # bright galvanized overlap crest
        cv.px(x, 15, I1 if (x % 2 == 0) else I2)

    # Oxidized orange-brown rust patch on upper-right sheet (`x=9..13, y=2..6`)
    rust_pixels = [
        (10, 2, T_OCHRE), (11, 2, T_MD0),
        (9, 3, T_MD0), (10, 3, T_CLAY), (11, 3, R_BRICK0), (12, 3, W5),
        (10, 4, R_BRICK1), (11, 4, R_DK), (12, 4, T_MD0), (13, 4, W4),
        (11, 5, T_MD0), (12, 5, W5),
        (3, 11, T_MD0), (4, 12, R_BRICK0), (3, 12, W5),
    ]
    for rx, ry, rc in rust_pixels:
        cv.px(rx, ry, rc)

    # Rivet / washer screw heads securing the tin sheets (`S_WHITE` + `I1`)
    for sx, sy in ((2, 1), (10, 1), (4, 9), (12, 9)):
        cv.px(sx, sy, S_WHITE)
        cv.px(sx + 1, sy, I1)

    return cv.to_opaque_image()


def _make_addon_tin_canopy_3x2() -> Image.Image:
    """`3x2` (`48x32`) Corrugated tin lean-to canopy sheltering street stall counter, pot & crate."""
    cv = GridCanvas(3, 2)

    # 1. Heavy timber wall ledger beam (`x=2..45, y=2..3`)
    cv.hline(2, 45, 2, W6)
    cv.hline(2, 45, 3, W1)

    # 2. Slanted 3/4 corrugated galvanized & rusted tin awning (`x=2..45, y=4..14`)
    for y in range(4, 15):
        inset = (14 - y) // 5  # subtle 3/4 forward flare
        xl, xr = 2 + inset, 45 - inset
        for x in range(xl, xr + 1):
            rib = (x - xl) % 4
            if rib == 0:
                col = S_CREAM if y < 7 else I7
            elif rib == 1:
                col = I6 if y < 9 else I5
            elif rib == 2:
                col = I2
            else:
                col = I4
            cv.px(x, y, col)
        cv.px(xl, y, I8)
        cv.px(xr, y, I1)

    # Nailed rust-red scrap tin patch across right-center slope (`x=28..37, y=6..11`)
    cv.rect(28, 6, 37, 11, T_MD0)
    cv.hline(28, 37, 6, T_SUN)
    cv.hline(28, 37, 11, W2)
    for rx in range(29, 37, 2):
        cv.vline(rx, 7, 10, R_BRICK1)
    for nx in (29, 36):
        cv.px(nx, 7, S_WHITE)
        cv.px(nx, 10, S_CREAM)

    # Wavy corrugated front drip edge & dark soffit shadow (`y=14..16`)
    for x in range(2, 46):
        rib = (x - 2) % 4
        cv.px(x, 14, I8 if rib == 0 else (I5 if rib in (1, 3) else I1))
        cv.px(x, 15, I2 if rib == 0 else I0)
        if rib == 2:
            cv.px(x, 16, I0)

    # 3. Left & Right weathered timber posts + knee braces grounded on stone plinths (`y=15..30`)
    for px0, brace_dir in ((3, 1), (43, -1)):
        cv.vline(px0, 15, 28, T_SUN)
        cv.vline(px0 + 1, 15, 28, W2)
        for b in range(1, 4):
            cv.px(px0 + (1 if brace_dir > 0 else 0) + b * brace_dir, 15 + b, W5)
        cv.rect(px0 - 1, 29, px0 + 2, 30, I5)
        cv.px(px0 - 1, 29, I8)
        cv.hline(px0 - 1, px0 + 2, 30, I0)

    # 4. Hanging brass oil lantern under right side of canopy (`x=36..39, y=16..21`)
    cv.vline(37, 16, 17, I2)
    cv.rect(36, 18, 38, 20, G_GOLD)
    cv.px(37, 19, S_WHITE)
    cv.hline(36, 38, 17, I4)
    cv.hline(36, 38, 21, I1)

    # 5. Street-stall timber plank counter (`x=7..28, y=22..29`) with steaming iron kettle & bowls
    cv.hline(7, 29, 30, I0)
    cv.hline(7, 28, 22, P_LT0)
    cv.hline(7, 28, 23, T_SUN)
    cv.rect(8, 24, 27, 29, W4)
    cv.hline(8, 27, 24, W2)
    cv.vline(8, 24, 29, T_OCHRE)
    cv.vline(17, 24, 29, W2)
    cv.vline(27, 24, 29, W1)
    cv.hline(8, 27, 29, W1)

    # Cast-iron broth pot / kettle (`x=10..15, y=18..22`) + delicate steam wisp
    cv.rect(10, 19, 15, 21, I2)
    cv.hline(11, 14, 18, I6)
    cv.px(11, 19, I7)
    cv.px(12, 17, S_CREAM)
    cv.px(13, 16, S_WHITE)
    # Two ceramic bowls (`x=19..21`, `x=23..25`) on counter top
    for bx in (19, 23):
        cv.hline(bx, bx + 2, 20, P_SUN)
        cv.hline(bx, bx + 2, 21, T_CLAY)

    # 6. Grounded salvage crate beside right post (`x=32..40, y=23..29`)
    cv.hline(32, 41, 30, I0)
    cv.rect(32, 23, 40, 29, W5)
    cv.hline(32, 40, 23, T_SUN)
    cv.vline(32, 23, 29, T_OCHRE)
    cv.vline(40, 23, 29, W1)
    cv.hline(32, 40, 26, W2)
    cv.hline(32, 40, 29, W1)

    return cv.to_overlay_image()


def _make_crown_shack_dormer_2x2() -> Image.Image:
    """`2x2` (`32x32`) Makeshift wooden rooftop shack / lookout dormer with 3/4 tin roof."""
    cv = GridCanvas(2, 2)

    # 1. Rooftop 3/4 contact shadow (`x=4..29, y=29`)
    cv.hline(4, 29, 29, I0)
    cv.vline(28, 13, 29, I0)

    # 2. Slanted 3/4 corrugated tin & patched board dormer roof (`x=2..28, y=2..12`, 11px deck!)
    cv.hline(4, 26, 2, I8)
    for y in range(3, 12):
        xl = 3 if y < 6 else 2
        xr = 27 if y < 6 else 28
        for x in range(xl, xr + 1):
            rib = (x - xl) % 4
            if rib == 0:
                col = S_CREAM if y < 5 else I7
            elif rib == 1:
                col = I5
            elif rib == 2:
                col = I2
            else:
                col = I4
            cv.px(x, y, col)
        cv.px(xl, y, I8)
        cv.px(xr, y, I1)

    # Warm weathered wood patch nailed over left roof corner (`x=4..10, y=5..9`)
    cv.rect(4, 5, 10, 9, T_OCHRE)
    cv.hline(4, 10, 5, P_LT0)
    cv.hline(4, 10, 9, W2)
    cv.px(5, 7, I1)
    cv.px(9, 7, I1)

    # Corrugated front eave lip & soffit shadow (`y=12..13`)
    cv.hline(2, 28, 12, I1)
    cv.hline(4, 27, 13, W0)

    # 3. Vertical nailed-plank shack body (`x=4..27, y=14..28`)
    for x in range(4, 28):
        plank_idx = (x - 4) // 3
        if (x - 4) % 3 == 2:
            col = W2
        else:
            col = W5 if plank_idx % 2 == 0 else W4
        cv.vline(x, 14, 28, col)
    cv.vline(4, 14, 28, T_SUN)
    cv.vline(27, 14, 28, W1)
    cv.hline(4, 27, 28, W1)

    # Diagonal timber wind-brace nailed on left wall (`x=5..9, y=18..26`)
    for d in range(5):
        cv.px(5 + d, 25 - d * 2, T_SUN)
        cv.px(6 + d, 25 - d * 2, W2)

    # 4. Iron-barred candlelit lookout peephole window (`x=11..20, y=15..23`)
    cv.rect(10, 15, 21, 24, W2)
    cv.hline(10, 21, 15, T_SUN)
    cv.hline(10, 21, 24, S_LIME)  # weathered stone/wood sill
    cv.hline(11, 21, 25, W0)
    cv.rect(11, 16, 20, 23, T_HI1)
    cv.rect(12, 17, 19, 22, G_GOLD)
    cv.rect(14, 19, 17, 21, G_SOFT)
    cv.px(15, 20, S_WHITE)
    # Iron vertical bars across lookout window
    cv.vline(14, 16, 23, I1)
    cv.vline(17, 16, 23, I1)
    cv.hline(11, 20, 19, I2)

    return cv.to_overlay_image()


def _make_win_barred_counter_2w() -> Image.Image:
    """`2x2` (`32x32`) Iron-barred black-market deal-counter window with vial & coins."""
    cv = GridCanvas(2, 2)

    # 1. Heavy stone/iron security lintel (`x=3..28, y=3..6`)
    cv.rect(3, 3, 28, 5, I4)
    cv.hline(3, 28, 3, I8)
    cv.hline(3, 28, 5, I1)
    cv.hline(4, 27, 6, I0)
    for rx in (5, 15, 26):
        cv.px(rx, 4, S_CREAM)

    # 2. Recessed stone jambs (`x=4..27, y=7..23`) & hooded amber lantern interior
    cv.rect(4, 7, 27, 23, I2)
    cv.vline(4, 7, 23, I6)
    cv.vline(27, 7, 23, I0)

    cv.rect(6, 7, 25, 23, B_NIGHT)
    cv.rect(7, 9, 24, 22, B_DEEP)
    # Warm illicit amber deal-lamp glow in lower center
    cv.rect(9, 12, 22, 22, W5)
    cv.rect(10, 14, 21, 22, T_HI1)
    cv.rect(12, 16, 19, 22, G_GOLD)
    cv.rect(14, 18, 17, 21, G_SOFT)
    cv.px(15, 19, S_WHITE)

    # 3. Wrought-iron security bars (`x=8, 11, 20, 23` full height; `x=14, 17` stop at pass-through slot!)
    for bx in (8, 11, 20, 23):
        cv.vline(bx, 7, 23, I6)
        cv.vline(bx + 1, 7, 23, I1)
    for bx in (14, 17):
        cv.vline(bx, 7, 16, I6)
        cv.vline(bx + 1, 7, 16, I1)
    # Riveted horizontal iron cross-bar (`y=11..12`) & pass-through deal arch (`x=12..19, y=16`)
    cv.hline(6, 25, 11, I5)
    cv.hline(6, 25, 12, I1)
    cv.hline(12, 19, 16, I7)
    cv.hline(12, 19, 17, I1)

    # 4. Projecting black-market stone & oak deal shelf (`x=2..29, y=24..27`) + drop shadow
    cv.hline(2, 29, 24, P_LT0)
    cv.hline(2, 29, 25, T_SUN)
    cv.hline(2, 29, 26, W4)
    cv.hline(2, 29, 27, W1)
    cv.hline(3, 30, 28, I0)

    # Tiny green poison/elixir vial on left ledge (`x=6..8, y=21..24`) & gold coins (`x=21..24`)
    cv.px(7, 21, P_SUN)       # cork stopper
    cv.rect(6, 22, 8, 24, M2)
    cv.px(6, 22, M_HI)
    cv.px(7, 22, S_WHITE)     # glass highlight
    cv.px(8, 24, M0)

    cv.hline(21, 23, 23, G_GOLD)
    cv.px(21, 23, S_WHITE)
    cv.hline(22, 24, 24, T_OCHRE)

    return cv.to_overlay_image()


def _make_addon_drying_rags_3x1() -> Image.Image:
    """`3x1` (`48x16`) Hanging back-alley drying-rags clothesline with 5 patched garments."""
    cv = GridCanvas(3, 1)

    # 1. Forged iron wall cleats (`x=1..3` & `x=44..46`, `y=1..4`)
    for cx in (2, 45):
        cv.vline(cx, 1, 4, I6)
        cv.vline(cx + (1 if cx < 10 else -1), 1, 4, I1)
        cv.px(cx, 1, S_CREAM)

    # 2. Sagging hemp rope (`x=3..44, y=2..4`) + 1px shadow
    for x in range(3, 45):
        ry = 2 if (x < 9 or x > 38) else (3 if (x < 17 or x > 30) else 4)
        cv.px(x, ry, P_LT0)
        cv.px(x, ry + 1, W2)

    # Garment #1 (`x=5..10, y=3..11`): Patched cream undershirt + rust patch
    cv.rect(6, 4, 9, 10, P_LT0)
    cv.vline(5, 4, 7, P_SUN)
    cv.vline(10, 4, 7, P_MD0)
    cv.rect(7, 7, 8, 8, T_CLAY)
    cv.hline(6, 9, 10, P_DK0)
    cv.hline(7, 10, 11, I0)
    cv.px(6, 2, T_SUN)
    cv.px(9, 2, T_SUN)

    # Garment #2 (`x=12..16, y=4..10`): Faded crimson rag kerchief (triangular hang)
    for dy, (xl, xr) in enumerate(((12, 16), (12, 16), (13, 16), (13, 15), (14, 15), (14, 14))):
        cv.hline(xl, xr, 4 + dy, R_BRICK1 if dy < 3 else R_DK)
    cv.vline(12, 4, 5, T_CLAY)
    cv.px(15, 9, I0)
    cv.px(14, 10, I0)
    cv.px(13, 3, T_SUN)

    # Garment #3 (`x=18..24, y=5..13`): Patched slate-teal work trousers (two legs!)
    cv.rect(18, 5, 23, 7, TL_SLATE)
    cv.rect(18, 8, 20, 12, TL_SLATE)
    cv.rect(21, 8, 23, 12, TL_DK)
    cv.vline(18, 5, 12, TL_HI)
    cv.rect(19, 9, 20, 10, P_BASE)  # knee patch
    cv.hline(18, 20, 13, I0)
    cv.hline(21, 23, 13, I0)
    cv.px(19, 4, T_SUN)
    cv.px(22, 4, T_SUN)

    # Garment #4 (`x=26..32, y=5..12`): Weathered ochre burlap apron
    cv.rect(26, 5, 31, 11, T_OCHRE)
    cv.vline(26, 5, 11, T_SUN)
    cv.vline(31, 5, 11, W4)
    cv.rect(28, 8, 30, 9, W6)  # apron pocket
    cv.hline(26, 31, 11, W2)
    cv.hline(27, 32, 12, I0)
    cv.px(27, 4, T_SUN)
    cv.px(30, 4, T_SUN)

    # Garment #5 (`x=34..40, y=3..10`): Striped moss-and-linen wash rag
    for ry in range(4, 10):
        c = M2 if ry in (5, 8) else P_LT1
        cv.hline(34, 39, ry, c)
    cv.vline(34, 4, 9, S_WHITE)
    cv.vline(39, 4, 9, P_DK1)
    cv.hline(35, 40, 10, I0)
    cv.px(35, 3, T_SUN)
    cv.px(38, 2, T_SUN)

    return cv.to_overlay_image()


def _make_addon_brazier_scrap_2x2() -> Image.Image:
    """`2x2` (`32x32`) Glowing perforated rusted oil-drum fire brazier & scrap salvage pile."""
    cv = GridCanvas(2, 2)

    # Ground contact shadow (`x=2..29, y=30`, cleanly grounded at bottom of 2x2 cell!)
    cv.hline(2, 29, 30, I0)
    cv.hline(3, 28, 29, W0)

    # 1. Left (`x=3..14, y=6..29`): Perforated Rusted Iron Oil-Drum Fire Brazier
    # Licking coal flames rising out of the open drum rim (`x=5..12, y=6..14`)
    flame_pixels = [
        (8, 6, R_CRIMSON), (10, 7, T_CLAY),
        (7, 7, T_HI1), (8, 7, G_GOLD), (9, 7, R_CRIMSON),
        (6, 8, T_CLAY), (7, 8, G_GOLD), (8, 8, G_SOFT), (9, 8, G_GOLD), (11, 8, T_HI1),
        (5, 9, R_BRICK1), (6, 9, T_HI1), (7, 9, G_SOFT), (8, 9, S_WHITE), (9, 9, G_SOFT), (10, 9, G_GOLD), (11, 9, R_CRIMSON),
        (5, 10, T_CLAY), (6, 10, G_GOLD), (7, 10, S_WHITE), (8, 10, S_WHITE), (9, 10, G_GOLD), (10, 10, T_HI1), (12, 10, R_BRICK1),
        (4, 11, R_BRICK1), (5, 11, G_GOLD), (6, 11, G_SOFT), (7, 11, G_GOLD), (8, 11, G_SOFT), (9, 11, G_GOLD), (10, 11, T_CLAY), (11, 11, R_DK),
    ]
    for fx, fy, fc in flame_pixels:
        cv.px(fx, fy, fc)
    # Floating tiny ember sparks (`y=3..5`)
    cv.px(7, 4, G_GOLD)
    cv.px(11, 5, T_HI1)

    # Drum rim (`x=3..13, y=12..14`)
    cv.hline(4, 12, 12, T_SUN)
    cv.hline(3, 13, 13, G_GOLD)
    cv.hline(3, 13, 14, I1)

    # Cylindrical rusted iron drum body (`x=3..13, y=15..29`)
    drum_cols = [I4, I6, R_BRICK1, T_MD0, R_BRICK0, W5, R_DK, I3, I2, I1, I0]
    for idx, dx in enumerate(range(3, 14)):
        cv.vline(dx, 15, 29, drum_cols[idx])
    # Rolled drum ribs (`y=19` and `y=24`)
    for ry in (19, 24):
        cv.hline(3, 13, ry, I5)
        cv.hline(3, 13, ry + 1, I1)
        cv.px(4, ry, I8)
        cv.px(7, ry, T_HI0)
    # Glowing air-draft holes punched into the rusted barrel (`G_GOLD` / `S_WHITE`!)
    for hx, hy in ((5, 17), (8, 17), (11, 17), (6, 22), (10, 22), (8, 26)):
        cv.px(hx, hy, S_WHITE if hy == 17 and hx == 8 else G_GOLD)
        cv.px(hx + 1, hy, R_CRIMSON)

    # 2. Right (`x=15..29, y=14..29`): Salvaged Scrap Timber, Iron Wheel Rim & Rag Bundle
    # Diagonal leaned scrap planks (`x=15..22, y=13..28`)
    for step in range(14):
        px_l = 16 + (step // 4)
        py_l = 14 + step
        cv.px(px_l, py_l, P_LT0)
        cv.px(px_l + 1, py_l, T_OCHRE)
        cv.px(px_l + 2, py_l, W3)

    # Rusted iron wagon/gear wheel rim (`x=20..28, y=18..27`)
    for wx in range(21, 28):
        cv.px(wx, 18, I7 if wx < 25 else I4)
        cv.px(wx, 27, I1)
    for wy in range(19, 27):
        cv.px(20, wy, I7)
        cv.px(28, wy, I1)
    # Wheel spokes & hub (`x=24, y=22..23`)
    cv.hline(21, 27, 22, I4)
    cv.vline(24, 19, 26, I4)
    cv.rect(23, 22, 25, 23, R_BRICK0)
    cv.px(24, 22, I8)

    # Tied burlap scrap sack in foreground right (`x=15..23, y=23..29`)
    cv.rect(15, 24, 23, 29, P_BASE)
    cv.hline(16, 22, 23, P_SUN)
    cv.vline(15, 24, 28, P_LT1)
    cv.vline(23, 24, 29, P_DK0)
    cv.hline(16, 22, 26, W4)  # hemp tie cord
    cv.px(18, 22, P_LT0)      # sack knot ears
    cv.px(20, 22, P_SHD)
    cv.hline(15, 23, 29, W1)

    return cv.to_overlay_image()


def author_c61_parts() -> list[Path]:
    """Generate and strictly verify all 6 `c61_*` slums & underworld signature parts."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    authored: list[tuple[str, Image.Image, bool]] = [
        ("c61_slab_corrugated_tin_1x1.png", _make_slab_corrugated_tin_1x1(), True),
        ("c61_addon_tin_canopy_3x2.png", _make_addon_tin_canopy_3x2(), False),
        ("c61_crown_shack_dormer_2x2.png", _make_crown_shack_dormer_2x2(), False),
        ("c61_win_barred_counter_2w.png", _make_win_barred_counter_2w(), False),
        ("c61_addon_drying_rags_3x1.png", _make_addon_drying_rags_3x1(), False),
        ("c61_addon_brazier_scrap_2x2.png", _make_addon_brazier_scrap_2x2(), False),
    ]
    saved: list[Path] = []
    for fname, im, chk_dark in authored:
        saved.append(save_verified_part(im, PARTS_DIR / fname, check_dark0=chk_dark))
    return saved


# =============================================================================
# PART B — ASSEMBLE 20 GENUINELY DISTINCT SLUMS & UNDERWORLD BUILDINGS
# =============================================================================

COMMON_SLUM_TAGS = [
    "버들항",
    "뒷골목",
    "빈민가",
    "판자촌",
    "하층구",
    "암흑가",
    "언더월드",
    "단차",
    "slum",
    "back-alley",
    "underworld",
    "shanty",
    "tenement",
    "lower-ward",
]


def _slum_tags(*extra: str) -> list[str]:
    return list(dict.fromkeys([*COMMON_SLUM_TAGS, *extra]))


def _single_oak_door(x: int, y: int) -> dict[str, Any]:
    return {
        "x": x,
        "y": y,
        "w": 1,
        "h": 2,
        "cavity": "cavity_single_1x2",
        "doorClosed": "door_oak_single_f0",
        "doorStrip": "door_oak_single_strip",
    }


def _weathered_arch_door(x: int, y: int) -> dict[str, Any]:
    return {
        "x": x,
        "y": y,
        "w": 2,
        "h": 2,
        "cavity": "cavity_arch_2x2",
        "doorClosed": "door_arch_weathered_f0",
        "doorStrip": "door_arch_iron_strip",
    }


def _arch_iron_door(x: int, y: int) -> dict[str, Any]:
    return {
        "x": x,
        "y": y,
        "w": 2,
        "h": 2,
        "cavity": "cavity_arch_2x2",
        "doorClosed": "door_arch_iron_f0",
        "doorStrip": "door_arch_iron_strip",
    }


def _double_oak_door(x: int, y: int) -> dict[str, Any]:
    return {
        "x": x,
        "y": y,
        "w": 2,
        "h": 2,
        "cavity": "cavity_double_2x2",
        "doorClosed": "door_tavern_double_f0",
        "doorStrip": "door_tavern_double_strip",
    }


def _flat_parapet_deck(
    x0: int,
    y_north: int,
    w: int,
    deck_rows: int,
    slab_variants: list[str] | tuple[str, ...],
    *,
    terracotta_parapet: bool = False,
    west_parapet: bool = True,
    east_parapet: bool = True,
    south_parapet: bool = True,
    skip_south_cols: set[int] | None = None,
    roof_props: list[dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    """Stamp a stone/terracotta parapet flat-roof volume (`x0..x0+w-1`, `y_north..y_north+deck_rows`).

    Enforces `deck_rows >= 2` so EVERY flat/patched roof shows >=16-24px of crisp 3/4 roof deck!
    """
    assert w >= 3 and deck_rows >= 2, f"Flat roof must have w>=3 and deck_rows>=2 (got {w=}, {deck_rows=})"
    x1 = x0 + w - 1
    y_south = y_north + deck_rows
    skip_s = skip_south_cols or set()
    n_mid = "c13_parapet_terracotta_n" if terracotta_parapet else "rd_parapet_north_m_1x1"
    s_mid = "c13_parapet_terracotta_s" if terracotta_parapet else "rd_parapet_south_m_1x1"

    stamps: list[dict[str, Any]] = [
        {"part": "rd_parapet_north_nw_1x1" if west_parapet else n_mid, "x": x0, "y": y_north},
        *[{"part": n_mid, "x": cx, "y": y_north} for cx in range(x0 + 1, x1)],
        {"part": "rd_parapet_north_ne_1x1" if east_parapet else n_mid, "x": x1, "y": y_north},
    ]

    n_var = len(slab_variants)
    for cy in range(y_north + 1, y_south + 1):
        for cx in range(x0, x1 + 1):
            stamps.append({"part": slab_variants[(cx + cy) % n_var], "x": cx, "y": cy})

    for cy in range(y_north + 1, y_south):
        if west_parapet:
            stamps.append({"part": "rd_parapet_west_1x1", "x": x0, "y": cy})
        if east_parapet:
            stamps.append({"part": "rd_parapet_east_1x1", "x": x1, "y": cy})

    if roof_props:
        stamps.extend(roof_props)

    if south_parapet:
        for cx in range(x0, x1 + 1):
            if cx in skip_s:
                continue
            if cx == x0 and west_parapet:
                sp = "rd_parapet_south_sw_1x1"
            elif cx == x1 and east_parapet:
                sp = "rd_parapet_south_se_1x1"
            else:
                sp = s_mid
            stamps.append({"part": sp, "x": cx, "y": y_south})

    return stamps


def _timber_eave_span(x0: int, y: int, w: int) -> list[dict[str, Any]]:
    return [{"part": "c31_alpine_eave_beam_m", "x": cx, "y": y} for cx in range(x0, x0 + w)]


def _slate_eave_span(x0: int, y: int, w: int, *, right_cap: bool = True) -> list[dict[str, Any]]:
    end_mid = x0 + w - 1 if right_cap else x0 + w
    out = [
        {"part": "c11_slate_eave_mA" if (cx - x0) % 2 == 0 else "c11_slate_eave_mB", "x": cx, "y": y}
        for cx in range(x0, end_mid)
    ]
    if right_cap:
        out.append({"part": "c11_slate_eave_r", "x": x0 + w - 1, "y": y})
    return out


def _courtyard_apron(x0: int, y: int, w: int) -> list[dict[str, Any]]:
    return [
        {"part": "tc2_courtyard_floor_mA" if (cx + y) % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": y}
        for cx in range(x0, x0 + w)
    ]


def build_20_slums_underworld_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    plank_slabs = ("c37_slab_patched_plank_a", "c37_slab_patched_plank_b")
    tin_slabs = ("c61_slab_corrugated_tin_1x1", "c61_slab_corrugated_tin_1x1")
    plank_tin_slabs = ("c37_slab_patched_plank_a", "c61_slab_corrugated_tin_1x1", "c37_slab_patched_plank_b")
    slate_slabs = ("c11_slab_slate_a", "c11_slab_slate_b")
    basalt_moss_slabs = ("c32_slab_mossy_basalt_a", "c21_slab_basalt_flat_b")
    mixed_ruin_plank = (
        "c22_slab_cracked_ruin_a",
        "c37_slab_patched_plank_a",
        "c61_slab_corrugated_tin_1x1",
        "c22_slab_cracked_ruin_b",
    )

    # =========================================================================
    # 01. `c61_tiny_plank_shanty` — 4×6 Tiny Plank Shanty (4x6, small)
    # =========================================================================
    buildings.append({
        "id": "c61_tiny_plank_shanty",
        "name": "뒷골목 단칸 땜질 판자집",
        "enName": "4x6 Tiny Plank Shanty",
        "description": "양철과 유목으로 기운 3/4 판자 평지붕 위로 삐딱한 함석 연통이 솟은 4×6 초소형 단칸 판자집. 깨진 단창 옆에 빗물받이 나무통과 등불이 놓여 있다.",
        "cat": "town",
        "interior": ["house"],
        "tags": _slum_tags(
            "단칸판자집", "초소형판자집", "오두막", "움막", "쪽방", "민가",
            "tiny-shanty", "plank-shanty", "4x6", "hut", "shack", "house",
        ),
        "width": 4,
        "height": 6,
        "stamps": [
            *_flat_parapet_deck(0, 0, 4, 2, plank_slabs),
            {"part": "c37_chimney_stovepipe_1x2", "x": 2, "y": 0},
            {"part": "c11_roof_hatch_1x1", "x": 1, "y": 1},
            *_timber_eave_span(0, 3, 4),
            {
                "macro": "wall_span",
                "x": 0, "y": 4, "w": 4,
                "left": "wt_wall_cobble1f_l",
                "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
                "right": "wt_wall_cobble1f_r",
            },
            {"part": "addon_lantern_lit", "x": 0, "y": 4},
            {"part": "cavity_single_1x2", "x": 1, "y": 4},
            {"part": "win_single_broken", "x": 2, "y": 4},
            {"part": "c01_addon_water_barrel_1x2", "x": 3, "y": 4},
        ],
        "doorEvents": [_single_oak_door(1, 4)],
    })

    # =========================================================================
    # 02. `c61_tin_roof_scrap_hut` — 5×6 Tin-Roof Scrap Hut (5x6, small)
    # =========================================================================
    buildings.append({
        "id": "c61_tin_roof_scrap_hut",
        "name": "골함석 양철지붕 고철 오두막",
        "enName": "5x6 Tin-Roof Scrap Hut",
        "description": "녹슨 골함석 파형 철판을 겹쳐 덮은 평지붕과 테라코타 난간, 어두운 널빤지 외벽으로 지은 5×6 고철 판자집. 짝짝이 덧창과 장작 더미가 빈민가의 생활감을 전한다.",
        "cat": "town",
        "interior": ["house", "storeroom"],
        "tags": _slum_tags(
            "양철지붕", "함석지붕", "고철오두막", "판자집", "빈민오두막", "창고",
            "tin-roof", "scrap-hut", "corrugated-tin", "5x6", "shack", "storeroom",
        ),
        "width": 5,
        "height": 6,
        "stamps": [
            *_flat_parapet_deck(0, 0, 5, 2, tin_slabs, terracotta_parapet=True),
            {"part": "c37_chimney_stovepipe_1x2", "x": 1, "y": 0},
            {"part": "c11_roof_hatch_1x1", "x": 3, "y": 1},
            *_slate_eave_span(0, 3, 5, right_cap=True),
            {
                "macro": "wall_span",
                "x": 0, "y": 4, "w": 5,
                "left": "nr_wall_plank2f_l",
                "mids": ["nr_wall_plank2f_mA", "nr_wall_plank2f_mB"],
                "right": "nr_wall_plank2f_r",
            },
            {"part": "addon_lantern_off", "x": 0, "y": 4},
            {"part": "cavity_single_1x2", "x": 1, "y": 4},
            {"part": "c37_win_mismatched_shutter_2w", "x": 2, "y": 4},
            {"part": "mc_addon_ivy_wall_1x2", "x": 4, "y": 4},
        ],
        "doorEvents": [_single_oak_door(1, 4)],
    })

    # =========================================================================
    # 03. `c61_skinny_stacked_tenement` — 4×10 Skinny Stacked Slum Tenement (4x10, medium)
    # =========================================================================
    buildings.append({
        "id": "c61_skinny_stacked_tenement",
        "name": "협소 3층 적층 쪽방 연립",
        "enName": "4x10 Skinny Stacked Slum Tenement",
        "description": "비좁은 뒷골목 대지 위에 3층 높이로 아슬아슬하게 쌓아 올린 협소 쪽방 연립. 판자·함석 옥상 위로 임시 망루 다락방이 얹혀 있고 층마다 철제 비상계단과 기운 빨랫줄이 걸려 있다.",
        "cat": "town",
        "interior": ["house"],
        "tags": _slum_tags(
            "협소연립", "적층주택", "쪽방촌", "3층빈민가", "옥상다락", "빨랫줄",
            "skinny-tenement", "stacked-tenement", "4x10", "narrow-flat", "fire-escape",
        ),
        "width": 4,
        "height": 10,
        "stamps": [
            *_flat_parapet_deck(
                0, 0, 4, 2, plank_tin_slabs,
                roof_props=[
                    {"part": "c37_chimney_stovepipe_1x2", "x": 0, "y": 0},
                    {"part": "c61_crown_shack_dormer_2x2", "x": 1, "y": 0},
                ],
            ),
            {
                "macro": "wall_span",
                "x": 0, "y": 3, "w": 4,
                "left": "nr_wall_plank2f_l",
                "mids": ["nr_wall_plank2f_mA", "nr_wall_plank2f_mB"],
                "right": "nr_wall_plank2f_r",
            },
            {"part": "c39_win_fire_escape_2w", "x": 1, "y": 3},
            {
                "macro": "band_span",
                "x": 0, "y": 5, "w": 4,
                "left": "nr_band_oak_l",
                "mids": ["nr_band_oak_m"],
                "right": "nr_band_oak_r",
            },
            {"part": "c61_addon_drying_rags_3x1", "x": 0, "y": 5},
            {
                "macro": "wall_span",
                "x": 0, "y": 6, "w": 4,
                "left": "nr_wall_timber2f_l",
                "mids": ["nr_wall_timber2f_mA", "nr_wall_timber2f_mB"],
                "right": "nr_wall_timber2f_r",
            },
            {"part": "c37_win_mismatched_shutter_2w", "x": 1, "y": 6},
            {
                "macro": "wall_span",
                "x": 0, "y": 8, "w": 4,
                "left": "nr_wall_stone1f_l",
                "mids": ["nr_wall_stone1f_mA", "nr_wall_stone1f_mB"],
                "right": "nr_wall_stone1f_r",
            },
            {"part": "addon_lantern_lit", "x": 0, "y": 8},
            {"part": "cavity_single_1x2", "x": 1, "y": 8},
            {"part": "ruin_win_cracked_1w", "x": 2, "y": 8},
        ],
        "doorEvents": [_single_oak_door(1, 8)],
    })

    # =========================================================================
    # 04. `c61_back_alley_pawnshop_fence` — Back-Alley Pawnshop & Fence (8x8, medium)
    # =========================================================================
    buildings.append({
        "id": "c61_back_alley_pawnshop_fence",
        "name": "뒷골목 쇠창살 전당포·장물아비",
        "enName": "Back-Alley Pawnshop & Fence",
        "description": "세 황금 구슬 간판과 쇠창살 암거래 배식창이 달린 우측 5칸 적벽돌 전당포 본점 옆으로, 한 칸 후퇴한 좌측 3칸 장물 금고실과 밀수 나무상자가 맞물린 암시장 전당포.",
        "cat": "town",
        "interior": ["shop", "storeroom"],
        "tags": _slum_tags(
            "전당포", "장물아비", "장물상", "암거래소", "쇠창살창문", "상점",
            "pawnshop", "fence", "pawnbroker", "black-market", "contraband", "shop",
        ),
        "width": 8,
        "height": 8,
        "stamps": [
            # Recessed Left 3w Contraband Vault Wing (`x=0..2, y=1..6`, baseline `y=6`)
            *_flat_parapet_deck(0, 1, 3, 2, slate_slabs, west_parapet=True, east_parapet=False),
            *_slate_eave_span(0, 4, 3, right_cap=False),
            {
                "macro": "wall_span",
                "x": 0, "y": 5, "w": 3,
                "left": "bg_wall_slate1f_l",
                "mids": ["bg_wall_slate1f_mA"],
                "right": "bg_wall_slate1f_mB",
            },
            {"part": "c09_win_prison_bars_1w", "x": 1, "y": 5},
            {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 4},
            {"part": "c37_addon_alley_crates_2x1", "x": 0, "y": 7},

            # Forward Right 5w 2F Brick & Slate Pawnshop (`x=3..7, y=0..7`, baseline `y=7`)
            *_flat_parapet_deck(3, 0, 5, 2, slate_slabs),
            {"part": "c11_roof_skylight_2x1", "x": 4, "y": 1},
            {"part": "c37_chimney_stovepipe_1x2", "x": 6, "y": 0},
            {
                "macro": "wall_span",
                "x": 3, "y": 3, "w": 5,
                "left": "bg_wall_brick2f_l",
                "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
                "right": "bg_wall_brick2f_r",
            },
            {"part": "c37_win_mismatched_shutter_2w", "x": 4, "y": 3},
            {"part": "bg_win_merchant_1w", "x": 6, "y": 3},
            {
                "macro": "band_span",
                "x": 3, "y": 5, "w": 5,
                "left": "bg_band_l",
                "mids": ["bg_band_m"],
                "right": "bg_band_r",
            },
            {
                "macro": "wall_span",
                "x": 3, "y": 6, "w": 5,
                "left": "bg_wall_slate1f_l",
                "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
                "right": "bg_wall_slate1f_r",
            },
            {"part": "c37_sign_pawn_balls_1x1", "x": 3, "y": 6},
            {"part": "cavity_single_1x2", "x": 4, "y": 6},
            {"part": "c61_win_barred_counter_2w", "x": 5, "y": 6},
            {"part": "addon_lantern_lit", "x": 7, "y": 6},
        ],
        "doorEvents": [_single_oak_door(4, 6)],
    })

    # =========================================================================
    # 05. `c61_rag_and_bone_salvage_yard` — Rag-and-Bone Salvage Yard (9x8, large)
    # =========================================================================
    buildings.append({
        "id": "c61_rag_and_bone_salvage_yard",
        "name": "넝마주이 고철·폐품 집하장",
        "enName": "Rag-and-Bone Salvage Yard",
        "description": "나무 너와 앞박공을 얹은 좌측 4칸 폐품 분류 창고와 골함석 차양 작업대·드럼통 모닥불·고철 더미가 놓인 우측 5칸 함석 평지붕 집하장이 결합된 넝마주이 작업장.",
        "cat": "town",
        "interior": ["warehouse", "storeroom"],
        "tags": _slum_tags(
            "넝마주이", "고물상", "고철집하장", "폐품창고", "드럼통화로", "창고",
            "rag-and-bone", "salvage-yard", "scrapyard", "junkyard", "warehouse",
        ),
        "width": 9,
        "height": 8,
        "stamps": [
            # Recessed Right 5w Corrugated-Tin Salvage Shed (`x=4..8, y=1..6`, baseline `y=6`)
            *_flat_parapet_deck(
                4, 1, 5, 2, tin_slabs,
                west_parapet=False, east_parapet=True,
                roof_props=[
                    {"part": "c12_roof_cargo_hoist_2x2", "x": 6, "y": 1},
                ],
            ),
            *_timber_eave_span(4, 4, 5),
            {
                "macro": "wall_span",
                "x": 4, "y": 5, "w": 5,
                "left": "wt_wall_cobble1f_mA",
                "mids": ["wt_wall_cobble1f_mB", "wt_wall_cobble1f_mA"],
                "right": "wt_wall_cobble1f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 3},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 5},
            {"part": "c61_addon_tin_canopy_3x2", "x": 4, "y": 5},
            {"part": "c61_addon_brazier_scrap_2x2", "x": 7, "y": 5},

            # Forward Left 4w Wood-Gable Sorting Barn (`x=0..3, y=0..7`, baseline `y=7`)
            {"part": "nr_gable_cap_wood_4w", "x": 0, "y": 0},
            {"part": "nr_gable_front_wood_4w", "x": 0, "y": 2},
            {
                "macro": "band_span",
                "x": 0, "y": 5, "w": 4,
                "left": "wt_band_l",
                "mids": ["wt_band_m"],
                "right": "wt_band_r",
            },
            {
                "macro": "wall_span",
                "x": 0, "y": 6, "w": 4,
                "left": "wt_wall_cobble1f_l",
                "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
                "right": "wt_wall_cobble1f_r",
            },
            {"part": "addon_lantern_lit", "x": 0, "y": 6},
            {"part": "cavity_double_2x2", "x": 1, "y": 6},
            {"part": "c16_sign_gear_1x1", "x": 3, "y": 6},
        ],
        "doorEvents": [_double_oak_door(1, 6)],
    })

    # =========================================================================
    # 06. `c61_broken_keg_dive_tavern` — "Broken Keg" Dive Tavern (9x8, large)
    # =========================================================================
    buildings.append({
        "id": "c61_broken_keg_dive_tavern",
        "name": "하층구 선술집 〈부서진 술통〉",
        "enName": '"Broken Keg" Dive Tavern',
        "description": "낡은 판자 지붕 위로 망루 다락창이 솟은 6칸 목조 선술집 본채와 밀주 지하창고 해치가 딸린 3칸 뒷방 별채로 이루어진 뒷골목 주점 〈부서진 술통〉.",
        "cat": "town",
        "interior": ["tavern", "cellar"],
        "tags": _slum_tags(
            "부서진술통", "선술집", "하층구주점", "밀주집", "막걸리집", "주점",
            "broken-keg", "dive-tavern", "tavern", "speakeasy", "boozecan", "cellar",
        ),
        "width": 9,
        "height": 8,
        "stamps": [
            # Recessed Right 3w Moonshine Cellar Wing (`x=6..8, y=1..6`, baseline `y=6`)
            *_flat_parapet_deck(6, 1, 3, 2, plank_slabs, west_parapet=False, east_parapet=True),
            {"part": "c37_chimney_stovepipe_1x2", "x": 7, "y": 0},
            *_timber_eave_span(6, 4, 3),
            {
                "macro": "wall_span",
                "x": 6, "y": 5, "w": 3,
                "left": "wt_wall_cobble1f_mA",
                "mids": ["wt_wall_cobble1f_mB"],
                "right": "wt_wall_cobble1f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 3},
            {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 5},
            {"part": "mc_win_cellar_grate_1w", "x": 7, "y": 5},
            {"part": "c37_addon_cellar_hatch_2x1", "x": 6, "y": 7},

            # Forward Left 6w Pitched-Timber Dive Pub (`x=0..5, y=0..7`, baseline `y=7`)
            {"part": "wt_roof_l", "x": 0, "y": 0},
            {"part": "wt_roof_mA", "x": 2, "y": 0},
            {"part": "wt_roof_mB", "x": 3, "y": 0},
            {"part": "wt_roof_r", "x": 4, "y": 0},
            {"part": "wt_chimney_stone_2x2", "x": 1, "y": 0},
            {"part": "c61_crown_shack_dormer_2x2", "x": 3, "y": 0},
            {
                "macro": "wall_span",
                "x": 0, "y": 3, "w": 6,
                "left": "wt_wall_clap2f_l",
                "mids": ["wt_wall_clap2f_mA", "wt_wall_clap2f_mB"],
                "right": "wt_wall_clap2f_r",
            },
            {"part": "tc_win_leaded_tavern_2w", "x": 1, "y": 3},
            {"part": "c37_win_mismatched_shutter_2w", "x": 3, "y": 3},
            {
                "macro": "band_span",
                "x": 0, "y": 5, "w": 6,
                "left": "wt_band_l",
                "mids": ["wt_band_m"],
                "right": "wt_band_r",
            },
            {
                "macro": "wall_span",
                "x": 0, "y": 6, "w": 6,
                "left": "wt_wall_cobble1f_l",
                "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
                "right": "wt_wall_cobble1f_r",
            },
            {"part": "c03_sign_mug_1x1", "x": 0, "y": 6},
            {"part": "c03_win_warm_hearth_2w", "x": 1, "y": 6},
            {"part": "cavity_double_2x2", "x": 3, "y": 6},
            {"part": "c03_sign_wine_cask_1x1", "x": 5, "y": 6},
        ],
        "doorEvents": [_double_oak_door(3, 6)],
    })

    # =========================================================================
    # 07. `c61_double_door_tenement_block` — Double-Door Tenement Block (10x9, medium, 2 doors)
    # =========================================================================
    buildings.append({
        "id": "c61_double_door_tenement_block",
        "name": "쌍문 과밀 빈민 다세대 블록",
        "enName": "Double-Door Tenement Block",
        "description": "철제 비상계단과 기운 빨랫줄이 걸린 좌측 5칸 3층 판자 연립과 한 칸 북쪽으로 물러선 우측 5칸 목골 연립이 나란히 붙어 두 개의 출입문을 내어준 과밀 빈민 연립 블록.",
        "cat": "town",
        "interior": ["house"],
        "tags": _slum_tags(
            "쌍문연립", "다세대블록", "빈민연립", "공동주택", "투도어", "장옥",
            "double-door", "tenement-block", "two-door", "row-tenement", "slum-block",
        ),
        "width": 10,
        "height": 9,
        "stamps": [
            # Recessed Right 5w Unit B (`x=5..9, y=1..7`, baseline `y=7` + cobble stoop `y=8`)
            *_flat_parapet_deck(
                5, 1, 5, 2, plank_slabs,
                west_parapet=False, east_parapet=True,
                roof_props=[
                    {"part": "c13_roof_water_tank_1x2", "x": 6, "y": 1},
                    {"part": "c37_chimney_stovepipe_1x2", "x": 8, "y": 1},
                ],
            ),
            {
                "macro": "wall_span",
                "x": 5, "y": 4, "w": 5,
                "left": "nr_wall_timber2f_mA",
                "mids": ["nr_wall_timber2f_mB", "nr_wall_timber2f_mA"],
                "right": "nr_wall_timber2f_r",
            },
            {"part": "c37_win_mismatched_shutter_2w", "x": 6, "y": 4},
            {"part": "win_single_broken", "x": 8, "y": 4},
            {
                "macro": "wall_span",
                "x": 5, "y": 6, "w": 5,
                "left": "nr_wall_stone1f_mA",
                "mids": ["nr_wall_stone1f_mB", "nr_wall_stone1f_mA"],
                "right": "nr_wall_stone1f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 2},
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 4},
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 6},
            {"part": "cavity_single_1x2", "x": 6, "y": 6},
            {"part": "tc_win_casement_lit_2w", "x": 7, "y": 6},
            *_courtyard_apron(5, 8, 5),
            {"part": "c30_addon_wash_tubs_2x1", "x": 8, "y": 8},

            # Forward Left 5w 3F Unit A (`x=0..4, y=0..8`, baseline `y=8`)
            *_flat_parapet_deck(
                0, 0, 5, 2, plank_tin_slabs,
                roof_props=[
                    {"part": "c37_roof_pigeon_wire_2x1", "x": 1, "y": 1},
                    {"part": "c37_chimney_stovepipe_1x2", "x": 3, "y": 0},
                ],
            ),
            {
                "macro": "wall_span",
                "x": 0, "y": 3, "w": 5,
                "left": "nr_wall_plank2f_l",
                "mids": ["nr_wall_plank2f_mA", "nr_wall_plank2f_mB"],
                "right": "nr_wall_plank2f_r",
            },
            {"part": "c39_win_fire_escape_2w", "x": 1, "y": 3},
            {"part": "tc_win_casement_lit_1w", "x": 3, "y": 3},
            {
                "macro": "wall_span",
                "x": 0, "y": 5, "w": 5,
                "left": "nr_wall_timber2f_l",
                "mids": ["nr_wall_timber2f_mA", "nr_wall_timber2f_mB"],
                "right": "nr_wall_timber2f_r",
            },
            {"part": "tc_win_ajar_laundry_2w", "x": 1, "y": 5},
            {"part": "win_single_dark", "x": 3, "y": 5},
            {
                "macro": "wall_span",
                "x": 0, "y": 7, "w": 5,
                "left": "nr_wall_stone1f_l",
                "mids": ["nr_wall_stone1f_mA", "nr_wall_stone1f_mB"],
                "right": "nr_wall_stone1f_r",
            },
            {"part": "addon_lantern_lit", "x": 0, "y": 7},
            {"part": "cavity_single_1x2", "x": 1, "y": 7},
            {"part": "c37_win_mismatched_shutter_2w", "x": 2, "y": 7},
        ],
        "doorEvents": [
            _single_oak_door(1, 7),
            _single_oak_door(6, 6),
        ],
    })

    # =========================================================================
    # 08. `c61_cobbler_tinker_alcove` — Cramped Cobbler & Tinker Alcove (7x7, medium)
    # =========================================================================
    buildings.append({
        "id": "c61_cobbler_tinker_alcove",
        "name": "구두수선·땜장이 비좁은 감실 공방",
        "enName": "Cramped Cobbler & Tinker Alcove",
        "description": "너와 경사지붕을 얹은 좌측 4칸 영세 수선 점포 옆 오목한 3칸 골목 감실에 기운 천막 차양을 치고 숫돌 바퀴와 구두 골 작업대를 차린 땜장이·구두수선 공방.",
        "cat": "town",
        "interior": ["workshop", "shop"],
        "tags": _slum_tags(
            "구두수선", "땜장이", "칼갈이", "감실공방", "수선집", "공방",
            "cobbler", "tinker", "knife-grinder", "alcove", "workshop", "shop",
        ),
        "width": 7,
        "height": 7,
        "stamps": [
            # Recessed Right 3w Grinder & Tinker Work Alcove (`x=4..6, y=1..5`, baseline `y=5` + cobble `y=6`)
            *_flat_parapet_deck(4, 1, 3, 2, plank_slabs, west_parapet=False, east_parapet=True),
            {
                "macro": "wall_span",
                "x": 4, "y": 4, "w": 3,
                "left": "ci_wall_plaster1f_mA",
                "mids": ["ci_wall_plaster1f_mB"],
                "right": "ci_wall_plaster1f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 2},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 4},
            {"part": "c37_addon_tattered_canopy_3x2", "x": 4, "y": 4},
            *_courtyard_apron(4, 6, 3),

            # Forward Left 4w Pitched-Shingle Cobbler Shop (`x=0..3, y=0..6`, baseline `y=6`)
            {"part": "lf_roof_shingle_l", "x": 0, "y": 0},
            {"part": "lf_roof_shingle_r", "x": 2, "y": 0},
            {"part": "c37_chimney_stovepipe_1x2", "x": 1, "y": 0},
            {
                "macro": "wall_span",
                "x": 0, "y": 3, "w": 4,
                "left": "ci_wall_plaster2f_l",
                "mids": ["ci_wall_plaster2f_mA", "ci_wall_plaster2f_mB"],
                "right": "ci_wall_plaster2f_r",
            },
            {"part": "c37_win_mismatched_shutter_2w", "x": 1, "y": 3},
            {
                "macro": "wall_span",
                "x": 0, "y": 5, "w": 4,
                "left": "ci_wall_plaster1f_l",
                "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"],
                "right": "ci_wall_plaster1f_r",
            },
            {"part": "c14_sign_shield_sword_1x1", "x": 0, "y": 5},
            {"part": "cavity_single_1x2", "x": 1, "y": 5},
            {"part": "tc_win_casement_lit_1w", "x": 2, "y": 5},
            {"part": "addon_lantern_lit", "x": 3, "y": 5},
        ],
        "doorEvents": [_single_oak_door(1, 5)],
    })

    # =========================================================================
    # 09. `c61_smuggler_secret_hatch_safehouse` — Smuggler's Secret-Hatch Safe House (8x9, large)
    # =========================================================================
    buildings.append({
        "id": "c61_smuggler_secret_hatch_safehouse",
        "name": "밀수단 비밀해치 뒷골목 은신처",
        "enName": "Smuggler's Secret-Hatch Safe House",
        "description": "평온한 청석 박공 석조 주택으로 위장한 우측 4칸 전면부 뒤편에 옥상 탈출 해치, 지면까지 단단히 닿는 나무 사다리, 지하 자물쇠 해치를 숨긴 밀수단 비밀 안가.",
        "cat": "harbour",
        "interior": ["house", "cellar", "storeroom"],
        "tags": _slum_tags(
            "밀수단은신처", "비밀해치", "안가", "비밀가옥", "밀수창고", "지하실",
            "smuggler-safehouse", "secret-hatch", "safehouse", "hideout", "cellar",
        ),
        "width": 8,
        "height": 9,
        "stamps": [
            # Recessed Left 4w Secret Escape-Hatch Vault (`x=0..3, y=1..7`, baseline `y=7`)
            *_flat_parapet_deck(
                0, 1, 4, 2, slate_slabs,
                west_parapet=True, east_parapet=False,
                roof_props=[
                    {"part": "tc2_roof_hatch_2w", "x": 1, "y": 2},
                ],
            ),
            {
                "macro": "wall_span",
                "x": 0, "y": 4, "w": 4,
                "left": "bg_wall_brick2f_l",
                "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
                "right": "bg_wall_brick2f_mA",
            },
            {"part": "c09_win_prison_bars_2w", "x": 1, "y": 4},
            {
                "macro": "wall_span",
                "x": 0, "y": 6, "w": 4,
                "left": "bg_wall_slate1f_l",
                "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
                "right": "bg_wall_slate1f_mA",
            },
            {"part": "win_boarded_2w", "x": 1, "y": 6},
            {"part": "c35_sign_smuggler_wheel_1x1", "x": 3, "y": 6},
            {"part": "ci_addon_roof_ladder_1x4", "x": 0, "y": 4},  # y=4..7 grounded on baseline y=7!
            {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 5},
            *_courtyard_apron(1, 8, 2),
            {"part": "c37_addon_cellar_hatch_2x1", "x": 1, "y": 8},

            # Forward Right 4w Disguised Slate-Gable Harbour House (`x=4..7, y=0..8`, baseline `y=8`)
            {"part": "nr_gable_cap_slate_4w", "x": 4, "y": 0},
            {"part": "nr_gable_slope_slate_4w", "x": 4, "y": 2},
            {"part": "nr_gable_front_slate_4w", "x": 4, "y": 3},
            {
                "macro": "band_span",
                "x": 4, "y": 6, "w": 4,
                "left": "sl_band_cornice_l",
                "mids": ["sl_band_cornice_m"],
                "right": "sl_band_cornice_r",
            },
            {
                "macro": "wall_span",
                "x": 4, "y": 7, "w": 4,
                "left": "sl_wall_plinth_l",
                "mids": ["sl_wall_plinth_m"],
                "right": "sl_wall_plinth_r",
            },
            {"part": "c28_sign_dagger_hood_1x1", "x": 4, "y": 7},
            {"part": "cavity_single_1x2", "x": 5, "y": 7},
            {"part": "tc_win_casement_day_1w", "x": 6, "y": 7},
            {"part": "addon_lantern_off", "x": 7, "y": 7},
        ],
        "doorEvents": [_single_oak_door(5, 7)],
    })

    # =========================================================================
    # 10. `c61_dockworkers_crowded_flophouse` — Dock-Workers' Crowded Flophouse (11x9, large)
    # =========================================================================
    buildings.append({
        "id": "c61_dockworkers_crowded_flophouse",
        "name": "부두 인부 외계단 과밀 합숙소",
        "enName": "Dock-Workers' Crowded Flophouse",
        "description": "지면 석재 기단에서 2층 난간 문으로 바로 오르는 외계단과 옥상 판자 다락방·비둘기 빨랫줄을 갖춘 7칸 본채 옆으로, 골함석 지붕 침상 별채가 붙은 부두 노동자 합숙 여인숙.",
        "cat": "harbour",
        "interior": ["inn", "house"],
        "tags": _slum_tags(
            "부두합숙소", "여인숙", "선원하숙집", "외계단여관", "과밀숙소", "여관",
            "flophouse", "dockworkers-inn", "bunkhouse", "boarding-house", "inn",
        ),
        "width": 11,
        "height": 9,
        "stamps": [
            # Recessed Right 4w Tin-Roof Bunkhouse Wing (`x=7..10, y=1..7`, baseline `y=7`)
            *_flat_parapet_deck(
                7, 1, 4, 2, tin_slabs,
                west_parapet=False, east_parapet=True,
                roof_props=[
                    {"part": "c13_roof_water_tank_1x2", "x": 8, "y": 1},
                ],
            ),
            {
                "macro": "wall_span",
                "x": 7, "y": 4, "w": 4,
                "left": "wt_wall_clap2f_mA",
                "mids": ["wt_wall_clap2f_mB", "wt_wall_clap2f_mA"],
                "right": "wt_wall_clap2f_r",
            },
            {"part": "wt_win_net_shutter_2w", "x": 8, "y": 4},
            {
                "macro": "wall_span",
                "x": 7, "y": 6, "w": 4,
                "left": "wt_wall_cobble1f_mA",
                "mids": ["wt_wall_cobble1f_mB", "wt_wall_cobble1f_mA"],
                "right": "wt_wall_cobble1f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 2},
            {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 4},
            {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 6},
            {"part": "wt_win_timber_lit_2w", "x": 8, "y": 6},
            {"part": "c06_addon_fish_crates_2x1", "x": 8, "y": 8},

            # Forward Left 7w Main Boarding House (`x=0..6, y=0..8`, baseline `y=8`)
            *_flat_parapet_deck(
                0, 0, 7, 3, plank_slabs,
                roof_props=[
                    {"part": "c61_crown_shack_dormer_2x2", "x": 1, "y": 0},
                    {"part": "c37_roof_pigeon_wire_2x1", "x": 3, "y": 1},
                    {"part": "c37_chimney_stovepipe_1x2", "x": 5, "y": 0},
                ],
            ),
            {
                "macro": "wall_span",
                "x": 0, "y": 4, "w": 7,
                "left": "nr_wall_plank2f_l",
                "mids": ["nr_wall_plank2f_mA", "nr_wall_plank2f_mB"],
                "right": "nr_wall_plank2f_r",
            },
            {"part": "c37_win_mismatched_shutter_2w", "x": 3, "y": 4},
            {"part": "tc_win_ajar_laundry_2w", "x": 5, "y": 4},
            {
                "macro": "band_span",
                "x": 0, "y": 6, "w": 7,
                "left": "nr_band_oak_l",
                "mids": ["nr_band_oak_m"],
                "right": "nr_band_oak_r",
            },
            {"part": "c61_addon_drying_rags_3x1", "x": 3, "y": 6},
            {
                "macro": "wall_span",
                "x": 0, "y": 7, "w": 7,
                "left": "wt_wall_cobble1f_l",
                "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
                "right": "wt_wall_cobble1f_r",
            },
            # Grounded 3x5 exterior timber stair (`x=0..2, y=4..8`, feet rest on y=8!)
            {"part": "tg_ext_stair_left_3x5", "x": 0, "y": 4},
            {"part": "c03_sign_inn_bed_1x1", "x": 3, "y": 7},
            {"part": "cavity_arch_2x2", "x": 4, "y": 7},
            {"part": "addon_lantern_lit", "x": 6, "y": 7},
        ],
        "doorEvents": [_weathered_arch_door(4, 7)],
    })

    # =========================================================================
    # 11. `c61_squatted_abandoned_watermill` — Squatted Abandoned Watermill (10x8, large)
    # =========================================================================
    buildings.append({
        "id": "c61_squatted_abandoned_watermill",
        "name": "폐수차방앗간 부랑자 점거지",
        "enName": "Squatted Abandoned Watermill",
        "description": "이끼 낀 옛 돌지붕 위에 부랑자들이 판자 망루 다락방을 덧지어 점거한 6칸 폐방앗간 본채와 멈춰 선 측면 나무 수차·잔해 더미가 남은 4칸 수로 별채.",
        "cat": "harbour",
        "interior": ["workshop", "house"],
        "tags": _slum_tags(
            "폐방앗간", "수차방앗간", "점거건물", "부랑자소굴", "물레방아", "폐허",
            "squatted-watermill", "abandoned-mill", "watermill", "squat", "workshop",
        ),
        "width": 10,
        "height": 8,
        "stamps": [
            # Recessed Right 4w Waterwheel Sluice Wing (`x=6..9, y=1..6`, baseline `y=6`)
            *_flat_parapet_deck(6, 1, 4, 2, mixed_ruin_plank, west_parapet=False, east_parapet=True),
            *[{"part": "c22_turf_eave_log_m", "x": cx, "y": 4} for cx in range(6, 10)],
            {
                "macro": "wall_span",
                "x": 6, "y": 5, "w": 4,
                "left": "mc_wall_field1f_mA",
                "mids": ["mc_wall_field1f_mB", "mc_wall_field1f_mA"],
                "right": "mc_wall_field1f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 3},
            {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 5},
            {"part": "ruin_win_cracked_1w", "x": 7, "y": 5},
            {"part": "c04_waterwheel_side_2x3", "x": 8, "y": 4},  # y=4..6 grounded on baseline y=6!
            {"part": "c10_addon_rubble_pile_2x1", "x": 6, "y": 7},

            # Forward Left 6w Mossy-Roof Squatted Mill (`x=0..5, y=0..7`, baseline `y=7`)
            {"part": "mc_roof_l", "x": 0, "y": 0},
            {"part": "mc_roof_mA", "x": 2, "y": 0},
            {"part": "mc_roof_mB", "x": 3, "y": 0},
            {"part": "mc_roof_r", "x": 4, "y": 0},
            {"part": "mc_chimney_1x2", "x": 1, "y": 0},
            {"part": "c61_crown_shack_dormer_2x2", "x": 3, "y": 0},
            {
                "macro": "wall_span",
                "x": 0, "y": 3, "w": 6,
                "left": "mc_wall_stucco2f_l",
                "mids": ["mc_wall_stucco2f_mA", "mc_wall_stucco2f_mB"],
                "right": "mc_wall_stucco2f_r",
            },
            {"part": "mc_addon_ivy_wall_1x2", "x": 0, "y": 3},
            {"part": "ruin_win_boarded_2w", "x": 1, "y": 3},
            {"part": "c37_win_mismatched_shutter_2w", "x": 3, "y": 3},
            {
                "macro": "band_span",
                "x": 0, "y": 5, "w": 6,
                "left": "mc_band_l",
                "mids": ["mc_band_m"],
                "right": "mc_band_r",
            },
            {
                "macro": "wall_span",
                "x": 0, "y": 6, "w": 6,
                "left": "mc_wall_field1f_l",
                "mids": ["mc_wall_field1f_mA", "mc_wall_field1f_mB"],
                "right": "mc_wall_field1f_r",
            },
            {"part": "addon_lantern_lit", "x": 0, "y": 6},
            {"part": "win_single_broken", "x": 1, "y": 6},
            {"part": "cavity_arch_2x2", "x": 2, "y": 6},
            {"part": "c10_addon_boarded_x_2x2", "x": 4, "y": 6},
        ],
        "doorEvents": [_weathered_arch_door(2, 6)],
    })

    # =========================================================================
    # 12. `c61_black_market_apothecary_poisoner` — Black-Market Apothecary & Poisoner (8x9, large)
    # =========================================================================
    buildings.append({
        "id": "c61_black_market_apothecary_poisoner",
        "name": "암시장 독약방·금제 연금상",
        "enName": "Black-Market Apothecary & Poisoner",
        "description": "어두운 계단박공 적벽돌 조제 본관 옆으로 증류기 후드 굴뚝과 쇠창살 독약 거래창, 독초 화분이 놓인 4칸 후퇴 연금 실험동이 결합된 뒷골목 비합법 약재·독약상.",
        "cat": "town",
        "interior": ["shop", "workshop", "cellar"],
        "tags": _slum_tags(
            "독약방", "암시장약방", "연금상", "밀매약국", "금제공방", "상점",
            "black-market-apothecary", "poisoner", "alchemist", "contraband-shop", "shop",
        ),
        "width": 8,
        "height": 9,
        "stamps": [
            # Recessed Right 4w Toxic Alembic Lab Wing (`x=4..7, y=1..7`, baseline `y=7`)
            *_flat_parapet_deck(
                4, 2, 4, 2, slate_slabs,
                west_parapet=False, east_parapet=True,
                roof_props=[
                    {"part": "c36_chimney_alembic_hood_2x2", "x": 5, "y": 1},
                ],
            ),
            *_slate_eave_span(4, 5, 4, right_cap=True),
            {
                "macro": "wall_span",
                "x": 4, "y": 6, "w": 4,
                "left": "bg_wall_slate1f_mA",
                "mids": ["bg_wall_slate1f_mB", "bg_wall_slate1f_mA"],
                "right": "bg_wall_slate1f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 3},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 6},
            {"part": "c61_win_barred_counter_2w", "x": 5, "y": 6},
            {"part": "c16_addon_dye_vats_2x1", "x": 5, "y": 8},

            # Forward Left 4w Stepped-Gable Poisoner Dispensary (`x=0..3, y=0..8`, baseline `y=8`)
            {"part": "c37_chimney_stovepipe_1x2", "x": 1, "y": 0},
            {"part": "bg_roof_l", "x": 0, "y": 1},
            {"part": "bg_roof_r", "x": 2, "y": 1},
            {"part": "bg_stepped_gable_4w", "x": 0, "y": 1},
            {
                "macro": "wall_span",
                "x": 0, "y": 4, "w": 4,
                "left": "bg_wall_brick2f_l",
                "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
                "right": "bg_wall_brick2f_r",
            },
            {"part": "c05_win_arcane_stained_2w", "x": 1, "y": 4},
            {
                "macro": "band_span",
                "x": 0, "y": 6, "w": 4,
                "left": "bg_band_l",
                "mids": ["bg_band_m"],
                "right": "bg_band_r",
            },
            {
                "macro": "wall_span",
                "x": 0, "y": 7, "w": 4,
                "left": "bg_wall_slate1f_l",
                "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
                "right": "bg_wall_slate1f_r",
            },
            {"part": "c05_sign_potion_1x1", "x": 0, "y": 7},
            {"part": "cavity_single_1x2", "x": 1, "y": 7},
            {"part": "common_win_oculus_1w", "x": 2, "y": 7},
            {"part": "addon_lantern_lit", "x": 3, "y": 7},
        ],
        "doorEvents": [_single_oak_door(1, 7)],
    })

    # =========================================================================
    # 13. `c61_thieves_rooftop_guild_den` — Thieves' Rooftop-Hatch Guild Den (10x9, large)
    # =========================================================================
    buildings.append({
        "id": "c61_thieves_rooftop_guild_den",
        "name": "도적길드 옥상해치 그림자 본거지",
        "enName": "Thieves' Rooftop-Hatch Guild Den",
        "description": "전령 비둘기장과 옥상 침투 해치를 갖춘 좌측 4칸 감시동, 한 칸 후퇴한 중앙 3칸 철문 아치 포석 마당, 망루 다락방과 접지 탈출 사다리를 단 우측 3칸 별채로 구성된 도적길드 아지트.",
        "cat": "town",
        "interior": ["tavern", "warehouse", "cellar"],
        "tags": _slum_tags(
            "도적길드", "도적소굴", "옥상해치", "길드아지트", "그림자길드", "비밀본부",
            "thieves-guild", "rooftop-hatch", "guild-den", "rogues-den", "underworld",
        ),
        "width": 10,
        "height": 9,
        "stamps": [
            # Recessed Center 3w Shadow Alley Entry (`x=4..6, y=2..7`, baseline `y=7` + court `y=8`)
            *_flat_parapet_deck(
                4, 2, 3, 2, slate_slabs,
                west_parapet=False, east_parapet=False,
                roof_props=[
                    {"part": "tc2_roof_hatch_2w", "x": 4, "y": 3},
                ],
            ),
            *_slate_eave_span(4, 5, 3, right_cap=False),
            {
                "macro": "wall_span",
                "x": 4, "y": 6, "w": 3,
                "left": "bg_wall_slate1f_mA",
                "mids": ["bg_wall_slate1f_mB"],
                "right": "bg_wall_slate1f_mA",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 3},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 6},
            {"part": "c12_ao_seam_left_1x3", "x": 6, "y": 5},
            {"part": "cavity_arch_2x2", "x": 4, "y": 6},
            {"part": "c28_sign_dagger_hood_1x1", "x": 6, "y": 6},
            *_courtyard_apron(4, 8, 3),

            # Forward Left 4w Pigeon-Coop Lookout Wing (`x=0..3, y=0..8`, baseline `y=8`)
            *_flat_parapet_deck(
                0, 0, 4, 3, slate_slabs,
                roof_props=[
                    {"part": "c28_roof_pigeon_coop_2x2", "x": 1, "y": 0},
                    {"part": "c11_roof_hatch_1x1", "x": 2, "y": 2},
                ],
            ),
            {
                "macro": "wall_span",
                "x": 0, "y": 4, "w": 4,
                "left": "nr_wall_plank2f_l",
                "mids": ["nr_wall_plank2f_mA", "nr_wall_plank2f_mB"],
                "right": "nr_wall_plank2f_r",
            },
            {"part": "c37_win_mismatched_shutter_2w", "x": 1, "y": 4},
            {
                "macro": "band_span",
                "x": 0, "y": 6, "w": 4,
                "left": "nr_band_oak_l",
                "mids": ["nr_band_oak_m"],
                "right": "nr_band_oak_r",
            },
            {
                "macro": "wall_span",
                "x": 0, "y": 7, "w": 4,
                "left": "bg_wall_slate1f_l",
                "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
                "right": "bg_wall_slate1f_r",
            },
            {"part": "c09_win_prison_bars_2w", "x": 1, "y": 7},
            {"part": "addon_lantern_lit", "x": 3, "y": 7},

            # Forward Right 3w Shack-Dormer & Escape-Ladder Wing (`x=7..9, y=1..8`, baseline `y=8`)
            *_flat_parapet_deck(
                7, 1, 3, 2, plank_slabs,
                roof_props=[
                    {"part": "c61_crown_shack_dormer_2x2", "x": 7, "y": 1},
                ],
            ),
            {
                "macro": "wall_span",
                "x": 7, "y": 4, "w": 3,
                "left": "nr_wall_timber2f_l",
                "mids": ["nr_wall_timber2f_mA"],
                "right": "nr_wall_timber2f_r",
            },
            {"part": "tw_win_arrow_slit_1w", "x": 8, "y": 4},
            {
                "macro": "band_span",
                "x": 7, "y": 6, "w": 3,
                "left": "nr_band_oak_l",
                "mids": ["nr_band_oak_m"],
                "right": "nr_band_oak_r",
            },
            {
                "macro": "wall_span",
                "x": 7, "y": 7, "w": 3,
                "left": "bg_wall_slate1f_l",
                "mids": ["bg_wall_slate1f_mA"],
                "right": "bg_wall_slate1f_r",
            },
            {"part": "win_single_dark", "x": 7, "y": 7},
            {"part": "ci_addon_roof_ladder_1x4", "x": 9, "y": 5},  # y=5..8 grounded on baseline y=8!
        ],
        "doorEvents": [_arch_iron_door(4, 6)],
    })

    # =========================================================================
    # 14. `c61_underground_gambling_cellar_pub` — Underground Gambling Cellar Pub (9x8, large)
    # =========================================================================
    buildings.append({
        "id": "c61_underground_gambling_cellar_pub",
        "name": "지하 도박장·주사위 굴 주점",
        "enName": "Underground Gambling Cellar Pub",
        "description": "진홍 금빛 휘장과 은밀한 등불 줄, 철제 아치문과 쇠창살 환전창을 갖춘 우측 6칸 2층 적벽돌 주점 옆에 지하 노름방으로 내려가는 자물쇠 해치 별채가 붙은 암흑가 도박 주점.",
        "cat": "town",
        "interior": ["tavern", "cellar"],
        "tags": _slum_tags(
            "지하도박장", "노름방", "주사위굴", "하우스", "도박주점", "암흑가주점",
            "gambling-den", "cellar-pub", "dice-den", "casino-cellar", "tavern", "cellar",
        ),
        "width": 9,
        "height": 8,
        "stamps": [
            # Recessed Left 3w Cellar-Vault Bulkhead Wing (`x=0..2, y=1..6`, baseline `y=6`)
            *_flat_parapet_deck(
                0, 2, 3, 2, slate_slabs,
                west_parapet=True, east_parapet=False,
                roof_props=[
                    {"part": "c15_roof_steam_vent_1x2", "x": 1, "y": 1},
                ],
            ),
            {
                "macro": "wall_span",
                "x": 0, "y": 5, "w": 3,
                "left": "bg_wall_slate1f_l",
                "mids": ["bg_wall_slate1f_mA"],
                "right": "bg_wall_slate1f_mB",
            },
            {"part": "mc_win_cellar_grate_1w", "x": 1, "y": 5},
            {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 4},
            *_courtyard_apron(0, 7, 2),
            {"part": "c37_addon_cellar_hatch_2x1", "x": 0, "y": 7},

            # Forward Right 6w Brick & Slate Gambling Pub (`x=3..8, y=0..7`, baseline `y=7`)
            {"part": "bg_roof_l", "x": 3, "y": 0},
            {"part": "bg_roof_mA", "x": 5, "y": 0},
            {"part": "bg_roof_mB", "x": 6, "y": 0},
            {"part": "bg_roof_r", "x": 7, "y": 0},
            {"part": "c24_mansard_dormer_2x2", "x": 4, "y": 0},
            {"part": "c01_chimney_brick_cottage_1x2", "x": 7, "y": 0},
            {
                "macro": "wall_span",
                "x": 3, "y": 3, "w": 6,
                "left": "bg_wall_brick2f_l",
                "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
                "right": "bg_wall_brick2f_r",
            },
            {"part": "c27_banner_crimson_gold_1x2", "x": 3, "y": 3},
            {"part": "bg_win_arch_lit_2w", "x": 4, "y": 3},
            {"part": "win_shutter_closed", "x": 6, "y": 3},
            {
                "macro": "band_span",
                "x": 3, "y": 5, "w": 6,
                "left": "bg_band_l",
                "mids": ["bg_band_m"],
                "right": "bg_band_r",
            },
            {"part": "c15_addon_lantern_string_2x1", "x": 4, "y": 5},
            {
                "macro": "wall_span",
                "x": 3, "y": 6, "w": 6,
                "left": "bg_wall_slate1f_l",
                "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
                "right": "bg_wall_slate1f_r",
            },
            {"part": "c07_sign_bank_coins_1x1", "x": 3, "y": 6},
            {"part": "cavity_arch_2x2", "x": 4, "y": 6},
            {"part": "c61_win_barred_counter_2w", "x": 6, "y": 6},
            {"part": "addon_lantern_lit", "x": 8, "y": 6},
        ],
        "doorEvents": [_arch_iron_door(4, 6)],
    })

    # =========================================================================
    # 15. `c61_canal_side_squatter_shack` — Weathered Canal-Side Squatter Shack (8x8, medium)
    # =========================================================================
    buildings.append({
        "id": "c61_canal_side_squatter_shack",
        "name": "운하변 수상 판자 점거 가옥",
        "enName": "Weathered Canal-Side Squatter Shack",
        "description": "수문 아치 석재 기단 위에 나무 박공 판자집과 기운 빨랫줄을 얹은 5칸 본채 옆으로, 조수 물때 자국이 선명한 석벽과 수변 돌계단·골함석 지붕 별채가 이어진 운하변 점거 가옥.",
        "cat": "harbour",
        "interior": ["house", "storeroom"],
        "tags": _slum_tags(
            "운하판자집", "수변점거집", "수상가옥", "나루터판자촌", "부두민가", "어부판자집",
            "canal-shack", "squatter-shack", "waterfront-slum", "canal-side", "harbour",
        ),
        "width": 8,
        "height": 8,
        "stamps": [
            # Recessed Right 3w Tide-Wall & Canal Steps Annex (`x=5..7, y=2..6`, baseline `y=6`)
            *_flat_parapet_deck(5, 2, 3, 2, tin_slabs, west_parapet=False, east_parapet=True),
            {"part": "c48_wall_tide_waterwall_2x2", "x": 5, "y": 5},
            {"part": "wt_wall_cobble1f_r", "x": 7, "y": 5},
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 3},
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 5},
            {"part": "c49_canal_water_steps_2x1", "x": 5, "y": 7},

            # Forward Left 5w Wood-Gable Canal Shack (`x=0..4, y=0..7`, baseline `y=7`)
            {"part": "nr_gable_cap_wood_5w", "x": 0, "y": 0},
            {"part": "nr_gable_front_wood_5w", "x": 0, "y": 2},
            {"part": "c37_chimney_stovepipe_1x2", "x": 4, "y": 0},
            {
                "macro": "band_span",
                "x": 0, "y": 5, "w": 5,
                "left": "wt_band_l",
                "mids": ["wt_band_m"],
                "right": "wt_band_r",
            },
            {"part": "c61_addon_drying_rags_3x1", "x": 1, "y": 5},
            {"part": "c23_canal_arch_plinth_2x2", "x": 0, "y": 6},
            {"part": "wt_wall_cobble1f_mA", "x": 2, "y": 6},
            {"part": "wt_wall_cobble1f_mB", "x": 3, "y": 6},
            {"part": "wt_wall_cobble1f_r", "x": 4, "y": 6},
            {"part": "cavity_single_1x2", "x": 2, "y": 6},
            {"part": "wt_win_porthole_1w", "x": 3, "y": 6},
            {"part": "c06_sign_fish_1x1", "x": 4, "y": 6},
        ],
        "doorEvents": [_single_oak_door(2, 6)],
    })

    # =========================================================================
    # 16. `c61_patched_roof_forger_locksmith` — Patched-Roof Forger & Locksmith (9x8, large)
    # =========================================================================
    buildings.append({
        "id": "c61_patched_roof_forger_locksmith",
        "name": "기운 지붕 위조각인·자물쇠쟁이 공방",
        "enName": "Patched-Roof Forger & Locksmith",
        "description": "매연 굴뚝과 용해로 불빛 창이 이글거리는 5칸 위조주화·인장 공방 본채 옆으로, 열쇠 간판과 쇠창살 거래창·기어 환기구가 달린 4칸 자물쇠 세공 별채가 맞물린 암흑가 기술공방.",
        "cat": "town",
        "interior": ["workshop", "shop"],
        "tags": _slum_tags(
            "자물쇠쟁이", "위조공방", "열쇠공", "위조화폐", "밀조공방", "공방",
            "forger", "locksmith", "counterfeiter", "keymaker", "workshop", "shop",
        ),
        "width": 9,
        "height": 8,
        "stamps": [
            # Recessed Right 4w Locksmith & Deal Counter Wing (`x=5..8, y=1..6`, baseline `y=6`)
            *_flat_parapet_deck(
                5, 1, 4, 2, plank_tin_slabs,
                west_parapet=False, east_parapet=True,
                roof_props=[
                    {"part": "c16_roof_gear_vent_2x2", "x": 6, "y": 1},
                ],
            ),
            *_timber_eave_span(5, 4, 4),
            {
                "macro": "wall_span",
                "x": 5, "y": 5, "w": 4,
                "left": "nr_wall_stone1f_mA",
                "mids": ["nr_wall_stone1f_mB", "nr_wall_stone1f_mA"],
                "right": "nr_wall_stone1f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 3},
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 5},
            {"part": "c61_win_barred_counter_2w", "x": 6, "y": 5},
            {"part": "c09_sign_jail_keys_1x1", "x": 8, "y": 5},
            {"part": "c37_addon_alley_crates_2x1", "x": 6, "y": 7},

            # Forward Left 5w Patched-Roof Forger Press Workshop (`x=0..4, y=0..7`, baseline `y=7`)
            *_flat_parapet_deck(
                0, 0, 5, 2, plank_slabs,
                terracotta_parapet=True,
                roof_props=[
                    {"part": "c04_chimney_smokestack_2x2", "x": 1, "y": 0},
                    {"part": "c11_roof_skylight_2x1", "x": 3, "y": 1},
                ],
            ),
            {
                "macro": "wall_span",
                "x": 0, "y": 3, "w": 5,
                "left": "nr_wall_timber2f_l",
                "mids": ["nr_wall_timber2f_mA", "nr_wall_timber2f_mB"],
                "right": "nr_wall_timber2f_r",
            },
            {"part": "c47_win_glass_furnace_2w", "x": 1, "y": 3},
            {"part": "win_single_broken", "x": 3, "y": 3},
            {
                "macro": "band_span",
                "x": 0, "y": 5, "w": 5,
                "left": "nr_band_oak_l",
                "mids": ["nr_band_oak_m"],
                "right": "nr_band_oak_r",
            },
            {
                "macro": "wall_span",
                "x": 0, "y": 6, "w": 5,
                "left": "nr_wall_stone1f_l",
                "mids": ["nr_wall_stone1f_mA", "nr_wall_stone1f_mB"],
                "right": "nr_wall_stone1f_r",
            },
            {"part": "c16_sign_press_1x1", "x": 0, "y": 6},
            {"part": "cavity_single_1x2", "x": 1, "y": 6},
            {"part": "c09_win_prison_bars_2w", "x": 2, "y": 6},
            {"part": "c16_sign_mint_ingot_1x1", "x": 4, "y": 6},
        ],
        "doorEvents": [_single_oak_door(1, 6)],
    })

    # =========================================================================
    # 17. `c61_triple_door_alley_tenement_row` — Triple-Door Alley Tenement Row (12x9, small, 3 doors)
    # =========================================================================
    buildings.append({
        "id": "c61_triple_door_alley_tenement_row",
        "name": "3연속 뒷골목 판자 다세대 장옥",
        "enName": "Triple-Door Alley Tenement Row",
        "description": "나무 너와 앞박공(좌), 옥상 판자 다락방이 솟은 후퇴 중앙동(중), 테라코타 난간 양철지붕과 비상계단(우) 4칸씩 세 채가 맞물려 세 개의 출입문을 여는 12×9 뒷골목 장옥.",
        "cat": "town",
        "interior": ["house"],
        "tags": _slum_tags(
            "3연장옥", "삼문연립", "다세대장옥", "뒷골목연립", "빈민테라스", "주택",
            "triple-door", "three-door", "tenement-row", "alley-rowhouses", "house",
        ),
        "width": 12,
        "height": 9,
        "stamps": [
            # Middle Unit 2 (`x=4..7, y=0..7`, recessed `baseline y=7` + cobble stoop `y=8`)
            *_flat_parapet_deck(
                4, 1, 4, 2, plank_slabs,
                west_parapet=False, east_parapet=False,
                roof_props=[
                    {"part": "c61_crown_shack_dormer_2x2", "x": 5, "y": 0},
                ],
            ),
            {
                "macro": "wall_span",
                "x": 4, "y": 4, "w": 4,
                "left": "nr_wall_plank2f_mA",
                "mids": ["nr_wall_plank2f_mB", "nr_wall_plank2f_mA"],
                "right": "nr_wall_plank2f_mB",
            },
            {"part": "c37_win_mismatched_shutter_2w", "x": 5, "y": 4},
            {
                "macro": "wall_span",
                "x": 4, "y": 6, "w": 4,
                "left": "nr_wall_stone1f_mA",
                "mids": ["nr_wall_stone1f_mB", "nr_wall_stone1f_mA"],
                "right": "nr_wall_stone1f_mB",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 3},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 6},
            {"part": "c12_ao_seam_left_1x3", "x": 7, "y": 5},
            {"part": "cavity_single_1x2", "x": 5, "y": 6},
            {"part": "ruin_win_cracked_1w", "x": 6, "y": 6},
            *_courtyard_apron(4, 8, 4),
            {"part": "c30_addon_wash_tubs_2x1", "x": 6, "y": 8},

            # Left Unit 1 (`x=0..3, y=0..8`, forward `baseline y=8`, Wood Shingle Gable)
            {"part": "nr_gable_cap_wood_4w", "x": 0, "y": 0},
            {"part": "nr_gable_slope_wood_4w", "x": 0, "y": 2},
            {"part": "nr_gable_front_wood_4w", "x": 0, "y": 3},
            {
                "macro": "band_span",
                "x": 0, "y": 6, "w": 4,
                "left": "nr_band_oak_l",
                "mids": ["nr_band_oak_m"],
                "right": "nr_band_oak_r",
            },
            {
                "macro": "wall_span",
                "x": 0, "y": 7, "w": 4,
                "left": "nr_wall_stone1f_l",
                "mids": ["nr_wall_stone1f_mA", "nr_wall_stone1f_mB"],
                "right": "nr_wall_stone1f_r",
            },
            {"part": "addon_lantern_lit", "x": 0, "y": 7},
            {"part": "cavity_single_1x2", "x": 1, "y": 7},
            {"part": "tc_win_casement_lit_1w", "x": 2, "y": 7},

            # Right Unit 3 (`x=8..11, y=0..8`, forward `baseline y=8`, 3F Corrugated Tin Flat)
            *_flat_parapet_deck(
                8, 0, 4, 2, tin_slabs,
                terracotta_parapet=True,
                roof_props=[
                    {"part": "c37_chimney_stovepipe_1x2", "x": 8, "y": 0},
                    {"part": "c37_roof_pigeon_wire_2x1", "x": 9, "y": 1},
                ],
            ),
            {
                "macro": "wall_span",
                "x": 8, "y": 3, "w": 4,
                "left": "nr_wall_timber2f_l",
                "mids": ["nr_wall_timber2f_mA", "nr_wall_timber2f_mB"],
                "right": "nr_wall_timber2f_r",
            },
            {"part": "c39_win_fire_escape_2w", "x": 9, "y": 3},
            {
                "macro": "wall_span",
                "x": 8, "y": 5, "w": 4,
                "left": "wt_wall_clap2f_l",
                "mids": ["wt_wall_clap2f_mA", "wt_wall_clap2f_mB"],
                "right": "wt_wall_clap2f_r",
            },
            {"part": "tc_win_ajar_laundry_2w", "x": 9, "y": 5},
            {
                "macro": "wall_span",
                "x": 8, "y": 7, "w": 4,
                "left": "nr_wall_stone1f_l",
                "mids": ["nr_wall_stone1f_mA", "nr_wall_stone1f_mB"],
                "right": "nr_wall_stone1f_r",
            },
            {"part": "addon_lantern_lit", "x": 8, "y": 7},
            {"part": "cavity_single_1x2", "x": 9, "y": 7},
            {"part": "win_single_broken", "x": 10, "y": 7},
        ],
        "doorEvents": [
            _single_oak_door(1, 7),
            _single_oak_door(5, 6),
            _single_oak_door(9, 7),
        ],
    })

    # =========================================================================
    # 18. `c61_back_alley_soup_broth_stall` — Back-Alley Soup & Broth Stall (8x7, medium)
    # =========================================================================
    buildings.append({
        "id": "c61_back_alley_soup_broth_stall",
        "name": "뒷골목 가마솥 멀건 국밥 노점",
        "enName": "Back-Alley Soup & Broth Stall",
        "description": "짚신 초가지붕과 아궁이 굴뚝에서 따뜻한 김이 피어오르는 우측 4칸 국밥 부엌채 옆으로, 골함석 양철 차양 아래 솥단지와 나무 식탁을 편 좌측 4칸 노점 식당이 붙은 서민 국밥집.",
        "cat": "town",
        "interior": ["tavern", "shop"],
        "tags": _slum_tags(
            "국밥집", "죽집", "뒷골목식당", "가마솥노점", "선술식당", "포장마차",
            "soup-stall", "broth-stall", "soup-kitchen", "street-food", "tavern", "shop",
        ),
        "width": 8,
        "height": 7,
        "stamps": [
            # Recessed Left 4w Corrugated-Tin Broth Counter Stall (`x=0..3, y=0..5`, baseline `y=5` + apron `y=6`)
            *_flat_parapet_deck(
                0, 1, 4, 2, tin_slabs,
                west_parapet=True, east_parapet=False,
                roof_props=[
                    {"part": "c15_roof_steam_vent_1x2", "x": 1, "y": 0},
                ],
            ),
            {
                "macro": "wall_span",
                "x": 0, "y": 4, "w": 4,
                "left": "wt_wall_cobble1f_l",
                "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
                "right": "wt_wall_cobble1f_mA",
            },
            {"part": "c61_addon_tin_canopy_3x2", "x": 0, "y": 4},
            {"part": "c30_sign_soup_cauldron_1x1", "x": 3, "y": 4},
            {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 3},
            *_courtyard_apron(0, 6, 4),
            {"part": "c03_addon_tavern_table_2x1", "x": 1, "y": 6},

            # Forward Right 4w Thatch-Roof Hearth Kitchen (`x=4..7, y=0..6`, baseline `y=6`)
            {"part": "tg_roof_l", "x": 4, "y": 0},
            {"part": "tg_roof_r", "x": 6, "y": 0},
            {"part": "mc_chimney_1x2", "x": 5, "y": 0},
            {
                "macro": "wall_span",
                "x": 4, "y": 3, "w": 4,
                "left": "ci_wall_plaster2f_l",
                "mids": ["ci_wall_plaster2f_mA", "ci_wall_plaster2f_mB"],
                "right": "ci_wall_plaster2f_r",
            },
            {"part": "c03_win_warm_hearth_2w", "x": 5, "y": 3},
            {
                "macro": "wall_span",
                "x": 4, "y": 5, "w": 4,
                "left": "tg_wall_farm1f_l",
                "mids": ["tg_wall_farm1f_mA", "tg_wall_farm1f_mB"],
                "right": "tg_wall_farm1f_r",
            },
            {"part": "c29_sign_soup_pot_1x1", "x": 4, "y": 5},
            {"part": "cavity_single_1x2", "x": 5, "y": 5},
            {"part": "tc_win_casement_lit_1w", "x": 6, "y": 5},
            {"part": "addon_lantern_lit", "x": 7, "y": 5},
        ],
        "doorEvents": [_single_oak_door(5, 5)],
    })

    # =========================================================================
    # 19. `c61_sewer_grate_smuggler_house` — Sewer-Grate Smuggler Entrance House (9x9, large)
    # =========================================================================
    buildings.append({
        "id": "c61_sewer_grate_smuggler_house",
        "name": "하수구 철창 암거 밀수입구 가옥",
        "enName": "Sewer-Grate Smuggler Entrance House",
        "description": "이끼 낀 현무암·적벽돌 3층 가옥 옆에 하수구 철창 아치 수로구와 화물 인양 도르래, 닻 사슬이 자리한 4칸 암거 수문 별채를 두어 지하 수로 밀수를 중계하는 은밀한 거점.",
        "cat": "harbour",
        "interior": ["cellar", "warehouse", "house"],
        "tags": _slum_tags(
            "하수구입구", "지하수로", "암거밀수", "하수도은신처", "철창수로", "지하실",
            "sewer-grate", "sewer-entrance", "smuggler-culvert", "underground-canal", "cellar",
        ),
        "width": 9,
        "height": 9,
        "stamps": [
            # Recessed Right 4w Basalt Sewer-Culvert Vault (`x=5..8, y=1..7`, baseline `y=7`)
            *_flat_parapet_deck(
                5, 2, 4, 2, basalt_moss_slabs,
                west_parapet=False, east_parapet=True,
                roof_props=[
                    {"part": "c12_roof_cargo_hoist_2x2", "x": 6, "y": 1},
                ],
            ),
            *_slate_eave_span(5, 5, 4, right_cap=True),
            {
                "macro": "wall_span",
                "x": 5, "y": 6, "w": 4,
                "left": "cf_wall_basalt_mA",
                "mids": ["cf_wall_basalt_mB", "cf_wall_basalt_mA"],
                "right": "cf_wall_basalt_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 3},
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 6},
            {"part": "c32_sewer_grate_arch_2x2", "x": 6, "y": 6},
            {"part": "c35_addon_anchor_chain_2x1", "x": 7, "y": 8},

            # Forward Left 5w 3F Mossy-Basalt & Brick Quay House (`x=0..4, y=0..8`, baseline `y=8`)
            *_flat_parapet_deck(
                0, 0, 5, 2, basalt_moss_slabs,
                roof_props=[
                    {"part": "c61_crown_shack_dormer_2x2", "x": 1, "y": 0},
                    {"part": "c37_chimney_stovepipe_1x2", "x": 3, "y": 0},
                ],
            ),
            {
                "macro": "wall_span",
                "x": 0, "y": 3, "w": 5,
                "left": "mc_wall_stucco2f_l",
                "mids": ["mc_wall_stucco2f_mA", "mc_wall_stucco2f_mB"],
                "right": "mc_wall_stucco2f_r",
            },
            {"part": "mc_addon_ivy_wall_1x2", "x": 0, "y": 3},
            {"part": "c37_win_mismatched_shutter_2w", "x": 1, "y": 3},
            {"part": "tw_win_arrow_slit_1w", "x": 3, "y": 3},
            {
                "macro": "wall_span",
                "x": 0, "y": 5, "w": 5,
                "left": "bg_wall_brick2f_l",
                "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
                "right": "bg_wall_brick2f_r",
            },
            {"part": "c09_win_prison_bars_2w", "x": 1, "y": 5},
            {"part": "win_single_dark", "x": 3, "y": 5},
            {
                "macro": "wall_span",
                "x": 0, "y": 7, "w": 5,
                "left": "mc_wall_field1f_l",
                "mids": ["mc_wall_field1f_mA", "mc_wall_field1f_mB"],
                "right": "mc_wall_field1f_r",
            },
            {"part": "c35_sign_smuggler_wheel_1x1", "x": 0, "y": 7},
            {"part": "cavity_arch_2x2", "x": 1, "y": 7},
            {"part": "mc_win_cellar_grate_1w", "x": 3, "y": 7},
            {"part": "addon_lantern_lit", "x": 4, "y": 7},
        ],
        "doorEvents": [_arch_iron_door(1, 7)],
    })

    # =========================================================================
    # 20. `c61_rat_king_underworld_compound` — Sprawling Lower-Ward Rat-King Compound (14x11, xlarge)
    # Featured GIF index = 19!
    # =========================================================================
    buildings.append({
        "id": "c61_rat_king_underworld_compound",
        "name": "하층구 쥐왕 암흑가 대소굴",
        "enName": "Sprawling Lower-Ward Rat-King Compound",
        "description": "판자 망루와 암거래 배식창을 단 좌측 5칸 요새동, 전령 비둘기장·진홍 휘장·철제 대문·드럼통 모닥불 중정을 품은 중앙 5칸 쥐왕 본전, 하수구 철창과 접지 탈출 사다리가 달린 우측 4칸 함석 창고동이 결합된 14×11 하층구 총본산.",
        "cat": "town",
        "interior": ["tavern", "warehouse", "cellar", "workshop"],
        "tags": _slum_tags(
            "쥐왕소굴", "암흑가총본산", "지하세계본부", "범죄조직소굴", "대소굴", "중정요새",
            "rat-king", "underworld-compound", "crime-syndicate", "kingpin-lair", "xlarge",
        ),
        "width": 14,
        "height": 11,
        "stamps": [
            # Recessed Center 5w Rat-King Throne Keep (`x=5..9, y=0..8`, baseline `y=8` + court `y=9..10`)
            *_flat_parapet_deck(
                5, 0, 5, 2, slate_slabs,
                roof_props=[
                    {"part": "c28_roof_pigeon_coop_2x2", "x": 6, "y": 0},
                    {"part": "c11_roof_hatch_1x1", "x": 8, "y": 1},
                ],
            ),
            {
                "macro": "wall_span",
                "x": 5, "y": 3, "w": 5,
                "left": "bg_wall_brick2f_mA",
                "mids": ["bg_wall_brick2f_mB", "bg_wall_brick2f_mA"],
                "right": "bg_wall_brick2f_mB",
            },
            {"part": "c05_win_arcane_stained_2w", "x": 6, "y": 3},
            {"part": "common_win_oculus_1w", "x": 8, "y": 3},
            {
                "macro": "wall_span",
                "x": 5, "y": 5, "w": 5,
                "left": "bg_wall_brick2f_mA",
                "mids": ["bg_wall_brick2f_mB", "bg_wall_brick2f_mA"],
                "right": "bg_wall_brick2f_mB",
            },
            {"part": "c27_banner_crimson_gold_1x2", "x": 5, "y": 5},
            {"part": "bg_win_arch_lit_2w", "x": 6, "y": 5},
            {"part": "tw_win_arrow_slit_1w", "x": 8, "y": 5},
            {"part": "c27_banner_crimson_gold_1x2", "x": 9, "y": 5},
            {
                "macro": "wall_span",
                "x": 5, "y": 7, "w": 5,
                "left": "bg_wall_slate1f_mA",
                "mids": ["bg_wall_slate1f_mB", "bg_wall_slate1f_mA"],
                "right": "bg_wall_slate1f_mB",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 3},
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 5},
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 7},
            {"part": "c12_ao_seam_left_1x3", "x": 9, "y": 6},
            {"part": "c28_sign_dagger_hood_1x1", "x": 5, "y": 7},
            {"part": "cavity_arch_2x2", "x": 6, "y": 7},
            {"part": "c09_sign_jail_keys_1x1", "x": 8, "y": 7},
            *_courtyard_apron(5, 9, 5),
            *_courtyard_apron(5, 10, 5),
            {"part": "c61_addon_brazier_scrap_2x2", "x": 8, "y": 9},  # x=8..9, leaves door path x=6..7 open!

            # Forward Left 5w Black-Market Shanty Bastion (`x=0..4, y=0..10`, baseline `y=10`)
            *_flat_parapet_deck(
                0, 1, 5, 2, plank_tin_slabs,
                roof_props=[
                    {"part": "c61_crown_shack_dormer_2x2", "x": 1, "y": 0},
                    {"part": "c37_chimney_stovepipe_1x2", "x": 3, "y": 0},
                ],
            ),
            {
                "macro": "wall_span",
                "x": 0, "y": 4, "w": 5,
                "left": "nr_wall_plank2f_l",
                "mids": ["nr_wall_plank2f_mA", "nr_wall_plank2f_mB"],
                "right": "nr_wall_plank2f_r",
            },
            {"part": "c39_win_fire_escape_2w", "x": 1, "y": 4},
            {"part": "win_single_broken", "x": 3, "y": 4},
            {
                "macro": "band_span",
                "x": 0, "y": 6, "w": 5,
                "left": "nr_band_oak_l",
                "mids": ["nr_band_oak_m"],
                "right": "nr_band_oak_r",
            },
            {"part": "c61_addon_drying_rags_3x1", "x": 1, "y": 6},
            {
                "macro": "wall_span",
                "x": 0, "y": 7, "w": 5,
                "left": "nr_wall_timber2f_l",
                "mids": ["nr_wall_timber2f_mA", "nr_wall_timber2f_mB"],
                "right": "nr_wall_timber2f_r",
            },
            {"part": "c37_win_mismatched_shutter_2w", "x": 1, "y": 7},
            {"part": "tw_win_arrow_slit_1w", "x": 3, "y": 7},
            {
                "macro": "wall_span",
                "x": 0, "y": 9, "w": 5,
                "left": "bg_wall_slate1f_l",
                "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
                "right": "bg_wall_slate1f_r",
            },
            {"part": "c37_sign_pawn_balls_1x1", "x": 0, "y": 9},
            {"part": "c61_win_barred_counter_2w", "x": 1, "y": 9},
            {"part": "c09_win_prison_bars_1w", "x": 3, "y": 9},
            {"part": "addon_lantern_lit", "x": 4, "y": 9},

            # Forward Right 4w Tin-Roof Smuggler Vault & Culvert Wing (`x=10..13, y=1..10`, baseline `y=10`)
            *_flat_parapet_deck(
                10, 2, 4, 2, tin_slabs,
                terracotta_parapet=True,
                roof_props=[
                    {"part": "c12_roof_cargo_hoist_2x2", "x": 11, "y": 1},
                ],
            ),
            {
                "macro": "wall_span",
                "x": 10, "y": 5, "w": 4,
                "left": "wt_wall_clap2f_l",
                "mids": ["wt_wall_clap2f_mA", "wt_wall_clap2f_mB"],
                "right": "wt_wall_clap2f_r",
            },
            {"part": "win_boarded_2w", "x": 11, "y": 5},
            {
                "macro": "wall_span",
                "x": 10, "y": 7, "w": 4,
                "left": "wt_wall_clap2f_l",
                "mids": ["wt_wall_clap2f_mA", "wt_wall_clap2f_mB"],
                "right": "wt_wall_clap2f_r",
            },
            {"part": "c03_win_warm_hearth_2w", "x": 11, "y": 7},
            {
                "macro": "wall_span",
                "x": 10, "y": 9, "w": 4,
                "left": "wt_wall_cobble1f_l",
                "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
                "right": "wt_wall_cobble1f_r",
            },
            {"part": "c32_sewer_grate_arch_2x2", "x": 10, "y": 9},
            {"part": "ci_addon_roof_ladder_1x4", "x": 13, "y": 7},  # y=7..10 grounded on baseline y=10!
        ],
        "doorEvents": [_arch_iron_door(6, 7)],
    })

    return buildings


def _run_prosecutor_audit(buildings: list[dict[str, Any]], lib: UnifiedPartLibrary) -> None:
    """Strict automated anti-prosecutor check across all 20 slums & underworld buildings."""
    expected_dims = [
        (4, 6), (5, 6), (4, 10), (8, 8), (9, 8),
        (9, 8), (10, 9), (7, 7), (8, 9), (11, 9),
        (10, 8), (8, 9), (10, 9), (9, 8), (8, 8),
        (9, 8), (12, 9), (8, 7), (9, 9), (14, 11),
    ]
    assert len(buildings) == 20, f"Expected 20 buildings, got {len(buildings)}"
    seen_ids: set[str] = set()
    for idx, (b, exp_wh) in enumerate(zip(buildings, expected_dims, strict=True), start=1):
        bid = b["id"]
        assert bid.startswith("c61_") and bid not in seen_ids, f"Invalid/duplicate id {bid}"
        seen_ids.add(bid)
        assert (b["width"], b["height"]) == exp_wh, (
            f"#{idx:02d} {bid}: size {(b['width'], b['height'])} != {exp_wh}"
        )
        assert b["cat"] in ("town", "harbour"), f"{bid}: invalid cat {b['cat']}"
        assert b["interior"] and set(b["interior"]).issubset(CANONICAL_INTERIORS), (
            f"{bid}: non-canonical interior {b['interior']}"
        )
        doors = b.get("doorEvents") or []
        if idx == 7:
            assert len(doors) == 2, f"#{idx:02d} {bid}: expected 2 doors, got {len(doors)}"
        elif idx == 17:
            assert len(doors) == 3, f"#{idx:02d} {bid}: expected 3 doors, got {len(doors)}"
        else:
            assert len(doors) >= 1, f"#{idx:02d} {bid}: missing doors"

        # Verify zero vertical/horizontal seam gaps and zero overhanging roofs on closedImage
        res = lib.compile_building(b, LayeredTileAtlas(), render_images=True)
        alpha = np.asarray(res["closedImage"])[:, :, 3]
        h_px, _ = alpha.shape
        for tx in range(b["width"]):
            col_full = (alpha[:, tx * 16 + 4 : tx * 16 + 12] == 255).all(axis=1)
            col_any = (alpha[:, tx * 16 + 4 : tx * 16 + 12] > 0).any(axis=1)
            ys = np.where(col_full)[0]
            assert len(ys) >= 48, f"{bid}: column tx={tx} lacks grounded wall+roof volume"
            # Find contiguous non-empty spans; largest span is the main roof+wall mass
            spans: list[tuple[int, int]] = []
            y_cur = 0
            while y_cur < h_px:
                if col_any[y_cur]:
                    s0 = y_cur
                    while y_cur + 1 < h_px and col_any[y_cur + 1]:
                        y_cur += 1
                    spans.append((s0, y_cur))
                y_cur += 1
            main_s0, main_s1 = max(spans, key=lambda sp: sp[1] - sp[0])
            solid_span = main_s1 - main_s0 + 1
            assert solid_span >= 64, (
                f"{bid}: horizontal wall/roof gap or thin mass in column tx={tx} (solid_span={solid_span}px)"
            )
            assert main_s1 >= (b["height"] - 2) * 16 - 1, (
                f"{bid}: overhanging/floating column tx={tx}, main_bot={main_s1}/{h_px - 1}"
            )


def main() -> None:
    saved_parts = author_c61_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])
    buildings = build_20_slums_underworld_buildings()
    _run_prosecutor_audit(buildings, lib)
    doc = emit_pack_outputs(
        "cat61_slums_underworld_20",
        "Back-Alley Shanties, Crowded Tenements, Pawnshops & Underworld 20",
        OUT_DIR,
        buildings,
        lib,
        featured_gif_index=19,
    )
    print(
        f"[cat61_slums_underworld_20] Authored {len(saved_parts)} c61_* parts, "
        f"compiled {doc['typesCount']} buildings -> {doc['unique2LayerTiles']} unique 2-layer tiles "
        f"(pv={doc['pvErrors']}, overlap={doc['overlapErrors']})."
    )


if __name__ == "__main__":
    main()
