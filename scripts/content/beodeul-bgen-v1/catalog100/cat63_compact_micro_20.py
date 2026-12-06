#!/usr/bin/env python3
"""Category 63 (`cat63_compact_micro_20` — 초소형 거리 부스·키오스크·초소·성소·협소가옥 20종) Builder.

Authors 6 brand-new 16px signature modular parts (`c63_*`) locked strictly to the 91-color
`beodeul-city.json` palette (`pv=0`, `av=0`, `#000000=0px`), then assembles EXACTLY 20
genuinely diverse Ultra-Compact `small`/`medium` RPG Street Fillers, Kiosks, Guard Booths,
Shrines & Micro-Cottages (`4×5` to `7×7`) obeying `building-gen-v2` Spatial Depth Laws
(`SD1`–`SD5`) and Mandatory Anti-Prosecutor Zero-Defect Rules:

Part A — 6 Signature `c63_*` Modular Parts:
  1. `c63_addon_newsstand_rack_2x2` (`2x2`)        — striped newsstand newspaper & gazette display rack
  2. `c63_addon_wayside_lantern_niche_2x2` (`2x2`) — carved stone wayside shrine lantern niche & offering
  3. `c63_crown_wooden_dovecote_3x2` (`3x2`)       — miniature wooden dovecote gable turret & carrier pigeons
  4. `c63_win_tollbooth_coin_1w` (`1x2`)           — tiny wrought-iron toll-booth teller & coin window
  5. `c63_addon_cobbler_bench_2x2` (`2x2`)         — leather-awning cobbler repair bench, shoe-last & boots
  6. `c63_addon_iron_flower_canopy_3x1` (`3x1`)    — micro wrought-iron filigree flower kiosk glass canopy

Part B — 20 Distinct Ultra-Compact Micro-Buildings (`4×5` to `7×7`):
  01. `c63_city_gate_sentry_booth`        — 성문 파수꾼 초소 부스 (4×5)
  02. `c63_wayside_stone_shrine`          — 길가 석조 등불 성소 (4×6)
  03. `c63_bridge_toll_collector_hut`     — 교량 통행세 징수 초소 (5×5)
  04. `c63_street_newspaper_kiosk`        — 거리 신문·서적 판매 가판대 (5×6)
  05. `c63_flower_cart_bouquet_booth`     — 거리 꽃수레·부케 화원 부스 (5×6)
  06. `c63_corner_pie_pretzel_stand`      — 모퉁이 파이·프레첼 간식 가판대 (5×6)
  07. `c63_slate_parapet_micro_home`      — 청석 파라펫 초소형 협소주택 (5×7)
  08. `c63_timber_dovecote_courier_hutch` — 목조 비둘기집·파발 전서구 초소 (5×7)
  09. `c63_covered_public_well_house`     — 지붕 달린 마을 공동 우물각 (6×5)
  10. `c63_cobbler_tiny_repair_stall`     — 구두수선공 노점 초소형 공방 (6×6)
  11. `c63_dockside_bait_tackle_hut`      — 부두 낚시미끼·어구 오두막 (6×6)
  12. `c63_herbalist_micro_dispensary`    — 약초사 초소형 약제 분배소 (6×6)
  13. `c63_narrow_brick_bakers_alcove`    — 적벽돌 화덕 제빵 골목가게 (6×7)
  14. `c63_gravekeeper_stone_tool_house`  — 묘지기 석조 도구·등불 오두막 (6×7)
  15. `c63_whitewash_seaview_ticket_booth`— 해안 백회 연락선 매표 부스 (6×7)
  16. `c63_mini_keysmith_locksmith_shop`  — 열쇠장인·자물쇠 소형 공방 (6×7)
  17. `c63_turf_woodsman_micro_cabin`     — 뗏장지붕 산림꾼 통나무 산막 (7×6)
  18. `c63_street_lantern_tea_kiosk`      — 등불 거리 홍차·커피 키오스크 (7×6)
  19. `c63_halftimber_artisan_cottage`    — 반목조 장인 공방 소형 코티지 (7×7)
  20. `c63_courtyard_messenger_outpost`   — 소형 중정 파발·전령 초소 (7×7)
"""
from __future__ import annotations

import json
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
from building_gen.combinator import LayeredTileAtlas  # noqa: E402

PACK_SLUG = "cat63_compact_micro_20"
PACK_TITLE = "초소형 거리 부스·키오스크·초소·성소·협소가옥 20종"
OUT_DIR = BGEN_ROOT / "catalog100" / PACK_SLUG
PARTS_DIR = OUT_DIR / "parts"

CANONICAL_INTERIORS = {
    "shop",
    "house",
    "guard_room",
    "chapel",
    "waiting_room",
    "workshop",
    "bakery",
    "apothecary",
    "storeroom",
    "fisher",
}

# =============================================================================
# LOCKED 91-COLOR BEODEUL PALETTE TOKENS (`beodeul-city.json`, ZERO `#000000`)
# =============================================================================
C_NAVY0 = pal_color("#071528")
C_INDIGO_DK = pal_color("#201e45")
C_SLATE_DK = pal_color("#212d42")
C_INDIGO_MD = pal_color("#2e2b66")
C_COBALT = pal_color("#524cb1")
C_AZURE = pal_color("#5650b5")
C_LAVENDER = pal_color("#cbc6e5")
C_TEAL_DK = pal_color("#374243")
C_TEAL_HI = pal_color("#3fa2ae")

C_IRON0 = pal_color("#262729")
C_IRON1 = pal_color("#37383c")
C_IRON2 = pal_color("#4b4b52")
C_SLATE_MD = pal_color("#5a5b62")
C_GREY_SH = pal_color("#777579")
C_SLATE_LT = pal_color("#797a84")
C_TAUPE = pal_color("#8d8c84")
C_STONE_MD = pal_color("#929391")
C_STONE_LT = pal_color("#a8aaa7")
C_ASHLAR = pal_color("#c4c6c3")
C_LIMESTONE = pal_color("#d9d2be")
C_ALABASTER = pal_color("#dee0dd")
C_WHITE = pal_color("#f7fdff")

C_PL_SHD = pal_color("#867972")
C_PL_MID = pal_color("#ad9d94")
C_PL_WARM = pal_color("#c8b5a8")
C_IVORY_A = pal_color("#e5d4c3")
C_IVORY_B = pal_color("#ebd5c5")
C_IVORY_HI = pal_color("#f4ddcc")

C_GOLD_HI = pal_color("#f0df97")
C_GOLD = pal_color("#fbc10d")
C_BRASS = pal_color("#c69250")
C_AMBER = pal_color("#c97a33")
C_OCHRE = pal_color("#ba7033")
C_BRONZE = pal_color("#ad793e")
C_BRONZE_SH = pal_color("#885a26")

C_WOOD0 = pal_color("#1e150a")
C_WOOD1 = pal_color("#22150c")
C_WOOD2 = pal_color("#312210")
C_WOOD3 = pal_color("#452a17")
C_WOOD4 = pal_color("#573921")
C_WOOD5 = pal_color("#653f23")
C_WOOD6 = pal_color("#744c2a")
C_WOOD7 = pal_color("#9b5d2b")
C_TERRA_HI = pal_color("#b85530")

C_VELVET_0 = pal_color("#341826")
C_VELVET_1 = pal_color("#502120")
C_RED_SH = pal_color("#6b2c2b")
C_RED_MD = pal_color("#793130")
C_RED_LT = pal_color("#8a3837")
C_CRIMSON = pal_color("#a40100")

C_GRN_DK = pal_color("#3f723e")
C_GRN_MD = pal_color("#618c3b")
C_GRN_LT = pal_color("#729c44")
C_GRN_HI = pal_color("#8bb14e")


class OverlayCanvas:
    """Deterministic 16px-grid RGBA pixel canvas enforcing 2-layer overlay transparency."""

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
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            for x in range(min(x0, x1), max(x0, x1) + 1):
                self.px(x, y, col)

    def to_overlay_image(self, label: str) -> Image.Image:
        for ty in range(self.ht):
            for tx in range(self.wt):
                sub = self.arr[ty * 16 : (ty + 1) * 16, tx * 16 : (tx + 1) * 16, 3]
                assert not bool((sub == 255).all()), (
                    f"{label}: sub-cell ({tx},{ty}) is 100% opaque; must keep transparent pixels for 2-layer upper"
                )
        return Image.fromarray(self.arr, mode="RGBA")


# =============================================================================
# PART A — AUTHOR 6 SIGNATURE `c63_*` 16PX MODULAR PARTS
# =============================================================================


