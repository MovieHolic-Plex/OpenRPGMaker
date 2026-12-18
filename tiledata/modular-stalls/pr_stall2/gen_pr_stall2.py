#!/usr/bin/env python3
"""Generate complete 11-part 2-Layer Modular Stall Kit for `prehistoric` (`pr_stall2`).

Theme:
  Stone-Age Tribal Barter Pavilion — stitched tawny mammoth-hide & broad-leaf
  canopy roof lashed across bone-and-timber poles with 0-degree horizontal ridge
  & bone-bead fringes, lashed driftwood & flat-slab barter counter.

Outputs (inside output directory only):
  parts/pr-stall2-roof-l.png    (16x16)
  parts/pr-stall2-roof-m.png    (16x16)
  parts/pr-stall2-roof-r.png    (16x16)
  parts/pr-stall2-bay-l.png     (16x32)
  parts/pr-stall2-bay-m.png     (16x32)
  parts/pr-stall2-bay-r.png     (16x32)
  parts/pr-stall2-ov-amber.png  (16x32)
  parts/pr-stall2-ov-flint.png  (16x32)
  parts/pr-stall2-ov-meats.png  (16x32)
  parts/pr-stall2-ov-totems.png (16x32)
  parts/pr-stall2-seat-bone.png (32x32)
  preview_4x.png                (4x nearest-neighbor composite preview)
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-ebddb79b-1cf492a9db981dab")
sys.path.insert(0, str(REPO_ROOT / "harness" / "building-gen"))

from building_gen.palette import LoadedPalette, load_palette, pixel_sha256, verify_part_image  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness" / "building-gen" / "palettes" / "prehistoric.json"
OUT_DIR = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "c2f81f53ebc571a1548f5de3c4176babc8991bdc76a0c9cb8ddf2b88dc91684f/"
    "antigravity-acp/brain/2045a1d0-069e-4da2-a5f4-5f88af2eb9f0/"
    "scratch/wave2d_draw/pr_stall2"
)
PARTS_DIR = OUT_DIR / "parts"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)
GROUND_DARK_A: RGBA = (50, 45, 42, 255)
GROUND_DARK_B: RGBA = (56, 50, 46, 255)
CHECKER_A: RGBA = (42, 46, 52, 255)
CHECKER_B: RGBA = (54, 59, 66, 255)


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
# 1. Structural Canopy Roof (`pr-stall2-roof-l`, `roof-m`, `roof-r`) — 16x16
# =============================================================================


def _roof_mid_grid(pal: LoadedPalette) -> list[list[RGBA]]:
    """Build 16x16 RGBA grid for `pr-stall2-roof-m` with `col[15] == col[0]`."""
    R = pal.ramps
    dw = [rgba(c) for c in R["darkwood"]]
    wd = [rgba(c) for c in R["wood"]]
    cha = [rgba(c) for c in R["cha"]]
    fw = [rgba(c) for c in R["floorwood"]]
    aka = [rgba(c) for c in R["aka"]]
    crm = [rgba(c) for c in R["cream"]]
    stw = [rgba(c) for c in R["straw"]]
    yel = [rgba(c) for c in R["yellow"]]
    grn = [rgba(c) for c in R["green"]]
    mid = [rgba(c) for c in R["midori"]]

    grid: list[list[RGBA]] = [[TRANSPARENT for _ in range(16)] for _ in range(16)]

    # y=0..1: transparent sky margin above 0-degree horizontal mammoth-bone ridge
    # y=2: crisp dark top contour along horizontal mammoth-bone ridge beam
    for x in range(16):
        if x in (4, 11):
            grid[2][x] = cha[2]
        else:
            grid[2][x] = wd[1]

    # y=3..4: 0-degree horizontal sun-bleached mammoth-bone ridge beam with rawhide X-lashings at x=4..5, 11..12
    for x in range(16):
        if x in (4, 11):
            grid[3][x] = cha[5]
            grid[4][x] = cha[2]
        elif x in (5, 12):
            grid[3][x] = yel[4]
            grid[4][x] = cha[4]
        elif x in (2, 8, 14):
            grid[3][x] = crm[6]
            grid[4][x] = crm[3]
        else:
            # Includes x=0 and x=15 -> identical!
            grid[3][x] = crm[5]
            grid[4][x] = stw[3]

    # y=5..8: stitched tawny mammoth-hide pelts stretched over canopy frame
    # Vertical rawhide stitch seams at x in {3, 10}; Panel A wraps cleanly across x=11..15,0..2!
    for x in range(16):
        if x in (3, 10):
            # Stitched hide seam with alternating pale rawhide cross-stitches
            grid[5][x] = cha[2]
            grid[6][x] = yel[4]
            grid[7][x] = cha[2]
            grid[8][x] = yel[3]
        else:
            # y=5: upper hide course below bone ridge
            if x in (7, 13):
                grid[5][x] = cha[6]
            elif x in (2, 9):
                grid[5][x] = cha[4]
            else:
                grid[5][x] = cha[5]

            # y=6: broad NW-sunlit tawny mammoth hide
            if x in (6, 7, 13):
                grid[6][x] = cha[7]
            elif x in (2, 8, 14):
                grid[6][x] = fw[4]
            elif x == 9:
                grid[6][x] = cha[4]
            else:
                grid[6][x] = cha[6]

            # y=7: rich tawny mid-hide with subtle horizontal rawhide patch stitch on middle pelt (x=5..8)
            if x in (5, 7):
                grid[7][x] = yel[3]
            elif x in (6, 8):
                grid[7][x] = cha[3]
            elif x in (1, 12, 13):
                grid[7][x] = fw[3]
            elif x in (2, 9):
                grid[7][x] = cha[4]
            else:
                grid[7][x] = cha[5]

            # y=8: notched/scalloped lower mammoth-hide hem overlapping broad-leaf frond layer
            if x in (2, 4, 8, 9, 11):
                grid[8][x] = grn[1]
            elif x in (1, 7, 14):
                grid[8][x] = cha[3]
            else:
                # Includes x=0, 15, 5, 6, 12, 13 -> identical at x=0 and x=15!
                grid[8][x] = cha[4]

    # y=9..11: overlapping broad-leaf cycad / fern jungle canopy layer beneath hide pelt
    # 4px leaf period with clefts at x in {2, 6, 10, 14}; x=15 & x=0 sit inside wrap-leaf (15, 0, 1)
    leaf_clefts = {2, 6, 10, 14}
    leaf_lit = {3, 7, 11}
    leaf_vein = {4, 8, 12}
    leaf_rhs = {1, 5, 9, 13}
    for x in range(16):
        if x in leaf_clefts:
            grid[9][x] = grn[1]
            grid[10][x] = grn[1]
            grid[11][x] = dw[2]
        elif x in leaf_lit:
            grid[9][x] = grn[3]
            grid[10][x] = grn[4]
            grid[11][x] = grn[3]
        elif x in leaf_vein:
            grid[9][x] = mid[4]
            grid[10][x] = mid[5]
            grid[11][x] = grn[4]
        elif x in leaf_rhs:
            grid[9][x] = mid[2]
            grid[10][x] = grn[2]
            grid[11][x] = mid[2]
        else:
            # x in {0, 15} -> identical!
            grid[9][x] = grn[2]
            grid[10][x] = grn[3]
            grid[11][x] = mid[3]

    # y=12: lashed horizontal driftwood-and-bone eave batten pole
    for x in range(16):
        if x in (3, 11):
            grid[12][x] = cha[3]
        elif x in (4, 12):
            grid[12][x] = cha[6]
        elif x in (7, 14):
            grid[12][x] = stw[3]
        else:
            # Includes x=0 and x=15 -> stw[4]
            grid[12][x] = stw[4]

    # y=13..15: hanging bone-bead & carved-fang fringes over dark eave shadow
    # Period-8 symmetric pattern: 2px pendants at (1,2), (5,6), (9,10), (13,14);
    # 2px dark recesses at (3,4), (7,8), (11,12), and (15,0) -> col[15] == col[0]!
    for x in (0, 3, 4, 7, 8, 11, 12, 15):
        grid[13][x] = cha[2]
        grid[14][x] = dw[1]
        grid[15][x] = dw[1]

    # Long bone-bead + red-ochre spacer + ivory fang pendants at (1,2) and (9,10)
    for x0 in (1, 9):
        grid[13][x0] = crm[5]
        grid[13][x0 + 1] = stw[3]
        grid[14][x0] = aka[5]
        grid[14][x0 + 1] = aka[3]
        grid[15][x0] = crm[6]
        grid[15][x0 + 1] = crm[3]

    # Shorter rawhide-tab + round bone-bead pendants at (5,6) and (13,14)
    for x0 in (5, 13):
        grid[13][x0] = cha[5]
        grid[13][x0 + 1] = cha[3]
        grid[14][x0] = crm[5]
        grid[14][x0 + 1] = stw[3]
        grid[15][x0] = dw[2]
        grid[15][x0 + 1] = dw[1]

    for y in range(16):
        if grid[y][15] != grid[y][0]:
            raise ValueError(f"roof-m seam mismatch at row {y}: {grid[y][15]} != {grid[y][0]}")

    return grid


def build_roof_parts(pal: LoadedPalette) -> tuple[Image.Image, Image.Image, Image.Image]:
    R = pal.ramps
    dw = [rgba(c) for c in R["darkwood"]]
    wd = [rgba(c) for c in R["wood"]]
    cha = [rgba(c) for c in R["cha"]]
    crm = [rgba(c) for c in R["cream"]]
    stw = [rgba(c) for c in R["straw"]]
    yel = [rgba(c) for c in R["yellow"]]
    grn = [rgba(c) for c in R["green"]]
    mid = [rgba(c) for c in R["midori"]]

    mid_grid = _roof_mid_grid(pal)

    # 1) pr-stall2-roof-m.png
    im_m = Image.new("RGBA", (16, 16), TRANSPARENT)
    px_m = im_m.load()
    for y in range(16):
        for x in range(16):
            px_m[x, y] = mid_grid[y][x]

    # 2) pr-stall2-roof-l.png (x=0 transparent, x=1..15 solid for y=2..15)
    im_l = Image.new("RGBA", (16, 16), TRANSPARENT)
    px_l = im_l.load()
    for y in range(2, 16):
        for x in range(4, 16):
            px_l[x, y] = mid_grid[y][x]

    # Left mammoth-bone ridge joint condyle & rawhide lash cap (x=1..3, y=2..4)
    px_l[1, 2] = wd[1]
    px_l[2, 2] = wd[1]
    px_l[3, 2] = cha[2]

    px_l[1, 3] = wd[2]
    px_l[2, 3] = crm[6]
    px_l[3, 3] = cha[5]

    px_l[1, 4] = wd[1]
    px_l[2, 4] = crm[4]
    px_l[3, 4] = cha[3]

    # Left vertical lashed bone-and-driftwood verge pole (x=1..3, y=5..11, NW sunlit)
    for y in range(5, 12):
        px_l[1, y] = wd[1]
        if y in (7, 10):
            # Rawhide binding rings around verge pole
            px_l[2, y] = cha[6]
            px_l[3, y] = cha[4]
        else:
            px_l[2, y] = crm[5] if y < 9 else stw[4]
            px_l[3, y] = cha[5] if y < 9 else grn[3]

    # Left eave pole corner knot (y=12)
    px_l[1, 12] = wd[1]
    px_l[2, 12] = crm[6]
    px_l[3, 12] = cha[5]

    # Left bone-and-timber corner post capital (x=1..3, y=13..15) above bay-l[x=1..3]
    px_l[1, 13] = wd[1]
    px_l[2, 13] = cha[5]
    px_l[3, 13] = cha[3]

    px_l[1, 14] = wd[1]
    px_l[2, 14] = crm[5]
    px_l[3, 14] = stw[3]

    px_l[1, 15] = dw[1]
    px_l[2, 15] = crm[4]
    px_l[3, 15] = dw[2]

    # 3) pr-stall2-roof-r.png (x=0..14 solid for y=2..15, x=15 transparent)
    im_r = Image.new("RGBA", (16, 16), TRANSPARENT)
    px_r = im_r.load()
    for y in range(2, 16):
        for x in range(0, 12):
            px_r[x, y] = mid_grid[y][x]

    # Subtle NW->SE shade transition on x=9..11 (keeping x=0..8 identical to mid_grid)
    shade_map = {
        cha[7]: cha[6],
        cha[6]: cha[5],
        cha[5]: cha[4],
        crm[6]: crm[5],
        crm[5]: crm[4],
        grn[4]: grn[3],
        grn[3]: grn[2],
        mid[5]: mid[4],
        mid[4]: mid[3],
        stw[4]: stw[3],
        yel[4]: yel[3],
    }
    for y in range(3, 13):
        for x in range(9, 12):
            cur = px_r[x, y]
            if cur in shade_map:
                px_r[x, y] = shade_map[cur]

    # Right shaded bone ridge end-cap & rawhide lash (x=12..14, y=2..4)
    px_r[12, 2] = cha[2]
    px_r[13, 2] = wd[1]
    px_r[14, 2] = dw[0]

    px_r[12, 3] = cha[4]
    px_r[13, 3] = crm[4]
    px_r[14, 3] = dw[0]

    px_r[12, 4] = cha[2]
    px_r[13, 4] = stw[2]
    px_r[14, 4] = dw[0]

    # Right vertical SE-shaded verge pole (x=12..14, y=5..11)
    for y in range(5, 12):
        if y in (7, 10):
            px_r[12, y] = cha[4]
            px_r[13, y] = cha[2]
        else:
            px_r[12, y] = cha[3] if y < 9 else grn[2]
            px_r[13, y] = stw[3] if y < 9 else stw[2]
        px_r[14, y] = dw[0]

    # Right eave pole corner lash (y=12)
    px_r[12, 12] = cha[4]
    px_r[13, 12] = stw[3]
    px_r[14, 12] = dw[0]

    # Right corner post capital (x=12..14, y=13..15) above bay-r[x=12..14]
    px_r[12, 13] = cha[3]
    px_r[13, 13] = cha[2]
    px_r[14, 13] = dw[0]

    px_r[12, 14] = stw[3]
    px_r[13, 14] = stw[2]
    px_r[14, 14] = dw[0]

    px_r[12, 15] = dw[2]
    px_r[13, 15] = stw[2]
    px_r[14, 15] = dw[0]

    return im_l, im_m, im_r


# =============================================================================
# 2. Structural Lower Stall Bays (`pr-stall2-bay-l`, `bay-m`, `bay-r`) — 16x32
# =============================================================================


def _bay_mid_grid(pal: LoadedPalette) -> list[list[RGBA]]:
    """Build 16x32 RGBA grid for `pr-stall2-bay-m` with `col[15] == col[0]`."""
    R = pal.ramps
    dw = [rgba(c) for c in R["darkwood"]]
    wd = [rgba(c) for c in R["wood"]]
    ced = [rgba(c) for c in R["cedar"]]
    cha = [rgba(c) for c in R["cha"]]
    yel = [rgba(c) for c in R["yellow"]]
    stn = [rgba(c) for c in R["stone"]]
    flg = [rgba(c) for c in R["flagstone"]]
    asp = [rgba(c) for c in R["asphalt"]]

    grid: list[list[RGBA]] = [[TRANSPARENT for _ in range(16)] for _ in range(32)]

    # y=0..1: deep warm bone-fringe eave under-shadow
    for x in range(16):
        grid[0][x] = dw[1]
        grid[1][x] = dw[1] if x in (2, 6, 10, 14) else dw[2]

    # y=2..13: recessed dark woven-hide & lashed-sapling back screen (low contrast so overlays POP)
    v_poles = {2, 6, 10, 14}
    h_poles = {5, 10}
    for y in range(2, 14):
        for x in range(16):
            if y in h_poles and x in v_poles:
                grid[y][x] = wd[3]  # subtle rawhide tie intersection
            elif y in h_poles:
                grid[y][x] = dw[3]
            elif x in v_poles:
                grid[y][x] = wd[2]
            else:
                if y in (2, 6, 11, 13):
                    grid[y][x] = dw[1]
                elif x in (1, 5, 9, 13):
                    grid[y][x] = wd[1]
                else:
                    grid[y][x] = dw[2]

    # y=14..18: flat-slab river-stone barter counter lashed onto driftwood rails
    #   y=14: stone slab back edge
    #   y=15..17: 3/4 flat chiseled river-stone slab surface (joint groove at x=7)
    #   y=18: bright stone slab front bevel lip with rawhide hold-down straps at x=3, 11
    for x in range(16):
        grid[14][x] = stn[1] if x == 7 else stn[2]
        grid[15][x] = flg[3] if x == 7 else (stn[6] if x in (4, 12) else stn[5])
        grid[16][x] = stn[3] if x == 7 else (stn[5] if x in (2, 9, 10) else flg[4])
        if x in (3, 11):
            grid[17][x] = cha[4]
            grid[18][x] = cha[6]
        elif x == 7:
            grid[17][x] = flg[2]
            grid[18][x] = flg[4]
        else:
            grid[17][x] = stn[4]
            grid[18][x] = stn[6] if x in (1, 5, 9, 13) else stn[5]

    # y=19..28: lashed vertical driftwood palisade skirt
    # 4px driftwood log period [A, B, G, A]: grooves G at {2, 6, 10, 14}; x=15 & x=0 both A!
    grooves = {2, 6, 10, 14}
    rhs_log = {1, 5, 9, 13}

    # y=19: sharp cast shadow beneath overhanging stone slab counter lip
    for x in range(16):
        grid[19][x] = dw[1] if x in grooves else wd[2]

    # y=20..22: upper bleached driftwood vertical logs
    for y in range(20, 23):
        for x in range(16):
            if x in grooves:
                grid[y][x] = wd[2]
            elif x in rhs_log:
                grid[y][x] = ced[3] if y < 22 else wd[4]
            else:
                grid[y][x] = ced[5] if (y == 20 and x in (4, 12)) else ced[4]

    # y=23..24: horizontal driftwood tie-pole lashed with rawhide X-bindings at x=3..5 and x=11..13
    for x in range(16):
        if x in (4, 12):
            grid[23][x] = yel[4]
            grid[24][x] = cha[4]
        elif x in (3, 5, 11, 13):
            grid[23][x] = cha[5]
            grid[24][x] = cha[3]
        else:
            # Includes x=0 and x=15 -> ced[5] / ced[3]
            grid[23][x] = ced[5]
            grid[24][x] = ced[3]

    # y=25: shadow directly under horizontal driftwood tie-pole
    for x in range(16):
        grid[25][x] = dw[2] if x in grooves else wd[3]

    # y=26..28: lower vertical driftwood logs
    for y in range(26, 29):
        for x in range(16):
            if x in grooves:
                grid[y][x] = wd[1]
            elif x in rhs_log:
                grid[y][x] = ced[2]
            else:
                grid[y][x] = ced[3] if y == 28 else ced[4]

    # y=29..31: river-stone foundation sill boulders + grounded contact drop shadow
    for x in range(16):
        grid[29][x] = stn[2] if x in (5, 13) else flg[3]
        grid[30][x] = stn[1] if x in (5, 13) else flg[1]
        grid[31][x] = asp[0]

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
    crm = [rgba(c) for c in R["cream"]]
    stw = [rgba(c) for c in R["straw"]]
    stn = [rgba(c) for c in R["stone"]]
    flg = [rgba(c) for c in R["flagstone"]]
    asp = [rgba(c) for c in R["asphalt"]]

    mid_grid = _bay_mid_grid(pal)

    # 1) pr-stall2-bay-m.png
    im_m = Image.new("RGBA", (16, 32), TRANSPARENT)
    px_m = im_m.load()
    for y in range(32):
        for x in range(16):
            px_m[x, y] = mid_grid[y][x]

    # 2) pr-stall2-bay-l.png (x=0 transparent, x=1..3 lashed bone-and-timber post, x=4..15 bay)
    im_l = Image.new("RGBA", (16, 32), TRANSPARENT)
    px_l = im_l.load()
    for y in range(32):
        for x in range(4, 16):
            px_l[x, y] = mid_grid[y][x]

    for y in range(32):
        if y in (0, 1):
            px_l[1, y] = dw[1]
            px_l[2, y] = crm[3] if y == 0 else crm[4]
            px_l[3, y] = stw[2]
        elif 2 <= y <= 13:
            px_l[1, y] = wd[1]
            if y in (4, 5, 10, 11):
                # Rawhide lashing collar around bone-and-timber post
                px_l[2, y] = cha[6] if y in (4, 10) else cha[4]
                px_l[3, y] = cha[4] if y in (4, 10) else cha[2]
            else:
                px_l[2, y] = crm[5] if y < 9 else crm[4]
                px_l[3, y] = stw[3]
            if y not in (5, 10):
                px_l[4, y] = dw[1]
        elif 14 <= y <= 18:
            px_l[1, y] = wd[1]
            if y == 14:
                px_l[2, y] = stw[3]
                px_l[3, y] = stn[3]
            elif y in (15, 16):
                px_l[2, y] = crm[5]
                px_l[3, y] = stn[5]
            elif y == 17:
                px_l[2, y] = cha[5]
                px_l[3, y] = stn[4]
            else:  # y == 18 front bevel notched into lashed bone post
                px_l[2, y] = cha[6]
                px_l[3, y] = stn[6]
        elif y == 19:
            px_l[1, y] = dw[1]
            px_l[2, y] = stw[2]
            px_l[3, y] = wd[2]
        elif 20 <= y <= 28:
            px_l[1, y] = wd[1]
            if y in (23, 24):
                px_l[2, y] = cha[6] if y == 23 else cha[4]
                px_l[3, y] = cha[5] if y == 23 else cha[3]
            else:
                px_l[2, y] = crm[4] if y < 25 else stw[4]
                px_l[3, y] = ced[3] if y < 25 else ced[2]
        elif y in (29, 30):
            px_l[1, y] = stn[1]
            px_l[2, y] = stn[4] if y == 29 else flg[2]
            px_l[3, y] = flg[3] if y == 29 else flg[1]
        else:  # y == 31
            px_l[1, y] = asp[0]
            px_l[2, y] = asp[0]
            px_l[3, y] = asp[0]

    # 3) pr-stall2-bay-r.png (x=0..14 solid, x=15 transparent, x=12..14 SE-shaded bone-and-timber post)
    im_r = Image.new("RGBA", (16, 32), TRANSPARENT)
    px_r = im_r.load()
    for y in range(32):
        for x in range(0, 12):
            px_r[x, y] = mid_grid[y][x]

    for y in range(20, 29):
        if y not in (23, 24):
            px_r[11, y] = ced[3] if y < 25 else ced[2]

    for y in range(32):
        if y in (0, 1):
            px_r[12, y] = stw[2]
            px_r[13, y] = wd[2]
            px_r[14, y] = dw[0]
        elif 2 <= y <= 13:
            if y in (4, 5, 10, 11):
                px_r[12, y] = cha[4] if y in (4, 10) else cha[3]
                px_r[13, y] = cha[3] if y in (4, 10) else cha[2]
            else:
                px_r[12, y] = crm[4] if y < 9 else stw[3]
                px_r[13, y] = stw[2]
            px_r[14, y] = dw[0]
        elif 14 <= y <= 18:
            if y == 14:
                px_r[12, y] = stn[2]
                px_r[13, y] = stw[2]
            elif y in (15, 16):
                px_r[12, y] = flg[4]
                px_r[13, y] = crm[3]
            elif y == 17:
                px_r[12, y] = stn[3]
                px_r[13, y] = cha[3]
            else:
                px_r[12, y] = stn[5]
                px_r[13, y] = cha[4]
            px_r[14, y] = dw[0]
        elif y == 19:
            px_r[12, y] = wd[2]
            px_r[13, y] = dw[2]
            px_r[14, y] = dw[0]
        elif 20 <= y <= 28:
            if y in (23, 24):
                px_r[12, y] = cha[5] if y == 23 else cha[3]
                px_r[13, y] = cha[3] if y == 23 else cha[2]
            else:
                px_r[12, y] = stw[3] if y < 25 else stw[2]
                px_r[13, y] = ced[2] if y < 25 else wd[2]
            px_r[14, y] = dw[0]
        elif y in (29, 30):
            px_r[12, y] = flg[3] if y == 29 else flg[1]
            px_r[13, y] = stn[2] if y == 29 else stn[1]
            px_r[14, y] = dw[0]
        else:  # y == 31
            px_r[12, y] = asp[0]
            px_r[13, y] = asp[0]
            px_r[14, y] = asp[0]

    return im_l, im_m, im_r


# =============================================================================
# 3. Four Transparent Upper Overlays (`pr-stall2-ov-*`) — 16x32
#    Align cleanly with eave (y=0..8) and counter (y=11..18), leaving >=45% transparent.
# =============================================================================


def build_ov_amber(pal: LoadedPalette) -> Image.Image:
    """7. pr-stall2-ov-amber.png (16x32):
    Glowing amber chunks, spiral sea shells, hanging tooth necklace under eave.
    """
    cv = Canvas(16, 32, pal)

    # --- Under Eave (y=1..7, x=4..11): Hanging Predator-Tooth & Amber-Bead Necklace ---
    cv.set(4, 1, cv.c("cha", 5))
    cv.set(11, 1, cv.c("cha", 4))
    cv.set(4, 2, cv.c("cha", 4))
    cv.set(5, 3, cv.c("cha", 5))
    cv.hline(6, 9, 3, cv.c("cha", 4))
    cv.set(10, 3, cv.c("cha", 4))
    cv.set(11, 2, cv.c("cha", 3))

    # Outer left & right fangs + glowing amber spacer beads
    cv.set(4, 3, cv.c("cream", 6))
    cv.set(4, 4, cv.c("cream", 4))
    cv.set(5, 4, cv.c("orange", 5))  # amber bead
    cv.set(5, 5, cv.c("cream", 5))

    cv.set(10, 4, cv.c("orange", 4))  # amber bead
    cv.set(10, 5, cv.c("straw", 4))
    cv.set(11, 3, cv.c("cream", 5))
    cv.set(11, 4, cv.c("straw", 3))

    # Center large glowing amber gem + curved saber-tooth pendant (x=7..8, y=4..7)
    cv.set(6, 4, cv.c("cream", 6))
    cv.set(6, 5, cv.c("cream", 4))
    cv.set(6, 6, cv.c("straw", 3))

    cv.set(7, 4, cv.c("yellow", 5))
    cv.set(8, 4, cv.c("orange", 5))
    cv.set(7, 5, cv.c("white", 6))
    cv.set(8, 5, cv.c("cream", 5))
    cv.set(7, 6, cv.c("cream", 6))
    cv.set(8, 6, cv.c("straw", 4))
    cv.set(7, 7, cv.c("cream", 5))

    cv.set(9, 4, cv.c("cream", 5))
    cv.set(9, 5, cv.c("straw", 4))
    cv.set(9, 6, cv.c("straw", 2))

    # --- Counter Left (x=3..7, y=11..17): Cluster of Translucent Glowing Amber Chunks ---
    # Primary tall faceted golden-amber chunk (x=3..5, y=11..15) + honey nugget (x=6..7, y=13..15)
    cv.set(4, 11, cv.c("yellow", 5))
    cv.set(5, 11, cv.c("orange", 5))

    cv.set(3, 12, cv.c("orange", 5))
    cv.set(4, 12, cv.c("yellow", 5))  # bright internal amber fire
    cv.set(5, 12, cv.c("orange", 4))

    cv.set(3, 13, cv.c("yellow", 5))
    cv.set(4, 13, cv.c("orange", 5))
    cv.set(5, 13, cv.c("orange", 3))
    cv.set(6, 13, cv.c("yellow", 5))
    cv.set(7, 13, cv.c("orange", 4))

    cv.set(3, 14, cv.c("orange", 4))
    cv.set(4, 14, cv.c("rooftile", 5))
    cv.set(5, 14, cv.c("orange", 2))
    cv.set(6, 14, cv.c("orange", 5))
    cv.set(7, 14, cv.c("orange", 3))

    cv.set(3, 15, cv.c("orange", 3))
    cv.set(4, 15, cv.c("orange", 4))
    cv.set(5, 15, cv.c("orange", 1))
    cv.set(6, 15, cv.c("orange", 4))
    cv.set(7, 15, cv.c("orange", 2))

    # Dark rawhide mat rim (y=16) + 1px counter contact shadow (y=17)
    cv.hline(3, 7, 16, cv.c("cha", 3))
    cv.set(3, 16, cv.c("cha", 4))
    cv.hline(3, 7, 17, cv.c("darkwood", 2))

    # --- Counter Right (x=8..12, y=12..17): Spiral Nautilus & Turquoise Sea Shells ---
    cv.set(9, 12, cv.c("white", 6))
    cv.set(10, 12, cv.c("kinari", 5))

    cv.set(8, 13, cv.c("white", 6))
    cv.set(9, 13, cv.c("pink", 5))
    cv.set(10, 13, cv.c("brick", 3))  # spiral inner whorl
    cv.set(11, 13, cv.c("kinari", 4))

    cv.set(8, 14, cv.c("kinari", 5))
    cv.set(9, 14, cv.c("brick", 3))  # spiral center eye
    cv.set(10, 14, cv.c("pink", 5))
    cv.set(11, 14, cv.c("glass", 6))  # small turquoise sea shell highlight
    cv.set(12, 14, cv.c("teal", 4))

    cv.set(8, 15, cv.c("pink", 4))
    cv.set(9, 15, cv.c("kinari", 5))
    cv.set(10, 15, cv.c("kinari", 3))
    cv.set(11, 15, cv.c("teal", 5))
    cv.set(12, 15, cv.c("teal", 2))

    cv.hline(9, 10, 16, cv.c("kinari", 2))
    cv.set(11, 16, cv.c("teal", 3))
    cv.set(12, 16, cv.c("stone", 2))

    cv.hline(8, 12, 17, cv.c("stone", 2))

    return cv.im


def build_ov_flint(pal: LoadedPalette) -> Image.Image:
    """8. pr-stall2-ov-flint.png (16x32):
    Knapped obsidian spearheads, stone hand-axes, leather lashings.
    """
    cv = Canvas(16, 32, pal)

    # --- Under Eave (y=1..8, x=4..11): Rack of Knapped Obsidian Spearheads + Leather Lashings ---
    cv.set(4, 1, cv.c("cha", 4))
    cv.set(11, 1, cv.c("cha", 4))
    cv.hline(4, 11, 2, cv.c("straw", 4))
    cv.set(4, 2, cv.c("cream", 5))
    cv.set(11, 2, cv.c("straw", 2))

    # Left knapped obsidian spearhead (x=4..5, y=3..7)
    cv.set(4, 3, cv.c("cha", 6))      # leather lashing
    cv.set(5, 3, cv.c("cha", 4))
    cv.set(4, 4, cv.c("glass", 5))    # razor conchoidal glint
    cv.set(5, 4, cv.c("kuro", 2))
    cv.set(4, 5, cv.c("kuro", 4))
    cv.set(5, 5, cv.c("kuro", 1))
    cv.set(4, 6, cv.c("kuro", 2))
    cv.set(4, 7, cv.c("kuro", 5))     # sharp obsidian point glint

    # Center large chief's obsidian spearhead (x=7..8, y=3..8)
    cv.set(7, 3, cv.c("yellow", 4))   # criss-cross leather lashing
    cv.set(8, 3, cv.c("cha", 5))
    cv.set(7, 4, cv.c("cha", 6))
    cv.set(8, 4, cv.c("cha", 3))
    cv.set(7, 5, cv.c("glass", 6))    # bright volcanic glass facet
    cv.set(8, 5, cv.c("kuro", 2))
    cv.set(7, 6, cv.c("glass", 4))
    cv.set(8, 6, cv.c("kuro", 1))
    cv.set(7, 7, cv.c("kuro", 3))
    cv.set(8, 7, cv.c("kuro", 1))
    cv.set(7, 8, cv.c("kuro", 5))

    # Right knapped obsidian spearhead (x=10..11, y=3..7)
    cv.set(10, 3, cv.c("cha", 5))     # leather lashing
    cv.set(11, 3, cv.c("cha", 3))
    cv.set(10, 4, cv.c("glass", 5))
    cv.set(11, 4, cv.c("kuro", 2))
    cv.set(10, 5, cv.c("kuro", 3))
    cv.set(11, 5, cv.c("kuro", 1))
    cv.set(11, 6, cv.c("kuro", 2))
    cv.set(11, 7, cv.c("kuro", 4))

    # --- Counter (y=11..17, x=3..12): Hafted Stone Hand-Axe, Biface Flint Axe & Leather Lashings ---
    # Left (x=3..6, y=11..15): Hafted Stone Hand-Axe with criss-cross leather lashing
    cv.set(6, 11, cv.c("cedar", 6))   # wooden haft top end
    cv.set(5, 12, cv.c("yellow", 4))  # leather lashing X-knot
    cv.set(6, 12, cv.c("cha", 5))
    cv.set(5, 13, cv.c("cha", 6))     # leather lashing wrapping axe head
    cv.set(6, 14, cv.c("cedar", 4))   # lower wooden handle
    cv.set(6, 15, cv.c("wood", 4))
    # Heavy knapped grey flint hand-axe blade (x=3..5, y=12..15)
    cv.set(3, 12, cv.c("stone", 6))
    cv.set(4, 12, cv.c("stone", 4))
    cv.set(3, 13, cv.c("white", 5))   # keen flint bevel highlight
    cv.set(4, 13, cv.c("stone", 5))
    cv.set(3, 14, cv.c("stone", 5))
    cv.set(4, 14, cv.c("stone", 3))
    cv.set(5, 14, cv.c("stone", 2))
    cv.set(3, 15, cv.c("stone", 3))
    cv.set(4, 15, cv.c("stone", 2))

    # Center (x=7..9, y=12..15): Unhafted Teardrop Chipped Stone Hand-Axe (Acheulean biface)
    cv.set(8, 12, cv.c("white", 5))
    cv.set(7, 13, cv.c("stone", 6))
    cv.set(8, 13, cv.c("stone", 4))
    cv.set(9, 13, cv.c("stone", 3))
    cv.set(7, 14, cv.c("stone", 5))
    cv.set(8, 14, cv.c("flagstone", 3))
    cv.set(9, 14, cv.c("stone", 2))
    cv.set(7, 15, cv.c("stone", 4))
    cv.set(8, 15, cv.c("stone", 3))
    cv.set(9, 15, cv.c("stone", 1))

    # Right (x=10..12, y=12..15): Obsidian Scraper + Coiled Bundle of Leather Lashings
    cv.set(10, 12, cv.c("glass", 5))
    cv.set(10, 13, cv.c("kuro", 2))
    cv.set(11, 13, cv.c("cha", 6))    # coiled leather lashing bundle
    cv.set(12, 13, cv.c("yellow", 4))
    cv.set(10, 14, cv.c("cha", 5))
    cv.set(11, 14, cv.c("cha", 2))    # coil center hollow
    cv.set(12, 14, cv.c("cha", 4))
    cv.set(10, 15, cv.c("cha", 5))
    cv.set(11, 15, cv.c("cha", 4))
    cv.set(12, 15, cv.c("cha", 3))

    # Tanned hide display mat front edge (y=16) & contact shadow (y=17)
    cv.hline(3, 12, 16, cv.c("cha", 3))
    cv.set(3, 16, cv.c("cha", 4))
    cv.set(12, 16, cv.c("cha", 2))
    cv.hline(3, 12, 17, cv.c("stone", 2))

    return cv.im


def build_ov_meats(pal: LoadedPalette) -> Image.Image:
    """9. pr-stall2-ov-meats.png (16x32):
    Smoked mammoth jerky strips hanging from beam, clay cooking bowl & wild berries.
    """
    cv = Canvas(16, 32, pal)

    # --- Under Eave (y=1..8, x=4..11): Smoked Mammoth Jerky Strips Hanging from Drying Beam ---
    cv.set(4, 1, cv.c("cha", 4))
    cv.set(11, 1, cv.c("cha", 3))
    cv.hline(4, 11, 2, cv.c("wood", 5))
    cv.set(10, 2, cv.c("wood", 4))
    cv.set(11, 2, cv.c("wood", 3))

    # Jerky Strip 1 (x=4..5, y=3..7)
    cv.set(4, 3, cv.c("cha", 5))      # rawhide tie
    cv.set(4, 4, cv.c("red", 4))
    cv.set(5, 4, cv.c("maple", 3))
    cv.set(4, 5, cv.c("cream", 5))    # cured fat marbling
    cv.set(5, 5, cv.c("maple", 4))
    cv.set(4, 6, cv.c("maple", 4))
    cv.set(5, 6, cv.c("maple", 2))
    cv.set(4, 7, cv.c("maple", 2))

    # Jerky Strip 2 — prime mammoth rib strip (x=7..8, y=3..8)
    cv.set(7, 3, cv.c("cream", 6))    # protruding white rib-bone hook
    cv.set(8, 3, cv.c("cha", 4))
    cv.set(7, 4, cv.c("red", 5))
    cv.set(8, 4, cv.c("red", 3))
    cv.set(7, 5, cv.c("red", 4))
    cv.set(8, 5, cv.c("maple", 3))
    cv.set(7, 6, cv.c("aka", 5))
    cv.set(8, 6, cv.c("cream", 4))    # marbling fleck
    cv.set(7, 7, cv.c("maple", 4))
    cv.set(8, 7, cv.c("maple", 2))
    cv.set(7, 8, cv.c("maple", 2))

    # Jerky Strip 3 (x=10..11, y=3..7)
    cv.set(10, 3, cv.c("cha", 5))
    cv.set(10, 4, cv.c("red", 4))
    cv.set(11, 4, cv.c("maple", 3))
    cv.set(10, 5, cv.c("aka", 5))
    cv.set(11, 5, cv.c("maple", 2))
    cv.set(10, 6, cv.c("maple", 3))
    cv.set(11, 6, cv.c("maple", 1))
    cv.set(10, 7, cv.c("maple", 2))

    # --- Counter Left (x=3..7, y=11..17): Hand-Coiled Clay Cooking Bowl with Stew & Bone ---
    cv.set(4, 11, cv.c("cream", 6))   # marrow bone tip rising from bowl
    cv.set(6, 11, cv.c("cream", 4))   # wisp of warm steam

    # Clay bowl rim & hearty stew top (y=12..13)
    cv.set(3, 12, cv.c("aka", 5))
    cv.set(4, 12, cv.c("orange", 5))  # rich golden-red broth
    cv.set(5, 12, cv.c("red", 4))
    cv.set(6, 12, cv.c("aka", 4))

    cv.set(3, 13, cv.c("aka", 6))
    cv.set(4, 13, cv.c("red", 4))
    cv.set(5, 13, cv.c("green", 4))   # wild herb garnish
    cv.set(6, 13, cv.c("orange", 4))
    cv.set(7, 13, cv.c("aka", 3))

    # Rounded earthenware clay pot belly with painted dot chevron band (y=14..16)
    cv.set(3, 14, cv.c("aka", 5))
    cv.set(4, 14, cv.c("aka", 4))
    cv.set(5, 14, cv.c("aka", 4))
    cv.set(6, 14, cv.c("aka", 3))
    cv.set(7, 14, cv.c("aka", 2))

    cv.set(3, 15, cv.c("cream", 4))
    cv.set(4, 15, cv.c("cha", 2))
    cv.set(5, 15, cv.c("cream", 3))
    cv.set(6, 15, cv.c("cha", 2))
    cv.set(7, 15, cv.c("aka", 2))

    cv.hline(4, 6, 16, cv.c("aka", 3))
    cv.set(6, 16, cv.c("aka", 2))
    cv.hline(4, 6, 17, cv.c("stone", 2))

    # --- Counter Right (x=8..12, y=12..17): Bark Dish Heaped with Wild Berries ---
    cv.set(9, 12, cv.c("red", 5))
    cv.set(10, 12, cv.c("blue", 4))
    cv.set(11, 12, cv.c("red", 4))

    cv.set(8, 13, cv.c("green", 4))   # wild berry leaf
    cv.set(9, 13, cv.c("pink", 5))    # gleaming crimson berry highlight
    cv.set(10, 13, cv.c("maple", 4))
    cv.set(11, 13, cv.c("blue", 5))   # gleaming bilberry highlight
    cv.set(12, 13, cv.c("green", 3))

    cv.set(8, 14, cv.c("cha", 5))
    cv.set(9, 14, cv.c("red", 4))
    cv.set(10, 14, cv.c("navy", 3))
    cv.set(11, 14, cv.c("red", 5))
    cv.set(12, 14, cv.c("cha", 4))

    # Shallow bark/wood bowl base (y=15..16) & contact shadow (y=17)
    cv.hline(8, 12, 15, cv.c("cha", 5))
    cv.set(11, 15, cv.c("cha", 4))
    cv.set(12, 15, cv.c("cha", 3))
    cv.hline(9, 11, 16, cv.c("cha", 3))
    cv.hline(9, 11, 17, cv.c("stone", 2))

    return cv.im


def build_ov_totems(pal: LoadedPalette) -> Image.Image:
    """10. pr-stall2-ov-totems.png (16x32):
    Carved bone figurines, painted clay pigment bowls, feather bundle.
    """
    cv = Canvas(16, 32, pal)

    # --- Under Eave (y=1..8, x=4..10): Centered Hanging Tribal Feather Bundle + Bone Clasp ---
    cv.set(7, 1, cv.c("cha", 5))
    cv.set(6, 2, cv.c("red", 5))      # red-ochre sinew wrap & bone bead clasp
    cv.set(7, 2, cv.c("cream", 6))
    cv.set(8, 2, cv.c("red", 3))

    # Left turquoise-emerald plume feather (x=4..5, y=3..7)
    cv.set(5, 3, cv.c("teal", 5))
    cv.set(4, 4, cv.c("teal", 5))
    cv.set(5, 4, cv.c("cream", 5))    # pale feather quill
    cv.set(4, 5, cv.c("teal", 4))
    cv.set(5, 5, cv.c("teal", 3))
    cv.set(4, 6, cv.c("teal", 3))
    cv.set(4, 7, cv.c("teal", 2))

    # Center tall banded raptor feather (x=6..8, y=3..8)
    cv.set(6, 3, cv.c("white", 6))
    cv.set(7, 3, cv.c("cream", 5))
    cv.set(6, 4, cv.c("cream", 6))
    cv.set(7, 4, cv.c("yellow", 4))
    cv.set(6, 5, cv.c("cream", 5))
    cv.set(7, 5, cv.c("straw", 3))
    cv.set(6, 6, cv.c("darkwood", 2))  # dark raptor band
    cv.set(7, 6, cv.c("kuro", 2))
    cv.set(6, 7, cv.c("cream", 5))
    cv.set(7, 7, cv.c("straw", 3))
    cv.set(7, 8, cv.c("darkwood", 2))

    # Right warm amber-scarlet feather (x=8..10, y=3..7)
    cv.set(8, 3, cv.c("orange", 5))
    cv.set(9, 3, cv.c("red", 4))
    cv.set(8, 4, cv.c("yellow", 5))
    cv.set(9, 4, cv.c("orange", 4))
    cv.set(10, 4, cv.c("red", 3))
    cv.set(9, 5, cv.c("orange", 4))
    cv.set(10, 5, cv.c("red", 3))
    cv.set(10, 6, cv.c("aka", 3))
    cv.set(10, 7, cv.c("red", 2))

    # --- Counter Left (x=3..7, y=11..17): Two Carved Ivory/Bone Figurines ---
    # Standing ancestral spirit bone figurine (x=3..4, y=11..16)
    cv.set(3, 11, cv.c("white", 6))
    cv.set(4, 11, cv.c("cream", 4))
    cv.set(3, 12, cv.c("cream", 5))
    cv.set(4, 12, cv.c("straw", 3))
    cv.set(3, 13, cv.c("red", 4))      # ochre ritual chest mark
    cv.set(4, 13, cv.c("cream", 5))
    cv.set(3, 14, cv.c("cream", 6))
    cv.set(4, 14, cv.c("cream", 4))
    cv.set(3, 15, cv.c("cream", 5))
    cv.set(4, 15, cv.c("straw", 3))
    cv.set(3, 16, cv.c("straw", 4))
    cv.set(4, 16, cv.c("straw", 2))

    # Mini carved mammoth bone totem figurine (x=5..7, y=13..16)
    cv.set(6, 13, cv.c("cream", 6))    # domed mammoth back
    cv.set(7, 13, cv.c("cream", 4))
    cv.set(5, 14, cv.c("cream", 5))    # mammoth head
    cv.set(6, 14, cv.c("cream", 5))
    cv.set(7, 14, cv.c("straw", 3))
    cv.set(5, 15, cv.c("white", 6))    # gleaming curved ivory tusk
    cv.set(6, 15, cv.c("straw", 4))
    cv.set(7, 15, cv.c("straw", 3))
    cv.set(6, 16, cv.c("straw", 3))
    cv.set(7, 16, cv.c("straw", 2))
    cv.hline(3, 7, 17, cv.c("stone", 2))

    # --- Counter Right (x=8..12, y=12..17): Two Painted Clay Pigment Bowls ---
    # Bowl 1 (x=8..10, y=13..16): Painted clay bowl brimming with bright Red-Ochre pigment
    cv.set(8, 13, cv.c("orange", 5))
    cv.set(9, 13, cv.c("red", 5))
    cv.set(8, 14, cv.c("red", 5))
    cv.set(9, 14, cv.c("red", 4))
    cv.set(10, 14, cv.c("cha", 4))
    cv.set(8, 15, cv.c("cream", 5))    # white painted dot motif on clay rim
    cv.set(9, 15, cv.c("aka", 4))
    cv.set(10, 15, cv.c("aka", 2))
    cv.hline(8, 10, 16, cv.c("cha", 3))

    # Bowl 2 (x=11..12, y=12..16): Painted clay cup with crushed Turquoise pigment + bone brush
    cv.set(12, 12, cv.c("cream", 6))   # bone pigment applicator stick
    cv.set(11, 13, cv.c("glass", 6))   # vivid mineral turquoise powder
    cv.set(12, 13, cv.c("teal", 5))
    cv.set(11, 14, cv.c("teal", 4))
    cv.set(12, 14, cv.c("cha", 4))
    cv.set(11, 15, cv.c("cream", 5))   # painted rim dot
    cv.set(12, 15, cv.c("cha", 3))
    cv.hline(11, 12, 16, cv.c("cha", 2))

    cv.hline(8, 12, 17, cv.c("stone", 2))

    return cv.im


# =============================================================================
# 4. Lower Courtyard Snap (`pr-stall2-seat-bone.png`) — 32x32
#    Flat river-stone barter slab + two tree-stump seats + warm glowing stone
#    fire-pit + grounded contact shadow.
# =============================================================================


def _draw_tree_stump_seat(cv: Canvas, x0: int, y0: int, shaded_right: bool = False) -> None:
    """Draw a 6x10 3/4 cut tree-stump seat at (x0..x0+5, y0..y0+9) with grounded shadow."""
    # Grounded contact shadow at y0+9 (no #000000)
    cv.hline(x0 + 1, x0 + 5, y0 + 9, cv.c("pavement", 0))
    cv.set(x0, y0 + 8, cv.c("asphalt", 1))
    cv.set(x0 + 5, y0 + 8, cv.c("pavement", 0))

    # y0..y0+3: 3/4 oval cut wood heartwood top showing concentric growth rings
    top_hi = cv.c("yellow", 5) if not shaded_right else cv.c("yellow", 4)
    top_mid = cv.c("floorwood", 5) if not shaded_right else cv.c("cha", 6)
    ring_col = cv.c("cha", 5) if not shaded_right else cv.c("cha", 4)
    bark_rim = cv.c("wood", 4) if not shaded_right else cv.c("wood", 3)

    cv.hline(x0 + 1, x0 + 4, y0, bark_rim)
    cv.set(x0 + 1, y0, cv.c("wood", 5))

    cv.set(x0, y0 + 1, cv.c("wood", 5))
    cv.set(x0 + 1, y0 + 1, top_hi)
    cv.set(x0 + 2, y0 + 1, top_mid)
    cv.set(x0 + 3, y0 + 1, ring_col)
    cv.set(x0 + 4, y0 + 1, top_mid)
    cv.set(x0 + 5, y0 + 1, bark_rim)

    cv.set(x0, y0 + 2, cv.c("wood", 4))
    cv.set(x0 + 1, y0 + 2, top_mid)
    cv.set(x0 + 2, y0 + 2, ring_col)
    cv.set(x0 + 3, y0 + 2, top_hi)
    cv.set(x0 + 4, y0 + 2, ring_col)
    cv.set(x0 + 5, y0 + 2, cv.c("wood", 2))

    cv.hline(x0 + 1, x0 + 4, y0 + 3, cv.c("cha", 4))
    cv.set(x0, y0 + 3, cv.c("wood", 3))
    cv.set(x0 + 5, y0 + 3, cv.c("wood", 2))

    # y0+4..y0+8: vertical fluted bark trunk with slight root flare at base
    for dy in range(4, 9):
        y = y0 + dy
        cv.set(x0, y, cv.c("wood", 4) if dy < 7 else cv.c("wood", 5))
        cv.set(x0 + 1, y, cv.c("wood", 5) if dy < 7 else cv.c("wood", 4))
        cv.set(x0 + 2, y, cv.c("wood", 2) if dy in (5, 7) else cv.c("wood", 3))  # bark fissure
        cv.set(x0 + 3, y, cv.c("wood", 4) if dy < 6 else cv.c("wood", 3))
        cv.set(x0 + 4, y, cv.c("wood", 2))
        cv.set(x0 + 5, y, cv.c("darkwood", 2) if dy < 8 else cv.c("pavement", 0))


def build_seat_bone(pal: LoadedPalette) -> Image.Image:
    """11. pr-stall2-seat-bone.png (32x32):
    Flat river-stone barter slab + two tree-stump seats + warm glowing stone
    fire-pit + grounded contact shadow.
    """
    cv = Canvas(32, 32, pal)

    # =========================================================================
    # 1. Two Tree-Stump Seats on Left (x=2..7, y=6..15) & Right (x=24..29, y=6..15)
    # =========================================================================
    _draw_tree_stump_seat(cv, 2, 6, shaded_right=False)
    _draw_tree_stump_seat(cv, 24, 6, shaded_right=True)

    # =========================================================================
    # 2. Upper-Center Flat River-Stone Barter Slab Table (x=9..22, y=4..14)
    # =========================================================================
    # Grounded contact shadow beneath the stone slab & boulder legs (y=12..14)
    cv.rect(10, 12, 21, 14, cv.c("pavement", 0))
    cv.hline(9, 22, 13, cv.c("asphalt", 1))

    # Rounded river-stone slab top plane (x=9..22, y=4..9)
    cv.hline(10, 21, 4, cv.c("stone", 6))
    cv.set(20, 4, cv.c("stone", 5))
    cv.set(21, 4, cv.c("stone", 4))

    for y in range(5, 10):
        for x in range(9, 23):
            if x == 9:
                col = cv.c("stone", 6) if y < 8 else cv.c("stone", 5)
            elif x == 22:
                col = cv.c("stone", 3) if y < 8 else cv.c("stone", 2)
            elif (x + y) % 5 == 0:
                col = cv.c("stone", 5)
            else:
                col = cv.c("flagstone", 4)
            cv.set(x, y, col)

    # Corner rounding on stone slab at y=4 & y=9
    cv.set(9, 9, cv.c("stone", 4))
    cv.set(22, 9, cv.c("stone", 2))

    # Small prehistoric barter items arranged on top of the flat stone slab:
    #   Left: carved ivory bone tusk / tally token (x=11..13, y=6..7)
    cv.set(11, 6, cv.c("white", 6))
    cv.set(12, 6, cv.c("cream", 5))
    cv.set(13, 7, cv.c("straw", 4))
    #   Center: glowing golden amber trade nugget (x=15..16, y=6..7)
    cv.set(15, 6, cv.c("yellow", 5))
    cv.set(16, 6, cv.c("orange", 5))
    cv.set(15, 7, cv.c("orange", 4))
    cv.set(16, 7, cv.c("orange", 3))
    #   Right: small red-ochre leather barter pouch (x=18..20, y=6..8)
    cv.set(19, 6, cv.c("yellow", 4))  # sinew tie
    cv.set(18, 7, cv.c("aka", 5))
    cv.set(19, 7, cv.c("red", 4))
    cv.set(20, 7, cv.c("aka", 3))
    cv.hline(18, 20, 8, cv.c("cha", 3))

    # Thick chiseled front thickness face of river-stone slab (y=10..11)
    cv.hline(9, 22, 10, cv.c("stone", 4))
    cv.hline(16, 22, 10, cv.c("stone", 3))
    cv.set(9, 10, cv.c("stone", 5))
    cv.set(22, 10, cv.c("flagstone", 2))

    cv.hline(10, 21, 11, cv.c("flagstone", 2))
    cv.set(14, 11, cv.c("stone", 2))

    # Two stout boulder pedestal supports under stone slab (x=10..12 & x=19..21, y=12..13)
    for lx in (10, 19):
        cv.set(lx, 12, cv.c("stone", 4))
        cv.set(lx + 1, 12, cv.c("flagstone", 3))
        cv.set(lx + 2, 12, cv.c("flagstone", 1))
        cv.set(lx, 13, cv.c("flagstone", 2))
        cv.set(lx + 1, 13, cv.c("stone", 1))
        cv.set(lx + 2, 13, cv.c("pavement", 0))

    # =========================================================================
    # 3. Warm Glowing Stone-Ringed Fire-Pit (x=9..22, y=16..29)
    # =========================================================================
    # Grounded contact shadow ring beneath hearth stones (y=26..29)
    cv.hline(10, 21, 28, cv.c("pavement", 0))
    cv.hline(12, 20, 29, cv.c("asphalt", 1))
    cv.set(9, 25, cv.c("asphalt", 1))
    cv.set(9, 26, cv.c("pavement", 0))
    cv.set(22, 25, cv.c("pavement", 0))
    cv.set(22, 26, cv.c("pavement", 0))
    cv.set(21, 27, cv.c("pavement", 0))

    # Dark charred ash pit interior base (x=11..20, y=20..26)
    cv.rect(11, 20, 20, 26, cv.c("darkwood", 2))

    # Back arc of river cobbles around pit (y=18..20, x=11..20) with warm inner firelight
    # Cobble B1 (x=11..13, y=18..20)
    cv.set(11, 19, cv.c("stone", 5))
    cv.set(12, 18, cv.c("stone", 5))
    cv.set(13, 18, cv.c("stone", 4))
    cv.set(12, 19, cv.c("flagstone", 3))
    cv.set(13, 19, cv.c("cha", 5))     # warm inner firelight bounce
    cv.set(11, 20, cv.c("flagstone", 3))
    cv.set(12, 20, cv.c("cha", 4))

    # Cobble B2 (x=18..20, y=18..20)
    cv.set(18, 18, cv.c("stone", 4))
    cv.set(19, 18, cv.c("stone", 4))
    cv.set(20, 19, cv.c("stone", 3))
    cv.set(18, 19, cv.c("cha", 5))     # warm inner firelight bounce
    cv.set(19, 19, cv.c("flagstone", 3))
    cv.set(19, 20, cv.c("cha", 4))
    cv.set(20, 20, cv.c("flagstone", 2))

    # Left side hearth cobbles (x=9..11, y=21..25)
    cv.set(9, 21, cv.c("stone", 5))
    cv.set(10, 21, cv.c("stone", 4))
    cv.set(9, 22, cv.c("flagstone", 3))
    cv.set(10, 22, cv.c("cha", 5))     # warm inner glow
    cv.set(9, 23, cv.c("stone", 2))    # crevice between cobbles
    cv.set(9, 24, cv.c("stone", 5))
    cv.set(10, 24, cv.c("flagstone", 4))
    cv.set(11, 24, cv.c("cha", 4))
    cv.set(10, 25, cv.c("flagstone", 2))

    # Right side hearth cobbles (x=20..22, y=21..25)
    cv.set(21, 21, cv.c("stone", 4))
    cv.set(22, 21, cv.c("stone", 3))
    cv.set(21, 22, cv.c("cha", 4))     # warm inner glow
    cv.set(22, 22, cv.c("flagstone", 2))
    cv.set(22, 23, cv.c("stone", 1))   # crevice
    cv.set(20, 24, cv.c("cha", 4))
    cv.set(21, 24, cv.c("stone", 4))
    cv.set(22, 24, cv.c("flagstone", 2))
    cv.set(21, 25, cv.c("flagstone", 1))

    # Crossed charred firewood logs & glowing red-orange ember bed (x=11..20, y=21..25)
    cv.set(11, 22, cv.c("wood", 3))
    cv.set(12, 23, cv.c("darkwood", 3))
    cv.set(19, 23, cv.c("wood", 3))
    cv.set(20, 22, cv.c("darkwood", 3))

    # Bed of glowing embers & coals (x=12..19, y=22..25)
    cv.hline(13, 18, 24, cv.c("red", 4))
    cv.hline(12, 19, 25, cv.c("red", 3))
    cv.set(14, 25, cv.c("orange", 4))
    cv.set(17, 25, cv.c("red", 4))
    cv.set(12, 22, cv.c("red", 3))
    cv.set(19, 22, cv.c("red", 3))

    # Lively warm glowing campfire flames rising at pit center (x=13..18, y=16..23)
    cv.set(15, 16, cv.c("red", 4))     # top flame lick
    cv.set(15, 17, cv.c("orange", 5))
    cv.set(16, 17, cv.c("red", 4))

    cv.set(14, 18, cv.c("red", 4))
    cv.set(15, 18, cv.c("yellow", 5))
    cv.set(16, 18, cv.c("orange", 5))
    cv.set(17, 18, cv.c("red", 3))

    cv.set(13, 19, cv.c("red", 4))
    cv.set(14, 19, cv.c("orange", 5))
    cv.set(15, 19, cv.c("yellow", 5))
    cv.set(16, 19, cv.c("yellow", 5))
    cv.set(17, 19, cv.c("orange", 4))

    cv.set(13, 20, cv.c("orange", 4))
    cv.set(14, 20, cv.c("yellow", 5))
    cv.set(15, 20, cv.c("white", 6))   # brightest white-hot flame heart
    cv.set(16, 20, cv.c("yellow", 5))
    cv.set(17, 20, cv.c("orange", 5))
    cv.set(18, 20, cv.c("red", 4))

    cv.set(12, 21, cv.c("red", 4))
    cv.set(13, 21, cv.c("orange", 5))
    cv.set(14, 21, cv.c("yellow", 5))
    cv.set(15, 21, cv.c("yellow", 5))
    cv.set(16, 21, cv.c("orange", 5))
    cv.set(17, 21, cv.c("orange", 4))
    cv.set(18, 21, cv.c("red", 4))

    cv.set(13, 22, cv.c("red", 5))
    cv.set(14, 22, cv.c("orange", 5))
    cv.set(15, 22, cv.c("yellow", 5))
    cv.set(16, 22, cv.c("orange", 5))
    cv.set(17, 22, cv.c("orange", 4))
    cv.set(18, 22, cv.c("red", 3))

    cv.set(13, 23, cv.c("red", 4))
    cv.set(14, 23, cv.c("orange", 4))
    cv.set(15, 23, cv.c("orange", 5))
    cv.set(16, 23, cv.c("orange", 4))
    cv.set(17, 23, cv.c("red", 4))
    cv.set(18, 23, cv.c("red", 3))

    # Front arc of 3 distinct rounded hearth boulders (x=10..21, y=25..27)
    # Front-Left cobble (x=10..13, y=25..27)
    cv.set(11, 25, cv.c("stone", 5))
    cv.set(12, 25, cv.c("stone", 4))
    cv.set(10, 26, cv.c("stone", 4))
    cv.set(11, 26, cv.c("flagstone", 4))
    cv.set(12, 26, cv.c("flagstone", 3))
    cv.set(13, 26, cv.c("stone", 2))
    cv.set(11, 27, cv.c("flagstone", 2))
    cv.set(12, 27, cv.c("flagstone", 1))

    # Front-Center cobble (x=14..17, y=26..27)
    cv.set(14, 26, cv.c("stone", 5))
    cv.set(15, 26, cv.c("stone", 5))
    cv.set(16, 26, cv.c("stone", 4))
    cv.set(17, 26, cv.c("stone", 2))
    cv.set(14, 27, cv.c("flagstone", 3))
    cv.set(15, 27, cv.c("flagstone", 2))
    cv.set(16, 27, cv.c("flagstone", 1))
    cv.set(17, 27, cv.c("stone", 1))

    # Front-Right cobble (x=18..21, y=25..27)
    cv.set(19, 25, cv.c("stone", 4))
    cv.set(20, 25, cv.c("stone", 3))
    cv.set(18, 26, cv.c("stone", 4))
    cv.set(19, 26, cv.c("flagstone", 3))
    cv.set(20, 26, cv.c("flagstone", 2))
    cv.set(21, 26, cv.c("stone", 1))
    cv.set(18, 27, cv.c("flagstone", 2))
    cv.set(19, 27, cv.c("flagstone", 1))
    cv.set(20, 27, cv.c("stone", 1))

    return cv.im


# =============================================================================
# 5. Mechanical Seam & Overlay Verification (raises ValueError on failure)
# =============================================================================


def verify_seams_and_overlays(
    roof_l: Image.Image,
    roof_m: Image.Image,
    roof_r: Image.Image,
    bay_l: Image.Image,
    bay_m: Image.Image,
    bay_r: Image.Image,
    overlays: list[tuple[str, Image.Image]],
) -> None:
    rl = np.asarray(roof_l)
    rm = np.asarray(roof_m)
    rr = np.asarray(roof_r)
    bl = np.asarray(bay_l)
    bm = np.asarray(bay_m)
    br = np.asarray(bay_r)

    h_pairs = [
        ("roof-m[15] == roof-m[0]", rm[:, 15, :], rm[:, 0, :]),
        ("roof-l[15] == roof-m[0]", rl[:, 15, :], rm[:, 0, :]),
        ("roof-r[0]  == roof-m[15]", rr[:, 0, :], rm[:, 15, :]),
        ("bay-m[15]  == bay-m[0]", bm[:, 15, :], bm[:, 0, :]),
        ("bay-l[15]  == bay-m[0]", bl[:, 15, :], bm[:, 0, :]),
        ("bay-r[0]   == bay-m[15]", br[:, 0, :], bm[:, 15, :]),
    ]

    print("Seam continuity checks:")
    for label, col_a, col_b in h_pairs:
        diff_rows = int((col_a != col_b).any(axis=1).sum())
        alpha_diff = int(((col_a[:, 3] == 255) != (col_b[:, 3] == 255)).sum())
        print(f"  {label:<26} diffRows={diff_rows} alphaMismatches={alpha_diff}")
        if diff_rows != 0 or alpha_diff != 0:
            raise ValueError(f"Horizontal seam failure on {label}: diffRows={diff_rows}, alpha={alpha_diff}")

    v_pairs = [
        ("roof-l[y=15] -> bay-l[y=0]", rl[15, :, 3], bl[0, :, 3]),
        ("roof-m[y=15] -> bay-m[y=0]", rm[15, :, 3], bm[0, :, 3]),
        ("roof-r[y=15] -> bay-r[y=0]", rr[15, :, 3], br[0, :, 3]),
    ]
    for label, top_a, bot_a in v_pairs:
        v_diff = int(((top_a == 255) != (bot_a == 255)).sum())
        print(f"  {label:<26} verticalAlphaMismatches={v_diff}")
        if v_diff != 0:
            raise ValueError(f"Vertical seam alpha mismatch on {label}: {v_diff}")

    print("Overlay transparency & alignment checks:")
    for fname, im in overlays:
        if im.size != (16, 32):
            raise ValueError(f"{fname}: expected 16x32, got {im.size}")
        arr = np.asarray(im)
        alpha = arr[:, :, 3]
        total_px = 16 * 32
        trans_px = int((alpha == 0).sum())
        trans_ratio = trans_px / total_px
        if trans_ratio < 0.45:
            raise ValueError(f"{fname}: transparent ratio {trans_ratio:.3f} < 0.45")

        # Keep outer columns x=0..1 and x=14..15 clear so overlays sit inside corner posts
        if int(alpha[:, 0].sum()) != 0 or int(alpha[:, 15].sum()) != 0:
            raise ValueError(f"{fname}: x=0 or x=15 has non-transparent pixels")
        # Keep y=0 and y=18..31 clear so ridge join and counter front bevel lip y=18 remain crisp
        if int(alpha[0, :].sum()) != 0:
            raise ValueError(f"{fname}: y=0 must be transparent")
        if int(alpha[18:, :].sum()) != 0:
            raise ValueError(f"{fname}: y=18..31 must be transparent to preserve counter front bevel & skirt")

        eave_px = int((alpha[1:9, :] == 255).sum())
        counter_px = int((alpha[11:18, :] == 255).sum())
        if eave_px == 0 or counter_px == 0:
            raise ValueError(f"{fname}: missing eave ({eave_px}) or counter ({counter_px}) pixels")
        print(
            f"  {fname:<26} transparent={trans_ratio * 100:5.1f}% "
            f"(eave_px={eave_px:2d}, counter_px={counter_px:2d})"
        )


# =============================================================================
# 6. Composite 4x Preview (`preview_4x.png`)
# =============================================================================


def build_preview_4x(
    roof_l: Image.Image,
    roof_m: Image.Image,
    roof_r: Image.Image,
    bay_l: Image.Image,
    bay_m: Image.Image,
    bay_r: Image.Image,
    overlays: list[tuple[str, Image.Image]],
    seat_bone: Image.Image,
    out_path: Path,
) -> None:
    """Render 4x nearest-neighbor composite showing:
      - Left scene: 4x3 assembled stall (64x48) WITH all 4 overlays + 32x32 courtyard fire-pit seating
      - Top-Right: bare 4x3 structural stall (64x48) proving zero horizontal/vertical seam breaks
      - Bottom-Right: raw transparent overlays (4 x 16x32) + isolated 32x32 fire-pit seating on 2-tone checker
    """
    scene_w, scene_h = 196, 98
    canvas = Image.new("RGBA", (scene_w, scene_h), GROUND_DARK_A)
    draw = ImageDraw.Draw(canvas)

    # Subtle neutral dark earth texture across courtyard areas
    for y in range(scene_h):
        for x in range(scene_w):
            if (x + y * 3) % 11 == 0:
                canvas.putpixel((x, y), GROUND_DARK_B)

    roof_cols = [roof_l, roof_m, roof_m, roof_r]
    bay_cols = [bay_l, bay_m, bay_m, bay_r]

    # 1) Left: Full 4x3 Assembled Stall WITH 4 Overlays at (6, 6) + Courtyard Seating at (22, 58)
    sx, sy = 6, 6
    for idx, r_im in enumerate(roof_cols):
        canvas.alpha_composite(r_im, (sx + idx * 16, sy))
    for idx, b_im in enumerate(bay_cols):
        canvas.alpha_composite(b_im, (sx + idx * 16, sy + 16))
        canvas.alpha_composite(overlays[idx][1], (sx + idx * 16, sy + 16))

    # Snap 32x32 fire-pit & barter slab seating in the lower courtyard
    canvas.alpha_composite(seat_bone, (sx + 16, sy + 52))

    # 2) Top-Right: Bare 4x3 Structural Stall (seam check) at (78, 6)
    bx, by = 78, 6
    for idx, r_im in enumerate(roof_cols):
        canvas.alpha_composite(r_im, (bx + idx * 16, by))
    for idx, b_im in enumerate(bay_cols):
        canvas.alpha_composite(b_im, (bx + idx * 16, by + 16))

    # Also show 32x32 fire-pit seating beside bare stall on dark neutral ground at (150, 14)
    canvas.alpha_composite(seat_bone, (150, 14))

    # 3) Bottom-Right (x=76..191, y=58..93): 2-tone dark checker with raw overlays + raw seat-bone
    draw.rectangle([76, 58, 191, 93], outline=(76, 72, 68, 255))
    for y in range(59, 93):
        for x in range(77, 191):
            chk = CHECKER_A if ((x // 2 + y // 2) % 2 == 0) else CHECKER_B
            canvas.putpixel((x, y), chk)

    for idx, (_, ov_im) in enumerate(overlays):
        canvas.alpha_composite(ov_im, (79 + idx * 18, 60))
    canvas.alpha_composite(seat_bone, (154, 60))

    up4 = canvas.resize((scene_w * 4, scene_h * 4), resample=Image.Resampling.NEAREST)
    up4.save(out_path)


def main() -> None:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    pal = load_palette(PALETTE_PATH)

    roof_l, roof_m, roof_r = build_roof_parts(pal)
    bay_l, bay_m, bay_r = build_bay_parts(pal)

    overlays: list[tuple[str, Image.Image]] = [
        ("pr-stall2-ov-amber.png", build_ov_amber(pal)),
        ("pr-stall2-ov-flint.png", build_ov_flint(pal)),
        ("pr-stall2-ov-meats.png", build_ov_meats(pal)),
        ("pr-stall2-ov-totems.png", build_ov_totems(pal)),
    ]
    seat_bone = build_seat_bone(pal)

    all_parts: list[tuple[str, Image.Image]] = [
        ("pr-stall2-roof-l.png", roof_l),
        ("pr-stall2-roof-m.png", roof_m),
        ("pr-stall2-roof-r.png", roof_r),
        ("pr-stall2-bay-l.png", bay_l),
        ("pr-stall2-bay-m.png", bay_m),
        ("pr-stall2-bay-r.png", bay_r),
        *overlays,
        ("pr-stall2-seat-bone.png", seat_bone),
    ]

    if len(all_parts) != 11:
        raise ValueError(f"Expected 11 parts, got {len(all_parts)}")

    print(f"Loaded locked palette: {pal.name} ({len(pal.allowed_rgb)} unique RGB colors)")
    for fname, im in all_parts:
        out_p = PARTS_DIR / fname
        im.save(out_p)
        rep = verify_part_image(out_p, pal)
        sha = pixel_sha256(im)[:16]
        total_px = rep.width * rep.height
        trans_pct = 100.0 * (total_px - rep.opaque_pixels) / total_px
        print(
            f"  {fname:<25} | {rep.width:2d}x{rep.height:2d} | ok={str(rep.ok):5s} | "
            f"opaque={rep.opaque_pixels:3d}/{total_px:4d} (trans={trans_pct:4.1f}%) | "
            f"cols={rep.unique_colors:2d} | pv={rep.palette_violations} av={rep.alpha_violations} "
            f"pb={rep.pure_black_pixels} dark0={rep.interior_dark0_ratio:.3f} | sha={sha}"
        )
        if not rep.ok or rep.palette_violations != 0 or rep.alpha_violations != 0 or rep.pure_black_pixels != 0:
            raise ValueError(f"Mechanical gate failed for {fname}: {rep.errors}")

    verify_seams_and_overlays(roof_l, roof_m, roof_r, bay_l, bay_m, bay_r, overlays)

    preview_path = OUT_DIR / "preview_4x.png"
    build_preview_4x(roof_l, roof_m, roof_r, bay_l, bay_m, bay_r, overlays, seat_bone, preview_path)
    print(f"Saved 4x composite preview: {preview_path}")


if __name__ == "__main__":
    main()
