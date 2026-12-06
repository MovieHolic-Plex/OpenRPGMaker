#!/usr/bin/env python3
"""Category 49 (`cat49_canal_venetian_20` — 베네치아·운하·수문아치 수변 건축 20종) Builder.

1,000-Type 2-Layer Modular Building Catalog Expansion (`building-gen-v2`).
Strictly obeys the 5 Spatial-Depth & 2-Layer Architecture Laws (SD1–SD5) and all
Anti-Prosecutor Zero-Defect Rules:
- Authors 6 brand-new signature 16px modular parts (`c49_*`) locked to the 91-color
  `beodeul-city.json` palette (`pv=0`, `av=0`, `#000000=0px`, binary alpha `{0, 255}`):
  1. `c49_win_venetian_trefoil_loggia_2w` — Venetian Gothic triple-trefoil marble loggia window (`2x2`)
  2. `c49_canal_water_steps_2x1`          — Carved Istrian-stone canal water-step landing stairs (`2x1`)
  3. `c49_sign_gondola_maker_1x1`         — Gilded Venetian ferro-prow & oar gondola-maker sign (`1x1`)
  4. `c49_roof_lock_wheel_2x2`            — Brick & iron canal sluice lock-wheel winch housing (`2x2`)
  5. `c49_roof_altana_terrace_3x2`        — Rooftop Venetian wooden `altana` sun-terrace deck (`3x2`)
  6. `c49_canal_portcullis_arch_2x2`      — Fortified arched canal water-gate portcullis (`2x2`)

- Compiles 20 genuinely diverse Canal, Water-Arch, Bruges & Venetian Waterfront buildings:
  1. `c49_venetian_altana_townhouse`      — 베네치아 알타나 협소 수변 주택 (5x10, medium, town)
  2. `c49_single_arch_gondola_boathouse`  — 단일 수문 곤돌라 정박·보관소 (9x8, large, harbour) [Featured GIF]
  3. `c49_twin_arch_spice_depot`          — 쌍아치 수문 운하 향신료 보세창고 (12x9, large, harbour)
  4. `c49_venetian_marble_palazzo`        — 베네치아 대리석 대상인 수상궁 (13x10, large, harbour)
  5. `c49_arched_waterside_espresso_cafe` — 수변 아치 테라스 에스프레소 카페 (10x8, large, town)
  6. `c49_canal_lock_keeper_sluice`       — 운하 갑문지기의 수문 권양소 (11x9, large, harbour)
  7. `c49_canal_bridge_jeweler_shop`      — 운하 지붕다리 보석세공 상점 (11x9, large, town)
  8. `c49_bruges_brick_guildhouse`        — 브뤼헤 적벽돌 운하 상인길드관 (9x10, large, town)
  9. `c49_venetian_mask_boutique`         — 베네치아 카니발 가면 부티크 (8x9, large, town)
  10. `c49_murano_glassblower_atelier`    — 무라노 수변 유리공예 가마 공방 (10x9, large, harbour)
  11. `c49_waterside_ferry_booth`         — 수변 수상택시·나룻배 매표소 (6x7, medium, harbour)
  12. `c49_canal_boatyard_shed`           — 운하 소형선박·곤돌라 수리창 (11x8, large, harbour)
  13. `c49_stepped_canal_townhomes`       — 쌍현관 단차 운하 연립 타운홈 (10x10, medium, town, 2 doors)
  14. `c49_waterfront_customs_weigh_station` — 수변 세관·화물 계량청 (12x9, large, harbour)
  15. `c49_canal_arch_grain_mill`         — 운하 수차·수문 곡물 제분소 (11x9, large, harbour)
  16. `c49_venetian_courtyard_inn`        — 베네치아 중정 아케이드 수변 여관 (13x10, large, harbour)
  17. `c49_marble_canal_art_pavilion`     — 백대리석 수변 비엔날레 예술 파빌리온 (10x9, large, town)
  18. `c49_canal_water_gate_bastion`      — 성채 수문 포트컬리스 요새 (12x10, large, harbour)
  19. `c49_waterside_bookshop_print_loft` — 수변 고서점·활판 인쇄 다락방 (8x9, large, town)
  20. `c49_doge_canal_exchange_hall`      — 총독부 대운하 교역·집회 대청 (14x11, xlarge, harbour)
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

PACK_SLUG = "cat49_canal_venetian_20"
PACK_TITLE = "베네치아·운하·수문아치 수변 건축 20종"
OUT_DIR = REPO_ROOT / "tiledata/beodeul-city/bgen-v1/catalog100" / PACK_SLUG
PARTS_DIR = OUT_DIR / "parts"

CANONICAL_INTERIORS = {
    "house",
    "shop",
    "tavern",
    "inn",
    "warehouse",
    "great_hall",
    "guard_room",
    "waiting_room",
    "workshop",
    "mill",
}

# =============================================================================
# Locked 91-color `beodeul-city.json` Palette Tokens (zero #000000, binary alpha)
# =============================================================================

# Forged Iron / Slate / Ashlar Grey Ramp
SHD0 = pal_color("#22150c")
I0 = pal_color("#262729")
I1 = pal_color("#37383c")
I2 = pal_color("#4b4b52")
I3 = pal_color("#5a5b62")
I4 = pal_color("#777579")
I5 = pal_color("#797a84")
I6 = pal_color("#929391")
I7 = pal_color("#a8aaa7")
I8 = pal_color("#c4c6c3")

# Istrian Marble / Limestone / Plaster Ramp
WHT = pal_color("#f7fdff")
CRM = pal_color("#dee0dd")
LM_PALE = pal_color("#f4ddcc")
LM_SUN = pal_color("#f0d9c9")
LM_WARM = pal_color("#ecd6c6")
LM_IVORY = pal_color("#ebd5c5")
LM_SAND = pal_color("#e5d4c3")
LM_BUFF = pal_color("#d9d2be")
LM_MID = pal_color("#c8b5a8")
LM_SHD = pal_color("#bcaaa0")
LM_MORTAR = pal_color("#ad9d94")
LM_DK = pal_color("#867972")

# Venetian Lagoon / Canal Water / Cobalt Ramp
B0 = pal_color("#071528")
B1 = pal_color("#201e45")
B2 = pal_color("#212d42")
B3 = pal_color("#2e2b66")
B4 = pal_color("#524cb1")
B5 = pal_color("#5650b5")
B6 = pal_color("#cbc6e5")
B7 = pal_color("#ccc7e6")
TEAL_DK = pal_color("#374243")
PAT_MD = pal_color("#5b6667")
TEAL_HI = pal_color("#3fa2ae")

# Flemish Brick / Terracotta / Venetian Velvet Crimson Ramp
R_DK = pal_color("#502120")
R_DEEP = pal_color("#6b2c2b")
R_MID = pal_color("#863736")
R_SEAL = pal_color("#8a3837")
R_BRT = pal_color("#923b3a")
R_VIV = pal_color("#a40100")
R_CLINKER = pal_color("#9a5d39")
R_CORAL = pal_color("#b85530")
R_FLAME = pal_color("#c87937")
R_AMBER = pal_color("#c97a33")

# Seasoned Oak / Altana Larch / Brass & Warm Window Glow
W0 = pal_color("#22150c")
W1 = pal_color("#312210")
W2 = pal_color("#452a17")
W3 = pal_color("#573921")
W4 = pal_color("#653f23")
W5 = pal_color("#744c2a")
W6 = pal_color("#885a26")
W7 = pal_color("#ae6930")
W8 = pal_color("#ba7033")
W_HI = pal_color("#c69250")
G_GOLD = pal_color("#fbc10d")
G_PALE = pal_color("#f0df97")

# Canal Moss / Planter Foliage Greens
F0 = pal_color("#3f723e")
F1 = pal_color("#618c3b")
F2 = pal_color("#729c44")
F3 = pal_color("#84ab52")
F_HI = pal_color("#8bb14e")

COMMON_VENETIAN_CANAL_TAGS = [
    "버들항",
    "운하",
    "수변",
    "베네치아",
    "수상도시",
    "석축",
    "항구",
    "beodeul",
    "canal",
    "venetian",
    "waterfront",
    "waterside",
    "quayside",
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

    def add_drop_shadow_se(self, col: tuple[int, int, int, int] = SHD0) -> None:
        op = self.arr[:, :, 3] == 255
        for y in range(self.h):
            for x in range(self.w):
                if op[y, x]:
                    continue
                if (x > 0 and op[y, x - 1]) or (y > 0 and op[y - 1, x]):
                    self.arr[y, x] = col

    def to_opaque_image(self) -> Image.Image:
        assert bool((self.arr[:, :, 3] == 255).all()), "Opaque lower part must be 100% opaque"
        return Image.fromarray(self.arr, mode="RGBA")

    def to_overlay_image(self) -> Image.Image:
        for ty in range(self.ht):
            for tx in range(self.wt):
                sub = self.arr[ty * 16 : (ty + 1) * 16, tx * 16 : (tx + 1) * 16, 3]
                assert not bool((sub == 255).all()), (
                    f"Overlay cell ({tx},{ty}) is 100% opaque; must keep transparent pixels for 2-layer upper!"
                )
        return Image.fromarray(self.arr, mode="RGBA")


# =============================================================================
# PART A — AUTHOR 6 NEW VENETIAN & CANAL SIGNATURE PARTS (`c49_*`)
# =============================================================================


def _build_win_venetian_trefoil_loggia_2w() -> Image.Image:
    """`2x2` (`32x32`) Venetian Gothic triple-trefoil marble loggia window (`trifora`)."""
    cv = GridCanvas(2, 2)

    # 1. Sculpted Istrian-marble cable-moulded outer frame (`x=3..28, y=2..23`)
    cv.hline(4, 27, 2, WHT)
    cv.hline(3, 28, 3, LM_PALE)
    cv.hline(3, 28, 4, LM_MID)
    cv.rect(4, 5, 27, 23, LM_PALE)
    cv.vline(3, 4, 23, WHT)
    cv.vline(28, 4, 23, LM_DK)
    cv.vline(29, 5, 25, I1)  # crisp 3/4 east cast shadow

    # Crimson-and-gold spandrel inlay band (`x=5..26, y=5..9`) with twin quatrefoil medallions
    cv.rect(5, 5, 26, 9, R_SEAL)
    for qx in (11, 20):
        cv.rect(qx - 1, 6, qx + 1, 8, WHT)
        cv.px(qx, 7, G_GOLD)
        cv.px(qx - 1, 6, R_DEEP)
        cv.px(qx + 1, 8, LM_MID)

    # 2. Three cusped Venetian ogee-trefoil arched openings (`x=6..10`, `13..18`, `21..25`)
    bays = [(6, 10), (13, 18), (21, 25)]
    for bx0, bx1 in bays:
        mid_l = (bx0 + bx1) // 2
        mid_r = (bx0 + bx1 + 1) // 2
        # Ogee pointed apex (`y=6..9`)
        cv.px(mid_l, 6, WHT)
        cv.px(mid_r, 6, WHT)
        cv.hline(bx0 + 1, bx1 - 1, 7, WHT)
        cv.hline(bx0, bx1, 8, LM_IVORY)
        # Warm golden leaded-glass interior (`y=8..22`)
        for py in range(8, 23):
            for px in range(bx0, bx1 + 1):
                if py == 8 and px in (bx0, bx1):
                    col = LM_MID
                elif py == 10 and px in (bx0, bx1):
                    # Trefoil side cusps!
                    col = WHT if px == bx0 else LM_MID
                elif py in (13, 18):
                    col = W2  # horizontal leaded caming
                elif py <= 12:
                    col = WHT if (px == bx0 + 1 and py == 9) else G_PALE
                elif py <= 17:
                    col = G_GOLD if (px + py) % 3 != 0 else G_PALE
                else:
                    col = R_AMBER if (px + py) % 2 == 0 else G_GOLD
                cv.px(px, py, col)

    # 3. Slender twisted Istrian-marble colonnettes & carved capitals (`x=11..12` & `x=19..20`, `y=9..22`)
    for cx0 in (11, 19):
        # Foliate capital (`y=9..10`)
        cv.hline(cx0, cx0 + 1, 9, WHT)
        cv.px(cx0, 10, LM_PALE)
        cv.px(cx0 + 1, 10, G_GOLD)
        # Marble shaft (`y=11..21`)
        for sy in range(11, 22):
            cv.px(cx0, sy, WHT if sy % 2 == 0 else LM_PALE)
            cv.px(cx0 + 1, sy, LM_MID if sy % 2 == 0 else LM_SHD)
        # Attic base (`y=22`)
        cv.hline(cx0, cx0 + 1, 22, WHT)

    # 4. Projecting carved marble balustrade balcony (`x=2..29, y=19..28`) + crimson velvet cloth!
    cv.hline(2, 29, 19, WHT)
    cv.hline(2, 29, 20, LM_MID)
    for bx in range(3, 29, 3):
        cv.vline(bx, 21, 24, WHT)
        cv.vline(bx + 1, 21, 24, LM_SHD)
        cv.px(bx + 2, 22, I1)
        cv.px(bx + 2, 23, I1)
    # Draped Venetian crimson-and-gold brocade tapestry over center rail (`x=13..18, y=19..25`)
    cv.rect(13, 20, 18, 24, R_BRT)
    cv.hline(13, 18, 19, R_FLAME)
    cv.vline(13, 20, 24, R_VIV)
    cv.vline(18, 20, 24, R_DEEP)
    cv.hline(13, 18, 24, G_GOLD)
    cv.px(14, 25, G_PALE)
    cv.px(17, 25, G_GOLD)

    # Moulded stone balcony slab & carved lion-paw corbels (`y=25..28`)
    cv.hline(2, 29, 25, WHT)
    cv.hline(2, 29, 26, LM_MID)
    cv.hline(3, 29, 27, I1)
    for kx in (5, 15, 25):
        cv.rect(kx, 27, kx + 1, 28, LM_SHD)
        cv.px(kx, 27, LM_PALE)
        cv.px(kx + 1, 29, I1)

    return cv.to_overlay_image()


def _build_canal_water_steps_2x1() -> Image.Image:
    """`2x1` (`32x16`) Carved Istrian-stone Venetian canal water-step landing stairs (`riva`)."""
    cv = GridCanvas(2, 1)

    # Leave top outer corners (`x=0..1`, `x=30..31`) transparent so 2px quoin margins & overlay rule hold
    # 1. Flanked carved stone stair cheek-walls (`x=2..5` and `x=26..29`, `y=1..14`)
    for sx0, is_right in ((2, False), (26, True)):
        cv.rect(sx0, 1, sx0 + 3, 13, LM_MID if is_right else LM_PALE)
        cv.hline(sx0, sx0 + 3, 1, WHT)
        cv.vline(sx0, 1, 13, WHT)
        cv.vline(sx0 + 3, 2, 13, I2)
        # Mossy tide-mark on lower cheek blocks (`y=10..13`)
        cv.hline(sx0, sx0 + 3, 10, F1)
        cv.hline(sx0, sx0 + 3, 11, F0)
        cv.rect(sx0, 12, sx0 + 3, 13, TEAL_DK)
    # Brass gondola tie-ring on left cheek (`x=3..4, y=4..6`)
    cv.px(3, 4, G_PALE)
    cv.px(4, 5, G_GOLD)
    cv.px(3, 6, W6)

    # 2. Three descending dressed Istrian-limestone treads (`x=6..25, y=2..11`)
    # Step 1 (dry sunlit upper tread `y=2..4`)
    cv.hline(6, 25, 2, WHT)
    cv.hline(6, 25, 3, LM_PALE)
    cv.hline(6, 25, 4, I3)
    # Step 2 (middle tread `y=5..7`)
    cv.hline(6, 25, 5, WHT)
    cv.hline(6, 25, 6, LM_SAND)
    cv.hline(6, 25, 7, I2)
    # Step 3 (damp mossy lower water-tread `y=8..10`)
    for x in range(6, 26):
        cv.px(x, 8, LM_BUFF if x % 4 != 0 else F2)
        cv.px(x, 9, F1 if x in (7, 8, 14, 15, 22, 23) else PAT_MD)
        cv.px(x, 10, F0 if x % 3 == 0 else TEAL_DK)
    # Vertical stone step joints
    for vx in (11, 16, 21):
        cv.vline(vx, 3, 4, LM_MORTAR)
        cv.vline(vx + 1, 6, 7, LM_DK)

    # 3. Shimmering turquoise-cobalt canal water lapping across bottom (`x=2..29, y=12..15`)
    for y in range(11, 16):
        for x in range(2, 30):
            if y == 11 and (x < 6 or x > 25):
                continue
            if y == 11:
                c = WHT if x in (8, 9, 15, 16, 22) else TEAL_HI
            elif y == 12:
                c = TEAL_HI if (x + y) % 2 == 0 else PAT_MD
            elif y == 13:
                c = WHT if x in (5, 12, 19, 26) else (TEAL_HI if x % 3 != 0 else TEAL_DK)
            elif y == 14:
                c = TEAL_DK if (x % 2 == 0) else B2
            else:
                c = B2 if x % 3 != 0 else TEAL_HI
            cv.px(x, y, c)

    return cv.to_overlay_image()


def _build_sign_gondola_maker_1x1() -> Image.Image:
    """`1x1` (`16x16`) Gilded Venetian gondola-maker (`squero`) ferro-prow & oar guild sign."""
    cv = GridCanvas(1, 1)

    # 1. Forged wrought-iron scroll bracket (`x=1..13, y=1..2`) + brass chains (`x=5, 11`)
    cv.rect(1, 1, 2, 5, I1)
    cv.hline(2, 13, 2, I1)
    cv.px(4, 1, I7)
    cv.px(12, 1, I8)
    cv.px(13, 2, G_GOLD)
    cv.px(5, 3, G_GOLD)
    cv.px(11, 3, G_GOLD)

    # 2. Circular royal-cobalt Venetian guild medallion (`cx=8.0, cy=9.0, r=5.2`)
    for y in range(4, 15):
        for x in range(3, 14):
            d = math.hypot(x - 8.0, y - 9.0)
            if d <= 5.2:
                if d >= 4.2:
                    c = WHT if (x + y < 15) else (G_GOLD if y < 12 else W6)
                elif y >= 12:
                    c = TEAL_HI if x % 2 == 0 else TEAL_DK
                else:
                    c = B5 if x < 8 else B3
                cv.px(x, y, c)

    # 3. Diagonal striped gondolier oar (`(5, 12)` to `(11, 6)`)
    for step in range(7):
        ox = 5 + step
        oy = 12 - step
        cv.px(ox, oy, W_HI if step % 2 == 0 else R_VIV)

    # 4. Iconic gleaming golden Venetian `ferro di prua` (6-bar prow comb `x=6..10, y=5..12`)!
    # Curved S-neck & broad axe-head (`x=6..9, y=5..7`)
    cv.hline(7, 9, 5, WHT)
    cv.hline(6, 9, 6, G_PALE)
    cv.px(6, 7, G_GOLD)
    cv.px(7, 7, WHT)
    # Spine (`x=7, y=7..12`) + 3 crisp horizontal sestieri teeth (`x=8..10, y=7, 9, 11`)
    cv.vline(7, 7, 12, G_PALE)
    for ty in (7, 9, 11):
        cv.px(8, ty, G_GOLD)
        cv.px(9, ty, G_PALE)

    cv.add_drop_shadow_se(SHD0)
    return cv.to_overlay_image()


def _build_roof_lock_wheel_2x2() -> Image.Image:
    """`2x2` (`32x32`) Flemish brick & iron canal sluice lock-wheel winch housing."""
    cv = GridCanvas(2, 2)

    # Ground contact shadow on roof deck (`x=5..28, y=28..29`)
    cv.rect(5, 28, 28, 29, I1)

    # 1. Stout Flemish clinker-brick winch housing pedestal (`x=5..26, y=17..28`)
    cv.hline(4, 27, 16, WHT)
    cv.hline(4, 27, 17, LM_PALE)
    cv.hline(4, 27, 18, LM_MID)
    for y in range(19, 28):
        stagger = 3 if ((y - 19) // 3) % 2 == 1 else 0
        for x in range(5, 27):
            if (y - 19) % 3 == 2 or (x + stagger) % 6 == 0:
                c = LM_MORTAR if x < 20 else LM_DK
            elif x == 5:
                c = LM_SUN
            elif x >= 24:
                c = R_DEEP
            else:
                c = R_FLAME if (x + y) % 3 == 0 else R_CORAL
            cv.px(x, y, c)

    # Recessed dark iron chain-slot well on right (`x=20..24, y=19..27`) + taut iron chain
    cv.rect(20, 19, 24, 27, I0)
    for cy in range(12, 28):
        cv.px(22, cy, I8 if cy % 2 == 0 else I4)
        cv.px(23, cy, I2)

    # 2. Twin heavy cast-iron A-frame axle bearings (`x=11..15, y=10..17`)
    cv.rect(12, 10, 14, 16, I2)
    cv.vline(12, 10, 16, I6)

    # 3. Large spoked cast-iron & brass sluice lock-wheel (`cx=13.0, cy=11.0, r=7.5`)
    wcx, wcy = 13.0, 11.0
    for y in range(3, 20):
        for x in range(5, 22):
            dx = x - wcx
            dy = y - wcy
            d = math.hypot(dx, dy)
            if 6.2 <= d <= 7.8:
                # Outer cast-iron handwheel rim
                c = WHT if (dx < 0 and dy < 0 and d < 7.1) else (I8 if dx + dy < 2 else I3)
                cv.px(x, y, c)
            elif d < 6.2:
                # 8 radial iron spokes (`0, 45, 90, 135 deg`)
                if abs(dx) <= 0.6 or abs(dy) <= 0.6 or abs( abs(dx) - abs(dy) ) <= 0.55:
                    cv.px(x, y, I7 if dx <= 0 else I3)
    # Gleaming brass central worm-gear hub (`x=11..15, y=9..13`) + top iron gear pinion (`x=16..22, y=10..13`)
    cv.rect(12, 10, 14, 12, G_GOLD)
    cv.px(12, 10, WHT)
    cv.px(13, 11, G_PALE)
    cv.rect(16, 11, 22, 12, I5)
    cv.hline(16, 22, 10, I8)

    return cv.to_overlay_image()


def _build_roof_altana_terrace_3x2() -> Image.Image:
    """`3x2` (`48x32`) Authentic Venetian wooden rooftop `altana` sun-terrace belvedere."""
    cv = GridCanvas(3, 2)

    # 1. Four corner Istrian-stone & red-brick support piers (`pilastrini`, `y=21..29`)
    for px0 in (4, 21, 39):
        cv.rect(px0, 22, px0 + 4, 29, R_CORAL)
        cv.hline(px0, px0 + 4, 22, WHT)
        cv.hline(px0, px0 + 4, 23, LM_PALE)
        cv.vline(px0, 22, 29, R_FLAME)
        cv.vline(px0 + 4, 23, 29, R_DEEP)
        cv.hline(px0, px0 + 5, 30, I1)  # roof contact shadow
    # Open breeze shadow beneath raised wooden deck (`x=8..39, y=23..25`)
    cv.hline(4, 43, 21, W7)
    cv.hline(4, 43, 22, W2)
    cv.hline(9, 38, 23, I1)

    # 2. True 3/4 Seasoned Larch & Oak Plank Deck (`x=4..43, y=9..20` = 12px crisp visible wood deck!)
    for y in range(9, 21):
        for x in range(4, 44):
            if y % 3 == 2:
                c = W3  # horizontal plank seam
            elif (x + (y // 3) * 7) % 11 == 0:
                c = W4  # plank butt joint
            else:
                plank_tone = ((x // 6) + (y // 3)) % 3
                if plank_tone == 0:
                    c = G_PALE if y == 9 else W_HI
                elif plank_tone == 1:
                    c = W8
                else:
                    c = W7
            cv.px(x, y, c)

    # 3. North & Side Wooden Altana Balustrade (`y=3..10`)
    cv.hline(4, 43, 4, G_PALE)  # sunlit top oak handrail
    cv.hline(4, 43, 5, W6)
    for post_x in (4, 10, 16, 22, 28, 34, 40, 43):
        cv.vline(post_x, 3, 9, W_HI if post_x < 34 else W6)
        cv.px(post_x, 3, WHT)  # turned wooden post cap
        if post_x + 1 <= 43:
            cv.vline(post_x + 1, 5, 9, W2)

    # Left & right side rails descending in 3/4 perspective (`x=4..5` and `x=42..43`, `y=9..20`)
    cv.vline(4, 9, 20, G_PALE)
    cv.vline(5, 9, 20, W3)
    cv.vline(42, 9, 20, W_HI)
    cv.vline(43, 9, 20, W2)

    # 4. Charming Venetian Rooftop Details:
    # Left (`x=7..13, y=10..16`): Terracotta citrus/olive planter pot on deck!
    cv.rect(8, 14, 12, 16, R_CORAL)
    cv.hline(7, 13, 13, R_FLAME)
    cv.rect(8, 10, 12, 12, F2)
    cv.px(9, 9, F_HI)
    cv.px(11, 9, G_GOLD)  # tiny sunlit lemon!
    cv.px(8, 11, F_HI)
    cv.px(12, 11, F0)

    # Right (`x=31..39, y=11..16`): Crisp white Venetian linen café table / sun-bench
    cv.hline(32, 38, 12, WHT)
    cv.hline(32, 38, 13, LM_PALE)
    cv.vline(33, 14, 16, W3)
    cv.vline(37, 14, 16, W2)

    # 5. Front South Oak Balustrade (`x=4..43, y=15..21`)
    cv.hline(4, 43, 15, WHT)
    cv.hline(4, 43, 16, W7)
    for post_x in (4, 9, 15, 21, 27, 33, 39, 43):
        cv.vline(post_x, 15, 20, G_PALE if post_x < 35 else W_HI)
        if post_x + 1 <= 43:
            cv.vline(post_x + 1, 17, 20, W2)

    return cv.to_overlay_image()


def _build_canal_portcullis_arch_2x2() -> Image.Image:
    """`2x2` (`32x32`) Fortified arched canal water-gate portcullis (`porta d'acqua`, 100% opaque)."""
    cv = GridCanvas(2, 2)

    # 1. Heavy rusticated Istrian-ashlar & granite Arsenal masonry piers (`0..31, 0..31`)
    for y in range(32):
        course = y // 6
        is_hjoint = (y % 6 == 5)
        stagger = 5 if course % 2 == 1 else 0
        for x in range(32):
            is_vjoint = ((x + stagger) % 10 == 0)
            if y == 0:
                c = WHT if x % 4 != 0 else LM_PALE
            elif y == 1:
                c = LM_MID
            elif y >= 27:
                c = TEAL_DK if (y >= 29 or is_hjoint) else (F0 if (x + y) % 6 == 0 else I3)
            elif is_hjoint or is_vjoint:
                c = I2
            else:
                tex = (x * 3 + y * 5) % 5
                c = LM_PALE if (y % 6 == 0 and tex < 2) else (I7 if tex == 0 else (I6 if tex in (1, 2) else I5))
            cv.px(x, y, c)

    # 2. Bold semicircular rusticated voussoir arch (`cx=15.5, cy=15.0`)
    cx, cy = 15.5, 15.0
    for y in range(2, 32):
        for x in range(3, 29):
            dx = x - cx
            dy = y - cy
            if y <= 15:
                r = math.hypot(dx, dy * 1.05)
                in_open = r < 9.8
                in_ring = 9.8 <= r <= 12.8
            else:
                in_open = abs(dx) < 9.8
                in_ring = 9.8 <= abs(dx) <= 12.4

            if in_ring:
                if y <= 15:
                    ang = math.atan2(-dy, dx)
                    seg = int(round(ang * 9.0 / math.pi))
                    if abs(dx) <= 1.8 and y <= 6:
                        # Gilded winged-lion / shield boss keystone!
                        c = WHT if y == 2 else (G_PALE if dx < 0 else G_GOLD)
                    elif seg % 2 == 0:
                        c = WHT if (dx < 0 and r < 11.4) else LM_PALE
                    else:
                        c = I7 if dx < 0 else I4
                    if r >= 12.1:
                        c = I2
                else:
                    if y % 5 == 0:
                        c = I2
                    elif y >= 25:
                        c = F1 if y == 25 else (F0 if y == 26 else TEAL_DK)
                    else:
                        c = LM_PALE if abs(dx) < 10.9 else I5
                cv.px(x, y, c)

            elif in_open:
                # 3. Spiked Wrought-Iron Water-Gate Portcullis Grille (`y=5..20`) above shimmering canal water (`y=20..31`)!
                is_vbar = x in (8, 11, 14, 17, 20, 23)
                is_hbar = y in (9, 13, 17)
                if y <= 19 and (is_vbar or is_hbar):
                    if is_vbar and is_hbar:
                        c = WHT  # bright iron rivet boss at lattice intersections!
                    elif is_vbar:
                        c = I8 if x in (11, 14, 17) else I5
                    else:
                        c = I6 if y == 9 else I3
                elif y == 20 and is_vbar:
                    c = WHT  # gleaming iron portcullis spike tips hovering just over the water!
                elif y == 21 and is_vbar:
                    c = I6
                elif y <= 18:
                    # Deep vaulted canal passage behind portcullis bars (keep r+g+b >= 60 via B2/I1 so dark0Ratio stays tiny!)
                    c = I1 if (y <= 11 or x <= 8) else B2
                else:
                    # Lapping turquoise-cobalt canal water (`y=19..31`)
                    if y <= 22:
                        c = B2 if (x + y) % 2 == 0 else TEAL_DK
                    elif y <= 27:
                        c = TEAL_DK if (x * 2 + y) % 3 != 0 else PAT_MD
                    else:
                        c = PAT_MD if (x + y) % 2 == 0 else TEAL_DK

                    # Crisp white-and-turquoise canal wavelets!
                    if y == 22 and x in (10, 11, 16, 17, 21):
                        c = TEAL_HI
                    elif y == 25 and x in (8, 9, 13, 14, 15, 19, 20, 23):
                        c = WHT if x in (14, 20) else TEAL_HI
                    elif y == 28 and x in (9, 10, 11, 16, 17, 21, 22, 24):
                        c = WHT if x in (10, 17) else TEAL_HI
                    elif y == 30 and x in (7, 12, 13, 18, 19, 23):
                        c = TEAL_HI

                cv.px(x, y, c)

    return cv.to_opaque_image()


def author_c49_parts() -> list[Path]:
    """Generate and strictly verify all 6 `c49_*` Venetian & canal signature parts."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    authored = [
        ("c49_win_venetian_trefoil_loggia_2w.png", _build_win_venetian_trefoil_loggia_2w(), False),
        ("c49_canal_water_steps_2x1.png", _build_canal_water_steps_2x1(), False),
        ("c49_sign_gondola_maker_1x1.png", _build_sign_gondola_maker_1x1(), False),
        ("c49_roof_lock_wheel_2x2.png", _build_roof_lock_wheel_2x2(), False),
        ("c49_roof_altana_terrace_3x2.png", _build_roof_altana_terrace_3x2(), False),
        ("c49_canal_portcullis_arch_2x2.png", _build_canal_portcullis_arch_2x2(), True),
    ]
    saved: list[Path] = []
    for fname, im, chk_dark in authored:
        saved.append(save_verified_part(im, PARTS_DIR / fname, check_dark0=chk_dark))
    return saved