def make_c63_addon_newsstand_rack_2x2() -> Image.Image:
    """`c63_addon_newsstand_rack_2x2` (`32x32`): striped newsstand awning + broadsheet & book rack."""
    cv = OverlayCanvas(2, 2)

    # 1. Striped crimson-and-ivory top valance awning (`x=2..29, y=2..10`)
    cv.hline(3, 28, 2, C_WOOD1)
    for x in range(2, 30):
        stripe_red = ((x - 2) // 4) % 2 == 0
        top_c = C_CRIMSON if stripe_red else C_IVORY_HI
        mid_c = C_RED_LT if stripe_red else C_IVORY_A
        bot_c = C_RED_SH if stripe_red else C_PL_WARM
        cv.vline(x, 3, 5, top_c)
        cv.vline(x, 6, 8, mid_c)
        cv.px(x, 9, bot_c)
        if x % 2 == 0:
            cv.px(x, 10, C_VELVET_1 if stripe_red else C_PL_SHD)
    cv.vline(2, 3, 9, C_WOOD1)
    cv.vline(29, 3, 9, C_WOOD1)
    cv.hline(3, 28, 11, C_WOOD0)  # cast shadow under scalloped awning

    # 2. Angled seasoned-oak 3-tier newspaper & book display rack (`x=3..28, y=12..29`)
    cv.rect(3, 12, 28, 28, C_WOOD3)
    cv.vline(3, 12, 29, C_WOOD1)
    cv.vline(4, 12, 28, C_WOOD7)
    cv.vline(27, 12, 28, C_WOOD5)
    cv.vline(28, 12, 29, C_WOOD0)
    cv.hline(3, 28, 29, C_IRON0)
    cv.hline(4, 29, 30, C_IRON1)  # crisp ground drop shadow

    # Tier 1 (`y=12..17`): Crisp folded broadsheets & red-banner morning gazettes
    for bx, hdr in ((5, C_CRIMSON), (11, C_COBALT), (17, C_RED_LT), (22, C_GRN_MD)):
        cv.rect(bx, 12, bx + 4, 16, C_ALABASTER)
        cv.hline(bx, bx + 4, 12, C_WHITE)
        cv.hline(bx + 1, bx + 3, 13, hdr)
        cv.hline(bx + 1, bx + 3, 15, C_GREY_SH)
        cv.vline(bx + 4, 13, 16, C_PL_MID)
    cv.hline(4, 27, 17, C_BRASS)
    cv.hline(4, 27, 18, C_WOOD1)

    # Tier 2 (`y=19..23`): Illustrated almanacs, chapbooks & rolled maps
    for bx, col_a, col_b in ((5, C_IVORY_HI, C_GOLD), (10, C_LAVENDER, C_INDIGO_MD), (15, C_IVORY_A, C_CRIMSON), (20, C_LIMESTONE, C_TEAL_HI)):
        cv.rect(bx, 19, bx + 3, 22, col_a)
        cv.hline(bx + 1, bx + 2, 20, col_b)
        cv.px(bx + 1, 21, C_IRON2)
    # Brass coin tray on right counter corner (`x=24..26, y=20..22`)
    cv.rect(24, 20, 26, 22, C_BRONZE)
    cv.px(24, 20, C_GOLD_HI)
    cv.px(25, 21, C_GOLD)
    cv.hline(4, 27, 23, C_BRASS)
    cv.hline(4, 27, 24, C_WOOD1)

    # Tier 3 (`y=25..28`): Bundled twine-tied newspaper stacks along base plinth
    for sx in (5, 13, 20):
        cv.rect(sx, 25, sx + 5, 28, C_LIMESTONE)
        cv.hline(sx, sx + 5, 25, C_WHITE)
        cv.hline(sx, sx + 5, 27, C_STONE_MD)
        cv.vline(sx + 2, 25, 28, C_WOOD6)  # hemp twine tie

    return cv.to_overlay_image("c63_addon_newsstand_rack_2x2")


def make_c63_addon_wayside_lantern_niche_2x2() -> Image.Image:
    """`c63_addon_wayside_lantern_niche_2x2` (`32x32`): carved stone wayside shrine lantern niche."""
    cv = OverlayCanvas(2, 2)

    # 1. Stepped mossy-limestone gabled shrine hood (`x=4..27, y=2..9`)
    cv.hline(13, 18, 2, C_IRON1)
    cv.hline(11, 20, 3, C_WHITE)
    cv.hline(9, 22, 4, C_ALABASTER)
    cv.hline(7, 24, 5, C_LIMESTONE)
    cv.hline(5, 26, 6, C_ASHLAR)
    cv.rect(4, 7, 27, 9, C_STONE_LT)
    cv.hline(4, 27, 7, C_WHITE)
    cv.hline(4, 27, 9, C_IRON1)
    # Golden sacred sun-crest keystone & tiny moss tufts on stone hood
    cv.rect(14, 4, 17, 6, C_GOLD)
    cv.hline(15, 16, 4, C_GOLD_HI)
    for mx, my, mc in ((6, 6, C_GRN_HI), (7, 6, C_GRN_MD), (23, 5, C_GRN_LT), (24, 6, C_GRN_DK)):
        cv.px(mx, my, mc)

    # 2. Carved stone side pilasters + deep arched votive niche (`x=5..26, y=10..23`)
    cv.vline(4, 7, 25, C_IRON0)
    cv.vline(27, 7, 25, C_IRON0)
    cv.vline(28, 9, 27, C_IRON0)  # east drop shadow
    cv.rect(5, 10, 8, 23, C_LIMESTONE)
    cv.vline(5, 10, 23, C_WHITE)
    cv.rect(23, 10, 26, 23, C_STONE_LT)
    cv.vline(26, 10, 23, C_TAUPE)

    # Recessed dark sanctuary arch (`x=9..22, y=10..23`)
    cv.rect(9, 10, 22, 23, C_INDIGO_DK)
    cv.hline(9, 11, 10, C_STONE_MD)
    cv.hline(20, 22, 10, C_STONE_MD)
    cv.px(9, 11, C_STONE_MD)
    cv.px(22, 11, C_STONE_MD)

    # Warm radial lantern halo + carved stone toro/votive lantern inside niche (`x=11..20, y=11..22`)
    cv.rect(11, 12, 20, 20, C_WOOD5)
    cv.rect(12, 13, 19, 19, C_AMBER)
    cv.hline(12, 19, 12, C_STONE_LT)  # miniature lantern cap inside niche
    cv.hline(13, 18, 11, C_WHITE)
    cv.rect(13, 14, 18, 18, C_GOLD)
    cv.rect(14, 15, 17, 17, C_GOLD_HI)
    cv.hline(15, 16, 15, C_WHITE)     # bright sacred candle core
    cv.vline(13, 13, 19, C_IRON1)     # stone lantern lattice frame
    cv.vline(18, 13, 19, C_IRON1)
    cv.rect(13, 20, 18, 22, C_ASHLAR) # lantern pedestal

    # 3. Projecting altar step + crimson offering cloth + bronze incense bowl (`y=24..29`)
    cv.rect(3, 24, 28, 26, C_ALABASTER)
    cv.hline(3, 28, 24, C_WHITE)
    cv.hline(3, 28, 26, C_STONE_MD)
    # Embroidered crimson & gold offering runner draped down front (`x=12..19, y=24..28`)
    cv.rect(12, 24, 19, 28, C_CRIMSON)
    cv.hline(12, 19, 28, C_GOLD)
    cv.vline(12, 24, 27, C_RED_LT)
    cv.vline(19, 24, 27, C_RED_SH)
    # Bronze incense bowl + mossy stone base plinth (`y=27..29`)
    cv.rect(14, 22, 17, 23, C_BRONZE)
    cv.hline(14, 17, 22, C_GOLD_HI)
    cv.rect(4, 27, 11, 28, C_STONE_MD)
    cv.rect(20, 27, 27, 28, C_STONE_MD)
    cv.px(6, 27, C_GRN_MD)
    cv.px(7, 28, C_GRN_DK)
    cv.hline(4, 28, 29, C_IRON0)

    return cv.to_overlay_image("c63_addon_wayside_lantern_niche_2x2")


def make_c63_crown_wooden_dovecote_3x2() -> Image.Image:
    """`c63_crown_wooden_dovecote_3x2` (`48x32`): miniature wooden dovecote gable turret & pigeons."""
    cv = OverlayCanvas(3, 2)

    # 1. Brass weathervane & pitched blue-slate miniature gable roof (`x=6..41, y=1..14`)
    cv.vline(23, 1, 4, C_GOLD)
    cv.hline(21, 25, 2, C_GOLD_HI)
    cv.px(26, 2, C_GOLD)

    for dy in range(10):
        y = 5 + dy
        half = 4 + (dy * 14) // 9
        x0, x1 = 23 - half, 24 + half
        # Slate roof wings + warm timber bargeboard gable verge
        cv.hline(x0, x1, y, C_SLATE_MD if dy % 2 == 0 else C_IRON2)
        cv.px(x0, y, C_IRON0)
        cv.px(x1, y, C_IRON0)
        cv.px(x0 + 1, y, C_GOLD_HI if dy < 3 else C_BRASS)
        cv.px(x1 - 1, y, C_WOOD6)
        # Inner warm oak tympanum triangle (`dy >= 3`)
        if dy >= 3:
            ix0, ix1 = x0 + 3, x1 - 3
            if ix0 <= ix1:
                cv.hline(ix0, ix1, y, C_WOOD7 if dy % 2 == 0 else C_OCHRE)

    # 2. Seasoned-oak dovecote hutch body (`x=9..38, y=15..27`)
    cv.rect(9, 15, 38, 27, C_OCHRE)
    cv.vline(9, 15, 27, C_WOOD1)
    cv.vline(10, 15, 27, C_BRASS)
    cv.vline(37, 15, 27, C_WOOD5)
    cv.vline(38, 15, 27, C_WOOD0)
    # Horizontalplank seams
    for py in (19, 24):
        cv.hline(10, 37, py, C_WOOD4)

    # 5 Arched dark pigeon flight-holes (2 upper row, 3 lower row) + sunlit wooden perches!
    upper_holes = (17, 27)
    lower_holes = (13, 22, 31)
    for hx in upper_holes:
        cv.rect(hx, 11, hx + 3, 14, C_WOOD0)
        cv.hline(hx + 1, hx + 2, 10, C_WOOD1)
        cv.hline(hx - 1, hx + 4, 15, C_GOLD_HI)  # wooden landing perch
        cv.hline(hx - 1, hx + 4, 16, C_WOOD2)
    for hx in lower_holes:
        cv.rect(hx, 19, hx + 3, 23, C_WOOD0)
        cv.hline(hx + 1, hx + 2, 18, C_WOOD1)
        cv.hline(hx - 1, hx + 4, 24, C_GOLD_HI)  # lower landing perch
        cv.hline(hx - 1, hx + 4, 25, C_WOOD2)

    # 3 Crisp white & lavender-grey carrier pigeons perched on the ledges!
    # Pigeon 1 (left perch `x=11..13, y=21..23`)
    cv.rect(11, 22, 13, 23, C_WHITE)
    cv.px(11, 21, C_WHITE)
    cv.px(10, 21, C_AMBER)  # tiny beak
    cv.px(13, 23, C_SLATE_LT)
    # Pigeon 2 (upper right perch `x=28..30, y=12..14`)
    cv.rect(28, 13, 30, 14, C_ALABASTER)
    cv.px(30, 12, C_WHITE)
    cv.px(31, 12, C_AMBER)
    # Pigeon 3 (bottom right roof skirt `x=34..36, y=22..23`)
    cv.rect(34, 22, 36, 23, C_LAVENDER)
    cv.px(34, 21, C_WHITE)

    # 3. Flared lead/slate flashing skirt + rooftop cast shadow (`x=7..40, y=27..29`)
    cv.hline(7, 40, 27, C_STONE_LT)
    cv.hline(7, 40, 28, C_IRON1)
    cv.hline(8, 41, 29, C_IRON0)

    return cv.to_overlay_image("c63_crown_wooden_dovecote_3x2")


def make_c63_win_tollbooth_coin_1w() -> Image.Image:
    """`c63_win_tollbooth_coin_1w` (`16x32`): wrought-iron toll-booth teller & coin window."""
    cv = OverlayCanvas(1, 2)

    # 1. Carved limestone pediment lintel (`x=2..13, y=3..6`)
    cv.hline(3, 12, 3, C_IRON0)
    cv.hline(2, 13, 4, C_WHITE)
    cv.hline(2, 13, 5, C_LIMESTONE)
    cv.hline(2, 13, 6, C_IRON1)
    cv.rect(7, 3, 8, 5, C_GOLD)  # brass toll crest

    # 2. Stone jambs + warm amber-lit teller interior (`x=2..13, y=7..21`)
    cv.vline(2, 7, 22, C_IRON0)
    cv.vline(3, 7, 21, C_ALABASTER)
    cv.vline(12, 7, 21, C_STONE_MD)
    cv.vline(13, 7, 23, C_IRON0)
    cv.rect(4, 7, 11, 21, C_WOOD2)
    cv.rect(5, 8, 10, 19, C_AMBER)
    cv.rect(6, 9, 9, 16, C_GOLD)
    cv.hline(7, 8, 10, C_WHITE)  # interior clerk lantern glow

    # Wrought-iron security bars + arched coin pass-through slot (`y=7..21`)
    cv.hline(4, 11, 12, C_IRON1)
    cv.vline(6, 7, 17, C_IRON0)
    cv.vline(9, 7, 17, C_IRON0)
    # Arched brass speak/coin slot at bottom (`x=6..9, y=17..21`)
    cv.hline(6, 9, 17, C_GOLD_HI)
    cv.rect(6, 18, 9, 21, C_WOOD0)
    cv.hline(7, 8, 20, C_GOLD)

    # 3. Projecting stone coin-counting shelf + gold coins + corbels (`x=1..14, y=22..27`)
    cv.hline(1, 14, 22, C_WHITE)
    cv.hline(1, 14, 23, C_ASHLAR)
    cv.hline(1, 14, 24, C_IRON1)
    # Gleaming stacked gold coins on left & right of ledge
    cv.px(4, 21, C_GOLD_HI)
    cv.px(5, 21, C_GOLD)
    cv.px(10, 21, C_GOLD_HI)
    # Stone corbel brackets + under-ledge shadow
    cv.rect(3, 25, 4, 26, C_STONE_MD)
    cv.rect(11, 25, 12, 26, C_TAUPE)
    cv.hline(2, 13, 27, C_IRON0)

    return cv.to_overlay_image("c63_win_tollbooth_coin_1w")


def make_c63_addon_cobbler_bench_2x2() -> Image.Image:
    """`c63_addon_cobbler_bench_2x2` (`32x32`): leather-awning cobbler repair bench & hanging boots."""
    cv = OverlayCanvas(2, 2)

    # 1. Stitched tan-leather lean-to awning on oak wall brackets (`x=2..29, y=2..10`)
    cv.hline(3, 28, 2, C_WOOD1)
    for y in range(3, 9):
        col = C_BRASS if y < 5 else (C_OCHRE if y < 7 else C_WOOD6)
        cv.hline(2, 29, y, col)
    # Leather stitching seams across awning
    for sx in (8, 15, 22):
        cv.vline(sx, 3, 8, C_WOOD3)
        cv.px(sx + 1, 4, C_GOLD_HI)
        cv.px(sx + 1, 7, C_GOLD_HI)
    cv.hline(2, 29, 9, C_WOOD2)
    cv.vline(3, 9, 28, C_WOOD2)   # left oak awning post
    cv.vline(4, 9, 27, C_BRASS)
    cv.vline(28, 9, 28, C_WOOD1)  # right oak awning post

    # 2. Hanging repaired boots & crimson shoes under awning (`y=10..16`)
    cv.hline(5, 27, 10, C_IRON1)  # iron hanging rod
    # Left tall riding boot (`x=6..9, y=11..16`)
    cv.rect(7, 11, 8, 15, C_WOOD5)
    cv.hline(6, 9, 15, C_WOOD3)
    cv.px(7, 11, C_BRASS)
    # Center pair of crimson leather slippers (`x=12..16, y=11..14`)
    cv.rect(12, 11, 13, 14, C_CRIMSON)
    cv.rect(15, 11, 16, 14, C_RED_LT)
    cv.px(12, 13, C_GOLD)
    cv.px(15, 13, C_GOLD)
    # Right sturdy work boot (`x=20..23, y=11..15`)
    cv.rect(20, 11, 21, 14, C_OCHRE)
    cv.hline(20, 23, 14, C_WOOD2)

    # 3. Seasoned oak cobbler workbench + iron shoe-last anvil + stool (`y=19..29`)
    cv.rect(4, 20, 21, 22, C_OCHRE)
    cv.hline(4, 21, 20, C_GOLD_HI)
    cv.hline(4, 21, 22, C_WOOD2)
    # Iron cobbler's shoe-last anvil mounted on bench (`x=9..12, y=17..19`)
    cv.hline(8, 12, 17, C_ASHLAR)
    cv.px(8, 17, C_WHITE)
    cv.vline(10, 18, 19, C_IRON1)
    # Hammer & leather roll on bench (`x=15..19, y=18..19`)
    cv.rect(16, 18, 19, 19, C_RED_MD)
    cv.px(17, 18, C_GOLD_HI)
    # Bench legs & rolled hides underneath (`y=23..28`)
    cv.rect(5, 23, 6, 28, C_WOOD4)
    cv.rect(19, 23, 20, 28, C_WOOD4)
    cv.rect(9, 25, 16, 28, C_WOOD6)
    cv.hline(9, 16, 25, C_BRASS)

    # Three-legged cobbler's wooden stool on right (`x=23..27, y=23..28`)
    cv.hline(23, 27, 23, C_GOLD_HI)
    cv.hline(23, 27, 24, C_WOOD5)
    cv.vline(23, 25, 28, C_WOOD3)
    cv.vline(25, 25, 28, C_WOOD2)
    cv.vline(27, 25, 28, C_WOOD1)
    cv.hline(3, 29, 29, C_IRON0)

    return cv.to_overlay_image("c63_addon_cobbler_bench_2x2")


def make_c63_addon_iron_flower_canopy_3x1() -> Image.Image:
    """`c63_addon_iron_flower_canopy_3x1` (`48x16`): wrought-iron filigree flower kiosk glass canopy."""
    cv = OverlayCanvas(3, 1)

    # 1. Wrought-iron crest rail & sloped verdigris/sky glass conservatory awning (`x=2..45, y=1..9`)
    cv.hline(3, 44, 1, C_IRON0)
    for sx in range(5, 43, 6):
        cv.px(sx, 0, C_IRON1)
        cv.px(sx + 2, 0, C_GOLD)

    for x in range(2, 46):
        rib = (x - 2) % 7 == 0 or x == 45
        if rib:
            cv.vline(x, 2, 8, C_IRON0)
        else:
            cv.px(x, 2, C_WHITE if (x % 7 in (1, 2)) else C_LAVENDER)
            cv.vline(x, 3, 5, C_TEAL_HI if (x % 7 < 4) else C_COBALT)
            cv.vline(x, 6, 7, C_TEAL_DK if (x % 7 < 4) else C_SLATE_DK)
            cv.px(x, 8, C_GOLD_HI if x % 2 == 0 else C_BRONZE)

    # Scalloped wrought-iron valance & scrolled wall brackets (`y=9..14`)
    cv.hline(2, 45, 9, C_IRON0)
    for bx in (3, 23, 43):
        cv.vline(bx, 10, 14, C_IRON0)
        cv.px(bx + 1, 10, C_GOLD)
        cv.px(bx + 1, 12, C_IRON1)

    # 2. Three lush hanging floral baskets (`x=8..15`, `x=20..27`->`19..28`, `x=32..39`, `y=9..14`)
    for cx, bud1, bud2 in ((11, C_CRIMSON, C_GOLD), (23, C_GOLD_HI, C_CRIMSON), (35, C_LAVENDER, C_GOLD)):
        cv.px(cx - 1, 9, C_BRONZE)
        cv.px(cx + 1, 9, C_BRONZE)
        # Lush cascading leaves & blossoms (`y=10..14`)
        cv.rect(cx - 3, 10, cx + 3, 12, C_GRN_MD)
        cv.hline(cx - 2, cx + 2, 10, C_GRN_HI)
        cv.hline(cx - 2, cx + 2, 13, C_GRN_DK)
        cv.px(cx - 2, 11, bud1)
        cv.px(cx, 10, bud2)
        cv.px(cx + 2, 11, bud1)
        cv.px(cx + 1, 12, bud2)
        cv.px(cx - 3, 13, C_GRN_LT)
        cv.px(cx, 14, C_GRN_DK)

    return cv.to_overlay_image("c63_addon_iron_flower_canopy_3x1")


def author_c63_parts() -> list[Path]:
    """Generate and strictly verify all 6 signature `c63_*` 16px modular parts."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    specs: list[tuple[str, Image.Image]] = [
        ("c63_addon_newsstand_rack_2x2.png", make_c63_addon_newsstand_rack_2x2()),
        ("c63_addon_wayside_lantern_niche_2x2.png", make_c63_addon_wayside_lantern_niche_2x2()),
        ("c63_crown_wooden_dovecote_3x2.png", make_c63_crown_wooden_dovecote_3x2()),
        ("c63_win_tollbooth_coin_1w.png", make_c63_win_tollbooth_coin_1w()),
        ("c63_addon_cobbler_bench_2x2.png", make_c63_addon_cobbler_bench_2x2()),
        ("c63_addon_iron_flower_canopy_3x1.png", make_c63_addon_iron_flower_canopy_3x1()),
    ]
    saved: list[Path] = []
    for fname, im in specs:
        saved.append(save_verified_part(im, PARTS_DIR / fname, check_dark0=False))
    return saved


# =============================================================================
# PART B — REUSABLE HELPERS FOR COMPACT MICRO-BUILDINGS (`4×5` TO `7×7`)
# =============================================================================

COMMON_MICRO_TAGS = [
    "버들항",
    "초소형",
    "소형건물",
    "골목채움",
    "키오스크",
    "부스",
    "가판대",
    "compact",
    "micro-building",
    "street-filler",
    "kiosk",
    "booth",
    "small",
]


def _tags(*extra: str) -> list[str]:
    return list(dict.fromkeys([*COMMON_MICRO_TAGS, *extra]))


def _door_single(x: int, y: int) -> dict[str, Any]:
    return {
        "x": x,
        "y": y,
        "w": 1,
        "h": 2,
        "cavity": "cavity_single_1x2",
        "cavityPart": "cavity_single_1x2",
        "doorClosed": "door_oak_single_f0",
        "doorStrip": "door_oak_single_strip",
        "frames": 4,
    }


def _door_arch(x: int, y: int) -> dict[str, Any]:
    return {
        "x": x,
        "y": y,
        "w": 2,
        "h": 2,
        "cavity": "cavity_arch_2x2",
        "cavityPart": "cavity_arch_2x2",
        "doorClosed": "door_arch_iron_f0",
        "doorStrip": "door_arch_iron_strip",
        "frames": 4,
    }


def _flat_parapet_deck(
    x0: int,
    y_north: int,
    w: int,
    deck_rows: int,
    slab_pair: tuple[str, str],
    *,
    terracotta_parapet: bool = False,
    south_parapet: bool = True,
    west_parapet: bool = True,
    east_parapet: bool = True,
) -> list[dict[str, Any]]:
    """Stamp a crisp `w × (deck_rows+1)` flat-roof parapet volume with >=24px shaded 3/4 deck."""
    assert w >= 3 and deck_rows >= 1
    if south_parapet:
        assert deck_rows >= 2, "Anti-Prosecutor Rule 4: south_parapet=True requires deck_rows >= 2 (>=24px 3/4 deck)"
    x1 = x0 + w - 1
    y_south = y_north + deck_rows
    n_mid = "c13_parapet_terracotta_n" if terracotta_parapet else "rd_parapet_north_m_1x1"
    s_mid = "c13_parapet_terracotta_s" if terracotta_parapet else "rd_parapet_south_m_1x1"

    stamps: list[dict[str, Any]] = [
        {"part": "rd_parapet_north_nw_1x1" if west_parapet else n_mid, "x": x0, "y": y_north},
        *[{"part": n_mid, "x": cx, "y": y_north} for cx in range(x0 + 1, x1)],
        {"part": "rd_parapet_north_ne_1x1" if east_parapet else n_mid, "x": x1, "y": y_north},
        *[
            {"part": slab_pair[(cx + cy) % 2], "x": cx, "y": cy}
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


# =============================================================================
# PART C — ASSEMBLE 20 ULTRA-COMPACT MICRO-BUILDINGS (`4×5` TO `7×7`)
# =============================================================================


def build_20_compact_micro_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    fort_slabs = ("c21_slab_fort_stone_a", "c21_slab_fort_stone_b")
    slate_slabs = ("c11_slab_slate_a", "c11_slab_slate_b")
    copper_slabs = ("c12_roof_copper_flat_a", "c12_roof_copper_flat_b")
    timber_slabs = ("c12_roof_timber_flat_a", "c12_roof_timber_flat_b")
    moss_slabs = ("c13_slab_moss_a", "c13_slab_moss_b")
    whitewash_slabs = ("c18_slab_whitewash_a", "c18_slab_whitewash_b")
    turf_slabs = ("c22_slab_turf_green_a", "c22_slab_turf_green_b")

    # -------------------------------------------------------------------------
    # 01. 4×5 City Gate Sentry Booth (`c63_city_gate_sentry_booth`)
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c63_city_gate_sentry_booth",
        "name": "성문 파수꾼 초소 부스",
        "enName": "City Gate Sentry Booth",
        "description": "화강암 파라펫 평지붕 위에 횃불 화로와 경비 깃대가 솟고, 철창 검문 창구와 방패 배너를 갖춘 4×5 성문 파수꾼 초소.",
        "cat": "castle",
        "interior": ["guard_room"],
        "tags": _tags(
            "성문초소", "파수꾼", "경비초소", "보초막사", "검문소", "위병소",
            "sentry-booth", "guard-booth", "watch-box", "gate-guard", "castle-guard",
        ),
        "width": 4,
        "height": 5,
        "stamps": [
            *_flat_parapet_deck(0, 0, 4, 2, fort_slabs),
            {"part": "c21_roof_watch_brazier_1x1", "x": 0, "y": 1},
            {"part": "c21_roof_flagpole_1x2", "x": 3, "y": 0},
            {
                "macro": "wall_span",
                "x": 0, "y": 3, "w": 4,
                "left": "cf_wall_granite_l",
                "mids": ["cf_wall_granite_mA", "cf_wall_granite_mB"],
                "right": "cf_wall_granite_r",
            },
            {"part": "c09_banner_shield_1x2", "x": 0, "y": 3},
            {"part": "c63_win_tollbooth_coin_1w", "x": 1, "y": 3},
            {"part": "cavity_single_1x2", "x": 2, "y": 3},
            {"part": "addon_lantern_lit", "x": 3, "y": 3},
        ],
        "doorEvents": [_door_single(2, 3)],
    })

    # -------------------------------------------------------------------------
    # 02. 4×6 Wayside Stone Shrine (`c63_wayside_stone_shrine`)
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c63_wayside_stone_shrine",
        "name": "길가 석조 등불 성소",
        "enName": "Wayside Stone Shrine",
        "description": "청석 박공지붕과 십자 피니얼 아래 조각 석조 등불 감실과 향로 삼각대가 놓인 고즈넉한 4×6 길가 순례자 성소.",
        "cat": "town",
        "interior": ["chapel"],
        "tags": _tags(
            "길가성소", "작은예배당", "석조감실", "등불사당", "기도소", "성소",
            "wayside-shrine", "stone-shrine", "micro-chapel", "lantern-shrine", "sanctuary",
        ),
        "width": 4,
        "height": 6,
        "stamps": [
            {"part": "sl_gable_valley_4w", "x": 0, "y": 0},
            {"part": "sl_gable_front_4w", "x": 0, "y": 2},
            {"part": "c07_cross_finial_2x2", "x": 1, "y": 0},
            {
                "macro": "wall_span",
                "x": 0, "y": 4, "w": 4,
                "left": "ge_wall_stone_l",
                "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"],
                "right": "ge_wall_stone_r",
            },
            {"part": "c55_addon_incense_tripod_1x2", "x": 0, "y": 4},
            {"part": "cavity_single_1x2", "x": 1, "y": 4},
            {"part": "c63_addon_wayside_lantern_niche_2x2", "x": 2, "y": 4},
        ],
        "doorEvents": [_door_single(1, 4)],
    })

    # -------------------------------------------------------------------------
    # 03. 5×5 Bridge Toll-Collector Hut (`c63_bridge_toll_collector_hut`)
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c63_bridge_toll_collector_hut",
        "name": "교량 통행세 징수 초소",
        "enName": "Bridge Toll-Collector Hut",
        "description": "청석 슬래브 평지붕 아래 저울 문장과 철창 동전 수납 창구, 계류 기둥을 갖춘 5×5 운하·교량 통행세 징수소.",
        "cat": "harbour",
        "interior": ["guard_room", "waiting_room"],
        "tags": _tags(
            "통행세초소", "톨부스", "교량검문소", "세금징수소", "다리초소", "운하초소",
            "toll-booth", "toll-hut", "bridge-booth", "tax-collector", "customs-booth",
        ),
        "width": 5,
        "height": 5,
        "stamps": [
            *_flat_parapet_deck(0, 0, 5, 2, slate_slabs),
            {"part": "c11_roof_hatch_1x1", "x": 1, "y": 1},
            {"part": "c11_roof_chimney_flat_1x2", "x": 3, "y": 0},
            {
                "macro": "wall_span",
                "x": 0, "y": 3, "w": 5,
                "left": "bg_wall_slate1f_l",
                "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
                "right": "bg_wall_slate1f_r",
            },
            {"part": "c23_sign_toll_scale_1x1", "x": 0, "y": 3},
            {"part": "cavity_single_1x2", "x": 1, "y": 3},
            {"part": "c63_win_tollbooth_coin_1w", "x": 2, "y": 3},
            {"part": "c23_addon_mooring_posts_2x1", "x": 3, "y": 4},
            {"part": "addon_lantern_lit", "x": 4, "y": 3},
        ],
        "doorEvents": [_door_single(1, 3)],
    })

    # -------------------------------------------------------------------------
    # 04. 5×6 Street Newspaper & Book Kiosk (`c63_street_newspaper_kiosk`)
    #     Featured animated door GIF!
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c63_street_newspaper_kiosk",
        "name": "거리 신문·서적 판매 가판대",
        "enName": "Street Newspaper & Book Kiosk",
        "description": "청록 동판 평지붕과 철제 장식 난간 아래 줄무늬 차양 조간신문·소책자 진열대가 펼쳐진 활기찬 5×6 거리 신문 가판 부스.",
        "cat": "town",
        "interior": ["shop"],
        "tags": _tags(
            "신문가판대", "서적부스", "책방키오스크", "잡지가판대", "뉴스스탠드", "거리서점",
            "newsstand", "newspaper-kiosk", "book-kiosk", "bookstall", "press-booth",
        ),
        "width": 5,
        "height": 6,
        "stamps": [
            *_flat_parapet_deck(0, 0, 5, 2, copper_slabs),
            {"part": "c14_roof_signboard_2x1", "x": 1, "y": 0},
            {"part": "c24_iron_cresting_2x1", "x": 3, "y": 0},
            *_slate_eave_span(0, 3, 5),
            {"part": "c51_canopy_kiosk_green_3x1", "x": 0, "y": 3},
            {
                "macro": "wall_span",
                "x": 0, "y": 4, "w": 5,
                "left": "ge_wall_plinth_l",
                "mids": ["ge_wall_plinth_m"],
                "right": "ge_wall_plinth_r",
            },
            {"part": "c17_sign_owl_book_1x1", "x": 0, "y": 4},
            {"part": "cavity_single_1x2", "x": 1, "y": 4},
            {"part": "nr_win_narrow_shop_1w", "x": 2, "y": 4},
            {"part": "c63_addon_newsstand_rack_2x2", "x": 3, "y": 4},
        ],
        "doorEvents": [_door_single(1, 4)],
    })

    # -------------------------------------------------------------------------
    # 05. 5×6 Flower-Cart & Bouquet Booth (`c63_flower_cart_bouquet_booth`)
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c63_flower_cart_bouquet_booth",
        "name": "거리 꽃수레·부케 화원 부스",
        "enName": "Flower-Cart & Bouquet Booth",
        "description": "유리 온실 지붕과 세공 주철 꽃바구니 캐노피 아래 생화 부케 매대와 화분 창문이 어우러진 화사한 5×6 거리 화원 부스.",
        "cat": "town",
        "interior": ["shop"],
        "tags": _tags(
            "꽃집부스", "화원가판대", "부케상점", "꽃수레", "생화키오스크", "플로리스트",
            "flower-booth", "florist-kiosk", "bouquet-stand", "flower-shop", "conservatory-booth",
        ),
        "width": 5,
        "height": 6,
        "stamps": [
            {
                "macro": "ridge_span",
                "x": 0, "y": 0, "w": 5,
                "left": "c05_greenhouse_roof_l",
                "mids": ["c05_greenhouse_roof_m"],
                "right": "c05_greenhouse_roof_r",
            },
            {
                "macro": "band_span",
                "x": 0, "y": 3, "w": 5,
                "left": "tc2_frieze_plaster_l",
                "mids": ["tc2_frieze_plaster_mA", "tc2_frieze_plaster_mB"],
                "right": "tc2_frieze_plaster_r",
            },
            {"part": "c63_addon_iron_flower_canopy_3x1", "x": 1, "y": 3},
            {
                "macro": "wall_span",
                "x": 0, "y": 4, "w": 5,
                "left": "c26_wall_stucco_l",
                "mids": ["c26_wall_stucco_m"],
                "right": "c26_wall_stucco_r",
            },
            {"part": "c14_sign_florist_1x1", "x": 0, "y": 4},
            {"part": "cavity_single_1x2", "x": 1, "y": 4},
            {"part": "ci_win_green_flowerbox_2w", "x": 2, "y": 4},
            {"part": "c14_addon_flower_stall_2x1", "x": 3, "y": 5},
            {"part": "c08_addon_topiary_urn_1x2", "x": 4, "y": 4},
        ],
        "doorEvents": [_door_single(1, 4)],
    })

    # -------------------------------------------------------------------------
    # 06. 5×6 Street-Corner Pie & Pretzel Stand (`c63_corner_pie_pretzel_stand`)
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c63_corner_pie_pretzel_stand",
        "name": "모퉁이 파이·프레첼 간식 가판대",
        "enName": "Street-Corner Pie & Pretzel Stand",
        "description": "주황 기와 모임지붕과 벽돌 굴뚝 아래 줄무늬 차양, 갓 구운 파이·프레첼 진열창과 메뉴판이 놓인 고소한 5×6 길모퉁이 간식 부스.",
        "cat": "town",
        "interior": ["bakery", "shop"],
        "tags": _tags(
            "프레첼가판대", "파이부스", "간식가게", "빵가판대", "길거리빵집", "베이커리부스",
            "pretzel-stand", "pie-booth", "pastry-kiosk", "street-bakery", "snack-stall",
        ),
        "width": 5,
        "height": 6,
        "stamps": [
            {
                "macro": "ridge_span",
                "x": 0, "y": 0, "w": 5,
                "left": "tc_roof_hip_l",
                "mids": ["tc_roof_hip_mA"],
                "right": "tc_roof_hip_r",
            },
            {"part": "c01_chimney_brick_cottage_1x2", "x": 3, "y": 0},
            {
                "macro": "band_span",
                "x": 0, "y": 3, "w": 5,
                "left": "tc2_frieze_brick_l",
                "mids": ["tc2_frieze_brick_mA", "tc2_frieze_brick_mB"],
                "right": "tc2_frieze_brick_r",
            },
            {"part": "c14_addon_striped_awning_3x1", "x": 2, "y": 3},
            {
                "macro": "wall_span",
                "x": 0, "y": 4, "w": 5,
                "left": "tc2_wall_brick1f_l",
                "mids": ["tc2_wall_brick1f_mA", "tc2_wall_brick1f_mB"],
                "right": "tc2_wall_brick1f_r",
            },
            {"part": "c29_sign_pretzel_1x1", "x": 0, "y": 4},
            {"part": "cavity_single_1x2", "x": 1, "y": 4},
            {"part": "c02_win_bakery_display_2w", "x": 2, "y": 4},
            {"part": "addon_lantern_lit", "x": 4, "y": 4},
            {"part": "c03_addon_menu_board_1x1", "x": 4, "y": 5},
        ],
        "doorEvents": [_door_single(1, 4)],
    })

    # -------------------------------------------------------------------------
    # 07. 5×7 Compact Slate-Parapet Micro-Home (`c63_slate_parapet_micro_home`)
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c63_slate_parapet_micro_home",
        "name": "청석 파라펫 초소형 협소주택",
        "enName": "Compact Slate-Parapet Micro-Home",
        "description": "청석 파라펫 평지붕 위 빨랫줄과 벽돌 굴뚝, 레이스 커튼 창문과 우편함 벤치를 알차게 담은 026 계보 5×7 도심 협소 살림집.",
        "cat": "town",
        "interior": ["house"],
        "tags": _tags(
            "협소주택", "초소형민가", "작은집", "평지붕주택", "청석파라펫", "골목살림집",
            "micro-home", "tiny-house", "compact-home", "slate-parapet", "alley-cottage",
        ),
        "width": 5,
        "height": 7,
        "stamps": [
            *_flat_parapet_deck(0, 0, 5, 2, slate_slabs),
            {"part": "c13_roof_laundry_2x1", "x": 1, "y": 1},
            {"part": "c01_chimney_brick_cottage_1x2", "x": 3, "y": 0},
            *_slate_eave_span(0, 3, 5),
            {
                "macro": "band_span",
                "x": 0, "y": 4, "w": 5,
                "left": "tc2_frieze_plaster_l",
                "mids": ["tc2_frieze_plaster_mA", "tc2_frieze_plaster_mB"],
                "right": "tc2_frieze_plaster_r",
            },
            {"part": "nr_hood_slate_2w", "x": 2, "y": 4},
            {
                "macro": "wall_span",
                "x": 0, "y": 5, "w": 5,
                "left": "c26_wall_stucco_l",
                "mids": ["c26_wall_stucco_m"],
                "right": "c26_wall_stucco_r",
            },
            {"part": "c01_sign_home_wreath_1x1", "x": 0, "y": 5},
            {"part": "cavity_single_1x2", "x": 1, "y": 5},
            {"part": "c01_win_curtain_cottage_2w", "x": 2, "y": 5},
            {"part": "c01_addon_mailbox_bench_1x2", "x": 4, "y": 5},
        ],
        "doorEvents": [_door_single(1, 5)],
    })

    # -------------------------------------------------------------------------
    # 08. 5×7 Timber Dovecote & Courier Hutch (`c63_timber_dovecote_courier_hutch`)
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c63_timber_dovecote_courier_hutch",
        "name": "목조 비둘기집·파발 전서구 초소",
        "enName": "Timber Dovecote & Courier Hutch",
        "description": "너와 박공지붕 꼭대기에 비둘기 드나드는 소형 목조 전서구 탑이 솟고, 우편 나팔 간판과 파발 접수창·우체통을 갖춘 5×7 전령 초소.",
        "cat": "town",
        "interior": ["waiting_room", "storeroom"],
        "tags": _tags(
            "비둘기집", "전서구초소", "파발초소", "우편부스", "전령오두막", "우체통",
            "dovecote", "pigeon-post", "courier-hutch", "mail-kiosk", "messenger-booth",
        ),
        "width": 5,
        "height": 7,
        "stamps": [
            {"part": "nr_gable_cap_wood_5w", "x": 0, "y": 0},
            {"part": "nr_gable_front_wood_5w", "x": 0, "y": 2},
            {"part": "c63_crown_wooden_dovecote_3x2", "x": 1, "y": 0},
            {
                "macro": "wall_span",
                "x": 0, "y": 5, "w": 5,
                "left": "ge_wall_plinth_l",
                "mids": ["ge_wall_plinth_m"],
                "right": "ge_wall_plinth_r",
            },
            {"part": "addon_lantern_lit", "x": 0, "y": 5},
            {"part": "cavity_single_1x2", "x": 1, "y": 5},
            {"part": "c63_win_tollbooth_coin_1w", "x": 2, "y": 5},
            {"part": "c02_addon_goods_crates_2x1", "x": 3, "y": 6},
            {"part": "c56_sign_postal_letterbox_1x2", "x": 4, "y": 5},
        ],
        "doorEvents": [_door_single(1, 5)],
    })

    # -------------------------------------------------------------------------
    # 09. 6×5 Covered Public Well-House (`c63_covered_public_well_house`)
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c63_covered_public_well_house",
        "name": "지붕 달린 마을 공동 우물각",
        "enName": "Covered Public Well-House",
        "description": "이끼 낀 돌지붕과 목조 우물 정자 차양 아래 두레박 돌우물과 물통·구유가 어우러진 6×5 마을 광장 공동 우물각.",
        "cat": "town",
        "interior": ["waiting_room"],
        "tags": _tags(
            "공동우물", "우물각", "마을우물", "급수소", "샘터정자", "식수대",
            "well-house", "public-well", "covered-well", "water-pavilion", "village-well",
        ),
        "width": 6,
        "height": 5,
        "stamps": [
            {
                "macro": "ridge_span",
                "x": 0, "y": 0, "w": 6,
                "left": "mc_roof_l",
                "mids": ["mc_roof_mA", "mc_roof_mB"],
                "right": "mc_roof_r",
            },
            {"part": "tc2_roof_fern_2w", "x": 3, "y": 1},
            {"part": "ge_wall_plinth_l", "x": 0, "y": 3},
            {"part": "ge_wall_plinth_r", "x": 5, "y": 3},
            {
                "macro": "wall_span",
                "x": 0, "y": 3, "w": 6,
                "left": "mc_wall_field1f_l",
                "mids": ["mc_wall_field1f_mA", "mc_wall_field1f_mB"],
                "right": "mc_wall_field1f_r",
            },
            {"part": "addon_lantern_lit", "x": 0, "y": 3},
            {"part": "cavity_single_1x2", "x": 1, "y": 3},
            {"part": "mc_win_arch_chapel_1w", "x": 2, "y": 3},
            {"part": "c43_addon_cobble_wellhead_2x2", "x": 3, "y": 3},
            {"part": "c01_addon_water_barrel_1x2", "x": 5, "y": 3},
        ],
        "doorEvents": [_door_single(1, 3)],
    })

    # -------------------------------------------------------------------------
    # 10. 6×6 Cobbler's Tiny Repair Stall (`c63_cobbler_tiny_repair_stall`)
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c63_cobbler_tiny_repair_stall",
        "name": "구두수선공 노점 초소형 공방",
        "enName": "Cobbler's Tiny Repair Stall",
        "description": "이끼 초가 도머와 너와지붕 아래 가죽 차양 구두 수선대, 쇠 구두골 모루와 수선 부츠가 걸린 정겨운 6×6 구두수선공 노점 공방.",
        "cat": "town",
        "interior": ["workshop", "shop"],
        "tags": _tags(
            "구두수선소", "신발가게", "가죽수선", "제화공방", "구두장이", "노점공방",
            "cobbler-stall", "shoemaker", "boot-repair", "leather-stall", "tiny-workshop",
        ),
        "width": 6,
        "height": 6,
        "stamps": [
            {
                "macro": "ridge_span",
                "x": 0, "y": 0, "w": 6,
                "left": "lf_roof_shingle_l",
                "mids": ["lf_roof_shingle_mA", "lf_roof_shingle_mB"],
                "right": "lf_roof_shingle_r",
            },
            {"part": "c43_dormer_moss_thatch_2x2", "x": 1, "y": 0},
            {"part": "c37_chimney_stovepipe_1x2", "x": 4, "y": 0},
            {"part": "ge_band_stone_l", "x": 0, "y": 3},
            {"part": "ge_band_stone_r", "x": 5, "y": 3},
            {
                "macro": "band_span",
                "x": 0, "y": 3, "w": 6,
                "left": "nr_band_oak_l",
                "mids": ["nr_band_oak_m"],
                "right": "nr_band_oak_r",
            },
            {"part": "nr_hood_wood_2w", "x": 1, "y": 3},
            {
                "macro": "wall_span",
                "x": 0, "y": 4, "w": 6,
                "left": "ge_wall_plinth_l",
                "mids": ["ge_wall_plinth_m"],
                "right": "ge_wall_plinth_r",
            },
            {"part": "addon_lantern_lit", "x": 0, "y": 4},
            {"part": "cavity_single_1x2", "x": 1, "y": 4},
            {"part": "tc_win_casement_lit_1w", "x": 2, "y": 4},
            {"part": "c63_addon_cobbler_bench_2x2", "x": 3, "y": 4},
            {"part": "c01_addon_water_barrel_1x2", "x": 5, "y": 4},
        ],
        "doorEvents": [_door_single(1, 4)],
    })

    # -------------------------------------------------------------------------
    # 11. 6×6 Dockside Bait & Tackle Hut (`c63_dockside_bait_tackle_hut`)
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c63_dockside_bait_tackle_hut",
        "name": "부두 낚시미끼·어구 오두막",
        "enName": "Dockside Bait & Tackle Hut",
        "description": "방부 목재 널판 평지붕과 도르래 아래 어망 덧창, 가재 통발과 물고기 간판이 놓인 갯내음 물씬 나는 6×6 부두 어구·미끼 상점.",
        "cat": "harbour",
        "interior": ["fisher", "shop"],
        "tags": _tags(
            "낚시점", "어구점", "미끼가게", "부두오두막", "어부초소", "항구가판대",
            "bait-hut", "tackle-shop", "angler-booth", "dockside-hut", "fishing-stall",
        ),
        "width": 6,
        "height": 6,
        "stamps": [
            *_flat_parapet_deck(0, 0, 6, 2, timber_slabs),
            {"part": "c23_roof_gondola_hoist_2x1", "x": 1, "y": 1},
            {"part": "c12_roof_cargo_hoist_2x2", "x": 4, "y": 0},
            *_slate_eave_span(0, 3, 6),
            {"part": "c06_addon_market_awning_4x1", "x": 2, "y": 3},
            {"part": "ge_wall_plinth_l", "x": 0, "y": 4},
            {"part": "ge_wall_plinth_r", "x": 5, "y": 4},
            {
                "macro": "wall_span",
                "x": 0, "y": 4, "w": 6,
                "left": "wt_wall_clap2f_l",
                "mids": ["wt_wall_clap2f_mA", "wt_wall_clap2f_mB"],
                "right": "wt_wall_clap2f_r",
            },
            {"part": "c06_sign_fish_1x1", "x": 0, "y": 4},
            {"part": "cavity_single_1x2", "x": 1, "y": 4},
            {"part": "wt_win_net_shutter_2w", "x": 2, "y": 4},
            {"part": "c48_addon_lobster_traps_2x2", "x": 4, "y": 4},
        ],
        "doorEvents": [_door_single(1, 4)],
    })

    # -------------------------------------------------------------------------
    # 12. 6×6 Herbalist's Micro-Dispensary (`c63_herbalist_micro_dispensary`)
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c63_herbalist_micro_dispensary",
        "name": "약초사 초소형 약제 분배소",
        "enName": "Herbalist's Micro-Dispensary",
        "description": "이끼 돌슬래브 평지붕의 초록 온실 천창과 옥상 약초 화분, 주철 꽃차양·증류기 진열창·약초 건조대를 갖춘 6×6 초소형 약초방.",
        "cat": "town",
        "interior": ["apothecary", "shop"],
        "tags": _tags(
            "약초방", "초소형약국", "포션가판대", "약제분배소", "연금술부스", "약방",
            "dispensary", "micro-apothecary", "herbalist-booth", "potion-stall", "herb-shop",
        ),
        "width": 6,
        "height": 6,
        "stamps": [
            *_flat_parapet_deck(0, 0, 6, 2, moss_slabs),
            {"part": "c14_roof_green_skylight_2x2", "x": 1, "y": 0},
            {"part": "c13_roof_potted_herbs_2x1", "x": 3, "y": 1},
            *_terra_eave_span(0, 3, 6),
            {"part": "c63_addon_iron_flower_canopy_3x1", "x": 1, "y": 3},
            {
                "macro": "wall_span",
                "x": 0, "y": 4, "w": 6,
                "left": "c26_wall_stucco_l",
                "mids": ["c26_wall_stucco_m"],
                "right": "c26_wall_stucco_r",
            },
            {"part": "c05_sign_potion_1x1", "x": 0, "y": 4},
            {"part": "cavity_single_1x2", "x": 1, "y": 4},
            {"part": "c57_win_alchemical_retort_2w", "x": 2, "y": 4},
            {"part": "c43_addon_herb_drying_rack_2x2", "x": 4, "y": 4},
        ],
        "doorEvents": [_door_single(1, 4)],
    })

    # -------------------------------------------------------------------------
    # 13. 6×7 Narrow Brick Baker's Alcove (`c63_narrow_brick_bakers_alcove`)
    #     SD1 Stepped Mass: Forward Left 4w Dutch Bell Gable (`y=6`) + Recessed Right 2w Kiln Wing (`y=5`)
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c63_narrow_brick_bakers_alcove",
        "name": "적벽돌 화덕 제빵 골목가게",
        "enName": "Narrow Brick Baker's Alcove",
        "description": "네덜란드 종형 적벽돌 앞박공 빵가게 옆으로 굴뚝 화덕채가 한 칸 뒤로 물러서고 밀가루 포대가 쌓인 6×7 골목 제빵소.",
        "cat": "town",
        "interior": ["bakery", "shop"],
        "tags": _tags(
            "동네빵집", "골목제빵소", "화덕빵집", "적벽돌베이커리", "소형빵가게",
            "bakers-alcove", "micro-bakery", "brick-bakery", "bread-shop", "oven-alcove",
        ),
        "width": 6,
        "height": 7,
        "stamps": [
            # Recessed Right 2w Brick Oven Flue Annex (`x=4..5, y=1..5`, baseline `y=5`, -1 tile north!)
            {"part": "lf_annex_roof_2w", "x": 4, "y": 1},
            {"part": "c04_chimney_smokestack_2x2", "x": 4, "y": 0},
            {"part": "tc2_wall_brick1f_mA", "x": 4, "y": 4},
            {"part": "tc2_wall_brick1f_r", "x": 5, "y": 4},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 4},
            {"part": "c04_addon_pottery_kiln_2x2", "x": 4, "y": 4},
            *_patio_tiles(4, 6, 2, 1),
            {"part": "c04_addon_grain_sacks_2x1", "x": 4, "y": 6},

            # Forward Left 4w Dutch Bell-Gable Brick Bakery (`x=0..3, y=0..6`, baseline `y=6`)
            {"part": "nr_gable_cap_terra_4w", "x": 0, "y": 0},
            {"part": "c25_dutch_bell_gable_4x3", "x": 0, "y": 1},
            {
                "macro": "band_span",
                "x": 0, "y": 4, "w": 4,
                "left": "tc2_frieze_brick_l",
                "mids": ["tc2_frieze_brick_mA", "tc2_frieze_brick_mB"],
                "right": "tc2_frieze_brick_r",
            },
            {
                "macro": "wall_span",
                "x": 0, "y": 5, "w": 4,
                "left": "tc2_wall_brick1f_l",
                "mids": ["tc2_wall_brick1f_mA", "tc2_wall_brick1f_mB"],
                "right": "tc2_wall_brick1f_r",
            },
            {"part": "c02_sign_bakery_1x1", "x": 0, "y": 5},
            {"part": "cavity_single_1x2", "x": 1, "y": 5},
            {"part": "c02_win_bakery_display_2w", "x": 2, "y": 5},
        ],
        "doorEvents": [_door_single(1, 5)],
    })

    # -------------------------------------------------------------------------
    # 14. 6×7 Stone Gravekeeper's Tool House (`c63_gravekeeper_stone_tool_house`)
    #     SD1 Reversed Stepped Mass: Recessed Left 2w Shrine Niche (`y=5`) + Forward Right 4w Crypt Lodge (`y=6`)
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c63_gravekeeper_stone_tool_house",
        "name": "묘지기 석조 도구·등불 오두막",
        "enName": "Stone Gravekeeper's Tool House",
        "description": "이끼 낀 청석 박공 본채 좌측 뒤로 석조 등불 감실과 묘비 마당이 한 칸 물러선 엄숙한 6×7 묘지기 도구·관리 오두막.",
        "cat": "town",
        "interior": ["storeroom", "chapel"],
        "tags": _tags(
            "묘지기오두막", "묘지관리소", "납골당초소", "석조도구창고", "등불감실",
            "gravekeeper-hut", "sexton-lodge", "cemetery-hut", "tool-house", "crypt-keeper",
        ),
        "width": 6,
        "height": 7,
        "stamps": [
            # Recessed Left 2w Mossy Shrine Alcove (`x=0..1, y=1..5`, baseline `y=5`, -1 tile north!)
            {"part": "sl_roof_hip_l", "x": 0, "y": 1},
            {"part": "ge_wall_stone_l", "x": 0, "y": 4},
            {"part": "ge_wall_stone_mA", "x": 1, "y": 4},
            {"part": "c12_ao_seam_left_1x3", "x": 1, "y": 3},
            {"part": "c63_addon_wayside_lantern_niche_2x2", "x": 0, "y": 4},
            *_patio_tiles(0, 6, 2, 1),
            {"part": "c32_addon_gravestones_2x1", "x": 0, "y": 6},

            # Forward Right 4w Slate-Gable Gravekeeper Lodge (`x=2..5, y=0..6`, baseline `y=6`)
            {"part": "sl_gable_valley_4w", "x": 2, "y": 0},
            {"part": "sl_gable_front_4w", "x": 2, "y": 2},
            {"part": "c32_roof_gargoyle_crest_2x1", "x": 3, "y": 0},
            {
                "macro": "band_span",
                "x": 2, "y": 4, "w": 4,
                "left": "ge_band_stone_l",
                "mids": ["ge_band_stone_m"],
                "right": "ge_band_stone_r",
            },
            {
                "macro": "wall_span",
                "x": 2, "y": 5, "w": 4,
                "left": "ge_wall_plinth_l",
                "mids": ["ge_wall_plinth_m"],
                "right": "ge_wall_plinth_r",
            },
            {"part": "mc_addon_ivy_wall_1x2", "x": 2, "y": 5},
            {"part": "cavity_arch_2x2", "x": 3, "y": 5},
            {"part": "addon_lantern_lit", "x": 5, "y": 5},
        ],
        "doorEvents": [_door_arch(3, 5)],
    })

    # -------------------------------------------------------------------------
    # 15. 6×7 Whitewashed Sea-View Ticket Booth (`c63_whitewash_seaview_ticket_booth`)
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c63_whitewash_seaview_ticket_booth",
        "name": "해안 백회 연락선 매표 부스",
        "enName": "Whitewashed Sea-View Ticket Booth",
        "description": "눈부신 백회 슬래브 평지붕과 테라코타 난간 위에 항해 신호 마스트와 등대 큐폴라가 솟은 6×7 해안 연락선 매표소.",
        "cat": "harbour",
        "interior": ["waiting_room", "shop"],
        "tags": _tags(
            "연락선매표소", "선착장부스", "여객선매표소", "해안키오스크", "항구대합실",
            "ferry-ticket-booth", "harbour-kiosk", "pier-booth", "sea-view-booth", "ticket-office",
        ),
        "width": 6,
        "height": 7,
        "stamps": [
            *_flat_parapet_deck(0, 1, 6, 2, whitewash_slabs, terracotta_parapet=True),
            {"part": "c48_cupola_marine_beacon_2x2", "x": 1, "y": 0},
            {"part": "c18_roof_signal_mast_2x2", "x": 4, "y": 0},
            *_terra_eave_span(0, 4, 6),
            {"part": "c53_addon_terracotta_pergola_3x1", "x": 2, "y": 4},
            {
                "macro": "wall_span",
                "x": 0, "y": 5, "w": 6,
                "left": "c26_wall_stucco_l",
                "mids": ["c26_wall_stucco_m"],
                "right": "c26_wall_stucco_r",
            },
            {"part": "c23_sign_ferry_boat_1x1", "x": 0, "y": 5},
            {"part": "cavity_single_1x2", "x": 1, "y": 5},
            {"part": "c62_win_ticket_booth_2w", "x": 2, "y": 5},
            {"part": "c06_win_porthole_1w", "x": 4, "y": 5},
            {"part": "c18_addon_buoy_ropes_1x2", "x": 5, "y": 5},
        ],
        "doorEvents": [_door_single(1, 5)],
    })

    # -------------------------------------------------------------------------
    # 16. 6×7 Mini Keysmith & Locksmith Shop (`c63_mini_keysmith_locksmith_shop`)
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c63_mini_keysmith_locksmith_shop",
        "name": "열쇠장인·자물쇠 소형 공방",
        "enName": "Mini Keysmith & Locksmith Shop",
        "description": "가파른 청석 박공지붕 아래 열쇠고리 간판, 세밀한 톱니 문장, 철창 접수창과 소형 모루 화덕을 갖춘 6×7 열쇠·자물쇠 세공점.",
        "cat": "town",
        "interior": ["workshop", "shop"],
        "tags": _tags(
            "열쇠공방", "자물쇠가게", "열쇠수리점", "철물점", "금속세공소",
            "keysmith", "locksmith", "key-shop", "lock-workshop", "ironmonger-booth",
        ),
        "width": 6,
        "height": 7,
        "stamps": [
            {"part": "nr_gable_cap_slate_6w", "x": 0, "y": 0},
            {"part": "nr_gable_front_slate_6w", "x": 0, "y": 2},
            {"part": "nr_chimney_twinpot_2x2", "x": 4, "y": 0},
            {"part": "cf_wall_basalt_l", "x": 0, "y": 5},
            {"part": "cf_wall_basalt_r", "x": 5, "y": 5},
            {
                "macro": "wall_span",
                "x": 0, "y": 5, "w": 6,
                "left": "bg_wall_slate1f_l",
                "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
                "right": "bg_wall_slate1f_r",
            },
            {"part": "c09_sign_jail_keys_1x1", "x": 0, "y": 5},
            {"part": "cavity_single_1x2", "x": 1, "y": 5},
            {"part": "c63_win_tollbooth_coin_1w", "x": 2, "y": 5},
            {"part": "c16_sign_gear_1x1", "x": 3, "y": 5},
            {"part": "c04_addon_anvil_forge_2x2", "x": 4, "y": 5},
        ],
        "doorEvents": [_door_single(1, 5)],
    })

    # -------------------------------------------------------------------------
    # 17. 7×6 Turf-Roof Woodsman's Micro-Cabin (`c63_turf_woodsman_micro_cabin`)
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c63_turf_woodsman_micro_cabin",
        "name": "뗏장지붕 산림꾼 통나무 산막",
        "enName": "Turf-Roof Woodsman's Micro-Cabin",
        "description": "양치식물과 들풀이 자라는 두툼한 풀뗏장 평지붕 아래 통나무 처마와 장작 헛간을 갖춘 아늑한 7×6 숲속 산림꾼 통나무 산막.",
        "cat": "town",
        "interior": ["house", "storeroom"],
        "tags": _tags(
            "뗏장지붕", "산림꾼산막", "통나무오두막", "숲속산장", "나무꾼집", "장작헛간",
            "turf-cabin", "sod-roof-hut", "woodsman-cabin", "ranger-hut", "forest-micro-cabin",
        ),
        "width": 7,
        "height": 6,
        "stamps": [
            *_flat_parapet_deck(0, 0, 7, 2, turf_slabs, south_parapet=False),
            {"part": "c43_chimney_rustic_log_1x2", "x": 1, "y": 0},
            {"part": "tc2_roof_fern_2w", "x": 4, "y": 1},
            *[{"part": "c22_turf_eave_log_m", "x": cx, "y": 3} for cx in range(7)],
            {"part": "c43_hood_carved_log_2x1", "x": 2, "y": 3},
            {"part": "ge_wall_plinth_l", "x": 0, "y": 4},
            {"part": "ge_wall_plinth_r", "x": 6, "y": 4},
            {
                "macro": "wall_span",
                "x": 0, "y": 4, "w": 7,
                "left": "wt_wall_cobble1f_l",
                "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
                "right": "wt_wall_cobble1f_r",
            },
            {"part": "c31_sign_pine_ranger_1x1", "x": 0, "y": 4},
            {"part": "ci_win_green_1w", "x": 1, "y": 4},
            {"part": "cavity_single_1x2", "x": 2, "y": 4},
            {"part": "addon_lantern_lit", "x": 3, "y": 4},
            {"part": "tc_win_casement_lit_1w", "x": 4, "y": 4},
            {"part": "c43_addon_woodshed_leanto_2x2", "x": 5, "y": 4},
        ],
        "doorEvents": [_door_single(2, 4)],
    })

    # -------------------------------------------------------------------------
    # 18. 7×6 Street-Lantern Tea & Coffee Kiosk (`c63_street_lantern_tea_kiosk`)
    #     SD1 Stepped Mass: Forward Left 4w Copper Kiosk (`y=5`) + Recessed Right 3w Tea Veranda (`y=4`)
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c63_street_lantern_tea_kiosk",
        "name": "등불 거리 홍차·커피 키오스크",
        "enName": "Street-Lantern Tea & Coffee Kiosk",
        "description": "청록 동판 평지붕의 에스프레소·홍차 부스 옆으로 등불 걸린 야외 카페 벤치 테라스가 한 칸 물러선 낭만적인 7×6 거리 다방 키오스크.",
        "cat": "town",
        "interior": ["shop", "waiting_room"],
        "tags": _tags(
            "커피키오스크", "홍차부스", "길거리카페", "등불찻집", "테라스다방", "티하우스",
            "tea-kiosk", "coffee-booth", "street-cafe", "espresso-stand", "lantern-cafe",
        ),
        "width": 7,
        "height": 6,
        "stamps": [
            # Recessed Right 3w Open Tea Bench Loggia (`x=4..6, y=0..4`, baseline `y=4`, -1 tile north!)
            *_flat_parapet_deck(4, 0, 3, 2, copper_slabs, terracotta_parapet=True, west_parapet=False),
            {"part": "c13_roof_potted_herbs_2x1", "x": 4, "y": 1},
            {"part": "c26_wall_stucco_m", "x": 4, "y": 3},
            {"part": "c26_wall_stucco_m", "x": 5, "y": 3},
            {"part": "c26_wall_stucco_r", "x": 6, "y": 3},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 3},
            {"part": "c50_addon_recessed_cafe_bench_3x2", "x": 4, "y": 3},
            *_patio_tiles(4, 5, 3, 1),
            {"part": "c03_addon_tavern_table_2x1", "x": 4, "y": 5},
            {"part": "c51_addon_parisian_lamp_1x2", "x": 6, "y": 4},

            # Forward Left 4w Copper-Roof Tea & Coffee Kiosk (`x=0..3, y=0..5`, baseline `y=5`)
            *_flat_parapet_deck(0, 0, 4, 2, copper_slabs, terracotta_parapet=True),
            {"part": "c15_roof_steam_vent_1x2", "x": 1, "y": 0},
            *_terra_eave_span(0, 3, 4),
            {"part": "c63_addon_iron_flower_canopy_3x1", "x": 1, "y": 3},
            {
                "macro": "wall_span",
                "x": 0, "y": 4, "w": 4,
                "left": "c26_wall_stucco_l",
                "mids": ["c26_wall_stucco_m"],
                "right": "c26_wall_stucco_r",
            },
            {"part": "c14_sign_coffee_1x1", "x": 0, "y": 4},
            {"part": "cavity_single_1x2", "x": 1, "y": 4},
            {"part": "tc_win_shop_awning_2w", "x": 2, "y": 4},
        ],
        "doorEvents": [_door_single(1, 4)],
    })

    # -------------------------------------------------------------------------
    # 19. 7×7 Compact Half-Timber Artisan Cottage (`c63_halftimber_artisan_cottage`)
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c63_halftimber_artisan_cottage",
        "name": "반목조 장인 공방 소형 코티지",
        "enName": "Compact Half-Timber Artisan Cottage",
        "description": "주황 기와 반목조 앞박공과 벽난로 굴뚝 아래 화분 창문과 가죽 차양 야외 수선 작업대가 어우러진 동화풍 7×7 장인 코티지.",
        "cat": "town",
        "interior": ["house", "workshop"],
        "tags": _tags(
            "반목조코티지", "장인오두막", "공방겸주택", "소형살림집", "동화풍민가",
            "artisan-cottage", "halftimber-home", "craftsman-hut", "storybook-micro-home",
        ),
        "width": 7,
        "height": 7,
        "stamps": [
            {
                "macro": "ridge_span",
                "x": 0, "y": 0, "w": 7,
                "left": "tc_roof_hip_l",
                "mids": ["tc_roof_hip_mA", "tc_roof_hip_mB", "tc_roof_hip_mA"],
                "right": "tc_roof_hip_r",
            },
            {"part": "c01_gable_timber_terra_7w", "x": 0, "y": 1},
            {"part": "ci_chimney_hearth_2x2", "x": 5, "y": 0},
            {"part": "ge_band_stone_l", "x": 0, "y": 4},
            {"part": "ge_band_stone_r", "x": 6, "y": 4},
            {
                "macro": "band_span",
                "x": 0, "y": 4, "w": 7,
                "left": "tc_band_oak_l",
                "mids": ["tc_band_oak_m"],
                "right": "tc_band_oak_r",
            },
            {"part": "ge_wall_plinth_l", "x": 0, "y": 5},
            {"part": "ge_wall_plinth_r", "x": 6, "y": 5},
            {
                "macro": "wall_span",
                "x": 0, "y": 5, "w": 7,
                "left": "tc_wall_stone1f_l",
                "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"],
                "right": "tc_wall_stone1f_r",
            },
            {"part": "addon_lantern_lit", "x": 0, "y": 5},
            {"part": "ci_win_green_flowerbox_2w", "x": 1, "y": 5},
            {"part": "cavity_single_1x2", "x": 3, "y": 5},
            {"part": "c63_addon_cobbler_bench_2x2", "x": 4, "y": 5},
            {"part": "c01_addon_water_barrel_1x2", "x": 6, "y": 5},
        ],
        "doorEvents": [_door_single(3, 5)],
    })

    # -------------------------------------------------------------------------
    # 20. 7×7 Mini Courtyard Messenger Outpost (`c63_courtyard_messenger_outpost`)
    #     SD1 Stepped Courtyard Mass: Forward Left 4w Dovecote Tower (`y=6`) + Recessed Right 3w Dispatch Wing (`y=5`)
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c63_courtyard_messenger_outpost",
        "name": "소형 중정 파발·전령 초소",
        "enName": "Mini Courtyard Messenger Outpost",
        "description": "목조 전서구 탑을 얹은 석조 망루 본채 옆으로 파발 접수채와 공고판 앞마당이 한 칸 물러선 7×7 소형 중정 전령 초소.",
        "cat": "castle",
        "interior": ["guard_room", "waiting_room"],
        "tags": _tags(
            "파발초소", "전령기지", "소형중정", "역참초소", "연락초소", "우편망루",
            "messenger-outpost", "courier-station", "dispatch-post", "mini-courtyard", "relay-post",
        ),
        "width": 7,
        "height": 7,
        "stamps": [
            # Recessed Right 3w Slate-Slab Dispatch Wing (`x=4..6, y=1..5`, baseline `y=5`, -1 tile north!)
            *_flat_parapet_deck(4, 1, 3, 2, slate_slabs, west_parapet=False),
            {"part": "c11_roof_skylight_2x1", "x": 4, "y": 2},
            {
                "macro": "wall_span",
                "x": 4, "y": 4, "w": 3,
                "left": "ge_wall_plinth_l",
                "mids": ["ge_wall_plinth_m"],
                "right": "ge_wall_plinth_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 4},
            {"part": "c63_win_tollbooth_coin_1w", "x": 5, "y": 4},
            {"part": "c56_sign_postal_letterbox_1x2", "x": 6, "y": 4},
            *_patio_tiles(4, 6, 3, 1),
            {"part": "c07_addon_notice_board_2x1", "x": 4, "y": 6},

            # Forward Left 4w Dovecote Stone Post Tower (`x=0..3, y=0..6`, baseline `y=6`)
            *_flat_parapet_deck(0, 0, 4, 2, slate_slabs),
            {"part": "c63_crown_wooden_dovecote_3x2", "x": 0, "y": 0},
            *_slate_eave_span(0, 3, 4),
            {
                "macro": "band_span",
                "x": 0, "y": 4, "w": 4,
                "left": "ge_band_stone_l",
                "mids": ["ge_band_stone_m"],
                "right": "ge_band_stone_r",
            },
            {
                "macro": "wall_span",
                "x": 0, "y": 5, "w": 4,
                "left": "ge_wall_stone_l",
                "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"],
                "right": "ge_wall_stone_r",
            },
            {"part": "c09_banner_shield_1x2", "x": 0, "y": 5},
            {"part": "cavity_arch_2x2", "x": 1, "y": 5},
            {"part": "addon_lantern_lit", "x": 3, "y": 5},
        ],
        "doorEvents": [_door_arch(1, 5)],
    })

    return buildings


# =============================================================================
# PART D — ANTI-PROSECUTOR ZERO-DEFECT AUDIT & PACK EMISSION
# =============================================================================


def _run_prosecutor_audit(buildings: list[dict[str, Any]], lib: UnifiedPartLibrary) -> None:
    assert len(buildings) == 20, f"Expected exactly 20 buildings, got {len(buildings)}"
    seen_ids: set[str] = set()

    for idx, b in enumerate(buildings, start=1):
        bid = str(b["id"])
        assert bid.startswith("c63_") and bid not in seen_ids, f"Invalid/duplicate id: {bid}"
        seen_ids.add(bid)

        w, h = int(b["width"]), int(b["height"])
        assert 4 <= w <= 7 and 5 <= h <= 7, f"{bid}: footprint {w}x{h} outside compact 4x5..7x7 range"
        assert b["cat"] in ("town", "harbour", "castle"), f"{bid}: invalid cat {b['cat']}"
        assert b["interior"] and set(b["interior"]).issubset(CANONICAL_INTERIORS), (
            f"{bid}: non-canonical interior {b['interior']}"
        )
        doors = b.get("doorEvents") or []
        assert len(doors) >= 1, f"#{idx:02d} {bid}: missing doors"

        res = lib.compile_building(b, LayeredTileAtlas(), render_images=True)
        assert res["pixelDiff"] == 0, f"{bid}: pixelDiff={res['pixelDiff']}"
        alpha = np.asarray(res["closedImage"])[:, :, 3]
        h_px, _ = alpha.shape

        for tx in range(w):
            x_lo = tx * 16 + 4
            x_hi = tx * 16 + 12
            col_any = (alpha[:, x_lo:x_hi] == 255).any(axis=1)
            ys = np.where(col_any)[0]
            assert len(ys) >= 48, f"{bid}: column tx={tx} lacks grounded wall+roof volume ({len(ys)}px)"
            # Grounded wing baseline check (no overhanging roofs floating in empty air)
            assert int(ys.max()) >= (h - 2) * 16 - 1, (
                f"{bid}: overhanging/floating column tx={tx}, max_y={ys.max()}/{h_px - 1}"
            )
            # Zero horizontal gap inside grounded mass
            bot_y = int(ys[-1])
            top_contig = bot_y
            while top_contig > 0 and (alpha[top_contig - 1, tx * 16 : (tx + 1) * 16] > 0).any():
                top_contig -= 1
            span = bot_y - top_contig + 1
            assert span >= 56, f"{bid}: horizontal gap or thin mass at tx={tx} (span={span}px)"


def main() -> None:
    saved_parts = author_c63_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])
    buildings = build_20_compact_micro_buildings()
    _run_prosecutor_audit(buildings, lib)

    pack_doc = emit_pack_outputs(
        PACK_SLUG,
        PACK_TITLE,
        OUT_DIR,
        buildings,
        lib,
        featured_gif_index=3,
    )
    tier_counts: dict[str, int] = {}
    for b in pack_doc["buildings"]:
        tier_counts[b["tier"]] = tier_counts.get(b["tier"], 0) + 1
    print(
        json.dumps(
            {
                "status": "ok",
                "packSlug": pack_doc["packSlug"],
                "newPartsCount": len(saved_parts),
                "typesCount": pack_doc["typesCount"],
                "unique2LayerTiles": pack_doc["unique2LayerTiles"],
                "pvErrors": pack_doc["pvErrors"],
                "overlapErrors": pack_doc["overlapErrors"],
                "tierCounts": tier_counts,
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
