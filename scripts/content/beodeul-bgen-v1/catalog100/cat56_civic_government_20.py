#!/usr/bin/env python3
"""Category 56 (`cat56_civic_government_20` — 관청·법원·은행·우체국·소방서·학교·병원 20종) Builder.

Built strictly to the `building-gen-v2` 2-Layer Modular Architecture & Spatial Depth Laws (SD1~SD5):
  - SD1: Mandatory ±1~2 tile baseline depth offsets across all 20 civic buildings + vertical AO seams.
  - SD2: Unified roof palette cohesion & strict horizontal/vertical window grid alignment (`overlap == 0`).
  - SD3: True 3/4 orthographic volume on firewatch hose-belfry, domes, skylights, pediments & kiosks.
  - SD4: Crisp `#026` stepped flat roofs (`deck_rows >= 2` => >= 23px visible 3/4 roof deck!) balanced with
         Flemish stepped gables, classical hipped slate/marble roofs, U-courtyards & glass conservatories.
  - SD5: True 2-layer separation (`pv=0`, `av=0`, `#000000=0px`, `pixelDiff=0`), hero-scale `24x32`
         animated doors, and rich Korean+English assistant tags (`cat: "town" | "castle"`).

Authors 6 brand-new verified 16px signature parts (`c56_*`) via `save_verified_part`:
  1. `c56_sign_postal_letterbox_1x2`    — Royal crimson cast-iron letterbox & brass post-horn shield (`1x2`)
  2. `c56_crown_fire_hose_tower_3x3`    — True-3/4 civic firewatch bell & hanging canvas-hose tower crown (`3x3`)
  3. `c56_crown_coin_mint_pediment_4x2` — Classical marble & gilded coin-bullion treasury pediment (`4x2`)
  4. `c56_addon_civic_notice_kiosk_2x2` — Octagonal copper-domed municipal decree & tax notice kiosk (`2x2`)
  5. `c56_banner_redcross_clinic_1x2`   — Sunlit ivory & crimson-cross municipal hospital hanging banner (`1x2`)
  6. `c56_win_bank_vault_arch_2w`       — Rusticated granite & marble iron-barred treasury vault window (`2x2`)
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

from building_gen.assemble import _expand_macro  # noqa: E402
from building_gen.catalog100_lib import (  # noqa: E402
    BGEN_ROOT,
    UnifiedPartLibrary,
    emit_pack_outputs,
    pal_color,
    save_verified_part,
)
from building_gen.combinator import LayeredTileAtlas  # noqa: E402

PACK_SLUG = "cat56_civic_government_20"
PACK_TITLE = "Civic Government, Courts, Banks, Schools & Clinics 20"
OUT_DIR = BGEN_ROOT / "catalog100" / PACK_SLUG
PARTS_DIR = OUT_DIR / "parts"

# =============================================================================
# Locked 91-Color Beodeul City Palette Tokens (`beodeul-city.json`, #000000=0px)
# =============================================================================

# Deep Slate / Wrought Iron / Granite Neutrals
C_NAVY0 = pal_color("#071528")
C_INDIGO_DK = pal_color("#201e45")
C_SLATE_DK = pal_color("#212d42")
C_INDIGO_MD = pal_color("#2e2b66")
C_BLUE_LIT = pal_color("#524cb1")
C_BLUE_HI = pal_color("#5650b5")
C_LAVENDER = pal_color("#cbc6e5")

C_IRON0 = pal_color("#262729")
C_IRON1 = pal_color("#37383c")
C_IRON2 = pal_color("#4b4b52")
C_SLATE_MD = pal_color("#5a5b62")
C_PATINA_DK = pal_color("#374243")
C_PATINA_MD = pal_color("#5b6667")
C_GREY_SH = pal_color("#777579")
C_SLATE_LT = pal_color("#797a84")
C_STONE_MID = pal_color("#929391")
C_MORTAR = pal_color("#929491")
C_STONE_LT = pal_color("#a8aaa7")
C_ASHLAR_A = pal_color("#c4c6c3")
C_LIMESTONE = pal_color("#d9d2be")
C_ALABASTER = pal_color("#dee0dd")
C_WHITE = pal_color("#f7fdff")

# Sunlit Marble / Sandstone / Cream Plaster Ramp
C_PL_SHD = pal_color("#867972")
C_PL_WARM_SH = pal_color("#9a8c81")
C_PL_MID = pal_color("#ad9d94")
C_PL_WARM = pal_color("#c8b5a8")
C_MARBLE_A = pal_color("#e5d4c3")
C_MARBLE_B = pal_color("#ebd5c5")
C_MARBLE_LT = pal_color("#f0d9c9")
C_MARBLE_HI = pal_color("#f4ddcc")

# Gold / Brass / Seasoned Oak / Terracotta Ramp
C_GOLD_HI = pal_color("#f0df97")
C_GOLD = pal_color("#fbc10d")
C_BRASS = pal_color("#c69250")
C_AMBER = pal_color("#c97a33")
C_OCHRE = pal_color("#ae6930")
C_BRONZE = pal_color("#ad793e")
C_BRONZE_SH = pal_color("#885a26")
C_CLAY = pal_color("#b85530")
C_WOOD0 = pal_color("#1e150a")
C_WOOD1 = pal_color("#22150c")
C_WOOD2 = pal_color("#312210")
C_WOOD3 = pal_color("#452a17")
C_WOOD4 = pal_color("#653f23")
C_WOOD5 = pal_color("#744c2a")

# Civic Crimson / Scarlet / Burgundy Accents
C_BRICK_OUT = pal_color("#341826")
C_RED_DK = pal_color("#502120")
C_RED_MD = pal_color("#793130")
C_RED_BR = pal_color("#863736")
C_RED_LT = pal_color("#923b3a")
C_CRIMSON = pal_color("#a40100")

# Verdigris Copper / Herbal Emerald Greens
C_GRN0 = pal_color("#3f723e")
C_GRN1 = pal_color("#618c3b")
C_GRN2 = pal_color("#6e9943")
C_GRN3 = pal_color("#729c44")
C_GRN4 = pal_color("#84ab52")
C_GRN_HI = pal_color("#8bb14e")
C_TEAL_HI = pal_color("#3fa2ae")

CANONICAL_INTERIORS = {
    "great_hall",
    "waiting_room",
    "study",
    "library",
    "classroom",
    "apothecary",
    "guard_room",
    "barracks",
    "jail",
    "workshop",
    "house",
}

COMMON_CIVIC_TAGS = [
    "버들항",
    "관청",
    "공공기관",
    "시립",
    "행정",
    "단차",
    "공간감",
    "beodeul",
    "civic",
    "municipal",
    "government",
    "public-building",
]


class PixelCanvas:
    """Deterministic 16px-grid RGBA pixel canvas with strict 2-layer overlay verification."""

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
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            for x in range(min(x0, x1), max(x0, x1) + 1):
                self.px(x, y, col)

    def to_overlay_image(self) -> Image.Image:
        for ty in range(self.ht):
            for tx in range(self.wt):
                sub = self.arr[ty * 16 : (ty + 1) * 16, tx * 16 : (tx + 1) * 16, 3]
                assert not bool((sub == 255).all()), (
                    f"Overlay sub-cell ({tx},{ty}) is 100% opaque; must keep transparent pixels for 2-layer upper"
                )
        return Image.fromarray(self.arr, mode="RGBA")


# =============================================================================
# PART A — AUTHOR 6 SIGNATURE CIVIC / MUNICIPAL 16px PARTS (`c56_*`)
# =============================================================================


def make_c56_sign_postal_letterbox_1x2() -> Image.Image:
    """`c56_sign_postal_letterbox_1x2` (`1x2`, `16x32`):
    Upper cell: Wrought-iron bracket holding a royal navy & coiled brass post-horn shield.
    Lower cell: Cast-iron crimson pillar letterbox with brass mail slot & peeking white letter!
    """
    cv = PixelCanvas(1, 2)

    # --- Upper Cell (`y=1..14`): Hanging Brass Post-Horn Municipal Plaque ---
    cv.vline(1, 1, 6, C_IRON0)
    cv.hline(1, 13, 1, C_IRON0)
    cv.hline(2, 12, 2, C_IRON2)
    cv.px(14, 1, C_GOLD_HI)
    cv.px(14, 2, C_GOLD)
    cv.px(5, 3, C_IRON1)
    cv.px(11, 3, C_IRON1)

    # Gilded shield rim (`x=3..13, y=4..13`) + royal indigo enamel field
    cv.rect(3, 4, 13, 12, C_GOLD)
    cv.hline(4, 12, 13, C_BRONZE_SH)
    cv.hline(3, 12, 4, C_GOLD_HI)
    cv.vline(3, 4, 11, C_GOLD_HI)
    cv.vline(13, 5, 12, C_BRONZE_SH)
    cv.vline(14, 5, 13, C_IRON0)
    cv.rect(4, 5, 12, 12, C_INDIGO_DK)
    cv.rect(4, 5, 11, 11, C_INDIGO_MD)

    # Crisp coiled brass post-horn + winged envelope highlight
    cv.vline(5, 7, 10, C_WHITE)      # flared bell rim
    cv.vline(6, 8, 9, C_GOLD)
    cv.hline(7, 9, 6, C_GOLD_HI)     # top horn loop
    cv.hline(7, 9, 10, C_BRASS)      # bottom horn loop
    cv.vline(7, 7, 9, C_GOLD)
    cv.vline(10, 7, 9, C_GOLD)
    cv.px(8, 8, C_INDIGO_DK)         # hollow horn center
    cv.px(9, 8, C_INDIGO_DK)
    cv.px(11, 7, C_GOLD_HI)          # mouthpiece
    cv.px(12, 6, C_WHITE)
    cv.px(8, 11, C_CRIMSON)          # crimson cord tassel
    cv.px(9, 11, C_GOLD)

    # --- Lower Cell (`y=16..30`): Royal Red Cast-Iron Municipal Letterbox ---
    # Domed cast-iron crown cap (`x=4..12, y=16..18`)
    cv.hline(6, 10, 16, C_GOLD_HI)   # brass acorn finial
    cv.hline(4, 12, 17, C_RED_LT)
    cv.hline(3, 13, 18, C_CRIMSON)
    cv.px(3, 18, C_MARBLE_HI)        # crisp sunlit bevel
    cv.px(13, 18, C_RED_DK)
    cv.hline(3, 13, 19, C_IRON0)     # under-cap drip shadow

    # Cylindrical crimson pillar body (`x=4..12, y=20..28`)
    for py in range(20, 29):
        for px in range(4, 13):
            if px == 4:
                col = C_RED_LT
            elif px in (5, 6):
                col = C_CRIMSON
            elif px in (7, 8, 9):
                col = C_RED_BR
            elif px in (10, 11):
                col = C_RED_MD
            else:
                col = C_RED_DK
            cv.px(px, py, col)
    cv.vline(13, 19, 29, C_IRON0)

    # Brass mail-slot hood (`x=5..11, y=20..22`) + crisp white sealed letter peeking in!
    cv.hline(5, 11, 20, C_GOLD_HI)
    cv.hline(5, 11, 21, C_NAVY0)     # dark mail slot opening
    cv.hline(6, 9, 21, C_WHITE)      # white envelope corner tucked into slot!
    cv.px(8, 22, C_ALABASTER)
    cv.px(7, 22, C_CRIMSON)          # tiny wax seal on envelope

    # Collection-times ivory notice card + brass royal cypher (`x=6..10, y=24..27`)
    cv.rect(6, 24, 10, 26, C_MARBLE_HI)
    cv.hline(7, 9, 25, C_SLATE_MD)
    cv.px(10, 25, C_GOLD)            # brass door keyhole

    # Dark-iron pedestal plinth (`x=3..13, y=29..30`)
    cv.hline(3, 13, 29, C_IRON2)
    cv.px(3, 29, C_ASHLAR_A)
    cv.hline(3, 13, 30, C_IRON0)

    return cv.to_overlay_image()


def make_c56_crown_fire_hose_tower_3x3() -> Image.Image:
    """`c56_crown_fire_hose_tower_3x3` (`3x3`, `48x48`):
    True 3/4 Civic Firewatch Bell & Canvas Hose-Drying Tower Crown!
    Features a standing-seam crimson-slate 3/4 pavilion roof (`>=12px` sloped deck + flat copper cap
    + brass weathervane), open seasoned-oak timber belfry posts, gleaming bronze fire alarm bell,
    and vertical cream-canvas fire hoses drying on an iron rack over a dressed-stone rooftop curb.
    Every 16x16 sub-cell preserves transparent sky/air pixels (`to_overlay_image()`).
    """
    cv = PixelCanvas(3, 3)

    # 1. Brass Firewatch Flame-Vane Finial (`x=22..25, y=1..4`)
    cv.px(23, 1, C_WHITE)
    cv.px(24, 1, C_GOLD)
    cv.hline(21, 26, 2, C_GOLD_HI)   # directional weathervane arrow
    cv.px(26, 2, C_CRIMSON)
    cv.hline(23, 24, 3, C_GOLD)
    cv.hline(21, 26, 4, C_BRASS)

    # 2. True 3/4 Standing-Seam Crimson-Brick & Slate Pavilion Roof (`x=4..43, y=5..17`, 13px 3/4 deck!)
    # Flat oxidized-copper ridge deck (`x=12..35, y=5..7`)
    cv.hline(12, 35, 5, C_ASHLAR_A)
    cv.hline(12, 35, 6, C_PATINA_MD)
    cv.hline(22, 35, 6, C_PATINA_DK)
    cv.hline(11, 36, 7, C_GOLD_HI)   # brass ridge flashing band
    cv.hline(25, 36, 7, C_BRASS)

    # Sloped 3/4 crimson-terracotta & slate standing-seam roof deck (`y=8..15`, bevel ~8px)
    for ry in range(8, 16):
        grow = ry - 7  # 1..8
        x0 = max(4, 11 - grow)
        x1 = min(43, 36 + grow)
        for rx in range(x0, x1 + 1):
            if rx == x0:
                col = C_MARBLE_LT if ry <= 11 else C_CLAY
            elif rx == x1:
                col = C_BRICK_OUT
            elif (rx - 6) % 5 == 0:
                # Standing metal rib seam
                col = C_RED_DK if rx > 24 else C_RED_LT
            elif (rx - 6) % 5 == 1 and rx < 28:
                col = C_CLAY if ry <= 11 else C_RED_LT
            else:
                if rx < 18:
                    col = C_RED_LT if (rx + ry) % 3 != 0 else C_CLAY
                elif rx < 31:
                    col = C_RED_BR if (rx + ry) % 2 == 0 else C_RED_MD
                else:
                    col = C_RED_MD if (rx + ry) % 3 == 0 else C_RED_DK
            cv.px(rx, ry, col)

    # Crisp oak & brass eave fascia (`y=16`) + deep soffit shadow (`y=17`)
    cv.hline(4, 43, 16, C_GOLD_HI)
    cv.hline(24, 43, 16, C_BRASS)
    cv.px(43, 16, C_WOOD2)
    cv.hline(5, 42, 17, C_IRON0)
    # Note: center sub-cell `(1,1)` (`x=16..31, y=16..31`) must keep transparent open-air pixels!

    # 3. Four-Post Seasoned Oak Open Firewatch Frame (`x=6..10` West, `x=37..41` East, `y=18..39`)
    for px0, is_east in ((6, False), (37, True)):
        cv.vline(px0, 18, 39, C_GOLD_HI if not is_east else C_BRASS)
        cv.vline(px0 + 1, 18, 39, C_BRASS if not is_east else C_OCHRE)
        cv.vline(px0 + 2, 18, 39, C_WOOD4 if not is_east else C_WOOD3)
        cv.vline(px0 + 3, 18, 39, C_WOOD2 if not is_east else C_WOOD1)
        cv.vline(px0 + 4, 18, 39, C_IRON0)
    # Intermediate slim timber mullion post (`x=27..28, y=18..39`) separating bell bay & hose-drying bay!
    cv.vline(27, 18, 39, C_BRASS)
    cv.vline(28, 18, 39, C_WOOD2)

    # Oak knee-braces at top of open bays (`y=18..20`)
    cv.hline(11, 13, 18, C_WOOD3)
    cv.px(11, 19, C_BRASS)
    cv.hline(24, 26, 18, C_WOOD2)
    cv.px(26, 19, C_WOOD1)

    # 4. Left Open Bay (`x=12..25, y=18..31`): Swinging Bronze Civic Fire-Alarm Bell!
    #    Notice `x=16..17, y=20..30` stays 100% transparent air around the bell so cell `(1,1)` is non-opaque!
    cv.hline(14, 23, 18, C_IRON1)     # iron bell yoke
    cv.rect(18, 18, 20, 19, C_GOLD)   # yoke crown
    # Gleaming flared bronze alarm bell (`x=17..22` body, `x=15..24` rim, `y=20..26`)
    cv.hline(18, 21, 20, C_BRASS)
    cv.rect(17, 21, 22, 24, C_GOLD)
    cv.vline(17, 21, 24, C_WHITE)
    cv.vline(18, 21, 24, C_GOLD_HI)
    cv.vline(21, 21, 24, C_BRASS)
    cv.vline(22, 21, 24, C_BRONZE_SH)
    cv.hline(16, 23, 25, C_GOLD)
    cv.px(16, 25, C_WHITE)
    cv.px(23, 25, C_BRONZE_SH)
    cv.hline(15, 24, 26, C_GOLD_HI)
    cv.hline(20, 24, 26, C_BRASS)
    cv.px(24, 26, C_WOOD2)
    # Bronze clapper (`x=19..20, y=27..28`) + crimson alarm pull-rope (`x=14, y=22..38`)
    cv.px(19, 27, C_WHITE)
    cv.px(20, 27, C_GOLD)
    cv.px(19, 28, C_IRON1)
    for ry in range(21, 39):
        cv.px(13, ry, C_CRIMSON if ry % 2 == 0 else C_GOLD_HI)

    # 5. Right Open Hose-Drying Bay (`x=29..36, y=18..39`): Hanging Cream-Canvas Fire Hoses & Brass Nozzles!
    cv.hline(29, 36, 19, C_IRON2)     # top pulley drying rack bar
    for hx0 in (30, 34):
        # Twin suspended canvas hoses (`2px` wide each, keeping `x=32..33` open air!)
        cv.px(hx0, 18, C_GOLD_HI)     # brass pulley wheel
        cv.vline(hx0, 20, 36, C_MARBLE_HI)
        cv.vline(hx0 + 1, 20, 36, C_PL_WARM)
        for band_y in (24, 30):
            cv.hline(hx0, hx0 + 1, band_y, C_CRIMSON)  # red woven fire-hose stripe!
        # Gleaming brass hose coupling & nozzle at bottom (`y=37..38`)
        cv.hline(hx0, hx0 + 1, 37, C_GOLD_HI)
        cv.px(hx0, 38, C_GOLD)

    # 6. Safety Look-Out Balustrade (`y=34..39, x=11..26`) + Dressed-Stone Rooftop Curb (`y=40..45, x=5..42`)
    cv.hline(11, 26, 34, C_GOLD_HI)
    cv.hline(11, 26, 35, C_WOOD3)
    for bx in range(12, 26, 3):
        cv.vline(bx, 36, 39, C_BRASS)
        cv.vline(bx + 1, 36, 39, C_WOOD2)

    cv.rect(5, 40, 42, 44, C_LIMESTONE)
    cv.hline(5, 42, 40, C_WHITE)
    cv.hline(5, 38, 41, C_MARBLE_HI)
    for qx in range(8, 40, 6):
        cv.vline(qx, 41, 43, C_PL_MID)
    cv.hline(5, 42, 44, C_IRON2)
    # Crisp curb contact shadow (`y=45`, leaving `y=46..47` transparent!)
    cv.hline(6, 43, 45, C_IRON0)
    cv.vline(43, 41, 45, C_IRON0)

    return cv.to_overlay_image()


def make_c56_crown_coin_mint_pediment_4x2() -> Image.Image:
    """`c56_crown_coin_mint_pediment_4x2` (`4x2`, `64x32`):
    Classical White-Marble & Gilded-Bronze Treasury/Mint Pediment Crown!
    Sculpted triangular-beveled 3/4 classical tympanum with flat marble top coping,
    central stamped sovereign gold-coin medallion, twin stacked bullion ingots,
    and emerald laurel garlands. Keeps `y=0..2` and `y=30..31` transparent so all
    8 sub-cells are pure 2-layer overlays.
    """
    cv = PixelCanvas(4, 2)

    # 1. Central Gilded Sovereign Acroterion Crest (`x=29..34, y=3..6`) + Corner Brass Urn Finials
    cv.hline(30, 33, 3, C_WHITE)
    cv.rect(29, 4, 34, 6, C_GOLD)
    cv.vline(29, 4, 6, C_GOLD_HI)
    cv.vline(34, 4, 6, C_BRONZE_SH)
    for ux in (4, 58):
        cv.hline(ux, ux + 1, 13, C_GOLD_HI if ux < 32 else C_GOLD)
        cv.hline(ux, ux + 1, 14, C_BRASS)

    # 2. True 3/4 Classical Raking Marble Cornice & Recessed Indigo/Marble Tympanum (`x=2..61, y=7..25`)
    # Flat central marble crown cap (`x=24..39, y=7..8`) sloping gently to `x=2..61` at `y=16`
    for ry in range(7, 25):
        if ry <= 16:
            span = 8 + int((ry - 7) * 2.45)  # 8 -> 30 (`x=2..61`)
        else:
            span = 30
        x0, x1 = 32 - span, 31 + span
        for rx in range(x0, x1 + 1):
            if ry <= 16 and (rx <= x0 + 2 or rx >= x1 - 2 or ry <= 9):
                # Sunlit white-marble raking cornice frame
                if rx == x0 or ry == 7:
                    col = C_WHITE
                elif rx == x1:
                    col = C_IRON1
                elif rx < 32:
                    col = C_MARBLE_HI if ry % 2 == 0 else C_ALABASTER
                else:
                    col = C_LIMESTONE if ry % 2 == 0 else C_ASHLAR_A
            elif ry == 10 and x0 + 3 <= rx <= x1 - 3:
                col = C_IRON1  # deep classical tympanum raking shadow
            else:
                # Recessed royal slate-indigo & marble tympanum field (`y=11..24`)
                if rx <= 4:
                    col = C_WHITE
                elif rx >= 59:
                    col = C_IRON1
                elif rx in (5, 58):
                    col = C_MARBLE_LT if rx < 32 else C_STONE_MID
                else:
                    col = C_SLATE_DK if (rx + ry) % 4 != 0 else C_INDIGO_DK
            cv.px(rx, ry, col)

    # 3. Tympanum Relief Sculpture: Sovereign Gold Coin (`cx=31.5, cy=17.5`) + Bullion Ingots + Laurel Swags!
    for y in range(12, 24):
        for x in range(25, 39):
            d = math.hypot(x - 31.5, y - 17.5)
            if d <= 5.4:
                if d >= 4.3:
                    col = C_WHITE if (x + y) < 48 else (C_GOLD_HI if x < 32 else C_BRONZE_SH)
                elif abs(x - 31.5) < 0.8 and 14 <= y <= 21:
                    col = C_WHITE  # stamped sovereign sceptre/crown relief inside coin!
                elif y == 16 and 29 <= x <= 34:
                    col = C_WHITE
                else:
                    col = C_GOLD if x <= 32 else C_BRASS
                cv.px(x, y, col)

    # Twin Pyramids of Stamped Gold Bullion Bars (`x=14..22` left, `x=41..49` right, `y=18..23`)
    for bx0, is_right in ((14, False), (41, True)):
        # Top ingot (`x=bx0+2 .. bx0+6, y=18..20`)
        cv.rect(bx0 + 2, 18, bx0 + 6, 20, C_GOLD if not is_right else C_BRASS)
        cv.hline(bx0 + 2, bx0 + 5, 18, C_WHITE if not is_right else C_GOLD_HI)
        cv.px(bx0 + 6, 20, C_BRONZE_SH)
        # Bottom twin ingots (`x=bx0..bx0+3` and `x=bx0+5..bx0+8`, `y=21..23`)
        for sub_x in (bx0, bx0 + 5):
            cv.rect(sub_x, 21, sub_x + 3, 23, C_GOLD)
            cv.hline(sub_x, sub_x + 2, 21, C_GOLD_HI)
            cv.px(sub_x + 3, 23, C_BRONZE_SH)

    # Emerald Civic Olive-Laurel Garlands flanking outer tympanum (`x=8..13` & `x=50..55, y=19..22`)
    for lx, ly in ((9, 21), (10, 20), (11, 19), (12, 20), (51, 20), (52, 19), (53, 20), (54, 21)):
        cv.px(lx, ly, C_GRN_HI if lx < 32 else C_GRN3)
        cv.px(lx, ly + 1, C_GRN1)

    # 4. Horizontal Classical Dentil Entablature Base (`x=2..61, y=25..29`)
    cv.hline(2, 61, 25, C_WHITE)
    cv.hline(34, 61, 25, C_ALABASTER)
    cv.hline(2, 61, 26, C_MARBLE_HI)
    for dx in range(4, 60, 3):
        cv.px(dx, 27, C_WHITE if dx < 32 else C_LIMESTONE)
        cv.px(dx + 1, 27, C_PL_MID)
        cv.px(dx + 2, 27, C_IRON2)
    cv.hline(2, 61, 28, C_ALABASTER)
    cv.hline(3, 61, 29, C_IRON0)     # crisp soffit cast shadow (`y=30..31` stays transparent!)
    cv.vline(61, 16, 29, C_IRON0)

    return cv.to_overlay_image()


def make_c56_addon_civic_notice_kiosk_2x2() -> Image.Image:
    """`c56_addon_civic_notice_kiosk_2x2` (`2x2`, `32x32`):
    Octagonal Copper-Domed Stone Municipal Edict & Tax-Notice Kiosk (`Litfaßsäule`)!
    Features a verdigris copper dome cap + gilded finial, carved stone frieze, cylindrical
    ashlar poster drum covered in parchment decrees, wax seals & blue water-board bills,
    and a molded granite plinth with ground contact shadow.
    """
    cv = PixelCanvas(2, 2)

    # 1. Brass Spirelet Finial (`x=15..16, y=1..3`)
    cv.px(15, 1, C_WHITE)
    cv.px(16, 1, C_GOLD)
    cv.hline(14, 17, 2, C_GOLD_HI)
    cv.hline(15, 16, 3, C_BRASS)

    # 2. True 3/4 Verdigris Patina Copper Dome Cap (`x=6..25, y=4..10`)
    dome_rows = [
        (4, 11, 20),
        (5, 9, 22),
        (6, 7, 24),
        (7, 6, 25),
        (8, 6, 25),
    ]
    for ry, x0, x1 in dome_rows:
        for rx in range(x0, x1 + 1):
            if rx == x0:
                col = C_WHITE if ry <= 6 else C_ASHLAR_A
            elif rx == x1:
                col = C_IRON0
            elif rx in (12, 19):
                col = C_TEAL_HI if rx < 16 else C_PATINA_DK  # copper standing rib
            elif rx < 14:
                col = C_TEAL_HI if (rx + ry) % 3 == 0 else C_PATINA_MD
            elif rx < 20:
                col = C_PATINA_MD
            else:
                col = C_PATINA_DK
            cv.px(rx, ry, col)
    # Gilded brass eave ring (`y=9`) + under-eave shadow (`y=10`)
    cv.hline(5, 26, 9, C_GOLD_HI)
    cv.hline(16, 26, 9, C_BRASS)
    cv.px(26, 9, C_WOOD2)
    cv.hline(6, 25, 10, C_IRON0)

    # 3. Cylindrical Dressed-Limestone Kiosk Drum (`x=7..24, y=11..25`)
    for ry in range(11, 26):
        for rx in range(7, 25):
            if rx == 7:
                col = C_WHITE
            elif rx in (8, 9):
                col = C_MARBLE_HI
            elif rx <= 17:
                col = C_LIMESTONE if ry % 4 != 0 else C_PL_WARM
            elif rx <= 21:
                col = C_PL_MID
            elif rx <= 23:
                col = C_GREY_SH
            else:
                col = C_IRON1
            cv.px(rx, ry, col)
    cv.vline(25, 11, 28, C_IRON0)

    # Pinned Municipal Notices Around the Drum:
    # (a) Left Royal Tax/Census Parchment Scroll (`x=9..14, y=12..20`) + crimson wax seal
    cv.rect(9, 12, 14, 20, C_WHITE)
    cv.vline(14, 12, 20, C_MARBLE_A)
    cv.px(11, 12, C_GOLD)            # brass pin
    cv.hline(10, 13, 14, C_SLATE_MD)
    cv.hline(10, 12, 16, C_STONE_MID)
    cv.hline(10, 13, 18, C_SLATE_MD)
    cv.rect(12, 19, 13, 20, C_CRIMSON)

    # (b) Upper-Right Indigo Municipal Water/Curfew Notice (`x=16..21, y=12..17`)
    cv.rect(16, 12, 21, 17, C_LAVENDER)
    cv.hline(16, 21, 12, C_BLUE_HI)
    cv.hline(17, 20, 14, C_INDIGO_MD)
    cv.hline(17, 19, 16, C_INDIGO_MD)

    # (c) Lower-Right Gold-Bordered Court Summons (`x=15..21, y=19..24`)
    cv.rect(15, 19, 21, 24, C_GOLD_HI)
    cv.rect(16, 20, 20, 23, C_MARBLE_B)
    cv.hline(17, 19, 21, C_RED_MD)
    cv.px(18, 19, C_CRIMSON)

    # 4. Stepped Granite Octagonal Plinth (`x=5..26, y=26..29`) + Ground Contact Shadow (`y=30`)
    cv.hline(6, 25, 26, C_WHITE)
    cv.hline(17, 25, 26, C_ASHLAR_A)
    cv.rect(5, 27, 26, 28, C_STONE_LT)
    cv.hline(5, 14, 27, C_ALABASTER)
    cv.hline(18, 26, 28, C_IRON2)
    cv.hline(5, 26, 29, C_IRON1)
    cv.hline(6, 27, 30, C_IRON0)

    return cv.to_overlay_image()


def make_c56_banner_redcross_clinic_1x2() -> Image.Image:
    """`c56_banner_redcross_clinic_1x2` (`1x2`, `16x32`):
    Vertical Sunlit Ivory & Crimson-Cross Municipal Hospital / Apothecary Hanging Banner
    suspended from a wrought-iron crossbar with gilded brass finials and golden fringe tassels.
    """
    cv = PixelCanvas(1, 2)

    # 1. Wrought-Iron Wall Mount & Gilded Crossbar (`x=2..13, y=2..4`)
    cv.hline(3, 12, 2, C_IRON0)
    cv.px(2, 2, C_GOLD_HI)           # left brass spear-knob finial
    cv.px(2, 3, C_GOLD)
    cv.px(13, 2, C_GOLD)             # right brass finial
    cv.px(13, 3, C_BRASS)
    cv.px(5, 3, C_IRON1)             # hanging loops
    cv.px(10, 3, C_IRON1)

    # 2. Sunlit Ivory Linen Hospital Banner (`x=4..11, y=4..25`) + Swallowtail V-Hem (`y=26..28`)
    for py in range(4, 26):
        for px in range(4, 12):
            if px == 4:
                col = C_WHITE
            elif px in (5, 6):
                col = C_MARBLE_HI if py % 5 != 0 else C_WHITE
            elif px in (7, 8, 9):
                col = C_MARBLE_LT
            elif px == 10:
                col = C_MARBLE_A
            else:
                col = C_PL_MID
            cv.px(px, py, col)

    # Gold-braided side trim (`x=4` & `x=11` top/bottom accents) + top emerald header stripe (`y=4..5`)
    cv.hline(4, 11, 4, C_GOLD_HI)
    cv.hline(4, 11, 5, C_GRN2)
    cv.px(4, 5, C_GRN_HI)
    cv.px(11, 5, C_GRN0)

    # 3. Bold Municipal Red-Cross Emblem (`x=5..10, y=9..18`) with Golden Apothecary Star Heart!
    cv.rect(7, 9, 8, 18, C_CRIMSON)
    cv.rect(5, 12, 10, 15, C_CRIMSON)
    # Sunlit scarlet bevels on upper/left arms + deep burgundy shade on lower/right
    cv.vline(7, 9, 12, C_RED_LT)
    cv.hline(5, 6, 12, C_RED_LT)
    cv.vline(8, 15, 18, C_RED_DK)
    cv.hline(9, 10, 15, C_RED_DK)
    # Golden healing chalice/star pip at cross center (`x=7..8, y=13..14`)
    cv.px(7, 13, C_WHITE)
    cv.px(8, 13, C_GOLD_HI)
    cv.px(7, 14, C_GOLD)
    cv.px(8, 14, C_BRASS)

    # Subtle woven herbal leaf flourish below cross (`y=21..22`)
    cv.px(6, 21, C_GRN3)
    cv.px(7, 22, C_GRN1)
    cv.px(8, 22, C_GRN1)
    cv.px(9, 21, C_GRN0)

    # 4. Swallowtail Fringe & Golden Tassels (`y=26..29`) + 1px Wall Cast Shadow (`x=12`)
    cv.hline(4, 6, 26, C_MARBLE_HI)
    cv.hline(9, 11, 26, C_MARBLE_A)
    cv.hline(4, 5, 27, C_GOLD_HI)
    cv.hline(10, 11, 27, C_GOLD)
    cv.px(4, 28, C_GOLD)
    cv.px(11, 28, C_BRASS)
    cv.vline(12, 4, 28, C_IRON0)

    return cv.to_overlay_image()


def make_c56_win_bank_vault_arch_2w() -> Image.Image:
    """`c56_win_bank_vault_arch_2w` (`2x2`, `32x32` window role via `_win_`):
    Heavy Rusticated Granite & White-Marble Vaulted Bank Iron-Barred Arch Window!
    Radial keystone voussoirs, deep treasury indigo & warm lantern-lit upper vault,
    heavy forged dark-iron security grille bars with gilded brass collar bosses,
    and a stepped granite sill. Keeps outer edges (`x=0..1, 30..31`, `y=0, 31`) transparent.
    """
    cv = PixelCanvas(2, 2)

    # 1. Radial White-Marble & Granite Keystone Arch Voussoirs (`x=3..28, y=1..9`)
    for ry in range(2, 10):
        half = min(13, 7 + (ry - 2))
        x0, x1 = 16 - half, 15 + half
        for rx in range(x0, x1 + 1):
            if 14 <= rx <= 17 and ry <= 5:
                # Raised sovereign keystone block with brass stud
                col = C_WHITE if rx <= 15 else C_ALABASTER
            elif rx == x0:
                col = C_WHITE
            elif rx == x1:
                col = C_IRON1
            elif (rx + ry) % 3 == 0:
                col = C_STONE_MID if rx > 16 else C_ASHLAR_A
            else:
                col = C_MARBLE_HI if rx < 16 else C_LIMESTONE
            cv.px(rx, ry, col)
    cv.hline(14, 17, 1, C_WHITE)     # proud top of keystone
    cv.px(15, 3, C_GOLD_HI)
    cv.px(16, 3, C_GOLD)

    # 2. Rusticated Granite Quoin Jambs (`x=3..7` & `x=24..28, y=10..26`)
    for ry in range(10, 27):
        is_joint = (ry - 10) % 4 == 3
        for jx0, is_right in ((3, False), (24, True)):
            inset = 1 if ((ry - 10) // 4) % 2 == 1 else 0
            lx = jx0 + (inset if not is_right else 0)
            rx = jx0 + 4 - (inset if is_right else 0)
            for x in range(lx, rx + 1):
                if is_joint:
                    col = C_IRON2
                elif x == lx and not is_right:
                    col = C_WHITE
                elif x == rx and is_right:
                    col = C_IRON1
                else:
                    col = C_ALABASTER if not is_right else C_STONE_LT
                cv.px(x, ry, col)
    cv.vline(29, 8, 29, C_IRON0)     # crisp east drop shadow

    # 3. Recessed Arched Treasury Glass Opening (`x=8..23, y=5..26`)
    for ry in range(5, 27):
        if ry == 5:
            gx0, gx1 = 12, 19
        elif ry == 6:
            gx0, gx1 = 10, 21
        elif ry == 7:
            gx0, gx1 = 9, 22
        else:
            gx0, gx1 = 8, 23
        for gx in range(gx0, gx1 + 1):
            if gx == gx0:
                col = C_IRON0
            elif ry <= 12:
                # Deep indigo armored glass upper fanlight with subtle reflection
                col = C_LAVENDER if (gx in (10, 11) and ry in (8, 9)) else (C_BLUE_LIT if gx < 14 else C_NAVY0)
            elif ry <= 20:
                col = C_SLATE_DK if gx < 16 else C_NAVY0
            else:
                # Warm golden vault ledger-lamp glow deep behind the iron bars (`y=21..26`)
                col = C_GOLD_HI if (12 <= gx <= 15 and ry <= 23) else (C_AMBER if 10 <= gx <= 19 else C_WOOD2)
            cv.px(gx, ry, col)

    # 4. Heavy Forged Wrought-Iron Security Grille (`x=10, 13, 16, 19, 22` vertical + `y=11, 17, 23` crossbars)
    for bx in (10, 13, 16, 19, 22):
        top_y = 6 if bx in (13, 16, 19) else 8
        cv.vline(bx, top_y, 26, C_IRON0)
        if bx in (10, 13, 16):
            cv.vline(bx - 1, top_y + 1, 26, C_SLATE_MD)  # metallic bar glint!
    for by in (11, 17, 23):
        cv.hline(8, 23, by, C_IRON1)
        cv.hline(8, 23, by + 1, C_IRON0)
        # Gilded brass security rivet bosses at bar intersections!
        for bx in (10, 13, 16, 19, 22):
            cv.px(bx, by, C_GOLD_HI if bx <= 16 else C_BRASS)

    # 5. Heavy Stepped Granite Sill & Corbels (`x=2..29, y=27..30`)
    cv.hline(2, 29, 27, C_WHITE)
    cv.hline(17, 29, 27, C_ASHLAR_A)
    cv.hline(2, 29, 28, C_STONE_LT)
    cv.hline(18, 29, 28, C_GREY_SH)
    cv.hline(3, 29, 29, C_IRON1)
    for cx in (5, 15, 25):
        cv.rect(cx, 29, cx + 1, 30, C_IRON0)
    cv.hline(4, 29, 30, C_IRON0)

    return cv.to_overlay_image()


def author_c56_parts() -> list[Path]:
    """Author and strictly verify all 6 `c56_*` signature 16px civic parts."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    for stale in PARTS_DIR.glob("*.png"):
        stale.unlink()

    specs: list[tuple[str, Image.Image]] = [
        ("c56_sign_postal_letterbox_1x2.png", make_c56_sign_postal_letterbox_1x2()),
        ("c56_crown_fire_hose_tower_3x3.png", make_c56_crown_fire_hose_tower_3x3()),
        ("c56_crown_coin_mint_pediment_4x2.png", make_c56_crown_coin_mint_pediment_4x2()),
        ("c56_addon_civic_notice_kiosk_2x2.png", make_c56_addon_civic_notice_kiosk_2x2()),
        ("c56_banner_redcross_clinic_1x2.png", make_c56_banner_redcross_clinic_1x2()),
        ("c56_win_bank_vault_arch_2w.png", make_c56_win_bank_vault_arch_2w()),
    ]
    saved: list[Path] = []
    for fname, im in specs:
        saved.append(save_verified_part(im, PARTS_DIR / fname))
    return saved


