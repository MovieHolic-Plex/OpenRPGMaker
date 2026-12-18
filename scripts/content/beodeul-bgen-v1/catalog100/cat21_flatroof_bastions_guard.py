#!/usr/bin/env python3
"""Category 21 (`cat21_flatroof_bastions_guard` — 평지붕 성채·보루·감옥·병영 10종) Builder.

Built strictly to the `building-gen-v2` Spatial Depth Laws (`SD1`–`SD5`) and the
`#026` / `cat11` / `cat12` clean stepped flat-roof architectural language:

Part A — 8 Locked-Palette Signature Fortress Flat-Roof Parts (`c21_*`):
  1. `c21_slab_fort_stone_a` (`1x1`)       — heavy dressed granite battlement walkway slab A
  2. `c21_slab_fort_stone_b` (`1x1`)       — heavy dressed granite battlement walkway slab B
  3. `c21_slab_basalt_flat_a` (`1x1`)      — grim dark basalt flat prison/armory roof slab A
  4. `c21_slab_basalt_flat_b` (`1x1`)      — grim dark basalt flat prison/armory roof slab B
  5. `c21_roof_ballista_2x2` (`2x2`)       — torsion crossbow ballista turret on iron swivel ring
  6. `c21_roof_watch_brazier_1x1` (`1x1`)  — glowing forged-iron rampart watch-fire brazier
  7. `c21_roof_flagpole_1x2` (`1x2`)       — tall crimson-and-gold garrison standard flagpole
  8. `c21_addon_archery_target_1x2` (`1x2`)— coiled-straw archery target on timber easel

Part B — 10 Dramatically Diverse Fortified Flat-Roof Buildings (`cat: "castle"`):
  1. `c21_square_flat_watchblock`     — 소형 평지붕 석조 경비 망루 (6x7)
  2. `c21_crenellated_flat_gatehouse` — 2단 평지붕 성문루·검문소 (14x10)
  3. `c21_lplan_watch_barracks`       — L자 평지붕 도시 경비대 병영 (12x9)
  4. `c21_basalt_flat_prison`         — 현무암 평지붕 중범죄 감옥 (12x9)
  5. `c21_archery_ballista_bastion`   — 평지붕 쇠뇌·궁수 보루 (12x9, featured GIF)
  6. `c21_offset_turret_citadel`      — 돌출 원통망루 평지붕 성채 별관 (13x10)
  7. `c21_siege_engineer_armory`      — 평지붕 공성·무기고 (11x9)
  8. `c21_tplan_command_hq`           — T자 평지붕 사령부 본관 (14x10)
  9. `c21_tiered_fortress_donjon`     — 3단 평지붕 대성채 천수각 (16x12)
 10. `c21_courtyard_cavalry_garrison` — U자 중정 평지붕 기병대 주둔지 (14x11)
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

PACK_SLUG = "cat21_flatroof_bastions_guard"
PACK_TITLE = "평지붕 성채·보루·감옥·병영 10종"
OUT_DIR = BGEN_ROOT / "catalog100" / PACK_SLUG
PARTS_DIR = OUT_DIR / "parts"

# =============================================================================
# Locked 91-color Beodeul City palette tokens (`beodeul-city.json`, zero #000000)
# =============================================================================
BAS_DK0 = pal_color("#201e45")
BAS_DK1 = pal_color("#212d42")
BLU_MD = pal_color("#524cb1")

I0 = pal_color("#262729")
I1 = pal_color("#37383c")
I2 = pal_color("#4b4b52")
I3 = pal_color("#5a5b62")
I_TL = pal_color("#5b6667")
S_DK = pal_color("#777579")
S_SL = pal_color("#797a84")
S_WM = pal_color("#8d8c84")
S_SHD = pal_color("#928484")
S_MRT = pal_color("#929391")
S_MD = pal_color("#a8aaa7")
S_LT0 = pal_color("#c4c6c3")
S_LT1 = pal_color("#c5c7c4")
S_CRM = pal_color("#dee0dd")
S_WHT = pal_color("#f7fdff")

# Oak / Timber / Straw / Rope ramp
W0 = pal_color("#22150c")
W1 = pal_color("#312210")
W2 = pal_color("#452a17")
W3 = pal_color("#573921")
W4 = pal_color("#6f4725")
W5 = pal_color("#885a26")
W6 = pal_color("#ae6930")
W_HI = pal_color("#c69250")

# Crimson Heraldry, Watch-Fire & Brass/Gold
R1 = pal_color("#502120")
R2 = pal_color("#6b2c2b")
R3 = pal_color("#7f3433")
R4 = pal_color("#923b3a")
R_BRT = pal_color("#a40100")

FLM0 = pal_color("#b85530")
FLM1 = pal_color("#c97a33")
G_GOLD = pal_color("#fbc10d")
G_PALE = pal_color("#f0df97")


class GridCanvas:
    """Deterministic 16px-grid RGBA pixel canvas with strict 2-layer checks."""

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

    def to_opaque_image(self) -> Image.Image:
        assert bool((self.arr[:, :, 3] == 255).all()), "Slab part must be 100% opaque"
        return Image.fromarray(self.arr, mode="RGBA")

    def to_overlay_image(self) -> Image.Image:
        for ty in range(self.ht):
            for tx in range(self.wt):
                sub = self.arr[ty * 16 : (ty + 1) * 16, tx * 16 : (tx + 1) * 16, 3]
                assert not bool((sub == 255).all()), (
                    f"Overlay sub-cell ({tx},{ty}) is 100% opaque; must keep transparent edges"
                )
        return Image.fromarray(self.arr, mode="RGBA")


# =============================================================================
# PART A — AUTHOR 8 NEW `c21_*` FORTRESS FLAT-ROOF PARTS
# =============================================================================


def _make_slab_fort_stone(variant: str) -> Image.Image:
    """`1x1` Heavy dressed granite fortress battlement walkway paving slab."""
    cv = GridCanvas(1, 1)
    if variant == "a":
        cv.rect(0, 0, 15, 7, S_LT0)
        cv.rect(0, 8, 15, 15, S_MD)
        cv.rect(1, 1, 8, 6, S_LT1)
        cv.rect(10, 1, 15, 6, S_LT0)
        cv.rect(0, 9, 3, 14, S_LT0)
        cv.rect(5, 9, 14, 14, S_LT1)
        cv.hline(5, 14, 13, S_MD)
        cv.hline(0, 15, 0, S_CRM)
        cv.hline(0, 15, 7, S_DK)
        cv.hline(0, 15, 8, S_CRM)
        cv.hline(0, 15, 15, S_DK)
        cv.vline(9, 0, 7, S_DK)
        cv.vline(10, 1, 6, S_CRM)
        cv.vline(4, 8, 15, S_DK)
        cv.vline(5, 9, 14, S_CRM)
        cv.px(3, 3, S_WM)
        cv.px(12, 4, S_MRT)
        cv.px(8, 7, I2)
        cv.px(9, 7, I2)
        cv.px(11, 11, S_WM)
    else:
        cv.rect(0, 0, 15, 7, S_MD)
        cv.rect(0, 8, 15, 15, S_LT0)
        cv.rect(0, 1, 5, 6, S_LT0)
        cv.rect(7, 1, 15, 6, S_LT1)
        cv.rect(1, 9, 11, 14, S_LT0)
        cv.rect(13, 9, 15, 14, S_MD)
        cv.hline(1, 11, 9, S_CRM)
        cv.hline(0, 15, 0, S_CRM)
        cv.hline(0, 15, 7, S_DK)
        cv.hline(0, 15, 8, S_CRM)
        cv.hline(0, 15, 15, S_DK)
        cv.vline(6, 0, 7, S_DK)
        cv.vline(7, 1, 6, S_CRM)
        cv.vline(12, 8, 15, S_DK)
        cv.vline(13, 9, 14, S_LT1)
        cv.px(2, 4, S_SHD)
        cv.px(10, 3, S_MRT)
        cv.px(5, 12, S_WM)
        cv.px(12, 15, I2)
    return cv.to_opaque_image()


def _make_slab_basalt_flat(variant: str) -> Image.Image:
    """`1x1` Grim dark basalt flat prison/armory fireproof roof slab."""
    cv = GridCanvas(1, 1)
    if variant == "a":
        cv.rect(0, 0, 15, 7, I2)
        cv.rect(0, 8, 15, 15, I1)
        cv.rect(1, 1, 9, 6, I3)
        cv.rect(11, 1, 15, 6, I2)
        cv.rect(0, 9, 4, 14, I2)
        cv.rect(6, 9, 14, 14, I3)
        cv.hline(6, 14, 13, I2)
        cv.hline(0, 15, 0, S_SL)
        cv.hline(0, 15, 7, BAS_DK0)
        cv.hline(0, 15, 8, S_DK)
        cv.hline(0, 15, 15, BAS_DK0)
        cv.vline(10, 0, 7, BAS_DK0)
        cv.vline(11, 1, 6, S_DK)
        cv.vline(5, 8, 15, BAS_DK0)
        cv.vline(6, 9, 14, S_SL)
        cv.px(3, 3, I_TL)
        cv.px(13, 4, BAS_DK1)
        cv.px(9, 11, I_TL)
    else:
        cv.rect(0, 0, 15, 7, I1)
        cv.rect(0, 8, 15, 15, I2)
        cv.rect(0, 1, 4, 6, I2)
        cv.rect(6, 1, 14, 6, I3)
        cv.rect(1, 9, 10, 14, I2)
        cv.rect(12, 9, 15, 14, I3)
        cv.hline(6, 14, 1, S_SL)
        cv.hline(0, 15, 0, S_DK)
        cv.hline(0, 15, 7, BAS_DK0)
        cv.hline(0, 15, 8, S_SL)
        cv.hline(0, 15, 15, BAS_DK0)
        cv.vline(5, 0, 7, BAS_DK0)
        cv.vline(6, 1, 6, S_SL)
        cv.vline(11, 8, 15, BAS_DK0)
        cv.vline(12, 9, 14, S_DK)
        cv.px(8, 4, I_TL)
        cv.px(3, 12, BAS_DK1)
        cv.px(7, 11, S_DK)
    return cv.to_opaque_image()


def _make_roof_ballista_2x2() -> Image.Image:
    """`2x2` (`32x32`) Defensive oak & forged-iron torsion crossbow ballista on swivel ring."""
    cv = GridCanvas(2, 2)

    # 1. Bolted circular forged-iron swivel turntable base (`x=7..24, y=13..27`)
    for y in range(13, 28):
        for x in range(7, 25):
            dx = (x - 15.5) / 8.5
            dy = (y - 20.0) / 7.0
            d2 = dx * dx + dy * dy
            if 0.68 <= d2 <= 1.05:
                cv.px(x, y, I0 if y >= 24 else (S_MD if y <= 15 else I2))
            elif d2 < 0.68 and (abs(x - 15.5) <= 1.6 or abs(y - 20.0) <= 1.2):
                cv.px(x, y, I1)
    for rx, ry in ((9, 16), (22, 16), (8, 21), (23, 21), (12, 26), (19, 26)):
        cv.px(rx, ry, S_CRM)

    # 2. Heavy timber pintle mount & rear winch stock (`x=13..18, y=6..27`)
    cv.rect(13, 6, 18, 27, W1)
    cv.rect(14, 6, 17, 26, W4)
    cv.vline(14, 6, 26, W_HI)
    cv.vline(17, 6, 26, W2)
    cv.hline(10, 21, 7, I0)
    cv.hline(10, 21, 8, S_MD)
    cv.rect(12, 6, 19, 9, I2)
    cv.hline(13, 18, 6, S_LT1)
    cv.px(10, 7, W_HI)
    cv.px(21, 7, W_HI)

    # 3. Massive front torsion frame & twin bronze-capped sinew skeins (`x=9..22, y=17..22`)
    cv.rect(9, 17, 22, 22, I0)
    cv.rect(10, 18, 21, 21, W3)
    cv.hline(10, 21, 17, S_LT0)
    for sx0 in (10, 19):
        cv.rect(sx0, 18, sx0 + 2, 21, G_GOLD)
        cv.vline(sx0, 18, 21, G_PALE)
        cv.vline(sx0 + 2, 18, 21, W5)

    # 4. Wide swept oak-and-steel composite bow arms (`x=2..9` & `x=22..29`)
    for step in range(8):
        lx = 9 - step
        rx = 22 + step
        ay = 19 - (step * 7) // 8
        cv.px(lx, ay - 1, S_LT1 if step < 3 else W_HI)
        cv.px(lx, ay, W5)
        cv.px(lx, ay + 1, I0)
        cv.px(rx, ay - 1, S_LT1 if step < 3 else W_HI)
        cv.px(rx, ay, W4)
        cv.px(rx, ay + 1, I0)
    cv.rect(2, 11, 3, 13, S_CRM)
    cv.rect(28, 11, 29, 13, S_MD)

    # 5. Taut hemp bowstring drawn back to the trigger nut (`(3,11) -> (15,9) -> (28,11)`)
    for x in range(3, 16):
        sy = 11 - ((x - 3) * 2) // 12
        cv.px(x, sy, G_PALE)
        cv.px(x, sy + 1, W0)
    for x in range(16, 29):
        sy = 9 + ((x - 16) * 2) // 12
        cv.px(x, sy, G_PALE)
        cv.px(x, sy + 1, W0)

    # 6. Loaded heavy iron-tipped siege bolt with crisp dark silhouette border (`x=14..17, y=9..30`)
    cv.vline(15, 9, 26, W_HI)
    cv.vline(16, 9, 26, W3)
    cv.px(14, 9, R_BRT)
    cv.px(17, 9, R_BRT)
    cv.px(14, 10, R4)
    cv.px(17, 10, R4)
    # Dark 1px shadow outline so broadhead steel tip pops against pale granite slabs!
    cv.rect(13, 26, 18, 28, I0)
    cv.rect(14, 28, 17, 30, I0)
    cv.rect(14, 26, 17, 27, S_LT1)
    cv.vline(15, 26, 29, S_WHT)
    cv.vline(16, 26, 29, S_MD)
    cv.px(15, 30, S_CRM)

    return cv.to_overlay_image()


def _make_roof_watch_brazier_1x1() -> Image.Image:
    """`1x1` (`16x16`) Glowing forged-iron rampart watch-fire beacon brazier."""
    cv = GridCanvas(1, 1)

    cv.hline(3, 13, 14, I0)
    cv.rect(4, 12, 11, 13, I1)
    cv.hline(4, 11, 12, S_DK)
    cv.rect(5, 10, 10, 11, I0)
    cv.px(6, 11, I3)

    cv.hline(3, 12, 6, S_MD)
    cv.rect(3, 7, 12, 9, I0)
    cv.hline(4, 11, 10, I1)
    for gx in (4, 6, 9, 11):
        cv.px(gx, 7, R_BRT)
        cv.px(gx, 8, FLM1 if gx in (6, 9) else FLM0)
    for rx in (3, 5, 7, 8, 10, 12):
        cv.vline(rx, 6, 9, I2 if rx <= 7 else I0)

    cv.hline(4, 11, 5, R_BRT)
    cv.rect(4, 4, 11, 5, FLM0)
    cv.rect(5, 3, 10, 5, FLM1)
    cv.rect(6, 2, 9, 5, G_GOLD)
    cv.rect(7, 3, 8, 5, G_PALE)
    cv.px(7, 1, FLM1)
    cv.px(5, 2, R_BRT)
    cv.px(10, 3, R_BRT)
    cv.px(8, 2, G_GOLD)

    return cv.to_overlay_image()


def _make_roof_flagpole_1x2() -> Image.Image:
    """`1x2` (`16x32`) Tall crimson-and-gold fortress garrison standard flagpole."""
    cv = GridCanvas(1, 2)

    cv.hline(2, 8, 30, I0)
    cv.rect(2, 27, 7, 29, S_DK)
    cv.hline(2, 7, 27, S_CRM)
    cv.hline(3, 6, 28, S_LT0)
    cv.rect(3, 25, 6, 26, I2)

    cv.vline(4, 4, 26, S_CRM)
    cv.vline(5, 4, 26, I1)
    cv.px(4, 1, G_PALE)
    cv.rect(3, 2, 6, 3, G_GOLD)
    cv.px(5, 3, W5)

    for x in range(6, 15):
        wave = 0 if x in (6, 7, 11, 12) else (1 if x in (8, 9, 10) else 2)
        y_top = 4 + wave
        y_bot = 14 + wave
        for y in range(y_top, y_bot + 1):
            if x == 14 and (y_top + 3 <= y <= y_bot - 3):
                continue
            if x == 13 and (y_top + 4 <= y <= y_bot - 4):
                continue
            if y in (y_top, y_bot):
                col = G_GOLD if x < 12 else W_HI
            elif x == 6:
                col = R1
            else:
                col = R_BRT if wave == 0 else (R4 if wave == 1 else R2)
            cv.px(x, y, col)

    cv.rect(8, 8, 10, 12, G_GOLD)
    cv.px(8, 7, G_PALE)
    cv.px(10, 7, G_PALE)
    cv.px(9, 10, R1)

    return cv.to_overlay_image()


def _make_addon_archery_target_1x2() -> Image.Image:
    """`1x2` (`16x32`) Barracks coiled-straw archery target on a heavy oak tripod stand."""
    cv = GridCanvas(1, 2)

    cv.hline(2, 14, 30, W0)
    cv.rect(6, 6, 9, 9, W4)
    cv.px(7, 6, W_HI)
    for dy in range(10):
        lx = 4 - dy // 4
        rx = 11 + dy // 4
        cv.px(lx, 20 + dy, W_HI)
        cv.px(lx + 1, 20 + dy, W2)
        cv.px(rx - 1, 20 + dy, W5)
        cv.px(rx, 20 + dy, W1)
    cv.vline(7, 22, 28, W3)
    cv.vline(8, 22, 28, W0)
    cv.hline(3, 12, 24, W4)
    cv.hline(3, 12, 25, W1)

    for y in range(8, 23):
        for x in range(1, 15):
            dx = x - 7.5
            dy = y - 15.0
            r2 = dx * dx + dy * dy
            if r2 <= 38.0:
                if r2 >= 27.5:
                    col = W1 if (dx + dy > 4.5) else (W_HI if dy < 0 else W5)
                elif r2 >= 16.5:
                    col = S_CRM if dy < 2 else S_LT0
                elif r2 >= 8.5:
                    col = BLU_MD if dy < 2 else BAS_DK0
                elif r2 >= 2.8:
                    col = R_BRT if dy < 1 else R3
                else:
                    col = G_PALE if (dx <= 0 and dy <= 0) else G_GOLD
                cv.px(x, y, col)

    for ax, ay in ((8, 15), (7, 17)):
        cv.px(ax, ay, I0)
        cv.px(ax + 1, ay - 1, W_HI)
        cv.px(ax + 2, ay - 1, W6)
        cv.px(ax + 3, ay - 2, W_HI)
        cv.px(ax + 4, ay - 2, S_WHT)
        cv.px(ax + 4, ay - 3, R_BRT)

    return cv.to_overlay_image()


def author_c21_parts() -> list[Path]:
    """Generate and strictly verify all 8 `c21_*` fortress flat-roof parts."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    specs: list[tuple[str, Image.Image, bool]] = [
        ("c21_slab_fort_stone_a.png", _make_slab_fort_stone("a"), True),
        ("c21_slab_fort_stone_b.png", _make_slab_fort_stone("b"), True),
        ("c21_slab_basalt_flat_a.png", _make_slab_basalt_flat("a"), True),
        ("c21_slab_basalt_flat_b.png", _make_slab_basalt_flat("b"), True),
        ("c21_roof_ballista_2x2.png", _make_roof_ballista_2x2(), False),
        ("c21_roof_watch_brazier_1x1.png", _make_roof_watch_brazier_1x1(), False),
        ("c21_roof_flagpole_1x2.png", _make_roof_flagpole_1x2(), False),
        ("c21_addon_archery_target_1x2.png", _make_addon_archery_target_1x2(), False),
    ]
    saved: list[Path] = []
    for fname, im, chk_dark in specs:
        saved.append(save_verified_part(im, PARTS_DIR / fname, check_dark0=chk_dark))
    return saved


