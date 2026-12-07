#!/usr/bin/env python3
"""Category 34 (`cat34_border_fortifications` — 변경 요새·성문루·공성탑·병기창 10종) Builder.

Built strictly to the `building-gen-v2` 2-Layer Modular Architecture & Spatial Depth Laws (`SD1`–`SD5`):

Part A — 9 Locked-Palette Signature Border Fortification Parts (`c34_*`, `pv=0`, `av=0`, `#000000=0px`):
  1. `c34_portcullis_timber_gate_2x2` (`2x2`) — heavy studded oak & spiked forged-iron portcullis gate
  2. `c34_machicolation_corbel_2x1` (`2x1`)   — overhanging stone parapet corbel brackets & murder-holes
  3. `c34_roof_trebuchet_2x2` (`2x2`)         — rooftop counterweight trebuchet / catapult frame & shot
  4. `c34_win_bastion_slits_2x2` (`2x2`)      — reinforced casemate wall with twin crosslet arrow slits
  5. `c34_addon_halberd_shield_rack_2x1` (`2x1`) — garrison arms rack with twin shields & steel halberds
  6. `c34_roof_signal_beacon_2x2` (`2x2`)     — tall wrought-iron border signal beacon cage ablaze
  7. `c34_addon_sally_port_arch_2x2` (`2x2`)  — fortified rusticated sally-port / water-culvert arch
  8. `c34_win_culverin_embrasure_2x2` (`2x2`) — splayed stone casemate embrasure with bronze culverin
  9. `c34_addon_cannonballs_powder_2x1` (`2x1`) — stacked cast-iron cannonball pyramid & powder kegs

Part B — 10 Genuinely Diverse Border Fortifications & Military Complexes (`cat: "castle"`):
  1. `c34_frontier_toll_gatehouse`     — 변경 가도 통행세 관문루 (14x10)
  2. `c34_heavy_machicolated_keep`     — 중장갑 마시쿨리 흑현무암 천수각 (13x11)
  3. `c34_artillery_ballista_bastion`  — 중포·투석기 평지붕 포대 보루 (13x9, featured GIF)
  4. `c34_cavalry_fortified_stable`    — 변경 기병대 초소·방어 마구간 (13x9)
  5. `c34_border_beacon_tower`         — 국경 봉수대 신호 망루 (5x11)
  6. `c34_siege_arsenal_armory`        — 공성 공병창·철창 무기고 (12x9)
  7. `c34_river_crossing_redoubt`      — 도하 수문 각형 보루 (12x10)
  8. `c34_garrison_barracks_courtyard` — 수비대 중정 병영·연병장 (14x11)
  9. `c34_mountain_pass_blockhouse`    — 험준 산악 고개 석조 토치카 (7x7)
 10. `c34_commanders_citadel_hq`       — 국경 총사령관 대성채 본부 (14x10)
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

PACK_SLUG = "cat34_border_fortifications"
PACK_TITLE = "변경 요새·성문루·공성탑·병기창 10종"
OUT_DIR = BGEN_ROOT / "catalog100" / PACK_SLUG
PARTS_DIR = OUT_DIR / "parts"

# =============================================================================
# Locked 91-Color Beodeul City Palette Tokens (`beodeul-city.json`, zero #000000)
# =============================================================================
CAV_VOID = pal_color("#071528")
BAS_DK0 = pal_color("#201e45")
BAS_DK1 = pal_color("#212d42")
BLU_ROYAL = pal_color("#2e2b66")
BLU_MD = pal_color("#524cb1")
BLU_LT = pal_color("#cbc6e5")

TEAL_DK = pal_color("#374243")
TEAL_LT = pal_color("#3fa2ae")

# Iron / Basalt / Granite / Ashlar Stone ramp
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

# Sandstone / Warm Plaster accents
P_DK = pal_color("#867972")
P_MD = pal_color("#b1a094")
P_LT = pal_color("#e5d4c3")

# Seasoned Oak / Timber / Bronze / Brass ramp
W0 = pal_color("#22150c")
W1 = pal_color("#312210")
W2 = pal_color("#452a17")
W3 = pal_color("#573921")
W4 = pal_color("#6f4725")
W5 = pal_color("#885a26")
W6 = pal_color("#ae6930")
W_BRZ = pal_color("#c87937")
W_HI = pal_color("#c69250")

# Crimson Heraldry, Signal Blaze & Brass/Gold
R1 = pal_color("#502120")
R2 = pal_color("#6b2c2b")
R3 = pal_color("#7f3433")
R4 = pal_color("#923b3a")
R_BRT = pal_color("#a40100")

FLM0 = pal_color("#b85530")
FLM1 = pal_color("#c97a33")
G_GOLD = pal_color("#fbc10d")
G_PALE = pal_color("#f0df97")

# Moss / Riverbank accents
G1 = pal_color("#618c3b")
G3 = pal_color("#729c44")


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
        assert bool((self.arr[:, :, 3] == 255).all()), "Opaque part must be 100% opaque"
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
# PART A — AUTHOR 9 NEW SIGNATURE BORDER FORTIFICATION PARTS (`c34_*`)
# =============================================================================


def _make_portcullis_timber_gate_2x2() -> Image.Image:
    """`2x2` (`32x32`) Heavy iron-strapped oak portcullis gate fitting carriage arch & stone portals."""
    cv = GridCanvas(2, 2)

    # 1. Deep shadowed upper gatehouse slot & murder-hole shadow (`x=2..29, y=7..23`)
    for y in range(7, 24):
        for x in range(2, 30):
            if y < 14:
                dx = (x - 15.5) / 13.5
                dy = (y - 14.0) / 7.5
                if dx * dx + dy * dy > 1.0:
                    continue
            cv.px(x, y, CAV_VOID if y >= 15 else BAS_DK0)

    # 2. Twin forged-iron hoist chains descending from windlass slots (`x=8..9` & `x=22..23, y=5..12`)
    for cx in (8, 22):
        for cy in range(5, 13):
            cv.px(cx, cy, S_CRM if cy % 2 == 0 else I2)
            cv.px(cx + 1, cy, I0)

    # 3. Massive curved oak-and-iron upper portcullis header (`x=3..28, y=9..12`)
    cv.hline(6, 25, 9, I0)
    cv.hline(4, 27, 10, W_HI)
    cv.hline(3, 28, 11, W4)
    cv.hline(3, 28, 12, W1)

    # 4. Three heavy iron-plated seasoned oak crossbeams (`y=15..17`, `y=20..22`, `y=25..26`)
    for by0 in (15, 20, 25):
        cv.hline(2, 29, by0, W_HI if by0 < 25 else S_LT0)
        cv.hline(2, 29, by0 + 1, W4 if by0 < 25 else I2)
        if by0 < 25:
            cv.hline(2, 29, by0 + 2, W0)

    # 5. Five thick vertical oak-and-steel portcullis bars + glinting armor-piercing spikes (`y=10..30`)
    for vx in (4, 9, 15, 21, 26):
        cv.vline(vx, 10, 26, W6 if vx <= 15 else W4)
        cv.vline(vx + 1, 10, 26, I1)
        # Forged steel spike shod tips (`y=27..30`)
        cv.px(vx, 27, S_CRM)
        cv.px(vx + 1, 27, I2)
        cv.px(vx, 28, S_WHT)
        cv.px(vx + 1, 28, I0)
        cv.px(vx, 29, S_LT1)
        cv.px(vx + 1, 29, I0)
        cv.px(vx, 30, I0)
        # Bright steel rivets at every crossbeam joint
        for ry in (11, 15, 20, 25):
            cv.px(vx, ry, S_WHT if ry == 25 else G_PALE)

    # Iron cheek-straps along outer arch jambs (`x=2` & `x=29, y=12..26`)
    cv.vline(2, 12, 26, I2)
    cv.vline(29, 12, 26, I0)

    return cv.to_overlay_image()


def _make_machicolation_corbel_2x1() -> Image.Image:
    """`2x1` (`32x16`) Overhanging stone parapet corbel brackets & shadowed murder-hole drop slots."""
    cv = GridCanvas(2, 1)

    # 1. Continuous overhanging stone parapet sill (`x=0..31, y=1..5`; `y=0` transparent!)
    cv.hline(0, 31, 1, S_WHT)
    cv.hline(0, 31, 2, S_CRM)
    cv.hline(0, 31, 3, S_MD)
    cv.hline(0, 31, 4, I2)
    cv.hline(0, 31, 5, I0)
    for jx in (7, 15, 23, 31):
        cv.vline(jx, 1, 4, S_DK)

    # 2. Deep recessed murder-hole drop slots between corbel brackets (`y=6..11`)
    for mx0, mx1 in ((5, 9), (14, 17), (22, 26)):
        cv.rect(mx0, 6, mx1, 9, CAV_VOID)
        cv.hline(mx0, mx1, 10, I0)
        cv.hline(mx0 + 1, mx1 - 1, 11, I1)

    # 3. Four projecting 3-stepped dressed stone corbel brackets (`y=5..14`, `y=15` transparent!)
    for bx in (1, 10, 18, 27):
        # Upper wide corbel block (`w=4`, `y=5..8`)
        cv.rect(bx, 5, bx + 3, 8, S_LT0)
        cv.vline(bx, 5, 8, S_WHT)
        cv.vline(bx + 3, 5, 8, I1)
        cv.hline(bx, bx + 3, 8, I2)
        # Middle stepped corbel course (`w=4` inset right, `y=9..11`)
        cv.rect(bx, 9, bx + 2, 11, S_MD)
        cv.vline(bx, 9, 11, S_CRM)
        cv.vline(bx + 3, 9, 10, I0)
        cv.hline(bx, bx + 2, 11, I1)
        # Lower tapered bracket toe (`y=12..14`)
        cv.rect(bx + 1, 12, bx + 2, 13, S_DK)
        cv.px(bx + 1, 12, S_LT0)
        cv.hline(bx + 1, bx + 2, 14, I0)

    return cv.to_overlay_image()


def _make_roof_trebuchet_2x2() -> Image.Image:
    """`2x2` (`32x32`) Rooftop counterweight trebuchet / catapult frame with stone shot."""
    cv = GridCanvas(2, 2)

    # 1. Heavy bolted oak sill platform & contact shadow (`x=2..29, y=25..29`)
    cv.hline(2, 29, 29, I0)
    cv.rect(2, 26, 29, 28, W2)
    cv.hline(2, 29, 26, W_HI)
    cv.hline(3, 28, 27, W5)
    for rx in (4, 11, 20, 27):
        cv.px(rx, 27, S_CRM)

    # 2. Stacked round limestone siege projectiles on left sill (`x=3..9, y=21..25`)
    for sx, sy in ((4, 24), (7, 24), (5, 22)):
        cv.rect(sx, sy, sx + 2, sy + 1, S_MD)
        cv.px(sx, sy, S_WHT)
        cv.px(sx + 2, sy + 1, I0)

    # 3. Hanging iron-strapped counterweight stone hopper (`x=18..26, y=13..22`)
    cv.vline(21, 9, 13, I1)
    cv.vline(23, 9, 13, S_LT0)
    cv.rect(18, 13, 26, 22, I0)
    cv.rect(19, 14, 25, 21, W3)
    cv.hline(18, 26, 13, S_LT1)
    cv.hline(19, 25, 17, I2)
    cv.vline(19, 14, 21, W_HI)
    cv.vline(22, 14, 21, I1)
    cv.px(20, 15, S_CRM)
    cv.px(24, 15, S_CRM)

    # 4. Braced oak A-frame trestle standards (`x=10..20, y=10..26`)
    for step in range(15):
        y = 11 + step
        lx = 14 - (step * 4) // 14
        rx = 16 + (step * 4) // 14
        cv.px(lx, y, W_HI)
        cv.px(lx + 1, y, W4)
        cv.px(lx + 2, y, W1)
        cv.px(rx - 1, y, W5)
        cv.px(rx, y, W2)
        cv.px(rx + 1, y, I0)
    # Central vertical kingpost & horizontal cross-tie
    cv.vline(15, 11, 26, W5)
    cv.vline(16, 11, 26, W1)
    cv.hline(11, 19, 19, W_HI)
    cv.hline(11, 19, 20, W1)

    # 5. Long tapered oak throwing arm sweeping `(24, 9) -> (15, 11) -> (3, 15)`?
    # Cocked high-angle throwing arm: counterweight high at `(23, 9)`, arm tip raised to `(4, 3)`!
    for x in range(4, 25):
        ay = 3 + ((x - 4) * 7) // 20
        cv.px(x, ay - 1, I0)
        cv.px(x, ay, W_HI if x < 18 else S_CRM)
        cv.px(x, ay + 1, W5 if x < 18 else W3)
        cv.px(x, ay + 2, W0)

    # Forged-iron main axle trunnion cap (`x=14..17, y=9..12`)
    cv.rect(14, 9, 17, 12, I1)
    cv.rect(14, 9, 16, 10, S_WHT)
    cv.px(15, 11, G_GOLD)

    # 6. Taut hemp winch stay rope & leather pouch sling (`(4, 5) -> (8, 25)`)
    for step in range(19):
        rx = 4 + (step * 4) // 18
        ry = 5 + step
        cv.px(rx, ry, G_PALE if step % 2 == 0 else W_HI)
    # Iron hook at throwing tip
    cv.px(3, 3, S_WHT)
    cv.px(3, 4, I2)

    return cv.to_overlay_image()


def _make_win_bastion_slits_2x2() -> Image.Image:
    """`2x2` (`32x32`) Arrow-slit bastion casemate block with twin crosslet loops & tie-rod star."""
    cv = GridCanvas(2, 2)

    # Twin recessed splayed stone casemate surrounds (`x=3..13` & `x=18..28, y=4..27`)
    for sx0 in (3, 18):
        cv.rect(sx0, 4, sx0 + 10, 27, S_MD)
        cv.hline(sx0, sx0 + 10, 4, I1)
        cv.hline(sx0, sx0 + 10, 5, S_CRM)
        cv.vline(sx0, 5, 26, I2)
        cv.vline(sx0 + 1, 5, 26, S_LT1)
        cv.vline(sx0 + 9, 5, 26, S_DK)
        cv.vline(sx0 + 10, 5, 27, I0)
        cv.hline(sx0, sx0 + 10, 26, S_CRM)
        cv.hline(sx0, sx0 + 10, 27, I0)

        # Inward-chamfered splay stone bevel (`sx0+2..sx0+8, y=6..25`)
        cv.rect(sx0 + 2, 6, sx0 + 8, 25, S_SL)
        cv.vline(sx0 + 2, 6, 25, I2)
        cv.vline(sx0 + 8, 6, 25, S_LT0)

        # Deep pitch-dark crosslet (`+`) arrow slit (`cx = sx0+5`)
        cx = sx0 + 5
        cv.vline(cx - 1, 7, 24, I0)
        cv.vline(cx, 7, 24, CAV_VOID)
        cv.vline(cx + 1, 7, 24, S_CRM)
        # Horizontal crossbow observation slot (`y=12..14`)
        cv.hline(sx0 + 3, sx0 + 7, 12, I0)
        cv.hline(sx0 + 3, sx0 + 7, 13, CAV_VOID)
        cv.hline(sx0 + 3, sx0 + 7, 14, S_LT1)
        # Circular oculus oillet at bottom of arrow slit (`y=22..24`)
        cv.rect(cx - 1, 22, cx + 1, 24, CAV_VOID)

    # Central forged-iron S-anchor structural tie-rod plate (`x=15..16, y=10..21`)
    cv.vline(15, 10, 21, S_LT0)
    cv.vline(16, 10, 21, I0)
    cv.hline(14, 17, 11, I1)
    cv.hline(14, 17, 20, I1)
    cv.rect(15, 15, 16, 16, G_GOLD)

    return cv.to_overlay_image()


def _make_addon_halberd_shield_rack_2x1() -> Image.Image:
    """`2x1` (`32x16`) Mounted garrison shield-and-halberd rack with royal blue & crimson shields."""
    cv = GridCanvas(2, 1)

    # Ground/wall contact shadow (`x=2..29, y=15`)
    cv.hline(2, 29, 15, I0)

    # Heavy iron-bound oak arms rack rails (`x=2..29, y=6..14`)
    cv.rect(2, 6, 29, 7, W5)
    cv.hline(2, 29, 7, W1)
    cv.rect(2, 12, 29, 13, W4)
    cv.hline(2, 29, 13, W0)
    for px0 in (2, 28):
        cv.rect(px0, 5, px0 + 1, 14, I1)
        cv.px(px0, 5, S_CRM)

    # Four tall steel-bladed halberds & war-bills (`x=4, 7, 24, 27, y=1..14`)
    for hx, blade_dir in ((4, -1), (7, 1), (24, -1), (27, 1)):
        cv.vline(hx, 4, 14, W_HI)
        cv.vline(hx + 1, 4, 14, W2)
        # Tall steel spear point (`y=1..4`)
        cv.px(hx, 1, S_WHT)
        cv.rect(hx, 2, hx + 1, 4, S_LT1)
        cv.px(hx + 1, 4, I1)
        # Crescent halberd axe blade (`y=3..6`)
        bx = hx - 2 if blade_dir < 0 else hx + 2
        cv.vline(bx, 3, 6, S_WHT if blade_dir < 0 else S_LT0)
        cv.vline(bx + (1 if blade_dir < 0 else -1), 4, 5, S_MD)
        cv.px(hx, 5, G_GOLD)

    # Left Heater Shield: Royal Blue & Gold Chevron (`x=9..15, y=4..13`)
    for y in range(4, 14):
        ins = 0 if y <= 9 else (1 if y <= 11 else 2)
        for x in range(9 + ins, 16 - ins):
            if x in (9 + ins, 15 - ins) or y in (4, 13):
                col = G_PALE if (x <= 12 and y <= 9) else G_GOLD
            elif abs(x - 12) == (y - 6):
                col = G_GOLD
            else:
                col = BLU_MD if x <= 12 else BLU_ROYAL
            cv.px(x, y, col)

    # Right Heater Shield: Crimson & Silver Cross (`x=16..22, y=4..13`)
    for y in range(4, 14):
        ins = 0 if y <= 9 else (1 if y <= 11 else 2)
        for x in range(16 + ins, 23 - ins):
            if x in (16 + ins, 22 - ins) or y in (4, 13):
                col = S_WHT if (x <= 19 and y <= 9) else S_MD
            elif x == 19 or y == 8:
                col = S_CRM
            else:
                col = R_BRT if x <= 19 else R2
            cv.px(x, y, col)

    return cv.to_overlay_image()


def _make_roof_signal_beacon_2x2() -> Image.Image:
    """`2x2` (`32x32`) Blazing wrought-iron border signal beacon cage on bolted tripod tower."""
    cv = GridCanvas(2, 2)

    # 1. Dressed stone anchor pad & iron base ring (`x=5..26, y=26..30`)
    cv.hline(5, 26, 30, I0)
    cv.rect(6, 27, 25, 29, S_DK)
    cv.hline(6, 25, 27, S_CRM)
    cv.hline(7, 24, 28, S_MD)

    # 2. Cross-braced wrought-iron beacon cradle tower (`x=7..24, y=16..27`)
    for dy in range(11):
        y = 16 + dy
        lx = 10 - (dy * 3) // 10
        rx = 21 + (dy * 3) // 10
        cv.px(lx, y, S_LT0)
        cv.px(lx + 1, y, I0)
        cv.px(rx - 1, y, I2)
        cv.px(rx, y, I0)
    cv.vline(15, 16, 27, I1)
    cv.vline(16, 16, 27, I0)
    cv.hline(9, 22, 21, S_MD)
    cv.hline(9, 22, 22, I0)

    # 3. Flared forged-iron fire basket cage (`x=6..25, y=10..16`)
    cv.hline(6, 25, 10, S_CRM)
    cv.hline(7, 24, 16, I0)
    cv.hline(7, 24, 15, S_DK)
    # Pitch-pine fuel logs & white-hot embers inside cage (`x=8..23, y=11..15`)
    cv.rect(8, 11, 23, 14, R_BRT)
    cv.hline(9, 22, 13, W2)
    cv.hline(10, 21, 12, FLM1)
    for rx in (7, 10, 13, 16, 19, 22, 24):
        cv.vline(rx, 10, 15, I1 if rx > 15 else S_MD)
        cv.px(rx, 10, S_WHT if rx <= 13 else S_LT0)

    # 4. Towering multi-tongue roaring border signal fire (`x=7..24, y=0..10`)
    cv.rect(8, 6, 23, 10, R_BRT)
    cv.rect(9, 4, 22, 9, FLM0)
    cv.rect(10, 3, 21, 9, FLM1)
    cv.rect(11, 2, 19, 9, G_GOLD)
    cv.rect(13, 4, 18, 9, G_PALE)
    # Whipping flame tongues & rising bright signal sparks (`y=0..5`, outer edges transparent)
    for fx, fy, fc in [
        (15, 0, G_PALE), (14, 1, G_GOLD), (15, 1, G_PALE), (16, 1, FLM1),
        (11, 1, FLM1), (12, 1, G_GOLD), (19, 1, R_BRT), (18, 2, FLM1),
        (8, 4, R_BRT), (9, 3, FLM0), (22, 4, R_BRT), (23, 5, R3),
        (10, 0, FLM1), (20, 0, G_GOLD), (7, 2, R_BRT), (24, 3, FLM0),
    ]:
        cv.px(fx, fy, fc)

    return cv.to_overlay_image()


def _make_addon_sally_port_arch_2x2() -> Image.Image:
    """`2x2` (`32x32`) Fortified rusticated stone sally-port / water-gate culvert arch."""
    cv = GridCanvas(2, 2)

    # 1. Heavy rusticated granite/basalt arch surround (`x=2..29, y=2..29`)
    for y in range(2, 30):
        for x in range(2, 30):
            if y < 13:
                dx = (x - 15.5) / 13.5
                dy = (y - 13.0) / 11.0
                if dx * dx + dy * dy > 1.04:
                    continue
            cv.px(x, y, S_MD if x < 23 else I3)

    # Sunlit beveled voussoirs & stepped keystone (`x=13..18, y=1..6`)
    for x in range(3, 29):
        for y in range(2, 13):
            dx = (x - 15.5) / 13.0
            dy = (y - 13.0) / 10.5
            if 0.82 <= dx * dx + dy * dy <= 1.06:
                cv.px(x, y, S_WHT if (y <= 8 and x <= 19) else I1)
    cv.rect(13, 1, 18, 6, S_LT1)
    cv.hline(13, 18, 1, S_WHT)
    cv.vline(18, 1, 6, I1)
    cv.vline(2, 12, 29, S_CRM)
    cv.vline(29, 12, 29, I0)
    for jy in (15, 20, 25):
        cv.hline(2, 6, jy, I2)
        cv.hline(25, 29, jy, I1)

    # 2. Inner vaulted recess (`x=7..24, y=7..27`)
    for y in range(7, 28):
        for x in range(7, 25):
            if y < 14:
                dx = (x - 15.5) / 8.8
                dy = (y - 14.0) / 7.0
                if dx * dx + dy * dy > 1.0:
                    continue
            cv.px(x, y, W2 if y < 15 else CAV_VOID)

    # 3. Iron-studded oak upper tympanum blast shutter (`x=8..23, y=8..14`)
    cv.hline(7, 24, 14, I0)
    cv.hline(7, 24, 15, S_LT0)
    for vx in (10, 14, 17, 21):
        cv.vline(vx, 9, 13, W4)
        cv.px(vx + 1, 11, S_CRM)

    # 4. Heavy wrought-iron vertical sluice / postern bars (`x=8..23, y=15..26`)
    cv.hline(7, 24, 21, I1)
    cv.hline(7, 24, 22, S_MD)
    for bx in (9, 12, 15, 18, 21):
        cv.vline(bx, 15, 26, S_LT1 if bx <= 15 else S_MD)
        cv.vline(bx + 1, 15, 26, I0)
        cv.px(bx, 22, S_WHT)

    # 5. Culvert stone sill & dark teal river spillway (`x=3..28, y=26..30`)
    cv.rect(3, 26, 28, 28, I2)
    cv.hline(3, 28, 26, S_LT0)
    cv.rect(7, 26, 24, 30, TEAL_DK)
    cv.rect(9, 27, 22, 30, BAS_DK1)
    for wx, wy, wc in [
        (9, 26, S_WHT), (10, 26, TEAL_LT), (15, 26, S_CRM), (16, 26, TEAL_LT),
        (20, 26, TEAL_LT), (12, 28, TEAL_LT), (13, 28, S_WHT), (18, 29, TEAL_LT),
        (5, 25, G1), (6, 25, G3), (25, 25, G1),
    ]:
        cv.px(wx, wy, wc)

    return cv.to_overlay_image()


def _make_win_culverin_embrasure_2x2() -> Image.Image:
    """`2x2` (`32x32`) Splayed stone casemate embrasure housing a 3/4 bronze/iron culverin cannon."""
    cv = GridCanvas(2, 2)

    # 1. Heavy chamfered casemate stone gunport block (`x=3..28, y=4..27`)
    cv.rect(3, 4, 28, 27, I0)
    cv.rect(4, 5, 27, 26, S_MD)
    cv.hline(4, 27, 5, S_WHT)
    cv.vline(4, 5, 26, S_CRM)
    cv.vline(27, 5, 26, I2)
    cv.hline(4, 27, 26, I1)

    # Inward-sloping splayed stone cheeks (`x=6..25, y=7..24`)
    for step in range(4):
        cv.rect(6 + step, 7 + step, 25 - step, 24 - step, S_LT0 if step < 2 else S_SL)
        cv.vline(6 + step, 7 + step, 24 - step, I2)
        cv.vline(25 - step, 7 + step, 24 - step, S_CRM)

    # Deep dark casemate gun chamber (`x=10..21, y=10..22`)
    cv.rect(10, 10, 21, 22, CAV_VOID)

    # 2. Stepped red-oak fortress gun carriage cheeks visible inside embrasure (`x=10..21, y=16..23`)
    cv.rect(10, 16, 12, 22, W5)
    cv.vline(10, 16, 22, W_HI)
    cv.rect(19, 16, 21, 22, W3)
    cv.hline(10, 21, 22, W1)

    # 3. Foreshortened 3/4 cast-bronze & iron-banded culverin barrel (`x=12..19, y=12..26`)
    cv.rect(12, 12, 19, 25, I0)
    cv.rect(13, 12, 18, 24, W6)
    cv.vline(13, 12, 24, G_PALE)
    cv.vline(14, 12, 24, G_GOLD)
    cv.vline(17, 12, 24, W3)
    cv.vline(18, 12, 24, W1)
    # Reinforce rings along barrel (`y=14, 18`)
    for ry in (14, 18):
        cv.hline(12, 19, ry, G_PALE)
        cv.hline(12, 19, ry + 1, W2)

    # Flared culverin muzzle ring & pitch-dark cannon bore (`x=11..20, y=21..26`)
    cv.rect(11, 21, 20, 26, I0)
    cv.rect(12, 22, 19, 25, G_GOLD)
    cv.hline(12, 18, 22, S_WHT)
    cv.rect(14, 23, 17, 25, CAV_VOID)
    cv.px(13, 24, W_HI)
    cv.px(18, 24, W2)

    # Corner iron armor bolts on stone gunport (`(6,7), (25,7), (6,24), (25,24)`)
    for bx, by in ((6, 7), (25, 7), (6, 24), (25, 24)):
        cv.px(bx, by, S_WHT)
        cv.px(bx, by + 1, I0)

    return cv.to_overlay_image()


def _make_addon_cannonballs_powder_2x1() -> Image.Image:
    """`2x1` (`32x16`) Timber ordnance pallet with cast-iron cannonball pyramid & powder kegs."""
    cv = GridCanvas(2, 1)

    # Heavy oak dunnage pallet & ground shadow (`x=2..29, y=13..15`)
    cv.hline(2, 29, 15, I0)
    cv.rect(2, 13, 29, 14, W4)
    cv.hline(2, 29, 13, W_HI)
    for sx in (5, 15, 26):
        cv.px(sx, 14, W1)

    # 1. Crisp 3/4 Pyramid of Dark Cast-Iron Cannonballs (`x=3..15, y=4..13`)
    def _ball(cx: int, cy: int) -> None:
        cv.rect(cx, cy, cx + 3, cy + 3, I0)
        cv.rect(cx + 1, cy + 1, cx + 2, cy + 2, I2)
        cv.px(cx + 1, cy, I3)
        cv.px(cx, cy + 1, I3)
        cv.px(cx + 1, cy + 1, S_WHT)  # bright metallic specular glint!

    # Bottom row (3 balls), mid row (2 balls), apex ball (1 ball)
    for bx in (3, 7, 11):
        _ball(bx, 9)
    for bx in (5, 9):
        _ball(bx, 6)
    _ball(7, 3)

    # 2. Twin Iron-Hooped Gunpowder Kegs with Crimson Hazard Bands (`x=17..28, y=4..13`)
    for kx in (17, 23):
        cv.rect(kx, 4, kx + 5, 13, I0)
        cv.rect(kx + 1, 5, kx + 4, 12, W4)
        cv.vline(kx + 1, 5, 12, W_HI)
        cv.vline(kx + 4, 5, 12, W1)
        # Top oval barrel head (`y=4..5`)
        cv.hline(kx + 1, kx + 4, 4, W_HI)
        cv.px(kx + 2, 5, I0)  # wooden bung plug
        # Forged-iron barrel hoops (`y=6, 11`) + crimson ordnance hazard band (`y=8..9`)
        cv.hline(kx, kx + 5, 6, S_LT0)
        cv.hline(kx + 1, kx + 4, 8, R_BRT)
        cv.hline(kx + 1, kx + 4, 9, R2)
        cv.px(kx + 1, 8, G_GOLD)
        cv.hline(kx, kx + 5, 11, S_MD)

    return cv.to_overlay_image()


def author_c34_parts() -> list[Path]:
    """Generate and strictly verify all 9 `c34_*` border fortification parts (`pv=0, av=0`)."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    specs: list[tuple[str, Image.Image]] = [
        ("c34_portcullis_timber_gate_2x2.png", _make_portcullis_timber_gate_2x2()),
        ("c34_machicolation_corbel_2x1.png", _make_machicolation_corbel_2x1()),
        ("c34_roof_trebuchet_2x2.png", _make_roof_trebuchet_2x2()),
        ("c34_win_bastion_slits_2x2.png", _make_win_bastion_slits_2x2()),
        ("c34_addon_halberd_shield_rack_2x1.png", _make_addon_halberd_shield_rack_2x1()),
        ("c34_roof_signal_beacon_2x2.png", _make_roof_signal_beacon_2x2()),
        ("c34_addon_sally_port_arch_2x2.png", _make_addon_sally_port_arch_2x2()),
        ("c34_win_culverin_embrasure_2x2.png", _make_win_culverin_embrasure_2x2()),
        ("c34_addon_cannonballs_powder_2x1.png", _make_addon_cannonballs_powder_2x1()),
    ]
    return [save_verified_part(im, PARTS_DIR / fname) for fname, im in specs]