# =============================================================================
# PART B — FULL-WIDTH WALL / ROOF / DOOR HELPERS (ZERO OVERHANGS, >=23px DECKS)
# =============================================================================

# Every wall style in `WALL_SETS` below is 100% full-width (`x=0..15`, `op=1.00`)
# so flat-roof parapets never overhang wall edges and wing joints never leave grass slits!
WALL_SETS: dict[str, tuple[str, list[str], str]] = {
    "stone": ("ge_wall_stone_l", ["ge_wall_stone_mA", "ge_wall_stone_mB"], "ge_wall_stone_r"),
    "plinth": ("ge_wall_plinth_l", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),
    "timber2f": ("ge_wall_timber_l", ["ge_wall_timber_c"], "ge_wall_timber_r"),
    "timber1f": ("ge_wall_timber1f_l", ["ge_wall_timber1f_c"], "ge_wall_timber1f_r"),
    "sandstone": ("cf_wall_sandstone_l", ["cf_wall_sandstone_mA", "cf_wall_sandstone_mB"], "cf_wall_sandstone_r"),
    "sandstone_p": ("cf_wall_sandstone_pl", ["cf_wall_sandstone_pmA", "cf_wall_sandstone_pmB"], "cf_wall_sandstone_pr"),
    "granite": ("cf_wall_granite_l", ["cf_wall_granite_mA", "cf_wall_granite_mB"], "cf_wall_granite_r"),
    "granite_p": ("cf_wall_granite_pl", ["cf_wall_granite_pmA", "cf_wall_granite_pmB"], "cf_wall_granite_pr"),
    "basalt": ("cf_wall_basalt_l", ["cf_wall_basalt_mA", "cf_wall_basalt_mB"], "cf_wall_basalt_r"),
    "basalt_p": ("cf_wall_basalt_pl", ["cf_wall_basalt_pmA", "cf_wall_basalt_pmB"], "cf_wall_basalt_pr"),
    "crimson": ("cf_wall_crimson_l", ["cf_wall_crimson_mA", "cf_wall_crimson_mB"], "cf_wall_crimson_r"),
    "crimson_p": ("cf_wall_crimson_pl", ["cf_wall_crimson_pmA", "cf_wall_crimson_pmB"], "cf_wall_crimson_pr"),
    "stucco": ("c26_wall_stucco_l", ["c26_wall_stucco_m"], "c26_wall_stucco_r"),
    "plaster2f": ("tc2_wall_plaster2f_l", ["tc2_wall_plaster2f_mA", "tc2_wall_plaster2f_mB"], "tc2_wall_plaster2f_r"),
    "brick1f": ("tc2_wall_brick1f_l", ["tc2_wall_brick1f_mA", "tc2_wall_brick1f_mB"], "tc2_wall_brick1f_r"),
    "ivory1f": ("cc_wall_plaster1f_l", ["cc_wall_plaster1f_mA", "cc_wall_plaster1f_mB"], "cc_wall_plaster1f_r"),
    "ivory2f": ("cc_wall_plaster2f_l", ["cc_wall_plaster2f_mA", "cc_wall_plaster2f_mB"], "cc_wall_plaster2f_r"),
    "venice": ("eu_venice_diaper_l", ["eu_venice_diaper_mA", "eu_venice_diaper_mB"], "eu_venice_diaper_r"),
    "byz": ("eu_byz_wall_l", ["eu_byz_wall_mA", "eu_byz_wall_mB"], "eu_byz_wall_r"),
}


