#!/usr/bin/env python3
"""Category 62 (`cat62_entertainment_guilds_20` — 극장·오페라·콘서트홀·미술관·투기장·전문길드 본부 20종) Builder.

Authors 6 brand-new 16px signature parts (`c62_*`) locked strictly to the 91-color
`beodeul-city.json` palette (`pv=0`, `av=0`, `#000000=0px`), then assembles 20 genuinely
diverse cultural & specialist guild buildings obeying `building-gen-v2` Spatial Depth
Laws (`SD1`–`SD5`) and Mandatory Anti-Prosecutor Zero-Defect Rules:

Part A — 6 Signature `c62_*` Modular Parts:
  1. `c62_win_ticket_booth_2w` (`2x2`)          — ornate brass & velvet theater/exchange ticket-booth window
  2. `c62_crown_crossed_swords_crest_4x2` (`4x2`) — crossed-swords & shield adventurer/guild crest pediment
  3. `c62_banner_golden_harp_1x2` (`1x2`)       — royal indigo & gold swan-neck concert harp vertical banner
  4. `c62_finial_striped_pavilion_3x2` (`3x2`)  — crimson-and-ivory striped festival pavilion cupola & pennant
  5. `c62_addon_sculpture_pedestal_2x2` (`2x2`) — classical marble muse sculpture on plinth with velvet ropes
  6. `c62_addon_bounty_shelter_3x2` (`3x2`)     — pitched slate & oak covered 3-bay quest/bounty-board shelter

Part B — 20 Distinct Entertainment Venues & Specialist Faction Guild HQs:
  01. `c62_grand_red_marquee_opera`      — 진홍 마키 그랜드 오페라하우스 (16×11)
  02. `c62_street_puppet_playhouse`      — 거리 인형극·마리오네트 소극장 (9×9)
  03. `c62_symphony_golden_lyre_hall`    — 황금하프 교향악 콘서트홀 (14×11)
  04. `c62_marble_sculpture_gallery`     — 백대리석 미술·조각 갤러리 (15×10)
  05. `c62_gladiator_arena_twin_gate`    — 쌍탑 검투사 콜로세움 대관문 (14×10)
  06. `c62_bard_minstrel_conservatory`   — 음유시인·민스트럴 음악원 (12×10)
  07. `c62_comedy_vaudeville_playhouse`  — 희극·보드빌 버라이어티 극장 (11×10)
  08. `c62_illusionist_magic_hall`       — 환영술사·무대마술 미스터리관 (11×10)
  09. `c62_lantern_music_cabaret`        — 등불 야상곡·뮤직 카바레 (12×9)
  10. `c62_chamber_recital_pavilion`     — 실내악·현악 사중주 파빌리온 (10×10)
  11. `c62_grand_adventurers_guildhall`  — 대모험가 퀘스트·길드 대본관 (15×11)
  12. `c62_mercenary_sellsword_chapter`  — 철검 용병단·무장 지부 회관 (13×10)
  13. `c62_bounty_hunters_lockup_hall`   — 현상금 사냥꾼 구치·수배 본부 (11×9)
  14. `c62_cartographers_explorers_hq`   — 지도제작자·대탐험가 학회관 (12×10)
  15. `c62_pigeon_post_dovecote_hq`      — 전서구 파발·비둘기탑 우편 본청 (11×10)
  16. `c62_miners_engineers_crane_guild` — 광부·공병 크레인 기술길드 (13×10)
  17. `c62_foresters_rangers_timber_guild` — 산림감시관·레인저 통나무 길드 (12×9)
  18. `c62_merchants_bankers_exchange`   — 대상단·은행가 교역 거래소 (14×10)
  19. `c62_alchemists_herbalists_guild`  — 연금술사·약초학자 조합 회관 (13×10)
  20. `c62_inter_guild_grand_assembly`   — 범길드 대평의회·연합 의사당 (16×11)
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

PACK_SLUG = "cat62_entertainment_guilds_20"
PACK_TITLE = "극장·콘서트홀·미술관·투기장·전문길드 20종"
OUT_DIR = BGEN_ROOT / "catalog100" / PACK_SLUG
PARTS_DIR = OUT_DIR / "parts"

CANONICAL_INTERIORS = {
    "great_hall",
    "tavern",
    "guild",
    "waiting_room",
    "study",
    "library",
    "barracks",
    "guard_room",
    "workshop",
    "shop",
    "inn",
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
C_TEAL_HI = pal_color("#3fa2ae")

C_IRON0 = pal_color("#262729")
C_IRON1 = pal_color("#37383c")
C_IRON2 = pal_color("#4b4b52")
C_SLATE_MD = pal_color("#5a5b62")
C_GREY_SH = pal_color("#777579")
C_SLATE_LT = pal_color("#797a84")
C_STONE_MD = pal_color("#929391")
C_STONE_LT = pal_color("#a8aaa7")
C_ASHLAR_A = pal_color("#c4c6c3")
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
C_BRONZE = pal_color("#ad793e")
C_BRONZE_SH = pal_color("#885a26")

C_WOOD0 = pal_color("#1e150a")
C_WOOD1 = pal_color("#22150c")
C_WOOD2 = pal_color("#312210")
C_WOOD3 = pal_color("#452a17")
C_WOOD4 = pal_color("#653f23")
C_WOOD5 = pal_color("#744c2a")
C_WOOD6 = pal_color("#9b5d2b")
C_TERRA_HI = pal_color("#b85530")

C_VELVET_0 = pal_color("#341826")
C_VELVET_1 = pal_color("#502120")
C_PLUM_DK = pal_color("#4d2338")
C_BURGUNDY = pal_color("#5f2b45")
C_RED_SH = pal_color("#6b2c2b")
C_RED_MD = pal_color("#793130")
C_RED_LT = pal_color("#8a3837")
C_RED_HI = pal_color("#923b3a")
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
# PART A — AUTHOR 6 SIGNATURE `c62_*` 16PX MODULAR PARTS
# =============================================================================


def make_c62_win_ticket_booth_2w() -> Image.Image:
    """`c62_win_ticket_booth_2w` (`32x32`): ornate brass & crimson-velvet box-office / teller window."""
    cv = OverlayCanvas(2, 2)

    # 1. Arched gilded bronze & crimson-enamel marquee crown (`x=3..28, y=2..6`)
    cv.hline(8, 23, 2, C_IRON0)
    cv.hline(6, 25, 3, C_GOLD_HI)
    cv.rect(4, 4, 27, 6, C_BRONZE_SH)
    cv.hline(4, 27, 4, C_GOLD)
    cv.rect(6, 5, 25, 6, C_CRIMSON)
    # Central golden star medallion + marquee bulbs
    cv.rect(14, 2, 17, 5, C_GOLD)
    cv.hline(15, 16, 3, C_WHITE)
    for bx in (7, 11, 20, 24):
        cv.px(bx, 5, C_GOLD_HI)
    cv.vline(3, 4, 23, C_IRON0)
    cv.vline(28, 4, 25, C_IRON0)
    cv.vline(29, 6, 26, C_IRON0)  # subtle east drop shadow

    # 2. Fluted white-marble side pilasters (`x=4..5` and `x=26..27`, `y=7..22`)
    cv.rect(4, 7, 5, 22, C_ALABASTER)
    cv.vline(4, 7, 22, C_WHITE)
    cv.rect(26, 7, 27, 22, C_ASHLAR_A)
    cv.vline(27, 7, 22, C_STONE_MD)
    # Brass rosettes on pilasters
    cv.px(4, 9, C_GOLD)
    cv.px(26, 9, C_GOLD)

    # 3. Warm-lit interior teller booth + crimson velvet curtains (`x=6..25, y=7..22`)
    cv.rect(6, 7, 25, 22, C_WOOD1)
    cv.rect(9, 8, 22, 21, C_AMBER)
    cv.rect(11, 9, 20, 19, C_GOLD)
    cv.rect(13, 10, 18, 16, C_GOLD_HI)
    cv.hline(14, 17, 11, C_WHITE)  # warm interior teller lamp glow

    # Scalloped crimson velvet side curtains (`x=6..9` & `x=22..25`)
    for y in range(7, 22):
        w_curt = 4 if y < 12 else (3 if y < 17 else 2)
        for dx in range(w_curt):
            cv.px(6 + dx, y, C_CRIMSON if dx == 0 else (C_RED_MD if dx == 1 else C_VELVET_1))
            cv.px(25 - dx, y, C_VELVET_1 if dx == 0 else C_RED_MD)

    # 4. Wrought-brass vertical teller grille + arched ticket pass-through slot (`y=7..22`)
    cv.hline(6, 25, 7, C_IRON0)
    cv.hline(6, 25, 13, C_BRASS)
    for gx in (10, 13, 18, 21):
        cv.vline(gx, 8, 22, C_BRASS if gx < 16 else C_BRONZE_SH)
    # Arched brass speak/coin pass-through opening at bottom center (`x=13..18, y=17..22`)
    cv.hline(14, 17, 17, C_GOLD_HI)
    cv.vline(13, 18, 22, C_GOLD_HI)
    cv.vline(18, 18, 22, C_BRONZE)
    cv.rect(14, 18, 17, 22, C_WOOD0)
    cv.hline(14, 17, 21, C_GOLD)  # gleaming coin/ticket tray inside slot

    # 5. Projecting carved white-marble counter ledge + ticket stubs + corbels (`y=23..28`)
    cv.hline(2, 29, 23, C_WHITE)
    cv.hline(20, 29, 23, C_ALABASTER)
    cv.hline(2, 29, 24, C_ASHLAR_A)
    cv.hline(2, 29, 25, C_IRON1)
    # Tiny golden coins & ivory ticket stub on counter
    cv.hline(8, 10, 22, C_IVORY_HI)
    cv.px(21, 22, C_GOLD_HI)
    cv.px(22, 22, C_GOLD)
    # Twin carved stone corbels + under-sill shadow (`y=26..28`)
    cv.hline(4, 28, 26, C_IRON0)
    for cx in (6, 24):
        cv.rect(cx, 26, cx + 1, 28, C_STONE_LT)
        cv.px(cx + 2, 27, C_IRON0)

    return cv.to_overlay_image("c62_win_ticket_booth_2w")


def make_c62_crown_crossed_swords_crest_4x2() -> Image.Image:
    """`c62_crown_crossed_swords_crest_4x2` (`64x32`): crossed-swords & shield guild pediment."""
    cv = OverlayCanvas(4, 2)

    # 1. Triangular carved limestone & bronze guild pediment (`x=3..60, y=3..25`)
    for y in range(4, 26):
        t = y - 4  # 0..21
        half_w = 3 + (t * 26) // 21  # 3 -> 29 (`x=3..60`)
        xl = 31 - half_w
        xr = 32 + half_w
        cv.px(xl - 1, y, C_IRON0)
        cv.px(xr + 1, y, C_IRON0)
        if xr + 2 < 63 and y >= 8:
            cv.px(xr + 2, y, C_IRON0)  # crisp east drop shadow
        for x in range(xl, xr + 1):
            if x <= xl + 2:
                col = C_WHITE if x == xl else C_IVORY_HI
            elif x >= xr - 2:
                col = C_PL_MID if x == xr else C_IVORY_A
            elif y <= 6:
                col = C_GOLD_HI
            else:
                # Deep burgundy-and-slate recessed tympanum field
                col = C_VELVET_0 if (x + y) % 3 == 0 else C_IRON1
            cv.px(x, y, col)

    # Golden apex finial (`x=29..34, y=1..4`)
    cv.hline(31, 32, 1, C_WHITE)
    cv.hline(30, 33, 2, C_GOLD_HI)
    cv.hline(29, 34, 3, C_GOLD)

    # 2. Emerald-green laurel wreath branches flanking the crest (`x=17..25` & `x=38..46, y=16..23`)
    for step in range(7):
        lx, ly = 24 - step, 22 - (step // 2)
        rx, ry = 39 + step, 22 - (step // 2)
        cv.px(lx, ly, C_GRN_HI if step % 2 == 0 else C_GRN_LT)
        cv.px(lx, ly + 1, C_GRN_DK)
        cv.px(rx, ry, C_GRN_LT if step % 2 == 0 else C_GRN_MD)
        cv.px(rx, ry + 1, C_GRN_DK)

    # 3. Gleaming Crossed Steel Broadswords (`(18,23)->(45,9)` and `(45,23)->(18,9)`)
    for i in range(15):
        y = 23 - i
        x_l2r = 19 + (i * 25) // 14
        x_r2l = 44 - (i * 25) // 14
        if i <= 2:
            # Golden pommels & leather grips
            cv.px(x_l2r, y, C_GOLD_HI if i == 0 else C_WOOD5)
            cv.px(x_l2r + 1, y, C_GOLD)
            cv.px(x_r2l, y, C_GOLD if i == 0 else C_WOOD4)
            cv.px(x_r2l - 1, y, C_BRASS)
        elif i == 3:
            # Wide golden crossguards
            cv.hline(x_l2r - 1, x_l2r + 2, y, C_GOLD_HI)
            cv.hline(x_r2l - 2, x_r2l + 1, y, C_GOLD)
        else:
            # Tempered white-steel blades
            cv.px(x_l2r, y, C_WHITE)
            cv.px(x_l2r + 1, y, C_ASHLAR_A)
            cv.px(x_r2l, y, C_WHITE)
            cv.px(x_r2l - 1, y, C_STONE_LT)

    # 4. Central Royal Crimson & Gold Heater Shield Boss (`x=27..36, y=11..22`)
    for y in range(11, 23):
        inset = 0 if y <= 17 else (y - 17) // 2
        x0, x1 = 27 + inset, 36 - inset
        cv.px(x0 - 1, y, C_IRON0)
        cv.px(x1 + 1, y, C_IRON0)
        for x in range(x0, x1 + 1):
            if y == 11 or x in (x0, x1) or y == 22:
                col = C_GOLD_HI if (x <= 31 and y <= 18) else C_GOLD
            else:
                col = C_CRIMSON if x <= 31 else C_RED_MD
            cv.px(x, y, col)
    # 4-point golden compass star on shield heart
    cv.vline(31, 13, 19, C_GOLD_HI)
    cv.vline(32, 13, 19, C_GOLD)
    cv.hline(29, 34, 16, C_GOLD_HI)
    cv.px(31, 16, C_WHITE)

    # 5. Horizontal Molded Cornice Base + Dentils (`x=2..61, y=25..29`, keeping `y=30..31` transparent)
    cv.hline(2, 61, 25, C_WHITE)
    cv.hline(2, 61, 26, C_IVORY_B)
    for x in range(3, 61):
        cv.px(x, 27, C_GOLD if x % 4 in (0, 1) else C_PL_SHD)
    cv.hline(2, 61, 28, C_IRON1)
    cv.hline(3, 62, 29, C_IRON0)

    return cv.to_overlay_image("c62_crown_crossed_swords_crest_4x2")


def make_c62_banner_golden_harp_1x2() -> Image.Image:
    """`c62_banner_golden_harp_1x2` (`16x32`): royal indigo-azure & gold concert harp vertical banner."""
    cv = OverlayCanvas(1, 2)

    # 1. Gilded brass crossbar (`x=2..13, y=2..3`) + finials & wrought-iron wall bracket
    cv.px(7, 1, C_IRON0)
    cv.px(8, 1, C_IRON2)
    cv.hline(2, 13, 2, C_GOLD_HI)
    cv.hline(2, 13, 3, C_BRONZE_SH)
    cv.rect(1, 2, 2, 3, C_GOLD)
    cv.px(1, 2, C_WHITE)
    cv.rect(13, 2, 14, 3, C_GOLD)

    # 2. Royal cobalt-indigo velvet drape (`x=4..11, y=4..25`) + 1px cast shadow (`x=12`)
    cv.vline(12, 4, 27, C_NAVY0)
    for y in range(4, 25):
        for x in range(4, 12):
            if x == 4:
                col = C_GOLD_HI if y % 2 == 0 else C_GOLD
            elif x == 11:
                col = C_GOLD if y % 2 == 0 else C_BRASS
            elif x in (5, 6):
                col = C_AZURE if y < 17 else C_COBALT
            elif x in (7, 8):
                col = C_INDIGO_MD
            else:
                col = C_INDIGO_DK
            cv.px(x, y, col)

    # 3. Embroidered Swan-Neck Golden Concert Harp (`x=5..10, y=8..19`)
    cv.vline(6, 8, 18, C_GOLD_HI)  # straight forepillar
    cv.px(6, 8, C_WHITE)
    # Sweeping harmonic curve (`y=8..10`)
    cv.px(7, 9, C_GOLD_HI)
    cv.px(8, 10, C_GOLD_HI)
    cv.px(9, 9, C_GOLD)
    cv.px(10, 8, C_GOLD_HI)
    # Angled golden soundboard (`x=9..10, y=10..17` -> `x=7..8, y=18`)
    cv.vline(10, 9, 14, C_GOLD)
    cv.vline(9, 13, 17, C_BRASS)
    cv.hline(6, 9, 18, C_GOLD)
    cv.hline(6, 9, 19, C_GOLD_HI)  # harp pedestal base
    # Gleaming silver-white strings (`x=7..8, y=11..17`)
    cv.vline(7, 10, 17, C_WHITE)
    cv.vline(8, 11, 17, C_LAVENDER)
    cv.hline(5, 10, 22, C_GOLD)  # lower brocade trim bar

    # 4. Swallowtail indigo-and-gold bottom hem (`y=25..28`) + hanging gold tassels (`y=29..30`)
    for dy in range(4):
        y = 25 + dy
        if dy < 2:
            cv.hline(4, 6, y, C_COBALT)
            cv.hline(9, 11, y, C_INDIGO_DK)
            cv.px(4, y, C_GOLD)
            cv.px(11, y, C_BRASS)
        else:
            cv.px(5, y, C_GOLD)
            cv.px(10, y, C_BRASS)
    cv.px(5, 29, C_GOLD_HI)
    cv.px(5, 30, C_GOLD)
    cv.px(10, 29, C_GOLD)
    cv.px(10, 30, C_BRASS)

    return cv.to_overlay_image("c62_banner_golden_harp_1x2")


def make_c62_finial_striped_pavilion_3x2() -> Image.Image:
    """`c62_finial_striped_pavilion_3x2` (`48x32`): festival crimson-and-ivory striped pavilion cupola."""
    cv = OverlayCanvas(3, 2)

    # 1. Rooftop cast shadow (`x=7..42, y=29`) + octagonal limestone curb (`x=6..41, y=25..28`)
    cv.hline(7, 42, 29, C_IRON0)
    cv.vline(42, 19, 29, C_IRON0)
    cv.hline(6, 41, 25, C_WHITE)
    cv.rect(6, 26, 41, 27, C_IVORY_A)
    cv.hline(6, 41, 28, C_IRON1)
    cv.vline(6, 25, 28, C_WHITE)
    cv.vline(41, 25, 28, C_PL_SHD)

    # 2. Warm-lit octagonal timber & brass lantern drum (`x=8..39, y=19..24`)
    cv.rect(8, 19, 39, 24, C_WOOD3)
    cv.hline(8, 39, 19, C_WOOD0)
    cv.vline(8, 19, 24, C_BRASS)
    cv.vline(39, 19, 24, C_WOOD1)
    for wx in (11, 18, 26, 33):
        cv.rect(wx, 20, wx + 3, 23, C_GOLD)
        cv.rect(wx + 1, 20, wx + 2, 22, C_GOLD_HI)
        cv.px(wx + 1, 20, C_WHITE)
        cv.vline(wx - 1, 19, 24, C_WOOD5)

    # 3. Sloped 3/4 Crimson & Ivory Striped Festival Canopy (`y=8..17`, gentle bevel SD3!)
    for y in range(8, 18):
        t = y - 8  # 0..9
        half_w = 6 + (t * 14) // 9  # 6 -> 20 (`x=3..44`)
        xl = 23 - half_w
        xr = 24 + half_w
        cv.px(xl - 1, y, C_VELVET_0)
        cv.px(xr + 1, y, C_VELVET_0)
        for x in range(xl, xr + 1):
            # Radial stripe index converging gently toward apex
            rel = ((x - 23) * 9) // max(5, half_w)
            stripe = (rel + 12) // 3
            is_crimson = stripe % 2 == 0
            if is_crimson:
                col = C_RED_HI if (y <= 10 and x < 26) else (C_CRIMSON if x < 30 else C_RED_MD)
            else:
                col = C_WHITE if (y <= 10 and x < 25) else (C_IVORY_HI if x < 30 else C_IVORY_A)
            cv.px(x, y, col)

    # Scalloped golden valance fringe along canopy eave (`x=3..44, y=18`)
    for x in range(3, 45):
        cv.px(x, 18, C_GOLD_HI if x % 3 == 0 else (C_CRIMSON if x % 3 == 1 else C_GOLD))

    # 4. Gilded finial mast (`x=23..24, y=2..8`) + fluttering crimson-gold pennant (`x=25..34, y=2..5`)
    cv.hline(17, 30, 8, C_GOLD_HI)
    cv.vline(23, 2, 7, C_GOLD_HI)
    cv.vline(24, 2, 7, C_BRONZE)
    cv.px(23, 1, C_WHITE)
    cv.hline(25, 33, 2, C_GOLD_HI)
    cv.hline(25, 34, 3, C_CRIMSON)
    cv.hline(25, 32, 4, C_CRIMSON)
    cv.hline(25, 29, 5, C_GOLD)

    return cv.to_overlay_image("c62_finial_striped_pavilion_3x2")


def make_c62_addon_sculpture_pedestal_2x2() -> Image.Image:
    """`c62_addon_sculpture_pedestal_2x2` (`32x32`): marble muse sculpture on plinth with velvet ropes."""
    cv = OverlayCanvas(2, 2)

    # 1. Ground contact shadow (`x=3..28, y=29..30`, keeping `y=31` transparent)
    cv.hline(3, 28, 29, C_IRON0)
    cv.hline(8, 24, 30, C_IRON0)

    # 2. Fluted white-marble museum pedestal plinth (`x=9..22, y=18..28`)
    cv.hline(9, 22, 18, C_WHITE)
    cv.hline(9, 22, 19, C_ALABASTER)
    cv.rect(10, 20, 21, 26, C_ALABASTER)
    cv.vline(9, 18, 28, C_IRON1)
    cv.vline(10, 20, 26, C_WHITE)
    cv.vline(21, 20, 26, C_STONE_MD)
    cv.vline(22, 18, 28, C_IRON0)
    # Inscribed gilded bronze museum plaque (`x=13..18, y=22..24`)
    cv.rect(13, 22, 18, 24, C_GOLD)
    cv.hline(14, 17, 23, C_BRONZE_SH)
    # Stepped marble base (`x=8..23, y=27..28`)
    cv.hline(8, 23, 27, C_WHITE)
    cv.hline(8, 23, 28, C_STONE_MD)

    # 3. Classical Alabaster Winged-Muse Sculpture (`x=8..23, y=4..17`)
    # Sculpted marble drapery & torso (`x=12..19, y=10..17`)
    cv.rect(12, 10, 19, 17, C_ALABASTER)
    cv.vline(11, 11, 17, C_IRON1)
    cv.vline(20, 11, 17, C_IRON0)
    cv.vline(12, 10, 17, C_WHITE)
    cv.vline(13, 11, 16, C_WHITE)
    cv.vline(18, 11, 17, C_ASHLAR_A)
    cv.vline(19, 11, 17, C_STONE_MD)
    cv.px(15, 13, C_STONE_LT)  # classical toga fold
    cv.px(16, 15, C_STONE_LT)

    # Classical head + golden laurel wreath (`x=13..17, y=4..9`)
    cv.hline(14, 17, 4, C_IRON1)
    cv.rect(14, 5, 17, 8, C_WHITE)
    cv.vline(13, 5, 8, C_IRON1)
    cv.vline(18, 5, 8, C_IRON1)
    cv.vline(17, 6, 8, C_ASHLAR_A)
    cv.hline(14, 17, 5, C_GOLD_HI)  # golden Apollo/Muse laurel crown
    cv.hline(15, 16, 9, C_ALABASTER)

    # Raised marble wing on left (`x=8..11, y=6..12`)
    for wy in range(6, 13):
        wx0 = 8 if wy <= 9 else 9
        cv.px(wx0 - 1, wy, C_IRON1)
        cv.hline(wx0, 11, wy, C_WHITE if wy <= 8 else C_ALABASTER)

    # Miniature golden lyre cradled on right (`x=20..23, y=8..12`)
    cv.vline(20, 8, 12, C_GOLD_HI)
    cv.vline(23, 8, 12, C_GOLD)
    cv.hline(20, 23, 12, C_BRASS)
    cv.vline(21, 9, 11, C_WHITE)
    cv.vline(22, 9, 11, C_IRON0)

    # 4. Brass gallery stanchions (`x=4..5` & `x=26..27, y=21..28`) + crimson velvet ropes
    for sx in (4, 26):
        cv.px(sx, 20, C_WHITE)
        cv.rect(sx, 21, sx + 1, 21, C_GOLD_HI)
        cv.vline(sx, 22, 27, C_GOLD)
        cv.vline(sx + 1, 22, 27, C_BRONZE_SH)
        cv.hline(sx - 1, sx + 2, 28, C_BRASS)
    # Draped velvet cords (`x=6..9` & `x=22..25`)
    for dx, ry in ((6, 23), (7, 24), (8, 24), (9, 23), (22, 23), (23, 24), (24, 24), (25, 23)):
        cv.px(dx, ry, C_CRIMSON)
        cv.px(dx, ry + 1, C_VELVET_0)

    return cv.to_overlay_image("c62_addon_sculpture_pedestal_2x2")


def make_c62_addon_bounty_shelter_3x2() -> Image.Image:
    """`c62_addon_bounty_shelter_3x2` (`48x32`): pitched-slate & oak 3-bay quest/bounty-board shelter."""
    cv = OverlayCanvas(3, 2)

    # 1. Ground shadow (`x=3..45, y=29`, keeping `y=30..31` transparent)
    cv.hline(3, 45, 29, C_IRON0)

    # 2. Pitched 3/4 Slate & Oak Rain-Shelter Canopy (`x=2..45, y=3..11`)
    cv.hline(5, 42, 3, C_IRON0)
    cv.hline(4, 43, 4, C_TERRA_HI)
    for rx in range(5, 43, 4):
        cv.px(rx, 4, C_AMBER)
    for y in range(5, 11):
        inset = max(0, (9 - y) // 2)
        xl, xr = 2 + inset, 45 - inset
        cv.px(xl, y, C_IRON1)
        cv.px(xr, y, C_IRON0)
        for x in range(xl + 1, xr):
            if (x + y * 2) % 6 == 0:
                col = C_SLATE_LT if x < 30 else C_SLATE_MD
            elif y % 3 == 0:
                col = C_SLATE_DK
            else:
                col = C_SLATE_MD if x < 32 else C_IRON2
            cv.px(x, y, col)
    # Carved oak fascia beam + deep soffit shadow (`y=11..12`)
    cv.hline(2, 45, 11, C_BRASS)
    cv.hline(3, 44, 12, C_WOOD0)

    # 3. Stout seasoned-oak support posts + stone post bases (`x=4..5` & `x=42..43, y=12..28`)
    for px0 in (4, 42):
        cv.vline(px0 - 1, 13, 28, C_WOOD0)
        cv.vline(px0, 13, 25, C_BRASS if px0 == 4 else C_WOOD5)
        cv.vline(px0 + 1, 13, 25, C_WOOD3)
        cv.vline(px0 + 2, 13, 28, C_IRON0)
        cv.rect(px0 - 1, 26, px0 + 2, 28, C_STONE_MD)
        cv.hline(px0 - 1, px0 + 1, 26, C_ASHLAR_A)

    # Warm glowing brass guild lantern hanging under left eave (`x=7..9, y=13..16`)
    cv.px(8, 12, C_IRON1)
    cv.rect(7, 13, 9, 15, C_GOLD)
    cv.px(8, 14, C_WHITE)
    cv.hline(7, 9, 16, C_BRONZE_SH)

    # 4. Wide 3-Bay Cork & Oak Bounty/Quest Notice Board (`x=10..40, y=13..24`)
    cv.rect(10, 13, 40, 24, C_WOOD2)
    cv.hline(10, 40, 13, C_WOOD5)
    cv.hline(10, 40, 23, C_BRASS)  # sunlit chalk/pin ledge
    cv.hline(10, 40, 24, C_WOOD0)
    cv.rect(11, 14, 39, 22, C_WOOD3)
    cv.vline(20, 14, 22, C_WOOD1)
    cv.vline(30, 14, 22, C_WOOD1)

    # Bay 1 (`x=12..19`): Crimson "WANTED" Outlaw Poster + Pinned Steel Dagger
    cv.rect(12, 15, 18, 21, C_IVORY_HI)
    cv.hline(12, 18, 15, C_CRIMSON)
    cv.rect(14, 17, 16, 18, C_IRON1)  # outlaw portrait silhouette
    cv.hline(13, 17, 19, C_IRON2)
    cv.px(19, 14, C_GOLD)  # dagger pommel pinning corner
    cv.px(18, 15, C_WHITE)
    cv.px(17, 16, C_ASHLAR_A)

    # Bay 2 (`x=22..28`): Golden S-Rank Guild Quest Scroll + Twin Red Wax Seals
    cv.rect(22, 14, 28, 21, C_GOLD_HI)
    cv.hline(22, 28, 14, C_WHITE)
    cv.hline(23, 27, 16, C_WOOD4)
    cv.hline(23, 27, 18, C_WOOD4)
    cv.rect(23, 20, 24, 21, C_CRIMSON)
    cv.rect(26, 20, 27, 21, C_CRIMSON)

    # Bay 3 (`x=31..38`): Azure Cartographer's Map & Bounty Slip
    cv.rect(31, 15, 36, 20, C_AZURE)
    cv.hline(32, 35, 16, C_TEAL_HI)
    cv.hline(33, 35, 17, C_GRN_HI)
    cv.px(34, 18, C_GOLD_HI)
    cv.rect(36, 18, 38, 21, C_IVORY_B)
    cv.px(37, 20, C_RED_MD)

    return cv.to_overlay_image("c62_addon_bounty_shelter_3x2")


def author_c62_parts() -> list[Path]:
    """Author and verify all 6 `c62_*` signature parts against `beodeul-city.json`."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    for stale in PARTS_DIR.glob("*.png"):
        stale.unlink()

    specs: list[tuple[str, Image.Image]] = [
        ("c62_win_ticket_booth_2w.png", make_c62_win_ticket_booth_2w()),
        ("c62_crown_crossed_swords_crest_4x2.png", make_c62_crown_crossed_swords_crest_4x2()),
        ("c62_banner_golden_harp_1x2.png", make_c62_banner_golden_harp_1x2()),
        ("c62_finial_striped_pavilion_3x2.png", make_c62_finial_striped_pavilion_3x2()),
        ("c62_addon_sculpture_pedestal_2x2.png", make_c62_addon_sculpture_pedestal_2x2()),
        ("c62_addon_bounty_shelter_3x2.png", make_c62_addon_bounty_shelter_3x2()),
    ]
    saved: list[Path] = []
    for fname, im in specs:
        saved.append(save_verified_part(im, PARTS_DIR / fname))
    return saved


