#!/usr/bin/env python3
"""Category 66 (`cat66_mines_industry_20` — 광산·선광장·정수장·벽돌가마·증기주물소·채석장 20종) Builder.

Built strictly to the `building-gen-v2` 2-Layer Modular Architecture, 5 Spatial-Depth Laws (`SD1`–`SD5`),
and Anti-Prosecutor Zero-Defect Rules:
  - Part A: Authors 6 brand-new crisp 16px signature industrial & mining parts (`c66_*`) verified via
    `save_verified_part` (`pv=0`, `av=0`, `#000000=0px`, `dark0Ratio <= 0.28`, material-tinted dark outlines):
      1. `c66_crown_headframe_pulley_3x3`  — Braced oak mine-shaft headframe tower & spoked pulley sheave wheel
      2. `c66_chimney_blast_twinstack_2x2` — Iron-banded crimson brick blast-furnace twin stack with ember glow
      3. `c66_addon_coal_hopper_2x2`       — Riveted iron coal-hopper trestle & slanted loading chute
      4. `c66_addon_sluice_wheel_2x2`      — Dressed stone water-cistern spillway & timber-iron sluice wheel
      5. `c66_addon_quarry_granite_2x2`    — Stacked split-and-dressed quarry granite blocks with lifting tongs
      6. `c66_chimney_boiler_vent_2x2`     — Glowing patinated-copper steam boiler vent hood & pressure gauge
  - Part B: Assembles EXACTLY 20 genuinely diverse Mineheads, Ore Depots, Waterworks, Brick Kilns,
    Steam Foundries & Quarry Buildings (`cat: "town"` or `"castle"`, canonical `interior` kinds strictly
    from `smithy`, `workshop`, `warehouse`, `storeroom`, `carpentry`, `pottery`, `guard_room`, `mill`):
      01. `c66_iron_mine_headframe`          — 목조 수직갱 권양탑 철광소 (11x9)
      02. `c66_ore_weighing_assay_shed`      — 광차 계량·시금 감정소 (10x8)
      03. `c66_twinstack_blast_foundry`      — 쌍굴뚝 벽돌 용광로 주물소 (12x9)
      04. `c66_municipal_stone_waterworks`   — 시립 석조 정수장·저수조 (12x9)
      05. `c66_quarry_granite_hoist_yard`    — 채석장 화강암 절단·인양장 (12x8)
      06. `c66_beehive_brick_tile_kiln`      — 벽돌·기와 벌집가마 도요지 (11x9)
      07. `c66_industrial_glassworks_hall`   — 산업용 유리 용해로 제유소 (12x9)
      08. `c66_water_timber_sawmill`         — 수력 물레방아 원목 제재소 (12x8)
      09. `c66_lime_burning_stone_kiln`      — 석회 소성 석조 가마터 (10x9)
      10. `c66_coal_hopper_rail_depot`       — 석탄 호퍼·광차 철도 적하장 (13x8)
      11. `c66_copper_boiler_engine_house`   — 동제 보일러·증기 펌프 기관실 (11x9)
      12. `c66_deepshaft_elevator_tower`     — 심부 수직갱 승강 권양탑 (10x10)
      13. `c66_miners_lamproom_dryhouse`     — 광부 등불실·작업복 건조동 (10x8)
      14. `c66_stone_crusher_stamp_mill`     — 광석 파쇄 스탬프 분쇄소 (12x9)
      15. `c66_salt_brine_boiling_works`     — 암염 염수 증발·제염 가마소 (11x8)
      16. `c66_slag_ingot_warehouse`         — 제철 선철·금속 주괴 보세창고 (12x8)
      17. `c66_powder_blasting_magazine`     — 발파 화약 안전 탄약고 (9x7)
      18. `c66_quarry_foreman_clock_office`  — 채석장 감독관 시계탑 사무소 (10x9)
      19. `c66_sawtooth_heavy_machine_works` — 톱니지붕 중기계 제작 공창 (13x9)
      20. `c66_grand_royal_ironworks_mint`   — 왕립 대제철소·주화 주조 본창 (15x10)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[4]
if str(REPO_ROOT / "harness/building-gen") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "harness/building-gen"))

from building_gen.assemble import _expand_macro  # noqa: E402
from building_gen.catalog100_lib import (  # noqa: E402
    BGEN_ROOT,
    UnifiedPartLibrary,
    emit_pack_outputs,
    pal_color,
    save_verified_part,
)

PACK_SLUG = "cat66_mines_industry_20"
PACK_TITLE = "광산·선광장·정수장·벽돌가마·증기주물소·채석장 20종"
OUT_DIR = BGEN_ROOT / "catalog100" / PACK_SLUG
PARTS_DIR = OUT_DIR / "parts"

ALLOWED_INTERIORS = {
    "smithy",
    "workshop",
    "warehouse",
    "storeroom",
    "carpentry",
    "pottery",
    "guard_room",
    "mill",
}

ALLOWED_CATS = {"town", "castle"}

# =============================================================================
# LOCKED 91-COLOR BEODEUL CITY PALETTE SWATCHES (`beodeul-city.json`, 0px #000000)
# =============================================================================

# Deep Material-Tinted Outlines & Cavern Voids (ZERO #000000)
K0 = pal_color("#130d06")
K1 = pal_color("#1e150a")
K2 = pal_color("#22150c")
B_VOID = pal_color("#071528")
B_DK1 = pal_color("#201e45")
B_SLT = pal_color("#212d42")

# Forged Iron / Basalt / Granite / Limestone Greys
I0 = pal_color("#262729")
I1 = pal_color("#37383c")
I2 = pal_color("#4b4b52")
I3 = pal_color("#5a5b62")
I4 = pal_color("#5b6667")
I5 = pal_color("#777579")
I6 = pal_color("#797a84")
I7 = pal_color("#929391")
I8 = pal_color("#a8aaa7")
I9 = pal_color("#c4c6c3")
S_LIME = pal_color("#d9d2be")
S_CRM = pal_color("#dee0dd")
S_WHT = pal_color("#f7fdff")

# Warm Plaster & Sandstone Accents
P0 = pal_color("#867972")
P1 = pal_color("#9a8c81")
P2 = pal_color("#b1a094")
P3 = pal_color("#c8b5a8")
P4 = pal_color("#e5d4c3")
P5 = pal_color("#f4ddcc")

# Refractory Brick / Crimson / Molten Furnace Ember Ramp
R_DK0 = pal_color("#341826")
R_DK1 = pal_color("#502120")
R_BRG = pal_color("#6b2c2b")
R_MD0 = pal_color("#793130")
R_MD1 = pal_color("#8a3837")
R_HI0 = pal_color("#923b3a")
R_VIV = pal_color("#a40100")
R_ROS = pal_color("#e8d2d2")

# Oxidized Copper Teal, Water & Moss Ramp
T_DK = pal_color("#374243")
T_HI = pal_color("#3fa2ae")
G0 = pal_color("#3f723e")
G1 = pal_color("#618c3b")
G2 = pal_color("#729c44")
G3 = pal_color("#8bb14e")

# Seasoned Oak / Burnished Copper / Brass / Molten Gold
W0 = pal_color("#22150c")
W1 = pal_color("#312210")
W2 = pal_color("#452a17")
W3 = pal_color("#573921")
W4 = pal_color("#653f23")
W5 = pal_color("#744c2a")
W6 = pal_color("#885a26")
W7 = pal_color("#9b5d2b")
W8 = pal_color("#ae6930")
TC_RUST = pal_color("#b85530")
W_BRZ = pal_color("#ba7033")
W_COP = pal_color("#c87937")
W_AMB = pal_color("#c97a33")
W_HI = pal_color("#c69250")
GOLD = pal_color("#fbc10d")
GOLD_LT = pal_color("#f0df97")

COMMON_TAGS = [
    "버들항",
    "광산",
    "산업시설",
    "공장",
    "제철소",
    "주물소",
    "채석장",
    "작업장",
    "beodeul",
    "mine",
    "industry",
    "foundry",
    "quarry",
    "works",
]


class GridCanvas:
    """Deterministic 16px-grid RGBA pixel canvas with strict overlay transparency checks."""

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
        if x1 < x0:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y1 < y0:
            y0, y1 = y1, y0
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
                if bool((sub == 255).all()):
                    self.arr[ty * 16, tx * 16] = (0, 0, 0, 0)
        return Image.fromarray(self.arr, mode="RGBA")


def _paint_cobble_apron(cv: GridCanvas, x0: int, x1: int, y_bot: int) -> None:
    """Grounded 3px stone/iron industrial yard apron with transparent bevel corners."""
    cv.hline(x0 + 2, x1 - 2, y_bot, I0)
    for x in range(x0 + 1, x1):
        cv.px(x, y_bot - 1, I1 if (x % 5 == 0) else I2)
    for x in range(x0 + 2, x1 - 1):
        cv.px(x, y_bot - 2, I2 if ((x + 2) % 5 == 0) else (I5 if x % 2 == 0 else I3))


# =============================================================================
# PART A — AUTHOR 6 SIGNATURE MINING & INDUSTRIAL PARTS (`c66_*`)
# =============================================================================


def _build_c66_crown_headframe_pulley_3x3() -> Image.Image:
    """`3x3` (`48x48`) Heavy braced oak mine-shaft headframe tower & spoked iron pulley wheel."""
    cv = GridCanvas(3, 3)

    # 1. Bolted stone & forged-iron shaft collar curb at base (`x=4..43, y=40..46`)
    cv.hline(5, 42, 46, I0)
    cv.rect(4, 41, 43, 45, I3)
    cv.hline(4, 43, 40, S_CRM)
    cv.hline(4, 43, 41, I8)
    cv.hline(4, 43, 45, I1)
    # Dark open mine-shaft hatch mouth in collar (`x=14..33, y=41..44`) + peeking ore-cage bar
    cv.rect(14, 41, 33, 44, B_VOID)
    cv.hline(14, 33, 41, I1)
    cv.rect(18, 38, 29, 43, I2)
    cv.hline(18, 29, 38, GOLD_LT)
    cv.hline(18, 29, 39, W8)
    for cx in (19, 23, 28):
        cv.vline(cx, 39, 43, I7 if cx < 25 else I1)

    # 2. Twin tapered heavy oak A-frame headframe legs (`y=15..41`) + X cross-braces
    for step in range(27):
        y = 15 + step
        dx = (step * 7) // 26  # flares outward from x=12..35 at top to x=5..42 at bottom
        xl = 12 - dx
        xr = 33 + dx
        # Left oak leg (3px thick)
        cv.px(xl, y, W_HI)
        cv.px(xl + 1, y, W6)
        cv.px(xl + 2, y, W2)
        # Right oak leg (3px thick)
        cv.px(xr, y, W5)
        cv.px(xr + 1, y, W3)
        cv.px(xr + 2, y, W1)
        # Inner rear secondary struts for 3/4 depth
        if step >= 4:
            cv.px(xl + 5, y, W3)
            cv.px(xr - 3, y, W1)

    # Horizontal oak girts + iron bolt plates (`y=24..25` and `y=33..34`)
    cv.hline(9, 38, 24, W_HI)
    cv.hline(9, 38, 25, W3)
    cv.hline(7, 40, 33, W6)
    cv.hline(7, 40, 34, W2)
    # Diagonal oak X-bracing between girts (`y=26..32`)
    for i in range(7):
        cv.px(12 + i * 3, 26 + i, W5)
        cv.px(34 - i * 3, 26 + i, W4)
    for bx, by in ((10, 24), (37, 24), (8, 33), (39, 33)):
        cv.rect(bx, by, bx + 1, by + 1, I8)

    # 3. Upper sheave-wheel timber platform & wrought-iron safety railing (`x=9..38, y=12..16`)
    cv.hline(10, 37, 11, I7)
    for rx in range(10, 38, 4):
        cv.vline(rx, 11, 14, I2)
    cv.hline(8, 39, 14, GOLD_LT)
    cv.hline(8, 39, 15, W6)
    cv.hline(9, 38, 16, W1)

    # 4. Taut steel hoist cables: vertical shaft cable (`x=23..24`) + diagonal drum lead (`x=28..42`)
    cv.vline(23, 10, 38, S_CRM)
    cv.vline(24, 10, 38, I1)
    for step in range(26):
        rx = 28 + (step * 14) // 25
        ry = 9 + step
        cv.px(rx, ry, I8)
        cv.px(rx + 1, ry, I1)

    # 5. Giant Spoked Cast-Iron & Brass Headframe Pulley Sheave Wheel (`cx=23.5, cy=9.5, r=7.2`)
    cx0, cy0 = 23.5, 9.5
    for sp_deg in range(0, 360, 45):
        rad = math.radians(sp_deg)
        for s in range(2, 12):
            d = s * 0.5
            sx = int(round(cx0 + d * math.cos(rad)))
            sy = int(round(cy0 + d * math.sin(rad)))
            cv.px(sx, sy, I8 if sy <= cy0 else I3)
    for y in range(2, 18):
        for x in range(15, 33):
            d = math.hypot(x - cx0, y - cy0)
            if 5.8 <= d <= 7.3:
                cv.px(x, y, S_CRM if (x + y) < 32 else (I6 if y < 12 else I1))
            elif 4.7 <= d < 5.8:
                cv.px(x, y, W_AMB if y < 11 else W4)
            elif d <= 2.1:
                cv.px(x, y, GOLD_LT if d <= 1.0 else GOLD)

    # Bearing pillow-blocks & warm miner's beacon lantern on headframe deck (`x=11..13, y=10..13`)
    cv.rect(21, 12, 26, 14, I2)
    cv.rect(11, 11, 12, 13, GOLD)
    cv.px(11, 11, S_WHT)

    return cv.to_overlay_image()


def _build_c66_chimney_blast_twinstack_2x2() -> Image.Image:
    """`2x2` (`32x32`) Iron-banded crimson brick blast-furnace twin stack with ember glow."""
    cv = GridCanvas(2, 2)

    # 1. Stepped stone & iron roof collar base (`x=2..29, y=25..30`)
    cv.hline(3, 29, 30, I0)
    cv.rect(2, 26, 29, 29, I3)
    cv.hline(2, 29, 25, S_CRM)
    cv.hline(2, 29, 26, I8)
    cv.hline(2, 29, 29, I1)

    # 2. Connecting wrought-iron tie-bridge & damper strut (`x=12..19, y=12..15`)
    cv.hline(12, 19, 12, I8)
    cv.hline(12, 19, 13, I2)
    cv.hline(12, 19, 15, I1)
    cv.px(15, 14, I6)
    cv.px(16, 14, I6)

    # 3. Twin tapered refractory crimson-brick blast stacks (`x0=3..13` left, `x0=18..28` right)
    for sx0 in (3, 18):
        for y in range(6, 26):
            taper = 1 if y < 14 else 0
            xl = sx0 + taper
            xr = sx0 + 10 - taper
            is_band = y in (10, 16, 22)
            for x in range(xl, xr + 1):
                if is_band:
                    if x == xl:
                        col = S_CRM
                    elif x <= xl + 4:
                        col = I7
                    elif x < xr:
                        col = I2
                    else:
                        col = I0
                else:
                    mortar = ((x + (y // 2)) % 3 == 0)
                    if x == xl:
                        col = R_ROS if y < 14 else R_HI0
                    elif x <= xl + 4:
                        col = R_HI0 if not mortar else R_MD1
                    elif x <= xr - 2:
                        col = R_MD0 if not mortar else R_BRG
                    elif x == xr - 1:
                        col = R_DK1
                    else:
                        col = R_DK0
                cv.px(x, y, col)

        # Flared corbelled cast-iron & brick furnace crown (`y=4..6`)
        cv.hline(sx0, sx0 + 10, 6, I1)
        cv.hline(sx0, sx0 + 10, 5, R_HI0)
        cv.hline(sx0 + 1, sx0 + 9, 4, I8)
        cv.px(sx0, 4, S_CRM)
        cv.px(sx0 + 10, 5, I0)

        # Glowing molten blast-furnace ember throat & rising heat sparks (`y=1..4`)
        cv.hline(sx0 + 2, sx0 + 8, 4, R_VIV)
        cv.hline(sx0 + 3, sx0 + 7, 3, W_AMB)
        cv.hline(sx0 + 4, sx0 + 6, 3, GOLD)
        cv.px(sx0 + 5, 2, GOLD_LT)
        cv.px(sx0 + 4, 2, W_COP)
        cv.px(sx0 + 6, 1, GOLD)

    return cv.to_overlay_image()


def _build_c66_addon_coal_hopper_2x2() -> Image.Image:
    """`2x2` (`32x32`) Riveted iron coal-hopper trestle & slanted loading chute."""
    cv = GridCanvas(2, 2)
    _paint_cobble_apron(cv, 1, 30, 31)

    # 1. Heavy timber & iron trestle legs (`x=4..6` & `x=25..27`, `y=15..29`) + cross-ties
    for lx in (4, 25):
        cv.vline(lx, 15, 29, W_HI if lx < 15 else W6)
        cv.vline(lx + 1, 15, 29, W4)
        cv.vline(lx + 2, 15, 29, W1)
    cv.hline(4, 27, 22, W5)
    cv.hline(4, 27, 23, W1)
    for i in range(6):
        cv.px(7 + i, 21 - i, W4)
        cv.px(24 - i, 21 - i, W3)

    # 2. Heaped glistening coal/anthracite & golden pyrite flecks atop hopper (`x=5..26, y=2..6`)
    for y in range(2, 6):
        ins = (6 - y) * 2
        for x in range(4 + ins, 28 - ins):
            col = I0 if (x + y) % 3 == 0 else (I2 if (x * 3 + y) % 2 == 0 else I1)
            cv.px(x, y, col)
    for gx, gy, gc in ((11, 4, I7), (15, 3, S_CRM), (19, 4, I8), (13, 5, GOLD), (21, 5, I6)):
        cv.px(gx, gy, gc)

    # 3. Riveted steel upper hopper bin (`x=3..28, y=6..11`) + tapered funnel (`y=12..18`)
    cv.hline(3, 28, 6, S_CRM)
    cv.hline(3, 28, 7, I6)
    cv.rect(3, 8, 23, 11, I3)
    cv.rect(24, 8, 28, 11, I1)
    cv.vline(3, 7, 11, I8)
    cv.vline(15, 8, 17, I1)  # central vertical steel stiffener rib
    cv.vline(16, 8, 17, I6)
    for rx in (5, 9, 13, 18, 22, 26):
        cv.px(rx, 9, S_CRM if rx < 23 else I6)

    for dy in range(7):
        y = 12 + dy
        xl = 4 + dy
        xr = 27 - dy
        for x in range(xl, xr + 1):
            if x == xl:
                col = I8
            elif x <= 19 - (dy // 2):
                col = I2 if dy % 2 == 0 else I3
            elif x < xr:
                col = I1
            else:
                col = I0
            cv.px(x, y, col)

    # 4. Slanted steel discharge chute & hand-lever gate (`x=11..22, y=19..26`) + coal spill pan
    cv.rect(11, 19, 20, 24, I2)
    cv.hline(11, 20, 19, I8)
    cv.vline(11, 19, 24, S_CRM)
    cv.vline(20, 19, 24, I0)
    # Red counterweight lever arm (`x=21..24, y=17..20`)
    cv.hline(21, 24, 18, R_HI0)
    cv.rect(23, 17, 24, 18, R_VIV)
    # Discharged black coal heap in iron ground pan (`x=9..22, y=25..29`)
    cv.rect(9, 27, 22, 29, I1)
    cv.hline(9, 22, 27, I6)
    for cx in range(11, 20):
        cv.px(cx, 25, I0 if cx % 2 == 0 else I2)
        cv.px(cx, 26, I1 if cx % 2 == 0 else I0)
    cv.px(14, 25, I7)
    cv.px(17, 26, GOLD)

    return cv.to_overlay_image()


def _build_c66_addon_sluice_wheel_2x2() -> Image.Image:
    """`2x2` (`32x32`) Dressed stone water-cistern spillway & timber-iron sluice wheel."""
    cv = GridCanvas(2, 2)
    _paint_cobble_apron(cv, 1, 30, 31)

    # 1. Dressed ashlar & mossy stone water-cistern spillway basin (`x=2..29, y=20..29`)
    cv.rect(2, 20, 29, 29, I6)
    cv.hline(2, 29, 20, S_WHT)
    cv.hline(2, 29, 21, S_CRM)
    cv.vline(2, 20, 29, S_CRM)
    cv.vline(29, 20, 29, I1)
    cv.hline(2, 29, 29, I0)
    # Deep teal water & white cascade foam inside basin (`x=4..27, y=22..26`)
    cv.rect(4, 22, 27, 26, T_DK)
    cv.rect(5, 23, 26, 25, B_SLT)
    for wx, wy, wc in (
        (6, 23, T_HI), (7, 23, S_WHT), (12, 24, T_HI), (16, 23, S_WHT),
        (17, 24, T_HI), (21, 23, S_CRM), (23, 25, T_HI), (9, 25, T_HI),
    ):
        cv.px(wx, wy, wc)
    # Damp green moss on cistern stone corners
    for mx, my, mc in ((3, 27, G1), (4, 28, G2), (27, 27, G0), (28, 28, G1)):
        cv.px(mx, my, mc)

    # 2. Left overhead timber/brass flume spout & crimson sluice gate handwheel (`x=2..14, y=3..19`)
    cv.rect(3, 5, 14, 8, W5)
    cv.hline(3, 14, 5, W_HI)
    cv.hline(3, 14, 8, W1)
    cv.vline(5, 9, 20, W4)
    cv.vline(6, 9, 20, W1)
    # Crimson iron sluice valve wheel (`x=3..7, y=11..15`)
    cv.rect(3, 11, 7, 15, R_MD1)
    cv.hline(4, 6, 11, R_VIV)
    cv.px(5, 13, GOLD_LT)
    # Teal waterfall jet pouring from flume onto paddle wheel (`x=12..15, y=6..23`)
    cv.rect(12, 6, 14, 23, T_HI)
    cv.vline(13, 6, 22, S_WHT)
    cv.vline(11, 8, 22, T_DK)

    # 3. 3/4 Spoked Oak & Iron Overshot Sluice Paddle Wheel (`cx=20.0, cy=15.0, r=8.2`)
    cx0, cy0 = 20.0, 15.0
    for sp_deg in range(0, 360, 45):
        rad = math.radians(sp_deg)
        for s in range(2, 15):
            d = s * 0.5
            sx = int(round(cx0 + d * math.cos(rad)))
            sy = int(round(cy0 + d * math.sin(rad)))
            cv.px(sx, sy, W_HI if sy < cy0 else W3)
        # Outer wooden bucket paddles
        px_out = int(round(cx0 + 8.3 * math.cos(rad)))
        py_out = int(round(cy0 + 8.3 * math.sin(rad)))
        cv.px(px_out, py_out, S_WHT if px_out <= 17 else W_HI)
    for y in range(6, 25):
        for x in range(11, 29):
            d = math.hypot(x - cx0, y - cy0)
            if 6.6 <= d <= 7.9:
                cv.px(x, y, W8 if (x + y) < 35 else W2)
            elif 5.6 <= d < 6.6:
                cv.px(x, y, I7 if y < 15 else I1)
            elif d <= 2.1:
                cv.px(x, y, GOLD_LT if d <= 1.0 else GOLD)

    return cv.to_overlay_image()


def _build_c66_addon_quarry_granite_2x2() -> Image.Image:
    """`2x2` (`32x32`) Stacked split-and-dressed quarry granite blocks with lifting tongs."""
    cv = GridCanvas(2, 2)
    _paint_cobble_apron(cv, 1, 30, 31)

    def draw_granite_block(x0: int, y0: int, x1: int, y1: int, top_h: int) -> None:
        # 3/4 top sunlit bevel plane (`y0 .. y0+top_h`)
        cv.rect(x0, y0, x1, y0 + top_h, S_CRM)
        cv.hline(x0, x1 - 1, y0, S_WHT)
        # Front dressed granite face (`x0 .. x1-3, y0+top_h+1 .. y1`)
        cv.rect(x0, y0 + top_h + 1, x1 - 3, y1, I9)
        cv.vline(x0, y0, y1, S_WHT)
        # Shaded 3/4 east side thickness (`x1-2 .. x1`)
        cv.rect(x1 - 2, y0 + 1, x1, y1, I5)
        cv.vline(x1, y0 + 1, y1, I1)
        cv.hline(x0, x1, y1, I0)
        # Quarryman's feather-and-wedge drill marks along split seam
        for wx in range(x0 + 2, x1 - 3, 3):
            cv.px(wx, y0 + top_h + 1, I2)
            cv.px(wx, y0 + top_h + 2, I6)
        # Subtle granite speckle
        for gy in range(y0 + top_h + 3, y1, 2):
            for gx in range(x0 + 2, x1 - 3, 4):
                cv.px(gx, gy, I7 if (gx + gy) % 2 == 0 else S_WHT)

    # 1. Bottom-left heavy ashlar granite base block (`x=2..16, y=16..29`)
    draw_granite_block(2, 16, 16, 29, 3)
    # 2. Bottom-right medium granite block (`x=17..29, y=18..29`)
    draw_granite_block(17, 18, 29, 29, 3)
    # 3. Upper stacked dressed granite block (`x=5..19, y=7..16`)
    draw_granite_block(5, 7, 19, 16, 3)

    # 4. Forged-iron scissor lifting tongs & hoist chain gripping top block (`x=9..15, y=1..9`)
    cv.vline(12, 1, 4, I8)
    cv.vline(13, 1, 4, I1)
    cv.rect(11, 4, 14, 5, GOLD)
    for i in range(4):
        cv.px(11 - i, 5 + i, I7)
        cv.px(14 + i, 5 + i, I2)
    cv.vline(8, 8, 11, I1)
    cv.vline(17, 8, 11, I0)

    # 5. Leaning steel quarry sledgehammer & iron splitting wedges (`x=23..28, y=11..18`)
    for i in range(7):
        cv.px(25 + (i // 3), 12 + i, W_HI)
    cv.rect(23, 11, 27, 13, I2)
    cv.hline(23, 27, 11, S_CRM)

    return cv.to_overlay_image()


def _build_c66_chimney_boiler_vent_2x2() -> Image.Image:
    """`2x2` (`32x32`) Glowing patinated-copper steam boiler vent hood & pressure gauge."""
    cv = GridCanvas(2, 2)

    # 1. Bolted cast-iron rooftop boiler collar (`x=3..28, y=26..30`)
    cv.hline(4, 28, 30, I0)
    cv.rect(3, 26, 28, 29, I2)
    cv.hline(3, 28, 26, I8)
    cv.hline(3, 28, 29, I0)
    for rx in range(5, 27, 4):
        cv.px(rx, 27, S_CRM)

    # 2. Cylindrical riveted copper & verdigris boiler exhaust drum (`x=5..24, y=11..26`)
    for y in range(11, 26):
        is_strap = y in (14, 23)
        for x in range(5, 25):
            if is_strap:
                col = GOLD_LT if x <= 9 else (GOLD if x <= 16 else W3)
            elif x <= 6:
                col = GOLD_LT
            elif x <= 10:
                col = W_COP
            elif x <= 16:
                col = W8 if (x + y) % 4 != 0 else T_HI
            elif x <= 21:
                col = W4 if y % 2 == 0 else T_DK
            else:
                col = W1
            cv.px(x, y, col)

    # 3. Round white-dial brass steam pressure gauge (`x=7..12, y=16..21`)
    cv.rect(7, 16, 12, 21, GOLD)
    cv.rect(8, 17, 11, 20, S_WHT)
    cv.px(9, 18, R_VIV)  # red pressure needle!
    cv.px(10, 17, R_VIV)
    cv.px(12, 21, W1)

    # 4. Glowing amber firebox inspection louvers (`x=14..21, y=16..21`)
    cv.rect(14, 16, 21, 21, R_DK1)
    for ly in (17, 19, 21):
        cv.hline(15, 20, ly, GOLD if ly == 19 else W_AMB)
    cv.px(17, 18, S_WHT)

    # 5. Side twin brass steam-whistle pipes (`x=25..28, y=12..24`)
    cv.vline(25, 13, 24, GOLD_LT)
    cv.vline(26, 13, 24, W6)
    cv.vline(28, 16, 24, GOLD)
    cv.hline(25, 26, 12, S_WHT)
    cv.px(28, 15, S_WHT)

    # 6. Flared patinated-copper conical hood (`x=3..26, y=5..10`) + warm steam wisps (`y=1..4`)
    cv.hline(3, 26, 10, I0)
    cv.hline(3, 26, 9, T_HI)
    cv.hline(4, 25, 8, T_DK)
    cv.hline(6, 23, 7, W_COP)
    cv.hline(8, 21, 6, GOLD)
    cv.hline(10, 19, 5, GOLD_LT)
    # Glowing throat & crisp steam puffs (`y=1..4`)
    cv.hline(12, 17, 4, S_CRM)
    cv.hline(13, 16, 3, S_WHT)
    cv.px(11, 2, S_CRM)
    cv.px(12, 2, S_WHT)
    cv.px(16, 2, S_WHT)
    cv.px(17, 1, S_CRM)
    cv.px(26, 10, S_WHT)  # whistle steam puff!

    return cv.to_overlay_image()


def author_c66_parts() -> list[Path]:
    """Generate and strictly verify all 6 `c66_*` mining & industrial signature parts."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    specs: list[tuple[str, Image.Image]] = [
        ("c66_crown_headframe_pulley_3x3.png", _build_c66_crown_headframe_pulley_3x3()),
        ("c66_chimney_blast_twinstack_2x2.png", _build_c66_chimney_blast_twinstack_2x2()),
        ("c66_addon_coal_hopper_2x2.png", _build_c66_addon_coal_hopper_2x2()),
        ("c66_addon_sluice_wheel_2x2.png", _build_c66_addon_sluice_wheel_2x2()),
        ("c66_addon_quarry_granite_2x2.png", _build_c66_addon_quarry_granite_2x2()),
        ("c66_chimney_boiler_vent_2x2.png", _build_c66_chimney_boiler_vent_2x2()),
    ]
    return [save_verified_part(im, PARTS_DIR / fname, check_dark0=True) for fname, im in specs]