def _wall(style: str, x0: int, y: int, w: int) -> dict[str, Any]:
    left, mids, right = WALL_SETS[style]
    return {"macro": "wall_span", "x": x0, "y": y, "w": w, "left": left, "mids": mids, "right": right}


def _band_stone(x0: int, y: int, w: int) -> dict[str, Any]:
    return {"macro": "band_span", "x": x0, "y": y, "w": w, "left": "ge_band_stone_l", "mids": ["ge_band_stone_m"], "right": "ge_band_stone_r"}


def _band_brick(x0: int, y: int, w: int) -> dict[str, Any]:
    return {"macro": "band_span", "x": x0, "y": y, "w": w, "left": "tc2_frieze_brick_l", "mids": ["tc2_frieze_brick_mA", "tc2_frieze_brick_mB"], "right": "tc2_frieze_brick_r"}


def _band_plaster(x0: int, y: int, w: int) -> dict[str, Any]:
    return {"macro": "band_span", "x": x0, "y": y, "w": w, "left": "tc2_frieze_plaster_l", "mids": ["tc2_frieze_plaster_mA", "tc2_frieze_plaster_mB"], "right": "tc2_frieze_plaster_r"}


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


def _sandstone_cornice_span(x0: int, y: int, w: int) -> list[dict[str, Any]]:
    return [{"part": "c41_sandstone_cornice_1x1", "x": cx, "y": y} for cx in range(x0, x0 + w)]


def _flat_parapet_deck(
    x0: int,
    y_north: int,
    w: int,
    deck_rows: int,
    slab_variants: list[str],
    *,
    parapet_style: str = "stone",
    west_parapet: bool = True,
    east_parapet: bool = True,
) -> list[dict[str, Any]]:
    """Stamp a 3/4 flat-roof parapet volume (`x0..x0+w-1`, `y_north..y_north+deck_rows`).
    Enforces `deck_rows >= 2` (`>=23px` visible 3/4 roof deck) per Anti-Prosecutor Rule 5!
    """
    assert w >= 2 and deck_rows >= 2, f"Rule 5: flat roof must have deck_rows >= 2, got {deck_rows}"
    x1 = x0 + w - 1
    y_south = y_north + deck_rows

    if parapet_style == "marble":
        n_mid, s_mid = "c19_parapet_marble_n", "c19_parapet_marble_s"
        nw_p, ne_p = n_mid, n_mid
        sw_p, se_p = s_mid, s_mid
    elif parapet_style == "terracotta":
        n_mid, s_mid = "c13_parapet_terracotta_n", "c13_parapet_terracotta_s"
        nw_p = "rd_parapet_north_nw_1x1" if west_parapet else n_mid
        ne_p = "rd_parapet_north_ne_1x1" if east_parapet else n_mid
        sw_p = "rd_parapet_south_sw_1x1" if west_parapet else s_mid
        se_p = "rd_parapet_south_se_1x1" if east_parapet else s_mid
    elif parapet_style == "brick":
        n_mid, s_mid = "c25_brick_parapet_n", "c25_brick_parapet_s"
        nw_p, ne_p = n_mid, n_mid
        sw_p, se_p = s_mid, s_mid
    else:
        n_mid, s_mid = "rd_parapet_north_m_1x1", "rd_parapet_south_m_1x1"
        nw_p = "rd_parapet_north_nw_1x1" if west_parapet else n_mid
        ne_p = "rd_parapet_north_ne_1x1" if east_parapet else n_mid
        sw_p = "rd_parapet_south_sw_1x1" if west_parapet else s_mid
        se_p = "rd_parapet_south_se_1x1" if east_parapet else s_mid

    stamps: list[dict[str, Any]] = [
        {"part": nw_p, "x": x0, "y": y_north},
        *[{"part": n_mid, "x": cx, "y": y_north} for cx in range(x0 + 1, x1)],
        {"part": ne_p, "x": x1, "y": y_north},
    ]

    n_var = len(slab_variants)
    for cy in range(y_north + 1, y_south + 1):
        for cx in range(x0, x1 + 1):
            stamps.append({"part": slab_variants[(cx * 3 + cy) % n_var], "x": cx, "y": cy})

    for cy in range(y_north + 1, y_south):
        if west_parapet:
            stamps.append({"part": "rd_parapet_west_1x1", "x": x0, "y": cy})
        if east_parapet:
            stamps.append({"part": "rd_parapet_east_1x1", "x": x1, "y": cy})

    stamps.append({"part": sw_p, "x": x0, "y": y_south})
    for cx in range(x0 + 1, x1):
        stamps.append({"part": s_mid, "x": cx, "y": y_south})
    stamps.append({"part": se_p, "x": x1, "y": y_south})
    return stamps