# =============================================================================
# PART B — ROOF, WALL & SEAM HELPERS (SD1–SD5 + ZERO-DEFECT GUARANTEES)
# =============================================================================


def _flat_parapet_deck(
    x0: int,
    y_north: int,
    w: int,
    deck_rows: int,
    deck_variants: list[str],
    *,
    west_parapet: bool = True,
    east_parapet: bool = True,
) -> list[dict[str, Any]]:
    """Stamp a stone-parapet flat-roof volume (`deck_rows >= 2` -> >=24px visible 3/4 deck!)."""
    assert w >= 2 and deck_rows >= 2
    stamps: list[dict[str, Any]] = []
    x1 = x0 + w - 1
    y_south = y_north + deck_rows

    stamps.append({"part": "rd_parapet_north_nw_1x1" if west_parapet else "rd_parapet_north_m_1x1", "x": x0, "y": y_north})
    for cx in range(x0 + 1, x1):
        stamps.append({"part": "rd_parapet_north_m_1x1", "x": cx, "y": y_north})
    stamps.append({"part": "rd_parapet_north_ne_1x1" if east_parapet else "rd_parapet_north_m_1x1", "x": x1, "y": y_north})

    n_var = len(deck_variants)
    for cy in range(y_north + 1, y_south + 1):
        for cx in range(x0, x1 + 1):
            stamps.append({"part": deck_variants[(cx * 3 + cy) % n_var], "x": cx, "y": cy})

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
    deck_variants: list[str],
    *,
    west_parapet: bool = True,
    east_parapet: bool = True,
) -> list[dict[str, Any]]:
    """Stamp a sculpted Istrian white-marble balustrade flat-roof volume (`deck_rows >= 2`)."""
    assert w >= 2 and deck_rows >= 2
    stamps: list[dict[str, Any]] = []
    x1 = x0 + w - 1
    y_south = y_north + deck_rows

    for cx in range(x0, x1 + 1):
        stamps.append({"part": "c19_parapet_marble_n", "x": cx, "y": y_north})

    n_var = len(deck_variants)
    for cy in range(y_north + 1, y_south + 1):
        for cx in range(x0, x1 + 1):
            stamps.append({"part": deck_variants[(cx * 3 + cy) % n_var], "x": cx, "y": cy})

    for cy in range(y_north + 1, y_south + 1):
        if west_parapet:
            stamps.append({"part": "rd_parapet_west_1x1", "x": x0, "y": cy})
        if east_parapet:
            stamps.append({"part": "rd_parapet_east_1x1", "x": x1, "y": cy})

    for cx in range(x0, x1 + 1):
        stamps.append({"part": "c19_parapet_marble_s", "x": cx, "y": y_south})
    return stamps


