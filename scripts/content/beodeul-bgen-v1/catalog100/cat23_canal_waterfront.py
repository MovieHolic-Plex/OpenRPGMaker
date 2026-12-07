#!/usr/bin/env python3
"""Category 23 (`cat23_canal_waterfront` — 운하·수변·아치교각 건물 10종) Builder.

Wave 1 of 210→400 Modular Catalog Expansion (`building-gen-v2`).
Strictly obeys the 5 Spatial-Depth & 2-Layer Architecture Laws (SD1–SD5):
- Authors 9 canal & waterfront 16px modular parts (`c23_*`) locked to the 91-color
  `beodeul-city.json` palette (`pv=0`, `av=0`, `#000000=0px`, binary alpha `{0, 255}`):
  1. `c23_canal_arch_plinth_2x2`   — Arched stone canal water-gate base with deep teal/slate water (`2x2`)
  2. `c23_quay_pier_wall_2x1`      — Dressed harbour quay retaining stone wall with iron mooring ring (`2x1`)
  3. `c23_win_canal_balcony_2w`    — Venetian/Bruges iron-railed canal balcony window with flowerpots (`2x2`)
  4. `c23_roof_gondola_hoist_2x1`  — Projecting gable/parapet canal cargo pulley beam (`2x1`)
  5. `c23_sign_ferry_boat_1x1`     — Hanging canal ferry / water-taxi boat sign (`1x1`)
  6. `c23_sign_toll_scale_1x1`     — Hanging canal bridge tollhouse crest (`1x1`)
  7. `c23_addon_mooring_posts_2x1` — Wooden canal mooring pilings with coiled rope (`2x1`)
  8. `c23_slab_flemish_brick_a`    — Flemish clinker-brick flat-roof paving slab A (`1x1`)
  9. `c23_slab_flemish_brick_b`    — Flemish clinker-brick flat-roof paving slab B (`1x1`)

- Compiles 10 genuinely diverse canal & waterfront silhouettes (`cat: "harbour"`):
  1. `c23_narrow_bruges_canal_house` — 브뤼헤풍 협소 운하 연립가 (5x11, medium)
  2. `c23_water_arch_boathouse`      — 아치 수문 평지붕 보트하우스 (10x9, large) [Featured GIF]
  3. `c23_canal_bridge_tollhouse`    — 운하 교각 통행세 징수소 (12x9, large)
  4. `c23_waterside_flat_bistro`     — 수변 테라스 평지붕 운하 카페 (11x9, large)
  5. `c23_quay_spice_warehouse`      — 부두 석축 평지붕 향신료 창고 (12x10, large)
  6. `c23_venetian_merchant_palazzo` — 수변 백대리석 평지붕 상인궁 (13x10, large)
  7. `c23_canal_ferry_terminal`      — 운하 나룻배 선착장 대합실 (10x8, large)
  8. `c23_twin_canal_rowhouses`      — 쌍둥이 운하 협소 주택 (10x10, medium, 2 entrances)
  9. `c23_sluice_gate_control`       — 운하 갑문·수위 관리소 (11x9, large)
  10. `c23_waterfront_art_gallery`   — 수변 천창 평지붕 화랑·살롱 (12x9, large)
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

PACK_SLUG = "cat23_canal_waterfront"
PACK_TITLE = "운하·수변·아치교각 건물 10종"
OUT_DIR = REPO_ROOT / "tiledata/beodeul-city/bgen-v1/catalog100" / PACK_SLUG
PARTS_DIR = OUT_DIR / "parts"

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

# Limestone / Alabaster / Plaster Ramp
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

# Canal Water / Slate-Teal / Venetian Cobalt Ramp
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

# Flemish Brick / Terracotta / Geranium Crimson Ramp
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

# Seasoned Oak / Hemp Hawser / Brass & Warm Window Glow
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

# Canal Moss / Balcony Foliage Greens
F0 = pal_color("#3f723e")
F1 = pal_color("#618c3b")
F2 = pal_color("#729c44")
F3 = pal_color("#84ab52")
F_HI = pal_color("#8bb14e")

COMMON_CANAL_TAGS = [
    "버들항",
    "운하",
    "수변",
    "평지붕",
    "단차",
    "파라펫",
    "항구",
    "부두",
    "beodeul",
    "canal",
    "waterfront",
    "harbour",
    "flatroof",
    "flat-roof",
    "stepped-roof",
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
# PART A — AUTHOR 9 NEW CANAL & WATERFRONT 16px PARTS (`c23_*`)
# =============================================================================


def _build_canal_arch_plinth_2x2() -> Image.Image:
    """`2x2` (`32x32`) Arched stone canal water-gate base with deep teal/slate canal water lapping inside."""
    cv = GridCanvas(2, 2)

    # 1. Background dressed harbour ashlar piers matching `ge_wall_plinth_m` / `sl_wall_plinth_m`
    for y in range(32):
        course = y // 6
        is_mortar_h = (y % 6 == 5)
        stagger = 5 if course % 2 == 1 else 0
        for x in range(32):
            is_mortar_v = ((x + stagger) % 10 == 0)
            if y == 0:
                c = LM_IVORY if x % 4 != 0 else WHT
            elif y == 1:
                c = LM_MID
            elif y >= 27:
                # Damp harbour tide-line stone courses on outer piers
                c = TEAL_DK if (y >= 29 or is_mortar_h) else (F0 if (x + y) % 7 == 0 else I3)
            elif is_mortar_h or is_mortar_v:
                c = I3 if y > 20 else LM_DK
            else:
                tex = (x * 3 + y * 5) % 6
                if y % 6 == 0:
                    c = LM_PALE if tex < 3 else I7
                elif tex in (0, 1):
                    c = LM_MORTAR
                elif tex in (2, 3):
                    c = I6
                else:
                    c = I5
            cv.px(x, y, c)

    # 2. Carved semicircular stone arch opening + voussoir ring (`cx=15.5, cy=15.0`)
    cx, cy = 15.5, 15.0
    for y in range(2, 32):
        for x in range(3, 29):
            dx = x - cx
            dy = y - cy
            if y <= 15:
                r = math.hypot(dx, dy * 1.05)
                in_opening = r < 9.6
                in_voussoir = 9.6 <= r <= 12.6
            else:
                in_opening = abs(dx) < 9.6
                in_voussoir = 9.6 <= abs(dx) <= 12.2

            if in_voussoir:
                if y <= 15:
                    ang = math.atan2(-dy, dx)
                    seg = int(round(ang * 9.0 / math.pi))
                    if abs(dx) <= 1.6 and y <= 6:
                        # Proud projecting central keystone
                        c = WHT if (dx < 0.3 and y <= 4) else (LM_PALE if y <= 5 else LM_MID)
                    elif seg % 2 == 0:
                        c = LM_PALE if dx < 0 else LM_MID
                    else:
                        c = I8 if dx < 0 else I6
                    if r >= 12.0:
                        c = I2  # crisp extrados mortar seam
                    elif r <= 10.2:
                        c = I1 if dx < 2 else LM_DK  # intrados bevel
                else:
                    # Vertical dressed stone arch jambs (`x=4..6` and `x=25..27`)
                    is_joint = (y % 5 == 0)
                    if is_joint:
                        c = I2
                    elif y >= 24:
                        c = F1 if (y == 25 and abs(dx) < 11.0) else (F0 if y in (26, 27) else TEAL_DK)
                    elif dx < 0:
                        c = I5 if abs(dx) < 10.6 else LM_PALE
                    else:
                        c = LM_PALE if abs(dx) < 10.8 else I6
                cv.px(x, y, c)

            elif in_opening:
                # Inside the canal water-gate arch!
                if y <= 11:
                    # Deep vaulted stone soffit shadow + iron portcullis water-gate teeth!
                    is_bar = x in (9, 12, 15, 16, 19, 22)
                    if y == 9:
                        c = I4 if x < 16 else I2  # horizontal iron lock crossbar
                    elif is_bar and y <= 11:
                        c = I6 if x in (12, 15) and y <= 8 else I2
                    else:
                        c = B0 if y <= 9 else B2
                elif y <= 15:
                    # Shadowed upper water reflection under arch vault (`y=12..15`)
                    c = B0 if (y <= 13 or x <= 8) else B2
                    if y == 14 and 10 <= x <= 19 and x % 2 == 0:
                        c = TEAL_DK
                    elif y == 15 and 9 <= x <= 22:
                        c = TEAL_DK if x % 3 != 0 else PAT_MD
                else:
                    # Deep teal/slate canal water lapping inside the arch (`y=16..31`)
                    left_shd = x <= 8
                    if left_shd:
                        c = B0 if y < 22 else (B2 if (x + y) % 2 == 0 else TEAL_DK)
                    elif y <= 19:
                        c = B2 if (x + y) % 3 == 0 else TEAL_DK
                    elif y <= 25:
                        c = TEAL_DK if (x * 2 + y) % 3 != 0 else PAT_MD
                    else:
                        c = PAT_MD if (x + y) % 2 == 0 else TEAL_DK

                    # Crisp turquoise ripples & white foam lapping against stone jambs & across channel!
                    if y == 17 and x in (11, 12, 13, 17, 18):
                        c = TEAL_HI
                    elif y == 20 and 9 <= x <= 22:
                        if x in (10, 11, 15, 16, 17, 21):
                            c = TEAL_HI
                        if x in (15, 16):
                            c = B6
                    elif y == 23 and (x in (7, 8, 12, 13, 14, 19, 20, 24)):
                        c = WHT if x in (13, 24) else TEAL_HI
                    elif y == 26 and 8 <= x <= 24:
                        if x in (9, 10, 11, 16, 17, 18, 22, 23):
                            c = TEAL_HI
                        if x in (10, 17):
                            c = WHT
                    elif y == 29 and (x in (8, 9, 13, 14, 15, 20, 21, 22, 24)):
                        c = WHT if x in (14, 21) else (B6 if x == 9 else TEAL_HI)
                    elif y == 31 and x in (11, 12, 18, 19, 23):
                        c = TEAL_HI

                cv.px(x, y, c)

    # 3. Brass flood-level ring on central keystone (`x=15..16, y=3..4`)
    cv.px(15, 3, G_PALE)
    cv.px(16, 3, G_GOLD)
    cv.px(15, 4, W6)

    return cv.to_opaque_image()


def _build_quay_pier_wall_2x1() -> Image.Image:
    """`2x1` (`32x16`) Dressed harbour quay retaining stone wall with iron mooring ring (2px quoin-safe margins)."""
    cv = GridCanvas(2, 1)

    # 1. Bevelled harbour coping ledge (`x=2..29, y=0..2`) preserving 2px outer wall quoin insets
    cv.hline(2, 29, 0, WHT)
    cv.hline(2, 29, 1, LM_PALE)
    cv.hline(2, 29, 2, I2)

    # 2. Heavy battered granite/ashlar quay courses (`x=2..29, y=3..12`)
    for y in range(3, 13):
        is_hjoint = (y == 7)
        joints = (10, 21) if y < 7 else (6, 16, 25)
        for x in range(2, 30):
            if x == 2:
                c = LM_PALE if y not in (7,) else I2
            elif x == 29:
                c = I2
            elif is_hjoint or x in joints:
                c = I2
            elif y in (3, 8):
                c = LM_IVORY if (x + 1) not in joints else I7
            elif (x - 1) in joints:
                c = LM_PALE
            else:
                tex = (x * 5 + y * 3) % 5
                c = I7 if tex == 0 else (LM_MORTAR if tex == 1 else (I6 if tex in (2, 3) else I5))
            cv.px(x, y, c)

    # 3. Damp mossy canal waterline base (`x=2..29, y=13..15`)
    for y in range(13, 16):
        for x in range(2, 30):
            if y == 13:
                c = F1 if x in (4, 5, 11, 23, 27) else (F0 if x % 5 == 0 else TEAL_DK)
            elif y == 14:
                c = F0 if x in (4, 12, 24, 27) else (TEAL_DK if x % 2 == 0 else I2)
            else:
                c = B2 if x % 3 == 0 else I1
            cv.px(x, y, c)

    # 4. Heavy bolted wrought-iron mooring plate & ring (`x=11..20, y=3..13`)
    cv.rect(14, 3, 17, 6, I1)
    cv.rect(15, 4, 16, 5, I5)
    cv.px(14, 3, I8)
    cv.px(17, 6, I0)

    rcx, rcy = 15.5, 8.8
    for y in range(5, 14):
        for x in range(11, 21):
            d = math.hypot(x - rcx, y - rcy)
            if 2.3 <= d <= 3.7:
                if x < 16 and y < 9:
                    c = WHT if d < 3.0 else I8
                elif x < 17 and y < 11:
                    c = I6
                else:
                    c = I2
                cv.px(x, y, c)
            elif 3.7 < d <= 4.5 and x >= 15 and y >= 9:
                cv.px(x, y, I0)  # cast shadow of iron ring on stone face

    return cv.to_overlay_image()


def _build_win_canal_balcony_2w() -> Image.Image:
    """`2x2` (`32x32`) Venetian/Bruges iron-railed canal balcony window with flowerpots (transparent edges)."""
    cv = GridCanvas(2, 2)

    # 1. Sculpted pale limestone twin-arch / cornice lintel (`x=4..27, y=3..6`)
    cv.hline(5, 26, 3, WHT)
    cv.hline(4, 27, 4, LM_PALE)
    cv.hline(4, 27, 5, LM_MID)
    cv.hline(5, 26, 6, I1)
    # Central carved floral keystone (`x=15..16, y=2..5`)
    cv.rect(15, 2, 16, 5, WHT)
    cv.px(16, 4, LM_MID)
    cv.px(16, 5, LM_SHD)

    # 2. Pale dressed stone jambs (`x=5..26, y=6..23`) + twin warm-lit leaded French doors
    cv.rect(5, 6, 26, 23, LM_PALE)
    cv.vline(5, 6, 23, WHT)
    cv.vline(26, 6, 23, LM_DK)
    cv.vline(27, 7, 24, I0)

    for wx0 in (7, 17):
        cv.rect(wx0, 7, wx0 + 7, 22, W1)
        for py in range(8, 22):
            for px in range(wx0 + 1, wx0 + 7):
                if py == 13 or px == wx0 + 3:
                    col = LM_IVORY if (py == 13 and px <= wx0 + 4) else W3  # crisp French casement muntins
                elif py <= 11 and px <= wx0 + 4:
                    col = WHT if (px == wx0 + 1 and py == 9) else G_PALE
                elif py <= 16:
                    col = G_GOLD
                else:
                    col = R_AMBER if (px + py) % 2 == 0 else G_GOLD
                cv.px(px, py, col)

    # Central stone mullion column (`x=15..16, y=6..22`)
    cv.vline(15, 6, 22, WHT)
    cv.vline(16, 6, 22, LM_SHD)

    # 3. Projecting Wrought-Iron Canal Balcony Railing (`x=3..28, y=16..24`)
    #    Top polished iron/brass handrail (`y=16..17`) + bottom rail (`y=24`)
    cv.hline(3, 28, 16, I8)
    cv.px(4, 16, WHT)
    cv.px(27, 16, G_GOLD)
    cv.px(4, 15, G_PALE)  # left brass finial knob
    cv.px(27, 15, G_GOLD)  # right brass finial knob
    cv.hline(3, 28, 17, I1)
    cv.hline(3, 28, 24, I0)

    # Vertical wrought-iron balusters (`x=3, 6, 9, 12, 15, 16, 19, 22, 25, 28`)
    for bx in (3, 6, 9, 12, 15, 16, 19, 22, 25, 28):
        cv.vline(bx, 17, 24, I2 if bx in (3, 15) else I0)
        if bx in (6, 12, 19, 25):
            cv.px(bx, 20, I6)  # wrought-iron scroll ring accent

    # 4. Twin Lush Canal Terracotta Flowerpots (`left x=5..10`, `right x=21..26`, `y=19..24`)
    for fx0 in (5, 21):
        # Terracotta pot (`y=22..24`)
        cv.rect(fx0, 22, fx0 + 5, 23, R_CORAL)
        cv.hline(fx0, fx0 + 5, 22, R_FLAME)
        cv.hline(fx0 + 1, fx0 + 4, 24, R_DEEP)
        # Lush canal greenery & scarlet/gold geranium blossoms (`y=18..21`)
        for gx in range(fx0, fx0 + 6):
            cv.px(gx, 21, F0 if gx in (fx0, fx0 + 5) else F2)
            cv.px(gx, 20, F_HI if gx % 2 == 0 else F1)
        cv.px(fx0 + 1, 19, R_VIV)
        cv.px(fx0 + 2, 19, F_HI)
        cv.px(fx0 + 3, 19, G_GOLD)
        cv.px(fx0 + 4, 19, R_VIV)
        cv.px(fx0 + 2, 18, R_FLAME)
        # Trailing ivy tendril over balcony slab (`y=25..26`)
        cv.px(fx0 + 2, 25, F2)
        cv.px(fx0 + 3, 26, F1)

    # 5. Moulded projecting stone balcony slab & carved corbel brackets (`x=3..28, y=25..28`)
    cv.hline(3, 28, 25, WHT)
    cv.hline(3, 28, 26, LM_MID)
    cv.hline(4, 28, 27, I0)
    # Left & right stone scroll corbels (`x=6..8` and `x=23..25`, `y=27..28`)
    for cx0 in (6, 23):
        cv.rect(cx0, 27, cx0 + 2, 28, LM_SHD)
        cv.px(cx0, 27, LM_PALE)
        cv.px(cx0 + 2, 28, I0)
        cv.px(cx0 + 1, 29, I0)

    return cv.to_overlay_image()


def _build_roof_gondola_hoist_2x1() -> Image.Image:
    """`2x1` (`32x16`) Projecting gable/parapet canal cargo pulley beam (transparent edges)."""
    cv = GridCanvas(2, 1)

    # 1. Anchored stone & bolted-iron parapet saddle on left (`x=3..11, y=4..12`)
    cv.rect(3, 5, 11, 11, LM_MID)
    cv.hline(3, 11, 5, WHT)
    cv.hline(3, 11, 6, LM_PALE)
    cv.hline(3, 11, 11, I1)
    cv.vline(3, 5, 11, LM_PALE)
    cv.vline(11, 5, 11, I2)
    # Iron strap clamp & bolts
    cv.rect(6, 4, 9, 11, I2)
    cv.px(7, 4, I8)
    cv.px(7, 9, I7)

    # 2. Diagonal wrought-iron stay rod (`(7, 2)` down to `(22, 5)`)
    for step in range(15):
        rx = 7 + step
        ry = 2 + (step * 3) // 14
        cv.px(rx, ry, I7 if step % 2 == 0 else I3)

    # 3. Projecting seasoned-oak cantilever hoist beam (`x=5..26, y=5..7`)
    cv.hline(5, 26, 5, G_PALE)
    cv.hline(5, 26, 6, W7)
    cv.hline(5, 26, 7, W1)
    # Forged iron nose collar (`x=24..26, y=4..7`)
    cv.rect(24, 4, 26, 7, I3)
    cv.px(25, 4, WHT)
    cv.px(26, 7, I0)

    # 4. Iron pulley sheave wheel (`x=21..25, y=8..11`) + taut golden-hemp hoist cable & hook
    cv.rect(22, 8, 24, 10, I2)
    cv.px(22, 8, I8)
    cv.px(23, 9, WHT)
    cv.vline(23, 11, 13, G_PALE)
    cv.vline(24, 11, 13, W2)
    # Swaying compact canvas cargo parcel + iron hook (`x=20..26, y=12..14`)
    cv.px(23, 12, I8)
    cv.rect(20, 12, 26, 14, LM_SAND)
    cv.hline(20, 26, 12, WHT)
    cv.vline(23, 12, 14, W7)  # hemp lashing cord
    cv.px(21, 13, R_SEAL)  # red canal customs wax seal
    cv.hline(20, 27, 15, I0)
    cv.px(27, 13, I0)
    cv.px(27, 14, I0)

    return cv.to_overlay_image()


def _build_sign_ferry_boat_1x1() -> Image.Image:
    """`1x1` (`16x16`) Hanging canal ferry / water-taxi boat sign."""
    cv = GridCanvas(1, 1)

    # 1. Wrought-iron scroll bracket (`x=1..14, y=1..3`) + brass chains (`x=5, 11`)
    cv.rect(1, 1, 2, 5, I1)
    cv.hline(2, 13, 2, I1)
    cv.px(4, 1, I6)
    cv.px(12, 1, I7)
    cv.px(13, 2, G_GOLD)
    cv.vline(5, 3, 5, G_GOLD)
    cv.vline(11, 3, 5, G_GOLD)

    # 2. Striped cobalt-and-white passenger ferry/gondola cabin canopy (`x=6..10, y=5..8`)
    cv.hline(6, 10, 5, WHT)
    for x in range(6, 11):
        col = B5 if x % 2 == 0 else WHT
        cv.px(x, 6, col)
        cv.px(x, 7, B3 if x % 2 == 0 else G_PALE)
    cv.hline(6, 10, 8, W2)

    # 3. Sleek Venetian gondola / water-taxi hull (`x=2..14, y=6..11`) + golden ferro prow!
    # Upturned golden ferro prow (`x=2..3, y=5..8`) & high stern (`x=13..14, y=6..9`)
    cv.px(2, 5, WHT)
    cv.px(3, 5, G_GOLD)
    cv.px(2, 6, G_GOLD)
    cv.px(3, 7, G_PALE)
    cv.px(3, 8, W_HI)
    cv.px(14, 6, G_PALE)
    cv.px(13, 7, W_HI)
    cv.px(13, 8, W7)

    # Curved mahogany hull (`y=9..11`)
    cv.hline(3, 13, 9, G_PALE)
    cv.hline(4, 12, 10, W7)
    cv.hline(5, 11, 11, W3)

    # 4. Turquoise-teal canal wave ripples beneath hull (`x=3..13, y=12..13`)
    for x in range(3, 14):
        if (x % 3) == 1:
            cv.px(x, 12, WHT)
            cv.px(x, 13, TEAL_HI)
        else:
            cv.px(x, 12, TEAL_HI)
            cv.px(x, 13, TEAL_DK)

    cv.add_drop_shadow_se(SHD0)
    return cv.to_overlay_image()


def _build_sign_toll_scale_1x1() -> Image.Image:
    """`1x1` (`16x16`) Hanging canal bridge tollhouse crest."""
    cv = GridCanvas(1, 1)

    # 1. Wrought-iron bracket (`x=1..14, y=1..2`) + twin brass rings (`x=5, 11, y=3`)
    cv.rect(1, 1, 2, 5, I1)
    cv.hline(2, 13, 2, I1)
    cv.px(5, 1, I6)
    cv.px(12, 1, I7)
    cv.px(13, 2, G_GOLD)
    cv.px(5, 3, G_GOLD)
    cv.px(11, 3, G_GOLD)

    # 2. Heraldic pointed heater-shield (`x=3..13, y=4..14`) bordered in gleaming brass
    for y in range(4, 15):
        ins = 0 if y <= 9 else (1 if y <= 11 else (2 if y == 12 else (3 if y == 13 else 5)))
        xl, xr = 3 + ins, 13 - ins
        for x in range(xl, xr + 1):
            is_border = (y == 4 or x == xl or x == xr or y == 14)
            if is_border:
                c = G_PALE if (x + y < 16) else (G_GOLD if y < 12 else W6)
            elif y <= 9:
                # Royal cobalt upper field
                c = B4 if x < 8 else B3
            else:
                # Lower canal water & stone bridge arch field
                c = TEAL_HI if y == 12 else B2
            cv.px(x, y, c)

    # 3. Golden balance scales emblem (`y=5..9`) + pale stone bridge arch (`y=10..12`)
    cv.vline(8, 5, 9, WHT)  # center balance pillar
    cv.hline(5, 11, 6, G_PALE)  # scale beam
    # Left & right golden weigh-pans
    cv.px(5, 7, G_GOLD)
    cv.px(5, 8, G_PALE)
    cv.px(6, 8, G_GOLD)
    cv.px(11, 7, G_GOLD)
    cv.px(10, 8, G_GOLD)
    cv.px(11, 8, W_HI)
    # Stone bridge arch spanning turquoise canal water (`y=10..12`)
    cv.hline(5, 11, 10, LM_PALE)
    cv.px(5, 11, LM_MID)
    cv.px(6, 11, WHT)
    cv.px(10, 11, LM_MID)
    cv.px(11, 11, LM_SHD)
    cv.px(8, 11, B0)
    cv.px(7, 12, WHT)
    cv.px(8, 12, TEAL_HI)
    cv.px(9, 12, TEAL_HI)

    cv.add_drop_shadow_se(SHD0)
    return cv.to_overlay_image()


def _build_addon_mooring_posts_2x1() -> Image.Image:
    """`2x1` (`32x16`) Wooden canal mooring pilings with coiled rope."""
    cv = GridCanvas(2, 1)

    # Ground contact shadow (`x=2..29, y=14..15`)
    cv.rect(2, 14, 29, 15, SHD0)

    # 1. Left (`x=3..7, y=1..14`): Tall Venetian/Bruges blue-and-white striped canal piling (`pali`)
    #    Turned brass/gold finial acorn cap (`y=1..2`)
    cv.hline(4, 6, 1, G_PALE)
    cv.hline(3, 7, 2, G_GOLD)
    cv.px(7, 2, W6)
    for y in range(3, 14):
        for x in range(3, 8):
            if y >= 11:
                # Weathered tarred oak water-base
                c = W5 if x == 3 else (W_HI if x == 4 else (W3 if x <= 6 else W1))
            else:
                # Classic diagonal cobalt-and-white barber spiral!
                band = ((x + y) // 2) % 2 == 0
                if band:
                    c = WHT if x <= 5 else CRM
                else:
                    c = B5 if x <= 4 else (B4 if x == 5 else B1)
            cv.px(x, y, c)
    # Iron mooring ring collar on left post (`y=7`)
    cv.hline(3, 7, 7, I6)
    cv.px(7, 7, I1)

    # 2. Center (`x=12..16, y=4..14`): Stout harbour oak bollard piling with iron cap & wrapped turns
    cv.hline(12, 16, 4, WHT)
    cv.hline(12, 16, 5, I5)
    for y in range(6, 14):
        cv.px(12, y, W7)
        cv.px(13, y, W_HI)
        cv.px(14, y, W5)
        cv.px(15, y, W3)
        cv.px(16, y, W1)
    # Two taut rope turns around center bollard (`y=8..9`)
    cv.hline(11, 17, 8, G_PALE)
    cv.hline(11, 17, 9, W6)

    # 3. Catenary golden-hemp hawser line draping from left post (`(7, 7)`) to bollard (`(12, 8)`)
    for lx, ly in [(8, 8), (9, 9), (10, 9), (11, 8)]:
        cv.px(lx, ly, G_PALE)
        cv.px(lx, ly + 1, W5)

    # 4. Right (`x=18..28, y=8..14`): Coiled golden-hemp mooring hawser + sea-teal glass float!
    rcx, rcy = 22.5, 11.2
    for y in range(8, 15):
        for x in range(18, 28):
            d = math.hypot((x - rcx) * 0.85, (y - rcy) * 1.35)
            if d <= 3.7:
                if d < 1.0:
                    c = W1
                elif int(round(d * 1.8)) % 2 == 0:
                    c = G_PALE if x < 23 else W_HI
                else:
                    c = W6 if x < 23 else W3
                cv.px(x, y, c)
    # Small turquoise canal fender float tucked on far right (`x=27..29, y=10..13`)
    cv.rect(27, 10, 29, 13, TEAL_HI)
    cv.px(27, 10, WHT)
    cv.px(29, 13, TEAL_DK)
    cv.px(28, 13, TEAL_DK)

    return cv.to_overlay_image()


def _build_slab_flemish_brick(*, variant_b: bool) -> Image.Image:
    """`1x1` (`16x16`) Warm Flemish clinker-brick / terracotta flat-roof paving slab."""
    cv = GridCanvas(1, 1)
    shift = 4 if variant_b else 0
    for course in range(4):
        y0 = course * 4
        stagger = ((course % 2) * 4 + shift) % 8
        for x in range(16):
            is_vjoint = ((x + stagger) % 8 == 0)
            brick_id = ((x + stagger) // 8 + course * 3 + (1 if variant_b else 0)) % 4
            if brick_id == 0:
                c_hi, c_body, c_shd = LM_SUN, R_FLAME, R_CORAL
            elif brick_id == 1:
                c_hi, c_body, c_shd = R_FLAME, R_CORAL, R_CLINKER
            elif brick_id == 2:
                c_hi, c_body, c_shd = LM_PALE, R_CLINKER, R_SEAL
            else:
                c_hi, c_body, c_shd = R_FLAME, W8, R_CLINKER

            if is_vjoint:
                cv.px(x, y0, LM_MORTAR)
                cv.px(x, y0 + 1, LM_SHD)
                cv.px(x, y0 + 2, LM_MORTAR)
            else:
                cv.px(x, y0, c_hi if (x + stagger) % 8 in (1, 2) else c_body)
                cv.px(x, y0 + 1, c_body)
                cv.px(x, y0 + 2, c_shd)
            # Horizontal lime-mortar joint at `y0 + 3`
            cv.px(x, y0 + 3, LM_MORTAR if (x + course) % 3 != 0 else LM_DK)

    return cv.to_opaque_image()


def author_c23_parts() -> list[Path]:
    """Generate and strictly verify all 9 `c23_*` canal & waterfront modular parts."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    authored = [
        ("c23_canal_arch_plinth_2x2.png", _build_canal_arch_plinth_2x2(), True),
        ("c23_quay_pier_wall_2x1.png", _build_quay_pier_wall_2x1(), False),
        ("c23_win_canal_balcony_2w.png", _build_win_canal_balcony_2w(), False),
        ("c23_roof_gondola_hoist_2x1.png", _build_roof_gondola_hoist_2x1(), False),
        ("c23_sign_ferry_boat_1x1.png", _build_sign_ferry_boat_1x1(), False),
        ("c23_sign_toll_scale_1x1.png", _build_sign_toll_scale_1x1(), False),
        ("c23_addon_mooring_posts_2x1.png", _build_addon_mooring_posts_2x1(), False),
        ("c23_slab_flemish_brick_a.png", _build_slab_flemish_brick(variant_b=False), True),
        ("c23_slab_flemish_brick_b.png", _build_slab_flemish_brick(variant_b=True), True),
    ]
    saved: list[Path] = []
    for fname, im, chk_dark in authored:
        saved.append(save_verified_part(im, PARTS_DIR / fname, check_dark0=chk_dark))
    return saved


