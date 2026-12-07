#!/usr/bin/env python3
"""Category 47 (`cat47_artisan_workshops_20` — 장인 길드 공방·대장간·가마·아틀리에 20종) Builder.

Built strictly to the `building-gen-v2` 2-Layer Modular & Spatial Depth Laws (SD1~SD5)
and Anti-Prosecutor Zero-Defect Rules:
  - 6 brand-new crisp 16px signature parts (`c47_*`) verified via `save_verified_part`
    (`pv=0`, `av=0`, `#000000=0px`, material-tinted dark outlines).
  - 20 genuinely diverse artisan workshops (`cat: "town"`, canonical `interior` kinds
    strictly from `smithy`, `workshop`, `pottery`, `carpentry`, `printer`, `shop`, `warehouse`):
      01. `c47_village_horseshoe_blacksmith`   — 편자·화덕 마을 대장간 (11x8)
      02. `c47_silversmith_goldsmith_atelier`  — 금은세공·보석 아틀리에 (10x9)
      03. `c47_cooperage_barrel_workshop`      — 오크통·술통 통장이 공방 (12x8)
      04. `c47_wagon_wheelwright_shed`         — 마차·수레바퀴 목공소 (11x9)
      05. `c47_murano_glassblower_furnace`     — 무라노식 유리 용해로 세공소 (11x9)
      06. `c47_terracotta_pottery_kiln_studio` — 테라코타 도예·가마 스튜디오 (11x9)
      07. `c47_riverside_leather_tannery`      — 강변 무두질·가죽 공방 (11x8)
      08. `c47_mechanical_loom_weavers_hall`   — 기계식 베틀·방직 길드홀 (13x9)
      09. `c47_indigo_crimson_dyeworks`        — 쪽빛·진홍 염색 공방 (11x9)
      10. `c47_stonemason_carvers_yard`        — 석공·석재 조각 야적장 (11x8)
      11. `c47_cathedral_bell_foundry`         — 대성당 범종·청동 주조소 (12x10)
      12. `c47_illuminated_bookbindery`        — 채식필사·가죽 제본 공방 (10x9)
      13. `c47_movable_type_print_shop`        — 금속활자·활판 인쇄소 (11x9)
      14. `c47_brass_clockwork_tinker_lab`     — 황동 태엽·정밀기계 공방 (11x10)
      15. `c47_bowyer_fletcher_timber_shop`    — 활·화살 제작 목공방 (11x8)
      16. `c47_hemp_ropemaker_shed`            — 삼줄·밧줄 제승 작업장 (13x7)
      17. `c47_tallow_soapboiler_works`        — 수지·양초·비누 가마 작업소 (10x8)
      18. `c47_master_cabinetmaker_joinery`    — 명장 가구·짜맞춤 목공방 (11x9)
      19. `c47_marble_sculptor_skylight_studio`— 대리석 조각가 천창 아틀리에 (11x9)
      20. `c47_lacquer_gilding_guildhall`      — 옻칠·금박 공예 대길드관 (14x10)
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
    UnifiedPartLibrary,
    emit_pack_outputs,
    pal_color,
    save_verified_part,
)

PACK_SLUG = "cat47_artisan_workshops_20"
PACK_TITLE = "장인 길드 공방·대장간·가마·아틀리에 20종"
OUT_DIR = REPO_ROOT / "tiledata/beodeul-city/bgen-v1/catalog100" / PACK_SLUG
PARTS_DIR = OUT_DIR / "parts"

ALLOWED_INTERIORS = {
    "smithy",
    "workshop",
    "pottery",
    "carpentry",
    "printer",
    "shop",
    "warehouse",
}

# =============================================================================
# LOCKED 91-COLOR BEODEUL CITY PALETTE SWATCHES (`beodeul-city.json`, 0px #000000)
# =============================================================================

# Warm dark material outlines (ZERO #000000)
K0 = pal_color("#130d06")
K1 = pal_color("#1e150a")
K2 = pal_color("#22150c")

# Iron / Slate / Basalt / Marble Greys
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
S_CRM = pal_color("#dee0dd")
S_WHT = pal_color("#f7fdff")

# Warm Plaster / Limestone
P0 = pal_color("#867972")
P1 = pal_color("#9a8c81")
P2 = pal_color("#b1a094")
P3 = pal_color("#c8b5a8")
P4 = pal_color("#e5d4c3")
P5 = pal_color("#ebd5c5")
P6 = pal_color("#f4ddcc")

# Cobalt / Indigo / Glass
B_DK0 = pal_color("#071528")
B_DK1 = pal_color("#201e45")
B_SLT = pal_color("#212d42")
B_IND0 = pal_color("#2e2b66")
B_IND1 = pal_color("#524cb1")
B_IND2 = pal_color("#5650b5")
B_GLS = pal_color("#cbc6e5")
B_GLS_HI = pal_color("#ccc7e6")

# Brick / Crimson / Ruby / Fire
R_DK0 = pal_color("#341826")
R_DK1 = pal_color("#502120")
R_BRG = pal_color("#6b2c2b")
R_MD0 = pal_color("#793130")
R_MD1 = pal_color("#8a3837")
R_HI0 = pal_color("#923b3a")
R_VIV = pal_color("#a40100")
R_PNK = pal_color("#e0cbcb")
R_ROS = pal_color("#e8d2d2")

# Oxidized Copper Teal & Emerald Glass
T_DK = pal_color("#374243")
T_HI = pal_color("#3fa2ae")
G_DK = pal_color("#3f723e")
G_MD = pal_color("#729c44")
G_HI = pal_color("#8bb14e")

# Seasoned Oak / Bronze / Brass / Molten Gold
W0 = pal_color("#22150c")
W1 = pal_color("#312210")
W2 = pal_color("#452a17")
W3 = pal_color("#573921")
W4 = pal_color("#653f23")
W5 = pal_color("#744c2a")
W6 = pal_color("#885a26")
W7 = pal_color("#9b5d2b")
W8 = pal_color("#ae6930")
W_BRZ = pal_color("#ba7033")
W_AMB = pal_color("#c97a33")
W_HI = pal_color("#c69250")
GOLD = pal_color("#fbc10d")
GOLD_LT = pal_color("#f0df97")

COMMON_TAGS = [
    "버들항",
    "장인공방",
    "공방",
    "작업장",
    "장인길드",
    "아틀리에",
    "제작소",
    "beodeul",
    "artisan",
    "workshop",
    "craft",
    "guild",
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

    def to_overlay_image(self) -> Image.Image:
        for ty in range(self.ht):
            for tx in range(self.wt):
                sub = self.arr[ty * 16 : (ty + 1) * 16, tx * 16 : (tx + 1) * 16, 3]
                if bool((sub == 255).all()):
                    self.arr[ty * 16, tx * 16] = (0, 0, 0, 0)
        return Image.fromarray(self.arr, mode="RGBA")


def _paint_cobble_apron(cv: GridCanvas, x0: int, x1: int, y_bot: int) -> None:
    """Grounded 3px dark stone cobble apron with transparent bevel corners."""
    cv.hline(x0 + 2, x1 - 2, y_bot, K1)
    for x in range(x0 + 1, x1):
        cv.px(x, y_bot - 1, I0 if (x % 5 == 0) else I2)
    for x in range(x0 + 2, x1 - 1):
        cv.px(x, y_bot - 2, I1 if ((x + 2) % 5 == 0) else (I5 if x % 2 == 0 else I3))


# =============================================================================
# PART A — AUTHOR 6 SIGNATURE ARTISAN PARTS (`c47_*`)
# =============================================================================


def _build_c47_addon_wheel_rack_2x2() -> Image.Image:
    """`2x2` (`32x32`) Outdoor oak A-frame wagon-wheel rack with two iron-rimmed spoked wheels."""
    cv = GridCanvas(2, 2)
    _paint_cobble_apron(cv, 1, 30, 31)

    # Rear timber A-frame rack posts & horizontal rail (`x=3..28, y=9..29`)
    for px0 in (4, 26):
        cv.vline(px0, 9, 29, W6)
        cv.vline(px0 + 1, 9, 29, W2)
        cv.hline(px0 - 1, px0 + 2, 29, I2)
    cv.hline(3, 28, 12, W_HI)
    cv.hline(3, 28, 13, W4)
    cv.hline(3, 28, 24, W5)
    cv.hline(3, 28, 25, W1)

    def draw_wheel(cx: float, cy: float, r_out: float, bright: bool) -> None:
        r_wood = r_out - 1.15
        r_in = r_out - 2.45
        x0, x1 = int(cx - r_out - 1), int(cx + r_out + 1)
        y0, y1 = int(cy - r_out - 1), int(cy + r_out + 1)
        # 8 radial oak spokes
        for sp_deg in range(0, 360, 45):
            rad = math.radians(sp_deg)
            for step in range(2, int(r_in * 2) + 1):
                d = step * 0.5
                sx = int(round(cx + d * math.cos(rad)))
                sy = int(round(cy + d * math.sin(rad)))
                cv.px(sx, sy, W_HI if (bright and sy < cy) else (W6 if bright else W3))
        # Outer forged iron tire + oak felloe rim + brass-banded hub
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                d = math.hypot(x - cx, y - cy)
                if r_wood < d <= r_out:
                    cv.px(x, y, I7 if (bright and (x + y) < cx + cy) else (I3 if bright else I0))
                elif r_in < d <= r_wood:
                    cv.px(x, y, GOLD_LT if (bright and y < cy - 2) else (W8 if bright else W4))
                elif d <= 2.3:
                    if d <= 1.0:
                        cv.px(x, y, K0)
                    else:
                        cv.px(x, y, GOLD if bright else W6)

    # Rear wheel (`cx=19.5, cy=17.5`) + overlapping front wheel (`cx=11.5, cy=19.0`)
    draw_wheel(19.5, 17.5, 8.2, bright=False)
    draw_wheel(11.5, 19.0, 8.6, bright=True)

    # Leaning wheelwright's spoke-mallet on right (`x=25..29, y=18..29`)
    for i in range(9):
        cv.px(26 + (i // 4), 20 + i, W_HI)
    cv.rect(24, 18, 28, 20, W5)
    cv.hline(24, 28, 18, I7)
    cv.hline(24, 28, 20, W1)

    return cv.to_overlay_image()


def _build_c47_win_glass_furnace_2w() -> Image.Image:
    """`2x2` (`32x32`) Glowing Murano glassblower glory-hole furnace arch window + blown glass flasks."""
    cv = GridCanvas(2, 2)

    # 1px south/east drop shadow on host wall (`x=4..29, y=29` & `x=29, y=7..29`)
    cv.hline(4, 29, 29, I0)
    cv.vline(29, 7, 29, I0)

    # Molded basalt & refractory crimson-brick arched surround (`x=3..28, y=2..28`)
    for y in range(2, 26):
        for x in range(3, 29):
            if y < 9:
                dx = x - 15.5
                dy = (y - 9.0) * 1.45
                r = math.hypot(dx, dy)
                if r > 12.8:
                    continue
                if r >= 11.2:
                    cv.px(x, y, I7 if dx < 0 else I1)
                elif r >= 9.2:
                    brick_alt = ((x + y) % 3 == 0)
                    cv.px(x, y, R_HI0 if (dx < 0 and not brick_alt) else (R_MD0 if not brick_alt else R_DK1))
                else:
                    cv.px(x, y, R_DK0)
            else:
                if x in (3, 28):
                    cv.px(x, y, I7 if x == 3 else I1)
                elif x in (4, 5, 26, 27):
                    course = (y // 3 + x) % 2
                    cv.px(x, y, R_HI0 if (x < 10 and course == 0) else (R_MD0 if course == 0 else R_BRG))
                else:
                    cv.px(x, y, R_DK0)

    # Wrought-iron furnace tie-rod across arch springline (`y=10`)
    cv.hline(3, 28, 10, I2)
    cv.px(4, 10, I8)
    cv.px(27, 10, I8)

    # Roaring white-hot -> gold -> amber -> crimson glory-hole molten crucible (`x=7..24, y=11..24`)
    for y in range(11, 25):
        for x in range(7, 25):
            dx = (x - 15.5) / 8.5
            dy = (y - 18.5) / 6.8
            d = math.hypot(dx, dy)
            if d <= 0.34:
                cv.px(x, y, S_WHT)
            elif d <= 0.56:
                cv.px(x, y, GOLD_LT)
            elif d <= 0.78:
                cv.px(x, y, GOLD)
            elif d <= 0.98:
                cv.px(x, y, W_AMB)
            elif d <= 1.15:
                cv.px(x, y, R_VIV)
            else:
                cv.px(x, y, R_DK1)

    # Dressed limestone cooling sill (`x=2..29, y=25..28`)
    cv.hline(2, 29, 25, S_CRM)
    cv.hline(2, 29, 26, P3)
    cv.hline(2, 29, 27, I5)
    cv.hline(3, 29, 28, I1)

    # Three jewel-toned Murano blown-glass vessels cooling on sill:
    # 1) Cobalt amphora (`x=8..10, y=21..25`)
    cv.vline(9, 21, 22, B_GLS_HI)
    cv.rect(8, 23, 10, 25, B_IND2)
    cv.px(8, 23, S_WHT)
    # 2) Emerald glass carafe (`x=15..17, y=20..25`)
    cv.vline(16, 20, 22, G_HI)
    cv.rect(15, 22, 17, 25, G_MD)
    cv.px(15, 22, S_WHT)
    cv.px(17, 24, G_DK)
    # 3) Ruby glass goblet (`x=21..23, y=22..25`)
    cv.rect(21, 22, 23, 24, R_HI0)
    cv.px(21, 22, R_ROS)
    cv.px(22, 25, GOLD_LT)

    return cv.to_overlay_image()


def _build_c47_crown_bell_hoist_2x2() -> Image.Image:
    """`2x2` (`32x32`) Heavy oak & wrought-iron foundry gantry suspending a newly-cast bronze bell."""
    cv = GridCanvas(2, 2)

    # Molded stone & iron roof/yard curb (`x=3..28, y=26..30`)
    cv.hline(4, 29, 30, I0)
    cv.rect(3, 26, 28, 29, I3)
    cv.hline(3, 28, 26, S_CRM)
    cv.hline(3, 28, 29, I1)

    # Twin braced oak gantry uprights (`x=5..7` and `x=24..26`, `y=4..26`) + top crossbeam (`y=3..5`)
    for ux in (5, 24):
        cv.vline(ux, 4, 26, W_HI)
        cv.vline(ux + 1, 4, 26, W5)
        cv.vline(ux + 2, 4, 26, W1)
    # Diagonal knee braces (`y=6..10`)
    for i in range(4):
        cv.px(8 + i, 9 - i, W6)
        cv.px(23 - i, 9 - i, W4)
    # Heavy oak & bolted iron head-beam (`x=3..28, y=3..5`)
    cv.hline(3, 28, 3, GOLD_LT)
    cv.hline(3, 28, 4, W6)
    cv.hline(3, 28, 5, W1)
    for rx in (6, 15, 16, 25):
        cv.px(rx, 4, I8)

    # Iron pulley sheave & hoist chain (`x=14..17, y=2..10`)
    cv.rect(14, 2, 17, 4, I6)
    cv.px(15, 2, S_WHT)
    cv.vline(15, 6, 10, I7)
    cv.vline(16, 6, 10, I1)

    # Gleaming newly-cast Golden-Bronze Cathedral Bell (`x=9..22, y=10..23`)
    # Crown cannons (`x=13..18, y=10..11`)
    cv.rect(13, 10, 18, 11, W8)
    cv.hline(14, 16, 10, GOLD_LT)
    for y in range(12, 23):
        flare = 0
        if y >= 21:
            flare = 3
        elif y >= 19:
            flare = 2
        elif y >= 16:
            flare = 1
        xl = 12 - flare
        xr = 19 + flare
        for x in range(xl, xr + 1):
            if x == xl:
                col = GOLD_LT
            elif x <= xl + 2:
                col = S_WHT if y in (14, 15) and x == xl + 1 else GOLD
            elif x <= 16:
                col = GOLD if y == 21 else W_AMB
            elif x < xr:
                col = W8 if y != 17 else GOLD
            else:
                col = W2
            cv.px(x, y, col)
    # Inscribed decorative band at waist (`y=15`) + dark under-rim cavity & iron clapper (`y=23..24`)
    cv.hline(12, 19, 15, GOLD_LT)
    cv.hline(10, 21, 23, W1)
    cv.rect(15, 23, 16, 24, GOLD)
    cv.px(15, 24, S_WHT)

    return cv.to_overlay_image()


def _build_c47_addon_dye_barrels_2x1() -> Image.Image:
    """`2x1` (`32x16`) Trio of iron-hooped oak dye barrels (indigo, crimson, saffron) + draped swatch."""
    cv = GridCanvas(2, 1)
    cv.hline(2, 29, 15, K1)

    def draw_barrel(
        x0: int,
        y_top: int,
        dye_dk: tuple,
        dye_mid: tuple,
        dye_hi: tuple,
        swatch_col: tuple | None = None,
    ) -> None:
        # Stave body (`x0..x0+8, y=y_top+2..14`)
        for y in range(y_top + 2, 15):
            for x in range(x0, x0 + 9):
                if y in (y_top + 4, 12):
                    col = I7 if x < x0 + 4 else I1  # forged iron hoops
                elif x <= x0 + 1:
                    col = W_HI
                elif x <= x0 + 4:
                    col = W6
                elif x <= x0 + 6:
                    col = W4
                else:
                    col = W1
                cv.px(x, y, col)
        # 3/4 rim & vivid dye bath (`y_top..y_top+2`)
        cv.hline(x0 + 1, x0 + 7, y_top, W_HI)
        cv.hline(x0 + 1, x0 + 7, y_top + 1, dye_mid)
        cv.hline(x0 + 2, x0 + 5, y_top + 1, dye_hi)
        cv.px(x0 + 7, y_top + 1, dye_dk)
        cv.hline(x0 + 1, x0 + 7, y_top + 2, dye_dk)
        # Optional wet dyed cloth swatch draped over front stave
        if swatch_col is not None:
            cv.rect(x0 + 3, y_top + 2, x0 + 5, 11, swatch_col)
            cv.vline(x0 + 3, y_top + 2, 10, dye_hi)
            cv.hline(x0 + 3, x0 + 5, 11, GOLD_LT)

    # Stirring wooden paddle in left indigo vat (`x=8..9, y=1..4`)
    cv.vline(8, 1, 4, GOLD_LT)
    cv.vline(9, 1, 4, W5)

    # Left: Royal Indigo (`x=2..10`), Center: Vivid Crimson (`x=11..19`), Right: Saffron Gold (`x=21..29`)
    draw_barrel(2, 4, B_IND0, B_IND2, B_GLS_HI, swatch_col=B_IND1)
    draw_barrel(11, 3, R_DK1, R_VIV, R_ROS, swatch_col=R_HI0)
    draw_barrel(21, 5, W7, GOLD, GOLD_LT, swatch_col=None)

    return cv.to_overlay_image()


def _build_c47_addon_marble_bust_yard_2x2() -> Image.Image:
    """`2x2` (`32x32`) Carved white Carrara-marble classical bust on pedestal + rough quarry block & tools."""
    cv = GridCanvas(2, 2)
    _paint_cobble_apron(cv, 1, 30, 31)

    # 1) Left Molded Ashlar Plinth (`x=3..14, y=18..29`)
    cv.rect(4, 19, 13, 28, I8)
    cv.hline(3, 14, 18, S_WHT)
    cv.hline(3, 14, 19, S_CRM)
    cv.hline(3, 14, 28, I4)
    cv.hline(3, 14, 29, I1)
    cv.vline(4, 19, 28, S_CRM)
    cv.vline(13, 19, 28, I5)
    cv.rect(6, 21, 11, 26, I9)  # recessed plinth panel

    # Classical Carved White-Marble Bust (`x=5..12, y=5..17`)
    # Socle foot (`x=7..10, y=16..17`)
    cv.hline(7, 10, 17, I6)
    cv.hline(8, 9, 16, I8)
    # Draped classical shoulders & toga folds (`x=5..12, y=12..15`)
    cv.rect(5, 12, 12, 15, S_CRM)
    cv.hline(6, 10, 12, S_WHT)
    cv.vline(5, 13, 15, S_WHT)
    cv.vline(12, 13, 15, I6)
    cv.px(8, 13, I7)
    cv.px(9, 14, I7)
    # Neck & sculpted head (`x=7..10, y=5..11`)
    cv.rect(8, 10, 9, 11, I9)
    cv.rect(7, 6, 10, 9, S_CRM)
    cv.hline(7, 9, 5, S_WHT)
    cv.vline(7, 6, 9, S_WHT)
    cv.vline(10, 6, 9, I7)
    cv.px(9, 7, I5)  # subtle classical eye-brow shadow

    # 2) Right Rough-Hewn Stepped Quarry Marble Block (`x=17..28, y=16..29`)
    cv.rect(17, 19, 28, 29, I9)
    cv.rect(18, 16, 25, 19, S_CRM)
    cv.hline(18, 25, 16, S_WHT)
    cv.vline(17, 19, 28, S_WHT)
    cv.vline(28, 19, 29, I4)
    cv.hline(17, 28, 29, I1)
    # Chisel Point + Round Wooden Sculptor's Mallet resting atop block (`x=19..27, y=14..18`)
    cv.hline(19, 22, 15, S_WHT)  # steel chisel blade
    cv.hline(20, 22, 16, I3)
    cv.rect(24, 14, 27, 16, GOLD_LT)  # mallet head
    cv.hline(24, 27, 16, W6)
    cv.vline(26, 17, 19, W4)
    # Scattered white marble chips on yard stones
    for cx, cy in ((15, 28), (16, 29), (29, 28)):
        cv.px(cx, cy, S_WHT)

    return cv.to_overlay_image()


def _build_c47_chimney_press_cowl_1x2() -> Image.Image:
    """`1x2` (`16x32`) Brick flue & oxidized-copper hooded rotary draft cowl for printshop/bindery."""
    cv = GridCanvas(1, 2)

    # Stepped stone/lead roof flashing base (`x=2..13, y=25..30`) + east shadow
    cv.hline(3, 14, 30, I0)
    cv.rect(2, 26, 13, 29, I3)
    cv.hline(2, 13, 25, I8)
    cv.hline(2, 13, 29, I1)

    # Riveted Flemish crimson-brick flue shaft (`x=4..11, y=14..25`)
    for y in range(14, 26):
        is_band = y in (18, 23)
        for x in range(4, 12):
            if is_band:
                col = I7 if x < 8 else I1
            elif x == 4:
                col = R_HI0
            elif x <= 7:
                col = R_MD1 if (x + y) % 2 == 0 else R_MD0
            elif x <= 9:
                col = R_BRG
            else:
                col = R_DK1
            cv.px(x, y, col)

    # Oxidized copper-teal rotary draft cowl hood (`x=3..12, y=5..13`) + brass wind vane (`y=1..4`)
    cv.hline(3, 12, 13, I0)
    cv.rect(3, 7, 12, 12, T_DK)
    cv.vline(3, 7, 12, T_HI)
    cv.vline(4, 7, 12, T_HI)
    cv.vline(11, 7, 12, I1)
    cv.vline(12, 7, 12, B_DK0)
    # Warm amber draft throat glow inside cowl mouth (`x=6..10, y=9..11`)
    cv.rect(6, 9, 10, 11, W2)
    cv.hline(7, 9, 10, GOLD)
    cv.px(8, 9, GOLD_LT)
    # Conical copper cap (`y=5..6`) + gleaming brass directional weather-vane (`y=1..4`)
    cv.hline(3, 12, 6, T_HI)
    cv.hline(5, 10, 5, S_CRM)
    cv.vline(7, 1, 4, GOLD_LT)
    cv.vline(8, 2, 4, W8)
    cv.hline(5, 11, 2, GOLD)
    cv.px(11, 1, GOLD_LT)
    cv.px(11, 3, GOLD)

    return cv.to_overlay_image()


def author_c47_parts() -> list[Path]:
    """Generate and strictly verify all 6 `c47_*` artisan signature parts."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    specs: list[tuple[str, Image.Image]] = [
        ("c47_addon_wheel_rack_2x2.png", _build_c47_addon_wheel_rack_2x2()),
        ("c47_win_glass_furnace_2w.png", _build_c47_win_glass_furnace_2w()),
        ("c47_crown_bell_hoist_2x2.png", _build_c47_crown_bell_hoist_2x2()),
        ("c47_addon_dye_barrels_2x1.png", _build_c47_addon_dye_barrels_2x1()),
        ("c47_addon_marble_bust_yard_2x2.png", _build_c47_addon_marble_bust_yard_2x2()),
        ("c47_chimney_press_cowl_1x2.png", _build_c47_chimney_press_cowl_1x2()),
    ]
    return [save_verified_part(im, PARTS_DIR / fname) for fname, im in specs]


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
    """Stamp a `w x h` (`h >= 3` -> >=16px shaded interior roof deck!) stone/marble/brick parapet flat roof."""
    assert w >= 3 and h >= 3, f"Flat roof must be >=3x3 for >=16px deck visibility (got {w}x{h})"
    x1 = x0 + w - 1
    y1 = y0 + h - 1
    n_var = len(slab_variants)
    if coping == "marble":
        n_mid, s_mid = "c19_parapet_marble_n", "c19_parapet_marble_s"
    elif coping == "brick":
        n_mid, s_mid = "c25_brick_parapet_n", "c25_brick_parapet_s"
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
# PART C — ASSEMBLE 20 DISTINCT ARTISAN WORKSHOPS (`cat: "town"`)
# =============================================================================


