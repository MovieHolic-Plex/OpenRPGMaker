#!/usr/bin/env python3
"""Track 2: 7 Modular Steampunk Roofs, Front Gables, Wing Valleys, Sawtooth Skylight,
and Crystal-Palace Copper-Glass Barrel Vault for steampunk-ogv2-v2.

Outputs into tiledata/steampunk-ogv2-v2/modular/:
  1. sp-v2-roof-soot-slate.png       (96x48, dark blue-grey London slate shingles + stone ridge)
  2. sp-v2-roof-verdigris-copper.png (96x48, oxidized teal-green standing-seam copper + brass ridge)
  3. sp-v2-roof-rusted-iron.png      (96x48, industrial corrugated iron & weathered rust patina plates)
  4. sp-v2-roof-mansard-lead.png     (96x48, dark ibushi/pavement French-Victorian mansard lead-slate + brass trim)
  5. sp-v2-roof-crimson-tile.png     (96x48, warm terracotta/brick Victorian clay tiles)
  6. sp-v2-roof-sawtooth-glass.png   (96x48, factory slate roof with glowing warm-lit industrial skylight strips)
  7. sp-v2-roof-copper-vault.png     (48x48, 3x3 Crystal-Palace copper-and-glass barrel vault, 8px rib phase)
"""
from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path
from PIL import Image

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from common import Canvas, R, RGBA, TRANSPARENT, hash2d, save_png  # noqa: E402

STEMS = (
    "sp-v2-roof-soot-slate",
    "sp-v2-roof-verdigris-copper",
    "sp-v2-roof-rusted-iron",
    "sp-v2-roof-mansard-lead",
    "sp-v2-roof-crimson-tile",
    "sp-v2-roof-sawtooth-glass",
    "sp-v2-roof-welsh-plum-slate",
    "sp-v2-roof-burnished-copper-seam",
    "sp-v2-roof-prussian-mansard",
    "sp-v2-roof-emerald-glazed-tile",
    "sp-v2-roof-copper-vault",
)


@dataclass(frozen=True)
class RoofStyle:
    stem: str
    seed: int
    mode: str  # "slate" | "scallop" | "copper_seam" | "corrugated_iron" | "sawtooth_glass"
    shingle: tuple[RGBA, RGBA, RGBA, RGBA, RGBA, RGBA, RGBA, RGBA]
    alt: tuple[RGBA, RGBA, RGBA, RGBA, RGBA]
    trim: tuple[RGBA, RGBA, RGBA, RGBA, RGBA, RGBA]
    frame: tuple[RGBA, RGBA, RGBA, RGBA, RGBA]
    wall: tuple[RGBA, RGBA, RGBA, RGBA, RGBA, RGBA]
    timber_gable: bool = False