# =============================================================================
# PART B — ASSEMBLE 10 GENUINELY DIVERSE CANAL & WATERFRONT BUILDINGS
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
    """Stamp a stone-parapet flat-roof volume (`x0 .. x0+w-1`, `y_north .. y_north+deck_rows`)."""
    assert w >= 3 and deck_rows >= 1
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
    """Stamp a sculpted white-marble balustrade flat-roof volume (`c19_parapet_marble_n/s`)."""
    assert w >= 3 and deck_rows >= 1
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


def build_10_canal_waterfront_buildings() -> list[dict[str, Any]]:
    slate_tiles = ["c11_slab_slate_a", "c11_slab_slate_b"]
    stone_tiles = ["c11_slab_stone_a", "c11_slab_stone_b"]
    copper_tiles = ["c12_roof_copper_flat_a", "c12_roof_copper_flat_b"]
    timber_tiles = ["c12_roof_timber_flat_a", "c12_roof_timber_flat_b"]
    flemish_brick_tiles = ["c23_slab_flemish_brick_a", "c23_slab_flemish_brick_b"]
    marble_tiles = ["c19_slab_marble_coffer_1x1", "c20_slab_marble_a", "c20_slab_marble_b"]
    fort_stone_tiles = ["c21_slab_fort_stone_a", "c21_slab_fort_stone_b"]

    buildings: list[dict[str, Any]] = []

    # =========================================================================
    # 1. `c23_narrow_bruges_canal_house` — 브뤼헤풍 협소 운하 연립가 (5x11, medium)
    #    Tall slender 3-story Flemish red-brick & dressed-quay-stone canal townhouse
    #    with standing-seam flat slate parapet, attic cargo pulley beam (`c23_roof_gondola_hoist_2x1`),
    #    2F flower-decked wrought-iron canal balcony (`c23_win_canal_balcony_2w`),
    #    and iron-ringed quay retaining masonry (`c23_quay_pier_wall_2x1`)!
    # =========================================================================
    b1_stamps: list[dict[str, Any]] = [
        # Standing-seam slate flat attic deck & stone parapet (`x=0..4, y=0..3`)
        *_flat_parapet_deck(0, 0, 5, 3, slate_tiles),
        {"part": "c11_roof_chimney_flat_1x2", "x": 0, "y": 0},
        {"part": "c11_roof_skylight_2x1", "x": 2, "y": 1},
        {"part": "c23_roof_gondola_hoist_2x1", "x": 2, "y": 3},

        # 3F Bruges Red-Brick Attic Loft (`x=0..4, y=4..5`)
        {
            "macro": "wall_span",
            "x": 0, "y": 4, "w": 5,
            "left": "bg_wall_brick2f_l",
            "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
            "right": "bg_wall_brick2f_r",
        },
        {"part": "bg_win_arch_lit_2w", "x": 1, "y": 4},
        {"part": "bg_win_merchant_1w", "x": 3, "y": 4},

        # Molded Stone Belt Course (`x=0..4, y=6`)
        {
            "macro": "band_span",
            "x": 0, "y": 6, "w": 5,
            "left": "bg_band_l",
            "mids": ["bg_band_m"],
            "right": "bg_band_r",
        },

        # 2F Piano Nobile with Wrought-Iron Canal Balcony (`x=0..4, y=7..8`)
        {
            "macro": "wall_span",
            "x": 0, "y": 7, "w": 5,
            "left": "bg_wall_brick2f_l",
            "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
            "right": "bg_wall_brick2f_r",
        },
        {"part": "c23_win_canal_balcony_2w", "x": 1, "y": 7},
        {"part": "bg_win_merchant_1w", "x": 3, "y": 7},

        # 1F Harbour Slate-Stone Quay Base (`x=0..4, y=9..10`)
        {
            "macro": "wall_span",
            "x": 0, "y": 9, "w": 5,
            "left": "bg_wall_slate1f_l",
            "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
            "right": "bg_wall_slate1f_r",
        },
        {"part": "c23_quay_pier_wall_2x1", "x": 3, "y": 10},
        {"part": "addon_lantern_lit", "x": 0, "y": 9},
        {"part": "cavity_arch_2x2", "x": 1, "y": 9},
        {"part": "c01_sign_home_wreath_1x1", "x": 3, "y": 9},
    ]
    buildings.append({
        "id": "c23_narrow_bruges_canal_house",
        "name": "브뤼헤풍 협소 운하 연립가",
        "enName": "Narrow Bruges Canal Townhouse",
        "description": "청석 평지붕 파라펫 끝에 돌출된 운하 화물 도르래 보와 제라늄 화분이 만발한 연철 수변 발코니, 계류 고리 석축 기단이 어우러진 브뤼헤풍 3층 협소 운하 주택.",
        "cat": "harbour",
        "interior": ["house", "living"],
        "tags": [
            *COMMON_CANAL_TAGS,
            "브뤼헤", "운하주택", "협소주택", "연립가", "타운하우스", "발코니", "도르래", "민가",
            "bruges", "canal-house", "townhouse", "narrow-house", "balcony", "hoist", "house", "living",
        ],
        "width": 5,
        "height": 11,
        "stamps": b1_stamps,
        "doorEvents": [
            {
                "x": 1, "y": 9, "w": 2, "h": 2,
                "cavity": "cavity_arch_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    # =========================================================================
    # 2. `c23_water_arch_boathouse` — 아치 수문 평지붕 보트하우스 (10x9, large)
    #    [Featured GIF index = 1!]
    #    - Forward Left 6w 2-Story Timber & Stone Flat-Deck Boathouse (`x=0..5, y=1..8`)
    #      featuring `c23_canal_arch_plinth_2x2` boat-slip water arch + hoist beam!
    #    - Recessed Right 4w Stone Harbour Office (`x=6..9, y=2..7` = 1 tile north!)
    #      with striped canal mooring posts (`c23_addon_mooring_posts_2x1`) on the dock!
    # =========================================================================
    b2_stamps: list[dict[str, Any]] = [
        # Dark slate shadow backing at `x=5` behind `wt_wall_*_r` 2px quoin inset
        {"part": "bg_wall_slate1f_mA", "x": 5, "y": 4},
        {"part": "bg_wall_slate1f_mA", "x": 5, "y": 6},

        # --- Recessed Right 4w Stone Boathouse Office (`x=6..9, y=2..7`, baseline `y=7` = 1 tile north!) ---
        *_flat_parapet_deck(6, 2, 4, 2, stone_tiles, west_parapet=False),
        {"part": "c11_roof_skylight_2x1", "x": 7, "y": 3},
        *_slate_eave_span(6, 5, 4, right_cap=True),
        {
            "macro": "wall_span",
            "x": 6, "y": 6, "w": 4,
            "left": "ge_wall_plinth_m",
            "mids": ["ge_wall_plinth_m"],
            "right": "ge_wall_plinth_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 6},
        {"part": "sl_win_ashlar_lit_2w", "x": 7, "y": 6},
        {"part": "c23_addon_mooring_posts_2x1", "x": 7, "y": 8},

        # --- Forward Left 6w 2-Story Timber & Canal-Arch Boathouse (`x=0..5, y=1..8`, baseline `y=8`) ---
        *_flat_parapet_deck(0, 1, 6, 2, timber_tiles),
        {"part": "c11_roof_hatch_1x1", "x": 4, "y": 2},
        {"part": "c23_roof_gondola_hoist_2x1", "x": 1, "y": 3},
        {
            "macro": "wall_span",
            "x": 0, "y": 4, "w": 6,
            "left": "wt_wall_clap2f_l",
            "mids": ["wt_wall_clap2f_mA", "wt_wall_clap2f_mB"],
            "right": "wt_wall_clap2f_r",
        },
        {"part": "wt_win_net_shutter_2w", "x": 1, "y": 4},
        {"part": "wt_win_porthole_1w", "x": 4, "y": 4},
        {
            "macro": "band_span",
            "x": 0, "y": 6, "w": 6,
            "left": "wt_band_l",
            "mids": ["wt_band_m"],
            "right": "wt_band_r",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 7, "w": 6,
            "left": "ge_wall_plinth_l",
            "mids": ["ge_wall_plinth_m"],
            "right": "ge_wall_plinth_r",
        },
        # Arched canal boat-slip water gate (`x=1..2, y=7..8`) + main boathouse double door (`x=3..4, y=7..8`)
        {"part": "c23_canal_arch_plinth_2x2", "x": 1, "y": 7},
        {"part": "addon_lantern_lit", "x": 0, "y": 7},
        {"part": "cavity_double_2x2", "x": 3, "y": 7},
        {"part": "c23_sign_ferry_boat_1x1", "x": 5, "y": 7},
    ]
    buildings.append({
        "id": "c23_water_arch_boathouse",
        "name": "아치 수문 평지붕 보트하우스",
        "enName": "Canal Water-Arch Flat-Roof Boathouse",
        "description": "청록빛 운하 물결이 출렁이는 석조 아치 수문과 널빤지 평지붕 인양기를 갖춘 전방 2층 정박고 옆으로, 1칸 북쪽에 단차를 둔 석조 관리실과 계류 말뚝이 이어진 보트하우스.",
        "cat": "harbour",
        "interior": ["warehouse", "fisher"],
        "tags": [
            *COMMON_CANAL_TAGS,
            "보트하우스", "선박고", "정박소", "수문", "아치수문", "나룻배", "어부", "창고",
            "boathouse", "boat-slip", "water-gate", "canal-arch", "warehouse", "fisher", "gondola",
        ],
        "width": 10,
        "height": 9,
        "stamps": b2_stamps,
        "doorEvents": [
            {
                "x": 3, "y": 7, "w": 2, "h": 2,
                "cavity": "cavity_double_2x2",
                "doorClosed": "door_tavern_double_f0",
                "doorStrip": "door_tavern_double_strip",
            },
        ],
    })

    # =========================================================================
    # 3. `c23_canal_bridge_tollhouse` — 운하 교각 통행세 징수소 (12x9, large)
    #    - Left Recessed 8w Spanning Twin-Arch Canal Bridge Gallery (`x=0..7, y=2..7`,
    #      baseline `y=7` = 1 tile north!) with twin `c23_canal_arch_plinth_2x2` arches!
    #    - Right Forward (+1 tile SOUTH to `y=8`!) 4w Stepped Slate-Parapet Watchtower
    #      Tollhouse (`x=8..11, y=0..8`) bearing `c23_sign_toll_scale_1x1`!
    # =========================================================================
    b3_stamps: list[dict[str, Any]] = [
        # Dark slate shadow backing at `x=8` behind `sl_wall_*_l` 2px quoin inset (`y=3..7`)
        {"part": "bg_wall_slate1f_mA", "x": 8, "y": 3},
        {"part": "bg_wall_slate1f_mA", "x": 8, "y": 5},
        {"part": "bg_wall_slate1f_mA", "x": 8, "y": 6},

        # --- Recessed Left 8w Twin-Arch Canal Bridge Span (`x=0..7, y=2..7`, baseline `y=7`!) ---
        *_flat_parapet_deck(0, 2, 8, 2, slate_tiles, east_parapet=False),
        {"part": "c18_roof_signal_mast_2x2", "x": 2, "y": 1},
        {"part": "c11_roof_hatch_1x1", "x": 5, "y": 3},
        *_slate_eave_span(0, 5, 8, right_cap=False),
        {
            "macro": "wall_span",
            "x": 0, "y": 6, "w": 8,
            "left": "sl_wall_plinth_l",
            "mids": ["sl_wall_plinth_m"],
            "right": "sl_wall_plinth_m",
        },
        # Twin canal bridge water arches (`x=1..2` & `x=4..5`, `y=6..7`) separated by cutwater pier `x=3`
        {"part": "c23_canal_arch_plinth_2x2", "x": 1, "y": 6},
        {"part": "c23_canal_arch_plinth_2x2", "x": 4, "y": 6},
        {"part": "c23_quay_pier_wall_2x1", "x": 6, "y": 7},
        {"part": "tw_win_arrow_slit_1w", "x": 0, "y": 6},
        {"part": "addon_lantern_lit", "x": 3, "y": 6},
        {"part": "c23_addon_mooring_posts_2x1", "x": 6, "y": 8},

        # Crisp vertical AO shadow seam along `x=7` (`y=3..7`) cast by forward watchtower!
        {"part": "c12_ao_seam_left_1x3", "x": 7, "y": 3},
        {"part": "c12_ao_seam_left_1x3", "x": 7, "y": 5},

        # --- Forward Right 4w 3-Story Slate-Parapet Watchtower Tollhouse (`x=8..11, y=0..8`, baseline `y=8`!) ---
        *_flat_parapet_deck(8, 0, 4, 2, slate_tiles),
        {"part": "c21_roof_watch_brazier_1x1", "x": 9, "y": 1},
        {"part": "c21_roof_flagpole_1x2", "x": 10, "y": 0},
        {
            "macro": "wall_span",
            "x": 8, "y": 3, "w": 4,
            "left": "sl_wall_ashlar_l",
            "mids": ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"],
            "right": "sl_wall_ashlar_r",
        },
        {"part": "sl_win_ashlar_lit_2w", "x": 9, "y": 3},
        {
            "macro": "wall_span",
            "x": 8, "y": 5, "w": 4,
            "left": "sl_wall_ashlar_l",
            "mids": ["sl_wall_ashlar_mB", "sl_wall_ashlar_mA"],
            "right": "sl_wall_ashlar_r",
        },
        {"part": "sl_win_lancet_pair_2w", "x": 9, "y": 5},
        {
            "macro": "wall_span",
            "x": 8, "y": 7, "w": 4,
            "left": "sl_wall_plinth_l",
            "mids": ["sl_wall_plinth_m"],
            "right": "sl_wall_plinth_r",
        },
        {"part": "c23_sign_toll_scale_1x1", "x": 8, "y": 7},
        {"part": "cavity_arch_2x2", "x": 9, "y": 7},
        {"part": "c09_banner_shield_1x2", "x": 11, "y": 7},
    ]
    buildings.append({
        "id": "c23_canal_bridge_tollhouse",
        "name": "운하 교각 통행세 징수소",
        "enName": "Canal Bridge-Arch Tollhouse",
        "description": "쌍둥이 석조 수문 아치 위로 신호기 마스트와 청석 평지붕 교량 회랑이 운하를 가로지르고, 우측 전방에 1칸 돌출된 3층 청석 평지붕 감시탑과 저울 문장 현판이 통행세를 거두는 교각 징수소.",
        "cat": "harbour",
        "interior": ["waiting_room", "guard_room"],
        "tags": [
            *COMMON_CANAL_TAGS,
            "통행세징수소", "교각", "운하교각", "수상검문소", "관문", "징수소", "아치교", "경비초소",
            "tollhouse", "canal-bridge", "bridge-house", "checkpoint", "toll-gate", "guardhouse",
        ],
        "width": 12,
        "height": 9,
        "stamps": b3_stamps,
        "doorEvents": [
            {
                "x": 9, "y": 7, "w": 2, "h": 2,
                "cavity": "cavity_arch_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    # =========================================================================
    # 4. `c23_waterside_flat_bistro` — 수변 테라스 평지붕 운하 카페 (11x9, large)
    #    `026`-Style Sunlit Plaster & Flemish-Terracotta Stepped Flat-Roof Bistro:
    #    - Forward Left 7w 2-Story Bistro (`x=0..6, y=1..8`) with Flemish brick flat deck,
    #      oak shade pergola, twin `c23_win_canal_balcony_2w` balconies & striped awnings!
    #    - Recessed Right 4w Waterside Kitchen & Gondola Mooring Terrace (`x=7..10, y=3..7`)!
    # =========================================================================
    b4_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 6, "y": 4},
        {"part": "bg_wall_slate1f_mA", "x": 6, "y": 6},

        # --- Recessed Right 4w Sunlit Kitchen Wing & Canal Mooring Apron (`x=7..10, y=2..7`, baseline `y=7`!) ---
        *_flat_parapet_deck(7, 3, 4, 1, flemish_brick_tiles, west_parapet=False),
        {"part": "c11_roof_chimney_flat_1x2", "x": 9, "y": 2},
        *_terra_eave_span(7, 5, 4, right_cap=True),
        {
            "macro": "wall_span",
            "x": 7, "y": 6, "w": 4,
            "left": "ci_wall_plaster1f_mA",
            "mids": ["ci_wall_plaster1f_mB", "ci_wall_plaster1f_mA"],
            "right": "ci_wall_plaster1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 6},
        {"part": "ci_win_green_flowerbox_2w", "x": 8, "y": 6},
        {"part": "c23_addon_mooring_posts_2x1", "x": 8, "y": 8},

        # --- Forward Left 7w 2-Story Sunlit Canal Bistro (`x=0..6, y=1..8`, baseline `y=8`!) ---
        *_flat_parapet_deck(0, 1, 7, 2, flemish_brick_tiles),
        {"part": "c12_roof_pergola_2x2", "x": 1, "y": 1},
        {"part": "c12_roof_planter_trim_2x1", "x": 4, "y": 2},
        {
            "macro": "wall_span",
            "x": 0, "y": 4, "w": 7,
            "left": "ci_wall_plaster2f_l",
            "mids": ["ci_wall_plaster2f_mA", "ci_wall_plaster2f_mB"],
            "right": "ci_wall_plaster2f_r",
        },
        {"part": "c23_win_canal_balcony_2w", "x": 1, "y": 4},
        {"part": "c23_win_canal_balcony_2w", "x": 4, "y": 4},
        *_terra_eave_span(0, 6, 7, right_cap=True),
        {"part": "c15_addon_lantern_string_2x1", "x": 2, "y": 6},
        {
            "macro": "wall_span",
            "x": 0, "y": 7, "w": 7,
            "left": "ci_wall_plaster1f_l",
            "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"],
            "right": "ci_wall_plaster1f_r",
        },
        {"part": "c14_sign_coffee_1x1", "x": 0, "y": 7},
        {"part": "c15_addon_bistro_awning_2x1", "x": 1, "y": 7},
        {"part": "c03_addon_tavern_table_2x1", "x": 1, "y": 8},
        {"part": "cavity_double_2x2", "x": 3, "y": 7},
        {"part": "tc_win_shop_awning_2w", "x": 5, "y": 7},
    ]
    buildings.append({
        "id": "c23_waterside_flat_bistro",
        "name": "수변 테라스 평지붕 운하 카페",
        "enName": "Waterside Pergola Flat-Roof Canal Bistro",
        "description": "따스한 테라코타 벽돌 평지붕 위 그늘 페르골라와 화분 난간, 2층 꽃 발코니·줄무늬 차양 야외석이 운하의 낭만을 자아내는 단차형 수변 카페·비스트로.",
        "cat": "harbour",
        "interior": ["tavern"],
        "tags": [
            *COMMON_CANAL_TAGS,
            "운하카페", "수변카페", "비스트로", "테라스", "페르골라", "노천카페", "주점", "발코니",
            "bistro", "canal-cafe", "waterfront-cafe", "tavern", "terrace", "pergola", "awning",
        ],
        "width": 11,
        "height": 9,
        "stamps": b4_stamps,
        "doorEvents": [
            {
                "x": 3, "y": 7, "w": 2, "h": 2,
                "cavity": "cavity_double_2x2",
                "doorClosed": "door_tavern_double_f0",
                "doorStrip": "door_tavern_double_strip",
            },
        ],
    })

    # =========================================================================
    # 5. `c23_quay_spice_warehouse` — 부두 석축 평지붕 향신료 창고 (12x10, large)
    #    - Recessed Left 4w 2-Story Brick & Quay-Stone Spice Counting Wing (`x=0..3, y=2..8`)
    #    - Forward Right (+1 tile SOUTH to `y=9`!) 8w 3-Story Heavy Brick & Quay-Stone
    #      Warehouse (`x=4..11, y=0..9`) with standing-seam copper roof, rooftop gantry
    #      crane (`c12_roof_cargo_hoist_2x2`), parapet hoist (`c23_roof_gondola_hoist_2x1`),
    #      and iron-ringed quay retaining masonry (`c23_quay_pier_wall_2x1`)!
    # =========================================================================
    b5_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 5},
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 7},

        # --- Recessed Left 4w Spice Assay & Tally Annex (`x=0..3, y=2..8`, baseline `y=8` = 1 tile north!) ---
        *_flat_parapet_deck(0, 2, 5, 2, copper_tiles, east_parapet=False),
        {"part": "c11_roof_skylight_2x1", "x": 1, "y": 3},
        {
            "macro": "wall_span",
            "x": 0, "y": 5, "w": 5,
            "left": "bg_wall_brick2f_l",
            "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
            "right": "bg_wall_brick2f_mA",
        },
        {"part": "bg_win_arch_lit_2w", "x": 1, "y": 5},
        {
            "macro": "wall_span",
            "x": 0, "y": 7, "w": 5,
            "left": "bg_wall_slate1f_l",
            "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
            "right": "bg_wall_slate1f_mA",
        },
        {"part": "c23_quay_pier_wall_2x1", "x": 0, "y": 8},
        {"part": "c14_sign_tea_spice_1x1", "x": 0, "y": 7},
        {"part": "bg_win_merchant_1w", "x": 2, "y": 7},
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 4},
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 6},

        # --- Forward Right 8w 3-Story Standing-Seam Spice Warehouse (`x=4..11, y=0..9`, baseline `y=9`!) ---
        *_flat_parapet_deck(4, 0, 8, 2, copper_tiles),
        {"part": "c12_roof_cargo_hoist_2x2", "x": 5, "y": 0},
        {"part": "c23_roof_gondola_hoist_2x1", "x": 8, "y": 2},
        # 3F Spice Loading Loft (`y=3..4`)
        {
            "macro": "wall_span",
            "x": 4, "y": 3, "w": 8,
            "left": "bg_wall_brick2f_l",
            "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
            "right": "bg_wall_brick2f_r",
        },
        {"part": "bg_win_arch_lit_2w", "x": 5, "y": 3},
        {"part": "c10_win_hayloft_door_2w", "x": 8, "y": 3},
        # 2F Bonded Storage Floor (`y=5..6`)
        {
            "macro": "wall_span",
            "x": 4, "y": 5, "w": 8,
            "left": "bg_wall_brick2f_l",
            "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
            "right": "bg_wall_brick2f_r",
        },
        {"part": "wt_win_net_shutter_2w", "x": 5, "y": 5},
        {"part": "wt_win_net_shutter_2w", "x": 8, "y": 5},
        # Stone Tie-Course (`y=7`)
        {
            "macro": "band_span",
            "x": 4, "y": 7, "w": 8,
            "left": "bg_band_l",
            "mids": ["bg_band_m"],
            "right": "bg_band_r",
        },
        # 1F Heavy Quay Retaining Base (`y=8..9`)
        {
            "macro": "wall_span",
            "x": 4, "y": 8, "w": 8,
            "left": "bg_wall_slate1f_l",
            "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
            "right": "bg_wall_slate1f_r",
        },
        {"part": "c23_quay_pier_wall_2x1", "x": 4, "y": 9},
        {"part": "c23_quay_pier_wall_2x1", "x": 8, "y": 9},
        {"part": "addon_lantern_lit", "x": 5, "y": 8},
        {"part": "cavity_double_2x2", "x": 6, "y": 8},
        {"part": "c06_sign_anchor_1x1", "x": 8, "y": 8},
        {"part": "c02_addon_goods_crates_2x1", "x": 10, "y": 9},
    ]
    buildings.append({
        "id": "c23_quay_spice_warehouse",
        "name": "부두 석축 평지붕 향신료 창고",
        "enName": "Quayside Flat-Roof Spice Warehouse",
        "description": "철제 계류 고리가 박힌 중후한 부두 석축 기단 위로 적벽돌 3층 향신료 창고와 청동록 거멀접기 평지붕 크레인·도르래가 위용을 뽐내는 수변 무역 창고.",
        "cat": "harbour",
        "interior": ["warehouse", "storeroom"],
        "tags": [
            *COMMON_CANAL_TAGS,
            "향신료창고", "무역창고", "보세창고", "부두석축", "화물크레인", "도르래", "창고",
            "spice-warehouse", "quay-warehouse", "warehouse", "storeroom", "crane", "hoist", "trade",
        ],
        "width": 12,
        "height": 10,
        "stamps": b5_stamps,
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
    # 6. `c23_venetian_merchant_palazzo` — 수변 백대리석 평지붕 상인궁 (13x10, large)
    #    - Forward Left 8w Grand White-Marble Palazzo (`x=0..7, y=0..9`, baseline `y=9`)
    #      with sculpted marble balustrade flat roof, estate cupola, trefoil Gothic
    #      window & twin `c23_win_canal_balcony_2w` balconies!
    #    - Recessed Right 5w Venetian Pointed-Arch Canal Loggia Wing (`x=8..12, y=2..8`,
    #      baseline `y=8` = 1 tile north!) with `eu_venice_arcade_5w` & striped gondola poles!
    # =========================================================================
    b6_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 7, "y": 5},
        {"part": "bg_wall_slate1f_mA", "x": 7, "y": 7},

        # --- Recessed Right 5w Venetian Pointed-Arch Canal Loggia Wing (`x=8..12, y=1..8`, baseline `y=8`!) ---
        *_marble_parapet_deck(8, 1, 5, 2, marble_tiles, west_parapet=False, east_parapet=True),
        {"part": "c20_roof_cypress_urn_1x2", "x": 11, "y": 0},
        {
            "macro": "wall_span",
            "x": 8, "y": 4, "w": 5,
            "left": "eu_venice_diaper_mA",
            "mids": ["eu_venice_diaper_mB", "eu_venice_diaper_mA"],
            "right": "eu_venice_diaper_r",
        },
        {"part": "c23_win_canal_balcony_2w", "x": 9, "y": 4},
        {"part": "sl_win_balustrade_1w", "x": 11, "y": 4},
        {"part": "eu_venice_arcade_5w", "x": 8, "y": 6},
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 6},
        {"part": "c23_addon_mooring_posts_2x1", "x": 9, "y": 9},

        # --- Forward Left 8w Grand White-Marble Canal Palazzo (`x=0..7, y=0..9`, baseline `y=9`!) ---
        *_marble_parapet_deck(0, 0, 8, 3, marble_tiles),
        {"part": "c20_roof_cypress_urn_1x2", "x": 1, "y": 0},
        {"part": "c08_crown_estate_cupola_2x2", "x": 3, "y": 0},
        {"part": "c20_roof_cypress_urn_1x2", "x": 6, "y": 0},
        *_marble_eave_span(0, 4, 8),
        {
            "macro": "wall_span",
            "x": 0, "y": 5, "w": 8,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "c23_win_canal_balcony_2w", "x": 1, "y": 5},
        {"part": "eu_venice_win_trefoil_2w", "x": 3, "y": 5},
        {"part": "c23_win_canal_balcony_2w", "x": 5, "y": 5},
        {
            "macro": "band_span",
            "x": 0, "y": 7, "w": 8,
            "left": "rm_band_l",
            "mids": ["rm_band_m"],
            "right": "rm_band_r",
        },
        {"part": "c08_crest_pediment_2x1", "x": 3, "y": 7},
        {
            "macro": "wall_span",
            "x": 0, "y": 8, "w": 8,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "c23_quay_pier_wall_2x1", "x": 0, "y": 9},
        {"part": "c23_quay_pier_wall_2x1", "x": 6, "y": 9},
        {"part": "addon_lantern_lit", "x": 1, "y": 8},
        {"part": "ge_portico_col_1x2", "x": 2, "y": 8},
        {"part": "rm_cavity_marble_2x2", "x": 3, "y": 8},
        {"part": "ge_portico_col_1x2", "x": 5, "y": 8},
        {"part": "c23_sign_ferry_boat_1x1", "x": 6, "y": 8},
    ]
    buildings.append({
        "id": "c23_venetian_merchant_palazzo",
        "name": "수변 백대리석 평지붕 상인궁",
        "enName": "Venetian White-Marble Canal Palazzo",
        "description": "조각된 백대리석 난간 평지붕과 팔각 쿠폴라, 베네치아식 트레포일 창과 꽃 발코니가 빛나는 본관 옆으로, 첨두아치 수상 로지아와 줄무늬 곤돌라 계류 기둥이 단차지게 펼쳐진 대상인의 수변 궁전.",
        "cat": "harbour",
        "interior": ["great_hall", "house"],
        "tags": [
            *COMMON_CANAL_TAGS,
            "상인궁", "베네치아", "팔라초", "백대리석", "수상궁전", "로지아", "곤돌라", "대저택",
            "venetian", "palazzo", "canal-palace", "marble", "loggia", "merchant-prince", "great-hall",
        ],
        "width": 13,
        "height": 10,
        "stamps": b6_stamps,
        "doorEvents": [
            {
                "x": 3, "y": 8, "w": 2, "h": 2,
                "cavity": "rm_cavity_marble_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    # =========================================================================
    # 7. `c23_canal_ferry_terminal` — 운하 나룻배 선착장 대합실 (10x8, large)
    #    - Forward Left 6w Weathered-Timber & Stone Flat-Deck Ferry Waiting Hall
    #      (`x=0..5, y=0..7`, baseline `y=7`) with departure clock, awning & ferry sign!
    #    - Recessed Right 4w Ticket Booth & Mooring Pier (`x=6..9, y=2..6`, baseline `y=6`!)
    # =========================================================================
    b7_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 5, "y": 5},

        # --- Recessed Right 4w Ferry Ticket Booth & Mooring Apron (`x=6..9, y=2..6`, baseline `y=6`!) ---
        *_flat_parapet_deck(6, 2, 4, 2, timber_tiles, west_parapet=False),
        {"part": "c11_roof_hatch_1x1", "x": 8, "y": 3},
        {
            "macro": "wall_span",
            "x": 6, "y": 5, "w": 4,
            "left": "tc_wall_stone1f_mA",
            "mids": ["tc_wall_stone1f_mB", "tc_wall_stone1f_mA"],
            "right": "tc_wall_stone1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 5},
        {"part": "tc_win_shop_awning_2w", "x": 7, "y": 5},
        {"part": "c23_addon_mooring_posts_2x1", "x": 7, "y": 7},

        # --- Forward Left 6w Weathered-Timber Flat-Deck Passenger Depot (`x=0..5, y=0..7`, baseline `y=7`!) ---
        *_flat_parapet_deck(0, 1, 6, 3, timber_tiles),
        {"part": "c19_roof_civic_clock_2x2", "x": 2, "y": 0},
        {"part": "c11_roof_skylight_2x1", "x": 2, "y": 2},
        {
            "macro": "band_span",
            "x": 0, "y": 5, "w": 6,
            "left": "wt_band_l",
            "mids": ["wt_band_m"],
            "right": "wt_band_r",
        },
        {"part": "c06_addon_market_awning_4x1", "x": 1, "y": 5},
        {
            "macro": "wall_span",
            "x": 0, "y": 6, "w": 6,
            "left": "wt_wall_cobble1f_l",
            "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
            "right": "wt_wall_cobble1f_r",
        },
        {"part": "c23_quay_pier_wall_2x1", "x": 0, "y": 7},
        {"part": "c23_sign_ferry_boat_1x1", "x": 0, "y": 6},
        {"part": "addon_lantern_lit", "x": 1, "y": 6},
        {"part": "cavity_double_2x2", "x": 2, "y": 6},
        {"part": "wt_win_timber_lit_2w", "x": 4, "y": 6},
    ]
    buildings.append({
        "id": "c23_canal_ferry_terminal",
        "name": "운하 나룻배 선착장 대합실",
        "enName": "Canal Ferry & Water-Taxi Terminal",
        "description": "출항 시각을 알리는 옥상 시계탑과 널빤지 평지붕, 나룻배 현판·푸른 차양을 갖춘 승객 대합실 옆으로, 1칸 물러선 매표소 창구와 계류 말뚝이 놓인 운하 나루터 선착장.",
        "cat": "harbour",
        "interior": ["waiting_room"],
        "tags": [
            *COMMON_CANAL_TAGS,
            "선착장", "나룻배", "대합실", "수상택시", "여객터미널", "나루터", "매표소", "계류장",
            "ferry-terminal", "water-taxi", "ferry-depot", "waiting-room", "pier", "ticket-booth",
        ],
        "width": 10,
        "height": 8,
        "stamps": b7_stamps,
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
    # 8. `c23_twin_canal_rowhouses` — 쌍둥이 운하 협소 주택 (10x10, medium, 2 entrances)
    #    2 connected narrow 5w canal townhouses with 2-tile stepped roof heights,
    #    continuous ground baseline (`row 9` across all `cols 0..9`), 2 independent
    #    entrances, and contrasting Flemish-Brick vs Slate flat roofs!
    #    - Left House (`x=0..4, y=0..9`, baseline `y=9`): 3F Red-Brick + Brick Flat Roof
    #    - Right House (`x=5..9, y=1..9`, baseline `y=9`): 2F Plaster + Slate Flat Roof
    # =========================================================================
    b8_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 3},
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 5},
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 7},
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 8},

        # --- Right 5w 2-Story Plaster & Slate-Roof Canal Home (`x=5..9, y=1..9`, baseline `y=9`!) ---
        *_flat_parapet_deck(5, 2, 5, 2, slate_tiles, west_parapet=False, east_parapet=True),
        {"part": "c11_roof_skylight_2x1", "x": 6, "y": 3},
        {"part": "c11_roof_chimney_flat_1x2", "x": 8, "y": 1},
        {
            "macro": "wall_span",
            "x": 5, "y": 5, "w": 5,
            "left": "nr_wall_plank2f_party_r",
            "mids": ["ci_wall_plaster2f_mA", "ci_wall_plaster2f_mB"],
            "right": "ci_wall_plaster2f_r",
        },
        {"part": "c18_win_blue_shutter_2w", "x": 6, "y": 5},
        {"part": "ci_win_green_1w", "x": 8, "y": 5},
        {
            "macro": "band_span",
            "x": 5, "y": 7, "w": 5,
            "left": "nr_band_oak_party_r",
            "mids": ["nr_band_oak_m"],
            "right": "nr_band_oak_r",
        },
        {
            "macro": "wall_span",
            "x": 5, "y": 8, "w": 5,
            "left": "nr_wall_stone1f_party_r",
            "mids": ["nr_wall_stone1f_mA", "nr_wall_stone1f_mB"],
            "right": "nr_wall_stone1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 3},
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 7},
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 8},
        {"part": "c01_sign_home_wreath_1x1", "x": 5, "y": 8},
        {"part": "addon_lantern_lit", "x": 6, "y": 8},
        {"part": "cavity_single_1x2", "x": 7, "y": 8},
        {"part": "nr_win_narrow_shop_1w", "x": 8, "y": 8},

        # --- Left Forward 5w 3-Story Red-Brick & Flemish-Brick-Roof Canal Home (`x=0..4, y=0..9`, baseline `y=9`!) ---
        *_flat_parapet_deck(0, 0, 5, 2, flemish_brick_tiles),
        {"part": "c01_chimney_brick_cottage_1x2", "x": 0, "y": 0},
        {"part": "c23_roof_gondola_hoist_2x1", "x": 2, "y": 2},
        # 3F Attic (`y=3..4`)
        {
            "macro": "wall_span",
            "x": 0, "y": 3, "w": 5,
            "left": "bg_wall_brick2f_l",
            "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
            "right": "bg_wall_brick2f_r",
        },
        {"part": "bg_win_arch_lit_2w", "x": 1, "y": 3},
        {"part": "bg_win_merchant_1w", "x": 3, "y": 3},
        # 2F Canal Balcony Salon (`y=5..6`)
        {
            "macro": "wall_span",
            "x": 0, "y": 5, "w": 5,
            "left": "bg_wall_brick2f_l",
            "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
            "right": "bg_wall_brick2f_r",
        },
        {"part": "c23_win_canal_balcony_2w", "x": 1, "y": 5},
        {"part": "bg_win_merchant_1w", "x": 3, "y": 5},
        # Stone Belt (`y=7`)
        {
            "macro": "band_span",
            "x": 0, "y": 7, "w": 5,
            "left": "bg_band_l",
            "mids": ["bg_band_m"],
            "right": "bg_band_r",
        },
        # 1F Ground Entrance (`y=8..9`)
        {
            "macro": "wall_span",
            "x": 0, "y": 8, "w": 5,
            "left": "bg_wall_slate1f_l",
            "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
            "right": "bg_wall_slate1f_r",
        },
        {"part": "addon_lantern_lit", "x": 0, "y": 8},
        {"part": "cavity_single_1x2", "x": 1, "y": 8},
        {"part": "c01_win_curtain_cottage_2w", "x": 2, "y": 8},
    ]
    buildings.append({
        "id": "c23_twin_canal_rowhouses",
        "name": "쌍둥이 운하 협소 주택",
        "enName": "Twin Stepped Canal Rowhouses",
        "description": "붉은 벽돌 평지붕과 화물 도르래·발코니를 갖춘 좌측 3층 주택과, 청석 평지붕·파란 덧창을 얹고 층고를 낮춰 나란히 맞물린 우측 2층 회벽 주택이 두 현관을 여는 쌍둥이 운하 연립가.",
        "cat": "harbour",
        "interior": ["house", "living"],
        "tags": [
            *COMMON_CANAL_TAGS,
            "쌍둥이주택", "연립주택", "운하연립", "협소주택", "로우하우스", "듀플렉스", "민가",
            "twin-rowhouses", "rowhouses", "duplex", "canal-homes", "townhouses", "house", "living",
        ],
        "width": 10,
        "height": 10,
        "stamps": b8_stamps,
        "doorEvents": [
            {
                "x": 1, "y": 8, "w": 1, "h": 2,
                "cavity": "cavity_single_1x2",
                "doorClosed": "door_oak_single_f0",
                "doorStrip": "door_oak_single_strip",
            },
            {
                "x": 7, "y": 8, "w": 1, "h": 2,
                "cavity": "cavity_single_1x2",
                "doorClosed": "door_oak_single_f0",
                "doorStrip": "door_oak_single_strip",
            },
        ],
    })

    # =========================================================================
    # 9. `c23_sluice_gate_control` — 운하 갑문·수위 관리소 (11x9, large)
    #    - Recessed Left 4w Fortified Granite Watch-Wing (`x=0..3, y=0..7`, baseline `y=7`!)
    #      with brazier, flagpole & battered granite quay retaining base!
    #    - Forward Right (+1 tile SOUTH to `y=8`!) 7w Heavy Ashlar Flat-Parapet Sluice
    #      Machinery Hall (`x=4..10, y=1..8`) with `c23_canal_arch_plinth_2x2` sluice arch,
    #      `c16_roof_gear_vent_2x2` winch wheel & `c23_roof_gondola_hoist_2x1` chain hoist!
    # =========================================================================
    b9_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 5},
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 6},

        # --- Recessed Left 4w Fortified Granite Lock-Keeper Watch-Wing (`x=0..3, y=0..7`, baseline `y=7`!) ---
        *_flat_parapet_deck(0, 0, 4, 2, fort_stone_tiles, east_parapet=True),
        {"part": "c21_roof_watch_brazier_1x1", "x": 1, "y": 1},
        {"part": "c21_roof_flagpole_1x2", "x": 2, "y": 0},
        {
            "macro": "wall_span",
            "x": 0, "y": 3, "w": 4,
            "left": "cf_wall_granite_l",
            "mids": ["cf_wall_granite_mA", "cf_wall_granite_mB"],
            "right": "cf_wall_granite_r",
        },
        {"part": "cf_win_granite_2w", "x": 1, "y": 3},
        {
            "macro": "band_span",
            "x": 0, "y": 5, "w": 5,
            "left": "sl_band_cornice_l",
            "mids": ["sl_band_cornice_m"],
            "right": "sl_band_cornice_m",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 6, "w": 5,
            "left": "cf_wall_granite_pl",
            "mids": ["cf_wall_granite_pmA", "cf_wall_granite_pmB"],
            "right": "cf_wall_granite_pmA",
        },
        {"part": "c23_quay_pier_wall_2x1", "x": 0, "y": 7},
        {"part": "tw_win_arrow_slit_1w", "x": 2, "y": 6},
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 5},

        # --- Forward Right 7w Heavy Ashlar Sluice-Gate Machinery Hall (`x=4..10, y=1..8`, baseline `y=8`!) ---
        *_flat_parapet_deck(4, 2, 7, 2, slate_tiles),
        {"part": "c16_roof_gear_vent_2x2", "x": 5, "y": 1},
        {"part": "c23_roof_gondola_hoist_2x1", "x": 8, "y": 4},
        {
            "macro": "wall_span",
            "x": 4, "y": 5, "w": 7,
            "left": "sl_wall_ashlar_l",
            "mids": ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"],
            "right": "sl_wall_ashlar_r",
        },
        {"part": "sl_win_ashlar_lit_2w", "x": 5, "y": 5},
        {"part": "c16_sign_gear_1x1", "x": 7, "y": 5},
        {"part": "sl_win_ashlar_day_2w", "x": 8, "y": 5},
        {
            "macro": "wall_span",
            "x": 4, "y": 7, "w": 7,
            "left": "sl_wall_plinth_l",
            "mids": ["sl_wall_plinth_m"],
            "right": "sl_wall_plinth_r",
        },
        {"part": "c23_canal_arch_plinth_2x2", "x": 5, "y": 7},
        {"part": "c23_sign_toll_scale_1x1", "x": 4, "y": 7},
        {"part": "addon_lantern_lit", "x": 7, "y": 7},
        {"part": "cavity_arch_2x2", "x": 8, "y": 7},
        {"part": "c18_addon_buoy_ropes_1x2", "x": 10, "y": 7},
    ]
    buildings.append({
        "id": "c23_sluice_gate_control",
        "name": "운하 갑문·수위 관리소",
        "enName": "Canal Sluice-Gate & Lock Control House",
        "description": "옥상 톱니 권양기 환기구와 인양 체인 보, 하부 석조 배수 수문 아치를 갖춘 다듬돌 갑문 기계동 옆으로 화강암 감시 익랑이 1칸 물러선 운하 수위·갑문 관리소.",
        "cat": "harbour",
        "interior": ["workshop", "waiting_room"],
        "tags": [
            *COMMON_CANAL_TAGS,
            "갑문", "수위관리소", "갑문관리소", "수문기계실", "권양기", "톱니", "치수청",
            "sluice-gate", "canal-lock", "water-control", "gear-vent", "lockhouse", "workshop",
        ],
        "width": 11,
        "height": 9,
        "stamps": b9_stamps,
        "doorEvents": [
            {
                "x": 8, "y": 7, "w": 2, "h": 2,
                "cavity": "cavity_arch_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    # =========================================================================
    # 10. `c23_waterfront_art_gallery` — 수변 천창 평지붕 화랑·살롱 (12x9, large)
    #     - Recessed 12w Serene Pale-Limestone & Glass-Skylight Canal Gallery Hall
    #       (`x=0..11, y=0..7`, baseline `y=7`!) crowned with central `c17_roof_glass_lantern_3x2`
    #       & twin studio skylights + `c23_win_canal_balcony_2w` balconies!
    #     - Forward-Projecting (+1 tile SOUTH to `y=8`!) 4w Classical Marble Portico
    #       (`x=4..7, y=5..8`) flanked by canal mooring pilings & marble garden statue!
    # =========================================================================
    b10_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 6},
        {"part": "bg_wall_slate1f_mA", "x": 7, "y": 6},

        # --- Recessed 12w Serene Pale-Limestone & Glass-Skylight Gallery (`x=0..11, y=0..7`, baseline `y=7`!) ---
        *_marble_parapet_deck(0, 0, 12, 2, marble_tiles),
        {"part": "c11_roof_skylight_2x1", "x": 1, "y": 1},
        {"part": "c17_roof_glass_lantern_3x2", "x": 4, "y": 0},
        {"part": "c11_roof_skylight_2x1", "x": 9, "y": 1},
        {
            "macro": "wall_span",
            "x": 0, "y": 3, "w": 12,
            "left": "ge_wall_stone_l",
            "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"],
            "right": "ge_wall_stone_r",
        },
        {"part": "c23_win_canal_balcony_2w", "x": 1, "y": 3},
        {"part": "rm_win_rose_oculus_2w", "x": 5, "y": 3},
        {"part": "c23_win_canal_balcony_2w", "x": 9, "y": 3},
        {
            "macro": "band_span",
            "x": 0, "y": 5, "w": 12,
            "left": "ge_band_stone_l",
            "mids": ["ge_band_stone_m"],
            "right": "ge_band_stone_r",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 6, "w": 12,
            "left": "ge_wall_plinth_l",
            "mids": ["ge_wall_plinth_m"],
            "right": "ge_wall_plinth_r",
        },
        {"part": "sl_win_ashlar_day_2w", "x": 1, "y": 6},
        {"part": "c15_sign_music_note_1x1", "x": 3, "y": 6},
        {"part": "addon_lantern_lit", "x": 8, "y": 6},
        {"part": "sl_win_ashlar_day_2w", "x": 9, "y": 6},
        {"part": "c17_addon_marble_statue_1x2", "x": 11, "y": 6},
        {"part": "c23_addon_mooring_posts_2x1", "x": 1, "y": 8},
        {"part": "c01_addon_flowerbed_2x1", "x": 9, "y": 8},

        # Vertical AO shadow seams flanking the +1 tile forward gallery portico (`x=3` & `x=8`)
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 6},

        # --- Forward-Projecting (+1 tile SOUTH to `y=8`!) 4w Classical Portico (`x=4..7, y=5..8`) ---
        *_marble_parapet_deck(4, 5, 4, 1, marble_tiles),
        {"part": "c08_crest_pediment_2x1", "x": 5, "y": 6},
        {
            "macro": "wall_span",
            "x": 4, "y": 7, "w": 4,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "ge_portico_col_1x2", "x": 4, "y": 7},
        {"part": "rm_cavity_marble_2x2", "x": 5, "y": 7},
        {"part": "ge_portico_col_1x2", "x": 7, "y": 7},
    ]
    buildings.append({
        "id": "c23_waterfront_art_gallery",
        "name": "수변 천창 평지붕 화랑·살롱",
        "enName": "Skylight Flat-Roof Canal Art Gallery",
        "description": "대형 유리 채광 천창이 얹힌 백석 난간 평지붕 본관 앞으로 고전 대리석 열주 현관이 1칸 돌출되고, 수변 앞마당에 대리석 조각상과 곤돌라 계류 기둥이 놓인 운하 화랑·예술 살롱.",
        "cat": "harbour",
        "interior": ["study", "shop"],
        "tags": [
            *COMMON_CANAL_TAGS,
            "화랑", "미술관", "갤러리", "예술살롱", "천창", "아틀리에", "전시관", "조각상",
            "art-gallery", "gallery", "salon", "atelier", "skylight", "museum", "study", "shop",
        ],
        "width": 12,
        "height": 9,
        "stamps": b10_stamps,
        "doorEvents": [
            {
                "x": 5, "y": 7, "w": 2, "h": 2,
                "cavity": "rm_cavity_marble_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    return buildings


def main() -> None:
    new_parts = author_c23_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])
    buildings = build_10_canal_waterfront_buildings()
    pack_doc = emit_pack_outputs(
        PACK_SLUG,
        PACK_TITLE,
        OUT_DIR,
        buildings,
        lib,
        featured_gif_index=1,
    )
    summary_rows = [
        f"  - {b['id']:32s} {b['width']:2d}x{b['height']:2d}  tier={b['tier']:6s}  doors={len(b['doorEvents'])}  dual={b['dualCells']}"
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