def _brick_parapet_deck(
    x0: int,
    y_north: int,
    w: int,
    deck_rows: int,
    deck_variants: list[str],
    *,
    west_parapet: bool = True,
    east_parapet: bool = True,
) -> list[dict[str, Any]]:
    """Stamp a warm Flemish-brick / terracotta parapet flat-roof volume (`deck_rows >= 2`)."""
    assert w >= 2 and deck_rows >= 2
    stamps: list[dict[str, Any]] = []
    x1 = x0 + w - 1
    y_south = y_north + deck_rows

    for cx in range(x0, x1 + 1):
        stamps.append({"part": "c25_brick_parapet_n", "x": cx, "y": y_north})

    n_var = len(deck_variants)
    for cy in range(y_north + 1, y_south + 1):
        for cx in range(x0, x1 + 1):
            stamps.append({"part": deck_variants[(cx * 3 + cy) % n_var], "x": cx, "y": cy})

    for cy in range(y_north + 1, y_south + 1):
        if west_parapet:
            stamps.append({"part": "rd_parapet_west_1x1", "x": x0, "y": cy})
        if east_parapet:
            stamps.append({"part": "rd_parapet_east_1x1", "x": x1, "y": cy})

    for cx in range(x0, x1 + 1):
        stamps.append({"part": "c25_brick_parapet_s", "x": cx, "y": y_south})
    return stamps


def _hip_roof_span(x0: int, y: int, w: int, left_2x3: str, mids_1x3: list[str], right_2x3: str) -> list[dict[str, Any]]:
    """Stamp a full 3-row (`48px`) 3/4 hipped roof across `x0 .. x0+w-1` (`w >= 4`)."""
    assert w >= 4
    out: list[dict[str, Any]] = [{"part": left_2x3, "x": x0, "y": y}]
    for i, cx in enumerate(range(x0 + 2, x0 + w - 2)):
        out.append({"part": mids_1x3[i % len(mids_1x3)], "x": cx, "y": y})
    out.append({"part": right_2x3, "x": x0 + w - 2, "y": y})
    return out


def _tc2_hip_roof_span(x0: int, y: int, w: int) -> list[dict[str, Any]]:
    return _hip_roof_span(x0, y, w, "tc2_roof_main_l", ["tc2_roof_main_mA", "tc2_roof_main_mB"], "tc2_roof_main_r")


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


def _backed_wall_span(
    x: int,
    y: int,
    w: int,
    left: str,
    mids: list[str],
    right: str,
    *,
    backing: tuple[str, list[str], str] = ("ge_wall_stone_l", ["ge_wall_stone_mA", "ge_wall_stone_mB"], "ge_wall_stone_r"),
) -> list[dict[str, Any]]:
    """Stamp a 2h wall span backed by 100% full-width stone masonry so 2px quoin margins never leak sky."""
    return [
        {"macro": "wall_span", "x": x, "y": y, "w": w, "left": backing[0], "mids": backing[1], "right": backing[2]},
        {"macro": "wall_span", "x": x, "y": y, "w": w, "left": left, "mids": mids, "right": right},
    ]


def _backed_band_span(x: int, y: int, w: int, left: str, mids: list[str], right: str) -> list[dict[str, Any]]:
    return [
        {"macro": "band_span", "x": x, "y": y, "w": w, "left": "ge_band_stone_l", "mids": ["ge_band_stone_m"], "right": "ge_band_stone_r"},
        {"macro": "band_span", "x": x, "y": y, "w": w, "left": left, "mids": mids, "right": right},
    ]


# =============================================================================
# PART C — ASSEMBLE 20 DISTINCT CANAL, BRUGES & VENETIAN WATERFRONT BUILDINGS
# =============================================================================


