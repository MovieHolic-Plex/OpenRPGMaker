#!/usr/bin/env python3
"""Category 32 (`cat32_underground_mine_crypt` — 광산·지하수로·묘지·유적 관문 10종) Builder.

Built strictly to the `building-gen-v2` 2-Layer Modular Architecture & Spatial Depth Laws (`SD1`–`SD5`):
- Part A: Authors 8 new mine, aqueduct/sewer, cemetery, gothic crypt, druid monolith & waterworks
  16px parts (`c32_*`) locked to the 91-color `beodeul-city.json` palette (`pv=0`, `av=0`, `#000000=0px`).
- Part B: Assembles 10 dramatically diverse flat-roof & stone-framed subterranean entrance structures
  (`cat: "town"`), each enforcing `±1` tile depth offsets (`SD1`), vertical AO step seams, unified
  roof/material cohesion (`SD2`), true 3/4 volume (`SD3`–`SD4`), realistic `24x32` hero-scaled doors,
  and zero opening overlaps (`SD5`).
"""
from __future__ import annotations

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

PACK_SLUG = "cat32_underground_mine_crypt"
PACK_TITLE = "광산·지하수로·묘지·유적 관문 10종"
OUT_DIR = BGEN_ROOT / "catalog100" / PACK_SLUG
PARTS_DIR = OUT_DIR / "parts"

# =============================================================================
# Locked 91-Color Beodeul City Palette Tokens (`beodeul-city.json`, zero #000000)
# =============================================================================
# Deep cavern / shaft / water shadows & blue-indigo ramp
CAV_VOID = pal_color("#071528")
BAS_DK0 = pal_color("#201e45")
BAS_DK1 = pal_color("#212d42")
RUNE_IND = pal_color("#524cb1")
RUNE_LAV = pal_color("#cbc6e5")

# Teal water & verdigris ramp
TEAL_DK = pal_color("#374243")
TEAL_LT = pal_color("#3fa2ae")

# Iron / Charcoal / Basalt / Limestone / Ashlar ramp
I0 = pal_color("#262729")
I1 = pal_color("#37383c")
I2 = pal_color("#4b4b52")
I3 = pal_color("#5a5b62")
I_TL = pal_color("#5b6667")
S_DK = pal_color("#777579")
S_SL = pal_color("#797a84")
S_WM = pal_color("#8d8c84")
S_MRT = pal_color("#929391")
S_MD = pal_color("#a8aaa7")
S_LT0 = pal_color("#c4c6c3")
S_LT1 = pal_color("#c5c7c4")
S_LIME = pal_color("#d9d2be")
S_CRM = pal_color("#dee0dd")
S_WHT = pal_color("#f7fdff")

# Warm Plaster / Sandstone accents
P_DK = pal_color("#867972")
P_MD = pal_color("#b1a094")
P_LT = pal_color("#e5d4c3")
FL_ROSE = pal_color("#e8d2d2")

# Moss / Fern / Turf green ramp
G0 = pal_color("#3f723e")
G1 = pal_color("#618c3b")
G2 = pal_color("#6e9943")
G3 = pal_color("#729c44")
G4 = pal_color("#7aa34b")
G5 = pal_color("#84ab52")
G6 = pal_color("#8bb14e")

# Seasoned Oak / Timber / Brass / Copper ramp
W0 = pal_color("#22150c")
W1 = pal_color("#312210")
W2 = pal_color("#452a17")
W3 = pal_color("#573921")
W4 = pal_color("#6f4725")
W5 = pal_color("#885a26")
W6 = pal_color("#ae6930")
W_BRZ = pal_color("#c87937")
W_HI = pal_color("#c69250")

# Gold Ore / Lantern Flame / Valve Crimson ramp
G_GOLD = pal_color("#fbc10d")
G_PALE = pal_color("#f0df97")
FLM0 = pal_color("#b85530")
FLM1 = pal_color("#c97a33")
R_DK = pal_color("#6b2c2b")
R_MD = pal_color("#8a3837")
R_BRT = pal_color("#a40100")

CAT32_COMMON_TAGS = [
    "버들항",
    "평지붕",
    "단차",
    "광산",
    "하수도",
    "묘지",
    "납골당",
    "유적",
    "성소",
    "beodeul",
    "flatroof",
    "flat-roof",
    "stepped-roof",
    "mine",
    "sewer",
    "crypt",
    "cemetery",
    "vault",
    "shrine",
]


class GridCanvas:
    """Deterministic 16px-grid RGBA pixel canvas with strict opaque/overlay guards."""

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
        assert bool((self.arr[:, :, 3] == 255).all()), "Opaque slab part must be 100% opaque"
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
# PART A — AUTHOR 8 NEW MINE / SEWER / CRYPT / SANCTUARY PARTS (`c32_*`)
# =============================================================================


def _make_mine_tunnel_frame_2x2() -> Image.Image:
    """`2x2` (`32x32`) Heavy notched oak minehead support timber portal framing dark ore shaft."""
    cv = GridCanvas(2, 2)

    # 1. Jagged rock-cut tunnel brow & shadow collar behind oak frame (`x=2..29, y=1..30`)
    cv.rect(4, 2, 27, 30, I1)
    cv.hline(5, 26, 1, I2)
    cv.vline(3, 5, 29, I2)
    cv.vline(28, 5, 29, I0)

    # 2. Deep pitch-dark subterranean shaft void (`x=8..23, y=7..31`)
    cv.rect(8, 7, 23, 31, CAV_VOID)
    cv.rect(9, 8, 22, 13, BAS_DK0)
    cv.rect(11, 10, 20, 29, CAV_VOID)

    # Receding inner timber support set inside tunnel for genuine 3D shaft depth (`x=10..21, y=11..26`)
    cv.hline(9, 22, 11, W2)
    cv.hline(9, 22, 12, W0)
    cv.vline(9, 11, 27, W2)
    cv.vline(10, 12, 27, W0)
    cv.vline(21, 12, 27, W0)
    cv.vline(22, 11, 27, W1)

    # 3. Heavy notched horizontal oak crown collar beam (`x=1..30, y=2..7`, keeping x=0,31 transparent)
    cv.hline(1, 30, 2, W1)
    cv.hline(1, 30, 3, W_HI)
    cv.hline(1, 30, 4, W6)
    cv.hline(1, 30, 5, W4)
    cv.hline(1, 30, 6, W2)
    cv.hline(2, 29, 7, W0)
    # Wood-grain checks & notched lap-joint shadows on collar beam
    for gx in (5, 12, 19, 25):
        cv.px(gx, 4, W5)
        cv.px(gx + 1, 5, W3)
    cv.rect(1, 3, 2, 6, W5)
    cv.rect(29, 3, 30, 6, W2)

    # 4. Left & Right squared oak support posts (`x=3..7` & `x=24..28`, `y=7..29`)
    for px0, is_left in ((3, True), (24, False)):
        cv.rect(px0, 7, px0 + 4, 29, W4)
        cv.vline(px0, 7, 29, W_HI if is_left else W5)
        cv.vline(px0 + 1, 7, 29, W6 if is_left else W4)
        cv.vline(px0 + 3, 7, 29, W2)
        cv.vline(px0 + 4, 7, 29, W0)
        for ky in (12, 20, 25):
            cv.px(px0 + 2, ky, W2)
        # Chiseled granite plinth blocks under timber posts (`y=29..31`)
        cv.rect(px0 - 1, 29, px0 + 5, 31, I2)
        cv.hline(px0 - 1, px0 + 4, 29, S_LT0)
        cv.hline(px0 - 1, px0 + 5, 31, I0)

    # 5. Diagonal oak knee-braces + bolted forged-iron corner straps (`y=7..12`)
    for step in range(5):
        # Left brace (`x=8..12, y=11..7`)
        cv.px(8 + step, 11 - step, W_HI if step < 2 else W6)
        cv.px(8 + step, 12 - step, W2)
        # Right brace (`x=23..19, y=11..7`)
        cv.px(23 - step, 11 - step, W5)
        cv.px(23 - step, 12 - step, W1)

    # Forged-iron L-brackets & bright steel rivets at upper post joints
    cv.rect(3, 7, 8, 8, I1)
    cv.rect(23, 7, 28, 8, I1)
    cv.vline(4, 7, 10, I1)
    cv.vline(27, 7, 10, I1)
    for rx, ry in ((4, 7), (7, 7), (4, 9), (24, 7), (27, 7), (27, 9)):
        cv.px(rx, ry, S_CRM)

    # 6. Hanging warm brass miner's lantern in shaft arch (`x=15..16, y=8..14`)
    cv.vline(15, 8, 9, I3)
    cv.hline(14, 17, 10, W_HI)
    cv.rect(14, 11, 17, 13, FLM1)
    cv.rect(15, 11, 16, 12, G_PALE)
    cv.px(15, 13, G_GOLD)
    cv.hline(14, 17, 14, W2)
    # Warm lantern glow flecks on inner shaft posts
    cv.px(8, 12, W6)
    cv.px(23, 12, W5)

    # 7. Narrow-gauge iron ore-cart rails & sleepers emerging from shaft (`x=9..22, y=25..31`)
    for sy in (26, 29):
        cv.hline(9, 22, sy, W3)
        cv.hline(10, 21, sy + 1, W0)
    for rx in (11, 19):
        cv.vline(rx, 24, 31, S_LT1)
        cv.vline(rx + 1, 24, 31, I2)

    return cv.to_overlay_image()


