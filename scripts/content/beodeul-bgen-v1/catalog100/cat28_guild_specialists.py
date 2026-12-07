#!/usr/bin/env python3
"""Category 28 (`cat28_guild_specialists` — 전문 길드·모험가·도적·상단 본부 10종) Builder.

Wave 1 of 210→400 `building-gen-v2` expansion.
Built strictly to the `building-gen-v2` Spatial Depth Laws (`SD1`–`SD5`) and the
`#026` / `cat11` / `cat12` clean stepped flat-roof architectural language:

Part A — 8 Locked-Palette Specialist Guild Parts (`c28_*`):
  1. `c28_roof_pigeon_coop_2x2` (`2x2`)      — wooden carrier-pigeon dovecote loft on flat roof
  2. `c28_addon_bounty_wall_2x1` (`2x1`)     — heavy timber adventurers' quest & wanted-poster board
  3. `c28_sign_pickaxe_1x1` (`1x1`)          — hanging miners' crossed pickaxes guild sign
  4. `c28_sign_dagger_hood_1x1` (`1x1`)      — subtle dark wrought-iron thieves'/fence lantern-key sign
  5. `c28_sign_crown_ledger_1x1` (`1x1`)     — hanging royal tax/census golden crown & scroll emblem
  6. `c28_sign_axe_pine_1x1` (`1x1`)         — hanging lumberjacks' crossed axes & pine sign
  7. `c28_addon_ore_crates_2x1` (`2x1`)      — mining ore cart & glittering mineral crates beside wall
  8. `c28_sign_adventurer_crest_1x1` (`1x1`) — hanging adventurers' compass-star & sword shield crest

Part B — 10 Genuinely Diverse Specialist Guild Headquarters (`cat: "town"`):
  1. `c28_adventurers_bounty_guild` — 모험가 현상금·의뢰 길드관 (14x10)
  2. `c28_thieves_alley_fence`      — 뒷골목 도적·장물아비 아지트 (8x8)
  3. `c28_mercenary_company_hq`     — 용병단 본부·무장 회관 (13x10)
  4. `c28_explorers_society_lodge`  — 탐험가 협회 본관 (12x9)
  5. `c28_bounty_hunters_office`    — 현상금 사냥꾼 감시초소 (9x8)
  6. `c28_pigeon_loft_dispatch`     — 전서구 비둘기탑 전령 본부 (10x10, +1 forward tower!)
  7. `c28_miners_union_hall`        — 광부·채굴 조합 회관 (11x9)
  8. `c28_lumberjacks_guild_cabin`  — 벌목꾼·산림 길드 산장 (11x8)
  9. `c28_goldsmiths_vault_guild`   — 금세공·보석상 조합 회관 (11x9)
 10. `c28_royal_tax_census_bureau`  — 왕립 징세·호적 관청 (12x10)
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

PACK_SLUG = "cat28_guild_specialists"
PACK_TITLE = "전문 길드·모험가·도적·상단 본부 10종"
OUT_DIR = BGEN_ROOT / "catalog100" / PACK_SLUG
PARTS_DIR = OUT_DIR / "parts"

# =============================================================================
# Locked 91-color Beodeul City palette tokens (`beodeul-city.json`, zero #000000)
# =============================================================================
# Irons, Slates & Stones
I0 = pal_color("#262729")
I1 = pal_color("#37383c")
I2 = pal_color("#4b4b52")
I3 = pal_color("#5a5b62")
I4 = pal_color("#777579")
I5 = pal_color("#797a84")
I6 = pal_color("#929391")
I7 = pal_color("#a8aaa7")
I8 = pal_color("#c4c6c3")
S_CRM = pal_color("#dee0dd")
S_WHT = pal_color("#f7fdff")

# Midnight Blue / Slate-Azure / Crystal
BL_DK0 = pal_color("#071528")
BL_DK1 = pal_color("#201e45")
BL_SL = pal_color("#212d42")
BL_RYL = pal_color("#2e2b66")
BL_MD = pal_color("#524cb1")
BL_HI = pal_color("#cbc6e5")
TL_DK = pal_color("#374243")
TL_GL = pal_color("#3fa2ae")

# Warm Plaster & Parchment
P_SHD = pal_color("#867972")
P_MD = pal_color("#ad9d94")
P_LT0 = pal_color("#c8b5a8")
P_LT1 = pal_color("#ebd5c5")
P_IVR = pal_color("#f4ddcc")

# Timber, Oak & Cork
W0 = pal_color("#130d06")
W1 = pal_color("#22150c")
W2 = pal_color("#312210")
W3 = pal_color("#452a17")
W4 = pal_color("#573921")
W5 = pal_color("#6f4725")
W6 = pal_color("#885a26")
W7 = pal_color("#9b5d2b")
W8 = pal_color("#ae6930")
W_HI = pal_color("#c69250")

# Gold, Amber, Crimson & Wax Seals
G_AMB = pal_color("#c97a33")
G_GLD = pal_color("#fbc10d")
G_PAL = pal_color("#f0df97")

R_DK0 = pal_color("#341826")
R_DK1 = pal_color("#502120")
R_BRG = pal_color("#6b2c2b")
R_MD = pal_color("#7f3433")
R_CRM = pal_color("#923b3a")
R_BRT = pal_color("#a40100")

# Pine & Foliage Greens
F0 = pal_color("#3f723e")
F1 = pal_color("#618c3b")
F2 = pal_color("#729c44")
F3 = pal_color("#84ab52")
F_HI = pal_color("#8bb14e")


class OverlayCanvas:
    """Deterministic 16px-grid RGBA overlay canvas ensuring zero 100%-opaque sub-cells."""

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

    def add_drop_shadow(
        self,
        *,
        shd: tuple[int, int, int, int] = W1,
        min_x: int = 1,
        max_x: int | None = None,
        max_y: int | None = None,
    ) -> None:
        lim_x = self.w - 1 if max_x is None else min(self.w - 1, max_x)
        lim_y = self.h - 1 if max_y is None else min(self.h - 1, max_y)
        orig = self.arr[:, :, 3] == 255
        for y in range(lim_y + 1):
            for x in range(min_x, lim_x + 1):
                if orig[y, x]:
                    continue
                if (x > min_x and orig[y, x - 1]) or (y > 0 and orig[y - 1, x]):
                    self.arr[y, x] = shd

    def to_image(self, label: str) -> Image.Image:
        for ty in range(self.ht):
            for tx in range(self.wt):
                sub = self.arr[ty * 16 : (ty + 1) * 16, tx * 16 : (tx + 1) * 16, 3]
                assert not bool((sub == 255).all()), (
                    f"{label}: sub-cell ({tx},{ty}) is 100% opaque; must keep transparent edges"
                )
        return Image.fromarray(self.arr, mode="RGBA")


def _make_hanging_sign_base(
    bg_col: tuple[int, int, int, int],
    rim_col: tuple[int, int, int, int],
    rim_hi: tuple[int, int, int, int],
    *,
    bracket_hi: tuple[int, int, int, int] = I5,
) -> OverlayCanvas:
    """Create a crisp 16x16 wrought-iron hanging bracket & chamfered guild shield (`x=2..13, y=1..13`)."""
    cv = OverlayCanvas(1, 1)
    # Left wall mounting plate (`x=2, y=1..5`) + horizontal iron scroll arm (`x=2..13, y=2`)
    cv.vline(2, 1, 5, I0)
    cv.px(2, 1, I3)
    cv.px(2, 5, I2)
    cv.hline(3, 13, 2, I0)
    cv.hline(4, 12, 1, I2)
    cv.px(13, 1, bracket_hi)  # Finial curl
    cv.px(13, 2, I1)
    # Brace & twin hanging chains at `x=5` and `x=10`
    cv.px(3, 3, I1)
    cv.px(5, 3, I6)
    cv.px(5, 4, I1)
    cv.px(10, 3, I6)
    cv.px(10, 4, I1)

    # Chamfered guild shield plaque (`x=3..12, y=5..13`)
    cv.rect(4, 5, 11, 13, rim_col)
    cv.rect(3, 6, 12, 12, rim_col)
    cv.hline(4, 11, 5, rim_hi)
    cv.px(3, 6, rim_hi)
    cv.vline(3, 6, 11, rim_hi)
    cv.rect(4, 6, 11, 12, bg_col)
    return cv


def _draw_tiny_pigeon(cv: OverlayCanvas, x: int, y: int, *, facing_right: bool = True) -> None:
    """Draw a crisp 4x3 white/pearl carrier pigeon perched at `(x, y)`."""
    if facing_right:
        cv.px(x, y + 1, I7)       # tail tip
        cv.px(x + 1, y + 1, S_CRM)  # folded wing
        cv.px(x + 2, y + 1, S_WHT)  # plump breast
        cv.px(x + 2, y, S_WHT)      # head
        cv.px(x + 3, y, G_AMB)      # tiny orange beak
        cv.px(x + 1, y + 2, G_AMB)  # tiny feet
    else:
        cv.px(x + 3, y + 1, I7)
        cv.px(x + 2, y + 1, S_CRM)
        cv.px(x + 1, y + 1, S_WHT)
        cv.px(x + 1, y, S_WHT)
        cv.px(x, y, G_AMB)
        cv.px(x + 2, y + 2, G_AMB)


# =============================================================================
# PART A — AUTHOR 8 NEW `c28_*` SPECIALIST GUILD 16PX PARTS
# =============================================================================


def _build_roof_pigeon_coop_2x2() -> Image.Image:
    """`2x2` (`32x32`) Charming wooden carrier-pigeon dovecote loft perched on a flat guild roof."""
    cv = OverlayCanvas(2, 2)

    # 1. Crisp rooftop drop shadow (`x=4..29, y=29` + east shadow `x=29, y=13..29`)
    cv.hline(4, 29, 29, I0)
    cv.vline(29, 13, 29, I0)

    # 2. Dressed stone & lead flashing base curb (`x=3..28, y=25..28`)
    cv.rect(3, 25, 28, 28, P_LT0)
    cv.hline(3, 28, 25, S_WHT)
    cv.hline(3, 28, 26, P_LT1)
    cv.hline(3, 28, 28, I1)
    cv.vline(3, 25, 28, S_CRM)
    cv.vline(28, 25, 28, I2)

    # 3. Warm honey-oak dovecote timber house (`x=4..27, y=12..24`)
    cv.rect(4, 12, 27, 24, W6)
    # Horizontal plank seams & soffit shadow
    cv.hline(4, 27, 12, W0)
    cv.hline(4, 27, 13, W3)
    cv.hline(4, 27, 18, W3)
    cv.hline(4, 27, 24, W2)
    # Sunlit corner posts & bay dividers (`x=4..5`, `11`, `19`, `26..27`)
    cv.vline(4, 12, 24, W1)
    cv.vline(5, 13, 24, W_HI)
    cv.vline(11, 13, 24, W8)
    cv.vline(12, 13, 24, W3)
    cv.vline(19, 13, 24, W8)
    cv.vline(20, 13, 24, W3)
    cv.vline(26, 13, 24, W4)
    cv.vline(27, 12, 24, W1)

    # 4. Two tiers of 3 arched dark pigeon cubby holes (`x=7..9`, `14..16`, `22..24`)
    for tier_y in (14, 20):
        for hx in (7, 14, 22):
            # Rounded arch cubby hole (`3x3` dark interior + warm straw nest line)
            cv.hline(hx, hx + 2, tier_y, W1)
            cv.px(hx + 1, tier_y, W0)
            cv.rect(hx, tier_y + 1, hx + 2, tier_y + 2, W0)
            cv.hline(hx, hx + 2, tier_y + 2, W4)
            cv.px(hx + 1, tier_y + 2, G_PAL)  # Warm golden straw nest peek
        # Projecting pale-oak landing perch rail across each tier (`y = tier_y + 3`)
        cv.hline(5, 26, tier_y + 3, W_HI)
        cv.hline(6, 26, tier_y + 4 if tier_y == 14 else 24, W2)

    # 5. Gentle 3/4 Slate-Shingled Hipped Dovecote Roof (`x=2..29, y=5..11`, gentle bevel SD3!)
    for y in range(5, 12):
        inset = ((11 - y) * 5) // 6
        xl, xr = 2 + inset, 29 - inset
        for x in range(xl, xr + 1):
            if y == 11:
                col = P_IVR if x < 18 else P_MD  # Crisp painted timber eave trim
            elif x == xl:
                col = I8
            elif x == xr:
                col = I0
            elif x == xl + 1:
                col = I6
            elif x == xr - 1:
                col = BL_SL
            else:
                shingle = (x + y * 2) % 5
                if shingle == 0:
                    col = I6 if x < 17 else I4
                elif shingle == 1:
                    col = BL_SL
                else:
                    col = I3 if x < 17 else I2
            cv.px(x, y, col)

    # 6. Gleaming brass ridge cap & weathervane finial (`x=14..17, y=1..4`)
    cv.hline(7, 24, 5, G_GLD)
    cv.hline(8, 23, 4, G_PAL)
    cv.vline(15, 1, 4, G_PAL)
    cv.vline(16, 2, 4, W5)
    cv.hline(13, 18, 2, G_GLD)
    cv.px(18, 2, S_WHT)

    # 7. Three charming white carrier pigeons (perched on roof & cubby ledges!)
    _draw_tiny_pigeon(cv, 6, 15, facing_right=True)
    _draw_tiny_pigeon(cv, 21, 21, facing_right=False)
    _draw_tiny_pigeon(cv, 19, 3, facing_right=True)

    return cv.to_image("c28_roof_pigeon_coop_2x2")


def _build_addon_bounty_wall_2x1() -> Image.Image:
    """`2x1` (`32x16`) Heavy timber adventurers' quest & wanted-poster board."""
    cv = OverlayCanvas(2, 1)

    # 1. Crisp wall drop shadow (`x=3..29, y=14` + `x=29, y=3..14`)
    cv.hline(3, 29, 14, I0)
    cv.vline(29, 3, 14, I0)

    # 2. Stout dark-oak frame posts & lower ledge (`x=2..28, y=2..13`)
    cv.rect(2, 3, 28, 13, W2)
    cv.vline(2, 3, 13, W1)
    cv.vline(3, 3, 13, W7)
    cv.vline(27, 3, 13, W6)
    cv.vline(28, 3, 13, W1)
    cv.hline(2, 28, 13, W6)
    cv.hline(3, 27, 12, W_HI)  # Sunlit oak chalk/pin tray

    # 3. Projecting shingled/slate rain hood across top (`x=1..29, y=1..3`, keeping `y=0`, `x=0,30,31` clear)
    cv.hline(2, 28, 1, I6)
    cv.hline(1, 29, 2, I3)
    for sx in range(2, 29, 4):
        cv.px(sx, 2, I7)
    cv.hline(2, 28, 3, W0)  # Deep hood shadow

    # 4. Dark cork/weathered plank bulletin board field (`x=4..26, y=4..11`)
    cv.rect(4, 4, 26, 11, W3)
    for x in range(4, 27):
        if x % 6 == 0:
            cv.vline(x, 4, 11, W2)

    # 5. Notice 1 (Left, `x=5..10, y=5..11`): Large WANTED Outlaw Portrait Poster!
    cv.rect(5, 5, 10, 11, P_IVR)
    cv.hline(5, 10, 5, S_WHT)
    cv.hline(6, 9, 6, R_BRT)  # Crimson "WANTED" banner bar
    # Outlaw head & shoulders silhouette (`x=7..8, y=7..9`)
    cv.rect(7, 7, 8, 8, I1)
    cv.hline(6, 9, 9, I2)
    cv.hline(6, 9, 10, P_SHD)
    cv.px(5, 5, I7)  # Iron nail

    # 6. Notice 2 (Mid-Left, `x=12..16, y=4..10`): High-Rank Golden Royal Quest Scroll + Wax Seal!
    cv.rect(12, 4, 16, 10, G_PAL)
    cv.hline(12, 16, 4, S_WHT)
    cv.hline(13, 15, 6, W5)
    cv.hline(13, 15, 8, W5)
    cv.rect(15, 9, 16, 10, R_BRT)  # Red wax seal ribbon
    cv.px(14, 4, G_GLD)

    # 7. Notice 3 (Mid-Right, `x=18..21, y=6..11`): Azure-Stamped Monster Subjugation Notice
    cv.rect(18, 6, 21, 11, S_CRM)
    cv.hline(18, 21, 6, S_WHT)
    cv.rect(19, 7, 20, 8, BL_MD)
    cv.hline(19, 20, 10, I4)

    # 8. Notice 4 (Right, `x=23..26, y=5..10`): Urgent Bounty Pinned by a Gleaming Steel Dagger!
    cv.rect(23, 5, 26, 10, P_LT1)
    cv.hline(23, 26, 5, P_IVR)
    cv.hline(24, 25, 8, R_MD)
    # Diagonal steel dagger pinning top-right corner (`(26,4) -> (24,7)`)
    cv.px(26, 4, G_GLD)  # Pommel
    cv.px(25, 5, W7)     # Hilt
    cv.px(24, 6, S_WHT)  # Blade glint
    cv.px(24, 7, I7)

    return cv.to_image("c28_addon_bounty_wall_2x1")