# =============================================================================
# PART B — SHARED MODULAR STAMP HELPERS (SD1~SD5 ZERO-DEFECT GEOMETRY)
# =============================================================================


def _flat_parapet_deck(
    x0: int,
    y0: int,
    w: int,
    h: int,
    slab_variants: tuple[str, ...],
    *,
    west_parapet: bool = True,
    east_parapet: bool = True,
    coping: str = "stone",
) -> list[dict[str, Any]]:
    """Stamp a `w x h` (`h >= 3` -> >=16px 3/4 roof deck!) stone/marble/brick/terracotta parapet flat roof."""
    assert w >= 3 and h >= 3, f"Flat roof must be >=3x3 for >=16px deck visibility (got {w}x{h})"
    x1 = x0 + w - 1
    y1 = y0 + h - 1
    n_var = len(slab_variants)
    if coping == "marble":
        n_mid, s_mid = "c19_parapet_marble_n", "c19_parapet_marble_s"
    elif coping == "brick":
        n_mid, s_mid = "c25_brick_parapet_n", "c25_brick_parapet_s"
    elif coping == "terracotta":
        n_mid, s_mid = "c13_parapet_terracotta_n", "c13_parapet_terracotta_s"
    else:
        n_mid, s_mid = "rd_parapet_north_m_1x1", "rd_parapet_south_m_1x1"

    stamps: list[dict[str, Any]] = [
        {"part": "rd_parapet_north_nw_1x1" if west_parapet else n_mid, "x": x0, "y": y0},
        *[{"part": n_mid, "x": cx, "y": y0} for cx in range(x0 + 1, x1)],
        {"part": "rd_parapet_north_ne_1x1" if east_parapet else n_mid, "x": x1, "y": y0},
        *[
            {"part": slab_variants[(cx * 3 + cy) % n_var], "x": cx, "y": cy}
            for cy in range(y0 + 1, y1 + 1)
            for cx in range(x0, x1 + 1)
        ],
    ]
    for cy in range(y0 + 1, y1):
        if west_parapet:
            stamps.append({"part": "rd_parapet_west_1x1", "x": x0, "y": cy})
        if east_parapet:
            stamps.append({"part": "rd_parapet_east_1x1", "x": x1, "y": cy})
    stamps.append({"part": "rd_parapet_south_sw_1x1" if west_parapet else s_mid, "x": x0, "y": y1})
    for cx in range(x0 + 1, x1):
        stamps.append({"part": s_mid, "x": cx, "y": y1})
    stamps.append({"part": "rd_parapet_south_se_1x1" if east_parapet else s_mid, "x": x1, "y": y1})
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


