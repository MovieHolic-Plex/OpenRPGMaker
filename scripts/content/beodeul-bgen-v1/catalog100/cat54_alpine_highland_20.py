#!/usr/bin/env python3
"""Category 54 (`cat54_alpine_highland_20` — 알프스 목조 샬레·고원 레인저 산장·산악 대피소 20종) Builder.

Built strictly to the `building-gen-v2` 2-Layer Modular Architecture & 5 Spatial-Depth Laws (`SD1`–`SD5`):
- Part A: Authors 6 brand-new crisp 16px-grid signature Alpine & Highland parts (`c54_*`) locked to the
  91-color `beodeul-city.json` palette (`pv=0`, `av=0`, `#000000=0px`, `dark0Ratio <= 0.28`):
  1. `c54_crown_cuckoo_pediment_2x2`   — Carved Swiss-Alpine cuckoo-clock gable pediment w/ cuckoo bird & brass weights
  2. `c54_addon_ski_rack_2x2`          — Carved larch wall/yard rack w/ waxed hickory skis, snowshoes, rope & ice-axe
  3. `c54_chimney_alpine_hearth_2x2`   — Battered highland granite hearth chimney stack w/ slate snow-cap hood & smoke
  4. `c54_sign_cowbell_1x1`            — Wrought-iron bracket w/ embroidered red leather strap & brass Alpine cowbell
  5. `c54_addon_firewood_veranda_3x2`  — Sloped split-larch shake covered firewood log veranda w/ notched posts & lantern
  6. `c54_addon_pine_garland_2x1`      — Swagged evergreen spruce/pine-bough eave garland w/ scarlet bows & edelweiss
- Part B: Assembles EXACTLY 20 genuinely diverse Alpine Timber Chalets, Highland Ranger Lodges & Mountain Refuges
  (`cat: "town"` or `"castle"`, canonical `interior` kinds strictly from `house`, `inn`, `tavern`, `shop`,
  `workshop`, `carpentry`, `chapel`, `guard_room`, `stable`, `mill`, `storeroom`, footprints `6×6` to `15×10`,
  zero blank wall voids, zero overhanging roofs, zero floating wings/doors/ladders, >=16–32px visible 3/4 flat decks).
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[4]
if str(REPO_ROOT / "harness/building-gen") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "harness/building-gen"))

from building_gen.catalog100_lib import (  # noqa: E402
    BGEN_ROOT,
    UnifiedPartLibrary,
    emit_pack_outputs,
    pal_color,
    save_verified_part,
)

PACK_SLUG = "cat54_alpine_highland_20"
PACK_TITLE = "알프스 목조 샬레·고원 레인저 산장·산악 대피소 20종"
OUT_DIR = BGEN_ROOT / "catalog100" / PACK_SLUG
PARTS_DIR = OUT_DIR / "parts"

# =============================================================================
# Locked 91-Color Beodeul City Palette Tokens (`beodeul-city.json`, zero #000000)
# =============================================================================
C_DARK_WARM = pal_color("#1e150a")
SHD = pal_color("#22150c")

# Granite / Slate / Wrought-Iron / Steel Ramps
I0 = pal_color("#262729")
I1 = pal_color("#37383c")
I2 = pal_color("#4b4b52")
I3 = pal_color("#5a5b62")
I4 = pal_color("#777579")
I5 = pal_color("#797a84")
I6 = pal_color("#929391")
I7 = pal_color("#a8aaa7")
I8 = pal_color("#c4c6c3")

# Warm Plaster / Pine End-Grain / Edelweiss Snow Highlights
S_WARM0 = pal_color("#9a8c81")
S_WARM1 = pal_color("#b1a094")
S_PLAST = pal_color("#c8b5a8")
S_LIME = pal_color("#d9d2be")
S_CREAM = pal_color("#dee0dd")
S_IVORY = pal_color("#ebd5c5")
S_PINE_END = pal_color("#f0d9c9")
S_WHT = pal_color("#f7fdff")

# Seasoned Alpine Larch / Cedar Shingle / Honey Pine Ramps
W0 = pal_color("#22150c")
W1 = pal_color("#312210")
W2 = pal_color("#452a17")
W3 = pal_color("#573921")
W4 = pal_color("#653f23")
W5 = pal_color("#744c2a")
W6 = pal_color("#885a26")
W7 = pal_color("#9b5d2b")
W8 = pal_color("#ae6930")
W9 = pal_color("#ba7033")
W_HI = pal_color("#c69250")

# Alpine Evergreen Spruce / Pine / Moss Ramps
G0 = pal_color("#3f723e")
G1 = pal_color("#618c3b")
G2 = pal_color("#6e9943")
G3 = pal_color("#729c44")
G4 = pal_color("#7aa34b")
G5 = pal_color("#84ab52")
G6 = pal_color("#8bb14e")

# Scarlet Ribbon / Leather Strap / Hearth Ember / Brass & Cuckoo Accents
R_WINE = pal_color("#502120")
R_DK = pal_color("#6b2c2b")
R_MD = pal_color("#7f3433")
R_HI = pal_color("#923b3a")
R_SCARLET = pal_color("#a40100")
TER0 = pal_color("#b85530")
TER1 = pal_color("#c87937")

GOLD_HI = pal_color("#fbc10d")
GOLD_PALE = pal_color("#f0df97")
BLUE_BIRD = pal_color("#3fa2ae")
SKY_IND = pal_color("#2e2b66")

COMMON_ALPINE_TAGS = [
    "버들항",
    "산악",
    "고원",
    "알프스",
    "샬레",
    "산장",
    "대피소",
    "통나무",
    "설산",
    "단차",
    "공간감",
    "alpine",
    "highland",
    "chalet",
    "lodge",
    "refuge",
    "mountain",
    "ranger",
    "timber",
]


class GridCanvas:
    """Deterministic 16px-grid RGBA pixel canvas with strict overlay sub-cell transparency checks."""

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

    def to_overlay_image(self) -> Image.Image:
        for ty in range(self.ht):
            for tx in range(self.wt):
                sub = self.arr[ty * 16 : (ty + 1) * 16, tx * 16 : (tx + 1) * 16, 3]
                assert not bool((sub == 255).all()), (
                    f"Overlay sub-cell ({tx},{ty}) is 100% opaque; must keep transparent border pixels"
                )
        return Image.fromarray(self.arr, mode="RGBA")


# =============================================================================
# PART A — AUTHOR 6 SIGNATURE CATEGORY-54 ALPINE & HIGHLAND PARTS (`c54_*`)
# =============================================================================


def make_c54_crown_cuckoo_pediment_2x2() -> Image.Image:
    """`2x2` (`32x32`): Carved Swiss-Alpine cuckoo-clock gable pediment w/ cuckoo bird & brass weights."""
    cv = GridCanvas(2, 2)
    mid_x = 15.5

    # 1. Steep 3/4 carved larch chalet clock roof hood (`y=2..13`, `x=3..28`)
    for y in range(2, 14):
        half_w = min(12.5, 1.5 + (y - 2) * 1.1)
        xa = max(3, int(round(mid_x - half_w)))
        xb = min(28, int(round(mid_x + half_w)))
        for x in range(xa, xb + 1):
            is_left = x < mid_x
            if abs(x - mid_x) <= 1.0:
                col = GOLD_PALE if y % 2 == 0 else W_HI
            elif y % 3 == 0:
                col = W4 if is_left else W2
            elif is_left:
                col = W8 if (x + y) % 2 == 0 else W6
            else:
                col = W6 if (x + y) % 2 == 0 else W4
            cv.px(x, y, col)
        cv.px(xa, y, W1)
        cv.px(xb, y, W0)

    # Carved finial spire & scalloped pierced fretwork bargeboards (`y=1..14`)
    cv.vline(15, 1, 4, GOLD_PALE)
    cv.vline(16, 1, 4, W7)
    for step in range(11):
        ly = 4 + step
        lx = max(2, 14 - step)
        rx = min(29, 17 + step)
        cv.px(lx, ly, W1)
        cv.px(lx + 1, ly, GOLD_PALE if step % 2 == 0 else W_HI)
        cv.px(rx, ly, W0)
        cv.px(rx - 1, ly, W7 if step % 2 == 0 else W5)

    # 2. Carved Walnut/Larch Clock Case (`x=7..24, y=9..24`) + Evergreen Pine-Leaf Filigree Cheeks
    cv.rect(7, 9, 24, 24, W3)
    cv.vline(7, 10, 24, W6)
    cv.vline(24, 10, 24, W1)
    cv.vline(25, 12, 24, SHD)
    # Carved evergreen pine-leaf scrollwork flanking clock case (`x=5..7` & `x=24..26, y=14..22`)
    for py, lg, rg in ((15, G4, G2), (17, G5, G3), (19, G3, G1), (21, G1, G0)):
        cv.px(5, py, lg)
        cv.px(6, py, G2)
        cv.px(25, py, rg)
        cv.px(26, py, G0)

    # 3. Tiny Arched Cuckoo Bird Loft (`x=13..18, y=8..12`) with Perched Blue & Scarlet Cuckoo!
    cv.rect(13, 8, 18, 12, W1)
    cv.hline(14, 17, 8, W7)
    cv.px(15, 9, BLUE_BIRD)
    cv.px(16, 9, S_WHT)
    cv.px(14, 10, R_SCARLET)  # vivid red breast
    cv.px(15, 10, BLUE_BIRD)
    cv.px(16, 10, GOLD_HI)    # tiny open beak!
    cv.hline(13, 18, 12, W_HI)

    # 4. Crisp Circular Ivory Clock Dial (`x=11..20, y=14..22`) with Roman Pip Marks & Hands
    cv.rect(11, 14, 20, 22, GOLD_HI)
    cv.rect(12, 15, 19, 21, S_WHT)
    cv.px(12, 15, S_CREAM)
    cv.px(19, 15, S_CREAM)
    cv.px(12, 21, S_CREAM)
    cv.px(19, 21, S_CREAM)
    # Clock hands set to 10:10 (`I0` / `R_DK`)
    cv.px(15, 18, R_SCARLET)
    cv.px(14, 17, I0)
    cv.px(13, 16, I0)
    cv.px(16, 17, I0)
    cv.px(17, 16, I0)
    cv.px(18, 16, I1)

    # 5. Moulded Corbel Shelf (`x=6..25, y=24..25`) + Brass Pendulum & Twin Pine-Cone Weights (`y=26..30`)
    cv.hline(6, 25, 24, GOLD_PALE)
    cv.hline(6, 25, 25, W5)
    cv.hline(7, 25, 26, W1)
    # Chains & gleaming pine-cone weights + center golden pendulum bob
    for cx in (11, 19):
        cv.vline(cx, 26, 27, I6)
        cv.rect(cx, 28, cx + 1, 30, W7)
        cv.px(cx, 28, GOLD_HI)
    cv.vline(15, 26, 28, GOLD_PALE)
    cv.rect(15, 29, 16, 30, GOLD_HI)

    return cv.to_overlay_image()


def make_c54_addon_ski_rack_2x2() -> Image.Image:
    """`2x2` (`32x32`): Carved timber mountaineer wall/yard rack w/ skis, snowshoes, rope & ice-axe."""
    cv = GridCanvas(2, 2)

    # 1. Pegged Honey-Larch Timber Rack Frame (`x=2..29, y=7..29`) + Ground Shadow (`y=30`)
    cv.hline(3, 29, 30, C_DARK_WARM)
    # Horizontal top & bottom pegged cross-rails (`y=10..11` and `y=24..25`)
    for ry in (10, 24):
        cv.hline(2, 29, ry, W_HI)
        cv.hline(2, 29, ry + 1, W4)
    # Twin sturdy vertical timber uprights (`x=3..4` and `x=27..28, y=7..29`)
    for ux in (3, 27):
        cv.rect(ux, 7, ux + 1, 29, W6)
        cv.vline(ux, 7, 29, GOLD_PALE)
        cv.vline(ux + 1, 8, 29, W3)
        cv.px(ux + 2, 11, SHD)
        cv.px(ux + 2, 25, SHD)

    # 2. Pair 1: Tall Waxed Hickory & Scarlet-Racing-Stripe Alpine Skis (`x=6..11, y=2..29`)
    cv.px(7, 2, GOLD_PALE)
    cv.px(10, 2, GOLD_PALE)
    cv.hline(6, 7, 3, W_HI)
    cv.hline(9, 10, 3, W_HI)
    for y in range(4, 29):
        cv.px(6, y, GOLD_PALE if y < 14 else W_HI)
        cv.px(7, y, R_SCARLET if y in (7, 8, 20, 21) else W6)
        cv.px(8, y, SHD)
        cv.px(9, y, W_HI if y < 14 else W8)
        cv.px(10, y, R_HI if y in (7, 8, 20, 21) else W5)
    # Leather & brass cable bindings at `y=15..17`
    cv.rect(6, 15, 10, 17, I1)
    cv.px(7, 16, GOLD_HI)
    cv.px(10, 16, GOLD_HI)

    # 3. Woven Ash-Wood Teardrop Snowshoe Pair (`x=13..19, y=12..27`)
    cv.hline(14, 18, 12, GOLD_PALE)
    cv.vline(13, 13, 22, W_HI)
    cv.vline(19, 13, 22, W4)
    cv.hline(14, 18, 23, W7)
    cv.vline(16, 24, 27, W5)  # snowshoe tail
    for wy in range(13, 23):
        for wx in range(14, 19):
            cv.px(wx, wy, S_PINE_END if (wx + wy) % 2 == 0 else W5)
    cv.hline(14, 18, 17, R_MD)  # leather boot strap

    # 4. Coiled Hemp Climbing Rope (`x=14..19, y=4..10`) hung on upper peg!
    cv.hline(15, 18, 4, GOLD_PALE)
    cv.vline(14, 5, 9, GOLD_PALE)
    cv.vline(19, 5, 9, W6)
    cv.hline(15, 18, 10, W7)
    cv.rect(15, 5, 18, 9, W_HI)
    cv.rect(16, 6, 17, 8, W2)  # hollow center of rope coil

    # 5. Mountaineer's Forged Steel Ice-Axe & Bamboo Ski Poles (`x=21..26, y=4..29`)
    # Curved steel pick & adze head (`x=20..26, y=5..7`)
    cv.hline(20, 26, 5, S_WHT)
    cv.hline(21, 25, 6, I6)
    cv.px(20, 6, I8)   # curved ice pick tip!
    cv.px(26, 6, I3)   # flat snow adze!
    # Ash ice-axe shaft (`x=23, y=7..26`) + steel spike (`y=27..28`)
    cv.vline(23, 7, 26, W8)
    cv.vline(22, 7, 25, GOLD_PALE)
    cv.vline(23, 27, 28, S_WHT)
    # Ski pole with snow basket (`x=25, y=8..29`)
    cv.vline(25, 8, 29, S_LIME)
    cv.px(25, 8, R_SCARLET)
    cv.hline(24, 26, 26, I1)

    return cv.to_overlay_image()


def make_c54_chimney_alpine_hearth_2x2() -> Image.Image:
    """`2x2` (`32x32`): Mountain stone hearth chimney stack w/ Tyrolean slate snow-cap hood & smoke."""
    cv = GridCanvas(2, 2)

    # 1. Curling Pale Hearth Smoke Wisps (`y=1..6, x=13..24`)
    smoke_pts = [
        (18, 1, S_WHT), (19, 1, S_CREAM),
        (16, 2, S_WHT), (17, 2, S_CREAM), (18, 2, I8),
        (14, 3, S_CREAM), (15, 3, S_WHT), (16, 3, I7),
        (13, 4, S_WHT), (14, 4, I8), (15, 4, I6),
        (15, 5, S_CREAM), (16, 5, I7),
    ]
    for sx, sy, sc in smoke_pts:
        cv.px(sx, sy, sc)

    # 2. Overhanging Flat Alpine Slate Snow-Cap Hood (*Kaminhut*, `x=6..25, y=6..10`)
    cv.hline(8, 23, 6, S_CREAM)
    cv.hline(7, 24, 7, I7)
    cv.hline(6, 25, 8, I4)
    cv.hline(6, 25, 9, I1)
    # 4 corner stone piers + warm glowing hearth flue draft between them (`y=10..13`)
    cv.rect(8, 10, 23, 13, I0)
    for px0, col_hi in ((8, I7), (21, I4)):
        cv.rect(px0, 10, px0 + 2, 13, col_hi)
    # Subtle warm hearth glow inside flue throat (`x=14..17, y=11..12`)
    cv.hline(14, 17, 12, TER1)
    cv.hline(15, 16, 11, GOLD_HI)

    # 3. Heavy Notched Larch Timber Collar-Tie Band (`x=7..24, y=14..16`)
    cv.hline(7, 24, 14, GOLD_PALE)
    cv.hline(7, 24, 15, W7)
    cv.hline(7, 24, 16, W2)

    # 4. Battered Highland Granite & River-Boulder Chimney Stack (`x=6..25, y=17..29`)
    for y in range(17, 30):
        widen = 1 if y >= 23 else 0
        xa, xb = 7 - widen, 24 + widen
        for x in range(xa, xb + 1):
            is_mortar = (y in (20, 24, 28)) or ((x + (y // 4) * 3) % 5 == 0)
            if x == xa:
                col = S_CREAM if not is_mortar else I5
            elif x >= xb - 1:
                col = I1 if x == xb else I2
            elif is_mortar:
                col = I2
            else:
                v = (x * 3 + y * 5) % 6
                col = I8 if v == 0 else (S_WARM1 if v == 1 else (I7 if v in (2, 3) else I5))
            cv.px(x, y, col)
        cv.px(xb + 1, y, SHD)

    # Stepped lead/stone roof flashing skirt (`x=5..26, y=29..30`)
    cv.hline(5, 26, 29, I4)
    cv.hline(6, 27, 30, SHD)

    return cv.to_overlay_image()


def make_c54_sign_cowbell_1x1() -> Image.Image:
    """`1x1` (`16x16`): Wrought-iron bracket w/ embroidered red leather strap & brass Alpine cowbell."""
    cv = GridCanvas(1, 1)

    # 1. Wrought-iron scroll wall bracket (`x=1..14, y=1..4`)
    cv.vline(1, 1, 6, I0)
    cv.hline(2, 13, 2, I1)
    cv.hline(3, 12, 1, I4)
    cv.px(14, 2, GOLD_HI)
    cv.px(4, 3, I2)

    # 2. Embroidered Scarlet Leather Alpine Collar Strap (*Treichel* strap, `x=6..9, y=3..7`)
    cv.rect(6, 3, 9, 7, R_SCARLET)
    cv.vline(9, 3, 7, R_DK)
    # Tiny white Alpine edelweiss cross-stitch on red strap!
    cv.px(7, 5, S_WHT)
    cv.px(8, 5, GOLD_PALE)

    # 3. Flared Hammered Brass Cowbell Body (`x=4..11, y=7..13`) + Clapper (`y=14`)
    cv.hline(5, 10, 7, GOLD_PALE)
    cv.rect(5, 8, 10, 9, GOLD_HI)
    cv.rect(4, 10, 11, 12, GOLD_HI)
    # Sunlit left brass reflection & warm bronze right shade
    cv.vline(5, 8, 12, S_WHT)
    cv.vline(4, 10, 12, GOLD_PALE)
    cv.vline(10, 8, 12, W8)
    cv.vline(11, 10, 12, W5)
    cv.hline(4, 11, 13, W3)
    # Iron/bronze clapper ball hanging out bottom (`x=7..8, y=13..14`) + crisp shadow
    cv.rect(7, 13, 8, 14, GOLD_PALE)
    cv.px(8, 14, W4)
    cv.vline(12, 9, 13, C_DARK_WARM)

    return cv.to_overlay_image()


def make_c54_addon_firewood_veranda_3x2() -> Image.Image:
    """`3x2` (`48x32`): Covered split-larch shake firewood log veranda w/ notched posts & lantern."""
    cv = GridCanvas(3, 2)

    # 1. Sloped 3/4 Split-Larch Shake Lean-To Roof (`x=2..45, y=2..11`)
    cv.hline(3, 44, 2, W2)
    cv.hline(3, 44, 3, GOLD_PALE)
    for y in range(4, 11):
        xa = 2 if y >= 6 else 3
        xb = 45 if y >= 6 else 44
        for x in range(xa, xb + 1):
            seam = (x + (y // 3) * 2) % 5 == 0
            if y == 10:
                col = W1
            elif seam:
                col = W3
            elif x < 24:
                col = W_HI if (x + y) % 3 == 0 else W8
            else:
                col = W7 if (x + y) % 3 == 0 else W5
            cv.px(x, y, col)
        cv.px(xa, y, W1)
        cv.px(xb, y, W0)
    # Boulder weights on shake veranda roof (`x=9..12` and `x=33..36, y=5..7`)
    for bx in (9, 33):
        cv.hline(bx + 1, bx + 2, 5, S_WHT)
        cv.rect(bx, 6, bx + 3, 7, I7)
        cv.px(bx + 3, 7, I2)

    # 2. Chamfered Eave Beam (`y=11..12`) + Three Carved Larch Veranda Posts (`x=3..4, 23..24, 43..44`)
    cv.hline(2, 45, 11, GOLD_PALE)
    cv.hline(2, 45, 12, W5)
    # Deep recessed shadow inside firewood shelter (`x=5..42, y=13..28`)
    cv.rect(5, 13, 42, 28, W1)

    for px0 in (3, 23, 43):
        cv.rect(px0, 12, px0 + 1, 29, W7)
        cv.vline(px0, 12, 29, GOLD_PALE)
        cv.vline(px0 + 1, 13, 29, W3)
        # Diagonal knee-braces at top of posts (`y=13..15`)
        if px0 < 40:
            cv.px(px0 + 2, 13, W_HI)
            cv.px(px0 + 3, 13, W6)
            cv.px(px0 + 2, 14, W6)

    # 3. Left Bay (`x=6..21, y=16..28`): Dense Cross-Stacked Split Alpine Pine Firewood End-Grains!
    for row_i, ly in enumerate((25, 22, 19, 16)):
        for lx in range(6 + (row_i % 2), 20, 3):
            cv.rect(lx, ly, lx + 2, ly + 2, S_PINE_END)
            cv.px(lx, ly, S_WHT)
            cv.px(lx + 1, ly + 1, W8)  # heartwood pith
            cv.vline(lx + 2, ly, ly + 2, W5)
            cv.hline(lx, lx + 2, ly + 2, W2)

    # 4. Right Bay (`x=26..41`): Hanging Warm Storm Lantern (`x=28..31, y=13..19`) + Lower Log Stack (`y=21..28`)
    cv.vline(29, 13, 14, I1)
    cv.hline(28, 31, 15, I2)
    cv.rect(28, 16, 31, 18, GOLD_HI)
    cv.rect(29, 16, 30, 17, S_WHT)
    cv.hline(28, 31, 19, I1)

    for row_i, ly in enumerate((25, 22)):
        for lx in range(26 + (row_i % 2), 40, 3):
            cv.rect(lx, ly, lx + 2, ly + 2, S_PINE_END)
            cv.px(lx, ly, S_WHT)
            cv.vline(lx + 2, ly, ly + 2, W5)
            cv.hline(lx, lx + 2, ly + 2, W2)
    # Twine-bound kindling bundle resting on top of right log stack (`x=34..40, y=18..21`)
    cv.rect(34, 19, 40, 21, W8)
    cv.hline(34, 40, 19, GOLD_PALE)
    cv.vline(37, 19, 21, R_SCARLET)  # red cord tie!

    # 5. Raised Timber Deck Sill (`x=2..45, y=28..29`) + Ground Contact Shadow (`y=30`)
    cv.hline(2, 45, 28, W_HI)
    cv.hline(2, 45, 29, W3)
    cv.hline(3, 45, 30, C_DARK_WARM)

    return cv.to_overlay_image()


def make_c54_addon_pine_garland_2x1() -> Image.Image:
    """`2x1` (`32x16`): Swagged evergreen pine-bough eave garland w/ scarlet bows & white edelweiss."""
    cv = GridCanvas(2, 1)

    # Twin swagged evergreen pine-bough arcs (`x=2..15` and `x=16..29, y=2..11`)
    for x in range(2, 30):
        local_x = (x - 2) % 14
        sag = int(round(3.2 * (1.0 - abs(local_x - 6.5) / 6.5)))
        y_top = 2 + sag
        y_bot = y_top + 4
        for y in range(y_top, y_bot + 1):
            needle = (x * 3 + y * 5) % 5
            if y == y_top:
                col = G6 if needle in (0, 2) else G4
            elif y == y_bot:
                col = G0
            else:
                col = G5 if needle == 0 else (G3 if needle in (1, 2) else G1)
            cv.px(x, y, col)
        cv.px(x, y_bot + 1, C_DARK_WARM)

    # Three Scarlet Alpine Ribbon Bows (`x=2..4`, `x=15..16`, `x=27..29`) + Hanging Ribbon Tails!
    for bx in (3, 15, 28):
        cv.rect(bx - 1, 2, bx + 1, 4, R_SCARLET)
        cv.px(bx, 3, R_HI)
        cv.vline(bx - 1, 5, 8, R_SCARLET)
        cv.vline(bx + 1, 5, 7, R_MD)

    # Crisp White Alpine Edelweiss Blossoms & Golden Pine Cones nestled in boughs!
    for ex, ey in ((9, 6), (22, 6)):
        cv.px(ex, ey, GOLD_HI)
        cv.px(ex - 1, ey, S_WHT)
        cv.px(ex + 1, ey, S_WHT)
        cv.px(ex, ey - 1, S_WHT)
        cv.px(ex, ey + 1, S_CREAM)
    for cx, cy in ((6, 5), (12, 5), (19, 5), (25, 5)):
        cv.rect(cx, cy, cx, cy + 1, W8)
        cv.px(cx, cy, GOLD_PALE)

    return cv.to_overlay_image()


def author_c54_parts() -> list[Path]:
    """Author and strictly verify all 6 `c54_*` signature Alpine & Highland 16px parts."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    for stale in PARTS_DIR.glob("*.png"):
        stale.unlink()

    specs: list[tuple[str, Image.Image, bool]] = [
        ("c54_crown_cuckoo_pediment_2x2.png", make_c54_crown_cuckoo_pediment_2x2(), True),
        ("c54_addon_ski_rack_2x2.png", make_c54_addon_ski_rack_2x2(), True),
        ("c54_chimney_alpine_hearth_2x2.png", make_c54_chimney_alpine_hearth_2x2(), True),
        ("c54_sign_cowbell_1x1.png", make_c54_sign_cowbell_1x1(), True),
        ("c54_addon_firewood_veranda_3x2.png", make_c54_addon_firewood_veranda_3x2(), True),
        ("c54_addon_pine_garland_2x1.png", make_c54_addon_pine_garland_2x1(), True),
    ]
    saved: list[Path] = []
    for fname, im, chk_dark in specs:
        saved.append(save_verified_part(im, PARTS_DIR / fname, check_dark0=chk_dark))
    return saved


