#!/usr/bin/env python3
"""Category 67 (`cat67_markets_foodhalls_20` — 대시장·향신료 바자르·로스터리·베이커리·야시장 푸드홀 20종) Builder.

Part of the `beodeul_city` 1,000-type 2-Layer Modular Building Catalog (`building-gen-v2`).
Authors 6 signature 16px food-craft & market-hall modular parts (`c67_*`, strictly locked to
the 91-color `beodeul-city.json` palette with `pv=0`, `av=0`, `#000000=0px`, and non-opaque
overlay sub-cells for pure 2-layer `upper` compilation) and assembles EXACTLY 20 genuinely
diverse Market Halls, Spice Bazaars, Roasteries, Bakeries, Patisseries & Night-Market Food
Courts obeying `building-gen-v2` SD1–SD5:

  1. `c67_hearth_oven_sourdough_bakery`      — 화덕 사워도우 베이커리 (10x8, featured GIF)
  2. `c67_copper_drum_coffee_roastery`       — 동드럼 커피 로스터리 (10x9)
  3. `c67_gilded_viennese_patisserie_salon`  — 빈풍 금장 파티세리 살롱 (9x9)
  4. `c67_aged_cheese_cave_creamery`         — 동굴 숙성 치즈·크리머리 (10x8)
  5. `c67_aromatic_spice_tea_bazaar`         — 향신료·명차 바자르 상회 (11x8)
  6. `c67_smokehouse_artisan_charcuterie`    — 훈제육·샤퀴테리 정육 공방 (10x9)
  7. `c67_pierside_ice_fishmonger_hall`      — 부두 얼음 어시장·수산홀 (11x8, harbour)
  8. `c67_honey_jam_mead_apiary_shop`        — 꿀·과일잼·미드 양봉 상점 (9x7)
  9. `c67_warm_apple_pie_tart_takeaway`      — 따끈한 애플파이·타르트 포장점 (7x7)
 10. `c67_lantern_night_market_food_hall`    — 등불 야시장 먹자골목 회관 (11x8)
 11. `c67_chocolatier_confectionery_boutique`— 수제 쇼콜라티에·사탕 부티크 (8x8)
 12. `c67_fresh_pasta_olive_oil_delicatessen`— 생면 파스타·올리브유 델리카트슨 (9x8)
 13. `c67_covered_fruit_produce_arcade`      — 지붕형 청과·농산물 아케이드 (12x8, 2 doors)
 14. `c67_street_corner_pretzel_sausage_stall`— 길모퉁이 프레첼·소시지 그릴 노점 (6x6, small)
 15. `c67_pickled_goods_vinegar_cellar_shop` — 절임채소·발효식초 지하상점 (8x8)
 16. `c67_craft_beer_malt_bottle_shop`       — 수제맥주·몰트 보틀샵 (10x9)
 17. `c67_rooftop_herb_tea_blending_house`   — 옥상 약초원·블렌딩 티하우스 (9x8)
 18. `c67_twin_awning_town_provision_market` — 쌍차양 읍내 종합 식료품 시장 (12x8, 2 doors)
 19. `c67_glass_skylight_indoor_farmers_market` — 유리 천창 실내 파머스 마켓 (12x9)
 20. `c67_grand_central_covered_food_hall`   — 중앙 대시장 커버드 푸드홀 (15x10, 2 doors)
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO_ROOT / "harness/building-gen"))

from building_gen.assemble import _expand_macro  # noqa: E402
from building_gen.catalog100_lib import (  # noqa: E402
    BGEN_ROOT,
    UnifiedPartLibrary,
    emit_pack_outputs,
    pal_color,
    save_verified_part,
)

PACK_SLUG = "cat67_markets_foodhalls_20"
PACK_TITLE = "대시장·향신료 바자르·로스터리·베이커리·야시장 푸드홀 20종"
OUT_DIR = BGEN_ROOT / "catalog100" / PACK_SLUG
PARTS_DIR = OUT_DIR / "parts"

CANONICAL_INTERIORS = frozenset({
    "shop",
    "bakery",
    "tavern",
    "brewery",
    "warehouse",
    "storeroom",
    "workshop",
})

# -----------------------------------------------------------------------------
# Locked 91-color Beodeul City palette tokens (`beodeul-city.json`, zero #000000)
# -----------------------------------------------------------------------------
DK_UMBER = pal_color("#130d06")
DK_ESP = pal_color("#1e150a")
SHD_WARM = pal_color("#22150c")

# Iron / Slate / Dressed Stone / Carrara Marble ramp
I0 = pal_color("#262729")
I1 = pal_color("#37383c")
I2 = pal_color("#4b4b52")
I3 = pal_color("#5a5b62")
I4 = pal_color("#777579")
I5 = pal_color("#797a84")
S_SHD = pal_color("#929391")
S_MD = pal_color("#a8aaa7")
S_LT = pal_color("#c4c6c3")
S_LIME = pal_color("#d9d2be")
S_CREAM = pal_color("#dee0dd")
S_WHITE = pal_color("#f7fdff")

# Warm Plaster / Cream / Burlap Sack / Pastry Glaze ramp
P0 = pal_color("#867972")
P1 = pal_color("#9a8c81")
P2 = pal_color("#ad9d94")
P3 = pal_color("#c8b5a8")
P4 = pal_color("#e5d4c3")
P5 = pal_color("#f4ddcc")
ROSE_LT = pal_color("#e8d2d2")
ROSE_MD = pal_color("#c4b1b1")

# Seasoned Oak / Baked Crust / Burnished Copper ramp
W1 = pal_color("#312210")
W2 = pal_color("#452a17")
W3 = pal_color("#573921")
W4 = pal_color("#653f23")
W5 = pal_color("#885a26")
W6 = pal_color("#ae6930")
W7 = pal_color("#c69250")
COP_DK = pal_color("#744c2a")
COP_MD = pal_color("#9b5d2b")
COP_HI = pal_color("#c87937")

# Golden Croissant / Saffron / Turmeric / Cheese / Lantern Glow ramp
GLD0 = pal_color("#ba7033")
GLD1 = pal_color("#c97a33")
GLD2 = pal_color("#fbc10d")
GLD3 = pal_color("#f0df97")

# Crimson / Paprika / Berry Tart / Charcuterie / Paper Lantern ramp
R0 = pal_color("#341826")
R1 = pal_color("#502120")
R2 = pal_color("#6b2c2b")
R3 = pal_color("#7f3433")
R4 = pal_color("#923b3a")
R5 = pal_color("#a40100")
PLUM_MD = pal_color("#6b3356")
TC_SPICE = pal_color("#b85530")

# Deep Indigo / Glass / Noren Curtain / Crushed Ice Glint ramp
B0 = pal_color("#071528")
B1 = pal_color("#201e45")
B2 = pal_color("#212d42")
B3 = pal_color("#2e2b66")
B4 = pal_color("#524cb1")
B5 = pal_color("#cbc6e5")
TEAL_DK = pal_color("#374243")
TEAL_HI = pal_color("#3fa2ae")

# Fresh Herb / Melon / Matcha Tea / Awning Green ramp
G0 = pal_color("#3f723e")
G1 = pal_color("#618c3b")
G2 = pal_color("#729c44")
G3 = pal_color("#84ab52")
G4 = pal_color("#8bb14e")

COMMON_MARKET_TAGS = [
    "버들항",
    "시장",
    "대시장",
    "상점",
    "먹거리",
    "식료품",
    "푸드홀",
    "바자르",
    "beodeul",
    "market",
    "food-hall",
    "bazaar",
    "food-craft",
    "shop",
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
# PART A — AUTHOR 6 SIGNATURE MARKET & FOOD-CRAFT PARTS (`c67_*`)
# =============================================================================


def _build_win_croissant_patisserie_2w() -> Image.Image:
    """`2x2` (`32x32`) Gilded Bakery & Patisserie Showcase Window (`c67_win_croissant_patisserie_2w`).

    Features a brass-trimmed mahogany bay vitrine with warm amber lighting, upper shelf of
    buttery golden crescent croissants & glazed pretzels, and lower marble counter displaying
    a 2-tier strawberry-cream gateau and berry tarts.
    """
    cv = OverlayCanvas(2, 2)

    # 1. Moulded Mahogany & Gilded Brass Shopfront Cornice (`x=2..29, y=2..5`)
    cv.hline(2, 29, 2, GLD3)
    cv.hline(2, 29, 3, W6)
    cv.hline(2, 29, 4, W3)
    cv.hline(3, 28, 5, GLD2)

    # 2. Outer Bay Frame & Brass Mullions (`x=2..29, y=6..26`)
    cv.rect(2, 6, 29, 26, W2)
    cv.vline(2, 6, 26, W5)
    cv.vline(3, 6, 26, GLD1)
    cv.vline(28, 6, 26, W3)
    cv.vline(29, 6, 26, DK_UMBER)

    # Warm honey-lit bakery vitrine interior (`x=4..27, y=6..25`)
    cv.rect(4, 6, 27, 15, W4)
    cv.rect(4, 16, 27, 25, W3)
    # Soft warm interior back-wall glow
    cv.rect(5, 7, 26, 13, GLD0)
    cv.rect(6, 7, 14, 10, GLD1)

    # Scalloped burgundy-and-cream patisserie interior curtain valance (`y=6..8`)
    for cx in range(4, 28):
        val_c = R4 if (cx // 2) % 2 == 0 else P5
        cv.px(cx, 6, val_c)
        cv.px(cx, 7, R2 if (cx // 2) % 2 == 0 else P3)
        if cx % 2 == 0:
            cv.px(cx, 8, GLD2)

    # 3. Upper Glass Brass Shelf (`y=15`) with Golden Croissants & Pretzel!
    cv.hline(4, 27, 15, S_CREAM)
    cv.hline(4, 27, 16, W5)
    # Left: Plump crescent butter croissant (`x=5..11, y=11..14`)
    cv.hline(6, 10, 11, GLD3)
    cv.hline(5, 11, 12, GLD2)
    cv.hline(5, 11, 13, GLD1)
    cv.px(5, 14, W6)
    cv.px(11, 14, W6)
    cv.px(8, 12, S_WHITE)  # flaky glaze glint
    # Center: Twisted Bavarian pretzel (`x=13..18, y=10..14`)
    cv.hline(14, 15, 10, GLD2)
    cv.hline(16, 17, 10, GLD2)
    cv.rect(13, 11, 18, 13, W6)
    cv.px(14, 11, GLD3)
    cv.px(17, 11, GLD2)
    cv.px(15, 12, S_WHITE)  # salt crystal
    cv.hline(14, 17, 14, GLD1)
    # Right: Golden brioche / sourdough boule (`x=20..26, y=11..14`)
    cv.hline(21, 25, 11, GLD3)
    cv.rect(20, 12, 26, 14, GLD1)
    cv.hline(21, 23, 12, S_WHITE)  # flour score slash
    cv.hline(20, 26, 14, W5)

    # 4. Lower Carrara Marble Vitrine Counter (`y=24..25`) with Tiered Cake & Berry Tarts!
    cv.hline(4, 27, 24, S_WHITE)
    cv.hline(4, 27, 25, S_LT)
    # Left: 2-Tier Viennese Strawberry-Cream Gateau (`x=6..13, y=18..23`)
    cv.hline(8, 11, 18, R5)        # ruby strawberry crown
    cv.px(9, 18, S_WHITE)
    cv.hline(7, 12, 19, S_WHITE)   # upper whipped cream tier
    cv.hline(7, 12, 20, P4)
    cv.hline(6, 13, 21, S_WHITE)   # lower cream frosting
    cv.hline(6, 13, 22, ROSE_LT)
    cv.hline(6, 13, 23, GLD2)      # golden cake stand
    # Center: Glazed Berry & Lemon Fruit Tarts (`x=15..20, y=20..23`)
    cv.hline(15, 17, 21, R5)
    cv.px(16, 20, S_WHITE)
    cv.hline(15, 17, 22, GLD2)
    cv.hline(18, 20, 21, GLD2)
    cv.px(19, 20, G3)              # mint leaf
    cv.hline(18, 20, 22, W7)
    cv.hline(15, 20, 23, S_CREAM)
    # Right: Chocolate Ganache Opera Torte (`x=22..26, y=20..23`)
    cv.hline(22, 26, 20, GLD2)     # gold leaf topping
    cv.rect(22, 21, 26, 22, DK_ESP)
    cv.hline(22, 26, 23, P4)

    # Vertical slim brass glass mullion (`x=12`? Keep off cake -> at `x=14`) & diagonal glass specular glint
    cv.vline(14, 8, 24, GLD1)
    cv.px(5, 8, S_WHITE)
    cv.px(6, 9, S_CREAM)
    cv.px(25, 8, S_WHITE)

    # 5. Carved Stone Window Sill & Corbels (`x=1..30, y=26..29`)
    cv.hline(1, 30, 26, S_WHITE)
    cv.hline(1, 30, 27, S_LIME)
    cv.hline(2, 29, 28, S_SHD)
    cv.rect(3, 28, 5, 29, S_MD)
    cv.rect(26, 28, 28, 29, S_MD)
    cv.hline(3, 30, 29, SHD_WARM)

    return cv.to_image("c67_win_croissant_patisserie_2w")


def _build_addon_spice_bazaar_canopy_3x2() -> Image.Image:
    """`3x2` (`48x32`) Grounded Spice-Sack & Saffron Bazaar Canopy Stall (`c67_addon_spice_bazaar_canopy_3x2`).

    Features grounded oak corner posts on stone plinth shoes (`y=30`), a 3/4 sloped crimson
    & saffron-gold striped bazaar canopy (`y=2..11`), hanging chili ristras, herb bundles &
    brass balance scale, and open burlap spice sacks brimming with golden turmeric, fiery
    paprika, sumac, and emerald green tea leaves.
    """
    cv = OverlayCanvas(3, 2)

    # 1. Grounded Seasoned-Oak Corner & Mid Posts (`y=8..30`) + Stone Shoes (`y=29..30`)
    for px0 in (3, 23, 43):
        cv.vline(px0, 8, 29, W6)
        cv.vline(px0 + 1, 8, 29, W2)
        cv.rect(px0 - 1, 29, px0 + 2, 30, S_LIME)
        cv.hline(px0 - 1, px0 + 2, 30, I2)

    # 2. 3/4 Sloped Saffron-Gold & Bazaar-Crimson Striped Canopy (`x=2..45, y=2..11`)
    cv.hline(4, 43, 2, W5)  # upper oak ridge bar
    for ry in range(3, 10):
        inset = max(0, (6 - ry) // 2)
        for rx in range(2 + inset, 46 - inset):
            stripe = ((rx - 2) // 4) % 2
            if stripe == 0:
                c = R5 if ry < 7 else R3
                if ry == 3:
                    c = R4
            else:
                c = GLD3 if ry == 3 else (GLD2 if ry < 8 else GLD1)
            cv.px(rx, ry, c)
    # Scalloped golden-tassel front valance (`y=10..11`)
    for rx in range(2, 46):
        stripe = ((rx - 2) // 4) % 2
        cv.px(rx, 10, R2 if stripe == 0 else W6)
        if rx % 2 == 0:
            cv.px(rx, 11, GLD2 if stripe == 0 else R5)
        else:
            cv.px(rx, 11, DK_UMBER)

    # 3. Hanging Chili Ristras, Dried Herbs & Brass Merchant Scale (`y=12..17`)
    # Left: Hanging crimson chili pepper ristra (`x=8..9, y=12..16`)
    cv.px(8, 12, G1)
    cv.rect(8, 13, 9, 15, R5)
    cv.px(8, 16, TC_SPICE)
    # Left-mid: Hanging emerald rosemary/mint bundle (`x=15..16, y=12..16`)
    cv.px(15, 12, W7)
    cv.rect(15, 13, 16, 15, G2)
    cv.px(16, 16, G4)
    # Right-mid: Gleaming brass spice balance scale (`x=29..35, y=12..16`)
    cv.vline(32, 12, 14, GLD2)
    cv.hline(29, 35, 13, GLD3)
    cv.hline(29, 30, 15, GLD2)
    cv.hline(34, 35, 15, GLD2)
    # Right: Hanging saffron/garlic braid (`x=39..40, y=12..16`)
    cv.rect(39, 12, 40, 15, P5)
    cv.px(39, 16, GLD3)

    # 4. Low Stepped Oak Bazaar Display Bench (`x=4..43, y=24..30`) + Ground Shadow
    cv.hline(3, 45, 30, SHD_WARM)
    cv.rect(5, 26, 42, 29, W3)
    cv.hline(4, 43, 25, W6)

    # Five Brimming Open Burlap Spice Sacks (`y=18..29`) with Rolled Jute Cuffs!
    sack_specs = [
        (5, 11, GLD2, GLD3),     # Bright golden turmeric mound
        (13, 19, R5, TC_SPICE),  # Fiery smoked paprika mound
        (21, 27, G2, G4),        # Emerald loose-leaf green tea / cardamom
        (29, 35, GLD1, GLD2),    # Warm cinnamon / saffron threads
        (37, 42, R3, ROSE_LT),   # Deep burgundy sumac / hibiscus
    ]
    for sx0, sx1, sp_col, sp_hi in sack_specs:
        mid = (sx0 + sx1) // 2
        # Conical fragrant spice heap (`y=18..21`)
        cv.hline(mid - 1, mid + 1, 18, sp_hi)
        cv.hline(sx0 + 1, sx1 - 1, 19, sp_col)
        cv.px(mid - 1, 19, sp_hi)
        cv.hline(sx0, sx1, 20, sp_col)
        # Rolled light-burlap cuff (`y=21..22`)
        cv.hline(sx0, sx1, 21, P5)
        cv.hline(sx0, sx1, 22, P3)
        # Plump woven jute sack belly (`y=23..28`)
        cv.rect(sx0, 23, sx1, 28, P2)
        cv.vline(sx0, 23, 28, P4)
        cv.vline(sx1, 23, 28, P0)
        cv.hline(sx0, sx1, 25, W7)  # twine tie band
        cv.hline(sx0, sx1, 28, W4)
        # Wooden spice scoop tucked into mound
        cv.px(sx1 - 1, 18, W7)

    return cv.to_image("c67_addon_spice_bazaar_canopy_3x2")


def _build_chimney_copper_roaster_vent_2x2() -> Image.Image:
    """`2x2` (`32x32`) Burnished Copper Espresso & Coffee-Roaster Cyclone Chimney (`c67_chimney_copper_roaster_vent_2x2`).

    Features an ashlar/cast-iron roof curb, a riveted burnished-copper chaff-collector cyclone
    drum with a white-dial brass pressure gauge, twin copper exhaust flues with conical caps,
    and fragrant cream roast-steam wisps.
    """
    cv = OverlayCanvas(2, 2)

    # 1. Fragrant Rising Roast-Aroma Steam Wisps (`y=1..5`)
    cv.px(10, 2, S_WHITE)
    cv.px(11, 1, P5)
    cv.px(9, 4, P4)
    cv.px(21, 1, S_WHITE)
    cv.px(22, 2, P5)
    cv.px(20, 3, P4)

    # 2. Twin Conical Copper Weather Cowls (`x=6..14` and `x=17..25`, `y=5..9`)
    for cx0 in (6, 17):
        cv.hline(cx0 + 3, cx0 + 5, 5, GLD3)
        cv.hline(cx0 + 1, cx0 + 7, 6, COP_HI)
        cv.hline(cx0, cx0 + 8, 7, W6)
        cv.px(cx0 + 1, 7, GLD2)
        cv.hline(cx0 + 1, cx0 + 7, 8, DK_ESP)  # dark under-cowl shadow gap

    # 3. Twin Vertical Burnished Copper Exhaust Pipes (`x=8..12` & `x=19..23`, `y=9..23`)
    for px0 in (8, 19):
        cv.rect(px0, 9, px0 + 4, 23, COP_MD)
        cv.vline(px0, 9, 23, COP_HI)
        cv.vline(px0 + 1, 9, 23, GLD2)  # bright metallic copper specular highlight
        cv.vline(px0 + 3, 9, 23, W4)
        cv.vline(px0 + 4, 9, 23, W2)
        cv.hline(px0, px0 + 4, 12, I1)  # riveted iron collar ring

    # 4. Central Horizontal Riveted Copper Roaster Cyclone Drum (`x=6..25, y=14..21`)
    cv.rect(6, 14, 25, 21, COP_MD)
    cv.hline(7, 24, 13, COP_HI)
    cv.hline(7, 24, 14, GLD2)
    cv.hline(6, 25, 15, GLD3)  # cylindrical drum top specular band
    cv.hline(6, 25, 20, W4)
    cv.hline(7, 24, 21, W2)
    # Brass end bands & rivets
    cv.vline(7, 14, 20, I2)
    cv.vline(24, 14, 20, I1)
    for rx in (10, 14, 18, 22):
        cv.px(rx, 15, S_WHITE)
        cv.px(rx, 19, W1)

    # Round Brass Pressure Gauge Dial in center (`x=14..17, y=16..19`)
    cv.rect(14, 16, 17, 19, GLD2)
    cv.rect(15, 17, 16, 18, S_WHITE)
    cv.px(16, 17, R5)  # tiny red gauge needle!

    # 5. Heavy Cast-Iron & Dressed-Stone Rooftop Curb Base (`x=5..26, y=22..29`)
    cv.hline(5, 26, 22, I4)
    cv.rect(5, 23, 26, 25, I2)
    cv.vline(5, 23, 25, I5)
    cv.vline(26, 23, 25, I0)
    cv.hline(4, 27, 26, S_CREAM)
    cv.rect(4, 27, 27, 28, S_MD)
    cv.vline(4, 27, 28, S_LT)
    cv.vline(27, 27, 28, I3)
    cv.hline(5, 28, 29, SHD_WARM)

    return cv.to_image("c67_chimney_copper_roaster_vent_2x2")


def _build_addon_fruit_cheese_stall_3x2() -> Image.Image:
    """`3x2` (`48x32`) Open-Air Market Fruit, Melon, Citrus & Cheese-Wheel Stall (`c67_addon_fruit_cheese_stall_3x2`).

    Grounded timber market stall (`y=30`) with an emerald-and-cream 3/4 canvas awning (`y=2..10`),
    chalkboard price sign, and slanted crate bins bursting with crimson apples, golden citrus,
    striped green melons, purple grapes, and golden/red-wax artisan cheese wheels.
    """
    cv = OverlayCanvas(3, 2)

    # 1. Grounded Oak Stall Posts (`x=3..4`, `x=43..44`, `y=8..30`) + Mid Leg (`x=23..24`)
    for px0 in (3, 23, 43):
        cv.vline(px0, 9, 30, W6)
        cv.vline(px0 + 1, 9, 30, W3)

    # 2. Emerald-Green & Cream Striped 3/4 Market Awning (`x=2..45, y=2..10`)
    cv.hline(3, 44, 2, W5)
    for ry in range(3, 9):
        for rx in range(2, 46):
            stripe = ((rx - 2) // 4) % 2
            if stripe == 0:
                c = G3 if ry == 3 else (G1 if ry < 7 else G0)
            else:
                c = S_WHITE if ry == 3 else (P5 if ry < 7 else P3)
            cv.px(rx, ry, c)
    # Scalloped awning valance (`y=9..10`)
    for rx in range(2, 46):
        stripe = ((rx - 2) // 4) % 2
        cv.px(rx, 9, G0 if stripe == 0 else P2)
        if rx % 2 == 1:
            cv.px(rx, 10, G2 if stripe == 0 else S_CREAM)

    # Hanging Slate Price Chalkboard under center eave (`x=19..28, y=11..15`)
    cv.rect(19, 11, 28, 15, W5)
    cv.rect(20, 12, 27, 14, I1)
    cv.hline(21, 23, 12, S_WHITE)  # chalk price marks
    cv.hline(21, 25, 14, GLD3)

    # 3. Slanted 2-Tier Oak Produce & Cheese Display Counter (`x=3..44, y=16..30`)
    cv.hline(3, 45, 30, SHD_WARM)
    # Lower sturdy timber apron & crate storage (`y=24..29`)
    cv.rect(4, 25, 43, 29, W4)
    cv.hline(3, 44, 24, W7)
    cv.hline(4, 43, 29, W1)
    # Wicker harvest baskets tucked under counter (`x=7..14` & `x=33..40`, `y=26..28`)
    cv.rect(7, 26, 14, 28, W6)
    cv.hline(8, 13, 26, GLD2)
    cv.rect(33, 26, 40, 28, W6)
    cv.hline(34, 39, 26, R5)

    # Slanted Produce Crate Bins (`y=16..23`) divided by oak slats
    cv.rect(4, 16, 43, 23, W3)
    for div_x in (4, 14, 24, 34, 43):
        cv.vline(div_x, 16, 23, W7)

    # Bin 1 (`x=5..13, y=16..23`): Glossy Crimson Apples & Emerald Leaves
    cv.rect(5, 17, 13, 23, R4)
    for ax, ay in ((6, 17), (9, 17), (12, 18), (7, 20), (10, 20), (6, 22), (11, 22)):
        cv.rect(ax, ay, ax + 1, ay + 1, R5)
        cv.px(ax, ay, ROSE_LT)
    cv.px(8, 17, G4)
    cv.px(11, 20, G3)

    # Bin 2 (`x=15..23, y=16..23`): Bright Golden Lemons, Pears & Oranges
    cv.rect(15, 17, 23, 23, GLD1)
    for lx, ly in ((16, 17), (19, 17), (21, 18), (16, 20), (20, 20)):
        cv.rect(lx, ly, lx + 1, ly + 1, GLD2)
        cv.px(lx, ly, GLD3)
    cv.rect(16, 22, 22, 23, TC_SPICE)  # sweet oranges row
    cv.px(18, 22, GLD2)

    # Bin 3 (`x=25..33, y=16..23`): Striped Watermelons & Royal Purple Grape Clusters
    # Two plump striped melons (`y=17..20`)
    for mx in (25, 30):
        cv.rect(mx, 17, mx + 3, 20, G0)
        cv.vline(mx + 1, 17, 20, G3)
        cv.px(mx + 1, 17, G4)
    # Purple & lavender grape clusters (`y=21..23`)
    cv.rect(25, 21, 33, 23, PLUM_MD)
    for gx in (26, 28, 30, 32):
        cv.px(gx, 21, B4)
        cv.px(gx, 22, B5)

    # Bin 4 (`x=35..42, y=16..23`): Stacked Golden Gouda & Red-Wax Edam Cheese Wheels!
    # Upper red-wax Edam wheel (`x=36..41, y=16..19`) with cut golden wedge
    cv.hline(37, 40, 16, R4)
    cv.rect(36, 17, 41, 19, R5)
    cv.rect(39, 17, 40, 18, GLD3)  # cut cream interior wedge
    # Lower golden Gouda wheel (`x=35..42, y=20..23`)
    cv.hline(36, 41, 20, GLD3)
    cv.rect(35, 21, 42, 23, GLD2)
    cv.hline(35, 42, 23, GLD0)
    cv.px(37, 21, S_WHITE)

    return cv.to_image("c67_addon_fruit_cheese_stall_3x2")


def _build_addon_nightmarket_lantern_frieze_3x1() -> Image.Image:
    """`3x1` (`48x16`) Night-Market Paper-Lantern & Merchant Noren Frieze (`c67_addon_nightmarket_lantern_frieze_3x1`).

    Mounts flush under any 1F eave/band span (`x=1..46, y=1..14`): seasoned-oak eave beam,
    split indigo & burgundy merchant *noren* curtains, and 5 glowing crimson-and-amber ribbed
    paper lanterns with golden tassels.
    """
    cv = OverlayCanvas(3, 1)

    # 1. Continuous Seasoned-Oak Eave Beam (`x=1..46, y=1..3`) — anchors directly to building eave!
    cv.hline(1, 46, 1, W7)
    cv.hline(1, 46, 2, W4)
    cv.hline(1, 46, 3, DK_UMBER)

    # 2. Split Indigo & Burgundy Merchant Noren Curtains (`y=4..9`) behind the lantern string
    noren_panels = [
        (2, 8, B1, B3, S_WHITE),
        (10, 15, B1, B3, S_WHITE),
        (17, 22, R1, R3, GLD3),
        (25, 30, R1, R3, GLD3),
        (32, 37, B1, B3, S_WHITE),
        (39, 45, B1, B3, S_WHITE),
    ]
    for nx0, nx1, col_dk, col_hi, crest_col in noren_panels:
        cv.rect(nx0, 4, nx1, 8, col_hi)
        cv.hline(nx0, nx1, 8, col_dk)
        cv.hline(nx0, nx1, 9, DK_UMBER)
        # Crisp white/gold shop crest mark in center of each noren flap
        mid = (nx0 + nx1) // 2
        cv.px(mid, 5, crest_col)
        cv.px(mid, 6, crest_col)

    # Swooping dark-iron lantern cord (`y=4..5`)
    for cx in range(2, 46):
        cy = 4 if (cx % 9 in (0, 1, 8)) else 5
        cv.px(cx, cy, I1)

    # 3. Five Plump Glowing Crimson & Golden-Amber Paper Lanterns (`y=4..14`)
    lantern_xs = [4, 13, 22, 31, 40]
    for idx, lx in enumerate(lantern_xs):
        is_crimson = (idx % 2 == 0)
        body_outer = R5 if is_crimson else GLD1
        body_mid = TC_SPICE if is_crimson else GLD2
        # Top iron cap (`x=lx+1..lx+2, y=4`)
        cv.hline(lx + 1, lx + 2, 4, I0)
        # Plump 4x7 paper lantern body (`x=lx..lx+3, y=5..11`)
        cv.rect(lx, 6, lx + 3, 10, body_outer)
        cv.hline(lx + 1, lx + 2, 5, body_mid)
        cv.hline(lx + 1, lx + 2, 11, body_outer)
        # Warm glowing candle core (`x=lx+1..lx+2, y=7..9`)
        cv.rect(lx + 1, 7, lx + 2, 9, GLD2 if is_crimson else GLD3)
        cv.px(lx + 1, 7, S_WHITE)
        cv.px(lx + 2, 8, GLD3 if is_crimson else S_WHITE)
        # Bottom iron rim (`y=12`) & golden silk tassel (`y=13..14`)
        cv.hline(lx + 1, lx + 2, 12, I0)
        cv.px(lx + 1, 13, GLD2)
        cv.px(lx + 2, 14, GLD1)

    return cv.to_image("c67_addon_nightmarket_lantern_frieze_3x1")


def _build_addon_marble_butcher_fish_counter_3x2() -> Image.Image:
    """`3x2` (`48x32`) Carrara Marble Butcher & Ice-Fishmonger Slab Counter (`c67_addon_marble_butcher_fish_counter_3x2`).

    Grounded dressed-stone base (`y=21..30`) topped by a thick veined white Carrara marble
    counter slab (`y=17..20`), overhead oak-and-iron butcher rail (`y=2..5`) hanging cured
    charcuterie sausages & smoked ham on the left, steel cleaver on oak block in center, and
    sparkling crushed-ice fish bed with silver sea bream & salmon fillets on the right.
    """
    cv = OverlayCanvas(3, 2)

    # 1. Overhead Oak Support Posts (`x=3..4`, `x=43..44`, `y=2..20`) & Wrought-Iron Hook Rail (`y=3..4`)
    for px0 in (3, 43):
        cv.vline(px0, 2, 20, W6)
        cv.vline(px0 + 1, 2, 20, W2)
    cv.hline(3, 44, 2, W7)
    cv.hline(5, 42, 4, I1)
    cv.hline(5, 42, 5, I4)

    # 2. Left Overhead (`x=7..21, y=5..15`): Hanging Smoked Ham & Artisan Sausage Links!
    # Hook 1 (`x=9`): Plump cured prosciutto / smoked ham (`x=7..11, y=7..14`)
    cv.vline(9, 5, 6, S_LT)
    cv.px(9, 7, P5)  # bone shank
    cv.rect(8, 8, 10, 13, R3)
    cv.vline(7, 9, 12, R4)
    cv.px(8, 9, R5)
    cv.hline(8, 10, 14, W4)
    # Hook 2 (`x=15`): Linked crimson chorizo / salami loop (`x=13..17, y=6..13`)
    cv.px(15, 5, S_LT)
    cv.vline(14, 7, 12, R5)
    cv.vline(16, 7, 12, R4)
    cv.px(14, 9, ROSE_LT)
    cv.px(16, 10, ROSE_LT)
    cv.px(15, 6, W7)
    cv.px(15, 13, W7)
    # Hook 3 (`x=20`): Golden smoked kielbasa sausage pair (`x=19..21, y=6..13`)
    cv.px(20, 5, S_LT)
    cv.vline(19, 7, 12, W6)
    cv.vline(21, 7, 12, GLD1)

    # Right Overhead (`x=28..39, y=5..12`): Hanging Brass Fish Scale & Maritime Price Tag
    cv.vline(33, 5, 8, GLD2)
    cv.hline(30, 36, 8, GLD3)
    cv.hline(30, 36, 11, S_LT)  # silver weighing pan
    cv.px(30, 9, I3)
    cv.px(36, 9, I3)

    # 3. Thick Veined White Carrara Marble Slab (`x=2..45, y=17..20`)
    cv.rect(2, 17, 45, 19, S_WHITE)
    cv.hline(2, 45, 19, S_CREAM)
    cv.hline(2, 45, 20, S_MD)
    # Subtle grey Carrara marble veins
    for vx, vy in ((7, 18), (8, 19), (19, 18), (28, 18), (38, 19)):
        cv.px(vx, vy, S_LT)

    # Left Countertop (`x=6..21, y=14..18`): End-Grain Butcher Block, Prime Rib & Steel Cleaver!
    cv.rect(6, 16, 13, 18, W6)
    cv.hline(6, 13, 16, W7)
    cv.rect(7, 14, 11, 15, R5)     # marbled prime beef cut
    cv.px(8, 14, ROSE_LT)
    # Upright gleaming steel butcher's cleaver (`x=15..19, y=13..17`)
    cv.rect(15, 14, 18, 16, S_CREAM)
    cv.hline(15, 18, 14, S_WHITE)
    cv.hline(19, 20, 15, W4)       # oak cleaver handle

    # Right Countertop (`x=23..43, y=13..18`): Sparkling Crushed Ice Tray with Whole Fish & Salmon!
    cv.rect(23, 15, 43, 18, B5)
    for ix in range(24, 43, 2):
        cv.px(ix, 15, S_WHITE)
        cv.px(ix + 1, 17, S_WHITE)
    # Two gleaming silver sea bream (`x=25..31` & `x=32..38`, `y=14..16`) + coral salmon fillet (`x=39..42`)
    for fx in (25, 32):
        cv.hline(fx + 1, fx + 4, 14, TEAL_HI)
        cv.hline(fx, fx + 5, 15, S_WHITE)
        cv.hline(fx + 1, fx + 4, 16, S_MD)
        cv.px(fx + 1, 15, B0)      # fish eye
        cv.px(fx + 5, 14, S_LT)    # forked tail
    cv.rect(39, 15, 42, 17, TC_SPICE)
    cv.px(40, 15, ROSE_LT)         # salmon marbling

    # 4. Grounded Rusticated Ashlar Stone Counter Base (`x=3..44, y=21..30`) + Shadow
    cv.hline(3, 45, 30, SHD_WARM)
    for ry in range(21, 30):
        for rx in range(3, 45):
            if rx == 3:
                c = S_CREAM
            elif rx == 44:
                c = I2
            elif ry == 21:
                c = I3  # under-slab shadow groove
            elif ry == 29:
                c = I1
            elif ry == 25 or (rx + (ry // 4) * 5) % 9 == 0:
                c = S_SHD
            else:
                c = S_LT if rx < 24 else S_MD
            cv.px(rx, ry, c)

    return cv.to_image("c67_addon_marble_butcher_fish_counter_3x2")


def author_c67_parts() -> list[Path]:
    """Author and strictly validate all 6 `c67_*` signature market & food-craft parts."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    specs: list[tuple[str, Image.Image]] = [
        ("c67_win_croissant_patisserie_2w", _build_win_croissant_patisserie_2w()),
        ("c67_addon_spice_bazaar_canopy_3x2", _build_addon_spice_bazaar_canopy_3x2()),
        ("c67_chimney_copper_roaster_vent_2x2", _build_chimney_copper_roaster_vent_2x2()),
        ("c67_addon_fruit_cheese_stall_3x2", _build_addon_fruit_cheese_stall_3x2()),
        ("c67_addon_nightmarket_lantern_frieze_3x1", _build_addon_nightmarket_lantern_frieze_3x1()),
        ("c67_addon_marble_butcher_fish_counter_3x2", _build_addon_marble_butcher_fish_counter_3x2()),
    ]
    saved: list[Path] = []
    for name, im in specs:
        saved.append(save_verified_part(im, PARTS_DIR / f"{name}.png"))
    return saved