def build_20_artisan_workshops() -> list[dict[str, Any]]:
    slate_tiles = ("c11_slab_slate_a", "c11_slab_slate_b")
    stone_tiles = ("c11_slab_stone_a", "c11_slab_stone_b")
    copper_tiles = ("c12_roof_copper_flat_a", "c12_roof_copper_flat_b")
    timber_tiles = ("c12_roof_timber_flat_a", "c12_roof_timber_flat_b")
    cobble_tiles = ("rd_cobble_deck_mA", "rd_cobble_deck_mC", "rd_cobble_deck_mB", "rd_cobble_deck_mD")
    iron_tiles = ("c16_slab_foundry_iron_a", "c11_slab_slate_b")
    marble_tiles = ("c17_slab_marble_a", "c17_slab_marble_b")
    shingle_tiles = ("c31_roof_stone_shingle_a", "c31_roof_stone_shingle_b")
    flemish_tiles = ("c23_slab_flemish_brick_a", "c23_slab_flemish_brick_b")

    buildings: list[dict[str, Any]] = []

    # -------------------------------------------------------------------------
    # 01. Village Horseshoe Blacksmith (`11x8`, large)
    #     Left-Forward 7w Terracotta-Hip Forge House (`x=0..6`, baseline `y=7`)
    #     + Right-Recessed 4w Covered Timber Shoeing Veranda (`x=7..10`, baseline `y=6`, -1 north)
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c47_village_horseshoe_blacksmith",
        "name": "편자·화덕 마을 대장간",
        "enName": "Village Horseshoe Blacksmith",
        "description": "활활 타오르는 석탄 화덕 아케이드와 묵직한 벽돌 굴뚝을 갖춘 좌측 테라코타 본채 옆으로, 1칸 물러선 우측 목조 처마 아래 야외 모루·말발굽 편자 작업장과 여물통이 자리한 마을 대장간.",
        "cat": "town",
        "interior": ["smithy", "workshop"],
        "tags": [
            *COMMON_TAGS,
            "대장간", "편자", "말발굽", "화덕", "모루", "철공소", "무기수리",
            "blacksmith", "horseshoe", "farrier", "smithy", "forge", "anvil",
        ],
        "width": 11,
        "height": 8,
        "stamps": [
            {"part": "tc_wall_stone1f_mA", "x": 6, "y": 5},
            # Right-Recessed 4w Timber Shoeing Shed (`x=7..10`, baseline `y=6`, 1 tile north)
            {
                "macro": "band_span", "x": 7, "y": 4, "w": 4,
                "left": "lf_wall_frieze_mA", "mids": ["lf_wall_frieze_mB"], "right": "lf_wall_frieze_r",
            },
            {
                "macro": "wall_span", "x": 7, "y": 5, "w": 4,
                "left": "lf_wall_plaster1f_mA", "mids": ["lf_wall_plaster1f_mB"], "right": "lf_wall_plaster1f_r",
            },
            {"part": "lf_veranda_roof_l", "x": 7, "y": 3},
            {"part": "lf_veranda_roof_mA", "x": 8, "y": 3},
            {"part": "lf_veranda_roof_mB", "x": 9, "y": 3},
            {"part": "lf_veranda_roof_r", "x": 10, "y": 3},
            {"part": "lf_veranda_post_r", "x": 10, "y": 4},
            {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 5},
            {"part": "c04_addon_anvil_forge_2x2", "x": 7, "y": 5},
            {"part": "c27_sign_crossed_glaives_1x1", "x": 9, "y": 5},
            {"part": "c10_addon_water_trough_2x1", "x": 9, "y": 6},
            # Left-Forward 7w Terracotta-Hip Forge House (`x=0..6`, baseline `y=7`)
            {"part": "c04_chimney_smokestack_2x2", "x": 1, "y": 1},
            {
                "macro": "ridge_span", "x": 0, "y": 2, "w": 7,
                "left": "tc_roof_hip_l", "mids": ["tc_roof_hip_mA", "tc_roof_hip_mB"], "right": "tc_roof_hip_r",
            },
            {"part": "ci_dormer_terracotta_2x2", "x": 4, "y": 2},
            {
                "macro": "band_span", "x": 0, "y": 5, "w": 7,
                "left": "tc_band_oak_l", "mids": ["tc_band_oak_m"], "right": "tc_band_oak_r",
            },
            {
                "macro": "wall_span", "x": 0, "y": 6, "w": 7,
                "left": "tc_wall_stone1f_l", "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"], "right": "tc_wall_stone1f_r",
            },
            {"part": "tc_arcade_forge_bay", "x": 0, "y": 6},
            {"part": "cavity_arch_2x2", "x": 4, "y": 6},
            {"part": "c04_sign_smithy_1x1", "x": 6, "y": 6},
        ],
        "doorEvents": [_door_arch_iron(4, 6)],
    })

    # -------------------------------------------------------------------------
    # 02. Fine Silversmith & Goldsmith Atelier (`10x9`, large)
    #     Left-Recessed 4w Granite Assay Vault (`x=0..3`, baseline `y=7`, -1 north)
    #     + Right-Forward 2F Ashlar & Copper Flat-Roof Atelier (`x=4..9`, baseline `y=8`)
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c47_silversmith_goldsmith_atelier",
        "name": "금은세공·보석 아틀리에",
        "enName": "Fine Silversmith & Goldsmith Atelier",
        "description": "청록 동판 평지붕과 유리 채광 큐폴라, 보석 진열창과 금괴·보석상 간판을 단 우측 2층 세공 아틀리에 옆에 쇠창살 시금(試金) 금고실이 1칸 물러선 금은세공 공방.",
        "cat": "town",
        "interior": ["smithy", "shop", "workshop"],
        "tags": [
            *COMMON_TAGS,
            "금은세공", "금세공", "은세공", "보석세공", "보석상", "세공소", "금고",
            "silversmith", "goldsmith", "jeweler", "bullion", "assay", "atelier",
        ],
        "width": 10,
        "height": 9,
        "stamps": [
            {"part": "sl_wall_ashlar_mA", "x": 4, "y": 4},
            {"part": "sl_wall_plinth_m", "x": 4, "y": 6},
            # Left-Recessed 4w Assay & Smelting Vault (`x=0..3`, baseline `y=7`)
            {"part": "cg_chimney_alchemist_flue", "x": 1, "y": 1},
            *_flat_parapet_deck(0, 2, 5, 3, copper_tiles, west_parapet=True, east_parapet=False),
            {
                "macro": "band_span", "x": 0, "y": 5, "w": 5,
                "left": "sl_band_cornice_l", "mids": ["sl_band_cornice_m"], "right": "sl_band_cornice_m",
            },
            {
                "macro": "wall_span", "x": 0, "y": 6, "w": 5,
                "left": "cf_wall_granite_pl", "mids": ["cf_wall_granite_pmA", "cf_wall_granite_pmB"], "right": "cf_wall_granite_pmB",
            },
            {"part": "c09_win_prison_bars_2w", "x": 1, "y": 6},
            {"part": "c16_sign_mint_ingot_1x1", "x": 3, "y": 6},
            {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 3},
            {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 5},
            # Right-Forward 6w 2F Noble Limestone & Copper Flat-Roof Atelier (`x=4..9`, baseline `y=8`)
            *_flat_parapet_deck(4, 1, 6, 3, copper_tiles),
            {"part": "c12_roof_lantern_cupola_2x2", "x": 6, "y": 1},
            {
                "macro": "wall_span", "x": 4, "y": 4, "w": 6,
                "left": "sl_wall_ashlar_l", "mids": ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"], "right": "sl_wall_ashlar_r",
            },
            {"part": "sl_win_noble_shutter", "x": 5, "y": 4},
            {"part": "sl_win_noble_shutter", "x": 7, "y": 4},
            {
                "macro": "band_span", "x": 4, "y": 6, "w": 6,
                "left": "sl_band_cornice_l", "mids": ["sl_band_cornice_m"], "right": "sl_band_cornice_r",
            },
            {
                "macro": "wall_span", "x": 4, "y": 7, "w": 6,
                "left": "sl_wall_plinth_l", "mids": ["sl_wall_plinth_m"], "right": "sl_wall_plinth_r",
            },
            {"part": "c02_sign_jeweler_1x1", "x": 4, "y": 7},
            {"part": "cavity_arch_2x2", "x": 5, "y": 7},
            {"part": "c02_win_jeweler_display_2w", "x": 7, "y": 7},
            {"part": "addon_lantern_lit", "x": 9, "y": 7},
        ],
        "doorEvents": [_door_arch_iron(5, 7)],
    })

    # -------------------------------------------------------------------------
    # 03. Barrel-Maker's Cooperage (`12x8`, large)
    #     Left-Recessed 2w Barrel Lean-To (`x=0..1`, baseline `y=6`)
    #     + Center-Forward 7w Weathered-Timber Clapboard Cooperage (`x=2..8`, baseline `y=7`)
    #     + Right-Recessed 3w Cask Shelter Yard (`x=9..11`, baseline `y=6`)
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c47_cooperage_barrel_workshop",
        "name": "오크통·술통 통장이 공방",
        "enName": "Barrel-Maker's Cooperage",
        "description": "다락 도르래 창과 술통 간판을 단 풍화 목재 통장이 본동 좌측에 오크통 가섭지붕을 달고, 우측에 1칸 물러선 술통 보관 쉘터와 통나무 자재장을 거느린 오크통 제작소.",
        "cat": "town",
        "interior": ["carpentry", "workshop", "warehouse"],
        "tags": [
            *COMMON_TAGS,
            "통장이", "오크통", "술통", "나무통", "목공소", "양조통",
            "cooperage", "cooper", "barrel-maker", "cask", "staves", "carpentry",
        ],
        "width": 12,
        "height": 8,
        "stamps": [
            {"part": "wt_wall_cobble1f_mA", "x": 2, "y": 5},
            {"part": "wt_wall_cobble1f_mA", "x": 8, "y": 5},
            # Left-Recessed 2w Covered Barrel Lean-To (`x=0..1`, baseline `y=6`)
            {
                "macro": "wall_span", "x": 0, "y": 5, "w": 3,
                "left": "wt_wall_cobble1f_l", "mids": ["wt_wall_cobble1f_mA"], "right": "wt_wall_cobble1f_mB",
            },
            {"part": "lf_leanto_roof_l_2w", "x": 0, "y": 2},
            {"part": "lf_leanto_barrels_l_2w", "x": 0, "y": 5},
            {"part": "c12_ao_seam_left_1x3", "x": 1, "y": 4},
            # Right-Recessed 3w Flat-Timber Stave Annex & Cask Shelter (`x=9..11`, baseline `y=6`)
            *_flat_parapet_deck(8, 2, 4, 3, timber_tiles, west_parapet=False, east_parapet=True),
            {
                "macro": "wall_span", "x": 8, "y": 5, "w": 4,
                "left": "wt_wall_cobble1f_mA", "mids": ["wt_wall_cobble1f_mB"], "right": "wt_wall_cobble1f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 5},
            {"part": "c38_addon_cask_barrel_shelter_2x2", "x": 10, "y": 5},
            # Center-Forward 7w Weathered-Timber Cooperage (`x=2..8`, baseline `y=7`)
            {"part": "wt_chimney_stone_2x2", "x": 3, "y": 0},
            {
                "macro": "ridge_span", "x": 2, "y": 1, "w": 7,
                "left": "wt_roof_l", "mids": ["wt_roof_mA", "wt_roof_mB", "wt_roof_mA"], "right": "wt_roof_r",
            },
            {"part": "lf_dormer_pointed_2w", "x": 5, "y": 1},
            {
                "macro": "wall_span", "x": 2, "y": 4, "w": 7,
                "left": "wt_wall_clap2f_l", "mids": ["wt_wall_clap2f_mA", "wt_wall_clap2f_mB"], "right": "wt_wall_clap2f_r",
            },
            {"part": "wt_win_net_shutter_2w", "x": 3, "y": 4},
            {"part": "c38_win_hayloft_hoist_2x2", "x": 6, "y": 4},
            {
                "macro": "wall_span", "x": 2, "y": 6, "w": 7,
                "left": "wt_wall_cobble1f_l", "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"], "right": "wt_wall_cobble1f_r",
            },
            {"part": "c03_sign_wine_cask_1x1", "x": 2, "y": 6},
            {"part": "cavity_double_2x2", "x": 3, "y": 6},
            {"part": "wt_win_timber_lit_2w", "x": 5, "y": 6},
            {"part": "c03_addon_keg_rack_2x1", "x": 7, "y": 7},
        ],
        "doorEvents": [_door_double_oak(3, 6)],
    })

    # -------------------------------------------------------------------------
    # 04. Wagon & Wheelwright Shed (`11x9`, large)
    #     L-Plan: Left-Forward 5w Wood Front-Gable Shop (`x=0..4`, baseline `y=8`)
    #     + Right-Recessed 6w Flat-Timber Open Carriage Shed (`x=5..10`, baseline `y=6`, -2 north!)
    #     with Paved Wheel Yard (`y=7..8`) & `c47_addon_wheel_rack_2x2`!
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c47_wagon_wheelwright_shed",
        "name": "마차·수레바퀴 목공소",
        "enName": "Wagon & Wheelwright Shed",
        "description": "전방으로 2칸 돌출된 5칸 폭 목조 박공 목공소와 안쪽 개방형 마차 수리 차고가 포석 앞마당을 감싸고, 쇠테 수레바퀴 거치대가 놓인 L자 수레·바퀴 목공소.",
        "cat": "town",
        "interior": ["carpentry", "workshop"],
        "tags": [
            *COMMON_TAGS,
            "수레목공소", "마차공방", "바퀴제작소", "수레바퀴", "목공소", "마차수리",
            "wheelwright", "wainwright", "wagon", "carriage-shed", "wheel-rack", "carpentry",
        ],
        "width": 11,
        "height": 9,
        "stamps": [
            # Paved L-Courtyard Wheelwright Apron (`x=5..10, y=7..8`)
            *[
                {"part": "tc2_courtyard_floor_mA" if (cx + cy) % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": cy}
                for cy in (7, 8) for cx in range(5, 11)
            ],
            {"part": "tc_wall_stone1f_mA", "x": 4, "y": 5},
            # Right-Recessed 6w Flat-Timber Carriage Shed (`x=5..10`, baseline `y=6`, 2 tiles north!)
            {"part": "wt_chimney_stone_2x2", "x": 5, "y": 0},
            *_flat_parapet_deck(4, 1, 7, 3, timber_tiles, west_parapet=False, east_parapet=True),
            {"part": "c16_roof_sawtooth_2x1", "x": 7, "y": 2},
            {
                "macro": "band_span", "x": 4, "y": 4, "w": 7,
                "left": "wt_band_m", "mids": ["wt_band_m"], "right": "wt_band_r",
            },
            {
                "macro": "wall_span", "x": 4, "y": 5, "w": 7,
                "left": "lf_wall_plaster1f_mA", "mids": ["lf_wall_plaster1f_mB", "lf_wall_plaster1f_mA"], "right": "lf_wall_plaster1f_r",
            },
            {"part": "lf_ao_wing_seam_1x3", "x": 5, "y": 3},
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 5},
            {"part": "c10_addon_open_stall_bay_3x2", "x": 5, "y": 5},
            {"part": "cavity_double_2x2", "x": 8, "y": 5},
            {"part": "addon_lantern_lit", "x": 10, "y": 5},
            # Signature outdoor spoked wagon-wheel rack + spare wheel in paved yard!
            {"part": "c47_addon_wheel_rack_2x2", "x": 5, "y": 7},
            {"part": "c16_addon_wagon_wheel_2x1", "x": 9, "y": 8},
            # Left-Forward 5w Wood Front-Gable Shop (`x=0..4`, baseline `y=8`)
            {"part": "nr_gable_cap_wood_5w", "x": 0, "y": 1},
            {"part": "nr_gable_slope_wood_5w", "x": 0, "y": 3},
            {"part": "nr_gable_front_wood_5w", "x": 0, "y": 4},
            {
                "macro": "wall_span", "x": 0, "y": 7, "w": 5,
                "left": "tc_wall_stone1f_l", "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"], "right": "tc_wall_stone1f_r",
            },
            {"part": "tc_win_twin_post_lit_2w", "x": 1, "y": 7},
            {"part": "c35_sign_smuggler_wheel_1x1", "x": 3, "y": 7},
        ],
        "doorEvents": [_door_double_oak(8, 5)],
    })

    # -------------------------------------------------------------------------
    # 05. Murano-Style Glassblower Furnace (`11x9`, large)
    #     Left-Forward 7w 2F Brick-Guild Furnace House (`x=0..6`, baseline `y=8`)
    #     with `c47_win_glass_furnace_2w` + Right-Recessed 4w Annealing Kiln Wing (`x=7..10`, baseline `y=7`)
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c47_murano_glassblower_furnace",
        "name": "무라노식 유리 용해로 세공소",
        "enName": "Murano-Style Glassblower Furnace",
        "description": "백열하는 도가니 용해로 아치창과 오색 무라노 유리병, 2층 스테인드글라스 장미창이 빛나는 적벽돌 세공 본동과 우측 서냉(徐冷) 가마 별채로 이루어진 유리 공방.",
        "cat": "town",
        "interior": ["smithy", "workshop", "shop"],
        "tags": [
            *COMMON_TAGS,
            "유리세공소", "유리공방", "무라노", "용해로", "스테인드글라스", "유리불기",
            "glassblower", "murano", "glassworks", "glory-hole", "furnace", "stained-glass",
        ],
        "width": 11,
        "height": 9,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 6, "y": 5},
            {"part": "bg_wall_slate1f_mA", "x": 6, "y": 6},
            # Right-Recessed 4w Flat-Slate Annealing Wing (`x=7..10`, baseline `y=7`)
            *_flat_parapet_deck(6, 2, 5, 3, slate_tiles, west_parapet=False, east_parapet=True),
            {"part": "c16_roof_sawtooth_2x1", "x": 8, "y": 3},
            *_slate_eave_span(7, 5, 4, right_cap=True),
            {
                "macro": "wall_span", "x": 6, "y": 6, "w": 5,
                "left": "bg_wall_slate1f_mA", "mids": ["bg_wall_slate1f_mB", "bg_wall_slate1f_mA"], "right": "bg_wall_slate1f_r",
            },
            {"part": "lf_ao_wing_seam_1x3", "x": 7, "y": 3},
            {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 6},
            {"part": "tc_win_amber_lit", "x": 7, "y": 6},
            {"part": "c04_addon_pottery_kiln_2x2", "x": 9, "y": 6},
            # Left-Forward 7w 2F Brick-Guild Glasshouse (`x=0..6`, baseline `y=8`)
            {"part": "c04_chimney_smokestack_2x2", "x": 1, "y": 0},
            {"part": "cg_chimney_alchemist_flue", "x": 4, "y": 0},
            {
                "macro": "ridge_span", "x": 0, "y": 1, "w": 7,
                "left": "bg_roof_l", "mids": ["bg_roof_mA", "bg_roof_mB", "bg_roof_mA"], "right": "bg_roof_r",
            },
            {
                "macro": "wall_span", "x": 0, "y": 4, "w": 7,
                "left": "bg_wall_brick2f_l", "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"], "right": "bg_wall_brick2f_r",
            },
            {"part": "sl_win_lancet_stained", "x": 1, "y": 4},
            {"part": "cc_win_rose_chapel_2w", "x": 4, "y": 4},
            {
                "macro": "band_span", "x": 0, "y": 6, "w": 7,
                "left": "bg_band_l", "mids": ["bg_band_m"], "right": "bg_band_r",
            },
            {
                "macro": "wall_span", "x": 0, "y": 7, "w": 7,
                "left": "bg_wall_slate1f_l", "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"], "right": "bg_wall_slate1f_r",
            },
            # Signature glowing glassblower glory-hole furnace window!
            {"part": "c47_win_glass_furnace_2w", "x": 1, "y": 7},
            {"part": "cavity_arch_2x2", "x": 4, "y": 7},
            {"part": "c05_sign_potion_1x1", "x": 6, "y": 7},
        ],
        "doorEvents": [_door_arch_iron(4, 7)],
    })

    # -------------------------------------------------------------------------
    # 06. Terracotta Pottery Kiln Studio (`11x9`, large)
    #     Left-Recessed 5w Tall Terracotta Front-Gable Throwing Loft (`x=0..4`, baseline `y=7`, -1 north)
    #     + Right-Forward 6w Warm Stucco `#026` Flat-Deck Glazing Studio (`x=5..10`, baseline `y=8`)
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c47_terracotta_pottery_kiln_studio",
        "name": "테라코타 도예·가마 스튜디오",
        "enName": "Terracotta Pottery Kiln Studio",
        "description": "적갈색 테라코타 박공 물레 작업동이 좌측 뒤로 1칸 물러서고, 암포라 도기 진열대와 붉게 달아오른 벌집형 벽돌 가마를 갖춘 평지붕 유약 스튜디오가 전방으로 나선 도예 공방.",
        "cat": "town",
        "interior": ["pottery", "workshop", "shop"],
        "tags": [
            *COMMON_TAGS,
            "도예공방", "도자기공방", "가마", "테라코타", "옹기", "유약", "물레",
            "pottery", "ceramics", "kiln", "terracotta", "amphora", "potter",
        ],
        "width": 11,
        "height": 9,
        "stamps": [
            {"part": "ci_wall_plaster1f_mA", "x": 4, "y": 6},
            # Left-Recessed 5w Terracotta Front-Gable Throwing Loft (`x=0..4`, baseline `y=7`)
            {"part": "nr_gable_cap_terra_5w", "x": 0, "y": 1},
            {"part": "nr_gable_front_terra_5w", "x": 0, "y": 3},
            {
                "macro": "wall_span", "x": 0, "y": 6, "w": 5,
                "left": "ci_wall_plaster1f_l", "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"], "right": "ci_wall_plaster1f_mB",
            },
            {"part": "c26_win_blue_shutter_2w", "x": 0, "y": 6},
            {"part": "c26_addon_amphora_citrus_2x1", "x": 2, "y": 7},
            {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 5},
            # Right-Forward 6w `#026` Flat-Cobble Drying & Glazing Studio + Kiln (`x=4..10`, baseline `y=8`)
            {"part": "ci_chimney_hearth_2x2", "x": 6, "y": 1},
            *_flat_parapet_deck(4, 2, 5, 4, cobble_tiles),
            {"part": "c13_roof_potted_herbs_2x1", "x": 5, "y": 4},
            {"part": "c11_roof_hatch_1x1", "x": 7, "y": 4},
            *[
                {"part": "rd_skirt_eave_mA" if cx % 2 == 0 else "rd_skirt_eave_mB", "x": cx, "y": 6}
                for cx in range(4, 8)
            ],
            {"part": "rd_skirt_eave_r", "x": 8, "y": 6},
            {
                "macro": "wall_span", "x": 4, "y": 7, "w": 5,
                "left": "ci_wall_plaster1f_l", "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"], "right": "ci_wall_plaster1f_r",
            },
            {"part": "cavity_arch_2x2", "x": 5, "y": 7},
            {"part": "tc_win_shop_awning_2w", "x": 7, "y": 7},
            # Outdoor brick beehive pottery kiln at right (`x=9..10, y=7..8`)
            {"part": "c04_addon_pottery_kiln_2x2", "x": 9, "y": 7},
        ],
        "doorEvents": [_door_arch_iron(5, 7)],
    })

    # -------------------------------------------------------------------------
    # 07. Riverside Leather Tannery (`11x8`, large)
    #     Left-Recessed 4w Flat-Timber Hide-Soaking Wing (`x=0..3`, baseline `y=6`, -1 north)
    #     + Right-Forward 6w Shingle-Roof Waterwheel Tannery (`x=4..9`, baseline `y=7`)
    #     + Side 3/4 Paddle Waterwheel (`x=9..10, y=5..7`)!
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c47_riverside_leather_tannery",
        "name": "강변 무두질·가죽 공방",
        "enName": "Riverside Leather Tannery",
        "description": "물보라 치는 목재 수차가 가죽 방아를 돌리는 우측 강돌·너와지붕 무두질 본관과, 가죽 세척 나무통과 옥상 건조틀을 갖춘 좌측 평지붕 별채가 맞물린 강변 가죽 공방.",
        "cat": "town",
        "interior": ["workshop", "warehouse", "shop"],
        "tags": [
            *COMMON_TAGS,
            "가죽공방", "무두질", "제혁소", "마구", "물레방아", "강변공방", "가죽건조",
            "tannery", "leatherworker", "tanner", "hides", "waterwheel", "pelts",
        ],
        "width": 11,
        "height": 8,
        "stamps": [
            {"part": "wt_wall_cobble1f_mA", "x": 4, "y": 5},
            # Left-Recessed 4w Flat-Timber Hide-Drying Wing (`x=0..3`, baseline `y=6`)
            *_flat_parapet_deck(0, 1, 5, 4, timber_tiles, west_parapet=True, east_parapet=False),
            {"part": "c16_roof_dye_racks_2x2", "x": 1, "y": 2},
            {
                "macro": "wall_span", "x": 0, "y": 5, "w": 5,
                "left": "wt_wall_cobble1f_l", "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"], "right": "wt_wall_cobble1f_mB",
            },
            {"part": "wt_win_porthole_1w", "x": 0, "y": 5},
            {"part": "c30_addon_wash_tubs_2x1", "x": 1, "y": 6},
            {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 4},
            # Right-Forward 6w Shingle-Roof Tannery + Side Waterwheel (`x=4..9`, baseline `y=7`)
            {"part": "wt_chimney_stone_2x2", "x": 5, "y": 1},
            {
                "macro": "ridge_span", "x": 4, "y": 2, "w": 6,
                "left": "lf_roof_shingle_l", "mids": ["lf_roof_shingle_mA", "lf_roof_shingle_mB"], "right": "lf_roof_shingle_r",
            },
            {
                "macro": "band_span", "x": 4, "y": 5, "w": 6,
                "left": "wt_band_l", "mids": ["wt_band_m"], "right": "wt_band_r",
            },
            {
                "macro": "wall_span", "x": 4, "y": 6, "w": 6,
                "left": "wt_wall_cobble1f_l", "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"], "right": "wt_wall_cobble1f_r",
            },
            {"part": "cavity_double_2x2", "x": 5, "y": 6},
            {"part": "tc_win_shutter_louver_2w", "x": 7, "y": 6},
            {"part": "c04_waterwheel_side_2x3", "x": 9, "y": 5},
        ],
        "doorEvents": [_door_double_oak(5, 6)],
    })

    # -------------------------------------------------------------------------
    # 08. Mechanical Loom Weaver's Hall (`13x9`, large)
    #     Twin Forward 4w Slate Front-Gable Towers (`x=0..3` & `x=9..12`, baseline `y=8`)
    #     flanking a Recessed 5w Sawtooth-Skylight Loom Hall (`x=4..8`, baseline `y=7`, -1 north)
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c47_mechanical_loom_weavers_hall",
        "name": "기계식 베틀·방직 길드홀",
        "enName": "Mechanical Loom Weaver's Hall",
        "description": "양옆으로 전진 배치된 쌍둥이 슬레이트 박공 양모 타워 사이로, 북향 톱니 채광창과 황동 동력 기어를 얹은 평지붕 기계식 베틀 홀이 물러선 대칭형 방직 길드관.",
        "cat": "town",
        "interior": ["workshop", "warehouse", "shop"],
        "tags": [
            *COMMON_TAGS,
            "방직길드", "베틀공방", "기계식베틀", "직조소", "방적", "양모", "포목",
            "weaver", "loom", "mechanical-loom", "textile-hall", "spinning", "clothier",
        ],
        "width": 13,
        "height": 9,
        "stamps": [
            # Paved forecourt in front of recessed center hall (`x=4..8, y=8`)
            *[
                {"part": "tc2_courtyard_floor_mA" if cx % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": 8}
                for cx in range(4, 9)
            ],
            {"part": "tc_wall_stone1f_mA", "x": 3, "y": 6},
            {"part": "tc_wall_stone1f_mA", "x": 9, "y": 6},
            # Center-Recessed 5w Stone Flat-Roof Mechanical Loom Hall (`x=4..8`, baseline `y=7`, -1 north)
            *_flat_parapet_deck(3, 1, 7, 4, stone_tiles, west_parapet=False, east_parapet=False),
            {"part": "c16_roof_gear_vent_2x2", "x": 4, "y": 1},
            {"part": "c16_roof_sawtooth_2x1", "x": 6, "y": 2},
            {
                "macro": "band_span", "x": 3, "y": 5, "w": 7,
                "left": "tc_band_oak_m", "mids": ["tc_band_oak_m"], "right": "tc_band_oak_m",
            },
            {
                "macro": "wall_span", "x": 3, "y": 6, "w": 7,
                "left": "tc_wall_stone1f_mA", "mids": ["tc_wall_stone1f_mB", "tc_wall_stone1f_mA"], "right": "tc_wall_stone1f_mB",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 6},
            {"part": "c12_ao_seam_left_1x3", "x": 8, "y": 5},
            {"part": "c02_sign_tailor_1x1", "x": 4, "y": 6},
            {"part": "cavity_double_2x2", "x": 5, "y": 6},
            {"part": "tc_win_casement_lit_1w", "x": 7, "y": 6},
            {"part": "addon_lantern_lit", "x": 8, "y": 6},
            # Left-Forward 4w Slate Front-Gable Carding Wing (`x=0..3`, baseline `y=8`)
            {"part": "nr_gable_cap_slate_4w", "x": 0, "y": 1},
            {"part": "nr_gable_slope_slate_4w", "x": 0, "y": 3},
            {"part": "nr_gable_front_slate_4w", "x": 0, "y": 4},
            {
                "macro": "wall_span", "x": 0, "y": 7, "w": 4,
                "left": "tc_wall_stone1f_l", "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"], "right": "tc_wall_stone1f_r",
            },
            {"part": "tc_win_twin_post_lit_2w", "x": 1, "y": 7},
            # Right-Forward 4w Slate Front-Gable Bale Wing (`x=9..12`, baseline `y=8`)
            {"part": "nr_gable_cap_slate_4w", "x": 9, "y": 1},
            {"part": "nr_gable_slope_slate_4w", "x": 9, "y": 3},
            {"part": "nr_gable_front_slate_4w", "x": 9, "y": 4},
            {
                "macro": "wall_span", "x": 9, "y": 7, "w": 4,
                "left": "tc_wall_stone1f_l", "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"], "right": "tc_wall_stone1f_r",
            },
            {"part": "c10_win_hayloft_door_2w", "x": 10, "y": 7},
            {"part": "c04_addon_grain_sacks_2x1", "x": 7, "y": 8},
        ],
        "doorEvents": [_door_double_oak(5, 6)],
    })

    # -------------------------------------------------------------------------
    # 09. Indigo & Crimson Dyeworks (`11x9`, large)
    #     Left-Forward 6w `#026` Flat-Cobble Drying Deck (`x=0..5`, baseline `y=8`)
    #     + Right-Recessed 5w Half-Timber Boil-House (`x=6..10`, baseline `y=7`, -1 north)
    #     with `c47_addon_dye_barrels_2x1` & `c16_addon_dye_vats_2x1`!
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c47_indigo_crimson_dyeworks",
        "name": "쪽빛·진홍 염색 공방",
        "enName": "Indigo & Crimson Dyeworks",
        "description": "오색 염색 비단이 널린 조약돌 평지붕 건조 테라스 본동과, 우측 1칸 뒤 염색 가마 별채 앞에 쪽빛·진홍·치자빛 오크 염색통들이 줄지어 선 직물 염색 공방.",
        "cat": "town",
        "interior": ["workshop", "shop"],
        "tags": [
            *COMMON_TAGS,
            "염색공방", "염색소", "쪽염색", "진홍염색", "염색통", "직물건조", "비단",
            "dyeworks", "dyer", "indigo", "crimson", "madder", "dye-barrels", "textile",
        ],
        "width": 11,
        "height": 9,
        "stamps": [
            {"part": "ci_wall_plaster1f_mA", "x": 5, "y": 6},
            # Right-Recessed 5w Boil-House (`x=6..10`, baseline `y=7`)
            {"part": "ci_chimney_hearth_2x2", "x": 8, "y": 0},
            {
                "macro": "ridge_span", "x": 5, "y": 1, "w": 6,
                "left": "ci_roof_hip_l", "mids": ["ci_roof_hip_mA", "ci_roof_hip_mB"], "right": "ci_roof_hip_r",
            },
            {
                "macro": "wall_span", "x": 5, "y": 4, "w": 6,
                "left": "tc_wall_timber2f_mA", "mids": ["tc_wall_timber2f_mB", "tc_wall_timber2f_mA"], "right": "tc_wall_timber2f_r",
            },
            {"part": "ci_win_green_shutter_2w", "x": 7, "y": 4},
            {
                "macro": "wall_span", "x": 5, "y": 6, "w": 6,
                "left": "ci_wall_plaster1f_mA", "mids": ["ci_wall_plaster1f_mB", "ci_wall_plaster1f_mA"], "right": "ci_wall_plaster1f_r",
            },
            {"part": "lf_ao_wing_seam_1x3", "x": 6, "y": 3},
            {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 6},
            {"part": "ci_win_green_1w", "x": 6, "y": 6},
            # Signature trio of indigo/crimson/saffron dye barrels + steaming vats!
            {"part": "c47_addon_dye_barrels_2x1", "x": 7, "y": 7},
            {"part": "c16_addon_dye_vats_2x1", "x": 9, "y": 7},
            # Left-Forward 6w `#026` Flat-Cobble Drying Terrace (`x=0..5`, baseline `y=8`)
            {"part": "rd_deck_west_hip_1x5", "x": 0, "y": 2},
            *_flat_parapet_deck(1, 2, 5, 4, cobble_tiles),
            {"part": "c16_roof_dye_racks_2x2", "x": 2, "y": 3},
            {"part": "c11_roof_hatch_1x1", "x": 4, "y": 4},
            *[
                {"part": "rd_skirt_eave_mA" if cx % 2 == 1 else "rd_skirt_eave_mB", "x": cx, "y": 6}
                for cx in range(1, 5)
            ],
            {"part": "rd_skirt_eave_r", "x": 5, "y": 6},
            {
                "macro": "wall_span", "x": 0, "y": 7, "w": 6,
                "left": "ci_wall_plaster1f_l", "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"], "right": "ci_wall_plaster1f_r",
            },
            {"part": "tc_win_ajar_laundry_2w", "x": 1, "y": 7},
            {"part": "cavity_double_2x2", "x": 3, "y": 7},
            {"part": "c02_sign_tailor_1x1", "x": 5, "y": 7},
        ],
        "doorEvents": [_door_double_oak(3, 7)],
    })

    # -------------------------------------------------------------------------
    # 10. Stone Mason & Carver's Yard (`11x8`, large)
    #     Left-Forward 5w Ashlar Gable Lodge (`x=0..4`, baseline `y=7`)
    #     + Right-Recessed 6w Flat-Fort-Stone Chisel Shed & Crane Yard (`x=5..10`, baseline `y=6`)
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c47_stonemason_carvers_yard",
        "name": "석공·석재 조각 야적장",
        "enName": "Stone Mason & Carver's Yard",
        "description": "정교한 백회석 마름돌 박공 석공 회관 옆으로 1칸 물러선 석재 치목(治木)·치석 작업장과 대형 목재 인양 크레인, 다듬던 석재 블록이 놓인 석공 야적장.",
        "cat": "town",
        "interior": ["smithy", "workshop", "warehouse"],
        "tags": [
            *COMMON_TAGS,
            "석공소", "석공", "채석장", "석재야적장", "마름돌", "크레인", "조각",
            "stonemason", "mason", "stone-yard", "ashlar", "quarry", "hoist-crane",
        ],
        "width": 12,
        "height": 8,
        "stamps": [
            {"part": "sl_wall_ashlar_mA", "x": 4, "y": 5},
            # Right-Recessed 5w Flat-Stone Chisel Shed & Open Crane Yard (`x=5..11`, baseline `y=6`)
            *_flat_parapet_deck(4, 1, 5, 3, stone_tiles, west_parapet=False, east_parapet=True),
            {"part": "c11_roof_skylight_2x1", "x": 6, "y": 2},
            {
                "macro": "band_span", "x": 4, "y": 4, "w": 5,
                "left": "sl_band_cornice_m", "mids": ["sl_band_cornice_m"], "right": "sl_band_cornice_r",
            },
            {
                "macro": "wall_span", "x": 4, "y": 5, "w": 5,
                "left": "sl_wall_plinth_m", "mids": ["sl_wall_plinth_m"], "right": "sl_wall_plinth_r",
            },
            {"part": "lf_ao_wing_seam_1x3", "x": 5, "y": 2},
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 5},
            {"part": "sl_win_ashlar_day_2w", "x": 5, "y": 5},
            {"part": "c04_addon_stone_blocks_2x1", "x": 7, "y": 6},
            {"part": "tc_addon_harbour_crane", "x": 9, "y": 4},
            # Left-Forward 5w Monumental Ashlar Front-Gable Lodge (`x=0..4`, baseline `y=7`)
            {"part": "tg_gable5_north_cap_5x2", "x": 0, "y": 0},
            {"part": "tg_gable5_slope_5x1", "x": 0, "y": 2},
            {"part": "tg_gable5_front_ashlar_5x3", "x": 0, "y": 3},
            {
                "macro": "wall_span", "x": 0, "y": 6, "w": 5,
                "left": "sl_wall_ashlar_l", "mids": ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"], "right": "sl_wall_ashlar_r",
            },
            {"part": "c28_sign_pickaxe_1x1", "x": 0, "y": 6},
            {"part": "cavity_arch_2x2", "x": 1, "y": 6},
            {"part": "sl_win_balustrade_1w", "x": 3, "y": 6},
            {"part": "addon_lantern_lit", "x": 4, "y": 6},
        ],
        "doorEvents": [_door_arch_iron(1, 6)],
    })

    # -------------------------------------------------------------------------
    # 11. Cathedral Bell Foundry (`12x10`, large)
    #     Left-Recessed 3w Coal & Mold Vault (`x=0..2`, baseline `y=8`, -1 north)
    #     + Center-Forward 6w 2F Stepped-Gable Blast Foundry (`x=3..8`, baseline `y=9`)
    #     + Right-Recessed 3w Flat-Iron Bell-Hoist Wing (`x=9..11`, baseline `y=8`)
    #       crowned with `c47_crown_bell_hoist_2x2`!
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c47_cathedral_bell_foundry",
        "name": "대성당 범종·청동 주조소",
        "enName": "Cathedral Bell Foundry",
        "description": "거대한 계단박공과 고로 주조문을 갖춘 중앙 2층 청동 용광로 본관 좌측에 주형 보관고가, 우측 리벳 철판 평지붕 위에 금빛 대성당 범종 인양 호이스트가 솟은 범종 주조소.",
        "cat": "town",
        "interior": ["smithy", "workshop"],
        "tags": [
            *COMMON_TAGS,
            "범종주조소", "종주조소", "청동주조", "용광로", "주물공방", "대성당종",
            "bell-foundry", "bronze-casting", "foundry", "bell-hoist", "blast-furnace", "smithy",
        ],
        "width": 12,
        "height": 10,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 3, "y": 5},
            {"part": "bg_wall_slate1f_mA", "x": 3, "y": 7},
            {"part": "bg_wall_slate1f_mA", "x": 8, "y": 5},
            {"part": "bg_wall_slate1f_mA", "x": 8, "y": 7},
            # Left-Recessed 3w Coal & Sand-Mold Vault (`x=0..2`, baseline `y=8`)
            *_flat_parapet_deck(0, 4, 4, 3, iron_tiles, west_parapet=True, east_parapet=False),
            {
                "macro": "wall_span", "x": 0, "y": 7, "w": 4,
                "left": "cf_wall_basalt_pl", "mids": ["cf_wall_basalt_pmA", "cf_wall_basalt_pmB"], "right": "cf_wall_basalt_pmB",
            },
            {"part": "cf_win_basalt_2w", "x": 0, "y": 7},
            {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 6},
            # Right-Recessed 3w Flat-Iron Bell-Cooling Deck (`x=9..11`, baseline `y=8`)
            *_flat_parapet_deck(8, 4, 4, 3, iron_tiles, west_parapet=False, east_parapet=True),
            # Signature bronze cathedral bell hoist gantry crowning the cooling deck!
            {"part": "c47_crown_bell_hoist_2x2", "x": 9, "y": 3},
            {
                "macro": "wall_span", "x": 8, "y": 7, "w": 4,
                "left": "cf_wall_basalt_pmA", "mids": ["cf_wall_basalt_pmB", "cf_wall_basalt_pmA"], "right": "cf_wall_basalt_pr",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 7},
            {"part": "c04_addon_anvil_forge_2x2", "x": 10, "y": 7},
            # Center-Forward 6w 2F Stepped-Gable Blast Foundry (`x=3..8`, baseline `y=9`)
            {"part": "cg_chimney_blast_furnace", "x": 3, "y": 1},
            {"part": "c04_chimney_smokestack_2x2", "x": 7, "y": 1},
            {
                "macro": "ridge_span", "x": 3, "y": 2, "w": 6,
                "left": "bg_roof_l", "mids": ["bg_roof_mA", "bg_roof_mB"], "right": "bg_roof_r",
            },
            {"part": "bg_stepped_gable_4w", "x": 4, "y": 2},
            {
                "macro": "wall_span", "x": 3, "y": 5, "w": 6,
                "left": "bg_wall_brick2f_l", "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"], "right": "bg_wall_brick2f_r",
            },
            {"part": "bg_win_arch_lit_2w", "x": 4, "y": 5},
            {"part": "bg_win_arch_lit_2w", "x": 6, "y": 5},
            {
                "macro": "band_span", "x": 3, "y": 7, "w": 6,
                "left": "bg_band_l", "mids": ["bg_band_m"], "right": "bg_band_r",
            },
            {
                "macro": "wall_span", "x": 3, "y": 8, "w": 6,
                "left": "bg_wall_slate1f_l", "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"], "right": "bg_wall_slate1f_r",
            },
            {"part": "cg_portal_foundry_furnace_gate", "x": 3, "y": 7},
            {"part": "cavity_arch_2x2", "x": 7, "y": 8},
        ],
        "doorEvents": [_door_arch_iron(7, 8)],
    })

    # -------------------------------------------------------------------------
    # 12. Illuminated Bookbindery (`10x9`, large)
    #     Left-Forward 4w Dutch Bell-Gable Crimson Brick Shopfront (`x=0..3`, baseline `y=8`)
    #     + Right-Recessed 6w Flat-Slate Scriptorium & Bindery (`x=4..9`, baseline `y=7`)
    #       with `c47_chimney_press_cowl_1x2`!
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c47_illuminated_bookbindery",
        "name": "채식필사·가죽 제본 공방",
        "enName": "Illuminated Bookbindery",
        "description": "네덜란드식 종박공(Bell-Gable) 적벽돌 서적 진열관과, 청동 회전 풍향 배기갓 굴뚝·유리 천창을 갖춘 우측 가죽 제본·채식필사 공방이 맞물린 제본소.",
        "cat": "town",
        "interior": ["printer", "workshop", "shop"],
        "tags": [
            *COMMON_TAGS,
            "제본공방", "제본소", "채식필사본", "양피지", "가죽장정", "고서적",
            "bookbindery", "bookbinder", "illuminated-manuscript", "scriptorium", "vellum",
        ],
        "width": 10,
        "height": 9,
        "stamps": [
            {"part": "cf_wall_crimson_pmA", "x": 3, "y": 6},
            # Right-Recessed 6w Flat-Slate Bindery & Scriptorium (`x=4..9`, baseline `y=7`)
            *_flat_parapet_deck(3, 2, 7, 3, slate_tiles, west_parapet=False, east_parapet=True, coping="brick"),
            {"part": "c47_chimney_press_cowl_1x2", "x": 8, "y": 1},
            {"part": "c11_roof_skylight_2x1", "x": 5, "y": 3},
            {
                "macro": "band_span", "x": 3, "y": 5, "w": 7,
                "left": "ge_band_stone_m", "mids": ["ge_band_stone_m"], "right": "ge_band_stone_r",
            },
            {
                "macro": "wall_span", "x": 3, "y": 6, "w": 7,
                "left": "mc_wall_stucco2f_mA", "mids": ["mc_wall_stucco2f_mB", "mc_wall_stucco2f_mA"], "right": "mc_wall_stucco2f_r",
            },
            {"part": "lf_ao_wing_seam_1x3", "x": 4, "y": 3},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 6},
            {"part": "tc_win_leaded_tavern_2w", "x": 5, "y": 6},
            {"part": "tc_win_leaded_tavern_2w", "x": 7, "y": 6},
            {"part": "c17_sign_owl_book_1x1", "x": 9, "y": 6},
            # Left-Forward 4w Dutch Bell-Gable Shopfront (`x=0..3`, baseline `y=8`)
            {"part": "bg_roof_l", "x": 0, "y": 1},
            {"part": "bg_roof_r", "x": 2, "y": 1},
            {"part": "c25_dutch_bell_gable_4x3", "x": 0, "y": 1},
            {
                "macro": "wall_span", "x": 0, "y": 4, "w": 4,
                "left": "cf_wall_crimson_l", "mids": ["cf_wall_crimson_mA", "cf_wall_crimson_mB"], "right": "cf_wall_crimson_r",
            },
            {"part": "c25_win_dutch_cross_2w", "x": 1, "y": 4},
            {
                "macro": "band_span", "x": 0, "y": 6, "w": 4,
                "left": "ge_band_stone_l", "mids": ["ge_band_stone_m"], "right": "ge_band_stone_r",
            },
            {
                "macro": "wall_span", "x": 0, "y": 7, "w": 4,
                "left": "cf_wall_crimson_pl", "mids": ["cf_wall_crimson_pmA", "cf_wall_crimson_pmB"], "right": "cf_wall_crimson_pr",
            },
            {"part": "c02_sign_bookshop_1x1", "x": 0, "y": 7},
            {"part": "cavity_single_1x2", "x": 1, "y": 7},
            {"part": "c02_win_book_display_2w", "x": 2, "y": 7},
        ],
        "doorEvents": [_door_single_oak(1, 7)],
    })

    # -------------------------------------------------------------------------
    # 13. Movable-Type Print Shop (`11x9`, large)
    #     Left-Recessed 4w 2F Type-Casting Wing (`x=0..3`, baseline `y=7`) with `c47_chimney_press_cowl_1x2`
    #     + Right-Forward 7w Sawtooth-Skylight Press Hall (`x=4..10`, baseline `y=8`)
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c47_movable_type_print_shop",
        "name": "금속활자·활판 인쇄소",
        "enName": "Movable-Type Print Shop",
        "description": "청록 동판 회전 배기갓 굴뚝이 솟은 좌측 2층 납·청동 활자 주조동과, 쌍둥이 북향 톱니 채광창 및 벽보 게시판이 달린 우측 활판 인쇄 홀로 구성된 인쇄소.",
        "cat": "town",
        "interior": ["printer", "workshop", "shop"],
        "tags": [
            *COMMON_TAGS,
            "활판인쇄소", "금속활자", "인쇄소", "신문사", "출판공방", "벽보", "조판실",
            "print-shop", "movable-type", "printing-press", "typesetter", "broadsheet", "printer",
        ],
        "width": 11,
        "height": 9,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 4, "y": 4},
            {"part": "bg_wall_slate1f_mA", "x": 4, "y": 6},
            # Left-Recessed 4w 2F Type-Casting Foundry (`x=0..3`, baseline `y=7`)
            {"part": "c47_chimney_press_cowl_1x2", "x": 1, "y": 0},
            *_flat_parapet_deck(0, 1, 5, 3, flemish_tiles, west_parapet=True, east_parapet=False, coping="brick"),
            {
                "macro": "wall_span", "x": 0, "y": 4, "w": 5,
                "left": "bg_wall_brick2f_l", "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"], "right": "bg_wall_brick2f_mB",
            },
            {"part": "bg_win_arch_lit_2w", "x": 1, "y": 4},
            {
                "macro": "wall_span", "x": 0, "y": 6, "w": 5,
                "left": "bg_wall_slate1f_l", "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"], "right": "bg_wall_slate1f_mB",
            },
            {"part": "bg_win_merchant_1w", "x": 0, "y": 6},
            {"part": "c27_addon_poster_board_2x1", "x": 1, "y": 6},
            {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 4},
            {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 5},
            # Right-Forward 7w Flat-Slate Press Hall (`x=4..10`, baseline `y=8`)
            *_flat_parapet_deck(4, 2, 7, 4, slate_tiles),
            {"part": "c16_roof_sawtooth_2x1", "x": 5, "y": 3},
            {"part": "c16_roof_sawtooth_2x1", "x": 8, "y": 3},
            *_slate_eave_span(4, 6, 7, right_cap=True),
            {
                "macro": "wall_span", "x": 4, "y": 7, "w": 7,
                "left": "bg_wall_brick2f_l", "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"], "right": "bg_wall_brick2f_r",
            },
            {"part": "c16_sign_press_1x1", "x": 4, "y": 7},
            {"part": "cavity_double_2x2", "x": 5, "y": 7},
            {"part": "nr_win_mullion_3w", "x": 7, "y": 7},
            {"part": "addon_lantern_lit", "x": 10, "y": 7},
        ],
        "doorEvents": [_door_double_oak(5, 7)],
    })

    # -------------------------------------------------------------------------
    # 14. Brass Clockwork Tinker Lab (`11x10`, large)
    #     Left-Forward 4w Granite Clock-Belfry Tower (`x=0..3`, baseline `y=9`)
    #     + Right-Recessed 7w Copper Flat-Deck Automaton Workshop (`x=4..10`, baseline `y=8`, -1 north)
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c47_brass_clockwork_tinker_lab",
        "name": "황동 태엽·정밀기계 공방",
        "enName": "Brass Clockwork Tinker Lab",
        "description": "전방으로 돌출된 대형 시계 종탑과, 황동 맞물림 톱니 터빈·천문 관측경이 설치된 청록 동판 평지붕 정밀기계 연구동이 결합된 태엽 장치 공방.",
        "cat": "town",
        "interior": ["workshop", "smithy", "shop"],
        "tags": [
            *COMMON_TAGS,
            "태엽공방", "시계공방", "기계공방", "발명가", "황동톱니", "오토마톤", "시계탑",
            "clockwork", "tinker", "horologist", "watchmaker", "brass-gears", "automaton",
        ],
        "width": 11,
        "height": 10,
        "stamps": [
            {"part": "sl_wall_ashlar_mA", "x": 3, "y": 4},
            {"part": "sl_wall_plinth_m", "x": 3, "y": 7},
            # Right-Recessed 7w Copper Flat-Deck Tinker Hall (`x=4..10`, baseline `y=8`, 1 tile north!)
            *_flat_parapet_deck(3, 1, 8, 3, copper_tiles, west_parapet=False, east_parapet=True),
            {"part": "c16_roof_gear_vent_2x2", "x": 5, "y": 1},
            {"part": "c17_roof_brass_telescope_2x2", "x": 8, "y": 1},
            {
                "macro": "wall_span", "x": 3, "y": 4, "w": 8,
                "left": "sl_wall_ashlar_mA", "mids": ["sl_wall_ashlar_mB", "sl_wall_ashlar_mA"], "right": "sl_wall_ashlar_r",
            },
            {"part": "sl_win_ashlar_lit_2w", "x": 5, "y": 4},
            {"part": "sl_win_ashlar_lit_2w", "x": 8, "y": 4},
            {
                "macro": "band_span", "x": 3, "y": 6, "w": 8,
                "left": "sl_band_cornice_m", "mids": ["sl_band_cornice_m"], "right": "sl_band_cornice_r",
            },
            {
                "macro": "wall_span", "x": 3, "y": 7, "w": 8,
                "left": "sl_wall_plinth_m", "mids": ["sl_wall_plinth_m"], "right": "sl_wall_plinth_r",
            },
            {"part": "lf_ao_wing_seam_1x3", "x": 4, "y": 4},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 7},
            {"part": "c16_sign_gear_1x1", "x": 4, "y": 7},
            {"part": "cavity_arch_2x2", "x": 5, "y": 7},
            {"part": "tc_win_oriel_bay_2w", "x": 7, "y": 7},
            {"part": "addon_lantern_lit", "x": 9, "y": 7},
            # Left-Forward 4w Pure Granite Clock-Belfry Tower (`x=0..3`, baseline `y=9`)
            {"part": "c07_tower_clock_belfry_4x3", "x": 0, "y": 1},
            {"part": "cf_tower_granite_shaft_b_4w", "x": 0, "y": 4},
            {"part": "cf_tower_granite_shaft_4w", "x": 0, "y": 6},
            {"part": "c07_clockface_2x2", "x": 1, "y": 5},
            {"part": "cf_tower_granite_base_4w", "x": 0, "y": 8},
            {"part": "tw_win_arrow_slit_1w", "x": 1, "y": 8},
        ],
        "doorEvents": [_door_arch_iron(5, 7)],
    })

    # -------------------------------------------------------------------------
    # 15. Bowyer & Fletcher's Timber Shop (`11x8`, large)
    #     Left-Forward 7w Alpine Carved-Timber Lodge (`x=0..6`, baseline `y=7`)
    #     + Right-Recessed 4w Stone-Shingle Seasoning Shed & Archery Range (`x=7..10`, baseline `y=6`)
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c47_bowyer_fletcher_timber_shop",
        "name": "활·화살 제작 목공방",
        "enName": "Bowyer & Fletcher's Timber Shop",
        "description": "조각 목재 난간과 주목(朱木) 활대 건조 다락을 갖춘 통나무·석조 궁시(弓矢) 본방 옆으로, 과녁 시험 사대와 장작 건조대가 놓인 별채가 1칸 물러선 활·화살 제작소.",
        "cat": "town",
        "interior": ["carpentry", "workshop", "shop"],
        "tags": [
            *COMMON_TAGS,
            "활공방", "화살제작소", "궁시장", "목공방", "사냥도구", "과녁", "석궁",
            "bowyer", "fletcher", "archery", "longbow", "arrows", "timber-shop", "carpentry",
        ],
        "width": 11,
        "height": 8,
        "stamps": [
            {"part": "wt_wall_cobble1f_mA", "x": 6, "y": 5},
            # Right-Recessed 4w Stone-Shingle Seasoning Shed & Target Yard (`x=7..10`, baseline `y=6`, 1 tile north!)
            *_flat_parapet_deck(6, 1, 5, 3, shingle_tiles, west_parapet=False, east_parapet=True),
            *[{"part": "c31_alpine_eave_beam_m", "x": cx, "y": 4} for cx in range(7, 11)],
            {
                "macro": "wall_span", "x": 6, "y": 5, "w": 5,
                "left": "wt_wall_cobble1f_mA", "mids": ["wt_wall_cobble1f_mB", "wt_wall_cobble1f_mA"], "right": "wt_wall_cobble1f_r",
            },
            {"part": "lf_ao_wing_seam_1x3", "x": 7, "y": 2},
            {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 5},
            {"part": "c31_addon_wood_chop_2x1", "x": 7, "y": 6},
            {"part": "c21_addon_archery_target_1x2", "x": 9, "y": 5},
            {"part": "c31_sign_antler_1x1", "x": 10, "y": 5},
            # Left-Forward 7w Timber-and-Cobble Bowyer Lodge (`x=0..6`, baseline `y=7`)
            {"part": "wt_chimney_stone_2x2", "x": 1, "y": 1},
            {
                "macro": "ridge_span", "x": 0, "y": 2, "w": 7,
                "left": "wt_roof_l", "mids": ["wt_roof_mA", "wt_roof_mB", "wt_roof_mA"], "right": "wt_roof_r",
            },
            {"part": "lf_dormer_pointed_2w", "x": 4, "y": 2},
            {
                "macro": "band_span", "x": 0, "y": 5, "w": 7,
                "left": "wt_band_l", "mids": ["wt_band_m"], "right": "wt_band_r",
            },
            {
                "macro": "wall_span", "x": 0, "y": 6, "w": 7,
                "left": "wt_wall_clap2f_l", "mids": ["wt_wall_clap2f_mA", "wt_wall_clap2f_mB"], "right": "wt_wall_clap2f_r",
            },
            {"part": "c28_sign_axe_pine_1x1", "x": 0, "y": 6},
            {"part": "wt_win_timber_lit_2w", "x": 1, "y": 6},
            {"part": "cavity_double_2x2", "x": 3, "y": 6},
            {"part": "c09_addon_weapon_rack_2x1", "x": 5, "y": 7},
        ],
        "doorEvents": [_door_double_oak(3, 6)],
    })

    # -------------------------------------------------------------------------
    # 16. Hemp Rope-Maker's Shed (`13x7`, large)
    #     Left-Forward 4w Wood-Gable Hemp & Tar Headhouse (`x=0..3`, baseline `y=6`)
    #     + Right-Recessed 9w Long Horizontal Flat-Timber Ropewalk (`x=4..12`, baseline `y=5`, -1 north)
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c47_hemp_ropemaker_shed",
        "name": "삼줄·밧줄 제승 작업장",
        "enName": "Hemp Rope-Maker's Shed",
        "description": "삼(麻) 다발을 감아 굵은 선박·광산용 밧줄을 꼬는 긴 일자형 평지붕 제승(製繩) 작업갤러리와, 닻줄·부표 타래가 놓인 전방 목조 박공 헤드하우스로 이루어진 밧줄 공방.",
        "cat": "town",
        "interior": ["workshop", "warehouse", "carpentry"],
        "tags": [
            *COMMON_TAGS,
            "밧줄공방", "제승소", "삼줄", "로프워크", "선구점", "닻줄", "마닐라삼",
            "ropemaker", "ropewalk", "cordage", "hemp", "rigging", "twine",
        ],
        "width": 13,
        "height": 7,
        "stamps": [
            {"part": "wt_wall_cobble1f_mA", "x": 3, "y": 4},
            # Right-Recessed 9w Long Horizontal Ropewalk (`x=4..12`, baseline `y=5`, 1 tile north!)
            *_flat_parapet_deck(3, 0, 10, 3, timber_tiles, west_parapet=False, east_parapet=True),
            {"part": "c16_roof_sawtooth_2x1", "x": 5, "y": 1},
            {"part": "c16_roof_sawtooth_2x1", "x": 9, "y": 1},
            {
                "macro": "band_span", "x": 3, "y": 3, "w": 10,
                "left": "wt_band_m", "mids": ["wt_band_m"], "right": "wt_band_r",
            },
            {
                "macro": "wall_span", "x": 3, "y": 4, "w": 10,
                "left": "wt_wall_clap2f_mA", "mids": ["wt_wall_clap2f_mB", "wt_wall_clap2f_mA"], "right": "wt_wall_clap2f_r",
            },
            {"part": "lf_ao_wing_seam_1x3", "x": 4, "y": 1},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 4},
            {"part": "wt_win_net_shutter_2w", "x": 4, "y": 4},
            {"part": "c06_addon_anchor_ropes_2x1", "x": 6, "y": 5},
            {"part": "wt_win_net_shutter_2w", "x": 8, "y": 4},
            {"part": "c35_addon_anchor_chain_2x1", "x": 10, "y": 5},
            {"part": "c18_addon_buoy_ropes_1x2", "x": 12, "y": 4},
            # Left-Forward 4w Wood Front-Gable Headhouse (`x=0..3`, baseline `y=6`)
            {"part": "nr_gable_cap_wood_4w", "x": 0, "y": 0},
            {"part": "nr_gable_front_wood_4w", "x": 0, "y": 2},
            {
                "macro": "wall_span", "x": 0, "y": 5, "w": 4,
                "left": "wt_wall_cobble1f_l", "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"], "right": "wt_wall_cobble1f_r",
            },
            {"part": "c06_sign_anchor_1x1", "x": 0, "y": 5},
            {"part": "cavity_double_2x2", "x": 1, "y": 5},
            {"part": "addon_lantern_lit", "x": 3, "y": 5},
        ],
        "doorEvents": [_door_double_oak(1, 5)],
    })

    # -------------------------------------------------------------------------
    # 17. Tallow & Soap-Boiler's Works (`10x8`, large)
    #     Left-Recessed 4w Cauldron & Lye Yard Wing (`x=0..3`, baseline `y=6`, -1 north)
    #     + Right-Forward 6w Mossy Fieldstone & Slate Boil-House (`x=4..9`, baseline `y=7`)
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c47_tallow_soapboiler_works",
        "name": "수지·양초·비누 가마 작업소",
        "enName": "Tallow & Soap-Boiler's Works",
        "description": "증기 배기구와 석조 굴뚝에서 김이 피어오르는 우측 양초·비누 제조 본동과, 좌측 1칸 뒤 잿물 세척통 및 끓는 무쇠 가마솥이 놓인 수지(獸脂) 정제 공방.",
        "cat": "town",
        "interior": ["workshop", "warehouse", "shop"],
        "tags": [
            *COMMON_TAGS,
            "양초공방", "비누공방", "수지정제", "초제조소", "가마솥", "잿물",
            "soapboiler", "chandler", "tallow", "candle-maker", "soapworks", "cauldron",
        ],
        "width": 10,
        "height": 8,
        "stamps": [
            {"part": "mc_wall_field1f_mA", "x": 4, "y": 5},
            # Left-Recessed 4w Flat-Stone Vat & Cauldron Wing (`x=0..3`, baseline `y=6`)
            *_flat_parapet_deck(0, 2, 5, 3, stone_tiles, west_parapet=True, east_parapet=False),
            {"part": "c15_roof_steam_vent_1x2", "x": 1, "y": 1},
            {
                "macro": "wall_span", "x": 0, "y": 5, "w": 5,
                "left": "mc_wall_field1f_l", "mids": ["mc_wall_field1f_mA", "mc_wall_field1f_mB"], "right": "mc_wall_field1f_mB",
            },
            {"part": "c35_addon_tar_cauldron_2x2", "x": 0, "y": 5},
            {"part": "c30_addon_wash_tubs_2x1", "x": 2, "y": 6},
            {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 4},
            # Right-Forward 6w Mossy Stucco & Fieldstone Chandlery (`x=4..9`, baseline `y=7`)
            {"part": "mc_chimney_1x2", "x": 8, "y": 0},
            {
                "macro": "ridge_span", "x": 4, "y": 1, "w": 6,
                "left": "mc_roof_l", "mids": ["mc_roof_mA", "mc_roof_mB"], "right": "mc_roof_r",
            },
            {
                "macro": "wall_span", "x": 4, "y": 4, "w": 6,
                "left": "mc_wall_stucco2f_l", "mids": ["mc_wall_stucco2f_mA", "mc_wall_stucco2f_mB"], "right": "mc_wall_stucco2f_r",
            },
            {"part": "tc_win_leaded_tavern_2w", "x": 5, "y": 4},
            {"part": "ci_win_green_shutter_2w", "x": 7, "y": 4},
            {
                "macro": "wall_span", "x": 4, "y": 6, "w": 6,
                "left": "mc_wall_field1f_l", "mids": ["mc_wall_field1f_mA", "mc_wall_field1f_mB"], "right": "mc_wall_field1f_r",
            },
            {"part": "c29_sign_candle_1x1", "x": 4, "y": 6},
            {"part": "cavity_arch_2x2", "x": 5, "y": 6},
            {"part": "mc_win_ivy_lit_2w", "x": 7, "y": 6},
            {"part": "c30_sign_soup_cauldron_1x1", "x": 9, "y": 6},
        ],
        "doorEvents": [_door_arch_iron(5, 6)],
    })

    # -------------------------------------------------------------------------
    # 18. Master Cabinetmaker's Joinery (`11x9`, large)
    #     Left-Forward 7w 2F Half-Timber & Terracotta Joinery (`x=0..6`, baseline `y=8`)
    #     + Right-Recessed 4w Flat-Timber Cargo-Hoist Seasoning Loft (`x=7..10`, baseline `y=7`)
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c47_master_cabinetmaker_joinery",
        "name": "명장 가구·짜맞춤 목공방",
        "enName": "Master Cabinetmaker's Joinery",
        "description": "돌출 퇴창(Oriel Bay)과 2층 다락 도르래를 갖춘 반목조 가구 공예 본관 옆으로, 목재 인양 크레인과 원목 제재 더미가 놓인 건조 별채가 1칸 물러선 고급 가구 목공방.",
        "cat": "town",
        "interior": ["carpentry", "workshop", "shop"],
        "tags": [
            *COMMON_TAGS,
            "가구공방", "목공방", "짜맞춤", "소목장", "목수가구", "원목", "인테리어공방",
            "cabinetmaker", "joinery", "furniture", "woodworker", "marquetry", "carpentry",
        ],
        "width": 11,
        "height": 9,
        "stamps": [
            {"part": "tc_wall_stone1f_mA", "x": 6, "y": 5},
            {"part": "tc_wall_stone1f_mA", "x": 6, "y": 6},
            # Right-Recessed 4w Flat-Timber Seasoning Wing (`x=7..10`, baseline `y=7`)
            *_flat_parapet_deck(6, 2, 5, 3, timber_tiles, west_parapet=False, east_parapet=True),
            {"part": "c12_roof_cargo_hoist_2x2", "x": 8, "y": 2},
            {
                "macro": "band_span", "x": 6, "y": 5, "w": 5,
                "left": "tc_band_oak_m", "mids": ["tc_band_oak_m"], "right": "tc_band_oak_r",
            },
            {
                "macro": "wall_span", "x": 6, "y": 6, "w": 5,
                "left": "tc_wall_stone1f_mA", "mids": ["tc_wall_stone1f_mB", "tc_wall_stone1f_mA"], "right": "tc_wall_stone1f_r",
            },
            {"part": "lf_ao_wing_seam_1x3", "x": 7, "y": 3},
            {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 6},
            {"part": "tc_win_casement_lit_1w", "x": 7, "y": 6},
            {"part": "c04_addon_lumber_logs_2x1", "x": 8, "y": 7},
            # Left-Forward 7w 2F Half-Timber Joinery (`x=0..6`, baseline `y=8`)
            {"part": "tc_addon_chimney_pair", "x": 1, "y": 0},
            {
                "macro": "ridge_span", "x": 0, "y": 1, "w": 7,
                "left": "tc_roof_hip_l", "mids": ["tc_roof_hip_mA", "tc_roof_hip_mB", "tc_roof_hip_mA"], "right": "tc_roof_hip_r",
            },
            {"part": "ci_dormer_terracotta_2x2", "x": 4, "y": 1},
            {
                "macro": "wall_span", "x": 0, "y": 4, "w": 7,
                "left": "tc_wall_timber2f_l", "mids": ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB"], "right": "tc_wall_timber2f_r",
            },
            {"part": "tc_win_twin_post_lit_2w", "x": 1, "y": 4},
            {"part": "c38_win_hayloft_hoist_2x2", "x": 4, "y": 4},
            {
                "macro": "band_span", "x": 0, "y": 6, "w": 7,
                "left": "tc_band_oak_l", "mids": ["tc_band_oak_m"], "right": "tc_band_oak_r",
            },
            {
                "macro": "wall_span", "x": 0, "y": 7, "w": 7,
                "left": "tc_wall_stone1f_l", "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"], "right": "tc_wall_stone1f_r",
            },
            {"part": "tc_win_oriel_bay_2w", "x": 1, "y": 7},
            {"part": "cavity_double_2x2", "x": 3, "y": 7},
            {"part": "c39_sign_brass_plaque_1x1", "x": 5, "y": 7},
            {"part": "addon_lantern_lit", "x": 6, "y": 7},
        ],
        "doorEvents": [_door_double_oak(3, 7)],
    })

    # -------------------------------------------------------------------------
    # 19. Marble Sculptor's Skylight Studio (`11x9`, large)
    #     Left-Forward 7w Classical Royal-Marble Flat-Parapet Studio (`x=0..6`, baseline `y=8`)
    #     crowned with `c17_roof_glass_lantern_3x2` + Right-Recessed 4w Sculpture Yard (`x=7..10`, baseline `y=7`)
    #     showcasing `c47_addon_marble_bust_yard_2x2`!
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c47_marble_sculptor_skylight_studio",
        "name": "대리석 조각가 천창 아틀리에",
        "enName": "Marble Sculptor's Skylight Studio",
        "description": "백색 대리석 난간 평지붕 위로 대형 유리 채광 랜턴이 솟은 고전주의 조각 아틀리에와, 조각 중인 대리석 흉상·원석 블록이 놓인 우측 조각 정원이 어우러진 예술 공방.",
        "cat": "town",
        "interior": ["workshop", "shop"],
        "tags": [
            *COMMON_TAGS,
            "조각공방", "대리석조각", "조각가", "아틀리에", "천창", "흉상", "미술공방",
            "sculptor", "marble-studio", "statuary", "skylight", "atelier", "carving",
        ],
        "width": 11,
        "height": 9,
        "stamps": [
            {"part": "rm_wall_rustic1f_mA", "x": 6, "y": 5},
            {"part": "rm_wall_rustic1f_mA", "x": 6, "y": 6},
            # Right-Recessed 4w Marble Colonnade Gallery & Sculpture Yard (`x=7..10`, baseline `y=7`)
            *_flat_parapet_deck(6, 2, 5, 3, marble_tiles, west_parapet=False, east_parapet=True, coping="marble"),
            {
                "macro": "band_span", "x": 6, "y": 5, "w": 5,
                "left": "rm_band_m", "mids": ["rm_band_m"], "right": "rm_band_r",
            },
            {
                "macro": "wall_span", "x": 6, "y": 6, "w": 5,
                "left": "rm_wall_rustic1f_mA", "mids": ["rm_wall_rustic1f_mB", "rm_wall_rustic1f_mA"], "right": "rm_wall_rustic1f_r",
            },
            {"part": "lf_ao_wing_seam_1x3", "x": 7, "y": 3},
            {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 6},
            {"part": "c17_addon_marble_statue_1x2", "x": 7, "y": 6},
            # Signature carved marble bust on plinth + quarry block & mallet!
            {"part": "c47_addon_marble_bust_yard_2x2", "x": 8, "y": 6},
            # Left-Forward 7w 2F Royal-Marble Skylight Studio (`x=0..6`, baseline `y=8`)
            *_flat_parapet_deck(0, 1, 7, 3, marble_tiles, coping="marble"),
            {"part": "c17_roof_glass_lantern_3x2", "x": 2, "y": 1},
            {
                "macro": "wall_span", "x": 0, "y": 4, "w": 7,
                "left": "rm_wall_marble2f_l", "mids": ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"], "right": "rm_wall_marble2f_r",
            },
            {"part": "rm_win_pediment_day_2w", "x": 1, "y": 4},
            {"part": "rm_win_pediment_day_2w", "x": 4, "y": 4},
            {
                "macro": "band_span", "x": 0, "y": 6, "w": 7,
                "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r",
            },
            {
                "macro": "wall_span", "x": 0, "y": 7, "w": 7,
                "left": "rm_wall_rustic1f_l", "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"], "right": "rm_wall_rustic1f_r",
            },
            {"part": "c27_sign_palette_brush_1x1", "x": 0, "y": 7},
            {"part": "rm_win_juliette_lit_2w", "x": 1, "y": 7},
            {"part": "cavity_arch_2x2", "x": 4, "y": 7},
            {"part": "c07_addon_marble_urns_1x2", "x": 6, "y": 7},
        ],
        "doorEvents": [_door_arch_iron(4, 7)],
    })

    # -------------------------------------------------------------------------
    # 20. Lacquer & Gilding Craft Guildhall (`14x10`, large)
    #     Grand Symmetrical U-Courtyard Craft Guildhall:
    #     Left & Right Projecting 4w Crimson-Brick & Copper Flat-Roof Wings (`x=0..3` & `x=10..13`, baseline `y=9`)
    #     framing a 2-Tile Recessed 6w 2F Gilded Center Hall (`x=4..9`, baseline `y=7`, paved courtyard `y=8..9`)!
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c47_lacquer_gilding_guildhall",
        "name": "옻칠·금박 공예 대길드관",
        "enName": "Lacquer & Gilding Craft Guildhall",
        "description": "진홍 벽돌과 동판 평지붕의 좌우 옻칠 건조 익랑이 앞으로 2칸 돌출되어 포석 중정을 감싸고, 황금 돔과 붉은 비단 길드 배너가 빛나는 2층 금박 세공 본관이 중앙에 자리한 대길드관.",
        "cat": "town",
        "interior": ["workshop", "shop", "warehouse"],
        "tags": [
            *COMMON_TAGS,
            "옻칠공방", "금박공예", "칠기", "장인길드관", "중정길드", "공예길드", "금세공",
            "lacquerware", "gilding", "gold-leaf", "craft-guildhall", "courtyard", "artisan-guild",
        ],
        "width": 14,
        "height": 10,
        "stamps": [
            # Paved U-Courtyard Flagstone Plaza (`x=4..9, y=8..9`)
            *[
                {"part": "tc2_courtyard_floor_mA" if (cx + cy) % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": cy}
                for cy in (8, 9) for cx in range(4, 10)
            ],
            {"part": "cf_wall_crimson_pmA", "x": 3, "y": 6},
            {"part": "cf_wall_crimson_pmA", "x": 10, "y": 6},
            # Center-Recessed 6w 2F Gilded Guild Hall (`x=4..9`, baseline `y=7`, 2 tiles north!)
            *_flat_parapet_deck(3, 0, 8, 3, copper_tiles, west_parapet=False, east_parapet=False, coping="marble"),
            {"part": "c33_roof_gilded_dome_3x2", "x": 5, "y": 0},
            {"part": "c47_chimney_press_cowl_1x2", "x": 9, "y": 0},
            {
                "macro": "wall_span", "x": 3, "y": 3, "w": 8,
                "left": "cf_wall_crimson_mA", "mids": ["cf_wall_crimson_mB", "cf_wall_crimson_mA"], "right": "cf_wall_crimson_mB",
            },
            {"part": "c27_banner_crimson_gold_1x2", "x": 4, "y": 3},
            {"part": "cf_win_crimson_2w", "x": 6, "y": 3},
            {"part": "c27_banner_crimson_gold_1x2", "x": 9, "y": 3},
            {
                "macro": "band_span", "x": 3, "y": 5, "w": 8,
                "left": "ge_band_stone_m", "mids": ["ge_band_stone_m"], "right": "ge_band_stone_m",
            },
            {
                "macro": "wall_span", "x": 3, "y": 6, "w": 8,
                "left": "cf_wall_crimson_pmA", "mids": ["cf_wall_crimson_pmB", "cf_wall_crimson_pmA"], "right": "cf_wall_crimson_pmB",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 6},
            {"part": "c12_ao_seam_left_1x3", "x": 9, "y": 5},
            {"part": "c07_sign_guild_crest_1x1", "x": 5, "y": 6},
            {"part": "cavity_double_2x2", "x": 6, "y": 6},
            {"part": "addon_lantern_lit", "x": 8, "y": 6},
            # Courtyard lacquer pigment barrels & guild braziers
            {"part": "c47_addon_dye_barrels_2x1", "x": 4, "y": 8},
            {"part": "c09_addon_brazier_2x1", "x": 8, "y": 8},
            # Left-Forward Projecting 4w Lacquer Curing Wing (`x=0..3`, baseline `y=9`)
            *_flat_parapet_deck(0, 3, 4, 4, copper_tiles, coping="brick"),
            {"part": "c11_roof_skylight_2x1", "x": 1, "y": 4},
            {
                "macro": "band_span", "x": 0, "y": 7, "w": 4,
                "left": "ge_band_stone_l", "mids": ["ge_band_stone_m"], "right": "ge_band_stone_r",
            },
            {
                "macro": "wall_span", "x": 0, "y": 8, "w": 4,
                "left": "cf_wall_crimson_pl", "mids": ["cf_wall_crimson_pmA", "cf_wall_crimson_pmB"], "right": "cf_wall_crimson_pr",
            },
            {"part": "c08_win_french_balcony_2w", "x": 1, "y": 8},
            {"part": "c27_sign_palette_brush_1x1", "x": 3, "y": 8},
            # Right-Forward Projecting 4w Gold-Leaf Beating Wing (`x=10..13`, baseline `y=9`)
            *_flat_parapet_deck(10, 3, 4, 4, copper_tiles, coping="brick"),
            {"part": "c11_roof_skylight_2x1", "x": 11, "y": 4},
            {
                "macro": "band_span", "x": 10, "y": 7, "w": 4,
                "left": "ge_band_stone_l", "mids": ["ge_band_stone_m"], "right": "ge_band_stone_r",
            },
            {
                "macro": "wall_span", "x": 10, "y": 8, "w": 4,
                "left": "cf_wall_crimson_pl", "mids": ["cf_wall_crimson_pmA", "cf_wall_crimson_pmB"], "right": "cf_wall_crimson_pr",
            },
            {"part": "c16_sign_mint_ingot_1x1", "x": 10, "y": 8},
            {"part": "c08_win_french_balcony_2w", "x": 11, "y": 8},
        ],
        "doorEvents": [_door_double_oak(6, 6)],
    })

    return buildings