# =============================================================================
# PART B — SHARED FLAT-ROOF & FORTRESS ASSEMBLY HELPERS
# =============================================================================

COMMON_CASTLE_FLATROOF_TAGS = [
    "버들항",
    "평지붕",
    "단차",
    "성채",
    "요새",
    "파라펫",
    "성가퀴",
    "flatroof",
    "flat-roof",
    "stepped-roof",
    "castle",
    "fortress",
]

FORT_SLABS = ("c21_slab_fort_stone_a", "c21_slab_fort_stone_b")
BASALT_SLABS = ("c21_slab_basalt_flat_a", "c21_slab_basalt_flat_b")
SLATE_SLABS = ("c11_slab_slate_a", "c11_slab_slate_b")


def _flat_parapet_deck(
    x0: int,
    y_north: int,
    w: int,
    deck_rows: int,
    slab_pair: tuple[str, str] = FORT_SLABS,
    *,
    west_parapet: bool = True,
    east_parapet: bool = True,
    south_parapet: bool = True,
) -> list[dict[str, Any]]:
    """Stamp a clean stone-parapet flat-roof deck (`x0..x0+w-1`, `y_north..y_north+deck_rows`)."""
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
    for cy in range(y_north + 1, y_south if south_parapet else y_south + 1):
        if west_parapet:
            stamps.append({"part": "rd_parapet_west_1x1", "x": x0, "y": cy})
        if east_parapet:
            stamps.append({"part": "rd_parapet_east_1x1", "x": x1, "y": cy})
    if south_parapet:
        stamps.append({"part": "rd_parapet_south_sw_1x1" if west_parapet else "rd_parapet_south_m_1x1", "x": x0, "y": y_south})
        for cx in range(x0 + 1, x1):
            stamps.append({"part": "rd_parapet_south_m_1x1", "x": cx, "y": y_south})
        stamps.append({"part": "rd_parapet_south_se_1x1" if east_parapet else "rd_parapet_south_m_1x1", "x": x1, "y": y_south})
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
    """Stamp a crenellated flat-roof battlement deck (`x0..x0+w-1`, `y_north..y_north+deck_rows`).

    Uses the north merlon skyline of `cf_parapet_<style>_l/m/r` at `y_north` (whose top
    row silhouettes crenellated merlons against open sky), then paves `y_north+1 .. y_south`
    with `100%` opaque `slab_pair` tiles (cleanly replacing the lower half of `cf_parapet`)
    and encloses the side & south rims with low stone parapets (`rd_parapet_*`) — yielding
    an unobstructed, spacious flat stone/basalt roof deck crowned by crenellated merlons!
    """
    assert deck_rows >= 1
    x1 = x0 + w - 1
    y_south = y_north + deck_rows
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


