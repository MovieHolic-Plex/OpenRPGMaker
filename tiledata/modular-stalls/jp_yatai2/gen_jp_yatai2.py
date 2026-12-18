#!/usr/bin/env python3
"""Generate the complete 11-part 2-Layer Modular Stall Kit for `jp_city`
(`jp_yatai2`, prefix `jp-yatai2`) in strict 3/4 Orthographic RPG top-down pixel art.

Outputs (inside target scratch directory only):
  parts/jp-yatai2-roof-l.png       (16x16)
  parts/jp-yatai2-roof-m.png       (16x16)
  parts/jp-yatai2-roof-r.png       (16x16)
  parts/jp-yatai2-bay-l.png        (16x32)
  parts/jp-yatai2-bay-m.png        (16x32)
  parts/jp-yatai2-bay-r.png        (16x32)
  parts/jp-yatai2-ov-takoyaki.png  (16x32)
  parts/jp-yatai2-ov-kakigori.png  (16x32)
  parts/jp-yatai2-ov-mujin.png     (16x32)
  parts/jp-yatai2-ov-ramen.png     (16x32)
  parts/jp-yatai2-seat-bench.png   (32x32)
  preview_4x.png                   (4x nearest-neighbor composite preview)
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
    "scratch/wave2c_draw/jp_yatai2"
)
PARTS_DIR = OUT_DIR / "parts"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)
DARK_GROUND_A: RGBA = (42, 40, 56, 255)
DARK_GROUND_B: RGBA = (48, 46, 62, 255)
DARK_GROUND_GRID: RGBA = (36, 34, 48, 255)
CHECKER_A: RGBA = (34, 32, 44, 255)
CHECKER_B: RGBA = (46, 44, 58, 255)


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


def rgba(rgb: tuple[int, int, int]) -> RGBA:
    return (int(rgb[0]), int(rgb[1]), int(rgb[2]), 255)


# =============================================================================
# 1. Structural Roof Parts: jp-yatai2-roof-{l,m,r}.png (16x16)
# =============================================================================
def _roof_mid_grid(pal: LoadedPalette) -> list[list[RGBA]]:
    """Build 16x16 grid for `jp-yatai2-roof-m` with exact `col[15] == col[0]`.

    4px red-and-white vertical canvas awning stripes (period 8px):
      White stripe A (wraps seam): x = [14, 15, 0, 1] -> u=1 (x=15) & u=2 (x=0) identical!
      Red stripe A:                x = [2, 3, 4, 5]
      White stripe B:              x = [6, 7, 8, 9]
      Red stripe B:                x = [10, 11, 12, 13]
    """
    R = pal.ramps
    ced = [rgba(c) for c in R["cedar"]]
    wd = [rgba(c) for c in R["wood"]]
    dw = [rgba(c) for c in R["darkwood"]]
    red = [rgba(c) for c in R["red"]]
    mp = [rgba(c) for c in R["maple"]]
    wh = [rgba(c) for c in R["white"]]
    cr = [rgba(c) for c in R["cream"]]
    st = [rgba(c) for c in R["steel"]]

    grid: list[list[RGBA]] = [[TRANSPARENT for _ in range(16)] for _ in range(16)]

    # y=0..1: transparent sky margin above 0-degree horizontal ridge
    # y=2: dark top contour of horizontal cedar/steel ridge cap
    for x in range(16):
        grid[2][x] = st[2] if x in (5, 13) else wd[1]

    # y=3: 0-degree horizontal cedar ridge batten with metal clamp pins at x=5, 13
    for x in range(16):
        if x in (5, 13):
            grid[3][x] = st[5]
        elif x in (6, 14):
            grid[3][x] = ced[6]
        else:
            grid[3][x] = ced[5]

    white_stripes = ([14, 15, 0, 1], [6, 7, 8, 9])
    red_stripes = ([2, 3, 4, 5], [10, 11, 12, 13])

    # y=4..11: pitched 3/4 striped canvas awning slope (sunlit upper -> mid -> lower)
    # Within each 4px stripe [u=0, u=1, u=2, u=3], u=1 and u=2 share exact colors
    # so x=15 (u=1) == x=0 (u=2) on every single row!
    white_slope_rows: list[tuple[RGBA, RGBA, RGBA, RGBA]] = [
        (wh[6], wh[6], wh[6], wh[5]),  # y=4 upper sunlit canvas near ridge
        (wh[6], wh[6], wh[6], wh[4]),  # y=5
        (wh[6], wh[5], wh[5], wh[4]),  # y=6
        (wh[5], wh[5], wh[5], wh[3]),  # y=7 mid slope
        (cr[6], wh[5], wh[5], wh[3]),  # y=8 subtle horizontal canvas weave sheen
        (wh[5], cr[5], cr[5], wh[3]),  # y=9
        (wh[4], wh[4], wh[4], wh[2]),  # y=10 lower slope approaching front hem
        (wh[3], wh[3], wh[3], wh[1]),  # y=11 pre-crease shade
    ]
    red_slope_rows: list[tuple[RGBA, RGBA, RGBA, RGBA]] = [
        (red[5], red[4], red[4], red[3]),  # y=4 upper sunlit festival red
        (red[4], red[4], red[4], red[3]),  # y=5
        (red[4], red[4], red[4], mp[3]),   # y=6
        (red[4], red[3], red[3], red[2]),  # y=7 mid slope
        (red[4], red[3], red[3], mp[2]),   # y=8
        (red[3], red[3], red[3], red[2]),  # y=9
        (red[3], mp[3], mp[3], red[1]),    # y=10 lower slope
        (red[2], red[2], red[2], mp[1]),   # y=11 pre-crease shade
    ]

    for dy, y in enumerate(range(4, 12)):
        w_row = white_slope_rows[dy]
        r_row = red_slope_rows[dy]
        for xs in white_stripes:
            for u, x in enumerate(xs):
                grid[y][x] = w_row[u]
        for xs in red_stripes:
            for u, x in enumerate(xs):
                grid[y][x] = r_row[u]

    # y=12: crisp horizontal front eave rod / stitched canvas fold line
    for xs in white_stripes:
        row12_w = (wh[2], wh[4], wh[4], wh[1])
        for u, x in enumerate(xs):
            grid[12][x] = row12_w[u]
    for xs in red_stripes:
        row12_r = (red[1], red[3], red[3], mp[1])
        for u, x in enumerate(xs):
            grid[12][x] = row12_r[u]

    # y=13..15: scalloped red-and-white hanging valance lip
    # Each 4px stripe forms one rounded scallop tab; at y=15, u=0 & u=3 recede into
    # deep eave shadow (dw[1]) while u=1 & u=2 form the rounded scallop bottom tip!
    val_w_13 = (wh[5], wh[6], wh[6], wh[4])
    val_w_14 = (wh[3], wh[5], wh[5], wh[2])
    val_w_15 = (dw[1], cr[4], cr[4], dw[1])

    val_r_13 = (red[3], red[4], red[4], red[2])
    val_r_14 = (red[2], red[3], red[3], mp[2])
    val_r_15 = (dw[1], red[2], red[2], dw[1])

    for xs in white_stripes:
        for u, x in enumerate(xs):
            grid[13][x] = val_w_13[u]
            grid[14][x] = val_w_14[u]
            grid[15][x] = val_w_15[u]

    for xs in red_stripes:
        for u, x in enumerate(xs):
            grid[13][x] = val_r_13[u]
            grid[14][x] = val_r_14[u]
            grid[15][x] = val_r_15[u]

    for y in range(16):
        if grid[y][15] != grid[y][0]:
            raise ValueError(f"roof-m seam mismatch at row {y}: {grid[y][15]} != {grid[y][0]}")

    return grid


def build_roof_parts(pal: LoadedPalette) -> tuple[Image.Image, Image.Image, Image.Image]:
    R = pal.ramps
    ced = [rgba(c) for c in R["cedar"]]
    wd = [rgba(c) for c in R["wood"]]
    dw = [rgba(c) for c in R["darkwood"]]
    st = [rgba(c) for c in R["steel"]]

    mid_grid = _roof_mid_grid(pal)

    # 1) jp-yatai2-roof-m.png (16x16)
    im_m = Image.new("RGBA", (16, 16), TRANSPARENT)
    px_m = im_m.load()
    for y in range(16):
        for x in range(16):
            px_m[x, y] = mid_grid[y][x]

    # 2) jp-yatai2-roof-l.png (16x16)
    # x=0 transparent; x=1..2 NW-lit warm cedar gable trim & awning arm; x=3..15 matches mid_grid
    im_l = Image.new("RGBA", (16, 16), TRANSPARENT)
    px_l = im_l.load()
    for y in range(2, 16):
        for x in range(3, 16):
            px_l[x, y] = mid_grid[y][x]

    px_l[1, 2] = wd[1]
    px_l[2, 2] = wd[1]
    px_l[1, 3] = wd[2]
    px_l[2, 3] = st[5]  # steel corner ridge bracket

    for y in range(4, 12):
        px_l[1, y] = wd[1]
        px_l[2, y] = ced[6] if y < 8 else ced[5]

    px_l[1, 12] = wd[1]
    px_l[2, 12] = st[5]

    # y=13..15 at x=1..2: cedar eave post cap connecting directly to bay-l post (x=1..3)
    px_l[1, 13] = wd[1]
    px_l[2, 13] = ced[5]
    px_l[1, 14] = wd[1]
    px_l[2, 14] = ced[4]
    px_l[1, 15] = dw[1]
    px_l[2, 15] = ced[3]

    # 3) jp-yatai2-roof-r.png (16x16)
    # x=0..12 matches mid_grid (preserving col[0] == roof-m col[15]); x=13..14 SE-shaded cedar trim; x=15 transparent
    im_r = Image.new("RGBA", (16, 16), TRANSPARENT)
    px_r = im_r.load()
    for y in range(2, 16):
        for x in range(0, 13):
            px_r[x, y] = mid_grid[y][x]

    px_r[13, 2] = wd[1]
    px_r[14, 2] = dw[1]
    px_r[13, 3] = st[3]
    px_r[14, 3] = wd[1]

    for y in range(4, 12):
        px_r[13, y] = ced[4] if y < 8 else ced[3]
        px_r[14, y] = wd[1]

    px_r[13, 12] = st[3]
    px_r[14, 12] = wd[1]

    px_r[13, 13] = ced[3]
    px_r[14, 13] = wd[1]
    px_r[13, 14] = ced[2]
    px_r[14, 14] = wd[1]
    px_r[13, 15] = ced[1]
    px_r[14, 15] = dw[1]

    return im_l, im_m, im_r


# =============================================================================
# 2. Structural Bay Parts: jp-yatai2-bay-{l,m,r}.png (16x32)
# =============================================================================
def _bay_mid_grid(pal: LoadedPalette) -> list[list[RGBA]]:
    """Build 16x32 grid for `jp-yatai2-bay-m` with exact `col[15] == col[0]`."""
    R = pal.ramps
    ced = [rgba(c) for c in R["cedar"]]
    wd = [rgba(c) for c in R["wood"]]
    dw = [rgba(c) for c in R["darkwood"]]
    cr = [rgba(c) for c in R["cream"]]
    yel = [rgba(c) for c in R["yellow"]]
    org = [rgba(c) for c in R["orange"]]
    pav = [rgba(c) for c in R["pavement"]]
    asp = [rgba(c) for c in R["asphalt"]]

    grid: list[list[RGBA]] = [[TRANSPARENT for _ in range(16)] for _ in range(32)]

    # y=0..1: deep eave / valance under-shadow + warm festival string-light cord
    for x in range(16):
        grid[0][x] = dw[1]
        if x in (4, 12):
            grid[1][x] = org[4]  # warm glowing festival bulb socket under eave
        elif x in (3, 5, 11, 13):
            grid[1][x] = dw[3]
        else:
            grid[1][x] = dw[2]

    # y=2..10: recessed dark warm stall interior backdrop (low-contrast so overlays pop)
    # Warm mini festival bulb tip at (4,2) & (12,2); subtle horizontal shelf rails at y=5, 9
    v_studs = {2, 10}
    for y in range(2, 11):
        for x in range(16):
            if y == 2 and x in (4, 12):
                grid[y][x] = yel[5]
            elif y == 2 and x in (3, 5, 11, 13):
                grid[y][x] = dw[3]
            elif y in (5, 9):
                grid[y][x] = wd[3] if x in v_studs else dw[3]
            elif x in v_studs:
                grid[y][x] = dw[2]
            else:
                grid[y][x] = dw[1] if y in (2, 6, 10) else dw[2]

    # y=11: recessed back counter riser / prep curb
    for x in range(16):
        grid[11][x] = ced[2] if x in (6, 14) else ced[3]

    # y=12..18: 3/4 flat wooden serving counter top deck (y=12..17) + bright front lip (y=18)
    for x in range(16):
        grid[12][x] = ced[4] if x in (3, 11) else ced[5]
        grid[13][x] = ced[6] if x not in (7, 14) else ced[5]
        grid[14][x] = cr[4] if x in (4, 5, 12, 13) else ced[6]
        grid[15][x] = ced[5] if x not in (2, 10) else ced[4]  # subtle horizontal plank join
        grid[16][x] = ced[6] if x not in (6, 13) else ced[5]
        grid[17][x] = ced[5] if x in (5, 13) else ced[6]
        grid[18][x] = ced[6] if x in (2, 10) else cr[5]       # sunlit beveled front counter lip

    # y=19..27: slatted warm cedar wooden front apron
    # 4px slat period: grooves at x in {2, 6, 10, 14}; rhs shade at {1, 5, 9, 13};
    # lit face at {3, 4, 7, 8, 11, 12, 15, 0} -> col[15] == col[0]!
    grooves = {2, 6, 10, 14}
    rhs_slat = {1, 5, 9, 13}

    # y=19: crisp overhang shadow directly beneath front counter lip
    for x in range(16):
        grid[19][x] = dw[1] if x in grooves else wd[2]

    # y=20..22: upper vertical cedar slats
    for y in range(20, 23):
        for x in range(16):
            if x in grooves:
                grid[y][x] = wd[2]
            elif x in rhs_slat:
                grid[y][x] = ced[4]
            else:
                grid[y][x] = ced[5]

    # y=23..24: horizontal cedar tie rail across slatted apron
    for x in range(16):
        if x in (4, 12):
            grid[23][x] = ced[4]
            grid[24][x] = ced[2]
        else:
            grid[23][x] = ced[6]
            grid[24][x] = ced[4]

    # y=25..27: lower vertical cedar slats (slightly deeper tone toward street)
    for y in range(25, 28):
        for x in range(16):
            if x in grooves:
                grid[y][x] = wd[1] if y == 25 else wd[2]
            elif x in rhs_slat:
                grid[y][x] = ced[3]
            else:
                grid[y][x] = ced[3] if y == 25 else ced[4]

    # y=28..29: sturdy bottom cedar sill beam / kickboard
    for x in range(16):
        grid[28][x] = ced[4] if x in (6, 14) else ced[5]
        grid[29][x] = ced[2] if x not in (4, 12) else wd[2]

    # y=30..31: recessed under-stall shadow & grounded street contact shadow (zero #000000)
    for x in range(16):
        grid[30][x] = dw[1] if x not in (3, 11) else wd[2]
        grid[31][x] = pav[0] if x not in (4, 12) else asp[1]

    for y in range(32):
        if grid[y][15] != grid[y][0]:
            raise ValueError(f"bay-m seam mismatch at row {y}: {grid[y][15]} != {grid[y][0]}")

    return grid


def build_bay_parts(pal: LoadedPalette) -> tuple[Image.Image, Image.Image, Image.Image]:
    R = pal.ramps
    ced = [rgba(c) for c in R["cedar"]]
    wd = [rgba(c) for c in R["wood"]]
    dw = [rgba(c) for c in R["darkwood"]]
    cr = [rgba(c) for c in R["cream"]]
    st = [rgba(c) for c in R["steel"]]
    pav = [rgba(c) for c in R["pavement"]]
    asp = [rgba(c) for c in R["asphalt"]]

    mid_grid = _bay_mid_grid(pal)

    # 1) jp-yatai2-bay-m.png (16x32)
    im_m = Image.new("RGBA", (16, 32), TRANSPARENT)
    px_m = im_m.load()
    for y in range(32):
        for x in range(16):
            px_m[x, y] = mid_grid[y][x]

    # 2) jp-yatai2-bay-l.png (16x32)
    # x=0 transparent; x=1..3 NW-lit warm cedar corner post; x=4..15 matches mid_grid
    im_l = Image.new("RGBA", (16, 32), TRANSPARENT)
    px_l = im_l.load()
    for y in range(32):
        for x in range(4, 16):
            px_l[x, y] = mid_grid[y][x]

    for y in range(32):
        if y in (0, 1):
            px_l[1, y] = dw[1]
            px_l[2, y] = ced[3] if y == 0 else ced[4]
            px_l[3, y] = ced[2]
        elif 2 <= y <= 10:
            px_l[1, y] = wd[1]
            if y == 5:
                px_l[2, y] = st[5]  # metal post tie collar
                px_l[3, y] = st[3]
            else:
                px_l[2, y] = ced[6] if y < 7 else ced[5]
                px_l[3, y] = ced[4]
        elif y == 11:
            px_l[1, y] = wd[1]
            px_l[2, y] = ced[5]
            px_l[3, y] = ced[3]
        elif 12 <= y <= 18:
            # Counter mortised cleanly into left cedar corner post
            px_l[1, y] = wd[1]
            if y == 18:
                px_l[2, y] = cr[4]
                px_l[3, y] = cr[5]
            else:
                px_l[2, y] = ced[5]
                px_l[3, y] = ced[6]
        elif y == 19:
            px_l[1, y] = wd[1]
            px_l[2, y] = ced[3]
            px_l[3, y] = wd[2]
        elif 20 <= y <= 27:
            px_l[1, y] = wd[1]
            if y in (23, 24):
                px_l[2, y] = ced[6] if y == 23 else ced[4]
                px_l[3, y] = ced[5] if y == 23 else ced[3]
            else:
                px_l[2, y] = ced[5] if y < 25 else ced[4]
                px_l[3, y] = ced[3] if y < 25 else ced[2]
        elif y in (28, 29):
            px_l[1, y] = wd[1]
            px_l[2, y] = st[4] if y == 29 else ced[5]  # sturdy corner caster/foot plate
            px_l[3, y] = st[3] if y == 29 else ced[4]
        elif y == 30:
            px_l[1, y] = dw[1]
            px_l[2, y] = st[2]
            px_l[3, y] = dw[1]
        else:
            px_l[1, y] = pav[0]
            px_l[2, y] = asp[1]
            px_l[3, y] = pav[0]

    # 3) jp-yatai2-bay-r.png (16x32)
    # x=0..11 matches mid_grid (preserving col[0] == bay-m col[15]); x=12..14 SE-shaded cedar post; x=15 transparent
    im_r = Image.new("RGBA", (16, 32), TRANSPARENT)
    px_r = im_r.load()
    for y in range(32):
        for x in range(0, 12):
            px_r[x, y] = mid_grid[y][x]

    for y in range(32):
        if y in (0, 1):
            px_r[12, y] = ced[2]
            px_r[13, y] = wd[2]
            px_r[14, y] = dw[1]
        elif 2 <= y <= 10:
            if y == 5:
                px_r[12, y] = st[4]
                px_r[13, y] = st[2]
            else:
                px_r[12, y] = ced[4]
                px_r[13, y] = ced[3]
            px_r[14, y] = wd[1]
        elif y == 11:
            px_r[12, y] = ced[3]
            px_r[13, y] = ced[2]
            px_r[14, y] = wd[1]
        elif 12 <= y <= 18:
            if y == 18:
                px_r[12, y] = cr[4]
                px_r[13, y] = ced[5]
            else:
                px_r[12, y] = ced[5]
                px_r[13, y] = ced[4]
            px_r[14, y] = wd[1]
        elif y == 19:
            px_r[12, y] = wd[2]
            px_r[13, y] = dw[2]
            px_r[14, y] = wd[1]
        elif 20 <= y <= 27:
            if y in (23, 24):
                px_r[12, y] = ced[5] if y == 23 else ced[3]
                px_r[13, y] = ced[3] if y == 23 else ced[2]
            else:
                px_r[12, y] = ced[4] if y < 25 else ced[3]
                px_r[13, y] = ced[2]
            px_r[14, y] = wd[1]
        elif y in (28, 29):
            px_r[12, y] = st[3] if y == 29 else ced[4]
            px_r[13, y] = st[2] if y == 29 else ced[2]
            px_r[14, y] = wd[1]
        elif y == 30:
            px_r[12, y] = dw[1]
            px_r[13, y] = st[1]
            px_r[14, y] = dw[1]
        else:
            px_r[12, y] = pav[0]
            px_r[13, y] = asp[1]
            px_r[14, y] = pav[0]

    return im_l, im_m, im_r


# =============================================================================
# 3. Transparent Upper Overlays (16x32, >=45% transparent, safe x=2..13)
# =============================================================================
def build_ov_takoyaki(pal: LoadedPalette) -> Image.Image:
    """7. jp-yatai2-ov-takoyaki.png (16x32):
    Takoyaki griddle, octopus red noren, sauce bottles, menu tag.
    """
    cv = Canvas(16, 32, pal)

    # --- Hanging Octopus Red Noren (x=2..10, y=1..7) ---
    cv.hline(2, 13, 1, cv.c("cedar", 5))
    # Left & right red noren panels (x=2..5, x=7..10) + center join at x=6 (y=2..4)
    cv.rect(2, 2, 10, 6, cv.c("red", 3))
    cv.hline(2, 10, 2, cv.c("red", 4))
    cv.vline(2, 2, 7, cv.c("red", 4))
    cv.vline(10, 2, 7, cv.c("red", 2))
    cv.hline(2, 5, 7, cv.c("red", 2))
    cv.hline(7, 10, 7, cv.c("red", 2))
    # Center noren slit at (6, 6..7) left dark/open
    cv.set(6, 6, cv.c("maple", 1))
    cv.px[6, 7] = TRANSPARENT

    # Crisp cute white/pink Octopus emblem centered on red noren (x=4..8, y=3..6)
    cv.hline(5, 7, 3, cv.c("white", 6))      # round octopus head dome
    cv.set(4, 4, cv.c("pink", 5))
    cv.set(5, 4, cv.c("kuro", 1))            # left eye
    cv.set(6, 4, cv.c("white", 6))
    cv.set(7, 4, cv.c("kuro", 1))            # right eye
    cv.set(8, 4, cv.c("pink", 4))
    cv.set(4, 5, cv.c("white", 6))           # curled tentacles
    cv.set(5, 5, cv.c("pink", 5))
    cv.set(7, 5, cv.c("pink", 5))
    cv.set(8, 5, cv.c("white", 5))
    cv.set(3, 6, cv.c("pink", 5))
    cv.set(5, 6, cv.c("white", 5))
    cv.set(7, 6, cv.c("white", 5))
    cv.set(9, 6, cv.c("pink", 4))

    # --- Hanging Vertical Menu Tag (x=11..13, y=2..7) ---
    cv.rect(11, 2, 13, 7, cv.c("cream", 6))
    cv.hline(11, 13, 2, cv.c("red", 4))      # red festival price header
    cv.set(12, 4, cv.c("kuro", 1))           # vertical kanji brush ticks
    cv.set(12, 5, cv.c("kuro", 2))
    cv.set(12, 6, cv.c("red", 3))
    cv.vline(13, 3, 7, cv.c("cream", 4))

    # --- Cast-Iron Takoyaki Griddle on Counter (x=2..9, y=11..17) ---
    cv.rect(2, 11, 9, 15, cv.c("kuro", 2))
    cv.hline(2, 9, 11, cv.c("kuro", 4))      # NW metallic teppan rim
    cv.vline(2, 11, 15, cv.c("kuro", 3))
    cv.vline(9, 11, 15, cv.c("kuro", 1))
    # 3x2 grid of 2x2 spherical golden takoyaki balls (NW highlight + sauce glaze + SE dimple shade)
    for by in (12, 14):
        for bx in (3, 5, 7):
            cv.set(bx, by, cv.c("yellow", 5))          # NW golden batter highlight
            cv.set(bx + 1, by, cv.c("cha", 3))         # savory brown takoyaki sauce glaze
            cv.set(bx, by + 1, cv.c("orange", 4))      # baked golden-orange lower curve
            cv.set(bx + 1, by + 1, cv.c("kuro", 1))    # dark iron mold pocket separation
    cv.set(5, 12, cv.c("green", 4))          # green aonori fleck accent
    cv.set(4, 14, cv.c("cream", 6))          # criss-cross Kewpie mayo drizzle glint
    cv.set(7, 14, cv.c("green", 4))          # green aonori fleck accent
    # Stainless gas base & subtle burner glow (y=16) + contact shadow (y=17)
    cv.hline(2, 9, 16, cv.c("steel", 3))
    cv.set(4, 16, cv.c("orange", 4))
    cv.set(7, 16, cv.c("orange", 4))
    cv.hline(2, 9, 17, cv.c("wood", 2))

    # --- Sauce & Mayonnaise Squeeze Bottles (x=10..13, y=11..17) ---
    # Brown Takoyaki Sauce bottle (x=10..11, y=11..16)
    cv.set(10, 11, cv.c("red", 4))           # red squeeze nozzle
    cv.rect(10, 12, 11, 16, cv.c("wood", 3))
    cv.vline(10, 12, 16, cv.c("cha", 4))
    cv.set(10, 14, cv.c("white", 6))         # white bottle label
    cv.set(11, 14, cv.c("cream", 4))
    # Cream Kewpie Mayonnaise bottle (x=12..13, y=11..16)
    cv.set(12, 11, cv.c("red", 4))           # red cap tip
    cv.rect(12, 12, 13, 16, cv.c("cream", 6))
    cv.vline(13, 12, 16, cv.c("cream", 4))
    cv.set(12, 14, cv.c("red", 4))           # red Kewpie band accent
    cv.hline(10, 13, 17, cv.c("wood", 2))

    return cv.im


def build_ov_kakigori(pal: LoadedPalette) -> Image.Image:
    """8. jp-yatai2-ov-kakigori.png (16x32):
    Shaved ice machine, blue/white wave banner, red/green/yellow syrup bottles.
    """
    cv = Canvas(16, 32, pal)

    # --- Blue/White Wave Kakigori (`氷`) Banner (x=2..13, y=1..7) ---
    cv.hline(2, 13, 1, cv.c("cedar", 5))
    cv.rect(2, 2, 13, 5, cv.c("white", 6))
    cv.vline(2, 2, 6, cv.c("coolwhite", 5))
    cv.vline(13, 2, 6, cv.c("coolwhite", 3))

    # Bold crimson `氷` (ice) brush character centered at x=6..9, y=2..4
    cv.set(7, 2, cv.c("red", 4))
    cv.set(8, 2, cv.c("red", 3))
    cv.set(6, 3, cv.c("red", 4))
    cv.set(7, 3, cv.c("red", 4))
    cv.set(8, 3, cv.c("red", 4))
    cv.set(9, 3, cv.c("red", 3))
    cv.set(6, 4, cv.c("red", 3))
    cv.set(7, 4, cv.c("red", 4))
    cv.set(9, 4, cv.c("red", 3))

    # Undulating blue-and-white summer ocean wave border along y=5..7
    wave_crests = {3, 4, 7, 8, 11, 12}
    for x in range(2, 14):
        if x in wave_crests:
            cv.set(x, 5, cv.c("blue", 5))
            cv.set(x, 6, cv.c("blue", 4))
            cv.set(x, 7, cv.c("blue", 3))
        else:
            cv.set(x, 5, cv.c("white", 6))
            cv.set(x, 6, cv.c("glass", 5))
            if x not in (2, 13):
                cv.set(x, 7, cv.c("blue", 2))

    # --- Vintage Blue Cast-Iron Hand-Crank Shaved Ice Machine (x=2..7, y=9..17) ---
    # Top pressure screw & blue crown (x=4..6, y=9..10)
    cv.set(5, 9, cv.c("steel", 6))
    cv.hline(4, 6, 10, cv.c("blue", 5))
    cv.set(6, 10, cv.c("blue", 3))
    # Left side hand-crank flywheel (x=2..3, y=10..12)
    cv.set(2, 10, cv.c("steel", 5))
    cv.set(2, 11, cv.c("red", 4))            # crank handle knob
    cv.set(3, 11, cv.c("blue", 4))
    cv.set(2, 12, cv.c("steel", 4))
    # Translucent ice block cylinder (x=4..6, y=11..12)
    cv.set(4, 11, cv.c("white", 6))
    cv.set(5, 11, cv.c("glass", 6))
    cv.set(6, 11, cv.c("glass", 5))
    cv.set(4, 12, cv.c("glass", 6))
    cv.set(5, 12, cv.c("white", 6))
    cv.set(6, 12, cv.c("blue", 4))
    # Shaver blade deck & curved blue cast-iron column/base (x=3..7, y=13..16)
    cv.hline(3, 7, 13, cv.c("blue", 4))
    cv.set(3, 13, cv.c("blue", 5))
    cv.vline(3, 14, 16, cv.c("blue", 4))
    cv.vline(7, 14, 16, cv.c("blue", 2))
    cv.hline(3, 7, 16, cv.c("blue", 3))
    # Fluffy shaved-ice cup inside arch topped with red strawberry syrup (x=4..6, y=14..15)
    cv.set(4, 14, cv.c("red", 4))
    cv.set(5, 14, cv.c("red", 5))
    cv.set(6, 14, cv.c("white", 6))
    cv.set(4, 15, cv.c("white", 6))
    cv.set(5, 15, cv.c("glass", 6))
    cv.set(6, 15, cv.c("coolwhite", 4))
    cv.hline(3, 7, 17, cv.c("wood", 2))

    # --- Red, Green, Yellow Glass Syrup Bottles on White Tray (x=8..13, y=11..17) ---
    syrups = [
        (8, "red", 4, 3),      # Strawberry red syrup
        (10, "green", 4, 3),   # Melon green syrup
        (12, "yellow", 5, 4),  # Lemon yellow syrup
    ]
    for bx, ramp, hi, lo in syrups:
        cv.set(bx, 11, cv.c("steel", 6))     # metal pour spout
        cv.set(bx, 12, cv.c("white", 6))     # clear glass bottle neck
        cv.set(bx + 1, 12, cv.c("glass", 5))
        cv.vline(bx, 13, 15, cv.c(ramp, hi))
        cv.vline(bx + 1, 13, 15, cv.c(ramp, lo))
        cv.set(bx, 14, cv.c("white", 6))     # glossy glass highlight dot

    cv.hline(8, 13, 16, cv.c("coolwhite", 5))
    cv.set(13, 16, cv.c("coolwhite", 3))
    cv.hline(8, 13, 17, cv.c("wood", 2))

    return cv.im


def build_ov_mujin(pal: LoadedPalette) -> Image.Image:
    """9. jp-yatai2-ov-mujin.png (16x32):
    Unmanned roadside produce shelf, fresh veggies/tomatoes/daikon, wooden coin box.
    """
    cv = Canvas(16, 32, pal)

    # --- Hanging Rustic Unmanned-Stand Signboard (`無人販売 100円`, x=3..12, y=1..6) ---
    cv.set(4, 1, cv.c("cedar", 4))
    cv.set(11, 1, cv.c("cedar", 4))
    cv.rect(3, 2, 12, 6, cv.c("cedar", 5))
    cv.hline(3, 12, 6, cv.c("cedar", 3))
    cv.rect(4, 3, 11, 5, cv.c("cream", 6))
    # Handwritten dark calligraphy + red 100-yen circle badge
    cv.set(5, 3, cv.c("kuro", 1))
    cv.set(5, 4, cv.c("kuro", 2))
    cv.set(7, 3, cv.c("kuro", 2))
    cv.set(7, 5, cv.c("kuro", 1))
    cv.rect(9, 3, 10, 4, cv.c("red", 4))
    cv.set(10, 5, cv.c("red", 3))

    # --- 2-Tier Wooden Roadside Produce Shelf (x=2..10, y=9..17) ---
    # Cedar shelf side uprights & back rail
    cv.hline(2, 10, 9, cv.c("cedar", 4))
    cv.vline(2, 9, 16, cv.c("cedar", 5))
    cv.vline(10, 9, 16, cv.c("cedar", 3))

    # Upper Tier (x=3..9, y=10..12): Ripe Red Tomatoes (left) + Fresh Green Cabbages (right)
    # Plump glossy red tomatoes with tiny green stems
    cv.set(3, 10, cv.c("green", 4))
    cv.set(4, 10, cv.c("red", 5))
    cv.set(5, 10, cv.c("green", 4))
    cv.set(3, 11, cv.c("red", 5))
    cv.set(4, 11, cv.c("red", 4))
    cv.set(5, 11, cv.c("red", 4))
    cv.set(3, 12, cv.c("red", 4))
    cv.set(4, 12, cv.c("red", 3))
    cv.set(5, 12, cv.c("red", 3))

    # Crisp round green cabbage / leafy greens
    cv.set(6, 10, cv.c("foliage", 6))
    cv.set(7, 10, cv.c("green", 4))
    cv.set(8, 10, cv.c("foliage", 6))
    cv.set(9, 10, cv.c("green", 3))
    cv.set(6, 11, cv.c("green", 5))
    cv.set(7, 11, cv.c("foliage", 5))
    cv.set(8, 11, cv.c("green", 5))
    cv.set(9, 11, cv.c("green", 3))
    cv.set(6, 12, cv.c("green", 4))
    cv.set(7, 12, cv.c("green", 3))
    cv.set(8, 12, cv.c("foliage", 4))
    cv.set(9, 12, cv.c("green", 2))

    # Middle cedar shelf plank (y=13)
    cv.hline(2, 10, 13, cv.c("cedar", 6))
    cv.set(10, 13, cv.c("cedar", 4))

    # Lower Tier (x=3..9, y=14..15): Crisp White Daikon Radishes with Green Leafy Tops
    cv.hline(3, 6, 14, cv.c("white", 6))     # top daikon root
    cv.set(7, 14, cv.c("green", 5))          # daikon green crown
    cv.set(8, 14, cv.c("foliage", 5))
    cv.set(9, 14, cv.c("orange", 4))         # fresh carrot bundle accent
    cv.hline(3, 6, 15, cv.c("cream", 5))     # second daikon root
    cv.set(3, 15, cv.c("white", 6))
    cv.set(7, 15, cv.c("green", 4))
    cv.set(8, 15, cv.c("green", 3))
    cv.set(9, 15, cv.c("orange", 5))

    # Shelf bottom cedar front rail (y=16) & contact shadow (y=17)
    cv.hline(2, 10, 16, cv.c("cedar", 5))
    cv.set(10, 16, cv.c("cedar", 3))
    cv.hline(2, 10, 17, cv.c("wood", 2))

    # --- Upright Wooden Honor-System Coin Box (`料金箱`, x=11..13, y=11..17) ---
    cv.hline(11, 13, 11, cv.c("cedar", 6))   # top lid of coin box
    cv.set(12, 11, cv.c("kuro", 1))          # dark coin drop slot
    cv.set(12, 10, cv.c("yellow", 5))        # gleaming 100-yen coin poised at slot
    cv.rect(11, 12, 13, 16, cv.c("cedar", 5))
    cv.vline(13, 12, 16, cv.c("cedar", 3))
    cv.set(12, 13, cv.c("white", 6))         # vertical white `料金` plaque
    cv.set(12, 14, cv.c("cream", 5))
    cv.set(12, 15, cv.c("yellow", 4))        # tiny brass padlock
    cv.hline(11, 13, 17, cv.c("wood", 2))

    return cv.im


def build_ov_ramen(pal: LoadedPalette) -> Image.Image:
    """10. jp-yatai2-ov-ramen.png (16x32):
    Steaming ramen pot, red chochin paper lantern, bowls & condiment rack.
    """
    cv = Canvas(16, 32, pal)

    # --- Glowing Red Chochin Paper Lantern (x=2..6, y=1..8) ---
    cv.hline(3, 5, 1, cv.c("kuro", 2))       # top lacquer rim
    # Lantern upper shoulder (y=2)
    cv.set(2, 2, cv.c("red", 3))
    cv.set(3, 2, cv.c("orange", 5))
    cv.set(4, 2, cv.c("red", 4))
    cv.set(5, 2, cv.c("red", 4))
    cv.set(6, 2, cv.c("red", 2))
    # Lantern glowing belly with vertical calligraphy stroke (y=3..5)
    for y in (3, 4, 5):
        cv.set(2, y, cv.c("red", 4) if y < 5 else cv.c("red", 3))
        cv.set(3, y, cv.c("yellow", 5) if y == 4 else cv.c("orange", 5))
        cv.set(4, y, cv.c("white", 6) if y != 4 else cv.c("kuro", 1))
        cv.set(5, y, cv.c("orange", 4) if y < 5 else cv.c("red", 3))
        cv.set(6, y, cv.c("red", 2))
    # Lantern lower taper (y=6), bottom lacquer cap (y=7) & gold tassel (y=8)
    cv.hline(2, 6, 6, cv.c("red", 3))
    cv.set(3, 6, cv.c("orange", 4))
    cv.set(6, 6, cv.c("red", 1))
    cv.hline(3, 5, 7, cv.c("kuro", 2))
    cv.set(4, 8, cv.c("yellow", 4))

    # --- Hanging Wooden Ramen Menu Plaques (x=8..13, y=1..6) ---
    cv.hline(8, 13, 1, cv.c("cedar", 5))
    for mx in (8, 11):
        cv.rect(mx, 2, mx + 1, 6, cv.c("cream", 5))
        cv.set(mx, 2, cv.c("cedar", 6))
        cv.set(mx, 3, cv.c("kuro", 1))
        cv.set(mx, 5, cv.c("red", 3))
        cv.vline(mx + 1, 2, 6, cv.c("cedar", 5))

    # --- Steaming Stainless Zundo Ramen Broth Pot (x=2..7, y=9..17) ---
    # Rising white steam wisps (y=9..10) + bamboo noodle basket handle at (7, 10)
    cv.set(3, 9, cv.c("white", 6))
    cv.set(5, 9, cv.c("coolwhite", 4))
    cv.set(4, 10, cv.c("white", 5))
    cv.set(6, 10, cv.c("coolwhite", 5))
    cv.set(7, 10, cv.c("cedar", 6))          # upright tebo noodle strainer handle
    # Pot top rim & golden simmering broth (y=11)
    cv.set(2, 11, cv.c("steel", 5))
    cv.set(3, 11, cv.c("steel", 6))
    cv.set(4, 11, cv.c("yellow", 4))         # golden tonkotsu broth
    cv.set(5, 11, cv.c("orange", 4))
    cv.set(6, 11, cv.c("steel", 4))
    cv.set(7, 11, cv.c("steel", 3))
    # Cylindrical brushed steel pot body (y=12..16)
    for y in range(12, 17):
        cv.set(2, y, cv.c("steel", 4))
        cv.set(3, y, cv.c("steel", 6))       # NW specular highlight band
        cv.set(4, y, cv.c("steel", 5))
        cv.set(5, y, cv.c("steel", 4))
        cv.set(6, y, cv.c("steel", 3))
        cv.set(7, y, cv.c("steel", 2))
    cv.set(2, 13, cv.c("steel", 6))          # left side loop handle
    cv.set(7, 13, cv.c("steel", 4))          # right side loop handle
    cv.set(4, 16, cv.c("orange", 4))         # gas burner peephole glow
    cv.hline(2, 7, 17, cv.c("wood", 2))

    # --- Served Ramen Bowl (x=8..10, y=12..17) ---
    # Top view of noodles, pink narutomaki & green negi (y=12)
    cv.set(8, 12, cv.c("yellow", 5))
    cv.set(9, 12, cv.c("pink", 5))
    cv.set(10, 12, cv.c("green", 4))
    # Classic white ceramic donburi with red rim band (y=13..16)
    cv.hline(8, 10, 13, cv.c("white", 6))
    cv.set(9, 13, cv.c("red", 4))
    cv.set(8, 14, cv.c("red", 4))
    cv.set(9, 14, cv.c("white", 5))
    cv.set(10, 14, cv.c("red", 3))
    cv.hline(8, 10, 15, cv.c("white", 4))
    cv.set(9, 16, cv.c("coolwhite", 3))
    cv.hline(8, 10, 17, cv.c("wood", 2))

    # --- Counter Condiment Rack & Chopstick Holder (x=11..13, y=11..17) ---
    # Upright wooden chopsticks at x=13, y=11..13 in dark holder (y=14..15)
    cv.vline(13, 11, 13, cv.c("cream", 6))
    cv.vline(13, 14, 15, cv.c("wood", 3))
    # Chili oil jar (x=11, y=12..15) & pepper shaker (x=12, y=12..15)
    cv.set(11, 12, cv.c("red", 4))
    cv.vline(11, 13, 15, cv.c("orange", 4))
    cv.set(12, 12, cv.c("steel", 6))
    cv.vline(12, 13, 15, cv.c("coolwhite", 5))
    # Wooden caddy tray base (y=16) + contact shadow (y=17)
    cv.hline(11, 13, 16, cv.c("cedar", 5))
    cv.set(13, 16, cv.c("cedar", 3))
    cv.hline(11, 13, 17, cv.c("wood", 2))

    return cv.im


# =============================================================================
# 4. Lower Courtyard Snap Prop: jp-yatai2-seat-bench.png (32x32)
# =============================================================================
def build_seat_bench(pal: LoadedPalette) -> Image.Image:
    """11. jp-yatai2-seat-bench.png (32x32):
    Red-cloth festival folding bench + upturned crate table + mini lantern post
    + grounded contact shadow (zero #000000).
    """
    cv = Canvas(32, 32, pal)

    # -------------------------------------------------------------------------
    # A. Grounded Contact Shadows for Post, Folding Bench & Crate Table
    # -------------------------------------------------------------------------
    # Post base shadow (x=2..8, y=22..24)
    cv.rect(2, 22, 8, 24, cv.c("pavement", 0))
    cv.hline(3, 7, 24, cv.c("asphalt", 1))
    # Red-cloth folding bench shadow (x=10..29, y=16..18)
    cv.rect(10, 16, 29, 18, cv.c("pavement", 0))
    cv.hline(11, 28, 18, cv.c("asphalt", 1))
    # Upturned crate table shadow (x=11..26, y=28..30)
    cv.rect(11, 28, 26, 30, cv.c("pavement", 0))
    cv.hline(12, 25, 30, cv.c("asphalt", 1))

    # -------------------------------------------------------------------------
    # B. Mini Timber Lantern Post with Glowing Chochin (x=2..9, y=2..23)
    # -------------------------------------------------------------------------
    # Weighted wooden cross-base on ground (x=2..7, y=20..23)
    cv.hline(3, 6, 20, cv.c("cedar", 5))
    cv.rect(2, 21, 7, 22, cv.c("cedar", 4))
    cv.hline(2, 6, 21, cv.c("cedar", 5))
    cv.hline(2, 7, 23, cv.c("wood", 2))

    # Vertical cedar post mast (x=4..5, y=2..21)
    cv.set(4, 2, cv.c("cedar", 6))
    cv.set(5, 2, cv.c("cedar", 4))
    for y in range(3, 22):
        cv.set(4, y, cv.c("cedar", 5) if y < 16 else cv.c("cedar", 4))
        cv.set(5, y, cv.c("cedar", 3) if y < 16 else cv.c("wood", 3))

    # Top horizontal cantilever arm (x=4..9, y=3..4) + diagonal brace at (6, 5)
    cv.hline(4, 9, 3, cv.c("cedar", 6))
    cv.hline(5, 9, 4, cv.c("cedar", 4))
    cv.set(6, 5, cv.c("wood", 3))

    # Hanging Mini Glowing Red/Amber Chochin Lantern (x=7..10, y=5..11)
    cv.set(8, 5, cv.c("kuro", 2))
    cv.set(9, 5, cv.c("kuro", 2))
    cv.hline(7, 10, 6, cv.c("red", 4))
    cv.set(8, 6, cv.c("orange", 5))
    for y in (7, 8, 9):
        cv.set(7, y, cv.c("red", 4))
        cv.set(8, y, cv.c("yellow", 5) if y == 8 else cv.c("orange", 5))
        cv.set(9, y, cv.c("white", 6) if y == 8 else cv.c("orange", 4))
        cv.set(10, y, cv.c("red", 2))
    cv.hline(8, 9, 10, cv.c("kuro", 2))
    cv.set(8, 11, cv.c("yellow", 4))

    # -------------------------------------------------------------------------
    # C. Red-Cloth Festival Folding Bench (x=10..29, y=6..17)
    # -------------------------------------------------------------------------
    # Exposed cedar end-rails on left (x=10..11) and right (x=28..29)
    for y in range(6, 12):
        cv.set(10, y, cv.c("cedar", 6) if y == 6 else cv.c("cedar", 5))
        cv.set(11, y, cv.c("cream", 5) if y == 6 else cv.c("cedar", 6))
        cv.set(28, y, cv.c("cedar", 5) if y == 6 else cv.c("cedar", 4))
        cv.set(29, y, cv.c("cedar", 4) if y == 6 else cv.c("cedar", 3))
    cv.hline(10, 11, 12, cv.c("cedar", 3))
    cv.hline(28, 29, 12, cv.c("wood", 3))

    # Vibrant scarlet mousen cloth seat top plane (x=12..27, y=6..11)
    cv.hline(12, 27, 6, cv.c("red", 4))
    cv.set(12, 6, cv.c("red", 5))
    for y in range(7, 11):
        for x in range(12, 28):
            if x <= 16 and y <= 8:
                col = cv.c("red", 4) if (x + y) % 3 == 0 else cv.c("red", 3)
            elif x >= 24 and y >= 9:
                col = cv.c("red", 2) if (x + y) % 3 == 0 else cv.c("red", 3)
            else:
                col = cv.c("red", 3)
            cv.set(x, y, col)

    # Pair of small woven straw seat mats / cushions on the red bench
    for cx in (14, 22):
        cv.rect(cx, 7, cx + 3, 9, cv.c("straw", 4))
        cv.hline(cx, cx + 2, 7, cv.c("straw", 5))
        cv.set(cx + 1, 8, cv.c("navy", 3))
        cv.hline(cx, cx + 3, 9, cv.c("straw", 3))

    # Crisp front cloth fold lip (y=11) & pleated hanging red front skirt (y=12..14)
    cv.hline(12, 27, 11, cv.c("red", 4))
    cv.set(27, 11, cv.c("red", 3))
    for x in range(12, 28):
        pleat = x in (15, 19, 23)
        cv.set(x, 12, cv.c("red", 1) if pleat else cv.c("red", 2))
        cv.set(x, 13, cv.c("maple", 1) if pleat else cv.c("red", 2))
        cv.set(x, 14, cv.c("maple", 1) if pleat else cv.c("red", 1))
    cv.set(13, 14, cv.c("yellow", 4))        # gold corner tassel stitch
    cv.set(26, 14, cv.c("yellow", 3))

    # Folding wooden X-legs & horizontal stretcher under bench (y=13..17)
    # Left folding leg frame (x=11..13, y=13..17)
    cv.vline(11, 13, 17, cv.c("cedar", 4))
    cv.set(12, 15, cv.c("cedar", 3))
    cv.set(13, 16, cv.c("cedar", 3))
    cv.set(11, 17, cv.c("wood", 2))
    cv.set(13, 17, cv.c("wood", 2))
    # Center support foot (x=19..20, y=15..17)
    cv.vline(19, 15, 17, cv.c("cedar", 3))
    cv.vline(20, 15, 17, cv.c("wood", 2))
    # Right folding leg frame (x=26..28, y=13..17)
    cv.vline(28, 13, 17, cv.c("cedar", 3))
    cv.set(27, 15, cv.c("cedar", 2))
    cv.set(26, 16, cv.c("cedar", 2))
    cv.set(26, 17, cv.c("wood", 2))
    cv.set(28, 17, cv.c("wood", 2))
    # Under-bench wooden stretcher bar (y=15)
    cv.hline(13, 18, 15, cv.c("wood", 3))
    cv.hline(21, 26, 15, cv.c("wood", 2))

    # -------------------------------------------------------------------------
    # D. Upturned Slatted Wooden Crate Table in Foreground (x=12..25, y=18..29)
    # -------------------------------------------------------------------------
    # 3/4 flat upturned crate bottom serving as rustic tabletop (x=12..25, y=18..23)
    cv.hline(12, 25, 18, cv.c("cream", 4))   # NW sunlit top back bevel
    cv.set(25, 18, cv.c("cedar", 5))
    for y in range(19, 23):
        for x in range(12, 26):
            if y == 21:
                col = cv.c("cedar", 4)       # horizontal crate-board seam
            elif x in (12, 13):
                col = cv.c("cedar", 6)
            elif x in (24, 25):
                col = cv.c("cedar", 4)
            else:
                col = cv.c("cedar", 5) if (x + y) % 5 != 0 else cv.c("cedar", 6)
            cv.set(x, y, col)
    # Front bevel edge of crate tabletop (y=23)
    cv.hline(12, 25, 23, cv.c("cream", 5))
    cv.set(24, 23, cv.c("cedar", 5))
    cv.set(25, 23, cv.c("cedar", 4))

    # Front vertical slatted crate side wall (x=12..25, y=24..28)
    # Corner battens at x=12..13 (lit) & x=24..25 (shaded)
    for y in range(24, 29):
        if y in (24, 26, 28):
            # Horizontal wooden crate slats
            cv.hline(12, 25, y, cv.c("cedar", 4) if y < 28 else cv.c("cedar", 3))
            cv.set(12, y, cv.c("cedar", 5))
            cv.set(25, y, cv.c("wood", 2))
        else:
            # Dark recessed gaps between crate slats
            cv.hline(12, 25, y, cv.c("wood", 2))
            cv.set(12, y, cv.c("cedar", 4))
            cv.set(13, y, cv.c("cedar", 3))
            cv.set(24, y, cv.c("cedar", 2))
            cv.set(25, y, cv.c("wood", 1))
    # Carved crate hand-grip cutout at center (x=17..20, y=25) + red stenciled brewery stamp
    cv.hline(17, 20, 25, cv.c("darkwood", 1))
    cv.set(14, 26, cv.c("red", 3))
    cv.set(15, 26, cv.c("red", 2))
    # Ground contact trim along crate bottom rim (y=29)
    cv.hline(12, 25, 29, cv.c("wood", 2))

    # Festival snacks resting on upturned crate table:
    # 1) Boat tray of takoyaki balls (x=14..18, y=19..21)
    cv.rect(14, 19, 18, 21, cv.c("cream", 6))
    cv.hline(14, 18, 21, cv.c("cream", 3))
    cv.set(15, 19, cv.c("orange", 5))
    cv.set(16, 19, cv.c("wood", 3))
    cv.set(17, 19, cv.c("green", 4))
    cv.set(15, 20, cv.c("orange", 4))
    cv.set(17, 20, cv.c("yellow", 4))
    # 2) Chilled glass Ramune / festival drink bottle (x=21..22, y=18..21)
    cv.set(21, 18, cv.c("glass", 6))
    cv.set(21, 19, cv.c("teal", 5))
    cv.set(22, 19, cv.c("glass", 4))
    cv.set(21, 20, cv.c("teal", 4))
    cv.set(22, 20, cv.c("teal", 3))
    cv.hline(21, 22, 21, cv.c("wood", 3))

    return cv.im


# =============================================================================
# 5. Mechanical Seam, Transparency & Palette Verification (ValueError on failure)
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

    exact_h_seams = [
        ("roof-m col[15]==col[0]", rm[:, 15, :], rm[:, 0, :]),
        ("roof-l col[15]==roof-m col[0]", rl[:, 15, :], rm[:, 0, :]),
        ("roof-r col[0]==roof-m col[15]", rr[:, 0, :], rm[:, 15, :]),
        ("bay-m col[15]==col[0]", bm[:, 15, :], bm[:, 0, :]),
        ("bay-l col[15]==bay-m col[0]", bl[:, 15, :], bm[:, 0, :]),
        ("bay-r col[0]==bay-m col[15]", br[:, 0, :], bm[:, 15, :]),
    ]

    for label, col_a, col_b in exact_h_seams:
        diff_rows = int((col_a != col_b).any(axis=1).sum())
        print(f"  seam {label:<32} diffRows={diff_rows}")
        if diff_rows != 0:
            raise ValueError(f"Horizontal seam mismatch in {label}: diffRows={diff_rows}")

    v_joins = [
        ("roof-l[y=15]->bay-l[y=0]", rl[15, :, 3], bl[0, :, 3]),
        ("roof-m[y=15]->bay-m[y=0]", rm[15, :, 3], bm[0, :, 3]),
        ("roof-r[y=15]->bay-r[y=0]", rr[15, :, 3], br[0, :, 3]),
    ]
    for label, top_a, bot_a in v_joins:
        v_diff = int(((top_a == 255) != (bot_a == 255)).sum())
        print(f"  vjoin {label:<31} alphaDiffCols={v_diff}")
        if v_diff != 0:
            raise ValueError(f"Vertical silhouette mismatch in {label}: alphaDiffCols={v_diff}")

    for fname, im in overlays:
        if im.size != (16, 32):
            raise ValueError(f"{fname}: expected 16x32, got {im.size}")
        arr = np.asarray(im)
        total_px = arr.shape[0] * arr.shape[1]
        trans_px = int((arr[:, :, 3] == 0).sum())
        trans_ratio = trans_px / float(total_px)
        # Ensure outer border columns x=0 and x=15 stay transparent for bay-l/bay-r compatibility
        outer_opaque = int((arr[:, 0, 3] != 0).sum() + (arr[:, 15, 3] != 0).sum())
        # Ensure y=18 counter front bevel lip stays visible
        lip_opaque = int((arr[18, :, 3] != 0).sum())
        print(
            f"  ov   {fname:<28} transparent={trans_px}/{total_px} "
            f"({trans_ratio * 100:.1f}%) outerColOpaque={outer_opaque} lipRow18Opaque={lip_opaque}"
        )
        if trans_ratio < 0.45:
            raise ValueError(f"{fname}: transparency {trans_ratio:.3f} < required 0.45")
        if outer_opaque != 0:
            raise ValueError(f"{fname}: x=0/x=15 outer margin must remain transparent")


# =============================================================================
# 6. Composite 4x Preview Builder: preview_4x.png
# =============================================================================
def build_preview_4x(
    roof_l: Image.Image,
    roof_m: Image.Image,
    roof_r: Image.Image,
    bay_l: Image.Image,
    bay_m: Image.Image,
    bay_r: Image.Image,
    overlays: list[tuple[str, Image.Image]],
    seat_bench: Image.Image,
    out_path: Path,
) -> tuple[int, int]:
    """Build 4x nearest-neighbor composite preview showing:
      - Top Left: 4x3 assembled stall (64x48) with all 4 overlays layered onto bay-l/m/m/r
      - Top Middle: 3x3 bare structural stall (48x48) proving clean roof/bay seams
      - Top Right: 32x32 `jp-yatai2-seat-bench` courtyard seating snap prop
      - Bottom Strip: Raw transparent overlays + raw structural parts + raw seat prop on checker
    """
    scene_w, scene_h = 172, 102
    canvas = Image.new("RGBA", (scene_w, scene_h), DARK_GROUND_A)
    draw = ImageDraw.Draw(canvas)

    # Dark neutral street ground texture on upper scene (y=0..58)
    for y in range(0, 59):
        for x in range(0, scene_w):
            if x % 16 == 0 or y % 16 == 0:
                canvas.putpixel((x, y), DARK_GROUND_GRID)
            elif (x + y) % 9 == 0:
                canvas.putpixel((x, y), DARK_GROUND_B)

    # 1) 4x3 Assembled Stall WITH Overlays at (6, 5) -> x=6..69, y=5..52
    ox, oy = 6, 5
    for idx, tile in enumerate([roof_l, roof_m, roof_m, roof_r]):
        canvas.alpha_composite(tile, (ox + idx * 16, oy))
    for idx, tile in enumerate([bay_l, bay_m, bay_m, bay_r]):
        canvas.alpha_composite(tile, (ox + idx * 16, oy + 16))
    for idx, (_, ov_im) in enumerate(overlays):
        canvas.alpha_composite(ov_im, (ox + idx * 16, oy + 16))

    # 2) 3x3 Bare Structural Stall at (78, 5) -> x=78..125, y=5..52
    bx, by = 78, 5
    for idx, tile in enumerate([roof_l, roof_m, roof_r]):
        canvas.alpha_composite(tile, (bx + idx * 16, by))
    for idx, tile in enumerate([bay_l, bay_m, bay_r]):
        canvas.alpha_composite(tile, (bx + idx * 16, by + 16))

    # 3) 32x32 Seat Bench Prop on dark neutral ground at (134, 21)
    canvas.alpha_composite(seat_bench, (134, 21))

    # Divider line at y=59
    draw.line([(0, 59), (scene_w - 1, 59)], fill=(68, 64, 82, 255))

    # Bottom strip (y=60..101): 2-tone dark neutral transparency checker
    for y in range(60, scene_h):
        for x in range(0, scene_w):
            canvas.putpixel((x, y), CHECKER_A if ((x // 2 + y // 2) % 2 == 0) else CHECKER_B)

    # Raw 4 overlays at x=6, 26, 46, 66 (y=65)
    for idx, (_, ov_im) in enumerate(overlays):
        canvas.alpha_composite(ov_im, (6 + idx * 20, 65))

    # Raw roof-m + bay-m separated by 2px gap at x=90 (y=63 & y=81 -> wait: keep inside 102px)
    # Place roof-l, roof-m, roof-r raw tiles at (88, 65), (106, 65), (124, 65)? Better:
    # Raw 32x32 seat-bench at (134, 65) and raw roof-m (90, 65) + bay-m (108, 65)
    canvas.alpha_composite(roof_m, (90, 65))
    canvas.alpha_composite(bay_m, (108, 65))
    canvas.alpha_composite(seat_bench, (134, 65))

    up4 = canvas.resize((scene_w * 4, scene_h * 4), resample=Image.Resampling.NEAREST)
    up4.save(out_path)
    return up4.size


def main() -> None:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    pal = load_palette(PALETTE_PATH)

    roof_l, roof_m, roof_r = build_roof_parts(pal)
    bay_l, bay_m, bay_r = build_bay_parts(pal)

    overlays: list[tuple[str, Image.Image]] = [
        ("jp-yatai2-ov-takoyaki.png", build_ov_takoyaki(pal)),
        ("jp-yatai2-ov-kakigori.png", build_ov_kakigori(pal)),
        ("jp-yatai2-ov-mujin.png", build_ov_mujin(pal)),
        ("jp-yatai2-ov-ramen.png", build_ov_ramen(pal)),
    ]
    seat_bench = build_seat_bench(pal)

    all_parts: list[tuple[str, Image.Image, tuple[int, int]]] = [
        ("jp-yatai2-roof-l.png", roof_l, (16, 16)),
        ("jp-yatai2-roof-m.png", roof_m, (16, 16)),
        ("jp-yatai2-roof-r.png", roof_r, (16, 16)),
        ("jp-yatai2-bay-l.png", bay_l, (16, 32)),
        ("jp-yatai2-bay-m.png", bay_m, (16, 32)),
        ("jp-yatai2-bay-r.png", bay_r, (16, 32)),
        ("jp-yatai2-ov-takoyaki.png", overlays[0][1], (16, 32)),
        ("jp-yatai2-ov-kakigori.png", overlays[1][1], (16, 32)),
        ("jp-yatai2-ov-mujin.png", overlays[2][1], (16, 32)),
        ("jp-yatai2-ov-ramen.png", overlays[3][1], (16, 32)),
        ("jp-yatai2-seat-bench.png", seat_bench, (32, 32)),
    ]

    print(f"Loaded palette: {pal.name} ({len(pal.allowed_rgb)} locked RGB colors)")
    for fname, im, expected_size in all_parts:
        if im.size != expected_size:
            raise ValueError(f"{fname}: size {im.size} != expected {expected_size}")
        out_p = PARTS_DIR / fname
        im.save(out_p)
        rep = verify_part_image(out_p, pal)
        sha = pixel_sha256(im)[:12]
        total_px = rep.width * rep.height
        trans_pct = 100.0 * (total_px - rep.opaque_pixels) / float(total_px)
        print(
            f"  {fname:<28} {rep.width:2d}x{rep.height:<2d} ok={str(rep.ok):<5} "
            f"opaque={rep.opaque_pixels:3d}/{total_px:<4d} trans={trans_pct:5.1f}% "
            f"cols={rep.unique_colors:2d} pv={rep.palette_violations} av={rep.alpha_violations} "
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
    pw, ph = build_preview_4x(
        roof_l,
        roof_m,
        roof_r,
        bay_l,
        bay_m,
        bay_r,
        overlays,
        seat_bench,
        preview_path,
    )
    print(f"Saved 4x preview: {preview_path} ({pw}x{ph})")
    print("ALL 11 PARTS + SEAMS + GATES: PASS")


if __name__ == "__main__":
    main()