# =============================================================================
# PART B — SHARED ROOF, WALL, EAVE & DOOR ASSEMBLY HELPERS
# =============================================================================

MARBLE_SLABS = ("c20_slab_marble_a", "c20_slab_marble_b")
COFFER_SLABS = ("c19_slab_marble_coffer_1x1", "c20_slab_marble_a")
SLATE_SLABS = ("c11_slab_slate_a", "c11_slab_slate_b")
STONE_SLABS = ("c11_slab_stone_a", "c11_slab_stone_b")
COPPER_SLABS = ("c12_roof_copper_flat_a", "c12_roof_copper_flat_b")
TIMBER_SLABS = ("c12_roof_timber_flat_a", "c12_roof_timber_flat_b")
BASALT_SLABS = ("c21_slab_basalt_flat_a", "c21_slab_basalt_flat_b")
FORT_SLABS = ("c21_slab_fort_stone_a", "c21_slab_fort_stone_b")
SAND_SLABS = ("c41_slab_sandstone_1x1", "c11_slab_stone_a")
TURF_SLABS = ("c22_slab_turf_green_a", "c22_slab_turf_green_b")
IRON_SLABS = ("c16_slab_foundry_iron_a", "c21_slab_basalt_flat_a")

COMMON_C62_TAGS = [
    "버들항",
    "문화시설",
    "길드",
    "단차",
    "beodeul",
]


