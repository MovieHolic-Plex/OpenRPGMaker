#!/usr/bin/env python3
"""Category 31 (`cat31_alpine_timber_chalets` — 산악·고원 통나무·석조 샬레 & 대피소 10종) Builder.

Wave 1 of the `building-gen-v2` 210→400 catalog expansion!
Built strictly to the 2-Layer Modular Architecture & 5 Spatial-Depth Laws (`SD1`–`SD5`):
- Part A: Authors 8 new Alpine & Highland 16px-grid parts (`c31_*`) locked to the 91-color
  `beodeul-city.json` palette (`pv=0`, `av=0`, `#000000=0px`), featuring river-boulder-weighted
  heavy larch shingle roofs, carved Alpine timber purlin eaves, Swiss carved wooden balustrade
  balconies with bright red geraniums, hunter stag-antler & ranger pine signs, wooden cargo
  sled/skis/snowshoes, and chopping stump with embedded axe & split firewood!
- Part B: Assembles 10 dramatically diverse Alpine & Highland timber-and-fieldstone chalets,
  flat-stone-weighted mountain refuges, forward-projecting ranger lookout lodges, mountain-pass
  rescue posts, cliffside overhanging balcony lodges, highland cheese dairies, hunter trading
  posts, mossy highland hermitages, and mountain stream sawmills (`cat: "town"`).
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

OUT_DIR = REPO_ROOT / "tiledata/beodeul-city/bgen-v1/catalog100/cat31_alpine_timber_chalets"
PARTS_DIR = OUT_DIR / "parts"

# =============================================================================
# Locked 91-Color Beodeul City Palette Tokens (`beodeul-city.json`, zero #000000)
# =============================================================================
# Deep shadows, wrought iron & granite river boulders
C_DARK_WARM = pal_color("#1e150a")
I0 = pal_color("#262729")
I1 = pal_color("#37383c")
I2 = pal_color("#4b4b52")
I3 = pal_color("#5a5b62")
I4 = pal_color("#777579")
I5 = pal_color("#797a84")
I6 = pal_color("#929391")
I7 = pal_color("#a8aaa7")
I8 = pal_color("#c4c6c3")

# Warm Plaster / Bone / Antler Ivory / Snow highlights
S_EARTH = pal_color("#867972")
S_WARM0 = pal_color("#9a8c81")
S_WARM1 = pal_color("#b1a094")
S_PLAST = pal_color("#c8b5a8")
S_LIME = pal_color("#d9d2be")
S_CREAM = pal_color("#dee0dd")
S_IVORY = pal_color("#ebd5c5")
S_PINE_END = pal_color("#f0d9c9")
S_WHT = pal_color("#f7fdff")

# Seasoned Alpine Larch / Cedar Shingle / Honey Pine ramp
W0 = pal_color("#22150c")
W1 = pal_color("#312210")
W2 = pal_color("#452a17")
W3 = pal_color("#573921")
W4 = pal_color("#653f23")
W5 = pal_color("#744c2a")
W6 = pal_color("#885a26")
W7 = pal_color("#9b5d2b")
W8 = pal_color("#ae6930")
W_HI = pal_color("#c69250")

# Alpine Evergreen Pine / Geranium Foliage / Moss ramp
G0 = pal_color("#3f723e")
G1 = pal_color("#618c3b")
G2 = pal_color("#6e9943")
G3 = pal_color("#729c44")
G4 = pal_color("#7aa34b")
G5 = pal_color("#84ab52")
G6 = pal_color("#8bb14e")

# Scarlet Geranium Blossoms / Wool Rescue Blanket / Brass & Sky Accents
R_WINE = pal_color("#502120")
R_DK = pal_color("#6b2c2b")
R_MD = pal_color("#7f3433")
R_HI = pal_color("#923b3a")
R_SCARLET = pal_color("#a40100")
R_PETAL = pal_color("#e8d2d2")

GOLD_HI = pal_color("#fbc10d")
GOLD_PALE = pal_color("#f0df97")
SKY_NV0 = pal_color("#071528")
SKY_NV1 = pal_color("#201e45")
SKY_IND = pal_color("#2e2b66")
SKY_ICE = pal_color("#cbc6e5")

COMMON_ALPINE_TAGS = [
    "버들항",
    "산악",
    "고원",
    "샬레",
    "산장",
    "대피소",
    "통나무",
    "평지붕",
    "단차",
    "공간감",
    "alpine",
    "chalet",
    "lodge",
    "ranger",
    "flatroof",
    "highland",
    "mountain",
]


class GridCanvas:
    """Deterministic 16px-grid RGBA pixel canvas with strict opaque/overlay guards."""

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
        assert bool((self.arr[:, :, 3] == 255).all()), "Base roof/eave tile must be 100% opaque"
        return Image.fromarray(self.arr, mode="RGBA")

    def to_overlay_image(self) -> Image.Image:
        for ty in range(self.ht):
            for tx in range(self.wt):
                sub = self.arr[ty * 16 : (ty + 1) * 16, tx * 16 : (tx + 1) * 16, 3]
                assert not bool((sub == 255).all()), (
                    f"Overlay sub-cell ({tx},{ty}) is 100% opaque; must retain transparent pixels"
                )
        return Image.fromarray(self.arr, mode="RGBA")


# =============================================================================
# PART A — AUTHOR 8 NEW ALPINE / HIGHLAND 16px PARTS (`c31_*`)
# =============================================================================


def _draw_river_boulder(cv: GridCanvas, bx: int, by: int, *, wide: bool = True) -> None:
    """Paint a crisp 3/4 rounded granite river boulder resting on a timber weight-pole."""
    # Contact shadow on shingle/batten
    w = 5 if wide else 4
    cv.hline(bx + 1, bx + w - 1, by + 3, W0)
    cv.px(bx + w, by + 2, W0)
    # Main rounded stone body (3 rows tall, beveled corners)
    cv.hline(bx + 1, bx + w - 2, by, S_CREAM)
    cv.hline(bx, bx + w - 1, by + 1, I7)
    cv.hline(bx, bx + w - 1, by + 2, I4)
    # Top-left sun highlight & bottom-right granite shadow
    cv.px(bx + 1, by, S_WHT)
    cv.px(bx, by + 1, I8)
    if wide:
        cv.px(bx + 2, by + 1, I8)
    cv.px(bx + w - 1, by + 1, I2)
    cv.px(bx + w - 1, by + 2, I1)
    cv.px(bx + w - 2, by + 2, I2)


def _make_roof_stone_shingle(*, variant_b: bool) -> Image.Image:
    """`1x1` (`16x16`) Alpine heavy flat larch timber shingles weighted down with river boulders."""
    cv = GridCanvas(1, 1)

    # 1. Three courses of thick split larch wood shakes (`y=0..4`, `y=5..10`, `y=11..15`)
    course_splits_a = (
        (0, 4, (3, 8, 13)),
        (5, 10, (1, 6, 11, 15)),
        (11, 15, (4, 9, 14)),
    )
    course_splits_b = (
        (0, 4, (2, 7, 12)),
        (5, 10, (5, 10, 14)),
        (11, 15, (1, 6, 11)),
    )
    courses = course_splits_b if variant_b else course_splits_a
    for ci, (y0, y1, splits) in enumerate(courses):
        for y in range(y0, y1 + 1):
            for x in range(16):
                grain = (x * 3 + ci * 5 + (2 if variant_b else 0)) % 6
                if y == y0:
                    col = W8 if grain in (0, 2, 4) else W6
                elif y == y1:
                    col = W2 if x % 3 != 0 else W1
                elif y == y1 - 1:
                    col = W4 if grain in (0, 1, 3) else W3
                else:
                    col = W6 if grain in (0, 3) else (W5 if grain in (1, 4) else W4)
                cv.px(x, y, col)
        # Vertical split-shake gaps + sunlit edge bevels
        for sx in splits:
            cv.vline(sx, y0, y1 - 1, W2)
            if sx + 1 < 16:
                cv.px(sx + 1, y0, W_HI)

    # 2. Continuous horizontal pine weight-poles (*Schwerstangen*) at `y=5..6` and `y=12..13`
    #    Aligned across A & B so tiled roofs form unbroken timber purlin poles!
    for py in (5, 12):
        for x in range(16):
            cv.px(x, py, W_HI if (x + py) % 4 != 0 else GOLD_PALE)
            cv.px(x, py + 1, W3 if x % 5 != 0 else W2)

    # 3. Heavy rounded grey granite river boulders anchoring the shingles onto the poles
    if not variant_b:
        _draw_river_boulder(cv, 2, 2, wide=True)
        _draw_river_boulder(cv, 9, 9, wide=True)
        # Small pebble accent + tiny alpine moss speck
        cv.px(12, 4, I7)
        cv.px(13, 4, I2)
        cv.px(7, 5, G1)
    else:
        _draw_river_boulder(cv, 8, 2, wide=True)
        _draw_river_boulder(cv, 2, 9, wide=True)
        cv.px(3, 4, I8)
        cv.px(4, 4, I3)
        cv.px(13, 12, G2)

    return cv.to_opaque_image()


def _make_alpine_eave_beam_m() -> Image.Image:
    """`1x1` (`16x16`) Overhanging Alpine larch purlin eave fascia & carved rafter brackets."""
    cv = GridCanvas(1, 1)

    # y=0..2: Projecting split-shingle drip lip with warm cedar tips & shadow
    for x in range(16):
        cv.px(x, 0, W6 if x % 4 != 0 else W4)
        cv.px(x, 1, W8 if x % 4 != 0 else W3)
        cv.px(x, 2, W1)

    # y=3..7: Heavy horizontal chamfered larch eave fascia beam + iron bolt pegs
    for x in range(16):
        cv.px(x, 3, W_HI if (x % 6) != 0 else GOLD_PALE)
        cv.px(x, 4, W8 if (x + 2) % 5 != 0 else W6)
        cv.px(x, 5, W6 if x % 3 != 0 else W5)
        cv.px(x, 6, W4)
        cv.px(x, 7, W1)
    for bx in (4, 12):
        cv.px(bx, 4, I6)
        cv.px(bx, 5, I2)

    # y=8..15: Deeply shadowed wall-plate soffit punctuated by twin 3/4 carved purlin corbels
    cv.rect(0, 8, 15, 15, W2)
    cv.hline(0, 15, 8, W1)
    cv.hline(0, 15, 15, W1)
    # Warm chinked log/plaster shadow pockets between brackets (`x=6..9`)
    cv.rect(6, 10, 9, 14, W3)
    cv.hline(6, 9, 9, W1)

    # Twin projecting carved Alpine larch purlin heads (`x=1..4` and `x=11..14`, `y=8..14`)
    for cx in (1, 11):
        cv.rect(cx, 8, cx + 2, 13, W7)
        cv.hline(cx, cx + 2, 8, W_HI)
        cv.vline(cx, 8, 12, GOLD_PALE)
        cv.hline(cx, cx + 2, 12, W5)
        cv.hline(cx + 1, cx + 2, 13, W3)  # stepped carved corbel notch
        cv.vline(cx + 3, 8, 13, W0)       # crisp 3/4 side cast shadow
        cv.hline(cx + 1, cx + 3, 14, W1)

    return cv.to_opaque_image()


def _make_balcony_carved_2x1() -> Image.Image:
    """`2x1` (`32x16`) Carved Swiss-Alpine wooden 2F balustrade balcony rail with red geraniums."""
    cv = GridCanvas(2, 1)

    # 1. Cantilevered timber balcony floor deck (`x=2..29, y=11..13`) + 3 carved knee-brace corbels (`y=13..15`)
    cv.hline(2, 29, 11, W_HI)
    cv.hline(2, 29, 12, W6)
    cv.hline(3, 28, 13, W2)
    cv.hline(4, 28, 14, C_DARK_WARM)
    for kx in (3, 15, 26):
        cv.rect(kx, 12, kx + 1, 14, W7)
        cv.vline(kx, 12, 14, W_HI)
        cv.vline(kx + 2, 13, 15, W0)
        cv.px(kx + 1, 15, C_DARK_WARM)

    # 2. Carved honey-larch balcony handrail (`x=2..29, y=5..6`) & corner/center newel posts
    cv.hline(2, 29, 5, GOLD_PALE)
    cv.hline(2, 29, 6, W7)
    for nx in (2, 15, 28):
        cv.rect(nx, 4, nx + 1, 11, W8)
        cv.vline(nx, 4, 11, W_HI)
        cv.vline(nx + 1, 5, 11, W4)
        cv.px(nx, 4, GOLD_PALE)

    # 3. Pierced Swiss flat-sawn balusters (`y=7..10`) with dark heart/diamond cutout apertures!
    cv.rect(4, 7, 14, 10, W1)
    cv.rect(17, 7, 27, 10, W1)
    for sx in (4, 7, 10, 13, 17, 20, 23, 26):
        cv.vline(sx, 7, 10, W_HI)
        cv.vline(sx + 1, 7, 10, W7)
        # Tiny dark diamond cutout notch at `y=8..9` between slats
        cv.px(sx + 1, 8, W4)

    # 4. Cascading green flowerbox foliage & vivid scarlet Alpine geraniums (`y=1..6`)
    boxes = ((4, 10), (12, 19), (21, 27))
    for bx0, bx1 in boxes:
        for y in range(2, 6):
            for x in range(bx0, bx1 + 1):
                if y == 2 and (x == bx0 or x == bx1):
                    continue
                leaf = (x * 3 + y * 5) % 5
                col = G5 if leaf == 0 else (G3 if leaf in (1, 2) else (G1 if leaf == 3 else G0))
                cv.px(x, y, col)
        # Hanging geranium trailing leaves over handrail at `y=6..7`
        cv.px(bx0 + 1, 6, G2)
        cv.px(bx0 + 2, 6, G0)
        cv.px(bx1 - 1, 6, G3)
        cv.px(bx0 + 2, 7, G1)

    # Bright scarlet/crimson geranium flower clusters popping against green foliage!
    blooms = [
        (5, 2), (6, 3), (8, 2), (9, 4),
        (13, 2), (14, 3), (16, 1), (17, 3), (18, 5),
        (22, 2), (23, 4), (25, 2), (26, 3),
    ]
    for fx, fy in blooms:
        cv.px(fx, fy, R_SCARLET)
        cv.px(fx + 1, fy, R_HI)
        cv.px(fx, fy + 1, R_MD)
    # Crisp sunlit flower highlights
    for hx, hy in ((5, 1), (16, 2), (25, 1)):
        cv.px(hx, hy, R_PETAL)

    return cv.to_overlay_image()


def _paint_iron_bracket(cv: GridCanvas) -> None:
    """Shared wrought-iron wall sign arm (`y=1..3`) leaving outer edges transparent."""
    cv.vline(1, 1, 5, I0)
    cv.hline(2, 13, 2, I1)
    cv.hline(3, 12, 1, I3)
    cv.px(14, 2, GOLD_HI)
    cv.px(5, 3, I6)
    cv.px(10, 3, I6)


def _make_sign_antler_1x1() -> Image.Image:
    """`1x1` (`16x16`) Hanging hunter/lodge stag-antler trophy shield sign."""
    cv = GridCanvas(1, 1)
    _paint_iron_bracket(cv)

    # Carved dark-oak & forest-green hunter trophy shield (`x=3..12, y=4..13`)
    cv.rect(3, 4, 12, 11, G0)
    cv.hline(4, 11, 12, G0)
    cv.hline(5, 10, 13, W2)
    # Beveled oak shield rim
    cv.hline(3, 12, 4, W8)
    cv.vline(3, 5, 10, W7)
    cv.vline(12, 5, 10, W3)
    cv.px(4, 11, W6)
    cv.px(11, 11, W2)
    cv.hline(5, 10, 12, W4)
    # Drop shadow
    cv.vline(13, 5, 11, C_DARK_WARM)
    cv.hline(5, 11, 14, C_DARK_WARM)

    # Ivory stag skull centerpiece (`x=7..8, y=8..11`) + golden brass crest stud (`y=6`)
    cv.px(7, 6, GOLD_HI)
    cv.px(8, 6, GOLD_PALE)
    cv.rect(7, 8, 8, 10, S_WHT)
    cv.px(7, 11, S_IVORY)
    cv.px(8, 11, S_LIME)

    # Sweeping 6-point branched ivory stag antlers (`x=1..6` left, `x=9..14` right, `y=4..9`)
    antler_pts = [
        # Left antler beam & tines
        (6, 8, S_IVORY), (5, 8, S_WHT), (4, 7, S_WHT), (3, 6, S_IVORY), (2, 5, S_WHT),
        (2, 4, S_WHT), (4, 5, S_WHT), (5, 6, S_LIME), (1, 6, S_IVORY),
        # Right antler beam & tines
        (9, 8, S_LIME), (10, 8, S_IVORY), (11, 7, S_WHT), (12, 6, S_IVORY), (13, 5, S_WHT),
        (13, 4, S_WHT), (11, 5, S_IVORY), (10, 6, S_LIME), (14, 6, S_LIME),
    ]
    for ax, ay, ac in antler_pts:
        cv.px(ax, ay, ac)

    return cv.to_overlay_image()


def _make_sign_pine_ranger_1x1() -> Image.Image:
    """`1x1` (`16x16`) Hanging mountain ranger snow-peak & evergreen pine-tree emblem."""
    cv = GridCanvas(1, 1)
    _paint_iron_bracket(cv)

    # Golden-larch ranger badge frame (`x=2..13, y=4..13`)
    cv.rect(2, 4, 13, 12, SKY_NV1)
    cv.hline(3, 12, 13, SKY_NV0)
    cv.hline(2, 13, 4, W_HI)
    cv.vline(2, 5, 11, W8)
    cv.vline(13, 5, 11, W4)
    cv.px(3, 12, W7)
    cv.px(12, 12, W3)
    cv.hline(4, 11, 13, W3)

    # Crisp white snow-capped mountain peak in background (`x=3..12, y=5..9`)
    cv.hline(4, 6, 6, S_WHT)
    cv.px(5, 5, S_WHT)
    cv.hline(3, 7, 7, SKY_ICE)
    cv.hline(9, 11, 7, S_CREAM)
    cv.px(10, 6, S_WHT)

    # Layered evergreen Alpine pine tree silhouette in foreground (`x=5..10, y=6..12`)
    cv.hline(7, 8, 6, G6)
    cv.hline(6, 9, 7, G4)
    cv.px(7, 7, G6)
    cv.hline(6, 9, 8, G1)
    cv.hline(5, 10, 9, G5)
    cv.hline(6, 8, 9, G6)
    cv.hline(5, 10, 10, G2)
    cv.hline(4, 11, 11, G0)
    cv.hline(5, 9, 11, G3)
    # Pine trunk + brass ranger star at top-right
    cv.rect(7, 12, 8, 12, W6)
    cv.px(11, 5, GOLD_HI)

    # Drop shadow
    cv.vline(14, 5, 12, C_DARK_WARM)
    cv.hline(4, 12, 14, C_DARK_WARM)

    return cv.to_overlay_image()


def _make_addon_sled_skis_2x1() -> Image.Image:
    """`2x1` (`32x16`) Rustic wooden mountain cargo sled, hickory skis & snowshoe leaning beside cabin."""
    cv = GridCanvas(2, 1)

    # Ground contact shadow (`y=14..15`, keeping `x=0..1` and `x=30..31` transparent)
    cv.hline(2, 13, 14, C_DARK_WARM)
    cv.hline(16, 29, 14, C_DARK_WARM)

    # 1. Pair of Tall Waxed Hickory Alpine Skis (`x=3..6, y=1..13`) + Ski Poles (`x=7..9`)
    # Curved ski tips (`y=1..2`)
    cv.px(4, 1, GOLD_PALE)
    cv.px(6, 1, W_HI)
    cv.px(3, 2, GOLD_PALE)
    cv.px(5, 2, W_HI)
    for y in range(3, 14):
        cv.px(3, y, W_HI if y < 8 else W8)
        cv.px(4, y, W4)
        cv.px(5, y, W8 if y < 9 else W7)
        cv.px(6, y, W2)
    # Leather ski bindings at `y=8`
    cv.hline(3, 6, 8, R_DK)
    # Ski pole with round snow basket (`x=8, y=3..13`)
    cv.vline(8, 3, 13, S_LIME)
    cv.px(8, 3, R_HI)       # leather grip
    cv.hline(7, 9, 11, I2)  # snow basket ring

    # 2. Woven Ash-Frame Teardrop Snowshoe (`x=10..14, y=6..13`)
    cv.hline(11, 13, 6, W_HI)
    cv.vline(10, 7, 11, W_HI)
    cv.vline(14, 7, 11, W4)
    cv.hline(11, 13, 12, W6)
    cv.px(12, 13, W3)
    # Rawhide lattice webbing inside snowshoe (`x=11..13, y=7..11`)
    for wy in range(7, 12):
        for wx in range(11, 14):
            cv.px(wx, wy, GOLD_PALE if (wx + wy) % 2 == 0 else W5)
    cv.hline(11, 13, 9, R_MD)  # boot harness strap

    # 3. 3/4 Wooden Mountain Cargo Sled (*Hornschlitten*, `x=16..29, y=5..13`)
    # Upturned curved iron-shod front horns (`x=16..18, y=5..12`)
    cv.px(16, 5, GOLD_PALE)
    cv.px(17, 5, W8)
    cv.px(16, 6, W_HI)
    cv.px(18, 6, W7)
    cv.vline(16, 7, 11, W8)
    cv.vline(17, 11, 13, I5)
    # Bottom steel-shod sled runners (`x=17..29, y=12..13`) + upright stanchions
    cv.hline(17, 29, 13, I6)
    cv.hline(18, 28, 12, W2)
    for sx in (19, 24, 28):
        cv.vline(sx, 10, 12, W4)

    # Slatted pine cargo deck (`x=18..29, y=8..10`)
    cv.rect(18, 8, 29, 10, W7)
    cv.hline(18, 29, 8, W_HI)
    cv.hline(18, 29, 10, W3)

    # Rolled scarlet-and-cream mountain rescue wool blanket & rope strapped on sled (`x=20..27, y=5..8`)
    cv.rect(20, 5, 27, 8, R_HI)
    cv.hline(20, 27, 5, R_SCARLET)
    cv.hline(20, 27, 6, S_CREAM)  # white alpine blanket stripe!
    cv.hline(20, 27, 8, R_DK)
    # Leather cargo straps buckling blanket to sled
    cv.vline(22, 5, 9, W2)
    cv.vline(25, 5, 9, W2)
    cv.px(22, 6, GOLD_HI)
    cv.px(25, 6, GOLD_HI)

    return cv.to_overlay_image()


def _make_addon_wood_chop_2x1() -> Image.Image:
    """`2x1` (`32x16`) Pine chopping stump with embedded steel axe & cross-stacked split logs."""
    cv = GridCanvas(2, 1)

    # Ground shadow & scattered golden woodchips (`y=14`)
    cv.hline(3, 12, 14, C_DARK_WARM)
    cv.hline(15, 29, 14, C_DARK_WARM)
    cv.px(2, 13, GOLD_PALE)
    cv.px(13, 13, W_HI)
    cv.px(14, 14, S_PINE_END)

    # 1. Heavy Cylindrical Pine Chopping Block Stump (`x=3..11, y=7..13`)
    # Bark cylinder body (`y=9..13`)
    for y in range(9, 14):
        for x in range(3, 12):
            if x == 3:
                col = W6
            elif x in (10, 11):
                col = W1 if x == 11 else W2
            else:
                col = W4 if (x + y) % 2 == 0 else W3
            cv.px(x, y, col)
    # Sunlit pale pine end-grain top ellipse (`x=3..11, y=7..9`) with concentric growth ring
    cv.hline(4, 10, 7, S_WHT)
    cv.hline(3, 11, 8, S_PINE_END)
    cv.hline(4, 10, 9, W_HI)
    cv.hline(5, 9, 8, S_IVORY)
    cv.px(7, 8, W7)  # heartwood pith

    # 2. Gleaming Woodcutter's Felling Axe Embedded in Stump (`x=6..13, y=1..8`)
    # Flared steel axe head bitten into wood at `x=6..10, y=5..8`
    cv.rect(6, 5, 9, 7, I7)
    cv.hline(6, 9, 5, S_WHT)
    cv.vline(6, 6, 8, S_CREAM)  # sharp bright bevel edge buried in stump!
    cv.vline(9, 5, 7, I3)
    cv.px(10, 5, I2)
    # Angled curved ash handle rising up-right (`x=9..13, y=1..5`)
    for step in range(5):
        hx = 9 + step
        hy = 5 - step
        cv.px(hx, hy, GOLD_PALE if step < 3 else W_HI)
        cv.px(hx, hy + 1, W4)

    # 3. Neat Alpine Stacked Split Firewood Pile (`x=16..28, y=5..13`) between twin stakes
    # Left & right vertical retaining stakes (`x=15` and `x=29`, `y=5..13`)
    cv.vline(15, 5, 13, W7)
    cv.vline(29, 5, 13, W2)

    # 3 tiers of split logs showing pale triangular pine end-faces (`x=16..24`) + bark sides (`x=25..28`)
    log_rows = [
        (11, (16, 19, 22)),
        (8, (17, 20, 23)),
        (5, (18, 21)),
    ]
    for ly, xs in log_rows:
        # 3/4 bark cylinder backs extending right (`x=20..28, y=ly..ly+2`)
        x_bark_start = xs[0] + 2
        cv.rect(x_bark_start, ly, 28, ly + 2, W5)
        cv.hline(x_bark_start, 28, ly, W7)
        cv.hline(x_bark_start, 28, ly + 2, W2)
        # Pale split heartwood end-faces on left (`3x3` each)
        for lx in xs:
            cv.rect(lx, ly, lx + 2, ly + 2, S_PINE_END)
            cv.px(lx, ly, S_WHT)
            cv.px(lx + 2, ly + 2, W_HI)
            cv.vline(lx + 2, ly, ly + 2, W6)
            cv.hline(lx, lx + 2, ly + 2, W3)

    return cv.to_overlay_image()


def author_c31_parts() -> list[Path]:
    """Author and strictly verify all 8 `c31_*` Alpine & Highland parts."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    saved = [
        save_verified_part(_make_roof_stone_shingle(variant_b=False), PARTS_DIR / "c31_roof_stone_shingle_a.png", check_dark0=True),
        save_verified_part(_make_roof_stone_shingle(variant_b=True), PARTS_DIR / "c31_roof_stone_shingle_b.png", check_dark0=True),
        save_verified_part(_make_alpine_eave_beam_m(), PARTS_DIR / "c31_alpine_eave_beam_m.png", check_dark0=True),
        save_verified_part(_make_balcony_carved_2x1(), PARTS_DIR / "c31_balcony_carved_2x1.png"),
        save_verified_part(_make_sign_antler_1x1(), PARTS_DIR / "c31_sign_antler_1x1.png"),
        save_verified_part(_make_sign_pine_ranger_1x1(), PARTS_DIR / "c31_sign_pine_ranger_1x1.png"),
        save_verified_part(_make_addon_sled_skis_2x1(), PARTS_DIR / "c31_addon_sled_skis_2x1.png"),
        save_verified_part(_make_addon_wood_chop_2x1(), PARTS_DIR / "c31_addon_wood_chop_2x1.png"),
    ]
    return saved


