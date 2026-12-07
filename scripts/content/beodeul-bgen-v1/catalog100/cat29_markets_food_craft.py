#!/usr/bin/env python3
"""Category 29 (`cat29_markets_food_craft` — 특화 먹거리·양조·제과·정육 상가 10종) Builder.

Wave 1 of the `building-gen-v2` 210→400 catalog expansion.
Authors 8 specialty food-craft 16px modular parts (`c29_*`, strictly locked to the
91-color `beodeul-city.json` palette with `pv=0`, `av=0`, `#000000=0px`, and
non-opaque overlay cells for clean 2-layer `upper` compilation) and assembles 10
distinct RPG food-craft & specialty street shops obeying `building-gen-v2` SD1–SD5:

 1. `c29_artisan_pretzel_bakery` — 화덕 프레첼·사워도우 베이커리 (9x8, featured GIF)
 2. `c29_cheese_dairy_cellar`    — 치즈 숙성·유제품 상점 (9x8)
 3. `c29_butcher_smokehouse`     — 정육점·훈제 육가공 공방 (10x8)
 4. `c29_honey_apiary_parlor`    — 꿀·양봉 허브 찻집 (8x7)
 5. `c29_chandler_soap_maker`    — 양초·비누 장인 공방 (8x8)
 6. `c29_chocolatier_patisserie` — 쇼콜라티에·디저트 부티크 (9x9)
 7. `c29_coffee_spice_roastery`  — 커피·향신료 로스터리 (10x9)
 8. `c29_orchard_cider_house`    — 과수원 사과주·사이다 양조점 (11x8)
 9. `c29_savory_pie_tavern`      — 미트파이·수프 골목 식당 (8x7)
10. `c29_street_stew_kitchen`    — 개방형 거리 국밥·스튜 주방 (10x7)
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
    BGEN_ROOT,
    UnifiedPartLibrary,
    emit_pack_outputs,
    pal_color,
    save_verified_part,
)

PACK_SLUG = "cat29_markets_food_craft"
PACK_TITLE = "특화 먹거리·양조·제과·정육 상가 10종"
OUT_DIR = BGEN_ROOT / "catalog100" / PACK_SLUG
PARTS_DIR = OUT_DIR / "parts"

# -----------------------------------------------------------------------------
# Locked 91-color Beodeul City palette tokens (`beodeul-city.json`, zero #000000)
# -----------------------------------------------------------------------------
DK_UMBER = pal_color("#130d06")
DK_ESP = pal_color("#1e150a")
SHD_WARM = pal_color("#22150c")

# Iron / Slate / Tin / Stone / Marble ramp
I0 = pal_color("#262729")
I1 = pal_color("#37383c")
I2 = pal_color("#4b4b52")
I3 = pal_color("#5a5b62")
I4 = pal_color("#777579")
I5 = pal_color("#797a84")
S_SHD = pal_color("#929391")
S_MD = pal_color("#a8aaa7")
S_LT = pal_color("#c4c6c3")
S_CREAM = pal_color("#dee0dd")
S_WHITE = pal_color("#f7fdff")

# Warm Plaster / Cream / Tallow Wax ramp
P0 = pal_color("#867972")
P1 = pal_color("#9a8c81")
P2 = pal_color("#ad9d94")
P3 = pal_color("#c8b5a8")
P4 = pal_color("#e5d4c3")
P5 = pal_color("#f4ddcc")

# Seasoned Oak / Baked Crust / Cider Barrel ramp
W1 = pal_color("#312210")
W2 = pal_color("#452a17")
W3 = pal_color("#573921")
W4 = pal_color("#653f23")
W5 = pal_color("#885a26")
W6 = pal_color("#ae6930")
W7 = pal_color("#c69250")

# Golden Honey / Cheese / Pretzel Glaze / Candle Flame ramp
GLD0 = pal_color("#ba7033")
GLD1 = pal_color("#c97a33")
GLD2 = pal_color("#fbc10d")
GLD3 = pal_color("#f0df97")

# Crimson Apple / Smoked Ham / Edam Wax / Stew Broth ramp
R0 = pal_color("#341826")
R1 = pal_color("#502120")
R2 = pal_color("#6b2c2b")
R3 = pal_color("#7f3433")
R4 = pal_color("#923b3a")
R5 = pal_color("#a40100")
TC_SPICE = pal_color("#b85530")
ROSE_PK = pal_color("#e8d2d2")

# Deep Indigo / Glass / Lavender Blossom ramp
B0 = pal_color("#071528")
B1 = pal_color("#201e45")
B2 = pal_color("#212d42")
B4 = pal_color("#524cb1")
B5 = pal_color("#cbc6e5")

# Orchard Leaf / Herb Greens
G0 = pal_color("#3f723e")
G1 = pal_color("#618c3b")
G2 = pal_color("#729c44")
G3 = pal_color("#84ab52")
G4 = pal_color("#8bb14e")

COMMON_FOOD_CRAFT_TAGS = [
    "버들항",
    "평지붕",
    "단차",
    "상점",
    "가게",
    "먹거리",
    "식료품점",
    "특화상가",
    "파라펫",
    "beodeul",
    "flatroof",
    "flat-roof",
    "stepped-roof",
    "shop",
    "food-craft",
    "market",
]


class OverlayCanvas:
    """Deterministic 16px-grid RGBA overlay canvas guaranteeing non-opaque sub-cells."""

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

    def add_drop_shadow(
        self,
        *,
        shd: tuple[int, int, int, int] = SHD_WARM,
        min_x: int = 0,
        max_x: int | None = None,
        max_y: int | None = None,
    ) -> None:
        lim_x = self.w - 1 if max_x is None else min(self.w - 1, max_x)
        lim_y = self.h - 1 if max_y is None else min(self.h - 1, max_y)
        orig = self.arr[:, :, 3] == 255
        for y in range(lim_y + 1):
            for x in range(min_x, lim_x + 1):
                if orig[y, x]:
                    continue
                if (x > min_x and orig[y, x - 1]) or (y > 0 and orig[y - 1, x]):
                    self.arr[y, x] = shd

    def to_image(self, label: str) -> Image.Image:
        for ty in range(self.ht):
            for tx in range(self.wt):
                sub = self.arr[ty * 16 : (ty + 1) * 16, tx * 16 : (tx + 1) * 16, 3]
                assert not bool((sub == 255).all()), (
                    f"{label}: cell ({tx},{ty}) is 100% opaque; overlay must retain transparent pixels"
                )
        return Image.fromarray(self.arr, mode="RGBA")


# =============================================================================
# PART A — AUTHOR 8 NEW FOOD-CRAFT 16px PARTS (`c29_*`)
# =============================================================================


def _make_hanging_sign_canvas(
    bg_col: tuple[int, int, int, int],
    rim_col: tuple[int, int, int, int],
    rim_hi: tuple[int, int, int, int],
) -> OverlayCanvas:
    """Create a 16x16 wrought-iron scroll bracket & chamfered guild plaque (`x=2..13, y=1..13`)."""
    cv = OverlayCanvas(1, 1)
    # Wall mount plate (`x=2, y=1..5`) + horizontal iron scroll arm (`x=2..13, y=2`)
    cv.vline(2, 1, 5, I0)
    cv.px(2, 1, I3)
    cv.px(2, 5, I2)
    cv.hline(3, 13, 2, I0)
    cv.hline(4, 12, 1, I2)
    cv.px(12, 1, I5)
    cv.px(13, 2, I1)
    # Iron brace + twin hanging chain links (`x=5` and `x=10`)
    cv.px(3, 3, I1)
    cv.px(5, 3, I4)
    cv.px(5, 4, I1)
    cv.px(10, 3, I4)
    cv.px(10, 4, I1)

    # Chamfered shield plaque (`x=3..12, y=5..13`)
    cv.rect(4, 5, 11, 13, rim_col)
    cv.rect(3, 6, 12, 12, rim_col)
    cv.hline(4, 11, 5, rim_hi)
    cv.px(3, 6, rim_hi)
    cv.rect(4, 6, 11, 12, bg_col)
    return cv


def _build_sign_pretzel_1x1() -> Image.Image:
    """`1x1` Hanging golden twisted Bavarian pretzel bakery sign (`c29_sign_pretzel_1x1`)."""
    cv = _make_hanging_sign_canvas(DK_ESP, W5, GLD3)
    # Twin plump upper pretzel loops (`x=4..7` and `x=8..11`, `y=6..10`)
    cv.hline(5, 6, 6, GLD2)
    cv.hline(9, 10, 6, GLD2)
    cv.vline(4, 7, 9, GLD2)
    cv.vline(11, 7, 9, GLD1)
    cv.px(5, 9, W6)
    cv.px(10, 9, W6)
    # Central twisted dough knot (`x=7..8, y=7..10`)
    cv.px(7, 7, GLD1)
    cv.px(8, 7, GLD1)
    cv.px(7, 8, GLD2)
    cv.px(8, 8, W6)
    cv.px(7, 9, W6)
    cv.px(8, 9, GLD2)
    cv.hline(6, 9, 10, GLD1)
    # Lower golden crust belly & crossed dough tails (`x=5..10, y=11..12`)
    cv.hline(5, 10, 11, GLD2)
    cv.px(5, 11, W6)
    cv.px(10, 11, W5)
    cv.px(6, 12, W6)
    cv.px(9, 12, W6)
    # Crisp white coarse-salt crystals & glossy glaze highlights
    cv.px(5, 6, GLD3)
    cv.px(4, 8, S_WHITE)
    cv.px(10, 7, S_WHITE)
    cv.px(8, 11, S_WHITE)
    cv.add_drop_shadow(min_x=2, max_x=13, max_y=14)
    return cv.to_image("c29_sign_pretzel_1x1")


def _build_sign_honey_bee_1x1() -> Image.Image:
    """`1x1` Hanging golden honey jar / woven beehive & bee sign (`c29_sign_honey_bee_1x1`)."""
    cv = _make_hanging_sign_canvas(B0, W6, GLD3)
    # Coiled golden beehive / brimming honey pot (`x=5..10, y=7..12`)
    cv.hline(6, 9, 6, GLD3)  # honey pot lip / top skep coil
    cv.rect(5, 7, 10, 11, GLD2)
    cv.hline(5, 10, 8, W6)   # coiled horizontal band 1
    cv.hline(5, 10, 10, W6)  # coiled horizontal band 2
    cv.hline(5, 10, 12, W5)  # base ring
    # Left golden highlight & dripping honey drop
    cv.vline(5, 7, 11, GLD3)
    cv.px(6, 7, S_WHITE)
    cv.px(8, 7, GLD3)
    # Dark arched skep entrance / honey pot seal (`x=7..8, y=11`)
    cv.rect(7, 11, 8, 12, DK_UMBER)
    # Cute hovering honeybee at top-right (`x=10..11, y=6`)
    cv.px(10, 6, S_WHITE)  # tiny translucent wing
    cv.px(11, 6, GLD2)     # golden bee body
    cv.add_drop_shadow(min_x=2, max_x=13, max_y=14)
    return cv.to_image("c29_sign_honey_bee_1x1")


def _build_sign_butcher_cleaver_1x1() -> Image.Image:
    """`1x1` Hanging butcher shop steel cleaver & prime cut sign (`c29_sign_butcher_cleaver_1x1`)."""
    cv = _make_hanging_sign_canvas(R0, R3, P4)
    # Savory smoked ham / sausage accent tucked behind top-right (`x=7..10, y=6..7`)
    cv.rect(7, 6, 10, 7, R5)
    cv.px(11, 6, S_WHITE)  # ham bone tip
    # Broad gleaming steel butcher's cleaver blade (`x=4..8, y=7..11`)
    cv.rect(4, 7, 8, 11, S_LT)
    cv.hline(4, 8, 7, S_CREAM)
    cv.vline(4, 7, 11, S_CREAM)
    cv.hline(4, 8, 11, S_WHITE)  # razor-sharp bevel edge
    cv.px(8, 9, S_MD)
    cv.px(8, 10, S_MD)
    cv.px(5, 8, R0)              # butcher hook hole in blade corner
    # Riveted oak cleaver handle (`x=9..11, y=7..8`)
    cv.rect(9, 7, 11, 8, W5)
    cv.px(10, 7, GLD3)           # brass rivet
    cv.px(11, 8, W3)
    cv.add_drop_shadow(min_x=2, max_x=13, max_y=14)
    return cv.to_image("c29_sign_butcher_cleaver_1x1")


def _build_sign_candle_1x1() -> Image.Image:
    """`1x1` Hanging tallow chandler glowing candle sign (`c29_sign_candle_1x1`)."""
    cv = _make_hanging_sign_canvas(B0, I4, GLD3)
    # Warm golden flame halo & white-hot teardrop flame (`x=6..9, y=6..8`)
    cv.rect(6, 6, 9, 8, GLD1)
    cv.px(7, 6, GLD2)
    cv.px(8, 6, GLD2)
    cv.px(7, 7, S_WHITE)
    cv.px(8, 7, GLD3)
    # Ivory beeswax pillar candle (`x=6..9, y=8..11`) with melted wax drip
    cv.rect(6, 8, 9, 11, P5)
    cv.vline(6, 8, 11, S_WHITE)
    cv.vline(9, 8, 11, P3)
    cv.px(5, 9, P5)  # cute wax drip on left
    # Golden brass chamberstick saucer & finger loop (`x=4..11, y=11..12`)
    cv.hline(5, 10, 12, GLD2)
    cv.px(5, 12, GLD3)
    cv.px(10, 11, GLD2)
    cv.px(11, 11, GLD1)
    cv.add_drop_shadow(min_x=2, max_x=13, max_y=14)
    return cv.to_image("c29_sign_candle_1x1")


def _build_sign_soup_pot_1x1() -> Image.Image:
    """`1x1` Hanging steaming cauldron / stew kitchen sign (`c29_sign_soup_pot_1x1`)."""
    cv = _make_hanging_sign_canvas(R0, W6, P4)
    # Fragrant rising white steam wisps (`y=6..7`) + angled wooden ladle (`x=9..11, y=6..7`)
    cv.px(5, 6, P4)
    cv.px(6, 7, S_WHITE)
    cv.px(8, 6, S_WHITE)
    cv.px(10, 6, W7)
    cv.px(9, 7, W6)
    # Simmering golden-spice stew surface (`x=5..10, y=8`)
    cv.hline(5, 10, 8, GLD2)
    cv.px(7, 8, TC_SPICE)
    cv.px(9, 8, GLD3)
    # Rounded cast-iron cauldron belly (`x=5..10, y=9..11`) + side handles & feet
    cv.rect(5, 9, 10, 11, I1)
    cv.vline(5, 9, 11, I3)
    cv.px(6, 9, S_MD)  # iron pot specular glint
    cv.px(4, 9, I3)    # left ear handle
    cv.px(11, 9, I2)   # right ear handle
    cv.hline(6, 9, 12, I0)
    cv.px(6, 12, I2)
    cv.px(9, 12, I2)
    cv.add_drop_shadow(min_x=2, max_x=13, max_y=14)
    return cv.to_image("c29_sign_soup_pot_1x1")


def _build_addon_cheese_rack_2x1() -> Image.Image:
    """`2x1` Wooden outdoor dairy cheese-wheels aging stand & tin milk churn (`c29_addon_cheese_rack_2x1`)."""
    cv = OverlayCanvas(2, 1)

    # --- Left & Center (`x=2..19`): 2-Shelf Seasoned Oak Cheese-Wheel Aging Rack ---
    # Upright oak posts (`x=2..3` and `x=18..19`, `y=2..14`)
    cv.rect(2, 2, 3, 14, W4)
    cv.vline(2, 2, 14, W6)
    cv.rect(18, 2, 19, 14, W3)
    cv.vline(18, 2, 14, W5)
    # Upper shelf plank (`y=7..8`) & lower shelf plank (`y=13`)
    cv.hline(2, 19, 7, W7)
    cv.hline(2, 19, 8, W3)
    cv.hline(2, 19, 13, W6)
    cv.hline(2, 19, 14, DK_ESP)

    # Top Shelf Left: Plump Golden Gouda Wheel (`x=4..10, y=3..6`) with cut cream wedge!
    cv.hline(5, 9, 3, GLD3)
    cv.rect(4, 4, 10, 6, GLD2)
    cv.hline(4, 10, 6, GLD0)
    cv.px(8, 4, P5)      # cut wedge showing pale cream cheese paste
    cv.px(9, 4, S_WHITE)
    cv.px(8, 5, P4)

    # Top Shelf Right: Crimson-Waxed Edam Cheese Wheel (`x=12..17, y=3..6`)
    cv.hline(13, 16, 3, R4)
    cv.rect(12, 4, 17, 6, R5)
    cv.hline(12, 17, 6, R2)
    cv.px(13, 4, ROSE_PK)
    cv.px(15, 5, GLD3)   # cut golden interior wedge

    # Bottom Shelf Left: Aged Amber Farmhouse Wheel (`x=4..10, y=9..12`)
    cv.hline(5, 9, 9, GLD3)
    cv.rect(4, 10, 10, 12, GLD1)
    cv.hline(4, 10, 10, GLD2)
    cv.vline(4, 10, 12, GLD2)

    # Bottom Shelf Right: Pale Cream Goat-Cheese Wheel (`x=12..17, y=9..12`)
    cv.hline(13, 16, 9, S_WHITE)
    cv.rect(12, 10, 17, 12, P5)
    cv.hline(12, 17, 12, P2)

    # --- Right (`x=21..29`): Classic Cylindrical Tin/Steel Dairy Milk Churn ---
    # Domed lid & stopper (`x=23..27, y=2..3`)
    cv.hline(24, 26, 2, S_WHITE)
    cv.hline(23, 27, 3, S_LT)
    # Tapered churn neck (`x=23..27, y=4..5`)
    cv.rect(23, 4, 27, 5, S_MD)
    cv.vline(24, 4, 5, S_CREAM)
    # Cylindrical tin body (`x=22..28, y=6..13`) + side handles (`x=21`, `x=29`)
    cv.rect(22, 6, 28, 13, S_LT)
    cv.vline(22, 6, 13, S_CREAM)
    cv.vline(23, 6, 13, S_WHITE)  # bright specular stripe
    cv.vline(27, 6, 13, S_SHD)
    cv.vline(28, 6, 13, I4)
    cv.hline(22, 28, 9, I3)       # iron reinforcing hoop
    cv.px(23, 9, S_CREAM)
    cv.hline(22, 28, 13, I2)
    cv.px(21, 6, I3)              # left carry handle
    cv.px(21, 7, S_MD)
    cv.px(29, 6, I2)              # right carry handle
    cv.px(29, 7, I3)
    cv.hline(22, 29, 14, SHD_WARM)

    return cv.to_image("c29_addon_cheese_rack_2x1")


def _build_addon_beehives_2x1() -> Image.Image:
    """`2x1` Golden woven straw skep beehives on stand & wildflower trough (`c29_addon_beehives_2x1`)."""
    cv = OverlayCanvas(2, 1)

    # --- Left & Center (`x=2..19`): Raised Timber Apiary Bench + 2 Coiled Straw Skeps ---
    cv.hline(2, 19, 12, W7)
    cv.hline(2, 19, 13, W4)
    cv.rect(3, 13, 4, 14, W2)
    cv.rect(10, 13, 11, 14, W2)
    cv.rect(17, 13, 18, 14, W2)
    cv.hline(3, 19, 14, SHD_WARM)

    # Helper for coiled dome straw skep (`xc` left edge, `w=7`)
    for xc, top_y in ((3, 3), (11, 2)):
        cv.hline(xc + 2, xc + 4, top_y, GLD3)  # straw top knot
        cv.hline(xc + 1, xc + 5, top_y + 1, GLD2)
        for ry in range(top_y + 2, 12):
            col = GLD2 if (ry % 2 == 0) else W6
            cv.hline(xc, xc + 6, ry, col)
            cv.px(xc, ry, GLD3 if (ry % 2 == 0) else W7)  # sunny left highlight
            cv.px(xc + 6, ry, W5)                         # shaded right curve
        # Dark arched bee-hole entrance + tiny alighting board
        cv.rect(xc + 3, 9, xc + 4, 10, DK_UMBER)
        cv.hline(xc + 2, xc + 5, 11, P4)

    # Tiny hovering bees around the hives!
    cv.px(2, 5, GLD2)
    cv.px(2, 4, S_WHITE)
    cv.px(10, 3, GLD2)
    cv.px(10, 2, S_WHITE)
    cv.px(19, 4, GLD2)
    cv.px(19, 3, S_WHITE)

    # --- Right (`x=21..29`): Blooming Lavender & Honey-Flower Planter Trough ---
    # Lush emerald foliage mound (`x=21..29, y=6..10`)
    cv.rect(21, 7, 29, 10, G1)
    cv.hline(22, 28, 6, G3)
    cv.px(21, 8, G4)
    cv.px(25, 7, G4)
    cv.px(28, 8, G0)
    # Colorful nectar blossoms (lavender `B5`, sunny gold `GLD2`, crimson `R5`)
    cv.px(22, 6, B5)
    cv.px(23, 7, B4)
    cv.px(25, 6, GLD2)
    cv.px(26, 7, GLD3)
    cv.px(27, 6, R5)
    cv.px(28, 7, ROSE_PK)
    cv.px(24, 8, S_WHITE)
    # Seasoned oak flower box (`x=21..29, y=10..14`)
    cv.hline(21, 29, 10, W7)
    cv.rect(21, 11, 29, 13, W5)
    cv.vline(21, 11, 13, W6)
    cv.vline(29, 11, 13, W3)
    cv.hline(21, 29, 14, SHD_WARM)

    return cv.to_image("c29_addon_beehives_2x1")


def _build_addon_cider_press_2x1() -> Image.Image:
    """`2x1` Oak screw-beam apple-cider press & red apple baskets (`c29_addon_cider_press_2x1`)."""
    cv = OverlayCanvas(2, 1)

    # --- Left & Center (`x=2..17`): Heavy Oak H-Frame Screw Cider Press ---
    # Twin upright oak posts (`x=3..4` and `x=14..15`, `y=2..14`) + top beam (`y=2..3`)
    cv.rect(3, 2, 4, 14, W4)
    cv.vline(3, 2, 14, W6)
    cv.rect(14, 2, 15, 14, W3)
    cv.vline(14, 2, 14, W5)
    cv.rect(2, 2, 16, 3, W6)
    cv.hline(2, 16, 2, W7)
    # Central iron screw spindle & turn-bar (`x=7..11, y=1..5`)
    cv.hline(6, 12, 1, I3)
    cv.px(6, 1, S_CREAM)
    cv.px(12, 1, I1)
    cv.rect(8, 1, 9, 5, S_MD)
    cv.vline(8, 1, 5, S_CREAM)
    # Slatted oak pressing barrel cage (`x=5..13, y=6..11`) with crushed red/gold apples at top
    cv.hline(6, 12, 5, R5)
    cv.px(8, 5, GLD2)
    cv.px(10, 5, R4)
    for sx in range(5, 14):
        col = W7 if (sx % 2 == 1) else W3
        cv.vline(sx, 6, 11, col)
    cv.hline(5, 13, 7, I2)   # upper iron hoop
    cv.hline(5, 13, 10, I2)  # lower iron hoop
    # Oak juice catch-pan (`x=2..16, y=12..13`) + dripping golden cider into spout
    cv.hline(2, 16, 12, W7)
    cv.hline(2, 16, 13, W4)
    cv.px(16, 12, GLD2)      # golden cider stream
    cv.px(16, 13, GLD3)
    cv.hline(3, 16, 14, SHD_WARM)

    # --- Right (`x=18..29`): Two Woven Wicker Baskets Heaped with Red & Gold Apples ---
    # Basket 1 (`x=18..23, y=6..14`): glossy crimson apples + emerald leaf
    cv.rect(19, 6, 22, 8, R5)
    cv.px(19, 6, S_WHITE)
    cv.px(21, 6, G3)
    cv.px(22, 7, R4)
    cv.hline(18, 23, 8, R5)
    cv.px(20, 8, GLD2)
    cv.hline(18, 23, 9, W7)
    cv.rect(18, 10, 23, 13, W5)
    cv.px(19, 11, W7)
    cv.px(21, 11, W7)
    cv.px(20, 12, W3)

    # Basket 2 (`x=24..29, y=7..14`): mixed red & golden orchard apples
    cv.rect(25, 7, 28, 9, R5)
    cv.px(26, 7, GLD2)
    cv.px(27, 7, GLD3)
    cv.px(25, 8, S_WHITE)
    cv.px(28, 8, G2)
    cv.hline(24, 29, 9, W7)
    cv.rect(24, 10, 29, 13, W6)
    cv.px(25, 11, W4)
    cv.px(27, 11, W4)
    cv.vline(29, 10, 13, W3)
    cv.hline(18, 29, 14, SHD_WARM)

    return cv.to_image("c29_addon_cider_press_2x1")


def author_c29_parts() -> list[Path]:
    """Generate and strictly verify all 8 `c29_*` food-craft parts."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    specs: list[tuple[str, Image.Image]] = [
        ("c29_sign_pretzel_1x1", _build_sign_pretzel_1x1()),
        ("c29_sign_honey_bee_1x1", _build_sign_honey_bee_1x1()),
        ("c29_sign_butcher_cleaver_1x1", _build_sign_butcher_cleaver_1x1()),
        ("c29_sign_candle_1x1", _build_sign_candle_1x1()),
        ("c29_sign_soup_pot_1x1", _build_sign_soup_pot_1x1()),
        ("c29_addon_cheese_rack_2x1", _build_addon_cheese_rack_2x1()),
        ("c29_addon_beehives_2x1", _build_addon_beehives_2x1()),
        ("c29_addon_cider_press_2x1", _build_addon_cider_press_2x1()),
    ]
    saved: list[Path] = []
    for name, im in specs:
        saved.append(save_verified_part(im, PARTS_DIR / f"{name}.png"))
    return saved