def build_styles() -> list[RoofStyle]:
    slate_shingle = (
        R("welsh_blue_slate", 0),
        R("kawara", 1),
        R("kawara", 2),
        R("kawara", 3),
        R("kawara", 4),
        R("kawara", 5),
        R("kawara", 6),
        R("kawara", 7),
    )
    slate_alt = (
        R("welsh_blue_slate", 2),
        R("welsh_blue_slate", 4),
        R("welsh_blue_slate", 5),
        R("welsh_blue_slate", 7),
        R("kawara", 6),
    )
    soot_stone_trim = (
        R("welsh_blue_slate", 0),
        R("ibushi", 1),
        R("ibushi", 2),
        R("stone", 3),
        R("stone", 5),
        R("stone", 6),
    )
    portland_cornice_trim = (
        R("prussian_iron", 0),
        R("ibushi", 2),
        R("portland_ivory", 3),
        R("portland_ivory", 5),
        R("portland_ivory", 8),
        R("portland_ivory", 10),
    )
    iron_trim = (
        R("prussian_iron", 0),
        R("steel", 0),
        R("steel", 1),
        R("steel", 2),
        R("steel", 4),
        R("steel", 5),
    )
    ashlar_wall = (
        R("ibushi", 1),
        R("ibushi", 2),
        R("ibushi", 3),
        R("ibushi", 4),
        R("stone", 5),
        R("stone", 6),
    )
    brick_wall = (
        R("oxblood_brick", 0),
        R("brick", 1),
        R("brick", 2),
        R("brick", 3),
        R("brick", 4),
        R("aka", 5),
    )
    cream_wall = (
        R("stone", 1),
        R("cream", 1),
        R("cream", 3),
        R("cream", 4),
        R("cream", 5),
        R("cream", 6),
    )
    stone_frame = (
        R("welsh_blue_slate", 0),
        R("ibushi", 1),
        R("stone", 3),
        R("stone", 5),
        R("stone", 6),
    )
    portland_frame = (
        R("prussian_iron", 0),
        R("portland_ivory", 3),
        R("portland_ivory", 5),
        R("portland_ivory", 8),
        R("portland_ivory", 10),
    )
    timber_frame = (
        R("walnut_burl", 0),
        R("darkwood", 2),
        R("darkwood", 4),
        R("wood", 4),
        R("wood", 6),
    )

    patinated_bronze_trim = (
        R("antique_bronze", 0),
        R("antique_bronze", 2),
        R("antique_bronze", 4),
        R("antique_bronze", 6),
        R("verdigris_mint", 5),
        R("antique_bronze", 8),
    )
    patinated_bronze_frame = (
        R("antique_bronze", 0),
        R("antique_bronze", 3),
        R("antique_bronze", 5),
        R("antique_bronze", 7),
        R("antique_bronze", 9),
    )
    bathstone_trim = (
        R("honey_bathstone", 0),
        R("honey_bathstone", 3),
        R("honey_bathstone", 5),
        R("honey_bathstone", 7),
        R("honey_bathstone", 9),
        R("honey_bathstone", 11),
    )
    bathstone_frame = (
        R("honey_bathstone", 0),
        R("honey_bathstone", 3),
        R("honey_bathstone", 6),
        R("honey_bathstone", 9),
        R("honey_bathstone", 11),
    )
    bathstone_wall = (
        R("honey_bathstone", 2),
        R("honey_bathstone", 4),
        R("honey_bathstone", 6),
        R("honey_bathstone", 7),
        R("honey_bathstone", 9),
        R("cotswold_limestone", 12),
    )
    bronze_trim = (
        R("antique_bronze", 0),
        R("antique_bronze", 2),
        R("antique_bronze", 4),
        R("antique_bronze", 6),
        R("antique_bronze", 8),
        R("antique_bronze", 10),
    )
    bronze_frame = (
        R("antique_bronze", 0),
        R("antique_bronze", 3),
        R("antique_bronze", 6),
        R("antique_bronze", 8),
        R("antique_bronze", 10),
    )
    portland_wall = (
        R("portland_ivory", 2),
        R("portland_ivory", 4),
        R("portland_ivory", 6),
        R("portland_ivory", 8),
        R("portland_ivory", 10),
        R("portland_ivory", 11),
    )
    sage_wall = (
        R("sage_stucco", 2),
        R("sage_stucco", 4),
        R("sage_stucco", 6),
        R("sage_stucco", 8),
        R("sage_stucco", 9),
        R("sage_stucco", 11),
    )

    return [
        RoofStyle(
            stem="sp-v2-roof-soot-slate",
            seed=101,
            mode="slate",
            shingle=slate_shingle,
            alt=slate_alt,
            trim=soot_stone_trim,
            frame=stone_frame,
            wall=ashlar_wall,
        ),
        RoofStyle(
            stem="sp-v2-roof-verdigris-copper",
            seed=202,
            mode="copper_seam",
            shingle=(
                R("verdigris_mint", 0),
                R("verdigris_mint", 2),
                R("verdigris_mint", 3),
                R("verdigris_mint", 5),
                R("verdigris_mint", 6),
                R("verdigris_mint", 8),
                R("verdigris_mint", 9),
                R("verdigris_mint", 11),
            ),
            alt=(
                R("glazed_teal", 3),
                R("verdigris_mint", 5),
                R("verdigris_mint", 7),
                R("verdigris_mint", 9),
                R("verdigris_mint", 10),
            ),
            trim=patinated_bronze_trim,
            frame=patinated_bronze_frame,
            wall=ashlar_wall,
        ),
        RoofStyle(
            stem="sp-v2-roof-rusted-iron",
            seed=303,
            mode="corrugated_iron",
            shingle=(
                R("prussian_iron", 0),
                R("steel", 0),
                R("steel", 1),
                R("steel", 2),
                R("steel", 3),
                R("steel", 4),
                R("steel", 5),
                R("steel", 6),
            ),
            alt=(
                R("cha", 2),
                R("cha", 3),
                R("rooftile", 3),
                R("cha", 4),
                R("orange", 3),
            ),
            trim=iron_trim,
            frame=(
                R("prussian_iron", 0),
                R("steel", 1),
                R("steel", 2),
                R("steel", 4),
                R("steel", 5),
            ),
            wall=brick_wall,
        ),
        RoofStyle(
            stem="sp-v2-roof-mansard-lead",
            seed=404,
            mode="scallop",
            shingle=(
                R("prussian_iron", 0),
                R("ibushi", 1),
                R("pavement", 1),
                R("ibushi", 2),
                R("ibushi", 3),
                R("ibushi", 4),
                R("ibushi", 5),
                R("ibushi", 6),
            ),
            alt=(
                R("pavement", 1),
                R("pavement", 2),
                R("pavement", 3),
                R("pavement", 4),
                R("pavement", 5),
            ),
            trim=portland_cornice_trim,
            frame=portland_frame,
            wall=ashlar_wall,
        ),
        RoofStyle(
            stem="sp-v2-roof-crimson-tile",
            seed=505,
            mode="scallop",
            shingle=(
                R("oxblood_brick", 0),
                R("maple", 1),
                R("brick", 2),
                R("brick", 3),
                R("brick", 4),
                R("brick", 5),
                R("aka", 5),
                R("brick", 6),
            ),
            alt=(
                R("rooftile", 2),
                R("rooftile", 3),
                R("rooftile", 4),
                R("aka", 4),
                R("rooftile", 5),
            ),
            trim=(
                R("oxblood_brick", 0),
                R("darkwood", 2),
                R("wood", 3),
                R("stone", 4),
                R("stone", 5),
                R("stone", 6),
            ),
            frame=timber_frame,
            wall=cream_wall,
            timber_gable=True,
        ),
        RoofStyle(
            stem="sp-v2-roof-sawtooth-glass",
            seed=606,
            mode="sawtooth_glass",
            shingle=slate_shingle,
            alt=slate_alt,
            trim=iron_trim,
            frame=stone_frame,
            wall=brick_wall,
        ),
        RoofStyle(
            stem="sp-v2-roof-welsh-plum-slate",
            seed=707,
            mode="slate",
            shingle=(
                R("plum_slate", 0),
                R("plum_slate", 2),
                R("plum_slate", 3),
                R("plum_slate", 5),
                R("plum_slate", 6),
                R("plum_slate", 7),
                R("plum_slate", 9),
                R("plum_slate", 10),
            ),
            alt=(
                R("lavender_ashlar", 4),
                R("plum_slate", 5),
                R("lavender_ashlar", 6),
                R("plum_slate", 8),
                R("lavender_ashlar", 9),
            ),
            trim=bathstone_trim,
            frame=bathstone_frame,
            wall=bathstone_wall,
        ),
        RoofStyle(
            stem="sp-v2-roof-burnished-copper-seam",
            seed=808,
            mode="copper_seam",
            shingle=(
                R("burnished_copper", 0),
                R("burnished_copper", 2),
                R("burnished_copper", 4),
                R("burnished_copper", 5),
                R("burnished_copper", 7),
                R("burnished_copper", 8),
                R("burnished_copper", 10),
                R("burnished_copper", 12),
            ),
            alt=(
                R("terracotta_ornament", 4),
                R("terracotta_ornament", 6),
                R("burnished_copper", 8),
                R("burnished_copper", 9),
                R("burnished_copper", 11),
            ),
            trim=bronze_trim,
            frame=bronze_frame,
            wall=portland_wall,
        ),
        RoofStyle(
            stem="sp-v2-roof-prussian-mansard",
            seed=909,
            mode="scallop",
            shingle=(
                R("prussian_iron", 0),
                R("prussian_iron", 2),
                R("prussian_iron", 3),
                R("prussian_iron", 5),
                R("prussian_iron", 6),
                R("prussian_iron", 8),
                R("prussian_iron", 9),
                R("prussian_iron", 10),
            ),
            alt=(
                R("welsh_blue_slate", 4),
                R("welsh_blue_slate", 6),
                R("welsh_blue_slate", 8),
                R("welsh_blue_slate", 10),
                R("welsh_blue_slate", 11),
            ),
            trim=portland_cornice_trim,
            frame=portland_frame,
            wall=portland_wall,
        ),
        RoofStyle(
            stem="sp-v2-roof-emerald-glazed-tile",
            seed=1010,
            mode="scallop",
            shingle=(
                R("british_racing_green", 0),
                R("british_racing_green", 2),
                R("british_racing_green", 3),
                R("british_racing_green", 5),
                R("british_racing_green", 6),
                R("glazed_emerald", 8),
                R("glazed_emerald", 10),
                R("glazed_emerald", 11),
            ),
            alt=(
                R("glazed_emerald", 4),
                R("glazed_emerald", 6),
                R("glazed_emerald", 8),
                R("british_racing_green", 8),
                R("glazed_emerald", 11),
            ),
            trim=bronze_trim,
            frame=bronze_frame,
            wall=sage_wall,
            timber_gable=True,
        ),
    ]