def _log_eave_span(x0: int, y: int, w: int) -> list[dict[str, Any]]:
    return [{"part": "c22_turf_eave_log_m", "x": cx, "y": y} for cx in range(x0, x0 + w)]


def _apron_strip(x0: int, y0: int, w: int, h: int, tiles: tuple[str, ...]) -> list[dict[str, Any]]:
    n = len(tiles)
    return [
        {"part": tiles[(cx + cy) % n], "x": cx, "y": cy}
        for cy in range(y0, y0 + h)
        for cx in range(x0, x0 + w)
    ]


def _door_arch_iron(x: int, y: int) -> dict[str, Any]:
    return {
        "x": x,
        "y": y,
        "w": 2,
        "h": 2,
        "cavity": "cavity_arch_2x2",
        "doorClosed": "door_arch_iron_f0",
        "doorStrip": "door_arch_iron_strip",
    }


def _door_double_oak(x: int, y: int) -> dict[str, Any]:
    return {
        "x": x,
        "y": y,
        "w": 2,
        "h": 2,
        "cavity": "cavity_double_2x2",
        "doorClosed": "door_tavern_double_f0",
        "doorStrip": "door_tavern_double_strip",
    }


def _door_single_oak(x: int, y: int) -> dict[str, Any]:
    return {
        "x": x,
        "y": y,
        "w": 1,
        "h": 2,
        "cavity": "cavity_single_1x2",
        "doorClosed": "door_oak_single_f0",
        "doorStrip": "door_oak_single_strip",
    }


# =============================================================================
# PART C — ASSEMBLE EXACTLY 20 DISTINCT MINING & INDUSTRIAL BUILDINGS
# =============================================================================