# =============================================================================
# PART B — ASSEMBLE 10 DIVERSE FOOD & SPECIALTY CRAFT SHOPS (`cat: "town"`)
# =============================================================================


def _flat_parapet_deck(
    x0: int,
    y_north: int,
    w: int,
    deck_rows: int,
    slab_variants: list[str],
    *,
    parapet_style: str = "stone",
    west_parapet: bool = True,
    east_parapet: bool = True,
) -> list[dict[str, Any]]:
    """Stamp a clean flat-roof parapet volume spanning `x0 .. x0+w-1`, `y_north .. y_north+deck_rows`."""
    assert w >= 3 and deck_rows >= 1
    x1 = x0 + w - 1
    y_south = y_north + deck_rows
    if parapet_style == "terracotta":
        n_mid, s_mid = "c13_parapet_terracotta_n", "c13_parapet_terracotta_s"
    elif parapet_style == "marble":
        n_mid, s_mid = "c19_parapet_marble_n", "c19_parapet_marble_s"
    else:
        n_mid, s_mid = "rd_parapet_north_m_1x1", "rd_parapet_south_m_1x1"

    stamps: list[dict[str, Any]] = [
        {"part": "rd_parapet_north_nw_1x1" if west_parapet else n_mid, "x": x0, "y": y_north},
        *[{"part": n_mid, "x": cx, "y": y_north} for cx in range(x0 + 1, x1)],
        {"part": "rd_parapet_north_ne_1x1" if east_parapet else n_mid, "x": x1, "y": y_north},
    ]
    n_var = len(slab_variants)
    for cy in range(y_north + 1, y_south + 1):
        for cx in range(x0, x1 + 1):
            stamps.append({"part": slab_variants[(cx * 3 + cy) % n_var], "x": cx, "y": cy})
    for cy in range(y_north + 1, y_south):
        if west_parapet:
            stamps.append({"part": "rd_parapet_west_1x1", "x": x0, "y": cy})
        if east_parapet:
            stamps.append({"part": "rd_parapet_east_1x1", "x": x1, "y": cy})
    stamps.append({"part": "rd_parapet_south_sw_1x1" if west_parapet else s_mid, "x": x0, "y": y_south})
    for cx in range(x0 + 1, x1):
        stamps.append({"part": s_mid, "x": cx, "y": y_south})
    stamps.append({"part": "rd_parapet_south_se_1x1" if east_parapet else s_mid, "x": x1, "y": y_south})
    return stamps


