#!/usr/bin/env python3
"""Category 35 (`cat35_port_shipyard_island` — 조선소·건선거·낙도등대·밀수선술집·해양산업 10종) Builder.

Built strictly to the `building-gen-v2` 2-Layer Modular Architecture & Spatial Depth Laws (SD1–SD5):
- Part A: Authors 9 brand-new high-craft 16px signature maritime, shipyard & island parts (`c35_*`)
  strictly locked to the 91-color `beodeul-city.json` palette (`pv=0`, `av=0`, `#000000=0px`,
  binary alpha `{0, 255}`):
  1. `c35_drydock_hull_bay_4x2`       — Open shipwright drydock bay with curved oak hull ribs on keel blocks (`4x2` opaque)
  2. `c35_addon_rolled_sails_3x1`     — Sail-loft bleached canvas rolls, blue stitch bands & tackle blocks (`3x1` overlay)
  3. `c35_addon_anchor_chain_2x1`     — Heavy Admiralty forged iron anchor, stud-link chain heap & buoy (`2x1` overlay)
  4. `c35_cupola_fog_bell_2x2`        — Whitewashed rooftop harbour belfry with verdigris cap & brass fog-bell (`2x2` overlay)
  5. `c35_addon_fish_drying_rack_2x2` — Driftwood A-frame two-tier fish-drying rack with silver cod & kippers (`2x2` overlay)
  6. `c35_crown_compass_pediment_4x2` — Carved coastal limestone pediment with gilded 8-point compass rose (`4x2` overlay)
  7. `c35_sign_smuggler_wheel_1x1`    — Hanging dark-oak ship-wheel & brass spyglass smuggler tavern sign (`1x1` overlay)
  8. `c35_addon_tar_cauldron_2x2`     — Maritime pitch & boiling tar-cauldron lean-to shed with firelight (`2x2` overlay)
  9. `c35_slab_seawall_granite_a`     — Salt-weathered coastal blue-granite & lichen flat-roof paving slab (`1x1` opaque)

- Part B: Assembles 10 genuinely distinct shipyard, island lighthouse, smuggler pub & maritime buildings
  (`cat: "harbour"`), enforcing ±1~2 tile depth offsets (SD1) with contact AO seams, unified roof/material
  cohesion (SD2), true 3/4 volume & `026` stepped flat-roof benchmarks (SD3–SD4), and `pixelDiff=0` 2-layer
  compilation with hero-scaled animated doors (SD5).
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

PACK_SLUG = "cat35_port_shipyard_island"
PACK_TITLE = "조선소·건선거·낙도등대·밀수선술집 10종"
OUT_DIR = BGEN_ROOT / "catalog100" / PACK_SLUG
PARTS_DIR = OUT_DIR / "parts"

# =============================================================================
# Locked 91-Color `beodeul-city.json` Palette Tokens (zero #000000, binary alpha)
# =============================================================================

# Deep shadows & forged iron / coastal basalt-granite ramp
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

# Coastal Limestone / Sunlit Whitewash / Bleached Sailcloth ramp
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

# Nautical Indigo / Cobalt / Sea-Teal / Silver Fish ramp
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

# Maritime Crimson / Brick Furnace / Buoy Coral-Flame ramp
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

# Seasoned Shipwright Oak / Steamed Ribs / Hemp Hawser / Brass & Firelight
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

# Sea-Verdigris Copper & Coastal Lichen Greens
F0 = pal_color("#3f723e")
F1 = pal_color("#618c3b")
F2 = pal_color("#729c44")
F3 = pal_color("#84ab52")
F_HI = pal_color("#8bb14e")

CAT35_COMMON_TAGS = [
    "버들항",
    "항구",
    "해안",
    "섬",
    "부두",
    "단차",
    "해양",
    "선착장",
    "beodeul",
    "harbour",
    "port",
    "island",
    "maritime",
    "coastal",
    "shipyard",
    "waterfront",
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
# PART A — AUTHOR 9 NEW MARITIME, SHIPYARD & ISLAND SIGNATURE PARTS (`c35_*`)
# =============================================================================


def _build_drydock_hull_bay_4x2() -> Image.Image:
    """`4x2` (`64x32`) Opaque open shipwright drydock bay with curved steamed-oak boat hull ribs."""
    cv = GridCanvas(4, 2)

    # 1. Outer stone-and-timber masonry piers (`x=0..4` and `x=59..63`) + drydock floor (`y=25..31`)
    for y in range(32):
        for x in range(64):
            if x < 5 or x >= 59:
                # Heavy dressed stone pier columns with mortar joints
                joint = (y % 6 == 0)
                if joint:
                    c = I2
                elif x in (0, 59):
                    c = LM_PALE if y % 6 in (1, 2) else I7
                elif x in (4, 63):
                    c = I2
                else:
                    c = I6 if (x + y) % 3 != 0 else LM_MORTAR
            elif y < 4:
                # Massive horizontal oak drydock bressummer lintel beam (`y=0..3`)
                c = G_PALE if y == 0 else (W_HI if y == 1 else (W5 if y == 2 else W1))
            elif y >= 25:
                # Stone slipway floor & timber keel-trench planks (`y=25..31`)
                if y == 25:
                    c = I2
                elif y >= 30:
                    c = I3 if (x % 8 != 0) else I1
                else:
                    plank = ((x + (y % 2) * 4) % 8 == 0)
                    c = I4 if plank else (I5 if (x + y) % 2 == 0 else LM_DK)
            else:
                # Recessed workshop interior wall (`y=4..24`): warm mid-dark timber planks (keep dark0 low!)
                plank_h = (y % 4 == 0)
                if y <= 6:
                    c = W1 if plank_h else W2
                else:
                    c = W2 if plank_h else (W3 if (x // 6 + y // 4) % 2 == 0 else W4)
            cv.px(x, y, c)

    # 2. Diagonal timber knee-braces under drydock beam (`left x=5..11, y=4..10`, `right x=52..58, y=4..10`)
    for d in range(7):
        cv.hline(5, 11 - d, 4 + d, W6 if d < 3 else W4)
        cv.px(11 - d, 4 + d, W_HI)
        cv.hline(52 + d, 58, 4 + d, W5 if d < 3 else W3)
        cv.px(52 + d, 4 + d, W7)
    # Iron bolt plates on lintel (`x=14, 31, 32, 49`, `y=1..2`)
    for bx in (14, 31, 32, 49):
        cv.px(bx, 1, I7)
        cv.px(bx, 2, I1)

    # 3. Warm hanging brass shipwright lantern in upper center (`x=30..33, y=4..9`)
    cv.vline(31, 4, 5, I5)
    cv.rect(30, 6, 33, 8, G_GOLD)
    cv.px(31, 6, WHT)
    cv.px(31, 7, G_PALE)
    cv.hline(30, 33, 9, W6)

    # 4. Heavy oak keel-blocks along slipway floor (`y=24..28`) + continuous straight keel spine (`y=23..24`)
    for kx in (13, 21, 29, 37, 45, 51):
        cv.rect(kx, 25, kx + 2, 28, W3)
        cv.hline(kx, kx + 2, 25, W7)
        cv.px(kx + 3, 28, I1)
    cv.hline(10, 53, 23, W_HI)
    cv.hline(9, 54, 24, W5)

    # 5. Sweeping 3/4 Carvel/Ribbed Ship Hull Under Construction (`x=8..55, y=8..24`)!
    #    - Stempost prow on left (`x=8..12, y=7..23`), Sternpost & transom on right (`x=51..55, y=8..23`)
    #    - 9 curved steamed-oak frame ribs rising symmetrically with sunlit bevels!
    cx = 31.5
    # Back gunwale sheer stringer (`y=11..13`)
    for x in range(10, 54):
        u = abs(x - cx) / 22.0
        yb = int(round(12.5 - 3.2 * (u ** 1.5)))
        cv.px(x, yb, W7 if x < 36 else W5)
        cv.px(x, yb + 1, W3)

    # 9 Curved Steamed-Oak Frame Ribs (`rx` positions across hull)
    rib_xs = [13, 17, 22, 27, 32, 37, 42, 46, 50]
    for rx in rib_xs:
        u = abs(rx - cx) / 22.0
        y_top = int(round(11.0 - 2.6 * (u ** 1.5)))
        for y in range(y_top, 23):
            # Rib curves outward mid-hull then tucks into keel at y=23
            t = (y - y_top) / max(1.0, float(23 - y_top))
            curve_dx = int(round(-1.6 * math.sin(math.pi * t))) if rx < cx else int(round(1.6 * math.sin(math.pi * t)))
            gx = rx + curve_dx
            cv.px(gx, y, G_PALE if y <= y_top + 3 else W_HI)
            cv.px(gx + 1, y, W6 if rx < 40 else W4)

    # Lower partial cedar hull strakes already planked along bilge (`y=18..22`) + bright front sheer rail!
    for x in range(10, 54):
        u = abs(x - cx) / 22.0
        y_sheer = int(round(15.0 - 3.8 * (u ** 1.5)))
        # Bright sunlit sheer clamp rail tying all ribs together
        cv.px(x, y_sheer, G_PALE if x < 38 else W_HI)
        cv.px(x, y_sheer + 1, W6)
        # Lower hull planks near keel (`y=20..22`) leaving upper ribs dramatically exposed!
        y_plank_top = int(round(20.0 - 2.5 * (u ** 1.6)))
        for y in range(y_plank_top, 23):
            c = W8 if (y - y_plank_top) == 0 else (W6 if x < 38 else W4)
            if (x + y) % 7 == 0:
                c = W_HI  # brass/oak treenail peg highlight
            cv.px(x, y, c)

    # Proud curved oak stempost (left prow `x=7..11, y=6..23`) & sternpost (`x=52..56, y=7..23`)
    for dy in range(17):
        px_l = 7 + (dy * dy) // 75
        cv.px(px_l, 6 + dy, G_PALE if dy < 8 else W_HI)
        cv.px(px_l + 1, 6 + dy, W7)
        px_r = 55 - (dy * dy) // 75
        cv.px(px_r, 7 + dy, W_HI if dy < 7 else W6)
        cv.px(px_r + 1, 7 + dy, W3)

    # Foreground wood shavings & shipwright sawhorse plank (`x=18..27, y=28..30`)
    cv.hline(18, 27, 28, G_PALE)
    cv.hline(18, 27, 29, W6)
    cv.px(19, 30, W3)
    cv.px(26, 30, W3)
    for sx, sy in [(11, 29), (33, 29), (35, 30), (47, 29)]:
        cv.px(sx, sy, G_PALE)

    return cv.to_opaque_image()


def _build_addon_rolled_sails_3x1() -> Image.Image:
    """`3x1` (`48x16`) Sail-loft bleached canvas rolls, indigo stitch bands & wooden rigging blocks."""
    cv = GridCanvas(3, 1)

    # Ground/deck shadow (`x=2..45, y=14..15`)
    cv.hline(2, 45, 14, SHD0)
    cv.hline(4, 44, 15, I0)

    # Low seasoned-oak sail-airing trestle bench (`x=2..33, y=11..13`)
    cv.hline(2, 33, 11, W7)
    cv.hline(2, 33, 12, W3)
    for lx in (4, 14, 23, 31):
        cv.rect(lx, 12, lx + 1, 14, W4)
        cv.px(lx, 12, W_HI)

    # Long Rear Bleached Mainsail Roll (`x=3..32, y=3..7`)
    for y in range(3, 8):
        for x in range(3, 33):
            if y == 3:
                c = WHT if x % 5 != 0 else CRM
            elif y in (4, 5):
                c = LM_PALE if (x + y) % 3 != 0 else WHT
            elif y == 6:
                c = LM_MID
            else:
                c = LM_DK
            cv.px(x, y, c)
    # Nautical cobalt reef-band stripes & golden hemp gaskets on rear roll!
    for gx in (8, 16, 24):
        cv.vline(gx, 3, 6, G_PALE)
        cv.px(gx, 7, W6)
    for bx in (11, 12, 20, 21):
        cv.px(bx, 4, B5)
        cv.px(bx, 5, B4)
    # Spiral canvas end-cap at `x=30..32, y=4..6`
    cv.rect(30, 4, 32, 6, LM_SHD)
    cv.px(31, 5, W3)
    cv.px(30, 4, WHT)

    # Front Shorter Jib Sail Roll (`x=5..27, y=7..11`) with crimson storm-jib corner patch!
    for y in range(7, 12):
        for x in range(5, 28):
            is_crimson_clew = x >= 22 and y in (8, 9, 10)
            if is_crimson_clew:
                c = R_FLAME if y == 8 else (R_CORAL if y == 9 else R_DEEP)
            elif y == 7:
                c = WHT
            elif y in (8, 9):
                c = LM_SUN if x < 18 else LM_PALE
            elif y == 10:
                c = LM_SHD
            else:
                c = LM_DK
            cv.px(x, y, c)
    for gx in (10, 18):
        cv.vline(gx, 7, 10, W_HI)
        cv.px(gx, 11, W4)
    # Brass clew cringle ring on crimson patch (`x=25, y=9`)
    cv.px(25, 9, G_GOLD)
    cv.px(24, 8, G_PALE)

    # Right tile (`x=34..45, y=4..13`): Coiled Golden Hemp Halyard & Twin Wooden Pulley Blocks!
    rcx, rcy = 39.5, 10.2
    for y in range(6, 14):
        for x in range(34, 46):
            d = math.hypot((x - rcx) * 0.85, (y - rcy) * 1.3)
            if d <= 4.0:
                if d < 1.1:
                    c = W2
                elif int(round(d * 1.7)) % 2 == 0:
                    c = G_PALE if x < 40 else W_HI
                else:
                    c = W7 if x < 40 else W4
                cv.px(x, y, c)
    # Hardwood double-sheave pulley block & brass hook resting atop coil (`x=36..42, y=3..6`)
    cv.rect(36, 4, 40, 6, W6)
    cv.hline(36, 40, 4, W_HI)
    cv.px(38, 5, I7)
    cv.px(41, 4, I8)
    cv.px(42, 4, I5)
    cv.px(42, 5, I2)

    return cv.to_overlay_image()


def _build_addon_anchor_chain_2x1() -> Image.Image:
    """`2x1` (`32x16`) Heavy Admiralty forged iron anchor, stud-link chain pile & painted mooring buoy."""
    cv = GridCanvas(2, 1)

    # Heavy timber dock skids & contact shadow (`x=2..29, y=13..15`)
    cv.rect(2, 14, 29, 15, I0)
    cv.hline(3, 28, 13, W4)
    cv.hline(4, 15, 12, W6)

    # 1. Center-Right (`x=12..24, y=6..13`): Heaped Pile of Heavy Forged Iron Stud-Link Anchor Chain!
    links = [
        (13, 11), (16, 11), (19, 11), (22, 11),
        (14, 9), (17, 9), (20, 9),
        (15, 7), (18, 7),
    ]
    for lx, ly in links:
        cv.rect(lx, ly, lx + 2, ly + 2, I2)
        cv.px(lx, ly, I8)
        cv.px(lx + 1, ly, I6)
        cv.px(lx + 2, ly + 2, I0)

    # 2. Far-Right (`x=24..29, y=5..13`): Red-and-White Iron Spherical Harbour Mooring Buoy
    bcx, bcy = 26.5, 9.2
    for y in range(5, 14):
        for x in range(23, 30):
            d = math.hypot(x - bcx, y - bcy)
            if d <= 3.4:
                if y in (8, 9):
                    c = WHT if x <= 26 else LM_MID
                else:
                    c = R_FLAME if (x <= 25 and y <= 7) else (R_CORAL if x <= 27 else R_DEEP)
                cv.px(x, y, c)
    cv.px(26, 5, I7)  # top iron lifting ring

    # 3. Left (`x=2..14, y=0..13`): Massive Forged Iron Admiralty Anchor leaning diagonally!
    # Top iron shackle ring (`x=7..10, y=0..2`)
    cv.hline(8, 9, 0, WHT)
    cv.px(7, 1, I7)
    cv.px(10, 1, I4)
    cv.hline(8, 9, 2, I5)
    # Heavy seasoned-oak & iron-banded stock crossbar (`x=3..14, y=3..4`)
    cv.hline(3, 14, 3, W_HI)
    cv.hline(3, 14, 4, W4)
    cv.px(6, 3, I6)
    cv.px(11, 3, I3)
    # Thick forged-iron vertical/diagonal shank (`x=8..9, y=2..12`)
    for y in range(2, 13):
        cv.px(8, y, I8 if y < 8 else I6)
        cv.px(9, y, I2)
    # Broad curved twin crown arms & sharp triangular flukes (`x=2..14, y=8..13`)
    for x in range(3, 14):
        cy = 12 - abs(x - 8) // 2
        cv.px(x, cy, I7 if x <= 8 else I4)
        cv.px(x, cy + 1, I1)
    # Left & Right broad forged palms (`(2..4, 8..10)` and `(12..14, 8..10)`)
    cv.rect(2, 8, 4, 9, I8)
    cv.px(2, 10, I5)
    cv.rect(12, 8, 14, 9, I5)
    cv.px(14, 10, I2)

    return cv.to_overlay_image()


def _build_cupola_fog_bell_2x2() -> Image.Image:
    """`2x2` (`32x32`) Whitewashed rooftop harbour belfry with verdigris-copper cap & gleaming brass fog-bell."""
    cv = GridCanvas(2, 2)

    # 1. Moulded whitewashed stone rooftop curb & base plinth (`x=5..26, y=24..29`) + shadow
    cv.hline(6, 27, 29, I0)
    cv.vline(27, 25, 29, I0)
    cv.rect(5, 24, 26, 28, LM_PALE)
    cv.hline(5, 26, 24, WHT)
    cv.hline(5, 26, 28, LM_DK)
    cv.vline(5, 24, 28, WHT)
    cv.vline(26, 24, 28, LM_SHD)
    # Louvered stone/slate base courses (`x=7..24, y=25..27`)
    cv.rect(7, 25, 24, 27, LM_MID)
    cv.hline(8, 23, 26, LM_WARM)

    # 2. Four Whitewashed Timber Belfry Corner Posts (`x=7..8, 23..24`, `y=13..24`) + dark belfry depth
    cv.rect(9, 13, 22, 23, B1)  # deep maritime sky/shadow behind bell
    # Rear posts (`x=10, 21`)
    cv.vline(10, 14, 23, LM_SHD)
    cv.vline(21, 14, 23, LM_DK)
    # Front sunlit whitewashed posts (`x=7..8` and `x=23..24`) + arched top lintel (`y=13..14`)
    for px0, c_hi, c_sh in ((7, WHT, LM_MID), (23, LM_PALE, LM_DK)):
        cv.vline(px0, 13, 23, c_hi)
        cv.vline(px0 + 1, 13, 23, c_sh)
    cv.hline(7, 24, 13, LM_PALE)
    cv.hline(9, 22, 14, LM_DK)
    # Whitewashed low safety rail (`y=22..23`)
    cv.hline(9, 22, 22, WHT)
    cv.hline(9, 22, 23, LM_MID)

    # 3. Gleaming Cast-Brass Harbour Fog-Bell (`x=11..20, y=14..21`) + clapper & pull-rope!
    cv.rect(14, 14, 17, 15, I5)  # iron headstock yoke
    for y in range(15, 22):
        flare = 0 if y <= 17 else (1 if y <= 19 else 2)
        xl, xr = 13 - flare, 18 + flare
        for x in range(xl, xr + 1):
            if x <= xl + 1:
                c = WHT if y in (16, 17, 20) else G_PALE
            elif x <= 16:
                c = G_GOLD
            elif x <= xr - 1:
                c = W8 if y < 20 else G_GOLD
            else:
                c = W5
            cv.px(x, y, c)
    # Bell lip highlight (`y=21`) + round brass clapper (`x=15..16, y=22`) + pull-lanyard (`x=20, y=16..22`)
    cv.hline(11, 16, 21, G_PALE)
    cv.px(15, 22, G_GOLD)
    cv.px(16, 22, W6)
    cv.vline(20, 15, 21, LM_SAND)

    # 4. Verdigris-Copper Hipped/Octagonal Belfry Canopy (`x=4..27, y=4..12`) + Brass Ball Finial!
    for y in range(5, 13):
        t = (y - 5) / 7.0
        half_w = 2.0 + t * 9.8
        cx = 15.5
        xl, xr = int(round(cx - half_w)), int(round(cx + half_w))
        for x in range(xl, xr + 1):
            rel = (x - cx) / max(1.0, half_w)
            if y == 12:
                # Molded copper/whitewash eave rim
                c = WHT if rel < -0.1 else (LM_PALE if rel < 0.4 else LM_MID)
            elif abs(rel + 0.35) < 0.08 or abs(rel - 0.35) < 0.08:
                # Standing-seam bronze ribs
                c = W_HI if rel < 0 else W5
            elif rel < -0.35:
                c = F_HI if (x + y) % 3 != 0 else G_PALE
            elif rel < 0.15:
                c = F2 if (x + y) % 2 == 0 else F3
            elif rel < 0.60:
                c = F1
            else:
                c = F0 if y < 10 else TEAL_DK
            cv.px(x, y, c)

    # Brass finial spire & wind-pennant (`x=14..19, y=0..5`)
    cv.rect(15, 2, 16, 4, G_GOLD)
    cv.px(15, 2, WHT)
    cv.px(15, 0, G_PALE)
    cv.px(15, 1, G_GOLD)
    cv.hline(17, 19, 1, R_CORAL)
    cv.px(17, 2, R_BRT)

    return cv.to_overlay_image()


def _build_addon_fish_drying_rack_2x2() -> Image.Image:
    """`2x2` (`32x32`) Driftwood A-frame two-tier fish-drying rack (`덕장`) with silver cod & golden kippers."""
    cv = GridCanvas(2, 2)

    # Ground shadow under A-frame legs & salt basket (`y=29..31`)
    cv.rect(1, 29, 8, 30, SHD0)
    cv.rect(23, 29, 30, 30, SHD0)
    cv.rect(9, 28, 21, 30, SHD0)

    # 1. Sturdy Driftwood A-Frame Side Trestles (`left x=2..5`, `right x=26..29`, `y=4..29`)
    for step in range(25):
        y = 5 + step
        # Front leg slants slightly outward, back brace slants inward
        lx = 4 - step // 10
        rx = 26 + step // 10
        cv.px(lx, y, W_HI)
        cv.px(lx + 1, y, W6)
        cv.px(lx + 2, y, W2)
        cv.px(rx, y, W7)
        cv.px(rx + 1, y, W4)
        cv.px(rx + 2, y, W1)
    # Rope lashings at A-frame peaks (`y=5..6`)
    cv.rect(3, 4, 6, 6, G_PALE)
    cv.rect(25, 4, 28, 6, W_HI)

    # 2. Two Horizontal Spruce Drying Poles: Upper Tier (`y=6..7`) & Lower Tier (`y=16..17`)
    for py in (6, 16):
        cv.hline(1, 30, py, G_PALE)
        cv.hline(1, 30, py + 1, W4)

    # 3. Upper Tier (`y=8..14`): 5 Split Silver-Blue Sea Cod & Mackerel hanging by tail twine!
    upper_fish_xs = [7, 11, 15, 19, 23]
    for idx, fx in enumerate(upper_fish_xs):
        cv.px(fx + 1, 8, G_PALE)  # hemp twine loop
        # Forked tail at top (`y=8..9`) + plump fish body (`y=9..13`) + head (`y=14`)
        cv.px(fx, 8, B6)
        cv.px(fx + 2, 8, B4)
        for dy in range(5):
            y = 9 + dy
            if idx % 2 == 0:
                # Glistening silver-blue cod
                cv.px(fx, y, WHT if dy in (1, 2) else B6)
                cv.px(fx + 1, y, B5 if dy < 3 else B4)
                cv.px(fx + 2, y, B3)
            else:
                # Prized sea-bream / split red-gold salmon
                cv.px(fx, y, LM_PALE if dy == 1 else R_FLAME)
                cv.px(fx + 1, y, R_CORAL)
                cv.px(fx + 2, y, R_DEEP)
        cv.px(fx + 1, 14, B2 if idx % 2 == 0 else R_DK)

    # 4. Lower Tier (`y=18..24`): 5 Golden-Amber Smoked Kippers & Silver Herring!
    lower_fish_xs = [6, 10, 14, 18, 22]
    for idx, fx in enumerate(lower_fish_xs):
        cv.px(fx + 1, 18, W_HI)
        for dy in range(5):
            y = 19 + dy
            if idx % 2 == 0:
                # Golden smoked kipper
                cv.px(fx, y, G_PALE if dy in (1, 2) else G_GOLD)
                cv.px(fx + 1, y, W8 if dy < 3 else W7)
                cv.px(fx + 2, y, W4)
            else:
                # Silver-blue herring
                cv.px(fx, y, WHT if dy == 1 else B6)
                cv.px(fx + 1, y, B4)
                cv.px(fx + 2, y, TEAL_DK)
        cv.px(fx + 1, 24, W3 if idx % 2 == 0 else B2)

    # 5. Coarse Sea-Salt Wooden Tub resting beneath the rack (`x=10..20, y=24..29`)
    cv.rect(10, 25, 20, 29, W5)
    cv.hline(11, 19, 25, WHT)  # white curing salt mound inside tub!
    cv.hline(12, 18, 24, WHT)
    cv.px(15, 25, CRM)
    cv.hline(10, 20, 26, W_HI)  # wooden tub rim
    cv.hline(10, 20, 28, I3)    # iron hoop
    cv.vline(20, 26, 29, W2)

    return cv.to_overlay_image()


def _build_crown_compass_pediment_4x2() -> Image.Image:
    """`4x2` (`64x32`) Carved coastal limestone pediment with gilded 8-point nautical compass rose."""
    cv = GridCanvas(4, 2)

    # 1. Triangular Classical Limestone Pediment (`x=1..62, y=4..29`) + bottom dentil cornice (`y=26..30`)
    cx = 31.5
    for y in range(4, 27):
        t = (y - 4) / 22.0  # 0 at apex -> 1 at cornice base
        half_w = 2.0 + t * 28.5
        xl, xr = int(round(cx - half_w)), int(round(cx + half_w))
        for x in range(xl, xr + 1):
            dist_edge = min(x - xl, xr - x)
            if dist_edge <= 1:
                # Crisp sunlit-left / shaded-right raking stone geison cornice!
                c = WHT if x < cx else LM_PALE
            elif dist_edge == 2:
                c = LM_PALE if x < cx else LM_MID
            elif dist_edge == 3:
                c = LM_DK  # recessed tympanum shadow molding
            else:
                # Recessed nautical cobalt & carved limestone tympanum field!
                d_center = math.hypot((x - cx) * 0.9, (y - 18.0) * 1.05)
                if d_center <= 8.2:
                    c = B2 if (x + y) % 2 == 0 else B3  # deep royal-navy enamel medallion
                else:
                    # Carved pale limestone sea-scroll relief field
                    wave = ((x + y) % 5 == 0) and y >= 19
                    c = WHT if wave else (LM_WARM if x < cx else LM_MID)
            cv.px(x, y, c)

    # Horizontal stone cornice & classical dentil frieze along base (`x=1..62, y=26..30`)
    cv.hline(1, 62, 26, WHT)
    cv.hline(1, 62, 27, LM_PALE)
    for x in range(2, 62):
        # Crisp architectural dentil blocks every 3px!
        cv.px(x, 28, WHT if (x % 3 != 0) else LM_DK)
        cv.px(x, 29, LM_MID if (x % 3 != 0) else I2)
    cv.hline(2, 62, 30, I1)  # clean cast shadow onto portico entablature below

    # 2. Gilded Brass Apex Acroterion Finial (`x=30..33, y=1..4`) & Corner Scroll Finials (`x=2..4, 59..61`)
    cv.rect(30, 2, 33, 4, G_GOLD)
    cv.px(31, 1, WHT)
    cv.px(32, 1, G_PALE)
    cv.rect(2, 24, 4, 25, LM_PALE)
    cv.px(2, 24, WHT)
    cv.rect(59, 24, 61, 25, LM_MID)

    # 3. Crisp Gilded 8-Point Mariner's Compass Rose Emblem (`cx=31.5, cy=18.0`)!
    # Outer brass ring (`r ~ 7.5..8.4`)
    for y in range(10, 26):
        for x in range(23, 41):
            d = math.hypot(x - cx, y - 18.0)
            if 7.3 <= d <= 8.5:
                cv.px(x, y, G_PALE if (x < cx and y < 18) else (G_GOLD if x < cx + 2 else W7))
    # 4 Diagonal Rhumb Points (NE, NW, SE, SW) in silver-white
    for dx, dy in [(-4, -4), (4, -4), (-4, 4), (4, 4)]:
        cv.px(31 + dx, 18 + dy, WHT)
        cv.px(32 + dx // 2, 18 + dy // 2, B6)
    # 4 Primary Cardinal Points (N, S, E, W) in gleaming gold & white!
    cv.vline(31, 11, 24, WHT)
    cv.vline(32, 11, 24, G_GOLD)
    cv.hline(25, 38, 18, G_PALE)
    cv.hline(26, 37, 19, W7)
    # Crimson North Fleur-de-lis tip (`y=10..12`) + bright white center star (`31..32, 18`)
    cv.px(31, 10, R_VIV)
    cv.px(32, 10, R_FLAME)
    cv.rect(31, 17, 32, 18, WHT)

    # Flanking carved turquoise/cobalt wave scrolls on tympanum wings (`x=14..21` and `x=42..49`, `y=21..24`)
    for sx in (15, 18, 43, 46):
        cv.hline(sx, sx + 2, 22, TEAL_HI)
        cv.hline(sx, sx + 2, 23, B4)
        cv.px(sx + 1, 21, WHT)

    return cv.to_overlay_image()


def _build_sign_smuggler_wheel_1x1() -> Image.Image:
    """`1x1` (`16x16`) Hanging weathered dark-oak ship-wheel, brass spyglass & crimson pennant tavern sign."""
    cv = GridCanvas(1, 1)

    # 1. Forged iron tavern gallows bracket (`x=1..14, y=1..2`) + crimson smuggler pennant (`x=3..6, y=3..5`)
    cv.rect(1, 1, 2, 6, I1)
    cv.hline(2, 14, 2, I2)
    cv.px(4, 1, I7)
    cv.px(13, 1, G_GOLD)
    cv.px(9, 3, I6)  # suspension chain
    # Tiny red smuggler's signal rag tied under bracket (`x=3..5, y=3..6`)
    cv.rect(3, 3, 5, 5, R_CORAL)
    cv.px(3, 3, R_FLAME)
    cv.px(4, 6, R_VIV)

    # 2. Diagonal gleaming brass spyglass / cutlass blade crossing behind the wheel (`(4,13)` to `(14,4)`)
    for s in range(10):
        cv.px(4 + s, 13 - s, G_PALE if s > 5 else G_GOLD)
        cv.px(5 + s, 13 - s, W6)

    # 3. 8-Spoke Weathered Ship's Helm Wheel (`cx=9.0, cy=9.0`)
    cx, cy = 9.0, 9.0
    for y in range(4, 15):
        for x in range(4, 15):
            d = math.hypot(x - cx, y - cy)
            if 3.1 <= d <= 4.5:
                cv.px(x, y, W_HI if (x + y < 18) else (W6 if x + y < 20 else W3))
            elif d <= 1.5:
                cv.px(x, y, WHT if (x <= 9 and y <= 9) else G_GOLD)
    # Cardinal spokes & turned grip handles
    cv.vline(9, 4, 14, W_HI)
    cv.hline(4, 14, 9, W_HI)
    cv.px(9, 4, G_PALE)
    cv.px(4, 9, G_PALE)
    cv.px(9, 14, W4)
    cv.px(14, 9, W4)
    cv.px(9, 9, G_GOLD)

    cv.add_drop_shadow_se(SHD0)
    return cv.to_overlay_image()


def _build_addon_tar_cauldron_2x2() -> Image.Image:
    """`2x2` (`32x32`) Maritime pitch & boiling pine-tar cauldron under slate lean-to shed with firelight."""
    cv = GridCanvas(2, 2)

    # Ground contact shadow (`x=2..29, y=29..30`)
    cv.rect(2, 29, 29, 30, SHD0)

    # 1. Open Timber-Post & Corrugated Slate Lean-To Shelter (`x=2..29, y=3..28`)
    # Sloped slate roof canopy (`y=3..10`)
    for y in range(3, 11):
        ins = 1 if y <= 4 else 0
        for x in range(2 + ins, 30 - ins):
            rib = (x % 4 == 0)
            if y == 3:
                c = I8 if x < 20 else I6
            elif y == 10:
                c = W_HI if x % 2 == 0 else W5  # front timber drip fascia
            elif rib:
                c = I7 if y < 7 else I5
            else:
                c = I5 if y < 6 else (I3 if y < 9 else I2)
            cv.px(x, y, c)
    # Iron stovepipe vent poking out of lean-to roof (`x=14..16, y=1..4`) + grey smoke wisp (`x=17..19, y=0..1`)
    cv.rect(14, 1, 16, 4, I2)
    cv.vline(14, 1, 4, I7)
    cv.px(17, 0, I8)
    cv.px(18, 1, I6)

    # Left & Right seasoned-oak shelter posts (`x=3..4` and `x=27..28`, `y=11..28`)
    for y in range(11, 29):
        cv.px(3, y, W_HI)
        cv.px(4, y, W4)
        cv.px(27, y, W6)
        cv.px(28, y, W2)

    # 2. Glowing Red-Brick Fire-Pit (`x=7..19, y=23..28`) + Riveted Iron Tar Cauldron (`x=7..19, y=15..23`)!
    cv.rect(7, 24, 19, 28, R_CORAL)
    cv.hline(7, 19, 24, LM_PALE)
    cv.hline(7, 19, 28, R_DEEP)
    # Glowing furnace arch at bottom center (`x=11..15, y=25..28`) with bright coals!
    cv.rect(11, 25, 15, 28, R_VIV)
    cv.rect(12, 26, 14, 27, G_GOLD)
    cv.px(13, 26, WHT)

    # Belly of heavy riveted cast-iron cauldron (`x=7..19, y=15..23`)
    for y in range(15, 24):
        ins = 1 if y in (15, 23) else 0
        for x in range(7 + ins, 20 - ins):
            if y == 15:
                c = I8 if x < 15 else I5  # iron cauldron rim
            elif y in (16, 17) and 9 <= x <= 17:
                # Bubbling glossy dark pine-tar / pitch surface with amber heat sheen!
                c = W_HI if (x in (11, 15) and y == 16) else (W2 if (x + y) % 2 == 0 else I1)
            elif y == 19 and x % 3 == 0:
                c = I7  # iron rivets!
            elif x <= 9:
                c = I6
            elif x <= 15:
                c = I3
            else:
                c = I1
            cv.px(x, y, c)
    # Wooden long-handled tar-stirring paddle sticking out of cauldron (`(16,16)` up to `(20,12)`)
    for s in range(5):
        cv.px(16 + s, 16 - s, G_PALE)
        cv.px(17 + s, 16 - s, W5)

    # 3. Right (`x=21..26, y=20..28`): Oakum Caulking Barrel & Wooden Caulking Mallet
    for y in range(20, 29):
        cv.hline(21, 26, y, W6 if y not in (22, 26) else I5)
        cv.px(21, y, W_HI if y not in (22, 26) else I7)
        cv.px(26, y, W2)
    cv.hline(22, 25, 20, G_PALE)  # golden hemp oakum fiber bundle on top!

    return cv.to_overlay_image()


def _build_slab_seawall_granite_a() -> Image.Image:
    """`1x1` (`16x16`) Salt-weathered coastal blue-granite & sea-lichen flat-roof paving slab."""
    cv = GridCanvas(1, 1)

    for y in range(16):
        course = y // 8
        stagger = 7 if course == 1 else 0
        is_hjoint = y in (7, 15)
        for x in range(16):
            is_vjoint = ((x + stagger) % 9 == 0) and not is_hjoint
            if is_hjoint or is_vjoint:
                # Mortar joint with subtle sea-spray lichen fleck
                c = F1 if (x == 4 and y == 7) else (I4 if (x + y) % 2 == 0 else I_TL)
            elif y in (0, 8):
                # Crisp sunlit salt-crusted granite top bevel matching fort_stone luminosity
                c = WHT if (x + course * 3) % 4 != 0 else CRM
            elif (x + stagger) % 9 == 1:
                c = CRM
            else:
                tex = (x * 5 + y * 3) % 6
                if tex in (0, 1):
                    c = I8
                elif tex in (2, 3):
                    c = I7
                elif tex == 4:
                    c = I6
                else:
                    c = LM_BUFF
            cv.px(x, y, c)

    return cv.to_opaque_image()


def author_c35_parts() -> list[Path]:
    """Generate and strictly verify all 9 `c35_*` shipyard, island & maritime parts."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    authored = [
        ("c35_drydock_hull_bay_4x2.png", _build_drydock_hull_bay_4x2(), True),
        ("c35_addon_rolled_sails_3x1.png", _build_addon_rolled_sails_3x1(), True),
        ("c35_addon_anchor_chain_2x1.png", _build_addon_anchor_chain_2x1(), True),
        ("c35_cupola_fog_bell_2x2.png", _build_cupola_fog_bell_2x2(), True),
        ("c35_addon_fish_drying_rack_2x2.png", _build_addon_fish_drying_rack_2x2(), True),
        ("c35_crown_compass_pediment_4x2.png", _build_crown_compass_pediment_4x2(), True),
        ("c35_sign_smuggler_wheel_1x1.png", _build_sign_smuggler_wheel_1x1(), True),
        ("c35_addon_tar_cauldron_2x2.png", _build_addon_tar_cauldron_2x2(), True),
        ("c35_slab_seawall_granite_a.png", _build_slab_seawall_granite_a(), True),
    ]
    saved: list[Path] = []
    for fname, im, chk_dark in authored:
        saved.append(save_verified_part(im, PARTS_DIR / fname, check_dark0=chk_dark))
    return saved


