#!/usr/bin/env python3
"""Category 48 (`cat48_harbour_maritime_20` — 버들항 해안·부두·해양·낙도 항만 건축 20종) Builder.

Built strictly to the `building-gen-v2` 2-Layer Modular Architecture, Spatial Depth Laws (SD1–SD5),
and Anti-Prosecutor Zero-Defect Rules:
- Part A: Authors 6 brand-new crisp 16px signature harbour & maritime parts (`c48_*`) strictly
  locked to the 91-color `beodeul-city.json` palette (`pv=0`, `av=0`, `#000000=0px`, binary alpha,
  and authentic Beodeul material-tinted dark outlines):
  1. `c48_addon_lobster_traps_2x2`  — Stacked slatted oak lobster pots, cork/glass buoys & draped net (`2x2` overlay)
  2. `c48_roof_semaphore_mast_2x2`  — Mechanical harbour semaphore signal mast with twin red/white arms (`2x2` overlay)
  3. `c48_wall_tide_waterwall_2x2`  — Tide-gauge stone waterwall panel with sluice grate & high-water staff (`2x2` opaque)
  4. `c48_addon_hawser_bollard_2x1` — Cast-iron dock bollards & figure-eight coiled golden hemp hawser (`2x1` overlay)
  5. `c48_cupola_marine_beacon_2x2` — Crisp Beodeul-outlined octagonal marine-lantern Fresnel beacon cupola (`2x2` overlay)
  6. `c48_addon_fish_ice_stall_3x2` — Timber fishmonger stall counter heaped with crushed sea-ice & catch (`3x2` overlay)

- Part B: Assembles EXACTLY 20 genuinely diverse Harbour, Coastal, Maritime & Island Port buildings
  (`cat: "harbour"`), enforcing:
  - Zero blank wall/gable voids, zero overhanging roofs into empty air, zero floating wings/doors
  - Zero clipped windows or vertically cut roofs (clean tucked ridge/parapet seams + contact AO)
  - Every flat roof displays >=24px (`deck_rows >= 2`) shaded 3/4 roof deck behind front parapet
  - 100% Beodeul material-tinted dark outlines (zero foreign un-outlined gradient towers)
  - `pixelDiff=0` 2-layer compilation with hero-scaled 4-frame animated doors.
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

from building_gen.catalog100_lib import (  # noqa: E402
    BGEN_ROOT,
    UnifiedPartLibrary,
    emit_pack_outputs,
    pal_color,
    save_verified_part,
)

PACK_SLUG = "cat48_harbour_maritime_20"
PACK_TITLE = "버들항 해안·부두·해양·낙도 항만 건축 20종"
OUT_DIR = BGEN_ROOT / "catalog100" / PACK_SLUG
PARTS_DIR = OUT_DIR / "parts"

# =============================================================================
# Locked 91-Color `beodeul-city.json` Palette Tokens (zero #000000, binary alpha)
# =============================================================================

# Material-tinted dark outlines, forged iron & coastal granite-slate ramp
SHD0 = pal_color("#22150c")
I0 = pal_color("#262729")
I1 = pal_color("#37383c")
I2 = pal_color("#4b4b52")
I3 = pal_color("#5a5b62")
I_TL = pal_color("#5b6667")
I4 = pal_color("#777579")
I5 = pal_color("#797a84")
I6 = pal_color("#929391")
I7 = pal_color("#a8aaa7")
I8 = pal_color("#c4c6c3")

# Coastal Limestone / Sunlit Whitewash / Crushed Ice & Salt ramp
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

# Nautical Indigo / Cobalt / Sea-Teal / Silver Fish & Ice-Shadow ramp
B0 = pal_color("#071528")
B1 = pal_color("#201e45")
B2 = pal_color("#212d42")
B3 = pal_color("#2e2b66")
B4 = pal_color("#524cb1")
B5 = pal_color("#5650b5")
B6 = pal_color("#cbc6e5")
B7 = pal_color("#ccc7e6")
TEAL_DK = pal_color("#374243")
TEAL_HI = pal_color("#3fa2ae")

# Maritime Signal Red / Lobster Coral / Beacon Amber ramp
R_DK = pal_color("#502120")
R_DEEP = pal_color("#6b2c2b")
R_MID = pal_color("#863736")
R_SEAL = pal_color("#8a3837")
R_BRT = pal_color("#923b3a")
R_VIV = pal_color("#a40100")
R_CORAL = pal_color("#b85530")
R_FLAME = pal_color("#c87937")
R_AMBER = pal_color("#c97a33")

# Seasoned Dock Oak / Cedar Trap Slats / Hemp Hawser / Brass & Fresnel Gold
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

# Seaweed Moss & Verdigris Copper ramp
F0 = pal_color("#3f723e")
F1 = pal_color("#618c3b")
F2 = pal_color("#729c44")
F3 = pal_color("#84ab52")
F_HI = pal_color("#8bb14e")

CAT48_COMMON_TAGS = [
    "버들항",
    "항구",
    "해안",
    "부두",
    "해양",
    "포구",
    "선착장",
    "단차",
    "beodeul",
    "harbour",
    "port",
    "coastal",
    "maritime",
    "waterfront",
    "quay",
    "dockside",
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
# PART A — AUTHOR 6 NEW SIGNATURE HARBOUR & MARITIME PARTS (`c48_*`)
# =============================================================================


def _draw_lobster_pot(cv: GridCanvas, x0: int, y0: int, w: int, h: int, *, top_lit: bool) -> None:
    """Draw a 3/4 barrel-vaulted slatted oak lobster pot (`x0..x0+w-1`, `y0..y0+h-1`) with crisp dark outline."""
    x1, y1 = x0 + w - 1, y0 + h - 1
    for y in range(y0, y1 + 1):
        arch_ins = 2 if y == y0 else (1 if y == y0 + 1 else 0)
        xa, xb = x0 + arch_ins, x1 - arch_ins
        for x in range(xa, xb + 1):
            is_border = (y in (y0, y1)) or (x in (xa, xb))
            is_bow_rib = x in (xa + 1, x0 + w // 2, xb - 1)
            is_slat = (y - y0) % 2 == 1
            if is_border:
                c = W1 if (y == y1 or x == xb) else W2
            elif is_bow_rib:
                c = G_PALE if (top_lit and y <= y0 + 2) else (W_HI if x < x0 + w // 2 + 2 else W5)
            elif is_slat:
                c = W8 if (top_lit and y <= y0 + 3) else (W7 if x < x0 + w - 4 else W5)
            else:
                # Dark interior gap between wooden trap slats
                c = W2 if (x + y) % 2 == 0 else W3
            cv.px(x, y, c)
    # White netted funnel ring on right end-face (`xb-4..xb-1`, `y0+3..y1-2`)
    fx = x1 - 3
    fy = y0 + h // 2
    cv.px(fx, fy - 1, CRM)
    cv.px(fx - 1, fy, WHT)
    cv.px(fx + 1, fy, LM_MID)
    cv.px(fx, fy + 1, CRM)


def _build_addon_lobster_traps_2x2() -> Image.Image:
    """`2x2` (`32x32`) Pier stack of slatted oak lobster traps, painted buoys & draped tarred netting."""
    cv = GridCanvas(2, 2)

    # Pier ground contact shadow (`x=2..29, y=29..30`)
    cv.hline(2, 29, 29, SHD0)
    cv.hline(4, 28, 30, I0)

    # Bottom-left lobster pot (`x=2..16, y=19..28`) & Bottom-right lobster pot (`x=16..29, y=19..28`)
    _draw_lobster_pot(cv, 2, 19, 15, 10, top_lit=False)
    _draw_lobster_pot(cv, 16, 19, 14, 10, top_lit=False)

    # Upper pyramid-stacked lobster pot (`x=7..22, y=9..18`)
    _draw_lobster_pot(cv, 7, 9, 16, 10, top_lit=True)

    # Bright coral-red & white painted wooden marker buoys resting at top-left (`x=3..7, y=12..18`)
    cv.vline(5, 10, 12, G_PALE)  # buoy spindle
    for y in range(12, 18):
        ins = 1 if y in (12, 17) else 0
        for x in range(3 + ins, 8 - ins):
            if x in (3 + ins, 7 - ins) and y in (12, 17):
                c = W1
            elif y in (14, 15):
                c = WHT if x <= 5 else CRM
            else:
                c = R_FLAME if x <= 4 else (R_CORAL if x <= 6 else R_DEEP)
            cv.px(x, y, c)

    # Draped tarred-hemp gillnet cascading down right side (`x=21..29, y=11..26`) with sea-teal glass floats!
    for y in range(11, 26):
        for x in range(21, 29):
            if (x - 21) + (y - 11) < 3:
                continue
            d1 = (x + y) % 3 == 0
            d2 = (x - y) % 3 == 0
            if d1 and d2:
                cv.px(x, y, G_PALE)
            elif d1:
                cv.px(x, y, TEAL_DK if y > 18 else W4)
    # Twin blown-glass sea-teal net floats (`(23..25, 13..15)` and `(25..27, 21..23)`)
    for bx, by in ((23, 13), (25, 21)):
        cv.rect(bx, by, bx + 2, by + 2, TEAL_HI)
        cv.px(bx, by, WHT)
        cv.px(bx + 2, by + 2, TEAL_DK)

    # Bright red caught lobster claw peeking inside lower-left trap (`x=7..9, y=24..25`)!
    cv.px(7, 24, R_FLAME)
    cv.px(8, 24, R_VIV)
    cv.px(8, 25, R_CORAL)

    return cv.to_overlay_image()


def _build_roof_semaphore_mast_2x2() -> Image.Image:
    """`2x2` (`32x32`) Mechanical harbour semaphore mast with articulated red/white signal blades."""
    cv = GridCanvas(2, 2)

    # 1. Crisp Beodeul-outlined stone & iron mast-step curb on flat roof (`x=8..23, y=24..29`)
    cv.hline(9, 24, 29, I0)
    cv.rect(8, 24, 23, 28, I1)  # dark Beodeul iron/stone border
    cv.rect(9, 25, 22, 27, I6)
    cv.hline(9, 21, 25, WHT)
    cv.hline(9, 22, 27, I3)
    # Bolted oak knee-blocks gripping mast base (`x=12..19, y=21..25`)
    cv.rect(12, 21, 19, 24, W2)
    cv.rect(13, 22, 18, 24, W6)
    cv.hline(13, 17, 22, W_HI)

    # 2. Diagonal standing wire/hemp stays (`left x=5..14, y=11..25`, `right x=17..26, y=11..25`)
    for s in range(14):
        lx = 14 - (s * 9) // 14
        rx = 17 + (s * 9) // 14
        ry = 11 + s
        cv.px(lx, ry, W_HI if s % 2 == 0 else W4)
        cv.px(rx, ry, I7 if s % 2 == 0 else I3)

    # 3. Heavy Vertical Timber & Iron Semaphore Mast (`x=14..17, y=2..24`) with dark outline!
    cv.vline(14, 2, 24, W1)
    cv.vline(15, 2, 24, G_PALE)
    cv.vline(16, 2, 24, W6)
    cv.vline(17, 2, 24, W1)
    # Gleaming brass finial ball at top (`x=14..17, y=0..2`)
    cv.rect(15, 0, 16, 1, G_GOLD)
    cv.px(15, 0, WHT)

    # 4. Central Brass Chain-Wheel & Regulator Hub (`x=13..18, y=9..12`) + Lower Crank Wheel (`y=18..20`)
    cv.rect(13, 9, 18, 12, I1)
    cv.rect(14, 10, 17, 11, G_GOLD)
    cv.px(14, 10, WHT)
    cv.rect(12, 18, 15, 20, I1)
    cv.px(13, 19, G_GOLD)

    # 5. Upper-Left Angled Red-and-White Semaphore Signal Blade (`x=3..13, y=3..10`, angled up-left!)
    for step in range(11):
        bx = 13 - step
        by = 10 - (step * 7) // 11
        in_white = 4 <= step <= 7
        c_fill = WHT if in_white else R_CORAL
        c_hi = WHT if in_white else R_FLAME
        cv.px(bx, by - 1, I0)
        cv.px(bx, by, c_hi)
        cv.px(bx, by + 1, c_fill)
        cv.px(bx, by + 2, I1)
    # Paddle end-cap at `(2..3, 2..5)`
    cv.rect(2, 3, 3, 5, R_VIV)
    cv.px(2, 2, I0)

    # 6. Right Horizontal/Angled Red-and-White Semaphore Signal Blade (`x=18..29, y=6..10`, angled up-right!)
    for step in range(12):
        bx = 18 + step
        by = 10 - (step * 4) // 12
        in_white = 4 <= step <= 8
        c_fill = CRM if in_white else R_BRT
        c_hi = WHT if in_white else R_FLAME
        cv.px(bx, by - 1, I0)
        cv.px(bx, by, c_hi)
        cv.px(bx, by + 1, c_fill)
        cv.px(bx, by + 2, I1)
    cv.rect(28, 6, 29, 7, R_CORAL)

    # 7. Fluttering Nautical Cobalt-and-Gold Code Pennant below hub (`x=18..26, y=14..17`)
    for dx in range(8):
        span = max(1, 3 - dx // 3)
        for dy in range(span):
            c = G_GOLD if dx in (1, 2) else (B5 if dy == 0 else B3)
            cv.px(18 + dx, 14 + dy + (1 if dx >= 5 else 0), c)

    return cv.to_overlay_image()


def _build_wall_tide_waterwall_2x2() -> Image.Image:
    """`2x2` (`32x32`) Opaque harbourstone seawall with tide-sluice arch grate & painted tide-gauge ruler."""
    cv = GridCanvas(2, 2)

    # 1. Salt-weathered dressed harbourstone ashlar courses (`y=0..31, x=0..31`)
    for y in range(32):
        course = y // 6
        hjoint = (y % 6 == 0)
        stagger = 5 if (course % 2 == 1) else 0
        for x in range(32):
            vjoint = ((x + stagger) % 10 == 0) and not hjoint
            if y >= 27:
                # Wet intertidal seaweed/barnacle dark stone plinth (`y=27..31`)
                if y == 31:
                    c = I1
                elif (x + y) % 4 == 0 and y in (27, 28):
                    c = F0  # sea-moss waterline
                elif vjoint or y == 27:
                    c = I2
                else:
                    c = I3 if (x + y) % 2 == 0 else TEAL_DK
            elif hjoint or vjoint:
                c = I3 if y > 18 else LM_DK
            elif (y % 6) == 1:
                c = LM_PALE if (x + course) % 3 != 0 else I8
            else:
                tex = (x * 3 + y * 5) % 5
                c = I7 if tex in (0, 1) else (LM_SHD if tex == 2 else (I6 if tex == 3 else LM_MID))
            cv.px(x, y, c)

    # Crisp dark Beodeul top shadow line under cornice & bottom ground line
    cv.hline(0, 31, 0, I2)
    cv.hline(0, 31, 31, I0)

    # 2. Left (`x=4..17, y=12..29`): Recessed Arched Stone Tide-Sluice Culvert with Forged Iron Grate!
    cx_arch = 10.5
    for y in range(12, 30):
        for x in range(4, 18):
            if y < 18:
                d = math.hypot(x - cx_arch, (y - 18) * 1.05)
                in_arch = d <= 6.5
                is_voussoir = 4.8 <= d <= 6.5
            else:
                in_arch = 4 <= x <= 17
                is_voussoir = x in (4, 5, 16, 17)
            if not in_arch:
                continue
            if is_voussoir:
                c = WHT if (x < 10 and y < 22) else (I7 if x < 14 else I3)
                if y == 12 or x in (4, 17):
                    c = I2
            else:
                # Deep sea-water culvert interior (`y=24..29` shimmering teal water, `y=14..23` iron grate!)
                is_bar = (x in (8, 11, 14)) or (y in (18, 22))
                if is_bar and y <= 26:
                    c = I6 if x == 8 and y < 22 else I1
                elif y >= 25:
                    c = TEAL_HI if (y == 26 and x in (9, 10, 12)) else (B3 if y == 25 else B1)
                else:
                    c = B0 if y < 20 else B2
            cv.px(x, y, c)

    # 3. Right (`x=21..27, y=3..29`): Painted White-and-Cobalt Enamel Tide-Gauge Staff Ruler!
    # Recessed dark iron mounting frame (`x=21..27, y=3..29`)
    cv.rect(21, 3, 27, 29, I1)
    # Brass tide-bell cap at top (`x=22..26, y=3..4`)
    cv.hline(22, 26, 3, G_PALE)
    cv.hline(22, 26, 4, G_GOLD)
    for y in range(5, 29):
        band = (y - 5) // 2
        if y in (8, 9):
            # Red storm-surge high-water warning mark!
            cv.hline(22, 26, y, R_VIV if y == 8 else R_CORAL)
            cv.px(22, y, R_FLAME)
        elif band % 2 == 0:
            cv.hline(22, 26, y, WHT)
            cv.px(25, y, B3)  # graduation tick
            cv.px(26, y, CRM)
        else:
            cv.hline(22, 26, y, B4 if y < 21 else TEAL_HI)
            cv.px(22, y, B6)

    return cv.to_opaque_image()


def _build_addon_hawser_bollard_2x1() -> Image.Image:
    """`2x1` (`32x16`) Cast-iron T-horn dock bollards & figure-eight coiled golden hemp hawser."""
    cv = GridCanvas(2, 1)

    # Heavy dock timber curb & ground shadow (`x=1..30, y=12..15`)
    cv.hline(1, 30, 14, SHD0)
    cv.hline(2, 29, 15, I0)
    cv.rect(2, 11, 29, 13, W2)
    cv.hline(3, 28, 11, W7)
    cv.hline(3, 28, 12, W4)

    # Twin Cast-Iron T-Horn Harbour Bollards (`x=5..10` and `x=15..20`, `y=3..11`) with dark iron outline!
    for bx in (5, 15):
        # Bolted base flange (`bx..bx+5, y=9..11`)
        cv.rect(bx, 9, bx + 5, 11, I1)
        cv.hline(bx + 1, bx + 4, 9, I5)
        # Cylindrical iron post (`bx+1..bx+4, y=4..9`)
        cv.rect(bx + 1, 4, bx + 4, 9, I1)
        cv.vline(bx + 2, 4, 9, I7)
        cv.vline(bx + 3, 4, 9, I3)
        # Projecting T-horns (`bx-1..bx+6, y=4..6`) + sunlit domed cap (`bx+1..bx+4, y=2..3`)
        cv.rect(bx - 1, 4, bx + 6, 6, I1)
        cv.hline(bx, bx + 5, 5, I6)
        cv.px(bx, 4, I8)
        cv.rect(bx + 1, 2, bx + 4, 3, I1)
        cv.hline(bx + 2, bx + 3, 2, WHT)
        cv.hline(bx + 2, bx + 3, 3, I7)

    # Figure-Eight Golden Hemp Ship Hawser lashed across both bollards (`x=5..20, y=6..9`)!
    for y, col_a, col_b in ((6, G_PALE, W_HI), (7, W_HI, W7), (8, W6, W3)):
        cv.hline(5, 20, y, col_a if y == 6 else col_b)
    cv.px(12, 6, W2)  # crisp figure-eight crossover notch
    cv.px(13, 8, W2)
    cv.px(11, 7, G_PALE)
    cv.px(14, 7, G_PALE)

    # Thick Flemish-coiled spare hawser mat on right (`x=21..30, y=6..13`)
    rcx, rcy = 25.5, 9.8
    for y in range(6, 14):
        for x in range(21, 31):
            d = math.hypot((x - rcx) * 0.85, (y - rcy) * 1.25)
            if 3.6 < d <= 4.4:
                cv.px(x, y, W1)
            elif d <= 3.6:
                if d < 1.0:
                    cv.px(x, y, W1)
                elif int(round(d * 1.8)) % 2 == 0:
                    cv.px(x, y, G_PALE if x < 26 else W_HI)
                else:
                    cv.px(x, y, W7 if x < 26 else W4)

    return cv.to_overlay_image()


def _build_cupola_marine_beacon_2x2() -> Image.Image:
    """`2x2` (`32x32`) Crisp Beodeul-outlined octagonal Fresnel marine-lantern beacon cupola."""
    cv = GridCanvas(2, 2)

    # 1. Moulded Stone & Iron Gallery Base (`x=4..27, y=22..29`) with crisp dark Beodeul outline!
    cv.hline(5, 27, 29, I0)
    cv.rect(4, 23, 27, 28, I1)
    cv.rect(5, 24, 26, 27, LM_PALE)
    cv.hline(5, 25, 24, WHT)
    cv.hline(5, 26, 27, LM_DK)
    # Wrought-iron railed walkway gallery around lantern room (`x=3..28, y=19..23`)
    cv.hline(3, 28, 19, I1)
    cv.hline(4, 27, 20, I7)
    for rx in range(4, 28, 3):
        cv.vline(rx, 19, 23, I1)
    cv.hline(3, 28, 23, I0)

    # 2. Octagonal Glazed Iron Lantern Room (`x=6..25, y=10..22`) — Glowing Golden Fresnel Lens!
    cv.rect(6, 10, 25, 22, I0)  # dark iron astragal frame
    for y in range(11, 22):
        for x in range(7, 25):
            # Vertical iron glazing bars at `x=10, 15, 16, 21`
            if x in (10, 21):
                c = I2
            elif x in (15, 16) and y in (11, 21):
                c = I2
            else:
                # Concentric bullseye Fresnel lens rings centered at `(15.5, 16.0)`!
                d = math.hypot((x - 15.5) * 0.9, (y - 16.0) * 1.05)
                if d <= 2.4:
                    c = WHT
                elif d <= 4.3:
                    c = G_PALE if (x + y) % 2 == 0 else G_GOLD
                elif d <= 6.2:
                    c = G_GOLD if y < 19 else R_AMBER
                else:
                    # Deep sea-sky reflection in outer glass corners
                    c = TEAL_HI if x < 12 else B3
            cv.px(x, y, c)

    # 3. Verdigris-Copper Octagonal Dome Cap (`x=5..26, y=3..10`) with crisp dark Beodeul outline!
    for y in range(4, 11):
        t = (y - 4) / 6.0
        half_w = 2.5 + t * 8.2
        xl, xr = int(round(15.5 - half_w)), int(round(15.5 + half_w))
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y == 4:
                c = I1 if x == xr else TEAL_DK  # crisp dark Beodeul copper outline!
            elif y == 10:
                c = G_PALE if x < 16 else W7  # brass cornice drip ring
            elif x <= xl + 2:
                c = F_HI if (x + y) % 2 == 0 else F3
            elif x <= 16:
                c = F2
            elif x <= xr - 2:
                c = F1
            else:
                c = F0
            cv.px(x, y, c)

    # 4. Brass Ventilator Ball & Lightning Finial (`x=14..17, y=0..4`)
    cv.rect(14, 2, 17, 3, W2)
    cv.px(15, 2, WHT)
    cv.px(16, 2, G_GOLD)
    cv.px(15, 3, G_GOLD)
    cv.vline(15, 0, 1, G_PALE)
    cv.vline(16, 0, 1, I1)

    return cv.to_overlay_image()


def _build_addon_fish_ice_stall_3x2() -> Image.Image:
    """`3x2` (`48x32`) Dockside timber fishmonger counter heaped with crushed sea-ice, fish & scale."""
    cv = GridCanvas(3, 2)

    # Ground contact shadow (`x=2..45, y=29..30`)
    cv.hline(2, 45, 29, SHD0)
    cv.hline(3, 44, 30, I0)

    # 1. Top Striped Nautical Blue-and-White Stall Canopy Valence (`x=2..45, y=2..8`) + Corner Posts
    for y in range(2, 9):
        ins = 1 if y == 2 else 0
        for x in range(2 + ins, 46 - ins):
            if x in (2 + ins, 45 - ins) or y == 2:
                c = B1
            elif y == 8:
                # Scalloped awning fringe!
                if (x // 3) % 2 == 0:
                    c = B2
                else:
                    continue
            else:
                stripe = ((x - 2) // 3) % 2 == 0
                if stripe:
                    c = B5 if y <= 4 else (B4 if y <= 6 else B3)
                else:
                    c = WHT if y <= 5 else CRM
            cv.px(x, y, c)

    # Left & Right seasoned-oak stall posts (`x=3..4` and `x=43..44`, `y=8..28`)
    for y in range(8, 29):
        cv.px(3, y, W1)
        cv.px(4, y, W_HI)
        cv.px(5, y, W4)
        cv.px(42, y, W6)
        cv.px(43, y, W3)
        cv.px(44, y, W1)

    # Hanging Brass Pan Weighing Scale under left awning (`x=9..13, y=8..14`)
    cv.vline(11, 8, 11, G_PALE)
    cv.hline(9, 13, 12, G_GOLD)
    cv.hline(9, 13, 13, W6)
    cv.px(10, 12, WHT)

    # 2. Slanted Seasoned-Oak Fishmonger Ice-Bed Tray (`x=2..45, y=15..22`) + Panelled Counter Front (`y=22..28`)
    cv.rect(2, 15, 45, 28, W1)  # crisp dark oak outer border
    # Crushed Sparkling Sea-Ice Bed (`x=4..43, y=16..21`)!
    for y in range(16, 22):
        for x in range(4, 44):
            ice_tex = (x * 5 + y * 3) % 6
            c = WHT if ice_tex in (0, 1, 2) else (B6 if ice_tex in (3, 4) else CRM)
            cv.px(x, y, c)
    # Wooden tray Divider Ribs (`x=17, 31`)
    cv.vline(17, 16, 21, W5)
    cv.vline(31, 16, 21, W5)

    # Fresh Catch Arranged on Crushed Ice:
    # Bay 1 (`x=6..15`): 2 Glistening Silver-Blue Mackerel/Cod
    for fy, fx in ((17, 6), (19, 8)):
        cv.hline(fx, fx + 6, fy, B4)
        cv.hline(fx + 1, fx + 5, fy + 1, B6)
        cv.px(fx + 2, fy, WHT)
        cv.px(fx + 7, fy, B2)
    # Bay 2 (`x=19..29`): Prized Red Sea-Bream / Coral Snapper!
    for fy, fx in ((17, 19), (19, 21)):
        cv.hline(fx, fx + 6, fy, R_CORAL)
        cv.hline(fx + 1, fx + 5, fy + 1, R_FLAME)
        cv.px(fx + 2, fy, LM_PALE)
        cv.px(fx + 7, fy, R_DEEP)
    # Bay 3 (`x=33..42`): Oysters, Clams & Red Harbour Crabs on Ice!
    for ox, oy in ((34, 17), (37, 18), (40, 17), (35, 20), (39, 20)):
        cv.px(ox, oy, I3)
        cv.px(ox + 1, oy, LM_PALE)
    cv.rect(36, 16, 38, 17, R_VIV)
    cv.px(37, 16, R_FLAME)

    # Front oak counter rim (`y=22`) & vertical tongue-and-groove counter front (`y=23..28`)
    cv.hline(3, 44, 22, G_PALE)
    for y in range(23, 28):
        for x in range(3, 45):
            plank = (x % 4 == 0)
            cv.px(x, y, W2 if plank else (W7 if y == 23 else (W6 if x < 28 else W4)))

    # Wooden brine bucket beside counter (`x=37..42, y=24..29`)
    cv.rect(37, 24, 42, 28, W2)
    cv.rect(38, 25, 41, 27, W7)
    cv.hline(38, 41, 24, TEAL_HI)
    cv.hline(37, 42, 26, I5)

    return cv.to_overlay_image()


def author_c48_parts() -> list[Path]:
    """Generate and strictly verify all 6 `c48_*` harbour & maritime signature parts."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    authored = [
        ("c48_addon_lobster_traps_2x2.png", _build_addon_lobster_traps_2x2(), True),
        ("c48_roof_semaphore_mast_2x2.png", _build_roof_semaphore_mast_2x2(), True),
        ("c48_wall_tide_waterwall_2x2.png", _build_wall_tide_waterwall_2x2(), True),
        ("c48_addon_hawser_bollard_2x1.png", _build_addon_hawser_bollard_2x1(), True),
        ("c48_cupola_marine_beacon_2x2.png", _build_cupola_marine_beacon_2x2(), True),
        ("c48_addon_fish_ice_stall_3x2.png", _build_addon_fish_ice_stall_3x2(), True),
    ]
    saved: list[Path] = []
    for fname, im, chk_dark in authored:
        saved.append(save_verified_part(im, PARTS_DIR / fname, check_dark0=chk_dark))
    return saved