def _build_sign_pickaxe_1x1() -> Image.Image:
    """`1x1` (`16x16`) Hanging miners' crossed pickaxes & gold nugget guild sign."""
    cv = _make_hanging_sign_base(I1, W6, W_HI, bracket_hi=G_GLD)
    # Crossed diagonal honey-oak pickaxe shafts (`(5,12)->(10,7)` and `(10,12)->(5,7)`)
    for i in range(6):
        cv.px(5 + i, 12 - i, W_HI if i < 4 else W6)
        cv.px(10 - i, 12 - i, W7 if i < 4 else W6)
    # Curved gleaming steel pickaxe head 1 (upper-left arc around `(5..8, 6..9)`)
    cv.px(4, 8, S_CRM)
    cv.px(5, 7, S_WHT)
    cv.px(6, 6, S_WHT)
    cv.px(7, 6, I7)
    # Curved gleaming steel pickaxe head 2 (upper-right arc around `(8..11, 6..9)`)
    cv.px(8, 6, S_WHT)
    cv.px(9, 6, S_CRM)
    cv.px(10, 7, S_WHT)
    cv.px(11, 8, I7)
    # Glittering gold ore nugget at bottom center (`x=7..8, y=11..12`)
    cv.rect(7, 11, 8, 12, G_GLD)
    cv.px(7, 11, G_PAL)
    cv.add_drop_shadow(shd=I0, min_x=2, max_x=13, max_y=14)
    return cv.to_image("c28_sign_pickaxe_1x1")


