#!/usr/bin/env python3
"""Category 59 (`cat59_castles_fortress_20` — 성채·변경 관문루·천수각·포대 보루·병기창·병영 20종) Builder.

Built strictly to the `building-gen-v2` 2-Layer Modular Architecture & Spatial Depth Laws (`SD1`–`SD5`)
and Mandatory Anti-Prosecutor Zero-Defect Rules:
  1. ZERO column-overlap stranding battlement crowns onto adjacent hall roofs (strictly disjoint columns
     for flanking towers & halls, or clean vertical stepbacks onto flat stone roof decks).
  2. ZERO foreign un-outlined gradient towers (100% crisp Beodeul-outlined stone/basalt/ashlar masonry).
  3. EVERY battlement crown displays an unmistakable >=16px (`27px` via `deck_rows=2`) 3/4 roof deck
     behind front merlons/parapets.
  4. ZERO clipped banners or floating walls (every banner framed inside intact 2H wall spans; every
     column grounded to foundation plinths or paved courtyards).
  5. Strict locked 91-color `beodeul-city.json` compliance (`pv=0, av=0, #000000=0px, overlap=0, pixelDiff=0`).
  6. 20 genuinely distinct military silhouettes (`cat: "castle"`).

Part A — 6 Brand-New Locked-Palette Signature Fortress Parts (`c59_*`):
  1. `c59_addon_drawbridge_arch_2x2` (`2x2`)  — iron-spiked drawbridge & hoist-chain gatehouse arch
  2. `c59_roof_sentry_bartizan_2x2` (`2x2`)   — rooftop slate-capped wooden sentry box / bartizan cabin
  3. `c59_addon_pavise_barricade_2x1` (`2x1`) — stacked heraldic siege-shield (`pavise`) & stake barricade
  4. `c59_frieze_murderhole_2x1` (`2x1`)      — dark iron-strapped basalt murder-hole machicolation frieze
  5. `c59_banner_joust_1x2` (`1x2`)           — knight's tournament swallowtail jousting banner
  6. `c59_addon_sally_iron_door_2x2` (`2x2`)  — recessed armored dungeon sally-port iron postern door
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

PACK_SLUG = "cat59_castles_fortress_20"
PACK_TITLE = "성채·관문루·천수각·보루·병기창·병영 20종"
OUT_DIR = BGEN_ROOT / "catalog100" / PACK_SLUG
PARTS_DIR = OUT_DIR / "parts"

# =============================================================================
# Locked 91-Color Beodeul City Palette Tokens (`beodeul-city.json`, #000000=0px)
# =============================================================================
CAV_VOID = pal_color("#071528")
BAS_DK0 = pal_color("#201e45")
BAS_DK1 = pal_color("#212d42")
BLU_ROYAL = pal_color("#2e2b66")
BLU_MD = pal_color("#524cb1")
BLU_HI = pal_color("#5650b5")
BLU_LT = pal_color("#cbc6e5")

# Wrought Iron / Basalt / Dressed Granite / Ashlar Limestone ramp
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
S_CRM = pal_color("#dee0dd")
S_WHT = pal_color("#f7fdff")

# Seasoned Oak / Timber / Bronze / Brass ramp
W0 = pal_color("#22150c")
W1 = pal_color("#312210")
W2 = pal_color("#452a17")
W3 = pal_color("#573921")
W4 = pal_color("#6f4725")
W5 = pal_color("#885a26")
W6 = pal_color("#ae6930")
W_HI = pal_color("#c69250")

# Crimson Heraldry, Signal Ember & Gilded Brass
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
    """Deterministic 16px-grid RGBA pixel canvas with strict 2-layer assertions."""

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

    def to_overlay_image(self) -> Image.Image:
        for ty in range(self.ht):
            for tx in range(self.wt):
                sub = self.arr[ty * 16 : (ty + 1) * 16, tx * 16 : (tx + 1) * 16, 3]
                assert not bool((sub == 255).all()), (
                    f"Overlay sub-cell ({tx},{ty}) is 100% opaque; must keep transparent border pixels"
                )
        return Image.fromarray(self.arr, mode="RGBA")


# =============================================================================
# PART A — AUTHOR 6 NEW SIGNATURE CASTLE & FORTRESS PARTS (`c59_*`)
# =============================================================================


def _make_addon_drawbridge_arch_2x2() -> Image.Image:
    """`2x2` (`32x32`) Iron-spiked drawbridge gatehouse arch with heavy diagonal hoist chains."""
    cv = GridCanvas(2, 2)

    # 1. Vaulted dark gateway throat (`x=2..29, y=6..28`)
    for y in range(6, 29):
        for x in range(2, 30):
            if y < 14:
                dx = (x - 15.5) / 13.5
                dy = (y - 14.0) / 8.0
                if dx * dx + dy * dy > 1.0:
                    continue
            cv.px(x, y, BAS_DK0 if y < 13 else CAV_VOID)

    # 2. Twin upper chain-windlass slots (`x=5..7` & `x=24..26, y=3..7`)
    for sx in (5, 24):
        cv.rect(sx, 3, sx + 2, 7, I0)
        cv.px(sx + 1, 4, CAV_VOID)
        cv.px(sx + 1, 5, CAV_VOID)
        cv.hline(sx, sx + 2, 3, S_LT0)

    # 3. Upper spiked iron portcullis teeth under arch crown (`x=6..25, y=8..13`)
    cv.hline(5, 26, 9, I2)
    cv.hline(5, 26, 10, I0)
    for tx in (7, 11, 15, 19, 23):
        cv.vline(tx, 8, 12, S_CRM)
        cv.vline(tx + 1, 8, 12, I1)
        cv.px(tx, 13, S_WHT)
        cv.px(tx + 1, 13, I0)

    # 4. Raised/cocked 3/4 iron-strapped oak drawbridge leaf & side chains (`x=4..27, y=15..29`)
    # Diagonal taut forged-iron chains from slots `(6,6)`->`(4,18)` and `(25,6)`->`(27,18)`
    for step in range(13):
        cy = 6 + step
        lx = 6 - (step * 2) // 12
        rx = 25 + (step * 2) // 12
        cv.px(lx, cy, S_WHT if step % 2 == 0 else I3)
        cv.px(lx + 1, cy, I0)
        cv.px(rx, cy, S_LT0 if step % 2 == 0 else I2)
        cv.px(rx - 1, cy, I0)

    # Heavy lowered/half-raised iron-bound timber drawbridge deck (`x=3..28, y=18..29`)
    cv.rect(3, 18, 28, 29, I0)
    cv.rect(4, 19, 27, 28, W3)
    cv.hline(4, 27, 18, S_CRM)  # heavy iron brow plate
    cv.hline(4, 27, 19, W_HI)
    # Vertical oak deck planks & iron straps
    for px0 in (6, 10, 14, 18, 22, 25):
        cv.vline(px0, 20, 28, W5 if px0 < 18 else W4)
        cv.vline(px0 + 1, 20, 28, W1)
    for strap_x in (4, 15, 26):
        cv.vline(strap_x, 19, 28, I2)
        cv.px(strap_x, 20, S_WHT)
        cv.px(strap_x, 24, G_PALE)
        cv.px(strap_x, 27, S_CRM)

    # Front defensive iron spikes along drawbridge lip (`y=28..30`)
    for spx in (5, 9, 13, 18, 22, 26):
        cv.px(spx, 28, S_WHT)
        cv.px(spx, 29, S_LT0)
        cv.px(spx + 1, 29, I0)
        cv.px(spx, 30, I0)

    # Stone wheel-guard bollards at outer jambs (`x=2..3` & `x=28..29, y=22..29`)
    cv.rect(2, 22, 3, 29, S_MD)
    cv.px(2, 22, S_WHT)
    cv.rect(28, 22, 29, 29, I2)
    cv.px(28, 22, S_LT0)

    return cv.to_overlay_image()


def _make_roof_sentry_bartizan_2x2() -> Image.Image:
    """`2x2` (`32x32`) Rooftop slate-capped timber sentry box / bartizan watch-cabin."""
    cv = GridCanvas(2, 2)

    # 1. Brass weathervane finial at apex (`x=14..17, y=1..4`)
    cv.px(15, 1, G_PALE)
    cv.hline(14, 17, 2, G_GOLD)
    cv.vline(15, 2, 4, G_GOLD)
    cv.vline(16, 2, 4, W3)

    # 2. Pitched 3/4 royal-blue slate hipped sentry hood (`x=4..27, y=4..13`)
    for y in range(4, 14):
        ins = max(0, (13 - y) * 7 // 9)
        xl, xr = 4 + ins, 27 - ins
        for x in range(xl, xr + 1):
            if y == 4:
                col = BLU_LT
            elif x == xl or y == 13:
                col = I0
            elif x == xr:
                col = BAS_DK0
            elif x == xl + 1:
                col = BLU_LT if y < 10 else BLU_HI
            elif x >= 18:
                col = BAS_DK1 if (x + y) % 3 == 0 else BLU_ROYAL
            else:
                col = BLU_HI if (x + y) % 4 == 0 else BLU_MD
            cv.px(x, y, col)
    # Timber eave trim under roof (`x=4..27, y=14`)
    cv.hline(4, 27, 14, W1)

    # 3. Seasoned oak sentry cabin walls (`x=6..25, y=15..26`)
    cv.rect(6, 15, 25, 26, W0)
    cv.rect(7, 15, 24, 25, W4)
    cv.vline(7, 15, 25, W_HI)
    cv.vline(15, 15, 25, W2)
    cv.vline(24, 15, 25, W2)
    cv.hline(7, 24, 20, W2)
    cv.hline(7, 24, 21, W_HI)

    # Left dark watch-slit (`x=9..12, y=16..19`) & Right warm amber watch-window (`x=18..22, y=16..19`)
    cv.rect(9, 16, 12, 19, I0)
    cv.vline(10, 16, 19, CAV_VOID)
    cv.vline(11, 16, 19, CAV_VOID)

    cv.rect(18, 16, 22, 19, W1)
    cv.rect(19, 17, 21, 18, G_GOLD)
    cv.px(19, 17, G_PALE)
    cv.px(21, 18, FLM1)

    # Lower diagonal oak cross-bracing on cabin skirt (`y=22..25`)
    for d in range(4):
        cv.px(9 + d, 22 + d, W_HI)
        cv.px(12 - d, 22 + d, W5)
        cv.px(18 + d, 22 + d, W5)
        cv.px(21 - d, 22 + d, W2)

    # 4. Dressed stone base curb & contact shadow (`x=5..26, y=26..29`)
    cv.rect(5, 26, 26, 28, S_MD)
    cv.hline(5, 26, 26, S_WHT)
    cv.vline(26, 26, 28, I1)
    cv.hline(5, 26, 29, I0)

    return cv.to_overlay_image()


def _make_addon_pavise_barricade_2x1() -> Image.Image:
    """`2x1` (`32x16`) Stacked heraldic siege-shield (`pavise`) & sharpened stake barricade."""
    cv = GridCanvas(2, 1)

    # Ground contact shadow & heavy timber base rail (`x=2..29, y=13..15`)
    cv.hline(2, 29, 15, I0)
    cv.rect(3, 13, 28, 14, W2)
    cv.hline(3, 28, 13, W5)

    # Angled sharpened oak cheval-de-frise stakes protruding behind shields (`y=1..12`)
    for sx in (4, 11, 19, 26):
        for dy in range(6):
            cv.px(sx - dy // 2, 2 + dy, W_HI if dy < 2 else W5)
            cv.px(sx - dy // 2 + 1, 2 + dy, W1)
        cv.px(sx - 2, 1, S_WHT)

    # Three overlapping tall rectangular-beveled siege pavises (`y=4..14`)
    # Shield 1 (Left, `x=3..11`): Crimson with Gold Cross & Steel Rim
    cv.rect(3, 4, 11, 14, I0)
    cv.rect(4, 5, 10, 13, R_BRT)
    cv.hline(4, 10, 4, S_CRM)
    cv.vline(4, 5, 13, S_LT0)
    cv.vline(7, 5, 13, G_GOLD)
    cv.hline(5, 9, 8, G_GOLD)
    cv.px(7, 8, G_PALE)

    # Shield 2 (Center-overlapping, `x=11..20`): Royal Blue with Silver/Gold Chevron
    cv.rect(11, 3, 20, 14, I0)
    cv.rect(12, 4, 19, 13, BLU_MD)
    cv.hline(12, 19, 3, G_PALE)
    cv.vline(12, 4, 13, G_GOLD)
    cv.vline(19, 4, 13, BLU_ROYAL)
    for dx in range(4):
        cv.px(15 - dx, 6 + dx, S_WHT)
        cv.px(16 + dx, 6 + dx, S_CRM)
    cv.px(15, 5, G_GOLD)
    cv.px(16, 5, G_GOLD)

    # Shield 3 (Right, `x=20..28`): Iron-bound Seasoned Oak with Steel Umbo Boss
    cv.rect(20, 4, 28, 14, I0)
    cv.rect(21, 5, 27, 13, W4)
    cv.hline(21, 27, 4, S_LT0)
    cv.vline(21, 5, 13, W_HI)
    cv.vline(27, 5, 13, I2)
    cv.rect(23, 8, 25, 10, S_CRM)
    cv.px(24, 8, S_WHT)
    cv.px(25, 10, I1)

    return cv.to_overlay_image()


def _make_frieze_murderhole_2x1() -> Image.Image:
    """`2x1` (`32x16`) Dark iron-strapped basalt murder-hole machicolation frieze."""
    cv = GridCanvas(2, 1)

    # 1. Heavy basalt-and-iron overhanging stringcourse (`x=0..31, y=1..4`; `y=0` transparent!)
    cv.hline(0, 31, 1, S_LT1)
    cv.hline(0, 31, 2, S_SL)
    cv.hline(0, 31, 3, I2)
    cv.hline(0, 31, 4, I0)
    for rx in (3, 11, 19, 27):
        cv.px(rx, 2, S_WHT)  # steel armor rivets

    # 2. Arched basalt corbel-hoods & deep murder-hole drop chutes (`y=5..13`)
    # Three deep murder-hole slots (`x=4..9`, `x=13..18`, `x=22..27`)
    for mx0, mx1 in ((4, 9), (13, 18), (22, 27)):
        cv.rect(mx0, 5, mx1, 9, CAV_VOID)
        cv.hline(mx0, mx1, 10, BAS_DK0)
        cv.hline(mx0 + 1, mx1 - 1, 11, I0)
        # Subtle warm ember reflection on inner chute lip (`mx0+2`)
        cv.px(mx0 + 2, 6, FLM0)
        cv.px(mx0 + 3, 6, R3)

    # Four dark basalt-and-iron stepped corbel piers (`x=0..3`, `x=10..12`, `x=19..21`, `x=28..31`)
    for bx, bw in ((0, 4), (10, 3), (19, 3), (28, 4)):
        cv.rect(bx, 5, bx + bw - 1, 8, I3)
        cv.vline(bx, 5, 8, S_LT0)
        cv.vline(bx + bw - 1, 5, 8, I0)
        cv.rect(bx, 9, bx + bw - 1, 11, I2)
        cv.vline(bx, 9, 11, S_MD)
        cv.vline(bx + bw - 1, 9, 11, I0)
        cv.rect(bx + 1, 12, bx + bw - 2, 13, I1)
        cv.hline(bx + 1, bx + bw - 2, 14, I0)

    return cv.to_overlay_image()


def _make_banner_joust_1x2() -> Image.Image:
    """`1x2` (`16x32`) Knight's tournament swallowtail jousting banner on gilded lance-bar."""
    cv = GridCanvas(1, 2)

    # 1. Gilded iron horizontal lance-crossbar & wall bracket (`x=2..13, y=2..5`)
    cv.hline(3, 12, 2, I0)
    cv.hline(2, 13, 3, G_PALE)
    cv.hline(2, 13, 4, W5)
    cv.px(1, 3, G_GOLD)
    cv.px(14, 3, G_GOLD)
    cv.px(7, 1, S_WHT)
    cv.px(8, 1, I1)

    # 2. Quartered Royal-Blue & Crimson Silk Banner Body (`x=3..12, y=5..28`)
    for y in range(5, 29):
        for x in range(3, 13):
            # Swallowtail notch at bottom (`y=23..28`)
            if y >= 23:
                notch = (y - 22)
                if 8 - notch <= x <= 7 + notch:
                    continue
            if x == 3:
                col = G_PALE if y < 22 else G_GOLD
            elif x == 12:
                col = W2
            elif y == 5:
                col = I0
            else:
                # Quartered heraldic field (`x<=7` vs `x>=8`, `y<=14` vs `y>=15`)
                q_blue = (x <= 7 and y <= 14) or (x >= 8 and y >= 15)
                if q_blue:
                    col = BLU_HI if x <= 6 else BLU_ROYAL
                else:
                    col = R_BRT if x <= 7 else R2
            cv.px(x, y, col)

    # 3. Central Gilded Tournament Lance-Cross & Escutcheon (`x=5..10, y=9..19`)
    cv.vline(7, 7, 21, G_PALE)
    cv.vline(8, 7, 21, G_GOLD)
    cv.hline(5, 10, 13, G_PALE)
    cv.hline(5, 10, 14, G_GOLD)
    cv.rect(6, 12, 9, 15, G_GOLD)
    cv.rect(7, 13, 8, 14, S_WHT)

    # Gold tassels on twin swallowtail tips (`x=3..4` & `x=11..12, y=28..29`)
    cv.px(3, 29, G_GOLD)
    cv.px(12, 29, W5)

    return cv.to_overlay_image()


