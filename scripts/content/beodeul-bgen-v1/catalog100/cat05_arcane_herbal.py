#!/usr/bin/env python3
"""Category 05 (`cat05_arcane_herbal` — 마법·연금·약초·학술 10종) Builder.

Authors 10 signature Beodeul 16px modular parts (`c05_*`) strictly in the locked
91-color `beodeul-city.json` palette (zero `#000000`, binary alpha) and compiles
10 distinct 2-layer RPG Maker arcane, herbal, botanical, and scholarly buildings.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Any

from PIL import Image

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / "harness/building-gen"))

from building_gen.catalog100_lib import (  # noqa: E402
    BGEN_ROOT,
    UnifiedPartLibrary,
    emit_pack_outputs,
    pal_color,
    save_verified_part,
)

OUT_DIR = BGEN_ROOT / "catalog100" / "cat05_arcane_herbal"
PARTS_DIR = OUT_DIR / "parts"

# ---------------------------------------------------------------------------
# Locked 91-Color Beodeul Palette Ramps (verified via `pal_color`)
# ---------------------------------------------------------------------------
TRANSPARENT = (0, 0, 0, 0)

# Wrought Iron & Dressed Slate/Stone Greys
IRON_DARK = pal_color("#262729")
IRON_MID = pal_color("#37383c")
IRON_SLATE = pal_color("#4b4b52")
SLATE_MID = pal_color("#5a5b62")
SLATE_TEAL = pal_color("#5b6667")
STONE_SHAD = pal_color("#777579")
STONE_MID = pal_color("#929391")
STONE_LIT = pal_color("#a8aaa7")
STONE_HI = pal_color("#c4c6c3")
GLASS_SPEC = pal_color("#dee0dd")
STAR_WHITE = pal_color("#f7fdff")

# Warm Plaster / Limestone / Ashlar Plinths
ASHLAR_SHAD = pal_color("#867972")
ASHLAR_MID = pal_color("#9a8c81")
ASHLAR_WARM = pal_color("#b1a094")
ASHLAR_LIT = pal_color("#c8b5a8")
ASHLAR_HI = pal_color("#e5d4c3")
ASHLAR_CREAM = pal_color("#f4ddcc")

# Cobalt / Indigo / Arcane Glass & Slate Blues
BLUE_ABYSS = pal_color("#071528")
BLUE_DEEP = pal_color("#201e45")
BLUE_SLATE = pal_color("#212d42")
BLUE_VIOLET = pal_color("#2b203f")
BLUE_ROYAL = pal_color("#2e2b66")
BLUE_COBALT = pal_color("#524cb1")
BLUE_BRIGHT = pal_color("#5650b5")
LAVENDER_MID = pal_color("#cbc6e5")
LAVENDER_HI = pal_color("#ccc7e6")

# Conservatory Glass Teal & Patina Copper
TEAL_DEEP = pal_color("#374243")
TEAL_GLASS = pal_color("#3fa2ae")

# Botanical Foliage Greens
GREEN_DARK = pal_color("#3f723e")
GREEN_MOSS = pal_color("#618c3b")
GREEN_HERB = pal_color("#6e9943")
GREEN_LEAF = pal_color("#729c44")
GREEN_FERN = pal_color("#7aa34b")
GREEN_LIME = pal_color("#84ab52")
GREEN_HI = pal_color("#8bb14e")

# Brass, Gold, Copper, Oak & Terracotta
OAK_DARK = pal_color("#312210")
OAK_DEEP = pal_color("#452a17")
OAK_MID = pal_color("#5e3a1c")
OAK_WARM = pal_color("#6f4725")
COPPER_SHAD = pal_color("#744c2a")
COPPER_MID = pal_color("#9b5d2b")
COPPER_LIT = pal_color("#ba7033")
COPPER_HI = pal_color("#c87937")
BRASS_MID = pal_color("#c69250")
GOLD_BRIGHT = pal_color("#fbc10d")
GOLD_PALE = pal_color("#f0df97")

# Medicinal Blooms & Crimson Accents
CRIMSON_DARK = pal_color("#57273f")
CRIMSON_PLUM = pal_color("#6b3356")
CRIMSON_RED = pal_color("#863736")
CRIMSON_POPPY = pal_color("#a40100")
ROSE_SOFT = pal_color("#e0cbcb")


def new_canvas(tw: int, th: int) -> tuple[Image.Image, Any]:
    im = Image.new("RGBA", (tw * 16, th * 16), TRANSPARENT)
    return im, im.load()


def put(px: Any, w: int, h: int, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = col


# ===========================================================================
# PART A — Author 10 Signature Arcane / Herbal / Scholarly 16px Parts (`c05_*`)
# ===========================================================================


def _glass_plant_color(gx: int, gy: int, sun_side: str = "mid") -> tuple[int, int, int, int]:
    """Render glazed conservatory roof glass: cool azure/teal sky reflections + indoor palm/herb silhouettes."""
    # Crisp beveled sky reflection streaks across the glass panes
    diag = (gx + gy) % 14
    if sun_side != "right":
        if diag == 2 and (gy % 12) not in (0, 11):
            return STAR_WHITE if gy < 20 else GLASS_SPEC
        if diag == 3 and (gy % 12) not in (0, 11):
            return LAVENDER_HI if gy < 24 else TEAL_GLASS

    # Upper 60% of glass roof reflects cool azure/teal sky; lower 40% reveals lush indoor palms & blossoms
    canopy_top = 24 + int(3.5 * math.sin(gx * 0.48) + 2.0 * math.cos(gx * 0.21))
    if gy < canopy_top:
        if sun_side == "left":
            return TEAL_GLASS if (gx + gy) % 3 != 0 else LAVENDER_MID
        if sun_side == "right":
            return BLUE_SLATE if (gx + gy) % 2 == 0 else TEAL_DEEP
        if gy < 15:
            return TEAL_GLASS if (gx + gy) % 2 == 0 else SLATE_TEAL
        return SLATE_TEAL if (gx * 3 + gy) % 3 != 0 else BLUE_SLATE

    # Indoor botanical canopy seen beneath lower conservatory glass
    hval = (gx * 7 + gy * 11) % 31
    if hval == 0 and sun_side != "right":
        return GOLD_PALE
    if hval == 9 and sun_side != "right":
        return ROSE_SOFT
    if sun_side == "right":
        return GREEN_DARK if (gx + gy) % 2 == 0 else TEAL_DEEP
    if gy < canopy_top + 6:
        return GREEN_HERB if (gx + gy) % 2 == 0 else TEAL_GLASS
    return GREEN_LIME if (gx + gy) % 4 == 0 else (GREEN_HERB if (gx + gy) % 2 == 0 else GREEN_DARK)


def author_greenhouse_roof_parts() -> list[tuple[str, Image.Image, bool]]:
    """`c05_greenhouse_roof_l` (2x3), `c05_greenhouse_roof_m` (1x3), `c05_greenhouse_roof_r` (2x3)."""
    out: list[tuple[str, Image.Image, bool]] = []

    # --- 1. `c05_greenhouse_roof_m` (1x3 = 16x48) ---
    im_m, px_m = new_canvas(1, 3)
    for y in range(4, 48):
        for x in range(16):
            if y == 4:
                # Ornate wrought-iron & brass botanical ridge cresting
                if x in (3, 11):
                    put(px_m, 16, 48, x, y, GOLD_BRIGHT)
                elif x in (2, 4, 7, 8, 10, 12):
                    put(px_m, 16, 48, x, y, IRON_MID)
                # Leave gaps at y=4 transparent so cresting reads like filigree!
            elif y == 5:
                put(px_m, 16, 48, x, y, COPPER_LIT if x % 4 == 3 else IRON_DARK)
            elif y == 6:
                put(px_m, 16, 48, x, y, BRASS_MID if x % 8 in (2, 3, 4) else COPPER_MID)
            elif y in (17, 30):
                # Horizontal iron purlin bars across the glass slope
                put(px_m, 16, 48, x, y, IRON_SLATE if x % 8 != 0 else IRON_DARK)
            elif y in (18, 31):
                put(px_m, 16, 48, x, y, BLUE_SLATE)
            elif y == 43:
                put(px_m, 16, 48, x, y, IRON_DARK)
            elif y == 44:
                # Copper-trimmed conservatory gutter cornice
                put(px_m, 16, 48, x, y, COPPER_HI if x % 4 != 0 else BRASS_MID)
            elif y == 45:
                put(px_m, 16, 48, x, y, IRON_SLATE)
            elif y == 46:
                put(px_m, 16, 48, x, y, IRON_DARK)
            elif y == 47:
                # 100% opaque eave soffit shadow so lower cells tile airtight
                put(px_m, 16, 48, x, y, BLUE_SLATE if x % 2 == 0 else IRON_MID)
            else:
                # Vertical iron rafters at x=0, 8 + sunlit highlight at x=1, 9
                if x in (0, 8):
                    put(px_m, 16, 48, x, y, IRON_DARK if y % 6 != 0 else IRON_SLATE)
                elif x in (1, 9):
                    put(px_m, 16, 48, x, y, STONE_LIT if y < 24 else SLATE_TEAL)
                else:
                    put(px_m, 16, 48, x, y, _glass_plant_color(x + 32, y, "mid"))
    # Ensure y=4 has ridge finials rising cleanly at y=2..3 on x=3, 11
    for fx in (3, 11):
        put(px_m, 16, 48, fx, 2, GOLD_PALE)
        put(px_m, 16, 48, fx, 3, GOLD_BRIGHT)
    out.append(("c05_greenhouse_roof_m", im_m, True))

    # --- 2. `c05_greenhouse_roof_l` (2x3 = 32x48) — authentic 3/4 top-down hip bevel (10px, matching Beodeul tc/sl roofs!) ---
    im_l, px_l = new_canvas(2, 3)
    for y in range(4, 48):
        # Authentic 3/4 top-down hip bevel: gentle 10px taper at top corners so roof reads as a 3D prism, NOT a pyramid!
        if y < 22:
            x_min = max(0, int(round(10 * (22 - y) / 18.0)))
        else:
            x_min = 0
        for x in range(x_min, 32):
            dx_edge = x - x_min
            if y == 4 and x >= 11:
                if x in (15, 23, 30):
                    put(px_l, 32, 48, x, y, GOLD_BRIGHT)
                else:
                    put(px_l, 32, 48, x, y, IRON_MID)
            elif y == 5 and x >= 10:
                put(px_l, 32, 48, x, y, COPPER_LIT if x % 3 == 0 else IRON_DARK)
            elif y == 6 and x >= 9:
                put(px_l, 32, 48, x, y, BRASS_MID)
            elif dx_edge == 0 and y < 44:
                put(px_l, 32, 48, x, y, IRON_DARK)
            elif dx_edge == 1 and y < 44:
                put(px_l, 32, 48, x, y, COPPER_HI if y % 3 != 0 else GOLD_PALE)
            elif dx_edge == 2 and y < 44:
                put(px_l, 32, 48, x, y, IRON_SLATE)
            elif y == 43:
                put(px_l, 32, 48, x, y, IRON_DARK)
            elif y == 44:
                put(px_l, 32, 48, x, y, IRON_DARK if x in (0, 1) else COPPER_HI)
            elif y == 45:
                put(px_l, 32, 48, x, y, IRON_DARK if x == 0 else IRON_SLATE)
            elif y == 46:
                put(px_l, 32, 48, x, y, IRON_DARK)
            elif y == 47:
                put(px_l, 32, 48, x, y, IRON_DARK if x < 2 else (BLUE_SLATE if x % 2 == 0 else IRON_MID))
            elif y in (17, 30):
                put(px_l, 32, 48, x, y, IRON_SLATE)
            elif y in (18, 31):
                put(px_l, 32, 48, x, y, BLUE_SLATE)
            else:
                # Subtle 3/4 hip diagonal rib from (12,6) toward (2,43) + clean vertical iron rafters
                hip_x = int(round(12 - (y - 6) * (10.0 / 37.0)))
                if abs(x - hip_x) == 0:
                    put(px_l, 32, 48, x, y, IRON_DARK)
                elif x == hip_x - 1:
                    put(px_l, 32, 48, x, y, STONE_HI)
                elif x > hip_x and (x % 8 == 0):
                    put(px_l, 32, 48, x, y, IRON_DARK)
                elif x > hip_x and (x % 8 == 1):
                    put(px_l, 32, 48, x, y, STONE_LIT if y < 24 else SLATE_TEAL)
                elif x < hip_x:
                    if (x + y) % 9 in (0, 1):
                        put(px_l, 32, 48, x, y, GLASS_SPEC if (x + y) % 9 == 0 else TEAL_GLASS)
                    else:
                        put(px_l, 32, 48, x, y, GREEN_LIME if y > 24 else TEAL_GLASS)
                else:
                    put(px_l, 32, 48, x, y, _glass_plant_color(x, y, "left"))
    put(px_l, 32, 48, 15, 3, GOLD_PALE)
    put(px_l, 32, 48, 23, 3, GOLD_PALE)
    out.append(("c05_greenhouse_roof_l", im_l, True))

    # --- 3. `c05_greenhouse_roof_r` (2x3 = 32x48) — matching 10px 3/4 top-down hip bevel ---
    im_r, px_r = new_canvas(2, 3)
    for y in range(4, 48):
        if y < 22:
            x_max = min(31, 31 - int(round(10 * (22 - y) / 18.0)))
        else:
            x_max = 31
        for x in range(0, x_max + 1):
            dx_edge = x_max - x
            if y == 4 and x <= 20:
                if x in (1, 8, 16):
                    put(px_r, 32, 48, x, y, GOLD_BRIGHT)
                else:
                    put(px_r, 32, 48, x, y, IRON_MID)
            elif y == 5 and x <= 21:
                put(px_r, 32, 48, x, y, COPPER_MID if x % 3 == 0 else IRON_DARK)
            elif y == 6 and x <= 22:
                put(px_r, 32, 48, x, y, COPPER_LIT)
            elif dx_edge == 0 and y < 44:
                put(px_r, 32, 48, x, y, IRON_DARK)
            elif dx_edge == 1 and y < 44:
                put(px_r, 32, 48, x, y, COPPER_SHAD)
            elif dx_edge == 2 and y < 44:
                put(px_r, 32, 48, x, y, IRON_MID)
            elif y == 43:
                put(px_r, 32, 48, x, y, IRON_DARK)
            elif y == 44:
                put(px_r, 32, 48, x, y, IRON_DARK if x in (30, 31) else COPPER_MID)
            elif y == 45:
                put(px_r, 32, 48, x, y, IRON_DARK if x == 31 else IRON_MID)
            elif y == 46:
                put(px_r, 32, 48, x, y, IRON_DARK)
            elif y == 47:
                put(px_r, 32, 48, x, y, IRON_DARK if x > 29 else (BLUE_SLATE if x % 2 == 0 else IRON_MID))
            elif y in (17, 30):
                put(px_r, 32, 48, x, y, IRON_MID)
            elif y in (18, 31):
                put(px_r, 32, 48, x, y, BLUE_SLATE)
            else:
                hip_x = int(round(19 + (y - 6) * (10.0 / 37.0)))
                if abs(x - hip_x) == 0:
                    put(px_r, 32, 48, x, y, IRON_DARK)
                elif x == hip_x - 1:
                    put(px_r, 32, 48, x, y, COPPER_LIT)
                elif x < hip_x and (x % 8 == 0):
                    put(px_r, 32, 48, x, y, IRON_DARK)
                elif x < hip_x and (x % 8 == 1):
                    put(px_r, 32, 48, x, y, SLATE_TEAL)
                elif x > hip_x:
                    put(px_r, 32, 48, x, y, _glass_plant_color(x + 64, y, "right"))
                else:
                    put(px_r, 32, 48, x, y, _glass_plant_color(x + 48, y, "mid"))
    put(px_r, 32, 48, 8, 3, GOLD_BRIGHT)
    put(px_r, 32, 48, 16, 3, GOLD_BRIGHT)
    out.append(("c05_greenhouse_roof_r", im_r, True))

    return out


def author_greenhouse_wall_2w() -> tuple[str, Image.Image, bool]:
    """`c05_greenhouse_wall_2w` (2x2 = 32x32): 100% opaque iron-mullion glass wall + stone plinth + potted herbs."""
    im, px = new_canvas(2, 2)
    # 1) Upper Eave Shadow & Iron Transom Rail (y=0..2)
    for x in range(32):
        put(px, 32, 32, x, 0, IRON_DARK)
        put(px, 32, 32, x, 1, IRON_SLATE if x % 8 not in (0, 7) else IRON_DARK)
        put(px, 32, 32, x, 2, COPPER_MID if x in (4, 11, 20, 27) else IRON_MID)

    # 2) Twin Arched/Mullioned Botanical Glass Bays (y=3..22): left bay x=1..14, center pier x=15..16, right bay x=17..30
    for y in range(3, 23):
        for x in range(32):
            # Heavy wrought-iron structural piers at outer & center mullions
            if x in (0, 15, 31):
                put(px, 32, 32, x, y, IRON_DARK)
                continue
            if x in (1, 16):
                put(px, 32, 32, x, y, STONE_SHAD if y % 5 != 0 else COPPER_LIT)
                continue
            if x in (14, 30):
                put(px, 32, 32, x, y, IRON_MID)
                continue
            # Delicate inner vertical glazing bar at x=8 and x=23 + horizontal transom at y=9
            if x in (8, 23) or y == 9:
                put(px, 32, 32, x, y, IRON_SLATE)
                continue
            # Arched iron corner spandrels at y=3..5
            local_x = (x - 2) if x < 15 else (x - 17)  # 0..11
            if (y == 3 and local_x in (0, 1, 10, 11)) or (y == 4 and local_x in (0, 11)):
                put(px, 32, 32, x, y, IRON_MID)
                continue

            # Inside the glass panes: sky/teal upper reflection + hanging fern + potted herbs on wooden bench!
            if y < 9:
                # Transom fanlight glass with hanging ivy/fern tendrils
                if (x + y) % 9 == 0:
                    col = GLASS_SPEC
                elif (y <= 6 and local_x in (3, 4, 8)) or (y == 7 and local_x in (4, 8)):
                    col = GREEN_HERB if y < 6 else GREEN_HI
                else:
                    col = TEAL_GLASS if (x + y) % 5 == 0 else (BLUE_SLATE if x > 20 else TEAL_DEEP)
                put(px, 32, 32, x, y, col)
            elif y >= 20:
                # Terracotta plant pots & wooden potting bench behind lower glass
                if y == 22:
                    col = OAK_MID
                elif local_x in (2, 3, 4):
                    col = COPPER_HI if local_x == 2 else COPPER_MID
                elif local_x in (8, 9, 10):
                    col = COPPER_LIT if local_x == 8 else COPPER_SHAD
                else:
                    col = TEAL_DEEP
                put(px, 32, 32, x, y, col)
            else:
                # Lush medicinal herbs, ferns & blossoms growing in the pots (y=10..19)
                in_left_plant = (1 <= local_x <= 5) and (y >= 12 - (1 if local_x in (2, 3) else 0))
                in_right_plant = (7 <= local_x <= 11) and (y >= 13 - (1 if local_x in (8, 9) else 0))
                if in_left_plant:
                    if y in (12, 13) and local_x == 3:
                        col = GOLD_BRIGHT if x < 15 else CRIMSON_POPPY
                    elif y == 14 and local_x == 2:
                        col = GOLD_PALE if x < 15 else ROSE_SOFT
                    elif local_x <= 2:
                        col = GREEN_HI if y < 16 else GREEN_LIME
                    else:
                        col = GREEN_HERB if y < 17 else GREEN_DARK
                elif in_right_plant:
                    if y in (13, 14) and local_x == 9:
                        col = LAVENDER_HI if x < 15 else GOLD_BRIGHT
                    elif local_x <= 8:
                        col = GREEN_LIME if y < 16 else GREEN_LEAF
                    else:
                        col = GREEN_MOSS if y < 18 else GREEN_DARK
                else:
                    # Beveled glass reflection behind plants
                    if (x + y) % 10 in (1, 2):
                        col = GLASS_SPEC if (x + y) % 10 == 1 else TEAL_GLASS
                    else:
                        col = SLATE_TEAL if y < 14 else TEAL_DEEP
                put(px, 32, 32, x, y, col)

    # 3) Carved Limestone Sill (y=23..24) + Dressed Stone Conservatory Plinth (y=25..31)
    for x in range(32):
        put(px, 32, 32, x, 23, ASHLAR_CREAM if x % 16 not in (0, 15) else ASHLAR_MID)
        put(px, 32, 32, x, 24, ASHLAR_MID)
    for y in range(25, 32):
        for x in range(32):
            if y == 31:
                put(px, 32, 32, x, y, IRON_DARK if x % 4 == 0 else IRON_MID)
            elif y == 28 or (y < 28 and x in (0, 10, 21, 31)) or (y > 28 and x in (5, 16, 26)):
                put(px, 32, 32, x, y, ASHLAR_SHAD)
            elif y in (25, 29):
                put(px, 32, 32, x, y, ASHLAR_HI if (x + y) % 5 != 0 else ASHLAR_LIT)
            else:
                put(px, 32, 32, x, y, ASHLAR_LIT if (x * 3 + y) % 4 != 0 else ASHLAR_WARM)

    return ("c05_greenhouse_wall_2w", im, True)


def author_greenhouse_gable_4x2() -> tuple[str, Image.Image, bool]:
    """`c05_greenhouse_gable_4x2` (4x2 = 64x32): Victorian iron-and-glass botanical entrance pediment.

    Outer sky triangles above the pitched iron pediment slopes are transparent so this gable
    overlays cleanly over any glazed roof skirt or clerestory plinth without rectangular clipping!
    """
    im, px = new_canvas(4, 2)
    for y in range(2, 32):
        half_span = int(round(3 + (y - 2) * (28.5 / 26.0)))
        gx0 = max(0, 32 - half_span)
        gx1 = min(63, 31 + half_span)
        for x in range(64):
            if y >= 29:
                if y == 29:
                    put(px, 64, 32, x, y, COPPER_HI if x % 4 != 0 else GOLD_PALE)
                elif y == 30:
                    put(px, 64, 32, x, y, IRON_SLATE)
                else:
                    put(px, 64, 32, x, y, IRON_DARK)
            elif gx0 <= x <= gx1:
                dist_edge = min(x - gx0, gx1 - x)
                if dist_edge == 0 or y == 2:
                    put(px, 64, 32, x, y, IRON_DARK)
                elif dist_edge == 1 or y == 3:
                    put(px, 64, 32, x, y, COPPER_HI if x < 33 else COPPER_MID)
                elif dist_edge == 2:
                    put(px, 64, 32, x, y, IRON_SLATE)
                else:
                    # Radial botanical fanlight rosette centered at (31.5, 19)
                    dx = x - 31.5
                    dy = y - 19.0
                    r = math.hypot(dx, dy)
                    if r <= 3.2:
                        put(px, 64, 32, x, y, GOLD_PALE if dx + dy < 0 else GOLD_BRIGHT)
                    elif 3.2 < r <= 4.6:
                        put(px, 64, 32, x, y, COPPER_MID)
                    elif 8.8 <= r <= 10.2:
                        put(px, 64, 32, x, y, IRON_SLATE)
                    elif abs(dx) < 0.8 or abs(dy) < 0.8 or abs(abs(dx) - abs(dy)) < 0.9:
                        put(px, 64, 32, x, y, IRON_MID)
                    elif r < 9.0:
                        put(px, 64, 32, x, y, TEAL_GLASS if (x + y) % 3 != 0 else STAR_WHITE)
                    else:
                        if (x + y) % 7 == 0:
                            put(px, 64, 32, x, y, GLASS_SPEC)
                        elif y > 23:
                            put(px, 64, 32, x, y, GREEN_HI if (x + y) % 2 == 0 else GREEN_HERB)
                        else:
                            put(px, 64, 32, x, y, TEAL_GLASS if x < 30 else SLATE_TEAL)
    for fx in (31, 32):
        put(px, 64, 32, fx, 0, GOLD_PALE)
        put(px, 64, 32, fx, 1, GOLD_BRIGHT)
    return ("c05_greenhouse_gable_4x2", im, True)


def author_observatory_dome_4x3() -> tuple[str, Image.Image, bool]:
    """`c05_observatory_dome_4x3` (4x3 = 64x48): Copper/patina/slate ribbed dome + open viewing slit + brass telescope."""
    im, px = new_canvas(4, 3)

    # 1) Curved Ashlar & Bronze Rotation Drum Ring at y=38..47 matching 50px cylinder x=[7..56]
    for x in range(7, 57):
        dx_norm = (x - 31.5) / 25.0  # -1..+1
        curve_drop = int(round(3.5 * (1.0 - dx_norm * dx_norm)))  # 0 at edges, +4 at center
        drum_top = 37 + curve_drop // 2
        for y in range(drum_top, 48):
            if x in (7, 56):
                col = IRON_DARK
            elif y == drum_top:
                col = GOLD_PALE if x < 28 else (BRASS_MID if x < 44 else COPPER_SHAD)
            elif y == drum_top + 1:
                col = COPPER_HI if x < 30 else (COPPER_MID if x < 45 else OAK_DEEP)
            elif y == 47:
                col = ASHLAR_SHAD if x > 36 else ASHLAR_MID
            else:
                # Rotating iron gear track & stone drum blocks
                if y == drum_top + 3 and x % 3 == 0:
                    col = IRON_DARK
                elif x < 20:
                    col = ASHLAR_CREAM if (x + y) % 5 != 0 else ASHLAR_HI
                elif x < 38:
                    col = ASHLAR_HI if (x + y) % 6 != 0 else ASHLAR_LIT
                elif x < 49:
                    col = ASHLAR_WARM
                else:
                    col = ASHLAR_SHAD
            put(px, 64, 48, x, y, col)

    # 2) Hemispherical 3/4 Ribbed Copper-Patina & Indigo-Slate Dome (y=5..40, center=(31.5, 38), rx=25.5, ry=32)
    cx, cy = 31.5, 38.5
    rx_r, ry_r = 25.5, 32.5
    for y in range(5, 42):
        dy = (y - cy) / ry_r
        if abs(dy) > 1.0:
            continue
        max_dx = math.sqrt(max(0.0, 1.0 - dy * dy)) * rx_r
        x0 = max(6, int(math.ceil(cx - max_dx)))
        x1 = min(57, int(math.floor(cx + max_dx)))
        for x in range(x0, x1 + 1):
            nx = (x - cx) / max(1.0, max_dx)  # -1 (left) .. +1 (right)
            dist_rim = min(x - x0, x1 - x)

            # Meridian rib angles (-0.75, -0.38, 0.0, +0.38, +0.75)
            is_rib = any(abs(nx - r_pos) < 0.055 for r_pos in (-0.76, -0.38, 0.02, 0.40, 0.76))
            # Open astronomical shutter slit on upper-left quadrant: nx in [-0.52 .. -0.14], y in [10..35]
            in_slit_frame = (-0.56 <= nx <= -0.10) and (9 <= y <= 36)
            in_slit_void = (-0.48 <= nx <= -0.18) and (11 <= y <= 34)

            if dist_rim == 0:
                col = IRON_DARK
            elif in_slit_void:
                # Deep night-sky observatory interior + starlight glint inside open slit
                if (x + y) % 13 == 0 and y < 22:
                    col = BLUE_COBALT
                else:
                    col = BLUE_ABYSS if x % 2 == 0 else BLUE_DEEP
            elif in_slit_frame:
                # Retracted brass/copper shutter rails framing the open slit
                col = GOLD_BRIGHT if nx < -0.32 else COPPER_HI
            elif is_rib:
                col = GOLD_PALE if nx < -0.2 else (COPPER_HI if nx < 0.25 else COPPER_SHAD)
            else:
                # Copper-verdigris & dark-slate riveted dome panels with top-left sun highlight
                light = -nx * 0.65 - dy * 0.45
                seam = (y in (16, 25, 33))
                if seam:
                    col = TEAL_DEEP if light > 0 else BLUE_DEEP
                elif light > 0.48:
                    col = TEAL_GLASS if (x + y) % 3 != 0 else LAVENDER_MID
                elif light > 0.20:
                    col = SLATE_TEAL if (x + y) % 2 == 0 else BLUE_BRIGHT
                elif light > -0.08:
                    col = BLUE_COBALT if (x + y) % 3 == 0 else BLUE_SLATE
                elif light > -0.35:
                    col = BLUE_ROYAL if (x + y) % 2 == 0 else BLUE_DEEP
                else:
                    col = BLUE_DEEP if (x + y) % 3 != 0 else IRON_DARK
            put(px, 64, 48, x, y, col)

    # 3) Crown Brass Finial & Weather-Astrolabe at Apex (x=30..33, y=1..6)
    for fy, cols_row in (
        (1, [(31, GOLD_PALE), (32, GOLD_BRIGHT)]),
        (2, [(30, GOLD_PALE), (31, STAR_WHITE), (32, GOLD_BRIGHT), (33, COPPER_HI)]),
        (3, [(31, GOLD_BRIGHT), (32, COPPER_HI)]),
        (4, [(30, COPPER_HI), (31, GOLD_PALE), (32, GOLD_BRIGHT), (33, COPPER_MID)]),
        (5, [(29, COPPER_MID), (30, GOLD_BRIGHT), (31, BRASS_MID), (32, COPPER_MID), (33, COPPER_SHAD)]),
    ):
        for fx, fc in cols_row:
            put(px, 64, 48, fx, fy, fc)

    # 4) Gleaming Protruding Brass Refractor Telescope Barrel emerging from Slit `(22, 27)` -> `(9, 10)`!
    steps = 26
    for i in range(steps + 1):
        t = i / float(steps)
        bx = 22.0 - t * 12.5
        by = 27.0 - t * 16.0
        half_w = 2.6 if t < 0.78 else 3.2  # Flared dew-shield & objective lens hood at tip!
        for oy in range(-4, 5):
            for ox in range(-4, 5):
                px_i, py_i = int(round(bx + ox)), int(round(by + oy))
                # Perpendicular distance to barrel axis (-12.5, -16.0), unit=( -0.615, -0.788 ), perp=(0.788, -0.615)
                perp = (px_i - bx) * 0.788 + (py_i - by) * (-0.615)
                along = (px_i - 22.0) * (-0.615) + (py_i - 27.0) * (-0.788)
                if 0.0 <= along <= 20.8 and abs(perp) <= half_w:
                    if along >= 19.3:
                        # Curved cyan/white glass objective lens at the front of the telescope!
                        if abs(perp) <= 1.6:
                            col = STAR_WHITE if perp < 0 else TEAL_GLASS
                        else:
                            col = IRON_DARK
                    elif abs(perp) >= half_w - 0.75:
                        col = IRON_DARK if perp > 0 else COPPER_MID
                    elif int(round(along)) in (6, 13):
                        # Brass mounting rings along barrel
                        col = GOLD_PALE if perp < 0 else COPPER_HI
                    elif perp < -0.5:
                        col = GOLD_PALE if perp < -1.2 else GOLD_BRIGHT
                    elif perp < 0.8:
                        col = BRASS_MID
                    else:
                        col = COPPER_MID if perp < 1.6 else OAK_WARM
                    put(px, 64, 48, px_i, py_i, col)

    return ("c05_observatory_dome_4x3", im, False)


def author_sign_potion_1x1() -> tuple[str, Image.Image, bool]:
    """`c05_sign_potion_1x1` (1x1 = 16x16): Wrought-iron bracket + oak/brass shield with round emerald potion flask."""
    im, px = new_canvas(1, 1)
    # Wall mount plate (x=1, y=1..6) + horizontal iron arm (y=2, x=1..13) + gold tip finial
    for y in range(1, 7):
        put(px, 16, 16, 1, y, IRON_DARK)
    for x in range(1, 14):
        put(px, 16, 16, x, 2, IRON_DARK if x % 2 == 0 else IRON_SLATE)
    put(px, 16, 16, 14, 2, GOLD_BRIGHT)
    put(px, 16, 16, 2, 3, IRON_MID)
    put(px, 16, 16, 5, 3, COPPER_LIT)
    put(px, 16, 16, 11, 3, COPPER_LIT)

    # Dark oak & brass-rimmed apothecary sign board (x=3..13, y=4..14) so flask pops on light stone walls!
    for y in range(4, 15):
        x0 = 4 if y in (4, 14) else 3
        x1 = 12 if y in (4, 14) else 13
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y in (4, 14):
                col = OAK_DARK if y == 14 or x == x1 else COPPER_MID
            else:
                col = OAK_DEEP if (x + y) % 3 != 0 else OAK_DARK
            put(px, 16, 16, x, y, col)

    # Cork stopper & glass neck of round alchemy flask centered at x=8
    put(px, 16, 16, 8, 5, COPPER_HI)
    put(px, 16, 16, 7, 6, GLASS_SPEC)
    put(px, 16, 16, 8, 6, STAR_WHITE)
    put(px, 16, 16, 9, 6, SLATE_TEAL)

    # Bulbous round potion flask (y=7..13, x=5..11) filled with glowing emerald-teal elixir
    for y in range(7, 14):
        x0, x1 = (6, 10) if y in (7, 13) else (5, 11)
        for x in range(x0, x1 + 1):
            if y == 7:
                col = STAR_WHITE if x == 7 else GLASS_SPEC
            elif y == 8:
                col = STAR_WHITE if x == 6 else (GREEN_HI if x <= 8 else TEAL_GLASS)
            elif y == 13:
                col = TEAL_DEEP if x > 8 else GREEN_MOSS
            else:
                if x == 6 and y <= 10:
                    col = STAR_WHITE
                elif x == 9 and y == 10:
                    col = GOLD_PALE
                elif x <= 8:
                    col = GREEN_HI if y == 9 else GREEN_LIME
                else:
                    col = TEAL_GLASS if y == 9 else GREEN_HERB
            put(px, 16, 16, x, y, col)

    return ("c05_sign_potion_1x1", im, False)


def author_sign_star_wand_1x1() -> tuple[str, Image.Image, bool]:
    """`c05_sign_star_wand_1x1` (1x1 = 16x16): Hanging indigo medallion sign with golden crescent, star & wand."""
    im, px = new_canvas(1, 1)
    # Iron bracket & curled scroll
    for y in range(1, 6):
        put(px, 16, 16, 1, y, IRON_DARK)
    for x in range(1, 14):
        put(px, 16, 16, x, 2, IRON_DARK if x % 3 == 0 else IRON_SLATE)
    put(px, 16, 16, 14, 2, GOLD_BRIGHT)
    put(px, 16, 16, 2, 3, IRON_MID)
    put(px, 16, 16, 5, 3, COPPER_LIT)
    put(px, 16, 16, 11, 3, COPPER_LIT)

    # Octagonal gold-rimmed cobalt medallion (x=3..13, y=4..14)
    for y in range(4, 15):
        x0 = 4 if y in (4, 14) else 3
        x1 = 12 if y in (4, 14) else 13
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y in (4, 14):
                col = COPPER_HI if (x + y) % 2 == 0 else OAK_DARK
            elif x == x0 + 1 and y == 5:
                col = GOLD_PALE
            else:
                col = BLUE_DEEP if (x + y) % 3 != 0 else BLUE_ROYAL
            put(px, 16, 16, x, y, col)

    # Golden crescent moon on left + diagonal oak/gold star-wand across medallion
    crescent = [(6, 6), (5, 7), (5, 8), (5, 9), (5, 10), (6, 11), (7, 12), (8, 12)]
    for cx, cy in crescent:
        put(px, 16, 16, cx, cy, GOLD_BRIGHT if cy > 7 else GOLD_PALE)
    # Diagonal wand shaft (bottom-left to upper-right) + glowing star tip at (10, 7)
    for wx, wy in ((6, 12), (7, 11), (8, 10), (9, 9)):
        put(px, 16, 16, wx, wy, COPPER_HI)
    put(px, 16, 16, 10, 7, STAR_WHITE)
    for sx, sy in ((10, 6), (10, 8), (9, 7), (11, 7)):
        put(px, 16, 16, sx, sy, GOLD_PALE if sy <= 7 else GOLD_BRIGHT)

    return ("c05_sign_star_wand_1x1", im, False)


def author_addon_herb_planters_2x1() -> tuple[str, Image.Image, bool]:
    """`c05_addon_herb_planters_2x1` (2x1 = 32x16): Wooden raised herb troughs with medicinal blooms (x=[2..29])."""
    im, px = new_canvas(2, 1)
    # Keep x=0..1, x=30..31, and y=0..1 transparent so it sits cleanly inside outer wall margins & stays upper-layer!
    # 1) Raised cedar/oak trough box (x=2..29, y=8..15) divided into twin apothecary beds (x=2..15 & x=16..29)
    for y in range(8, 16):
        for x in range(2, 30):
            if y == 15:
                if x in (3, 4, 13, 14, 17, 18, 27, 28):
                    col = OAK_DARK  # Wooden planter feet
                else:
                    col = IRON_DARK
            elif x in (2, 15, 16, 29):
                # Forged iron corner straps
                col = IRON_SLATE if y in (9, 12) else IRON_DARK
            elif y == 8:
                col = COPPER_HI if x % 3 != 0 else BRASS_MID
            elif y == 14:
                col = OAK_DARK
            elif y == 11:
                col = OAK_DEEP
            else:
                col = OAK_WARM if (x + y) % 4 != 0 else COPPER_MID
            put(px, 32, 16, x, y, col)

    # 2) Lush bushy medicinal herbs & blooms overflowing y=2..8 across x=3..28
    for x in range(3, 29):
        top_y = 3 if x in (5, 6, 10, 11, 19, 20, 24, 25) else (4 if x not in (3, 15, 16, 28) else 5)
        for y in range(top_y, 9):
            if y == top_y:
                col = GREEN_HI if x % 2 == 0 else GREEN_LIME
            elif y >= 7:
                col = GREEN_DARK if (x + y) % 2 == 0 else GREEN_MOSS
            else:
                col = GREEN_LEAF if (x + y) % 2 == 0 else GREEN_HERB
            put(px, 32, 16, x, y, col)

    # Distinct medicinal flower clusters: Lavender (left), Golden Calendula, Blue Sage, Crimson Poppy (right)
    blooms = [
        # Purple lavender spikes (x=5..6)
        (5, 2, LAVENDER_HI), (5, 3, LAVENDER_MID), (5, 4, BLUE_BRIGHT),
        (6, 3, LAVENDER_HI), (6, 4, BLUE_COBALT),
        # Golden calendula / chamomile (x=10..12)
        (10, 4, GOLD_BRIGHT), (11, 3, STAR_WHITE), (11, 4, GOLD_BRIGHT), (12, 4, GOLD_PALE),
        # Healing teal/azure sage (x=19..20)
        (19, 3, TEAL_GLASS), (20, 2, GLASS_SPEC), (20, 3, TEAL_GLASS), (20, 4, BLUE_COBALT),
        # Crimson alchemist poppy / rosehip (x=24..26)
        (24, 4, CRIMSON_POPPY), (25, 3, ROSE_SOFT), (25, 4, CRIMSON_POPPY), (26, 4, CRIMSON_RED),
    ]
    for bx, by, bcol in blooms:
        put(px, 32, 16, bx, by, bcol)

    return ("c05_addon_herb_planters_2x1", im, False)


def author_win_arcane_stained_2w() -> tuple[str, Image.Image, bool]:
    """`c05_win_arcane_stained_2w` (2x2 = 32x32): Arched mystical cobalt/amber starlight window (transparent edges!)."""
    im, px = new_canvas(2, 2)
    # Pointed/rounded Gothic stone arch occupying x=4..27, y=2..29 (transparent outer margins x=0..3 & x=28..31!)
    cx = 15.5
    for y in range(2, 27):
        if y < 12:
            # Pointed Gothic arch curve from y=2 (half=3) to y=12 (half=11.5)
            t = (y - 2) / 10.0
            half = 2.5 + 9.0 * math.sin(t * math.pi * 0.5)
        else:
            half = 11.5
        x0 = int(round(cx - half))
        x1 = int(round(cx + half))
        for x in range(x0, x1 + 1):
            dist = min(x - x0, x1 - x)
            if dist == 0 or y == 2:
                # Carved limestone arch surround (sunlit left, shaded right)
                col = ASHLAR_CREAM if x < 15 else (ASHLAR_WARM if x < 22 else ASHLAR_SHAD)
            elif dist == 1 or y == 3:
                col = ASHLAR_HI if x < 16 else (ASHLAR_MID if x < 23 else IRON_SLATE)
            elif dist == 2:
                col = IRON_DARK
            else:
                # Mystical cobalt/indigo leaded stained glass + golden 8-point celestial star at (15.5, 12.5)
                dx = x - 15.5
                dy = y - 12.5
                r = math.hypot(dx, dy)
                if r <= 1.6:
                    col = STAR_WHITE
                elif r <= 3.4 and (abs(dx) < 1.2 or abs(dy) < 1.2):
                    col = GOLD_PALE
                elif r <= 4.8 and (abs(dx) < 1.1 or abs(dy) < 1.1 or abs(abs(dx) - abs(dy)) < 1.0):
                    col = GOLD_BRIGHT
                elif 5.2 <= r <= 6.2:
                    # Golden astrolabe ring around the star
                    col = COPPER_HI if dx + dy < 0 else GOLD_BRIGHT
                elif x in (15, 16) or y in (12, 20):
                    # Dark leaded tracery mullions with gold boss intersections
                    col = GOLD_BRIGHT if (x in (15, 16) and y == 20) else IRON_DARK
                elif (x + y) % 6 == 0:
                    # Diamond lead cames & teal starlight glints
                    col = TEAL_GLASS if y < 18 else BLUE_BRIGHT
                elif dx + dy < -4:
                    col = LAVENDER_MID if (x + y) % 5 == 0 else BLUE_BRIGHT
                elif dx < 2:
                    col = BLUE_COBALT if (x * 3 + y) % 3 != 0 else BLUE_ROYAL
                else:
                    col = BLUE_ROYAL if (x + y) % 2 == 0 else BLUE_DEEP
            put(px, 32, 32, x, y, col)
        # 1px right-side wall drop shadow outside stone jamb
        if y >= 6 and x1 + 1 < 31:
            put(px, 32, 32, x1 + 1, y, ASHLAR_SHAD)

    # Carved corbelled stone sill at y=27..29 (x=3..28, leaving outer corners transparent!)
    for x in range(3, 29):
        put(px, 32, 32, x, 27, ASHLAR_CREAM if x < 20 else ASHLAR_LIT)
        put(px, 32, 32, x, 28, GOLD_BRIGHT if x in (15, 16) else ASHLAR_MID)
    for x in range(5, 28):
        if x in (6, 7, 15, 16, 24, 25):
            put(px, 32, 32, x, 29, IRON_SLATE)
        else:
            put(px, 32, 32, x, 29, ASHLAR_SHAD)

    return ("c05_win_arcane_stained_2w", im, False)


def author_all_c05_parts() -> list[Path]:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    specs: list[tuple[str, Image.Image, bool]] = []
    specs.extend(author_greenhouse_roof_parts())
    specs.append(author_greenhouse_wall_2w())
    specs.append(author_greenhouse_gable_4x2())
    specs.append(author_observatory_dome_4x3())
    specs.append(author_sign_potion_1x1())
    specs.append(author_sign_star_wand_1x1())
    specs.append(author_addon_herb_planters_2x1())
    specs.append(author_win_arcane_stained_2w())

    saved: list[Path] = []
    for pid, im, check_dark in specs:
        out_p = save_verified_part(im, PARTS_DIR / f"{pid}.png", check_dark0=check_dark)
        saved.append(out_p)
    return saved


# ===========================================================================
# PART B — Assemble 10 Distinct Arcane, Herbal & Scholarly Building Types
# ===========================================================================


def build_10_arcane_herbal_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # -----------------------------------------------------------------------
    # 1. `c05_narrow_apothecary_3f` — 3층 좁은 약초상점 (5w x 11h, medium)
    # -----------------------------------------------------------------------
    b1_stamps: list[dict[str, Any]] = [
        {"part": "nr_chimney_twinpot_2x2", "x": 3, "y": 0},
        {"part": "nr_gable_cap_slate_5w", "x": 0, "y": 0},
        {"part": "nr_gable_slope_slate_5w", "x": 0, "y": 2},
        {"part": "nr_gable_front_slate_5w", "x": 0, "y": 3},
        {
            "macro": "wall_span",
            "x": 0,
            "y": 6,
            "w": 5,
            "left": "nr_wall_timber2f_l",
            "mids": ["nr_wall_timber2f_mA", "nr_wall_timber2f_mB"],
            "right": "nr_wall_timber2f_r",
        },
        {"part": "tc_win_flowerbox_lit_2w", "x": 1, "y": 6},
        {"part": "tc_win_casement_lit_1w", "x": 3, "y": 6},
        {
            "macro": "band_span",
            "x": 0,
            "y": 8,
            "w": 5,
            "left": "nr_band_oak_l",
            "mids": ["nr_band_oak_m"],
            "right": "nr_band_oak_r",
        },
        {"part": "nr_hood_slate_2w", "x": 1, "y": 8},
        {
            "macro": "wall_span",
            "x": 0,
            "y": 9,
            "w": 5,
            "left": "nr_wall_stone1f_l",
            "mids": ["nr_wall_stone1f_mA", "nr_wall_stone1f_mB"],
            "right": "nr_wall_stone1f_r",
        },
        {"part": "cavity_single_1x2", "x": 1, "y": 9},
        {"part": "c05_sign_potion_1x1", "x": 2, "y": 9},
        {"part": "nr_win_narrow_shop_1w", "x": 3, "y": 9},
        {"part": "c05_addon_herb_planters_2x1", "x": 2, "y": 10},
    ]
    buildings.append(
        {
            "id": "c05_narrow_apothecary_3f",
            "name": "3층 좁은 약초상점",
            "enName": "3F Narrow Apothecary Shop",
            "description": "가파른 청석 세로 박공과 반목조 3층 다락창 아래 포션 플라스크 간판과 약초 화분이 놓인 도심 골목형 약초·물약 상점.",
            "cat": "town",
            "interior": ["apothecary", "shop"],
            "tags": [
                "약초상",
                "포션상점",
                "물약점",
                "연금술사",
                "약방",
                "3층상가",
                "apothecary",
                "herb_shop",
                "potion_shop",
                "alchemy",
                "narrow_rowhouse",
            ],
            "width": 5,
            "height": 11,
            "stamps": b1_stamps,
            "doorEvents": [
                {
                    "x": 1,
                    "y": 9,
                    "w": 1,
                    "h": 2,
                    "cavityPart": "cavity_single_1x2",
                    "doorClosed": "door_oak_single_f0",
                    "doorStrip": "door_oak_single_strip",
                }
            ],
        }
    )

    # -----------------------------------------------------------------------
    # 2. `c05_mossy_herbalist_hut` — 이끼 담쟁이 약초 오두막 (6w x 6h, small)
    # -----------------------------------------------------------------------
    b2_stamps: list[dict[str, Any]] = [
        {"part": "mc_chimney_1x2", "x": 1, "y": 0},
        {
            "macro": "ridge_span",
            "x": 0,
            "y": 0,
            "w": 6,
            "left": "mc_roof_l",
            "mids": ["mc_roof_mA", "mc_roof_mB"],
            "right": "mc_roof_r",
        },
        {"part": "tc2_roof_fern_2w", "x": 3, "y": 1},
        {
            "macro": "band_span",
            "x": 0,
            "y": 3,
            "w": 6,
            "left": "mc_band_l",
            "mids": ["mc_band_m"],
            "right": "mc_band_r",
        },
        {
            "macro": "wall_span",
            "x": 0,
            "y": 4,
            "w": 6,
            "left": "mc_wall_field1f_l",
            "mids": ["mc_wall_field1f_mA", "mc_wall_field1f_mB"],
            "right": "mc_wall_field1f_r",
        },
        {"part": "mc_addon_ivy_wall_1x2", "x": 0, "y": 4},
        {"part": "cavity_single_1x2", "x": 1, "y": 4},
        {"part": "mc_win_ivy_lit_2w", "x": 2, "y": 4},
        {"part": "c05_sign_potion_1x1", "x": 4, "y": 4},
        {"part": "mc_addon_ivy_wall_1x2", "x": 5, "y": 4},
        {"part": "c05_addon_herb_planters_2x1", "x": 4, "y": 5},
    ]
    buildings.append(
        {
            "id": "c05_mossy_herbalist_hut",
            "name": "이끼 담쟁이 약초 오두막",
            "enName": "Mossy Ivy Herbalist Hut",
            "description": "이끼 낀 돌담과 지붕 양치식물, 덩굴 창문 옆으로 약초 재배 상자와 약병 간판이 어우러진 아늑한 약초꾼의 오두막.",
            "cat": "town",
            "interior": ["apothecary"],
            "tags": [
                "약초오두막",
                "약초꾼",
                "약초상",
                "치유사",
                "오두막",
                "담쟁이",
                "herbalist",
                "apothecary",
                "cottage",
                "hut",
                "healer",
                "herbs",
            ],
            "width": 6,
            "height": 6,
            "stamps": b2_stamps,
            "doorEvents": [
                {
                    "x": 1,
                    "y": 4,
                    "w": 1,
                    "h": 2,
                    "cavityPart": "cavity_single_1x2",
                    "doorClosed": "door_oak_single_f0",
                    "doorStrip": "door_oak_single_strip",
                }
            ],
        }
    )

    # -----------------------------------------------------------------------
    # 3. `c05_glass_conservatory` — 유리 온실 식물원·약초원 (10w x 8h, large — true 3/4 rectangular pavilion + stepped-forward vestibule!)
    # -----------------------------------------------------------------------
    b3_stamps: list[dict[str, Any]] = [
        # Main 3/4 Hipped Glass Conservatory Hall (`x=0..9, y=1..6`, recessed baseline y=6)
        {
            "macro": "ridge_span",
            "x": 0,
            "y": 1,
            "w": 10,
            "left": "c05_greenhouse_roof_l",
            "mids": ["c05_greenhouse_roof_m"],
            "right": "c05_greenhouse_roof_r",
        },
        # Raised stone-and-glass ridge crown lantern (`x=3..6, y=0`) for crisp 3/4 silhouette without pyramid stacking!
        {"part": "rs_addon_arcane_spirelet", "x": 4, "y": 0},
        # Glazed Botanical 1F Walls framed by solid limestone plinths (`x=0..9, y=4..6`)
        {"part": "c05_greenhouse_wall_2w", "x": 0, "y": 4},
        {"part": "c05_greenhouse_wall_2w", "x": 2, "y": 4},
        {"part": "c05_greenhouse_wall_2w", "x": 4, "y": 4},
        {"part": "c05_greenhouse_wall_2w", "x": 6, "y": 4},
        {"part": "c05_greenhouse_wall_2w", "x": 8, "y": 4},
        # Ground-level ashlar stone base band under recessed wings (`y=6` via plinths + herb planters)
        {"part": "c05_addon_herb_planters_2x1", "x": 0, "y": 6},
        {"part": "c05_addon_herb_planters_2x1", "x": 8, "y": 6},
        # Crisp vertical AO shadow seams where the forward entrance pavilion projects +1 tile south!
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 5},
        # Forward-Projecting (+1 tile south to baseline y=7!) 4w Botanical Entrance Pavilion (`x=3..6, y=4..7`)
        {"part": "c05_greenhouse_gable_4x2", "x": 3, "y": 4},
        {"part": "c05_greenhouse_wall_2w", "x": 3, "y": 6},
        {"part": "c05_greenhouse_wall_2w", "x": 5, "y": 6},
        {"part": "c05_sign_potion_1x1", "x": 3, "y": 6},
        {"part": "cavity_double_2x2", "x": 4, "y": 6},
        {"part": "addon_lantern_lit", "x": 6, "y": 6},
    ]
    buildings.append(
        {
            "id": "c05_glass_conservatory",
            "name": "유리 온실 식물원·약초원",
            "enName": "Botanical Glass Conservatory",
            "description": "3/4 탑뷰 연철 모임 유리 지붕과 석조 기단 유리벽, 앞으로 1칸 돌출된 전면 현관 포티코 너머로 약초와 양치식물이 자라는 왕립 식물원 온실.",
            "cat": "town",
            "interior": ["apothecary", "study"],
            "tags": [
                "온실",
                "식물원",
                "약초원",
                "유리온실",
                "연금술",
                "약초상",
                "학술",
                "greenhouse",
                "conservatory",
                "botanical",
                "herbarium",
                "apothecary",
                "alchemy",
            ],
            "width": 10,
            "height": 8,
            "stamps": b3_stamps,
            "doorEvents": [
                {
                    "x": 4,
                    "y": 6,
                    "w": 2,
                    "h": 2,
                    "cavityPart": "cavity_double_2x2",
                    "doorClosed": "door_tavern_double_f0",
                    "doorStrip": "door_tavern_double_strip",
                }
            ],
        }
    )

    # -----------------------------------------------------------------------
    # 4. `c05_astronomer_observatory` — 원통 천문 관측소 저택 (11w x 10h, large — tower stepped +1 tile FORWARD of manor!)
    # -----------------------------------------------------------------------
    b4_stamps: list[dict[str, Any]] = [
        # Left 2-Storey Ashlar Scholar Manor Wing RECESSED 1 tile north (`x=0..7, y=1..8`, baseline y=8!)
        {"part": "rs_addon_arcane_spirelet", "x": 2, "y": 0},
        {
            "macro": "ridge_span",
            "x": 0,
            "y": 1,
            "w": 8,
            "left": "sl_roof_hip_l",
            "mids": ["sl_roof_hip_mA", "sl_roof_hip_mB"],
            "right": "sl_roof_hip_r",
        },
        {
            "macro": "wall_span",
            "x": 0,
            "y": 4,
            "w": 8,
            "left": "sl_wall_ashlar_l",
            "mids": ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"],
            "right": "sl_wall_ashlar_mA",
        },
        {"part": "c05_win_arcane_stained_2w", "x": 1, "y": 4},
        {"part": "sl_win_ashlar_lit_2w", "x": 4, "y": 4},
        {
            "macro": "band_span",
            "x": 0,
            "y": 6,
            "w": 8,
            "left": "sl_band_cornice_l",
            "mids": ["sl_band_cornice_m"],
            "right": "sl_band_cornice_m",
        },
        {
            "macro": "wall_span",
            "x": 0,
            "y": 7,
            "w": 8,
            "left": "sl_wall_plinth_l",
            "mids": ["sl_wall_plinth_m"],
            "right": "sl_wall_plinth_m",
        },
        {"part": "sl_win_ashlar_lit_2w", "x": 1, "y": 7},
        {"part": "c05_sign_star_wand_1x1", "x": 3, "y": 7},
        {"part": "cavity_arch_2x2", "x": 4, "y": 7},
        {"part": "addon_lantern_lit", "x": 6, "y": 7},
        # Vertical AO cast shadow seam hugging the exact left edge of the forward cylindrical tower!
        {"part": "rs_shadow_spire_seam_5h", "x": 7, "y": 4},
        # Right 4-Storey Stone Cylinder Observatory Tower PROJECTING +1 tile FORWARD (`x=7..10, y=0..9`, baseline y=9!)
        {"part": "rs_base_arcane_buttress_4w", "x": 7, "y": 8},
        {"part": "sl_wall_cylinder_lancet_4w", "x": 7, "y": 6},
        {"part": "rs_tower_arcane_shaft_4w", "x": 7, "y": 4},
        {"part": "rs_tower_arcane_gallery_4w", "x": 7, "y": 3},
        {"part": "c05_observatory_dome_4x3", "x": 7, "y": 0},
    ]
    buildings.append(
        {
            "id": "c05_astronomer_observatory",
            "name": "원통 천문 관측소 저택",
            "enName": "Astronomer's Observatory Manor",
            "description": "후퇴한 석조 학자 연구동 우측 전방으로 1칸 돌출된 원통 관측탑과 동판 슬릿 망원경 돔이 입체적 공간감을 이루는 왕립 천문 관측소.",
            "cat": "town",
            "interior": ["study"],
            "tags": [
                "천문대",
                "천문관측소",
                "점성술사",
                "학자",
                "마법사",
                "연구실",
                "observatory",
                "astronomer",
                "telescope",
                "astrology",
                "scholar",
                "mage",
            ],
            "width": 11,
            "height": 10,
            "stamps": b4_stamps,
            "doorEvents": [
                {
                    "x": 4,
                    "y": 7,
                    "w": 2,
                    "h": 2,
                    "cavityPart": "cavity_arch_2x2",
                    "doorClosed": "door_arch_iron_f0",
                    "doorStrip": "door_arch_iron_strip",
                }
            ],
        }
    )

    # -----------------------------------------------------------------------
    # 5. `c05_mage_spire_tower` — 마법사 첨탑 연구실 (7w x 10h, medium — round turret stepped +1 tile FORWARD of entry wing!)
    # -----------------------------------------------------------------------
    b5_stamps: list[dict[str, Any]] = [
        # Right Arcane Sanctum Entry Wing RECESSED 1 tile north (`x=3..6, y=1..8`, baseline y=8!)
        {"part": "sl_gable_valley_4w", "x": 3, "y": 1},
        {"part": "rs_gable_arcane_orrery_4w", "x": 3, "y": 3},
        {
            "macro": "wall_span",
            "x": 3,
            "y": 5,
            "w": 4,
            "left": "sl_wall_ashlar_mA",
            "mids": ["sl_wall_ashlar_mB"],
            "right": "sl_wall_ashlar_r",
        },
        {"part": "c05_win_arcane_stained_2w", "x": 4, "y": 5},
        {
            "macro": "wall_span",
            "x": 3,
            "y": 7,
            "w": 4,
            "left": "sl_wall_plinth_m",
            "mids": ["sl_wall_plinth_m"],
            "right": "sl_wall_plinth_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 3, "y": 7},
        {"part": "cavity_arch_2x2", "x": 4, "y": 7},
        {"part": "c05_sign_star_wand_1x1", "x": 6, "y": 7},
        # Left Slender Conical Arcane Wizard Tower PROJECTING +1 tile FORWARD (`x=0..3, y=0..9`, baseline y=9!)
        {"part": "sl_tower_base_cylinder_slit_4x3", "x": 0, "y": 7},
        {"part": "rs_tower_arcane_shaft_4w", "x": 0, "y": 5},
        {"part": "rs_tower_arcane_gallery_4w", "x": 0, "y": 4},
        {"part": "sl_tower_conical_spire", "x": 0, "y": 0},
    ]
    buildings.append(
        {
            "id": "c05_mage_spire_tower",
            "name": "마법사 첨탑 연구실",
            "enName": "Arcane Mage Spire Tower",
            "description": "본채보다 전방으로 1칸 돌출된 청석 원뿔 고깔 마법사 원통탑과 성좌 스테인드글라스·별지팡이 문장이 빛나는 마도 연구실.",
            "cat": "town",
            "interior": ["study"],
            "tags": [
                "마법사탑",
                "마탑",
                "첨탑",
                "마법사",
                "마도학자",
                "연구실",
                "mage_tower",
                "wizard_spire",
                "arcane",
                "sorcerer",
                "study",
            ],
            "width": 7,
            "height": 10,
            "stamps": b5_stamps,
            "doorEvents": [
                {
                    "x": 4,
                    "y": 7,
                    "w": 2,
                    "h": 2,
                    "cavityPart": "cavity_arch_2x2",
                    "doorClosed": "door_arch_iron_f0",
                    "doorStrip": "door_arch_iron_strip",
                }
            ],
        }
    )

    # -----------------------------------------------------------------------
    # 6. `c05_alchemist_flue_lab` — 연금술사 굴뚝 실험실 (7w x 9h, medium)
    # -----------------------------------------------------------------------
    b6_stamps: list[dict[str, Any]] = [
        {"part": "cg_chimney_alchemist_flue", "x": 0, "y": 0},
        {"part": "cg_chimney_alchemist_flue", "x": 5, "y": 0},
        {
            "macro": "ridge_span",
            "x": 0,
            "y": 1,
            "w": 7,
            "left": "tc_roof_hip_l",
            "mids": ["tc_roof_hip_mA", "tc_roof_hip_mB", "tc_roof_hip_mA"],
            "right": "tc_roof_hip_r",
        },
        # Left 2-Storey Leaded-Window Half-Timber Wing (`x=0..3`)
        {
            "macro": "wall_span",
            "x": 0,
            "y": 4,
            "w": 4,
            "left": "tc_wall_timber2f_l",
            "mids": ["tc_wall_timber2f_mA"],
            "right": "tc_wall_timber2f_mB",
        },
        {"part": "tc_win_leaded_tavern_2w", "x": 1, "y": 4},
        {
            "macro": "band_span",
            "x": 0,
            "y": 6,
            "w": 4,
            "left": "tc_band_oak_l",
            "mids": ["tc_band_oak_m"],
            "right": "tc_band_oak_m",
        },
        {
            "macro": "wall_span",
            "x": 0,
            "y": 7,
            "w": 7,
            "left": "tc_wall_stone1f_l",
            "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"],
            "right": "tc_wall_stone1f_r",
        },
        {"part": "cavity_arch_2x2", "x": 1, "y": 7},
        # Right Forward-Stepping Steep Alchemist Alembic Gable (`x=3..6, y=2..8`)
        {
            "macro": "gable_wing",
            "x": 3,
            "y": 2,
            "valley": "tc_gable_valley_4w",
            "slope": "tc_gable_slope_4w",
            "slopeRows": 1,
            "front": "cg_gable_alchemist_4w",
        },
        {"part": "c05_sign_potion_1x1", "x": 3, "y": 7},
        {"part": "tc_win_leaded_tavern_2w", "x": 4, "y": 7},
        {"part": "c05_addon_herb_planters_2x1", "x": 4, "y": 8},
    ]
    buildings.append(
        {
            "id": "c05_alchemist_flue_lab",
            "name": "연금술사 굴뚝 실험실",
            "enName": "Alchemist's Twin-Flue Lab",
            "description": "한 쌍의 동테 증류 화로 굴뚝과 황금 플라스크 원형창 박공, 마름모 납유리창이 돋보이는 괴짜 연금술사의 실험 공방.",
            "cat": "town",
            "interior": ["apothecary", "study"],
            "tags": [
                "연금술사",
                "연금실험실",
                "연금공방",
                "포션",
                "증류소",
                "약초상",
                "alchemist",
                "alchemy_lab",
                "potion",
                "laboratory",
                "apothecary",
            ],
            "width": 7,
            "height": 9,
            "stamps": b6_stamps,
            "doorEvents": [
                {
                    "x": 1,
                    "y": 7,
                    "w": 2,
                    "h": 2,
                    "cavityPart": "cavity_arch_2x2",
                    "doorClosed": "door_arch_iron_f0",
                    "doorStrip": "door_arch_iron_strip",
                }
            ],
        }
    )

    # -----------------------------------------------------------------------
    # 7. `c05_marble_city_library` — 시립 백대리석 도서관 (12w x 10h, large — coherent neoclassical flat-parapet + skylights + stepped royal dome + +1-tile projecting columned portico!)
    # -----------------------------------------------------------------------
    b7_marble_slabs = ["c19_slab_marble_coffer_1x1", "c20_slab_marble_a"]
    b7_stamps: list[dict[str, Any]] = [
        # Solid dressed-stone backing across `x=0..11, y=4..8` so 2px `rm_*` corner quoin notches stay 100% airtight!
        {
            "macro": "wall_span",
            "x": 0,
            "y": 4,
            "w": 12,
            "left": "ge_wall_stone_l",
            "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"],
            "right": "ge_wall_stone_r",
        },
        {
            "macro": "band_span",
            "x": 0,
            "y": 6,
            "w": 12,
            "left": "ge_band_stone_l",
            "mids": ["ge_band_stone_m"],
            "right": "ge_band_stone_r",
        },
        {
            "macro": "wall_span",
            "x": 0,
            "y": 7,
            "w": 12,
            "left": "ge_wall_plinth_l",
            "mids": ["ge_wall_plinth_m"],
            "right": "ge_wall_plinth_r",
        },
        # Coffered White-Marble Flat-Parapet Roof Deck (`x=0..11, y=1..3`) + Twin Reading-Room Skylights + Balustrades
        {"part": "rd_parapet_north_nw_1x1", "x": 0, "y": 1},
        *[{"part": "rd_parapet_north_m_1x1", "x": cx, "y": 1} for cx in range(1, 11)],
        {"part": "rd_parapet_north_ne_1x1", "x": 11, "y": 1},
        *[
            {"part": b7_marble_slabs[(cx * 3 + cy) % 2], "x": cx, "y": cy}
            for cy in (2, 3)
            for cx in range(12)
        ],
        {"part": "rd_parapet_west_1x1", "x": 0, "y": 2},
        {"part": "rd_parapet_east_1x1", "x": 11, "y": 2},
        {"part": "rd_parapet_south_sw_1x1", "x": 0, "y": 3},
        *[{"part": "rd_parapet_south_m_1x1", "x": cx, "y": 3} for cx in range(1, 11)],
        {"part": "rd_parapet_south_se_1x1", "x": 11, "y": 3},
        {"part": "c11_roof_skylight_2x1", "x": 1, "y": 2},
        {"part": "c11_roof_skylight_2x1", "x": 9, "y": 2},
        {"part": "c08_addon_marble_balustrade_2x1", "x": 1, "y": 3},
        {"part": "c08_addon_marble_balustrade_2x1", "x": 9, "y": 3},
        # Unclipped Stepped Royal Rotunda Dome (`x=4..7, y=0..2`) resting cleanly on the flat marble roof deck!
        {"part": "sl_crown_royal_dome", "x": 4, "y": 0},
        # 2F Neoclassical Ivory-Marble Facade (`x=0..11, y=4..5`) with Complete Corner & Central-Bay Fluted Pilasters
        {"part": "rm_wall_marble2f_l", "x": 0, "y": 4},
        {"part": "rm_wall_marble2f_mA", "x": 1, "y": 4},
        {"part": "rm_wall_marble2f_mA", "x": 2, "y": 4},
        {"part": "rm_wall_marble2f_mB", "x": 3, "y": 4},
        {"part": "rm_wall_marble2f_mA", "x": 4, "y": 4},
        {"part": "rm_wall_marble2f_mA", "x": 5, "y": 4},
        {"part": "rm_wall_marble2f_mA", "x": 6, "y": 4},
        {"part": "rm_wall_marble2f_mA", "x": 7, "y": 4},
        {"part": "rm_wall_marble2f_mB", "x": 8, "y": 4},
        {"part": "rm_wall_marble2f_mA", "x": 9, "y": 4},
        {"part": "rm_wall_marble2f_mA", "x": 10, "y": 4},
        {"part": "rm_wall_marble2f_r", "x": 11, "y": 4},
        {"part": "rm_win_pediment_day_2w", "x": 1, "y": 4},
        {"part": "c20_banner_royal_1x2", "x": 4, "y": 4},
        {"part": "rm_win_rose_oculus_2w", "x": 5, "y": 4},
        {"part": "c20_banner_royal_1x2", "x": 7, "y": 4},
        {"part": "rm_win_pediment_day_2w", "x": 9, "y": 4},
        # Continuous Gold-Dentil Marble Entablature (`x=0..11, y=6`) & Recessed 1F Rusticated Wings (`y=7..8`, baseline `y=8`)
        {
            "macro": "band_span",
            "x": 0,
            "y": 6,
            "w": 12,
            "left": "rm_band_l",
            "mids": ["rm_band_m"],
            "right": "rm_band_r",
        },
        {
            "macro": "wall_span",
            "x": 0,
            "y": 7,
            "w": 12,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "rm_win_juliette_lit_2w", "x": 1, "y": 7},
        {"part": "rm_win_juliette_lit_2w", "x": 9, "y": 7},
        # Vertical AO contact shadows & twin classical marble scholar statues flanking the +1-tile forward portico!
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 6},
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 7},
        {"part": "c17_addon_marble_statue_1x2", "x": 3, "y": 7},
        {"part": "c17_addon_marble_statue_1x2", "x": 8, "y": 7},
        # Forward-Projecting (+1 Tile South, baseline `y=9`!) 4w Classical Columned Portico & Sculpted Pediment Crest (`x=4..7, y=6..9`)
        {"part": "ge_portico_canopy_l", "x": 4, "y": 6},
        {"part": "ge_portico_canopy_m", "x": 5, "y": 6},
        {"part": "ge_portico_canopy_m", "x": 6, "y": 6},
        {"part": "ge_portico_canopy_r", "x": 7, "y": 6},
        {"part": "c08_crest_pediment_2x1", "x": 5, "y": 6},
        {"part": "ge_portico_recess_1x2", "x": 4, "y": 8},
        {"part": "ge_portico_recess_1x2", "x": 5, "y": 8},
        {"part": "ge_portico_recess_1x2", "x": 6, "y": 8},
        {"part": "ge_portico_recess_1x2", "x": 7, "y": 8},
        {"part": "ge_portico_col_1x2", "x": 4, "y": 8},
        {"part": "cavity_arch_2x2", "x": 5, "y": 8},
        {"part": "ge_portico_col_1x2", "x": 7, "y": 8},
    ]
    buildings.append(
        {
            "id": "c05_marble_city_library",
            "name": "시립 백대리석 도서관",
            "enName": "Municipal White-Marble Library",
            "description": "청석 로툰다 돔과 좌우 백대리석 열람동 앞으로 고전 페디먼트 지붕과 열주 현관이 1칸 돌출되어 깊은 공간감을 이루는 시립 중앙 도서관.",
            "cat": "town",
            "interior": ["study", "great_hall"],
            "tags": [
                "도서관",
                "시립도서관",
                "백대리석",
                "서고",
                "열람실",
                "학술",
                "library",
                "archive",
                "rotunda",
                "marble",
                "scholar",
            ],
            "width": 12,
            "height": 10,
            "stamps": b7_stamps,
            "doorEvents": [
                {
                    "x": 5,
                    "y": 8,
                    "w": 2,
                    "h": 2,
                    "cavityPart": "cavity_arch_2x2",
                    "doorClosed": "door_arch_iron_f0",
                    "doorStrip": "door_arch_iron_strip",
                }
            ],
        }
    )

    # -----------------------------------------------------------------------
    # 8. `c05_gothic_scriptorium` — 고딕 서기관 기록보관소 (10w x 10h, large — unified royal-slate roofs + aligned window grid + stepped front vestibule!)
    # -----------------------------------------------------------------------
    b8_stamps: list[dict[str, Any]] = [
        # Main 10w Unified Slate-Roof Gothic Archive Hall (`x=0..9, y=1..8`, baseline y=8!)
        {
            "macro": "ridge_span",
            "x": 0,
            "y": 1,
            "w": 10,
            "left": "sl_roof_hip_l",
            "mids": ["sl_roof_hip_mA", "sl_roof_hip_mB"],
            "right": "sl_roof_hip_r",
        },
        # Matching Royal-Slate Central Gothic Gable (ZERO orange/blue roof color clash!)
        {"part": "sl_gable_valley_4w", "x": 3, "y": 0},
        {"part": "sl_gable_slope_4w", "x": 3, "y": 2},
        {"part": "sl_gable_front_4w", "x": 3, "y": 3},
        # 2F Ashlar Wall (`y=4..5`) with disciplined horizontal alignment for all 3 windows!
        {
            "macro": "wall_span",
            "x": 0,
            "y": 4,
            "w": 10,
            "left": "sl_wall_ashlar_l",
            "mids": ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"],
            "right": "sl_wall_ashlar_r",
        },
        {"part": "sl_win_lancet_pair_2w", "x": 1, "y": 4},
        {"part": "c05_win_arcane_stained_2w", "x": 4, "y": 4},
        {"part": "sl_win_lancet_pair_2w", "x": 7, "y": 4},
        # Floor Cornice Band (`y=6`)
        {
            "macro": "band_span",
            "x": 0,
            "y": 6,
            "w": 10,
            "left": "sl_band_cornice_l",
            "mids": ["sl_band_cornice_m"],
            "right": "sl_band_cornice_r",
        },
        # 1F Plinth Wall (`y=7..8`) with 1F lancet windows aligned directly beneath 2F windows (`x=1` & `x=7`)!
        {
            "macro": "wall_span",
            "x": 0,
            "y": 7,
            "w": 10,
            "left": "sl_wall_plinth_l",
            "mids": ["sl_wall_plinth_m"],
            "right": "sl_wall_plinth_r",
        },
        {"part": "rs_win_stained_lancet", "x": 1, "y": 7},
        {"part": "rs_win_stained_lancet", "x": 7, "y": 7},
        # Flanking Gothic Pinnacle Buttresses grounded cleanly at y=8
        {"part": "rs_buttress_sun_pinnacle_5h", "x": 0, "y": 4},
        {"part": "rs_buttress_sun_pinnacle_5h", "x": 9, "y": 4},
        # AO shadow seam where the forward slate entrance vestibule projects +1 tile south!
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 7},
        # Forward-Projecting (+1 tile south to baseline y=9!) 4w Slate-Roofed Gothic Entrance Vestibule (`x=3..6, y=6..9`)
        {"part": "sl_gable_front_4w", "x": 3, "y": 6},
        {
            "macro": "wall_span",
            "x": 3,
            "y": 8,
            "w": 4,
            "left": "sl_wall_plinth_l",
            "mids": ["sl_wall_plinth_m"],
            "right": "sl_wall_plinth_r",
        },
        {"part": "addon_lantern_lit", "x": 3, "y": 8},
        {"part": "cavity_arch_2x2", "x": 4, "y": 8},
        {"part": "c05_sign_star_wand_1x1", "x": 6, "y": 8},
    ]
    buildings.append(
        {
            "id": "c05_gothic_scriptorium",
            "name": "고딕 서기관 기록보관소",
            "enName": "Gothic Scriptorium & Archive",
            "description": "통일된 청석 슬레이트 지붕과 정돈된 1·2층 고딕 랜싯 창문 열, 전방으로 1칸 돌출된 청석 박공 현관과 부벽이 품격을 더하는 서기관 기록보관소.",
            "cat": "town",
            "interior": ["study"],
            "tags": [
                "기록보관소",
                "필사실",
                "고문서관",
                "서기관",
                "도서관",
                "마도서관",
                "scriptorium",
                "archive",
                "gothic",
                "manuscript",
                "scholar",
                "library",
            ],
            "width": 10,
            "height": 10,
            "stamps": b8_stamps,
            "doorEvents": [
                {
                    "x": 4,
                    "y": 8,
                    "w": 2,
                    "h": 2,
                    "cavityPart": "cavity_arch_2x2",
                    "doorClosed": "door_arch_iron_f0",
                    "doorStrip": "door_arch_iron_strip",
                }
            ],
        }
    )

    # -----------------------------------------------------------------------
    # 9. `c05_wand_curio_shop` — 마법 도구·지팡이 상점 (6w x 9h, medium)
    # -----------------------------------------------------------------------
    b9_stamps: list[dict[str, Any]] = [
        {"part": "rs_addon_arcane_spirelet", "x": 2, "y": 0},
        {
            "macro": "ridge_span",
            "x": 0,
            "y": 1,
            "w": 6,
            "left": "bg_roof_l",
            "mids": ["bg_roof_mA", "bg_roof_mA"],
            "right": "bg_roof_r",
        },
        {
            "macro": "wall_span",
            "x": 0,
            "y": 4,
            "w": 6,
            "left": "tc_wall_timber2f_l",
            "mids": ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB"],
            "right": "tc_wall_timber2f_r",
        },
        {"part": "c05_win_arcane_stained_2w", "x": 1, "y": 4},
        {"part": "tc_win_oriel_bay_2w", "x": 3, "y": 4},
        {
            "macro": "band_span",
            "x": 0,
            "y": 6,
            "w": 6,
            "left": "tc_band_oak_l",
            "mids": ["tc_band_oak_m"],
            "right": "tc_band_oak_r",
        },
        {
            "macro": "wall_span",
            "x": 0,
            "y": 7,
            "w": 6,
            "left": "bg_wall_slate1f_l",
            "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
            "right": "bg_wall_slate1f_r",
        },
        {"part": "cavity_single_1x2", "x": 1, "y": 7},
        {"part": "c05_sign_star_wand_1x1", "x": 2, "y": 7},
        {"part": "tc_win_shop_awning_2w", "x": 3, "y": 7},
    ]
    buildings.append(
        {
            "id": "c05_wand_curio_shop",
            "name": "마법 도구·지팡이 상점",
            "enName": "Arcane Wand & Curio Shop",
            "description": "어두운 청석 1층과 반목조 2층 돌출 오리엘 퇴창, 초승달·별지팡이 현판 아래 마법 지팡이와 아티팩트 골동품을 파는 신비로운 잡화점.",
            "cat": "town",
            "interior": ["shop", "apothecary"],
            "tags": [
                "마법상점",
                "지팡이상점",
                "마도구점",
                "골동품점",
                "아티팩트",
                "마법사",
                "wand_shop",
                "curio_shop",
                "magic_shop",
                "arcane",
                "shop",
            ],
            "width": 6,
            "height": 9,
            "stamps": b9_stamps,
            "doorEvents": [
                {
                    "x": 1,
                    "y": 7,
                    "w": 1,
                    "h": 2,
                    "cavityPart": "cavity_single_1x2",
                    "doorClosed": "door_oak_single_f0",
                    "doorStrip": "door_oak_single_strip",
                }
            ],
        }
    )

    # -----------------------------------------------------------------------
    # 10. `c05_royal_academy_courtyard` — 왕립 학술원 중정관 (16w x 12h, xlarge)
    # -----------------------------------------------------------------------
    b10_stamps: list[dict[str, Any]] = [
        # 1) Main Academy Corps de Logis Roof (`x=1..14, y=0..2`) + Central Belfry Cupola (`x=6..9, y=0..2`)
        {
            "macro": "ridge_span",
            "x": 1,
            "y": 0,
            "w": 14,
            "left": "tc2_roof_main_l",
            "mids": ["tc2_roof_main_mA", "tc2_roof_main_mB"],
            "right": "tc2_roof_main_r",
        },
        {"part": "tc2_chimney_stone_2x2", "x": 2, "y": 0},
        {"part": "tc_crown_belfry_cupola", "x": 6, "y": 0},
        {"part": "tc2_chimney_stone_2x2", "x": 12, "y": 0},
        # 2) 2F Scholar Lecture Hall (`x=1..14, y=3..5`)
        {
            "macro": "band_span",
            "x": 1,
            "y": 3,
            "w": 14,
            "left": "tc2_frieze_plaster_l",
            "mids": ["tc2_frieze_plaster_mA", "tc2_frieze_plaster_mB"],
            "right": "tc2_frieze_plaster_r",
        },
        {
            "macro": "wall_span",
            "x": 1,
            "y": 4,
            "w": 14,
            "left": "tc2_wall_plaster2f_l",
            "mids": ["tc2_wall_plaster2f_mA", "tc2_wall_plaster2f_mB"],
            "right": "tc2_wall_plaster2f_r",
        },
        {"part": "rs_win_arcane_arch", "x": 2, "y": 4},
        {"part": "c05_win_arcane_stained_2w", "x": 4, "y": 4},
        {"part": "tc2_banner_crest_alt_1x2", "x": 6, "y": 3},
        {"part": "rs_win_arcane_arch", "x": 7, "y": 4},
        {"part": "tc2_banner_crest_alt_1x2", "x": 9, "y": 3},
        {"part": "c05_win_arcane_stained_2w", "x": 10, "y": 4},
        {"part": "rs_win_arcane_arch", "x": 12, "y": 4},
        # 3) Outer Wrap-Around Blue-Slate Wing Skirts (`x=0 & x=15, y=4..8`)
        {"part": "tc2_wing_outer_l", "x": 0, "y": 4},
        {"part": "tc2_wing_outer_r", "x": 15, "y": 4},
        # 4) Twin Walkable 2F Roof Terrace Decks (`x=1..3 & x=12..14, y=6..7`)
        {"part": "tc2_deck_floor_l", "x": 1, "y": 6},
        {"part": "tc2_deck_floor_m", "x": 2, "y": 6},
        {"part": "tc2_deck_floor_r", "x": 3, "y": 6},
        {"part": "tc2_terrace_rail_3x2", "x": 1, "y": 6},
        {"part": "tc2_deck_floor_l", "x": 12, "y": 6},
        {"part": "tc2_deck_floor_m", "x": 13, "y": 6},
        {"part": "tc2_deck_floor_r", "x": 14, "y": 6},
        {"part": "tc2_terrace_rail_3x2", "x": 12, "y": 6},
        # 5) Inner Hip Valleys (`x=4 & x=11, y=6..8`) + Central Portico Roof (`x=5..10, y=6`)
        {"part": "tc2_valley_hip_l", "x": 4, "y": 6},
        {"part": "tc2_portico_roof_mA", "x": 5, "y": 6},
        {"part": "tc2_portico_roof_mB", "x": 6, "y": 6},
        {"part": "tc2_portico_roof_mA", "x": 7, "y": 6},
        {"part": "tc2_portico_roof_mB", "x": 8, "y": 6},
        {"part": "tc2_portico_roof_mA", "x": 9, "y": 6},
        {"part": "tc2_portico_roof_mB", "x": 10, "y": 6},
        {"part": "tc2_valley_hip_r", "x": 11, "y": 6},
        # 6) Wing Front Dormer Eaves (`x=1..3 & x=12..14, y=8`)
        {"part": "tc2_wing_eave_dormer", "x": 1, "y": 8},
        {"part": "tc2_wing_eave_m", "x": 2, "y": 8},
        {"part": "tc2_wing_eave_dormer", "x": 3, "y": 8},
        {"part": "tc2_wing_eave_dormer", "x": 12, "y": 8},
        {"part": "tc2_wing_eave_m", "x": 13, "y": 8},
        {"part": "tc2_wing_eave_dormer", "x": 14, "y": 8},
        # 7) Recessed Central Academy Portico (`x=5..10, y=7..9`) + Flagstone Courtyard (`y=10..11`)
        {
            "macro": "band_span",
            "x": 5,
            "y": 7,
            "w": 6,
            "left": "tc2_frieze_brick_l",
            "mids": ["tc2_frieze_brick_mA", "tc2_frieze_brick_mB"],
            "right": "tc2_frieze_brick_r",
        },
        {
            "macro": "wall_span",
            "x": 5,
            "y": 8,
            "w": 6,
            "left": "tc2_wall_brick1f_l",
            "mids": ["tc2_wall_brick1f_mA", "tc2_wall_brick1f_mB"],
            "right": "tc2_wall_brick1f_r",
        },
        *[
            {"part": "tc2_courtyard_floor_mA" if (cx + cy) % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": cy}
            for cy in (10, 11)
            for cx in range(5, 11)
        ],
        {"part": "tc2_banner_guild_1x2", "x": 5, "y": 7},
        {"part": "tc2_portico_pier_1x2", "x": 5, "y": 9},
        {"part": "addon_lantern_lit", "x": 6, "y": 8},
        {"part": "cavity_double_2x2", "x": 7, "y": 8},
        {"part": "c05_sign_star_wand_1x1", "x": 9, "y": 8},
        {"part": "tc2_banner_guild_1x2", "x": 10, "y": 7},
        {"part": "tc2_portico_pier_1x2", "x": 10, "y": 9},
        {"part": "c05_addon_herb_planters_2x1", "x": 5, "y": 11},
        {"part": "c05_addon_herb_planters_2x1", "x": 9, "y": 11},
        # 8) Twin Forward-Projecting 1F Scholar Wings (`x=0..4 & x=11..15, y=9..11`)
        {
            "macro": "band_span",
            "x": 0,
            "y": 9,
            "w": 5,
            "left": "tc2_frieze_brick_l",
            "mids": ["tc2_frieze_brick_mA", "tc2_frieze_brick_mB", "tc2_frieze_brick_mA"],
            "right": "tc2_frieze_brick_r",
        },
        {
            "macro": "wall_span",
            "x": 0,
            "y": 10,
            "w": 5,
            "left": "tc2_wall_brick1f_l",
            "mids": ["tc2_wall_brick1f_mA", "tc2_wall_brick1f_mB", "tc2_wall_brick1f_mA"],
            "right": "tc2_wall_brick1f_r",
        },
        {"part": "tc2_win_guild_arch_1w", "x": 0, "y": 10},
        {"part": "c05_win_arcane_stained_2w", "x": 1, "y": 10},
        {"part": "tc2_vine_climb_1x2", "x": 3, "y": 10},
        {"part": "tc2_win_guild_arch_1w", "x": 4, "y": 10},
        {
            "macro": "band_span",
            "x": 11,
            "y": 9,
            "w": 5,
            "left": "tc2_frieze_brick_l",
            "mids": ["tc2_frieze_brick_mA", "tc2_frieze_brick_mB", "tc2_frieze_brick_mA"],
            "right": "tc2_frieze_brick_r",
        },
        {
            "macro": "wall_span",
            "x": 11,
            "y": 10,
            "w": 5,
            "left": "tc2_wall_brick1f_l",
            "mids": ["tc2_wall_brick1f_mA", "tc2_wall_brick1f_mB", "tc2_wall_brick1f_mA"],
            "right": "tc2_wall_brick1f_r",
        },
        {"part": "tc2_win_guild_arch_1w", "x": 11, "y": 10},
        {"part": "tc2_vine_climb_1x2", "x": 12, "y": 10},
        {"part": "c05_win_arcane_stained_2w", "x": 13, "y": 10},
        {"part": "tc2_win_guild_arch_1w", "x": 15, "y": 10},
    ]
    buildings.append(
        {
            "id": "c05_royal_academy_courtyard",
            "name": "왕립 학술원 중정관",
            "enName": "Royal Scholar Academy Courtyard",
            "description": "중앙 종루 큐폴라 본관과 좌우 2층 옥상 테라스 연구익랑이 포석 중정을 U자로 감싸고 성좌 스테인드글라스가 빛나는 왕립 학술원.",
            "cat": "town",
            "interior": ["study", "great_hall"],
            "tags": [
                "학술원",
                "왕립학술원",
                "마법학교",
                "아카데미",
                "대학",
                "도서관",
                "중정",
                "academy",
                "royal_academy",
                "magic_academy",
                "university",
                "scholar",
                "courtyard",
            ],
            "width": 16,
            "height": 12,
            "stamps": b10_stamps,
            "doorEvents": [
                {
                    "x": 7,
                    "y": 8,
                    "w": 2,
                    "h": 2,
                    "cavityPart": "cavity_double_2x2",
                    "doorClosed": "door_tavern_double_f0",
                    "doorStrip": "door_tavern_double_strip",
                }
            ],
        }
    )

    return buildings


def main() -> int:
    saved_parts = author_all_c05_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])
    buildings = build_10_arcane_herbal_buildings()
    pack_doc = emit_pack_outputs(
        "cat05_arcane_herbal",
        "마법·연금·약초·학술 10종",
        OUT_DIR,
        buildings,
        lib,
        featured_gif_index=2,
    )
    print(
        f"[cat05_arcane_herbal] OK: newParts={len(saved_parts)}, "
        f"types={pack_doc['typesCount']}, unique2LayerTiles={pack_doc['unique2LayerTiles']}, "
        f"pv={pack_doc['pvErrors']}, overlap={pack_doc['overlapErrors']}"
    )
    for b in pack_doc["buildings"]:
        print(
            f"  - {b['id']:30s} {b['width']:2d}x{b['height']:<2d} "
            f"tier={b['tier']:6s} dual={b['dualCells']:2d} diff={b['pixelDiff']} interior={b['interior']}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