def _hip_roof(style: str, x0: int, y: int, w: int) -> dict[str, Any]:
    sets: dict[str, tuple[str, list[str], str, int, int]] = {
        "slate_full": ("tc2_roof_main_l", ["tc2_roof_main_mA", "tc2_roof_main_mB"], "tc2_roof_main_r", 2, 2),
        "ge_slate": ("ge_roof_main_l", ["ge_roof_main_mA", "ge_roof_main_mB"], "ge_roof_main_r", 1, 1),
        "royal_slate": ("sl_roof_hip_l", ["sl_roof_hip_mA", "sl_roof_hip_mB"], "sl_roof_hip_r", 2, 2),
        "marble": ("rm_roof_l", ["rm_roof_mA", "rm_roof_mB"], "rm_roof_r", 2, 2),
        "brick_slate": ("bg_roof_l", ["bg_roof_mA", "bg_roof_mB"], "bg_roof_r", 2, 2),
        "terracotta": ("ci_roof_hip_l", ["ci_roof_hip_mA", "ci_roof_hip_mB"], "ci_roof_hip_r", 2, 2),
        "moss_terra": ("mc_roof_l", ["mc_roof_mA", "mc_roof_mB"], "mc_roof_r", 2, 2),
        "basalt": ("cf_basalt_roof_l", ["cf_basalt_roof_mA", "cf_basalt_roof_mB"], "cf_basalt_roof_r", 1, 1),
    }
    lp, mids, rp, lw, rw = sets[style]
    return {"macro": "ridge_span", "x": x0, "y": y, "w": w, "left": lp, "mids": mids, "right": rp, "leftW": lw, "rightW": rw}


def _single_oak_door(x: int, y: int) -> dict[str, Any]:
    return {
        "x": x, "y": y, "w": 1, "h": 2,
        "cavity": "cavity_single_1x2",
        "doorClosed": "door_oak_single_f0",
        "doorStrip": "door_oak_single_strip",
    }


def _double_oak_door(x: int, y: int) -> dict[str, Any]:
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


def _tags(*extra: str) -> list[str]:
    out = list(COMMON_CIVIC_TAGS)
    for t in extra:
        if t not in out:
            out.append(t)
    return out


# =============================================================================
# PART C — ASSEMBLE EXACTLY 20 DISTINCT CIVIC & MUNICIPAL BUILDINGS
# =============================================================================


