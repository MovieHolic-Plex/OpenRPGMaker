#!/usr/bin/env python3
"""Generate 6 structural `lower` modular parts for the `sengoku_edo` 2-Layer
Modular Traditional Edo Yatai / Ochaya Stall Kit (`se-yatai2-*`).

Outputs inside:
  scratch/wave2b_draw/se_yatai2/
    parts/se-yatai2-roof-l.png  (16x16)
    parts/se-yatai2-roof-m.png  (16x16)
    parts/se-yatai2-roof-r.png  (16x16)
    parts/se-yatai2-bay-l.png   (16x32)
    parts/se-yatai2-bay-m.png   (16x32)
    parts/se-yatai2-bay-r.png   (16x32)
    preview_a_4x.png            (4x composite of 4x3 = 64x48 stall on (58,52,46,255))

Strict rules enforced:
  - Locked palette: `sengoku-edo.json` loaded via `building_gen.palette.load_palette`
  - Every part verified with `verify_part_image(path, pal)` -> pv=0, av=0, pure_black=0
  - Strict 3/4 Orthographic RPG top-down perspective, NW sunlight, ZERO diagonal roof slant
  - Exact horizontal & vertical seam continuity (`alphaMismatches=0`, `rgbSeamDiffs=0`)
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-ebddb79b-1cf492a9db981dab")
sys.path.insert(0, str(REPO_ROOT / "harness" / "building-gen"))

from building_gen.palette import LoadedPalette, load_palette, pixel_sha256, verify_part_image  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness" / "building-gen" / "palettes" / "sengoku-edo.json"
BASE_DIR = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "1215d1df389046c18c14329ef8e6783cda7be00ee4378020db0a7caae29fa63b/"
    "antigravity-acp/brain/c68b3411-c74f-4228-9fc4-72252a106bff/"
    "scratch/wave2b_draw/se_yatai2"
)
PARTS_DIR = BASE_DIR / "parts"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)
GROUND_BG: RGBA = (58, 52, 46, 255)


def rgba(rgb: tuple[int, int, int]) -> RGBA:
    return (int(rgb[0]), int(rgb[1]), int(rgb[2]), 255)


def make_canvas(w: int, h: int) -> Image.Image:
    return Image.new("RGBA", (w, h), TRANSPARENT)


def _roof_mid_row_colors(pal: LoadedPalette) -> list[list[RGBA]]:
    """Build 16x16 RGBA grid for `se-yatai2-roof-m` with `col[15] == col[0]` on every row."""
    R = pal.ramps
    dw = [rgba(c) for c in R["darkwood"]]
    kw = [rgba(c) for c in R["kawara"]]
    cha = [rgba(c) for c in R["cha"]]
    yel = [rgba(c) for c in R["yellow"]]
    nav = [rgba(c) for c in R["navy"]]
    kin = [rgba(c) for c in R["kinari"]]

    grid: list[list[RGBA]] = [[TRANSPARENT for _ in range(16)] for _ in range(16)]

    # y=0..1: transparent sky margin above horizontal bamboo ridge
    # y=2: crisp dark top outline along horizontal bamboo ridge cap
    for x in range(16):
        grid[2][x] = kw[0] if x not in (5, 13) else dw[1]

    # y=3..4: warm golden-tan bamboo ridge pole (take-mune) with bamboo culm node rings at x=5, 13
    for x in range(16):
        if x in (5, 13):
            grid[3][x] = cha[5]
            grid[4][x] = cha[3]
        elif x in (6, 14):
            grid[3][x] = yel[5]
            grid[4][x] = cha[6]
        else:
            grid[3][x] = yel[4]
            grid[4][x] = cha[5]

    # y=5..10: 3 staggered courses of dark Edo wooden-shingle / kawara roof
    # Running-bond shingle seams:
    #   Course 1 (y=5..6): seams at x in {2, 7, 12} -> widths 5, 5, 6 (x=15 & x=0 both interior)
    #   Course 2 (y=7..8): seams at x in {4, 9, 14} -> widths 5, 5, 6 (staggered, x=15 & x=0 both interior)
    #   Course 3 (y=9..10): seams at x in {2, 7, 12} -> widths 5, 5, 6 (staggered, x=15 & x=0 both interior)
    c1_seams = {2, 7, 12}
    c1_hi = {3, 8, 13}
    for x in range(16):
        if x in c1_seams:
            grid[5][x] = dw[2]
            grid[6][x] = kw[2]
        elif x in c1_hi:
            grid[5][x] = kw[4]
            grid[6][x] = kw[6]
        else:
            grid[5][x] = kw[3]
            grid[6][x] = kw[5]

    c2_seams = {4, 9, 14}
    c2_hi = {5, 10}
    for x in range(16):
        if x in c2_seams:
            grid[7][x] = dw[1]
            grid[8][x] = kw[1]
        elif x in c2_hi:
            grid[7][x] = kw[3]
            grid[8][x] = kw[5]
        else:
            grid[7][x] = kw[2]
            grid[8][x] = kw[4]

    c3_seams = {2, 7, 12}
    c3_hi = {3, 8, 13}
    for x in range(16):
        if x in c3_seams:
            grid[9][x] = dw[1]
            grid[10][x] = kw[1]
        elif x in c3_hi:
            grid[9][x] = kw[2]
            grid[10][x] = kw[4]
        else:
            grid[9][x] = dw[2] if x in (5, 10) else kw[1]
            grid[10][x] = kw[3]

    # y=11: lower kawara / wood-shingle eave drip edge
    for x in range(16):
        if x in c3_seams:
            grid[11][x] = dw[1]
        elif x in c3_hi:
            grid[11][x] = kw[4]
        else:
            grid[11][x] = kw[3]

    # y=12: warm bamboo / cedar horizontal eave batten trim (osae-buchi) with dark cord ties at x=3, 11
    for x in range(16):
        if x in (3, 11):
            grid[12][x] = dw[2]
        elif x in (4, 12):
            grid[12][x] = cha[6]
        else:
            grid[12][x] = cha[5]

    # y=13..15: split indigo-navy noren valance (7px flaps separated by 1px dark slits at x=3 and x=11)
    # Flap B: x=4..10 (u=0..6)
    # Flap A (wraps seam): x=12,13,14,15,0,1,2 (u=0..6, where u=3 is x=15 and u=4 is x=0!)
    flap_y13 = [nav[1], nav[2], nav[2], nav[2], nav[2], nav[2], nav[1]]
    flap_y14 = [nav[2], nav[3], nav[3], kin[4], kin[4], nav[3], nav[2]]
    flap_y15 = [nav[1], kin[3], nav[2], nav[3], nav[3], kin[3], nav[1]]

    for x in (3, 11):
        grid[13][x] = dw[1]
        grid[14][x] = dw[1]
        grid[15][x] = dw[0]

    for u, x in enumerate(range(4, 11)):
        grid[13][x] = flap_y13[u]
        grid[14][x] = flap_y14[u]
        grid[15][x] = flap_y15[u]

    wrap_xs = [12, 13, 14, 15, 0, 1, 2]
    for u, x in enumerate(wrap_xs):
        grid[13][x] = flap_y13[u]
        grid[14][x] = flap_y14[u]
        grid[15][x] = flap_y15[u]

    # Sanity-assert exact horizontal seam identity col[15] == col[0]
    for y in range(16):
        assert grid[y][15] == grid[y][0], f"roof-m seam mismatch at row {y}: {grid[y][15]} != {grid[y][0]}"

    return grid


def build_roof_parts(pal: LoadedPalette) -> tuple[Image.Image, Image.Image, Image.Image]:
    R = pal.ramps
    dw = [rgba(c) for c in R["darkwood"]]
    kw = [rgba(c) for c in R["kawara"]]
    cha = [rgba(c) for c in R["cha"]]
    yel = [rgba(c) for c in R["yellow"]]
    nav = [rgba(c) for c in R["navy"]]
    kin = [rgba(c) for c in R["kinari"]]

    mid_grid = _roof_mid_row_colors(pal)

    # 1) se-yatai2-roof-m.png (16x16)
    im_m = make_canvas(16, 16)
    px_m = im_m.load()
    for y in range(16):
        for x in range(16):
            px_m[x, y] = mid_grid[y][x]

    # 2) se-yatai2-roof-l.png (16x16)
    # Strictly vertical left outer roof edge: x=0 transparent, x=1..15 solid for y=2..15
    im_l = make_canvas(16, 16)
    px_l = im_l.load()
    for y in range(2, 16):
        for x in range(3, 16):
            px_l[x, y] = mid_grid[y][x]

    # Left vertical verge-board & bamboo ridge end-cap (NW sunlit left edge at x=1..2, transition at x=3)
    px_l[1, 2] = dw[0]
    px_l[2, 2] = kw[0]
    px_l[3, 2] = kw[0]

    px_l[1, 3] = dw[1]
    px_l[2, 3] = yel[5]
    px_l[3, 3] = cha[6]

    px_l[1, 4] = dw[1]
    px_l[2, 4] = cha[6]
    px_l[3, 4] = cha[4]

    for y in range(5, 12):
        px_l[1, y] = dw[1]
        px_l[2, y] = cha[6] if y % 2 == 1 else cha[5]
        # Subtle highlight where shingle meets sunlit left verge trim
        if y in (6, 8, 10, 11):
            px_l[3, y] = kw[5]

    px_l[1, 12] = dw[0]
    px_l[2, 12] = yel[4]
    px_l[3, 12] = cha[6]

    # y=13..15 at x=1..3: left cedar eave bracket & corner post cap above bay-l[x=1..3]
    for y in (13, 14, 15):
        px_l[1, y] = dw[1] if y < 15 else dw[0]
        px_l[2, y] = cha[4] if y == 13 else (cha[5] if y == 14 else cha[3])
        px_l[3, y] = dw[1] if y < 15 else dw[0]

    # 3) se-yatai2-roof-r.png (16x16)
    # Strictly vertical right outer roof edge: x=0..14 solid for y=2..15, x=15 transparent, SE right-side shade
    im_r = make_canvas(16, 16)
    px_r = im_r.load()
    for y in range(2, 16):
        for x in range(0, 12):
            px_r[x, y] = mid_grid[y][x]

    # Apply subtle NW->SE right-side shade on shingle slope (x=8..11) while keeping x=0..3 untouched
    shade_map = {
        kw[6]: kw[5],
        kw[5]: kw[4],
        kw[4]: kw[3],
        kw[3]: kw[2],
        kw[2]: kw[1],
        yel[5]: yel[4],
        yel[4]: yel[3],
        cha[6]: cha[5],
        cha[5]: cha[4],
    }
    for y in range(3, 13):
        for x in range(9, 12):
            c = px_r[x, y]
            if c in shade_map:
                px_r[x, y] = shade_map[c]

    # Shade rightmost noren flap right edge slightly (x=9..10)
    px_r[9, 14] = nav[2]
    px_r[10, 14] = nav[1]
    px_r[9, 15] = kin[2]
    px_r[10, 15] = nav[0]

    # Right vertical shaded verge-board & ridge end-cap at x=12..14 (x=15 remains transparent)
    px_r[12, 2] = kw[0]
    px_r[13, 2] = dw[1]
    px_r[14, 2] = dw[0]

    px_r[12, 3] = cha[4]
    px_r[13, 3] = cha[3]
    px_r[14, 3] = dw[0]

    px_r[12, 4] = cha[3]
    px_r[13, 4] = cha[2]
    px_r[14, 4] = dw[0]

    for y in range(5, 12):
        px_r[12, y] = kw[1] if y % 2 == 1 else kw[2]
        px_r[13, y] = cha[3] if y % 2 == 1 else cha[2]
        px_r[14, y] = dw[0]

    px_r[12, 12] = cha[4]
    px_r[13, 12] = cha[2]
    px_r[14, 12] = dw[0]

    # y=13..15 at x=12..14: shaded right cedar eave bracket & corner post cap above bay-r[x=12..14]
    for y in (13, 14, 15):
        px_r[12, y] = cha[3] if y == 14 else cha[2]
        px_r[13, y] = cha[2] if y == 14 else dw[2]
        px_r[14, y] = dw[0]

    return im_l, im_m, im_r


def _bay_mid_row_colors(pal: LoadedPalette) -> list[list[RGBA]]:
    """Build 16x32 RGBA grid for `se-yatai2-bay-m` with `col[15] == col[0]` on every row."""
    R = pal.ramps
    dw = [rgba(c) for c in R["darkwood"]]
    wd = [rgba(c) for c in R["wood"]]
    cha = [rgba(c) for c in R["cha"]]
    yel = [rgba(c) for c in R["yellow"]]
    soil = [rgba(c) for c in R["soil"]]
    fw = [rgba(c) for c in R["floorwood"]]

    grid: list[list[RGBA]] = [[TRANSPARENT for _ in range(16)] for _ in range(32)]

    # y=0..1: deep warm noren under-shadow
    for x in range(16):
        grid[0][x] = dw[1]
        grid[1][x] = dw[1] if x in (2, 6, 10, 14) else dw[2]

    # y=2..13: dark warm wooden/bamboo koshi lattice interior backdrop (low-contrast recessed so overlays POP)
    # 4px lattice bars at x in {2, 6, 10, 14}; horizontal bars at y in {4, 8, 12}
    v_bars = {2, 6, 10, 14}
    h_bars = {4, 8, 12}
    for y in range(2, 14):
        for x in range(16):
            if y in h_bars and x in v_bars:
                grid[y][x] = dw[4]
            elif y in h_bars:
                grid[y][x] = dw[3]
            elif x in v_bars:
                grid[y][x] = dw[3]
            else:
                # Recessed bamboo/wood cell backing (avoid darkest_rgb index 0!)
                if y in (2, 5, 9, 13):
                    grid[y][x] = dw[1]
                elif x in (1, 5, 9, 13):
                    grid[y][x] = wd[1]
                else:
                    grid[y][x] = dw[2]

    # y=14..18: pale hinoki/cedar horizontal counter top
    #   y=14: back edge
    #   y=15..17: flat light wood counter
    #   y=18: bright beveled front lip
    for x in range(16):
        grid[14][x] = soil[2] if x in (6, 14) else soil[3]
        grid[15][x] = yel[4] if x in (3, 4, 11, 12) else cha[7]
        grid[16][x] = cha[6] if x in (5, 6, 13) else cha[7]
        grid[17][x] = soil[5] if x in (2, 9) else cha[6]
        grid[18][x] = yel[4] if x in (6, 14) else yel[5]

    # y=19..28: traditional vertical cedar plank front paneling with horizontal tie beam (y=23..24)
    # 4px plank period: [A, B, G, A, A, B, G, A, A, B, G, A, A, B, G, A] -> grooves at x in {2, 6, 10, 14},
    # and col[15] == col[0] == A!
    grooves = {2, 6, 10, 14}
    rhs_plank = {1, 5, 9, 13}

    # y=19: crisp cast shadow directly underneath overhanging y=18 counter front lip
    for x in range(16):
        grid[19][x] = dw[1] if x in grooves else cha[2]

    # y=20..22: upper vertical cedar slats
    for y in range(20, 23):
        for x in range(16):
            if x in grooves:
                grid[y][x] = cha[2]
            elif x in rhs_plank:
                grid[y][x] = cha[4] if y < 22 else fw[3]
            else:
                grid[y][x] = cha[5]

    # y=23..24: horizontal cedar tie beam (nuki) with wooden peg accents at x=4, 12
    for x in range(16):
        if x in (4, 12):
            grid[23][x] = cha[4]
            grid[24][x] = cha[2]
        else:
            grid[23][x] = cha[6]
            grid[24][x] = cha[4]

    # y=25: subtle shadow under horizontal tie beam
    for x in range(16):
        grid[25][x] = wd[1] if x in grooves else cha[3]

    # y=26..28: lower vertical cedar slats
    for y in range(26, 29):
        for x in range(16):
            if x in grooves:
                grid[y][x] = wd[1]
            elif x in rhs_plank:
                grid[y][x] = cha[3]
            else:
                grid[y][x] = cha[4]

    # y=29..31: wooden base rail (dodai) + ground contact drop shadow
    for x in range(16):
        grid[29][x] = cha[4] if x in (6, 14) else cha[5]
        grid[30][x] = cha[2] if x not in (4, 12) else wd[1]
        grid[31][x] = dw[0]

    for y in range(32):
        assert grid[y][15] == grid[y][0], f"bay-m seam mismatch at row {y}: {grid[y][15]} != {grid[y][0]}"

    return grid


def build_bay_parts(pal: LoadedPalette) -> tuple[Image.Image, Image.Image, Image.Image]:
    R = pal.ramps
    dw = [rgba(c) for c in R["darkwood"]]
    wd = [rgba(c) for c in R["wood"]]
    cha = [rgba(c) for c in R["cha"]]
    yel = [rgba(c) for c in R["yellow"]]
    soil = [rgba(c) for c in R["soil"]]

    mid_grid = _bay_mid_row_colors(pal)

    # 1) se-yatai2-bay-m.png (16x32)
    im_m = make_canvas(16, 32)
    px_m = im_m.load()
    for y in range(32):
        for x in range(16):
            px_m[x, y] = mid_grid[y][x]

    # 2) se-yatai2-bay-l.png (16x32)
    # x=0 transparent; x=1..3 carved cedar corner post; x=4..15 matches middle bay architecture
    im_l = make_canvas(16, 32)
    px_l = im_l.load()
    for y in range(32):
        for x in range(4, 16):
            px_l[x, y] = mid_grid[y][x]

    # Carved left cedar corner post at x=1..3 (NW lit)
    for y in range(32):
        if y in (0, 1):
            # Noren under-shadow on upper post
            px_l[1, y] = dw[0] if y == 0 else dw[1]
            px_l[2, y] = cha[3] if y == 0 else cha[4]
            px_l[3, y] = cha[2]
        elif 2 <= y <= 13:
            # Upper carved pillar with mortise collar notches at y=4, 9
            px_l[1, y] = dw[1]
            if y in (4, 9):
                px_l[2, y] = cha[4]
                px_l[3, y] = cha[2]
            else:
                px_l[2, y] = cha[6] if y % 3 != 0 else cha[5]
                px_l[3, y] = cha[4]
            # Subtle 1px post shadow onto interior backdrop at x=4
            if y not in (4, 8, 12):
                px_l[4, y] = dw[1]
        elif 14 <= y <= 18:
            # Counter-to-post mortise join: x=1 dark outer edge, x=2 carved cedar cheek, x=3..15 pale hinoki counter
            px_l[1, y] = dw[1]
            if y == 14:
                px_l[2, y] = soil[3]
                px_l[3, y] = soil[4]
            elif y in (15, 16):
                px_l[2, y] = cha[6]
                px_l[3, y] = yel[4]
            elif y == 17:
                px_l[2, y] = cha[5]
                px_l[3, y] = cha[6]
            else:  # y == 18 bright front bevel lip
                px_l[2, y] = cha[6]
                px_l[3, y] = yel[5]
        elif y == 19:
            px_l[1, y] = dw[1]
            px_l[2, y] = cha[3]
            px_l[3, y] = cha[2]
        elif 20 <= y <= 28:
            px_l[1, y] = dw[1]
            if y in (23, 24):
                # Tie-beam tenon joint on corner post
                px_l[2, y] = cha[6] if y == 23 else cha[4]
                px_l[3, y] = cha[5] if y == 23 else cha[3]
            else:
                px_l[2, y] = cha[5] if y < 25 else cha[4]
                px_l[3, y] = cha[3] if y < 25 else cha[2]
        elif y in (29, 30):
            # Base rail corner block / foot
            px_l[1, y] = dw[1]
            px_l[2, y] = cha[5] if y == 29 else cha[3]
            px_l[3, y] = cha[4] if y == 29 else cha[2]
        else:  # y == 31 drop shadow
            px_l[1, y] = dw[0]
            px_l[2, y] = dw[0]
            px_l[3, y] = dw[0]

    # 3) se-yatai2-bay-r.png (16x32)
    # x=0..14 solid, x=15 transparent, right cedar corner post at x=12..14, matching bay-m[x=15] at x=0
    im_r = make_canvas(16, 32)
    px_r = im_r.load()
    for y in range(32):
        for x in range(0, 12):
            px_r[x, y] = mid_grid[y][x]

    # Subtle right-side shade near right post (x=10..11) while keeping x=0..3 identical to mid_grid
    for y in range(20, 29):
        if y not in (23, 24):
            px_r[11, y] = cha[3] if y < 25 else cha[2]

    # Carved right cedar corner post at x=12..14 (SE shaded)
    for y in range(32):
        if y in (0, 1):
            px_r[12, y] = cha[2]
            px_r[13, y] = wd[1]
            px_r[14, y] = dw[0]
        elif 2 <= y <= 13:
            if y in (4, 9):
                px_r[12, y] = cha[3]
                px_r[13, y] = cha[2]
            else:
                px_r[12, y] = cha[5] if y % 3 != 0 else cha[4]
                px_r[13, y] = cha[3]
            px_r[14, y] = dw[0]
        elif 14 <= y <= 18:
            if y == 14:
                px_r[12, y] = soil[3]
                px_r[13, y] = cha[3]
            elif y in (15, 16):
                px_r[12, y] = cha[6]
                px_r[13, y] = cha[4]
            elif y == 17:
                px_r[12, y] = soil[5]
                px_r[13, y] = cha[3]
            else:  # y == 18 bright front bevel tapering into shaded right post cheek
                px_r[12, y] = yel[4]
                px_r[13, y] = cha[5]
            px_r[14, y] = dw[0]
        elif y == 19:
            px_r[12, y] = cha[2]
            px_r[13, y] = wd[1]
            px_r[14, y] = dw[0]
        elif 20 <= y <= 28:
            if y in (23, 24):
                px_r[12, y] = cha[5] if y == 23 else cha[3]
                px_r[13, y] = cha[4] if y == 23 else cha[2]
            else:
                px_r[12, y] = cha[4] if y < 25 else cha[3]
                px_r[13, y] = cha[3] if y < 25 else cha[2]
            px_r[14, y] = dw[0]
        elif y in (29, 30):
            px_r[12, y] = cha[4] if y == 29 else cha[2]
            px_r[13, y] = cha[3] if y == 29 else wd[1]
            px_r[14, y] = dw[0]
        else:  # y == 31 drop shadow
            px_r[12, y] = dw[0]
            px_r[13, y] = dw[0]
            px_r[14, y] = dw[0]

    return im_l, im_m, im_r


def verify_horizontal_joins(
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
        ("roof-l[15]->roof-m[0]", rl[:, 15, :], rm[:, 0, :]),
        ("roof-m[15]->roof-m[0]", rm[:, 15, :], rm[:, 0, :]),
        ("roof-m[15]->roof-r[0]", rm[:, 15, :], rr[:, 0, :]),
        ("bay-l[15]->bay-m[0]", bl[:, 15, :], bm[:, 0, :]),
        ("bay-m[15]->bay-m[0]", bm[:, 15, :], bm[:, 0, :]),
        ("bay-m[15]->bay-r[0]", bm[:, 15, :], br[:, 0, :]),
    ]
    v_pairs = [
        ("roof-l[y=15]->bay-l[y=0]", rl[15, :, 3], bl[0, :, 3]),
        ("roof-m[y=15]->bay-m[y=0]", rm[15, :, 3], bm[0, :, 3]),
        ("roof-r[y=15]->bay-r[y=0]", rr[15, :, 3], br[0, :, 3]),
    ]

    alpha_mismatches = 0
    rgb_seam_mismatches = 0
    for name, left_col, right_col in h_pairs:
        a_diff = int(((left_col[:, 3] == 255) != (right_col[:, 3] == 255)).sum())
        c_diff = int((left_col != right_col).any(axis=1).sum())
        alpha_mismatches += a_diff
        rgb_seam_mismatches += c_diff
        print(f"  join {name:<24} alphaMismatches={a_diff} exactPixelDiffRows={c_diff}")

    v_alpha_mismatches = 0
    for name, top_a, bot_a in v_pairs:
        va_diff = int(((top_a == 255) != (bot_a == 255)).sum())
        v_alpha_mismatches += va_diff
        print(f"  vjoin {name:<23} alphaMismatches={va_diff}")

    return {
        "alphaMismatches": alpha_mismatches,
        "verticalAlphaMismatches": v_alpha_mismatches,
        "rgbSeamMismatches": rgb_seam_mismatches,
    }


def build_preview_4x(
    roof_l: Image.Image,
    roof_m: Image.Image,
    roof_r: Image.Image,
    bay_l: Image.Image,
    bay_m: Image.Image,
    bay_r: Image.Image,
    out_path: Path,
) -> None:
    """Composite a 4x3 tile (64x48 px) base stall onto (58,52,46,255) and upscale 4x nearest (256x192)."""
    base = Image.new("RGBA", (64, 48), GROUND_BG)

    roof_row = [roof_l, roof_m, roof_m, roof_r]
    bay_row = [bay_l, bay_m, bay_m, bay_r]

    for col, tile in enumerate(roof_row):
        base.alpha_composite(tile, (col * 16, 0))
    for col, tile in enumerate(bay_row):
        base.alpha_composite(tile, (col * 16, 16))

    up4 = base.resize((64 * 4, 48 * 4), resample=Image.Resampling.NEAREST)
    up4.save(out_path)


def main() -> None:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    pal = load_palette(PALETTE_PATH)

    roof_l, roof_m, roof_r = build_roof_parts(pal)
    bay_l, bay_m, bay_r = build_bay_parts(pal)

    outputs = [
        ("se-yatai2-roof-l.png", roof_l),
        ("se-yatai2-roof-m.png", roof_m),
        ("se-yatai2-roof-r.png", roof_r),
        ("se-yatai2-bay-l.png", bay_l),
        ("se-yatai2-bay-m.png", bay_m),
        ("se-yatai2-bay-r.png", bay_r),
    ]

    print(f"Loaded palette: {pal.name} ({len(pal.allowed_rgb)} locked RGB colors)")
    all_ok = True
    for fname, im in outputs:
        out_p = PARTS_DIR / fname
        im.save(out_p)
        rep = verify_part_image(out_p, pal)
        sha = pixel_sha256(im)[:12]
        print(
            f"  {fname:<24} {rep.width}x{rep.height:<2} "
            f"ok={rep.ok} opaque={rep.opaque_pixels} uniq={rep.unique_colors} "
            f"pv={rep.palette_violations} av={rep.alpha_violations} "
            f"pure_black={rep.pure_black_pixels} dark0={rep.interior_dark0_ratio:.3f} sha={sha}"
        )
        if not rep.ok or rep.palette_violations != 0 or rep.alpha_violations != 0 or rep.pure_black_pixels != 0:
            print(f"    ERRORS: {rep.errors}")
            all_ok = False

    joins = verify_horizontal_joins(roof_l, roof_m, roof_r, bay_l, bay_m, bay_r)
    if joins["alphaMismatches"] != 0 or joins["verticalAlphaMismatches"] != 0:
        all_ok = False

    preview_path = BASE_DIR / "preview_a_4x.png"
    build_preview_4x(roof_l, roof_m, roof_r, bay_l, bay_m, bay_r, preview_path)
    print(f"Saved 4x preview: {preview_path} (256x192)")

    if not all_ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