# =============================================================================
# PART B — ASSEMBLE 10 DIVERSE ALPINE & HIGHLAND CHALETS & LODGES (`cat: "town"`)
# =============================================================================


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
    skip_south_cols: set[int] | None = None,
) -> list[dict[str, Any]]:
    """Stamp a stone-parapet flat-roof volume (`x0 .. x0+w-1`, `y_north .. y_north+deck_rows`)."""
    stamps: list[dict[str, Any]] = []
    x1 = x0 + w - 1
    y_south = y_north + deck_rows
    skip_s = skip_south_cols or set()

    stamps.append({"part": "rd_parapet_north_nw_1x1" if west_parapet else "rd_parapet_north_m_1x1", "x": x0, "y": y_north})
    for cx in range(x0 + 1, x1):
        stamps.append({"part": "rd_parapet_north_m_1x1", "x": cx, "y": y_north})
    stamps.append({"part": "rd_parapet_north_ne_1x1" if east_parapet else "rd_parapet_north_m_1x1", "x": x1, "y": y_north})

    n_var = len(slab_variants)
    for cy in range(y_north + 1, y_south + 1):
        for cx in range(x0, x1 + 1):
            stamps.append({"part": slab_variants[(cx + cy) % n_var], "x": cx, "y": cy})

    for cy in range(y_north + 1, y_south):
        if west_parapet:
            stamps.append({"part": "rd_parapet_west_1x1", "x": x0, "y": cy})
        if east_parapet:
            stamps.append({"part": "rd_parapet_east_1x1", "x": x1, "y": cy})

    if south_parapet:
        for cx in range(x0, x1 + 1):
            if cx in skip_s:
                continue
            if cx == x0 and west_parapet:
                sp = "rd_parapet_south_sw_1x1"
            elif cx == x1 and east_parapet:
                sp = "rd_parapet_south_se_1x1"
            else:
                sp = "rd_parapet_south_m_1x1"
            stamps.append({"part": sp, "x": cx, "y": y_south})

    return stamps