def _tags(*extra: str) -> list[str]:
    return list(dict.fromkeys([*COMMON_C62_TAGS, *extra]))


def _stone_parapet_deck(
    x0: int,
    y_north: int,
    w: int,
    deck_rows: int,
    slab_pair: tuple[str, str] = STONE_SLABS,
    *,
    west_parapet: bool = True,
    east_parapet: bool = True,
) -> list[dict[str, Any]]:
    """Stamp a stone-parapet flat roof (`y_north .. y_north+deck_rows`, >=16-32px visible deck!)."""
    assert deck_rows >= 1
    x1 = x0 + w - 1
    y_south = y_north + deck_rows
    stamps: list[dict[str, Any]] = [
        {"part": "rd_parapet_north_nw_1x1" if west_parapet else "rd_parapet_north_m_1x1", "x": x0, "y": y_north},
        *[{"part": "rd_parapet_north_m_1x1", "x": cx, "y": y_north} for cx in range(x0 + 1, x1)],
        {"part": "rd_parapet_north_ne_1x1" if east_parapet else "rd_parapet_north_m_1x1", "x": x1, "y": y_north},
    ]
    for cy in range(y_north + 1, y_south + 1):
        for cx in range(x0, x1 + 1):
            stamps.append({"part": slab_pair[(cx + cy) % 2], "x": cx, "y": cy})
    for cy in range(y_north + 1, y_south):
        if west_parapet:
            stamps.append({"part": "rd_parapet_west_1x1", "x": x0, "y": cy})
        if east_parapet:
            stamps.append({"part": "rd_parapet_east_1x1", "x": x1, "y": cy})
    stamps.append({"part": "rd_parapet_south_sw_1x1" if west_parapet else "rd_parapet_south_m_1x1", "x": x0, "y": y_south})
    for cx in range(x0 + 1, x1):
        stamps.append({"part": "rd_parapet_south_m_1x1", "x": cx, "y": y_south})
    stamps.append({"part": "rd_parapet_south_se_1x1" if east_parapet else "rd_parapet_south_m_1x1", "x": x1, "y": y_south})
    return stamps


def _marble_parapet_deck(
    x0: int,
    y_north: int,
    w: int,
    deck_rows: int,
    slab_pair: tuple[str, str] = COFFER_SLABS,
    *,
    west_parapet: bool = True,
    east_parapet: bool = True,
) -> list[dict[str, Any]]:
    assert deck_rows >= 1
    x1 = x0 + w - 1
    y_south = y_north + deck_rows
    stamps: list[dict[str, Any]] = [
        {"part": "c19_parapet_marble_n", "x": cx, "y": y_north} for cx in range(x0, x1 + 1)
    ]
    for cy in range(y_north + 1, y_south + 1):
        for cx in range(x0, x1 + 1):
            stamps.append({"part": slab_pair[(cx + cy) % 2], "x": cx, "y": cy})
    for cy in range(y_north + 1, y_south + 1):
        if west_parapet:
            stamps.append({"part": "rd_parapet_west_1x1", "x": x0, "y": cy})
        if east_parapet:
            stamps.append({"part": "rd_parapet_east_1x1", "x": x1, "y": cy})
    for cx in range(x0, x1 + 1):
        stamps.append({"part": "c19_parapet_marble_s", "x": cx, "y": y_south})
    return stamps


def _terracotta_parapet_deck(
    x0: int,
    y_north: int,
    w: int,
    deck_rows: int,
    slab_pair: tuple[str, str] = TIMBER_SLABS,
    *,
    west_parapet: bool = True,
    east_parapet: bool = True,
) -> list[dict[str, Any]]:
    assert deck_rows >= 1
    x1 = x0 + w - 1
    y_south = y_north + deck_rows
    stamps: list[dict[str, Any]] = []
    for cy in range(y_north, y_south + 1):
        for cx in range(x0, x1 + 1):
            stamps.append({"part": slab_pair[(cx + cy) % 2], "x": cx, "y": cy})
    for cx in range(x0, x1 + 1):
        stamps.append({"part": "c13_parapet_terracotta_n", "x": cx, "y": y_north})
    for cy in range(y_north + 1, y_south):
        if west_parapet:
            stamps.append({"part": "rd_parapet_west_1x1", "x": x0, "y": cy})
        if east_parapet:
            stamps.append({"part": "rd_parapet_east_1x1", "x": x1, "y": cy})
    for cx in range(x0, x1 + 1):
        stamps.append({"part": "c13_parapet_terracotta_s", "x": cx, "y": y_south})
    return stamps


def _crenellated_flat_deck(
    x0: int,
    y_north: int,
    w: int,
    deck_rows: int,
    style: str = "granite",
    slab_pair: tuple[str, str] = FORT_SLABS,
    *,
    west_parapet: bool = True,
    east_parapet: bool = True,
) -> list[dict[str, Any]]:
    """Stamp a crenellated battlement flat deck (`y_north .. y_north+deck_rows+1` because `cf_parapet` is `1x2`)."""
    assert deck_rows >= 1
    x1 = x0 + w - 1
    y_south = y_north + deck_rows + 1
    stamps: list[dict[str, Any]] = [
        {
            "macro": "band_span",
            "x": x0,
            "y": y_north,
            "w": w,
            "left": f"cf_parapet_{style}_l" if west_parapet else f"cf_parapet_{style}_m",
            "mids": [f"cf_parapet_{style}_m"],
            "right": f"cf_parapet_{style}_r" if east_parapet else f"cf_parapet_{style}_m",
        }
    ]
    for cy in range(y_north + 2, y_south + 1):
        for cx in range(x0, x1 + 1):
            stamps.append({"part": slab_pair[(cx + cy) % 2], "x": cx, "y": cy})
    for cy in range(y_north + 2, y_south):
        if west_parapet:
            stamps.append({"part": "rd_parapet_west_1x1", "x": x0, "y": cy})
        if east_parapet:
            stamps.append({"part": "rd_parapet_east_1x1", "x": x1, "y": cy})
    stamps.append({"part": "rd_parapet_south_sw_1x1" if west_parapet else "rd_parapet_south_m_1x1", "x": x0, "y": y_south})
    for cx in range(x0 + 1, x1):
        stamps.append({"part": "rd_parapet_south_m_1x1", "x": cx, "y": y_south})
    stamps.append({"part": "rd_parapet_south_se_1x1" if east_parapet else "rd_parapet_south_m_1x1", "x": x1, "y": y_south})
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


def _marble_eave_span(x0: int, y: int, w: int) -> list[dict[str, Any]]:
    return [{"part": "c20_marble_eave_1x1", "x": cx, "y": y} for cx in range(x0, x0 + w)]


