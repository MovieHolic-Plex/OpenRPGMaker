#!/usr/bin/env python3
"""Category 45 (`cat45_highstreet_shops_20` — 하이스트리트 특화 전문점·부티크 20종) Builder.

Part of the `beodeul_city` 1,000-type 2-Layer Modular Building Catalog (`building-gen-v2`).
Authors 6 crisp 16px signature specialty-retail modular parts (`c45_*`, strictly locked to
the 91-color `beodeul-city.json` palette with `pv=0`, `av=0`, `#000000=0px`, and non-opaque
overlay sub-cells for pure 2-layer `upper` compilation) and assembles 20 genuinely diverse
High-Street Specialty Shops & Boutiques (`6x7` compact kiosks up to `12x9` grand department
store) obeying `building-gen-v2` SD1–SD5:

 1. `c45_florist_bouquet_conservatory` — 화원·꽃다발 유리온실 상점 (9x8, featured GIF)
 2. `c45_haberdashery_ribbon_boutique` — 리본·레이스 양장 소품 부티크 (8x8)
 3. `c45_master_cobbler_boot_shop`     — 수제 구두·장화 명장 공방 (6x7)
 4. `c45_violin_lute_luthier`          — 바이올린·류트 현악기 공방 (8x9)
 5. `c45_perfumer_essential_oil_salon` — 조향사·에센셜 오일 향수 살롱 (8x8)
 6. `c45_clockwork_toyshop`            — 태엽 장난감·인형 공방 상점 (9x9)
 7. `c45_beeswax_candlemaker_shop`     — 밀랍 양초·향초 장인 상점 (7x8)
 8. `c45_fine_stationery_ink_store`    — 고급 문구·만년필·잉크 상점 (8x8)
 9. `c45_oriental_carpet_tapestry`     — 동방 양탄자·태피스트리 상회 (9x8)
10. `c45_loose_leaf_tea_parlor`        — 잎차·다구 전문 다원 살롱 (8x7)
11. `c45_antique_curio_relic_shop`     — 골동품·진귀 유물 상점 (8x9)
12. `c45_optician_lensmaker_shop`      — 안경원·광학 렌즈 세공점 (6x8)
13. `c45_town_barber_shave_parlor`     — 도심 이발소·면도 살롱 (6x7)
14. `c45_milliner_silk_hatmaker`       — 실크 모자·밀리너리 부티크 (8x8)
15. `c45_fine_leather_luggage_boutique`— 고급 가죽가방·트렁크 부티크 (9x8)
16. `c45_brass_lantern_lamp_store`     — 황동 랜턴·샹들리에 조명점 (8x8)
17. `c45_pocket_watch_chronometer`     — 회중시계·크로노미터 시계방 (10x9)
18. `c45_porcelain_ceramic_boutique`   — 백자·도자기 공예 갤러리 (9x8)
19. `c45_map_globe_emporium`           — 해도·지구본·천구의 상회 (9x9)
20. `c45_grand_department_store`       — 하이스트리트 대백화점(2문) (12x9, 2 doors)
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO_ROOT / "harness/building-gen"))

from building_gen.catalog100_lib import (  # noqa: E402
    BGEN_ROOT,
    UnifiedPartLibrary,
    emit_pack_outputs,
    pal_color,
    save_verified_part,
)

PACK_SLUG = "cat45_highstreet_shops_20"
PACK_TITLE = "하이스트리트 특화 전문점·부티크 20종"
OUT_DIR = BGEN_ROOT / "catalog100" / PACK_SLUG
PARTS_DIR = OUT_DIR / "parts"

# -----------------------------------------------------------------------------
# Locked 91-color Beodeul City palette tokens (`beodeul-city.json`, zero #000000)
# -----------------------------------------------------------------------------
DK_UMBER = pal_color("#130d06")
DK_ESP = pal_color("#1e150a")
SHD_WARM = pal_color("#22150c")

# Iron / Slate / Dressed Stone / Pearl Marble ramp
I0 = pal_color("#262729")
I1 = pal_color("#37383c")
I2 = pal_color("#4b4b52")
I3 = pal_color("#5a5b62")
I4 = pal_color("#777579")
I5 = pal_color("#797a84")
S_SHD = pal_color("#929391")
S_MD = pal_color("#a8aaa7")
S_LT = pal_color("#c4c6c3")
S_LIME = pal_color("#d9d2be")
S_CREAM = pal_color("#dee0dd")
S_WHITE = pal_color("#f7fdff")

# Warm Plaster / Velvet / Rose-Blush ramp
P0 = pal_color("#867972")
P1 = pal_color("#9a8c81")
P2 = pal_color("#ad9d94")
P3 = pal_color("#c8b5a8")
P4 = pal_color("#e5d4c3")
P5 = pal_color("#f4ddcc")
ROSE_LT = pal_color("#e8d2d2")
ROSE_MD = pal_color("#c4b1b1")

# Seasoned Spruce / Violin Varnish / Mahogany ramp
W1 = pal_color("#312210")
W2 = pal_color("#452a17")
W3 = pal_color("#573921")
W4 = pal_color("#653f23")
W5 = pal_color("#885a26")
W6 = pal_color("#ae6930")
W7 = pal_color("#c69250")

# Brass / Gilded Trim / Warm Showroom Glow ramp
GLD0 = pal_color("#ba7033")
GLD1 = pal_color("#c97a33")
GLD2 = pal_color("#fbc10d")
GLD3 = pal_color("#f0df97")

# Scarlet / Burgundy Velvet / Ruby Perfume / Carpet Crimson ramp
R0 = pal_color("#341826")
R1 = pal_color("#502120")
R2 = pal_color("#6b2c2b")
R3 = pal_color("#7f3433")
R4 = pal_color("#923b3a")
R5 = pal_color("#a40100")
PLUM_MD = pal_color("#6b3356")
TC_SPICE = pal_color("#b85530")

# Royal Indigo / Cobalt / Crystal Lens / Emerald Flacon ramp
B0 = pal_color("#071528")
B1 = pal_color("#201e45")
B2 = pal_color("#212d42")
B3 = pal_color("#2e2b66")
B4 = pal_color("#524cb1")
B5 = pal_color("#cbc6e5")
TEAL_DK = pal_color("#374243")
TEAL_HI = pal_color("#3fa2ae")

# Botanical & Emerald Accent Greens
G0 = pal_color("#3f723e")
G1 = pal_color("#618c3b")
G2 = pal_color("#729c44")
G3 = pal_color("#84ab52")
G4 = pal_color("#8bb14e")

COMMON_HIGHSTREET_TAGS = [
    "building-gen",
    "modular-100",
    "layered-2l",
    "검수 통과",
    "버들항",
    "상점",
    "가게",
    "부티크",
    "전문점",
    "번화가",
    "상점가",
    "단차",
    "beodeul",
    "high-street",
    "specialty-shop",
    "boutique",
    "shop",
    "store",
]


class OverlayCanvas:
    """Deterministic 16px-grid RGBA overlay canvas guaranteeing non-opaque sub-cells."""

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

    def add_drop_shadow(
        self,
        *,
        shd: tuple[int, int, int, int] = SHD_WARM,
        min_x: int = 0,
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
                    f"{label}: cell ({tx},{ty}) is 100% opaque; overlay must retain transparent pixels"
                )
        return Image.fromarray(self.arr, mode="RGBA")


# =============================================================================
# PART A — AUTHOR 6 SIGNATURE `c45_*` HIGH-STREET BOUTIQUE PARTS
# =============================================================================


def _make_hanging_sign_canvas(
    bg_col: tuple[int, int, int, int],
    rim_col: tuple[int, int, int, int],
    rim_hi: tuple[int, int, int, int],
) -> OverlayCanvas:
    """Create a 16x16 wrought-iron scroll bracket & chamfered plaque (`x=2..13, y=1..13`).

    Keeping `x=0..1` and `x=14..15` transparent ensures crisp mounting inside `_l`, `_m`, and `_r` walls.
    """
    cv = OverlayCanvas(1, 1)
    cv.vline(2, 1, 5, I0)
    cv.px(2, 1, I3)
    cv.px(2, 5, I2)
    cv.hline(3, 12, 2, I0)
    cv.hline(4, 11, 1, I2)
    cv.px(12, 1, GLD2)
    cv.px(13, 2, I1)
    cv.px(3, 3, I1)
    cv.px(5, 3, GLD2)
    cv.px(5, 4, I1)
    cv.px(10, 3, GLD2)
    cv.px(10, 4, I1)

    cv.rect(4, 5, 11, 13, rim_col)
    cv.rect(3, 6, 12, 12, rim_col)
    cv.hline(4, 11, 5, rim_hi)
    cv.px(3, 6, rim_hi)
    cv.rect(4, 6, 11, 12, bg_col)
    return cv


def _build_sign_violin_bow_1x1() -> Image.Image:
    """`1x1` (`16x16`) Hanging luthier guild sign with upright amber violin & crossed horsehair bow."""
    cv = _make_hanging_sign_canvas(B0, W5, GLD3)
    # Scroll & pegbox at top (`x=7..8, y=5..7`)
    cv.px(7, 5, GLD3)
    cv.px(8, 5, W6)
    cv.vline(7, 6, 7, W2)
    cv.px(8, 6, GLD2)
    # Hourglass amber-varnished violin body (`x=5..10, y=7..12`)
    cv.hline(6, 9, 7, W6)       # upper bouts
    cv.px(6, 7, GLD3)
    cv.hline(6, 9, 8, W7)
    cv.hline(7, 8, 9, W5)       # C-bout waist!
    cv.rect(5, 10, 10, 11, W6)  # wider lower bouts
    cv.vline(5, 10, 11, GLD3)
    cv.vline(10, 10, 11, W3)
    cv.hline(6, 9, 12, W3)
    # Dark ebony tailpiece, F-hole accents & silver strings
    cv.px(6, 10, DK_UMBER)      # left f-hole
    cv.px(9, 10, DK_UMBER)      # right f-hole
    cv.px(7, 11, I0)            # tailpiece
    cv.px(7, 9, S_WHITE)        # bridge & strings glint
    # Diagonal ivory-horsehair violin bow crossing from `(4,11)` to `(11,6)`
    cv.px(4, 11, GLD2)          # bow frog
    cv.px(5, 10, S_WHITE)
    cv.px(8, 8, S_WHITE)
    cv.px(9, 7, S_CREAM)
    cv.px(10, 6, S_WHITE)
    cv.px(11, 6, W7)            # bow tip
    cv.add_drop_shadow(min_x=2, max_x=13, max_y=14)
    return cv.to_image("c45_sign_violin_bow_1x1")


def _build_sign_spectacles_1x1() -> Image.Image:
    """`1x1` (`16x16`) Hanging optician sign suspending giant golden pince-nez spectacles & crystal lenses."""
    cv = OverlayCanvas(1, 1)
    # Wrought-iron top scroll bracket (`x=2..13, y=1..4`)
    cv.vline(2, 1, 6, I0)
    cv.px(2, 1, I3)
    cv.hline(3, 12, 2, I0)
    cv.hline(4, 11, 1, I3)
    cv.px(12, 1, GLD3)
    cv.px(13, 2, GLD1)
    # Twin golden suspension chains (`x=5` and `x=10`, `y=3..5`)
    cv.vline(5, 3, 5, GLD2)
    cv.vline(10, 3, 5, GLD2)

    # Left Round Golden Eyeglass Frame (`x=2..6, y=6..11`) + Right Frame (`x=9..13, y=6..11`)
    for lx in (2, 9):
        cv.hline(lx + 1, lx + 3, 6, GLD3)
        cv.hline(lx + 1, lx + 3, 11, GLD0)
        cv.vline(lx, 7, 10, GLD3 if lx == 2 else GLD2)
        cv.vline(lx + 4, 7, 10, GLD1)
        # Sky-blue & gleaming white polished optical lens (`x=lx+1..lx+3, y=7..10`)
        cv.rect(lx + 1, 7, lx + 3, 10, TEAL_HI)
        cv.px(lx + 1, 7, S_WHITE)
        cv.px(lx + 2, 8, S_WHITE)
        cv.px(lx + 1, 8, B5)
        cv.px(lx + 3, 10, B3)

    # Arched golden pince-nez nose bridge (`x=7..8, y=7..8`) + delicate hanging monocle chain (`x=12, y=12..13`)
    cv.hline(7, 8, 7, GLD3)
    cv.hline(7, 8, 8, GLD1)
    cv.px(12, 12, GLD2)
    cv.px(11, 13, GLD3)
    cv.add_drop_shadow(min_x=2, max_x=13, max_y=14)
    return cv.to_image("c45_sign_spectacles_1x1")


def _build_addon_barber_pole_1x2() -> Image.Image:
    """`1x2` (`16x32`) Wall-mounted swirling crimson-ivory-cobalt glass barber pole with brass finials."""
    cv = OverlayCanvas(1, 2)
    # Keep `x=0..2` and `x=13..15` transparent so pole sits cleanly on `_l`, `_m`, and `_r` piers!
    # Iron wall mounting brackets at `y=7` and `y=24` (`x=3..5`)
    cv.hline(3, 5, 7, I1)
    cv.hline(3, 5, 24, I1)
    cv.vline(3, 6, 8, I0)
    cv.vline(3, 23, 25, I0)

    # Top & Bottom Burnished Brass Spherical Finials + Caps (`x=5..10`)
    cv.hline(7, 8, 2, GLD3)
    cv.rect(6, 3, 9, 4, GLD2)
    cv.px(6, 3, S_WHITE)
    cv.hline(5, 10, 5, GLD3)
    cv.hline(5, 10, 6, GLD0)

    # Swirling Helical Glass Cylinder (`x=5..10, y=7..23`): Red, White, Cobalt-Blue diagonal stripes!
    for y in range(7, 24):
        for x in range(5, 11):
            band = (x + y) % 6
            if band in (0, 1):
                col = R5 if x < 9 else R3
            elif band in (2, 3):
                col = S_WHITE if x <= 7 else S_CREAM
            else:
                col = B4 if x <= 8 else B3
            # Specular glass highlight down x=6 & dark cylindrical edge on x=10
            if x == 5:
                col = S_CREAM if band in (2, 3) else col
            elif x == 6 and y % 2 == 1:
                col = S_WHITE
            elif x == 10:
                col = I2 if band in (2, 3) else (R2 if band in (0, 1) else B1)
            cv.px(x, y, col)

    # Bottom brass cap & acorn finial (`y=24..28`)
    cv.hline(5, 10, 24, GLD3)
    cv.hline(5, 10, 25, GLD1)
    cv.rect(6, 26, 9, 27, GLD2)
    cv.hline(7, 8, 28, GLD0)
    cv.add_drop_shadow(min_x=3, max_x=12, max_y=29)
    return cv.to_image("c45_addon_barber_pole_1x2")


def _build_win_toyshop_display_2w() -> Image.Image:
    """`2x2` (`32x32`) Scarlet-and-gold clockwork toyshop vitrine with nutcracker soldier & rocking horse."""
    cv = OverlayCanvas(2, 2)

    # 1. Festive Scarlet & Gilded Scalloped Toyshop Cornice (`x=3..28, y=2..6`)
    cv.hline(3, 28, 2, GLD3)
    cv.rect(3, 3, 28, 5, R5)
    for sx in range(4, 28, 4):
        cv.rect(sx, 3, sx + 1, 5, GLD2)
        cv.px(sx, 6, GLD3)
    cv.hline(3, 28, 6, DK_UMBER)

    # 2. Carved Mahogany & Brass Showcase Window Frame (`x=3..28, y=7..25`)
    cv.rect(3, 7, 28, 25, W1)
    cv.hline(4, 27, 7, GLD2)
    cv.vline(4, 7, 24, GLD2)
    cv.vline(27, 7, 24, GLD0)
    # Warm golden candlelit toyshop interior (`x=5..26, y=8..24`)
    for y in range(8, 24):
        for x in range(5, 27):
            cv.px(x, y, W3 if y <= 10 else (GLD3 if (11 <= y <= 17 and (x + y) % 5 != 0) else GLD1))
    # Central brass mullion (`x=15..16`) & mahogany display shelf (`y=21..24`)
    cv.rect(5, 21, 26, 24, W4)
    cv.hline(5, 26, 21, W7)
    cv.vline(15, 8, 24, GLD2)
    cv.vline(16, 8, 24, W2)

    # 3. Left Bay (`x=6..14`): Tall Scarlet-Coated Nutcracker Toy Soldier!
    cv.rect(8, 9, 11, 12, I0)       # tall bearskin shako hat
    cv.hline(8, 11, 12, GLD2)       # gold hat visor
    cv.rect(8, 13, 11, 14, P5)      # rosy wooden face
    cv.rect(7, 15, 12, 18, R5)      # bright scarlet tunic
    cv.px(9, 16, GLD3)              # gold cross-belt & buttons
    cv.px(10, 17, GLD3)
    cv.rect(8, 19, 9, 20, B4)       # cobalt trousers + boots
    cv.rect(10, 19, 11, 20, B4)
    # Tiny stacked alphabet toy blocks beside soldier (`x=6, y=19..20`, `x=13, y=19..20`)
    cv.px(6, 20, TEAL_HI)
    cv.px(13, 20, GLD2)
    cv.px(13, 19, R5)

    # 4. Right Bay (`x=17..25`): Dappled White-and-Gold Rocking Horse + Brass Clockwork Gear!
    # Curved crimson wooden rocker rail at `y=20` (`x=18..25`)
    cv.hline(18, 25, 20, R5)
    cv.px(17, 19, GLD2)
    cv.px(25, 19, GLD2)
    # White wooden horse body (`x=19..24, y=15..18`), arched neck & head (`x=18..20, y=12..15`)
    cv.rect(19, 15, 23, 17, S_WHITE)
    cv.rect(18, 12, 20, 14, S_WHITE)
    cv.px(17, 13, S_CREAM)          # muzzle
    cv.vline(20, 12, 14, GLD2)      # golden mane
    cv.rect(21, 15, 22, 16, R5)     # scarlet saddle blanket
    cv.px(19, 18, S_CREAM)          # front leg
    cv.px(23, 18, S_CREAM)          # hind leg
    cv.px(24, 15, GLD2)             # flowing golden tail
    # gleaming glass reflection in top-left of panes
    cv.px(6, 9, S_WHITE)
    cv.px(18, 9, S_WHITE)

    # 5. Projecting Stone Sill & Wall Drop Shadow (`x=2..29, y=25..28`)
    cv.hline(2, 29, 25, S_WHITE)
    cv.hline(2, 29, 26, S_LT)
    cv.hline(3, 28, 27, I2)
    cv.hline(4, 29, 28, SHD_WARM)
    return cv.to_image("c45_win_toyshop_display_2w")


def _build_win_perfume_display_2w() -> Image.Image:
    """`2x2` (`32x32`) Parisian gilded-brass & lavender-silk perfume salon showcase with crystal flacons."""
    cv = OverlayCanvas(2, 2)

    # 1. Arched Pearl-Marble & Gilded Brass Salon Cornice (`x=3..28, y=2..7`)
    cv.hline(5, 26, 2, S_WHITE)
    cv.hline(3, 28, 3, GLD3)
    cv.rect(3, 4, 28, 5, PLUM_MD)
    cv.hline(4, 27, 5, GLD2)
    cv.hline(3, 28, 6, I1)

    # 2. Gilded Brass Twin-Arch Vitrine Frame (`x=3..28, y=7..25`)
    cv.rect(3, 7, 28, 25, I0)
    cv.hline(4, 27, 7, GLD3)
    cv.vline(4, 7, 24, GLD3)
    cv.vline(27, 7, 24, GLD0)
    # Soft lavender & plum silk backdrop (`x=5..26, y=8..23`)
    for y in range(8, 24):
        for x in range(5, 27):
            if y <= 10:
                c = B1
            elif y <= 16:
                c = B3 if (x + y) % 4 == 0 else PLUM_MD
            else:
                c = R0
            cv.px(x, y, c)
    # Ivory marble stepped display shelves (`y=16` upper tier, `y=22..24` lower counter) + center gilded mullion
    cv.hline(6, 14, 16, P5)
    cv.hline(17, 25, 16, P5)
    cv.rect(5, 22, 26, 24, P4)
    cv.hline(5, 26, 22, S_WHITE)
    cv.vline(15, 7, 24, GLD3)
    cv.vline(16, 7, 24, GLD0)

    # 3. Left Vitrine (`x=6..14`): Rose-Ruby Atomizer Flacon + Lavender Essence Vial!
    # Upper shelf: Faceted Lavender Crystal Bottle (`x=7..9, y=11..15`) + Gold Stopper (`x=8, y=10`)
    cv.px(8, 10, GLD3)
    cv.rect(7, 12, 9, 15, B5)
    cv.px(7, 12, S_WHITE)
    cv.px(9, 14, B4)
    # Lower shelf: Ruby Perfume Atomizer (`x=9..13, y=17..21`) with golden squeeze bulb (`x=13, y=18`)!
    cv.px(10, 17, GLD3)
    cv.rect(9, 18, 12, 21, R5)
    cv.px(9, 18, ROSE_LT)
    cv.px(10, 19, S_WHITE)
    cv.px(12, 17, GLD2)
    cv.px(13, 18, GLD3)             # atomizer bulb!

    # 4. Right Vitrine (`x=17..25`): Emerald Flacon + Tall Golden Essence Amphora!
    # Upper shelf: Faceted Emerald-Teal Flacon (`x=21..24, y=11..15`)
    cv.hline(22, 23, 10, GLD3)
    cv.rect(21, 12, 24, 15, TEAL_HI)
    cv.px(21, 12, S_WHITE)
    cv.px(24, 14, TEAL_DK)
    # Lower shelf: Gilded Amber Perfume Decanter (`x=18..21, y=17..21`) + Porcelain Powder Box (`x=23..25, y=19..21`)
    cv.px(19, 16, S_WHITE)
    cv.px(20, 16, GLD3)
    cv.rect(18, 18, 21, 21, GLD2)
    cv.px(18, 18, GLD3)
    cv.px(21, 20, GLD0)
    cv.rect(23, 20, 25, 21, ROSE_LT)
    cv.hline(23, 25, 19, GLD2)

    # Glass diagonal specular glints
    cv.px(6, 9, S_WHITE)
    cv.px(7, 10, B5)
    cv.px(18, 9, S_WHITE)

    # 5. Molded Pearl-Marble Sill (`x=2..29, y=25..28`)
    cv.hline(2, 29, 25, S_WHITE)
    cv.hline(2, 29, 26, S_CREAM)
    cv.hline(3, 28, 27, S_MD)
    cv.hline(4, 29, 28, I1)
    return cv.to_image("c45_win_perfume_display_2w")


def _build_addon_carpet_stand_2x1() -> Image.Image:
    """`2x1` (`32x16`) Outdoor Oriental carpet & Persian tapestry drape rack + rolled rugs."""
    cv = OverlayCanvas(2, 1)

    # Ground contact shadow (`x=2..29, y=15`)
    cv.hline(2, 29, 15, SHD_WARM)

    # --- Left & Center (`x=2..18`): Seasoned-Oak Rail Draping a Crimson-Gold-Indigo Persian Rug ---
    cv.vline(2, 3, 14, W4)
    cv.vline(18, 3, 14, W2)
    cv.hline(2, 18, 3, W7)
    cv.px(2, 2, GLD2)               # brass rail finial
    cv.px(18, 2, GLD2)

    # Draped Persian Tapestry (`x=4..16, y=4..13`) + Ivory Tassel Fringe (`y=14`)
    cv.rect(4, 4, 16, 13, R5)
    cv.hline(4, 16, 4, R4)
    # Ornate golden border (`x=5..15, y=5..12`)
    cv.hline(5, 15, 5, GLD2)
    cv.hline(5, 15, 12, GLD1)
    cv.vline(5, 5, 12, GLD3)
    cv.vline(15, 5, 12, GLD0)
    # Royal-indigo inner field (`x=6..14, y=6..11`) + central diamond medallion!
    cv.rect(6, 6, 14, 11, B2)
    cv.hline(9, 11, 7, GLD3)
    cv.hline(8, 12, 8, TEAL_HI)
    cv.px(10, 8, S_WHITE)
    cv.hline(8, 12, 9, R5)
    cv.hline(9, 11, 10, GLD2)
    # Ivory knotted fringe along bottom (`y=14`)
    for fx in range(4, 17, 2):
        cv.px(fx, 14, S_WHITE)
        if fx + 1 <= 16:
            cv.px(fx + 1, 14, P3)

    # --- Right (`x=20..29`): Three Upright Rolled Oriental Carpets in Woven Wicker Stand ---
    # Roll 1 (`x=20..22, y=2..14`): Tall Crimson & Gold Roll
    cv.hline(20, 22, 2, GLD3)       # spiral end-cut top
    cv.rect(20, 3, 22, 13, R5)
    cv.vline(20, 3, 13, R4)
    cv.hline(20, 22, 7, GLD2)       # golden tie band
    # Roll 2 (`x=23..25, y=4..14`): Teal-Celadon & Ivory Silk Roll
    cv.hline(23, 25, 4, S_WHITE)
    cv.rect(23, 5, 25, 13, TEAL_HI)
    cv.vline(25, 5, 13, TEAL_DK)
    cv.hline(23, 25, 9, GLD2)
    # Roll 3 (`x=26..28, y=5..14`): Royal Indigo & Saffron Roll
    cv.hline(26, 28, 5, GLD3)
    cv.rect(26, 6, 28, 13, B4)
    cv.vline(28, 6, 13, B1)
    # Wicker retaining basket base (`x=19..29, y=11..14`)
    cv.hline(19, 29, 11, W7)
    cv.rect(19, 12, 29, 14, W5)
    cv.hline(19, 29, 13, W3)

    return cv.to_image("c45_addon_carpet_stand_2x1")


def author_c45_parts() -> list[Path]:
    """Generate and strictly verify all 6 signature `c45_*` high-street boutique parts."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    specs: list[tuple[str, Image.Image]] = [
        ("c45_sign_violin_bow_1x1", _build_sign_violin_bow_1x1()),
        ("c45_sign_spectacles_1x1", _build_sign_spectacles_1x1()),
        ("c45_addon_barber_pole_1x2", _build_addon_barber_pole_1x2()),
        ("c45_win_toyshop_display_2w", _build_win_toyshop_display_2w()),
        ("c45_win_perfume_display_2w", _build_win_perfume_display_2w()),
        ("c45_addon_carpet_stand_2x1", _build_addon_carpet_stand_2x1()),
    ]
    saved: list[Path] = []
    for name, im in specs:
        saved.append(save_verified_part(im, PARTS_DIR / f"{name}.png"))
    return saved