def _alpine_eave_span(x0: int, y: int, w: int) -> list[dict[str, Any]]:
    """Stamp overhanging Alpine carved larch purlin eave (`c31_alpine_eave_beam_m`) across `w` tiles."""
    return [{"part": "c31_alpine_eave_beam_m", "x": cx, "y": y} for cx in range(x0, x0 + w)]


def _turf_log_eave_span(x0: int, y: int, w: int) -> list[dict[str, Any]]:
    """Stamp mossy birch-bark & notched oak log retaining eave (`c22_turf_eave_log_m`) across `w` tiles."""
    return [{"part": "c22_turf_eave_log_m", "x": cx, "y": y} for cx in range(x0, x0 + w)]


def build_10_alpine_chalet_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []
    shingle_slabs = ["c31_roof_stone_shingle_a", "c31_roof_stone_shingle_b"]
    timber_slabs = ["c12_roof_timber_flat_a", "c12_roof_timber_flat_b"]
    turf_slabs = ["c22_slab_turf_green_a", "c22_slab_turf_green_b"]
    slate_slabs = ["c11_slab_slate_a", "c11_slab_slate_b"]

    # =========================================================================
    # 1. `c31_swiss_balcony_chalet` — 고원 목조 발코니 샬레 (11x9, large)
    #    Iconic Alpine stone-1F + honey-plank-2F chalet with twin carved red-geranium
    #    balconies (`c31_balcony_carved_2x1`), boulder-weighted flat shingle roof
    #    (`c31_roof_stone_shingle_*`) & 1-tile north recessed woodshed annex (`SD1`)!
    # =========================================================================
    b1_stamps: list[dict[str, Any]] = [
        # Dark backing behind forward wing's right edge (`x=6, y=4..7`)
        {"part": "bg_wall_slate1f_mA", "x": 6, "y": 4},
        {"part": "bg_wall_slate1f_mA", "x": 6, "y": 6},

        # Recessed Right 4w 1-Story Woodshed & Pantry Annex (`x=7..10, y=3..7`, baseline `y=7` — 1 tile north!)
        *_flat_parapet_deck(7, 3, 4, 1, shingle_slabs, west_parapet=False, east_parapet=True),
        *_alpine_eave_span(7, 5, 4),
        {
            "macro": "wall_span",
            "x": 7, "y": 6, "w": 4,
            "left": "wt_wall_cobble1f_mA",
            "mids": ["wt_wall_cobble1f_mB", "wt_wall_cobble1f_mA"],
            "right": "wt_wall_cobble1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 6},
        {"part": "tc_win_flowerbox_lit_2w", "x": 8, "y": 6},
        # Sunny south yard with chopping stump & split firewood (`x=8..9, y=8`)
        {"part": "c31_addon_wood_chop_2x1", "x": 8, "y": 8},

        # Forward Left 7w 2-Story Iconic Swiss Balcony Chalet (`x=0..6, y=0..8`, baseline `y=8`)
        *_flat_parapet_deck(0, 1, 7, 2, shingle_slabs),
        {"part": "wt_chimney_stone_2x2", "x": 1, "y": 0},
        {"part": "c11_roof_hatch_1x1", "x": 5, "y": 2},
        # 2F Seasoned Honey-Larch Plank Wall (`x=0..6, y=4..5`)
        {
            "macro": "wall_span",
            "x": 0, "y": 4, "w": 7,
            "left": "nr_wall_plank2f_l",
            "mids": ["nr_wall_plank2f_mA", "nr_wall_plank2f_mB"],
            "right": "nr_wall_plank2f_r",
        },
        {"part": "tc_win_casement_lit_2w", "x": 1, "y": 4},
        {"part": "c01_sign_home_wreath_1x1", "x": 3, "y": 4},
        {"part": "tc_win_casement_lit_2w", "x": 4, "y": 4},
        # Cantilevered 2F Swiss Carved Wooden Balconies with Red Geraniums (`y=6`)
        {
            "macro": "band_span",
            "x": 0, "y": 6, "w": 7,
            "left": "nr_band_oak_l",
            "mids": ["nr_band_oak_m"],
            "right": "nr_band_oak_r",
        },
        {"part": "c31_balcony_carved_2x1", "x": 1, "y": 6},
        {"part": "c31_balcony_carved_2x1", "x": 4, "y": 6},
        # 1F Sturdy Mountain Cobble Plinth (`x=0..6, y=7..8`)
        {
            "macro": "wall_span",
            "x": 0, "y": 7, "w": 7,
            "left": "wt_wall_cobble1f_l",
            "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
            "right": "wt_wall_cobble1f_r",
        },
        {"part": "tc_win_flowerbox_lit_2w", "x": 1, "y": 7},
        {"part": "addon_lantern_lit", "x": 3, "y": 7},
        {"part": "cavity_arch_2x2", "x": 4, "y": 7},
    ]
    buildings.append({
        "id": "c31_swiss_balcony_chalet",
        "name": "고원 목조 발코니 샬레",
        "enName": "Alpine Carved-Balcony Timber Chalet",
        "description": "강돌을 얹어 바람을 견디는 낙엽송 너와 평지붕 아래 붉은 제라늄 꽃이 만발한 조각 나무 발코니 2층과 견고한 산악 자연석 1층, 장작 패는 그루터기 별채가 어우러진 알프스풍 목조 샬레.",
        "cat": "town",
        "interior": ["house", "living"],
        "tags": [
            *COMMON_ALPINE_TAGS,
            "발코니샬레", "스위스집", "고원민가", "목조주택", "꽃발코니", "돌누름지붕", "민가",
            "swiss-chalet", "balcony-house", "geraniums", "mountain-home",
        ],
        "width": 11,
        "height": 9,
        "stamps": b1_stamps,
        "doorEvents": [
            {
                "x": 4, "y": 7, "w": 2, "h": 2,
                "cavity": "cavity_arch_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    # =========================================================================
    # 2. `c31_boulder_roof_refuge` — 돌누름 평지붕 산악 대피소 (8x7, medium)
    #    Sturdy stone & log mountain shelter topped with `c31_roof_stone_shingle_*`,
    #    smoking hearth chimney, glowing candlelit window & leaning cargo sled/skis!
    # =========================================================================
    b2_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 4},

        # Recessed Right 3w Gear & Fuel Cache Wing (`x=5..7, y=1..5`, baseline `y=5` — 1 tile north!)
        *_flat_parapet_deck(5, 1, 3, 1, shingle_slabs, west_parapet=False, east_parapet=True),
        *_alpine_eave_span(5, 3, 3),
        {
            "macro": "wall_span",
            "x": 5, "y": 4, "w": 3,
            "left": "mc_wall_field1f_mA",
            "mids": ["mc_wall_field1f_mB"],
            "right": "mc_wall_field1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 2},
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 4},
        {"part": "ci_win_green_1w", "x": 6, "y": 4},
        # Leaning wooden mountain rescue sled & skis on south forecourt (`x=5..6, y=6`)
        {"part": "c31_addon_sled_skis_2x1", "x": 5, "y": 6},

        # Forward Left 5w Boulder-Weighted Shingle Refuge (`x=0..4, y=0..6`, baseline `y=6`)
        *_flat_parapet_deck(0, 1, 5, 2, shingle_slabs),
        {"part": "ci_chimney_hearth_2x2", "x": 1, "y": 0},
        *_alpine_eave_span(0, 4, 5),
        {
            "macro": "wall_span",
            "x": 0, "y": 5, "w": 5,
            "left": "mc_wall_field1f_l",
            "mids": ["mc_wall_field1f_mA", "mc_wall_field1f_mB"],
            "right": "mc_wall_field1f_r",
        },
        {"part": "c03_win_warm_hearth_2w", "x": 1, "y": 5},
        {"part": "cavity_single_1x2", "x": 3, "y": 5},
        {"part": "addon_lantern_lit", "x": 4, "y": 5},
    ]
    buildings.append({
        "id": "c31_boulder_roof_refuge",
        "name": "돌누름 평지붕 산악 대피소",
        "enName": "Boulder-Weighted Flat-Roof Mountain Refuge",
        "description": "거센 설풍에 날아가지 않도록 둥근 강돌로 눌러 고정한 통나무 너와 평지붕과 벽난로 굴뚝, 따뜻한 화덕 창문, 나무 썰매·설피가 비치된 아늑한 산악 대피소.",
        "cat": "town",
        "interior": ["tavern", "house"],
        "tags": [
            *COMMON_ALPINE_TAGS,
            "산악대피소", "비박산장", "돌지붕", "너와지붕", "등산객숙소", "설산오두막",
            "refuge", "bivouac", "boulder-roof", "mountain-hut", "shelter",
        ],
        "width": 8,
        "height": 7,
        "stamps": b2_stamps,
        "doorEvents": [
            {
                "x": 3, "y": 5, "w": 1, "h": 2,
                "cavity": "cavity_single_1x2",
                "doorClosed": "door_oak_single_f0",
                "doorStrip": "door_oak_single_strip",
            },
        ],
    })

    # =========================================================================
    # 3. `c31_ranger_watch_lodge` — 산림 감시원·레인저 본부 (11x9, large)
    #    Cohesive flat-deck timber ranger lodge (`x=0..6`, baseline `y=7`) paired
    #    with **+1 tile FORWARD offset** (`y=8`) 3-story Alpine timber balcony
    #    lookout tower (`x=7..10`, `y=0..8`) & hanging pine ranger emblem!
    # =========================================================================
    b3_stamps: list[dict[str, Any]] = [
        # Dark backing at step-forward tower seam (`x=7, y=2..7`)
        {"part": "bg_wall_slate1f_mA", "x": 7, "y": 3},
        {"part": "bg_wall_slate1f_mA", "x": 7, "y": 5},
        {"part": "bg_wall_slate1f_mA", "x": 7, "y": 7},

        # Recessed Left 7w Flat-Deck Timber Ranger HQ (`x=0..6, y=1..7`, baseline `y=7` — 1 tile north!)
        {"part": "wt_chimney_stone_2x2", "x": 1, "y": 1},
        *_flat_parapet_deck(0, 2, 7, 1, timber_slabs, west_parapet=True, east_parapet=False),
        *_alpine_eave_span(0, 4, 7),
        {
            "macro": "band_span",
            "x": 0, "y": 5, "w": 7,
            "left": "wt_band_l",
            "mids": ["wt_band_m"],
            "right": "wt_band_m",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 6, "w": 7,
            "left": "wt_wall_cobble1f_l",
            "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
            "right": "wt_wall_cobble1f_mB",
        },
        {"part": "wt_win_timber_lit_2w", "x": 1, "y": 6},
        {"part": "cavity_double_2x2", "x": 3, "y": 6},
        {"part": "c31_sign_pine_ranger_1x1", "x": 5, "y": 6},
        {"part": "addon_lantern_lit", "x": 6, "y": 6},
        # Vertical AO shadow seam cast by +1 forward lookout tower onto recessed lodge (`x=6, y=3..7`)
        {"part": "c12_ao_seam_left_1x3", "x": 6, "y": 3},
        {"part": "c12_ao_seam_left_1x3", "x": 6, "y": 5},
        # Trail map & ranger notice board on west forecourt (`x=0..1, y=8`, clear of door lane `x=2..5`!)
        {"part": "c07_addon_notice_board_2x1", "x": 0, "y": 8},

        # +1 Tile FORWARD Projecting 4w Alpine Timber Balcony Lookout Tower (`x=7..10, y=0..8`, baseline `y=8`!)
        *_flat_parapet_deck(7, 0, 4, 1, shingle_slabs),
        {"part": "c21_roof_watch_brazier_1x1", "x": 8, "y": 0},
        {"part": "c21_roof_flagpole_1x2", "x": 9, "y": 0},
        *_alpine_eave_span(7, 2, 4),
        # Upper Timber Fire-Lookout Gallery (`x=7..10, y=3..4`)
        {
            "macro": "wall_span",
            "x": 7, "y": 3, "w": 4,
            "left": "nr_wall_plank2f_l",
            "mids": ["nr_wall_plank2f_mA", "nr_wall_plank2f_mB"],
            "right": "nr_wall_plank2f_r",
        },
        {"part": "tc_win_twin_post_lit_2w", "x": 8, "y": 3},
        # Cantilevered Timber Lookout Balcony Rail (`x=7..10, y=5`)
        {
            "macro": "band_span",
            "x": 7, "y": 5, "w": 4,
            "left": "nr_band_oak_l",
            "mids": ["nr_band_oak_m"],
            "right": "nr_band_oak_r",
        },
        {"part": "c31_balcony_carved_2x1", "x": 8, "y": 5},
        # Stone Belt & Sturdy Mountain Cobble Watchtower Base (`x=7..10, y=6..8`)
        {
            "macro": "band_span",
            "x": 7, "y": 6, "w": 4,
            "left": "wt_band_l",
            "mids": ["wt_band_m"],
            "right": "wt_band_r",
        },
        {
            "macro": "wall_span",
            "x": 7, "y": 7, "w": 4,
            "left": "wt_wall_cobble1f_l",
            "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
            "right": "wt_wall_cobble1f_r",
        },
        {"part": "tw_win_arrow_slit_1w", "x": 8, "y": 7},
        {"part": "c31_sign_pine_ranger_1x1", "x": 9, "y": 7},
    ]
    buildings.append({
        "id": "c31_ranger_watch_lodge",
        "name": "산림 감시원·레인저 본부",
        "enName": "Mountain Ranger Watchtower Lodge",
        "description": "소나무 문장 간판과 등산로 게시판이 걸린 2층 목조 평지붕 레인저 본부 우측 앞으로 목조 발코니 산불 감시 망루가 한 칸 전진 배치된 산림 경비 본부.",
        "cat": "town",
        "interior": ["guard_room", "waiting_room"],
        "tags": [
            *COMMON_ALPINE_TAGS,
            "레인저본부", "산림감시소", "산불감시탑", "망루산장", "순찰대", "경비초소",
            "ranger-station", "watchtower", "forestry", "lookout-lodge", "patrol",
        ],
        "width": 11,
        "height": 9,
        "stamps": b3_stamps,
        "doorEvents": [
            {
                "x": 3, "y": 6, "w": 2, "h": 2,
                "cavity": "cavity_double_2x2",
                "doorClosed": "door_tavern_double_f0",
                "doorStrip": "door_tavern_double_strip",
            },
        ],
    })

    # =========================================================================
    # 4. `c31_mountain_pass_toll` — 고갯길 관문·구조 대피소 (12x9, large)
    #    Fortified fieldstone & log mountain-pass post (`x=0..7`, baseline `y=8`)
    #    with 1-tile north recessed arched side pass shelter (`x=8..11`, baseline `y=7`),
    #    warming fire brazier & rescue sled gear!
    # =========================================================================
    b4_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 7, "y": 4},
        {"part": "bg_wall_slate1f_mA", "x": 7, "y": 6},

        # Recessed Right 4w Arched Mountain-Pass Caravan Shelter (`x=8..11, y=2..7`, baseline `y=7` — 1 tile north!)
        *_flat_parapet_deck(8, 2, 4, 1, shingle_slabs, west_parapet=False, east_parapet=True),
        *_alpine_eave_span(8, 4, 4),
        {
            "macro": "band_span",
            "x": 8, "y": 5, "w": 4,
            "left": "ge_band_stone_m",
            "mids": ["ge_band_stone_m"],
            "right": "ge_band_stone_r",
        },
        {"part": "cg_arcade_armory_bay", "x": 8, "y": 6},
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 6},
        # Blazing mountain rescue brazier in front of arched pass shelter (`x=9..10, y=8`)
        {"part": "c09_addon_brazier_2x1", "x": 9, "y": 8},

        # Forward Left 8w Fortified Log & Fieldstone Pass Rescue Post (`x=0..7, y=0..8`, baseline `y=8`)
        *_flat_parapet_deck(0, 1, 8, 2, shingle_slabs),
        {"part": "wt_chimney_stone_2x2", "x": 1, "y": 0},
        {"part": "c21_roof_watch_brazier_1x1", "x": 5, "y": 2},
        # 2F Heavy Seasoned Timber Guard Floor (`x=0..7, y=4..5`)
        {
            "macro": "wall_span",
            "x": 0, "y": 4, "w": 8,
            "left": "wt_wall_clap2f_l",
            "mids": ["wt_wall_clap2f_mA", "wt_wall_clap2f_mB"],
            "right": "wt_wall_clap2f_r",
        },
        {"part": "wt_win_timber_lit_2w", "x": 1, "y": 4},
        {"part": "c09_sign_guard_crest_1x1", "x": 3, "y": 4},
        {"part": "wt_win_timber_lit_2w", "x": 5, "y": 4},
        # Heavy Oak Tie-Beam (`x=0..7, y=6`)
        {
            "macro": "band_span",
            "x": 0, "y": 6, "w": 8,
            "left": "wt_band_l",
            "mids": ["wt_band_m"],
            "right": "wt_band_r",
        },
        # 1F Fortified Mountain Fieldstone Plinth (`x=0..7, y=7..8`)
        {
            "macro": "wall_span",
            "x": 0, "y": 7, "w": 8,
            "left": "mc_wall_field1f_l",
            "mids": ["mc_wall_field1f_mA", "mc_wall_field1f_mB"],
            "right": "mc_wall_field1f_r",
        },
        {"part": "c09_win_prison_bars_1w", "x": 1, "y": 7},
        {"part": "addon_lantern_lit", "x": 2, "y": 7},
        {"part": "cavity_arch_2x2", "x": 3, "y": 7},
        {"part": "c31_addon_sled_skis_2x1", "x": 5, "y": 8},
        {"part": "c09_banner_shield_1x2", "x": 7, "y": 7},
    ]
    buildings.append({
        "id": "c31_mountain_pass_toll",
        "name": "고갯길 관문·구조 대피소",
        "enName": "Mountain-Pass Toll & Rescue Post",
        "description": "험준한 설령 고갯길을 지키는 화강암·통나무 2층 관문 초소에 구조용 썰매 장비가 기대어 있고, 우측 뒤로 한 칸 물러선 석조 아치 대피 처마 앞에 온기를 지피는 화로가 놓인 구조 초소.",
        "cat": "town",
        "interior": ["waiting_room", "guard_room"],
        "tags": [
            *COMMON_ALPINE_TAGS,
            "고갯길관문", "검문소", "구조대피소", "산악초소", "통행세", "봉화화로",
            "mountain-pass", "tollhouse", "rescue-post", "checkpoint", "brazier",
        ],
        "width": 12,
        "height": 9,
        "stamps": b4_stamps,
        "doorEvents": [
            {
                "x": 3, "y": 7, "w": 2, "h": 2,
                "cavity": "cavity_arch_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    # =========================================================================
    # 5. `c31_alpine_gear_outfitter` — 산악 장비·썰매 상점 (9x8, large/medium)
    #    Stepped timber & stone flat-deck mountain outfitter (`x=0..5`, baseline `y=7`)
    #    + recessed right gear shed (`x=6..8`, baseline `y=6`) with sled/skis prop,
    #    shopfront awning, rooftop hoist & warm lantern!
    # =========================================================================
    b5_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 5, "y": 3},
        {"part": "bg_wall_slate1f_mA", "x": 5, "y": 5},

        # Recessed Right 3w Sled & Rope Display Annex (`x=6..8, y=2..6`, baseline `y=6` — 1 tile north!)
        *_flat_parapet_deck(6, 2, 3, 1, shingle_slabs, west_parapet=False, east_parapet=True),
        *_alpine_eave_span(6, 4, 3),
        {
            "macro": "wall_span",
            "x": 6, "y": 5, "w": 3,
            "left": "wt_wall_clap2f_mA",
            "mids": ["wt_wall_clap2f_mB"],
            "right": "wt_wall_clap2f_r",
        },
        {"part": "lf_ao_wing_seam_1x3", "x": 6, "y": 2},
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 5},
        {"part": "nr_win_narrow_shop_1w", "x": 7, "y": 5},
        # Timber deck display apron with mountain sled, skis & snowshoes (`x=6..8, y=7`)
        {"part": "c12_roof_timber_flat_a", "x": 6, "y": 7},
        {"part": "c12_roof_timber_flat_b", "x": 7, "y": 7},
        {"part": "c12_roof_timber_flat_a", "x": 8, "y": 7},
        {"part": "c31_addon_sled_skis_2x1", "x": 6, "y": 7},

        # Forward Left 6w 2-Story Timber & Stone Outfitter (`x=0..5, y=0..7`, baseline `y=7`)
        *_flat_parapet_deck(0, 0, 6, 2, timber_slabs),
        {"part": "c12_roof_cargo_hoist_2x2", "x": 1, "y": 0},
        {"part": "c11_roof_hatch_1x1", "x": 4, "y": 1},
        # 2F Honey-Plank Loft (`x=0..5, y=3..4`)
        {
            "macro": "wall_span",
            "x": 0, "y": 3, "w": 6,
            "left": "nr_wall_plank2f_l",
            "mids": ["nr_wall_plank2f_mA", "nr_wall_plank2f_mB"],
            "right": "nr_wall_plank2f_r",
        },
        {"part": "wt_win_timber_lit_2w", "x": 1, "y": 3},
        {"part": "tc_win_casement_lit_1w", "x": 4, "y": 3},
        # Oak Floor Band + Carved Geranium Balcony (`x=0..5, y=5`)
        {
            "macro": "band_span",
            "x": 0, "y": 5, "w": 6,
            "left": "nr_band_oak_l",
            "mids": ["nr_band_oak_m"],
            "right": "nr_band_oak_r",
        },
        {"part": "c31_balcony_carved_2x1", "x": 1, "y": 5},
        # 1F Stone Outfitter Shopfront (`x=0..5, y=6..7`)
        {
            "macro": "wall_span",
            "x": 0, "y": 6, "w": 6,
            "left": "nr_wall_stone1f_l",
            "mids": ["nr_wall_stone1f_mA", "nr_wall_stone1f_mB"],
            "right": "nr_wall_stone1f_r",
        },
        {"part": "tc_win_shop_awning_2w", "x": 1, "y": 6},
        {"part": "cavity_single_1x2", "x": 3, "y": 6},
        {"part": "addon_lantern_lit", "x": 4, "y": 6},
        {"part": "c31_sign_pine_ranger_1x1", "x": 5, "y": 6},
    ]
    buildings.append({
        "id": "c31_alpine_gear_outfitter",
        "name": "산악 장비·썰매 상점",
        "enName": "Alpine Sled & Mountaineering Outfitter",
        "description": "화물 도르래가 달린 목조 갑판 평지붕과 차양 진열창을 갖춘 산악 등반 장비점 본채 옆으로, 나무 썰매·스키·설피가 전시된 단차 별채 데크가 이어진 고원 잡화 상점.",
        "cat": "town",
        "interior": ["shop", "general_store"],
        "tags": [
            *COMMON_ALPINE_TAGS,
            "산악상점", "장비점", "썰매상점", "등산용품", "잡화점", "보급소", "차양상점",
            "outfitter", "mountaineering", "sled-shop", "gear-shop", "general-store",
        ],
        "width": 9,
        "height": 8,
        "stamps": b5_stamps,
        "doorEvents": [
            {
                "x": 3, "y": 6, "w": 1, "h": 2,
                "cavity": "cavity_single_1x2",
                "doorClosed": "door_oak_single_f0",
                "doorStrip": "door_oak_single_strip",
            },
        ],
    })

    # =========================================================================
    # 6. `c31_highland_cheese_chalet` — 고원 목동 치즈·유제품 산장 (10x8, large)
    #    Reverse-L Highland Dairy: Recessed Left 4w Cool Turf-Sod Cheese Cellar
    #    (`x=0..3`, baseline `y=6`) + Forward Right 6w Boulder-Shingle Hearth Chalet
    #    (`x=4..9`, baseline `y=7`) with hay bales, chopping stump & stone hearth!
    # =========================================================================
    b6_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 4},
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 6},

        # Recessed Left 4w Wildflower Turf-Roof Cheese Aging Cellar (`x=0..3, y=2..6`, baseline `y=6` — 1 tile north!)
        *_flat_parapet_deck(0, 2, 4, 1, turf_slabs, west_parapet=True, east_parapet=False),
        *_turf_log_eave_span(0, 4, 4),
        {
            "macro": "wall_span",
            "x": 0, "y": 5, "w": 4,
            "left": "mc_wall_field1f_l",
            "mids": ["mc_wall_field1f_mA", "mc_wall_field1f_mB"],
            "right": "mc_wall_field1f_mB",
        },
        {"part": "mc_win_cellar_grate_1w", "x": 1, "y": 5},
        {"part": "ci_win_green_1w", "x": 2, "y": 5},
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 4},
        # Sunny south dairy farmyard (`x=0..3, y=7`): golden hay bales + chopping stump!
        {"part": "c10_addon_hay_bales_2x1", "x": 0, "y": 7},
        {"part": "c31_addon_wood_chop_2x1", "x": 2, "y": 7},

        # Forward Right 6w Boulder-Shingle Hearth Dairy Chalet (`x=4..9, y=0..7`, baseline `y=7`)
        *_flat_parapet_deck(4, 1, 6, 2, shingle_slabs),
        {"part": "ci_chimney_hearth_2x2", "x": 5, "y": 0},
        {"part": "c13_roof_potted_herbs_2x1", "x": 7, "y": 2},
        *_alpine_eave_span(4, 4, 6),
        {
            "macro": "band_span",
            "x": 4, "y": 5, "w": 6,
            "left": "wt_band_l",
            "mids": ["wt_band_m"],
            "right": "wt_band_r",
        },
        {
            "macro": "wall_span",
            "x": 4, "y": 6, "w": 6,
            "left": "ci_wall_plaster1f_l",
            "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"],
            "right": "ci_wall_plaster1f_r",
        },
        {"part": "addon_lantern_lit", "x": 4, "y": 6},
        {"part": "cavity_single_1x2", "x": 5, "y": 6},
        {"part": "ci_win_green_flowerbox_2w", "x": 7, "y": 6},
    ]
    buildings.append({
        "id": "c31_highland_cheese_chalet",
        "name": "고원 목동 치즈·유제품 산장",
        "enName": "Highland Shepherd Cheese & Dairy Chalet",
        "description": "구리 치즈 솥을 끓이는 화덕 굴뚝과 돌누름 너와 평지붕 본채 좌측 뒤로 서늘한 초원 뗏장 지붕 숙성 저장고가 맞물리고, 앞마당에 건초더미와 도끼 찍힌 장작 그루터기가 놓인 목동 유제품 산장.",
        "cat": "town",
        "interior": ["shop", "house"],
        "tags": [
            *COMMON_ALPINE_TAGS,
            "치즈산장", "유제품상점", "목동오두막", "고원목장", "초원지붕", "낙농가",
            "cheese-chalet", "dairy", "shepherd-hut", "pasture", "creamery",
        ],
        "width": 10,
        "height": 8,
        "stamps": b6_stamps,
        "doorEvents": [
            {
                "x": 5, "y": 6, "w": 1, "h": 2,
                "cavity": "cavity_single_1x2",
                "doorClosed": "door_oak_single_f0",
                "doorStrip": "door_oak_single_strip",
            },
        ],
    })

    # =========================================================================
    # 7. `c31_cliffside_balcony_lodge` — 절벽 전망 발코니 산장 여관 (12x10, large)
    #    Grand 2-tier overhanging Alpine balcony lodge (`x=0..7`, baseline `y=9`)
    #    + recessed cliffside panorama terrace wing (`x=8..11`, baseline `y=8`)
    #    with warm candlelit hearth windows, twin stone chimneys & stone plinth!
    # =========================================================================
    b7_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 7, "y": 5},
        {"part": "bg_wall_slate1f_mA", "x": 7, "y": 7},

        # Recessed Right 4w Cliffside Panorama Terrace Wing (`x=8..11, y=1..8`, baseline `y=8` — 1 tile north!)
        # Chimney seated at `y=1` (`y_north - 1`) so its flashing embeds cleanly into the `y=2` roof deck!
        {"part": "wt_chimney_stone_2x2", "x": 9, "y": 1},
        *_flat_parapet_deck(8, 2, 4, 2, timber_slabs, west_parapet=False, east_parapet=True, skip_south_cols={9, 10}),
        {"part": "c31_balcony_carved_2x1", "x": 9, "y": 4},
        {
            "macro": "wall_span",
            "x": 8, "y": 5, "w": 4,
            "left": "nr_wall_plank2f_mA",
            "mids": ["nr_wall_plank2f_mB", "nr_wall_plank2f_mA"],
            "right": "nr_wall_plank2f_r",
        },
        {"part": "c03_win_warm_hearth_2w", "x": 9, "y": 5},
        {
            "macro": "wall_span",
            "x": 8, "y": 7, "w": 4,
            "left": "wt_wall_cobble1f_mA",
            "mids": ["wt_wall_cobble1f_mB", "wt_wall_cobble1f_mA"],
            "right": "wt_wall_cobble1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 7},
        # Outdoor oak beer/tea table on cliffside south terrace (`x=9..10, y=9`)
        {"part": "c03_addon_tavern_table_2x1", "x": 9, "y": 9},

        # Forward Left 8w Grand Overhanging Alpine Balcony Lodge (`x=0..7, y=0..9`, baseline `y=9`)
        {"part": "wt_chimney_stone_2x2", "x": 1, "y": 0},
        *_flat_parapet_deck(0, 1, 8, 2, shingle_slabs),
        {"part": "c12_roof_lantern_cupola_2x2", "x": 4, "y": 1},
        *_alpine_eave_span(0, 4, 8),
        # 2F Cohesive Honey-Larch Plank Guest Hall (`x=0..7, y=5..6`)
        {
            "macro": "wall_span",
            "x": 0, "y": 5, "w": 8,
            "left": "nr_wall_plank2f_l",
            "mids": ["nr_wall_plank2f_mA", "nr_wall_plank2f_mB"],
            "right": "nr_wall_plank2f_r",
        },
        {"part": "c03_win_warm_hearth_2w", "x": 1, "y": 5},
        {"part": "c03_sign_inn_bed_1x1", "x": 3, "y": 5},
        {"part": "c03_win_warm_hearth_2w", "x": 5, "y": 5},
        # Overhanging 2F Carved Geranium Balcony Course (`x=0..7, y=7`)
        {
            "macro": "band_span",
            "x": 0, "y": 7, "w": 8,
            "left": "nr_band_oak_l",
            "mids": ["nr_band_oak_m"],
            "right": "nr_band_oak_r",
        },
        {"part": "c31_balcony_carved_2x1", "x": 1, "y": 7},
        {"part": "c31_balcony_carved_2x1", "x": 5, "y": 7},
        # Recessed-Look Heavy Mountain Stone Base (`x=0..7, y=8..9`)
        {
            "macro": "wall_span",
            "x": 0, "y": 8, "w": 8,
            "left": "wt_wall_cobble1f_l",
            "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
            "right": "wt_wall_cobble1f_r",
        },
        {"part": "tc_win_casement_lit_1w", "x": 1, "y": 8},
        {"part": "addon_lantern_lit", "x": 2, "y": 8},
        {"part": "cavity_double_2x2", "x": 3, "y": 8},
        {"part": "c03_sign_mug_1x1", "x": 5, "y": 8},
        {"part": "tc_win_casement_lit_1w", "x": 6, "y": 8},
    ]
    buildings.append({
        "id": "c31_cliffside_balcony_lodge",
        "name": "절벽 전망 발코니 산장 여관",
        "enName": "Cliffside Overhanging Balcony Alpine Lodge",
        "description": "쌍굴뚝과 채광 큐폴라가 솟은 돌누름 너와 평지붕 아래 촛불 화덕창과 제라늄 조각 발코니가 돌출하고, 우측 뒤로 한 단 물러선 절벽 전망 테라스동이 이어진 대형 고산 휴양 산장 여관.",
        "cat": "town",
        "interior": ["tavern", "inn_room"],
        "tags": [
            *COMMON_ALPINE_TAGS,
            "산장여관", "절벽산장", "전망여관", "휴양로지", "고산호텔", "여관", "주점",
            "cliffside-lodge", "alpine-inn", "resort-lodge", "panorama-terrace", "tavern",
        ],
        "width": 12,
        "height": 10,
        "stamps": b7_stamps,
        "doorEvents": [
            {
                "x": 3, "y": 8, "w": 2, "h": 2,
                "cavity": "cavity_double_2x2",
                "doorClosed": "door_tavern_double_f0",
                "doorStrip": "door_tavern_double_strip",
            },
        ],
    })

    # =========================================================================
    # 8. `c31_hunters_antler_post` — 사냥꾼 모피·교역 산장 (10x8, large)
    #    2-story rustic log/timber trading post (`x=0..5`, baseline `y=7`) +
    #    1-tile north recessed open-post flat-roof lean-to trading porch (`x=6..9`,
    #    baseline `y=6`) with stag-antler trophy sign, firewood & chopping block!
    # =========================================================================
    b8_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 5, "y": 3},
        {"part": "bg_wall_slate1f_mA", "x": 5, "y": 5},

        # Recessed Right 4w Open-Post Flat-Roof Lean-To Trading Porch (`x=6..9, y=2..6`, baseline `y=6` — 1 tile north!)
        *_flat_parapet_deck(6, 2, 4, 1, timber_slabs, west_parapet=False, east_parapet=True),
        *_turf_log_eave_span(6, 4, 4),
        {
            "macro": "wall_span",
            "x": 6, "y": 5, "w": 4,
            "left": "wt_wall_clap2f_mA",
            "mids": ["wt_wall_clap2f_mB", "wt_wall_clap2f_mA"],
            "right": "wt_wall_clap2f_r",
        },
        {"part": "c10_addon_open_stall_bay_3x2", "x": 6, "y": 5},
        {"part": "lf_ao_wing_seam_1x3", "x": 6, "y": 2},
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 5},
        # Stacked split firewood + chopping stump with embedded axe on south trading yard (`x=6..9, y=7`)!
        {"part": "c01_addon_firewood_2x1", "x": 6, "y": 7},
        {"part": "c31_addon_wood_chop_2x1", "x": 8, "y": 7},

        # Forward Left 6w 2-Story Hunter's Timber & Cobble Trading Cabin (`x=0..5, y=0..7`, baseline `y=7`)
        *_flat_parapet_deck(0, 0, 6, 2, shingle_slabs),
        {"part": "mc_chimney_1x2", "x": 1, "y": 0},
        {"part": "c17_roof_herb_drying_2x1", "x": 3, "y": 1},
        # 2F Weathered Timber Pelt Loft (`x=0..5, y=3..4`)
        {
            "macro": "wall_span",
            "x": 0, "y": 3, "w": 6,
            "left": "wt_wall_clap2f_l",
            "mids": ["wt_wall_clap2f_mA", "wt_wall_clap2f_mB"],
            "right": "wt_wall_clap2f_r",
        },
        {"part": "wt_win_net_shutter_2w", "x": 1, "y": 3},
        {"part": "c31_sign_antler_1x1", "x": 4, "y": 3},
        # Heavy Timber Tie-Beam (`x=0..5, y=5`)
        {
            "macro": "band_span",
            "x": 0, "y": 5, "w": 6,
            "left": "wt_band_l",
            "mids": ["wt_band_m"],
            "right": "wt_band_r",
        },
        # 1F Mountain Cobble Trading Hall (`x=0..5, y=6..7`)
        {
            "macro": "wall_span",
            "x": 0, "y": 6, "w": 6,
            "left": "wt_wall_cobble1f_l",
            "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
            "right": "wt_wall_cobble1f_r",
        },
        {"part": "wt_win_porthole_1w", "x": 1, "y": 6},
        {"part": "cavity_double_2x2", "x": 2, "y": 6},
        {"part": "c31_sign_antler_1x1", "x": 4, "y": 6},
        {"part": "addon_lantern_lit", "x": 5, "y": 6},
    ]
    buildings.append({
        "id": "c31_hunters_antler_post",
        "name": "사냥꾼 모피·교역 산장",
        "enName": "Hunter's Antler & Fur Trading Post",
        "description": "수사슴 뿔 트로피 간판이 내걸린 통나무·자연석 본채 옆으로 개방형 모피 교역 가섭 처마가 한 칸 뒤로 물러서 있고, 앞마당에 장작더미와 도끼 박힌 그루터기가 놓인 사냥꾼 교역 산장.",
        "cat": "town",
        "interior": ["shop", "tavern"],
        "tags": [
            *COMMON_ALPINE_TAGS,
            "사냥꾼산장", "모피교역소", "사슴뿔간판", "수렵인오두막", "교역소", "산골주점",
            "hunters-lodge", "trading-post", "antler-sign", "fur-trader", "trapper",
        ],
        "width": 10,
        "height": 8,
        "stamps": b8_stamps,
        "doorEvents": [
            {
                "x": 2, "y": 6, "w": 2, "h": 2,
                "cavity": "cavity_double_2x2",
                "doorClosed": "door_tavern_double_f0",
                "doorStrip": "door_tavern_double_strip",
            },
        ],
    })

    # =========================================================================
    # 9. `c31_mountain_hermitage` — 고산 석조 평지붕 은둔 수도원 (10x9, large)
    #    Symmetrical T-Plan Highland Sanctuary: Rear 10w Mossy Fieldstone Cloister
    #    (`x=0..9`, baseline `y=7`) + Forward Projecting Central 6w 2-Tier Chapel
    #    (`x=2..7`, baseline `y=8`) crowned with `c19_roof_bell_arch_2x2` & narrow lancets!
    # =========================================================================
    b9_stamps: list[dict[str, Any]] = [
        # Rear Recessed 10w Mossy Fieldstone Cloister & Scriptorium (`x=0..9, y=2..7`, baseline `y=7` — 1 tile north!)
        *_flat_parapet_deck(0, 2, 10, 2, slate_slabs),
        {"part": "tc2_roof_fern_2w", "x": 0, "y": 3},
        {"part": "tc2_roof_fern_2w", "x": 8, "y": 3},
        {
            "macro": "band_span",
            "x": 0, "y": 5, "w": 10,
            "left": "mc_band_l",
            "mids": ["mc_band_m"],
            "right": "mc_band_r",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 6, "w": 10,
            "left": "mc_wall_field1f_l",
            "mids": ["mc_wall_field1f_mA", "mc_wall_field1f_mB"],
            "right": "mc_wall_field1f_r",
        },
        {"part": "mc_win_arch_chapel_1w", "x": 1, "y": 6},
        {"part": "mc_win_arch_chapel_1w", "x": 8, "y": 6},
        {"part": "mc_addon_ivy_wall_1x2", "x": 0, "y": 6},
        {"part": "mc_addon_ivy_wall_1x2", "x": 9, "y": 6},

        # Twin AO shadow seams cast by central projecting sanctuary onto rear wings (`x=1`, `x=8`)
        {"part": "c12_ao_seam_left_1x3", "x": 1, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 6},

        # Cloister herb planters & firewood in front of recessed wings (`x=0..1, y=8` and `x=8..9, y=8`)
        {"part": "c05_addon_herb_planters_2x1", "x": 0, "y": 8},
        {"part": "c01_addon_firewood_2x1", "x": 8, "y": 8},

        # Forward Central 6w 2-Tier Highland Bell-Arch Chapel (`x=2..7, y=0..8`, baseline `y=8`)
        *_flat_parapet_deck(2, 1, 6, 2, slate_slabs),
        {"part": "c19_roof_bell_arch_2x2", "x": 4, "y": 0},
        # Clerestory Upper Stone Tier (`x=2..7, y=4..5`) with symmetric narrow Gothic lancet pairs!
        {
            "macro": "wall_span",
            "x": 2, "y": 4, "w": 6,
            "left": "sl_wall_ashlar_l",
            "mids": ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"],
            "right": "sl_wall_ashlar_r",
        },
        {"part": "sl_win_lancet_pair_2w", "x": 3, "y": 4},
        {"part": "sl_win_lancet_pair_2w", "x": 5, "y": 4},
        {
            "macro": "band_span",
            "x": 2, "y": 6, "w": 6,
            "left": "mc_band_l",
            "mids": ["mc_band_m"],
            "right": "mc_band_r",
        },
        # Ground Mossy Fieldstone Sanctuary Portal (`x=2..7, y=7..8`)
        {
            "macro": "wall_span",
            "x": 2, "y": 7, "w": 6,
            "left": "mc_wall_field1f_l",
            "mids": ["mc_wall_field1f_mA", "mc_wall_field1f_mB"],
            "right": "mc_wall_field1f_r",
        },
        {"part": "addon_lantern_lit", "x": 3, "y": 7},
        {"part": "cavity_arch_2x2", "x": 4, "y": 7},
        {"part": "c19_sign_hearth_cross_1x1", "x": 6, "y": 7},
    ]
    buildings.append({
        "id": "c31_mountain_hermitage",
        "name": "고산 석조 평지붕 은둔 수도원",
        "enName": "Highland Flat-Roof Stone Hermitage",
        "description": "이끼 낀 자연석과 청석 슬래브 평지붕이 2단으로 포개진 고산 은둔 수도원으로, 옥상 석조 종루 아치와 세장한 고딕 랜싯창, 약초 화단 회랑이 고요한 영성을 자아내는 예배당.",
        "cat": "town",
        "interior": ["chapel", "study"],
        "tags": [
            *COMMON_ALPINE_TAGS,
            "수도원", "은둔처", "고산성당", "예배당", "석조종루", "암자", "필사실",
            "hermitage", "monastery", "highland-chapel", "bell-arch", "abbey", "sanctuary",
        ],
        "width": 10,
        "height": 9,
        "stamps": b9_stamps,
        "doorEvents": [
            {
                "x": 4, "y": 7, "w": 2, "h": 2,
                "cavity": "cavity_arch_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    # =========================================================================
    # 10. `c31_highland_sawmill_chalet` — 산골 제재소·목재 작업장 (12x8, large)
    #     Recessed Left 4w Open Lumber Lean-To Yard (`x=0..3`, baseline `y=6`)
    #     with sawn timber logs & chopping block + Forward Center 7w Boulder-Shingle
    #     Mountain Mill (`x=4..10`, baseline `y=7`) + Right 3/4 Waterwheel (`x=10..11`)!
    # =========================================================================
    b10_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 4},
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 6},

        # Recessed Left 4w Open-Post Lumber Drying Lean-To (`x=0..3, y=2..6`, baseline `y=6` — 1 tile north!)
        *_flat_parapet_deck(0, 2, 4, 1, timber_slabs, west_parapet=True, east_parapet=False),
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
        # Sawn logs stack + chopping stump with embedded axe on south lumber yard (`x=0..3, y=7`)!
        {"part": "c04_addon_lumber_logs_2x1", "x": 0, "y": 7},
        {"part": "c31_addon_wood_chop_2x1", "x": 2, "y": 7},

        # Forward Center 7w Timber & Stone Flat-Deck Mountain Sawmill (`x=4..10, y=0..7`, baseline `y=7`)
        *_flat_parapet_deck(4, 1, 7, 2, shingle_slabs),
        {"part": "wt_chimney_stone_2x2", "x": 5, "y": 0},
        {"part": "c12_roof_cargo_hoist_2x2", "x": 8, "y": 1},
        *_alpine_eave_span(4, 4, 7),
        {
            "macro": "band_span",
            "x": 4, "y": 5, "w": 7,
            "left": "wt_band_l",
            "mids": ["wt_band_m"],
            "right": "wt_band_r",
        },
        {
            "macro": "wall_span",
            "x": 4, "y": 6, "w": 7,
            "left": "wt_wall_cobble1f_l",
            "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
            "right": "wt_wall_cobble1f_r",
        },
        {"part": "wt_win_timber_lit_2w", "x": 5, "y": 6},
        {"part": "cavity_double_2x2", "x": 7, "y": 6},
        {"part": "addon_lantern_lit", "x": 9, "y": 6},
        # Side-mounted 3/4 mountain-stream wooden paddle waterwheel bolted onto right mill wall (`x=10..11, y=5..7`)!
        {"part": "c04_waterwheel_side_2x3", "x": 10, "y": 5},
    ]
    buildings.append({
        "id": "c31_highland_sawmill_chalet",
        "name": "산골 제재소·목재 작업장",
        "enName": "Highland Waterwheel Sawmill & Lumber Chalet",
        "description": "계곡 급류로 돌아가는 측면 목제 수차와 화물 인양기·돌누름 너와 평지붕을 갖춘 산골 제재소 본채 좌측 뒤로 개방형 원목 건조 처마와 켜낸 통나무·장작 작업장이 이어진 목공소.",
        "cat": "town",
        "interior": ["carpentry", "workshop"],
        "tags": [
            *COMMON_ALPINE_TAGS,
            "제재소", "목공소", "목재작업장", "산골공방", "물레방아", "원목창고", "벌목장",
            "sawmill", "lumber-mill", "carpentry", "woodshop", "waterwheel", "logging",
        ],
        "width": 12,
        "height": 8,
        "stamps": b10_stamps,
        "doorEvents": [
            {
                "x": 7, "y": 6, "w": 2, "h": 2,
                "cavity": "cavity_double_2x2",
                "doorClosed": "door_tavern_double_f0",
                "doorStrip": "door_tavern_double_strip",
            },
        ],
    })

    return buildings


def main() -> None:
    new_parts = author_c31_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])
    buildings = build_10_alpine_chalet_buildings()
    pack_doc = emit_pack_outputs(
        "cat31_alpine_timber_chalets",
        "산악·고원 통나무·석조 샬레 10종",
        OUT_DIR,
        buildings,
        lib,
        featured_gif_index=0,
    )
    tiers = [f"{b['id']}={b['tier']}({b['width']}x{b['height']})" for b in pack_doc["buildings"]]
    print(
        f"[cat31_alpine_timber_chalets] OK: new_parts={len(new_parts)}, "
        f"types={pack_doc['typesCount']}, unique2LayerTiles={pack_doc['unique2LayerTiles']}, "
        f"pv={pack_doc['pvErrors']}, overlap={pack_doc['overlapErrors']}\n  "
        + "\n  ".join(tiers)
    )


if __name__ == "__main__":
    main()