# =============================================================================
# PART B — STRUCTURAL & METADATA HELPERS (Enforcing >=24px 3/4 Flat Roofs!)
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
    """Stamp a stone/marble/terracotta/brick parapet flat-roof volume (`deck_rows >= 2`)."""
    assert w >= 3 and deck_rows >= 2, f"Flat roof needs w>=3 and deck_rows>=2, got {w}x{deck_rows}"
    x1 = x0 + w - 1
    y_south = y_north + deck_rows
    if parapet_style == "terracotta":
        n_mid, s_mid = "c13_parapet_terracotta_n", "c13_parapet_terracotta_s"
    elif parapet_style == "marble":
        n_mid, s_mid = "c19_parapet_marble_n", "c19_parapet_marble_s"
    elif parapet_style == "brick":
        n_mid, s_mid = "c25_brick_parapet_n", "c25_brick_parapet_s"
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


def _mansard_crown(
    x0: int,
    y_north: int,
    w: int,
    deck_rows: int,
    slab_variants: list[str],
    *,
    parapet_style: str = "marble",
    west_parapet: bool = True,
    east_parapet: bool = True,
) -> list[dict[str, Any]]:
    """Flat-topped copper/slate Mansard roof (`deck_rows >= 2` top deck + `2h` mansard skirt)."""
    stamps = _flat_parapet_deck(
        x0,
        y_north,
        w,
        deck_rows,
        slab_variants,
        parapet_style=parapet_style,
        west_parapet=west_parapet,
        east_parapet=east_parapet,
    )
    ey = y_north + deck_rows + 1
    for i in range(w):
        cx = x0 + i
        pid = "c24_mansard_eave_l" if i == 0 else ("c24_mansard_eave_r" if i == w - 1 else "c24_mansard_eave_m")
        stamps.append({"part": pid, "x": cx, "y": ey})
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


