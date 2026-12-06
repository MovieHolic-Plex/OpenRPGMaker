#!/usr/bin/env python3
"""Category 07 (`cat07_sacred_civic`) — 성당·수도원·관청·길드 10종.

Builds 9 signature 16px modular parts (`c07_*`, locked 91-color Beodeul palette,
pv=0, av=0, #000000=0px) and compiles 10 distinct 2-layer RPG Maker sacred &
civic landmark buildings (`cat: "town"`) for the 100-type Beodeul Catalog.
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

PACK_SLUG = "cat07_sacred_civic"
PACK_TITLE = "성당·수도원·관청·길드 10종"
OUT_DIR = BGEN_ROOT / "catalog100" / PACK_SLUG
PARTS_DIR = OUT_DIR / "parts"

TR = (0, 0, 0, 0)

# Locked 91-color Beodeul palette tokens (verified via pal_color -> ALLOWED_RGB)
C_NAVY0 = pal_color("#071528")
C_SLATE_SH2 = pal_color("#201e45")
C_SLATE_SH1 = pal_color("#212d42")
C_SLATE_MID = pal_color("#2e2b66")
C_SLATE_LIT = pal_color("#524cb1")
C_SLATE_HI = pal_color("#5650b5")
C_SLATE_RIM = pal_color("#cbc6e5")

C_IRON0 = pal_color("#262729")
C_IRON1 = pal_color("#37383c")
C_IRON2 = pal_color("#4b4b52")
C_STONE_SH2 = pal_color("#595b58")
C_STONE_SH1 = pal_color("#777579")
C_STONE_MID = pal_color("#8d8c84")
C_STONE_LT = pal_color("#a8aaa7")
C_STONE_HI = pal_color("#c4c6c3")
C_PARCHMENT = pal_color("#d9d2be")
C_ALABASTER = pal_color("#dee0dd")
C_WHITE = pal_color("#f7fdff")

C_PL_SH = pal_color("#867972")
C_PL_MID = pal_color("#ad9d94")
C_PL_WARM = pal_color("#c8b5a8")
C_PL_CREAM = pal_color("#e5d4c3")
C_PL_IVORY = pal_color("#f4ddcc")

C_GOLD_HI = pal_color("#f0df97")
C_GOLD = pal_color("#fbc10d")
C_BRASS = pal_color("#c69250")
C_BRONZE = pal_color("#ad793e")
C_BRONZE_SH = pal_color("#885a26")
C_OCHRE_DK = pal_color("#694b05")

C_WOOD0 = pal_color("#1e150a")
C_WOOD1 = pal_color("#22150c")
C_WOOD2 = pal_color("#312210")
C_WOOD3 = pal_color("#452a17")
C_WOOD4 = pal_color("#573921")
C_WOOD5 = pal_color("#653f23")
C_WOOD6 = pal_color("#744c2a")
C_WOOD7 = pal_color("#9b5d2b")
C_WOOD8 = pal_color("#ae6930")

C_RED_SH2 = pal_color("#341826")
C_RED_SH1 = pal_color("#502120")
C_RED_DK = pal_color("#6b2c2b")
C_RED_MID = pal_color("#793130")
C_RED_LT = pal_color("#863736")
C_RED_HI = pal_color("#923b3a")
C_CRIMSON = pal_color("#a40100")

C_TEAL_SH = pal_color("#374243")
C_TEAL_HI = pal_color("#3fa2ae")

C_GRN0 = pal_color("#3f723e")
C_GRN1 = pal_color("#618c3b")
C_GRN2 = pal_color("#6e9943")
C_GRN3 = pal_color("#7aa34b")
C_GRN4 = pal_color("#8bb14e")


class GridCanvas:
    """Pixel authoring canvas strictly snapped to 16px modular grid."""

    def __init__(self, tw: int, th: int) -> None:
        self.w = tw * 16
        self.h = th * 16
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

    def to_image(self) -> Image.Image:
        return Image.fromarray(self.arr, mode="RGBA")


# =============================================================================
# PART A — AUTHOR 9 SIGNATURE SACRED / CIVIC 16px PARTS (`c07_*`)
# =============================================================================


def make_c07_clockface_2x2() -> Image.Image:
    """`c07_clockface_2x2`: crisp gilded-rim town clock face with Roman dial ticks & hands (32x32, transparent edges)."""
    cv = GridCanvas(2, 2)
    cx, cy = 15.5, 15.5

    # Subtle carved stone corner spandrel bosses inside [4..27] keeping outer 2px + corners 100% transparent
    for sx, sy, sh in ((5, 5, False), (25, 5, True), (5, 25, False), (25, 25, True)):
        cv.rect(sx, sy, sx + 1, sy + 1, C_BRONZE_SH if sh else C_BRASS)

    for y in range(2, 30):
        for x in range(2, 30):
            dx, dy = x - cx, y - cy
            dist = math.hypot(dx, dy)
            lit = (dx + dy) <= 0.5
            if 12.6 <= dist <= 13.8:
                # Outer carved bezel + 3/4 drop shadow on SE rim
                cv.px(x, y, C_IRON0 if (dx > 1 and dy > 1) else (C_BRONZE if lit else C_WOOD3))
            elif 10.6 <= dist < 12.6:
                # Burnished gilded brass rim
                if dx < -2 and dy < -2:
                    cv.px(x, y, C_GOLD_HI)
                elif lit:
                    cv.px(x, y, C_GOLD)
                elif dx > 3 and dy > 3:
                    cv.px(x, y, C_BRONZE_SH)
                else:
                    cv.px(x, y, C_BRASS)
            elif 9.5 <= dist < 10.6:
                # Inner bevel ring casting subtle shadow onto top-left of enamel dial
                cv.px(x, y, C_PL_MID if lit else C_GOLD_HI)
            elif dist < 9.5:
                # Crisp enamel ivory dial with subtle radial shading
                if dist > 8.2:
                    cv.px(x, y, C_PARCHMENT)
                elif dx < -1.5 and dy < -1.5:
                    cv.px(x, y, C_WHITE)
                else:
                    cv.px(x, y, C_PL_IVORY)

    # Inner decorative chapter ring
    for angle_deg in range(0, 360, 15):
        rad = math.radians(angle_deg)
        rx = round(cx + 6.2 * math.cos(rad))
        ry = round(cy + 6.2 * math.sin(rad))
        cv.px(rx, ry, C_PL_WARM)

    # Cardinal Roman numeral markers (XII, III, VI, IX) — crisp 2px dark navy/iron ticks
    # XII (top)
    cv.vline(15, 7, 9, C_NAVY0)
    cv.vline(16, 7, 9, C_IRON0)
    # VI (bottom)
    cv.vline(15, 22, 24, C_NAVY0)
    cv.vline(16, 22, 24, C_IRON0)
    # IX (left)
    cv.hline(7, 9, 15, C_NAVY0)
    cv.hline(7, 9, 16, C_IRON0)
    # III (right)
    cv.hline(22, 24, 15, C_NAVY0)
    cv.hline(22, 24, 16, C_IRON0)

    # 8 intermediate hour ticks (I, II, IV, V, VII, VIII, X, XI)
    for h_ang in (-60, -30, 30, 60, 120, 150, -150, -120):
        rad = math.radians(h_ang)
        tx = round(cx + 8.1 * math.cos(rad))
        ty = round(cy + 8.1 * math.sin(rad))
        cv.px(tx, ty, C_WOOD3)

    # Ornate town clock hands (~10:10 royal civic chime pose!)
    # Hour hand pointing to ~10 o'clock
    for px_xy in ((14, 15), (13, 14), (12, 13), (11, 13), (11, 12)):
        cv.px(px_xy[0], px_xy[1], C_NAVY0)
    # Minute hand pointing to ~2 o'clock
    for px_xy in ((17, 15), (18, 14), (19, 13), (20, 12), (21, 12), (21, 11)):
        cv.px(px_xy[0], px_xy[1], C_NAVY0)

    # Central gilded boss pin
    cv.rect(15, 15, 16, 16, C_GOLD)
    cv.px(15, 15, C_GOLD_HI)
    cv.px(16, 16, C_BRONZE_SH)

    # 1px bottom-right contact shadow on masonry
    for angle_deg in range(25, 80, 6):
        rad = math.radians(angle_deg)
        sx = round(cx + 14.3 * math.cos(rad))
        sy = round(cy + 14.3 * math.sin(rad))
        cv.px(sx, sy, C_IRON0)

    return cv.to_image()


def make_c07_cross_finial_2x2() -> Image.Image:
    """`c07_cross_finial_2x2`: stone/bronze chapel rooftop cross finial (32x32)."""
    cv = GridCanvas(2, 2)

    # Compact warm dressed-limestone gable-apex saddle base (y=19..26, x=10..21)
    # Clears gable oculi below py=27 while anchoring solidly onto gable/ridge peaks!
    cv.hline(12, 19, 19, C_WHITE)
    cv.hline(11, 20, 20, C_PL_IVORY)
    cv.px(19, 20, C_PL_MID); cv.px(20, 20, C_PL_SH)
    cv.rect(11, 21, 20, 22, C_PARCHMENT)
    cv.vline(11, 21, 22, C_WHITE)
    cv.vline(19, 21, 22, C_PL_MID)
    cv.vline(20, 21, 22, C_STONE_SH2)

    # Inverted V saddle flashing hugging ridge peak (y=23..26)
    for step in range(4):
        yy = 23 + step
        lx0, lx1 = 10 - step, 15 - step // 2
        rx0, rx1 = 16 + step // 2, 21 + step
        cv.hline(lx0, lx1, yy, C_PL_CREAM if step < 2 else C_PARCHMENT)
        cv.px(lx0, yy, C_WHITE)
        cv.hline(rx0, rx1, yy, C_PL_SH if step < 2 else C_STONE_SH2)
        cv.px(rx1, yy, C_IRON0)

    # Bronze collar orb (y=15..18, x=13..18)
    cv.rect(13, 16, 18, 18, C_BRASS)
    cv.hline(14, 17, 15, C_GOLD_HI)
    cv.px(14, 16, C_WHITE); cv.px(15, 16, C_GOLD)
    cv.vline(18, 16, 18, C_BRONZE_SH)
    cv.hline(13, 18, 18, C_WOOD3)

    # Celtic / Gothic nimbus ring around cross intersection (center ~15.5, 8.5)
    for rx, ry in (
        (12, 5), (13, 4), (18, 4), (19, 5),
        (12, 11), (13, 12), (18, 12), (19, 11),
    ):
        cv.px(rx, ry, C_BRASS if rx < 16 else C_BRONZE_SH)

    # Vertical bronze-gilt shaft (y=2..15, x=14..17)
    cv.rect(14, 2, 17, 15, C_GOLD)
    cv.vline(14, 2, 15, C_GOLD_HI)
    cv.vline(16, 2, 15, C_BRASS)
    cv.vline(17, 2, 15, C_BRONZE_SH)
    # Top trefoil bud (y=0..1)
    cv.hline(15, 16, 0, C_WHITE)
    cv.hline(13, 18, 1, C_GOLD_HI)
    cv.px(18, 1, C_BRONZE_SH)

    # Horizontal crossbar (y=6..9, x=8..23) with trefoil terminals
    cv.rect(9, 7, 22, 9, C_GOLD)
    cv.hline(9, 21, 6, C_GOLD_HI)
    cv.hline(9, 22, 9, C_BRONZE_SH)
    # Left trefoil
    cv.vline(8, 7, 8, C_WHITE)
    cv.px(9, 5, C_GOLD_HI); cv.px(9, 10, C_BRASS)
    # Right trefoil + 1px dark bronze edge
    cv.vline(23, 7, 8, C_WOOD3)
    cv.px(22, 5, C_GOLD); cv.px(22, 10, C_WOOD3)

    # Central jewel / sun boss at intersection
    cv.rect(15, 7, 16, 8, C_WHITE)
    cv.px(16, 8, C_GOLD)

    return cv.to_image()


def make_c07_sign_bank_coins_1x1() -> Image.Image:
    """`c07_sign_bank_coins_1x1`: hanging gilt sign with coin/scales emblem (16x16)."""
    cv = GridCanvas(1, 1)

    # Wrought-iron bracket arm at top (y=1..2, x=1..14) + wall mount on left (x=1, y=1..5)
    cv.vline(1, 1, 5, C_IRON0)
    cv.hline(1, 14, 1, C_IRON0)
    cv.hline(2, 12, 2, C_IRON2)
    cv.px(14, 2, C_GOLD)  # finial tip
    # Twin suspension chains (x=5 & x=11, y=2..3)
    cv.px(5, 3, C_IRON1); cv.px(11, 3, C_IRON1)

    # Gilt-framed royal navy plaque (x=3..13, y=4..14)
    cv.rect(3, 4, 13, 14, C_BRASS)
    cv.hline(3, 12, 4, C_GOLD_HI)
    cv.vline(3, 4, 13, C_GOLD)
    cv.vline(13, 4, 14, C_WOOD3)
    cv.hline(3, 13, 14, C_WOOD3)
    cv.rect(4, 5, 12, 13, C_NAVY0)
    cv.rect(4, 5, 11, 12, C_SLATE_MID)

    # Balance scales beam + center post (y=6..9)
    cv.vline(8, 5, 9, C_GOLD_HI)
    cv.hline(5, 11, 6, C_GOLD_HI)
    cv.px(5, 7, C_BRASS); cv.px(11, 7, C_BRASS)
    cv.hline(4, 6, 8, C_GOLD)     # left scale pan
    cv.hline(10, 12, 8, C_GOLD)   # right scale pan

    # Stacked gold coins at base of emblem (y=10..12)
    cv.hline(6, 10, 10, C_WHITE)
    cv.hline(5, 11, 11, C_GOLD)
    cv.hline(6, 10, 12, C_BRASS)
    cv.px(11, 12, C_BRONZE_SH)

    # 1px bottom-right drop shadow
    cv.vline(14, 5, 14, C_IRON0)
    return cv.to_image()


def make_c07_sign_post_horn_1x1() -> Image.Image:
    """`c07_sign_post_horn_1x1`: hanging royal courier post-horn emblem (16x16)."""
    cv = GridCanvas(1, 1)

    # Wrought-iron top bracket
    cv.vline(1, 1, 5, C_IRON0)
    cv.hline(1, 14, 1, C_IRON0)
    cv.hline(2, 12, 2, C_IRON2)
    cv.px(14, 2, C_GOLD)
    cv.px(5, 3, C_IRON1); cv.px(11, 3, C_IRON1)

    # Royal crimson courier shield plaque (x=3..13, y=4..14)
    cv.rect(3, 4, 13, 13, C_GOLD)
    cv.hline(4, 12, 14, C_WOOD3)
    cv.vline(13, 5, 13, C_WOOD3)
    cv.rect(4, 5, 12, 13, C_RED_SH1)
    cv.rect(4, 5, 11, 12, C_RED_MID)

    # Gleaming coiled brass royal post-horn!
    # Flared bell on left (x=5..6, y=7..10)
    cv.vline(5, 7, 10, C_WHITE)
    cv.vline(6, 8, 9, C_GOLD)
    # Coiled circular loop in center (x=7..10, y=6..11)
    cv.hline(7, 9, 6, C_GOLD_HI)
    cv.hline(7, 9, 11, C_BRASS)
    cv.vline(7, 7, 10, C_GOLD)
    cv.vline(10, 7, 10, C_GOLD)
    cv.rect(8, 8, 9, 9, C_RED_SH1)  # hollow center of horn coil!
    # Mouthpiece tube extending top-right (x=11..12, y=7)
    cv.px(11, 7, C_GOLD_HI); cv.px(12, 6, C_WHITE)
    # Crimson & gold cord tassel below coil (y=12)
    cv.px(8, 12, C_CRIMSON); cv.px(9, 12, C_GOLD)

    cv.vline(14, 5, 13, C_IRON0)
    return cv.to_image()


def make_c07_sign_guild_crest_1x1() -> Image.Image:
    """`c07_sign_guild_crest_1x1`: hanging adventurer/merchant guild crest (16x16)."""
    cv = GridCanvas(1, 1)

    # Wrought-iron top bracket
    cv.vline(1, 1, 5, C_IRON0)
    cv.hline(1, 14, 1, C_IRON0)
    cv.hline(2, 12, 2, C_IRON2)
    cv.px(14, 2, C_GOLD)
    cv.px(5, 3, C_IRON1); cv.px(11, 3, C_IRON1)

    # Heater-shield silhouette (x=3..13, y=4..14 tapering to point at x=8, y=14)
    for y in range(4, 15):
        inset = max(0, (y - 9) // 1) if y >= 10 else 0
        x0, x1 = 3 + inset, 13 - inset
        if x0 > x1:
            continue
        for x in range(x0, x1 + 1):
            if x == x0 or y == 4:
                cv.px(x, y, C_GOLD_HI if x < 9 else C_GOLD)
            elif x == x1 or y >= 13:
                cv.px(x, y, C_BRONZE_SH)
            else:
                # Quartered royal blue & heraldic crimson field
                q_blue = (x < 8 and y < 9) or (x >= 8 and y >= 9)
                cv.px(x, y, C_SLATE_LIT if q_blue else C_CRIMSON)

    # Gilded compass-star / sword-cross guild crest at center (x=8, y=8)
    cv.vline(8, 5, 12, C_WHITE)
    cv.hline(5, 11, 8, C_GOLD_HI)
    cv.px(7, 7, C_GOLD); cv.px(9, 7, C_GOLD)
    cv.px(7, 9, C_GOLD); cv.px(9, 9, C_BRONZE)
    cv.px(8, 8, C_WHITE)

    return cv.to_image()


def make_c07_addon_notice_board_2x1() -> Image.Image:
    """`c07_addon_notice_board_2x1`: town hall wooden quest/edict notice board with pinned parchment (32x16)."""
    cv = GridCanvas(2, 1)

    # Overhanging dark-oak pitched rain hood (x=1..29, y=1..3) — keeps x=0,30,31 & y=0,15 transparent!
    cv.hline(2, 28, 1, C_WOOD7)
    cv.hline(1, 29, 2, C_WOOD6)
    cv.hline(1, 29, 3, C_WOOD2)
    cv.px(1, 1, C_WOOD8); cv.px(29, 2, C_WOOD1)

    # Sturdy mortised oak frame & side posts (x=2..28, y=4..14)
    cv.rect(2, 4, 28, 13, C_WOOD5)
    cv.vline(2, 4, 14, C_WOOD7)
    cv.vline(3, 4, 14, C_WOOD6)
    cv.vline(27, 4, 14, C_WOOD3)
    cv.vline(28, 4, 14, C_WOOD1)
    cv.hline(3, 27, 13, C_WOOD2)
    # Recessed dark cork/baize board interior (x=4..26, y=4..12)
    cv.rect(4, 4, 26, 12, C_WOOD3)
    cv.hline(4, 26, 4, C_WOOD1)

    # 1) Left large Royal Edict Scroll (x=5..11, y=5..11) + crimson wax seal
    cv.rect(5, 5, 11, 11, C_PL_IVORY)
    cv.hline(5, 11, 5, C_WHITE)
    cv.vline(11, 5, 11, C_PARCHMENT)
    cv.px(8, 5, C_GOLD)  # brass tack
    cv.hline(6, 10, 7, C_STONE_SH1)
    cv.hline(6, 9, 9, C_STONE_MID)
    cv.rect(9, 10, 10, 11, C_CRIMSON)  # wax seal!

    # 2) Center-left Quest Bounty Flyer (x=13..18, y=5..10)
    cv.rect(13, 5, 18, 10, C_PL_CREAM)
    cv.px(15, 5, C_CRIMSON)  # red pin
    cv.hline(14, 17, 7, C_STONE_SH2)
    cv.hline(14, 16, 9, C_STONE_SH1)

    # 3) Right-top Urgent Notice (x=20..25, y=5..8) + Right-bottom Small Note (x=20..25, y=9..12)
    cv.rect(20, 5, 25, 8, C_WHITE)
    cv.px(22, 5, C_GOLD)
    cv.hline(21, 24, 7, C_STONE_MID)

    cv.rect(19, 9, 25, 12, C_PARCHMENT)
    cv.px(22, 9, C_CRIMSON)
    cv.hline(20, 24, 11, C_STONE_SH1)

    # 1px East/South wall drop shadow
    cv.vline(29, 4, 14, C_IRON0)
    cv.hline(4, 28, 14, C_IRON0)
    return cv.to_image()


def make_c07_addon_marble_urns_1x2() -> Image.Image:
    """`c07_addon_marble_urns_1x2`: formal civic entrance stone pedestal urn (16x32)."""
    cv = GridCanvas(1, 2)

    # Top manicured laurel/boxwood crown (y=3..9, x=4..11) + tiny gilt berry glints
    for y in range(3, 10):
        half = 2 if y in (3, 9) else (3 if y in (4, 8) else 4)
        for x in range(8 - half, 8 + half):
            if (x + y) % 5 == 0 and y <= 6 and x <= 8:
                cv.px(x, y, C_GOLD_HI)
            elif x < 7 and y < 7:
                cv.px(x, y, C_GRN4)
            elif x < 9 and y < 8:
                cv.px(x, y, C_GRN2)
            else:
                cv.px(x, y, C_GRN0)

    # Classical gadrooned white-marble krater urn + twin scroll handles (y=9..17)
    cv.hline(3, 12, 9, C_GOLD_HI)
    cv.hline(3, 12, 10, C_BRASS)
    # Scroll handles on outer left (x=2, y=10..13) & outer right (x=13, y=10..13)
    cv.vline(2, 10, 13, C_WHITE)
    cv.px(3, 13, C_ALABASTER)
    cv.vline(13, 10, 13, C_STONE_SH1)
    cv.px(12, 13, C_STONE_MID)
    # Fluted marble bowl body (x=4..11, y=11..15)
    for y in range(11, 16):
        x0 = 4 if y <= 13 else 5
        x1 = 11 if y <= 13 else 10
        for x in range(x0, x1 + 1):
            col = C_WHITE if x <= 5 else (C_ALABASTER if x <= 7 else (C_PARCHMENT if x <= 9 else C_STONE_MID))
            if x in (6, 8) and y in (12, 13):
                col = C_PL_CREAM
            cv.px(x, y, col)
    # Narrow urn stem & foot (y=16..18)
    cv.hline(6, 9, 16, C_PARCHMENT); cv.px(6, 16, C_WHITE); cv.px(9, 16, C_STONE_SH1)
    cv.hline(5, 10, 17, C_ALABASTER); cv.px(10, 17, C_STONE_MID)

    # Formal square marble pedestal dado (y=18..30, x=3..12)
    # Cornice cap (y=18..19)
    cv.hline(2, 12, 18, C_WHITE)
    cv.hline(2, 12, 19, C_PARCHMENT); cv.px(12, 19, C_STONE_SH1)
    # Dado shaft with sunken relief panel (y=20..28, x=3..11)
    cv.rect(3, 20, 11, 28, C_ALABASTER)
    cv.vline(3, 20, 28, C_WHITE)
    cv.vline(10, 20, 28, C_PARCHMENT)
    cv.vline(11, 20, 28, C_STONE_MID)
    cv.rect(5, 22, 9, 26, C_PL_CREAM)
    cv.vline(5, 22, 26, C_STONE_MID)
    cv.hline(5, 9, 22, C_STONE_MID)
    cv.px(7, 24, C_GOLD)  # gilt rosette in pedestal panel
    # Grounded plinth base (y=29..31, x=2..13) + 1px right shadow
    cv.hline(2, 12, 29, C_WHITE); cv.px(12, 29, C_STONE_MID)
    cv.hline(2, 12, 30, C_STONE_LT); cv.px(12, 30, C_STONE_SH2)
    cv.hline(2, 13, 31, C_IRON1)
    cv.vline(13, 19, 31, C_IRON0)
    return cv.to_image()


def make_c07_tower_clock_belfry_4x3() -> Image.Image:
    """`c07_tower_clock_belfry_4x3`: steep blue-slate pavilion roof + open bronze-bell arcade (64x48).

    Matches `cf_tower_granite_shaft_b_4w` (`x=8..55`) seamlessly at `y=47`!
    """
    cv = GridCanvas(4, 3)

    # 1) Gilded finial spire at roof apex (x=31..32, y=0..5)
    cv.vline(31, 0, 5, C_GOLD_HI)
    cv.vline(32, 1, 5, C_BRASS)
    cv.hline(29, 34, 2, C_GOLD)
    cv.rect(30, 4, 33, 5, C_GOLD)

    # 2) Steep 3/4 Blue-Slate Pavilion Roof (y=5..27, overhanging eaves x=3..60 at y=25..27)
    for y in range(5, 28):
        t = (y - 5) / 22.0
        half_w = int(round(2 + t * 26.5))  # 2 -> 28.5 (x=3..60)
        x0, x1 = 31 - half_w, 32 + half_w
        hip_l = int(round(31 - t * 18))
        hip_r = int(round(32 + t * 18))
        shingle_row = (y % 4 == 0)
        for x in range(x0, x1 + 1):
            if x in (x0, hip_l):
                col = C_SLATE_RIM if x == x0 else C_GOLD
            elif x in (x1, hip_r):
                col = C_NAVY0 if x == x1 else C_BRONZE_SH
            elif x < hip_l:
                # Sunlit West facet
                col = C_SLATE_RIM if (shingle_row and x % 3 == 0) else (C_SLATE_HI if not shingle_row else C_SLATE_LIT)
            elif x <= hip_r:
                # Front facet
                col = C_SLATE_HI if (not shingle_row and (x + y) % 5 == 0) else (C_SLATE_LIT if not shingle_row else C_SLATE_MID)
            else:
                # Shaded East facet
                col = C_SLATE_SH2 if not shingle_row else C_NAVY0
            cv.px(x, y, col)

    # Eave soffit & carved dentil cornice (y=28..30, x=6..57 -> shaft x=8..55)
    cv.hline(5, 58, 28, C_IRON0)
    cv.hline(7, 56, 29, C_ALABASTER)
    for dx in range(9, 55, 3):
        cv.px(dx, 30, C_WHITE)
        cv.px(dx + 1, 30, C_STONE_SH2)
        cv.px(dx + 2, 30, C_STONE_MID)
    cv.px(7, 29, C_WHITE); cv.px(56, 29, C_STONE_SH1)

    # 3) Open Stone Belfry Lantern Stage (y=31..47, exact x=8..55 shaft width!)
    for y in range(31, 48):
        for x in range(8, 56):
            if x == 8:
                col = C_IRON1
            elif x in (9, 10):
                col = C_WHITE if (y // 4) % 2 == 0 else C_PL_IVORY
            elif x == 55:
                col = C_IRON0
            elif x >= 49:
                col = C_STONE_SH1 if y % 4 != 0 else C_STONE_SH2
            else:
                col = C_PARCHMENT if (x + y // 4) % 2 == 0 else C_PL_CREAM
                if y % 4 == 0:
                    col = C_PL_MID
            cv.px(x, y, col)

    # Twin arched open belfry bays (left x=14..27, right x=36..49, y=33..44) with gleaming bronze bells!
    for bx0, bx1 in ((14, 27), (36, 49)):
        bcx = (bx0 + bx1) / 2.0
        for y in range(33, 45):
            for x in range(bx0, bx1 + 1):
                if y < 37 and abs(x - bcx) > (y - 31) * 1.35:
                    continue
                if x == bx0 or (y == 33):
                    cv.px(x, y, C_STONE_HI)
                elif x == bx1:
                    cv.px(x, y, C_WHITE)
                else:
                    cv.px(x, y, C_NAVY0 if x > bcx else C_WOOD0)
        # Hanging bronze council bell inside each arch
        icx = int(round(bcx))
        cv.hline(icx - 1, icx + 1, 35, C_BRONZE)
        cv.rect(icx - 2, 36, icx + 2, 39, C_GOLD)
        cv.vline(icx - 2, 36, 41, C_GOLD_HI)
        cv.vline(icx + 2, 36, 41, C_BRONZE_SH)
        cv.rect(icx - 3, 40, icx + 3, 41, C_GOLD)
        cv.hline(icx - 4, icx + 4, 42, C_GOLD_HI)
        cv.px(icx + 4, 42, C_BRONZE_SH)
        cv.px(icx, 43, C_WHITE)  # bell clapper

    # Moulded stone stringcourse sill at bottom (y=45..47, x=8..55)
    cv.hline(8, 55, 45, C_WHITE); cv.hline(49, 55, 45, C_STONE_LT)
    cv.hline(8, 55, 46, C_PARCHMENT); cv.hline(49, 55, 46, C_STONE_SH1)
    cv.hline(8, 55, 47, C_STONE_SH2); cv.px(55, 47, C_IRON0)
    return cv.to_image()


def make_c07_crown_abbey_spire_2x3() -> Image.Image:
    """`c07_crown_abbey_spire_2x3`: slender Gothic crossing flèche / belfry spirelet (32x48, all cells keep transparent margins)."""
    cv = GridCanvas(2, 3)

    # 1) Gilded summit cross (y=0..6, x=13..18)
    cv.vline(15, 0, 6, C_WHITE)
    cv.vline(16, 0, 6, C_GOLD)
    cv.hline(13, 18, 2, C_GOLD_HI)
    cv.px(18, 2, C_BRONZE_SH)
    cv.rect(14, 5, 17, 6, C_BRASS)

    # 2) Slender octagonal blue-slate spire (y=7..27, x=5..26 so outer 5px stays transparent!)
    for y in range(7, 28):
        t = (y - 7) / 20.0
        hw = int(round(1.5 + t * 8.5))  # 2 -> 10 (x=5..26)
        x0, x1 = 15 - hw, 16 + hw
        for x in range(x0, x1 + 1):
            if x == x0:
                col = C_SLATE_RIM
            elif x == x1:
                col = C_NAVY0
            elif x < 15 - hw // 3:
                col = C_SLATE_HI if y % 3 != 0 else C_SLATE_RIM
            elif x <= 16 + hw // 3:
                col = C_SLATE_LIT if y % 3 != 0 else C_SLATE_MID
            else:
                col = C_SLATE_SH2 if y % 3 != 0 else C_NAVY0
            cv.px(x, y, col)
    # Crisp spire eave cornice (y=28..29, x=4..27)
    cv.hline(4, 27, 28, C_GOLD_HI); cv.hline(20, 27, 28, C_BRONZE_SH)
    cv.hline(5, 26, 29, C_IRON0)

    # 3) Octagonal limestone louvered belfry lantern (y=30..39, x=6..25)
    for y in range(30, 40):
        for x in range(6, 26):
            if x in (6, 7):
                cv.px(x, y, C_WHITE)
            elif x in (24, 25):
                cv.px(x, y, C_STONE_SH2 if x == 24 else C_IRON0)
            else:
                cv.px(x, y, C_PL_IVORY if x < 18 else C_STONE_MID)
    # Twin pointed lancet bell louvers (x=9..13 & x=18..22, y=31..38)
    for lx0 in (9, 18):
        cv.rect(lx0, 32, lx0 + 4, 38, C_NAVY0)
        cv.hline(lx0 + 1, lx0 + 3, 31, C_NAVY0)
        for ly in (33, 35, 37):
            cv.hline(lx0 + 1, lx0 + 3, ly, C_GOLD if ly == 35 else C_WOOD5)
    cv.hline(5, 26, 39, C_ALABASTER); cv.hline(20, 26, 39, C_STONE_SH1)

    # 4) Flared warm limestone & bronze saddle base straddling crossing ridge (y=40..47, x=3..28)
    for step in range(8):
        yy = 40 + step
        lx0, lx1 = max(3, 6 - step // 2), max(8, 15 - step // 2)
        rx0, rx1 = min(23, 16 + step // 2), min(28, 25 + step // 2)
        cv.hline(lx0, lx1, yy, C_PL_CREAM if step < 4 else C_PARCHMENT)
        cv.px(lx0, yy, C_WHITE)
        cv.hline(rx0, rx1, yy, C_PL_SH if step < 4 else C_STONE_SH2)
        cv.px(rx1, yy, C_IRON0)
    return cv.to_image()


def author_all_c07_parts() -> list[Path]:
    """Generate & strictly verify all 9 `c07_*` modular parts."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    for stale in PARTS_DIR.glob("*.png"):
        stale.unlink()

    specs: list[tuple[str, Image.Image]] = [
        ("c07_clockface_2x2.png", make_c07_clockface_2x2()),
        ("c07_cross_finial_2x2.png", make_c07_cross_finial_2x2()),
        ("c07_sign_bank_coins_1x1.png", make_c07_sign_bank_coins_1x1()),
        ("c07_sign_post_horn_1x1.png", make_c07_sign_post_horn_1x1()),
        ("c07_sign_guild_crest_1x1.png", make_c07_sign_guild_crest_1x1()),
        ("c07_addon_notice_board_2x1.png", make_c07_addon_notice_board_2x1()),
        ("c07_addon_marble_urns_1x2.png", make_c07_addon_marble_urns_1x2()),
        ("c07_tower_clock_belfry_4x3.png", make_c07_tower_clock_belfry_4x3()),
        ("c07_crown_abbey_spire_2x3.png", make_c07_crown_abbey_spire_2x3()),
    ]

    # Ensure overlay parts never become 100% opaque in any 16x16 subcell so `lower` remains intact!
    overlay_names = {
        "c07_clockface_2x2.png",
        "c07_cross_finial_2x2.png",
        "c07_sign_bank_coins_1x1.png",
        "c07_sign_post_horn_1x1.png",
        "c07_sign_guild_crest_1x1.png",
        "c07_addon_notice_board_2x1.png",
        "c07_addon_marble_urns_1x2.png",
        "c07_crown_abbey_spire_2x3.png",
    }

    saved: list[Path] = []
    for fname, im in specs:
        if fname in overlay_names:
            arr = np.asarray(im)
            for ry in range(im.height // 16):
                for rx in range(im.width // 16):
                    sub_a = arr[ry * 16 : (ry + 1) * 16, rx * 16 : (rx + 1) * 16, 3]
                    assert not (sub_a == 255).all(), f"{fname} cell ({rx},{ry}) became 100% opaque!"
        saved.append(save_verified_part(im, PARTS_DIR / fname))
    return saved


# =============================================================================
# PART B — ASSEMBLE 10 DISTINCT SACRED & CIVIC LANDMARK BUILDINGS (`cat: "town"`)
# =============================================================================


def build_10_sacred_civic_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # -------------------------------------------------------------------------
    # 1. `c07_cruciform_abbey` — 십자(+) 교차지붕 대수도원 (14x11 = 154 -> xlarge)
    # -------------------------------------------------------------------------
    st_01: list[dict[str, Any]] = [
        # Continuous 14w Hipped Royal-Slate Transept Roof (`x=0..13, y=3..5`) + Twin Carved Abbey Chimneys
        {"part": "tc2_chimney_stone_2x2", "x": 1, "y": 2},
        {"part": "tc2_chimney_stone_2x2", "x": 11, "y": 2},
        {"part": "sl_roof_hip_l", "x": 0, "y": 3},
        {"part": "sl_roof_hip_mB", "x": 2, "y": 3},
        *[{"part": "sl_roof_hip_mA", "x": ix, "y": 3} for ix in range(3, 11)],
        {"part": "sl_roof_hip_mB", "x": 11, "y": 3},
        {"part": "sl_roof_hip_r", "x": 12, "y": 3},
        # Recessed Left & Right Dressed-Ashlar Transept Wings (`x=0..4` & `x=9..13, y=6..9`, baseline `y=9`)
        {"macro": "wall_span", "x": 0, "y": 6, "w": 14, "left": "ge_wall_stone_l", "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"], "right": "ge_wall_stone_r"},
        {"part": "sl_win_lancet_stained", "x": 1, "y": 6},
        {"part": "mc_win_arch_chapel_1w", "x": 3, "y": 6},
        {"part": "mc_win_arch_chapel_1w", "x": 10, "y": 6},
        {"part": "sl_win_lancet_stained", "x": 11, "y": 6},
        {"macro": "wall_span", "x": 0, "y": 8, "w": 14, "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r"},
        {"part": "rs_win_stained_lancet", "x": 1, "y": 8},
        {"part": "mc_win_arch_chapel_1w", "x": 3, "y": 8},
        {"part": "mc_win_arch_chapel_1w", "x": 10, "y": 8},
        {"part": "rs_win_stained_lancet", "x": 11, "y": 8},
        # Outer Transept Pinnacle Buttresses + Vertical AO Contact Shadows at Nave-Transept Junctions (`x=4` & `x=9`)
        {"part": "rs_buttress_sun_pinnacle_5h", "x": 0, "y": 5},
        {"part": "rs_buttress_sun_pinnacle_5h", "x": 13, "y": 5},
        {"part": "c12_ao_seam_left_1x3", "x": 4, "y": 6},
        {"part": "c12_ao_seam_left_1x3", "x": 4, "y": 7},
        {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 6},
        {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 8},
        {"part": "c07_addon_marble_urns_1x2", "x": 4, "y": 8},
        {"part": "c07_addon_marble_urns_1x2", "x": 9, "y": 8},
        # Central `+` Crossing Valley (`y=3..4`) + Gothic Crossing Spirelet (`y=1..3` straddling ridge!) + Rose Gable (`y=4..5`)
        {"part": "sl_gable_valley_4w", "x": 5, "y": 3},
        {"part": "c07_crown_abbey_spire_2x3", "x": 6, "y": 1},
        {"part": "rs_gable_sun_rose", "x": 5, "y": 4},
        # Forward (+1 Tile South, baseline `y=10`!) Sanctuary Nave (`x=5..8, y=6..10`)
        {"macro": "wall_span", "x": 5, "y": 6, "w": 4, "left": "ge_wall_stone_l", "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"], "right": "ge_wall_stone_r"},
        {"part": "c05_win_arcane_stained_2w", "x": 6, "y": 6},
        {"macro": "band_span", "x": 5, "y": 8, "w": 4, "left": "ge_band_stone_l", "mids": ["ge_band_stone_m"], "right": "ge_band_stone_r"},
        {"part": "c08_crest_pediment_2x1", "x": 6, "y": 8},
        {"macro": "wall_span", "x": 5, "y": 9, "w": 4, "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r"},
        {"part": "rs_buttress_sun_pinnacle_5h", "x": 5, "y": 6},
        {"part": "rs_buttress_sun_pinnacle_5h", "x": 8, "y": 6},
        {"part": "cavity_arch_2x2", "x": 6, "y": 9},
    ]
    buildings.append({
        "id": "c07_cruciform_abbey",
        "name": "십자(+) 교차지붕 대수도원",
        "enName": "Cruciform Cross-Roof Grand Abbey",
        "description": "테라코타 십자(+) 교차지붕 중앙에 고딕 소첨탑 종루가 솟고, 스테인드글라스 첨두창 양 익랑과 장미창 정면 신랑이 전진 돌출한 대수도원.",
        "cat": "town",
        "interior": ["chapel"],
        "tags": ["수도원", "대수도원", "성당", "예배당", "교회", "십자지붕", "abbey", "monastery", "chapel", "sacred", "cruciform", "town"],
        "width": 14,
        "height": 11,
        "stamps": st_01,
        "doorEvents": [{
            "x": 6, "y": 9, "w": 2, "h": 2,
            "cavity": "cavity_arch_2x2",
            "doorClosed": "door_arch_iron_f0",
            "doorStrip": "door_arch_iron_strip",
        }],
    })

    # -------------------------------------------------------------------------
    # 2. `c07_double_cross_cathedral` — 쌍십자(++) 대성당 (16x12 = 192 -> xlarge)
    # -------------------------------------------------------------------------
    st_02: list[dict[str, Any]] = [
        # Main 16w Blue-Slate Nave Roof (`x=0..15, y=3..5`) + Outer Aisles (`x=0..1, 14..15, y=6..9`)
        {"macro": "ridge_span", "x": 0, "y": 3, "w": 16, "left": "sl_roof_hip_l", "mids": ["sl_roof_hip_mA", "sl_roof_hip_mB", "sl_roof_hip_mA"], "right": "sl_roof_hip_r"},
        {"macro": "wall_span", "x": 0, "y": 6, "w": 16, "left": "sl_wall_ashlar_l", "mids": ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"], "right": "sl_wall_ashlar_r"},
        {"macro": "wall_span", "x": 0, "y": 8, "w": 16, "left": "sl_wall_plinth_l", "mids": ["sl_wall_plinth_m"], "right": "sl_wall_plinth_r"},
        {"part": "sl_win_lancet_stained", "x": 0, "y": 7},
        {"part": "sl_win_lancet_stained", "x": 14, "y": 7},
        # Twin Cross-Transepts (`++` Double Cross at `x=2..5` & `x=10..13`, stepping south to `y=10`)
        {"part": "sl_gable_valley_4w", "x": 2, "y": 3},
        {"part": "sl_gable_slope_4w", "x": 2, "y": 5},
        {"part": "sl_gable_front_4w", "x": 2, "y": 6},
        {"part": "c07_cross_finial_2x2", "x": 3, "y": 5},
        {"macro": "band_span", "x": 2, "y": 8, "w": 4, "left": "sl_band_cornice_l", "mids": ["sl_band_cornice_m"], "right": "sl_band_cornice_r"},
        {"macro": "wall_span", "x": 2, "y": 9, "w": 4, "left": "sl_wall_plinth_l", "mids": ["sl_wall_plinth_m"], "right": "sl_wall_plinth_r"},
        {"part": "rs_win_stained_lancet", "x": 3, "y": 9},
        {"part": "rs_buttress_sun_pinnacle_5h", "x": 2, "y": 6},

        {"part": "sl_gable_valley_4w", "x": 10, "y": 3},
        {"part": "sl_gable_slope_4w", "x": 10, "y": 5},
        {"part": "sl_gable_front_4w", "x": 10, "y": 6},
        {"part": "c07_cross_finial_2x2", "x": 11, "y": 5},
        {"macro": "band_span", "x": 10, "y": 8, "w": 4, "left": "sl_band_cornice_l", "mids": ["sl_band_cornice_m"], "right": "sl_band_cornice_r"},
        {"macro": "wall_span", "x": 10, "y": 9, "w": 4, "left": "sl_wall_plinth_l", "mids": ["sl_wall_plinth_m"], "right": "sl_wall_plinth_r"},
        {"part": "rs_win_stained_lancet", "x": 11, "y": 9},
        {"part": "rs_buttress_sun_pinnacle_5h", "x": 13, "y": 6},
        # Monumental Central Spire (`x=6..9, y=0..3`) + Forward-Stepped Rose Portal (`x=6..9, y=3..11`)
        {"part": "rs_tower_sun_belfry_top", "x": 6, "y": 0},
        {"part": "sl_gable_valley_4w", "x": 6, "y": 3},
        {"part": "sl_gable_slope_4w", "x": 6, "y": 5},
        {"part": "rs_gable_sun_rose", "x": 6, "y": 6},
        {"macro": "wall_span", "x": 6, "y": 8, "w": 4, "left": "sl_wall_ashlar_l", "mids": ["sl_wall_ashlar_mA"], "right": "sl_wall_ashlar_r"},
        {"macro": "band_span", "x": 6, "y": 9, "w": 4, "left": "sl_band_cornice_l", "mids": ["sl_band_cornice_m"], "right": "sl_band_cornice_r"},
        {"macro": "wall_span", "x": 6, "y": 10, "w": 4, "left": "sl_wall_plinth_l", "mids": ["sl_wall_plinth_m"], "right": "sl_wall_plinth_r"},
        {"part": "rs_buttress_sun_pinnacle_5h", "x": 6, "y": 7},
        {"part": "rs_buttress_sun_pinnacle_5h", "x": 9, "y": 7},
        {"part": "cavity_arch_2x2", "x": 7, "y": 10},
    ]
    buildings.append({
        "id": "c07_double_cross_cathedral",
        "name": "쌍십자(++) 대성당",
        "enName": "Double-Cross Grand Rose Cathedral",
        "description": "쌍십자(++) 전진 교차 익랑과 고딕 피나클 부벽 중앙에 황금십자 대첨탑과 스테인드글라스 태양 장미창 대현관이 우뚝 솟은 기념비적 대성당.",
        "cat": "town",
        "interior": ["chapel"],
        "tags": ["성당", "대성당", "교회", "예배당", "신전", "장미창", "첨탑", "cathedral", "chapel", "church", "sacred", "rose_portal", "town"],
        "width": 16,
        "height": 12,
        "stamps": st_02,
        "doorEvents": [{
            "x": 7, "y": 10, "w": 2, "h": 2,
            "cavity": "cavity_arch_2x2",
            "doorClosed": "door_arch_iron_f0",
            "doorStrip": "door_arch_iron_strip",
        }],
    })

    # -------------------------------------------------------------------------
    # 3. `c07_nested_gable_chapel` — 중첩 박공 마을 예배당 (6x11 = 66 -> medium)
    # -------------------------------------------------------------------------
    st_03: list[dict[str, Any]] = [
        {"part": "lf_gable_ridge_6w", "x": 0, "y": 1},
        {"part": "c07_cross_finial_2x2", "x": 2, "y": 0},
        {"part": "lf_gable_tympanum_6w", "x": 0, "y": 4},
        {"part": "cc_win_rose_chapel_2w", "x": 2, "y": 5},
        {"macro": "band_span", "x": 0, "y": 7, "w": 6, "left": "cc_wall_nave1h_l", "mids": ["cc_wall_nave1h_m"], "right": "cc_wall_nave1h_r"},
        {"part": "cc_wall_nave1f_l", "x": 0, "y": 8},
        {"part": "cc_wall_nave1f_m", "x": 1, "y": 8},
        {"part": "cc_wall_nave1f_m", "x": 2, "y": 8},
        {"part": "cc_wall_nave1f_m", "x": 3, "y": 8},
        {"part": "cc_wall_nave1f_m", "x": 4, "y": 8},
        {"part": "cc_wall_nave1f_porch_cast_l", "x": 5, "y": 8},
        {"part": "mc_win_arch_chapel_1w", "x": 0, "y": 8},
        {"part": "mc_win_arch_chapel_1w", "x": 5, "y": 8},
        # Nested Forward-Projecting (+1 tile south!) 4w Stone Vestibule Gable (`x=1..4, y=7..10`)
        {"part": "cc_vestibule_gable_4x2", "x": 1, "y": 7},
        {"macro": "wall_span", "x": 1, "y": 9, "w": 4, "left": "mc_wall_field1f_l", "mids": ["mc_wall_field1f_mA", "mc_wall_field1f_mB"], "right": "mc_wall_field1f_r"},
        {"part": "addon_lantern_lit", "x": 1, "y": 9},
        {"part": "cavity_arch_2x2", "x": 2, "y": 9},
        {"part": "addon_lantern_lit", "x": 4, "y": 9},
    ]
    buildings.append({
        "id": "c07_nested_gable_chapel",
        "name": "중첩 박공 마을 예배당",
        "enName": "Nested-Gable Village Stone Chapel",
        "description": "청동 십자가 피니얼과 장미창이 박힌 급경사 주 박공 앞으로 아담한 석조 현관 박공이 겹쳐 돌출한 아늑한 마을 예배당.",
        "cat": "town",
        "interior": ["chapel"],
        "tags": ["예배당", "교회", "마을교회", "성당", "중첩박공", "chapel", "church", "village_chapel", "sacred", "town"],
        "width": 6,
        "height": 11,
        "stamps": st_03,
        "doorEvents": [{
            "x": 2, "y": 9, "w": 2, "h": 2,
            "cavity": "cavity_arch_2x2",
            "doorClosed": "door_arch_iron_f0",
            "doorStrip": "door_arch_iron_strip",
        }],
    })

    # -------------------------------------------------------------------------
    # 4. `c07_protruding_belltower_chapel` — 전방 돌출 종탑 예배당 (11x9 = 99 -> large)
    # -------------------------------------------------------------------------
    st_04: list[dict[str, Any]] = [
        # Mossy-terracotta chapel nave (`x=0..7, y=1..6`, ground=row 6) + rooftop cross finial
        {"part": "mc_roof_l", "x": 0, "y": 1},
        {"part": "mc_roof_mA", "x": 2, "y": 1},
        {"part": "mc_roof_mB", "x": 3, "y": 1},
        {"part": "mc_roof_mA", "x": 4, "y": 1},
        {"part": "mc_roof_mB", "x": 5, "y": 1},
        {"part": "mc_roof_mA", "x": 6, "y": 1},
        {"part": "mc_roof_mB", "x": 7, "y": 1},
        {"part": "c07_cross_finial_2x2", "x": 3, "y": 0},
        {"macro": "band_span", "x": 0, "y": 4, "w": 8, "left": "mc_band_l", "mids": ["mc_band_m"], "right": "mc_band_m"},
        {"macro": "wall_span", "x": 0, "y": 5, "w": 8, "left": "mc_wall_field1f_l", "mids": ["mc_wall_field1f_mA", "mc_wall_field1f_mB"], "right": "mc_wall_field1f_mA"},
        {"part": "mc_win_arch_chapel_1w", "x": 1, "y": 5},
        {"part": "mc_addon_ivy_wall_1x2", "x": 2, "y": 5},
        {"part": "cavity_arch_2x2", "x": 3, "y": 5},
        {"part": "addon_lantern_lit", "x": 5, "y": 5},
        {"part": "mc_win_arch_chapel_1w", "x": 6, "y": 5},
        # Hugging 2px AO seam shadow against protruding belfry West wall
        {"part": "mc_ao_seam_left_1x6", "x": 7, "y": 1},
        # Forward +2-tile protruding Mossy Stone Belltower (`x=7..10, y=0..8`)
        {"part": "mc_belltower_base_4x3", "x": 7, "y": 6},
        {"part": "mc_belltower_shaft_4x2", "x": 7, "y": 4},
        {"part": "mc_belltower_top_4x4", "x": 7, "y": 0},
    ]
    buildings.append({
        "id": "c07_protruding_belltower_chapel",
        "name": "전방 돌출 종탑 예배당",
        "enName": "Protruding-Belltower Mossy Chapel",
        "description": "덩굴 낀 야석 예배당 우측으로 청동 대종이 걸린 3단 이끼 석조 종탑이 남쪽으로 2칸 전진 돌출한 고풍스러운 교구 예배당.",
        "cat": "town",
        "interior": ["chapel"],
        "tags": ["예배당", "종탑", "교회", "성당", "이끼석조", "종루", "chapel", "belltower", "belfry", "church", "sacred", "town"],
        "width": 11,
        "height": 9,
        "stamps": st_04,
        "doorEvents": [{
            "x": 3, "y": 5, "w": 2, "h": 2,
            "cavity": "cavity_arch_2x2",
            "doorClosed": "door_arch_iron_f0",
            "doorStrip": "door_arch_iron_strip",
        }],
    })

    # -------------------------------------------------------------------------
    # 5. `c07_courtyard_guild_hq` — U자 옥상테라스 길드 본부 (14x12 = 168 -> xlarge)
    # -------------------------------------------------------------------------
    st_05: list[dict[str, Any]] = [
        # Main 12w Blue-Slate Roof (`x=1..12, y=0..2`) + Twin Limestone Chimneys + Roof Hatch
        {"macro": "ridge_span", "x": 1, "y": 0, "w": 12, "left": "tc2_roof_main_l", "mids": ["tc2_roof_main_mA", "tc2_roof_main_mB"], "right": "tc2_roof_main_r"},
        {"part": "dw_chimney_limestone_1x2", "x": 2, "y": 0},
        {"part": "dw_chimney_limestone_1x2", "x": 11, "y": 0},
        {"part": "tc2_roof_hatch_2w", "x": 6, "y": 1},
        # 2F Plaster & Half-Timber Hall (`x=1..12, y=3..5`)
        {"macro": "band_span", "x": 1, "y": 3, "w": 12, "left": "tc2_frieze_plaster_l", "mids": ["tc2_frieze_plaster_mA", "tc2_frieze_plaster_mB"], "right": "tc2_frieze_plaster_r"},
        {"macro": "wall_span", "x": 1, "y": 4, "w": 12, "left": "tc2_wall_plaster2f_l", "mids": ["tc2_wall_plaster2f_mA", "tc2_wall_plaster2f_mB"], "right": "tc2_wall_plaster2f_r"},
        # 2F Balcony Doors (static closed leaf overlaid on cavity so `doorEvents` counts the 1 ground entrance!) + Guild Windows & Banners
        {"part": "cavity_double_2x2", "x": 1, "y": 4},
        {"part": "door_tavern_double_f0", "x": 1, "y": 4},
        {"part": "tc2_win_guild_flower_2w", "x": 3, "y": 4},
        {"part": "tc2_banner_guild_1x2", "x": 5, "y": 3},
        {"part": "tc2_win_guild_arch_2w", "x": 6, "y": 4},
        {"part": "tc2_banner_guild_1x2", "x": 8, "y": 3},
        {"part": "tc2_win_guild_flower_2w", "x": 9, "y": 4},
        {"part": "cavity_double_2x2", "x": 11, "y": 4},
        {"part": "door_tavern_double_f0", "x": 11, "y": 4},
        # Outer Wrap-Around Wing Roofs + Twin 2F Walkable Roof Terraces (`x=1..3` & `x=10..12, y=6..7`)
        {"part": "tc2_wing_outer_l", "x": 0, "y": 4},
        {"part": "tc2_wing_outer_r", "x": 13, "y": 4},
        {"part": "tc2_deck_floor_l", "x": 1, "y": 6},
        {"part": "tc2_deck_floor_m", "x": 2, "y": 6},
        {"part": "tc2_deck_floor_r", "x": 3, "y": 6},
        {"part": "tc2_terrace_rail_3x2", "x": 1, "y": 6},
        {"part": "tc2_deck_floor_l", "x": 10, "y": 6},
        {"part": "tc2_deck_floor_m", "x": 11, "y": 6},
        {"part": "tc2_deck_floor_r", "x": 12, "y": 6},
        {"part": "tc2_terrace_rail_3x2", "x": 10, "y": 6},
        # Central Portico Roof & Inner Hip Valleys (`x=4..9, y=6`) + Wing Front Eave Dormers (`y=8`)
        {"part": "tc2_valley_hip_l", "x": 4, "y": 6},
        {"part": "tc2_portico_roof_mA", "x": 5, "y": 6},
        {"part": "tc2_portico_roof_mB", "x": 6, "y": 6},
        {"part": "tc2_portico_roof_mA", "x": 7, "y": 6},
        {"part": "tc2_portico_roof_mB", "x": 8, "y": 6},
        {"part": "tc2_valley_hip_r", "x": 9, "y": 6},
        {"part": "tc2_wing_eave_dormer", "x": 1, "y": 8},
        {"part": "tc2_wing_eave_m", "x": 2, "y": 8},
        {"part": "tc2_wing_eave_dormer", "x": 3, "y": 8},
        {"part": "tc2_wing_eave_dormer", "x": 10, "y": 8},
        {"part": "tc2_wing_eave_m", "x": 11, "y": 8},
        {"part": "tc2_wing_eave_dormer", "x": 12, "y": 8},
        # Recessed Central 1F Courtyard Portico (`x=5..8, y=7..11`)
        {"macro": "band_span", "x": 5, "y": 7, "w": 4, "left": "tc2_frieze_brick_l", "mids": ["tc2_frieze_brick_mA", "tc2_frieze_brick_mB"], "right": "tc2_frieze_brick_r"},
        {"macro": "wall_span", "x": 5, "y": 8, "w": 4, "left": "tc2_wall_brick1f_l", "mids": ["tc2_wall_brick1f_mA", "tc2_wall_brick1f_mB"], "right": "tc2_wall_brick1f_r"},
        *[
            {"part": "tc2_courtyard_floor_mB" if (cx + cy) % 3 == 0 else "tc2_courtyard_floor_mA", "x": cx, "y": cy}
            for cy in (10, 11) for cx in range(5, 9)
        ],
        {"part": "tc2_banner_guild_1x2", "x": 5, "y": 7},
        {"part": "tc2_portico_pier_1x2", "x": 5, "y": 9},
        {"part": "cavity_double_2x2", "x": 6, "y": 8},
        {"part": "tc2_banner_guild_1x2", "x": 8, "y": 7},
        {"part": "tc2_portico_pier_1x2", "x": 8, "y": 9},
        # Twin Forward-Projecting 1F U-Wings (`x=0..4` & `x=9..13, y=9..11`) with Quest Notice Board & Guild Crests!
        {"macro": "band_span", "x": 0, "y": 9, "w": 5, "left": "tc2_frieze_brick_l", "mids": ["tc2_frieze_brick_mA", "tc2_frieze_brick_mB", "tc2_frieze_brick_mA"], "right": "tc2_frieze_brick_r"},
        {"macro": "wall_span", "x": 0, "y": 10, "w": 5, "left": "tc2_wall_brick1f_l", "mids": ["tc2_wall_brick1f_mA", "tc2_wall_brick1f_mB", "tc2_wall_brick1f_mA"], "right": "tc2_wall_brick1f_r"},
        {"part": "tc2_win_guild_arch_1w", "x": 0, "y": 10},
        {"part": "c07_addon_notice_board_2x1", "x": 1, "y": 10},
        {"part": "c07_sign_guild_crest_1x1", "x": 3, "y": 10},
        {"part": "tc2_win_guild_arch_1w", "x": 4, "y": 10},

        {"macro": "band_span", "x": 9, "y": 9, "w": 5, "left": "tc2_frieze_brick_l", "mids": ["tc2_frieze_brick_mA", "tc2_frieze_brick_mB", "tc2_frieze_brick_mA"], "right": "tc2_frieze_brick_r"},
        {"macro": "wall_span", "x": 9, "y": 10, "w": 5, "left": "tc2_wall_brick1f_l", "mids": ["tc2_wall_brick1f_mA", "tc2_wall_brick1f_mB", "tc2_wall_brick1f_mA"], "right": "tc2_wall_brick1f_r"},
        {"part": "tc2_win_guild_arch_1w", "x": 9, "y": 10},
        {"part": "c07_sign_guild_crest_1x1", "x": 10, "y": 10},
        {"part": "c07_addon_notice_board_2x1", "x": 11, "y": 10},
        {"part": "tc2_win_guild_arch_1w", "x": 13, "y": 10},
    ]
    buildings.append({
        "id": "c07_courtyard_guild_hq",
        "name": "U자 옥상테라스 길드 본부",
        "enName": "U-Courtyard Terrace Adventurer Guild HQ",
        "description": "쌍둥이 2층 옥상 테라스와 진홍 길드 배너가 드리워진 U자 석조 중정 입구 양옆으로 의뢰 게시판과 길드 문장 현판이 걸린 대길드 본부.",
        "cat": "town",
        "interior": ["great_hall", "waiting_room"],
        "tags": ["길드", "길드본부", "모험가길드", "용병길드", "의뢰소", "중정", "테라스", "guild", "guild_hq", "adventurer_guild", "courtyard", "civic", "town"],
        "width": 14,
        "height": 12,
        "stamps": st_05,
        "doorEvents": [{
            "x": 6, "y": 8, "w": 2, "h": 2,
            "cavity": "cavity_double_2x2",
            "doorClosed": "door_tavern_double_f0",
            "doorStrip": "door_tavern_double_strip",
        }],
    })

    # -------------------------------------------------------------------------
    # 6. `c07_stepped_merchant_guild` — 3층 계단박공 상인 길드관 (10x12 = 120 -> large)
    # -------------------------------------------------------------------------
    st_06: list[dict[str, Any]] = [
        {"macro": "ridge_span", "x": 0, "y": 1, "w": 10, "left": "bg_roof_l", "mids": ["bg_roof_mA"], "right": "bg_roof_r"},
        {"part": "bg_chimney_2x2", "x": 1, "y": 0},
        {"part": "bg_chimney_2x2", "x": 7, "y": 0},
        {"part": "bg_stepped_gable_4w", "x": 3, "y": 1},
        # 3F Registry Gallery (`y=4..5`)
        {"macro": "wall_span", "x": 0, "y": 4, "w": 10, "left": "bg_wall_brick2f_l", "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"], "right": "bg_wall_brick2f_r"},
        {"part": "bg_win_merchant_1w", "x": 1, "y": 4},
        {"part": "bg_win_merchant_1w", "x": 2, "y": 4},
        {"part": "bg_win_arch_lit_2w", "x": 4, "y": 4},
        {"part": "bg_win_merchant_1w", "x": 7, "y": 4},
        {"part": "bg_win_merchant_1w", "x": 8, "y": 4},
        {"macro": "band_span", "x": 0, "y": 6, "w": 10, "left": "bg_band_l", "mids": ["bg_band_m"], "right": "bg_band_r"},
        # 2F Piano Nobile (`y=7..8`) with Juliette Balconies & Heraldic Banners
        {"macro": "wall_span", "x": 0, "y": 7, "w": 10, "left": "bg_wall_brick2f_l", "mids": ["bg_wall_brick2f_mB", "bg_wall_brick2f_mA"], "right": "bg_wall_brick2f_r"},
        {"part": "bg_win_balcony_2w", "x": 1, "y": 7},
        {"part": "tc2_banner_crest_alt_1x2", "x": 3, "y": 7},
        {"part": "bg_win_balcony_2w", "x": 4, "y": 7},
        {"part": "tc2_banner_crest_alt_1x2", "x": 6, "y": 7},
        {"part": "bg_win_balcony_2w", "x": 7, "y": 7},
        {"macro": "band_span", "x": 0, "y": 9, "w": 10, "left": "bg_band_l", "mids": ["bg_band_m"], "right": "bg_band_r"},
        # 1F Dark-Slate Exchange Story (`y=10..11`) with Striped Merchant Awnings + Guild Crest & Scales Signs!
        {"macro": "wall_span", "x": 0, "y": 10, "w": 10, "left": "bg_wall_slate1f_l", "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"], "right": "bg_wall_slate1f_r"},
        {"part": "tc_win_shop_awning_2w", "x": 1, "y": 10},
        {"part": "c07_sign_guild_crest_1x1", "x": 3, "y": 10},
        {"part": "cavity_arch_2x2", "x": 4, "y": 10},
        {"part": "c07_sign_bank_coins_1x1", "x": 6, "y": 10},
        {"part": "tc_win_shop_awning_2w", "x": 7, "y": 10},
    ]
    buildings.append({
        "id": "c07_stepped_merchant_guild",
        "name": "3층 계단박공 상인 길드관",
        "enName": "Crowstep-Gable 3-Story Merchant Guildhouse",
        "description": "플랑드르식 계단박공과 쌍굴뚝 아래 3층 적벽돌 회관, 철제 발코니와 1층 차양 교역창·상인 길드 문장이 어우러진 상인 길드관.",
        "cat": "town",
        "interior": ["great_hall"],
        "tags": ["상인길드", "길드", "상단", "교역소", "상공회의소", "계단박공", "적벽돌", "merchant_guild", "guild", "commerce", "crowstep", "town"],
        "width": 10,
        "height": 12,
        "stamps": st_06,
        "doorEvents": [{
            "x": 4, "y": 10, "w": 2, "h": 2,
            "cavity": "cavity_arch_2x2",
            "doorClosed": "door_arch_iron_f0",
            "doorStrip": "door_arch_iron_strip",
        }],
    })

    # -------------------------------------------------------------------------
    # 7. `c07_tshape_town_hall` — T자 단차 시청사·관청 (14x9 = 126 -> large)
    # -------------------------------------------------------------------------
    st_07_slate = ["c11_slab_slate_a", "c11_slab_slate_b"]
    st_07: list[dict[str, Any]] = [
        # --- Recessed Left 1F Mansard & Dressed-Limestone Registry Wing (`x=0..4, y=0..7`, baseline `y=7`!) ---
        {"part": "bg_chimney_2x2", "x": 0, "y": 0},
        {"part": "rd_parapet_north_nw_1x1", "x": 0, "y": 1},
        *[{"part": "rd_parapet_north_m_1x1", "x": cx, "y": 1} for cx in range(1, 5)],
        *[{"part": st_07_slate[(cx + cy) % 2], "x": cx, "y": cy} for cy in (2, 3) for cx in range(5)],
        {"part": "rd_parapet_west_1x1", "x": 0, "y": 2},
        {"part": "rd_parapet_south_sw_1x1", "x": 0, "y": 3},
        *[{"part": "rd_parapet_south_m_1x1", "x": cx, "y": 3} for cx in range(1, 5)],
        {"part": "c11_roof_skylight_2x1", "x": 2, "y": 2},
        {"part": "c24_mansard_eave_l", "x": 0, "y": 4},
        *[{"part": "c24_mansard_eave_m", "x": cx, "y": 4} for cx in range(1, 5)],
        {"part": "c24_mansard_dormer_2x2", "x": 1, "y": 4},
        {"macro": "wall_span", "x": 0, "y": 6, "w": 5, "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_m"},
        {"part": "c07_addon_notice_board_2x1", "x": 0, "y": 6},
        {"part": "tc_win_casement_lit_1w", "x": 2, "y": 6},
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 5},

        # --- Recessed Right 1F Mansard & Dressed-Limestone Edict Wing (`x=9..13, y=0..7`, baseline `y=7`!) ---
        {"part": "bg_chimney_2x2", "x": 12, "y": 0},
        *[{"part": "rd_parapet_north_m_1x1", "x": cx, "y": 1} for cx in range(9, 13)],
        {"part": "rd_parapet_north_ne_1x1", "x": 13, "y": 1},
        *[{"part": st_07_slate[(cx + cy) % 2], "x": cx, "y": cy} for cy in (2, 3) for cx in range(9, 14)],
        {"part": "rd_parapet_east_1x1", "x": 13, "y": 2},
        *[{"part": "rd_parapet_south_m_1x1", "x": cx, "y": 3} for cx in range(9, 13)],
        {"part": "rd_parapet_south_se_1x1", "x": 13, "y": 3},
        {"part": "c11_roof_skylight_2x1", "x": 10, "y": 2},
        *[{"part": "c24_mansard_eave_m", "x": cx, "y": 4} for cx in range(9, 13)],
        {"part": "c24_mansard_eave_r", "x": 13, "y": 4},
        {"part": "c24_mansard_dormer_2x2", "x": 11, "y": 4},
        {"macro": "wall_span", "x": 9, "y": 6, "w": 5, "left": "ge_wall_plinth_m", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r"},
        {"part": "rd_ao_seam_right_1x2", "x": 10, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 10, "y": 6},
        {"part": "tc_win_casement_lit_1w", "x": 11, "y": 6},
        {"part": "c07_addon_notice_board_2x1", "x": 12, "y": 6},

        # --- +1-Tile Forward (`y=8`!) Central 6w Flemish-Brick & Limestone Civic Clocktower Pavilion (`x=4..9, y=0..8`) ---
        {"part": "rd_parapet_north_nw_1x1", "x": 4, "y": 0},
        *[{"part": "rd_parapet_north_m_1x1", "x": cx, "y": 0} for cx in range(5, 9)],
        {"part": "rd_parapet_north_ne_1x1", "x": 9, "y": 0},
        *[{"part": st_07_slate[(cx + cy + 1) % 2], "x": cx, "y": cy} for cy in (1, 2) for cx in range(4, 10)],
        {"part": "rd_parapet_west_1x1", "x": 4, "y": 1},
        {"part": "rd_parapet_east_1x1", "x": 9, "y": 1},
        {"part": "rd_parapet_south_sw_1x1", "x": 4, "y": 2},
        *[{"part": "rd_parapet_south_m_1x1", "x": cx, "y": 2} for cx in range(5, 9)],
        {"part": "rd_parapet_south_se_1x1", "x": 9, "y": 2},
        {"part": "c24_iron_cresting_2x1", "x": 4, "y": 0},
        {"part": "c19_roof_civic_clock_2x2", "x": 6, "y": 0},
        {"part": "c24_iron_cresting_2x1", "x": 8, "y": 0},
        *[{"part": "c11_slate_eave_mA" if cx % 2 == 0 else "c11_slate_eave_mB", "x": cx, "y": 3} for cx in range(4, 9)],
        {"part": "c11_slate_eave_r", "x": 9, "y": 3},
        # Solid stone backing + richly textured 2F Flemish-brick & unobstructed limestone corner quoins (`y=4..5`)
        {"macro": "wall_span", "x": 4, "y": 4, "w": 6, "left": "ge_wall_stone_l", "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"], "right": "ge_wall_stone_r"},
        {"macro": "wall_span", "x": 4, "y": 4, "w": 6, "left": "bg_wall_brick2f_l", "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"], "right": "bg_wall_brick2f_r"},
        {"part": "tc2_banner_crest_alt_1x2", "x": 5, "y": 4},
        {"part": "bg_win_balcony_2w", "x": 6, "y": 4},
        {"part": "tc2_banner_crest_alt_1x2", "x": 8, "y": 4},
        # Molded stringcourse + civic coat-of-arms pediment (`y=6`)
        {"macro": "band_span", "x": 4, "y": 6, "w": 6, "left": "ge_band_stone_l", "mids": ["ge_band_stone_m"], "right": "ge_band_stone_r"},
        {"macro": "band_span", "x": 4, "y": 6, "w": 6, "left": "bg_band_l", "mids": ["bg_band_m"], "right": "bg_band_r"},
        {"part": "c08_crest_pediment_2x1", "x": 6, "y": 6},
        # Grounded 1F dressed ashlar civic portal (`y=7..8`, baseline `y=8` = +1 tile south!)
        {"macro": "wall_span", "x": 4, "y": 7, "w": 6, "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r"},
        {"part": "c07_addon_marble_urns_1x2", "x": 4, "y": 7},
        {"part": "c19_sign_scales_law_1x1", "x": 5, "y": 7},
        {"part": "cavity_double_2x2", "x": 6, "y": 7},
        {"part": "c28_sign_crown_ledger_1x1", "x": 8, "y": 7},
        {"part": "c07_addon_marble_urns_1x2", "x": 9, "y": 7},
    ]
    buildings.append({
        "id": "c07_tshape_town_hall",
        "name": "T자 단차 시청사·관청",
        "enName": "T-Stepped Civic Town Hall",
        "description": "전진 돌출한 2층 중앙 집정관 홀 양옆으로 처마 관통 다락 도머와 포고령 게시판이 놓인 단차 날개동이 펼쳐진 T자형 시청사·관청.",
        "cat": "town",
        "interior": ["great_hall", "waiting_room"],
        "tags": ["시청", "시청사", "관청", "행정관", "촌장집", "집정관실", "공고판", "town_hall", "city_hall", "civic", "government", "dormer", "town"],
        "width": 14,
        "height": 9,
        "stamps": st_07,
        "doorEvents": [{
            "x": 6, "y": 7, "w": 2, "h": 2,
            "cavity": "cavity_double_2x2",
            "doorClosed": "door_tavern_double_f0",
            "doorStrip": "door_tavern_double_strip",
        }],
    })

    # -------------------------------------------------------------------------
    # 8. `c07_clocktower_council_hall` — 시계탑 광장 의사당 (16x11 = 176 -> xlarge)
    # -------------------------------------------------------------------------
    st_08: list[dict[str, Any]] = [
        # Continuous 16w 2-Story Limestone & Blue-Slate Assembly Hall (`x=0..15, y=2..9`)
        {"part": "tc2_chimney_stone_2x2", "x": 1, "y": 1},
        {"part": "tc2_chimney_stone_2x2", "x": 13, "y": 1},
        {"part": "sl_roof_hip_l", "x": 0, "y": 2},
        *[
            {"part": "sl_roof_hip_mB" if ix in (3, 12) else "sl_roof_hip_mA", "x": ix, "y": 2}
            for ix in range(2, 14)
        ],
        {"part": "sl_roof_hip_r", "x": 14, "y": 2},
        {"macro": "wall_span", "x": 0, "y": 5, "w": 16, "left": "sl_wall_ashlar_l", "mids": ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"], "right": "sl_wall_ashlar_r"},
        {"part": "cg_win_civic_council_2w", "x": 1, "y": 5},
        {"part": "cg_win_civic_council_2w", "x": 3, "y": 5},
        {"part": "tc2_banner_guild_1x2", "x": 5, "y": 5},
        {"part": "tc2_banner_guild_1x2", "x": 10, "y": 5},
        {"part": "cg_win_civic_council_2w", "x": 11, "y": 5},
        {"part": "cg_win_civic_council_2w", "x": 13, "y": 5},
        {"macro": "band_span", "x": 0, "y": 7, "w": 16, "left": "sl_band_cornice_l", "mids": ["sl_band_cornice_m"], "right": "sl_band_cornice_r"},
        {"macro": "wall_span", "x": 0, "y": 8, "w": 16, "left": "sl_wall_plinth_l", "mids": ["sl_wall_plinth_m"], "right": "sl_wall_plinth_r"},
        {"part": "sl_win_ashlar_lit_2w", "x": 1, "y": 8},
        {"part": "c07_addon_notice_board_2x1", "x": 3, "y": 8},
        {"part": "c07_addon_marble_urns_1x2", "x": 5, "y": 8},
        {"part": "c07_addon_marble_urns_1x2", "x": 10, "y": 8},
        {"part": "c07_addon_notice_board_2x1", "x": 11, "y": 8},
        {"part": "sl_win_ashlar_lit_2w", "x": 13, "y": 8},
        # Monumental Central Civic Clock Tower (`x=6..9, y=0..10`, +1 tile south!)
        {"part": "c07_tower_clock_belfry_4x3", "x": 6, "y": 0},
        {"part": "cf_tower_granite_shaft_b_4w", "x": 6, "y": 3},
        {"part": "c07_clockface_2x2", "x": 7, "y": 3},
        {"part": "cg_tower_belfry_frieze_4w", "x": 6, "y": 5},
        {"part": "cg_tower_clock_shaft_4w", "x": 6, "y": 6},
        {"macro": "band_span", "x": 6, "y": 8, "w": 4, "left": "sl_band_cornice_l", "mids": ["sl_band_cornice_m"], "right": "sl_band_cornice_r"},
        {"macro": "wall_span", "x": 6, "y": 9, "w": 4, "left": "sl_wall_plinth_l", "mids": ["sl_wall_plinth_m"], "right": "sl_wall_plinth_r"},
        {"part": "addon_lantern_lit", "x": 6, "y": 9},
        {"part": "cavity_arch_2x2", "x": 7, "y": 9},
        {"part": "addon_lantern_lit", "x": 9, "y": 9},
    ]
    buildings.append({
        "id": "c07_clocktower_council_hall",
        "name": "시계탑 광장 의사당",
        "enName": "Clocktower Plaza Council Assembly Hall",
        "description": "황금 테두리 로마자 대시계판(`c07_clockface_2x2`)과 청동 종루가 솟은 중앙 대시계탑을 중심으로 대칭 참사회 의사당이 펼쳐진 광장 랜드마크.",
        "cat": "town",
        "interior": ["great_hall"],
        "tags": ["시계탑", "의사당", "의회", "시청", "관청", "참사회관", "광장", "clocktower", "council_hall", "parliament", "town_hall", "civic", "town"],
        "width": 16,
        "height": 11,
        "stamps": st_08,
        "doorEvents": [{
            "x": 7, "y": 9, "w": 2, "h": 2,
            "cavity": "cavity_arch_2x2",
            "doorClosed": "door_arch_iron_f0",
            "doorStrip": "door_arch_iron_strip",
        }],
    })

    # -------------------------------------------------------------------------
    # 9. `c07_royal_marble_bank` — 왕립 은행·금고관 (12x10 = 120 -> large)
    # -------------------------------------------------------------------------
    st_09: list[dict[str, Any]] = [
        {"part": "rm_roof_l", "x": 0, "y": 1},
        {"part": "rm_roof_mB", "x": 2, "y": 1},
        *[{"part": "rm_roof_mA", "x": ix, "y": 1} for ix in range(3, 9)],
        {"part": "rm_roof_mB", "x": 9, "y": 1},
        {"part": "rm_roof_r", "x": 10, "y": 1},
        {"part": "sl_crown_royal_dome", "x": 4, "y": 0},
        # Mirror-Symmetric 2F Dressed Ivory Marble + Pilasters (`y=4..5`)
        {"part": "rm_wall_marble2f_l", "x": 0, "y": 4},
        *[
            {"part": "rm_wall_marble2f_mB" if ix in (3, 8) else "rm_wall_marble2f_mA", "x": ix, "y": 4}
            for ix in range(1, 11)
        ],
        {"part": "rm_wall_marble2f_r", "x": 11, "y": 4},
        {"part": "rm_win_pediment_day_2w", "x": 1, "y": 4},
        {"part": "rm_win_pediment_day_2w", "x": 9, "y": 4},
        {"macro": "band_span", "x": 0, "y": 6, "w": 12, "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r"},
        # Mirror-Symmetric 1F Heavy Rusticated Vault Masonry (`y=7..8`) + Iron-Balustrade Treasury Windows + Bank Coin-Scales Signs
        {"part": "rm_wall_rustic1f_l", "x": 0, "y": 7},
        *[
            {"part": "rm_wall_rustic1f_mB" if ix in (2, 9) else "rm_wall_rustic1f_mA", "x": ix, "y": 7}
            for ix in range(1, 11)
        ],
        {"part": "rm_wall_rustic1f_r", "x": 11, "y": 7},
        {"part": "sl_win_balustrade_1w", "x": 1, "y": 7},
        {"part": "sl_win_balustrade_1w", "x": 2, "y": 7},
        {"part": "c07_sign_bank_coins_1x1", "x": 3, "y": 7},
        {"part": "c07_sign_bank_coins_1x1", "x": 8, "y": 7},
        {"part": "sl_win_balustrade_1w", "x": 9, "y": 7},
        {"part": "sl_win_balustrade_1w", "x": 10, "y": 7},
        # Forward-Stepped (+1 tile south!) 4w Classical Marble Pediment Portico (`x=4..7, y=3..9`)
        {"part": "rm_pediment_4w", "x": 4, "y": 3},
        {"macro": "wall_span", "x": 4, "y": 5, "w": 4, "left": "rm_wall_marble2f_l", "mids": ["rm_wall_marble2f_mA"], "right": "rm_wall_marble2f_r"},
        {"part": "rm_win_rose_oculus_2w", "x": 5, "y": 5},
        {"macro": "band_span", "x": 4, "y": 7, "w": 4, "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r"},
        {"macro": "wall_span", "x": 4, "y": 8, "w": 4, "left": "rm_wall_rustic1f_l", "mids": ["rm_wall_rustic1f_mA"], "right": "rm_wall_rustic1f_r"},
        {"part": "c07_addon_marble_urns_1x2", "x": 4, "y": 8},
        {"part": "cavity_arch_2x2", "x": 5, "y": 8},
        {"part": "c07_addon_marble_urns_1x2", "x": 7, "y": 8},
    ]
    buildings.append({
        "id": "c07_royal_marble_bank",
        "name": "왕립 은행·금고관",
        "enName": "Royal Marble Treasury & Bank",
        "description": "황금 리브 돔과 고전주의 백대리석 페디먼트 포티코 아래 석조 단지(`c07_addon_marble_urns_1x2`)와 금화·천칭 은행 현판(`c07_sign_bank_coins_1x1`)이 위엄을 갖춘 왕립 은행·금고관.",
        "cat": "town",
        "interior": ["waiting_room", "great_hall"],
        "tags": ["은행", "금고", "금고관", "환전소", "재무성", "조폐국", "백대리석", "bank", "treasury", "vault", "mint", "civic", "royal_marble", "town"],
        "width": 12,
        "height": 10,
        "stamps": st_09,
        "doorEvents": [{
            "x": 5, "y": 8, "w": 2, "h": 2,
            "cavity": "cavity_arch_2x2",
            "doorClosed": "door_arch_iron_f0",
            "doorStrip": "door_arch_iron_strip",
        }],
    })

    # -------------------------------------------------------------------------
    # 10. `c07_courier_post_office` — 우체국·전령 본부 (8x8 = 64 -> medium)
    # -------------------------------------------------------------------------
    st_10: list[dict[str, Any]] = [
        # Right Recessed 1F Dispatch & Parcel Annex (`x=5..7, y=2..6`, stamped first so taller 2F hall overlaps `x=5`!)
        {"part": "tc_roof_hip_mA", "x": 5, "y": 2},
        {"part": "tc_roof_hip_r", "x": 6, "y": 2},
        {"part": "tc2_wall_brick1f_mA", "x": 5, "y": 5},
        {"part": "tc2_wall_brick1f_mB", "x": 6, "y": 5},
        {"part": "tc2_wall_brick1f_r", "x": 7, "y": 5},
        {"part": "c07_addon_notice_board_2x1", "x": 6, "y": 5},
        # Left Forward 6w 2-Story Brick & Half-Timber Royal Post House (`x=0..5, y=0..7`)
        {"part": "tc_roof_hip_l", "x": 0, "y": 0},
        {"part": "tc_roof_hip_mB", "x": 2, "y": 0},
        {"part": "tc_roof_hip_mA", "x": 3, "y": 0},
        {"part": "tc_roof_hip_r", "x": 4, "y": 0},
        {"part": "dw_chimney_limestone_1x2", "x": 3, "y": 0},
        {"macro": "wall_span", "x": 0, "y": 3, "w": 6, "left": "tc_wall_timber2f_l", "mids": ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB"], "right": "tc_wall_timber2f_r"},
        {"part": "tc_win_twin_post_lit_2w", "x": 1, "y": 3},
        {"part": "tc_win_casement_lit_1w", "x": 4, "y": 3},
        {"macro": "band_span", "x": 0, "y": 5, "w": 6, "left": "tc_band_oak_l", "mids": ["tc_band_oak_m"], "right": "tc_band_oak_r"},
        {"macro": "wall_span", "x": 0, "y": 6, "w": 6, "left": "tc2_wall_brick1f_l", "mids": ["tc2_wall_brick1f_mA", "tc2_wall_brick1f_mB"], "right": "tc2_wall_brick1f_r"},
        {"part": "tc_win_shop_awning_2w", "x": 1, "y": 6},
        {"part": "c07_sign_post_horn_1x1", "x": 3, "y": 6},
        {"part": "cavity_single_1x2", "x": 4, "y": 6},
        {"part": "addon_lantern_lit", "x": 5, "y": 6},
    ]
    buildings.append({
        "id": "c07_courier_post_office",
        "name": "우체국·전령 본부",
        "enName": "Royal Courier & Post Office",
        "description": "황금 뿔피리 우편 현판(`c07_sign_post_horn_1x1`)과 1층 접수 차양창 옆으로 급보·소포 공고판 별채가 단차 결합된 반목조·적벽돌 왕립 우체국·전령 본부.",
        "cat": "town",
        "interior": ["waiting_room"],
        "tags": ["우체국", "전령", "파발", "우편소", "배달부", "통신소", "관청", "post_office", "courier", "mail", "dispatch", "civic", "town"],
        "width": 8,
        "height": 8,
        "stamps": st_10,
        "doorEvents": [{
            "x": 4, "y": 6, "w": 1, "h": 2,
            "cavity": "cavity_single_1x2",
            "doorClosed": "door_oak_single_f0",
            "doorStrip": "door_oak_single_strip",
        }],
    })

    return buildings


def main() -> None:
    saved_parts = author_all_c07_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])
    buildings = build_10_sacred_civic_buildings()

    expected_tiers = {
        "c07_cruciform_abbey": "xlarge",
        "c07_double_cross_cathedral": "xlarge",
        "c07_nested_gable_chapel": "medium",
        "c07_protruding_belltower_chapel": "large",
        "c07_courtyard_guild_hq": "xlarge",
        "c07_stepped_merchant_guild": "large",
        "c07_tshape_town_hall": "large",
        "c07_clocktower_council_hall": "xlarge",
        "c07_royal_marble_bank": "large",
        "c07_courier_post_office": "medium",
    }

    pack_doc = emit_pack_outputs(
        PACK_SLUG,
        PACK_TITLE,
        OUT_DIR,
        buildings,
        lib,
        featured_gif_index=0,
    )

    for b_entry in pack_doc["buildings"]:
        bid = b_entry["id"]
        assert b_entry["tier"] == expected_tiers[bid], (
            f"{bid}: tier={b_entry['tier']} != expected {expected_tiers[bid]}"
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