def _make_addon_sally_iron_door_2x2() -> Image.Image:
    """`2x2` (`32x32`) Recessed armored dungeon sally-port postern door in forged iron."""
    cv = GridCanvas(2, 2)

    # 1. Heavy chamfered basalt-and-granite sally arch surround (`x=3..28, y=3..29`)
    for y in range(3, 30):
        for x in range(3, 29):
            if y < 12:
                dx = (x - 15.5) / 12.5
                dy = (y - 12.0) / 9.0
                if dx * dx + dy * dy > 1.04:
                    continue
            cv.px(x, y, S_MD if x < 21 else I2)

    # Outer dark outline & sunlit top-left stone voussoir bevel
    for y in range(3, 13):
        for x in range(3, 29):
            dx = (x - 15.5) / 12.2
            dy = (y - 12.0) / 8.7
            d2 = dx * dx + dy * dy
            if 0.80 <= d2 <= 1.08:
                cv.px(x, y, S_WHT if (x <= 18 and y <= 8) else I0)
    cv.vline(3, 12, 29, S_CRM)
    cv.vline(28, 12, 29, I0)
    cv.rect(14, 2, 17, 6, S_LT1)
    cv.hline(14, 17, 2, S_WHT)

    # 2. Recessed forged-iron armored sally leaf (`x=7..24, y=7..27`)
    for y in range(7, 28):
        for x in range(7, 25):
            if y < 13:
                dx = (x - 15.5) / 8.5
                dy = (y - 13.0) / 6.0
                if dx * dx + dy * dy > 1.0:
                    continue
            cv.px(x, y, I1 if (x + y) % 5 != 0 else I2)
    cv.vline(7, 12, 27, I0)
    cv.vline(24, 12, 27, I0)
    cv.vline(15, 7, 27, I0)
    cv.vline(16, 8, 27, I3)

    # Horizontal iron armor bands & bright steel rivets (`y=13, 19, 24`)
    for by in (13, 19, 24):
        cv.hline(8, 23, by, S_MD)
        cv.hline(8, 23, by + 1, I0)
        for rx in (9, 12, 18, 21):
            cv.px(rx, by, S_WHT)

    # Barred Judas peephole grate (`x=10..13, y=10..12`) & brass lock/ring pull (`x=18..20, y=16..18`)
    cv.rect(10, 10, 13, 12, CAV_VOID)
    cv.vline(11, 10, 12, S_LT0)
    cv.px(12, 11, FLM1)  # guard's torch glint inside dungeon!

    cv.rect(18, 16, 20, 18, G_GOLD)
    cv.px(19, 17, CAV_VOID)
    cv.px(18, 16, G_PALE)

    # 3. Heavy stone threshold sill (`x=2..29, y=28..30`)
    cv.hline(2, 29, 28, S_CRM)
    cv.hline(2, 29, 29, S_DK)
    cv.hline(2, 29, 30, I0)

    return cv.to_overlay_image()


