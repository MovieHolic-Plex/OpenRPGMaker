#!/usr/bin/env python3
"""Generate 6 structural `lower` modular parts for `bd-market2-*` (2-Layer Fantasy Timber Market Stall Kit).

Parts generated (locked palette `farm-valley.json`, pv=0, av=0, pure_black=0):
  1. parts/bd-market2-roof-l.png (16x16)
  2. parts/bd-market2-roof-m.png (16x16)
  3. parts/bd-market2-roof-r.png (16x16)
  4. parts/bd-market2-bay-l.png  (16x32)
  5. parts/bd-market2-bay-m.png  (16x32)
  6. parts/bd-market2-bay-r.png  (16x32)

Also composites `preview_a_4x.png` (4x3 tiles = 64x48 -> 256x192 @ 4x) over cobble/earth (76, 68, 58, 255)
and verifies zero horizontal/vertical seam mismatches (`alphaMismatches=0`, exact RGB seam continuity).
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-ebddb79b-1cf492a9db981dab")
sys.path.insert(0, str(REPO_ROOT / "harness" / "building-gen"))

from building_gen.palette import LoadedPalette, load_palette, pixel_sha256, verify_part_image  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness" / "building-gen" / "palettes" / "farm-valley.json"
OUT_DIR = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "1215d1df389046c18c14329ef8e6783cda7be00ee4378020db0a7caae29fa63b/"
    "antigravity-acp/brain/c68b3411-c74f-4228-9fc4-72252a106bff/"
    "scratch/wave2b_draw/bd_market2"
)
PARTS_DIR = OUT_DIR / "parts"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


def rgba(rgb: tuple[int, int, int]) -> RGBA:
    return (int(rgb[0]), int(rgb[1]), int(rgb[2]), 255)


def stripe_spec(x: int) -> tuple[str, int]:
    """Map tile column x (0..15) to 4px alternating Red & Warm-Cream stripes.

    Layout across 16px tile:
      x = 14, 15, 0, 1 -> Warm-Cream stripe (pos 0, 1, 2, 3)
      x = 2, 3, 4, 5   -> Red stripe        (pos 0, 1, 2, 3)
      x = 6, 7, 8, 9   -> Warm-Cream stripe (pos 0, 1, 2, 3)
      x = 10, 11, 12,13-> Red stripe        (pos 0, 1, 2, 3)

    Because pos=1 (x=15) and pos=2 (x=0) share the center cloth tone at every row,
    roof-l[:,15] == roof-m[:,0] == roof-m[:,15] == roof-r[:,0] with 0 RGB diff,
    and an assembled 4-tile stall [L, M, M, R] forms 15 full 4px stripes (8 Red, 7 Cream)
    framed symmetrically by 1px vertical oak eave battens at x=1 (L) and x=14 (R).
    """
    shifted = (x + 2) % 8
    if shifted < 4:
        return ("cream", shifted)
    return ("red", shifted - 4)


def awning_pixel(pal: LoadedPalette, x: int, y: int, *, shade_step: int = 0) -> RGBA:
    """Return RGBA for one pixel of the repeating striped canvas roof + ridge pole + scalloped valance."""
    R = pal.ramps
    cha = R["cha"]
    red = R["red"]
    maple = R["maple"]
    yellow = R["yellow"]
    straw = R["straw"]
    kinari = R["kinari"]
    darkwood = R["darkwood"]

    if y in (0, 1):
        return TRANSPARENT

    kind, pos = stripe_spec(x)
    # Collapse pos 1 & 2 so center 2px of every 4px stripe match (guarantees col[15] == col[0])
    slot = 0 if pos == 0 else (3 if pos == 3 else 1)

    # y=2..3: Horizontal oak ridge pole with canvas tie-lashing ticks at stripe grooves (slot == 3)
    if y == 2:
        if shade_step > 0:
            cols = {0: cha[3], 1: cha[2], 3: cha[1]}
        else:
            cols = {0: cha[4], 1: cha[3], 3: cha[2]}
        return rgba(cols[slot])
    if y == 3:
        if shade_step > 0:
            cols = {0: cha[5], 1: cha[4], 3: cha[2]}
        else:
            cols = {0: cha[6], 1: cha[5], 3: cha[3]}
        return rgba(cols[slot])

    # y=4..12: Sloped 3/4 woven canvas awning (NW sunlight + upper tension crease + front-eave fold)
    if kind == "red":
        rows_red: dict[int, tuple[tuple[int, int, int], tuple[int, int, int], tuple[int, int, int]]] = {
            4: (maple[3], maple[2], maple[1]),   # tucked under ridge pole
            5: (red[4], red[3], maple[3]),       # upper sunlit pitch
            6: (red[5], red[4], red[2]),         # upper fabric tension crease highlight
            7: (red[4], red[3], maple[3]),       # mid woven canvas slope
            8: (red[4], maple[4], maple[2]),     # mid woven canvas body
            9: (red[4], maple[4], maple[2]),     # lower-mid slope
            10: (maple[4], maple[3], maple[2]),  # slight catenary trough before front bar
            11: (red[4], red[3], maple[3]),      # crisp front-eave bar highlight
            12: (maple[2], maple[1], red[0]),    # sharp eave fold crease above valance
        }
        sh_red: dict[int, tuple[tuple[int, int, int], tuple[int, int, int], tuple[int, int, int]]] = {
            4: (maple[2], maple[1], maple[0]),
            5: (red[3], maple[3], maple[2]),
            6: (red[4], red[3], maple[2]),
            7: (red[3], maple[3], maple[2]),
            8: (maple[4], maple[3], maple[1]),
            9: (maple[4], maple[3], maple[1]),
            10: (maple[3], maple[2], maple[1]),
            11: (red[3], maple[3], maple[2]),
            12: (maple[1], red[0], maple[0]),
        }
        if 4 <= y <= 12:
            trio = sh_red[y] if shade_step > 0 else rows_red[y]
            return rgba(trio[0] if slot == 0 else (trio[1] if slot == 1 else trio[2]))

        # y=13..15: Scalloped waving fabric valance + deep canopy shadow underneath
        if y == 13:
            trio = (maple[3], maple[2], maple[1]) if shade_step > 0 else (red[3], maple[4], maple[2])
            return rgba(trio[0] if slot == 0 else (trio[1] if slot == 1 else trio[2]))
        if y == 14:
            # Outer edges curve up into dark crimson hem; center 2px project bright scallop tongue
            if slot == 1:
                return rgba(maple[3] if shade_step > 0 else red[3])
            return rgba(maple[0] if shade_step > 0 else maple[1])
        if y == 15:
            # Center 2px form rounded scallop tip hem; outer 1px notches reveal deep under-shadow
            if slot == 1:
                return rgba(maple[0] if shade_step > 0 else maple[1])
            return rgba(darkwood[1])

    else:
        rows_cream: dict[int, tuple[tuple[int, int, int], tuple[int, int, int], tuple[int, int, int]]] = {
            4: (yellow[3], yellow[2], yellow[1]),
            5: (yellow[5], yellow[4], yellow[3]),
            6: (kinari[5], yellow[5], yellow[3]),  # upper fabric tension crease highlight
            7: (yellow[5], yellow[4], yellow[2]),
            8: (yellow[4], straw[5], yellow[2]),
            9: (yellow[5], yellow[4], straw[3]),
            10: (yellow[4], yellow[3], yellow[2]),
            11: (yellow[5], yellow[5], yellow[3]),  # crisp front-eave bar highlight
            12: (yellow[2], yellow[1], straw[1]),   # sharp eave fold crease above valance
        }
        sh_cream: dict[int, tuple[tuple[int, int, int], tuple[int, int, int], tuple[int, int, int]]] = {
            4: (yellow[2], yellow[1], straw[1]),
            5: (yellow[4], yellow[3], yellow[2]),
            6: (yellow[5], yellow[4], yellow[2]),
            7: (yellow[4], yellow[3], straw[2]),
            8: (straw[5], straw[4], straw[2]),
            9: (yellow[4], yellow[3], straw[2]),
            10: (yellow[3], yellow[2], straw[1]),
            11: (yellow[4], yellow[4], yellow[2]),
            12: (yellow[1], straw[1], straw[0]),
        }
        if 4 <= y <= 12:
            trio = sh_cream[y] if shade_step > 0 else rows_cream[y]
            return rgba(trio[0] if slot == 0 else (trio[1] if slot == 1 else trio[2]))

        if y == 13:
            trio = (yellow[3], straw[4], yellow[1]) if shade_step > 0 else (yellow[4], straw[5], yellow[2])
            return rgba(trio[0] if slot == 0 else (trio[1] if slot == 1 else trio[2]))
        if y == 14:
            if slot == 1:
                return rgba(yellow[3] if shade_step > 0 else yellow[4])
            return rgba(straw[1] if shade_step > 0 else yellow[1])
        if y == 15:
            if slot == 1:
                return rgba(straw[1] if shade_step > 0 else yellow[1])
            return rgba(darkwood[1])

    return TRANSPARENT


def make_roof_mid(pal: LoadedPalette) -> Image.Image:
    arr = np.zeros((16, 16, 4), dtype=np.uint8)
    for y in range(16):
        for x in range(16):
            arr[y, x] = awning_pixel(pal, x, y, shade_step=0)
    return Image.fromarray(arr, mode="RGBA")


def make_roof_left(pal: LoadedPalette) -> Image.Image:
    R = pal.ramps
    cha = R["cha"]
    steel = R["steel"]
    darkwood = R["darkwood"]

    arr = np.zeros((16, 16, 4), dtype=np.uint8)
    for y in range(16):
        arr[y, 0] = TRANSPARENT
        for x in range(2, 16):
            arr[y, x] = awning_pixel(pal, x, y, shade_step=0)

    # Strictly vertical left outer eave batten & wrought-iron ridge end-cap at x=1 (zero diagonal slant)
    arr[2, 1] = rgba(steel[1])
    arr[3, 1] = rgba(steel[2])
    arr[2, 2] = rgba(steel[2])
    arr[3, 2] = rgba(steel[4])  # iron rivet on left ridge pole end-cap
    for y in range(4, 12):
        # Sunlit NW oak side rafter framing the left vertical awning edge
        arr[y, 1] = rgba(cha[3] if y in (4, 10) else cha[4])
    arr[6, 1] = rgba(cha[5])
    arr[11, 1] = rgba(cha[5])
    arr[12, 1] = rgba(cha[2])
    arr[13, 1] = rgba(cha[2])
    arr[14, 1] = rgba(cha[1])
    arr[15, 1] = rgba(darkwood[1])
    return Image.fromarray(arr, mode="RGBA")


def make_roof_right(pal: LoadedPalette) -> Image.Image:
    R = pal.ramps
    cha = R["cha"]
    steel = R["steel"]
    darkwood = R["darkwood"]

    arr = np.zeros((16, 16, 4), dtype=np.uint8)
    for y in range(16):
        for x in range(0, 14):
            # Apply right-side SE shade roll-off on rightmost stripe (x=10..13), keeping x=0..9 matching roof-m
            shade = 1 if x >= 11 else 0
            arr[y, x] = awning_pixel(pal, x, y, shade_step=shade)
        arr[y, 15] = TRANSPARENT

    # Strictly vertical shaded right outer eave batten & wrought-iron ridge end-cap at x=14
    arr[2, 14] = rgba(steel[1])
    arr[3, 14] = rgba(steel[1])
    arr[2, 13] = rgba(steel[1])
    arr[3, 13] = rgba(steel[3])  # shaded right iron rivet
    for y in range(4, 12):
        arr[y, 14] = rgba(cha[1] if y in (4, 10) else cha[2])
    arr[6, 14] = rgba(cha[3])
    arr[11, 14] = rgba(cha[3])
    arr[12, 14] = rgba(cha[1])
    arr[13, 14] = rgba(cha[1])
    arr[14, 14] = rgba(cha[0])
    arr[15, 14] = rgba(darkwood[1])
    return Image.fromarray(arr, mode="RGBA")


def mid_bay_pixel(pal: LoadedPalette, x: int, y: int) -> RGBA:
    """Return RGBA for one pixel of the seamless middle structural oak bay (16x32)."""
    R = pal.ramps
    cha = R["cha"]
    orange = R["orange"]
    darkwood = R["darkwood"]
    soil = R["soil"]
    wood = R["wood"]
    floorwood = R["floorwood"]
    steel = R["steel"]

    _, pos = stripe_spec(x)
    slot = 0 if pos == 0 else (3 if pos == 3 else 1)

    # y=0..1: Canopy under-shadow right below scalloped valance
    if y == 0:
        return rgba(darkwood[1])
    if y == 1:
        return rgba(soil[0] if slot == 1 else darkwood[1])

    # y=2..13: Warm dark timber-back interior shadow so upper merchandise/NPC overlays POP cleanly
    if y == 2:
        return rgba(soil[0])
    if y == 3:
        return rgba(darkwood[2] if slot != 3 else soil[0])
    if 4 <= y <= 8:
        # Quiet recessed vertical back-wall planks in warm dark shadow (zero bright noise)
        if slot == 3:
            return rgba(soil[0])
        if slot == 0:
            return rgba(wood[1])
        return rgba(darkwood[2])
    if y == 9:
        # Subtle shadowed interior back-rail / cleat
        return rgba(wood[2] if slot != 3 else wood[1])
    if y == 10:
        return rgba(soil[0])
    if y in (11, 12):
        if slot == 3:
            return rgba(darkwood[2])
        return rgba(floorwood[0] if y == 11 else darkwood[3])
    if y == 13:
        return rgba(soil[0])

    # y=14..18: Warm light-oak horizontal plank counter top (3/4 top plane)
    if y == 14:
        # Back rim separating dark interior from sunlit counter boards
        return rgba(cha[3] if slot == 3 else cha[4])
    if y == 15:
        # Rear horizontal oak plank (staggered board joint at x=5 away from tile seam)
        if x == 5:
            return rgba(cha[4])
        return rgba(orange[4] if x in (2, 3, 9, 10) else cha[6])
    if y == 16:
        # Horizontal plank seam between rear and front counter boards
        return rgba(cha[5] if x not in (5, 11) else cha[4])
    if y == 17:
        # Sunlit front horizontal oak board (staggered board joint at x=11 away from tile seam)
        if x == 11:
            return rgba(cha[5])
        return rgba(orange[5] if x in (1, 2, 6, 7, 13) else cha[6])
    if y == 18:
        # Bright wooden front lip (NW sunlit bullnose counter edge)
        return rgba(cha[6] if x == 11 else cha[7])

    # y=19..28: Framed vertical oak planks + horizontal frame bar (y=23..24)
    if y == 19:
        # Crisp cast shadow directly beneath overhanging front counter lip
        return rgba(cha[1] if slot == 3 else cha[2])
    if y == 23:
        # Sunlit top bevel of horizontal oak ledger bar + wrought-iron strap bindings away from seams
        if x in (4, 12):
            return rgba(steel[3])
        return rgba(cha[5])
    if y == 24:
        if x in (4, 12):
            return rgba(steel[1])
        return rgba(cha[3])
    if y == 25:
        # 1px drop shadow cast by horizontal frame bar onto lower planks
        return rgba(cha[1] if slot == 3 else cha[3])
    if y == 28:
        # Bottom frame groove above timber sill
        return rgba(cha[1] if slot == 3 else cha[2])
    if y in (20, 21, 22, 26, 27):
        # 4px vertical oak tongue-and-groove planks (slot=1 at x=15 and x=0 -> seamless join)
        if slot == 0:
            return rgba(cha[5])
        if slot == 1:
            return rgba(cha[4])
        return rgba(cha[2])

    # y=29..31: Sturdy timber sill + grounded drop shadow
    if y == 29:
        return rgba(cha[3] if slot == 3 else cha[4])
    if y == 30:
        return rgba(cha[2] if slot != 3 else wood[2])
    if y == 31:
        return rgba(darkwood[1])

    return TRANSPARENT


def make_bay_mid(pal: LoadedPalette) -> Image.Image:
    arr = np.zeros((32, 16, 4), dtype=np.uint8)
    for y in range(32):
        for x in range(16):
            arr[y, x] = mid_bay_pixel(pal, x, y)
    return Image.fromarray(arr, mode="RGBA")


def make_bay_left(pal: LoadedPalette) -> Image.Image:
    R = pal.ramps
    cha = R["cha"]
    steel = R["steel"]
    darkwood = R["darkwood"]
    wood = R["wood"]

    # Seed from mid_bay so x=14..15 matches bay-m[x=0] pixel-for-pixel across all y=0..31
    arr = np.asarray(make_bay_mid(pal)).copy()
    arr[:, 0] = TRANSPARENT

    # x=1..3, y=0..13: Sturdy left oak timber post + wrought-iron collar & diagonal bracket
    for y in range(0, 14):
        if y == 0:
            arr[y, 1] = rgba(darkwood[1])
            arr[y, 2] = rgba(cha[1])
            arr[y, 3] = rgba(darkwood[1])
        elif y == 1:
            arr[y, 1] = rgba(cha[1])
            arr[y, 2] = rgba(cha[3])
            arr[y, 3] = rgba(cha[2])
        else:
            arr[y, 1] = rgba(cha[1])
            arr[y, 2] = rgba(cha[6] if 6 <= y <= 10 else cha[5])
            arr[y, 3] = rgba(cha[3])

    # Wrought-iron post collar (x=1..3, y=3..4) + diagonal gusset bracket (x=4..6, y=2..5)
    arr[3, 1] = rgba(steel[1])
    arr[3, 2] = rgba(steel[4])  # iron rivet highlight
    arr[3, 3] = rgba(steel[2])
    arr[4, 1] = rgba(steel[1])
    arr[4, 2] = rgba(steel[2])
    arr[4, 3] = rgba(steel[1])
    # Diagonal iron bracket bracing post to canopy header
    arr[2, 4] = rgba(steel[2])
    arr[2, 5] = rgba(steel[3])
    arr[2, 6] = rgba(steel[1])
    arr[3, 4] = rgba(steel[3])
    arr[3, 5] = rgba(steel[2])
    arr[4, 4] = rgba(steel[2])
    arr[5, 4] = rgba(steel[1])

    # Counter left end-grain molding at x=1 (y=14..18)
    arr[14, 1] = rgba(cha[1])
    arr[15, 1] = rgba(cha[2])
    arr[16, 1] = rgba(cha[2])
    arr[17, 1] = rgba(cha[3])
    arr[18, 1] = rgba(cha[4])
    arr[18, 2] = rgba(cha[6])

    # Lower structural left post (x=1..3, y=19..28), inner vertical frame stile (x=13),
    # and framed oak plank box (x=4..12, y=20..27) with diagonal timber cross-brace
    for y in range(19, 29):
        arr[y, 1] = rgba(cha[1])
        arr[y, 2] = rgba(cha[2] if y == 19 else cha[5])
        arr[y, 3] = rgba(cha[1] if y == 19 else cha[3])
        # Inner stile at x=13 separating cross-brace box from seamless middle planks at x=14..15
        arr[y, 13] = rgba(cha[2] if y in (19, 28) else cha[3])

    arr[20, 2] = rgba(steel[3])  # upper post bolt
    arr[27, 2] = rgba(steel[2])  # lower post bolt
    arr[23, 13] = rgba(cha[5])   # mortise tie into horizontal mid-bar at x=14..15
    arr[24, 13] = rgba(cha[3])

    # Recessed vertical oak backing inside framed box (x=4..12, y=20..27)
    for y in range(20, 28):
        for x in range(4, 13):
            if (x - 4) % 3 == 2:
                arr[y, x] = rgba(cha[2])
            else:
                arr[y, x] = rgba(cha[3] if y == 20 else cha[4])

    # Crisp diagonal oak cross-brace (`\` primary beam + `/` secondary brace + iron center pin)
    for i in range(8):
        yb = 20 + i
        # Secondary `/` brace
        xs = 11 - i
        if 4 <= xs <= 12:
            arr[yb, xs] = rgba(cha[5])
            if xs + 1 <= 12:
                arr[yb, xs + 1] = rgba(cha[3])
        # Primary `\` NW-sunlit diagonal brace overlapping in front
        xp = 4 + i
        if 4 <= xp <= 12:
            arr[yb, xp] = rgba(cha[3])
            if xp + 1 <= 12:
                arr[yb, xp + 1] = rgba(cha[6] if 1 <= i <= 5 else cha[5])

    arr[23, 8] = rgba(steel[3])  # wrought-iron center cross-brace pin
    arr[24, 8] = rgba(steel[1])

    # Sturdy left post plinth base & grounded sill (y=29..31)
    arr[29, 1] = rgba(cha[1])
    arr[29, 2] = rgba(cha[5])
    arr[29, 3] = rgba(cha[4])
    arr[30, 1] = rgba(cha[1])
    arr[30, 2] = rgba(cha[3])
    arr[30, 3] = rgba(wood[2])
    arr[31, 1] = rgba(darkwood[1])
    arr[31, 2] = rgba(darkwood[1])
    arr[31, 3] = rgba(darkwood[1])

    return Image.fromarray(arr, mode="RGBA")


def make_bay_right(pal: LoadedPalette) -> Image.Image:
    R = pal.ramps
    cha = R["cha"]
    steel = R["steel"]
    darkwood = R["darkwood"]
    wood = R["wood"]

    # Seed from mid_bay so x=0..1 matches bay-m[x=15] pixel-for-pixel across all y=0..31
    arr = np.asarray(make_bay_mid(pal)).copy()
    arr[:, 15] = TRANSPARENT

    # x=12..14, y=0..13: Sturdy right oak corner post (SE shaded outer contour at x=14)
    for y in range(0, 14):
        if y == 0:
            arr[y, 12] = rgba(darkwood[1])
            arr[y, 13] = rgba(cha[1])
            arr[y, 14] = rgba(darkwood[1])
        elif y == 1:
            arr[y, 12] = rgba(cha[2])
            arr[y, 13] = rgba(cha[2])
            arr[y, 14] = rgba(cha[1])
        else:
            arr[y, 12] = rgba(cha[5] if 6 <= y <= 10 else cha[4])
            arr[y, 13] = rgba(cha[3])
            arr[y, 14] = rgba(cha[1])

    # Wrought-iron post collar (x=12..14, y=3..4) + diagonal gusset bracket (x=9..11, y=2..5)
    arr[3, 12] = rgba(steel[2])
    arr[3, 13] = rgba(steel[3])  # shaded iron rivet
    arr[3, 14] = rgba(steel[1])
    arr[4, 12] = rgba(steel[1])
    arr[4, 13] = rgba(steel[2])
    arr[4, 14] = rgba(steel[1])

    arr[2, 11] = rgba(steel[2])
    arr[2, 10] = rgba(steel[2])
    arr[2, 9] = rgba(steel[1])
    arr[3, 11] = rgba(steel[2])
    arr[3, 10] = rgba(steel[1])
    arr[4, 11] = rgba(steel[1])
    arr[5, 11] = rgba(steel[1])

    # Counter right end-grain molding at x=14 (y=14..18, SE shaded)
    arr[14, 14] = rgba(cha[1])
    arr[15, 14] = rgba(cha[1])
    arr[16, 14] = rgba(cha[2])
    arr[17, 13] = rgba(cha[5])
    arr[17, 14] = rgba(cha[2])
    arr[18, 13] = rgba(cha[6])
    arr[18, 14] = rgba(cha[3])

    # Lower structural right corner post (x=12..14, y=19..28), inner vertical stile (x=2),
    # and framed oak plank box (x=3..11, y=20..27) with diagonal timber cross-brace
    for y in range(19, 29):
        arr[y, 12] = rgba(cha[2] if y == 19 else cha[4])
        arr[y, 13] = rgba(cha[1] if y == 19 else cha[3])
        arr[y, 14] = rgba(cha[1])
        arr[y, 2] = rgba(cha[2] if y in (19, 28) else cha[3])

    arr[20, 13] = rgba(steel[2])
    arr[27, 13] = rgba(steel[1])
    arr[23, 2] = rgba(cha[5])   # mortise tie into horizontal mid-bar at x=0..1
    arr[24, 2] = rgba(cha[3])

    for y in range(20, 28):
        for x in range(3, 12):
            if (x - 3) % 3 == 2:
                arr[y, x] = rgba(cha[2])
            else:
                arr[y, x] = rgba(cha[3])

    for i in range(8):
        yb = 20 + i
        xs = 10 - i
        if 3 <= xs <= 11:
            arr[yb, xs] = rgba(cha[5] if 1 <= i <= 5 else cha[4])
            if xs + 1 <= 11:
                arr[yb, xs + 1] = rgba(cha[2])
        xp = 3 + i
        if 3 <= xp <= 11:
            arr[yb, xp] = rgba(cha[2])
            if xp + 1 <= 11:
                arr[yb, xp + 1] = rgba(cha[5])

    arr[23, 7] = rgba(steel[2])
    arr[24, 7] = rgba(steel[1])

    # Sturdy right post plinth base & grounded sill (y=29..31)
    arr[29, 12] = rgba(cha[4])
    arr[29, 13] = rgba(cha[3])
    arr[29, 14] = rgba(cha[1])
    arr[30, 12] = rgba(wood[2])
    arr[30, 13] = rgba(cha[2])
    arr[30, 14] = rgba(cha[1])
    arr[31, 12] = rgba(darkwood[1])
    arr[31, 13] = rgba(darkwood[1])
    arr[31, 14] = rgba(darkwood[1])

    return Image.fromarray(arr, mode="RGBA")


def check_seam(left_im: Image.Image, right_im: Image.Image, label: str) -> tuple[int, int]:
    """Return (alpha_mismatches, rgb_mismatches) between left[:, -1] and right[:, 0]."""
    la = np.asarray(left_im)
    ra = np.asarray(right_im)
    assert la.shape[0] == ra.shape[0], f"height mismatch on {label}"
    l_op = la[:, -1, 3] == 255
    r_op = ra[:, 0, 3] == 255
    alpha_mm = int((l_op != r_op).sum())
    rgb_mm = int((la[:, -1, :] != ra[:, 0, :]).any(axis=-1).sum())
    return alpha_mm, rgb_mm


def build_preview_4x(parts: dict[str, Image.Image], out_path: Path) -> tuple[int, int]:
    """Assemble 4x3 (64x48) base stall over cobble/earth (76,68,58,255) and save 4x nearest-neighbor PNG."""
    bg_color = (76, 68, 58, 255)
    stall = Image.new("RGBA", (64, 48), (0, 0, 0, 0))

    roof_row = ["bd-market2-roof-l", "bd-market2-roof-m", "bd-market2-roof-m", "bd-market2-roof-r"]
    bay_row = ["bd-market2-bay-l", "bd-market2-bay-m", "bd-market2-bay-m", "bd-market2-bay-r"]

    for col, pid in enumerate(roof_row):
        stall.alpha_composite(parts[pid], (col * 16, 0))
    for col, pid in enumerate(bay_row):
        stall.alpha_composite(parts[pid], (col * 16, 16))

    # Also verify vertical contact across y=15 (roof bottom) <-> y=16 (bay top) across x=1..62
    s_arr = np.asarray(stall)
    v_alpha_mm = int(((s_arr[15, :, 3] == 255) != (s_arr[16, :, 3] == 255)).sum())
    interior_holes = int((s_arr[2:48, 1:63, 3] == 0).sum())

    canvas = Image.new("RGBA", (64, 48), bg_color)
    canvas.alpha_composite(stall, (0, 0))
    preview_4x = canvas.resize((64 * 4, 48 * 4), resample=Image.Resampling.NEAREST)
    preview_4x.save(out_path)
    return v_alpha_mm, interior_holes


def main() -> None:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    pal = load_palette(PALETTE_PATH)

    builders = {
        "bd-market2-roof-l": make_roof_left,
        "bd-market2-roof-m": make_roof_mid,
        "bd-market2-roof-r": make_roof_right,
        "bd-market2-bay-l": make_bay_left,
        "bd-market2-bay-m": make_bay_mid,
        "bd-market2-bay-r": make_bay_right,
    }

    images: dict[str, Image.Image] = {}
    print(f"Loaded palette: {pal.name} ({len(pal.allowed_rgb)} locked colors) from {PALETTE_PATH}")
    print("-" * 104)

    all_ok = True
    for pid, fn in builders.items():
        im = fn(pal)
        out_png = PARTS_DIR / f"{pid}.png"
        im.save(out_png)
        images[pid] = im
        rep = verify_part_image(out_png, pal)
        sha = pixel_sha256(im)[:12]
        print(
            f"{pid:20s} | {rep.width:2d}x{rep.height:2d} | ok={str(rep.ok):5s} | "
            f"opaque={rep.opaque_pixels:3d} | cols={rep.unique_colors:2d} | "
            f"pv={rep.palette_violations} av={rep.alpha_violations} pure_black={rep.pure_black_pixels} | "
            f"dark0={rep.interior_dark0_ratio:.3f} | sha={sha}"
        )
        if not rep.ok:
            print(f"  ERRORS: {rep.errors}")
            all_ok = False

    print("-" * 104)
    seam_pairs = [
        ("bd-market2-roof-l", "bd-market2-roof-m"),
        ("bd-market2-roof-m", "bd-market2-roof-m"),
        ("bd-market2-roof-m", "bd-market2-roof-r"),
        ("bd-market2-bay-l", "bd-market2-bay-m"),
        ("bd-market2-bay-m", "bd-market2-bay-m"),
        ("bd-market2-bay-m", "bd-market2-bay-r"),
    ]
    total_alpha_mm = 0
    total_rgb_mm = 0
    for lid, rid in seam_pairs:
        amm, rmm = check_seam(images[lid], images[rid], f"{lid} -> {rid}")
        total_alpha_mm += amm
        total_rgb_mm += rmm
        print(f"Seam {lid:18s} -> {rid:18s}: alphaMismatches={amm}, rgbColumnDiffRows={rmm}")

    preview_path = OUT_DIR / "preview_a_4x.png"
    v_amm, holes = build_preview_4x(images, preview_path)
    print("-" * 104)
    print(
        f"Preview 4x saved: {preview_path} (256x192) | "
        f"totalHorizontalAlphaMismatches={total_alpha_mm} | "
        f"roofToBayAlphaMismatches={v_amm} | interiorHoles={holes}"
    )

    if not all_ok or total_alpha_mm != 0 or v_amm != 0 or holes != 0:
        sys.exit(1)


if __name__ == "__main__":
    main()