def build_20_canal_venetian_buildings() -> list[dict[str, Any]]:
    slate_tiles = ["c11_slab_slate_a", "c11_slab_slate_b"]
    stone_tiles = ["c11_slab_stone_a", "c11_slab_stone_b"]
    copper_tiles = ["c12_roof_copper_flat_a", "c12_roof_copper_flat_b"]
    timber_tiles = ["c12_roof_timber_flat_a", "c12_roof_timber_flat_b"]
    flemish_brick_tiles = ["c23_slab_flemish_brick_a", "c23_slab_flemish_brick_b"]
    marble_tiles = ["c19_slab_marble_coffer_1x1", "c20_slab_marble_a", "c20_slab_marble_b"]
    fort_stone_tiles = ["c21_slab_fort_stone_a", "c21_slab_fort_stone_b"]

    buildings: list[dict[str, Any]] = []

    # =========================================================================
    # 1. `c49_venetian_altana_townhouse` — 베네치아 알타나 협소 수변 주택 (5x10, town)
    # =========================================================================
    st_01: list[dict[str, Any]] = [
        *_brick_parapet_deck(0, 1, 5, 2, flemish_brick_tiles),
        {"part": "c49_roof_altana_terrace_3x2", "x": 1, "y": 0},
        {"macro": "wall_span", "x": 0, "y": 4, "w": 5, "left": "c26_wall_stucco_l", "mids": ["c26_wall_stucco_m"], "right": "c26_wall_stucco_r"},
        {"part": "c49_win_venetian_trefoil_loggia_2w", "x": 1, "y": 4},
        {"part": "sl_win_balustrade_1w", "x": 3, "y": 4},
        {"macro": "wall_span", "x": 0, "y": 6, "w": 5, "left": "c26_wall_stucco_l", "mids": ["c26_wall_stucco_m"], "right": "c26_wall_stucco_r"},
        {"part": "c23_win_canal_balcony_2w", "x": 1, "y": 6},
        {"part": "ci_win_green_1w", "x": 3, "y": 6},
        *_backed_wall_span(
            0, 8, 5,
            "rm_wall_rustic1f_l", ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"], "rm_wall_rustic1f_r",
            backing=("ge_wall_plinth_l", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),
        ),
        {"part": "addon_lantern_lit", "x": 0, "y": 8},
        {"part": "cavity_arch_2x2", "x": 1, "y": 8},
        {"part": "c01_sign_home_wreath_1x1", "x": 3, "y": 8},
        {"part": "c49_canal_water_steps_2x1", "x": 3, "y": 9},
    ]
    buildings.append({
        "id": "c49_venetian_altana_townhouse",
        "name": "베네치아 알타나 협소 수변 주택",
        "enName": "Skinny Venetian Altana Canal House",
        "description": "목조 옥상 일광 테라스(알타나)와 삼엽 트레포일 대리석 로지아 창, 제라늄 수변 발코니, 이스트리아 석재 물계단이 어우러진 5×10 베네치아 협소 주택.",
        "cat": "town",
        "interior": ["house"],
        "tags": [
            *COMMON_VENETIAN_CANAL_TAGS,
            "알타나", "협소주택", "옥상테라스", "트레포일", "물계단", "민가", "수변주택",
            "altana", "skinny-house", "townhouse", "trefoil", "water-steps", "house",
        ],
        "width": 5,
        "height": 10,
        "stamps": st_01,
        "doorEvents": [
            {"x": 1, "y": 8, "w": 2, "h": 2, "cavity": "cavity_arch_2x2", "doorClosed": "door_arch_iron_f0", "doorStrip": "door_arch_iron_strip"},
        ],
    })

    # =========================================================================
    # 2. `c49_single_arch_gondola_boathouse` — 단일 수문 곤돌라 정박·보관소 (9x8, harbour)
    #    [Featured GIF index = 1!]
    # =========================================================================
    st_02: list[dict[str, Any]] = [
        # Right 4w Lower 1-Story Flat-Deck Tackle & Entry Wing (`x=5..8, y=2..7`)
        *_flat_parapet_deck(5, 2, 4, 2, timber_tiles, west_parapet=False, east_parapet=True),
        {"part": "c22_addon_ferry_oars_2x1", "x": 6, "y": 3},
        *_slate_eave_span(5, 5, 4, right_cap=True),
        {"macro": "wall_span", "x": 5, "y": 6, "w": 4, "left": "ge_wall_plinth_m", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r"},
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 6},
        {"part": "cavity_double_2x2", "x": 5, "y": 6},
        {"part": "c23_sign_ferry_boat_1x1", "x": 7, "y": 6},
        {"part": "addon_lantern_lit", "x": 8, "y": 6},
        {"part": "c49_canal_water_steps_2x1", "x": 7, "y": 7},

        # Left 5w Taller 2-Story Pitched-Timber Gondola Slip Boathouse (`x=0..4, y=0..7`)
        *_hip_roof_span(0, 0, 5, "wt_roof_l", ["wt_roof_mA", "wt_roof_mB"], "wt_roof_r"),
        {"part": "c23_roof_gondola_hoist_2x1", "x": 2, "y": 2},
        *_backed_wall_span(0, 3, 5, "wt_wall_clap2f_l", ["wt_wall_clap2f_mA", "wt_wall_clap2f_mB"], "wt_wall_clap2f_r"),
        {"part": "wt_win_timber_lit_2w", "x": 1, "y": 3},
        {"part": "wt_win_porthole_1w", "x": 3, "y": 3},
        *_backed_band_span(0, 5, 5, "wt_band_l", ["wt_band_m"], "wt_band_r"),
        {"macro": "wall_span", "x": 0, "y": 6, "w": 5, "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r"},
        {"part": "addon_lantern_lit", "x": 0, "y": 6},
        {"part": "c23_canal_arch_plinth_2x2", "x": 1, "y": 6},
        {"part": "c49_sign_gondola_maker_1x1", "x": 3, "y": 6},
        {"part": "wt_win_porthole_1w", "x": 4, "y": 6},
    ]
    buildings.append({
        "id": "c49_single_arch_gondola_boathouse",
        "name": "단일 수문 곤돌라 정박·보관소",
        "enName": "Single-Arch Canal Gondola Boathouse",
        "description": "청록빛 수문 아치로 곤돌라가 드나드는 2층 목조 박공 정박고와 노 거치대·물계단을 갖춘 우측 1층 평지붕 선구 창고가 맞물린 보트하우스.",
        "cat": "harbour",
        "interior": ["warehouse", "workshop"],
        "tags": [
            *COMMON_VENETIAN_CANAL_TAGS,
            "곤돌라", "보트하우스", "선박고", "단일수문", "정박소", "창고", "공방",
            "gondola", "boathouse", "single-arch", "boat-slip", "warehouse", "workshop",
        ],
        "width": 9,
        "height": 8,
        "stamps": st_02,
        "doorEvents": [
            {"x": 5, "y": 6, "w": 2, "h": 2, "cavity": "cavity_double_2x2", "doorClosed": "door_tavern_double_f0", "doorStrip": "door_tavern_double_strip"},
        ],
    })

    # =========================================================================
    # 3. `c49_twin_arch_spice_depot` — 쌍아치 수문 운하 향신료 보세창고 (12x9, harbour)
    # =========================================================================
    st_03: list[dict[str, Any]] = [
        # Left 7w 2-Story Copper-Deck Twin-Arch Canal Unloading Bay (`x=0..6, y=1..8`)
        *_flat_parapet_deck(0, 1, 7, 2, copper_tiles, east_parapet=True),
        {"part": "c12_roof_cargo_hoist_2x2", "x": 1, "y": 1},
        {"part": "c23_roof_gondola_hoist_2x1", "x": 4, "y": 3},
        *_backed_wall_span(0, 4, 7, "bg_wall_brick2f_l", ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"], "bg_wall_brick2f_r"),
        {"part": "c10_win_hayloft_door_2w", "x": 1, "y": 4},
        {"part": "c25_win_spice_shutter_2w", "x": 4, "y": 4},
        *_backed_band_span(0, 6, 7, "bg_band_l", ["bg_band_m"], "bg_band_r"),
        {"macro": "wall_span", "x": 0, "y": 7, "w": 7, "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_m"},
        {"part": "c14_sign_tea_spice_1x1", "x": 0, "y": 7},
        {"part": "c23_canal_arch_plinth_2x2", "x": 1, "y": 7},
        {"part": "addon_lantern_lit", "x": 3, "y": 7},
        {"part": "c23_canal_arch_plinth_2x2", "x": 4, "y": 7},
        {"part": "c12_ao_seam_left_1x3", "x": 6, "y": 4},
        {"part": "c12_ao_seam_left_1x3", "x": 6, "y": 6},

        # Right 5w Taller 3-Story Hipped-Roof Spice Tally Tower (`x=7..11, y=0..8`)
        *_hip_roof_span(7, 0, 5, "bg_roof_l", ["bg_roof_mA", "bg_roof_mB"], "bg_roof_r"),
        *_backed_wall_span(7, 3, 5, "bg_wall_brick2f_l", ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"], "bg_wall_brick2f_r"),
        {"part": "bg_win_arch_lit_2w", "x": 8, "y": 3},
        {"part": "bg_win_merchant_1w", "x": 10, "y": 3},
        *_backed_wall_span(7, 5, 5, "bg_wall_brick2f_l", ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"], "bg_wall_brick2f_r"),
        {"part": "c25_win_spice_shutter_2w", "x": 8, "y": 5},
        {"part": "bg_win_merchant_1w", "x": 10, "y": 5},
        *_backed_wall_span(
            7, 7, 5,
            "bg_wall_slate1f_l", ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"], "bg_wall_slate1f_r",
            backing=("ge_wall_plinth_m", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),
        ),
        {"part": "addon_lantern_lit", "x": 7, "y": 7},
        {"part": "cavity_double_2x2", "x": 8, "y": 7},
        {"part": "c23_quay_pier_wall_2x1", "x": 10, "y": 8},
        {"part": "c06_sign_anchor_1x1", "x": 10, "y": 7},
    ]
    buildings.append({
        "id": "c49_twin_arch_spice_depot",
        "name": "쌍아치 수문 운하 향신료 보세창고",
        "enName": "Twin-Arch Canal Spice Depot",
        "description": "화물 바지선이 나란히 접안하는 쌍둥이 석조 수문 아치와 동판 평지붕 크레인 하역동 옆에 3층 적벽돌 향신료 검수탑이 솟은 운하 보세창고.",
        "cat": "harbour",
        "interior": ["warehouse"],
        "tags": [
            *COMMON_VENETIAN_CANAL_TAGS,
            "향신료창고", "보세창고", "쌍아치", "수문창고", "화물창고", "무역창고", "창고",
            "spice-depot", "twin-arch", "warehouse", "canal-depot", "cargo-hoist",
        ],
        "width": 12,
        "height": 9,
        "stamps": st_03,
        "doorEvents": [
            {"x": 8, "y": 7, "w": 2, "h": 2, "cavity": "cavity_double_2x2", "doorClosed": "door_tavern_double_f0", "doorStrip": "door_tavern_double_strip"},
        ],
    })

    # =========================================================================
    # 4. `c49_venetian_marble_palazzo` — 베네치아 대리석 대상인 수상궁 (13x10, harbour)
    # =========================================================================
    st_04: list[dict[str, Any]] = [
        # Flanking Left (`x=0..3`) & Right (`x=9..12`) 2-Story Venetian Diaper Loggia Wings (`y=2..9`)
        *_marble_parapet_deck(0, 2, 4, 2, marble_tiles, west_parapet=True, east_parapet=False),
        {"part": "c20_roof_cypress_urn_1x2", "x": 1, "y": 1},
        {"macro": "wall_span", "x": 0, "y": 5, "w": 4, "left": "eu_venice_diaper_l", "mids": ["eu_venice_diaper_mA", "eu_venice_diaper_mB"], "right": "eu_venice_diaper_mA"},
        {"part": "c23_win_canal_balcony_2w", "x": 1, "y": 5},
        *_backed_band_span(0, 7, 4, "rm_band_l", ["rm_band_m"], "rm_band_m"),
        *_backed_wall_span(
            0, 8, 4,
            "rm_wall_rustic1f_l", ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"], "rm_wall_rustic1f_mA",
            backing=("ge_wall_plinth_l", ["ge_wall_plinth_m"], "ge_wall_plinth_m"),
        ),
        {"part": "addon_lantern_lit", "x": 0, "y": 8},
        {"part": "c41_addon_stained_transom_2x1", "x": 1, "y": 8},
        {"part": "c49_canal_water_steps_2x1", "x": 1, "y": 9},
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 5},
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 7},

        *_marble_parapet_deck(9, 2, 4, 2, marble_tiles, west_parapet=False, east_parapet=True),
        {"part": "c20_roof_cypress_urn_1x2", "x": 11, "y": 1},
        {"macro": "wall_span", "x": 9, "y": 5, "w": 4, "left": "eu_venice_diaper_mA", "mids": ["eu_venice_diaper_mB", "eu_venice_diaper_mA"], "right": "eu_venice_diaper_r"},
        {"part": "c23_win_canal_balcony_2w", "x": 10, "y": 5},
        *_backed_band_span(9, 7, 4, "rm_band_m", ["rm_band_m"], "rm_band_r"),
        *_backed_wall_span(
            9, 8, 4,
            "rm_wall_rustic1f_mA", ["rm_wall_rustic1f_mB", "rm_wall_rustic1f_mA"], "rm_wall_rustic1f_r",
            backing=("ge_wall_plinth_m", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),
        ),
        {"part": "c41_addon_stained_transom_2x1", "x": 10, "y": 8},
        {"part": "addon_lantern_lit", "x": 12, "y": 8},
        {"part": "c49_canal_water_steps_2x1", "x": 10, "y": 9},
        {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 8},

        # Central 5w Taller 3-Story Gilded-Dome Istrian Marble Palazzo Corps (`x=4..8, y=0..9`)
        *_marble_parapet_deck(4, 0, 5, 2, marble_tiles),
        {"part": "c33_roof_gilded_dome_3x2", "x": 5, "y": 0},
        *_backed_wall_span(4, 3, 5, "rm_wall_marble2f_l", ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"], "rm_wall_marble2f_r"),
        {"part": "c49_win_venetian_trefoil_loggia_2w", "x": 5, "y": 3},
        {"part": "sl_win_balustrade_1w", "x": 7, "y": 3},
        *_backed_wall_span(4, 5, 5, "rm_wall_marble2f_l", ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"], "rm_wall_marble2f_r"),
        {"part": "c20_banner_royal_1x2", "x": 4, "y": 5},
        {"part": "c49_win_venetian_trefoil_loggia_2w", "x": 5, "y": 5},
        {"part": "c20_banner_royal_1x2", "x": 8, "y": 5},
        *_backed_band_span(4, 7, 5, "rm_band_l", ["rm_band_m"], "rm_band_r"),
        {"part": "c33_crest_crown_2x1", "x": 5, "y": 7},
        *_backed_wall_span(
            4, 8, 5,
            "rm_wall_rustic1f_l", ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"], "rm_wall_rustic1f_r",
            backing=("ge_wall_plinth_l", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),
        ),
        {"part": "ge_portico_col_1x2", "x": 4, "y": 8},
        {"part": "rm_cavity_marble_2x2", "x": 5, "y": 8},
        {"part": "ge_portico_col_1x2", "x": 7, "y": 8},
        {"part": "c49_sign_gondola_maker_1x1", "x": 8, "y": 8},
    ]
    buildings.append({
        "id": "c49_venetian_marble_palazzo",
        "name": "베네치아 대리석 대상인 수상궁",
        "enName": "Venetian Marble Merchant Palazzo",
        "description": "황금 돔이 솟은 중앙 3층 이스트리아 백대리석 본관의 2단 트레포일 로지아 양옆으로, 분홍 마름모 대리석 익랑과 쌍둥이 수변 물계단이 대칭으로 펼쳐진 수상 상인궁.",
        "cat": "harbour",
        "interior": ["great_hall", "house"],
        "tags": [
            *COMMON_VENETIAN_CANAL_TAGS,
            "팔라초", "상인궁", "백대리석", "수상궁전", "트레포일", "로지아", "대저택",
            "palazzo", "marble-palazzo", "merchant-palace", "great-hall", "house", "loggia",
        ],
        "width": 13,
        "height": 10,
        "stamps": st_04,
        "doorEvents": [
            {"x": 5, "y": 8, "w": 2, "h": 2, "cavity": "rm_cavity_marble_2x2", "doorClosed": "door_arch_iron_f0", "doorStrip": "door_arch_iron_strip"},
        ],
    })

    # =========================================================================
    # 5. `c49_arched_waterside_espresso_cafe` — 수변 아치 테라스 에스프레소 카페 (10x8, town)
    # =========================================================================
    st_05: list[dict[str, Any]] = [
        # Right 4w Lower 1-Story Arched Pastry & Espresso Loggia (`x=6..9, y=3..7`)
        *_brick_parapet_deck(6, 3, 4, 2, flemish_brick_tiles, west_parapet=False, east_parapet=True),
        {"part": "c13_roof_potted_herbs_2x1", "x": 7, "y": 4},
        {"macro": "wall_span", "x": 6, "y": 6, "w": 4, "left": "c26_wall_stucco_m", "mids": ["c26_wall_stucco_m"], "right": "c26_wall_stucco_r"},
        {"part": "c26_loggia_arch_2x2", "x": 6, "y": 6},
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 6},
        {"part": "c02_win_bakery_display_2w", "x": 8, "y": 6},

        # Left 6w Taller 2-Story Rooftop-Umbrella Espresso Salon (`x=0..5, y=0..7`)
        *_brick_parapet_deck(0, 1, 6, 2, flemish_brick_tiles),
        {"part": "c41_roof_cafe_umbrellas_3x2", "x": 1, "y": 0},
        {"macro": "wall_span", "x": 0, "y": 4, "w": 6, "left": "c26_wall_stucco_l", "mids": ["c26_wall_stucco_m"], "right": "c26_wall_stucco_r"},
        {"part": "c49_win_venetian_trefoil_loggia_2w", "x": 1, "y": 4},
        {"part": "c23_win_canal_balcony_2w", "x": 3, "y": 4},
        {"macro": "wall_span", "x": 0, "y": 6, "w": 6, "left": "c26_wall_stucco_l", "mids": ["c26_wall_stucco_m"], "right": "c26_wall_stucco_r"},
        {"part": "c14_sign_coffee_1x1", "x": 0, "y": 6},
        {"part": "c15_addon_bistro_awning_2x1", "x": 1, "y": 6},
        {"part": "c03_addon_tavern_table_2x1", "x": 1, "y": 7},
        {"part": "cavity_double_2x2", "x": 3, "y": 6},
        {"part": "addon_lantern_lit", "x": 5, "y": 6},
    ]
    buildings.append({
        "id": "c49_arched_waterside_espresso_cafe",
        "name": "수변 아치 테라스 에스프레소 카페",
        "enName": "Arched Waterside Espresso Cafe",
        "description": "파라솔이 펼쳐진 테라코타 옥상 테라스와 2층 트레포일·꽃 발코니 본관 옆으로, 아치형 로지아와 제과 진열창이 이어진 베네치아 수변 에스프레소 카페.",
        "cat": "town",
        "interior": ["tavern", "shop"],
        "tags": [
            *COMMON_VENETIAN_CANAL_TAGS,
            "에스프레소", "카페", "수변카페", "노천카페", "아치로지아", "디저트", "주점", "상점",
            "espresso-cafe", "waterside-cafe", "bistro", "coffeehouse", "tavern", "shop",
        ],
        "width": 10,
        "height": 8,
        "stamps": st_05,
        "doorEvents": [
            {"x": 3, "y": 6, "w": 2, "h": 2, "cavity": "cavity_double_2x2", "doorClosed": "door_tavern_double_f0", "doorStrip": "door_tavern_double_strip"},
        ],
    })

    # =========================================================================
    # 6. `c49_canal_lock_keeper_sluice` — 운하 갑문지기의 수문 권양소 (11x9, harbour)
    # =========================================================================
    st_06: list[dict[str, Any]] = [
        # Left 6w 2-Story Lock-Wheel Winch & Twin Water-Gate Wing (`x=0..5, y=1..8`)
        *_flat_parapet_deck(0, 2, 6, 2, fort_stone_tiles, west_parapet=True, east_parapet=False),
        {"part": "c49_roof_lock_wheel_2x2", "x": 1, "y": 1},
        {"part": "c23_roof_gondola_hoist_2x1", "x": 3, "y": 4},
        *_backed_wall_span(
            0, 5, 6,
            "bg_wall_brick2f_l", ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"], "bg_wall_brick2f_mA",
            backing=("cf_wall_granite_l", ["cf_wall_granite_mA", "cf_wall_granite_mB"], "cf_wall_granite_mA"),
        ),
        {"part": "bg_win_arch_lit_2w", "x": 1, "y": 5},
        {"part": "c16_sign_gear_1x1", "x": 4, "y": 5},
        {"macro": "wall_span", "x": 0, "y": 7, "w": 6, "left": "cf_wall_granite_pl", "mids": ["cf_wall_granite_pmA", "cf_wall_granite_pmB"], "right": "cf_wall_granite_pmA"},
        {"part": "tw_win_arrow_slit_1w", "x": 0, "y": 7},
        {"part": "c49_canal_portcullis_arch_2x2", "x": 1, "y": 7},
        {"part": "c23_canal_arch_plinth_2x2", "x": 3, "y": 7},
        {"part": "c12_ao_seam_left_1x3", "x": 5, "y": 4},
        {"part": "c12_ao_seam_left_1x3", "x": 5, "y": 6},

        # Right 5w Taller 3-Story Slate-Roofed Lock-Keeper's House (`x=6..10, y=0..8`)
        *_hip_roof_span(6, 0, 5, "sl_roof_hip_l", ["sl_roof_hip_mA", "sl_roof_hip_mB"], "sl_roof_hip_r"),
        {"part": "bg_chimney_2x2", "x": 8, "y": 0},
        *_backed_wall_span(
            6, 3, 5,
            "sl_wall_ashlar_l", ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"], "sl_wall_ashlar_r",
            backing=("cf_wall_granite_l", ["cf_wall_granite_mA", "cf_wall_granite_mB"], "cf_wall_granite_r"),
        ),
        {"part": "sl_win_ashlar_lit_2w", "x": 7, "y": 3},
        {"part": "tw_win_arrow_slit_1w", "x": 9, "y": 3},
        *_backed_wall_span(
            6, 5, 5,
            "sl_wall_ashlar_l", ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"], "sl_wall_ashlar_r",
            backing=("cf_wall_granite_l", ["cf_wall_granite_mA", "cf_wall_granite_mB"], "cf_wall_granite_r"),
        ),
        {"part": "c23_win_canal_balcony_2w", "x": 7, "y": 5},
        {"part": "c23_sign_toll_scale_1x1", "x": 9, "y": 5},
        {"macro": "wall_span", "x": 6, "y": 7, "w": 5, "left": "cf_wall_granite_pl", "mids": ["cf_wall_granite_pmA", "cf_wall_granite_pmB"], "right": "cf_wall_granite_pr"},
        {"part": "addon_lantern_lit", "x": 6, "y": 7},
        {"part": "cavity_arch_2x2", "x": 7, "y": 7},
        {"part": "c09_sign_guard_crest_1x1", "x": 9, "y": 7},
        {"part": "addon_lantern_lit", "x": 10, "y": 7},
        {"part": "c23_quay_pier_wall_2x1", "x": 9, "y": 8},
    ]
    buildings.append({
        "id": "c49_canal_lock_keeper_sluice",
        "name": "운하 갑문지기의 수문 권양소",
        "enName": "Canal Lock-Keeper's Sluice House",
        "description": "벽돌 권양기 핸들 하우징과 쇠창살 포트컬리스 배수문·보조 수문이 나란히 놓인 기계동 옆에 3층 청석 지붕 갑문지기 관사가 결합된 운하 갑문 관리소.",
        "cat": "harbour",
        "interior": ["workshop", "guard_room"],
        "tags": [
            *COMMON_VENETIAN_CANAL_TAGS,
            "갑문지기", "수문권양소", "갑문", "권양기", "포트컬리스", "치수소", "공방", "초소",
            "lock-keeper", "sluice-house", "canal-lock", "lock-wheel", "portcullis", "workshop", "guard-room",
        ],
        "width": 11,
        "height": 9,
        "stamps": st_06,
        "doorEvents": [
            {"x": 7, "y": 7, "w": 2, "h": 2, "cavity": "cavity_arch_2x2", "doorClosed": "door_arch_iron_f0", "doorStrip": "door_arch_iron_strip"},
        ],
    })

    # =========================================================================
    # 7. `c49_canal_bridge_jeweler_shop` — 운하 지붕다리 보석세공 상점 (11x9, town)
    # =========================================================================
    st_07: list[dict[str, Any]] = [
        # Center 4w Covered Canal-Bridge Gallery (`x=3..6, y=2..8`) spanning `c23_canal_arch_plinth_2x2`!
        *_hip_roof_span(3, 2, 4, "tc_roof_hip_l", ["tc_roof_hip_mA"], "tc_roof_hip_r"),
        {"macro": "wall_span", "x": 3, "y": 5, "w": 4, "left": "c26_wall_stucco_m", "mids": ["c26_wall_stucco_m"], "right": "c26_wall_stucco_m"},
        {"part": "c49_win_venetian_trefoil_loggia_2w", "x": 4, "y": 5},
        {"macro": "wall_span", "x": 3, "y": 7, "w": 4, "left": "ge_wall_plinth_m", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_m"},
        {"part": "c23_canal_arch_plinth_2x2", "x": 4, "y": 7},
        {"part": "addon_lantern_lit", "x": 3, "y": 7},
        {"part": "c02_sign_jeweler_1x1", "x": 6, "y": 7},
        {"part": "rd_ao_seam_right_1x2", "x": 3, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 3, "y": 7},
        {"part": "c12_ao_seam_left_1x3", "x": 6, "y": 4},
        {"part": "c12_ao_seam_left_1x3", "x": 6, "y": 6},

        # Left 3w Goldsmith Display Pavilion (`x=0..2, y=0..8`)
        *_brick_parapet_deck(0, 1, 3, 2, flemish_brick_tiles),
        {"part": "c11_roof_chimney_flat_1x2", "x": 0, "y": 0},
        {"macro": "wall_span", "x": 0, "y": 4, "w": 3, "left": "c26_wall_stucco_l", "mids": ["c26_wall_stucco_m"], "right": "c26_wall_stucco_r"},
        {"part": "ci_win_green_shutter_2w", "x": 0, "y": 4},
        {"part": "c02_sign_jeweler_1x1", "x": 2, "y": 4},
        *_terra_eave_span(0, 6, 3, right_cap=True),
        {"macro": "wall_span", "x": 0, "y": 7, "w": 3, "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r"},
        {"part": "c02_win_jeweler_display_2w", "x": 0, "y": 7},

        # Right 4w Taller Cupola-Crowned Master Jeweler's Entrance Tower (`x=7..10, y=0..8`)
        *_marble_parapet_deck(7, 0, 4, 2, marble_tiles),
        {"part": "c08_crown_estate_cupola_2x2", "x": 8, "y": 0},
        {"macro": "wall_span", "x": 7, "y": 3, "w": 4, "left": "c26_wall_stucco_l", "mids": ["c26_wall_stucco_m"], "right": "c26_wall_stucco_r"},
        {"part": "rm_win_juliette_lit_2w", "x": 8, "y": 3},
        {"macro": "wall_span", "x": 7, "y": 5, "w": 4, "left": "c26_wall_stucco_l", "mids": ["c26_wall_stucco_m"], "right": "c26_wall_stucco_r"},
        {"part": "c23_win_canal_balcony_2w", "x": 8, "y": 5},
        {"macro": "wall_span", "x": 7, "y": 7, "w": 4, "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r"},
        {"part": "cavity_arch_2x2", "x": 7, "y": 7},
        {"part": "c02_win_jeweler_display_2w", "x": 9, "y": 7},
    ]
    buildings.append({
        "id": "c49_canal_bridge_jeweler_shop",
        "name": "운하 지붕다리 보석세공 상점",
        "enName": "Covered Canal-Bridge Jewelers' Shop",
        "description": "리알토·베키오 다리처럼 중앙 운하 수문 아치 위로 지붕 덮인 2층 트레포일 보석 회랑이 가로지르고, 좌우에 금세공 쇼윈도와 쿠폴라 탑이 연결된 수상 보석상.",
        "cat": "town",
        "interior": ["shop", "workshop"],
        "tags": [
            *COMMON_VENETIAN_CANAL_TAGS,
            "보석상", "지붕다리", "리알토", "금세공", "보석공방", "교량상점", "상점", "공방",
            "covered-bridge", "jeweler", "rialto", "ponte-vecchio", "bridge-shop", "shop", "workshop",
        ],
        "width": 11,
        "height": 9,
        "stamps": st_07,
        "doorEvents": [
            {"x": 7, "y": 7, "w": 2, "h": 2, "cavity": "cavity_arch_2x2", "doorClosed": "door_arch_iron_f0", "doorStrip": "door_arch_iron_strip"},
        ],
    })

    # =========================================================================
    # 8. `c49_bruges_brick_guildhouse` — 브뤼헤 적벽돌 운하 상인길드관 (9x10, town)
    # =========================================================================
    st_08: list[dict[str, Any]] = [
        # Left 5w 3-Story Pitched-Roof Flemish Brick Guild Hall (`x=0..4, y=1..9`)
        *_hip_roof_span(0, 1, 5, "bg_roof_l", ["bg_roof_mA", "bg_roof_mB"], "bg_roof_r"),
        {"part": "c23_roof_gondola_hoist_2x1", "x": 1, "y": 3},
        *_backed_wall_span(
            0, 4, 5,
            "bg_wall_brick2f_l", ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"], "bg_wall_brick2f_r",
            backing=("tc2_wall_brick1f_l", ["tc2_wall_brick1f_mA", "tc2_wall_brick1f_mB"], "tc2_wall_brick1f_mA"),
        ),
        {"part": "c25_win_dutch_cross_2w", "x": 1, "y": 4},
        {"part": "bg_win_merchant_1w", "x": 3, "y": 4},
        *_backed_wall_span(
            0, 6, 5,
            "bg_wall_brick2f_l", ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"], "bg_wall_brick2f_r",
            backing=("tc2_wall_brick1f_l", ["tc2_wall_brick1f_mA", "tc2_wall_brick1f_mB"], "tc2_wall_brick1f_mA"),
        ),
        {"part": "c23_win_canal_balcony_2w", "x": 1, "y": 6},
        {"part": "c25_sign_tulip_guild_1x1", "x": 3, "y": 6},
        {"macro": "wall_span", "x": 0, "y": 8, "w": 5, "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_m"},
        {"part": "addon_lantern_lit", "x": 0, "y": 8},
        {"part": "cavity_double_2x2", "x": 1, "y": 8},
        {"part": "c07_sign_guild_crest_1x1", "x": 3, "y": 8},
        {"part": "c23_quay_pier_wall_2x1", "x": 3, "y": 9},
        {"part": "c12_ao_seam_left_1x3", "x": 4, "y": 4},
        {"part": "c12_ao_seam_left_1x3", "x": 4, "y": 7},

        # Right 4w Taller 4-Story Clock-Crowned Brick Belfry Wing (`x=5..8, y=0..9`)
        *_flat_parapet_deck(5, 0, 4, 2, slate_tiles),
        {"part": "c19_roof_civic_clock_2x2", "x": 6, "y": 0},
        *_backed_wall_span(
            5, 3, 4,
            "bg_wall_brick2f_l", ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"], "bg_wall_brick2f_r",
            backing=("tc2_wall_brick1f_mA", ["tc2_wall_brick1f_mB", "tc2_wall_brick1f_mA"], "tc2_wall_brick1f_r"),
        ),
        {"part": "bg_win_arch_lit_2w", "x": 6, "y": 3},
        {"macro": "band_span", "x": 5, "y": 5, "w": 4, "left": "ge_band_stone_l", "mids": ["ge_band_stone_m"], "right": "ge_band_stone_r"},
        *_backed_wall_span(
            5, 6, 4,
            "bg_wall_brick2f_l", ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"], "bg_wall_brick2f_r",
            backing=("tc2_wall_brick1f_mA", ["tc2_wall_brick1f_mB", "tc2_wall_brick1f_mA"], "tc2_wall_brick1f_r"),
        ),
        {"part": "bg_win_balcony_2w", "x": 6, "y": 6},
        {"macro": "wall_span", "x": 5, "y": 8, "w": 4, "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r"},
        {"part": "bg_win_arch_lit_2w", "x": 6, "y": 8},
        {"part": "c27_banner_crimson_gold_1x2", "x": 8, "y": 8},
    ]
    buildings.append({
        "id": "c49_bruges_brick_guildhouse",
        "name": "브뤼헤 적벽돌 운하 상인길드관",
        "enName": "Bruges Brick Canal Guildhouse",
        "description": "시계탑 파라펫이 솟은 우측 4층 적벽돌 종루와 십자 격자창·운하 도르래·수변 계류 고리 기단을 갖춘 좌측 3층 상인 회관이 맞물린 브뤼헤풍 운하 길드관.",
        "cat": "town",
        "interior": ["great_hall", "waiting_room"],
        "tags": [
            *COMMON_VENETIAN_CANAL_TAGS,
            "브뤼헤", "길드관", "상인길드", "적벽돌", "종루", "시계탑", "집회장",
            "bruges", "guildhouse", "brick-guild", "belfry", "great-hall", "waiting-room",
        ],
        "width": 9,
        "height": 10,
        "stamps": st_08,
        "doorEvents": [
            {"x": 1, "y": 8, "w": 2, "h": 2, "cavity": "cavity_double_2x2", "doorClosed": "door_tavern_double_f0", "doorStrip": "door_tavern_double_strip"},
        ],
    })

    # =========================================================================
    # 9. `c49_venetian_mask_boutique` — 베네치아 카니발 가면 부티크 (8x9, town)
    # =========================================================================
    st_09: list[dict[str, Any]] = [
        # Right 3w Stepped 2-Story Atelier & Canal Water-Steps Wing (`x=5..7, y=1..8`)
        *_marble_parapet_deck(5, 2, 3, 2, marble_tiles, west_parapet=False, east_parapet=True),
        {"part": "c20_roof_cypress_urn_1x2", "x": 6, "y": 1},
        {"macro": "wall_span", "x": 5, "y": 5, "w": 3, "left": "eu_venice_diaper_mA", "mids": ["eu_venice_diaper_mB"], "right": "eu_venice_diaper_r"},
        {"part": "rm_win_juliette_lit_2w", "x": 5, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 5},
        {"macro": "wall_span", "x": 5, "y": 7, "w": 3, "left": "ge_wall_plinth_m", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r"},
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 7},
        {"part": "c49_sign_gondola_maker_1x1", "x": 5, "y": 7},
        {"part": "c41_addon_stained_transom_2x1", "x": 6, "y": 7},
        {"part": "c49_canal_water_steps_2x1", "x": 6, "y": 8},

        # Left 5w Altana-Crowned Venetian Diaper Mask Boutique (`x=0..4, y=0..8`)
        *_marble_parapet_deck(0, 1, 5, 2, marble_tiles),
        {"part": "c49_roof_altana_terrace_3x2", "x": 1, "y": 0},
        {"macro": "wall_span", "x": 0, "y": 4, "w": 5, "left": "eu_venice_diaper_l", "mids": ["eu_venice_diaper_mA", "eu_venice_diaper_mB"], "right": "eu_venice_diaper_r"},
        {"part": "c49_win_venetian_trefoil_loggia_2w", "x": 1, "y": 4},
        {"part": "c27_banner_crimson_gold_1x2", "x": 4, "y": 4},
        *_marble_eave_span(0, 6, 5),
        {"macro": "wall_span", "x": 0, "y": 7, "w": 5, "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r"},
        {"part": "c27_sign_theater_masks_1x1", "x": 0, "y": 7},
        {"part": "cavity_arch_2x2", "x": 1, "y": 7},
        {"part": "c02_win_tailor_display_2w", "x": 3, "y": 7},
    ]
    buildings.append({
        "id": "c49_venetian_mask_boutique",
        "name": "베네치아 카니발 가면 부티크",
        "enName": "Venetian Carnival Mask Boutique",
        "description": "분홍 마름모 베네치아 벽체와 트레포일 로지아, 진홍 금장 배너와 가면 현판, 옥상 목조 알타나 테라스와 수변 물계단이 화려한 카니발 가면·의상 부티크.",
        "cat": "town",
        "interior": ["shop", "workshop"],
        "tags": [
            *COMMON_VENETIAN_CANAL_TAGS,
            "가면부티크", "카니발", "가면상점", "의상실", "알타나", "부티크", "상점", "공방",
            "carnival-mask", "mask-boutique", "costume-shop", "venetian-mask", "shop", "workshop",
        ],
        "width": 8,
        "height": 9,
        "stamps": st_09,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 2, "cavity": "cavity_arch_2x2", "doorClosed": "door_arch_iron_f0", "doorStrip": "door_arch_iron_strip"},
        ],
    })

    # =========================================================================
    # 10. `c49_murano_glassblower_atelier` — 무라노 수변 유리공예 가마 공방 (10x9, harbour)
    # =========================================================================
    st_10: list[dict[str, Any]] = [
        # Right 5w Skylit Murano Crystal Gallery & Showroom (`x=5..9, y=2..8`)
        *_marble_parapet_deck(5, 2, 5, 2, marble_tiles, west_parapet=False, east_parapet=True),
        {"part": "c14_roof_green_skylight_2x2", "x": 6, "y": 2},
        {"macro": "wall_span", "x": 5, "y": 5, "w": 5, "left": "c26_wall_stucco_m", "mids": ["c26_wall_stucco_m"], "right": "c26_wall_stucco_r"},
        {"part": "c49_win_venetian_trefoil_loggia_2w", "x": 6, "y": 5},
        {"part": "c05_sign_potion_1x1", "x": 8, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 5},
        {"macro": "wall_span", "x": 5, "y": 7, "w": 5, "left": "ge_wall_plinth_m", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r"},
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 7},
        {"part": "cavity_double_2x2", "x": 5, "y": 7},
        {"part": "c02_win_jeweler_display_2w", "x": 7, "y": 7},
        {"part": "c49_sign_gondola_maker_1x1", "x": 9, "y": 7},

        # Left 5w Taller Twin-Stack Brick Glassblowing Furnace Wing (`x=0..4, y=0..8`)
        *_flat_parapet_deck(0, 1, 5, 2, copper_tiles),
        {"part": "c04_chimney_smokestack_2x2", "x": 0, "y": 0},
        {"part": "cg_chimney_alchemist_flue", "x": 3, "y": 0},
        {"macro": "wall_span", "x": 0, "y": 4, "w": 5, "left": "tc2_wall_brick1f_l", "mids": ["tc2_wall_brick1f_mA", "tc2_wall_brick1f_mB"], "right": "tc2_wall_brick1f_r"},
        {"part": "bg_win_arch_lit_2w", "x": 1, "y": 4},
        {"part": "common_win_oculus_1w", "x": 3, "y": 4},
        {"macro": "band_span", "x": 0, "y": 6, "w": 5, "left": "tc2_frieze_brick_l", "mids": ["tc2_frieze_brick_mA", "tc2_frieze_brick_mB"], "right": "tc2_frieze_brick_r"},
        {"macro": "wall_span", "x": 0, "y": 7, "w": 5, "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r"},
        {"part": "c23_canal_arch_plinth_2x2", "x": 0, "y": 7},
        {"part": "c04_addon_pottery_kiln_2x2", "x": 2, "y": 7},
        {"part": "addon_lantern_lit", "x": 4, "y": 7},
    ]
    buildings.append({
        "id": "c49_murano_glassblower_atelier",
        "name": "무라노 수변 유리공예 가마 공방",
        "enName": "Canal-Side Glassblower's Atelier",
        "description": "쌍둥이 용해로 연돌과 냉각 수문 아치·가마 화덕이 자리한 좌측 벽돌 공방동과, 에메랄드 채광창·트레포일 크리스털 쇼룸이 이어진 무라노풍 유리공예 아틀리에.",
        "cat": "harbour",
        "interior": ["workshop", "shop"],
        "tags": [
            *COMMON_VENETIAN_CANAL_TAGS,
            "유리공방", "무라노", "유리공예", "가마", "크리스털", "아틀리에", "공방", "상점",
            "glassblower", "murano-glass", "kiln", "atelier", "crystal-shop", "workshop", "shop",
        ],
        "width": 10,
        "height": 9,
        "stamps": st_10,
        "doorEvents": [
            {"x": 5, "y": 7, "w": 2, "h": 2, "cavity": "cavity_double_2x2", "doorClosed": "door_tavern_double_f0", "doorStrip": "door_tavern_double_strip"},
        ],
    })

    # =========================================================================
    # 11. `c49_waterside_ferry_booth` — 수변 수상택시·나룻배 매표소 (6x7, harbour)
    # =========================================================================
    st_11: list[dict[str, Any]] = [
        *_flat_parapet_deck(0, 1, 6, 2, copper_tiles),
        {"part": "c19_roof_civic_clock_2x2", "x": 1, "y": 0},
        {"part": "c18_roof_signal_mast_2x2", "x": 4, "y": 0},
        {"macro": "band_span", "x": 0, "y": 4, "w": 6, "left": "ge_band_stone_l", "mids": ["ge_band_stone_m"], "right": "ge_band_stone_r"},
        {"part": "c39_addon_awning_cobalt_3x1", "x": 0, "y": 4},
        {"macro": "wall_span", "x": 0, "y": 5, "w": 6, "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r"},
        {"part": "c23_sign_ferry_boat_1x1", "x": 0, "y": 5},
        {"part": "cavity_arch_2x2", "x": 1, "y": 5},
        {"part": "nr_win_narrow_shop_1w", "x": 3, "y": 5},
        {"part": "c15_addon_bistro_awning_2x1", "x": 4, "y": 5},
        {"part": "c49_canal_water_steps_2x1", "x": 4, "y": 6},
    ]
    buildings.append({
        "id": "c49_waterside_ferry_booth",
        "name": "수변 수상택시·나룻배 매표소",
        "enName": "Waterside Ferry Ticket Booth",
        "description": "출항 시계와 신호 마스트가 솟은 동판 평지붕 아래 코발트 차양과 매표 창구, 곤돌라·나룻배 현판, 수변 승선 물계단을 집약한 6×7 운하 매표 부스.",
        "cat": "harbour",
        "interior": ["waiting_room"],
        "tags": [
            *COMMON_VENETIAN_CANAL_TAGS,
            "매표소", "수상택시", "나룻배", "선착장", "승선장", "대합실",
            "ferry-booth", "ticket-booth", "water-taxi", "vaporetto", "waiting-room",
        ],
        "width": 6,
        "height": 7,
        "stamps": st_11,
        "doorEvents": [
            {"x": 1, "y": 5, "w": 2, "h": 2, "cavity": "cavity_arch_2x2", "doorClosed": "door_arch_iron_f0", "doorStrip": "door_arch_iron_strip"},
        ],
    })

    # =========================================================================
    # 12. `c49_canal_boatyard_shed` — 운하 소형선박·곤돌라 수리창 (11x8, harbour)
    # =========================================================================
    st_12: list[dict[str, Any]] = [
        # Right 5w Lower Flat-Deck Shipwright Office & Crane Wing (`x=6..10, y=1..7`)
        *_flat_parapet_deck(6, 2, 5, 2, timber_tiles, west_parapet=False, east_parapet=True),
        {"part": "c12_roof_cargo_hoist_2x2", "x": 7, "y": 1},
        *_backed_band_span(6, 5, 5, "wt_band_m", ["wt_band_m"], "wt_band_r"),
        {"macro": "wall_span", "x": 6, "y": 6, "w": 5, "left": "ge_wall_plinth_m", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r"},
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 6},
        {"part": "cavity_double_2x2", "x": 6, "y": 6},
        {"part": "nr_win_narrow_shop_1w", "x": 8, "y": 6},
        {"part": "c35_sign_smuggler_wheel_1x1", "x": 9, "y": 6},
        {"part": "addon_lantern_lit", "x": 10, "y": 6},
        {"part": "c23_quay_pier_wall_2x1", "x": 9, "y": 7},

        # Left 6w Taller 2-Story Pitched-Timber Squero Drydock Shed (`x=0..5, y=0..7`)
        *_hip_roof_span(0, 0, 6, "wt_roof_l", ["wt_roof_mA", "wt_roof_mB"], "wt_roof_r"),
        {"part": "c23_roof_gondola_hoist_2x1", "x": 2, "y": 2},
        *_backed_wall_span(0, 3, 6, "wt_wall_clap2f_l", ["wt_wall_clap2f_mA", "wt_wall_clap2f_mB"], "wt_wall_clap2f_r"),
        {"part": "wt_win_net_shutter_2w", "x": 1, "y": 3},
        {"part": "wt_win_porthole_1w", "x": 4, "y": 3},
        *_backed_band_span(0, 5, 6, "wt_band_l", ["wt_band_m"], "wt_band_r"),
        {"part": "c35_addon_rolled_sails_3x1", "x": 1, "y": 5},
        {"macro": "wall_span", "x": 0, "y": 6, "w": 6, "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r"},
        {"part": "addon_lantern_lit", "x": 0, "y": 6},
        {"part": "c35_drydock_hull_bay_4x2", "x": 1, "y": 6},
        {"part": "c49_sign_gondola_maker_1x1", "x": 5, "y": 6},
    ]
    buildings.append({
        "id": "c49_canal_boatyard_shed",
        "name": "운하 소형선박·곤돌라 수리창",
        "enName": "Canal Boat-Yard Repair Shed",
        "description": "산 트로바소 스쿠에로 전통을 잇는 목조 선체 수리 도크와 감아 올린 돛단·곤돌라 장인 현판, 우측 평지붕 인양 크레인 작업실이 어우러진 운하 선박 수리창.",
        "cat": "harbour",
        "interior": ["workshop", "warehouse"],
        "tags": [
            *COMMON_VENETIAN_CANAL_TAGS,
            "선박수리창", "보트야드", "스쿠에로", "곤돌라공방", "조선소", "수리소", "공방", "창고",
            "boatyard", "squero", "shipwright", "repair-shed", "drydock", "workshop", "warehouse",
        ],
        "width": 11,
        "height": 8,
        "stamps": st_12,
        "doorEvents": [
            {"x": 6, "y": 6, "w": 2, "h": 2, "cavity": "cavity_double_2x2", "doorClosed": "door_tavern_double_f0", "doorStrip": "door_tavern_double_strip"},
        ],
    })

    # =========================================================================
    # 13. `c49_stepped_canal_townhomes` — 쌍현관 단차 운하 연립 타운홈 (10x10, town, 2 doors)
    # =========================================================================
    st_13: list[dict[str, Any]] = [
        # Right 5w Stepped 2-Story Bruges Red-Brick Townhome (`x=5..9, y=1..9`, Door #2)
        *_hip_roof_span(5, 2, 5, "bg_roof_l", ["bg_roof_mA"], "bg_roof_r"),
        {"part": "nr_chimney_twinpot_2x2", "x": 7, "y": 1},
        {"macro": "wall_span", "x": 5, "y": 5, "w": 5, "left": "tc2_wall_brick1f_mA", "mids": ["tc2_wall_brick1f_mB", "tc2_wall_brick1f_mA"], "right": "tc2_wall_brick1f_r"},
        {"part": "bg_win_arch_lit_2w", "x": 6, "y": 5},
        {"part": "bg_win_merchant_1w", "x": 8, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 5},
        {"macro": "band_span", "x": 5, "y": 7, "w": 5, "left": "tc2_frieze_brick_mA", "mids": ["tc2_frieze_brick_mB", "tc2_frieze_brick_mA"], "right": "tc2_frieze_brick_r"},
        {"macro": "wall_span", "x": 5, "y": 8, "w": 5, "left": "ge_wall_plinth_m", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r"},
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 8},
        {"part": "c01_sign_home_wreath_1x1", "x": 5, "y": 8},
        {"part": "cavity_single_1x2", "x": 6, "y": 8},
        {"part": "c18_win_blue_shutter_2w", "x": 7, "y": 8},
        {"part": "addon_lantern_lit", "x": 9, "y": 8},

        # Left 5w Taller 3-Story Venetian Altana Stucco Townhome (`x=0..4, y=0..9`, Door #1)
        *_brick_parapet_deck(0, 1, 5, 2, flemish_brick_tiles),
        {"part": "c49_roof_altana_terrace_3x2", "x": 1, "y": 0},
        {"macro": "wall_span", "x": 0, "y": 4, "w": 5, "left": "c26_wall_stucco_l", "mids": ["c26_wall_stucco_m"], "right": "c26_wall_stucco_r"},
        {"part": "c49_win_venetian_trefoil_loggia_2w", "x": 1, "y": 4},
        {"part": "ci_win_green_1w", "x": 3, "y": 4},
        {"macro": "wall_span", "x": 0, "y": 6, "w": 5, "left": "c26_wall_stucco_l", "mids": ["c26_wall_stucco_m"], "right": "c26_wall_stucco_r"},
        {"part": "c23_win_canal_balcony_2w", "x": 1, "y": 6},
        {"part": "ci_win_green_1w", "x": 3, "y": 6},
        {"macro": "wall_span", "x": 0, "y": 8, "w": 5, "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r"},
        {"part": "addon_lantern_lit", "x": 0, "y": 8},
        {"part": "cavity_single_1x2", "x": 1, "y": 8},
        {"part": "nr_win_narrow_shop_1w", "x": 2, "y": 8},
        {"part": "c41_addon_stained_transom_2x1", "x": 3, "y": 8},
        {"part": "c49_canal_water_steps_2x1", "x": 3, "y": 9},
    ]
    buildings.append({
        "id": "c49_stepped_canal_townhomes",
        "name": "쌍현관 단차 운하 연립 타운홈",
        "enName": "Twin-Door Stepped Canal Townhomes",
        "description": "옥상 알타나 테라스와 트레포일 창·물계단을 지닌 좌측 3층 베네치아 회벽 주택과, 박공 지붕·파란 덧창의 우측 2층 적벽돌 주택이 층고 단차를 이루며 두 현관을 여는 수변 타운홈.",
        "cat": "town",
        "interior": ["house"],
        "tags": [
            *COMMON_VENETIAN_CANAL_TAGS,
            "연립주택", "타운홈", "쌍현관", "듀플렉스", "단차주택", "민가",
            "townhomes", "twin-door", "duplex", "rowhouses", "stepped-homes", "house",
        ],
        "width": 10,
        "height": 10,
        "stamps": st_13,
        "doorEvents": [
            {"x": 1, "y": 8, "w": 1, "h": 2, "cavity": "cavity_single_1x2", "doorClosed": "door_oak_single_f0", "doorStrip": "door_oak_single_strip"},
            {"x": 6, "y": 8, "w": 1, "h": 2, "cavity": "cavity_single_1x2", "doorClosed": "door_oak_single_f0", "doorStrip": "door_oak_single_strip"},
        ],
    })

    # =========================================================================
    # 14. `c49_waterfront_customs_weigh_station` — 수변 세관·화물 계량청 (12x9, harbour)
    # =========================================================================
    st_14: list[dict[str, Any]] = [
        # Left 7w 2-Story Customs Inspection & Portcullis Wing (`x=0..6, y=1..8`)
        *_flat_parapet_deck(0, 2, 7, 2, slate_tiles, west_parapet=True, east_parapet=False),
        {"part": "c12_roof_cargo_hoist_2x2", "x": 1, "y": 1},
        {"part": "c41_roof_brass_sundial_2x2", "x": 4, "y": 2},
        {"macro": "wall_span", "x": 0, "y": 5, "w": 7, "left": "ge_wall_stone_l", "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"], "right": "ge_wall_stone_mA"},
        {"part": "sl_win_ashlar_day_2w", "x": 1, "y": 5},
        {"part": "sl_win_ashlar_lit_2w", "x": 4, "y": 5},
        {"macro": "wall_span", "x": 0, "y": 7, "w": 7, "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_m"},
        {"part": "c49_canal_portcullis_arch_2x2", "x": 1, "y": 7},
        {"part": "c23_sign_toll_scale_1x1", "x": 3, "y": 7},
        {"part": "cavity_double_2x2", "x": 4, "y": 7},
        {"part": "addon_lantern_lit", "x": 6, "y": 7},
        {"part": "c12_ao_seam_left_1x3", "x": 6, "y": 4},
        {"part": "c12_ao_seam_left_1x3", "x": 6, "y": 6},

        # Right 5w Taller Golden-Cupola Weigh-Master Pavilion (`x=7..11, y=0..8`)
        *_marble_parapet_deck(7, 1, 5, 2, marble_tiles),
        {"part": "c33_roof_gilded_dome_3x2", "x": 8, "y": 0},
        {"macro": "wall_span", "x": 7, "y": 4, "w": 5, "left": "ge_wall_stone_l", "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"], "right": "ge_wall_stone_r"},
        {"part": "c49_win_venetian_trefoil_loggia_2w", "x": 8, "y": 4},
        {"part": "c19_sign_scales_law_1x1", "x": 10, "y": 4},
        {"macro": "band_span", "x": 7, "y": 6, "w": 5, "left": "ge_band_stone_l", "mids": ["ge_band_stone_m"], "right": "ge_band_stone_r"},
        {"part": "c08_crest_pediment_2x1", "x": 8, "y": 6},
        {"macro": "wall_span", "x": 7, "y": 7, "w": 5, "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r"},
        {"part": "sl_win_ashlar_lit_2w", "x": 8, "y": 7},
        {"part": "c07_sign_bank_coins_1x1", "x": 10, "y": 7},
        {"part": "c23_quay_pier_wall_2x1", "x": 10, "y": 8},
    ]
    buildings.append({
        "id": "c49_waterfront_customs_weigh_station",
        "name": "수변 세관·화물 계량청",
        "enName": "Waterfront Customs & Weigh-Station",
        "description": "도가나 다 마르를 연상시키는 황금 돔 계량탑과 저울 문장, 쇠창살 보세 수문 아치와 옥상 하역 크레인이 결합된 베네치아식 수변 세관·계량청.",
        "cat": "harbour",
        "interior": ["waiting_room", "warehouse"],
        "tags": [
            *COMMON_VENETIAN_CANAL_TAGS,
            "세관", "계량청", "도가나", "관세청", "검문소", "화물계량", "대합실", "창고",
            "customs-house", "weigh-station", "dogana", "tariff", "waiting-room", "warehouse",
        ],
        "width": 12,
        "height": 9,
        "stamps": st_14,
        "doorEvents": [
            {"x": 4, "y": 7, "w": 2, "h": 2, "cavity": "cavity_double_2x2", "doorClosed": "door_tavern_double_f0", "doorStrip": "door_tavern_double_strip"},
        ],
    })

    # =========================================================================
    # 15. `c49_canal_arch_grain_mill` — 운하 수차·수문 곡물 제분소 (11x9, harbour)
    # =========================================================================
    st_15: list[dict[str, Any]] = [
        # Left 4w Sluice Lock-Wheel & Canal Waterwheel Bay (`x=0..3, y=1..8`)
        *_flat_parapet_deck(0, 2, 4, 2, stone_tiles, west_parapet=True, east_parapet=False),
        {"part": "c49_roof_lock_wheel_2x2", "x": 1, "y": 1},
        {"macro": "wall_span", "x": 0, "y": 5, "w": 4, "left": "ge_wall_stone_l", "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"], "right": "ge_wall_stone_mA"},
        {"part": "wt_win_porthole_1w", "x": 1, "y": 5},
        {"macro": "wall_span", "x": 0, "y": 7, "w": 4, "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_m"},
        {"part": "c23_canal_arch_plinth_2x2", "x": 0, "y": 7},
        {"part": "c04_waterwheel_side_2x3", "x": 2, "y": 6},
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 4},

        # Right 7w Taller 3-Story Terracotta-Roofed Granary Mill (`x=4..10, y=0..8`)
        *_hip_roof_span(4, 0, 7, "tc_roof_hip_l", ["tc_roof_hip_mA", "tc_roof_hip_mB"], "tc_roof_hip_r"),
        {"part": "c23_roof_gondola_hoist_2x1", "x": 8, "y": 2},
        *_backed_wall_span(4, 3, 7, "tc_wall_timber2f_l", ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB"], "tc_wall_timber2f_r"),
        {"part": "c38_win_hayloft_hoist_2x2", "x": 5, "y": 3},
        {"part": "tc_win_casement_lit_2w", "x": 8, "y": 3},
        {"macro": "wall_span", "x": 4, "y": 5, "w": 7, "left": "tc2_wall_brick1f_l", "mids": ["tc2_wall_brick1f_mA", "tc2_wall_brick1f_mB"], "right": "tc2_wall_brick1f_r"},
        {"part": "wt_win_net_shutter_2w", "x": 5, "y": 5},
        {"part": "wt_win_net_shutter_2w", "x": 8, "y": 5},
        {"macro": "wall_span", "x": 4, "y": 7, "w": 7, "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r"},
        {"part": "addon_lantern_lit", "x": 4, "y": 7},
        {"part": "cavity_double_2x2", "x": 5, "y": 7},
        {"part": "tc_win_casement_day_1w", "x": 7, "y": 7},
        {"part": "c04_addon_grain_sacks_2x1", "x": 8, "y": 8},
        {"part": "c29_sign_pretzel_1x1", "x": 9, "y": 7},
    ]
    buildings.append({
        "id": "c49_canal_arch_grain_mill",
        "name": "운하 수차·수문 곡물 제분소",
        "enName": "Canal-Arch Grain Mill",
        "description": "수문 권양기로 유량을 조절해 석조 수문 아치 옆 대형 목조 수차를 돌리고, 3층 다락 인양기로 밀자루를 끌어올리는 운하 수력 곡물 제분소.",
        "cat": "harbour",
        "interior": ["mill", "warehouse"],
        "tags": [
            *COMMON_VENETIAN_CANAL_TAGS,
            "제분소", "방앗간", "수차", "물레방아", "곡물창고", "운하제분소", "창고",
            "grain-mill", "watermill", "waterwheel", "canal-mill", "mill", "warehouse",
        ],
        "width": 11,
        "height": 9,
        "stamps": st_15,
        "doorEvents": [
            {"x": 5, "y": 7, "w": 2, "h": 2, "cavity": "cavity_double_2x2", "doorClosed": "door_tavern_double_f0", "doorStrip": "door_tavern_double_strip"},
        ],
    })

    # =========================================================================
    # 16. `c49_venetian_courtyard_inn` — 베네치아 중정 아케이드 수변 여관 (13x10, harbour)
    # =========================================================================
    st_16: list[dict[str, Any]] = [
        # Center 5w Lower Vine-Pergola Courtyard Gallery (`x=4..8, y=2..9`)
        *_brick_parapet_deck(4, 2, 5, 2, flemish_brick_tiles, west_parapet=False, east_parapet=False),
        {"part": "c41_roof_pergola_vines_3x2", "x": 5, "y": 2},
        {"macro": "wall_span", "x": 4, "y": 5, "w": 5, "left": "c26_wall_stucco_m", "mids": ["c26_wall_stucco_m"], "right": "c26_wall_stucco_m"},
        {"part": "c49_win_venetian_trefoil_loggia_2w", "x": 5, "y": 5},
        {"part": "tc2_vine_climb_1x2", "x": 7, "y": 5},
        {"macro": "band_span", "x": 4, "y": 7, "w": 5, "left": "tc2_frieze_brick_mA", "mids": ["tc2_frieze_brick_mB", "tc2_frieze_brick_mA"], "right": "tc2_frieze_brick_mB"},
        {"part": "c15_addon_lantern_string_2x1", "x": 5, "y": 7},
        {"macro": "wall_span", "x": 4, "y": 8, "w": 5, "left": "tc2_wall_brick1f_mA", "mids": ["tc2_wall_brick1f_mB", "tc2_wall_brick1f_mA"], "right": "tc2_wall_brick1f_mB"},
        {"part": "addon_lantern_lit", "x": 4, "y": 8},
        {"part": "cavity_double_2x2", "x": 5, "y": 8},
        {"part": "c03_sign_wine_cask_1x1", "x": 7, "y": 8},
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 8},
        {"part": "c12_ao_seam_left_1x3", "x": 8, "y": 5},
        {"part": "c12_ao_seam_left_1x3", "x": 8, "y": 7},

        # Flanking Left (`x=0..3`) & Right (`x=9..12`) 3-Story Terracotta-Roofed Inn Pavilions (`y=0..9`)
        *_hip_roof_span(0, 0, 4, "ci_roof_hip_l", ["ci_roof_hip_mA"], "ci_roof_hip_r"),
        {"macro": "wall_span", "x": 0, "y": 3, "w": 4, "left": "c26_wall_stucco_l", "mids": ["c26_wall_stucco_m"], "right": "c26_wall_stucco_r"},
        {"part": "ci_win_green_shutter_2w", "x": 1, "y": 3},
        {"macro": "wall_span", "x": 0, "y": 5, "w": 4, "left": "c26_wall_stucco_l", "mids": ["c26_wall_stucco_m"], "right": "c26_wall_stucco_r"},
        {"part": "c23_win_canal_balcony_2w", "x": 1, "y": 5},
        *_terra_eave_span(0, 7, 4, right_cap=True),
        {"macro": "wall_span", "x": 0, "y": 8, "w": 4, "left": "tc2_wall_brick1f_l", "mids": ["tc2_wall_brick1f_mA", "tc2_wall_brick1f_mB"], "right": "tc2_wall_brick1f_r"},
        {"part": "c03_sign_inn_bed_1x1", "x": 0, "y": 8},
        {"part": "ci_win_green_flowerbox_2w", "x": 1, "y": 8},

        *_hip_roof_span(9, 0, 4, "ci_roof_hip_l", ["ci_roof_hip_mA"], "ci_roof_hip_r"),
        {"part": "ci_chimney_hearth_2x2", "x": 10, "y": 0},
        {"macro": "wall_span", "x": 9, "y": 3, "w": 4, "left": "c26_wall_stucco_l", "mids": ["c26_wall_stucco_m"], "right": "c26_wall_stucco_r"},
        {"part": "ci_win_green_shutter_2w", "x": 10, "y": 3},
        {"macro": "wall_span", "x": 9, "y": 5, "w": 4, "left": "c26_wall_stucco_l", "mids": ["c26_wall_stucco_m"], "right": "c26_wall_stucco_r"},
        {"part": "c23_win_canal_balcony_2w", "x": 10, "y": 5},
        *_terra_eave_span(9, 7, 4, right_cap=True),
        {"macro": "wall_span", "x": 9, "y": 8, "w": 4, "left": "tc2_wall_brick1f_l", "mids": ["tc2_wall_brick1f_mA", "tc2_wall_brick1f_mB"], "right": "tc2_wall_brick1f_r"},
        {"part": "ci_win_green_flowerbox_2w", "x": 9, "y": 8},
        {"part": "c03_sign_mug_1x1", "x": 11, "y": 8},
        {"part": "addon_lantern_lit", "x": 12, "y": 8},
        {"part": "c49_canal_water_steps_2x1", "x": 11, "y": 9},
    ]
    buildings.append({
        "id": "c49_venetian_courtyard_inn",
        "name": "베네치아 중정 아케이드 수변 여관",
        "enName": "Venetian Courtyard Canal Inn",
        "description": "테라코타 지붕과 꽃 발코니를 갖춘 좌우 3층 객실 익랑 사이로 덩굴 페르골라 옥상과 트레포일 로지아·줄등이 드리워진 베네치아 중정형 수변 여관.",
        "cat": "harbour",
        "interior": ["inn", "tavern"],
        "tags": [
            *COMMON_VENETIAN_CANAL_TAGS,
            "여관", "수변여관", "중정여관", "로칸다", "숙소", "페르골라", "주점",
            "canal-inn", "courtyard-inn", "locanda", "albergo", "inn", "tavern",
        ],
        "width": 13,
        "height": 10,
        "stamps": st_16,
        "doorEvents": [
            {"x": 5, "y": 8, "w": 2, "h": 2, "cavity": "cavity_double_2x2", "doorClosed": "door_tavern_double_f0", "doorStrip": "door_tavern_double_strip"},
        ],
    })

    # =========================================================================
    # 17. `c49_marble_canal_art_pavilion` — 백대리석 수변 비엔날레 예술 파빌리온 (10x9, town)
    # =========================================================================
    st_17: list[dict[str, Any]] = [
        # Right 3w Stepped Sculpture Terrace & Water-Steps Wing (`x=7..9, y=2..8`)
        *_marble_parapet_deck(7, 2, 3, 2, marble_tiles, west_parapet=False, east_parapet=True),
        {"part": "c17_addon_marble_statue_1x2", "x": 8, "y": 2},
        {"macro": "wall_span", "x": 7, "y": 5, "w": 3, "left": "eu_venice_diaper_mA", "mids": ["eu_venice_diaper_mB"], "right": "eu_venice_diaper_r"},
        {"part": "sl_win_lancet_pair_2w", "x": 7, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 5},
        {"macro": "wall_span", "x": 7, "y": 7, "w": 3, "left": "ge_wall_plinth_m", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r"},
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 7},
        {"part": "c41_addon_stained_transom_2x1", "x": 7, "y": 7},
        {"part": "c07_addon_marble_urns_1x2", "x": 9, "y": 7},
        {"part": "c49_canal_water_steps_2x1", "x": 7, "y": 8},

        # Left 7w Skylit White-Marble Art Exhibition Hall (`x=0..6, y=0..8`)
        *_marble_parapet_deck(0, 1, 7, 2, marble_tiles),
        {"part": "c17_roof_glass_lantern_3x2", "x": 2, "y": 0},
        *_marble_eave_span(0, 4, 7),
        {"macro": "wall_span", "x": 0, "y": 5, "w": 7, "left": "ge_wall_stone_l", "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"], "right": "ge_wall_stone_r"},
        {"part": "c49_win_venetian_trefoil_loggia_2w", "x": 1, "y": 5},
        {"part": "rm_win_rose_oculus_2w", "x": 4, "y": 5},
        {"macro": "wall_span", "x": 0, "y": 7, "w": 7, "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r"},
        {"part": "c27_sign_palette_brush_1x1", "x": 0, "y": 7},
        {"part": "ge_portico_col_1x2", "x": 1, "y": 7},
        {"part": "rm_cavity_marble_2x2", "x": 2, "y": 7},
        {"part": "ge_portico_col_1x2", "x": 4, "y": 7},
        {"part": "sl_win_ashlar_day_2w", "x": 5, "y": 7},
    ]
    buildings.append({
        "id": "c49_marble_canal_art_pavilion",
        "name": "백대리석 수변 비엔날레 예술 파빌리온",
        "enName": "Marble Canal Art Pavilion",
        "description": "유리 채광 천창이 얹힌 백대리석 본관의 트레포일·장미창 홀 옆으로 조각상이 서 있는 단차 테라스와 수변 물계단이 이어지는 운하 예술 전시 파빌리온.",
        "cat": "town",
        "interior": ["great_hall", "shop"],
        "tags": [
            *COMMON_VENETIAN_CANAL_TAGS,
            "예술파빌리온", "비엔날레", "미술관", "전시관", "화랑", "천창", "대리석", "상점",
            "art-pavilion", "biennale", "gallery", "exhibition-hall", "marble-pavilion", "great-hall", "shop",
        ],
        "width": 10,
        "height": 9,
        "stamps": st_17,
        "doorEvents": [
            {"x": 2, "y": 7, "w": 2, "h": 2, "cavity": "rm_cavity_marble_2x2", "doorClosed": "door_arch_iron_f0", "doorStrip": "door_arch_iron_strip"},
        ],
    })

    # =========================================================================
    # 18. `c49_canal_water_gate_bastion` — 성채 수문 포트컬리스 요새 (12x10, harbour)
    # =========================================================================
    st_18: list[dict[str, Any]] = [
        # Center 4w Lower Twin-Portcullis Water-Gate Curtain (`x=4..7, y=1..9`)
        *_flat_parapet_deck(4, 2, 4, 2, fort_stone_tiles, west_parapet=False, east_parapet=False),
        {"part": "c49_roof_lock_wheel_2x2", "x": 5, "y": 1},
        {"macro": "wall_span", "x": 4, "y": 5, "w": 4, "left": "cf_wall_granite_mA", "mids": ["cf_wall_granite_mB", "cf_wall_granite_mA"], "right": "cf_wall_granite_mB"},
        {"part": "c34_win_culverin_embrasure_2x2", "x": 5, "y": 5},
        {"macro": "band_span", "x": 4, "y": 7, "w": 4, "left": "ge_band_stone_m", "mids": ["ge_band_stone_m"], "right": "ge_band_stone_m"},
        {"part": "c34_machicolation_corbel_2x1", "x": 4, "y": 7},
        {"part": "c34_machicolation_corbel_2x1", "x": 6, "y": 7},
        {"macro": "wall_span", "x": 4, "y": 8, "w": 4, "left": "cf_wall_granite_pmA", "mids": ["cf_wall_granite_pmB"], "right": "cf_wall_granite_pmA"},
        {"part": "c49_canal_portcullis_arch_2x2", "x": 4, "y": 8},
        {"part": "c49_canal_portcullis_arch_2x2", "x": 6, "y": 8},
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 5},
        {"part": "c12_ao_seam_left_1x3", "x": 7, "y": 5},

        # Flanking Left (`x=0..3`) & Right (`x=8..11`) Crenellated Granite Arsenal Towers (`y=0..9`)
        {"macro": "band_span", "x": 0, "y": 0, "w": 4, "left": "cf_parapet_granite_l", "mids": ["cf_parapet_granite_m"], "right": "cf_parapet_granite_r"},
        *[{"part": fort_stone_tiles[(cx + cy) % 2], "x": cx, "y": cy} for cy in (1, 2) for cx in range(0, 4)],
        {"part": "rd_parapet_west_1x1", "x": 0, "y": 1},
        {"part": "rd_parapet_east_1x1", "x": 3, "y": 1},
        {"part": "rd_parapet_south_sw_1x1", "x": 0, "y": 2},
        {"part": "rd_parapet_south_m_1x1", "x": 1, "y": 2},
        {"part": "rd_parapet_south_m_1x1", "x": 2, "y": 2},
        {"part": "rd_parapet_south_se_1x1", "x": 3, "y": 2},
        {"part": "c21_roof_flagpole_1x2", "x": 1, "y": 0},
        {"part": "c21_roof_watch_brazier_1x1", "x": 2, "y": 1},
        {"macro": "wall_span", "x": 0, "y": 3, "w": 4, "left": "cf_wall_granite_l", "mids": ["cf_wall_granite_mA", "cf_wall_granite_mB"], "right": "cf_wall_granite_r"},
        {"part": "c34_win_bastion_slits_2x2", "x": 1, "y": 3},
        {"macro": "wall_span", "x": 0, "y": 5, "w": 4, "left": "cf_wall_granite_l", "mids": ["cf_wall_granite_mA", "cf_wall_granite_mB"], "right": "cf_wall_granite_r"},
        {"part": "c09_banner_shield_1x2", "x": 0, "y": 5},
        {"part": "cf_win_granite_2w", "x": 1, "y": 5},
        {"macro": "band_span", "x": 0, "y": 7, "w": 4, "left": "ge_band_stone_l", "mids": ["ge_band_stone_m"], "right": "ge_band_stone_r"},
        {"macro": "wall_span", "x": 0, "y": 8, "w": 4, "left": "cf_wall_granite_pl", "mids": ["cf_wall_granite_pmA", "cf_wall_granite_pmB"], "right": "cf_wall_granite_pr"},
        {"part": "addon_lantern_lit", "x": 0, "y": 8},
        {"part": "cavity_arch_2x2", "x": 1, "y": 8},
        {"part": "c09_sign_guard_crest_1x1", "x": 3, "y": 8},

        {"macro": "band_span", "x": 8, "y": 0, "w": 4, "left": "cf_parapet_granite_l", "mids": ["cf_parapet_granite_m"], "right": "cf_parapet_granite_r"},
        *[{"part": fort_stone_tiles[(cx + cy) % 2], "x": cx, "y": cy} for cy in (1, 2) for cx in range(8, 12)],
        {"part": "rd_parapet_west_1x1", "x": 8, "y": 1},
        {"part": "rd_parapet_east_1x1", "x": 11, "y": 1},
        {"part": "rd_parapet_south_sw_1x1", "x": 8, "y": 2},
        {"part": "rd_parapet_south_m_1x1", "x": 9, "y": 2},
        {"part": "rd_parapet_south_m_1x1", "x": 10, "y": 2},
        {"part": "rd_parapet_south_se_1x1", "x": 11, "y": 2},
        {"part": "c21_roof_watch_brazier_1x1", "x": 9, "y": 1},
        {"part": "c21_roof_flagpole_1x2", "x": 10, "y": 0},
        {"macro": "wall_span", "x": 8, "y": 3, "w": 4, "left": "cf_wall_granite_l", "mids": ["cf_wall_granite_mA", "cf_wall_granite_mB"], "right": "cf_wall_granite_r"},
        {"part": "c34_win_bastion_slits_2x2", "x": 9, "y": 3},
        {"macro": "wall_span", "x": 8, "y": 5, "w": 4, "left": "cf_wall_granite_l", "mids": ["cf_wall_granite_mA", "cf_wall_granite_mB"], "right": "cf_wall_granite_r"},
        {"part": "cf_win_granite_2w", "x": 9, "y": 5},
        {"part": "c09_banner_shield_1x2", "x": 11, "y": 5},
        {"macro": "band_span", "x": 8, "y": 7, "w": 4, "left": "ge_band_stone_l", "mids": ["ge_band_stone_m"], "right": "ge_band_stone_r"},
        {"macro": "wall_span", "x": 8, "y": 8, "w": 4, "left": "cf_wall_granite_pl", "mids": ["cf_wall_granite_pmA", "cf_wall_granite_pmB"], "right": "cf_wall_granite_pr"},
        {"part": "c09_win_prison_bars_2w", "x": 8, "y": 8},
        {"part": "c09_sign_jail_keys_1x1", "x": 10, "y": 8},
        {"part": "addon_lantern_lit", "x": 11, "y": 8},
        {"part": "c23_quay_pier_wall_2x1", "x": 10, "y": 9},
    ]
    buildings.append({
        "id": "c49_canal_water_gate_bastion",
        "name": "성채 수문 포트컬리스 요새",
        "enName": "Fortified Canal Water-Gate Bastion",
        "description": "베네치아 아르세날레 수문처럼 쌍둥이 화강암 성가퀴 망루 사이로 2연장 쇠창살 포트컬리스 수문 아치와 권양기·총안이 운하 출입을 통제하는 수문 요새.",
        "cat": "harbour",
        "interior": ["guard_room"],
        "tags": [
            *COMMON_VENETIAN_CANAL_TAGS,
            "수문요새", "포트컬리스", "아르세날레", "성채수문", "방어탑", "수상관문", "경비실",
            "water-gate", "bastion", "portcullis", "arsenale", "fortified-canal", "guard-room",
        ],
        "width": 12,
        "height": 10,
        "stamps": st_18,
        "doorEvents": [
            {"x": 1, "y": 8, "w": 2, "h": 2, "cavity": "cavity_arch_2x2", "doorClosed": "door_arch_iron_f0", "doorStrip": "door_arch_iron_strip"},
        ],
    })

    # =========================================================================
    # 19. `c49_waterside_bookshop_print_loft` — 수변 고서점·활판 인쇄 다락방 (8x9, town)
    # =========================================================================
    st_19: list[dict[str, Any]] = [
        # Right 3w Stepped Altana Reading Loft & Canal Steps Wing (`x=5..7, y=1..8`)
        *_flat_parapet_deck(5, 2, 3, 2, slate_tiles, west_parapet=False, east_parapet=True),
        {"part": "c49_roof_altana_terrace_3x2", "x": 5, "y": 1},
        {"macro": "wall_span", "x": 5, "y": 5, "w": 3, "left": "tc2_wall_plaster2f_mA", "mids": ["tc2_wall_plaster2f_mB"], "right": "tc2_wall_plaster2f_r"},
        {"part": "tc_win_oriel_bay_2w", "x": 5, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 5},
        {"macro": "wall_span", "x": 5, "y": 7, "w": 3, "left": "ge_wall_plinth_m", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r"},
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 7},
        {"part": "nr_win_narrow_shop_1w", "x": 5, "y": 7},
        {"part": "c41_addon_stained_transom_2x1", "x": 6, "y": 7},
        {"part": "c49_canal_water_steps_2x1", "x": 6, "y": 8},

        # Left 5w Taller 3-Story Hipped-Slate Aldine Printing Loft & Bookshop (`x=0..4, y=0..8`)
        *_hip_roof_span(0, 0, 5, "sl_roof_hip_l", ["sl_roof_hip_mA", "sl_roof_hip_mB"], "sl_roof_hip_r"),
        {"part": "c23_roof_gondola_hoist_2x1", "x": 2, "y": 2},
        {"macro": "wall_span", "x": 0, "y": 3, "w": 5, "left": "tc2_wall_plaster2f_l", "mids": ["tc2_wall_plaster2f_mA", "tc2_wall_plaster2f_mB"], "right": "tc2_wall_plaster2f_r"},
        {"part": "tc_win_twin_post_lit_2w", "x": 1, "y": 3},
        {"part": "c16_sign_press_1x1", "x": 3, "y": 3},
        {"macro": "wall_span", "x": 0, "y": 5, "w": 5, "left": "tc2_wall_brick1f_l", "mids": ["tc2_wall_brick1f_mA", "tc2_wall_brick1f_mB"], "right": "tc2_wall_brick1f_r"},
        {"part": "c23_win_canal_balcony_2w", "x": 1, "y": 5},
        {"part": "c17_sign_owl_book_1x1", "x": 3, "y": 5},
        {"macro": "wall_span", "x": 0, "y": 7, "w": 5, "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r"},
        {"part": "c02_sign_bookshop_1x1", "x": 0, "y": 7},
        {"part": "cavity_single_1x2", "x": 1, "y": 7},
        {"part": "c02_win_book_display_2w", "x": 2, "y": 7},
        {"part": "addon_lantern_lit", "x": 4, "y": 7},
    ]
    buildings.append({
        "id": "c49_waterside_bookshop_print_loft",
        "name": "수변 고서점·활판 인쇄 다락방",
        "enName": "Waterside Bookshop & Print Loft",
        "description": "종이 두루마리를 올리는 다락 도르래와 인쇄기 현판이 걸린 3층 활판 인쇄 공방 옆으로, 아쿠아 알타 풍 고서 진열창과 독서용 목조 알타나 테라스·물계단이 이어진 수변 서점.",
        "cat": "town",
        "interior": ["shop", "workshop"],
        "tags": [
            *COMMON_VENETIAN_CANAL_TAGS,
            "고서점", "서점", "인쇄소", "활판인쇄", "출판공방", "다락방", "알타나", "상점", "공방",
            "bookshop", "print-loft", "printing-press", "acqua-alta", "aldine", "shop", "workshop",
        ],
        "width": 8,
        "height": 9,
        "stamps": st_19,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 1, "h": 2, "cavity": "cavity_single_1x2", "doorClosed": "door_oak_single_f0", "doorStrip": "door_oak_single_strip"},
        ],
    })

    # =========================================================================
    # 20. `c49_doge_canal_exchange_hall` — 총독부 대운하 교역·집회 대청 (14x11, xlarge, harbour)
    # =========================================================================
    st_20: list[dict[str, Any]] = [
        # Flanking Left (`x=0..3`) & Right (`x=10..13`) 3-Story Cupola-Crowned Canal Arcade Wings (`y=1..10`)
        *_marble_parapet_deck(0, 2, 4, 2, marble_tiles, west_parapet=True, east_parapet=False),
        {"part": "c08_crown_estate_cupola_2x2", "x": 1, "y": 1},
        {"macro": "wall_span", "x": 0, "y": 5, "w": 4, "left": "eu_venice_diaper_l", "mids": ["eu_venice_diaper_mA", "eu_venice_diaper_mB"], "right": "eu_venice_diaper_mA"},
        {"part": "c49_win_venetian_trefoil_loggia_2w", "x": 1, "y": 5},
        {"macro": "wall_span", "x": 0, "y": 7, "w": 4, "left": "ge_wall_stone_l", "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"], "right": "ge_wall_stone_mA"},
        {"part": "rm_win_pediment_day_2w", "x": 1, "y": 7},
        {"macro": "wall_span", "x": 0, "y": 9, "w": 4, "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_m"},
        {"part": "c23_sign_ferry_boat_1x1", "x": 0, "y": 9},
        {"part": "c23_canal_arch_plinth_2x2", "x": 1, "y": 9},
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 5},
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 8},

        *_marble_parapet_deck(10, 2, 4, 2, marble_tiles, west_parapet=False, east_parapet=True),
        {"part": "c08_crown_estate_cupola_2x2", "x": 11, "y": 1},
        {"macro": "wall_span", "x": 10, "y": 5, "w": 4, "left": "eu_venice_diaper_mA", "mids": ["eu_venice_diaper_mB", "eu_venice_diaper_mA"], "right": "eu_venice_diaper_r"},
        {"part": "c49_win_venetian_trefoil_loggia_2w", "x": 11, "y": 5},
        {"macro": "wall_span", "x": 10, "y": 7, "w": 4, "left": "ge_wall_stone_mA", "mids": ["ge_wall_stone_mB", "ge_wall_stone_mA"], "right": "ge_wall_stone_r"},
        {"part": "rm_win_pediment_day_2w", "x": 11, "y": 7},
        {"macro": "wall_span", "x": 10, "y": 9, "w": 4, "left": "ge_wall_plinth_m", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r"},
        {"part": "c49_canal_portcullis_arch_2x2", "x": 11, "y": 9},
        {"part": "c23_sign_toll_scale_1x1", "x": 13, "y": 9},
        {"part": "rd_ao_seam_right_1x2", "x": 10, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 10, "y": 8},

        # Central 6w 4-Story Crowned Venetian Doge's Exchange Hall (`x=4..9, y=0..10`)
        *_marble_parapet_deck(4, 0, 6, 2, marble_tiles),
        {"part": "c33_roof_banquet_lantern_4x2", "x": 5, "y": 0},
        {"macro": "wall_span", "x": 4, "y": 3, "w": 6, "left": "eu_venice_diaper_l", "mids": ["eu_venice_diaper_mA", "eu_venice_diaper_mB"], "right": "eu_venice_diaper_r"},
        {"part": "c49_win_venetian_trefoil_loggia_2w", "x": 4, "y": 3},
        {"part": "rm_win_rose_oculus_2w", "x": 6, "y": 3},
        {"part": "c49_win_venetian_trefoil_loggia_2w", "x": 8, "y": 3},
        {"macro": "wall_span", "x": 4, "y": 5, "w": 6, "left": "ge_wall_stone_l", "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"], "right": "ge_wall_stone_r"},
        {"part": "c23_win_canal_balcony_2w", "x": 4, "y": 5},
        {"part": "eu_venice_win_trefoil_2w", "x": 6, "y": 5},
        {"part": "c23_win_canal_balcony_2w", "x": 8, "y": 5},
        {"macro": "wall_span", "x": 4, "y": 7, "w": 6, "left": "ge_wall_stone_l", "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"], "right": "ge_wall_stone_r"},
        {"part": "c33_banner_velvet_gold_1x2", "x": 4, "y": 7},
        {"part": "c49_win_venetian_trefoil_loggia_2w", "x": 5, "y": 7},
        {"part": "c49_win_venetian_trefoil_loggia_2w", "x": 7, "y": 7},
        {"part": "c33_banner_velvet_gold_1x2", "x": 9, "y": 7},
        {"macro": "wall_span", "x": 4, "y": 9, "w": 6, "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r"},
        {"part": "addon_lantern_lit", "x": 4, "y": 9},
        {"part": "ge_portico_col_1x2", "x": 5, "y": 9},
        {"part": "rm_cavity_marble_2x2", "x": 6, "y": 9},
        {"part": "ge_portico_col_1x2", "x": 8, "y": 9},
        {"part": "addon_lantern_lit", "x": 9, "y": 9},
    ]
    buildings.append({
        "id": "c49_doge_canal_exchange_hall",
        "name": "총독부 대운하 교역·집회 대청",
        "enName": "Grand Doge's Canal Exchange Hall",
        "description": "두칼레 궁전과 폰다코 교역소를 계승한 14×11 초대형 4층 대리석·분홍 마름모 본관 위로 연회 천창과 쌍둥이 쿠폴라, 양익 수문·포트컬리스 아치가 위용을 떨치는 총독부 교역 대청.",
        "cat": "harbour",
        "interior": ["great_hall", "waiting_room"],
        "tags": [
            *COMMON_VENETIAN_CANAL_TAGS,
            "총독부", "교역대청", "두칼레궁", "해상거래소", "의사당", "집회장", "대운하",
            "doges-palace", "exchange-hall", "fondaco", "grand-canal", "great-hall", "waiting-room",
        ],
        "width": 14,
        "height": 11,
        "stamps": st_20,
        "doorEvents": [
            {"x": 6, "y": 9, "w": 2, "h": 2, "cavity": "rm_cavity_marble_2x2", "doorClosed": "door_arch_iron_f0", "doorStrip": "door_arch_iron_strip"},
        ],
    })

    return buildings


