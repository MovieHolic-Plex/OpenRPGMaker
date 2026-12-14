#!/usr/bin/env python3
"""Generate the complete 11-part 2-Layer Modular Stall Kit for `wild_frontier`
(`wf_stall2`, prefix `wf-stall2`) in strict 3/4 Orthographic RPG top-down pixel art.

Theme:
  Hyrule / Wild-Frontier outpost trading stall (Kakariko / Stable merchant booth):
  warm forest-green & cream woven canvas awning over lashed birch/cedar poles
  with 0-degree horizontal ridge & triangular pennant trim, sturdy hewn-timber counter.

Outputs inside:
  scratch/wave2d_draw/wf_stall2/
    parts/wf-stall2-roof-l.png     (16x16)
    parts/wf-stall2-roof-m.png     (16x16)
    parts/wf-stall2-roof-r.png     (16x16)
    parts/wf-stall2-bay-l.png      (16x32)
    parts/wf-stall2-bay-m.png      (16x32)
    parts/wf-stall2-bay-r.png      (16x32)
    parts/wf-stall2-ov-apples.png  (16x32)
    parts/wf-stall2-ov-herbs.png   (16x32)
    parts/wf-stall2-ov-arrows.png  (16x32)
    parts/wf-stall2-ov-fish.png    (16x32)
    parts/wf-stall2-seat-camp.png  (32x32)
    preview_4x.png                 (4x nearest-neighbor composite)
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-ebddb79b-1cf492a9db981dab")
sys.path.insert(0, str(REPO_ROOT / "harness" / "building-gen"))

from building_gen.palette import LoadedPalette, load_palette, pixel_sha256, verify_part_image  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness" / "building-gen" / "palettes" / "farm-valley.json"
OUT_DIR = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "c2f81f53ebc571a1548f5de3c4176babc8991bdc76a0c9cb8ddf2b88dc91684f/"
    "antigravity-acp/brain/2045a1d0-069e-4da2-a5f4-5f88af2eb9f0/"
    "scratch/wave2d_draw/wf_stall2"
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
# Structural Lower Parts: Roof (16x16) & Bay (16x32)
# =============================================================================


def _roof_mid_row_colors(pal: LoadedPalette) -> list[list[RGBA]]:
    """Build 16x16 RGBA grid for `wf-stall2-roof-m` with `col[15] == col[0]` on every row.

    8px repeating woven canvas pattern:
      - Cream canvas stripes: x in {7, 8, 9} and wrapped {15, 0, 1}
        where x in {7, 8, 15, 0} share identical main weave colors -> col[15] == col[0]!
      - Forest-green canvas panels: x in {2, 3, 4, 5, 6} and {10, 11, 12, 13, 14} (5px each),
        terminating at y=13..15 in crisp 5->3->1px pointed triangular pennants.
    """
    R = pal.ramps
    dw = [rgba(c) for c in R["darkwood"]]
    ced = [rgba(c) for c in R["cedar"]]
    cha = [rgba(c) for c in R["cha"]]
    stw = [rgba(c) for c in R["straw"]]
    yel = [rgba(c) for c in R["yellow"]]
    grn = [rgba(c) for c in R["green"]]
    mid = [rgba(c) for c in R["midori"]]
    fol = [rgba(c) for c in R["foliage"]]
    red = [rgba(c) for c in R["red"]]

    grid: list[list[RGBA]] = [[TRANSPARENT for _ in range(16)] for _ in range(16)]

    # y=0..1: transparent sky margin above 0-degree horizontal birch ridge pole
    # y=2: crisp dark top contour along horizontal birch ridge pole, hemp lashing notches at x=6, 14
    for x in range(16):
        grid[2][x] = cha[2] if x in (6, 14) else dw[2]

    # y=3..4: 0-degree horizontal peeled-birch / cedar ridge pole with hemp lashings at x=6, 14
    for x in range(16):
        if x in (6, 14):
            grid[3][x] = yel[4]
            grid[4][x] = cha[4]
        elif x in (3, 11):
            # Natural birch bark lenticel mark
            grid[3][x] = ced[4]
            grid[4][x] = ced[3]
        elif x in (7, 15, 0):
            grid[3][x] = ced[6]
            grid[4][x] = ced[4]
        else:
            grid[3][x] = yel[5] if x in (2, 10) else ced[6]
            grid[4][x] = ced[4]

    # y=5..11: sloping 3/4 woven forest-green & cream canvas awning
    cream_main_rows = {
        5: yel[4],
        6: yel[5],
        7: stw[5],
        8: yel[5],
        9: stw[4],
        10: stw[5],
        11: stw[3],
    }
    cream_edge_rows = {
        5: stw[3],
        6: stw[4],
        7: yel[3],
        8: stw[4],
        9: stw[3],
        10: stw[4],
        11: stw[2],
    }

    # 5px forest-green canvas panel columns u=0..4 (for x=2..6 and x=10..14)
    green_panel_rows: dict[int, list[RGBA]] = {
        5: [mid[4], grn[2], mid[3], grn[2], grn[1]],
        6: [grn[4], grn[3], mid[5], grn[3], mid[2]],
        7: [mid[5], mid[4], grn[3], fol[4], grn[1]],
        8: [grn[3], grn[3], mid[4], grn[2], mid[2]],
        9: [mid[4], mid[3], grn[2], mid[3], grn[1]],
        10: [grn[3], mid[4], grn[3], grn[2], mid[2]],
        11: [mid[3], grn[2], mid[2], grn[1], mid[1]],
    }

    for y in range(5, 12):
        for x in (7, 8, 15, 0):
            grid[y][x] = cream_main_rows[y]
        for x in (9, 1):
            grid[y][x] = cream_edge_rows[y]
        for u, x in enumerate(range(2, 7)):
            grid[y][x] = green_panel_rows[y][u]
        for u, x in enumerate(range(10, 15)):
            grid[y][x] = green_panel_rows[y][u]

    # y=12: horizontal lashed cedar front eave pole / batten
    for x in range(16):
        if x in (6, 14):
            grid[12][x] = yel[4]  # hemp cord lashing wrap
        elif x in (2, 10):
            grid[12][x] = cha[6]  # sunlit knot highlight
        else:
            grid[12][x] = cha[5]

    # y=13..15: triangular pennant trim hanging in front of recessed dark under-eave shadow
    # Pennant A at x=2..6 (5->3->1px tip at x=4)
    # Pennant B at x=10..14 (5->3->1px tip at x=12)
    # Scalloped valance notch at x in {7, 8, 9} and {15, 0, 1}
    pennant_y13 = [yel[4], grn[3], red[4], grn[2], yel[3]]
    pennant_b_y13 = [yel[4], stw[5], red[3], stw[4], yel[3]]

    for u, x in enumerate(range(2, 7)):
        grid[13][x] = pennant_y13[u]
    for u, x in enumerate(range(10, 15)):
        grid[13][x] = pennant_b_y13[u]
    for x in (7, 8, 15, 0):
        grid[13][x] = grn[1]
    for x in (9, 1):
        grid[13][x] = dw[2]

    # y=14: 3px tapered middle of triangular pennants + recessed eave shadow
    for x in range(16):
        grid[14][x] = dw[2]
    grid[14][3] = yel[4]
    grid[14][4] = grn[2]
    grid[14][5] = yel[3]

    grid[14][11] = yel[4]
    grid[14][12] = red[3]
    grid[14][13] = yel[3]

    # y=15: 1px sharp golden tassel tips at x=4 and x=12 over deep eave shadow
    for x in range(16):
        grid[15][x] = dw[1]
    grid[15][4] = yel[5]
    grid[15][12] = yel[5]

    for y in range(16):
        if grid[y][15] != grid[y][0]:
            raise ValueError(f"roof-m seam mismatch at row {y}: {grid[y][15]} != {grid[y][0]}")

    return grid


def build_roof_parts(pal: LoadedPalette) -> tuple[Image.Image, Image.Image, Image.Image]:
    R = pal.ramps
    dw = [rgba(c) for c in R["darkwood"]]
    ced = [rgba(c) for c in R["cedar"]]
    cha = [rgba(c) for c in R["cha"]]
    stw = [rgba(c) for c in R["straw"]]
    yel = [rgba(c) for c in R["yellow"]]
    grn = [rgba(c) for c in R["green"]]
    mid = [rgba(c) for c in R["midori"]]

    mid_grid = _roof_mid_row_colors(pal)

    # 1) wf-stall2-roof-m.png (16x16)
    im_m = Image.new("RGBA", (16, 16), TRANSPARENT)
    px_m = im_m.load()
    for y in range(16):
        for x in range(16):
            px_m[x, y] = mid_grid[y][x]

    # 2) wf-stall2-roof-l.png (16x16)
    # x=0 transparent; x=1..3 lashed birch/cedar left gable rafter & corner lashing; x=4..15 matches roof-m
    im_l = Image.new("RGBA", (16, 16), TRANSPARENT)
    px_l = im_l.load()
    for y in range(2, 16):
        for x in range(3, 16):
            px_l[x, y] = mid_grid[y][x]

    # Projecting lashed birch pole finial at y=1, x=1..3 (away from x=15 seam)
    px_l[1, 1] = dw[2]
    px_l[2, 1] = ced[5]
    px_l[3, 1] = dw[2]

    # Ridge X-lashing knot at y=2..4, x=1..3
    px_l[1, 2] = dw[2]
    px_l[2, 2] = yel[5]
    px_l[3, 2] = cha[4]

    px_l[1, 3] = dw[2]
    px_l[2, 3] = yel[4]
    px_l[3, 3] = cha[5]

    px_l[1, 4] = dw[2]
    px_l[2, 4] = cha[5]
    px_l[3, 4] = stw[4]

    # Left birch gable verge pole y=5..11 (NW sunlit)
    for y in range(5, 12):
        px_l[1, y] = dw[2]
        if y in (7, 10):
            px_l[2, y] = stw[4]  # canvas-to-rafter rope tie
            px_l[3, y] = cha[4]
        else:
            px_l[2, y] = ced[6] if y % 2 == 0 else ced[5]
            px_l[3, y] = mid[4] if y < 9 else grn[2]

    # Front eave lashing knot at y=12, x=1..3
    px_l[1, 12] = dw[2]
    px_l[2, 12] = yel[5]
    px_l[3, 12] = cha[5]

    # Left corner post bracket cap at y=13..15, x=1..2 (preserves Pennant A left golden trim at x=3!)
    px_l[1, 13] = dw[2]
    px_l[2, 13] = ced[5]
    px_l[3, 13] = yel[4]

    px_l[1, 14] = dw[2]
    px_l[2, 14] = ced[4]

    px_l[1, 15] = dw[1]
    px_l[2, 15] = ced[3]
    px_l[3, 15] = dw[1]

    # 3) wf-stall2-roof-r.png (16x16)
    # x=0..14 opaque for y=2..15, x=15 transparent; x=0..9 matches roof-m so col[0] == roof-m col[15]
    im_r = Image.new("RGBA", (16, 16), TRANSPARENT)
    px_r = im_r.load()
    for y in range(2, 16):
        for x in range(0, 12):
            px_r[x, y] = mid_grid[y][x]

    # Tucked SE-shaded green canvas margin at x=10..11 (replaces sliced right pennant cleanly)
    for y in range(5, 12):
        px_r[10, y] = grn[3] if y < 8 else grn[2]
        px_r[11, y] = mid[2] if y < 9 else mid[1]
    px_r[10, 12] = cha[5]
    px_r[11, 12] = cha[4]
    # Small 2px right corner green valance tab at x=10..11, y=13..15
    px_r[10, 13] = grn[2]
    px_r[11, 13] = grn[1]
    px_r[10, 14] = dw[2]
    px_r[11, 14] = dw[2]
    px_r[10, 15] = dw[1]
    px_r[11, 15] = dw[1]

    # Projecting lashed birch right pole finial at y=1, x=12..14
    px_r[12, 1] = dw[2]
    px_r[13, 1] = ced[4]
    px_r[14, 1] = dw[1]

    # Right ridge X-lashing knot at y=2..4, x=12..14
    px_r[12, 2] = cha[3]
    px_r[13, 2] = yel[4]
    px_r[14, 2] = dw[1]

    px_r[12, 3] = cha[4]
    px_r[13, 3] = stw[3]
    px_r[14, 3] = dw[1]

    px_r[12, 4] = stw[3]
    px_r[13, 4] = cha[3]
    px_r[14, 4] = dw[1]

    # Shaded right birch gable verge pole y=5..11
    for y in range(5, 12):
        if y in (7, 10):
            px_r[12, y] = cha[4]
            px_r[13, y] = stw[3]
        else:
            px_r[12, y] = ced[4] if y % 2 == 0 else ced[3]
            px_r[13, y] = ced[2]
        px_r[14, y] = dw[1]

    # Front right eave lashing knot at y=12, x=12..14
    px_r[12, 12] = cha[4]
    px_r[13, 12] = yel[4]
    px_r[14, 12] = dw[1]

    # Shaded right corner post bracket cap at y=13..15, x=12..14
    px_r[12, 13] = cha[3]
    px_r[13, 13] = ced[3]
    px_r[14, 13] = dw[1]

    px_r[12, 14] = dw[2]
    px_r[13, 14] = ced[2]
    px_r[14, 14] = dw[1]

    px_r[12, 15] = dw[1]
    px_r[13, 15] = ced[2]
    px_r[14, 15] = dw[1]

    return im_l, im_m, im_r


def _bay_mid_row_colors(pal: LoadedPalette) -> list[list[RGBA]]:
    """Build 16x32 RGBA grid for `wf-stall2-bay-m` with `col[15] == col[0]` on every row."""
    R = pal.ramps
    dw = [rgba(c) for c in R["darkwood"]]
    wd = [rgba(c) for c in R["wood"]]
    ced = [rgba(c) for c in R["cedar"]]
    cha = [rgba(c) for c in R["cha"]]
    stw = [rgba(c) for c in R["straw"]]
    yel = [rgba(c) for c in R["yellow"]]
    stn = [rgba(c) for c in R["stone"]]
    pav = [rgba(c) for c in R["pavement"]]

    grid: list[list[RGBA]] = [[TRANSPARENT for _ in range(16)] for _ in range(32)]

    # y=0..1: deep warm eave overhang shadow
    for x in range(16):
        grid[0][x] = dw[1]
        grid[1][x] = dw[2] if x not in (3, 11) else wd[2]

    # y=2..13: dark recessed frontier timber-and-wattle booth backdrop
    # Low contrast & zero darkest_rgb so foreground overlays read clearly
    v_stakes = {3, 11}
    h_rails = {5, 10}
    for y in range(2, 14):
        for x in range(16):
            if y in h_rails and x in v_stakes:
                grid[y][x] = wd[3]
            elif y in h_rails:
                grid[y][x] = dw[3]
            elif x in v_stakes:
                grid[y][x] = dw[3]
            else:
                if y in (2, 6, 11):
                    grid[y][x] = dw[2]
                elif (x + y) % 4 == 0 and x not in (0, 15):
                    grid[y][x] = wd[2]
                else:
                    grid[y][x] = wd[1]
        # Guarantee exact col[15] == col[0] across backdrop rows
        grid[y][15] = grid[y][0]

    # y=14..18: sturdy adze-hewn golden timber counter top + bright beveled front lip
    for x in range(16):
        grid[14][x] = dw[3] if x in (4, 12) else wd[3]
        grid[15][x] = cha[7] if x in (2, 3, 10, 11) else cha[6]
        grid[16][x] = cha[4] if x in (5, 13) else (cha[5] if x in (1, 9) else cha[6])
        grid[17][x] = cha[5] if x in (3, 11) else cha[6]
        grid[18][x] = cha[6] if x in (6, 14) else cha[7]

    # y=19..28: vertical hewn-timber counter front apron with lashed birch cross-pole (y=23..24)
    # 4px plank period: grooves at {2, 6, 10, 14}, shaded right edge at {1, 5, 9, 13},
    # main sunlit plank face at {0, 3, 4, 7, 8, 11, 12, 15} -> col[15] == col[0]!
    grooves = {2, 6, 10, 14}
    rhs_plank = {1, 5, 9, 13}

    # y=19: crisp overhang cast shadow below y=18 counter lip
    for x in range(16):
        grid[19][x] = dw[2] if x in grooves else cha[2]

    # y=20..22: upper vertical split-cedar planks
    for y in range(20, 23):
        for x in range(16):
            if x in grooves:
                grid[y][x] = wd[2]
            elif x in rhs_plank:
                grid[y][x] = cha[4] if y < 22 else cha[3]
            else:
                grid[y][x] = cha[5] if y < 22 else cha[4]

    # y=23..24: horizontal peeled-birch cross-rail with criss-cross hemp rope lashings at x in {5,6} & {13,14}
    for x in range(16):
        if x in (5, 13):
            grid[23][x] = yel[4]
            grid[24][x] = stw[3]
        elif x in (6, 14):
            grid[23][x] = stw[4]
            grid[24][x] = cha[3]
        else:
            grid[23][x] = ced[5]
            grid[24][x] = ced[3]

    # y=25: cast shadow under horizontal birch cross-rail
    for x in range(16):
        grid[25][x] = wd[2] if x in grooves else cha[3]

    # y=26..28: lower vertical split-cedar planks
    for y in range(26, 29):
        for x in range(16):
            if x in grooves:
                grid[y][x] = wd[2]
            elif x in rhs_plank:
                grid[y][x] = cha[3]
            else:
                grid[y][x] = cha[4]

    # y=29..30: heavy weathered timber sill beam + river-stone foundation chocks at x in {5,6,13,14}
    for x in range(16):
        if x in (5, 13):
            grid[29][x] = stn[4]
            grid[30][x] = stn[2]
        elif x in (6, 14):
            grid[29][x] = stn[3]
            grid[30][x] = stn[1]
        else:
            grid[29][x] = wd[4]
            grid[30][x] = wd[2]

    # y=31: grounded contact shadow (zero pure black)
    for x in range(16):
        grid[31][x] = pav[0]

    for y in range(32):
        if grid[y][15] != grid[y][0]:
            raise ValueError(f"bay-m seam mismatch at row {y}: {grid[y][15]} != {grid[y][0]}")

    return grid


def build_bay_parts(pal: LoadedPalette) -> tuple[Image.Image, Image.Image, Image.Image]:
    R = pal.ramps
    dw = [rgba(c) for c in R["darkwood"]]
    wd = [rgba(c) for c in R["wood"]]
    ced = [rgba(c) for c in R["cedar"]]
    cha = [rgba(c) for c in R["cha"]]
    stw = [rgba(c) for c in R["straw"]]
    yel = [rgba(c) for c in R["yellow"]]
    stn = [rgba(c) for c in R["stone"]]
    pav = [rgba(c) for c in R["pavement"]]

    mid_grid = _bay_mid_row_colors(pal)

    # 1) wf-stall2-bay-m.png (16x32)
    im_m = Image.new("RGBA", (16, 32), TRANSPARENT)
    px_m = im_m.load()
    for y in range(32):
        for x in range(16):
            px_m[x, y] = mid_grid[y][x]

    # 2) wf-stall2-bay-l.png (16x32)
    # x=0 transparent; x=1..3 lashed birch/cedar corner post; x=4..15 matches bay-m
    im_l = Image.new("RGBA", (16, 32), TRANSPARENT)
    px_l = im_l.load()
    for y in range(32):
        for x in range(4, 16):
            px_l[x, y] = mid_grid[y][x]

    for y in range(32):
        if y in (0, 1):
            px_l[1, y] = dw[1]
            px_l[2, y] = ced[3] if y == 0 else ced[4]
            px_l[3, y] = dw[2]
        elif 2 <= y <= 13:
            px_l[1, y] = dw[2]
            if y in (3, 4, 12, 13):
                # Hemp rope lashing collar on birch post
                px_l[2, y] = yel[4] if y in (3, 12) else stw[4]
                px_l[3, y] = cha[4] if y in (3, 12) else cha[3]
            else:
                px_l[2, y] = ced[6] if y not in (7, 10) else ced[4]
                px_l[3, y] = ced[4]
            if y not in (5, 10):
                px_l[4, y] = dw[2]
        elif 14 <= y <= 18:
            # Hewn counter mortised & lashed into left birch post
            px_l[1, y] = dw[2]
            if y == 14:
                px_l[2, y] = wd[4]
                px_l[3, y] = wd[3]
            elif y in (15, 16, 17):
                px_l[2, y] = ced[5] if y < 17 else ced[4]
                px_l[3, y] = cha[6]
            else:
                px_l[2, y] = cha[6]
                px_l[3, y] = yel[4]
        elif y == 19:
            px_l[1, y] = dw[2]
            px_l[2, y] = ced[3]
            px_l[3, y] = cha[2]
        elif 20 <= y <= 27:
            px_l[1, y] = dw[2]
            if y in (23, 24):
                px_l[2, y] = yel[4] if y == 23 else stw[4]
                px_l[3, y] = stw[4] if y == 23 else cha[3]
            else:
                px_l[2, y] = ced[5] if y < 25 else ced[4]
                px_l[3, y] = ced[3]
        elif 28 <= y <= 30:
            # River-stone footing block under left corner post
            px_l[1, y] = stn[2]
            px_l[2, y] = stn[5] if y == 28 else (stn[4] if y == 29 else stn[3])
            px_l[3, y] = stn[3] if y < 30 else stn[2]
        else:
            px_l[1, y] = pav[0]
            px_l[2, y] = pav[0]
            px_l[3, y] = pav[0]

    # 3) wf-stall2-bay-r.png (16x32)
    # x=0..14 opaque, x=15 transparent; x=0..11 matches bay-m; x=12..14 SE-shaded birch corner post
    im_r = Image.new("RGBA", (16, 32), TRANSPARENT)
    px_r = im_r.load()
    for y in range(32):
        for x in range(0, 12):
            px_r[x, y] = mid_grid[y][x]

    for y in range(20, 29):
        if y not in (23, 24):
            px_r[11, y] = cha[3] if y < 25 else cha[2]

    for y in range(32):
        if y in (0, 1):
            px_r[12, y] = dw[2]
            px_r[13, y] = ced[2]
            px_r[14, y] = dw[1]
        elif 2 <= y <= 13:
            if y in (3, 4, 12, 13):
                px_r[12, y] = stw[4] if y in (3, 12) else cha[4]
                px_r[13, y] = cha[3]
            else:
                px_r[12, y] = ced[4] if y not in (7, 10) else ced[3]
                px_r[13, y] = ced[2]
            px_r[14, y] = dw[1]
        elif 14 <= y <= 18:
            if y == 14:
                px_r[12, y] = wd[3]
                px_r[13, y] = ced[2]
            elif y in (15, 16, 17):
                px_r[12, y] = cha[5]
                px_r[13, y] = ced[3]
            else:
                px_r[12, y] = cha[6]
                px_r[13, y] = cha[5]
            px_r[14, y] = dw[1]
        elif y == 19:
            px_r[12, y] = cha[2]
            px_r[13, y] = wd[2]
            px_r[14, y] = dw[1]
        elif 20 <= y <= 27:
            if y in (23, 24):
                px_r[12, y] = stw[4] if y == 23 else cha[4]
                px_r[13, y] = cha[3] if y == 23 else cha[2]
            else:
                px_r[12, y] = ced[4] if y < 25 else ced[3]
                px_r[13, y] = ced[2]
            px_r[14, y] = dw[1]
        elif 28 <= y <= 30:
            # River-stone footing block under right corner post
            px_r[12, y] = stn[4] if y == 28 else (stn[3] if y == 29 else stn[2])
            px_r[13, y] = stn[2] if y < 30 else stn[1]
            px_r[14, y] = stn[1]
        else:
            px_r[12, y] = pav[0]
            px_r[13, y] = pav[0]
            px_r[14, y] = pav[0]

    return im_l, im_m, im_r


# =============================================================================
# Transparent Upper Overlays (16x32 each)
#   Eave zone: y=1..8 (within y=0..8)
#   Counter zone: y=11..17 (within y=11..18, keeping y=18 front counter lip bright)
# =============================================================================


def build_ov_apples(pal: LoadedPalette) -> Image.Image:
    """7. wf-stall2-ov-apples.png (16x32):
    Overflowing wicker baskets of red apples & golden pumpkins, hanging herb wreath.
    """
    cv = Canvas(16, 32, pal)

    # --- Eave (y=1..7, x=5..10): Hanging Woven Herb & Red-Berry Wreath (hollow ring) ---
    cv.set(7, 1, cv.c("straw", 4))
    cv.set(8, 1, cv.c("straw", 3))
    # Top bow & upper foliage ring (y=2..3)
    cv.set(6, 2, cv.c("green", 4))
    cv.set(7, 2, cv.c("red", 4))
    cv.set(8, 2, cv.c("red", 3))
    cv.set(9, 2, cv.c("green", 3))

    cv.set(5, 3, cv.c("green", 5))
    cv.set(6, 3, cv.c("green", 4))
    cv.set(9, 3, cv.c("foliage", 4))
    cv.set(10, 3, cv.c("green", 2))

    # Left & right wreath sides leaving (7..8, 3..5) transparent hollow center!
    cv.set(5, 4, cv.c("green", 4))
    cv.set(6, 4, cv.c("red", 4))
    cv.set(9, 4, cv.c("green", 3))
    cv.set(10, 4, cv.c("red", 3))

    cv.set(5, 5, cv.c("midori", 5))
    cv.set(6, 5, cv.c("green", 3))
    cv.set(9, 5, cv.c("green", 2))
    cv.set(10, 5, cv.c("midori", 3))

    # Lower wreath arch (y=6..7)
    cv.set(6, 6, cv.c("green", 3))
    cv.set(7, 6, cv.c("yellow", 4))
    cv.set(8, 6, cv.c("green", 3))
    cv.set(9, 6, cv.c("green", 2))
    cv.set(7, 7, cv.c("moss", 3))
    cv.set(8, 7, cv.c("green", 2))

    # --- Counter Left (x=3..8, y=11..17): Overflowing Wicker Basket of Crisp Red Apples ---
    # Pyramid of 2x2 shaded red apples + green leaf stem (clears bay-l corner post x=1..2!)
    cv.set(5, 11, cv.c("red", 5))
    cv.set(6, 11, cv.c("red", 4))
    cv.set(7, 11, cv.c("green", 4))

    cv.set(4, 12, cv.c("red", 5))
    cv.set(5, 12, cv.c("red", 3))
    cv.set(6, 12, cv.c("red", 5))
    cv.set(7, 12, cv.c("red", 3))

    cv.set(3, 13, cv.c("red", 4))
    cv.set(4, 13, cv.c("red", 3))
    cv.set(5, 13, cv.c("red", 5))
    cv.set(6, 13, cv.c("red", 4))
    cv.set(7, 13, cv.c("maple", 3))
    cv.set(8, 13, cv.c("red", 2))

    # Braided wicker basket rim (y=14) & checkered wicker body (y=15..16)
    rim_cols = [("yellow", 4), ("cha", 6), ("yellow", 4), ("cha", 5), ("yellow", 3), ("cha", 4)]
    for dx, (r, i) in enumerate(rim_cols):
        cv.set(3 + dx, 14, cv.c(r, i))

    for x in range(3, 9):
        even15 = (x % 2 == 1)
        cv.set(x, 15, cv.c("cha", 6) if (even15 and x < 7) else (cv.c("cha", 5) if even15 else cv.c("cha", 3)))
    for x in range(4, 8):
        even16 = (x % 2 == 0)
        cv.set(x, 16, cv.c("cha", 5) if (even16 and x < 7) else cv.c("cha", 3))
    cv.hline(4, 7, 17, cv.c("darkwood", 2))

    # --- Counter Right (x=9..14, y=11..17): Wicker Basket of Ribbed Golden Frontier Pumpkins ---
    # Curling green pumpkin stems (y=11)
    cv.set(11, 11, cv.c("green", 4))
    cv.set(12, 11, cv.c("moss", 3))

    # Plump ribbed golden-amber pumpkins (y=12..15)
    cv.set(10, 12, cv.c("yellow", 5))
    cv.set(11, 12, cv.c("orange", 5))
    cv.set(12, 12, cv.c("aka", 6))
    cv.set(13, 12, cv.c("orange", 4))

    cv.set(9, 13, cv.c("orange", 5))
    cv.set(10, 13, cv.c("yellow", 5))
    cv.set(11, 13, cv.c("aka", 5))     # pumpkin rib crease
    cv.set(12, 13, cv.c("orange", 5))  # center pumpkin lobe
    cv.set(13, 13, cv.c("aka", 4))     # pumpkin rib crease
    cv.set(14, 13, cv.c("orange", 3))

    cv.set(9, 14, cv.c("orange", 4))
    cv.set(10, 14, cv.c("aka", 6))
    cv.set(11, 14, cv.c("aka", 4))
    cv.set(12, 14, cv.c("aka", 6))
    cv.set(13, 14, cv.c("aka", 3))
    cv.set(14, 14, cv.c("aka", 4))

    # Shallow woven straw tray rim cradling the pumpkins (y=15..16)
    cv.set(9, 15, cv.c("straw", 5))
    cv.set(10, 15, cv.c("aka", 5))
    cv.set(11, 15, cv.c("aka", 4))
    cv.set(12, 15, cv.c("aka", 5))
    cv.set(13, 15, cv.c("straw", 4))
    cv.set(14, 15, cv.c("cha", 3))

    cv.set(10, 16, cv.c("straw", 4))
    cv.set(11, 16, cv.c("cha", 5))
    cv.set(12, 16, cv.c("straw", 3))
    cv.set(13, 16, cv.c("cha", 3))
    cv.hline(10, 13, 17, cv.c("darkwood", 2))

    return cv.im


def build_ov_herbs(pal: LoadedPalette) -> Image.Image:
    """8. wf-stall2-ov-herbs.png (16x32):
    Bundled wild frontier herbs, glowing green elixir bottles & mortar.
    """
    cv = Canvas(16, 32, pal)

    # --- Eave (y=1..8, x=2..13): Drying Rod with 3 Hanging Bundled Wild Herb Bouquets ---
    cv.hline(2, 13, 1, cv.c("straw", 3))
    cv.set(3, 1, cv.c("straw", 5))
    cv.set(7, 1, cv.c("straw", 5))
    cv.set(12, 1, cv.c("straw", 4))

    # Left bouquet (x=2..4, y=2..7): emerald medicinal Hyrule-herb bundle
    cv.set(3, 2, cv.c("red", 3))      # red twine tie
    cv.set(2, 3, cv.c("green", 4))
    cv.set(3, 3, cv.c("green", 3))
    cv.set(4, 3, cv.c("midori", 4))
    cv.set(2, 4, cv.c("green", 5))
    cv.set(3, 4, cv.c("green", 4))
    cv.set(4, 4, cv.c("green", 2))
    cv.set(2, 5, cv.c("midori", 5))
    cv.set(3, 5, cv.c("green", 3))
    cv.set(4, 5, cv.c("foliage", 3))
    cv.set(2, 6, cv.c("green", 4))
    cv.set(4, 6, cv.c("green", 2))
    cv.set(3, 7, cv.c("green", 3))

    # Center bouquet (x=6..9, y=2..8): wild pink/lavender fairy-blossom herb bundle
    cv.set(7, 2, cv.c("yellow", 4))
    cv.set(8, 2, cv.c("cha", 5))
    cv.set(6, 3, cv.c("moss", 4))
    cv.set(7, 3, cv.c("green", 3))
    cv.set(8, 3, cv.c("moss", 3))
    cv.set(6, 4, cv.c("green", 4))
    cv.set(7, 4, cv.c("pink", 4))
    cv.set(8, 4, cv.c("green", 3))
    cv.set(9, 4, cv.c("moss", 2))
    cv.set(6, 5, cv.c("pink", 5))
    cv.set(7, 5, cv.c("green", 4))
    cv.set(8, 5, cv.c("pink", 4))
    cv.set(9, 5, cv.c("pink", 3))
    cv.set(6, 6, cv.c("pink", 4))
    cv.set(7, 6, cv.c("pink", 5))
    cv.set(8, 6, cv.c("pink", 3))
    cv.set(7, 7, cv.c("pink", 4))
    cv.set(8, 7, cv.c("pink", 2))
    cv.set(7, 8, cv.c("pink", 3))

    # Right bouquet (x=11..13, y=2..7): golden chamomile & sun-dried frontier sage
    cv.set(12, 2, cv.c("straw", 4))
    cv.set(11, 3, cv.c("moss", 4))
    cv.set(12, 3, cv.c("moss", 3))
    cv.set(13, 3, cv.c("moss", 2))
    cv.set(11, 4, cv.c("yellow", 5))
    cv.set(12, 4, cv.c("moss", 4))
    cv.set(13, 4, cv.c("orange", 4))
    cv.set(11, 5, cv.c("orange", 5))
    cv.set(12, 5, cv.c("yellow", 5))
    cv.set(13, 5, cv.c("yellow", 3))
    cv.set(11, 6, cv.c("yellow", 4))
    cv.set(13, 6, cv.c("orange", 3))
    cv.set(12, 7, cv.c("yellow", 4))

    # --- Counter Left-Center (x=2..8, y=11..17): 2 Glowing Green Elixir Glass Bottles ---
    # Bottle 1 (x=2..5, y=11..16): round-bellied glowing emerald elixir flask
    cv.set(3, 11, cv.c("cha", 6))     # cork stopper
    cv.set(4, 11, cv.c("cha", 4))
    cv.set(3, 12, cv.c("coolwhite", 5))  # glass lip
    cv.set(4, 12, cv.c("glass", 5))

    cv.set(2, 13, cv.c("white", 6))   # bright glass specular glint
    cv.set(3, 13, cv.c("green", 5))   # glowing lime-emerald core
    cv.set(4, 13, cv.c("foliage", 5))
    cv.set(5, 13, cv.c("glass", 4))

    cv.set(2, 14, cv.c("green", 5))
    cv.set(3, 14, cv.c("foliage", 6))  # radiant potion glow
    cv.set(4, 14, cv.c("green", 4))
    cv.set(5, 14, cv.c("green", 2))

    cv.set(2, 15, cv.c("foliage", 5))
    cv.set(3, 15, cv.c("green", 4))
    cv.set(4, 15, cv.c("foliage", 4))
    cv.set(5, 15, cv.c("green", 1))

    cv.set(3, 16, cv.c("green", 3))
    cv.set(4, 16, cv.c("foliage", 3))

    # Bottle 2 (x=6..8, y=12..16): slender glowing jade-teal elixir phial
    cv.set(7, 12, cv.c("cha", 5))     # cork
    cv.set(7, 13, cv.c("glass", 6))   # slender neck
    cv.set(6, 14, cv.c("white", 6))
    cv.set(7, 14, cv.c("teal", 5))
    cv.set(8, 14, cv.c("teal", 3))
    cv.set(6, 15, cv.c("foliage", 5))
    cv.set(7, 15, cv.c("teal", 4))
    cv.set(8, 15, cv.c("teal", 2))
    cv.set(6, 16, cv.c("teal", 3))
    cv.set(7, 16, cv.c("teal", 2))
    cv.hline(2, 8, 17, cv.c("darkwood", 2))

    # --- Counter Right (x=10..14, y=12..17): Carved Stone Mortar & Pestle with Crushed Herbs ---
    # Wooden/bone pestle angled out of mortar
    cv.set(14, 12, cv.c("yellow", 5))
    cv.set(13, 13, cv.c("cha", 6))
    # Crushed bright green herb paste inside rim
    cv.set(11, 13, cv.c("green", 5))
    cv.set(12, 13, cv.c("green", 4))
    # Thick carved stone mortar bowl (y=14..16)
    cv.set(10, 14, cv.c("stone", 6))
    cv.set(11, 14, cv.c("stone", 5))
    cv.set(12, 14, cv.c("green", 3))
    cv.set(13, 14, cv.c("stone", 4))
    cv.set(14, 14, cv.c("stone", 3))

    cv.set(10, 15, cv.c("stone", 5))
    cv.set(11, 15, cv.c("stone", 4))
    cv.set(12, 15, cv.c("stone", 3))
    cv.set(13, 15, cv.c("stone", 3))
    cv.set(14, 15, cv.c("stone", 2))

    cv.set(11, 16, cv.c("stone", 3))
    cv.set(12, 16, cv.c("stone", 2))
    cv.set(13, 16, cv.c("stone", 1))
    cv.hline(10, 13, 17, cv.c("darkwood", 2))

    return cv.im


def build_ov_arrows(pal: LoadedPalette) -> Image.Image:
    """9. wf-stall2-ov-arrows.png (16x32):
    Quiver of feathered arrows, wooden travel shield, leather traveler satchel.
    """
    cv = Canvas(16, 32, pal)

    # --- Eave (y=1..8, x=5..11): Hanging Iron-Rimmed Wooden Traveler's Shield ---
    cv.set(8, 1, cv.c("cha", 4))  # hanging leather strap

    # y=2: curved steel top rim
    cv.set(6, 2, cv.c("steel", 6))
    cv.set(7, 2, cv.c("steel", 5))
    cv.set(8, 2, cv.c("steel", 5))
    cv.set(9, 2, cv.c("steel", 4))
    cv.set(10, 2, cv.c("steel", 3))

    # y=3..6: wooden shield face with frontier blue/crimson crest & central steel boss
    cv.set(5, 3, cv.c("steel", 6))
    cv.set(6, 3, cv.c("cha", 6))
    cv.set(7, 3, cv.c("blue", 4))
    cv.set(8, 3, cv.c("cha", 5))
    cv.set(9, 3, cv.c("blue", 3))
    cv.set(10, 3, cv.c("cha", 4))
    cv.set(11, 3, cv.c("steel", 3))

    cv.set(5, 4, cv.c("steel", 5))
    cv.set(6, 4, cv.c("cha", 5))
    cv.set(7, 4, cv.c("cha", 6))
    cv.set(8, 4, cv.c("white", 6))   # gleaming top of central steel boss
    cv.set(9, 4, cv.c("cha", 4))
    cv.set(10, 4, cv.c("cha", 3))
    cv.set(11, 4, cv.c("steel", 3))

    cv.set(5, 5, cv.c("steel", 4))
    cv.set(6, 5, cv.c("red", 4))     # painted frontier wing motif
    cv.set(7, 5, cv.c("steel", 5))
    cv.set(8, 5, cv.c("steel", 4))   # central boss lower bevel
    cv.set(9, 5, cv.c("cha", 4))
    cv.set(10, 5, cv.c("red", 3))
    cv.set(11, 5, cv.c("steel", 2))

    cv.set(5, 6, cv.c("steel", 4))
    cv.set(6, 6, cv.c("cha", 5))
    cv.set(7, 6, cv.c("cha", 4))
    cv.set(8, 6, cv.c("yellow", 4))  # lower brass stud
    cv.set(9, 6, cv.c("cha", 3))
    cv.set(10, 6, cv.c("cha", 2))
    cv.set(11, 6, cv.c("steel", 2))

    # y=7..8: heater-shield tapered lower rim & point
    cv.set(6, 7, cv.c("steel", 4))
    cv.set(7, 7, cv.c("cha", 4))
    cv.set(8, 7, cv.c("cha", 3))
    cv.set(9, 7, cv.c("cha", 2))
    cv.set(10, 7, cv.c("steel", 2))

    cv.set(7, 8, cv.c("steel", 3))
    cv.set(8, 8, cv.c("steel", 2))
    cv.set(9, 8, cv.c("steel", 1))

    # --- Counter Left (x=1..6, y=11..17): Leather Quiver of White-Feathered Arrows ---
    # 3 crisp white-fletched arrow tails fanning out of quiver top (y=11..13)
    cv.set(1, 11, cv.c("white", 6))
    cv.set(3, 11, cv.c("white", 6))
    cv.set(5, 11, cv.c("cream", 5))

    cv.set(1, 12, cv.c("cream", 5))
    cv.set(2, 12, cv.c("red", 4))     # red fletching silk binding
    cv.set(3, 12, cv.c("white", 5))
    cv.set(4, 12, cv.c("red", 3))
    cv.set(5, 12, cv.c("white", 6))
    cv.set(6, 12, cv.c("cream", 4))

    cv.set(2, 13, cv.c("yellow", 4))  # cedar arrow shafts entering quiver mouth
    cv.set(3, 13, cv.c("cha", 6))
    cv.set(4, 13, cv.c("yellow", 4))
    cv.set(5, 13, cv.c("red", 3))

    # Stitched russet-leather quiver cylinder with brass throat band (y=14..16)
    cv.set(2, 14, cv.c("yellow", 5))
    cv.set(3, 14, cv.c("yellow", 4))
    cv.set(4, 14, cv.c("cha", 6))
    cv.set(5, 14, cv.c("cha", 4))

    cv.set(2, 15, cv.c("aka", 5))
    cv.set(3, 15, cv.c("aka", 4))
    cv.set(4, 15, cv.c("cha", 4))
    cv.set(5, 15, cv.c("cha", 3))
    cv.set(6, 15, cv.c("steel", 6))   # spare steel broadhead arrow resting beside quiver

    cv.set(2, 16, cv.c("aka", 4))
    cv.set(3, 16, cv.c("cha", 4))
    cv.set(4, 16, cv.c("cha", 3))
    cv.set(5, 16, cv.c("cha", 2))
    cv.set(6, 16, cv.c("steel", 4))
    cv.hline(2, 6, 17, cv.c("darkwood", 2))

    # --- Counter Right (x=8..14, y=12..17): Buckled Leather Traveler Satchel & Rolled Cloak ---
    # Rolled forest-green travel bedroll strapped atop satchel (y=12)
    cv.set(9, 12, cv.c("green", 4))
    cv.set(10, 12, cv.c("cha", 6))    # leather cinch strap
    cv.set(11, 12, cv.c("green", 3))
    cv.set(12, 12, cv.c("cha", 5))    # leather cinch strap
    cv.set(13, 12, cv.c("midori", 3))

    # Plump leather traveler satchel flap & brass buckle (y=13..16)
    cv.set(8, 13, cv.c("cha", 6))
    cv.set(9, 13, cv.c("cha", 6))
    cv.set(10, 13, cv.c("cha", 5))
    cv.set(11, 13, cv.c("cha", 5))
    cv.set(12, 13, cv.c("cha", 5))
    cv.set(13, 13, cv.c("cha", 4))
    cv.set(14, 13, cv.c("cha", 3))

    cv.set(8, 14, cv.c("cha", 5))
    cv.set(9, 14, cv.c("aka", 5))
    cv.set(10, 14, cv.c("cha", 5))
    cv.set(11, 14, cv.c("yellow", 5))  # gleaming brass center buckle!
    cv.set(12, 14, cv.c("cha", 4))
    cv.set(13, 14, cv.c("aka", 4))
    cv.set(14, 14, cv.c("cha", 3))

    cv.set(8, 15, cv.c("cha", 4))
    cv.set(9, 15, cv.c("yellow", 4))   # left strap buckle stud
    cv.set(10, 15, cv.c("cha", 3))
    cv.set(11, 15, cv.c("cha", 4))
    cv.set(12, 15, cv.c("cha", 3))
    cv.set(13, 15, cv.c("yellow", 3))  # right strap buckle stud
    cv.set(14, 15, cv.c("cha", 2))

    cv.set(8, 16, cv.c("cha", 3))
    cv.set(9, 16, cv.c("cha", 3))
    cv.set(10, 16, cv.c("cha", 4))
    cv.set(11, 16, cv.c("cha", 3))
    cv.set(12, 16, cv.c("cha", 3))
    cv.set(13, 16, cv.c("cha", 2))
    cv.set(14, 16, cv.c("cha", 2))
    cv.hline(8, 14, 17, cv.c("darkwood", 2))

    return cv.im


def build_ov_fish(pal: LoadedPalette) -> Image.Image:
    """10. wf-stall2-ov-fish.png (16x32):
    Fresh river trout & glowing blue pearls in wet wooden trough + reed banner.
    """
    cv = Canvas(16, 32, pal)

    # --- Eave (y=1..7, x=3..11): Hanging Woven Reed Angler's Banner (clears bay-r post x=12..14!) ---
    # Driftwood hanger bar (y=1)
    cv.hline(3, 11, 1, cv.c("cedar", 5))
    cv.set(4, 1, cv.c("straw", 5))
    cv.set(10, 1, cv.c("straw", 4))
    cv.set(11, 1, cv.c("cedar", 3))

    # Woven reed mat body (x=4..10, y=2..5) with painted blue river-wave & fish emblem
    for x in range(4, 11):
        cv.set(x, 2, cv.c("straw", 5) if x < 8 else cv.c("straw", 4))

    cv.set(4, 3, cv.c("straw", 5))
    cv.set(5, 3, cv.c("blue", 4))
    cv.set(6, 3, cv.c("teal", 4))
    cv.set(7, 3, cv.c("straw", 4))
    cv.set(8, 3, cv.c("blue", 3))
    cv.set(9, 3, cv.c("glass", 5))
    cv.set(10, 3, cv.c("straw", 3))

    cv.set(4, 4, cv.c("straw", 4))
    cv.set(5, 4, cv.c("teal", 3))
    cv.set(6, 4, cv.c("blue", 4))
    cv.set(7, 4, cv.c("blue", 3))
    cv.set(8, 4, cv.c("teal", 4))
    cv.set(9, 4, cv.c("blue", 2))
    cv.set(10, 4, cv.c("straw", 3))

    for x in range(4, 11):
        cv.set(x, 5, cv.c("straw", 4) if (x % 2 == 0 and x < 9) else cv.c("straw", 3))

    # Fringed woven reed tassels at y=6..7
    for x in (4, 6, 8, 10):
        cv.set(x, 6, cv.c("yellow", 4) if x < 8 else cv.c("straw", 3))
    for x in (5, 7, 9):
        cv.set(x, 6, cv.c("straw", 2))
    cv.set(4, 7, cv.c("straw", 3))
    cv.set(8, 7, cv.c("straw", 3))

    # --- Counter (x=1..12, y=11..17): Wet Wooden Trough with River Trout & Glowing Blue Pearls ---
    # Tucks cleanly inside bay-r right post (x=12..14) while keeping broad water bed!
    cv.hline(1, 12, 12, cv.c("wood", 4))
    cv.set(1, 12, cv.c("cedar", 5))
    cv.set(12, 12, cv.c("wood", 3))

    # Shimmering cool river water interior (x=2..11, y=13..14)
    cv.rect(2, 13, 11, 14, cv.c("glass", 2))
    cv.set(2, 13, cv.c("glass", 5))   # wet water ripple glint
    cv.set(8, 14, cv.c("glass", 4))

    # Plump Spotted River Trout arching across left-center of trough (x=2..8, y=11..14)
    cv.set(4, 11, cv.c("teal", 4))    # dorsal fin & olive-teal back
    cv.set(5, 11, cv.c("green", 3))
    cv.set(3, 12, cv.c("teal", 4))
    cv.set(4, 12, cv.c("teal", 5))
    cv.set(5, 12, cv.c("teal", 3))
    cv.set(6, 12, cv.c("midori", 4))
    cv.set(8, 12, cv.c("teal", 4))    # upper fork of tail fin

    cv.set(2, 13, cv.c("teal", 4))    # trout snout
    cv.set(3, 13, cv.c("ink", 1))     # crisp trout eye
    cv.set(4, 13, cv.c("pink", 5))    # signature rainbow-trout salmon lateral stripe
    cv.set(5, 13, cv.c("pink", 4))
    cv.set(6, 13, cv.c("orange", 4))
    cv.set(7, 13, cv.c("teal", 4))    # tail stalk
    cv.set(8, 13, cv.c("teal", 2))

    cv.set(3, 14, cv.c("coolwhite", 5))  # gleaming wet silver trout belly
    cv.set(4, 14, cv.c("white", 6))
    cv.set(5, 14, cv.c("coolwhite", 4))
    cv.set(6, 14, cv.c("glass", 5))
    cv.set(8, 14, cv.c("teal", 3))       # lower fork of tail fin

    # Glowing Blue River Pearls on right side of wet trough (x=9..11, y=12..14)
    # Pearl 1 (2x2 luminous orb at x=9..10, y=12..13)
    cv.set(9, 12, cv.c("white", 6))
    cv.set(10, 12, cv.c("glass", 6))
    cv.set(9, 13, cv.c("blue", 5))
    cv.set(10, 13, cv.c("blue", 3))

    # Pearl 2 (2x2 luminous orb at x=10..11, y=13..14)
    cv.set(10, 13, cv.c("white", 6))
    cv.set(11, 13, cv.c("blue", 5))
    cv.set(10, 14, cv.c("glass", 6))
    cv.set(11, 14, cv.c("blue", 4))

    # Smaller pearl glint at (9, 14)
    cv.set(9, 14, cv.c("glass", 6))

    # Trough side walls (x=1, x=12 at y=13..14) & damp timber front wall with iron bands (y=15..16)
    cv.set(1, 13, cv.c("cha", 5))
    cv.set(1, 14, cv.c("cha", 5))
    cv.set(12, 13, cv.c("cha", 3))
    cv.set(12, 14, cv.c("cha", 3))

    for x in range(1, 13):
        if x in (2, 11):
            cv.set(x, 15, cv.c("steel", 4))  # riveted iron corner strap
            cv.set(x, 16, cv.c("steel", 2))
        elif x in (5, 9):
            cv.set(x, 15, cv.c("glass", 5))  # wet water droplet sheen spilling over front lip
            cv.set(x, 16, cv.c("glass", 3))
        else:
            cv.set(x, 15, cv.c("cedar", 5) if x < 8 else cv.c("cedar", 4))
            cv.set(x, 16, cv.c("wood", 4) if x < 8 else cv.c("wood", 3))

    cv.hline(1, 12, 17, cv.c("darkwood", 2))

    return cv.im


# =============================================================================
# Lower Courtyard Snap: Camp Seating (32x32)
# =============================================================================


def build_seat_camp(pal: LoadedPalette) -> Image.Image:
    """11. wf-stall2-seat-camp.png (32x32, lower courtyard snap):
    Rustic hewn-log traveler bench + wooden trail-post lantern + woven basket +
    grounded contact shadow.
    """
    cv = Canvas(32, 32, pal)

    # =========================================================================
    # 1. Grounded Contact Shadows (NO #000000; uses pavement[0] & asphalt[1])
    # =========================================================================
    # Trail-post base shadow (x=2..7, y=26..27)
    cv.hline(2, 7, 26, cv.c("pavement", 0))
    cv.hline(3, 6, 27, cv.c("asphalt", 1))

    # Hewn-log bench shadow (x=9..24, y=23..25)
    cv.rect(10, 23, 23, 25, cv.c("pavement", 0))
    cv.hline(9, 24, 24, cv.c("asphalt", 1))

    # Woven basket shadow (x=23..30, y=27..28)
    cv.hline(24, 29, 27, cv.c("pavement", 0))
    cv.hline(24, 29, 28, cv.c("asphalt", 1))

    # =========================================================================
    # 2. Wooden Trail-Post Lantern (x=2..10, y=2..26)
    # =========================================================================
    # Vertical hewn cedar trail post (x=3..5, y=2..25)
    cv.set(3, 2, cv.c("cedar", 6))
    cv.set(4, 2, cv.c("cedar", 5))
    cv.set(5, 2, cv.c("cedar", 3))
    for y in range(3, 26):
        if y in (4, 5):
            # Hemp rope lashing knot at cross-arm joint
            cv.set(3, y, cv.c("yellow", 4))
            cv.set(4, y, cv.c("straw", 4))
            cv.set(5, y, cv.c("cha", 4))
        else:
            cv.set(3, y, cv.c("cedar", 5) if y % 4 != 0 else cv.c("cedar", 6))
            cv.set(4, y, cv.c("cha", 5) if y < 20 else cv.c("cha", 4))
            cv.set(5, y, cv.c("wood", 3) if y < 20 else cv.c("wood", 2))

    # Horizontal cantilevered cross-arm (x=2..9, y=4) + diagonal wooden knee brace
    cv.set(2, 4, cv.c("cedar", 5))
    cv.hline(6, 9, 4, cv.c("cha", 6))
    cv.set(9, 4, cv.c("cha", 4))
    cv.hline(6, 8, 5, cv.c("wood", 3))
    cv.set(6, 6, cv.c("cha", 4))  # diagonal brace (5,7)->(6,6)
    cv.set(5, 7, cv.c("cha", 3))

    # River-stone footing chocks around trail-post base (x=2..6, y=24..26)
    cv.set(2, 24, cv.c("stone", 4))
    cv.set(2, 25, cv.c("stone", 3))
    cv.set(3, 25, cv.c("stone", 5))
    cv.set(4, 25, cv.c("stone", 3))
    cv.set(5, 25, cv.c("stone", 2))
    cv.set(6, 25, cv.c("stone", 3))
    cv.set(3, 26, cv.c("stone", 2))
    cv.set(6, 26, cv.c("stone", 1))

    # Hanging Iron & Warm Amber Trail Lantern (x=6..10, y=5..12)
    cv.set(8, 5, cv.c("steel", 4))    # iron suspension ring
    cv.hline(7, 9, 6, cv.c("kuro", 3))
    cv.set(7, 6, cv.c("steel", 5))    # NW metallic roof glint
    cv.hline(6, 10, 7, cv.c("kuro", 2))
    cv.set(6, 7, cv.c("steel", 4))

    # Glowing golden-amber lantern glass chamber (y=8..10, x=6..10)
    cv.set(6, 8, cv.c("kuro", 3))
    cv.set(7, 8, cv.c("yellow", 5))
    cv.set(8, 8, cv.c("orange", 5))
    cv.set(9, 8, cv.c("orange", 4))
    cv.set(10, 8, cv.c("kuro", 2))

    cv.set(6, 9, cv.c("kuro", 3))
    cv.set(7, 9, cv.c("yellow", 5))   # bright candle flame core
    cv.set(8, 9, cv.c("yellow", 5))
    cv.set(9, 9, cv.c("aka", 6))
    cv.set(10, 9, cv.c("kuro", 2))

    cv.set(6, 10, cv.c("kuro", 2))
    cv.set(7, 10, cv.c("orange", 5))
    cv.set(8, 10, cv.c("aka", 6))
    cv.set(9, 10, cv.c("aka", 4))
    cv.set(10, 10, cv.c("kuro", 1))

    # Lantern iron base pan (y=11..12)
    cv.hline(7, 9, 11, cv.c("kuro", 2))
    cv.set(8, 12, cv.c("kuro", 1))

    # =========================================================================
    # 3. Rustic Hewn-Log Traveler Bench (x=9..24, y=14..24)
    # =========================================================================
    # Two sturdy notched cross-log trestle supports underneath (x=11..13 & x=20..22, y=20..24)
    for lx in (11, 20):
        for y in range(20, 24):
            cv.set(lx, y, cv.c("cedar", 5) if y < 22 else cv.c("cedar", 4))
            cv.set(lx + 1, y, cv.c("cha", 4) if y < 23 else cv.c("wood", 3))
            cv.set(lx + 2, y, cv.c("wood", 2))
    # Under-seat recessed stretcher shadow at y=21
    cv.hline(14, 19, 21, cv.c("wood", 2))

    # Split half-log bench seat in 3/4 view (x=9..24, y=14..20)
    # y=14: dark bark top-back edge
    cv.hline(10, 23, 14, cv.c("wood", 4))
    cv.set(10, 14, cv.c("cedar", 5))

    # Left & right D-shaped hewn log end-grain cheeks (x=9 and x=24, y=15..19)
    for y in range(15, 20):
        cv.set(9, y, cv.c("cedar", 6) if y < 18 else cv.c("cedar", 4))
        cv.set(24, y, cv.c("cha", 4) if y < 18 else cv.c("wood", 2))

    # y=15..18: planed golden heartwood seat plane (x=10..23)
    for y in range(15, 19):
        for x in range(10, 24):
            if y == 15:
                col = cv.c("yellow", 4) if x < 17 else cv.c("cha", 7)
            elif y == 16:
                col = cv.c("cha", 7) if (x not in (13, 14)) else cv.c("cha", 6)
            elif y == 17:
                col = cv.c("cha", 5) if x in (12, 16) else cv.c("cha", 6)
            else:
                col = cv.c("cha", 7) if x < 18 else cv.c("cha", 6)
            cv.set(x, y, col)

    # y=19..20: rounded rough-bark front face of split log (x=10..23)
    for x in range(10, 24):
        cv.set(x, 19, cv.c("cha", 4) if x % 3 != 0 else cv.c("wood", 4))
        cv.set(x, 20, cv.c("wood", 3) if x < 19 else cv.c("wood", 2))

    # Folded Forest-Green Traveler's Blanket Draped Across Right Side of Log Bench (x=18..22, y=14..20)
    cv.hline(18, 22, 14, cv.c("green", 4))
    for y in range(15, 19):
        cv.set(18, y, cv.c("green", 4))
        cv.set(19, y, cv.c("green", 3))
        cv.set(20, y, cv.c("midori", 4))
        cv.set(21, y, cv.c("green", 3))
        cv.set(22, y, cv.c("green", 2))
    # Blanket front fold & golden woven fringe hanging over front bark face (y=19..20)
    cv.hline(18, 22, 19, cv.c("green", 2))
    cv.set(18, 19, cv.c("green", 3))
    for x in range(18, 23):
        cv.set(x, 20, cv.c("yellow", 4) if x % 2 == 0 else cv.c("green", 1))

    # =========================================================================
    # 4. Woven Traveler Supply Basket Beside Bench (x=23..30, y=18..27)
    # =========================================================================
    # Rolled parchment trail map + fresh green supplies peeking out of basket (y=18..20)
    cv.set(25, 18, cv.c("yellow", 5))
    cv.set(26, 18, cv.c("straw", 5))
    cv.set(25, 19, cv.c("straw", 5))
    cv.set(26, 19, cv.c("red", 4))     # red map scroll ribbon
    cv.set(27, 19, cv.c("green", 4))
    cv.set(28, 19, cv.c("green", 3))

    cv.set(24, 20, cv.c("straw", 4))
    cv.set(25, 20, cv.c("yellow", 5))
    cv.set(26, 20, cv.c("straw", 4))
    cv.set(27, 20, cv.c("green", 4))
    cv.set(28, 20, cv.c("midori", 3))
    cv.set(29, 20, cv.c("cha", 4))

    # Braided wicker rim (y=21, x=23..30)
    basket_rim = [
        ("yellow", 4),
        ("cha", 7),
        ("yellow", 4),
        ("cha", 6),
        ("yellow", 3),
        ("cha", 5),
        ("cha", 5),
        ("cha", 3),
    ]
    for dx, (r, i) in enumerate(basket_rim):
        cv.set(23 + dx, 21, cv.c(r, i))

    # Checkered woven wicker body (y=22..25, x=23..30 -> tapering to x=24..29 at y=25..26)
    for y in (22, 23, 24):
        for x in range(23, 31):
            even = ((x + y) % 2 == 0)
            if x <= 25:
                col = cv.c("cha", 7) if even else cv.c("cha", 5)
            elif x <= 28:
                col = cv.c("cha", 6) if even else cv.c("cha", 4)
            else:
                col = cv.c("cha", 4) if even else cv.c("cha", 2)
            cv.set(x, y, col)

    for x in range(24, 30):
        even = ((x + 25) % 2 == 0)
        col = cv.c("cha", 5) if (even and x <= 26) else (cv.c("cha", 4) if even else cv.c("cha", 2))
        cv.set(x, 25, col)

    cv.hline(24, 29, 26, cv.c("cha", 3))
    cv.set(28, 26, cv.c("cha", 2))
    cv.set(29, 26, cv.c("darkwood", 2))

    return cv.im


# =============================================================================
# Mechanical Verification & 4x Composite Preview
# =============================================================================


def verify_seams_and_overlays(
    roof_l: Image.Image,
    roof_m: Image.Image,
    roof_r: Image.Image,
    bay_l: Image.Image,
    bay_m: Image.Image,
    bay_r: Image.Image,
    overlays: list[tuple[str, Image.Image]],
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
        if a_diff != 0 or c_diff != 0:
            raise ValueError(f"Horizontal seam failure on {name}: alpha={a_diff}, rgbRows={c_diff}")

    v_alpha_mismatches = 0
    for name, top_a, bot_a in v_pairs:
        va_diff = int(((top_a == 255) != (bot_a == 255)).sum())
        v_alpha_mismatches += va_diff
        print(f"  vjoin {name:<23} alphaMismatches={va_diff}")
        if va_diff != 0:
            raise ValueError(f"Vertical alpha seam failure on {name}: alpha={va_diff}")

    for fname, im in overlays:
        if im.size != (16, 32):
            raise ValueError(f"{fname}: expected (16, 32), got {im.size}")
        arr = np.asarray(im)
        total_px = 16 * 32
        trans_px = int((arr[:, :, 3] == 0).sum())
        trans_ratio = trans_px / total_px
        if trans_ratio < 0.45:
            raise ValueError(f"{fname}: transparent ratio {trans_ratio:.3f} < 0.45")
        # Check clean zone alignment: eave (y=0..8) and counter (y=11..18)
        outside_mask = np.zeros((32, 16), dtype=bool)
        outside_mask[0, :] = True        # top seam row
        outside_mask[9:11, :] = True     # interior separation gap between hanging & counter
        outside_mask[19:32, :] = True    # front counter apron kept clean
        outside_mask[:, 0] = True        # left outer edge
        outside_mask[:, 15] = True       # right outer edge
        stray = int(((arr[:, :, 3] != 0) & outside_mask).sum())
        if stray != 0:
            raise ValueError(f"{fname}: {stray} stray opaque pixels outside eave/counter alignment zones")
        print(f"  overlay {fname:<24} transparent={trans_px}/{total_px} ({trans_ratio * 100:.1f}%) zoneAligned=True")

    return {
        "alphaMismatches": alpha_mismatches,
        "verticalAlphaMismatches": v_alpha_mismatches,
        "rgbSeamMismatches": rgb_seam_mismatches,
    }


def render_preview_4x(
    pal: LoadedPalette,
    roof_l: Image.Image,
    roof_m: Image.Image,
    roof_r: Image.Image,
    bay_l: Image.Image,
    bay_m: Image.Image,
    bay_r: Image.Image,
    overlays: list[tuple[str, Image.Image]],
    seat_camp: Image.Image,
    out_path: Path,
) -> None:
    """Render 4x nearest-neighbor composite showing:
      - Left: 4x3 assembled stall (64x48) with all 4 overlays + 32x32 camp seating
              snapped in the courtyard below on dark neutral ground
      - Top Right: 3x3 bare structural stall (48x48) showing unobstructed seams
      - Bottom Right: Raw transparent overlays (4x 16x32) + raw 32x32 camp seating on subtle 2-tone dark checker
    """
    scene_w, scene_h = 188, 96
    ground_a = rgba(pal.ramps["tarmac"][0])   # dark neutral ground (#2a2838)
    ground_b = rgba(pal.ramps["tarmac"][1])   # subtle dark ground variation (#3a3848)
    bg = Image.new("RGBA", (scene_w, scene_h), ground_a)
    draw = ImageDraw.Draw(bg)

    for y in range(scene_h):
        for x in range(scene_w):
            if (x + y * 3) % 13 == 0:
                bg.putpixel((x, y), ground_b)

    # 1) Left panel (x=6..69, y=4..51): 4x3 assembled stall with all 4 overlays
    roof_4 = [roof_l, roof_m, roof_m, roof_r]
    bay_4 = [bay_l, bay_m, bay_m, bay_r]
    for col in range(4):
        tx = 6 + col * 16
        bg.alpha_composite(roof_4[col], (tx, 4))
        bg.alpha_composite(bay_4[col], (tx, 20))
        bg.alpha_composite(overlays[col][1], (tx, 20))

    # Courtyard snap below assembled stall: wf-stall2-seat-camp (32x32) at (22, 58)
    bg.alpha_composite(seat_camp, (22, 58))

    # Vertical panel divider at x=76
    draw.line([(76, 0), (76, scene_h - 1)], fill=rgba(pal.ramps["kuro"][2]))

    # 2) Top-right (x=82..129, y=4..51): bare 3x3 structural stall (roof-l/m/r + bay-l/m/r)
    roof_3 = [roof_l, roof_m, roof_r]
    bay_3 = [bay_l, bay_m, bay_r]
    for col in range(3):
        tx = 82 + col * 16
        bg.alpha_composite(roof_3[col], (tx, 4))
        bg.alpha_composite(bay_3[col], (tx, 20))

    # Also show isolated 32x32 camp seating on dark neutral ground at top far-right (142, 16)
    bg.alpha_composite(seat_camp, (142, 16))

    # Horizontal divider on right panel at y=55
    draw.line([(77, 55), (scene_w - 1, 55)], fill=rgba(pal.ramps["kuro"][2]))

    # 3) Bottom-right (x=77..187, y=56..95): raw transparent inspection on subtle dark checker
    chk_a = rgba(pal.ramps["pavement"][1])
    chk_b = rgba(pal.ramps["pavement"][2])
    for y in range(56, scene_h):
        for x in range(77, scene_w):
            bg.putpixel((x, y), chk_a if ((x // 2 + y // 2) % 2 == 0) else chk_b)

    for idx, (_, ov_im) in enumerate(overlays):
        bg.alpha_composite(ov_im, (80 + idx * 18, 60))
    bg.alpha_composite(seat_camp, (153, 60))

    up4 = bg.resize((scene_w * 4, scene_h * 4), resample=Image.Resampling.NEAREST)
    up4.save(out_path)


def main() -> None:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    pal = load_palette(PALETTE_PATH)

    roof_l, roof_m, roof_r = build_roof_parts(pal)
    bay_l, bay_m, bay_r = build_bay_parts(pal)

    overlays: list[tuple[str, Image.Image]] = [
        ("wf-stall2-ov-apples.png", build_ov_apples(pal)),
        ("wf-stall2-ov-herbs.png", build_ov_herbs(pal)),
        ("wf-stall2-ov-arrows.png", build_ov_arrows(pal)),
        ("wf-stall2-ov-fish.png", build_ov_fish(pal)),
    ]
    seat_camp = build_seat_camp(pal)

    all_parts: list[tuple[str, Image.Image]] = [
        ("wf-stall2-roof-l.png", roof_l),
        ("wf-stall2-roof-m.png", roof_m),
        ("wf-stall2-roof-r.png", roof_r),
        ("wf-stall2-bay-l.png", bay_l),
        ("wf-stall2-bay-m.png", bay_m),
        ("wf-stall2-bay-r.png", bay_r),
        *overlays,
        ("wf-stall2-seat-camp.png", seat_camp),
    ]

    if len(all_parts) != 11:
        raise ValueError(f"Expected exact 11 parts, got {len(all_parts)}")

    print(f"Loaded palette: {pal.name} ({len(pal.allowed_rgb)} locked RGB colors)")
    for fname, im in all_parts:
        out_p = PARTS_DIR / fname
        im.save(out_p)
        rep = verify_part_image(out_p, pal)
        sha = pixel_sha256(im)[:12]
        total_px = rep.width * rep.height
        trans_pct = (total_px - rep.opaque_pixels) * 100.0 / total_px
        print(
            f"  {fname:<26} {rep.width:2d}x{rep.height:<2d} "
            f"ok={str(rep.ok):<5} opaque={rep.opaque_pixels:3d}/{total_px:4d} (trans={trans_pct:4.1f}%) "
            f"uniq={rep.unique_colors:2d} pv={rep.palette_violations} av={rep.alpha_violations} "
            f"pure_black={rep.pure_black_pixels} dark0={rep.interior_dark0_ratio:.3f} sha={sha}"
        )
        if (
            not rep.ok
            or rep.palette_violations != 0
            or rep.alpha_violations != 0
            or rep.pure_black_pixels != 0
        ):
            raise ValueError(f"Part verification failed for {fname}: {rep.errors}")

    verify_seams_and_overlays(roof_l, roof_m, roof_r, bay_l, bay_m, bay_r, overlays)

    preview_path = OUT_DIR / "preview_4x.png"
    render_preview_4x(
        pal,
        roof_l,
        roof_m,
        roof_r,
        bay_l,
        bay_m,
        bay_r,
        overlays,
        seat_camp,
        preview_path,
    )
    print(f"Saved 4x preview: {preview_path}")


if __name__ == "__main__":
    main()