# =============================================================================
# PART B — ASSEMBLE 10 GENUINELY DIVERSE MARITIME, SHIPYARD & ISLAND BUILDINGS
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


def _log_eave_span(x0: int, y: int, w: int) -> list[dict[str, Any]]:
    return [{"part": "c22_turf_eave_log_m", "x": cx, "y": y} for cx in range(x0, x0 + w)]


def build_10_port_shipyard_island_buildings() -> list[dict[str, Any]]:
    timber_tiles = ["c12_roof_timber_flat_a", "c12_roof_timber_flat_b"]
    whitewash_tiles = ["c18_slab_whitewash_a", "c18_slab_whitewash_b"]
    slate_tiles = ["c11_slab_slate_a", "c11_slab_slate_b"]
    flemish_brick_tiles = ["c23_slab_flemish_brick_a", "c23_slab_flemish_brick_b"]
    marble_tiles = ["c19_slab_marble_coffer_1x1", "c20_slab_marble_a", "c20_slab_marble_b"]
    seawall_granite_tiles = ["c35_slab_seawall_granite_a", "c21_slab_fort_stone_a", "c21_slab_fort_stone_b"]

    buildings: list[dict[str, Any]] = []

    # =========================================================================
    # 1. `c35_shipwright_drydock_hall` — 조선공 목재 건선거 공방 (13x9, large)
    #    - Forward Left 8w 2-Story Tall Timber-Beam Drydock Hall (`x=0..7, y=0..8`, baseline `y=8`)
    #      featuring open hull-rib construction bay (`c35_drydock_hull_bay_4x2`) + rooftop jib crane!
    #    - Recessed Right 5w Tar-Cauldron & Anchor Yard Annex (`x=8..12, y=1..7`, baseline `y=7` = -1 tile N!)
    # =========================================================================
    b1_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 7, "y": 4},
        {"part": "bg_wall_slate1f_mA", "x": 7, "y": 7},

        # --- Recessed Right 5w Pitch/Tar-Cauldron & Forge Annex (`x=8..12, y=1..7`, baseline `y=7`!) ---
        *_flat_parapet_deck(8, 2, 5, 2, timber_tiles, west_parapet=False),
        {"part": "wt_chimney_stone_2x2", "x": 10, "y": 1},
        {
            "macro": "band_span",
            "x": 8, "y": 5, "w": 5,
            "left": "wt_band_m",
            "mids": ["wt_band_m"],
            "right": "wt_band_r",
        },
        {
            "macro": "wall_span",
            "x": 8, "y": 6, "w": 5,
            "left": "wt_wall_cobble1f_mA",
            "mids": ["wt_wall_cobble1f_mB", "wt_wall_cobble1f_mA"],
            "right": "wt_wall_cobble1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 6},
        {"part": "c35_addon_tar_cauldron_2x2", "x": 9, "y": 6},
        {"part": "c06_win_porthole_1w", "x": 11, "y": 6},
        # South shipyard wharf apron (`y=8`) with heavy iron anchor & chain pile + ship timber logs!
        {"part": "c35_addon_anchor_chain_2x1", "x": 8, "y": 8},
        {"part": "c04_addon_lumber_logs_2x1", "x": 11, "y": 8},

        # --- Forward Left 8w 2-Story Tall Beam Drydock Hall (`x=0..7, y=0..8`, baseline `y=8`!) ---
        *_flat_parapet_deck(0, 0, 8, 3, timber_tiles),
        {"part": "c12_roof_cargo_hoist_2x2", "x": 1, "y": 0},
        {"part": "c11_roof_skylight_2x1", "x": 4, "y": 1},
        {"part": "c23_roof_gondola_hoist_2x1", "x": 5, "y": 3},
        {
            "macro": "wall_span",
            "x": 0, "y": 4, "w": 8,
            "left": "tc_wall_timber2f_l",
            "mids": ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB"],
            "right": "tc_wall_timber2f_r",
        },
        {"part": "tc_win_twin_post_lit_2w", "x": 1, "y": 4},
        {"part": "c10_win_hayloft_door_2w", "x": 4, "y": 4},
        {"part": "c06_win_porthole_1w", "x": 6, "y": 4},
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
            "left": "tc_wall_stone1f_l",
            "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"],
            "right": "tc_wall_stone1f_r",
        },
        # Open timber boat-hull ribs drydock bay (`x=1..4, y=7..8`) + Shipwright double entrance (`x=5..6, y=7..8`)!
        {"part": "addon_lantern_lit", "x": 0, "y": 7},
        {"part": "c35_drydock_hull_bay_4x2", "x": 1, "y": 7},
        {"part": "cavity_double_2x2", "x": 5, "y": 7},
        {"part": "c04_sign_smithy_1x1", "x": 7, "y": 7},
    ]
    buildings.append({
        "id": "c35_shipwright_drydock_hall",
        "name": "조선공 목재 건선거 공방",
        "enName": "Shipwright's Timber Drydock Hall",
        "description": "휘어진 참나무 선박 늑골이 드러난 개방형 건선거 작업고와 옥상 지브 크레인을 갖춘 주 조선동 옆으로, 송진·타르 가마솥 헛간과 쇠닻 사슬 더미가 1칸 단차지게 이어진 조선소.",
        "cat": "harbour",
        "interior": ["smithy", "workshop", "warehouse"],
        "tags": [
            *CAT35_COMMON_TAGS,
            "조선소", "건선거", "드라이독", "선박건조", "목선", "타르가마", "크레인", "공방", "대장간",
            "drydock", "shipwright", "boatbuilder", "hull-ribs", "tar-cauldron", "smithy", "workshop", "warehouse",
        ],
        "width": 13,
        "height": 9,
        "stamps": b1_stamps,
        "doorEvents": [
            {
                "x": 5, "y": 7, "w": 2, "h": 2,
                "cavity": "cavity_double_2x2",
                "doorClosed": "door_tavern_double_f0",
                "doorStrip": "door_tavern_double_strip",
            },
        ],
    })

    # =========================================================================
    # 2. `c35_sailmakers_rigging_loft` — 돛 제작소·삭구 로프트 상점 (12x9, large)
    #    - Recessed Left 4w Stepped Timber Rigging Annex (`x=0..3, y=3..7`, baseline `y=7` = -1 tile N!)
    #      with outdoor rolled canvas sails bench (`c35_addon_rolled_sails_3x1`)!
    #    - Forward Right (+1 tile S to `y=8`!) 8w Bright Clerestory Sailmaker's Loft (`x=4..11, y=0..8`)
    #      crowned with `c18_roof_sail_skylight_3x1` & rooftop canvas rolls!
    # =========================================================================
    b2_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 4},
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 7},

        # --- Recessed Left 4w Stepped Timber Rigging & Tackle Annex (`x=0..3, y=3..7`, baseline `y=7`!) ---
        *_flat_parapet_deck(0, 3, 5, 1, timber_tiles, east_parapet=False),
        {
            "macro": "band_span",
            "x": 0, "y": 5, "w": 5,
            "left": "wt_band_l",
            "mids": ["wt_band_m"],
            "right": "wt_band_m",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 6, "w": 5,
            "left": "wt_wall_cobble1f_l",
            "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
            "right": "wt_wall_cobble1f_mA",
        },
        {"part": "wt_win_net_shutter_2w", "x": 1, "y": 6},
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 3},
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 5},
        # Sunlit sail-airing apron in front of stepped annex (`y=8`)
        {"part": "c35_addon_rolled_sails_3x1", "x": 0, "y": 8},

        # --- Forward Right 8w Bright Clerestory Sailmaker's Loft & Shop (`x=4..11, y=0..8`, baseline `y=8`!) ---
        *_flat_parapet_deck(4, 0, 8, 3, whitewash_tiles),
        {"part": "c18_roof_sail_skylight_3x1", "x": 5, "y": 1},
        {"part": "c35_addon_rolled_sails_3x1", "x": 7, "y": 2},
        {"part": "c23_roof_gondola_hoist_2x1", "x": 9, "y": 3},
        # 2F Bright Clerestory Sail-Cutting Studio (`y=4..5`)
        {
            "macro": "wall_span",
            "x": 4, "y": 4, "w": 8,
            "left": "rd_clerestory_wall_l",
            "mids": ["rd_clerestory_wall_mA", "rd_clerestory_wall_mB"],
            "right": "rd_clerestory_wall_r",
        },
        {"part": "rd_win_clerestory_lantern_2w", "x": 5, "y": 4},
        {"part": "rd_win_clerestory_lantern_2w", "x": 9, "y": 4},
        # Tie-Beam & Aligned 2w Bistro/Shop Awning (`y=6`)
        {
            "macro": "band_span",
            "x": 4, "y": 6, "w": 8,
            "left": "tc_band_oak_l",
            "mids": ["tc_band_oak_m"],
            "right": "tc_band_oak_r",
        },
        {"part": "c15_addon_bistro_awning_2x1", "x": 5, "y": 6},
        # 1F Sail & Rigging Shopfront (`y=7..8`)
        {
            "macro": "wall_span",
            "x": 4, "y": 7, "w": 8,
            "left": "ci_wall_plaster1f_l",
            "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"],
            "right": "ci_wall_plaster1f_r",
        },
        {"part": "addon_lantern_lit", "x": 4, "y": 7},
        {"part": "c02_win_tailor_display_2w", "x": 5, "y": 7},
        {"part": "cavity_double_2x2", "x": 7, "y": 7},
        {"part": "c18_win_blue_shutter_2w", "x": 9, "y": 7},
        {"part": "c18_sign_helm_1x1", "x": 11, "y": 7},
    ]

    buildings.append({
        "id": "c35_sailmakers_rigging_loft",
        "name": "돛 제작소·삭구 로프트 상점",
        "enName": "Sailmaker's Clerestory Loft & Rigging Shop",
        "description": "북향 채광 천창과 말아 올린 돛배 캔버스 원단이 놓인 백회 평지붕 고측창 재단실 아래로, 단차진 목조 삭구 공방과 줄무늬 차양 쇼윈도가 어우러진 돛 제작 상회.",
        "cat": "harbour",
        "interior": ["workshop", "shop"],
        "tags": [
            *CAT35_COMMON_TAGS,
            "돛제작소", "범포공방", "삭구점", "로프트", "천창", "캔버스", "선박장비", "상점", "공방",
            "sailmaker", "sail-loft", "rigging-shop", "canvas-sails", "clerestory", "workshop", "shop",
        ],
        "width": 12,
        "height": 9,
        "stamps": b2_stamps,
        "doorEvents": [
            {
                "x": 7, "y": 7, "w": 2, "h": 2,
                "cavity": "cavity_double_2x2",
                "doorClosed": "door_tavern_double_f0",
                "doorStrip": "door_tavern_double_strip",
            },
        ],
    })

    # =========================================================================
    # 3. `c35_island_lighthouse_cottage` — 낙도 석조 등대·등대지기 평지붕 관사 (14x11, large)
    #    [Featured GIF index = 2! Dual animated doors!]
    #    - Forward Left (+1 tile SOUTH to `y=10`!) 4w Tall Cylindrical Stone Island Lighthouse
    #      (`x=0..3, y=0..10`) with glowing Fresnel lantern & red-white daymark shaft!
    #    - Recessed Right (-1 tile NORTH to `y=9`!) Cozy Flat-Roof Keeper's Cottage (`x=3..13, y=3..9`)
    #      tucked seamlessly behind cylinder `x=3` (zero grass gap!) + brass fog-bell cupola!
    # =========================================================================
    b3_stamps: list[dict[str, Any]] = [
        # --- Recessed Right Cozy Keeper's Flat-Roof Stone Cottage (`x=3..13, y=3..9`, baseline `y=9`!) ---
        *_flat_parapet_deck(3, 4, 11, 2, seawall_granite_tiles, west_parapet=False),
        {"part": "c35_cupola_fog_bell_2x2", "x": 6, "y": 3},
        {"part": "c11_roof_skylight_2x1", "x": 9, "y": 5},
        {"part": "mc_chimney_1x2", "x": 12, "y": 3},
        *_slate_eave_span(3, 7, 11, right_cap=True),
        {
            "macro": "wall_span",
            "x": 3, "y": 8, "w": 11,
            "left": "ci_wall_plaster1f_mA",
            "mids": ["ci_wall_plaster1f_mB", "ci_wall_plaster1f_mA"],
            "right": "ci_wall_plaster1f_r",
        },
        {"part": "c18_addon_buoy_ropes_1x2", "x": 4, "y": 8},
        {"part": "c18_win_blue_shutter_2w", "x": 5, "y": 8},
        {"part": "addon_lantern_lit", "x": 7, "y": 8},
        {"part": "cavity_single_1x2", "x": 8, "y": 8},
        {"part": "c06_sign_anchor_1x1", "x": 9, "y": 8},
        {"part": "ci_win_green_flowerbox_2w", "x": 10, "y": 8},
        # Island yard props at `y=10` (keeping `x=8` walk-up to Keeper's door completely open!)
        {"part": "c18_addon_salt_barrels_2x1", "x": 5, "y": 10},
        {"part": "c35_addon_fish_drying_rack_2x2", "x": 12, "y": 9},

        # --- Forward Left (+1 tile SOUTH to `y=10`!) Tall Cylindrical Stone Island Lighthouse (`x=0..3, y=0..10`) ---
        {"part": "sl_tower_base_cylinder_cavity_4x3", "x": 0, "y": 8},
        {"part": "sl_wall_cylinder_lancet_4w", "x": 0, "y": 6},
        {"part": "c06_lighthouse_stripe_shaft_4x2", "x": 0, "y": 4},
        {"part": "c06_lighthouse_lantern_4x4", "x": 0, "y": 0},
    ]
    buildings.append({
        "id": "c35_island_lighthouse_cottage",
        "name": "낙도 석조 등대·등대지기 관사",
        "enName": "Tall Stone Island Lighthouse & Keeper Cottage",
        "description": "전방으로 1칸 힘차게 돌출된 적백 줄무늬 원통형 낙도 석조 등대와 황금빛 등명실 옆으로, 황동 해무 종루를 얹은 아늑한 평지붕 등대지기 사택과 생선 건조 덕장이 이어진 섬 등대.",
        "cat": "harbour",
        "interior": ["lighthouse", "house"],
        "tags": [
            *CAT35_COMMON_TAGS,
            "등대", "섬등대", "낙도등대", "등대지기", "관사", "사택", "종루", "해무종", "민가",
            "lighthouse", "island-lighthouse", "beacon", "keeper-cottage", "fog-bell", "house",
        ],
        "width": 14,
        "height": 11,
        "stamps": b3_stamps,
        "doorEvents": [
            {
                "x": 1, "y": 9, "w": 2, "h": 2,
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
            {
                "x": 8, "y": 8, "w": 1, "h": 2,
                "cavity": "cavity_single_1x2",
                "doorClosed": "door_oak_single_f0",
                "doorStrip": "door_oak_single_strip",
            },
        ],
    })

    # =========================================================================
    # 4. `c35_smugglers_dockside_tavern` — 밀수꾼의 부두 선술집 (12x9, large)
    #    - Forward Left 7w Weathered-Plank & Stone Waterfront Pub (`x=0..6, y=0..8`, baseline `y=8`)
    #      bearing `c35_sign_smuggler_wheel_1x1`, rum kegs & warm leaded tavern windows!
    #    - Recessed Right 5w Smuggler's Water-Gate Boat Cellar (`x=7..11, y=2..7`, baseline `y=7` = -1 tile N!)
    #      with `c23_canal_arch_plinth_2x2` secret boat-slip arch & contraband pulley beam!
    # =========================================================================
    b4_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 6, "y": 4},
        {"part": "bg_wall_slate1f_mA", "x": 6, "y": 7},

        # --- Recessed Right 5w Smuggler's Water-Gate Boat Cellar (`x=7..11, y=2..7`, baseline `y=7`!) ---
        *_flat_parapet_deck(7, 2, 5, 2, timber_tiles, west_parapet=False),
        {"part": "c03_addon_tavern_table_2x1", "x": 8, "y": 3},
        {"part": "c23_roof_gondola_hoist_2x1", "x": 9, "y": 4},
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
            "left": "ge_wall_plinth_m",
            "mids": ["ge_wall_plinth_m"],
            "right": "ge_wall_plinth_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 6},
        {"part": "c23_canal_arch_plinth_2x2", "x": 8, "y": 6},
        {"part": "mc_win_cellar_grate_1w", "x": 10, "y": 6},
        {"part": "c23_addon_mooring_posts_2x1", "x": 8, "y": 8},
        {"part": "c03_addon_keg_rack_2x1", "x": 10, "y": 8},

        # --- Forward Left 7w Weathered-Plank & Cobble Waterfront Pub (`x=0..6, y=0..8`, baseline `y=8`!) ---
        {
            "macro": "ridge_span",
            "x": 0, "y": 1, "w": 7,
            "left": "wt_roof_l",
            "mids": ["wt_roof_mB", "wt_roof_mA"],
            "right": "wt_roof_r",
        },
        {"part": "wt_chimney_stone_2x2", "x": 1, "y": 0},
        {"part": "lf_dormer_pointed_2w", "x": 4, "y": 1},
        {
            "macro": "wall_span",
            "x": 0, "y": 4, "w": 7,
            "left": "wt_wall_clap2f_l",
            "mids": ["wt_wall_clap2f_mA", "wt_wall_clap2f_mB"],
            "right": "wt_wall_clap2f_r",
        },
        {"part": "tc_win_leaded_tavern_2w", "x": 1, "y": 4},
        {"part": "c03_win_warm_hearth_2w", "x": 4, "y": 4},
        {
            "macro": "band_span",
            "x": 0, "y": 6, "w": 7,
            "left": "wt_band_l",
            "mids": ["wt_band_m"],
            "right": "wt_band_r",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 7, "w": 7,
            "left": "wt_wall_cobble1f_l",
            "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
            "right": "wt_wall_cobble1f_r",
        },
        {"part": "c03_addon_keg_rack_2x1", "x": 0, "y": 8},
        {"part": "addon_lantern_lit", "x": 1, "y": 7},
        {"part": "c35_sign_smuggler_wheel_1x1", "x": 2, "y": 7},
        {"part": "cavity_double_2x2", "x": 3, "y": 7},
        {"part": "c06_win_porthole_1w", "x": 5, "y": 7},
    ]

    buildings.append({
        "id": "c35_smugglers_dockside_tavern",
        "name": "밀수꾼의 부두 선술집",
        "enName": "Smuggler's Dockside Tavern & Water-Gate Cellar",
        "description": "풍화된 비늘판자 지붕과 조타륜·망원경 간판, 럼주 오크통이 쌓인 부두 선술집 본채 뒤로, 밤배가 몰래 드나드는 석조 아치 수문 지하창고가 1칸 물러선 밀수꾼 아지트 주점.",
        "cat": "harbour",
        "interior": ["tavern", "inn"],
        "tags": [
            *CAT35_COMMON_TAGS,
            "밀수꾼", "선술집", "부두주점", "해적주점", "조타륜", "수문지하실", "선원주점", "주점", "여관",
            "smuggler", "tavern", "dockside-pub", "pirate-tavern", "ship-wheel", "water-gate", "inn",
        ],
        "width": 12,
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
    # 5. `c35_fish_cannery_smokehouse` — 어류 통조림·훈제 건조장 부두 (12x9, large)
    #    - Forward Left 7w Brick Smokestack & Louvered Smokehouse (`x=0..6, y=0..8`, baseline `y=8`)
    #    - Recessed Right 5w Stepped Flat-Roof Salting Shed (`x=7..11, y=2..6`, baseline `y=6` = -2 tiles N!)
    #      fronting a warm timber pier deck (`y=7..8`) with `c35_addon_fish_drying_rack_2x2`!
    # =========================================================================
    b5_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 6, "y": 4},
        {"part": "bg_wall_slate1f_mA", "x": 6, "y": 6},

        # --- Recessed Right 5w Stepped Flat-Roof Salting Shed (`x=7..11, y=2..6`, baseline `y=6`!) ---
        *_flat_parapet_deck(7, 2, 5, 1, slate_tiles, west_parapet=False),
        {"part": "c11_roof_hatch_1x1", "x": 9, "y": 3},
        *_slate_eave_span(7, 4, 5, right_cap=True),
        {
            "macro": "wall_span",
            "x": 7, "y": 5, "w": 5,
            "left": "wt_wall_cobble1f_mA",
            "mids": ["wt_wall_cobble1f_mB", "wt_wall_cobble1f_mA"],
            "right": "wt_wall_cobble1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 3},
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 5},
        {"part": "wt_win_net_shutter_2w", "x": 8, "y": 5},
        # Dedicated 5x2 Seasoned-Timber Smokehouse Pier (`x=7..11, y=7..8`) with Fish-Drying Rack!
        {"part": "c12_roof_timber_flat_a", "x": 7, "y": 7},
        {"part": "c12_roof_timber_flat_b", "x": 8, "y": 7},
        {"part": "c12_roof_timber_flat_a", "x": 9, "y": 7},
        {"part": "c12_roof_timber_flat_b", "x": 10, "y": 7},
        {"part": "c12_roof_timber_flat_a", "x": 11, "y": 7},
        {"part": "c12_roof_timber_flat_b", "x": 7, "y": 8},
        {"part": "c12_roof_timber_flat_a", "x": 8, "y": 8},
        {"part": "c12_roof_timber_flat_b", "x": 9, "y": 8},
        {"part": "c12_roof_timber_flat_a", "x": 10, "y": 8},
        {"part": "c12_roof_timber_flat_b", "x": 11, "y": 8},
        {"part": "c35_addon_fish_drying_rack_2x2", "x": 7, "y": 7},
        {"part": "c06_addon_fish_crates_2x1", "x": 9, "y": 8},

        # --- Forward Left 7w 2-Story Brick Smokehouse & Cannery (`x=0..6, y=0..8`, baseline `y=8`!) ---
        *_flat_parapet_deck(0, 1, 7, 2, flemish_brick_tiles),
        {"part": "c04_chimney_smokestack_2x2", "x": 1, "y": 0},
        {"part": "c15_roof_steam_vent_1x2", "x": 4, "y": 0},
        {"part": "c16_roof_sawtooth_2x1", "x": 4, "y": 2},
        {
            "macro": "wall_span",
            "x": 0, "y": 4, "w": 7,
            "left": "bg_wall_brick2f_l",
            "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
            "right": "bg_wall_brick2f_r",
        },
        {"part": "tc_win_shutter_louver_2w", "x": 1, "y": 4},
        {"part": "tc_win_shutter_louver_2w", "x": 4, "y": 4},
        {
            "macro": "band_span",
            "x": 0, "y": 6, "w": 7,
            "left": "bg_band_l",
            "mids": ["bg_band_m"],
            "right": "bg_band_r",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 7, "w": 7,
            "left": "bg_wall_slate1f_l",
            "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
            "right": "bg_wall_slate1f_r",
        },
        {"part": "c18_addon_salt_barrels_2x1", "x": 0, "y": 8},
        {"part": "c06_sign_fish_1x1", "x": 2, "y": 7},
        {"part": "cavity_double_2x2", "x": 3, "y": 7},
        {"part": "addon_lantern_lit", "x": 5, "y": 7},
    ]
    buildings.append({
        "id": "c35_fish_cannery_smokehouse",
        "name": "어류 통조림·훈제 건조장 부두",
        "enName": "Fish Cannery & Smokehouse Drying Pier",
        "description": "높은 적벽돌 굴뚝과 증기 배출구·루버 환기창을 갖춘 2층 어류 통조림·훈제 본동 옆으로, 단차진 염장 헛간과 은빛 대구·청어가 주렁주렁 걸린 목조 덕장 부두가 펼쳐진 수산 가공장.",
        "cat": "harbour",
        "interior": ["fisher", "workshop"],
        "tags": [
            *CAT35_COMMON_TAGS,
            "훈제장", "통조림공장", "건어물", "덕장", "염장고", "수산가공", "어부", "공방",
            "cannery", "smokehouse", "fish-drying", "salting-shed", "fishery", "fisher", "workshop",
        ],
        "width": 12,
        "height": 9,
        "stamps": b5_stamps,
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
    # 6. `c35_harbour_pilot_fogbell` — 도선사 초소·해무 종루 스테이션 (12x9, large)
    #    - Recessed Left 5w Whitewashed Signal-Flag Chart Wing (`x=0..4, y=1..7`, baseline `y=7` = -1 tile N!)
    #      topped with `c18_roof_signal_mast_2x2`!
    #    - Forward Right (+1 tile S to `y=8`!) 7w Clean Whitewashed Fog-Bell Watchhouse (`x=5..11, y=0..8`)
    #      crowned with `c35_cupola_fog_bell_2x2` & brass telescope cleanly inside parapet!
    # =========================================================================
    b6_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 5, "y": 4},
        {"part": "bg_wall_slate1f_mA", "x": 5, "y": 7},

        # --- Recessed Left 5w Whitewashed Signal-Flag Wing (`x=0..4, y=1..7`, baseline `y=7`!) ---
        *_flat_parapet_deck(0, 2, 6, 2, whitewash_tiles, east_parapet=False),
        {"part": "c18_roof_signal_mast_2x2", "x": 1, "y": 1},
        *_slate_eave_span(0, 5, 5, right_cap=False),
        {
            "macro": "wall_span",
            "x": 0, "y": 6, "w": 6,
            "left": "mc_wall_stucco2f_l",
            "mids": ["mc_wall_stucco2f_mA", "mc_wall_stucco2f_mB"],
            "right": "mc_wall_stucco2f_mA",
        },
        {"part": "c18_win_blue_shutter_2w", "x": 1, "y": 6},
        {"part": "c12_ao_seam_left_1x3", "x": 4, "y": 3},
        {"part": "c12_ao_seam_left_1x3", "x": 4, "y": 5},
        {"part": "c23_addon_mooring_posts_2x1", "x": 1, "y": 8},

        # --- Forward Right 7w Clean Whitewashed Fog-Bell Watchhouse (`x=5..11, y=0..8`, baseline `y=8`!) ---
        *_flat_parapet_deck(5, 1, 7, 2, whitewash_tiles),
        {"part": "c17_roof_brass_telescope_2x2", "x": 6, "y": 1},
        {"part": "c35_cupola_fog_bell_2x2", "x": 9, "y": 0},
        {
            "macro": "wall_span",
            "x": 5, "y": 4, "w": 7,
            "left": "mc_wall_stucco2f_l",
            "mids": ["mc_wall_stucco2f_mA", "mc_wall_stucco2f_mB"],
            "right": "mc_wall_stucco2f_r",
        },
        {"part": "c18_win_blue_shutter_2w", "x": 6, "y": 4},
        {"part": "c06_win_porthole_1w", "x": 9, "y": 4},
        {
            "macro": "band_span",
            "x": 5, "y": 6, "w": 7,
            "left": "ge_band_stone_l",
            "mids": ["ge_band_stone_m"],
            "right": "ge_band_stone_r",
        },
        {
            "macro": "wall_span",
            "x": 5, "y": 7, "w": 7,
            "left": "ge_wall_plinth_l",
            "mids": ["ge_wall_plinth_m"],
            "right": "ge_wall_plinth_r",
        },
        {"part": "c17_sign_compass_map_1x1", "x": 6, "y": 7},
        {"part": "cavity_arch_2x2", "x": 7, "y": 7},
        {"part": "addon_lantern_lit", "x": 9, "y": 7},
        {"part": "c18_addon_buoy_ropes_1x2", "x": 11, "y": 7},
    ]
    buildings.append({
        "id": "c35_harbour_pilot_fogbell",
        "name": "도선사 초소·해무 종루 스테이션",
        "enName": "Harbour Pilot & Brass Fog-Bell Watchhouse",
        "description": "짙은 바다 안개 속 입항선을 인도하는 황동 해무 종루와 관측 망원경이 얹힌 산뜻한 백회 회벽 본동 옆으로, 국제 신호기 마스트가 휘날리는 도선사 해도 익랑이 단차진 해양 관측 초소.",
        "cat": "harbour",
        "interior": ["lighthouse", "guard_room"],
        "tags": [
            *CAT35_COMMON_TAGS,
            "도선사", "해무종", "종루", "항만초소", "신호기", "해양관측소", "경비초소", "등대",
            "harbour-pilot", "fog-bell", "watchhouse", "signal-flags", "pilot-station", "lighthouse", "guard-room",
        ],
        "width": 12,
        "height": 9,
        "stamps": b6_stamps,
        "doorEvents": [
            {
                "x": 7, "y": 7, "w": 2, "h": 2,
                "cavity": "cavity_arch_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    # =========================================================================
    # 7. `c35_sailors_boarding_hostel` — 선원 여인숙·체류 합숙소 (13x10, large)
    #    - Forward Left 8w 3-Story Stepped Timber-and-Stone Port Lodging (`x=0..7, y=0..9`, baseline `y=9`)
    #      with carved wooden balconies, laundry-draped windows & rooftop washing lines!
    #    - Recessed Right 5w Stepped Washhouse & Clothesline Courtyard (`x=8..12, y=3..8`, baseline `y=8` = -1 tile N!)
    # =========================================================================
    b7_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 7, "y": 5},
        {"part": "bg_wall_slate1f_mA", "x": 7, "y": 8},

        # --- Recessed Right 5w Stepped Washhouse & Laundry Yard (`x=8..12, y=3..8`, baseline `y=8`!) ---
        *_flat_parapet_deck(8, 3, 5, 2, timber_tiles, west_parapet=False),
        {"part": "c13_roof_laundry_2x1", "x": 9, "y": 4},
        {
            "macro": "band_span",
            "x": 8, "y": 6, "w": 5,
            "left": "wt_band_m",
            "mids": ["wt_band_m"],
            "right": "wt_band_r",
        },
        {
            "macro": "wall_span",
            "x": 8, "y": 7, "w": 5,
            "left": "wt_wall_cobble1f_mA",
            "mids": ["wt_wall_cobble1f_mB", "wt_wall_cobble1f_mA"],
            "right": "wt_wall_cobble1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 7},
        {"part": "tc_win_ajar_laundry_2w", "x": 9, "y": 7},
        {"part": "c30_addon_wash_tubs_2x1", "x": 8, "y": 9},
        {"part": "c01_addon_clothesline_2x2", "x": 11, "y": 8},

        # --- Forward Left 8w 3-Story Stepped Port Boarding Hostel (`x=0..7, y=0..9`, baseline `y=9`!) ---
        *_flat_parapet_deck(0, 0, 8, 2, slate_tiles),
        {"part": "c13_roof_laundry_2x1", "x": 1, "y": 1},
        {"part": "c13_roof_laundry_2x1", "x": 4, "y": 1},
        {"part": "c13_roof_water_tank_1x2", "x": 6, "y": 0},
        # 3F Sailor Bunk Dormitory (`y=3..4`)
        {
            "macro": "wall_span",
            "x": 0, "y": 3, "w": 8,
            "left": "nr_wall_plank2f_l",
            "mids": ["nr_wall_plank2f_mA", "nr_wall_plank2f_mB"],
            "right": "nr_wall_plank2f_r",
        },
        {"part": "tc_win_ajar_laundry_2w", "x": 1, "y": 3},
        {"part": "c06_win_porthole_1w", "x": 3, "y": 3},
        {"part": "tc_win_ajar_laundry_2w", "x": 5, "y": 3},
        # 2F Wooden Balcony Gallery (`y=5..6`)
        {
            "macro": "wall_span",
            "x": 0, "y": 5, "w": 8,
            "left": "tc_wall_timber2f_l",
            "mids": ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB"],
            "right": "tc_wall_timber2f_r",
        },
        {"part": "bg_win_balcony_2w", "x": 1, "y": 5},
        {"part": "c06_win_porthole_1w", "x": 3, "y": 5},
        {"part": "bg_win_balcony_2w", "x": 5, "y": 5},
        # Oak Tie-Beam (`y=7`)
        {
            "macro": "band_span",
            "x": 0, "y": 7, "w": 8,
            "left": "tc_band_oak_l",
            "mids": ["tc_band_oak_m"],
            "right": "tc_band_oak_r",
        },
        # 1F Hostel Entrance & Common Galley (`y=8..9`)
        {
            "macro": "wall_span",
            "x": 0, "y": 8, "w": 8,
            "left": "tc_wall_stone1f_l",
            "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"],
            "right": "tc_wall_stone1f_r",
        },
        {"part": "addon_lantern_lit", "x": 0, "y": 8},
        {"part": "tc_win_casement_lit_1w", "x": 1, "y": 8},
        {"part": "c03_sign_inn_bed_1x1", "x": 2, "y": 8},
        {"part": "cavity_double_2x2", "x": 3, "y": 8},
        {"part": "tc_win_leaded_tavern_2w", "x": 5, "y": 8},
        {"part": "c35_sign_smuggler_wheel_1x1", "x": 7, "y": 8},
    ]
    buildings.append({
        "id": "c35_sailors_boarding_hostel",
        "name": "선원 여인숙·체류 합숙소",
        "enName": "Sailor's 3-Story Boarding Hostel",
        "description": "바닷바람에 빨래 줄이 나부끼는 평지붕 옥상과 목조 난간 발코니·둥근 선실 현창이 층층이 놓인 3층 선원 합숙 본관 옆으로, 빨래터 마당을 품은 세탁 별채가 단차진 항구 여인숙.",
        "cat": "harbour",
        "interior": ["inn", "house"],
        "tags": [
            *CAT35_COMMON_TAGS,
            "선원합숙소", "여인숙", "하숙집", "항구여관", "발코니", "빨래줄", "숙소", "여관", "민가",
            "boarding-hostel", "sailors-inn", "lodging", "hostel", "balcony", "clothesline", "inn", "house",
        ],
        "width": 13,
        "height": 10,
        "stamps": b7_stamps,
        "doorEvents": [
            {
                "x": 3, "y": 8, "w": 2, "h": 2,
                "cavity": "cavity_double_2x2",
                "doorClosed": "door_tavern_double_f0",
                "doorStrip": "door_tavern_double_strip",
            },
        ],
    })

    # =========================================================================
    # 8. `c35_ropewalk_chandlery_store` — 로프워크 제강소·선구점 상회 (15x8, medium, 2 doors)
    #    - Recessed Left 9w Long Narrow Waterfront Rope-Spinning Shed (`x=0..8, y=2..6`, baseline `y=6` = -1 tile N!)
    #      with rhythmic brass portholes, rope-walk door & outdoor rigging rack (`c35_addon_rolled_sails_3x1`)!
    #    - Forward Right (+1 tile S to `y=7`!) 6w 2-Story Cohesive-Shingle Corner Chandlery (`x=9..14, y=0..7`)
    #      with heavy Admiralty iron anchor & chain pile (`c35_addon_anchor_chain_2x1`)!
    # =========================================================================
    b8_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 9, "y": 3},
        {"part": "bg_wall_slate1f_mA", "x": 9, "y": 6},

        # --- Recessed Left 9w Long Narrow Waterfront Rope-Walk Shed (`x=0..8, y=2..6`, baseline `y=6`!) ---
        {
            "macro": "ridge_span",
            "x": 0, "y": 2, "w": 10,
            "left": "wt_roof_l",
            "mids": ["wt_roof_mB", "wt_roof_mA"],
            "right": "wt_roof_mA",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 5, "w": 10,
            "left": "wt_wall_cobble1f_l",
            "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
            "right": "wt_wall_cobble1f_mA",
        },
        # Rhythmic rope-walk porthole line (`x=1, 3, 5`) + Rope-Walk side door (`x=7`) + seam AO at `x=8`!
        {"part": "c06_win_porthole_1w", "x": 1, "y": 5},
        {"part": "c06_win_porthole_1w", "x": 3, "y": 5},
        {"part": "c06_win_porthole_1w", "x": 5, "y": 5},
        {"part": "cavity_single_1x2", "x": 7, "y": 5},
        {"part": "c12_ao_seam_left_1x3", "x": 8, "y": 4},
        # Waterfront rope-twisting & rigging apron (`y=7`, keeping `x=7` walk-up clear!)
        {"part": "c35_addon_rolled_sails_3x1", "x": 1, "y": 7},
        {"part": "c23_addon_mooring_posts_2x1", "x": 4, "y": 7},

        # --- Forward Right 6w 2-Story Cohesive-Wood-Shingle Chandlery Store (`x=9..14, y=0..7`, baseline `y=7`!) ---
        {
            "macro": "ridge_span",
            "x": 9, "y": 0, "w": 6,
            "left": "wt_roof_l",
            "mids": ["wt_roof_mB", "wt_roof_mA"],
            "right": "wt_roof_r",
        },
        {"part": "lf_dormer_pointed_2w", "x": 11, "y": 0},
        {"part": "c25_roof_hoist_beam_1x2", "x": 13, "y": 1},
        {
            "macro": "wall_span",
            "x": 9, "y": 3, "w": 6,
            "left": "wt_wall_clap2f_l",
            "mids": ["wt_wall_clap2f_mA", "wt_wall_clap2f_mB"],
            "right": "wt_wall_clap2f_r",
        },
        {"part": "wt_win_timber_lit_2w", "x": 10, "y": 3},
        {"part": "c06_win_porthole_1w", "x": 13, "y": 3},
        {
            "macro": "band_span",
            "x": 9, "y": 5, "w": 6,
            "left": "wt_band_l",
            "mids": ["wt_band_m"],
            "right": "wt_band_r",
        },
        {"part": "c15_addon_bistro_awning_2x1", "x": 10, "y": 5},
        {
            "macro": "wall_span",
            "x": 9, "y": 6, "w": 6,
            "left": "wt_wall_cobble1f_l",
            "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
            "right": "wt_wall_cobble1f_r",
        },
        {"part": "c06_win_porthole_1w", "x": 11, "y": 6},
        {"part": "cavity_double_2x2", "x": 12, "y": 6},
        {"part": "c06_sign_anchor_1x1", "x": 14, "y": 6},
        # Heavy forged iron anchor & chain pile right in front of the corner chandlery (`x=9..10, y=7`)!
        {"part": "c35_addon_anchor_chain_2x1", "x": 9, "y": 7},
    ]
    buildings.append({
        "id": "c35_ropewalk_chandlery_store",
        "name": "로프워크 제강소·선구점 상회",
        "enName": "Waterfront Rope-Walk & Ship Chandlery Store",
        "description": "대마 밧줄을 길게 꼬아내는 낮고 긴 현창 제강 작업동(Rope-Walk) 옆으로, 쇠닻과 쇠사슬 더미·박공 도르래를 갖춘 모퉁이 2층 선구점 상회가 1칸 전진 배치된 해양 보급소.",
        "cat": "harbour",
        "interior": ["shop", "workshop", "warehouse"],
        "tags": [
            *CAT35_COMMON_TAGS,
            "로프워크", "밧줄공방", "제강소", "선구점", "선박용품", "닻", "쇠사슬", "상점", "공방", "창고",
            "ropewalk", "rope-walk", "chandlery", "ship-chandler", "anchor-chain", "shop", "workshop", "warehouse",
        ],
        "width": 15,
        "height": 8,
        "stamps": b8_stamps,
        "doorEvents": [
            {
                "x": 12, "y": 6, "w": 2, "h": 2,
                "cavity": "cavity_double_2x2",
                "doorClosed": "door_tavern_double_f0",
                "doorStrip": "door_tavern_double_strip",
            },
            {
                "x": 7, "y": 5, "w": 1, "h": 2,
                "cavity": "cavity_single_1x2",
                "doorClosed": "door_oak_single_f0",
                "doorStrip": "door_oak_single_strip",
            },
        ],
    })

    # =========================================================================
    # 9. `c35_admiralty_naval_command` — 해군 해도국·제독 지휘 본청 (15x10, xlarge)
    #    - Recessed 12w Dignified Limestone Admiralty Chart Hall (`x=0..11, y=0..8`, baseline `y=8` = -1 tile N!)
    #      tucked seamlessly behind the cylindrical signal turret at `x=11` (zero grass gap!)
    #    - Forward-Projecting (+1 tile S to `y=9`!) 4w Classical Portico (`x=4..7, y=6..9`)
    #      crowned with our gilded Nautical Compass-Rose Pediment (`c35_crown_compass_pediment_4x2`)!
    #    - Forward-Projecting (+1 tile S to `y=9`!) 4w Cylindrical Naval Signal Turret (`x=11..14, y=0..9`)!
    # =========================================================================
    b9_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 8},
        {"part": "bg_wall_slate1f_mA", "x": 7, "y": 8},

        # --- Recessed 12w Dignified Limestone Admiralty Chart Hall (`x=0..11, y=0..8`, baseline `y=8`!) ---
        *_marble_parapet_deck(0, 1, 12, 2, marble_tiles, east_parapet=False),
        {"part": "c17_roof_orrery_globe_2x2", "x": 1, "y": 1},
        {"part": "c08_crown_estate_cupola_2x2", "x": 5, "y": 0},
        {"part": "c17_roof_brass_telescope_2x2", "x": 8, "y": 1},
        {
            "macro": "wall_span",
            "x": 0, "y": 4, "w": 12,
            "left": "sl_wall_ashlar_l",
            "mids": ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"],
            "right": "sl_wall_ashlar_mA",
        },
        {"part": "sl_win_ashlar_lit_2w", "x": 1, "y": 4},
        {"part": "rm_win_pediment_day_2w", "x": 5, "y": 4},
        {"part": "sl_win_ashlar_lit_2w", "x": 8, "y": 4},
        {
            "macro": "band_span",
            "x": 0, "y": 6, "w": 12,
            "left": "sl_band_cornice_l",
            "mids": ["sl_band_cornice_m"],
            "right": "sl_band_cornice_m",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 7, "w": 12,
            "left": "sl_wall_plinth_l",
            "mids": ["sl_wall_plinth_m"],
            "right": "sl_wall_plinth_m",
        },
        {"part": "sl_win_ashlar_day_2w", "x": 1, "y": 7},
        {"part": "c09_banner_shield_1x2", "x": 3, "y": 7},
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 7},
        {"part": "c09_banner_shield_1x2", "x": 8, "y": 7},
        {"part": "sl_win_ashlar_day_2w", "x": 9, "y": 7},
        {"part": "c35_addon_anchor_chain_2x1", "x": 1, "y": 9},

        # --- Forward-Projecting (+1 tile SOUTH to `y=9`!) 4w Compass-Rose Portico (`x=4..7, y=6..9`) ---
        {"part": "c35_crown_compass_pediment_4x2", "x": 4, "y": 6},
        {
            "macro": "wall_span",
            "x": 4, "y": 8, "w": 4,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "ge_portico_col_1x2", "x": 4, "y": 8},
        {"part": "rm_cavity_marble_2x2", "x": 5, "y": 8},
        {"part": "ge_portico_col_1x2", "x": 7, "y": 8},

        # --- Forward-Projecting (+1 tile SOUTH to `y=9`!) 4w Naval Signal Turret (`x=11..14, y=0..9`) ---
        {"part": "ao_seam_left_1x6", "x": 11, "y": 3},
        {"part": "sl_base_cylinder_4w", "x": 11, "y": 8},
        {"part": "sl_wall_cylinder_lancet_4w", "x": 11, "y": 6},
        {"part": "sl_wall_cylinder_shutter_4w", "x": 11, "y": 4},
        {"part": "sl_tower_open_battlement", "x": 11, "y": 1},
        {"part": "c18_roof_signal_mast_2x2", "x": 12, "y": 0},
    ]
    buildings.append({
        "id": "c35_admiralty_naval_command",
        "name": "해군 해도국·제독 지휘 본청",
        "enName": "Admiralty Chart & Naval Command Office",
        "description": "천구의와 관측 망원경을 얹은 품격 높은 석회암 본관 앞으로 황금 나침반(Compass Rose) 페디먼트 현관과 원통형 해군 신호 포탑이 각각 1칸 전진 돌출된 해군 제독 지휘소.",
        "cat": "harbour",
        "interior": ["guard_room", "lighthouse"],
        "tags": [
            *CAT35_COMMON_TAGS,
            "해군본부", "제독부", "해도국", "나침반", "사령부", "신호탑", "해군청사", "경비대", "등대",
            "admiralty", "naval-command", "chart-office", "compass-rose", "signal-turret", "guard-room", "lighthouse",
        ],
        "width": 15,
        "height": 10,
        "stamps": b9_stamps,
        "doorEvents": [
            {
                "x": 5, "y": 8, "w": 2, "h": 2,
                "cavity": "rm_cavity_marble_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    # =========================================================================
    # 10. `c35_coastal_saltworks_depot` — 해안 염전 제염소·방파제 석조 창고 (16x9, large, 2 doors)
    #     - Forward Left 11w Fortified Harbourstone Sea-Wall Warehouse (`x=0..10, y=0..8`, baseline `y=8`)
    #       with twin arched iron cargo doors, salt sacks & rooftop beacon/hoist!
    #     - Recessed Right 5w Brine Boiling & Salt-Pan Annex (`x=11..15, y=1..7`, baseline `y=7` = -1 tile N!)
    # =========================================================================
    b10_stamps: list[dict[str, Any]] = [
        {"part": "cf_wall_granite_mA", "x": 10, "y": 4},
        {"part": "cf_wall_granite_mA", "x": 10, "y": 7},

        # --- Recessed Right 5w Evaporating Salt-Pan & Brine Boiling Shed (`x=11..15, y=1..7`, baseline `y=7`!) ---
        *_flat_parapet_deck(11, 2, 5, 2, whitewash_tiles, west_parapet=False),
        {"part": "c15_roof_steam_vent_1x2", "x": 13, "y": 1},
        *_slate_eave_span(11, 5, 5, right_cap=True),
        {
            "macro": "wall_span",
            "x": 11, "y": 6, "w": 5,
            "left": "cf_wall_granite_pmA",
            "mids": ["cf_wall_granite_pmB", "cf_wall_granite_pmA"],
            "right": "cf_wall_granite_pr",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 11, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 11, "y": 6},
        {"part": "cf_win_granite_2w", "x": 12, "y": 6},
        # South salt-curing apron (`y=8`) brimming with sparkling white sea-salt sacks!
        {"part": "c18_addon_salt_barrels_2x1", "x": 11, "y": 8},
        {"part": "c18_addon_salt_barrels_2x1", "x": 13, "y": 8},
        {"part": "c18_addon_buoy_ropes_1x2", "x": 15, "y": 7},

        # --- Forward Left 11w Fortified Harbourstone Twin-Arch Sea-Wall Depot (`x=0..10, y=0..8`, baseline `y=8`!) ---
        *_flat_parapet_deck(0, 1, 11, 2, seawall_granite_tiles),
        {"part": "c12_roof_cargo_hoist_2x2", "x": 2, "y": 0},
        {"part": "c23_roof_gondola_hoist_2x1", "x": 5, "y": 3},
        {"part": "c18_roof_beacon_brazier_2x2", "x": 7, "y": 0},
        {
            "macro": "wall_span",
            "x": 0, "y": 4, "w": 11,
            "left": "cf_wall_granite_l",
            "mids": ["cf_wall_granite_mA", "cf_wall_granite_mB"],
            "right": "cf_wall_granite_r",
        },
        {"part": "cf_win_granite_2w", "x": 1, "y": 4},
        {"part": "c10_win_hayloft_door_2w", "x": 5, "y": 4},
        {"part": "cf_win_granite_2w", "x": 8, "y": 4},
        {
            "macro": "band_span",
            "x": 0, "y": 6, "w": 11,
            "left": "sl_band_cornice_l",
            "mids": ["sl_band_cornice_m"],
            "right": "sl_band_cornice_r",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 7, "w": 11,
            "left": "cf_wall_granite_pl",
            "mids": ["cf_wall_granite_pmA", "cf_wall_granite_pmB"],
            "right": "cf_wall_granite_pr",
        },
        {"part": "c23_quay_pier_wall_2x1", "x": 0, "y": 8},
        {"part": "c23_quay_pier_wall_2x1", "x": 8, "y": 8},
        {"part": "addon_lantern_lit", "x": 1, "y": 7},
        {"part": "cavity_arch_2x2", "x": 2, "y": 7},
        {"part": "c18_addon_salt_barrels_2x1", "x": 4, "y": 8},
        {"part": "c06_sign_anchor_1x1", "x": 5, "y": 7},
        {"part": "cavity_arch_2x2", "x": 6, "y": 7},
        {"part": "addon_lantern_lit", "x": 8, "y": 7},
    ]
    buildings.append({
        "id": "c35_coastal_saltworks_depot",
        "name": "해안 염전 제염소·방파제 석조 창고",
        "enName": "Coastal Salt-Works & Fortified Sea-Wall Warehouse",
        "description": "거센 파도를 견디는 화강암 방파제 석축과 쌍둥이 철제 아치 화물문·옥상 봉화대를 갖춘 대형 소금 창고 옆으로, 증기가 피어오르는 백회 평지붕 함수 증발 제염동과 소금 자루 마당이 이어진 해안 염전 기지.",
        "cat": "harbour",
        "interior": ["warehouse", "workshop"],
        "tags": [
            *CAT35_COMMON_TAGS,
            "염전", "제염소", "소금창고", "방파제", "해안창고", "보세창고", "화강암", "창고", "공방",
            "salt-works", "saltworks", "seawall-warehouse", "coastal-depot", "salt-sacks", "warehouse", "workshop",
        ],
        "width": 16,
        "height": 9,
        "stamps": b10_stamps,
        "doorEvents": [
            {
                "x": 2, "y": 7, "w": 2, "h": 2,
                "cavity": "cavity_arch_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
            {
                "x": 6, "y": 7, "w": 2, "h": 2,
                "cavity": "cavity_arch_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    return buildings


def main() -> None:
    new_parts = author_c35_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])
    buildings = build_10_port_shipyard_island_buildings()
    pack_doc = emit_pack_outputs(
        PACK_SLUG,
        PACK_TITLE,
        OUT_DIR,
        buildings,
        lib,
        featured_gif_index=2,
    )
    summary_rows = [
        f"  - {b['id']:32s} {b['width']:2d}x{b['height']:2d}  tier={b['tier']:6s}  doors={len(b['doorEvents'])}  dual={b['dualCells']}  pdiff={b['pixelDiff']}"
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