def author_c59_parts() -> list[Path]:
    """Generate and strictly verify all 6 `c59_*` signature castle/fortress parts."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    specs: list[tuple[str, Image.Image]] = [
        ("c59_addon_drawbridge_arch_2x2.png", _make_addon_drawbridge_arch_2x2()),
        ("c59_roof_sentry_bartizan_2x2.png", _make_roof_sentry_bartizan_2x2()),
        ("c59_addon_pavise_barricade_2x1.png", _make_addon_pavise_barricade_2x1()),
        ("c59_frieze_murderhole_2x1.png", _make_frieze_murderhole_2x1()),
        ("c59_banner_joust_1x2.png", _make_banner_joust_1x2()),
        ("c59_addon_sally_iron_door_2x2.png", _make_addon_sally_iron_door_2x2()),
    ]
    return [save_verified_part(im, PARTS_DIR / fname) for fname, im in specs]


# =============================================================================
# PART B — SHARED BEODEUL MASONRY & 3/4 BATTLEMENT DECK HELPERS
# =============================================================================

COMMON_CASTLE_TAGS = [
    "버들항",
    "성채",
    "요새",
    "보루",
    "천수각",
    "성문루",
    "병영",
    "무기고",
    "수비대",
    "beodeul",
    "castle",
    "fortress",
    "bastion",
    "keep",
    "garrison",
    "citadel",
]

FORT_SLABS = ("c21_slab_fort_stone_a", "c21_slab_fort_stone_b")
BASALT_SLABS = ("c21_slab_basalt_flat_a", "c21_slab_basalt_flat_b")
SLATE_SLABS = ("c11_slab_slate_a", "c11_slab_slate_b")
TIMBER_SLABS = ("c12_roof_timber_flat_a", "c12_roof_timber_flat_b")
SEAWALL_SLABS = ("c35_slab_seawall_granite_a", "c21_slab_fort_stone_b")


def _crenellated_flat_deck(
    x0: int,
    y_north: int,
    w: int,
    deck_rows: int = 2,
    style: str = "granite",
    slab_pair: tuple[str, str] = FORT_SLABS,
    *,
    west_parapet: bool = True,
    east_parapet: bool = True,
) -> list[dict[str, Any]]:
    """Stamp a crenellated flat-roof battlement deck (`x0..x0+w-1`, `y_north..y_north+deck_rows`).

    Enforces `deck_rows >= 2` (`27px` visible 3/4 roof deck behind front parapet rim!).
    """
    assert deck_rows >= 2, "Anti-prosecutor rule 3: deck_rows >= 2 ensures >=16px 3/4 roof deck!"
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
    deck_rows: int = 2,
    slab_pair: tuple[str, str] = FORT_SLABS,
    *,
    west_parapet: bool = True,
    east_parapet: bool = True,
) -> list[dict[str, Any]]:
    """Stamp a stone-parapet flat-roof deck (`x0..x0+w-1`, `y_north..y_north+deck_rows`)."""
    assert deck_rows >= 2, "Anti-prosecutor rule 3: deck_rows >= 2 ensures >=16px 3/4 roof deck!"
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


def _hip_roof_span(prefix: str, x0: int, y0: int, w: int, *, plain_mids: bool = False) -> list[dict[str, Any]]:
    """Stamp a unified 3-tile-high 3/4 hipped roof (`sl_roof_hip`, `wt_roof`, `bg_roof`, `tc_roof_hip`)."""
    assert w >= 4
    stamps: list[dict[str, Any]] = [{"part": f"{prefix}_l", "x": x0, "y": y0}]
    mids = (f"{prefix}_mA", f"{prefix}_mA") if plain_mids else (f"{prefix}_mA", f"{prefix}_mB")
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


def _machicolation_row(x0: int, y: int, w_even: int, part_id: str = "c34_machicolation_corbel_2x1") -> list[dict[str, Any]]:
    assert w_even % 2 == 0
    return [{"part": part_id, "x": x0 + dx, "y": y} for dx in range(0, w_even, 2)]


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


def _ashlar_wall(x: int, y: int, w: int, *, l_out: bool = True, r_out: bool = True) -> dict[str, Any]:
    return {
        "macro": "wall_span",
        "x": x,
        "y": y,
        "w": w,
        "left": "sl_wall_ashlar_l" if l_out else "sl_wall_ashlar_mA",
        "mids": ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"],
        "right": "sl_wall_ashlar_r" if r_out else "sl_wall_ashlar_mB",
    }


def _ashlar_plinth(x: int, y: int, w: int, *, l_out: bool = True, r_out: bool = True) -> dict[str, Any]:
    return {
        "macro": "wall_span",
        "x": x,
        "y": y,
        "w": w,
        "left": "sl_wall_plinth_l" if l_out else "sl_wall_plinth_m",
        "mids": ["sl_wall_plinth_m"],
        "right": "sl_wall_plinth_r" if r_out else "sl_wall_plinth_m",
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
# PART B — ASSEMBLE 20 GENUINELY DIVERSE CASTLES & FORTRESSES (`cat: "castle"`)
# =============================================================================


def build_20_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # -------------------------------------------------------------------------
    # 1. `c59_border_stone_watchblock` — 국경 석조 경계 초소 (6x7, medium)
    #    Compact 6x7 Stone Border Watchblock with rooftop slate-capped wooden
    #    sentry bartizan (`c59_roof_sentry_bartizan_2x2`), watch brazier, twin
    #    crosslet bastion slits & iron arch door.
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c59_border_stone_watchblock",
        "name": "국경 석조 경계 초소",
        "enName": "Compact Stone Border Watchblock",
        "description": "다듬은 화강암 성가퀴 평지붕 위에 청석 지붕 목조 보초 감시초소와 봉화 화로를 얹고, 십자 총안과 철갑 아치문으로 무장한 6x7 국경 석조 초소.",
        "cat": "castle",
        "interior": ["guard_room", "barracks"],
        "tags": [
            *COMMON_CASTLE_TAGS,
            "경계초소", "초소", "망루", "경비초소", "보초소", "블록하우스",
            "watchblock", "border-post", "guard-post", "sentry-box", "outpost",
        ],
        "width": 6,
        "height": 7,
        "stamps": [
            *_crenellated_flat_deck(0, 0, 6, 2, "granite", FORT_SLABS),
            {"part": "c59_roof_sentry_bartizan_2x2", "x": 1, "y": 0},
            {"part": "c21_roof_watch_brazier_1x1", "x": 4, "y": 1},
            _fwall("granite", 0, 3, 6),
            {"part": "c34_win_bastion_slits_2x2", "x": 1, "y": 3},
            {"part": "c34_win_bastion_slits_2x2", "x": 3, "y": 3},
            _fplinth("granite", 0, 5, 6),
            {"part": "c09_sign_guard_crest_1x1", "x": 1, "y": 5},
            {"part": "cavity_arch_2x2", "x": 2, "y": 5},
            {"part": "addon_lantern_lit", "x": 4, "y": 5},
        ],
        "doorEvents": [_door_arch(2, 5)],
    })

    # -------------------------------------------------------------------------
    # 2. `c59_signal_beacon_watchtower` — 고층 국경 봉수 신호탑 (5x11, medium)
    #    Tall 5x11 Signal Beacon Tower: soaring 4w granite tower (`x=0..3`,
    #    baseline `y=10`) with blazing signal beacon (`c34_roof_signal_beacon_2x2`),
    #    murder-hole frieze (`c59_frieze_murderhole_2x1`) & joust banner + 1w
    #    recessed stair buttress (`x=4`, baseline `y=9`).
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c59_signal_beacon_watchtower",
        "name": "고층 국경 봉수 신호탑",
        "enName": "Tall Signal Beacon Watchtower",
        "description": "하늘 높이 솟은 5x11 화강암 신호 망루 정상에서 대형 봉수 화염이 타오르고, 투석공 프리즈와 기사단 군기·후퇴 계단 부벽이 결합된 고층 봉수대.",
        "cat": "castle",
        "interior": ["guard_room", "storeroom"],
        "tags": [
            *COMMON_CASTLE_TAGS,
            "봉수대", "봉화탑", "신호탑", "고층망루", "감시탑", "국경망루",
            "signal-tower", "beacon-tower", "watchtower", "lookout", "watch-fire",
        ],
        "width": 5,
        "height": 11,
        "stamps": [
            # --- Recessed 1w East Stair & Fuel Buttress (`x=4`, `y=3..9`, -1 tile north!) ---
            {"part": "rd_parapet_north_ne_1x1", "x": 4, "y": 3},
            {"part": "c21_slab_fort_stone_a", "x": 4, "y": 4},
            {"part": "c21_slab_fort_stone_b", "x": 4, "y": 5},
            {"part": "rd_parapet_south_se_1x1", "x": 4, "y": 5},
            {"part": "cf_wall_granite_r", "x": 4, "y": 6},
            {"part": "cf_wall_granite_pr", "x": 4, "y": 8},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 6},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 8},

            # --- Forward 4w Soaring Granite Beacon Tower (`x=0..3`, `y=0..10`) ---
            *_crenellated_flat_deck(0, 0, 4, 2, "granite", FORT_SLABS),
            {"part": "c34_roof_signal_beacon_2x2", "x": 1, "y": 0},
            _fwall("granite", 0, 3, 4),
            *_machicolation_row(0, 3, 4, "c59_frieze_murderhole_2x1"),
            _fwall("granite", 0, 5, 4),
            {"part": "c34_win_bastion_slits_2x2", "x": 1, "y": 5},
            _fwall("granite", 0, 7, 4),
            {"part": "c59_banner_joust_1x2", "x": 1, "y": 7},
            {"part": "tw_win_arrow_slit_1w", "x": 2, "y": 7},
            _fplinth("granite", 0, 9, 4),
            {"part": "c09_sign_guard_crest_1x1", "x": 0, "y": 9},
            {"part": "cavity_arch_2x2", "x": 1, "y": 9},
            {"part": "addon_lantern_lit", "x": 3, "y": 9},
        ],
        "doorEvents": [_door_arch(1, 9)],
    })

    # -------------------------------------------------------------------------
    # 3. `c59_basalt_pass_blockhouse` — 흑현무암 산악 고개 토치카 (8x8, medium)
    #    Basalt Mountain Pass Blockhouse: Forward 6w heavy basalt bunker (`x=0..5`,
    #    baseline `y=7`) with full wall-to-wall murder-hole frieze & culverin
    #    gunport + Recessed 2w outpost (`x=6..7`, baseline `y=6`) with pavise barricade.
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c59_basalt_pass_blockhouse",
        "name": "흑현무암 산악 고개 토치카",
        "enName": "Basalt Mountain Pass Blockhouse",
        "description": "두꺼운 흑현무암 성가퀴와 청동 컬버린 포문·살인구멍 프리즈로 요새화한 주 벙커 옆에 공성 방패 바리케이드가 세워진 산악 고개 토치카.",
        "cat": "castle",
        "interior": ["guard_room", "storeroom"],
        "tags": [
            *COMMON_CASTLE_TAGS,
            "토치카", "블록하우스", "산악초소", "벙커", "고개보루", "흑현무암",
            "blockhouse", "mountain-pass", "bunker", "pillbox", "strongpoint",
        ],
        "width": 8,
        "height": 8,
        "stamps": [
            # --- Recessed Right 2w Basalt Outpost (`x=6..7`, `y=1..6`, -1 tile north!) ---
            *_crenellated_flat_deck(6, 1, 2, 2, "basalt", BASALT_SLABS, west_parapet=False, east_parapet=True),
            {"part": "c21_roof_watch_brazier_1x1", "x": 6, "y": 2},
            {"macro": "band_span", "x": 6, "y": 4, "w": 2, "left": "bg_band_m", "mids": ["bg_band_m"], "right": "bg_band_r"},
            _fplinth("basalt", 6, 5, 2, l_out=False, r_out=True),
            {"part": "tw_win_arrow_slit_1w", "x": 6, "y": 5},
            {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 4},
            {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 5},
            {"part": "c59_addon_pavise_barricade_2x1", "x": 6, "y": 7},

            # --- Forward Left 6w Heavy Basalt Bunker (`x=0..5`, `y=0..7`, +1 tile south!) ---
            *_crenellated_flat_deck(0, 0, 6, 2, "basalt", BASALT_SLABS),
            {"part": "c11_roof_hatch_1x1", "x": 2, "y": 1},
            {"part": "c21_roof_watch_brazier_1x1", "x": 4, "y": 1},
            _fwall("basalt", 0, 3, 6),
            *_machicolation_row(0, 3, 6, "c59_frieze_murderhole_2x1"),
            _fwall("basalt", 0, 4, 6),
            {"part": "c34_win_culverin_embrasure_2x2", "x": 1, "y": 4},
            {"part": "tw_win_arrow_slit_1w", "x": 4, "y": 4},
            _fplinth("basalt", 0, 6, 6),
            {"part": "c09_sign_guard_crest_1x1", "x": 1, "y": 6},
            {"part": "cavity_arch_2x2", "x": 2, "y": 6},
            {"part": "addon_lantern_lit", "x": 4, "y": 6},
        ],
        "doorEvents": [_door_arch(2, 6)],
    })

    # -------------------------------------------------------------------------
    # 4. `c59_frontier_portcullis_gatehouse` — 변경 쇠창살 통행세 성문루 (13x10, large)
    #    Asymmetric Frontier Toll & Portcullis Gatehouse: Tall Left 4w Sandstone
    #    Watchtower (`x=0..3`) + Central Recessed 6w Portcullis Carriage Arch
    #    (`x=4..9`) + Lower Right 3w Toll Guard Bastion (`x=10..12`).
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c59_frontier_portcullis_gatehouse",
        "name": "변경 쇠창살 통행세 성문루",
        "enName": "Frontier Toll & Portcullis Gatehouse",
        "description": "보초 감시초소를 얹은 좌측 고층 통행세 탑과 우측 방패 바리케이드 보루 사이로 참나무·강철 포트컬리스 마차 관문이 맞물린 비대칭 변경 관문루.",
        "cat": "castle",
        "interior": ["guard_room", "barracks"],
        "tags": [
            *COMMON_CASTLE_TAGS,
            "관문루", "통행세", "포트컬리스", "검문소", "변경관문", "성문",
            "toll-gate", "portcullis", "gatehouse", "frontier-gate", "checkpoint",
        ],
        "width": 13,
        "height": 10,
        "stamps": [
            # --- Central Recessed 6w Portcullis Carriage Bridge (`x=4..9`, `y=2..8`, -1 tile north!) ---
            *_crenellated_flat_deck(4, 2, 6, 2, "sandstone", FORT_SLABS, west_parapet=False, east_parapet=False),
            {"part": "c21_roof_watch_brazier_1x1", "x": 6, "y": 3},
            _fwall("sandstone", 4, 5, 6, l_out=False, r_out=False),
            *_machicolation_row(4, 5, 6),
            _fplinth("sandstone", 4, 7, 6, l_out=False, r_out=False),
            {"part": "tg_arch_carriage_4x4", "x": 5, "y": 5},
            {"part": "c34_portcullis_timber_gate_2x2", "x": 6, "y": 6},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 5},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 7},
            {"part": "c12_ao_seam_left_1x3", "x": 9, "y": 5},
            {"part": "c12_ao_seam_left_1x3", "x": 9, "y": 6},

            # --- Left Tall 4w Toll Watchtower (`x=0..3`, `y=0..9`, +1 tile south!) ---
            *_crenellated_flat_deck(0, 0, 4, 2, "sandstone", FORT_SLABS),
            {"part": "c59_roof_sentry_bartizan_2x2", "x": 1, "y": 0},
            _fwall("sandstone", 0, 3, 4),
            {"part": "c34_win_bastion_slits_2x2", "x": 1, "y": 3},
            _fwall("sandstone", 0, 5, 4),
            {"part": "cf_win_sandstone_2w", "x": 1, "y": 5},
            {"macro": "band_span", "x": 0, "y": 7, "w": 4, "left": "tg_band_stone_l", "mids": ["tg_band_stone_m"], "right": "tg_band_stone_r"},
            _fplinth("sandstone", 0, 8, 4),
            {"part": "c23_sign_toll_scale_1x1", "x": 0, "y": 8},
            {"part": "cavity_arch_2x2", "x": 1, "y": 8},
            {"part": "addon_lantern_lit", "x": 3, "y": 8},

            # --- Right Lower 3w Guard & Barricade Bastion (`x=10..12`, `y=3..9`, +1 tile south!) ---
            *_crenellated_flat_deck(10, 3, 3, 2, "sandstone", FORT_SLABS),
            {"part": "c21_roof_flagpole_1x2", "x": 11, "y": 2},
            _fwall("sandstone", 10, 6, 3),
            {"part": "tw_win_arrow_slit_1w", "x": 11, "y": 6},
            _fplinth("sandstone", 10, 8, 3),
            {"part": "c09_sign_guard_crest_1x1", "x": 11, "y": 8},
            {"part": "c59_addon_pavise_barricade_2x1", "x": 10, "y": 9},
        ],
        "doorEvents": [_door_arch(1, 8)],
    })

    # -------------------------------------------------------------------------
    # 5. `c59_square_granite_donjon` — 사각 화강암 본성 천수각 (10x11, large)
    #    Square Granite Donjon Keep: Norman stepped square granite keep (`x=0..9`,
    #    baseline `y=9`) with royal-slate hipped upper keep (`x=2..7, y=0..4`)
    #    rising behind a spacious 27px battlement deck (`y=4..6`), fronted by a
    #    +1-tile projecting armored forebuilding portal (`x=3..6`, baseline `y=10`).
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c59_square_granite_donjon",
        "name": "사각 화강암 본성 천수각",
        "enName": "Square Granite Donjon Keep",
        "description": "청석 우진각 상층 망루와 넓은 화강암 성가퀴 회랑을 갖춘 정통 사각 천수각 정면 앞으로 중장갑 현관 보루가 1칸 돌출한 본성 천수각.",
        "cat": "castle",
        "interior": ["great_hall", "guard_room"],
        "tags": [
            *COMMON_CASTLE_TAGS,
            "천수각", "돈존", "본성", "화강암성채", "사각천수각", "성주관",
            "donjon", "norman-keep", "granite-keep", "square-keep", "stronghold",
        ],
        "width": 10,
        "height": 11,
        "stamps": [
            # --- Middle 10w Crenellated Granite Keep Deck & Body (`x=0..9`, `y=4..9`, baseline `y=9`) ---
            *_crenellated_flat_deck(0, 4, 10, 2, "granite", FORT_SLABS),
            {"part": "c21_roof_watch_brazier_1x1", "x": 1, "y": 5},
            {"part": "c21_roof_watch_brazier_1x1", "x": 8, "y": 5},

            # --- Upper Stepped Royal-Slate Keep Core (`x=2..7`, `y=0..4`, grounded onto `y=5` deck!) ---
            *_hip_roof_span("sl_roof_hip", 2, 0, 6),
            _fplinth("granite", 2, 3, 6),
            {"part": "sl_win_lancet_stained", "x": 4, "y": 3},

            # --- Main Keep Lower Walls (`x=0..9`, `y=7..9`) ---
            _fwall("granite", 0, 7, 10),
            *_machicolation_row(0, 7, 10),
            _fplinth("granite", 0, 8, 10),
            {"part": "cf_win_granite_2w", "x": 1, "y": 8},
            {"part": "cf_win_granite_2w", "x": 7, "y": 8},
            {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 7},
            {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 8},

            # --- Projecting 4w Armored Forebuilding Portal (`x=3..6`, `y=6..10`, +1 tile south!) ---
            *_crenellated_flat_deck(3, 6, 4, 2, "granite", FORT_SLABS),
            {"part": "c21_roof_flagpole_1x2", "x": 4, "y": 5},
            _fplinth("granite", 3, 9, 4),
            {"part": "c09_sign_guard_crest_1x1", "x": 3, "y": 9},
            {"part": "cavity_arch_2x2", "x": 4, "y": 9},
            {"part": "addon_lantern_lit", "x": 6, "y": 9},
        ],
        "doorEvents": [_door_arch(4, 9)],
    })

    # -------------------------------------------------------------------------
    # 6. `c59_ballista_trebuchet_bastion` — 옥상 발리스타·투석기 중포 보루 (14x9, large)
    #    Featured animated GIF (`featured_gif_index=5`)!
    #    Wide 8w granite artillery deck (`x=0..7`, baseline `y=8`) with trebuchet,
    #    ballista, culverins & pavise barricade + 6w recessed basalt winch tower (`x=8..13`).
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c59_ballista_trebuchet_bastion",
        "name": "옥상 발리스타·투석기 중포 보루",
        "enName": "Rooftop Ballista & Trebuchet Bastion",
        "description": "화강암 평지붕 포대 위에 평형추 투석기와 회전식 발리스타를 배치하고, 하부 청동 컬버린 포곽과 우측 후퇴 흑현무암 탄약 권양탑이 결합된 공성 방어 보루.",
        "cat": "castle",
        "interior": ["barracks", "warehouse"],
        "tags": [
            *COMMON_CASTLE_TAGS,
            "발리스타", "투석기", "트레뷰셋", "포대보루", "중포보루", "공성무기",
            "ballista", "trebuchet", "artillery-bastion", "catapult", "siege-bastion",
        ],
        "width": 14,
        "height": 9,
        "stamps": [
            # --- Recessed Right 6w Basalt Ordnance Hoist Tower (`x=8..13`, `y=0..7`, -1 tile north!) ---
            *_crenellated_flat_deck(8, 0, 6, 2, "basalt", BASALT_SLABS, west_parapet=False, east_parapet=True),
            {"part": "c12_roof_cargo_hoist_2x2", "x": 10, "y": 0},
            _fwall("basalt", 8, 3, 6, l_out=False, r_out=True),
            *_machicolation_row(8, 3, 6, "c59_frieze_murderhole_2x1"),
            {"macro": "band_span", "x": 8, "y": 5, "w": 6, "left": "bg_band_m", "mids": ["bg_band_m"], "right": "bg_band_r"},
            _fplinth("basalt", 8, 6, 6, l_out=False, r_out=True),
            {"part": "c09_win_prison_bars_2w", "x": 10, "y": 6},
            {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 4},
            {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 6},
            {"part": "c34_addon_cannonballs_powder_2x1", "x": 9, "y": 8},
            {"part": "c02_addon_goods_crates_2x1", "x": 12, "y": 8},

            # --- Forward Left 8w Granite Siege Engine Bastion (`x=0..7`, `y=1..8`, +1 tile south!) ---
            *_flat_parapet_deck(0, 1, 8, 2, FORT_SLABS),
            {"part": "c34_roof_trebuchet_2x2", "x": 1, "y": 1},
            {"part": "c21_roof_ballista_2x2", "x": 4, "y": 1},
            {"part": "c21_roof_watch_brazier_1x1", "x": 6, "y": 2},
            _fwall("granite", 0, 4, 8),
            *_machicolation_row(0, 4, 8),
            _fwall("granite", 0, 5, 8),
            {"part": "c34_win_culverin_embrasure_2x2", "x": 1, "y": 5},
            {"part": "c59_banner_joust_1x2", "x": 4, "y": 5},
            {"part": "c34_win_culverin_embrasure_2x2", "x": 5, "y": 5},
            _fplinth("granite", 0, 7, 8),
            {"part": "c59_addon_pavise_barricade_2x1", "x": 0, "y": 8},
            {"part": "c09_sign_guard_crest_1x1", "x": 2, "y": 7},
            {"part": "cavity_arch_2x2", "x": 3, "y": 7},
            {"part": "addon_lantern_lit", "x": 5, "y": 7},
            {"part": "tw_win_arrow_slit_1w", "x": 6, "y": 7},
        ],
        "doorEvents": [_door_arch(3, 7)],
    })

    # -------------------------------------------------------------------------
    # 7. `c59_armored_military_armory` — 중장갑 병기창·군용 대장간 (12x9, large)
    #    Armored Military Armory & Forge: Forward Left 7w Basalt & Brick Iron-Barred
    #    Weapon Vault (`x=0..6`, baseline `y=8`) + Recessed Right 5w Blast-Furnace
    #    Forge Wing (`x=7..11`, baseline `y=7`).
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c59_armored_military_armory",
        "name": "중장갑 병기창·군용 대장간",
        "enName": "Armored Military Armory & Forge",
        "description": "화물 권양기와 쇠창살 무기 금고를 갖춘 전방 내화 흑현무암·적벽돌 병기창 옆으로 용광로 굴뚝과 아케이드 화덕이 타오르는 후퇴 군용 대장간이 맞물린 병기 공방.",
        "cat": "castle",
        "interior": ["smithy", "warehouse"],
        "tags": [
            *COMMON_CASTLE_TAGS,
            "병기창", "군용대장간", "무기고", "갑주공방", "주조소", "대장간",
            "armory", "military-forge", "arsenal", "smithy", "weapon-vault",
        ],
        "width": 12,
        "height": 9,
        "stamps": [
            # --- Recessed Right 5w Blast-Furnace Military Forge (`x=7..11`, `y=0..7`, -1 tile north!) ---
            *_hip_roof_span("bg_roof", 7, 1, 5),
            {"part": "cg_chimney_blast_furnace", "x": 8, "y": 0},
            {"part": "c04_chimney_smokestack_2x2", "x": 10, "y": 0},
            {
                "macro": "wall_span",
                "x": 7, "y": 4, "w": 5,
                "left": "bg_wall_brick2f_mA",
                "mids": ["bg_wall_brick2f_mB", "bg_wall_brick2f_mA"],
                "right": "bg_wall_brick2f_r",
            },
            {"part": "c47_win_glass_furnace_2w", "x": 9, "y": 4},
            _fplinth("basalt", 7, 6, 5, l_out=False, r_out=True),
            {"part": "tc_arcade_forge_bay", "x": 8, "y": 6},
            {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 4},
            {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 6},
            {"part": "c34_addon_halberd_shield_rack_2x1", "x": 7, "y": 8},
            {"part": "c34_addon_cannonballs_powder_2x1", "x": 10, "y": 8},

            # --- Forward Left 7w Armored Basalt & Brick Weapon Vault (`x=0..6`, `y=0..8`, +1 tile south!) ---
            *_crenellated_flat_deck(0, 1, 7, 2, "basalt", BASALT_SLABS),
            {"part": "c12_roof_cargo_hoist_2x2", "x": 2, "y": 0},
            {"part": "c21_roof_watch_brazier_1x1", "x": 5, "y": 2},
            {
                "macro": "wall_span",
                "x": 0, "y": 4, "w": 7,
                "left": "bg_wall_brick2f_l",
                "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
                "right": "bg_wall_brick2f_r",
            },
            {"part": "c09_win_prison_bars_2w", "x": 1, "y": 4},
            {"part": "c09_banner_shield_1x2", "x": 3, "y": 4},
            {"part": "c09_win_prison_bars_2w", "x": 4, "y": 4},
            {"macro": "band_span", "x": 0, "y": 6, "w": 7, "left": "bg_band_l", "mids": ["bg_band_m"], "right": "bg_band_r"},
            _fplinth("basalt", 0, 7, 7),
            {"part": "c04_sign_smithy_1x1", "x": 1, "y": 7},
            {"part": "cavity_arch_2x2", "x": 2, "y": 7},
            {"part": "c14_sign_shield_sword_1x1", "x": 4, "y": 7},
            {"part": "tw_win_arrow_slit_1w", "x": 5, "y": 7},
        ],
        "doorEvents": [_door_arch(2, 7)],
    })

    # -------------------------------------------------------------------------
    # 8. `c59_warhorse_cavalry_barracks` — 군마 기병대 병영·방어 마구간 (13x9, large)
    #    Warhorse Cavalry Barracks & Stables: Recessed Left 6w Timber-Decked
    #    Warhorse Stalls (`x=0..5`, baseline `y=7`) + Forward Right 7w Stone &
    #    Weathered-Shingle Cavalry Barracks Hall (`x=6..12`, baseline `y=8`).
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c59_warhorse_cavalry_barracks",
        "name": "군마 기병대 병영·방어 마구간",
        "enName": "Warhorse Cavalry Barracks & Stables",
        "description": "건초 도르래와 개방형 군마 마방·여물통이 갖춰진 좌측 후퇴 마구간 익랑과, 기사단 창기병 군기가 걸린 우측 전진 2층 기병대 병영 본관.",
        "cat": "castle",
        "interior": ["stable", "barracks"],
        "tags": [
            *COMMON_CASTLE_TAGS,
            "기병대", "마구간", "군마장", "기병병영", "창기병", "마방",
            "cavalry-barracks", "warhorse-stable", "stable", "lancers", "mounted-guard",
        ],
        "width": 13,
        "height": 9,
        "stamps": [
            # --- Recessed Left 6w Fortified Warhorse Stalls (`x=0..5`, `y=1..7`, -1 tile north!) ---
            *_flat_parapet_deck(0, 1, 6, 2, TIMBER_SLABS, west_parapet=True, east_parapet=False),
            {"part": "c25_roof_hoist_beam_1x2", "x": 2, "y": 1},
            {
                "macro": "wall_span",
                "x": 0, "y": 4, "w": 6,
                "left": "wt_wall_clap2f_l",
                "mids": ["wt_wall_clap2f_mA", "wt_wall_clap2f_mB"],
                "right": "wt_wall_clap2f_mA",
            },
            {"part": "c38_win_hayloft_hoist_2x2", "x": 2, "y": 4},
            {
                "macro": "wall_span",
                "x": 0, "y": 6, "w": 6,
                "left": "wt_wall_cobble1f_l",
                "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
                "right": "wt_wall_cobble1f_mA",
            },
            {"part": "c10_addon_open_stall_bay_3x2", "x": 1, "y": 6},
            {"part": "tw_win_arrow_slit_1w", "x": 4, "y": 6},
            {"part": "c12_ao_seam_left_1x3", "x": 5, "y": 4},
            {"part": "c12_ao_seam_left_1x3", "x": 5, "y": 5},
            {"part": "c10_addon_water_trough_2x1", "x": 0, "y": 8},
            {"part": "c10_addon_hay_bales_2x1", "x": 3, "y": 8},

            # --- Forward Right 7w Stone & Shingle Cavalry Barracks (`x=6..12`, `y=0..8`, +1 tile south!) ---
            *_hip_roof_span("wt_roof", 6, 1, 7),
            {"part": "wt_chimney_stone_2x2", "x": 7, "y": 0},
            {"part": "c21_roof_flagpole_1x2", "x": 11, "y": 0},
            _fwall("granite", 6, 4, 7),
            {"part": "wt_win_timber_lit_2w", "x": 7, "y": 4},
            {"part": "c59_banner_joust_1x2", "x": 9, "y": 4},
            {"part": "wt_win_timber_lit_2w", "x": 10, "y": 4},
            {"macro": "band_span", "x": 6, "y": 6, "w": 7, "left": "wt_band_l", "mids": ["wt_band_m"], "right": "wt_band_r"},
            _fplinth("granite", 6, 7, 7),
            {"part": "c09_sign_guard_crest_1x1", "x": 7, "y": 7},
            {"part": "cavity_double_2x2", "x": 8, "y": 7},
            {"part": "addon_lantern_lit", "x": 10, "y": 7},
            {"part": "c34_addon_halberd_shield_rack_2x1", "x": 11, "y": 8},
        ],
        "doorEvents": [_door_double(8, 7)],
    })

    # -------------------------------------------------------------------------
    # 9. `c59_basalt_dungeon_lockup` — 흑현무암 지하감옥·중범죄 구치소 (12x9, large)
    #    Basalt Dungeon Prison & Lockup: Forward Left 6w Steep-Roofed Basalt
    #    Warden Keep (`x=0..5`, baseline `y=8`) + Recessed Right 6w Barred
    #    Cellblock (`x=6..11`, baseline `y=7`) with armored iron sally door!
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c59_basalt_dungeon_lockup",
        "name": "흑현무암 지하감옥·중범죄 구치소",
        "enName": "Basalt Dungeon Prison & Lockup",
        "description": "가파른 흑현무암 지붕과 살인구멍 프리즈를 두른 좌측 간수장 탑 옆으로, 쇠창살 감방과 중장갑 철제 비밀 출입문(`c59_addon_sally_iron_door_2x2`)이 봉쇄된 중범죄 구치소.",
        "cat": "castle",
        "interior": ["jail", "guard_room"],
        "tags": [
            *COMMON_CASTLE_TAGS,
            "지하감옥", "감옥", "구치소", "수용소", "중범죄감옥", "흑현무암감옥",
            "dungeon", "prison", "lockup", "jail", "cellblock", "gaol",
        ],
        "width": 12,
        "height": 9,
        "stamps": [
            # --- Recessed Right 6w Basalt Barred Cellblock (`x=6..11`, `y=1..7`, -1 tile north!) ---
            *_crenellated_flat_deck(6, 1, 6, 2, "basalt", BASALT_SLABS, west_parapet=False, east_parapet=True),
            {"part": "c32_roof_gargoyle_crest_2x1", "x": 7, "y": 1},
            {"part": "c21_roof_watch_brazier_1x1", "x": 10, "y": 2},
            _fwall("basalt", 6, 4, 6, l_out=False, r_out=True),
            {"part": "c09_win_prison_bars_2w", "x": 7, "y": 4},
            {"part": "c09_win_prison_bars_2w", "x": 9, "y": 4},
            _fplinth("basalt", 6, 6, 6, l_out=False, r_out=True),
            {"part": "c09_win_prison_bars_1w", "x": 7, "y": 6},
            {"part": "c59_addon_sally_iron_door_2x2", "x": 9, "y": 6},
            {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 4},
            {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 6},

            # --- Forward Left 6w Steep-Roofed Basalt Warden Keep (`x=0..5`, `y=0..8`, +1 tile south!) ---
            *_basalt_steep_roof(0, 0, 6),
            _fwall("basalt", 0, 3, 6),
            *_machicolation_row(0, 3, 6, "c59_frieze_murderhole_2x1"),
            _fwall("basalt", 0, 5, 6),
            {"part": "c09_win_prison_bars_2w", "x": 1, "y": 5},
            {"part": "tw_win_arrow_slit_1w", "x": 4, "y": 5},
            _fplinth("basalt", 0, 7, 6),
            {"part": "c09_sign_jail_keys_1x1", "x": 1, "y": 7},
            {"part": "cavity_arch_2x2", "x": 2, "y": 7},
            {"part": "addon_lantern_lit", "x": 4, "y": 7},
        ],
        "doorEvents": [_door_arch(2, 7)],
    })

    # -------------------------------------------------------------------------
    # 10. `c59_river_arch_redoubt` — 수문 아치 강변 방어 보루 (12x10, large)
    #     River-Arch Fortified Redoubt: Twin projecting 4w riverside bastions
    #     (`x=0..3` & `x=8..11`, baseline `y=9`) flanking a recessed 4w river
    #     culvert water-gate arch & boom-chain capstan bridge (`x=4..7`, `y=8`).
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c59_river_arch_redoubt",
        "name": "수문 아치 강변 방어 보루",
        "enName": "River-Arch Fortified Redoubt",
        "description": "쇠사슬 캡스턴 권양기와 철창 수문 아치를 품은 중앙 강변 수문교 양옆으로 보초 감시초소와 컬버린 포문을 갖춘 쌍둥이 방어 보루가 돌출한 도하 요새.",
        "cat": "castle",
        "interior": ["guard_room", "barracks"],
        "tags": [
            *COMMON_CASTLE_TAGS,
            "강변보루", "수문보루", "도하요새", "수문아치", "하구보루", "각형보루",
            "river-redoubt", "water-gate", "culvert-fort", "bridgehead", "redoubt",
        ],
        "width": 12,
        "height": 10,
        "stamps": [
            # --- Central Recessed 4w Water-Gate & Chain Capstan Span (`x=4..7`, `y=2..8`, -1 tile north!) ---
            *_flat_parapet_deck(4, 2, 4, 2, SLATE_SLABS, west_parapet=False, east_parapet=False),
            {"part": "c40_harbour_chain_capstan_2x2", "x": 5, "y": 2},
            _fwall("granite", 4, 5, 4, l_out=False, r_out=False),
            {"part": "c34_win_bastion_slits_2x2", "x": 5, "y": 5},
            _fplinth("granite", 4, 7, 4, l_out=False, r_out=False),
            {"part": "c34_addon_sally_port_arch_2x2", "x": 5, "y": 7},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 5},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 7},
            {"part": "c12_ao_seam_left_1x3", "x": 7, "y": 5},
            {"part": "c12_ao_seam_left_1x3", "x": 7, "y": 6},
            {"part": "c23_addon_mooring_posts_2x1", "x": 5, "y": 9},

            # --- West Projecting 4w Guard Bastion (`x=0..3`, `y=0..9`, +1 tile south!) ---
            *_crenellated_flat_deck(0, 1, 4, 2, "granite", FORT_SLABS),
            {"part": "c21_roof_flagpole_1x2", "x": 1, "y": 0},
            {"part": "c21_roof_watch_brazier_1x1", "x": 2, "y": 2},
            _fwall("granite", 0, 4, 4),
            *_machicolation_row(0, 4, 4),
            _fwall("granite", 0, 6, 4),
            {"part": "cf_win_granite_2w", "x": 1, "y": 6},
            _fplinth("granite", 0, 8, 4),
            {"part": "c09_sign_guard_crest_1x1", "x": 0, "y": 8},
            {"part": "cavity_arch_2x2", "x": 1, "y": 8},
            {"part": "addon_lantern_lit", "x": 3, "y": 8},

            # --- East Projecting 4w Sentry & Culverin Bastion (`x=8..11`, `y=1..9`, +1 tile south!) ---
            *_crenellated_flat_deck(8, 1, 4, 2, "granite", FORT_SLABS),
            {"part": "c59_roof_sentry_bartizan_2x2", "x": 9, "y": 1},
            _fwall("granite", 8, 4, 4),
            *_machicolation_row(8, 4, 4),
            _fwall("granite", 8, 6, 4),
            {"part": "c34_win_culverin_embrasure_2x2", "x": 9, "y": 6},
            _fplinth("granite", 8, 8, 4),
            {"part": "tw_win_arrow_slit_1w", "x": 10, "y": 8},
            {"part": "c48_addon_hawser_bollard_2x1", "x": 8, "y": 9},
        ],
        "doorEvents": [_door_arch(1, 8)],
    })

    # -------------------------------------------------------------------------
    # 11. `c59_ucourtyard_training_barracks` — U자 연병장 수비대 훈련 병영 (14x11, xlarge)
    #     U-Courtyard Garrison Training Barracks: Cleanly separated West (`x=0..3`)
    #     & East (`x=10..13`) forward dormitory wings framing a stone drill yard
    #     (`x=4..9, y=8..10`) before the North Mess & Command Hall (`x=4..9, y=0..7`).
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c59_ucourtyard_training_barracks",
        "name": "U자 연병장 수비대 훈련 병영",
        "enName": "U-Courtyard Garrison Training Barracks",
        "description": "좌우로 전진한 쌍둥이 분대 생활관 익랑이 판석 연병장을 U자로 감싸고, 활쏘기 과녁과 공성 방패 바리케이드 사이로 중앙 본관 대문이 열리는 훈련 대병영.",
        "cat": "castle",
        "interior": ["barracks", "great_hall"],
        "tags": [
            *COMMON_CASTLE_TAGS,
            "연병장", "훈련병영", "중정병영", "대병영", "주둔지", "막사",
            "training-barracks", "courtyard-barracks", "drill-yard", "garrison", "u-plan",
        ],
        "width": 14,
        "height": 11,
        "stamps": [
            # --- Paved Stone Military Drill Courtyard (`x=4..9, y=8..10`) ---
            *[
                {"part": "tc2_courtyard_floor_mA" if (cx + cy) % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": cy}
                for cy in range(8, 11)
                for cx in range(4, 10)
            ],

            # --- North Recessed 6w Command & Mess Hall (`x=4..9`, `y=0..7`, courtyard baseline `y=7`) ---
            *_crenellated_flat_deck(4, 1, 6, 2, "granite", FORT_SLABS, west_parapet=False, east_parapet=False),
            {"part": "c21_roof_flagpole_1x2", "x": 6, "y": 0},
            {"part": "c11_roof_skylight_2x1", "x": 4, "y": 2},
            {"part": "c11_roof_skylight_2x1", "x": 8, "y": 2},
            _fwall("granite", 4, 4, 6, l_out=False, r_out=False),
            {"part": "cf_win_granite_2w", "x": 5, "y": 4},
            {"part": "c59_banner_joust_1x2", "x": 7, "y": 4},
            _fplinth("granite", 4, 6, 6, l_out=False, r_out=False),
            {"part": "c09_sign_guard_crest_1x1", "x": 5, "y": 6},
            {"part": "cavity_double_2x2", "x": 6, "y": 6},
            {"part": "addon_lantern_lit", "x": 8, "y": 6},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 4},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 6},
            {"part": "c12_ao_seam_left_1x3", "x": 9, "y": 4},
            {"part": "c12_ao_seam_left_1x3", "x": 9, "y": 5},
            # Courtyard training props on outer flanks (`x=4` & `x=8..9`), keeping `x=6..7` walk lane 100% clear!
            {"part": "c21_addon_archery_target_1x2", "x": 4, "y": 8},
            {"part": "c59_addon_pavise_barricade_2x1", "x": 8, "y": 9},

            # --- West Projecting 4w Squad Dormitory Wing (`x=0..3`, `y=2..10`, +3 tiles south!) ---
            *_crenellated_flat_deck(0, 2, 4, 2, "granite", FORT_SLABS),
            {"part": "c21_roof_watch_brazier_1x1", "x": 1, "y": 3},
            _fwall("granite", 0, 5, 4),
            {"part": "c34_win_bastion_slits_2x2", "x": 1, "y": 5},
            _fwall("granite", 0, 7, 4),
            {"part": "cf_win_granite_2w", "x": 1, "y": 7},
            _fplinth("granite", 0, 9, 4),
            {"part": "tw_win_arrow_slit_1w", "x": 2, "y": 9},
            {"part": "c34_addon_halberd_shield_rack_2x1", "x": 0, "y": 10},

            # --- East Projecting 4w Squad Dormitory Wing (`x=10..13`, `y=2..10`, +3 tiles south!) ---
            *_crenellated_flat_deck(10, 2, 4, 2, "granite", FORT_SLABS),
            {"part": "c21_roof_watch_brazier_1x1", "x": 12, "y": 3},
            _fwall("granite", 10, 5, 4),
            {"part": "c34_win_bastion_slits_2x2", "x": 11, "y": 5},
            _fwall("granite", 10, 7, 4),
            {"part": "cf_win_granite_2w", "x": 11, "y": 7},
            _fplinth("granite", 10, 9, 4),
            {"part": "tw_win_arrow_slit_1w", "x": 11, "y": 9},
            {"part": "c09_addon_weapon_rack_2x1", "x": 12, "y": 10},
        ],
        "doorEvents": [_door_double(6, 6)],
    })

    # -------------------------------------------------------------------------
    # 12. `c59_knight_order_chapter_keep` — 기사단 참사회 본성 성관 (13x10, large)
    #     Knight-Order Chapter Keep: Central +1-tile projecting 7w Ashlar & Royal
    #     Slate Chapter Hall (`x=3..9`, baseline `y=9`) with rose oculus, stained
    #     lancets, griffin statues & tournament joust banners + twin recessed 3w
    #     crimson-crenellated heraldic bastions (`x=0..2` & `x=10..12`, `y=8`).
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c59_knight_order_chapter_keep",
        "name": "기사단 참사회 본성 성관",
        "enName": "Knight-Order Chapter Keep",
        "description": "장미창과 스테인드글라스 창·그리핀 석상·마상창시합 군기로 장식된 다듬돌 청석 지붕 참사회 본관 양옆으로 진홍 성가퀴 보루가 호위하는 성기사단 성관.",
        "cat": "castle",
        "interior": ["great_hall", "chapel", "barracks"],
        "tags": [
            *COMMON_CASTLE_TAGS,
            "기사단", "성기사단", "참사회관", "기사단본부", "마상시합", "성관",
            "knight-order", "chapter-house", "paladin-keep", "chivalry", "jousting",
        ],
        "width": 13,
        "height": 10,
        "stamps": [
            # --- West & East Recessed 3w Heraldic Bastions (`x=0..2` & `x=10..12`, `y=2..8`, -1 tile north!) ---
            *_crenellated_flat_deck(0, 2, 3, 2, "granite", FORT_SLABS, west_parapet=True, east_parapet=False),
            {"part": "c21_roof_watch_brazier_1x1", "x": 1, "y": 3},
            _ashlar_wall(0, 5, 3, l_out=True, r_out=False),
            {"part": "c59_banner_joust_1x2", "x": 1, "y": 5},
            _ashlar_plinth(0, 7, 3, l_out=True, r_out=False),
            {"part": "tw_win_arrow_slit_1w", "x": 1, "y": 7},
            {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 5},
            {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 6},

            *_crenellated_flat_deck(10, 2, 3, 2, "granite", FORT_SLABS, west_parapet=False, east_parapet=True),
            {"part": "c21_roof_watch_brazier_1x1", "x": 11, "y": 3},
            _ashlar_wall(10, 5, 3, l_out=False, r_out=True),
            {"part": "c59_banner_joust_1x2", "x": 11, "y": 5},
            _ashlar_plinth(10, 7, 3, l_out=False, r_out=True),
            {"part": "tw_win_arrow_slit_1w", "x": 11, "y": 7},
            {"part": "rd_ao_seam_right_1x2", "x": 10, "y": 5},
            {"part": "rd_ao_seam_right_1x2", "x": 10, "y": 7},

            # --- Central Projecting 7w Knight-Order Chapter Hall (`x=3..9`, `y=0..9`, +1 tile south!) ---
            *_hip_roof_span("sl_roof_hip", 3, 0, 7, plain_mids=True),
            {"part": "c07_cross_finial_2x2", "x": 5, "y": 0},
            _ashlar_wall(3, 3, 7),
            {"part": "c59_banner_joust_1x2", "x": 4, "y": 3},
            {"part": "rm_win_rose_oculus_2w", "x": 5, "y": 3},
            {"part": "c59_banner_joust_1x2", "x": 8, "y": 3},
            _ashlar_wall(3, 5, 7),
            {"part": "sl_win_lancet_stained", "x": 4, "y": 5},
            {"part": "c20_banner_royal_1x2", "x": 6, "y": 5},
            {"part": "sl_win_lancet_stained", "x": 7, "y": 5},
            {"macro": "band_span", "x": 3, "y": 7, "w": 7, "left": "sl_band_cornice_l", "mids": ["sl_band_cornice_m"], "right": "sl_band_cornice_r"},
            _ashlar_plinth(3, 8, 7),
            {"part": "c33_addon_griffin_statue_1x2", "x": 3, "y": 8},
            {"part": "c07_sign_guild_crest_1x1", "x": 4, "y": 8},
            {"part": "cavity_arch_2x2", "x": 5, "y": 8},
            {"part": "addon_lantern_lit", "x": 7, "y": 8},
            {"part": "c33_addon_griffin_statue_1x2", "x": 8, "y": 8},
        ],
        "doorEvents": [_door_arch(5, 8)],
    })

    # -------------------------------------------------------------------------
    # 13. `c59_powder_siege_magazine` — 화약고·공성 병참 창고 (11x8, large)
    #     Powder Magazine & Siege Depot: Heavily buttressed blast-proof basalt
    #     powder vault (`x=0..6`, baseline `y=7`) with blast-vent cupola + 4w
    #     recessed sandstone ordnance depot (`x=7..10`, baseline `y=6`).
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c59_powder_siege_magazine",
        "name": "화약고·공성 병참 창고",
        "enName": "Powder Magazine & Siege Depot",
        "description": "폭압 배출 환기구와 석조 부벽으로 보강한 창문 없는 흑현무암 내폭 화약고 옆으로 도르래 탄약 창고와 포탄·화약통 적재장이 이어진 공성 병참고.",
        "cat": "castle",
        "interior": ["warehouse", "storeroom"],
        "tags": [
            *COMMON_CASTLE_TAGS,
            "화약고", "탄약고", "병참창고", "공성창고", "내폭벙커", "군수창고",
            "powder-magazine", "siege-depot", "munitions", "ammunition-vault", "ordnance",
        ],
        "width": 11,
        "height": 8,
        "stamps": [
            # --- Recessed Right 4w Sandstone Siege Depot (`x=7..10`, `y=0..6`, -1 tile north!) ---
            *_flat_parapet_deck(7, 1, 4, 2, FORT_SLABS, west_parapet=False, east_parapet=True),
            {"part": "c12_roof_cargo_hoist_2x2", "x": 8, "y": 0},
            {"macro": "band_span", "x": 7, "y": 4, "w": 4, "left": "tg_band_stone_m", "mids": ["tg_band_stone_m"], "right": "tg_band_stone_r"},
            _fplinth("sandstone", 7, 5, 4, l_out=False, r_out=True),
            {"part": "c52_win_hatch_doors_2w", "x": 8, "y": 5},
            {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 4},
            {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 5},
            {"part": "c34_addon_cannonballs_powder_2x1", "x": 7, "y": 7},
            {"part": "c02_addon_goods_crates_2x1", "x": 9, "y": 7},

            # --- Forward Left 7w Buttressed Basalt Powder Magazine (`x=0..6`, `y=0..7`, +1 tile south!) ---
            *_crenellated_flat_deck(0, 0, 7, 2, "basalt", BASALT_SLABS),
            {"part": "c16_roof_gear_vent_2x2", "x": 2, "y": 0},
            _fwall("basalt", 0, 3, 7),
            {"part": "tw_win_arrow_slit_1w", "x": 1, "y": 3},
            {"part": "tw_win_arrow_slit_1w", "x": 4, "y": 3},
            {"macro": "band_span", "x": 0, "y": 5, "w": 7, "left": "bg_band_l", "mids": ["bg_band_m"], "right": "bg_band_r"},
            _fplinth("basalt", 0, 6, 7),
            {"part": "sl_pilaster_buttress_4h", "x": 0, "y": 3},
            {"part": "sl_pilaster_buttress_4h", "x": 6, "y": 3},
            {"part": "c09_sign_guard_crest_1x1", "x": 1, "y": 6},
            {"part": "cavity_arch_2x2", "x": 2, "y": 6},
            {"part": "c09_win_prison_bars_1w", "x": 5, "y": 6},
        ],
        "doorEvents": [_door_arch(2, 6)],
    })

    # -------------------------------------------------------------------------
    # 14. `c59_twintower_barbican_gate` — 쌍탑 바비칸 전초 성문 (14x10, large)
    #     Twin-Tower Barbican Gate: Twin +1-tile forward-projecting steep-roofed
    #     dark-basalt barbican towers (`x=0..3` & `x=10..13`, baseline `y=9`)
    #     flanking a recessed ballista-topped drawbridge gatehouse (`x=4..9`,
    #     `y=8`) showcasing `c59_addon_drawbridge_arch_2x2`!
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c59_twintower_barbican_gate",
        "name": "쌍탑 바비칸 전초 성문",
        "enName": "Twin-Tower Barbican Gate",
        "description": "가파른 흑현무암 지붕과 살인구멍 프리즈를 이고 전진한 쌍둥이 바비칸 전초탑 사이로, 쇠사슬 도개교 아치(`c59_addon_drawbridge_arch_2x2`)와 옥상 발리스타가 지키는 전초 대성문.",
        "cat": "castle",
        "interior": ["guard_room", "barracks"],
        "tags": [
            *COMMON_CASTLE_TAGS,
            "바비칸", "쌍탑성문", "도개교", "전초성문", "외성문", "옹성",
            "barbican", "drawbridge", "twin-tower-gate", "gatehouse", "outwork",
        ],
        "width": 14,
        "height": 10,
        "stamps": [
            # --- Central Recessed 6w Drawbridge & Ballista Gate Span (`x=4..9`, `y=1..8`, -1 tile north!) ---
            *_crenellated_flat_deck(4, 1, 6, 2, "basalt", BASALT_SLABS, west_parapet=False, east_parapet=False),
            {"part": "c21_roof_ballista_2x2", "x": 6, "y": 1},
            _fwall("basalt", 4, 4, 6, l_out=False, r_out=False),
            *_machicolation_row(4, 4, 6, "c59_frieze_murderhole_2x1"),
            _fplinth("basalt", 4, 6, 6, l_out=False, r_out=False),
            _fplinth("basalt", 4, 7, 6, l_out=False, r_out=False),
            {"part": "tg_arch_carriage_4x4", "x": 5, "y": 5},
            {"part": "c59_addon_drawbridge_arch_2x2", "x": 6, "y": 6},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 4},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 6},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 7},
            {"part": "c12_ao_seam_left_1x3", "x": 9, "y": 4},
            {"part": "c12_ao_seam_left_1x3", "x": 9, "y": 6},

            # --- West Projecting 4w Steep-Crowned Basalt Barbican Tower (`x=0..3`, `y=0..9`, +1 tile south!) ---
            *_basalt_steep_roof(0, 0, 4),
            _fwall("basalt", 0, 3, 4),
            *_machicolation_row(0, 3, 4, "c59_frieze_murderhole_2x1"),
            _fwall("basalt", 0, 5, 4),
            {"part": "cf_win_basalt_2w", "x": 1, "y": 5},
            {"macro": "band_span", "x": 0, "y": 7, "w": 4, "left": "bg_band_l", "mids": ["bg_band_m"], "right": "bg_band_r"},
            _fplinth("basalt", 0, 8, 4),
            {"part": "c09_sign_guard_crest_1x1", "x": 0, "y": 8},
            {"part": "cavity_arch_2x2", "x": 1, "y": 8},
            {"part": "addon_lantern_lit", "x": 3, "y": 8},

            # --- East Projecting 4w Steep-Crowned Basalt Barbican Tower (`x=10..13`, `y=0..9`, +1 tile south!) ---
            *_basalt_steep_roof(10, 0, 4),
            _fwall("basalt", 10, 3, 4),
            *_machicolation_row(10, 3, 4, "c59_frieze_murderhole_2x1"),
            _fwall("basalt", 10, 5, 4),
            {"part": "cf_win_basalt_2w", "x": 11, "y": 5},
            {"macro": "band_span", "x": 10, "y": 7, "w": 4, "left": "bg_band_l", "mids": ["bg_band_m"], "right": "bg_band_r"},
            _fplinth("basalt", 10, 8, 4),
            {"part": "c59_addon_sally_iron_door_2x2", "x": 11, "y": 8},
        ],
        "doorEvents": [_door_arch(1, 8)],
    })

    # -------------------------------------------------------------------------
    # 15. `c59_coastal_seawall_battery` — 해안 방파제 중포 포대 (13x9, large)
    #     Coastal Sea-Wall Cannon Battery: Forward Left 4w Marine Beacon Tower
    #     (`x=0..3`, baseline `y=8`) + Recessed Right 9w Granite Seawall Casemate
    #     (`x=4..12`, baseline `y=7`) armed with triple bronze culverin gunports,
    #     semaphore mast, tide-waterwall & anchor chains.
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c59_coastal_seawall_battery",
        "name": "해안 방파제 중포 포대",
        "enName": "Coastal Sea-Wall Cannon Battery",
        "description": "해양 등대 비콘을 올린 좌측 해안 감시탑과 세마포어 신호대·3연장 청동 컬버린 포곽·해수 방파석벽을 갖춘 우측 해안 방파제 포대.",
        "cat": "castle",
        "interior": ["guard_room", "warehouse"],
        "tags": [
            *COMMON_CASTLE_TAGS,
            "해안포대", "방파제포대", "수군보루", "해안요새", "함포방어", "연안포대",
            "coastal-battery", "seawall-fort", "cannon-battery", "sea-fort", "casemate",
        ],
        "width": 13,
        "height": 9,
        "stamps": [
            # --- Recessed Right 9w Granite Seawall Cannon Casemate (`x=4..12`, `y=1..7`, -1 tile north!) ---
            *_crenellated_flat_deck(4, 1, 9, 2, "granite", SEAWALL_SLABS, west_parapet=False, east_parapet=True),
            {"part": "c48_roof_semaphore_mast_2x2", "x": 6, "y": 1},
            {"part": "c21_roof_watch_brazier_1x1", "x": 10, "y": 2},
            _fwall("granite", 4, 4, 9, l_out=False, r_out=True),
            {"part": "c34_win_culverin_embrasure_2x2", "x": 5, "y": 4},
            {"part": "c34_win_culverin_embrasure_2x2", "x": 8, "y": 4},
            {"part": "c34_win_culverin_embrasure_2x2", "x": 10, "y": 4},
            _fplinth("granite", 4, 6, 9, l_out=False, r_out=True),
            {"part": "c48_wall_tide_waterwall_2x2", "x": 5, "y": 6},
            {"part": "c48_wall_tide_waterwall_2x2", "x": 9, "y": 6},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 4},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 6},
            {"part": "c35_addon_anchor_chain_2x1", "x": 5, "y": 8},
            {"part": "c34_addon_cannonballs_powder_2x1", "x": 9, "y": 8},

            # --- Forward Left 4w Marine Beacon Bastion (`x=0..3`, `y=0..8`, +1 tile south!) ---
            *_crenellated_flat_deck(0, 0, 4, 2, "granite", FORT_SLABS),
            {"part": "c48_cupola_marine_beacon_2x2", "x": 1, "y": 0},
            _fwall("granite", 0, 3, 4),
            *_machicolation_row(0, 3, 4),
            _fwall("granite", 0, 5, 4),
            {"part": "c06_win_porthole_1w", "x": 1, "y": 5},
            {"part": "c06_win_porthole_1w", "x": 2, "y": 5},
            _fplinth("granite", 0, 7, 4),
            {"part": "c06_sign_anchor_1x1", "x": 0, "y": 7},
            {"part": "cavity_arch_2x2", "x": 1, "y": 7},
            {"part": "addon_lantern_lit", "x": 3, "y": 7},
        ],
        "doorEvents": [_door_arch(1, 7)],
    })

    # -------------------------------------------------------------------------
    # 16. `c59_fortified_provision_granary` — 요새 군량미 비축 창고 (12x9, large)
    #     Fortified Military Provision Granary: Recessed Left 4w Sandstone Hoist
    #     & Grain-Drying Bastion (`x=0..3`, baseline `y=7`) + Forward Right 8w
    #     Terracotta-Hipped Machicolated Granary Hall (`x=4..11`, baseline `y=8`).
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c59_fortified_provision_granary",
        "name": "요새 군량미 비축 창고",
        "enName": "Fortified Military Provision Granary",
        "description": "옥상 곡물 건조대와 인양 도르래를 갖춘 좌측 사암 보루와 테라코타 우진각 지붕·마시쿨리·곡물 투입창으로 방비한 우측 군량미 대창고.",
        "cat": "castle",
        "interior": ["storeroom", "warehouse"],
        "tags": [
            *COMMON_CASTLE_TAGS,
            "군량창고", "군량미", "비축창고", "식량창고", "병참기지", "곡물창고",
            "provision-granary", "military-granary", "commissary", "storehouse", "supply-depot",
        ],
        "width": 12,
        "height": 9,
        "stamps": [
            # --- Recessed Left 4w Sandstone Hoist & Drying Bastion (`x=0..3`, `y=1..7`, -1 tile north!) ---
            *_crenellated_flat_deck(0, 1, 4, 2, "sandstone", FORT_SLABS, west_parapet=True, east_parapet=False),
            {"part": "c22_roof_grain_drying_2x1", "x": 1, "y": 2},
            _fwall("sandstone", 0, 4, 4, l_out=True, r_out=False),
            {"part": "c52_win_hatch_doors_2w", "x": 1, "y": 4},
            _fplinth("sandstone", 0, 6, 4, l_out=True, r_out=False),
            {"part": "tw_win_arrow_slit_1w", "x": 1, "y": 6},
            {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 4},
            {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 5},
            {"part": "c04_addon_grain_sacks_2x1", "x": 0, "y": 8},
            {"part": "c18_addon_salt_barrels_2x1", "x": 2, "y": 8},

            # --- Forward Right 8w Machicolated Provision Granary (`x=4..11`, `y=0..8`, +1 tile south!) ---
            *_hip_roof_span("tc_roof_hip", 4, 0, 8),
            {"part": "ci_dormer_terracotta_2x2", "x": 6, "y": 0},
            {"part": "ci_dormer_terracotta_2x2", "x": 9, "y": 0},
            _fwall("sandstone", 4, 3, 8),
            *_machicolation_row(4, 3, 8),
            _fwall("sandstone", 4, 5, 8),
            {"part": "c52_win_hatch_doors_2w", "x": 5, "y": 5},
            {"part": "c09_banner_shield_1x2", "x": 7, "y": 5},
            {"part": "c52_win_hatch_doors_2w", "x": 9, "y": 5},
            _fplinth("sandstone", 4, 7, 8),
            {"part": "c02_sign_grocer_1x1", "x": 5, "y": 7},
            {"part": "cavity_double_2x2", "x": 6, "y": 7},
            {"part": "addon_lantern_lit", "x": 8, "y": 7},
            {"part": "tw_win_arrow_slit_1w", "x": 10, "y": 7},
        ],
        "doorEvents": [_door_double(6, 7)],
    })

    # -------------------------------------------------------------------------
    # 17. `c59_captains_warroom_hall` — 수비대장 작전회의 지휘관 (13x10, large)
    #     Captain's War-Room Command Hall: Central +1-tile forward 5w Command
    #     Pavilion (`x=4..8`, baseline `y=9`) crowned with copper war-room lantern
    #     + Left 4w Brass-Telescope Strategy Wing (`x=0..3`) & Right 4w Carrier-
    #     Pigeon Dispatch Wing (`x=9..12`, baseline `y=8`).
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c59_captains_warroom_hall",
        "name": "수비대장 작전회의 지휘관",
        "enName": "Captain's War-Room Command Hall",
        "description": "동판 채광 천창을 얹은 중앙 작전회의 본관 좌우로 황동 관측 망원경 익랑과 군용 전서구 통신장 익랑이 대칭 단차를 이루는 수비대장 지휘관.",
        "cat": "castle",
        "interior": ["great_hall", "guard_room"],
        "tags": [
            *COMMON_CASTLE_TAGS,
            "작전회의실", "수비대장실", "지휘소", "사령실", "전략회의관", "전서구탑",
            "war-room", "command-hall", "captains-quarters", "tactical-hq", "signal-corps",
        ],
        "width": 13,
        "height": 10,
        "stamps": [
            # --- Left Recessed 4w Observation & Map Wing (`x=0..3`, `y=2..8`, -1 tile north!) ---
            *_flat_parapet_deck(0, 2, 4, 2, SLATE_SLABS, west_parapet=True, east_parapet=False),
            {"part": "c17_roof_brass_telescope_2x2", "x": 1, "y": 2},
            _ashlar_wall(0, 5, 4, l_out=True, r_out=False),
            {"part": "cg_win_civic_council_2w", "x": 1, "y": 5},
            _ashlar_plinth(0, 7, 4, l_out=True, r_out=False),
            {"part": "sl_win_ashlar_lit_2w", "x": 1, "y": 7},
            {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 5},
            {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 6},
            {"part": "c07_addon_notice_board_2x1", "x": 1, "y": 9},

            # --- Right Recessed 4w Carrier-Pigeon Dispatch Wing (`x=9..12`, `y=2..8`, -1 tile north!) ---
            *_flat_parapet_deck(9, 2, 4, 2, SLATE_SLABS, west_parapet=False, east_parapet=True),
            {"part": "c28_roof_pigeon_coop_2x2", "x": 10, "y": 2},
            _ashlar_wall(9, 5, 4, l_out=False, r_out=True),
            {"part": "cg_win_civic_council_2w", "x": 10, "y": 5},
            _ashlar_plinth(9, 7, 4, l_out=False, r_out=True),
            {"part": "sl_win_ashlar_lit_2w", "x": 10, "y": 7},
            {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 5},
            {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 7},
            {"part": "c34_addon_halberd_shield_rack_2x1", "x": 10, "y": 9},

            # --- Central Projecting 5w War-Room Pavilion (`x=4..8`, `y=0..9`, +1 tile south!) ---
            *_crenellated_flat_deck(4, 1, 5, 2, "granite", FORT_SLABS),
            {"part": "c41_crown_copper_lantern_3x2", "x": 5, "y": 0},
            {"macro": "band_span", "x": 4, "y": 4, "w": 5, "left": "sl_band_cornice_l", "mids": ["sl_band_cornice_m"], "right": "sl_band_cornice_r"},
            _ashlar_wall(4, 5, 5),
            {"part": "c08_win_french_balcony_2w", "x": 5, "y": 5},
            {"part": "c20_banner_royal_1x2", "x": 7, "y": 5},
            {"macro": "band_span", "x": 4, "y": 7, "w": 5, "left": "sl_band_cornice_l", "mids": ["sl_band_cornice_m"], "right": "sl_band_cornice_r"},
            _ashlar_plinth(4, 8, 5),
            {"part": "c17_sign_compass_map_1x1", "x": 4, "y": 8},
            {"part": "cavity_double_2x2", "x": 5, "y": 8},
            {"part": "addon_lantern_lit", "x": 7, "y": 8},
        ],
        "doorEvents": [_door_double(5, 8)],
    })

    # -------------------------------------------------------------------------
    # 18. `c59_fortress_chapel_crypt` — 성채 수호 예배당·전사자 납골당 (12x10, large)
    #     Fortress Chapel & Guard Crypt: Forward Left 8w Royal-Slate & Ashlar
    #     Fortified Garrison Chapel (`x=0..7`, baseline `y=9`) with cross finial,
    #     rose window & buttresses + Recessed Right 4w Basalt Guard Crypt (`x=8..11`,
    #     baseline `y=8`) with bronze bell-arch, gravestones & armored iron door.
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c59_fortress_chapel_crypt",
        "name": "성채 수호 예배당·전사자 납골당",
        "enName": "Fortress Chapel & Guard Crypt",
        "description": "황금 십자가와 장미창·석조 부벽을 갖춘 전방 성채 예배당 옆으로, 종루 아치와 철제 납골당 봉인문이 자리한 후퇴 흑현무암 전사자 묘역이 이어진 성소.",
        "cat": "castle",
        "interior": ["chapel", "guard_room"],
        "tags": [
            *COMMON_CASTLE_TAGS,
            "성채예배당", "군종예배당", "납골당", "지하묘지", "추모성당", "예배당",
            "fortress-chapel", "guard-crypt", "garrison-chapel", "mausoleum", "chapel",
        ],
        "width": 12,
        "height": 10,
        "stamps": [
            # --- Recessed Right 4w Basalt Guard Crypt & Bell Bastion (`x=8..11`, `y=0..8`, -1 tile north!) ---
            *_crenellated_flat_deck(8, 1, 4, 2, "basalt", BASALT_SLABS, west_parapet=False, east_parapet=True),
            {"part": "c19_roof_bell_arch_2x2", "x": 9, "y": 0},
            _fwall("basalt", 8, 4, 4, l_out=False, r_out=True),
            {"part": "mc_win_arch_chapel_1w", "x": 9, "y": 4},
            {"part": "mc_win_arch_chapel_1w", "x": 10, "y": 4},
            {"macro": "band_span", "x": 8, "y": 6, "w": 4, "left": "bg_band_m", "mids": ["bg_band_m"], "right": "bg_band_r"},
            _fplinth("basalt", 8, 7, 4, l_out=False, r_out=True),
            {"part": "c59_addon_sally_iron_door_2x2", "x": 9, "y": 7},
            {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 4},
            {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 7},
            {"part": "c32_addon_gravestones_2x1", "x": 9, "y": 9},

            # --- Forward Left 8w Fortified Ashlar & Slate Chapel Nave (`x=0..7`, `y=0..9`, +1 tile south!) ---
            *_hip_roof_span("sl_roof_hip", 0, 0, 8, plain_mids=True),
            {"part": "c07_cross_finial_2x2", "x": 3, "y": 0},
            _ashlar_wall(0, 3, 8),
            {"part": "c59_banner_joust_1x2", "x": 1, "y": 3},
            {"part": "cc_win_rose_chapel_2w", "x": 3, "y": 3},
            {"part": "c59_banner_joust_1x2", "x": 6, "y": 3},
            _ashlar_wall(0, 5, 8),
            {"part": "sl_win_lancet_stained", "x": 1, "y": 5},
            {"part": "sl_win_lancet_stained", "x": 5, "y": 5},
            {"macro": "band_span", "x": 0, "y": 7, "w": 8, "left": "sl_band_cornice_l", "mids": ["sl_band_cornice_m"], "right": "sl_band_cornice_r"},
            _ashlar_plinth(0, 8, 8),
            {"part": "sl_pilaster_buttress_4h", "x": 0, "y": 5},
            {"part": "sl_pilaster_buttress_4h", "x": 7, "y": 5},
            {"part": "c19_sign_hearth_cross_1x1", "x": 2, "y": 8},
            {"part": "cavity_arch_2x2", "x": 3, "y": 8},
            {"part": "addon_lantern_lit", "x": 5, "y": 8},
        ],
        "doorEvents": [_door_arch(3, 8)],
    })

    # -------------------------------------------------------------------------
    # 19. `c59_threetier_basalt_citadel` — 3단 계단식 흑현무암 대성채 (14x12, xlarge)
    #     Three-Tier Stepped Basalt Citadel: Cleanly column-separated flanking
    #     bastions (`x=0..2` & `x=11..13`, baseline `y=10`) + Central +1-tile
    #     projecting 8w Citadel (`x=3..10`, baseline `y=11`) stepping up to a
    #     centered 4w Apex Beacon Keep (`x=5..8, y=0..4`)!
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c59_threetier_basalt_citadel",
        "name": "3단 계단식 흑현무암 대성채",
        "enName": "Three-Tier Stepped Basalt Citadel",
        "description": "좌우 측면 보루 위로 중앙 2단 살인구멍 성채와 최상단 3단 봉수 천수각이 계단식 피라미드 매스로 치솟은 난공불락 흑현무암 대성채.",
        "cat": "castle",
        "interior": ["great_hall", "jail", "barracks"],
        "tags": [
            *COMMON_CASTLE_TAGS,
            "3단성채", "계단식성채", "흑현무암대성채", "난공불락", "대천수각", "마왕성",
            "three-tier-citadel", "stepped-citadel", "basalt-citadel", "fortress-keep", "citadel",
        ],
        "width": 14,
        "height": 12,
        "stamps": [
            # --- Tier 1 Recessed West & East 3w Basalt Flank Bastions (`x=0..2` & `x=11..13`, `y=4..10`) ---
            *_crenellated_flat_deck(0, 5, 3, 2, "basalt", BASALT_SLABS, west_parapet=True, east_parapet=False),
            {"part": "c21_roof_flagpole_1x2", "x": 1, "y": 4},
            _fwall("basalt", 0, 8, 3, l_out=True, r_out=False),
            _fplinth("basalt", 0, 9, 3, l_out=True, r_out=False),
            {"part": "tw_win_arrow_slit_1w", "x": 1, "y": 9},
            {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 8},

            *_crenellated_flat_deck(11, 5, 3, 2, "basalt", BASALT_SLABS, west_parapet=False, east_parapet=True),
            {"part": "c21_roof_flagpole_1x2", "x": 12, "y": 4},
            _fwall("basalt", 11, 8, 3, l_out=False, r_out=True),
            _fplinth("basalt", 11, 9, 3, l_out=False, r_out=True),
            {"part": "tw_win_arrow_slit_1w", "x": 12, "y": 9},
            {"part": "rd_ao_seam_right_1x2", "x": 11, "y": 9},

            # --- Tier 2 Central Projecting 8w Basalt Keep Deck (`x=3..10`, `y=4..11`, +1 tile south!) ---
            *_crenellated_flat_deck(3, 4, 8, 2, "basalt", BASALT_SLABS),
            {"part": "c21_roof_watch_brazier_1x1", "x": 4, "y": 5},
            {"part": "c21_roof_watch_brazier_1x1", "x": 9, "y": 5},

            # --- Tier 3 Centered 4w Apex Beacon Keep (`x=5..8`, `y=0..4`, grounded onto Tier 2 `y=5` deck!) ---
            *_crenellated_flat_deck(5, 0, 4, 2, "basalt", BASALT_SLABS),
            {"part": "c34_roof_signal_beacon_2x2", "x": 6, "y": 0},
            _fplinth("basalt", 5, 3, 4),
            {"part": "tw_win_arrow_slit_1w", "x": 6, "y": 3},

            # --- Tier 2 Lower Murder-Hole Walls & Portal (`x=3..10`, `y=7..11`) ---
            _fwall("basalt", 3, 7, 8),
            *_machicolation_row(3, 7, 8, "c59_frieze_murderhole_2x1"),
            _fwall("basalt", 3, 8, 8),
            {"part": "cf_win_basalt_2w", "x": 4, "y": 8},
            {"part": "c59_banner_joust_1x2", "x": 6, "y": 8},
            {"part": "c59_banner_joust_1x2", "x": 7, "y": 8},
            {"part": "cf_win_basalt_2w", "x": 8, "y": 8},
            _fplinth("basalt", 3, 10, 8),
            {"part": "c09_win_prison_bars_1w", "x": 4, "y": 10},
            {"part": "c09_sign_guard_crest_1x1", "x": 5, "y": 10},
            {"part": "cavity_arch_2x2", "x": 6, "y": 10},
            {"part": "addon_lantern_lit", "x": 8, "y": 10},
            {"part": "c09_win_prison_bars_1w", "x": 9, "y": 10},
        ],
        "doorEvents": [_door_arch(6, 10)],
    })

    # -------------------------------------------------------------------------
    # 20. `c59_grand_frontier_fortress_hq` — 변경 총사령부 대요새 본청 (15x11, xlarge)
    #     Grand Frontier Fortress Headquarters (15x11): Twin forward-projecting
    #     4w Granite Culverin Bastion Towers (`x=0..3` & `x=11..14`, baseline `y=10`)
    #     framing a 7w Royal-Slate Marshal's Command Keep (`x=4..10`, baseline `y=9`)
    #     and paved ceremonial brazier forecourt (`y=10`).
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c59_grand_frontier_fortress_hq",
        "name": "변경 총사령부 대요새 본청",
        "enName": "Grand Frontier Fortress Headquarters",
        "description": "전방으로 돌출한 좌우 화강암 컬버린 중포 보루탑 사이로, 왕실 문장 청석 지붕과 스테인드글라스·횃불 광장을 갖춘 15x11 변경군 총사령부 대요새 본청.",
        "cat": "castle",
        "interior": ["great_hall", "guard_room", "barracks"],
        "tags": [
            *COMMON_CASTLE_TAGS,
            "총사령부", "대요새", "변경사령부", "원수부", "사령본부", "플래그십성채",
            "fortress-hq", "frontier-headquarters", "grand-fortress", "marshal-citadel", "command-hq",
        ],
        "width": 15,
        "height": 11,
        "stamps": [
            # --- Paved Ceremonial Marshal Forecourt (`x=4..10, y=10`) ---
            *[
                {"part": "tc2_courtyard_floor_mA" if cx % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": 10}
                for cx in range(4, 11)
            ],

            # --- Central Recessed 7w Royal-Slate Marshal's Keep (`x=4..10`, `y=0..9`, -1 tile north!) ---
            *_hip_roof_span("sl_roof_hip", 4, 0, 7),
            {"part": "c33_crest_crown_2x1", "x": 6, "y": 2},
            _ashlar_wall(4, 3, 7, l_out=False, r_out=False),
            {"part": "c59_banner_joust_1x2", "x": 5, "y": 3},
            {"part": "common_win_oculus_1w", "x": 7, "y": 3},
            {"part": "c59_banner_joust_1x2", "x": 9, "y": 3},
            _ashlar_wall(4, 5, 7, l_out=False, r_out=False),
            {"part": "sl_win_lancet_stained", "x": 5, "y": 5},
            {"part": "sl_win_lancet_stained", "x": 8, "y": 5},
            {"macro": "band_span", "x": 4, "y": 7, "w": 7, "left": "sl_band_cornice_m", "mids": ["sl_band_cornice_m"], "right": "sl_band_cornice_m"},
            _ashlar_plinth(4, 8, 7, l_out=False, r_out=False),
            {"part": "c07_sign_guild_crest_1x1", "x": 5, "y": 8},
            {"part": "cavity_double_2x2", "x": 6, "y": 8},
            {"part": "addon_lantern_lit", "x": 8, "y": 8},
            {"part": "c09_sign_guard_crest_1x1", "x": 9, "y": 8},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 4},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 6},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 8},
            {"part": "c12_ao_seam_left_1x3", "x": 10, "y": 4},
            {"part": "c12_ao_seam_left_1x3", "x": 10, "y": 6},
            # Flanking forecourt braziers keeping `x=6..7` entrance lane 100% open!
            {"part": "c09_addon_brazier_2x1", "x": 4, "y": 10},
            {"part": "c09_addon_brazier_2x1", "x": 9, "y": 10},

            # --- West Projecting 4w Granite Culverin Bastion Tower (`x=0..3`, `y=0..10`, +1 tile south!) ---
            *_crenellated_flat_deck(0, 1, 4, 2, "granite", FORT_SLABS),
            {"part": "c21_roof_flagpole_1x2", "x": 1, "y": 0},
            {"part": "c21_roof_watch_brazier_1x1", "x": 2, "y": 2},
            _fwall("granite", 0, 4, 4),
            *_machicolation_row(0, 4, 4),
            _fwall("granite", 0, 6, 4),
            {"part": "c34_win_culverin_embrasure_2x2", "x": 1, "y": 6},
            {"macro": "band_span", "x": 0, "y": 8, "w": 4, "left": "tg_band_stone_l", "mids": ["tg_band_stone_m"], "right": "tg_band_stone_r"},
            _fplinth("granite", 0, 9, 4),
            {"part": "tw_win_arrow_slit_1w", "x": 2, "y": 9},
            {"part": "c59_addon_pavise_barricade_2x1", "x": 0, "y": 10},

            # --- East Projecting 4w Granite Culverin & Sentry Bastion Tower (`x=11..14`, `y=0..10`, +1 tile south!) ---
            *_crenellated_flat_deck(11, 1, 4, 2, "granite", FORT_SLABS),
            {"part": "c59_roof_sentry_bartizan_2x2", "x": 12, "y": 1},
            {"part": "c21_roof_flagpole_1x2", "x": 11, "y": 0},
            _fwall("granite", 11, 4, 4),
            *_machicolation_row(11, 4, 4),
            _fwall("granite", 11, 6, 4),
            {"part": "c34_win_culverin_embrasure_2x2", "x": 12, "y": 6},
            {"macro": "band_span", "x": 11, "y": 8, "w": 4, "left": "tg_band_stone_l", "mids": ["tg_band_stone_m"], "right": "tg_band_stone_r"},
            _fplinth("granite", 11, 9, 4),
            {"part": "tw_win_arrow_slit_1w", "x": 12, "y": 9},
            {"part": "c34_addon_halberd_shield_rack_2x1", "x": 13, "y": 10},
        ],
        "doorEvents": [_door_double(6, 8)],
    })

    return buildings


def main() -> None:
    saved_parts = author_c59_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])
    buildings = build_20_buildings()
    assert len(buildings) == 20, f"Expected 20 buildings, got {len(buildings)}"
    pack_doc = emit_pack_outputs(
        PACK_SLUG,
        PACK_TITLE,
        OUT_DIR,
        buildings,
        lib,
        featured_gif_index=5,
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