def build_20_civic_government_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    stone_slabs = ["c11_slab_stone_a", "c11_slab_stone_b"]
    marble_slabs = ["c19_slab_marble_coffer_1x1", "c20_slab_marble_a"]
    slate_slabs = ["c11_slab_slate_a", "c11_slab_slate_b"]
    copper_slabs = ["c12_roof_copper_flat_a", "c12_roof_copper_flat_b"]
    sandstone_slabs = ["c41_slab_sandstone_1x1", "c11_slab_stone_a"]
    basalt_slabs = ["c21_slab_basalt_flat_a", "c21_slab_basalt_flat_b"]
    fort_slabs = ["c21_slab_fort_stone_a", "c21_slab_fort_stone_b"]
    moss_slabs = ["c13_slab_moss_a", "c13_slab_moss_b"]
    timber_slabs = ["c12_roof_timber_flat_a", "c12_roof_timber_flat_b"]
    cobble_slabs = ["rd_cobble_deck_mA", "rd_cobble_deck_mC", "rd_cobble_deck_mB", "rd_cobble_deck_mD"]

    # =========================================================================
    # 01. Compact Ward Tax-Collector Office (`5x7`, `small`, `town`)
    #     Asymmetric L-Step: Recessed 5w Slate Ledger Room (`y=0..5`)
    #     + Forward-West 3w Sandstone Tax Counter Porch (`x=0..2, y=2..6`) + Civic Kiosk!
    # =========================================================================
    st_01: list[dict[str, Any]] = [
        *_flat_parapet_deck(0, 0, 5, 2, slate_slabs),
        {"part": "c11_roof_skylight_2x1", "x": 2, "y": 1},
        *_slate_eave_span(0, 3, 5),
        _wall("stone", 0, 4, 5),
        {"part": "rd_ao_seam_right_1x2", "x": 3, "y": 4},
        {"part": "c56_addon_civic_notice_kiosk_2x2", "x": 3, "y": 4},
        # Forward-West 3w Sandstone Tax Payment Counter (`x=0..2, y=2..6`, +1 tile south!)
        *_flat_parapet_deck(0, 2, 3, 2, sandstone_slabs, parapet_style="terracotta"),
        {"part": "c11_roof_hatch_1x1", "x": 0, "y": 3},
        _wall("sandstone", 0, 5, 3),
        {"part": "tc_win_amber_lit", "x": 0, "y": 5},
        {"part": "cavity_single_1x2", "x": 1, "y": 5},
        {"part": "c28_sign_crown_ledger_1x1", "x": 2, "y": 5},
    ]
    buildings.append({
        "id": "c56_ward_tax_collector_office",
        "name": "구역 조세 징수소·세무 분소",
        "enName": "Compact Ward Tax-Collector Office",
        "description": "청석 파라펫 평지붕 장부실 우측으로 구역 납세 공고 키오스크가 서 있고, 좌측으로 한 칸 전진한 사암 수납 창구와 왕관 원장 현판이 구역민을 맞이하는 아담한 세무 분소.",
        "cat": "town",
        "interior": ["study", "waiting_room"],
        "tags": _tags(
            "세무서", "조세징수소", "징수소", "납세소", "세금", "공고탑", "평지붕",
            "tax-office", "tax-collector", "revenue-office", "excise", "flatroof", "small-office",
        ),
        "width": 5,
        "height": 7,
        "stamps": st_01,
        "doorEvents": [_single_oak_door(1, 5)],
    })

    # =========================================================================
    # 02. Municipal Post & Dispatch Station (`9x9`, `large`, `town`)
    #     Forward-West 6w Flemish Red-Brick Crowstep Gable Post Hall (`x=0..5, y=0..8`)
    #     + Recessed-East 3w Copper-Deck Carrier-Pigeon & Parcel Dispatch Wing (`x=6..8, y=2..7`)!
    # =========================================================================
    st_02: list[dict[str, Any]] = [
        # Recessed-East 3w Copper-Deck Pigeon Loft & Parcel Sorting Annex (`x=6..8, y=2..7`, baseline `y=7`)
        *_flat_parapet_deck(6, 2, 3, 2, copper_slabs, parapet_style="brick", west_parapet=False),
        {"part": "c28_roof_pigeon_coop_2x2", "x": 6, "y": 2},
        _band_brick(6, 5, 3),
        _wall("brick1f", 6, 6, 3),
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 3},
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 6},
        {"part": "c52_win_hatch_doors_2w", "x": 7, "y": 6},
        {"part": "c02_addon_goods_crates_2x1", "x": 7, "y": 7},

        # Forward-West 6w Flemish Crowstep-Gable Municipal Post Hall (`x=0..5, y=0..8`, baseline `y=8`!)
        {"part": "bg_chimney_2x2", "x": 0, "y": 0},
        _hip_roof("brick_slate", 0, 1, 6),
        {"part": "bg_stepped_gable_4w", "x": 1, "y": 1},
        _wall("crimson", 0, 4, 6),
        {"part": "bg_win_merchant_1w", "x": 0, "y": 4},
        {"part": "bg_win_arch_lit_2w", "x": 2, "y": 4},
        {"part": "bg_win_merchant_1w", "x": 5, "y": 4},
        _band_stone(0, 6, 6),
        {"part": "c07_sign_post_horn_1x1", "x": 0, "y": 6},
        _wall("plinth", 0, 7, 6),
        {"part": "tc_win_shop_awning_2w", "x": 0, "y": 7},
        {"part": "cavity_double_2x2", "x": 2, "y": 7},
        {"part": "c56_sign_postal_letterbox_1x2", "x": 4, "y": 7},
        {"part": "addon_lantern_lit", "x": 5, "y": 7},
    ]
    buildings.append({
        "id": "c56_municipal_post_dispatch",
        "name": "시립 우체국·급사 발송국",
        "enName": "Municipal Post & Dispatch Station",
        "description": "계단박공 적벽돌 우체국 본관 정면에 붉은 주철 우체통(`c56_sign_postal_letterbox_1x2`)과 나팔 현판이 걸려 있고, 우측으로 한 칸 물러난 동판 평지붕 전서구·소포 발송 별채가 이어진 시립 우체국.",
        "cat": "town",
        "interior": ["waiting_room", "study"],
        "tags": _tags(
            "우체국", "우편국", "전령소", "급사본부", "우체통", "전서구", "적벽돌", "계단박공",
            "post-office", "postal-station", "courier", "dispatch", "mail", "letterbox",
        ),
        "width": 9,
        "height": 9,
        "stamps": st_02,
        "doorEvents": [_double_oak_door(2, 7)],
    })

    # =========================================================================
    # 03. Firewatch & Bell-Tower Station (`10x10`, `medium` via 2 doors, `town`)
    #     Forward-West 4w 3-Story Crimson-Ashlar Hose & Fire-Bell Tower (`x=0..3, y=0..9`)
    #     towering 2 tiles ABOVE the Recessed-East 6w Engine House (`x=4..9, y=3..8`)!
    # =========================================================================
    st_03: list[dict[str, Any]] = [
        # Recessed-East 6w Lower Slate-Parapet Pumper-Wagon Engine House (`x=4..9, y=3..8`, baseline `y=8`)
        *_flat_parapet_deck(4, 3, 6, 2, slate_slabs, parapet_style="brick", west_parapet=False),
        {"part": "c11_roof_skylight_2x1", "x": 5, "y": 4},
        {"part": "c13_roof_water_tank_1x2", "x": 8, "y": 3},
        *_slate_eave_span(4, 6, 6),
        _wall("granite_p", 4, 7, 6),
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 7},
        {"part": "c01_addon_water_barrel_1x2", "x": 4, "y": 7},
        {"part": "c33_carriage_arch_cavity_2x2", "x": 5, "y": 7},
        {"part": "c30_addon_wash_tubs_2x1", "x": 7, "y": 8},
        {"part": "addon_lantern_lit", "x": 9, "y": 7},

        # Forward-West 4w Tall 3-Story Firewatch Bell & Hose-Drying Tower (`x=0..3, y=0..9`, baseline `y=9`!)
        *_flat_parapet_deck(0, 1, 4, 2, fort_slabs, parapet_style="brick"),
        {"part": "c56_crown_fire_hose_tower_3x3", "x": 0, "y": 0},
        _wall("crimson", 0, 4, 4),
        {"part": "c39_win_fire_escape_2w", "x": 1, "y": 4},
        _wall("crimson", 0, 6, 4),
        {"part": "cf_win_crimson_2w", "x": 1, "y": 6},
        _wall("granite_p", 0, 8, 4),
        {"part": "tc_win_amber_lit", "x": 0, "y": 8},
        {"part": "c09_sign_guard_crest_1x1", "x": 1, "y": 8},
        {"part": "cavity_single_1x2", "x": 2, "y": 8},
        {"part": "ci_addon_roof_ladder_1x4", "x": 3, "y": 5},
    ]
    buildings.append({
        "id": "c56_firewatch_bell_station",
        "name": "소방대·화재감시 종탑 본부",
        "enName": "Firewatch & Bell-Tower Station",
        "description": "청동 경보종과 캔버스 소방호스 건조대가 열린 3층 적벽돌 화재감시 종탑(`c56_crown_fire_hose_tower_3x3`) 옆으로, 마차형 펌프차 출동 아치문과 옥상 저수조를 갖춘 기관고 별채가 결합된 시립 소방서.",
        "cat": "town",
        "interior": ["barracks", "guard_room", "workshop"],
        "tags": _tags(
            "소방서", "소방대", "화재감시탑", "종탑", "화경대", "펌프차고", "방화수",
            "fire-station", "firewatch", "firehouse", "hose-tower", "bell-tower", "brigade",
        ),
        "width": 10,
        "height": 10,
        "stamps": st_03,
        "doorEvents": [
            _single_oak_door(2, 8),
            _arch_iron_door(5, 7, cavity="c33_carriage_arch_cavity_2x2"),
        ],
    })

    # =========================================================================
    # 04. Marble Vault Reserve Bank (`12x10`, `large`, `town`)
    #     Neoclassical `#026` White-Marble Parapet Fortress Bank!
    #     Recessed 12w Rusticated Granite & White-Marble Vault Wings (`x=0..11, y=1..8`)
    #     + Forward-Center 6w Sovereign Coin-Pediment Treasury Portico (`x=3..8, y=0..9`)!
    # =========================================================================
    st_04: list[dict[str, Any]] = [
        # Recessed 12w White-Marble & Granite Vault Wings (`x=0..11, y=1..8`, baseline `y=8`)
        *_flat_parapet_deck(0, 1, 12, 2, marble_slabs, parapet_style="marble"),
        {"part": "c11_roof_skylight_2x1", "x": 1, "y": 2},
        {"part": "c11_roof_skylight_2x1", "x": 9, "y": 2},
        _wall("ivory2f", 0, 4, 12),
        # Outer 2F windows at `x=0..2` & `x=9..11` ONLY — zero overlap with `x=3..8` forward portico!
        {"part": "rm_win_pediment_day_2w", "x": 1, "y": 4},
        {"part": "rm_win_pediment_day_2w", "x": 9, "y": 4},
        _band_stone(0, 6, 12),
        _wall("granite_p", 0, 7, 12),
        {"part": "c56_win_bank_vault_arch_2w", "x": 0, "y": 7},
        {"part": "c56_win_bank_vault_arch_2w", "x": 10, "y": 7},
        {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 4},
        {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 6},
        {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 7},

        # Forward-Center 6w Coin-Pediment Classical Portico (`x=3..8, y=1..9`, baseline `y=9`!)
        *_flat_parapet_deck(3, 2, 6, 2, marble_slabs, parapet_style="marble"),
        {"part": "c56_crown_coin_mint_pediment_4x2", "x": 4, "y": 1},
        {"part": "c07_addon_marble_urns_1x2", "x": 3, "y": 1},
        {"part": "c07_addon_marble_urns_1x2", "x": 8, "y": 1},
        *_marble_eave_span(3, 5, 6),
        _wall("ivory2f", 3, 6, 6),
        {"part": "rm_win_juliette_lit_2w", "x": 4, "y": 6},
        {"part": "rm_win_juliette_lit_2w", "x": 6, "y": 6},
        _wall("granite_p", 3, 8, 6),
        {"part": "ge_portico_col_1x2", "x": 3, "y": 8},
        {"part": "c07_sign_bank_coins_1x1", "x": 4, "y": 8},
        {"part": "cavity_arch_2x2", "x": 5, "y": 8},
        {"part": "c07_sign_bank_coins_1x1", "x": 7, "y": 8},
        {"part": "ge_portico_col_1x2", "x": 8, "y": 8},
    ]
    buildings.append({
        "id": "c56_marble_vault_reserve_bank",
        "name": "대리석 중앙 준비은행·금고관",
        "enName": "Marble Vault Reserve Bank",
        "description": "중후한 화강암 철창 금고 아치창(`c56_win_bank_vault_arch_2w`)이 늘어선 대리석 파라펫 양익 앞으로, 금화·주괴 부조 페디먼트(`c56_crown_coin_mint_pediment_4x2`)와 고전 열주 포티코가 웅장하게 돌출한 중앙 준비은행.",
        "cat": "town",
        "interior": ["waiting_room", "great_hall"],
        "tags": _tags(
            "은행", "중앙은행", "준비은행", "금고관", "환전소", "금융관", "백대리석", "철창금고",
            "bank", "reserve-bank", "vault", "treasury", "exchange", "finance", "flatroof",
        ),
        "width": 12,
        "height": 10,
        "stamps": st_04,
        "doorEvents": [_arch_iron_door(5, 8)],
    })

    # =========================================================================
    # 05. Magistrate's Courthouse & Scales (`12x10`, `large`, `town`)
    #     Twin-Gable Judicial U-Forecourt (`027`/`050` benchmark)!
    #     Recessed 12w Blue-Slate Hipped Tribunal Hall (`x=0..11, y=0..8`, baseline `y=8`)
    #     + Twin Forward-Stepped 4w Ashlar Gable Chambers (`x=0..3` & `x=8..11, y=3..9`, baseline `y=9`)
    #     + Paved Judicial Forecourt (`x=4..7, y=9`) leading to Scales of Justice Arch!
    # =========================================================================
    st_05: list[dict[str, Any]] = [
        # Recessed 12w Blue-Slate Hipped Main Tribunal (`x=0..11, y=0..8`, baseline `y=8`)
        {"part": "tc2_chimney_stone_2x2", "x": 1, "y": 0},
        {"part": "tc2_chimney_stone_2x2", "x": 9, "y": 0},
        _hip_roof("slate_full", 0, 1, 12),
        {"part": "c19_roof_civic_clock_2x2", "x": 5, "y": 1},
        _band_stone(0, 4, 12),
        _wall("stone", 0, 5, 12),
        # Central 2F council arch window (`x=5..6, y=5`) clearly framed between twin forward wings (`x=0..3, 8..11`)!
        {"part": "cg_win_civic_council_2w", "x": 5, "y": 5},
        _wall("plinth", 4, 7, 4),
        {"part": "c19_sign_scales_law_1x1", "x": 4, "y": 7},
        {"part": "cavity_arch_2x2", "x": 5, "y": 7},
        {"part": "c19_sign_scales_law_1x1", "x": 7, "y": 7},
        # Walkable paved stone judicial forecourt (`x=4..7, y=9`)!
        *[
            {"part": "tc2_courtyard_floor_mA" if cx % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": 9}
            for cx in range(4, 8)
        ],
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 7},
        {"part": "c12_ao_seam_left_1x3", "x": 7, "y": 6},

        # Twin Forward 4w Classical Pedimented Judicial Wings (`x=0..3` & `x=8..11, y=3..9`, baseline `y=9`!)
        {"part": "sl_gable_valley_4w", "x": 0, "y": 3},
        {"part": "rm_pediment_4w", "x": 0, "y": 4},
        _wall("stone", 0, 6, 4),
        {"part": "sl_win_lancet_pair_2w", "x": 1, "y": 6},
        _wall("plinth", 0, 8, 4),
        {"part": "sl_win_ashlar_lit_2w", "x": 1, "y": 8},
        {"part": "c07_addon_marble_urns_1x2", "x": 3, "y": 8},

        {"part": "sl_gable_valley_4w", "x": 8, "y": 3},
        {"part": "rm_pediment_4w", "x": 8, "y": 4},
        _wall("stone", 8, 6, 4),
        {"part": "sl_win_lancet_pair_2w", "x": 9, "y": 6},
        _wall("plinth", 8, 8, 4),
        {"part": "c07_addon_marble_urns_1x2", "x": 8, "y": 8},
        {"part": "sl_win_ashlar_lit_2w", "x": 9, "y": 8},
    ]
    buildings.append({
        "id": "c56_magistrate_courthouse_scales",
        "name": "치안판사 재판소·형평 법원",
        "enName": "Magistrate's Courthouse & Scales",
        "description": "쌍둥이 고전 페디먼트 배심원 익랑이 U자 포석 법정 앞마당을 감싸 안고, 중앙 시계 박공 아래 정의의 황금 천칭 현판이 걸린 아치 현관이 자리한 치안판사 재판소.",
        "cat": "town",
        "interior": ["great_hall", "waiting_room", "study"],
        "tags": _tags(
            "법원", "재판소", "치안판사", "법정", "심판원", "천칭", "사법부", "쌍박공", "중정",
            "courthouse", "magistrate", "tribunal", "court-of-law", "justice", "scales",
        ),
        "width": 12,
        "height": 10,
        "stamps": st_05,
        "doorEvents": [_arch_iron_door(5, 7)],
    })

    # =========================================================================
    # 06. Census & Land-Registry Hall (`10x9`, `large`, `town`)
    #     Parisian Mansard Dormer Archive (`x=4..9, y=0..8`) + Recessed-West 4w
    #     Sandstone Cadastral Map Wing (`x=0..3, y=2..7`) with Civic Notice Kiosk!
    # =========================================================================
    st_06: list[dict[str, Any]] = [
        # Recessed-West 4w 1F Cadastral Map & Deed Vault (`x=0..3, y=2..7`, baseline `y=7`)
        *_flat_parapet_deck(0, 2, 4, 2, sandstone_slabs, east_parapet=False),
        {"part": "c50_addon_brass_sundial_vane_2x2", "x": 1, "y": 2},
        *_sandstone_cornice_span(0, 5, 4),
        _wall("sandstone_p", 0, 6, 4),
        {"part": "cf_win_sandstone_2w", "x": 0, "y": 6},
        {"part": "c56_addon_civic_notice_kiosk_2x2", "x": 2, "y": 6},
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 5},

        # Forward-East 6w 2-Story Mansard-Roof Census & Land-Registry Hall (`x=4..9, y=0..8`, baseline `y=8`!)
        *_flat_parapet_deck(4, 0, 6, 2, slate_slabs),
        {"part": "c24_iron_cresting_2x1", "x": 4, "y": 0},
        {"part": "c11_roof_skylight_2x1", "x": 6, "y": 1},
        {"part": "c24_iron_cresting_2x1", "x": 8, "y": 0},
        {"part": "c24_mansard_eave_l", "x": 4, "y": 3},
        *[{"part": "c24_mansard_eave_m", "x": cx, "y": 3} for cx in range(5, 9)],
        {"part": "c24_mansard_eave_r", "x": 9, "y": 3},
        {"part": "c24_mansard_dormer_2x2", "x": 5, "y": 3},
        {"part": "c24_mansard_dormer_2x2", "x": 7, "y": 3},
        _wall("stone", 4, 5, 6),
        {"part": "c44_win_iron_bay_planter_2w", "x": 5, "y": 5},
        {"part": "c44_win_iron_bay_planter_2w", "x": 7, "y": 5},
        _wall("plinth", 4, 7, 6),
        {"part": "c17_sign_compass_map_1x1", "x": 4, "y": 7},
        {"part": "c28_sign_crown_ledger_1x1", "x": 5, "y": 7},
        {"part": "cavity_double_2x2", "x": 6, "y": 7},
        {"part": "tc_win_casement_lit_1w", "x": 8, "y": 7},
        {"part": "addon_lantern_lit", "x": 9, "y": 7},
    ]
    buildings.append({
        "id": "c56_census_land_registry_hall",
        "name": "호적·토지대장 등기소",
        "enName": "Census & Land-Registry Hall",
        "description": "연철 난간과 쌍둥이 도머를 얹은 2층 망사르드 호적 문서고 옆으로, 청동 해시계와 시립 공고 키오스크(`c56_addon_civic_notice_kiosk_2x2`)를 갖춘 1층 지적도 열람실이 단차로 이어진 토지 등기소.",
        "cat": "town",
        "interior": ["study", "library", "waiting_room"],
        "tags": _tags(
            "등기소", "호적과", "토지대장", "지적국", "문서고", "인구조사국", "망사르드",
            "census-office", "land-registry", "archives", "cadastre", "records-hall", "mansard",
        ),
        "width": 10,
        "height": 9,
        "stamps": st_06,
        "doorEvents": [_double_oak_door(6, 7)],
    })

    # =========================================================================
    # 07. Royal Bullion Mint & Assay Office (`11x9`, `large`, `castle`)
    #     Forward-West 6w Armored Sandstone & Basalt Coining Hall (`x=0..5, y=0..8`)
    #     crowned with `c56_crown_coin_mint_pediment_4x2` + `c56_win_bank_vault_arch_2w`
    #     + Recessed-East 5w Bullion Smelting Foundry (`x=6..10, y=1..7`)!
    # =========================================================================
    st_07: list[dict[str, Any]] = [
        # Recessed-East 5w Basalt Smelting & Ingot Foundry Wing (`x=6..10, y=1..7`, baseline `y=7`)
        *_flat_parapet_deck(6, 1, 5, 2, basalt_slabs, west_parapet=False),
        {"part": "cg_chimney_blast_furnace", "x": 6, "y": 0},
        {"part": "c16_roof_gear_vent_2x2", "x": 8, "y": 1},
        _wall("basalt", 6, 4, 5),
        {"part": "c47_win_glass_furnace_2w", "x": 7, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 6},
        _wall("basalt_p", 6, 6, 5),
        {"part": "c56_win_bank_vault_arch_2w", "x": 7, "y": 6},
        {"part": "c28_addon_ore_crates_2x1", "x": 9, "y": 7},

        # Forward-West 6w Armored Sovereign Assay & Coining Press Hall (`x=0..5, y=0..8`, baseline `y=8`!)
        *_flat_parapet_deck(0, 1, 6, 2, sandstone_slabs, parapet_style="marble"),
        {"part": "c56_crown_coin_mint_pediment_4x2", "x": 1, "y": 0},
        *_sandstone_cornice_span(0, 4, 6),
        _wall("sandstone", 0, 5, 6),
        {"part": "cf_win_sandstone_2w", "x": 1, "y": 5},
        {"part": "cf_win_sandstone_2w", "x": 3, "y": 5},
        _wall("basalt_p", 0, 7, 6),
        {"part": "c56_win_bank_vault_arch_2w", "x": 0, "y": 7},
        {"part": "c16_sign_mint_ingot_1x1", "x": 2, "y": 7},
        {"part": "cavity_arch_2x2", "x": 3, "y": 7},
        {"part": "c09_sign_guard_crest_1x1", "x": 5, "y": 7},
    ]
    buildings.append({
        "id": "c56_royal_bullion_mint_assay",
        "name": "왕립 조폐국·귀금속 감정소",
        "enName": "Royal Bullion Mint & Assay Office",
        "description": "용광로 굴뚝과 톱니 환기구가 솟은 우측 현무암 지금(地金) 주조동 앞으로, 황금 주화·괴금 부조 페디먼트(`c56_crown_coin_mint_pediment_4x2`)와 철창 금고창으로 무장한 왕립 조폐·감정 본관이 돌출한 요새형 관청.",
        "cat": "castle",
        "interior": ["workshop", "guard_room", "study"],
        "tags": _tags(
            "조폐국", "왕립조폐국", "감정소", "귀금속감정소", "금화주조소", "재무성", "주괴",
            "royal-mint", "bullion-mint", "assay-office", "coining-press", "treasury", "castle",
        ),
        "width": 11,
        "height": 9,
        "stamps": st_07,
        "doorEvents": [_arch_iron_door(3, 7)],
    })

    # =========================================================================
    # 08. Town Crier's Clock Pavilion (`7x10`, `medium`, `town`)
    #     Landmark Vertical 4w Civic Bronze-Bell Clock Tower (`x=0..3, y=0..9`)
    #     + Recessed-East 3w Proclamation Terrace & Notice Loggia (`x=4..6, y=3..8`)!
    # =========================================================================
    st_08: list[dict[str, Any]] = [
        # Recessed-East 3w Town Crier's Proclamation Loggia (`x=4..6, y=3..8`, baseline `y=8`)
        *_flat_parapet_deck(4, 3, 3, 2, marble_slabs, parapet_style="marble", west_parapet=False),
        {"part": "c19_roof_temple_brazier_1x2", "x": 5, "y": 2},
        *_marble_eave_span(4, 6, 3),
        _wall("ivory1f", 4, 7, 3),
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 7},
        {"part": "tc_win_casement_lit_1w", "x": 4, "y": 7},
        {"part": "c56_addon_civic_notice_kiosk_2x2", "x": 5, "y": 7},

        # Forward-West 4w Monumental Civic Clock & Bronze-Bell Tower (`x=0..3, y=0..9`, baseline `y=9`!)
        *_flat_parapet_deck(0, 2, 4, 2, slate_slabs, parapet_style="marble"),
        {"part": "c40_cupola_bronze_bell_4x3", "x": 0, "y": 0},
        _wall("stone", 0, 5, 4),
        {"part": "c07_clockface_2x2", "x": 1, "y": 5},
        _band_stone(0, 7, 4),
        {"part": "c33_balcony_palace_ornate_2x1", "x": 1, "y": 7},
        _wall("plinth", 0, 8, 4),
        {"part": "addon_lantern_lit", "x": 0, "y": 8},
        {"part": "cavity_arch_2x2", "x": 1, "y": 8},
        {"part": "c07_sign_post_horn_1x1", "x": 3, "y": 8},
    ]
    buildings.append({
        "id": "c56_town_crier_clock_pavilion",
        "name": "포고관 시계각·공보 파빌리온",
        "enName": "Town Crier's Clock Pavilion",
        "description": "청동 종루 큐폴라와 황금 대시계판·포고 연단 발코니가 수직으로 솟은 4칸 시계각 옆으로, 시립 공고 키오스크(`c56_addon_civic_notice_kiosk_2x2`)와 포고 게시판이 놓인 공보 로지아가 단차로 맞물린 광장 파빌리온.",
        "cat": "town",
        "interior": ["waiting_room", "guard_room"],
        "tags": _tags(
            "시계탑", "시계각", "포고관", "공보관", "포고대", "광장시계탑", "종각",
            "clock-pavilion", "town-crier", "herald-tower", "proclamation", "belfry", "kiosk",
        ),
        "width": 7,
        "height": 10,
        "stamps": st_08,
        "doorEvents": [_arch_iron_door(1, 8)],
    })

    # =========================================================================
    # 09. Public Steam & Stone Bathhouse (`11x9`, `large`, `town`)
    #     Warm Mediterranean Stucco & Travertine Domed Tepidarium (`x=0..10, y=1..7`)
    #     crowned by `c15_bath_steam_dome_4x2` + Forward-Center 5w Bath Vestibule (`x=3..7, y=3..8`)!
    # =========================================================================
    st_09: list[dict[str, Any]] = [
        # Recessed 11w Warm Stucco & Sandstone Tepidarium (`x=0..10, y=1..7`, baseline `y=7`)
        *_flat_parapet_deck(0, 1, 11, 2, sandstone_slabs, parapet_style="terracotta"),
        {"part": "c15_roof_steam_vent_1x2", "x": 1, "y": 0},
        {"part": "c15_bath_steam_dome_4x2", "x": 3, "y": 0},
        {"part": "c15_roof_steam_vent_1x2", "x": 9, "y": 0},
        _wall("stucco", 0, 4, 11),
        # Outer arched bath windows (`x=0..2` & `x=8..10`) completely clear of `x=3..7` vestibule!
        {"part": "c26_win_blue_shutter_2w", "x": 0, "y": 4},
        {"part": "c26_win_blue_shutter_2w", "x": 9, "y": 4},
        _wall("sandstone_p", 0, 6, 11),
        {"part": "c30_addon_wash_tubs_2x1", "x": 0, "y": 7},
        {"part": "c26_addon_amphora_citrus_2x1", "x": 9, "y": 7},
        {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 5},

        # Forward-Center 5w Travertine Arched Bathhouse Vestibule (`x=3..7, y=3..8`, baseline `y=8`!)
        *_flat_parapet_deck(3, 3, 5, 2, marble_slabs, parapet_style="terracotta"),
        {"part": "c11_roof_skylight_2x1", "x": 4, "y": 4},
        *_sandstone_cornice_span(3, 6, 5),
        _wall("sandstone", 3, 7, 5),
        {"part": "c15_sign_bath_wave_1x1", "x": 3, "y": 7},
        {"part": "c26_loggia_arch_2x2", "x": 3, "y": 7},
        {"part": "cavity_arch_2x2", "x": 5, "y": 7},
        {"part": "addon_lantern_lit", "x": 7, "y": 7},
    ]
    buildings.append({
        "id": "c56_public_steam_bathhouse",
        "name": "시립 증기 온천·대중 석조 목욕탕",
        "enName": "Public Steam & Stone Bathhouse",
        "description": "하얀 수증기 환기통과 청록 온천 증기 돔이 솟은 테라코타 평지붕 온탕동 앞으로, 로지아 아치와 물결 목욕탕 현판·세탁 통을 갖춘 사암 현관이 돌출한 시립 대중 목욕탕.",
        "cat": "town",
        "interior": ["waiting_room", "house"],
        "tags": _tags(
            "목욕탕", "대중목욕탕", "온천", "증기탕", "공중목욕탕", "테르마이", "사우나",
            "bathhouse", "steam-bath", "thermae", "public-bath", "spa", "sauna",
        ),
        "width": 11,
        "height": 9,
        "stamps": st_09,
        "doorEvents": [_arch_iron_door(5, 7)],
    })

    # =========================================================================
    # 10. Municipal Hospital & Apothecary Wing (`13x10`, `large`, `town`)
    #     3-Depth Stepped Medical Complex:
    #       - Main 9w 2F Sunlit Alabaster Surgical Ward (`x=0..8, y=0..8`, baseline `y=8`)
    #       - Forward 5w Red-Cross Banner Triage Entry (`x=2..6, y=3..9`, baseline `y=9`, +1 south!)
    #       - Recessed-East 4w Pitched Glass Apothecary Conservatory (`x=9..12, y=2..7`, baseline `y=7`)!
    # =========================================================================
    st_10: list[dict[str, Any]] = [
        # Recessed-East 4w Pitched Glass Medicinal Herb Conservatory (`x=9..12, y=2..7`, baseline `y=7`)
        {"part": "c05_greenhouse_roof_l", "x": 9, "y": 2},
        {"part": "c05_greenhouse_roof_r", "x": 11, "y": 2},
        {"part": "c05_greenhouse_wall_2w", "x": 9, "y": 5},
        {"part": "c05_greenhouse_wall_2w", "x": 11, "y": 5},
        _wall("plinth", 9, 6, 4),
        {"part": "c05_greenhouse_wall_2w", "x": 9, "y": 6},
        {"part": "c05_greenhouse_wall_2w", "x": 11, "y": 6},
        {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 6},
        {"part": "c05_addon_herb_planters_2x1", "x": 10, "y": 7},

        # Main 9w 2F Sunlit Alabaster Surgical & Inpatient Ward (`x=0..8, y=0..8`, baseline `y=8`)
        *_flat_parapet_deck(0, 0, 9, 2, marble_slabs, parapet_style="marble"),
        {"part": "c50_crown_copper_clerestory_4x2", "x": 2, "y": 0},
        {"part": "c11_roof_chimney_flat_1x2", "x": 7, "y": 0},
        *_marble_eave_span(0, 3, 9),
        _wall("ivory2f", 0, 4, 9),
        # Outer 2F windows at `x=0..1` and `x=7..8` + high clerestory clear of `y=4..9` triage bay!
        {"part": "tc_win_casement_lit_2w", "x": 0, "y": 4},
        {"part": "tc_win_casement_lit_2w", "x": 7, "y": 4},
        _band_plaster(0, 6, 9),
        _wall("ivory1f", 0, 7, 9),
        {"part": "ci_win_green_flowerbox_2w", "x": 0, "y": 7},
        {"part": "ci_win_green_flowerbox_2w", "x": 7, "y": 7},
        {"part": "c12_ao_seam_left_1x3", "x": 1, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 6},

        # Forward-Center 5w Hospital Triage & Red-Cross Banner Reception (`x=2..6, y=4..9`, baseline `y=9`!)
        *_flat_parapet_deck(2, 4, 5, 2, marble_slabs, parapet_style="marble"),
        {"part": "c11_roof_skylight_2x1", "x": 3, "y": 5},
        *_marble_eave_span(2, 7, 5),
        _wall("ivory1f", 2, 8, 5),
        {"part": "c56_banner_redcross_clinic_1x2", "x": 2, "y": 8},
        {"part": "cavity_double_2x2", "x": 3, "y": 8},
        {"part": "c30_sign_clinic_cross_1x1", "x": 5, "y": 8},
        {"part": "c56_banner_redcross_clinic_1x2", "x": 6, "y": 8},
    ]
    buildings.append({
        "id": "c56_municipal_hospital_apothecary",
        "name": "시립 종합병원·제약 병동",
        "enName": "Municipal Hospital & Apothecary Wing",
        "description": "동판 채광창을 얹은 순백 2층 입원 병동 앞으로 적십자 의료 배너(`c56_banner_redcross_clinic_1x2`)가 드리운 응급 접수 현관이 돌출하고, 우측으로 유리 약초 온실 제약동이 맞물린 시립 종합병원.",
        "cat": "town",
        "interior": ["apothecary", "waiting_room"],
        "tags": _tags(
            "병원", "시립병원", "종합병원", "의원", "약국", "제약병동", "적십자", "진료소",
            "hospital", "infirmary", "clinic", "apothecary", "medical-wing", "dispensary",
        ),
        "width": 13,
        "height": 10,
        "stamps": st_10,
        "doorEvents": [_double_oak_door(3, 8)],
    })

    # =========================================================================
    # 11. Village Primary Schoolhouse (`10x9`, `large`, `town`)
    #     Storybook Warm Terracotta Hipped Roof + Wooden School Bell Cupola (`x=0..5, y=0..8`)
    #     + Recessed-East 4w Timber-Deck Coatroom & Rocking-Horse Schoolyard (`x=6..9, y=2..7`)!
    # =========================================================================
    st_11: list[dict[str, Any]] = [
        # Recessed-East 4w Timber-Deck Coatroom & Schoolyard Bench Annex (`x=6..9, y=2..7`, baseline `y=7`)
        *_flat_parapet_deck(6, 2, 4, 2, timber_slabs, parapet_style="terracotta", west_parapet=False),
        {"part": "c11_roof_hatch_1x1", "x": 7, "y": 3},
        *_terra_eave_span(6, 5, 4),
        _wall("ivory1f", 6, 6, 4),
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 6},
        {"part": "c30_addon_playground_bench_2x1", "x": 6, "y": 7},
        {"part": "ci_win_green_shutter_2w", "x": 8, "y": 6},

        # Forward-West 6w Terracotta Hipped Schoolhouse & Wooden Bell-Cupola (`x=0..5, y=0..8`, baseline `y=8`!)
        _hip_roof("terracotta", 0, 1, 6),
        {"part": "c30_roof_school_belfry_2x2", "x": 2, "y": 0},
        _wall("timber2f", 0, 4, 6),
        {"part": "tc_win_twin_post_lit_2w", "x": 1, "y": 4},
        {"part": "tc_win_twin_post_lit_2w", "x": 3, "y": 4},
        _band_plaster(0, 6, 6),
        _wall("ivory1f", 0, 7, 6),
        {"part": "ci_win_green_flowerbox_2w", "x": 0, "y": 7},
        {"part": "cavity_double_2x2", "x": 2, "y": 7},
        {"part": "c30_sign_school_slate_1x1", "x": 4, "y": 7},
        {"part": "c01_addon_flowerbed_2x1", "x": 4, "y": 8},
    ]
    buildings.append({
        "id": "c56_village_primary_schoolhouse",
        "name": "마을 초등 학당·종루 학교",
        "enName": "Village Primary Schoolhouse",
        "description": "따뜻한 테라코타 모임지붕 마루에 목조 수업 종루(`c30_roof_school_belfry_2x2`)가 솟아 있고, 칠판 현판과 목마 벤치가 놓인 운동장 별채가 정겹게 이어진 마을 초등학교.",
        "cat": "town",
        "interior": ["classroom", "study"],
        "tags": _tags(
            "학교", "초등학교", "학당", "서당", "교실", "종루학교", "아동교육",
            "schoolhouse", "primary-school", "village-school", "classroom", "academy",
        ),
        "width": 10,
        "height": 9,
        "stamps": st_11,
        "doorEvents": [_double_oak_door(2, 7)],
    })

    # =========================================================================
    # 12. Civic Lecture & Debate Hall (`12x10`, `large`, `town`)
    #     Classical Rotunda-Domed Auditorium!
    #     Recessed 12w Blue-Slate Hipped Lecture Wings (`x=0..11, y=2..8`, baseline `y=8`)
    #     + Central Library Rotunda Dome (`x=3..8, y=0..3`)
    #     + Forward-Center 6w Classical Pediment Debate Portal (`x=3..8, y=3..9`, baseline `y=9`)!
    # =========================================================================
    st_12: list[dict[str, Any]] = [
        # Recessed 12w Blue-Slate Hipped Lecture Wings (`x=0..11, y=2..8`, baseline `y=8`)
        _hip_roof("slate_full", 0, 2, 12),
        _wall("stone", 0, 5, 12),
        # Outer windows at `x=0..2` and `x=9..11` completely clear of `x=3..8` central auditorium!
        {"part": "cg_win_civic_council_2w", "x": 0, "y": 5},
        {"part": "cg_win_civic_council_2w", "x": 10, "y": 5},
        _wall("plinth", 0, 7, 12),
        {"part": "sl_win_ashlar_lit_2w", "x": 0, "y": 7},
        {"part": "sl_win_ashlar_lit_2w", "x": 10, "y": 7},
        {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 6},

        # Forward-Center 6w Classical Pediment seamlessly straddling Blue-Slate Roof (`x=3..8, y=3..9`, baseline `y=9`!)
        {"part": "cg_gable_pediment_6w", "x": 3, "y": 3},
        {"part": "cg_rotunda_library_dome_6w", "x": 3, "y": 0},
        _wall("stone", 3, 5, 6),
        {"part": "tc2_banner_guild_1x2", "x": 3, "y": 5},
        {"part": "cg_win_civic_council_2w", "x": 4, "y": 5},
        {"part": "cg_win_civic_council_2w", "x": 6, "y": 5},
        {"part": "tc2_banner_guild_1x2", "x": 8, "y": 5},
        _band_stone(3, 7, 6),
        _wall("plinth", 3, 8, 6),
        {"part": "c17_addon_marble_statue_1x2", "x": 3, "y": 8},
        {"part": "c17_sign_owl_book_1x1", "x": 4, "y": 8},
        {"part": "cavity_double_2x2", "x": 5, "y": 8},
        {"part": "c30_sign_school_slate_1x1", "x": 7, "y": 8},
        {"part": "c17_addon_marble_statue_1x2", "x": 8, "y": 8},
    ]
    buildings.append({
        "id": "c56_civic_lecture_debate_hall",
        "name": "시민 강당·공론장 회관",
        "enName": "Civic Lecture & Debate Hall",
        "description": "원형 로툰다 돔(`cg_rotunda_library_dome_6w`)이 솟은 강연동 앞으로 6칸 고전 삼각 페디먼트와 대리석 철학자 조각상·아치 강당창이 당당히 전진한 시민 공론장 회관.",
        "cat": "town",
        "interior": ["classroom", "great_hall", "library"],
        "tags": _tags(
            "시민강당", "공론장", "토론회관", "대강당", "시민대학", "강연장", "로툰다돔",
            "lecture-hall", "debate-hall", "auditorium", "lyceum", "forum", "rotunda",
        ),
        "width": 12,
        "height": 10,
        "stamps": st_12,
        "doorEvents": [_double_oak_door(5, 8)],
    })

    # =========================================================================
    # 13. Public Orphanage Courtyard Home (`12x10`, `large`, `town`)
    #     Warm U-Shaped Sheltered Courtyard Home (`050` benchmark)!
    #     Recessed 12w 2F Warm Plaster & Brick Dormitory (`x=0..11, y=0..7`, baseline `y=7`)
    #     + Twin Forward 3w Terracotta-Parapet Caretaker & Soup-Kitchen Wings (`x=0..2, 9..11, y=4..9`)
    #     + Sunny Paved Play Courtyard (`x=3..8, y=8..9`) with Rocking Horse!
    # =========================================================================
    st_13: list[dict[str, Any]] = [
        # Recessed 12w 2F Warm Half-Timber & Brick Children's Dormitory (`x=0..11, y=0..7`, baseline `y=7`)
        {"part": "ci_chimney_hearth_2x2", "x": 1, "y": 0},
        {"part": "ci_chimney_hearth_2x2", "x": 9, "y": 0},
        _hip_roof("slate_full", 0, 1, 12),
        _wall("plaster2f", 0, 4, 12),
        # Central 2F dormitory windows (`x=3..8, y=4`) completely unclipped by outer `x=0..2, 9..11` U-wings!
        {"part": "c01_win_curtain_cottage_2w", "x": 3, "y": 4},
        {"part": "c03_win_warm_hearth_2w", "x": 5, "y": 4},
        {"part": "c01_win_curtain_cottage_2w", "x": 7, "y": 4},
        _band_brick(3, 6, 6),
        _wall("brick1f", 3, 6, 6),
        {"part": "c19_sign_hearth_cross_1x1", "x": 4, "y": 6},
        {"part": "cavity_double_2x2", "x": 5, "y": 6},
        {"part": "c30_sign_soup_cauldron_1x1", "x": 7, "y": 6},
        {"part": "addon_lantern_lit", "x": 8, "y": 6},

        # Walkable Sunny Cobblestone Play Courtyard (`x=3..8, y=8..9`) + Rocking-Horse Bench (`x=3..4, y=8`)!
        *[
            {"part": "tc2_courtyard_floor_mA" if (cx + cy) % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": cy}
            for cy in (8, 9) for cx in range(3, 9)
        ],
        {"part": "c30_addon_playground_bench_2x1", "x": 3, "y": 8},
        {"part": "c01_addon_flowerbed_2x1", "x": 7, "y": 8},
        {"part": "rd_ao_seam_right_1x2", "x": 3, "y": 6},
        {"part": "c12_ao_seam_left_1x3", "x": 8, "y": 5},

        # Twin Forward-Stepped (+2 tiles south! `y=4..9`, baseline `y=9`) 3w Caretaker & Kitchen U-Wings
        *_flat_parapet_deck(0, 4, 3, 2, moss_slabs, parapet_style="terracotta"),
        {"part": "c13_roof_potted_herbs_2x1", "x": 0, "y": 5},
        *_terra_eave_span(0, 7, 3),
        _wall("brick1f", 0, 8, 3),
        {"part": "tc_win_flowerbox_lit_2w", "x": 0, "y": 8},
        {"part": "c01_sign_home_wreath_1x1", "x": 2, "y": 8},

        *_flat_parapet_deck(9, 4, 3, 2, moss_slabs, parapet_style="terracotta"),
        {"part": "c13_roof_laundry_2x1", "x": 10, "y": 5},
        *_terra_eave_span(9, 7, 3),
        _wall("brick1f", 9, 8, 3),
        {"part": "c30_sign_soup_cauldron_1x1", "x": 9, "y": 8},
        {"part": "tc_win_flowerbox_lit_2w", "x": 10, "y": 8},
    ]
    buildings.append({
        "id": "c56_orphanage_courtyard_home",
        "name": "시립 보육원·중정 고아원",
        "enName": "Public Orphanage Courtyard Home",
        "description": "벽난로 굴뚝이 솟은 2층 아이들 기숙 본관 앞으로 급식소·보모실 양 날개가 U자 마당을 포근히 감싸 안고, 마당 안에 목마 벤치와 꽃밭이 놓인 시립 중정 보육원.",
        "cat": "town",
        "interior": ["house", "classroom", "waiting_room"],
        "tags": _tags(
            "고아원", "보육원", "육아원", "아동보호소", "자선원", "중정", "급식소",
            "orphanage", "children-home", "foundling-home", "almshouse", "courtyard",
        ),
        "width": 12,
        "height": 10,
        "stamps": st_13,
        "doorEvents": [_double_oak_door(5, 6)],
    })

    # =========================================================================
    # 14. Weights & Measures Inspection Office (`9x8`, `large` -> wait: 9x8=72 -> let's use `9x8` or `8x8`!)
    #     Wait: let's keep `8x8` (`medium`, 64) so `medium` count stays balanced, and place
    #     `c52_win_hatch_doors_2w` at `x=6, y=5` + `c01_addon_water_barrel_1x2` / `c02_sign_grocer_1x1` at `x=5`!
    # =========================================================================
    st_14: list[dict[str, Any]] = [
        # Recessed-East 3w Timber-Deck Cargo Weighing & Calibration Bay (`x=5..7, y=2..6`, baseline `y=6`)
        *_flat_parapet_deck(5, 2, 3, 2, timber_slabs, west_parapet=False),
        {"part": "c12_roof_cargo_hoist_2x2", "x": 6, "y": 2},
        _wall("plinth", 5, 5, 3),
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 3},
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 5},
        {"part": "c52_hoist_pulley_sack_1x2", "x": 5, "y": 5},
        {"part": "c52_win_hatch_doors_2w", "x": 6, "y": 5},

        # Forward-West 5w 2-Story Dressed Stone Standards & Scales Office (`x=0..4, y=0..7`, baseline `y=7`!)
        *_flat_parapet_deck(0, 0, 5, 2, slate_slabs),
        {"part": "c50_addon_brass_sundial_vane_2x2", "x": 1, "y": 0},
        *_slate_eave_span(0, 3, 5),
        _wall("stone", 0, 4, 5),
        {"part": "sl_win_ashlar_lit_2w", "x": 1, "y": 4},
        {"part": "tc_win_casement_lit_1w", "x": 3, "y": 4},
        _wall("plinth", 0, 6, 5),
        {"part": "c23_sign_toll_scale_1x1", "x": 0, "y": 6},
        {"part": "c19_sign_scales_law_1x1", "x": 1, "y": 6},
        {"part": "cavity_double_2x2", "x": 2, "y": 6},
        {"part": "c39_sign_brass_plaque_1x1", "x": 4, "y": 6},
    ]
    buildings.append({
        "id": "c56_weights_measures_office",
        "name": "도량형 검정소·공정계량국",
        "enName": "Weights & Measures Inspection Office",
        "description": "청동 표준 해시계와 천칭·계량 현판이 걸린 2층 석조 표준원기실 옆으로, 화물 도르래와 곡물 포대 검량대가 설치된 계량 별채가 붙은 시장 도량형 검정소.",
        "cat": "town",
        "interior": ["workshop", "study"],
        "tags": _tags(
            "도량형검정소", "계량국", "검정소", "저울검사소", "시장감독관", "표준원", "천칭",
            "weights-and-measures", "inspection-office", "scale-house", "assay", "standards",
        ),
        "width": 8,
        "height": 8,
        "stamps": st_14,
        "doorEvents": [_double_oak_door(2, 6)],
    })

    # =========================================================================
    # 15. City Watch Precinct & Lockup (`12x9`, `large`, `castle`)
    #     Forward-West 4w Crenellated Basalt Watch-Keep (`x=0..3, y=0..8`)
    #     + Recessed-East 8w Iron-Barred Lockup Cellblock (`x=4..11, y=2..7`)!
    # =========================================================================
    st_15: list[dict[str, Any]] = [
        # Recessed-East 8w Granite & Basalt Iron-Barred Cellblock (`x=4..11, y=2..7`, baseline `y=7`)
        *_flat_parapet_deck(4, 2, 8, 2, fort_slabs, west_parapet=False),
        {"part": "c21_roof_watch_brazier_1x1", "x": 5, "y": 3},
        {"part": "c11_roof_skylight_2x1", "x": 7, "y": 3},
        {"part": "c21_roof_watch_brazier_1x1", "x": 10, "y": 3},
        *_slate_eave_span(4, 5, 8),
        _wall("granite_p", 4, 6, 8),
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 6},
        {"part": "c09_addon_weapon_rack_2x1", "x": 4, "y": 7},
        {"part": "c09_win_prison_bars_2w", "x": 6, "y": 6},
        {"part": "c56_win_bank_vault_arch_2w", "x": 8, "y": 6},
        {"part": "c09_win_prison_bars_1w", "x": 10, "y": 6},
        {"part": "c09_sign_jail_keys_1x1", "x": 11, "y": 6},

        # Forward-West 4w Crenellated Dark-Basalt Precinct Keep (`x=0..3, y=0..8`, baseline `y=8`!)
        *_flat_parapet_deck(0, 1, 4, 2, basalt_slabs),
        {"part": "cf_parapet_basalt_l", "x": 0, "y": 0},
        {"part": "cf_parapet_basalt_m", "x": 1, "y": 0},
        {"part": "cf_parapet_basalt_m", "x": 2, "y": 0},
        {"part": "cf_parapet_basalt_r", "x": 3, "y": 0},
        {"part": "c21_roof_flagpole_1x2", "x": 1, "y": 0},
        _wall("basalt", 0, 4, 4),
        {"part": "c34_win_bastion_slits_2x2", "x": 1, "y": 4},
        _band_stone(0, 6, 4),
        _wall("basalt_p", 0, 7, 4),
        {"part": "c09_banner_shield_1x2", "x": 0, "y": 7},
        {"part": "cavity_arch_2x2", "x": 1, "y": 7},
        {"part": "c09_sign_guard_crest_1x1", "x": 3, "y": 7},
    ]
    buildings.append({
        "id": "c56_city_watch_precinct_lockup",
        "name": "도시 경비대 분서·구치 감옥",
        "enName": "City Watch Precinct & Lockup",
        "description": "성가퀴 총안과 깃대·화톳불이 서슬 퍼런 서측 현무암 경비대 망루동 옆으로, 쇠창살 감방창과 열쇠 현판·무기 거치대가 놓인 구치소 감옥동이 단차로 이어진 치안 분서.",
        "cat": "castle",
        "interior": ["guard_room", "jail", "barracks"],
        "tags": _tags(
            "경비대", "치안분서", "파출소", "감옥", "구치소", "유치장", "위병소", "성가퀴",
            "city-watch", "precinct", "lockup", "jail", "prison", "guardhouse", "constabulary", "castle",
        ),
        "width": 12,
        "height": 9,
        "stamps": st_15,
        "doorEvents": [_arch_iron_door(1, 7)],
    })

    # =========================================================================
    # 16. Municipal Water-Board Office (`10x9`, `large`, `town`)
    #     Recessed-West 5w Aqueduct Sluice & Pump-Wheel Cistern (`x=0..4, y=2..7`)
    #     + Forward-East 5w 2F Copper-Deck Hydraulic Engineer Hall (`x=5..9, y=0..8`)!
    # =========================================================================
    st_16: list[dict[str, Any]] = [
        # Recessed-West 5w Mossy Granite Cistern & Sluice-Wheel Wing (`x=0..4, y=2..7`, baseline `y=7`)
        *_flat_parapet_deck(0, 2, 5, 2, moss_slabs, east_parapet=False),
        {"part": "c32_roof_water_wheel_pump_2x2", "x": 1, "y": 2},
        {"part": "c49_roof_lock_wheel_2x2", "x": 3, "y": 2},
        *_slate_eave_span(0, 5, 5, right_cap=False),
        _wall("granite_p", 0, 6, 5),
        {"part": "c32_sewer_grate_arch_2x2", "x": 0, "y": 6},
        {"part": "c48_wall_tide_waterwall_2x2", "x": 2, "y": 6},
        {"part": "c12_ao_seam_left_1x3", "x": 4, "y": 5},

        # Forward-East 5w 2-Story Copper-Roofed Water-Board Office (`x=5..9, y=0..8`, baseline `y=8`!)
        *_flat_parapet_deck(5, 0, 5, 2, copper_slabs),
        {"part": "c13_roof_water_tank_1x2", "x": 6, "y": 0},
        {"part": "c11_roof_skylight_2x1", "x": 7, "y": 1},
        *_slate_eave_span(5, 3, 5),
        _wall("stone", 5, 4, 5),
        {"part": "c06_win_porthole_1w", "x": 5, "y": 4},
        {"part": "sl_win_ashlar_lit_2w", "x": 6, "y": 4},
        {"part": "c06_win_porthole_1w", "x": 8, "y": 4},
        _band_stone(5, 6, 5),
        _wall("plinth", 5, 7, 5),
        {"part": "c15_sign_bath_wave_1x1", "x": 5, "y": 7},
        {"part": "cavity_double_2x2", "x": 6, "y": 7},
        {"part": "c56_addon_civic_notice_kiosk_2x2", "x": 8, "y": 7},
    ]
    buildings.append({
        "id": "c56_municipal_water_board",
        "name": "시립 상수도국·수문 관리청",
        "enName": "Municipal Water-Board Office",
        "description": "양수 수차 펌프와 갑문 핸들·수문 철창 아치가 가동되는 서측 저수조 별채 옆으로, 옥상 물탱크와 동판 평지붕·수도 요금 공고 키오스크를 갖춘 2층 수리(水利) 기술청이 전진한 시립 상수도국.",
        "cat": "town",
        "interior": ["workshop", "study", "waiting_room"],
        "tags": _tags(
            "상수도국", "수문관리청", "수리청", "급수소", "저수장", "상하수도", "갑문",
            "water-board", "waterworks", "hydraulic-office", "sluice-house", "aqueduct",
        ),
        "width": 10,
        "height": 9,
        "stamps": st_16,
        "doorEvents": [_double_oak_door(6, 7)],
    })

    # =========================================================================
    # 17. Public Library & Reading Room (`13x9`, `large`, `town`)
    #     Illuminated Glass-Lantern Stepped Reading Hall!
    #     Recessed 13w Sandstone & Ashlar Book-Stack Wings (`x=0..12, y=1..7`)
    #     with twin `c17_roof_glass_lantern_3x2` + Forward-Center 5w Owl-Crest Portal (`x=4..8, y=0..8`)!
    # =========================================================================
    st_17: list[dict[str, Any]] = [
        # Recessed 13w Sandstone Book-Stack & Reading Galleries (`x=0..12, y=0..7`, baseline `y=7`)
        *_flat_parapet_deck(0, 0, 13, 2, sandstone_slabs, parapet_style="marble"),
        {"part": "c17_roof_glass_lantern_3x2", "x": 0, "y": 0},
        {"part": "c17_roof_glass_lantern_3x2", "x": 10, "y": 0},
        _wall("sandstone", 0, 3, 13),
        # Outer arched tall reading windows (`x=0..3` & `x=9..12`) completely clear of `x=4..8` portal!
        {"part": "cg_win_civic_council_2w", "x": 1, "y": 3},
        {"part": "cg_win_civic_council_2w", "x": 10, "y": 3},
        _band_stone(0, 5, 13),
        _wall("sandstone_p", 0, 6, 13),
        {"part": "c02_win_book_display_2w", "x": 1, "y": 6},
        {"part": "c02_win_book_display_2w", "x": 10, "y": 6},
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 5},

        # Forward-Center 5w Copper-Lantern Owl-Crest Library Entrance (`x=4..8, y=0..8`, baseline `y=8`!)
        *_flat_parapet_deck(4, 1, 5, 2, copper_slabs, parapet_style="marble"),
        {"part": "c41_crown_copper_lantern_3x2", "x": 5, "y": 0},
        _wall("ivory2f", 4, 4, 5),
        {"part": "rm_win_rose_oculus_2w", "x": 5, "y": 4},
        {"part": "c17_sign_owl_book_1x1", "x": 7, "y": 4},
        _band_stone(4, 6, 5),
        _wall("sandstone_p", 4, 7, 5),
        {"part": "c17_addon_marble_statue_1x2", "x": 4, "y": 7},
        {"part": "cavity_double_2x2", "x": 5, "y": 7},
        {"part": "c02_sign_bookshop_1x1", "x": 7, "y": 7},
        {"part": "c17_addon_marble_statue_1x2", "x": 8, "y": 7},
    ]
    buildings.append({
        "id": "c56_public_library_reading_room",
        "name": "시립 공공도서관·열람관",
        "enName": "Public Library & Reading Room",
        "description": "유리 채광 돔(`c17_roof_glass_lantern_3x2`) 한 쌍이 자연광을 쏟아내는 좌우 서고 열람동 앞으로, 부엉이 서적 문장과 학자 조각상이 호위하는 동판 랜턴 중앙 현관이 돌출한 시립 공공도서관.",
        "cat": "town",
        "interior": ["library", "study"],
        "tags": _tags(
            "도서관", "공공도서관", "시립도서관", "열람실", "서고", "문헌관", "독서실",
            "library", "public-library", "reading-room", "athenaeum", "book-archive",
        ),
        "width": 13,
        "height": 9,
        "stamps": st_17,
        "doorEvents": [_double_oak_door(5, 7)],
    })

    # =========================================================================
    # 18. Charity Infirmary & Herb Garden (`10x8`, `large`, `town`)
    #     Forward-West 6w Herb-Pergola Whitewashed Charity Ward (`x=0..5, y=0..7`)
    #     with `c56_banner_redcross_clinic_1x2`
    #     + Recessed-East 4w Mossy Medicinal Herb & Soup-Kitchen Annex (`x=6..9, y=2..6`)!
    # =========================================================================
    st_18: list[dict[str, Any]] = [
        # Recessed-East 4w Mossy-Roof Medicinal Herb & Broth Dispensary (`x=6..9, y=2..6`, baseline `y=6`)
        *_flat_parapet_deck(6, 2, 4, 2, moss_slabs, parapet_style="terracotta", west_parapet=False),
        {"part": "c13_roof_potted_herbs_2x1", "x": 6, "y": 3},
        {"part": "c17_roof_herb_drying_2x1", "x": 8, "y": 3},
        *_terra_eave_span(6, 5, 4),
        _wall("stucco", 6, 5, 4),
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 3},
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 5},
        {"part": "ci_win_green_flowerbox_2w", "x": 7, "y": 5},
        {"part": "c30_sign_soup_cauldron_1x1", "x": 9, "y": 5},
        {"part": "c05_addon_herb_planters_2x1", "x": 7, "y": 6},

        # Forward-West 6w 2F Herb-Pergola Whitewashed Charity Infirmary (`x=0..5, y=0..7`, baseline `y=7`!)
        *_flat_parapet_deck(0, 0, 6, 2, cobble_slabs, parapet_style="terracotta"),
        {"part": "c50_roof_herb_pergola_trellis_3x2", "x": 1, "y": 0},
        {"part": "c11_roof_chimney_flat_1x2", "x": 4, "y": 0},
        *_sandstone_cornice_span(0, 3, 6),
        _wall("ivory2f", 0, 4, 6),
        {"part": "ci_win_green_shutter_2w", "x": 1, "y": 4},
        {"part": "ci_win_green_shutter_2w", "x": 3, "y": 4},
        _wall("ivory1f", 0, 6, 6),
        {"part": "c56_banner_redcross_clinic_1x2", "x": 0, "y": 6},
        {"part": "c30_sign_clinic_cross_1x1", "x": 1, "y": 6},
        {"part": "cavity_double_2x2", "x": 2, "y": 6},
        {"part": "c19_sign_hearth_cross_1x1", "x": 4, "y": 6},
        {"part": "c05_addon_herb_planters_2x1", "x": 4, "y": 7},
    ]
    buildings.append({
        "id": "c56_charity_infirmary_herb_garden",
        "name": "자선 구호원·약초 치유원",
        "enName": "Charity Infirmary & Herb Garden",
        "description": "옥상 약초 페르골라와 적십자 치유 배너(`c56_banner_redcross_clinic_1x2`)가 걸린 2층 무료 시료소 옆으로, 약초 건조대와 자선 죽솥 현판이 어우러진 약초원 별채가 이어진 구호원.",
        "cat": "town",
        "interior": ["apothecary", "house", "waiting_room"],
        "tags": _tags(
            "구호원", "자선구호원", "무료진료소", "시료소", "약초원", "치유원", "호스피스",
            "charity-infirmary", "free-clinic", "herb-garden", "hospice", "sanatorium",
        ),
        "width": 10,
        "height": 8,
        "stamps": st_18,
        "doorEvents": [_double_oak_door(2, 6)],
    })

    # =========================================================================
    # 19. Diplomatic Trade Consulate (`12x10`, `large`, `town`)
    #     Renaissance Venetian-Diaper & Marble Palazzo!
    #     Recessed-West 8w Pitched Marble Chancery (`x=0..7, y=1..8`)
    #     + Forward-East 4w Gilded-Dome Diplomatic Reception Pavilion (`x=8..11, y=0..9`)!
    # =========================================================================
    st_19: list[dict[str, Any]] = [
        # Recessed-West 8w Renaissance Venetian-Diaper & Marble Chancery (`x=0..7, y=1..8`, baseline `y=8`)
        _hip_roof("marble", 0, 1, 8),
        {"part": "c08_crown_estate_cupola_2x2", "x": 3, "y": 0},
        _wall("venice", 0, 4, 8),
        {"part": "eu_venice_win_trefoil_2w", "x": 1, "y": 4},
        {"part": "eu_venice_win_trefoil_2w", "x": 4, "y": 4},
        {"part": "c20_banner_royal_1x2", "x": 6, "y": 4},
        _band_stone(0, 6, 8),
        {"part": "c33_balcony_palace_ornate_2x1", "x": 1, "y": 6},
        {"part": "c33_balcony_palace_ornate_2x1", "x": 4, "y": 6},
        _wall("plinth", 0, 7, 8),
        {"part": "rm_win_pediment_day_2w", "x": 1, "y": 7},
        {"part": "rm_win_pediment_day_2w", "x": 4, "y": 7},
        {"part": "c08_addon_topiary_urn_1x2", "x": 6, "y": 7},
        {"part": "c12_ao_seam_left_1x3", "x": 7, "y": 5},
        {"part": "c12_ao_seam_left_1x3", "x": 7, "y": 6},

        # Forward-East 4w Gilded-Dome Diplomatic Pouch & Reception Pavilion (`x=8..11, y=0..9`, baseline `y=9`!)
        *_flat_parapet_deck(8, 1, 4, 2, marble_slabs, parapet_style="marble"),
        {"part": "c33_roof_gilded_dome_3x2", "x": 8, "y": 0},
        *_marble_eave_span(8, 4, 4),
        _wall("venice", 8, 5, 4),
        {"part": "c33_banner_velvet_gold_1x2", "x": 8, "y": 5},
        {"part": "rm_win_juliette_lit_2w", "x": 9, "y": 5},
        {"part": "c33_banner_velvet_gold_1x2", "x": 11, "y": 5},
        _band_stone(8, 7, 4),
        {"part": "c33_crest_crown_2x1", "x": 9, "y": 7},
        _wall("plinth", 8, 8, 4),
        {"part": "c33_addon_griffin_statue_1x2", "x": 8, "y": 8},
        {"part": "cavity_arch_2x2", "x": 9, "y": 8},
        {"part": "c56_sign_postal_letterbox_1x2", "x": 11, "y": 8},
    ]
    buildings.append({
        "id": "c56_diplomatic_trade_consulate",
        "name": "외교 통상 영사관·사절 공관",
        "enName": "Diplomatic Trade Consulate",
        "description": "베네치아풍 마름모 대리석 벽면과 왕실 휘장 발코니를 갖춘 8칸 공관 본채 우측으로, 황금 돔·그리핀 석상·외교 행낭 우체통(`c56_sign_postal_letterbox_1x2`)이 자리한 영사 접견 파빌리온이 돌출한 외교 사절관.",
        "cat": "town",
        "interior": ["great_hall", "study", "waiting_room"],
        "tags": _tags(
            "영사관", "외교공관", "대사관", "사절관", "통상대표부", "외무관", "베네치아",
            "consulate", "embassy", "diplomatic-mission", "legation", "chancery", "trade-envoy",
        ),
        "width": 12,
        "height": 10,
        "stamps": st_19,
        "doorEvents": [_arch_iron_door(9, 8)],
    })

    # =========================================================================
    # 20. Grand Senate & City Council Hall (`16x11`, `xlarge`, `castle`)
    #     Monumental 3-Tier Stepped Civic Capitol (`16*11 = 176 >= 150` -> `xlarge`!):
    #       - Tier 1 Outer 3w Senate Treasury Archives (`x=0..2` & `x=13..15, y=3..8`, baseline `y=8`)
    #       - Tier 2 Middle 10w Bicameral Council Wings (`x=3..12, y=1..9`, baseline `y=9`, +1 south!)
    #       - Tier 3 Forward 6w Gilded-Dome & Coin-Pediment Grand Portico (`x=5..10, y=0..10`, baseline `y=10`!)
    # =========================================================================
    st_20: list[dict[str, Any]] = [
        # --- Tier 1 Outer 3w Senate Charter & Treasury Wings (`x=0..2` & `x=13..15, y=3..8`, baseline `y=8`) ---
        *_flat_parapet_deck(0, 3, 3, 2, marble_slabs, parapet_style="marble", east_parapet=False),
        {"part": "c19_roof_temple_brazier_1x2", "x": 1, "y": 2},
        *_marble_eave_span(0, 6, 3),
        _wall("granite_p", 0, 7, 3),
        {"part": "c56_win_bank_vault_arch_2w", "x": 0, "y": 7},
        {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 5},

        *_flat_parapet_deck(13, 3, 3, 2, marble_slabs, parapet_style="marble", west_parapet=False),
        {"part": "c19_roof_temple_brazier_1x2", "x": 14, "y": 2},
        *_marble_eave_span(13, 6, 3),
        _wall("granite_p", 13, 7, 3),
        {"part": "rd_ao_seam_right_1x2", "x": 13, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 13, "y": 7},
        {"part": "c56_win_bank_vault_arch_2w", "x": 14, "y": 7},

        # --- Tier 2 Middle 10w Bicameral Assembly Chambers (`x=3..12, y=1..9`, baseline `y=9`!) ---
        *_flat_parapet_deck(3, 1, 10, 2, marble_slabs, parapet_style="marble"),
        {"part": "c19_roof_bell_arch_2x2", "x": 3, "y": 0},
        {"part": "c33_roof_gilded_dome_3x2", "x": 6, "y": 0},
        {"part": "c19_roof_civic_clock_2x2", "x": 11, "y": 0},
        *_marble_eave_span(3, 4, 10),
        _wall("stone", 3, 5, 10),
        # Outer assembly windows at `x=3..4` and `x=11..12` ONLY — 100% clear of `x=5..10` grand portico!
        {"part": "cg_win_civic_council_2w", "x": 3, "y": 5},
        {"part": "cg_win_civic_council_2w", "x": 11, "y": 5},
        _band_stone(3, 7, 10),
        _wall("plinth", 3, 8, 10),
        {"part": "sl_win_ashlar_lit_2w", "x": 3, "y": 8},
        {"part": "c56_addon_civic_notice_kiosk_2x2", "x": 11, "y": 8},
        {"part": "c12_ao_seam_left_1x3", "x": 4, "y": 5},
        {"part": "c12_ao_seam_left_1x3", "x": 4, "y": 7},
        {"part": "rd_ao_seam_right_1x2", "x": 11, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 11, "y": 7},

        # --- Tier 3 Forward 6w Senate Pediment & Colonnade Portico (`x=5..10, y=3..10`, baseline `y=10`!) ---
        *_flat_parapet_deck(5, 3, 6, 2, copper_slabs, parapet_style="marble"),
        {"part": "c56_crown_coin_mint_pediment_4x2", "x": 6, "y": 2},
        *_marble_eave_span(5, 6, 6),
        _wall("ivory2f", 5, 7, 6),
        {"part": "c33_banner_velvet_gold_1x2", "x": 5, "y": 7},
        {"part": "rm_win_juliette_lit_2w", "x": 6, "y": 7},
        {"part": "rm_win_juliette_lit_2w", "x": 8, "y": 7},
        {"part": "c33_banner_velvet_gold_1x2", "x": 10, "y": 7},
        _wall("plinth", 5, 9, 6),
        {"part": "ge_portico_col_1x2", "x": 5, "y": 9},
        {"part": "c19_sign_scales_law_1x1", "x": 6, "y": 9},
        {"part": "c33_carriage_arch_cavity_2x2", "x": 7, "y": 9},
        {"part": "c28_sign_crown_ledger_1x1", "x": 9, "y": 9},
        {"part": "ge_portico_col_1x2", "x": 10, "y": 9},
    ]
    buildings.append({
        "id": "c56_grand_senate_council_hall",
        "name": "대원로원·시립 총의사당",
        "enName": "Grand Senate & City Council Hall",
        "description": "성화 화로가 타오르는 좌우 헌장 금고익, 종루와 시계탑·황금 돔이 솟은 양원(兩院) 본회의장, 그리고 고전 페디먼트와 열주 대현관이 3단 계단식 매스로 전진하는 버들항 최고 권위의 대원로원 총의사당.",
        "cat": "castle",
        "interior": ["great_hall", "waiting_room", "study"],
        "tags": _tags(
            "원로원", "대원로원", "총의사당", "시의회", "시청사", "국회의사당", "의사당", "3단매스",
            "senate", "city-council", "parliament", "capitol", "city-hall", "assembly", "castle",
        ),
        "width": 16,
        "height": 11,
        "stamps": st_20,
        "doorEvents": [_arch_iron_door(7, 9, cavity="c33_carriage_arch_cavity_2x2")],
    })

    return buildings