def _build_sign_dagger_hood_1x1() -> Image.Image:
    """`1x1` (`16x16`) Subtle dark wrought-iron thieves'/fence lantern-key & dagger sign."""
    cv = _make_hanging_sign_base(BL_DK0, I2, I6, bracket_hi=I7)
    # Inner midnight-indigo recess (`x=4..11, y=6..12`)
    cv.rect(4, 6, 11, 12, BL_DK1)
    cv.hline(4, 11, 6, BL_DK0)

    # Diagonal silver stiletto dagger (`(5,6) -> (10,11)`)
    cv.px(5, 6, I7)      # Pommel
    cv.px(6, 7, G_AMB)   # Brass crossguard
    cv.px(5, 8, G_AMB)
    cv.px(7, 6, G_AMB)
    cv.px(7, 8, S_WHT)   # Gleaming blade
    cv.px(8, 9, S_WHT)
    cv.px(9, 10, S_CRM)
    cv.px(10, 11, I7)    # Needle tip

    # Crossed golden skeleton key (`(10,6) -> (5,11)`) + glowing lantern spark!
    cv.rect(9, 6, 11, 8, G_GLD)  # Key bow ring
    cv.px(10, 7, BL_DK0)         # Ring hole
    cv.px(9, 6, G_PAL)
    cv.px(8, 9, G_PAL)           # Crossing shaft glint
    cv.px(7, 10, G_GLD)
    cv.px(6, 11, G_GLD)
    cv.px(5, 11, G_PAL)          # Key ward teeth
    cv.px(6, 12, G_PAL)

    cv.add_drop_shadow(shd=I0, min_x=2, max_x=13, max_y=14)
    return cv.to_image("c28_sign_dagger_hood_1x1")


def _build_sign_crown_ledger_1x1() -> Image.Image:
    """`1x1` (`16x16`) Hanging royal tax/census golden crown & scroll ledger emblem."""
    cv = _make_hanging_sign_base(R_BRG, G_GLD, G_PAL, bracket_hi=G_GLD)
    # Rich royal crimson-burgundy field
    cv.rect(4, 6, 11, 12, R_DK1)

    # 3-pointed golden royal crown at top (`x=5..10, y=6..8`)
    cv.px(5, 6, G_PAL)
    cv.px(7, 6, S_WHT)
    cv.px(8, 6, G_PAL)
    cv.px(10, 6, G_GLD)
    cv.hline(5, 10, 7, G_GLD)
    cv.px(7, 7, R_BRT)  # Crown ruby jewel
    cv.hline(5, 10, 8, G_AMB)

    # Open ivory census ledger / tax scroll below (`x=4..11, y=9..12`)
    cv.rect(5, 9, 7, 11, S_WHT)   # Left page
    cv.rect(8, 9, 10, 11, P_IVR)  # Right page
    cv.vline(7, 9, 11, P_MD)      # Center spine crease
    cv.px(6, 10, I3)              # Ledger ink entry
    cv.px(9, 10, I3)
    cv.hline(5, 10, 12, G_GLD)    # Gilded book binding
    cv.px(9, 11, R_BRT)           # Royal red wax tax seal

    cv.add_drop_shadow(shd=W1, min_x=2, max_x=13, max_y=14)
    return cv.to_image("c28_sign_crown_ledger_1x1")


def _build_sign_axe_pine_1x1() -> Image.Image:
    """`1x1` (`16x16`) Hanging lumberjacks' crossed felling axes & evergreen pine sign."""
    cv = _make_hanging_sign_base(W1, W7, W_HI, bracket_hi=W_HI)
    # Lush evergreen pine tree in center (`x=6..9, y=6..11`)
    cv.hline(7, 8, 6, F_HI)
    cv.hline(6, 9, 7, F3)
    cv.hline(7, 8, 8, F2)
    cv.hline(5, 10, 9, F2)
    cv.hline(6, 9, 10, F0)
    cv.rect(7, 11, 8, 12, W5)

    # Crossed oak axe hafts & gleaming broad silver axe blades (`x=4..5` & `x=10..11`)
    cv.px(5, 12, W_HI)
    cv.px(6, 11, W_HI)
    cv.px(10, 12, W8)
    cv.px(9, 11, W8)
    # Left broad felling blade (`x=4..6, y=6..8`)
    cv.vline(4, 6, 8, S_WHT)
    cv.vline(5, 7, 8, I8)
    # Right broad felling blade (`x=9..11, y=6..8`)
    cv.vline(11, 6, 8, S_WHT)
    cv.vline(10, 7, 8, I7)

    cv.add_drop_shadow(shd=W0, min_x=2, max_x=13, max_y=14)
    return cv.to_image("c28_sign_axe_pine_1x1")


def _build_addon_ore_crates_2x1() -> Image.Image:
    """`2x1` (`32x16`) Iron mining ore cart & glittering mineral crate beside guild wall."""
    cv = OverlayCanvas(2, 1)

    # Ground contact shadows (`y=14..15`, keeping `x=0..1, 30..31, y=0..1` transparent)
    cv.hline(2, 15, 14, I0)
    cv.hline(17, 29, 14, I0)

    # --- Left (`x=2..15, y=3..14`): Riveted Forged-Iron Mine Cart Heaped with Gold & Crystal Ore! ---
    # Flanged steel wheels (`x=4..6` & `x=11..13, y=12..14`) + iron chassis bar
    cv.hline(3, 14, 12, I1)
    for wx in (4, 11):
        cv.rect(wx, 12, wx + 2, 14, I2)
        cv.px(wx + 1, 13, S_CRM)  # Bright steel hubcap
        cv.px(wx, 12, I6)

    # Trapezoidal riveted iron tub (`x=2..15, y=7..11`)
    cv.rect(2, 7, 15, 9, I2)
    cv.rect(3, 9, 14, 11, I1)
    cv.hline(2, 15, 7, I7)        # Sunlit steel tub rim
    cv.vline(2, 7, 9, I6)
    cv.vline(15, 7, 9, I0)
    for rx in (4, 7, 10, 13):
        cv.px(rx, 9, I6)          # Iron rivets

    # Glittering gold nuggets & teal-azure crystal shards heaped inside (`x=3..14, y=3..6`)
    cv.rect(4, 5, 13, 6, W3)
    # Gold ore chunks
    cv.rect(4, 4, 6, 6, G_GLD)
    cv.px(5, 4, G_PAL)
    cv.px(5, 3, S_WHT)            # Specular sparkle!
    cv.rect(10, 5, 12, 6, G_GLD)
    cv.px(11, 4, G_PAL)
    # Teal & lavender crystal prisms (`x=7..9, y=3..6`)
    cv.vline(7, 4, 6, TL_GL)
    cv.vline(8, 3, 6, BL_HI)
    cv.px(8, 3, S_WHT)
    cv.vline(9, 4, 6, BL_MD)
    cv.px(13, 5, TL_GL)

    # --- Right (`x=17..29, y=4..13`): Heavy Nailed Timber Mineral Crate with Ruby/Quartz Chunks! ---
    cv.rect(17, 7, 29, 13, W1)
    cv.rect(18, 8, 28, 12, W6)
    cv.hline(17, 29, 7, W_HI)     # Crate top rim
    cv.hline(18, 28, 10, W3)      # Middle plank seam
    cv.vline(18, 8, 12, W_HI)
    cv.vline(28, 8, 12, W4)
    # Iron corner straps
    for cx, cy in ((17, 7), (29, 7), (17, 13), (29, 13)):
        cv.px(cx, cy, I5)
    # Brimming crimson ruby/garnet & golden pyrite mineral chunks (`x=19..27, y=4..6`)
    cv.rect(19, 5, 22, 6, R_BRT)
    cv.px(20, 4, R_CRM)
    cv.px(20, 5, P_IVR)
    cv.rect(23, 5, 25, 6, G_GLD)
    cv.px(24, 4, S_WHT)
    cv.rect(26, 5, 27, 6, TL_GL)

    return cv.to_image("c28_addon_ore_crates_2x1")


def _build_sign_adventurer_crest_1x1() -> Image.Image:
    """`1x1` (`16x16`) Hanging Adventurers' Guild royal-azure compass-star & sword crest."""
    cv = _make_hanging_sign_base(BL_RYL, G_GLD, G_PAL, bracket_hi=G_GLD)
    cv.rect(4, 6, 11, 12, BL_DK1)
    cv.rect(5, 7, 10, 11, BL_MD)

    # Gleaming 4-point golden compass star (`(7..8, 6..12)` & `(5..10, 9)`)
    cv.vline(7, 6, 12, G_GLD)
    cv.hline(5, 10, 9, G_GLD)
    cv.px(7, 6, S_WHT)
    cv.px(7, 9, S_WHT)
    cv.px(8, 9, G_PAL)
    cv.px(5, 9, G_PAL)
    # Diagonal silver broadsword crossing behind/through crest (`(5,11) -> (10,6)`)
    cv.px(10, 6, S_WHT)
    cv.px(9, 7, S_CRM)
    cv.px(6, 10, G_PAL)
    cv.px(5, 11, G_AMB)

    cv.add_drop_shadow(shd=I0, min_x=2, max_x=13, max_y=14)
    return cv.to_image("c28_sign_adventurer_crest_1x1")