# =============================================================================
# PART D — STRICT ANTI-PROSECUTOR ZERO-DEFECT AUDIT
# =============================================================================


def audit_zero_defects(buildings: list[dict[str, Any]], lib: UnifiedPartLibrary) -> None:
    """Verify 20 distinct types, canonical interiors, flush ground foundation, and zero sky overhang."""
    from building_gen.combinator import LayeredTileAtlas

    assert len(buildings) == 20, f"Expected exactly 20 buildings, got {len(buildings)}"
    seen_ids: set[str] = set()
    atlas = LayeredTileAtlas()

    for b in buildings:
        bid = b["id"]
        assert bid.startswith("c49_") and bid not in seen_ids, f"Duplicate or bad ID: {bid}"
        seen_ids.add(bid)
        assert b["cat"] in {"harbour", "town"}, f"{bid}: invalid cat={b['cat']}"
        ints = set(b["interior"])
        assert ints and ints.issubset(CANONICAL_INTERIORS), f"{bid}: non-canonical interiors {ints - CANONICAL_INTERIORS}"

        w, h = int(b["width"]), int(b["height"])
        doors = b.get("doorEvents") or []
        assert len(doors) >= 1, f"{bid}: missing doorEvents"
        for d in doors:
            assert int(d["y"]) + int(d["h"]) == h, (
                f"{bid}: floating doorway at y={d['y']}, h={d['h']} on building height={h}!"
            )

        res = lib.compile_building(b, atlas, render_images=True)
        arr = np.asarray(res["closedImage"])

        # 0. Ground-row 2x1 pier/water-step/table props must never overlap 2h ground windows or doors!
        ground_strips: list[tuple[str, int, int]] = []
        ground_wins: list[tuple[str, int, int]] = []
        for st in b["stamps"]:
            if "part" not in st:
                continue
            p = str(st["part"])
            sx, sy = int(st["x"]), int(st["y"])
            pw, ph = lib.part_images[p].width // 16, lib.part_images[p].height // 16
            if sy == h - 1 and ph == 1 and p in {
                "c49_canal_water_steps_2x1",
                "c23_quay_pier_wall_2x1",
                "c03_addon_tavern_table_2x1",
                "c04_addon_grain_sacks_2x1",
            }:
                ground_strips.append((p, sx, sx + pw))
            elif sy == h - 2 and ph == 2 and lib.part_roles[p] in {"window", "door_cavity"} and p != "wt_win_porthole_1w":
                ground_wins.append((p, sx, sx + pw))
        for gp, gx0, gx1 in ground_strips:
            for wp, wx0, wx1 in ground_wins:
                assert gx1 <= wx0 or wx1 <= gx0, (
                    f"{bid}: ground strip {gp}({gx0}..{gx1}) clips 1F opening {wp}({wx0}..{wx1})!"
                )

        # 1. Continuous ground foundation row (`gy = h - 1`): every column must sit flush on ground!
        for gx in range(w):
            foot_alpha = arr[h * 16 - 4 : h * 16, gx * 16 : (gx + 1) * 16, 3] == 255
            assert float(foot_alpha.mean()) >= 0.85, (
                f"{bid}: ungrounded foundation gap at bottom col gx={gx} (fill={foot_alpha.mean():.2f})!"
            )

        # 2. Zero overhanging roofs/parapets into empty air (`(gx, gy)` active => `(gx, gy+1)` solid support!)
        for gy in range(h - 1):
            for gx in range(w):
                cell_a = arr[gy * 16 : (gy + 1) * 16, gx * 16 : (gx + 1) * 16, 3] == 255
                if int(cell_a.sum()) > 0:
                    below_a = arr[(gy + 1) * 16 : (gy + 2) * 16, gx * 16 : (gx + 1) * 16, 3] == 255
                    assert int(below_a.sum()) >= 96, (
                        f"{bid}: overhanging cell ({gx},{gy}) into empty air below ({int(below_a.sum())}px)!"
                    )

        # 3. Once opaque wall begins in any column `gx`, no internal transparent vertical seam holes!
        for gx in range(w):
            col_opaque = arr[:, gx * 16 : (gx + 1) * 16, 3] == 255
            full_rows = np.where(col_opaque.all(axis=1))[0]
            if len(full_rows) > 0:
                first_solid_y = int(full_rows[0])
                lower_band = col_opaque[first_solid_y:, :]
                assert float(lower_band.mean()) >= 0.92, (
                    f"{bid}: internal wall void/seam slit in col gx={gx} below y={first_solid_y}px!"
                )


def main() -> None:
    new_parts = author_c49_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])
    buildings = build_20_canal_venetian_buildings()
    audit_zero_defects(buildings, lib)
    pack_doc = emit_pack_outputs(
        PACK_SLUG,
        PACK_TITLE,
        OUT_DIR,
        buildings,
        lib,
        featured_gif_index=1,
    )
    summary_rows = [
        f"  - {b['id']:38s} {b['width']:2d}x{b['height']:2d}  tier={b['tier']:6s}  cat={b['cat']:7s}  doors={len(b['doorEvents'])}  dual={b['dualCells']}"
        for b in pack_doc["buildings"]
    ]
    print(
        f"[{PACK_SLUG}] OK: new_parts={len(new_parts)}, "
        f"types={pack_doc['typesCount']}, unique2LayerTiles={pack_doc['unique2LayerTiles']}, "
        f"pv={pack_doc['pvErrors']}, overlap={pack_doc['overlapErrors']}\n"
        + "\n".join(summary_rows)
    )


if __name__ == "__main__":
    main()
