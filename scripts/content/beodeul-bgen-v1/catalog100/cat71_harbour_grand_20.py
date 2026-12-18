#!/usr/bin/env python3
"""Category 71 (`cat71_harbour_grand_20` — 대항만 거래소·해군성·쌍크레인 보세창고·해안포대·낙도등대 20종) Builder.

Built strictly to the `building-gen-v2` 2-Layer Modular Architecture, Spatial Depth Laws (SD1–SD5),
and Mandatory Anti-Prosecutor Zero-Defect Rules:
- Part A: Authors 6 brand-new crisp 16px signature grand-harbour & maritime parts (`c71_*`) strictly
  locked to the 91-color `beodeul-city.json` palette (`pv=0`, `av=0`, `#000000=0px`, binary alpha,
  and authentic Beodeul material-tinted dark outlines):
  1. `c71_crown_admiralty_crest_4x2`       — Gilded anchor-and-wheel Admiralty crest limestone pediment (`4x2` overlay)
  2. `c71_addon_twin_dock_crane_3x3`       — Heavy double-arm timber & iron quay hoist crane (`3x3` overlay)
  3. `c71_cupola_copper_fresnel_3x3`       — Grand verdigris-copper coastal lighthouse Fresnel lantern (`3x3` crown)
  4. `c71_sign_insurance_ledger_2x1`       — Maritime insurance & underwriters ledger guild fascia sign (`2x1` overlay)
  5. `c71_wall_breakwater_bollard_arch_2x2`— Sea-wall stone breakwater culvert arch & hawser bollard (`2x2` opaque)
  6. `c71_wall_figurehead_workshop_bay_4x2`— Open ship-figurehead polychrome carving workshop bay (`4x2` opaque)

- Part B: Assembles EXACTLY 20 genuinely diverse Grand Port Exchanges, Admiralty HQs, Twin-Crane
  Cargo Depots, Coastal Forts & Island Lighthouses (`cat: "harbour"` or `"castle"`), enforcing:
  1. ZERO foreign un-outlined gradient towers (100% crisp Beodeul-outlined stone/brick/marble masonry)
  2. ZERO column-overlap stranding battlement crowns (strictly disjoint mass columns + clean stepbacks)
  3. ZERO overhanging roofs into empty air (every roof width matches its grounded wall span)
  4. EVERY flat roof displays >=24px (`deck_rows >= 2`) shaded 3/4 roof deck behind front parapet
  5. `pv=0, av=0, #000000=0px, overlap=0, pixelDiff=0`
  6. 20 genuinely distinct grand maritime silhouettes!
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

PACK_SLUG = "cat71_harbour_grand_20"
PACK_TITLE = "버들항 대항만 거래소·해군성·보세창고·해안포대·낙도등대 20종"
OUT_DIR = BGEN_ROOT / "catalog100" / PACK_SLUG
PARTS_DIR = OUT_DIR / "parts"

ALLOWED_INTERIORS = {
    "warehouse",
    "great_hall",
    "guard_room",
    "barracks",
    "lighthouse",
    "tavern",
    "inn",
    "shop",
    "smithy",
    "workshop",
    "study",
    "waiting_room",
}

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

# Coastal Limestone / Sunlit Whitewash / Carved Marble ramp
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

# Nautical Indigo / Royal Navy / Sea-Teal / Fresnel Sky-Reflection ramp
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

# Admiralty Crimson / Wax Seal / Beacon Amber-Flame ramp
R_DK = pal_color("#502120")
R_DEEP = pal_color("#6b2c2b")
R_MID = pal_color("#863736")
R_SEAL = pal_color("#8a3837")
R_BRT = pal_color("#923b3a")
R_VIV = pal_color("#a40100")
R_CORAL = pal_color("#b85530")
R_FLAME = pal_color("#c87937")
R_AMBER = pal_color("#c97a33")

# Seasoned Dock Oak / Crane Timber / Hemp Hawser / Admiralty Gold & Brass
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

# Verdigris Copper & Intertidal Sea-Moss ramp
F0 = pal_color("#3f723e")
F1 = pal_color("#618c3b")
F2 = pal_color("#729c44")
F3 = pal_color("#84ab52")
F_HI = pal_color("#8bb14e")

CAT71_COMMON_TAGS = [
    "버들항",
    "대항만",
    "항구",
    "해안",
    "부두",
    "해양",
    "무역항",
    "단차",
    "beodeul",
    "harbour",
    "port",
    "maritime",
    "coastal",
    "waterfront",
    "quay",
    "grand-port",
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

    def to_image(self) -> Image.Image:
        return Image.fromarray(self.arr, mode="RGBA")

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
# PART A — AUTHOR 6 NEW SIGNATURE GRAND HARBOUR PARTS (`c71_*`)
# =============================================================================


def _build_crown_admiralty_crest_4x2() -> Image.Image:
    """`4x2` (`64x32`) Carved coastal limestone pediment with gilded anchor-and-wheel Admiralty crest."""
    cv = GridCanvas(4, 2)

    cx = 31.5
    # 1. Classical Triangular Limestone Pediment (`x=1..62, y=5..26`) with crisp dark Beodeul outline!
    for y in range(5, 27):
        t = (y - 5) / 21.0
        half_w = 2.0 + t * 28.5
        xl, xr = int(round(cx - half_w)), int(round(cx + half_w))
        for x in range(xl, xr + 1):
            dist_edge = min(x - xl, xr - x)
            if dist_edge == 0 or y == 5:
                c = I1 if x >= cx else LM_DK  # crisp dark Beodeul stone border
            elif dist_edge == 1:
                c = WHT if x < cx else LM_PALE
            elif dist_edge == 2:
                c = LM_PALE if x < cx else LM_MID
            elif dist_edge == 3:
                c = I2  # recessed tympanum shadow groove
            else:
                # Royal Navy enamel shield oval in center (`cx=31.5, cy=18.2`), carved sea-scrolls on wings
                d_shield = math.hypot((x - cx) * 0.82, (y - 18.2) * 1.05)
                if 8.2 < d_shield <= 9.4:
                    c = G_PALE if (x < cx and y < 18) else (G_GOLD if x < cx + 3 else W6)
                elif d_shield <= 8.2:
                    c = B1 if (x + y) % 3 == 0 else (B3 if x < cx else B2)
                else:
                    scroll = ((x + y * 2) % 6 == 0) and y >= 19
                    c = WHT if scroll else (LM_SUN if x < cx else LM_SHD)
            cv.px(x, y, c)

    # 2. Architectural Dentil Cornice & Cast Shadow Base (`x=1..62, y=26..30`; `y=31` kept transparent!)
    cv.hline(1, 62, 26, I1)
    cv.hline(2, 61, 27, WHT)
    for x in range(2, 62):
        dentil = (x % 3 != 0)
        cv.px(x, 28, LM_PALE if dentil else I2)
        cv.px(x, 29, LM_MID if dentil else I1)
    cv.hline(2, 61, 30, I0)

    # 3. Imperial Naval Crown Acroterion at Apex (`x=28..35, y=0..5`) + Corner Brass Finials
    cv.rect(28, 2, 35, 4, W2)
    cv.hline(29, 34, 3, G_GOLD)
    cv.hline(29, 34, 4, W7)
    for spx in (29, 31, 32, 34):
        cv.px(spx, 1, G_PALE if spx <= 31 else G_GOLD)
    cv.px(31, 0, WHT)
    cv.px(32, 0, R_VIV)  # crimson crown jewel
    # Corner scroll finials (`x=2..5` & `x=58..61, y=23..25`)
    cv.rect(2, 23, 5, 25, I1)
    cv.rect(3, 24, 4, 25, G_GOLD)
    cv.px(3, 23, G_PALE)
    cv.rect(58, 23, 61, 25, I1)
    cv.rect(59, 24, 60, 25, W7)

    # 4. Gilded Fouled Anchor + 8-Spoke Helm Wheel Emblem inside Royal Navy Medallion (`x=24..39, y=11..25`)
    # Ship's wheel ring (`r ~ 4.5..5.6` around `(31.5, 18.5)`)
    for y in range(12, 25):
        for x in range(25, 39):
            d = math.hypot(x - cx, y - 18.5)
            if 4.4 <= d <= 5.5:
                cv.px(x, y, W_HI if x < cx else W6)
    # Diagonal wheel spokes
    for s in (-4, -3, 3, 4):
        cv.px(31 + s, 18 + s, W_HI)
        cv.px(32 - s, 18 + s, W_HI)
    # Bold Gilded Admiralty Anchor foreground (`x=27..36, y=11..24`)
    cv.hline(30, 33, 11, G_PALE)  # shackle ring
    cv.hline(28, 35, 13, G_PALE)  # anchor stock crossbar
    cv.hline(28, 35, 14, W7)
    cv.vline(31, 11, 23, WHT)     # sunlit golden shank
    cv.vline(32, 11, 23, G_GOLD)
    # Sweeping golden anchor flukes (`y=21..24`)
    for dx in range(-4, 5):
        fy = 23 - abs(dx) // 2
        cv.px(31 + dx, fy, G_PALE if dx <= 0 else G_GOLD)
        cv.px(31 + dx, fy + 1, W6)
    cv.px(27, 20, WHT)
    cv.px(36, 20, G_GOLD)

    # Flanking carved golden naval cannon/trident scrolls (`x=14..21` and `x=42..49, y=21..24`)
    cv.hline(14, 21, 22, G_PALE)
    cv.hline(15, 20, 23, W6)
    cv.px(14, 21, G_GOLD)
    cv.hline(42, 49, 22, G_GOLD)
    cv.hline(43, 48, 23, W5)
    cv.px(49, 21, W_HI)

    return cv.to_overlay_image()


def _build_addon_twin_dock_crane_3x3() -> Image.Image:
    """`3x3` (`48x48`) Heavy double-arm seasoned-oak & forged-iron quay cargo crane."""
    cv = GridCanvas(3, 3)

    # 1. Crisp Beodeul-outlined Stone & Cast-Iron Turntable Pedestal (`x=14..33, y=37..45`)
    cv.hline(13, 34, 45, SHD0)
    cv.hline(15, 33, 46, I0)
    cv.rect(14, 38, 33, 44, I1)  # dark Beodeul iron/granite outline
    cv.rect(15, 39, 32, 43, I6)
    cv.hline(15, 31, 39, WHT)
    cv.hline(15, 32, 43, I3)
    # Iron slewing gear ring (`x=16..31, y=36..38`)
    cv.rect(16, 36, 31, 38, I0)
    for gx in range(17, 31, 2):
        cv.px(gx, 37, G_GOLD if gx < 25 else W6)

    # 2. Central Iron-Strapped Kingpost Mast (`x=21..26, y=3..37`) with dark outline!
    cv.rect(21, 3, 26, 37, W1)
    cv.vline(22, 4, 36, G_PALE)
    cv.vline(23, 4, 36, W_HI)
    cv.vline(24, 4, 36, W6)
    cv.vline(25, 4, 36, W3)
    # Forged iron mast-collar bands (`y=9, 17, 25, 32`) + brass finial cap (`y=1..3`)
    for by in (9, 17, 25, 32):
        cv.hline(21, 26, by, I1)
        cv.hline(22, 25, by + 1, I7)
    cv.rect(22, 1, 25, 3, I1)
    cv.rect(23, 1, 24, 2, G_GOLD)
    cv.px(23, 1, WHT)

    # 3. Spoked Cast-Iron & Brass Windlass Hoist Drum Housing (`x=17..30, y=27..34`)
    cv.rect(17, 27, 30, 34, I0)
    cv.rect(18, 28, 29, 33, I3)
    # Left spoked iron gear wheel (`x=16..20, y=28..33`) + Right brass brake wheel (`x=27..31, y=28..33`)
    cv.rect(16, 28, 20, 33, I1)
    cv.px(17, 29, I8)
    cv.px(18, 30, G_GOLD)
    cv.px(17, 32, I6)
    cv.rect(27, 28, 31, 33, W2)
    cv.rect(28, 29, 30, 32, G_GOLD)
    cv.px(28, 29, WHT)

    # 4. LEFT Diagonal Heavy Timber Jib Boom (`(21, 22)` up-left to `(4, 8)`) + Upper Tie-Rod (`(21, 5)` to `(5, 8)`)
    for s in range(18):
        bx = 21 - s
        by = 22 - (s * 14) // 17
        cv.px(bx, by - 1, W1)
        cv.px(bx, by, G_PALE if s % 4 != 0 else I8)
        cv.px(bx, by + 1, W7)
        cv.px(bx, by + 2, W1)
    # Left solid diagonal knee-brace (`(21, 26)` up-left to `(13, 15)`)
    for s in range(9):
        sx = 21 - s
        sy = 26 - (s * 11) // 8
        cv.px(sx - 1, sy, W1)
        cv.px(sx, sy, W_HI)
        cv.px(sx + 1, sy, W5)
        cv.px(sx + 2, sy, W1)
    # Left iron tie-chain from masthead `(21, 5)` to jib head `(5, 8)`
    for s in range(16):
        tx = 21 - s
        ty = 5 + (s * 3) // 15
        cv.px(tx, ty, I7 if s % 2 == 0 else I2)
    # Left jib pulley sheave (`x=3..6, y=7..10`), taut vertical hoist chain (`x=5, y=11..25`), & slung wooden crate (`x=2..10, y=25..34`)!
    cv.rect(3, 7, 6, 10, I0)
    cv.rect(4, 8, 5, 9, G_GOLD)
    for cy in range(11, 25):
        cv.px(5, cy, I8 if cy % 2 == 0 else I2)
        cv.px(6, cy, I0)
    # Rope sling (`y=23..25`) + Iron-bound Export Cargo Crate suspended mid-hoist (`x=2..10, y=26..34`)!
    cv.px(4, 24, G_PALE)
    cv.px(7, 24, W_HI)
    cv.px(3, 25, G_PALE)
    cv.px(8, 25, W6)
    cv.rect(2, 26, 10, 34, W1)
    cv.rect(3, 27, 9, 33, W7)
    cv.hline(3, 9, 27, G_PALE)
    for d in range(6):
        cv.px(3 + d, 27 + d, W_HI)  # diagonal crate brace
        cv.px(9 - d, 27 + d, W4)
    cv.rect(2, 26, 3, 27, I6)
    cv.rect(9, 26, 10, 27, I3)

    # 5. RIGHT Diagonal Heavy Timber Jib Boom (`(26, 22)` up-right to `(43, 8)`) + Tie-Rod (`(26, 5)` to `(42, 8)`)
    for s in range(18):
        bx = 26 + s
        by = 22 - (s * 14) // 17
        cv.px(bx, by - 1, W1)
        cv.px(bx, by, W_HI if s % 4 != 0 else I7)
        cv.px(bx, by + 1, W5)
        cv.px(bx, by + 2, W1)
    # Right solid diagonal knee-brace (`(26, 26)` up-right to `(34, 15)`)
    for s in range(9):
        sx = 26 + s
        sy = 26 - (s * 11) // 8
        cv.px(sx - 2, sy, W1)
        cv.px(sx - 1, sy, W6)
        cv.px(sx, sy, W_HI)
        cv.px(sx + 1, sy, W1)
    # Right iron tie-chain from masthead `(26, 5)` to jib head `(42, 8)`
    for s in range(16):
        tx = 26 + s
        ty = 5 + (s * 3) // 15
        cv.px(tx, ty, I7 if s % 2 == 0 else I2)
    # Right jib pulley sheave (`x=41..44, y=7..10`), double chain (`x=42, y=11..23`), & Heavy Twin Forged-Iron Cargo Hooks (`x=39..45, y=24..30`)!
    cv.rect(41, 7, 44, 10, I0)
    cv.rect(42, 8, 43, 9, G_GOLD)
    for cy in range(11, 24):
        cv.px(42, cy, I7 if cy % 2 == 0 else I2)
        cv.px(43, cy, I0)
    # Pulley tackle block (`x=41..44, y=24..26`) + Twin curved forged hooks (`x=39..45, y=27..30`)
    cv.rect(41, 24, 44, 26, W1)
    cv.rect(42, 24, 43, 25, G_GOLD)
    cv.hline(39, 45, 27, I1)
    cv.px(39, 28, I8)
    cv.px(39, 29, I7)
    cv.px(40, 30, I1)
    cv.px(45, 28, I6)
    cv.px(45, 29, I2)
    cv.px(44, 30, I0)

    return cv.to_overlay_image()


def _build_cupola_copper_fresnel_3x3() -> Image.Image:
    """`3x3` (`48x48`) Grand verdigris-copper coastal lighthouse lantern with blazing 1st-order Fresnel lens."""
    cv = GridCanvas(3, 3)

    # 1. Moulded Coastal Granite & Brass Storm Gallery Base (`x=5..42, y=33..45`) with crisp dark Beodeul outline!
    cv.hline(6, 42, 45, SHD0)
    cv.hline(7, 41, 46, I0)
    cv.rect(5, 36, 42, 44, I1)
    cv.rect(6, 37, 41, 43, I7)
    cv.hline(6, 40, 37, WHT)
    cv.hline(6, 40, 38, LM_PALE)
    # Corbel dentils under gallery (`y=41..42`)
    for dx in range(7, 41, 3):
        cv.rect(dx, 41, dx + 1, 42, I3)
    cv.hline(6, 41, 43, I2)

    # Wrought-iron storm walkway railing around lantern drum (`x=4..43, y=31..36`)
    cv.hline(4, 43, 31, I0)
    cv.hline(5, 42, 32, G_PALE)  # polished brass handrail!
    for rx in range(5, 43, 3):
        cv.vline(rx, 32, 36, I1)
    cv.hline(4, 43, 36, I0)

    # 2. Grand Octagonal Multi-Pane Glazed Lantern Drum (`x=9..38, y=15..35`) — Blazing 1st-Order Fresnel Lens!
    cv.rect(9, 15, 38, 35, I0)  # heavy dark cast-iron astragal cage
    # Service brass parapet at base of lantern drum (`x=10..37, y=32..34`)
    cv.rect(10, 32, 37, 34, W6)
    cv.hline(10, 35, 32, G_GOLD)
    for y in range(16, 32):
        for x in range(10, 38):
            # Diagonal & vertical storm-glazing astragal bars (`x=15, 23, 24, 32`)
            is_vbar = x in (15, 32) or (x in (23, 24) and y in (16, 17, 30, 31))
            if is_vbar:
                c = I1 if x >= 24 else I2
            else:
                # Concentric dioptric bullseye Fresnel crystal prism rings centered at `(23.5, 23.5)`!
                d = math.hypot((x - 23.5) * 0.85, (y - 23.5) * 1.0)
                if d <= 3.2:
                    c = WHT
                elif d <= 5.6:
                    c = G_PALE if int(round(d)) % 2 == 0 else WHT
                elif d <= 8.2:
                    c = G_GOLD if (x + y) % 2 == 0 else G_PALE
                elif d <= 10.6:
                    c = R_AMBER if y >= 24 else G_GOLD
                else:
                    # Deep twilight ocean-sky reflection in outer curved glass panes
                    c = TEAL_HI if (x < 18 and y < 24) else (B4 if x < 24 else B2)
            cv.px(x, y, c)

    # 3. Ribbed Verdigris-Copper Dome Cap (`x=7..40, y=5..15`) with crisp dark Beodeul outline!
    cx = 23.5
    for y in range(5, 16):
        t = (y - 5) / 10.0
        half_w = 3.0 + (t ** 0.82) * 13.5
        xl, xr = int(round(cx - half_w)), int(round(cx + half_w))
        for x in range(xl, xr + 1):
            rel = (x - cx) / max(1.0, half_w)
            if x in (xl, xr) or y == 5:
                c = I0 if x >= cx else TEAL_DK  # crisp dark Beodeul outline!
            elif y == 15:
                # Moulded brass eave cornice ring with ventilator balls
                c = WHT if (x % 4 == 0 and x < 28) else (G_PALE if x < 24 else (G_GOLD if x < 33 else W6))
            elif abs(rel + 0.42) < 0.07 or abs(rel) < 0.06 or abs(rel - 0.42) < 0.07:
                # Standing-seam bronze dome ribs
                c = G_PALE if rel < -0.1 else (W_HI if rel < 0.2 else W4)
            elif rel < -0.35:
                c = F_HI if (x + y) % 2 == 0 else F3
            elif rel < 0.15:
                c = F2
            elif rel < 0.55:
                c = F1
            else:
                c = F0
            cv.px(x, y, c)

    # 4. Brass Ventilator Sphere, Lightning Spire & Nautical Wind-Vane (`x=20..29, y=0..5`)
    cv.rect(21, 3, 26, 4, W1)
    cv.rect(22, 3, 25, 4, G_GOLD)
    cv.px(22, 3, WHT)
    cv.vline(23, 0, 2, WHT)
    cv.vline(24, 0, 2, I1)
    # Red/gold wind-vane arrow pointing right (`x=25..29, y=1..2`)
    cv.hline(25, 28, 1, G_GOLD)
    cv.px(29, 1, R_VIV)
    cv.px(28, 2, R_CORAL)

    return cv.to_image()


def _build_sign_insurance_ledger_2x1() -> Image.Image:
    """`2x1` (`32x16`) Ornate wrought-iron & brass Maritime Insurance & Underwriters ledger fascia plaque."""
    cv = GridCanvas(2, 1)

    # 1. Forged-Iron Wall Brackets (`y=1..2`) & Drop Shadow (`y=14`)
    cv.rect(4, 1, 6, 3, I1)
    cv.px(5, 1, I7)
    cv.rect(25, 1, 27, 3, I1)
    cv.px(26, 1, I7)
    cv.hline(3, 29, 14, SHD0)

    # 2. Gilded-Brass & Royal-Navy Enamel Fascia Plaque (`x=2..29, y=3..13`) with crisp dark iron border!
    cv.rect(2, 3, 29, 13, I0)
    cv.hline(3, 28, 4, G_PALE)
    cv.hline(3, 28, 12, W7)
    cv.vline(3, 4, 12, G_GOLD)
    cv.vline(28, 4, 12, W6)
    cv.rect(4, 5, 27, 11, B2)
    # Center brass divider moulding (`x=16`)
    cv.vline(16, 4, 12, G_GOLD)

    # 3. Left Panel (`x=5..14, y=5..11`): Open Parchment Shipping Register Ledger + Red Wax Seal!
    cv.rect(5, 5, 14, 10, W2)        # leather book cover border
    cv.rect(6, 6, 9, 9, WHT)         # left sunlit parchment page
    cv.rect(10, 6, 13, 9, LM_PALE)   # right parchment page
    cv.vline(9, 6, 9, LM_MID)        # center spine crease
    # Ruled ink lines & crimson wax underwriter seal (`x=12..13, y=9..10`)
    cv.hline(7, 8, 7, B3)
    cv.hline(7, 8, 9, B3)
    cv.hline(11, 12, 7, B3)
    cv.rect(12, 9, 13, 10, R_VIV)
    cv.px(12, 9, R_FLAME)

    # 4. Right Panel (`x=18..26, y=5..11`): Balanced Brass Underwriter Scales + Golden Anchor!
    cv.vline(22, 5, 11, G_PALE)      # central scale pillar / anchor shank
    cv.hline(19, 25, 6, G_GOLD)      # balance beam
    # Left & Right suspended brass scale pans (`x=18..20, y=8..9` and `x=24..26, y=8..9`)
    cv.px(19, 7, LM_PALE)
    cv.hline(18, 20, 9, G_PALE)
    cv.px(19, 10, W7)
    cv.px(25, 7, LM_MID)
    cv.hline(24, 26, 9, G_GOLD)
    cv.px(25, 10, W6)
    # Anchor flukes at base (`x=20..24, y=10..11`)
    cv.hline(20, 24, 11, G_GOLD)
    cv.px(22, 5, WHT)

    return cv.to_overlay_image()


def _build_wall_breakwater_bollard_arch_2x2() -> Image.Image:
    """`2x2` (`32x32`) Opaque dressed granite sea-wall culvert arch with iron sea-grate & hawser bollard."""
    cv = GridCanvas(2, 2)

    # 1. Heavy Rusticated Coastal Granite Breakwater Courses (`x=0..31, y=0..31`)
    for y in range(32):
        course = y // 6
        hjoint = (y % 6 == 0)
        stagger = 5 if (course % 2 == 1) else 0
        for x in range(32):
            vjoint = ((x + stagger) % 10 == 0) and not hjoint
            if y >= 27:
                # Wet intertidal sea-moss & basalt plinth (`y=27..31`)
                if y == 31:
                    c = I0
                elif y == 27 and (x % 3 == 0):
                    c = F0
                elif vjoint or y == 27:
                    c = I1
                else:
                    c = I2 if (x + y) % 2 == 0 else TEAL_DK
            elif hjoint or vjoint:
                c = I2 if y > 16 else I3
            elif (y % 6) == 1:
                c = WHT if (x + course) % 4 == 0 else I8
            else:
                tex = (x * 3 + y * 5) % 5
                c = I7 if tex in (0, 1) else (I6 if tex in (2, 3) else LM_SHD)
            cv.px(x, y, c)

    cv.hline(0, 31, 0, I2)

    # 2. Recessed Rusticated Breakwater Flood-Arch (`x=4..27, y=5..28`) with Iron Boom Grate!
    cx_arch = 15.5
    for y in range(5, 29):
        for x in range(4, 28):
            if y < 15:
                d = math.hypot((x - cx_arch) * 0.92, (y - 15.0) * 1.05)
                in_arch = d <= 10.6
                is_voussoir = 8.2 <= d <= 10.6
                is_outer = 9.7 <= d <= 10.6
            else:
                in_arch = 4 <= x <= 27
                is_voussoir = x in (4, 5, 6, 25, 26, 27)
                is_outer = x in (4, 27)
            if not in_arch:
                continue
            if is_outer:
                c = I1
            elif is_voussoir:
                # Alternating sunlit/mid granite keystone & voussoir blocks!
                keystone = (14 <= x <= 17 and y <= 8)
                if keystone:
                    c = WHT if x <= 15 else I8
                else:
                    c = WHT if (x < 14 and y % 4 != 0) else (I7 if x < 20 else I4)
            else:
                # Deep sea-channel interior + forged iron portcullis bars (`x=9, 13, 18, 22`; `y=13, 19`)!
                is_bar = (x in (9, 13, 18, 22)) or (y in (13, 19))
                if is_bar and y <= 24:
                    c = I7 if (x in (9, 13) and y < 19) else I1
                elif y >= 24:
                    c = TEAL_HI if (y == 25 and (x + y) % 3 == 0) else (B3 if y == 24 else B1)
                else:
                    c = B0 if y < 18 else B2
            cv.px(x, y, c)

    # 3. Foreground Heavy Cast-Iron Breakwater Capstan Bollard & Golden Hemp Hawser (`x=10..21, y=19..30`)!
    cv.rect(10, 27, 21, 30, I0)
    cv.hline(11, 20, 28, I5)
    # Cylindrical iron bollard post (`x=12..19, y=20..27`) + T-horns (`x=10..21, y=21..22`)
    cv.rect(12, 20, 19, 27, I1)
    cv.rect(13, 20, 15, 27, I7)
    cv.vline(13, 20, 26, WHT)
    cv.rect(10, 21, 21, 22, I1)
    cv.px(11, 21, I8)
    cv.px(20, 21, I5)
    # Triple wrap of golden hemp ship-hawser around bollard waist (`x=11..20, y=23..26`) + mooring ring
    cv.hline(11, 20, 23, G_PALE)
    cv.hline(11, 20, 24, G_GOLD)
    cv.hline(11, 20, 25, W7)
    cv.hline(12, 19, 26, W2)
    # Iron mooring rings on flanking piers (`x=2, y=19..21` and `x=29, y=19..21`)
    cv.rect(2, 19, 3, 21, G_GOLD)
    cv.rect(28, 19, 29, 21, W7)

    return cv.to_opaque_image()


def _build_wall_figurehead_workshop_bay_4x2() -> Image.Image:
    """`4x2` (`64x32`) Opaque open shipwright carving bay with gilded winged-figurehead on oak trestles."""
    cv = GridCanvas(4, 2)

    # 1. Dressed Harbourstone Side Piers (`x=0..4, 59..63`), Oak Bressummer Beam (`y=0..3`), & Floor (`y=25..31`)
    for y in range(32):
        for x in range(64):
            if x < 5 or x >= 59:
                joint = (y % 6 == 0)
                if joint or x in (4, 63):
                    c = I1
                elif x in (0, 59):
                    c = LM_PALE if y % 6 in (1, 2) else I7
                else:
                    c = I6 if (x + y) % 2 == 0 else LM_MORTAR
            elif y < 4:
                c = G_PALE if y == 0 else (W_HI if y == 1 else (W5 if y == 2 else W1))
            elif y >= 25:
                if y == 25 or y == 31:
                    c = I1
                else:
                    plank = ((x + (y % 2) * 5) % 9 == 0)
                    c = W3 if plank else (W5 if (x + y) % 3 == 0 else W4)
            else:
                # Warm timber carving-studio interior back wall (`y=4..24`) with tool-rack wainscot
                plank_h = (y % 4 == 0)
                if y <= 6:
                    c = W1 if plank_h else W2
                else:
                    c = W2 if plank_h else (W3 if (x // 8 + y // 4) % 2 == 0 else W4)
            cv.px(x, y, c)

    # Diagonal oak knee-braces (`left x=5..10, y=4..9`, `right x=53..58, y=4..9`)
    for d in range(6):
        cv.hline(5, 10 - d, 4 + d, W6)
        cv.px(10 - d, 4 + d, W_HI)
        cv.hline(53 + d, 58, 4 + d, W5)
        cv.px(53 + d, 4 + d, W7)

    # Hanging brass workshop lantern (`x=30..33, y=4..8`) & wall chisel rack (`x=46..54, y=8..13`)
    cv.vline(31, 4, 5, I6)
    cv.rect(30, 6, 33, 8, G_GOLD)
    cv.px(31, 6, WHT)
    cv.hline(46, 54, 8, W_HI)
    for tx in (47, 49, 51, 53):
        cv.vline(tx, 9, 12, I8 if tx < 51 else I6)
        cv.px(tx, 8, G_GOLD)

    # 2. Heavy Seasoned-Oak Carving Trestle Bench (`x=11..44, y=21..28`)
    cv.rect(11, 21, 44, 22, W1)
    cv.hline(12, 43, 21, W_HI)
    for tx in (14, 38):
        cv.vline(tx, 23, 28, W1)
        cv.vline(tx + 1, 23, 28, W7)
        cv.vline(tx + 2, 23, 28, W3)
        cv.vline(tx + 3, 23, 28, W1)

    # 3. Gilded & Polychrome Winged Sea-Valkyrie Ship Figurehead on Trestle (`x=8..44, y=8..21`)!
    # Carved crimson-and-gold scrolled prow knee-stem (`x=26..44, y=16..20`)
    cv.rect(26, 16, 44, 20, W1)
    cv.rect(27, 17, 43, 19, R_BRT)
    cv.hline(27, 42, 17, G_GOLD)
    cv.rect(41, 15, 44, 18, W1)
    cv.rect(42, 16, 43, 17, G_PALE)  # spiral tail volute!

    # Swept-back 3-Tier Gilded Eagle Wing (`x=18..38, y=8..16`) with crisp dark feather separations!
    for row_i, wy in enumerate(range(9, 16)):
        wx0 = 18 + row_i
        wx1 = 38 - (row_i // 2)
        cv.hline(wx0 - 1, wx1 + 1, wy, W1)
        for wx in range(wx0, wx1 + 1):
            if wy in (11, 13) and (wx - wx0) % 4 == 0:
                cv.px(wx, wy, W5)  # crisp pinion feather groove
            elif wy <= 10:
                cv.px(wx, wy, WHT if (wx + wy) % 2 == 0 else G_PALE)
            else:
                cv.px(wx, wy, G_PALE if wx < wx0 + 5 else G_GOLD)
    cv.hline(20, 38, 8, W1)

    # Flowing Cobalt-and-Teal Sea Robe Torso (`x=13..27, y=15..20`) + Gilded Cuirass & Crowned Head!
    cv.rect(12, 14, 27, 20, W1)
    cv.rect(16, 15, 26, 19, B4)
    cv.hline(17, 25, 15, TEAL_HI)
    cv.hline(17, 26, 18, B5)
    cv.hline(18, 26, 19, B2)
    # Gilded bust, forward-reaching arm holding guiding star (`x=8..15, y=13..16`), & crowned head (`x=11..16, y=9..14`)
    cv.rect(12, 14, 16, 18, G_GOLD)
    cv.px(13, 15, WHT)
    cv.rect(8, 13, 13, 15, W1)
    cv.hline(9, 13, 14, G_PALE)
    cv.px(8, 12, WHT)
    cv.px(9, 12, G_GOLD)
    cv.rect(11, 9, 16, 14, W1)
    cv.rect(12, 11, 14, 13, LM_PALE)
    cv.px(15, 11, W6)  # flowing golden hair
    cv.px(15, 12, G_GOLD)
    cv.hline(11, 15, 10, G_GOLD)
    cv.px(12, 9, WHT)
    cv.px(14, 9, G_PALE)

    # 4. Polychrome Paint Pots & Wood Shavings on Right (`x=46..56, y=22..29`)
    # Cobalt & Crimson enamel paint buckets + golden wood curls
    cv.rect(47, 24, 50, 28, I1)
    cv.hline(48, 49, 24, TEAL_HI)
    cv.rect(48, 25, 49, 27, B5)
    cv.rect(52, 25, 55, 28, I1)
    cv.hline(53, 54, 25, R_FLAME)
    cv.rect(53, 26, 54, 27, R_VIV)
    for sx, sy in ((11, 27), (22, 27), (25, 28), (29, 27), (42, 28)):
        cv.px(sx, sy, G_PALE)
        cv.px(sx + 1, sy, W_HI)

    return cv.to_opaque_image()


def author_c71_parts() -> list[Path]:
    """Generate and strictly verify all 6 `c71_*` grand-harbour signature parts."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    authored = [
        ("c71_crown_admiralty_crest_4x2.png", _build_crown_admiralty_crest_4x2(), True),
        ("c71_addon_twin_dock_crane_3x3.png", _build_addon_twin_dock_crane_3x3(), True),
        ("c71_cupola_copper_fresnel_3x3.png", _build_cupola_copper_fresnel_3x3(), True),
        ("c71_sign_insurance_ledger_2x1.png", _build_sign_insurance_ledger_2x1(), True),
        ("c71_wall_breakwater_bollard_arch_2x2.png", _build_wall_breakwater_bollard_arch_2x2(), True),
        ("c71_wall_figurehead_workshop_bay_4x2.png", _build_wall_figurehead_workshop_bay_4x2(), True),
    ]
    saved: list[Path] = []
    for fname, im, chk_dark in authored:
        saved.append(save_verified_part(im, PARTS_DIR / fname, check_dark0=chk_dark))
    return saved