def _slate_eave_span(x0: int, y: int, w: int, *, right_cap: bool = True) -> list[dict[str, Any]]:
    end_mid = x0 + w - 1 if right_cap else x0 + w
    out = [
        {"part": "c11_slate_eave_mA" if (cx - x0) % 2 == 0 else "c11_slate_eave_mB", "x": cx, "y": y}
        for cx in range(x0, end_mid)
    ]
    if right_cap:
        out.append({"part": "c11_slate_eave_r", "x": x0 + w - 1, "y": y})
    return out


def _terra_eave_span(x0: int, y: int, w: int, *, right_cap: bool = True) -> list[dict[str, Any]]:
    end_mid = x0 + w - 1 if right_cap else x0 + w
    out = [
        {"part": "rd_skirt_eave_mA" if (cx - x0) % 2 == 0 else "rd_skirt_eave_mB", "x": cx, "y": y}
        for cx in range(x0, end_mid)
    ]
    if right_cap:
        out.append({"part": "rd_skirt_eave_r", "x": x0 + w - 1, "y": y})
    return out


def _food_tags(*extra: str) -> list[str]:
    return list(dict.fromkeys([*COMMON_FOOD_CRAFT_TAGS, *extra]))


def build_10_food_craft_shops() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []
    stone_slabs = ["c11_slab_stone_a", "c11_slab_stone_b"]
    slate_slabs = ["c11_slab_slate_a", "c11_slab_slate_b"]
    copper_slabs = ["c12_roof_copper_flat_a", "c12_roof_copper_flat_b"]
    timber_slabs = ["c12_roof_timber_flat_a", "c12_roof_timber_flat_b"]
    plaster_slabs = ["c13_slab_plaster_a", "c13_slab_plaster_b"]
    moss_slabs = ["c13_slab_moss_a", "c13_slab_moss_b"]
    marble_slabs = ["c15_slab_marble_1x1"]

    # =========================================================================
    # 1. `c29_artisan_pretzel_bakery` — 화덕 프레첼·사워도우 베이커리 (9x8, featured GIF)
    #    Warm Plaster & Brick Stepped Flat-Roof Bakehouse:
    #    Forward Left 6w Warm Plaster & Terracotta-Parapet Bakery (x=0..5, baseline y=7)
    #    with golden pretzel sign & lit bread showcase + Recessed Right 3w Red-Brick
    #    Wood-Fired Oven Annex (x=6..8, baseline y=6 = 1 tile north!) with smoking stack!
    # =========================================================================
    st_01: list[dict[str, Any]] = [
        # Dark backing at x=5, y=4..6 behind forward wing's right quoin
        {"part": "bg_wall_slate1f_mA", "x": 5, "y": 4},
        {"part": "bg_wall_slate1f_mA", "x": 5, "y": 5},

        # --- Recessed Right 3w Red-Brick Wood-Fired Oven Annex (x=5..8, visible x=6..8; baseline y=6!) ---
        *_flat_parapet_deck(5, 1, 4, 2, stone_slabs, west_parapet=False, east_parapet=True),
        {"part": "c04_chimney_smokestack_2x2", "x": 6, "y": 0},
        {
            "macro": "band_span", "x": 5, "y": 4, "w": 4,
            "left": "bg_band_m",
            "mids": ["bg_band_m"],
            "right": "bg_band_r",
        },
        {
            "macro": "wall_span", "x": 5, "y": 5, "w": 4,
            "left": "bg_wall_brick2f_mA",
            "mids": ["bg_wall_brick2f_mB", "bg_wall_brick2f_mA"],
            "right": "bg_wall_brick2f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 3},
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 5},
        {"part": "tc_win_amber_lit", "x": 7, "y": 5},
        # Paved brick/stone yard apron in front of oven annex (`x=6..8, y=7`) with flour sacks!
        {"part": "tc2_courtyard_floor_mA", "x": 6, "y": 7},
        {"part": "tc2_courtyard_floor_mB", "x": 7, "y": 7},
        {"part": "tc2_courtyard_floor_mA", "x": 8, "y": 7},
        {"part": "c04_addon_grain_sacks_2x1", "x": 6, "y": 7},

        # --- Forward Left 6w Warm Plaster & Terracotta Flat-Roof Bakery (x=0..5, y=1..7; baseline y=7!) ---
        *_flat_parapet_deck(0, 1, 6, 3, plaster_slabs, parapet_style="terracotta"),
        {"part": "c11_roof_skylight_2x1", "x": 1, "y": 2},
        {"part": "c11_roof_hatch_1x1", "x": 4, "y": 3},
        *_terra_eave_span(0, 5, 6, right_cap=True),
        {
            "macro": "wall_span", "x": 0, "y": 6, "w": 6,
            "left": "ci_wall_plaster1f_l",
            "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"],
            "right": "ci_wall_plaster1f_r",
        },
        {"part": "c29_sign_pretzel_1x1", "x": 0, "y": 6},
        {"part": "c02_win_bakery_display_2w", "x": 1, "y": 6},
        {"part": "cavity_double_2x2", "x": 3, "y": 6},
        {"part": "addon_lantern_lit", "x": 5, "y": 6},
        {"part": "c03_addon_menu_board_1x1", "x": 5, "y": 7},
    ]
    buildings.append({
        "id": "c29_artisan_pretzel_bakery",
        "name": "화덕 프레첼·사워도우 베이커리",
        "enName": "Artisan Pretzel & Sourdough Bakehouse",
        "description": "따뜻한 크림 회벽과 테라코타 파라펫 평지붕 전방 매장(황금 프레첼 간판·갓 구운 빵 진열창) 옆으로, 1칸 북쪽에 화덕 연통이 솟은 적벽돌 반죽·화덕 별채와 밀가루 포대가 놓인 장인 베이커리.",
        "cat": "town",
        "interior": ["bakery_shop", "shop"],
        "tags": _food_tags(
            "빵집", "베이커리", "제과점", "프레첼", "사워도우", "화덕빵집", "제빵소",
            "bakery", "bakehouse", "pretzel", "sourdough", "bread-shop", "artisan-bakery",
        ),
        "width": 9,
        "height": 8,
        "stamps": st_01,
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
    # 2. `c29_cheese_dairy_cellar` — 치즈 숙성·유제품 상점 (9x8)
    #    Reverse-L Heavy Stone Flat-Roof Dairy & Recessed Vaulted Cooling Cellar:
    #    Recessed Left 4w Thick-Stone Cooling Cellar (x=0..3, baseline y=6 = 1 tile north!)
    #    with twin iron cellar grates & outdoor cheese-wheel/milk-churn rack +
    #    Forward Right 5w 2-Story Ashlar Limestone Dairy Shop (x=4..8, baseline y=7)!
    # =========================================================================
    st_02: list[dict[str, Any]] = [
        # Dark backing behind forward wing's left quoin at x=4, y=3..6
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 3},
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 5},

        # --- Recessed Left 4w Cool Stone Aging Cellar Annex (x=0..4, visible x=0..3; baseline y=6!) ---
        *_flat_parapet_deck(0, 2, 5, 1, slate_slabs, west_parapet=True, east_parapet=False),
        {"part": "c11_roof_hatch_1x1", "x": 1, "y": 2},
        {
            "macro": "band_span", "x": 0, "y": 4, "w": 5,
            "left": "mc_band_l", "mids": ["mc_band_m"], "right": "mc_band_m",
        },
        {
            "macro": "wall_span", "x": 0, "y": 5, "w": 5,
            "left": "mc_wall_field1f_l",
            "mids": ["mc_wall_field1f_mA", "mc_wall_field1f_mB"],
            "right": "mc_wall_field1f_mA",
        },
        {"part": "mc_win_cellar_grate_1w", "x": 1, "y": 5},
        {"part": "mc_win_cellar_grate_1w", "x": 2, "y": 5},
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 4},
        # Shaded stone forecourt (`x=0..3, y=7`) displaying golden cheese wheels & tin milk churn!
        {"part": "tc2_courtyard_floor_mA", "x": 0, "y": 7},
        {"part": "tc2_courtyard_floor_mB", "x": 1, "y": 7},
        {"part": "tc2_courtyard_floor_mA", "x": 2, "y": 7},
        {"part": "tc2_courtyard_floor_mB", "x": 3, "y": 7},
        {"part": "c29_addon_cheese_rack_2x1", "x": 1, "y": 7},

        # --- Forward Right 5w 2-Story Ashlar Limestone Dairy Shop (x=4..8, y=0..7; baseline y=7!) ---
        *_flat_parapet_deck(4, 0, 5, 2, stone_slabs),
        {"part": "c13_roof_water_tank_1x2", "x": 7, "y": 0},
        {
            "macro": "wall_span", "x": 4, "y": 3, "w": 5,
            "left": "sl_wall_ashlar_l",
            "mids": ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"],
            "right": "sl_wall_ashlar_r",
        },
        {"part": "tc_win_shutter_louver_2w", "x": 5, "y": 3},
        {"part": "sl_win_balustrade_1w", "x": 7, "y": 3},
        {
            "macro": "band_span", "x": 4, "y": 5, "w": 5,
            "left": "ge_band_stone_l", "mids": ["ge_band_stone_m"], "right": "ge_band_stone_r",
        },
        {"part": "nr_hood_slate_2w", "x": 6, "y": 5},
        {
            "macro": "wall_span", "x": 4, "y": 6, "w": 5,
            "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r",
        },
        {"part": "tc_win_casement_lit_2w", "x": 4, "y": 6},
        {"part": "cavity_arch_2x2", "x": 6, "y": 6},
        {"part": "c02_sign_grocer_1x1", "x": 8, "y": 6},
    ]
    buildings.append({
        "id": "c29_cheese_dairy_cellar",
        "name": "치즈 숙성·유제품 상점",
        "enName": "Cheese Aging & Dairy Cellar Shop",
        "description": "통풍 갤러리 창을 둔 2층 다듬돌 평지붕 유제품 본채 왼쪽 1칸 뒤로 철창 지하 환기구가 뚫린 서늘한 석조 숙성고가 물러서고, 앞마당에 황금 치즈 휠 선반과 우유 통이 진열된 치즈 전문점.",
        "cat": "town",
        "interior": ["shop", "cellar"],
        "tags": _food_tags(
            "치즈", "치즈상점", "유제품점", "우유가게", "버터", "숙성고", "지하실", "낙농상점",
            "cheese", "cheese-shop", "dairy", "creamery", "fromagerie", "aging-cellar",
        ),
        "width": 9,
        "height": 8,
        "stamps": st_02,
        "doorEvents": [
            {
                "x": 6, "y": 6, "w": 2, "h": 2,
                "cavity": "cavity_arch_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    # =========================================================================
    # 3. `c29_butcher_smokehouse` — 정육점·훈제 육가공 공방 (10x8, large)
    #    Sturdy Dark-Slate & Red-Brick Butcher Shop + Tall Stepped Brick Smokehouse:
    #    Forward Left 6w Rusticated Slate & Striped-Awning Butcher Shop (x=0..5,
    #    baseline y=7) with cleaver sign + Recessed Right Taller 4w Red-Brick
    #    Smokehouse Kiln Tower (x=6..9, baseline y=6 = 1 tile north!) with smoking chimney!
    # =========================================================================
    st_03: list[dict[str, Any]] = [
        # Dark backing behind forward wing's right quoin at x=5, y=3..6
        {"part": "bg_wall_slate1f_mA", "x": 5, "y": 3},
        {"part": "bg_wall_slate1f_mA", "x": 5, "y": 5},

        # --- Recessed Right Taller 4w Red-Brick Smokehouse Cure Tower (x=5..9, visible x=6..9; baseline y=6!) ---
        *_flat_parapet_deck(5, 1, 5, 1, slate_slabs, west_parapet=False, east_parapet=True),
        {"part": "bg_chimney_2x2", "x": 7, "y": 0},
        {
            "macro": "wall_span", "x": 5, "y": 3, "w": 5,
            "left": "bg_wall_brick2f_mA",
            "mids": ["bg_wall_brick2f_mB", "bg_wall_brick2f_mA"],
            "right": "bg_wall_brick2f_r",
        },
        # Narrow smoke-curing louver slits on upper smokehouse chamber
        {"part": "tw_win_arrow_slit_1w", "x": 7, "y": 3},
        {"part": "tw_win_arrow_slit_1w", "x": 8, "y": 3},
        {
            "macro": "wall_span", "x": 5, "y": 5, "w": 5,
            "left": "bg_wall_slate1f_mA",
            "mids": ["bg_wall_slate1f_mB", "bg_wall_slate1f_mA"],
            "right": "bg_wall_slate1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 2},
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 5},
        {"part": "tc_win_casement_lit_1w", "x": 8, "y": 5},
        # Curing salt barrels & firewood on the smokehouse yard (`x=6..9, y=7`)
        {"part": "tc2_courtyard_floor_mA", "x": 6, "y": 7},
        {"part": "tc2_courtyard_floor_mB", "x": 7, "y": 7},
        {"part": "tc2_courtyard_floor_mA", "x": 8, "y": 7},
        {"part": "tc2_courtyard_floor_mB", "x": 9, "y": 7},
        {"part": "c18_addon_salt_barrels_2x1", "x": 6, "y": 7},
        {"part": "c01_addon_firewood_2x1", "x": 8, "y": 7},

        # --- Forward Left 6w Slate-Flat Butcher Shopfront (x=0..5, y=2..7; baseline y=7!) ---
        *_flat_parapet_deck(0, 2, 6, 2, slate_slabs),
        {"part": "c15_roof_steam_vent_1x2", "x": 1, "y": 2},
        {"part": "c11_roof_skylight_2x1", "x": 3, "y": 3},
        {
            "macro": "band_span", "x": 0, "y": 5, "w": 6,
            "left": "bg_band_l", "mids": ["bg_band_m"], "right": "bg_band_r",
        },
        {"part": "c14_addon_striped_awning_3x1", "x": 1, "y": 5},
        {
            "macro": "wall_span", "x": 0, "y": 6, "w": 6,
            "left": "bg_wall_slate1f_l",
            "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
            "right": "bg_wall_slate1f_r",
        },
        {"part": "c29_sign_butcher_cleaver_1x1", "x": 0, "y": 6},
        {"part": "tc_win_casement_lit_2w", "x": 1, "y": 6},
        {"part": "cavity_double_2x2", "x": 3, "y": 6},
        {"part": "addon_lantern_lit", "x": 5, "y": 6},
    ]
    buildings.append({
        "id": "c29_butcher_smokehouse",
        "name": "정육점·훈제 육가공 공방",
        "enName": "Butcher Shop & Brick Smokehouse",
        "description": "식칼·햄 간판과 줄무늬 차양을 갖춘 청석 평지붕 정육 매장 우측 1칸 뒤로, 훈연 슬릿창과 굵은 벽돌 굴뚝·염장통·참나무 장작이 늘어선 적벽돌 훈제 탑이 맞물린 육가공 상점.",
        "cat": "town",
        "interior": ["shop", "workshop"],
        "tags": _food_tags(
            "정육점", "푸줏간", "훈제실", "육가공", "소시지", "햄", "고기가게", "샤퀴테리",
            "butcher", "smokehouse", "charcuterie", "meat-shop", "butchery",
        ),
        "width": 10,
        "height": 8,
        "stamps": st_03,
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
    # 4. `c29_honey_apiary_parlor` — 꿀·양봉 허브 찻집 (8x7, medium)
    #    Sunny Mossy-Flat Fieldstone Tea Parlor & Apiary Bee-Garden:
    #    Recessed Left 3w Mossy Herb Shed (x=0..2, baseline y=5 = 1 tile north!)
    #    fronted by golden woven skep beehives + Forward Right 5w Mossy-Stone
    #    Honey & Herbal Tea Parlor (x=3..7, baseline y=6) with wildflower boxes!
    # =========================================================================
    st_04: list[dict[str, Any]] = [
        # Dark backing behind forward parlor's left quoin at x=3, y=4..5
        {"part": "bg_wall_slate1f_mA", "x": 3, "y": 4},

        # --- Recessed Left 3w Sunny Apiary Extraction Shed (x=0..3, visible x=0..2; baseline y=5!) ---
        *_flat_parapet_deck(0, 1, 4, 2, moss_slabs, west_parapet=True, east_parapet=False),
        {"part": "c13_roof_potted_herbs_2x1", "x": 0, "y": 2},
        {
            "macro": "wall_span", "x": 0, "y": 4, "w": 4,
            "left": "mc_wall_field1f_l",
            "mids": ["mc_wall_field1f_mA", "mc_wall_field1f_mB"],
            "right": "mc_wall_field1f_mA",
        },
        {"part": "mc_addon_ivy_wall_1x2", "x": 0, "y": 4},
        {"part": "mc_win_arch_chapel_1w", "x": 1, "y": 4},
        {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 3},
        # Sunny south apiary yard (`x=0..2, y=6`) with woven golden skep beehives & flowers!
        {"part": "c29_addon_beehives_2x1", "x": 0, "y": 6},

        # --- Forward Right 5w Mossy-Flat Stone Honey & Tea Parlor (x=3..7, y=0..6; baseline y=6!) ---
        *_flat_parapet_deck(3, 0, 5, 3, moss_slabs),
        {"part": "c01_chimney_brick_cottage_1x2", "x": 4, "y": 0},
        {"part": "c11_roof_skylight_2x1", "x": 5, "y": 2},
        {
            "macro": "band_span", "x": 3, "y": 4, "w": 5,
            "left": "mc_band_l", "mids": ["mc_band_m"], "right": "mc_band_r",
        },
        {
            "macro": "wall_span", "x": 3, "y": 5, "w": 5,
            "left": "mc_wall_field1f_l",
            "mids": ["mc_wall_field1f_mA", "mc_wall_field1f_mB"],
            "right": "mc_wall_field1f_r",
        },
        {"part": "c29_sign_honey_bee_1x1", "x": 3, "y": 5},
        {"part": "cavity_single_1x2", "x": 4, "y": 5},
        {"part": "tc_win_flowerbox_lit_2w", "x": 5, "y": 5},
        {"part": "mc_addon_ivy_wall_1x2", "x": 7, "y": 5},
    ]
    buildings.append({
        "id": "c29_honey_apiary_parlor",
        "name": "꿀·양봉 허브 찻집",
        "enName": "Sunny Honey Apiary & Herbal Tea Parlor",
        "description": "이끼 낀 돌판 평지붕과 야생화 화분창·꿀벌 단지 간판이 반기는 아늑한 허브 찻집 왼편에, 황금빛 짚단 벌통(스켑) 두 채와 꿀풀 화단이 놓인 양봉 정원 별채가 어우러진 다원.",
        "cat": "town",
        "interior": ["shop", "tavern"],
        "tags": _food_tags(
            "꿀", "양봉장", "벌꿀상점", "허브찻집", "찻집", "다원", "꿀차", "밀랍",
            "honey", "apiary", "beehive", "tea-parlor", "meadery", "herbal-tea",
        ),
        "width": 8,
        "height": 7,
        "stamps": st_04,
        "doorEvents": [
            {
                "x": 4, "y": 5, "w": 1, "h": 2,
                "cavity": "cavity_single_1x2",
                "doorClosed": "door_oak_single_f0",
                "doorStrip": "door_oak_single_strip",
            },
        ],
    })

    # =========================================================================
    # 5. `c29_chandler_soap_maker` — 양초·비누 장인 공방 (8x8, medium)
    #    Narrow 2-Tier Slate Flat-Roof Chandler & Lavender Soap Atelier:
    #    Forward Left 5w 2-Story Half-Timber & Slate-Flat Chandler Shop (x=0..4,
    #    baseline y=7) with glowing candle sign & skylight + Recessed Right 3w
    #    Copper-Flat Soap-Kettle Vat Shed (x=5..7, baseline y=6 = 1 tile north!)!
    # =========================================================================
    st_05: list[dict[str, Any]] = [
        # Dark backing behind forward 2F/1F right quoin at x=4, y=3..6
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 3},
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 5},

        # --- Recessed Right 3w Copper-Flat Soap Kettle & Herb Vat Shed (x=4..7, visible x=5..7; baseline y=6!) ---
        *_flat_parapet_deck(4, 2, 4, 2, copper_slabs, west_parapet=False, east_parapet=True),
        {"part": "c15_roof_steam_vent_1x2", "x": 6, "y": 2},
        {
            "macro": "wall_span", "x": 4, "y": 5, "w": 4,
            "left": "nr_wall_stone1f_mA",
            "mids": ["nr_wall_stone1f_mB", "nr_wall_stone1f_mA"],
            "right": "nr_wall_stone1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 3},
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 5},
        {"part": "ci_win_green_1w", "x": 6, "y": 5},
        {"part": "c05_addon_herb_planters_2x1", "x": 5, "y": 7},

        # --- Forward Left 5w 2-Story Slate-Flat Chandler Atelier (x=0..4, y=0..7; baseline y=7!) ---
        *_flat_parapet_deck(0, 0, 5, 1, slate_slabs),
        {"part": "c11_roof_chimney_flat_1x2", "x": 0, "y": 0},
        {"part": "c11_roof_skylight_2x1", "x": 2, "y": 1},
        *_slate_eave_span(0, 2, 5, right_cap=True),
        {
            "macro": "wall_span", "x": 0, "y": 3, "w": 5,
            "left": "nr_wall_timber2f_l",
            "mids": ["nr_wall_timber2f_mA", "nr_wall_timber2f_mB"],
            "right": "nr_wall_timber2f_r",
        },
        {"part": "tc_win_twin_post_lit_2w", "x": 1, "y": 3},
        {"part": "common_win_oculus_1w", "x": 3, "y": 3},
        {
            "macro": "band_span", "x": 0, "y": 5, "w": 5,
            "left": "nr_band_oak_l", "mids": ["nr_band_oak_m"], "right": "nr_band_oak_r",
        },
        {
            "macro": "wall_span", "x": 0, "y": 6, "w": 5,
            "left": "nr_wall_stone1f_l",
            "mids": ["nr_wall_stone1f_mA", "nr_wall_stone1f_mB"],
            "right": "nr_wall_stone1f_r",
        },
        {"part": "c29_sign_candle_1x1", "x": 0, "y": 6},
        {"part": "cavity_single_1x2", "x": 1, "y": 6},
        {"part": "tc_win_casement_lit_2w", "x": 2, "y": 6},
        {"part": "addon_lantern_lit", "x": 4, "y": 6},
    ]
    buildings.append({
        "id": "c29_chandler_soap_maker",
        "name": "양초·비누 장인 공방",
        "enName": "Chandler Candle & Artisan Soap Workshop",
        "description": "밀랍 표백 천창과 굴뚝을 얹은 2층 목골·슬레이트 평지붕 양초 매장(촛불 간판) 옆으로, 증기 배기구와 향초 화분이 놓인 1층 동판 평지붕 비누 가마 별채가 단차로 이어진 공방.",
        "cat": "town",
        "interior": ["workshop", "shop"],
        "tags": _food_tags(
            "양초", "양초공방", "비누공방", "향초가게", "밀랍", "향료상점", "장인공방",
            "candle", "chandler", "soap-maker", "wax-workshop", "perfumery", "workshop",
        ),
        "width": 8,
        "height": 8,
        "stamps": st_05,
        "doorEvents": [
            {
                "x": 1, "y": 6, "w": 1, "h": 2,
                "cavity": "cavity_single_1x2",
                "doorClosed": "door_oak_single_f0",
                "doorStrip": "door_oak_single_strip",
            },
        ],
    })

    # =========================================================================
    # 6. `c29_chocolatier_patisserie` — 쇼콜라티에·디저트 부티크 (9x9, large)
    #    Symmetric-Stepped Classical White-Marble & Venetian Rose-Pink Brick Patisserie:
    #    Central Forward 5w 2-Story White-Marble Balcony Salon (x=2..6, baseline y=8!)
    #    with striped awning & cake display + Twin Recessed 2w Pink Diaper-Brick Side
    #    Wings (x=0..1 and x=7..8, baseline y=7 = 1 tile north!)!
    # =========================================================================
    st_06: list[dict[str, Any]] = [
        # --- Twin Recessed Venetian Rose-Pink Diaper-Brick Wings (x=0..8, baseline y=7!) ---
        *_flat_parapet_deck(0, 2, 9, 2, marble_slabs, parapet_style="marble"),
        {
            "macro": "band_span", "x": 0, "y": 5, "w": 9,
            "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r",
        },
        {
            "macro": "wall_span", "x": 0, "y": 6, "w": 9,
            "left": "eu_venice_diaper_l",
            "mids": ["eu_venice_diaper_mA", "eu_venice_diaper_mB"],
            "right": "eu_venice_diaper_r",
        },
        {"part": "tc2_win_guild_arch_1w", "x": 0, "y": 6},
        {"part": "tc2_win_guild_arch_1w", "x": 8, "y": 6},
        # Vertical AO cast shadows on recessed wings flanking central marble pavilion (`x=1` & `x=7`)
        {"part": "c12_ao_seam_left_1x3", "x": 1, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 6},
        # Bistro cafe table & floral display on the front terrace corners (`y=8`)
        {"part": "c03_addon_tavern_table_2x1", "x": 0, "y": 8},
        {"part": "c14_addon_flower_stall_2x1", "x": 7, "y": 8},

        # Dark backing behind central marble pavilion's 2px left/right quoin margins (`x=2` & `x=6`)
        {"part": "eu_venice_diaper_mA", "x": 2, "y": 4},
        {"part": "eu_venice_diaper_mB", "x": 6, "y": 4},
        {"part": "eu_venice_diaper_mA", "x": 2, "y": 7},
        {"part": "eu_venice_diaper_mB", "x": 6, "y": 7},

        # --- Central Forward (+1 tile south to y=8!) 5w White-Marble Patisserie Salon (x=2..6, y=0..8!) ---
        *_flat_parapet_deck(2, 0, 5, 2, marble_slabs, parapet_style="marble"),
        {"part": "c08_crest_pediment_2x1", "x": 3, "y": 0},
        {"part": "c11_roof_skylight_2x1", "x": 4, "y": 1},
        *[{"part": "c20_marble_eave_1x1", "x": cx, "y": 3} for cx in range(2, 7)],
        {
            "macro": "wall_span", "x": 2, "y": 4, "w": 5,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "c08_win_french_balcony_2w", "x": 3, "y": 4},
        {"part": "sl_win_balustrade_1w", "x": 5, "y": 4},
        {
            "macro": "band_span", "x": 2, "y": 6, "w": 5,
            "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r",
        },
        {"part": "c14_addon_striped_awning_3x1", "x": 3, "y": 6},
        {
            "macro": "wall_span", "x": 2, "y": 7, "w": 5,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "c02_sign_bakery_1x1", "x": 2, "y": 7},
        {"part": "c02_win_bakery_display_2w", "x": 3, "y": 7},
        {"part": "cavity_single_1x2", "x": 5, "y": 7},
        {"part": "addon_lantern_lit", "x": 6, "y": 7},
    ]
    buildings.append({
        "id": "c29_chocolatier_patisserie",
        "name": "쇼콜라티에·디저트 부티크",
        "enName": "Marble & Rose-Brick Chocolatier Patisserie",
        "description": "백대리석 평지붕과 금장 페디먼트, 2층 프렌치 발코니, 줄무늬 차양·케이크 진열창을 갖춘 중앙 전진 살롱 양옆으로 장미빛 베네치아 벽돌 익랑이 1칸 물러선 고급 쇼콜라티에·파티세리.",
        "cat": "town",
        "interior": ["bakery_shop", "shop"],
        "tags": _food_tags(
            "빵집", "파티세리", "쇼콜라티에", "초콜릿가게", "디저트부티크", "케이크점", "제과점", "과자점",
            "patisserie", "chocolatier", "bakery", "confectionery", "dessert-shop", "cake-boutique",
        ),
        "width": 9,
        "height": 9,
        "stamps": st_06,
        "doorEvents": [
            {
                "x": 5, "y": 7, "w": 1, "h": 2,
                "cavity": "cavity_single_1x2",
                "doorClosed": "door_oak_single_f0",
                "doorStrip": "door_oak_single_strip",
            },
        ],
    })

    # =========================================================================
    # 7. `c29_coffee_spice_roastery` — 커피·향신료 로스터리 (10x9, large)
    #    Warm Guild-Brick & Standing-Seam Copper Flat-Roof Roastery:
    #    Recessed Left 4w Brick Roasting Drum Kiln Hall (x=0..3, baseline y=7 = 1 tile
    #    north!) with tall brass/copper vent flue & burlap spice sacks + Forward Right
    #    6w 2-Story Copper-Flat Espresso & Spice Tasting House (x=4..9, baseline y=8)!
    # =========================================================================
    st_07: list[dict[str, Any]] = [
        # Dark backing behind forward wing's left quoin at x=4, y=4..7
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 4},
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 6},

        # --- Recessed Left 4w Stout Brick Roasting Kiln Hall (x=0..4, visible x=0..3; baseline y=7!) ---
        *_flat_parapet_deck(0, 2, 5, 2, copper_slabs, west_parapet=True, east_parapet=False),
        {"part": "cg_chimney_alchemist_flue", "x": 1, "y": 1},
        {
            "macro": "band_span", "x": 0, "y": 5, "w": 5,
            "left": "bg_band_l", "mids": ["bg_band_m"], "right": "bg_band_m",
        },
        {
            "macro": "wall_span", "x": 0, "y": 6, "w": 5,
            "left": "bg_wall_brick2f_l",
            "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
            "right": "bg_wall_brick2f_mA",
        },
        {"part": "bg_win_arch_lit_2w", "x": 1, "y": 6},
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 5},
        # Paved spice/coffee receiving dock (`x=0..3, y=8`) heaped with burlap bean sacks!
        {"part": "tc2_courtyard_floor_mA", "x": 0, "y": 8},
        {"part": "tc2_courtyard_floor_mB", "x": 1, "y": 8},
        {"part": "tc2_courtyard_floor_mA", "x": 2, "y": 8},
        {"part": "tc2_courtyard_floor_mB", "x": 3, "y": 8},
        {"part": "c04_addon_grain_sacks_2x1", "x": 1, "y": 8},

        # --- Forward Right 6w 2-Story Copper-Flat Roastery & Tasting Room (x=4..9, y=1..8; baseline y=8!) ---
        *_flat_parapet_deck(4, 1, 6, 2, copper_slabs),
        {"part": "c12_roof_pergola_2x2", "x": 5, "y": 1},
        {"part": "c15_roof_steam_vent_1x2", "x": 8, "y": 1},
        {
            "macro": "wall_span", "x": 4, "y": 4, "w": 6,
            "left": "bg_wall_brick2f_l",
            "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
            "right": "bg_wall_brick2f_r",
        },
        {"part": "bg_win_arch_lit_2w", "x": 5, "y": 4},
        {"part": "bg_win_balcony_2w", "x": 7, "y": 4},
        {
            "macro": "band_span", "x": 4, "y": 6, "w": 6,
            "left": "bg_band_l", "mids": ["bg_band_m"], "right": "bg_band_r",
        },
        {"part": "c15_addon_bistro_awning_2x1", "x": 5, "y": 6},
        {
            "macro": "wall_span", "x": 4, "y": 7, "w": 6,
            "left": "bg_wall_slate1f_l",
            "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
            "right": "bg_wall_slate1f_r",
        },
        {"part": "c14_sign_coffee_1x1", "x": 4, "y": 7},
        {"part": "tc_win_casement_lit_2w", "x": 5, "y": 7},
        {"part": "cavity_double_2x2", "x": 7, "y": 7},
        {"part": "c14_sign_tea_spice_1x1", "x": 9, "y": 7},
    ]
    buildings.append({
        "id": "c29_coffee_spice_roastery",
        "name": "커피·향신료 로스터리",
        "enName": "Copper-Flue Coffee & Spice Roastery",
        "description": "동판 평지붕과 커피·차호 간판이 걸린 2층 적벽돌 시음관 왼편으로, 황동 배기 연통이 높이 솟은 원두 로스팅 가마 별동과 삼베 원두·향신료 포대가 쌓인 로스터리 상회.",
        "cat": "town",
        "interior": ["shop", "tavern"],
        "tags": _food_tags(
            "로스터리", "커피로스터리", "원두상점", "향신료가게", "카페", "차상회", "배전소",
            "roastery", "coffee", "spice-roastery", "coffee-house", "tea-merchant",
        ),
        "width": 10,
        "height": 9,
        "stamps": st_07,
        "doorEvents": [
            {
                "x": 7, "y": 7, "w": 2, "h": 2,
                "cavity": "cavity_double_2x2",
                "doorClosed": "door_tavern_double_f0",
                "doorStrip": "door_tavern_double_strip",
            },
        ],
    })

    # =========================================================================
    # 8. `c29_orchard_cider_house` — 과수원 사과주·사이다 양조점 (11x8, large)
    #    3-Part Stepped Rustic Timber-Gable Loft + Timber-Flat Pressing House + Barrel Lean-To:
    #    Left 2w Oak Barrel Lean-To (x=0..1, baseline y=6) + Center-Left Forward 4w
    #    Wood-Gable Taproom Loft (x=2..5, baseline y=7!) + Right Recessed 5w Timber-Flat
    #    Pressing Hall (x=6..10, baseline y=6!) fronted by our oak apple-cider press!
    # =========================================================================
    st_08: list[dict[str, Any]] = [
        # Dark backing behind center forward wing's left/right quoins (`x=2` & `x=5`)
        {"part": "bg_wall_slate1f_mA", "x": 2, "y": 5},
        {"part": "bg_wall_slate1f_mA", "x": 5, "y": 5},

        # --- Left Recessed 2w Oak Cider-Barrel Lean-To (x=0..1, y=2..6; baseline y=6!) ---
        {"part": "lf_leanto_roof_l_2w", "x": 0, "y": 2},
        {"part": "lf_leanto_barrels_l_2w", "x": 0, "y": 5},

        # --- Right Recessed 5w Timber-Flat Pressing Hall (x=5..10, visible x=6..10; baseline y=6!) ---
        *_flat_parapet_deck(5, 2, 6, 2, timber_slabs, west_parapet=False, east_parapet=True),
        {"part": "c12_roof_cargo_hoist_2x2", "x": 8, "y": 2},
        {
            "macro": "wall_span", "x": 5, "y": 5, "w": 6,
            "left": "ci_wall_plaster1f_mA",
            "mids": ["ci_wall_plaster1f_mB", "ci_wall_plaster1f_mA"],
            "right": "ci_wall_plaster1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 3},
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 5},
        {"part": "tc_win_leaded_tavern_2w", "x": 7, "y": 5},
        {"part": "c03_addon_keg_rack_2x1", "x": 9, "y": 6},
        # Sunny orchard pressing yard (`x=6..8, y=7`) with oak screw cider press & red apples!
        {"part": "tc2_courtyard_floor_mA", "x": 6, "y": 7},
        {"part": "tc2_courtyard_floor_mB", "x": 7, "y": 7},
        {"part": "tc2_courtyard_floor_mA", "x": 8, "y": 7},
        {"part": "c29_addon_cider_press_2x1", "x": 6, "y": 7},

        # --- Center-Forward (+1 tile south to y=7!) 4w Rustic Wood-Gable Cider Taproom (x=2..5, y=0..7!) ---
        {"part": "nr_gable_cap_wood_4w", "x": 2, "y": 0},
        {"part": "nr_gable_front_wood_4w", "x": 2, "y": 2},
        {
            "macro": "band_span", "x": 2, "y": 5, "w": 4,
            "left": "tc_band_oak_l", "mids": ["tc_band_oak_m"], "right": "tc_band_oak_r",
        },
        {
            "macro": "wall_span", "x": 2, "y": 6, "w": 4,
            "left": "tc_wall_stone1f_l",
            "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"],
            "right": "tc_wall_stone1f_r",
        },
        {"part": "c04_sign_brewery_1x1", "x": 2, "y": 6},
        {"part": "cavity_double_2x2", "x": 3, "y": 6},
        {"part": "addon_lantern_lit", "x": 5, "y": 6},
    ]
    buildings.append({
        "id": "c29_orchard_cider_house",
        "name": "과수원 사과주·사이다 양조점",
        "enName": "Orchard Apple Cider Press & Brewery",
        "description": "박공 다락을 올린 중앙 양조 탭룸 좌측에 오크통 헛간이 붙고, 우측 1칸 뒤 목조 평지붕 착즙동 앞마당에 참나무 스크루 사과 착즙기와 붉은 사과 바구니·술통이 놓인 과수원 양조장.",
        "cat": "town",
        "interior": ["brewery", "shop"],
        "tags": _food_tags(
            "양조장", "사과주", "사이다양조장", "과실주", "와이너리", "도가", "술도가",
            "cider-house", "brewery", "orchard-press", "cidery", "winery", "taproom",
        ),
        "width": 11,
        "height": 8,
        "stamps": st_08,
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
    # 9. `c29_savory_pie_tavern` — 미트파이·수프 골목 식당 (8x7, medium)
    #    Reverse-L Cozy Half-Timbered Plaster & Stone-Flat Alley Soup & Pie House:
    #    Recessed Left 3w Hearth Kitchen & Outdoor Bench Patio (x=0..2, baseline
    #    y=5 = 1 tile north!) with smoking hearth chimney + Forward Right 5w
    #    Slate-Eave Half-Timbered Plaster Soup Parlor (x=3..7, baseline y=6)!
    # =========================================================================
    st_09: list[dict[str, Any]] = [
        # Dark backing behind forward wing's left quoin at x=3, y=4..5
        {"part": "bg_wall_slate1f_mA", "x": 3, "y": 4},

        # --- Recessed Left 3w Hearth Kitchen & Sheltered Alley Patio (x=0..3, visible x=0..2; baseline y=5!) ---
        *_flat_parapet_deck(0, 1, 4, 2, stone_slabs, west_parapet=True, east_parapet=False),
        {"part": "ci_chimney_hearth_2x2", "x": 0, "y": 0},
        {
            "macro": "wall_span", "x": 0, "y": 4, "w": 4,
            "left": "lf_wall_plaster1f_l",
            "mids": ["lf_wall_plaster1f_mA", "lf_wall_plaster1f_mB"],
            "right": "lf_wall_plaster1f_mA",
        },
        {"part": "ci_win_green_1w", "x": 1, "y": 4},
        {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 3},
        {"part": "tc2_courtyard_floor_mA", "x": 0, "y": 6},
        {"part": "tc2_courtyard_floor_mB", "x": 1, "y": 6},
        {"part": "tc2_courtyard_floor_mA", "x": 2, "y": 6},
        {"part": "c03_addon_tavern_table_2x1", "x": 0, "y": 6},

        # --- Forward Right 5w Slate-Eave Plaster Pie & Soup House (x=3..7, y=0..6; baseline y=6!) ---
        *_flat_parapet_deck(3, 0, 5, 3, stone_slabs),
        {"part": "c11_roof_skylight_2x1", "x": 5, "y": 2},
        *_slate_eave_span(3, 4, 5, right_cap=True),
        {
            "macro": "wall_span", "x": 3, "y": 5, "w": 5,
            "left": "lf_wall_plaster1f_l",
            "mids": ["lf_wall_plaster1f_mA", "lf_wall_plaster1f_mB"],
            "right": "lf_wall_plaster1f_r",
        },
        {"part": "c29_sign_soup_pot_1x1", "x": 3, "y": 5},
        {"part": "cavity_single_1x2", "x": 4, "y": 5},
        {"part": "c03_win_warm_hearth_2w", "x": 5, "y": 5},
        {"part": "c01_addon_mailbox_bench_1x2", "x": 7, "y": 5},
    ]
    buildings.append({
        "id": "c29_savory_pie_tavern",
        "name": "미트파이·수프 골목 식당",
        "enName": "Cozy Savory Pie & Soup Alley Tavern",
        "description": "슬레이트 처마와 목골 백회 벽체에 김 나는 가마솥 간판·벽난로 불빛 창문이 정겨운 본채 왼편 1칸 뒤로, 굴뚝 솟은 부엌 별동과 노천 식탁·벤치가 아늑하게 자리한 골목 식당.",
        "cat": "town",
        "interior": ["tavern"],
        "tags": _food_tags(
            "식당", "골목식당", "수프집", "미트파이", "가정식식당", "밥집", "주막", "선술집",
            "pie-shop", "soup-kitchen", "tavern", "eatery", "bistro", "diner",
        ),
        "width": 8,
        "height": 7,
        "stamps": st_09,
        "doorEvents": [
            {
                "x": 4, "y": 5, "w": 1, "h": 2,
                "cavity": "cavity_single_1x2",
                "doorClosed": "door_oak_single_f0",
                "doorStrip": "door_oak_single_strip",
            },
        ],
    })

    # =========================================================================
    # 10. `c29_street_stew_kitchen` — 개방형 거리 국밥·스튜 주방 (10x7, medium)
    #     Wide Open Ground-Floor Serving Counter under Timber Flat-Deck Roof:
    #     Forward Left 7w Open-Counter Street Kitchen (x=0..6, baseline y=6) with
    #     festive lantern garlands & steaming cauldron sign + Recessed Right 3w
    #     Stone-Chimney Broth Hearth Annex (x=7..9, baseline y=5 = 1 tile north!)!
    # =========================================================================
    st_10: list[dict[str, Any]] = [
        # Dark backing behind forward counter wing's right quoin at x=6, y=4..5
        {"part": "bg_wall_slate1f_mA", "x": 6, "y": 4},

        # --- Recessed Right 3w Broth-Cauldron Hearth Annex (x=6..9, visible x=7..9; baseline y=5!) ---
        *_flat_parapet_deck(6, 1, 4, 1, timber_slabs, west_parapet=False, east_parapet=True),
        {"part": "wt_chimney_stone_2x2", "x": 7, "y": 0},
        {
            "macro": "band_span", "x": 6, "y": 3, "w": 4,
            "left": "wt_band_m", "mids": ["wt_band_m"], "right": "wt_band_r",
        },
        {
            "macro": "wall_span", "x": 6, "y": 4, "w": 4,
            "left": "wt_wall_cobble1f_mA",
            "mids": ["wt_wall_cobble1f_mB", "wt_wall_cobble1f_mA"],
            "right": "wt_wall_cobble1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 2},
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 4},
        {"part": "wt_win_porthole_1w", "x": 8, "y": 4},
        {"part": "c03_addon_tavern_table_2x1", "x": 7, "y": 6},

        # --- Forward Left 7w Open Serving-Counter Street Stew Kitchen (x=0..6, y=1..6; baseline y=6!) ---
        *_flat_parapet_deck(0, 1, 7, 2, timber_slabs),
        {"part": "c15_roof_steam_vent_1x2", "x": 1, "y": 1},
        {"part": "c12_roof_pergola_2x2", "x": 4, "y": 1},
        {
            "macro": "band_span", "x": 0, "y": 4, "w": 7,
            "left": "wt_band_l", "mids": ["wt_band_m"], "right": "wt_band_r",
        },
        # Festive glowing street lantern garland across the open serving counter eave!
        {"part": "c15_addon_lantern_string_2x1", "x": 1, "y": 4},
        {"part": "c15_addon_lantern_string_2x1", "x": 3, "y": 4},
        {
            "macro": "wall_span", "x": 0, "y": 5, "w": 7,
            "left": "wt_wall_cobble1f_l",
            "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
            "right": "wt_wall_cobble1f_r",
        },
        {"part": "c29_sign_soup_pot_1x1", "x": 0, "y": 5},
        {"part": "tc_arcade_market_bayA", "x": 1, "y": 5},
        {"part": "cavity_single_1x2", "x": 5, "y": 5},
        {"part": "addon_lantern_lit", "x": 6, "y": 5},
        {"part": "c03_addon_menu_board_1x1", "x": 6, "y": 6},
    ]
    buildings.append({
        "id": "c29_street_stew_kitchen",
        "name": "개방형 거리 국밥·스튜 주방",
        "enName": "Open-Counter Street Stew & Noodle Kitchen",
        "description": "널판 평지붕과 줄등(랜턴 갈란드) 처마 아래 4칸 폭의 개방형 목조 배식 카운터와 김 나는 가마솥 간판을 열고, 우측 뒤편 육수 아궁이 별채 앞에 노천 식탁을 둔 거리 국밥·스튜 주방.",
        "cat": "town",
        "interior": ["tavern", "shop"],
        "tags": _food_tags(
            "식당", "국밥집", "스튜주방", "국수집", "포장마차", "노점식당", "거리주방", "개방형식당",
            "stew-kitchen", "noodle-stall", "street-food", "open-kitchen", "ramen-stall", "tavern",
        ),
        "width": 10,
        "height": 7,
        "stamps": st_10,
        "doorEvents": [
            {
                "x": 5, "y": 5, "w": 1, "h": 2,
                "cavity": "cavity_single_1x2",
                "doorClosed": "door_oak_single_f0",
                "doorStrip": "door_oak_single_strip",
            },
        ],
    })

    return buildings


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    PARTS_DIR.mkdir(parents=True, exist_ok=True)

    new_parts = author_c29_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])

    buildings = build_10_food_craft_shops()
    pack_doc = emit_pack_outputs(
        PACK_SLUG,
        PACK_TITLE,
        OUT_DIR,
        buildings,
        lib,
        featured_gif_index=0,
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