# =============================================================================
# PART B — ASSEMBLE EXACTLY 20 DIVERSE HARBOUR, COASTAL & MARITIME BUILDINGS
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
    """Stamp a stone-parapet flat-roof volume (`x0 .. x0+w-1`, `y_north .. y_north+deck_rows`).

    Anti-Prosecutor Rule 5: `deck_rows >= 2` ALWAYS so >=24px of shaded 3/4 roof deck is visible!
    """
    assert w >= 3 and deck_rows >= 2, f"Flat roof must have w>=3 and deck_rows>=2 (got w={w}, deck_rows={deck_rows})"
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
    """Stamp a sculpted white-marble balustrade flat-roof volume (`deck_rows >= 2` enforced)."""
    assert w >= 3 and deck_rows >= 2, f"Marble flat roof must have w>=3 and deck_rows>=2 (got {w}, {deck_rows})"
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


def _single_door(x: int, y: int) -> dict[str, Any]:
    return {
        "x": x, "y": y, "w": 1, "h": 2,
        "cavity": "cavity_single_1x2",
        "doorClosed": "door_oak_single_f0",
        "doorStrip": "door_oak_single_strip",
    }


def _double_door(x: int, y: int) -> dict[str, Any]:
    return {
        "x": x, "y": y, "w": 2, "h": 2,
        "cavity": "cavity_double_2x2",
        "doorClosed": "door_tavern_double_f0",
        "doorStrip": "door_tavern_double_strip",
    }


def _arch_iron_door(x: int, y: int, *, cavity: str = "cavity_arch_2x2") -> dict[str, Any]:
    return {
        "x": x, "y": y, "w": 2, "h": 2,
        "cavity": cavity,
        "doorClosed": "door_arch_iron_f0",
        "doorStrip": "door_arch_iron_strip",
    }


