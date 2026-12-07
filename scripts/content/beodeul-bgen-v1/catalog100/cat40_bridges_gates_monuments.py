#!/usr/bin/env python3
"""Category 40 (`cat40_bridges_gates_monuments` — 교량가옥·개선문·시계탑·성문 10종) Builder.

Built strictly to the `building-gen-v2` 2-Layer Modular Architecture & Spatial Depth Laws (SD1–SD5):
  - SD1: Mandatory ±1~2 tile baseline depth offsets across EVERY building + crisp vertical AO seams.
  - SD2: Unified roof palette cohesion & strict horizontal/vertical window grid alignment (`overlap=0`).
  - SD3: True 3/4 orthographic volume on all cupolas, domes, arches, obelisks, and pavilions.
  - SD4: Clean `026`-lineage architectural flat roofs & stepped civic parapets with purposeful landmarks.
  - SD5: True 2-layer separation (`pv=0`, `pixelDiff=0`), hero-scale `24x32` animated ground doors with
         clear south approach, and rich Korean+English assistant search tags (`cat: "town" | "castle"`).

Authors 9 signature `c40_*` 16px modular parts locked to `beodeul-city.json` (91 colors, zero `#000000`):
  1. `c40_triumphal_arch_vault_4x4`  — Monumental limestone triumphal arch vault with open passage (`4x4`)
  2. `c40_clocktower_grand_face_4x3` — Grand four-face civic clocktower chamber & astronomic dial (`4x3`)
  3. `c40_crest_city_gate_2x2`       — Ornate city-gate mural-crown coat-of-arms keystone (`2x2`)
  4. `c40_cupola_bronze_bell_4x3`    — Bronze rooftop bell pavilion 3/4 cupola with hanging bell (`4x3`)
  5. `c40_aqueduct_arch_pier_2x3`    — Stone aqueduct arch pier & turquoise water-flume channel (`2x3`)
  6. `c40_pediment_civic_obelisk_4x4`— Soaring tapered civic obelisk atop sculpted classical pediment (`4x4`)
  7. `c40_bridge_covered_span_4x4`   — Covered bridge timber-and-slate gallery span over open street (`4x4`)
  8. `c40_column_torch_brazier_1x3`  — Ceremonial fluted limestone & bronze torch brazier column (`1x3`)
  9. `c40_harbour_chain_capstan_2x2` — Fortified harbour sea-gate boom-chain capstan drum & hawse (`2x2`)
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

PACK_SLUG = "cat40_bridges_gates_monuments"
PACK_TITLE = "교량가옥·개선문·시계탑·성문 10종"
OUT_DIR = BGEN_ROOT / "catalog100" / PACK_SLUG
PARTS_DIR = OUT_DIR / "parts"

# =============================================================================
# Locked 91-color `beodeul-city.json` Palette Tokens (zero #000000, binary alpha)
# =============================================================================

# Deep Navy / Slate / Cobalt / Teal Water Ramp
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

# Iron / Slate / Dressed Stone Ashlar Ramp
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
ASH_LT = pal_color("#c5c7c4")
WHT = pal_color("#f7fdff")
ALB = pal_color("#dee0dd")

# Warm Limestone / Alabaster / Marble Ramp
LM_DK = pal_color("#867972")
LM_WSH = pal_color("#9a8c81")
LM_MOR = pal_color("#ad9d94")
LM_TAU = pal_color("#b1a094")
LM_SHD = pal_color("#bcaaa0")
LM_MID = pal_color("#c8b5a8")
LM_BUFF = pal_color("#d9d2be")
MB_A = pal_color("#e5d4c3")
MB_B = pal_color("#ebd5c5")
MB_C = pal_color("#ecd6c6")
MB_LT = pal_color("#f0d9c9")
MB_HI = pal_color("#f4ddcc")

# Gold / Gilded Brass / Cast Bronze / Seasoned Oak / Flame Ramp
G_HI = pal_color("#f0df97")
G_GOLD = pal_color("#fbc10d")
BRASS = pal_color("#c69250")
BRONZE = pal_color("#ad793e")
BRONZE_SH = pal_color("#885a26")
AMBER = pal_color("#c97a33")
FLAME_OR = pal_color("#ba7033")
FLAME_RD = pal_color("#b85530")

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

COMMON_MONUMENT_TAGS = [
    "버들항",
    "성문",
    "아치문",
    "기념물",
    "랜드마크",
    "단차",
    "공간감",
    "beodeul",
    "monument",
    "gatehouse",
    "archway",
    "pavilion",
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

    def clear_rect(self, x0: int, y0: int, x1: int, y1: int) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            for x in range(min(x0, x1), max(x0, x1) + 1):
                self.clear_px(x, y)

    def to_image(self) -> Image.Image:
        return Image.fromarray(self.arr, mode="RGBA")

    def to_overlay_image(self) -> Image.Image:
        for ty in range(self.ht):
            for tx in range(self.wt):
                sub = self.arr[ty * 16 : (ty + 1) * 16, tx * 16 : (tx + 1) * 16, 3]
                assert not bool((sub == 255).all()), (
                    f"Overlay sub-cell ({tx},{ty}) is 100% opaque; must keep >=1 transparent pixel for 2-layer upper"
                )
        return Image.fromarray(self.arr, mode="RGBA")


# =============================================================================
# PART A — AUTHOR 9 NEW SIGNATURE MONUMENT, BRIDGE & GATE PARTS (`c40_*`)
# =============================================================================


def make_c40_triumphal_arch_vault_4x4() -> Image.Image:
    """`c40_triumphal_arch_vault_4x4` (`4x4`, `64x64`): monumental classical limestone triumphal arch vault.

    Features twin fluted Corinthian pilasters, gilded spandrel victory wreaths, radial carved
    voussoirs + keystone, perspective-coffered barrel vault soffit, and an open central archway
    (`x=19..44, y=28..63` transparent `alpha=0`) so road/grass passes right through!
    """
    cv = GridCanvas(4, 4)

    # 1. Base rusticated pale-limestone masonry piers (`x=0..63, y=0..63`)
    for y in range(64):
        course = y // 6
        is_hjoint = (y % 6 == 5)
        stagger = 6 if (course % 2 == 1) else 0
        for x in range(64):
            is_vjoint = ((x + stagger) % 12 == 0)
            if is_hjoint or is_vjoint:
                col = LM_DK if y < 52 else I2
            elif y % 6 == 0:
                col = MB_HI if x < 32 else MB_LT
            else:
                tex = (x * 3 + y * 5) % 5
                col = ALB if tex == 0 else (MB_B if tex in (1, 2) else (LM_BUFF if tex == 3 else LM_MID))
            cv.px(x, y, col)

    # 2. Classical entablature, dentil cornice & inscribed attic frieze (`y=0..10`)
    cv.hline(0, 63, 0, WHT)
    cv.hline(0, 63, 1, MB_HI)
    cv.hline(0, 63, 2, LM_BUFF)
    for dx in range(1, 63, 3):
        cv.px(dx, 2, LM_DK)  # classical dentil course
        cv.px(dx + 1, 2, WHT)
    cv.hline(0, 63, 3, I1)
    # Inscribed triumphal frieze band (`y=4..8`) with gilded bronze Roman lettering ticks
    cv.rect(2, 4, 61, 8, MB_A)
    cv.hline(2, 61, 4, WHT)
    cv.hline(2, 61, 8, LM_DK)
    for lx in range(8, 56, 4):
        if lx not in (28, 32):
            cv.vline(lx, 5, 7, BRONZE_SH)
            cv.px(lx, 5, G_GOLD)
    # Gilded central sun-rosette on frieze (`x=30..33, y=5..7`)
    cv.rect(30, 5, 33, 7, G_GOLD)
    cv.px(31, 5, WHT)
    cv.px(31, 6, G_HI)
    cv.hline(0, 63, 9, WHT)
    cv.hline(0, 63, 10, LM_DK)

    # 3. Twin Monumental Fluted Corinthian Columns on Stepped Pedestals (`x=3..12` & `x=51..60`)
    for cx0, is_east in ((3, False), (51, True)):
        # Corinthian acanthus capital (`y=11..15`)
        cv.rect(cx0 - 1, 11, cx0 + 10, 12, WHT if not is_east else ALB)
        cv.hline(cx0 - 1, cx0 + 10, 12, G_HI if not is_east else G_GOLD)
        cv.rect(cx0, 13, cx0 + 9, 15, G_GOLD)
        for vx in (cx0, cx0 + 3, cx0 + 6, cx0 + 9):
            cv.px(vx, 13, WHT)
            cv.px(vx, 15, BRONZE_SH)
        # Fluted alabaster column shaft (`y=16..50`)
        for y in range(16, 51):
            for dx in range(10):
                if dx in (0, 1):
                    col = WHT
                elif dx in (2, 4, 6):
                    col = LM_MOR if dx == 6 else LM_SHD  # crisp vertical flutes
                elif dx in (3, 5, 7):
                    col = MB_HI if dx <= 5 else ALB
                elif dx == 8:
                    col = LM_DK
                else:
                    col = I1
                cv.px(cx0 + dx, y, col)
        # Attic torus base (`y=51..52`) + heavy moulded pedestal dado (`y=53..63`)
        cv.hline(cx0 - 1, cx0 + 10, 51, WHT)
        cv.hline(cx0 - 1, cx0 + 10, 52, LM_DK)
        cv.rect(cx0 - 1, 53, cx0 + 10, 61, MB_B)
        cv.vline(cx0 - 1, 53, 61, WHT)
        cv.vline(cx0 + 10, 53, 61, I1)
        cv.rect(cx0 + 1, 55, cx0 + 8, 59, LM_BUFF)
        cv.px(cx0 + 4, 57, G_GOLD)
        cv.px(cx0 + 5, 57, BRONZE_SH)
        cv.hline(cx0 - 2, cx0 + 11, 62, ALB)
        cv.hline(cx0 - 2, cx0 + 11, 63, I0)

    # 4. Gilded Victory Laurel Wreath Medallions in Spandrels (`(16, 15)` & `(47, 15)`)
    for mcx in (16, 47):
        for dy in range(-3, 4):
            for dx in range(-3, 4):
                d = math.hypot(dx, dy)
                if 1.8 <= d <= 3.2:
                    cv.px(mcx + dx, 15 + dy, G_HI if (dx + dy) < 0 else (G_GOLD if dy <= 1 else BRONZE_SH))
                elif d < 1.8:
                    cv.px(mcx + dx, 15 + dy, IND_MD)
        cv.px(mcx, 15, WHT)

    # 5. Grand Semicircular Voussoir Arch Ring & Perspective Coffered Barrel Vault (`cx=31.5, cy=30.0`)
    acx, acy = 31.5, 30.0
    for y in range(11, 64):
        for x in range(14, 50):
            dx = x - acx
            dy = y - acy
            if y <= 30:
                r = math.hypot(dx, dy * 1.05)
                in_open = r < 13.5
                in_ring = 13.5 <= r <= 17.2
            else:
                in_open = abs(dx) < 13.5
                in_ring = 13.5 <= abs(dx) <= 16.5

            if in_ring:
                if y <= 30:
                    ang = math.atan2(-dy, dx)
                    seg = int(round(ang * 11.0 / math.pi))
                    if abs(dx) <= 2.2 and y <= 17:
                        # Projecting Gilded Triumphal Keystone!
                        col = WHT if (dx < 0 and y <= 14) else (G_HI if y <= 13 else (G_GOLD if dx < 1.0 else BRONZE_SH))
                    elif seg % 2 == 0:
                        col = MB_HI if dx < 0 else MB_A
                    else:
                        col = ALB if dx < 0 else LM_BUFF
                    if r >= 16.5:
                        col = LM_DK
                    elif r <= 14.2:
                        col = I1 if dx < 3 else LM_DK
                else:
                    # Inner carved stone jamb piers (`x=15..18` & `x=45..48`)
                    if y == 31:
                        col = WHT  # impost cornice band!
                    elif y == 32:
                        col = I1
                    elif y >= 61:
                        col = I0 if y == 63 else I4
                    elif y % 6 == 0:
                        col = I2
                    elif dx < 0:
                        col = I4 if abs(dx) < 14.6 else MB_LT
                    else:
                        col = WHT if abs(dx) < 14.6 else LM_MID
                cv.px(x, y, col)

            elif in_open:
                # Inside the monumental arch!
                # Upper perspective coffered barrel-vault ceiling (`y=16..27`) + left diagonal inner pier shadow
                vault_ceil_y = int(round(26.5 - 0.045 * (dx * dx)))
                if y <= vault_ceil_y:
                    # Coffered stone barrel vault in deep 3/4 shadow!
                    coffer_x = (int(dx + 20) % 5 == 0)
                    coffer_y = (y % 3 == 0)
                    if coffer_x or coffer_y:
                        cv.px(x, y, I2 if dx > -2 else I1)
                    else:
                        cv.px(x, y, NV0 if y < vault_ceil_y - 3 else I0)
                    if y == vault_ceil_y:
                        cv.px(x, y, I1)  # rear arch lip
                elif dx < -10.5:
                    # 3px perspective thickness of the shaded inner west pier (`x=18..20`)!
                    if y == 31:
                        cv.px(x, y, I6)
                    elif y >= 62:
                        cv.px(x, y, I0)
                    else:
                        cv.px(x, y, I2 if (y % 6 != 0) else I0)
                else:
                    # TRUE OPEN PASSAGEWAY (`alpha=0`) so grass/road runs cleanly through the arch!
                    cv.clear_px(x, y)

    return cv.to_image()


def make_c40_clocktower_grand_face_4x3() -> Image.Image:
    """`c40_clocktower_grand_face_4x3` (`4x3`, `64x48`): grand four-face civic clocktower chamber.

    Designed for `4w` or `6w` stepped clocktowers with transparent sky margins on outer edges (`x=0..1` & `x=62..63`)
    so every 16x16 sub-cell is overlay-safe! Features foreshortened east/west side clock bezels + a large
    central gilded astronomic Roman clock dial (`r=14.5`) with cobalt moonphase & 10:10 hands.
    """
    cv = GridCanvas(4, 3)

    # 1. Projecting sculpted stone gallery cornice at top (`x=1..62, y=0..6`)
    cv.hline(2, 61, 0, WHT)
    cv.hline(1, 62, 1, MB_HI)
    cv.hline(1, 62, 2, ALB)
    for bx in range(3, 60, 4):
        cv.rect(bx, 3, bx + 1, 4, WHT if bx < 32 else LM_BUFF)
        cv.px(bx + 2, 4, I1)  # corbel dentils
    cv.hline(2, 61, 5, LM_DK)
    cv.hline(3, 60, 6, I0)

    # 2. Dressed pale-limestone clock chamber body (`x=3..60, y=7..42`)
    for y in range(7, 43):
        is_hj = (y % 6 == 0)
        for x in range(3, 61):
            if x in (3, 4):
                col = WHT if x == 3 else MB_HI
            elif x in (59, 60):
                col = I1 if x == 60 else I4
            elif x in (10, 53):
                col = LM_DK  # pilaster seam framing central dial bay
            elif is_hj:
                col = LM_MOR
            else:
                col = MB_B if (x + y) % 3 != 0 else ALB
            cv.px(x, y, col)

    # 3. Foreshortened East & West Side Clock Bezels (`x=5..8` and `x=55..58`, `y=13..35`) -> 4-Face Clock!
    for sx0, is_right in ((5, False), (55, True)):
        cv.rect(sx0, 13, sx0 + 3, 35, G_GOLD if not is_right else BRONZE)
        cv.vline(sx0, 14, 34, G_HI if not is_right else G_GOLD)
        cv.vline(sx0 + 3, 14, 34, BRONZE_SH)
        cv.rect(sx0 + 1, 15, sx0 + 2, 33, WHT if not is_right else MB_A)
        # Side clock hands at center (`y=24`)
        cv.hline(sx0 + 1, sx0 + 2, 24, NV0)
        cv.px(sx0 + 1, 21, NV0)

    # 4. Grand Central Gilded-Brass & Enamel Astronomic Clock Dial (`cx=31.5, cy=24.5, r=14.8`)
    cx, cy = 31.5, 24.5
    # Corner gilded spandrel filigree (`x=13..50, y=9..40`)
    for sy0, sx0 in ((9, 13), (9, 46), (36, 13), (36, 46)):
        cv.rect(sx0, sy0, sx0 + 3, sy0 + 3, G_GOLD)
        cv.px(sx0, sy0, G_HI)
        cv.px(sx0 + 3, sy0 + 3, BRONZE_SH)

    for y in range(9, 41):
        for x in range(15, 49):
            dx, dy = x - cx, y - cy
            d = math.hypot(dx, dy)
            lit = (dx + dy) <= 1.0
            if 13.5 <= d <= 15.3:
                # Outer moulded gilt bezel + 1px SE drop shadow
                if d >= 14.6 and dx > 1 and dy > 1:
                    col = I0
                elif dx < -2 and dy < -2:
                    col = G_HI
                else:
                    col = G_GOLD if lit else BRONZE_SH
                cv.px(x, y, col)
            elif 11.8 <= d < 13.5:
                cv.px(x, y, G_GOLD if lit else BRASS)
            elif d < 11.8:
                # Luminous ivory enamel face + inner brass chapter ring (`d ~ 8.5`)
                if 8.0 <= d <= 8.8:
                    col = BRASS if not lit else G_GOLD
                else:
                    col = WHT if (dx < -1 and dy < -1) else (MB_HI if d < 8.0 else MB_A)
                cv.px(x, y, col)

    # Cobalt & Gold Astronomic Moon-Phase Aperture above center (`x=29..34, y=16..19`)
    cv.rect(29, 16, 34, 19, IND_DK)
    cv.hline(30, 33, 16, BLU_HI)
    cv.rect(30, 17, 31, 18, G_HI)  # golden waxing moon
    cv.px(33, 17, WHT)             # star

    # 12 Roman Hour Numerals / Ticks around dial (`r = 10.3`)
    for hr in range(12):
        ang = math.radians(hr * 30 - 90)
        tx = int(round(cx + 10.2 * math.cos(ang)))
        ty = int(round(cy + 10.2 * math.sin(ang)))
        cv.px(tx, ty, NV0)
        if hr % 3 == 0:
            # Bold cardinal numerals XII, III, VI, IX
            tx2 = int(round(cx + 9.2 * math.cos(ang)))
            ty2 = int(round(cy + 9.2 * math.sin(ang)))
            cv.px(tx2, ty2, NV0)

    # Crisp 10:10 Blue-Steel & Gold Hands + Central Sun Boss
    for hx, hy in ((30, 24), (29, 23), (28, 22), (27, 21), (26, 21), (25, 20)):
        cv.px(hx, hy, NV0)
        cv.px(hx, hy + 1, IND_MD)
    for mx, my in ((33, 24), (34, 23), (35, 22), (36, 21), (37, 20), (38, 19), (39, 18)):
        cv.px(mx, my, NV0)
    cv.rect(31, 24, 32, 25, G_GOLD)
    cv.px(31, 24, WHT)

    # 5. Lower moulded balustrade sill ledge (`x=2..61, y=43..47`)
    cv.hline(2, 61, 43, WHT)
    cv.hline(2, 61, 44, MB_HI)
    cv.hline(2, 61, 45, LM_BUFF)
    cv.hline(3, 60, 46, I1)
    cv.hline(4, 60, 47, I0)

    return cv.to_image()


def make_c40_crest_city_gate_2x2() -> Image.Image:
    """`c40_crest_city_gate_2x2` (`2x2`, `32x32`): ornate city-gate mural-crown coat-of-arms keystone."""
    cv = GridCanvas(2, 2)

    # 1. Carved alabaster baroque cartouche backing (`cx=15.5, cy=17.0`)
    for y in range(7, 29):
        half_w = 11 if 11 <= y <= 21 else (9 if 9 <= y <= 24 else (7 if y <= 26 else 4))
        x0, x1 = 16 - half_w, 15 + half_w
        for x in range(x0, x1 + 1):
            is_edge = (x in (x0, x1) or y in (7, 28))
            if is_edge:
                col = WHT if (x < 16 and y < 18) else (I1 if x == x1 or y == 28 else LM_MID)
            else:
                col = MB_HI if x < 16 else ALB
            cv.px(x, y, col)

    # 2. Gilded 5-Turret Civic Mural Crown (`x=8..23, y=2..8`)
    for tx in (8, 11, 14, 18, 21):
        tw = 3 if tx == 14 else 2
        cv.rect(tx, 2 if tx == 14 else 3, tx + tw - 1, 5, G_GOLD)
        cv.px(tx, 2 if tx == 14 else 3, WHT if tx <= 14 else G_HI)
    cv.rect(9, 6, 22, 8, G_GOLD)
    cv.hline(9, 21, 6, G_HI)
    cv.hline(9, 22, 8, BRONZE_SH)
    # Ruby & sapphire crown jewels (`y=7`)
    cv.px(12, 7, R_VIV)
    cv.px(15, 7, WHT)
    cv.px(16, 7, BLU_HI)
    cv.px(19, 7, R_VIV)

    # 3. Flanking Laurel Branches (`x=4..7` & `x=24..27`, `y=12..25`)
    for ly, off in ((13, 1), (15, 0), (17, 0), (19, 0), (21, 1), (23, 2)):
        lx = 5 + off
        rx = 26 - off
        cv.rect(lx, ly, lx + 1, ly + 1, F_HI if ly < 19 else F2)
        cv.px(lx, ly + 1, F0)
        cv.rect(rx - 1, ly, rx, ly + 1, F2 if ly < 19 else F1)
        cv.px(rx, ly + 1, F0)
    # Crimson ribbon bow at base (`x=13..18, y=27..29`)
    cv.hline(12, 19, 27, R_VIV)
    cv.px(11, 28, R_LT)
    cv.px(20, 28, R_MD)
    cv.hline(14, 17, 29, G_GOLD)

    # 4. Quartered Royal Heater-Shield (`x=9..22, y=9..25`) with Golden City Gate Emblem!
    for y in range(9, 26):
        ins = 0 if y <= 17 else (y - 17) // 2 + 1
        xl, xr = 9 + ins, 22 - ins
        if xl > xr:
            continue
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y == 9 or y >= 24:
                col = G_HI if (x < 16 and y < 18) else (G_GOLD if x < xr else BRONZE_SH)
            else:
                q_blue = (x < 16 and y < 17) or (x >= 16 and y >= 17)
                col = BLU_MD if q_blue else R_VIV
                if not q_blue and x >= 16:
                    col = R_MD
            cv.px(x, y, col)

    # Golden City-Gate Castle Silhouette centered on shield (`x=12..19, y=12..21`)
    cv.rect(12, 13, 14, 20, G_HI)
    cv.rect(17, 13, 19, 20, G_GOLD)
    cv.px(12, 12, WHT)
    cv.px(14, 12, G_HI)
    cv.px(17, 12, G_HI)
    cv.px(19, 12, G_GOLD)
    cv.rect(14, 15, 17, 17, G_HI)
    cv.rect(15, 18, 16, 20, NV0)  # arched gate portal inside shield!

    # 1px SE drop shadow
    cv.vline(28, 12, 25, I0)
    cv.hline(13, 18, 30, I0)
    return cv.to_overlay_image()


def make_c40_cupola_bronze_bell_4x3() -> Image.Image:
    """`c40_cupola_bronze_bell_4x3` (`4x3`, `64x48`): 3/4 bronze & verdigris rooftop bell pavilion cupola.

    Obeys SD3 strictly: gentle 3/4 curved dome with horizontal ridge cap, open 4-pillar stone & bronze
    belfry pavilion revealing a gleaming cast-bronze town bell & clapper, and stepped limestone curb base.
    """
    cv = GridCanvas(4, 3)

    # 1. Gilded weather-spire finial (`x=30..33, y=0..4`)
    cv.hline(31, 32, 0, WHT)
    cv.vline(31, 1, 4, G_HI)
    cv.vline(32, 1, 4, G_GOLD)
    cv.rect(30, 3, 33, 4, G_GOLD)
    cv.px(30, 3, WHT)
    cv.px(33, 4, BRONZE_SH)

    # 2. True 3/4 Curved Oxidized-Copper & Bronze Pavilion Dome (`y=5..19`, gentle rounded shoulders!)
    dome_spans = [
        (5, 22, 41),
        (6, 17, 46),
        (7, 14, 49),
        (8, 12, 51),
        (9, 10, 53),
        (10, 9, 54),
        (11, 8, 55),
        (12, 7, 56),
        (13, 7, 56),
        (14, 6, 57),
        (15, 6, 57),
        (16, 5, 58),
        (17, 5, 58),
    ]
    for y, x0, x1 in dome_spans:
        for x in range(x0, x1 + 1):
            rel = (x - x0) / max(1, x1 - x0)
            # Standing bronze ribs at 25%, 50%, 75%
            is_rib = x in (x0, x1, int(round(x0 + (x1 - x0) * 0.28)), 31, 32, int(round(x0 + (x1 - x0) * 0.72)))
            if y == 5:
                col = G_HI if x < 33 else G_GOLD  # horizontal gilded crest collar!
            elif is_rib:
                col = G_HI if rel < 0.45 else (BRASS if rel < 0.8 else BRONZE_SH)
            elif rel < 0.22:
                col = TEAL_HI if y < 12 else PAT_MD
            elif rel < 0.62:
                col = PAT_MD
            elif rel < 0.86:
                col = TEAL_DK
            else:
                col = SL_DK
            cv.px(x, y, col)

    # Projecting moulded bronze & marble eave cornice (`x=4..59, y=18..20`)
    cv.hline(4, 59, 18, G_HI)
    cv.hline(34, 59, 18, G_GOLD)
    cv.hline(4, 59, 19, WHT)
    cv.hline(36, 59, 19, ALB)
    cv.hline(5, 59, 20, I0)

    # 3. Open 4-Pillar Limestone & Bronze Belfry Arcade (`y=21..39`)
    #    Rear inner shadow piers (`x=15..18` & `x=45..48`) + front sunlit piers (`x=7..12` & `x=51..56`)
    for px0 in (15, 45):
        cv.rect(px0, 21, px0 + 3, 39, I3)
        cv.vline(px0, 21, 39, I6)
        cv.vline(px0 + 3, 21, 39, I1)

    for px0, is_east in ((7, False), (51, True)):
        cv.rect(px0, 21, px0 + 5, 39, ALB if not is_east else I8)
        cv.vline(px0, 21, 39, WHT if not is_east else ALB)
        cv.vline(px0 + 1, 21, 39, MB_HI if not is_east else LM_BUFF)
        cv.vline(px0 + 4, 21, 39, LM_MOR)
        cv.vline(px0 + 5, 21, 39, I1)
        # Gilded bronze column capitals & bases
        cv.hline(px0, px0 + 5, 22, G_HI if not is_east else G_GOLD)
        cv.hline(px0, px0 + 5, 38, G_GOLD)

    # Belfry upper architrave & wrought-iron bell yoke (`x=13..50, y=21..24`)
    cv.hline(13, 50, 21, LM_MID)
    cv.hline(13, 50, 22, I1)
    cv.hline(19, 44, 23, I0)
    cv.rect(28, 22, 35, 24, I2)
    cv.hline(29, 34, 22, G_GOLD)

    # 4. Gleaming Cast-Bronze Civic Bell & Clapper (`x=23..40, y=25..36`)
    cv.hline(28, 35, 25, BRASS)
    cv.rect(26, 26, 37, 31, G_GOLD)
    cv.vline(26, 26, 32, G_HI)
    cv.vline(27, 26, 32, WHT)
    cv.vline(35, 26, 32, BRASS)
    cv.vline(36, 26, 32, BRONZE)
    cv.vline(37, 26, 32, BRONZE_SH)
    # Flared sound-bow rim (`y=32..34, x=23..40`)
    cv.rect(24, 32, 39, 33, G_GOLD)
    cv.px(24, 32, WHT)
    cv.px(39, 32, BRONZE_SH)
    cv.hline(23, 40, 34, G_HI)
    cv.hline(32, 40, 34, BRASS)
    cv.hline(24, 39, 35, W1)
    # Hanging golden clapper ball (`x=31..32, y=35..37`)
    cv.rect(31, 35, 32, 36, WHT)
    cv.px(32, 36, G_GOLD)
    cv.hline(31, 32, 37, BRONZE_SH)

    # Ornate bronze balustrade between piers (`x=13..50, y=37..39`)
    cv.hline(13, 50, 37, G_HI)
    for bx in range(14, 50, 3):
        cv.vline(bx, 38, 39, BRASS)
        cv.px(bx + 1, 38, I1)

    # 5. Stepped Limestone Curb Plinth (`x=5..58, y=40..45`) + 1px roof drop shadow (`y=46`)
    cv.rect(5, 40, 58, 45, MB_B)
    cv.hline(5, 58, 40, WHT)
    cv.hline(5, 57, 41, MB_HI)
    cv.hline(5, 58, 43, LM_BUFF)
    cv.hline(5, 58, 45, I1)
    cv.vline(58, 40, 45, I1)
    cv.hline(6, 59, 46, I0)
    cv.vline(59, 41, 46, I0)

    return cv.to_image()


def make_c40_aqueduct_arch_pier_2x3() -> Image.Image:
    """`c40_aqueduct_arch_pier_2x3` (`2x3`, `32x48`): Roman/civic stone aqueduct arch pier & water flume.

    Tiles seamlessly horizontally (`x=0..31`) so 2 or 3 units side-by-side form a monumental aqueduct!
    Top (`y=2..13`): 3/4 top-down stone channel carrying flowing turquoise & white-foam mountain water.
    Bottom (`y=14..47`): rusticated limestone arch voussoirs + battered piers with a tall open archway
    (`x=8..23, y=23..47` transparent `alpha=0`).
    """
    cv = GridCanvas(2, 3)

    # 1. Rear stone flume parapet wall (`y=2..4, x=0..31`) — `y=0..1` sky stays transparent!
    cv.hline(0, 31, 2, WHT)
    cv.hline(0, 31, 3, MB_HI)
    cv.hline(0, 31, 4, I2)

    # 2. Flowing 3/4 Top-Down Aqueduct Water Channel (`y=5..9, x=0..31`)!
    for y in range(5, 10):
        for x in range(32):
            if y == 5:
                col = SL_DK if (x % 5 != 0) else PAT_MD  # rear wall water shadow
            elif y in (6, 8):
                col = TEAL_HI if ((x + y * 2) % 4 != 0) else PAT_MD
            else:
                col = WHT if (x in (3, 4, 13, 14, 24, 25)) else (LAV_LT if x % 6 == 0 else TEAL_HI)
            cv.px(x, y, col)

    # 3. Front stone flume parapet coping & dentil cornice (`y=10..14, x=0..31`)
    cv.hline(0, 31, 10, WHT)
    cv.hline(0, 31, 11, MB_HI)
    cv.hline(0, 31, 12, LM_BUFF)
    for dx in range(1, 31, 4):
        cv.px(dx, 12, LM_DK)
        cv.px(dx + 1, 12, WHT)
    cv.hline(0, 31, 13, LM_DK)
    cv.hline(0, 31, 14, I0)

    # 4. Rusticated Limestone Spandrels & Piers (`y=15..47, x=0..31`)
    for y in range(15, 48):
        hj = (y % 5 == 0)
        stag = 4 if ((y // 5) % 2 == 1) else 0
        for x in range(32):
            vj = ((x + stag) % 8 == 0)
            if y >= 46:
                col = I0 if y == 47 else I3
            elif hj or vj:
                col = LM_DK
            elif y % 5 == 1:
                col = MB_HI if x < 16 else ALB
            else:
                col = MB_B if (x + y) % 2 == 0 else LM_BUFF
            cv.px(x, y, col)

    # 5. Carved Semicircular Aqueduct Arch (`cx=15.5, cy=25.0`) + Open Passageway!
    acx, acy = 15.5, 25.0
    for y in range(15, 48):
        for x in range(4, 28):
            dx = x - acx
            dy = y - acy
            if y <= 25:
                r = math.hypot(dx, dy * 1.05)
                in_open = r < 8.2
                in_ring = 8.2 <= r <= 11.2
            else:
                in_open = abs(dx) < 8.2
                in_ring = 8.2 <= abs(dx) <= 10.8

            if in_ring:
                if y <= 25:
                    ang = math.atan2(-dy, dx)
                    seg = int(round(ang * 7.0 / math.pi))
                    if abs(dx) <= 1.5 and y <= 18:
                        col = WHT if dx <= 0 else MB_HI  # proud stone keystone
                    elif seg % 2 == 0:
                        col = MB_HI if dx < 0 else LM_MID
                    else:
                        col = ALB if dx < 0 else I7
                    if r >= 10.6:
                        col = LM_DK
                    elif r <= 8.8:
                        col = I1
                else:
                    if y == 26:
                        col = WHT  # pier impost cap
                    elif y == 27:
                        col = I1
                    elif y == 47:
                        col = I0
                    elif y % 5 == 0:
                        col = I2
                    elif dx < 0:
                        col = I5 if abs(dx) < 9.2 else MB_LT
                    else:
                        col = WHT if abs(dx) < 9.2 else LM_MID
                cv.px(x, y, col)
            elif in_open:
                soffit_y = int(round(22.5 - 0.06 * (dx * dx)))
                if y <= soffit_y:
                    cv.px(x, y, NV0 if y < soffit_y - 1 else I1)
                elif dx < -6.2:
                    # 2px inner west pier depth in 3/4 view!
                    cv.px(x, y, I0 if y == 47 else (I2 if y % 5 != 0 else I0))
                else:
                    cv.clear_px(x, y)

    return cv.to_image()


def make_c40_pediment_civic_obelisk_4x4() -> Image.Image:
    """`c40_pediment_civic_obelisk_4x4` (`4x4`, `64x64`): soaring civic obelisk & classical pediment."""
    cv = GridCanvas(4, 4)

    # 1. Sculpted Classical Limestone Pediment (`x=2..61, y=44..62`) — gentle architectural pitch!
    for y in range(44, 59):
        span = int(round((y - 43) * 1.95))  # reaches half-width 29 at y=58
        x0, x1 = max(2, 31 - span), min(61, 32 + span)
        for x in range(x0, x1 + 1):
            dist_edge = min(x - x0, x1 - x)
            if dist_edge == 0:
                col = WHT if x <= 32 else ALB
            elif dist_edge == 1:
                col = MB_HI if x <= 32 else LM_BUFF
            elif dist_edge == 2:
                col = LM_DK
            else:
                col = LM_MID if x > 32 else MB_A
            cv.px(x, y, col)

    # Gilded Sunburst & Laurel Relief inside Tympanum (`x=22..41, y=49..57`)
    for rx, ry in ((25, 55), (27, 53), (29, 52), (34, 52), (36, 53), (38, 55)):
        cv.px(rx, ry, G_HI if rx < 32 else G_GOLD)
    cv.rect(30, 53, 33, 56, G_GOLD)
    cv.px(31, 54, WHT)

    # Horizontal Classical Cornice & Dentil Bed-Moulding (`x=2..61, y=58..62`) + Corner Acroteria Urns
    cv.hline(2, 61, 58, WHT)
    cv.hline(2, 61, 59, MB_HI)
    for dx in range(4, 60, 3):
        cv.px(dx, 60, LM_DK)
        cv.px(dx + 1, 60, ALB)
    cv.hline(2, 61, 61, I1)
    cv.hline(3, 61, 62, I0)
    for ux in (4, 56):
        cv.hline(ux + 1, ux + 2, 52, G_HI)
        cv.rect(ux, 53, ux + 3, 55, G_GOLD)
        cv.px(ux, 53, WHT)
        cv.px(ux + 3, 55, BRONZE_SH)
        cv.hline(ux + 1, ux + 2, 56, ALB)
        cv.hline(ux, ux + 3, 57, WHT)

    # 2. Tall Soaring Tapered Alabaster & Gilt Civic Obelisk (`x=24..39, y=2..49`)!
    #    Gilded Electrum Pyramidion Apex (`y=2..8`)
    for y in range(2, 9):
        hw = (y - 2) // 2 + 1  # 1..4
        xl, xr = 32 - hw, 31 + hw
        for x in range(xl, xr + 1):
            col = WHT if x == xl else (G_HI if x <= 31 else (G_GOLD if x < xr else BRONZE_SH))
            cv.px(x, y, col)
    cv.hline(28, 35, 9, BRONZE_SH)

    # Tapered 3/4 Monolithic Obelisk Shaft (`y=10..44`, sunlit west face `x<=31`, shaded east face `x>=32`)
    for y in range(10, 45):
        hw = 4 if y < 22 else (5 if y < 35 else 6)
        xl, xr = 32 - hw, 31 + hw
        for x in range(xl, xr + 1):
            if x == xl:
                col = WHT
            elif x < 31:
                col = MB_HI if (y % 5 != 0) else ALB
            elif x == 31:
                col = WHT  # crisp central 3/4 arris ridge!
            elif x < xr:
                col = LM_BUFF if x == 32 else LM_MOR
            else:
                col = I2
            cv.px(x, y, col)
        if y in (13, 17, 21, 25, 29, 33, 37):
            cv.px(29, y, G_GOLD)
            cv.px(30, y, BRONZE_SH)

    # Stepped Obelisk Socle & Bronze Collar Plinth (`x=24..39, y=45..49`)
    cv.hline(25, 38, 45, G_HI)
    cv.rect(24, 46, 39, 48, ALB)
    cv.vline(24, 46, 48, WHT)
    cv.vline(39, 46, 48, I1)
    cv.hline(24, 39, 49, I1)

    return cv.to_image()


def make_c40_bridge_covered_span_4x4() -> Image.Image:
    """`c40_bridge_covered_span_4x4` (`4x4`, `64x64`): covered bridge timber-and-slate gallery span.

    Top (`y=2..17`): cohesive blue-slate 3/4 ridge roof with horizontal cap & eave drip shadow.
    Middle (`y=18..38`): warm half-timbered covered gallery with 4 glowing amber casement windows.
    Bottom (`y=39..63`): stone & heavy-oak corbelled bridge arch leaving `x=11..52, y=45..63` 100% open air!
    """
    cv = GridCanvas(4, 4)

    # 1. Cohesive Blue-Slate 3/4 Gallery Roof (`x=0..63, y=2..17`) — `y=0..1` sky stays transparent!
    cv.hline(0, 63, 2, I8)       # sunlit lead/slate ridge roll
    cv.hline(0, 63, 3, I5)
    cv.hline(0, 63, 4, SL_DK)
    for y in range(5, 16):
        shingle_row = (y - 5) // 3
        stag = 4 if (shingle_row % 2 == 1) else 0
        for x in range(64):
            if (y - 5) % 3 == 2:
                col = SL_DK if ((x + stag) % 8 != 0) else NV0
            elif (x + stag) % 8 == 0:
                col = SL_DK
            else:
                col = I5 if y < 9 else (I3 if (x + y) % 3 != 0 else PAT_MD)
            cv.px(x, y, col)
    # Crisp slate eave fascia & deep soffit shadow (`y=16..18`)
    cv.hline(0, 63, 16, I7)
    cv.hline(0, 63, 17, W2)
    cv.hline(0, 63, 18, W0)

    # 2. Half-Timbered Covered Bridge Gallery (`x=0..63, y=19..36`)
    for y in range(19, 37):
        for x in range(64):
            # Vertical seasoned-oak posts at `x=0..2, 15..16, 31..32, 47..48, 61..63` + rails `y=19..20, 34..36`
            is_post = x in (0, 1, 2, 15, 16, 31, 32, 47, 48, 61, 62, 63)
            is_rail = y in (19, 20, 31, 35, 36)
            if y == 36:
                col = W0
            elif is_post or is_rail:
                col = W5 if (y == 19 or x in (1, 15, 31, 47, 61)) else (W3 if y != 35 else W1)
            else:
                # Warm lime-plaster infill + subtle diagonal oak knee-braces (`y=32..34`)
                brace = (y >= 32) and ((x % 16) in (3 + (y - 32), 4 + (y - 32), 12 - (y - 32), 13 - (y - 32)))
                if brace:
                    col = W4
                else:
                    col = MB_HI if (x + y) % 4 != 0 else MB_B
            cv.px(x, y, col)

    # 4 Warm-Lit Leaded Gallery Windows (`x=5..12, 20..27, 36..43, 51..58`, `y=22..30`)
    for wx0 in (5, 20, 36, 51):
        cv.rect(wx0, 22, wx0 + 7, 30, W1)
        for py in range(23, 30):
            for px in range(wx0 + 1, wx0 + 7):
                if px in (wx0 + 3, wx0 + 4) and py == 26:
                    col = W2
                elif px == wx0 + 3 or py == 26:
                    col = W3
                elif py <= 25:
                    col = WHT if (px == wx0 + 1 and py == 23) else G_HI
                else:
                    col = G_GOLD if (px + py) % 2 == 0 else AMBER
                cv.px(px, py, col)
        cv.hline(wx0 - 1, wx0 + 8, 30, W5)

    # 3. Moulded Oak Deck Girder & Corbelled Stone/Timber Bridge Arch (`y=37..63`)
    cv.hline(0, 63, 37, LM_BUFF)
    cv.hline(0, 63, 38, LM_MID)
    cv.hline(0, 63, 39, I1)

    acx = 31.5
    for y in range(40, 64):
        for x in range(64):
            dx = abs(x - acx)
            # Graceful segmental bridge arch rising from abutments (`x=0..9` & `x=54..63`) to crown `y=43`
            arch_ceil = 43.0 + 0.042 * (dx * dx)
            if dx >= 23.0:
                # Dressed stone & oak corbelled bridge abutments hugging adjacent tower walls (`x=0..8`, `x=55..63`)
                if (x <= 8 and y - 40 > (9 - x) * 3) or (x >= 55 and y - 40 > (x - 54) * 3):
                    continue  # stepped corbel profile tapering into tower wall!
                col = ALB if x < 32 else LM_MID
                if y % 4 == 0:
                    col = I2
                elif x in (8, 55):
                    col = I1
                cv.px(x, y, col)
            elif y <= int(round(arch_ceil)):
                # Heavy oak-ribbed bridge arch soffit + underside shadow!
                if y >= int(round(arch_ceil)) - 1:
                    col = W5 if x < 32 else W3  # curved oak arch rib!
                else:
                    col = W0 if y < 42 else W2
                cv.px(x, y, col)
            # Everything below `arch_ceil` in `x=9..54` stays 100% transparent (`alpha=0`)!

    return cv.to_image()


def make_c40_column_torch_brazier_1x3() -> Image.Image:
    """`c40_column_torch_brazier_1x3` (`1x3`, `16x48`): ceremonial fluted stone & bronze torch brazier column."""
    cv = GridCanvas(1, 3)

    # 1. Roaring Ceremonial Golden-Amber & Crimson Watch-Fire (`y=1..10, x=3..12`)
    flame_rows = [
        (1, [(8, G_HI)]),
        (2, [(7, WHT), (8, G_HI), (9, FLAME_OR)]),
        (3, [(6, G_HI), (7, WHT), (8, G_HI), (9, G_GOLD), (10, FLAME_RD)]),
        (4, [(5, G_GOLD), (6, G_HI), (7, WHT), (8, G_HI), (9, G_GOLD), (10, FLAME_OR)]),
        (5, [(4, FLAME_OR), (5, G_GOLD), (6, WHT), (7, WHT), (8, G_HI), (9, AMBER), (10, FLAME_RD), (11, R_LT)]),
        (6, [(4, FLAME_RD), (5, FLAME_OR), (6, G_HI), (7, WHT), (8, G_GOLD), (9, FLAME_OR), (10, R_MD), (11, R_DK)]),
        (7, [(3, R_LT), (4, FLAME_OR), (5, G_GOLD), (6, G_HI), (7, WHT), (8, G_GOLD), (9, AMBER), (10, FLAME_RD), (11, R_MD)]),
        (8, [(4, R_MD), (5, AMBER), (6, G_GOLD), (7, G_HI), (8, G_GOLD), (9, FLAME_OR), (10, R_MD), (11, I0)]),
        (9, [(4, W1), (5, FLAME_RD), (6, AMBER), (7, G_GOLD), (8, AMBER), (9, R_MD), (10, I0)]),
    ]
    for fy, pts in flame_rows:
        for fx, fc in pts:
            cv.px(fx, fy, fc)

    # 2. Flared Cast-Bronze & Wrought-Iron Ceremonial Brazier Cauldron (`y=10..15, x=2..13`)
    cv.hline(2, 13, 10, G_HI)
    cv.hline(8, 13, 10, G_GOLD)
    cv.hline(2, 13, 11, I0)
    for gx in (4, 6, 8, 10):
        cv.px(gx, 11, R_VIV if gx in (4, 10) else G_GOLD)  # glowing embers between basket ribs!
    cv.rect(3, 12, 12, 13, I1)
    cv.px(3, 12, I6)
    cv.px(5, 12, BRASS)
    cv.px(9, 12, BRONZE)
    cv.hline(4, 11, 14, G_GOLD)
    cv.hline(5, 10, 15, BRONZE_SH)

    # 3. Tall Fluted Alabaster Column Shaft with Gilded Laurel Collars (`y=16..38, x=4..11`)
    cv.hline(3, 12, 16, WHT)
    cv.hline(3, 12, 17, LM_MID)
    for y in range(18, 39):
        if y in (24, 31):
            # Gilded bronze laurel collar rings!
            cv.hline(4, 11, y, G_HI)
            cv.px(10, y, G_GOLD)
            cv.px(11, y, BRONZE_SH)
        else:
            cv.px(4, y, WHT)
            cv.px(5, y, MB_HI)
            cv.px(6, y, LM_MOR)  # flute
            cv.px(7, y, WHT)
            cv.px(8, y, ALB)
            cv.px(9, y, LM_MOR)  # flute
            cv.px(10, y, LM_MID)
            cv.px(11, y, I2)

    # 4. Stepped Square Ceremonial Pedestal Plinth (`y=39..45, x=2..13`) + Ground Shadow (`y=46`)
    cv.hline(3, 12, 39, WHT)
    cv.hline(3, 12, 40, MB_B)
    cv.rect(3, 41, 12, 43, ALB)
    cv.vline(3, 41, 43, WHT)
    cv.vline(12, 41, 43, I2)
    cv.rect(6, 41, 9, 43, G_GOLD)
    cv.px(7, 42, WHT)
    cv.hline(2, 13, 44, WHT)
    cv.px(13, 44, I5)
    cv.hline(2, 13, 45, I4)
    cv.px(13, 45, I0)
    cv.hline(3, 14, 46, SHD0)

    return cv.to_overlay_image()


def make_c40_harbour_chain_capstan_2x2() -> Image.Image:
    """`c40_harbour_chain_capstan_2x2` (`2x2`, `32x32`): fortified harbour boom-chain capstan & hawse."""
    cv = GridCanvas(2, 2)

    # 1. Heavy Bolted Granite Chain-Hawse Wall Arch (`x=2..16, y=3..24`)
    cv.rect(3, 4, 15, 23, I4)
    cv.hline(3, 15, 4, WHT)
    cv.hline(3, 15, 5, I8)
    cv.vline(3, 4, 23, I8)
    cv.vline(15, 4, 23, I1)
    # Dark arched chain-hawse tunnel opening (`x=6..12, y=8..22`)
    cv.rect(6, 9, 12, 22, NV0)
    cv.hline(7, 11, 8, NV0)
    # Riveted iron collar around hawse (`x=5..13, y=7..9`)
    cv.hline(6, 12, 7, I7)
    cv.vline(5, 8, 22, I6)
    cv.vline(13, 8, 22, I1)

    # 2. Geared Wrought-Iron Boom-Chain Drum & Capstan (`x=14..29, y=9..27`)
    #    Top capstan wheel & brass cap (`x=17..27, y=8..12`)
    cv.hline(19, 25, 8, G_HI)
    cv.rect(17, 9, 27, 11, W5)
    cv.hline(16, 28, 10, WHT)   # protruding oak/steel capstan bars!
    cv.px(16, 10, G_HI)
    cv.px(28, 10, G_GOLD)
    cv.hline(17, 27, 12, I0)

    # Heavy iron drum wound with thick steel chain coils (`x=18..26, y=13..23`)
    for y in range(13, 24):
        for x in range(18, 27):
            if y % 2 == 1:
                # Raised steel chain links wrapped around drum!
                col = WHT if x == 19 else (I8 if x <= 21 else (I6 if x <= 24 else I2))
            else:
                col = I2 if x <= 22 else I0
            cv.px(x, y, col)

    # Ratchet gear teeth at drum base (`x=16..28, y=24..25`)
    for x in range(16, 29):
        cv.px(x, 24, I8 if x % 2 == 0 else I1)
        cv.px(x, 25, I2)

    # 3. Heavy Harbour Boom-Chain Links Diagonal Span (`(9, 14)` -> `(18, 18)`)!
    chain_pts = [(9, 13), (10, 14), (11, 14), (12, 15), (13, 16), (14, 16), (15, 17), (16, 17), (17, 18)]
    for idx, (cx, cy) in enumerate(chain_pts):
        cv.px(cx, cy, WHT if idx % 2 == 0 else I7)
        cv.px(cx, cy + 1, I5 if idx % 2 == 0 else I1)
        cv.px(cx, cy + 2, I0)

    # 4. Moulded Granite Bollard Plinth (`x=2..29, y=26..29`) + Ground Shadow (`y=30`)
    cv.hline(2, 29, 26, ALB)
    cv.rect(2, 27, 29, 28, I6)
    cv.hline(2, 29, 29, I1)
    cv.hline(3, 30, 30, SHD0)

    return cv.to_overlay_image()


def author_c40_parts() -> list[Path]:
    """Generate and strictly verify all 9 `c40_*` modular parts (`pv=0`, `av=0`, `#000000=0`)."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    for stale in PARTS_DIR.glob("*.png"):
        stale.unlink()

    specs: list[tuple[str, Image.Image, bool]] = [
        ("c40_triumphal_arch_vault_4x4.png", make_c40_triumphal_arch_vault_4x4(), True),
        ("c40_clocktower_grand_face_4x3.png", make_c40_clocktower_grand_face_4x3(), False),
        ("c40_crest_city_gate_2x2.png", make_c40_crest_city_gate_2x2(), False),
        ("c40_cupola_bronze_bell_4x3.png", make_c40_cupola_bronze_bell_4x3(), False),
        ("c40_aqueduct_arch_pier_2x3.png", make_c40_aqueduct_arch_pier_2x3(), True),
        ("c40_pediment_civic_obelisk_4x4.png", make_c40_pediment_civic_obelisk_4x4(), False),
        ("c40_bridge_covered_span_4x4.png", make_c40_bridge_covered_span_4x4(), True),
        ("c40_column_torch_brazier_1x3.png", make_c40_column_torch_brazier_1x3(), False),
        ("c40_harbour_chain_capstan_2x2.png", make_c40_harbour_chain_capstan_2x2(), False),
    ]
    saved: list[Path] = []
    for fname, im, chk_dark in specs:
        saved.append(save_verified_part(im, PARTS_DIR / fname, check_dark0=chk_dark))
    return saved