# =============================================================================
# PART B — SHARED 3/4 FLAT-ROOF, CRENELLATION & DOOR HELPERS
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
    """Stamp a stone-parapet flat-roof volume (`x0..x0+w-1`, `y_north..y_north+deck_rows`, `deck_rows >= 2`)."""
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


def _crenellated_flat_deck(
    x0: int,
    y_north: int,
    w: int,
    deck_rows: int,
    style: str,
    deck_variants: list[str],
    *,
    west_parapet: bool = True,
    east_parapet: bool = True,
) -> list[dict[str, Any]]:
    """Stamp a crenellated coastal-fort battlement deck (`deck_rows >= 2`, disjoint columns only!)."""
    assert w >= 4 and deck_rows >= 2, f"Crenellated deck must have w>=4 and deck_rows>=2 (got {w}, {deck_rows})"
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
    n_var = len(deck_variants)
    for cy in range(y_north + 1, y_south + 1):
        for cx in range(x0, x1 + 1):
            stamps.append({"part": deck_variants[(cx + cy) % 2 if n_var == 2 else (cx * 3 + cy) % n_var], "x": cx, "y": cy})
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


# =============================================================================
# PART C — ASSEMBLE EXACTLY 20 GRAND PORT & MARITIME BUILDINGS (`c71_*`)
# =============================================================================