def _make_addon_ore_cart_2x1() -> Image.Image:
    """`2x1` (`32x16`) Iron rail mining ore cart brimming with crushed stone & gleaming gold ore."""
    cv = GridCanvas(2, 1)

    # 1. Narrow-gauge timber sleepers & twin steel rails (`x=2..29, y=13..15`, x=0,31 transparent)
    cv.hline(3, 28, 15, I0)
    for sx in (4, 9, 14, 19, 24, 27):
        cv.rect(sx, 14, sx + 1, 15, W3)
    cv.hline(2, 29, 13, S_LT0)
    cv.hline(2, 29, 14, I2)

    # 2. Heaped rock chunks & gleaming gold ore nuggets inside tub (`x=8..23, y=1..5`)
    for y in range(2, 6):
        inset = 2 if y == 2 else (1 if y == 3 else 0)
        for x in range(8 + inset, 24 - inset):
            cv.px(x, y, I2 if (x + y) % 2 == 0 else S_DK)
    # Bright gold ore veins & sparkling nuggets
    gold_clusters = [
        (10, 3, G_GOLD), (11, 3, G_PALE), (11, 4, W_HI),
        (14, 2, G_PALE), (15, 2, G_GOLD), (15, 3, FLM1), (16, 3, G_GOLD),
        (19, 3, G_GOLD), (20, 3, G_PALE), (18, 4, W_HI),
        (12, 5, G_GOLD), (17, 5, G_PALE), (21, 4, G_GOLD),
    ]
    for gx, gy, gc in gold_clusters:
        cv.px(gx, gy, gc)
    # Crisp stone highlights on rock chunks
    for rx, ry in ((9, 4), (13, 3), (17, 2), (22, 4)):
        cv.px(rx, ry, S_LT0)

    # 3. 3/4 Riveted Forged-Iron Ore Cart Tub (`x=6..25, y=5..11`)
    # Rolled steel top lip (`y=5..6`)
    cv.hline(6, 25, 5, S_LT1)
    cv.hline(6, 25, 6, I0)
    # Sunlit front steel panel (`x=7..21, y=7..11`) + shaded east side panel (`x=22..24, y=7..11`)
    cv.rect(7, 7, 21, 11, I2)
    cv.rect(8, 7, 20, 9, I3)
    cv.rect(22, 7, 24, 11, I1)
    cv.vline(7, 7, 11, S_MD)
    cv.vline(14, 7, 11, I1)  # central vertical steel rib
    cv.vline(15, 7, 11, S_DK)
    cv.vline(21, 7, 11, S_DK)
    cv.vline(25, 6, 10, I0)
    cv.hline(7, 24, 11, I0)
    # Steel rivets along cart panels
    for rx in (8, 12, 17, 20):
        cv.px(rx, 8, S_CRM)
        cv.px(rx, 10, S_MD)
    # Side dump-handle bracket on right (`x=25..26, y=7..8`)
    cv.px(26, 7, S_LT0)
    cv.px(26, 8, I1)

    # 4. Twin Flanged Cast-Iron Rail Wheels (`x=9..12` & `x=18..21`, `y=11..14`)
    for wx in (9, 18):
        cv.rect(wx, 11, wx + 3, 14, I0)
        cv.rect(wx + 1, 12, wx + 2, 13, S_MD)
        cv.px(wx + 1, 12, S_CRM)
        cv.px(wx, 12, I3)
        cv.px(wx + 3, 12, I2)

    # 5. Miner's Steel Pickaxe leaning at left (`x=2..6, y=6..13`)
    for step in range(6):
        cv.px(3 + (step // 2), 8 + step, W_HI if step < 3 else W5)
    # Curved steel pick head (`x=1..6, y=6..8`)
    cv.hline(2, 6, 6, S_CRM)
    cv.px(1, 7, S_LT1)
    cv.px(6, 7, S_MD)
    cv.px(2, 7, I1)

    return cv.to_overlay_image()


def _make_sewer_grate_arch_2x2() -> Image.Image:
    """`2x2` (`32x32`) Mossy stone aqueduct/sewer arched iron sluice grate with dark water."""
    cv = GridCanvas(2, 2)

    # 1. Outer radial-voussoir carved stone arch surround (`x=2..29, y=2..28`)
    for y in range(2, 29):
        for x in range(2, 30):
            if y < 13:
                dx = (x - 15.5) / 13.5
                dy = (y - 13.0) / 11.0
                if dx * dx + dy * dy > 1.04:
                    continue
            cv.px(x, y, S_MD if x < 24 else S_DK)

    # Crisp arch outer shadow & sunlit beveled stone voussoirs
    for x in range(3, 29):
        for y in range(2, 14):
            dx = (x - 15.5) / 13.0
            dy = (y - 13.0) / 10.5
            d2 = dx * dx + dy * dy
            if 0.84 <= d2 <= 1.06:
                cv.px(x, y, S_CRM if y <= 8 and x <= 20 else I2)
    cv.vline(2, 12, 28, S_LT1)
    cv.vline(29, 12, 28, I1)
    # Mortar radial joints on piers (`y=16, 21, 25`)
    for my in (16, 21, 25):
        cv.hline(2, 6, my, I3)
        cv.hline(25, 29, my, I2)
        cv.hline(3, 6, my + 1, S_CRM)

    # Prominent carved trapezoidal keystone at arch crown (`x=14..17, y=1..6`)
    cv.rect(14, 1, 17, 6, S_LT1)
    cv.hline(14, 17, 1, S_WHT)
    cv.vline(14, 1, 6, S_CRM)
    cv.vline(17, 1, 6, I2)
    cv.hline(14, 17, 6, I1)

    # 2. Deep vaulted subterranean sewer channel (`x=7..24, y=7..25`)
    for y in range(7, 26):
        for x in range(7, 25):
            if y < 14:
                dx = (x - 15.5) / 8.8
                dy = (y - 14.0) / 7.2
                if dx * dx + dy * dy > 1.0:
                    continue
            cv.px(x, y, CAV_VOID if y < 21 else BAS_DK1)

    # 3. Heavy wrought-iron vertical sluice portcullis grate (`x=7..24, y=7..24`)
    cv.hline(8, 23, 12, I1)
    cv.hline(8, 23, 13, S_MD)
    cv.hline(7, 24, 19, I1)
    cv.hline(7, 24, 20, S_DK)
    for bx in (9, 12, 15, 18, 21):
        top_y = 8 if bx in (12, 15, 18) else 10
        cv.vline(bx, top_y, 24, S_LT0 if bx <= 15 else S_MD)
        cv.vline(bx + 1, top_y, 24, I0)
        cv.px(bx, 13, S_CRM)
        cv.px(bx, 20, S_LT0)

    # 4. Carved stone spillway sill & dark teal flowing water (`x=3..28, y=25..31`)
    cv.rect(3, 25, 28, 27, I2)
    cv.hline(3, 28, 25, S_LT0)
    # Dark subterranean water stream spilling through center (`x=7..24, y=25..31`)
    cv.rect(7, 25, 24, 31, TEAL_DK)
    cv.rect(9, 26, 22, 30, BAS_DK1)
    # Crisp water foam & teal ripples
    for wx, wy, wc in [
        (9, 25, S_CRM), (10, 25, TEAL_LT), (14, 25, S_WHT), (15, 25, TEAL_LT),
        (19, 25, S_CRM), (20, 25, TEAL_LT),
        (11, 27, TEAL_LT), (12, 27, S_CRM), (17, 28, TEAL_LT), (18, 28, TEAL_LT),
        (10, 30, TEAL_LT), (15, 29, S_CRM), (21, 30, TEAL_LT),
    ]:
        cv.px(wx, wy, wc)
    # Stone channel curbs flanking spillway (`x=5..6` & `x=25..26`, `y=27..31`)
    cv.rect(5, 27, 6, 31, S_MD)
    cv.rect(25, 27, 26, 31, I2)

    # 5. Damp emerald sewer moss clinging to stone arch (`G0..G4`)
    moss = [
        (4, 11, G2), (5, 11, G4), (4, 12, G1), (5, 13, G0),
        (3, 18, G1), (4, 18, G3), (3, 19, G0),
        (26, 10, G2), (27, 11, G3), (27, 12, G1), (28, 12, G0),
        (25, 23, G1), (26, 24, G2), (6, 24, G2), (5, 25, G1),
    ]
    for mx, my, mc in moss:
        cv.px(mx, my, mc)

    return cv.to_overlay_image()


def _make_addon_gravestones_2x1() -> Image.Image:
    """`2x1` (`32x16`) Weathered carved limestone cemetery headstones & wrought-iron fence."""
    cv = GridCanvas(2, 1)

    # Ground contact shadow (`x=2..29, y=15`)
    cv.hline(2, 29, 15, I0)

    # 1. Rear black wrought-iron cemetery spiky rail fence (`x=1..30, y=4..14`)
    cv.hline(1, 30, 7, I1)
    cv.hline(1, 30, 13, I0)
    for fx in range(2, 30, 3):
        cv.vline(fx, 5, 14, I1 if fx < 16 else I0)
        cv.px(fx, 4, S_MD)  # iron spearhead tip

    # 2. Left Taller Carved Round-Arch Limestone Headstone (`x=4..13, y=1..14`, 3/4 bevel)
    cv.hline(6, 10, 1, S_WHT)
    cv.hline(5, 11, 2, S_CRM)
    cv.rect(4, 3, 11, 14, S_LIME)
    cv.vline(4, 3, 14, S_WHT)
    # 2px shaded 3/4 east stone thickness (`x=12..13`)
    cv.vline(11, 2, 14, S_MD)
    cv.vline(12, 3, 14, I2)
    cv.hline(4, 12, 14, I1)
    # Carved recessed cross emblem on front face (`x=7..8, y=4..10`)
    cv.vline(7, 4, 10, I3)
    cv.hline(6, 9, 6, I3)
    cv.vline(8, 4, 10, S_WHT)

    # 3. Right Stepped/Chipped Ancient Tablet Headstone (`x=18..26, y=3..14`)
    cv.hline(19, 23, 3, S_CRM)
    cv.rect(18, 4, 24, 14, S_LT0)
    cv.px(24, 4, I0)  # weathered chipped corner notch!
    cv.vline(18, 4, 14, S_CRM)
    cv.vline(25, 5, 14, I2)
    cv.vline(26, 6, 14, I0)
    cv.hline(18, 25, 14, I1)
    # Weathered carved epitaph lines (`y=7, 9, 11`)
    cv.hline(20, 23, 7, I4 := S_DK)
    cv.hline(20, 22, 9, I4)
    cv.hline(20, 23, 11, I4)

    # 4. Creeping Cemetery Moss & Tiny Pale Memorial Blossoms (`y=12..15`)
    for mx, my, mc in [
        (4, 13, G1), (5, 13, G3), (6, 14, G0),
        (14, 13, G2), (15, 14, G4), (16, 14, G1),
        (18, 12, G2), (19, 13, G4), (20, 14, G1),
        (27, 13, G1), (28, 14, G3),
    ]:
        cv.px(mx, my, mc)
    cv.px(8, 13, FL_ROSE)
    cv.px(9, 13, S_WHT)
    cv.px(22, 13, S_WHT)

    return cv.to_overlay_image()


def _make_roof_gargoyle_crest_2x1() -> Image.Image:
    """`2x1` (`32x16`) Gothic carved stone crypt pediment finial & twin crouched gargoyles.

    Aligns seamlessly with `rd_parapet_south_m_1x1` (`y=8..15` stone parapet band) at both ends
    while keeping `y=0` sky pixels transparent (`to_overlay_image()` compliant).
    """
    cv = GridCanvas(2, 1)

    # Full-width parapet coping band (`x=0..31, y=8..15`) matching `rd_parapet_south_m_1x1`
    for x in range(0, 32):
        cv.px(x, 8, P_DK)
        cv.px(x, 9, S_WHT if x % 4 != 0 else S_MD)
        cv.px(x, 10, S_LT0 if x % 4 != 0 else S_MRT)
        cv.px(x, 11, S_MD)
        cv.px(x, 12, S_SL)
        cv.px(x, 13, S_DK)
        cv.px(x, 14, P_DK)
        cv.px(x, 15, W2)

    # 1. Central Pointed Gothic Pediment & Finial Cross (`x=9..22, y=1..14`)
    cv.vline(15, 1, 4, S_WHT)
    cv.vline(16, 1, 4, I1)
    cv.hline(14, 17, 2, S_CRM)
    cv.px(13, 2, I0)
    cv.px(18, 2, I0)
    # Stepped gothic gablet slopes (`y=4..12`) with crisp dark outer border
    for dy in range(9):
        y = 4 + dy
        half = 2 + (dy * 5) // 8
        xl, xr = 15 - half, 16 + half
        cv.hline(xl, xr, y, S_LT0)
        cv.px(xl - 1, y, I0)
        cv.px(xl, y, S_WHT)
        cv.px(xl + 1, y, S_CRM)
        cv.px(xr - 1, y, I3)
        cv.px(xr, y, I0)

    # Dark recessed gothic trefoil/skull-rosette tympanum (`x=13..18, y=7..13`)
    cv.rect(13, 8, 18, 13, BAS_DK0)
    cv.hline(14, 17, 7, BAS_DK0)
    cv.hline(13, 18, 13, I0)
    # Pale carved stone bone-rosette boss in center (`x=15..16, y=9..11`)
    cv.rect(15, 9, 16, 10, S_WHT)
    cv.px(14, 10, S_CRM)
    cv.px(17, 10, S_MD)
    cv.px(15, 11, S_LT0)
    cv.px(16, 11, I2)

    # 2. Twin Crouched 3/4 Carved Stone Gargoyles (`x=2..8` left & `x=23..29` right, `y=4..13`)
    # Left gargoyle (swept bat-wing + horned head + 1px dark silhouette)
    cv.rect(2, 5, 8, 12, I0)
    cv.rect(3, 7, 7, 11, S_MD)
    cv.hline(2, 4, 4, S_WHT)
    cv.hline(2, 5, 5, S_LT1)
    cv.hline(3, 6, 6, I3)
    cv.rect(5, 6, 8, 9, S_CRM)
    cv.px(5, 5, S_WHT)
    cv.px(8, 5, S_LT0)
    cv.px(6, 7, I0)
    cv.px(8, 7, I0)
    cv.hline(4, 7, 12, I1)

    # Right gargoyle (mirror-posed with shaded east flank)
    cv.rect(23, 5, 29, 12, I0)
    cv.rect(24, 7, 28, 11, S_DK)
    cv.hline(27, 29, 4, S_CRM)
    cv.hline(26, 29, 5, S_LT0)
    cv.hline(25, 28, 6, I2)
    cv.rect(23, 6, 26, 9, S_LT1)
    cv.px(23, 5, S_WHT)
    cv.px(26, 5, S_MD)
    cv.px(24, 7, I0)
    cv.px(26, 7, I0)
    cv.hline(24, 27, 12, I0)

    return cv.to_overlay_image()


def _make_addon_standing_stones_2x2() -> Image.Image:
    """`2x2` (`32x32`) Moss-covered carved runic monolith trilithon arch / druid stones."""
    cv = GridCanvas(2, 2)

    # Ground contact shadow & mossy turf base (`x=2..29, y=28..31`)
    cv.hline(2, 29, 30, I0)
    cv.hline(3, 11, 31, G0)
    cv.hline(20, 28, 31, G0)

    # 1. Left & Right Ancient Megalithic Standing Stone Pillars (`x=3..10` & `x=21..28`, `y=8..29`)
    # Crisp 1px dark silhouette border (`I0`) so pillars read clearly against both light & dark walls!
    for px0 in (3, 21):
        cv.rect(px0 - 1, 8, px0 + 8, 29, I0)
        for y in range(8, 30):
            jag_l = 1 if y in (9, 10, 22) else 0
            jag_r = 1 if y in (13, 14, 26) else 0
            xl = px0 + jag_l
            xr = px0 + 7 - jag_r
            for x in range(xl, xr + 1):
                if x == xl:
                    col = S_WHT if y < 18 else S_CRM
                elif x <= px0 + 4:
                    col = S_LT0 if (x + y) % 3 != 0 else S_MD
                elif x < xr:
                    col = I3
                else:
                    col = I1
                cv.px(x, y, col)
        cv.hline(px0 + 1, px0 + 5, 18, I1)

    # Clear open inner archway shadow edge (`x=11..20` stays transparent below y=10!)
    # 2. Massive Overhanging Megalithic Lintel Capstone (`x=1..30, y=1..9`)
    cv.rect(1, 2, 30, 9, I0)
    for y in range(2, 9):
        xl = 3 if y == 2 else 2
        xr = 28 if y == 2 else 29
        for x in range(xl, xr + 1):
            if y == 2:
                col = S_WHT if x < 22 else S_LT1
            elif y <= 4:
                col = S_CRM if x < 24 else S_LT0
            elif y <= 6:
                col = S_LT0 if x < 25 else S_MD
            elif y == 7:
                col = S_DK
            else:
                col = I1
            cv.px(x, y, col)

    # 3. Glowing Etched Druidic Runes on Pillars & Lintel (`BAS_DK0` channel + `TEAL_LT`/`S_WHT` glow!)
    for px0 in (3, 21):
        cv.rect(px0 + 2, 11, px0 + 4, 25, BAS_DK0)
        for ry in (12, 13, 15, 16, 17, 20, 21, 23, 24):
            cv.px(px0 + 3, ry, S_WHT if ry in (13, 16, 21) else TEAL_LT)
        cv.px(px0 + 2, 15, TEAL_LT)
        cv.px(px0 + 4, 20, TEAL_LT)

    # Capstone center sun-rune (`x=13..18, y=4..7`)
    cv.rect(13, 4, 18, 7, BAS_DK0)
    cv.rect(15, 5, 16, 6, S_WHT)
    cv.px(14, 5, TEAL_LT)
    cv.px(17, 5, TEAL_LT)
    cv.px(14, 6, RUNE_LAV)
    cv.px(17, 6, RUNE_LAV)

    # 4. Lush Forest Moss Mantle & Trailing Vines (`G0..G6`) + Wildflowers at Base
    for x in range(3, 27):
        if x % 4 != 3:
            cv.px(x, 2, G5 if x % 2 == 0 else G3)
            cv.px(x, 3, G2 if x % 3 != 0 else G4)
        if x in (5, 6, 10, 11, 20, 21, 25):
            cv.px(x, 4, G1)
    for vy, vc in ((10, G1), (11, G3), (12, G2), (13, G4)):
        cv.px(12, vy, vc)
    for vy, vc in ((10, G0), (11, G2), (12, G3)):
        cv.px(19, vy, vc)
    for mx, my, mc in [
        (3, 28, G2), (4, 27, G4), (5, 28, G3), (6, 29, G1), (9, 28, G2),
        (21, 28, G3), (22, 27, G5), (23, 28, G2), (26, 28, G4), (27, 29, G1),
        (5, 27, G_GOLD), (22, 28, G_PALE),
    ]:
        cv.px(mx, my, mc)

    return cv.to_overlay_image()


def _make_roof_water_wheel_pump_2x2() -> Image.Image:
    """`2x2` (`32x32`) Flat-roof waterworks stone cistern, brass pipe manifold & iron pump wheel."""
    cv = GridCanvas(2, 2)

    # Contact shadow across rooftop deck (`x=2..29, y=28..29`, outer edges transparent!)
    cv.hline(3, 29, 29, I0)

    # 1. Left 3/4 Dressed-Stone Holding Cistern Basin (`x=2..18, y=7..28`)
    # Outer stone rim (`x=2..18, y=7..15`)
    cv.rect(2, 7, 18, 28, S_MD)
    cv.hline(2, 17, 7, S_WHT)
    cv.vline(2, 7, 28, S_CRM)
    # Shaded east side wall of cistern (`x=16..18, y=8..28`)
    cv.rect(16, 8, 18, 28, I2)
    cv.vline(18, 8, 28, I0)
    cv.hline(2, 18, 28, I0)
    # Sunlit front ashlar stone courses (`x=3..15, y=16..27`)
    cv.rect(3, 16, 15, 27, S_LT0)
    cv.hline(2, 16, 15, S_WHT)
    cv.hline(3, 15, 21, I3)
    cv.vline(9, 16, 21, I3)
    cv.vline(6, 22, 27, I3)
    cv.vline(12, 22, 27, I3)

    # Clear deep teal-blue water filling top of stone cistern (`x=4..15, y=9..14`)
    cv.rect(4, 9, 15, 14, TEAL_DK)
    cv.rect(5, 10, 14, 13, BAS_DK1)
    cv.hline(4, 15, 8, I2)  # inner north basin shadow lip
    # Sparkling water surface ripples
    cv.hline(6, 10, 10, TEAL_LT)
    cv.px(7, 10, S_WHT)
    cv.hline(9, 13, 12, TEAL_LT)
    cv.px(11, 12, S_CRM)

    # 2. Pressurized Brass/Copper Standpipe & Gooseneck Manifold (`x=14..26, y=3..27`)
    # Brass arch pipe rising out of cistern (`x=13..23, y=3..9`)
    cv.rect(13, 5, 15, 10, W_HI)
    cv.vline(13, 5, 10, G_PALE)
    cv.hline(14, 22, 3, G_PALE)
    cv.hline(13, 23, 4, G_GOLD)
    cv.hline(14, 22, 5, W6)
    cv.hline(15, 21, 6, W2)
    # Vertical brass pressure cylinder (`x=21..24, y=5..27`)
    cv.rect(21, 5, 24, 27, W6)
    cv.vline(21, 5, 27, G_PALE)
    cv.vline(22, 5, 27, G_GOLD)
    cv.vline(24, 5, 27, W2)
    # Bolted brass flange rings (`y=9, 15, 23`)
    for fy in (9, 15, 23):
        cv.hline(20, 25, fy, W_HI)
        cv.hline(20, 25, fy + 1, W1)
    # Horizontal brass feed pipe into cistern wall (`x=16..21, y=20..22`)
    cv.hline(16, 21, 20, G_GOLD)
    cv.hline(16, 21, 21, W4)

    # 3. Spoked Cast-Iron & Crimson Pump Flywheel / Sluice Wheel (`x=19..29, y=13..25`)
    for y in range(13, 26):
        for x in range(19, 30):
            dx = (x - 24.0) / 5.0
            dy = (y - 19.0) / 6.0
            d2 = dx * dx + dy * dy
            if 0.65 <= d2 <= 1.08:
                cv.px(x, y, R_BRT if (x + y) % 2 == 0 and y < 22 else (R_MD if y < 23 else I0))
            elif d2 < 0.65 and (x == 24 or y == 19 or abs(x - 24) == abs(y - 19)):
                cv.px(x, y, S_MD if x <= 24 else I1)
    # Central brass flywheel hub (`x=23..25, y=18..20`)
    cv.rect(23, 18, 25, 20, G_GOLD)
    cv.px(23, 18, S_WHT)
    # Iron mounting A-frame foot (`x=23..27, y=25..28`)
    cv.vline(23, 25, 28, I1)
    cv.vline(27, 25, 28, I0)

    return cv.to_overlay_image()


def _make_slab_mossy_basalt_a() -> Image.Image:
    """`1x1` (`16x16`) Damp subterranean dark basalt flat-roof slab with emerald moss joints."""
    cv = GridCanvas(1, 1)
    cv.rect(0, 0, 15, 7, I2)
    cv.rect(0, 8, 15, 15, I1)
    cv.rect(1, 1, 9, 6, I3)
    cv.rect(11, 1, 15, 6, I2)
    cv.rect(0, 9, 4, 14, I2)
    cv.rect(6, 9, 14, 14, I3)
    cv.hline(0, 15, 0, S_SL)
    cv.hline(0, 15, 7, BAS_DK0)
    cv.hline(0, 15, 8, S_DK)
    cv.hline(0, 15, 15, BAS_DK0)
    cv.vline(10, 0, 7, BAS_DK0)
    cv.vline(11, 1, 6, S_DK)
    cv.vline(5, 8, 15, BAS_DK0)
    cv.vline(6, 9, 14, S_SL)
    # Damp emerald moss creeping along basalt mortar seams
    for mx, my, mc in [
        (9, 6, G1), (10, 6, G3), (10, 7, G0), (11, 7, G2),
        (4, 8, G2), (5, 8, G4), (5, 9, G1),
        (2, 14, G1), (3, 14, G2), (13, 4, I_TL),
    ]:
        cv.px(mx, my, mc)
    return cv.to_opaque_image()


def author_c32_parts() -> list[Path]:
    """Author and strictly verify all 8 `c32_*` modular parts (`pv=0, av=0, #000000=0px`)."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    return [
        save_verified_part(_make_mine_tunnel_frame_2x2(), PARTS_DIR / "c32_mine_tunnel_frame_2x2.png"),
        save_verified_part(_make_addon_ore_cart_2x1(), PARTS_DIR / "c32_addon_ore_cart_2x1.png"),
        save_verified_part(_make_sewer_grate_arch_2x2(), PARTS_DIR / "c32_sewer_grate_arch_2x2.png"),
        save_verified_part(_make_addon_gravestones_2x1(), PARTS_DIR / "c32_addon_gravestones_2x1.png"),
        save_verified_part(_make_roof_gargoyle_crest_2x1(), PARTS_DIR / "c32_roof_gargoyle_crest_2x1.png"),
        save_verified_part(_make_addon_standing_stones_2x2(), PARTS_DIR / "c32_addon_standing_stones_2x2.png"),
        save_verified_part(_make_roof_water_wheel_pump_2x2(), PARTS_DIR / "c32_roof_water_wheel_pump_2x2.png"),
        save_verified_part(_make_slab_mossy_basalt_a(), PARTS_DIR / "c32_slab_mossy_basalt_a.png", check_dark0=True),
    ]


# =============================================================================
# PART B — ASSEMBLE 10 DIVERSE MINE, WATERWORKS, CRYPT & SHRINE STRUCTURES
# =============================================================================


def _flat_parapet_deck(
    x0: int,
    y_north: int,
    w: int,
    deck_rows: int,
    slab_variants: list[str],
    *,
    west_parapet: bool = True,
    east_parapet: bool = True,
    south_parapet: bool = True,
    skip_south_cols: set[int] | None = None,
) -> list[dict[str, Any]]:
    """Stamp a clean `026`-lineage stone-parapet flat-roof volume (`x0 .. x0+w-1`, `y_north .. y_north+deck_rows`)."""
    stamps: list[dict[str, Any]] = []
    x1 = x0 + w - 1
    y_south = y_north + deck_rows
    skip_s = skip_south_cols or set()

    stamps.append({"part": "rd_parapet_north_nw_1x1" if west_parapet else "rd_parapet_north_m_1x1", "x": x0, "y": y_north})
    for cx in range(x0 + 1, x1):
        stamps.append({"part": "rd_parapet_north_m_1x1", "x": cx, "y": y_north})
    stamps.append({"part": "rd_parapet_north_ne_1x1" if east_parapet else "rd_parapet_north_m_1x1", "x": x1, "y": y_north})

    n_var = len(slab_variants)
    for cy in range(y_north + 1, y_south + 1):
        for cx in range(x0, x1 + 1):
            stamps.append({"part": slab_variants[(cx + cy) % n_var], "x": cx, "y": cy})

    for cy in range(y_north + 1, y_south):
        if west_parapet:
            stamps.append({"part": "rd_parapet_west_1x1", "x": x0, "y": cy})
        if east_parapet:
            stamps.append({"part": "rd_parapet_east_1x1", "x": x1, "y": cy})

    if south_parapet:
        for cx in range(x0, x1 + 1):
            if cx in skip_s:
                continue
            if cx == x0 and west_parapet:
                sp = "rd_parapet_south_sw_1x1"
            elif cx == x1 and east_parapet:
                sp = "rd_parapet_south_se_1x1"
            else:
                sp = "rd_parapet_south_m_1x1"
            stamps.append({"part": sp, "x": cx, "y": y_south})

    return stamps


def _terracotta_parapet_deck(
    x0: int,
    y_north: int,
    w: int,
    deck_rows: int,
    slab_variants: list[str],
    *,
    west_parapet: bool = True,
    east_parapet: bool = True,
) -> list[dict[str, Any]]:
    """Warm sandstone/terracotta-coped flat roof deck for wayside shrines."""
    stamps: list[dict[str, Any]] = []
    x1 = x0 + w - 1
    y_south = y_north + deck_rows
    for cx in range(x0, x1 + 1):
        stamps.append({"part": "c13_parapet_terracotta_n", "x": cx, "y": y_north})
    n_var = len(slab_variants)
    for cy in range(y_north + 1, y_south + 1):
        for cx in range(x0, x1 + 1):
            stamps.append({"part": slab_variants[(cx + cy) % n_var], "x": cx, "y": cy})
    for cy in range(y_north + 1, y_south):
        if west_parapet:
            stamps.append({"part": "rd_parapet_west_1x1", "x": x0, "y": cy})
        if east_parapet:
            stamps.append({"part": "rd_parapet_east_1x1", "x": x1, "y": cy})
    for cx in range(x0, x1 + 1):
        stamps.append({"part": "c13_parapet_terracotta_s", "x": cx, "y": y_south})
    return stamps


def _log_eave_span(x0: int, y: int, w: int) -> list[dict[str, Any]]:
    return [{"part": "c22_turf_eave_log_m", "x": cx, "y": y} for cx in range(x0, x0 + w)]


def _slate_eave_span(x0: int, y: int, w: int, *, right_cap: bool = True) -> list[dict[str, Any]]:
    end_mid = x0 + w - 1 if right_cap else x0 + w
    out = [
        {"part": "c11_slate_eave_mA" if (cx - x0) % 2 == 0 else "c11_slate_eave_mB", "x": cx, "y": y}
        for cx in range(x0, end_mid)
    ]
    if right_cap:
        out.append({"part": "c11_slate_eave_r", "x": x0 + w - 1, "y": y})
    return out


def build_10_mine_sewer_crypt_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    timber_slabs = ["c12_roof_timber_flat_a", "c12_roof_timber_flat_b"]
    stone_slabs = ["c11_slab_stone_a", "c11_slab_stone_b"]
    slate_slabs = ["c11_slab_slate_a", "c11_slab_slate_b"]
    moss_stone_slabs = ["c13_slab_moss_a", "c13_slab_moss_b"]
    granite_slabs = ["c21_slab_fort_stone_a", "c21_slab_fort_stone_b"]
    mossy_basalt_slabs = ["c21_slab_basalt_flat_a", "c32_slab_mossy_basalt_a", "c21_slab_basalt_flat_b"]
    turf_slabs = ["c22_slab_turf_green_a", "c22_slab_turf_green_b"]
    ruin_slabs = ["c22_slab_cracked_ruin_a", "c22_slab_cracked_ruin_b"]
    sandstone_slabs = ["c13_slab_plaster_a", "c13_slab_plaster_b"]

    # =========================================================================
    # 1. `c32_timber_minehead_shed` — 광산 갱도 입구·광차 작업장 (11x8, large, featured GIF)
    #    Forward Left 6w Timber Flat-Deck Mine Office & Hoist Shed (`x=0..5`, baseline `y=7`)
    #    + Recessed Right 5w Granite Rock-Cut Minehead Portal Wing (`x=6..10`, baseline `y=6`, 1 tile north!)
    #    featuring `c32_mine_tunnel_frame_2x2`, `c32_addon_ore_cart_2x1` & rooftop hoist!
    # =========================================================================
    b1_stamps: list[dict[str, Any]] = [
        # Recessed Right 5w Higher Rugged Granite Rock-Cut Minehead Wing (`x=6..10, y=0..6`, baseline `y=6`)
        *_flat_parapet_deck(6, 0, 5, 3, granite_slabs, west_parapet=True, east_parapet=True),
        *_slate_eave_span(6, 4, 5, right_cap=True),
        {
            "macro": "wall_span",
            "x": 5, "y": 5, "w": 6,
            "left": "cf_wall_granite_mA",
            "mids": ["cf_wall_granite_mB", "cf_wall_granite_mA"],
            "right": "cf_wall_granite_pr",
        },
        {"part": "lf_ao_wing_seam_1x3", "x": 6, "y": 2},
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 5},
        {"part": "c32_mine_tunnel_frame_2x2", "x": 7, "y": 5},
        {"part": "addon_lantern_lit", "x": 9, "y": 5},
        # South narrow-gauge track apron & gold-ore cart + pit-prop timbers (`x=6..10, y=7`)
        {"part": "c21_slab_fort_stone_a", "x": 6, "y": 7},
        {"part": "c21_slab_fort_stone_b", "x": 7, "y": 7},
        {"part": "c21_slab_fort_stone_a", "x": 8, "y": 7},
        {"part": "c32_addon_ore_cart_2x1", "x": 7, "y": 7},
        {"part": "c04_addon_lumber_logs_2x1", "x": 9, "y": 7},

        # Forward Left 6w Timber Flat-Deck Mine Office & Hoist Shed (`x=0..5, y=1..7`, baseline `y=7`)
        *_flat_parapet_deck(0, 1, 6, 3, timber_slabs),
        {"part": "c11_roof_hatch_1x1", "x": 1, "y": 2},
        {"part": "c12_roof_cargo_hoist_2x2", "x": 3, "y": 1},
        *_log_eave_span(0, 5, 6),
        {
            "macro": "wall_span",
            "x": 0, "y": 6, "w": 6,
            "left": "wt_wall_cobble1f_l",
            "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
            "right": "wt_wall_cobble1f_r",
        },
        {"part": "wt_win_timber_lit_2w", "x": 0, "y": 6},
        {"part": "addon_lantern_lit", "x": 2, "y": 6},
        {"part": "cavity_double_2x2", "x": 3, "y": 6},
    ]
    buildings.append({
        "id": "c32_timber_minehead_shed",
        "name": "광산 갱도 입구·광차 작업장",
        "enName": "Timber-Braced Minehead & Ore-Cart Shed",
        "description": "인양 도르래를 얹은 참나무 평지붕 광산 작업동 옆으로 한 칸 뒤로 물러선 암반 갱도 입구에 굵은 버팀목 갱문과 황금 광석을 가득 실은 철제 광차가 이어진 광산 기지.",
        "cat": "town",
        "interior": ["cellar", "workshop"],
        "tags": [
            *CAT32_COMMON_TAGS,
            "갱도", "광산입구", "광차", "채굴장", "금광", "던전입구", "공방",
            "minehead", "mine-entrance", "ore-cart", "mining-shed", "dungeon-entrance",
        ],
        "width": 11,
        "height": 8,
        "stamps": b1_stamps,
        "doorEvents": [
            {
                "x": 3, "y": 6, "w": 2, "h": 2,
                "cavity": "cavity_double_2x2",
                "doorClosed": "door_tavern_double_f0",
                "doorStrip": "door_tavern_double_strip",
            },
        ],
    })

    # =========================================================================
    # 2. `c32_aqueduct_pump_house` — 상수도·수로 펌프장 (11x9, large)
    #    Reverse-L Stepped Civic Waterworks:
    #    Recessed Left 5w Mossy Stone Aqueduct Sluice Wing (`x=0..4`, baseline `y=7`, 1 tile north!)
    #    + Forward Right 6w 2-Story Dressed Ashlar Pump-House (`x=5..10`, baseline `y=8`)
    #    crowned with `c32_roof_water_wheel_pump_2x2` & `c32_sewer_grate_arch_2x2`!
    # =========================================================================
    b2_stamps: list[dict[str, Any]] = [
        # Backing stone behind 2px left inset of `sl_wall_*_l` at `x=5`
        {"part": "cf_wall_granite_mA", "x": 5, "y": 4},
        {"part": "cf_wall_granite_mA", "x": 5, "y": 7},

        # Recessed Left 5w Mossy Aqueduct Sluice Channel Wing (`x=0..4, y=2..7`, baseline `y=7`)
        *_flat_parapet_deck(0, 2, 5, 2, moss_stone_slabs, west_parapet=True, east_parapet=False),
        *_slate_eave_span(0, 5, 5, right_cap=False),
        {
            "macro": "wall_span",
            "x": 0, "y": 6, "w": 5,
            "left": "cf_wall_granite_pl",
            "mids": ["cf_wall_granite_pmA", "cf_wall_granite_pmB"],
            "right": "cf_wall_granite_pmA",
        },
        {"part": "mc_addon_ivy_wall_1x2", "x": 0, "y": 6},
        {"part": "c32_sewer_grate_arch_2x2", "x": 1, "y": 6},
        {"part": "mc_win_cellar_grate_1w", "x": 3, "y": 6},
        {"part": "c12_ao_seam_left_1x3", "x": 4, "y": 5},
        # Dark wet stone spillway channel apron in front of sluice grate (`x=0..4, y=8`)
        {"part": "c21_slab_fort_stone_a", "x": 0, "y": 8},
        {"part": "c21_slab_basalt_flat_a", "x": 1, "y": 8},
        {"part": "c21_slab_basalt_flat_b", "x": 2, "y": 8},
        {"part": "c21_slab_fort_stone_b", "x": 3, "y": 8},
        {"part": "c21_slab_fort_stone_a", "x": 4, "y": 8},

        # Forward Right 6w 2-Story Dressed Ashlar Waterworks Pump-House (`x=5..10, y=0..8`, baseline `y=8`)
        *_flat_parapet_deck(5, 0, 6, 3, stone_slabs),
        {"part": "c32_roof_water_wheel_pump_2x2", "x": 6, "y": 1},
        {"part": "c15_roof_steam_vent_1x2", "x": 9, "y": 1},
        {
            "macro": "wall_span",
            "x": 5, "y": 4, "w": 6,
            "left": "sl_wall_ashlar_l",
            "mids": ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"],
            "right": "sl_wall_ashlar_r",
        },
        {"part": "sl_win_ashlar_lit_2w", "x": 6, "y": 4},
        {"part": "common_win_oculus_1w", "x": 9, "y": 4},
        {
            "macro": "band_span",
            "x": 5, "y": 6, "w": 6,
            "left": "sl_band_cornice_l",
            "mids": ["sl_band_cornice_m"],
            "right": "sl_band_cornice_r",
        },
        {
            "macro": "wall_span",
            "x": 5, "y": 7, "w": 6,
            "left": "sl_wall_plinth_l",
            "mids": ["sl_wall_plinth_m"],
            "right": "sl_wall_plinth_r",
        },
        {"part": "cavity_arch_2x2", "x": 6, "y": 7},
        {"part": "addon_lantern_lit", "x": 8, "y": 7},
        {"part": "c06_win_porthole_1w", "x": 9, "y": 7},
    ]
    buildings.append({
        "id": "c32_aqueduct_pump_house",
        "name": "상수도·수로 펌프장",
        "enName": "Stone Aqueduct & Waterworks Pump-House",
        "description": "옥상에 저수 석조 수조와 황동 배관 밸브 휠을 갖춘 2층 다듬돌 펌프장 본관 옆으로, 이끼 낀 수로 철격자 수문에서 어두운 물줄기가 흘러나오는 단차 수로동이 맞물린 상수도 시설.",
        "cat": "town",
        "interior": ["workshop", "cellar"],
        "tags": [
            *CAT32_COMMON_TAGS,
            "상수도", "펌프장", "수로", "수문", "정수장", "지하수로", "배수장",
            "aqueduct", "waterworks", "pump-house", "sluice", "cistern",
        ],
        "width": 11,
        "height": 9,
        "stamps": b2_stamps,
        "doorEvents": [
            {
                "x": 6, "y": 7, "w": 2, "h": 2,
                "cavity": "cavity_arch_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    # =========================================================================
    # 3. `c32_sewer_watch_shack` — 지하수로 수문 감시초소 (9x7, medium)
    #    Forward Left 5w Mossy Basalt Flat-Parapet Sluice Watch-Shack (`x=0..4`, baseline `y=6`)
    #    + Recessed Right 4w Arched Sewer Sluice Culvert (`x=5..8`, baseline `y=5`, 1 tile north!)
    # =========================================================================
    b3_stamps: list[dict[str, Any]] = [
        # Recessed Right 4w Subterranean Sewer Sluice Culvert (`x=5..8, y=1..5`, baseline `y=5`)
        *_flat_parapet_deck(5, 1, 4, 1, mossy_basalt_slabs, west_parapet=False, east_parapet=True),
        *_slate_eave_span(5, 3, 4, right_cap=True),
        {
            "macro": "wall_span",
            "x": 5, "y": 4, "w": 4,
            "left": "cf_wall_basalt_mA",
            "mids": ["cf_wall_basalt_mB"],
            "right": "cf_wall_basalt_pr",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 2},
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 4},
        {"part": "c32_sewer_grate_arch_2x2", "x": 6, "y": 4},
        {"part": "mc_addon_ivy_wall_1x2", "x": 8, "y": 4},
        # Wet basalt sewer culvert apron (`x=5..8, y=6`)
        {"part": "c32_slab_mossy_basalt_a", "x": 5, "y": 6},
        {"part": "c21_slab_basalt_flat_a", "x": 6, "y": 6},
        {"part": "c21_slab_basalt_flat_b", "x": 7, "y": 6},
        {"part": "c32_slab_mossy_basalt_a", "x": 8, "y": 6},

        # Forward Left 5w Mossy Basalt Flat-Parapet Sluice Shack (`x=0..4, y=1..6`, baseline `y=6`)
        *_flat_parapet_deck(0, 1, 5, 2, mossy_basalt_slabs),
        {"part": "c21_roof_watch_brazier_1x1", "x": 1, "y": 2},
        {"part": "c11_roof_hatch_1x1", "x": 3, "y": 2},
        *_slate_eave_span(0, 4, 5, right_cap=True),
        {
            "macro": "wall_span",
            "x": 0, "y": 5, "w": 5,
            "left": "cf_wall_basalt_pl",
            "mids": ["cf_wall_basalt_pmA", "cf_wall_basalt_pmB"],
            "right": "cf_wall_basalt_pr",
        },
        {"part": "mc_addon_ivy_wall_1x2", "x": 0, "y": 5},
        {"part": "c09_win_prison_bars_1w", "x": 1, "y": 5},
        {"part": "cavity_single_1x2", "x": 3, "y": 5},
        {"part": "addon_lantern_lit", "x": 4, "y": 5},
    ]
    buildings.append({
        "id": "c32_sewer_watch_shack",
        "name": "지하수로 수문 감시초소",
        "enName": "Sewer Sluice Watch-Shack",
        "description": "습기 머금은 이끼 현무암 평지붕 위에 경계 화로가 타오르는 수문 감시초소와 우측 한 칸 뒤로 맞물린 지하수로 철창 수문 아치가 어우러진 암거 입구 초소.",
        "cat": "town",
        "interior": ["guard_room", "cellar"],
        "tags": [
            *CAT32_COMMON_TAGS,
            "지하수로", "수문초소", "하수도입구", "감시초소", "암거", "경비초소",
            "sewer-entrance", "sluice-shack", "watch-shack", "culvert", "guardpost",
        ],
        "width": 9,
        "height": 7,
        "stamps": b3_stamps,
        "doorEvents": [
            {
                "x": 3, "y": 5, "w": 1, "h": 2,
                "cavity": "cavity_single_1x2",
                "doorClosed": "door_oak_single_f0",
                "doorStrip": "door_oak_single_strip",
            },
        ],
    })

    # =========================================================================
    # 4. `c32_cemetery_caretaker_hut` — 묘지 관리인 평지붕 오두막 (9x7, medium)
    #    Reverse-L Solemn Cemetery Grounds Layout:
    #    Recessed Left 4w Charnel Tool-Vault & Headstone Plot (`x=0..3`, baseline `y=5`, 1 tile north!)
    #    + Forward Right 5w Mossy Stone Caretaker Cottage (`x=4..8`, baseline `y=6`)
    #    flanked by `c32_addon_gravestones_2x1`, iron lantern & ivy!
    # =========================================================================
    b4_stamps: list[dict[str, Any]] = [
        # Backing stone behind 2px left inset of `mc_wall_field1f_l` at `x=4, y=5`
        {"part": "cf_wall_basalt_mA", "x": 4, "y": 5},

        # Recessed Left 4w Solemn Charnel Annex & Graveyard Yard (`x=0..3, y=1..5`, baseline `y=5`)
        *_flat_parapet_deck(0, 1, 4, 1, slate_slabs, west_parapet=True, east_parapet=False),
        *_slate_eave_span(0, 3, 4, right_cap=False),
        {
            "macro": "wall_span",
            "x": 0, "y": 4, "w": 4,
            "left": "mc_wall_field1f_l",
            "mids": ["mc_wall_field1f_mA", "mc_wall_field1f_mB"],
            "right": "mc_wall_field1f_mA",
        },
        {"part": "mc_win_arch_chapel_1w", "x": 1, "y": 4},
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 3},
        # Weathered cemetery headstones & wrought-iron fence + funerary urn on south yard (`x=0..3, y=6`)
        {"part": "c07_addon_marble_urns_1x2", "x": 0, "y": 5},
        {"part": "c32_addon_gravestones_2x1", "x": 1, "y": 6},

        # Forward Right 5w Solemn Stone Flat-Roof Caretaker Cottage (`x=4..8, y=0..6`, baseline `y=6`)
        *_flat_parapet_deck(4, 1, 5, 2, slate_slabs),
        {"part": "mc_chimney_1x2", "x": 7, "y": 0},
        {"part": "tc2_roof_fern_2w", "x": 5, "y": 2},
        *_slate_eave_span(4, 4, 5, right_cap=True),
        {
            "macro": "wall_span",
            "x": 4, "y": 5, "w": 5,
            "left": "mc_wall_field1f_l",
            "mids": ["mc_wall_field1f_mA", "mc_wall_field1f_mB"],
            "right": "mc_wall_field1f_r",
        },
        {"part": "addon_lantern_lit", "x": 4, "y": 5},
        {"part": "cavity_single_1x2", "x": 5, "y": 5},
        {"part": "mc_win_ivy_lit_2w", "x": 6, "y": 5},
        {"part": "mc_addon_ivy_wall_1x2", "x": 8, "y": 5},
    ]
    buildings.append({
        "id": "c32_cemetery_caretaker_hut",
        "name": "묘지 관리인 평지붕 오두막",
        "enName": "Cemetery Caretaker's Flat-Roof Cottage",
        "description": "담쟁이덩굴과 등불이 걸린 묘지기의 고요한 점판암 평지붕 돌집 옆으로, 쇠창살 울타리와 풍화된 석조 묘비들이 늘어선 안식처 별채가 한 칸 뒤로 자리한 묘지 관리인 오두막.",
        "cat": "town",
        "interior": ["house", "cellar"],
        "tags": [
            *CAT32_COMMON_TAGS,
            "묘지기집", "공동묘지", "묘비", "관리인오두막", "무덤가", "장의사",
            "caretaker-hut", "graveyard", "headstones", "gravekeeper", "cottage",
        ],
        "width": 9,
        "height": 7,
        "stamps": b4_stamps,
        "doorEvents": [
            {
                "x": 5, "y": 5, "w": 1, "h": 2,
                "cavity": "cavity_single_1x2",
                "doorClosed": "door_oak_single_f0",
                "doorStrip": "door_oak_single_strip",
            },
        ],
    })

    # =========================================================================
    # 5. `c32_gothic_crypt_portal` — 고딕 지하 납골당·묘실 입구 (10x9, large)
    #    Monumental Symmetrical T-Plan Stepped Gothic Bone-Crypt:
    #    Rear 10w Tall Dark-Basalt Catacomb Vault (`x=0..9`, baseline `y=7`, 1 tile north!)
    #    + Forward Projecting Central 4w Ashlar Crypt Portal (`x=3..6`, baseline `y=8`)
    #    crowned with `c32_roof_gargoyle_crest_2x1`, iron arch & blazing braziers!
    # =========================================================================
    b5_stamps: list[dict[str, Any]] = [
        # Rear 10w Dark Basalt Upper Catacomb Vault (`x=0..9, y=0..7`, baseline `y=7`)
        *_flat_parapet_deck(0, 1, 10, 3, mossy_basalt_slabs),
        {"part": "c22_roof_crypt_obelisk_2x2", "x": 4, "y": 0},
        {"part": "c19_roof_temple_brazier_1x2", "x": 1, "y": 1},
        {"part": "c19_roof_temple_brazier_1x2", "x": 8, "y": 1},
        {
            "macro": "band_span",
            "x": 0, "y": 5, "w": 10,
            "left": "ge_band_stone_l",
            "mids": ["ge_band_stone_m"],
            "right": "ge_band_stone_r",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 6, "w": 10,
            "left": "cf_wall_basalt_pl",
            "mids": ["cf_wall_basalt_pmA", "cf_wall_basalt_pmB"],
            "right": "cf_wall_basalt_pr",
        },
        {"part": "rs_win_stained_lancet", "x": 0, "y": 6},
        {"part": "rs_win_stained_lancet", "x": 8, "y": 6},

        # Twin AO shadow seams cast by projecting crypt portal onto recessed wings (`x=2`, `x=7`)
        {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 6},

        # Left & Right sunken crypt forecourts (`x=0..2, y=8` & `x=7..9, y=8`) with braziers & gravestones!
        {"part": "c21_slab_basalt_flat_a", "x": 0, "y": 8},
        {"part": "c21_slab_basalt_flat_b", "x": 1, "y": 8},
        {"part": "c21_slab_basalt_flat_a", "x": 2, "y": 8},
        {"part": "c09_addon_brazier_2x1", "x": 1, "y": 8},
        {"part": "c21_slab_basalt_flat_b", "x": 7, "y": 8},
        {"part": "c21_slab_basalt_flat_a", "x": 8, "y": 8},
        {"part": "c21_slab_basalt_flat_b", "x": 9, "y": 8},
        {"part": "c32_addon_gravestones_2x1", "x": 7, "y": 8},

        # Forward Projecting Central 4w Dressed-Ashlar Gothic Crypt Portal (`x=3..6, y=3..8`, baseline `y=8`)
        {"part": "cf_wall_basalt_mA", "x": 3, "y": 7},
        {"part": "cf_wall_basalt_mB", "x": 6, "y": 7},
        *_flat_parapet_deck(3, 3, 4, 2, mossy_basalt_slabs, skip_south_cols={4, 5}),
        {"part": "c32_roof_gargoyle_crest_2x1", "x": 4, "y": 5},
        {
            "macro": "band_span",
            "x": 3, "y": 6, "w": 4,
            "left": "sl_band_cornice_l",
            "mids": ["sl_band_cornice_m"],
            "right": "sl_band_cornice_r",
        },
        {
            "macro": "wall_span",
            "x": 3, "y": 7, "w": 4,
            "left": "sl_wall_plinth_l",
            "mids": ["sl_wall_plinth_m"],
            "right": "sl_wall_plinth_r",
        },
        {"part": "addon_lantern_lit", "x": 3, "y": 7},
        {"part": "cavity_arch_2x2", "x": 4, "y": 7},
        {"part": "mc_addon_ivy_wall_1x2", "x": 6, "y": 7},
    ]
    buildings.append({
        "id": "c32_gothic_crypt_portal",
        "name": "고딕 지하 납골당·묘실 입구",
        "enName": "Grand Gothic Bone-Crypt Entrance",
        "description": "스테인드글라스 창과 오벨리스크·제례 화로를 이고 선 암흑 현무암 본당 앞으로, 쌍둥이 가고일 부조 페디먼트와 단조 철창 아치문이 돌출한 장엄한 고딕 지하 납골당 입구.",
        "cat": "town",
        "interior": ["cellar", "chapel"],
        "tags": [
            *CAT32_COMMON_TAGS,
            "고딕납골당", "지하묘실", "가고일", "카타콤", "언데드던전", "영묘",
            "gothic-crypt", "catacombs", "bone-crypt", "mausoleum", "gargoyle",
        ],
        "width": 10,
        "height": 9,
        "stamps": b5_stamps,
        "doorEvents": [
            {
                "x": 4, "y": 7, "w": 2, "h": 2,
                "cavity": "cavity_arch_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    # =========================================================================
    # 6. `c32_druid_stone_pavilion` — 드루이드 이끼 평석 성소 (9x8)
    #    Forward Left 5w Turf-and-Moss Flat-Slab Forest Sanctuary (`x=0..4`, baseline `y=7`)
    #    + Recessed Right 4w Sacred Grove Altar Terrace (`x=5..8`, baseline `y=5`, 2 tiles north!)
    #    framed by `c32_addon_standing_stones_2x2` & `c10_addon_ancient_altar_2x1`!
    # =========================================================================
    b6_stamps: list[dict[str, Any]] = [
        # Recessed Right 4w Ancient Mossy Grove Wall (`x=5..8, y=1..5`, baseline `y=5`)
        *_flat_parapet_deck(5, 1, 4, 1, turf_slabs, west_parapet=False, east_parapet=True),
        *_log_eave_span(5, 3, 4),
        {
            "macro": "wall_span",
            "x": 4, "y": 4, "w": 5,
            "left": "mc_wall_field1f_mA",
            "mids": ["mc_wall_field1f_mB", "mc_wall_field1f_mA"],
            "right": "mc_wall_field1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 2},
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 4},
        {"part": "mc_win_arch_chapel_1w", "x": 7, "y": 4},
        {"part": "mc_addon_ivy_wall_1x2", "x": 8, "y": 4},
        # Cohesive weathered stone circle terrace (`x=5..8, y=6..7`) with Runic Monoliths & Altar!
        {"part": "c22_slab_cracked_ruin_a", "x": 5, "y": 6},
        {"part": "c22_slab_cracked_ruin_b", "x": 6, "y": 6},
        {"part": "c22_slab_cracked_ruin_a", "x": 7, "y": 6},
        {"part": "c22_slab_cracked_ruin_b", "x": 8, "y": 6},
        {"part": "c22_slab_cracked_ruin_b", "x": 5, "y": 7},
        {"part": "c22_slab_cracked_ruin_a", "x": 6, "y": 7},
        {"part": "c22_slab_cracked_ruin_b", "x": 7, "y": 7},
        {"part": "c22_slab_cracked_ruin_a", "x": 8, "y": 7},
        {"part": "c32_addon_standing_stones_2x2", "x": 5, "y": 5},
        {"part": "c10_addon_ancient_altar_2x1", "x": 7, "y": 7},

        # Forward Left 5w Turf-and-Moss Flat-Slab Forest Sanctuary (`x=0..4, y=1..7`, baseline `y=7`)
        *_flat_parapet_deck(0, 1, 5, 3, turf_slabs),
        {"part": "tc2_roof_fern_2w", "x": 1, "y": 2},
        *_log_eave_span(0, 5, 5),
        {
            "macro": "wall_span",
            "x": 0, "y": 6, "w": 5,
            "left": "mc_wall_field1f_l",
            "mids": ["mc_wall_field1f_mA", "mc_wall_field1f_mB"],
            "right": "mc_wall_field1f_r",
        },
        {"part": "tc2_vine_climb_1x2", "x": 0, "y": 6},
        {"part": "cavity_arch_2x2", "x": 1, "y": 6},
        {"part": "addon_lantern_lit", "x": 3, "y": 6},
        {"part": "mc_addon_ivy_wall_1x2", "x": 4, "y": 6},
    ]
    buildings.append({
        "id": "c32_druid_stone_pavilion",
        "name": "드루이드 이끼 평석 성소",
        "enName": "Mossy Druid Standing-Stone Pavilion",
        "description": "양치식물과 들꽃 초원 뗏장이 자라난 고대 평석 성소 본채 옆 제례 테라스에 푸른 고대 룬 문자가 새겨진 거석 삼석탑(선돌 아치)과 조각 제단이 어우러진 숲속 드루이드 성소.",
        "cat": "town",
        "interior": ["chapel"],
        "tags": [
            *CAT32_COMMON_TAGS,
            "드루이드", "숲속성소", "선돌", "거석유적", "룬석", "제단", "자연신전",
            "druid", "standing-stones", "monolith", "forest-shrine", "altar", "pavilion",
        ],
        "width": 9,
        "height": 8,
        "stamps": b6_stamps,
        "doorEvents": [
            {
                "x": 1, "y": 6, "w": 2, "h": 2,
                "cavity": "cavity_arch_2x2",
                "doorClosed": "door_arch_weathered_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    # =========================================================================
    # 7. `c32_pilgrim_roadside_shrine` — 순례길 종루 평지붕 작은 사당 (7x7, medium)
    #    Compact Stepped Warm-Sandstone Wayside Bell-Shrine:
    #    Forward Left 5w Warm Sandstone Bell-Shrine (`x=0..4`, baseline `y=6`)
    #    crowned with bronze `c19_roof_bell_arch_2x2` + urns & lantern
    #    + Recessed Right 2w Offering Niche Wing (`x=5..6`, baseline `y=5`, 1 tile north!).
    # =========================================================================
    b7_stamps: list[dict[str, Any]] = [
        # Recessed Right 2w Warm Sandstone Offering Wing (`x=5..6, y=2..5`, baseline `y=5`)
        *_terracotta_parapet_deck(5, 2, 2, 1, sandstone_slabs, west_parapet=False, east_parapet=True),
        {
            "macro": "wall_span",
            "x": 5, "y": 4, "w": 2,
            "left": "cf_wall_sandstone_pmA",
            "mids": [],
            "right": "cf_wall_sandstone_pr",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 2},
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 4},
        {"part": "mc_win_arch_chapel_1w", "x": 6, "y": 4},
        # Warm sandstone offering steps & marble urn (`x=5..6, y=6`)
        {"part": "c13_slab_plaster_a", "x": 5, "y": 6},
        {"part": "c13_slab_plaster_b", "x": 6, "y": 6},
        {"part": "c07_addon_marble_urns_1x2", "x": 5, "y": 5},

        # Forward Left 5w Warm Sandstone Wayside Bell-Shrine (`x=0..4, y=0..6`, baseline `y=6`)
        *_terracotta_parapet_deck(0, 1, 5, 2, sandstone_slabs),
        {"part": "c19_roof_bell_arch_2x2", "x": 1, "y": 0},
        {
            "macro": "band_span",
            "x": 0, "y": 4, "w": 5,
            "left": "tc2_frieze_plaster_l",
            "mids": ["tc2_frieze_plaster_mA", "tc2_frieze_plaster_mB"],
            "right": "tc2_frieze_plaster_r",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 5, "w": 5,
            "left": "cf_wall_sandstone_pl",
            "mids": ["cf_wall_sandstone_pmA", "cf_wall_sandstone_pmB"],
            "right": "cf_wall_sandstone_pr",
        },
        {"part": "c07_addon_marble_urns_1x2", "x": 0, "y": 5},
        {"part": "cavity_arch_2x2", "x": 1, "y": 5},
        {"part": "addon_lantern_lit", "x": 3, "y": 5},
        {"part": "c19_sign_hearth_cross_1x1", "x": 4, "y": 5},
    ]
    buildings.append({
        "id": "c32_pilgrim_roadside_shrine",
        "name": "순례길 종루 평지붕 작은 사당",
        "enName": "Roadside Pilgrim Bell-Shrine",
        "description": "따뜻한 사암 벽과 테라코타 난간 평지붕 위로 청동 순례 종루 아치가 솟아 있고, 입구 등불과 대리석 봉헌 항아리가 여행자의 발걸음을 맞이하는 아담한 길가 사당.",
        "cat": "town",
        "interior": ["chapel"],
        "tags": [
            *CAT32_COMMON_TAGS,
            "순례길", "작은사당", "길가성소", "종루사당", "기도처", "예배당",
            "wayside-shrine", "pilgrim-shrine", "bell-shrine", "sandstone-shrine", "chapel",
        ],
        "width": 7,
        "height": 7,
        "stamps": b7_stamps,
        "doorEvents": [
            {
                "x": 1, "y": 5, "w": 2, "h": 2,
                "cavity": "cavity_arch_2x2",
                "doorClosed": "door_arch_weathered_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    # =========================================================================
    # 8. `c32_quarry_crusher_house` — 채석장 석재 파쇄·권양기 창고 (11x8, large)
    #    Reverse-L Rugged Granite Quarry Industrial Shed:
    #    Recessed Left 4w Timber Crusher Gear Annex (`x=0..3`, baseline `y=6`, 1 tile north!)
    #    + Forward Right 7w Granite Flat-Deck Hoist Warehouse (`x=4..10`, baseline `y=7`)
    #    with rooftop cargo crane, cut quarry stone blocks & ore cart!
    # =========================================================================
    b8_stamps: list[dict[str, Any]] = [
        # Recessed Left 4w Crusher Gear & Hopper Wing (`x=0..3, y=1..6`, baseline `y=6`)
        *_flat_parapet_deck(0, 1, 4, 2, timber_slabs, west_parapet=True, east_parapet=False),
        {"part": "c16_roof_gear_vent_2x2", "x": 1, "y": 1},
        *_log_eave_span(0, 4, 4),
        {
            "macro": "wall_span",
            "x": 0, "y": 5, "w": 4,
            "left": "cf_wall_granite_pl",
            "mids": ["cf_wall_granite_pmA", "cf_wall_granite_pmB"],
            "right": "cf_wall_granite_pmA",
        },
        {"part": "tc_win_shutter_louver_2w", "x": 1, "y": 5},
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 4},
        # Quarry rail apron & ore cart in front of crusher wing (`x=0..3, y=7`)
        {"part": "c21_slab_fort_stone_a", "x": 0, "y": 7},
        {"part": "c21_slab_fort_stone_b", "x": 1, "y": 7},
        {"part": "c21_slab_fort_stone_a", "x": 2, "y": 7},
        {"part": "c21_slab_fort_stone_b", "x": 3, "y": 7},
        {"part": "c32_addon_ore_cart_2x1", "x": 1, "y": 7},

        # Forward Right 7w Rugged Granite Flat-Deck Hoist Warehouse (`x=4..10, y=1..7`, baseline `y=7`)
        *_flat_parapet_deck(4, 1, 7, 3, granite_slabs),
        {"part": "c12_roof_cargo_hoist_2x2", "x": 5, "y": 1},
        {"part": "c11_roof_skylight_2x1", "x": 8, "y": 2},
        *_slate_eave_span(4, 5, 7, right_cap=True),
        {
            "macro": "wall_span",
            "x": 4, "y": 6, "w": 7,
            "left": "cf_wall_granite_pl",
            "mids": ["cf_wall_granite_pmA", "cf_wall_granite_pmB"],
            "right": "cf_wall_granite_pr",
        },
        {"part": "addon_lantern_lit", "x": 4, "y": 6},
        {"part": "cavity_double_2x2", "x": 5, "y": 6},
        {"part": "cf_win_granite_2w", "x": 7, "y": 6},
        {"part": "c04_addon_stone_blocks_2x1", "x": 9, "y": 7},
    ]
    buildings.append({
        "id": "c32_quarry_crusher_house",
        "name": "채석장 석재 파쇄·권양기 창고",
        "enName": "Abandoned Quarry Stone-Crusher House",
        "description": "중량 석재 권양기 크레인과 채광창이 놓인 화강암 평지붕 본동 옆으로 톱니 환기구 파쇄 별채가 한 칸 뒤로 물러서 있고, 마당에 다듬은 석재 블록과 광차가 놓인 채석장 창고.",
        "cat": "town",
        "interior": ["workshop", "storeroom"],
        "tags": [
            *CAT32_COMMON_TAGS,
            "채석장", "석재창고", "파쇄장", "권양기", "화강암창고", "석공작업장",
            "quarry", "stone-crusher", "hoist-house", "granite-shed", "stonemason",
        ],
        "width": 11,
        "height": 8,
        "stamps": b8_stamps,
        "doorEvents": [
            {
                "x": 5, "y": 6, "w": 2, "h": 2,
                "cavity": "cavity_double_2x2",
                "doorClosed": "door_tavern_double_f0",
                "doorStrip": "door_tavern_double_strip",
            },
        ],
    })

    # =========================================================================
    # 9. `c32_sunken_cellar_ruin` — 무너진 지하창고 유적 입구 (9x7, medium)
    #    Forward Left 5w Cracked Stone Flat-Roof Cellar Entrance (`x=0..4`, baseline `y=6`)
    #    + Recessed Right 4w Breached Sub-Cellar Ruin (`x=5..8`, baseline `y=5`, 1 tile north!)
    #    with broken parapets, roof breach, iron cellar door, rubble & moss!
    # =========================================================================
    b9_stamps: list[dict[str, Any]] = [
        # Recessed Right 4w Collapsed Sub-Cellar Ruin Wing (`x=5..8, y=1..5`, baseline `y=5`)
        *_flat_parapet_deck(
            5, 1, 4, 1, ruin_slabs,
            west_parapet=False, east_parapet=True, skip_south_cols={6, 7},
        ),
        {"part": "c10_roof_breach_hole_2x2", "x": 6, "y": 1},
        {"part": "c22_roof_parapet_gap_2x1", "x": 6, "y": 2},
        *_slate_eave_span(5, 3, 4, right_cap=True),
        {
            "macro": "wall_span",
            "x": 5, "y": 4, "w": 4,
            "left": "cf_wall_granite_mA",
            "mids": ["cf_wall_granite_mB"],
            "right": "cf_wall_granite_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 2},
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 4},
        {"part": "mc_win_cellar_grate_1w", "x": 6, "y": 4},
        {"part": "tc2_vine_climb_1x2", "x": 8, "y": 4},
        # Tumbled masonry rubble on sunken forecourt (`x=6..7, y=6`)
        {"part": "c10_addon_rubble_pile_2x1", "x": 6, "y": 6},

        # Forward Left 5w Cracked-Stone Sunken Cellar Portal (`x=0..4, y=1..6`, baseline `y=6`)
        *_flat_parapet_deck(0, 1, 5, 2, ruin_slabs, skip_south_cols={0, 1}),
        {"part": "tc2_roof_fern_2w", "x": 2, "y": 1},
        {"part": "c22_roof_parapet_gap_2x1", "x": 0, "y": 3},
        *_slate_eave_span(0, 4, 5, right_cap=True),
        {
            "macro": "wall_span",
            "x": 0, "y": 5, "w": 5,
            "left": "cf_wall_granite_pl",
            "mids": ["cf_wall_granite_pmA", "cf_wall_granite_pmB"],
            "right": "cf_wall_granite_pr",
        },
        {"part": "mc_addon_ivy_wall_1x2", "x": 0, "y": 5},
        {"part": "ruin_win_cracked_1w", "x": 1, "y": 5},
        {"part": "cavity_arch_2x2", "x": 2, "y": 5},
        {"part": "addon_lantern_off", "x": 4, "y": 5},
    ]
    buildings.append({
        "id": "c32_sunken_cellar_ruin",
        "name": "무너진 지하창고 유적 입구",
        "enName": "Sunken Cellar Stone Ruin Entrance",
        "description": "석조 난간이 허물어지고 천장 구멍과 이끼·돌무더기가 내려앉은 폐허 아래로 굳게 닫힌 쇠창살 아치 지하실 문이 어둠 속 계단으로 이어지는 지하창고 유적 입구.",
        "cat": "town",
        "interior": ["cellar"],
        "tags": [
            *CAT32_COMMON_TAGS,
            "지하창고", "폐허입구", "지하실", "무너진유적", "던전계단", "비밀지하실",
            "cellar-ruin", "sunken-ruin", "underground-cellar", "broken-parapet", "ruin",
        ],
        "width": 9,
        "height": 7,
        "stamps": b9_stamps,
        "doorEvents": [
            {
                "x": 2, "y": 5, "w": 2, "h": 2,
                "cavity": "cavity_arch_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    # =========================================================================
    # 10. `c32_ancient_vault_gatehouse` — 봉인된 고대 금고·유적 관문 (12x9, large)
    #     Imposing Symmetrical U-Bastion Stepped Basalt Ancient Vault Gatehouse:
    #     Twin Forward 3w Basalt Bastion Pylons (`x=0..2` & `x=9..11`, baseline `y=8`)
    #     fronted by runic `c32_addon_standing_stones_2x2`
    #     + Recessed Central 6w Raised Vault Sanctum (`x=3..8`, baseline `y=7`, 1 tile north!)
    #     with `c32_roof_gargoyle_crest_2x1`, `c09_addon_portcullis_arch_2x2` & iron vault gate!
    # =========================================================================
    b10_stamps: list[dict[str, Any]] = [
        # Recessed Central 6w Raised Basalt & Granite Vault Gatehouse (`x=3..8, y=0..7`, baseline `y=7`)
        *_flat_parapet_deck(3, 0, 6, 2, mossy_basalt_slabs, skip_south_cols={5, 6}),
        {"part": "c32_roof_gargoyle_crest_2x1", "x": 5, "y": 2},
        # 2F Dressed Granite Portcullis Gallery (`x=3..8, y=3..4` — contrasts iron portcullis!)
        {
            "macro": "wall_span",
            "x": 3, "y": 3, "w": 6,
            "left": "cf_wall_granite_l",
            "mids": ["cf_wall_granite_mA", "cf_wall_granite_mB"],
            "right": "cf_wall_granite_r",
        },
        {"part": "c09_win_prison_bars_1w", "x": 3, "y": 3},
        {"part": "c09_addon_portcullis_arch_2x2", "x": 5, "y": 3},
        {"part": "c09_win_prison_bars_1w", "x": 8, "y": 3},
        # Molded Stone Cornice (`x=3..8, y=5`)
        {
            "macro": "band_span",
            "x": 3, "y": 5, "w": 6,
            "left": "ge_band_stone_l",
            "mids": ["ge_band_stone_m"],
            "right": "ge_band_stone_r",
        },
        # 1F Recessed Ancient Vault Gate Wall (`x=3..8, y=6..7`, baseline `y=7`)
        {
            "macro": "wall_span",
            "x": 3, "y": 6, "w": 6,
            "left": "cf_wall_basalt_pl",
            "mids": ["cf_wall_basalt_pmA", "cf_wall_basalt_pmB"],
            "right": "cf_wall_basalt_pr",
        },
        {"part": "addon_lantern_lit", "x": 4, "y": 6},
        {"part": "cavity_arch_2x2", "x": 5, "y": 6},
        {"part": "addon_lantern_lit", "x": 7, "y": 6},
        # Vertical U-court AO shadow seams cast by forward bastions onto recessed gate (`x=3`, `x=8`)
        {"part": "lf_ao_wing_seam_1x3", "x": 3, "y": 5},
        {"part": "c12_ao_seam_left_1x3", "x": 8, "y": 5},

        # Sunken stone approach court (`x=3..8, y=8` — center `x=5..6` clear for hero passability!)
        {"part": "c21_slab_basalt_flat_a", "x": 3, "y": 8},
        {"part": "c21_slab_fort_stone_a", "x": 4, "y": 8},
        {"part": "c21_slab_fort_stone_b", "x": 5, "y": 8},
        {"part": "c21_slab_fort_stone_a", "x": 6, "y": 8},
        {"part": "c21_slab_fort_stone_b", "x": 7, "y": 8},
        {"part": "c21_slab_basalt_flat_b", "x": 8, "y": 8},
        {"part": "c21_roof_watch_brazier_1x1", "x": 3, "y": 8},
        {"part": "c21_roof_watch_brazier_1x1", "x": 8, "y": 8},

        # Forward Left 3w Basalt Bastion Pylon (`x=0..2, y=1..8`, baseline `y=8`)
        *_flat_parapet_deck(0, 1, 3, 2, mossy_basalt_slabs),
        {"part": "c21_roof_watch_brazier_1x1", "x": 1, "y": 2},
        {
            "macro": "wall_span",
            "x": 0, "y": 4, "w": 3,
            "left": "cf_wall_basalt_l",
            "mids": ["cf_wall_basalt_mA"],
            "right": "cf_wall_basalt_r",
        },
        {"part": "tw_win_arrow_slit_1w", "x": 1, "y": 4},
        {
            "macro": "band_span",
            "x": 0, "y": 6, "w": 3,
            "left": "ge_band_stone_l",
            "mids": ["ge_band_stone_m"],
            "right": "ge_band_stone_r",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 7, "w": 3,
            "left": "cf_wall_basalt_pl",
            "mids": ["cf_wall_basalt_pmA"],
            "right": "cf_wall_basalt_pr",
        },
        {"part": "c32_addon_standing_stones_2x2", "x": 0, "y": 7},

        # Forward Right 3w Basalt Bastion Pylon (`x=9..11, y=1..8`, baseline `y=8`)
        *_flat_parapet_deck(9, 1, 3, 2, mossy_basalt_slabs),
        {"part": "c21_roof_watch_brazier_1x1", "x": 10, "y": 2},
        {
            "macro": "wall_span",
            "x": 9, "y": 4, "w": 3,
            "left": "cf_wall_basalt_l",
            "mids": ["cf_wall_basalt_mB"],
            "right": "cf_wall_basalt_r",
        },
        {"part": "tw_win_arrow_slit_1w", "x": 10, "y": 4},
        {
            "macro": "band_span",
            "x": 9, "y": 6, "w": 3,
            "left": "ge_band_stone_l",
            "mids": ["ge_band_stone_m"],
            "right": "ge_band_stone_r",
        },
        {
            "macro": "wall_span",
            "x": 9, "y": 7, "w": 3,
            "left": "cf_wall_basalt_pl",
            "mids": ["cf_wall_basalt_pmB"],
            "right": "cf_wall_basalt_pr",
        },
        {"part": "c32_addon_standing_stones_2x2", "x": 10, "y": 7},
    ]
    buildings.append({
        "id": "c32_ancient_vault_gatehouse",
        "name": "봉인된 고대 금고·유적 관문",
        "enName": "Sealed Ancient Vault Gatehouse",
        "description": "고대 룬 거석 아치와 봉화대를 세운 좌우 전진 현무암 보루 사이로, 쇠창살 포트컬리스와 가고일 문장이 새겨진 중앙 봉인 관문이 한 칸 깊숙이 자리한 고대 지하 금고 관문.",
        "cat": "town",
        "interior": ["cellar", "great_hall"],
        "tags": [
            *CAT32_COMMON_TAGS,
            "고대금고", "봉인관문", "유적관문", "보스던전", "지하성채", "고대유적", "포트컬리스",
            "ancient-vault", "sealed-gate", "vault-gatehouse", "portcullis", "boss-dungeon",
        ],
        "width": 12,
        "height": 9,
        "stamps": b10_stamps,
        "doorEvents": [
            {
                "x": 5, "y": 6, "w": 2, "h": 2,
                "cavity": "cavity_arch_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    return buildings


def main() -> None:
    new_parts = author_c32_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])
    buildings = build_10_mine_sewer_crypt_buildings()
    pack_doc = emit_pack_outputs(
        PACK_SLUG,
        PACK_TITLE,
        OUT_DIR,
        buildings,
        lib,
        featured_gif_index=0,
    )
    tiers = [f"{b['id']}={b['tier']}({b['width']}x{b['height']})" for b in pack_doc["buildings"]]
    print(
        f"[{PACK_SLUG}] OK: new_parts={len(new_parts)}, "
        f"types={pack_doc['typesCount']}, unique2LayerTiles={pack_doc['unique2LayerTiles']}, "
        f"pv={pack_doc['pvErrors']}, overlap={pack_doc['overlapErrors']}\n  "
        + "\n  ".join(tiers)
    )


if __name__ == "__main__":
    main()