def _door_double(x: int, y: int) -> dict[str, Any]:
    return {
        "x": x,
        "y": y,
        "w": 2,
        "h": 2,
        "cavity": "cavity_double_2x2",
        "cavityPart": "cavity_double_2x2",
        "doorClosed": "door_tavern_double_f0",
        "doorStrip": "door_tavern_double_strip",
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


# =============================================================================
# PART C — ASSEMBLE 20 ENTERTAINMENT VENUES & SPECIALIST FACTION GUILDS
# =============================================================================


def build_20_entertainment_and_guild_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # -------------------------------------------------------------------------
    # 01. `c62_grand_red_marquee_opera` — 진홍 마키 그랜드 오페라하우스 (16×11, xlarge)
    #     3-Plane Parisian Mansard Fly-Tower + Marble Salon Wings + Red-Marquee Lobby
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c62_grand_red_marquee_opera",
        "name": "진홍 마키 그랜드 오페라하우스",
        "enName": "Grand Red-Marquee Opera House",
        "description": "연회장 랜턴과 황금 리라가 솟은 파리지앵 망사르드 무대타워 아래 좌우 백대리석 살롱 날개가 물러서고, 진홍 황금 마키 캐노피와 매표소 창구가 빛나는 오페라 대극장.",
        "cat": "town",
        "interior": ["great_hall"],
        "tags": _tags(
            "오페라하우스", "대극장", "공연장", "마키", "매표소", "망사르드", "오페라",
            "opera-house", "theater", "marquee", "ticket-booth", "entertainment", "xlarge",
        ),
        "width": 16,
        "height": 11,
        "stamps": [
            # --- Recessed Left & Right Marble Salon Wings (`x=0..3` & `x=12..15`, `y=4..9`, baseline `y=9`) ---
            *_marble_parapet_deck(0, 4, 4, 1, SLATE_SLABS, east_parapet=False),
            {"part": "c20_roof_cypress_urn_1x2", "x": 1, "y": 3},
            *_marble_eave_span(0, 6, 4),
            {"macro": "band_span", "x": 0, "y": 7, "w": 4, "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_m"},
            {"macro": "wall_span", "x": 0, "y": 8, "w": 4, "left": "rm_wall_marble2f_l", "mids": ["rm_wall_marble2f_mA"], "right": "rm_wall_marble2f_mA"},
            {"part": "rm_win_juliette_lit_2w", "x": 1, "y": 8},

            *_marble_parapet_deck(12, 4, 4, 1, SLATE_SLABS, west_parapet=False),
            {"part": "c20_roof_cypress_urn_1x2", "x": 14, "y": 3},
            *_marble_eave_span(12, 6, 4),
            {"macro": "band_span", "x": 12, "y": 7, "w": 4, "left": "rm_band_m", "mids": ["rm_band_m"], "right": "rm_band_r"},
            {"macro": "wall_span", "x": 12, "y": 8, "w": 4, "left": "rm_wall_marble2f_mA", "mids": ["rm_wall_marble2f_mA"], "right": "rm_wall_marble2f_r"},
            {"part": "rm_win_juliette_lit_2w", "x": 13, "y": 8},

            # --- Elevated Central 10w Parisian Mansard Stage Fly-Tower (`x=3..12, y=0..4`) ---
            *_marble_parapet_deck(3, 1, 10, 1, COPPER_SLABS),
            {"part": "c33_roof_banquet_lantern_4x2", "x": 6, "y": 0},
            {"part": "c24_crest_lyre_2x1", "x": 3, "y": 1},
            {"part": "c24_crest_lyre_2x1", "x": 11, "y": 1},
            {"macro": "wall_span", "x": 3, "y": 3, "w": 10, "left": "c24_mansard_eave_l", "mids": ["c24_mansard_eave_m"], "right": "c24_mansard_eave_r"},
            {"part": "c24_mansard_dormer_2x2", "x": 4, "y": 3},
            {"part": "c24_mansard_dormer_2x2", "x": 10, "y": 3},
            {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 3},
            {"part": "rd_ao_seam_right_1x2", "x": 13, "y": 3},

            # Seam shadows between forward foyer and side wings
            {"part": "bg_wall_slate1f_mA", "x": 3, "y": 8},
            {"part": "bg_wall_slate1f_mA", "x": 12, "y": 8},
            {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 7},
            {"part": "rd_ao_seam_right_1x2", "x": 13, "y": 6},
            {"part": "rd_ao_seam_right_1x2", "x": 13, "y": 8},

            # --- Forward +1-Tile Stepped 10w Grand Opera Foyer (`x=3..12, y=4..10`, baseline `y=10`) ---
            *_marble_parapet_deck(3, 5, 10, 1, COFFER_SLABS),
            {"part": "c27_roof_golden_lyre_2x2", "x": 7, "y": 4},
            {"macro": "wall_span", "x": 3, "y": 7, "w": 10, "left": "rm_wall_marble2f_l", "mids": ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"], "right": "rm_wall_marble2f_r"},
            {"part": "c62_banner_golden_harp_1x2", "x": 3, "y": 7},
            {"part": "c08_win_french_balcony_2w", "x": 4, "y": 7},
            {"part": "c27_marquee_canopy_4x2", "x": 6, "y": 7},
            {"part": "c08_win_french_balcony_2w", "x": 10, "y": 7},
            {"part": "c62_banner_golden_harp_1x2", "x": 12, "y": 7},
            {"macro": "wall_span", "x": 3, "y": 9, "w": 10, "left": "rm_wall_rustic1f_l", "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"], "right": "rm_wall_rustic1f_r"},
            {"part": "c27_banner_crimson_gold_1x2", "x": 3, "y": 9},
            {"part": "c62_win_ticket_booth_2w", "x": 4, "y": 9},
            {"part": "c27_sign_theater_masks_1x1", "x": 6, "y": 9},
            {"part": "cavity_double_2x2", "x": 7, "y": 9},
            {"part": "c27_sign_theater_masks_1x1", "x": 9, "y": 9},
            {"part": "c27_addon_poster_board_2x1", "x": 10, "y": 10},
            {"part": "c27_banner_crimson_gold_1x2", "x": 12, "y": 9},
        ],
        "doorEvents": [_door_double(7, 9)],
    })

    # -------------------------------------------------------------------------
    # 02. `c62_street_puppet_playhouse` — 거리 인형극·마리오네트 소극장 (9×9, large)
    #     Festive Striped-Cupola Timber Pavilion + Pitched Terracotta Puppet Loft
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c62_street_puppet_playhouse",
        "name": "거리 인형극·마리오네트 소극장",
        "enName": "Cozy Street Puppet Theater",
        "description": "홍백 줄무늬 축제 파빌리온 큐폴라와 황동 매표소 창구를 갖춘 반목조 인형극 무대동 옆으로, 주황 기와 모임지붕 인형 공방 별채가 1칸 단차로 이어진 거리 인형극장.",
        "cat": "town",
        "interior": ["great_hall", "tavern"],
        "tags": _tags(
            "인형극장", "마리오네트", "소극장", "거리공연", "유랑극단", "인형극",
            "puppet-theater", "marionette", "playhouse", "street-theater", "festival",
        ),
        "width": 9,
        "height": 9,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 4, "y": 6},

            # --- Recessed Right 4w Pitched Terracotta-Hip Puppet Workshop (`x=5..8, y=2..7`, baseline `y=7`) ---
            {"macro": "ridge_span", "x": 5, "y": 2, "w": 4, "left": "ci_roof_hip_l", "mids": ["ci_roof_hip_mA"], "right": "ci_roof_hip_r"},
            {"macro": "band_span", "x": 5, "y": 5, "w": 4, "left": "tc_band_oak_m", "mids": ["tc_band_oak_m"], "right": "tc_band_oak_r"},
            {"macro": "wall_span", "x": 5, "y": 6, "w": 4, "left": "ci_wall_plaster1f_mA", "mids": ["ci_wall_plaster1f_mB"], "right": "ci_wall_plaster1f_r"},
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 4},
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 6},
            {"part": "ci_win_green_flowerbox_2w", "x": 6, "y": 6},
            {"part": "c27_addon_poster_board_2x1", "x": 7, "y": 7},

            # --- Forward Left 5w Striped-Cupola Timber Puppet Playhouse (`x=0..4, y=0..8`, baseline `y=8`) ---
            *_terracotta_parapet_deck(0, 1, 5, 2, TIMBER_SLABS),
            {"part": "c62_finial_striped_pavilion_3x2", "x": 1, "y": 0},
            *_terra_eave_span(0, 4, 5, right_cap=True),
            {"macro": "wall_span", "x": 0, "y": 5, "w": 5, "left": "tc_wall_timber2f_l", "mids": ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB"], "right": "tc_wall_timber2f_r"},
            {"part": "c27_banner_crimson_gold_1x2", "x": 0, "y": 5},
            {"part": "c15_addon_lantern_string_2x1", "x": 1, "y": 5},
            {"part": "c27_sign_theater_masks_1x1", "x": 3, "y": 5},
            {"part": "c27_banner_crimson_gold_1x2", "x": 4, "y": 5},
            {"part": "c14_addon_striped_awning_3x1", "x": 0, "y": 6},
            {"macro": "wall_span", "x": 0, "y": 7, "w": 5, "left": "ci_wall_plaster1f_l", "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"], "right": "ci_wall_plaster1f_r"},
            {"part": "c62_win_ticket_booth_2w", "x": 0, "y": 7},
            {"part": "cavity_double_2x2", "x": 2, "y": 7},
            {"part": "addon_lantern_lit", "x": 4, "y": 7},
        ],
        "doorEvents": [_door_double(2, 7)],
    })

    # -------------------------------------------------------------------------
    # 03. `c62_symphony_golden_lyre_hall` — 황금하프 교향악 콘서트홀 (14×11, xlarge)
    #     Pitched Royal-Marble Concert Hall + Gilded Dome + Forward Golden-Lyre Portico
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c62_symphony_golden_lyre_hall",
        "name": "황금하프 교향악 콘서트홀",
        "enName": "Symphony & Golden-Lyre Concert Hall",
        "description": "황금 돔을 인 14칸 광폭 백대리석 모임지붕 음향홀 앞으로, 황금 리라 조각상과 청남색 황금하프 배너가 장식된 열주 포티코가 돌출한 왕립 교향악 콘서트홀.",
        "cat": "town",
        "interior": ["great_hall"],
        "tags": _tags(
            "콘서트홀", "교향악당", "음악당", "오케스트라", "황금하프", "리라", "백대리석",
            "concert-hall", "symphony", "philharmonic", "golden-lyre", "harp", "music-hall", "xlarge",
        ),
        "width": 14,
        "height": 11,
        "stamps": [
            # --- Main 14w Pitched Royal-Marble Symphony Hall (`x=0..13, y=1..9`, baseline `y=9`) ---
            {"macro": "ridge_span", "x": 0, "y": 1, "w": 14, "left": "rm_roof_l", "mids": ["rm_roof_mA", "rm_roof_mB"], "right": "rm_roof_r"},
            {"part": "c50_crown_copper_clerestory_4x2", "x": 5, "y": 0},
            {"macro": "band_span", "x": 0, "y": 4, "w": 14, "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r"},
            {"macro": "wall_span", "x": 0, "y": 5, "w": 14, "left": "rm_wall_marble2f_l", "mids": ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"], "right": "rm_wall_marble2f_r"},
            {"part": "rm_win_rose_oculus_2w", "x": 1, "y": 5},
            {"part": "rm_win_rose_oculus_2w", "x": 11, "y": 5},
            {"macro": "band_span", "x": 0, "y": 7, "w": 14, "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r"},
            {"macro": "wall_span", "x": 0, "y": 8, "w": 14, "left": "rm_wall_rustic1f_l", "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"], "right": "rm_wall_rustic1f_r"},
            {"part": "rm_win_pediment_day_2w", "x": 1, "y": 8},
            {"part": "c15_sign_music_note_1x1", "x": 3, "y": 8},
            {"part": "c14_sign_lute_1x1", "x": 10, "y": 8},
            {"part": "rm_win_pediment_day_2w", "x": 11, "y": 8},

            # Seam shadows around forward portico (`x=4..9`)
            {"part": "bg_wall_slate1f_mA", "x": 4, "y": 8},
            {"part": "bg_wall_slate1f_mA", "x": 9, "y": 8},
            {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 6},
            {"part": "rd_ao_seam_right_1x2", "x": 10, "y": 6},
            {"part": "rd_ao_seam_right_1x2", "x": 10, "y": 8},

            # --- Forward +1-Tile Stepped 6w Golden-Lyre Marble Portico (`x=4..9, y=4..10`, baseline `y=10`) ---
            *_marble_parapet_deck(4, 5, 6, 1, COFFER_SLABS),
            {"part": "c20_roof_cypress_urn_1x2", "x": 4, "y": 4},
            {"part": "c27_roof_golden_lyre_2x2", "x": 6, "y": 4},
            {"part": "c20_roof_cypress_urn_1x2", "x": 9, "y": 4},
            {"macro": "wall_span", "x": 4, "y": 7, "w": 6, "left": "rm_wall_marble2f_l", "mids": ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"], "right": "rm_wall_marble2f_r"},
            {"part": "c62_banner_golden_harp_1x2", "x": 4, "y": 7},
            {"part": "rm_win_juliette_lit_2w", "x": 6, "y": 7},
            {"part": "c62_banner_golden_harp_1x2", "x": 9, "y": 7},
            {"macro": "wall_span", "x": 4, "y": 9, "w": 6, "left": "rm_wall_marble2f_l", "mids": ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"], "right": "rm_wall_marble2f_r"},
            {"part": "ge_portico_col_1x2", "x": 4, "y": 9},
            {"part": "ge_portico_col_1x2", "x": 5, "y": 9},
            {"part": "cavity_arch_2x2", "x": 6, "y": 9},
            {"part": "ge_portico_col_1x2", "x": 8, "y": 9},
            {"part": "ge_portico_col_1x2", "x": 9, "y": 9},
        ],
        "doorEvents": [_door_arch(6, 9)],
    })

    # -------------------------------------------------------------------------
    # 04. `c62_marble_sculpture_gallery` — 백대리석 미술·조각 갤러리 (14×10, large)
    #     U-Shaped Sculpture Courtyard Villa (`#050` lineage) + Twin North-Light Wings
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c62_marble_sculpture_gallery",
        "name": "백대리석 미술·조각 갤러리",
        "enName": "Marble Fine-Art & Sculpture Gallery",
        "description": "유리 채광창을 얹은 좌우 전시 익랑이 전방으로 돌출해 대리석 뮤즈 조각상들을 감싸고, 포석 중정 안쪽으로 유리 돔 로툰다 현관이 자리한 U자형 미술·조각 갤러리.",
        "cat": "town",
        "interior": ["study", "great_hall"],
        "tags": _tags(
            "미술관", "조각갤러리", "화랑", "조각공원", "박물관", "중정", "천창",
            "art-gallery", "sculpture-gallery", "fine-art", "museum", "courtyard",
        ),
        "width": 15,
        "height": 10,
        "stamps": [
            # Paved sculpture courtyard approach (`x=5..9, y=8..9`)
            *[
                {"part": "tc2_courtyard_floor_mA" if (cx + cy) % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": cy}
                for cy in (8, 9)
                for cx in range(5, 10)
            ],

            # --- Recessed Central 5w Glass-Lantern Sculpture Rotunda (`x=5..9, y=0..7`, baseline `y=7`) ---
            *_marble_parapet_deck(5, 1, 5, 2, COFFER_SLABS, west_parapet=False, east_parapet=False),
            {"part": "c17_roof_glass_lantern_3x2", "x": 6, "y": 0},
            *_marble_eave_span(5, 4, 5),
            {"macro": "band_span", "x": 5, "y": 5, "w": 5, "left": "sl_band_cornice_m", "mids": ["sl_band_cornice_m"], "right": "sl_band_cornice_m"},
            {"macro": "wall_span", "x": 5, "y": 6, "w": 5, "left": "rm_wall_rustic1f_mA", "mids": ["rm_wall_rustic1f_mB", "rm_wall_rustic1f_mA"], "right": "rm_wall_rustic1f_mB"},
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 4},
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 6},
            {"part": "c12_ao_seam_left_1x3", "x": 9, "y": 5},
            {"part": "c27_sign_palette_brush_1x1", "x": 5, "y": 6},
            {"part": "cavity_arch_2x2", "x": 6, "y": 6},
            {"part": "c27_sign_palette_brush_1x1", "x": 8, "y": 6},

            # --- Left Forward-Stepped 5w North-Light Painting Wing (`x=0..4, y=2..9`, baseline `y=9`) ---
            *_marble_parapet_deck(0, 2, 5, 2, MARBLE_SLABS),
            {"part": "c27_roof_stage_skylight_3x1", "x": 1, "y": 3},
            {"macro": "wall_span", "x": 0, "y": 5, "w": 5, "left": "sl_wall_ashlar_l", "mids": ["sl_wall_ashlar_mA"], "right": "sl_wall_ashlar_r"},
            {"part": "sl_win_ashlar_day_2w", "x": 1, "y": 5},
            {"part": "c27_sign_palette_brush_1x1", "x": 3, "y": 5},
            {"macro": "band_span", "x": 0, "y": 7, "w": 5, "left": "sl_band_cornice_l", "mids": ["sl_band_cornice_m"], "right": "sl_band_cornice_r"},
            {"macro": "wall_span", "x": 0, "y": 8, "w": 5, "left": "sl_wall_plinth_l", "mids": ["sl_wall_plinth_m"], "right": "sl_wall_plinth_r"},
            {"part": "c62_addon_sculpture_pedestal_2x2", "x": 1, "y": 8},

            # --- Right Forward-Stepped 5w North-Light Sculpture Wing (`x=10..14, y=2..9`, baseline `y=9`) ---
            *_marble_parapet_deck(10, 2, 5, 2, MARBLE_SLABS),
            {"part": "c27_roof_stage_skylight_3x1", "x": 11, "y": 3},
            {"macro": "wall_span", "x": 10, "y": 5, "w": 5, "left": "sl_wall_ashlar_l", "mids": ["sl_wall_ashlar_mB"], "right": "sl_wall_ashlar_r"},
            {"part": "c27_sign_palette_brush_1x1", "x": 11, "y": 5},
            {"part": "sl_win_ashlar_day_2w", "x": 12, "y": 5},
            {"macro": "band_span", "x": 10, "y": 7, "w": 5, "left": "sl_band_cornice_l", "mids": ["sl_band_cornice_m"], "right": "sl_band_cornice_r"},
            {"macro": "wall_span", "x": 10, "y": 8, "w": 5, "left": "sl_wall_plinth_l", "mids": ["sl_wall_plinth_m"], "right": "sl_wall_plinth_r"},
            {"part": "c62_addon_sculpture_pedestal_2x2", "x": 12, "y": 8},
        ],
        "doorEvents": [_door_arch(6, 6)],
    })

    # -------------------------------------------------------------------------
    # 05. `c62_gladiator_arena_twin_gate` — 쌍탑 검투사 콜로세움 대관문 (14×10, large)
    #     Cylindrical Open-Battlement Twin Bastions + Crimson Crossed-Swords Arena Gate
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c62_gladiator_arena_twin_gate",
        "name": "쌍탑 검투사 콜로세움 대관문",
        "enName": "Twin-Tower Gladiatorial Arena Gate",
        "description": "원형 성가퀴 망루 쌍탑이 좌우 전방으로 호위하듯 솟아오르고, 중앙 진홍·현무암 개선문 관문 위에 교차 대검 길드 페디먼트와 투기장 봉화가 타오르는 검투사 경기장 정문.",
        "cat": "castle",
        "interior": ["great_hall", "barracks"],
        "tags": _tags(
            "투기장", "검투사", "콜로세움", "결투장", "쌍탑관문", "무투회",
            "arena", "gladiator", "colosseum", "twin-tower", "dueling-gate", "castle",
        ),
        "width": 14,
        "height": 10,
        "stamps": [
            # Paved arena forecourt (`x=3..10, y=9`)
            *[
                {"part": "tc2_courtyard_floor_mA" if cx % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": 9}
                for cx in range(3, 11)
            ],

            # --- Recessed Central 8w (`x=3..10`, overlapping `x=3` & `x=10` behind cylinders!) Arena Gate (`baseline y=8`) ---
            *_crenellated_flat_deck(3, 1, 8, 1, "basalt", BASALT_SLABS, west_parapet=False, east_parapet=False),
            {"part": "c18_roof_beacon_brazier_2x2", "x": 6, "y": 0},
            {"macro": "wall_span", "x": 3, "y": 4, "w": 8, "left": "cf_wall_crimson_mA", "mids": ["cf_wall_crimson_mB", "cf_wall_crimson_mA"], "right": "cf_wall_crimson_mB"},
            {"part": "c62_crown_crossed_swords_crest_4x2", "x": 5, "y": 4},
            {"macro": "band_span", "x": 3, "y": 6, "w": 8, "left": "tg_band_stone_m", "mids": ["tg_band_stone_m"], "right": "tg_band_stone_m"},
            {"macro": "wall_span", "x": 3, "y": 7, "w": 8, "left": "cf_wall_basalt_pmA", "mids": ["cf_wall_basalt_pmB", "cf_wall_basalt_pmA"], "right": "cf_wall_basalt_pmB"},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 5},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 7},
            {"part": "c12_ao_seam_left_1x3", "x": 9, "y": 6},
            {"part": "c27_sign_crossed_glaives_1x1", "x": 5, "y": 7},
            {"part": "cavity_arch_2x2", "x": 6, "y": 7},
            {"part": "c27_sign_crossed_glaives_1x1", "x": 8, "y": 7},

            # --- Left Forward Cylindrical Bastion Tower (`x=0..3, y=1..9`, baseline `y=9`) ---
            {"part": "sl_tower_open_battlement", "x": 0, "y": 1},
            {"part": "c21_roof_flagpole_1x2", "x": 1, "y": 0},
            {"part": "sl_wall_cylinder_lancet_4w", "x": 0, "y": 5},
            {"part": "c27_banner_crimson_gold_1x2", "x": 1, "y": 5},
            {"part": "c27_banner_crimson_gold_1x2", "x": 2, "y": 5},
            {"part": "sl_tower_base_cylinder_slit_4x3", "x": 0, "y": 7},
            {"part": "c09_addon_brazier_2x1", "x": 1, "y": 9},

            # --- Right Forward Cylindrical Bastion Tower (`x=10..13, y=1..9`, baseline `y=9`) ---
            {"part": "sl_tower_open_battlement", "x": 10, "y": 1},
            {"part": "c21_roof_flagpole_1x2", "x": 12, "y": 0},
            {"part": "sl_wall_cylinder_lancet_4w", "x": 10, "y": 5},
            {"part": "c27_banner_crimson_gold_1x2", "x": 11, "y": 5},
            {"part": "c27_banner_crimson_gold_1x2", "x": 12, "y": 5},
            {"part": "sl_tower_base_cylinder_slit_4x3", "x": 10, "y": 7},
            {"part": "c09_addon_weapon_rack_2x1", "x": 11, "y": 9},
        ],
        "doorEvents": [_door_arch(6, 7)],
    })

    # -------------------------------------------------------------------------
    # 06. `c62_bard_minstrel_conservatory` — 음유시인·민스트럴 음악원 (12×10, large)
    #     Conical Octagonal Turret + Copper-Roofed Brick & Oak Balcony Recital Wing
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c62_bard_minstrel_conservatory",
        "name": "음유시인·민스트럴 음악원",
        "enName": "Bard & Minstrel Conservatory",
        "description": "고깔 지붕 원형 성악탑이 좌측 전방으로 솟아 황금하프 배너를 드리우고, 동판 평지붕 위에 황금 리라를 얹은 적벽돌·목조 발코니 합주관이 이어진 음유시인 음악원.",
        "cat": "town",
        "interior": ["study", "library"],
        "tags": _tags(
            "음유시인", "민스트럴", "음악원", "예술학교", "바드", "하프", "류트",
            "bard", "minstrel", "conservatory", "music-academy", "harp", "lute",
        ),
        "width": 12,
        "height": 10,
        "stamps": [
            # --- Recessed Right 9w (`x=3..11`, backing turret seam `x=3`!) Conservatory Hall (`baseline y=8`) ---
            *_stone_parapet_deck(3, 2, 9, 1, COPPER_SLABS, west_parapet=False),
            {"part": "c27_roof_golden_lyre_2x2", "x": 6, "y": 1},
            {"part": "bg_chimney_2x2", "x": 9, "y": 1},
            *_terra_eave_span(3, 4, 9, right_cap=True),
            {"macro": "wall_span", "x": 3, "y": 5, "w": 9, "left": "tc2_wall_plaster2f_mA", "mids": ["tc2_wall_plaster2f_mB", "tc2_wall_plaster2f_mA"], "right": "tc2_wall_plaster2f_r"},
            {"part": "c03_balcony_oak_3x2", "x": 5, "y": 5},
            {"part": "tc2_win_guild_arch_2w", "x": 9, "y": 5},
            {"macro": "wall_span", "x": 3, "y": 7, "w": 9, "left": "tc2_wall_brick1f_mA", "mids": ["tc2_wall_brick1f_mB", "tc2_wall_brick1f_mA"], "right": "tc2_wall_brick1f_r"},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 5},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 7},
            {"part": "c62_banner_golden_harp_1x2", "x": 4, "y": 7},
            {"part": "c14_sign_lute_1x1", "x": 5, "y": 7},
            {"part": "cavity_double_2x2", "x": 6, "y": 7},
            {"part": "c15_sign_music_note_1x1", "x": 8, "y": 7},
            {"part": "tc2_win_guild_flower_2w", "x": 9, "y": 7},
            {"part": "c27_addon_poster_board_2x1", "x": 9, "y": 8},

            # --- Forward Left 4w Conical Music Turret (`x=0..3, y=1..9`, baseline `y=9`) ---
            {"part": "ge_turret_cone_4x4", "x": 0, "y": 1},
            {"part": "ci_crown_weathervane_2x2", "x": 1, "y": 0},
            {"part": "ge_turret_shaft_4x2", "x": 0, "y": 5},
            {"part": "c62_banner_golden_harp_1x2", "x": 1, "y": 5},
            {"part": "c62_banner_golden_harp_1x2", "x": 2, "y": 5},
            {"part": "ge_turret_base_4x3", "x": 0, "y": 7},
            {"part": "c45_sign_violin_bow_1x1", "x": 2, "y": 7},
        ],
        "doorEvents": [_door_double(6, 7)],
    })

    # -------------------------------------------------------------------------
    # 07. `c62_comedy_vaudeville_playhouse` — 희극·보드빌 버라이어티 극장 (11×10, large)
    #     Dutch Bell-Gable Brick Auditorium + Forward-Stepped Marquee & Ticket Foyer
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c62_comedy_vaudeville_playhouse",
        "name": "희극·보드빌 버라이어티 극장",
        "enName": "Comedy & Vaudeville Playhouse",
        "description": "종모양 곡선 적벽돌 박공(클록헤벨) 객석동과 전방으로 1칸 돌출한 진홍 마키 캐노피·매표소 창구 로비가 유쾌한 비대칭 거리 풍경을 만드는 희극·보드빌 극장.",
        "cat": "town",
        "interior": ["great_hall", "tavern"],
        "tags": _tags(
            "희극극장", "보드빌", "코미디클럽", "연극장", "버라이어티쇼", "매표소",
            "comedy", "vaudeville", "playhouse", "music-hall", "variety-theater",
        ),
        "width": 11,
        "height": 10,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 5, "y": 7},

            # --- Recessed Left 5w Dutch Bell-Gable Brick Auditorium (`x=0..4, y=0..8`, baseline `y=8`) ---
            {"part": "c52_bell_slate_gable_5x3", "x": 0, "y": 1},
            {"macro": "wall_span", "x": 0, "y": 4, "w": 5, "left": "bg_wall_brick2f_l", "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"], "right": "bg_wall_brick2f_mA"},
            {"part": "bg_win_arch_lit_2w", "x": 1, "y": 4},
            {"part": "c27_sign_theater_masks_1x1", "x": 3, "y": 4},
            {"macro": "band_span", "x": 0, "y": 6, "w": 5, "left": "bg_band_l", "mids": ["bg_band_m"], "right": "bg_band_m"},
            {"macro": "wall_span", "x": 0, "y": 7, "w": 5, "left": "bg_wall_slate1f_l", "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"], "right": "bg_wall_slate1f_mA"},
            {"part": "c62_win_ticket_booth_2w", "x": 1, "y": 7},
            {"part": "c27_addon_poster_board_2x1", "x": 3, "y": 8},
            {"part": "c12_ao_seam_left_1x3", "x": 4, "y": 6},

            # --- Forward Right 6w Flat-Parapet Vaudeville Marquee Foyer (`x=5..10, y=0..9`, baseline `y=9`) ---
            *_stone_parapet_deck(5, 1, 6, 1, SLATE_SLABS),
            {"part": "c62_finial_striped_pavilion_3x2", "x": 6, "y": 0},
            *_slate_eave_span(5, 3, 6, right_cap=True),
            {"macro": "wall_span", "x": 5, "y": 4, "w": 6, "left": "bg_wall_brick2f_l", "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"], "right": "bg_wall_brick2f_r"},
            {"part": "c27_banner_crimson_gold_1x2", "x": 5, "y": 4},
            {"part": "bg_win_balcony_2w", "x": 7, "y": 4},
            {"part": "c27_banner_crimson_gold_1x2", "x": 10, "y": 4},
            {"macro": "wall_span", "x": 5, "y": 6, "w": 6, "left": "bg_wall_brick2f_l", "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"], "right": "bg_wall_brick2f_r"},
            {"part": "c27_marquee_canopy_4x2", "x": 6, "y": 6},
            {"macro": "wall_span", "x": 5, "y": 8, "w": 6, "left": "rm_wall_rustic1f_l", "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"], "right": "rm_wall_rustic1f_r"},
            {"part": "c27_sign_theater_masks_1x1", "x": 5, "y": 8},
            {"part": "addon_lantern_lit", "x": 6, "y": 8},
            {"part": "cavity_double_2x2", "x": 7, "y": 8},
            {"part": "addon_lantern_lit", "x": 9, "y": 8},
        ],
        "doorEvents": [_door_double(7, 8)],
    })

    # -------------------------------------------------------------------------
    # 08. `c62_illusionist_magic_hall` — 환영술사·무대마술 미스터리관 (11×10, large)
    #     Astral-Orrery Dome Velvet Stage + Recessed Mirror & Ticket Annex
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c62_illusionist_magic_hall",
        "name": "환영술사·무대마술 미스터리관",
        "enName": "Stage-Magician's Illusion Hall",
        "description": "별자리 천구의 아스트랄 돔과 청옥 수정 첨탑이 신비롭게 빛나는 진홍·흑슬레이트 마술 무대관 옆에 거울 트릭 공방과 매표소가 단차 결합된 무대마술 공연장.",
        "cat": "town",
        "interior": ["great_hall", "study"],
        "tags": _tags(
            "마술극장", "환영술사", "무대마술", "일루전홀", "미스터리관", "기적극장",
            "illusion-hall", "stage-magician", "magic-theater", "mystery-hall", "conjurer",
        ),
        "width": 11,
        "height": 10,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 5, "y": 7},

            # --- Recessed Right 5w Mirror & Prop-Illusion Annex (`x=6..10, y=3..8`, baseline `y=8`) ---
            *_stone_parapet_deck(6, 3, 5, 1, COPPER_SLABS, west_parapet=False),
            {"part": "c36_finial_cerulean_crystal_2x2", "x": 8, "y": 2},
            *_slate_eave_span(6, 5, 5, right_cap=True),
            {"macro": "band_span", "x": 6, "y": 6, "w": 5, "left": "bg_band_m", "mids": ["bg_band_m"], "right": "bg_band_r"},
            {"macro": "wall_span", "x": 6, "y": 7, "w": 5, "left": "cf_wall_crimson_mA", "mids": ["cf_wall_crimson_mB", "cf_wall_crimson_mA"], "right": "cf_wall_crimson_r"},
            {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 5},
            {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 7},
            {"part": "c62_win_ticket_booth_2w", "x": 7, "y": 7},
            {"part": "c27_addon_poster_board_2x1", "x": 9, "y": 8},

            # --- Forward Left 6w Astral-Dome Illusion Stage Hall (`x=0..5, y=0..9`, baseline `y=9`) ---
            *_stone_parapet_deck(0, 2, 6, 1, SLATE_SLABS),
            {"part": "c36_dome_astral_orrery_4x3", "x": 1, "y": 0},
            *_slate_eave_span(0, 4, 6, right_cap=True),
            {"macro": "wall_span", "x": 0, "y": 5, "w": 6, "left": "cf_wall_crimson_l", "mids": ["cf_wall_crimson_mA", "cf_wall_crimson_mB"], "right": "cf_wall_crimson_r"},
            {"part": "c62_banner_golden_harp_1x2", "x": 0, "y": 5},
            {"part": "c36_win_starchart_stained_2w", "x": 1, "y": 5},
            {"part": "c36_win_crescent_diviner_2w", "x": 3, "y": 5},
            {"part": "c62_banner_golden_harp_1x2", "x": 5, "y": 5},
            {"macro": "band_span", "x": 0, "y": 7, "w": 6, "left": "sl_band_cornice_l", "mids": ["sl_band_cornice_m"], "right": "sl_band_cornice_r"},
            {"macro": "wall_span", "x": 0, "y": 8, "w": 6, "left": "cf_wall_basalt_pl", "mids": ["cf_wall_basalt_pmA", "cf_wall_basalt_pmB"], "right": "cf_wall_basalt_pr"},
            {"part": "c05_sign_star_wand_1x1", "x": 1, "y": 8},
            {"part": "cavity_arch_2x2", "x": 2, "y": 8},
            {"part": "c27_sign_theater_masks_1x1", "x": 4, "y": 8},
            {"part": "addon_lantern_lit", "x": 5, "y": 8},
        ],
        "doorEvents": [_door_arch(2, 8)],
    })

    # -------------------------------------------------------------------------
    # 09. `c62_lantern_music_cabaret` — 등불 야상곡·뮤직 카바레 (12×9, large)
    #     `#026` Rooftop-Pergola & Bistro-Umbrella Music Cabaret + Lantern Patio
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c62_lantern_music_cabaret",
        "name": "등불 야상곡·뮤직 카바레",
        "enName": "Lantern-Lit Music Cabaret",
        "description": "옥상 와인배럴 퍼걸러와 카페 파라솔 아래로 알전구 가랜드와 금장 브라스리 간판이 반짝이고, 좌측 등불 아치 야외 테라스가 어우러진 낭만적인 야간 뮤직 카바레.",
        "cat": "town",
        "interior": ["tavern", "great_hall"],
        "tags": _tags(
            "카바레", "뮤직살롱", "재즈바", "샹송", "연등", "루프탑바", "주점공연장",
            "cabaret", "music-lounge", "bistro-stage", "lantern-lit", "nightlife", "tavern",
        ),
        "width": 12,
        "height": 9,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 4, "y": 6},

            # --- Recessed Left 4w Lantern Stage Lounge & Forecourt Patio (`x=0..3, y=2..7`, baseline `y=7`) ---
            *_terracotta_parapet_deck(0, 2, 4, 1, SAND_SLABS, east_parapet=False),
            {"part": "c15_addon_lantern_string_2x1", "x": 1, "y": 2},
            *_terra_eave_span(0, 4, 4, right_cap=False),
            {"macro": "band_span", "x": 0, "y": 5, "w": 4, "left": "tc_band_oak_l", "mids": ["tc_band_oak_m"], "right": "tc_band_oak_m"},
            {"macro": "wall_span", "x": 0, "y": 6, "w": 4, "left": "ci_wall_plaster1f_l", "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"], "right": "ci_wall_plaster1f_mA"},
            {"part": "c03_win_warm_hearth_2w", "x": 1, "y": 6},
            {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 5},
            *[{"part": "tc2_courtyard_floor_mA" if cx % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": 8} for cx in range(0, 4)],
            {"part": "c46_addon_lantern_arch_2x2", "x": 0, "y": 7},
            {"part": "c03_addon_tavern_table_2x1", "x": 2, "y": 8},

            # --- Forward Right 8w `#026` Rooftop-Terrace Cabaret Hall (`x=4..11, y=0..8`, baseline `y=8`) ---
            *_terracotta_parapet_deck(4, 1, 8, 2, SAND_SLABS),
            {"part": "c46_roof_barrel_pergola_3x2", "x": 5, "y": 0},
            {"part": "c41_roof_cafe_umbrellas_3x2", "x": 8, "y": 1},
            {"macro": "wall_span", "x": 4, "y": 4, "w": 8, "left": "bg_wall_brick2f_l", "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"], "right": "bg_wall_brick2f_r"},
            {"part": "c27_banner_crimson_gold_1x2", "x": 4, "y": 4},
            {"part": "c08_win_french_balcony_2w", "x": 5, "y": 4},
            {"part": "c51_sign_gilded_brasserie_2x1", "x": 7, "y": 4},
            {"part": "c08_win_french_balcony_2w", "x": 9, "y": 4},
            {"part": "c27_banner_crimson_gold_1x2", "x": 11, "y": 4},
            {"macro": "band_span", "x": 4, "y": 6, "w": 8, "left": "bg_band_l", "mids": ["bg_band_m"], "right": "bg_band_r"},
            {"part": "c46_addon_veranda_lights_3x1", "x": 4, "y": 6},
            {"part": "c46_addon_veranda_lights_3x1", "x": 9, "y": 6},
            {"macro": "wall_span", "x": 4, "y": 7, "w": 8, "left": "rm_wall_rustic1f_l", "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"], "right": "rm_wall_rustic1f_r"},
            {"part": "tc_win_leaded_tavern_2w", "x": 4, "y": 7},
            {"part": "c15_sign_music_note_1x1", "x": 6, "y": 7},
            {"part": "cavity_double_2x2", "x": 7, "y": 7},
            {"part": "c03_sign_wine_cask_1x1", "x": 9, "y": 7},
            {"part": "c03_addon_lantern_post_1x2", "x": 10, "y": 7},
        ],
        "doorEvents": [_door_double(7, 7)],
    })

    # -------------------------------------------------------------------------
    # 10. `c62_chamber_recital_pavilion` — 실내악·현악 사중주 파빌리온 (10×10, large)
    #     Pitched Slate Garden Salon + Belfry Cupola + Forward Marble Pediment Portico
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c62_chamber_recital_pavilion",
        "name": "실내악·현악 사중주 파빌리온",
        "enName": "Intimate Chamber Recital Pavilion",
        "description": "우아한 청슬레이트 모임지붕과 음향 큐폴라를 얹은 석조 실내악 살롱 앞으로, 백대리석 삼각 페디먼트 현관과 황금하프 배너·뮤즈 조각상이 놓인 현악 연주 파빌리온.",
        "cat": "town",
        "interior": ["great_hall", "study"],
        "tags": _tags(
            "실내악", "현악사중주", "연주파빌리온", "소극장", "독주회", "챔버뮤직",
            "chamber-music", "recital-pavilion", "quartet", "music-salon", "auditorium",
        ),
        "width": 10,
        "height": 10,
        "stamps": [
            # --- Main 10w Pitched Slate & Ashlar Chamber Salon (`x=0..9, y=1..8`, baseline `y=8`) ---
            {"macro": "ridge_span", "x": 0, "y": 1, "w": 10, "left": "sl_roof_hip_l", "mids": ["sl_roof_hip_mA", "sl_roof_hip_mB"], "right": "sl_roof_hip_r"},
            {"part": "tc_crown_belfry_cupola", "x": 3, "y": 0},
            {"macro": "wall_span", "x": 0, "y": 4, "w": 10, "left": "sl_wall_ashlar_l", "mids": ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"], "right": "sl_wall_ashlar_r"},
            {"part": "sl_win_lancet_stained", "x": 1, "y": 4},
            {"part": "sl_win_lancet_stained", "x": 7, "y": 4},
            {"macro": "band_span", "x": 0, "y": 6, "w": 10, "left": "sl_band_cornice_l", "mids": ["sl_band_cornice_m"], "right": "sl_band_cornice_r"},
            {"macro": "wall_span", "x": 0, "y": 7, "w": 10, "left": "sl_wall_plinth_l", "mids": ["sl_wall_plinth_m"], "right": "sl_wall_plinth_r"},
            {"part": "c62_addon_sculpture_pedestal_2x2", "x": 0, "y": 7},
            {"part": "c08_addon_topiary_urn_1x2", "x": 8, "y": 7},
            {"part": "c45_sign_violin_bow_1x1", "x": 9, "y": 7},

            # Seam shadows around forward vestibule (`x=3..6`)
            {"part": "bg_wall_slate1f_mA", "x": 3, "y": 7},
            {"part": "bg_wall_slate1f_mA", "x": 6, "y": 7},
            {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 6},
            {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 7},

            # --- Forward +1-Tile Stepped 4w Classical Pediment Vestibule (`x=3..6, y=5..9`, baseline `y=9`) ---
            *_marble_parapet_deck(3, 5, 4, 1, COFFER_SLABS),
            {"part": "rm_pediment_4w", "x": 3, "y": 5},
            {"macro": "band_span", "x": 3, "y": 7, "w": 4, "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r"},
            {"macro": "wall_span", "x": 3, "y": 8, "w": 4, "left": "rm_wall_marble2f_l", "mids": ["rm_wall_marble2f_mA"], "right": "rm_wall_marble2f_r"},
            {"part": "c62_banner_golden_harp_1x2", "x": 3, "y": 8},
            {"part": "cavity_arch_2x2", "x": 4, "y": 8},
            {"part": "c62_banner_golden_harp_1x2", "x": 6, "y": 8},
        ],
        "doorEvents": [_door_arch(4, 8)],
    })

    # -------------------------------------------------------------------------
    # 11. `c62_grand_adventurers_guildhall` — 대모험가 퀘스트·길드 대본관 (15×11, xlarge)
    #     Featured GIF (`featured_gif_index=10`)!
    #     3-Storey Pitched-Terracotta & Clock-Cupola Great Hall + Stepped Tavern & Bounty Shelter Wings
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c62_grand_adventurers_guildhall",
        "name": "대모험가 퀘스트·길드 대본관",
        "enName": "Grand Adventurers' Quest Guildhall",
        "description": "시계 종탑과 교차 대검 문장 페디먼트가 빛나는 3층 목골조 대강당을 중심으로, 좌측 길드 주점 날개와 우측 지붕 달린 3칸 대형 의뢰 게시판 쉼터가 펼쳐진 모험가 길드 총본산.",
        "cat": "town",
        "interior": ["guild", "great_hall", "tavern"],
        "tags": _tags(
            "모험가길드", "대모험가회관", "퀘스트길드", "의뢰게시판", "길드본부", "모험가",
            "adventurers-guild", "quest-guildhall", "bounty-board", "guild-hq", "xlarge",
        ),
        "width": 15,
        "height": 11,
        "stamps": [
            # --- Recessed Left 4w Guild Tavern & Hearth Wing (`x=0..3, y=3..8`, baseline `y=8`) ---
            *_stone_parapet_deck(0, 3, 4, 1, STONE_SLABS, east_parapet=False),
            {"part": "ci_chimney_hearth_2x2", "x": 1, "y": 2},
            *_terra_eave_span(0, 5, 4, right_cap=False),
            {"macro": "band_span", "x": 0, "y": 6, "w": 4, "left": "tc_band_oak_l", "mids": ["tc_band_oak_m"], "right": "tc_band_oak_m"},
            {"macro": "wall_span", "x": 0, "y": 7, "w": 4, "left": "ci_wall_plaster1f_l", "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"], "right": "ci_wall_plaster1f_mA"},
            {"part": "c03_win_warm_hearth_2w", "x": 1, "y": 7},
            {"part": "c03_sign_mug_1x1", "x": 3, "y": 7},
            *[{"part": "tc2_courtyard_floor_mA" if (cx + cy) % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": cy} for cy in (9, 10) for cx in range(0, 4)],
            {"part": "c03_addon_keg_rack_2x1", "x": 1, "y": 9},

            # --- Recessed Right 4w Quartermaster Wing + Covered Bounty Shelter (`x=11..14, y=3..8`, baseline `y=8`) ---
            *_stone_parapet_deck(11, 3, 4, 1, STONE_SLABS, west_parapet=False),
            {"part": "c11_roof_skylight_2x1", "x": 12, "y": 4},
            *_terra_eave_span(11, 5, 4, right_cap=True),
            {"macro": "band_span", "x": 11, "y": 6, "w": 4, "left": "tc_band_oak_m", "mids": ["tc_band_oak_m"], "right": "tc_band_oak_r"},
            {"macro": "wall_span", "x": 11, "y": 7, "w": 4, "left": "ci_wall_plaster1f_mB", "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"], "right": "ci_wall_plaster1f_r"},
            {"part": "tc_win_leaded_tavern_2w", "x": 12, "y": 7},
            *[{"part": "tc2_courtyard_floor_mA" if (cx + cy) % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": cy} for cy in (9, 10) for cx in range(11, 15)],
            {"part": "c62_addon_bounty_shelter_3x2", "x": 11, "y": 9},

            # Seam shadows around forward central hall (`x=4..10`)
            {"part": "bg_wall_slate1f_mA", "x": 4, "y": 8},
            {"part": "bg_wall_slate1f_mA", "x": 10, "y": 8},
            {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 7},
            {"part": "rd_ao_seam_right_1x2", "x": 11, "y": 6},
            {"part": "rd_ao_seam_right_1x2", "x": 11, "y": 8},

            # --- Forward +1-Tile Stepped 7w 3-Storey Great Guildhall (`x=4..10, y=0..10`, baseline `y=10`) ---
            {"macro": "ridge_span", "x": 4, "y": 1, "w": 7, "left": "tc_roof_hip_l", "mids": ["tc_roof_hip_mA", "tc_roof_hip_mB"], "right": "tc_roof_hip_r"},
            {"part": "tc_crown_belfry_cupola", "x": 5, "y": 0},
            {"macro": "wall_span", "x": 4, "y": 4, "w": 7, "left": "tc_wall_timber2f_l", "mids": ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB"], "right": "tc_wall_timber2f_r"},
            {"part": "c62_crown_crossed_swords_crest_4x2", "x": 5, "y": 4},
            {"macro": "wall_span", "x": 4, "y": 6, "w": 7, "left": "tc_wall_timber2f_l", "mids": ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB"], "right": "tc_wall_timber2f_r"},
            {"part": "tc2_banner_guild_1x2", "x": 4, "y": 6},
            {"part": "tc_win_twin_post_lit_2w", "x": 5, "y": 6},
            {"part": "tc_win_twin_post_lit_2w", "x": 8, "y": 6},
            {"part": "tc2_banner_guild_1x2", "x": 10, "y": 6},
            {"macro": "band_span", "x": 4, "y": 8, "w": 7, "left": "tc_band_oak_l", "mids": ["tc_band_oak_m"], "right": "tc_band_oak_r"},
            {"macro": "wall_span", "x": 4, "y": 9, "w": 7, "left": "tc_wall_stone1f_l", "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"], "right": "tc_wall_stone1f_r"},
            {"part": "c28_addon_bounty_wall_2x1", "x": 4, "y": 9},
            {"part": "c28_sign_adventurer_crest_1x1", "x": 5, "y": 9},
            {"part": "cavity_double_2x2", "x": 6, "y": 9},
            {"part": "c28_sign_adventurer_crest_1x1", "x": 8, "y": 9},
            {"part": "addon_lantern_lit", "x": 9, "y": 9},
            {"part": "c09_addon_weapon_rack_2x1", "x": 9, "y": 10},
        ],
        "doorEvents": [_door_double(6, 9)],
    })

    # -------------------------------------------------------------------------
    # 12. `c62_mercenary_sellsword_chapter` — 철검 용병단·무장 지부 회관 (13×10, large)
    #     Fortified Right Crenellated Ballista Keep + Left Crossed-Swords Garrison Hall
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c62_mercenary_sellsword_chapter",
        "name": "철검 용병단·무장 지부 회관",
        "enName": "Mercenary & Sellsword Chapter House",
        "description": "옥상 발리스타와 방패 군기를 세운 우측 현무암 성가퀴 지휘탑과, 교차 대검 페디먼트·미늘창 거치대·사격 과녁을 갖춘 좌측 병영 회관이 맞물린 철검 용병단 지부.",
        "cat": "castle",
        "interior": ["barracks", "guild", "guard_room"],
        "tags": _tags(
            "용병단", "용병길드", "자유용병", "병영", "무장지부", "검병대",
            "mercenary", "sellsword", "chapter-house", "barracks", "armory", "castle",
        ),
        "width": 13,
        "height": 10,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 8, "y": 7},

            # --- Recessed Left 8w Garrison & Contract Hall (`x=0..7, y=2..8`, baseline `y=8`) ---
            *_stone_parapet_deck(0, 2, 8, 1, FORT_SLABS, east_parapet=False),
            {"part": "c21_roof_watch_brazier_1x1", "x": 1, "y": 2},
            *_slate_eave_span(0, 4, 8, right_cap=False),
            {"macro": "wall_span", "x": 0, "y": 5, "w": 8, "left": "cf_wall_crimson_l", "mids": ["cf_wall_crimson_mA", "cf_wall_crimson_mB"], "right": "cf_wall_crimson_mA"},
            {"part": "cf_win_crimson_2w", "x": 0, "y": 5},
            {"part": "c62_crown_crossed_swords_crest_4x2", "x": 2, "y": 5},
            {"part": "cf_win_crimson_2w", "x": 6, "y": 5},
            {"macro": "wall_span", "x": 0, "y": 7, "w": 8, "left": "cf_wall_granite_pl", "mids": ["cf_wall_granite_pmA", "cf_wall_granite_pmB"], "right": "cf_wall_granite_pmA"},
            *[{"part": "tc2_courtyard_floor_mA" if cx % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": 9} for cx in range(0, 3)],
            {"part": "c21_addon_archery_target_1x2", "x": 0, "y": 8},
            {"part": "c34_addon_halberd_shield_rack_2x1", "x": 1, "y": 9},
            {"part": "c14_sign_shield_sword_1x1", "x": 2, "y": 7},
            {"part": "cavity_arch_2x2", "x": 3, "y": 7},
            {"part": "c28_addon_bounty_wall_2x1", "x": 5, "y": 7},
            {"part": "c12_ao_seam_left_1x3", "x": 7, "y": 6},

            # --- Forward Right 5w Crenellated Basalt Ballista Keep (`x=8..12, y=0..9`, baseline `y=9`) ---
            *_crenellated_flat_deck(8, 1, 5, 1, "basalt", BASALT_SLABS),
            {"part": "c21_roof_ballista_2x2", "x": 9, "y": 1},
            {"part": "c21_roof_flagpole_1x2", "x": 11, "y": 0},
            {"macro": "band_span", "x": 8, "y": 4, "w": 5, "left": "tg_band_stone_l", "mids": ["tg_band_stone_m"], "right": "tg_band_stone_r"},
            {"macro": "wall_span", "x": 8, "y": 5, "w": 5, "left": "cf_wall_basalt_l", "mids": ["cf_wall_basalt_mA", "cf_wall_basalt_mB"], "right": "cf_wall_basalt_r"},
            {"part": "c09_banner_shield_1x2", "x": 8, "y": 5},
            {"part": "cf_win_basalt_2w", "x": 9, "y": 5},
            {"part": "c09_banner_shield_1x2", "x": 12, "y": 5},
            {"macro": "band_span", "x": 8, "y": 7, "w": 5, "left": "tg_band_stone_l", "mids": ["tg_band_stone_m"], "right": "tg_band_stone_r"},
            {"macro": "wall_span", "x": 8, "y": 8, "w": 5, "left": "cf_wall_basalt_pl", "mids": ["cf_wall_basalt_pmA", "cf_wall_basalt_pmB"], "right": "cf_wall_basalt_pr"},
            {"part": "c34_win_bastion_slits_2x2", "x": 9, "y": 8},
            {"part": "c09_addon_brazier_2x1", "x": 11, "y": 9},
        ],
        "doorEvents": [_door_arch(3, 7)],
    })

    # -------------------------------------------------------------------------
    # 13. `c62_bounty_hunters_lockup_hall` — 현상금 사냥꾼 구치·수배 본부 (11×9, large)
    #     Granite Interrogation Watch-Hall + Iron-Barred Lockup & Covered Bounty Shelter
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c62_bounty_hunters_lockup_hall",
        "name": "현상금 사냥꾼 구치·수배 본부",
        "enName": "Bounty Hunters' Lockup & Board Hall",
        "description": "교차 대검 문장과 감옥 열쇠 현판이 걸린 화강암 성가퀴 사냥꾼 본청 우측으로, 쇠창살 유치장과 지붕 달린 3칸 현상수배 게시판 쉼터가 배치된 현상금 사냥꾼 본부.",
        "cat": "town",
        "interior": ["guard_room", "guild", "waiting_room"],
        "tags": _tags(
            "현상금사냥꾼", "수배본부", "구치소", "추적자길드", "수배게시판", "감옥열쇠",
            "bounty-hunter", "lockup", "wanted-board", "manhunter", "marshal-office",
        ),
        "width": 11,
        "height": 9,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 5, "y": 6},

            # --- Recessed Right 5w Heavy Basalt Lockup + Bounty Shelter (`x=6..10, y=1..6`, baseline `y=6`) ---
            *_stone_parapet_deck(6, 1, 5, 1, BASALT_SLABS, west_parapet=False),
            {"part": "c11_roof_hatch_1x1", "x": 8, "y": 2},
            *_slate_eave_span(6, 3, 5, right_cap=True),
            {"macro": "band_span", "x": 6, "y": 4, "w": 5, "left": "tg_band_stone_m", "mids": ["tg_band_stone_m"], "right": "tg_band_stone_r"},
            {"macro": "wall_span", "x": 6, "y": 5, "w": 5, "left": "cf_wall_basalt_pmA", "mids": ["cf_wall_basalt_pmB", "cf_wall_basalt_pmA"], "right": "cf_wall_basalt_pr"},
            {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 3},
            {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 5},
            {"part": "c09_win_prison_bars_2w", "x": 7, "y": 5},
            {"part": "c09_win_prison_bars_1w", "x": 9, "y": 5},
            *[{"part": "tc2_courtyard_floor_mA" if (cx + cy) % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": cy} for cy in (7, 8) for cx in range(6, 11)],
            {"part": "c62_addon_bounty_shelter_3x2", "x": 7, "y": 7},

            # --- Forward Left 6w Crenellated Granite Watch & Warrant Hall (`x=0..5, y=0..8`, baseline `y=8`) ---
            *_crenellated_flat_deck(0, 0, 6, 1, "granite", FORT_SLABS),
            {"part": "c21_roof_watch_brazier_1x1", "x": 1, "y": 1},
            {"part": "c21_roof_watch_brazier_1x1", "x": 4, "y": 1},
            {"macro": "wall_span", "x": 0, "y": 3, "w": 6, "left": "cf_wall_granite_l", "mids": ["cf_wall_granite_mA", "cf_wall_granite_mB"], "right": "cf_wall_granite_r"},
            {"part": "c62_crown_crossed_swords_crest_4x2", "x": 1, "y": 3},
            {"macro": "wall_span", "x": 0, "y": 5, "w": 6, "left": "cf_wall_granite_l", "mids": ["cf_wall_granite_mA", "cf_wall_granite_mB"], "right": "cf_wall_granite_r"},
            {"part": "cf_win_granite_2w", "x": 1, "y": 5},
            {"part": "cf_win_granite_2w", "x": 3, "y": 5},
            {"macro": "wall_span", "x": 0, "y": 7, "w": 6, "left": "cf_wall_granite_pl", "mids": ["cf_wall_granite_pmA", "cf_wall_granite_pmB"], "right": "cf_wall_granite_pr"},
            {"part": "c09_sign_guard_crest_1x1", "x": 1, "y": 7},
            {"part": "cavity_arch_2x2", "x": 2, "y": 7},
            {"part": "c09_sign_jail_keys_1x1", "x": 4, "y": 7},
            {"part": "addon_lantern_lit", "x": 5, "y": 7},
        ],
        "doorEvents": [_door_arch(2, 7)],
    })

    # -------------------------------------------------------------------------
    # 14. `c62_cartographers_explorers_hq` — 지도제작자·대탐험가 학회관 (12×10, large)
    #     Copper-Roofed Atlas Library + Forward Right Observatory Dome Chart Tower
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c62_cartographers_explorers_hq",
        "name": "지도제작자·대탐험가 학회관",
        "enName": "Cartographers' & Explorers' Society",
        "description": "황동 천구의와 대형 지도 채광창을 갖춘 적벽돌 해도 도서관 우측 앞으로, 천문 관측 돔과 성좌 스테인드글라스가 빛나는 3층 항해·측량 관측탑이 돌출한 대탐험가 학회.",
        "cat": "town",
        "interior": ["study", "library", "guild"],
        "tags": _tags(
            "지도제작자", "탐험가학회", "지리학회", "해도실", "나침반", "천문돔",
            "cartographer", "explorers-society", "atlas-hall", "observatory", "navigation",
        ),
        "width": 12,
        "height": 10,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 8, "y": 7},

            # --- Recessed Left 8w Brick-Guild Atlas & Map Gallery (`x=0..7, y=2..8`, baseline `y=8`) ---
            *_stone_parapet_deck(0, 2, 8, 1, COPPER_SLABS, east_parapet=False),
            {"part": "c17_roof_orrery_globe_2x2", "x": 1, "y": 1},
            {"part": "c27_roof_stage_skylight_3x1", "x": 4, "y": 2},
            {"macro": "band_span", "x": 0, "y": 4, "w": 8, "left": "bg_band_l", "mids": ["bg_band_m"], "right": "bg_band_m"},
            {"macro": "wall_span", "x": 0, "y": 5, "w": 8, "left": "bg_wall_brick2f_l", "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"], "right": "bg_wall_brick2f_mA"},
            {"part": "bg_win_arch_lit_2w", "x": 1, "y": 5},
            {"part": "tc_win_oriel_bay_2w", "x": 4, "y": 5},
            {"macro": "wall_span", "x": 0, "y": 7, "w": 8, "left": "sl_wall_plinth_l", "mids": ["sl_wall_plinth_m"], "right": "sl_wall_plinth_m"},
            {"part": "c02_win_book_display_2w", "x": 1, "y": 7},
            {"part": "c17_sign_compass_map_1x1", "x": 3, "y": 7},
            {"part": "cavity_double_2x2", "x": 4, "y": 7},
            {"part": "c17_sign_owl_book_1x1", "x": 6, "y": 7},
            {"part": "c12_ao_seam_left_1x3", "x": 7, "y": 6},

            # --- Forward Right 4w Observatory Dome Chart Tower (`x=8..11, y=0..9`, baseline `y=9`) ---
            *_stone_parapet_deck(8, 2, 4, 1, COPPER_SLABS),
            {"part": "c05_observatory_dome_4x3", "x": 8, "y": 0},
            {"macro": "wall_span", "x": 8, "y": 4, "w": 4, "left": "sl_wall_ashlar_l", "mids": ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"], "right": "sl_wall_ashlar_r"},
            {"part": "c36_win_starchart_stained_2w", "x": 9, "y": 4},
            {"macro": "wall_span", "x": 8, "y": 6, "w": 4, "left": "bg_wall_brick2f_l", "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"], "right": "bg_wall_brick2f_r"},
            {"part": "bg_win_balcony_2w", "x": 9, "y": 6},
            {"macro": "wall_span", "x": 8, "y": 8, "w": 4, "left": "sl_wall_plinth_l", "mids": ["sl_wall_plinth_m"], "right": "sl_wall_plinth_r"},
            {"part": "c17_sign_compass_map_1x1", "x": 8, "y": 8},
            {"part": "sl_win_balustrade_1w", "x": 9, "y": 8},
            {"part": "c50_addon_brass_sundial_vane_2x2", "x": 10, "y": 8},
        ],
        "doorEvents": [_door_double(4, 7)],
    })

    # -------------------------------------------------------------------------
    # 15. `c62_pigeon_post_dovecote_hq` — 전서구 파발·비둘기탑 우편 본청 (11×10, large)
    #     Forward 3F Dovecote Tower + Pitched-Slate Sorting Hall & Dispatch Shelter
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c62_pigeon_post_dovecote_hq",
        "name": "전서구 파발·비둘기탑 우편 본청",
        "enName": "Pigeon-Post Couriers' Dovecote HQ",
        "description": "전서구 사육장이 얹힌 3층 목골조 비둘기 통신탑이 좌측 전방으로 솟고, 우측 청슬레이트 모임지붕 우편 분류동과 파발 공고 쉼터가 맞물린 왕국 전령·우편 본청.",
        "cat": "town",
        "interior": ["waiting_room", "guild"],
        "tags": _tags(
            "전서구", "비둘기탑", "우편길드", "파발소", "전령본부", "통신길드",
            "pigeon-post", "dovecote", "courier-hq", "post-office", "messenger-guild",
        ),
        "width": 11,
        "height": 10,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 3, "y": 7},

            # --- Recessed Right 7w Pitched-Slate Mail Sorting Hall (`x=4..10, y=1..8`, baseline `y=8`) ---
            {"macro": "ridge_span", "x": 4, "y": 1, "w": 7, "left": "sl_roof_hip_l", "mids": ["sl_roof_hip_mA", "sl_roof_hip_mB"], "right": "sl_roof_hip_r"},
            {"part": "c38_roof_dovecote_dormer_2x2", "x": 6, "y": 1},
            {"macro": "wall_span", "x": 4, "y": 4, "w": 7, "left": "ci_wall_plaster2f_mA", "mids": ["ci_wall_plaster2f_mB", "ci_wall_plaster2f_mA"], "right": "ci_wall_plaster2f_r"},
            {"part": "ci_win_green_shutter_2w", "x": 5, "y": 4},
            {"part": "ci_win_green_shutter_2w", "x": 8, "y": 4},
            {"macro": "band_span", "x": 4, "y": 6, "w": 7, "left": "tc_band_oak_m", "mids": ["tc_band_oak_m"], "right": "tc_band_oak_r"},
            {"macro": "wall_span", "x": 4, "y": 7, "w": 7, "left": "tc_wall_stone1f_mA", "mids": ["tc_wall_stone1f_mB", "tc_wall_stone1f_mA"], "right": "tc_wall_stone1f_r"},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 4},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 7},
            {"part": "c07_sign_post_horn_1x1", "x": 4, "y": 7},
            {"part": "cavity_double_2x2", "x": 5, "y": 7},
            {"part": "addon_lantern_lit", "x": 7, "y": 7},
            *[{"part": "tc2_courtyard_floor_mA" if cx % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": 9} for cx in range(8, 11)],
            {"part": "c62_addon_bounty_shelter_3x2", "x": 8, "y": 8},

            # --- Forward Left 4w 3F Dovecote Dispatch Tower (`x=0..3, y=0..9`, baseline `y=9`) ---
            *_stone_parapet_deck(0, 1, 4, 2, SLATE_SLABS),
            {"part": "c28_roof_pigeon_coop_2x2", "x": 1, "y": 0},
            {"macro": "wall_span", "x": 0, "y": 4, "w": 4, "left": "tc_wall_timber2f_l", "mids": ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB"], "right": "tc_wall_timber2f_r"},
            {"part": "rd_win_watchtower_belfry_2w", "x": 1, "y": 4},
            {"macro": "wall_span", "x": 0, "y": 6, "w": 4, "left": "sl_wall_ashlar_l", "mids": ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"], "right": "sl_wall_ashlar_r"},
            {"part": "tc_win_casement_lit_2w", "x": 1, "y": 6},
            {"macro": "wall_span", "x": 0, "y": 8, "w": 4, "left": "tc_wall_stone1f_l", "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"], "right": "tc_wall_stone1f_r"},
            {"part": "c01_addon_mailbox_bench_1x2", "x": 0, "y": 8},
            {"part": "cf_win_granite_2w", "x": 1, "y": 8},
            {"part": "c07_sign_post_horn_1x1", "x": 3, "y": 8},
        ],
        "doorEvents": [_door_double(5, 7)],
    })

    # -------------------------------------------------------------------------
    # 16. `c62_miners_engineers_crane_guild` — 광부·공병 크레인 기술길드 (13×10, large)
    #     Iron-Slab Crane & Gear-Vent Engineering Hall + Blast-Furnace Assay Annex
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c62_miners_engineers_crane_guild",
        "name": "광부·공병 크레인 기술길드",
        "enName": "Miners' & Engineers' Crane Guild",
        "description": "주철 슬래브 평지붕 위로 대형 목조 크레인과 톱니바퀴 환기구가 위용을 뽐내고, 우측 용광로 굴뚝 제련실 앞마당에 금광석 광차들이 늘어선 광부·공병 기술길드.",
        "cat": "town",
        "interior": ["workshop", "guild"],
        "tags": _tags(
            "광부길드", "공병길드", "기술자조합", "크레인", "채굴조합", "제련소", "톱니바퀴",
            "miners-guild", "engineers-guild", "crane", "foundry", "prospectors", "workshop",
        ),
        "width": 13,
        "height": 10,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 7, "y": 7},

            # --- Recessed Right 5w Blast-Furnace Smelting & Ore Annex (`x=8..12, y=3..8`, baseline `y=8`) ---
            *_stone_parapet_deck(8, 3, 5, 1, BASALT_SLABS, west_parapet=False),
            {"part": "cg_chimney_blast_furnace", "x": 10, "y": 2},
            *_slate_eave_span(8, 5, 5, right_cap=True),
            {"macro": "band_span", "x": 8, "y": 6, "w": 5, "left": "bg_band_m", "mids": ["bg_band_m"], "right": "bg_band_r"},
            {"macro": "wall_span", "x": 8, "y": 7, "w": 5, "left": "cf_wall_basalt_mA", "mids": ["cf_wall_basalt_mB", "cf_wall_basalt_mA"], "right": "cf_wall_basalt_r"},
            {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 5},
            {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 7},
            {"part": "c47_win_glass_furnace_2w", "x": 9, "y": 7},
            *[{"part": "tc2_courtyard_floor_mA" if cx % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": 9} for cx in range(8, 13)],
            {"part": "c28_addon_ore_crates_2x1", "x": 8, "y": 9},
            {"part": "c32_addon_ore_cart_2x1", "x": 11, "y": 9},

            # --- Forward Left 8w Iron-Deck Crane & Engineering Hall (`x=0..7, y=0..9`, baseline `y=9`) ---
            *_stone_parapet_deck(0, 2, 8, 1, IRON_SLABS),
            {"part": "c16_roof_gear_vent_2x2", "x": 1, "y": 1},
            {"part": "tc_addon_harbour_crane", "x": 4, "y": 0},
            {"macro": "band_span", "x": 0, "y": 4, "w": 8, "left": "bg_band_l", "mids": ["bg_band_m"], "right": "bg_band_r"},
            {"macro": "wall_span", "x": 0, "y": 5, "w": 8, "left": "bg_wall_brick2f_l", "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"], "right": "bg_wall_brick2f_r"},
            {"part": "wt_win_timber_lit_2w", "x": 1, "y": 5},
            {"part": "c16_sign_gear_1x1", "x": 3, "y": 5},
            {"part": "wt_win_timber_lit_2w", "x": 5, "y": 5},
            {"macro": "band_span", "x": 0, "y": 7, "w": 8, "left": "tc_band_oak_l", "mids": ["tc_band_oak_m"], "right": "tc_band_oak_r"},
            {"macro": "wall_span", "x": 0, "y": 8, "w": 8, "left": "cf_wall_basalt_pl", "mids": ["cf_wall_basalt_pmA", "cf_wall_basalt_pmB"], "right": "cf_wall_basalt_pr"},
            {"part": "cf_win_basalt_2w", "x": 0, "y": 8},
            {"part": "c28_sign_pickaxe_1x1", "x": 2, "y": 8},
            {"part": "cavity_arch_2x2", "x": 3, "y": 8},
            {"part": "c16_sign_gear_1x1", "x": 5, "y": 8},
            {"part": "cf_win_basalt_2w", "x": 6, "y": 8},
        ],
        "doorEvents": [_door_arch(3, 8)],
    })

    # -------------------------------------------------------------------------
    # 17. `c62_foresters_rangers_timber_guild` — 산림감시관·레인저 통나무 길드 (12×9, large)
    #     Pitched Weathered-Timber Alpine Lodge + Green-Turf Scouting & Archery Annex
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c62_foresters_rangers_timber_guild",
        "name": "산림감시관·레인저 통나무 길드",
        "enName": "Foresters' & Rangers' Timber Guild",
        "description": "사슴뿔·소나무 도끼 문장과 조각 목조 발코니를 단 통나무 모임지붕 산장 옆으로, 초록 잔디 지붕 정찰 오두막과 활쏘기 과녁·통나무 장작터가 이어진 레인저 산림 길드.",
        "cat": "town",
        "interior": ["guild", "tavern", "barracks"],
        "tags": _tags(
            "레인저길드", "산림감시관", "벌목꾼길드", "사냥꾼조합", "통나무산장", "산림조합",
            "foresters-guild", "rangers-guild", "timber-lodge", "woodcutters", "huntsmen",
        ),
        "width": 12,
        "height": 9,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 6, "y": 6},

            # --- Recessed Right 5w Green-Turf Scouting & Fletching Shed (`x=7..11, y=2..7`, baseline `y=7`) ---
            *_stone_parapet_deck(7, 2, 5, 1, TURF_SLABS, west_parapet=False),
            {"part": "c13_roof_potted_herbs_2x1", "x": 9, "y": 3},
            *[{"part": "c22_turf_eave_log_m", "x": cx, "y": 4} for cx in range(7, 12)],
            {"macro": "band_span", "x": 7, "y": 5, "w": 5, "left": "wt_band_m", "mids": ["wt_band_m"], "right": "wt_band_r"},
            {"macro": "wall_span", "x": 7, "y": 6, "w": 5, "left": "wt_wall_cobble1f_mA", "mids": ["wt_wall_cobble1f_mB", "wt_wall_cobble1f_mA"], "right": "wt_wall_cobble1f_r"},
            {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 4},
            {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 6},
            {"part": "wt_win_timber_lit_2w", "x": 8, "y": 6},
            *[{"part": "tc2_courtyard_floor_mA" if cx % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": 8} for cx in range(7, 12)],
            {"part": "c21_addon_archery_target_1x2", "x": 10, "y": 7},
            {"part": "c31_addon_wood_chop_2x1", "x": 8, "y": 8},

            # --- Forward Left 7w Pitched Weathered-Timber Ranger Lodge (`x=0..6, y=0..8`, baseline `y=8`) ---
            {"macro": "ridge_span", "x": 0, "y": 1, "w": 7, "left": "wt_roof_l", "mids": ["wt_roof_mA", "wt_roof_mB"], "right": "wt_roof_r"},
            {"part": "wt_chimney_stone_2x2", "x": 1, "y": 0},
            {"macro": "wall_span", "x": 0, "y": 4, "w": 7, "left": "wt_wall_clap2f_l", "mids": ["wt_wall_clap2f_mA", "wt_wall_clap2f_mB"], "right": "wt_wall_clap2f_r"},
            {"part": "wt_win_timber_lit_2w", "x": 1, "y": 4},
            {"part": "c31_sign_antler_1x1", "x": 3, "y": 4},
            {"part": "wt_win_timber_lit_2w", "x": 4, "y": 4},
            {"part": "c31_balcony_carved_2x1", "x": 4, "y": 5},
            {"macro": "band_span", "x": 0, "y": 6, "w": 7, "left": "wt_band_l", "mids": ["wt_band_m"], "right": "wt_band_r"},
            {"macro": "wall_span", "x": 0, "y": 7, "w": 7, "left": "wt_wall_cobble1f_l", "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"], "right": "wt_wall_cobble1f_r"},
            {"part": "c04_addon_lumber_logs_2x1", "x": 0, "y": 8},
            {"part": "c28_sign_axe_pine_1x1", "x": 2, "y": 7},
            {"part": "cavity_double_2x2", "x": 3, "y": 7},
            {"part": "c31_sign_pine_ranger_1x1", "x": 5, "y": 7},
            {"part": "addon_lantern_lit", "x": 6, "y": 7},
        ],
        "doorEvents": [_door_double(3, 7)],
    })

    # -------------------------------------------------------------------------
    # 18. `c62_merchants_bankers_exchange` — 대상단·은행가 교역 거래소 (14×10, medium w/ 2 doors!)
    #     Hanseatic Stepped-Gable Exchange Hall + Counting Wing & Fortified Bullion Vault
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c62_merchants_bankers_exchange",
        "name": "대상단·은행가 교역 거래소",
        "enName": "Merchants' & Bankers' Guild Exchange",
        "description": "한자 동맹 계단박공과 황금 천칭·왕관원장 문장을 내건 중앙 교역 거래소에 환전 창구(`c62_win_ticket_booth_2w`)가 열려 있고, 좌측 회계실과 우측 화강암 금고동이 결합된 대상단·은행 거래소.",
        "cat": "town",
        "interior": ["guild", "shop", "waiting_room"],
        "tags": _tags(
            "상단길드", "은행거래소", "환전소", "대상단", "상인조합", "금고", "한자박공",
            "merchants-guild", "bankers-exchange", "bourse", "bullion-vault", "counting-house",
        ),
        "width": 14,
        "height": 10,
        "stamps": [
            # --- Recessed Left 4w Counting House & Showroom (`x=0..3, y=3..8`, baseline `y=8`) ---
            *_marble_parapet_deck(0, 3, 4, 1, COPPER_SLABS, east_parapet=False),
            *_marble_eave_span(0, 5, 4),
            {"macro": "band_span", "x": 0, "y": 6, "w": 4, "left": "bg_band_l", "mids": ["bg_band_m"], "right": "bg_band_m"},
            {"macro": "wall_span", "x": 0, "y": 7, "w": 4, "left": "rm_wall_rustic1f_l", "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"], "right": "rm_wall_rustic1f_mA"},
            {"part": "c02_sign_jeweler_1x1", "x": 0, "y": 7},
            {"part": "cavity_single_1x2", "x": 1, "y": 7},
            {"part": "c07_sign_bank_coins_1x1", "x": 2, "y": 7},

            # --- Recessed Right 4w Fortified Granite Bullion Vault (`x=10..13, y=2..8`, baseline `y=8`) ---
            *_crenellated_flat_deck(10, 2, 4, 1, "granite", FORT_SLABS, west_parapet=False),
            {"part": "c21_roof_watch_brazier_1x1", "x": 12, "y": 3},
            {"macro": "band_span", "x": 10, "y": 5, "w": 4, "left": "rm_band_m", "mids": ["rm_band_m"], "right": "rm_band_r"},
            {"macro": "wall_span", "x": 10, "y": 6, "w": 4, "left": "cf_wall_granite_mA", "mids": ["cf_wall_granite_mB", "cf_wall_granite_mA"], "right": "cf_wall_granite_r"},
            {"macro": "wall_span", "x": 10, "y": 7, "w": 4, "left": "cf_wall_granite_pmA", "mids": ["cf_wall_granite_pmB", "cf_wall_granite_pmA"], "right": "cf_wall_granite_pr"},
            {"part": "c09_win_prison_bars_2w", "x": 11, "y": 7},

            # Seam shadows around forward exchange (`x=4..9`)
            {"part": "bg_wall_slate1f_mA", "x": 4, "y": 7},
            {"part": "bg_wall_slate1f_mA", "x": 9, "y": 7},
            {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 6},
            {"part": "rd_ao_seam_right_1x2", "x": 10, "y": 5},
            {"part": "rd_ao_seam_right_1x2", "x": 10, "y": 7},

            # --- Forward +1-Tile Stepped 6w Hanseatic Stepped-Gable Exchange (`x=4..9, y=1..9`, baseline `y=9`) ---
            {"macro": "ridge_span", "x": 4, "y": 1, "w": 6, "left": "bg_roof_l", "mids": ["bg_roof_mA", "bg_roof_mB"], "right": "bg_roof_r"},
            {"part": "bg_stepped_gable_4w", "x": 5, "y": 1},
            {"macro": "band_span", "x": 4, "y": 4, "w": 6, "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r"},
            {"part": "c52_sign_hanse_crest_2x1", "x": 6, "y": 4},
            {"macro": "wall_span", "x": 4, "y": 5, "w": 6, "left": "bg_wall_brick2f_l", "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"], "right": "bg_wall_brick2f_r"},
            {"part": "c20_banner_royal_1x2", "x": 4, "y": 5},
            {"part": "bg_win_arch_lit_2w", "x": 6, "y": 5},
            {"part": "c20_banner_royal_1x2", "x": 9, "y": 5},
            {"macro": "band_span", "x": 4, "y": 7, "w": 6, "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r"},
            {"macro": "wall_span", "x": 4, "y": 8, "w": 6, "left": "rm_wall_marble2f_l", "mids": ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"], "right": "rm_wall_marble2f_r"},
            {"part": "c62_win_ticket_booth_2w", "x": 4, "y": 8},
            {"part": "cavity_arch_2x2", "x": 6, "y": 8},
            {"part": "c28_sign_crown_ledger_1x1", "x": 8, "y": 8},
            {"part": "c19_sign_scales_law_1x1", "x": 9, "y": 8},
        ],
        "doorEvents": [_door_arch(6, 8), _door_single(1, 7)],
    })

    # -------------------------------------------------------------------------
    # 19. `c62_alchemists_herbalists_guild` — 연금술사·약초학자 조합 회관 (12×10, large)
    #     Twin Alembic-Chimney Stucco Hall + True-3/4 Glazed Botanical Greenhouse Wing
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c62_alchemists_herbalists_guild",
        "name": "연금술사·약초학자 조합 회관",
        "enName": "Alchemists' & Herbalists' Guild Hall",
        "description": "구리 증류기 알렘빅 굴뚝과 비전 스테인드글라스를 갖춘 회벽·이끼석 연금술 본관 옆에, 완만한 3/4 유리 온실 약초 재배동과 약초 화단이 맞물린 연금술·약초학 조합.",
        "cat": "town",
        "interior": ["workshop", "study", "shop"],
        "tags": _tags(
            "연금술길드", "약초학자", "약제사조합", "온실", "포션길드", "알렘빅",
            "alchemists-guild", "herbalists-guild", "apothecary", "greenhouse", "potion",
        ),
        "width": 13,
        "height": 10,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 6, "y": 7},

            # --- Recessed Right 6w True-3/4 Glazed Botanical Greenhouse (`x=7..12, y=2..8`, baseline `y=8`) ---
            {"macro": "ridge_span", "x": 7, "y": 2, "w": 6, "left": "c05_greenhouse_roof_l", "mids": ["c05_greenhouse_roof_m"], "right": "c05_greenhouse_roof_r"},
            {"part": "c05_greenhouse_wall_2w", "x": 7, "y": 5},
            {"part": "c05_greenhouse_wall_2w", "x": 9, "y": 5},
            {"part": "c05_greenhouse_wall_2w", "x": 11, "y": 5},
            {"macro": "wall_span", "x": 7, "y": 7, "w": 6, "left": "mc_wall_field1f_mA", "mids": ["mc_wall_field1f_mB", "mc_wall_field1f_mA"], "right": "mc_wall_field1f_r"},
            {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 5},
            {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 7},
            {"part": "c05_addon_herb_planters_2x1", "x": 8, "y": 8},
            {"part": "c05_addon_herb_planters_2x1", "x": 11, "y": 8},

            # --- Forward Left 7w Alembic-Chimney Alchemist Guildhouse (`x=0..6, y=0..9`, baseline `y=9`) ---
            *_stone_parapet_deck(0, 1, 7, 2, COPPER_SLABS),
            {"part": "c36_chimney_alembic_hood_2x2", "x": 1, "y": 0},
            {"part": "cg_chimney_alchemist_flue", "x": 4, "y": 0},
            *_slate_eave_span(0, 4, 7, right_cap=True),
            {"macro": "wall_span", "x": 0, "y": 5, "w": 7, "left": "mc_wall_stucco2f_l", "mids": ["mc_wall_stucco2f_mA", "mc_wall_stucco2f_mB"], "right": "mc_wall_stucco2f_r"},
            {"part": "mc_addon_ivy_wall_1x2", "x": 0, "y": 5},
            {"part": "c05_win_arcane_stained_2w", "x": 1, "y": 5},
            {"part": "c05_win_arcane_stained_2w", "x": 4, "y": 5},
            {"macro": "band_span", "x": 0, "y": 7, "w": 7, "left": "mc_band_l", "mids": ["mc_band_m"], "right": "mc_band_r"},
            {"macro": "wall_span", "x": 0, "y": 8, "w": 7, "left": "mc_wall_field1f_l", "mids": ["mc_wall_field1f_mA", "mc_wall_field1f_mB"], "right": "mc_wall_field1f_r"},
            {"part": "mc_win_ivy_lit_2w", "x": 0, "y": 8},
            {"part": "c05_sign_potion_1x1", "x": 2, "y": 8},
            {"part": "cavity_arch_2x2", "x": 3, "y": 8},
            {"part": "c14_sign_tea_spice_1x1", "x": 5, "y": 8},
            {"part": "addon_lantern_lit", "x": 6, "y": 8},
        ],
        "doorEvents": [_door_arch(3, 8)],
    })

    # -------------------------------------------------------------------------
    # 20. `c62_inter_guild_grand_assembly` — 범길드 대평의회·연합 의사당 (16×11, xlarge)
    #     Monumental 16×11 Three-Wing Copper-Clerestory Civic & Inter-Guild Parliament
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c62_inter_guild_grand_assembly",
        "name": "범길드 대평의회·연합 의사당",
        "enName": "Grand Inter-Guild Grand Assembly Hall",
        "description": "동판 채광 클리어스토리와 쌍둥이 길드 깃대가 솟은 대의사당 아래 좌우 대표단 회랑 날개·뮤즈 조각상·대형 공고 쉼터가 펼쳐지고, 교차 대검 문장 열주 포티코가 돌출한 범길드 연합 총회관.",
        "cat": "town",
        "interior": ["great_hall", "guild", "waiting_room"],
        "tags": _tags(
            "범길드의사당", "길드평의회", "연합총회관", "대의사당", "길드연합", "열주포티코",
            "inter-guild", "assembly-hall", "guild-parliament", "council-hall", "conclave", "xlarge",
        ),
        "width": 16,
        "height": 11,
        "stamps": [
            # --- Recessed Left & Right 4w Guild Delegation Wings (`x=0..3` & `x=12..15`, `y=3..8`, baseline `y=8`) ---
            *_marble_parapet_deck(0, 3, 4, 1, SLATE_SLABS, east_parapet=False),
            {"part": "c19_roof_temple_brazier_1x2", "x": 1, "y": 2},
            *_marble_eave_span(0, 5, 4),
            {"macro": "band_span", "x": 0, "y": 6, "w": 4, "left": "sl_band_cornice_l", "mids": ["sl_band_cornice_m"], "right": "sl_band_cornice_m"},
            {"macro": "wall_span", "x": 0, "y": 7, "w": 4, "left": "sl_wall_ashlar_l", "mids": ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"], "right": "sl_wall_ashlar_mA"},
            {"part": "cg_win_civic_council_2w", "x": 1, "y": 7},
            *[{"part": "tc2_courtyard_floor_mA" if (cx + cy) % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": cy} for cy in (9, 10) for cx in range(0, 4)],
            {"part": "c62_addon_sculpture_pedestal_2x2", "x": 1, "y": 9},

            *_marble_parapet_deck(12, 3, 4, 1, SLATE_SLABS, west_parapet=False),
            {"part": "c19_roof_temple_brazier_1x2", "x": 14, "y": 2},
            *_marble_eave_span(12, 5, 4),
            {"macro": "band_span", "x": 12, "y": 6, "w": 4, "left": "sl_band_cornice_m", "mids": ["sl_band_cornice_m"], "right": "sl_band_cornice_r"},
            {"macro": "wall_span", "x": 12, "y": 7, "w": 4, "left": "sl_wall_ashlar_mB", "mids": ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"], "right": "sl_wall_ashlar_r"},
            {"part": "cg_win_civic_council_2w", "x": 13, "y": 7},
            *[{"part": "tc2_courtyard_floor_mA" if (cx + cy) % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": cy} for cy in (9, 10) for cx in range(12, 16)],
            {"part": "c62_addon_bounty_shelter_3x2", "x": 12, "y": 9},

            # --- Elevated Central 8w Copper-Clerestory Parliament Crown (`x=4..11, y=0..4`) ---
            *_marble_parapet_deck(4, 1, 8, 1, COPPER_SLABS),
            {"part": "c21_roof_flagpole_1x2", "x": 4, "y": 0},
            {"part": "c50_crown_copper_clerestory_4x2", "x": 6, "y": 0},
            {"part": "c21_roof_flagpole_1x2", "x": 11, "y": 0},
            *_marble_eave_span(4, 3, 8),
            {"macro": "wall_span", "x": 4, "y": 4, "w": 8, "left": "rm_wall_marble2f_l", "mids": ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"], "right": "rm_wall_marble2f_r"},
            {"part": "cg_win_civic_council_2w", "x": 4, "y": 4},
            {"part": "cg_win_civic_council_2w", "x": 10, "y": 4},
            {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 3},
            {"part": "rd_ao_seam_right_1x2", "x": 12, "y": 3},

            # Seam shadows around forward portico (`x=4..11`)
            {"part": "bg_wall_slate1f_mA", "x": 4, "y": 8},
            {"part": "bg_wall_slate1f_mA", "x": 11, "y": 8},
            {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 7},
            {"part": "rd_ao_seam_right_1x2", "x": 12, "y": 6},
            {"part": "rd_ao_seam_right_1x2", "x": 12, "y": 8},

            # --- Forward +1-Tile Stepped 8w Grand Inter-Guild Colonnade Portico (`x=4..11, y=5..10`, baseline `y=10`) ---
            *_marble_parapet_deck(4, 5, 8, 1, COFFER_SLABS),
            {"part": "c62_crown_crossed_swords_crest_4x2", "x": 6, "y": 5},
            {"macro": "wall_span", "x": 4, "y": 7, "w": 8, "left": "rm_wall_marble2f_l", "mids": ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"], "right": "rm_wall_marble2f_r"},
            {"part": "c62_banner_golden_harp_1x2", "x": 4, "y": 7},
            {"part": "c27_banner_crimson_gold_1x2", "x": 5, "y": 7},
            {"part": "rm_win_rose_oculus_2w", "x": 7, "y": 7},
            {"part": "c27_banner_crimson_gold_1x2", "x": 10, "y": 7},
            {"part": "c62_banner_golden_harp_1x2", "x": 11, "y": 7},
            {"macro": "wall_span", "x": 4, "y": 9, "w": 8, "left": "rm_wall_rustic1f_l", "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"], "right": "rm_wall_rustic1f_r"},
            {"part": "ge_portico_col_1x2", "x": 4, "y": 9},
            {"part": "c07_sign_guild_crest_1x1", "x": 5, "y": 9},
            {"part": "ge_portico_col_1x2", "x": 6, "y": 9},
            {"part": "cavity_double_2x2", "x": 7, "y": 9},
            {"part": "ge_portico_col_1x2", "x": 9, "y": 9},
            {"part": "c28_sign_adventurer_crest_1x1", "x": 10, "y": 9},
            {"part": "ge_portico_col_1x2", "x": 11, "y": 9},
        ],
        "doorEvents": [_door_double(7, 9)],
    })

    return buildings


def _run_prosecutor_audit(buildings: list[dict[str, Any]], lib: UnifiedPartLibrary) -> None:
    """Automated anti-prosecutor zero-defect audit across all 20 buildings."""
    assert len(buildings) == 20, f"Expected 20 buildings, got {len(buildings)}"
    seen_ids: set[str] = set()
    for idx, b in enumerate(buildings, start=1):
        bid = b["id"]
        assert bid.startswith("c62_") and bid not in seen_ids, f"Invalid/duplicate id: {bid}"
        seen_ids.add(bid)
        assert b["cat"] in ("town", "castle"), f"{bid}: invalid cat {b['cat']}"
        assert b["interior"] and set(b["interior"]).issubset(CANONICAL_INTERIORS), (
            f"{bid}: non-canonical interior {b['interior']}"
        )
        doors = b.get("doorEvents") or []
        assert len(doors) >= 1, f"#{idx:02d} {bid}: missing doors"

        res = lib.compile_building(b, LayeredTileAtlas(), render_images=True)
        alpha = np.asarray(res["closedImage"])[:, :, 3]
        h_px, _ = alpha.shape
        for tx in range(b["width"]):
            # Sample inner 4px band (or curved cylinder core on outer turret edges)
            x_lo = tx * 16 + (8 if tx == 0 else 4)
            x_hi = tx * 16 + (8 if tx == b["width"] - 1 else 12)
            if x_lo >= x_hi:
                x_lo, x_hi = tx * 16 + 6, tx * 16 + 10
            col_any = (alpha[:, x_lo:x_hi] == 255).any(axis=1)
            ys = np.where(col_any)[0]
            assert len(ys) >= 40, f"{bid}: column tx={tx} lacks grounded wall+roof volume ({len(ys)}px)"
            # Grounded wing baseline check (no overhanging roofs floating high above ground)
            assert ys.max() >= (b["height"] - 3) * 16 - 1, (
                f"{bid}: overhanging/floating column tx={tx}, max_y={ys.max()}/{h_px - 1}"
            )
            # Zero horizontal gap inside grounded mass
            bot_y = int(ys[-1])
            top_contig = bot_y
            while top_contig > 0 and (alpha[top_contig - 1, tx * 16 : (tx + 1) * 16] > 0).any():
                top_contig -= 1
            span = bot_y - top_contig + 1
            assert span >= 48, f"{bid}: horizontal gap or thin mass at tx={tx} (span={span}px)"


def main() -> None:
    saved_parts = author_c62_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])
    buildings = build_20_entertainment_and_guild_buildings()
    _run_prosecutor_audit(buildings, lib)

    pack_doc = emit_pack_outputs(
        PACK_SLUG,
        PACK_TITLE,
        OUT_DIR,
        buildings,
        lib,
        featured_gif_index=10,
    )
    tier_counts: dict[str, int] = {}
    for b in pack_doc["buildings"]:
        tier_counts[b["tier"]] = tier_counts.get(b["tier"], 0) + 1
    print(json.dumps({
        "status": "ok",
        "packSlug": pack_doc["packSlug"],
        "newPartsCount": len(saved_parts),
        "typesCount": pack_doc["typesCount"],
        "unique2LayerTiles": pack_doc["unique2LayerTiles"],
        "pvErrors": pack_doc["pvErrors"],
        "overlapErrors": pack_doc["overlapErrors"],
        "tierCounts": tier_counts,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