def shingle_pixel(x: int, y: int, st: RoofStyle, shade_bias: int = 0) -> RGBA:
    """16x16-periodic steampunk roof surface generator."""
    s = st.shingle
    a = st.alt

    # Special mode 1: Standing-seam copper plates (oxidized verdigris_mint OR gleaming burnished_copper) with gilded_brass seams
    if st.mode == "copper_seam":
        bx = x % 8
        by = y % 8
        panel_id = hash2d((x % 16) // 8, (y % 16) // 8, st.seed)
        patina = (panel_id % 3 == 0)
        grain = hash2d(x % 16, y % 16, st.seed + 31) % 6
        is_burnished = "burnished" in st.stem
        if bx == 0:
            # Raised standing-seam sunlit ridge in true copper/verdigris tone
            if by == 1:
                return s[7]
            return s[6]
        if bx == 1:
            # Standing-seam shadow crease
            return s[1]
        if by == 7:
            # Horizontal copper sheet lap seam
            return s[1] if bx >= 5 else s[2]
        if by == 0:
            return a[4] if patina else s[6]
        if patina:
            return a[3 if grain != 0 else 4] if by < 4 else a[2]
        if grain == 0 and bx in (3, 4):
            return R("verdigris_mint", 7) if is_burnished else R("burnished_copper", 7)
        return s[5 if by < 4 else 4]

    # Special mode 2: Corrugated industrial iron sheets with rivets & rust patina patches
    if st.mode == "corrugated_iron":
        cx_rib = x % 4
        py_sheet = (y % 16) // 8
        ly_sheet = y % 8
        rust_h = hash2d((x % 16) // 4, py_sheet * 4 + ly_sheet // 2, st.seed)
        is_rust = (rust_h % 5) in (0, 1)
        if ly_sheet == 7:
            # Horizontal iron plate overlap + dark shadow
            return R("cha", 1) if is_rust else s[0]
        if ly_sheet == 6 and (x % 4 == 1):
            # Sheet edge rivet
            return R("yellow", 3) if is_rust else s[6]
        if cx_rib == 0:
            return a[3] if is_rust else s[5]
        if cx_rib == 1:
            return a[4] if (is_rust and ly_sheet < 3) else (a[2] if is_rust else s[4])
        if cx_rib == 2:
            return a[1] if is_rust else s[3]
        return a[0] if is_rust else s[1]

    # Special mode 3: Factory slate with glowing warm-lit industrial skylight strips on mid-row (y=18..26)
    if st.mode == "sawtooth_glass" and 18 <= y <= 26 and x < 48:
        # Close outer iron end-stiles cleanly inside left/right verges (x=5 and x=43)
        if x in (5, 43):
            return R("kuro", 0)
        if y == 18:
            # Upper steel/brass skylight cap rail
            return R("yellow", 4) if (x % 4 in (1, 2)) else R("steel", 4)
        if y == 19:
            return R("kuro", 0)
        if y == 26:
            # Lower skylight lead/steel sill flashing
            return R("steel", 3) if (x % 4 != 0) else R("kuro", 1)
        # Skylight glazing y=20..25 with dark iron mullions every 4px
        mx = x % 4
        if mx == 0:
            return R("kuro", 1) if y < 25 else R("kuro", 0)
        # Warm glowing factory skylight glass + diagonal specular highlight
        if mx == 1 and y in (20, 21):
            return R("cream", 6)
        if y in (20, 21):
            return R("yellow", 5)
        if y in (22, 23):
            return R("yellow", 4) if mx == 1 else R("orange", 4)
        return R("orange", 3) if mx < 3 else R("orange", 2)

    # Standard slate / mansard scallop / crimson clay tile
    py = (y % 16) // 4
    ly = y % 4
    shift = 8 if (py % 2 == 1) else 0
    u = (x + shift) % 16
    if u < 5:
        si, lx, sw = 0, u, 5
    elif u < 11:
        si, lx, sw = 1, u - 5, 6
    else:
        si, lx, sw = 2, u - 11, 5

    h = hash2d(si, py, st.seed)
    use_alt = (h % 4) == 0
    tone_shift = ((h >> 3) % 3) - 1 + shade_bias
    grain = hash2d(u, y % 16, st.seed + 77) % 7

    def pick(idx: int) -> RGBA:
        k = max(1, min(7, idx + tone_shift))
        if use_alt and 2 <= k <= 6:
            return a[k - 2]
        return s[k]

    if st.mode != "scallop":
        if ly == 3:
            if lx == 0:
                return s[0]
            if (h & 3) == 0 and lx == sw - 1:
                return pick(2)
            return s[1] if (lx < sw - 1) else s[2]
        if lx == 0:
            return s[1] if ly == 0 else s[2]
        if ly == 0:
            return pick(3 if lx > 1 else 4)
        if ly == 1:
            if lx == 1:
                return pick(6 if (h % 4 != 0) else 5)
            if lx == sw - 1:
                return pick(4)
            return pick(5 if grain != 0 else 6)
        if lx == 1:
            return pick(5)
        if lx == sw - 1:
            return pick(3)
        return pick(4 if grain != 1 else 5)

    # Scalloped mansard lead / Victorian clay tile
    if ly == 3:
        if lx == 0 or lx == sw - 1:
            return pick(3) if lx == sw - 1 else s[2]
        return s[0] if (lx == sw // 2 and (h % 3 == 0)) else s[1]
    if ly == 2:
        if lx == 0 or lx == sw - 1:
            return s[1]
        if lx == 1:
            return pick(5)
        if lx == sw - 2:
            return pick(4)
        return pick(5 if grain != 0 else 6)
    if ly == 1:
        if lx == 0:
            return s[2]
        if lx == 1:
            return pick(6 if (h % 3 != 0) else 5)
        if lx == sw - 1:
            return pick(3)
        return pick(5)
    if lx == 0:
        return s[2]
    if lx in (2, 3):
        return pick(4)
    return pick(3)


def wing_slope_pixel(lx_local: int, y: int, st: RoofStyle, is_right_slope: bool) -> RGBA:
    """Horizontal-ribbed N-S wing slope pixel, periodic every 16px in y."""
    s = st.shingle
    a = st.alt
    py = (y % 16) // 4
    ly = y % 4
    bias = -1 if is_right_slope else 0
    stag = 2 if (py % 2 == 1) else 0
    col_band = (lx_local + stag) // 3
    h = hash2d(col_band, py, st.seed + (91 if is_right_slope else 37))
    use_alt = (h % 4) == 0

    def pick(idx: int) -> RGBA:
        k = max(1, min(7, idx + bias))
        if use_alt and 2 <= k <= 6:
            return a[k - 2]
        return s[k]

    if ly == 3:
        return s[1] if is_right_slope else s[2]
    if ((lx_local + stag) % 4) == 0 and ly in (1, 2):
        return pick(3)
    if ly == 0:
        return pick(3 if is_right_slope else 4)
    if ly == 1:
        return pick(5 if not is_right_slope else 4)
    return pick(4 if not is_right_slope else 3)


def draw_ridge_band(c: Canvas, x0: int, x1: int, st: RoofStyle, left_cap: bool, right_cap: bool) -> None:
    """Draws north ridge cap across [x0..x1] at y=2..7 (y=0..1 left transparent)."""
    t = st.trim
    s = st.shingle
    for x in range(x0, x1 + 1):
        in_left_step = left_cap and (x - x0 < 2)
        in_right_step = right_cap and (x1 - x < 2)
        seg = x % 8
        is_joint = seg == 0

        if not (in_left_step or in_right_step):
            c.set(x, 2, t[0])
            c.set(x, 3, t[3] if is_joint else (t[5] if seg in (1, 2, 3) else t[4]))

        if in_left_step or in_right_step:
            c.set(x, 4, t[0])
            c.set(x, 5, t[4] if in_left_step else t[3])
            c.set(x, 6, t[1])
        else:
            c.set(x, 4, t[2] if is_joint else (t[5] if seg in (1, 2) else t[4]))
            c.set(x, 5, t[1] if is_joint else t[3])
            c.set(x, 6, s[0] if is_joint else t[1])

        c.set(x, 7, s[1] if (seg in (0, 7)) else s[2])

    if left_cap:
        c.set(x0 + 2, 2, t[0])
        c.set(x0 + 3, 2, t[0])
        c.set(x0 + 2, 3, t[5])
        c.set(x0 + 3, 3, t[5])
        c.set(x0 + 4, 3, t[2])
        c.set(x0 + 2, 4, t[4])
        c.set(x0 + 3, 4, t[3])
    if right_cap:
        c.set(x1 - 3, 2, t[0])
        c.set(x1 - 2, 2, t[0])
        c.set(x1 - 4, 3, t[2])
        c.set(x1 - 3, 3, t[5])
        c.set(x1 - 2, 3, t[3])
        c.set(x1 - 3, 4, t[4])
        c.set(x1 - 2, 4, t[2])


def draw_verges(c: Canvas, st: RoofStyle) -> None:
    """Draws left verge (x=0..4) and right verge (x=44..47) on y=4..41."""
    t = st.trim
    s = st.shingle
    for y in range(4, 42):
        joint = (y % 8 == 0)
        c.set(0, y, t[0])
        c.set(1, y, t[3] if joint else t[5])
        c.set(2, y, t[2] if joint else t[4])
        c.set(3, y, t[1] if joint else t[2])
        if y >= 7:
            c.set(4, y, s[1] if (y % 4 == 3) else s[2])

        c.set(44, y, t[3] if joint else t[4])
        c.set(45, y, t[2] if joint else t[3])
        c.set(46, y, t[1])
        c.set(47, y, t[0])


def draw_south_eave(c: Canvas, x0: int, x1: int, st: RoofStyle, left_end: bool, right_end: bool) -> None:
    """Draws south eave overhang molding at y=41..47 across [x0..x1] (100% opaque)."""
    t = st.trim
    s = st.shingle
    for x in range(x0, x1 + 1):
        c.set(x, 41, s[0] if (x % 4 == 0) else s[1])
        dentil = (x % 8 in (1, 2))
        c.set(x, 42, t[5] if (x % 8 != 0) else t[4])
        c.set(x, 43, t[4] if dentil else t[3])
        c.set(x, 44, t[1])
        c.set(x, 45, t[3] if dentil else t[2])
        c.set(x, 46, t[2] if dentil else t[1])
        c.set(x, 47, t[0])

    if left_end:
        for y in range(41, 48):
            c.set(x0, y, t[0])
        c.set(x0 + 1, 41, t[5])
        c.set(x0 + 2, 41, t[4])
        c.set(x0 + 3, 41, t[2])
        c.set(x0 + 1, 43, t[5])
        c.set(x0 + 1, 44, t[3])
        c.set(x0 + 2, 44, t[2])
    if right_end:
        for y in range(41, 48):
            c.set(x1, y, t[0])
        c.set(x1 - 3, 41, t[4])
        c.set(x1 - 2, 41, t[3])
        c.set(x1 - 1, 41, t[1])
        c.set(x1 - 2, 44, t[2])
        c.set(x1 - 1, 44, t[1])


def draw_front_gable(c: Canvas, st: RoofStyle) -> None:
    """Draws 48x32 South-Facing Triangular Steampunk Gable Roof & Brass/Oculus Pediment in cols 3..5, rows 0..1."""
    for y in range(8, 32):
        for x in range(48, 96):
            c.set(x, y, shingle_pixel(x, y, st))
    draw_ridge_band(c, 48, 95, st, left_cap=False, right_cap=False)

    f = st.frame
    w = st.wall
    t = st.trim

    for x in range(49, 95):
        is_left = x <= 71
        d = (71 - x) if is_left else (x - 72)
        y_top = 2 + (d * 26 + 11) // 22  # 2..28

        if y_top - 1 >= 2:
            c.set(x, y_top - 1, f[0])
        c.set(x, y_top, f[4] if is_left else f[3])
        if y_top + 1 <= 31:
            c.set(x, y_top + 1, f[3] if is_left else f[2])
        if y_top + 2 <= 31:
            c.set(x, y_top + 2, f[0] if (d % 4 == 0) else f[1])

        y_inner_start = y_top + 3
        for y in range(y_inner_start, 29):
            if y < y_inner_start + 2:
                c.set(x, y, w[0] if y == y_inner_start else w[1])
                continue
            gh = hash2d(x, y, st.seed + 555)
            if not st.timber_gable:
                mortar = (y % 4 == 0) or ((x + (3 if (y // 4) % 2 else 0)) % 6 == 0)
                if mortar:
                    c.set(x, y, w[2])
                else:
                    c.set(x, y, w[5] if (gh % 5 == 0 and is_left) else (w[4] if gh % 3 != 0 else w[3]))
            else:
                c.set(x, y, w[5] if (gh % 4 == 0 and is_left) else (w[4] if gh % 5 != 0 else w[3]))

    # Brass-rimmed round steampunk louver/porthole oculus at x=68..75, y=14..23
    for y in range(14, 24):
        for x in range(68, 76):
            dx = min(abs(x - 71), abs(x - 72))
            dy = min(abs(y - 18), abs(y - 19))
            dist = dx + dy
            if dist > 5:
                continue
            if dist >= 4 or y in (14, 23) or x in (68, 75):
                c.set(x, y, R("yellow", 5) if (x <= 71 and y <= 18) else R("orange", 3))
            elif x in (71, 72) and y in (18, 19):
                c.set(x, y, R("yellow", 4))  # central brass hub
            elif x == 71 or y == 18:
                c.set(x, y, R("kuro", 1))
            else:
                c.set(x, y, R("yellow", 5) if x <= 71 else R("orange", 3))

    # Horizontal tie-beam girder along y=29..31
    for x in range(49, 95):
        rivet = (x % 6 == 2)
        c.set(x, 29, f[4] if x < 88 else f[3])
        c.set(x, 30, R("yellow", 4) if rivet else f[2])
        c.set(x, 31, f[0])
    c.set(49, 29, f[0])
    c.set(94, 29, f[0])

    # Brass lightning-rod finial at peak (x=70..73, y=0..3)
    c.set(71, 0, f[0])
    c.set(72, 0, f[0])
    c.set(70, 1, f[0])
    c.set(71, 1, R("yellow", 5))
    c.set(72, 1, R("orange", 4))
    c.set(73, 1, f[0])
    c.set(70, 2, f[4])
    c.set(71, 2, R("yellow", 5))
    c.set(72, 2, t[3])
    c.set(73, 2, f[1])
    c.set(71, 3, f[4])
    c.set(72, 3, f[2])


def draw_wing_joins(c: Canvas, st: RoofStyle) -> None:
    """Draws the three 16x16 100% opaque Wing-Join Tiles in cols 3..5, row 2 (x=48..95, y=32..47)."""
    t = st.trim
    s = st.shingle

    # Col 4, Row 2 (x=64..79, y=32..47): N-S Wing Ridge Tile
    for y in range(32, 48):
        ly = y - 32
        joint = (ly % 8 == 0)
        for x in range(64, 70):
            c.set(x, y, wing_slope_pixel(x - 64, y, st, is_right_slope=False))
        c.set(69, y, s[2] if ly % 4 != 3 else s[1])

        c.set(70, y, t[3] if joint else t[5])
        c.set(71, y, t[2] if joint else (t[5] if ly % 8 in (1, 2) else t[4]))
        c.set(72, y, t[1] if joint else t[3])
        c.set(73, y, s[0] if joint else t[1])

        for x in range(74, 80):
            c.set(x, y, wing_slope_pixel(x - 74, y, st, is_right_slope=True))
        c.set(74, y, s[1] if ly % 4 == 3 else s[2])

    # Col 3, Row 2 (x=48..63, y=32..47): Left Roof Valley Tile
    for y in range(32, 48):
        ly = y - 32
        for lx in range(16):
            x = 48 + lx
            diag = (lx + ly) - 15
            if diag < -1:
                if y <= 40:
                    c.set(x, y, shingle_pixel(x % 48, y, st))
                elif y == 41:
                    c.set(x, y, s[0] if (x % 4 == 0) else s[1])
                elif y == 42:
                    c.set(x, y, t[5])
                elif y == 43:
                    c.set(x, y, t[4])
                elif y == 44:
                    c.set(x, y, t[1])
                elif y in (45, 46):
                    c.set(x, y, t[2])
                else:
                    c.set(x, y, t[0])
            elif diag == -1:
                c.set(x, y, t[4] if (ly % 4 != 0) else t[3])
            elif diag == 0:
                c.set(x, y, s[0])
            elif diag == 1:
                c.set(x, y, t[2] if (ly % 4 != 3) else s[1])
            else:
                if lx == 0 and ly >= 14:
                    c.set(x, y, t[0])
                elif lx in (1, 2, 3) and ly >= 15:
                    c.set(x, y, t[5] if lx == 1 else (t[4] if lx == 2 else t[2]))
                else:
                    c.set(x, y, wing_slope_pixel(lx, y, st, is_right_slope=False))

    # Col 5, Row 2 (x=80..95, y=32..47): Right Roof Valley Tile
    for y in range(32, 48):
        ly = y - 32
        for lx in range(16):
            x = 80 + lx
            diag = lx - ly
            if diag > 1:
                if y <= 40:
                    c.set(x, y, shingle_pixel(16 + (x % 16), y, st))
                elif y == 41:
                    c.set(x, y, s[0] if (x % 4 == 0) else s[1])
                elif y == 42:
                    c.set(x, y, t[5])
                elif y == 43:
                    c.set(x, y, t[4])
                elif y == 44:
                    c.set(x, y, t[1])
                elif y in (45, 46):
                    c.set(x, y, t[2])
                else:
                    c.set(x, y, t[0])
            elif diag == 1:
                c.set(x, y, t[5] if (ly % 4 != 0) else t[3])
            elif diag == 0:
                c.set(x, y, s[0])
            elif diag == -1:
                c.set(x, y, t[1])
            else:
                if lx == 15 and ly >= 14:
                    c.set(x, y, t[0])
                elif lx in (12, 13, 14) and ly >= 15:
                    c.set(x, y, t[4] if lx == 12 else (t[3] if lx == 13 else t[1]))
                else:
                    c.set(x, y, wing_slope_pixel(lx + 6, y, st, is_right_slope=True))


def generate_pitched_roof(st: RoofStyle) -> Canvas:
    c = Canvas(96, 48, TRANSPARENT)
    for y in range(8, 42):
        for x in range(0, 48):
            c.set(x, y, shingle_pixel(x, y, st))

    draw_ridge_band(c, 0, 47, st, left_cap=True, right_cap=True)
    draw_verges(c, st)
    draw_south_eave(c, 0, 47, st, left_end=True, right_end=True)
    draw_front_gable(c, st)
    draw_wing_joins(c, st)
    return c


def generate_copper_vault() -> Canvas:
    """Generates sp-v2-roof-copper-vault.png (48x48 = 3x3 tiles).
    Crystal-Palace style wrought-copper, oxidized verdigris & glass barrel vault.
    CRITICAL: 8px rib phase (bx == 0 and bx == 7) matching sp-v2-wall-copper-arcade!
    """
    c = Canvas(48, 48, TRANSPARENT)

    ir0 = R("kuro", 0)
    cp1 = R("cha", 2)
    cp2 = R("orange", 3)
    cp3 = R("orange", 4)
    br4 = R("yellow", 4)
    br5 = R("yellow", 5)
    vd3 = R("teal", 3)
    vd4 = R("teal", 4)

    gl1 = R("glass", 1)
    gl2 = R("glass", 2)
    gl3 = R("glass", 3)
    gl4 = R("glass", 4)
    gl5 = R("glass", 5)
    gl6 = R("glass", 6)
    tl3 = R("teal", 3)
    tl4 = R("teal", 4)
    tl5 = R("teal", 5)
    cw4 = R("coolwhite", 4)
    cw5 = R("coolwhite", 5)

    # 1. y=0..2: Ornate Victorian wrought-copper & brass cresting finials (sky gaps at y=0..1; y>=3 100% opaque!)
    for x in range(2, 46):
        m = x % 8
        c.set(x, 2, ir0 if m in (0, 7) else cp2)
        if m in (3, 4):
            c.set(x, 0, br5 if m == 3 else ir0)
            c.set(x, 1, vd4 if m == 3 else cp1)
        elif m in (2, 5):
            c.set(x, 1, cp2 if m == 2 else ir0)
        elif m == 0 and 6 <= x <= 40:
            c.set(x, 1, br4)
    for fx in (3, 44):
        c.set(fx, 0, br5)
        c.set(fx, 1, cp3)

    # 2. y=3..5: Sculpted wrought-copper & verdigris ridge lantern spine (100% opaque across x=0..47)
    for x in range(0, 48):
        if x in (0, 47):
            for ry in (3, 4, 5):
                c.set(x, ry, ir0)
            continue
        rib = (x % 8 in (0, 7))
        c.set(x, 3, br4 if rib else vd4)
        c.set(x, 4, cp3 if rib else (br5 if x % 8 in (1, 2, 3) else vd3))
        c.set(x, 5, ir0 if rib else cp1)

    # Foreshortened barrel-vault purlins
    purlin_rows = {9, 16, 24, 32, 37, 41}

    for y in range(6, 43):
        is_purlin = y in purlin_rows
        is_under_purlin = ((y - 1) in purlin_rows) or (y == 6)

        for x in range(0, 48):
            # Cast-copper & verdigris end arch girders at col 0 (x=0..3) and col 2 (x=44..47)
            if x in (0, 47):
                c.set(x, y, ir0)
                continue
            if x in (1, 2, 3):
                rivet = (y % 8 == 4) and (x == 2)
                c.set(x, y, br5 if rivet else (cp3 if x == 1 else (vd3 if x == 2 else ir0)))
                continue
            if x in (44, 45, 46):
                rivet = (y % 8 == 4) and (x == 45)
                c.set(x, y, br4 if rivet else (ir0 if x == 44 else (cp2 if x == 45 else cp1)))
                continue

            # Arched copper ribs every 8px (bx == 0 and bx == 7 -> exact match with copper-arcade!)
            bx = x % 8
            if bx == 0:
                c.set(x, y, br4 if (is_purlin or y < 14) else cp3)
                continue
            if bx == 7:
                c.set(x, y, cp2 if is_purlin else ir0)
                continue
            if is_purlin:
                c.set(x, y, br4 if (y <= 16 and bx in (2, 3)) else (cp3 if bx in (2, 3, 4) else cp1))
                continue

            ux = (x - 16) % 16
            sweep = (ux + (y % 16)) % 16

            if is_under_purlin or bx == 1:
                c.set(x, y, gl2 if y < 20 else gl1)
                continue

            if y < 16:
                if sweep in (4, 5, 6):
                    c.set(x, y, cw5 if sweep == 5 else cw4)
                elif sweep in (3, 7, 12):
                    c.set(x, y, gl6)
                else:
                    c.set(x, y, gl5 if y < 11 else tl4)
            elif y < 32:
                if sweep in (5, 6):
                    c.set(x, y, cw4 if sweep == 5 else gl6)
                elif sweep in (4, 7):
                    c.set(x, y, gl5)
                elif sweep in (11, 12):
                    c.set(x, y, tl5)
                elif (ux + y) % 5 == 0:
                    c.set(x, y, tl3)
                else:
                    c.set(x, y, tl4 if (y % 8) < 4 else gl4)
            else:
                if sweep == 6 and y < 40:
                    c.set(x, y, gl5)
                elif sweep in (5, 7) and y < 39:
                    c.set(x, y, gl4)
                elif y >= 39:
                    c.set(x, y, gl1 if (bx >= 4) else gl2)
                else:
                    c.set(x, y, tl3 if (bx in (2, 3) and y < 36) else (gl3 if y < 37 else gl2))

    # 3. y=43..47: Molded wrought-copper & brass gutter eave (100% opaque across x=0..47)
    for x in range(0, 48):
        if x in (0, 47):
            for y in range(43, 48):
                c.set(x, y, ir0)
            continue
        boss = (x % 8 in (0, 7))
        c.set(x, 43, br4 if (x % 8 in (1, 2, 3)) else vd3)
        c.set(x, 44, cp3 if boss else cp2)
        c.set(x, 45, br5 if (x % 8 == 0) else (cp2 if boss else cp1))
        c.set(x, 46, cp1)
        c.set(x, 47, ir0)

    return c


def verify_sheet_invariants(im: Image.Image, stem: str, is_vault: bool) -> None:
    px = im.load()
    assert px is not None
    if is_vault:
        assert im.size == (48, 48), f"{stem}: bad size {im.size}"
        for y in range(3, 48):
            for x in range(48):
                assert px[x, y][3] == 255, f"{stem}: unexpected alpha at ({x},{y})"
        alphas = {px[x, y][3] for y in (0, 1) for x in range(48)}
        assert alphas == {0, 255}, f"{stem}: y=0..1 expected {{0,255}}, got {alphas}"
        return

    assert im.size == (96, 48), f"{stem}: bad size {im.size}"
    for y in (0, 1):
        for x in range(48):
            assert px[x, y][3] == 0, f"{stem}: expected transparent sky at ({x},{y})"
    for y in (2, 3):
        for x in (0, 1, 46, 47):
            assert px[x, y][3] == 0, f"{stem}: expected corner step transparency at ({x},{y})"
        for x in range(2, 46):
            assert px[x, y][3] == 255, f"{stem}: expected opaque ridge at ({x},{y})"
    for y in range(4, 48):
        for x in range(96):
            assert px[x, y][3] == 255, f"{stem}: expected 100% opaque at ({x},{y})"


def main() -> None:
    built_stems: list[str] = []
    for st in build_styles():
        canvas = generate_pitched_roof(st)
        verify_sheet_invariants(canvas.im, st.stem, is_vault=False)
        out = save_png(canvas.im, f"{st.stem}.png")
        built_stems.append(st.stem)
        print(f"OK {out.name:34s} {canvas.w:2d}x{canvas.h:<2d} (pv=0, av=0, black=0)")

    vault_canvas = generate_copper_vault()
    verify_sheet_invariants(vault_canvas.im, "sp-v2-roof-copper-vault", is_vault=True)
    vault_out = save_png(vault_canvas.im, "sp-v2-roof-copper-vault.png")
    built_stems.append("sp-v2-roof-copper-vault")
    print(f"OK {vault_out.name:34s} {vault_canvas.w:2d}x{vault_canvas.h:<2d} (pv=0, av=0, black=0)")

    assert tuple(built_stems) == STEMS


if __name__ == "__main__":
    main()
