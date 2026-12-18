#!/usr/bin/env python3
"""Category 65 (`cat65_bridges_monuments_20` — 교량가옥·개선문·시계탑·공중회랑·기념관문 20종) Builder.

Built strictly to the `building-gen-v2` 2-Layer Modular Architecture, Spatial Depth Laws (SD1–SD5),
and Mandatory Anti-Prosecutor Zero-Defect Rules:
  - SD1: Mandatory ±1~2 tile baseline depth offsets across EVERY building + crisp vertical AO seams.
  - SD2: Unified roof palette cohesion & strict horizontal/vertical window grid alignment (`overlap=0`).
  - SD3: True 3/4 orthographic volume on all cupolas, domes, arches, viaducts, and pediments.
  - SD4: Clean `026`-lineage architectural flat roofs (`deck_rows >= 2`, >=24–32px visible 3/4 roof deck)
         paired with stepped gables, domes, skybridges, and open viaduct/triumphal archways.
  - SD5: True 2-layer separation (`pv=0, av=0, #000000=0px, overlap=0, pixelDiff=0`), hero-scale `24x32`
         animated ground doors with clear south approach, and rich Korean+English search metadata.

Part A — Authors 6 brand-new crisp 16px signature parts (`c65_*`) locked to `beodeul-city.json`:
  1. `c65_clockface_astro_bronze_2x2` (`2x2`) — Bronze astronomical city clockface with cobalt zodiac dial
  2. `c65_viaduct_twin_arch_pier_4x3` (`4x3`) — Stone twin-arch viaduct span & cutwater starling pier
  3. `c65_crown_triumphal_wreath_4x2` (`4x2`) — Heraldic triumphal laurel-wreath & eagle pediment
  4. `c65_skybridge_timber_gallery_4x4` (`4x4`) — Covered timber & terracotta footbridge shop gallery bay
  5. `c65_cupola_carillon_bellcage_3x3` (`3x3`) — Domed verdigris & bronze 3-bell carillon bell-cage
  6. `c65_addon_lion_keystone_2x2` (`2x2`)    — Ceremonial stone & gilt guardian-lion gatehouse keystone

Part B — Assembles EXACTLY 20 distinct bridge-houses, gates & civic monuments (`c65_*`):
  01. `c65_grand_limestone_triumphal_gate`   — 대석회암 개선 대성문 (15×10, castle)
  02. `c65_astronomical_plaza_clocktower`    — 천문 황동시계 중앙광장 시계탑 (6×11, town)
  03. `c65_skybridge_twin_merchant_towers`   — 목조 구름다리 쌍둥이 대상관 (15×10, town)
  04. `c65_bronze_carillon_belltower`        — 청동 카리용 종루·시립 시보청 (11×10, town)
  05. `c65_covered_bridge_shop_gallery`      — 지붕 덮인 목조 교량 상점 회랑 (14×9, town)
  06. `c65_marble_heros_rotunda_memorial`    — 순백 대리석 영웅 추모 로툰다 (12×10, town)
  07. `c65_twin_arch_aqueduct_valve_house`   — 쌍아치 수도교·수압 밸브 관리소 (14×9, town)
  08. `c65_brick_market_clock_archway`       — 적벽돌 장터광장 시계 대아치문 (14×10, town)
  09. `c65_harbour_seagate_chain_tower`      — 외항 봉쇄 사슬탑·해문 수비청 (14×10, harbour)
  10. `c65_royal_obelisk_gate_lodge`         — 왕실 대로 오벨리스크 의장 문루 (14×10, castle)
  11. `c65_canal_water_arch_customs_bridge`  — 베네치아풍 수문 다리 수상세관 (13×9, harbour)
  12. `c65_twin_tower_guild_quarter_arch`    — 쌍탑 장인길드 지구 대관문 (14×10, town)
  13. `c65_covered_stone_viaduct_tollhouse`  — 석조 고가교·통행세 징수 문루 (14×9, town)
  14. `c65_botanical_skybridge_conservatory` — 유리온실 공중정원 트윈 파빌리온 (13×10, town)
  15. `c65_fortified_river_bridge_watchgate` — 요새화 강다리 보루·수문 감시탑 (15×10, castle)
  16. `c65_memorial_library_triumphal_arch`  — 기념 도서관·현자 개선 아치관 (14×10, town)
  17. `c65_mediterranean_coastal_archway`    — 지중해풍 백회 해안 종루 아치문 (13×10, harbour)
  18. `c65_mountain_pass_stone_gate_bell`    — 산악 관문 석조 성문·경보 종루 (13×10, castle)
  19. `c65_twin_brazier_imperial_arch`       — 쌍성화 제국 개선 대의장문 (14×10, castle)
  20. `c65_grand_twin_skybridge_citadel_gate`— 트윈 스카이브릿지 대성채 중앙관문 (16×11, castle)
"""
from __future__ import annotations

import json
import math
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

PACK_SLUG = "cat65_bridges_monuments_20"
PACK_TITLE = "교량가옥·개선문·시계탑·공중회랑·기념관문 20종"
OUT_DIR = BGEN_ROOT / "catalog100" / PACK_SLUG
PARTS_DIR = OUT_DIR / "parts"

CANONICAL_CATS = {"town", "castle", "harbour"}
CANONICAL_INTERIORS = {
    "waiting_room",
    "guard_room",
    "great_hall",
    "shop",
    "chapel",
    "barracks",
    "study",
    "tavern",
}

# =============================================================================
# Locked 91-Color `beodeul-city.json` Palette Tokens (zero #000000, binary alpha)
# =============================================================================

# Deep Navy / Cobalt / Astral Indigo / Verdigris Teal Ramp
NV0 = pal_color("#071528")
IND_DK = pal_color("#201e45")
SL_DK = pal_color("#212d42")
IND_MD = pal_color("#2e2b66")
BLU_MD = pal_color("#524cb1")
BLU_HI = pal_color("#5650b5")
LAV_LT = pal_color("#cbc6e5")
TEAL_DK = pal_color("#374243")
PAT_MD = pal_color("#5b6667")
TEAL_HI = pal_color("#3fa2ae")

# Material-Tinted Dark Outlines, Iron, Slate & Dressed Ashlar Ramp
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
ALB = pal_color("#dee0dd")
WHT = pal_color("#f7fdff")

# Warm Limestone / Alabaster / Marble Ramp
LM_DK = pal_color("#867972")
LM_WSH = pal_color("#9a8c81")
LM_MOR = pal_color("#ad9d94")
LM_SHD = pal_color("#bcaaa0")
LM_MID = pal_color("#c8b5a8")
LM_BUFF = pal_color("#d9d2be")
MB_A = pal_color("#e5d4c3")
MB_B = pal_color("#ebd5c5")
MB_LT = pal_color("#f0d9c9")
MB_HI = pal_color("#f4ddcc")

# Gold / Gilded Brass / Cast Bronze / Terracotta / Seasoned Oak Ramp
G_HI = pal_color("#f0df97")
G_GOLD = pal_color("#fbc10d")
BRASS = pal_color("#c69250")
BRONZE = pal_color("#ad793e")
BRONZE_SH = pal_color("#885a26")
AMBER = pal_color("#c97a33")
TC_LT = pal_color("#ba7033")
TC_MD = pal_color("#9b5d2b")
TC_RD = pal_color("#b85530")

W0 = pal_color("#1e150a")
W1 = pal_color("#312210")
W2 = pal_color("#452a17")
W3 = pal_color("#573921")
W4 = pal_color("#653f23")
W5 = pal_color("#744c2a")
W6 = pal_color("#ae6930")

# Heraldic Crimson & Laurel Foliage Ramp
R_DK = pal_color("#502120")
R_MD = pal_color("#793130")
R_LT = pal_color("#923b3a")
R_VIV = pal_color("#a40100")

F0 = pal_color("#3f723e")
F1 = pal_color("#618c3b")
F2 = pal_color("#729c44")
F3 = pal_color("#84ab52")
F_HI = pal_color("#8bb14e")

