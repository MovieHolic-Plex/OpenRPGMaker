#!/usr/bin/env python3
"""Category 41 (`cat41_flatroof_signature_10` — 026-계보 피날레 시그니처 평지붕·단차 걸작 10종) Builder.

Finale category bringing the `beodeul_city` 2-Layer Modular Building Catalog (`building-gen-v2`)
to 400 verified types. Strictly enforces Spatial Depth Laws (`SD1`–`SD5`) and the #026
clean flat-roof & stepped-mass flagship aesthetic:

- Authors 9 brand-new high-craft 16px signature finale parts (`c41_*`) locked to the
  91-color `beodeul-city.json` palette (`pv=0`, `av=0`, `#000000=0px`):
    1. `c41_slab_sandstone_1x1`          — Dressed honey-sandstone & cream limestone flat-roof paving slab
    2. `c41_sandstone_cornice_1x1`       — Molded sandstone dentil parapet/eave cornice
    3. `c41_roof_pergola_vines_3x2`      — Sunlit oak pergola roof deck with lush climbing vines & blossoms
    4. `c41_roof_cafe_umbrellas_3x2`     — Tiered rooftop café striped umbrellas & bistro tables
    5. `c41_crown_copper_lantern_3x2`    — Verdigris-copper & gilded-bronze skylight cupola lantern
    6. `c41_win_corner_balcony_2w`       — Ornate corbelled stone-and-timber 2F balcony with flowers
    7. `c41_addon_courtyard_fountain_2x2`— Sculpted sandstone & marble courtyard fountain basin
    8. `c41_roof_brass_sundial_2x2`      — Brass armillary sundial on stepped carved limestone roof plinth
    9. `c41_addon_stained_transom_2x1`   — Illuminated jewel-toned stained-glass doorway transom fanlight

- Assembles 10 unforgettable flagship flat-roof & stepped-mass masterpieces spanning all 4 size
  tiers (`small`, `medium`, `large`, `xlarge`), all 3 categories (`town`, `harbour`, `castle`),
  and all 10 core RPG interior roles (`inn`, `tavern`, `shop`, `house`, `guild`, `library`,
  `smithy`, `apothecary`, `chapel`, `great_hall`):
    1. `c41_sunlit_terrace_inn`          (13x10, large,  town)    — 026-Plus 햇살 테라스 대여관
    2. `c41_sandstone_courtyard_villa`   (12x10, large,  town)    — 사암 중정 분수 미니멀 별장
    3. `c41_watchmaker_automaton_shop`   (7x8,   medium, town)    — 시계·오토마톤 정밀 양품점
    4. `c41_rooftop_botanist_atelier`    (11x9,  large,  town)    — 옥상정원 식물학자 아틀리에
    5. `c41_harbour_rooftop_teahouse`    (10x9,  large,  harbour) — 항구 루프탑 전망 다원
    6. `c41_guildmasters_exchange`       (14x10, large,  town)    — 대길드 교역 총회관
    7. `c41_architect_studio_cottage`    (5x7,   small,  town)    — 건축가의 소형 스튜디오 주택
    8. `c41_glassblower_jeweler_gallery` (8x8,   medium, town)    — 유리공예·보석 세공 갤러리
    9. `c41_cliffside_meditation_cloister` (12x10, large, castle) — 절벽 성소 명상 회랑원
   10. `c41_beodeul_plaza_grand_hotel`   (15x11, xlarge, town)    — 버들 광장 플래그십 그랜드 호텔 (Featured GIF)
"""
from __future__ import annotations

import math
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

OUT_DIR = REPO_ROOT / "tiledata/beodeul-city/bgen-v1/catalog100/cat41_flatroof_signature_10"
PARTS_DIR = OUT_DIR / "parts"

# =============================================================================
# Locked 91-color Beodeul City Palette Tokens (`beodeul-city.json`, zero #000000)
# =============================================================================
C_NAVY_0 = pal_color("#071528")
C_NAVY_1 = pal_color("#201e45")
C_SLATE_DK = pal_color("#212d42")
C_INDIGO = pal_color("#2e2b66")
C_BLUE_MD = pal_color("#524cb1")
C_BLUE_HI = pal_color("#5650b5")
C_GLASS_LT = pal_color("#cbc6e5")
C_MIST_LT = pal_color("#ccc7e6")
C_WHITE = pal_color("#f7fdff")

C_IRON_0 = pal_color("#262729")
C_IRON_1 = pal_color("#37383c")
C_SLATE_0 = pal_color("#3c3e3c")
C_IRON_2 = pal_color("#4b4b52")
C_SLATE_2 = pal_color("#5a5b62")
C_PAT_MD = pal_color("#5b6667")
C_GREY_MD = pal_color("#777579")
C_SLATE_LT = pal_color("#797a84")
C_ASHLAR_SHD = pal_color("#929391")
C_MORTAR = pal_color("#929491")
C_STONE_MD = pal_color("#a8aaa7")
C_ASHLAR_A = pal_color("#c4c6c3")
C_ASHLAR_B = pal_color("#c5c7c4")
C_LIMESTONE = pal_color("#d9d2be")
C_CREAM = pal_color("#dee0dd")

C_SAND_DK = pal_color("#867972")
C_SAND_SHD = pal_color("#9a8c81")
C_SAND_MD = pal_color("#b1a094")
C_PLASTER_SHD = pal_color("#bcaaa0")
C_SAND_BASE = pal_color("#c8b5a8")
C_SAND_LT = pal_color("#e5d4c3")
C_IVORY = pal_color("#ebd5c5")
C_SAND_SUN = pal_color("#f0d9c9")
C_PEARL = pal_color("#f4ddcc")

C_TEAL_DK = pal_color("#374243")
C_TEAL_HI = pal_color("#3fa2ae")

C_GRN_0 = pal_color("#3f723e")
C_GRN_1 = pal_color("#618c3b")
C_GRN_2 = pal_color("#6e9943")
C_GRN_3 = pal_color("#729c44")
C_GRN_4 = pal_color("#7aa34b")
C_GRN_5 = pal_color("#84ab52")
C_GRN_HI = pal_color("#8bb14e")

C_RED_0 = pal_color("#341826")
C_RED_1 = pal_color("#502120")
C_RED_2 = pal_color("#6b2c2b")
C_RED_3 = pal_color("#793130")
C_RED_4 = pal_color("#8a3837")
C_RED_HI = pal_color("#923b3a")
C_RUBY = pal_color("#a40100")

C_WOOD_0 = pal_color("#22150c")
C_WOOD_1 = pal_color("#312210")
C_WOOD_2 = pal_color("#452a17")
C_WOOD_3 = pal_color("#573921")
C_WOOD_4 = pal_color("#653f23")
C_WOOD_5 = pal_color("#744c2a")
C_BRZ_MD = pal_color("#885a26")
C_BRZ_HI = pal_color("#ae6930")
C_TERRA_HI = pal_color("#ba7033")
C_AMBER = pal_color("#c97a33")
C_OAK_SUN = pal_color("#c69250")
C_GOLD = pal_color("#fbc10d")
C_GOLD_SOFT = pal_color("#f0df97")

COMMON_FINALE_TAGS = [
    "버들항",
    "평지붕",
    "단차",
    "시그니처",
    "플래그십",
    "파라펫",
    "공간감",
    "beodeul",
    "flatroof",
    "flat-roof",
    "stepped-roof",
    "signature",
    "flagship",
]


class GridCanvas:
    """Deterministic 16px-grid RGBA pixel canvas."""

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
        assert bool((self.arr[:, :, 3] == 255).all()), "Structural base tile must be 100% opaque"
        return Image.fromarray(self.arr, mode="RGBA")

    def to_overlay_image(self) -> Image.Image:
        for ty in range(self.ht):
            for tx in range(self.wt):
                sub = self.arr[ty * 16 : (ty + 1) * 16, tx * 16 : (tx + 1) * 16, 3]
                assert not bool((sub == 255).all()), (
                    f"Overlay cell ({tx},{ty}) is 100% opaque; must keep transparent pixels for 2-layer upper"
                )
        return Image.fromarray(self.arr, mode="RGBA")


# =============================================================================
# PART A — AUTHOR 9 SIGNATURE FINALE PARTS (`c41_*`)
# =============================================================================


def _make_slab_sandstone_1x1() -> Image.Image:
    """`c41_slab_sandstone_1x1`: Sun-warmed dressed honey-sandstone flat-roof slab (`1x1`, opaque)."""
    cv = GridCanvas(1, 1)
    cv.rect(0, 0, 15, 7, C_SAND_LT)
    cv.rect(0, 8, 15, 15, C_IVORY)
    # Staggered sunlit ashlar courses with warm sandstone tonal variation
    cv.rect(1, 1, 9, 6, C_SAND_SUN)
    cv.rect(11, 1, 15, 6, C_LIMESTONE)
    cv.rect(0, 9, 4, 14, C_LIMESTONE)
    cv.rect(6, 9, 14, 14, C_PEARL)
    cv.hline(6, 14, 14, C_SAND_BASE)
    # Crisp sunlit bevels & fine mortar lines (zero harsh dark lines)
    cv.hline(0, 15, 0, C_WHITE)
    cv.hline(0, 15, 7, C_SAND_SHD)
    cv.hline(0, 15, 8, C_PEARL)
    cv.hline(0, 15, 15, C_SAND_SHD)
    cv.vline(10, 0, 7, C_SAND_SHD)
    cv.vline(11, 1, 6, C_WHITE)
    cv.vline(5, 8, 15, C_SAND_SHD)
    cv.vline(6, 9, 14, C_WHITE)
    cv.px(10, 7, C_SAND_DK)
    cv.px(5, 15, C_SAND_DK)
    return cv.to_opaque_image()


def _make_sandstone_cornice_1x1() -> Image.Image:
    """`c41_sandstone_cornice_1x1`: Architectural sandstone parapet/eave dentil cornice (`1x1`, opaque)."""
    cv = GridCanvas(1, 1)
    # y=0..1: crisp contact shadow directly beneath south parapet coping
    cv.hline(0, 15, 0, C_WOOD_2)
    cv.hline(0, 15, 1, C_SAND_DK)
    # y=2..5: bold sunlit sandstone upper crown molding
    cv.hline(0, 15, 2, C_WHITE)
    cv.hline(0, 15, 3, C_PEARL)
    cv.hline(0, 15, 4, C_SAND_LT)
    cv.hline(0, 15, 5, C_SAND_MD)
    for jx in (0, 8):
        cv.vline(jx, 2, 5, C_SAND_SHD)
        cv.px(jx + 1, 2, C_WHITE)
    # y=6..9: carved classical sandstone dentil frieze
    cv.rect(0, 6, 15, 9, C_SAND_DK)
    for dx in (1, 5, 9, 13):
        cv.rect(dx, 6, dx + 1, 8, C_PEARL)
        cv.px(dx, 6, C_WHITE)
        cv.hline(dx, dx + 1, 9, C_SAND_MD)
    # y=10..12: lower limestone architrave band with subtle bronze inlay dot
    cv.hline(0, 15, 10, C_SAND_SUN)
    cv.hline(0, 15, 11, C_LIMESTONE)
    cv.hline(0, 15, 12, C_SAND_SHD)
    for bx in (3, 11):
        cv.px(bx, 11, C_GOLD_SOFT)
    # y=13..15: soffit drip edge & warm cast shadow onto wall below
    cv.hline(0, 15, 13, C_IRON_1)
    cv.hline(0, 15, 14, C_SAND_DK)
    cv.hline(0, 15, 15, C_SAND_SHD)
    for sx in (0, 4, 8, 12):
        cv.px(sx, 14, C_IRON_1)
    return cv.to_opaque_image()