# =============================================================================
# PART B — ASSEMBLE EXACTLY 20 DIVERSE ALPINE CHALETS, RANGER LODGES & REFUGES
# =============================================================================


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
    slab_variants: list[str],
    *,
    west_parapet: bool = True,
    east_parapet: bool = True,
    south_parapet: bool = True,
) -> list[dict[str, Any]]:
    """Stamp a stone-parapet flat/turf/shingle roof volume (`x0..x0+w-1`).

    Anti-Prosecutor Rule 5:
    - When `south_parapet=True`, `deck_rows >= 2` guarantees >=24px visible 3/4 roof deck!
    - When `south_parapet=False` (above `_alpine_eave_span` or `_turf_log_eave_span`),
      `deck_rows >= 1` guarantees >=16–32px visible 3/4 roof deck!
    """
    assert w >= 3 and deck_rows >= 1
    if south_parapet:
        assert deck_rows >= 2, "south_parapet=True requires deck_rows >= 2 (>=24px visible 3/4 deck)"
    x1 = x0 + w - 1
    y_south = y_north + deck_rows
    n_var = len(slab_variants)

    stamps: list[dict[str, Any]] = [
        {"part": "rd_parapet_north_nw_1x1" if west_parapet else "rd_parapet_north_m_1x1", "x": x0, "y": y_north},
        *[{"part": "rd_parapet_north_m_1x1", "x": cx, "y": y_north} for cx in range(x0 + 1, x1)],
        {"part": "rd_parapet_north_ne_1x1" if east_parapet else "rd_parapet_north_m_1x1", "x": x1, "y": y_north},
        *[
            {"part": slab_variants[(cx * 3 + cy) % n_var], "x": cx, "y": cy}
            for cy in range(y_north + 1, y_south + 1)
            for cx in range(x0, x1 + 1)
        ],
    ]
    side_end = y_south if south_parapet else y_south + 1
    for cy in range(y_north + 1, side_end):
        if west_parapet:
            stamps.append({"part": "rd_parapet_west_1x1", "x": x0, "y": cy})
        if east_parapet:
            stamps.append({"part": "rd_parapet_east_1x1", "x": x1, "y": cy})

    if south_parapet:
        stamps.append({"part": "rd_parapet_south_sw_1x1" if west_parapet else "rd_parapet_south_m_1x1", "x": x0, "y": y_south})
        for cx in range(x0 + 1, x1):
            stamps.append({"part": "rd_parapet_south_m_1x1", "x": cx, "y": y_south})
        stamps.append({"part": "rd_parapet_south_se_1x1" if east_parapet else "rd_parapet_south_m_1x1", "x": x1, "y": y_south})
    return stamps


