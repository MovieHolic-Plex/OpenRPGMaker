#!/usr/bin/env python3
"""Generate the complete 11-part 2-Layer Modular Stall Kit for `gothic_manor` (`gm_stall2`).

Outputs (written exclusively inside scratch/wave2d_draw/gm_stall2/):
  1. parts/gm-stall2-roof-l.png     (16x16)
  2. parts/gm-stall2-roof-m.png     (16x16)
  3. parts/gm-stall2-roof-r.png     (16x16)
  4. parts/gm-stall2-bay-l.png      (16x32)
  5. parts/gm-stall2-bay-m.png      (16x32)
  6. parts/gm-stall2-bay-r.png      (16x32)
  7. parts/gm-stall2-ov-herbs.png   (16x32, transparent upper overlay)
  8. parts/gm-stall2-ov-relics.png  (16x32, transparent upper overlay)
  9. parts/gm-stall2-ov-candles.png (16x32, transparent upper overlay)
 10. parts/gm-stall2-ov-silver.png  (16x32, transparent upper overlay)
 11. parts/gm-stall2-seat-stone.png (32x32, lower courtyard snap)
  +  preview_4x.png                 (4x nearest-neighbor composite sheet)

Technical gates enforced (raises ValueError on any failure):
  - Locked palette: `gothic-manor.json` via `building_gen.palette.load_palette`
  - Every PNG passes `verify_part_image(path, pal)` with pv=0, av=0, pure_black=0
  - Exact horizontal & vertical seam continuity across roof-l/m/r and bay-l/m/r
  - Overlays leave >=45% transparent pixels and align cleanly with eave (y=0..8) and counter (y=11..18)
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-ebddb79b-1cf492a9db981dab")
HARNESS_DIR = REPO_ROOT / "harness" / "building-gen"
if str(HARNESS_DIR) not in sys.path:
    sys.path.insert(0, str(HARNESS_DIR))

from building_gen.palette import (  # noqa: E402
    LoadedPalette,
    PartVerifyReport,
    load_palette,
    pixel_sha256,
    verify_part_image,
)

PALETTE_PATH = HARNESS_DIR / "palettes" / "gothic-manor.json"
OUT_DIR = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "c2f81f53ebc571a1548f5de3c4176babc8991bdc76a0c9cb8ddf2b88dc91684f/"
    "antigravity-acp/brain/2045a1d0-069e-4da2-a5f4-5f88af2eb9f0/"
    "scratch/wave2d_draw/gm_stall2"
)
PARTS_DIR = OUT_DIR / "parts"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


def rgba(rgb: tuple[int, int, int]) -> RGBA:
    return (int(rgb[0]), int(rgb[1]), int(rgb[2]), 255)


class Canvas:
    def __init__(self, w: int, h: int, pal: LoadedPalette) -> None:
        self.w = w
        self.h = h
        self.pal = pal
        self.im = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.im.load()

    def c(self, ramp: str, idx: int) -> RGBA:
        r, g, b = self.pal.ramps[ramp][idx]
        return (int(r), int(g), int(b), 255)

    def set(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        for x in range(x0, x1 + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            self.set(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, col)


# =============================================================================
# 1. CANOPY ROOF PARTS (gm-stall2-roof-l, roof-m, roof-r) — 16x16
# =============================================================================

def stripe_spec(x: int) -> tuple[str, int]:
    """Map column x (0..15) to 4px alternating Charcoal-Slate & Deep-Crimson stripes.

    x = 14, 15, 0, 1  -> charcoal (pos 0, 1, 2, 3)
    x = 2, 3, 4, 5    -> crimson  (pos 0, 1, 2, 3)
    x = 6, 7, 8, 9    -> charcoal (pos 0, 1, 2, 3)
    x = 10, 11, 12,13 -> crimson  (pos 0, 1, 2, 3)

    Since pos=1 (x=15) and pos=2 (x=0) collapse to center slot=1, col[15] == col[0]
    identically on every row.
    """
    shifted = (x + 2) % 8
    if shifted < 4:
        return ("charcoal", shifted)
    return ("crimson", shifted - 4)


def canopy_pixel(pal: LoadedPalette, x: int, y: int, *, shade_step: int = 0) -> RGBA:
    """Compute one pixel of the Gothic crimson-velvet & charcoal-slate striped canopy."""
    R = pal.ramps
    red = R["red"]
    maple = R["maple"]
    aka = R["aka"]
    brick = R["brick"]
    ibushi = R["ibushi"]
    rooftile = R["rooftile"]
    kuro = R["kuro"]
    steel = R["steel"]
    wood = R["wood"]
    darkwood = R["darkwood"]
    concrete = R["concrete"]

    kind, pos = stripe_spec(x)
    slot = 0 if pos == 0 else (3 if pos == 3 else 1)

    # y=0: Razor-sharp 1px wrought-iron fleur-de-lis crest spikes at pos==1 of crimson stripes
    # (x in {3, 11}, repeating every 8px; x=15 and x=0 are both TRANSPARENT)
    if y == 0:
        if kind == "crimson" and pos == 1:
            return rgba(steel[4] if shade_step > 0 else concrete[5])
        return TRANSPARENT

    # y=1: 0-degree horizontal wrought-iron filigree crest rail with trefoil side cusps
    if y == 1:
        if kind == "crimson":
            if pos == 1:
                return rgba(steel[3] if shade_step > 0 else steel[5])
            if pos in (0, 2):
                return rgba(kuro[3] if shade_step > 0 else steel[3])
            return rgba(kuro[1] if shade_step > 0 else kuro[2])
        else:
            # Intermediate low iron cusp centered on charcoal stripe (slot==1 -> x=7,8 & x=15,0)
            if slot == 1:
                return rgba(kuro[2] if shade_step > 0 else steel[2])
            return rgba(kuro[1] if shade_step > 0 else kuro[2])

    # y=2..3: Continuous 0-degree horizontal iron-bound dark oak ridge beam
    if y == 2:
        if kind == "crimson" and pos == 1:
            return rgba(steel[3] if shade_step > 0 else steel[5])
        cols = (
            {0: steel[2], 1: kuro[3], 3: kuro[1]}
            if shade_step > 0
            else {0: steel[3], 1: steel[3], 3: kuro[2]}
        )
        return rgba(cols[slot])

    if y == 3:
        cols = (
            {0: wood[2], 1: darkwood[2], 3: darkwood[1]}
            if shade_step > 0
            else {0: wood[3], 1: wood[2], 3: darkwood[2]}
        )
        return rgba(cols[slot])

    # y=4..11: Sloped 3/4 weathered Crimson Velvet & Charcoal-Slate awning
    if kind == "crimson":
        rows_lit: dict[int, tuple[tuple[int, int, int], tuple[int, int, int], tuple[int, int, int]]] = {
            4: (maple[2], maple[1], aka[1]),       # tucked under iron ridge molding
            5: (red[2], maple[3], maple[2]),       # upper moonlit crimson velvet
            6: (red[3], aka[4], maple[2]),         # horizontal tension rib highlight
            7: (red[2], maple[3], maple[1]),       # mid-upper velvet body
            8: (aka[3], brick[3], brick[1]),       # weathered stitched batten crease
            9: (red[2], maple[3], maple[2]),       # lower-mid velvet pitch
            10: (maple[2], aka[2], maple[1]),      # subtle catenary dip above front bar
            11: (red[3], red[2], maple[2]),        # crisp front-eave fold highlight
        }
        rows_sh: dict[int, tuple[tuple[int, int, int], tuple[int, int, int], tuple[int, int, int]]] = {
            4: (maple[1], aka[1], aka[0]),
            5: (maple[3], maple[2], maple[1]),
            6: (red[2], maple[3], maple[1]),
            7: (maple[3], maple[2], aka[1]),
            8: (brick[3], brick[2], brick[0]),
            9: (maple[3], maple[2], maple[1]),
            10: (aka[2], maple[1], aka[0]),
            11: (red[2], maple[3], maple[1]),
        }
        if 4 <= y <= 11:
            trio = rows_sh[y] if shade_step > 0 else rows_lit[y]
            return rgba(trio[0] if slot == 0 else (trio[1] if slot == 1 else trio[2]))

        # y=12: 0-degree horizontal wrought-iron eave molding bar
        if y == 12:
            trio = (kuro[2], steel[2], kuro[1]) if shade_step > 0 else (steel[3], steel[4], kuro[2])
            return rgba(trio[0] if slot == 0 else (trio[1] if slot == 1 else trio[2]))

        # y=13..15: True Pointed Gothic Scallop Pendant (4px -> 3px -> 1px sharp tip at pos==1!)
        # Note: crimson stripes occupy x=2..5 and x=10..13 (never x=0 or x=15), so asymmetric pos=0,1,2,3
        # tapers cleanly to a 1px pointed Gothic lancet tip at x=3 and x=11 without affecting seam!
        if y == 13:
            cols13 = (
                (maple[3], red[2], maple[2], maple[1])
                if shade_step > 0
                else (red[3], red[2], maple[3], maple[1])
            )
            return rgba(cols13[pos])
        if y == 14:
            cols14 = (
                (maple[2], red[3], maple[1], darkwood[1])
                if shade_step > 0
                else (red[2], red[3], maple[2], darkwood[1])
            )
            return rgba(cols14[pos])
        if y == 15:
            if pos == 1:
                # 1px antique silver/crimson pointed pendant drop tip
                return rgba(steel[3] if shade_step > 0 else concrete[4])
            return rgba(darkwood[1])

    else:
        rows_lit_c: dict[int, tuple[tuple[int, int, int], tuple[int, int, int], tuple[int, int, int]]] = {
            4: (ibushi[1], kuro[1], rooftile[0]),
            5: (ibushi[3], rooftile[2], ibushi[1]),
            6: (ibushi[4], ibushi[3], kuro[2]),    # moonlit slate tension highlight
            7: (ibushi[3], kuro[3], ibushi[1]),
            8: (rooftile[3], rooftile[2], rooftile[0]),
            9: (ibushi[3], rooftile[2], kuro[1]),
            10: (ibushi[2], rooftile[1], rooftile[0]),
            11: (ibushi[4], ibushi[3], kuro[2]),   # crisp front-eave fold highlight
        }
        rows_sh_c: dict[int, tuple[tuple[int, int, int], tuple[int, int, int], tuple[int, int, int]]] = {
            4: (kuro[1], rooftile[0], ibushi[0]),
            5: (rooftile[2], ibushi[2], kuro[1]),
            6: (ibushi[3], kuro[3], kuro[1]),
            7: (kuro[3], ibushi[2], kuro[1]),
            8: (rooftile[2], rooftile[1], rooftile[0]),
            9: (rooftile[2], ibushi[1], kuro[1]),
            10: (rooftile[1], kuro[1], ibushi[0]),
            11: (ibushi[3], kuro[3], kuro[1]),
        }
        if 4 <= y <= 11:
            trio = rows_sh_c[y] if shade_step > 0 else rows_lit_c[y]
            return rgba(trio[0] if slot == 0 else (trio[1] if slot == 1 else trio[2]))

        if y == 12:
            trio = (kuro[2], kuro[3], kuro[1]) if shade_step > 0 else (steel[3], steel[3], kuro[2])
            return rgba(trio[0] if slot == 0 else (trio[1] if slot == 1 else trio[2]))

        # Charcoal stripe forms a shorter pointed Gothic arch cutout between crimson pendants
        # Uses symmetric `slot` so x=15 (slot=1) and x=0 (slot=1) match pixel-for-pixel!
        if y == 13:
            trio = (ibushi[2], kuro[3], ibushi[1]) if shade_step > 0 else (ibushi[3], rooftile[2], kuro[2])
            return rgba(trio[0] if slot == 0 else (trio[1] if slot == 1 else trio[2]))
        if y == 14:
            if slot == 1:
                return rgba(darkwood[1])
            return rgba(kuro[2] if shade_step > 0 else ibushi[2])
        if y == 15:
            return rgba(darkwood[1])

    return TRANSPARENT


def build_roof_parts(pal: LoadedPalette) -> tuple[Image.Image, Image.Image, Image.Image]:
    R = pal.ramps
    steel = R["steel"]
    kuro = R["kuro"]
    wood = R["wood"]
    floorwood = R["floorwood"]
    darkwood = R["darkwood"]
    concrete = R["concrete"]

    # 1. gm-stall2-roof-m.png
    arr_m = np.zeros((16, 16, 4), dtype=np.uint8)
    for y in range(16):
        for x in range(16):
            arr_m[y, x] = canopy_pixel(pal, x, y, shade_step=0)
    im_m = Image.fromarray(arr_m, mode="RGBA")

    # 2. gm-stall2-roof-l.png (x=0 transparent, x=1..2 vertical gothic iron-bound verge, x=3..15 matches roof-m)
    arr_l = arr_m.copy()
    arr_l[:, 0] = TRANSPARENT
    # Left corner wrought-iron gothic finial & vertical verge rafter at x=1..2
    arr_l[0, 1] = rgba(concrete[5])
    arr_l[0, 2] = TRANSPARENT
    arr_l[1, 1] = rgba(steel[4])
    arr_l[1, 2] = rgba(steel[3])
    arr_l[2, 1] = rgba(steel[5])
    arr_l[2, 2] = rgba(concrete[5])  # sunlit corner iron rivet
    arr_l[3, 1] = rgba(kuro[2])
    arr_l[3, 2] = rgba(wood[3])
    for y in range(4, 12):
        arr_l[y, 1] = rgba(kuro[2] if y in (4, 8, 10) else steel[2])
        arr_l[y, 2] = rgba(floorwood[3] if y in (6, 11) else wood[3])
    arr_l[12, 1] = rgba(steel[4])
    arr_l[12, 2] = rgba(steel[5])
    # Left eave bracket cap aligned directly above bay-l left pillar (x=1..2)
    arr_l[13, 1] = rgba(kuro[2])
    arr_l[13, 2] = rgba(wood[3])
    arr_l[14, 1] = rgba(kuro[2])
    arr_l[14, 2] = rgba(wood[2])
    arr_l[15, 1] = rgba(darkwood[1])
    arr_l[15, 2] = rgba(wood[1])
    im_l = Image.fromarray(arr_l, mode="RGBA")

    # 3. gm-stall2-roof-r.png (x=0..9 matches roof-m, x=10..12 SE shaded stripe, x=13..14 right verge, x=15 transparent)
    arr_r = np.zeros((16, 16, 4), dtype=np.uint8)
    for y in range(16):
        for x in range(0, 13):
            shade = 1 if x >= 10 else 0
            arr_r[y, x] = canopy_pixel(pal, x, y, shade_step=shade)
        arr_r[y, 15] = TRANSPARENT

    arr_r[0, 13] = TRANSPARENT
    arr_r[0, 14] = rgba(steel[3])
    arr_r[1, 13] = rgba(kuro[2])
    arr_r[1, 14] = rgba(steel[2])
    arr_r[2, 13] = rgba(steel[4])  # shaded right corner rivet
    arr_r[2, 14] = rgba(kuro[2])
    arr_r[3, 13] = rgba(wood[2])
    arr_r[3, 14] = rgba(kuro[1])
    for y in range(4, 12):
        arr_r[y, 13] = rgba(wood[2] if y in (6, 11) else wood[1])
        arr_r[y, 14] = rgba(kuro[1])
    arr_r[12, 13] = rgba(steel[3])
    arr_r[12, 14] = rgba(kuro[2])
    arr_r[13, 13] = rgba(wood[2])
    arr_r[13, 14] = rgba(kuro[1])
    arr_r[14, 13] = rgba(wood[1])
    arr_r[14, 14] = rgba(kuro[1])
    arr_r[15, 13] = rgba(darkwood[1])
    arr_r[15, 14] = rgba(darkwood[1])
    im_r = Image.fromarray(arr_r, mode="RGBA")

    return im_l, im_m, im_r


# =============================================================================
# 2. STRUCTURAL GOTHIC OAK BAY PARTS (gm-stall2-bay-l, bay-m, bay-r) — 16x32
# =============================================================================

def _draw_gothic_arch_panel(
    arr: np.ndarray,
    pal: LoadedPalette,
    x0: int,
    x1: int,
) -> None:
    """Carve one recessed pointed Gothic blind-lancet arch panel spanning x0..x1, y=20..27."""
    R = pal.ramps
    wood = R["wood"]
    floorwood = R["floorwood"]
    darkwood = R["darkwood"]
    steel = R["steel"]

    w = x1 - x0 + 1
    if w == 6:
        # 6px pointed Gothic lancet arch with central tracery mullion (x0..x0+5)
        # y=20: carved gothic spandrel & pointed apex at center 2px (x0+2, x0+3)
        arr[20, x0 + 0] = rgba(wood[3])
        arr[20, x0 + 1] = rgba(wood[4])
        arr[20, x0 + 2] = rgba(floorwood[3])
        arr[20, x0 + 3] = rgba(wood[4])
        arr[20, x0 + 4] = rgba(wood[3])
        arr[20, x0 + 5] = rgba(wood[2])

        # y=21: upper pointed arch ribs opening into recessed dark oak panel
        arr[21, x0 + 0] = rgba(wood[4])
        arr[21, x0 + 1] = rgba(floorwood[3])
        arr[21, x0 + 2] = rgba(darkwood[2])
        arr[21, x0 + 3] = rgba(darkwood[1])
        arr[21, x0 + 4] = rgba(wood[3])
        arr[21, x0 + 5] = rgba(wood[2])

        # y=22: trefoil cusp shoulders + iron rosette boss
        arr[22, x0 + 0] = rgba(floorwood[3])
        arr[22, x0 + 1] = rgba(darkwood[2])
        arr[22, x0 + 2] = rgba(steel[3])
        arr[22, x0 + 3] = rgba(darkwood[2])
        arr[22, x0 + 4] = rgba(darkwood[1])
        arr[22, x0 + 5] = rgba(wood[3])

        # y=23..26: vertical lancet body with subtle carved central tracery rib
        for y in range(23, 27):
            arr[y, x0 + 0] = rgba(wood[3] if y < 26 else wood[2])
            arr[y, x0 + 1] = rgba(darkwood[2])
            arr[y, x0 + 2] = rgba(wood[2] if y < 26 else darkwood[3])
            arr[y, x0 + 3] = rgba(darkwood[2])
            arr[y, x0 + 4] = rgba(darkwood[1])
            arr[y, x0 + 5] = rgba(wood[2])

        # y=27: bevelled bottom sill of recessed gothic panel
        arr[27, x0 + 0] = rgba(wood[2])
        arr[27, x0 + 1] = rgba(wood[3])
        arr[27, x0 + 2] = rgba(floorwood[2])
        arr[27, x0 + 3] = rgba(wood[3])
        arr[27, x0 + 4] = rgba(wood[2])
        arr[27, x0 + 5] = rgba(darkwood[2])
    elif w == 4:
        # 4px narrow pointed Gothic lancet arch adjacent to corner pillars
        arr[20, x0 + 0] = rgba(wood[3])
        arr[20, x0 + 1] = rgba(floorwood[3])
        arr[20, x0 + 2] = rgba(wood[4])
        arr[20, x0 + 3] = rgba(wood[2])

        arr[21, x0 + 0] = rgba(floorwood[3])
        arr[21, x0 + 1] = rgba(darkwood[2])
        arr[21, x0 + 2] = rgba(darkwood[1])
        arr[21, x0 + 3] = rgba(wood[3])

        for y in range(22, 27):
            arr[y, x0 + 0] = rgba(wood[3] if y < 26 else wood[2])
            arr[y, x0 + 1] = rgba(darkwood[2])
            arr[y, x0 + 2] = rgba(darkwood[1])
            arr[y, x0 + 3] = rgba(wood[2])

        arr[27, x0 + 0] = rgba(wood[2])
        arr[27, x0 + 1] = rgba(wood[3])
        arr[27, x0 + 2] = rgba(wood[2])
        arr[27, x0 + 3] = rgba(darkwood[2])
    else:
        raise ValueError(f"Unsupported gothic arch panel width: {w}")


def make_bay_mid(pal: LoadedPalette) -> Image.Image:
    """Build 16x32 seamless middle Gothic oak bay (`col[15] == col[0]` on every row)."""
    R = pal.ramps
    wood = R["wood"]
    floorwood = R["floorwood"]
    cedar = R["cedar"]
    darkwood = R["darkwood"]
    asphalt = R["asphalt"]
    kuro = R["kuro"]
    steel = R["steel"]

    arr = np.zeros((32, 16, 4), dtype=np.uint8)

    # y=0..1: Deep canopy eave under-shadow
    for x in range(16):
        _, pos = stripe_spec(x)
        slot = 0 if pos == 0 else (3 if pos == 3 else 1)
        arr[0, x] = rgba(darkwood[1])
        arr[1, x] = rgba(wood[1] if slot == 1 else darkwood[1])

    # y=2..12: Quiet recessed dark-oak apothecary interior backdrop (non-dark0 so overlays pop)
    for y in range(2, 13):
        for x in range(16):
            _, pos = stripe_spec(x)
            slot = 0 if pos == 0 else (3 if pos == 3 else 1)
            if y == 2:
                arr[y, x] = rgba(asphalt[1])
            elif y == 7:
                # Subtle horizontal dark oak rear shelf / wainscot rail
                arr[y, x] = rgba(wood[2] if slot != 3 else darkwood[2])
            elif y == 8:
                arr[y, x] = rgba(darkwood[1])
            elif y == 12:
                arr[y, x] = rgba(darkwood[1])
            else:
                if slot == 3:
                    arr[y, x] = rgba(darkwood[1])
                elif slot == 0:
                    arr[y, x] = rgba(wood[1])
                else:
                    arr[y, x] = rgba(darkwood[2] if y < 8 else asphalt[1])

    # y=13..18: Dark Stained Oak Counter Top (3/4 horizontal plane + moonlit front bullnose at y=18)
    for x in range(16):
        _, pos = stripe_spec(x)
        slot = 0 if pos == 0 else (3 if pos == 3 else 1)
        # y=13: counter rear kerb separating dark interior from counter boards
        arr[13, x] = rgba(wood[2] if slot == 3 else floorwood[1])
        # y=14: rear dark walnut/oak board (staggered joint at x=5, away from seam)
        if x == 5:
            arr[14, x] = rgba(wood[2])
        else:
            arr[14, x] = rgba(floorwood[3] if x in (2, 3, 9, 10) else floorwood[2])
        # y=15: middle plank seam & grain
        arr[15, x] = rgba(wood[3] if x in (5, 11) else floorwood[3])
        # y=16: front sunlit/moonlit polished oak board (joint at x=11, away from seam)
        if x == 11:
            arr[16, x] = rgba(floorwood[2])
        else:
            arr[16, x] = rgba(cedar[4] if x in (1, 2, 7, 8, 13) else floorwood[3])
        # y=17: top chamfer above bullnose lip
        arr[17, x] = rgba(floorwood[2] if x in (4, 11) else wood[4])
        # y=18: crisp carved front bullnose lip with wrought-iron studs at x=3, 11
        if x in (3, 11):
            arr[18, x] = rgba(steel[4])
        else:
            arr[18, x] = rgba(floorwood[4])

    # y=19..27: Carved Gothic-Arch Timber Counter Skirt
    # Pilasters at x in {15, 0} (seam pilaster) and x in {7, 8} (center pilaster)
    pilaster_xs = {0, 7, 8, 15}
    for x in range(16):
        arr[19, x] = rgba(wood[2] if x in pilaster_xs else darkwood[1])

    for y in range(20, 28):
        p_col = wood[3] if y in (20, 22, 23, 24) else (floorwood[2] if y == 21 else wood[2])
        if y == 25:
            # Small wrought-iron stud on pilasters
            p_col = kuro[3]
        for px_i in pilaster_xs:
            arr[y, px_i] = rgba(p_col)

    # Carve the two 6px pointed Gothic lancet arches at x=1..6 and x=9..14
    _draw_gothic_arch_panel(arr, pal, 1, 6)
    _draw_gothic_arch_panel(arr, pal, 9, 14)

    # y=28..31: Moulded dark-oak & stone plinth base rail + grounded contact shadow
    for x in range(16):
        is_pil = x in pilaster_xs
        arr[28, x] = rgba(floorwood[3] if is_pil else floorwood[2])
        arr[29, x] = rgba(wood[3] if is_pil else wood[2])
        arr[30, x] = rgba(kuro[2] if x in (3, 11) else darkwood[2])
        arr[31, x] = rgba(asphalt[0])

    # Verify exact seam identity col[15] == col[0]
    for y in range(32):
        if tuple(arr[y, 15]) != tuple(arr[y, 0]):
            raise ValueError(f"bay-m col[15] != col[0] at row {y}: {arr[y, 15]} vs {arr[y, 0]}")

    return Image.fromarray(arr, mode="RGBA")


def build_bay_parts(pal: LoadedPalette) -> tuple[Image.Image, Image.Image, Image.Image]:
    R = pal.ramps
    wood = R["wood"]
    floorwood = R["floorwood"]
    darkwood = R["darkwood"]
    kuro = R["kuro"]
    steel = R["steel"]
    stone = R["stone"]
    asphalt = R["asphalt"]

    im_m = make_bay_mid(pal)
    base_arr = np.asarray(im_m)

    # 1. gm-stall2-bay-l.png (x=0 transparent, x=1..2 dark oak & iron corner pillar, x=3..6 narrow lancet)
    arr_l = base_arr.copy()
    arr_l[:, 0] = TRANSPARENT

    # Upper dark-stained oak corner pillar at x=1..2 (y=0..12) + Gothic corbel bracket at x=3 (y=0..3)
    for y in range(0, 13):
        if y == 0:
            arr_l[y, 1] = rgba(darkwood[1])
            arr_l[y, 2] = rgba(wood[2])
            arr_l[y, 3] = rgba(darkwood[1])
        elif y in (1, 2):
            # Wrought-iron capital collar + carved oak corbel
            arr_l[y, 1] = rgba(kuro[2])
            arr_l[y, 2] = rgba(steel[4] if y == 2 else steel[3])
            arr_l[y, 3] = rgba(wood[3] if y == 1 else wood[2])
        elif y == 3:
            arr_l[y, 1] = rgba(wood[2])
            arr_l[y, 2] = rgba(floorwood[3])
            arr_l[y, 3] = rgba(wood[1])
        elif y == 8:
            # Mid-pillar wrought-iron strap band
            arr_l[y, 1] = rgba(kuro[2])
            arr_l[y, 2] = rgba(steel[4])
        else:
            arr_l[y, 1] = rgba(wood[2])
            arr_l[y, 2] = rgba(floorwood[3] if y < 8 else wood[4])
            # 1px subtle pillar cast shadow onto recessed interior
            if y != 7:
                arr_l[y, 3] = rgba(darkwood[1])

    # Counter-to-pillar mortise join at x=1..2 (y=13..18)
    arr_l[13, 1] = rgba(kuro[2])
    arr_l[13, 2] = rgba(wood[3])
    for y in (14, 15, 16, 17):
        arr_l[y, 1] = rgba(wood[2])
        arr_l[y, 2] = rgba(floorwood[3] if y in (15, 16) else wood[4])
    arr_l[18, 1] = rgba(steel[3])
    arr_l[18, 2] = rgba(floorwood[4])

    # Lower corner pillar at x=1..2 + complete 4px narrow Gothic lancet arch at x=3..6 (y=19..27)
    arr_l[19, 1] = rgba(darkwood[2])
    arr_l[19, 2] = rgba(wood[2])
    for y in range(20, 28):
        if y == 24:
            arr_l[y, 1] = rgba(kuro[2])
            arr_l[y, 2] = rgba(steel[3])
        else:
            arr_l[y, 1] = rgba(wood[2])
            arr_l[y, 2] = rgba(wood[4] if y < 24 else wood[3])
    _draw_gothic_arch_panel(arr_l, pal, 3, 6)

    # Left stone/iron corner plinth foot at x=1..2 (y=28..31)
    arr_l[28, 1] = rgba(stone[2])
    arr_l[28, 2] = rgba(stone[4])
    arr_l[29, 1] = rgba(stone[1])
    arr_l[29, 2] = rgba(stone[3])
    arr_l[30, 1] = rgba(kuro[1])
    arr_l[30, 2] = rgba(stone[2])
    arr_l[31, 1] = rgba(asphalt[0])
    arr_l[31, 2] = rgba(asphalt[0])
    im_l = Image.fromarray(arr_l, mode="RGBA")

    # 2. gm-stall2-bay-r.png (x=0..8 matches bay-m, x=9..12 narrow lancet, x=13..14 shaded right pillar, x=15 transparent)
    arr_r = base_arr.copy()
    arr_r[:, 15] = TRANSPARENT

    for y in range(0, 13):
        if y == 0:
            arr_r[y, 12] = rgba(darkwood[1])
            arr_r[y, 13] = rgba(wood[1])
            arr_r[y, 14] = rgba(darkwood[1])
        elif y in (1, 2):
            arr_r[y, 12] = rgba(wood[2] if y == 1 else wood[1])
            arr_r[y, 13] = rgba(steel[3] if y == 2 else steel[2])
            arr_r[y, 14] = rgba(kuro[1])
        elif y == 3:
            arr_r[y, 12] = rgba(darkwood[2])
            arr_r[y, 13] = rgba(wood[3])
            arr_r[y, 14] = rgba(darkwood[2])
        elif y == 8:
            arr_r[y, 13] = rgba(steel[3])
            arr_r[y, 14] = rgba(kuro[1])
        else:
            arr_r[y, 13] = rgba(wood[3] if y < 8 else wood[2])
            arr_r[y, 14] = rgba(darkwood[2])

    arr_r[13, 13] = rgba(wood[2])
    arr_r[13, 14] = rgba(kuro[1])
    for y in (14, 15, 16, 17):
        arr_r[y, 13] = rgba(floorwood[2] if y in (15, 16) else wood[3])
        arr_r[y, 14] = rgba(darkwood[2])
    arr_r[18, 13] = rgba(floorwood[3])
    arr_r[18, 14] = rgba(kuro[2])

    arr_r[19, 13] = rgba(wood[1])
    arr_r[19, 14] = rgba(darkwood[1])
    for y in range(20, 28):
        if y == 24:
            arr_r[y, 13] = rgba(steel[2])
            arr_r[y, 14] = rgba(kuro[1])
        else:
            arr_r[y, 13] = rgba(wood[3] if y < 24 else wood[2])
            arr_r[y, 14] = rgba(darkwood[2])
    _draw_gothic_arch_panel(arr_r, pal, 9, 12)

    arr_r[28, 13] = rgba(stone[3])
    arr_r[28, 14] = rgba(stone[1])
    arr_r[29, 13] = rgba(stone[2])
    arr_r[29, 14] = rgba(kuro[1])
    arr_r[30, 13] = rgba(stone[1])
    arr_r[30, 14] = rgba(kuro[1])
    arr_r[31, 13] = rgba(asphalt[0])
    arr_r[31, 14] = rgba(asphalt[0])
    im_r = Image.fromarray(arr_r, mode="RGBA")

    return im_l, im_m, im_r


# =============================================================================
# 3. TRANSPARENT UPPER OVERLAYS (gm-stall2-ov-*) — 16x32
#    Aligned cleanly with eave (y=0..8) and counter (y=11..18), >=45% transparent
# =============================================================================

def build_ov_herbs(pal: LoadedPalette) -> Image.Image:
    """7. gm-stall2-ov-herbs.png (16x32):
    Hanging bundles of garlic & nightshade herbs under eave (y=1..8),
    dark apothecary mortar & glowing violet vials on counter (y=11..17).
    """
    cv = Canvas(16, 32, pal)

    # Wrought-iron drying rod under eave (x=3..12, y=1)
    cv.hline(3, 12, 1, cv.c("steel", 3))
    cv.set(3, 1, cv.c("steel", 4))
    cv.set(12, 1, cv.c("kuro", 2))

    # Left hanging braided garlic braid (x=3..5, y=2..7)
    cv.set(4, 2, cv.c("cha", 5))      # twine loop
    cv.set(3, 3, cv.c("white", 6))    # upper left garlic bulb
    cv.set(4, 3, cv.c("cha", 4))      # braided stem
    cv.set(5, 3, cv.c("cream", 5))    # upper right bulb
    cv.set(3, 4, cv.c("cream", 5))
    cv.set(4, 4, cv.c("white", 6))    # center plump bulb
    cv.set(5, 4, cv.c("cream", 3))
    cv.set(3, 5, cv.c("white", 5))
    cv.set(4, 5, cv.c("cream", 4))
    cv.set(5, 5, cv.c("white", 5))
    cv.set(3, 6, cv.c("cream", 3))
    cv.set(4, 6, cv.c("white", 6))    # lower garlic clove
    cv.set(5, 6, cv.c("cream", 3))
    cv.set(4, 7, cv.c("cha", 3))      # dried root whisker

    # Center & Right hanging nightshade / belladonna herb bundles (x=7..12, y=2..8)
    # Bundle 1 (x=7..9, y=2..7)
    cv.set(8, 2, cv.c("cha", 4))      # twine knot
    cv.set(7, 3, cv.c("foliage", 4))
    cv.set(8, 3, cv.c("foliage", 3))
    cv.set(9, 3, cv.c("foliage", 2))
    cv.set(7, 4, cv.c("foliage", 5))
    cv.set(8, 4, cv.c("red", 3))      # crimson-violet nightshade berry
    cv.set(9, 4, cv.c("foliage", 3))
    cv.set(7, 5, cv.c("midori", 4))
    cv.set(8, 5, cv.c("foliage", 4))
    cv.set(9, 5, cv.c("pink", 3))     # nightshade blossom tip
    cv.set(7, 6, cv.c("foliage", 3))
    cv.set(8, 6, cv.c("navy", 4))     # dark belladonna berry
    cv.set(8, 7, cv.c("foliage", 2))

    # Bundle 2 (x=11..12, y=2..8)
    cv.set(11, 2, cv.c("cha", 4))
    cv.set(11, 3, cv.c("midori", 5))
    cv.set(12, 3, cv.c("midori", 3))
    cv.set(10, 4, cv.c("midori", 4))
    cv.set(11, 4, cv.c("midori", 3))
    cv.set(12, 4, cv.c("foliage", 2))
    cv.set(11, 5, cv.c("pink", 4))    # dried violet nightshade petal
    cv.set(12, 5, cv.c("midori", 4))
    cv.set(11, 6, cv.c("foliage", 3))
    cv.set(12, 6, cv.c("navy", 4))
    cv.set(11, 7, cv.c("foliage", 2))

    # Counter Left: Dark stone/iron Apothecary Mortar & Pestle (x=2..6, y=12..17)
    cv.set(2, 12, cv.c("stone", 5))   # angled stone pestle handle sticking out NW
    cv.set(3, 13, cv.c("stone", 4))
    # Mortar rim + crushed emerald/violet nightshade paste
    cv.set(3, 14, cv.c("kuro", 5))
    cv.set(4, 14, cv.c("foliage", 5))
    cv.set(5, 14, cv.c("pink", 3))
    cv.set(6, 14, cv.c("kuro", 3))
    # Heavy rounded dark iron/basalt mortar body
    cv.set(3, 15, cv.c("kuro", 4))
    cv.set(4, 15, cv.c("kuro", 3))
    cv.set(5, 15, cv.c("kuro", 2))
    cv.set(6, 15, cv.c("kuro", 1))
    # Mortar footed base & counter contact shadow
    cv.set(4, 16, cv.c("kuro", 3))
    cv.set(5, 16, cv.c("kuro", 2))
    cv.hline(3, 6, 17, cv.c("darkwood", 1))

    # Counter Right: Glowing Violet & Arcane Indigo Apothecary Vials (x=8..13, y=11..17)
    # Round-bellied glowing violet-magenta potion flask (x=8..10, y=11..17)
    cv.set(9, 11, cv.c("cha", 5))     # cork stopper
    cv.set(9, 12, cv.c("coolwhite", 4))  # glass neck rim
    cv.set(8, 13, cv.c("white", 6))   # glass shoulder highlight
    cv.set(9, 13, cv.c("pink", 4))
    cv.set(10, 13, cv.c("red", 2))
    cv.set(8, 14, cv.c("pink", 5))    # radiant violet-rose core
    cv.set(9, 14, cv.c("pink", 4))
    cv.set(10, 14, cv.c("red", 3))
    cv.set(8, 15, cv.c("pink", 4))
    cv.set(9, 15, cv.c("red", 3))
    cv.set(10, 15, cv.c("maple", 2))
    cv.set(9, 16, cv.c("red", 2))
    cv.hline(8, 10, 17, cv.c("darkwood", 1))

    # Slender glowing amethyst-indigo phial beside it (x=11..13, y=12..17)
    cv.set(12, 12, cv.c("cha", 6))    # wax/cork cap
    cv.set(11, 13, cv.c("coolwhite", 5))
    cv.set(12, 13, cv.c("navy", 5))
    cv.set(13, 13, cv.c("navy", 3))
    cv.set(11, 14, cv.c("navy", 5))
    cv.set(12, 14, cv.c("pink", 4))   # luminescent violet swirl
    cv.set(13, 14, cv.c("navy", 3))
    cv.set(11, 15, cv.c("navy", 4))
    cv.set(12, 15, cv.c("navy", 5))
    cv.set(13, 15, cv.c("navy", 2))
    cv.set(12, 16, cv.c("navy", 3))
    cv.hline(11, 13, 17, cv.c("darkwood", 1))

    return cv.im


def build_ov_relics(pal: LoadedPalette) -> Image.Image:
    """8. gm-stall2-ov-relics.png (16x32):
    Ornate Gothic silver mirror in upper eave zone (y=1..8),
    silver candlestick, leather grimoire & antique brass goblet on counter (y=11..17).
    """
    cv = Canvas(16, 32, pal)

    # Upper zone: Ornate Oval Gothic Silver-Framed Mirror on chain (x=5..10, y=1..8)
    cv.set(7, 1, cv.c("steel", 3))    # hanging chain
    cv.set(8, 1, cv.c("kuro", 2))
    cv.set(7, 2, cv.c("white", 6))    # silver gothic crest top
    cv.set(8, 2, cv.c("steel", 5))
    # Mirror frame & cool moonlit glass face (y=3..7)
    cv.set(6, 3, cv.c("white", 5))
    cv.set(7, 3, cv.c("glass", 5))
    cv.set(8, 3, cv.c("glass", 4))
    cv.set(9, 3, cv.c("steel", 4))

    cv.set(5, 4, cv.c("white", 5))
    cv.set(6, 4, cv.c("glass", 6))    # diagonal silvered reflection glint
    cv.set(7, 4, cv.c("white", 6))
    cv.set(8, 4, cv.c("glass", 3))
    cv.set(9, 4, cv.c("glass", 2))
    cv.set(10, 4, cv.c("steel", 3))

    cv.set(5, 5, cv.c("steel", 5))
    cv.set(6, 5, cv.c("glass", 4))
    cv.set(7, 5, cv.c("glass", 5))
    cv.set(8, 5, cv.c("glass", 6))
    cv.set(9, 5, cv.c("glass", 2))
    cv.set(10, 5, cv.c("steel", 3))

    cv.set(6, 6, cv.c("steel", 5))
    cv.set(7, 6, cv.c("glass", 3))
    cv.set(8, 6, cv.c("glass", 2))
    cv.set(9, 6, cv.c("steel", 3))

    cv.set(7, 7, cv.c("steel", 4))    # bottom silver finial
    cv.set(8, 7, cv.c("steel", 2))

    # Counter Left: Ornate Silver Candlestick Pair/Candelabrum (x=2..4, y=11..17)
    cv.set(2, 11, cv.c("orange", 5))  # left flame
    cv.set(4, 11, cv.c("cha", 7))     # right flame
    cv.set(2, 12, cv.c("cream", 5))   # wax taper
    cv.set(4, 12, cv.c("cream", 4))
    cv.set(2, 13, cv.c("white", 6))   # silver candle cups & cross-arm
    cv.set(3, 13, cv.c("steel", 5))
    cv.set(4, 13, cv.c("steel", 4))
    cv.set(3, 14, cv.c("white", 5))   # silver baluster stem
    cv.set(3, 15, cv.c("steel", 4))
    cv.set(2, 16, cv.c("white", 5))   # flared silver base
    cv.set(3, 16, cv.c("steel", 5))
    cv.set(4, 16, cv.c("steel", 3))
    cv.hline(2, 4, 17, cv.c("darkwood", 1))

    # Counter Center: Leather-Bound Occult Grimoire with Brass Clasps (x=5..9, y=12..17)
    cv.hline(6, 9, 12, cv.c("cha", 6))       # top gilt corner & leather edge
    cv.set(7, 12, cv.c("maple", 3))
    cv.set(8, 12, cv.c("maple", 3))

    cv.set(5, 13, cv.c("maple", 4))          # raised spine rib
    cv.set(6, 13, cv.c("maple", 3))
    cv.set(7, 13, cv.c("cha", 7))            # embossed brass sigil on cover
    cv.set(8, 13, cv.c("maple", 2))
    cv.set(9, 13, cv.c("cream", 4))          # fore-edge parchment pages

    cv.set(5, 14, cv.c("brick", 4))
    cv.set(6, 14, cv.c("cha", 6))            # sigil cross-stroke
    cv.set(7, 14, cv.c("maple", 3))
    cv.set(8, 14, cv.c("cha", 6))            # brass fore-edge clasp
    cv.set(9, 14, cv.c("cream", 5))

    cv.set(5, 15, cv.c("maple", 3))
    cv.set(6, 15, cv.c("maple", 2))
    cv.set(7, 15, cv.c("maple", 2))
    cv.set(8, 15, cv.c("cream", 5))          # thick cream page block
    cv.set(9, 15, cv.c("cream", 3))

    cv.set(5, 16, cv.c("cha", 6))            # lower brass corner mount
    cv.set(6, 16, cv.c("cream", 5))
    cv.set(7, 16, cv.c("cream", 4))
    cv.set(8, 16, cv.c("red", 3))            # crimson bookmark ribbon tail
    cv.hline(5, 9, 17, cv.c("darkwood", 1))

    # Counter Right: Antique Chased Brass Goblet (x=11..13, y=12..17)
    cv.set(11, 12, cv.c("cha", 7))    # NW sunlit brass rim
    cv.set(12, 12, cv.c("maple", 2))  # dark ruby wine inside cup
    cv.set(13, 12, cv.c("cha", 5))
    cv.set(11, 13, cv.c("cha", 6))    # chased goblet bowl
    cv.set(12, 13, cv.c("orange", 4))
    cv.set(13, 13, cv.c("cha", 4))
    cv.set(11, 14, cv.c("cha", 5))
    cv.set(12, 14, cv.c("cha", 5))
    cv.set(13, 14, cv.c("cha", 3))
    cv.set(12, 15, cv.c("cha", 6))    # turned stem knop
    cv.set(11, 16, cv.c("cha", 6))    # goblet foot
    cv.set(12, 16, cv.c("cha", 5))
    cv.set(13, 16, cv.c("cha", 3))
    cv.hline(11, 13, 17, cv.c("darkwood", 1))

    return cv.im


def build_ov_candles(pal: LoadedPalette) -> Image.Image:
    """9. gm-stall2-ov-candles.png (16x32):
    Hanging antique brass lantern + dipped tapers under eave (y=1..8),
    warm flickering tallow candle clusters & wax-sealed scrolls on counter (y=11..17).
    """
    cv = Canvas(16, 32, pal)

    # Eave Left: Hanging Hexagonal Antique Brass Lantern (x=3..7, y=1..8)
    cv.set(5, 1, cv.c("kuro", 3))     # iron suspension chain
    cv.set(4, 2, cv.c("cha", 6))      # sloped brass lantern roof
    cv.set(5, 2, cv.c("cha", 7))
    cv.set(6, 2, cv.c("cha", 4))
    cv.hline(3, 7, 3, cv.c("kuro", 2))  # upper lantern cornice
    cv.set(3, 3, cv.c("cha", 5))

    # Glowing amber-gold glass body (y=4..6)
    cv.set(3, 4, cv.c("cha", 5))
    cv.set(4, 4, cv.c("orange", 5))
    cv.set(5, 4, cv.c("white", 6))    # bright flame heart
    cv.set(6, 4, cv.c("orange", 4))
    cv.set(7, 4, cv.c("kuro", 2))

    cv.set(3, 5, cv.c("cha", 4))
    cv.set(4, 5, cv.c("cha", 7))
    cv.set(5, 5, cv.c("orange", 5))
    cv.set(6, 5, cv.c("orange", 3))
    cv.set(7, 5, cv.c("kuro", 2))

    cv.set(4, 6, cv.c("cha", 5))
    cv.set(5, 6, cv.c("orange", 4))
    cv.set(6, 6, cv.c("cha", 3))
    cv.set(4, 7, cv.c("kuro", 3))     # lower brass/iron pan
    cv.set(5, 7, cv.c("cha", 5))
    cv.set(6, 7, cv.c("kuro", 2))
    cv.set(5, 8, cv.c("kuro", 2))     # drop finial

    # Eave Right: Pair of hanging dipped tallow tapers on cord (x=10..12, y=1..6)
    cv.hline(10, 12, 1, cv.c("steel", 3))
    cv.set(10, 2, cv.c("cha", 4))
    cv.set(12, 2, cv.c("cha", 4))
    for y in (3, 4, 5):
        cv.set(10, y, cv.c("cream", 5 if y == 3 else 4))
        cv.set(12, y, cv.c("cream", 4 if y < 5 else 3))
    cv.set(10, 6, cv.c("cream", 3))

    # Counter Left-Center: Flickering Tallow Pillar Candle Cluster on Iron Dish (x=2..8, y=11..17)
    # Tall central tallow pillar (x=4..5, flame y=11, wax y=12..15)
    cv.set(5, 11, cv.c("white", 6))   # bright flickering tip
    cv.set(4, 11, cv.c("orange", 5))  # warm flicker tongue
    cv.set(4, 12, cv.c("cream", 6))
    cv.set(5, 12, cv.c("cha", 7))
    cv.set(4, 13, cv.c("cream", 5))
    cv.set(5, 13, cv.c("cream", 4))
    cv.set(4, 14, cv.c("cream", 5))
    cv.set(5, 14, cv.c("cream", 3))
    cv.set(4, 15, cv.c("cream", 4))
    cv.set(5, 15, cv.c("cream", 3))

    # Left medium candle (x=2..3, flame y=12, wax y=13..15)
    cv.set(3, 12, cv.c("orange", 5))
    cv.set(2, 13, cv.c("cream", 5))
    cv.set(3, 13, cv.c("cha", 7))
    cv.set(2, 14, cv.c("cream", 4))
    cv.set(3, 14, cv.c("cream", 3))
    cv.set(2, 15, cv.c("cream", 4))
    cv.set(3, 15, cv.c("cream", 2))

    # Right short thick candle stub (x=6..7, flame y=13, wax y=14..15)
    cv.set(7, 13, cv.c("orange", 5))
    cv.set(6, 14, cv.c("cha", 7))
    cv.set(7, 14, cv.c("cream", 5))
    cv.set(6, 15, cv.c("cream", 4))
    cv.set(7, 15, cv.c("cream", 3))

    # Wrought-iron drip pan with pooled melted wax (x=2..8, y=16) + contact shadow (y=17)
    cv.set(2, 16, cv.c("kuro", 4))
    cv.set(3, 16, cv.c("cream", 4))   # dripped wax pool
    cv.set(4, 16, cv.c("kuro", 3))
    cv.set(5, 16, cv.c("cream", 3))
    cv.set(6, 16, cv.c("kuro", 3))
    cv.set(7, 16, cv.c("kuro", 2))
    cv.set(8, 16, cv.c("kuro", 2))
    cv.hline(2, 8, 17, cv.c("darkwood", 1))

    # Counter Right: Rolled Parchment Scrolls with Crimson Blood-Wax Seals (x=9..13, y=13..17)
    # Top rolled scroll (x=10..13, y=13..14)
    cv.set(10, 13, cv.c("cream", 6))
    cv.set(11, 13, cv.c("cream", 5))
    cv.set(12, 13, cv.c("red", 3))    # round crimson wax seal!
    cv.set(13, 13, cv.c("cream", 4))

    cv.set(9, 14, cv.c("cream", 5))
    cv.set(10, 14, cv.c("wood", 2))   # spiral scroll end hole
    cv.set(11, 14, cv.c("cream", 4))
    cv.set(12, 14, cv.c("maple", 3))  # hanging crimson seal ribbon
    cv.set(13, 14, cv.c("cream", 3))

    # Bottom pair of scrolls (x=9..13, y=15..16)
    cv.set(9, 15, cv.c("cream", 5))
    cv.set(10, 15, cv.c("cream", 4))
    cv.set(11, 15, cv.c("red", 3))    # second crimson wax seal
    cv.set(12, 15, cv.c("cream", 4))
    cv.set(13, 15, cv.c("kinari", 3))

    cv.set(9, 16, cv.c("wood", 2))
    cv.set(10, 16, cv.c("kinari", 3))
    cv.set(11, 16, cv.c("maple", 2))
    cv.set(12, 16, cv.c("wood", 2))
    cv.set(13, 16, cv.c("kinari", 2))
    cv.hline(9, 13, 17, cv.c("darkwood", 1))

    return cv.im


def build_ov_silver(pal: LoadedPalette) -> Image.Image:
    """10. gm-stall2-ov-silver.png (16x32):
    Draped heavy wrought-iron chain & silver hunter charm under eave (y=1..6),
    silver hunter daggers, sharpened oak stakes & holy water flask on counter (y=11..17).
    """
    cv = Canvas(16, 32, pal)

    # Eave Zone: Draped Wrought-Iron Chain Catenary + Silver Pendant Charm (x=2..13, y=1..6)
    cv.set(2, 1, cv.c("steel", 4))
    cv.set(13, 1, cv.c("steel", 3))
    cv.set(3, 2, cv.c("steel", 5))
    cv.set(4, 2, cv.c("kuro", 3))
    cv.set(11, 2, cv.c("kuro", 3))
    cv.set(12, 2, cv.c("steel", 4))

    cv.set(5, 3, cv.c("steel", 5))
    cv.set(6, 3, cv.c("kuro", 3))
    cv.set(9, 3, cv.c("steel", 4))
    cv.set(10, 3, cv.c("kuro", 2))

    cv.set(7, 4, cv.c("steel", 5))
    cv.set(8, 4, cv.c("steel", 4))
    # Gleaming silver cross/crescent ward hanging from chain nadir (x=7..8, y=5..6)
    cv.set(7, 5, cv.c("white", 6))
    cv.set(8, 5, cv.c("coolwhite", 4))
    cv.set(7, 6, cv.c("steel", 5))

    # Counter Left: Pair of Silver Hunter Daggers on Crimson Velvet Cloth (x=2..6, y=11..17)
    # Dark crimson display cloth pad (x=2..6, y=14..16)
    cv.rect(2, 14, 6, 16, cv.c("maple", 1))
    cv.hline(2, 6, 16, cv.c("maple", 2))
    # Dagger 1 (left upright/tilted silver hunter dagger at x=2..4, y=11..16)
    cv.set(3, 11, cv.c("cha", 6))     # antique brass pommel
    cv.set(3, 12, cv.c("wood", 3))    # leather grip
    cv.set(2, 13, cv.c("steel", 5))   # silver crossguard left
    cv.set(3, 13, cv.c("white", 6))   # silver crossguard center
    cv.set(4, 13, cv.c("steel", 4))   # silver crossguard right
    cv.set(3, 14, cv.c("white", 6))   # gleaming silver blade upper
    cv.set(3, 15, cv.c("coolwhite", 5))  # silver blade mid
    cv.set(3, 16, cv.c("steel", 5))   # razor tip on crimson velvet
    # Dagger 2 (shorter silver stiletto separated at x=5..6, y=12..16)
    cv.set(5, 12, cv.c("cha", 5))     # stiletto pommel
    cv.set(5, 13, cv.c("steel", 5))   # stiletto guard
    cv.set(6, 13, cv.c("steel", 3))
    cv.set(5, 14, cv.c("white", 6))   # stiletto silver blade
    cv.set(5, 15, cv.c("coolwhite", 4))
    cv.hline(2, 6, 17, cv.c("darkwood", 1))

    # Counter Center: Bundled Sharpened Ash/Oak Hunter Stakes (x=7..9, y=12..17)
    cv.set(8, 12, cv.c("cedar", 6))   # sharp pale wood point 1
    cv.set(7, 13, cv.c("cedar", 5))   # sharp wood point 2
    cv.set(8, 13, cv.c("cha", 6))
    cv.set(9, 13, cv.c("cedar", 4))   # sharp wood point 3
    cv.set(7, 14, cv.c("cha", 5))
    cv.set(8, 14, cv.c("wood", 2))    # dark leather binding strap
    cv.set(9, 14, cv.c("wood", 2))
    cv.set(7, 15, cv.c("wood", 2))    # binding wrap
    cv.set(8, 15, cv.c("cha", 5))
    cv.set(9, 15, cv.c("cha", 4))
    cv.set(7, 16, cv.c("cha", 5))
    cv.set(8, 16, cv.c("cha", 4))
    cv.set(9, 16, cv.c("cha", 3))
    cv.hline(7, 9, 17, cv.c("darkwood", 1))

    # Counter Right: Silver-Filigree Holy Water Flask (x=10..13, y=11..17)
    cv.set(11, 11, cv.c("white", 6))  # silver cross stopper top
    cv.set(10, 12, cv.c("steel", 5))  # cross horizontal arms
    cv.set(11, 12, cv.c("white", 6))
    cv.set(12, 12, cv.c("steel", 4))
    cv.set(11, 13, cv.c("steel", 5))  # silver collar neck
    cv.set(12, 13, cv.c("glass", 5))
    # Luminous blessed holy water inside silver-ribbed crystal bulb (y=14..16)
    cv.set(10, 14, cv.c("white", 6))  # specular glass highlight
    cv.set(11, 14, cv.c("glass", 6))  # radiant pale aqua-silver water
    cv.set(12, 14, cv.c("glass", 4))
    cv.set(13, 14, cv.c("steel", 4))  # silver cage rib

    cv.set(10, 15, cv.c("steel", 5))  # silver filigree band
    cv.set(11, 15, cv.c("glass", 5))
    cv.set(12, 15, cv.c("glass", 3))
    cv.set(13, 15, cv.c("steel", 3))

    cv.set(11, 16, cv.c("steel", 5))  # silver base mount
    cv.set(12, 16, cv.c("steel", 3))
    cv.hline(10, 13, 17, cv.c("darkwood", 1))

    return cv.im


# =============================================================================
# 4. LOWER COURTYARD SNAP (gm-stall2-seat-stone.png) — 32x32
#    Carved Gothic grey-stone village bench + wrought-iron street candelabrum
# =============================================================================

def build_seat_stone(pal: LoadedPalette) -> Image.Image:
    """11. gm-stall2-seat-stone.png (32x32):
    Carved Gothic grey-stone village bench (x=2..21, y=11..28) + tall wrought-iron
    street candelabrum lantern (x=22..29, y=2..28) + grounded contact shadow.
    """
    cv = Canvas(32, 32, pal)

    # -------------------------------------------------------------------------
    # A. Grounded Contact Shadow Footprint (non-black, low dark0 ratio)
    # -------------------------------------------------------------------------
    cv.hline(2, 21, 28, cv.c("asphalt", 0))
    cv.hline(3, 20, 27, cv.c("pavement", 0))
    cv.hline(7, 16, 26, cv.c("asphalt", 1))
    cv.rect(22, 26, 29, 28, cv.c("pavement", 0))
    cv.hline(23, 28, 28, cv.c("asphalt", 0))

    # -------------------------------------------------------------------------
    # B. Carved Gothic Grey-Stone Village Bench (x=2..21, y=11..27)
    # -------------------------------------------------------------------------
    # Low carved Gothic trefoil stone cresting / back-rail (x=3..20, y=11..13)
    # Corner gothic stone finials at x=3..4 and x=19..20
    cv.set(3, 11, cv.c("stone", 6))
    cv.set(4, 11, cv.c("stone", 4))
    cv.set(11, 11, cv.c("stone", 5))  # center gothic gable finial
    cv.set(12, 11, cv.c("stone", 4))
    cv.set(19, 11, cv.c("stone", 5))
    cv.set(20, 11, cv.c("stone", 3))

    for x in range(3, 21):
        # Pierced trefoil notches along back stone parapet
        is_notch = x in (6, 9, 14, 17)
        cv.set(x, 12, cv.c("stone", 3) if is_notch else cv.c("stone", 5))
        cv.set(x, 13, cv.c("stone", 2) if is_notch else cv.c("stone", 4))
    cv.set(3, 12, cv.c("stone", 6))
    cv.set(20, 12, cv.c("stone", 3))
    cv.set(20, 13, cv.c("stone", 2))

    # 3/4 Horizontal Stone Slab Seat Plane (x=2..21, y=14..18)
    # y=14: NW moonlit back bevel of seat slab
    cv.hline(2, 21, 14, cv.c("stone", 5))
    cv.set(2, 14, cv.c("stone", 6))
    cv.set(3, 14, cv.c("stone", 6))
    cv.set(20, 14, cv.c("cha", 5))    # warm golden lantern light kissing right bench edge!
    cv.set(21, 14, cv.c("stone", 4))

    # y=15..17: Broad ashlar stone seat top with masonry joint at x=11 & subtle moss
    for y in range(15, 18):
        for x in range(2, 22):
            if x == 2:
                col = cv.c("stone", 5)
            elif x == 21:
                col = cv.c("stone", 3)
            elif x == 11:
                col = cv.c("stone", 2)  # chiselled center slab joint
            elif x == 12:
                col = cv.c("stone", 5)  # lit edge beside joint
            elif (x, y) in ((5, 16), (6, 17)):
                col = cv.c("moss", 2)   # subtle weathered courtyard moss speck
            elif x >= 18 and y <= 16:
                # Warm amber spill from adjacent candelabrum lantern
                col = cv.c("cedar", 4) if (x + y) % 2 == 0 else cv.c("stone", 4)
            else:
                col = cv.c("stone", 4) if (x + y) % 5 != 0 else cv.c("concrete", 4)
            cv.set(x, y, col)

    # y=18: Chiselled front bullnose stone lip
    for x in range(2, 22):
        if x in (2, 3, 12):
            cv.set(x, 18, cv.c("stone", 6))
        elif x == 11:
            cv.set(x, 18, cv.c("stone", 3))
        elif x >= 19:
            cv.set(x, 18, cv.c("cedar", 5) if x == 20 else cv.c("stone", 4))
        else:
            cv.set(x, 18, cv.c("stone", 5))

    # y=19: Deep overhang shadow under seat bullnose
    cv.hline(3, 20, 19, cv.c("stone", 1))
    cv.set(2, 19, cv.c("stone", 2))
    cv.set(21, 19, cv.c("pavement", 0))

    # y=20..22: Carved Gothic Blind-Arcade Stone Apron spanning between legs (x=7..16)
    for x in range(7, 17):
        arch_rib = x in (7, 10, 13, 16)
        cv.set(x, 20, cv.c("stone", 3) if arch_rib else cv.c("stone", 2))
        cv.set(x, 21, cv.c("stone", 3) if arch_rib else cv.c("stone", 1))
    # Pointed arch cusps under apron at y=22
    for x in (7, 8, 11, 12, 15, 16):
        cv.set(x, 22, cv.c("stone", 2) if x in (7, 11, 15) else cv.c("stone", 1))

    # Left Carved Gothic Stone Pier Leg (x=3..6, y=20..27; stepped plinth x=2..7 at y=26..27)
    for y in range(20, 26):
        cv.set(3, y, cv.c("stone", 4) if y < 24 else cv.c("stone", 3))
        cv.set(4, y, cv.c("stone", 3) if y != 22 else cv.c("stone", 2))  # recessed gothic flute
        cv.set(5, y, cv.c("stone", 2))
        cv.set(6, y, cv.c("stone", 1))
    cv.hline(2, 7, 26, cv.c("stone", 3))
    cv.set(2, 26, cv.c("stone", 4))
    cv.set(7, 26, cv.c("stone", 1))
    cv.hline(2, 7, 27, cv.c("stone", 2))
    cv.set(7, 27, cv.c("pavement", 0))

    # Right Carved Gothic Stone Pier Leg (x=17..20, y=20..27; stepped plinth x=16..21 at y=26..27)
    for y in range(20, 26):
        cv.set(17, y, cv.c("stone", 3) if y < 24 else cv.c("stone", 2))
        cv.set(18, y, cv.c("stone", 2) if y != 22 else cv.c("stone", 1))
        cv.set(19, y, cv.c("stone", 2))
        cv.set(20, y, cv.c("stone", 1))
    cv.hline(16, 21, 26, cv.c("stone", 2))
    cv.set(16, 26, cv.c("stone", 3))
    cv.set(21, 26, cv.c("stone", 1))
    cv.hline(16, 21, 27, cv.c("stone", 1))
    cv.set(16, 27, cv.c("stone", 2))

    # -------------------------------------------------------------------------
    # C. Wrought-Iron Street Candelabrum Lantern (x=22..30, y=2..27)
    # -------------------------------------------------------------------------
    # Stepped Stone & Cast-Iron Pedestal Base (x=23..28, y=23..27)
    cv.set(25, 23, cv.c("steel", 4))
    cv.set(26, 23, cv.c("kuro", 2))
    cv.hline(24, 27, 24, cv.c("kuro", 3))
    cv.set(24, 24, cv.c("steel", 4))
    cv.set(27, 24, cv.c("kuro", 1))
    cv.hline(23, 28, 25, cv.c("stone", 3))
    cv.set(23, 25, cv.c("stone", 4))
    cv.set(28, 25, cv.c("stone", 1))
    cv.hline(23, 28, 26, cv.c("stone", 2))
    cv.set(28, 26, cv.c("kuro", 1))
    cv.hline(23, 28, 27, cv.c("kuro", 2))

    # Fluted Wrought-Iron Lamp Post Column (x=25..26, y=10..22) with rings
    for y in range(10, 23):
        if y in (13, 18):
            # Cast-iron collar boss
            cv.set(24, y, cv.c("steel", 4))
            cv.set(25, y, cv.c("steel", 5))
            cv.set(26, y, cv.c("kuro", 3))
            cv.set(27, y, cv.c("kuro", 1))
        else:
            cv.set(25, y, cv.c("steel", 4) if y < 18 else cv.c("kuro", 4))
            cv.set(26, y, cv.c("kuro", 2))

    # Gothic S-Scroll Wrought-Iron Cross-Brackets + Twin Side Candle Cups (x=22..29, y=7..12)
    # Left iron scroll arm & flickering side candle (x=22..24, y=6..11)
    cv.set(22, 6, cv.c("orange", 5))  # side candle flame
    cv.set(22, 7, cv.c("cream", 5))   # tallow stub
    cv.set(22, 8, cv.c("cha", 6))     # brass drip saucer
    cv.set(23, 8, cv.c("steel", 4))
    cv.set(23, 9, cv.c("kuro", 3))    # iron scroll brace
    cv.set(24, 10, cv.c("steel", 3))
    cv.set(24, 11, cv.c("kuro", 2))

    # Right iron scroll arm & flickering side candle (x=27..29, y=6..11)
    cv.set(29, 6, cv.c("orange", 5))  # right side candle flame
    cv.set(29, 7, cv.c("cream", 4))
    cv.set(29, 8, cv.c("cha", 5))
    cv.set(28, 8, cv.c("kuro", 3))
    cv.set(28, 9, cv.c("kuro", 2))
    cv.set(27, 10, cv.c("kuro", 2))
    cv.set(27, 11, cv.c("kuro", 1))

    # Central Hexagonal Gothic Lantern Head & Spire Finial (x=23..28, y=2..9)
    cv.set(25, 2, cv.c("white", 5))   # pointed gothic iron spire tip
    cv.set(26, 2, cv.c("steel", 3))
    cv.set(24, 3, cv.c("steel", 4))   # sloped iron hood
    cv.set(25, 3, cv.c("steel", 5))
    cv.set(26, 3, cv.c("kuro", 3))
    cv.set(27, 3, cv.c("kuro", 2))
    cv.hline(23, 28, 4, cv.c("kuro", 3))
    cv.set(23, 4, cv.c("steel", 5))

    # Warm glowing golden-amber lantern cage (y=5..8)
    cv.set(24, 5, cv.c("orange", 5))
    cv.set(25, 5, cv.c("white", 6))   # bright lantern flame core
    cv.set(26, 5, cv.c("cha", 7))
    cv.set(27, 5, cv.c("kuro", 2))

    cv.set(24, 6, cv.c("cha", 7))
    cv.set(25, 6, cv.c("orange", 5))
    cv.set(26, 6, cv.c("orange", 4))
    cv.set(27, 6, cv.c("kuro", 2))

    cv.set(24, 7, cv.c("orange", 4))
    cv.set(25, 7, cv.c("orange", 4))
    cv.set(26, 7, cv.c("cha", 5))
    cv.set(27, 7, cv.c("kuro", 2))

    cv.hline(24, 27, 8, cv.c("kuro", 3))
    cv.set(24, 8, cv.c("steel", 4))
    cv.set(25, 9, cv.c("steel", 4))
    cv.set(26, 9, cv.c("kuro", 2))

    return cv.im


# =============================================================================
# 5. MECHANICAL VERIFICATION GATES (raises ValueError on any failure)
# =============================================================================

def verify_seams(
    roof_l: Image.Image,
    roof_m: Image.Image,
    roof_r: Image.Image,
    bay_l: Image.Image,
    bay_m: Image.Image,
    bay_r: Image.Image,
) -> dict[str, int]:
    rl = np.asarray(roof_l)
    rm = np.asarray(roof_m)
    rr = np.asarray(roof_r)
    bl = np.asarray(bay_l)
    bm = np.asarray(bay_m)
    br = np.asarray(bay_r)

    h_pairs = [
        ("roof-l[15]==roof-m[0]", rl[:, 15, :], rm[:, 0, :]),
        ("roof-m[15]==roof-m[0]", rm[:, 15, :], rm[:, 0, :]),
        ("roof-m[15]==roof-r[0]", rm[:, 15, :], rr[:, 0, :]),
        ("bay-l[15]==bay-m[0]", bl[:, 15, :], bm[:, 0, :]),
        ("bay-m[15]==bay-m[0]", bm[:, 15, :], bm[:, 0, :]),
        ("bay-m[15]==bay-r[0]", bm[:, 15, :], br[:, 0, :]),
    ]
    v_pairs = [
        ("roof-l[y=15]->bay-l[y=0]", rl[15, :, 3], bl[0, :, 3]),
        ("roof-m[y=15]->bay-m[y=0]", rm[15, :, 3], bm[0, :, 3]),
        ("roof-r[y=15]->bay-r[y=0]", rr[15, :, 3], br[0, :, 3]),
    ]

    h_rgb_diffs = 0
    h_alpha_diffs = 0
    for label, col_a, col_b in h_pairs:
        a_diff = int(((col_a[:, 3] == 255) != (col_b[:, 3] == 255)).sum())
        rgb_diff = int((col_a != col_b).any(axis=1).sum())
        h_alpha_diffs += a_diff
        h_rgb_diffs += rgb_diff
        print(f"  SEAM {label:<24} alphaDiff={a_diff} rgbRowDiff={rgb_diff}")
        if a_diff != 0 or rgb_diff != 0:
            raise ValueError(f"Horizontal seam failure on {label}: alphaDiff={a_diff}, rgbRowDiff={rgb_diff}")

    v_alpha_diffs = 0
    for label, row_a, row_b in v_pairs:
        va_diff = int(((row_a == 255) != (row_b == 255)).sum())
        v_alpha_diffs += va_diff
        print(f"  VJOIN {label:<23} alphaDiff={va_diff}")
        if va_diff != 0:
            raise ValueError(f"Vertical alpha mismatch on {label}: alphaDiff={va_diff}")

    return {
        "horizontalAlphaDiffs": h_alpha_diffs,
        "horizontalRgbDiffs": h_rgb_diffs,
        "verticalAlphaDiffs": v_alpha_diffs,
    }


def verify_overlay_contract(name: str, im: Image.Image) -> float:
    if im.size != (16, 32):
        raise ValueError(f"{name}: expected (16, 32), got {im.size}")

    arr = np.asarray(im)
    alpha = arr[:, :, 3]
    total_px = 16 * 32
    trans_px = int((alpha == 0).sum())
    trans_ratio = trans_px / total_px

    if trans_ratio < 0.45:
        raise ValueError(f"{name}: transparent ratio {trans_ratio:.3f} < 0.45 minimum")

    # Keep x=0..1 and x=14..15 empty so overlays sit cleanly inside corner pillars on bay-l/bay-r too
    if int((alpha[:, 0] != 0).sum()) != 0 or int((alpha[:, 15] != 0).sum()) != 0:
        raise ValueError(f"{name}: pixels found on outer seam columns x=0 or x=15")

    # Ensure all opaque pixels belong strictly to eave zone (y=0..8) or counter zone (y=11..18)
    for y in range(32):
        row_opaque = int((alpha[y, :] == 255).sum())
        if row_opaque > 0 and not (0 <= y <= 8 or 11 <= y <= 18):
            raise ValueError(f"{name}: opaque pixels at y={y} outside eave (0..8) and counter (11..18)")

    # Keep y=18 counter front bullnose unobstructed
    if int((alpha[18, :] != 0).sum()) != 0:
        raise ValueError(f"{name}: pixels at y=18 occlude carved front counter lip")

    return trans_ratio


# =============================================================================
# 6. 4X COMPOSITE PREVIEW (preview_4x.png)
# =============================================================================

def build_preview_4x(
    pal: LoadedPalette,
    roof_l: Image.Image,
    roof_m: Image.Image,
    roof_r: Image.Image,
    bay_l: Image.Image,
    bay_m: Image.Image,
    bay_r: Image.Image,
    overlays: list[tuple[str, Image.Image]],
    seat_stone: Image.Image,
    out_path: Path,
) -> None:
    """Render 4x nearest-neighbor composite showing:
      - Top Left: 4x3 assembled Gothic stall (64x48) WITH all 4 overlays on dark neutral flagstone
      - Top Right: 32x32 Gothic stone bench + candelabrum lantern beside the stall
      - Bottom Left: Bare 4x3 structural stall (64x48) showing continuous counter & gothic arches
      - Bottom Right: Raw 4 transparent overlays + raw 32x32 gothic stone bench on 2-tone dark checker
    """
    cw, ch = 196, 112
    ground_a = rgba(pal.ramps["asphalt"][1])
    ground_b = rgba(pal.ramps["pavement"][1])
    grout = rgba(pal.ramps["asphalt"][0])

    canvas = Image.new("RGBA", (cw, ch), ground_a)
    px = canvas.load()

    # Subtle dark gothic courtyard flagstone pattern on top scene (y=0..56) and bottom-left (y=57..111, x=0..73)
    for y in range(ch):
        for x in range(cw):
            in_checker = (y >= 58 and x >= 74)
            if in_checker:
                c1 = rgba(pal.ramps["asphalt"][2])
                c2 = rgba(pal.ramps["asphalt"][1])
                px[x, y] = c1 if ((x // 3 + y // 3) % 2 == 0) else c2
            else:
                offset = 6 if ((y // 8) % 2 == 1) else 0
                if y % 8 == 0 or (x + offset) % 12 == 0:
                    px[x, y] = grout
                elif (x * 5 + y * 3) % 13 == 0:
                    px[x, y] = ground_b
                else:
                    px[x, y] = ground_a

    # Divider lines
    draw = ImageDraw.Draw(canvas)
    div_col = rgba(pal.ramps["kuro"][3])
    draw.line([(0, 57), (cw - 1, 57)], fill=div_col)
    draw.line([(73, 58), (73, ch - 1)], fill=div_col)

    roof_tiles = [roof_l, roof_m, roof_m, roof_r]
    bay_tiles = [bay_l, bay_m, bay_m, bay_r]

    # 1. Top-Left (x=5..68, y=5..52): 4x3 Assembled Stall WITH all 4 Overlays
    for i, rt in enumerate(roof_tiles):
        canvas.alpha_composite(rt, (5 + i * 16, 5))
    for i, bt in enumerate(bay_tiles):
        canvas.alpha_composite(bt, (5 + i * 16, 21))
        canvas.alpha_composite(overlays[i][1], (5 + i * 16, 21))

    # 2. Top-Mid/Right (x=80..111, y=21..52) & (x=122..185): Courtyard Bench + Second angle spacing
    canvas.alpha_composite(seat_stone, (80, 21))
    # Also show 2-bay compact stall [L, R] with relics & candles at top-far-right (x=124..155, y=5..52) + bench
    canvas.alpha_composite(roof_l, (124, 5))
    canvas.alpha_composite(roof_r, (140, 5))
    canvas.alpha_composite(bay_l, (124, 21))
    canvas.alpha_composite(bay_r, (140, 21))
    canvas.alpha_composite(overlays[1][1], (124, 21))
    canvas.alpha_composite(overlays[2][1], (140, 21))
    canvas.alpha_composite(seat_stone, (158, 21))

    # 3. Bottom-Left (x=5..68, y=61..108): Bare 4x3 structural stall (proving clean seams & gothic arches)
    for i, rt in enumerate(roof_tiles):
        canvas.alpha_composite(rt, (5 + i * 16, 61))
    for i, bt in enumerate(bay_tiles):
        canvas.alpha_composite(bt, (5 + i * 16, 77))

    # 4. Bottom-Right (x=78..191, y=69..104): Raw transparent overlays + raw 32x32 seat_stone on checker
    for i, (_, ov_im) in enumerate(overlays):
        canvas.alpha_composite(ov_im, (78 + i * 19, 73))
    canvas.alpha_composite(seat_stone, (157, 73))

    up4 = canvas.resize((cw * 4, ch * 4), resample=Image.Resampling.NEAREST)
    up4.save(out_path)


def main() -> None:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    pal = load_palette(PALETTE_PATH)

    roof_l, roof_m, roof_r = build_roof_parts(pal)
    bay_l, bay_m, bay_r = build_bay_parts(pal)

    overlays: list[tuple[str, Image.Image]] = [
        ("gm-stall2-ov-herbs.png", build_ov_herbs(pal)),
        ("gm-stall2-ov-relics.png", build_ov_relics(pal)),
        ("gm-stall2-ov-candles.png", build_ov_candles(pal)),
        ("gm-stall2-ov-silver.png", build_ov_silver(pal)),
    ]
    seat_stone = build_seat_stone(pal)

    if seat_stone.size != (32, 32):
        raise ValueError(f"gm-stall2-seat-stone.png size mismatch: {seat_stone.size}")

    all_parts: list[tuple[str, Image.Image]] = [
        ("gm-stall2-roof-l.png", roof_l),
        ("gm-stall2-roof-m.png", roof_m),
        ("gm-stall2-roof-r.png", roof_r),
        ("gm-stall2-bay-l.png", bay_l),
        ("gm-stall2-bay-m.png", bay_m),
        ("gm-stall2-bay-r.png", bay_r),
        *overlays,
        ("gm-stall2-seat-stone.png", seat_stone),
    ]

    if len(all_parts) != 11:
        raise ValueError(f"Expected 11 parts, got {len(all_parts)}")

    print(f"Loaded palette: {pal.name} ({len(pal.allowed_rgb)} locked RGB colors)")

    reports: list[tuple[str, PartVerifyReport, str, float]] = []
    for fname, im in all_parts:
        out_p = PARTS_DIR / fname
        im.save(out_p)
        rep = verify_part_image(out_p, pal)
        sha = pixel_sha256(im)[:12]
        total_px = rep.width * rep.height
        trans_pct = 100.0 * (total_px - rep.opaque_pixels) / total_px
        print(
            f"  PART {fname:<26} | {rep.width:2d}x{rep.height:<2d} | ok={str(rep.ok):5s} | "
            f"opaque={rep.opaque_pixels:3d} ({100.0 - trans_pct:5.1f}%) trans={trans_pct:5.1f}% | "
            f"cols={rep.unique_colors:2d} | pv={rep.palette_violations} av={rep.alpha_violations} "
            f"pb={rep.pure_black_pixels} dark0={rep.interior_dark0_ratio:.3f} | sha={sha}"
        )
        if (
            not rep.ok
            or rep.palette_violations != 0
            or rep.alpha_violations != 0
            or rep.pure_black_pixels != 0
        ):
            raise ValueError(f"Mechanical gate failed for {fname}: {rep.errors}")
        reports.append((fname, rep, sha, trans_pct))

    for fname, ov_im in overlays:
        tr = verify_overlay_contract(fname, ov_im)
        print(f"  OV_CHECK {fname:<22} | transparent={tr * 100.0:5.1f}% (>=45.0%) | zones=eave(0..8)+counter(11..17)")

    seams = verify_seams(roof_l, roof_m, roof_r, bay_l, bay_m, bay_r)

    preview_path = OUT_DIR / "preview_4x.png"
    build_preview_4x(
        pal,
        roof_l,
        roof_m,
        roof_r,
        bay_l,
        bay_m,
        bay_r,
        overlays,
        seat_stone,
        preview_path,
    )
    print(f"Saved 4x preview: {preview_path} ({preview_path.stat().st_size} bytes)")
    print(f"ALL 11 PARTS + SEAMS PASS: {seams}")


if __name__ == "__main__":
    main()