def _paved_court(x0: int, x1: int, y0: int, y1: int, *, sandstone: bool = False) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for cy in range(y0, y1 + 1):
        for cx in range(x0, x1 + 1):
            if sandstone:
                p = "c41_slab_sandstone_1x1" if (cx + cy) % 2 == 0 else "c11_slab_stone_a"
            else:
                p = "tc2_courtyard_floor_mA" if (cx + cy) % 2 == 0 else "tc2_courtyard_floor_mB"
            out.append({"part": p, "x": cx, "y": cy})
    return out


def _door_single(x: int, y: int) -> dict[str, Any]:
    return {
        "x": x,
        "y": y,
        "w": 1,
        "h": 2,
        "cavity": "cavity_single_1x2",
        "doorClosed": "door_oak_single_f0",
        "doorStrip": "door_oak_single_strip",
    }


def _door_double(x: int, y: int) -> dict[str, Any]:
    return {
        "x": x,
        "y": y,
        "w": 2,
        "h": 2,
        "cavity": "cavity_double_2x2",
        "doorClosed": "door_tavern_double_f0",
        "doorStrip": "door_tavern_double_strip",
    }


def _door_arch(x: int, y: int, *, cavity: str = "cavity_arch_2x2") -> dict[str, Any]:
    return {
        "x": x,
        "y": y,
        "w": 2,
        "h": 2,
        "cavity": cavity,
        "doorClosed": "door_arch_iron_f0",
        "doorStrip": "door_arch_iron_strip",
    }


def _mtags(cat: str, style: str, interiors: list[str], *extra: str) -> list[str]:
    for ik in interiors:
        assert ik in CANONICAL_INTERIORS, f"Non-canonical interior kind: {ik}"
    base = [
        *COMMON_MARKET_TAGS,
        f"cat:{cat}",
        f"style:{style}",
        *[f"interior:{ik}" for ik in interiors],
    ]
    return list(dict.fromkeys([*base, *extra]))


# =============================================================================
# PART C — ASSEMBLE EXACTLY 20 DISTINCT MARKET & FOOD-CRAFT BUILDINGS
# =============================================================================