def build_20_mines_industry_buildings() -> list[dict[str, Any]]:
    iron_tiles = ("c16_slab_foundry_iron_a", "c11_slab_slate_b")
    slate_tiles = ("c11_slab_slate_a", "c11_slab_slate_b")
    stone_tiles = ("c11_slab_stone_a", "c11_slab_stone_b")
    granite_tiles = ("c21_slab_fort_stone_a", "c21_slab_fort_stone_b")
    basalt_tiles = ("c21_slab_basalt_flat_a", "c32_slab_mossy_basalt_a", "c21_slab_basalt_flat_b")
    copper_tiles = ("c12_roof_copper_flat_a", "c12_roof_copper_flat_b")
    timber_tiles = ("c12_roof_timber_flat_a", "c12_roof_timber_flat_b")
    flemish_tiles = ("c23_slab_flemish_brick_a", "c23_slab_flemish_brick_b")
    whitewash_tiles = ("c18_slab_whitewash_a", "c18_slab_whitewash_b")
    turf_tiles = ("c22_slab_turf_green_a", "c22_slab_turf_green_b")
    marble_tiles = ("c17_slab_marble_a", "c17_slab_marble_b")
    courtyard_tiles = ("tc2_courtyard_floor_mA", "tc2_courtyard_floor_mB")

    buildings: list[dict[str, Any]] = []

    # -------------------------------------------------------------------------
    # 01. Timbered Iron-Mine Shaft Headframe (`11x9`, large, featured GIF)
    #     Left-Forward 6w 2F Weathered-Timber Winding House (`x=0..5`, baseline `y=8`)
    #     + Right-Recessed 5w Granite Shaft Collar Platform (`x=6..10`, baseline `y=7`, -1 north)
    #     crowned with `c66_crown_headframe_pulley_3x3` + `c32_mine_tunnel_frame_2x2` + ore cart!
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c66_iron_mine_headframe",
        "name": "목조 수직갱 권양탑 철광소",
        "enName": "Timbered Iron-Mine Shaft Headframe",
        "description": "대형 도르래 바퀴가 도는 참나무 A자형 권양탑과 버팀목 갱문·철광석 광차가 놓인 우측 암반 수직갱 플랫폼 옆으로, 2층 목조 권양기 기관실이 앞으로 돌출한 철광산 본소.",
        "cat": "town",
        "interior": ["workshop", "storeroom"],
        "tags": [
            *COMMON_TAGS,
            "철광산", "권양탑", "수직갱", "갱도입구", "광차", "채굴소",
            "iron-mine", "headframe", "mine-shaft", "pulley-tower", "pithead",
        ],
        "width": 11,
        "height": 9,
        "stamps": [
            {"part": "wt_wall_cobble1f_mA", "x": 5, "y": 5},
            {"part": "wt_wall_cobble1f_mA", "x": 5, "y": 6},
            # Right-Recessed 5w Granite Shaft Headframe Wing (`x=6..10`, baseline `y=7`, 1 tile north)
            *_flat_parapet_deck(5, 2, 6, 3, granite_tiles, west_parapet=False, east_parapet=True),
            {"part": "c66_crown_headframe_pulley_3x3", "x": 7, "y": 0},
            *_slate_eave_span(5, 5, 6, right_cap=True),
            {
                "macro": "wall_span", "x": 5, "y": 6, "w": 6,
                "left": "cf_wall_granite_pmA", "mids": ["cf_wall_granite_pmB", "cf_wall_granite_pmA"], "right": "cf_wall_granite_pr",
            },
            {"part": "lf_ao_wing_seam_1x3", "x": 6, "y": 3},
            {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 6},
            {"part": "c32_mine_tunnel_frame_2x2", "x": 7, "y": 6},
            {"part": "addon_lantern_lit", "x": 9, "y": 6},
            *_apron_strip(6, 8, 5, 1, granite_tiles),
            {"part": "c32_addon_ore_cart_2x1", "x": 6, "y": 8},
            {"part": "c04_addon_lumber_logs_2x1", "x": 9, "y": 8},
            # Left-Forward 6w 2F Weathered-Timber Winding House (`x=0..5`, baseline `y=8`)
            {"part": "wt_chimney_stone_2x2", "x": 1, "y": 0},
            {
                "macro": "ridge_span", "x": 0, "y": 1, "w": 6,
                "left": "wt_roof_l", "mids": ["wt_roof_mA", "wt_roof_mB"], "right": "wt_roof_r",
            },
            {
                "macro": "wall_span", "x": 0, "y": 4, "w": 6,
                "left": "wt_wall_clap2f_l", "mids": ["wt_wall_clap2f_mA", "wt_wall_clap2f_mB"], "right": "wt_wall_clap2f_r",
            },
            {"part": "wt_win_timber_lit_2w", "x": 1, "y": 4},
            {"part": "c38_win_hayloft_hoist_2x2", "x": 3, "y": 4},
            {
                "macro": "band_span", "x": 0, "y": 6, "w": 6,
                "left": "wt_band_l", "mids": ["wt_band_m"], "right": "wt_band_r",
            },
            {
                "macro": "wall_span", "x": 0, "y": 7, "w": 6,
                "left": "wt_wall_cobble1f_l", "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"], "right": "wt_wall_cobble1f_r",
            },
            {"part": "c28_sign_pickaxe_1x1", "x": 0, "y": 7},
            {"part": "wt_win_porthole_1w", "x": 1, "y": 7},
            {"part": "cavity_double_2x2", "x": 2, "y": 7},
            {"part": "addon_lantern_lit", "x": 4, "y": 7},
        ],
        "doorEvents": [_door_double_oak(2, 7)],
    })

    # -------------------------------------------------------------------------
    # 02. Ore-Cart Weighing & Assay Shed (`10x8`, large)
    #     Left-Recessed 4w Covered Timber Weighbridge Veranda (`x=0..3`, baseline `y=6`, -1 north)
    #     + Right-Forward 6w Brick-Guild & Slate Flat-Roof Assay Office (`x=4..9`, baseline `y=7`)
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c66_ore_weighing_assay_shed",
        "name": "광차 계량·시금 감정소",
        "enName": "Ore-Cart Weighing & Assay Shed",
        "description": "채굴된 광석의 순도를 녹여 시험하는 도가니 굴뚝과 저울 간판을 갖춘 우측 벽돌·점판암 시금소 옆에, 지붕 덮인 광차 계량대 베란다가 1칸 물러선 선광 감정소.",
        "cat": "town",
        "interior": ["workshop", "warehouse"],
        "tags": [
            *COMMON_TAGS,
            "계량소", "시금소", "광석감정", "선광장", "저울", "광차계량",
            "assay-office", "weighbridge", "ore-weighing", "bullion-scale", "mineral-lab",
        ],
        "width": 10,
        "height": 8,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 4, "y": 5},
            # Left-Recessed 4w Covered Weighbridge Veranda (`x=0..3`, baseline `y=6`, 1 tile north)
            {
                "macro": "band_span", "x": 0, "y": 4, "w": 5,
                "left": "lf_wall_frieze_l", "mids": ["lf_wall_frieze_mA", "lf_wall_frieze_mB"], "right": "lf_wall_frieze_mA",
            },
            {
                "macro": "wall_span", "x": 0, "y": 5, "w": 5,
                "left": "wt_wall_cobble1f_l", "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"], "right": "wt_wall_cobble1f_mA",
            },
            {"part": "lf_veranda_roof_l", "x": 0, "y": 3},
            {"part": "lf_veranda_roof_mA", "x": 1, "y": 3},
            {"part": "lf_veranda_roof_mB", "x": 2, "y": 3},
            {"part": "lf_veranda_roof_r", "x": 3, "y": 3},
            {"part": "lf_veranda_post_l", "x": 0, "y": 4},
            {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 4},
            {"part": "wt_win_timber_lit_2w", "x": 1, "y": 5},
            *_apron_strip(0, 7, 4, 1, stone_tiles),
            {"part": "c32_addon_ore_cart_2x1", "x": 0, "y": 7},
            {"part": "c28_addon_ore_crates_2x1", "x": 2, "y": 7},
            # Right-Forward 6w Brick & Slate Flat-Roof Assay Shed (`x=4..9`, baseline `y=7`)
            *_flat_parapet_deck(4, 1, 6, 4, slate_tiles, coping="brick"),
            {"part": "cg_chimney_alchemist_flue", "x": 7, "y": 0},
            {"part": "c11_roof_skylight_2x1", "x": 5, "y": 2},
            {
                "macro": "band_span", "x": 4, "y": 5, "w": 6,
                "left": "bg_band_l", "mids": ["bg_band_m"], "right": "bg_band_r",
            },
            {
                "macro": "wall_span", "x": 4, "y": 6, "w": 6,
                "left": "bg_wall_slate1f_l", "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"], "right": "bg_wall_slate1f_r",
            },
            {"part": "c23_sign_toll_scale_1x1", "x": 4, "y": 6},
            {"part": "cavity_single_1x2", "x": 5, "y": 6},
            {"part": "bg_win_arch_lit_2w", "x": 6, "y": 6},
            {"part": "c16_sign_mint_ingot_1x1", "x": 8, "y": 6},
            {"part": "addon_lantern_lit", "x": 9, "y": 6},
        ],
        "doorEvents": [_door_single_oak(5, 6)],
    })

    # -------------------------------------------------------------------------
    # 03. Twin-Stack Brick Blast Foundry (`12x9`, large)
    #     Left-Forward 7w 2F Flemish-Brick Blast Furnace Hall (`x=0..6`, baseline `y=8`)
    #     crowned with `c66_chimney_blast_twinstack_2x2`
    #     + Right-Recessed 5w Coal-Hopper & Anvil Casting Wing (`x=7..11`, baseline `y=7`, -1 north)
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c66_twinstack_blast_foundry",
        "name": "쌍굴뚝 벽돌 용광로 주물소",
        "enName": "Twin-Stack Brick Blast Foundry",
        "description": "불꽃이 이글거리는 쌍둥이 벽돌 고로 굴뚝과 화덕 아케이드를 갖춘 2층 주물 본동 옆으로, 철제 석탄 투입 호퍼와 야외 단조 모루가 설치된 우측 주조 별채가 맞물린 중공업 주물소.",
        "cat": "town",
        "interior": ["smithy", "workshop"],
        "tags": [
            *COMMON_TAGS,
            "용광로", "고로", "쌍굴뚝", "주물공장", "선철", "단조", "제철",
            "blast-furnace", "twin-stack", "brick-foundry", "ironworks", "smelter",
        ],
        "width": 12,
        "height": 9,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 6, "y": 5},
            {"part": "bg_wall_slate1f_mA", "x": 6, "y": 6},
            # Right-Recessed 5w Coal-Hopper & Casting Wing (`x=7..11`, baseline `y=7`, 1 tile north)
            *_flat_parapet_deck(6, 2, 6, 3, iron_tiles, west_parapet=False, east_parapet=True, coping="brick"),
            {"part": "c16_roof_gear_vent_2x2", "x": 8, "y": 1},
            {
                "macro": "band_span", "x": 6, "y": 5, "w": 6,
                "left": "bg_band_m", "mids": ["bg_band_m"], "right": "bg_band_r",
            },
            {
                "macro": "wall_span", "x": 6, "y": 6, "w": 6,
                "left": "bg_wall_slate1f_mA", "mids": ["bg_wall_slate1f_mB", "bg_wall_slate1f_mA"], "right": "bg_wall_slate1f_r",
            },
            {"part": "lf_ao_wing_seam_1x3", "x": 7, "y": 3},
            {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 6},
            {"part": "c66_addon_coal_hopper_2x2", "x": 7, "y": 6},
            {"part": "c04_addon_anvil_forge_2x2", "x": 10, "y": 6},
            # Left-Forward 7w 2F Brick-Guild Blast Furnace Hall (`x=0..6`, baseline `y=8`)
            *_flat_parapet_deck(0, 1, 7, 3, iron_tiles, coping="brick"),
            {"part": "c66_chimney_blast_twinstack_2x2", "x": 1, "y": 0},
            {"part": "c11_roof_skylight_2x1", "x": 4, "y": 2},
            {
                "macro": "wall_span", "x": 0, "y": 4, "w": 7,
                "left": "bg_wall_brick2f_l", "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"], "right": "bg_wall_brick2f_r",
            },
            {"part": "bg_win_arch_lit_2w", "x": 1, "y": 4},
            {"part": "bg_win_arch_lit_2w", "x": 4, "y": 4},
            {
                "macro": "band_span", "x": 0, "y": 6, "w": 7,
                "left": "bg_band_l", "mids": ["bg_band_m"], "right": "bg_band_r",
            },
            {
                "macro": "wall_span", "x": 0, "y": 7, "w": 7,
                "left": "bg_wall_slate1f_l", "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"], "right": "bg_wall_slate1f_r",
            },
            {"part": "tc_arcade_forge_bay", "x": 0, "y": 7},
            {"part": "cavity_arch_2x2", "x": 4, "y": 7},
            {"part": "c04_sign_smithy_1x1", "x": 6, "y": 7},
        ],
        "doorEvents": [_door_arch_iron(4, 7)],
    })

    # -------------------------------------------------------------------------
    # 04. Municipal Stone Waterworks & Cistern (`12x9`, large)
    #     Left-Recessed 5w Copper-Deck Cistern & Sluice Wing (`x=0..4`, baseline `y=7`, -1 north)
    #     with `c32_roof_water_wheel_pump_2x2` & `c66_addon_sluice_wheel_2x2`
    #     + Right-Forward 7w 2F Dressed-Ashlar Limestone Waterworks Hall (`x=5..11`, baseline `y=8`)
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c66_municipal_stone_waterworks",
        "name": "시립 석조 정수장·저수조",
        "enName": "Municipal Stone Waterworks & Cistern",
        "description": "청록 동판 채광 클레어스토리와 다듬돌 아치 창을 갖춘 2층 시립 정수 본관 옆으로, 옥상 저수 탱크와 물줄기가 쏟아지는 석조 수차 배수조가 1칸 뒤로 연결된 상수도 시설.",
        "cat": "town",
        "interior": ["workshop", "storeroom"],
        "tags": [
            *COMMON_TAGS,
            "정수장", "상수도", "저수조", "수차", "배수펌프", "시립급수장",
            "waterworks", "cistern", "sluice-wheel", "municipal-pump", "aqueduct",
        ],
        "width": 12,
        "height": 9,
        "stamps": [
            {"part": "cf_wall_granite_pl", "x": 0, "y": 5},
            {"part": "sl_wall_ashlar_mA", "x": 5, "y": 4},
            {"part": "sl_wall_plinth_m", "x": 5, "y": 7},
            # Left-Recessed 5w Cistern & Sluice Wheel Wing (`x=0..4`, baseline `y=7`, 1 tile north)
            *_flat_parapet_deck(0, 2, 6, 3, copper_tiles, west_parapet=True, east_parapet=False),
            {"part": "c32_roof_water_wheel_pump_2x2", "x": 1, "y": 1},
            {
                "macro": "band_span", "x": 0, "y": 5, "w": 6,
                "left": "sl_band_cornice_l", "mids": ["sl_band_cornice_m"], "right": "sl_band_cornice_m",
            },
            {
                "macro": "wall_span", "x": 0, "y": 6, "w": 6,
                "left": "cf_wall_granite_pl", "mids": ["cf_wall_granite_pmA", "cf_wall_granite_pmB"], "right": "cf_wall_granite_pmA",
            },
            {"part": "c12_ao_seam_left_1x3", "x": 4, "y": 5},
            {"part": "c32_sewer_grate_arch_2x2", "x": 0, "y": 6},
            {"part": "c66_addon_sluice_wheel_2x2", "x": 2, "y": 6},
            *_apron_strip(0, 8, 5, 1, basalt_tiles),
            # Right-Forward 7w 2F Dressed-Ashlar Limestone Pump Hall (`x=5..11`, baseline `y=8`)
            {
                "macro": "ridge_span", "x": 5, "y": 1, "w": 7,
                "left": "sl_roof_hip_l", "mids": ["sl_roof_hip_mA", "sl_roof_hip_mB"], "right": "sl_roof_hip_r",
            },
            {"part": "c50_crown_copper_clerestory_4x2", "x": 7, "y": 0},
            {
                "macro": "wall_span", "x": 5, "y": 4, "w": 7,
                "left": "sl_wall_ashlar_l", "mids": ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"], "right": "sl_wall_ashlar_r",
            },
            {"part": "sl_win_ashlar_lit_2w", "x": 6, "y": 4},
            {"part": "sl_win_ashlar_lit_2w", "x": 9, "y": 4},
            {
                "macro": "band_span", "x": 5, "y": 6, "w": 7,
                "left": "sl_band_cornice_l", "mids": ["sl_band_cornice_m"], "right": "sl_band_cornice_r",
            },
            {
                "macro": "wall_span", "x": 5, "y": 7, "w": 7,
                "left": "sl_wall_plinth_l", "mids": ["sl_wall_plinth_m"], "right": "sl_wall_plinth_r",
            },
            {"part": "c15_sign_bath_wave_1x1", "x": 5, "y": 7},
            {"part": "cavity_arch_2x2", "x": 6, "y": 7},
            {"part": "addon_lantern_lit", "x": 8, "y": 7},
            {"part": "sl_win_ashlar_day_2w", "x": 9, "y": 7},
        ],
        "doorEvents": [_door_arch_iron(6, 7)],
    })

    # -------------------------------------------------------------------------
    # 05. Quarry Granite-Cutting Hoist Yard (`12x8`, large)
    #     Left-Forward 7w Granite Flat-Parapet Stone-Sawing Hall (`x=0..6`, baseline `y=7`)
    #     + Right-Recessed 5w Timber-Deck Block Dressing Yard (`x=7..11`, baseline `y=6`, -1 north)
    #     featuring `c66_addon_quarry_granite_2x2` & rooftop crane!
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c66_quarry_granite_hoist_yard",
        "name": "채석장 화강암 절단·인양장",
        "enName": "Quarry Granite-Cutting Hoist Yard",
        "description": "중량 석재 인양 크레인과 채광 톱니창이 설치된 화강암 절단 본동 옆으로, 쐐기로 쪼갠 대형 화강암 원석 블록과 인양 집게가 쌓인 야적 별채가 이어진 채석 작업장.",
        "cat": "town",
        "interior": ["workshop", "warehouse"],
        "tags": [
            *COMMON_TAGS,
            "화강암", "석재절단", "인양장", "석공소", "원석야적장", "크레인",
            "granite-quarry", "stone-cutting", "hoist-yard", "ashlar-blocks", "stonemason",
        ],
        "width": 12,
        "height": 8,
        "stamps": [
            # Right-Recessed 5w Timber-Deck Block Dressing Wing (`x=7..11`, baseline `y=6`, 1 tile north)
            *_flat_parapet_deck(6, 1, 6, 3, timber_tiles, west_parapet=False, east_parapet=True),
            *_log_eave_span(6, 4, 6),
            {
                "macro": "wall_span", "x": 6, "y": 5, "w": 6,
                "left": "cf_wall_granite_pmA", "mids": ["cf_wall_granite_pmB", "cf_wall_granite_pmA"], "right": "cf_wall_granite_pr",
            },
            {"part": "lf_ao_wing_seam_1x3", "x": 7, "y": 2},
            {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 5},
            {"part": "tc_win_shutter_louver_2w", "x": 9, "y": 5},
            *_apron_strip(7, 7, 5, 1, granite_tiles),
            {"part": "c66_addon_quarry_granite_2x2", "x": 7, "y": 6},
            {"part": "c04_addon_stone_blocks_2x1", "x": 9, "y": 7},
            # Left-Forward 7w Granite Flat-Parapet Cutting Hall (`x=0..6`, baseline `y=7`)
            *_flat_parapet_deck(0, 1, 7, 4, granite_tiles),
            {"part": "c12_roof_cargo_hoist_2x2", "x": 1, "y": 1},
            {"part": "c16_roof_sawtooth_2x1", "x": 4, "y": 2},
            *_slate_eave_span(0, 5, 7, right_cap=True),
            {
                "macro": "wall_span", "x": 0, "y": 6, "w": 7,
                "left": "cf_wall_granite_pl", "mids": ["cf_wall_granite_pmA", "cf_wall_granite_pmB"], "right": "cf_wall_granite_pr",
            },
            {"part": "c28_sign_pickaxe_1x1", "x": 0, "y": 6},
            {"part": "cf_win_granite_2w", "x": 1, "y": 6},
            {"part": "cavity_double_2x2", "x": 4, "y": 6},
            {"part": "addon_lantern_lit", "x": 6, "y": 6},
        ],
        "doorEvents": [_door_double_oak(4, 6)],
    })

    # -------------------------------------------------------------------------
    # 06. Brick & Roof-Tile Beehive Kiln (`11x9`, large)
    #     Left-Forward 6w Crimson-Brick Beehive Dome Kiln Battery (`x=0..5`, baseline `y=8`)
    #     crowned with `c26_roof_terracotta_dome_3x2` + `c66_chimney_blast_twinstack_2x2`
    #     + Right-Recessed 5w Terracotta-Hip Clay Molding Shed (`x=6..10`, baseline `y=7`, -1 north)
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c66_beehive_brick_tile_kiln",
        "name": "벽돌·기와 벌집가마 도요지",
        "enName": "Brick & Roof-Tile Beehive Kiln",
        "description": "둥근 테라코타 벌집형 소성 돔과 쌍굴뚝, 붉게 달아오른 가마 화구가 자리한 좌측 벽돌 가마 본체 옆으로 점토 성형 및 장작 건조 별채가 맞물린 기와·벽돌 도요지.",
        "cat": "town",
        "interior": ["pottery", "workshop"],
        "tags": [
            *COMMON_TAGS,
            "벽돌가마", "기와가마", "벌집가마", "도요지", "테라코타", "소성로",
            "beehive-kiln", "brickworks", "tile-kiln", "terracotta-kiln", "pottery",
        ],
        "width": 11,
        "height": 9,
        "stamps": [
            {"part": "tc2_wall_brick1f_mA", "x": 5, "y": 5},
            {"part": "tc2_wall_brick1f_mA", "x": 5, "y": 6},
            # Right-Recessed 5w Terracotta-Hip Clay Molding Shed (`x=6..10`, baseline `y=7`, 1 tile north)
            {
                "macro": "ridge_span", "x": 5, "y": 2, "w": 6,
                "left": "tc_roof_hip_l", "mids": ["tc_roof_hip_mA", "tc_roof_hip_mB"], "right": "tc_roof_hip_r",
            },
            {
                "macro": "band_span", "x": 5, "y": 5, "w": 6,
                "left": "tc2_frieze_brick_mA", "mids": ["tc2_frieze_brick_mB", "tc2_frieze_brick_mA"], "right": "tc2_frieze_brick_r",
            },
            {
                "macro": "wall_span", "x": 5, "y": 6, "w": 6,
                "left": "tc2_wall_brick1f_mA", "mids": ["tc2_wall_brick1f_mB", "tc2_wall_brick1f_mA"], "right": "tc2_wall_brick1f_r",
            },
            {"part": "lf_ao_wing_seam_1x3", "x": 6, "y": 3},
            {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 6},
            {"part": "c04_addon_pottery_kiln_2x2", "x": 6, "y": 6},
            {"part": "tc_win_casement_lit_2w", "x": 8, "y": 6},
            *_apron_strip(6, 8, 5, 1, stone_tiles),
            {"part": "c01_addon_firewood_2x1", "x": 8, "y": 8},
            # Left-Forward 6w Crimson-Brick Beehive Kiln House (`x=0..5`, baseline `y=8`)
            *_flat_parapet_deck(0, 2, 6, 3, flemish_tiles, coping="terracotta"),
            {"part": "c26_roof_terracotta_dome_3x2", "x": 1, "y": 1},
            {"part": "c66_chimney_blast_twinstack_2x2", "x": 4, "y": 1},
            {
                "macro": "wall_span", "x": 0, "y": 5, "w": 6,
                "left": "cf_wall_crimson_l", "mids": ["cf_wall_crimson_mA", "cf_wall_crimson_mB"], "right": "cf_wall_crimson_r",
            },
            {"part": "c47_win_glass_furnace_2w", "x": 1, "y": 5},
            {"part": "tw_win_arrow_slit_1w", "x": 4, "y": 5},
            {
                "macro": "wall_span", "x": 0, "y": 7, "w": 6,
                "left": "cf_wall_crimson_pl", "mids": ["cf_wall_crimson_pmA", "cf_wall_crimson_pmB"], "right": "cf_wall_crimson_pr",
            },
            {"part": "addon_lantern_lit", "x": 0, "y": 7},
            {"part": "cavity_arch_2x2", "x": 2, "y": 7},
            {"part": "c26_addon_amphora_citrus_2x1", "x": 4, "y": 7},
        ],
        "doorEvents": [_door_arch_iron(2, 7)],
    })

    # -------------------------------------------------------------------------
    # 07. Industrial Glassworks Furnace Hall (`12x9`, large)
    #     Symmetrical T-Plan Clerestory Furnace Hall:
    #     Rear 12w Brick & Slate Annealing Wing (`x=0..11`, baseline `y=7`, -1 north)
    #     + Center-Forward 6w High Slate-Gable Melting Nave (`x=3..8`, baseline `y=8`)
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c66_industrial_glassworks_hall",
        "name": "산업용 유리 용해로 제유소",
        "enName": "Industrial Glassworks Furnace Hall",
        "description": "대형 슬레이트 앞박공과 백열 유리 도가니 화구가 정면으로 돌출하고, 좌우 서냉(徐冷) 벽돌 익랑 위로 쌍굴뚝과 통풍 카울이 대칭을 이루는 산업용 판유리·병유리 제유소.",
        "cat": "town",
        "interior": ["workshop", "pottery"],
        "tags": [
            *COMMON_TAGS,
            "유리공장", "제유소", "유리용해로", "도가니", "서냉로", "유리세공",
            "glassworks", "glass-furnace", "glory-hole", "annealing-hall", "crucible",
        ],
        "width": 12,
        "height": 9,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 3, "y": 6},
            {"part": "bg_wall_slate1f_mB", "x": 8, "y": 6},
            # Rear 12w Brick & Slate Annealing Wings (`x=0..11`, baseline `y=7`, 1 tile north)
            *_flat_parapet_deck(0, 2, 12, 3, slate_tiles, coping="brick"),
            {"part": "c04_chimney_smokestack_2x2", "x": 1, "y": 1},
            {"part": "c47_chimney_press_cowl_1x2", "x": 10, "y": 1},
            {
                "macro": "band_span", "x": 0, "y": 5, "w": 12,
                "left": "bg_band_l", "mids": ["bg_band_m"], "right": "bg_band_r",
            },
            {
                "macro": "wall_span", "x": 0, "y": 6, "w": 12,
                "left": "bg_wall_brick2f_l", "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"], "right": "bg_wall_brick2f_r",
            },
            {"part": "bg_win_arch_lit_2w", "x": 0, "y": 6},
            {"part": "bg_win_arch_lit_2w", "x": 10, "y": 6},
            {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 5},
            {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 6},
            *_apron_strip(0, 8, 3, 1, stone_tiles),
            *_apron_strip(9, 8, 3, 1, stone_tiles),
            {"part": "c02_addon_goods_crates_2x1", "x": 0, "y": 8},
            {"part": "c28_addon_ore_crates_2x1", "x": 9, "y": 8},
            # Center-Forward Projecting 6w High Slate-Gable Melting Nave (`x=3..8`, baseline `y=8`)
            {"part": "nr_gable_cap_slate_6w", "x": 3, "y": 1},
            {"part": "nr_gable_front_slate_6w", "x": 3, "y": 3},
            {
                "macro": "band_span", "x": 3, "y": 6, "w": 6,
                "left": "bg_band_l", "mids": ["bg_band_m"], "right": "bg_band_r",
            },
            {
                "macro": "wall_span", "x": 3, "y": 7, "w": 6,
                "left": "bg_wall_slate1f_l", "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"], "right": "bg_wall_slate1f_r",
            },
            {"part": "c47_win_glass_furnace_2w", "x": 3, "y": 7},
            {"part": "cavity_double_2x2", "x": 5, "y": 7},
            {"part": "c05_sign_potion_1x1", "x": 7, "y": 7},
            {"part": "addon_lantern_lit", "x": 8, "y": 7},
        ],
        "doorEvents": [_door_double_oak(5, 7)],
    })

    # -------------------------------------------------------------------------
    # 08. Water-Powered Timber Sawmill (`12x8`, large)
    #     Left-Forward 8w 2F Weathered-Timber Saw-Frame Hall (`x=0..7`, baseline `y=7`)
    #     + Right-Recessed 4w Stone Millrace & Sluice Wheel Wing (`x=8..11`, baseline `y=6`, -1 north)
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c66_water_timber_sawmill",
        "name": "수력 물레방아 원목 제재소",
        "enName": "Water-Powered Timber Sawmill",
        "description": "거센 수로 물살이 돌리는 대형 측면 물레방아와 수문 수차가 왕복 톱날에 동력을 전달하고, 통나무 원목 더미와 인양 도르래가 분주한 강변 수력 제재소.",
        "cat": "town",
        "interior": ["carpentry", "mill"],
        "tags": [
            *COMMON_TAGS,
            "제재소", "수력제재소", "물레방아", "원목절단", "목재소", "통나무",
            "sawmill", "lumber-mill", "waterwheel", "timber-mill", "carpentry",
        ],
        "width": 12,
        "height": 8,
        "stamps": [
            {"part": "wt_wall_cobble1f_mA", "x": 7, "y": 4},
            {"part": "wt_wall_cobble1f_mA", "x": 7, "y": 5},
            # Right-Recessed 4w Millrace & Waterwheel Wing (`x=8..11`, baseline `y=6`, 1 tile north)
            *_flat_parapet_deck(7, 1, 5, 3, timber_tiles, west_parapet=False, east_parapet=True),
            *_log_eave_span(7, 4, 5),
            {
                "macro": "wall_span", "x": 7, "y": 5, "w": 5,
                "left": "wt_wall_cobble1f_mA", "mids": ["wt_wall_cobble1f_mB", "wt_wall_cobble1f_mA"], "right": "wt_wall_cobble1f_r",
            },
            {"part": "lf_ao_wing_seam_1x3", "x": 8, "y": 2},
            {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 5},
            {"part": "c04_waterwheel_side_2x3", "x": 10, "y": 4},
            *_apron_strip(8, 7, 4, 1, basalt_tiles),
            {"part": "c66_addon_sluice_wheel_2x2", "x": 8, "y": 6},
            # Left-Forward 8w 2F Shingle-Roof Timber Sawmill (`x=0..7`, baseline `y=7`)
            {
                "macro": "ridge_span", "x": 0, "y": 0, "w": 8,
                "left": "lf_roof_shingle_l", "mids": ["lf_roof_shingle_mA", "lf_roof_shingle_mB"], "right": "lf_roof_shingle_r",
            },
            {"part": "lf_dormer_pointed_2w", "x": 3, "y": 0},
            {
                "macro": "wall_span", "x": 0, "y": 3, "w": 8,
                "left": "wt_wall_clap2f_l", "mids": ["wt_wall_clap2f_mA", "wt_wall_clap2f_mB"], "right": "wt_wall_clap2f_r",
            },
            {"part": "wt_win_timber_lit_2w", "x": 1, "y": 3},
            {"part": "c38_win_hayloft_hoist_2x2", "x": 5, "y": 3},
            {
                "macro": "band_span", "x": 0, "y": 5, "w": 8,
                "left": "wt_band_l", "mids": ["wt_band_m"], "right": "wt_band_r",
            },
            {
                "macro": "wall_span", "x": 0, "y": 6, "w": 8,
                "left": "wt_wall_cobble1f_l", "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"], "right": "wt_wall_cobble1f_r",
            },
            {"part": "c04_addon_lumber_logs_2x1", "x": 0, "y": 7},
            {"part": "wt_win_net_shutter_2w", "x": 2, "y": 6},
            {"part": "c28_sign_axe_pine_1x1", "x": 4, "y": 6},
            {"part": "cavity_double_2x2", "x": 5, "y": 6},
            {"part": "addon_lantern_lit", "x": 7, "y": 6},
        ],
        "doorEvents": [_door_double_oak(5, 6)],
    })

    # -------------------------------------------------------------------------
    # 09. Lime-Burning Stone Kiln House (`10x9`, large)
    #     Left-Forward 3w Conical Stone Oast/Lime-Kiln Bastion (`x=0..2`, baseline `y=8`)
    #     + Right-Recessed 7w Whitewash & Sandstone Calcining Shed (`x=3..9`, baseline `y=7`, -1 north)
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c66_lime_burning_stone_kiln",
        "name": "석회 소성 석조 가마터",
        "enName": "Lime-Burning Stone Kiln House",
        "description": "석회석을 고열로 구워 생석회와 모르타르를 만드는 좌측 원뿔형 고깔 가마탑과, 석탄 호퍼 및 포장 포대가 쌓인 우측 백회칠 소석회 창고가 결합된 석회 가마터.",
        "cat": "town",
        "interior": ["pottery", "storeroom"],
        "tags": [
            *COMMON_TAGS,
            "석회가마", "소성로", "모르타르", "회반죽", "석회석", "생석회",
            "lime-kiln", "calcining-house", "mortar-works", "stone-kiln", "quicklime",
        ],
        "width": 10,
        "height": 9,
        "stamps": [
            {"part": "cf_wall_sandstone_pmA", "x": 2, "y": 5},
            {"part": "cf_wall_sandstone_pmA", "x": 2, "y": 6},
            # Right-Recessed 7w Whitewash Slaking & Lime-Sack Shed (`x=3..9`, baseline `y=7`, 1 tile north)
            *_flat_parapet_deck(2, 2, 8, 3, whitewash_tiles, west_parapet=False, east_parapet=True, coping="terracotta"),
            {"part": "c15_roof_steam_vent_1x2", "x": 6, "y": 1},
            {
                "macro": "band_span", "x": 2, "y": 5, "w": 8,
                "left": "tc2_frieze_plaster_mA", "mids": ["tc2_frieze_plaster_mB", "tc2_frieze_plaster_mA"], "right": "tc2_frieze_plaster_r",
            },
            {
                "macro": "wall_span", "x": 2, "y": 6, "w": 8,
                "left": "cf_wall_sandstone_pmA", "mids": ["cf_wall_sandstone_pmB", "cf_wall_sandstone_pmA"], "right": "cf_wall_sandstone_pr",
            },
            {"part": "lf_ao_wing_seam_1x3", "x": 3, "y": 3},
            {"part": "rd_ao_seam_right_1x2", "x": 3, "y": 6},
            {"part": "addon_lantern_lit", "x": 3, "y": 6},
            {"part": "cavity_single_1x2", "x": 4, "y": 6},
            {"part": "cf_win_sandstone_2w", "x": 5, "y": 6},
            {"part": "c66_addon_coal_hopper_2x2", "x": 8, "y": 6},
            *_apron_strip(3, 8, 5, 1, stone_tiles),
            {"part": "c04_addon_grain_sacks_2x1", "x": 5, "y": 8},
            # Left-Forward 3w Conical Lime-Kiln Tower (`x=0..2`, baseline `y=8`)
            {"part": "c38_roof_oast_kiln_cowl_3x4", "x": 0, "y": 0},
            {
                "macro": "wall_span", "x": 0, "y": 4, "w": 3,
                "left": "cf_wall_sandstone_l", "mids": ["cf_wall_sandstone_mA"], "right": "cf_wall_sandstone_r",
            },
            {"part": "tw_win_arrow_slit_1w", "x": 1, "y": 4},
            {
                "macro": "band_span", "x": 0, "y": 6, "w": 3,
                "left": "tc2_frieze_plaster_l", "mids": ["tc2_frieze_plaster_mA"], "right": "tc2_frieze_plaster_r",
            },
            {
                "macro": "wall_span", "x": 0, "y": 7, "w": 3,
                "left": "cf_wall_sandstone_pl", "mids": ["cf_wall_sandstone_pmA"], "right": "cf_wall_sandstone_pr",
            },
            {"part": "c09_addon_brazier_2x1", "x": 0, "y": 8},
        ],
        "doorEvents": [_door_single_oak(4, 6)],
    })

    # -------------------------------------------------------------------------
    # 10. Coal-Hopper Rail-Cart Depot (`13x8`, large)
    #     Left-Recessed 6w Elevated Iron-Deck Dual Coal-Hopper Chute Gallery (`x=0..5`, baseline `y=6`, -1 north)
    #     + Right-Forward 7w Stepped Dutch-Brick Dispatch & Weigh Depot (`x=6..12`, baseline `y=7`)
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c66_coal_hopper_rail_depot",
        "name": "석탄 호퍼·광차 철도 적하장",
        "enName": "Coal-Hopper Rail-Cart Depot",
        "description": "두 기의 강철 석탄 호퍼 슈트 아래로 협궤 철길 광차가 줄지어 정차해 석탄을 싣고, 우측 계단식 벽돌 박공 배차 사무소가 화물 출하를 통제하는 석탄 철도 적하장.",
        "cat": "town",
        "interior": ["warehouse", "storeroom"],
        "tags": [
            *COMMON_TAGS,
            "석탄적하장", "석탄창고", "호퍼", "광차역", "협궤철도", "연료기지",
            "coal-depot", "coal-hopper", "rail-cart", "coaling-station", "bunker",
        ],
        "width": 13,
        "height": 8,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 6, "y": 5},
            # Left-Recessed 6w Dual Coal-Hopper Chute Gallery (`x=0..5`, baseline `y=6`, 1 tile north)
            *_flat_parapet_deck(0, 1, 7, 3, iron_tiles, west_parapet=True, east_parapet=False),
            {"part": "c12_roof_cargo_hoist_2x2", "x": 2, "y": 1},
            *_slate_eave_span(0, 4, 7, right_cap=False),
            {
                "macro": "wall_span", "x": 0, "y": 5, "w": 7,
                "left": "cf_wall_basalt_pl", "mids": ["cf_wall_basalt_pmA", "cf_wall_basalt_pmB"], "right": "cf_wall_basalt_pmA",
            },
            {"part": "c12_ao_seam_left_1x3", "x": 5, "y": 4},
            {"part": "c66_addon_coal_hopper_2x2", "x": 0, "y": 5},
            {"part": "c66_addon_coal_hopper_2x2", "x": 3, "y": 5},
            *_apron_strip(0, 7, 6, 1, basalt_tiles),
            {"part": "c32_addon_ore_cart_2x1", "x": 1, "y": 7},
            {"part": "c32_addon_ore_cart_2x1", "x": 4, "y": 7},
            # Right-Forward 7w Brick-Guild Stepped-Gable Dispatch Depot (`x=6..12`, baseline `y=7`)
            *_flat_parapet_deck(6, 1, 7, 4, flemish_tiles, coping="brick"),
            {"part": "bg_stepped_gable_4w", "x": 7, "y": 2},
            {
                "macro": "band_span", "x": 6, "y": 5, "w": 7,
                "left": "bg_band_l", "mids": ["bg_band_m"], "right": "bg_band_r",
            },
            {
                "macro": "wall_span", "x": 6, "y": 6, "w": 7,
                "left": "bg_wall_slate1f_l", "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"], "right": "bg_wall_slate1f_r",
            },
            {"part": "c28_sign_pickaxe_1x1", "x": 6, "y": 6},
            {"part": "cavity_double_2x2", "x": 7, "y": 6},
            {"part": "addon_lantern_lit", "x": 9, "y": 6},
            {"part": "bg_win_arch_lit_2w", "x": 10, "y": 6},
            {"part": "c39_sign_brass_plaque_1x1", "x": 12, "y": 6},
        ],
        "doorEvents": [_door_double_oak(7, 6)],
    })

    # -------------------------------------------------------------------------
    # 11. Copper Boiler & Pump Engine House (`11x9`, large)
    #     Left-Forward 6w 2F Brick & Copper Flat-Roof Boiler Hall (`x=0..5`, baseline `y=8`)
    #     crowned with `c66_chimney_boiler_vent_2x2`
    #     + Right-Recessed 5w Dressed-Stone Condenser & Sluice Pump Wing (`x=6..10`, baseline `y=7`, -1 north)
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c66_copper_boiler_engine_house",
        "name": "동제 보일러·증기 펌프 기관실",
        "enName": "Copper Boiler & Pump Engine House",
        "description": "압력계와 화실 루버가 달린 적동색 보일러 배기 후드와 황동 톱니 환기구가 가동되는 2층 증기 기관실 옆에, 냉각 응축 수조와 수차 배수 설비가 결합된 펌프 동력원.",
        "cat": "town",
        "interior": ["workshop", "smithy"],
        "tags": [
            *COMMON_TAGS,
            "보일러실", "증기기관실", "펌프장", "동력실", "압력계", "기관실",
            "boiler-house", "steam-engine", "pump-engine", "copper-boiler", "powerhouse",
        ],
        "width": 11,
        "height": 9,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 5, "y": 5},
            {"part": "bg_wall_slate1f_mA", "x": 5, "y": 6},
            # Right-Recessed 5w Stone Condenser & Sluice Wing (`x=6..10`, baseline `y=7`, 1 tile north)
            *_flat_parapet_deck(5, 2, 6, 3, stone_tiles, west_parapet=False, east_parapet=True),
            {"part": "c15_roof_steam_vent_1x2", "x": 8, "y": 1},
            {"part": "c15_roof_steam_vent_1x2", "x": 9, "y": 1},
            {
                "macro": "band_span", "x": 5, "y": 5, "w": 6,
                "left": "sl_band_cornice_m", "mids": ["sl_band_cornice_m"], "right": "sl_band_cornice_r",
            },
            {
                "macro": "wall_span", "x": 5, "y": 6, "w": 6,
                "left": "sl_wall_plinth_m", "mids": ["sl_wall_plinth_m"], "right": "sl_wall_plinth_r",
            },
            {"part": "lf_ao_wing_seam_1x3", "x": 6, "y": 3},
            {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 6},
            {"part": "c06_win_porthole_1w", "x": 7, "y": 6},
            {"part": "c66_addon_sluice_wheel_2x2", "x": 8, "y": 6},
            # Left-Forward 6w 2F Brick & Patinated-Copper Boiler Hall (`x=0..5`, baseline `y=8`)
            *_flat_parapet_deck(0, 1, 6, 3, copper_tiles, coping="brick"),
            {"part": "c66_chimney_boiler_vent_2x2", "x": 1, "y": 0},
            {"part": "c16_roof_gear_vent_2x2", "x": 3, "y": 0},
            {
                "macro": "wall_span", "x": 0, "y": 4, "w": 6,
                "left": "bg_wall_brick2f_l", "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"], "right": "bg_wall_brick2f_r",
            },
            {"part": "c06_win_porthole_1w", "x": 1, "y": 4},
            {"part": "bg_win_arch_lit_2w", "x": 3, "y": 4},
            {
                "macro": "band_span", "x": 0, "y": 6, "w": 6,
                "left": "bg_band_l", "mids": ["bg_band_m"], "right": "bg_band_r",
            },
            {
                "macro": "wall_span", "x": 0, "y": 7, "w": 6,
                "left": "bg_wall_slate1f_l", "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"], "right": "bg_wall_slate1f_r",
            },
            {"part": "c16_sign_gear_1x1", "x": 0, "y": 7},
            {"part": "cavity_arch_2x2", "x": 2, "y": 7},
            {"part": "addon_lantern_lit", "x": 4, "y": 7},
            {"part": "c39_sign_brass_plaque_1x1", "x": 5, "y": 7},
        ],
        "doorEvents": [_door_arch_iron(2, 7)],
    })

    # -------------------------------------------------------------------------
    # 12. Deep-Shaft Elevator Hoist Tower (`10x10`, large, `cat: "castle"`)
    #     Left-Forward 5w Tall 3-Tier Basalt Shaft Elevator Tower (`x=0..4`, baseline `y=9`)
    #     crowned with `c66_crown_headframe_pulley_3x3`
    #     + Right-Recessed 5w Steam Winding Drum & Cable Wing (`x=5..9`, baseline `y=8`, -1 north)
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c66_deepshaft_elevator_tower",
        "name": "심부 수직갱 승강 권양탑",
        "enName": "Deep-Shaft Elevator Hoist Tower",
        "description": "지하 심층 광맥까지 강철 케이지를 오르내리는 3층 현무암 수직 권양탑과, 두꺼운 강철 와이어 드럼 및 증기 보일러를 구동하는 우측 권양 기관동으로 구성된 심부 갱도 타워.",
        "cat": "castle",
        "interior": ["workshop", "guard_room"],
        "tags": [
            *COMMON_TAGS,
            "승강탑", "심부갱도", "엘리베이터탑", "권양기탑", "수직갱타워", "지하요새입구",
            "elevator-tower", "deep-shaft", "hoist-tower", "winding-house", "mine-cage",
        ],
        "width": 10,
        "height": 10,
        "stamps": [
            # Right-Recessed 5w Steam Winding Drum Wing (`x=5..9`, baseline `y=8`, 1 tile north)
            *_flat_parapet_deck(4, 3, 6, 3, iron_tiles, west_parapet=False, east_parapet=True),
            {"part": "c66_chimney_boiler_vent_2x2", "x": 7, "y": 2},
            {
                "macro": "band_span", "x": 4, "y": 6, "w": 6,
                "left": "ge_band_stone_m", "mids": ["ge_band_stone_m"], "right": "ge_band_stone_r",
            },
            {
                "macro": "wall_span", "x": 4, "y": 7, "w": 6,
                "left": "cf_wall_basalt_pmA", "mids": ["cf_wall_basalt_pmB", "cf_wall_basalt_pmA"], "right": "cf_wall_basalt_pr",
            },
            {"part": "lf_ao_wing_seam_1x3", "x": 5, "y": 4},
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 7},
            {"part": "cf_win_basalt_2w", "x": 6, "y": 7},
            {"part": "c16_sign_gear_1x1", "x": 8, "y": 7},
            *_apron_strip(5, 9, 5, 1, basalt_tiles),
            {"part": "c32_addon_ore_cart_2x1", "x": 6, "y": 9},
            # Left-Forward 5w Tall 3-Tier Basalt Elevator Headframe Tower (`x=0..4`, baseline `y=9`)
            *_flat_parapet_deck(0, 2, 5, 3, basalt_tiles),
            {"part": "c66_crown_headframe_pulley_3x3", "x": 1, "y": 0},
            {
                "macro": "wall_span", "x": 0, "y": 5, "w": 5,
                "left": "cf_wall_basalt_l", "mids": ["cf_wall_basalt_mA", "cf_wall_basalt_mB"], "right": "cf_wall_basalt_r",
            },
            {"part": "c09_win_prison_bars_1w", "x": 1, "y": 5},
            {"part": "c09_win_prison_bars_1w", "x": 3, "y": 5},
            {
                "macro": "band_span", "x": 0, "y": 7, "w": 5,
                "left": "ge_band_stone_l", "mids": ["ge_band_stone_m"], "right": "ge_band_stone_r",
            },
            {
                "macro": "wall_span", "x": 0, "y": 8, "w": 5,
                "left": "cf_wall_basalt_pl", "mids": ["cf_wall_basalt_pmA", "cf_wall_basalt_pmB"], "right": "cf_wall_basalt_pr",
            },
            {"part": "addon_lantern_lit", "x": 0, "y": 8},
            {"part": "cavity_arch_2x2", "x": 1, "y": 8},
            {"part": "c09_sign_guard_crest_1x1", "x": 3, "y": 8},
            {"part": "addon_lantern_lit", "x": 4, "y": 8},
        ],
        "doorEvents": [_door_arch_iron(1, 8)],
    })

    # -------------------------------------------------------------------------
    # 13. Miners' Lamp-Room & Dry House (`10x8`, large)
    #     Left-Forward 6w Half-Timber & Terracotta-Hip Lamp-Issue House (`x=0..5`, baseline `y=7`)
    #     + Right-Recessed 4w Heated Stone Locker & Drying Wing (`x=6..9`, baseline `y=6`, -1 north)
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c66_miners_lamproom_dryhouse",
        "name": "광부 등불실·작업복 건조동",
        "enName": "Miners' Lamp-Room & Dry House",
        "description": "입갱 전 안전 등불과 인식표를 배부하는 따뜻한 반목조 등불실 옆으로, 스팀 난방 배기구와 젖은 작업복 빨랫줄이 걸린 우측 석조 건조실이 이어진 광부 복지 시설.",
        "cat": "town",
        "interior": ["storeroom", "workshop"],
        "tags": [
            *COMMON_TAGS,
            "등불실", "건조실", "탈의실", "광부대기실", "안전등", "휴게동",
            "lamp-room", "dry-house", "miners-changehouse", "safety-lamps", "locker-room",
        ],
        "width": 10,
        "height": 8,
        "stamps": [
            {"part": "tc_wall_stone1f_mA", "x": 5, "y": 5},
            # Right-Recessed 4w Heated Stone Drying Wing (`x=6..9`, baseline `y=6`, 1 tile north)
            *_flat_parapet_deck(5, 2, 5, 3, slate_tiles, west_parapet=False, east_parapet=True),
            {"part": "c66_chimney_boiler_vent_2x2", "x": 7, "y": 1},
            {
                "macro": "wall_span", "x": 5, "y": 5, "w": 5,
                "left": "tc_wall_stone1f_mA", "mids": ["tc_wall_stone1f_mB", "tc_wall_stone1f_mA"], "right": "tc_wall_stone1f_r",
            },
            {"part": "lf_ao_wing_seam_1x3", "x": 6, "y": 2},
            {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 5},
            {"part": "tc_win_ajar_laundry_2w", "x": 6, "y": 5},
            *_apron_strip(6, 7, 4, 1, stone_tiles),
            {"part": "c01_addon_clothesline_2x2", "x": 8, "y": 6},
            {"part": "c30_addon_wash_tubs_2x1", "x": 6, "y": 7},
            # Left-Forward 6w Half-Timber & Terracotta-Hip Lamp Room (`x=0..5`, baseline `y=7`)
            {"part": "ci_chimney_hearth_2x2", "x": 1, "y": 0},
            {
                "macro": "ridge_span", "x": 0, "y": 1, "w": 6,
                "left": "tc_roof_hip_l", "mids": ["tc_roof_hip_mA", "tc_roof_hip_mB"], "right": "tc_roof_hip_r",
            },
            {
                "macro": "band_span", "x": 0, "y": 4, "w": 6,
                "left": "tc_band_oak_l", "mids": ["tc_band_oak_m"], "right": "tc_band_oak_r",
            },
            {
                "macro": "wall_span", "x": 0, "y": 5, "w": 6,
                "left": "tc_wall_timber2f_l", "mids": ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB"], "right": "tc_wall_timber2f_r",
            },
            {"part": "c03_win_warm_hearth_2w", "x": 1, "y": 5},
            {"part": "ci_addon_twin_lamp_1w", "x": 4, "y": 5},
            {
                "macro": "wall_span", "x": 0, "y": 6, "w": 6,
                "left": "tc_wall_stone1f_l", "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"], "right": "tc_wall_stone1f_r",
            },
            {"part": "c28_sign_pickaxe_1x1", "x": 0, "y": 6},
            {"part": "cavity_single_1x2", "x": 3, "y": 6},
            {"part": "addon_lantern_lit", "x": 5, "y": 6},
        ],
        "doorEvents": [_door_single_oak(3, 6)],
    })

    # -------------------------------------------------------------------------
    # 14. Stone-Crusher Stamp Mill (`12x9`, large)
    #     Cascading 3-Mass Stepped Hillside Stamp-Mill Silhouette!
    #     Left-Recessed 4w High Ore-Hopper Feed Head (`x=0..3`, baseline `y=7`, -1 north)
    #     + Center-Forward 5w Heavy Shingle-Roof Stamp Battery Hall (`x=4..8`, baseline `y=8`)
    #     + Right-Recessed 3w Waterwheel Drive Wing (`x=9..11`, baseline `y=7`, -1 north)
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c66_stone_crusher_stamp_mill",
        "name": "광석 파쇄 스탬프 분쇄소",
        "enName": "Stone-Crusher Stamp Mill",
        "description": "좌측 고지대 원광 투입 호퍼에서 내려온 광석을 중앙 육중한 공이(Stamp) 배터리 홀에서 잘게 부수고, 우측 측면 수차가 캠축을 회전시키는 계단식 수력 광석 분쇄소.",
        "cat": "town",
        "interior": ["mill", "workshop"],
        "tags": [
            *COMMON_TAGS,
            "분쇄소", "파쇄소", "스탬프밀", "선광분쇄", "수력분쇄기", "광석분쇄",
            "stamp-mill", "stone-crusher", "ore-mill", "crushing-works", "mill",
        ],
        "width": 12,
        "height": 9,
        "stamps": [
            {"part": "cf_wall_granite_pmA", "x": 4, "y": 6},
            {"part": "cf_wall_granite_pmA", "x": 8, "y": 6},
            # Left-Recessed 4w High Ore-Hopper Feed Wing (`x=0..3`, baseline `y=7`, 1 tile north)
            *_flat_parapet_deck(0, 1, 5, 3, iron_tiles, west_parapet=True, east_parapet=False),
            {"part": "c16_roof_gear_vent_2x2", "x": 1, "y": 0},
            {
                "macro": "wall_span", "x": 0, "y": 4, "w": 5,
                "left": "wt_wall_clap2f_l", "mids": ["wt_wall_clap2f_mA", "wt_wall_clap2f_mB"], "right": "wt_wall_clap2f_mA",
            },
            {
                "macro": "wall_span", "x": 0, "y": 6, "w": 5,
                "left": "cf_wall_granite_pl", "mids": ["cf_wall_granite_pmA", "cf_wall_granite_pmB"], "right": "cf_wall_granite_pmA",
            },
            {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 5},
            {"part": "c66_addon_coal_hopper_2x2", "x": 0, "y": 6},
            *_apron_strip(0, 8, 4, 1, granite_tiles),
            {"part": "c32_addon_ore_cart_2x1", "x": 2, "y": 8},
            # Right-Recessed 3w Waterwheel Cam-Drive Wing (`x=9..11`, baseline `y=7`, 1 tile north)
            *_flat_parapet_deck(8, 2, 4, 3, timber_tiles, west_parapet=False, east_parapet=True),
            *_log_eave_span(8, 5, 4),
            {
                "macro": "wall_span", "x": 8, "y": 6, "w": 4,
                "left": "cf_wall_granite_pmA", "mids": ["cf_wall_granite_pmB"], "right": "cf_wall_granite_pr",
            },
            {"part": "lf_ao_wing_seam_1x3", "x": 9, "y": 3},
            {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 6},
            {"part": "c04_waterwheel_side_2x3", "x": 10, "y": 5},
            *_apron_strip(9, 8, 3, 1, granite_tiles),
            {"part": "c28_addon_ore_crates_2x1", "x": 9, "y": 8},
            # Center-Forward 5w 2F Stamp-Battery Hall (`x=4..8`, baseline `y=8`)
            {
                "macro": "ridge_span", "x": 4, "y": 1, "w": 5,
                "left": "lf_roof_shingle_l", "mids": ["lf_roof_shingle_mA"], "right": "lf_roof_shingle_r",
            },
            {
                "macro": "wall_span", "x": 4, "y": 4, "w": 5,
                "left": "wt_wall_clap2f_l", "mids": ["wt_wall_clap2f_mA", "wt_wall_clap2f_mB"], "right": "wt_wall_clap2f_r",
            },
            {"part": "tc_win_shutter_louver_2w", "x": 5, "y": 4},
            {
                "macro": "band_span", "x": 4, "y": 6, "w": 5,
                "left": "wt_band_l", "mids": ["wt_band_m"], "right": "wt_band_r",
            },
            {
                "macro": "wall_span", "x": 4, "y": 7, "w": 5,
                "left": "cf_wall_granite_pl", "mids": ["cf_wall_granite_pmA", "cf_wall_granite_pmB"], "right": "cf_wall_granite_pr",
            },
            {"part": "c16_sign_gear_1x1", "x": 4, "y": 7},
            {"part": "cavity_double_2x2", "x": 5, "y": 7},
            {"part": "addon_lantern_lit", "x": 7, "y": 7},
        ],
        "doorEvents": [_door_double_oak(5, 7)],
    })

    # -------------------------------------------------------------------------
    # 15. Salt-Mine Brine Boiling Works (`11x8`, large)
    #     Left-Recessed 4w Brine Cistern & Pump Annex (`x=0..3`, baseline `y=6`, -1 north)
    #     + Right-Forward 7w Whitewash Steam-Dome Evaporating Pan Hall (`x=4..10`, baseline `y=7`)
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c66_salt_brine_boiling_works",
        "name": "암염 염수 증발·제염 가마소",
        "enName": "Salt-Mine Brine Boiling Works",
        "description": "지하 암염 갱도에서 퍼 올린 짙은 염수를 좌측 저수조에서 공급받아, 대형 증기 돔과 동제 보일러 후드가 솟은 백회칠 증발 가마동에서 하얀 결정 소금으로 끓여내는 제염소.",
        "cat": "town",
        "interior": ["workshop", "warehouse"],
        "tags": [
            *COMMON_TAGS,
            "암염광산", "제염소", "염수가마", "소금창고", "증발지", "소금가마",
            "salt-works", "brine-boiling", "saltern", "salt-mine", "pan-house",
        ],
        "width": 11,
        "height": 8,
        "stamps": [
            {"part": "c26_wall_stucco_m", "x": 4, "y": 5},
            # Left-Recessed 4w Brine Pump & Cistern Wing (`x=0..3`, baseline `y=6`, 1 tile north)
            *_flat_parapet_deck(0, 1, 5, 3, whitewash_tiles, west_parapet=True, east_parapet=False),
            {"part": "c32_roof_water_wheel_pump_2x2", "x": 1, "y": 0},
            *_slate_eave_span(0, 4, 5, right_cap=False),
            {
                "macro": "wall_span", "x": 0, "y": 5, "w": 5,
                "left": "c26_wall_stucco_l", "mids": ["c26_wall_stucco_m"], "right": "c26_wall_stucco_m",
            },
            {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 4},
            {"part": "c18_win_blue_shutter_2w", "x": 1, "y": 5},
            *_apron_strip(0, 7, 4, 1, stone_tiles),
            {"part": "c18_addon_salt_barrels_2x1", "x": 1, "y": 7},
            # Right-Forward 7w Whitewash Steam-Dome Boiling Hall (`x=4..10`, baseline `y=7`)
            *_flat_parapet_deck(4, 2, 7, 3, whitewash_tiles),
            {"part": "c15_bath_steam_dome_4x2", "x": 4, "y": 1},
            {"part": "c66_chimney_boiler_vent_2x2", "x": 8, "y": 1},
            {
                "macro": "band_span", "x": 4, "y": 5, "w": 7,
                "left": "tc2_frieze_plaster_l", "mids": ["tc2_frieze_plaster_mA", "tc2_frieze_plaster_mB"], "right": "tc2_frieze_plaster_r",
            },
            {
                "macro": "wall_span", "x": 4, "y": 6, "w": 7,
                "left": "c26_wall_stucco_l", "mids": ["c26_wall_stucco_m"], "right": "c26_wall_stucco_r",
            },
            {"part": "addon_lantern_lit", "x": 4, "y": 6},
            {"part": "cavity_double_2x2", "x": 5, "y": 6},
            {"part": "c18_win_blue_shutter_2w", "x": 7, "y": 6},
            {"part": "c18_addon_salt_barrels_2x1", "x": 9, "y": 6},
        ],
        "doorEvents": [_door_double_oak(5, 6)],
    })

    # -------------------------------------------------------------------------
    # 16. Iron-Smelting Slag & Ingot Warehouse (`12x8`, large)
    #     Symmetrical Twin-Gable Heavy Vault Depot (`027` twin-wing + recessed central dock):
    #     Left & Right Forward 4w Slate-Gable Ingot Vaults (`x=0..3` & `x=8..11`, baseline `y=7`)
    #     + Center-Recessed 4w Iron-Deck Cargo-Hoist Loading Dock (`x=4..7`, baseline `y=6`, -1 north)
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c66_slag_ingot_warehouse",
        "name": "제철 선철·금속 주괴 보세창고",
        "enName": "Iron-Smelting Slag & Ingot Warehouse",
        "description": "철창 금고창을 갖춘 좌우 한 쌍의 슬레이트 박공 주괴 보관동이 앞으로 돌출하고, 중앙 1칸 후퇴한 화물 인양 도크에서 선철 주괴와 광석 상자를 반출하는 제철 보세창고.",
        "cat": "town",
        "interior": ["warehouse", "storeroom"],
        "tags": [
            *COMMON_TAGS,
            "주괴창고", "선철창고", "보세창고", "금속창고", "슬래그", "철강보관소",
            "ingot-warehouse", "pig-iron", "slag-depot", "bullion-store", "warehouse",
        ],
        "width": 12,
        "height": 8,
        "stamps": [
            # Center-Recessed 4w Iron-Deck Cargo-Hoist Loading Dock (`x=4..7`, baseline `y=6`, 1 tile north)
            *_flat_parapet_deck(3, 1, 6, 3, iron_tiles, west_parapet=False, east_parapet=False),
            {"part": "c12_roof_cargo_hoist_2x2", "x": 5, "y": 1},
            *_slate_eave_span(3, 4, 6, right_cap=False),
            {
                "macro": "wall_span", "x": 3, "y": 5, "w": 6,
                "left": "cf_wall_granite_pmA", "mids": ["cf_wall_granite_pmB", "cf_wall_granite_pmA"], "right": "cf_wall_granite_pmB",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 5},
            {"part": "c12_ao_seam_left_1x3", "x": 7, "y": 4},
            {"part": "cavity_double_2x2", "x": 5, "y": 5},
            *_apron_strip(4, 7, 4, 1, granite_tiles),
            # Left-Forward 4w Slate-Gable Ingot Vault (`x=0..3`, baseline `y=7`)
            {"part": "nr_gable_cap_slate_4w", "x": 0, "y": 1},
            {"part": "nr_gable_front_slate_4w", "x": 0, "y": 3},
            {
                "macro": "wall_span", "x": 0, "y": 6, "w": 4,
                "left": "cf_wall_granite_pl", "mids": ["cf_wall_granite_pmA", "cf_wall_granite_pmB"], "right": "cf_wall_granite_pr",
            },
            {"part": "c16_sign_mint_ingot_1x1", "x": 0, "y": 6},
            {"part": "c56_win_bank_vault_arch_2w", "x": 1, "y": 6},
            {"part": "addon_lantern_lit", "x": 3, "y": 6},
            # Right-Forward 4w Slate-Gable Ingot Vault (`x=8..11`, baseline `y=7`)
            {"part": "nr_gable_cap_slate_4w", "x": 8, "y": 1},
            {"part": "nr_gable_front_slate_4w", "x": 8, "y": 3},
            {
                "macro": "wall_span", "x": 8, "y": 6, "w": 4,
                "left": "cf_wall_granite_pl", "mids": ["cf_wall_granite_pmA", "cf_wall_granite_pmB"], "right": "cf_wall_granite_pr",
            },
            {"part": "addon_lantern_lit", "x": 8, "y": 6},
            {"part": "c56_win_bank_vault_arch_2w", "x": 9, "y": 6},
            {"part": "c23_sign_toll_scale_1x1", "x": 11, "y": 6},
        ],
        "doorEvents": [_door_double_oak(5, 5)],
    })

    # -------------------------------------------------------------------------
    # 17. Powder-Blasting Safety Magazine (`9x7`, medium, `cat: "castle"`)
    #     Left-Forward 6w Earth-Turf Cushioned Basalt Blast Bunker (`x=0..5`, baseline `y=6`)
    #     crowned with lightning arrestor coil (`c57_finial_lightning_coil_2x2`)
    #     + Right-Recessed 3w Guarded Powder-Cask Bay (`x=6..8`, baseline `y=5`, -1 north)
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c66_powder_blasting_magazine",
        "name": "발파 화약 안전 탄약고",
        "enName": "Powder-Blasting Safety Magazine",
        "description": "폭발 충격을 흡수하는 두꺼운 뗏장 잔디 평지붕과 피뢰침 코일, 좁은 총안구 현무암 방폭벽으로 지어진 갱도 발파용 흑색화약·뇌관 안전 탄약고.",
        "cat": "castle",
        "interior": ["storeroom", "guard_room"],
        "tags": [
            *COMMON_TAGS,
            "화약고", "발파화약", "탄약고", "방폭벙커", "다이너마이트", "피뢰침",
            "powder-magazine", "blasting-powder", "munitions-bunker", "explosives-store", "safety-vault",
        ],
        "width": 9,
        "height": 7,
        "stamps": [
            # Right-Recessed 3w Guarded Powder-Cask Bay (`x=6..8`, baseline `y=5`, 1 tile north)
            *_flat_parapet_deck(5, 1, 4, 3, basalt_tiles, west_parapet=False, east_parapet=True),
            {
                "macro": "wall_span", "x": 5, "y": 4, "w": 4,
                "left": "cf_wall_basalt_pmA", "mids": ["cf_wall_basalt_pmB"], "right": "cf_wall_basalt_pr",
            },
            {"part": "lf_ao_wing_seam_1x3", "x": 6, "y": 2},
            {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 4},
            {"part": "c09_sign_guard_crest_1x1", "x": 7, "y": 4},
            {"part": "c09_win_prison_bars_1w", "x": 8, "y": 4},
            *_apron_strip(6, 6, 3, 1, basalt_tiles),
            {"part": "c34_addon_cannonballs_powder_2x1", "x": 6, "y": 6},
            # Left-Forward 6w Turf-Cushioned Basalt Magazine (`x=0..5`, baseline `y=6`)
            *_flat_parapet_deck(0, 1, 6, 3, turf_tiles),
            {"part": "c57_finial_lightning_coil_2x2", "x": 2, "y": 0},
            *_slate_eave_span(0, 4, 6, right_cap=True),
            {
                "macro": "wall_span", "x": 0, "y": 5, "w": 6,
                "left": "cf_wall_basalt_pl", "mids": ["cf_wall_basalt_pmA", "cf_wall_basalt_pmB"], "right": "cf_wall_basalt_pr",
            },
            {"part": "c34_win_bastion_slits_2x2", "x": 0, "y": 5},
            {"part": "cavity_arch_2x2", "x": 3, "y": 5},
            {"part": "addon_lantern_lit", "x": 5, "y": 5},
        ],
        "doorEvents": [_door_arch_iron(3, 5)],
    })

    # -------------------------------------------------------------------------
    # 18. Quarry Foreman's Clock Office (`10x9`, large)
    #     Left-Forward 4w Granite Shift-Bell & Clock Tower (`x=0..3`, baseline `y=8`)
    #     + Right-Recessed 6w Dressed-Stone Survey & Paymaster Office (`x=4..9`, baseline `y=7`, -1 north)
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c66_quarry_foreman_clock_office",
        "name": "채석장 감독관 시계탑 사무소",
        "enName": "Quarry Foreman's Clock Office",
        "description": "교대 타종 종루와 대형 시계판이 달린 좌측 화강암 시계탑과, 측량 지도 간판 및 정밀 석재 견본이 놓인 우측 채석장 감독관·급여 정산 사무소.",
        "cat": "town",
        "interior": ["workshop", "guard_room"],
        "tags": [
            *COMMON_TAGS,
            "감독관사무소", "시계탑", "현장사무소", "교대종루", "측량소", "채석장본부",
            "foreman-office", "clock-tower", "shift-bell", "quarry-office", "paymaster",
        ],
        "width": 10,
        "height": 9,
        "stamps": [
            # Right-Recessed 6w Dressed-Stone Survey & Ledger Wing (`x=4..9`, baseline `y=7`, 1 tile north)
            {
                "macro": "ridge_span", "x": 3, "y": 1, "w": 7,
                "left": "sl_roof_hip_l", "mids": ["sl_roof_hip_mA", "sl_roof_hip_mB"], "right": "sl_roof_hip_r",
            },
            {
                "macro": "wall_span", "x": 3, "y": 4, "w": 7,
                "left": "sl_wall_ashlar_mA", "mids": ["sl_wall_ashlar_mB", "sl_wall_ashlar_mA"], "right": "sl_wall_ashlar_r",
            },
            {"part": "sl_win_ashlar_lit_2w", "x": 5, "y": 4},
            {"part": "sl_win_ashlar_day_2w", "x": 7, "y": 4},
            {
                "macro": "band_span", "x": 3, "y": 6, "w": 7,
                "left": "sl_band_cornice_m", "mids": ["sl_band_cornice_m"], "right": "sl_band_cornice_r",
            },
            {
                "macro": "wall_span", "x": 3, "y": 6, "w": 7,
                "left": "sl_wall_plinth_m", "mids": ["sl_wall_plinth_m"], "right": "sl_wall_plinth_r",
            },
            {"part": "lf_ao_wing_seam_1x3", "x": 4, "y": 4},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 6},
            {"part": "c17_sign_compass_map_1x1", "x": 4, "y": 6},
            {"part": "cavity_arch_2x2", "x": 5, "y": 6},
            {"part": "addon_lantern_lit", "x": 7, "y": 6},
            *_apron_strip(4, 8, 6, 1, granite_tiles),
            {"part": "c66_addon_quarry_granite_2x2", "x": 8, "y": 7},
            # Left-Forward 4w Granite Shift-Clock & Belfry Tower (`x=0..3`, baseline `y=8`)
            {"part": "c07_tower_clock_belfry_4x3", "x": 0, "y": 0},
            {"part": "cf_tower_granite_shaft_b_4w", "x": 0, "y": 3},
            {"part": "cf_tower_granite_shaft_4w", "x": 0, "y": 5},
            {"part": "c07_clockface_2x2", "x": 1, "y": 4},
            {"part": "cf_tower_granite_base_4w", "x": 0, "y": 7},
            {"part": "tw_win_arrow_slit_1w", "x": 1, "y": 7},
        ],
        "doorEvents": [_door_arch_iron(5, 6)],
    })

    # -------------------------------------------------------------------------
    # 19. Sawtooth-Roof Heavy Machine Works (`13x9`, large)
    #     Left-Forward 9w 2F Flemish-Brick North-Light Sawtooth Factory (`x=0..8`, baseline `y=8`)
    #     arrayed with 3x `c16_roof_sawtooth_2x1` skylights + bell/machine gantry
    #     + Right-Recessed 4w Steam Powerhouse Annex (`x=9..12`, baseline `y=7`, -1 north)
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c66_sawtooth_heavy_machine_works",
        "name": "톱니지붕 중기계 제작 공창",
        "enName": "Sawtooth-Roof Heavy Machine Works",
        "description": "세 줄로 도열한 북향 톱니형 채광 지붕(Sawtooth Roof) 아래 대형 선반·프레스를 조립하는 2층 벽돌 기계 공창과, 쌍굴뚝·동제 보일러가 가동되는 우측 동력실로 이루어진 중공업 공장.",
        "cat": "town",
        "interior": ["workshop", "smithy"],
        "tags": [
            *COMMON_TAGS,
            "톱니지붕", "중기계공장", "기계공창", "공작기계", "철공장", "조립공장",
            "sawtooth-roof", "machine-works", "heavy-industry", "factory-hall", "engineering",
        ],
        "width": 13,
        "height": 9,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 8, "y": 5},
            {"part": "bg_wall_slate1f_mA", "x": 8, "y": 6},
            # Right-Recessed 4w Twin-Stack & Boiler Powerhouse Wing (`x=9..12`, baseline `y=7`, 1 tile north)
            *_flat_parapet_deck(8, 2, 5, 3, iron_tiles, west_parapet=False, east_parapet=True, coping="brick"),
            {"part": "c66_chimney_blast_twinstack_2x2", "x": 9, "y": 1},
            {"part": "c66_chimney_boiler_vent_2x2", "x": 11, "y": 1},
            {
                "macro": "band_span", "x": 8, "y": 5, "w": 5,
                "left": "bg_band_m", "mids": ["bg_band_m"], "right": "bg_band_r",
            },
            {
                "macro": "wall_span", "x": 8, "y": 6, "w": 5,
                "left": "bg_wall_slate1f_mA", "mids": ["bg_wall_slate1f_mB", "bg_wall_slate1f_mA"], "right": "bg_wall_slate1f_r",
            },
            {"part": "lf_ao_wing_seam_1x3", "x": 9, "y": 3},
            {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 6},
            {"part": "c66_addon_coal_hopper_2x2", "x": 10, "y": 6},
            *_apron_strip(9, 8, 4, 1, iron_tiles),
            # Left-Forward 9w 2F Sawtooth-Roof Heavy Machine Hall (`x=0..8`, baseline `y=8`)
            *_flat_parapet_deck(0, 1, 9, 3, iron_tiles, coping="brick"),
            {"part": "c16_roof_sawtooth_2x1", "x": 1, "y": 2},
            {"part": "c16_roof_sawtooth_2x1", "x": 4, "y": 2},
            {"part": "c16_roof_sawtooth_2x1", "x": 6, "y": 2},
            {"part": "c12_roof_cargo_hoist_2x2", "x": 1, "y": 0},
            {
                "macro": "wall_span", "x": 0, "y": 4, "w": 9,
                "left": "bg_wall_brick2f_l", "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"], "right": "bg_wall_brick2f_r",
            },
            {"part": "bg_win_arch_lit_2w", "x": 1, "y": 4},
            {"part": "bg_win_arch_lit_2w", "x": 4, "y": 4},
            {"part": "bg_win_arch_lit_2w", "x": 6, "y": 4},
            {
                "macro": "band_span", "x": 0, "y": 6, "w": 9,
                "left": "bg_band_l", "mids": ["bg_band_m"], "right": "bg_band_r",
            },
            {
                "macro": "wall_span", "x": 0, "y": 7, "w": 9,
                "left": "bg_wall_slate1f_l", "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"], "right": "bg_wall_slate1f_r",
            },
            {"part": "c16_sign_gear_1x1", "x": 0, "y": 7},
            {"part": "bg_win_arch_lit_2w", "x": 1, "y": 7},
            {"part": "cavity_double_2x2", "x": 4, "y": 7},
            {"part": "bg_win_arch_lit_2w", "x": 6, "y": 7},
            {"part": "addon_lantern_lit", "x": 8, "y": 7},
        ],
        "doorEvents": [_door_double_oak(4, 7)],
    })

    # -------------------------------------------------------------------------
    # 20. Grand Royal Ironworks & Mint Foundry (`15x10`, xlarge, `cat: "castle"`)
    #     Monumental `050`-Lineage U-Courtyard Royal Industrial Palace-Foundry (`15x10`):
    #     Left-Forward 4w Royal Blast-Furnace Wing (`x=0..3`, baseline `y=9`)
    #     + Right-Forward 4w Royal Boiler & Bullion Vault Wing (`x=11..14`, baseline `y=9`)
    #     framing a 2-Tile Recessed 7w 2F Grand Mint Hall (`x=4..10`, baseline `y=7`, courtyard `y=8..9`)!
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c66_grand_royal_ironworks_mint",
        "name": "왕립 대제철소·주화 주조 본창",
        "enName": "Grand Royal Ironworks & Mint Foundry",
        "description": "쌍굴뚝 고로 좌익랑과 동제 보일러·철창 금고 우익랑이 앞으로 2칸 돌출해 포석 중정을 호위하고, 주화 페디먼트와 청동 종 인양대·왕실 진홍 배너가 빛나는 본관이 자리한 15x10 왕립 대제철소 겸 조폐 주조창.",
        "cat": "castle",
        "interior": ["smithy", "workshop", "warehouse", "guard_room"],
        "tags": [
            *COMMON_TAGS,
            "왕립제철소", "조폐창", "주화주조소", "대주물소", "왕실공창", "병기창", "중정",
            "royal-ironworks", "mint-foundry", "royal-mint", "grand-foundry", "arsenal-foundry",
        ],
        "width": 15,
        "height": 10,
        "stamps": [
            # Paved Royal Foundry U-Courtyard (`x=4..10, y=8..9`)
            *_apron_strip(4, 8, 7, 2, courtyard_tiles),
            {"part": "sl_wall_plinth_m", "x": 3, "y": 6},
            {"part": "sl_wall_plinth_m", "x": 11, "y": 6},
            # Center-Recessed 7w 2F Grand Royal Mint Hall (`x=4..10`, baseline `y=7`, 2 tiles north!)
            *_flat_parapet_deck(3, 1, 9, 3, copper_tiles, west_parapet=False, east_parapet=False, coping="marble"),
            {"part": "c56_crown_coin_mint_pediment_4x2", "x": 5, "y": 0},
            {"part": "c47_crown_bell_hoist_2x2", "x": 9, "y": 0},
            {
                "macro": "wall_span", "x": 3, "y": 4, "w": 9,
                "left": "cf_wall_crimson_mA", "mids": ["cf_wall_crimson_mB", "cf_wall_crimson_mA"], "right": "cf_wall_crimson_mB",
            },
            {"part": "c27_banner_crimson_gold_1x2", "x": 4, "y": 4},
            {"part": "cf_win_crimson_2w", "x": 6, "y": 4},
            {"part": "cf_win_crimson_2w", "x": 8, "y": 4},
            {"part": "c27_banner_crimson_gold_1x2", "x": 10, "y": 4},
            {
                "macro": "band_span", "x": 3, "y": 6, "w": 9,
                "left": "sl_band_cornice_m", "mids": ["sl_band_cornice_m"], "right": "sl_band_cornice_m",
            },
            {
                "macro": "wall_span", "x": 3, "y": 6, "w": 9,
                "left": "sl_wall_plinth_m", "mids": ["sl_wall_plinth_m"], "right": "sl_wall_plinth_m",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 6},
            {"part": "c12_ao_seam_left_1x3", "x": 10, "y": 5},
            {"part": "c16_sign_mint_ingot_1x1", "x": 5, "y": 6},
            {"part": "cavity_arch_2x2", "x": 6, "y": 6},
            {"part": "addon_lantern_lit", "x": 8, "y": 6},
            {"part": "c07_sign_bank_coins_1x1", "x": 9, "y": 6},
            # Courtyard flanking props (leaving center `x=6..7, y=8..9` clear for hero passability!)
            {"part": "c32_addon_ore_cart_2x1", "x": 4, "y": 8},
            {"part": "c09_addon_brazier_2x1", "x": 9, "y": 8},
            # Left-Forward Projecting 4w Royal Blast-Furnace Wing (`x=0..3`, baseline `y=9`)
            *_flat_parapet_deck(0, 2, 4, 4, iron_tiles, coping="brick"),
            {"part": "c66_chimney_blast_twinstack_2x2", "x": 1, "y": 1},
            {
                "macro": "wall_span", "x": 0, "y": 6, "w": 4,
                "left": "cf_wall_crimson_l", "mids": ["cf_wall_crimson_mA", "cf_wall_crimson_mB"], "right": "cf_wall_crimson_r",
            },
            {"part": "c47_win_glass_furnace_2w", "x": 1, "y": 6},
            {
                "macro": "wall_span", "x": 0, "y": 8, "w": 4,
                "left": "cf_wall_granite_pl", "mids": ["cf_wall_granite_pmA", "cf_wall_granite_pmB"], "right": "cf_wall_granite_pr",
            },
            {"part": "c04_sign_smithy_1x1", "x": 0, "y": 8},
            {"part": "c56_win_bank_vault_arch_2w", "x": 1, "y": 8},
            {"part": "addon_lantern_lit", "x": 3, "y": 8},
            # Right-Forward Projecting 4w Royal Boiler & Bullion Vault Wing (`x=11..14`, baseline `y=9`)
            *_flat_parapet_deck(11, 2, 4, 4, copper_tiles, coping="brick"),
            {"part": "c66_chimney_boiler_vent_2x2", "x": 12, "y": 1},
            {
                "macro": "wall_span", "x": 11, "y": 6, "w": 4,
                "left": "cf_wall_crimson_l", "mids": ["cf_wall_crimson_mA", "cf_wall_crimson_mB"], "right": "cf_wall_crimson_r",
            },
            {"part": "cf_win_crimson_2w", "x": 12, "y": 6},
            {
                "macro": "wall_span", "x": 11, "y": 8, "w": 4,
                "left": "cf_wall_granite_pl", "mids": ["cf_wall_granite_pmA", "cf_wall_granite_pmB"], "right": "cf_wall_granite_pr",
            },
            {"part": "addon_lantern_lit", "x": 11, "y": 8},
            {"part": "c56_win_bank_vault_arch_2w", "x": 12, "y": 8},
            {"part": "c16_sign_gear_1x1", "x": 14, "y": 8},
        ],
        "doorEvents": [_door_arch_iron(6, 6)],
    })

    return buildings