def _fwall(style: str, x: int, y: int, w: int, *, l_out: bool = True, r_out: bool = True) -> dict[str, Any]:
    return {
        "macro": "wall_span",
        "x": x,
        "y": y,
        "w": w,
        "left": f"cf_wall_{style}_l" if l_out else f"cf_wall_{style}_mA",
        "mids": [f"cf_wall_{style}_mA", f"cf_wall_{style}_mB"],
        "right": f"cf_wall_{style}_r" if r_out else f"cf_wall_{style}_mB",
    }


def _fplinth(style: str, x: int, y: int, w: int, *, l_out: bool = True, r_out: bool = True) -> dict[str, Any]:
    return {
        "macro": "wall_span",
        "x": x,
        "y": y,
        "w": w,
        "left": f"cf_wall_{style}_pl" if l_out else f"cf_wall_{style}_pmA",
        "mids": [f"cf_wall_{style}_pmA", f"cf_wall_{style}_pmB"],
        "right": f"cf_wall_{style}_pr" if r_out else f"cf_wall_{style}_pmB",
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


# =============================================================================
# PART B — ASSEMBLE 10 GENUINELY DIVERSE FORTIFIED FLAT-ROOF BUILDINGS
# =============================================================================


def build_10_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # -------------------------------------------------------------------------
    # 1. `c21_square_flat_watchblock` — 소형 평지붕 석조 경비 망루 (6x7, medium)
    #    Compact square crenellated granite guard blockhouse (`6x7`) with
    #    garrison standard flagpole, rampart watch brazier, hatch & arrow slits.
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c21_square_flat_watchblock",
        "name": "소형 평지붕 석조 경비 망루",
        "enName": "Compact Flat-Roof Stone Watchblock",
        "description": "다듬은 화강암 성가퀴 평지붕 위에 진홍 군기 게양대와 봉화 화로·옥상 출입 해치를 갖추고 총안과 철갑 아치문으로 방비한 소형 석조 경비 초소.",
        "cat": "castle",
        "interior": ["guard_room", "barracks"],
        "tags": [
            *COMMON_CASTLE_FLATROOF_TAGS,
            "망루", "초소", "경비망루", "경비초소", "블록하우스", "보초소",
            "watchblock", "blockhouse", "watchtower", "guard-post", "outpost",
        ],
        "width": 6,
        "height": 7,
        "stamps": [
            *_crenellated_flat_deck(0, 1, 6, 2, "granite", FORT_SLABS),
            {"part": "c21_roof_flagpole_1x2", "x": 1, "y": 0},
            {"part": "c11_roof_hatch_1x1", "x": 3, "y": 2},
            {"part": "c21_roof_watch_brazier_1x1", "x": 4, "y": 2},
            {"macro": "band_span", "x": 0, "y": 4, "w": 6, "left": "tg_band_stone_l", "mids": ["tg_band_stone_m"], "right": "tg_band_stone_r"},
            _fplinth("granite", 0, 5, 6),
            {"part": "c09_sign_guard_crest_1x1", "x": 0, "y": 5},
            {"part": "tw_win_arrow_slit_1w", "x": 1, "y": 5},
            {"part": "cavity_arch_2x2", "x": 2, "y": 5},
            {"part": "tw_win_arrow_slit_1w", "x": 4, "y": 5},
            {"part": "addon_lantern_lit", "x": 5, "y": 5},
        ],
        "doorEvents": [_door_arch(2, 5)],
    })

    # -------------------------------------------------------------------------
    # 2. `c21_crenellated_flat_gatehouse` — 2단 평지붕 성문루·검문소 (14x10, large)
    #    Twin +1-tile forward-projecting 2-storey crenellated flat-roof gate
    #    towers (`x=0..3` & `x=10..13`, baseline `y=9`) flanking a recessed
    #    spiked-portcullis carriage arch & flat rampart bridge (`x=4..9`, `y=8`).
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c21_crenellated_flat_gatehouse",
        "name": "2단 평지붕 성문루·검문소",
        "enName": "Twin-Tower Crenellated Flat-Roof Gatehouse",
        "description": "전방으로 1칸 돌출한 쌍둥이 화강암 평지붕 성가퀴 문루 탑 사이로, 쇠창살 포트컬리스가 내려온 마차 아치 통로와 평지붕 성벽교가 맞물린 검문 성문루.",
        "cat": "castle",
        "interior": ["guard_room", "barracks"],
        "tags": [
            *COMMON_CASTLE_FLATROOF_TAGS,
            "성문루", "성문", "검문소", "관문", "포트컬리스", "망루", "병영",
            "gatehouse", "portcullis", "checkpoint", "barbican", "city-gate",
        ],
        "width": 14,
        "height": 10,
        "stamps": [
            # --- Central Recessed Portcullis Bridge (`x=4..9`, baseline `y=8`, 1 tile north!) ---
            *_crenellated_flat_deck(4, 2, 6, 1, "granite", FORT_SLABS, west_parapet=False, east_parapet=False),
            {"part": "c11_roof_hatch_1x1", "x": 6, "y": 3},
            _fwall("granite", 4, 4, 6, l_out=False, r_out=False),
            {"part": "tg_win_guard_lancet_2x2", "x": 6, "y": 4},
            _fplinth("granite", 4, 6, 6, l_out=False, r_out=False),
            _fplinth("granite", 4, 7, 6, l_out=False, r_out=False),
            {"part": "tg_arch_carriage_4x4", "x": 5, "y": 5},
            {"part": "c09_addon_portcullis_arch_2x2", "x": 6, "y": 6},
            # Crisp AO shadow seams cast by both projecting gate towers onto the recessed bridge!
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 4},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 6},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 7},
            {"part": "c12_ao_seam_left_1x3", "x": 9, "y": 4},
            {"part": "c12_ao_seam_left_1x3", "x": 9, "y": 6},

            # --- West Projecting 2F Crenellated Flat-Roof Gate Tower (`x=0..3`, baseline `y=9`, +1 tile SOUTH!) ---
            *_crenellated_flat_deck(0, 1, 4, 2, "granite", FORT_SLABS),
            {"part": "c21_roof_watch_brazier_1x1", "x": 1, "y": 2},
            {"part": "c21_roof_flagpole_1x2", "x": 2, "y": 0},
            {"macro": "band_span", "x": 0, "y": 4, "w": 4, "left": "tg_band_stone_l", "mids": ["tg_band_stone_m"], "right": "tg_band_stone_r"},
            _fwall("granite", 0, 5, 4),
            {"part": "cf_win_granite_2w", "x": 1, "y": 5},
            {"part": "c09_banner_shield_1x2", "x": 3, "y": 5},
            {"macro": "band_span", "x": 0, "y": 7, "w": 4, "left": "tg_band_stone_l", "mids": ["tg_band_stone_m"], "right": "tg_band_stone_r"},
            _fplinth("granite", 0, 8, 4),
            {"part": "c09_sign_guard_crest_1x1", "x": 0, "y": 8},
            {"part": "cavity_arch_2x2", "x": 1, "y": 8},
            {"part": "addon_lantern_lit", "x": 3, "y": 8},

            # --- East Projecting 2F Crenellated Flat-Roof Gate Tower (`x=10..13`, baseline `y=9`, +1 tile SOUTH!) ---
            *_crenellated_flat_deck(10, 1, 4, 2, "granite", FORT_SLABS),
            {"part": "c21_roof_flagpole_1x2", "x": 11, "y": 0},
            {"part": "c21_roof_watch_brazier_1x1", "x": 12, "y": 2},
            {"macro": "band_span", "x": 10, "y": 4, "w": 4, "left": "tg_band_stone_l", "mids": ["tg_band_stone_m"], "right": "tg_band_stone_r"},
            _fwall("granite", 10, 5, 4),
            {"part": "c09_banner_shield_1x2", "x": 10, "y": 5},
            {"part": "cf_win_granite_2w", "x": 11, "y": 5},
            {"macro": "band_span", "x": 10, "y": 7, "w": 4, "left": "tg_band_stone_l", "mids": ["tg_band_stone_m"], "right": "tg_band_stone_r"},
            _fplinth("granite", 10, 8, 4),
            {"part": "tw_win_arrow_slit_1w", "x": 10, "y": 8},
            {"part": "c09_addon_weapon_rack_2x1", "x": 11, "y": 9},
            {"part": "c09_sign_guard_crest_1x1", "x": 13, "y": 8},
        ],
        "doorEvents": [_door_arch(1, 8)],
    })

    # -------------------------------------------------------------------------
    # 3. `c21_lplan_watch_barracks` — L자 평지붕 도시 경비대 병영 (12x9, large)
    #    Reverse-L stepped granite + slate-slab barracks:
    #    Recessed Left Training Wing (`x=0..4`, baseline `y=7`) with straw archery
    #    target & weapon rack in the sunny forecourt + Forward Right 2F Barracks
    #    Wing (`x=5..11`, baseline `y=8`)!
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c21_lplan_watch_barracks",
        "name": "L자 평지붕 도시 경비대 병영",
        "enName": "L-Plan Stepped City-Watch Barracks",
        "description": "1칸 전진한 우측 2층 화강암 병영 본동과 후퇴한 좌측 단층 분대 숙소동이 L자 단차를 이루며, 앞마당에 짚단 활쏘기 과녁과 창·방패 거치대가 놓인 도시 경비대 병영.",
        "cat": "castle",
        "interior": ["barracks", "guard_room"],
        "tags": [
            *COMMON_CASTLE_FLATROOF_TAGS,
            "병영", "막사", "도시경비대", "치안대", "훈련장", "활터", "L자건물",
            "barracks", "city-watch", "guardhouse", "archery-range", "l-plan",
        ],
        "width": 12,
        "height": 9,
        "stamps": [
            # --- Recessed Left 1F Squad Wing (`x=0..4`, baseline `y=7`, 1 tile north!) ---
            *_flat_parapet_deck(0, 2, 5, 2, SLATE_SLABS, west_parapet=True, east_parapet=False),
            {"part": "c11_roof_skylight_2x1", "x": 1, "y": 3},
            {"macro": "band_span", "x": 0, "y": 5, "w": 5, "left": "sl_band_cornice_l", "mids": ["sl_band_cornice_m"], "right": "sl_band_cornice_m"},
            _fplinth("granite", 0, 6, 5, l_out=True, r_out=False),
            {"part": "cf_win_granite_2w", "x": 1, "y": 6},
            {"part": "tw_win_arrow_slit_1w", "x": 3, "y": 6},
            {"part": "c12_ao_seam_left_1x3", "x": 4, "y": 5},
            {"part": "c21_addon_archery_target_1x2", "x": 0, "y": 7},
            {"part": "c09_addon_weapon_rack_2x1", "x": 2, "y": 8},

            # --- Forward Right 2F Main Watch Barracks (`x=5..11`, baseline `y=8`, +1 tile forward!) ---
            *_flat_parapet_deck(5, 1, 7, 2, SLATE_SLABS),
            {"part": "c11_roof_chimney_flat_1x2", "x": 6, "y": 0},
            {"part": "c11_roof_hatch_1x1", "x": 8, "y": 2},
            {"part": "c21_roof_flagpole_1x2", "x": 10, "y": 0},
            _fwall("granite", 5, 4, 7),
            {"part": "cf_win_granite_2w", "x": 6, "y": 4},
            {"part": "c09_banner_shield_1x2", "x": 8, "y": 4},
            {"part": "cf_win_granite_2w", "x": 9, "y": 4},
            {"macro": "band_span", "x": 5, "y": 6, "w": 7, "left": "sl_band_cornice_l", "mids": ["sl_band_cornice_m"], "right": "sl_band_cornice_r"},
            _fplinth("granite", 5, 7, 7),
            {"part": "c09_sign_guard_crest_1x1", "x": 6, "y": 7},
            {"part": "cavity_double_2x2", "x": 7, "y": 7},
            {"part": "addon_lantern_lit", "x": 9, "y": 7},
            {"part": "tw_win_arrow_slit_1w", "x": 10, "y": 7},
        ],
        "doorEvents": [_door_double(7, 7)],
    })

    # -------------------------------------------------------------------------
    # 4. `c21_basalt_flat_prison` — 현무암 평지붕 중범죄 감옥 (12x9, large)
    #    Grim dark basalt 2-tier stepped high-security prison:
    #    Forward Left Basalt Cellblock (`x=0..7`, baseline `y=8`) + Recessed
    #    Taller Solitary Warden Block (`x=8..11`, baseline `y=7`) with iron-barred
    #    windows, watch braziers & hanging jailer's keys sign!
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c21_basalt_flat_prison",
        "name": "현무암 평지붕 중범죄 감옥",
        "enName": "Grim Basalt Stepped High-Security Prison",
        "description": "어두운 흑현무암 평지붕 슬래브와 성가퀴 난간 위로 경비 화로가 타오르고, 두꺼운 쇠창살 감방 창문과 열쇠 현판·철갑문으로 봉쇄된 2단 단차 중범죄 감옥.",
        "cat": "castle",
        "interior": ["jail", "guard_room"],
        "tags": [
            *COMMON_CASTLE_FLATROOF_TAGS,
            "감옥", "교도소", "구치소", "중범죄감옥", "지하감옥", "현무암", "철창",
            "prison", "jail", "gaol", "penitentiary", "basalt", "high-security",
        ],
        "width": 12,
        "height": 9,
        "stamps": [
            # --- Recessed Right Taller Warden & Solitary Tower Block (`x=8..11`, baseline `y=7`) ---
            *_crenellated_flat_deck(8, 0, 4, 3, "basalt", BASALT_SLABS, west_parapet=False, east_parapet=True),
            {"part": "c21_roof_watch_brazier_1x1", "x": 10, "y": 1},
            _fwall("basalt", 8, 4, 4, l_out=False, r_out=True),
            {"part": "c09_win_prison_bars_1w", "x": 9, "y": 4},
            {"part": "c09_win_prison_bars_1w", "x": 10, "y": 4},
            _fplinth("basalt", 8, 6, 4, l_out=False, r_out=True),
            {"part": "c09_win_prison_bars_2w", "x": 9, "y": 6},
            {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 4},
            {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 6},

            # --- Forward Left Basalt Main Cellblock (`x=0..7`, baseline `y=8`, +1 tile forward!) ---
            *_crenellated_flat_deck(0, 1, 8, 3, "basalt", BASALT_SLABS),
            {"part": "c21_roof_watch_brazier_1x1", "x": 1, "y": 2},
            {"part": "c11_roof_hatch_1x1", "x": 5, "y": 2},
            _fwall("basalt", 0, 5, 8),
            {"part": "c09_win_prison_bars_2w", "x": 1, "y": 5},
            {"part": "c09_win_prison_bars_1w", "x": 4, "y": 5},
            {"part": "c09_win_prison_bars_2w", "x": 5, "y": 5},
            _fplinth("basalt", 0, 7, 8),
            {"part": "c09_win_prison_bars_1w", "x": 1, "y": 7},
            {"part": "c09_sign_jail_keys_1x1", "x": 2, "y": 7},
            {"part": "cavity_arch_2x2", "x": 3, "y": 7},
            {"part": "addon_lantern_lit", "x": 5, "y": 7},
            {"part": "c09_win_prison_bars_1w", "x": 6, "y": 7},
        ],
        "doorEvents": [_door_arch(3, 7)],
    })

    # -------------------------------------------------------------------------
    # 5. `c21_archery_ballista_bastion` — 평지붕 쇠뇌·궁수 보루 (12x9, large)
    #    Featured animated GIF (`featured_gif_index=4`)!
    #    Broad flat granite rampart deck (`x=0..7`, baseline `y=8`) mounting
    #    `c21_roof_ballista_2x2` & watch brazier + Recessed Taller Crenellated
    #    Command Watch Annex (`x=8..11`, baseline `y=7`) with flagpole & AO seam!
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c21_archery_ballista_bastion",
        "name": "평지붕 쇠뇌·궁수 보루",
        "enName": "Flat-Roof Ballista & Archery Bastion",
        "description": "넓은 다듬돌 화강암 평지붕 포대 위에 대형 회전식 공성 쇠뇌(발리스타)와 경계 화로를 거치하고, 우측 뒤로 1칸 물러선 고층 감시 별관이 맞물린 방어 보루.",
        "cat": "castle",
        "interior": ["barracks", "guard_room"],
        "tags": [
            *COMMON_CASTLE_FLATROOF_TAGS,
            "보루", "포대", "쇠뇌", "발리스타", "궁수보루", "성벽보루", "방어진지",
            "bastion", "ballista", "artillery", "archery-bastion", "rampart",
        ],
        "width": 12,
        "height": 9,
        "stamps": [
            # --- Recessed Right Taller Watch Annex (`x=8..11`, baseline `y=7`, 1 tile north!) ---
            *_crenellated_flat_deck(8, 1, 4, 2, "granite", FORT_SLABS, west_parapet=False, east_parapet=True),
            {"part": "c21_roof_flagpole_1x2", "x": 10, "y": 0},
            _fwall("granite", 8, 4, 4, l_out=False, r_out=True),
            {"part": "tw_win_arrow_slit_1w", "x": 9, "y": 4},
            {"part": "tw_win_arrow_slit_1w", "x": 10, "y": 4},
            _fplinth("granite", 8, 6, 4, l_out=False, r_out=True),
            {"part": "cf_win_granite_2w", "x": 9, "y": 6},
            {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 4},
            {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 6},

            # --- Forward Left Broad Artillery Rampart Bastion (`x=0..7`, baseline `y=8`) ---
            *_flat_parapet_deck(0, 2, 8, 3, FORT_SLABS),
            {"part": "c21_roof_ballista_2x2", "x": 2, "y": 3},
            {"part": "c21_roof_watch_brazier_1x1", "x": 6, "y": 3},
            {"macro": "band_span", "x": 0, "y": 6, "w": 8, "left": "tg_band_stone_l", "mids": ["tg_band_stone_m"], "right": "tg_band_stone_r"},
            _fplinth("granite", 0, 7, 8),
            {"part": "tw_win_arrow_slit_1w", "x": 1, "y": 7},
            {"part": "c09_banner_shield_1x2", "x": 2, "y": 7},
            {"part": "cavity_arch_2x2", "x": 3, "y": 7},
            {"part": "addon_lantern_lit", "x": 5, "y": 7},
            {"part": "tw_win_arrow_slit_1w", "x": 6, "y": 7},
        ],
        "doorEvents": [_door_arch(3, 7)],
    })

    # -------------------------------------------------------------------------
    # 6. `c21_offset_turret_citadel` — 돌출 원통망루 평지붕 성채 별관 (13x10, large)
    #    SD1 Flagship: Clean flat-parapet dressed ashlar citadel hall (`x=4..12`,
    #    baseline `y=8`) paired with a **+1 tile FORWARD offset (`y=9`)**
    #    cylindrical open-battlement round turret (`x=0..3`) & seamless AO!
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c21_offset_turret_citadel",
        "name": "돌출 원통망루 평지붕 성채 별관",
        "enName": "Offset Round-Turret Flat-Roof Citadel Annex",
        "description": "정갈한 다듬돌 파라펫 평지붕과 유리 천창을 갖춘 성채 회관 좌측 앞으로 원통형 개방 성가퀴 망루가 1칸 전진 돌출해 깊은 입체 음영을 드리우는 성채 별관.",
        "cat": "castle",
        "interior": ["guard_room", "great_hall"],
        "tags": [
            *COMMON_CASTLE_FLATROOF_TAGS,
            "원통망루", "원형탑", "성채별관", "돌출망루", "내성회관", "경비대",
            "round-turret", "citadel", "offset-turret", "ashlar-hall", "keep-annex",
        ],
        "width": 13,
        "height": 10,
        "stamps": [
            # --- Recessed Right 2F Flat-Parapet Ashlar Citadel Hall (`x=3..12` tucked behind turret col 3, baseline `y=8`) ---
            *_flat_parapet_deck(3, 1, 10, 2, FORT_SLABS, west_parapet=False, east_parapet=True),
            {"part": "c11_roof_skylight_2x1", "x": 6, "y": 2},
            {"part": "c11_roof_hatch_1x1", "x": 9, "y": 2},
            {"part": "c21_roof_flagpole_1x2", "x": 11, "y": 0},
            {
                "macro": "wall_span",
                "x": 3, "y": 4, "w": 10,
                "left": "sl_wall_ashlar_mA",
                "mids": ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"],
                "right": "sl_wall_ashlar_r",
            },
            {"part": "sl_win_lancet_pair_2w", "x": 5, "y": 4},
            {"part": "c09_banner_shield_1x2", "x": 7, "y": 4},
            {"part": "sl_win_lancet_pair_2w", "x": 9, "y": 4},
            {
                "macro": "band_span",
                "x": 3, "y": 6, "w": 10,
                "left": "sl_band_cornice_m",
                "mids": ["sl_band_cornice_m"],
                "right": "sl_band_cornice_r",
            },
            {
                "macro": "wall_span",
                "x": 3, "y": 7, "w": 10,
                "left": "sl_wall_plinth_m",
                "mids": ["sl_wall_plinth_m"],
                "right": "sl_wall_plinth_r",
            },
            # Seamless curved-turret AO shadow cast onto `x=3` right beside cylinder edge!
            {"part": "rs_shadow_spire_seam_5h", "x": 3, "y": 4},
            {"part": "tw_win_arrow_slit_1w", "x": 5, "y": 7},
            {"part": "c09_sign_guard_crest_1x1", "x": 6, "y": 7},
            {"part": "cavity_arch_2x2", "x": 7, "y": 7},
            {"part": "addon_lantern_lit", "x": 9, "y": 7},
            {"part": "sl_win_ashlar_lit_2w", "x": 10, "y": 7},

            # --- Forward Left Cylindrical Open-Battlement Round Turret (`x=0..3`, `y=1..9`, +1 tile SOUTH!) ---
            {"part": "sl_tower_open_battlement", "x": 0, "y": 1},
            {"part": "sl_wall_cylinder_lancet_4w", "x": 0, "y": 5},
            {"part": "sl_tower_base_cylinder_slit_4x3", "x": 0, "y": 7},
            {"part": "c21_roof_watch_brazier_1x1", "x": 2, "y": 1},
        ],
        "doorEvents": [_door_arch(7, 7)],
    })

    # -------------------------------------------------------------------------
    # 7. `c21_siege_engineer_armory` — 평지붕 공성·무기고 (11x9, large)
    #    Fortified guild-brick & basalt-plinth armory (`x=0..7`, baseline `y=8`)
    #    with dark fireproof basalt flat deck, rooftop cargo hoist
    #    (`c12_roof_cargo_hoist_2x2`), pilaster buttresses & recessed forge
    #    ordnance annex (`x=8..10`, baseline `y=7`) with anchored blast flue!
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c21_siege_engineer_armory",
        "name": "평지붕 공성·무기고",
        "enName": "Flat-Roof Siege Engineer's Armory",
        "description": "내화 흑현무암 평지붕 위에 군수품 도르래 인양기가 설치된 전방 무기고 본채와 용광 굴뚝을 갖춘 후방 병기 공방 별채가 단차로 결합된 공성 무기고.",
        "cat": "castle",
        "interior": ["barracks", "storeroom"],
        "tags": [
            *COMMON_CASTLE_FLATROOF_TAGS,
            "무기고", "병기고", "공성무기고", "화약고", "군수창고", "공병대", "도르래",
            "armory", "arsenal", "siege-works", "munitions", "cargo-hoist", "ordnance",
        ],
        "width": 11,
        "height": 9,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 7, "y": 4},
            {"part": "bg_wall_slate1f_mA", "x": 7, "y": 6},

            # --- Recessed Right Siege-Forge Annex (`x=8..10`, baseline `y=7`, 1 tile north!) ---
            *_flat_parapet_deck(8, 2, 3, 2, BASALT_SLABS, west_parapet=False, east_parapet=True),
            {"part": "cg_chimney_blast_furnace", "x": 8, "y": 1},
            {"macro": "band_span", "x": 8, "y": 5, "w": 3, "left": "bg_band_m", "mids": ["bg_band_m"], "right": "bg_band_r"},
            _fplinth("basalt", 8, 6, 3, l_out=False, r_out=True),
            {"part": "tw_win_arrow_slit_1w", "x": 9, "y": 6},
            {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 4},
            {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 6},

            # --- Forward Left Basalt-Decked Siege Armory (`x=0..7`, baseline `y=8`) ---
            *_flat_parapet_deck(0, 1, 8, 2, BASALT_SLABS),
            {"part": "c12_roof_cargo_hoist_2x2", "x": 4, "y": 1},
            {"part": "c21_roof_watch_brazier_1x1", "x": 1, "y": 2},
            {
                "macro": "wall_span",
                "x": 0, "y": 4, "w": 8,
                "left": "bg_wall_brick2f_l",
                "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
                "right": "bg_wall_brick2f_r",
            },
            {"part": "tw_win_arrow_slit_1w", "x": 1, "y": 4},
            {"part": "c09_banner_shield_1x2", "x": 2, "y": 4},
            {"part": "wt_win_net_shutter_2w", "x": 3, "y": 4},
            {"part": "c09_banner_shield_1x2", "x": 5, "y": 4},
            {"part": "tw_win_arrow_slit_1w", "x": 6, "y": 4},
            {"macro": "band_span", "x": 0, "y": 6, "w": 8, "left": "bg_band_l", "mids": ["bg_band_m"], "right": "bg_band_r"},
            _fplinth("basalt", 0, 7, 8),
            {"part": "sl_pilaster_buttress_4h", "x": 0, "y": 5},
            {"part": "sl_pilaster_buttress_4h", "x": 7, "y": 5},
            {"part": "c09_addon_weapon_rack_2x1", "x": 1, "y": 8},
            {"part": "cavity_arch_2x2", "x": 3, "y": 7},
            {"part": "c09_sign_guard_crest_1x1", "x": 5, "y": 7},
            {"part": "addon_lantern_lit", "x": 6, "y": 7},
        ],
        "doorEvents": [_door_arch(3, 7)],
    })

    # -------------------------------------------------------------------------
    # 8. `c21_tplan_command_hq` — T자 평지붕 사령부 본관 (14x10, large)
    #    Formal symmetric T-plan stepped stone military headquarters:
    #    Central +1-tile forward Command Pavilion (`x=4..9`, baseline `y=9`)
    #    with twin flagpoles, skylight & balcony flanked by 1-tile recessed
    #    Staff Strategy Wings (`x=0..3` & `x=10..13`, baseline `y=8`)!
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c21_tplan_command_hq",
        "name": "T자 평지붕 사령부 본관",
        "enName": "T-Plan Stepped Military Command HQ",
        "description": "쌍둥이 진홍 군기와 천창이 솟은 중앙 지휘 본관이 1칸 전방으로 돌출하고, 좌우 참모 작전동이 대칭으로 한 단 물러선 T자 평지붕 사령부.",
        "cat": "castle",
        "interior": ["great_hall", "guard_room"],
        "tags": [
            *COMMON_CASTLE_FLATROOF_TAGS,
            "사령부", "지휘부", "군사령부", "작전본부", "위수사령부", "본관", "T자건물",
            "command-hq", "headquarters", "war-room", "marshal-hall", "t-plan",
        ],
        "width": 14,
        "height": 10,
        "stamps": [
            # --- Recessed West & East Staff Wings (`x=0..4` & `x=9..13`, baseline `y=8`, 1 tile north!) ---
            *_flat_parapet_deck(0, 2, 5, 2, SLATE_SLABS, west_parapet=True, east_parapet=False),
            *_flat_parapet_deck(9, 2, 5, 2, SLATE_SLABS, west_parapet=False, east_parapet=True),
            {
                "macro": "wall_span",
                "x": 0, "y": 5, "w": 5,
                "left": "rm_wall_marble2f_l",
                "mids": ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"],
                "right": "rm_wall_marble2f_mB",
            },
            {
                "macro": "wall_span",
                "x": 9, "y": 5, "w": 5,
                "left": "rm_wall_marble2f_mA",
                "mids": ["rm_wall_marble2f_mB", "rm_wall_marble2f_mA"],
                "right": "rm_wall_marble2f_r",
            },
            {"part": "rm_win_pediment_day_2w", "x": 1, "y": 5},
            {"part": "rm_win_pediment_day_2w", "x": 11, "y": 5},
            {
                "macro": "wall_span",
                "x": 0, "y": 7, "w": 5,
                "left": "rm_wall_rustic1f_l",
                "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
                "right": "rm_wall_rustic1f_mB",
            },
            {
                "macro": "wall_span",
                "x": 9, "y": 7, "w": 5,
                "left": "rm_wall_rustic1f_mA",
                "mids": ["rm_wall_rustic1f_mB", "rm_wall_rustic1f_mA"],
                "right": "rm_wall_rustic1f_r",
            },
            {"part": "sl_win_ashlar_lit_2w", "x": 1, "y": 7},
            {"part": "sl_win_ashlar_lit_2w", "x": 11, "y": 7},
            {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 5},
            {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 6},
            {"part": "rd_ao_seam_right_1x2", "x": 10, "y": 5},
            {"part": "rd_ao_seam_right_1x2", "x": 10, "y": 7},

            # --- Forward Central Command Pavilion (`x=4..9`, baseline `y=9`, +1 tile SOUTH!) ---
            *_crenellated_flat_deck(4, 1, 6, 2, "granite", FORT_SLABS),
            {"part": "c21_roof_flagpole_1x2", "x": 4, "y": 0},
            {"part": "c11_roof_skylight_2x1", "x": 6, "y": 2},
            {"part": "c21_roof_flagpole_1x2", "x": 9, "y": 0},
            {"macro": "band_span", "x": 4, "y": 4, "w": 6, "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r"},
            {
                "macro": "wall_span",
                "x": 4, "y": 5, "w": 6,
                "left": "rm_wall_marble2f_l",
                "mids": ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"],
                "right": "rm_wall_marble2f_r",
            },
            {"part": "c09_banner_shield_1x2", "x": 4, "y": 5},
            {"part": "c08_win_french_balcony_2w", "x": 6, "y": 5},
            {"part": "c09_banner_shield_1x2", "x": 9, "y": 5},
            {"macro": "band_span", "x": 4, "y": 7, "w": 6, "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r"},
            {
                "macro": "wall_span",
                "x": 4, "y": 8, "w": 6,
                "left": "rm_wall_rustic1f_l",
                "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
                "right": "rm_wall_rustic1f_r",
            },
            {"part": "c09_sign_guard_crest_1x1", "x": 5, "y": 8},
            {"part": "cavity_arch_2x2", "x": 6, "y": 8},
            {"part": "addon_lantern_lit", "x": 8, "y": 8},
        ],
        "doorEvents": [_door_arch(6, 8)],
    })

    # -------------------------------------------------------------------------
    # 9. `c21_tiered_fortress_donjon` — 3단 평지붕 대성채 천수각 (16x12, xlarge)
    #    Monumental 3-tier ziggurat-stepped flat-roof castle donjon keep:
    #      - Tier 3 Apex Keep (`x=5..10, y=1..6`) with twin standards & skylight
    #      - Tier 2 Mid Bastion Hall (`x=3..12, y=4..8`) with watch braziers
    #      - Tier 1 Recessed Curtain (`y=9..10`) + Twin +1 Forward Flat-Roof
    #        Corner Bastions (`x=0..3` & `x=12..15`, `y=4..11`) + Forward Royal
    #        Barbican Gate (`x=6..9, y=7..11`)!
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c21_tiered_fortress_donjon",
        "name": "3단 평지붕 대성채 천수각",
        "enName": "Three-Tier Flat-Roof Fortress Donjon Keep",
        "description": "3단 계단식으로 솟아오르는 거대한 화강암 평지붕 대천수각과 전방 돌출 쌍둥이 평지붕 모서리 보루탑·중앙 왕실 철갑 성문이 위용을 자랑하는 대성채 본성.",
        "cat": "castle",
        "interior": ["great_hall", "barracks"],
        "tags": [
            *COMMON_CASTLE_FLATROOF_TAGS,
            "천수각", "대성채", "내성", "본성", "3단평지붕", "왕성", "성채본관",
            "donjon", "keep", "citadel", "tiered-fortress", "stronghold",
        ],
        "width": 16,
        "height": 12,
        "stamps": [
            # --- Tier 2 Mid Stepped Bastion Deck & Hall (`x=3..12, y=3..8`) ---
            *_crenellated_flat_deck(3, 3, 10, 2, "granite", FORT_SLABS, west_parapet=True, east_parapet=True),
            {"part": "c21_roof_watch_brazier_1x1", "x": 4, "y": 4},
            {"part": "c21_roof_watch_brazier_1x1", "x": 11, "y": 4},
            {"macro": "band_span", "x": 3, "y": 6, "w": 10, "left": "tg_band_stone_l", "mids": ["tg_band_stone_m"], "right": "tg_band_stone_r"},
            _fwall("granite", 3, 7, 10, l_out=True, r_out=True),
            {"part": "cf_win_granite_2w", "x": 4, "y": 7},
            {"part": "cf_win_granite_2w", "x": 10, "y": 7},

            # --- Tier 3 Soaring Central Flat-Roof Donjon Apex (`x=5..10, y=0..6`) ---
            *_crenellated_flat_deck(5, 1, 6, 2, "granite", FORT_SLABS),
            {"part": "c21_roof_flagpole_1x2", "x": 5, "y": 0},
            {"part": "c11_roof_skylight_2x1", "x": 7, "y": 2},
            {"part": "c21_roof_flagpole_1x2", "x": 10, "y": 0},
            {"macro": "band_span", "x": 5, "y": 4, "w": 6, "left": "tg_band_stone_l", "mids": ["tg_band_stone_m"], "right": "tg_band_stone_r"},
            _fwall("granite", 5, 5, 6),
            {"part": "c09_banner_shield_1x2", "x": 5, "y": 5},
            {"part": "sl_win_lancet_stained", "x": 7, "y": 5},
            {"part": "c09_banner_shield_1x2", "x": 10, "y": 5},

            # --- Tier 1 Recessed Inner Bailey Curtain Flanks (`x=4..5` & `x=10..11`, baseline `y=10`) ---
            _fplinth("granite", 4, 9, 2, l_out=False, r_out=False),
            _fplinth("granite", 10, 9, 2, l_out=False, r_out=False),
            {"part": "tw_win_arrow_slit_1w", "x": 4, "y": 9},
            {"part": "tw_win_arrow_slit_1w", "x": 11, "y": 9},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 7},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 9},
            {"part": "c12_ao_seam_left_1x3", "x": 5, "y": 8},
            {"part": "rd_ao_seam_right_1x2", "x": 10, "y": 9},
            {"part": "c12_ao_seam_left_1x3", "x": 11, "y": 7},
            {"part": "c12_ao_seam_left_1x3", "x": 11, "y": 8},

            # --- Tier 1 Central Projecting Flat-Roof Royal Barbican Gate (`x=6..9`, baseline `y=11`, +1 tile SOUTH!) ---
            *_crenellated_flat_deck(6, 7, 4, 1, "granite", FORT_SLABS),
            {"macro": "band_span", "x": 6, "y": 9, "w": 4, "left": "tg_band_stone_l", "mids": ["tg_band_stone_m"], "right": "tg_band_stone_r"},
            _fplinth("granite", 6, 10, 4),
            {"part": "c09_banner_shield_1x2", "x": 6, "y": 9},
            {"part": "cavity_arch_2x2", "x": 7, "y": 10},
            {"part": "c09_banner_shield_1x2", "x": 9, "y": 9},

            # --- Twin Forward-Projecting Lower Flat-Roof Corner Bastions (`x=0..3` & `x=12..15`, `y=5..11`, baseline `y=11`) ---
            *_crenellated_flat_deck(0, 5, 4, 2, "granite", FORT_SLABS),
            {"part": "c21_roof_watch_brazier_1x1", "x": 1, "y": 6},
            _fwall("granite", 0, 8, 4),
            {"part": "c09_banner_shield_1x2", "x": 1, "y": 8},
            {"part": "tw_win_arrow_slit_1w", "x": 2, "y": 8},
            _fplinth("granite", 0, 10, 4),
            {"part": "tw_win_arrow_slit_1w", "x": 1, "y": 10},
            {"part": "tw_win_arrow_slit_1w", "x": 2, "y": 10},

            *_crenellated_flat_deck(12, 5, 4, 2, "granite", FORT_SLABS),
            {"part": "c21_roof_watch_brazier_1x1", "x": 14, "y": 6},
            _fwall("granite", 12, 8, 4),
            {"part": "tw_win_arrow_slit_1w", "x": 13, "y": 8},
            {"part": "c09_banner_shield_1x2", "x": 14, "y": 8},
            _fplinth("granite", 12, 10, 4),
            {"part": "tw_win_arrow_slit_1w", "x": 13, "y": 10},
            {"part": "tw_win_arrow_slit_1w", "x": 14, "y": 10},
        ],
        "doorEvents": [_door_arch(7, 10)],
    })

    # -------------------------------------------------------------------------
    # 10. `c21_courtyard_cavalry_garrison` — U자 중정 평지붕 기병대 주둔지 (14x11, xlarge)
    #     U-plan flat-parapet garrison framing a south-open paved stone drill
    #     courtyard (`x=4..9, y=8..10`) with stable stall bay, hayloft door,
    #     archery target & weapon rack!
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c21_courtyard_cavalry_garrison",
        "name": "U자 중정 평지붕 기병대 주둔지",
        "enName": "U-Courtyard Flat-Roof Cavalry Garrison",
        "description": "좌우로 길게 돌출한 평지붕 마구간·무기 익랑이 판석 연병장 중정을 감싸 안고, 중앙 본관과 여물 마구간·창 거치대가 어우러진 U자 기병대 주둔지.",
        "cat": "castle",
        "interior": ["barracks", "stable"],
        "tags": [
            *COMMON_CASTLE_FLATROOF_TAGS,
            "기병대", "주둔지", "마구간", "군마장", "연병장", "중정", "U자건물", "병영",
            "cavalry", "garrison", "stable", "courtyard", "drill-yard", "u-plan",
        ],
        "width": 14,
        "height": 11,
        "stamps": [
            # --- Paved Stone Cavalry Drill Courtyard (`x=4..9, y=8..10`) ---
            *[
                {"part": "tc2_courtyard_floor_mA" if (cx + cy) % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": cy}
                for cy in range(8, 11)
                for cx in range(4, 10)
            ],

            # --- Rear North Main Cavalry Barracks Hall (`x=0..13, y=0..7`, courtyard baseline `y=7`) ---
            *_flat_parapet_deck(0, 1, 14, 1, FORT_SLABS),
            {"part": "c11_roof_skylight_2x1", "x": 3, "y": 2},
            {"part": "c21_roof_flagpole_1x2", "x": 6, "y": 0},
            {"part": "c11_roof_skylight_2x1", "x": 9, "y": 2},
            {"macro": "band_span", "x": 0, "y": 3, "w": 14, "left": "tg_band_stone_l", "mids": ["tg_band_stone_m"], "right": "tg_band_stone_r"},
            _fwall("granite", 0, 4, 14),
            {"part": "cf_win_granite_2w", "x": 5, "y": 4},
            {"part": "cf_win_granite_2w", "x": 8, "y": 4},
            _fplinth("granite", 0, 6, 14),
            {"part": "c09_banner_shield_1x2", "x": 4, "y": 6},
            {"part": "c09_sign_guard_crest_1x1", "x": 5, "y": 6},
            {"part": "cavity_double_2x2", "x": 6, "y": 6},
            {"part": "addon_lantern_lit", "x": 8, "y": 6},
            {"part": "c09_banner_shield_1x2", "x": 9, "y": 6},
            # Courtyard inner corner & side wall AO shadows (`x=4, y=6..10` & `x=9, y=5..7`)
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 6},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 8},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 9},
            {"part": "c12_ao_seam_left_1x3", "x": 9, "y": 5},

            # --- Projecting West Cavalry Stable Wing (`x=0..3, y=4..10`, +3 tiles SOUTH!) ---
            *_flat_parapet_deck(0, 4, 4, 2, FORT_SLABS),
            {"part": "c11_roof_hatch_1x1", "x": 1, "y": 5},
            _fwall("granite", 0, 7, 4),
            {"part": "c10_win_hayloft_door_2w", "x": 1, "y": 7},
            _fplinth("granite", 0, 9, 4),
            {"part": "c10_addon_open_stall_bay_3x2", "x": 0, "y": 9},
            {"part": "addon_lantern_lit", "x": 3, "y": 9},

            # --- Projecting East Cavalry Armory & Tack Wing (`x=10..13, y=4..10`, +3 tiles SOUTH!) ---
            *_flat_parapet_deck(10, 4, 4, 2, FORT_SLABS),
            {"part": "c21_roof_watch_brazier_1x1", "x": 12, "y": 5},
            _fwall("granite", 10, 7, 4),
            {"part": "cf_win_granite_2w", "x": 11, "y": 7},
            _fplinth("granite", 10, 9, 4),
            {"part": "c21_addon_archery_target_1x2", "x": 10, "y": 9},
            {"part": "c09_addon_weapon_rack_2x1", "x": 11, "y": 10},
            {"part": "c09_sign_guard_crest_1x1", "x": 13, "y": 9},
        ],
        "doorEvents": [_door_double(6, 6)],
    })

    return buildings


def main() -> None:
    saved_parts = author_c21_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])
    buildings = build_10_buildings()
    pack_doc = emit_pack_outputs(
        PACK_SLUG,
        PACK_TITLE,
        OUT_DIR,
        buildings,
        lib,
        featured_gif_index=4,
    )
    summary = {
        "packSlug": pack_doc["packSlug"],
        "newPartsCount": len(saved_parts),
        "typesCount": pack_doc["typesCount"],
        "unique2LayerTiles": pack_doc["unique2LayerTiles"],
        "pvErrors": pack_doc["pvErrors"],
        "overlapErrors": pack_doc["overlapErrors"],
        "tiers": {b["id"]: f"{b['tier']} ({b['width']}x{b['height']})" for b in pack_doc["buildings"]},
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