def build_20_harbour_maritime_buildings() -> list[dict[str, Any]]:
    timber_tiles = ["c12_roof_timber_flat_a", "c12_roof_timber_flat_b"]
    whitewash_tiles = ["c18_slab_whitewash_a", "c18_slab_whitewash_b"]
    slate_tiles = ["c11_slab_slate_a", "c11_slab_slate_b"]
    copper_tiles = ["c12_roof_copper_flat_a", "c12_roof_copper_flat_b"]
    flemish_brick_tiles = ["c23_slab_flemish_brick_a", "c23_slab_flemish_brick_b"]
    marble_tiles = ["c19_slab_marble_coffer_1x1", "c20_slab_marble_a", "c20_slab_marble_b"]
    seawall_granite_tiles = ["c35_slab_seawall_granite_a", "c21_slab_fort_stone_a", "c21_slab_fort_stone_b"]
    basalt_tiles = ["c21_slab_basalt_flat_a", "c21_slab_basalt_flat_b"]

    buildings: list[dict[str, Any]] = []

    # =========================================================================
    # 01. `c48_fishermans_net_shack` — 소형 통발 어부 그물막 오두막
    #     Compact 6x6 Fisherman's Net Shack (`6x6`, small, 1 door)
    # =========================================================================
    buildings.append({
        "id": "c48_fishermans_net_shack",
        "name": "소형 통발 어부 그물막 오두막",
        "enName": "Compact 6x6 Fisherman's Net Shack",
        "description": "비바람에 그을린 삼나무 너와지붕과 조약돌 담벼락 옆으로 나무 가재 통발 더미와 유리 부표 그물이 기대어 놓인 6×6 소형 어부 살림집 겸 작업 막사.",
        "cat": "harbour",
        "interior": ["fisher", "house"],
        "tags": [
            *CAT48_COMMON_TAGS,
            "어부오두막", "그물막", "통발", "어촌민가", "소형주택", "어부", "민가",
            "fisherman-shack", "net-shack", "lobster-traps", "cottage", "fisher", "house",
        ],
        "width": 6,
        "height": 6,
        "stamps": [
            {
                "macro": "ridge_span",
                "x": 0, "y": 0, "w": 6,
                "left": "wt_roof_l",
                "mids": ["wt_roof_mA", "wt_roof_mB"],
                "right": "wt_roof_r",
            },
            {"part": "mc_chimney_1x2", "x": 1, "y": 0},
            {"part": "lf_dormer_pointed_2w", "x": 3, "y": 0},
            {
                "macro": "band_span",
                "x": 0, "y": 3, "w": 6,
                "left": "wt_band_l",
                "mids": ["wt_band_m"],
                "right": "wt_band_r",
            },
            {
                "macro": "wall_span",
                "x": 0, "y": 4, "w": 6,
                "left": "wt_wall_cobble1f_l",
                "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
                "right": "wt_wall_cobble1f_r",
            },
            {"part": "c06_sign_fish_1x1", "x": 0, "y": 4},
            {"part": "cavity_single_1x2", "x": 1, "y": 4},
            {"part": "wt_win_net_shutter_2w", "x": 2, "y": 4},
            {"part": "c48_addon_lobster_traps_2x2", "x": 4, "y": 4},
        ],
        "doorEvents": [_single_door(1, 4)],
    })

    # =========================================================================
    # 02. `c48_elevated_timber_net_loft` — 외부 계단 고상식 그물 건조 다락방
    #     Elevated Timber Net-Loft (`11x8`, large, 1 door)
    #     - Left external timber stair (`tg_ext_stair_left_3x5`) ascending to 2F clapboard loft (`x=2..6, y=0..7`)
    #     - Recessed Right (`-1` tile N, `y=2..6`) timber-deck net-drying annex (`x=6..10`) + pier apron!
    # =========================================================================
    buildings.append({
        "id": "c48_elevated_timber_net_loft",
        "name": "외부 계단 고상식 그물 건조 다락방",
        "enName": "Elevated Timber Net-Loft",
        "description": "측면 외부 나무 계단을 따라 오르는 2층 비늘판자 그물 건조 다락과 도르래 들보, 조위 눈금 해벽 기단 옆으로 그물 걸이 평지붕 별채가 단차진 어구 건조소.",
        "cat": "harbour",
        "interior": ["fisher", "warehouse"],
        "tags": [
            *CAT48_COMMON_TAGS,
            "그물다락", "어구창고", "외부계단", "건조장", "고상식", "어부", "창고",
            "net-loft", "elevated-loft", "fishing-nets", "outside-stair", "fisher", "warehouse",
        ],
        "width": 11,
        "height": 8,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 6, "y": 3},
            {"part": "bg_wall_slate1f_mA", "x": 6, "y": 5},
            # --- Recessed Right 5w Timber Flat-Roof Net Annex (`x=6..10, y=1..6`, baseline `y=6` = -1 tile N!) ---
            *_flat_parapet_deck(6, 1, 5, 2, timber_tiles, west_parapet=False),
            {"part": "c11_roof_hatch_1x1", "x": 8, "y": 2},
            {
                "macro": "band_span",
                "x": 6, "y": 4, "w": 5,
                "left": "wt_band_m",
                "mids": ["wt_band_m"],
                "right": "wt_band_r",
            },
            {
                "macro": "wall_span",
                "x": 6, "y": 5, "w": 5,
                "left": "wt_wall_cobble1f_mA",
                "mids": ["wt_wall_cobble1f_mB", "wt_wall_cobble1f_mA"],
                "right": "wt_wall_cobble1f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 3},
            {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 5},
            {"part": "wt_win_net_shutter_2w", "x": 7, "y": 5},
            {"part": "c06_addon_fishing_nets_2x2", "x": 9, "y": 6},
            {"part": "c48_addon_hawser_bollard_2x1", "x": 7, "y": 7},

            # --- Forward Left 5w 2-Story Timber Net-Loft (`x=2..6, y=0..7`) + Left Stair (`x=0..2, y=3..7`) ---
            {
                "macro": "ridge_span",
                "x": 2, "y": 0, "w": 5,
                "left": "wt_roof_l",
                "mids": ["wt_roof_mB"],
                "right": "wt_roof_r",
            },
            {"part": "c25_roof_hoist_beam_1x2", "x": 5, "y": 1},
            {
                "macro": "wall_span",
                "x": 2, "y": 3, "w": 5,
                "left": "wt_wall_clap2f_l",
                "mids": ["wt_wall_clap2f_mA", "wt_wall_clap2f_mB"],
                "right": "wt_wall_clap2f_r",
            },
            {"part": "c06_win_porthole_1w", "x": 3, "y": 3},
            {"part": "c10_win_hayloft_door_2w", "x": 4, "y": 3},
            {
                "macro": "band_span",
                "x": 2, "y": 5, "w": 5,
                "left": "wt_band_l",
                "mids": ["wt_band_m"],
                "right": "wt_band_r",
            },
            {
                "macro": "wall_span",
                "x": 2, "y": 6, "w": 5,
                "left": "wt_wall_cobble1f_l",
                "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
                "right": "wt_wall_cobble1f_r",
            },
            {"part": "c48_wall_tide_waterwall_2x2", "x": 3, "y": 6},
            {"part": "tg_ext_stair_left_3x5", "x": 0, "y": 3},
            {"part": "cavity_single_1x2", "x": 5, "y": 6},
            {"part": "addon_lantern_lit", "x": 6, "y": 6},
        ],
        "doorEvents": [_single_door(5, 6)],
    })

    # =========================================================================
    # 03. `c48_double_slipway_boathouse` — 쌍둥이 수문 정박소·보트하우스
    #     Double-Slipway Boathouse (`13x9`, large, 1 door)
    #     - Forward Left 8w Twin-Arch Water-Slipway Boathouse (`x=0..7, y=0..8`, baseline `y=8`)
    #     - Recessed Right 5w Skiff Repair Slipway Shed (`x=7..12, y=2..7`, baseline `y=7` = -1 tile N!)
    # =========================================================================
    buildings.append({
        "id": "c48_double_slipway_boathouse",
        "name": "쌍둥이 수문 정박소·보트하우스",
        "enName": "Double-Slipway Boathouse",
        "description": "두 척의 연안 단정이 나란히 드나드는 쌍둥이 석조 수문 아치와 2층 선구 다락을 갖춘 보트하우스 본동 옆으로, 뒤집힌 목선 선체와 계류 볼라드가 놓인 수리 헛간이 이어진 정박소.",
        "cat": "harbour",
        "interior": ["warehouse", "fisher", "workshop"],
        "tags": [
            *CAT48_COMMON_TAGS,
            "보트하우스", "선박정박소", "쌍둥이수문", "단정창고", "나룻배", "수리소", "창고", "어부", "공방",
            "boathouse", "double-slipway", "boat-slip", "skiff", "water-arch", "warehouse", "fisher", "workshop",
        ],
        "width": 13,
        "height": 9,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 7, "y": 4},
            {"part": "bg_wall_slate1f_mA", "x": 7, "y": 6},
            # --- Recessed Right 5w Skiff Repair Shed (`x=7..12, y=1..6`, baseline `y=6` = -2 tiles N!) ---
            *_flat_parapet_deck(7, 1, 6, 2, slate_tiles, west_parapet=False),
            {"part": "c23_roof_gondola_hoist_2x1", "x": 9, "y": 3},
            *_slate_eave_span(8, 4, 5, right_cap=True),
            {
                "macro": "wall_span",
                "x": 7, "y": 5, "w": 6,
                "left": "ge_wall_plinth_m",
                "mids": ["ge_wall_plinth_m"],
                "right": "ge_wall_plinth_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 3},
            {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 5},
            {"part": "wt_win_timber_lit_2w", "x": 9, "y": 5},
            {"part": "c18_addon_buoy_ropes_1x2", "x": 12, "y": 5},
            {"part": "c06_addon_boat_hull_3x2", "x": 9, "y": 7},

            # --- Forward Left 8w 2-Story Twin-Arch Boathouse (`x=0..7, y=0..8`, baseline `y=8`!) ---
            {
                "macro": "ridge_span",
                "x": 0, "y": 1, "w": 8,
                "left": "tc_roof_hip_l",
                "mids": ["tc_roof_hip_mA", "tc_roof_hip_mB"],
                "right": "tc_roof_hip_r",
            },
            {"part": "ci_crown_weathervane_2x2", "x": 3, "y": 0},
            {"part": "ci_dormer_terracotta_2x2", "x": 5, "y": 1},
            {
                "macro": "wall_span",
                "x": 0, "y": 4, "w": 8,
                "left": "tc_wall_timber2f_l",
                "mids": ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB"],
                "right": "tc_wall_timber2f_r",
            },
            {"part": "tc_win_twin_post_lit_2w", "x": 1, "y": 4},
            {"part": "c10_win_hayloft_door_2w", "x": 3, "y": 4},
            {"part": "tc_win_twin_post_day_2w", "x": 5, "y": 4},
            {
                "macro": "band_span",
                "x": 0, "y": 6, "w": 8,
                "left": "tc_band_oak_l",
                "mids": ["tc_band_oak_m"],
                "right": "tc_band_oak_r",
            },
            {
                "macro": "wall_span",
                "x": 0, "y": 7, "w": 8,
                "left": "ge_wall_plinth_l",
                "mids": ["ge_wall_plinth_m"],
                "right": "ge_wall_plinth_r",
            },
            # Twin water-slipway arches (`x=1..2` & `x=3..4`) + Boathouse double door (`x=5..6`)!
            {"part": "c23_canal_arch_plinth_2x2", "x": 1, "y": 7},
            {"part": "c23_canal_arch_plinth_2x2", "x": 3, "y": 7},
            {"part": "cavity_double_2x2", "x": 5, "y": 7},
            {"part": "c18_sign_helm_1x1", "x": 7, "y": 7},
            {"part": "c22_addon_ferry_oars_2x1", "x": 7, "y": 8},
        ],
        "doorEvents": [_double_door(5, 7)],
    })

    # =========================================================================
    # 04. `c48_harbourmasters_customs_shed` — 항만장 세관·화물 계량 청사
    #     Harbourmaster's Customs Shed (`13x9`, large, 1 door)
    #     - Forward Left 8w Stepped-Brick & Customs-Hoist Portal Hall (`x=0..7, y=0..8`)
    #     - Recessed Right 5w Flat-Roof Bonded Weighing Shed (`x=7..12, y=1..7`, baseline `y=7`)
    # =========================================================================
    buildings.append({
        "id": "c48_harbourmasters_customs_shed",
        "name": "항만장 세관·화물 계량 청사",
        "enName": "Harbourmaster's Customs Shed",
        "description": "계단식 적벽돌 박공과 석조 도르래 화물 아치문·관세 저울 현판을 갖춘 항만 세관 본관 옆으로, 옥상 지브 크레인과 통관 화물 상자가 쌓인 계량 헛간이 단차진 부두 세관.",
        "cat": "harbour",
        "interior": ["warehouse", "waiting_room", "guard_room"],
        "tags": [
            *CAT48_COMMON_TAGS,
            "항만청", "세관", "해관", "통관소", "계량소", "보세창고", "창고", "대합실", "경비실",
            "harbourmaster", "customs-shed", "customs-house", "toll-scale", "bonded-shed", "warehouse", "waiting-room", "guard-room",
        ],
        "width": 13,
        "height": 9,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 7, "y": 4},
            {"part": "bg_wall_slate1f_mA", "x": 7, "y": 6},
            # --- Recessed Right 5w Flat-Roof Bonded Weighing Shed (`x=7..12, y=1..7`, baseline `y=7`!) ---
            *_flat_parapet_deck(7, 2, 6, 2, slate_tiles, west_parapet=False),
            {"part": "c12_roof_cargo_hoist_2x2", "x": 9, "y": 1},
            *_slate_eave_span(8, 5, 5, right_cap=True),
            {
                "macro": "wall_span",
                "x": 7, "y": 6, "w": 6,
                "left": "bg_wall_slate1f_mA",
                "mids": ["bg_wall_slate1f_mB", "bg_wall_slate1f_mA"],
                "right": "bg_wall_slate1f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 4},
            {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 6},
            {"part": "cf_win_granite_2w", "x": 9, "y": 6},
            {"part": "c07_sign_bank_coins_1x1", "x": 11, "y": 6},
            {"part": "c02_addon_goods_crates_2x1", "x": 8, "y": 8},
            {"part": "c18_addon_salt_barrels_2x1", "x": 10, "y": 8},

            # --- Forward Left 8w Stepped-Brick Customs Hall (`x=0..7, y=0..8`, baseline `y=8`!) ---
            {
                "macro": "ridge_span",
                "x": 0, "y": 1, "w": 8,
                "left": "bg_roof_l",
                "mids": ["bg_roof_mA"],
                "right": "bg_roof_r",
            },
            {"part": "bg_chimney_2x2", "x": 0, "y": 0},
            {"part": "bg_stepped_gable_4w", "x": 2, "y": 1},
            {
                "macro": "wall_span",
                "x": 0, "y": 4, "w": 8,
                "left": "bg_wall_brick2f_l",
                "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
                "right": "bg_wall_brick2f_r",
            },
            {"part": "bg_win_merchant_1w", "x": 1, "y": 4},
            {"part": "bg_win_arch_lit_2w", "x": 3, "y": 4},
            {"part": "bg_win_arch_lit_2w", "x": 5, "y": 4},
            {
                "macro": "band_span",
                "x": 0, "y": 6, "w": 8,
                "left": "bg_band_l",
                "mids": ["bg_band_m"],
                "right": "bg_band_r",
            },
            {
                "macro": "wall_span",
                "x": 0, "y": 7, "w": 8,
                "left": "bg_wall_slate1f_l",
                "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
                "right": "bg_wall_slate1f_r",
            },
            {"part": "c23_sign_toll_scale_1x1", "x": 1, "y": 7},
            {"part": "tc_portal_customs_hoist", "x": 2, "y": 6},
            {"part": "cavity_arch_2x2", "x": 3, "y": 7},
            {"part": "c06_sign_anchor_1x1", "x": 6, "y": 7},
            {"part": "c48_addon_hawser_bollard_2x1", "x": 0, "y": 8},
        ],
        "doorEvents": [_arch_iron_door(3, 7)],
    })

    # =========================================================================
    # 05. `c48_stone_square_lighthouse` — 해안 사각 석조 등대·등명관사
    #     Stone Square Coastal Lighthouse (`12x11`, medium w/ 2 animated doors!) [Featured GIF]
    #     - 100% Crisp Beodeul-Outlined 4-Story Square Harbourstone Lighthouse Tower (`x=0..4, y=0..10`)
    #       crowned with `c48_cupola_marine_beacon_2x2`!
    #     - Recessed Right (`-1` tile N, `x=4..11, y=4..9`) Whitewashed Keeper's Cottage!
    # =========================================================================
    buildings.append({
        "id": "c48_stone_square_lighthouse",
        "name": "해안 사각 석조 등대·등명관사",
        "enName": "Stone Square Coastal Lighthouse",
        "description": "버들항 화강암 절석으로 견고하게 쌓아 올린 4층 사각 해안 등대 탑신 위에 청동 프레넬 등명실 큐폴라가 빛을 뿜고, 우측으로 1칸 물러선 백회 등대지기 사택이 맞물린 해안 등대.",
        "cat": "harbour",
        "interior": ["lighthouse", "house"],
        "tags": [
            *CAT48_COMMON_TAGS,
            "사각등대", "석조등대", "해안등대", "등명실", "등대지기", "관사", "등대", "민가",
            "square-lighthouse", "stone-lighthouse", "coastal-lighthouse", "beacon", "fresnel", "lighthouse", "house",
        ],
        "width": 12,
        "height": 11,
        "stamps": [
            {"part": "cf_wall_granite_mA", "x": 4, "y": 6},
            {"part": "cf_wall_granite_pmA", "x": 4, "y": 8},
            # --- Recessed Right 8w Keeper's Flat-Roof Cottage (`x=4..11, y=3..9`, baseline `y=9` = -1 tile N!) ---
            *_flat_parapet_deck(4, 4, 8, 2, seawall_granite_tiles, west_parapet=False),
            {"part": "c35_cupola_fog_bell_2x2", "x": 6, "y": 3},
            {"part": "mc_chimney_1x2", "x": 10, "y": 3},
            *_slate_eave_span(5, 7, 7, right_cap=True),
            {
                "macro": "wall_span",
                "x": 4, "y": 8, "w": 8,
                "left": "ci_wall_plaster1f_mA",
                "mids": ["ci_wall_plaster1f_mB", "ci_wall_plaster1f_mA"],
                "right": "ci_wall_plaster1f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 5},
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 8},
            {"part": "c18_win_blue_shutter_2w", "x": 6, "y": 8},
            {"part": "cavity_single_1x2", "x": 8, "y": 8},
            {"part": "addon_lantern_lit", "x": 9, "y": 8},
            {"part": "c48_addon_lobster_traps_2x2", "x": 10, "y": 9},
            {"part": "c48_addon_hawser_bollard_2x1", "x": 5, "y": 10},

            # --- Forward Left (+1 tile S to `y=10`!) 5w Square Stone Lighthouse Tower (`x=0..4, y=0..10`) ---
            *_flat_parapet_deck(0, 1, 5, 2, seawall_granite_tiles),
            {"part": "c48_cupola_marine_beacon_2x2", "x": 1, "y": 0},
            {"part": "c21_roof_watch_brazier_1x1", "x": 3, "y": 2},
            # 3F Watch Chamber (`y=4..5`, unified coastal granite!)
            {
                "macro": "wall_span",
                "x": 0, "y": 4, "w": 5,
                "left": "cf_wall_granite_l",
                "mids": ["cf_wall_granite_mB", "cf_wall_granite_mA"],
                "right": "cf_wall_granite_r",
            },
            {"part": "tw_win_arrow_slit_1w", "x": 1, "y": 4},
            {"part": "c06_win_porthole_1w", "x": 2, "y": 4},
            {"part": "tw_win_arrow_slit_1w", "x": 3, "y": 4},
            # 2F Chart & Oil Store (`y=6..7`, unified coastal granite!)
            {
                "macro": "wall_span",
                "x": 0, "y": 6, "w": 5,
                "left": "cf_wall_granite_l",
                "mids": ["cf_wall_granite_mA", "cf_wall_granite_mB"],
                "right": "cf_wall_granite_r",
            },
            {"part": "cf_win_granite_2w", "x": 1, "y": 6},
            {"part": "c06_win_porthole_1w", "x": 3, "y": 6},
            # Slate Weathering Drip Course (`y=8`)
            *_slate_eave_span(0, 8, 5, right_cap=True),
            # 1F Heavy Sea-Battered Plinth (`y=9..10`)
            {
                "macro": "wall_span",
                "x": 0, "y": 9, "w": 5,
                "left": "cf_wall_granite_pl",
                "mids": ["cf_wall_granite_pmA", "cf_wall_granite_pmB"],
                "right": "cf_wall_granite_pr",
            },
            {"part": "addon_lantern_lit", "x": 0, "y": 9},
            {"part": "cavity_arch_2x2", "x": 1, "y": 9},
            {"part": "c06_sign_anchor_1x1", "x": 3, "y": 9},
        ],
        "doorEvents": [
            _arch_iron_door(1, 9),
            _single_door(8, 8),
        ],
    })

    # =========================================================================
    # 06. `c48_semaphore_harbour_watchtower` — 수기 신호기 항구 망루 초소
    #     Semaphore Harbour Watchtower (`11x10`, large, 1 door)
    #     - Recessed Left 6w Tide-Gauge Guard Wing (`x=0..6, y=3..8`, baseline `y=8`)
    #     - Forward Right (+1 tile S to `y=9`!) 5w Basalt Square Watchtower (`x=6..10, y=0..9`)
    #       crowned with `c48_roof_semaphore_mast_2x2`!
    # =========================================================================
    buildings.append({
        "id": "c48_semaphore_harbour_watchtower",
        "name": "수기 신호기 항구 망루 초소",
        "enName": "Semaphore Harbour Watchtower",
        "description": "가동식 적백 세마포어 완목 신호기가 회전하는 3층 현무암 사각 망루 앞으로 입항 선박을 통제하고, 좌측 단차 익랑에 조위 계측 수문 해벽을 갖춘 항구 감시 초소.",
        "cat": "harbour",
        "interior": ["guard_room", "lighthouse"],
        "tags": [
            *CAT48_COMMON_TAGS,
            "세마포어", "신호탑", "항구망루", "감시탑", "해안초소", "조위계", "경비실", "등대",
            "semaphore", "watchtower", "signal-tower", "harbour-guard", "tide-gauge", "guard-room", "lighthouse",
        ],
        "width": 11,
        "height": 10,
        "stamps": [
            {"part": "cf_wall_basalt_mA", "x": 6, "y": 5},
            {"part": "cf_wall_basalt_pmA", "x": 6, "y": 7},
            # --- Recessed Left 6w Tide-Gauge Sea-Wall Guard Wing (`x=0..6, y=3..8`, baseline `y=8`!) ---
            *_flat_parapet_deck(0, 3, 7, 2, basalt_tiles, east_parapet=False),
            {"part": "c17_roof_brass_telescope_2x2", "x": 1, "y": 3},
            *_slate_eave_span(0, 6, 6, right_cap=False),
            {
                "macro": "wall_span",
                "x": 0, "y": 7, "w": 7,
                "left": "cf_wall_basalt_pl",
                "mids": ["cf_wall_basalt_pmA", "cf_wall_basalt_pmB"],
                "right": "cf_wall_basalt_pmA",
            },
            {"part": "c48_wall_tide_waterwall_2x2", "x": 1, "y": 7},
            {"part": "cf_win_basalt_2w", "x": 3, "y": 7},
            {"part": "c12_ao_seam_left_1x3", "x": 5, "y": 4},
            {"part": "c12_ao_seam_left_1x3", "x": 5, "y": 6},
            {"part": "c48_addon_hawser_bollard_2x1", "x": 1, "y": 9},
            {"part": "c34_addon_cannonballs_powder_2x1", "x": 3, "y": 9},

            # --- Forward Right 5w 3-Story Basalt Semaphore Watchtower (`x=6..10, y=0..9`, baseline `y=9`!) ---
            *_flat_parapet_deck(6, 1, 5, 2, basalt_tiles),
            {"part": "c48_roof_semaphore_mast_2x2", "x": 7, "y": 0},
            {
                "macro": "wall_span",
                "x": 6, "y": 4, "w": 5,
                "left": "cf_wall_basalt_l",
                "mids": ["cf_wall_basalt_mA", "cf_wall_basalt_mB"],
                "right": "cf_wall_basalt_r",
            },
            {"part": "c34_win_bastion_slits_2x2", "x": 7, "y": 4},
            {"part": "c06_win_porthole_1w", "x": 9, "y": 4},
            {
                "macro": "wall_span",
                "x": 6, "y": 6, "w": 5,
                "left": "cf_wall_basalt_l",
                "mids": ["cf_wall_basalt_mB", "cf_wall_basalt_mA"],
                "right": "cf_wall_basalt_r",
            },
            {"part": "cf_win_basalt_2w", "x": 7, "y": 6},
            {"part": "c09_banner_shield_1x2", "x": 9, "y": 6},
            {
                "macro": "wall_span",
                "x": 6, "y": 8, "w": 5,
                "left": "cf_wall_basalt_pl",
                "mids": ["cf_wall_basalt_pmA", "cf_wall_basalt_pmB"],
                "right": "cf_wall_basalt_pr",
            },
            {"part": "c09_sign_guard_crest_1x1", "x": 6, "y": 8},
            {"part": "cavity_arch_2x2", "x": 7, "y": 8},
            {"part": "addon_lantern_lit", "x": 9, "y": 8},
        ],
        "doorEvents": [_arch_iron_door(7, 8)],
    })

    # =========================================================================
    # 07. `c48_clerestory_sailmakers_loft` — 고측창 범포·돛 제작 로프트
    #     Clerestory Sailmaker's Loft (`12x9`, large, 1 door)
    #     - Forward Left 8w Whitewash Clerestory Sail-Cutting Studio (`x=0..7, y=0..8`)
    #     - Recessed Right 4w Pitched-Shingle Canvas Tackle Shed (`x=7..11, y=2..7`)
    # =========================================================================
    buildings.append({
        "id": "c48_clerestory_sailmakers_loft",
        "name": "고측창 범포·돛 제작 로프트",
        "enName": "Clerestory Sailmaker's Loft",
        "description": "넓은 평지붕 채광창과 고측창을 통해 바닷빛 자연광이 쏟아지는 2층 대형 범포 재단실 아래 줄무늬 차양 상점이 열리고, 우측에 돛단배 원단 건조대가 단차진 돛 공방.",
        "cat": "harbour",
        "interior": ["workshop", "shop"],
        "tags": [
            *CAT48_COMMON_TAGS,
            "돛공방", "범포제작소", "고측창", "로프트", "캔버스", "선박장비", "공방", "상점",
            "sailmaker", "clerestory-loft", "sail-loft", "canvas-rolls", "rigging", "workshop", "shop",
        ],
        "width": 12,
        "height": 9,
        "stamps": [
            {"part": "ci_wall_plaster1f_mA", "x": 7, "y": 4},
            {"part": "ci_wall_plaster1f_mA", "x": 7, "y": 6},
            # --- Recessed Right 4w Pitched Shingle Rigging Shed (`x=7..11, y=2..7`, baseline `y=7`!) ---
            {
                "macro": "ridge_span",
                "x": 7, "y": 2, "w": 5,
                "left": "wt_roof_mA", "leftW": 1,
                "mids": ["wt_roof_mB", "wt_roof_mA"],
                "right": "wt_roof_r", "rightW": 2,
            },
            {
                "macro": "band_span",
                "x": 7, "y": 5, "w": 5,
                "left": "wt_band_m",
                "mids": ["wt_band_m"],
                "right": "wt_band_r",
            },
            {
                "macro": "wall_span",
                "x": 7, "y": 6, "w": 5,
                "left": "wt_wall_cobble1f_mA",
                "mids": ["wt_wall_cobble1f_mB", "wt_wall_cobble1f_mA"],
                "right": "wt_wall_cobble1f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 4},
            {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 6},
            {"part": "wt_win_timber_lit_2w", "x": 9, "y": 6},
            {"part": "c35_addon_rolled_sails_3x1", "x": 8, "y": 8},

            # --- Forward Left 8w Whitewash Clerestory Sail Loft (`x=0..7, y=0..8`, baseline `y=8`!) ---
            *_flat_parapet_deck(0, 0, 8, 3, whitewash_tiles),
            {"part": "c18_roof_sail_skylight_3x1", "x": 1, "y": 1},
            {"part": "c35_addon_rolled_sails_3x1", "x": 4, "y": 2},
            {"part": "c23_roof_gondola_hoist_2x1", "x": 5, "y": 3},
            {
                "macro": "wall_span",
                "x": 0, "y": 4, "w": 8,
                "left": "rd_clerestory_wall_l",
                "mids": ["rd_clerestory_wall_mA", "rd_clerestory_wall_mB"],
                "right": "rd_clerestory_wall_r",
            },
            {"part": "rd_win_clerestory_lantern_2w", "x": 1, "y": 4},
            {"part": "rd_win_clerestory_lantern_2w", "x": 5, "y": 4},
            {
                "macro": "band_span",
                "x": 0, "y": 6, "w": 8,
                "left": "tc_band_oak_l",
                "mids": ["tc_band_oak_m"],
                "right": "tc_band_oak_r",
            },
            {"part": "c14_addon_striped_awning_3x1", "x": 1, "y": 6},
            {
                "macro": "wall_span",
                "x": 0, "y": 7, "w": 8,
                "left": "ci_wall_plaster1f_l",
                "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"],
                "right": "ci_wall_plaster1f_r",
            },
            {"part": "addon_lantern_lit", "x": 0, "y": 7},
            {"part": "c02_win_tailor_display_2w", "x": 1, "y": 7},
            {"part": "cavity_double_2x2", "x": 4, "y": 7},
            {"part": "c18_sign_helm_1x1", "x": 6, "y": 7},
            {"part": "c18_addon_buoy_ropes_1x2", "x": 7, "y": 7},
        ],
        "doorEvents": [_double_door(4, 7)],
    })

    # =========================================================================
    # 08. `c48_openbay_boatbuilder_drydock` — 개방형 선체 늑골 조선 건선거
    #     Open-Bay Boatbuilder Drydock (`14x9`, large, 1 door)
    #     - Recessed Left 5w Boiling Tar-Cauldron & Timber Yard (`x=0..5, y=2..7`, baseline `y=7`)
    #     - Forward Right 9w Pitched Terracotta-Hip Open-Bay Shipwright Hall (`x=5..13, y=0..8`)
    # =========================================================================
    buildings.append({
        "id": "c48_openbay_boatbuilder_drydock",
        "name": "개방형 선체 늑골 조선 건선거",
        "enName": "Open-Bay Boatbuilder Drydock",
        "description": "증기로 구부린 참나무 선박 늑골이 훤히 드러난 대형 개방형 건선거 작업장과 기와 지붕 도르래 본동 옆으로, 송진 타르 가마솥과 원목 자재 마당이 1칸 물러선 선박 건조소.",
        "cat": "harbour",
        "interior": ["workshop", "smithy", "warehouse"],
        "tags": [
            *CAT48_COMMON_TAGS,
            "건선거", "조선소", "보트빌더", "선체늑골", "목선건조", "타르가마", "공방", "대장간", "창고",
            "boatbuilder", "drydock", "open-bay", "shipyard", "hull-ribs", "workshop", "smithy", "warehouse",
        ],
        "width": 14,
        "height": 9,
        "stamps": [
            {"part": "tc_wall_stone1f_mA", "x": 5, "y": 4},
            {"part": "tc_wall_stone1f_mA", "x": 5, "y": 6},
            # --- Recessed Left 5w Tar-Cauldron & Ship-Timber Annex (`x=0..5, y=2..7`, baseline `y=7`!) ---
            *_flat_parapet_deck(0, 2, 6, 2, timber_tiles, east_parapet=False),
            {"part": "wt_chimney_stone_2x2", "x": 1, "y": 1},
            {
                "macro": "band_span",
                "x": 0, "y": 5, "w": 6,
                "left": "wt_band_l",
                "mids": ["wt_band_m"],
                "right": "wt_band_m",
            },
            {
                "macro": "wall_span",
                "x": 0, "y": 6, "w": 6,
                "left": "wt_wall_cobble1f_l",
                "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
                "right": "wt_wall_cobble1f_mA",
            },
            {"part": "c35_addon_tar_cauldron_2x2", "x": 1, "y": 6},
            {"part": "c06_win_porthole_1w", "x": 3, "y": 6},
            {"part": "c12_ao_seam_left_1x3", "x": 4, "y": 3},
            {"part": "c12_ao_seam_left_1x3", "x": 4, "y": 5},
            {"part": "c04_addon_lumber_logs_2x1", "x": 0, "y": 8},
            {"part": "c35_addon_anchor_chain_2x1", "x": 2, "y": 8},

            # --- Forward Right 9w Pitched-Hip Open-Bay Drydock Hall (`x=5..13, y=0..8`, baseline `y=8`!) ---
            {
                "macro": "ridge_span",
                "x": 5, "y": 1, "w": 9,
                "left": "tc_roof_hip_l",
                "mids": ["tc_roof_hip_mA", "tc_roof_hip_mB"],
                "right": "tc_roof_hip_r",
            },
            {"part": "tc_addon_chimney_pair", "x": 6, "y": 0},
            {"part": "ci_dormer_terracotta_2x2", "x": 9, "y": 1},
            {"part": "c25_roof_hoist_beam_1x2", "x": 12, "y": 2},
            {
                "macro": "wall_span",
                "x": 5, "y": 4, "w": 9,
                "left": "tc_wall_timber2f_l",
                "mids": ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB"],
                "right": "tc_wall_timber2f_r",
            },
            {"part": "tc_win_twin_post_lit_2w", "x": 6, "y": 4},
            {"part": "c10_win_hayloft_door_2w", "x": 9, "y": 4},
            {"part": "tc_win_twin_post_day_2w", "x": 11, "y": 4},
            {
                "macro": "band_span",
                "x": 5, "y": 6, "w": 9,
                "left": "tc_band_oak_l",
                "mids": ["tc_band_oak_m"],
                "right": "tc_band_oak_r",
            },
            {
                "macro": "wall_span",
                "x": 5, "y": 7, "w": 9,
                "left": "tc_wall_stone1f_l",
                "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"],
                "right": "tc_wall_stone1f_r",
            },
            {"part": "c35_drydock_hull_bay_4x2", "x": 6, "y": 7},
            {"part": "cavity_double_2x2", "x": 10, "y": 7},
            {"part": "c04_sign_smithy_1x1", "x": 12, "y": 7},
            {"part": "addon_lantern_lit", "x": 13, "y": 7},
        ],
        "doorEvents": [_double_door(10, 7)],
    })

    # =========================================================================
    # 09. `c48_covered_dockside_fish_market` — 부두 지붕형 수산 어시장 장옥
    #     Covered Dockside Fish Market (`15x8`, large, 1 door)
    #     - Forward Left 10w Twin-Arcade Covered Fish Market Hall (`x=0..9, y=0..7`)
    #     - Recessed Right 5w Ice-House & Live-Catch Stall Annex (`x=9..14, y=1..6`)
    #       fronting our `c48_addon_fish_ice_stall_3x2` & `c48_addon_lobster_traps_2x2`!
    # =========================================================================
    buildings.append({
        "id": "c48_covered_dockside_fish_market",
        "name": "부두 지붕형 수산 어시장 장옥",
        "enName": "Covered Dockside Fish Market",
        "description": "청백 줄무늬 차양이 드리운 개방형 쌍둥이 아케이드 어시장 본관 옆으로, 잘게 부순 바다 얼음 위에 은빛 생선과 도미를 진열한 나무 어물전 좌대와 통발이 펼쳐진 부두 수산시장.",
        "cat": "harbour",
        "interior": ["shop", "fisher"],
        "tags": [
            *CAT48_COMMON_TAGS,
            "어시장", "수산시장", "어물전", "생선가게", "경매장", "얼음좌대", "아케이드", "상점", "어부",
            "fish-market", "seafood-market", "fishmonger", "ice-stall", "arcade-market", "shop", "fisher",
        ],
        "width": 15,
        "height": 8,
        "stamps": [
            {"part": "ci_wall_plaster1f_mA", "x": 9, "y": 3},
            {"part": "ci_wall_plaster1f_mA", "x": 9, "y": 5},
            # --- Recessed Right 5w Flat-Roof Ice-House & Fishmonger Counter (`x=9..14, y=1..6`, baseline `y=6`!) ---
            *_flat_parapet_deck(9, 1, 6, 2, whitewash_tiles, west_parapet=False),
            {"part": "c11_roof_skylight_2x1", "x": 11, "y": 2},
            *_slate_eave_span(10, 4, 5, right_cap=True),
            {
                "macro": "wall_span",
                "x": 9, "y": 5, "w": 6,
                "left": "ci_wall_plaster1f_mA",
                "mids": ["ci_wall_plaster1f_mB", "ci_wall_plaster1f_mA"],
                "right": "ci_wall_plaster1f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 10, "y": 3},
            {"part": "rd_ao_seam_right_1x2", "x": 10, "y": 5},
            {"part": "c06_win_porthole_1w", "x": 11, "y": 5},
            {"part": "c06_win_porthole_1w", "x": 13, "y": 5},
            # Bustling outdoor crushed-ice fish counter + lobster pots along `y=6..7`!
            {"part": "c48_addon_fish_ice_stall_3x2", "x": 10, "y": 6},
            {"part": "c48_addon_lobster_traps_2x2", "x": 13, "y": 6},

            # --- Forward Left 10w Covered Twin-Arcade Fish Hall (`x=0..9, y=0..7`, baseline `y=7`!) ---
            {
                "macro": "ridge_span",
                "x": 0, "y": 0, "w": 10,
                "left": "tc_roof_hip_l",
                "mids": ["tc_roof_hip_mA", "tc_roof_hip_mB"],
                "right": "tc_roof_hip_r",
            },
            {"part": "c12_roof_lantern_cupola_2x2", "x": 4, "y": 0},
            {
                "macro": "wall_span",
                "x": 0, "y": 3, "w": 10,
                "left": "tc_wall_timber2f_l",
                "mids": ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB"],
                "right": "tc_wall_timber2f_r",
            },
            {"part": "tc_win_shutter_louver_2w", "x": 1, "y": 3},
            {"part": "c06_sign_fish_1x1", "x": 4, "y": 3},
            {"part": "c06_win_porthole_1w", "x": 5, "y": 3},
            {"part": "tc_win_shutter_louver_2w", "x": 7, "y": 3},
            {
                "macro": "band_span",
                "x": 0, "y": 5, "w": 10,
                "left": "tc_band_oak_l",
                "mids": ["tc_band_oak_m"],
                "right": "tc_band_oak_r",
            },
            {"part": "c06_addon_market_awning_4x1", "x": 0, "y": 5},
            {"part": "c06_addon_market_awning_4x1", "x": 6, "y": 5},
            {
                "macro": "wall_span",
                "x": 0, "y": 6, "w": 10,
                "left": "tc_wall_stone1f_l",
                "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"],
                "right": "tc_wall_stone1f_r",
            },
            {"part": "tc_arcade_market_bayA", "x": 0, "y": 6},
            {"part": "cavity_double_2x2", "x": 4, "y": 6},
            {"part": "tc_arcade_market_bayB", "x": 6, "y": 6},
        ],
        "doorEvents": [_double_door(4, 6)],
    })

    # =========================================================================
    # 10. `c48_oyster_clam_pier_tavern` — 굴·조개구이 부두 선술집
    #     Oyster & Clam Pier Tavern (`13x9`, large, 1 door)
    #     - `026` Benchmark: Recessed Left 7w Rooftop-Pergola Oyster Deck Wing (`x=0..7, y=2..7`)
    #     - Forward Right 6w Steep Front-Gable Hearth Tavern (`x=7..12, y=0..8`)
    # =========================================================================
    buildings.append({
        "id": "c48_oyster_clam_pier_tavern",
        "name": "굴·조개구이 부두 선술집",
        "enName": "Oyster & Clam Pier Tavern",
        "description": "나무 파고라와 맥주 테이블이 놓인 부두 널판 평지붕 테라스 옆으로, 벽난로 굴뚝이 솟은 6칸 앞박공 본채와 생맥주 오크통·해산물 메뉴판이 반기는 항구 굴·조개구이 주점.",
        "cat": "harbour",
        "interior": ["tavern", "inn"],
        "tags": [
            *CAT48_COMMON_TAGS,
            "굴구이", "조개구이", "부두주점", "선술집", "해산물주점", "루프탑주점", "맥주집", "주점", "여관",
            "oyster-tavern", "clam-bar", "pier-tavern", "seafood-pub", "rooftop-deck", "tavern", "inn",
        ],
        "width": 13,
        "height": 9,
        "stamps": [
            {"part": "lf_wall_plaster1f_mA", "x": 7, "y": 4},
            {"part": "lf_wall_plaster1f_mA", "x": 7, "y": 6},
            # --- Recessed Left 7w Flat-Timber-Deck Oyster Terrace Wing (`x=0..7, y=2..7`, baseline `y=7`!) ---
            *_flat_parapet_deck(0, 2, 8, 2, timber_tiles, east_parapet=False),
            {"part": "c12_roof_pergola_2x2", "x": 1, "y": 2},
            {"part": "c03_addon_tavern_table_2x1", "x": 4, "y": 3},
            {
                "macro": "band_span",
                "x": 0, "y": 5, "w": 8,
                "left": "tc_band_oak_l",
                "mids": ["tc_band_oak_m"],
                "right": "tc_band_oak_m",
            },
            {"part": "c15_addon_lantern_string_2x1", "x": 1, "y": 5},
            {"part": "c15_addon_lantern_string_2x1", "x": 4, "y": 5},
            {
                "macro": "wall_span",
                "x": 0, "y": 6, "w": 8,
                "left": "wt_wall_cobble1f_l",
                "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
                "right": "wt_wall_cobble1f_mA",
            },
            {"part": "tc_win_leaded_tavern_2w", "x": 1, "y": 6},
            {"part": "c03_win_warm_hearth_2w", "x": 4, "y": 6},
            {"part": "c12_ao_seam_left_1x3", "x": 6, "y": 3},
            {"part": "c12_ao_seam_left_1x3", "x": 6, "y": 5},
            {"part": "c03_addon_keg_rack_2x1", "x": 0, "y": 8},
            {"part": "c03_addon_tavern_table_2x1", "x": 3, "y": 8},
            {"part": "c18_addon_salt_barrels_2x1", "x": 5, "y": 8},

            # --- Forward Right 6w Steep Front-Gable Tavern Hall (`x=7..12, y=0..8`, baseline `y=8`!) ---
            {"part": "nr_gable_cap_terra_6w", "x": 7, "y": 0},
            {"part": "ci_chimney_hearth_2x2", "x": 11, "y": 0},
            {"part": "nr_gable_front_terra_6w", "x": 7, "y": 2},
            {
                "macro": "wall_span",
                "x": 7, "y": 5, "w": 6,
                "left": "ci_wall_plaster2f_l",
                "mids": ["ci_wall_plaster2f_mA", "ci_wall_plaster2f_mB"],
                "right": "ci_wall_plaster2f_r",
            },
            {"part": "ci_win_green_flowerbox_2w", "x": 7, "y": 5},
            {"part": "c03_sign_wine_cask_1x1", "x": 9, "y": 5},
            {"part": "ci_win_green_flowerbox_2w", "x": 10, "y": 5},
            {
                "macro": "wall_span",
                "x": 7, "y": 7, "w": 6,
                "left": "ci_wall_plaster1f_l",
                "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"],
                "right": "ci_wall_plaster1f_r",
            },
            {"part": "c03_sign_mug_1x1", "x": 7, "y": 7},
            {"part": "addon_lantern_lit", "x": 8, "y": 7},
            {"part": "cavity_double_2x2", "x": 9, "y": 7},
            {"part": "c03_addon_menu_board_1x1", "x": 11, "y": 8},
            {"part": "c35_sign_smuggler_wheel_1x1", "x": 12, "y": 7},
        ],
        "doorEvents": [_double_door(9, 7)],
    })

    # =========================================================================
    # 11. `c48_whitewash_pilot_house` — 백회 회벽 항구 도선사 관사
    #     Whitewashed Harbour Pilot House (`11x9`, large, 1 door)
    #     - Forward Left 6w 2-Story Sunlit Whitewashed Pilot House (`x=0..5, y=0..8`)
    #     - Recessed Right 5w 1-Story Chartroom Veranda Wing (`x=5..10, y=3..7`)
    # =========================================================================
    buildings.append({
        "id": "c48_whitewash_pilot_house",
        "name": "백회 회벽 항구 도선사 관사",
        "enName": "Whitewashed Harbour Pilot House",
        "description": "눈부신 해안 백회 회벽과 코발트블루 덧창이 어우러진 2층 도선사 관사 옥상에 황동 관측 망원경과 세마포어 신호기가 서 있고, 우측 단차 해도실이 이어진 지중해풍 항만 관사.",
        "cat": "harbour",
        "interior": ["house", "lighthouse", "waiting_room"],
        "tags": [
            *CAT48_COMMON_TAGS,
            "도선사", "백회주택", "항구관사", "해도실", "푸른덧창", "평지붕", "민가", "등대", "대합실",
            "pilot-house", "whitewashed", "harbour-pilot", "blue-shutters", "house", "lighthouse", "waiting-room",
        ],
        "width": 11,
        "height": 9,
        "stamps": [
            {"part": "ci_wall_plaster1f_mA", "x": 5, "y": 4},
            {"part": "ci_wall_plaster1f_mA", "x": 5, "y": 6},
            # --- Recessed Right 5w Whitewash Chart Wing (`x=5..10, y=2..7`, baseline `y=7`!) ---
            *_flat_parapet_deck(5, 2, 6, 2, whitewash_tiles, west_parapet=False),
            {"part": "c13_roof_potted_herbs_2x1", "x": 7, "y": 3},
            *_terra_eave_span(6, 5, 5, right_cap=True),
            {
                "macro": "wall_span",
                "x": 5, "y": 6, "w": 6,
                "left": "ci_wall_plaster1f_mA",
                "mids": ["ci_wall_plaster1f_mB", "ci_wall_plaster1f_mA"],
                "right": "ci_wall_plaster1f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 4},
            {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 6},
            {"part": "c18_win_blue_shutter_2w", "x": 7, "y": 6},
            {"part": "c18_addon_buoy_ropes_1x2", "x": 10, "y": 6},
            {"part": "c48_addon_hawser_bollard_2x1", "x": 7, "y": 8},

            # --- Forward Left 6w 2-Story Whitewashed Pilot House (`x=0..5, y=0..8`, baseline `y=8`!) ---
            *_marble_parapet_deck(0, 1, 6, 2, whitewash_tiles),
            {"part": "c17_roof_brass_telescope_2x2", "x": 1, "y": 1},
            {"part": "c48_roof_semaphore_mast_2x2", "x": 3, "y": 0},
            {
                "macro": "wall_span",
                "x": 0, "y": 4, "w": 6,
                "left": "mc_wall_stucco2f_l",
                "mids": ["mc_wall_stucco2f_mA", "mc_wall_stucco2f_mB"],
                "right": "mc_wall_stucco2f_r",
            },
            {"part": "c18_win_blue_shutter_2w", "x": 1, "y": 4},
            {"part": "c06_win_porthole_1w", "x": 4, "y": 4},
            *_terra_eave_span(0, 6, 6, right_cap=True),
            {
                "macro": "wall_span",
                "x": 0, "y": 7, "w": 6,
                "left": "ci_wall_plaster1f_l",
                "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"],
                "right": "ci_wall_plaster1f_r",
            },
            {"part": "c17_sign_compass_map_1x1", "x": 1, "y": 7},
            {"part": "cavity_arch_2x2", "x": 2, "y": 7},
            {"part": "addon_lantern_lit", "x": 4, "y": 7},
        ],
        "doorEvents": [_arch_iron_door(2, 7)],
    })

    # =========================================================================
    # 12. `c48_coastal_tide_watermill` — 해안 조력 물레방아 제분·제재소
    #     Coastal Tide-Watermill (`12x8`, large, 1 door)
    #     - Forward Left 8w Mossy-Slate & Fieldstone Tide-Mill (`x=0..7, y=0..7`)
    #       with `c48_wall_tide_waterwall_2x2` sluice culvert!
    #     - Recessed Right 4w Sluice Wheelhouse (`x=7..11, y=1..6`) + `c04_waterwheel_side_2x3`!
    # =========================================================================
    buildings.append({
        "id": "c48_coastal_tide_watermill",
        "name": "해안 조력 물레방아 제분·제재소",
        "enName": "Coastal Tide-Watermill",
        "description": "밀물과 썰물의 조수 낙차를 가두는 조위 눈금 수문 암벽과 측면 대형 목조 수차(물레방아)가 맞물려 돌아가는 해안 조력 방앗간 겸 선박 목재 제재소.",
        "cat": "harbour",
        "interior": ["workshop", "warehouse"],
        "tags": [
            *CAT48_COMMON_TAGS,
            "조력방앗간", "물레방아", "해안제분소", "수차", "수문", "제재소", "공방", "창고",
            "tide-mill", "watermill", "waterwheel", "tidal-sluice", "mill", "workshop", "warehouse",
        ],
        "width": 12,
        "height": 8,
        "stamps": [
            {"part": "mc_wall_field1f_mA", "x": 7, "y": 3},
            {"part": "mc_wall_field1f_mA", "x": 7, "y": 5},
            # --- Recessed Right 4w Sluice Wheelhouse (`x=7..11, y=1..6`, baseline `y=6`!) ---
            *_flat_parapet_deck(7, 1, 5, 2, seawall_granite_tiles, west_parapet=False),
            {"part": "c16_roof_gear_vent_2x2", "x": 8, "y": 1},
            *_slate_eave_span(8, 4, 4, right_cap=True),
            {
                "macro": "wall_span",
                "x": 7, "y": 5, "w": 5,
                "left": "mc_wall_field1f_mA",
                "mids": ["mc_wall_field1f_mB", "mc_wall_field1f_mA"],
                "right": "mc_wall_field1f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 3},
            {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 5},
            {"part": "mc_win_cellar_grate_1w", "x": 9, "y": 5},
            # Side Tide-Waterwheel (`x=10..11, y=4..6`) + Quay Sluice Apron (`y=7`)!
            {"part": "c04_waterwheel_side_2x3", "x": 10, "y": 4},
            {"part": "c23_quay_pier_wall_2x1", "x": 8, "y": 7},
            {"part": "c04_addon_grain_sacks_2x1", "x": 10, "y": 7},

            # --- Forward Left 8w Slate-Roof Stone Tide-Mill (`x=0..7, y=0..7`, baseline `y=7`!) ---
            {
                "macro": "ridge_span",
                "x": 0, "y": 0, "w": 8,
                "left": "mc_roof_l",
                "mids": ["mc_roof_mB", "mc_roof_mA"],
                "right": "mc_roof_r",
            },
            {"part": "mc_chimney_1x2", "x": 1, "y": 0},
            {"part": "lf_dormer_pointed_2w", "x": 4, "y": 0},
            {
                "macro": "wall_span",
                "x": 0, "y": 3, "w": 8,
                "left": "mc_wall_stucco2f_l",
                "mids": ["mc_wall_stucco2f_mA", "mc_wall_stucco2f_mB"],
                "right": "mc_wall_stucco2f_r",
            },
            {"part": "tc_win_casement_lit_2w", "x": 1, "y": 3},
            {"part": "c10_win_hayloft_door_2w", "x": 4, "y": 3},
            {"part": "c06_win_porthole_1w", "x": 6, "y": 3},
            {
                "macro": "band_span",
                "x": 0, "y": 5, "w": 8,
                "left": "mc_band_l",
                "mids": ["mc_band_m"],
                "right": "mc_band_r",
            },
            {
                "macro": "wall_span",
                "x": 0, "y": 6, "w": 8,
                "left": "mc_wall_field1f_l",
                "mids": ["mc_wall_field1f_mA", "mc_wall_field1f_mB"],
                "right": "mc_wall_field1f_r",
            },
            {"part": "c48_wall_tide_waterwall_2x2", "x": 1, "y": 6},
            {"part": "addon_lantern_lit", "x": 3, "y": 6},
            {"part": "cavity_double_2x2", "x": 4, "y": 6},
            {"part": "c16_sign_gear_1x1", "x": 6, "y": 6},
        ],
        "doorEvents": [_double_door(4, 6)],
    })

    # =========================================================================
    # 13. `c48_brine_salt_curing_warehouse` — 염장·소금 절임 수산 보세창고
    #     Brine & Salt-Curing Warehouse (`14x9`, medium w/ 2 doors)
    #     - Forward Left 6w Stepped-Brick Brine Kiln Wing (`x=0..5, y=0..8`)
    #     - Recessed Right 8w Long Flat-Roof Salt-Vat Storage Hall (`x=5..13, y=1..7`)
    # =========================================================================
    buildings.append({
        "id": "c48_brine_salt_curing_warehouse",
        "name": "염장·소금 절임 수산 보세창고",
        "enName": "Brine & Salt-Curing Warehouse",
        "description": "소금 가마 굴뚝이 솟은 계단식 적벽돌 염장동 옆으로, 증기 배출구와 화물 인양기를 얹은 긴 평지붕 절임 통 창고와 천일염 자루 마당이 펼쳐진 해안 염장 창고.",
        "cat": "harbour",
        "interior": ["warehouse", "fisher"],
        "tags": [
            *CAT48_COMMON_TAGS,
            "염장창고", "소금창고", "절임공방", "천일염", "수산창고", "보세창고", "창고", "어부",
            "salt-curing", "brine-warehouse", "salt-depot", "herring-curing", "warehouse", "fisher",
        ],
        "width": 14,
        "height": 9,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 5, "y": 4},
            {"part": "bg_wall_slate1f_mA", "x": 5, "y": 6},
            # --- Recessed Right 8w Flat-Roof Salt-Vat Storage Hall (`x=5..13, y=1..7`, baseline `y=7`!) ---
            *_flat_parapet_deck(5, 2, 9, 2, flemish_brick_tiles, west_parapet=False),
            {"part": "c15_roof_steam_vent_1x2", "x": 7, "y": 1},
            {"part": "c12_roof_cargo_hoist_2x2", "x": 10, "y": 1},
            {
                "macro": "band_span",
                "x": 5, "y": 5, "w": 9,
                "left": "bg_band_m",
                "mids": ["bg_band_m"],
                "right": "bg_band_r",
            },
            {
                "macro": "wall_span",
                "x": 5, "y": 6, "w": 9,
                "left": "bg_wall_slate1f_mA",
                "mids": ["bg_wall_slate1f_mB", "bg_wall_slate1f_mA"],
                "right": "bg_wall_slate1f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 4},
            {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 6},
            {"part": "cf_win_granite_2w", "x": 7, "y": 6},
            {"part": "c10_win_hayloft_door_2w", "x": 9, "y": 6},
            {"part": "cavity_single_1x2", "x": 12, "y": 6},
            # Salt-curing apron (`y=8`, keeping `x=12` door walk-up open!)
            {"part": "c18_addon_salt_barrels_2x1", "x": 6, "y": 8},
            {"part": "c18_addon_salt_barrels_2x1", "x": 9, "y": 8},

            # --- Forward Left 6w Stepped-Brick Salt-Kiln Wing (`x=0..5, y=0..8`, baseline `y=8`!) ---
            {
                "macro": "ridge_span",
                "x": 0, "y": 1, "w": 6,
                "left": "bg_roof_l",
                "mids": ["bg_roof_mA"],
                "right": "bg_roof_r",
            },
            {"part": "bg_stepped_gable_4w", "x": 1, "y": 1},
            {"part": "c04_chimney_smokestack_2x2", "x": 4, "y": 0},
            {
                "macro": "wall_span",
                "x": 0, "y": 4, "w": 6,
                "left": "bg_wall_brick2f_l",
                "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
                "right": "bg_wall_brick2f_r",
            },
            {"part": "tc_win_shutter_louver_2w", "x": 1, "y": 4},
            {"part": "c06_win_porthole_1w", "x": 4, "y": 4},
            {
                "macro": "band_span",
                "x": 0, "y": 6, "w": 6,
                "left": "bg_band_l",
                "mids": ["bg_band_m"],
                "right": "bg_band_r",
            },
            {
                "macro": "wall_span",
                "x": 0, "y": 7, "w": 6,
                "left": "bg_wall_slate1f_l",
                "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
                "right": "bg_wall_slate1f_r",
            },
            {"part": "c18_addon_salt_barrels_2x1", "x": 0, "y": 8},
            {"part": "c06_sign_fish_1x1", "x": 2, "y": 7},
            {"part": "cavity_arch_2x2", "x": 3, "y": 7},
            {"part": "addon_lantern_lit", "x": 5, "y": 7},
        ],
        "doorEvents": [
            _arch_iron_door(3, 7),
            _single_door(12, 6),
        ],
    })

    # =========================================================================
    # 14. `c48_maritime_chandlery_ropestore` — 해양 선구점·밧줄 삭구 상회
    #     Maritime Chandlery & Rope Store (`11x8`, large, 1 door)
    #     - Recessed Left 5w Rope-Coiling & Buoy Store (`x=0..5, y=1..6`, baseline `y=6`)
    #     - Forward Right 6w 2-Story Half-Timber Corner Chandlery (`x=5..10, y=0..7`)
    # =========================================================================
    buildings.append({
        "id": "c48_maritime_chandlery_ropestore",
        "name": "해양 선구점·밧줄 삭구 상회",
        "enName": "Maritime Chandlery & Rope Store",
        "description": "코발트 차양과 조타륜 간판·박공 도르래가 내걸린 2층 반목조 모퉁이 선구점 본채 옆으로, 굵은 대마 계류 색과 부표·닻이 가지런히 진열된 밧줄 창고가 맞물린 선박 보급 상회.",
        "cat": "harbour",
        "interior": ["shop", "warehouse"],
        "tags": [
            *CAT48_COMMON_TAGS,
            "선구점", "밧줄상회", "삭구점", "선박보급품", "로프", "부표", "상점", "창고",
            "chandlery", "rope-store", "ship-chandler", "hawser", "rigging-store", "shop", "warehouse",
        ],
        "width": 11,
        "height": 8,
        "stamps": [
            {"part": "tc_wall_stone1f_mA", "x": 5, "y": 3},
            {"part": "tc_wall_stone1f_mA", "x": 5, "y": 5},
            # --- Recessed Left 5w Rope & Buoy Shed (`x=0..5, y=1..6`, baseline `y=6`!) ---
            *_flat_parapet_deck(0, 1, 6, 2, timber_tiles, east_parapet=False),
            {"part": "c35_addon_rolled_sails_3x1", "x": 1, "y": 2},
            {
                "macro": "band_span",
                "x": 0, "y": 4, "w": 6,
                "left": "wt_band_l",
                "mids": ["wt_band_m"],
                "right": "wt_band_m",
            },
            {
                "macro": "wall_span",
                "x": 0, "y": 5, "w": 6,
                "left": "wt_wall_cobble1f_l",
                "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
                "right": "wt_wall_cobble1f_mA",
            },
            {"part": "wt_win_net_shutter_2w", "x": 1, "y": 5},
            {"part": "c18_addon_buoy_ropes_1x2", "x": 3, "y": 5},
            {"part": "c12_ao_seam_left_1x3", "x": 4, "y": 2},
            {"part": "c12_ao_seam_left_1x3", "x": 4, "y": 4},
            {"part": "c48_addon_hawser_bollard_2x1", "x": 0, "y": 7},
            {"part": "c06_addon_anchor_ropes_2x1", "x": 2, "y": 7},

            # --- Forward Right 6w 2-Story Half-Timber Chandlery (`x=5..10, y=0..7`, baseline `y=7`!) ---
            {
                "macro": "ridge_span",
                "x": 5, "y": 0, "w": 6,
                "left": "tc_roof_hip_l",
                "mids": ["tc_roof_hip_mA", "tc_roof_hip_mB"],
                "right": "tc_roof_hip_r",
            },
            {"part": "c25_roof_hoist_beam_1x2", "x": 9, "y": 1},
            {
                "macro": "wall_span",
                "x": 5, "y": 3, "w": 6,
                "left": "tc_wall_timber2f_l",
                "mids": ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB"],
                "right": "tc_wall_timber2f_r",
            },
            {"part": "tc_win_twin_post_lit_2w", "x": 6, "y": 3},
            {"part": "c06_win_porthole_1w", "x": 9, "y": 3},
            {
                "macro": "band_span",
                "x": 5, "y": 5, "w": 6,
                "left": "tc_band_oak_l",
                "mids": ["tc_band_oak_m"],
                "right": "tc_band_oak_r",
            },
            {"part": "c39_addon_awning_cobalt_3x1", "x": 5, "y": 5},
            {
                "macro": "wall_span",
                "x": 5, "y": 6, "w": 6,
                "left": "tc_wall_stone1f_l",
                "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"],
                "right": "tc_wall_stone1f_r",
            },
            {"part": "c02_win_book_display_2w", "x": 6, "y": 6},
            {"part": "cavity_double_2x2", "x": 8, "y": 6},
            {"part": "c18_sign_helm_1x1", "x": 10, "y": 6},
        ],
        "doorEvents": [_double_door(8, 6)],
    })

    # =========================================================================
    # 15. `c48_anchor_chain_marine_smithy` — 선박 닻·쇠사슬 해양 대장간
    #     Anchor & Chain Marine Smithy (`12x9`, large, 1 door)
    #     - Forward Left 8w 2-Story Brick & Slate Open-Forge Foundry (`x=0..7, y=0..8`)
    #     - Recessed Right 4w Anvil & Capstan Chain Yard (`x=7..11, y=2..7`)
    # =========================================================================
    buildings.append({
        "id": "c48_anchor_chain_marine_smithy",
        "name": "선박 닻·쇠사슬 해양 대장간",
        "enName": "Anchor & Chain Marine Smithy",
        "description": "용광로 쌍굴뚝과 시뻘건 화덕 불꽃이 타오르는 1층 개방형 단조 화덕을 갖춘 주철 대장간 본동 옆으로, 모루 작업대와 굵은 닻 사슬·캡스턴 윈치가 놓인 해양 철공소.",
        "cat": "harbour",
        "interior": ["smithy", "workshop"],
        "tags": [
            *CAT48_COMMON_TAGS,
            "해양대장간", "닻대장간", "쇠사슬공방", "주물소", "철공소", "용광로", "대장간", "공방",
            "marine-smithy", "anchor-forge", "chain-foundry", "blacksmith", "capstan", "smithy", "workshop",
        ],
        "width": 12,
        "height": 9,
        "stamps": [
            {"part": "cf_wall_basalt_mA", "x": 7, "y": 4},
            {"part": "cf_wall_basalt_pmA", "x": 7, "y": 6},
            # --- Recessed Right 4w Anvil & Chain-Testing Annex (`x=7..11, y=2..7`, baseline `y=7`!) ---
            *_flat_parapet_deck(7, 2, 5, 2, basalt_tiles, west_parapet=False),
            {"part": "c11_roof_chimney_flat_1x2", "x": 10, "y": 1},
            *_slate_eave_span(8, 5, 4, right_cap=True),
            {
                "macro": "wall_span",
                "x": 7, "y": 6, "w": 5,
                "left": "cf_wall_basalt_pmA",
                "mids": ["cf_wall_basalt_pmB", "cf_wall_basalt_pmA"],
                "right": "cf_wall_basalt_pr",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 4},
            {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 6},
            {"part": "c04_addon_anvil_forge_2x2", "x": 8, "y": 6},
            {"part": "c40_harbour_chain_capstan_2x2", "x": 10, "y": 7},
            {"part": "c35_addon_anchor_chain_2x1", "x": 8, "y": 8},

            # --- Forward Left 8w 2-Story Brick & Slate Marine Foundry (`x=0..7, y=0..8`, baseline `y=8`!) ---
            *_flat_parapet_deck(0, 1, 8, 2, slate_tiles),
            {"part": "cg_chimney_blast_furnace", "x": 1, "y": 0},
            {"part": "c16_roof_gear_vent_2x2", "x": 5, "y": 0},
            {
                "macro": "wall_span",
                "x": 0, "y": 4, "w": 8,
                "left": "bg_wall_brick2f_l",
                "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
                "right": "bg_wall_brick2f_r",
            },
            {"part": "bg_win_arch_lit_2w", "x": 1, "y": 4},
            {"part": "c06_win_porthole_1w", "x": 4, "y": 4},
            {"part": "bg_win_arch_lit_2w", "x": 5, "y": 4},
            {
                "macro": "band_span",
                "x": 0, "y": 6, "w": 8,
                "left": "bg_band_l",
                "mids": ["bg_band_m"],
                "right": "bg_band_r",
            },
            {
                "macro": "wall_span",
                "x": 0, "y": 7, "w": 8,
                "left": "bg_wall_slate1f_l",
                "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
                "right": "bg_wall_slate1f_r",
            },
            {"part": "tc_arcade_forge_bay", "x": 1, "y": 7},
            {"part": "cavity_single_1x2", "x": 5, "y": 7},
            {"part": "c04_sign_smithy_1x1", "x": 6, "y": 7},
            {"part": "addon_lantern_lit", "x": 7, "y": 7},
        ],
        "doorEvents": [_single_door(5, 7)],
    })

    # =========================================================================
    # 16. `c48_quay_shipping_counting_office` — 부두 해운선사 회계·운임 사무소
    #     Quay Shipping-Line Counting Office (`10x9`, large, 1 door)
    #     - Forward Left 4w Hanseatic Dutch Bell-Gable Counting Tower (`x=0..3, y=0..8`)
    #     - Recessed Right 6w Verdigris-Copper Flat-Roof Clerks' Registry (`x=3..9, y=1..7`)
    # =========================================================================
    buildings.append({
        "id": "c48_quay_shipping_counting_office",
        "name": "부두 해운선사 회계·운임 사무소",
        "enName": "Quay Shipping-Line Counting Office",
        "description": "한자 동맹풍 적벽돌 종형 곡선 박공(벨 게이블)이 우아하게 솟은 2층 회계 본관 옆으로, 동판 평지붕 해시계·시계탑을 얹은 선하증권 서기실이 단차진 상선 해운 사무소.",
        "cat": "harbour",
        "interior": ["waiting_room", "shop"],
        "tags": [
            *CAT48_COMMON_TAGS,
            "해운선사", "상선회사", "회계사무소", "운임청구소", "벨게이블", "출항안내소", "대합실", "상점",
            "shipping-line", "counting-office", "bell-gable", "freight-office", "clerk-house", "waiting-room", "shop",
        ],
        "width": 10,
        "height": 9,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 3, "y": 4},
            {"part": "bg_wall_slate1f_mA", "x": 3, "y": 6},
            # --- Recessed Right 6w Copper-Flat-Roof Registry Wing (`x=3..9, y=1..7`, baseline `y=7`!) ---
            *_flat_parapet_deck(3, 2, 7, 2, copper_tiles, west_parapet=False),
            {"part": "c19_roof_civic_clock_2x2", "x": 5, "y": 1},
            {"part": "c41_roof_brass_sundial_2x2", "x": 7, "y": 2},
            {
                "macro": "band_span",
                "x": 3, "y": 5, "w": 7,
                "left": "sl_band_cornice_m",
                "mids": ["sl_band_cornice_m"],
                "right": "sl_band_cornice_r",
            },
            {
                "macro": "wall_span",
                "x": 3, "y": 6, "w": 7,
                "left": "sl_wall_ashlar_mA",
                "mids": ["sl_wall_ashlar_mB", "sl_wall_ashlar_mA"],
                "right": "sl_wall_ashlar_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 4},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 6},
            {"part": "sl_win_ashlar_lit_2w", "x": 5, "y": 6},
            {"part": "sl_win_ashlar_lit_2w", "x": 7, "y": 6},
            {"part": "c07_addon_notice_board_2x1", "x": 5, "y": 8},
            {"part": "c48_addon_hawser_bollard_2x1", "x": 7, "y": 8},

            # --- Forward Left 4w Dutch Bell-Gable Counting Tower (`x=0..3, y=0..8`, baseline `y=8`!) ---
            {"part": "c01_chimney_brick_cottage_1x2", "x": 0, "y": 0},
            {"part": "bg_roof_l", "x": 0, "y": 1},
            {"part": "bg_roof_r", "x": 2, "y": 1},
            {"part": "c25_dutch_bell_gable_4x3", "x": 0, "y": 1},
            {
                "macro": "wall_span",
                "x": 0, "y": 4, "w": 4,
                "left": "bg_wall_brick2f_l",
                "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
                "right": "bg_wall_brick2f_r",
            },
            {"part": "c25_win_dutch_cross_2w", "x": 1, "y": 4},
            {
                "macro": "band_span",
                "x": 0, "y": 6, "w": 4,
                "left": "bg_band_l",
                "mids": ["bg_band_m"],
                "right": "bg_band_r",
            },
            {
                "macro": "wall_span",
                "x": 0, "y": 7, "w": 4,
                "left": "bg_wall_slate1f_l",
                "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
                "right": "bg_wall_slate1f_r",
            },
            {"part": "addon_lantern_lit", "x": 0, "y": 7},
            {"part": "cavity_arch_2x2", "x": 1, "y": 7},
            {"part": "c28_sign_crown_ledger_1x1", "x": 3, "y": 7},
        ],
        "doorEvents": [_arch_iron_door(1, 7)],
    })

    # =========================================================================
    # 17. `c48_maritime_compass_museum` — 해양 나침반·항해 유물 박물관
    #     Maritime Compass Museum (`16x10`, xlarge, 1 door)
    #     - `050` Symmetric U-Courtyard Monumental Museum:
    #       Central Recessed Hall (`x=3..12, y=0..8`) with Compass-Rose Portico + Orrery
    #       Flanked by Twin Forward Wings (`x=0..3` & `x=12..15`, `y=2..9`) + Paved Forecourt!
    # =========================================================================
    b17_courtyard_paving = [
        {"part": "tc2_courtyard_floor_mA" if (cx % 2 == 0) else "tc2_courtyard_floor_mB", "x": cx, "y": 9}
        for cx in range(4, 12)
    ]
    buildings.append({
        "id": "c48_maritime_compass_museum",
        "name": "해양 나침반·항해 유물 박물관",
        "enName": "Maritime Compass Museum",
        "description": "황금 나침반 페디먼트 포티코와 유리 천창·천구의가 빛나는 대리석 중앙 전시관 양옆으로 대칭 전진 익랑이 포석 중정을 감싸 안은 대항해 유물·해도 박물관.",
        "cat": "harbour",
        "interior": ["great_hall", "waiting_room"],
        "tags": [
            *CAT48_COMMON_TAGS,
            "해양박물관", "나침반박물관", "항해전시관", "해도박물관", "대리석중정", "유물전시", "대강당", "대합실",
            "maritime-museum", "compass-museum", "nautical-gallery", "courtyard-museum", "great-hall", "waiting-room",
        ],
        "width": 16,
        "height": 10,
        "stamps": [
            {"part": "sl_wall_ashlar_mA", "x": 3, "y": 5},
            {"part": "sl_wall_ashlar_mA", "x": 12, "y": 5},
            {"part": "sl_wall_plinth_m", "x": 3, "y": 7},
            {"part": "sl_wall_plinth_m", "x": 12, "y": 7},
            # --- Central Recessed 10w Exhibition Hall (`x=3..12, y=0..8`, baseline `y=8` = -1 tile N!) ---
            *_marble_parapet_deck(3, 1, 10, 2, marble_tiles, west_parapet=False, east_parapet=False),
            {"part": "c17_roof_orrery_globe_2x2", "x": 4, "y": 1},
            {"part": "c08_crown_estate_cupola_2x2", "x": 7, "y": 0},
            {"part": "c17_roof_brass_telescope_2x2", "x": 10, "y": 1},
            {
                "macro": "wall_span",
                "x": 3, "y": 4, "w": 10,
                "left": "sl_wall_ashlar_mA",
                "mids": ["sl_wall_ashlar_mB", "sl_wall_ashlar_mA"],
                "right": "sl_wall_ashlar_mB",
            },
            {"part": "sl_win_ashlar_lit_2w", "x": 4, "y": 4},
            {"part": "rm_win_rose_oculus_2w", "x": 7, "y": 4},
            {"part": "sl_win_ashlar_lit_2w", "x": 10, "y": 4},
            {
                "macro": "band_span",
                "x": 3, "y": 6, "w": 10,
                "left": "sl_band_cornice_m",
                "mids": ["sl_band_cornice_m"],
                "right": "sl_band_cornice_m",
            },
            {
                "macro": "wall_span",
                "x": 3, "y": 7, "w": 10,
                "left": "sl_wall_plinth_m",
                "mids": ["sl_wall_plinth_m"],
                "right": "sl_wall_plinth_m",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 5},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 7},
            {"part": "c12_ao_seam_left_1x3", "x": 11, "y": 4},
            {"part": "c12_ao_seam_left_1x3", "x": 11, "y": 6},
            {"part": "c17_sign_compass_map_1x1", "x": 5, "y": 7},
            {"part": "c35_crown_compass_pediment_4x2", "x": 6, "y": 5},
            {"part": "ge_portico_col_1x2", "x": 6, "y": 7},
            {"part": "rm_cavity_marble_2x2", "x": 7, "y": 7},
            {"part": "ge_portico_col_1x2", "x": 9, "y": 7},
            {"part": "c06_sign_anchor_1x1", "x": 10, "y": 7},
            # Paved stone museum forecourt (`x=4..11, y=9`) + flanking museum anchor relics (`x=4..5`, `x=10..11`)
            *b17_courtyard_paving,
            {"part": "c35_addon_anchor_chain_2x1", "x": 4, "y": 9},
            {"part": "c08_addon_marble_balustrade_2x1", "x": 10, "y": 9},

            # --- Left Forward 4w Maritime Gallery Wing (`x=0..3, y=2..9`, baseline `y=9`!) ---
            *_marble_parapet_deck(0, 2, 4, 2, marble_tiles),
            {"part": "c11_roof_skylight_2x1", "x": 1, "y": 3},
            {
                "macro": "wall_span",
                "x": 0, "y": 5, "w": 4,
                "left": "sl_wall_ashlar_l",
                "mids": ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"],
                "right": "sl_wall_ashlar_r",
            },
            {"part": "rm_win_pediment_day_2w", "x": 1, "y": 5},
            {
                "macro": "band_span",
                "x": 0, "y": 7, "w": 4,
                "left": "sl_band_cornice_l",
                "mids": ["sl_band_cornice_m"],
                "right": "sl_band_cornice_r",
            },
            {
                "macro": "wall_span",
                "x": 0, "y": 8, "w": 4,
                "left": "sl_wall_plinth_l",
                "mids": ["sl_wall_plinth_m"],
                "right": "sl_wall_plinth_r",
            },
            {"part": "sl_win_ashlar_day_2w", "x": 1, "y": 8},

            # --- Right Forward 4w Cartography Gallery Wing (`x=12..15, y=2..9`, baseline `y=9`!) ---
            *_marble_parapet_deck(12, 2, 4, 2, marble_tiles),
            {"part": "c11_roof_skylight_2x1", "x": 13, "y": 3},
            {
                "macro": "wall_span",
                "x": 12, "y": 5, "w": 4,
                "left": "sl_wall_ashlar_l",
                "mids": ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"],
                "right": "sl_wall_ashlar_r",
            },
            {"part": "rm_win_pediment_day_2w", "x": 13, "y": 5},
            {
                "macro": "band_span",
                "x": 12, "y": 7, "w": 4,
                "left": "sl_band_cornice_l",
                "mids": ["sl_band_cornice_m"],
                "right": "sl_band_cornice_r",
            },
            {
                "macro": "wall_span",
                "x": 12, "y": 8, "w": 4,
                "left": "sl_wall_plinth_l",
                "mids": ["sl_wall_plinth_m"],
                "right": "sl_wall_plinth_r",
            },
            {"part": "sl_win_ashlar_day_2w", "x": 13, "y": 8},
        ],
        "doorEvents": [_arch_iron_door(7, 7, cavity="rm_cavity_marble_2x2")],
    })

    # =========================================================================
    # 18. `c48_coastal_ferry_waiting_pavilion` — 연안 연락선 대합실 파빌리온
    #     Coastal Ferry Waiting Pavilion (`13x9`, large, 1 door)
    #     - Forward Left 5w 2-Story Ferry Ticket & Clock House (`x=0..4, y=0..8`)
    #     - Recessed Right 8w Open Columned Veranda Waiting Pavilion (`x=4..12, y=1..8`)
    # =========================================================================
    buildings.append({
        "id": "c48_coastal_ferry_waiting_pavilion",
        "name": "연안 연락선 대합실 파빌리온",
        "enName": "Coastal Ferry Waiting Pavilion",
        "description": "출항 시각을 알리는 옥상 시계탑 매표소 본동 옆으로, 해무 종루가 얹힌 기와 지붕과 나무 기둥 베란다 마루·승객 벤치가 시원하게 이어진 연안 여객선 대합실 파빌리온.",
        "cat": "harbour",
        "interior": ["waiting_room", "shop"],
        "tags": [
            *CAT48_COMMON_TAGS,
            "연락선대합실", "여객선터미널", "나루터", "매표소", "파빌리온", "대합실", "베란다", "상점",
            "ferry-pavilion", "waiting-pavilion", "ferry-terminal", "ticket-hall", "veranda", "waiting-room", "shop",
        ],
        "width": 13,
        "height": 9,
        "stamps": [
            {"part": "ci_wall_plaster1f_mA", "x": 4, "y": 4},
            {"part": "ci_wall_plaster1f_mA", "x": 4, "y": 6},
            # --- Recessed Right 8w Sheltered Veranda Waiting Pavilion (`x=4..12, y=1..7`, veranda deck `y=7..8`) ---
            {
                "macro": "ridge_span",
                "x": 4, "y": 2, "w": 9,
                "left": "ci_roof_hip_mA", "leftW": 1,
                "mids": ["ci_roof_hip_mB", "ci_roof_hip_mA"],
                "right": "ci_roof_hip_r", "rightW": 2,
            },
            {"part": "c35_cupola_fog_bell_2x2", "x": 8, "y": 1},
            {
                "macro": "band_span",
                "x": 4, "y": 5, "w": 9,
                "left": "lf_wall_frieze_mA",
                "mids": ["lf_wall_frieze_mB", "lf_wall_frieze_mA"],
                "right": "lf_wall_frieze_r",
            },
            {
                "macro": "wall_span",
                "x": 4, "y": 6, "w": 9,
                "left": "ci_wall_plaster1f_mA",
                "mids": ["ci_wall_plaster1f_mB", "ci_wall_plaster1f_mA"],
                "right": "ci_wall_plaster1f_r",
            },
            # Walkable Wooden Veranda Deck (`x=5..12, y=7..8`) + Sheltered Waiting Windows + Posts!
            {"part": "tc2_deck_floor_l", "x": 5, "y": 7},
            *[{"part": "tc2_deck_floor_m", "x": cx, "y": 7} for cx in range(6, 12)],
            {"part": "tc2_deck_floor_r", "x": 12, "y": 7},
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 4},
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 6},
            {"part": "tc2_win_guild_arch_2w", "x": 6, "y": 6},
            {"part": "tc2_win_guild_arch_2w", "x": 9, "y": 6},
            {"part": "lf_veranda_roof_l", "x": 5, "y": 5},
            {"part": "lf_veranda_roof_mA", "x": 6, "y": 5},
            {"part": "lf_veranda_roof_mB", "x": 7, "y": 5},
            {"part": "lf_veranda_roof_mA", "x": 8, "y": 5},
            {"part": "lf_veranda_roof_mB", "x": 9, "y": 5},
            {"part": "lf_veranda_roof_mA", "x": 10, "y": 5},
            {"part": "lf_veranda_roof_mB", "x": 11, "y": 5},
            {"part": "lf_veranda_roof_r", "x": 12, "y": 5},
            {"part": "lf_veranda_post_l", "x": 5, "y": 6},
            {"part": "lf_veranda_post_r", "x": 12, "y": 6},
            {"part": "c01_addon_mailbox_bench_1x2", "x": 6, "y": 7},
            {"part": "c02_addon_goods_crates_2x1", "x": 7, "y": 8},
            {"part": "c22_addon_ferry_oars_2x1", "x": 10, "y": 8},

            # --- Forward Left 5w 2-Story Ferry Ticket & Clock House (`x=0..4, y=0..8`, baseline `y=8`!) ---
            *_flat_parapet_deck(0, 1, 5, 2, whitewash_tiles),
            {"part": "c19_roof_civic_clock_2x2", "x": 1, "y": 0},
            {
                "macro": "wall_span",
                "x": 0, "y": 4, "w": 5,
                "left": "ci_wall_plaster2f_l",
                "mids": ["ci_wall_plaster2f_mA", "ci_wall_plaster2f_mB"],
                "right": "ci_wall_plaster2f_r",
            },
            {"part": "c18_win_blue_shutter_2w", "x": 1, "y": 4},
            {"part": "c06_win_porthole_1w", "x": 3, "y": 4},
            *_terra_eave_span(0, 6, 5, right_cap=True),
            {
                "macro": "wall_span",
                "x": 0, "y": 7, "w": 5,
                "left": "ci_wall_plaster1f_l",
                "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"],
                "right": "ci_wall_plaster1f_r",
            },
            {"part": "c23_sign_ferry_boat_1x1", "x": 0, "y": 7},
            {"part": "cavity_double_2x2", "x": 1, "y": 7},
            {"part": "addon_lantern_lit", "x": 3, "y": 7},
            {"part": "c18_addon_buoy_ropes_1x2", "x": 4, "y": 7},
        ],
        "doorEvents": [_double_door(1, 7)],
    })

    # =========================================================================
    # 19. `c48_seawall_breakwater_guardhouse` — 방파제 해벽 수비대 초소
    #     Sea-Wall Breakwater Guardhouse (`13x9`, large, 1 door)
    #     - Forward Left 4w Basalt Marine-Beacon Bastion (`x=0..3, y=0..8`)
    #     - Recessed Right 9w Fortified Granite Sea-Wall Guardhouse (`x=3..12, y=1..7`)
    # =========================================================================
    buildings.append({
        "id": "c48_seawall_breakwater_guardhouse",
        "name": "방파제 해벽 수비대 초소",
        "enName": "Sea-Wall Breakwater Guardhouse",
        "description": "폭풍 해일을 막아내는 현무암 방파제 보루 위에 해상 등명 큐폴라가 빛나고, 우측 화강암 성벽 초소에 봉화대와 총안·수문 계측벽을 갖춘 외항 방파제 수비대.",
        "cat": "harbour",
        "interior": ["guard_room", "lighthouse"],
        "tags": [
            *CAT48_COMMON_TAGS,
            "방파제초소", "해벽수비대", "항구수비대", "해안요새", "봉화대", "보루", "경비실", "등대",
            "breakwater", "seawall-guardhouse", "harbour-bastion", "coastal-fort", "guard-room", "lighthouse",
        ],
        "width": 13,
        "height": 9,
        "stamps": [
            {"part": "cf_wall_granite_mA", "x": 3, "y": 4},
            {"part": "cf_wall_granite_pmA", "x": 3, "y": 6},
            # --- Recessed Right 9w Fortified Granite Sea-Wall Curtain (`x=3..12, y=1..7`, baseline `y=7`!) ---
            *_flat_parapet_deck(3, 2, 10, 2, seawall_granite_tiles, west_parapet=False),
            {"part": "c18_roof_beacon_brazier_2x2", "x": 6, "y": 1},
            {"part": "c21_roof_flagpole_1x2", "x": 10, "y": 1},
            {
                "macro": "band_span",
                "x": 3, "y": 5, "w": 10,
                "left": "sl_band_cornice_m",
                "mids": ["sl_band_cornice_m"],
                "right": "sl_band_cornice_r",
            },
            {"part": "c34_machicolation_corbel_2x1", "x": 6, "y": 5},
            {"part": "c34_machicolation_corbel_2x1", "x": 9, "y": 5},
            {
                "macro": "wall_span",
                "x": 3, "y": 6, "w": 10,
                "left": "cf_wall_granite_pmA",
                "mids": ["cf_wall_granite_pmB", "cf_wall_granite_pmA"],
                "right": "cf_wall_granite_pr",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 4},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 6},
            {"part": "c09_banner_shield_1x2", "x": 5, "y": 6},
            {"part": "cavity_arch_2x2", "x": 6, "y": 6},
            {"part": "c09_sign_guard_crest_1x1", "x": 8, "y": 6},
            {"part": "c34_win_culverin_embrasure_2x2", "x": 9, "y": 6},
            {"part": "c09_banner_shield_1x2", "x": 11, "y": 6},
            # Breakwater apron (`y=8`, keeping `x=6..7` guard door walk-up open!)
            {"part": "c48_addon_hawser_bollard_2x1", "x": 4, "y": 8},
            {"part": "c34_addon_cannonballs_powder_2x1", "x": 8, "y": 8},
            {"part": "c23_quay_pier_wall_2x1", "x": 10, "y": 8},

            # --- Forward Left 4w Basalt Beacon Bastion (`x=0..3, y=0..8`, baseline `y=8`!) ---
            *_flat_parapet_deck(0, 1, 4, 2, basalt_tiles),
            {"part": "c48_cupola_marine_beacon_2x2", "x": 1, "y": 0},
            {
                "macro": "wall_span",
                "x": 0, "y": 4, "w": 4,
                "left": "cf_wall_basalt_l",
                "mids": ["cf_wall_basalt_mA", "cf_wall_basalt_mB"],
                "right": "cf_wall_basalt_r",
            },
            {"part": "cf_win_basalt_2w", "x": 1, "y": 4},
            *_slate_eave_span(0, 6, 4, right_cap=True),
            {
                "macro": "wall_span",
                "x": 0, "y": 7, "w": 4,
                "left": "cf_wall_basalt_pl",
                "mids": ["cf_wall_basalt_pmA", "cf_wall_basalt_pmB"],
                "right": "cf_wall_basalt_pr",
            },
            {"part": "c48_wall_tide_waterwall_2x2", "x": 1, "y": 7},
        ],
        "doorEvents": [_arch_iron_door(6, 6)],
    })

    # =========================================================================
    # 20. `c48_sea_captains_terrace_villa` — 은퇴 선장의 해안 전망 테라스 저택
    #     Retired Sea-Captain's Terrace Villa (`14x9`, large, 1 door)
    #     - Recessed Left 6w Vine-Pergola & Loggia Coastal Terrace Wing (`x=0..6, y=1..7`)
    #     - Forward Right 8w 2-Story Marble-Gazebo Belvedere Villa (`x=6..13, y=0..8`)
    # =========================================================================
    buildings.append({
        "id": "c48_sea_captains_terrace_villa",
        "name": "은퇴 선장의 해안 전망 테라스 저택",
        "enName": "Retired Sea-Captain's Terrace Villa",
        "description": "수평선을 조망하는 대리석 정자와 황동 망원경을 얹은 2층 본채 옆으로, 덩굴 파고라와 해시계 테라스·아치 로지아 정원이 단차지게 펼쳐진 노선장의 품격 있는 해안 별장.",
        "cat": "harbour",
        "interior": ["house", "great_hall"],
        "tags": [
            *CAT48_COMMON_TAGS,
            "선장저택", "해안별장", "테라스빌라", "전망저택", "로지아", "덩굴파고라", "민가", "대강당",
            "captains-villa", "terrace-villa", "coastal-villa", "belvedere", "sea-captain", "house", "great-hall",
        ],
        "width": 14,
        "height": 9,
        "stamps": [
            {"part": "rm_wall_rustic1f_mA", "x": 6, "y": 4},
            {"part": "rm_wall_rustic1f_mA", "x": 6, "y": 6},
            # --- Recessed Left 6w Vine-Pergola & Loggia Terrace Wing (`x=0..6, y=1..7`, baseline `y=7`!) ---
            *_marble_parapet_deck(0, 2, 7, 2, whitewash_tiles, east_parapet=False),
            {"part": "c41_roof_pergola_vines_3x2", "x": 1, "y": 1},
            {"part": "c41_roof_brass_sundial_2x2", "x": 4, "y": 2},
            *_terra_eave_span(0, 5, 6, right_cap=False),
            {
                "macro": "wall_span",
                "x": 0, "y": 6, "w": 7,
                "left": "c26_wall_stucco_l",
                "mids": ["c26_wall_stucco_m"],
                "right": "c26_wall_stucco_m",
            },
            {"part": "c26_loggia_arch_2x2", "x": 1, "y": 6},
            {"part": "c18_win_blue_shutter_2w", "x": 3, "y": 6},
            {"part": "c12_ao_seam_left_1x3", "x": 5, "y": 3},
            {"part": "c12_ao_seam_left_1x3", "x": 5, "y": 5},
            {"part": "c26_addon_amphora_citrus_2x1", "x": 1, "y": 8},
            {"part": "c08_addon_marble_balustrade_2x1", "x": 3, "y": 8},

            # --- Forward Right 8w 2-Story Captain's Belvedere Villa (`x=6..13, y=0..8`, baseline `y=8`!) ---
            *_marble_parapet_deck(6, 1, 8, 2, marble_tiles),
            {"part": "c20_roof_marble_gazebo_3x2", "x": 7, "y": 0},
            {"part": "c17_roof_brass_telescope_2x2", "x": 11, "y": 1},
            {
                "macro": "wall_span",
                "x": 6, "y": 4, "w": 8,
                "left": "rm_wall_marble2f_l",
                "mids": ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"],
                "right": "rm_wall_marble2f_r",
            },
            {"part": "c08_win_french_balcony_2w", "x": 7, "y": 4},
            {"part": "c18_win_blue_shutter_2w", "x": 10, "y": 4},
            {
                "macro": "band_span",
                "x": 6, "y": 6, "w": 8,
                "left": "rm_band_l",
                "mids": ["rm_band_m"],
                "right": "rm_band_r",
            },
            {
                "macro": "wall_span",
                "x": 6, "y": 7, "w": 8,
                "left": "rm_wall_rustic1f_l",
                "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
                "right": "rm_wall_rustic1f_r",
            },
            {"part": "c18_sign_helm_1x1", "x": 7, "y": 7},
            {"part": "rm_cavity_marble_2x2", "x": 8, "y": 7},
            {"part": "addon_lantern_lit", "x": 10, "y": 7},
            {"part": "ci_win_green_flowerbox_2w", "x": 11, "y": 7},
            {"part": "c18_addon_buoy_ropes_1x2", "x": 13, "y": 7},
        ],
        "doorEvents": [_arch_iron_door(8, 7, cavity="rm_cavity_marble_2x2")],
    })

    assert len(buildings) == 20, f"Expected 20 buildings, got {len(buildings)}"
    return buildings


def main() -> None:
    new_parts = author_c48_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])
    buildings = build_20_harbour_maritime_buildings()
    pack_doc = emit_pack_outputs(
        PACK_SLUG,
        PACK_TITLE,
        OUT_DIR,
        buildings,
        lib,
        featured_gif_index=4,  # 05. Stone Square Coastal Lighthouse (dual animated doors!)
    )
    summary_rows = [
        f"  - {b['id']:38s} {b['width']:2d}x{b['height']:2d}  tier={b['tier']:6s}  doors={len(b['doorEvents'])}  dual={b['dualCells']:2d}  pdiff={b['pixelDiff']}"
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