def verify_strict_cat66_contracts(buildings: list[dict[str, Any]], lib: UnifiedPartLibrary) -> None:
    """Enforce exact 20 unique `c66_*` buildings, canonical interiors, 15x10 #20, bounds & zero overlap."""
    assert len(buildings) == 20, f"Expected 20 buildings, got {len(buildings)}"
    assert buildings[-1]["width"] == 15 and buildings[-1]["height"] == 10, (
        f"Building #20 must be 15x10, got {buildings[-1]['width']}x{buildings[-1]['height']}"
    )
    seen_ids: set[str] = set()
    for b in buildings:
        bid = str(b["id"])
        assert bid.startswith("c66_"), f"ID must start with c66_: {bid}"
        assert bid not in seen_ids, f"Duplicate ID: {bid}"
        seen_ids.add(bid)
        assert b["cat"] in ALLOWED_CATS, f"{bid}: invalid cat {b['cat']}"
        ints = list(b.get("interior") or [])
        assert ints and set(ints).issubset(ALLOWED_INTERIORS), f"{bid}: invalid interior {ints}"

        tw, th = int(b["width"]), int(b["height"])
        expanded = []
        for op in b["stamps"]:
            expanded.extend(_expand_macro(op))

        boxes: list[tuple[str, int, int, int, int]] = []
        stamped_cavities: set[tuple[str, int, int]] = set()
        for st in expanded:
            pid = str(st["part"])
            assert pid in lib.part_images, f"{bid}: unknown part {pid}"
            im = lib.part_images[pid]
            sx, sy = int(st["x"]), int(st["y"])
            pw, ph = im.width // 16, im.height // 16
            assert 0 <= sx and sx + pw <= tw and 0 <= sy and sy + ph <= th, (
                f"{bid}: part {pid} at ({sx},{sy}) size {pw}x{ph} out of bounds {tw}x{th}"
            )
            role = lib.part_roles[pid]
            if role == "door_cavity":
                stamped_cavities.add((pid, sx, sy))
            if role in ("window", "door_cavity", "arcade_bay", "prop_addon") and "seam" not in pid:
                boxes.append((pid, sx, sy, sx + pw, sy + ph))

        doors = b.get("doorEvents") or []
        assert doors, f"{bid}: missing doorEvents"
        for d in doors:
            key = (str(d["cavity"]), int(d["x"]), int(d["y"]))
            assert key in stamped_cavities, f"{bid}: doorEvent {key} missing from stamped cavities {stamped_cavities}"

        for i in range(len(boxes)):
            p1, x1a, y1a, x1b, y1b = boxes[i]
            for j in range(i + 1, len(boxes)):
                p2, x2a, y2a, x2b, y2b = boxes[j]
                if not (x1b <= x2a or x2b <= x1a or y1b <= y2a or y2b <= y1a):
                    raise ValueError(
                        f"{bid}: strict box overlap {p1}({x1a},{y1a}-{x1b},{y1b}) vs {p2}({x2a},{y2a}-{x2b},{y2b})"
                    )

        # Anti-Floating Roof/Chimney/Crown Connectivity Check (8-connected alpha components)
        flat = Image.new("RGBA", (tw * 16, th * 16), (0, 0, 0, 0))
        for st in expanded:
            flat.alpha_composite(lib.part_images[str(st["part"])], (int(st["x"]) * 16, int(st["y"]) * 16))
        alpha = np.asarray(flat)[:, :, 3] > 0
        visited = np.zeros_like(alpha, dtype=bool)
        comps: list[int] = []
        for py in range(alpha.shape[0]):
            for px in range(alpha.shape[1]):
                if alpha[py, px] and not visited[py, px]:
                    stack = [(py, px)]
                    visited[py, px] = True
                    cnt = 0
                    while stack:
                        cy, cx = stack.pop()
                        cnt += 1
                        for ny in range(max(0, cy - 1), min(alpha.shape[0], cy + 2)):
                            for nx in range(max(0, cx - 1), min(alpha.shape[1], cx + 2)):
                                if alpha[ny, nx] and not visited[ny, nx]:
                                    visited[ny, nx] = True
                                    stack.append((ny, nx))
                    comps.append(cnt)
        comps.sort(reverse=True)
        large_detached = [c for c in comps[1:] if c > 8]
        assert not large_detached, (
            f"{bid}: detached floating component(s) >8px detected: {large_detached} (all={comps})"
        )


def main() -> None:
    new_parts = author_c66_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])
    buildings = build_20_mines_industry_buildings()
    verify_strict_cat66_contracts(buildings, lib)
    pack_doc = emit_pack_outputs(
        PACK_SLUG,
        PACK_TITLE,
        OUT_DIR,
        buildings,
        lib,
        featured_gif_index=0,
    )
    summary = [
        f"{i+1:02d}. {b['id']} ({b['width']}x{b['height']}, {b['tier']}, {b['cat']})"
        for i, b in enumerate(pack_doc["buildings"])
    ]
    print(
        f"[{PACK_SLUG}] OK: new_parts={len(new_parts)}, types={pack_doc['typesCount']}, "
        f"unique2LayerTiles={pack_doc['unique2LayerTiles']}, pv={pack_doc['pvErrors']}, "
        f"overlap={pack_doc['overlapErrors']}\n  " + "\n  ".join(summary)
    )


if __name__ == "__main__":
    main()