def build_20_markets_and_foodhalls() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    stone_slabs = ["c11_slab_stone_a", "c11_slab_stone_b"]
    slate_slabs = ["c11_slab_slate_a", "c11_slab_slate_b"]
    copper_slabs = ["c12_roof_copper_flat_a", "c12_roof_copper_flat_b"]
    timber_slabs = ["c12_roof_timber_flat_a", "c12_roof_timber_flat_b"]
    plaster_slabs = ["c13_slab_plaster_a", "c13_slab_plaster_b"]
    moss_slabs = ["c13_slab_moss_a", "c13_slab_moss_b"]
    whitewash_slabs = ["c18_slab_whitewash_a", "c18_slab_whitewash_b"]
    flemish_slabs = ["c23_slab_flemish_brick_a", "c23_slab_flemish_brick_b"]
    sandstone_slabs = ["c41_slab_sandstone_1x1", "c11_slab_stone_a"]

    # =========================================================================
    # 01. `c67_hearth_oven_sourdough_bakery` — 화덕 사워도우 베이커리 (10x8, featured GIF)
    #     `021` Broad 6w Warm Plaster Front-Gable Bakehouse (`x=0..5`, baseline `y=7`)
    #     with golden croissant showcase + Recessed Right 4w Red-Brick Wood-Oven Annex
    #     (`x=6..9`, baseline `y=6` = 1 tile north!) with twin brick smokestacks & flour yard!
    # =========================================================================
    st_01: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 5, "y": 4},
        {"part": "bg_wall_slate1f_mA", "x": 5, "y": 5},
        # Recessed Right 4w Red-Brick Hearth-Oven Wing (`x=5..9` backing, visible `x=6..9`, baseline `y=6`)
        *_flat_parapet_deck(5, 1, 5, 2, flemish_slabs, parapet_style="brick", west_parapet=False, east_parapet=True),
        {"part": "c04_chimney_smokestack_2x2", "x": 7, "y": 0},
        {
            "macro": "band_span", "x": 5, "y": 4, "w": 5,
            "left": "bg_band_m", "mids": ["bg_band_m"], "right": "bg_band_r",
        },
        {
            "macro": "wall_span", "x": 5, "y": 5, "w": 5,
            "left": "tc2_wall_brick1f_mA",
            "mids": ["tc2_wall_brick1f_mB", "tc2_wall_brick1f_mA"],
            "right": "tc2_wall_brick1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 3},
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 5},
        {"part": "c03_win_warm_hearth_2w", "x": 7, "y": 5},
        {"part": "addon_lantern_lit", "x": 9, "y": 5},
        *_paved_court(6, 9, 7, 7),
        {"part": "c04_addon_grain_sacks_2x1", "x": 6, "y": 7},
        {"part": "c01_addon_firewood_2x1", "x": 8, "y": 7},

        # Forward Left 6w Broad Front-Gable Sourdough Bakery (`x=0..5, y=0..7`, baseline `y=7`)
        {"part": "ci_crown_weathervane_2x2", "x": 2, "y": 0},
        {"part": "ci_gable_valley_6w", "x": 0, "y": 0},
        {"part": "ci_gable_front_6w", "x": 0, "y": 1},
        {
            "macro": "wall_span", "x": 0, "y": 4, "w": 6,
            "left": "ci_wall_plaster2f_l",
            "mids": ["ci_wall_plaster2f_mA", "ci_wall_plaster2f_mB"],
            "right": "ci_wall_plaster2f_r",
        },
        {"part": "ci_win_green_flowerbox_2w", "x": 1, "y": 4},
        {"part": "ci_win_green_shutter_2w", "x": 3, "y": 4},
        {
            "macro": "wall_span", "x": 0, "y": 6, "w": 6,
            "left": "ci_wall_plaster1f_l",
            "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"],
            "right": "ci_wall_plaster1f_r",
        },
        {"part": "c29_sign_pretzel_1x1", "x": 0, "y": 6},
        {"part": "c67_win_croissant_patisserie_2w", "x": 1, "y": 6},
        {"part": "cavity_double_2x2", "x": 3, "y": 6},
        {"part": "c02_sign_bakery_1x1", "x": 5, "y": 6},
    ]
    buildings.append({
        "id": "c67_hearth_oven_sourdough_bakery",
        "name": "화덕 사워도우 베이커리",
        "enName": "Hearth-Oven Sourdough Bakery",
        "description": "풍향계 달린 넓은 크림색 앞박공 본채의 황금 크루아상·프레첼 진열창 옆으로, 1칸 뒤편 적벽돌 장작 화덕실과 밀가루 포대·화목 마당이 이어지는 사워도우 베이커리.",
        "cat": "town",
        "interior": ["bakery", "shop"],
        "tags": _mtags(
            "town", "halftimber", ["bakery", "shop"],
            "빵집", "베이커리", "화덕베이커리", "사워도우", "크루아상", "제빵소", "프레첼",
            "bakery", "sourdough-bakery", "hearth-oven", "bakehouse", "bread-shop", "croissant",
        ),
        "width": 10,
        "height": 8,
        "stamps": st_01,
        "doorEvents": [_door_double(3, 6)],
    })

    # =========================================================================
    # 02. `c67_copper_drum_coffee_roastery` — 동드럼 커피 로스터리 (10x9)
    #     `026` Stepped Industrial Brick & Burnished-Copper Roastery:
    #     Recessed Left HIGHER 4w 2F Roaster Drum House (`x=0..3, y=0..7`, baseline `y=7`)
    #     crowned by `c67_chimney_copper_roaster_vent_2x2` + Forward Right 6w Copper-Clerestory
    #     Espresso & Bean Tasting Bar (`x=4..9, y=2..8`, baseline `y=8`)!
    # =========================================================================
    st_02: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 4},
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 6},
        # Recessed Left 4w Tall 2F Brick Roaster Drum House (`x=0..4` backing, visible `x=0..3`, baseline `y=7`)
        *_flat_parapet_deck(0, 1, 5, 2, copper_slabs, parapet_style="brick", west_parapet=True, east_parapet=False),
        {"part": "c67_chimney_copper_roaster_vent_2x2", "x": 1, "y": 0},
        {
            "macro": "wall_span", "x": 0, "y": 4, "w": 5,
            "left": "bg_wall_brick2f_l",
            "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
            "right": "bg_wall_brick2f_mA",
        },
        {"part": "bg_win_arch_lit_2w", "x": 1, "y": 4},
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 4},
        {
            "macro": "wall_span", "x": 0, "y": 6, "w": 5,
            "left": "bg_wall_slate1f_l",
            "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
            "right": "bg_wall_slate1f_mA",
        },
        {"part": "c25_win_spice_shutter_2w", "x": 1, "y": 6},
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 5},
        *_paved_court(0, 3, 8, 8, sandstone=True),
        {"part": "c46_addon_bistro_umbrella_2x2", "x": 0, "y": 7},
        {"part": "c04_addon_grain_sacks_2x1", "x": 2, "y": 8},

        # Forward Right 6w Copper-Clerestory Espresso & Pour-Over Salon (`x=4..9, y=2..8`, baseline `y=8`)
        *_flat_parapet_deck(4, 3, 6, 2, copper_slabs, parapet_style="brick"),
        {"part": "c50_crown_copper_clerestory_4x2", "x": 5, "y": 2},
        {
            "macro": "band_span", "x": 4, "y": 6, "w": 6,
            "left": "bg_band_l", "mids": ["bg_band_m"], "right": "bg_band_r",
        },
        {"part": "c14_addon_striped_awning_3x1", "x": 6, "y": 6},
        {
            "macro": "wall_span", "x": 4, "y": 7, "w": 6,
            "left": "bg_wall_slate1f_l",
            "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
            "right": "bg_wall_slate1f_r",
        },
        {"part": "c14_sign_coffee_1x1", "x": 4, "y": 7},
        {"part": "cavity_arch_2x2", "x": 5, "y": 7},
        {"part": "tc_win_casement_lit_2w", "x": 7, "y": 7},
        {"part": "c39_addon_lamp_bracket_1x2", "x": 9, "y": 7},
    ]
    buildings.append({
        "id": "c67_copper_drum_coffee_roastery",
        "name": "동드럼 커피 로스터리",
        "enName": "Copper-Drum Coffee Roastery",
        "description": "구리 사이클론 배기 연통이 솟은 2층 적벽돌 원두 배전실과 생두 마대·야외 파라솔 마당 옆으로, 동판 클레어스토리 채광창 아래 에스프레소 테이스팅 바가 전진 배치된 커피 로스터리.",
        "cat": "town",
        "interior": ["shop", "workshop"],
        "tags": _mtags(
            "town", "violetslate", ["shop", "workshop"],
            "커피로스터리", "로스터리", "커피숍", "원두가게", "에스프레소바", "카페", "배전소",
            "coffee-roastery", "roastery", "espresso-bar", "coffee-house", "coffee-beans",
        ),
        "width": 10,
        "height": 9,
        "stamps": st_02,
        "doorEvents": [_door_arch(5, 7)],
    })

    # =========================================================================
    # 03. `c67_gilded_viennese_patisserie_salon` — 빈풍 금장 파티세리 살롱 (9x9)
    #     Parisian/Viennese Beaux-Arts Copper-Mansard & White-Marble Cake Salon:
    #     Forward Left 6w Mansard Salon (`x=0..5`, baseline `y=8`) + Recessed Right 3w
    #     Marble Tea Parlor Wing (`x=6..8`, baseline `y=7`)!
    # =========================================================================
    st_03: list[dict[str, Any]] = [
        {"part": "rm_wall_rustic1f_mA", "x": 5, "y": 4},
        {"part": "rm_wall_rustic1f_mA", "x": 5, "y": 6},
        # Recessed Right 3w Marble Tea Conservatory Wing (`x=5..8` backing, visible `x=6..8`, baseline `y=7`)
        *_flat_parapet_deck(5, 2, 4, 2, copper_slabs, parapet_style="marble", west_parapet=False, east_parapet=True),
        {"part": "c24_iron_cresting_2x1", "x": 6, "y": 2},
        *_slate_eave_span(5, 5, 4, right_cap=True),
        {
            "macro": "wall_span", "x": 5, "y": 6, "w": 4,
            "left": "rm_wall_marble2f_mA",
            "mids": ["rm_wall_marble2f_mB", "rm_wall_marble2f_mA"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 6},
        {"part": "rm_win_juliette_lit_2w", "x": 6, "y": 6},
        {"part": "c15_sign_teacup_1x1", "x": 8, "y": 6},
        *_paved_court(6, 8, 8, 8, sandstone=True),
        {"part": "c08_addon_topiary_urn_1x2", "x": 8, "y": 7},
        {"part": "c58_addon_rose_balustrade_2x1", "x": 6, "y": 8},

        # Forward Left 6w Copper-Mansard & Marble Patisserie Salon (`x=0..5, y=0..8`, baseline `y=8`)
        *_mansard_crown(0, 0, 6, 2, copper_slabs, parapet_style="marble"),
        {"part": "c24_iron_cresting_2x1", "x": 2, "y": 0},
        {"part": "c51_dormer_copper_bullseye_2x2", "x": 1, "y": 3},
        {"part": "c51_dormer_copper_bullseye_2x2", "x": 3, "y": 3},
        {
            "macro": "wall_span", "x": 0, "y": 5, "w": 6,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "c58_win_gilded_ballroom_2w", "x": 1, "y": 5},
        {"part": "c58_win_gilded_ballroom_2w", "x": 3, "y": 5},
        {"part": "c51_sign_gilded_brasserie_2x1", "x": 1, "y": 6},
        {"part": "c15_addon_bistro_awning_2x1", "x": 3, "y": 6},
        {
            "macro": "wall_span", "x": 0, "y": 7, "w": 6,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "ci_addon_twin_lamp_1w", "x": 0, "y": 7},
        {"part": "c67_win_croissant_patisserie_2w", "x": 1, "y": 7},
        {"part": "cavity_arch_2x2", "x": 3, "y": 7},
        {"part": "c39_addon_lamp_bracket_1x2", "x": 5, "y": 7},
    ]
    buildings.append({
        "id": "c67_gilded_viennese_patisserie_salon",
        "name": "빈풍 금장 파티세리 살롱",
        "enName": "Gilded Viennese Patisserie Salon",
        "description": "동판 망사르드 지붕의 원형 도머와 금장 발코니·2단 딸기 케이크 진열창이 우아한 백대리석 본관 옆으로, 장미 난간 다실 별채가 어우러진 빈풍 고급 디저트 살롱.",
        "cat": "town",
        "interior": ["bakery", "shop"],
        "tags": _mtags(
            "town", "violetslate", ["bakery", "shop"],
            "파티세리", "케이크점", "디저트살롱", "제과점", "빈풍카페", "양과자점",
            "patisserie", "cake-salon", "viennese-cafe", "pastry-shop", "dessert-boutique",
        ),
        "width": 9,
        "height": 9,
        "stamps": st_03,
        "doorEvents": [_door_arch(3, 7)],
    })

    # =========================================================================
    # 04. `c67_aged_cheese_cave_creamery` — 동굴 숙성 치즈·크리머리 (10x8)
    #     Forward Left 5w Alpine Steep-Timber-Gable Creamery (`x=0..4`, baseline `y=7`) +
    #     Recessed Right 5w Heavy Moss-Turf Stone Aging Cave (`x=5..9`, baseline `y=6`)!
    # =========================================================================
    st_04: list[dict[str, Any]] = [
        {"part": "mc_wall_field1f_mA", "x": 4, "y": 4},
        {"part": "mc_wall_field1f_mA", "x": 4, "y": 5},
        # Recessed Right 5w Moss-Turf Stone Cheese-Aging Cave (`x=4..9` backing, visible `x=5..9`, baseline `y=6`)
        *_flat_parapet_deck(4, 2, 6, 2, moss_slabs, west_parapet=False, east_parapet=True),
        {"part": "c11_roof_hatch_1x1", "x": 6, "y": 3},
        {"part": "c13_roof_water_tank_1x2", "x": 8, "y": 1},
        {
            "macro": "wall_span", "x": 4, "y": 5, "w": 6,
            "left": "mc_wall_field1f_mA",
            "mids": ["mc_wall_field1f_mB", "mc_wall_field1f_mA"],
            "right": "mc_wall_field1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 3},
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 5},
        {"part": "mc_win_cellar_grate_1w", "x": 6, "y": 5},
        {"part": "mc_win_cellar_grate_1w", "x": 8, "y": 5},
        *_paved_court(5, 9, 7, 7),
        {"part": "c29_addon_cheese_rack_2x1", "x": 5, "y": 7},
        {"part": "c18_addon_salt_barrels_2x1", "x": 7, "y": 7},

        # Forward Left 5w Alpine Steep-Wood-Gable Creamery Shop (`x=0..4, y=0..7`, baseline `y=7`)
        {"part": "nr_gable_cap_wood_5w", "x": 0, "y": 0},
        {"part": "nr_gable_slope_wood_5w", "x": 0, "y": 2},
        {"part": "nr_gable_front_wood_5w", "x": 0, "y": 3},
        {"part": "c54_crown_cuckoo_pediment_2x2", "x": 1, "y": 3},
        {
            "macro": "band_span", "x": 0, "y": 5, "w": 5,
            "left": "nr_band_oak_l", "mids": ["nr_band_oak_m"], "right": "nr_band_oak_r",
        },
        {"part": "c31_balcony_carved_2x1", "x": 1, "y": 5},
        {
            "macro": "wall_span", "x": 0, "y": 6, "w": 5,
            "left": "nr_wall_stone1f_l",
            "mids": ["nr_wall_stone1f_mA", "nr_wall_stone1f_mB"],
            "right": "nr_wall_stone1f_r",
        },
        {"part": "c54_sign_cowbell_1x1", "x": 0, "y": 6},
        {"part": "cavity_single_1x2", "x": 1, "y": 6},
        {"part": "tc_win_casement_lit_2w", "x": 2, "y": 6},
        {"part": "addon_lantern_lit", "x": 4, "y": 6},
    ]
    buildings.append({
        "id": "c67_aged_cheese_cave_creamery",
        "name": "동굴 숙성 치즈·크리머리",
        "enName": "Aged-Cheese Cave & Creamery",
        "description": "카우벨 간판을 단 알프스풍 목조 박공 유제품 매장 옆으로, 서늘한 이끼 지붕과 철창 환기구를 갖춘 석조 치즈 숙성굴과 치즈 휠 건조대·염장 통이 놓인 크리머리.",
        "cat": "town",
        "interior": ["shop", "storeroom"],
        "tags": _mtags(
            "town", "log", ["shop", "storeroom"],
            "치즈가게", "치즈동굴", "크리머리", "유제품점", "숙성치즈", "버터", "낙농가게",
            "cheese-cave", "creamery", "fromagerie", "dairy-shop", "aged-cheese",
        ),
        "width": 10,
        "height": 8,
        "stamps": st_04,
        "doorEvents": [_door_single(1, 6)],
    })

    # =========================================================================
    # 05. `c67_aromatic_spice_tea_bazaar` — 향신료·명차 바자르 상회 (11x8)
    #     Recessed Left 5w Stucco Wing + Grounded `c67_addon_spice_bazaar_canopy_3x2`
    #     on Bazaar Forecourt (`x=0..4`, baseline `y=6`, court `y=7`) + Forward Right
    #     6w Terracotta-Dome & Majolica-Frieze Spice Pavilion (`x=5..10`, baseline `y=7`)!
    # =========================================================================
    st_05: list[dict[str, Any]] = [
        {"part": "c26_wall_stucco_m", "x": 5, "y": 3},
        {"part": "c26_wall_stucco_m", "x": 5, "y": 5},
        # Recessed Left 5w Sunlit Stucco Tea & Spice Storage Wing (`x=0..5` backing, visible `x=0..4`, baseline `y=6`)
        *_flat_parapet_deck(0, 1, 6, 2, plaster_slabs, parapet_style="terracotta", west_parapet=True, east_parapet=False),
        {"part": "c17_roof_herb_drying_2x1", "x": 1, "y": 2},
        *_terra_eave_span(0, 4, 6, right_cap=False),
        {
            "macro": "wall_span", "x": 0, "y": 5, "w": 6,
            "left": "c26_wall_stucco_l",
            "mids": ["c26_wall_stucco_m"],
            "right": "c26_wall_stucco_m",
        },
        {"part": "c53_addon_majolica_frieze_3x1", "x": 0, "y": 5},
        {"part": "ci_win_green_1w", "x": 3, "y": 5},
        {"part": "c12_ao_seam_left_1x3", "x": 4, "y": 4},
        # Paved Bazaar Forecourt (`x=0..4, y=7`) with Grounded 3x2 Spice-Sack Canopy Stall & Amphorae!
        *_paved_court(0, 4, 7, 7, sandstone=True),
        {"part": "c67_addon_spice_bazaar_canopy_3x2", "x": 0, "y": 6},
        {"part": "c26_addon_amphora_citrus_2x1", "x": 3, "y": 7},

        # Forward Right 6w Terracotta-Dome & Majolica-Tile Bazaar Hall (`x=5..10, y=0..7`, baseline `y=7`)
        *_flat_parapet_deck(5, 1, 6, 2, sandstone_slabs, parapet_style="terracotta"),
        {"part": "c26_roof_terracotta_dome_3x2", "x": 6, "y": 0},
        {
            "macro": "wall_span", "x": 5, "y": 4, "w": 6,
            "left": "c26_wall_stucco_l",
            "mids": ["c26_wall_stucco_m"],
            "right": "c26_wall_stucco_r",
        },
        {"part": "c53_addon_majolica_frieze_3x1", "x": 5, "y": 4},
        {"part": "c25_win_spice_shutter_2w", "x": 8, "y": 4},
        {
            "macro": "wall_span", "x": 5, "y": 6, "w": 6,
            "left": "c26_wall_stucco_l",
            "mids": ["c26_wall_stucco_m"],
            "right": "c26_wall_stucco_r",
        },
        {"part": "c14_sign_tea_spice_1x1", "x": 5, "y": 6},
        {"part": "c53_bougainvillea_portal_cavity_2x2", "x": 6, "y": 6},
        {"part": "c26_win_blue_shutter_2w", "x": 8, "y": 6},
        {"part": "addon_lantern_lit", "x": 10, "y": 6},
    ]
    buildings.append({
        "id": "c67_aromatic_spice_tea_bazaar",
        "name": "향신료·명차 바자르 상회",
        "enName": "Aromatic Spice & Tea Bazaar",
        "description": "테라코타 돔과 마졸리카 타일 프리즈·부겐빌레아 아치문이 화려한 본관 옆 마당에 강황·파프리카·찻잎 자루와 황동 저울이 걸린 줄무늬 향신료 바자르 좌판이 펼쳐진 상회.",
        "cat": "town",
        "interior": ["shop", "warehouse"],
        "tags": _mtags(
            "town", "halftimber", ["shop", "warehouse"],
            "향신료상점", "바자르", "찻집상회", "강황", "사프란", "동방상회", "잎차",
            "spice-bazaar", "tea-merchant", "spice-market", "bazaar", "saffron",
        ),
        "width": 11,
        "height": 8,
        "stamps": st_05,
        "doorEvents": [_door_arch(6, 6, cavity="c53_bougainvillea_portal_cavity_2x2")],
    })

    # =========================================================================
    # 06. `c67_smokehouse_artisan_charcuterie` — 훈제육·샤퀴테리 정육 공방 (10x9)
    #     Forward Left 6w Half-Timber & Stone Butcher Hall (`x=0..5`, baseline `y=8`) +
    #     Recessed Right 4w Red-Brick Oast/Smokehouse Kiln (`x=6..9`, baseline `y=7`)
    #     fronted by our `c67_addon_marble_butcher_fish_counter_3x2` at `x=6..8, y=7..8`!
    # =========================================================================
    st_06: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 5, "y": 4},
        {"part": "bg_wall_slate1f_mA", "x": 5, "y": 6},
        # Recessed Right 4w Brick Smokehouse Curing Kiln (`x=5..9` backing, visible `x=6..9`, baseline `y=7`)
        *_flat_parapet_deck(5, 3, 5, 2, flemish_slabs, parapet_style="brick", west_parapet=False, east_parapet=True),
        {"part": "c38_roof_oast_kiln_cowl_3x4", "x": 6, "y": 0},
        {
            "macro": "wall_span", "x": 5, "y": 6, "w": 5,
            "left": "bg_wall_brick2f_mA",
            "mids": ["bg_wall_brick2f_mB", "bg_wall_brick2f_mA"],
            "right": "bg_wall_brick2f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 6},
        {"part": "tw_win_arrow_slit_1w", "x": 9, "y": 6},
        *_paved_court(6, 9, 8, 8),
        {"part": "c67_addon_marble_butcher_fish_counter_3x2", "x": 6, "y": 7},
        {"part": "c03_addon_menu_board_1x1", "x": 9, "y": 8},

        # Forward Left 6w Terracotta-Hip Half-Timber Charcuterie Shop (`x=0..5, y=1..8`, baseline `y=8`)
        {"part": "tc_addon_chimney_pair", "x": 1, "y": 0},
        {
            "macro": "ridge_span", "x": 0, "y": 1, "w": 6,
            "left": "tc_roof_hip_l",
            "mids": ["tc_roof_hip_mA", "tc_roof_hip_mB"],
            "right": "tc_roof_hip_r",
        },
        {
            "macro": "wall_span", "x": 0, "y": 4, "w": 6,
            "left": "tc_wall_timber2f_l",
            "mids": ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB"],
            "right": "tc_wall_timber2f_r",
        },
        {"part": "tc_win_shutter_louver_2w", "x": 1, "y": 4},
        {"part": "tc_win_twin_post_lit_2w", "x": 3, "y": 4},
        {
            "macro": "band_span", "x": 0, "y": 6, "w": 6,
            "left": "tc_band_oak_l", "mids": ["tc_band_oak_m"], "right": "tc_band_oak_r",
        },
        {"part": "c14_addon_striped_awning_3x1", "x": 1, "y": 6},
        {
            "macro": "wall_span", "x": 0, "y": 7, "w": 6,
            "left": "tc_wall_stone1f_l",
            "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"],
            "right": "tc_wall_stone1f_r",
        },
        {"part": "c29_sign_butcher_cleaver_1x1", "x": 0, "y": 7},
        {"part": "tc_win_leaded_tavern_2w", "x": 1, "y": 7},
        {"part": "cavity_double_2x2", "x": 3, "y": 7},
        {"part": "c46_sign_roast_hearth_1x1", "x": 5, "y": 7},
    ]
    buildings.append({
        "id": "c67_smokehouse_artisan_charcuterie",
        "name": "훈제육·샤퀴테리 정육 공방",
        "enName": "Smokehouse & Artisan Charcuterie",
        "description": "식칼 간판과 반목조 기와 본채 옆으로 회전 풍향 고깔이 솟은 적벽돌 참나무 훈제 가마와 백대리석 정육·소시지 매대가 어우러진 샤퀴테리 정육 공방.",
        "cat": "town",
        "interior": ["shop", "workshop"],
        "tags": _mtags(
            "town", "halftimber", ["shop", "workshop"],
            "정육점", "훈제공방", "샤퀴테리", "소시지가게", "하몽", "육가공", "식육점",
            "butcher", "smokehouse", "charcuterie", "meat-market", "sausage-maker",
        ),
        "width": 10,
        "height": 9,
        "stamps": st_06,
        "doorEvents": [_door_double(3, 7)],
    })

    # =========================================================================
    # 07. `c67_pierside_ice_fishmonger_hall` — 부두 얼음 어시장·수산홀 (11x8, harbour!)
    #     Forward Left 7w Weathered-Timber Hipped Fishmonger Hall (`x=0..6`, baseline `y=7`)
    #     with open arcade & maritime awning + Recessed Right 4w Whitewash Ice-House
    #     (`x=7..10`, baseline `y=6`) fronted by `c48_addon_fish_ice_stall_3x2`!
    # =========================================================================
    st_07: list[dict[str, Any]] = [
        {"part": "wt_wall_cobble1f_mA", "x": 6, "y": 4},
        {"part": "wt_wall_cobble1f_mA", "x": 6, "y": 5},
        # Recessed Right 4w Whitewash Harbour Ice-Storage Annex (`x=6..10` backing, visible `x=7..10`, baseline `y=6`)
        *_flat_parapet_deck(6, 0, 5, 2, whitewash_slabs, west_parapet=False, east_parapet=True),
        {"part": "c12_roof_cargo_hoist_2x2", "x": 8, "y": 0},
        {
            "macro": "wall_span", "x": 6, "y": 3, "w": 5,
            "left": "wt_wall_clap2f_mA",
            "mids": ["wt_wall_clap2f_mB", "wt_wall_clap2f_mA"],
            "right": "wt_wall_clap2f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 3},
        {"part": "c06_win_porthole_1w", "x": 8, "y": 3},
        {"part": "c06_win_porthole_1w", "x": 9, "y": 3},
        {
            "macro": "wall_span", "x": 6, "y": 5, "w": 5,
            "left": "mc_wall_field1f_mA",
            "mids": ["mc_wall_field1f_mB", "mc_wall_field1f_mA"],
            "right": "mc_wall_field1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 5},
        {"part": "c06_sign_anchor_1x1", "x": 10, "y": 5},
        # Seawall Granite Pier Apron (`x=7..10, y=7`) with Crushed-Ice Fish Stall & Buoy!
        *[{"part": "c35_slab_seawall_granite_a", "x": cx, "y": 7} for cx in range(7, 11)],
        {"part": "c48_addon_fish_ice_stall_3x2", "x": 7, "y": 6},
        {"part": "c18_addon_buoy_ropes_1x2", "x": 10, "y": 6},

        # Forward Left 7w Weathered-Timber Hipped Fishmonger Hall (`x=0..6, y=0..7`, baseline `y=7`)
        {"part": "c35_cupola_fog_bell_2x2", "x": 2, "y": 0},
        {
            "macro": "ridge_span", "x": 0, "y": 1, "w": 7,
            "left": "wt_roof_l",
            "mids": ["wt_roof_mA", "wt_roof_mB"],
            "right": "wt_roof_r",
        },
        {
            "macro": "wall_span", "x": 0, "y": 4, "w": 7,
            "left": "wt_wall_clap2f_l",
            "mids": ["wt_wall_clap2f_mA", "wt_wall_clap2f_mB"],
            "right": "wt_wall_clap2f_r",
        },
        {"part": "wt_win_net_shutter_2w", "x": 1, "y": 4},
        {"part": "wt_win_timber_lit_2w", "x": 4, "y": 4},
        {
            "macro": "band_span", "x": 0, "y": 5, "w": 7,
            "left": "wt_band_l", "mids": ["wt_band_m"], "right": "wt_band_r",
        },
        {"part": "c06_addon_market_awning_4x1", "x": 0, "y": 5},
        {
            "macro": "wall_span", "x": 0, "y": 6, "w": 7,
            "left": "wt_wall_cobble1f_l",
            "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
            "right": "wt_wall_cobble1f_r",
        },
        {"part": "tc_arcade_market_bayA", "x": 0, "y": 6},
        {"part": "cavity_double_2x2", "x": 4, "y": 6},
        {"part": "c06_sign_fish_1x1", "x": 6, "y": 6},
    ]
    buildings.append({
        "id": "c67_pierside_ice_fishmonger_hall",
        "name": "부두 얼음 어시장·수산홀",
        "enName": "Pier-Side Ice Fishmonger Hall",
        "description": "무종 큐폴라와 푸른 부두 차양 아래 개방형 활어 경매 아케이드가 열리고, 우측 석빙고 도르래 창고 앞 화강암 부두에 얼음 생선 매대가 늘어선 수산 시장홀.",
        "cat": "harbour",
        "interior": ["shop", "warehouse"],
        "tags": _mtags(
            "harbour", "harbourstone", ["shop", "warehouse"],
            "어시장", "수산시장", "생선가게", "어판장", "부두시장", "수산물홀", "석빙고",
            "fishmonger", "fish-market", "seafood-hall", "harbour-market", "ice-house",
        ),
        "width": 11,
        "height": 8,
        "stamps": st_07,
        "doorEvents": [_door_double(4, 6)],
    })

    # =========================================================================
    # 08. `c67_honey_jam_mead_apiary_shop` — 꿀·과일잼·미드 양봉 상점 (9x7)
    #     Forward Left 5w Golden-Straw Thatch-Gable Cottage Shop (`x=0..4`, baseline `y=6`)
    #     + Recessed Right 4w Moss-Deck Mead & Jam Kitchen (`x=5..8`, baseline `y=5`)
    #     with straw skep beehives & nectar flowers on the sunny south garden (`y=6`)!
    # =========================================================================
    st_08: list[dict[str, Any]] = [
        {"part": "tg_wall_farm1f_mA", "x": 4, "y": 4},
        # Recessed Right 4w Moss-Deck Mead & Jam Boiling Room (`x=4..8` backing, visible `x=5..8`, baseline `y=5`)
        *_flat_parapet_deck(4, 1, 5, 2, moss_slabs, parapet_style="terracotta", west_parapet=False, east_parapet=True),
        {"part": "c14_roof_green_skylight_2x2", "x": 6, "y": 1},
        {
            "macro": "wall_span", "x": 4, "y": 4, "w": 5,
            "left": "tg_wall_farm1f_mA",
            "mids": ["tg_wall_farm1f_mB", "tg_wall_farm1f_mA"],
            "right": "tg_wall_farm1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 4},
        {"part": "tg_win_cottage_shutter_2w", "x": 6, "y": 4},
        {"part": "addon_lantern_lit", "x": 8, "y": 4},
        *_paved_court(5, 8, 6, 6),
        {"part": "c29_addon_beehives_2x1", "x": 5, "y": 6},
        {"part": "c01_addon_flowerbed_2x1", "x": 7, "y": 6},

        # Forward Left 5w Golden-Straw Thatch-Gable Apiary Shop (`x=0..4, y=0..6`, baseline `y=6`)
        {"part": "c01_gable_thatch_5w", "x": 0, "y": 0},
        {"part": "c43_chimney_rustic_log_1x2", "x": 4, "y": 0},
        {"part": "c01_win_round_attic_1w", "x": 2, "y": 2},
        {
            "macro": "band_span", "x": 0, "y": 4, "w": 5,
            "left": "tc_band_oak_l", "mids": ["tc_band_oak_m"], "right": "tc_band_oak_r",
        },
        {
            "macro": "wall_span", "x": 0, "y": 5, "w": 5,
            "left": "tg_wall_farm1f_l",
            "mids": ["tg_wall_farm1f_mA", "tg_wall_farm1f_mB"],
            "right": "tg_wall_farm1f_r",
        },
        {"part": "c29_sign_honey_bee_1x1", "x": 0, "y": 5},
        {"part": "c01_win_curtain_cottage_2w", "x": 1, "y": 5},
        {"part": "cavity_single_1x2", "x": 3, "y": 5},
        {"part": "c01_sign_home_wreath_1x1", "x": 4, "y": 5},
    ]
    buildings.append({
        "id": "c67_honey_jam_mead_apiary_shop",
        "name": "꿀·과일잼·미드 양봉 상점",
        "enName": "Honey, Jam & Mead Apiary Shop",
        "description": "꿀벌 간판이 달린 황금 초가 박공 본채 옆으로 녹색 채광창이 놓인 과일잼·벌꿀술(미드) 숙성실과 짚단 벌통·밀원 꽃밭이 어우러진 양봉 상점.",
        "cat": "town",
        "interior": ["shop", "brewery"],
        "tags": _mtags(
            "town", "log", ["shop", "brewery"],
            "꿀가게", "양봉장", "과일잼", "벌꿀술", "미드양조장", "벌집", "자연식품",
            "apiary", "honey-shop", "jam-shop", "meadery", "beehive", "preserves",
        ),
        "width": 9,
        "height": 7,
        "stamps": st_08,
        "doorEvents": [_door_single(3, 5)],
    })

    # =========================================================================
    # 09. `c67_warm_apple_pie_tart_takeaway` — 따끈한 애플파이·타르트 포장점 (7x8, medium!)
    #     Compact 7x8 Cozy Corner Pie Takeaway: Forward Left 4w Terracotta Steep-Gable
    #     Pie Window (`x=0..3`, baseline `y=7`) + Recessed Right 3w Brick Pie-Oven Nook
    #     (`x=4..6`, baseline `y=6`) with outdoor apple-cider press & red apple baskets!
    # =========================================================================
    st_09: list[dict[str, Any]] = [
        {"part": "ci_wall_plaster1f_mA", "x": 3, "y": 5},
        # Recessed Right 3w Warm Hearth Pie-Oven Nook (`x=3..6` backing, visible `x=4..6`, baseline `y=6`)
        *_flat_parapet_deck(3, 2, 4, 2, plaster_slabs, parapet_style="terracotta", west_parapet=False, east_parapet=True),
        {"part": "c01_chimney_brick_cottage_1x2", "x": 5, "y": 1},
        {
            "macro": "wall_span", "x": 3, "y": 5, "w": 4,
            "left": "ci_wall_plaster1f_mA",
            "mids": ["ci_wall_plaster1f_mB", "ci_wall_plaster1f_mA"],
            "right": "ci_wall_plaster1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 5},
        {"part": "tc_win_amber_lit", "x": 5, "y": 5},
        {"part": "addon_lantern_lit", "x": 6, "y": 5},
        *_paved_court(4, 6, 7, 7),
        {"part": "c29_addon_cider_press_2x1", "x": 4, "y": 7},
        {"part": "c03_addon_menu_board_1x1", "x": 6, "y": 7},

        # Forward Left 4w Steep Terracotta-Gable Tart & Pie Counter (`x=0..3, y=0..7`, baseline `y=7`)
        {"part": "nr_gable_cap_terra_4w", "x": 0, "y": 0},
        {"part": "nr_gable_front_terra_4w", "x": 0, "y": 2},
        {
            "macro": "band_span", "x": 0, "y": 5, "w": 4,
            "left": "nr_band_oak_l", "mids": ["nr_band_oak_m"], "right": "nr_band_oak_r",
        },
        {"part": "c15_addon_bistro_awning_2x1", "x": 0, "y": 5},
        {
            "macro": "wall_span", "x": 0, "y": 6, "w": 4,
            "left": "ci_wall_plaster1f_l",
            "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"],
            "right": "ci_wall_plaster1f_r",
        },
        {"part": "c02_sign_bakery_1x1", "x": 0, "y": 6},
        {"part": "cavity_single_1x2", "x": 1, "y": 6},
        {"part": "c67_win_croissant_patisserie_2w", "x": 2, "y": 6},
    ]
    buildings.append({
        "id": "c67_warm_apple_pie_tart_takeaway",
        "name": "따끈한 애플파이·타르트 포장점",
        "enName": "Warm Apple-Pie & Tart Takeaway",
        "description": "주황 기와 급경사 앞박공 아래 타르트·크루아상 테이크아웃 진열창을 열고, 뒤편 벽돌 화덕 굴뚝 옆 마당에 붉은 사과 바구니와 압착기를 둔 아담한 파이 포장 전문점.",
        "cat": "town",
        "interior": ["bakery", "shop"],
        "tags": _mtags(
            "town", "halftimber", ["bakery", "shop"],
            "애플파이", "타르트점", "파이포장", "디저트가게", "테이크아웃", "소형빵집",
            "apple-pie", "tart-shop", "pie-takeaway", "pastry-kiosk", "bakery",
        ),
        "width": 7,
        "height": 8,
        "stamps": st_09,
        "doorEvents": [_door_single(1, 6)],
    })

    # =========================================================================
    # 10. `c67_lantern_night_market_food_hall` — 등불 야시장 먹자골목 회관 (11x8)
    #     `038` Asymmetric Open-Arcade Night-Market Food Hall:
    #     Forward Left 7w Dark-Slate Hipped 2F Pavilion (`x=0..6`, baseline `y=7`) draped
    #     with `c67_addon_nightmarket_lantern_frieze_3x1` x2 + open skewer/noodle arcade +
    #     Recessed Right 4w Steaming Wok & Broth Kitchen (`x=7..10`, baseline `y=6`)!
    # =========================================================================
    st_10: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 6, "y": 4},
        {"part": "bg_wall_slate1f_mA", "x": 6, "y": 5},
        # Recessed Right 4w Steaming Broth & Wok Hearth Wing (`x=6..10` backing, visible `x=7..10`, baseline `y=6`)
        *_flat_parapet_deck(6, 1, 5, 2, timber_slabs, west_parapet=False, east_parapet=True),
        {"part": "c15_roof_steam_vent_1x2", "x": 7, "y": 0},
        {"part": "c67_chimney_copper_roaster_vent_2x2", "x": 8, "y": 0},
        {
            "macro": "band_span", "x": 6, "y": 4, "w": 5,
            "left": "tc_band_oak_m", "mids": ["tc_band_oak_m"], "right": "tc_band_oak_r",
        },
        {"part": "c67_addon_nightmarket_lantern_frieze_3x1", "x": 7, "y": 4},
        {
            "macro": "wall_span", "x": 6, "y": 5, "w": 5,
            "left": "tc_wall_stone1f_mA",
            "mids": ["tc_wall_stone1f_mB", "tc_wall_stone1f_mA"],
            "right": "tc_wall_stone1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 3},
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 5},
        {"part": "c03_win_warm_hearth_2w", "x": 8, "y": 5},
        {"part": "addon_lantern_lit", "x": 10, "y": 5},
        *_paved_court(7, 10, 7, 7),
        {"part": "c03_addon_tavern_table_2x1", "x": 7, "y": 7},
        {"part": "c46_addon_lantern_arch_2x2", "x": 9, "y": 6},

        # Forward Left 7w Dark-Slate Hipped 2F Night-Market Hall (`x=0..6, y=0..7`, baseline `y=7`)
        {"part": "c12_roof_lantern_cupola_2x2", "x": 2, "y": 0},
        {
            "macro": "ridge_span", "x": 0, "y": 1, "w": 7,
            "left": "sl_roof_hip_l",
            "mids": ["sl_roof_hip_mA", "sl_roof_hip_mB"],
            "right": "sl_roof_hip_r",
        },
        {
            "macro": "wall_span", "x": 0, "y": 4, "w": 7,
            "left": "tc_wall_timber2f_l",
            "mids": ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB"],
            "right": "tc_wall_timber2f_r",
        },
        {"part": "tc_win_leaded_tavern_2w", "x": 1, "y": 4},
        {"part": "tc_win_twin_post_lit_2w", "x": 4, "y": 4},
        {
            "macro": "band_span", "x": 0, "y": 5, "w": 7,
            "left": "tc_band_oak_l", "mids": ["tc_band_oak_m"], "right": "tc_band_oak_r",
        },
        {"part": "c67_addon_nightmarket_lantern_frieze_3x1", "x": 0, "y": 5},
        {"part": "c67_addon_nightmarket_lantern_frieze_3x1", "x": 3, "y": 5},
        {
            "macro": "wall_span", "x": 0, "y": 6, "w": 7,
            "left": "tc_wall_stone1f_l",
            "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"],
            "right": "tc_wall_stone1f_r",
        },
        {"part": "tc_arcade_market_bayA", "x": 0, "y": 6},
        {"part": "cavity_double_2x2", "x": 4, "y": 6},
        {"part": "c29_sign_soup_pot_1x1", "x": 6, "y": 6},
    ]
    buildings.append({
        "id": "c67_lantern_night_market_food_hall",
        "name": "등불 야시장 먹자골목 회관",
        "enName": "Lantern Night-Market Food Hall",
        "description": "홍등·황등 종이초롱과 노렌 휘장이 처마마다 매달린 2층 청석 기와 야시장 본관 아래 개방형 철판·국수 카운터와 야외 등불 아치 식탁이 북적이는 야시장 푸드홀.",
        "cat": "town",
        "interior": ["tavern", "shop"],
        "tags": _mtags(
            "town", "halftimber", ["tavern", "shop"],
            "야시장", "푸드홀", "먹자골목", "등불시장", "야식당", "포장마차홀", "노렌",
            "night-market", "lantern-market", "food-court", "street-food-hall", "tavern",
        ),
        "width": 11,
        "height": 8,
        "stamps": st_10,
        "doorEvents": [_door_double(4, 6)],
    })

    # =========================================================================
    # 11. `c67_chocolatier_confectionery_boutique` — 수제 쇼콜라티에·사탕 부티크 (8x8, medium!)
    #     Reverse-L Dutch Bell-Gable Cocoa Boutique (`x=4..7`, baseline `y=7`) +
    #     Recessed Left 4w Copper-Kettle Tempering Atelier (`x=0..3`, baseline `y=6`)!
    # =========================================================================
    st_11: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 4},
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 5},
        # Recessed Left 4w Copper-Flat Tempering & Bonbon Atelier (`x=0..4` backing, visible `x=0..3`, baseline `y=6`)
        *_flat_parapet_deck(0, 2, 5, 2, copper_slabs, parapet_style="marble", west_parapet=True, east_parapet=False),
        {"part": "c67_chimney_copper_roaster_vent_2x2", "x": 1, "y": 1},
        {
            "macro": "wall_span", "x": 0, "y": 5, "w": 5,
            "left": "bg_wall_brick2f_l",
            "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
            "right": "bg_wall_brick2f_mA",
        },
        {"part": "c14_sign_coffee_1x1", "x": 0, "y": 5},
        {"part": "bg_win_merchant_1w", "x": 2, "y": 5},
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 4},
        *_paved_court(0, 3, 7, 7, sandstone=True),
        {"part": "c46_addon_bistro_umbrella_2x2", "x": 0, "y": 6},
        {"part": "c03_addon_menu_board_1x1", "x": 3, "y": 7},

        # Forward Right 4w Dutch Bell-Gable Chocolatier Boutique (`x=4..7, y=0..7`, baseline `y=7`)
        {"part": "bg_roof_l", "x": 4, "y": 0},
        {"part": "bg_roof_r", "x": 6, "y": 0},
        {"part": "c25_dutch_bell_gable_4x3", "x": 4, "y": 0},
        {
            "macro": "wall_span", "x": 4, "y": 3, "w": 4,
            "left": "bg_wall_brick2f_l",
            "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
            "right": "bg_wall_brick2f_r",
        },
        {"part": "c25_win_dutch_cross_2w", "x": 5, "y": 3},
        {
            "macro": "band_span", "x": 4, "y": 5, "w": 4,
            "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r",
        },
        {"part": "c15_addon_bistro_awning_2x1", "x": 5, "y": 5},
        {
            "macro": "wall_span", "x": 4, "y": 6, "w": 4,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "c24_sign_brasserie_1x1", "x": 4, "y": 6},
        {"part": "cavity_single_1x2", "x": 5, "y": 6},
        {"part": "c67_win_croissant_patisserie_2w", "x": 6, "y": 6},
    ]
    buildings.append({
        "id": "c67_chocolatier_confectionery_boutique",
        "name": "수제 쇼콜라티에·사탕 부티크",
        "enName": "Chocolatier & Confectionery Boutique",
        "description": "우아한 네덜란드식 종박공과 쇼콜라·프랄린 쇼케이스를 갖춘 부티크 왼편으로, 구리 카카오 로스팅 연통이 솟은 수제 사탕·가나슈 공방과 노천 테이블이 놓인 과자점.",
        "cat": "town",
        "interior": ["bakery", "shop"],
        "tags": _mtags(
            "town", "violetslate", ["bakery", "shop"],
            "초콜릿가게", "쇼콜라티에", "사탕가게", "과자점", "봉봉", "캔디샵", "디저트",
            "chocolatier", "confectionery", "candy-shop", "bonbon", "sweet-shop",
        ),
        "width": 8,
        "height": 8,
        "stamps": st_11,
        "doorEvents": [_door_single(5, 6)],
    })

    # =========================================================================
    # 12. `c67_fresh_pasta_olive_oil_delicatessen` — 생면 파스타·올리브유 델리카트슨 (9x8)
    #     Forward Left 5w Sunlit Mediterranean Stucco & Terracotta-Hip Delicatessen
    #     (`x=0..4`, baseline `y=7`) + Recessed Right 4w Olive-Press & Herb-Drying Loggia
    #     (`x=5..8`, baseline `y=6`)!
    # =========================================================================
    st_12: list[dict[str, Any]] = [
        {"part": "c26_wall_stucco_m", "x": 4, "y": 4},
        {"part": "c26_wall_stucco_m", "x": 4, "y": 5},
        # Recessed Right 4w Sandstone Olive-Press & Cured-Ham Loggia (`x=4..8` backing, visible `x=5..8`, baseline `y=6`)
        *_flat_parapet_deck(4, 1, 5, 2, plaster_slabs, parapet_style="terracotta", west_parapet=False, east_parapet=True),
        {"part": "c17_roof_herb_drying_2x1", "x": 6, "y": 2},
        *_terra_eave_span(4, 4, 5, right_cap=True),
        {
            "macro": "wall_span", "x": 4, "y": 5, "w": 5,
            "left": "c26_wall_stucco_m",
            "mids": ["c26_wall_stucco_m"],
            "right": "c26_wall_stucco_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 3},
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 5},
        {"part": "c26_loggia_arch_2x2", "x": 6, "y": 5},
        *_paved_court(5, 8, 7, 7, sandstone=True),
        {"part": "c53_addon_olive_press_2x2", "x": 5, "y": 6},
        {"part": "c26_addon_amphora_citrus_2x1", "x": 7, "y": 7},

        # Forward Left 5w Terracotta-Hip Stucco Delicatessen (`x=0..4, y=0..7`, baseline `y=7`)
        {
            "macro": "ridge_span", "x": 0, "y": 0, "w": 5,
            "left": "tc_roof_hip_l",
            "mids": ["tc_roof_hip_mA"],
            "right": "tc_roof_hip_r",
        },
        {
            "macro": "wall_span", "x": 0, "y": 3, "w": 5,
            "left": "c26_wall_stucco_l",
            "mids": ["c26_wall_stucco_m"],
            "right": "c26_wall_stucco_r",
        },
        {"part": "c26_win_blue_shutter_2w", "x": 1, "y": 3},
        {"part": "ci_win_green_1w", "x": 3, "y": 3},
        {
            "macro": "band_span", "x": 0, "y": 5, "w": 5,
            "left": "tc2_frieze_plaster_l",
            "mids": ["tc2_frieze_plaster_mA", "tc2_frieze_plaster_mB"],
            "right": "tc2_frieze_plaster_r",
        },
        {"part": "c53_addon_terracotta_pergola_3x1", "x": 1, "y": 5},
        {
            "macro": "wall_span", "x": 0, "y": 6, "w": 5,
            "left": "c26_wall_stucco_l",
            "mids": ["c26_wall_stucco_m"],
            "right": "c26_wall_stucco_r",
        },
        {"part": "c26_sign_olive_wine_1x1", "x": 0, "y": 6},
        {"part": "cavity_arch_2x2", "x": 1, "y": 6},
        {"part": "c02_win_bakery_display_2w", "x": 3, "y": 6},
    ]
    buildings.append({
        "id": "c67_fresh_pasta_olive_oil_delicatessen",
        "name": "생면 파스타·올리브유 델리카트슨",
        "enName": "Fresh Pasta & Olive-Oil Delicatessen",
        "description": "파란 덧창과 기와 퍼걸러 차양이 산뜻한 지중해풍 회벽 생면 파스타 상점 옆으로, 아치 로지아와 석조 올리브유 압착기·암포라 항아리가 놓인 델리카트슨.",
        "cat": "town",
        "interior": ["shop", "workshop"],
        "tags": _mtags(
            "town", "halftimber", ["shop", "workshop"],
            "델리카트슨", "파스타가게", "올리브유", "식료품점", "생면공방", "이탈리안상점",
            "delicatessen", "pasta-shop", "olive-oil", "gourmet-grocer", "trattoria-shop",
        ),
        "width": 9,
        "height": 8,
        "stamps": st_12,
        "doorEvents": [_door_arch(1, 6)],
    })

    # =========================================================================
    # 13. `c67_covered_fruit_produce_arcade` — 지붕형 청과·농산물 아케이드 (12x8, 2 doors!)
    #     `050` Twin-Entrance Colonnaded Covered Produce Arcade:
    #     Forward Left 4w Limestone Entrance Pavilion (`x=0..3`, baseline `y=7`, Door #1) +
    #     Recessed Center HIGHER 4w Skylight Arcade (`x=4..7`, baseline `y=6`) with
    #     grounded `c67_addon_fruit_cheese_stall_3x2` at `x=4..6, y=6..7` +
    #     Forward Right 4w Limestone Entrance Pavilion (`x=8..11`, baseline `y=7`, Door #2)!
    # =========================================================================
    st_13: list[dict[str, Any]] = [
        {"part": "sl_wall_plinth_m", "x": 3, "y": 4},
        {"part": "sl_wall_plinth_m", "x": 8, "y": 4},
        # Recessed Center 4w Higher Glass-Lantern Covered Produce Hall (`x=3..8` backing, visible `x=4..7`, baseline `y=6`)
        *_flat_parapet_deck(3, 0, 6, 2, slate_slabs, west_parapet=False, east_parapet=False),
        {"part": "c17_roof_glass_lantern_3x2", "x": 4, "y": 0},
        {
            "macro": "wall_span", "x": 3, "y": 3, "w": 6,
            "left": "sl_wall_ashlar_mA",
            "mids": ["sl_wall_ashlar_mB", "sl_wall_ashlar_mA"],
            "right": "sl_wall_ashlar_mB",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 3},
        {"part": "c12_ao_seam_left_1x3", "x": 7, "y": 3},
        {"part": "rd_win_clerestory_lantern_2w", "x": 5, "y": 3},
        {
            "macro": "wall_span", "x": 3, "y": 5, "w": 6,
            "left": "sl_wall_plinth_m",
            "mids": ["sl_wall_plinth_m"],
            "right": "sl_wall_plinth_m",
        },
        {"part": "tc_arcade_market_bayB", "x": 4, "y": 5},
        *_paved_court(4, 7, 7, 7, sandstone=True),
        {"part": "c67_addon_fruit_cheese_stall_3x2", "x": 4, "y": 6},
        {"part": "c03_addon_menu_board_1x1", "x": 7, "y": 7},

        # Forward Left 4w Terracotta-Parapet West Market Gate (`x=0..3, y=2..7`, baseline `y=7`, Door #1)
        *_flat_parapet_deck(0, 2, 4, 2, sandstone_slabs, parapet_style="terracotta"),
        {"part": "c11_roof_skylight_2x1", "x": 1, "y": 3},
        {
            "macro": "band_span", "x": 0, "y": 5, "w": 4,
            "left": "sl_band_cornice_l", "mids": ["sl_band_cornice_m"], "right": "sl_band_cornice_r",
        },
        {"part": "c39_addon_awning_emerald_2x1", "x": 1, "y": 5},
        {
            "macro": "wall_span", "x": 0, "y": 6, "w": 4,
            "left": "sl_wall_plinth_l", "mids": ["sl_wall_plinth_m"], "right": "sl_wall_plinth_r",
        },
        {"part": "c02_sign_grocer_1x1", "x": 0, "y": 6},
        {"part": "cavity_arch_2x2", "x": 1, "y": 6},
        {"part": "addon_lantern_lit", "x": 3, "y": 6},

        # Forward Right 4w Terracotta-Parapet East Market Gate (`x=8..11, y=2..7`, baseline `y=7`, Door #2)
        *_flat_parapet_deck(8, 2, 4, 2, sandstone_slabs, parapet_style="terracotta"),
        {"part": "c11_roof_skylight_2x1", "x": 9, "y": 3},
        {
            "macro": "band_span", "x": 8, "y": 5, "w": 4,
            "left": "sl_band_cornice_l", "mids": ["sl_band_cornice_m"], "right": "sl_band_cornice_r",
        },
        {"part": "c15_addon_bistro_awning_2x1", "x": 9, "y": 5},
        {
            "macro": "wall_span", "x": 8, "y": 6, "w": 4,
            "left": "sl_wall_plinth_l", "mids": ["sl_wall_plinth_m"], "right": "sl_wall_plinth_r",
        },
        {"part": "addon_lantern_lit", "x": 8, "y": 6},
        {"part": "cavity_arch_2x2", "x": 9, "y": 6},
        {"part": "c14_sign_florist_1x1", "x": 11, "y": 6},
    ]
    buildings.append({
        "id": "c67_covered_fruit_produce_arcade",
        "name": "지붕형 청과·농산물 아케이드(2문)",
        "enName": "Covered Fruit & Produce Arcade",
        "description": "유리 채광창이 솟은 중앙 회랑 아케이드 앞마당에 사과·레몬·수박·포도·치즈 가판대가 진열되고, 좌우 양쪽 아치 정문(2문)으로 통하는 청과·농산물 아케이드.",
        "cat": "town",
        "interior": ["shop", "storeroom"],
        "tags": _mtags(
            "town", "violetslate", ["shop", "storeroom"],
            "청과시장", "과일가게", "농산물시장", "청과아케이드", "채소시장", "2문상가",
            "produce-arcade", "fruit-market", "greengrocer", "covered-arcade", "two-door",
        ),
        "width": 12,
        "height": 8,
        "stamps": st_13,
        "doorEvents": [
            _door_arch(1, 6),
            _door_arch(9, 6),
        ],
    })

    # =========================================================================
    # 14. `c67_street_corner_pretzel_sausage_stall` — 길모퉁이 프레첼·소시지 그릴 노점 (6x6, small!)
    #     Compact 6x6 (`area=36` -> `small` tier!) Street-Corner Food Stand:
    #     Forward Left 4w Timber-Deck Pretzel Counter (`x=0..3`, baseline `y=5`) +
    #     Recessed Right 2w Charcoal Sausage-Grill Nook (`x=4..5`, baseline `y=4`)!
    # =========================================================================
    st_14: list[dict[str, Any]] = [
        {"part": "wt_wall_cobble1f_mA", "x": 3, "y": 3},
        # Recessed Right HIGHER 2w Charcoal Bratwurst Grill Nook (`x=3..5` backing, visible `x=4..5`, `y=0..4`, baseline `y=4`)
        *_flat_parapet_deck(3, 0, 3, 2, stone_slabs, west_parapet=False, east_parapet=True),
        {"part": "c37_chimney_stovepipe_1x2", "x": 4, "y": 0},
        {
            "macro": "wall_span", "x": 3, "y": 3, "w": 3,
            "left": "wt_wall_cobble1f_mA",
            "mids": ["wt_wall_cobble1f_mB"],
            "right": "wt_wall_cobble1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 3},
        {"part": "tc_win_amber_lit", "x": 4, "y": 3},
        {"part": "c46_sign_roast_hearth_1x1", "x": 5, "y": 3},
        {"part": "tc2_courtyard_floor_mA", "x": 4, "y": 5},
        {"part": "c03_addon_menu_board_1x1", "x": 4, "y": 5},

        # Forward Left Lower 4w Timber-Deck Pretzel & Mustard Kiosk (`x=0..3, y=1..5`, baseline `y=5`)
        *_flat_parapet_deck(0, 1, 4, 2, timber_slabs, parapet_style="terracotta"),
        {"part": "c11_roof_hatch_1x1", "x": 1, "y": 2},
        {"part": "c15_addon_lantern_string_2x1", "x": 0, "y": 3},
        {
            "macro": "wall_span", "x": 0, "y": 4, "w": 4,
            "left": "wt_wall_cobble1f_l",
            "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
            "right": "wt_wall_cobble1f_r",
        },
        {"part": "c29_sign_pretzel_1x1", "x": 0, "y": 4},
        {"part": "cavity_single_1x2", "x": 1, "y": 4},
        {"part": "c02_win_bakery_display_2w", "x": 2, "y": 4},
    ]
    buildings.append({
        "id": "c67_street_corner_pretzel_sausage_stall",
        "name": "길모퉁이 프레첼·소시지 그릴 노점",
        "enName": "Street-Corner Pretzel & Sausage Stall",
        "description": "황금 프레첼 간판과 줄무늬 배식 창구가 달린 아담한 목조 가판대 옆으로, 철제 연통에서 숯불 연기가 피어오르는 브라트부르스트 소시지 그릴과 맥주통이 놓인 길모퉁이 노점.",
        "cat": "town",
        "interior": ["shop", "tavern"],
        "tags": _mtags(
            "town", "log", ["shop", "tavern"],
            "프레첼노점", "소시지구이", "핫도그가판대", "길거리음식", "포장마차", "소형상점",
            "pretzel-stall", "sausage-grill", "bratwurst-stand", "street-food", "kiosk",
        ),
        "width": 6,
        "height": 6,
        "stamps": st_14,
        "doorEvents": [_door_single(1, 4)],
    })

    # =========================================================================
    # 15. `c67_pickled_goods_vinegar_cellar_shop` — 절임채소·발효식초 지하상점 (8x8, medium!)
    #     Forward Left 4w Hanseatic Stepped-Brick Gable Shop (`x=0..3`, baseline `y=7`) +
    #     Recessed Right 4w Vaulted Stone Brine & Vinegar-Cask Cellar (`x=4..7`, baseline `y=6`)!
    # =========================================================================
    st_15: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 3, "y": 4},
        {"part": "bg_wall_slate1f_mA", "x": 3, "y": 5},
        # Recessed Right 4w Cool Slate-Deck Brine & Vinegar Cellar (`x=3..7` backing, visible `x=4..7`, baseline `y=6`)
        *_flat_parapet_deck(3, 2, 5, 2, slate_slabs, west_parapet=False, east_parapet=True),
        {"part": "c25_roof_hoist_beam_1x2", "x": 6, "y": 2},
        {
            "macro": "wall_span", "x": 3, "y": 5, "w": 5,
            "left": "mc_wall_field1f_mA",
            "mids": ["mc_wall_field1f_mB", "mc_wall_field1f_mA"],
            "right": "mc_wall_field1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 3},
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 5},
        {"part": "mc_win_cellar_grate_1w", "x": 5, "y": 5},
        {"part": "mc_win_cellar_grate_1w", "x": 6, "y": 5},
        *_paved_court(4, 7, 7, 7),
        {"part": "c46_addon_cellar_kegs_2x2", "x": 4, "y": 6},
        {"part": "c18_addon_salt_barrels_2x1", "x": 6, "y": 7},

        # Forward Left 4w Stepped-Brick Fermenting & Pickle Shop (`x=0..3, y=0..7`, baseline `y=7`)
        {"part": "bg_roof_l", "x": 0, "y": 0},
        {"part": "bg_roof_r", "x": 2, "y": 0},
        {"part": "bg_stepped_gable_4w", "x": 0, "y": 0},
        {
            "macro": "wall_span", "x": 0, "y": 3, "w": 4,
            "left": "bg_wall_brick2f_l",
            "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
            "right": "bg_wall_brick2f_r",
        },
        {"part": "c25_win_spice_shutter_2w", "x": 1, "y": 3},
        {
            "macro": "band_span", "x": 0, "y": 5, "w": 4,
            "left": "bg_band_l", "mids": ["bg_band_m"], "right": "bg_band_r",
        },
        {"part": "c39_addon_awning_emerald_2x1", "x": 1, "y": 5},
        {
            "macro": "wall_span", "x": 0, "y": 6, "w": 4,
            "left": "bg_wall_slate1f_l",
            "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
            "right": "bg_wall_slate1f_r",
        },
        {"part": "c03_sign_wine_cask_1x1", "x": 0, "y": 6},
        {"part": "cavity_single_1x2", "x": 1, "y": 6},
        {"part": "nr_win_narrow_shop_1w", "x": 2, "y": 6},
        {"part": "addon_lantern_lit", "x": 3, "y": 6},
    ]
    buildings.append({
        "id": "c67_pickled_goods_vinegar_cellar_shop",
        "name": "절임채소·발효식초 지하상점",
        "enName": "Pickled-Goods & Vinegar Cellar Shop",
        "description": "계단식 적벽돌 박공 본채 옆으로 인양 도르래와 철창 지하 숙성실이 이어지고, 앞마당에 오크 발효 식초통과 소금 절임통이 진열된 발효·절임식품 전문점.",
        "cat": "town",
        "interior": ["shop", "storeroom"],
        "tags": _mtags(
            "town", "harbourstone", ["shop", "storeroom"],
            "절임식품", "피클가게", "발효식초", "장아찌", "소금절임", "지하저장고",
            "pickled-goods", "vinegar-cellar", "fermentery", "brine-barrels", "provisions",
        ),
        "width": 8,
        "height": 8,
        "stamps": st_15,
        "doorEvents": [_door_single(1, 6)],
    })

    # =========================================================================
    # 16. `c67_craft_beer_malt_bottle_shop` — 수제맥주·몰트 보틀샵 (10x9)
    #     `026` Flagship Stepped Brewery & Rooftop Barrel Pergola Bottle Shop:
    #     Forward Left 6w Flemish-Brick Bottle Shop (`x=0..5`, baseline `y=8`) crowned by
    #     `c46_roof_barrel_pergola_3x2` + Recessed Right HIGHER 4w 2F Malt-Hoist Loft
    #     (`x=6..9, y=0..7`, baseline `y=7`)!
    # =========================================================================
    st_16: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 5, "y": 4},
        {"part": "bg_wall_slate1f_mA", "x": 5, "y": 6},
        # Recessed Right HIGHER 4w 2F Copper-Flat Malt & Hop Loft (`x=5..9` backing, visible `x=6..9`, baseline `y=7`)
        *_flat_parapet_deck(5, 0, 5, 2, copper_slabs, parapet_style="brick", west_parapet=False, east_parapet=True),
        {"part": "c16_roof_gear_vent_2x2", "x": 7, "y": 0},
        {
            "macro": "wall_span", "x": 5, "y": 3, "w": 5,
            "left": "bg_wall_brick2f_mA",
            "mids": ["bg_wall_brick2f_mB", "bg_wall_brick2f_mA"],
            "right": "bg_wall_brick2f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 3},
        {"part": "c38_win_hayloft_hoist_2x2", "x": 7, "y": 3},
        {
            "macro": "band_span", "x": 5, "y": 5, "w": 5,
            "left": "bg_band_m", "mids": ["bg_band_m"], "right": "bg_band_r",
        },
        {
            "macro": "wall_span", "x": 5, "y": 6, "w": 5,
            "left": "bg_wall_slate1f_mA",
            "mids": ["bg_wall_slate1f_mB", "bg_wall_slate1f_mA"],
            "right": "bg_wall_slate1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 6},
        {"part": "bg_win_merchant_1w", "x": 7, "y": 6},
        {"part": "c04_sign_brewery_1x1", "x": 9, "y": 6},
        *_paved_court(6, 9, 8, 8),
        {"part": "c03_addon_keg_rack_2x1", "x": 6, "y": 8},
        {"part": "c04_addon_grain_sacks_2x1", "x": 8, "y": 8},

        # Forward Left 6w Flemish-Brick Bottle Shop with Rooftop Hop-Barrel Pergola (`x=0..5, y=2..8`, baseline `y=8`)
        *_flat_parapet_deck(0, 3, 6, 2, flemish_slabs, parapet_style="brick"),
        {"part": "c46_roof_barrel_pergola_3x2", "x": 1, "y": 2},
        {
            "macro": "band_span", "x": 0, "y": 6, "w": 6,
            "left": "bg_band_l", "mids": ["bg_band_m"], "right": "bg_band_r",
        },
        {"part": "c39_addon_awning_cobalt_3x1", "x": 0, "y": 6},
        {
            "macro": "wall_span", "x": 0, "y": 7, "w": 6,
            "left": "bg_wall_slate1f_l",
            "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
            "right": "bg_wall_slate1f_r",
        },
        {"part": "tc_win_leaded_tavern_2w", "x": 0, "y": 7},
        {"part": "c03_sign_mug_1x1", "x": 2, "y": 7},
        {"part": "cavity_double_2x2", "x": 3, "y": 7},
        {"part": "addon_lantern_lit", "x": 5, "y": 7},
    ]
    buildings.append({
        "id": "c67_craft_beer_malt_bottle_shop",
        "name": "수제맥주·몰트 보틀샵",
        "enName": "Craft Beer & Malt Bottle Shop",
        "description": "옥상에 홉 덩굴 오크통 시음 퍼걸러를 얹은 전방 보틀샵 뒤로, 맥아 포대 인양창과 동판 지붕 환기구가 솟은 2층 몰트 창고가 단차로 결합된 수제맥주 전문점.",
        "cat": "town",
        "interior": ["brewery", "shop"],
        "tags": _mtags(
            "town", "violetslate", ["brewery", "shop"],
            "수제맥주", "보틀샵", "맥주상점", "몰트샵", "에일양조", "주류상점", "홉",
            "craft-beer", "bottle-shop", "malt-house", "ale-merchant", "brewery-shop",
        ),
        "width": 10,
        "height": 9,
        "stamps": st_16,
        "doorEvents": [_door_double(3, 7)],
    })

    # =========================================================================
    # 17. `c67_rooftop_herb_tea_blending_house` — 옥상 약초원·블렌딩 티하우스 (9x8)
    #     `026` Botanical Herb-Trellis Flat-Roof Tea Atelier:
    #     Recessed Left 4w Herb-Drying Conservatory Wing (`x=0..3`, baseline `y=6`) +
    #     Forward Right 5w Sunlit Ashlar & Rooftop Herb-Pergola Tea House (`x=4..8`, y=7)!
    # =========================================================================
    st_17: list[dict[str, Any]] = [
        {"part": "ge_wall_plinth_m", "x": 4, "y": 4},
        {"part": "ge_wall_plinth_m", "x": 4, "y": 5},
        # Recessed Left 4w Sunlit Herb-Drying & Mortar Room (`x=0..4` backing, visible `x=0..3`, baseline `y=6`)
        *_flat_parapet_deck(0, 2, 5, 2, moss_slabs, west_parapet=True, east_parapet=False),
        {"part": "c17_roof_herb_drying_2x1", "x": 1, "y": 3},
        {
            "macro": "wall_span", "x": 0, "y": 5, "w": 5,
            "left": "ci_wall_plaster1f_l",
            "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"],
            "right": "ci_wall_plaster1f_mA",
        },
        {"part": "ci_win_green_1w", "x": 2, "y": 5},
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 4},
        *_paved_court(0, 3, 7, 7),
        {"part": "c43_addon_herb_drying_rack_2x2", "x": 0, "y": 6},
        {"part": "c05_addon_herb_planters_2x1", "x": 2, "y": 7},

        # Forward Right 5w 2F Limestone & Rooftop Herb-Pergola Tea Blending House (`x=4..8, y=0..7`, baseline `y=7`)
        *_flat_parapet_deck(4, 1, 5, 2, sandstone_slabs, parapet_style="terracotta"),
        {"part": "c50_roof_herb_pergola_trellis_3x2", "x": 5, "y": 0},
        {
            "macro": "wall_span", "x": 4, "y": 4, "w": 5,
            "left": "ge_wall_stone_l",
            "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"],
            "right": "ge_wall_stone_r",
        },
        {"part": "c52_win_green_sash_2w", "x": 5, "y": 4},
        {"part": "ci_win_green_1w", "x": 7, "y": 4},
        {
            "macro": "band_span", "x": 4, "y": 5, "w": 5,
            "left": "ge_band_stone_l", "mids": ["ge_band_stone_m"], "right": "ge_band_stone_r",
        },
        {"part": "c13_roof_potted_herbs_2x1", "x": 5, "y": 5},
        {
            "macro": "wall_span", "x": 4, "y": 6, "w": 5,
            "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r",
        },
        {"part": "c15_sign_teacup_1x1", "x": 4, "y": 6},
        {"part": "cavity_arch_2x2", "x": 5, "y": 6},
        {"part": "ci_win_green_shutter_2w", "x": 7, "y": 6},
    ]
    buildings.append({
        "id": "c67_rooftop_herb_tea_blending_house",
        "name": "옥상 약초원·블렌딩 티하우스",
        "enName": "Rooftop Herb & Tea-Blending House",
        "description": "옥상 허브 덩굴 퍼걸러 정원을 가꾸는 2층 사암 블렌딩 티하우스 왼편으로, 약초 건조 선반과 허브 화단이 놓인 아담한 제다·건조 별채가 어우러진 차 전문점.",
        "cat": "town",
        "interior": ["shop", "workshop"],
        "tags": _mtags(
            "town", "violetslate", ["shop", "workshop"],
            "티하우스", "허브차", "약초원", "차블렌딩", "다원", "옥상정원", "잎차공방",
            "tea-blending", "herb-garden", "apothecary-tea", "rooftop-herbs", "teahouse",
        ),
        "width": 9,
        "height": 8,
        "stamps": st_17,
        "doorEvents": [_door_arch(5, 6)],
    })

    # =========================================================================
    # 18. `c67_twin_awning_town_provision_market` — 쌍차양 읍내 종합 식료품 시장 (12x8, 2 doors!)
    #     `027` Twin-Gable Symmetric Town Provision Market:
    #     Forward Left 4w Terracotta-Gable Dry-Goods Hall (`x=0..3`, baseline `y=7`, Door #1) +
    #     Recessed Center 4w Timber-Deck Bazaar Link (`x=4..7`, baseline `y=6`) fronted by
    #     grounded `c67_addon_spice_bazaar_canopy_3x2` at `x=4..6, y=6..7` +
    #     Forward Right 4w Terracotta-Gable Dairy/Bakery Hall (`x=8..11`, baseline `y=7`, Door #2)!
    # =========================================================================
    st_18: list[dict[str, Any]] = [
        {"part": "nr_wall_stone1f_mA", "x": 3, "y": 5},
        {"part": "nr_wall_stone1f_mA", "x": 8, "y": 5},
        # Recessed Center 4w Timber-Deck Provision Link (`x=3..8` backing, visible `x=4..7`, baseline `y=6`)
        *_flat_parapet_deck(3, 1, 6, 2, timber_slabs, parapet_style="terracotta", west_parapet=False, east_parapet=False),
        {"part": "c12_roof_cargo_hoist_2x2", "x": 5, "y": 1},
        {
            "macro": "band_span", "x": 3, "y": 4, "w": 6,
            "left": "nr_band_oak_m", "mids": ["nr_band_oak_m"], "right": "nr_band_oak_m",
        },
        {
            "macro": "wall_span", "x": 3, "y": 5, "w": 6,
            "left": "nr_wall_stone1f_mA",
            "mids": ["nr_wall_stone1f_mB", "nr_wall_stone1f_mA"],
            "right": "nr_wall_stone1f_mB",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 5},
        {"part": "c12_ao_seam_left_1x3", "x": 7, "y": 4},
        *_paved_court(4, 7, 7, 7),
        {"part": "c67_addon_spice_bazaar_canopy_3x2", "x": 4, "y": 6},
        {"part": "c03_addon_lantern_post_1x2", "x": 7, "y": 6},

        # Forward Left 4w Terracotta Steep-Gable Dry-Goods Wing (`x=0..3, y=0..7`, baseline `y=7`, Door #1)
        {"part": "nr_gable_cap_terra_4w", "x": 0, "y": 0},
        {"part": "nr_gable_front_terra_4w", "x": 0, "y": 2},
        {
            "macro": "band_span", "x": 0, "y": 5, "w": 4,
            "left": "nr_band_oak_l", "mids": ["nr_band_oak_m"], "right": "nr_band_oak_r",
        },
        {"part": "c14_addon_striped_awning_3x1", "x": 0, "y": 5},
        {
            "macro": "wall_span", "x": 0, "y": 6, "w": 4,
            "left": "nr_wall_stone1f_l",
            "mids": ["nr_wall_stone1f_mA", "nr_wall_stone1f_mB"],
            "right": "nr_wall_stone1f_r",
        },
        {"part": "c02_sign_grocer_1x1", "x": 0, "y": 6},
        {"part": "cavity_double_2x2", "x": 1, "y": 6},
        {"part": "addon_lantern_lit", "x": 3, "y": 6},

        # Forward Right 4w Terracotta Steep-Gable Fresh-Provision Wing (`x=8..11, y=0..7`, baseline `y=7`, Door #2)
        {"part": "nr_gable_cap_terra_4w", "x": 8, "y": 0},
        {"part": "nr_gable_front_terra_4w", "x": 8, "y": 2},
        {
            "macro": "band_span", "x": 8, "y": 5, "w": 4,
            "left": "nr_band_oak_l", "mids": ["nr_band_oak_m"], "right": "nr_band_oak_r",
        },
        {"part": "c39_addon_awning_cobalt_3x1", "x": 9, "y": 5},
        {
            "macro": "wall_span", "x": 8, "y": 6, "w": 4,
            "left": "nr_wall_stone1f_l",
            "mids": ["nr_wall_stone1f_mA", "nr_wall_stone1f_mB"],
            "right": "nr_wall_stone1f_r",
        },
        {"part": "addon_lantern_lit", "x": 8, "y": 6},
        {"part": "cavity_double_2x2", "x": 9, "y": 6},
        {"part": "c29_sign_pretzel_1x1", "x": 11, "y": 6},
    ]
    buildings.append({
        "id": "c67_twin_awning_town_provision_market",
        "name": "쌍차양 읍내 종합 식료품 시장(2문)",
        "enName": "Twin-Awning Town Provision Market",
        "description": "붉은 줄무늬·코발트 쌍차양을 두른 좌우 쌍박공 상점동(2문) 사이 중앙 마당에 화물 인양 도르래와 향신료·곡물 바자르 매대가 자리한 읍내 종합 식료품 시장.",
        "cat": "town",
        "interior": ["shop", "warehouse"],
        "tags": _mtags(
            "town", "halftimber", ["shop", "warehouse"],
            "종합시장", "식료품시장", "읍내장터", "쌍박공시장", "잡화상점", "만물식자재", "2문상가",
            "provision-market", "town-market", "general-provisions", "twin-gable", "two-door",
        ),
        "width": 12,
        "height": 8,
        "stamps": st_18,
        "doorEvents": [
            _door_double(1, 6),
            _door_double(9, 6),
        ],
    })

    # =========================================================================
    # 19. `c67_glass_skylight_indoor_farmers_market` — 유리 천창 실내 파머스 마켓 (12x9)
    #     SD3 True 3/4 Glazed Market Hall: Wide 12w Recessed Ashlar & Glass-Lantern
    #     Market Hall (`x=0..11, y=0..7`, baseline `y=7`) + Central Forward-Projecting
    #     (`+1` tile south to `y=8`!) 4w Glass-Gable Farmers' Portal (`x=4..7, y=1..8`)!
    # =========================================================================
    st_19: list[dict[str, Any]] = [
        # Recessed 12w Twin Glass-Skylight Indoor Farmers' Market Wings (`x=0..11, y=0..7`, baseline `y=7`)
        *_flat_parapet_deck(0, 1, 12, 2, copper_slabs, parapet_style="marble"),
        {"part": "c17_roof_glass_lantern_3x2", "x": 1, "y": 0},
        {"part": "c17_roof_glass_lantern_3x2", "x": 8, "y": 0},
        {
            "macro": "wall_span", "x": 0, "y": 4, "w": 12,
            "left": "sl_wall_ashlar_l",
            "mids": ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"],
            "right": "sl_wall_ashlar_r",
        },
        {"part": "rd_win_clerestory_lantern_2w", "x": 1, "y": 4},
        {"part": "rd_win_clerestory_lantern_2w", "x": 9, "y": 4},
        {
            "macro": "wall_span", "x": 0, "y": 6, "w": 12,
            "left": "sl_wall_plinth_l",
            "mids": ["sl_wall_plinth_m"],
            "right": "sl_wall_plinth_r",
        },
        {"part": "c05_greenhouse_wall_2w", "x": 1, "y": 6},
        {"part": "c05_greenhouse_wall_2w", "x": 9, "y": 6},
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 6},
        # Paved West & East Farmers' Market Aprons (`x=0..3` and `x=8..11`, `y=8`) with Fresh Stalls!
        *_paved_court(0, 3, 8, 8, sandstone=True),
        *_paved_court(8, 11, 8, 8, sandstone=True),
        {"part": "c67_addon_fruit_cheese_stall_3x2", "x": 0, "y": 7},
        {"part": "c02_addon_produce_stall_2x2", "x": 8, "y": 7},
        {"part": "c60_addon_pumpkin_harvest_stand_2x1", "x": 10, "y": 8},

        # Forward Central 4w (+1 tile south to `y=8`!) Glass-Gable Conservatory Entrance (`x=4..7, y=1..8`)
        *_flat_parapet_deck(4, 2, 4, 2, copper_slabs, parapet_style="marble"),
        {"part": "c50_crown_copper_clerestory_4x2", "x": 4, "y": 1},
        {"part": "c05_greenhouse_gable_4x2", "x": 4, "y": 4},
        {
            "macro": "band_span", "x": 4, "y": 6, "w": 4,
            "left": "sl_band_cornice_l", "mids": ["sl_band_cornice_m"], "right": "sl_band_cornice_r",
        },
        {
            "macro": "wall_span", "x": 4, "y": 7, "w": 4,
            "left": "sl_wall_plinth_l", "mids": ["sl_wall_plinth_m"], "right": "sl_wall_plinth_r",
        },
        {"part": "c14_sign_florist_1x1", "x": 4, "y": 7},
        {"part": "cavity_arch_2x2", "x": 5, "y": 7},
        {"part": "c02_sign_grocer_1x1", "x": 7, "y": 7},
    ]
    buildings.append({
        "id": "c67_glass_skylight_indoor_farmers_market",
        "name": "유리 천창 실내 파머스 마켓",
        "enName": "Glass-Skylight Indoor Farmers' Market",
        "description": "쌍둥이 대형 유리 채광창과 온실 박공 포털이 햇살을 머금는 다듬돌 실내 시장홀 앞으로, 산지 직송 청과·호박·치즈 농부 직거래 가판대가 펼쳐진 파머스 마켓.",
        "cat": "town",
        "interior": ["shop", "warehouse"],
        "tags": _mtags(
            "town", "violetslate", ["shop", "warehouse"],
            "파머스마켓", "실내시장", "유리천창시장", "농부시장", "로컬푸드", "직거래장터",
            "farmers-market", "indoor-market", "glass-skylight", "market-hall", "organic-market",
        ),
        "width": 12,
        "height": 9,
        "stamps": st_19,
        "doorEvents": [_door_arch(5, 7)],
    })

    # =========================================================================
    # 20. `c67_grand_central_covered_food_hall` — 중앙 대시장 커버드 푸드홀 (15x10, 2 doors!)
    #     Monumental `15x10` Flagship `050` U-Plaza + `026` Glazed-Clerestory Food Hall:
    #     - Forward Left 4w Copper-Mansard Bakery & Roastery Gate Pavilion (`x=0..3`, `y=0..9`, Door #1)
    #     - Forward Right 4w Copper-Mansard Butcher & Brewery Gate Pavilion (`x=11..14`, `y=1..9`, Door #2)
    #     - Recessed Central 7w (`x=4..10, y=0..7`, baseline `y=7` = 2 tiles north!) Grand
    #       Banquet-Skylight Food-Court Nave with Night-Market Lantern Friezes & Open Arcade
    #     - Bustling 7x2 Paved Central Food-Court Plaza (`x=4..10, y=8..9`) with Fruit/Cheese
    #       Stall (`x=4..6`), Central Lantern Post (`x=7`), and Spice Bazaar Stall (`x=8..10`)!
    # =========================================================================
    st_20: list[dict[str, Any]] = [
        {"part": "rm_wall_rustic1f_mA", "x": 3, "y": 4},
        {"part": "rm_wall_rustic1f_mA", "x": 3, "y": 6},
        {"part": "rm_wall_rustic1f_mA", "x": 11, "y": 4},
        {"part": "rm_wall_rustic1f_mA", "x": 11, "y": 6},

        # --- Recessed Central 7w Grand Glazed-Vault Covered Food-Court Nave (`x=3..11` backing, visible `x=4..10`, baseline `y=7`) ---
        *_flat_parapet_deck(3, 1, 9, 2, copper_slabs, parapet_style="marble", west_parapet=False, east_parapet=False),
        {"part": "c15_roof_steam_vent_1x2", "x": 4, "y": 0},
        {"part": "c33_roof_banquet_lantern_4x2", "x": 5, "y": 0},
        {"part": "c15_roof_steam_vent_1x2", "x": 9, "y": 0},
        {
            "macro": "wall_span", "x": 3, "y": 4, "w": 9,
            "left": "rm_wall_marble2f_mB",
            "mids": ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"],
            "right": "rm_wall_marble2f_mB",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 4},
        {"part": "c12_ao_seam_left_1x3", "x": 10, "y": 4},
        {"part": "c27_banner_crimson_gold_1x2", "x": 4, "y": 4},
        {"part": "bg_win_arch_lit_2w", "x": 5, "y": 4},
        {"part": "rm_win_rose_oculus_2w", "x": 7, "y": 4},
        {"part": "c27_banner_crimson_gold_1x2", "x": 10, "y": 4},
        {
            "macro": "band_span", "x": 3, "y": 5, "w": 9,
            "left": "rm_band_m", "mids": ["rm_band_m"], "right": "rm_band_m",
        },
        {"part": "c67_addon_nightmarket_lantern_frieze_3x1", "x": 4, "y": 5},
        {"part": "c67_addon_nightmarket_lantern_frieze_3x1", "x": 8, "y": 5},
        {
            "macro": "wall_span", "x": 3, "y": 6, "w": 9,
            "left": "rm_wall_rustic1f_mA",
            "mids": ["rm_wall_rustic1f_mB", "rm_wall_rustic1f_mA"],
            "right": "rm_wall_rustic1f_mB",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 6},
        {"part": "c12_ao_seam_left_1x3", "x": 10, "y": 5},
        {"part": "tc_arcade_market_bayA", "x": 4, "y": 6},
        {"part": "c67_win_croissant_patisserie_2w", "x": 8, "y": 6},
        {"part": "c29_sign_soup_pot_1x1", "x": 10, "y": 6},

        # Bustling 7x2 Paved Central Food-Court Plaza (`x=4..10, y=8..9`)
        *_paved_court(4, 10, 8, 9, sandstone=True),
        {"part": "c67_addon_fruit_cheese_stall_3x2", "x": 4, "y": 8},
        {"part": "c03_addon_lantern_post_1x2", "x": 7, "y": 8},
        {"part": "c67_addon_spice_bazaar_canopy_3x2", "x": 8, "y": 8},

        # --- Forward Left 4w Copper-Mansard Roastery & Bakery Gate Wing (`x=0..3, y=0..9`, baseline `y=9`, Door #1) ---
        *_mansard_crown(0, 1, 4, 2, copper_slabs, parapet_style="marble"),
        {"part": "c67_chimney_copper_roaster_vent_2x2", "x": 1, "y": 0},
        {"part": "c24_mansard_dormer_2x2", "x": 1, "y": 4},
        {
            "macro": "wall_span", "x": 0, "y": 6, "w": 4,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "rm_win_pediment_day_2w", "x": 1, "y": 6},
        {
            "macro": "band_span", "x": 0, "y": 7, "w": 4,
            "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r",
        },
        {"part": "c15_addon_bistro_awning_2x1", "x": 1, "y": 7},
        {
            "macro": "wall_span", "x": 0, "y": 8, "w": 4,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "c14_sign_coffee_1x1", "x": 0, "y": 8},
        {"part": "cavity_arch_2x2", "x": 1, "y": 8},
        {"part": "c29_sign_pretzel_1x1", "x": 3, "y": 8},

        # --- Forward Right 4w Copper-Mansard Charcuterie & Ale Gate Wing (`x=11..14, y=1..9`, baseline `y=9`, Door #2) ---
        *_mansard_crown(11, 1, 4, 2, copper_slabs, parapet_style="marble"),
        {"part": "c24_iron_cresting_2x1", "x": 12, "y": 1},
        {"part": "c24_mansard_dormer_2x2", "x": 12, "y": 4},
        {
            "macro": "wall_span", "x": 11, "y": 6, "w": 4,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "rm_win_pediment_day_2w", "x": 12, "y": 6},
        {
            "macro": "band_span", "x": 11, "y": 7, "w": 4,
            "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r",
        },
        {"part": "c39_addon_awning_emerald_2x1", "x": 12, "y": 7},
        {
            "macro": "wall_span", "x": 11, "y": 8, "w": 4,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "c29_sign_butcher_cleaver_1x1", "x": 11, "y": 8},
        {"part": "cavity_arch_2x2", "x": 12, "y": 8},
        {"part": "c04_sign_brewery_1x1", "x": 14, "y": 8},
    ]
    buildings.append({
        "id": "c67_grand_central_covered_food_hall",
        "name": "중앙 대시장 커버드 푸드홀(2문)",
        "enName": "Grand Central Covered Food Hall",
        "description": "황금 대형 유리 천창과 종이초롱 회랑이 빛나는 7칸 후퇴 중앙 미식 본관 앞 광장에 청과·치즈·향신료 바자르 매대가 들어서고, 좌우 동판 망사르드 쌍둥이 아치 정문(2문)이 맞이하는 15×10 중앙 대시장 푸드홀.",
        "cat": "town",
        "interior": ["shop", "tavern", "bakery", "warehouse"],
        "tags": _mtags(
            "town", "violetslate", ["shop", "tavern", "bakery", "warehouse"],
            "중앙대시장", "커버드마켓", "대형푸드홀", "미식광장", "종합시장홀", "식도락성지", "2문상가",
            "grand-food-hall", "central-market", "covered-market", "gourmet-hall", "market-plaza", "two-door",
        ),
        "width": 15,
        "height": 10,
        "stamps": st_20,
        "doorEvents": [
            _door_arch(1, 8),
            _door_arch(12, 8),
        ],
    })

    return buildings