COMMON_TAGS = [
    "버들항",
    "교량가옥",
    "성문",
    "아치문",
    "기념물",
    "랜드마크",
    "단차",
    "공간감",
    "beodeul",
    "monument",
    "bridge-house",
    "archway",
    "gatehouse",
    "civic-landmark",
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

    def clear_px(self, x: int, y: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.arr[y, x] = (0, 0, 0, 0)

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

    def to_image(self) -> Image.Image:
        return Image.fromarray(self.arr, mode="RGBA")

    def to_overlay_image(self) -> Image.Image:
        for ty in range(self.ht):
            for tx in range(self.wt):
                sub = self.arr[ty * 16 : (ty + 1) * 16, tx * 16 : (tx + 1) * 16, 3]
                assert not bool((sub == 255).all()), (
                    f"Overlay sub-cell ({tx},{ty}) is 100% opaque; must keep >=1 transparent pixel"
                )
        return Image.fromarray(self.arr, mode="RGBA")


# =============================================================================
# PART A — AUTHOR 6 CRISP 16px SIGNATURE PARTS (`c65_*`)
# =============================================================================


def make_c65_clockface_astro_bronze_2x2() -> Image.Image:
    """`c65_clockface_astro_bronze_2x2` (`2x2`, `32x32`): bronze astronomical city clockface.

    Features Beodeul material-tinted dark bronze outer framing (`W1`/`I0`), ornate corner zodiac
    spandrel brackets, gilded chapter ring with 12 Roman ticks, deep night-cobalt astrolabe disc,
    eccentric brass ecliptic ring, golden sun & silver moon emblems, and 10:10 gilded hands.
    """
    cv = GridCanvas(2, 2)
    cx, cy = 15.5, 15.5

    # 1. Moulded Bronze Spandrel Backing Square (`x=2..29, y=2..29` with clipped outer corners)
    for y in range(2, 30):
        for x in range(2, 30):
            if (x in (2, 29) and y in (2, 3, 28, 29)) or (y in (2, 29) and x in (2, 3, 28, 29)):
                continue  # keep outer corners transparent (`to_overlay_image`)
            on_border = (
                x in (2, 29)
                or y in (2, 29)
                or (x in (3, 28) and y in (3, 28))
            )
            if on_border:
                col = W1 if (x + y < 31) else I0
            elif x == 3 or y == 3:
                col = G_HI if (x + y < 26) else BRASS
            elif x == 28 or y == 28:
                col = BRONZE_SH
            else:
                col = BRONZE if (x + y) % 2 == 0 else W4
            cv.px(x, y, col)

    # Corner gilded rosette filigree studs (`(5,5), (25,5), (5,25), (25,25)`)
    for sx, sy in ((5, 5), (25, 5), (5, 25), (25, 25)):
        cv.rect(sx, sy, sx + 1, sy + 1, G_GOLD)
        cv.px(sx, sy, G_HI)

    # 2. Circular Cast-Bronze Bezel, Ivory Chapter Ring & Cobalt Astrolabe Core
    for y in range(3, 29):
        for x in range(3, 29):
            dx, dy = x - cx, y - cy
            d = math.hypot(dx, dy)
            lit = (dx + dy) <= 0.5
            if 11.4 <= d <= 13.0:
                if d >= 12.3:
                    col = W1 if lit else I0
                else:
                    col = G_HI if (dx < -2 and dy < -2) else (G_GOLD if lit else BRONZE_SH)
                cv.px(x, y, col)
            elif 8.6 <= d < 11.4:
                # Luminous ivory chapter ring
                col = WHT if lit else MB_A
                cv.px(x, y, col)
            elif 7.6 <= d < 8.6:
                # Inner gilded astrolabe ring
                col = G_GOLD if lit else BRASS
                cv.px(x, y, col)
            elif d < 7.6:
                # Deep night-cobalt astral dial + eccentric brass zodiac ring
                ecc = math.hypot(dx - 1.2, dy + 1.0)
                if 4.3 <= ecc <= 5.2:
                    col = G_HI if dy < 0 else BRASS
                else:
                    col = IND_DK if (dx + dy > 1) else (IND_MD if (x + y) % 3 != 0 else BLU_MD)
                cv.px(x, y, col)

    # 3. 12 Crisp Hour Numerals around Ivory Chapter Ring (`r = 10.0`)
    for hr in range(12):
        ang = math.radians(hr * 30 - 90)
        tx = int(round(cx + 10.0 * math.cos(ang)))
        ty = int(round(cy + 10.0 * math.sin(ang)))
        cv.px(tx, ty, NV0 if hr % 3 == 0 else W2)

    # 4. Astral Sun (`(13, 12)`), Crescent Moon (`(19, 18)`) & 10:10 Gilded Pointer Hands
    cv.rect(12, 11, 13, 12, G_GOLD)
    cv.px(12, 11, WHT)
    cv.px(19, 18, WHT)
    cv.px(18, 19, LAV_LT)

    # Hour hand (pointing ~10 o'clock) + Minute hand (pointing ~2 o'clock)
    for hx, hy in ((14, 15), (13, 14), (12, 13), (11, 13)):
        cv.px(hx, hy, G_HI)
    for mx, my in ((17, 15), (18, 14), (19, 13), (20, 12), (21, 11)):
        cv.px(mx, my, G_HI if mx < 20 else G_GOLD)
    cv.rect(15, 15, 16, 16, G_GOLD)
    cv.px(15, 15, WHT)

    # 1px bottom drop shadow (`y=30, x=5..27`)
    cv.hline(5, 27, 30, I0)
    return cv.to_overlay_image()


def make_c65_viaduct_twin_arch_pier_4x3() -> Image.Image:
    """`c65_viaduct_twin_arch_pier_4x3` (`4x3`, `64x48`): stone twin-arch viaduct & cutwater pier.

    Features crisp dark-outlined moulded parapet cornice (`y=2..8`), dressed limestone ashlar spandrels,
    a central faceted 3/4 triangular cutwater starling pier (`x=28..35`), radial carved voussoirs on
    TWO semicircular arches (`cx=15.5` & `cx=48.5`), shaded barrel soffits, and TWO true open `alpha=0`
    archways (`x=9..22, y=23..47` & `x=42..55, y=23..47`).
    """
    cv = GridCanvas(4, 3)

    # 1. Top dark-outlined parapet coping & dentil cornice (`y=0..6, x=0..63` — flush at y=0!)
    cv.hline(0, 63, 0, I1)       # crisp Beodeul dark top outline, flush with row above!
    cv.hline(0, 63, 1, WHT)
    cv.hline(0, 63, 2, MB_HI)
    cv.hline(0, 63, 3, LM_BUFF)
    for dx in range(1, 63, 4):
        cv.px(dx, 3, LM_DK)
        cv.px(dx + 1, 3, WHT)
    cv.hline(0, 63, 4, LM_MOR)
    cv.hline(0, 63, 5, I1)
    cv.hline(0, 63, 6, I0)

    # 2. Dressed Ashlar & Rusticated Limestone Viaduct Body (`y=7..47, x=0..63`)
    for y in range(7, 48):
        hj = (y % 5 == 0)
        stag = 5 if ((y // 5) % 2 == 1) else 0
        for x in range(64):
            vj = ((x + stag) % 10 == 0)
            if y == 47:
                col = I0
            elif y == 46:
                col = I3
            elif x in (0, 63):
                col = I2 if x == 63 else LM_DK
            elif hj or vj:
                col = LM_DK
            elif y % 5 == 1:
                col = MB_HI if x < 32 else ALB
            else:
                col = MB_B if (x + y) % 3 != 0 else LM_BUFF
            cv.px(x, y, col)

    # 3. Twin Semicircular Voussoir Viaduct Arches (`cx = 15.5` and `cx = 48.5`, `cy = 24.0`)
    for acx in (15.5, 48.5):
        ix0, ix1 = int(acx - 11.5), int(acx + 11.5)
        for y in range(10, 48):
            for x in range(ix0, ix1 + 1):
                dx = x - acx
                dy = y - 24.0
                if y <= 24:
                    r = math.hypot(dx, dy * 1.05)
                    in_open = r < 7.8
                    in_ring = 7.8 <= r <= 11.0
                else:
                    in_open = abs(dx) < 7.8
                    in_ring = 7.8 <= abs(dx) <= 10.6

                if in_ring:
                    if y <= 24:
                        ang = math.atan2(-dy, dx)
                        seg = int(round(ang * 7.0 / math.pi))
                        if abs(dx) <= 1.5 and y <= 17:
                            col = WHT if dx <= 0 else G_HI  # proud sculpted keystone
                        elif seg % 2 == 0:
                            col = MB_HI if dx < 0 else LM_MID
                        else:
                            col = ALB if dx < 0 else I7
                        if r >= 10.3:
                            col = LM_DK
                        elif r <= 8.5:
                            col = I1
                    else:
                        if y == 25:
                            col = WHT  # impost moulding
                        elif y == 26:
                            col = I1
                        elif y == 47:
                            col = I0
                        elif y % 5 == 0:
                            col = I2
                        elif dx < 0:
                            col = I5 if abs(dx) < 8.8 else MB_LT
                        else:
                            col = WHT if abs(dx) < 8.8 else LM_MID
                    cv.px(x, y, col)
                elif in_open:
                    soffit_y = int(round(21.5 - 0.065 * (dx * dx)))
                    if y <= soffit_y:
                        cv.px(x, y, NV0 if y < soffit_y - 1 else I1)
                    elif dx < -5.8:
                        # 2px perspective inner west pier wall
                        cv.px(x, y, I0 if y == 47 else (I2 if y % 5 != 0 else I0))
                    else:
                        cv.clear_px(x, y)

    # 4. Central 3/4 Triangular Cutwater Starling Buttress Pier (`x=28..35, y=14..47`)
    cv.hline(29, 34, 13, I1)
    cv.hline(28, 35, 14, WHT)
    cv.hline(32, 35, 14, ALB)
    cv.hline(28, 35, 15, LM_DK)
    for y in range(16, 48):
        if y == 47:
            cv.hline(27, 36, y, I0)
        elif y == 36:
            # Bronze flood-gauge collar band on central pier
            cv.hline(28, 35, y, G_GOLD)
            cv.px(28, y, G_HI)
            cv.px(35, y, BRONZE_SH)
        else:
            cv.px(28, y, LM_DK)
            cv.px(29, y, WHT)
            cv.px(30, y, MB_HI)
            cv.px(31, y, WHT)       # crisp 3/4 central cutwater prow arris!
            cv.px(32, y, LM_BUFF)
            cv.px(33, y, LM_MOR)
            cv.px(34, y, I4)
            cv.px(35, y, I1)

    return cv.to_image()


def make_c65_crown_triumphal_wreath_4x2() -> Image.Image:
    """`c65_crown_triumphal_wreath_4x2` (`4x2`, `64x32`): heraldic triumphal wreath pediment.

    Obeys SD3 with a gentle classical architectural pitch (`y=6..24, x=2..61`), crisp 1px dark stone
    outer outline (`I1`), corner golden eagle/urn acroteria, and a central crimson-and-cobalt shield
    framed by a lush laurel victory wreath.
    """
    cv = GridCanvas(4, 2)

    # 1. Central Golden Crest Finial (`x=29..34, y=1..7`)
    cv.hline(31, 32, 1, W1)
    cv.hline(30, 33, 2, G_HI)
    cv.rect(29, 3, 34, 5, G_GOLD)
    cv.px(29, 3, W1)
    cv.px(34, 3, W1)
    cv.px(30, 3, WHT)
    cv.px(33, 5, BRONZE_SH)
    cv.hline(30, 33, 6, BRONZE_SH)

    # 2. Gentle Classical Limestone Pediment (`y=6..24, x=2..61`) with 1px dark `I1` raking outline!
    for y in range(6, 25):
        span = int(round((y - 5) * 1.55))  # reaches half-width ~29 at y=24 (gentle architectural slope)
        x0, x1 = max(2, 31 - span), min(61, 32 + span)
        for x in range(x0, x1 + 1):
            d_edge = min(x - x0, x1 - x)
            if d_edge == 0 or (y == 6 and x in (31, 32)):
                col = I1  # crisp Beodeul dark outer outline!
            elif d_edge in (1, 2):
                col = WHT if x <= 32 else ALB
            elif d_edge == 3:
                col = LM_DK
            else:
                col = MB_A if x <= 31 else LM_MID
            cv.px(x, y, col)

    # 3. Corner Gilded Acroteria Urns (`x=3..6` & `x=57..60`, `y=15..23`)
    for ux, is_east in ((3, False), (57, True)):
        cv.hline(ux + 1, ux + 2, 15, W1)
        cv.rect(ux, 16, ux + 3, 20, G_GOLD if not is_east else BRASS)
        cv.vline(ux, 16, 20, W1)
        cv.vline(ux + 3, 16, 20, I0)
        cv.px(ux + 1, 17, WHT if not is_east else G_HI)
        cv.hline(ux, ux + 3, 21, ALB)
        cv.hline(ux, ux + 3, 22, I1)

    # 4. Central Laurel Victory Wreath & Heraldic Shield (`cx=31.5, cy=17.5`)
    for y in range(11, 24):
        for x in range(23, 41):
            dx, dy = (x - 31.5) * 0.85, (y - 17.5)
            d = math.hypot(dx, dy)
            if 4.2 <= d <= 6.3:
                col = F0 if d >= 5.7 else (F_HI if (dx + dy) < 0 else (F2 if dy < 2 else F1))
                cv.px(x, y, col)
            elif d < 4.2:
                if d >= 3.3:
                    col = G_HI if (dx + dy) < 0 else G_GOLD
                else:
                    col = R_VIV if x < 32 else BLU_MD
                cv.px(x, y, col)
    cv.rect(31, 16, 32, 18, G_HI)  # golden star/crown emblem in shield center
    cv.hline(29, 34, 23, R_VIV)    # crimson wreath ribbon bow

    # 5. Horizontal Dentil Cornice & Shadow (`x=1..62, y=25..30`)
    cv.hline(1, 62, 25, I1)
    cv.hline(1, 62, 26, WHT)
    cv.hline(1, 62, 27, MB_HI)
    for dx in range(3, 60, 3):
        cv.px(dx, 28, LM_DK)
        cv.px(dx + 1, 28, ALB)
    cv.hline(1, 62, 29, I1)
    cv.hline(2, 62, 30, I0)

    return cv.to_overlay_image()


def make_c65_skybridge_timber_gallery_4x4() -> Image.Image:
    """`c65_skybridge_timber_gallery_4x4` (`4x4`, `64x64`): covered timber & terracotta footbridge gallery.

    Top (`y=2..16`): warm terracotta-and-oak 3/4 pitched shingle roof with crisp dark ridge outline (`W1`).
    Middle (`y=17..36`): carved seasoned-oak bridge-shop gallery with 3 glowing multipane windows & flowerboxes.
    Bottom (`y=37..63`): heavy timber king-post arch & stone corbel abutments leaving `x=9..54, y=44..63` open!
    """
    cv = GridCanvas(4, 4)

    # 1. Warm Terracotta & Oak 3/4 Shingle Roof (`x=0..63, y=2..16`, `y=0..1` sky clear)
    cv.hline(0, 63, 2, W1)       # crisp Beodeul material-tinted dark ridge outline
    cv.hline(0, 63, 3, G_HI)     # sunlit brass/terracotta ridge roll
    cv.hline(0, 63, 4, BRASS)
    for y in range(5, 15):
        t_row = (y - 5) // 3
        stag = 3 if (t_row % 2 == 1) else 0
        for x in range(64):
            if (y - 5) % 3 == 2:
                col = W2 if ((x + stag) % 6 != 0) else W1
            elif (x + stag) % 6 == 0:
                col = TC_MD
            else:
                col = AMBER if y < 9 else (TC_LT if (x + y) % 3 != 0 else TC_RD)
            cv.px(x, y, col)
    cv.hline(0, 63, 15, BRASS)
    cv.hline(0, 63, 16, W1)
    cv.hline(0, 63, 17, W0)

    # 2. Carved Seasoned-Oak Gallery Body (`x=0..63, y=18..36`)
    for y in range(18, 37):
        for x in range(64):
            is_post = x in (0, 1, 2, 20, 21, 42, 43, 61, 62, 63)
            is_rail = y in (18, 19, 31, 35, 36)
            if y == 36:
                col = W0
            elif is_post or is_rail:
                col = W6 if (y == 18 or x in (1, 20, 42, 61)) else (W4 if y != 35 else W1)
            else:
                col = MB_HI if (x + y) % 4 != 0 else MB_A
            cv.px(x, y, col)

    # 3. Three Warm-Lit Gallery Shop Windows + Blossoming Sill Planters (`x=5..16, 25..38, 47..58`)
    for wx0, wx1 in ((5, 16), (25, 38), (47, 58)):
        cv.rect(wx0, 20, wx1, 29, W1)
        mid_x = (wx0 + wx1) // 2
        for py in range(21, 29):
            for px in range(wx0 + 1, wx1):
                if px == mid_x or py == 25:
                    col = W3
                elif py <= 24:
                    col = WHT if (px == wx0 + 1 and py == 21) else G_HI
                else:
                    col = G_GOLD if (px + py) % 2 == 0 else AMBER
                cv.px(px, py, col)
        # Window flowerbox (`y=30..33`)
        cv.rect(wx0, 31, wx1, 33, W3)
        cv.hline(wx0, wx1, 33, W1)
        for fx in range(wx0, wx1 + 1):
            cv.px(fx, 29, F_HI if fx % 2 == 0 else F2)
            cv.px(fx, 30, R_VIV if fx % 4 == 1 else (G_GOLD if fx % 4 == 3 else F1))

    # 4. Heavy Moulded Timber Deck Beam & Corbelled Arch Span (`y=37..63`)
    cv.hline(0, 63, 37, W6)
    cv.hline(0, 63, 38, W4)
    cv.hline(0, 63, 39, W1)

    acx = 31.5
    for y in range(40, 64):
        for x in range(64):
            dx = abs(x - acx)
            arch_ceil = 43.0 + 0.042 * (dx * dx)
            if dx >= 23.0:
                if (x <= 8 and y - 40 > (9 - x) * 3) or (x >= 55 and y - 40 > (x - 54) * 3):
                    continue
                col = ALB if x < 32 else LM_MID
                if y % 4 == 0:
                    col = I2
                elif x in (8, 55):
                    col = I1
                cv.px(x, y, col)
            elif y <= int(round(arch_ceil)):
                if y >= int(round(arch_ceil)) - 1:
                    col = W6 if x < 32 else W4
                else:
                    col = W0 if y < 42 else W2
                cv.px(x, y, col)

    return cv.to_image()


def make_c65_cupola_carillon_bellcage_3x3() -> Image.Image:
    """`c65_cupola_carillon_bellcage_3x3` (`3x3`, `48x48`): domed bronze 3-bell carillon bell-cage.

    Obeys SD3 with a gentle rounded 3/4 verdigris-and-bronze cupola dome (`y=6..18`), 1px dark outer
    outline (`SL_DK`/`I0`), open 4-pillar wrought-iron & stone belfry cage (`y=19..38`) housing three
    graduated cast-bronze carillon bells, and stepped limestone curb base (`y=39..45`).
    """
    cv = GridCanvas(3, 3)

    # 1. Gilded Star Weathervane Finial (`x=21..26, y=1..5`)
    cv.hline(23, 24, 1, W1)
    cv.vline(23, 2, 5, G_HI)
    cv.vline(24, 2, 5, G_GOLD)
    cv.hline(21, 26, 3, G_GOLD)
    cv.px(21, 3, W1)
    cv.px(26, 3, W1)
    cv.px(23, 3, WHT)

    # 2. Rounded 3/4 Verdigris & Bronze Ribbed Cupola Dome (`y=6..18, x=6..41`)
    dome_rows = [
        (6, 17, 30),
        (7, 13, 34),
        (8, 11, 36),
        (9, 9, 38),
        (10, 8, 39),
        (11, 7, 40),
        (12, 7, 40),
        (13, 6, 41),
        (14, 6, 41),
        (15, 6, 41),
        (16, 5, 42),
        (17, 5, 42),
    ]
    for y, x0, x1 in dome_rows:
        for x in range(x0, x1 + 1):
            rel = (x - x0) / max(1, x1 - x0)
            if x in (x0, x1) or (y == 6 and 18 <= x <= 29):
                col = SL_DK if x == x0 or y == 6 else I0  # crisp dark outer outline!
            elif y == 7:
                col = G_HI if x < 24 else G_GOLD
            elif x in (23, 24, int(round(x0 + (x1 - x0) * 0.3)), int(round(x0 + (x1 - x0) * 0.7))):
                col = G_HI if rel < 0.5 else BRASS
            elif rel < 0.28:
                col = TEAL_HI
            elif rel < 0.68:
                col = PAT_MD
            else:
                col = TEAL_DK
            cv.px(x, y, col)

    # Moulded bronze & limestone cornice (`x=4..43, y=18..20`)
    cv.hline(4, 43, 18, W1)
    cv.hline(4, 43, 19, G_HI)
    cv.hline(24, 43, 19, G_GOLD)
    cv.hline(4, 43, 20, I0)

    # 3. Open 4-Pier Stone & Wrought-Iron Carillon Cage (`y=21..38`)
    for px0 in (13, 32):
        cv.rect(px0, 21, px0 + 2, 38, I2)
        cv.vline(px0, 21, 38, I5)
    for px0, is_east in ((6, False), (37, True)):
        cv.rect(px0, 21, px0 + 4, 38, ALB if not is_east else LM_BUFF)
        cv.vline(px0, 21, 38, I1)
        cv.vline(px0 + 1, 21, 38, WHT if not is_east else ALB)
        cv.vline(px0 + 4, 21, 38, I0)
        cv.hline(px0 + 1, px0 + 3, 22, G_GOLD)
        cv.hline(px0 + 1, px0 + 3, 37, G_GOLD)

    # Wrought-iron carillon yoke bar (`x=11..36, y=21..23`)
    cv.hline(11, 36, 21, I1)
    cv.hline(11, 36, 22, G_GOLD)
    cv.hline(11, 36, 23, I0)

    # Three Graduated Cast-Bronze Carillon Bells!
    # Left & Right Chime Bells (`x=11..16` & `x=31..36`, `y=24..31`)
    for bx0 in (11, 31):
        cv.rect(bx0 + 1, 24, bx0 + 4, 29, G_GOLD)
        cv.vline(bx0 + 1, 24, 29, G_HI)
        cv.vline(bx0 + 4, 24, 29, BRONZE_SH)
        cv.hline(bx0, bx0 + 5, 30, G_HI)
        cv.px(bx0 + 5, 30, BRASS)
        cv.hline(bx0 + 2, bx0 + 3, 31, WHT)

    # Central Bourdon Bell (`x=19..28, y=24..35`)
    cv.rect(20, 24, 27, 31, G_GOLD)
    cv.vline(20, 24, 31, G_HI)
    cv.vline(21, 24, 31, WHT)
    cv.vline(26, 24, 31, BRASS)
    cv.vline(27, 24, 31, BRONZE_SH)
    cv.rect(19, 32, 28, 33, G_GOLD)
    cv.px(19, 32, WHT)
    cv.px(28, 33, BRONZE_SH)
    cv.hline(19, 28, 34, W1)
    cv.rect(23, 34, 24, 35, WHT)

    # Bronze safety balustrade (`x=11..36, y=36..38`)
    cv.hline(11, 36, 36, G_HI)
    for rx in range(12, 36, 3):
        cv.vline(rx, 37, 38, BRASS)

    # 4. Stepped Limestone & Bronze Curb Base (`x=4..43, y=39..45`)
    cv.rect(4, 39, 43, 44, MB_B)
    cv.hline(4, 43, 39, I1)
    cv.hline(5, 42, 40, WHT)
    cv.hline(5, 42, 42, LM_BUFF)
    cv.vline(4, 39, 44, I1)
    cv.vline(43, 39, 44, I0)
    cv.hline(4, 43, 44, I1)
    cv.hline(5, 43, 45, I0)

    return cv.to_overlay_image()


def make_c65_addon_lion_keystone_2x2() -> Image.Image:
    """`c65_addon_lion_keystone_2x2` (`2x2`, `32x32`): ceremonial stone & gilt guardian-lion keystone."""
    cv = GridCanvas(2, 2)

    # 1. Tapered Carved Alabaster Keystone Escutcheon (`y=3..28`) with 1px `I1`/`I0` outline
    for y in range(3, 29):
        hw = 12 if y <= 10 else (11 if y <= 17 else (10 if y <= 23 else 8))
        x0, x1 = 16 - hw, 15 + hw
        for x in range(x0, x1 + 1):
            if x == x0 or y == 3:
                col = I1
            elif x == x1 or y == 28:
                col = I0
            elif x == x0 + 1 or y == 4:
                col = WHT
            elif x == x1 - 1 or y == 27:
                col = LM_DK
            else:
                col = MB_HI if x < 16 else ALB
            cv.px(x, y, col)

    # 2. Gilded 3-Point Civic Crown atop Keystone (`x=10..21, y=5..8`)
    for cx0 in (10, 14, 19):
        w = 4 if cx0 == 14 else 2
        cv.rect(cx0, 5 if cx0 == 14 else 6, cx0 + w - 1, 8, G_GOLD)
        cv.px(cx0, 5 if cx0 == 14 else 6, WHT)
    cv.hline(10, 21, 8, BRONZE_SH)

    # 3. High-Relief Gilded-Bronze Guardian Lion Head (`x=8..23, y=9..22`)
    for y in range(9, 23):
        for x in range(8, 24):
            dx, dy = x - 15.5, y - 15.5
            d = math.hypot(dx, dy)
            if 5.2 <= d <= 7.6:
                # Sculpted radial lion mane curls
                curl = (x + y) % 3 == 0
                if d >= 6.9:
                    col = W1
                elif curl:
                    col = BRONZE_SH if dx > 0 else BRASS
                else:
                    col = G_HI if (dx + dy) < 0 else G_GOLD
                cv.px(x, y, col)
            elif d < 5.2:
                # Lion face & muzzle
                col = G_HI if (dx < 0 and dy < 1) else (G_GOLD if dy < 3 else BRASS)
                cv.px(x, y, col)

    # Fierce dark eyes, brow, nose & open jaws
    cv.px(13, 14, NV0)
    cv.px(18, 14, NV0)
    cv.px(13, 13, WHT)
    cv.px(18, 13, G_HI)
    cv.rect(15, 16, 16, 17, W2)   # lion nose
    cv.hline(14, 17, 19, W0)      # jaws clamping ceremonial ring

    # 4. Heavy Ceremonial Brass Gate-Ring (`cx=15.5, cy=23.5, r=4.2`)
    for y in range(19, 29):
        for x in range(10, 22):
            d = math.hypot(x - 15.5, y - 23.5)
            if 3.0 <= d <= 4.6:
                col = W1 if d >= 4.1 else (G_HI if x < 16 and y < 24 else G_GOLD)
                cv.px(x, y, col)

    cv.hline(9, 23, 29, I0)
    return cv.to_overlay_image()


def author_c65_parts() -> list[Path]:
    """Generate and strictly verify all 6 `c65_*` modular parts (`pv=0`, `av=0`, `#000000=0`)."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    for stale in PARTS_DIR.glob("*.png"):
        stale.unlink()

    specs: list[tuple[str, Image.Image, bool]] = [
        ("c65_clockface_astro_bronze_2x2.png", make_c65_clockface_astro_bronze_2x2(), False),
        ("c65_viaduct_twin_arch_pier_4x3.png", make_c65_viaduct_twin_arch_pier_4x3(), True),
        ("c65_crown_triumphal_wreath_4x2.png", make_c65_crown_triumphal_wreath_4x2(), False),
        ("c65_skybridge_timber_gallery_4x4.png", make_c65_skybridge_timber_gallery_4x4(), True),
        ("c65_cupola_carillon_bellcage_3x3.png", make_c65_cupola_carillon_bellcage_3x3(), False),
        ("c65_addon_lion_keystone_2x2.png", make_c65_addon_lion_keystone_2x2(), False),
    ]
    saved: list[Path] = []
    for fname, im, chk_dark in specs:
        saved.append(save_verified_part(im, PARTS_DIR / fname, check_dark0=chk_dark))
    return saved


# =============================================================================
# PART B — REUSABLE STAMP MACROS & 20 BRIDGES, GATES & CIVIC MONUMENTS
# =============================================================================

STONE_SLABS = ["c11_slab_stone_a", "c11_slab_stone_b"]
SLATE_SLABS = ["c11_slab_slate_a", "c11_slab_slate_b"]
COPPER_SLABS = ["c12_roof_copper_flat_a", "c12_roof_copper_flat_b"]
TIMBER_SLABS = ["c12_roof_timber_flat_a", "c12_roof_timber_flat_b"]
MARBLE_SLABS = ["c19_slab_marble_coffer_1x1", "c17_slab_marble_a", "c17_slab_marble_b"]
WHITEWASH_SLABS = ["c18_slab_whitewash_a", "c18_slab_whitewash_b"]
FORT_SLABS = ["c21_slab_fort_stone_a", "c21_slab_fort_stone_b"]
BASALT_SLABS = ["c21_slab_basalt_flat_a", "c21_slab_basalt_flat_b"]
FLEMISH_SLABS = ["c23_slab_flemish_brick_a", "c23_slab_flemish_brick_b"]
SHINGLE_SLABS = ["c31_roof_stone_shingle_a", "c31_roof_stone_shingle_b"]


def _parapet_deck(
    x0: int,
    y_north: int,
    w: int,
    deck_rows: int,
    slabs: list[str],
    *,
    style: str = "stone",
    west_parapet: bool = True,
    east_parapet: bool = True,
) -> list[dict[str, Any]]:
    """Stamp a crisp Beodeul-outlined 3/4 flat-roof parapet deck (`deck_rows >= 2` -> >=24-32px deck!)."""
    assert deck_rows >= 2, f"Flat roof at ({x0},{y_north}) must have deck_rows >= 2 (got {deck_rows})"
    stamps: list[dict[str, Any]] = []
    x1 = x0 + w - 1
    y_south = y_north + deck_rows

    if style == "brick":
        n_nw = n_m = n_ne = "c25_brick_parapet_n"
        s_sw = s_m = s_se = "c25_brick_parapet_s"
    elif style == "terracotta":
        n_nw = n_m = n_ne = "c25_brick_parapet_n"
        s_sw = s_m = s_se = "c13_parapet_terracotta_s"
    else:
        n_nw = "rd_parapet_north_nw_1x1" if west_parapet else "rd_parapet_north_m_1x1"
        n_m = "rd_parapet_north_m_1x1"
        n_ne = "rd_parapet_north_ne_1x1" if east_parapet else "rd_parapet_north_m_1x1"
        s_sw = "rd_parapet_south_sw_1x1" if west_parapet else "rd_parapet_south_m_1x1"
        s_m = "rd_parapet_south_m_1x1"
        s_se = "rd_parapet_south_se_1x1" if east_parapet else "rd_parapet_south_m_1x1"

    n_var = len(slabs)
    # Fill slab deck across `y_north + 1 .. y_south` (keep `y_north` sky margin above north parapet clean!)
    for cy in range(y_north + 1, y_south + 1):
        for cx in range(x0, x1 + 1):
            stamps.append({"part": slabs[(cx * 3 + cy) % n_var], "x": cx, "y": cy})

    stamps.append({"part": n_nw, "x": x0, "y": y_north})
    for cx in range(x0 + 1, x1):
        stamps.append({"part": n_m, "x": cx, "y": y_north})
    if x1 > x0:
        stamps.append({"part": n_ne, "x": x1, "y": y_north})

    for cy in range(y_north + 1, y_south):
        if west_parapet:
            stamps.append({"part": "rd_parapet_west_1x1", "x": x0, "y": cy})
        if east_parapet:
            stamps.append({"part": "rd_parapet_east_1x1", "x": x1, "y": cy})

    stamps.append({"part": s_sw, "x": x0, "y": y_south})
    for cx in range(x0 + 1, x1):
        stamps.append({"part": s_m, "x": cx, "y": y_south})
    if x1 > x0:
        stamps.append({"part": s_se, "x": x1, "y": y_south})
    return stamps


def _slate_eave(x0: int, y: int, w: int, *, right_cap: bool = True) -> list[dict[str, Any]]:
    end_mid = x0 + w - 1 if right_cap else x0 + w
    out = [
        {"part": "c11_slate_eave_mA" if (cx - x0) % 2 == 0 else "c11_slate_eave_mB", "x": cx, "y": y}
        for cx in range(x0, end_mid)
    ]
    if right_cap:
        out.append({"part": "c11_slate_eave_r", "x": x0 + w - 1, "y": y})
    return out


def _marble_eave(x0: int, y: int, w: int) -> list[dict[str, Any]]:
    return [{"part": "c20_marble_eave_1x1", "x": cx, "y": y} for cx in range(x0, x0 + w)]


def _wall(kind: str, x: int, y: int, w: int) -> dict[str, Any]:
    table: dict[str, tuple[str, list[str], str]] = {
        "stone": ("ge_wall_stone_l", ["ge_wall_stone_mA", "ge_wall_stone_mB"], "ge_wall_stone_r"),
        "plinth": ("ge_wall_plinth_l", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),
        "marble2f": ("rm_wall_marble2f_l", ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"], "rm_wall_marble2f_r"),
        "rustic1f": ("rm_wall_rustic1f_l", ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"], "rm_wall_rustic1f_r"),
        "timber2f": ("tc_wall_timber2f_l", ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB"], "tc_wall_timber2f_r"),
        "tc_stone1f": ("tc_wall_stone1f_l", ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"], "tc_wall_stone1f_r"),
        "brick2f": ("bg_wall_brick2f_l", ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"], "bg_wall_brick2f_r"),
        "slate1f": ("bg_wall_slate1f_l", ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"], "bg_wall_slate1f_r"),
        "clap2f": ("wt_wall_clap2f_l", ["wt_wall_clap2f_mA", "wt_wall_clap2f_mB"], "wt_wall_clap2f_r"),
        "cobble1f": ("wt_wall_cobble1f_l", ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"], "wt_wall_cobble1f_r"),
        "field1f": ("mc_wall_field1f_l", ["mc_wall_field1f_mA", "mc_wall_field1f_mB"], "mc_wall_field1f_r"),
        "granite": ("cf_wall_granite_l", ["cf_wall_granite_mA", "cf_wall_granite_mB"], "cf_wall_granite_r"),
        "basalt": ("cf_wall_basalt_l", ["cf_wall_basalt_mA", "cf_wall_basalt_mB"], "cf_wall_basalt_r"),
        "basalt_p": ("cf_wall_basalt_pl", ["cf_wall_basalt_pmA", "cf_wall_basalt_pmB"], "cf_wall_basalt_pr"),
        "stucco": ("c26_wall_stucco_l", ["c26_wall_stucco_m"], "c26_wall_stucco_r"),
    }
    l_p, mids, r_p = table[kind]
    return {"macro": "wall_span", "x": x, "y": y, "w": w, "left": l_p, "mids": mids, "right": r_p}


def _band(kind: str, x: int, y: int, w: int) -> dict[str, Any]:
    table: dict[str, tuple[str, list[str], str]] = {
        "stone": ("ge_band_stone_l", ["ge_band_stone_m"], "ge_band_stone_r"),
        "marble": ("rm_band_l", ["rm_band_m"], "rm_band_r"),
        "oak": ("tc_band_oak_l", ["tc_band_oak_m"], "tc_band_oak_r"),
        "brick": ("bg_band_l", ["bg_band_m"], "bg_band_r"),
        "wood": ("wt_band_l", ["wt_band_m"], "wt_band_r"),
    }
    l_p, mids, r_p = table[kind]
    return {"macro": "band_span", "x": x, "y": y, "w": w, "left": l_p, "mids": mids, "right": r_p}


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


def build_20_bridges_monuments() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # =========================================================================
    # 01. Grand Limestone Triumphal City Gate (`15x10`, `large`, `castle`) [Featured GIF]
    #     - Recessed Central 7w Triumphal Arch (`x=4..10, y=0..8`, baseline `y=8`)
    #       crowned with `c65_crown_triumphal_wreath_4x2` + `c40_triumphal_arch_vault_4x4`
    #     - Flanking +1-Forward 4w West & East Guard Bastions (`x=0..3` & `x=11..14`, `y=2..9`, baseline `y=9`)
    # =========================================================================
    buildings.append({
        "id": "c65_grand_limestone_triumphal_gate",
        "name": "대석회암 개선 대성문",
        "enName": "Grand Limestone Triumphal City Gate",
        "description": "월계관 개선 페디먼트와 아치 볼트가 솟은 7칸 중앙 개선문 양옆으로, 1칸 전진 돌출한 쌍둥이 석조 수비대 보루가 입체적인 성문 광장을 이루는 대도시 정문.",
        "cat": "castle",
        "interior": ["guard_room", "great_hall"],
        "tags": [*COMMON_TAGS, "개선문", "대성문", "도시정문", "월계관페디먼트", "수비대", "triumphal-arch", "city-gate", "limestone-gate"],
        "width": 15,
        "height": 10,
        "_open_arch_cols": [6, 7],
        "stamps": [
            # Recessed 7w Triumphal Arch Attic & Vault (`x=4..10, y=0..8`, baseline `y=8`)
            *_parapet_deck(4, 1, 7, 2, STONE_SLABS),
            {"part": "c19_roof_temple_brazier_1x2", "x": 4, "y": 0},
            {"part": "c65_crown_triumphal_wreath_4x2", "x": 5, "y": 0},
            {"part": "c19_roof_temple_brazier_1x2", "x": 10, "y": 0},
            _band("stone", 4, 4, 7),
            {"part": "ge_wall_stone_mA", "x": 4, "y": 5},
            {"part": "ge_wall_stone_mB", "x": 9, "y": 5},
            {"part": "ge_wall_stone_mA", "x": 10, "y": 5},
            {"part": "ge_wall_plinth_m", "x": 4, "y": 7},
            {"part": "ge_wall_plinth_m", "x": 9, "y": 7},
            {"part": "ge_wall_plinth_m", "x": 10, "y": 7},
            {"part": "c20_banner_royal_1x2", "x": 4, "y": 5},
            {"part": "c20_banner_royal_1x2", "x": 9, "y": 5},
            {"part": "c40_triumphal_arch_vault_4x4", "x": 5, "y": 5},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 5},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 7},
            {"part": "c12_ao_seam_left_1x3", "x": 10, "y": 4},
            {"part": "c12_ao_seam_left_1x3", "x": 10, "y": 6},

            # West +1-Forward 4w Guard Bastion (`x=0..3, y=2..9`, baseline `y=9`)
            *_parapet_deck(0, 2, 4, 2, STONE_SLABS),
            {"part": "c21_roof_flagpole_1x2", "x": 1, "y": 1},
            _wall("stone", 0, 5, 4),
            {"part": "sl_win_lancet_pair_2w", "x": 1, "y": 5},
            _band("stone", 0, 7, 4),
            _wall("plinth", 0, 8, 4),
            {"part": "c09_banner_shield_1x2", "x": 0, "y": 8},
            {"part": "c09_win_prison_bars_2w", "x": 1, "y": 8},
            {"part": "addon_lantern_lit", "x": 3, "y": 8},

            # East +1-Forward 4w Gatehouse Wing (`x=11..14, y=2..9`, baseline `y=9`)
            *_parapet_deck(11, 2, 4, 2, STONE_SLABS),
            {"part": "c21_roof_flagpole_1x2", "x": 13, "y": 1},
            _wall("stone", 11, 5, 4),
            {"part": "sl_win_lancet_pair_2w", "x": 12, "y": 5},
            _band("stone", 11, 7, 4),
            _wall("plinth", 11, 8, 4),
            {"part": "c09_sign_guard_crest_1x1", "x": 11, "y": 8},
            {"part": "cavity_arch_2x2", "x": 12, "y": 8},
            {"part": "c09_banner_shield_1x2", "x": 14, "y": 8},
        ],
        "doorEvents": [_door_arch(12, 8)],
    })

    # =========================================================================
    # 02. Astronomical 6x11 Plaza Clocktower (`6x11`, `medium`, `town`)
    #     - Recessed 6w Stepped Buttress Plinths (`x=0..5, y=5..9`, baseline `y=9`, `deck_rows=2`!)
    #     - Soaring 4w Shaft (`x=1..4, y=0..7`) with `c40_cupola_bronze_bell_4x3` + `c65_clockface_astro_bronze_2x2`
    #     - Forward (+1 south to `y=10`) 4w Base Entrance Pavilion (`x=1..4, y=8..10`)
    # =========================================================================
    buildings.append({
        "id": "c65_astronomical_plaza_clocktower",
        "name": "천문 황동시계 중앙광장 시계탑",
        "enName": "Astronomical Plaza Clocktower",
        "description": "청동 종각 큐폴라 아래 밤하늘 황도대를 새긴 황동 천문시계판(`c65_clockface_astro_bronze_2x2`)이 빛나고, 측면 부벽 대비 1칸 전진한 현관 파빌리온이 광장을 굽어보는 6x11 시계탑.",
        "cat": "town",
        "interior": ["study", "waiting_room"],
        "tags": [*COMMON_TAGS, "천문시계탑", "시계탑", "광장시계탑", "황동시계", "시보탑", "astronomical-clock", "clocktower", "plaza-tower"],
        "width": 6,
        "height": 11,
        "stamps": [
            # Recessed 6w Lateral Stepped Buttresses (`x=0..5, y=5..9`, baseline `y=9`)
            *_parapet_deck(0, 5, 6, 2, STONE_SLABS),
            _wall("plinth", 0, 8, 6),
            {"part": "tw_win_arrow_slit_1w", "x": 0, "y": 8},
            {"part": "tw_win_arrow_slit_1w", "x": 5, "y": 8},
            {"part": "c12_ao_seam_left_1x3", "x": 0, "y": 7},
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 8},

            # Central 4w Clocktower Shaft & Bronze Bell Cupola (`x=1..4, y=0..7`)
            *_parapet_deck(1, 1, 4, 2, STONE_SLABS),
            {"part": "c40_cupola_bronze_bell_4x3", "x": 1, "y": 0},
            _wall("stone", 1, 4, 4),
            {"part": "c65_clockface_astro_bronze_2x2", "x": 2, "y": 4},
            {"part": "addon_lantern_lit", "x": 1, "y": 4},
            {"part": "addon_lantern_lit", "x": 4, "y": 4},
            _wall("stone", 1, 6, 4),
            {"part": "c05_win_arcane_stained_2w", "x": 2, "y": 6},

            # Forward (+1 south to `y=10`) 4w Base Entrance Pavilion (`x=1..4, y=8..10`)
            *_slate_eave(1, 8, 4),
            _wall("plinth", 1, 9, 4),
            {"part": "c17_sign_compass_map_1x1", "x": 1, "y": 9},
            {"part": "cavity_arch_2x2", "x": 2, "y": 9},
            {"part": "addon_lantern_lit", "x": 4, "y": 9},
        ],
        "doorEvents": [_door_arch(2, 9)],
    })

    # =========================================================================
    # 03. Skybridge Twin-Merchant Towers (`15x10`, `large`, `town`)
    #     - Left Forward (`baseline y=9`) 5w Copper-Deck Clothier & Jeweler Tower (`x=0..4, y=1..9`)
    #     - Elevated `c65_skybridge_timber_gallery_4x4` (`x=5..8, y=2..5`, open street `y=6..9`!)
    #     - Right Recessed (`baseline y=8`) 6w Terracotta-Gable Merchant Counting Tower (`x=9..14, y=0..8`)
    # =========================================================================
    buildings.append({
        "id": "c65_skybridge_twin_merchant_towers",
        "name": "목조 구름다리 쌍둥이 대상관",
        "enName": "Skybridge Twin-Merchant Towers",
        "description": "전진 배치된 동판 평지붕 보석상 타워와 후퇴 배치된 테라코타 박공 대상관 2층을 꽃상자 목조 구름다리 회랑(`c65_skybridge_timber_gallery_4x4`)이 가로지르는 트윈 상인 타워.",
        "cat": "town",
        "interior": ["shop", "study"],
        "tags": [*COMMON_TAGS, "구름다리", "스카이브릿지", "쌍둥이상관", "대상관", "상점회랑", "skybridge", "twin-towers", "merchant-towers"],
        "width": 15,
        "height": 10,
        "_open_arch_cols": [5, 6, 7, 8],
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 0, "y": 5},
            {"part": "bg_wall_slate1f_mA", "x": 4, "y": 5},
            {"part": "bg_wall_slate1f_mA", "x": 9, "y": 5},
            {"part": "bg_wall_slate1f_mA", "x": 14, "y": 5},

            # Left Forward (`baseline y=9`) 5w Copper-Deck Merchant Tower (`x=0..4, y=1..9`)
            *_parapet_deck(0, 1, 5, 2, COPPER_SLABS, style="terracotta"),
            {"part": "c12_roof_cargo_hoist_2x2", "x": 2, "y": 1},
            *_slate_eave(0, 4, 5),
            _wall("timber2f", 0, 5, 5),
            {"part": "tc_win_oriel_bay_2w", "x": 1, "y": 5},
            _band("oak", 0, 7, 5),
            _wall("plinth", 0, 8, 5),
            {"part": "c02_sign_jeweler_1x1", "x": 0, "y": 8},
            {"part": "c02_win_jeweler_display_2w", "x": 1, "y": 8},
            {"part": "cavity_double_2x2", "x": 3, "y": 8},

            # Right Recessed (`baseline y=8`) 6w Terracotta-Gable Counting Tower (`x=9..14, y=0..8`)
            {"part": "nr_gable_cap_terra_6w", "x": 9, "y": 0},
            {"part": "nr_gable_front_terra_6w", "x": 9, "y": 2},
            _wall("timber2f", 9, 5, 6),
            {"part": "tc_win_twin_post_lit_2w", "x": 10, "y": 5},
            {"part": "tc_win_casement_lit_1w", "x": 13, "y": 5},
            _wall("plinth", 9, 7, 6),
            {"part": "c02_sign_bakery_1x1", "x": 9, "y": 7},
            {"part": "cavity_single_1x2", "x": 10, "y": 7},
            {"part": "c02_win_bakery_display_2w", "x": 11, "y": 7},
            {"part": "addon_lantern_lit", "x": 13, "y": 7},
            {"part": "c02_addon_goods_crates_2x1", "x": 13, "y": 8},

            # Elevated Timber-and-Terracotta Skybridge (`x=5..8, y=2..5`, open street `y=6..9`)
            {"part": "c65_skybridge_timber_gallery_4x4", "x": 5, "y": 2},
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 3},
            {"part": "c12_ao_seam_left_1x3", "x": 8, "y": 3},
        ],
        "doorEvents": [_door_double(3, 8), _door_single(10, 7)],
    })

    # =========================================================================
    # 04. Bronze Carillon Civic Bell-Tower (`11x10`, `large`, `town`)
    #     - Left Forward (`baseline y=9`) 5w Soaring Carillon Bell-Tower (`x=0..4, y=0..9`)
    #       crowned with `c65_cupola_carillon_bellcage_3x3` + `c65_clockface_astro_bronze_2x2`
    #     - Right Recessed (`baseline y=8`) 6w Municipal Chime & Edict Hall (`x=5..10, y=2..8`)
    # =========================================================================
    buildings.append({
        "id": "c65_bronze_carillon_belltower",
        "name": "청동 카리용 종루·시립 시보청",
        "enName": "Bronze Carillon Civic Bell-Tower",
        "description": "3종 편성 청동 카리용 종각(`c65_cupola_carillon_bellcage_3x3`)과 황동 천문시계를 갖춘 좌측 5칸 시보 종탑이 전진 배치되고, 우측에 단차 진 시립 공고 회관이 이어지는 시보청.",
        "cat": "town",
        "interior": ["great_hall", "waiting_room"],
        "tags": [*COMMON_TAGS, "카리용", "종탑", "시보청", "청동종루", "공고회관", "carillon", "bell-tower", "chime-tower", "civic-hall"],
        "width": 11,
        "height": 10,
        "stamps": [
            # Right Recessed (`baseline y=8`) 6w Municipal Edict Hall (`x=5..10, y=2..8`)
            *_parapet_deck(5, 2, 6, 2, SLATE_SLABS, west_parapet=False),
            {"part": "c11_roof_skylight_2x1", "x": 6, "y": 3},
            {"part": "c21_roof_flagpole_1x2", "x": 9, "y": 1},
            _wall("stone", 5, 5, 6),
            {"part": "cg_win_civic_council_2w", "x": 6, "y": 5},
            {"part": "cg_win_civic_council_2w", "x": 8, "y": 5},
            _wall("plinth", 5, 7, 6),
            {"part": "c56_addon_civic_notice_kiosk_2x2", "x": 6, "y": 7},
            {"part": "c07_addon_notice_board_2x1", "x": 8, "y": 7},
            {"part": "c30_addon_playground_bench_2x1", "x": 8, "y": 8},
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 5},
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 7},

            # Left Forward (`baseline y=9`) 5w Carillon Bell-Tower (`x=0..4, y=0..9`)
            *_parapet_deck(0, 2, 5, 2, COPPER_SLABS),
            {"part": "c65_cupola_carillon_bellcage_3x3", "x": 1, "y": 0},
            _wall("stone", 0, 5, 5),
            {"part": "c65_clockface_astro_bronze_2x2", "x": 1, "y": 5},
            {"part": "tw_win_arrow_slit_1w", "x": 4, "y": 5},
            _band("stone", 0, 7, 5),
            _wall("plinth", 0, 8, 5),
            {"part": "c07_sign_post_horn_1x1", "x": 0, "y": 8},
            {"part": "cavity_arch_2x2", "x": 1, "y": 8},
            {"part": "addon_lantern_lit", "x": 3, "y": 8},
        ],
        "doorEvents": [_door_arch(1, 8)],
    })

    # =========================================================================
    # 05. Covered Timber Bridge-Shop Gallery (`14x10`, `large`, `town`)
    #     - Left Forward (`baseline y=9`) 5w Oak-Gable Bridgehead Tavern-Shop (`x=0..4, y=1..9`)
    #     - Center Recessed (`baseline y=8`) Solid Ponte-Vecchio Inhabited Bridge-Shop (`x=5..8, y=1..8`):
    #       2F Timber Shop Gallery (`y=1..5`) sitting solidly atop `c65_viaduct_twin_arch_pier_4x3` (`y=6..8`)!
    #     - Right Forward (`baseline y=9`) 5w Timber-Deck Artisan Curio Shop (`x=9..13, y=2..9`)
    # =========================================================================
    buildings.append({
        "id": "c65_covered_bridge_shop_gallery",
        "name": "지붕 덮인 목조 교량 상점 회랑",
        "enName": "Covered Timber Bridge-Shop Gallery",
        "description": "쌍아치 석조 교각 위로 꽃상자 목조 상점 회랑이 물길을 가로질러 세워지고, 양안 교두보에 목조 박공 주점과 장인 잡화점이 1칸 전진 배치된 폰테베키오풍 교량 상점가.",
        "cat": "town",
        "interior": ["shop", "tavern"],
        "tags": [*COMMON_TAGS, "교량상점", "다리위상점", "목조다리", "폰테베키오", "수상회랑", "covered-bridge", "bridge-shop", "ponte-vecchio"],
        "width": 14,
        "height": 10,
        "_open_arch_cols": [5, 6, 7, 8],
        "stamps": [
            # Center Recessed (`baseline y=8`) Ponte-Vecchio Inhabited Bridge-Shop (`x=5..8, y=1..8`)
            *_parapet_deck(5, 1, 4, 2, TIMBER_SLABS, style="terracotta", west_parapet=False, east_parapet=False),
            _wall("clap2f", 5, 4, 4),
            {"part": "tc_win_flowerbox_lit_2w", "x": 6, "y": 4},
            {"part": "c65_viaduct_twin_arch_pier_4x3", "x": 5, "y": 6},
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 4},
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 6},
            {"part": "c12_ao_seam_left_1x3", "x": 8, "y": 4},
            {"part": "c12_ao_seam_left_1x3", "x": 8, "y": 6},

            # Left Forward (`baseline y=9`) 5w Oak-Gable Bridgehead Shop (`x=0..4, y=1..9`)
            {"part": "nr_gable_cap_wood_5w", "x": 0, "y": 1},
            {"part": "nr_gable_front_wood_5w", "x": 0, "y": 3},
            _wall("clap2f", 0, 6, 5),
            {"part": "wt_win_timber_lit_2w", "x": 1, "y": 6},
            {"part": "wt_win_porthole_1w", "x": 3, "y": 6},
            _wall("cobble1f", 0, 8, 5),
            {"part": "c03_sign_mug_1x1", "x": 0, "y": 8},
            {"part": "cavity_double_2x2", "x": 1, "y": 8},
            {"part": "addon_lantern_lit", "x": 3, "y": 8},

            # Right Forward (`baseline y=9`) 5w Timber-Deck Artisan Shop (`x=9..13, y=2..9`)
            *_parapet_deck(9, 2, 5, 2, TIMBER_SLABS, style="terracotta"),
            {"part": "c12_roof_pergola_2x2", "x": 10, "y": 2},
            _wall("clap2f", 9, 5, 5),
            {"part": "wt_win_timber_lit_2w", "x": 10, "y": 5},
            _band("wood", 9, 7, 5),
            _wall("cobble1f", 9, 8, 5),
            {"part": "c45_sign_violin_bow_1x1", "x": 9, "y": 8},
            {"part": "cavity_single_1x2", "x": 10, "y": 8},
            {"part": "c02_win_tailor_display_2w", "x": 11, "y": 8},
            {"part": "addon_lantern_lit", "x": 13, "y": 8},
        ],
        "doorEvents": [_door_double(1, 8), _door_single(10, 8)],
    })

    # =========================================================================
    # 06. Marble Hero's Rotunda Memorial (`12x10`, `large`, `town`)
    #     - Recessed 12w White-Marble Memorial Sanctuary (`x=0..11, y=2..8`, baseline `y=8`)
    #       crowned with `c33_roof_gilded_dome_3x2` + flanking marble gazebos & muse sculptures
    #     - Forward (+1 south to `y=9`) 6w Hero's Wreath-Pediment Portico (`x=3..8, y=4..9`)
    # =========================================================================
    buildings.append({
        "id": "c65_marble_heros_rotunda_memorial",
        "name": "순백 대리석 영웅 추모 로툰다",
        "enName": "Marble Hero's Rotunda Memorial",
        "description": "황금 돔과 쌍둥이 대리석 정자가 솟은 순백 추모 성소 앞으로, 월계관 개선 페디먼트(`c65_crown_triumphal_wreath_4x2`)와 성화 기둥이 호위하는 열주 포티코가 돌출한 영웅 기념관.",
        "cat": "town",
        "interior": ["chapel", "great_hall"],
        "tags": [*COMMON_TAGS, "로툰다", "영웅기념관", "추모신전", "판테온", "대리석성소", "rotunda", "memorial", "heros-memorial", "pantheon"],
        "width": 12,
        "height": 10,
        "stamps": [
            # Recessed 12w Marble Memorial Wings (`x=0..11, y=2..8`, baseline `y=8`)
            *_parapet_deck(0, 2, 12, 2, MARBLE_SLABS),
            {"part": "c58_cupola_marble_gazebo_3x2", "x": 0, "y": 1},
            {"part": "c40_cupola_bronze_bell_4x3", "x": 4, "y": 0},
            {"part": "c58_cupola_marble_gazebo_3x2", "x": 9, "y": 1},
            _wall("marble2f", 0, 5, 12),
            {"part": "rm_win_pediment_day_2w", "x": 0, "y": 5},
            {"part": "rm_win_pediment_day_2w", "x": 10, "y": 5},
            _wall("rustic1f", 0, 7, 12),
            {"part": "c62_addon_sculpture_pedestal_2x2", "x": 0, "y": 7},
            {"part": "c62_addon_sculpture_pedestal_2x2", "x": 10, "y": 7},
            {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 5},
            {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 6},
            {"part": "c40_column_torch_brazier_1x3", "x": 2, "y": 7},
            {"part": "c40_column_torch_brazier_1x3", "x": 9, "y": 7},

            # Forward (+1 south to `y=9`) 6w Hero's Portico (`x=3..8, y=4..9`)
            *_parapet_deck(3, 4, 6, 2, MARBLE_SLABS),
            {"part": "c65_crown_triumphal_wreath_4x2", "x": 4, "y": 5},
            *_marble_eave(3, 7, 6),
            _wall("marble2f", 3, 8, 6),
            {"part": "ge_portico_col_1x2", "x": 3, "y": 8},
            {"part": "ge_portico_col_1x2", "x": 4, "y": 8},
            {"part": "rm_cavity_marble_2x2", "x": 5, "y": 8},
            {"part": "ge_portico_col_1x2", "x": 7, "y": 8},
            {"part": "ge_portico_col_1x2", "x": 8, "y": 8},
        ],
        "doorEvents": [_door_arch(5, 8, cavity="rm_cavity_marble_2x2")],
    })

    # =========================================================================
    # 07. Twin-Arch Aqueduct Valve House (`14x9`, `large`, `town`)
    #     - Left Recessed (`baseline y=7`) 6w Triple-Arch Turquoise Water Aqueduct (`x=0..5, y=5..7`)
    #     - Center Forward (+1 south to `y=8`) 4w Municipal Valve Control Tower (`x=6..9, y=0..8`)
    #     - Right Recessed (`baseline y=7`) 4w Twin-Arch Viaduct Sluice Gallery (`x=10..13, y=2..7`)
    # =========================================================================
    buildings.append({
        "id": "c65_twin_arch_aqueduct_valve_house",
        "name": "쌍아치 수도교·수압 밸브 관리소",
        "enName": "Twin-Arch Aqueduct Valve House",
        "description": "청록빛 상수도가 흐르는 석조 수도교와 우측 쌍아치 수문교(`c65_viaduct_twin_arch_pier_4x3`) 사이에서, 사자 종석과 갑문 바퀴를 갖춘 밸브 관리탑이 전진 돌출한 시립 치수시설.",
        "cat": "town",
        "interior": ["study", "guard_room"],
        "tags": [*COMMON_TAGS, "수도교", "밸브관리소", "양수장", "상수도", "쌍아치교", "aqueduct", "valve-house", "waterworks", "viaduct"],
        "width": 14,
        "height": 9,
        "_open_arch_cols": [0, 1, 2, 3, 4, 5, 10, 11, 12, 13],
        "stamps": [
            # Left Recessed 6w Triple-Arch Aqueduct (`x=0..5, y=5..7`, baseline `y=7`)
            {"part": "c40_aqueduct_arch_pier_2x3", "x": 0, "y": 5},
            {"part": "c40_aqueduct_arch_pier_2x3", "x": 2, "y": 5},
            {"part": "c40_aqueduct_arch_pier_2x3", "x": 4, "y": 5},
            {"part": "c12_ao_seam_left_1x3", "x": 5, "y": 5},

            # Right Recessed 4w Twin-Arch Sluice Viaduct (`x=10..13, y=2..7`, baseline `y=7`)
            *_parapet_deck(10, 2, 4, 2, STONE_SLABS, west_parapet=False),
            {"part": "c32_roof_water_wheel_pump_2x2", "x": 11, "y": 2},
            {"part": "c65_viaduct_twin_arch_pier_4x3", "x": 10, "y": 5},
            {"part": "rd_ao_seam_right_1x2", "x": 10, "y": 5},

            # Center Forward (+1 south to `y=8`) 4w Valve Control Tower (`x=6..9, y=0..8`)
            *_parapet_deck(6, 1, 4, 2, STONE_SLABS),
            {"part": "c13_roof_water_tank_1x2", "x": 6, "y": 0},
            {"part": "c49_roof_lock_wheel_2x2", "x": 7, "y": 0},
            _wall("stone", 6, 4, 4),
            {"part": "c65_addon_lion_keystone_2x2", "x": 7, "y": 4},
            _band("stone", 6, 6, 4),
            _wall("plinth", 6, 7, 4),
            {"part": "c16_sign_gear_1x1", "x": 6, "y": 7},
            {"part": "cavity_arch_2x2", "x": 7, "y": 7},
            {"part": "addon_lantern_lit", "x": 9, "y": 7},
        ],
        "doorEvents": [_door_arch(7, 7)],
    })

    # =========================================================================
    # 08. Brick Market-Square Clock Archway (`14x10`, `large`, `town`)
    #     - Left Recessed (`baseline y=8`) 5w Hanseatic Slate-Bell-Gable Ticket House (`x=0..4, y=0..8`)
    #     - Center Covered Arch (`c40_bridge_covered_span_4x4` at `x=5..8, y=2..5` + civic clock)
    #     - Right Forward (`baseline y=9`) 5w Flemish Brick Astro-Clock & Market Gatehouse (`x=9..13, y=1..9`)
    # =========================================================================
    buildings.append({
        "id": "c65_brick_market_clock_archway",
        "name": "적벽돌 장터광장 시계 대아치문",
        "enName": "Brick Market-Square Clock Archway",
        "description": "청석 종형 박공 매표관과 황동 천문시계를 단 적벽돌 장터 관리동 사이를 지붕 덮인 시계 아치 회랑이 연결해 상업 광장 입구를 여는 시장 대아치문.",
        "cat": "town",
        "interior": ["shop", "waiting_room"],
        "tags": [*COMMON_TAGS, "장터아치문", "시장시계문", "적벽돌문", "매표소", "상업광장", "market-arch", "clock-archway", "brick-gate"],
        "width": 14,
        "height": 10,
        "_open_arch_cols": [5, 6, 7, 8],
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 4, "y": 4},
            {"part": "bg_wall_slate1f_mA", "x": 9, "y": 4},

            # Left Recessed (`baseline y=8`) 5w Bell-Gable Ticket Wing (`x=0..4, y=0..8`)
            {"part": "c52_bell_slate_gable_5x3", "x": 0, "y": 0},
            _wall("brick2f", 0, 3, 5),
            {"part": "bg_win_arch_lit_2w", "x": 1, "y": 3},
            {"part": "bg_win_merchant_1w", "x": 3, "y": 3},
            _wall("brick2f", 0, 5, 5),
            {"part": "c52_sign_hanse_crest_2x1", "x": 1, "y": 5},
            _wall("slate1f", 0, 7, 5),
            {"part": "c62_win_ticket_booth_2w", "x": 1, "y": 7},
            {"part": "addon_lantern_lit", "x": 0, "y": 7},
            {"part": "c14_addon_flower_stall_2x1", "x": 3, "y": 8},

            # Right Forward (`baseline y=9`) 5w Flemish Brick Astro-Clock Gatehouse (`x=9..13, y=1..9`)
            *_parapet_deck(9, 1, 5, 2, FLEMISH_SLABS, style="brick"),
            {"part": "c11_roof_chimney_flat_1x2", "x": 12, "y": 0},
            _wall("brick2f", 9, 4, 5),
            {"part": "c65_clockface_astro_bronze_2x2", "x": 10, "y": 4},
            {"part": "bg_win_merchant_1w", "x": 12, "y": 4},
            _band("brick", 9, 6, 5),
            _wall("slate1f", 9, 7, 5),
            _wall("plinth", 9, 8, 5),
            {"part": "c14_addon_striped_awning_3x1", "x": 10, "y": 7},
            {"part": "c07_sign_bank_coins_1x1", "x": 9, "y": 8},
            {"part": "cavity_double_2x2", "x": 10, "y": 8},
            {"part": "addon_lantern_lit", "x": 12, "y": 8},

            # Center Covered Clock Archway (`x=5..8, y=1..5`, open street `y=6..9`)
            {"part": "c40_bridge_covered_span_4x4", "x": 5, "y": 2},
            {"part": "c19_roof_civic_clock_2x2", "x": 6, "y": 1},
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 3},
            {"part": "c12_ao_seam_left_1x3", "x": 8, "y": 3},
        ],
        "doorEvents": [_door_double(10, 8)],
    })

    # =========================================================================
    # 09. Harbour Sea-Gate & Chain Tower (`14x10`, `large`, `harbour`)
    #     - Left Forward (`baseline y=9`) 5w Fresnel Beacon & Boom-Chain Bastion (`x=0..4, y=0..9`)
    #     - Center Recessed (`baseline y=7`, -2 north!) 4w Twin Sea-Arch Viaduct (`x=5..8, y=2..7`)
    #     - Right Middle-Stepped (`baseline y=8`, -1 north) 5w Fog-Bell Harbour Guardhouse (`x=9..13, y=0..8`)
    # =========================================================================
    buildings.append({
        "id": "c65_harbour_seagate_chain_tower",
        "name": "외항 봉쇄 사슬탑·해문 수비청",
        "enName": "Harbour Sea-Gate & Chain Tower",
        "description": "해양 프레넬 등대·수기 신호마스트·봉쇄 사슬 권양기를 갖춘 좌측 화강암 보루와 무종 수비탑 사이로, 사자 종석이 박힌 쌍아치 해문이 내항 수로를 지키는 항만 성문.",
        "cat": "harbour",
        "interior": ["guard_room", "barracks"],
        "tags": [*COMMON_TAGS, "해문", "사슬탑", "항구봉쇄탑", "해상관문", "신호탑", "sea-gate", "chain-tower", "harbour-gate", "maritime-fort"],
        "width": 14,
        "height": 10,
        "_open_arch_cols": [5, 6, 7, 8],
        "stamps": [
            # Center Recessed (`baseline y=7`) 4w Twin Sea-Arch Gate (`x=5..8, y=2..7`)
            *_parapet_deck(5, 2, 4, 2, FORT_SLABS, west_parapet=False, east_parapet=False),
            {"part": "c65_viaduct_twin_arch_pier_4x3", "x": 5, "y": 5},
            {"part": "c65_addon_lion_keystone_2x2", "x": 6, "y": 4},
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 5},
            {"part": "c12_ao_seam_left_1x3", "x": 8, "y": 5},

            # Right Middle-Stepped (`baseline y=8`) 5w Fog-Bell Guard Tower (`x=9..13, y=0..8`)
            *_parapet_deck(9, 1, 5, 2, FORT_SLABS),
            {"part": "c35_cupola_fog_bell_2x2", "x": 10, "y": 1},
            {"part": "c21_roof_flagpole_1x2", "x": 13, "y": 0},
            _wall("granite", 9, 4, 5),
            {"part": "cf_win_granite_2w", "x": 10, "y": 4},
            _band("stone", 9, 6, 5),
            _wall("basalt_p", 9, 7, 5),
            {"part": "c18_sign_helm_1x1", "x": 9, "y": 7},
            {"part": "cavity_arch_2x2", "x": 10, "y": 7},
            {"part": "tw_win_arrow_slit_1w", "x": 12, "y": 7},
            {"part": "c09_banner_shield_1x2", "x": 13, "y": 7},

            # Left Forward (`baseline y=9`) 5w Beacon & Chain-Winch Bastion (`x=0..4, y=1..9`)
            *_parapet_deck(0, 2, 5, 2, FORT_SLABS),
            {"part": "c48_cupola_marine_beacon_2x2", "x": 0, "y": 1},
            {"part": "c48_roof_semaphore_mast_2x2", "x": 3, "y": 1},
            _wall("granite", 0, 5, 5),
            {"part": "tw_win_arrow_slit_1w", "x": 1, "y": 5},
            {"part": "tw_win_arrow_slit_1w", "x": 3, "y": 5},
            _band("stone", 0, 7, 5),
            _wall("basalt_p", 0, 8, 5),
            {"part": "c06_sign_anchor_1x1", "x": 0, "y": 8},
            {"part": "c40_harbour_chain_capstan_2x2", "x": 1, "y": 8},
            {"part": "c18_addon_buoy_ropes_1x2", "x": 4, "y": 8},
        ],
        "doorEvents": [_door_arch(10, 7)],
    })

    # =========================================================================
    # 10. Royal Avenue Obelisk Gate Lodge (`14x10`, `large`, `castle`)
    #     - Left (`x=0..3`) & Right (`x=10..13`) Recessed (`baseline y=8`) 4w Obelisk Pylon Wings
    #     - Center Forward (+1 south to `y=9`) 6w Wreath-Pediment & Lion-Keystone Gate Lodge (`x=4..9, y=0..9`)
    # =========================================================================
    buildings.append({
        "id": "c65_royal_obelisk_gate_lodge",
        "name": "왕실 대로 오벨리스크 의장 문루",
        "enName": "Royal Avenue Obelisk Gate Lodge",
        "description": "쌍둥이 오벨리스크가 솟은 좌우 대리석 파일론 익랑 중앙으로, 황금 돔·월계관 페디먼트·성화 기둥을 거느린 왕도 의장 문루가 1칸 전진 돌출한 궁성 대로 관문.",
        "cat": "castle",
        "interior": ["guard_room", "waiting_room"],
        "tags": [*COMMON_TAGS, "오벨리스크", "왕실문루", "의장초소", "대로관문", "궁성입구", "obelisk", "gate-lodge", "royal-avenue", "ceremonial-lodge"],
        "width": 14,
        "height": 10,
        "stamps": [
            # Recessed Left (`x=0..3`) & Right (`x=10..13`) 4w Obelisk Pylon Wings (`y=2..8`, baseline `y=8`)
            *_parapet_deck(0, 2, 4, 2, MARBLE_SLABS),
            {"part": "c57_addon_leyline_obelisk_2x2", "x": 1, "y": 1},
            _wall("marble2f", 0, 5, 4),
            {"part": "rm_win_pediment_day_2w", "x": 1, "y": 5},
            _wall("rustic1f", 0, 7, 4),
            {"part": "c20_banner_royal_1x2", "x": 0, "y": 7},
            {"part": "c58_addon_twin_marble_urns_2x1", "x": 1, "y": 8},

            *_parapet_deck(10, 2, 4, 2, MARBLE_SLABS),
            {"part": "c57_addon_leyline_obelisk_2x2", "x": 11, "y": 1},
            _wall("marble2f", 10, 5, 4),
            {"part": "rm_win_pediment_day_2w", "x": 11, "y": 5},
            _wall("rustic1f", 10, 7, 4),
            {"part": "c58_addon_twin_marble_urns_2x1", "x": 11, "y": 8},
            {"part": "c20_banner_royal_1x2", "x": 13, "y": 7},

            {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 5},
            {"part": "rd_ao_seam_right_1x2", "x": 10, "y": 6},
            {"part": "c40_column_torch_brazier_1x3", "x": 3, "y": 7},
            {"part": "c40_column_torch_brazier_1x3", "x": 10, "y": 7},

            # Center Forward (+1 south to `y=9`) 6w Royal Gate Lodge (`x=4..9, y=1..9`)
            *_parapet_deck(4, 2, 6, 2, MARBLE_SLABS),
            {"part": "c50_crown_copper_clerestory_4x2", "x": 5, "y": 1},
            {"part": "c65_crown_triumphal_wreath_4x2", "x": 5, "y": 3},
            _wall("marble2f", 4, 5, 6),
            {"part": "c65_addon_lion_keystone_2x2", "x": 6, "y": 5},
            {"part": "addon_lantern_lit", "x": 4, "y": 5},
            {"part": "addon_lantern_lit", "x": 9, "y": 5},
            _band("marble", 4, 7, 6),
            _wall("rustic1f", 4, 8, 6),
            {"part": "ge_portico_col_1x2", "x": 4, "y": 8},
            {"part": "ge_portico_col_1x2", "x": 5, "y": 8},
            {"part": "rm_cavity_marble_2x2", "x": 6, "y": 8},
            {"part": "ge_portico_col_1x2", "x": 8, "y": 8},
            {"part": "ge_portico_col_1x2", "x": 9, "y": 8},
        ],
        "doorEvents": [_door_arch(6, 8, cavity="rm_cavity_marble_2x2")],
    })

    # =========================================================================
    # 11. Canal Water-Arch Customs Bridge (`13x9`, `large`, `harbour`)
    #     - Left Forward (`baseline y=8`) 5w Altana-Crowned Venetian Customs House (`x=0..4, y=0..8`)
    #     - Center Recessed (`baseline y=7`) 4w Twin Portcullis Water-Arch Bridge (`x=5..8, y=2..7`)
    #     - Right Forward (`baseline y=8`) 4w Stepped-Brick Quay Weigh-House (`x=9..12, y=1..8`)
    # =========================================================================
    buildings.append({
        "id": "c65_canal_water_arch_customs_bridge",
        "name": "베네치아풍 수문 다리 수상세관",
        "enName": "Canal Water-Arch Customs Bridge",
        "description": "옥상 알타나 전망대를 인 적벽돌 수상세관과 계단식 박공 계량소 사이로, 쌍둥이 수문 창살 아치를 갖춘 운하 교량 갤러리가 물길을 제어하는 수상 세관 다리.",
        "cat": "harbour",
        "interior": ["waiting_room", "shop"],
        "tags": [*COMMON_TAGS, "수상세관", "운하다리", "수문다리", "베네치아다리", "통관교", "canal-bridge", "customs-bridge", "water-arch"],
        "width": 13,
        "height": 9,
        "_open_arch_cols": [5, 6, 7, 8],
        "stamps": [
            # Center Recessed (`baseline y=7`) 4w Canal Water-Arch Gallery (`x=5..8, y=2..7`)
            *_parapet_deck(5, 2, 4, 2, FLEMISH_SLABS, style="brick", west_parapet=False, east_parapet=False),
            {"part": "c23_roof_gondola_hoist_2x1", "x": 6, "y": 3},
            _wall("brick2f", 5, 5, 4),
            {"part": "c23_win_canal_balcony_2w", "x": 6, "y": 4},
            {"part": "c49_canal_portcullis_arch_2x2", "x": 5, "y": 6},
            {"part": "c49_canal_portcullis_arch_2x2", "x": 7, "y": 6},
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 5},
            {"part": "c12_ao_seam_left_1x3", "x": 8, "y": 5},

            # Left Forward (`baseline y=8`) 5w Venetian Customs House (`x=0..4, y=0..8`)
            *_parapet_deck(0, 1, 5, 2, FLEMISH_SLABS, style="brick"),
            {"part": "c49_roof_altana_terrace_3x2", "x": 1, "y": 0},
            _wall("brick2f", 0, 4, 5),
            {"part": "c49_win_venetian_trefoil_loggia_2w", "x": 1, "y": 4},
            _band("marble", 0, 6, 5),
            _wall("plinth", 0, 7, 5),
            {"part": "c23_sign_toll_scale_1x1", "x": 0, "y": 7},
            {"part": "cavity_arch_2x2", "x": 1, "y": 7},
            {"part": "addon_lantern_lit", "x": 3, "y": 7},

            # Right Forward (`baseline y=8`) 4w Stepped-Brick Quay Weigh-House (`x=9..12, y=1..8`)
            {"part": "bg_stepped_gable_4w", "x": 9, "y": 1},
            _wall("brick2f", 9, 4, 4),
            {"part": "bg_win_arch_lit_2w", "x": 10, "y": 4},
            _band("brick", 9, 6, 4),
            _wall("slate1f", 9, 7, 4),
            {"part": "c23_sign_ferry_boat_1x1", "x": 9, "y": 7},
            {"part": "bg_win_merchant_1w", "x": 10, "y": 7},
            {"part": "c23_addon_mooring_posts_2x1", "x": 11, "y": 8},
        ],
        "doorEvents": [_door_arch(1, 7)],
    })

    # =========================================================================
    # 12. Twin-Tower Guild Quarter Arch (`14x10`, `large`, `town`)
    #     - Left Forward (`baseline y=9`) 5w Slate-Gable Guildmaster Tower (`x=0..4, y=0..9`)
    #     - Center Covered Arch (`c40_bridge_covered_span_4x4` at `x=5..8, y=2..5` + crossed-swords crest!)
    #     - Right Recessed (`baseline y=8`) 5w Slate-Parapet Pigeon-Post Guild Registry (`x=9..13, y=1..8`)
    # =========================================================================
    buildings.append({
        "id": "c65_twin_tower_guild_quarter_arch",
        "name": "쌍탑 장인길드 지구 대관문",
        "enName": "Twin-Tower Guild Quarter Arch",
        "description": "청석 박공 길드장 탑과 전서구 둥지가 있는 길드 등기소 탑 사이를 쌍검 문장(`c62_crown_crossed_swords_crest_4x2`)이 얹힌 공중회랑 아치가 잇는 길드 지구 정문.",
        "cat": "town",
        "interior": ["great_hall", "shop"],
        "tags": [*COMMON_TAGS, "길드지구문", "쌍탑아치", "길드관문", "공중회랑", "장인거리", "guild-arch", "twin-tower-gate", "guild-quarter"],
        "width": 14,
        "height": 10,
        "_open_arch_cols": [5, 6, 7, 8],
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 4, "y": 5},
            {"part": "bg_wall_slate1f_mA", "x": 9, "y": 4},

            # Left Forward (`baseline y=9`) 5w Slate-Gable Guild Tower (`x=0..4, y=0..9`)
            {"part": "nr_gable_cap_slate_5w", "x": 0, "y": 0},
            {"part": "nr_gable_front_slate_5w", "x": 0, "y": 2},
            _wall("brick2f", 0, 5, 5),
            {"part": "bg_win_balcony_2w", "x": 1, "y": 5},
            {"part": "bg_win_merchant_1w", "x": 3, "y": 5},
            _band("brick", 0, 7, 5),
            _wall("plinth", 0, 8, 5),
            {"part": "c07_sign_guild_crest_1x1", "x": 0, "y": 8},
            {"part": "cavity_double_2x2", "x": 1, "y": 8},
            {"part": "c27_banner_crimson_gold_1x2", "x": 3, "y": 8},

            # Right Recessed (`baseline y=8`) 5w Slate-Parapet Guild Registry (`x=9..13, y=1..8`)
            *_parapet_deck(9, 1, 5, 2, SLATE_SLABS),
            {"part": "c28_roof_pigeon_coop_2x2", "x": 11, "y": 1},
            *_slate_eave(9, 4, 5),
            _wall("brick2f", 9, 5, 5),
            {"part": "bg_win_arch_lit_2w", "x": 10, "y": 5},
            _wall("slate1f", 9, 7, 5),
            {"part": "c28_sign_crown_ledger_1x1", "x": 9, "y": 7},
            {"part": "cavity_single_1x2", "x": 10, "y": 7},
            {"part": "c28_addon_bounty_wall_2x1", "x": 11, "y": 7},
            {"part": "addon_lantern_lit", "x": 13, "y": 7},

            # Center Guild Crest Covered Arch (`x=5..8, y=1..5`, open street `y=6..9`)
            {"part": "c40_bridge_covered_span_4x4", "x": 5, "y": 2},
            {"part": "c62_crown_crossed_swords_crest_4x2", "x": 5, "y": 1},
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 3},
            {"part": "c12_ao_seam_left_1x3", "x": 8, "y": 3},
        ],
        "doorEvents": [_door_double(1, 8), _door_single(10, 7)],
    })

    # =========================================================================
    # 13. Covered Stone Viaduct Tollhouse (`14x9`, `large`, `town`)
    #     - Left Forward (`baseline y=8`) 6w Grand Slate-Gable Stone Toll-Keep (`x=0..5, y=0..8`)
    #     - Right Recessed (`baseline y=7`) 8w Covered 4-Arch Stone Viaduct (`x=6..13, y=2..7`)
    #       built from TWO `c65_viaduct_twin_arch_pier_4x3` spans!
    # =========================================================================
    buildings.append({
        "id": "c65_covered_stone_viaduct_tollhouse",
        "name": "석조 고가교·통행세 징수 문루",
        "enName": "Covered Stone Viaduct Tollhouse",
        "description": "사자 종석이 새겨진 6칸 청석 대박공 통행세 징수 문루 옆으로, 4연속 아치 교각 위에 천창 석조 회랑을 얹은 고가 다리(`c65_viaduct_twin_arch_pier_4x3`)가 뻗어 나가는 관문 교량.",
        "cat": "town",
        "interior": ["guard_room", "waiting_room"],
        "tags": [*COMMON_TAGS, "고가교", "통행세초소", "징수문루", "석조다리", "사자종석", "viaduct", "tollhouse", "stone-bridge", "toll-gate"],
        "width": 14,
        "height": 9,
        "_open_arch_cols": [6, 7, 8, 9, 10, 11, 12, 13],
        "stamps": [
            # Right Recessed (`baseline y=7`) 8w Covered Quad-Arch Viaduct (`x=6..13, y=2..7`)
            *_parapet_deck(6, 2, 8, 2, STONE_SLABS, west_parapet=False),
            {"part": "c11_roof_skylight_2x1", "x": 7, "y": 3},
            {"part": "c11_roof_skylight_2x1", "x": 11, "y": 3},
            {"part": "c65_viaduct_twin_arch_pier_4x3", "x": 6, "y": 5},
            {"part": "c65_viaduct_twin_arch_pier_4x3", "x": 10, "y": 5},
            {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 5},

            # Left Forward (`baseline y=8`) 6w Grand Slate-Gable Toll-Keep (`x=0..5, y=0..8`)
            {"part": "c03_gable_slate_grand_6x4", "x": 0, "y": 0},
            _wall("stone", 0, 4, 6),
            {"part": "c65_addon_lion_keystone_2x2", "x": 2, "y": 4},
            {"part": "tw_win_arrow_slit_1w", "x": 0, "y": 4},
            {"part": "tw_win_arrow_slit_1w", "x": 5, "y": 4},
            _band("stone", 0, 6, 6),
            _wall("plinth", 0, 7, 6),
            {"part": "c23_sign_toll_scale_1x1", "x": 1, "y": 7},
            {"part": "cavity_arch_2x2", "x": 2, "y": 7},
            {"part": "addon_lantern_lit", "x": 4, "y": 7},
        ],
        "doorEvents": [_door_arch(2, 7)],
    })

    # =========================================================================
    # 14. Botanical Skybridge Conservatory Pair (`13x10`, `large`, `town`)
    #     - Left Forward (`baseline y=9`) 4w Glass-Roofed Botanical Conservatory (`x=0..3, y=2..9`)
    #     - Center Vine-Crowned Timber Skybridge (`c65_skybridge_timber_gallery_4x4` at `x=4..7, y=2..5`)
    #     - Right Recessed (`baseline y=8`) 5w Marble & Skylight Herbarium Pavilion (`x=8..12, y=1..8`)
    # =========================================================================
    buildings.append({
        "id": "c65_botanical_skybridge_conservatory",
        "name": "유리온실 공중정원 트윈 파빌리온",
        "enName": "Botanical Skybridge Conservatory Pair",
        "description": "유리 지붕 식물원 파빌리온과 순백 대리석 표본관 사이를 덩굴 아치와 꽃상자 목조 구름다리(`c65_skybridge_timber_gallery_4x4`)가 연결해 산책로 위로 공중정원을 이루는 온실 관문.",
        "cat": "town",
        "interior": ["study", "waiting_room"],
        "tags": [*COMMON_TAGS, "유리온실", "공중정원", "식물원다리", "보타니컬", "온실파빌리온", "conservatory", "botanical-skybridge", "greenhouse"],
        "width": 13,
        "height": 10,
        "_open_arch_cols": [4, 5, 6, 7],
        "stamps": [
            {"part": "rm_wall_marble2f_mA", "x": 3, "y": 5},
            {"part": "rm_wall_marble2f_mA", "x": 8, "y": 4},

            # Left Forward (`baseline y=9`) 4w Glass Conservatory Pavilion (`x=0..3, y=2..9`)
            {"part": "c05_greenhouse_roof_l", "x": 0, "y": 2},
            {"part": "c05_greenhouse_roof_r", "x": 2, "y": 2},
            _wall("marble2f", 0, 5, 4),
            {"part": "c05_greenhouse_wall_2w", "x": 0, "y": 5},
            {"part": "c05_greenhouse_wall_2w", "x": 2, "y": 5},
            _band("marble", 0, 7, 4),
            _wall("rustic1f", 0, 8, 4),
            {"part": "c14_sign_florist_1x1", "x": 0, "y": 8},
            {"part": "cavity_double_2x2", "x": 1, "y": 8},
            {"part": "tc2_vine_climb_1x2", "x": 3, "y": 8},

            # Right Recessed (`baseline y=8`) 5w Marble Herbarium Pavilion (`x=8..12, y=1..8`)
            *_parapet_deck(8, 1, 5, 2, MARBLE_SLABS),
            {"part": "c14_roof_green_skylight_2x2", "x": 9, "y": 1},
            {"part": "c13_roof_potted_herbs_2x1", "x": 11, "y": 2},
            _wall("marble2f", 8, 4, 5),
            {"part": "ci_win_green_flowerbox_2w", "x": 9, "y": 4},
            _band("marble", 8, 6, 5),
            _wall("rustic1f", 8, 7, 5),
            {"part": "tc2_vine_climb_1x2", "x": 8, "y": 7},
            {"part": "cavity_single_1x2", "x": 9, "y": 7},
            {"part": "ci_win_green_shutter_2w", "x": 10, "y": 7},
            {"part": "c05_addon_herb_planters_2x1", "x": 11, "y": 8},

            # Center Timber-and-Flowerbox Skybridge (`x=4..7, y=2..5`, open garden path `y=6..9`)
            {"part": "c65_skybridge_timber_gallery_4x4", "x": 4, "y": 2},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 3},
            {"part": "c12_ao_seam_left_1x3", "x": 7, "y": 3},
        ],
        "doorEvents": [_door_double(1, 8), _door_single(9, 7)],
    })

    # =========================================================================
    # 15. Fortified River-Bridge Watchgate (`15x10`, `large`, `castle`)
    #     - Left Forward (`baseline y=9`) 5w Basalt Bartizan & Signal-Beacon Bastion (`x=0..4, y=1..9`)
    #     - Center Recessed (`baseline y=7`, -2 north!) 4w Basalt Battlement Bridge over Twin River Arches (`x=5..8, y=2..7`)
    #     - Right Middle-Stepped (`baseline y=8`, -1 north) 6w Ballista & Portcullis Garrison (`x=9..14, y=1..8`)
    # =========================================================================
    buildings.append({
        "id": "c65_fortified_river_bridge_watchgate",
        "name": "요새화 강다리 보루·수문 감시탑",
        "enName": "Fortified River-Bridge Watchgate",
        "description": "돌출 망루와 봉화대를 갖춘 좌측 현무암 교두보 보루와 우측 발리스타 수비동 사이로, 살인구멍 난간과 쌍아치 교각이 강줄기를 통제하는 요새화 도하 관문.",
        "cat": "castle",
        "interior": ["guard_room", "barracks"],
        "tags": [*COMMON_TAGS, "요새다리", "강다리보루", "도하관문", "현무암성문", "수문감시탑", "fortified-bridge", "watchgate", "river-fort"],
        "width": 15,
        "height": 10,
        "_open_arch_cols": [5, 6, 7, 8],
        "stamps": [
            # Center Recessed (`baseline y=7`) 4w Fortified River-Arch Span (`x=5..8, y=2..7`)
            *_parapet_deck(5, 2, 4, 2, BASALT_SLABS, west_parapet=False, east_parapet=False),
            {"part": "c59_frieze_murderhole_2x1", "x": 6, "y": 4},
            {"part": "c65_viaduct_twin_arch_pier_4x3", "x": 5, "y": 5},
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 5},
            {"part": "c12_ao_seam_left_1x3", "x": 8, "y": 5},

            # Right Middle-Stepped (`baseline y=8`) 6w Garrison Gatehouse (`x=9..14, y=1..8`)
            *_parapet_deck(9, 1, 6, 2, BASALT_SLABS),
            {"part": "c21_roof_ballista_2x2", "x": 10, "y": 1},
            {"part": "c21_roof_flagpole_1x2", "x": 13, "y": 0},
            _wall("basalt", 9, 4, 6),
            {"part": "cf_win_basalt_2w", "x": 11, "y": 4},
            _band("stone", 9, 6, 6),
            _wall("basalt_p", 9, 7, 6),
            {"part": "c09_addon_portcullis_arch_2x2", "x": 10, "y": 7},
            {"part": "cavity_single_1x2", "x": 13, "y": 7},
            {"part": "c09_banner_shield_1x2", "x": 14, "y": 7},

            # Left Forward (`baseline y=9`) 5w Basalt Watch-Bastion (`x=0..4, y=1..9`)
            *_parapet_deck(0, 1, 5, 2, BASALT_SLABS),
            {"part": "c59_roof_sentry_bartizan_2x2", "x": 0, "y": 1},
            {"part": "c34_roof_signal_beacon_2x2", "x": 2, "y": 1},
            _wall("basalt", 0, 4, 5),
            {"part": "c34_win_bastion_slits_2w" if False else "cf_win_basalt_2w", "x": 1, "y": 4},
            _wall("basalt", 0, 6, 5),
            {"part": "c59_frieze_murderhole_2x1", "x": 1, "y": 6},
            _wall("basalt_p", 0, 8, 5),
            {"part": "c09_sign_guard_crest_1x1", "x": 1, "y": 8},
            {"part": "cavity_arch_2x2", "x": 2, "y": 8},
            {"part": "addon_lantern_lit", "x": 4, "y": 8},
        ],
        "doorEvents": [_door_arch(2, 8), _door_single(13, 7)],
    })

    # =========================================================================
    # 16. Memorial Library Triumphal Arch (`14x10`, `large`, `town`)
    #     - Recessed Central 6w Astrolabe-Domed Scholar's Triumphal Arch (`x=4..9, y=0..8`, baseline `y=8`)
    #     - Flanking +1-Forward 4w Stained-Glass Archive Wings (`x=0..3` & `x=10..13`, `y=2..9`, baseline `y=9`)
    # =========================================================================
    buildings.append({
        "id": "c65_memorial_library_triumphal_arch",
        "name": "기념 도서관·현자 개선 아치관",
        "enName": "Memorial Library Triumphal Arch",
        "description": "황동 혼천의 돔(`c57_dome_brass_astrolabe_4x3`)을 이고 선 현자의 백석 개선 아치문 양옆으로, 별자리 스테인드글라스와 천체의를 갖춘 도서 서고 익랑이 전진 배치된 학술 기념관문.",
        "cat": "town",
        "interior": ["study", "great_hall"],
        "tags": [*COMMON_TAGS, "기념도서관", "현자의문", "학술개선문", "아카데미정문", "서고아치", "library-arch", "scholars-arch", "academy-gate"],
        "width": 14,
        "height": 10,
        "_open_arch_cols": [5, 6, 7, 8],
        "stamps": [
            # Recessed Central 6w Astrolabe-Domed Triumphal Arch (`x=4..9, y=0..8`, baseline `y=8`)
            *_parapet_deck(4, 2, 6, 2, MARBLE_SLABS),
            {"part": "c57_dome_brass_astrolabe_4x3", "x": 5, "y": 0},
            {"part": "ge_wall_stone_mA", "x": 4, "y": 5},
            {"part": "ge_wall_stone_mB", "x": 9, "y": 5},
            {"part": "ge_wall_plinth_m", "x": 4, "y": 7},
            {"part": "ge_wall_plinth_m", "x": 9, "y": 7},
            {"part": "c62_banner_golden_harp_1x2", "x": 4, "y": 5},
            {"part": "c62_banner_golden_harp_1x2", "x": 9, "y": 5},
            {"part": "c40_triumphal_arch_vault_4x4", "x": 5, "y": 5},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 5},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 7},
            {"part": "c12_ao_seam_left_1x3", "x": 9, "y": 5},
            {"part": "c12_ao_seam_left_1x3", "x": 9, "y": 6},

            # Left +1-Forward 4w West Archive Wing (`x=0..3, y=2..9`, baseline `y=9`)
            *_parapet_deck(0, 2, 4, 2, SLATE_SLABS),
            {"part": "c17_roof_brass_telescope_2x2", "x": 1, "y": 1},
            _wall("marble2f", 0, 5, 4),
            {"part": "c36_win_starchart_stained_2w", "x": 1, "y": 5},
            _band("marble", 0, 7, 4),
            _wall("rustic1f", 0, 8, 4),
            {"part": "c57_sign_floating_grimoire_1x2", "x": 0, "y": 8},
            {"part": "rm_win_pediment_day_2w", "x": 1, "y": 8},

            # Right +1-Forward 4w East Reading Room Wing (`x=10..13, y=2..9`, baseline `y=9`)
            *_parapet_deck(10, 2, 4, 2, SLATE_SLABS),
            {"part": "c17_roof_orrery_globe_2x2", "x": 11, "y": 1},
            _wall("marble2f", 10, 5, 4),
            {"part": "c36_win_starchart_stained_2w", "x": 11, "y": 5},
            _band("marble", 10, 7, 4),
            _wall("rustic1f", 10, 8, 4),
            {"part": "c17_sign_owl_book_1x1", "x": 10, "y": 8},
            {"part": "cavity_double_2x2", "x": 11, "y": 8},
            {"part": "addon_lantern_lit", "x": 13, "y": 8},
        ],
        "doorEvents": [_door_double(11, 8)],
    })

    # =========================================================================
    # 17. Sunlit Mediterranean Coastal Archway (`13x10`, `large`, `harbour`)
    #     - Left Forward (`baseline y=9`) 5w Terracotta-Domed Sundial & Stucco Bell-Gate (`x=0..4, y=0..9`)
    #     - Center Terracotta Covered Bridge (`c65_skybridge_timber_gallery_4x4` at `x=5..8, y=2..5`)
    #     - Right Recessed (`baseline y=8`) 4w Whitewash Pergola & Blue-Shutter Cliff Loggia (`x=9..12, y=2..8`)
    # =========================================================================
    buildings.append({
        "id": "c65_mediterranean_coastal_archway",
        "name": "지중해풍 백회 해안 종루 아치문",
        "enName": "Sunlit Mediterranean Coastal Archway",
        "description": "테라코타 돔과 해시계·마졸리카 타일 띠로 장식된 눈부신 백회 해안 탑과 푸른 덧창 로지아 별채 사이를 테라코타 지붕 구름다리가 잇는 남국 해안 관문.",
        "cat": "harbour",
        "interior": ["tavern", "waiting_room"],
        "tags": [*COMMON_TAGS, "지중해아치문", "해안관문", "백회종루", "테라코타돔", "해시계탑", "mediterranean-arch", "coastal-gate", "stucco-archway"],
        "width": 13,
        "height": 10,
        "_open_arch_cols": [5, 6, 7, 8],
        "stamps": [
            {"part": "c26_wall_stucco_m", "x": 4, "y": 5},
            {"part": "c26_wall_stucco_m", "x": 9, "y": 5},

            # Left Forward (`baseline y=9`) 5w Terracotta-Domed Stucco Tower (`x=0..4, y=1..9`)
            *_parapet_deck(0, 2, 5, 2, WHITEWASH_SLABS, style="terracotta"),
            {"part": "c26_roof_terracotta_dome_3x2", "x": 1, "y": 1},
            _wall("stucco", 0, 5, 5),
            {"part": "c53_sign_coastal_sundial_2x2", "x": 1, "y": 5},
            _band("marble", 0, 7, 5),
            {"part": "c53_addon_majolica_frieze_3x1", "x": 1, "y": 7},
            _wall("stucco", 0, 8, 5),
            {"part": "c26_sign_olive_wine_1x1", "x": 0, "y": 8},
            {"part": "cavity_arch_2x2", "x": 2, "y": 8},
            {"part": "addon_lantern_lit", "x": 4, "y": 8},
            {"part": "c26_addon_amphora_citrus_2x1", "x": 0, "y": 9},

            # Right Recessed (`baseline y=8`) 4w Whitewash Cliff Loggia (`x=9..12, y=2..8`)
            *_parapet_deck(9, 2, 4, 2, WHITEWASH_SLABS, style="terracotta"),
            {"part": "c53_addon_terracotta_pergola_3x1", "x": 9, "y": 2},
            _wall("stucco", 9, 5, 4),
            {"part": "c26_win_blue_shutter_2w", "x": 10, "y": 5},
            _wall("stucco", 9, 7, 4),
            {"part": "c26_loggia_arch_2x2", "x": 10, "y": 7},

            # Center Terracotta Covered Arch (`x=5..8, y=2..5`, open coastal road `y=6..9`)
            {"part": "c65_skybridge_timber_gallery_4x4", "x": 5, "y": 2},
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 3},
            {"part": "c12_ao_seam_left_1x3", "x": 8, "y": 3},
        ],
        "doorEvents": [_door_arch(2, 8)],
    })

    # =========================================================================
    # 18. Mountain-Pass Stone Gate & Bell (`13x10`, `large`, `castle`)
    #     - Left Forward (`baseline y=9`) 5w Alpine Stone & Carillon Warning-Bell Tower (`x=0..4, y=0..9`)
    #     - Center Recessed (`baseline y=8`) 4w Lion-Keystone Twin-Arch Pass Viaduct (`x=5..8, y=2..8`)
    #     - Right Forward (`baseline y=9`) 4w Timber-Gable Hearth Guard-Rest Lodge (`x=9..12, y=0..9`)
    # =========================================================================
    buildings.append({
        "id": "c65_mountain_pass_stone_gate_bell",
        "name": "산악 관문 석조 성문·경보 종루",
        "enName": "Mountain-Pass Stone Gate & Bell",
        "description": "청동 경보 카리용 종루(`c65_cupola_carillon_bellcage_3x3`)가 솟은 좌측 산악 감시탑과 벽난로 굴뚝을 갖춘 우측 통나무 쉼터 사이로, 사자 종석 쌍아치 관문이 고갯길을 지키는 요충지 성문.",
        "cat": "castle",
        "interior": ["guard_room", "tavern"],
        "tags": [*COMMON_TAGS, "산악관문", "고갯길성문", "경보종루", "국경검문소", "산채문", "mountain-pass", "pass-gate", "alpine-gate"],
        "width": 13,
        "height": 10,
        "_open_arch_cols": [5, 6, 7, 8],
        "stamps": [
            # Center Recessed (`baseline y=8`) 4w Mountain-Pass Arch (`x=5..8, y=2..8`)
            *_parapet_deck(5, 2, 4, 2, SHINGLE_SLABS, west_parapet=False, east_parapet=False),
            _band("wood", 5, 5, 4),
            {"part": "c65_viaduct_twin_arch_pier_4x3", "x": 5, "y": 6},
            {"part": "c65_addon_lion_keystone_2x2", "x": 6, "y": 4},
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 6},
            {"part": "c12_ao_seam_left_1x3", "x": 8, "y": 6},

            # Left Forward (`baseline y=9`) 5w Alpine Carillon Bell-Tower (`x=0..4, y=0..9`)
            *_parapet_deck(0, 2, 5, 2, SHINGLE_SLABS),
            {"part": "c65_cupola_carillon_bellcage_3x3", "x": 1, "y": 0},
            _wall("clap2f", 0, 5, 5),
            {"part": "wt_win_timber_lit_2w", "x": 1, "y": 5},
            {"part": "c31_balcony_carved_2x1", "x": 1, "y": 6},
            _band("wood", 0, 7, 5),
            _wall("field1f", 0, 8, 5),
            {"part": "c31_sign_pine_ranger_1x1", "x": 0, "y": 8},
            {"part": "cavity_arch_2x2", "x": 2, "y": 8},
            {"part": "addon_lantern_lit", "x": 4, "y": 8},

            # Right Forward (`baseline y=9`) 4w Timber-Gable Hearth Lodge (`x=9..12, y=0..9`)
            {"part": "c54_chimney_alpine_hearth_2x2", "x": 10, "y": 0},
            {"part": "nr_gable_cap_wood_4w", "x": 9, "y": 1},
            {"part": "nr_gable_front_wood_4w", "x": 9, "y": 3},
            _wall("clap2f", 9, 6, 4),
            {"part": "wt_win_timber_lit_2w", "x": 10, "y": 6},
            _wall("field1f", 9, 8, 4),
            {"part": "c54_sign_cowbell_1x1", "x": 9, "y": 8},
            {"part": "wt_win_timber_lit_2w", "x": 10, "y": 8},
            {"part": "c31_addon_wood_chop_2x1", "x": 10, "y": 9},
        ],
        "doorEvents": [_door_arch(2, 8)],
    })

    # =========================================================================
    # 19. Twin-Brazier Imperial Ceremonial Arch (`14x10`, `large`, `castle`)
    #     - Recessed Left (`x=0..3`) & Right (`x=10..13`) 4w Griffin-Crowned Honor Galleries (`y=2..8`)
    #     - Center Forward (+1 south to `y=9`) 6w Imperial Triumphal Arch (`x=4..9, y=0..9`)
    #       with `c65_crown_triumphal_wreath_4x2`, `c65_addon_lion_keystone_2x2` & 4 fire braziers!
    # =========================================================================
    buildings.append({
        "id": "c65_twin_brazier_imperial_arch",
        "name": "쌍성화 제국 개선 대의장문",
        "enName": "Twin-Brazier Imperial Ceremonial Arch",
        "description": "그리핀 조각상과 진홍 벨벳 깃발이 늘어선 좌우 의장 회랑 앞으로, 쌍둥이 황금 성화 기둥과 월계관 개선 페디먼트·사자 종석을 갖춘 제국 대의장 아치가 위용을 뽐내는 황성 기념문.",
        "cat": "castle",
        "interior": ["great_hall", "guard_room"],
        "tags": [*COMMON_TAGS, "제국개선문", "쌍성화아치", "황성의장문", "성화기둥", "그리핀문", "imperial-arch", "ceremonial-arch", "brazier-gate"],
        "width": 14,
        "height": 10,
        "_open_arch_cols": [6, 7],
        "stamps": [
            # Recessed Left (`x=0..3`) & Right (`x=10..13`) 4w Griffin Honor Galleries (`y=2..8`, baseline `y=8`)
            *_parapet_deck(0, 2, 4, 2, MARBLE_SLABS),
            {"part": "c33_addon_griffin_statue_1x2", "x": 1, "y": 1},
            _wall("marble2f", 0, 5, 4),
            {"part": "c58_win_gilded_ballroom_2w", "x": 1, "y": 5},
            _wall("rustic1f", 0, 7, 4),
            {"part": "c33_banner_velvet_gold_1x2", "x": 0, "y": 7},
            {"part": "cavity_arch_2x2", "x": 1, "y": 7},

            *_parapet_deck(10, 2, 4, 2, MARBLE_SLABS),
            {"part": "c33_addon_griffin_statue_1x2", "x": 12, "y": 1},
            _wall("marble2f", 10, 5, 4),
            {"part": "c58_win_gilded_ballroom_2w", "x": 11, "y": 5},
            _wall("rustic1f", 10, 7, 4),
            {"part": "rm_win_pediment_day_2w", "x": 11, "y": 7},
            {"part": "c33_banner_velvet_gold_1x2", "x": 13, "y": 7},

            {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 5},
            {"part": "rd_ao_seam_right_1x2", "x": 10, "y": 6},
            {"part": "c40_column_torch_brazier_1x3", "x": 3, "y": 7},
            {"part": "c40_column_torch_brazier_1x3", "x": 10, "y": 7},

            # Center Forward (+1 south to `y=9`) 6w Imperial Triumphal Arch (`x=4..9, y=0..9`)
            *_parapet_deck(4, 1, 6, 2, MARBLE_SLABS),
            {"part": "c19_roof_temple_brazier_1x2", "x": 4, "y": 0},
            {"part": "c65_crown_triumphal_wreath_4x2", "x": 5, "y": 0},
            {"part": "c19_roof_temple_brazier_1x2", "x": 9, "y": 0},
            _band("marble", 4, 4, 6),
            _wall("stone", 4, 5, 6),
            {"part": "ge_wall_stone_mA", "x": 4, "y": 6},
            {"part": "ge_wall_stone_mB", "x": 9, "y": 6},
            {"part": "ge_wall_plinth_m", "x": 4, "y": 8},
            {"part": "ge_wall_plinth_m", "x": 9, "y": 8},
            {"part": "c33_banner_velvet_gold_1x2", "x": 4, "y": 6},
            {"part": "c33_banner_velvet_gold_1x2", "x": 9, "y": 6},
            {"part": "c40_triumphal_arch_vault_4x4", "x": 5, "y": 6},
            {"part": "c65_addon_lion_keystone_2x2", "x": 6, "y": 4},
        ],
        "doorEvents": [_door_arch(1, 7)],
    })

    # =========================================================================
    # 20. Grand Twin-Skybridge Citadel Gateway (`16x11`, `xlarge`, `castle`)
    #     Monumental 5-Mass Symmetric-Stepped Citadel Gateway (`2 + 4 + 4 + 4 + 2 = 16`):
    #       - Outer West (`x=0..1`) & East (`x=14..15`) Recessed (`baseline y=9`) Bastion Pylons (`y=2..9`)
    #       - Twin Elevated Covered Skybridges (`c40_bridge_covered_span_4x4` at `x=2..5` & `x=10..13`, `y=3..6`,
    #         with TWO wide open roadways underneath `y=7..10`!)
    #       - Central Forward (+1 south to `y=10`) 4w Soaring 11-Tile Citadel Clock & Bell Donjon (`x=6..9, y=0..10`)!
    # =========================================================================
    buildings.append({
        "id": "c65_grand_twin_skybridge_citadel_gate",
        "name": "트윈 스카이브릿지 대성채 중앙관문",
        "enName": "Grand Twin-Skybridge Citadel Gateway",
        "description": "청동 종각 큐폴라·황동 천문시계·월계관 페디먼트·사자 종석이 11칸 높이로 솟은 중앙 대성채 주탑 양옆으로, 한 쌍의 공중회랑 스카이브릿지가 좌우 외곽 성루를 연결하며 복선 대로를 열어 주는 플래그십 성채 대관문.",
        "cat": "castle",
        "interior": ["great_hall", "barracks", "guard_room"],
        "tags": [
            *COMMON_TAGS,
            "트윈스카이브릿지", "대성채관문", "쌍구름다리", "중앙관문", "성채시계탑", "왕성대문",
            "twin-skybridge", "citadel-gateway", "grand-gatehouse", "double-bridge", "flagship-gate",
        ],
        "width": 16,
        "height": 11,
        "_open_arch_cols": [2, 3, 4, 5, 10, 11, 12, 13],
        "stamps": [
            # Backing corners behind skybridge abutments
            {"part": "cf_wall_granite_mA", "x": 1, "y": 5},
            {"part": "cf_wall_granite_mA", "x": 6, "y": 5},
            {"part": "cf_wall_granite_mA", "x": 9, "y": 5},
            {"part": "cf_wall_granite_mA", "x": 14, "y": 5},

            # Outer West (`x=0..1`) & East (`x=14..15`) Recessed (`baseline y=9`) Bastion Pylons (`y=2..9`)
            *_parapet_deck(0, 2, 2, 2, FORT_SLABS),
            {"part": "c21_roof_flagpole_1x2", "x": 0, "y": 1},
            _wall("granite", 0, 5, 2),
            {"part": "tw_win_arrow_slit_1w", "x": 0, "y": 5},
            _band("stone", 0, 7, 2),
            _wall("basalt_p", 0, 8, 2),
            {"part": "c09_banner_shield_1x2", "x": 0, "y": 8},
            {"part": "addon_lantern_lit", "x": 1, "y": 8},

            *_parapet_deck(14, 2, 2, 2, FORT_SLABS),
            {"part": "c21_roof_flagpole_1x2", "x": 15, "y": 1},
            _wall("granite", 14, 5, 2),
            {"part": "tw_win_arrow_slit_1w", "x": 15, "y": 5},
            _band("stone", 14, 7, 2),
            _wall("basalt_p", 14, 8, 2),
            {"part": "addon_lantern_lit", "x": 14, "y": 8},
            {"part": "c09_banner_shield_1x2", "x": 15, "y": 8},

            # Central Forward (+1 south to `y=10`) 4w Soaring 11-Tile Citadel Donjon (`x=6..9, y=0..10`)
            *_parapet_deck(6, 2, 4, 2, FORT_SLABS),
            {"part": "c40_cupola_bronze_bell_4x3", "x": 6, "y": 0},
            {"part": "c65_crown_triumphal_wreath_4x2", "x": 6, "y": 3},
            _wall("granite", 6, 5, 4),
            {"part": "c65_clockface_astro_bronze_2x2", "x": 7, "y": 5},
            _wall("granite", 6, 7, 4),
            {"part": "c65_addon_lion_keystone_2x2", "x": 7, "y": 7},
            {"part": "c20_banner_royal_1x2", "x": 6, "y": 7},
            {"part": "c20_banner_royal_1x2", "x": 9, "y": 7},
            _wall("basalt_p", 6, 9, 4),
            {"part": "c09_sign_guard_crest_1x1", "x": 6, "y": 9},
            {"part": "cavity_arch_2x2", "x": 7, "y": 9},
            {"part": "addon_lantern_lit", "x": 9, "y": 9},

            # Twin Elevated Covered Skybridges (`x=2..5` & `x=10..13`, `y=3..6`, open twin roadways `y=7..10`)
            {"part": "c40_bridge_covered_span_4x4", "x": 2, "y": 3},
            {"part": "c40_crest_city_gate_2x2", "x": 3, "y": 2},
            {"part": "rd_ao_seam_right_1x2", "x": 2, "y": 4},
            {"part": "c12_ao_seam_left_1x3", "x": 5, "y": 4},

            {"part": "c40_bridge_covered_span_4x4", "x": 10, "y": 3},
            {"part": "c40_crest_city_gate_2x2", "x": 11, "y": 2},
            {"part": "rd_ao_seam_right_1x2", "x": 10, "y": 4},
            {"part": "c12_ao_seam_left_1x3", "x": 13, "y": 4},
        ],
        "doorEvents": [_door_arch(7, 9)],
    })

    return buildings


def _run_prosecutor_audit(buildings: list[dict[str, Any]], lib: UnifiedPartLibrary) -> None:
    """Automated anti-prosecutor zero-defect audit across all 20 bridges, gates & monuments."""
    assert len(buildings) == 20, f"Expected 20 buildings, got {len(buildings)}"
    seen_ids: set[str] = set()

    for idx, b in enumerate(buildings, start=1):
        bid = b["id"]
        assert bid.startswith("c65_") and bid not in seen_ids, f"Invalid/duplicate id: {bid}"
        seen_ids.add(bid)
        assert b["cat"] in CANONICAL_CATS, f"{bid}: invalid cat {b['cat']}"
        assert b["interior"] and set(b["interior"]).issubset(CANONICAL_INTERIORS), (
            f"{bid}: non-canonical interior {b['interior']}"
        )
        doors = b.get("doorEvents") or []
        assert len(doors) >= 1, f"#{idx:02d} {bid}: missing doors"

        tw, th = int(b["width"]), int(b["height"])
        # Verify no stamp overflows building bounds
        for st in b["stamps"]:
            if "part" in st:
                im = lib.part_images[st["part"]]
                pw, ph = im.width // 16, im.height // 16
                sx, sy = int(st["x"]), int(st["y"])
                assert 0 <= sx and sx + pw <= tw and 0 <= sy and sy + ph <= th, (
                    f"{bid}: stamp {st['part']} at ({sx},{sy}) size ({pw}x{ph}) overflows ({tw}x{th})"
                )

        res = lib.compile_building(b, LayeredTileAtlas(), render_images=True)
        alpha = np.asarray(res["closedImage"])[:, :, 3]
        open_arch_cols = set(b.get("_open_arch_cols") or [])

        # Verify every door sits on solid pixels and has an unobstructed south approach
        for d in doors:
            dx, dy, dw, dh = int(d["x"]), int(d["y"]), int(d["w"]), int(d["h"])
            door_patch = alpha[dy * 16 : (dy + dh) * 16, dx * 16 : (dx + dw) * 16]
            assert (door_patch == 255).mean() >= 0.85, f"{bid}: door at ({dx},{dy}) is not solidly grounded"
            approach_y = dy + dh
            if approach_y < th:
                app_patch = alpha[approach_y * 16 : (approach_y + 1) * 16, dx * 16 : (dx + dw) * 16]
                assert (app_patch == 255).mean() <= 0.15, (
                    f"{bid}: south approach blocked in front of door ({dx},{dy})"
                )

        # Verify grounded columns vs intentional skybridge/archway span columns
        for tx in range(tw):
            col_slice = alpha[:, tx * 16 + 4 : tx * 16 + 12]
            ys = np.where((col_slice == 255).any(axis=1))[0]
            assert len(ys) >= 28, f"{bid}: column tx={tx} too thin ({len(ys)}px)"
            if tx not in open_arch_cols:
                assert ys.max() >= (th - 3) * 16 - 1, (
                    f"{bid}: overhanging/ungrounded column tx={tx}, max_y={ys.max()}/{th * 16 - 1}"
                )
                bot_y = int(ys[-1])
                top_contig = bot_y
                while top_contig > 0 and (alpha[top_contig - 1, tx * 16 : (tx + 1) * 16] > 0).any():
                    top_contig -= 1
                span = bot_y - top_contig + 1
                assert span >= 48, f"{bid}: horizontal gap in grounded tower column tx={tx} (span={span}px)"


def main() -> None:
    saved_parts = author_c65_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])
    raw_buildings = build_20_bridges_monuments()
    _run_prosecutor_audit(raw_buildings, lib)

    # Strip internal `_open_arch_cols` audit hint before emitting canonical `pack_spec.json`
    clean_buildings = [{k: v for k, v in b.items() if not k.startswith("_")} for b in raw_buildings]

    pack_doc = emit_pack_outputs(
        PACK_SLUG,
        PACK_TITLE,
        OUT_DIR,
        clean_buildings,
        lib,
        featured_gif_index=0,
    )

    tier_counts: dict[str, int] = {}
    cat_counts: dict[str, int] = {}
    for b in pack_doc["buildings"]:
        tier_counts[b["tier"]] = tier_counts.get(b["tier"], 0) + 1
        cat_counts[b["cat"]] = cat_counts.get(b["cat"], 0) + 1

    print(json.dumps({
        "status": "ok",
        "packSlug": pack_doc["packSlug"],
        "newPartsCount": len(saved_parts),
        "typesCount": pack_doc["typesCount"],
        "unique2LayerTiles": pack_doc["unique2LayerTiles"],
        "pvErrors": pack_doc["pvErrors"],
        "overlapErrors": pack_doc["overlapErrors"],
        "tierCounts": tier_counts,
        "catCounts": cat_counts,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