def _alpine_eave_span(x0: int, y: int, w: int) -> list[dict[str, Any]]:
    return [{"part": "c31_alpine_eave_beam_m", "x": cx, "y": y} for cx in range(x0, x0 + w)]


def _turf_log_eave_span(x0: int, y: int, w: int) -> list[dict[str, Any]]:
    return [{"part": "c22_turf_eave_log_m", "x": cx, "y": y} for cx in range(x0, x0 + w)]


def _patio_tiles(x0: int, y0: int, w: int, h: int) -> list[dict[str, Any]]:
    return [
        {
            "part": "tc2_courtyard_floor_mA" if (cx + cy) % 2 == 0 else "tc2_courtyard_floor_mB",
            "x": cx,
            "y": cy,
        }
        for cy in range(y0, y0 + h)
        for cx in range(x0, x0 + w)
    ]


def _tags(*extra: str) -> list[str]:
    return list(dict.fromkeys([*COMMON_ALPINE_TAGS, *extra]))


def build_20_alpine_highland_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    shingle_slabs = ["c31_roof_stone_shingle_a", "c31_roof_stone_shingle_b"]
    timber_slabs = ["c12_roof_timber_flat_a", "c12_roof_timber_flat_b"]
    turf_slabs = ["c22_slab_turf_green_a", "c22_slab_turf_green_b"]
    moss_slabs = ["c13_slab_moss_a", "c13_slab_moss_b"]
    slate_slabs = ["c11_slab_slate_a", "c11_slab_slate_b"]
    basalt_slabs = ["c21_slab_basalt_flat_a", "c21_slab_basalt_flat_b"]
    fort_slabs = ["c21_slab_fort_stone_a", "c21_slab_fort_stone_b"]

    # =========================================================================
    # 01. `c54_trailhead_timber_shelter` — 등산로 입구 소형 통나무 대피소 (6x6, small)
    #     Compact 6×6 Trailhead Timber Shelter: split-shingle pitched roof,
    #     mountain stone snow-cap hearth chimney, pine garland & ski/snowshoe rack!
    # =========================================================================
    buildings.append({
        "id": "c54_trailhead_timber_shelter",
        "name": "등산로 입구 소형 통나무 대피소",
        "enName": "Compact 6×6 Trailhead Timber Shelter",
        "description": "석판 눈지붕 화덕 굴뚝이 솟은 너와 맞배지붕 아래 솔가지 갈란드와 나무 스키·설피 거치대가 비치된 아담한 6×6 등산로 입구 통나무 대피소.",
        "cat": "town",
        "interior": ["house", "storeroom"],
        "tags": _tags(
            "등산로대피소", "소형대피소", "산길쉼터", "통나무오두막", "스키거치대", "비박소",
            "trailhead-shelter", "compact-shelter", "bivouac-hut", "hiker-cabin", "ski-rack",
        ),
        "width": 6,
        "height": 6,
        "stamps": [
            {
                "macro": "ridge_span",
                "x": 0, "y": 1, "w": 6,
                "left": "lf_roof_shingle_l",
                "mids": ["lf_roof_shingle_mA", "lf_roof_shingle_mB"],
                "right": "lf_roof_shingle_r",
            },
            {"part": "c54_chimney_alpine_hearth_2x2", "x": 0, "y": 0},
            {
                "macro": "band_span",
                "x": 0, "y": 3, "w": 6,
                "left": "wt_band_l",
                "mids": ["wt_band_m"],
                "right": "wt_band_r",
            },
            {"part": "c54_addon_pine_garland_2x1", "x": 2, "y": 3},
            {
                "macro": "wall_span",
                "x": 0, "y": 4, "w": 6,
                "left": "wt_wall_cobble1f_l",
                "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
                "right": "wt_wall_cobble1f_r",
            },
            {"part": "c31_sign_pine_ranger_1x1", "x": 0, "y": 4},
            {"part": "tc_win_amber_lit", "x": 1, "y": 4},
            {"part": "cavity_single_1x2", "x": 2, "y": 4},
            {"part": "addon_lantern_lit", "x": 3, "y": 4},
            {"part": "c54_addon_ski_rack_2x2", "x": 4, "y": 4},
        ],
        "doorEvents": [_single_oak_door(2, 4)],
    })

    # =========================================================================
    # 02. `c54_shepherds_meadow_hut` — 고원 목초지 양치기 산막 (7x6, medium)
    #     Shepherd's High-Meadow Hut: stepped turf-sod cabin (`x=0..3`) with brass
    #     cowbell sign + recessed right (`x=4..6`) open timber sheepfold & hay bales!
    # =========================================================================
    buildings.append({
        "id": "c54_shepherds_meadow_hut",
        "name": "고원 목초지 양치기 산막",
        "enName": "Shepherd's High-Meadow Hut",
        "description": "들꽃 풀뗏장 지붕과 황동 카우벨 간판이 걸린 돌담 양치기 산막 옆으로, 한 칸 물러선 개방형 양우리 헛간과 건초더미가 이어진 7×6 고원 목초지 산막.",
        "cat": "town",
        "interior": ["house", "stable"],
        "tags": _tags(
            "양치기산막", "고원목장", "목동오두막", "뗏장지붕", "카우벨", "양우리",
            "shepherd-hut", "meadow-cabin", "pasture-hut", "turf-roof", "sheepfold",
        ),
        "width": 7,
        "height": 6,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 3, "y": 3},
            # Recessed Right 3w Open Sheepfold Shelter (`x=4..6, y=0..4`, baseline `y=4` — 1 tile north!)
            *_flat_parapet_deck(4, 0, 3, 1, shingle_slabs, west_parapet=False, south_parapet=False),
            *_alpine_eave_span(4, 2, 3),
            {
                "macro": "wall_span",
                "x": 4, "y": 3, "w": 3,
                "left": "wt_wall_clap2f_mA",
                "mids": ["wt_wall_clap2f_mB"],
                "right": "wt_wall_clap2f_r",
            },
            {"part": "c10_addon_open_stall_bay_3x2", "x": 4, "y": 3},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 3},
            *_patio_tiles(4, 5, 3, 1),
            {"part": "c10_addon_hay_bales_2x1", "x": 4, "y": 5},

            # Forward Left 4w Wildflower Turf-Sod Shepherd Hut (`x=0..3, y=0..5`, baseline `y=5`)
            *_flat_parapet_deck(0, 1, 4, 1, turf_slabs, south_parapet=False),
            {"part": "c43_chimney_rustic_log_1x2", "x": 1, "y": 0},
            {"part": "tc2_roof_fern_2w", "x": 2, "y": 1},
            *_turf_log_eave_span(0, 3, 4),
            {
                "macro": "wall_span",
                "x": 0, "y": 4, "w": 4,
                "left": "mc_wall_field1f_l",
                "mids": ["mc_wall_field1f_mA", "mc_wall_field1f_mB"],
                "right": "mc_wall_field1f_r",
            },
            {"part": "c54_sign_cowbell_1x1", "x": 0, "y": 4},
            {"part": "cavity_single_1x2", "x": 1, "y": 4},
            {"part": "tg_win_cottage_shutter_2w", "x": 2, "y": 4},
        ],
        "doorEvents": [_single_oak_door(1, 4)],
    })

    # =========================================================================
    # 03. `c54_woodcarver_cuckoo_chalet` — 뻐꾸기시계 목각 장인 샬레 (9x8, large)
    #     Woodcarver's Cuckoo-Clock Chalet (Featured GIF!): 2-story Alpine chalet
    #     crowned w/ `c54_crown_cuckoo_pediment_2x2`, geranium balcony & woodshop wing!
    # =========================================================================
    buildings.append({
        "id": "c54_woodcarver_cuckoo_chalet",
        "name": "뻐꾸기시계 목각 장인 샬레",
        "enName": "Woodcarver's Cuckoo-Clock Chalet",
        "description": "정교한 조각 뻐꾸기시계 박공 페디먼트가 지붕 중앙을 장식하고, 제라늄 조각 발코니와 목공예 진열창·목재 작업 별채가 어우러진 9×8 알프스 목각 장인 샬레.",
        "cat": "town",
        "interior": ["carpentry", "shop", "house"],
        "tags": _tags(
            "뻐꾸기시계", "목각공방", "시계장인", "목공예점", "조각샬레", "스위스샬레",
            "cuckoo-clock", "woodcarver", "clockmaker-chalet", "alpine-craft", "toyshop",
        ),
        "width": 9,
        "height": 8,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 5, "y": 3},
            {"part": "bg_wall_slate1f_mA", "x": 5, "y": 5},
            # Recessed Right 3w Woodcarver Lumber & Lathe Annex (`x=6..8, y=2..6`, baseline `y=6` — 1 tile north!)
            *_flat_parapet_deck(6, 2, 3, 1, shingle_slabs, west_parapet=False, south_parapet=False),
            *_alpine_eave_span(6, 4, 3),
            {
                "macro": "wall_span",
                "x": 6, "y": 5, "w": 3,
                "left": "nr_wall_plank2f_mA",
                "mids": ["nr_wall_plank2f_mB"],
                "right": "nr_wall_plank2f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 5},
            {"part": "tc_win_casement_lit_1w", "x": 7, "y": 5},
            {"part": "c54_sign_cowbell_1x1", "x": 8, "y": 5},
            *_patio_tiles(6, 7, 3, 1),
            {"part": "c31_addon_wood_chop_2x1", "x": 6, "y": 7},

            # Forward Left 6w 2-Story Cuckoo-Clock Chalet (`x=0..5, y=0..7`, baseline `y=7`)
            {
                "macro": "ridge_span",
                "x": 0, "y": 0, "w": 6,
                "left": "lf_roof_shingle_l",
                "mids": ["lf_roof_shingle_mA", "lf_roof_shingle_mB"],
                "right": "lf_roof_shingle_r",
            },
            {"part": "c43_chimney_rustic_log_1x2", "x": 0, "y": 0},
            {"part": "c54_crown_cuckoo_pediment_2x2", "x": 2, "y": 0},
            {
                "macro": "wall_span",
                "x": 0, "y": 3, "w": 6,
                "left": "nr_wall_plank2f_l",
                "mids": ["nr_wall_plank2f_mA", "nr_wall_plank2f_mB"],
                "right": "nr_wall_plank2f_r",
            },
            {"part": "tc_win_casement_lit_2w", "x": 1, "y": 3},
            {"part": "c07_sign_guild_crest_1x1", "x": 3, "y": 3},
            {"part": "tc_win_casement_lit_1w", "x": 4, "y": 3},
            {
                "macro": "band_span",
                "x": 0, "y": 5, "w": 6,
                "left": "nr_band_oak_l",
                "mids": ["nr_band_oak_m"],
                "right": "nr_band_oak_r",
            },
            {"part": "c31_balcony_carved_2x1", "x": 1, "y": 5},
            {"part": "c54_addon_pine_garland_2x1", "x": 3, "y": 5},
            {
                "macro": "wall_span",
                "x": 0, "y": 6, "w": 6,
                "left": "nr_wall_stone1f_l",
                "mids": ["nr_wall_stone1f_mA", "nr_wall_stone1f_mB"],
                "right": "nr_wall_stone1f_r",
            },
            {"part": "c28_sign_axe_pine_1x1", "x": 0, "y": 6},
            {"part": "c45_win_toyshop_display_2w", "x": 1, "y": 6},
            {"part": "cavity_arch_2x2", "x": 3, "y": 6},
            {"part": "addon_lantern_lit", "x": 5, "y": 6},
        ],
        "doorEvents": [_arch_iron_door(3, 6)],
    })

    # =========================================================================
    # 04. `c54_alpine_cheese_dairy` — 알프스 치즈·우유 낙농 공방 (10x8, large)
    #     Alpine Cheese & Milk Dairy: Reverse-L (`SD1`) w/ Recessed Left 4w cool
    #     moss-slab cheese cellar (`24px` deck) + Forward Right 6w wide chalet gable!
    # =========================================================================
    buildings.append({
        "id": "c54_alpine_cheese_dairy",
        "name": "알프스 치즈·우유 낙농 공방",
        "enName": "Alpine Cheese & Milk Dairy",
        "description": "서늘한 이끼 슬래브 평지붕 치즈 숙성고 좌측 익랑과 넓은 6폭 백회·목골 박공 낙농 본채가 맞물리고, 카우벨 간판과 숙성 치즈 선반·우유 통이 놓인 10×8 유제품 공방.",
        "cat": "town",
        "interior": ["shop", "workshop"],
        "tags": _tags(
            "치즈공방", "낙농장", "우유상점", "유제품", "치즈숙성고", "카우벨상점",
            "cheese-dairy", "milk-creamery", "alpine-dairy", "cheese-cellar", "cowbell",
        ),
        "width": 10,
        "height": 8,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 4, "y": 4},
            {"part": "bg_wall_slate1f_mA", "x": 4, "y": 6},
            # Recessed Left 4w Cool Mossy-Slab Cheese Aging Cellar (`x=0..3, y=1..6`, 24px deck, baseline `y=6`)
            *_flat_parapet_deck(0, 1, 4, 2, moss_slabs, west_parapet=True, east_parapet=False),
            {
                "macro": "band_span",
                "x": 0, "y": 4, "w": 4,
                "left": "mc_band_l",
                "mids": ["mc_band_m"],
                "right": "mc_band_m",
            },
            {
                "macro": "wall_span",
                "x": 0, "y": 5, "w": 4,
                "left": "mc_wall_field1f_l",
                "mids": ["mc_wall_field1f_mA", "mc_wall_field1f_mB"],
                "right": "mc_wall_field1f_mB",
            },
            {"part": "mc_win_cellar_grate_1w", "x": 1, "y": 5},
            {"part": "mc_win_cellar_grate_1w", "x": 2, "y": 5},
            {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 4},
            *_patio_tiles(0, 7, 4, 1),
            {"part": "c29_addon_cheese_rack_2x1", "x": 0, "y": 7},
            {"part": "c30_addon_wash_tubs_2x1", "x": 2, "y": 7},

            # Forward Right 6w Wide Storybook Alpine Dairy Gable (`x=4..9, y=0..7`, baseline `y=7`)
            {"part": "lf_gable_ridge_6w", "x": 4, "y": 0},
            {"part": "c54_chimney_alpine_hearth_2x2", "x": 4, "y": 0},
            {"part": "lf_gable_tympanum_6w", "x": 4, "y": 3},
            {"part": "lf_win_attic_oculus_2w", "x": 6, "y": 3},
            {
                "macro": "wall_span",
                "x": 4, "y": 6, "w": 6,
                "left": "ci_wall_plaster1f_l",
                "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"],
                "right": "ci_wall_plaster1f_r",
            },
            {"part": "c54_sign_cowbell_1x1", "x": 4, "y": 6},
            {"part": "cavity_arch_2x2", "x": 5, "y": 6},
            {"part": "ci_win_green_flowerbox_2w", "x": 7, "y": 6},
            {"part": "addon_lantern_lit", "x": 9, "y": 6},
        ],
        "doorEvents": [_arch_iron_door(5, 6)],
    })

    # =========================================================================
    # 05. `c54_ranger_watchtower_lodge` — 산악 레인저 감시탑 산장 (11x9, large)
    #     Mountain Ranger Watchtower Lodge (`cat: "castle"`): Forward-Left 4w 3-story
    #     slate-gable & balcony lookout tower + Recessed-Right 7w boulder-shingle hall!
    # =========================================================================
    buildings.append({
        "id": "c54_ranger_watchtower_lodge",
        "name": "산악 레인저 감시탑 산장",
        "enName": "Mountain Ranger Watchtower Lodge",
        "description": "급경사 청석 박공과 조각 목조 전망 발코니·총안이 갖춰진 좌측 전진 3층 감시탑 옆으로, 돌누름 너와 평지붕 레인저 작전 본부가 맞물린 11×9 산악 경비 산장.",
        "cat": "castle",
        "interior": ["guard_room", "house"],
        "tags": _tags(
            "레인저산장", "산악감시탑", "산불감시소", "국경수비대", "경비망루", "산림초소",
            "ranger-watchtower", "lookout-tower", "mountain-patrol", "guard-lodge", "forestry-hq",
        ),
        "width": 11,
        "height": 9,
        "stamps": [
            # Recessed Right 7w Boulder-Shingle Ranger Briefing Hall (`x=4..10, y=1..7`, baseline `y=7` — 1 tile north!)
            *_flat_parapet_deck(4, 2, 7, 2, shingle_slabs, west_parapet=False),
            {"part": "c21_roof_flagpole_1x2", "x": 6, "y": 1},
            {"part": "c54_chimney_alpine_hearth_2x2", "x": 8, "y": 1},
            *_alpine_eave_span(4, 5, 7),
            {
                "macro": "wall_span",
                "x": 4, "y": 6, "w": 7,
                "left": "wt_wall_cobble1f_mA",
                "mids": ["wt_wall_cobble1f_mB", "wt_wall_cobble1f_mA"],
                "right": "wt_wall_cobble1f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 4},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 6},
            {"part": "addon_lantern_lit", "x": 4, "y": 6},
            {"part": "cavity_double_2x2", "x": 5, "y": 6},
            {"part": "c54_addon_pine_garland_2x1", "x": 5, "y": 5},
            {"part": "wt_win_timber_lit_2w", "x": 8, "y": 6},
            {"part": "c31_sign_pine_ranger_1x1", "x": 10, "y": 6},
            # Walkable flagstone forecourt (`x=4..10, y=8`, keeping door lane `x=5..6` clear!)
            *_patio_tiles(4, 8, 7, 1),
            {"part": "c07_addon_notice_board_2x1", "x": 8, "y": 8},

            # Forward Left 4w 3-Story Granite & Timber Balcony Watchtower (`x=0..3, y=0..8`, baseline `y=8`)
            {"part": "nr_gable_cap_slate_4w", "x": 0, "y": 0},
            {"part": "nr_gable_front_slate_4w", "x": 0, "y": 2},
            {
                "macro": "wall_span",
                "x": 0, "y": 5, "w": 4,
                "left": "nr_wall_plank2f_l",
                "mids": ["nr_wall_plank2f_mA", "nr_wall_plank2f_mB"],
                "right": "nr_wall_plank2f_r",
            },
            {"part": "tc_win_twin_post_lit_2w", "x": 1, "y": 5},
            {"part": "c31_balcony_carved_2x1", "x": 1, "y": 6},
            {
                "macro": "wall_span",
                "x": 0, "y": 7, "w": 4,
                "left": "cf_wall_granite_l",
                "mids": ["cf_wall_granite_mA", "cf_wall_granite_mB"],
                "right": "cf_wall_granite_r",
            },
            {"part": "c31_sign_pine_ranger_1x1", "x": 0, "y": 7},
            {"part": "c34_win_bastion_slits_2x2", "x": 1, "y": 7},
        ],
        "doorEvents": [_double_oak_door(5, 6)],
    })

    # =========================================================================
    # 06. `c54_ski_mountaineer_refuge` — 목골조 스키·산악인 대피 산장 (10x8, large)
    #     Timber-Framed Ski & Mountaineer Refuge: `026`-lineage stepped boulder-shingle
    #     flat roof w/ rescue signal brazier, half-timber 2F, ski rack & sled annex!
    # =========================================================================
    buildings.append({
        "id": "c54_ski_mountaineer_refuge",
        "name": "목골조 스키·산악인 대피 산장",
        "enName": "Timber-Framed Ski & Mountaineer Refuge",
        "description": "조난 구조 봉화대와 눈지붕 화덕 굴뚝이 올랐고, 반목조 2층 본채 벽면에 스키·피켈 거치대와 우측 설상 썰매 보관 별채가 결합된 10×8 산악인 베이스캠프 산장.",
        "cat": "town",
        "interior": ["inn", "storeroom"],
        "tags": _tags(
            "스키산장", "산악인대피소", "등반베이스캠프", "반목조산장", "설산여관", "구조봉화",
            "ski-refuge", "mountaineer-lodge", "alpine-hut", "climber-refuge", "snow-camp",
        ),
        "width": 10,
        "height": 8,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 5, "y": 3},
            {"part": "bg_wall_slate1f_mA", "x": 5, "y": 5},
            # Recessed Right 4w Snow-Gear & Drying Annex (`x=6..9, y=2..6`, baseline `y=6` — 1 tile north!)
            *_flat_parapet_deck(6, 2, 4, 1, timber_slabs, west_parapet=False, south_parapet=False),
            *_alpine_eave_span(6, 4, 4),
            {
                "macro": "wall_span",
                "x": 6, "y": 5, "w": 4,
                "left": "wt_wall_clap2f_mA",
                "mids": ["wt_wall_clap2f_mB", "wt_wall_clap2f_mA"],
                "right": "wt_wall_clap2f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 5},
            {"part": "wt_win_timber_lit_2w", "x": 7, "y": 5},
            *_patio_tiles(6, 7, 4, 1),
            {"part": "c31_addon_sled_skis_2x1", "x": 7, "y": 7},

            # Forward Left 6w 2-Story Half-Timber & Boulder-Shingle Refuge (`x=0..5, y=0..7`, baseline `y=7`)
            *_flat_parapet_deck(0, 0, 6, 2, shingle_slabs),
            {"part": "c54_chimney_alpine_hearth_2x2", "x": 1, "y": 0},
            {"part": "c18_roof_beacon_brazier_2x2", "x": 4, "y": 0},
            {
                "macro": "wall_span",
                "x": 0, "y": 3, "w": 6,
                "left": "nr_wall_timber2f_l",
                "mids": ["nr_wall_timber2f_mA", "nr_wall_timber2f_mB"],
                "right": "nr_wall_timber2f_r",
            },
            {"part": "tc_win_casement_lit_2w", "x": 1, "y": 3},
            {"part": "tc_win_casement_lit_2w", "x": 3, "y": 3},
            {
                "macro": "band_span",
                "x": 0, "y": 5, "w": 6,
                "left": "tc_band_oak_l",
                "mids": ["tc_band_oak_m"],
                "right": "tc_band_oak_r",
            },
            {"part": "c54_addon_pine_garland_2x1", "x": 2, "y": 5},
            {
                "macro": "wall_span",
                "x": 0, "y": 6, "w": 6,
                "left": "tc_wall_stone1f_l",
                "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"],
                "right": "tc_wall_stone1f_r",
            },
            {"part": "c31_sign_pine_ranger_1x1", "x": 0, "y": 6},
            {"part": "tc_win_amber_lit", "x": 1, "y": 6},
            {"part": "cavity_arch_2x2", "x": 2, "y": 6},
            {"part": "c54_addon_ski_rack_2x2", "x": 4, "y": 6},
        ],
        "doorEvents": [_arch_iron_door(2, 6)],
    })

    # =========================================================================
    # 07. `c54_stone_plinth_highland_inn` — 석조 기단 고원 여관 (11x9, large)
    #     Stone-Plinth Highland Inn: T-front (`SD1`) w/ wide 11w hip-roof 2F inn
    #     on granite plinth + +1-south projecting 5w stone entrance vestibule!
    # =========================================================================
    buildings.append({
        "id": "c54_stone_plinth_highland_inn",
        "name": "석조 기단 고원 여관",
        "enName": "Stone-Plinth Highland Inn",
        "description": "쌍도머창이 솟은 우진각 목조 2층과 중후한 화강암 기단 본채 앞으로 5폭 현관 포치가 돌출되고, 우측에 지붕 덮인 장작 베란다가 딸린 11×9 고원 여행자 여관.",
        "cat": "town",
        "interior": ["inn", "tavern"],
        "tags": _tags(
            "고원여관", "석조기단여관", "산길여관", "숙박업소", "여행자숙소", "장작베란다",
            "highland-inn", "stone-plinth-inn", "mountain-inn", "travelers-lodge", "coaching-inn",
        ),
        "width": 11,
        "height": 9,
        "stamps": [
            # Main Recessed 11w 2-Story Hip-Roof Inn (`x=0..10, y=0..7`, baseline `y=7` — 1 tile north!)
            {
                "macro": "ridge_span",
                "x": 0, "y": 0, "w": 11,
                "left": "wt_roof_l",
                "mids": [
                    "wt_roof_mA", "wt_roof_mB", "wt_roof_mA", "wt_roof_mB",
                    "wt_roof_mA", "wt_roof_mB", "wt_roof_mA",
                ],
                "right": "wt_roof_r",
            },
            {"part": "c03_dormer_slate_oak_2x2", "x": 2, "y": 0},
            {"part": "c54_chimney_alpine_hearth_2x2", "x": 5, "y": 0},
            {"part": "c03_dormer_slate_oak_2x2", "x": 7, "y": 0},
            {
                "macro": "wall_span",
                "x": 0, "y": 3, "w": 11,
                "left": "nr_wall_plank2f_l",
                "mids": ["nr_wall_plank2f_mA", "nr_wall_plank2f_mB"],
                "right": "nr_wall_plank2f_r",
            },
            {"part": "c03_win_warm_hearth_2w", "x": 1, "y": 3},
            {"part": "c03_sign_inn_bed_1x1", "x": 3, "y": 3},
            {"part": "c54_crown_cuckoo_pediment_2x2", "x": 5, "y": 2},
            {"part": "c03_win_warm_hearth_2w", "x": 8, "y": 3},
            {
                "macro": "band_span",
                "x": 0, "y": 5, "w": 11,
                "left": "nr_band_oak_l",
                "mids": ["nr_band_oak_m"],
                "right": "nr_band_oak_r",
            },
            {"part": "c31_balcony_carved_2x1", "x": 1, "y": 5},
            {"part": "c31_balcony_carved_2x1", "x": 8, "y": 5},
            {
                "macro": "wall_span",
                "x": 0, "y": 6, "w": 11,
                "left": "cf_wall_granite_l",
                "mids": ["cf_wall_granite_mA", "cf_wall_granite_mB"],
                "right": "cf_wall_granite_r",
            },
            {"part": "cf_win_granite_2w", "x": 0, "y": 6},
            {"part": "cf_win_granite_2w", "x": 9, "y": 6},
            {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 5},
            {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 6},
            *_patio_tiles(0, 8, 3, 1),
            *_patio_tiles(8, 8, 3, 1),
            {"part": "c01_addon_firewood_2x1", "x": 0, "y": 8},
            {"part": "c03_addon_lantern_post_1x2", "x": 2, "y": 7},
            {"part": "c31_addon_wood_chop_2x1", "x": 8, "y": 8},

            # Forward +1-Tile-South Central 5w Granite Entrance Vestibule (`x=3..7, y=4..8`, baseline `y=8`)
            *_flat_parapet_deck(3, 4, 5, 1, shingle_slabs, south_parapet=False),
            *_alpine_eave_span(3, 6, 5),
            {"part": "c54_addon_pine_garland_2x1", "x": 4, "y": 6},
            {
                "macro": "wall_span",
                "x": 3, "y": 7, "w": 5,
                "left": "cf_wall_granite_pl",
                "mids": ["cf_wall_granite_pmA", "cf_wall_granite_pmB"],
                "right": "cf_wall_granite_pr",
            },
            {"part": "addon_lantern_lit", "x": 3, "y": 7},
            {"part": "cavity_double_2x2", "x": 4, "y": 7},
            {"part": "c54_sign_cowbell_1x1", "x": 6, "y": 7},
            {"part": "tc_win_amber_lit", "x": 7, "y": 7},
        ],
        "doorEvents": [_double_oak_door(4, 7)],
    })

    # =========================================================================
    # 08. `c54_covered_veranda_tavern` — 지붕 베란다 산악 맥주 주점 (11x7, large)
    #     Covered-Veranda Alpine Tavern: 8w shingle tavern w/ projecting +1-south
    #     walkable covered timber veranda (`x=2..5, y=4..6`) + right firewood veranda!
    # =========================================================================
    buildings.append({
        "id": "c54_covered_veranda_tavern",
        "name": "지붕 베란다 산악 맥주 주점",
        "enName": "Covered-Veranda Alpine Tavern",
        "description": "기둥식 나무 지붕 마루 베란다와 전구 줄조명이 정면을 반기고, 좌측 맥주통 야외석과 우측 지붕 덮인 통나무 장작 베란다가 이어진 11×7 산악 맥주 주점.",
        "cat": "town",
        "interior": ["tavern"],
        "tags": _tags(
            "산악주점", "베란다주점", "맥주홀", "통나무선술집", "비어가든", "장작주점",
            "alpine-tavern", "veranda-tavern", "beer-hall", "mountain-pub", "alehouse",
        ),
        "width": 11,
        "height": 7,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 7, "y": 4},
            # Recessed Right 3w Cellar & Covered Firewood Veranda Wing (`x=8..10, y=1..5`, veranda grounded at `y=6`!)
            *_flat_parapet_deck(8, 1, 3, 1, shingle_slabs, west_parapet=False, south_parapet=False),
            *_alpine_eave_span(8, 3, 3),
            {
                "macro": "wall_span",
                "x": 8, "y": 4, "w": 3,
                "left": "wt_wall_cobble1f_mA",
                "mids": ["wt_wall_cobble1f_mB"],
                "right": "wt_wall_cobble1f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 4},
            {"part": "c54_addon_firewood_veranda_3x2", "x": 8, "y": 5},

            # Main 8w Shingle Tavern Hall (`x=0..7, y=0..5`, veranda projecting +1-south to `y=6`!)
            {
                "macro": "ridge_span",
                "x": 0, "y": 0, "w": 8,
                "left": "lf_roof_shingle_l",
                "mids": ["lf_roof_shingle_mA", "lf_roof_shingle_mB", "lf_roof_shingle_mA", "lf_roof_shingle_mB"],
                "right": "lf_roof_shingle_r",
            },
            {"part": "c54_chimney_alpine_hearth_2x2", "x": 1, "y": 0},
            {"part": "c03_dormer_slate_oak_2x2", "x": 5, "y": 0},
            {
                "macro": "band_span",
                "x": 0, "y": 3, "w": 8,
                "left": "nr_band_oak_l",
                "mids": ["nr_band_oak_m"],
                "right": "nr_band_oak_r",
            },
            {
                "macro": "wall_span",
                "x": 0, "y": 4, "w": 8,
                "left": "wt_wall_cobble1f_l",
                "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
                "right": "wt_wall_cobble1f_r",
            },
            # Flanking windows sit cleanly outside `x=2..5` veranda posts (0px window clip!)
            {"part": "c03_win_warm_hearth_2w", "x": 0, "y": 4},
            {"part": "c03_win_warm_hearth_2w", "x": 6, "y": 4},
            *_patio_tiles(0, 6, 2, 1),
            *_patio_tiles(6, 6, 2, 1),
            {"part": "c03_addon_keg_rack_2x1", "x": 0, "y": 6},
            {"part": "c03_addon_tavern_table_2x1", "x": 6, "y": 6},
            # Projecting +1-tile-south Covered Timber Tavern Veranda (`x=2..5, y=4..6`)
            {"part": "tc2_deck_floor_l", "x": 2, "y": 5},
            {"part": "tc2_deck_floor_m", "x": 3, "y": 5},
            {"part": "tc2_deck_floor_m", "x": 4, "y": 5},
            {"part": "tc2_deck_floor_r", "x": 5, "y": 5},
            {"part": "cavity_double_2x2", "x": 3, "y": 4},
            {"part": "lf_veranda_roof_l", "x": 2, "y": 4},
            {"part": "lf_veranda_roof_mA", "x": 3, "y": 4},
            {"part": "lf_veranda_roof_mB", "x": 4, "y": 4},
            {"part": "lf_veranda_roof_r", "x": 5, "y": 4},
            {"part": "lf_veranda_post_l", "x": 2, "y": 4},
            {"part": "lf_veranda_post_r", "x": 5, "y": 4},
            {"part": "c03_sign_mug_1x1", "x": 2, "y": 4},
            {"part": "c46_addon_veranda_lights_3x1", "x": 2, "y": 4},
        ],
        "doorEvents": [_double_oak_door(3, 4)],
    })

    # =========================================================================
    # 09. `c54_waterwheel_timber_sawmill` — 수차 동력 고원 목재 제재소 (12x8, large)
    #     Waterwheel Timber Sawmill: 3-part industrial silhouette — Left 4w open
    #     lumber shed + Center-Forward 5w wood front-gable mill + Right 3w waterwheel!
    # =========================================================================
    buildings.append({
        "id": "c54_waterwheel_timber_sawmill",
        "name": "수차 동력 고원 목재 제재소",
        "enName": "Waterwheel Timber Sawmill",
        "description": "좌측 개방형 원목 적재 헛간과 중앙 5폭 목조 앞박공 제재 본동, 우측 계곡 급류를 받는 대형 목제 수차 수로동이 3단으로 결합된 12×8 고원 제재소.",
        "cat": "town",
        "interior": ["mill", "carpentry"],
        "tags": _tags(
            "고원제재소", "수차제재소", "물레방아목공소", "목재소", "원목가공소", "벌목제재소",
            "waterwheel-sawmill", "timber-mill", "lumber-mill", "carpentry-mill", "mountain-mill",
        ),
        "width": 12,
        "height": 8,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 4, "y": 5},
            {"part": "bg_wall_slate1f_mA", "x": 8, "y": 5},
            # Recessed Left 4w Open-Post Sawn Lumber Shed (`x=0..3, y=2..6`, baseline `y=6` — 1 tile north!)
            *_flat_parapet_deck(0, 2, 4, 1, timber_slabs, west_parapet=True, east_parapet=False, south_parapet=False),
            *_alpine_eave_span(0, 4, 4),
            {
                "macro": "wall_span",
                "x": 0, "y": 5, "w": 4,
                "left": "wt_wall_clap2f_l",
                "mids": ["wt_wall_clap2f_mA", "wt_wall_clap2f_mB"],
                "right": "wt_wall_clap2f_mB",
            },
            {"part": "c10_addon_open_stall_bay_3x2", "x": 0, "y": 5},
            {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 4},
            *_patio_tiles(0, 7, 4, 1),
            {"part": "c04_addon_lumber_logs_2x1", "x": 0, "y": 7},
            {"part": "c31_addon_wood_chop_2x1", "x": 2, "y": 7},

            # Recessed Right 3w Granite Millrace & Paddle Waterwheel Wing (`x=9..11, y=2..6`, wheel grounded at `y=7`!)
            *_flat_parapet_deck(9, 2, 3, 1, shingle_slabs, west_parapet=False, east_parapet=True, south_parapet=False),
            *_alpine_eave_span(9, 4, 3),
            {
                "macro": "wall_span",
                "x": 9, "y": 5, "w": 3,
                "left": "cf_wall_granite_mA",
                "mids": ["cf_wall_granite_mB"],
                "right": "cf_wall_granite_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 5},
            {"part": "c23_quay_pier_wall_2x1", "x": 9, "y": 7},
            {"part": "c04_waterwheel_side_2x3", "x": 10, "y": 5},

            # Forward Center 5w Steep Wood Front-Gable Millhouse (`x=4..8, y=0..7`, baseline `y=7`)
            {"part": "nr_gable_cap_wood_5w", "x": 4, "y": 0},
            {"part": "nr_gable_slope_wood_5w", "x": 4, "y": 2},
            {"part": "nr_gable_front_wood_5w", "x": 4, "y": 3},
            {
                "macro": "wall_span",
                "x": 4, "y": 6, "w": 5,
                "left": "wt_wall_cobble1f_l",
                "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
                "right": "wt_wall_cobble1f_r",
            },
            {"part": "c28_sign_axe_pine_1x1", "x": 4, "y": 6},
            {"part": "cavity_double_2x2", "x": 5, "y": 6},
            {"part": "wt_win_porthole_1w", "x": 7, "y": 6},
            {"part": "addon_lantern_lit", "x": 8, "y": 6},
        ],
        "doorEvents": [_double_oak_door(5, 6)],
    })

    # =========================================================================
    # 10. `c54_highland_iceaxe_forge` — 고원 대장간·피켈 단조 공방 (10x8, large)
    #     Highland Blacksmith & Ice-Axe Forge: fireproof basalt-slab main smithy w/
    #     blast furnace + alpine hearth chimneys & open side anvil/ice-axe bay!
    # =========================================================================
    buildings.append({
        "id": "c54_highland_iceaxe_forge",
        "name": "고원 대장간·피켈 단조 공방",
        "enName": "Highland Blacksmith & Ice-Axe Forge",
        "description": "용광로 연통과 석판 눈지붕 화덕 굴뚝이 나란히 솟은 현무암 단조 본동 옆으로, 모루 화덕과 갓 단조한 피켈·설산 장비 거치대가 놓인 개방형 작업장이 이어진 10×8 산악 대장간.",
        "cat": "town",
        "interior": ["workshop", "shop"],
        "tags": _tags(
            "고원대장간", "피켈공방", "산악대장간", "아이젠단조", "무기공방", "철공소",
            "highland-forge", "blacksmith", "iceaxe-forge", "mountain-smithy", "ironworks",
        ),
        "width": 10,
        "height": 8,
        "stamps": [
            # Recessed Right 4w Open Forge Arcade Annex (`x=6..9, y=2..6`, baseline `y=6` — 1 tile north!)
            *_flat_parapet_deck(6, 2, 4, 1, shingle_slabs, west_parapet=False, south_parapet=False),
            *_alpine_eave_span(6, 4, 4),
            {"part": "tc_arcade_forge_bay", "x": 6, "y": 5},
            {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 5},
            *_patio_tiles(6, 7, 4, 1),
            {"part": "c04_addon_anvil_forge_2x2", "x": 6, "y": 6},
            {"part": "c09_addon_weapon_rack_2x1", "x": 8, "y": 7},

            # Forward Left 6w Basalt & Timber Mountain Smithy (`x=0..5, y=0..7`, baseline `y=7`)
            *_flat_parapet_deck(0, 1, 6, 2, basalt_slabs),
            {"part": "cg_chimney_blast_furnace", "x": 1, "y": 0},
            {"part": "c54_chimney_alpine_hearth_2x2", "x": 3, "y": 0},
            *_alpine_eave_span(0, 4, 6),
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
                "left": "cf_wall_basalt_l",
                "mids": ["cf_wall_basalt_mA", "cf_wall_basalt_mB"],
                "right": "cf_wall_basalt_r",
            },
            {"part": "c04_sign_smithy_1x1", "x": 0, "y": 6},
            {"part": "c47_win_glass_furnace_2w", "x": 1, "y": 6},
            {"part": "cavity_arch_2x2", "x": 3, "y": 6},
            {"part": "addon_lantern_lit", "x": 5, "y": 6},
        ],
        "doorEvents": [_arch_iron_door(3, 6)],
    })

    # =========================================================================
    # 11. `c54_high_pass_bell_chapel` — 고갯마루 석조 종탑 예배당 (10x9, large)
    #     High-Pass Stone Bell Chapel: Recessed Left 7w mossy stone chapel nave
    #     + Forward +2-tile-south Protruding 4w 3-tier Stone Belfry (`x=6..9, y=0..8`)!
    # =========================================================================
    buildings.append({
        "id": "c54_high_pass_bell_chapel",
        "name": "고갯마루 석조 종탑 예배당",
        "enName": "High-Pass Stone Bell Chapel",
        "description": "눈보라 치는 고갯길에서 구원의 종을 울리는 우측 전진 3단 이끼 석조 종탑과 스테인드글라스 예배 본당·솔가지 현관 화환이 어우러진 10×9 고산 순례자 예배당.",
        "cat": "town",
        "interior": ["chapel"],
        "tags": _tags(
            "고산예배당", "고갯길성당", "종탑교회", "순례자쉼터", "산악수도원", "구원종탑",
            "high-pass-chapel", "bell-chapel", "mountain-church", "alpine-sanctuary", "belfry",
        ),
        "width": 10,
        "height": 9,
        "stamps": [
            # Recessed Left 7w Mossy Stone Chapel Nave (`x=0..6, y=1..6`, overlapping `x=6` cleanly under belfry!)
            {
                "macro": "ridge_span",
                "x": 0, "y": 1, "w": 7,
                "left": "mc_roof_l",
                "mids": ["mc_roof_mA", "mc_roof_mB", "mc_roof_mA"],
                "right": "mc_roof_r",
            },
            {"part": "c07_cross_finial_2x2", "x": 2, "y": 0},
            {
                "macro": "band_span",
                "x": 0, "y": 4, "w": 7,
                "left": "mc_band_l",
                "mids": ["mc_band_m"],
                "right": "mc_band_r",
            },
            {"part": "c54_addon_pine_garland_2x1", "x": 3, "y": 4},
            {
                "macro": "wall_span",
                "x": 0, "y": 5, "w": 7,
                "left": "mc_wall_field1f_l",
                "mids": ["mc_wall_field1f_mA", "mc_wall_field1f_mB"],
                "right": "mc_wall_field1f_r",
            },
            {"part": "mc_addon_ivy_wall_1x2", "x": 0, "y": 5},
            {"part": "c05_win_arcane_stained_2w", "x": 1, "y": 5},
            {"part": "cavity_arch_2x2", "x": 3, "y": 5},
            {"part": "c19_sign_hearth_cross_1x1", "x": 5, "y": 5},
            # Walkable sanctuary flagstone courtyard (`x=0..6, y=7..8`, keeping door approach `x=3..4` open!)
            *_patio_tiles(0, 7, 7, 2),
            {"part": "c05_addon_herb_planters_2x1", "x": 0, "y": 8},
            {"part": "c09_addon_brazier_2x1", "x": 5, "y": 8},
            # Hugging 2px AO seam shadow against protruding belfry West wall (`x=6`)
            {"part": "mc_ao_seam_left_1x6", "x": 6, "y": 1},

            # Forward +2-Tile Protruding Mossy Stone Belltower (`x=6..9, y=0..8`)
            {"part": "mc_belltower_base_4x3", "x": 6, "y": 6},
            {"part": "mc_belltower_shaft_4x2", "x": 6, "y": 4},
            {"part": "mc_belltower_top_4x4", "x": 6, "y": 0},
        ],
        "doorEvents": [_arch_iron_door(3, 5)],
    })

    # =========================================================================
    # 12. `c54_hunters_antler_lodge` — 사냥꾼 사슴뿔 트로피 산장 (10x8, large)
    #     Hunter's Antler Trophy Lodge: Forward Left 5w steep wood front-gable hall
    #     + Recessed Right 5w boulder-shingle smokehouse & covered firewood veranda!
    # =========================================================================
    buildings.append({
        "id": "c54_hunters_antler_lodge",
        "name": "사냥꾼 사슴뿔 트로피 산장",
        "enName": "Hunter's Antler Trophy Lodge",
        "description": "수사슴 뿔 트로피 방패 간판이 걸린 5폭 목조 앞박공 사냥꾼 회관 옆으로, 훈제실 화덕 굴뚝과 지붕 덮인 장작 베란다가 맞물린 10×8 수렵인 트로피 산장.",
        "cat": "town",
        "interior": ["tavern", "house"],
        "tags": _tags(
            "사냥꾼산장", "사슴뿔산장", "트로피홀", "수렵인회관", "훈제산장", "통나무주점",
            "hunters-lodge", "antler-lodge", "trophy-hall", "trapper-cabin", "gamekeeper",
        ),
        "width": 10,
        "height": 8,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 4, "y": 5},
            # Recessed Right 5w Boulder-Shingle Smokehouse & Firewood Veranda (`x=5..9, y=0..6`, veranda at `y=6..7`!)
            *_flat_parapet_deck(5, 1, 5, 2, shingle_slabs, west_parapet=False),
            {"part": "c54_chimney_alpine_hearth_2x2", "x": 7, "y": 0},
            *_alpine_eave_span(5, 4, 5),
            {
                "macro": "wall_span",
                "x": 5, "y": 5, "w": 5,
                "left": "wt_wall_clap2f_mA",
                "mids": ["wt_wall_clap2f_mB", "wt_wall_clap2f_mA"],
                "right": "wt_wall_clap2f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 3},
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 5},
            {"part": "wt_win_net_shutter_2w", "x": 8, "y": 5},
            *_patio_tiles(5, 7, 5, 1),
            {"part": "c54_addon_firewood_veranda_3x2", "x": 5, "y": 6},
            {"part": "c31_addon_wood_chop_2x1", "x": 8, "y": 7},

            # Forward Left 5w Steep Wood Front-Gable Trophy Hall (`x=0..4, y=0..7`, baseline `y=7`)
            {"part": "nr_gable_cap_wood_5w", "x": 0, "y": 0},
            {"part": "nr_gable_slope_wood_5w", "x": 0, "y": 2},
            {"part": "nr_gable_front_wood_5w", "x": 0, "y": 3},
            {
                "macro": "wall_span",
                "x": 0, "y": 6, "w": 5,
                "left": "wt_wall_cobble1f_l",
                "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
                "right": "wt_wall_cobble1f_r",
            },
            {"part": "c31_sign_antler_1x1", "x": 0, "y": 6},
            {"part": "cavity_arch_2x2", "x": 1, "y": 6},
            {"part": "c03_win_warm_hearth_2w", "x": 3, "y": 6},
        ],
        "doorEvents": [_arch_iron_door(1, 6)],
    })

    # =========================================================================
    # 13. `c54_herb_drying_apothecary` — 고산 약초 건조 약방 샬레 (9x8, large)
    #     Herb-Drying Alpine Apothecary: Reverse-L (`SD1` right-forward!) w/ Left
    #     turf-roof herb conservatory & drying rack + Right 2-story chalet apothecary!
    # =========================================================================
    buildings.append({
        "id": "c54_herb_drying_apothecary",
        "name": "고산 약초 건조 약방 샬레",
        "enName": "Herb-Drying Alpine Apothecary",
        "description": "에델바이스와 고산 약초를 말리는 2단 건조대·풀뗏장 온실이 좌측에 자리하고, 우측으로 전진한 2층 샬레 약방에 증류 연통과 포션 간판이 걸린 9×8 고산 약초방.",
        "cat": "town",
        "interior": ["shop", "workshop"],
        "tags": _tags(
            "고산약방", "약초샬레", "에델바이스", "약초건조장", "산악연금술", "약제상점",
            "alpine-apothecary", "herb-chalet", "herbalist-shop", "edelweiss", "potion-chalet",
        ),
        "width": 9,
        "height": 8,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 4, "y": 4},
            {"part": "bg_wall_slate1f_mA", "x": 4, "y": 6},
            # Recessed Left 4w Turf-Roof Herb-Drying Conservatory (`x=0..3, y=2..6`, baseline `y=6` — 1 tile north!)
            *_flat_parapet_deck(0, 2, 4, 1, turf_slabs, west_parapet=True, east_parapet=False, south_parapet=False),
            {"part": "c17_roof_herb_drying_2x1", "x": 1, "y": 2},
            *_turf_log_eave_span(0, 4, 4),
            {
                "macro": "wall_span",
                "x": 0, "y": 5, "w": 4,
                "left": "ci_wall_plaster1f_l",
                "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"],
                "right": "ci_wall_plaster1f_mB",
            },
            {"part": "ci_win_green_shutter_2w", "x": 2, "y": 5},
            {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 4},
            *_patio_tiles(0, 7, 4, 1),
            {"part": "c43_addon_herb_drying_rack_2x2", "x": 0, "y": 6},
            {"part": "c05_addon_herb_planters_2x1", "x": 2, "y": 7},

            # Forward Right 5w 2-Story Plaster & Timber Apothecary Chalet (`x=4..8, y=0..7`, baseline `y=7`)
            {
                "macro": "ridge_span",
                "x": 4, "y": 0, "w": 5,
                "left": "lf_roof_shingle_l",
                "mids": ["lf_roof_shingle_mA"],
                "right": "lf_roof_shingle_r",
            },
            {"part": "cg_chimney_alchemist_flue", "x": 7, "y": 0},
            {
                "macro": "wall_span",
                "x": 4, "y": 3, "w": 5,
                "left": "ci_wall_plaster2f_l",
                "mids": ["ci_wall_plaster2f_mA", "ci_wall_plaster2f_mB"],
                "right": "ci_wall_plaster2f_r",
            },
            {"part": "ci_win_green_flowerbox_2w", "x": 5, "y": 3},
            {"part": "c05_sign_potion_1x1", "x": 7, "y": 3},
            {
                "macro": "band_span",
                "x": 4, "y": 5, "w": 5,
                "left": "nr_band_oak_l",
                "mids": ["nr_band_oak_m"],
                "right": "nr_band_oak_r",
            },
            {"part": "c31_balcony_carved_2x1", "x": 5, "y": 5},
            {
                "macro": "wall_span",
                "x": 4, "y": 6, "w": 5,
                "left": "ci_wall_plaster1f_l",
                "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"],
                "right": "ci_wall_plaster1f_r",
            },
            {"part": "c54_sign_cowbell_1x1", "x": 4, "y": 6},
            {"part": "cavity_single_1x2", "x": 5, "y": 6},
            {"part": "tc_win_shop_awning_2w", "x": 6, "y": 6},
            {"part": "addon_lantern_lit", "x": 8, "y": 6},
        ],
        "doorEvents": [_single_oak_door(5, 6)],
    })

    # =========================================================================
    # 14. `c54_mountain_guide_guild` — 산악 가이드 길드 본부 (11x8, large)
    #     Mountain Guide Guild Station: U-Courtyard (`SD4` #2) w/ Left 4w wood-gable
    #     map office + Recessed Center 4w signal-mast hall + Right 3w hoist depot!
    # =========================================================================
    buildings.append({
        "id": "c54_mountain_guide_guild",
        "name": "산악 가이드 길드 본부",
        "enName": "Mountain Guide Guild Station",
        "description": "좌측 목조 박공 지도실과 우측 도르래 장비 탑동이 앞으로 뻗어 포석 중정을 감싸고, 중앙 본관 지붕에 눈사태 기상 신호 마스트가 솟은 11×8 산악 가이드 길드 본부.",
        "cat": "town",
        "interior": ["guard_room", "shop", "storeroom"],
        "tags": _tags(
            "산악길드", "가이드본부", "등반길드", "탐험가길드", "기상관측소", "원정대본부",
            "mountain-guild", "guide-station", "alpine-club", "expedition-hq", "mountaineer-guild",
        ),
        "width": 11,
        "height": 8,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 3, "y": 5},
            {"part": "bg_wall_slate1f_mA", "x": 8, "y": 5},
            # Recessed Center 4w Signal-Mast Briefing Hall (`x=4..7, y=1..6`, baseline `y=6` — 1 tile north!)
            *_flat_parapet_deck(4, 2, 4, 1, shingle_slabs, west_parapet=False, east_parapet=False, south_parapet=False),
            {"part": "c18_roof_signal_mast_2x2", "x": 5, "y": 1},
            *_alpine_eave_span(4, 4, 4),
            {"part": "c54_addon_pine_garland_2x1", "x": 5, "y": 4},
            {
                "macro": "wall_span",
                "x": 4, "y": 5, "w": 4,
                "left": "nr_wall_stone1f_mA",
                "mids": ["nr_wall_stone1f_mB", "nr_wall_stone1f_mA"],
                "right": "nr_wall_stone1f_mB",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 5},
            {"part": "c12_ao_seam_left_1x3", "x": 7, "y": 4},
            {"part": "addon_lantern_lit", "x": 4, "y": 5},
            {"part": "cavity_double_2x2", "x": 5, "y": 5},
            {"part": "c28_sign_adventurer_crest_1x1", "x": 7, "y": 5},
            *_patio_tiles(4, 7, 4, 1),

            # Forward Left 4w Wood Front-Gable Cartography Wing (`x=0..3, y=0..7`, baseline `y=7`)
            {"part": "nr_gable_cap_wood_4w", "x": 0, "y": 0},
            {"part": "nr_gable_slope_wood_4w", "x": 0, "y": 2},
            {"part": "nr_gable_front_wood_4w", "x": 0, "y": 3},
            {
                "macro": "wall_span",
                "x": 0, "y": 6, "w": 4,
                "left": "nr_wall_stone1f_l",
                "mids": ["nr_wall_stone1f_mA", "nr_wall_stone1f_mB"],
                "right": "nr_wall_stone1f_r",
            },
            {"part": "c17_sign_compass_map_1x1", "x": 0, "y": 6},
            {"part": "tc_win_twin_post_lit_2w", "x": 1, "y": 6},
            {"part": "c31_sign_pine_ranger_1x1", "x": 3, "y": 6},

            # Forward Right 3w Hoist & Climbing Gear Depot (`x=8..10, y=0..7`, baseline `y=7`)
            *_flat_parapet_deck(8, 1, 3, 2, timber_slabs),
            {"part": "c12_roof_cargo_hoist_2x2", "x": 8, "y": 0},
            *_alpine_eave_span(8, 4, 3),
            {
                "macro": "band_span",
                "x": 8, "y": 5, "w": 3,
                "left": "wt_band_l",
                "mids": ["wt_band_m"],
                "right": "wt_band_r",
            },
            {
                "macro": "wall_span",
                "x": 8, "y": 6, "w": 3,
                "left": "nr_wall_stone1f_l",
                "mids": ["nr_wall_stone1f_mA"],
                "right": "nr_wall_stone1f_r",
            },
            {"part": "c54_addon_ski_rack_2x2", "x": 8, "y": 6},
            {"part": "addon_lantern_lit", "x": 10, "y": 6},
        ],
        "doorEvents": [_double_oak_door(5, 5)],
    })

    # =========================================================================
    # 15. `c54_steep_twin_balcony_chalet` — 급경사 쌍발코니 대가족 샬레 (11x9, large)
    #     Steep-Roof Twin-Balcony Family Chalet: Forward Left 6w grand steep slate
    #     half-timber gable w/ twin geranium balconies + Recessed Right 5w slate wing!
    # =========================================================================
    buildings.append({
        "id": "c54_steep_twin_balcony_chalet",
        "name": "급경사 쌍발코니 대가족 샬레",
        "enName": "Steep-Roof Twin-Balcony Family Chalet",
        "description": "웅장한 6폭 급경사 청석 반목조 앞박공 아래 두 줄의 붉은 제라늄 조각 발코니가 나란히 걸리고, 우측 단차 별채 앞에 장작 베란다와 화단이 꾸며진 11×9 대가족 샬레.",
        "cat": "town",
        "interior": ["house"],
        "tags": _tags(
            "쌍발코니샬레", "대가족샬레", "급경사지붕", "알프스저택", "부유층민가", "티롤주택",
            "twin-balcony-chalet", "family-chalet", "steep-roof-chalet", "tyrolean-house", "alpine-home",
        ),
        "width": 11,
        "height": 9,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 5, "y": 5},
            {"part": "bg_wall_slate1f_mA", "x": 5, "y": 7},
            # Recessed Right 5w Slate-Deck Family Wing (`x=6..10`, 6w roof span `x=5..10` meeting steep gable cleanly at y=2!)
            *_flat_parapet_deck(5, 2, 6, 2, slate_slabs, west_parapet=False),
            {
                "macro": "band_span",
                "x": 6, "y": 5, "w": 5,
                "left": "nr_band_oak_m",
                "mids": ["nr_band_oak_m"],
                "right": "nr_band_oak_r",
            },
            {"part": "c31_balcony_carved_2x1", "x": 7, "y": 5},
            {
                "macro": "wall_span",
                "x": 6, "y": 6, "w": 5,
                "left": "wt_wall_cobble1f_mA",
                "mids": ["wt_wall_cobble1f_mB", "wt_wall_cobble1f_mA"],
                "right": "wt_wall_cobble1f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 6},
            {"part": "tc_win_casement_lit_1w", "x": 9, "y": 6},
            *_patio_tiles(6, 8, 5, 1),
            {"part": "c54_addon_firewood_veranda_3x2", "x": 6, "y": 7},
            {"part": "c01_addon_flowerbed_2x1", "x": 9, "y": 8},

            # Forward Left 6w Steep Half-Timbered Grand Chalet (`x=0..5, y=0..8`, baseline `y=8`)
            {"part": "c03_gable_slate_grand_6x4", "x": 0, "y": 0},
            {"part": "c54_chimney_alpine_hearth_2x2", "x": 0, "y": 0},
            {
                "macro": "wall_span",
                "x": 0, "y": 4, "w": 6,
                "left": "nr_wall_plank2f_l",
                "mids": ["nr_wall_plank2f_mA", "nr_wall_plank2f_mB"],
                "right": "nr_wall_plank2f_r",
            },
            {"part": "tc_win_flowerbox_lit_2w", "x": 1, "y": 4},
            {"part": "tc_win_flowerbox_lit_2w", "x": 3, "y": 4},
            {
                "macro": "band_span",
                "x": 0, "y": 6, "w": 6,
                "left": "nr_band_oak_l",
                "mids": ["nr_band_oak_m"],
                "right": "nr_band_oak_r",
            },
            {"part": "c31_balcony_carved_2x1", "x": 1, "y": 6},
            {"part": "c31_balcony_carved_2x1", "x": 3, "y": 6},
            {
                "macro": "wall_span",
                "x": 0, "y": 7, "w": 6,
                "left": "wt_wall_cobble1f_l",
                "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
                "right": "wt_wall_cobble1f_r",
            },
            {"part": "c01_sign_home_wreath_1x1", "x": 0, "y": 7},
            {"part": "tc_win_flowerbox_lit_2w", "x": 1, "y": 7},
            {"part": "cavity_arch_2x2", "x": 3, "y": 7},
            {"part": "addon_lantern_lit", "x": 5, "y": 7},
        ],
        "doorEvents": [_arch_iron_door(3, 7)],
    })

    # =========================================================================
    # 16. `c54_forestry_log_dispatch` — 원목 비축·산림 수송 작업소 (10x7, large)
    #     Log-Store & Forestry Dispatch Shed: Reverse-L (`SD1`) w/ Left 5w covered
    #     firewood & sawn-log depot + Right-Forward 5w timber hoist dispatch office!
    # =========================================================================
    buildings.append({
        "id": "c54_forestry_log_dispatch",
        "name": "원목 비축·산림 수송 작업소",
        "enName": "Log-Store & Forestry Dispatch Shed",
        "description": "화물 인양 도르래와 양철 연통이 달린 우측 목조 수송 사무소 옆으로, 지붕 덮인 통나무 비축 베란다와 벌목 원목 더미가 가득한 10×7 산림 수송 기지.",
        "cat": "town",
        "interior": ["carpentry", "storeroom"],
        "tags": _tags(
            "원목창고", "산림수송소", "벌목기지", "장작보관소", "목재하치장", "임업사무소",
            "log-store", "forestry-shed", "timber-depot", "logging-camp", "wood-yard",
        ),
        "width": 10,
        "height": 7,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 5, "y": 4},
            # Recessed Left 5w Open Log-Storage Shed (`x=0..4, y=1..5`, veranda grounded at `y=6`!)
            *_flat_parapet_deck(0, 1, 5, 1, shingle_slabs, west_parapet=True, east_parapet=False, south_parapet=False),
            *_alpine_eave_span(0, 3, 5),
            {
                "macro": "wall_span",
                "x": 0, "y": 4, "w": 5,
                "left": "wt_wall_cobble1f_l",
                "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
                "right": "wt_wall_cobble1f_mB",
            },
            {"part": "wt_win_porthole_1w", "x": 3, "y": 4},
            {"part": "c12_ao_seam_left_1x3", "x": 4, "y": 3},
            *_patio_tiles(0, 6, 5, 1),
            {"part": "c54_addon_firewood_veranda_3x2", "x": 0, "y": 5},
            {"part": "c04_addon_lumber_logs_2x1", "x": 3, "y": 6},

            # Forward Right 5w Timber-Deck Forestry Dispatch Office (`x=5..9, y=0..6`, baseline `y=6`)
            *_flat_parapet_deck(5, 0, 5, 2, timber_slabs),
            {"part": "c12_roof_cargo_hoist_2x2", "x": 6, "y": 0},
            {"part": "c37_chimney_stovepipe_1x2", "x": 8, "y": 0},
            *_alpine_eave_span(5, 3, 5),
            {
                "macro": "band_span",
                "x": 5, "y": 4, "w": 5,
                "left": "wt_band_l",
                "mids": ["wt_band_m"],
                "right": "wt_band_r",
            },
            {
                "macro": "wall_span",
                "x": 5, "y": 5, "w": 5,
                "left": "wt_wall_clap2f_l",
                "mids": ["wt_wall_clap2f_mA", "wt_wall_clap2f_mB"],
                "right": "wt_wall_clap2f_r",
            },
            {"part": "c28_sign_axe_pine_1x1", "x": 5, "y": 5},
            {"part": "cavity_single_1x2", "x": 6, "y": 5},
            {"part": "wt_win_timber_lit_2w", "x": 7, "y": 5},
            {"part": "addon_lantern_lit", "x": 9, "y": 5},
        ],
        "doorEvents": [_single_oak_door(6, 5)],
    })

    # =========================================================================
    # 17. `c54_stone_bridge_toll_hut` — 계곡 석교 산악 관문 매표소 (11x9, large)
    #     Stone-Bridge Mountain Toll Hut (`cat: "castle"`): Left 4w slate-gable
    #     granite tollhouse + Center 4w covered mountain bridge arch + Right 3w pier!
    # =========================================================================
    buildings.append({
        "id": "c54_stone_bridge_toll_hut",
        "name": "계곡 석교 산악 관문 매표소",
        "enName": "Stone-Bridge Mountain Toll Hut",
        "description": "협곡 위를 가로지르는 반목조 지붕 다리 아치가 좌측 청석 박공 통행세 매표 탑동과 우측 화강암 봉화 보루를 하나로 잇는 11×9 계곡 석교 관문 초소.",
        "cat": "castle",
        "interior": ["guard_room", "storeroom"],
        "tags": _tags(
            "계곡관문", "석교매표소", "산악통행세", "지붕다리", "협곡초소", "다리검문소",
            "bridge-toll-hut", "covered-bridge", "mountain-tollhouse", "gorge-gate", "pass-bridge",
        ),
        "width": 11,
        "height": 9,
        "stamps": [
            # Left 4w 2-Story Slate-Gable Granite Tollhouse (`x=0..3, y=0..8`, baseline `y=8`)
            {"part": "nr_gable_cap_slate_4w", "x": 0, "y": 0},
            {"part": "nr_gable_front_slate_4w", "x": 0, "y": 2},
            {"part": "c54_chimney_alpine_hearth_2x2", "x": 0, "y": 0},
            {
                "macro": "wall_span",
                "x": 0, "y": 5, "w": 4,
                "left": "cf_wall_granite_l",
                "mids": ["cf_wall_granite_mA", "cf_wall_granite_mB"],
                "right": "cf_wall_granite_r",
            },
            {"part": "cf_win_granite_2w", "x": 1, "y": 5},
            {
                "macro": "wall_span",
                "x": 0, "y": 7, "w": 4,
                "left": "cf_wall_granite_pl",
                "mids": ["cf_wall_granite_pmA", "cf_wall_granite_pmB"],
                "right": "cf_wall_granite_pr",
            },
            {"part": "c23_sign_toll_scale_1x1", "x": 0, "y": 7},
            {"part": "cavity_arch_2x2", "x": 1, "y": 7},
            {"part": "addon_lantern_lit", "x": 3, "y": 7},

            # Right 3w Granite Bridgehead Bastion (`x=8..10, y=1..8`, baseline `y=8`)
            *_flat_parapet_deck(8, 1, 3, 2, slate_slabs),
            {"part": "c21_roof_watch_brazier_1x1", "x": 9, "y": 1},
            {
                "macro": "wall_span",
                "x": 8, "y": 4, "w": 3,
                "left": "cf_wall_granite_l",
                "mids": ["cf_wall_granite_mA"],
                "right": "cf_wall_granite_r",
            },
            {"part": "tw_win_arrow_slit_1w", "x": 9, "y": 4},
            {
                "macro": "band_span",
                "x": 8, "y": 6, "w": 3,
                "left": "ge_band_stone_l",
                "mids": ["ge_band_stone_m"],
                "right": "ge_band_stone_r",
            },
            {
                "macro": "wall_span",
                "x": 8, "y": 7, "w": 3,
                "left": "cf_wall_granite_pl",
                "mids": ["cf_wall_granite_pmA"],
                "right": "cf_wall_granite_pr",
            },
            {"part": "c09_banner_shield_1x2", "x": 8, "y": 7},
            {"part": "c34_addon_halberd_shield_rack_2x1", "x": 9, "y": 8},

            # Central 4w Covered Timber-and-Stone Gorge Span (`x=4..7, y=3..6`, open mountain stream `y=7..8`!)
            {"part": "c40_bridge_covered_span_4x4", "x": 4, "y": 3},
            {"part": "c54_addon_pine_garland_2x1", "x": 5, "y": 3},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 4},
            {"part": "c12_ao_seam_left_1x3", "x": 7, "y": 4},
        ],
        "doorEvents": [_arch_iron_door(1, 7)],
    })

    # =========================================================================
    # 18. `c54_highland_brewery_taproom` — 고원 양조장·화덕 탭룸 (11x9, large)
    #     Highland Brewery & Hearth Taproom: Recessed Left 8w boulder-shingle
    #     2F taproom + Forward Right 3w conical Malt-Kiln Oast Tower (`SD1`)!
    # =========================================================================
    buildings.append({
        "id": "c54_highland_brewery_taproom",
        "name": "고원 양조장·화덕 탭룸",
        "enName": "Highland Brewery & Hearth Taproom",
        "description": "빙하수로 맥아를 달이는 증기 벤트와 화덕 굴뚝이 솟은 2층 탭룸 우측 앞으로 원추형 맥아 건조 가마 탑동이 전진 배치되고, 오크통 저장대가 늘어선 11×9 고원 양조장.",
        "cat": "town",
        "interior": ["tavern", "workshop"],
        "tags": _tags(
            "고원양조장", "산악브루어리", "맥아건조탑", "화덕탭룸", "맥주양조소", "오크통주점",
            "highland-brewery", "alpine-taproom", "malt-kiln", "brewpub", "mountain-brewery",
        ),
        "width": 11,
        "height": 9,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 8, "y": 4},
            {"part": "bg_wall_slate1f_mA", "x": 8, "y": 7},
            # Recessed Left 8w 2-Story Boulder-Shingle Hearth Taproom (`x=0..7, y=0..7`, baseline `y=7` — 1 tile north!)
            *_flat_parapet_deck(0, 0, 8, 2, shingle_slabs, east_parapet=False),
            {"part": "c54_chimney_alpine_hearth_2x2", "x": 1, "y": 0},
            {"part": "c15_roof_steam_vent_1x2", "x": 5, "y": 0},
            {
                "macro": "wall_span",
                "x": 0, "y": 3, "w": 8,
                "left": "nr_wall_plank2f_l",
                "mids": ["nr_wall_plank2f_mA", "nr_wall_plank2f_mB"],
                "right": "nr_wall_plank2f_mB",
            },
            {"part": "c03_win_warm_hearth_2w", "x": 1, "y": 3},
            {"part": "c04_sign_brewery_1x1", "x": 3, "y": 3},
            {"part": "c03_win_warm_hearth_2w", "x": 5, "y": 3},
            {"part": "c12_ao_seam_left_1x3", "x": 7, "y": 4},
            {
                "macro": "band_span",
                "x": 0, "y": 5, "w": 8,
                "left": "wt_band_l",
                "mids": ["wt_band_m"],
                "right": "wt_band_m",
            },
            {"part": "c54_addon_pine_garland_2x1", "x": 4, "y": 5},
            {
                "macro": "wall_span",
                "x": 0, "y": 6, "w": 8,
                "left": "wt_wall_cobble1f_l",
                "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
                "right": "wt_wall_cobble1f_mB",
            },
            {"part": "c03_sign_mug_1x1", "x": 0, "y": 6},
            {"part": "tc_win_leaded_tavern_2w", "x": 2, "y": 6},
            {"part": "cavity_double_2x2", "x": 4, "y": 6},
            {"part": "c54_sign_cowbell_1x1", "x": 6, "y": 6},
            {"part": "addon_lantern_lit", "x": 7, "y": 6},
            # Walkable brewery courtyard (`x=0..7, y=8`, keeping door approach `x=4..5` clear!)
            *_patio_tiles(0, 8, 8, 1),
            {"part": "c38_addon_cask_barrel_shelter_2x2", "x": 0, "y": 7},
            {"part": "c03_addon_keg_rack_2x1", "x": 2, "y": 8},
            {"part": "c03_addon_tavern_table_2x1", "x": 6, "y": 8},

            # Forward Right 3w Conical Highland Malt-Kiln Oast Tower (`x=8..10, y=0..8`, baseline `y=8` — +1 tile south!)
            {"part": "c38_roof_oast_kiln_cowl_3x4", "x": 8, "y": 0},
            {
                "macro": "wall_span",
                "x": 8, "y": 4, "w": 3,
                "left": "nr_wall_plank2f_l",
                "mids": ["nr_wall_plank2f_mA"],
                "right": "nr_wall_plank2f_r",
            },
            {"part": "wt_win_porthole_1w", "x": 9, "y": 4},
            {
                "macro": "band_span",
                "x": 8, "y": 6, "w": 3,
                "left": "wt_band_l",
                "mids": ["wt_band_m"],
                "right": "wt_band_r",
            },
            {
                "macro": "wall_span",
                "x": 8, "y": 7, "w": 3,
                "left": "wt_wall_cobble1f_l",
                "mids": ["wt_wall_cobble1f_mA"],
                "right": "wt_wall_cobble1f_r",
            },
            {"part": "c46_addon_cellar_kegs_2x2", "x": 8, "y": 7},
        ],
        "doorEvents": [_double_oak_door(4, 6)],
    })

    # =========================================================================
    # 19. `c54_mountain_outpost_barracks` — 산악 전초기지 목석 병영 (12x9, large)
    #     Timber & Stone Mountain Outpost Barracks (`cat: "castle"`): Forward Left
    #     7w 2-story granite/timber garrison + Recessed Right 5w patrol stable yard!
    # =========================================================================
    buildings.append({
        "id": "c54_mountain_outpost_barracks",
        "name": "산악 전초기지 목석 병영",
        "enName": "Timber & Stone Mountain Outpost Barracks",
        "description": "돌출 석재 마시쿨리와 화강암 총안·목조 숙영층을 갖춘 7폭 수비대 본영 옆으로, 봉화대와 군마 마구간·스키 무기고가 배치된 12×9 산악 전초기지 병영.",
        "cat": "castle",
        "interior": ["guard_room", "stable"],
        "tags": _tags(
            "산악병영", "전초기지", "수비대막사", "고원요새", "산악수비대", "설산주둔지",
            "mountain-barracks", "outpost-garrison", "alpine-fort", "border-barracks", "patrol-post",
        ),
        "width": 12,
        "height": 9,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 6, "y": 4},
            # Recessed Right 5w Fortified Mount Stable & Signal Wing (`x=7..11, y=1..7`, baseline `y=7` — 1 tile north!)
            *_flat_parapet_deck(7, 2, 5, 2, fort_slabs, west_parapet=False),
            {"part": "c34_roof_signal_beacon_2x2", "x": 8, "y": 1},
            *_alpine_eave_span(7, 5, 5),
            {
                "macro": "wall_span",
                "x": 7, "y": 6, "w": 5,
                "left": "cf_wall_granite_mA",
                "mids": ["cf_wall_granite_mB", "cf_wall_granite_mA", "cf_wall_granite_mB"],
                "right": "cf_wall_granite_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 6},
            {"part": "c10_addon_open_stall_bay_3x2", "x": 7, "y": 6},
            *_patio_tiles(7, 8, 5, 1),
            {"part": "c34_addon_halberd_shield_rack_2x1", "x": 7, "y": 8},
            {"part": "c54_addon_ski_rack_2x2", "x": 10, "y": 7},

            # Forward Left 7w 2-Story Timber & Granite Outpost Barracks (`x=0..6, y=0..8`, baseline `y=8`)
            {
                "macro": "ridge_span",
                "x": 0, "y": 1, "w": 7,
                "left": "wt_roof_l",
                "mids": ["wt_roof_mA", "wt_roof_mB", "wt_roof_mA"],
                "right": "wt_roof_r",
            },
            {"part": "c54_chimney_alpine_hearth_2x2", "x": 1, "y": 0},
            {"part": "c21_roof_flagpole_1x2", "x": 5, "y": 0},
            {
                "macro": "wall_span",
                "x": 0, "y": 4, "w": 7,
                "left": "wt_wall_clap2f_l",
                "mids": ["wt_wall_clap2f_mA", "wt_wall_clap2f_mB"],
                "right": "wt_wall_clap2f_r",
            },
            {"part": "wt_win_timber_lit_2w", "x": 1, "y": 4},
            {"part": "c09_sign_guard_crest_1x1", "x": 3, "y": 4},
            {"part": "wt_win_timber_lit_2w", "x": 4, "y": 4},
            {
                "macro": "band_span",
                "x": 0, "y": 6, "w": 7,
                "left": "wt_band_l",
                "mids": ["wt_band_m"],
                "right": "wt_band_r",
            },
            {"part": "c34_machicolation_corbel_2x1", "x": 1, "y": 6},
            {"part": "c34_machicolation_corbel_2x1", "x": 4, "y": 6},
            {
                "macro": "wall_span",
                "x": 0, "y": 7, "w": 7,
                "left": "cf_wall_granite_l",
                "mids": ["cf_wall_granite_mA", "cf_wall_granite_mB"],
                "right": "cf_wall_granite_r",
            },
            {"part": "c09_banner_shield_1x2", "x": 0, "y": 7},
            {"part": "c34_win_bastion_slits_2x2", "x": 1, "y": 7},
            {"part": "cavity_arch_2x2", "x": 3, "y": 7},
            {"part": "addon_lantern_lit", "x": 5, "y": 7},
            {"part": "c09_banner_shield_1x2", "x": 6, "y": 7},
        ],
        "doorEvents": [_arch_iron_door(3, 7)],
    })

    # =========================================================================
    # 20. `c54_summit_panorama_resort_inn` — 알프스 정상 파노라마 휴양 대여관 (15x10, xlarge)
    #     Grand Alpine Panorama Summit Resort Inn: Symmetrical `15×10` (`xlarge`)
    #     3-story central chalet pavilion + flanking 2-story boulder-shingle spa &
    #     telescope panorama terrace wings (`SD1` + `SD4` flagship synthesis)!
    # =========================================================================
    buildings.append({
        "id": "c54_summit_panorama_resort_inn",
        "name": "알프스 정상 파노라마 휴양 대여관",
        "enName": "Grand Alpine Panorama Summit Resort Inn",
        "description": "조각 뻐꾸기시계 페디먼트와 쌍화덕 굴뚝·제라늄 발코니가 빛나는 3층 중앙 본관 양옆으로, 온천 증기 벤트와 황동 천체망원경이 설치된 좌우 전망 윙이 펼쳐진 15×10 정상 휴양 호텔.",
        "cat": "town",
        "interior": ["inn", "tavern"],
        "tags": _tags(
            "정상대여관", "알프스리조트", "고산그랜드호텔", "휴양산장", "파노라마여관", "온천산장",
            "summit-resort", "grand-alpine-hotel", "panorama-inn", "luxury-chalet", "mountain-resort",
        ),
        "width": 15,
        "height": 10,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 4, "y": 5},
            {"part": "bg_wall_slate1f_mA", "x": 4, "y": 7},
            {"part": "bg_wall_slate1f_mA", "x": 10, "y": 5},
            {"part": "bg_wall_slate1f_mA", "x": 10, "y": 7},

            # Recessed Left 4w Hot-Spring Spa & Ski Panorama Wing (`x=0..3, y=1..8`, baseline `y=8` — 1 tile north!)
            *_flat_parapet_deck(0, 2, 4, 2, shingle_slabs, west_parapet=True, east_parapet=False),
            {"part": "c15_roof_steam_vent_1x2", "x": 1, "y": 1},
            {
                "macro": "wall_span",
                "x": 0, "y": 5, "w": 4,
                "left": "nr_wall_plank2f_l",
                "mids": ["nr_wall_plank2f_mA", "nr_wall_plank2f_mB"],
                "right": "nr_wall_plank2f_mB",
            },
            {"part": "c03_win_warm_hearth_2w", "x": 1, "y": 5},
            {"part": "c31_balcony_carved_2x1", "x": 1, "y": 6},
            {
                "macro": "wall_span",
                "x": 0, "y": 7, "w": 4,
                "left": "cf_wall_granite_l",
                "mids": ["cf_wall_granite_mA", "cf_wall_granite_mB"],
                "right": "cf_wall_granite_mB",
            },
            {"part": "cf_win_granite_2w", "x": 1, "y": 7},
            {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 5},
            {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 6},
            *_patio_tiles(0, 9, 4, 1),
            {"part": "c03_addon_tavern_table_2x1", "x": 0, "y": 9},
            {"part": "c05_addon_herb_planters_2x1", "x": 2, "y": 9},

            # Recessed Right 4w Summit Telescope & Snow-Sled Wing (`x=11..14, y=1..8`, baseline `y=8` — 1 tile north!)
            *_flat_parapet_deck(11, 2, 4, 2, shingle_slabs, west_parapet=False, east_parapet=True),
            {"part": "c17_roof_brass_telescope_2x2", "x": 12, "y": 1},
            {
                "macro": "wall_span",
                "x": 11, "y": 5, "w": 4,
                "left": "nr_wall_plank2f_mA",
                "mids": ["nr_wall_plank2f_mB", "nr_wall_plank2f_mA"],
                "right": "nr_wall_plank2f_r",
            },
            {"part": "c03_win_warm_hearth_2w", "x": 12, "y": 5},
            {"part": "c31_balcony_carved_2x1", "x": 12, "y": 6},
            {
                "macro": "wall_span",
                "x": 11, "y": 7, "w": 4,
                "left": "cf_wall_granite_mA",
                "mids": ["cf_wall_granite_mB", "cf_wall_granite_mA"],
                "right": "cf_wall_granite_r",
            },
            {"part": "cf_win_granite_2w", "x": 12, "y": 7},
            {"part": "rd_ao_seam_right_1x2", "x": 11, "y": 5},
            {"part": "rd_ao_seam_right_1x2", "x": 11, "y": 7},
            *_patio_tiles(11, 9, 4, 1),
            {"part": "c31_addon_sled_skis_2x1", "x": 11, "y": 9},
            {"part": "c31_addon_wood_chop_2x1", "x": 13, "y": 9},

            # Forward Central 7w 3-Story Grand Summit Chalet Pavilion (`x=4..10, y=0..9`, baseline `y=9`)
            {
                "macro": "ridge_span",
                "x": 4, "y": 0, "w": 7,
                "left": "lf_roof_shingle_l",
                "mids": ["lf_roof_shingle_mA", "lf_roof_shingle_mB", "lf_roof_shingle_mA"],
                "right": "lf_roof_shingle_r",
            },
            {"part": "c54_chimney_alpine_hearth_2x2", "x": 4, "y": 0},
            {"part": "c54_crown_cuckoo_pediment_2x2", "x": 6, "y": 0},
            {"part": "c54_chimney_alpine_hearth_2x2", "x": 9, "y": 0},
            {
                "macro": "wall_span",
                "x": 4, "y": 3, "w": 7,
                "left": "nr_wall_plank2f_l",
                "mids": ["nr_wall_plank2f_mA", "nr_wall_plank2f_mB"],
                "right": "nr_wall_plank2f_r",
            },
            {"part": "c03_win_warm_hearth_2w", "x": 5, "y": 3},
            {"part": "c03_sign_inn_bed_1x1", "x": 7, "y": 3},
            {"part": "c03_win_warm_hearth_2w", "x": 8, "y": 3},
            {
                "macro": "band_span",
                "x": 4, "y": 5, "w": 7,
                "left": "nr_band_oak_l",
                "mids": ["nr_band_oak_m"],
                "right": "nr_band_oak_r",
            },
            {"part": "c31_balcony_carved_2x1", "x": 5, "y": 5},
            {"part": "c31_balcony_carved_2x1", "x": 8, "y": 5},
            {
                "macro": "wall_span",
                "x": 4, "y": 6, "w": 7,
                "left": "ci_wall_plaster2f_l",
                "mids": ["ci_wall_plaster2f_mA", "ci_wall_plaster2f_mB"],
                "right": "ci_wall_plaster2f_r",
            },
            {"part": "ci_win_green_flowerbox_2w", "x": 4, "y": 6},
            {"part": "c54_addon_pine_garland_2x1", "x": 6, "y": 6},
            {"part": "c01_sign_home_wreath_1x1", "x": 8, "y": 6},
            {"part": "ci_win_green_flowerbox_2w", "x": 9, "y": 6},
            {
                "macro": "band_span",
                "x": 4, "y": 8, "w": 7,
                "left": "ge_band_stone_l",
                "mids": ["ge_band_stone_m"],
                "right": "ge_band_stone_r",
            },
            {
                "macro": "wall_span",
                "x": 4, "y": 8, "w": 7,
                "left": "cf_wall_granite_pl",
                "mids": ["cf_wall_granite_pmA", "cf_wall_granite_pmB"],
                "right": "cf_wall_granite_pr",
            },
            {"part": "cf_win_granite_2w", "x": 4, "y": 8},
            {"part": "cavity_double_2x2", "x": 6, "y": 8},
            {"part": "c54_sign_cowbell_1x1", "x": 8, "y": 8},
            {"part": "cf_win_granite_2w", "x": 9, "y": 8},
        ],
        "doorEvents": [_double_oak_door(6, 8)],
    })

    return buildings


def main() -> None:
    new_parts = author_c54_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])
    buildings = build_20_alpine_highland_buildings()
    assert len(buildings) == 20, f"Expected 20 buildings, got {len(buildings)}"
    pack_doc = emit_pack_outputs(
        PACK_SLUG,
        PACK_TITLE,
        OUT_DIR,
        buildings,
        lib,
        featured_gif_index=2,  # 03. Woodcarver's Cuckoo-Clock Chalet
    )
    tiers = [f"{b['id']}={b['tier']}({b['width']}x{b['height']})" for b in pack_doc["buildings"]]
    print(
        f"[{PACK_SLUG}] OK: new_parts={len(new_parts)}, "
        f"types={pack_doc['typesCount']}, unique2LayerTiles={pack_doc['unique2LayerTiles']}, "
        f"pv={pack_doc['pvErrors']}, overlap={pack_doc['overlapErrors']}\n  "
        + "\n  ".join(tiers)
    )


if __name__ == "__main__":
    main()