# =============================================================================
# PART D — STRICT ANTI-PROSECUTOR ZERO-DEFECT AUDIT (`Rules 1~7`)
# =============================================================================


def _run_prosecutor_audit(buildings: list[dict[str, Any]], lib: UnifiedPartLibrary) -> None:
    """Enforce zero-defect rules across all 20 buildings before writing outputs."""
    assert len(buildings) == 20, f"Expected EXACTLY 20 buildings, got {len(buildings)}"
    seen_ids: set[str] = set()

    for idx, b in enumerate(buildings, start=1):
        bid = b["id"]
        assert bid.startswith("c56_") and bid not in seen_ids, f"Invalid or duplicate ID: {bid}"
        seen_ids.add(bid)
        assert b["cat"] in ("town", "castle"), f"{bid}: invalid cat={b['cat']}"
        assert b["interior"] and set(b["interior"]).issubset(CANONICAL_INTERIORS), (
            f"{bid}: invalid interior={b['interior']}"
        )
        doors = b.get("doorEvents") or []
        assert len(doors) >= 1, f"#{idx:02d} {bid}: missing doorEvents"

        # Rule 4 check: NO structural roof/wall/band/pediment stamped AFTER a window/door_cavity
        # may overlap any tile of that window/door_cavity!
        expanded: list[dict[str, Any]] = []
        for op in b["stamps"]:
            expanded.extend(_expand_macro(op))

        active_openings: list[tuple[str, int, int, int, int]] = []
        for st in expanded:
            pid = str(st["part"])
            im = lib.part_images[pid]
            role = lib.part_roles[pid]
            sx, sy = int(st["x"]), int(st["y"])
            pw, ph = im.width // 16, im.height // 16
            if role in ("window", "door_cavity"):
                active_openings.append((pid, sx, sy, sx + pw, sy + ph))
            elif role in ("structural", "crown") and pid not in ("c05_greenhouse_wall_2w",):
                for op_id, ox0, oy0, ox1, oy1 in active_openings:
                    if not (sx + pw <= ox0 or ox1 <= sx or sy + ph <= oy0 or oy1 <= sy):
                        raise AssertionError(
                            f"Rule 4 violation in #{idx:02d} {bid}: structural/crown '{pid}' at ({sx},{sy},{pw}x{ph}) "
                            f"clips earlier opening '{op_id}' at ({ox0},{oy0}-{ox1},{oy1})!"
                        )

        # Compile & check rendered closedImage for zero overhangs, zero horizontal gaps, and grounded doors!
        res = lib.compile_building(b, LayeredTileAtlas(), render_images=True)
        alpha = np.asarray(res["closedImage"])[:, :, 3]
        h_px, _w_px = alpha.shape

        for tx in range(b["width"]):
            col_a = (alpha[:, tx * 16 + 4 : tx * 16 + 12] == 255).all(axis=1)
            ys = np.where(col_a)[0]
            assert len(ys) >= 32, f"#{idx:02d} {bid}: column tx={tx} lacks grounded wall+roof volume"
            assert ys.max() >= (b["height"] - 4) * 16 - 1, (
                f"#{idx:02d} {bid}: overhanging/floating column tx={tx}, max_y={ys.max()}/{h_px - 1}"
            )
            bot_y = int(ys[-1])
            top_contig = bot_y
            while top_contig > 0 and (alpha[top_contig - 1, tx * 16 + 4 : tx * 16 + 12] > 0).any():
                top_contig -= 1
            solid_span = bot_y - top_contig + 1
            assert solid_span >= 48, (
                f"#{idx:02d} {bid}: horizontal gap or thin mass in column tx={tx} (solid_span={solid_span}px)"
            )

        # Rule 3 check: Every door bottom must sit on a grounded wing baseline (or walkable courtyard)!
        for d in doors:
            dx, dy, dw, dh = int(d["x"]), int(d["y"]), int(d["w"]), int(d["h"])
            assert 0 <= dx and dx + dw <= b["width"] and dy + dh <= b["height"], f"{bid}: door out of bounds"
            door_bot_px = (dy + dh) * 16 - 1
            assert (alpha[door_bot_px - 4 : door_bot_px, dx * 16 + 4 : (dx + dw) * 16 - 4] > 0).all(), (
                f"#{idx:02d} {bid}: floating or unbacked door at ({dx},{dy})"
            )


def main() -> None:
    saved_parts = author_c56_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])
    buildings = build_20_civic_government_buildings()
    _run_prosecutor_audit(buildings, lib)

    doc = emit_pack_outputs(
        PACK_SLUG,
        PACK_TITLE,
        OUT_DIR,
        buildings,
        lib,
        featured_gif_index=19,  # Grand Senate & City Council Hall!
    )
    print(json.dumps({
        "status": "ok",
        "packSlug": doc["packSlug"],
        "newPartsCount": doc["newPartsCount"],
        "newParts": [p.name for p in saved_parts],
        "typesCount": doc["typesCount"],
        "unique2LayerTiles": doc["unique2LayerTiles"],
        "pvErrors": doc["pvErrors"],
        "overlapErrors": doc["overlapErrors"],
        "tiers": {b["id"]: b["tier"] for b in doc["buildings"]},
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