def _audit_anti_prosecutor_rules(buildings: list[dict[str, Any]], lib: UnifiedPartLibrary) -> None:
    """Strict structural self-audit enforcing zero clipped stamps, zero roof overhangs,
    stepped SD1 depth massing, and canonical metadata before writing outputs.
    """
    assert len(buildings) == 20, f"Expected 20 buildings, got {len(buildings)}"
    seen_ids: set[str] = set()
    for idx, b in enumerate(buildings):
        bid = str(b["id"])
        assert bid.startswith("c67_") and bid not in seen_ids, f"Duplicate or bad id: {bid}"
        seen_ids.add(bid)
        assert b["cat"] in ("town", "harbour"), f"{bid}: invalid cat {b['cat']}"
        ints = b.get("interior") or []
        assert ints and all(k in CANONICAL_INTERIORS for k in ints), f"{bid}: invalid interiors {ints}"

        tw, th = int(b["width"]), int(b["height"])
        doors = b.get("doorEvents") or []
        assert len(doors) >= 1, f"{bid}: missing doorEvents"
        if idx in (12, 17, 19):  # #13, #18, #20 require 2 doors!
            assert len(doors) == 2, f"{bid}: expected 2 doors, got {len(doors)}"
        if idx == 19:
            assert (tw, th) == (15, 10), f"{bid}: expected 15x10, got {tw}x{th}"

        expanded: list[dict[str, Any]] = []
        for op in b["stamps"]:
            expanded.extend(_expand_macro(op))

        col_has_px: list[list[bool]] = [[False] * th for _ in range(tw)]
        for st in expanded:
            pid = str(st["part"])
            assert pid in lib.part_images, f"{bid}: unknown part {pid}"
            im = lib.part_images[pid]
            pw, ph = im.width // 16, im.height // 16
            sx, sy = int(st["x"]), int(st["y"])
            assert 0 <= sx and sx + pw <= tw and 0 <= sy and sy + ph <= th, (
                f"{bid}: stamp {pid} at ({sx},{sy}) size {pw}x{ph} exceeds {tw}x{th}"
            )
            cells = lib.part_cells[pid]
            for dy in range(ph):
                for dx in range(pw):
                    if cells[dy][dx] is not None:
                        col_has_px[sx + dx][sy + dy] = True

        # Check every column has zero mid-air vertical gaps (no overhanging roof into empty air!)
        col_bots: list[int] = []
        col_tops: list[int] = []
        for gx in range(tw):
            ys = [gy for gy in range(th) if col_has_px[gx][gy]]
            assert ys, f"{bid}: column x={gx} is completely empty!"
            top_y, bot_y = min(ys), max(ys)
            for gy in range(top_y, bot_y + 1):
                assert col_has_px[gx][gy], (
                    f"{bid}: mid-air vertical void at ({gx},{gy}) between top={top_y} and bot={bot_y}"
                )
            col_tops.append(top_y)
            col_bots.append(bot_y)
        assert max(col_bots) == th - 1, f"{bid}: building does not touch bottom row {th - 1}"
        assert (max(col_tops) - min(col_tops) >= 1) or (max(col_bots) - min(col_bots) >= 1), (
            f"{bid}: boxy monolith silhouette"
        )


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    PARTS_DIR.mkdir(parents=True, exist_ok=True)

    new_parts = author_c67_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])

    buildings = build_20_markets_and_foodhalls()
    _audit_anti_prosecutor_rules(buildings, lib)

    pack_doc = emit_pack_outputs(
        PACK_SLUG,
        PACK_TITLE,
        OUT_DIR,
        buildings,
        lib,
        featured_gif_index=0,
    )
    tiers = [
        f"{b['id']}={b['tier']}({b['width']}x{b['height']}, doors={len(b['doorEvents'])}, cat={b['cat']})"
        for b in pack_doc["buildings"]
    ]
    print(
        f"[{PACK_SLUG}] OK: new_parts={len(new_parts)}, "
        f"types={pack_doc['typesCount']}, unique2LayerTiles={pack_doc['unique2LayerTiles']}, "
        f"pv={pack_doc['pvErrors']}, overlap={pack_doc['overlapErrors']}\n  "
        + "\n  ".join(tiers)
    )


if __name__ == "__main__":
    main()
