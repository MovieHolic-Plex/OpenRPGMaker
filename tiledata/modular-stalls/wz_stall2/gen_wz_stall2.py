#!/usr/bin/env python3
"""Generate the complete 11-part 2-Layer Modular Stall Kit for `wizarding_world`
(`wz_stall2`, prefix `wz-stall2`) in strict 3/4 Orthographic RPG top-down pixel art.

Outputs inside scratch/wave2d_draw/wz_stall2/:
  parts/wz-stall2-roof-l.png     (16x16)
  parts/wz-stall2-roof-m.png     (16x16)
  parts/wz-stall2-roof-r.png     (16x16)
  parts/wz-stall2-bay-l.png      (16x32)
  parts/wz-stall2-bay-m.png      (16x32)
  parts/wz-stall2-bay-r.png      (16x32)
  parts/wz-stall2-ov-potions.png (16x32, transparent upper overlay)
  parts/wz-stall2-ov-wands.png   (16x32, transparent upper overlay)
  parts/wz-stall2-ov-sweets.png  (16x32, transparent upper overlay)
  parts/wz-stall2-ov-owls.png    (16x32, transparent upper overlay)
  parts/wz-stall2-seat-pub.png   (32x32, lower courtyard snap)
  preview_4x.png                 (4x nearest-neighbor composite sheet)
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-ebddb79b-1cf492a9db981dab")
sys.path.insert(0, str(REPO_ROOT / "harness" / "building-gen"))

from building_gen.palette import LoadedPalette, load_palette, pixel_sha256, verify_part_image  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness" / "building-gen" / "palettes" / "fable-city.json"
OUT_DIR = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "c2f81f53ebc571a1548f5de3c4176babc8991bdc76a0c9cb8ddf2b88dc91684f/"
    "antigravity-acp/brain/2045a1d0-069e-4da2-a5f4-5f88af2eb9f0/"
    "scratch/wave2d_draw/wz_stall2"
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
# 1. ROOF PARTS (16x16): wz-stall2-roof-{l,m,r}.png
# =============================================================================
def _roof_mid_grid(pal: LoadedPalette) -> list[list[RGBA]]:
    """Build 16x16 RGBA grid for `wz-stall2-roof-m` with `col[15] == col[0]` on every row.

    Design:
      - y=0..1: transparent sky margin
      - y=2..4: 0-degree horizontal carved dark-oak ridge beam with brass strap rings at x=3,11
      - y=5..11: pitched 3/4 midnight-navy & gold-starred striped fabric canopy over dark oak rafters
                 6px navy panel (x=13,14,15,0,1,2) + 2px gold/rafter stripe (x=3,4)
                 + 6px navy panel (x=5..10) + 2px gold/rafter stripe (x=11,12)
      - y=12: dark oak horizontal eave batten with brass studs
      - y=13..15: scalloped midnight-navy valance with gold braid & hanging gold tassel fringe
    """
    R = pal.ramps
    dw = [rgba(c) for c in R["darkwood"]]
    wd = [rgba(c) for c in R["wood"]]
    nav = [rgba(c) for c in R["navy"]]
    blu = [rgba(c) for c in R["blue"]]
    yel = [rgba(c) for c in R["yellow"]]
    org = [rgba(c) for c in R["orange"]]
    kur = [rgba(c) for c in R["kuro"]]

    grid: list[list[RGBA]] = [[TRANSPARENT for _ in range(16)] for _ in range(16)]

    # y=2: crisp horizontal ridge contour
    for x in range(16):
        if x in (3, 11):
            grid[2][x] = yel[2]
        elif x in (4, 12):
            grid[2][x] = dw[2]
        else:
            grid[2][x] = kur[1]

    # y=3..4: 0-degree horizontal dark-oak ridge pole with brass mounting bands at x=3,11
    for x in range(16):
        if x in (3, 11):
            grid[3][x] = yel[5]
            grid[4][x] = yel[3]
        elif x in (4, 12):
            grid[3][x] = yel[3]
            grid[4][x] = org[2]
        elif x in (5, 13):
            grid[3][x] = wd[5]
            grid[4][x] = wd[3]
        else:
            grid[3][x] = wd[4]
            grid[4][x] = dw[4]

    # y=5..11: pitched 3/4 midnight-navy & gold-striped canopy with embroidered golden stars
    for y in range(5, 12):
        if y == 5:
            nav_base, nav_edge, gold_hi, rib_sh = nav[3], blu[2], yel[5], dw[3]
        elif y in (6, 7):
            nav_base, nav_edge, gold_hi, rib_sh = nav[3], nav[2], yel[4], dw[3]
        elif y in (8, 9):
            nav_base, nav_edge, gold_hi, rib_sh = nav[2], nav[1], yel[4], dw[2]
        elif y == 10:
            nav_base, nav_edge, gold_hi, rib_sh = nav[2], nav[1], yel[3], dw[2]
        else:  # y == 11
            nav_base, nav_edge, gold_hi, rib_sh = nav[1], kur[1], org[3], dw[1]

        for x in range(16):
            if x in (3, 11):
                grid[y][x] = gold_hi
            elif x in (4, 12):
                grid[y][x] = org[3] if y in (6, 8, 10) else rib_sh
            elif x in (5, 13):
                grid[y][x] = blu[3] if y <= 7 else nav_base
            elif x in (10, 2):
                grid[y][x] = nav_edge
            else:
                grid[y][x] = nav_base

    # Embroidered 4-point golden celestial star in center navy panel (x=6..8, y=7..9)
    grid[7][7] = yel[4]
    grid[8][6] = yel[4]
    grid[8][7] = yel[5]
    grid[8][8] = yel[3]
    grid[9][7] = org[3]
    grid[6][9] = yel[4]

    # Embroidered golden stars in wrapping navy panel (x=13,14,15,0,1,2) keeping col[15] == col[0]
    grid[6][14] = yel[5]
    grid[6][13] = yel[3]
    grid[7][14] = org[3]
    grid[9][1] = yel[5]
    grid[8][1] = yel[3]
    grid[9][2] = org[3]

    # y=12: dark carved oak horizontal eave batten with gleaming brass studs at x=3,11
    for x in range(16):
        if x in (3, 11):
            grid[12][x] = yel[5]
        elif x in (4, 12):
            grid[12][x] = dw[2]
        elif x in (7, 15, 0):
            grid[12][x] = wd[4]
        else:
            grid[12][x] = dw[4]

    # y=13..15: scalloped midnight-navy valance with gold braid & hanging gold tassel fringe
    for x in range(16):
        if x in (3, 11):
            grid[13][x] = yel[4]
            grid[14][x] = org[4]
            grid[15][x] = yel[5]
        elif x in (4, 12):
            grid[13][x] = dw[2]
            grid[14][x] = dw[1]
            grid[15][x] = dw[1]
        elif x in (5, 10, 13, 2):
            grid[13][x] = nav[2]
            grid[14][x] = yel[3]
            grid[15][x] = dw[1]
        elif x in (6, 9, 14, 1):
            grid[13][x] = nav[3]
            grid[14][x] = nav[2]
            grid[15][x] = yel[4]
        else:
            grid[13][x] = nav[3]
            grid[14][x] = yel[4]
            grid[15][x] = yel[3]

    for y in range(16):
        if grid[y][15] != grid[y][0]:
            raise ValueError(f"roof-m seam mismatch at row {y}: {grid[y][15]} != {grid[y][0]}")

    return grid


def build_roof_parts(pal: LoadedPalette) -> tuple[Image.Image, Image.Image, Image.Image]:
    R = pal.ramps
    dw = [rgba(c) for c in R["darkwood"]]
    wd = [rgba(c) for c in R["wood"]]
    nav = [rgba(c) for c in R["navy"]]
    yel = [rgba(c) for c in R["yellow"]]
    org = [rgba(c) for c in R["orange"]]
    kur = [rgba(c) for c in R["kuro"]]

    mid_grid = _roof_mid_grid(pal)

    # 1) wz-stall2-roof-m.png (16x16)
    im_m = Image.new("RGBA", (16, 16), TRANSPARENT)
    px_m = im_m.load()
    for y in range(16):
        for x in range(16):
            px_m[x, y] = mid_grid[y][x]

    # 2) wz-stall2-roof-l.png (16x16)
    im_l = Image.new("RGBA", (16, 16), TRANSPARENT)
    px_l = im_l.load()
    for y in range(2, 16):
        for x in range(3, 16):
            px_l[x, y] = mid_grid[y][x]

    px_l[1, 2] = kur[1]
    px_l[2, 2] = yel[4]
    px_l[1, 3] = yel[4]
    px_l[2, 3] = yel[5]
    px_l[1, 4] = org[3]
    px_l[2, 4] = yel[3]

    for y in range(5, 12):
        px_l[1, y] = dw[2]
        px_l[2, y] = wd[5] if y <= 8 else wd[4]

    px_l[1, 12] = dw[2]
    px_l[2, 12] = yel[5]
    px_l[1, 13] = dw[2]
    px_l[2, 13] = wd[4]
    px_l[1, 14] = yel[3]
    px_l[2, 14] = yel[4]
    px_l[1, 15] = dw[1]
    px_l[2, 15] = org[4]

    # 3) wz-stall2-roof-r.png (16x16)
    im_r = Image.new("RGBA", (16, 16), TRANSPARENT)
    px_r = im_r.load()
    for y in range(2, 16):
        for x in range(0, 13):
            px_r[x, y] = mid_grid[y][x]

    for y in range(5, 11):
        if px_r[9, y] == nav[3]:
            px_r[9, y] = nav[2]
        if px_r[10, y] == nav[2]:
            px_r[10, y] = nav[1]

    px_r[13, 2] = yel[3]
    px_r[14, 2] = kur[0]
    px_r[13, 3] = yel[4]
    px_r[14, 3] = org[2]
    px_r[13, 4] = org[3]
    px_r[14, 4] = dw[1]

    for y in range(5, 12):
        px_r[13, y] = wd[3] if y <= 8 else dw[4]
        px_r[14, y] = dw[1]

    px_r[13, 12] = yel[4]
    px_r[14, 12] = dw[1]
    px_r[13, 13] = dw[4]
    px_r[14, 13] = dw[1]
    px_r[13, 14] = yel[3]
    px_r[14, 14] = dw[1]
    px_r[13, 15] = org[3]
    px_r[14, 15] = dw[0]

    return im_l, im_m, im_r


# =============================================================================
# 2. BAY PARTS (16x32): wz-stall2-bay-{l,m,r}.png
# =============================================================================
def _bay_mid_grid(pal: LoadedPalette) -> list[list[RGBA]]:
    """Build 16x32 RGBA grid for `wz-stall2-bay-m` with `col[15] == col[0]` on every row."""
    R = pal.ramps
    dw = [rgba(c) for c in R["darkwood"]]
    wd = [rgba(c) for c in R["wood"]]
    ced = [rgba(c) for c in R["cedar"]]
    yel = [rgba(c) for c in R["yellow"]]
    org = [rgba(c) for c in R["orange"]]
    pav = [rgba(c) for c in R["pavement"]]
    kur = [rgba(c) for c in R["kuro"]]

    grid: list[list[RGBA]] = [[TRANSPARENT for _ in range(16)] for _ in range(32)]

    # y=0..1: eave under-shadow
    for x in range(16):
        grid[0][x] = dw[1]
        grid[1][x] = dw[1] if x in (3, 4, 11, 12) else dw[2]

    # y=2..13: recessed dark enchanted timber interior with mullions at x=3,11 and shelf rail y=7
    for y in range(2, 14):
        for x in range(16):
            if y == 7:
                grid[y][x] = dw[4] if x in (3, 11) else dw[3]
            elif x in (3, 11):
                grid[y][x] = dw[3]
            elif x in (4, 12):
                grid[y][x] = dw[1]
            else:
                if y in (2, 8, 13):
                    grid[y][x] = dw[1]
                elif (x + y) % 4 == 0 and x not in (0, 15):
                    grid[y][x] = kur[2]
                else:
                    grid[y][x] = dw[2]

    # y=14..18: carved dark-walnut horizontal counter top
    for x in range(16):
        grid[14][x] = dw[3] if x in (3, 11) else dw[4]
        grid[15][x] = ced[3] if x in (6, 7, 14) else wd[5]
        grid[16][x] = wd[4] if x in (3, 4, 11, 12) else wd[5]
        grid[17][x] = dw[5] if x in (2, 9, 10) else wd[4]
        if x in (3, 11):
            grid[18][x] = yel[4]
        elif x in (4, 12):
            grid[18][x] = org[3]
        else:
            grid[18][x] = ced[4]

    # y=19: crisp overhang shadow under counter front lip
    for x in range(16):
        grid[19][x] = dw[1] if x not in (3, 11) else dw[2]

    # y=20..28: carved dark-walnut coffered wainscoting apron
    for x in range(16):
        grid[20][x] = wd[4] if x not in (4, 12) else dw[4]
        grid[28][x] = wd[3] if x not in (4, 12) else dw[3]

    for y in range(21, 28):
        for x in range(16):
            if x in (3, 11):
                grid[y][x] = yel[3] if y == 24 else wd[4]
            elif x in (4, 12):
                grid[y][x] = dw[2]
            elif x in (5, 13):
                grid[y][x] = dw[1] if y < 27 else dw[2]
            elif x in (10, 2):
                grid[y][x] = wd[3] if 22 <= y <= 26 else dw[2]
            else:
                if y == 21:
                    grid[y][x] = dw[1]
                elif y == 22:
                    grid[y][x] = wd[4]
                elif y in (23, 24, 25):
                    grid[y][x] = dw[5] if y == 24 else wd[3]
                elif y == 26:
                    grid[y][x] = dw[3]
                else:
                    grid[y][x] = dw[2]

    # y=29..31: heavy dark-walnut base plinth + grounded street shadow
    for x in range(16):
        grid[29][x] = yel[3] if x in (3, 11) else wd[4]
        grid[30][x] = dw[2] if x not in (4, 12) else dw[1]
        grid[31][x] = pav[0]

    for y in range(32):
        if grid[y][15] != grid[y][0]:
            raise ValueError(f"bay-m seam mismatch at row {y}: {grid[y][15]} != {grid[y][0]}")

    return grid


def build_bay_parts(pal: LoadedPalette) -> tuple[Image.Image, Image.Image, Image.Image]:
    R = pal.ramps
    dw = [rgba(c) for c in R["darkwood"]]
    wd = [rgba(c) for c in R["wood"]]
    yel = [rgba(c) for c in R["yellow"]]
    org = [rgba(c) for c in R["orange"]]
    pav = [rgba(c) for c in R["pavement"]]

    mid_grid = _bay_mid_grid(pal)

    # 1) wz-stall2-bay-m.png (16x32)
    im_m = Image.new("RGBA", (16, 32), TRANSPARENT)
    px_m = im_m.load()
    for y in range(32):
        for x in range(16):
            px_m[x, y] = mid_grid[y][x]

    # 2) wz-stall2-bay-l.png (16x32)
    im_l = Image.new("RGBA", (16, 32), TRANSPARENT)
    px_l = im_l.load()
    for y in range(32):
        for x in range(3, 16):
            px_l[x, y] = mid_grid[y][x]

    for y in range(32):
        if y in (0, 1):
            px_l[1, y] = dw[1]
            px_l[2, y] = dw[3]
        elif 2 <= y <= 13:
            if y in (5, 6):
                px_l[1, y] = yel[3] if y == 5 else org[2]
                px_l[2, y] = yel[5] if y == 5 else yel[3]
            else:
                px_l[1, y] = dw[2]
                px_l[2, y] = wd[4] if y % 4 != 0 else wd[3]
        elif 14 <= y <= 18:
            # L-shaped burnished brass corner plate clasping left walnut counter corner
            px_l[1, y] = org[2] if y < 18 else yel[2]
            if y == 14:
                px_l[2, y] = yel[4]
                px_l[3, y] = yel[3]
            elif y in (15, 16):
                px_l[2, y] = yel[5]
                px_l[3, y] = org[3] if y == 16 else yel[4]
                px_l[4, y] = yel[3] if y == 15 else wd[5]
            elif y == 17:
                px_l[2, y] = yel[4]
                px_l[3, y] = yel[3]
            else:
                px_l[2, y] = yel[5]
                px_l[3, y] = yel[5]
                px_l[4, y] = yel[4]
        elif y == 19:
            px_l[1, y] = dw[1]
            px_l[2, y] = org[2]
            px_l[3, y] = org[2]
        elif y in (20, 21):
            px_l[1, y] = org[2]
            px_l[2, y] = yel[4] if y == 20 else yel[3]
            if y == 20:
                px_l[3, y] = yel[3]
        elif 22 <= y <= 27:
            px_l[1, y] = dw[2]
            px_l[2, y] = wd[4] if y < 26 else wd[3]
        elif y in (28, 29, 30):
            px_l[1, y] = org[2] if y < 30 else dw[1]
            px_l[2, y] = yel[4] if y == 29 else (yel[3] if y == 28 else org[2])
            if y == 29:
                px_l[3, y] = yel[3]
        else:
            px_l[1, y] = pav[0]
            px_l[2, y] = pav[0]

    # 3) wz-stall2-bay-r.png (16x32)
    im_r = Image.new("RGBA", (16, 32), TRANSPARENT)
    px_r = im_r.load()
    for y in range(32):
        for x in range(0, 13):
            px_r[x, y] = mid_grid[y][x]

    for y in range(32):
        if y in (0, 1):
            px_r[13, y] = dw[2]
            px_r[14, y] = dw[1]
        elif 2 <= y <= 13:
            if y in (5, 6):
                px_r[13, y] = yel[4] if y == 5 else org[3]
                px_r[14, y] = org[2]
            else:
                px_r[13, y] = wd[3] if y % 4 != 0 else dw[4]
                px_r[14, y] = dw[1]
        elif 14 <= y <= 18:
            # L-shaped burnished brass corner plate on right walnut counter corner
            if y == 14:
                px_r[12, y] = yel[3]
                px_r[13, y] = yel[3]
            elif y in (15, 16):
                if y == 15:
                    px_r[11, y] = yel[3]
                px_r[12, y] = org[3] if y == 16 else yel[4]
                px_r[13, y] = yel[4] if y == 15 else yel[3]
            elif y == 17:
                px_r[12, y] = yel[3]
                px_r[13, y] = org[3]
            else:
                px_r[11, y] = yel[4]
                px_r[12, y] = yel[4]
                px_r[13, y] = yel[4]
            px_r[14, y] = org[1] if y < 18 else org[2]
        elif y == 19:
            px_r[12, y] = org[2]
            px_r[13, y] = org[1]
            px_r[14, y] = dw[1]
        elif y in (20, 21):
            if y == 20:
                px_r[12, y] = yel[3]
            px_r[13, y] = yel[3] if y == 20 else org[3]
            px_r[14, y] = dw[1]
        elif 22 <= y <= 27:
            px_r[13, y] = wd[3] if y < 26 else dw[4]
            px_r[14, y] = dw[1]
        elif y in (28, 29, 30):
            if y == 29:
                px_r[12, y] = yel[3]
            px_r[13, y] = yel[3] if y == 29 else (org[3] if y == 28 else org[2])
            px_r[14, y] = dw[1]
        else:
            px_r[13, y] = pav[0]
            px_r[14, y] = pav[0]

    return im_l, im_m, im_r


# =============================================================================
# 3. FOUR TRANSPARENT UPPER OVERLAYS (16x32): wz-stall2-ov-*.png
# =============================================================================
def build_ov_potions(pal: LoadedPalette) -> Image.Image:
    """7. wz-stall2-ov-potions.png (16x32):
    Hanging golden star charm under eave (y=1..7), separated glowing emerald,
    teal, and crimson glass potion flasks + mini brass cauldron on counter (y=11..17).
    """
    cv = Canvas(16, 32, pal)

    # --- Hanging Golden Celestial Star Charm & Crystal Drop (x=6..10, y=1..7) ---
    cv.set(8, 1, cv.c("yellow", 2))
    cv.set(8, 2, cv.c("yellow", 3))
    cv.set(8, 3, cv.c("yellow", 5))
    cv.set(7, 3, cv.c("orange", 3))
    cv.set(6, 4, cv.c("yellow", 4))
    cv.set(7, 4, cv.c("yellow", 5))
    cv.set(8, 4, cv.c("white", 6))
    cv.set(9, 4, cv.c("yellow", 4))
    cv.set(10, 4, cv.c("orange", 3))
    cv.set(8, 5, cv.c("yellow", 4))
    cv.set(9, 5, cv.c("orange", 3))
    cv.set(8, 6, cv.c("yellow", 2))
    cv.set(8, 7, cv.c("teal", 5))

    # --- Flask 1 (Left, x=3..4, y=12..17): Round Glowing Emerald Potion Flask ---
    cv.set(3, 12, cv.c("cedar", 5))
    cv.set(3, 13, cv.c("coolwhite", 5))
    cv.set(4, 13, cv.c("green", 3))
    cv.set(3, 14, cv.c("white", 6))
    cv.set(4, 14, cv.c("green", 5))
    cv.set(3, 15, cv.c("foliage", 6))
    cv.set(4, 15, cv.c("green", 4))
    cv.set(3, 16, cv.c("green", 4))
    cv.set(4, 16, cv.c("green", 2))
    cv.hline(3, 4, 17, cv.c("darkwood", 1))

    # --- Flask 2 (Center-Left, x=5..6, y=11..17): Tall Slender Teal Elixir Phial ---
    cv.set(6, 11, cv.c("cedar", 5))
    cv.set(6, 12, cv.c("glass", 5))
    cv.set(5, 13, cv.c("glass", 2))    # dark glass contour separating emerald & teal flasks
    cv.set(6, 13, cv.c("white", 6))
    cv.set(5, 14, cv.c("teal", 4))
    cv.set(6, 14, cv.c("teal", 5))
    cv.set(5, 15, cv.c("teal", 5))
    cv.set(6, 15, cv.c("teal", 3))
    cv.set(5, 16, cv.c("teal", 3))
    cv.set(6, 16, cv.c("teal", 2))
    cv.hline(5, 6, 17, cv.c("darkwood", 1))

    # --- Flask 3 (Center-Right, x=7..9, y=12..17): Glowing Crimson Ruby Flask ---
    cv.set(8, 12, cv.c("yellow", 4))
    cv.set(8, 13, cv.c("pink", 5))
    cv.set(7, 14, cv.c("maple", 2))    # dark ruby contour separating teal & crimson flasks
    cv.set(8, 14, cv.c("red", 5))
    cv.set(9, 14, cv.c("red", 3))
    cv.set(7, 15, cv.c("red", 4))
    cv.set(8, 15, cv.c("red", 5))
    cv.set(9, 15, cv.c("maple", 3))
    cv.set(8, 16, cv.c("red", 3))
    cv.set(9, 16, cv.c("maple", 2))
    cv.hline(7, 9, 17, cv.c("darkwood", 1))

    # (1px clean counter gap at x=10 separates glass flasks from the mini brass cauldron!)

    # --- Right (x=11..13, y=12..17): Mini Brass Cauldron with Simmering Potion ---
    cv.set(11, 12, cv.c("teal", 5))
    cv.set(12, 12, cv.c("green", 5))
    cv.set(11, 13, cv.c("yellow", 5))
    cv.set(12, 13, cv.c("yellow", 4))
    cv.set(13, 13, cv.c("orange", 3))
    cv.set(10, 14, cv.c("yellow", 4))  # tiny left brass ring handle
    cv.set(11, 14, cv.c("yellow", 5))
    cv.set(12, 14, cv.c("orange", 4))
    cv.set(13, 14, cv.c("orange", 2))
    cv.set(11, 15, cv.c("yellow", 4))
    cv.set(12, 15, cv.c("orange", 3))
    cv.set(13, 15, cv.c("yellow", 1))
    cv.set(11, 16, cv.c("yellow", 3))
    cv.set(13, 16, cv.c("orange", 2))
    cv.hline(11, 13, 17, cv.c("darkwood", 1))

    return cv.im


def build_ov_wands(pal: LoadedPalette) -> Image.Image:
    """8. wz-stall2-ov-wands.png (16x32):
    Hanging enchanted wandmaker emblem plaque under eave (y=1..5), stacked slim
    velvet wand boxes + rolled spell parchment scrolls + feather quill & inkpot
    on counter (y=11..17).
    """
    cv = Canvas(16, 32, pal)

    # --- Hanging Carved Wandmaker Trade Plaque under Eave (x=4..11, y=1..5) ---
    cv.set(5, 1, cv.c("yellow", 2))
    cv.set(10, 1, cv.c("yellow", 2))
    cv.hline(4, 11, 2, cv.c("wood", 4))
    cv.set(4, 2, cv.c("yellow", 4))
    cv.set(11, 2, cv.c("yellow", 3))
    for y in (3, 4):
        cv.set(4, y, cv.c("wood", 4))
        cv.rect(5, y, 10, y, cv.c("navy", 2))
        cv.set(11, y, cv.c("darkwood", 3))
    cv.set(6, 4, cv.c("cedar", 5))
    cv.set(7, 4, cv.c("cedar", 6))
    cv.set(8, 3, cv.c("yellow", 4))
    cv.set(9, 3, cv.c("yellow", 5))
    cv.set(10, 4, cv.c("white", 6))
    cv.hline(4, 11, 5, cv.c("darkwood", 4))

    # --- Counter Left: Stacked Slim Velvet Wand Boxes (x=3..7, y=12..17) ---
    cv.hline(3, 7, 12, cv.c("red", 4))
    cv.set(5, 12, cv.c("yellow", 5))
    cv.hline(3, 7, 13, cv.c("maple", 3))
    cv.set(5, 13, cv.c("yellow", 3))

    cv.hline(3, 7, 14, cv.c("navy", 4))
    cv.set(6, 14, cv.c("yellow", 4))
    cv.hline(3, 7, 15, cv.c("navy", 2))

    cv.hline(3, 7, 16, cv.c("green", 3))
    cv.set(3, 16, cv.c("yellow", 4))
    cv.set(4, 16, cv.c("green", 4))
    cv.hline(3, 7, 17, cv.c("darkwood", 1))

    # --- Counter Center: Rolled Spell Parchment Scrolls with Red Wax Ties (x=8..10, y=12..17) ---
    cv.set(8, 12, cv.c("cream", 6))
    cv.set(9, 12, cv.c("soil", 2))
    cv.set(8, 13, cv.c("cream", 5))
    cv.set(9, 13, cv.c("cream", 4))
    cv.set(8, 14, cv.c("red", 4))
    cv.set(9, 14, cv.c("red", 3))
    cv.set(8, 15, cv.c("cream", 5))
    cv.set(9, 15, cv.c("cream", 3))
    cv.set(8, 16, cv.c("cream", 4))
    cv.set(9, 16, cv.c("cream", 2))

    cv.set(10, 13, cv.c("cream", 6))
    cv.set(10, 14, cv.c("cream", 4))
    cv.set(10, 15, cv.c("red", 4))
    cv.set(10, 16, cv.c("cream", 3))
    cv.hline(8, 10, 17, cv.c("darkwood", 1))

    # --- Counter Right: Sweeping White Feather Quill & Brass-Collared Inkpot (x=11..13, y=11..17) ---
    cv.set(13, 11, cv.c("white", 6))
    cv.set(12, 11, cv.c("cream", 5))
    cv.set(12, 12, cv.c("white", 6))
    cv.set(13, 12, cv.c("cream", 5))
    cv.set(12, 13, cv.c("yellow", 4))

    cv.set(11, 14, cv.c("yellow", 4))
    cv.set(12, 14, cv.c("yellow", 5))
    cv.set(13, 14, cv.c("orange", 3))
    cv.set(11, 15, cv.c("glass", 4))
    cv.set(12, 15, cv.c("navy", 2))
    cv.set(13, 15, cv.c("kuro", 2))
    cv.set(11, 16, cv.c("navy", 2))
    cv.set(12, 16, cv.c("kuro", 2))
    cv.set(13, 16, cv.c("kuro", 1))
    cv.hline(11, 13, 17, cv.c("darkwood", 1))

    return cv.im


def build_ov_sweets(pal: LoadedPalette) -> Image.Image:
    """9. wz-stall2-ov-sweets.png (16x32):
    Whimsical sweetshop candy pennant garland under eave (y=1..4), colorful glass
    candy apothecary jars + striped fizzing sweet box + royal pentagonal
    chocolate frog box on counter (y=11..17) with crisp silhouette separation.
    """
    cv = Canvas(16, 32, pal)

    # --- Hanging Sweetshop Pennant Garland & Brass Bell under Eave (x=3..12, y=1..4) ---
    cv.set(3, 1, cv.c("yellow", 4))
    cv.set(12, 1, cv.c("yellow", 4))
    cv.set(4, 2, cv.c("pink", 5))
    cv.set(5, 2, cv.c("pink", 4))
    cv.set(4, 3, cv.c("pink", 4))
    cv.set(5, 3, cv.c("pink", 3))
    cv.set(5, 4, cv.c("yellow", 4))

    cv.set(7, 2, cv.c("yellow", 5))
    cv.set(8, 2, cv.c("orange", 4))
    cv.set(7, 3, cv.c("cream", 6))
    cv.set(8, 3, cv.c("yellow", 4))
    cv.set(7, 4, cv.c("orange", 4))
    cv.set(8, 4, cv.c("orange", 3))

    cv.set(10, 2, cv.c("teal", 5))
    cv.set(11, 2, cv.c("teal", 4))
    cv.set(10, 3, cv.c("teal", 4))
    cv.set(11, 3, cv.c("teal", 3))
    cv.set(10, 4, cv.c("yellow", 4))

    # --- Counter Left: Two Colorful Glass Candy Apothecary Jars (x=2..5, y=11..17) ---
    # Jar 1 (x=2..3, y=11..16): lemon drops & pink sherbet balls
    cv.set(2, 11, cv.c("coolwhite", 5))
    cv.set(3, 11, cv.c("glass", 4))
    cv.set(2, 12, cv.c("white", 6))
    cv.set(3, 12, cv.c("coolwhite", 4))
    cv.set(2, 13, cv.c("yellow", 5))
    cv.set(3, 13, cv.c("pink", 5))
    cv.set(2, 14, cv.c("white", 6))
    cv.set(3, 14, cv.c("yellow", 4))
    cv.set(2, 15, cv.c("pink", 4))
    cv.set(3, 15, cv.c("orange", 4))
    cv.set(2, 16, cv.c("coolwhite", 4))
    cv.set(3, 16, cv.c("glass", 4))

    # Jar 2 (x=4..5, y=12..16): mint-teal & berry-red jelly beans
    cv.set(4, 12, cv.c("coolwhite", 5))
    cv.set(5, 12, cv.c("glass", 4))
    cv.set(4, 13, cv.c("teal", 5))
    cv.set(5, 13, cv.c("green", 4))
    cv.set(4, 14, cv.c("white", 6))
    cv.set(5, 14, cv.c("red", 4))
    cv.set(4, 15, cv.c("teal", 4))
    cv.set(5, 15, cv.c("red", 3))
    cv.set(4, 16, cv.c("coolwhite", 4))
    cv.set(5, 16, cv.c("glass", 3))
    cv.hline(2, 5, 17, cv.c("darkwood", 1))

    # (1px clean gap at x=6)

    # --- Counter Center: Striped Fizzing Sweet Boxes (x=7..8, y=12..17) ---
    cv.set(7, 12, cv.c("pink", 5))
    cv.set(8, 12, cv.c("cream", 6))
    cv.set(7, 13, cv.c("cream", 6))
    cv.set(8, 13, cv.c("pink", 4))
    cv.set(7, 14, cv.c("pink", 5))
    cv.set(8, 14, cv.c("yellow", 5))
    cv.set(7, 15, cv.c("cream", 5))
    cv.set(8, 15, cv.c("orange", 4))
    cv.set(7, 16, cv.c("pink", 3))
    cv.set(8, 16, cv.c("orange", 3))
    cv.hline(7, 8, 17, cv.c("darkwood", 1))

    # (1px clean gap at x=9)

    # --- Counter Right: Pentagonal Gold-Trimmed Chocolate Frog Box (x=10..13, y=12..17) ---
    cv.set(11, 12, cv.c("yellow", 5))
    cv.set(12, 12, cv.c("yellow", 4))
    cv.set(10, 13, cv.c("yellow", 5))
    cv.set(11, 13, cv.c("navy", 3))
    cv.set(12, 13, cv.c("maple", 3))
    cv.set(13, 13, cv.c("yellow", 4))
    cv.set(10, 14, cv.c("yellow", 4))
    cv.set(11, 14, cv.c("yellow", 5))
    cv.set(12, 14, cv.c("orange", 4))
    cv.set(13, 14, cv.c("yellow", 3))
    cv.set(10, 15, cv.c("yellow", 4))
    cv.set(11, 15, cv.c("navy", 2))
    cv.set(12, 15, cv.c("ink", 2))
    cv.set(13, 15, cv.c("orange", 3))
    cv.hline(10, 13, 16, cv.c("yellow", 3))
    cv.set(10, 16, cv.c("yellow", 4))
    cv.hline(10, 13, 17, cv.c("darkwood", 1))

    return cv.im


def build_ov_owls(pal: LoadedPalette) -> Image.Image:
    """10. wz-stall2-ov-owls.png (16x32):
    Miniature brass birdcage + warm glowing lantern under eave (y=1..8, x=3..11),
    brass owl-post parcel scales + stack of crimson wax-sealed letters on counter
    (y=11..17, x=3..11, leaving right brass corner plate on bay-r fully visible!).
    """
    cv = Canvas(16, 32, pal)

    # --- Hanging Left: Miniature Domed Brass Birdcage with Tiny Snowy Owl (x=3..7, y=1..8) ---
    cv.set(5, 1, cv.c("yellow", 4))
    cv.hline(4, 6, 2, cv.c("yellow", 5))
    cv.set(3, 3, cv.c("yellow", 4))
    cv.set(4, 3, cv.c("navy", 1))
    cv.set(5, 3, cv.c("yellow", 5))
    cv.set(6, 3, cv.c("navy", 1))
    cv.set(7, 3, cv.c("yellow", 3))

    cv.set(3, 4, cv.c("yellow", 4))
    cv.set(4, 4, cv.c("white", 6))
    cv.set(5, 4, cv.c("orange", 4))
    cv.set(6, 4, cv.c("white", 5))
    cv.set(7, 4, cv.c("orange", 3))

    cv.set(3, 5, cv.c("yellow", 3))
    cv.set(4, 5, cv.c("white", 5))
    cv.set(5, 5, cv.c("cream", 4))
    cv.set(6, 5, cv.c("navy", 1))
    cv.set(7, 5, cv.c("orange", 3))

    cv.set(3, 6, cv.c("yellow", 3))
    cv.set(4, 6, cv.c("cedar", 4))
    cv.set(5, 6, cv.c("yellow", 4))
    cv.set(6, 6, cv.c("cedar", 3))
    cv.set(7, 6, cv.c("orange", 2))

    cv.hline(3, 7, 7, cv.c("yellow", 4))
    cv.set(7, 7, cv.c("orange", 3))
    cv.set(5, 8, cv.c("orange", 3))

    # --- Hanging Right: Glowing Brass Owl-Post Lantern (x=9..11, y=1..6; clear of bay-r post!) ---
    cv.set(10, 1, cv.c("kuro", 3))
    cv.hline(9, 11, 2, cv.c("yellow", 4))
    cv.set(9, 3, cv.c("orange", 4))
    cv.set(10, 3, cv.c("yellow", 5))
    cv.set(11, 3, cv.c("orange", 4))
    cv.set(9, 4, cv.c("orange", 4))
    cv.set(10, 4, cv.c("white", 6))
    cv.set(11, 4, cv.c("orange", 3))
    cv.hline(9, 11, 5, cv.c("yellow", 3))
    cv.set(10, 6, cv.c("orange", 2))

    # --- Counter Left: Brass Owl-Post Balance Parcel Scales (x=3..7, y=11..17) ---
    cv.set(5, 11, cv.c("yellow", 5))
    cv.hline(3, 7, 12, cv.c("yellow", 4))
    cv.set(5, 12, cv.c("yellow", 5))
    cv.set(5, 13, cv.c("yellow", 4))
    cv.set(5, 14, cv.c("yellow", 5))
    cv.set(5, 15, cv.c("orange", 3))
    cv.hline(4, 6, 16, cv.c("yellow", 4))
    cv.set(6, 16, cv.c("orange", 3))

    cv.set(3, 13, cv.c("cedar", 5))
    cv.set(4, 13, cv.c("cream", 4))
    cv.set(3, 14, cv.c("yellow", 5))
    cv.set(4, 14, cv.c("yellow", 4))

    cv.set(7, 13, cv.c("yellow", 5))
    cv.set(6, 14, cv.c("yellow", 4))
    cv.set(7, 14, cv.c("orange", 3))
    cv.hline(3, 7, 17, cv.c("darkwood", 1))

    # (1px clean gap at x=8 separates brass scales from wax-sealed letters!)

    # --- Counter Right: Stack of Crimson Wax-Sealed Letters & Parcels (x=9..11, y=13..17) ---
    cv.hline(9, 11, 13, cv.c("cream", 6))
    cv.set(9, 14, cv.c("cream", 6))
    cv.set(10, 14, cv.c("red", 5))     # bright crimson wax seal 1
    cv.set(11, 14, cv.c("cream", 5))

    cv.set(9, 15, cv.c("cream", 5))
    cv.set(10, 15, cv.c("cream", 6))
    cv.set(11, 15, cv.c("red", 4))     # crimson wax seal 2

    cv.set(9, 16, cv.c("cedar", 5))    # kraft owl-post parcel base
    cv.set(10, 16, cv.c("cedar", 4))
    cv.set(11, 16, cv.c("cream", 3))
    cv.hline(9, 11, 17, cv.c("darkwood", 1))

    return cv.im


# =============================================================================
# 4. LOWER COURTYARD PUB SEATING (32x32): wz-stall2-seat-pub.png
# =============================================================================
def build_seat_pub(pal: LoadedPalette) -> Image.Image:
    """11. wz-stall2-seat-pub.png (32x32, lower courtyard snap):
    Strict 3/4 Orthographic dark carved oak wizard-alley pub bench (high coffered
    backrest & brass finials) + round carved oak table with two foaming golden
    butterbeer mugs + warm glowing tabletop lantern + grounded contact shadow.
    """
    cv = Canvas(32, 32, pal)

    # =========================================================================
    # 1. Grounded Contact Shadow Footprint (NO #000000; uses pavement[0]/asphalt[1])
    # =========================================================================
    cv.rect(5, 15, 26, 17, cv.c("pavement", 0))
    cv.hline(4, 27, 16, cv.c("asphalt", 1))

    # Elliptical grounded contact shadow under round pub table base (y=27..30)
    cv.hline(10, 21, 27, cv.c("asphalt", 1))
    cv.hline(8, 23, 28, cv.c("pavement", 0))
    cv.hline(8, 23, 29, cv.c("pavement", 0))
    cv.hline(10, 21, 30, cv.c("asphalt", 1))

    # =========================================================================
    # 2. Dark Carved Oak Wizard-Alley Pub Settle Bench (x=4..27, y=3..16)
    # =========================================================================
    cv.set(4, 3, cv.c("yellow", 5))
    cv.set(5, 3, cv.c("yellow", 3))
    cv.set(26, 3, cv.c("yellow", 4))
    cv.set(27, 3, cv.c("orange", 2))

    cv.hline(4, 27, 4, cv.c("wood", 4))
    cv.set(4, 4, cv.c("wood", 5))
    cv.set(15, 4, cv.c("yellow", 4))
    cv.set(16, 4, cv.c("yellow", 3))
    cv.set(27, 4, cv.c("darkwood", 3))

    muntins = {11, 15, 16, 20}
    for y in range(5, 9):
        cv.set(4, y, cv.c("wood", 5) if y <= 6 else cv.c("wood", 4))
        cv.set(5, y, cv.c("darkwood", 4))
        cv.set(26, y, cv.c("wood", 3))
        cv.set(27, y, cv.c("darkwood", 2))
        for x in range(6, 26):
            if x in muntins:
                cv.set(x, y, cv.c("wood", 4) if x in (11, 15, 20) else cv.c("darkwood", 3))
            elif y == 5:
                cv.set(x, y, cv.c("darkwood", 2))
            elif y == 8:
                cv.set(x, y, cv.c("wood", 3))
            else:
                cv.set(x, y, cv.c("darkwood", 4) if (x + y) % 2 == 0 else cv.c("wood", 2))

    for y in range(9, 13):
        cv.set(4, y, cv.c("wood", 5) if y == 9 else cv.c("wood", 4))
        cv.set(5, y, cv.c("yellow", 4) if y == 10 else cv.c("darkwood", 4))
        cv.set(26, y, cv.c("wood", 4) if y == 9 else cv.c("wood", 3))
        cv.set(27, y, cv.c("yellow", 3) if y == 10 else cv.c("darkwood", 2))

    cv.hline(6, 25, 9, cv.c("darkwood", 3))
    for x in range(6, 26):
        if 7 <= x <= 24:
            tuft = x in (10, 14, 17, 21)
            cv.set(x, 10, cv.c("maple", 4) if not tuft else cv.c("maple", 2))
            cv.set(x, 11, cv.c("red", 3) if not tuft else cv.c("maple", 3))
        else:
            cv.set(x, 10, cv.c("wood", 4))
            cv.set(x, 11, cv.c("wood", 3))

    cv.hline(4, 27, 12, cv.c("wood", 5))
    cv.set(4, 12, cv.c("yellow", 4))
    cv.set(27, 12, cv.c("yellow", 3))
    cv.hline(5, 26, 13, cv.c("darkwood", 2))

    for y in (14, 15, 16):
        cv.set(5, y, cv.c("wood", 4) if y < 16 else cv.c("darkwood", 2))
        cv.set(6, y, cv.c("darkwood", 3) if y < 16 else cv.c("darkwood", 1))
        cv.set(25, y, cv.c("wood", 3) if y < 16 else cv.c("darkwood", 2))
        cv.set(26, y, cv.c("darkwood", 2) if y < 16 else cv.c("darkwood", 1))

    # =========================================================================
    # 3. Round Carved Dark-Oak Pub Table in 3/4 Elliptical Projection (x=7..24, y=16..29)
    # =========================================================================
    row_spans = {
        16: (11, 20),
        17: (9, 22),
        18: (8, 23),
        19: (7, 24),
        20: (7, 24),
        21: (8, 23),
        22: (9, 22),
        23: (11, 20),
    }
    for y, (x0, x1) in row_spans.items():
        for x in range(x0, x1 + 1):
            if y == 16 or (y == 17 and x in (9, 10, 21, 22)):
                col = cv.c("cedar", 4) if x < 18 else cv.c("wood", 4)
            elif x in (x0, x0 + 1) and y <= 20:
                col = cv.c("cedar", 3)
            elif x == x1:
                col = cv.c("darkwood", 4)
            else:
                dist = abs(x - 15) + abs(y - 19) * 2
                if dist <= 4:
                    col = cv.c("cedar", 4)
                elif dist <= 7:
                    col = cv.c("wood", 5)
                else:
                    col = cv.c("wood", 4) if (x + y) % 3 != 0 else cv.c("darkwood", 5)
            cv.set(x, y, col)

    # Thick carved rim of round table (y=22..24)
    for x in range(8, 24):
        if x in (8, 23):
            cv.set(x, 22, cv.c("darkwood", 4))
        elif x in (9, 10, 21, 22):
            cv.set(x, 23, cv.c("wood", 4) if x < 16 else cv.c("darkwood", 4))
    for x in range(11, 21):
        cv.set(x, 24, cv.c("wood", 4) if x < 16 else cv.c("darkwood", 4))
    cv.set(10, 23, cv.c("yellow", 4))
    cv.set(15, 24, cv.c("yellow", 4))
    cv.set(21, 23, cv.c("orange", 3))

    # Turned central oak pedestal & 3 splayed feet (y=25..29)
    for y in (25, 26, 27):
        cv.set(14, y, cv.c("wood", 4))
        cv.set(15, y, cv.c("wood", 5) if y == 26 else cv.c("wood", 4))
        cv.set(16, y, cv.c("darkwood", 4))
        cv.set(17, y, cv.c("darkwood", 2))
    cv.set(12, 27, cv.c("wood", 4))
    cv.set(13, 27, cv.c("wood", 3))
    cv.set(10, 28, cv.c("wood", 5))
    cv.set(11, 28, cv.c("wood", 4))
    cv.set(12, 28, cv.c("darkwood", 3))
    cv.set(10, 29, cv.c("yellow", 3))
    cv.set(11, 29, cv.c("darkwood", 2))

    cv.set(15, 28, cv.c("wood", 4))
    cv.set(16, 28, cv.c("darkwood", 3))
    cv.set(15, 29, cv.c("yellow", 4))
    cv.set(16, 29, cv.c("darkwood", 2))

    cv.set(18, 27, cv.c("darkwood", 4))
    cv.set(19, 27, cv.c("darkwood", 3))
    cv.set(19, 28, cv.c("darkwood", 4))
    cv.set(20, 28, cv.c("wood", 3))
    cv.set(21, 28, cv.c("darkwood", 2))
    cv.set(20, 29, cv.c("darkwood", 2))
    cv.set(21, 29, cv.c("orange", 2))

    # =========================================================================
    # 4. Props on Round Table: Glowing Lantern + Two Foaming Butterbeer Mugs
    # =========================================================================
    # --- Center-Back Glowing Brass & Iron Pub Lantern (x=14..17, y=13..19) ---
    cv.set(15, 13, cv.c("yellow", 5))
    cv.set(16, 13, cv.c("yellow", 3))
    cv.hline(14, 17, 14, cv.c("kuro", 3))
    cv.set(14, 14, cv.c("kuro", 4))

    cv.set(14, 15, cv.c("orange", 4))
    cv.set(15, 15, cv.c("yellow", 5))
    cv.set(16, 15, cv.c("orange", 5))
    cv.set(17, 15, cv.c("orange", 3))

    cv.set(14, 16, cv.c("orange", 5))
    cv.set(15, 16, cv.c("white", 6))
    cv.set(16, 16, cv.c("yellow", 5))
    cv.set(17, 16, cv.c("orange", 4))

    cv.set(14, 17, cv.c("orange", 3))
    cv.set(15, 17, cv.c("yellow", 4))
    cv.set(16, 17, cv.c("orange", 4))
    cv.set(17, 17, cv.c("orange", 2))

    cv.hline(14, 17, 18, cv.c("yellow", 4))
    cv.set(17, 18, cv.c("orange", 3))
    cv.hline(14, 17, 19, cv.c("darkwood", 2))

    # --- Left Foaming Butterbeer Tankard Mug (x=8..12, y=16..21) ---
    cv.set(10, 16, cv.c("white", 6))
    cv.set(11, 16, cv.c("cream", 6))
    cv.set(9, 17, cv.c("white", 6))
    cv.set(10, 17, cv.c("white", 6))
    cv.set(11, 17, cv.c("cream", 5))
    cv.set(12, 17, cv.c("cream", 6))

    cv.set(8, 18, cv.c("coolwhite", 4))
    cv.set(9, 18, cv.c("yellow", 5))
    cv.set(10, 18, cv.c("orange", 5))
    cv.set(11, 18, cv.c("orange", 4))
    cv.set(12, 18, cv.c("white", 6))

    cv.set(8, 19, cv.c("glass", 4))
    cv.set(9, 19, cv.c("orange", 5))
    cv.set(10, 19, cv.c("orange", 4))
    cv.set(11, 19, cv.c("orange", 3))
    cv.set(12, 19, cv.c("orange", 2))

    cv.set(9, 20, cv.c("yellow", 4))
    cv.set(10, 20, cv.c("yellow", 3))
    cv.set(11, 20, cv.c("orange", 3))
    cv.set(12, 20, cv.c("orange", 2))
    cv.hline(9, 12, 21, cv.c("darkwood", 2))

    # --- Right Foaming Butterbeer Tankard Mug (x=19..23, y=16..21) ---
    cv.set(20, 16, cv.c("white", 6))
    cv.set(21, 16, cv.c("cream", 6))
    cv.set(19, 17, cv.c("white", 6))
    cv.set(20, 17, cv.c("cream", 6))
    cv.set(21, 17, cv.c("white", 6))
    cv.set(22, 17, cv.c("cream", 4))

    cv.set(19, 18, cv.c("white", 6))
    cv.set(20, 18, cv.c("yellow", 5))
    cv.set(21, 18, cv.c("orange", 4))
    cv.set(22, 18, cv.c("orange", 3))
    cv.set(23, 18, cv.c("coolwhite", 4))

    cv.set(19, 19, cv.c("orange", 5))
    cv.set(20, 19, cv.c("orange", 4))
    cv.set(21, 19, cv.c("orange", 3))
    cv.set(22, 19, cv.c("orange", 2))
    cv.set(23, 19, cv.c("glass", 3))

    cv.set(19, 20, cv.c("yellow", 4))
    cv.set(20, 20, cv.c("yellow", 3))
    cv.set(21, 20, cv.c("orange", 3))
    cv.set(22, 20, cv.c("orange", 2))
    cv.hline(19, 22, 21, cv.c("darkwood", 2))

    return cv.im


# =============================================================================
# 5. VERIFICATION GATES (raise ValueError on any violation)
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
        print(f"  h-seam {name:<24} alphaDiff={a_diff} pixelDiffRows={c_diff}")
        if a_diff != 0 or c_diff != 0:
            raise ValueError(f"Horizontal seam failure on {name}: alphaDiff={a_diff}, pixelDiffRows={c_diff}")

    v_alpha_mismatches = 0
    for name, top_a, bot_a in v_pairs:
        va_diff = int(((top_a == 255) != (bot_a == 255)).sum())
        v_alpha_mismatches += va_diff
        print(f"  v-seam {name:<24} alphaDiff={va_diff}")
        if va_diff != 0:
            raise ValueError(f"Vertical alpha seam failure on {name}: alphaDiff={va_diff}")

    for fname, im in overlays:
        if im.size != (16, 32):
            raise ValueError(f"{fname}: expected 16x32, got {im.size}")
        arr = np.asarray(im)
        total_px = 16 * 32
        trans_px = int((arr[:, :, 3] == 0).sum())
        trans_ratio = trans_px / total_px
        if trans_ratio < 0.45:
            raise ValueError(f"{fname}: transparent ratio {trans_ratio:.3f} < 0.45")
        if int(arr[0, :, 3].sum()) != 0:
            raise ValueError(f"{fname}: row y=0 must be transparent")
        if int(arr[:, 0, 3].sum()) != 0 or int(arr[:, 15, 3].sum()) != 0:
            raise ValueError(f"{fname}: columns x=0 and x=15 must be transparent")
        if int(arr[9:11, :, 3].sum()) != 0:
            raise ValueError(f"{fname}: y=9..10 gap between eave and counter must be clean")
        if int(arr[18:, :, 3].sum()) != 0:
            raise ValueError(f"{fname}: y=18..31 must stay transparent to expose walnut counter lip & apron")
        print(f"  overlay {fname:<25} transparent={trans_px}/{total_px} ({trans_ratio * 100:.1f}%)")

    return {
        "alphaMismatches": alpha_mismatches,
        "verticalAlphaMismatches": v_alpha_mismatches,
        "rgbSeamMismatches": rgb_seam_mismatches,
    }


# =============================================================================
# 6. 4X PREVIEW COMPOSITE SHEET: preview_4x.png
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
    seat_pub: Image.Image,
    out_path: Path,
) -> None:
    scene_w, scene_h = 126, 96
    ground_a = (*pal.ramps["asphalt"][1], 255)
    ground_b = (*pal.ramps["pavement"][1], 255)
    grout = (*pal.ramps["asphalt"][0], 255)

    bg = Image.new("RGBA", (scene_w, scene_h), ground_a)
    draw = ImageDraw.Draw(bg)

    for y in range(0, 57):
        row_shift = 4 if (y // 6) % 2 == 1 else 0
        for x in range(0, scene_w):
            if y % 6 == 0 or (x + row_shift) % 8 == 0:
                bg.putpixel((x, y), grout)
            elif (x * 3 + y * 5) % 13 == 0:
                bg.putpixel((x, y), ground_b)

    roof_tiles = [roof_l, roof_m, roof_m, roof_r]
    bay_tiles = [bay_l, bay_m, bay_m, bay_r]
    for col, r_im in enumerate(roof_tiles):
        bg.alpha_composite(r_im, (6 + col * 16, 5))
    for col, b_im in enumerate(bay_tiles):
        bg.alpha_composite(b_im, (6 + col * 16, 21))
    for col, (_, ov_im) in enumerate(overlays):
        bg.alpha_composite(ov_im, (6 + col * 16, 21))

    bg.alpha_composite(seat_pub, (84, 20))

    draw.line([(0, 57), (scene_w - 1, 57)], fill=(*pal.ramps["kuro"][3], 255))

    chk_a = (*pal.ramps["asphalt"][1], 255)
    chk_b = (*pal.ramps["asphalt"][2], 255)
    for y in range(58, scene_h):
        for x in range(0, scene_w):
            bg.putpixel((x, y), chk_a if ((x // 2 + y // 2) % 2 == 0) else chk_b)

    for idx, (_, ov_im) in enumerate(overlays):
        bg.alpha_composite(ov_im, (6 + idx * 19, 60))
    bg.alpha_composite(seat_pub, (86, 60))

    up4 = bg.resize((scene_w * 4, scene_h * 4), resample=Image.Resampling.NEAREST)
    up4.save(out_path)


def main() -> None:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    pal = load_palette(PALETTE_PATH)

    roof_l, roof_m, roof_r = build_roof_parts(pal)
    bay_l, bay_m, bay_r = build_bay_parts(pal)

    overlays: list[tuple[str, Image.Image]] = [
        ("wz-stall2-ov-potions.png", build_ov_potions(pal)),
        ("wz-stall2-ov-wands.png", build_ov_wands(pal)),
        ("wz-stall2-ov-sweets.png", build_ov_sweets(pal)),
        ("wz-stall2-ov-owls.png", build_ov_owls(pal)),
    ]
    seat_pub = build_seat_pub(pal)

    all_parts: list[tuple[str, Image.Image]] = [
        ("wz-stall2-roof-l.png", roof_l),
        ("wz-stall2-roof-m.png", roof_m),
        ("wz-stall2-roof-r.png", roof_r),
        ("wz-stall2-bay-l.png", bay_l),
        ("wz-stall2-bay-m.png", bay_m),
        ("wz-stall2-bay-r.png", bay_r),
        *overlays,
        ("wz-stall2-seat-pub.png", seat_pub),
    ]

    if len(all_parts) != 11:
        raise ValueError(f"Expected 11 parts, got {len(all_parts)}")

    print(f"Loaded palette: {pal.name} ({len(pal.allowed_rgb)} locked RGB colors)")
    for fname, im in all_parts:
        out_p = PARTS_DIR / fname
        im.save(out_p)
        rep = verify_part_image(out_p, pal)
        sha = pixel_sha256(im)[:12]
        total_px = rep.width * rep.height
        trans_pct = 100.0 * (total_px - rep.opaque_pixels) / total_px
        print(
            f"  {fname:<26} {rep.width:2d}x{rep.height:<2d} "
            f"ok={str(rep.ok):<5} opaque={rep.opaque_pixels:3d}/{total_px:<4d} (trans={trans_pct:4.1f}%) "
            f"uniq={rep.unique_colors:2d} pv={rep.palette_violations} av={rep.alpha_violations} "
            f"pure_black={rep.pure_black_pixels} dark0={rep.interior_dark0_ratio:.3f} sha={sha}"
        )
        if (
            not rep.ok
            or rep.palette_violations != 0
            or rep.alpha_violations != 0
            or rep.pure_black_pixels != 0
        ):
            raise ValueError(f"Verification failed for {fname}: {rep.errors}")

    verify_seams_and_overlays(roof_l, roof_m, roof_r, bay_l, bay_m, bay_r, overlays)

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
        seat_pub,
        preview_path,
    )
    print(f"Saved 4x preview: {preview_path} ({126 * 4}x{96 * 4})")


if __name__ == "__main__":
    main()