def _make_roof_pergola_vines_3x2() -> Image.Image:
    """`c41_roof_pergola_vines_3x2`: Sunlit oak pergola roof deck with climbing vines (`3x2`, overlay)."""
    cv = GridCanvas(3, 2)  # 48x32

    # 1. Warm seasoned-oak slatted terrace deck platform (`x=4..43, y=19..29`) + cast shadow (`y=30`)
    cv.hline(5, 44, 30, C_IRON_0)
    cv.vline(44, 19, 30, C_IRON_0)
    for y in range(19, 30):
        plank_col = C_OAK_SUN if (y % 3 == 0) else (C_BRZ_HI if (y % 3 == 1) else C_WOOD_5)
        cv.hline(4, 43, y, plank_col)
    cv.hline(4, 43, 19, C_GOLD_SOFT)
    cv.hline(4, 43, 29, C_WOOD_2)
    cv.vline(4, 19, 29, C_OAK_SUN)
    cv.vline(43, 19, 29, C_WOOD_2)
    for jx in (14, 24, 34):
        cv.vline(jx, 20, 28, C_WOOD_3)
    # Cast shadow bands from overhead rafters across deck (`y=22, 25, 27`)
    for sy in (22, 25):
        cv.hline(7, 41, sy, C_WOOD_3)

    # 2. Rear & Front sturdy 3/4 oak pergola posts on dressed-stone plinth shoes
    # Rear posts (`x=7..8, 23..24, 39..40`, `y=6..20`)
    for px0 in (7, 23, 39):
        cv.vline(px0, 6, 19, C_BRZ_MD)
        cv.vline(px0 + 1, 6, 19, C_WOOD_2)
        cv.rect(px0 - 1, 19, px0 + 2, 20, C_STONE_MD)
    # Front posts (`x=5..6, 22..23, 40..41`, `y=10..28`)
    for px0 in (5, 22, 40):
        cv.vline(px0, 10, 27, C_OAK_SUN)
        cv.vline(px0 + 1, 10, 27, C_WOOD_3)
        cv.rect(px0 - 1, 27, px0 + 2, 28, C_CREAM)
        cv.hline(px0 - 1, px0 + 2, 28, C_STONE_MD)

    # 3. Overhead 3/4 Pergola Beams & Sunlit Rafter Lattice (`x=2..45, y=3..11`)
    # Rear beam (`y=4..5`) & Front main tie-beam (`y=9..11`)
    cv.hline(3, 44, 4, C_OAK_SUN)
    cv.hline(3, 44, 5, C_WOOD_3)
    for rx in range(4, 44, 4):
        # Diagonal-perspective 3/4 rafters running north-to-south (`y=3..10`)
        cv.px(rx + 1, 3, C_GOLD_SOFT)
        cv.vline(rx + 1, 4, 6, C_OAK_SUN)
        cv.vline(rx, 7, 10, C_OAK_SUN)
        cv.vline(rx + 1, 7, 10, C_WOOD_2)
        cv.px(rx, 11, C_IRON_0)
    cv.hline(2, 45, 9, C_GOLD_SOFT)
    cv.hline(2, 45, 10, C_BRZ_HI)
    cv.hline(3, 44, 11, C_WOOD_1)

    # 4. Lush Climbing Grapevines, Cascading Tendrils & Sunlit Blossom Clusters
    vine_patches = [
        (6, 2, 22, 9),
        (25, 2, 41, 9),
    ]
    for vx0, vy0, vx1, vy1 in vine_patches:
        for y in range(vy0, vy1 + 1):
            for x in range(vx0, vx1 + 1):
                # Organic scalloped leaf canopy edge, solid lush interior (zero 1px sky pinholes)
                edge = (y == vy0 or y == vy1 or x == vx0 or x == vx1)
                if edge and (x * 3 + y * 5) % 3 == 0:
                    continue
                tone = (x + y * 2) % 4
                col = C_GRN_HI if (y <= vy0 + 2 and tone in (0, 1)) else (
                    C_GRN_4 if tone == 1 else (C_GRN_2 if tone == 2 else C_GRN_0)
                )
                cv.px(x, y, col)
    # Climbing vine spirals wrapping left, center & right front posts + hanging grape/blossom clusters
    for post_x in (5, 22, 40):
        for vy in range(11, 25):
            ox = post_x + (0 if (vy // 2) % 2 == 0 else 1)
            cv.px(ox, vy, C_GRN_4 if vy % 2 == 0 else C_GRN_0)
            if vy in (13, 17, 21):
                cv.px(ox - 1 if post_x == 5 else ox + 1, vy, C_GRN_HI)
    # Golden & coral-ivory sunlit blossoms + hanging grape clusters under beam (`y=9..14`)
    blossoms = [
        (9, 4, C_GOLD_SOFT), (10, 5, C_GOLD), (15, 3, C_WHITE), (16, 4, C_GOLD_SOFT), (19, 6, C_GOLD),
        (12, 10, C_GRN_2), (12, 11, C_RED_HI), (13, 11, C_RED_2), (12, 12, C_RED_0),
        (28, 4, C_GOLD_SOFT), (29, 5, C_GOLD), (35, 3, C_WHITE), (34, 5, C_GOLD_SOFT), (38, 6, C_GOLD),
        (31, 10, C_GRN_2), (31, 11, C_RED_HI), (32, 11, C_RED_2), (31, 12, C_RED_0),
        (19, 10, C_GRN_4), (19, 11, C_GOLD), (26, 10, C_GRN_2), (26, 11, C_GOLD_SOFT),
    ]
    for bx, by, bc in blossoms:
        cv.px(bx, by, bc)

    # Seal any 1px enclosed gap between scalloped vine edge and timber beam/parapet
    for y in range(1, cv.h - 1):
        for x in range(1, cv.w - 1):
            if cv.arr[y, x, 3] == 0:
                n_op = (
                    (cv.arr[y - 1, x, 3] == 255)
                    + (cv.arr[y + 1, x, 3] == 255)
                    + (cv.arr[y, x - 1, 3] == 255)
                    + (cv.arr[y, x + 1, 3] == 255)
                )
                if n_op >= 3 and y <= 11:
                    cv.px(x, y, C_GRN_0)

    return cv.to_overlay_image()


def _paint_parasol(
    cv: GridCanvas,
    cx: float,
    top_y: int,
    rx: float,
    ry: float,
    stripe_a: tuple[tuple[int, int, int, int], tuple[int, int, int, int]],
    stripe_b: tuple[tuple[int, int, int, int], tuple[int, int, int, int]],
    table_y: int,
) -> None:
    """Paint one 3/4 octagonal café umbrella + round bistro table & teacups."""
    tx = int(round(cx))
    # Table cast shadow on roof slab
    cv.hline(tx - 6, tx + 7, table_y + 5, C_IRON_0)
    cv.hline(tx - 5, tx + 6, table_y + 4, C_IRON_1)
    # Wrought-iron pedestal leg
    cv.vline(tx, table_y + 1, table_y + 4, C_IRON_0)
    cv.vline(tx - 1, table_y + 3, table_y + 4, C_IRON_2)
    cv.hline(tx - 2, tx + 2, table_y + 4, C_IRON_1)
    # Round sunlit marble/oak bistro tabletop (`tx-5..tx+5, table_y-2..table_y+1`)
    cv.hline(tx - 4, tx + 4, table_y - 2, C_WHITE)
    cv.rect(tx - 5, table_y - 1, tx + 5, table_y, C_PEARL)
    cv.hline(tx - 4, tx + 4, table_y + 1, C_SAND_MD)
    # Porcelain teacups & golden pastry plate on table
    cv.px(tx - 3, table_y - 1, C_WHITE)
    cv.px(tx - 2, table_y - 1, C_TEAL_HI)
    cv.px(tx + 2, table_y - 1, C_GOLD)
    cv.px(tx + 3, table_y - 1, C_WHITE)

    # Central brass/oak umbrella pole from canopy down into table center
    pole_top = int(top_y + ry * 2)
    cv.vline(tx, pole_top, table_y - 1, C_WOOD_2)
    cv.vline(tx - 1, pole_top, table_y - 1, C_OAK_SUN)

    # 3/4 Octagonal Striped Parasol Canopy
    cy = top_y + ry
    for y in range(top_y, int(top_y + ry * 2 + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            d = dx * dx + dy * dy
            if d <= 1.0:
                ang = math.atan2(dy, dx)
                sector = int(math.floor((ang + math.pi) / (math.pi / 4.0))) % 2
                sunlit = (dx + dy) < 0.15
                c_hi, c_lo = stripe_a if sector == 0 else stripe_b
                col = c_hi if sunlit else c_lo
                if d > 0.82 and dy > 0.25:
                    col = C_GOLD_SOFT if sector == 0 else c_lo
                cv.px(x, y, col)
    # Scalloped valance shadow edge + brass finial tip
    for x in range(tx - int(rx) + 1, tx + int(rx)):
        cv.px(x, int(top_y + ry * 2 + 1), C_IRON_1 if x % 2 == 0 else C_WOOD_2)
    cv.px(tx, top_y - 1, C_GOLD)
    cv.px(tx - 1, top_y, C_WHITE)


def _make_roof_cafe_umbrellas_3x2() -> Image.Image:
    """`c41_roof_cafe_umbrellas_3x2`: Tiered rooftop café umbrellas & bistro tables (`3x2`, overlay)."""
    cv = GridCanvas(3, 2)  # 48x32
    # Rear/Left taller burgundy-and-ivory parasol (`cx=14.5, top_y=3`, table at `y=21`)
    _paint_parasol(
        cv,
        cx=14.0,
        top_y=3,
        rx=10.5,
        ry=5.2,
        stripe_a=(C_RED_HI, C_RED_2),
        stripe_b=(C_WHITE, C_PEARL),
        table_y=21,
    )
    # Front/Right stepped coastal-indigo-and-cream parasol (`cx=33.5, top_y=6`, table at `y=24`)
    _paint_parasol(
        cv,
        cx=33.5,
        top_y=6,
        rx=10.5,
        ry=5.2,
        stripe_a=(C_BLUE_HI, C_INDIGO),
        stripe_b=(C_WHITE, C_GOLD_SOFT),
        table_y=24,
    )
    # Petite terracotta flower pot accent between tables (`x=23..25, y=24..28`)
    cv.hline(23, 26, 29, C_IRON_0)
    cv.rect(23, 26, 25, 28, C_TERRA_HI)
    cv.px(25, 27, C_RED_2)
    cv.px(23, 24, C_GRN_HI)
    cv.px(24, 24, C_GOLD)
    cv.px(24, 25, C_GRN_1)
    cv.px(25, 25, C_GRN_0)
    return cv.to_overlay_image()


def _make_crown_copper_lantern_3x2() -> Image.Image:
    """`c41_crown_copper_lantern_3x2`: Copper cupola skylight lantern (`3x2`, overlay)."""
    cv = GridCanvas(3, 2)  # 48x32

    # 1. Molded dressed-limestone rooftop curb & drop shadow (`x=4..43, y=25..30`)
    cv.hline(5, 44, 30, C_IRON_0)
    cv.vline(44, 15, 30, C_IRON_0)
    cv.rect(4, 25, 43, 29, C_CREAM)
    cv.hline(4, 43, 25, C_WHITE)
    cv.hline(4, 43, 29, C_SLATE_2)
    cv.rect(30, 26, 43, 28, C_ASHLAR_A)

    # 2. Glazed Clerestory Lantern Drum (`x=6..41, y=16..24`) with gilded bronze mullions
    cv.rect(6, 16, 41, 24, C_IRON_1)
    cv.hline(5, 42, 16, C_GOLD_SOFT)
    cv.hline(6, 41, 24, C_BRZ_MD)
    # Six glowing clerestory skylight bays across `x=8..39`
    bay_xs = [(8, 11), (13, 16), (18, 22), (25, 29), (31, 34), (36, 39)]
    for idx, (bx0, bx1) in enumerate(bay_xs):
        cv.vline(bx0 - 1, 17, 23, C_GOLD if idx < 4 else C_BRZ_MD)
        for y in range(17, 24):
            for x in range(bx0, bx1 + 1):
                if idx in (2, 3) and y >= 19:
                    # Warm golden interior chandelier glow in central bays
                    col = C_WHITE if (x == bx0 and y == 19) else (C_GOLD_SOFT if y <= 21 else C_GOLD)
                else:
                    # Crisp sapphire/indigo architectural sky reflection
                    col = C_WHITE if (x == bx0 and y == 18) else (
                        C_GLASS_LT if (x - bx0 + y - 17) <= 2 else (C_BLUE_MD if y <= 20 else C_INDIGO)
                    )
                cv.px(x, y, col)

    # 3. True 3/4 Verdigris-Copper Ribbed Cupola Roof (`x=5..42, y=7..15`) — broad horizontal ridge!
    for y in range(7, 16):
        t = (y - 7) / 8.0
        inset = int(round((1.0 - math.pow(t, 0.72)) * 9.0))
        xl, xr = 5 + inset, 42 - inset
        for x in range(xl, xr + 1):
            u = (x - xl) / max(1.0, float(xr - xl))
            is_rib = x in (xl, xr) or abs(u - 0.28) < 0.04 or abs(u - 0.5) < 0.035 or abs(u - 0.72) < 0.04
            if y == 15:
                col = C_GOLD_SOFT if u < 0.45 else (C_GOLD if u < 0.75 else C_BRZ_MD)
            elif x == xr:
                col = C_IRON_0
            elif is_rib:
                col = C_GOLD_SOFT if u < 0.4 else (C_GOLD if u < 0.72 else C_BRZ_MD)
            else:
                if u < 0.33:
                    col = C_TEAL_HI if (x + y) % 3 != 0 else C_GRN_4
                elif u < 0.65:
                    col = C_PAT_MD if (x + y) % 2 == 0 else C_GRN_1
                else:
                    col = C_TEAL_DK if (x + y) % 2 == 0 else C_SLATE_DK
            cv.px(x, y, col)

    # 4. Gilded Bronze Ridge Crest & Weather-Orb Finial (`x=19..28, y=1..6`)
    cv.hline(15, 32, 6, C_GOLD_SOFT)
    cv.hline(21, 26, 5, C_BRZ_MD)
    cv.rect(22, 3, 25, 4, C_GOLD)
    cv.px(22, 3, C_WHITE)
    cv.px(23, 1, C_WHITE)
    cv.px(24, 1, C_GOLD_SOFT)
    cv.hline(23, 24, 2, C_GOLD)

    return cv.to_overlay_image()


def _make_win_corner_balcony_2w() -> Image.Image:
    """`c41_win_corner_balcony_2w`: Ornate corbelled stone-and-timber balcony window (`2x2`, overlay)."""
    cv = GridCanvas(2, 2)  # 32x32

    # 1. Carved Seasoned-Oak & Limestone Hood Architrave (`x=3..28, y=2..5`)
    cv.hline(3, 28, 2, C_WHITE)
    cv.hline(3, 28, 3, C_LIMESTONE)
    cv.hline(4, 27, 4, C_OAK_SUN)
    cv.hline(4, 27, 5, C_WOOD_2)
    cv.vline(29, 3, 27, C_IRON_0)

    # 2. Twin Warm-Lit French Casement Doors (`x=5..26, y=6..20`)
    cv.rect(5, 6, 26, 20, C_WOOD_2)
    cv.vline(5, 6, 20, C_CREAM)
    cv.vline(26, 6, 20, C_STONE_MD)
    # Left & Right glazed French door leaves (`x=7..14` & `x=17..24`, `y=7..19`)
    for lx0, lx1 in ((7, 14), (17, 24)):
        for y in range(7, 20):
            for x in range(lx0, lx1 + 1):
                if y in (11, 15) or x == lx0 + 3:
                    col = C_WOOD_3
                elif y <= 10:
                    col = C_WHITE if (x == lx0 and y == 7) else (C_GOLD_SOFT if (x + y) % 2 == 0 else C_GOLD)
                else:
                    col = C_GOLD if y <= 14 else C_AMBER
                cv.px(x, y, col)
    # Central timber mullion (`x=15..16`)
    cv.vline(15, 6, 20, C_OAK_SUN)
    cv.vline(16, 6, 20, C_WOOD_1)

    # 3. Projecting Wrought-Iron & Timber Balustrade + Blooming Flower Boxes (`x=2..29, y=17..23`)
    cv.hline(2, 29, 17, C_GOLD_SOFT)
    cv.hline(2, 29, 18, C_OAK_SUN)
    for bx in range(3, 29):
        if bx % 3 == 0:
            cv.vline(bx, 19, 22, C_IRON_0)
            if bx + 1 <= 28:
                cv.px(bx + 1, 20, C_GOLD)
    # Twin flower boxes (`x=4..11` & `x=20..27`, `y=20..22`) with crimson/gold blossoms
    for fx0 in (4, 20):
        cv.rect(fx0, 21, fx0 + 7, 22, C_TERRA_HI)
        for dx in range(8):
            cv.px(fx0 + dx, 20, C_GRN_HI if dx % 2 == 0 else C_GRN_1)
        cv.px(fx0 + 1, 19, C_RUBY)
        cv.px(fx0 + 3, 19, C_GOLD)
        cv.px(fx0 + 5, 19, C_WHITE)
        cv.px(fx0 + 6, 20, C_RED_HI)

    # 4. Molded Limestone Balcony Slab (`y=23..25`) + Carved Stone Corbel Brackets (`y=26..30`)
    cv.hline(2, 29, 23, C_WHITE)
    cv.hline(2, 29, 24, C_LIMESTONE)
    cv.hline(3, 28, 25, C_STONE_MD)
    cv.hline(4, 28, 26, C_IRON_0)
    for cx0 in (5, 15, 24):
        cv.rect(cx0, 26, cx0 + 2, 29, C_CREAM)
        cv.vline(cx0 + 2, 26, 29, C_STONE_MD)
        cv.px(cx0 + 3, 27, C_IRON_0)
        cv.px(cx0 + 1, 30, C_IRON_1)

    return cv.to_overlay_image()


def _make_addon_courtyard_fountain_2x2() -> Image.Image:
    """`c41_addon_courtyard_fountain_2x2`: Sculpted sandstone courtyard fountain basin (`2x2`, overlay)."""
    cv = GridCanvas(2, 2)  # 32x32
    cx, cy = 15.5, 21.0

    # 1. Stepped octagonal warm-sandstone & cream-marble basin (`x=2..29, y=13..29`) + shadow (`y=30`)
    for y in range(13, 31):
        for x in range(2, 30):
            dx = (x - cx) / 13.2
            dy = (y - cy) / 8.0
            d = abs(dx) * 0.32 + math.hypot(dx, dy) * 0.78
            if 0.96 < d <= 1.10 and y >= 21:
                cv.px(x, min(30, y + 1), C_IRON_0 if dy > 0.45 else C_SAND_DK)
            if d <= 0.98:
                if d >= 0.70:
                    if dy < -0.30 and dx < 0.25:
                        col = C_WHITE
                    elif dx < -0.30:
                        col = C_SAND_SUN
                    elif dy > 0.50 and dx > 0.15:
                        col = C_SAND_SHD
                    else:
                        col = C_LIMESTONE if (x + y) % 2 == 0 else C_SAND_LT
                else:
                    # Sparkling turquoise & cobalt fountain water ripples
                    r_in = math.hypot((x - cx) / 7.5, (y - cy) / 4.5)
                    if 0.48 <= r_in <= 0.66 and (x + y) % 2 == 0:
                        col = C_WHITE if x < 16 else C_GLASS_LT
                    elif (x + y) % 4 == 0:
                        col = C_TEAL_HI
                    elif dy < 0:
                        col = C_BLUE_HI
                    else:
                        col = C_BLUE_MD if (x + y) % 2 == 0 else C_INDIGO
                cv.px(x, y, col)

    # 2. Central Sculpted Sandstone Pillar & Gilded Bronze Lotus Spout (`x=12..19, y=7..20`)
    for y in range(11, 21):
        cv.px(14, y, C_WHITE)
        cv.px(15, y, C_SAND_SUN)
        cv.px(16, y, C_SAND_MD)
        cv.px(17, y, C_SAND_DK)
    # Upper gilded bronze lotus bowl (`x=10..21, y=9..11`)
    cv.hline(11, 20, 9, C_GOLD_SOFT)
    cv.hline(10, 21, 10, C_GOLD)
    cv.hline(11, 20, 11, C_BRZ_MD)
    # Cascading silver-white water arcs (`y=10..19`) + top sparkling water jet (`y=3..8`)
    for wx in (11, 20):
        for wy in range(11, 19):
            cv.px(wx, wy, C_WHITE if wy % 2 == 0 else C_GLASS_LT)
    jet = [
        (15, 3, C_WHITE), (16, 3, C_GLASS_LT),
        (14, 4, C_WHITE), (15, 4, C_WHITE), (16, 4, C_TEAL_HI), (17, 4, C_WHITE),
        (13, 5, C_GLASS_LT), (15, 5, C_WHITE), (16, 5, C_WHITE), (18, 5, C_GLASS_LT),
        (15, 6, C_GOLD_SOFT), (16, 6, C_GOLD), (15, 7, C_GOLD), (16, 7, C_BRZ_MD),
        (15, 8, C_GOLD_SOFT), (16, 8, C_GOLD),
    ]
    for jx, jy, jc in jet:
        cv.px(jx, jy, jc)

    return cv.to_overlay_image()


def _make_roof_brass_sundial_2x2() -> Image.Image:
    """`c41_roof_brass_sundial_2x2`: Brass sundial & armillary gnomon on limestone plinth (`2x2`, overlay)."""
    cv = GridCanvas(2, 2)  # 32x32

    # 1. Stepped Carved Limestone Plinth on Flat Roof (`x=6..25, y=18..29`) + shadow (`y=30`)
    cv.hline(7, 26, 30, C_IRON_0)
    cv.vline(26, 22, 30, C_IRON_0)
    # Bottom broader step (`x=6..25, y=26..29`)
    cv.rect(6, 26, 25, 29, C_LIMESTONE)
    cv.hline(6, 25, 26, C_WHITE)
    cv.hline(6, 25, 29, C_SLATE_2)
    cv.rect(18, 27, 25, 28, C_STONE_MD)
    # Molded waist pedestal (`x=9..22, y=19..25`)
    cv.rect(9, 19, 22, 25, C_CREAM)
    cv.hline(8, 23, 19, C_WHITE)
    cv.vline(9, 19, 25, C_WHITE)
    cv.rect(17, 20, 22, 25, C_ASHLAR_A)
    cv.vline(22, 20, 25, C_SLATE_LT)
    # Brass meridian plaque inset on front of plinth (`x=13..18, y=21..23`)
    cv.rect(13, 21, 18, 23, C_BRZ_MD)
    cv.hline(13, 17, 21, C_GOLD_SOFT)
    cv.px(15, 22, C_GOLD)

    # 2. Horizontal Engraved Brass Sundial Dial Plate (`x=7..24, y=13..18`)
    for y in range(13, 19):
        for x in range(7, 25):
            dx = (x - 15.5) / 8.5
            dy = (y - 15.5) / 2.8
            d = math.hypot(dx, dy)
            if d <= 1.05:
                if d >= 0.80:
                    col = C_GOLD_SOFT if dy < 0 else (C_GOLD if dx < 0.3 else C_BRZ_MD)
                else:
                    col = C_PEARL if (x + y) % 2 == 0 else C_SAND_LT
                cv.px(x, y, col)

    # 3. Gleaming Brass Armillary Ring & Angled Solar Gnomon Blade (`x=9..22, y=3..16`)
    for deg in range(0, 360, 8):
        rad = math.radians(deg)
        rx = int(round(15.5 + 6.2 * math.cos(rad)))
        ry = int(round(10.0 + 5.8 * math.sin(rad)))
        col = C_WHITE if (195 <= deg <= 265) else (C_GOLD_SOFT if deg < 180 else C_GOLD)
        cv.px(rx, ry, col)
    # Diagonal polar gnomon arrow pointing skyward (`x=11..20, y=3..16`) + shadow line on dial
    for i in range(12):
        gx = 11 + i * 8 // 11
        gy = 15 - i
        cv.px(gx, gy, C_GOLD_SOFT if i > 6 else C_GOLD)
        cv.px(gx + 1, gy, C_BRZ_MD)
    cv.px(19, 3, C_WHITE)
    cv.px(20, 3, C_GOLD)
    # Crisp gnomon shadow cast on sundial face
    cv.hline(16, 20, 15, C_WOOD_2)

    return cv.to_overlay_image()


def _make_addon_stained_transom_2x1() -> Image.Image:
    """`c41_addon_stained_transom_2x1`: Illuminated stained-glass doorway transom fanlight (`2x1`, overlay)."""
    cv = GridCanvas(2, 1)  # 32x16
    cx, cy = 15.5, 14.5

    # Semi-elliptical carved limestone & gilded-lead fanlight arch (`x=2..29, y=2..15`)
    cv.hline(2, 29, 15, C_IRON_0)
    cv.hline(2, 29, 14, C_GOLD_SOFT)
    for y in range(2, 14):
        for x in range(2, 30):
            dx = (x - cx) / 13.5
            dy = (y - 14.0) / 11.8
            r = math.hypot(dx, dy)
            if r <= 1.02:
                if r >= 0.82:
                    # Carved cream-limestone archivolt with sunlit upper-left bevel
                    col = C_WHITE if (dx < 0.2 and dy < -0.3) else (C_CREAM if dx < 0.4 else C_STONE_MD)
                elif 0.73 <= r < 0.82:
                    col = C_IRON_0
                else:
                    # Radial lead cames dividing glowing stained-glass jewel sectors
                    ang = math.degrees(math.atan2(-dy, dx))  # 0..180
                    is_lead = any(abs(ang - a) < 5.5 for a in (36.0, 72.0, 108.0, 144.0)) or (0.36 <= r <= 0.43)
                    if r <= 0.24:
                        col = C_WHITE if r <= 0.14 else C_GOLD
                    elif is_lead:
                        col = C_IRON_0
                    else:
                        sec = int(ang // 36.0) % 5
                        if sec in (0, 4):
                            col = C_TEAL_HI if r < 0.58 else C_BLUE_HI
                        elif sec in (1, 3):
                            col = C_RUBY if r > 0.52 else C_RED_HI
                        else:
                            col = C_WHITE if r < 0.52 else C_GOLD
                cv.px(x, y, col)
    # Central keystone crest at apex (`x=14..17, y=1..3`)
    cv.rect(14, 1, 17, 3, C_WHITE)
    cv.vline(17, 1, 3, C_STONE_MD)
    cv.px(15, 2, C_GOLD)
    cv.px(16, 2, C_GOLD_SOFT)

    return cv.to_overlay_image()


def author_c41_parts() -> list[Path]:
    """Author and strictly validate all 9 `c41_*` signature finale parts."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    specs: list[tuple[str, Image.Image, bool]] = [
        ("c41_slab_sandstone_1x1.png", _make_slab_sandstone_1x1(), True),
        ("c41_sandstone_cornice_1x1.png", _make_sandstone_cornice_1x1(), True),
        ("c41_roof_pergola_vines_3x2.png", _make_roof_pergola_vines_3x2(), False),
        ("c41_roof_cafe_umbrellas_3x2.png", _make_roof_cafe_umbrellas_3x2(), False),
        ("c41_crown_copper_lantern_3x2.png", _make_crown_copper_lantern_3x2(), False),
        ("c41_win_corner_balcony_2w.png", _make_win_corner_balcony_2w(), False),
        ("c41_addon_courtyard_fountain_2x2.png", _make_addon_courtyard_fountain_2x2(), False),
        ("c41_roof_brass_sundial_2x2.png", _make_roof_brass_sundial_2x2(), False),
        ("c41_addon_stained_transom_2x1.png", _make_addon_stained_transom_2x1(), False),
    ]
    saved: list[Path] = []
    for fname, im, chk_dark in specs:
        saved.append(save_verified_part(im, PARTS_DIR / fname, check_dark0=chk_dark))
    return saved


# =============================================================================
# PART B — ASSEMBLE 10 FLAGSHIP FLAT-ROOF & STEPPED-MASS MASTERPIECES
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
    terracotta_parapet: bool = False,
    marble_parapet: bool = False,
) -> list[dict[str, Any]]:
    """Stamp a crisp stone/marble/terracotta-parapet flat-roof volume (`x0..x0+w-1`, `y_north..y_north+deck_rows`)."""
    assert w >= 2 and deck_rows >= 1
    x1 = x0 + w - 1
    y_south = y_north + deck_rows
    n_mid = (
        "c19_parapet_marble_n"
        if marble_parapet
        else ("c13_parapet_terracotta_n" if terracotta_parapet else "rd_parapet_north_m_1x1")
    )
    s_mid = (
        "c19_parapet_marble_s"
        if marble_parapet
        else ("c13_parapet_terracotta_s" if terracotta_parapet else "rd_parapet_south_m_1x1")
    )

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


def _sandstone_cornice_span(x0: int, y: int, w: int) -> list[dict[str, Any]]:
    return [{"part": "c41_sandstone_cornice_1x1", "x": cx, "y": y} for cx in range(x0, x0 + w)]


def _marble_eave_span(x0: int, y: int, w: int) -> list[dict[str, Any]]:
    return [{"part": "c20_marble_eave_1x1", "x": cx, "y": y} for cx in range(x0, x0 + w)]


def _tags(*extra: str) -> list[str]:
    out = list(COMMON_FINALE_TAGS)
    for t in extra:
        if t not in out:
            out.append(t)
    return out


def build_10_signature_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    stone_slabs = ["c11_slab_stone_a", "c11_slab_stone_b"]
    slate_slabs = ["c11_slab_slate_a", "c11_slab_slate_b"]
    copper_slabs = ["c12_roof_copper_flat_a", "c12_roof_copper_flat_b"]
    sandstone_slabs = ["c41_slab_sandstone_1x1", "c11_slab_stone_a"]
    whitewash_slabs = ["c18_slab_whitewash_a", "c18_slab_whitewash_b"]
    marble_slabs = ["c20_slab_marble_a", "c20_slab_marble_b"]
    cobble_slabs = ["rd_cobble_deck_mA", "rd_cobble_deck_mC", "rd_cobble_deck_mB", "rd_cobble_deck_mD"]

    # =========================================================================
    # 01. `c41_sunlit_terrace_inn` — 026-Plus 햇살 테라스 대여관
    #     Flagship "026-Plus" Sunlit Terrace Inn (13x10, large, cat="town")
    #     3-tier stepped half-timber & slate-parapet grand inn:
    #       - Tier 3 Elevated Rear-East Slate Loft (`x=8..11, y=0..4`)
    #       - Tier 2 Recessed East Half-Timber Wing (`x=8..12, y=2..8`, baseline `y=8`)
    #       - Tier 1 Forward West Rooftop-Cafe & Pergola Wing (`x=0..7, y=1..9`, baseline `y=9`)
    # =========================================================================
    b01_stamps: list[dict[str, Any]] = [
        # --- Tier 2 & 3 Recessed East Wing (`x=7..12` tucked behind forward wing, baseline `y=8`) ---
        *_flat_parapet_deck(7, 2, 6, 2, slate_slabs, west_parapet=False, east_parapet=True),
        # Tier 3 Elevated Slate Penthouse Crown (`x=8..11, y=0..3`) rising cleanly above Tier 2
        *_flat_parapet_deck(8, 0, 4, 1, slate_slabs),
        {"part": "c11_roof_chimney_flat_1x2", "x": 11, "y": 0},
        {
            "macro": "wall_span",
            "x": 8, "y": 2, "w": 4,
            "left": "ge_wall_stone_l",
            "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"],
            "right": "ge_wall_stone_r",
        },
        {"part": "tc_win_casement_lit_2w", "x": 9, "y": 2},
        *_slate_eave_span(7, 5, 6, right_cap=True),
        {
            "macro": "wall_span",
            "x": 7, "y": 6, "w": 6,
            "left": "tc_wall_stone1f_mA",
            "mids": ["tc_wall_stone1f_mB", "tc_wall_stone1f_mA"],
            "right": "tc_wall_stone1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 6},
        {"part": "c03_win_warm_hearth_2w", "x": 9, "y": 6},
        {"part": "addon_lantern_lit", "x": 11, "y": 6},

        # Opaque backing behind forward wing's right 2px quoin margin (`x=7`)
        {"part": "bg_wall_slate1f_mA", "x": 7, "y": 5},

        # --- Tier 1 Forward West 8w Sunlit Pergola & Cafe Terrace Wing (`x=0..7, y=1..9`, baseline `y=9`!) ---
        *_flat_parapet_deck(0, 1, 8, 2, cobble_slabs),
        {"part": "c41_roof_pergola_vines_3x2", "x": 1, "y": 1},
        {"part": "c41_roof_cafe_umbrellas_3x2", "x": 4, "y": 1},
        *_slate_eave_span(0, 4, 8, right_cap=True),
        {
            "macro": "wall_span",
            "x": 0, "y": 5, "w": 8,
            "left": "tc_wall_timber2f_l",
            "mids": ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB"],
            "right": "tc_wall_timber2f_r",
        },
        {"part": "c41_win_corner_balcony_2w", "x": 1, "y": 5},
        {"part": "c15_addon_lantern_string_2x1", "x": 3, "y": 5},
        {"part": "tc_win_flowerbox_lit_2w", "x": 5, "y": 5},
        {
            "macro": "band_span",
            "x": 0, "y": 7, "w": 8,
            "left": "tc_band_oak_l",
            "mids": ["tc_band_oak_m"],
            "right": "tc_band_oak_r",
        },
        {"part": "c41_addon_stained_transom_2x1", "x": 3, "y": 7},
        {
            "macro": "wall_span",
            "x": 0, "y": 8, "w": 8,
            "left": "tc_wall_stone1f_l",
            "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"],
            "right": "tc_wall_stone1f_r",
        },
        {"part": "c03_addon_lantern_post_1x2", "x": 0, "y": 8},
        {"part": "tc_win_leaded_tavern_2w", "x": 1, "y": 8},
        {"part": "cavity_double_2x2", "x": 3, "y": 8},
        {"part": "c03_win_warm_hearth_2w", "x": 5, "y": 8},
        {"part": "c03_sign_inn_bed_1x1", "x": 2, "y": 7},
    ]
    buildings.append({
        "id": "c41_sunlit_terrace_inn",
        "name": "026-Plus 햇살 테라스 대여관",
        "enName": "Flagship 026-Plus Sunlit Terrace Inn",
        "description": "덩굴 페르골라와 루프탑 카페 파라솔이 어우러진 2층 석조 테라스 본채 뒤로, 한 칸 물러난 반목조 객실동과 3단 청석 펜트하우스가 계단식 입체감을 이루는 026-Plus 플래그십 대여관.",
        "cat": "town",
        "interior": ["inn", "tavern", "inn_room"],
        "tags": _tags(
            "여관", "대여관", "루프탑여관", "테라스여관", "주점", "페르골라", "026",
            "inn", "terrace-inn", "rooftop-cafe", "tavern", "pergola", "three-tier",
        ),
        "width": 13,
        "height": 10,
        "stamps": b01_stamps,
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
    # 02. `c41_sandstone_courtyard_villa` — 사암 중정 분수 미니멀 별장
    #     Minimalist Sandstone Courtyard Villa (12x10, large, cat="town")
    #     Sun-drenched U-courtyard home:
    #       - Recessed Central 2F Sandstone Hall (`x=3..8, y=0..7`, door `dy=7`)
    #       - Forward Twin 1F Sandstone Parapet Wings (`x=0..2` & `x=9..11`, baseline `y=9`, +2 tiles south!)
    #       - Walkable paved U-courtyard (`x=3..8, y=8..9`) with `c41_addon_courtyard_fountain_2x2`
    # =========================================================================
    b02_stamps: list[dict[str, Any]] = [
        # --- Recessed Central 2F Sandstone Hall (`x=2..9` backing, visible `x=3..8`, baseline `y=7`) ---
        *_flat_parapet_deck(2, 0, 8, 2, sandstone_slabs, west_parapet=True, east_parapet=True, terracotta_parapet=True),
        {"part": "c11_roof_skylight_2x1", "x": 5, "y": 1},
        {"part": "c20_roof_cypress_urn_1x2", "x": 3, "y": 0},
        {"part": "c20_roof_cypress_urn_1x2", "x": 8, "y": 0},
        *_sandstone_cornice_span(2, 3, 8),
        {
            "macro": "wall_span",
            "x": 2, "y": 4, "w": 8,
            "left": "cf_wall_sandstone_mA",
            "mids": ["cf_wall_sandstone_mB", "cf_wall_sandstone_mA"],
            "right": "cf_wall_sandstone_mB",
        },
        {"part": "c41_win_corner_balcony_2w", "x": 5, "y": 4},
        {
            "macro": "wall_span",
            "x": 2, "y": 6, "w": 8,
            "left": "cf_wall_sandstone_pmA",
            "mids": ["cf_wall_sandstone_pmB", "cf_wall_sandstone_pmA"],
            "right": "cf_wall_sandstone_pmB",
        },
        {"part": "cavity_arch_2x2", "x": 5, "y": 6},
        {"part": "addon_lantern_lit", "x": 4, "y": 6},
        {"part": "addon_lantern_lit", "x": 7, "y": 6},
        # Crisp courtyard inner-corner AO shadows cast by the two forward wings onto recessed hall
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 6},

        # --- Sunlit Paved Sandstone U-Courtyard (`x=3..8, y=8..9`) ---
        # Central approach `x=5..6` kept completely clear for walkable entrance!
        *[
            {"part": "c41_slab_sandstone_1x1" if (cx + cy) % 2 == 0 else "tc2_courtyard_floor_mA", "x": cx, "y": cy}
            for cy in (8, 9)
            for cx in range(3, 9)
        ],
        {"part": "c41_addon_courtyard_fountain_2x2", "x": 3, "y": 8},
        {"part": "c20_roof_cypress_urn_1x2", "x": 8, "y": 8},

        # --- Forward West 3w Sandstone Wing (`x=0..2, y=3..9`, baseline `y=9`!) ---
        *_flat_parapet_deck(0, 3, 3, 3, sandstone_slabs, terracotta_parapet=True),
        {"part": "c20_roof_cypress_urn_1x2", "x": 1, "y": 3},
        *_sandstone_cornice_span(0, 7, 3),
        {
            "macro": "wall_span",
            "x": 0, "y": 8, "w": 3,
            "left": "cf_wall_sandstone_pl",
            "mids": ["cf_wall_sandstone_pmA"],
            "right": "cf_wall_sandstone_pr",
        },
        {"part": "cf_win_sandstone_2w", "x": 0, "y": 8},

        # --- Forward East 3w Sandstone Wing (`x=9..11, y=3..9`, baseline `y=9`!) ---
        *_flat_parapet_deck(9, 3, 3, 3, sandstone_slabs, terracotta_parapet=True),
        {"part": "c20_roof_cypress_urn_1x2", "x": 10, "y": 3},
        *_sandstone_cornice_span(9, 7, 3),
        {
            "macro": "wall_span",
            "x": 9, "y": 8, "w": 3,
            "left": "cf_wall_sandstone_pl",
            "mids": ["cf_wall_sandstone_pmB"],
            "right": "cf_wall_sandstone_pr",
        },
        {"part": "cf_win_sandstone_2w", "x": 10, "y": 8},
    ]
    buildings.append({
        "id": "c41_sandstone_courtyard_villa",
        "name": "사암 중정 분수 미니멀 별장",
        "enName": "Minimalist Sandstone Courtyard Villa",
        "description": "따뜻한 꿀빛 사암 슬래브와 치장 코니스·사이프러스 화분을 얹은 좌우 전진 익랑이 햇살 가득한 U자 중정과 조각 분수대를 감싸 안는 미니멀 사암 별장.",
        "cat": "town",
        "interior": ["house", "living"],
        "tags": _tags(
            "별장", "저택", "민가", "주택", "사암별장", "중정주택", "분수중정", "미니멀",
            "villa", "house", "sandstone-villa", "courtyard-home", "fountain", "minimalist",
        ),
        "width": 12,
        "height": 10,
        "stamps": b02_stamps,
        "doorEvents": [
            {
                "x": 5, "y": 6, "w": 2, "h": 2,
                "cavity": "cavity_arch_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    # =========================================================================
    # 03. `c41_watchmaker_automaton_shop` — 시계·오토마톤 정밀 양품점
    #     Watchmaker & Automaton Boutique (7x8, medium, cat="town")
    #     Compact 7x8 crisp stepped brick-and-limestone boutique:
    #       - Forward Left 4w Limestone Sundial Showcase (`x=0..3`, baseline `y=7`)
    #       - Recessed Right 3w Stepped Brick Clockwork Annex (`x=4..6`, baseline `y=6`, -1 tile north!)
    # =========================================================================
    b03_stamps: list[dict[str, Any]] = [
        # --- Recessed Right 3w Taller Brick Clockwork Wing (`x=3..6` tucked behind, baseline `y=6`) ---
        *_flat_parapet_deck(3, 0, 4, 1, slate_slabs, west_parapet=False, east_parapet=True),
        {"part": "c11_roof_hatch_1x1", "x": 5, "y": 0},
        *_slate_eave_span(3, 2, 4, right_cap=True),
        {
            "macro": "wall_span",
            "x": 3, "y": 3, "w": 4,
            "left": "bg_wall_brick2f_mA",
            "mids": ["bg_wall_brick2f_mB", "bg_wall_brick2f_mA"],
            "right": "bg_wall_brick2f_r",
        },
        {"part": "c07_clockface_2x2", "x": 4, "y": 3},
        {
            "macro": "wall_span",
            "x": 3, "y": 5, "w": 4,
            "left": "bg_wall_slate1f_mA",
            "mids": ["bg_wall_slate1f_mB", "bg_wall_slate1f_mA"],
            "right": "bg_wall_slate1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 3},
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 5},
        {"part": "bg_win_merchant_1w", "x": 5, "y": 5},

        # --- Forward Left 4w Limestone Boutique & Brass Sundial Roof (`x=0..3, y=2..7`, baseline `y=7`!) ---
        *_flat_parapet_deck(0, 2, 4, 2, stone_slabs),
        {"part": "c41_roof_brass_sundial_2x2", "x": 1, "y": 1},
        *_sandstone_cornice_span(0, 5, 4),
        {
            "macro": "wall_span",
            "x": 0, "y": 6, "w": 4,
            "left": "ge_wall_plinth_l",
            "mids": ["ge_wall_plinth_m"],
            "right": "ge_wall_plinth_r",
        },
        {"part": "c02_win_tailor_display_2w", "x": 0, "y": 6},
        {"part": "cavity_single_1x2", "x": 2, "y": 6},
        {"part": "c16_sign_gear_1x1", "x": 3, "y": 6},
        {"part": "c15_addon_bistro_awning_2x1", "x": 0, "y": 5},
    ]
    buildings.append({
        "id": "c41_watchmaker_automaton_shop",
        "name": "시계·오토마톤 정밀 양품점",
        "enName": "Watchmaker & Automaton Boutique",
        "description": "조각 석조 좌대 위 황동 해시계·혼천의가 빛나는 다듬돌 평지붕 쇼룸과 한 칸 뒤로 솟은 시계탑 문자판 적벽돌 공방이 맞물린 정밀 시계·오토마톤 전문 상점.",
        "cat": "town",
        "interior": ["shop", "workshop"],
        "tags": _tags(
            "상점", "시계방", "시계상점", "오토마톤", "정밀공방", "해시계", "태엽",
            "shop", "watchmaker", "clockmaker", "automaton", "boutique", "sundial",
        ),
        "width": 7,
        "height": 8,
        "stamps": b03_stamps,
        "doorEvents": [
            {
                "x": 2, "y": 6, "w": 1, "h": 2,
                "cavity": "cavity_single_1x2",
                "doorClosed": "door_oak_single_f0",
                "doorStrip": "door_oak_single_strip",
            },
        ],
    })

    # =========================================================================
    # 04. `c41_rooftop_botanist_atelier` — 옥상정원 식물학자 아틀리에
    #     Rooftop-Garden Botanist's Atelier (11x9, large, cat="town")
    #     2-tier flat-roof limestone studio:
    #       - Forward West 7w Rooftop Pergola-Vine Botanical Studio (`x=0..6`, baseline `y=8`)
    #       - Recessed East 4w Glass-Clerestory Herbarium Wing (`x=7..10`, baseline `y=7`)
    # =========================================================================
    b04_stamps: list[dict[str, Any]] = [
        # --- Recessed East 4w 2F Glass-Clerestory Herbarium (`x=6..10` tucked behind, baseline `y=7`) ---
        *_flat_parapet_deck(6, 0, 5, 1, copper_slabs, west_parapet=False, east_parapet=True),
        {"part": "c14_roof_green_skylight_2x2", "x": 8, "y": 0},
        *_sandstone_cornice_span(6, 2, 5),
        {
            "macro": "wall_span",
            "x": 6, "y": 3, "w": 5,
            "left": "rd_clerestory_wall_mA",
            "mids": ["rd_clerestory_wall_mB", "rd_clerestory_wall_mA"],
            "right": "rd_clerestory_wall_r",
        },
        {"part": "rd_win_clerestory_lantern_2w", "x": 8, "y": 3},
        {
            "macro": "band_span",
            "x": 6, "y": 5, "w": 5,
            "left": "ge_band_stone_m",
            "mids": ["ge_band_stone_m"],
            "right": "ge_band_stone_r",
        },
        {
            "macro": "wall_span",
            "x": 6, "y": 6, "w": 5,
            "left": "ge_wall_plinth_m",
            "mids": ["ge_wall_plinth_m"],
            "right": "ge_wall_plinth_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 3},
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 6},
        {"part": "ci_win_green_flowerbox_2w", "x": 8, "y": 6},

        # --- Forward West 7w Limestone Rooftop-Garden Studio (`x=0..6, y=2..8`, baseline `y=8`!) ---
        *_flat_parapet_deck(0, 2, 7, 3, stone_slabs),
        {"part": "c41_roof_pergola_vines_3x2", "x": 1, "y": 2},
        {"part": "c13_roof_potted_herbs_2x1", "x": 4, "y": 4},
        *_sandstone_cornice_span(0, 6, 7),
        {
            "macro": "wall_span",
            "x": 0, "y": 7, "w": 7,
            "left": "ge_wall_plinth_l",
            "mids": ["ge_wall_plinth_m"],
            "right": "ge_wall_plinth_r",
        },
        {"part": "mc_addon_ivy_wall_1x2", "x": 0, "y": 7},
        {"part": "ci_win_green_flowerbox_2w", "x": 1, "y": 7},
        {"part": "cavity_arch_2x2", "x": 3, "y": 7},
        {"part": "c05_sign_potion_1x1", "x": 5, "y": 7},
        {"part": "c05_addon_herb_planters_2x1", "x": 5, "y": 8},
    ]
    buildings.append({
        "id": "c41_rooftop_botanist_atelier",
        "name": "옥상정원 식물학자 아틀리에",
        "enName": "Rooftop-Garden Botanist's Atelier",
        "description": "푸른 덩굴 페르골라와 약초 화분이 만발한 석회암 평지붕 작업실 옆으로, 3/4 고측창 온실 채광창을 갖춘 후면 표본실이 한 칸 물러나 조화를 이루는 식물학자·약초사 아틀리에.",
        "cat": "town",
        "interior": ["apothecary", "study"],
        "tags": _tags(
            "약초원", "약방", "식물학자", "온실", "옥상정원", "아틀리에", "연금술",
            "apothecary", "botanist", "herbarium", "rooftop-garden", "clerestory", "atelier",
        ),
        "width": 11,
        "height": 9,
        "stamps": b04_stamps,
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
    # 05. `c41_harbour_rooftop_teahouse` — 항구 루프탑 전망 다원
    #     Harbourfront Rooftop Tea-House (10x9, large, cat="harbour")
    #     Whitewashed coastal flat-roof pavilion:
    #       - Forward West 6w Coastal Umbrella Tea Deck (`x=0..5`, baseline `y=8`)
    #       - Recessed East 4w Sea-Breeze Lookout Salon (`x=6..9`, baseline `y=7`)
    # =========================================================================
    b05_stamps: list[dict[str, Any]] = [
        # --- Recessed East 4w 2F Whitewashed Sea-Lookout Salon (`x=5..9` tucked behind, baseline `y=7`) ---
        *_flat_parapet_deck(5, 0, 5, 1, whitewash_slabs, west_parapet=False, east_parapet=True, marble_parapet=True),
        {"part": "c18_roof_sail_skylight_3x1", "x": 6, "y": 1},
        *_marble_eave_span(5, 2, 5),
        {
            "macro": "wall_span",
            "x": 5, "y": 3, "w": 5,
            "left": "c26_wall_stucco_m",
            "mids": ["c26_wall_stucco_m"],
            "right": "c26_wall_stucco_r",
        },
        {"part": "c18_win_blue_shutter_2w", "x": 7, "y": 3},
        *_sandstone_cornice_span(5, 5, 5),
        {
            "macro": "wall_span",
            "x": 5, "y": 6, "w": 5,
            "left": "c26_wall_stucco_m",
            "mids": ["c26_wall_stucco_m"],
            "right": "c26_wall_stucco_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 3},
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 6},
        {"part": "c18_win_blue_shutter_2w", "x": 7, "y": 6},

        # --- Forward West 6w Coastal Rooftop-Umbrella Pavilion (`x=0..5, y=2..8`, baseline `y=8`!) ---
        *_flat_parapet_deck(0, 2, 6, 3, whitewash_slabs, marble_parapet=True),
        {"part": "c41_roof_cafe_umbrellas_3x2", "x": 1, "y": 2},
        {"part": "c20_roof_cypress_urn_1x2", "x": 4, "y": 3},
        *_marble_eave_span(0, 6, 6),
        {"part": "c06_addon_market_awning_4x1", "x": 1, "y": 6},
        {
            "macro": "wall_span",
            "x": 0, "y": 7, "w": 6,
            "left": "c26_wall_stucco_l",
            "mids": ["c26_wall_stucco_m"],
            "right": "c26_wall_stucco_r",
        },
        {"part": "c18_addon_buoy_ropes_1x2", "x": 0, "y": 7},
        {"part": "c15_sign_teacup_1x1", "x": 1, "y": 7},
        {"part": "cavity_double_2x2", "x": 2, "y": 7},
        {"part": "c06_win_porthole_1w", "x": 4, "y": 7},
        {"part": "addon_lantern_lit", "x": 5, "y": 7},
    ]
    buildings.append({
        "id": "c41_harbour_rooftop_teahouse",
        "name": "항구 루프탑 전망 다원",
        "enName": "Harbourfront Rooftop Tea-House",
        "description": "눈부신 백회 해안 벽체와 청색 덧문 위로 줄무늬 루프탑 파라솔과 돛 천창이 펼쳐지고, 부두 차양 아래 찻잔 간판이 바닷바람에 흔들리는 항구 전망 다원.",
        "cat": "harbour",
        "interior": ["tavern", "inn"],
        "tags": _tags(
            "항구", "찻집", "다원", "루프탑카페", "해안카페", "부두주점", "백회벽",
            "harbour", "teahouse", "coastal", "pavilion", "umbrella-terrace", "sea-view",
        ),
        "width": 10,
        "height": 9,
        "stamps": b05_stamps,
        "doorEvents": [
            {
                "x": 2, "y": 7, "w": 2, "h": 2,
                "cavity": "cavity_double_2x2",
                "doorClosed": "door_tavern_double_f0",
                "doorStrip": "door_tavern_double_strip",
            },
        ],
    })

    # =========================================================================
    # 06. `c41_guildmasters_exchange` — 대길드 교역 총회관
    #     Grand Guildmasters' Exchange (14x10, large, cat="town")
    #     Imposing 14x10 stepped stone-and-timber twin-wing hall:
    #       - Recessed 14w Twin Copper-Flat-Roof Guild Wings (`x=0..13`, baseline `y=8`)
    #       - Forward-Projecting (+1 tile south to `y=9`!) 6w Central Portico (`x=4..9`)
    #         crowned by `c41_crown_copper_lantern_3x2` + `c41_addon_stained_transom_2x1`!
    # =========================================================================
    b06_stamps: list[dict[str, Any]] = [
        # Dark slate backing behind central projecting portico corners (`x=4` & `x=9`)
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 5},
        {"part": "bg_wall_slate1f_mA", "x": 9, "y": 5},
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 8},
        {"part": "bg_wall_slate1f_mA", "x": 9, "y": 8},

        # --- Recessed 14w Twin Stone-and-Timber Guild Wings (`x=0..13, y=2..8`, baseline `y=8`) ---
        *_flat_parapet_deck(0, 2, 14, 1, copper_slabs),
        {"part": "c11_roof_chimney_flat_1x2", "x": 1, "y": 1},
        {"part": "c11_roof_chimney_flat_1x2", "x": 12, "y": 1},
        *_slate_eave_span(0, 4, 14, right_cap=True),
        {
            "macro": "wall_span",
            "x": 0, "y": 5, "w": 14,
            "left": "tc_wall_timber2f_l",
            "mids": ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB"],
            "right": "tc_wall_timber2f_r",
        },
        {"part": "tc_win_twin_post_lit_2w", "x": 1, "y": 5},
        {"part": "tc_win_twin_post_lit_2w", "x": 11, "y": 5},
        {
            "macro": "wall_span",
            "x": 0, "y": 7, "w": 14,
            "left": "ge_wall_plinth_l",
            "mids": ["ge_wall_plinth_m"],
            "right": "ge_wall_plinth_r",
        },
        {"part": "tc2_win_guild_arch_2w", "x": 1, "y": 7},
        {"part": "tc2_win_guild_arch_2w", "x": 11, "y": 7},
        {"part": "c28_sign_crown_ledger_1x1", "x": 3, "y": 7},
        {"part": "c19_sign_scales_law_1x1", "x": 10, "y": 7},

        # Vertical AO shadow seams cast by forward central hall onto recessed wings
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 6},
        {"part": "rd_ao_seam_right_1x2", "x": 10, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 10, "y": 7},

        # --- Forward-Projecting (+1 tile south to `y=9`!) 6w Central Exchange Hall (`x=4..9, y=1..9`) ---
        *_flat_parapet_deck(4, 1, 6, 2, copper_slabs),
        {"part": "c41_crown_copper_lantern_3x2", "x": 5, "y": 0},
        *_sandstone_cornice_span(4, 4, 6),
        {
            "macro": "wall_span",
            "x": 4, "y": 5, "w": 6,
            "left": "ge_wall_stone_l",
            "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"],
            "right": "ge_wall_stone_r",
        },
        {"part": "tc2_banner_guild_1x2", "x": 4, "y": 5},
        {"part": "cg_win_civic_council_2w", "x": 6, "y": 5},
        {"part": "tc2_banner_guild_1x2", "x": 9, "y": 5},
        {
            "macro": "band_span",
            "x": 4, "y": 7, "w": 6,
            "left": "ge_band_stone_l",
            "mids": ["ge_band_stone_m"],
            "right": "ge_band_stone_r",
        },
        {"part": "c41_addon_stained_transom_2x1", "x": 6, "y": 7},
        {
            "macro": "wall_span",
            "x": 4, "y": 8, "w": 6,
            "left": "ge_wall_plinth_l",
            "mids": ["ge_wall_plinth_m"],
            "right": "ge_wall_plinth_r",
        },
        {"part": "ge_portico_col_1x2", "x": 5, "y": 8},
        {"part": "cavity_double_2x2", "x": 6, "y": 8},
        {"part": "ge_portico_col_1x2", "x": 8, "y": 8},
        {"part": "c07_sign_guild_crest_1x1", "x": 4, "y": 8},
        {"part": "addon_lantern_lit", "x": 9, "y": 8},
    ]
    buildings.append({
        "id": "c41_guildmasters_exchange",
        "name": "대길드 교역 총회관",
        "enName": "Grand Guildmasters' Exchange",
        "description": "청록 동판 큐폴라 채광탑과 스테인드글라스 팬라이트를 이고 1칸 전방으로 당당히 돌출한 석조 중앙 열주관 양옆으로 반목조·동판 평지붕 양익이 펼쳐진 대길드 교역 총회관.",
        "cat": "town",
        "interior": ["guild", "library", "great_hall"],
        "tags": _tags(
            "길드", "상인길드", "교역소", "총회관", "거래소", "청동큐폴라", "회의장",
            "guild", "exchange", "guildhall", "commerce-hall", "copper-cupola", "portico",
        ),
        "width": 14,
        "height": 10,
        "stamps": b06_stamps,
        "doorEvents": [
            {
                "x": 6, "y": 8, "w": 2, "h": 2,
                "cavity": "cavity_double_2x2",
                "doorClosed": "door_tavern_double_f0",
                "doorStrip": "door_tavern_double_strip",
            },
        ],
    })

    # =========================================================================
    # 07. `c41_architect_studio_cottage` — 건축가의 소형 스튜디오 주택
    #     Compact 5x7 Architect's Studio Cottage (5x7, small, cat="town")
    #     Razor-clean small flat-roof residence with crisp SD1 stepped massing:
    #       - Recessed 5w Skylit Limestone Drafting Studio (`x=0..4, y=0..5`, baseline `y=5`)
    #         with `c11_roof_skylight_2x1` cleanly inside `x=1..2` (zero parapet overlap!)
    #       - Forward-Projecting (+1 tile south to `y=6`!) 3w Timber-Porch Entry (`x=1..3, y=3..6`)
    # =========================================================================
    timber_slabs = ["c12_roof_timber_flat_a", "c12_roof_timber_flat_b"]
    b07_stamps: list[dict[str, Any]] = [
        # --- Recessed 5w Skylit Limestone Drafting Studio (`x=0..4, y=0..5`, baseline `y=5`) ---
        *_flat_parapet_deck(0, 0, 5, 2, stone_slabs),
        {"part": "c11_roof_skylight_2x1", "x": 1, "y": 1},
        {"part": "c11_roof_hatch_1x1", "x": 3, "y": 1},
        *_slate_eave_span(0, 3, 5, right_cap=True),
        {
            "macro": "wall_span",
            "x": 0, "y": 4, "w": 5,
            "left": "ge_wall_plinth_l",
            "mids": ["ge_wall_plinth_m"],
            "right": "ge_wall_plinth_r",
        },
        {"part": "tc_win_casement_lit_1w", "x": 0, "y": 4},
        {"part": "tc_win_casement_lit_1w", "x": 4, "y": 4},
        # Vertical AO shadow seams cast by forward 3w timber porch onto recessed wings
        {"part": "c12_ao_seam_left_1x3", "x": 0, "y": 3},
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 4},

        # --- Forward-Projecting (+1 tile south to `y=6`!) 3w Timber-Porch Entry (`x=1..3, y=3..6`) ---
        *_flat_parapet_deck(1, 3, 3, 1, timber_slabs, terracotta_parapet=True),
        {
            "macro": "band_span",
            "x": 1, "y": 4, "w": 3,
            "left": "tc_band_oak_l",
            "mids": ["tc_band_oak_m"],
            "right": "tc_band_oak_r",
        },
        {
            "macro": "wall_span",
            "x": 1, "y": 5, "w": 3,
            "left": "ge_wall_plinth_l",
            "mids": ["ge_wall_plinth_m"],
            "right": "ge_wall_plinth_r",
        },
        {"part": "c17_sign_compass_map_1x1", "x": 1, "y": 5},
        {"part": "cavity_single_1x2", "x": 2, "y": 5},
        {"part": "addon_lantern_lit", "x": 3, "y": 5},
    ]
    buildings.append({
        "id": "c41_architect_studio_cottage",
        "name": "건축가의 소형 스튜디오 주택",
        "enName": "Compact Architect's Studio Cottage",
        "description": "5x7 소형 필지 안에서도 철제 유리 천창이 얹힌 석회암 평지붕 제도실 앞으로 참나무 들보 포치 현관이 한 칸 전진해 면도날처럼 정갈한 입체감을 이루는 건축가의 소형 주택.",
        "cat": "town",
        "interior": ["house", "study"],
        "tags": _tags(
            "소형민가", "민가", "주택", "건축가스튜디오", "서재주택", "오두막", "천창주택",
            "small-house", "cottage", "architect-studio", "compact-home", "skylight",
        ),
        "width": 5,
        "height": 7,
        "stamps": b07_stamps,
        "doorEvents": [
            {
                "x": 2, "y": 5, "w": 1, "h": 2,
                "cavity": "cavity_single_1x2",
                "doorClosed": "door_oak_single_f0",
                "doorStrip": "door_oak_single_strip",
            },
        ],
    })

    # =========================================================================
    # 08. `c41_glassblower_jeweler_gallery` — 유리공예·보석 세공 갤러리
    #     Artisan Glassblower's & Jeweler's Gallery (8x8, medium, cat="town")
    #     Stepped brick-and-cream craft hall:
    #       - Forward Left 5w Cream-and-Copper Showcase Gallery (`x=0..4`, baseline `y=7`)
    #       - Recessed Right 3w Brick Glass-Furnace Kiln Wing (`x=5..7`, baseline `y=6`)
    # =========================================================================
    b08_stamps: list[dict[str, Any]] = [
        # --- Recessed Right 3w Brick Kiln & Furnace Wing (`x=4..7` tucked behind, baseline `y=6`) ---
        *_flat_parapet_deck(4, 1, 4, 2, slate_slabs, west_parapet=False, east_parapet=True),
        {"part": "c04_chimney_smokestack_2x2", "x": 5, "y": 0},
        *_terra_eave_span(4, 4, 4, right_cap=True),
        {
            "macro": "wall_span",
            "x": 4, "y": 5, "w": 4,
            "left": "tc2_wall_brick1f_mA",
            "mids": ["tc2_wall_brick1f_mB", "tc2_wall_brick1f_mA"],
            "right": "tc2_wall_brick1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 5},
        {"part": "c04_addon_pottery_kiln_2x2", "x": 6, "y": 5},

        # --- Forward Left 5w Cream-Plaster & Copper Jeweler's Gallery (`x=0..4, y=1..7`, baseline `y=7`!) ---
        *_flat_parapet_deck(0, 1, 5, 2, copper_slabs, terracotta_parapet=True),
        {"part": "c11_roof_skylight_2x1", "x": 1, "y": 2},
        {"part": "c11_roof_hatch_1x1", "x": 3, "y": 2},
        *_sandstone_cornice_span(0, 4, 5),
        {
            "macro": "band_span",
            "x": 0, "y": 5, "w": 5,
            "left": "tc2_frieze_plaster_l",
            "mids": ["tc2_frieze_plaster_mA", "tc2_frieze_plaster_mB"],
            "right": "tc2_frieze_plaster_r",
        },
        {"part": "c15_addon_bistro_awning_2x1", "x": 0, "y": 5},
        {"part": "c41_addon_stained_transom_2x1", "x": 2, "y": 5},
        {
            "macro": "wall_span",
            "x": 0, "y": 6, "w": 5,
            "left": "ge_wall_stone_l",
            "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"],
            "right": "ge_wall_stone_r",
        },
        {"part": "c02_win_tailor_display_2w", "x": 0, "y": 6},
        {"part": "cavity_double_2x2", "x": 2, "y": 6},
        {"part": "c02_sign_jeweler_1x1", "x": 4, "y": 6},
    ]
    buildings.append({
        "id": "c41_glassblower_jeweler_gallery",
        "name": "유리공예·보석 세공 갤러리",
        "enName": "Artisan Glassblower's & Jeweler's Gallery",
        "description": "보석빛 스테인드글라스 팬라이트와 동판 천창이 빛나는 전면 세공 전시관 옆으로, 붉은 벽돌 가마 굴뚝이 솟은 유리 용해로 별채가 한 칸 물러나 맞물린 유리공예·보석 갤러리.",
        "cat": "town",
        "interior": ["smithy", "shop", "workshop"],
        "tags": _tags(
            "보석상", "세공소", "유리공방", "대장간", "공방", "갤러리", "가마굴뚝",
            "jeweler", "glassblower", "smithy", "artisan-gallery", "kiln", "shop",
        ),
        "width": 8,
        "height": 8,
        "stamps": b08_stamps,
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
    # 09. `c41_cliffside_meditation_cloister` — 절벽 성소 명상 회랑원
    #     Cliffside Sanctuary & Meditation Cloister (12x10, large, cat="castle")
    #     Serene symmetrical dressed-limestone flat-roof sanctuary:
    #       - Recessed Central Nave (`x=3..8, y=0..7`, door `dy=7`) with `c19_roof_bell_arch_2x2`
    #       - Forward Twin Cloister Bastion Wings (`x=0..2` & `x=9..11`, baseline `y=9`, +2 tiles south!)
    #       - Paved U-Cloister Sanctuary Court (`x=3..8, y=8..9`)
    # =========================================================================
    b09_stamps: list[dict[str, Any]] = [
        # --- Recessed Central 2F Limestone Sanctuary Nave (`x=2..9` backing, visible `x=3..8`, baseline `y=7`) ---
        *_flat_parapet_deck(2, 1, 8, 1, marble_slabs, marble_parapet=True),
        {"part": "c19_roof_bell_arch_2x2", "x": 5, "y": 0},
        {"part": "c19_roof_temple_brazier_1x2", "x": 3, "y": 0},
        {"part": "c19_roof_temple_brazier_1x2", "x": 8, "y": 0},
        *_marble_eave_span(2, 3, 8),
        {
            "macro": "wall_span",
            "x": 2, "y": 4, "w": 8,
            "left": "sl_wall_ashlar_mA",
            "mids": ["sl_wall_ashlar_mB", "sl_wall_ashlar_mA"],
            "right": "sl_wall_ashlar_mB",
        },
        {"part": "rm_win_rose_oculus_2w", "x": 5, "y": 4},
        {"part": "c41_addon_stained_transom_2x1", "x": 5, "y": 5},
        {
            "macro": "wall_span",
            "x": 2, "y": 6, "w": 8,
            "left": "sl_wall_plinth_m",
            "mids": ["sl_wall_plinth_m"],
            "right": "sl_wall_plinth_m",
        },
        {"part": "rm_cavity_marble_2x2", "x": 5, "y": 6},
        {"part": "c19_sign_hearth_cross_1x1", "x": 4, "y": 6},
        {"part": "addon_lantern_lit", "x": 7, "y": 6},
        # Inner-cloister vertical AO shadow seams
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 6},

        # --- Serene Paved Marble U-Cloister Court (`x=3..8, y=8..9`, central `x=5..6` clear!) ---
        *[
            {"part": "c15_slab_marble_1x1" if (cx + cy) % 2 == 0 else "c19_slab_marble_coffer_1x1", "x": cx, "y": cy}
            for cy in (8, 9)
            for cx in range(3, 9)
        ],
        {"part": "c07_addon_marble_urns_1x2", "x": 3, "y": 8},
        {"part": "c07_addon_marble_urns_1x2", "x": 8, "y": 8},

        # --- Forward West 3w Cloister Wing (`x=0..2, y=3..9`, baseline `y=9`!) ---
        *_flat_parapet_deck(0, 3, 3, 3, marble_slabs, marble_parapet=True),
        {"part": "c20_roof_cypress_urn_1x2", "x": 1, "y": 3},
        {"part": "c11_roof_hatch_1x1", "x": 1, "y": 5},
        *_marble_eave_span(0, 7, 3),
        {
            "macro": "wall_span",
            "x": 0, "y": 8, "w": 3,
            "left": "sl_wall_plinth_l",
            "mids": ["sl_wall_plinth_m"],
            "right": "ge_wall_plinth_r",
        },
        {"part": "sl_win_lancet_stained", "x": 0, "y": 8},

        # --- Forward East 3w Cloister Wing (`x=9..11, y=3..9`, baseline `y=9`!) ---
        *_flat_parapet_deck(9, 3, 3, 3, marble_slabs, marble_parapet=True),
        {"part": "c20_roof_cypress_urn_1x2", "x": 10, "y": 3},
        {"part": "c11_roof_hatch_1x1", "x": 10, "y": 5},
        *_marble_eave_span(9, 7, 3),
        {
            "macro": "wall_span",
            "x": 9, "y": 8, "w": 3,
            "left": "ge_wall_plinth_l",
            "mids": ["sl_wall_plinth_m"],
            "right": "sl_wall_plinth_r",
        },
        {"part": "sl_win_lancet_stained", "x": 10, "y": 8},
    ]
    buildings.append({
        "id": "c41_cliffside_meditation_cloister",
        "name": "절벽 성소 명상 회랑원",
        "enName": "Cliffside Sanctuary & Meditation Cloister",
        "description": "성채 절벽 위 백석 평지붕 종탑 아치와 장미창·스테인드글라스 성소 본당 앞으로 좌우 스테인드글라스 회랑 날개가 2칸 전진해 고요한 대리석 명상 중정을 품은 수도 성소.",
        "cat": "castle",
        "interior": ["chapel", "library"],
        "tags": _tags(
            "성소", "예배당", "수도원", "회랑", "명상원", "성채성당", "종탑",
            "chapel", "cloister", "sanctuary", "monastery", "abbey", "castle-chapel",
        ),
        "width": 12,
        "height": 10,
        "stamps": b09_stamps,
        "doorEvents": [
            {
                "x": 5, "y": 6, "w": 2, "h": 2,
                "cavity": "rm_cavity_marble_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    # =========================================================================
    # 10. `c41_beodeul_plaza_grand_hotel` — 버들 광장 플래그십 그랜드 호텔
    #     Beodeul Grand Plaza Flagship Hotel (15x11, xlarge [165], cat="town")
    #     Featured Animated GIF (`featured_gif_index=9`)!
    #     Crown-jewel 15x11 3-tier stepped urban hotel:
    #       - Tier 3 Central Crown Penthouse (`x=5..9, y=0..3`) + `c41_crown_copper_lantern_3x2`
    #       - Tier 2 Recessed 11w Grand Hotel Body (`x=2..12, y=1..8`, door `dy=8`)
    #         with twin skylights (`c11_roof_skylight_2x1`), intact marble eave & stained transom
    #       - Tier 1 Forward Twin Corner Balcony Pavilions (`x=0..3` & `x=11..14`, baseline `y=10`, +2 tiles south!)
    #         with intact slate eaves, twin `c41_win_corner_balcony_2w` & bistro awnings
    #       - Paved Forecourt Plaza (`x=4..10, y=9..10`) with `c41_addon_courtyard_fountain_2x2`
    # =========================================================================
    b10_stamps: list[dict[str, Any]] = [
        # Opaque stone backing behind Tier 3 step edges (`x=5` & `x=9`)
        {"part": "bg_wall_slate1f_mA", "x": 5, "y": 2},
        {"part": "bg_wall_slate1f_mA", "x": 9, "y": 2},

        # --- Tier 2 Recessed 11w Central Grand Hotel Body (`x=2..12, y=1..8`, baseline `y=8`) ---
        *_flat_parapet_deck(2, 1, 11, 1, marble_slabs, marble_parapet=True),
        {"part": "c11_roof_skylight_2x1", "x": 3, "y": 2},
        {"part": "c11_roof_skylight_2x1", "x": 10, "y": 2},
        *_marble_eave_span(2, 3, 11),
        {
            "macro": "wall_span",
            "x": 2, "y": 4, "w": 11,
            "left": "ge_wall_stone_l",
            "mids": ["rm_wall_marble2f_mA"],
            "right": "ge_wall_stone_r",
        },
        {"part": "c08_win_french_balcony_2w", "x": 4, "y": 4},
        {"part": "sl_win_balustrade_1w", "x": 7, "y": 4},
        {"part": "c08_win_french_balcony_2w", "x": 9, "y": 4},
        {"part": "c20_banner_royal_1x2", "x": 6, "y": 4},
        {"part": "c20_banner_royal_1x2", "x": 8, "y": 4},
        *_sandstone_cornice_span(3, 6, 9),
        {"part": "c41_addon_stained_transom_2x1", "x": 6, "y": 6},
        {
            "macro": "wall_span",
            "x": 3, "y": 7, "w": 9,
            "left": "ge_wall_plinth_l",
            "mids": ["rm_wall_rustic1f_mA"],
            "right": "ge_wall_plinth_r",
        },
        {"part": "ge_portico_col_1x2", "x": 5, "y": 7},
        {"part": "rm_cavity_marble_2x2", "x": 6, "y": 7},
        {"part": "ge_portico_col_1x2", "x": 8, "y": 7},
        {"part": "addon_lantern_lit", "x": 4, "y": 7},
        {"part": "addon_lantern_lit", "x": 9, "y": 7},

        # --- Tier 3 Central Crown Penthouse (`x=5..9, y=0..3`) topped by Copper Lantern ---
        *_flat_parapet_deck(5, 0, 5, 1, copper_slabs),
        {"part": "c41_crown_copper_lantern_3x2", "x": 6, "y": 0},
        {
            "macro": "wall_span",
            "x": 5, "y": 2, "w": 5,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "rm_win_rose_oculus_2w", "x": 6, "y": 2},

        # Vertical AO shadow seams flanking Tier 1 forward wings (`x=4` & `x=10`)
        {"part": "c12_ao_seam_left_1x3", "x": 4, "y": 6},
        {"part": "rd_ao_seam_right_1x2", "x": 10, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 10, "y": 7},

        # --- Grand Plaza Forecourt Courtyard (`x=4..10, y=9..10`, central `x=6..8` open!) ---
        *[
            {"part": "c15_slab_marble_1x1" if (cx + cy) % 2 == 0 else "c41_slab_sandstone_1x1", "x": cx, "y": cy}
            for cy in (9, 10)
            for cx in range(4, 11)
        ],
        {"part": "c41_addon_courtyard_fountain_2x2", "x": 4, "y": 9},
        {"part": "c20_roof_cypress_urn_1x2", "x": 9, "y": 9},
        {"part": "c03_addon_lantern_post_1x2", "x": 10, "y": 9},

        # --- Tier 1 Forward West 4w Corner Balcony Pavilion (`x=0..3, y=3..10`, baseline `y=10`!) ---
        *_flat_parapet_deck(0, 3, 4, 1, slate_slabs),
        {"part": "c11_roof_chimney_flat_1x2", "x": 1, "y": 2},
        *_slate_eave_span(0, 5, 4, right_cap=True),
        {
            "macro": "wall_span",
            "x": 0, "y": 6, "w": 4,
            "left": "ge_wall_stone_l",
            "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"],
            "right": "ge_wall_stone_r",
        },
        {"part": "c41_win_corner_balcony_2w", "x": 1, "y": 6},
        *_sandstone_cornice_span(0, 8, 4),
        {"part": "c15_addon_bistro_awning_2x1", "x": 1, "y": 8},
        {
            "macro": "wall_span",
            "x": 0, "y": 9, "w": 4,
            "left": "ge_wall_plinth_l",
            "mids": ["ge_wall_plinth_m"],
            "right": "ge_wall_plinth_r",
        },
        {"part": "c03_win_warm_hearth_2w", "x": 1, "y": 9},
        {"part": "c03_sign_inn_bed_1x1", "x": 3, "y": 9},

        # --- Tier 1 Forward East 4w Corner Balcony Pavilion (`x=11..14, y=3..10`, baseline `y=10`!) ---
        *_flat_parapet_deck(11, 3, 4, 1, slate_slabs),
        {"part": "c11_roof_chimney_flat_1x2", "x": 13, "y": 2},
        *_slate_eave_span(11, 5, 4, right_cap=True),
        {
            "macro": "wall_span",
            "x": 11, "y": 6, "w": 4,
            "left": "ge_wall_stone_l",
            "mids": ["ge_wall_stone_mB", "ge_wall_stone_mA"],
            "right": "ge_wall_stone_r",
        },
        {"part": "c41_win_corner_balcony_2w", "x": 12, "y": 6},
        *_sandstone_cornice_span(11, 8, 4),
        {"part": "c15_addon_bistro_awning_2x1", "x": 12, "y": 8},
        {
            "macro": "wall_span",
            "x": 11, "y": 9, "w": 4,
            "left": "ge_wall_plinth_l",
            "mids": ["ge_wall_plinth_m"],
            "right": "ge_wall_plinth_r",
        },
        {"part": "c15_sign_music_note_1x1", "x": 11, "y": 9},
        {"part": "c03_win_warm_hearth_2w", "x": 12, "y": 9},
    ]
    buildings.append({
        "id": "c41_beodeul_plaza_grand_hotel",
        "name": "버들 광장 플래그십 그랜드 호텔",
        "enName": "Beodeul Grand Plaza Flagship Hotel",
        "description": "동판 큐폴라 채광탑이 솟은 3단 펜트하우스와 루프탑 파라솔 본관 앞으로 쌍둥이 코너 발코니·줄무늬 차양 익랑이 2칸 전진해 분수 광장을 감싸는 15x11 버들항 최고급 플래그십 그랜드 호텔.",
        "cat": "town",
        "interior": ["inn", "great_hall", "tavern"],
        "tags": _tags(
            "호텔", "그랜드호텔", "대여관", "여관", "광장호텔", "연회장", "발코니", "분수광장",
            "grand-hotel", "hotel", "plaza-hotel", "luxury-inn", "great-hall", "flagship-hotel",
        ),
        "width": 15,
        "height": 11,
        "stamps": b10_stamps,
        "doorEvents": [
            {
                "x": 6, "y": 7, "w": 2, "h": 2,
                "cavity": "rm_cavity_marble_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    return buildings


def main() -> None:
    new_parts = author_c41_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])
    buildings = build_10_signature_buildings()
    pack_doc = emit_pack_outputs(
        "cat41_flatroof_signature_10",
        "026-계보 피날레 시그니처 평지붕·단차 걸작 10종",
        OUT_DIR,
        buildings,
        lib,
        featured_gif_index=9,
    )
    tiers = [f"{b['id']}={b['tier']}({b['width']}x{b['height']},{b['cat']})" for b in pack_doc["buildings"]]
    print(
        f"[cat41_flatroof_signature_10] OK: new_parts={len(new_parts)}, "
        f"types={pack_doc['typesCount']}, unique2LayerTiles={pack_doc['unique2LayerTiles']}, "
        f"pv={pack_doc['pvErrors']}, overlap={pack_doc['overlapErrors']}\n  "
        + "\n  ".join(tiers)
    )


if __name__ == "__main__":
    main()