def verify_strict_cat47_contracts(buildings: list[dict[str, Any]], lib: UnifiedPartLibrary) -> None:
    """Enforce exact 20 unique c47_* workshops, canonical interiors, bounds, and non-overlap."""
    assert len(buildings) == 20, f"Expected 20 workshops, got {len(buildings)}"
    seen_ids: set[str] = set()
    for b in buildings:
        bid = str(b["id"])
        assert bid.startswith("c47_"), f"ID must start with c47_: {bid}"
        assert bid not in seen_ids, f"Duplicate ID: {bid}"
        seen_ids.add(bid)
        assert b["cat"] == "town", f"{bid}: cat must be 'town'"
        ints = list(b.get("interior") or [])
        assert ints and set(ints).issubset(ALLOWED_INTERIORS), f"{bid}: invalid interior {ints}"

        tw, th = int(b["width"]), int(b["height"])
        expanded = []
        for op in b["stamps"]:
            expanded.extend(_expand_macro(op))

        boxes: list[tuple[str, int, int, int, int]] = []
        for st in expanded:
            pid = str(st["part"])
            im = lib.part_images[pid]
            sx, sy = int(st["x"]), int(st["y"])
            pw, ph = im.width // 16, im.height // 16
            assert 0 <= sx and sx + pw <= tw and 0 <= sy and sy + ph <= th, (
                f"{bid}: part {pid} at ({sx},{sy}) size {pw}x{ph} out of bounds {tw}x{th}"
            )
            role = lib.part_roles[pid]
            if role in ("window", "door_cavity", "arcade_bay", "prop_addon") and "seam" not in pid:
                boxes.append((pid, sx, sy, sx + pw, sy + ph))

        for i in range(len(boxes)):
            p1, x1a, y1a, x1b, y1b = boxes[i]
            for j in range(i + 1, len(boxes)):
                p2, x2a, y2a, x2b, y2b = boxes[j]
                if not (x1b <= x2a or x2b <= x1a or y1b <= y2a or y2b <= y1a):
                    raise ValueError(
                        f"{bid}: strict box overlap {p1}({x1a},{y1a}-{x1b},{y1b}) vs {p2}({x2a},{y2a}-{x2b},{y2b})"
                    )


def main() -> None:
    new_parts = author_c47_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])
    buildings = build_20_artisan_workshops()
    verify_strict_cat47_contracts(buildings, lib)
    pack_doc = emit_pack_outputs(
        PACK_SLUG,
        PACK_TITLE,
        OUT_DIR,
        buildings,
        lib,
        featured_gif_index=0,
    )
    summary = [f"{i+1:02d}. {b['id']} ({b['width']}x{b['height']}, {b['tier']})" for i, b in enumerate(pack_doc["buildings"])]
    print(
        f"[{PACK_SLUG}] OK: new_parts={len(new_parts)}, types={pack_doc['typesCount']}, "
        f"unique2LayerTiles={pack_doc['unique2LayerTiles']}, pv={pack_doc['pvErrors']}, "
        f"overlap={pack_doc['overlapErrors']}\n  " + "\n  ".join(summary)
    )


if __name__ == "__main__":
    main()