# =============================================================================
# PART B — SHARED BORDER FORTIFICATION & ROOF ASSEMBLY HELPERS
# =============================================================================

COMMON_FORT_TAGS = [
    "버들항",
    "국경요새",
    "변경요새",
    "성채",
    "요새",
    "보루",
    "성문루",
    "병영",
    "무기고",
    "beodeul",
    "border-fort",
    "fortification",
    "castle",
    "fortress",
    "bastion",
    "garrison",
]

FORT_SLABS = ("c21_slab_fort_stone_a", "c21_slab_fort_stone_b")
BASALT_SLABS = ("c21_slab_basalt_flat_a", "c21_slab_basalt_flat_b")
SLATE_SLABS = ("c11_slab_slate_a", "c11_slab_slate_b")
SHINGLE_SLABS = ("c31_roof_stone_shingle_a", "c31_roof_stone_shingle_b")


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
    """Stamp a crenellated flat-roof battlement deck (`x0..x0+w-1`, `y_north..y_north+deck_rows`)."""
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


def _flat_parapet_deck(
    x0: int,
    y_north: int,
    w: int,
    deck_rows: int,
    slab_pair: tuple[str, str] = FORT_SLABS,
    *,
    west_parapet: bool = True,
    east_parapet: bool = True,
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


def _hip_roof_span(prefix: str, x0: int, y0: int, w: int) -> list[dict[str, Any]]:
    """Stamp a unified 3-tile-high hipped roof (`sl_roof_hip`, `wt_roof`, `bg_roof`, `tc_roof_hip`)."""
    assert w >= 4
    stamps: list[dict[str, Any]] = [{"part": f"{prefix}_l", "x": x0, "y": y0}]
    mids = (f"{prefix}_mA", f"{prefix}_mB")
    for i in range(w - 4):
        stamps.append({"part": mids[i % 2], "x": x0 + 2 + i, "y": y0})
    stamps.append({"part": f"{prefix}_r", "x": x0 + w - 2, "y": y0})
    return stamps


def _basalt_steep_roof(x0: int, y0: int, w: int) -> list[dict[str, Any]]:
    """Stamp a unified 3-tile-high steep dark-basalt fortress roof (`cf_basalt_roof_*`)."""
    assert w >= 2
    stamps: list[dict[str, Any]] = [{"part": "cf_basalt_roof_l", "x": x0, "y": y0}]
    mids = ("cf_basalt_roof_mA", "cf_basalt_roof_mB")
    for i in range(1, w - 1):
        stamps.append({"part": mids[(i - 1) % 2], "x": x0 + i, "y": y0})
    stamps.append({"part": "cf_basalt_roof_r", "x": x0 + w - 1, "y": y0})
    return stamps


def _machicolation_row(x0: int, y: int, w_even: int) -> list[dict[str, Any]]:
    """Tile `c34_machicolation_corbel_2x1` across an even width `w_even`."""
    assert w_even % 2 == 0
    return [{"part": "c34_machicolation_corbel_2x1", "x": x0 + dx, "y": y} for dx in range(0, w_even, 2)]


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
# PART B — ASSEMBLE 10 GENUINELY DIVERSE BORDER FORTIFICATIONS (`cat: "castle"`)
# =============================================================================


def build_10_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # -------------------------------------------------------------------------
    # 1. `c34_frontier_toll_gatehouse` — 변경 가도 통행세 관문루 (14x10, large)
    #    Twin +1-tile forward-projecting machicolated sandstone-and-granite
    #    crenellated gate towers (`x=0..3` & `x=10..13`, baseline `y=9`) flanking
    #    a recessed road carriage arch (`x=4..9`, baseline `y=8`) sealed by our
    #    heavy timber-and-iron portcullis (`c34_portcullis_timber_gate_2x2`).
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c34_frontier_toll_gatehouse",
        "name": "변경 가도 통행세 관문루",
        "enName": "Frontier Road Toll Gatehouse",
        "description": "전방으로 1칸 돌출한 쌍둥이 사암·화강암 마시쿨리 성가퀴 문루 탑 사이로, 통행세 저울 현판과 육중한 참나무·강철 포트컬리스 마차 관문이 맞물린 변경 가도 관문루.",
        "cat": "castle",
        "interior": ["guard_room", "barracks"],
        "tags": [
            *COMMON_FORT_TAGS,
            "관문루", "통행세관문", "검문소", "성문", "포트컬리스", "변경관문", "가도관문",
            "gatehouse", "toll-gate", "portcullis", "frontier-gate", "checkpoint",
        ],
        "width": 14,
        "height": 10,
        "stamps": [
            # --- Central Recessed Road Arch & Rampart Bridge (`x=4..9`, baseline `y=8`, 1 tile north!) ---
            *_crenellated_flat_deck(4, 2, 6, 1, "sandstone", FORT_SLABS, west_parapet=False, east_parapet=False),
            _fwall("sandstone", 4, 4, 6, l_out=False, r_out=False),
            *_machicolation_row(4, 4, 6),
            _fplinth("sandstone", 4, 6, 6, l_out=False, r_out=False),
            _fplinth("sandstone", 4, 7, 6, l_out=False, r_out=False),
            {"part": "tg_arch_carriage_4x4", "x": 5, "y": 5},
            {"part": "c34_portcullis_timber_gate_2x2", "x": 6, "y": 6},
            # Vertical AO shadow seams cast by twin projecting towers onto recessed bridge!
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 4},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 6},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 7},
            {"part": "c12_ao_seam_left_1x3", "x": 9, "y": 4},
            {"part": "c12_ao_seam_left_1x3", "x": 9, "y": 6},

            # --- West Projecting Machicolated Gate Tower (`x=0..3`, baseline `y=9`, +1 tile SOUTH!) ---
            *_crenellated_flat_deck(0, 1, 4, 2, "sandstone", FORT_SLABS),
            {"part": "c21_roof_flagpole_1x2", "x": 1, "y": 0},
            {"part": "c21_roof_watch_brazier_1x1", "x": 2, "y": 2},
            _fwall("sandstone", 0, 4, 4),
            *_machicolation_row(0, 4, 4),
            _fwall("sandstone", 0, 5, 4),
            {"part": "c34_win_bastion_slits_2x2", "x": 1, "y": 5},
            {"macro": "band_span", "x": 0, "y": 7, "w": 4, "left": "tg_band_stone_l", "mids": ["tg_band_stone_m"], "right": "tg_band_stone_r"},
            _fplinth("sandstone", 0, 8, 4),
            {"part": "c23_sign_toll_scale_1x1", "x": 0, "y": 8},
            {"part": "cavity_arch_2x2", "x": 1, "y": 8},
            {"part": "addon_lantern_lit", "x": 3, "y": 8},

            # --- East Projecting Machicolated Gate Tower (`x=10..13`, baseline `y=9`, +1 tile SOUTH!) ---
            *_crenellated_flat_deck(10, 1, 4, 2, "sandstone", FORT_SLABS),
            {"part": "c21_roof_watch_brazier_1x1", "x": 11, "y": 2},
            {"part": "c21_roof_flagpole_1x2", "x": 12, "y": 0},
            _fwall("sandstone", 10, 4, 4),
            *_machicolation_row(10, 4, 4),
            _fwall("sandstone", 10, 5, 4),
            {"part": "c34_win_bastion_slits_2x2", "x": 11, "y": 5},
            {"macro": "band_span", "x": 10, "y": 7, "w": 4, "left": "tg_band_stone_l", "mids": ["tg_band_stone_m"], "right": "tg_band_stone_r"},
            _fplinth("sandstone", 10, 8, 4),
            {"part": "c09_sign_guard_crest_1x1", "x": 10, "y": 8},
            {"part": "c34_addon_halberd_shield_rack_2x1", "x": 11, "y": 9},
            {"part": "tw_win_arrow_slit_1w", "x": 13, "y": 8},
        ],
        "doorEvents": [_door_arch(1, 8)],
    })

    # -------------------------------------------------------------------------
    # 2. `c34_heavy_machicolated_keep` — 중장갑 마시쿨리 흑현무암 천수각 (12x12, large)
    #    3-tier basalt & dressed ashlar donjon (`x=4..11`, baseline `y=10`) with
    #    clean overhanging stone machicolation corbel rows + an offset +1-tile
    #    FORWARD cylindrical corner watchtower (`x=0..3`, `y=3..11`, baseline `y=11`).
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c34_heavy_machicolated_keep",
        "name": "중장갑 마시쿨리 흑현무암 천수각",
        "enName": "Heavy Machicolated Basalt Donjon Keep",
        "description": "돌출 석조 마시쿨리 투석공을 두른 3단 흑현무암·다듬돌 천수각 본성 좌측 앞으로 원통 성가퀴 감시탑이 1칸 전진 배치된 중장갑 국경 천수각.",
        "cat": "castle",
        "interior": ["great_hall", "jail"],
        "tags": [
            *COMMON_FORT_TAGS,
            "천수각", "마시쿨리", "흑현무암", "본성", "감옥탑", "중장갑성채", "망루",
            "donjon", "machicolation", "keep", "basalt-keep", "watchtower",
        ],
        "width": 12,
        "height": 12,
        "stamps": [
            # --- Dark Basalt Backing Behind Curved Cylinder Edge (`x=3, y=5..10`) ---
            {"part": "cf_wall_basalt_mA", "x": 3, "y": 5},
            {"part": "cf_wall_basalt_mA", "x": 3, "y": 7},
            {"part": "cf_wall_basalt_pmA", "x": 3, "y": 9},

            # --- Tier 3 Soaring Steep-Roofed Basalt Apex Tower (`x=5..10, y=0..4`, centered on `x=4..11`) ---
            *_basalt_steep_roof(5, 0, 6),
            _fwall("basalt", 5, 3, 6),
            *_machicolation_row(5, 3, 6),

            # --- Tier 2 Mid Machicolated Basalt Keep Deck & Hall (`x=4..11, y=4..8`, baseline `y=10`) ---
            *_crenellated_flat_deck(4, 4, 8, 1, "basalt", BASALT_SLABS, west_parapet=False, east_parapet=True),
            {"part": "c21_roof_watch_brazier_1x1", "x": 10, "y": 4},
            _fwall("basalt", 4, 6, 8, l_out=False, r_out=True),
            *_machicolation_row(4, 6, 8),
            _fwall("basalt", 4, 7, 8, l_out=False, r_out=True),
            {"part": "cf_win_basalt_2w", "x": 5, "y": 7},
            {"part": "c09_banner_shield_1x2", "x": 7, "y": 7},
            {"part": "cf_win_basalt_2w", "x": 9, "y": 7},

            # --- Tier 1 Lower Basalt Fortified Keep Base (`x=4..11, y=9..10`) ---
            _fplinth("basalt", 4, 9, 8, l_out=False, r_out=True),
            {"part": "rs_shadow_spire_seam_5h", "x": 3, "y": 6},
            {"part": "c09_win_prison_bars_2w", "x": 4, "y": 9},
            {"part": "c09_sign_jail_keys_1x1", "x": 6, "y": 9},
            {"part": "cavity_arch_2x2", "x": 7, "y": 9},
            {"part": "c34_win_bastion_slits_2x2", "x": 9, "y": 9},
            {"part": "addon_lantern_lit", "x": 11, "y": 9},

            # --- Offset +1-Tile Forward Corner Cylindrical Watchtower (`x=0..3, y=3..11`, baseline `y=11`!) ---
            {"part": "sl_tower_open_battlement", "x": 0, "y": 3},
            {"part": "c21_roof_watch_brazier_1x1", "x": 1, "y": 3},
            {"part": "sl_wall_cylinder_lancet_4w", "x": 0, "y": 7},
            {"part": "sl_tower_base_cylinder_slit_4x3", "x": 0, "y": 9},
        ],
        "doorEvents": [_door_arch(7, 9)],
    })

    # -------------------------------------------------------------------------
    # 3. `c34_artillery_ballista_bastion` — 중포·투석기 평지붕 포대 보루 (13x9, large)
    #    Featured animated GIF (`featured_gif_index=2`)!
    #    Wide 8-col flat-roof granite parapet artillery battery (`x=0..7`,
    #    baseline `y=8`) with rooftop counterweight trebuchet (`c34_roof_trebuchet_2x2`),
    #    torsion ballista (`c21_roof_ballista_2x2`), unbroken machicolations &
    #    lower culverin embrasures + 1-tile recessed basalt ammo store (`x=8..12`).
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c34_artillery_ballista_bastion",
        "name": "중포·투석기 평지붕 포대 보루",
        "enName": "Artillery, Trebuchet & Ballista Bastion",
        "description": "광활한 화강암 평지붕 포대 위에 평형추 투석기(트레뷰셋)와 대형 발리스타를 병렬 배치하고, 하부 포곽의 청동 컬버린 포문과 후퇴한 흑현무암 화약고가 맞물린 중포 보루.",
        "cat": "castle",
        "interior": ["barracks", "warehouse"],
        "tags": [
            *COMMON_FORT_TAGS,
            "포대", "투석기", "트레뷰셋", "발리스타", "대포", "컬버린", "화약고", "공성포대",
            "artillery", "trebuchet", "catapult", "ballista", "culverin", "cannon-bastion",
        ],
        "width": 13,
        "height": 9,
        "stamps": [
            # --- Recessed Right Fireproof Basalt Ammo & Powder Magazine (`x=8..12`, baseline `y=7`, 1 tile north!) ---
            *_crenellated_flat_deck(8, 1, 5, 2, "basalt", BASALT_SLABS, west_parapet=False, east_parapet=True),
            {"part": "c12_roof_cargo_hoist_2x2", "x": 10, "y": 1},
            _fwall("basalt", 8, 4, 5, l_out=False, r_out=True),
            {"part": "c09_win_prison_bars_2w", "x": 10, "y": 4},
            _fplinth("basalt", 8, 6, 5, l_out=False, r_out=True),
            {"part": "tw_win_arrow_slit_1w", "x": 9, "y": 6},
            {"part": "tw_win_arrow_slit_1w", "x": 11, "y": 6},
            {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 4},
            {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 6},
            # Stacked cannonball pyramid & banded powder kegs in sheltered south ammo bay (`x=9..10, y=8`)
            {"part": "c34_addon_cannonballs_powder_2x1", "x": 9, "y": 8},

            # --- Forward Left 8w Granite Artillery Battery (`x=0..7`, baseline `y=8`, +1 tile forward!) ---
            *_flat_parapet_deck(0, 1, 8, 2, FORT_SLABS),
            {"part": "c34_roof_trebuchet_2x2", "x": 1, "y": 1},
            {"part": "c21_roof_ballista_2x2", "x": 4, "y": 1},
            {"part": "c21_roof_watch_brazier_1x1", "x": 6, "y": 2},
            _fwall("granite", 0, 4, 8),
            *_machicolation_row(0, 4, 8),
            _fwall("granite", 0, 5, 8),
            {"part": "c34_win_culverin_embrasure_2x2", "x": 1, "y": 5},
            {"part": "c09_banner_shield_1x2", "x": 4, "y": 5},
            {"part": "c34_win_culverin_embrasure_2x2", "x": 5, "y": 5},
            _fplinth("granite", 0, 7, 8),
            {"part": "c09_sign_guard_crest_1x1", "x": 2, "y": 7},
            {"part": "cavity_arch_2x2", "x": 3, "y": 7},
            {"part": "addon_lantern_lit", "x": 5, "y": 7},
            {"part": "tw_win_arrow_slit_1w", "x": 6, "y": 7},
        ],
        "doorEvents": [_door_arch(3, 7)],
    })

    # -------------------------------------------------------------------------
    # 4. `c34_cavalry_fortified_stable` — 변경 기병대 초소·방어 마구간 (13x9, large)
    #    Stepped `026`/`038`-lineage military outpost: Forward Left 2F weathered-
    #    shingle & granite Cavalry Garrison Hall (`x=0..6`, baseline `y=8`) +
    #    1-tile recessed Right Timber-Decked Warhorse Stalls (`x=7..12`, baseline
    #    `y=7`) with hayloft door, open horse stall bay, water trough & hay bales.
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c34_cavalry_fortified_stable",
        "name": "변경 기병대 초소·방어 마구간",
        "enName": "Cavalry Outpost & Fortified Warhorse Stable",
        "description": "풍화 너와 지붕의 전방 2층 석조 기병대 본관과 1칸 뒤로 물러선 평지붕 참나무·석조 군마 마구간 익랑이 단차로 맞물리고, 앞마당에 여물통·건초더미·창방패 거치대를 갖춘 기병 초소.",
        "cat": "castle",
        "interior": ["stable", "barracks"],
        "tags": [
            *COMMON_FORT_TAGS,
            "기병대", "군마장", "마구간", "기병초소", "파발초소", "병영", "마방",
            "cavalry", "fortified-stable", "warhorse", "outpost", "stable",
        ],
        "width": 13,
        "height": 9,
        "stamps": [
            # --- Recessed Right Timber-and-Stone Warhorse Stable Wing (`x=7..12`, baseline `y=7`, 1 tile north!) ---
            *_flat_parapet_deck(
                7, 2, 6, 1,
                ("c12_roof_timber_flat_a", "c12_roof_timber_flat_b"),
                west_parapet=False,
                east_parapet=True,
            ),
            {"part": "c25_roof_hoist_beam_1x2", "x": 9, "y": 2},
            {
                "macro": "wall_span",
                "x": 7, "y": 4, "w": 6,
                "left": "wt_wall_clap2f_mA",
                "mids": ["wt_wall_clap2f_mB", "wt_wall_clap2f_mA"],
                "right": "wt_wall_clap2f_r",
            },
            {"part": "c10_win_hayloft_door_2w", "x": 9, "y": 4},
            {
                "macro": "wall_span",
                "x": 7, "y": 6, "w": 6,
                "left": "wt_wall_cobble1f_mA",
                "mids": ["wt_wall_cobble1f_mB", "wt_wall_cobble1f_mA"],
                "right": "wt_wall_cobble1f_r",
            },
            {"part": "c10_addon_open_stall_bay_3x2", "x": 8, "y": 6},
            {"part": "tw_win_arrow_slit_1w", "x": 11, "y": 6},
            {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 4},
            {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 6},
            {"part": "c10_addon_water_trough_2x1", "x": 8, "y": 8},
            {"part": "c10_addon_hay_bales_2x1", "x": 11, "y": 8},

            # --- Forward Left 2F Fortified Stone Cavalry Garrison Hall (`x=0..6`, baseline `y=8`, +1 tile forward!) ---
            *_hip_roof_span("wt_roof", 0, 1, 7),
            {"part": "wt_chimney_stone_2x2", "x": 1, "y": 0},
            {"part": "c21_roof_flagpole_1x2", "x": 5, "y": 0},
            _fwall("granite", 0, 4, 7),
            {"part": "wt_win_timber_lit_2w", "x": 1, "y": 4},
            {"part": "c09_banner_shield_1x2", "x": 3, "y": 4},
            {"part": "wt_win_timber_lit_2w", "x": 4, "y": 4},
            {"macro": "band_span", "x": 0, "y": 6, "w": 7, "left": "wt_band_l", "mids": ["wt_band_m"], "right": "wt_band_r"},
            _fplinth("granite", 0, 7, 7),
            {"part": "c34_addon_halberd_shield_rack_2x1", "x": 0, "y": 8},
            {"part": "c09_sign_guard_crest_1x1", "x": 2, "y": 7},
            {"part": "cavity_double_2x2", "x": 3, "y": 7},
            {"part": "addon_lantern_lit", "x": 5, "y": 7},
        ],
        "doorEvents": [_door_double(3, 7)],
    })

    # -------------------------------------------------------------------------
    # 5. `c34_border_beacon_tower` — 국경 봉수대 신호 망루 (5x11, medium)
    #    Tall narrow `5x11` stone watchtower: soaring `4w` (`x=0..3`, baseline
    #    `y=10`) 3-storey machicolated granite signal tower crowned with blazing
    #    `c34_roof_signal_beacon_2x2` anchored on the stone deck + 1-tile
    #    recessed stone fuel buttress (`x=4`, baseline `y=9`)!
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c34_border_beacon_tower",
        "name": "국경 봉수대 신호 망루",
        "enName": "Border Signal Beacon Watchtower",
        "description": "하늘 높이 솟은 3층 화강암 마시쿨리 망루 꼭대기에서 거대한 철제 봉수대 화염이 타오르고, 우측으로 1칸 물러선 계단 부벽이 결합된 5x11 국경 봉수탑.",
        "cat": "castle",
        "interior": ["guard_room", "storeroom"],
        "tags": [
            *COMMON_FORT_TAGS,
            "봉수대", "봉화대", "신호탑", "망루", "감시탑", "국경망루", "경계탑",
            "beacon-tower", "signal-tower", "watchtower", "watch-fire", "lookout",
        ],
        "width": 5,
        "height": 11,
        "stamps": [
            # --- Recessed 1-Wide Stone Fuel & Stair Buttress (`x=4`, `y=4..9`, baseline `y=9`, 1 tile north!) ---
            {"part": "rd_parapet_north_ne_1x1", "x": 4, "y": 4},
            {"part": "c21_slab_fort_stone_a", "x": 4, "y": 5},
            {"part": "rd_parapet_south_se_1x1", "x": 4, "y": 5},
            {"part": "cf_wall_granite_r", "x": 4, "y": 6},
            {"part": "cf_wall_granite_pr", "x": 4, "y": 8},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 6},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 8},

            # --- Forward 4-Wide Soaring Machicolated Beacon Tower (`x=0..3`, `y=1..10`, baseline `y=10`!) ---
            *_crenellated_flat_deck(0, 1, 4, 2, "granite", FORT_SLABS),
            {"part": "c34_roof_signal_beacon_2x2", "x": 1, "y": 1},
            _fwall("granite", 0, 4, 4),
            *_machicolation_row(0, 4, 4),
            _fwall("granite", 0, 5, 4),
            {"part": "c34_win_bastion_slits_2x2", "x": 1, "y": 5},
            {"macro": "band_span", "x": 0, "y": 7, "w": 4, "left": "tg_band_stone_l", "mids": ["tg_band_stone_m"], "right": "tg_band_stone_r"},
            _fwall("granite", 0, 8, 4),
            {"part": "c09_banner_shield_1x2", "x": 0, "y": 7},
            {"part": "tw_win_arrow_slit_1w", "x": 2, "y": 7},
            _fplinth("granite", 0, 9, 4),
            {"part": "c09_sign_guard_crest_1x1", "x": 0, "y": 9},
            {"part": "cavity_arch_2x2", "x": 1, "y": 9},
            {"part": "addon_lantern_lit", "x": 3, "y": 9},
        ],
        "doorEvents": [_door_arch(1, 9)],
    })

    # -------------------------------------------------------------------------
    # 6. `c34_siege_arsenal_armory` — 공성 공병창·철창 무기고 (12x9, large)
    #    Recessed Left Fortified Siege Smithy / Foundry Annex (`x=0..3`, baseline
    #    `y=7`, anchored blast furnace chimney, outdoor anvil forge & cannonball
    #    pallet) + Forward Right 8w Heavy Basalt & Brick Iron-Barred Weapon Vault
    #    (`x=4..11`, baseline `y=8`, cargo hoist, unbroken machicolation row,
    #    prison/vault iron bars & culverin gunport).
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c34_siege_arsenal_armory",
        "name": "공성 공병창·철창 무기고",
        "enName": "Siege Engineer's Arsenal & Iron-Barred Armory",
        "description": "용광로 굴뚝과 모루 화덕이 돌아가는 좌측 후퇴 병기 주조소와, 내화 흑현무암 평지붕 도르래·마시쿨리·쇠창살 무기 금고를 갖춘 우측 전진 무기고.",
        "cat": "castle",
        "interior": ["smithy", "warehouse"],
        "tags": [
            *COMMON_FORT_TAGS,
            "병기창", "무기고", "공병창", "공성공방", "대장간", "주조소", "화약고",
            "arsenal", "armory", "siege-foundry", "smithy", "weapon-vault", "munitions",
        ],
        "width": 12,
        "height": 9,
        "stamps": [
            # --- Recessed Left 4w Siege Foundry & Smithy Annex (`x=0..3`, baseline `y=7`, 1 tile north!) ---
            *_flat_parapet_deck(0, 2, 4, 2, BASALT_SLABS, west_parapet=True, east_parapet=False),
            {"part": "cg_chimney_blast_furnace", "x": 1, "y": 1},
            {"macro": "band_span", "x": 0, "y": 5, "w": 4, "left": "bg_band_l", "mids": ["bg_band_m"], "right": "bg_band_m"},
            _fplinth("basalt", 0, 6, 4, l_out=True, r_out=False),
            {"part": "c03_win_warm_hearth_2w", "x": 1, "y": 6},
            {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 5},
            {"part": "c04_addon_anvil_forge_2x2", "x": 0, "y": 7},
            {"part": "c34_addon_cannonballs_powder_2x1", "x": 2, "y": 8},

            # --- Forward Right 8w Iron-Barred Basalt & Brick Weapon Vault (`x=4..11`, baseline `y=8`, +1 tile forward!) ---
            *_crenellated_flat_deck(4, 1, 8, 1, "basalt", BASALT_SLABS),
            {"part": "c12_roof_cargo_hoist_2x2", "x": 6, "y": 0},
            {"part": "c21_roof_watch_brazier_1x1", "x": 10, "y": 1},
            {
                "macro": "wall_span",
                "x": 4, "y": 3, "w": 8,
                "left": "bg_wall_brick2f_l",
                "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
                "right": "bg_wall_brick2f_r",
            },
            *_machicolation_row(4, 3, 8),
            {
                "macro": "wall_span",
                "x": 4, "y": 4, "w": 8,
                "left": "bg_wall_brick2f_l",
                "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
                "right": "bg_wall_brick2f_r",
            },
            {"part": "c09_win_prison_bars_2w", "x": 5, "y": 4},
            {"part": "c09_banner_shield_1x2", "x": 8, "y": 4},
            {"part": "c34_win_culverin_embrasure_2x2", "x": 9, "y": 4},
            {"macro": "band_span", "x": 4, "y": 6, "w": 8, "left": "bg_band_l", "mids": ["bg_band_m"], "right": "bg_band_r"},
            _fplinth("basalt", 4, 7, 8),
            {"part": "c09_win_prison_bars_1w", "x": 5, "y": 7},
            {"part": "c14_sign_shield_sword_1x1", "x": 6, "y": 7},
            {"part": "cavity_arch_2x2", "x": 7, "y": 7},
            {"part": "addon_lantern_lit", "x": 9, "y": 7},
            {"part": "c34_addon_halberd_shield_rack_2x1", "x": 10, "y": 8},
        ],
        "doorEvents": [_door_arch(7, 7)],
    })

    # -------------------------------------------------------------------------
    # 7. `c34_river_crossing_redoubt` — 도하 수문 각형 보루 (12x10, large)
    #    Balanced 3-depth `4w + 4w + 4w` stepped river-crossing fort:
    #      - West Water-Gate Culvert Wing (`x=0..3`, baseline `y=8`) with
    #        `c34_addon_sally_port_arch_2x2` water sluice & mooring posts
    #      - Central Projecting Command Redoubt (`x=4..7`, baseline `y=9`) with
    #        rooftop garrison flagstaff, unbroken machicolations & arch portal
    #      - East Recessed Casemate Flank (`x=8..11`, baseline `y=7`) with
    #        intact 2F+1F granite walls, crosslet bastion slits & watch brazier!
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c34_river_crossing_redoubt",
        "name": "도하 수문 각형 보루",
        "enName": "River-Crossing Watergate Redoubt",
        "description": "철창 수문 아치(`c34_addon_sally_port_arch_2x2`)가 강물을 통제하는 서측 수문동, 진홍 군기가 휘날리는 중앙 전진 보루, 동측 후퇴 총안 포곽이 3단 각형으로 맞물린 도하 방어 보루.",
        "cat": "castle",
        "interior": ["guard_room", "barracks"],
        "tags": [
            *COMMON_FORT_TAGS,
            "수문보루", "도하요새", "강변보루", "나루터요새", "각형보루", "수문",
            "redoubt", "water-gate", "river-fort", "culvert", "bridgehead",
        ],
        "width": 12,
        "height": 10,
        "stamps": [
            # --- West Stepped Water-Gate Culvert Wing (`x=0..3`, baseline `y=8`, 1 tile north of center!) ---
            *_flat_parapet_deck(0, 3, 4, 1, SLATE_SLABS, west_parapet=True, east_parapet=False),
            {"part": "c21_roof_watch_brazier_1x1", "x": 1, "y": 3},
            _fwall("granite", 0, 5, 4, l_out=True, r_out=False),
            {"part": "tw_win_arrow_slit_1w", "x": 1, "y": 5},
            {"part": "tw_win_arrow_slit_1w", "x": 2, "y": 5},
            _fplinth("granite", 0, 7, 4, l_out=True, r_out=False),
            {"part": "c34_addon_sally_port_arch_2x2", "x": 1, "y": 7},
            {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 5},
            {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 6},
            {"part": "c23_addon_mooring_posts_2x1", "x": 0, "y": 9},

            # --- East Deeply Recessed Arrow-Slit Casemate Flank (`x=8..11`, baseline `y=7`, 2 tiles north!) ---
            *_crenellated_flat_deck(8, 2, 4, 1, "granite", FORT_SLABS, west_parapet=False, east_parapet=True),
            {"part": "c21_roof_watch_brazier_1x1", "x": 10, "y": 2},
            _fwall("granite", 8, 4, 4, l_out=False, r_out=True),
            _fplinth("granite", 8, 6, 4, l_out=False, r_out=True),
            {"part": "c34_win_bastion_slits_2x2", "x": 9, "y": 5},
            {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 4},
            {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 6},

            # --- Central Projecting 4w Flagstaff Command Redoubt (`x=4..7`, baseline `y=9`, +1/+2 tiles SOUTH!) ---
            *_crenellated_flat_deck(4, 1, 4, 2, "granite", FORT_SLABS),
            {"part": "c21_roof_flagpole_1x2", "x": 5, "y": 0},
            {"part": "c11_roof_hatch_1x1", "x": 6, "y": 2},
            _fwall("granite", 4, 4, 4),
            *_machicolation_row(4, 4, 4),
            _fwall("granite", 4, 5, 4),
            {"part": "cf_win_granite_2w", "x": 5, "y": 5},
            {"macro": "band_span", "x": 4, "y": 7, "w": 4, "left": "tg_band_stone_l", "mids": ["tg_band_stone_m"], "right": "tg_band_stone_r"},
            _fplinth("granite", 4, 8, 4),
            {"part": "c09_sign_guard_crest_1x1", "x": 4, "y": 8},
            {"part": "cavity_arch_2x2", "x": 5, "y": 8},
            {"part": "addon_lantern_lit", "x": 7, "y": 8},
        ],
        "doorEvents": [_door_arch(5, 8)],
    })

    # -------------------------------------------------------------------------
    # 8. `c34_garrison_barracks_courtyard` — 수비대 중정 병영·연병장 (14x11, xlarge)
    #    U-shaped `050`-lineage military compound framing a stone-paved drill
    #    courtyard (`x=4..9, y=8..10`) with mounted shield-and-halberd rack,
    #    roaring iron braziers & straw archery target; central 2-tile walk lane
    #    (`x=6..7, y=8..10`) kept 100% clear to the recessed Garrison Hall doors!
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c34_garrison_barracks_courtyard",
        "name": "수비대 중정 병영·연병장",
        "enName": "Garrison Barracks & Drill Courtyard",
        "description": "좌우로 길게 전진한 총안 병영 익랑이 판석 연병장 중정을 U자로 감싸고, 창·방패 거치대와 훈련 과녁·경비 화로 사이로 본관 대문이 열리는 수비대 대병영.",
        "cat": "castle",
        "interior": ["barracks", "great_hall"],
        "tags": [
            *COMMON_FORT_TAGS,
            "연병장", "중정병영", "수비대", "대병영", "주둔지", "훈련장", "U자건물",
            "garrison-courtyard", "barracks", "drill-yard", "military-compound", "u-plan",
        ],
        "width": 14,
        "height": 11,
        "stamps": [
            # --- Paved Stone Military Training Courtyard (`x=4..9, y=8..10`) ---
            *[
                {"part": "tc2_courtyard_floor_mA" if (cx + cy) % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": cy}
                for cy in range(8, 11)
                for cx in range(4, 10)
            ],

            # --- Recessed North 2F Garrison Command & Mess Hall (`x=0..13, y=0..7`, courtyard baseline `y=7`) ---
            *_crenellated_flat_deck(0, 1, 14, 1, "granite", FORT_SLABS),
            {"part": "c21_roof_flagpole_1x2", "x": 6, "y": 0},
            {"part": "c11_roof_skylight_2x1", "x": 4, "y": 2},
            {"part": "c11_roof_skylight_2x1", "x": 8, "y": 2},
            _fwall("granite", 0, 3, 14),
            *_machicolation_row(4, 3, 6),
            _fwall("granite", 0, 4, 14),
            {"part": "cf_win_granite_2w", "x": 4, "y": 4},
            {"part": "c09_banner_shield_1x2", "x": 6, "y": 4},
            {"part": "cf_win_granite_2w", "x": 8, "y": 4},
            _fplinth("granite", 0, 6, 14),
            {"part": "c09_sign_guard_crest_1x1", "x": 5, "y": 6},
            {"part": "cavity_double_2x2", "x": 6, "y": 6},
            {"part": "addon_lantern_lit", "x": 8, "y": 6},
            # Courtyard inner corner AO seams (`x=4` & `x=9`)
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 6},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 8},
            {"part": "c12_ao_seam_left_1x3", "x": 9, "y": 5},
            # Courtyard flanks (`x=4..5` & `x=8..9`), keeping `x=6..7` walk path 100% clear!
            {"part": "c09_addon_brazier_2x1", "x": 4, "y": 9},
            {"part": "c34_addon_halberd_shield_rack_2x1", "x": 8, "y": 9},

            # --- Projecting West Barracks Dormitory Wing (`x=0..3, y=4..10`, +3 tiles SOUTH!) ---
            *_crenellated_flat_deck(0, 4, 4, 2, "granite", FORT_SLABS),
            {"part": "c21_roof_watch_brazier_1x1", "x": 1, "y": 5},
            _fwall("granite", 0, 7, 4),
            {"part": "c34_win_bastion_slits_2x2", "x": 1, "y": 7},
            _fplinth("granite", 0, 9, 4),
            {"part": "c21_addon_archery_target_1x2", "x": 0, "y": 9},
            {"part": "cf_win_granite_2w", "x": 1, "y": 9},

            # --- Projecting East Armory & Guard Wing (`x=10..13, y=4..10`, +3 tiles SOUTH!) ---
            *_crenellated_flat_deck(10, 4, 4, 2, "granite", FORT_SLABS),
            {"part": "c21_roof_watch_brazier_1x1", "x": 12, "y": 5},
            _fwall("granite", 10, 7, 4),
            {"part": "c34_win_bastion_slits_2x2", "x": 11, "y": 7},
            _fplinth("granite", 10, 9, 4),
            {"part": "cf_win_granite_2w", "x": 11, "y": 9},
            {"part": "tw_win_arrow_slit_1w", "x": 13, "y": 9},
        ],
        "doorEvents": [_door_double(6, 6)],
    })

    # -------------------------------------------------------------------------
    # 9. `c34_mountain_pass_blockhouse` — 험준 산악 고개 석조 토치카 (7x7, medium)
    #    Compact rugged `7x7` stone bunker: Forward 5-wide armored basalt &
    #    granite casemate bunker (`x=0..4`, baseline `y=6`) with heavy iron arch
    #    door & crosslet arrow slits + 1-tile recessed stone ammo buttress
    #    (`x=5..6`, baseline `y=5`) with watch brazier & cannonball/powder pallet!
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c34_mountain_pass_blockhouse",
        "name": "험준 산악 고개 석조 토치카",
        "enName": "Mountain Pass Stone Blockhouse",
        "description": "두꺼운 흑현무암·화강암 석재와 십자 총안·철갑 아치문으로 사방을 요새화하고, 우측 단차 부벽에 봉화 화로와 포탄 화약통을 비축한 7x7 산악 고개 토치카.",
        "cat": "castle",
        "interior": ["guard_room", "storeroom"],
        "tags": [
            *COMMON_FORT_TAGS,
            "토치카", "블록하우스", "산악초소", "고개요새", "벙커", "방어초소",
            "blockhouse", "bunker", "mountain-pass", "pillbox", "strongpoint",
        ],
        "width": 7,
        "height": 7,
        "stamps": [
            # --- Recessed East Stone Ammo Buttress (`x=5..6`, baseline `y=5`, 1 tile north!) ---
            *_crenellated_flat_deck(5, 1, 2, 1, "basalt", BASALT_SLABS, west_parapet=False, east_parapet=True),
            {"part": "c21_roof_watch_brazier_1x1", "x": 5, "y": 1},
            _fwall("basalt", 5, 3, 2, l_out=False, r_out=True),
            _fplinth("basalt", 5, 4, 2, l_out=False, r_out=True),
            {"part": "tw_win_arrow_slit_1w", "x": 6, "y": 4},
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 3},
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 4},
            {"part": "c34_addon_cannonballs_powder_2x1", "x": 5, "y": 6},

            # --- Forward Main Rugged Basalt-and-Granite Blockhouse (`x=0..4`, baseline `y=6`, +1 tile forward!) ---
            *_crenellated_flat_deck(0, 0, 5, 2, "basalt", BASALT_SLABS),
            {"part": "c11_roof_hatch_1x1", "x": 2, "y": 1},
            _fwall("granite", 0, 3, 5),
            {"part": "c34_win_bastion_slits_2x2", "x": 1, "y": 3},
            {"part": "tw_win_arrow_slit_1w", "x": 3, "y": 3},
            _fplinth("basalt", 0, 5, 5),
            {"part": "c09_sign_guard_crest_1x1", "x": 1, "y": 5},
            {"part": "cavity_arch_2x2", "x": 2, "y": 5},
            {"part": "addon_lantern_lit", "x": 4, "y": 5},
        ],
        "doorEvents": [_door_arch(2, 5)],
    })

    # -------------------------------------------------------------------------
    # 10. `c34_commanders_citadel_hq` — 국경 총사령관 대성채 본부 (14x10, large)
    #     Grand `14x10` twin-wing frontier fortress:
    #       - Central +1-tile forward-projecting Machicolated Command Hall
    #         (`x=4..9, y=0..9`, baseline `y=9`) crowned with royal blue-slate
    #         hipped roof (`sl_roof_hip_*`), stained lancets & iron portal
    #       - Symmetric 1-tile recessed Crenellated Artillery Bastion Wings
    #         (`x=0..3` & `x=10..13`, baseline `y=8`) with twin standards,
    #         watch braziers, culverin gunports & halberd-shield racks!
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c34_commanders_citadel_hq",
        "name": "국경 총사령관 대성채 본부",
        "enName": "Commander's Frontier Citadel HQ",
        "description": "청석 우진각 지붕과 마시쿨리 회랑을 이고 1칸 전방으로 돌출한 중앙 총사령관 지휘 본관 양옆으로, 컬버린 포문과 진홍 군기를 갖춘 쌍둥이 성가퀴 보루 익랑이 펼쳐진 14x10 대성채 본부.",
        "cat": "castle",
        "interior": ["great_hall", "guard_room", "barracks"],
        "tags": [
            *COMMON_FORT_TAGS,
            "총사령부", "대성채", "사령관실", "변경사령부", "지휘본부", "성채본관", "원수부",
            "citadel-hq", "commanders-citadel", "frontier-fortress", "headquarters", "marshal-keep",
        ],
        "width": 14,
        "height": 10,
        "stamps": [
            # --- Recessed West & East Crenellated Artillery Bastion Wings (`x=0..3` & `x=10..13`, baseline `y=8`) ---
            *_crenellated_flat_deck(0, 2, 4, 2, "granite", FORT_SLABS, west_parapet=True, east_parapet=False),
            {"part": "c21_roof_flagpole_1x2", "x": 1, "y": 1},
            {"part": "c21_roof_watch_brazier_1x1", "x": 2, "y": 3},
            _fwall("granite", 0, 5, 4, l_out=True, r_out=False),
            {"part": "c34_win_culverin_embrasure_2x2", "x": 1, "y": 5},
            _fplinth("granite", 0, 7, 4, l_out=True, r_out=False),
            {"part": "tw_win_arrow_slit_1w", "x": 1, "y": 7},
            {"part": "c34_addon_halberd_shield_rack_2x1", "x": 1, "y": 8},
            {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 5},
            {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 6},

            *_crenellated_flat_deck(10, 2, 4, 2, "granite", FORT_SLABS, west_parapet=False, east_parapet=True),
            {"part": "c21_roof_watch_brazier_1x1", "x": 11, "y": 3},
            {"part": "c21_roof_flagpole_1x2", "x": 12, "y": 1},
            _fwall("granite", 10, 5, 4, l_out=False, r_out=True),
            {"part": "c34_win_culverin_embrasure_2x2", "x": 11, "y": 5},
            _fplinth("granite", 10, 7, 4, l_out=False, r_out=True),
            {"part": "tw_win_arrow_slit_1w", "x": 12, "y": 7},
            {"part": "c34_addon_cannonballs_powder_2x1", "x": 11, "y": 8},
            {"part": "rd_ao_seam_right_1x2", "x": 10, "y": 5},
            {"part": "rd_ao_seam_right_1x2", "x": 10, "y": 7},

            # --- Forward Central Projecting Commander's Hall (`x=4..9, y=0..9`, baseline `y=9`, +1 tile SOUTH!) ---
            *_hip_roof_span("sl_roof_hip", 4, 0, 6),
            {
                "macro": "wall_span",
                "x": 4, "y": 3, "w": 6,
                "left": "sl_wall_ashlar_l",
                "mids": ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"],
                "right": "sl_wall_ashlar_r",
            },
            *_machicolation_row(4, 3, 6),
            {
                "macro": "wall_span",
                "x": 4, "y": 5, "w": 6,
                "left": "sl_wall_ashlar_l",
                "mids": ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"],
                "right": "sl_wall_ashlar_r",
            },
            {"part": "c09_banner_shield_1x2", "x": 4, "y": 5},
            {"part": "sl_win_lancet_stained", "x": 6, "y": 5},
            {"part": "c09_banner_shield_1x2", "x": 9, "y": 5},
            {"macro": "band_span", "x": 4, "y": 7, "w": 6, "left": "sl_band_cornice_l", "mids": ["sl_band_cornice_m"], "right": "sl_band_cornice_r"},
            {
                "macro": "wall_span",
                "x": 4, "y": 8, "w": 6,
                "left": "sl_wall_plinth_l",
                "mids": ["sl_wall_plinth_m"],
                "right": "sl_wall_plinth_r",
            },
            {"part": "c07_sign_guild_crest_1x1", "x": 5, "y": 8},
            {"part": "cavity_arch_2x2", "x": 6, "y": 8},
            {"part": "addon_lantern_lit", "x": 8, "y": 8},
        ],
        "doorEvents": [_door_arch(6, 8)],
    })

    return buildings


def main() -> None:
    saved_parts = author_c34_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])
    buildings = build_10_buildings()
    pack_doc = emit_pack_outputs(
        PACK_SLUG,
        PACK_TITLE,
        OUT_DIR,
        buildings,
        lib,
        featured_gif_index=2,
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