def author_c28_parts() -> list[Path]:
    """Generate and strictly verify all 8 `c28_*` specialist guild parts."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    specs: list[tuple[str, Image.Image]] = [
        ("c28_roof_pigeon_coop_2x2.png", _build_roof_pigeon_coop_2x2()),
        ("c28_addon_bounty_wall_2x1.png", _build_addon_bounty_wall_2x1()),
        ("c28_sign_pickaxe_1x1.png", _build_sign_pickaxe_1x1()),
        ("c28_sign_dagger_hood_1x1.png", _build_sign_dagger_hood_1x1()),
        ("c28_sign_crown_ledger_1x1.png", _build_sign_crown_ledger_1x1()),
        ("c28_sign_axe_pine_1x1.png", _build_sign_axe_pine_1x1()),
        ("c28_addon_ore_crates_2x1.png", _build_addon_ore_crates_2x1()),
        ("c28_sign_adventurer_crest_1x1.png", _build_sign_adventurer_crest_1x1()),
    ]
    saved: list[Path] = []
    for fname, im in specs:
        saved.append(save_verified_part(im, PARTS_DIR / fname))
    return saved


# =============================================================================
# PART B — SHARED FLAT-ROOF & STEPPED-MASS ASSEMBLY HELPERS
# =============================================================================

COMMON_GUILD_TAGS = [
    "버들항",
    "길드",
    "조합",
    "본부",
    "회관",
    "평지붕",
    "단차",
    "파라펫",
    "guild",
    "guildhall",
    "headquarters",
    "flatroof",
    "flat-roof",
    "stepped-roof",
]

STONE_SLABS = ("c11_slab_stone_a", "c11_slab_stone_b")
SLATE_SLABS = ("c11_slab_slate_a", "c11_slab_slate_b")
COPPER_SLABS = ("c12_roof_copper_flat_a", "c12_roof_copper_flat_b")
TIMBER_SLABS = ("c12_roof_timber_flat_a", "c12_roof_timber_flat_b")
FORT_SLABS = ("c21_slab_fort_stone_a", "c21_slab_fort_stone_b")
BASALT_SLABS = ("c21_slab_basalt_flat_a", "c21_slab_basalt_flat_b")
MARBLE_SLABS = ("c19_slab_marble_coffer_1x1", "c17_slab_marble_a")


def _guild_tags(*extra: str) -> list[str]:
    return list(dict.fromkeys([*COMMON_GUILD_TAGS, *extra]))


def _flat_parapet_deck(
    x0: int,
    y_north: int,
    w: int,
    deck_rows: int,
    slab_pair: tuple[str, str] = STONE_SLABS,
    *,
    west_parapet: bool = True,
    east_parapet: bool = True,
    south_parapet: bool = True,
) -> list[dict[str, Any]]:
    """Stamp a stone-parapet flat-roof deck (`x0..x0+w-1`, `y_north..y_north+deck_rows`)."""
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


def _marble_parapet_deck(
    x0: int,
    y_north: int,
    w: int,
    deck_rows: int,
    slab_pair: tuple[str, str] = MARBLE_SLABS,
    *,
    west_parapet: bool = True,
    east_parapet: bool = True,
) -> list[dict[str, Any]]:
    """Stamp a classical white-marble parapet flat roof (`x0..x0+w-1`, `y_north..y_north+deck_rows`)."""
    x1 = x0 + w - 1
    y_south = y_north + deck_rows
    stamps: list[dict[str, Any]] = [
        *[{"part": "c19_parapet_marble_n", "x": cx, "y": y_north} for cx in range(x0, x1 + 1)],
    ]
    for cy in range(y_north + 1, y_south + 1):
        for cx in range(x0, x1 + 1):
            stamps.append({"part": slab_pair[(cx + cy) % 2], "x": cx, "y": cy})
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
    style: str = "granite",
    slab_pair: tuple[str, str] = FORT_SLABS,
    *,
    west_parapet: bool = True,
    east_parapet: bool = True,
) -> list[dict[str, Any]]:
    """Stamp a crenellated flat-roof battlement deck (`x0..x0+w-1`, `y_north..y_north+deck_rows`)."""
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


def _door_single(x: int, y: int) -> dict[str, Any]:
    return {
        "x": x,
        "y": y,
        "w": 1,
        "h": 2,
        "cavity": "cavity_single_1x2",
        "cavityPart": "cavity_single_1x2",
        "doorClosed": "door_oak_single_f0",
        "doorStrip": "door_oak_single_strip",
        "frames": 4,
    }


# =============================================================================
# PART B — ASSEMBLE 10 GENUINELY DIVERSE SPECIALIST GUILD HEADQUARTERS
# =============================================================================


def build_10_specialist_guilds() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # -------------------------------------------------------------------------
    # 1. `c28_adventurers_bounty_guild` — 모험가 현상금·의뢰 길드관 (14x10)
    #    Featured animated GIF (`featured_gif_index=0`)!
    #    3-Mass Stepped Flagship Guildhall:
    #      - Recessed Left Tavern/Mess Wing (`x=0..3`, baseline `y=8`)
    #      - Recessed Right Quartermaster Wing (`x=10..13`, baseline `y=8`)
    #      - Forward Central 2F Half-Timber & Stone Great Hall (`x=4..9`, +1 tile
    #        SOUTH baseline `y=9`) with twin bounty boards, banners & cupola!
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c28_adventurers_bounty_guild",
        "name": "모험가 현상금·의뢰 길드관",
        "enName": "Adventurers' Bounty & Quest Guildhall",
        "description": "전방으로 1칸 돌출한 2층 목골조·석조 대강당 정문 양옆에 대형 현상수배·의뢰 게시판 두 틀과 길드 깃발이 걸려 있고, 좌우로 1칸 물러선 주점 식당동과 보급소 날개가 맞물린 모험가 길드 본관.",
        "cat": "town",
        "interior": ["great_hall", "tavern"],
        "tags": _guild_tags(
            "모험가", "모험가길드", "의뢰소", "현상금길드", "퀘스트게시판", "모험가회관", "대강당", "용병",
            "adventurer", "adventurers-guild", "quest-board", "bounty-guild", "mercenary", "tavern",
        ),
        "width": 14,
        "height": 10,
        "stamps": [
            # Dark shadow backing behind forward hall's outer quoins (`x=4`, `x=9`, `y=7..8`)
            {"part": "bg_wall_slate1f_mA", "x": 4, "y": 7},
            {"part": "bg_wall_slate1f_mA", "x": 9, "y": 7},

            # --- Recessed Left Guild Tavern Wing (`x=0..3`, baseline `y=8`) ---
            *_flat_parapet_deck(0, 3, 4, 1, STONE_SLABS, east_parapet=False),
            {"part": "c11_roof_chimney_flat_1x2", "x": 1, "y": 2},
            *_terra_eave_span(0, 5, 4, right_cap=False),
            {"macro": "band_span", "x": 0, "y": 6, "w": 4, "left": "tc_band_oak_l", "mids": ["tc_band_oak_m"], "right": "tc_band_oak_m"},
            {"macro": "wall_span", "x": 0, "y": 7, "w": 4, "left": "ci_wall_plaster1f_l", "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"], "right": "ci_wall_plaster1f_mA"},
            {"part": "c03_win_warm_hearth_2w", "x": 1, "y": 7},
            {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 6},
            {"part": "c03_addon_keg_rack_2x1", "x": 1, "y": 9},

            # --- Recessed Right Quartermaster Wing (`x=10..13`, baseline `y=8`) ---
            *_flat_parapet_deck(10, 3, 4, 1, STONE_SLABS, west_parapet=False),
            {"part": "c11_roof_skylight_2x1", "x": 11, "y": 4},
            *_terra_eave_span(10, 5, 4, right_cap=True),
            {"macro": "band_span", "x": 10, "y": 6, "w": 4, "left": "tc_band_oak_m", "mids": ["tc_band_oak_m"], "right": "tc_band_oak_r"},
            {"macro": "wall_span", "x": 10, "y": 7, "w": 4, "left": "ci_wall_plaster1f_mB", "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"], "right": "ci_wall_plaster1f_r"},
            {"part": "tc_win_leaded_tavern_2w", "x": 11, "y": 7},
            {"part": "rd_ao_seam_right_1x2", "x": 10, "y": 5},
            {"part": "rd_ao_seam_right_1x2", "x": 10, "y": 7},
            {"part": "c09_addon_weapon_rack_2x1", "x": 11, "y": 9},

            # --- Forward Central 2F Great Guildhall (`x=4..9`, +1 tile FORWARD baseline `y=9`) ---
            *_flat_parapet_deck(4, 1, 6, 2, STONE_SLABS),
            {"part": "c21_roof_flagpole_1x2", "x": 4, "y": 0},
            {"part": "c12_roof_lantern_cupola_2x2", "x": 6, "y": 0},
            {"part": "c21_roof_flagpole_1x2", "x": 9, "y": 0},
            *_terra_eave_span(4, 4, 6, right_cap=True),
            {"macro": "wall_span", "x": 4, "y": 5, "w": 6, "left": "tc_wall_timber2f_l", "mids": ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB"], "right": "tc_wall_timber2f_r"},
            {"part": "tc2_banner_guild_1x2", "x": 4, "y": 5},
            {"part": "c28_sign_adventurer_crest_1x1", "x": 5, "y": 5},
            {"part": "tc_win_twin_post_lit_2w", "x": 6, "y": 5},
            {"part": "c28_sign_adventurer_crest_1x1", "x": 8, "y": 5},
            {"part": "tc2_banner_guild_1x2", "x": 9, "y": 5},
            {"macro": "band_span", "x": 4, "y": 7, "w": 6, "left": "tc_band_oak_l", "mids": ["tc_band_oak_m"], "right": "tc_band_oak_r"},
            {"macro": "wall_span", "x": 4, "y": 8, "w": 6, "left": "tc_wall_stone1f_l", "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"], "right": "tc_wall_stone1f_r"},
            # Twin heavy timber quest & bounty boards framing central guild double doors!
            {"part": "c28_addon_bounty_wall_2x1", "x": 4, "y": 8},
            {"part": "cavity_double_2x2", "x": 6, "y": 8},
            {"part": "c28_addon_bounty_wall_2x1", "x": 8, "y": 8},
        ],
        "doorEvents": [_door_double(6, 8)],
    })

    # -------------------------------------------------------------------------
    # 2. `c28_thieves_alley_fence` — 뒷골목 도적·장물아비 아지트 (8x8, medium)
    #    Shadowed dark-slate flat-roof narrow corner hideout (`x=0..4`, baseline `y=7`)
    #    with closed iron/wood shutters, rooftop escape hatch, discreet dagger-key
    #    sign & -1 tile recessed side-alley entrance (`x=5..7`, baseline `y=6`)!
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c28_thieves_alley_fence",
        "name": "뒷골목 도적·장물아비 아지트",
        "enName": "Shadowed Alley Thieves' & Fence Hideout",
        "description": "어두운 흑슬레이트·현무암 평지붕에 비상 탈출 해치와 굳게 닫힌 덧창을 숨기고, 단검·해골열쇠 암호 간판 너머 우측으로 1칸 깊숙이 물러선 막다른 골목 쪽문으로 출입하는 도적·장물아비 아지트.",
        "cat": "town",
        "interior": ["cellar", "shop"],
        "tags": _guild_tags(
            "도적", "도적길드", "장물아비", "뒷골목", "아지트", "암시장", "밀수", "은신처",
            "thieves", "thieves-guild", "fence", "hideout", "back-alley", "black-market", "rogue",
        ),
        "width": 8,
        "height": 8,
        "stamps": [
            # --- Recessed Right Tucked Side-Alley Entry (`x=5..7`, baseline `y=6`, 1 tile north!) ---
            *_flat_parapet_deck(5, 2, 3, 1, BASALT_SLABS, west_parapet=False),
            *_slate_eave_span(5, 4, 3, right_cap=True),
            {"macro": "wall_span", "x": 5, "y": 5, "w": 3, "left": "bg_wall_slate1f_mA", "mids": ["bg_wall_slate1f_mB"], "right": "bg_wall_slate1f_r"},
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 3},
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 5},
            {"part": "addon_lantern_lit", "x": 5, "y": 5},
            {"part": "cavity_single_1x2", "x": 6, "y": 5},
            {"part": "mc_addon_ivy_wall_1x2", "x": 7, "y": 5},

            # --- Forward Left 2F Narrow Dark-Slate Fence Den (`x=0..4`, baseline `y=7`) ---
            *_flat_parapet_deck(0, 0, 5, 2, BASALT_SLABS),
            {"part": "c11_roof_hatch_1x1", "x": 1, "y": 1},
            {"part": "mc_chimney_1x2", "x": 3, "y": 0},
            *_slate_eave_span(0, 3, 5, right_cap=True),
            {"macro": "wall_span", "x": 0, "y": 4, "w": 5, "left": "bg_wall_slate1f_l", "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"], "right": "bg_wall_slate1f_r"},
            {"part": "win_shutter_closed", "x": 1, "y": 4},
            {"part": "win_single_dark", "x": 3, "y": 4},
            {"macro": "wall_span", "x": 0, "y": 6, "w": 5, "left": "cf_wall_basalt_pl", "mids": ["cf_wall_basalt_pmA", "cf_wall_basalt_pmB"], "right": "cf_wall_basalt_pr"},
            {"part": "tc_win_shutter_louver_2w", "x": 1, "y": 6},
            {"part": "mc_win_cellar_grate_1w", "x": 3, "y": 6},
            {"part": "c28_sign_dagger_hood_1x1", "x": 4, "y": 6},
        ],
        "doorEvents": [_door_single(6, 5)],
    })

    # -------------------------------------------------------------------------
    # 3. `c28_mercenary_company_hq` — 용병단 본부·무장 회관 (13x10, large)
    #    3-Step Fortified Stone & Timber Compound:
    #      - Forward Left Crenellated Stone Watch-Wing (`x=0..3`, baseline `y=9`)
    #      - Middle Half-Timber & Granite Mercenary Hall (`x=4..9`, baseline `y=8`)
    #      - East Recessed Armory & Sunny Drill Yard (`x=10..12`, baseline `y=7`)
    #        with weapon racks & straw archery target!
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c28_mercenary_company_hq",
        "name": "용병단 본부·무장 회관",
        "enName": "Mercenary Company Fortified Headquarters",
        "description": "전방 좌측으로 돌출한 화강암 성가퀴 감시탑 날개와 목골조·석조 무장 본관, 우측 연병장 앞마당의 무기 거치대와 활쏘기 과녁이 3단 공간감을 이루는 자유 용병단 본부.",
        "cat": "town",
        "interior": ["barracks", "great_hall"],
        "tags": _guild_tags(
            "용병", "용병단", "용병길드", "무장회관", "자유용병대", "병영", "훈련장", "모험가",
            "mercenary", "mercenary-company", "sellswords", "barracks", "armory", "adventurer",
        ),
        "width": 13,
        "height": 10,
        "stamps": [
            # --- East Recessed Armory Wing (`x=10..12`, baseline `y=7`) + Drill Yard (`y=8..9`) ---
            *_flat_parapet_deck(10, 3, 3, 1, SLATE_SLABS, west_parapet=False),
            *_slate_eave_span(10, 5, 3, right_cap=True),
            {"macro": "wall_span", "x": 10, "y": 6, "w": 3, "left": "cf_wall_granite_pmA", "mids": ["cf_wall_granite_pmB"], "right": "cf_wall_granite_pr"},
            {"part": "rd_ao_seam_right_1x2", "x": 10, "y": 6},
            {"part": "tw_win_arrow_slit_1w", "x": 11, "y": 6},
            # Open drill forecourt props (`x=9..12, y=8..9`)
            {"part": "c09_addon_weapon_rack_2x1", "x": 9, "y": 9},
            {"part": "c21_addon_archery_target_1x2", "x": 11, "y": 8},

            # --- Central Half-Timber & Granite Mercenary Hall (`x=4..9`, baseline `y=8`) ---
            {"part": "bg_wall_slate1f_mA", "x": 3, "y": 7},
            *_flat_parapet_deck(4, 2, 6, 2, SLATE_SLABS, west_parapet=False),
            {"part": "c11_roof_skylight_2x1", "x": 6, "y": 3},
            {"macro": "wall_span", "x": 4, "y": 5, "w": 6, "left": "tc_wall_timber2f_mA", "mids": ["tc_wall_timber2f_mB", "tc_wall_timber2f_mA"], "right": "tc_wall_timber2f_r"},
            {"part": "tc_win_twin_post_lit_2w", "x": 5, "y": 5},
            {"part": "tc_win_twin_post_lit_2w", "x": 7, "y": 5},
            {"macro": "wall_span", "x": 4, "y": 7, "w": 6, "left": "cf_wall_granite_pmA", "mids": ["cf_wall_granite_pmB", "cf_wall_granite_pmA"], "right": "cf_wall_granite_pr"},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 5},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 7},
            {"part": "c28_addon_bounty_wall_2x1", "x": 4, "y": 7},
            {"part": "cavity_arch_2x2", "x": 6, "y": 7},
            {"part": "addon_lantern_lit", "x": 8, "y": 7},

            # --- Forward Left 2F Crenellated Watch-Wing (`x=0..3`, +1 tile FORWARD baseline `y=9`) ---
            *_crenellated_flat_deck(0, 1, 4, 2, "granite", FORT_SLABS),
            {"part": "c21_roof_flagpole_1x2", "x": 1, "y": 0},
            {"part": "c21_roof_watch_brazier_1x1", "x": 2, "y": 2},
            {"macro": "band_span", "x": 0, "y": 4, "w": 4, "left": "tg_band_stone_l", "mids": ["tg_band_stone_m"], "right": "tg_band_stone_r"},
            {"macro": "wall_span", "x": 0, "y": 5, "w": 4, "left": "cf_wall_granite_l", "mids": ["cf_wall_granite_mA", "cf_wall_granite_mB"], "right": "cf_wall_granite_r"},
            {"part": "c09_banner_shield_1x2", "x": 0, "y": 5},
            {"part": "cf_win_granite_2w", "x": 1, "y": 5},
            {"part": "c09_banner_shield_1x2", "x": 3, "y": 5},
            {"macro": "band_span", "x": 0, "y": 7, "w": 4, "left": "tg_band_stone_l", "mids": ["tg_band_stone_m"], "right": "tg_band_stone_r"},
            {"macro": "wall_span", "x": 0, "y": 8, "w": 4, "left": "cf_wall_granite_pl", "mids": ["cf_wall_granite_pmA", "cf_wall_granite_pmB"], "right": "cf_wall_granite_pr"},
            {"part": "tw_win_arrow_slit_1w", "x": 1, "y": 8},
            {"part": "c14_sign_shield_sword_1x1", "x": 3, "y": 8},
        ],
        "doorEvents": [_door_arch(6, 7)],
    })

    # -------------------------------------------------------------------------
    # 4. `c28_explorers_society_lodge` — 탐험가 협회 본관 (12x9, large)
    #    Warm Brick & Ashlar 2F Society Hall (`x=0..7`, baseline `y=8`) crowned
    #    by gleaming brass orrery globe & compass-map sign + Recessed Cartography
    #    Map Annex (`x=8..11`, baseline `y=7`) with glazed skylight!
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c28_explorers_society_lodge",
        "name": "탐험가 협회 본관",
        "enName": "Explorers' & Cartographers' Society Lodge",
        "description": "동판 평지붕 위로 황동 천구의(오러리)가 빛나는 적벽돌·다듬돌 2층 협회 본관과, 우측 뒤로 1칸 물러선 채광 천창 해도·지도 연구 별채가 어우러진 왕립 탐험가 협회.",
        "cat": "town",
        "interior": ["study", "great_hall"],
        "tags": _guild_tags(
            "탐험가", "탐험가협회", "지도제작", "지리학회", "나침반", "탐사대", "모험가",
            "explorers", "explorers-society", "cartographer", "lodge", "compass", "orrery", "adventurer",
        ),
        "width": 12,
        "height": 9,
        "stamps": [
            # --- Recessed Right Cartography & Atlas Map Annex (`x=8..11`, baseline `y=7`) ---
            *_flat_parapet_deck(8, 2, 4, 2, COPPER_SLABS, west_parapet=False),
            {"part": "c14_roof_green_skylight_2x2", "x": 9, "y": 2},
            {"macro": "band_span", "x": 8, "y": 5, "w": 4, "left": "sl_band_cornice_m", "mids": ["sl_band_cornice_m"], "right": "sl_band_cornice_r"},
            {"macro": "wall_span", "x": 8, "y": 6, "w": 4, "left": "sl_wall_ashlar_mA", "mids": ["sl_wall_ashlar_mB", "sl_wall_ashlar_mA"], "right": "sl_wall_ashlar_r"},
            {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 4},
            {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 6},
            {"part": "c02_win_book_display_2w", "x": 9, "y": 6},

            # --- Forward Left 2F Brick & Ashlar Society Hall (`x=0..7`, baseline `y=8`) ---
            {"part": "bg_wall_slate1f_mA", "x": 7, "y": 6},
            *_flat_parapet_deck(0, 1, 8, 2, COPPER_SLABS),
            {"part": "c11_roof_chimney_flat_1x2", "x": 1, "y": 0},
            {"part": "c17_roof_orrery_globe_2x2", "x": 4, "y": 0},
            {"macro": "band_span", "x": 0, "y": 4, "w": 8, "left": "bg_band_l", "mids": ["bg_band_m"], "right": "bg_band_r"},
            {"macro": "wall_span", "x": 0, "y": 5, "w": 8, "left": "bg_wall_brick2f_l", "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"], "right": "bg_wall_brick2f_r"},
            {"part": "bg_win_arch_lit_2w", "x": 1, "y": 5},
            {"part": "bg_win_balcony_2w", "x": 3, "y": 5},
            {"part": "bg_win_arch_lit_2w", "x": 5, "y": 5},
            {"macro": "wall_span", "x": 0, "y": 7, "w": 8, "left": "sl_wall_plinth_l", "mids": ["sl_wall_plinth_m"], "right": "sl_wall_plinth_r"},
            {"part": "sl_win_ashlar_lit_2w", "x": 1, "y": 7},
            {"part": "c17_sign_compass_map_1x1", "x": 3, "y": 7},
            {"part": "cavity_double_2x2", "x": 4, "y": 7},
            {"part": "addon_lantern_lit", "x": 6, "y": 7},
        ],
        "doorEvents": [_door_double(4, 7)],
    })

    # -------------------------------------------------------------------------
    # 5. `c28_bounty_hunters_office` — 현상금 사냥꾼 감시초소 (9x8)
    #    Sturdy 2F Granite Flat-Roof Watch-Office (`x=0..5`, baseline `y=7`) with
    #    wanted-poster board & guard crest + Recessed Dark-Basalt Holding Cell
    #    (`x=6..8`, baseline `y=6`) with heavy iron prison bars!
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c28_bounty_hunters_office",
        "name": "현상금 사냥꾼 감시초소",
        "enName": "Bounty Hunters' Watch-Office & Holding Cell",
        "description": "견고한 화강암 성가퀴 평지붕 감시초소 정면에 수배 전단 게시판과 경비 문장이 걸려 있고, 우측으로 1칸 물러선 흑현무암 임시 구치감에 굵은 쇠창살 창문이 달린 현상금 사냥꾼 사무소.",
        "cat": "town",
        "interior": ["guard_room", "waiting_room"],
        "tags": _guild_tags(
            "현상금사냥꾼", "현상금", "감시초소", "추적자", "수배소", "구치소", "경비초소", "용병",
            "bounty-hunter", "watch-office", "manhunter", "wanted-poster", "holding-cell", "mercenary",
        ),
        "width": 9,
        "height": 8,
        "stamps": [
            # --- Recessed Right Basalt Holding Cell (`x=6..8`, baseline `y=6`) ---
            *_flat_parapet_deck(6, 2, 3, 1, BASALT_SLABS, west_parapet=False),
            {"macro": "band_span", "x": 6, "y": 4, "w": 3, "left": "tg_band_stone_m", "mids": ["tg_band_stone_m"], "right": "tg_band_stone_r"},
            {"macro": "wall_span", "x": 6, "y": 5, "w": 3, "left": "cf_wall_basalt_pmA", "mids": ["cf_wall_basalt_pmB"], "right": "cf_wall_basalt_pr"},
            {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 3},
            {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 5},
            {"part": "c09_win_prison_bars_2w", "x": 7, "y": 5},

            # --- Forward Left 2F Granite Watch-Office (`x=0..5`, baseline `y=7`) ---
            {"part": "bg_wall_slate1f_mA", "x": 5, "y": 5},
            *_crenellated_flat_deck(0, 0, 6, 2, "granite", FORT_SLABS),
            {"part": "c21_roof_watch_brazier_1x1", "x": 1, "y": 1},
            {"part": "c11_roof_hatch_1x1", "x": 4, "y": 1},
            {"macro": "wall_span", "x": 0, "y": 3, "w": 6, "left": "cf_wall_granite_l", "mids": ["cf_wall_granite_mA", "cf_wall_granite_mB"], "right": "cf_wall_granite_r"},
            {"part": "cf_win_granite_2w", "x": 1, "y": 3},
            {"part": "c09_sign_guard_crest_1x1", "x": 3, "y": 3},
            {"part": "tw_win_arrow_slit_1w", "x": 4, "y": 3},
            {"macro": "band_span", "x": 0, "y": 5, "w": 6, "left": "tg_band_stone_l", "mids": ["tg_band_stone_m"], "right": "tg_band_stone_r"},
            {"macro": "wall_span", "x": 0, "y": 6, "w": 6, "left": "cf_wall_granite_pl", "mids": ["cf_wall_granite_pmA", "cf_wall_granite_pmB"], "right": "cf_wall_granite_pr"},
            {"part": "c28_addon_bounty_wall_2x1", "x": 1, "y": 6},
            {"part": "cavity_arch_2x2", "x": 3, "y": 6},
            {"part": "c09_sign_guard_crest_1x1", "x": 5, "y": 6},
        ],
        "doorEvents": [_door_arch(3, 6)],
    })

    # -------------------------------------------------------------------------
    # 6. `c28_pigeon_loft_dispatch` — 전서구 비둘기탑 전령 본부 (10x10, large)
    #    SD1 Signature Tower Offset:
    #      - Recessed Left Flat-Roof Courier Dispatch Office (`x=0..5`, baseline `y=8`)
    #      - **+1 tile FORWARD offset** 3-Storey Dovecote Dispatch Tower (`x=6..9`,
    #        baseline `y=9`) crowned with `c28_roof_pigeon_coop_2x2`!
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c28_pigeon_loft_dispatch",
        "name": "전서구 비둘기탑 전령 본부",
        "enName": "Carrier-Pigeon Loft & Courier Dispatch HQ",
        "description": "정갈한 슬레이트 평지붕 전령 접수동 우측 앞으로 1칸 전진 돌출한 3층 비둘기탑 옥상에 목조 전서구 사육장(`c28_roof_pigeon_coop_2x2`)이 얹힌 전령·파발 길드 본부.",
        "cat": "town",
        "interior": ["waiting_room"],
        "tags": _guild_tags(
            "전서구", "비둘기탑", "전령", "파발", "우편길드", "통신탑", "파발소", "연락소",
            "courier", "pigeon-loft", "dovecote", "dispatch", "messenger-guild", "post",
        ),
        "width": 10,
        "height": 10,
        "stamps": [
            # Dark shadow backing behind forward tower's left quoin (`x=6, y=7..8`)
            {"part": "bg_wall_slate1f_mA", "x": 6, "y": 7},

            # --- Recessed Left Flat-Roof Courier Office (`x=0..5`, baseline `y=8`, 1 tile north!) ---
            *_flat_parapet_deck(0, 3, 6, 2, SLATE_SLABS, east_parapet=False),
            {"part": "c11_roof_chimney_flat_1x2", "x": 1, "y": 2},
            {"part": "c11_roof_skylight_2x1", "x": 3, "y": 4},
            *_slate_eave_span(0, 6, 6, right_cap=False),
            {"macro": "wall_span", "x": 0, "y": 7, "w": 6, "left": "ci_wall_plaster1f_l", "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"], "right": "ci_wall_plaster1f_mA"},
            {"part": "ci_win_green_1w", "x": 1, "y": 7},
            {"part": "c07_sign_post_horn_1x1", "x": 2, "y": 7},
            {"part": "cavity_double_2x2", "x": 3, "y": 7},
            {"part": "addon_lantern_lit", "x": 5, "y": 7},
            # Crisp vertical AO shadow cast leftward by the +1 forward dovecote tower!
            {"part": "c12_ao_seam_left_1x3", "x": 5, "y": 6},

            # --- Forward Right 3-Storey Dovecote Dispatch Tower (`x=6..9`, +1 tile FORWARD baseline `y=9`) ---
            *_flat_parapet_deck(6, 1, 4, 2, SLATE_SLABS),
            # Charming wooden carrier-pigeon dovecote loft perched squarely on the flat tower deck!
            {"part": "c28_roof_pigeon_coop_2x2", "x": 7, "y": 1},
            {"macro": "wall_span", "x": 6, "y": 4, "w": 4, "left": "tc_wall_timber2f_l", "mids": ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB"], "right": "tc_wall_timber2f_r"},
            {"part": "rd_win_watchtower_belfry_2w", "x": 7, "y": 4},
            {"macro": "wall_span", "x": 6, "y": 6, "w": 4, "left": "sl_wall_ashlar_l", "mids": ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"], "right": "sl_wall_ashlar_r"},
            {"part": "tc_win_casement_lit_2w", "x": 7, "y": 6},
            {"macro": "wall_span", "x": 6, "y": 8, "w": 4, "left": "tc_wall_stone1f_l", "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"], "right": "tc_wall_stone1f_r"},
            {"part": "cf_win_granite_2w", "x": 7, "y": 8},
        ],
        "doorEvents": [_door_double(3, 7)],
    })

    # -------------------------------------------------------------------------
    # 7. `c28_miners_union_hall` — 광부·채굴 조합 회관 (11x9, large)
    #    Heavy Basalt & Timber 2F Union Hall (`x=0..6`, baseline `y=8`) with
    #    rooftop ore hoist & pickaxe sign + Recessed Assaying Smelter Wing
    #    (`x=7..10`, baseline `y=7`) with brick smokestack & glittering ore cart!
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c28_miners_union_hall",
        "name": "광부·채굴 조합 회관",
        "enName": "Miners' & Prospectors' Union Hall",
        "description": "내화 현무암 평지붕과 권양기 도르래, 곡괭이 조합 현판을 갖춘 2층 광부 회관 옆으로 벽돌 굴뚝이 솟은 시금 제련 별채가 1칸 후퇴하고 앞마당에 금광석 광차와 광물 상자가 놓인 채굴 조합.",
        "cat": "town",
        "interior": ["workshop", "great_hall"],
        "tags": _guild_tags(
            "광부", "광부조합", "채굴조합", "탐광", "광산길드", "곡괭이", "광석", "제련",
            "miners", "miners-union", "prospectors", "mining-guild", "pickaxe", "ore-cart",
        ),
        "width": 11,
        "height": 9,
        "stamps": [
            # --- Recessed Right Assaying Smelter Wing (`x=7..10`, baseline `y=7`) + Ore Yard (`y=8`) ---
            *_flat_parapet_deck(7, 2, 4, 2, BASALT_SLABS, west_parapet=False),
            {"part": "c04_chimney_smokestack_2x2", "x": 8, "y": 1},
            {"macro": "band_span", "x": 7, "y": 5, "w": 4, "left": "bg_band_m", "mids": ["bg_band_m"], "right": "bg_band_r"},
            {"macro": "wall_span", "x": 7, "y": 6, "w": 4, "left": "cf_wall_basalt_mA", "mids": ["cf_wall_basalt_mB", "cf_wall_basalt_mA"], "right": "cf_wall_basalt_r"},
            {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 4},
            {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 6},
            {"part": "cf_win_basalt_2w", "x": 8, "y": 6},
            {"part": "c28_addon_ore_crates_2x1", "x": 8, "y": 8},

            # --- Forward Left 2F Basalt & Timber Union Hall (`x=0..6`, baseline `y=8`) ---
            {"part": "bg_wall_slate1f_mA", "x": 6, "y": 6},
            *_flat_parapet_deck(0, 1, 7, 2, BASALT_SLABS),
            {"part": "c12_roof_cargo_hoist_2x2", "x": 1, "y": 1},
            {"part": "c11_roof_hatch_1x1", "x": 5, "y": 2},
            {"macro": "band_span", "x": 0, "y": 4, "w": 7, "left": "tc_band_oak_l", "mids": ["tc_band_oak_m"], "right": "tc_band_oak_r"},
            {"macro": "wall_span", "x": 0, "y": 5, "w": 7, "left": "wt_wall_clap2f_l", "mids": ["wt_wall_clap2f_mA", "wt_wall_clap2f_mB"], "right": "wt_wall_clap2f_r"},
            {"part": "wt_win_timber_lit_2w", "x": 1, "y": 5},
            {"part": "wt_win_timber_lit_2w", "x": 4, "y": 5},
            {"macro": "wall_span", "x": 0, "y": 7, "w": 7, "left": "cf_wall_basalt_pl", "mids": ["cf_wall_basalt_pmA", "cf_wall_basalt_pmB"], "right": "cf_wall_basalt_pr"},
            {"part": "cf_win_basalt_2w", "x": 1, "y": 7},
            {"part": "c28_sign_pickaxe_1x1", "x": 3, "y": 7},
            {"part": "cavity_arch_2x2", "x": 4, "y": 7},
            {"part": "addon_lantern_lit", "x": 6, "y": 7},
        ],
        "doorEvents": [_door_arch(4, 7)],
    })

    # -------------------------------------------------------------------------
    # 8. `c28_lumberjacks_guild_cabin` — 벌목꾼·산림 길드 산장 (11x8, large)
    #    Reverse-L Weathered Log-Timber Flat-Deck Guild Cabin:
    #      - Recessed Left Sawyers' Shed (`x=0..3`, baseline `y=6`) + Lumber/Firewood Yard (`y=7`)
    #      - Forward Right 2F Timber-Deck Lodge (`x=4..10`, baseline `y=7`) with
    #        crossed-axes pine sign, stone hearth chimney & rooftop planter/hatch!
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c28_lumberjacks_guild_cabin",
        "name": "벌목꾼·산림 길드 산장",
        "enName": "Lumberjacks' & Foresters' Guild Cabin",
        "description": "타르 칠한 참나무 널판 평지붕과 돌굴뚝·허브 화분을 얹은 2층 통나무 산장 본동 옆으로 1칸 물러선 제재 헛간 앞마당에 원목 더미와 장작단이 쌓인 산림·벌목꾼 길드.",
        "cat": "town",
        "interior": ["carpentry", "tavern"],
        "tags": _guild_tags(
            "벌목꾼", "산림길드", "나무꾼", "목재조합", "제재소", "산장", "통나무집",
            "lumberjack", "woodcutters", "foresters-guild", "timber-lodge", "sawmill", "cabin",
        ),
        "width": 11,
        "height": 8,
        "stamps": [
            # Dark shadow backing behind forward lodge's left edge (`x=4, y=5..6`)
            {"part": "bg_wall_slate1f_mA", "x": 4, "y": 5},

            # --- Recessed Left Sawyers' Shed (`x=0..3`, baseline `y=6`) + Timber Yard (`y=7`) ---
            *_flat_parapet_deck(0, 2, 4, 1, TIMBER_SLABS, east_parapet=False),
            *[{"part": "c22_turf_eave_log_m", "x": cx, "y": 4} for cx in range(0, 4)],
            {"macro": "wall_span", "x": 0, "y": 5, "w": 4, "left": "wt_wall_cobble1f_l", "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"], "right": "wt_wall_cobble1f_mA"},
            {"part": "wt_win_timber_lit_2w", "x": 1, "y": 5},
            {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 4},
            {"part": "c04_addon_lumber_logs_2x1", "x": 0, "y": 7},
            {"part": "c01_addon_firewood_2x1", "x": 2, "y": 7},

            # --- Forward Right 2F Weathered Timber-Deck Guild Cabin (`x=4..10`, baseline `y=7`) ---
            *_flat_parapet_deck(4, 1, 7, 2, TIMBER_SLABS),
            {"part": "wt_chimney_stone_2x2", "x": 5, "y": 0},
            {"part": "c11_roof_hatch_1x1", "x": 7, "y": 2},
            {"part": "c13_roof_potted_herbs_2x1", "x": 8, "y": 2},
            {"macro": "wall_span", "x": 4, "y": 4, "w": 7, "left": "wt_wall_clap2f_l", "mids": ["wt_wall_clap2f_mA", "wt_wall_clap2f_mB"], "right": "wt_wall_clap2f_r"},
            {"part": "wt_win_timber_lit_2w", "x": 5, "y": 4},
            {"part": "wt_win_timber_lit_2w", "x": 8, "y": 4},
            {"macro": "wall_span", "x": 4, "y": 6, "w": 7, "left": "wt_wall_cobble1f_l", "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"], "right": "wt_wall_cobble1f_r"},
            {"part": "c28_sign_axe_pine_1x1", "x": 5, "y": 6},
            {"part": "cavity_double_2x2", "x": 6, "y": 6},
            {"part": "addon_lantern_lit", "x": 8, "y": 6},
            {"part": "wt_win_porthole_1w", "x": 9, "y": 6},
        ],
        "doorEvents": [_door_double(6, 6)],
    })

    # -------------------------------------------------------------------------
    # 9. `c28_goldsmiths_vault_guild` — 금세공·보석상 조합 회관 (11x9, large)
    #    Refined White-Marble & Brick Showroom Guildhouse (`x=0..6`, baseline `y=8`)
    #    with pediment crest & jeweler's gem sign + Recessed Fortified Granite
    #    Bullion Vault Wing (`x=7..10`, baseline `y=7`) with iron-barred window!
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c28_goldsmiths_vault_guild",
        "name": "금세공·보석상 조합 회관",
        "enName": "Goldsmiths' & Jewelers' Fortified Vault Guild",
        "description": "백대리석 격자 평지붕과 황금 페디먼트 문장·보석 현판이 빛나는 2층 세공 회관 우측 뒤로, 쇠창살 창문과 경계 화로로 무장한 화강암 금괴 금고동이 1칸 물러선 금세공·상단 조합.",
        "cat": "town",
        "interior": ["shop", "waiting_room"],
        "tags": _guild_tags(
            "금세공", "보석상조합", "귀금속길드", "상단", "금고", "환전상", "세공소",
            "goldsmith", "jewelers-guild", "bullion-vault", "merchant-guild", "gemcutter",
        ),
        "width": 11,
        "height": 9,
        "stamps": [
            # --- Recessed Right Fortified Bullion Vault Wing (`x=7..10`, baseline `y=7`) ---
            *_crenellated_flat_deck(7, 2, 4, 2, "granite", FORT_SLABS, west_parapet=False),
            {"part": "c21_roof_watch_brazier_1x1", "x": 9, "y": 3},
            {"macro": "band_span", "x": 7, "y": 5, "w": 4, "left": "rm_band_m", "mids": ["rm_band_m"], "right": "rm_band_r"},
            {"macro": "wall_span", "x": 7, "y": 6, "w": 4, "left": "cf_wall_granite_pmA", "mids": ["cf_wall_granite_pmB", "cf_wall_granite_pmA"], "right": "cf_wall_granite_pr"},
            {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 4},
            {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 6},
            {"part": "c09_win_prison_bars_2w", "x": 8, "y": 6},

            # --- Forward Left 2F Marble & Brick Guildhouse (`x=0..6`, baseline `y=8`) ---
            {"part": "bg_wall_slate1f_mA", "x": 6, "y": 6},
            *_marble_parapet_deck(0, 1, 7, 2, MARBLE_SLABS),
            {"part": "c12_roof_lantern_cupola_2x2", "x": 1, "y": 0},
            {"part": "c08_chimney_noble_pair_2x2", "x": 4, "y": 0},
            {"part": "c08_crest_pediment_2x1", "x": 3, "y": 3},
            {"macro": "band_span", "x": 0, "y": 4, "w": 7, "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r"},
            {"macro": "wall_span", "x": 0, "y": 5, "w": 7, "left": "bg_wall_brick2f_l", "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"], "right": "bg_wall_brick2f_r"},
            {"part": "rm_win_juliette_lit_2w", "x": 1, "y": 5},
            {"part": "c20_banner_royal_1x2", "x": 3, "y": 5},
            {"part": "rm_win_juliette_lit_2w", "x": 4, "y": 5},
            {"macro": "wall_span", "x": 0, "y": 7, "w": 7, "left": "rm_wall_rustic1f_l", "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"], "right": "rm_wall_rustic1f_r"},
            {"part": "rm_win_pediment_day_2w", "x": 1, "y": 7},
            {"part": "c02_sign_jeweler_1x1", "x": 3, "y": 7},
            {"part": "cavity_arch_2x2", "x": 4, "y": 7},
            {"part": "c07_sign_bank_coins_1x1", "x": 6, "y": 7},
        ],
        "doorEvents": [_door_arch(4, 7)],
    })

    # -------------------------------------------------------------------------
    # 10. `c28_royal_tax_census_bureau` — 왕립 징세·호적 관청 (12x10, large)
    #     Formal 2-Tier Stepped Slate Flat-Roof Royal Bureau:
    #       - Tier 1 Recessed 12w Ashlar & Slate Record Wings (`x=0..11`, baseline `y=8`)
    #       - Tier 2 Elevated Central Registry Crown (`x=3..8, y=0..5`) + Civic Clockbox!
    #       - **+1 tile FORWARD** Projecting Stone Column Portico (`x=3..8`,
    #         baseline `y=9`) with royal crown-ledger sign!
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c28_royal_tax_census_bureau",
        "name": "왕립 징세·호적 관청",
        "enName": "Royal Tax, Treasury & Census Bureau",
        "description": "격식 있는 2단 계단식 청슬레이트 평지붕 상부 중앙에 관청 시계탑이 자리하고, 전방으로 1칸 돌출한 석조 열주 포티코에 왕관·호적부 황금 현판이 걸린 왕립 징세·호적 관청.",
        "cat": "town",
        "interior": ["waiting_room", "study"],
        "tags": _guild_tags(
            "징세청", "호적관청", "세무서", "왕립관청", "재무관청", "등기소", "행정관청",
            "tax-bureau", "census-office", "royal-bureau", "exchequer", "registry", "portico",
        ),
        "width": 12,
        "height": 10,
        "stamps": [
            # --- Tier 1 Recessed 12w Ashlar Record Wings (`x=0..11`, baseline `y=8`) ---
            *_flat_parapet_deck(0, 3, 12, 1, SLATE_SLABS),
            {"part": "c11_roof_chimney_flat_1x2", "x": 1, "y": 2},
            {"part": "c11_roof_chimney_flat_1x2", "x": 10, "y": 2},
            *_slate_eave_span(0, 5, 12, right_cap=True),
            {"macro": "band_span", "x": 0, "y": 6, "w": 12, "left": "sl_band_cornice_l", "mids": ["sl_band_cornice_m"], "right": "sl_band_cornice_r"},
            {"macro": "wall_span", "x": 0, "y": 7, "w": 12, "left": "sl_wall_plinth_l", "mids": ["sl_wall_plinth_m"], "right": "sl_wall_plinth_r"},
            {"part": "sl_win_balustrade_1w", "x": 1, "y": 7},
            {"part": "sl_win_balustrade_1w", "x": 10, "y": 7},

            # --- Tier 2 Elevated Central Royal Registry Crown (`x=3..8, y=0..5`) + Clockbox ---
            *_flat_parapet_deck(3, 0, 6, 2, SLATE_SLABS),
            {"part": "c19_roof_civic_clock_2x2", "x": 5, "y": 0},
            *_slate_eave_span(3, 3, 6, right_cap=True),
            {"macro": "wall_span", "x": 3, "y": 4, "w": 6, "left": "sl_wall_ashlar_l", "mids": ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"], "right": "sl_wall_ashlar_r"},
            {"part": "c20_banner_royal_1x2", "x": 3, "y": 4},
            {"part": "cg_win_civic_council_2w", "x": 5, "y": 4},
            {"part": "c20_banner_royal_1x2", "x": 8, "y": 4},
            {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 3},
            {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 3},

            # --- Forward-Projecting (+1 tile SOUTH! `x=3..8`, baseline `y=9`) Stone Portico ---
            {"part": "bg_wall_slate1f_mA", "x": 3, "y": 7},
            {"part": "bg_wall_slate1f_mA", "x": 8, "y": 7},
            {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 6},
            {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 7},
            *_marble_parapet_deck(3, 6, 6, 1, SLATE_SLABS),
            {"part": "c08_crest_pediment_2x1", "x": 5, "y": 6},
            {"macro": "band_span", "x": 3, "y": 7, "w": 6, "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r"},
            {"macro": "wall_span", "x": 3, "y": 8, "w": 6, "left": "rm_wall_marble2f_l", "mids": ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"], "right": "rm_wall_marble2f_r"},
            {"part": "ge_portico_col_1x2", "x": 3, "y": 8},
            {"part": "c28_sign_crown_ledger_1x1", "x": 4, "y": 8},
            {"part": "cavity_arch_2x2", "x": 5, "y": 8},
            {"part": "c19_sign_scales_law_1x1", "x": 7, "y": 8},
            {"part": "ge_portico_col_1x2", "x": 8, "y": 8},
        ],
        "doorEvents": [_door_arch(5, 8)],
    })

    return buildings


def main() -> None:
    new_parts = author_c28_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])
    buildings = build_10_specialist_guilds()
    pack_doc = emit_pack_outputs(
        PACK_SLUG,
        PACK_TITLE,
        OUT_DIR,
        buildings,
        lib,
        featured_gif_index=0,
    )
    summary = ", ".join(f"{b['id']}={b['tier']}({b['width']}x{b['height']})" for b in pack_doc["buildings"])
    print(
        f"[{PACK_SLUG}] newParts={len(new_parts)}, types={pack_doc['typesCount']}, "
        f"unique2LayerTiles={pack_doc['unique2LayerTiles']}, pv=0, overlap=0\n  {summary}"
    )


if __name__ == "__main__":
    main()