# =============================================================================
# PART B — ASSEMBLE 20 HIGH-STREET SPECIALTY SHOPS & BOUTIQUES (`cat: "town"`)
# =============================================================================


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
    """Stamp a flat-roof parapet volume with >=16px visible shaded 3/4 slab deck (`deck_rows >= 2`)."""
    assert w >= 3 and deck_rows >= 2, "Every flat roof MUST have deck_rows >= 2 (>=16px visible roof deck)"
    x1 = x0 + w - 1
    y_south = y_north + deck_rows
    if parapet_style == "terracotta":
        n_mid, s_mid = "c13_parapet_terracotta_n", "c13_parapet_terracotta_s"
    elif parapet_style == "marble":
        n_mid, s_mid = "c19_parapet_marble_n", "c19_parapet_marble_s"
    elif parapet_style == "brick":
        n_mid, s_mid = "c25_brick_parapet_n", "c25_brick_parapet_s"
    else:
        n_mid, s_mid = "rd_parapet_north_m_1x1", "rd_parapet_south_m_1x1"

    stamps: list[dict[str, Any]] = [
        {"part": "rd_parapet_north_nw_1x1" if west_parapet else n_mid, "x": x0, "y": y_north},
        *[{"part": n_mid, "x": cx, "y": y_north} for cx in range(x0 + 1, x1)],
        {"part": "rd_parapet_north_ne_1x1" if east_parapet else n_mid, "x": x1, "y": y_north},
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
    stamps.append({"part": "rd_parapet_south_sw_1x1" if west_parapet else s_mid, "x": x0, "y": y_south})
    for cx in range(x0 + 1, x1):
        stamps.append({"part": s_mid, "x": cx, "y": y_south})
    stamps.append({"part": "rd_parapet_south_se_1x1" if east_parapet else s_mid, "x": x1, "y": y_south})
    return stamps


def _mansard_eave_span(
    x0: int,
    y: int,
    w: int,
    *,
    left_cap: bool = True,
    right_cap: bool = True,
) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for i in range(w):
        cx = x0 + i
        if i == 0 and left_cap:
            pid = "c24_mansard_eave_l"
        elif i == w - 1 and right_cap:
            pid = "c24_mansard_eave_r"
        else:
            pid = "c24_mansard_eave_m"
        out.append({"part": pid, "x": cx, "y": y})
    return out


def _slate_eave_span(x0: int, y: int, w: int, *, right_cap: bool = True) -> list[dict[str, Any]]:
    end_mid = x0 + w - 1 if right_cap else x0 + w
    out = [
        {"part": "c11_slate_eave_mA" if (cx - x0) % 2 == 0 else "c11_slate_eave_mB", "x": cx, "y": y}
        for cx in range(x0, end_mid)
    ]
    if right_cap:
        out.append({"part": "c11_slate_eave_r", "x": x0 + w - 1, "y": y})
    return out


def _paved_walk(x0: int, x1: int, y0: int, y1: int) -> list[dict[str, Any]]:
    return [
        {
            "part": "tc2_courtyard_floor_mA" if (cx + cy) % 2 == 0 else "tc2_courtyard_floor_mB",
            "x": cx,
            "y": cy,
        }
        for cy in range(y0, y1 + 1)
        for cx in range(x0, x1 + 1)
    ]


def _single_oak_door(x: int, y: int) -> dict[str, Any]:
    return {
        "x": x,
        "y": y,
        "w": 1,
        "h": 2,
        "cavity": "cavity_single_1x2",
        "doorClosed": "door_oak_single_f0",
        "doorStrip": "door_oak_single_strip",
    }


def _arch_iron_door(x: int, y: int) -> dict[str, Any]:
    return {
        "x": x,
        "y": y,
        "w": 2,
        "h": 2,
        "cavity": "cavity_arch_2x2",
        "doorClosed": "door_arch_iron_f0",
        "doorStrip": "door_arch_iron_strip",
    }


def _double_oak_door(x: int, y: int) -> dict[str, Any]:
    return {
        "x": x,
        "y": y,
        "w": 2,
        "h": 2,
        "cavity": "cavity_double_2x2",
        "doorClosed": "door_tavern_double_f0",
        "doorStrip": "door_tavern_double_strip",
    }


def _tags(*extra: str) -> list[str]:
    return list(dict.fromkeys([*COMMON_HIGHSTREET_TAGS, *extra]))


def build_20_highstreet_shops() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []
    stone_slabs = ["c11_slab_stone_a", "c11_slab_stone_b"]
    slate_slabs = ["c11_slab_slate_a", "c11_slab_slate_b"]
    copper_slabs = ["c12_roof_copper_flat_a", "c12_roof_copper_flat_b"]
    timber_slabs = ["c12_roof_timber_flat_a", "c12_roof_timber_flat_b"]
    plaster_slabs = ["c13_slab_plaster_a", "c13_slab_plaster_b"]
    moss_slabs = ["c13_slab_moss_a", "c13_slab_moss_b"]
    marble_slabs = ["c17_slab_marble_a", "c17_slab_marble_b"]
    whitewash_slabs = ["c18_slab_whitewash_a", "c18_slab_whitewash_b"]
    sandstone_slabs = ["c41_slab_sandstone_1x1"]

    # =========================================================================
    # 1. `c45_florist_bouquet_conservatory` — 화원·꽃다발 유리온실 상점 (9x8, featured GIF)
    #    Forward Left 5w Cream-Plaster & Terracotta-Parapet Boutique (x=0..4, baseline y=7)
    #    with rooftop botanical skylight + Recessed Right 4w Iron-and-Glass Conservatory
    #    Wing (x=5..8, baseline y=6) & outdoor cut-flower bucket stall!
    # =========================================================================
    st_01: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 3},
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 5},
        # Recessed Right 4w Glass Conservatory Wing (x=5..8, y=2..6, baseline y=6)
        {"part": "c05_greenhouse_roof_l", "x": 5, "y": 2},
        {"part": "c05_greenhouse_roof_r", "x": 7, "y": 2},
        {"part": "c05_greenhouse_wall_2w", "x": 5, "y": 5},
        {"part": "c05_greenhouse_wall_2w", "x": 7, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 5},
        *_paved_walk(5, 8, 7, 7),
        {"part": "c14_addon_flower_stall_2x1", "x": 6, "y": 7},

        # Forward Left 5w Sunny Plaster Florist Boutique (x=0..4, y=0..7, baseline y=7)
        *_flat_parapet_deck(0, 0, 5, 2, plaster_slabs, parapet_style="terracotta"),
        {"part": "c14_roof_green_skylight_2x2", "x": 1, "y": 0},
        {
            "macro": "wall_span", "x": 0, "y": 3, "w": 5,
            "left": "ci_wall_plaster2f_l",
            "mids": ["ci_wall_plaster2f_mA", "ci_wall_plaster2f_mB"],
            "right": "ci_wall_plaster2f_r",
        },
        {"part": "ci_win_green_flowerbox_2w", "x": 1, "y": 3},
        {"part": "ci_win_green_1w", "x": 3, "y": 3},
        {
            "macro": "band_span", "x": 0, "y": 5, "w": 5,
            "left": "tc_band_oak_l", "mids": ["tc_band_oak_m"], "right": "tc_band_oak_r",
        },
        {"part": "c39_addon_awning_emerald_2x1", "x": 2, "y": 5},
        {
            "macro": "wall_span", "x": 0, "y": 6, "w": 5,
            "left": "ci_wall_plaster1f_l",
            "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"],
            "right": "ci_wall_plaster1f_r",
        },
        {"part": "c14_sign_florist_1x1", "x": 0, "y": 6},
        {"part": "cavity_single_1x2", "x": 1, "y": 6},
        {"part": "tc_win_flowerbox_lit_2w", "x": 2, "y": 6},
        {"part": "addon_lantern_lit", "x": 4, "y": 6},
    ]
    buildings.append({
        "id": "c45_florist_bouquet_conservatory",
        "name": "화원·꽃다발 유리온실 상점",
        "enName": "Florist & Bouquet Conservatory Shop",
        "description": "식물원 천창이 얹힌 테라코타 파라펫 2층 화원 본채 옆으로, 1칸 북쪽에 연철 유리온실 재배동과 생화 양동이 가판대가 결합된 하이스트리트 꽃다발 부티크.",
        "cat": "town",
        "interior": ["shop", "apothecary"],
        "tags": _tags(
            "꽃집", "화원", "유리온실", "꽃다발", "생화상점", "원예점", "식물원상점",
            "florist", "flower-shop", "bouquet", "conservatory", "greenhouse-shop",
        ),
        "width": 9,
        "height": 8,
        "stamps": st_01,
        "doorEvents": [_single_oak_door(1, 6)],
    })

    # =========================================================================
    # 2. `c45_haberdashery_ribbon_boutique` — 리본·레이스 양장 소품 부티크 (8x8)
    #    Parisian Mansard-and-Limestone Boutique (x=0..4, baseline y=7) + Recessed
    #    Right 3w Marble Silk-and-Ribbon Parlor Wing (x=5..7, baseline y=6)!
    # =========================================================================
    st_02: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 3},
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 5},
        # Recessed Right 3w Marble Ribbon & Lace Loft (x=4..7 backing, visible x=5..7, baseline y=6)
        *_flat_parapet_deck(4, 1, 4, 2, marble_slabs, parapet_style="marble", west_parapet=False, east_parapet=True),
        {
            "macro": "band_span", "x": 4, "y": 4, "w": 4,
            "left": "rm_band_m", "mids": ["rm_band_m"], "right": "rm_band_r",
        },
        {
            "macro": "wall_span", "x": 4, "y": 5, "w": 4,
            "left": "rm_wall_marble2f_mA",
            "mids": ["rm_wall_marble2f_mB", "rm_wall_marble2f_mA"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 5},
        {"part": "rm_win_juliette_lit_2w", "x": 5, "y": 5},
        *_paved_walk(5, 7, 7, 7),
        {"part": "c01_addon_flowerbed_2x1", "x": 6, "y": 7},

        # Forward Left 5w Parisian Mansard Boutique (x=0..4, y=0..7, baseline y=7)
        *_flat_parapet_deck(0, 0, 5, 2, slate_slabs),
        {"part": "c24_iron_cresting_2x1", "x": 1, "y": 0},
        *_mansard_eave_span(0, 3, 5),
        {"part": "c24_mansard_dormer_2x2", "x": 1, "y": 3},
        {"part": "c24_mansard_oculus_1x2", "x": 3, "y": 3},
        {
            "macro": "band_span", "x": 0, "y": 5, "w": 5,
            "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r",
        },
        {"part": "c14_addon_striped_awning_3x1", "x": 1, "y": 5},
        {
            "macro": "wall_span", "x": 0, "y": 6, "w": 5,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "c02_sign_tailor_1x1", "x": 0, "y": 6},
        {"part": "cavity_single_1x2", "x": 1, "y": 6},
        {"part": "c02_win_tailor_display_2w", "x": 2, "y": 6},
        {"part": "c39_addon_lamp_bracket_1x2", "x": 4, "y": 6},
    ]
    buildings.append({
        "id": "c45_haberdashery_ribbon_boutique",
        "name": "리본·레이스 양장 소품 부티크",
        "enName": "Haberdashery & Ribbon Boutique",
        "description": "연철 크레스팅이 장식된 파리지앵 망사르드 지붕과 줄무늬 차양 아래 마네킹·리본 쇼윈도를 열고, 우측 1칸 뒤로 대리석 레이스 의상실을 둔 양장 소품점.",
        "cat": "town",
        "interior": ["shop", "workshop"],
        "tags": _tags(
            "양장점", "리본가게", "레이스상점", "재봉소품", "바느질상점", "단추가게", "패션부티크",
            "haberdashery", "ribbon-shop", "lace-boutique", "notions", "mercier", "tailor",
        ),
        "width": 8,
        "height": 8,
        "stamps": st_02,
        "doorEvents": [_single_oak_door(1, 6)],
    })

    # =========================================================================
    # 3. `c45_master_cobbler_boot_shop` — 수제 구두·장화 명장 공방 (6x7, compact!)
    #    Compact 6x7 Reverse-L Stepped Timber-Shingle Cobbler Cottage:
    #    Recessed Left 2w Leather-Last Annex (x=0..1, baseline y=5) + Forward Right
    #    4w Shingle-Roofed Half-Timber Bootmaker Shop (x=2..5, baseline y=6)!
    # =========================================================================
    st_03: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 2, "y": 3},
        {"part": "bg_wall_slate1f_mA", "x": 2, "y": 5},
        # Recessed Left 2w Leather-Bench Annex (x=0..2 backing, visible x=0..1, y=1..5)
        *_flat_parapet_deck(0, 1, 3, 2, timber_slabs, west_parapet=True, east_parapet=False),
        {
            "macro": "wall_span", "x": 0, "y": 4, "w": 3,
            "left": "tc_wall_stone1f_l",
            "mids": ["tc_wall_stone1f_mA"],
            "right": "tc_wall_stone1f_mB",
        },
        {"part": "tc_win_casement_lit_1w", "x": 1, "y": 4},
        {"part": "c12_ao_seam_left_1x3", "x": 1, "y": 3},
        *_paved_walk(0, 1, 6, 6),
        {"part": "c02_addon_goods_crates_2x1", "x": 0, "y": 6},

        # Forward Right 4w Half-Timber Master Cobbler Shop (x=2..5, y=0..6, baseline y=6)
        {"part": "wt_chimney_stone_2x2", "x": 4, "y": 0},
        {"part": "wt_roof_l", "x": 2, "y": 0},
        {"part": "wt_roof_r", "x": 4, "y": 0},
        {
            "macro": "wall_span", "x": 2, "y": 3, "w": 4,
            "left": "tc_wall_timber2f_l",
            "mids": ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB"],
            "right": "tc_wall_timber2f_r",
        },
        {"part": "tc_win_oriel_bay_2w", "x": 3, "y": 3},
        {
            "macro": "wall_span", "x": 2, "y": 5, "w": 4,
            "left": "tc_wall_stone1f_l",
            "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"],
            "right": "tc_wall_stone1f_r",
        },
        {"part": "c39_sign_brass_plaque_1x1", "x": 2, "y": 5},
        {"part": "cavity_single_1x2", "x": 3, "y": 5},
        {"part": "nr_win_narrow_shop_1w", "x": 4, "y": 5},
        {"part": "addon_lantern_lit", "x": 5, "y": 5},
    ]
    buildings.append({
        "id": "c45_master_cobbler_boot_shop",
        "name": "수제 구두·장화 명장 공방",
        "enName": "Master Cobbler & Boot Shop",
        "description": "나무 너와지붕과 2층 돌출 베이창을 갖춘 반목조 구두점 본채 왼쪽 뒤편으로 가죽 재단 작업실과 구두골 상자 마당이 맞물린 6×7 콤팩트 수제화 공방.",
        "cat": "town",
        "interior": ["shop", "workshop"],
        "tags": _tags(
            "신발가게", "구두방", "수제화", "장화상점", "제화공방", "가죽신발",
            "cobbler", "shoemaker", "bootmaker", "shoe-shop", "footwear",
        ),
        "width": 6,
        "height": 7,
        "stamps": st_03,
        "doorEvents": [_single_oak_door(3, 5)],
    })

    # =========================================================================
    # 4. `c45_violin_lute_luthier` — 바이올린·류트 현악기 공방 (8x9)
    #    Reverse-L Stepped Slate-Gable Acoustic Atelier with NEW `c45_sign_violin_bow_1x1`
    #    & Apollo-Lyre Frieze Crest + Recessed Left Tonewood Seasoning Loft!
    # =========================================================================
    st_04: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 3, "y": 5},
        {"part": "bg_wall_slate1f_mA", "x": 3, "y": 7},
        # Recessed Left 3w Tonewood Seasoning Loft (x=0..3 backing, visible x=0..2, baseline y=7)
        *_flat_parapet_deck(0, 2, 4, 2, timber_slabs, west_parapet=True, east_parapet=False),
        {
            "macro": "band_span", "x": 0, "y": 5, "w": 4,
            "left": "tc_band_oak_l", "mids": ["tc_band_oak_m"], "right": "tc_band_oak_m",
        },
        {
            "macro": "wall_span", "x": 0, "y": 6, "w": 4,
            "left": "tc_wall_stone1f_l",
            "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"],
            "right": "tc_wall_stone1f_mA",
        },
        {"part": "c14_sign_lute_1x1", "x": 0, "y": 6},
        {"part": "tc_win_casement_lit_1w", "x": 1, "y": 6},
        {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 5},
        *_paved_walk(0, 2, 8, 8),
        {"part": "c04_addon_lumber_logs_2x1", "x": 0, "y": 8},

        # Forward Right 5w Steep Slate-Gable Violin & Lute Atelier (x=3..7, y=0..8, baseline y=8)
        {"part": "nr_chimney_twinpot_2x2", "x": 6, "y": 0},
        {"part": "nr_gable_cap_slate_5w", "x": 3, "y": 0},
        {"part": "nr_gable_slope_slate_5w", "x": 3, "y": 2},
        {"part": "nr_gable_front_slate_5w", "x": 3, "y": 3},
        {
            "macro": "band_span", "x": 3, "y": 6, "w": 5,
            "left": "tc_band_oak_l", "mids": ["tc_band_oak_m"], "right": "tc_band_oak_r",
        },
        {"part": "c24_crest_lyre_2x1", "x": 4, "y": 6},
        {
            "macro": "wall_span", "x": 3, "y": 7, "w": 5,
            "left": "tc_wall_stone1f_l",
            "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"],
            "right": "tc_wall_stone1f_r",
        },
        {"part": "c45_sign_violin_bow_1x1", "x": 3, "y": 7},
        {"part": "tc_win_leaded_tavern_2w", "x": 4, "y": 7},
        {"part": "cavity_single_1x2", "x": 6, "y": 7},
        {"part": "c39_addon_lamp_bracket_1x2", "x": 7, "y": 7},
    ]
    buildings.append({
        "id": "c45_violin_lute_luthier",
        "name": "바이올린·류트 현악기 공방",
        "enName": "Violin & Lute Luthier Shop",
        "description": "바이올린·활 명장 간판과 황금 리라 문장 프리즈가 걸린 가파른 청석 박공 본채 왼편으로, 음향목 건조 별채와 류트 간판이 어우러진 현악기 전문점.",
        "cat": "town",
        "interior": ["shop", "workshop"],
        "tags": _tags(
            "악기점", "바이올린", "류트", "현악기공방", "악기상점", "음향공방",
            "luthier", "violin-shop", "lute-shop", "music-shop", "instruments",
        ),
        "width": 8,
        "height": 9,
        "stamps": st_04,
        "doorEvents": [_single_oak_door(6, 7)],
    })

    # =========================================================================
    # 5. `c45_perfumer_essential_oil_salon` — 조향사·에센셜 오일 향수 살롱 (8x8)
    #    Pearl-Marble & Copper-Alembic Perfume Salon with NEW `c45_win_perfume_display_2w`!
    # =========================================================================
    st_05: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 3},
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 5},
        # Recessed Right 3w Copper-Flat Essence Distillation Wing (x=4..7 backing, visible x=5..7, baseline y=6)
        *_flat_parapet_deck(4, 1, 4, 2, copper_slabs, parapet_style="marble", west_parapet=False, east_parapet=True),
        {"part": "cg_chimney_alchemist_flue", "x": 6, "y": 0},
        {
            "macro": "band_span", "x": 4, "y": 4, "w": 4,
            "left": "rm_band_m", "mids": ["rm_band_m"], "right": "rm_band_r",
        },
        {
            "macro": "wall_span", "x": 4, "y": 5, "w": 4,
            "left": "rm_wall_marble2f_mA",
            "mids": ["rm_wall_marble2f_mB", "rm_wall_marble2f_mA"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 5},
        {"part": "c05_win_arcane_stained_2w", "x": 5, "y": 5},
        *_paved_walk(5, 7, 7, 7),
        {"part": "c05_addon_herb_planters_2x1", "x": 5, "y": 7},

        # Forward Left 5w White-Marble Perfumer Boutique (x=0..4, y=0..7, baseline y=7)
        *_flat_parapet_deck(0, 0, 5, 2, marble_slabs, parapet_style="marble"),
        {"part": "c11_roof_skylight_2x1", "x": 1, "y": 1},
        {
            "macro": "wall_span", "x": 0, "y": 3, "w": 5,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "rm_win_rose_oculus_2w", "x": 1, "y": 3},
        {"part": "sl_win_balustrade_1w", "x": 3, "y": 3},
        {
            "macro": "band_span", "x": 0, "y": 5, "w": 5,
            "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r",
        },
        {"part": "c15_addon_bistro_awning_2x1", "x": 2, "y": 5},
        {
            "macro": "wall_span", "x": 0, "y": 6, "w": 5,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "c05_sign_potion_1x1", "x": 0, "y": 6},
        {"part": "cavity_single_1x2", "x": 1, "y": 6},
        {"part": "c45_win_perfume_display_2w", "x": 2, "y": 6},
        {"part": "c39_addon_lamp_bracket_1x2", "x": 4, "y": 6},
    ]
    buildings.append({
        "id": "c45_perfumer_essential_oil_salon",
        "name": "조향사·에센셜 오일 향수 살롱",
        "enName": "Perfumer & Essential-Oil Salon",
        "description": "루비 아토마이저와 에메랄드 향수병이 진열된 백대리석 살롱 본채 뒤편으로, 증류 연통과 라벤더 화단이 있는 아로마 추출실이 맞물린 고급 향수 전문점.",
        "cat": "town",
        "interior": ["apothecary", "shop"],
        "tags": _tags(
            "향수점", "조향사", "에센셜오일", "아로마살롱", "화장품점", "향유상점",
            "perfumer", "perfume-shop", "fragrance", "essential-oil", "apothecary",
        ),
        "width": 8,
        "height": 8,
        "stamps": st_05,
        "doorEvents": [_single_oak_door(1, 6)],
    })

    # =========================================================================
    # 6. `c45_clockwork_toyshop` — 태엽 장난감·인형 공방 상점 (9x9)
    #    Terracotta Steep-Gable Toyshop with NEW `c45_win_toyshop_display_2w` +
    #    Recessed Right 4w Brass Gear-Vent Automaton Workshop!
    # =========================================================================
    st_06: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 4},
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 6},
        # Recessed Right 4w Clockwork Automaton Workshop (x=4..8 backing, visible x=5..8, baseline y=7)
        *_flat_parapet_deck(4, 1, 5, 2, timber_slabs, parapet_style="terracotta", west_parapet=False, east_parapet=True),
        {"part": "c16_roof_gear_vent_2x2", "x": 6, "y": 1},
        {
            "macro": "wall_span", "x": 4, "y": 4, "w": 5,
            "left": "nr_wall_timber2f_mA",
            "mids": ["nr_wall_timber2f_mB", "nr_wall_timber2f_mA"],
            "right": "nr_wall_timber2f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 4},
        {"part": "tc_win_flowerbox_lit_2w", "x": 6, "y": 4},
        {
            "macro": "wall_span", "x": 4, "y": 6, "w": 5,
            "left": "nr_wall_stone1f_mA",
            "mids": ["nr_wall_stone1f_mB", "nr_wall_stone1f_mA"],
            "right": "nr_wall_stone1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 6},
        {"part": "tc_win_casement_lit_2w", "x": 6, "y": 6},
        *_paved_walk(5, 8, 8, 8),
        {"part": "c02_addon_goods_crates_2x1", "x": 6, "y": 8},

        # Forward Left 5w Terracotta Steep-Gable Toyshop (x=0..4, y=0..8, baseline y=8)
        {"part": "nr_gable_cap_terra_5w", "x": 0, "y": 0},
        {"part": "nr_gable_slope_terra_5w", "x": 0, "y": 2},
        {"part": "nr_gable_front_terra_5w", "x": 0, "y": 3},
        {
            "macro": "band_span", "x": 0, "y": 6, "w": 5,
            "left": "nr_band_oak_l", "mids": ["nr_band_oak_m"], "right": "nr_band_oak_r",
        },
        {"part": "c14_addon_striped_awning_3x1", "x": 1, "y": 6},
        {
            "macro": "wall_span", "x": 0, "y": 7, "w": 5,
            "left": "nr_wall_stone1f_l",
            "mids": ["nr_wall_stone1f_mA", "nr_wall_stone1f_mB"],
            "right": "nr_wall_stone1f_r",
        },
        {"part": "c16_sign_gear_1x1", "x": 0, "y": 7},
        {"part": "cavity_single_1x2", "x": 1, "y": 7},
        {"part": "c45_win_toyshop_display_2w", "x": 2, "y": 7},
        {"part": "addon_lantern_lit", "x": 4, "y": 7},
    ]
    buildings.append({
        "id": "c45_clockwork_toyshop",
        "name": "태엽 장난감·인형 공방 상점",
        "enName": "Clockwork Toyshop",
        "description": "호두까기 병정과 흔들목마가 빛나는 주홍빛 쇼윈도·톱니바퀴 간판의 박공 본채 옆으로, 옥상 태엽 환기구가 도는 장난감 조립실이 연결된 태엽 완구점.",
        "cat": "town",
        "interior": ["shop", "workshop"],
        "tags": _tags(
            "장난감가게", "완구점", "태엽인형", "오르골상점", "인형공방", "목마",
            "toyshop", "toy-store", "clockwork-toys", "dollmaker", "automaton",
        ),
        "width": 9,
        "height": 9,
        "stamps": st_06,
        "doorEvents": [_single_oak_door(1, 7)],
    })

    # =========================================================================
    # 7. `c45_beeswax_candlemaker_shop` — 밀랍 양초·향초 장인 상점 (7x8)
    #    Reverse-L Stepped Gable Chandler (x=3..6, baseline y=7) + Recessed Left
    #    Wax-Melting Wing & Straw Skep Beehives Forecourt (x=0..2, baseline y=6)!
    # =========================================================================
    st_07: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 3, "y": 3},
        {"part": "bg_wall_slate1f_mA", "x": 3, "y": 5},
        # Recessed Left 3w Wax-Dipping & Apiary Wing (x=0..3 backing, visible x=0..2, baseline y=6)
        {"part": "c01_chimney_brick_cottage_1x2", "x": 0, "y": 0},
        *_flat_parapet_deck(0, 1, 4, 2, plaster_slabs, west_parapet=True, east_parapet=False),
        {
            "macro": "band_span", "x": 0, "y": 4, "w": 4,
            "left": "tc_band_oak_l", "mids": ["tc_band_oak_m"], "right": "tc_band_oak_m",
        },
        {
            "macro": "wall_span", "x": 0, "y": 5, "w": 4,
            "left": "mc_wall_field1f_l",
            "mids": ["mc_wall_field1f_mA", "mc_wall_field1f_mB"],
            "right": "mc_wall_field1f_mA",
        },
        {"part": "tc_win_amber_lit", "x": 1, "y": 5},
        {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 4},
        *_paved_walk(0, 2, 7, 7),
        {"part": "c29_addon_beehives_2x1", "x": 0, "y": 7},

        # Forward Right 4w Stepped-Gable Candlemaker Boutique (x=3..6, y=0..7, baseline y=7)
        {"part": "bg_roof_l", "x": 3, "y": 0},
        {"part": "bg_roof_r", "x": 5, "y": 0},
        {"part": "bg_stepped_gable_4w", "x": 3, "y": 0},
        {
            "macro": "wall_span", "x": 3, "y": 3, "w": 4,
            "left": "tc_wall_timber2f_l",
            "mids": ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB"],
            "right": "tc_wall_timber2f_r",
        },
        {"part": "c03_win_warm_hearth_2w", "x": 4, "y": 3},
        {
            "macro": "band_span", "x": 3, "y": 5, "w": 4,
            "left": "tc_band_oak_l", "mids": ["tc_band_oak_m"], "right": "tc_band_oak_r",
        },
        {"part": "nr_hood_terra_2w", "x": 4, "y": 5},
        {
            "macro": "wall_span", "x": 3, "y": 6, "w": 4,
            "left": "tc_wall_stone1f_l",
            "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"],
            "right": "tc_wall_stone1f_r",
        },
        {"part": "c29_sign_candle_1x1", "x": 3, "y": 6},
        {"part": "cavity_single_1x2", "x": 4, "y": 6},
        {"part": "tc_win_amber_lit", "x": 5, "y": 6},
        {"part": "addon_lantern_lit", "x": 6, "y": 6},
    ]
    buildings.append({
        "id": "c45_beeswax_candlemaker_shop",
        "name": "밀랍 양초·향초 장인 상점",
        "enName": "Beeswax Candlemaker Shop",
        "description": "계단박공 아래 촛불 빛 창문과 양초 간판이 따뜻하게 빛나는 본채 왼편으로, 밀랍 가마 굴뚝과 황금 벌통 마당이 자리한 천연 밀랍 양초·향초 공방.",
        "cat": "town",
        "interior": ["shop", "workshop"],
        "tags": _tags(
            "양초가게", "향초상점", "밀랍양초", "초공방", "등불초",
            "candlemaker", "chandler", "beeswax", "candle-shop", "waxworks",
        ),
        "width": 7,
        "height": 8,
        "stamps": st_07,
        "doorEvents": [_single_oak_door(4, 6)],
    })

    # =========================================================================
    # 8. `c45_fine_stationery_ink_store` — 고급 문구·만년필·잉크 상점 (8x8)
    #    Flemish-Brick & Cobalt-Awning Stationery Store (x=0..4, baseline y=7) +
    #    Recessed Right Sawtooth-Skylight Paper & Ink Bindery (x=5..7, baseline y=6)!
    # =========================================================================
    st_08: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 3},
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 5},
        # Recessed Right 3w Paper-Press & Ink Bindery (x=4..7 backing, visible x=5..7, baseline y=6)
        *_flat_parapet_deck(4, 1, 4, 2, stone_slabs, west_parapet=False, east_parapet=True),
        {"part": "c16_roof_sawtooth_2x1", "x": 5, "y": 1},
        {
            "macro": "band_span", "x": 4, "y": 4, "w": 4,
            "left": "bg_band_m", "mids": ["bg_band_m"], "right": "bg_band_r",
        },
        {
            "macro": "wall_span", "x": 4, "y": 5, "w": 4,
            "left": "bg_wall_slate1f_mA",
            "mids": ["bg_wall_slate1f_mB", "bg_wall_slate1f_mA"],
            "right": "bg_wall_slate1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 5},
        {"part": "c17_sign_owl_book_1x1", "x": 5, "y": 5},
        {"part": "bg_win_merchant_1w", "x": 6, "y": 5},
        {"part": "addon_lantern_lit", "x": 7, "y": 5},
        *_paved_walk(5, 7, 7, 7),
        {"part": "c07_addon_notice_board_2x1", "x": 5, "y": 7},

        # Forward Left 5w Flemish-Brick Fine Stationery & Quill Boutique (x=0..4, y=0..7)
        *_flat_parapet_deck(0, 0, 5, 2, slate_slabs, parapet_style="brick"),
        {"part": "c11_roof_skylight_2x1", "x": 1, "y": 1},
        {
            "macro": "wall_span", "x": 0, "y": 3, "w": 5,
            "left": "bg_wall_brick2f_l",
            "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
            "right": "bg_wall_brick2f_r",
        },
        {"part": "c25_win_dutch_cross_2w", "x": 1, "y": 3},
        {"part": "bg_win_merchant_1w", "x": 3, "y": 3},
        {
            "macro": "band_span", "x": 0, "y": 5, "w": 5,
            "left": "bg_band_l", "mids": ["bg_band_m"], "right": "bg_band_r",
        },
        {"part": "c39_addon_awning_cobalt_3x1", "x": 1, "y": 5},
        {
            "macro": "wall_span", "x": 0, "y": 6, "w": 5,
            "left": "bg_wall_slate1f_l",
            "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
            "right": "bg_wall_slate1f_r",
        },
        {"part": "c16_sign_press_1x1", "x": 0, "y": 6},
        {"part": "c02_win_book_display_2w", "x": 1, "y": 6},
        {"part": "cavity_single_1x2", "x": 3, "y": 6},
        {"part": "c39_addon_lamp_bracket_1x2", "x": 4, "y": 6},
    ]
    buildings.append({
        "id": "c45_fine_stationery_ink_store",
        "name": "고급 문구·만년필·잉크 상점",
        "enName": "Fine Stationery & Ink Store",
        "description": "코발트 차양과 적벽돌 파라펫 아래 양피지 노트·깃펜·봉랍 쇼윈도를 갖춘 본채 우측으로, 톱니 채광창 제본실이 단차 결합된 학술 문구·잉크 전문점.",
        "cat": "town",
        "interior": ["shop", "library"],
        "tags": _tags(
            "문구점", "지물포", "잉크상점", "만년필", "양피지", "봉랍", "서점문구",
            "stationery", "ink-shop", "quill-pen", "parchment", "paper-store",
        ),
        "width": 8,
        "height": 8,
        "stamps": st_08,
        "doorEvents": [_single_oak_door(3, 6)],
    })

    # =========================================================================
    # 9. `c45_oriental_carpet_tapestry` — 동방 양탄자·태피스트리 상회 (9x8)
    #    Terracotta-Dome Sandstone Carpet Salon (x=3..8, baseline y=7) + Recessed Left
    #    Bazaar Loom Wing & NEW `c45_addon_carpet_stand_2x1` Outdoor Rug Rack!
    # =========================================================================
    st_09: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 3, "y": 3},
        {"part": "bg_wall_slate1f_mA", "x": 3, "y": 5},
        # Recessed Left 3w Carpet Storage & Loom Wing (x=0..3 backing, visible x=0..2, baseline y=6)
        *_flat_parapet_deck(0, 2, 4, 2, plaster_slabs, parapet_style="terracotta", west_parapet=True, east_parapet=False),
        {
            "macro": "wall_span", "x": 0, "y": 5, "w": 4,
            "left": "ci_wall_plaster1f_l",
            "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"],
            "right": "ci_wall_plaster1f_mA",
        },
        {"part": "c26_win_blue_shutter_2w", "x": 1, "y": 5},
        {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 4},
        *_paved_walk(0, 2, 7, 7),
        {"part": "c45_addon_carpet_stand_2x1", "x": 0, "y": 7},

        # Forward Right 6w Terracotta-Dome Carpet & Tapestry Showroom (x=3..8, y=0..7, baseline y=7)
        *_flat_parapet_deck(3, 0, 6, 2, sandstone_slabs, parapet_style="terracotta"),
        {"part": "c26_roof_terracotta_dome_3x2", "x": 4, "y": 0},
        {
            "macro": "wall_span", "x": 3, "y": 3, "w": 6,
            "left": "ci_wall_plaster2f_l",
            "mids": ["ci_wall_plaster2f_mA", "ci_wall_plaster2f_mB"],
            "right": "ci_wall_plaster2f_r",
        },
        {"part": "c23_win_canal_balcony_2w", "x": 4, "y": 3},
        {"part": "c25_win_spice_shutter_2w", "x": 6, "y": 3},
        {
            "macro": "band_span", "x": 3, "y": 5, "w": 6,
            "left": "tc2_frieze_brick_l",
            "mids": ["tc2_frieze_brick_mA", "tc2_frieze_brick_mB"],
            "right": "tc2_frieze_brick_r",
        },
        {"part": "c14_addon_striped_awning_3x1", "x": 4, "y": 5},
        {
            "macro": "wall_span", "x": 3, "y": 6, "w": 6,
            "left": "ci_wall_plaster1f_l",
            "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"],
            "right": "ci_wall_plaster1f_r",
        },
        {"part": "ci_addon_twin_lamp_1w", "x": 3, "y": 6},
        {"part": "cavity_arch_2x2", "x": 4, "y": 6},
        {"part": "c02_win_tailor_display_2w", "x": 6, "y": 6},
        {"part": "addon_lantern_lit", "x": 8, "y": 6},
    ]
    buildings.append({
        "id": "c45_oriental_carpet_tapestry",
        "name": "동방 양탄자·태피스트리 상회",
        "enName": "Oriental Carpet & Tapestry Dealer",
        "description": "테라코타 돔과 줄무늬 차양을 두른 사암 양탄자 전시장 왼쪽 앞마당에 페르시아 문양 태피스트리 걸이와 둘둘 말린 직조 양탄자 스탠드가 펼쳐진 동방 직물 상회.",
        "cat": "town",
        "interior": ["shop"],
        "tags": _tags(
            "양탄자상점", "카펫가게", "태피스트리", "직물상회", "비단상점", "페르시아러그",
            "carpet-shop", "rug-dealer", "tapestry", "oriental-rugs", "textiles",
        ),
        "width": 9,
        "height": 8,
        "stamps": st_09,
        "doorEvents": [_arch_iron_door(4, 6)],
    })

    # =========================================================================
    # 10. `c45_loose_leaf_tea_parlor` — 잎차·다구 전문 다원 살롱 (8x7)
    #     Pitched Slate-Roof & Cupola Tea Salon (x=0..4, baseline y=6) + Recessed
    #     Right Flat-Slate Tea Tasting Veranda & Patio Table (x=5..7, baseline y=5)!
    # =========================================================================
    st_10: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 4},
        # Recessed Right 3w Slate-Flat Tea Tasting Room (x=4..7 backing, visible x=5..7, baseline y=5)
        *_flat_parapet_deck(4, 1, 4, 2, slate_slabs, west_parapet=False, east_parapet=True),
        {
            "macro": "wall_span", "x": 4, "y": 4, "w": 4,
            "left": "sl_wall_ashlar_mA",
            "mids": ["sl_wall_ashlar_mB", "sl_wall_ashlar_mA"],
            "right": "sl_wall_ashlar_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 4},
        {"part": "sl_win_ashlar_lit_2w", "x": 5, "y": 4},
        {"part": "addon_lantern_lit", "x": 7, "y": 4},
        *_paved_walk(5, 7, 6, 6),
        {"part": "c03_addon_tavern_table_2x1", "x": 5, "y": 6},

        # Forward Left 5w Slate-Hip & Cupola Loose-Leaf Tea Parlor (x=0..4, y=0..6, baseline y=6)
        {"part": "c12_roof_lantern_cupola_2x2", "x": 1, "y": 0},
        {
            "macro": "ridge_span", "x": 0, "y": 1, "w": 5,
            "left": "sl_roof_hip_l", "mids": ["sl_roof_hip_mA"], "right": "sl_roof_hip_r",
        },
        {
            "macro": "band_span", "x": 0, "y": 4, "w": 5,
            "left": "sl_band_cornice_l", "mids": ["sl_band_cornice_m"], "right": "sl_band_cornice_r",
        },
        {"part": "c39_addon_awning_emerald_2x1", "x": 2, "y": 4},
        {
            "macro": "wall_span", "x": 0, "y": 5, "w": 5,
            "left": "sl_wall_plinth_l", "mids": ["sl_wall_plinth_m"], "right": "sl_wall_plinth_r",
        },
        {"part": "c15_sign_teacup_1x1", "x": 0, "y": 5},
        {"part": "cavity_single_1x2", "x": 1, "y": 5},
        {"part": "tc_win_leaded_tavern_2w", "x": 2, "y": 5},
        {"part": "c14_sign_tea_spice_1x1", "x": 4, "y": 5},
    ]
    buildings.append({
        "id": "c45_loose_leaf_tea_parlor",
        "name": "잎차·다구 전문 다원 살롱",
        "enName": "Loose-Leaf Tea Parlor",
        "description": "유리 채광 큐폴라가 솟은 청석 지붕 본채에 찻잔·차호 간판과 에메랄드 차양을 달고, 우측 시음 정원에 노천 찻상을 배치한 잎차·다구 전문 살롱.",
        "cat": "town",
        "interior": ["shop", "bakery"],
        "tags": _tags(
            "찻집", "다원", "홍차전문점", "잎차상점", "다구점", "티살롱",
            "tea-parlor", "tea-shop", "tearoom", "loose-leaf-tea", "teahouse",
        ),
        "width": 8,
        "height": 7,
        "stamps": st_10,
        "doorEvents": [_single_oak_door(1, 5)],
    })

    # =========================================================================
    # 11. `c45_antique_curio_relic_shop` — 골동품·진귀 유물 상점 (8x9)
    #     Flemish Crowstep-Gable Curio Cabinet House (x=0..4, baseline y=8) +
    #     Recessed Mossy-Slate Relic Vault & Classical Marble Statue (x=5..7, y=7)!
    # =========================================================================
    st_11: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 5},
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 7},
        # Recessed Right 3w Mossy-Stone Relic Vault (x=4..7 backing, visible x=5..7, baseline y=7)
        *_flat_parapet_deck(4, 2, 4, 2, moss_slabs, west_parapet=False, east_parapet=True),
        {"part": "c41_roof_brass_sundial_2x2", "x": 5, "y": 1},
        {
            "macro": "band_span", "x": 4, "y": 5, "w": 4,
            "left": "mc_band_m", "mids": ["mc_band_m"], "right": "mc_band_r",
        },
        {
            "macro": "wall_span", "x": 4, "y": 6, "w": 4,
            "left": "mc_wall_field1f_mA",
            "mids": ["mc_wall_field1f_mB", "mc_wall_field1f_mA"],
            "right": "mc_wall_field1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 6},
        {"part": "mc_win_arch_chapel_1w", "x": 5, "y": 6},
        {"part": "mc_addon_ivy_wall_1x2", "x": 7, "y": 6},
        *_paved_walk(5, 7, 8, 8),
        {"part": "c17_addon_marble_statue_1x2", "x": 6, "y": 7},

        # Forward Left 5w Flemish Crowstep-Gable Curio Shop (x=0..4, y=0..8, baseline y=8)
        {"part": "eu_flemish_crowstep_gable_5w", "x": 0, "y": 0},
        {
            "macro": "wall_span", "x": 0, "y": 5, "w": 5,
            "left": "mc_wall_stucco2f_l",
            "mids": ["mc_wall_stucco2f_mA", "mc_wall_stucco2f_mB"],
            "right": "mc_wall_stucco2f_r",
        },
        {"part": "mc_win_ivy_lit_2w", "x": 1, "y": 5},
        {"part": "common_win_oculus_1w", "x": 3, "y": 5},
        {
            "macro": "wall_span", "x": 0, "y": 7, "w": 5,
            "left": "mc_wall_field1f_l",
            "mids": ["mc_wall_field1f_mA", "mc_wall_field1f_mB"],
            "right": "mc_wall_field1f_r",
        },
        {"part": "c37_sign_pawn_balls_1x1", "x": 0, "y": 7},
        {"part": "c02_win_jeweler_display_2w", "x": 1, "y": 7},
        {"part": "cavity_single_1x2", "x": 3, "y": 7},
        {"part": "addon_lantern_lit", "x": 4, "y": 7},
    ]
    buildings.append({
        "id": "c45_antique_curio_relic_shop",
        "name": "골동품·진귀 유물 상점",
        "enName": "Antique Curio & Relic Shop",
        "description": "담쟁이 넝쿨이 오른 플랑드르 계단박공 고택 1층에 보물 진열창을 내고, 우측 해시계 석조 별채 앞에 고대 대리석 조각상을 전시한 골동품·유물 상점.",
        "cat": "town",
        "interior": ["shop", "library"],
        "tags": _tags(
            "골동품점", "고미술상", "유물상점", "만물상", "진귀품점", "고물상",
            "antique-shop", "curio-shop", "relics", "curiosities", "antiquarian",
        ),
        "width": 8,
        "height": 9,
        "stamps": st_11,
        "doorEvents": [_single_oak_door(3, 7)],
    })

    # =========================================================================
    # 12. `c45_optician_lensmaker_shop` — 안경원·광학 렌즈 세공점 (6x8, compact!)
    #     Compact 6x8 Stepped Dressed-Limestone Optical Shop with NEW
    #     `c45_sign_spectacles_1x1` & Rooftop Brass Testing Telescope!
    # =========================================================================
    st_12: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 3, "y": 3},
        {"part": "bg_wall_slate1f_mA", "x": 3, "y": 5},
        # Recessed Right 2w Lens-Grinding Bay (x=3..5 backing, visible x=4..5, baseline y=6)
        *_flat_parapet_deck(3, 1, 3, 2, slate_slabs, west_parapet=False, east_parapet=True),
        {
            "macro": "band_span", "x": 3, "y": 4, "w": 3,
            "left": "sl_band_cornice_m", "mids": ["sl_band_cornice_m"], "right": "sl_band_cornice_r",
        },
        {
            "macro": "wall_span", "x": 3, "y": 5, "w": 3,
            "left": "sl_wall_ashlar_mA", "mids": ["sl_wall_ashlar_mB"], "right": "sl_wall_ashlar_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 5},
        {"part": "sl_win_balustrade_1w", "x": 4, "y": 5},
        *_paved_walk(4, 5, 7, 7),

        # Forward Left 4w Limestone Optician Boutique (x=0..3, y=0..7, baseline y=7)
        *_flat_parapet_deck(0, 0, 4, 2, stone_slabs),
        {"part": "c17_roof_brass_telescope_2x2", "x": 1, "y": 0},
        {
            "macro": "wall_span", "x": 0, "y": 3, "w": 4,
            "left": "sl_wall_ashlar_l",
            "mids": ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"],
            "right": "sl_wall_ashlar_r",
        },
        {"part": "sl_win_ashlar_day_2w", "x": 1, "y": 3},
        {
            "macro": "band_span", "x": 0, "y": 5, "w": 4,
            "left": "sl_band_cornice_l", "mids": ["sl_band_cornice_m"], "right": "sl_band_cornice_r",
        },
        {"part": "c39_addon_awning_emerald_2x1", "x": 1, "y": 5},
        {
            "macro": "wall_span", "x": 0, "y": 6, "w": 4,
            "left": "sl_wall_plinth_l", "mids": ["sl_wall_plinth_m"], "right": "sl_wall_plinth_r",
        },
        {"part": "c45_sign_spectacles_1x1", "x": 0, "y": 6},
        {"part": "nr_win_narrow_shop_1w", "x": 1, "y": 6},
        {"part": "cavity_single_1x2", "x": 2, "y": 6},
        {"part": "c39_addon_lamp_bracket_1x2", "x": 3, "y": 6},
    ]
    buildings.append({
        "id": "c45_optician_lensmaker_shop",
        "name": "안경원·광학 렌즈 세공점",
        "enName": "Optician & Lensmaker Shop",
        "description": "황금 코안경 간판과 옥상 황동 시험 망원경을 갖춘 다듬돌 본채 옆으로 정밀 렌즈 연마실이 단차 결합된 6×8 도심 안경·광학기기 전문점.",
        "cat": "town",
        "interior": ["shop", "workshop"],
        "tags": _tags(
            "안경원", "안경점", "렌즈공방", "망원경상점", "광학기기", "돋보기",
            "optician", "lensmaker", "spectacles", "eyeglasses", "optical-shop",
        ),
        "width": 6,
        "height": 8,
        "stamps": st_12,
        "doorEvents": [_single_oak_door(2, 6)],
    })

    # =========================================================================
    # 13. `c45_town_barber_shave_parlor` — 도심 이발소·면도 살롱 (6x7, compact!)
    #     Compact 6x7 Stepped Red-Brick Corner Barber Parlor with NEW swirling
    #     `c45_addon_barber_pole_1x2`, Bistro Awning & Outdoor Waiting Bench!
    # =========================================================================
    st_13: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 3, "y": 4},
        # Recessed Right 2w Hot-Towel Wash Wing (x=3..5 backing, visible x=4..5, baseline y=5)
        *_flat_parapet_deck(3, 1, 3, 2, slate_slabs, west_parapet=False, east_parapet=True),
        {
            "macro": "wall_span", "x": 3, "y": 4, "w": 3,
            "left": "bg_wall_brick2f_mA", "mids": ["bg_wall_brick2f_mB"], "right": "bg_wall_brick2f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 4},
        {"part": "bg_win_merchant_1w", "x": 4, "y": 4},
        *_paved_walk(4, 5, 6, 6),
        {"part": "c01_addon_mailbox_bench_1x2", "x": 5, "y": 5},

        # Forward Left 4w Brick-Parapet Barber & Shave Parlor (x=0..3, y=0..6, baseline y=6)
        *_flat_parapet_deck(0, 0, 4, 2, stone_slabs, parapet_style="brick"),
        {"part": "c14_roof_signboard_2x1", "x": 1, "y": 0},
        *_slate_eave_span(0, 3, 4),
        {
            "macro": "band_span", "x": 0, "y": 4, "w": 4,
            "left": "bg_band_l", "mids": ["bg_band_m"], "right": "bg_band_r",
        },
        {"part": "c15_addon_bistro_awning_2x1", "x": 1, "y": 4},
        {
            "macro": "wall_span", "x": 0, "y": 5, "w": 4,
            "left": "bg_wall_slate1f_l",
            "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
            "right": "bg_wall_slate1f_r",
        },
        {"part": "c45_addon_barber_pole_1x2", "x": 0, "y": 5},
        {"part": "cavity_single_1x2", "x": 1, "y": 5},
        {"part": "nr_win_narrow_shop_1w", "x": 2, "y": 5},
        {"part": "c39_addon_lamp_bracket_1x2", "x": 3, "y": 5},
    ]
    buildings.append({
        "id": "c45_town_barber_shave_parlor",
        "name": "도심 이발소·면도 살롱",
        "enName": "Town Barber & Shave Parlor",
        "description": "삼색 회전 이발소 기둥과 비스트로 차양, 옥상 간판이 돋보이는 적벽돌 6×7 코너 이발소. 우측 단차 별채 앞에 손님용 대기 벤치와 우체통을 두었다.",
        "cat": "town",
        "interior": ["shop"],
        "tags": _tags(
            "이발소", "미용실", "면도살롱", "이용원", "바버샵", "삼색봉",
            "barber", "barbershop", "shave-parlor", "hairdresser", "grooming",
        ),
        "width": 6,
        "height": 7,
        "stamps": st_13,
        "doorEvents": [_single_oak_door(1, 5)],
    })

    # =========================================================================
    # 14. `c45_milliner_silk_hatmaker` — 실크 모자·밀리너리 부티크 (8x8)
    #     Reverse-L Scrolled Dutch Bell-Gable Marble Boutique (x=4..7, baseline y=7)
    #     with Silk Top-Hat Sign + Recessed Left Showroom Salon (x=0..3, baseline y=6)!
    # =========================================================================
    st_14: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 3},
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 5},
        # Recessed Left 4w Marble Hat-Display Salon (x=0..4 backing, visible x=0..3, baseline y=6)
        *_flat_parapet_deck(0, 1, 5, 2, slate_slabs, parapet_style="marble", west_parapet=True, east_parapet=False),
        {"part": "c11_roof_skylight_2x1", "x": 1, "y": 2},
        {
            "macro": "band_span", "x": 0, "y": 4, "w": 5,
            "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_m",
        },
        {
            "macro": "wall_span", "x": 0, "y": 5, "w": 5,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
            "right": "rm_wall_rustic1f_mA",
        },
        {"part": "c02_win_tailor_display_2w", "x": 1, "y": 5},
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 4},
        *_paved_walk(0, 3, 7, 7),
        {"part": "c08_addon_topiary_urn_1x2", "x": 0, "y": 6},

        # Forward Right 4w Scrolled Bell-Gable Milliner Boutique (x=4..7, y=0..7, baseline y=7)
        {"part": "sl_roof_hip_l", "x": 4, "y": 0},
        {"part": "sl_roof_hip_r", "x": 6, "y": 0},
        {"part": "c25_dutch_bell_gable_4x3", "x": 4, "y": 0},
        {
            "macro": "wall_span", "x": 4, "y": 3, "w": 4,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "c08_win_french_balcony_2w", "x": 5, "y": 3},
        {
            "macro": "band_span", "x": 4, "y": 5, "w": 4,
            "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r",
        },
        {"part": "c15_addon_bistro_awning_2x1", "x": 5, "y": 5},
        {
            "macro": "wall_span", "x": 4, "y": 6, "w": 4,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "c24_sign_hatter_1x1", "x": 4, "y": 6},
        {"part": "cavity_single_1x2", "x": 5, "y": 6},
        {"part": "nr_win_narrow_shop_1w", "x": 6, "y": 6},
        {"part": "c39_addon_lamp_bracket_1x2", "x": 7, "y": 6},
    ]
    buildings.append({
        "id": "c45_milliner_silk_hatmaker",
        "name": "실크 모자·밀리너리 부티크",
        "enName": "Milliner & Silk Hatmaker",
        "description": "실크 탑햇(신사모) 간판과 프렌치 발코니가 우아한 종박공 대리석 부티크 왼편으로, 채광 천창이 달린 모자 전시 살롱과 토피어리 화분이 어우러진 모자 전문점.",
        "cat": "town",
        "interior": ["shop", "workshop"],
        "tags": _tags(
            "모자가게", "모자상점", "실크햇", "밀리너리", "양모자점", "패션모자",
            "milliner", "hatter", "hat-shop", "hatmaker", "silk-hats",
        ),
        "width": 8,
        "height": 8,
        "stamps": st_14,
        "doorEvents": [_single_oak_door(5, 6)],
    })

    # =========================================================================
    # 15. `c45_fine_leather_luggage_boutique` — 고급 가죽가방·트렁크 부티크 (9x8)
    #     Terracotta-Hip Half-Timber & Brick Leather Showroom (x=0..5, baseline y=7) +
    #     Recessed Right Cargo-Hoist Trunk Stitching Loft (x=6..8, baseline y=6)!
    # =========================================================================
    st_15: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 5, "y": 3},
        {"part": "bg_wall_slate1f_mA", "x": 5, "y": 5},
        # Recessed Right 3w Trunk-Stitching & Hoist Annex (x=5..8 backing, visible x=6..8, baseline y=6)
        *_flat_parapet_deck(5, 1, 4, 2, timber_slabs, parapet_style="terracotta", west_parapet=False, east_parapet=True),
        {"part": "c25_roof_hoist_beam_1x2", "x": 7, "y": 2},
        {
            "macro": "band_span", "x": 5, "y": 4, "w": 4,
            "left": "tc_band_oak_m", "mids": ["tc_band_oak_m"], "right": "tc_band_oak_r",
        },
        {
            "macro": "wall_span", "x": 5, "y": 5, "w": 4,
            "left": "tc2_wall_brick1f_mA",
            "mids": ["tc2_wall_brick1f_mB", "tc2_wall_brick1f_mA"],
            "right": "tc2_wall_brick1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 5},
        {"part": "c25_win_spice_shutter_2w", "x": 6, "y": 5},
        *_paved_walk(6, 8, 7, 7),
        {"part": "c02_addon_goods_crates_2x1", "x": 6, "y": 7},

        # Forward Left 6w Terracotta-Hip Half-Timber Leather Boutique (x=0..5, y=0..7, baseline y=7)
        {"part": "tc_addon_chimney_pair", "x": 1, "y": 0},
        {"part": "ci_dormer_terracotta_2x2", "x": 3, "y": 0},
        {
            "macro": "ridge_span", "x": 0, "y": 0, "w": 6,
            "left": "tc_roof_hip_l",
            "mids": ["tc_roof_hip_mA", "tc_roof_hip_mB"],
            "right": "tc_roof_hip_r",
        },
        {
            "macro": "wall_span", "x": 0, "y": 3, "w": 6,
            "left": "tc_wall_timber2f_l",
            "mids": ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB"],
            "right": "tc_wall_timber2f_r",
        },
        {"part": "ge_win_timber_pair_3x2", "x": 1, "y": 3},
        {"part": "tc_win_casement_lit_1w", "x": 4, "y": 3},
        {
            "macro": "band_span", "x": 0, "y": 5, "w": 6,
            "left": "tc_band_oak_l", "mids": ["tc_band_oak_m"], "right": "tc_band_oak_r",
        },
        {"part": "c14_addon_striped_awning_3x1", "x": 1, "y": 5},
        {
            "macro": "wall_span", "x": 0, "y": 6, "w": 6,
            "left": "tc2_wall_brick1f_l",
            "mids": ["tc2_wall_brick1f_mA", "tc2_wall_brick1f_mB"],
            "right": "tc2_wall_brick1f_r",
        },
        {"part": "c39_sign_brass_plaque_1x1", "x": 0, "y": 6},
        {"part": "tc_win_twin_post_lit_2w", "x": 1, "y": 6},
        {"part": "cavity_double_2x2", "x": 3, "y": 6},
        {"part": "addon_lantern_lit", "x": 5, "y": 6},
    ]
    buildings.append({
        "id": "c45_fine_leather_luggage_boutique",
        "name": "고급 가죽가방·트렁크 부티크",
        "enName": "Fine Leather & Luggage Boutique",
        "description": "주황 기와 반목조 2층 가죽 공방과 적벽돌 1층 가방 쇼룸 옆으로, 도르래 인양보가 달린 여행용 대형 트렁크 반출동이 결합된 가죽 제품 전문점.",
        "cat": "town",
        "interior": ["shop", "workshop"],
        "tags": _tags(
            "가죽공방", "가방가게", "트렁크상점", "마구간가죽", "여행가방", "피혁점",
            "leather-shop", "luggage", "saddlery", "trunk-maker", "leathergoods",
        ),
        "width": 9,
        "height": 8,
        "stamps": st_15,
        "doorEvents": [_double_oak_door(3, 6)],
    })

    # =========================================================================
    # 16. `c45_brass_lantern_lamp_store` — 황동 랜턴·샹들리에 조명점 (8x8)
    #     `026` Stepped-UP Rear Mass Flagship Kinship: Forward Lower Copper-Flat
    #     Showroom (x=0..4, y=2..7, baseline y=7) + Recessed Higher 2F Lampworks
    #     with Glowing Rooftop Lantern Cupola (x=5..7, y=0..6, baseline y=6)!
    # =========================================================================
    st_16: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 3},
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 5},
        # Recessed Right HIGHER 2F Brass Lampworks (x=4..7 backing, visible x=5..7, y=0..6, baseline y=6)
        *_flat_parapet_deck(4, 0, 4, 2, copper_slabs, west_parapet=False, east_parapet=True),
        {"part": "c12_roof_lantern_cupola_2x2", "x": 5, "y": 0},
        {
            "macro": "wall_span", "x": 4, "y": 3, "w": 4,
            "left": "bg_wall_brick2f_mA",
            "mids": ["bg_wall_brick2f_mB", "bg_wall_brick2f_mA"],
            "right": "bg_wall_brick2f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 3},
        {"part": "tc_win_amber_lit", "x": 6, "y": 3},
        {
            "macro": "wall_span", "x": 4, "y": 5, "w": 4,
            "left": "bg_wall_slate1f_mA",
            "mids": ["bg_wall_slate1f_mB", "bg_wall_slate1f_mA"],
            "right": "bg_wall_slate1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 5},
        {"part": "tc_win_amber_lit", "x": 6, "y": 5},
        {"part": "addon_lantern_lit", "x": 7, "y": 5},
        *_paved_walk(5, 7, 7, 7),
        {"part": "c03_addon_lantern_post_1x2", "x": 5, "y": 6},

        # Forward Left Lower Copper-Flat Chandelier & Lantern Showroom (x=0..4, y=2..7, baseline y=7)
        *_flat_parapet_deck(0, 2, 5, 2, copper_slabs),
        {"part": "c11_roof_skylight_2x1", "x": 1, "y": 3},
        {
            "macro": "band_span", "x": 0, "y": 5, "w": 5,
            "left": "bg_band_l", "mids": ["bg_band_m"], "right": "bg_band_r",
        },
        {"part": "c15_addon_lantern_string_2x1", "x": 1, "y": 5},
        {"part": "c15_addon_lantern_string_2x1", "x": 3, "y": 5},
        {
            "macro": "wall_span", "x": 0, "y": 6, "w": 5,
            "left": "bg_wall_slate1f_l",
            "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
            "right": "bg_wall_slate1f_r",
        },
        {"part": "ci_addon_twin_lamp_1w", "x": 0, "y": 6},
        {"part": "cavity_single_1x2", "x": 1, "y": 6},
        {"part": "tc_win_casement_lit_2w", "x": 2, "y": 6},
        {"part": "c39_addon_lamp_bracket_1x2", "x": 4, "y": 6},
    ]
    buildings.append({
        "id": "c45_brass_lantern_lamp_store",
        "name": "황동 랜턴·샹들리에 조명점",
        "enName": "Brass Lantern & Lamp Store",
        "description": "동판 평지붕 처마 아래 줄등과 쌍등 브래킷이 찬란히 빛나는 전방 전시장 뒤로, 1칸 높게 솟은 유리 랜턴 큐폴라 2층 황동 세공실과 가로등 표본이 선 조명 전문점.",
        "cat": "town",
        "interior": ["shop", "workshop"],
        "tags": _tags(
            "조명가게", "랜턴상점", "샹들리에", "등불가게", "황동세공", "가로등",
            "lantern-shop", "lamp-store", "lighting", "chandelier", "brassworks",
        ),
        "width": 8,
        "height": 8,
        "stamps": st_16,
        "doorEvents": [_single_oak_door(1, 6)],
    })

    # =========================================================================
    # 17. `c45_pocket_watch_chronometer` — 회중시계·크로노미터 시계방 (10x9)
    #     Forward Left 4w Horology Clock Belfry & Pendulum Showcase Tower (x=0..3,
    #     baseline y=8) + Recessed Right 6w Marble Chronometer Salon (x=4..9, y=7)!
    # =========================================================================
    st_17: list[dict[str, Any]] = [
        # Recessed Right 6w Marble & Slate-Flat Chronometer Salon (x=3..9 backing, visible x=4..9, baseline y=7)
        *_flat_parapet_deck(3, 1, 7, 2, slate_slabs, parapet_style="marble", west_parapet=False, east_parapet=True),
        {"part": "c08_crown_estate_cupola_2x2", "x": 6, "y": 0},
        {
            "macro": "wall_span", "x": 3, "y": 4, "w": 7,
            "left": "rm_wall_marble2f_mB",
            "mids": ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 4},
        {"part": "rm_win_pediment_day_2w", "x": 5, "y": 4},
        {"part": "rm_win_juliette_lit_2w", "x": 7, "y": 4},
        {
            "macro": "wall_span", "x": 3, "y": 6, "w": 7,
            "left": "rm_wall_rustic1f_mA",
            "mids": ["rm_wall_rustic1f_mB", "rm_wall_rustic1f_mA"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 6},
        {"part": "c39_sign_corner_clock_1x2", "x": 4, "y": 5},
        {"part": "cavity_arch_2x2", "x": 5, "y": 6},
        {"part": "c02_win_jeweler_display_2w", "x": 7, "y": 6},
        {"part": "c39_addon_lamp_bracket_1x2", "x": 9, "y": 6},
        # Paved marble forecourt (x=4..9, y=8; keeping x=5..6 clear south of arch door!)
        *_paved_walk(4, 9, 8, 8),
        {"part": "c07_addon_marble_urns_1x2", "x": 9, "y": 7},

        # Forward Left 4w Grounded Horology Clock Tower with Pendulum Window (x=0..3, y=0..8, baseline y=8)
        {"part": "cg_tower_slate_clock_top", "x": 0, "y": 0},
        {"part": "cg_tower_clock_shaft_4w", "x": 0, "y": 4},
        {"part": "cg_tower_belfry_frieze_4w", "x": 0, "y": 6},
        {"part": "c02_tower_watchmaker_base_4x2", "x": 0, "y": 7},
    ]
    buildings.append({
        "id": "c45_pocket_watch_chronometer",
        "name": "회중시계·크로노미터 시계방",
        "enName": "Pocket-Watch & Chronometer Shop",
        "description": "황동 진자와 맞물린 기어가 들여다보이는 전방 시계탑 옆으로, 1칸 물러선 백대리석 크로노미터·회중시계 보석 살롱이 결합된 명품 시계 전문점.",
        "cat": "town",
        "interior": ["shop", "workshop"],
        "tags": _tags(
            "시계방", "시계점", "회중시계", "크로노미터", "시계탑상점", "정밀기계",
            "watchmaker", "chronometer", "pocket-watch", "horology", "clock-shop",
        ),
        "width": 10,
        "height": 9,
        "stamps": st_17,
        "doorEvents": [_arch_iron_door(5, 6)],
    })

    # =========================================================================
    # 18. `c45_porcelain_ceramic_boutique` — 백자·도자기 공예 갤러리 (9x8)
    #     Whitewashed-Marble Porcelain Gallery with Cobalt Awning & Crystal/Vase
    #     Vitrine (x=0..4, baseline y=7) + Recessed Kiln Courtyard (x=5..8, y=6)!
    # =========================================================================
    st_18: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 3},
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 5},
        # Recessed Right 4w Glazing Studio & Outdoor Pottery Kiln (x=4..8 backing, visible x=5..8, baseline y=6)
        *_flat_parapet_deck(4, 2, 5, 2, stone_slabs, west_parapet=False, east_parapet=True),
        {
            "macro": "wall_span", "x": 4, "y": 5, "w": 5,
            "left": "sl_wall_ashlar_mA",
            "mids": ["sl_wall_ashlar_mB", "sl_wall_ashlar_mA"],
            "right": "sl_wall_ashlar_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 5},
        {"part": "sl_win_balustrade_1w", "x": 5, "y": 5},
        {"part": "addon_lantern_lit", "x": 8, "y": 5},
        *_paved_walk(5, 8, 7, 7),
        {"part": "c04_addon_pottery_kiln_2x2", "x": 6, "y": 6},

        # Forward Left 5w Pale Ashlar & Glass-Lantern Porcelain Boutique (x=0..4, y=0..7, baseline y=7)
        *_flat_parapet_deck(0, 0, 5, 2, whitewash_slabs, parapet_style="marble"),
        {"part": "c17_roof_glass_lantern_3x2", "x": 1, "y": 0},
        {
            "macro": "wall_span", "x": 0, "y": 3, "w": 5,
            "left": "sl_wall_ashlar_l",
            "mids": ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"],
            "right": "sl_wall_ashlar_r",
        },
        {"part": "c18_win_blue_shutter_2w", "x": 1, "y": 3},
        {"part": "sl_win_balustrade_1w", "x": 3, "y": 3},
        {
            "macro": "band_span", "x": 0, "y": 5, "w": 5,
            "left": "sl_band_cornice_l", "mids": ["sl_band_cornice_m"], "right": "sl_band_cornice_r",
        },
        {"part": "c39_addon_awning_cobalt_3x1", "x": 1, "y": 5},
        {
            "macro": "wall_span", "x": 0, "y": 6, "w": 5,
            "left": "sl_wall_plinth_l", "mids": ["sl_wall_plinth_m"], "right": "sl_wall_plinth_r",
        },
        {"part": "c14_sign_tea_spice_1x1", "x": 0, "y": 6},
        {"part": "cavity_single_1x2", "x": 1, "y": 6},
        {"part": "c45_win_perfume_display_2w", "x": 2, "y": 6},
        {"part": "addon_lantern_lit", "x": 4, "y": 6},
    ]
    buildings.append({
        "id": "c45_porcelain_ceramic_boutique",
        "name": "백자·도자기 공예 갤러리",
        "enName": "Porcelain & Ceramic Boutique",
        "description": "유리 채광창과 청화백자풍 파란 덧창·코발트 차양이 청아한 백색 석조 갤러리 옆으로, 도예 가마가 놓인 유약 번조 마당이 이어지는 도자기 부티크.",
        "cat": "town",
        "interior": ["shop", "workshop"],
        "tags": _tags(
            "도자기점", "백자갤러리", "도예공방", "그릇가게", "청자상점", "세라믹",
            "porcelain", "ceramics", "pottery-shop", "china-boutique", "tableware",
        ),
        "width": 9,
        "height": 8,
        "stamps": st_18,
        "doorEvents": [_single_oak_door(1, 6)],
    })

    # =========================================================================
    # 19. `c45_map_globe_emporium` — 해도·지구본·천구의 상회 (9x9)
    #     Reverse-L Dutch Neck-Gable Cartography House (x=5..8, baseline y=8) +
    #     Recessed Left 5w Brass-Orrery & Star-Chart Atlas Hall (x=0..4, y=7)!
    # =========================================================================
    st_19: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 5, "y": 4},
        {"part": "bg_wall_slate1f_mA", "x": 5, "y": 6},
        # Recessed Left 5w Copper-Flat Atlas & Celestial Globe Hall (x=0..5 backing, visible x=0..4, baseline y=7)
        *_flat_parapet_deck(0, 1, 6, 2, copper_slabs, west_parapet=True, east_parapet=False),
        {"part": "c17_roof_orrery_globe_2x2", "x": 1, "y": 0},
        {
            "macro": "wall_span", "x": 0, "y": 4, "w": 6,
            "left": "bg_wall_brick2f_l",
            "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
            "right": "bg_wall_brick2f_mA",
        },
        {"part": "c36_win_starchart_stained_2w", "x": 1, "y": 4},
        {"part": "bg_win_merchant_1w", "x": 3, "y": 4},
        {"part": "c12_ao_seam_left_1x3", "x": 4, "y": 4},
        {
            "macro": "wall_span", "x": 0, "y": 6, "w": 6,
            "left": "bg_wall_slate1f_l",
            "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
            "right": "bg_wall_slate1f_mA",
        },
        {"part": "c17_sign_owl_book_1x1", "x": 0, "y": 6},
        {"part": "c02_win_book_display_2w", "x": 1, "y": 6},
        {"part": "bg_win_merchant_1w", "x": 3, "y": 6},
        {"part": "c12_ao_seam_left_1x3", "x": 4, "y": 5},
        *_paved_walk(0, 4, 8, 8),
        {"part": "c36_addon_spellbook_lectern_2x1", "x": 1, "y": 8},

        # Forward Right 4w Dutch Neck-Gable Navigator's Shopfront (x=5..8, y=0..8, baseline y=8)
        {"part": "c01_chimney_brick_cottage_1x2", "x": 8, "y": 0},
        {"part": "bg_roof_l", "x": 5, "y": 1},
        {"part": "bg_roof_r", "x": 7, "y": 1},
        {"part": "c25_dutch_neck_gable_4x3", "x": 5, "y": 1},
        {
            "macro": "wall_span", "x": 5, "y": 4, "w": 4,
            "left": "bg_wall_brick2f_l",
            "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
            "right": "bg_wall_brick2f_r",
        },
        {"part": "c25_win_dutch_cross_2w", "x": 6, "y": 4},
        {
            "macro": "band_span", "x": 5, "y": 6, "w": 4,
            "left": "bg_band_l", "mids": ["bg_band_m"], "right": "bg_band_r",
        },
        {"part": "c39_addon_awning_emerald_2x1", "x": 6, "y": 6},
        {
            "macro": "wall_span", "x": 5, "y": 7, "w": 4,
            "left": "bg_wall_slate1f_l",
            "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
            "right": "bg_wall_slate1f_r",
        },
        {"part": "c17_sign_compass_map_1x1", "x": 5, "y": 7},
        {"part": "cavity_single_1x2", "x": 6, "y": 7},
        {"part": "bg_win_merchant_1w", "x": 7, "y": 7},
        {"part": "c39_addon_lamp_bracket_1x2", "x": 8, "y": 7},
    ]
    buildings.append({
        "id": "c45_map_globe_emporium",
        "name": "해도·지구본·천구의 상회",
        "enName": "Map & Globe Emporium",
        "description": "나침반·해도 간판을 단 암스테르담식 목박공 본채 왼편으로, 옥상 대형 황동 천구의와 성좌 스테인드글라스·지도 독서대가 놓인 지도·지구본 상회.",
        "cat": "town",
        "interior": ["library", "shop"],
        "tags": _tags(
            "지도상점", "지구본", "해도상회", "천구의", "항해용품", "고지도",
            "map-shop", "globe-emporium", "cartographer", "atlas-store", "navigation",
        ),
        "width": 9,
        "height": 9,
        "stamps": st_19,
        "doorEvents": [_single_oak_door(6, 7)],
    })

    # =========================================================================
    # 20. `c45_grand_department_store` — 하이스트리트 대백화점(2문) (12x9, 2 doors!)
    #     `050` U-Courtyard / Twin-Pavilion Grand Beaux-Arts Department Store:
    #     Forward Left Fashion Pavilion (x=0..3, baseline y=8, Door #1) +
    #     Recessed Center Gilded-Lantern Atrium Gallery (x=4..7, baseline y=7) +
    #     Forward Right Luxury & Toy Pavilion (x=8..11, baseline y=8, Door #2)!
    # =========================================================================
    st_20: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 3, "y": 4},
        {"part": "bg_wall_slate1f_mA", "x": 3, "y": 6},
        {"part": "bg_wall_slate1f_mA", "x": 8, "y": 4},
        {"part": "bg_wall_slate1f_mA", "x": 8, "y": 6},

        # --- Center Recessed 4w Gilded-Skylight Atrium Rotunda (x=3..8 backing, visible x=4..7, baseline y=7) ---
        *_flat_parapet_deck(3, 1, 6, 2, copper_slabs, parapet_style="marble", west_parapet=False, east_parapet=False),
        {"part": "c33_roof_banquet_lantern_4x2", "x": 4, "y": 0},
        {
            "macro": "wall_span", "x": 3, "y": 4, "w": 6,
            "left": "rm_wall_marble2f_mB",
            "mids": ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"],
            "right": "rm_wall_marble2f_mB",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 4},
        {"part": "c12_ao_seam_left_1x3", "x": 7, "y": 4},
        {"part": "c27_banner_crimson_gold_1x2", "x": 4, "y": 4},
        {"part": "rm_win_rose_oculus_2w", "x": 5, "y": 4},
        {"part": "c27_banner_crimson_gold_1x2", "x": 7, "y": 4},
        {
            "macro": "wall_span", "x": 3, "y": 6, "w": 6,
            "left": "rm_wall_rustic1f_mA",
            "mids": ["rm_wall_rustic1f_mB", "rm_wall_rustic1f_mA"],
            "right": "rm_wall_rustic1f_mB",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 6},
        {"part": "c12_ao_seam_left_1x3", "x": 7, "y": 5},
        {"part": "c33_balcony_palace_ornate_2x1", "x": 5, "y": 5},
        {"part": "c45_win_perfume_display_2w", "x": 5, "y": 6},
        {"part": "tc2_courtyard_floor_mA", "x": 4, "y": 8},
        {"part": "tc2_courtyard_floor_mB", "x": 5, "y": 8},
        {"part": "tc2_courtyard_floor_mA", "x": 6, "y": 8},
        {"part": "tc2_courtyard_floor_mB", "x": 7, "y": 8},
        {"part": "c05_addon_herb_planters_2x1", "x": 5, "y": 8},

        # --- Forward Left 4w Copper-Mansard Couture Entrance Wing (x=0..3, y=1..8, baseline y=8, Door #1) ---
        *_flat_parapet_deck(0, 1, 4, 2, copper_slabs, parapet_style="marble"),
        {"part": "c24_iron_cresting_2x1", "x": 1, "y": 1},
        *_mansard_eave_span(0, 4, 4),
        {"part": "c24_mansard_dormer_2x2", "x": 1, "y": 4},
        {
            "macro": "band_span", "x": 0, "y": 6, "w": 4,
            "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r",
        },
        {"part": "c15_addon_bistro_awning_2x1", "x": 1, "y": 6},
        {
            "macro": "wall_span", "x": 0, "y": 7, "w": 4,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "ci_addon_twin_lamp_1w", "x": 0, "y": 7},
        {"part": "cavity_arch_2x2", "x": 1, "y": 7},
        {"part": "c39_addon_lamp_bracket_1x2", "x": 3, "y": 7},

        # --- Forward Right 4w Copper-Mansard Luxury Entrance Wing (x=8..11, y=1..8, baseline y=8, Door #2) ---
        *_flat_parapet_deck(8, 1, 4, 2, copper_slabs, parapet_style="marble"),
        {"part": "c24_iron_cresting_2x1", "x": 9, "y": 1},
        *_mansard_eave_span(8, 4, 4),
        {"part": "c24_mansard_dormer_2x2", "x": 9, "y": 4},
        {
            "macro": "band_span", "x": 8, "y": 6, "w": 4,
            "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r",
        },
        {"part": "c15_addon_bistro_awning_2x1", "x": 9, "y": 6},
        {
            "macro": "wall_span", "x": 8, "y": 7, "w": 4,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "c39_addon_lamp_bracket_1x2", "x": 8, "y": 7},
        {"part": "cavity_arch_2x2", "x": 9, "y": 7},
        {"part": "ci_addon_twin_lamp_1w", "x": 11, "y": 7},
    ]
    buildings.append({
        "id": "c45_grand_department_store",
        "name": "하이스트리트 대백화점(2문)",
        "enName": "Grand High-Street Department Store",
        "description": "황금 유리 천창과 붉은 카펫 대리석 계단이 빛나는 중앙 아트리움 양옆으로, 동판 망사르드 지붕과 쌍둥이 아치 정문을 갖춘 12×9 플래그십 대백화점.",
        "cat": "town",
        "interior": ["shop", "house"],
        "tags": _tags(
            "백화점", "대백화점", "명품관", "복합쇼핑몰", "대형상점", "번화가백화점", "2문상가",
            "department-store", "emporium", "grand-magasin", "luxury-mall", "two-door",
        ),
        "width": 12,
        "height": 9,
        "stamps": st_20,
        "doorEvents": [
            _arch_iron_door(1, 7),
            _arch_iron_door(9, 7),
        ],
    })

    return buildings


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    PARTS_DIR.mkdir(parents=True, exist_ok=True)

    new_parts = author_c45_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])

    buildings = build_20_highstreet_shops()
    assert len(buildings) == 20, f"Expected 20 buildings, got {len(buildings)}"

    pack_doc = emit_pack_outputs(
        PACK_SLUG,
        PACK_TITLE,
        OUT_DIR,
        buildings,
        lib,
        featured_gif_index=0,
    )
    tiers = [f"{b['id']}={b['tier']}({b['width']}x{b['height']}, doors={len(b['doorEvents'])})" for b in pack_doc["buildings"]]
    print(
        f"[{PACK_SLUG}] OK: new_parts={len(new_parts)}, "
        f"types={pack_doc['typesCount']}, unique2LayerTiles={pack_doc['unique2LayerTiles']}, "
        f"pv={pack_doc['pvErrors']}, overlap={pack_doc['overlapErrors']}\n  "
        + "\n  ".join(tiers)
    )


if __name__ == "__main__":
    main()