# =============================================================================
# PART B — FLAT-ROOF & EAVE HELPERS + 10 LANDMARK GATES, PAVILIONS & BRIDGES
# =============================================================================


def _stone_parapet_deck(
    x0: int,
    y_north: int,
    w: int,
    deck_rows: int,
    deck_variants: list[str],
    *,
    west_parapet: bool = True,
    east_parapet: bool = True,
) -> list[dict[str, Any]]:
    """Stamp a stone-parapet flat-roof volume (`x0..x0+w-1`, `y_north..y_north+deck_rows`)."""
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
    """Stamp a sculpted white-marble balustrade flat roof (`c19_parapet_marble_n` & `c19_parapet_marble_s`)."""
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


def _slate_eave_span(x0: int, y: int, w: int, *, right_cap: bool = True) -> list[dict[str, Any]]:
    end_mid = x0 + w - 1 if right_cap else x0 + w
    out = [
        {"part": "c11_slate_eave_mA" if (cx - x0) % 2 == 0 else "c11_slate_eave_mB", "x": cx, "y": y}
        for cx in range(x0, end_mid)
    ]
    if right_cap:
        out.append({"part": "c11_slate_eave_r", "x": x0 + w - 1, "y": y})
    return out


def build_10_bridges_gates_monuments() -> list[dict[str, Any]]:
    marble_slabs = ["c19_slab_marble_coffer_1x1", "c11_slab_stone_a"]
    stone_slabs = ["c11_slab_stone_a", "c11_slab_stone_b"]
    slate_slabs = ["c11_slab_slate_a", "c11_slab_slate_b"]
    copper_slabs = ["c12_roof_copper_flat_a", "c12_roof_copper_flat_b"]
    flemish_slabs = ["c23_slab_flemish_brick_a", "c23_slab_flemish_brick_b"]
    fort_slabs = ["c21_slab_fort_stone_a", "c21_slab_fort_stone_b"]

    buildings: list[dict[str, Any]] = []

    # =========================================================================
    # 1. `c40_grand_triumphal_gatehouse` — 대도시 개선문 성문청사 (14x10, large, castle)
    #    [Featured GIF index = 0]
    #    - Central Recessed 6w Monumental Limestone Triumphal Arch (`x=4..9, y=0..8`, baseline `y=8`!)
    #      featuring `c40_triumphal_arch_vault_4x4`, `c40_crest_city_gate_2x2` & victory fire-urns!
    #    - Flanking Left (`x=0..3`) & Right (`x=10..13`) +1-tile Forward Guard Wings (`y=2..9`, baseline `y=9`!)
    # =========================================================================
    st_01: list[dict[str, Any]] = [
        # --- Central Recessed 6w Monumental Triumphal Arch (`x=4..9, y=0..8`, baseline `y=8`!) ---
        *_marble_parapet_deck(4, 1, 6, 2, marble_slabs),
        {"part": "c19_roof_temple_brazier_1x2", "x": 4, "y": 0},
        {"part": "c40_crest_city_gate_2x2", "x": 6, "y": 2},
        {"part": "c19_roof_temple_brazier_1x2", "x": 9, "y": 0},
        {
            "macro": "band_span",
            "x": 4, "y": 4, "w": 6,
            "left": "ge_band_stone_l", "mids": ["ge_band_stone_m"], "right": "ge_band_stone_r",
        },
        # Outer triumphal piers (`x=4` & `x=9`, `y=5..8`) + `c40_triumphal_arch_vault_4x4` (`x=5..8, y=5..8`)
        {"part": "ge_wall_stone_mA", "x": 4, "y": 5},
        {"part": "ge_wall_stone_mB", "x": 9, "y": 5},
        {"part": "ge_wall_plinth_m", "x": 4, "y": 7},
        {"part": "ge_wall_plinth_m", "x": 9, "y": 7},
        {"part": "c20_banner_royal_1x2", "x": 4, "y": 5},
        {"part": "c20_banner_royal_1x2", "x": 9, "y": 5},
        {"part": "c40_triumphal_arch_vault_4x4", "x": 5, "y": 5},

        # Vertical AO shadow seams cast by +1-tile forward flanking guard wings onto recessed central arch!
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 7},
        {"part": "c12_ao_seam_left_1x3", "x": 9, "y": 4},
        {"part": "c12_ao_seam_left_1x3", "x": 9, "y": 6},

        # --- Left Projecting (+1 tile SOUTH to `y=9`!) 4w West Guard Wing (`x=0..3, y=2..9`) ---
        *_stone_parapet_deck(0, 2, 4, 2, stone_slabs),
        {"part": "c21_roof_flagpole_1x2", "x": 1, "y": 1},
        {
            "macro": "wall_span",
            "x": 0, "y": 5, "w": 4,
            "left": "ge_wall_stone_l", "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"], "right": "ge_wall_stone_r",
        },
        {"part": "sl_win_lancet_pair_2w", "x": 1, "y": 5},
        {
            "macro": "band_span",
            "x": 0, "y": 7, "w": 4,
            "left": "ge_band_stone_l", "mids": ["ge_band_stone_m"], "right": "ge_band_stone_r",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 8, "w": 4,
            "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r",
        },
        {"part": "c09_banner_shield_1x2", "x": 0, "y": 8},
        {"part": "c09_win_prison_bars_2w", "x": 1, "y": 8},
        {"part": "addon_lantern_lit", "x": 3, "y": 8},

        # --- Right Projecting (+1 tile SOUTH to `y=9`!) 4w East Gatehouse Wing (`x=10..13, y=2..9`) ---
        *_stone_parapet_deck(10, 2, 4, 2, stone_slabs),
        {"part": "c21_roof_flagpole_1x2", "x": 12, "y": 1},
        {
            "macro": "wall_span",
            "x": 10, "y": 5, "w": 4,
            "left": "ge_wall_stone_l", "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"], "right": "ge_wall_stone_r",
        },
        {"part": "sl_win_lancet_pair_2w", "x": 11, "y": 5},
        {
            "macro": "band_span",
            "x": 10, "y": 7, "w": 4,
            "left": "ge_band_stone_l", "mids": ["ge_band_stone_m"], "right": "ge_band_stone_r",
        },
        {
            "macro": "wall_span",
            "x": 10, "y": 8, "w": 4,
            "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r",
        },
        {"part": "c09_sign_guard_crest_1x1", "x": 10, "y": 8},
        {"part": "cavity_arch_2x2", "x": 11, "y": 8},
        {"part": "c09_banner_shield_1x2", "x": 13, "y": 8},
    ]
    buildings.append({
        "id": "c40_grand_triumphal_gatehouse",
        "name": "대도시 개선문 성문청사",
        "enName": "Grand City Triumphal Gatehouse",
        "description": "성벽 왕관 문장 종석과 성화 단지가 솟은 웅장한 백석 개선문 아치 양옆으로, 1칸 전진 돌출한 쌍둥이 수비대 익랑이 입체적인 성문 광장을 이루는 대도시 정문 청사.",
        "cat": "castle",
        "interior": ["guard_room", "great_hall"],
        "tags": [
            *COMMON_MONUMENT_TAGS,
            "개선문", "대성문", "도시정문", "수비대", "문장아치", "검문소", "왕도정문",
            "triumphal-arch", "city-gate", "gatehouse", "castle", "guardhouse", "victory-arch",
        ],
        "width": 14,
        "height": 10,
        "stamps": st_01,
        "doorEvents": [{
            "x": 11, "y": 8, "w": 2, "h": 2,
            "cavity": "cavity_arch_2x2",
            "doorClosed": "door_arch_iron_f0",
            "doorStrip": "door_arch_iron_strip",
        }],
    })

    # =========================================================================
    # 2. `c40_town_square_clocktower` — 중앙광장 시계탑 파빌리온 (6x11, medium, town)
    #    Crisp 6x11 stepped limestone clocktower:
    #      - Top 4w `c40_cupola_bronze_bell_4x3` (`x=1..4, y=0..2`)
    #      - Middle 4w `c40_clocktower_grand_face_4x3` + shaft (`x=1..4, y=3..7`)
    #      - Recessed 6w Flanking Buttress Plinths (`x=0` & `x=5`, `y=6..9`, baseline `y=9`!)
    #      - Forward (+1 tile SOUTH to `y=10`!) 4w Base Guardroom Pavilion (`x=1..4, y=8..10`)
    # =========================================================================
    st_02: list[dict[str, Any]] = [
        # --- Recessed 6w Lateral Stepped Plinth Buttresses (`x=0..5, y=6..9`, baseline `y=9`!) ---
        *_stone_parapet_deck(0, 6, 6, 1, stone_slabs),
        {
            "macro": "wall_span",
            "x": 0, "y": 8, "w": 6,
            "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r",
        },
        {"part": "tw_win_arrow_slit_1w", "x": 0, "y": 8},
        {"part": "tw_win_arrow_slit_1w", "x": 5, "y": 8},
        # Vertical AO shadow seams flanking the forward 4w base pavilion (`x=0` & `x=5`)
        {"part": "c12_ao_seam_left_1x3", "x": 0, "y": 7},
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 8},

        # --- Central Stepped 4w Limestone Clocktower Shaft & Bronze Bell Cupola (`x=1..4, y=0..7`) ---
        *_stone_parapet_deck(1, 1, 4, 1, stone_slabs),
        {
            "macro": "wall_span",
            "x": 1, "y": 3, "w": 4,
            "left": "ge_wall_stone_l", "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"], "right": "ge_wall_stone_r",
        },
        {
            "macro": "wall_span",
            "x": 1, "y": 5, "w": 4,
            "left": "ge_wall_stone_l", "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"], "right": "ge_wall_stone_r",
        },
        {"part": "c40_clocktower_grand_face_4x3", "x": 1, "y": 3},
        {"part": "c40_cupola_bronze_bell_4x3", "x": 1, "y": 0},
        {"part": "sl_win_lancet_pair_2w", "x": 2, "y": 6},

        # --- Forward (+1 tile SOUTH to `y=10`!) 4w Base Guardroom Pavilion (`x=1..4, y=8..10`) ---
        *_slate_eave_span(1, 8, 4, right_cap=True),
        {
            "macro": "wall_span",
            "x": 1, "y": 9, "w": 4,
            "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r",
        },
        {"part": "addon_lantern_lit", "x": 1, "y": 9},
        {"part": "cavity_arch_2x2", "x": 2, "y": 9},
        {"part": "c19_sign_scales_law_1x1", "x": 4, "y": 9},
    ]
    buildings.append({
        "id": "c40_town_square_clocktower",
        "name": "중앙광장 시계탑 파빌리온",
        "enName": "Town Square Clocktower Pavilion",
        "description": "청동 종각 큐폴라와 황금 천문 4면 시계판이 솟은 날렵한 석조 시계탑 하단으로, 측면 부벽보다 1칸 전진한 경비 파빌리온 출입구가 광장을 굽어보는 6x11 랜드마크 시계탑.",
        "cat": "town",
        "interior": ["waiting_room", "guard_room"],
        "tags": [
            *COMMON_MONUMENT_TAGS,
            "시계탑", "광장시계탑", "종탑", "차임벨", "파빌리온", "중앙광장", "시보탑",
            "clocktower", "clock-tower", "bell-tower", "belfry", "town-square", "timekeeper",
        ],
        "width": 6,
        "height": 11,
        "stamps": st_02,
        "doorEvents": [{
            "x": 2, "y": 9, "w": 2, "h": 2,
            "cavity": "cavity_arch_2x2",
            "doorClosed": "door_arch_iron_f0",
            "doorStrip": "door_arch_iron_strip",
        }],
    })

    # =========================================================================
    # 3. `c40_skybridge_twin_shop_gallery` — 공중회랑 쌍둥이 상점가 (15x10, large, town)
    #    - Left Forward (+1 tile SOUTH to `y=9`!) 5w Flat-Roof Tailor & Merchant Tower (`x=0..4, y=1..9`)
    #    - Elevated Covered Timber-and-Slate Skybridge (`c40_bridge_covered_span_4x4` at `x=5..8, y=2..5`)
    #      with 100% open walkable street archway underneath (`x=5..8, y=6..9`!)
    #    - Right Recessed (`y=0..8`, baseline `y=8`!) 6w Stepped Book & Curio Gallery Tower (`x=9..14`)
    # =========================================================================
    st_03: list[dict[str, Any]] = [
        # Quoin shadow backings where `tc_wall_*` meets bridge abutments
        {"part": "bg_wall_slate1f_mA", "x": 0, "y": 5},
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 5},
        {"part": "bg_wall_slate1f_mA", "x": 9, "y": 4},
        {"part": "bg_wall_slate1f_mA", "x": 14, "y": 4},

        # --- Left Forward (+1 tile SOUTH, baseline `y=9`!) 5w Merchant Tower (`x=0..4, y=1..9`) ---
        *_stone_parapet_deck(0, 1, 5, 2, slate_slabs),
        {"part": "c11_roof_skylight_2x1", "x": 1, "y": 2},
        {"part": "c23_roof_gondola_hoist_2x1", "x": 2, "y": 3},
        *_slate_eave_span(0, 4, 5, right_cap=True),
        {
            "macro": "wall_span",
            "x": 0, "y": 5, "w": 5,
            "left": "tc_wall_timber2f_l",
            "mids": ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB"],
            "right": "tc_wall_timber2f_r",
        },
        {"part": "tc_win_oriel_bay_2w", "x": 1, "y": 5},
        {
            "macro": "band_span",
            "x": 0, "y": 7, "w": 5,
            "left": "tc_band_oak_l", "mids": ["tc_band_oak_m"], "right": "tc_band_oak_r",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 8, "w": 5,
            "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r",
        },
        {"part": "c02_sign_tailor_1x1", "x": 0, "y": 8},
        {"part": "c02_win_tailor_display_2w", "x": 1, "y": 8},
        {"part": "cavity_double_2x2", "x": 3, "y": 8},

        # --- Right Recessed (`baseline y=8`!) 6w Stepped Merchant & Scholar Tower (`x=9..14, y=0..8`) ---
        *_stone_parapet_deck(9, 0, 6, 2, slate_slabs),
        {"part": "c12_roof_lantern_cupola_2x2", "x": 11, "y": 0},
        *_slate_eave_span(9, 3, 6, right_cap=True),
        {
            "macro": "wall_span",
            "x": 9, "y": 4, "w": 6,
            "left": "tc_wall_timber2f_l",
            "mids": ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB"],
            "right": "tc_wall_timber2f_r",
        },
        {"part": "tc_win_twin_post_lit_2w", "x": 10, "y": 4},
        {"part": "tc_win_casement_lit_1w", "x": 13, "y": 4},
        {
            "macro": "band_span",
            "x": 9, "y": 6, "w": 6,
            "left": "tc_band_oak_l", "mids": ["tc_band_oak_m"], "right": "tc_band_oak_r",
        },
        {
            "macro": "wall_span",
            "x": 9, "y": 7, "w": 6,
            "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r",
        },
        {"part": "c02_sign_bookshop_1x1", "x": 9, "y": 7},
        {"part": "cavity_single_1x2", "x": 10, "y": 7},
        {"part": "c02_win_book_display_2w", "x": 11, "y": 7},
        {"part": "addon_lantern_lit", "x": 13, "y": 7},
        {"part": "c02_addon_goods_crates_2x1", "x": 12, "y": 9},

        # --- Elevated Covered Timber-and-Slate Skybridge (`x=5..8, y=2..5`, open street `y=6..9`!) ---
        {"part": "c40_bridge_covered_span_4x4", "x": 5, "y": 2},
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 3},
        {"part": "c12_ao_seam_left_1x3", "x": 8, "y": 3},
    ]
    buildings.append({
        "id": "c40_skybridge_twin_shop_gallery",
        "name": "공중회랑 쌍둥이 상점가",
        "enName": "Skybridge Twin-Shop Gallery",
        "description": "단차가 다른 청석 평지붕 쌍둥이 상인 타워 2층을 목조·청석 지붕 공중회랑 다리가 가로지르고, 다리 아래로는 열린 거리 통로가 시원하게 관통하는 아케이드 상점 갤러리.",
        "cat": "town",
        "interior": ["shop", "study"],
        "tags": [
            *COMMON_MONUMENT_TAGS,
            "공중회랑", "스카이브릿지", "구름다리", "쌍둥이상점", "아케이드", "상점가", "교량상점",
            "skybridge", "covered-bridge", "twin-towers", "merchant-gallery", "shop", "arcade",
        ],
        "width": 15,
        "height": 10,
        "stamps": st_03,
        "doorEvents": [
            {
                "x": 3, "y": 8, "w": 2, "h": 2,
                "cavity": "cavity_double_2x2",
                "doorClosed": "door_tavern_double_f0",
                "doorStrip": "door_tavern_double_strip",
            },
            {
                "x": 10, "y": 7, "w": 1, "h": 2,
                "cavity": "cavity_single_1x2",
                "doorClosed": "door_oak_single_f0",
                "doorStrip": "door_oak_single_strip",
            },
        ],
    })

    # =========================================================================
    # 4. `c40_civic_belltower_crier_hall` — 시립 종각·포고문 회관 (12x10, large, town)
    #    - Left Forward (+1 tile SOUTH to `y=9`!) 4w Offset Bronze Bell-Cupola Tower (`x=0..3, y=0..9`)
    #    - Right Recessed (`baseline y=8`!) 8w Stepped Civic Town Crier Hall (`x=4..11, y=1..8`)
    #      lined with municipal edict & bounty notice boards and public bench!
    # =========================================================================
    st_04: list[dict[str, Any]] = [
        # --- Right Recessed (`baseline y=8`!) 8w Town Crier Civic Hall (`x=4..11, y=1..8`) ---
        *_stone_parapet_deck(4, 1, 8, 2, copper_slabs, west_parapet=False),
        {"part": "c21_roof_flagpole_1x2", "x": 5, "y": 0},
        {"part": "c17_roof_glass_lantern_3x2", "x": 7, "y": 1},
        {
            "macro": "wall_span",
            "x": 4, "y": 4, "w": 8,
            "left": "ge_wall_stone_mA",
            "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"],
            "right": "ge_wall_stone_r",
        },
        {"part": "cg_win_civic_council_2w", "x": 5, "y": 4},
        {"part": "cg_win_civic_council_2w", "x": 9, "y": 4},
        {
            "macro": "band_span",
            "x": 4, "y": 6, "w": 8,
            "left": "ge_band_stone_m", "mids": ["ge_band_stone_m"], "right": "ge_band_stone_r",
        },
        {
            "macro": "wall_span",
            "x": 4, "y": 7, "w": 8,
            "left": "ge_wall_plinth_m", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r",
        },
        # Municipal notice & proclamation boards + public crier plaza bench!
        {"part": "c07_addon_notice_board_2x1", "x": 5, "y": 7},
        {"part": "c28_addon_bounty_wall_2x1", "x": 8, "y": 7},
        {"part": "addon_lantern_lit", "x": 11, "y": 7},
        {"part": "c30_addon_playground_bench_2x1", "x": 9, "y": 9},

        # Vertical AO shadow seam cast by +1-tile forward left bell-tower onto recessed hall!
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 6},
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 7},

        # --- Left Forward (+1 tile SOUTH to `y=9`!) 4w Bronze Bell-Cupola Tower (`x=0..3, y=0..9`) ---
        *_stone_parapet_deck(0, 1, 4, 3, copper_slabs),
        {"part": "c40_cupola_bronze_bell_4x3", "x": 0, "y": 0},
        {
            "macro": "wall_span",
            "x": 0, "y": 5, "w": 4,
            "left": "ge_wall_stone_l", "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"], "right": "ge_wall_stone_r",
        },
        {"part": "c40_crest_city_gate_2x2", "x": 1, "y": 5},
        {
            "macro": "band_span",
            "x": 0, "y": 7, "w": 4,
            "left": "ge_band_stone_l", "mids": ["ge_band_stone_m"], "right": "ge_band_stone_r",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 8, "w": 4,
            "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r",
        },
        {"part": "c07_sign_post_horn_1x1", "x": 0, "y": 8},
        {"part": "cavity_arch_2x2", "x": 1, "y": 8},
        {"part": "addon_lantern_lit", "x": 3, "y": 8},
    ]
    buildings.append({
        "id": "c40_civic_belltower_crier_hall",
        "name": "시립 종각·포고문 회관",
        "enName": "Civic Bell-Tower & Town Crier Hall",
        "description": "시민들을 불러 모으는 청동 종각 파빌리온 탑이 좌측 전방으로 1칸 돌출되고, 단차 진 우측 동판 평지붕 회관 벽면에 왕실 포고문·의뢰 게시판이 늘어선 시립 포고 회관.",
        "cat": "town",
        "interior": ["great_hall", "waiting_room"],
        "tags": [
            *COMMON_MONUMENT_TAGS,
            "종각", "시립종루", "포고문회관", "게시판", "공고소", "시청별관", "타운크라이어",
            "bell-pavilion", "town-crier", "notice-board", "proclamation-hall", "civic-hall",
        ],
        "width": 12,
        "height": 10,
        "stamps": st_04,
        "doorEvents": [{
            "x": 1, "y": 8, "w": 2, "h": 2,
            "cavity": "cavity_arch_2x2",
            "doorClosed": "door_arch_iron_f0",
            "doorStrip": "door_arch_iron_strip",
        }],
    })

    # =========================================================================
    # 5. `c40_canal_bridge_customs_house` — 운하 교각 세관·통행료 초소 (13x9, large, town)
    #    - Left Recessed (`baseline y=7`!) 8w Arched Masonry Canal Bridge-House (`x=0..7, y=1..7`)
    #      with twin `c23_canal_arch_plinth_2x2` water arches & half-timbered 2F customs gallery!
    #    - Right Forward (+1 tile SOUTH to `y=8`!) 5w Cohesive-Slate Gable Toll Booth (`x=8..12, y=0..8`)!
    # =========================================================================
    st_05: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 0, "y": 3},
        {"part": "bg_wall_slate1f_mA", "x": 7, "y": 3},
        {"part": "bg_wall_slate1f_mA", "x": 8, "y": 5},
        {"part": "bg_wall_slate1f_mA", "x": 12, "y": 5},

        # --- Left Recessed (`baseline y=7`!) 8w Canal Bridge-House (`x=0..7, y=1..7`) ---
        *_stone_parapet_deck(0, 1, 8, 1, slate_slabs, east_parapet=True),
        {"part": "c11_roof_chimney_flat_1x2", "x": 1, "y": 0},
        {"part": "c23_roof_gondola_hoist_2x1", "x": 5, "y": 2},
        {
            "macro": "wall_span",
            "x": 0, "y": 3, "w": 8,
            "left": "tc_wall_timber2f_l",
            "mids": ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB"],
            "right": "tc_wall_timber2f_mA",
        },
        {"part": "tc_win_oriel_bay_2w", "x": 1, "y": 3},
        {"part": "tc_win_twin_post_lit_2w", "x": 5, "y": 3},
        {
            "macro": "band_span",
            "x": 0, "y": 5, "w": 8,
            "left": "tc_band_oak_l", "mids": ["tc_band_oak_m"], "right": "tc_band_oak_m",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 6, "w": 8,
            "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_m",
        },
        # Twin arched canal water passages (`x=1..2` & `x=5..6`, `y=6..7`) + central cutwater pier (`x=3..4`)
        {"part": "c23_canal_arch_plinth_2x2", "x": 1, "y": 6},
        {"part": "c23_quay_pier_wall_2x1", "x": 3, "y": 7},
        {"part": "c23_canal_arch_plinth_2x2", "x": 5, "y": 6},
        {"part": "addon_lantern_lit", "x": 3, "y": 6},
        {"part": "c23_addon_mooring_posts_2x1", "x": 5, "y": 8},

        # Vertical AO shadow seam cast by +1-tile forward right tollhouse onto bridge gallery!
        {"part": "c12_ao_seam_left_1x3", "x": 7, "y": 2},
        {"part": "c12_ao_seam_left_1x3", "x": 7, "y": 5},

        # --- Right Forward (+1 tile SOUTH to `y=8`!) 5w Slate-Gable Toll Booth (`x=8..12, y=0..8`) ---
        {"part": "nr_gable_cap_slate_5w", "x": 8, "y": 0},
        {"part": "nr_gable_front_slate_5w", "x": 8, "y": 2},
        {
            "macro": "wall_span",
            "x": 8, "y": 5, "w": 5,
            "left": "tc_wall_timber2f_l",
            "mids": ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB"],
            "right": "tc_wall_timber2f_r",
        },
        {"part": "tc_win_leaded_tavern_2w", "x": 9, "y": 5},
        {"part": "tc_win_casement_lit_1w", "x": 11, "y": 5},
        {
            "macro": "wall_span",
            "x": 8, "y": 7, "w": 5,
            "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r",
        },
        {"part": "c23_sign_toll_scale_1x1", "x": 8, "y": 7},
        {"part": "cavity_arch_2x2", "x": 9, "y": 7},
        {"part": "tc_win_casement_day_1w", "x": 11, "y": 7},
        {"part": "addon_lantern_lit", "x": 12, "y": 7},
    ]
    buildings.append({
        "id": "c40_canal_bridge_customs_house",
        "name": "운하 교각 세관·통행료 초소",
        "enName": "Canal Bridge-House & Toll Booth",
        "description": "쌍둥이 석조 아치 교각 위로 반목조 2층 세관 집무실이 물길을 가로질러 세워지고, 우측 전방에 1칸 돌출한 청석 박공 통행료 징수 초소가 수상·육상 관문을 지키는 교량가옥.",
        "cat": "town",
        "interior": ["waiting_room", "guard_room"],
        "tags": [
            *COMMON_MONUMENT_TAGS,
            "교량가옥", "운하다리", "세관", "통행료초소", "징수소", "다리위집", "수문다리",
            "bridge-house", "toll-booth", "customs-house", "canal-bridge", "water-arch",
        ],
        "width": 13,
        "height": 9,
        "stamps": st_05,
        "doorEvents": [{
            "x": 9, "y": 7, "w": 2, "h": 2,
            "cavity": "cavity_arch_2x2",
            "doorClosed": "door_arch_iron_f0",
            "doorStrip": "door_arch_iron_strip",
        }],
    })

    # =========================================================================
    # 6. `c40_memorial_rotunda_pavilion` — 영웅 기념 원형 신전·파빌리온 (12x10, large, town)
    #    - Recessed 12w White-Marble Sanctuary Wings (`x=0..11, y=3..8`, baseline `y=8`!)
    #      crowned by 3/4 classical dome `cg_rotunda_library_dome_6w` (`x=3..8, y=0..3`) & fire-urns!
    #    - Forward (+1 tile SOUTH to `y=9`!) 6w Colonnaded Hero's Portico (`x=3..8, y=5..9`)
    #      flanked by twin `c40_column_torch_brazier_1x3` ceremonial torch columns!
    # =========================================================================
    st_06: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 3, "y": 7},
        {"part": "bg_wall_slate1f_mA", "x": 8, "y": 7},

        # --- Recessed 12w White-Marble Memorial Sanctuary (`x=0..11, y=3..8`, baseline `y=8`!) ---
        *_marble_parapet_deck(0, 3, 12, 2, marble_slabs),
        {"part": "cg_rotunda_library_dome_6w", "x": 3, "y": 0},
        {"part": "c19_roof_temple_brazier_1x2", "x": 1, "y": 2},
        {"part": "c19_roof_temple_brazier_1x2", "x": 10, "y": 2},
        {
            "macro": "band_span",
            "x": 0, "y": 6, "w": 12,
            "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 7, "w": 12,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "rs_win_stained_lancet", "x": 1, "y": 7},
        {"part": "rs_win_stained_lancet", "x": 9, "y": 7},
        {"part": "c17_addon_marble_statue_1x2", "x": 0, "y": 7},
        {"part": "c17_addon_marble_statue_1x2", "x": 11, "y": 7},

        # Vertical AO shadow seams + Twin Ceremonial Torch Brazier Columns (`x=2` & `x=9`)!
        {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 6},
        {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 7},
        {"part": "c40_column_torch_brazier_1x3", "x": 2, "y": 7},
        {"part": "c40_column_torch_brazier_1x3", "x": 9, "y": 7},

        # --- Forward (+1 tile SOUTH to `y=9`!) 6w Marble Colonnade Portico (`x=3..8, y=5..9`) ---
        *_marble_parapet_deck(3, 5, 6, 1, marble_slabs),
        {"part": "c08_crest_pediment_2x1", "x": 5, "y": 6},
        {
            "macro": "band_span",
            "x": 3, "y": 7, "w": 6,
            "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r",
        },
        {
            "macro": "wall_span",
            "x": 3, "y": 8, "w": 6,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "ge_portico_col_1x2", "x": 3, "y": 8},
        {"part": "ge_portico_col_1x2", "x": 4, "y": 8},
        {"part": "rm_cavity_marble_2x2", "x": 5, "y": 8},
        {"part": "ge_portico_col_1x2", "x": 7, "y": 8},
        {"part": "ge_portico_col_1x2", "x": 8, "y": 8},
    ]
    buildings.append({
        "id": "c40_memorial_rotunda_pavilion",
        "name": "영웅 기념 원형 신전·파빌리온",
        "enName": "Memorial Rotunda & Hero's Pavilion",
        "description": "고전 원형 돔이 얹힌 순백 대리석 성소 본당 앞으로 사주 열주 포티코가 1칸 돌출되고, 영웅 조각상과 한 쌍의 의장 횃불 기둥이 성화를 밝히는 기념 로툰다 파빌리온.",
        "cat": "town",
        "interior": ["chapel", "great_hall"],
        "tags": [
            *COMMON_MONUMENT_TAGS,
            "로툰다", "영웅기념관", "원형신전", "추모관", "성소", "열주파빌리온", "성화기둥",
            "rotunda", "memorial", "pantheon", "heros-pavilion", "sanctuary", "chapel",
        ],
        "width": 12,
        "height": 10,
        "stamps": st_06,
        "doorEvents": [{
            "x": 5, "y": 8, "w": 2, "h": 2,
            "cavity": "rm_cavity_marble_2x2",
            "doorClosed": "door_arch_iron_f0",
            "doorStrip": "door_arch_iron_strip",
        }],
    })

    # =========================================================================
    # 7. `c40_aqueduct_pumphouse_archway` — 수도교 수문 아치·시립 양수장 (14x9, large, town)
    #    - Left Recessed (`baseline y=7`!) 6w Triple-Arch Stone Aqueduct (`x=0..5, y=5..7`)
    #      built from three `c40_aqueduct_arch_pier_2x3` spans carrying live turquoise water!
    #    - Right Stepped (+1 tile SOUTH to `y=8`!) 8w Municipal Valve Tower & Pump Hall (`x=6..13, y=0..8`)!
    # =========================================================================
    st_07: list[dict[str, Any]] = [
        # --- Left Recessed (`baseline y=7`!) 6w Triple-Arch Limestone Aqueduct (`x=0..5, y=5..7`) ---
        {"part": "c40_aqueduct_arch_pier_2x3", "x": 0, "y": 5},
        {"part": "c40_aqueduct_arch_pier_2x3", "x": 2, "y": 5},
        {"part": "c40_aqueduct_arch_pier_2x3", "x": 4, "y": 5},
        # Vertical AO shadow seam at `x=5` cast by +1-tile forward valve house!
        {"part": "c12_ao_seam_left_1x3", "x": 5, "y": 5},

        # --- Right Lower Stepped 4w EastCistern Hall (`x=10..13, y=3..8`, baseline `y=8`) ---
        *_stone_parapet_deck(10, 3, 4, 2, stone_slabs, west_parapet=False),
        {"part": "c32_roof_water_wheel_pump_2x2", "x": 11, "y": 3},
        *_slate_eave_span(10, 6, 4, right_cap=True),
        {
            "macro": "wall_span",
            "x": 10, "y": 7, "w": 4,
            "left": "ge_wall_plinth_m", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 10, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 10, "y": 7},
        {"part": "sl_win_ashlar_lit_2w", "x": 11, "y": 7},

        # --- Center-Right Taller 4w Stepped Municipal Valve Tower (`x=6..9, y=0..8`, baseline `y=8`!) ---
        *_stone_parapet_deck(6, 1, 4, 2, stone_slabs),
        {"part": "c13_roof_water_tank_1x2", "x": 6, "y": 0},
        {"part": "c16_roof_gear_vent_2x2", "x": 7, "y": 0},
        {
            "macro": "wall_span",
            "x": 6, "y": 4, "w": 4,
            "left": "ge_wall_stone_l", "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"], "right": "ge_wall_stone_r",
        },
        {"part": "sl_win_lancet_pair_2w", "x": 7, "y": 4},
        {
            "macro": "band_span",
            "x": 6, "y": 6, "w": 4,
            "left": "ge_band_stone_l", "mids": ["ge_band_stone_m"], "right": "ge_band_stone_r",
        },
        {
            "macro": "wall_span",
            "x": 6, "y": 7, "w": 4,
            "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r",
        },
        {"part": "c16_sign_gear_1x1", "x": 6, "y": 7},
        {"part": "cavity_arch_2x2", "x": 7, "y": 7},
        {"part": "addon_lantern_lit", "x": 9, "y": 7},
    ]
    buildings.append({
        "id": "c40_aqueduct_pumphouse_archway",
        "name": "수도교 수문 아치·시립 양수장",
        "enName": "Aqueduct Pump-House & Archway",
        "description": "맑은 청록빛 수로가 상단을 흐르는 3연속 석조 수도교 아치 기념물과, 그 옆에서 1칸 전진해 수압 밸브탑·양수 톱니 설비를 가동하는 단차형 시립 상수도 양수장.",
        "cat": "town",
        "interior": ["study", "waiting_room"],
        "tags": [
            *COMMON_MONUMENT_TAGS,
            "수도교", "양수장", "상수도", "수문아치", "밸브실", "수로교", "치수청",
            "aqueduct", "pump-house", "waterworks", "valve-house", "roman-arch", "water-arch",
        ],
        "width": 14,
        "height": 9,
        "stamps": st_07,
        "doorEvents": [{
            "x": 7, "y": 7, "w": 2, "h": 2,
            "cavity": "cavity_arch_2x2",
            "doorClosed": "door_arch_iron_f0",
            "doorStrip": "door_arch_iron_strip",
        }],
    })

    # =========================================================================
    # 8. `c40_guild_market_clock_gate` — 길드 상업지구 시계 아치문 (13x10, large, town)
    #    - Left Recessed (`baseline y=8`!) 4w Flemish Brick-and-Stone Pillar (`x=0..3, y=1..8`)
    #    - Central Covered Market Clock Arch (`c40_bridge_covered_span_4x4` at `x=4..7, y=2..5`
    #      crowned by `c19_roof_civic_clock_2x2` at `x=5..6, y=0..1`, open market street `y=6..9`!)
    #    - Right Forward (+1 tile SOUTH to `y=9`!) 5w Brick Pillar & Striped-Awning Ticket Booth (`x=8..12, y=1..9`)
    # =========================================================================
    st_08: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 0, "y": 4},
        {"part": "bg_wall_slate1f_mA", "x": 3, "y": 4},
        {"part": "bg_wall_slate1f_mA", "x": 8, "y": 4},
        {"part": "bg_wall_slate1f_mA", "x": 12, "y": 4},
        {"part": "bg_wall_slate1f_mA", "x": 8, "y": 7},

        # --- Left Recessed (`baseline y=8`!) 4w Flemish Brick-and-Stone Gate Pillar (`x=0..3, y=1..8`) ---
        *_stone_parapet_deck(0, 1, 4, 2, flemish_slabs),
        {"part": "c25_roof_hoist_beam_1x2", "x": 0, "y": 1},
        {
            "macro": "wall_span",
            "x": 0, "y": 4, "w": 4,
            "left": "bg_wall_brick2f_l", "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"], "right": "bg_wall_brick2f_r",
        },
        {"part": "bg_win_arch_lit_2w", "x": 1, "y": 4},
        {
            "macro": "band_span",
            "x": 0, "y": 6, "w": 4,
            "left": "bg_band_l", "mids": ["bg_band_m"], "right": "bg_band_r",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 7, "w": 4,
            "left": "bg_wall_slate1f_l", "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"], "right": "bg_wall_slate1f_r",
        },
        {"part": "c07_sign_guild_crest_1x1", "x": 0, "y": 7},
        {"part": "bg_win_merchant_1w", "x": 1, "y": 7},
        {"part": "addon_lantern_lit", "x": 3, "y": 7},
        {"part": "c14_addon_flower_stall_2x1", "x": 1, "y": 9},

        # --- Right Forward (+1 tile SOUTH to `y=9`!) 5w Brick Pillar & Ticket Booth (`x=8..12, y=1..9`) ---
        *_stone_parapet_deck(8, 1, 5, 2, flemish_slabs),
        {"part": "c11_roof_chimney_flat_1x2", "x": 11, "y": 0},
        {
            "macro": "wall_span",
            "x": 8, "y": 4, "w": 5,
            "left": "bg_wall_brick2f_l", "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"], "right": "bg_wall_brick2f_r",
        },
        {"part": "bg_win_balcony_2w", "x": 9, "y": 4},
        {"part": "bg_win_merchant_1w", "x": 11, "y": 4},
        {
            "macro": "band_span",
            "x": 8, "y": 6, "w": 5,
            "left": "bg_band_l", "mids": ["bg_band_m"], "right": "bg_band_r",
        },
        {
            "macro": "wall_span",
            "x": 8, "y": 7, "w": 5,
            "left": "bg_wall_slate1f_l", "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"], "right": "bg_wall_slate1f_r",
        },
        {
            "macro": "wall_span",
            "x": 8, "y": 8, "w": 5,
            "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r",
        },
        {"part": "c14_addon_striped_awning_3x1", "x": 9, "y": 7},
        {"part": "c07_sign_bank_coins_1x1", "x": 8, "y": 8},
        {"part": "cavity_double_2x2", "x": 9, "y": 8},
        {"part": "bg_win_merchant_1w", "x": 11, "y": 8},
        {"part": "addon_lantern_lit", "x": 12, "y": 8},

        # --- Central Covered Market Clock Arch (`x=4..7, y=1..5`, open street `y=6..9`!) ---
        {"part": "c40_bridge_covered_span_4x4", "x": 4, "y": 2},
        {"part": "c19_roof_civic_clock_2x2", "x": 5, "y": 1},
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 3},
        {"part": "c12_ao_seam_left_1x3", "x": 7, "y": 3},
    ]
    buildings.append({
        "id": "c40_guild_market_clock_gate",
        "name": "길드 상업지구 시계 아치문",
        "enName": "Guild-District Market Gate",
        "description": "적벽돌·청석 쌍둥이 문주 사이를 지붕 덮인 시장 시계 회랑 아치가 연결하고, 우측 전방에 돌출된 차양 매표·통관 부스가 상업지구 입구를 맞이하는 길드 시장 대문.",
        "cat": "town",
        "interior": ["shop", "waiting_room"],
        "tags": [
            *COMMON_MONUMENT_TAGS,
            "시장문", "상업지구입구", "길드문", "시계아치문", "매표소", "시장아케이드", "장터입구",
            "market-gate", "guild-gate", "clock-arch", "ticket-booth", "bazaar-gate", "shop",
        ],
        "width": 13,
        "height": 10,
        "stamps": st_08,
        "doorEvents": [{
            "x": 9, "y": 8, "w": 2, "h": 2,
            "cavity": "cavity_double_2x2",
            "doorClosed": "door_tavern_double_f0",
            "doorStrip": "door_tavern_double_strip",
        }],
    })

    # =========================================================================
    # 9. `c40_harbour_seagate_chain_tower` — 항구 해문·봉쇄 사슬탑 (14x10, large, castle)
    #    3-Plane Stepped Maritime Fortress Entrance (SD1!):
    #      - Left Forward (`baseline y=9`!) 5w Signal-Lantern & Boom-Chain Bastion (`x=0..4, y=0..9`)
    #        with `c40_harbour_chain_capstan_2x2` & maritime beacon brazier!
    #      - Center Recessed (`baseline y=7`, -2 tiles north!) 4w Sea-Gate Water Arch (`x=5..8, y=2..7`)
    #      - Right Middle-Stepped (`baseline y=8`, -1 tile north!) 5w Garrison Guard Tower (`x=9..13, y=1..8`)
    # =========================================================================
    st_09: list[dict[str, Any]] = [
        # --- Center Recessed (`baseline y=7`!) 4w Fortified Sea-Gate Water Archway (`x=5..8, y=2..7`) ---
        *_stone_parapet_deck(5, 2, 4, 1, fort_slabs, west_parapet=False, east_parapet=False),
        {
            "macro": "wall_span",
            "x": 5, "y": 4, "w": 4,
            "left": "cf_wall_granite_mA", "mids": ["cf_wall_granite_mB"], "right": "cf_wall_granite_mA",
        },
        {"part": "c40_crest_city_gate_2x2", "x": 6, "y": 4},
        # Twin fortified sea-channel arches (`c23_canal_arch_plinth_2x2` at `x=5,7, y=6..7`)
        {"part": "c23_canal_arch_plinth_2x2", "x": 5, "y": 6},
        {"part": "c23_canal_arch_plinth_2x2", "x": 7, "y": 6},
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 6},
        {"part": "c12_ao_seam_left_1x3", "x": 8, "y": 4},

        # --- Right Middle-Stepped (`baseline y=8`!) 5w Sea-Guard Garrison Tower (`x=9..13, y=1..8`) ---
        *_stone_parapet_deck(9, 1, 5, 2, fort_slabs),
        {"part": "c21_roof_ballista_2x2", "x": 10, "y": 1},
        {"part": "c21_roof_flagpole_1x2", "x": 13, "y": 0},
        {
            "macro": "wall_span",
            "x": 9, "y": 4, "w": 5,
            "left": "cf_wall_granite_l", "mids": ["cf_wall_granite_mA", "cf_wall_granite_mB"], "right": "cf_wall_granite_r",
        },
        {"part": "cf_win_granite_2w", "x": 10, "y": 4},
        {
            "macro": "band_span",
            "x": 9, "y": 6, "w": 5,
            "left": "ge_band_stone_l", "mids": ["ge_band_stone_m"], "right": "ge_band_stone_r",
        },
        {
            "macro": "wall_span",
            "x": 9, "y": 7, "w": 5,
            "left": "cf_wall_basalt_pl", "mids": ["cf_wall_basalt_pmA", "cf_wall_basalt_pmB"], "right": "cf_wall_basalt_pr",
        },
        {"part": "c18_sign_helm_1x1", "x": 9, "y": 7},
        {"part": "cavity_arch_2x2", "x": 10, "y": 7},
        {"part": "tw_win_arrow_slit_1w", "x": 12, "y": 7},
        {"part": "c09_banner_shield_1x2", "x": 13, "y": 7},

        # --- Left Forward (+1~2 tiles SOUTH to `y=9`!) 5w Chain-Winch & Beacon Tower (`x=0..4, y=0..9`) ---
        *_stone_parapet_deck(0, 1, 5, 3, fort_slabs),
        {"part": "c18_roof_beacon_brazier_2x2", "x": 1, "y": 1},
        {"part": "c18_roof_signal_mast_2x2", "x": 3, "y": 1},
        {
            "macro": "wall_span",
            "x": 0, "y": 5, "w": 5,
            "left": "cf_wall_granite_l", "mids": ["cf_wall_granite_mA", "cf_wall_granite_mB"], "right": "cf_wall_granite_r",
        },
        {"part": "tw_win_arrow_slit_1w", "x": 1, "y": 5},
        {"part": "tw_win_arrow_slit_1w", "x": 3, "y": 5},
        {
            "macro": "band_span",
            "x": 0, "y": 7, "w": 5,
            "left": "ge_band_stone_l", "mids": ["ge_band_stone_m"], "right": "ge_band_stone_r",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 8, "w": 5,
            "left": "cf_wall_basalt_pl", "mids": ["cf_wall_basalt_pmA", "cf_wall_basalt_pmB"], "right": "cf_wall_basalt_pr",
        },
        {"part": "c06_sign_anchor_1x1", "x": 0, "y": 8},
        {"part": "c40_harbour_chain_capstan_2x2", "x": 1, "y": 8},
        {"part": "c18_addon_buoy_ropes_1x2", "x": 4, "y": 8},
    ]
    buildings.append({
        "id": "c40_harbour_seagate_chain_tower",
        "name": "항구 해문·봉쇄 사슬탑",
        "enName": "Harbour Sea-Gate & Chain Tower",
        "description": "항만 봉쇄 쇠사슬 권양기와 봉화 신호탑을 갖춘 좌측 화강암 보루와 발리스타 수비탑 사이로, 2칸 후퇴한 해문 수문 아치가 내항 입구를 철통같이 방어하는 해상 성문.",
        "cat": "castle",
        "interior": ["barracks", "guard_room"],
        "tags": [
            *COMMON_MONUMENT_TAGS,
            "해문", "사슬탑", "항구봉쇄탑", "해상성문", "항만요새", "권양기", "봉화대", "병영",
            "sea-gate", "chain-tower", "harbour-fort", "boom-chain", "maritime-gate", "barracks",
        ],
        "width": 14,
        "height": 10,
        "stamps": st_09,
        "doorEvents": [{
            "x": 10, "y": 7, "w": 2, "h": 2,
            "cavity": "cavity_arch_2x2",
            "doorClosed": "door_arch_iron_f0",
            "doorStrip": "door_arch_iron_strip",
        }],
    })

    # =========================================================================
    # 10. `c40_royal_obelisk_guard_lodge` — 왕도 오벨리스크 의장 초소 (12x10, large, castle)
    #     - Recessed 12w Ceremonial Ashlar & Marble Gateway Lodge (`x=0..11, y=3..8`, baseline `y=8`!)
    #     - Forward (+1 tile SOUTH to `y=9`!) 6w Royal Obelisk & Sculpted Pediment Pavilion (`x=3..8, y=0..9`)
    #       crowned with `c40_pediment_civic_obelisk_4x3` & flanked by twin `c40_column_torch_brazier_1x3`!
    # =========================================================================
    st_10: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 3, "y": 6},
        {"part": "bg_wall_slate1f_mA", "x": 8, "y": 6},
        {"part": "bg_wall_slate1f_mA", "x": 3, "y": 7},
        {"part": "bg_wall_slate1f_mA", "x": 8, "y": 7},

        # --- Recessed 12w Ceremonial Gateway Guard Lodge (`x=0..11, y=3..8`, baseline `y=8`!) ---
        *_marble_parapet_deck(0, 3, 12, 2, marble_slabs),
        {"part": "c20_roof_cypress_urn_1x2", "x": 1, "y": 2},
        {"part": "c20_roof_cypress_urn_1x2", "x": 10, "y": 2},
        {
            "macro": "band_span",
            "x": 0, "y": 6, "w": 12,
            "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 7, "w": 12,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "c20_banner_royal_1x2", "x": 0, "y": 7},
        {"part": "rm_win_pediment_day_2w", "x": 1, "y": 7},
        {"part": "rm_win_pediment_day_2w", "x": 9, "y": 7},
        {"part": "c20_banner_royal_1x2", "x": 11, "y": 7},
        {"part": "c09_addon_weapon_rack_2x1", "x": 0, "y": 9},

        # Vertical AO shadow seams + Twin Bronze Torch Brazier Columns (`x=2` & `x=9`)!
        {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 6},
        {"part": "c40_column_torch_brazier_1x3", "x": 2, "y": 7},
        {"part": "c40_column_torch_brazier_1x3", "x": 9, "y": 7},

        # --- Forward (+1 tile SOUTH to `y=9`!) 6w Royal Obelisk & Pediment Pavilion (`x=3..8, y=1..9`) ---
        *_marble_parapet_deck(3, 2, 6, 2, marble_slabs),
        {"part": "c40_pediment_civic_obelisk_4x4", "x": 4, "y": 1},
        {
            "macro": "band_span",
            "x": 3, "y": 5, "w": 6,
            "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r",
        },
        {
            "macro": "wall_span",
            "x": 3, "y": 6, "w": 6,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "c40_crest_city_gate_2x2", "x": 5, "y": 6},
        {"part": "addon_lantern_lit", "x": 3, "y": 6},
        {"part": "addon_lantern_lit", "x": 8, "y": 6},
        {
            "macro": "wall_span",
            "x": 3, "y": 8, "w": 6,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "ge_portico_col_1x2", "x": 3, "y": 8},
        {"part": "ge_portico_col_1x2", "x": 4, "y": 8},
        {"part": "rm_cavity_marble_2x2", "x": 5, "y": 8},
        {"part": "ge_portico_col_1x2", "x": 7, "y": 8},
        {"part": "ge_portico_col_1x2", "x": 8, "y": 8},
    ]
    buildings.append({
        "id": "c40_royal_obelisk_guard_lodge",
        "name": "왕도 오벨리스크 의장 초소",
        "enName": "Royal Avenue Obelisk & Guard Lodge",
        "description": "황금 피라미디온이 빛나는 백석 오벨리스크와 조각 페디먼트를 인 전방 의장대 파빌리온 양옆으로, 쌍둥이 청동 성화 기둥과 대리석 경비 로지가 왕도 대로 입구를 수호하는 의장 초소.",
        "cat": "castle",
        "interior": ["guard_room", "waiting_room"],
        "tags": [
            *COMMON_MONUMENT_TAGS,
            "오벨리스크", "왕도초소", "의장대", "근위대초소", "페디먼트", "성화대", "궁성입구",
            "obelisk", "guard-lodge", "royal-avenue", "ceremonial-gate", "pediment", "brazier",
        ],
        "width": 12,
        "height": 10,
        "stamps": st_10,
        "doorEvents": [{
            "x": 5, "y": 8, "w": 2, "h": 2,
            "cavity": "rm_cavity_marble_2x2",
            "doorClosed": "door_arch_iron_f0",
            "doorStrip": "door_arch_iron_strip",
        }],
    })

    return buildings


def main() -> None:
    saved_parts = author_c40_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])
    buildings = build_10_bridges_gates_monuments()

    pack_doc = emit_pack_outputs(
        PACK_SLUG,
        PACK_TITLE,
        OUT_DIR,
        buildings,
        lib,
        featured_gif_index=0,
    )

    print(json.dumps({
        "status": "ok",
        "packSlug": pack_doc["packSlug"],
        "newPartsCount": len(saved_parts),
        "typesCount": pack_doc["typesCount"],
        "unique2LayerTiles": pack_doc["unique2LayerTiles"],
        "pvErrors": pack_doc["pvErrors"],
        "overlapErrors": pack_doc["overlapErrors"],
        "tiers": {b["id"]: b["tier"] for b in pack_doc["buildings"]},
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