def build_20_grand_harbour_buildings() -> list[dict[str, Any]]:
    timber_tiles = ["c12_roof_timber_flat_a", "c12_roof_timber_flat_b"]
    whitewash_tiles = ["c18_slab_whitewash_a", "c18_slab_whitewash_b"]
    slate_tiles = ["c11_slab_slate_a", "c11_slab_slate_b"]
    copper_tiles = ["c12_roof_copper_flat_a", "c12_roof_copper_flat_b"]
    flemish_brick_tiles = ["c23_slab_flemish_brick_a", "c23_slab_flemish_brick_b"]
    marble_tiles = ["c19_slab_marble_coffer_1x1", "c20_slab_marble_a", "c20_slab_marble_b"]
    seawall_granite_tiles = ["c35_slab_seawall_granite_a", "c21_slab_fort_stone_a", "c21_slab_fort_stone_b"]
    basalt_tiles = ["c21_slab_basalt_flat_a", "c21_slab_basalt_flat_b"]
    foundry_tiles = ["c16_slab_foundry_iron_a", "c11_slab_slate_b"]
    turf_tiles = ["c22_slab_turf_green_a", "c22_slab_turf_green_b"]

    buildings: list[dict[str, Any]] = []

    # =========================================================================
    # 01. `c71_grand_maritime_exchange` — 대해상 상품·선하 거래소 본관
    #     Grand Maritime Commodity Exchange (`16x10`, xlarge, 1 door)
    #     - `050` Neoclassical U-Courtyard Marble & Copper Bourse:
    #       Disjoint Left Wing (`x=0..3, y=2..9`), Recessed Center Hall (`x=4..11, y=0..8`),
    #       Disjoint Right Wing (`x=12..15, y=2..9`) + Paved Forecourt (`y=9`)!
    # =========================================================================
    buildings.append({
        "id": "c71_grand_maritime_exchange",
        "name": "대해상 상품·선하 거래소 본관",
        "enName": "Grand Maritime Commodity Exchange",
        "description": "황금 닻·조타륜 문장 페디먼트와 청동 천창 지붕이 빛나는 대리석 중앙 거래소 본관 양옆으로 대칭 동판 지붕 익랑이 포석 중정을 감싸 안은 대해상 상품·선하증권 거래소.",
        "cat": "harbour",
        "interior": ["great_hall", "waiting_room", "shop"],
        "tags": [
            *CAT71_COMMON_TAGS,
            "해상거래소", "상품거래소", "무역거래소", "선하증권", "대리석중정", "상공회의소", "대강당", "대합실", "상점",
            "commodity-exchange", "maritime-bourse", "trade-exchange", "royal-exchange", "great-hall", "waiting-room", "shop",
        ],
        "width": 16,
        "height": 10,
        "stamps": [
            # --- Central Recessed 8w Marble Bourse Hall (`x=4..11, y=0..8`, baseline `y=8` = -1 tile N!) ---
            *_marble_parapet_deck(4, 1, 8, 2, marble_tiles, west_parapet=False, east_parapet=False),
            {"part": "c50_finial_slate_parapet_urn_1x2", "x": 4, "y": 0},
            {"part": "c33_roof_banquet_lantern_4x2", "x": 6, "y": 0},
            {"part": "c50_finial_slate_parapet_urn_1x2", "x": 11, "y": 0},
            {
                "macro": "wall_span",
                "x": 4, "y": 4, "w": 8,
                "left": "rm_wall_marble2f_mA",
                "mids": ["rm_wall_marble2f_mB", "rm_wall_marble2f_mA"],
                "right": "rm_wall_marble2f_mB",
            },
            {"part": "rm_win_juliette_lit_2w", "x": 4, "y": 4},
            {"part": "rm_win_juliette_lit_2w", "x": 10, "y": 4},
            {
                "macro": "band_span",
                "x": 4, "y": 6, "w": 8,
                "left": "rm_band_m",
                "mids": ["rm_band_m"],
                "right": "rm_band_m",
            },
            {
                "macro": "wall_span",
                "x": 4, "y": 7, "w": 8,
                "left": "rm_wall_rustic1f_mA",
                "mids": ["rm_wall_rustic1f_mB", "rm_wall_rustic1f_mA"],
                "right": "rm_wall_rustic1f_mB",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 5},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 7},
            {"part": "c12_ao_seam_left_1x3", "x": 11, "y": 4},
            {"part": "c12_ao_seam_left_1x3", "x": 11, "y": 6},
            {"part": "c71_crown_admiralty_crest_4x2", "x": 6, "y": 5},
            {"part": "c71_sign_insurance_ledger_2x1", "x": 4, "y": 7},
            {"part": "ge_portico_col_1x2", "x": 6, "y": 7},
            {"part": "rm_cavity_marble_2x2", "x": 7, "y": 7},
            {"part": "ge_portico_col_1x2", "x": 9, "y": 7},
            {"part": "c07_sign_bank_coins_1x1", "x": 10, "y": 7},
            # Paved Forecourt (`x=4..11, y=9`, keeping `x=6..9` walk-up open!)
            *[
                {"part": "tc2_courtyard_floor_mA" if cx % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": 9}
                for cx in range(4, 12)
            ],
            {"part": "c08_addon_marble_balustrade_2x1", "x": 4, "y": 9},
            {"part": "c08_addon_marble_balustrade_2x1", "x": 10, "y": 9},

            # --- Left Forward 4w Brokers' Wing (`x=0..3, y=1..9`, baseline `y=9`!) ---
            *_marble_parapet_deck(0, 2, 4, 2, copper_tiles),
            {"part": "c12_roof_lantern_cupola_2x2", "x": 1, "y": 1},
            {
                "macro": "wall_span",
                "x": 0, "y": 5, "w": 4,
                "left": "rm_wall_marble2f_l",
                "mids": ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"],
                "right": "rm_wall_marble2f_r",
            },
            {"part": "rm_win_pediment_day_2w", "x": 1, "y": 5},
            {
                "macro": "band_span",
                "x": 0, "y": 7, "w": 4,
                "left": "rm_band_l",
                "mids": ["rm_band_m"],
                "right": "rm_band_r",
            },
            {
                "macro": "wall_span",
                "x": 0, "y": 8, "w": 4,
                "left": "rm_wall_rustic1f_l",
                "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
                "right": "rm_wall_rustic1f_r",
            },
            {"part": "c56_win_bank_vault_arch_2w", "x": 1, "y": 8},

            # --- Right Forward 4w Clearinghouse Wing (`x=12..15, y=1..9`, baseline `y=9`!) ---
            *_marble_parapet_deck(12, 2, 4, 2, copper_tiles),
            {"part": "c12_roof_lantern_cupola_2x2", "x": 13, "y": 1},
            {
                "macro": "wall_span",
                "x": 12, "y": 5, "w": 4,
                "left": "rm_wall_marble2f_l",
                "mids": ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"],
                "right": "rm_wall_marble2f_r",
            },
            {"part": "rm_win_pediment_day_2w", "x": 13, "y": 5},
            {
                "macro": "band_span",
                "x": 12, "y": 7, "w": 4,
                "left": "rm_band_l",
                "mids": ["rm_band_m"],
                "right": "rm_band_r",
            },
            {
                "macro": "wall_span",
                "x": 12, "y": 8, "w": 4,
                "left": "rm_wall_rustic1f_l",
                "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
                "right": "rm_wall_rustic1f_r",
            },
            {"part": "c56_win_bank_vault_arch_2w", "x": 13, "y": 8},
        ],
        "doorEvents": [_arch_iron_door(7, 7, cavity="rm_cavity_marble_2x2")],
    })

    # =========================================================================
    # 02. `c71_twincrane_bonded_warehouse` — 쌍둥이 크레인 보세 화물 대창고
    #     Twin-Crane Bonded Cargo Warehouse (`15x9`, large, 1 door)
    #     - Forward Left 9w Double-Crane Timber-Deck Brick Depot (`x=0..8, y=0..8`)
    #     - Recessed Right 6w Bonded Tally & Weighing Annex (`x=9..14, y=2..7`)
    # =========================================================================
    buildings.append({
        "id": "c71_twincrane_bonded_warehouse",
        "name": "쌍둥이 크레인 보세 화물 대창고",
        "enName": "Twin-Crane Bonded Cargo Warehouse",
        "description": "두 기의 대형 양팔 목조 하역 크레인이 옥상 널판 갑판 위에서 동시에 화물을 인양하는 2층 적벽돌 보세 대창고 옆으로, 철창 검수실과 통관 화물 마당이 단차진 항만 물류 기지.",
        "cat": "harbour",
        "interior": ["warehouse", "guard_room"],
        "tags": [
            *CAT71_COMMON_TAGS,
            "쌍크레인", "보세창고", "화물창고", "하역창고", "항만물류", "크레인창고", "창고", "경비실",
            "twin-crane", "bonded-warehouse", "cargo-depot", "dock-crane", "freight-depot", "warehouse", "guard-room",
        ],
        "width": 15,
        "height": 9,
        "stamps": [
            # --- Recessed Right 6w Bonded Tally Cage Annex (`x=9..14, y=2..7`, baseline `y=7` = -1 tile N!) ---
            *_flat_parapet_deck(9, 2, 6, 2, flemish_brick_tiles, west_parapet=False),
            {"part": "c11_roof_skylight_2x1", "x": 11, "y": 3},
            {
                "macro": "band_span",
                "x": 9, "y": 5, "w": 6,
                "left": "bg_band_m",
                "mids": ["bg_band_m"],
                "right": "bg_band_r",
            },
            {
                "macro": "wall_span",
                "x": 9, "y": 6, "w": 6,
                "left": "bg_wall_slate1f_mA",
                "mids": ["bg_wall_slate1f_mB", "bg_wall_slate1f_mA"],
                "right": "bg_wall_slate1f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 4},
            {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 6},
            {"part": "c61_win_barred_counter_2w", "x": 10, "y": 6},
            {"part": "cf_win_granite_2w", "x": 12, "y": 6},
            {"part": "c02_addon_goods_crates_2x1", "x": 9, "y": 8},
            {"part": "c18_addon_salt_barrels_2x1", "x": 11, "y": 8},
            {"part": "c48_addon_hawser_bollard_2x1", "x": 13, "y": 8},

            # --- Forward Left 9w Twin-Crane Bonded Cargo Depot (`x=0..8, y=0..8`, baseline `y=8`!) ---
            *_flat_parapet_deck(0, 1, 9, 2, timber_tiles),
            {"part": "c71_addon_twin_dock_crane_3x3", "x": 1, "y": 0},
            {"part": "c71_addon_twin_dock_crane_3x3", "x": 5, "y": 0},
            {
                "macro": "wall_span",
                "x": 0, "y": 4, "w": 9,
                "left": "bg_wall_brick2f_l",
                "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
                "right": "bg_wall_brick2f_r",
            },
            {"part": "c52_win_hatch_doors_2w", "x": 1, "y": 4},
            {"part": "c25_win_spice_shutter_2w", "x": 4, "y": 4},
            {"part": "c52_win_hatch_doors_2w", "x": 6, "y": 4},
            {
                "macro": "band_span",
                "x": 0, "y": 6, "w": 9,
                "left": "bg_band_l",
                "mids": ["bg_band_m"],
                "right": "bg_band_r",
            },
            {
                "macro": "wall_span",
                "x": 0, "y": 7, "w": 9,
                "left": "bg_wall_slate1f_l",
                "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
                "right": "bg_wall_slate1f_r",
            },
            {"part": "c23_sign_toll_scale_1x1", "x": 1, "y": 7},
            {"part": "tc_portal_customs_hoist", "x": 2, "y": 6},
            {"part": "cavity_arch_2x2", "x": 3, "y": 7},
            {"part": "c71_wall_breakwater_bollard_arch_2x2", "x": 6, "y": 7},
        ],
        "doorEvents": [_arch_iron_door(3, 7)],
    })

    # =========================================================================
    # 03. `c71_fresnel_island_lighthouse_keep` — 프레넬 대등명실 낙도 등대 요새
    #     Fresnel-Lantern Island Lighthouse Keep (`13x12`, large w/ 2 doors) [Featured GIF]
    #     - Forward Left 5w 5-Story Crisp-Outlined Granite Pharos Keep (`x=0..4, y=0..11`)
    #       crowned with `c71_cupola_copper_fresnel_3x3`!
    #     - Recessed Right 8w Island Keeper's & Fog-Signal Bastion (`x=5..12, y=4..10`)
    # =========================================================================
    buildings.append({
        "id": "c71_fresnel_island_lighthouse_keep",
        "name": "프레넬 대등명실 낙도 등대 요새",
        "enName": "Fresnel-Lantern Island Lighthouse Keep",
        "description": "거센 외해 파도를 견디는 5층 화강암 사각 등대 탑신 꼭대기에 1등 청동 프레넬 회전 등명실이 찬란한 불빛을 뿜고, 우측에 해무 종루·세마포어 신호기를 갖춘 등대지기 요새 관사가 이어진 낙도 대등대.",
        "cat": "harbour",
        "interior": ["lighthouse", "guard_room", "barracks"],
        "tags": [
            *CAT71_COMMON_TAGS,
            "낙도등대", "프레넬등대", "대등대", "등대요새", "등명실", "해안등대", "등대", "경비실", "병영",
            "island-lighthouse", "fresnel-lighthouse", "lighthouse-keep", "pharos", "beacon-tower", "lighthouse", "guard-room", "barracks",
        ],
        "width": 13,
        "height": 12,
        "stamps": [
            # --- Recessed Right 8w Keeper's & Storm-Signal Bastion (`x=5..12, y=4..10`, baseline `y=10`!) ---
            *_flat_parapet_deck(5, 5, 8, 2, seawall_granite_tiles, west_parapet=False),
            {"part": "c35_cupola_fog_bell_2x2", "x": 6, "y": 4},
            {"part": "c48_roof_semaphore_mast_2x2", "x": 9, "y": 4},
            {"part": "mc_chimney_1x2", "x": 11, "y": 4},
            *_slate_eave_span(5, 8, 8, right_cap=True),
            {
                "macro": "wall_span",
                "x": 5, "y": 9, "w": 8,
                "left": "ci_wall_plaster1f_mA",
                "mids": ["ci_wall_plaster1f_mB", "ci_wall_plaster1f_mA"],
                "right": "ci_wall_plaster1f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 6},
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 9},
            {"part": "c18_win_blue_shutter_2w", "x": 6, "y": 9},
            {"part": "cavity_single_1x2", "x": 9, "y": 9},
            {"part": "addon_lantern_lit", "x": 10, "y": 9},
            {"part": "c18_addon_buoy_ropes_1x2", "x": 11, "y": 9},
            # Rocky island quay apron (`y=11`, keeping `x=9` keeper's walk-up clear!)
            {"part": "c35_addon_anchor_chain_2x1", "x": 5, "y": 11},
            {"part": "c48_addon_hawser_bollard_2x1", "x": 7, "y": 11},
            {"part": "c06_addon_fish_crates_2x1", "x": 11, "y": 11},

            # --- Forward Left 5w Towering Granite Fresnel Lighthouse (`x=0..4, y=0..11`, baseline `y=11`!) ---
            *_flat_parapet_deck(0, 2, 5, 2, seawall_granite_tiles),
            {"part": "c71_cupola_copper_fresnel_3x3", "x": 1, "y": 0},
            {
                "macro": "wall_span",
                "x": 0, "y": 5, "w": 5,
                "left": "cf_wall_granite_l",
                "mids": ["cf_wall_granite_mA", "cf_wall_granite_mB"],
                "right": "cf_wall_granite_r",
            },
            {"part": "c06_win_porthole_1w", "x": 1, "y": 5},
            {"part": "c06_win_porthole_1w", "x": 3, "y": 5},
            {
                "macro": "wall_span",
                "x": 0, "y": 7, "w": 5,
                "left": "cf_wall_granite_l",
                "mids": ["cf_wall_granite_mB", "cf_wall_granite_mA"],
                "right": "cf_wall_granite_r",
            },
            {"part": "cf_win_granite_2w", "x": 1, "y": 7},
            {"part": "tw_win_arrow_slit_1w", "x": 3, "y": 7},
            *_slate_eave_span(0, 9, 5, right_cap=True),
            {
                "macro": "wall_span",
                "x": 0, "y": 10, "w": 5,
                "left": "cf_wall_granite_pl",
                "mids": ["cf_wall_granite_pmA", "cf_wall_granite_pmB"],
                "right": "cf_wall_granite_pr",
            },
            {"part": "addon_lantern_lit", "x": 0, "y": 10},
            {"part": "cavity_arch_2x2", "x": 1, "y": 10},
            {"part": "c06_sign_anchor_1x1", "x": 3, "y": 10},
            {"part": "addon_lantern_lit", "x": 4, "y": 10},
        ],
        "doorEvents": [
            _arch_iron_door(1, 10),
            _single_door(9, 9),
        ],
    })

    # =========================================================================
    # 04. `c71_royal_admiralty_fleet_hq` — 왕립 해군성 함대 총사령부
    #     Royal Admiralty Fleet Headquarters (`16x11`, xlarge, 1 door)
    #     - Palladian Forward-Center Admiralty Pavilion (`x=5..10, y=0..10`)
    #       flanked by Twin Recessed Copper-Deck Wings (`x=0..4` & `x=11..15, y=2..9`)!
    # =========================================================================
    buildings.append({
        "id": "c71_royal_admiralty_fleet_hq",
        "name": "왕립 해군성 함대 총사령부",
        "enName": "Royal Admiralty Fleet Headquarters",
        "description": "왕립 해군성 황금 닻 문장 페디먼트와 열주 현관이 전진 돌출한 중앙 작전 본관 양옆으로, 세마포어 통신기와 동판 평지붕을 얹은 함대 참모 익랑이 대칭으로 물러선 해군 총사령부.",
        "cat": "harbour",
        "interior": ["great_hall", "guard_room", "study"],
        "tags": [
            *CAT71_COMMON_TAGS,
            "해군성", "해군사령부", "함대사령부", "제독부", "작전본부", "해군본부", "대강당", "경비실", "서재",
            "admiralty", "fleet-hq", "naval-headquarters", "admiral-palace", "command-hall", "great-hall", "guard-room", "study",
        ],
        "width": 16,
        "height": 11,
        "stamps": [
            # --- Left Recessed 5w Fleet Dispatch Wing (`x=0..4, y=2..9`, baseline `y=9` = -1 tile N!) ---
            *_marble_parapet_deck(0, 2, 5, 2, copper_tiles, east_parapet=False),
            {"part": "c11_roof_skylight_2x1", "x": 1, "y": 3},
            {
                "macro": "wall_span",
                "x": 0, "y": 5, "w": 5,
                "left": "sl_wall_ashlar_l",
                "mids": ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"],
                "right": "sl_wall_ashlar_mA",
            },
            {"part": "sl_win_ashlar_lit_2w", "x": 1, "y": 5},
            {
                "macro": "band_span",
                "x": 0, "y": 7, "w": 5,
                "left": "sl_band_cornice_l",
                "mids": ["sl_band_cornice_m"],
                "right": "sl_band_cornice_m",
            },
            {
                "macro": "wall_span",
                "x": 0, "y": 8, "w": 5,
                "left": "sl_wall_plinth_l",
                "mids": ["sl_wall_plinth_m"],
                "right": "sl_wall_plinth_m",
            },
            {"part": "c12_ao_seam_left_1x3", "x": 4, "y": 4},
            {"part": "c12_ao_seam_left_1x3", "x": 4, "y": 7},
            {"part": "sl_win_ashlar_day_2w", "x": 1, "y": 8},
            {"part": "c34_addon_cannonballs_powder_2x1", "x": 0, "y": 10},
            {"part": "c35_addon_anchor_chain_2x1", "x": 2, "y": 10},

            # --- Right Recessed 5w Naval Intelligence Wing (`x=11..15, y=2..9`, baseline `y=9` = -1 tile N!) ---
            *_marble_parapet_deck(11, 2, 5, 2, copper_tiles, west_parapet=False),
            {"part": "c11_roof_skylight_2x1", "x": 13, "y": 3},
            {
                "macro": "wall_span",
                "x": 11, "y": 5, "w": 5,
                "left": "sl_wall_ashlar_mA",
                "mids": ["sl_wall_ashlar_mB", "sl_wall_ashlar_mA"],
                "right": "sl_wall_ashlar_r",
            },
            {"part": "sl_win_ashlar_lit_2w", "x": 13, "y": 5},
            {
                "macro": "band_span",
                "x": 11, "y": 7, "w": 5,
                "left": "sl_band_cornice_m",
                "mids": ["sl_band_cornice_m"],
                "right": "sl_band_cornice_r",
            },
            {
                "macro": "wall_span",
                "x": 11, "y": 8, "w": 5,
                "left": "sl_wall_plinth_m",
                "mids": ["sl_wall_plinth_m"],
                "right": "sl_wall_plinth_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 11, "y": 5},
            {"part": "rd_ao_seam_right_1x2", "x": 11, "y": 8},
            {"part": "sl_win_ashlar_day_2w", "x": 13, "y": 8},
            {"part": "c35_addon_anchor_chain_2x1", "x": 12, "y": 10},
            {"part": "c34_addon_cannonballs_powder_2x1", "x": 14, "y": 10},

            # --- Central Forward (+1 tile S to `y=10`!) 6w Admiralty Pavilion (`x=5..10, y=0..10`) ---
            *_marble_parapet_deck(5, 1, 6, 2, copper_tiles),
            {"part": "c21_roof_flagpole_1x2", "x": 5, "y": 0},
            {"part": "c08_crown_estate_cupola_2x2", "x": 7, "y": 0},
            {"part": "c48_roof_semaphore_mast_2x2", "x": 9, "y": 0},
            {
                "macro": "wall_span",
                "x": 5, "y": 4, "w": 6,
                "left": "sl_wall_ashlar_l",
                "mids": ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"],
                "right": "sl_wall_ashlar_r",
            },
            {"part": "rm_win_pediment_day_2w", "x": 6, "y": 4},
            {"part": "rm_win_pediment_day_2w", "x": 8, "y": 4},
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
                "left": "sl_wall_ashlar_l",
                "mids": ["sl_wall_ashlar_mB", "sl_wall_ashlar_mA"],
                "right": "sl_wall_ashlar_r",
            },
            {"part": "c20_banner_royal_1x2", "x": 5, "y": 7},
            {"part": "c71_crown_admiralty_crest_4x2", "x": 6, "y": 7},
            {"part": "c20_banner_royal_1x2", "x": 10, "y": 7},
            {
                "macro": "wall_span",
                "x": 5, "y": 9, "w": 6,
                "left": "sl_wall_plinth_l",
                "mids": ["sl_wall_plinth_m"],
                "right": "sl_wall_plinth_r",
            },
            {"part": "addon_lantern_lit", "x": 5, "y": 9},
            {"part": "ge_portico_col_1x2", "x": 6, "y": 9},
            {"part": "rm_cavity_marble_2x2", "x": 7, "y": 9},
            {"part": "ge_portico_col_1x2", "x": 9, "y": 9},
            {"part": "c18_sign_helm_1x1", "x": 10, "y": 9},
        ],
        "doorEvents": [_arch_iron_door(7, 9, cavity="rm_cavity_marble_2x2")],
    })

    # =========================================================================
    # 05. `c71_naval_midshipman_academy` — 왕립 해군 사관생도 학술원
    #     Naval Midshipman's Academy (`15x10`, xlarge, 1 door)
    #     - Forward Left 5w 3-Story Navigation Sextant Wing (`x=0..4, y=0..9`)
    #     - Recessed Right 10w Slate-Hip Lecture & Seamanship Hall (`x=5..14, y=1..8`)
    # =========================================================================
    buildings.append({
        "id": "c71_naval_midshipman_academy",
        "name": "왕립 해군 사관생도 학술원",
        "enName": "Naval Midshipman's Academy",
        "description": "천구의와 황동 망원경이 설치된 3층 항해 관측동 옆으로, 청석 모임지붕 다락창과 아치 강당 창문이 정연하게 이어진 왕립 해군 사관생도 교육원.",
        "cat": "harbour",
        "interior": ["study", "great_hall", "barracks"],
        "tags": [
            *CAT71_COMMON_TAGS,
            "해군사관학교", "해군학술원", "항해학교", "사관생도", "실습관", "강당", "서재", "대강당", "병영",
            "naval-academy", "midshipman-college", "navigation-school", "maritime-college", "study", "great-hall", "barracks",
        ],
        "width": 15,
        "height": 10,
        "stamps": [
            # --- Recessed Right 10w Slate-Hip Lecture & Seamanship Hall (`x=5..14, y=1..8`, baseline `y=8`!) ---
            {
                "macro": "ridge_span",
                "x": 5, "y": 1, "w": 10,
                "left": "sl_roof_hip_l",
                "mids": ["sl_roof_hip_mA", "sl_roof_hip_mB"],
                "right": "sl_roof_hip_r",
            },
            {"part": "c03_dormer_slate_oak_2x2", "x": 7, "y": 1},
            {"part": "c03_dormer_slate_oak_2x2", "x": 11, "y": 1},
            {
                "macro": "wall_span",
                "x": 5, "y": 4, "w": 10,
                "left": "tc2_wall_plaster2f_mA",
                "mids": ["tc2_wall_plaster2f_mB", "tc2_wall_plaster2f_mA"],
                "right": "tc2_wall_plaster2f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 4},
            {"part": "tc2_win_guild_arch_2w", "x": 6, "y": 4},
            {"part": "tc2_win_guild_arch_2w", "x": 9, "y": 4},
            {"part": "tc2_win_guild_arch_2w", "x": 12, "y": 4},
            {
                "macro": "band_span",
                "x": 5, "y": 6, "w": 10,
                "left": "tc2_frieze_brick_mA",
                "mids": ["tc2_frieze_brick_mB", "tc2_frieze_brick_mA"],
                "right": "tc2_frieze_brick_r",
            },
            {"part": "c08_crest_pediment_2x1", "x": 8, "y": 6},
            {
                "macro": "wall_span",
                "x": 5, "y": 7, "w": 10,
                "left": "tc2_wall_brick1f_mA",
                "mids": ["tc2_wall_brick1f_mB", "tc2_wall_brick1f_mA"],
                "right": "tc2_wall_brick1f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 7},
            {"part": "c17_sign_compass_map_1x1", "x": 6, "y": 7},
            {"part": "addon_lantern_lit", "x": 7, "y": 7},
            {"part": "cavity_arch_2x2", "x": 8, "y": 7},
            {"part": "tc2_win_guild_arch_2w", "x": 11, "y": 7},
            {"part": "c20_banner_royal_1x2", "x": 13, "y": 7},
            # Cadet drill yard (`y=9`, keeping `x=7..10` walk-up open!)
            {"part": "c48_addon_hawser_bollard_2x1", "x": 5, "y": 9},
            {"part": "c35_addon_anchor_chain_2x1", "x": 11, "y": 9},
            {"part": "c07_addon_notice_board_2x1", "x": 13, "y": 9},

            # --- Forward Left 5w 3-Story Navigation & Sextant Tower (`x=0..4, y=0..9`, baseline `y=9`!) ---
            *_flat_parapet_deck(0, 1, 5, 2, slate_tiles),
            {"part": "c17_roof_orrery_globe_2x2", "x": 1, "y": 0},
            {"part": "c17_roof_brass_telescope_2x2", "x": 3, "y": 1},
            {
                "macro": "wall_span",
                "x": 0, "y": 4, "w": 5,
                "left": "sl_wall_ashlar_l",
                "mids": ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"],
                "right": "sl_wall_ashlar_r",
            },
            {"part": "sl_win_lancet_pair_2w", "x": 1, "y": 4},
            {"part": "c06_win_porthole_1w", "x": 3, "y": 4},
            {
                "macro": "wall_span",
                "x": 0, "y": 6, "w": 5,
                "left": "sl_wall_ashlar_l",
                "mids": ["sl_wall_ashlar_mB", "sl_wall_ashlar_mA"],
                "right": "sl_wall_ashlar_r",
            },
            {"part": "rm_win_rose_oculus_2w", "x": 1, "y": 6},
            {"part": "c20_banner_royal_1x2", "x": 3, "y": 6},
            {
                "macro": "wall_span",
                "x": 0, "y": 8, "w": 5,
                "left": "sl_wall_plinth_l",
                "mids": ["sl_wall_plinth_m"],
                "right": "sl_wall_plinth_r",
            },
            {"part": "sl_win_ashlar_lit_2w", "x": 1, "y": 8},
            {"part": "c30_sign_school_slate_1x1", "x": 3, "y": 8},
        ],
        "doorEvents": [_arch_iron_door(8, 7)],
    })

    # =========================================================================
    # 06. `c71_ship_figurehead_carving_yard` — 선박 선수상·목조각 조선 공방
    #     Ship-Figurehead & Carving Shipyard (`14x9`, large, 1 door)
    #     - Forward Left 9w Timber-Hip Carving Hall featuring `c71_wall_figurehead_workshop_bay_4x2`!
    #     - Recessed Right 5w Gilding & Polychrome Lumber Annex (`x=9..13, y=2..7`)
    # =========================================================================
    buildings.append({
        "id": "c71_ship_figurehead_carving_yard",
        "name": "선박 선수상·목조각 조선 공방",
        "enName": "Ship-Figurehead & Carving Shipyard",
        "description": "금박 날개 바다 여신 선수상을 모루 받침대 위에서 정교하게 조각·채색하는 1층 개방형 작업장과 다락 도르래 본동 옆으로, 안료 통·선박 원목 야적장이 단차진 특수 조선 목공방.",
        "cat": "harbour",
        "interior": ["workshop", "smithy", "warehouse"],
        "tags": [
            *CAT71_COMMON_TAGS,
            "선수상공방", "목조각공방", "조선목공소", "선박조각", "금박공방", "조선소", "공방", "대장간", "창고",
            "figurehead-workshop", "woodcarving-shipyard", "shipwright-carver", "prow-statue", "workshop", "smithy", "warehouse",
        ],
        "width": 14,
        "height": 9,
        "stamps": [
            # --- Recessed Right 5w Polychrome Paint & Timber Shed (`x=9..13, y=2..7`, baseline `y=7`!) ---
            *_flat_parapet_deck(9, 2, 5, 2, timber_tiles, west_parapet=False),
            {"part": "c11_roof_skylight_2x1", "x": 11, "y": 3},
            {
                "macro": "band_span",
                "x": 9, "y": 5, "w": 5,
                "left": "wt_band_m",
                "mids": ["wt_band_m"],
                "right": "wt_band_r",
            },
            {
                "macro": "wall_span",
                "x": 9, "y": 6, "w": 5,
                "left": "wt_wall_cobble1f_mA",
                "mids": ["wt_wall_cobble1f_mB", "wt_wall_cobble1f_mA"],
                "right": "wt_wall_cobble1f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 4},
            {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 6},
            {"part": "wt_win_timber_lit_2w", "x": 10, "y": 6},
            {"part": "c06_win_porthole_1w", "x": 12, "y": 6},
            {"part": "c04_addon_lumber_logs_2x1", "x": 9, "y": 8},
            {"part": "c47_addon_dye_barrels_2x1", "x": 11, "y": 8},

            # --- Forward Left 9w Timber-Hip Figurehead Carving Hall (`x=0..8, y=0..8`, baseline `y=8`!) ---
            {
                "macro": "ridge_span",
                "x": 0, "y": 1, "w": 9,
                "left": "tc_roof_hip_l",
                "mids": ["tc_roof_hip_mA", "tc_roof_hip_mB"],
                "right": "tc_roof_hip_r",
            },
            {"part": "wt_chimney_stone_2x2", "x": 1, "y": 0},
            {"part": "c01_dormer_timber_3w", "x": 4, "y": 1},
            {"part": "c25_roof_hoist_beam_1x2", "x": 7, "y": 1},
            {
                "macro": "wall_span",
                "x": 0, "y": 4, "w": 9,
                "left": "tc_wall_timber2f_l",
                "mids": ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB"],
                "right": "tc_wall_timber2f_r",
            },
            {"part": "tc_win_twin_post_lit_2w", "x": 1, "y": 4},
            {"part": "c10_win_hayloft_door_2w", "x": 4, "y": 4},
            {"part": "tc_win_twin_post_day_2w", "x": 6, "y": 4},
            {
                "macro": "band_span",
                "x": 0, "y": 6, "w": 9,
                "left": "tc_band_oak_l",
                "mids": ["tc_band_oak_m"],
                "right": "tc_band_oak_r",
            },
            {
                "macro": "wall_span",
                "x": 0, "y": 7, "w": 9,
                "left": "tc_wall_stone1f_l",
                "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"],
                "right": "tc_wall_stone1f_r",
            },
            {"part": "c71_wall_figurehead_workshop_bay_4x2", "x": 1, "y": 7},
            {"part": "c27_sign_palette_brush_1x1", "x": 5, "y": 7},
            {"part": "cavity_double_2x2", "x": 6, "y": 7},
            {"part": "addon_lantern_lit", "x": 8, "y": 7},
        ],
        "doorEvents": [_double_door(6, 7)],
    })

    # =========================================================================
    # 07. `c71_harbourmaster_signal_clocktower` — 항만청장 시보 시계탑·신호소
    #     Harbourmaster's Signal & Clock Tower (`12x11`, large, 1 door)
    #     - Recessed Left 7w Copper-Deck Tide & Registry Hall (`x=0..6, y=1..9`)
    #     - Forward Right 5w 4-Story Brick & Slate Clock-Semaphore Tower (`x=7..11, y=0..10`)
    # =========================================================================
    buildings.append({
        "id": "c71_harbourmaster_signal_clocktower",
        "name": "항만청장 시보 시계탑·신호소",
        "enName": "Harbourmaster's Signal & Clock Tower",
        "description": "정오의 항해 시보와 입출항 세마포어 신호를 발신하는 4층 적벽돌 대시계탑 옆으로, 조위 계측 해벽과 동판 해시계 평지붕을 갖춘 항만청장 등록 청사가 단차진 부두 통제탑.",
        "cat": "harbour",
        "interior": ["guard_room", "waiting_room", "study"],
        "tags": [
            *CAT71_COMMON_TAGS,
            "항만청장", "시보시계탑", "항구시계탑", "신호탑", "입출항통제소", "해시계", "경비실", "대합실", "서재",
            "harbourmaster", "signal-tower", "port-clocktower", "timeball-tower", "tide-office", "guard-room", "waiting-room", "study",
        ],
        "width": 12,
        "height": 11,
        "stamps": [
            # --- Recessed Left 7w Copper-Deck Tide & Registry Wing (`x=0..6, y=1..9`, baseline `y=9`!) ---
            *_flat_parapet_deck(0, 2, 7, 2, copper_tiles, east_parapet=False),
            {"part": "c18_roof_signal_mast_2x2", "x": 1, "y": 1},
            {"part": "c41_roof_brass_sundial_2x2", "x": 4, "y": 2},
            {
                "macro": "wall_span",
                "x": 0, "y": 5, "w": 7,
                "left": "bg_wall_brick2f_l",
                "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
                "right": "bg_wall_brick2f_mA",
            },
            {"part": "bg_win_arch_lit_2w", "x": 1, "y": 5},
            {"part": "bg_win_arch_lit_2w", "x": 4, "y": 5},
            {
                "macro": "band_span",
                "x": 0, "y": 7, "w": 7,
                "left": "bg_band_l",
                "mids": ["bg_band_m"],
                "right": "bg_band_m",
            },
            {
                "macro": "wall_span",
                "x": 0, "y": 8, "w": 7,
                "left": "bg_wall_slate1f_l",
                "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
                "right": "bg_wall_slate1f_mA",
            },
            {"part": "c12_ao_seam_left_1x3", "x": 6, "y": 4},
            {"part": "c12_ao_seam_left_1x3", "x": 6, "y": 7},
            {"part": "c48_wall_tide_waterwall_2x2", "x": 1, "y": 8},
            {"part": "cf_win_granite_2w", "x": 4, "y": 8},
            {"part": "c07_addon_notice_board_2x1", "x": 1, "y": 10},
            {"part": "c48_addon_hawser_bollard_2x1", "x": 4, "y": 10},

            # --- Forward Right 5w 4-Story Clock & Semaphore Tower (`x=7..11, y=0..10`, baseline `y=10`!) ---
            *_flat_parapet_deck(7, 1, 5, 2, copper_tiles),
            {"part": "c48_roof_semaphore_mast_2x2", "x": 7, "y": 0},
            {"part": "c35_cupola_fog_bell_2x2", "x": 9, "y": 0},
            {
                "macro": "wall_span",
                "x": 7, "y": 4, "w": 5,
                "left": "bg_wall_brick2f_l",
                "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
                "right": "bg_wall_brick2f_r",
            },
            {"part": "c07_clockface_2x2", "x": 8, "y": 4},
            {"part": "c39_addon_lamp_bracket_1x2", "x": 10, "y": 4},
            {
                "macro": "wall_span",
                "x": 7, "y": 6, "w": 5,
                "left": "bg_wall_brick2f_l",
                "mids": ["bg_wall_brick2f_mB", "bg_wall_brick2f_mA"],
                "right": "bg_wall_brick2f_r",
            },
            {"part": "bg_win_balcony_2w", "x": 8, "y": 6},
            {"part": "c06_win_porthole_1w", "x": 10, "y": 6},
            {
                "macro": "band_span",
                "x": 7, "y": 8, "w": 5,
                "left": "bg_band_l",
                "mids": ["bg_band_m"],
                "right": "bg_band_r",
            },
            {
                "macro": "wall_span",
                "x": 7, "y": 9, "w": 5,
                "left": "bg_wall_slate1f_l",
                "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
                "right": "bg_wall_slate1f_r",
            },
            {"part": "c18_sign_helm_1x1", "x": 7, "y": 9},
            {"part": "cavity_arch_2x2", "x": 8, "y": 9},
            {"part": "addon_lantern_lit", "x": 10, "y": 9},
        ],
        "doorEvents": [_arch_iron_door(8, 9)],
    })

    # =========================================================================
    # 08. `c71_maritime_insurance_underwriters` — 해상 보험·선박 인수조합 회관
    #     Maritime Insurance & Underwriters Hall (`13x9`, large, 1 door)
    #     - Forward Left 7w Hanseatic Slate Bell-Gable Underwriters Guildhall (`x=0..6, y=0..8`)
    #     - Recessed Right 6w Lutine-Bell & Glass-Lantern Register Room (`x=7..12, y=1..7`)
    # =========================================================================
    buildings.append({
        "id": "c71_maritime_insurance_underwriters",
        "name": "해상 보험·선박 인수조합 회관",
        "enName": "Maritime Insurance & Underwriters Hall",
        "description": "선박 등록 원부와 황동 천칭이 새겨진 해상 보험조합 현판·청석 종형 박공을 갖춘 본관 옆으로, 난파 타종 종루와 유리 채광창 열람실이 단차진 해상 보험 인수조합 회관.",
        "cat": "harbour",
        "interior": ["study", "waiting_room", "great_hall"],
        "tags": [
            *CAT71_COMMON_TAGS,
            "해상보험", "인수조합", "선급협회", "선박등기소", "금융회관", "원부열람실", "서재", "대합실", "대강당",
            "maritime-insurance", "underwriters-hall", "shipping-register", "lloyds-hall", "study", "waiting-room", "great-hall",
        ],
        "width": 13,
        "height": 9,
        "stamps": [
            # --- Recessed Right 6w Lutine-Bell & Glass-Lantern Register Wing (`x=7..12, y=1..7`, baseline `y=7`!) ---
            *_marble_parapet_deck(7, 2, 6, 2, marble_tiles, west_parapet=False),
            {"part": "c19_roof_bell_arch_2x2", "x": 8, "y": 1},
            {"part": "c17_roof_glass_lantern_3x2", "x": 10, "y": 2},
            {
                "macro": "band_span",
                "x": 7, "y": 5, "w": 6,
                "left": "sl_band_cornice_m",
                "mids": ["sl_band_cornice_m"],
                "right": "sl_band_cornice_r",
            },
            {
                "macro": "wall_span",
                "x": 7, "y": 6, "w": 6,
                "left": "sl_wall_ashlar_mA",
                "mids": ["sl_wall_ashlar_mB", "sl_wall_ashlar_mA"],
                "right": "sl_wall_ashlar_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 4},
            {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 6},
            {"part": "sl_win_ashlar_lit_2w", "x": 8, "y": 6},
            {"part": "sl_win_ashlar_lit_2w", "x": 10, "y": 6},
            {"part": "c07_addon_notice_board_2x1", "x": 8, "y": 8},
            {"part": "c08_addon_marble_balustrade_2x1", "x": 10, "y": 8},

            # --- Forward Left 7w Slate Bell-Gable Underwriters Hall (`x=0..6, y=0..8`, baseline `y=8`!) ---
            {
                "macro": "ridge_span",
                "x": 0, "y": 1, "w": 7,
                "left": "sl_roof_hip_l",
                "mids": ["sl_roof_hip_mA", "sl_roof_hip_mB"],
                "right": "sl_roof_hip_r",
            },
            {"part": "c08_chimney_noble_pair_2x2", "x": 0, "y": 0},
            {"part": "c52_bell_slate_gable_5x3", "x": 1, "y": 1},
            {
                "macro": "wall_span",
                "x": 0, "y": 4, "w": 7,
                "left": "bg_wall_brick2f_l",
                "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
                "right": "bg_wall_brick2f_r",
            },
            {"part": "c25_win_dutch_cross_2w", "x": 1, "y": 4},
            {"part": "c25_win_dutch_cross_2w", "x": 4, "y": 4},
            {
                "macro": "band_span",
                "x": 0, "y": 6, "w": 7,
                "left": "sl_band_cornice_l",
                "mids": ["sl_band_cornice_m"],
                "right": "sl_band_cornice_r",
            },
            {"part": "c71_sign_insurance_ledger_2x1", "x": 2, "y": 6},
            {
                "macro": "wall_span",
                "x": 0, "y": 7, "w": 7,
                "left": "sl_wall_plinth_l",
                "mids": ["sl_wall_plinth_m"],
                "right": "sl_wall_plinth_r",
            },
            {"part": "c28_sign_crown_ledger_1x1", "x": 1, "y": 7},
            {"part": "rm_cavity_marble_2x2", "x": 2, "y": 7},
            {"part": "sl_win_ashlar_lit_2w", "x": 4, "y": 7},
            {"part": "addon_lantern_lit", "x": 6, "y": 7},
        ],
        "doorEvents": [_arch_iron_door(2, 7, cavity="rm_cavity_marble_2x2")],
    })

    # =========================================================================
    # 09. `c71_grand_overseas_passenger_terminal` — 대양 정기 여객선 중앙 터미널
    #     Grand Overseas Passenger Terminal (`16x10`, large w/ 2 doors)
    #     - Twin Hip-Roof Ticket/Baggage Pavilions (`x=0..3` & `x=12..15, y=2..9`)
    #       framing a Copper-Clerestory & Marquee Departure Concourse (`x=4..11, y=0..8`)!
    # =========================================================================
    buildings.append({
        "id": "c71_grand_overseas_passenger_terminal",
        "name": "대양 정기 여객선 중앙 터미널",
        "enName": "Grand Overseas Passenger Terminal",
        "description": "동판 고측창 천창과 화려한 마키 캐노피·출항 시계가 설치된 중앙 승선 대합실 양옆으로, 1등석 매표소와 수하물 통관 익랑이 광장을 감싸는 대양 정기 여객선 터미널.",
        "cat": "harbour",
        "interior": ["waiting_room", "great_hall", "shop"],
        "tags": [
            *CAT71_COMMON_TAGS,
            "여객선터미널", "대양정기선", "승선터미널", "출항대합실", "수하물청사", "매표소", "대합실", "대강당", "상점",
            "passenger-terminal", "ocean-liner", "ferry-concourse", "departure-hall", "baggage-hall", "waiting-room", "great-hall", "shop",
        ],
        "width": 16,
        "height": 10,
        "stamps": [
            # --- Central Recessed 8w Copper-Clerestory Concourse (`x=4..11, y=0..8`, baseline `y=8`!) ---
            *_flat_parapet_deck(4, 1, 8, 2, copper_tiles, west_parapet=False, east_parapet=False),
            {"part": "c19_roof_civic_clock_2x2", "x": 4, "y": 1},
            {"part": "c50_crown_copper_clerestory_4x2", "x": 6, "y": 0},
            {"part": "c35_cupola_fog_bell_2x2", "x": 10, "y": 1},
            {
                "macro": "wall_span",
                "x": 4, "y": 4, "w": 8,
                "left": "ci_wall_plaster2f_mA",
                "mids": ["ci_wall_plaster2f_mB", "ci_wall_plaster2f_mA"],
                "right": "ci_wall_plaster2f_mB",
            },
            {"part": "tc2_win_guild_arch_2w", "x": 5, "y": 4},
            {"part": "c07_clockface_2x2", "x": 7, "y": 4},
            {"part": "tc2_win_guild_arch_2w", "x": 9, "y": 4},
            *_slate_eave_span(4, 6, 8, right_cap=False),
            {
                "macro": "wall_span",
                "x": 4, "y": 7, "w": 8,
                "left": "ci_wall_plaster1f_mA",
                "mids": ["ci_wall_plaster1f_mB", "ci_wall_plaster1f_mA"],
                "right": "ci_wall_plaster1f_mB",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 5},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 7},
            {"part": "c12_ao_seam_left_1x3", "x": 11, "y": 4},
            {"part": "c12_ao_seam_left_1x3", "x": 11, "y": 6},
            {"part": "c23_sign_ferry_boat_1x1", "x": 5, "y": 7},
            {"part": "c27_marquee_canopy_4x2", "x": 6, "y": 6},
            {"part": "cavity_double_2x2", "x": 7, "y": 7},
            {"part": "c07_sign_post_horn_1x1", "x": 10, "y": 7},
            # Paved passenger drop-off (`x=4..11, y=9`, keeping `x=6..9` walk-up clear!)
            *[
                {"part": "tc2_courtyard_floor_mA" if cx % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": 9}
                for cx in range(4, 12)
            ],
            {"part": "c02_addon_goods_crates_2x1", "x": 4, "y": 9},
            {"part": "c48_addon_hawser_bollard_2x1", "x": 10, "y": 9},

            # --- Left Forward 4w Ticket Booth Wing (`x=0..3, y=2..9`, baseline `y=9`!) ---
            {"part": "sl_roof_hip_l", "x": 0, "y": 2},
            {"part": "sl_roof_hip_r", "x": 2, "y": 2},
            {
                "macro": "wall_span",
                "x": 0, "y": 5, "w": 4,
                "left": "ci_wall_plaster2f_l",
                "mids": ["ci_wall_plaster2f_mA", "ci_wall_plaster2f_mB"],
                "right": "ci_wall_plaster2f_r",
            },
            {"part": "c18_win_blue_shutter_2w", "x": 1, "y": 5},
            *_slate_eave_span(0, 7, 4, right_cap=True),
            {
                "macro": "wall_span",
                "x": 0, "y": 8, "w": 4,
                "left": "ci_wall_plaster1f_l",
                "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"],
                "right": "ci_wall_plaster1f_r",
            },
            {"part": "c62_win_ticket_booth_2w", "x": 1, "y": 8},

            # --- Right Forward 4w Baggage & Customs Entrance Wing (`x=12..15, y=2..9`, baseline `y=9`!) ---
            {"part": "sl_roof_hip_l", "x": 12, "y": 2},
            {"part": "sl_roof_hip_r", "x": 14, "y": 2},
            {
                "macro": "wall_span",
                "x": 12, "y": 5, "w": 4,
                "left": "ci_wall_plaster2f_l",
                "mids": ["ci_wall_plaster2f_mA", "ci_wall_plaster2f_mB"],
                "right": "ci_wall_plaster2f_r",
            },
            {"part": "c18_win_blue_shutter_2w", "x": 13, "y": 5},
            *_slate_eave_span(12, 7, 4, right_cap=True),
            {
                "macro": "wall_span",
                "x": 12, "y": 8, "w": 4,
                "left": "ci_wall_plaster1f_l",
                "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"],
                "right": "ci_wall_plaster1f_r",
            },
            {"part": "cavity_single_1x2", "x": 13, "y": 8},
            {"part": "addon_lantern_lit", "x": 14, "y": 8},
        ],
        "doorEvents": [
            _double_door(7, 7),
            _single_door(13, 8),
        ],
    })

    # =========================================================================
    # 10. `c71_fortified_seawall_star_battery` — 성형 방파제 해안 포대 요새
    #     Fortified Sea-Wall Star Battery (`15x10`, xlarge, `cat: "castle"`, 1 door)
    #     - Strictly Disjoint Columns (`0..4`, `5..9`, `10..14`) for ZERO battlement overlap!
    # =========================================================================
    buildings.append({
        "id": "c71_fortified_seawall_star_battery",
        "name": "성형 방파제 해안 포대 요새",
        "enName": "Fortified Sea-Wall Star Battery",
        "description": "돌출된 쌍둥이 현무암 포대 보루와 방파제 계류 수문 아치 사이로 봉화대 지휘 본채가 물러서서 입항 수로를 십자 포화로 방어하는 해안 성형 포대 요새.",
        "cat": "castle",
        "interior": ["guard_room", "barracks", "warehouse"],
        "tags": [
            *CAT71_COMMON_TAGS,
            "성채", "해안요새", "포대요새", "성형보루", "방파제포대", "해안수비대", "화약고", "경비실", "병영", "창고",
            "castle", "star-battery", "coastal-fort", "seawall-bastion", "casemate", "artillery-fort", "guard-room", "barracks", "warehouse",
        ],
        "width": 15,
        "height": 10,
        "stamps": [
            # --- Center Recessed 5w Granite Command Keep (`x=5..9, y=0..8`, baseline `y=8` = -1 tile N!) ---
            *_crenellated_flat_deck(5, 1, 5, 2, "granite", seawall_granite_tiles, west_parapet=False, east_parapet=False),
            {"part": "c34_roof_signal_beacon_2x2", "x": 6, "y": 0},
            {"part": "c21_roof_flagpole_1x2", "x": 8, "y": 0},
            {
                "macro": "wall_span",
                "x": 5, "y": 4, "w": 5,
                "left": "cf_wall_granite_mA",
                "mids": ["cf_wall_granite_mB", "cf_wall_granite_mA"],
                "right": "cf_wall_granite_mB",
            },
            {"part": "c34_win_bastion_slits_2x2", "x": 6, "y": 4},
            {"part": "c09_banner_shield_1x2", "x": 8, "y": 4},
            *_slate_eave_span(5, 6, 5, right_cap=False),
            {"part": "c59_frieze_murderhole_2x1", "x": 6, "y": 6},
            {
                "macro": "wall_span",
                "x": 5, "y": 7, "w": 5,
                "left": "cf_wall_granite_pmA",
                "mids": ["cf_wall_granite_pmB", "cf_wall_granite_pmA"],
                "right": "cf_wall_granite_pmB",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 5},
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 7},
            {"part": "c12_ao_seam_left_1x3", "x": 9, "y": 4},
            {"part": "c12_ao_seam_left_1x3", "x": 9, "y": 6},
            {"part": "cavity_arch_2x2", "x": 6, "y": 7},
            {"part": "c09_sign_guard_crest_1x1", "x": 8, "y": 7},
            *[
                {"part": "tc2_courtyard_floor_mA" if cx % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": 9}
                for cx in range(5, 10)
            ],
            {"part": "c34_addon_cannonballs_powder_2x1", "x": 8, "y": 9},

            # --- Left Forward 5w Basalt Artillery Bastion (`x=0..4, y=2..9`, baseline `y=9`!) ---
            *_crenellated_flat_deck(0, 2, 5, 2, "basalt", basalt_tiles),
            {"part": "c21_roof_ballista_2x2", "x": 1, "y": 2},
            {"part": "c21_roof_watch_brazier_1x1", "x": 3, "y": 3},
            {
                "macro": "wall_span",
                "x": 0, "y": 5, "w": 5,
                "left": "cf_wall_basalt_l",
                "mids": ["cf_wall_basalt_mA", "cf_wall_basalt_mB"],
                "right": "cf_wall_basalt_r",
            },
            {"part": "c34_win_culverin_embrasure_2x2", "x": 1, "y": 5},
            {"part": "tw_win_arrow_slit_1w", "x": 3, "y": 5},
            *_slate_eave_span(0, 7, 5, right_cap=True),
            {
                "macro": "wall_span",
                "x": 0, "y": 8, "w": 5,
                "left": "cf_wall_basalt_pl",
                "mids": ["cf_wall_basalt_pmA", "cf_wall_basalt_pmB"],
                "right": "cf_wall_basalt_pr",
            },
            {"part": "c71_wall_breakwater_bollard_arch_2x2", "x": 1, "y": 8},
            {"part": "c34_addon_halberd_shield_rack_2x1", "x": 3, "y": 9},

            # --- Right Forward 5w Basalt Bartizan Sea-Gate Bastion (`x=10..14, y=1..9`, baseline `y=9`!) ---
            *_crenellated_flat_deck(10, 2, 5, 2, "basalt", basalt_tiles),
            {"part": "c59_roof_sentry_bartizan_2x2", "x": 11, "y": 1},
            {"part": "c21_roof_watch_brazier_1x1", "x": 13, "y": 3},
            {
                "macro": "wall_span",
                "x": 10, "y": 5, "w": 5,
                "left": "cf_wall_basalt_l",
                "mids": ["cf_wall_basalt_mA", "cf_wall_basalt_mB"],
                "right": "cf_wall_basalt_r",
            },
            {"part": "tw_win_arrow_slit_1w", "x": 11, "y": 5},
            {"part": "c34_win_culverin_embrasure_2x2", "x": 12, "y": 5},
            *_slate_eave_span(10, 7, 5, right_cap=True),
            {
                "macro": "wall_span",
                "x": 10, "y": 8, "w": 5,
                "left": "cf_wall_basalt_pl",
                "mids": ["cf_wall_basalt_pmA", "cf_wall_basalt_pmB"],
                "right": "cf_wall_basalt_pr",
            },
            {"part": "c09_addon_brazier_2x1", "x": 10, "y": 9},
            {"part": "c71_wall_breakwater_bollard_arch_2x2", "x": 12, "y": 8},
        ],
        "doorEvents": [_arch_iron_door(6, 7)],
    })

    # =========================================================================
    # 11. `c71_twinbay_covered_timber_drydock` — 쌍둥이 선거 지붕형 대형 조선 독
    #     Twin-Bay Covered Timber Drydock (`16x9`, large, 1 door)
    #     - Forward Left 11w Covered Double-Hull Shiphouse (`x=0..10, y=0..8`)
    #     - Recessed Right 5w Steam-Bending & Tar Boiler Shed (`x=11..15, y=1..7`)
    # =========================================================================
    buildings.append({
        "id": "c71_twinbay_covered_timber_drydock",
        "name": "쌍둥이 선거 지붕형 대형 조선 독",
        "enName": "Twin-Bay Covered Timber Drydock",
        "description": "두 척의 범선 늑골을 동시에 건조하는 광폭 지붕형 쌍둥이 건선거 작업장과 2층 현도 다락 옆으로, 증기 곡목 보일러와 타르 가마 헛간이 단차진 대형 해군·상선 조선 독.",
        "cat": "harbour",
        "interior": ["workshop", "smithy", "warehouse"],
        "tags": [
            *CAT71_COMMON_TAGS,
            "쌍둥이건선거", "지붕형조선소", "대형조선독", "선박건조장", "범선조선소", "공방", "대장간", "창고",
            "twin-drydock", "covered-drydock", "shiphouse", "naval-shipyard", "hull-bays", "workshop", "smithy", "warehouse",
        ],
        "width": 16,
        "height": 9,
        "stamps": [
            # --- Recessed Right 5w Steam-Bending & Pitch Boiler Shed (`x=11..15, y=1..7`, baseline `y=7`!) ---
            *_flat_parapet_deck(11, 2, 5, 2, timber_tiles, west_parapet=False),
            {"part": "c15_roof_steam_vent_1x2", "x": 12, "y": 1},
            {"part": "c25_roof_hoist_beam_1x2", "x": 14, "y": 2},
            {
                "macro": "band_span",
                "x": 11, "y": 5, "w": 5,
                "left": "wt_band_m",
                "mids": ["wt_band_m"],
                "right": "wt_band_r",
            },
            {
                "macro": "wall_span",
                "x": 11, "y": 6, "w": 5,
                "left": "wt_wall_cobble1f_mA",
                "mids": ["wt_wall_cobble1f_mB", "wt_wall_cobble1f_mA"],
                "right": "wt_wall_cobble1f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 11, "y": 4},
            {"part": "rd_ao_seam_right_1x2", "x": 11, "y": 6},
            {"part": "c35_addon_tar_cauldron_2x2", "x": 12, "y": 6},
            {"part": "c18_addon_buoy_ropes_1x2", "x": 14, "y": 6},
            {"part": "c35_addon_rolled_sails_3x1", "x": 11, "y": 8},
            {"part": "c04_addon_lumber_logs_2x1", "x": 14, "y": 8},

            # --- Forward Left 11w Covered Twin-Bay Shiphouse (`x=0..10, y=0..8`, baseline `y=8`!) ---
            {
                "macro": "ridge_span",
                "x": 0, "y": 1, "w": 11,
                "left": "tc_roof_hip_l",
                "mids": ["tc_roof_hip_mA", "tc_roof_hip_mB"],
                "right": "tc_roof_hip_r",
            },
            {"part": "ci_dormer_terracotta_2x2", "x": 2, "y": 1},
            {"part": "c12_roof_lantern_cupola_2x2", "x": 5, "y": 0},
            {"part": "tc_addon_chimney_pair", "x": 8, "y": 0},
            {
                "macro": "wall_span",
                "x": 0, "y": 4, "w": 11,
                "left": "tc_wall_timber2f_l",
                "mids": ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB"],
                "right": "tc_wall_timber2f_r",
            },
            {"part": "tc_win_shutter_louver_2w", "x": 1, "y": 4},
            {"part": "c52_win_hatch_doors_2w", "x": 4, "y": 4},
            {"part": "tc_win_shutter_louver_2w", "x": 7, "y": 4},
            {"part": "c06_win_porthole_1w", "x": 9, "y": 4},
            {
                "macro": "band_span",
                "x": 0, "y": 6, "w": 11,
                "left": "tc_band_oak_l",
                "mids": ["tc_band_oak_m"],
                "right": "tc_band_oak_r",
            },
            {
                "macro": "wall_span",
                "x": 0, "y": 7, "w": 11,
                "left": "tc_wall_stone1f_l",
                "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"],
                "right": "tc_wall_stone1f_r",
            },
            {"part": "c35_drydock_hull_bay_4x2", "x": 0, "y": 7},
            {"part": "c35_drydock_hull_bay_4x2", "x": 4, "y": 7},
            {"part": "cavity_double_2x2", "x": 8, "y": 7},
            {"part": "c18_sign_helm_1x1", "x": 10, "y": 7},
        ],
        "doorEvents": [_double_door(8, 7)],
    })

    # =========================================================================
    # 12. `c71_exotic_spice_silk_customs` — 이국 향신료·비단 무역 해관
    #     Exotic Spice & Silk Customs House (`14x9`, large, 1 door)
    #     - Recessed Left 6w Bonded Spice & Amphora Vault (`x=0..5, y=1..7`)
    #     - Forward Right 8w Twin-Terracotta-Dome Majolica Customs Palace (`x=6..13, y=0..8`)
    # =========================================================================
    buildings.append({
        "id": "c71_exotic_spice_silk_customs",
        "name": "이국 향신료·비단 무역 해관",
        "enName": "Exotic Spice & Silk Customs House",
        "description": "쌍둥이 테라코타 돔과 마졸리카 타일 프리즈, 아치 로지아가 이국적인 풍취를 자아내는 남방 교역 해관 본청 옆으로, 암포라 항아리와 비단 양탄자가 쌓인 향신료 보세고가 단차진 특산품 세관.",
        "cat": "harbour",
        "interior": ["shop", "warehouse", "waiting_room"],
        "tags": [
            *CAT71_COMMON_TAGS,
            "향신료해관", "비단무역관", "이국세관", "동방무역소", "특산품거래소", "상점", "창고", "대합실",
            "spice-customs", "silk-house", "exotic-trade", "levant-customs", "terracotta-dome", "shop", "warehouse", "waiting-room",
        ],
        "width": 14,
        "height": 9,
        "stamps": [
            # --- Recessed Left 6w Bonded Spice & Amphora Vault (`x=0..5, y=1..7`, baseline `y=7`!) ---
            *_flat_parapet_deck(0, 2, 6, 2, whitewash_tiles, east_parapet=False),
            {"part": "c12_roof_cargo_hoist_2x2", "x": 1, "y": 1},
            {"part": "c53_addon_terracotta_pergola_3x1", "x": 3, "y": 2},
            *_terra_eave_span(0, 5, 6, right_cap=False),
            {
                "macro": "wall_span",
                "x": 0, "y": 6, "w": 6,
                "left": "c26_wall_stucco_l",
                "mids": ["c26_wall_stucco_m"],
                "right": "c26_wall_stucco_m",
            },
            {"part": "c12_ao_seam_left_1x3", "x": 5, "y": 3},
            {"part": "c12_ao_seam_left_1x3", "x": 5, "y": 5},
            {"part": "c26_win_blue_shutter_2w", "x": 1, "y": 6},
            {"part": "c23_sign_toll_scale_1x1", "x": 4, "y": 6},
            {"part": "c26_addon_amphora_citrus_2x1", "x": 0, "y": 8},
            {"part": "c45_addon_carpet_stand_2x1", "x": 2, "y": 8},
            {"part": "c02_addon_goods_crates_2x1", "x": 4, "y": 8},

            # --- Forward Right 8w Twin-Dome Spice & Silk Customs Hall (`x=6..13, y=0..8`, baseline `y=8`!) ---
            *_marble_parapet_deck(6, 1, 8, 2, whitewash_tiles),
            {"part": "c26_roof_terracotta_dome_3x2", "x": 7, "y": 0},
            {"part": "c26_roof_terracotta_dome_3x2", "x": 10, "y": 0},
            {
                "macro": "wall_span",
                "x": 6, "y": 4, "w": 8,
                "left": "ci_wall_plaster2f_l",
                "mids": ["ci_wall_plaster2f_mA", "ci_wall_plaster2f_mB"],
                "right": "ci_wall_plaster2f_r",
            },
            {"part": "c25_win_spice_shutter_2w", "x": 7, "y": 4},
            {"part": "c25_win_spice_shutter_2w", "x": 11, "y": 4},
            *_terra_eave_span(6, 6, 8, right_cap=True),
            {"part": "c53_addon_majolica_frieze_3x1", "x": 8, "y": 6},
            {
                "macro": "wall_span",
                "x": 6, "y": 7, "w": 8,
                "left": "c26_wall_stucco_l",
                "mids": ["c26_wall_stucco_m"],
                "right": "c26_wall_stucco_r",
            },
            {"part": "c14_sign_tea_spice_1x1", "x": 6, "y": 7},
            {"part": "c26_loggia_arch_2x2", "x": 7, "y": 7},
            {"part": "cavity_arch_2x2", "x": 9, "y": 7},
            {"part": "c45_win_perfume_display_2w", "x": 11, "y": 7},
        ],
        "doorEvents": [_arch_iron_door(9, 7)],
    })

    # =========================================================================
    # 13. `c71_sailors_union_boarding_hall` — 원양 선원 조합·항해사 대숙소
    #     Sailors' Union & Grand Boarding Hall (`14x9`, large, 1 door)
    #     - Forward Left 8w Grand Slate-Gable Half-Timber Lodge (`x=0..7, y=0..8`)
    #     - Recessed Right 6w `026` Timber-Deck Mess & Barrel-Pergola Veranda (`x=8..13, y=1..7`)
    # =========================================================================
    buildings.append({
        "id": "c71_sailors_union_boarding_hall",
        "name": "원양 선원 조합·항해사 대숙소",
        "enName": "Sailors' Union & Grand Boarding Hall",
        "description": "웅장한 6칸 청석 앞박공과 참나무 발코니·벽난로 불빛이 반기는 2층 원양 선원 조합 본관 옆으로, 오크통 파고라와 빨랫줄이 걸린 부두 널판 평지붕 식당이 이어진 선원 대숙소.",
        "cat": "harbour",
        "interior": ["inn", "tavern", "great_hall"],
        "tags": [
            *CAT71_COMMON_TAGS,
            "선원조합", "선원숙소", "항해사여관", "해원회관", "선원주점", "하숙집", "여관", "주점", "대강당",
            "sailors-union", "seamen-home", "boarding-hall", "mariners-inn", "crew-quarters", "inn", "tavern", "great-hall",
        ],
        "width": 14,
        "height": 9,
        "stamps": [
            # --- Recessed Right 6w Timber-Deck Mess & Pergola Wing (`x=8..13, y=1..7`, baseline `y=7`!) ---
            *_flat_parapet_deck(8, 2, 6, 2, timber_tiles, west_parapet=False),
            {"part": "c46_roof_barrel_pergola_3x2", "x": 9, "y": 1},
            {"part": "c13_roof_laundry_2x1", "x": 12, "y": 3},
            {
                "macro": "band_span",
                "x": 8, "y": 5, "w": 6,
                "left": "tc_band_oak_m",
                "mids": ["tc_band_oak_m"],
                "right": "tc_band_oak_r",
            },
            {"part": "c46_addon_veranda_lights_3x1", "x": 9, "y": 5},
            {
                "macro": "wall_span",
                "x": 8, "y": 6, "w": 6,
                "left": "tc_wall_stone1f_mA",
                "mids": ["tc_wall_stone1f_mB", "tc_wall_stone1f_mA"],
                "right": "tc_wall_stone1f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 4},
            {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 6},
            {"part": "c03_win_warm_hearth_2w", "x": 9, "y": 6},
            {"part": "c46_addon_cellar_kegs_2x2", "x": 12, "y": 6},
            {"part": "c03_addon_tavern_table_2x1", "x": 9, "y": 8},
            {"part": "c48_addon_hawser_bollard_2x1", "x": 11, "y": 8},

            # --- Forward Left 8w Grand Slate-Gable Sailors' Lodge (`x=0..7, y=0..8`, baseline `y=8`!) ---
            {
                "macro": "ridge_span",
                "x": 0, "y": 1, "w": 8,
                "left": "sl_roof_hip_l",
                "mids": ["sl_roof_hip_mA", "sl_roof_hip_mB"],
                "right": "sl_roof_hip_r",
            },
            {"part": "ci_chimney_hearth_2x2", "x": 0, "y": 0},
            {"part": "c03_gable_slate_grand_6x4", "x": 1, "y": 0},
            {
                "macro": "wall_span",
                "x": 0, "y": 4, "w": 8,
                "left": "tc_wall_timber2f_l",
                "mids": ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB"],
                "right": "tc_wall_timber2f_r",
            },
            {"part": "tc_win_flowerbox_lit_2w", "x": 1, "y": 4},
            {"part": "tc_win_twin_post_lit_2w", "x": 4, "y": 4},
            {"part": "c06_win_porthole_1w", "x": 6, "y": 4},
            {"part": "c03_balcony_oak_4x1", "x": 2, "y": 5},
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
            {"part": "c03_sign_inn_bed_1x1", "x": 0, "y": 7},
            {"part": "c03_win_warm_hearth_2w", "x": 1, "y": 7},
            {"part": "cavity_double_2x2", "x": 3, "y": 7},
            {"part": "c35_sign_smuggler_wheel_1x1", "x": 5, "y": 7},
            {"part": "tc_win_leaded_tavern_2w", "x": 6, "y": 7},
        ],
        "doorEvents": [_double_door(3, 7)],
    })

    # =========================================================================
    # 14. `c71_naval_cannon_anchor_foundry` — 해군 함포·대형 닻 주물 제철소
    #     Naval Cannon & Anchor Foundry (`15x9`, large, 1 door)
    #     - Recessed Left 6w Twin-Arm Crane Proofing & Anvil Yard (`x=0..5, y=0..7`)
    #     - Forward Right 9w Blast-Furnace Brick & Basalt Foundry Hall (`x=6..14, y=0..8`)
    # =========================================================================
    buildings.append({
        "id": "c71_naval_cannon_anchor_foundry",
        "name": "해군 함포·대형 닻 주물 제철소",
        "enName": "Naval Cannon & Anchor Foundry",
        "description": "쌍둥이 고로 굴뚝과 톱니 채광창·시뻘건 단조 화덕이 가동되는 주철 제철 본동 옆으로, 양팔 하역 크레인이 청동 함포 포신과 대형 닻을 들어 올리는 해군 병기 주물창.",
        "cat": "harbour",
        "interior": ["smithy", "workshop", "warehouse"],
        "tags": [
            *CAT71_COMMON_TAGS,
            "함포주조소", "닻제철소", "해군병기창", "주물공장", "용광로", "대포공방", "대장간", "공방", "창고",
            "cannon-foundry", "anchor-works", "naval-arsenal", "ironworks", "blast-furnace", "smithy", "workshop", "warehouse",
        ],
        "width": 15,
        "height": 9,
        "stamps": [
            # --- Recessed Left 6w Crane Proofing & Anvil Wing (`x=0..5, y=0..7`, baseline `y=7`!) ---
            *_flat_parapet_deck(0, 2, 6, 2, basalt_tiles, east_parapet=False),
            {"part": "c71_addon_twin_dock_crane_3x3", "x": 1, "y": 0},
            *_slate_eave_span(0, 5, 6, right_cap=False),
            {
                "macro": "wall_span",
                "x": 0, "y": 6, "w": 6,
                "left": "cf_wall_basalt_pl",
                "mids": ["cf_wall_basalt_pmA", "cf_wall_basalt_pmB"],
                "right": "cf_wall_basalt_pmA",
            },
            {"part": "c12_ao_seam_left_1x3", "x": 5, "y": 3},
            {"part": "c12_ao_seam_left_1x3", "x": 5, "y": 5},
            {"part": "c04_addon_anvil_forge_2x2", "x": 1, "y": 6},
            {"part": "c34_win_culverin_embrasure_2x2", "x": 3, "y": 6},
            {"part": "c34_addon_cannonballs_powder_2x1", "x": 0, "y": 8},
            {"part": "c35_addon_anchor_chain_2x1", "x": 2, "y": 8},
            {"part": "c48_addon_hawser_bollard_2x1", "x": 4, "y": 8},

            # --- Forward Right 9w Blast-Furnace Naval Foundry (`x=6..14, y=0..8`, baseline `y=8`!) ---
            *_flat_parapet_deck(6, 1, 9, 2, foundry_tiles),
            {"part": "cg_chimney_blast_furnace", "x": 7, "y": 0},
            {"part": "c16_roof_sawtooth_2x1", "x": 9, "y": 2},
            {"part": "c16_roof_gear_vent_2x2", "x": 10, "y": 1},
            {"part": "c04_chimney_smokestack_2x2", "x": 12, "y": 0},
            {
                "macro": "wall_span",
                "x": 6, "y": 4, "w": 9,
                "left": "bg_wall_brick2f_l",
                "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
                "right": "bg_wall_brick2f_r",
            },
            {"part": "c47_win_glass_furnace_2w", "x": 7, "y": 4},
            {"part": "c06_win_porthole_1w", "x": 10, "y": 4},
            {"part": "c47_win_glass_furnace_2w", "x": 12, "y": 4},
            {
                "macro": "band_span",
                "x": 6, "y": 6, "w": 9,
                "left": "bg_band_l",
                "mids": ["bg_band_m"],
                "right": "bg_band_r",
            },
            {
                "macro": "wall_span",
                "x": 6, "y": 7, "w": 9,
                "left": "cf_wall_basalt_pl",
                "mids": ["cf_wall_basalt_pmA", "cf_wall_basalt_pmB"],
                "right": "cf_wall_basalt_pr",
            },
            {"part": "tc_arcade_forge_bay", "x": 7, "y": 7},
            {"part": "cavity_arch_2x2", "x": 11, "y": 7},
            {"part": "c04_sign_smithy_1x1", "x": 13, "y": 7},
            {"part": "addon_lantern_lit", "x": 14, "y": 7},
        ],
        "doorEvents": [_arch_iron_door(11, 7)],
    })

    # =========================================================================
    # 15. `c71_coastal_quarantine_hospital` — 해안 검역소·해양 구호 병원
    #     Coastal Quarantine & Port Hospital (`15x9`, large, 1 door)
    #     - Forward Left 9w Sunlit Whitewashed Lazaretto Ward (`x=0..8, y=0..8`)
    #     - Recessed Right 6w Cloistered Sun-Cure & Medicinal Herb Wing (`x=9..14, y=2..7`)
    # =========================================================================
    buildings.append({
        "id": "c71_coastal_quarantine_hospital",
        "name": "해안 검역소·해양 구호 병원",
        "enName": "Coastal Quarantine & Port Hospital",
        "description": "바닷바람이 통하는 푸른 덧창과 적십자 구호기·녹색 채광창을 갖춘 순백회 해양 병원 본관 옆으로, 약초 건조 옥상과 아치 회랑 요양실이 단차진 항만 검역 구호원.",
        "cat": "harbour",
        "interior": ["waiting_room", "study", "inn"],
        "tags": [
            *CAT71_COMMON_TAGS,
            "검역소", "해양병원", "항만진료소", "선원요양원", "구호병원", "라자레토", "대합실", "서재", "여관",
            "quarantine-station", "port-hospital", "lazaretto", "marine-infirmary", "clinic", "waiting-room", "study", "inn",
        ],
        "width": 15,
        "height": 9,
        "stamps": [
            # --- Recessed Right 6w Cloistered Sun-Ward & Herb Wing (`x=9..14, y=2..7`, baseline `y=7`!) ---
            *_marble_parapet_deck(9, 2, 6, 2, whitewash_tiles, west_parapet=False),
            {"part": "c17_roof_herb_drying_2x1", "x": 10, "y": 3},
            {"part": "c13_roof_potted_herbs_2x1", "x": 12, "y": 3},
            {
                "macro": "band_span",
                "x": 9, "y": 5, "w": 6,
                "left": "sl_band_cornice_m",
                "mids": ["sl_band_cornice_m"],
                "right": "sl_band_cornice_r",
            },
            {
                "macro": "wall_span",
                "x": 9, "y": 6, "w": 6,
                "left": "ci_wall_plaster1f_mA",
                "mids": ["ci_wall_plaster1f_mB", "ci_wall_plaster1f_mA"],
                "right": "ci_wall_plaster1f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 4},
            {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 6},
            {"part": "c55_arcade_cloister_bay_2x2", "x": 10, "y": 6},
            {"part": "c55_arcade_cloister_bay_2x2", "x": 12, "y": 6},
            {"part": "c05_addon_herb_planters_2x1", "x": 10, "y": 8},
            {"part": "c30_addon_wash_tubs_2x1", "x": 12, "y": 8},

            # --- Forward Left 9w Sunlit Whitewashed Lazaretto Ward (`x=0..8, y=0..8`, baseline `y=8`!) ---
            *_marble_parapet_deck(0, 1, 9, 2, whitewash_tiles),
            {"part": "mc_chimney_1x2", "x": 1, "y": 0},
            {"part": "c30_roof_school_belfry_2x2", "x": 3, "y": 0},
            {"part": "c14_roof_green_skylight_2x2", "x": 6, "y": 1},
            {
                "macro": "wall_span",
                "x": 0, "y": 4, "w": 9,
                "left": "ci_wall_plaster2f_l",
                "mids": ["ci_wall_plaster2f_mA", "ci_wall_plaster2f_mB"],
                "right": "ci_wall_plaster2f_r",
            },
            {"part": "c18_win_blue_shutter_2w", "x": 1, "y": 4},
            {"part": "c18_win_blue_shutter_2w", "x": 4, "y": 4},
            {"part": "c18_win_blue_shutter_2w", "x": 6, "y": 4},
            {
                "macro": "band_span",
                "x": 0, "y": 6, "w": 9,
                "left": "sl_band_cornice_l",
                "mids": ["sl_band_cornice_m"],
                "right": "sl_band_cornice_r",
            },
            {
                "macro": "wall_span",
                "x": 0, "y": 7, "w": 9,
                "left": "ci_wall_plaster1f_l",
                "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"],
                "right": "ci_wall_plaster1f_r",
            },
            {"part": "c56_banner_redcross_clinic_1x2", "x": 1, "y": 7},
            {"part": "c18_win_blue_shutter_2w", "x": 2, "y": 7},
            {"part": "cavity_double_2x2", "x": 4, "y": 7},
            {"part": "c30_sign_clinic_cross_1x1", "x": 6, "y": 7},
            {"part": "c56_banner_redcross_clinic_1x2", "x": 7, "y": 7},
        ],
        "doorEvents": [_double_door(4, 7)],
    })

    # =========================================================================
    # 16. `c71_deepwater_ferry_ticket_pavilion` — 심수항 도선 매표소·승선 파빌리온
    #     Deep-Water Ferry & Ticket Pavilion (`12x8`, large, 1 door)
    #     - Recessed Left 6w Breakwater Bollard Pier Gangway (`x=0..5, y=0..6`)
    #     - Forward Right 6w Striped-Finial Ticket Clock Pavilion (`x=6..11, y=0..7`)
    # =========================================================================
    buildings.append({
        "id": "c71_deepwater_ferry_ticket_pavilion",
        "name": "심수항 도선 매표소·승선 파빌리온",
        "enName": "Deep-Water Ferry & Ticket Pavilion",
        "description": "출항 시계와 코발트 차양 매표 창구를 갖춘 2층 파빌리온 옆으로, 방파제 볼라드 수문 아치와 수변 승선 계단·해무 종루가 단차진 심수항 쾌속 도선장.",
        "cat": "harbour",
        "interior": ["waiting_room", "shop"],
        "tags": [
            *CAT71_COMMON_TAGS,
            "도선매표소", "승선파빌리온", "쾌속선터미널", "나루터매표소", "수변계단", "대합실", "상점",
            "ferry-ticket", "boarding-pavilion", "deepwater-pier", "water-taxi", "waiting-room", "shop",
        ],
        "width": 12,
        "height": 8,
        "stamps": [
            # --- Recessed Left 6w Pier Gangway & Bollard Deck (`x=0..5, y=0..6`, baseline `y=6`!) ---
            *_flat_parapet_deck(0, 1, 6, 2, timber_tiles, east_parapet=False),
            {"part": "c35_cupola_fog_bell_2x2", "x": 1, "y": 0},
            {"part": "c18_roof_sail_skylight_3x1", "x": 3, "y": 2},
            {
                "macro": "band_span",
                "x": 0, "y": 4, "w": 6,
                "left": "tc_band_oak_l",
                "mids": ["tc_band_oak_m"],
                "right": "tc_band_oak_m",
            },
            {
                "macro": "wall_span",
                "x": 0, "y": 5, "w": 6,
                "left": "ge_wall_plinth_l",
                "mids": ["ge_wall_plinth_m"],
                "right": "ge_wall_plinth_m",
            },
            {"part": "c12_ao_seam_left_1x3", "x": 5, "y": 2},
            {"part": "c12_ao_seam_left_1x3", "x": 5, "y": 4},
            {"part": "c71_wall_breakwater_bollard_arch_2x2", "x": 1, "y": 5},
            {"part": "tc2_win_guild_arch_2w", "x": 3, "y": 5},
            {"part": "c49_canal_water_steps_2x1", "x": 0, "y": 7},
            {"part": "c22_addon_ferry_oars_2x1", "x": 2, "y": 7},
            {"part": "c48_addon_hawser_bollard_2x1", "x": 4, "y": 7},

            # --- Forward Right 6w Ticket & Clock Pavilion (`x=6..11, y=0..7`, baseline `y=7`!) ---
            {
                "macro": "ridge_span",
                "x": 6, "y": 0, "w": 6,
                "left": "sl_roof_hip_l",
                "mids": ["sl_roof_hip_mA", "sl_roof_hip_mB"],
                "right": "sl_roof_hip_r",
            },
            {"part": "c48_cupola_marine_beacon_2x2", "x": 8, "y": 0},
            {
                "macro": "wall_span",
                "x": 6, "y": 3, "w": 6,
                "left": "ci_wall_plaster2f_l",
                "mids": ["ci_wall_plaster2f_mA", "ci_wall_plaster2f_mB"],
                "right": "ci_wall_plaster2f_r",
            },
            {"part": "c06_win_porthole_1w", "x": 7, "y": 3},
            {"part": "c07_clockface_2x2", "x": 8, "y": 3},
            {"part": "c06_win_porthole_1w", "x": 10, "y": 3},
            {
                "macro": "band_span",
                "x": 6, "y": 5, "w": 6,
                "left": "sl_band_cornice_l",
                "mids": ["sl_band_cornice_m"],
                "right": "sl_band_cornice_r",
            },
            {"part": "c39_addon_awning_cobalt_3x1", "x": 6, "y": 5},
            {
                "macro": "wall_span",
                "x": 6, "y": 6, "w": 6,
                "left": "ci_wall_plaster1f_l",
                "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"],
                "right": "ci_wall_plaster1f_r",
            },
            {"part": "c62_win_ticket_booth_2w", "x": 7, "y": 6},
            {"part": "cavity_double_2x2", "x": 9, "y": 6},
            {"part": "c23_sign_ferry_boat_1x1", "x": 11, "y": 6},
        ],
        "doorEvents": [_double_door(9, 6)],
    })

    # =========================================================================
    # 17. `c71_port_icehouse_cold_depot` — 항만 빙고(氷庫)·수산 냉장 보급창
    #     Port Ice-House & Cold Storage Depot (`13x9`, large, 1 door)
    #     - Forward Left 8w Thick Ashlar & Insulated Turf-Deck Ice Vault (`x=0..7, y=0..8`)
    #     - Recessed Right 5w Crushed-Ice Chute & Fish Packing Shed (`x=8..12, y=1..7`)
    # =========================================================================
    buildings.append({
        "id": "c71_port_icehouse_cold_depot",
        "name": "항만 빙고(氷庫)·수산 냉장 보급창",
        "enName": "Port Ice-House & Cold Storage Depot",
        "description": "겨울 얼음 블록이 녹지 않도록 두꺼운 절석 벽체와 잔디 단열 평지붕으로 마감한 항만 대형 빙고(氷庫) 옆으로, 쇄빙 급수탑과 얼음 생선 진열 좌대가 이어진 수산 냉장 보급창.",
        "cat": "harbour",
        "interior": ["warehouse", "shop"],
        "tags": [
            *CAT71_COMMON_TAGS,
            "항만빙고", "얼음창고", "냉장보급창", "수산냉동고", "쇄빙소", "단열창고", "창고", "상점",
            "ice-house", "cold-storage", "ice-depot", "fish-chiller", "turf-vault", "warehouse", "shop",
        ],
        "width": 13,
        "height": 9,
        "stamps": [
            # --- Recessed Right 5w Ice-Crushing & Packing Shed (`x=8..12, y=0..6`, baseline `y=6` = -2 tiles N!) ---
            *_flat_parapet_deck(8, 1, 5, 2, slate_tiles, west_parapet=False),
            {"part": "c13_roof_water_tank_1x2", "x": 10, "y": 0},
            *_slate_eave_span(8, 4, 5, right_cap=True),
            {
                "macro": "wall_span",
                "x": 8, "y": 5, "w": 5,
                "left": "sl_wall_plinth_m",
                "mids": ["sl_wall_plinth_m"],
                "right": "sl_wall_plinth_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 3},
            {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 5},
            {"part": "c06_win_porthole_1w", "x": 9, "y": 5},
            {"part": "c06_win_porthole_1w", "x": 11, "y": 5},
            {"part": "c48_addon_fish_ice_stall_3x2", "x": 8, "y": 7},
            {"part": "c48_addon_lobster_traps_2x2", "x": 11, "y": 7},

            # --- Forward Left 8w Thick-Walled Turf-Insulated Ice Vault (`x=0..7, y=0..8`, baseline `y=8`!) ---
            *_flat_parapet_deck(0, 1, 8, 2, turf_tiles),
            {"part": "c15_roof_steam_vent_1x2", "x": 2, "y": 0},
            {"part": "c12_roof_cargo_hoist_2x2", "x": 5, "y": 0},
            {
                "macro": "wall_span",
                "x": 0, "y": 4, "w": 8,
                "left": "sl_wall_ashlar_l",
                "mids": ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"],
                "right": "sl_wall_ashlar_r",
            },
            {"part": "tw_win_arrow_slit_1w", "x": 1, "y": 4},
            {"part": "c52_win_hatch_doors_2w", "x": 3, "y": 4},
            {"part": "tw_win_arrow_slit_1w", "x": 6, "y": 4},
            *_slate_eave_span(0, 6, 8, right_cap=True),
            {
                "macro": "wall_span",
                "x": 0, "y": 7, "w": 8,
                "left": "rm_wall_rustic1f_l",
                "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
                "right": "rm_wall_rustic1f_r",
            },
            {"part": "mc_win_cellar_grate_1w", "x": 1, "y": 7},
            {"part": "cavity_arch_2x2", "x": 3, "y": 7},
            {"part": "c06_sign_fish_1x1", "x": 5, "y": 7},
            {"part": "mc_win_cellar_grate_1w", "x": 6, "y": 7},
        ],
        "doorEvents": [_arch_iron_door(3, 7)],
    })

    # =========================================================================
    # 18. `c71_admiralty_hydrography_chart_hall` — 해군 수로국·해도 편찬 천문관
    #     Admiralty Hydrography & Chart Hall (`14x10`, large, 1 door)
    #     - Forward Left 6w Brass-Astrolabe Meridian Observatory (`x=0..5, y=0..9`)
    #     - Recessed Right 8w Clerestory Sea-Chart Drafting Hall (`x=6..13, y=1..8`)
    # =========================================================================
    buildings.append({
        "id": "c71_admiralty_hydrography_chart_hall",
        "name": "해군 수로국·해도 편찬 천문관",
        "enName": "Admiralty Hydrography & Chart Hall",
        "description": "회전식 황동 혼천의 천문 돔과 성도 스테인드글라스를 갖춘 본초 자오선 관측동 옆으로, 유리 채광창 해도 제도실과 해시계 벽면이 단차진 왕립 해군 수로국.",
        "cat": "harbour",
        "interior": ["study", "great_hall", "waiting_room"],
        "tags": [
            *CAT71_COMMON_TAGS,
            "수로국", "해도편찬관", "해양천문대", "자오선관측소", "지도제작소", "항해지도", "서재", "대강당", "대합실",
            "hydrography", "chart-hall", "naval-observatory", "cartography", "meridian-dome", "study", "great-hall", "waiting-room",
        ],
        "width": 14,
        "height": 10,
        "stamps": [
            # --- Recessed Right 8w North-Light Chart Drafting Wing (`x=6..13, y=1..8`, baseline `y=8`!) ---
            *_marble_parapet_deck(6, 2, 8, 2, copper_tiles, west_parapet=False),
            {"part": "c17_roof_glass_lantern_3x2", "x": 7, "y": 1},
            {"part": "c17_roof_brass_telescope_2x2", "x": 11, "y": 1},
            {
                "macro": "wall_span",
                "x": 6, "y": 5, "w": 8,
                "left": "rd_clerestory_wall_mA",
                "mids": ["rd_clerestory_wall_mB", "rd_clerestory_wall_mA"],
                "right": "rd_clerestory_wall_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 5},
            {"part": "rd_win_clerestory_lantern_2w", "x": 7, "y": 5},
            {"part": "rd_win_clerestory_lantern_2w", "x": 10, "y": 5},
            {
                "macro": "wall_span",
                "x": 6, "y": 7, "w": 8,
                "left": "sl_wall_ashlar_mA",
                "mids": ["sl_wall_ashlar_mB", "sl_wall_ashlar_mA"],
                "right": "sl_wall_ashlar_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 7},
            {"part": "c02_win_book_display_2w", "x": 7, "y": 7},
            {"part": "sl_win_ashlar_lit_2w", "x": 10, "y": 7},
            {"part": "c53_sign_coastal_sundial_2x2", "x": 12, "y": 7},
            {"part": "c08_addon_marble_balustrade_2x1", "x": 7, "y": 9},
            {"part": "c35_addon_rolled_sails_3x1", "x": 9, "y": 9},

            # --- Forward Left 6w Brass-Astrolabe Meridian Observatory (`x=0..5, y=0..9`, baseline `y=9`!) ---
            *_marble_parapet_deck(0, 2, 6, 2, marble_tiles),
            {"part": "c57_dome_brass_astrolabe_4x3", "x": 1, "y": 0},
            {
                "macro": "wall_span",
                "x": 0, "y": 5, "w": 6,
                "left": "rm_wall_marble2f_l",
                "mids": ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"],
                "right": "rm_wall_marble2f_r",
            },
            {"part": "c36_win_starchart_stained_2w", "x": 1, "y": 5},
            {"part": "c36_win_starchart_stained_2w", "x": 3, "y": 5},
            {
                "macro": "band_span",
                "x": 0, "y": 7, "w": 6,
                "left": "rm_band_l",
                "mids": ["rm_band_m"],
                "right": "rm_band_r",
            },
            {
                "macro": "wall_span",
                "x": 0, "y": 8, "w": 6,
                "left": "rm_wall_rustic1f_l",
                "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
                "right": "rm_wall_rustic1f_r",
            },
            {"part": "c17_sign_compass_map_1x1", "x": 1, "y": 8},
            {"part": "rm_cavity_marble_2x2", "x": 2, "y": 8},
            {"part": "c17_sign_owl_book_1x1", "x": 4, "y": 8},
            {"part": "addon_lantern_lit", "x": 5, "y": 8},
        ],
        "doorEvents": [_arch_iron_door(2, 8, cavity="rm_cavity_marble_2x2")],
    })

    # =========================================================================
    # 19. `c71_grand_harbour_promenade_arcade` — 버들항 대해안 산책로 상설 아케이드
    #     Grand Harbour Promenade Arcade (`16x9`, large w/ 2 doors!)
    #     - Forward Left 6w Corner Clock & Luxury Merchants Pavilion (`x=0..5, y=0..8`, Door 1)
    #     - Recessed Right 10w Rooftop-Cafe Colonnaded Galleria (`x=6..15, y=1..7`, Door 2)
    # =========================================================================
    buildings.append({
        "id": "c71_grand_harbour_promenade_arcade",
        "name": "버들항 대해안 산책로 상설 아케이드",
        "enName": "Grand Harbour Promenade Arcade",
        "description": "동판 채광정과 베네치아풍 트레포일 창이 우아한 모퉁이 상관 본동과 루프탑 파라솔 카페·덩굴 파고라가 펼쳐진 해안 산책로 열주 아케이드가 두 개의 출입구로 이어진 복합 상업 회랑.",
        "cat": "harbour",
        "interior": ["shop", "tavern", "waiting_room"],
        "tags": [
            *CAT71_COMMON_TAGS,
            "해안산책로", "상설아케이드", "복합상가", "항구회랑", "루프탑카페", "갤러리아", "상점", "주점", "대합실",
            "promenade-arcade", "harbour-galleria", "waterfront-shops", "rooftop-cafe", "colonnade", "shop", "tavern", "waiting-room",
        ],
        "width": 16,
        "height": 9,
        "stamps": [
            # --- Recessed Right 10w Rooftop-Cafe Promenade Galleria (`x=6..15, y=1..7`, baseline `y=7`!) ---
            *_marble_parapet_deck(6, 2, 10, 2, marble_tiles, west_parapet=False),
            {"part": "c41_roof_cafe_umbrellas_3x2", "x": 7, "y": 1},
            {"part": "c41_roof_pergola_vines_3x2", "x": 11, "y": 1},
            {
                "macro": "band_span",
                "x": 6, "y": 5, "w": 10,
                "left": "sl_band_cornice_m",
                "mids": ["sl_band_cornice_m"],
                "right": "sl_band_cornice_r",
            },
            {"part": "c14_addon_striped_awning_3x1", "x": 7, "y": 5},
            {"part": "c39_addon_awning_cobalt_3x1", "x": 12, "y": 5},
            {
                "macro": "wall_span",
                "x": 6, "y": 6, "w": 10,
                "left": "sl_wall_plinth_m",
                "mids": ["sl_wall_plinth_m"],
                "right": "sl_wall_plinth_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 4},
            {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 6},
            {"part": "c39_arcade_alley_arch_2x2", "x": 7, "y": 6},
            {"part": "cavity_arch_2x2", "x": 10, "y": 6},
            {"part": "c02_win_jeweler_display_2w", "x": 12, "y": 6},
            {"part": "c14_sign_coffee_1x1", "x": 14, "y": 6},
            # Paved Promenade Walk (`x=6..15, y=8`, keeping `x=10..11` Door 2 walk-up clear!)
            *[
                {"part": "tc2_courtyard_floor_mA" if cx % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": 8}
                for cx in range(6, 16)
            ],
            {"part": "c14_addon_flower_stall_2x1", "x": 7, "y": 8},
            {"part": "c03_addon_tavern_table_2x1", "x": 13, "y": 8},

            # --- Forward Left 6w Corner Clock & Luxury Merchants Pavilion (`x=0..5, y=0..8`, baseline `y=8`!) ---
            *_marble_parapet_deck(0, 1, 6, 2, copper_tiles),
            {"part": "c41_crown_copper_lantern_3x2", "x": 1, "y": 0},
            {"part": "c24_iron_cresting_2x1", "x": 4, "y": 1},
            {
                "macro": "wall_span",
                "x": 0, "y": 4, "w": 6,
                "left": "rm_wall_marble2f_l",
                "mids": ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"],
                "right": "rm_wall_marble2f_r",
            },
            {"part": "c49_win_venetian_trefoil_loggia_2w", "x": 1, "y": 4},
            {"part": "c49_win_venetian_trefoil_loggia_2w", "x": 3, "y": 4},
            {"part": "c39_sign_corner_clock_1x2", "x": 0, "y": 5},
            {
                "macro": "band_span",
                "x": 0, "y": 6, "w": 6,
                "left": "rm_band_l",
                "mids": ["rm_band_m"],
                "right": "rm_band_r",
            },
            {"part": "c71_sign_insurance_ledger_2x1", "x": 2, "y": 6},
            {
                "macro": "wall_span",
                "x": 0, "y": 7, "w": 6,
                "left": "rm_wall_rustic1f_l",
                "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
                "right": "rm_wall_rustic1f_r",
            },
            {"part": "c45_win_perfume_display_2w", "x": 1, "y": 7},
            {"part": "cavity_double_2x2", "x": 3, "y": 7},
            {"part": "addon_lantern_lit", "x": 5, "y": 7},
        ],
        "doorEvents": [
            _double_door(3, 7),
            _arch_iron_door(10, 6),
        ],
    })

    # =========================================================================
    # 20. `c71_imperial_grand_port_citadel` — 제국 대항만 총독부·해상 교역 대성채
    #     Imperial Grand Port Citadel & Exchange (`16x11`, xlarge flagship, 1 door)
    #     - Monumental 16x11 Flagship with Strictly Disjoint Columns (`0..3`, `4..11`, `12..15`):
    #       Left Sea-Crane Bastion (`x=0..3, y=0..10`), Central Recessed Imperial Admiralty
    #       Donjon & Exchange (`x=4..11, y=0..9`), Right Signal-Clock Bastion (`x=12..15, y=0..10`)!
    # =========================================================================
    buildings.append({
        "id": "c71_imperial_grand_port_citadel",
        "name": "제국 대항만 총독부·해상 교역 대성채",
        "enName": "Imperial Grand Port Citadel & Exchange",
        "description": "해상 등명 큐폴라와 황금 닻 해군성 문장 페디먼트가 빛나는 3층 제국 총독부 중앙 본관 양옆으로, 양팔 하역 크레인 성벽 보루와 세마포어 시계탑 보루·방파제 수문 아치가 대칭으로 호위하는 16×11 대항만 중추 성채.",
        "cat": "harbour",
        "interior": ["great_hall", "guard_room", "warehouse", "study"],
        "tags": [
            *CAT71_COMMON_TAGS,
            "제국총독부", "대항만성채", "해상교역성채", "항만사령부", "황실해관", "플래그십", "대강당", "경비실", "창고", "서재",
            "imperial-citadel", "grand-port-citadel", "port-governor", "maritime-fortress", "flagship-exchange", "great-hall", "guard-room", "warehouse", "study",
        ],
        "width": 16,
        "height": 11,
        "stamps": [
            # --- Central Recessed 8w Imperial Admiralty Donjon & Exchange (`x=4..11, y=0..9`, baseline `y=9`!) ---
            *_marble_parapet_deck(4, 1, 8, 2, copper_tiles, west_parapet=False, east_parapet=False),
            {"part": "c48_cupola_marine_beacon_2x2", "x": 4, "y": 0},
            {"part": "c33_roof_banquet_lantern_4x2", "x": 6, "y": 0},
            {"part": "c48_cupola_marine_beacon_2x2", "x": 10, "y": 0},
            {
                "macro": "wall_span",
                "x": 4, "y": 4, "w": 8,
                "left": "rm_wall_marble2f_mA",
                "mids": ["rm_wall_marble2f_mB", "rm_wall_marble2f_mA"],
                "right": "rm_wall_marble2f_mB",
            },
            {"part": "c58_win_gilded_ballroom_2w", "x": 5, "y": 4},
            {"part": "rm_win_rose_oculus_2w", "x": 7, "y": 4},
            {"part": "c58_win_gilded_ballroom_2w", "x": 9, "y": 4},
            {
                "macro": "wall_span",
                "x": 4, "y": 6, "w": 8,
                "left": "sl_wall_ashlar_mA",
                "mids": ["sl_wall_ashlar_mB", "sl_wall_ashlar_mA"],
                "right": "sl_wall_ashlar_mB",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 5},
            {"part": "c12_ao_seam_left_1x3", "x": 11, "y": 4},
            {"part": "c33_banner_velvet_gold_1x2", "x": 5, "y": 6},
            {"part": "c71_crown_admiralty_crest_4x2", "x": 6, "y": 6},
            {"part": "c33_banner_velvet_gold_1x2", "x": 10, "y": 6},
            {
                "macro": "wall_span",
                "x": 4, "y": 8, "w": 8,
                "left": "rm_wall_rustic1f_mA",
                "mids": ["rm_wall_rustic1f_mB", "rm_wall_rustic1f_mA"],
                "right": "rm_wall_rustic1f_mB",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 8},
            {"part": "c12_ao_seam_left_1x3", "x": 11, "y": 7},
            {"part": "c71_sign_insurance_ledger_2x1", "x": 4, "y": 8},
            {"part": "ge_portico_col_1x2", "x": 6, "y": 8},
            {"part": "rm_cavity_marble_2x2", "x": 7, "y": 8},
            {"part": "ge_portico_col_1x2", "x": 9, "y": 8},
            {"part": "c18_sign_helm_1x1", "x": 10, "y": 8},
            # Imperial Paved Forecourt (`x=4..11, y=10`, keeping `x=6..9` walk-up open!)
            *[
                {"part": "tc2_courtyard_floor_mA" if cx % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": 10}
                for cx in range(4, 12)
            ],
            {"part": "c35_addon_anchor_chain_2x1", "x": 4, "y": 10},
            {"part": "c58_addon_twin_marble_urns_2x1", "x": 10, "y": 10},

            # --- Left Forward 4w Fortified Sea-Crane Bastion (`x=0..3, y=0..10`, baseline `y=10`!) ---
            *_crenellated_flat_deck(0, 2, 4, 2, "granite", seawall_granite_tiles),
            {"part": "c71_addon_twin_dock_crane_3x3", "x": 0, "y": 0},
            {"part": "c21_roof_flagpole_1x2", "x": 3, "y": 1},
            {
                "macro": "wall_span",
                "x": 0, "y": 5, "w": 4,
                "left": "cf_wall_granite_l",
                "mids": ["cf_wall_granite_mA", "cf_wall_granite_mB"],
                "right": "cf_wall_granite_r",
            },
            {"part": "cf_win_granite_2w", "x": 1, "y": 5},
            {
                "macro": "wall_span",
                "x": 0, "y": 7, "w": 4,
                "left": "cf_wall_granite_l",
                "mids": ["cf_wall_granite_mB", "cf_wall_granite_mA"],
                "right": "cf_wall_granite_r",
            },
            {"part": "c34_win_bastion_slits_2x2", "x": 1, "y": 7},
            {
                "macro": "wall_span",
                "x": 0, "y": 9, "w": 4,
                "left": "cf_wall_granite_pl",
                "mids": ["cf_wall_granite_pmA", "cf_wall_granite_pmB"],
                "right": "cf_wall_granite_pr",
            },
            {"part": "c71_wall_breakwater_bollard_arch_2x2", "x": 1, "y": 9},

            # --- Right Forward 4w Fortified Signal-Clock Bastion (`x=12..15, y=0..10`, baseline `y=10`!) ---
            *_crenellated_flat_deck(12, 2, 4, 2, "granite", seawall_granite_tiles),
            {"part": "c48_roof_semaphore_mast_2x2", "x": 13, "y": 1},
            {"part": "c21_roof_watch_brazier_1x1", "x": 12, "y": 3},
            {
                "macro": "wall_span",
                "x": 12, "y": 5, "w": 4,
                "left": "cf_wall_granite_l",
                "mids": ["cf_wall_granite_mA", "cf_wall_granite_mB"],
                "right": "cf_wall_granite_r",
            },
            {"part": "c07_clockface_2x2", "x": 13, "y": 5},
            {
                "macro": "wall_span",
                "x": 12, "y": 7, "w": 4,
                "left": "cf_wall_granite_l",
                "mids": ["cf_wall_granite_mB", "cf_wall_granite_mA"],
                "right": "cf_wall_granite_r",
            },
            {"part": "c34_win_bastion_slits_2x2", "x": 13, "y": 7},
            {
                "macro": "wall_span",
                "x": 12, "y": 9, "w": 4,
                "left": "cf_wall_granite_pl",
                "mids": ["cf_wall_granite_pmA", "cf_wall_granite_pmB"],
                "right": "cf_wall_granite_pr",
            },
            {"part": "c71_wall_breakwater_bollard_arch_2x2", "x": 13, "y": 9},
        ],
        "doorEvents": [_arch_iron_door(7, 8, cavity="rm_cavity_marble_2x2")],
    })

    assert len(buildings) == 20, f"Expected 20 buildings, got {len(buildings)}"
    seen_ids: set[str] = set()
    for b in buildings:
        bid = b["id"]
        assert bid.startswith("c71_") and bid not in seen_ids, f"Invalid/duplicate id: {bid}"
        seen_ids.add(bid)
        assert b["cat"] in ("harbour", "castle"), f"{bid}: invalid cat {b['cat']}"
        bad_int = set(b["interior"]) - ALLOWED_INTERIORS
        assert not bad_int, f"{bid}: disallowed interior kinds {bad_int}"
    return buildings


def main() -> None:
    new_parts = author_c71_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])
    buildings = build_20_grand_harbour_buildings()
    pack_doc = emit_pack_outputs(
        PACK_SLUG,
        PACK_TITLE,
        OUT_DIR,
        buildings,
        lib,
        featured_gif_index=2,  # 03. Fresnel-Lantern Island Lighthouse Keep (dual animated doors!)
    )
    summary_rows = [
        f"  - {b['id']:40s} {b['width']:2d}x{b['height']:2d}  tier={b['tier']:6s}  doors={len(b['doorEvents'])}  dual={b['dualCells']:2d}  pdiff={b['pixelDiff']}"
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
