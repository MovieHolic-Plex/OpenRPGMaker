#!/usr/bin/env python3
"""Generate complete 11-part 2-Layer Modular Stall Kit for `pirate_isles` (`pi_stall2`, prefix `pi-stall2`).

Outputs inside:
  parts/pi-stall2-roof-l.png      (16x16)
  parts/pi-stall2-roof-m.png      (16x16)
  parts/pi-stall2-roof-r.png      (16x16)
  parts/pi-stall2-bay-l.png       (16x32)
  parts/pi-stall2-bay-m.png       (16x32)
  parts/pi-stall2-bay-r.png       (16x32)
  parts/pi-stall2-ov-rum.png      (16x32, transparent upper overlay)
  parts/pi-stall2-ov-fish.png     (16x32, transparent upper overlay)
  parts/pi-stall2-ov-spices.png   (16x32, transparent upper overlay)
  parts/pi-stall2-ov-loot.png     (16x32, transparent upper overlay)
  parts/pi-stall2-seat-barrel.png (32x32, lower courtyard snap)
  preview_4x.png                  (4x nearest-neighbor composite preview)

Strict technical rules enforced:
  - Locked palette: `pirate-isles.json` loaded via `building_gen.palette.load_palette`
  - Every PNG passes `verify_part_image(path, pal)` with pv=0, av=0, pure_black=0
  - Strict 3/4 Orthographic RPG top-down perspective, NW sunlight, 0-degree horizontal ridge
  - Exact horizontal & vertical seam continuity across roof and bay modules
  - Overlays leave >=45% transparent pixels and align cleanly with eave (y=0..8) and counter (y=11..18)
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-ebddb79b-1cf492a9db981dab")
sys.path.insert(0, str(REPO_ROOT / "harness" / "building-gen"))

from building_gen.palette import LoadedPalette, load_palette, pixel_sha256, verify_part_image  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness" / "building-gen" / "palettes" / "pirate-isles.json"
OUT_DIR = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "c2f81f53ebc571a1548f5de3c4176babc8991bdc76a0c9cb8ddf2b88dc91684f/"
    "antigravity-acp/brain/2045a1d0-069e-4da2-a5f4-5f88af2eb9f0/"
    "scratch/wave2d_draw/pi_stall2"
)
PARTS_DIR = OUT_DIR / "parts"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)
DARK_GROUND_BG: RGBA = (52, 48, 44, 255)
PANEL_GROUND_BG: RGBA = (42, 39, 36, 255)
PANEL_LINE_BG: RGBA = (68, 62, 56, 255)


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
# 1. ROOF MODULES (16x16): pi-stall2-roof-l, pi-stall2-roof-m, pi-stall2-roof-r
# =============================================================================

def _roof_mid_row_colors(pal: LoadedPalette) -> list[list[RGBA]]:
    """Build 16x16 RGBA grid for `pi-stall2-roof-m` with `col[15] == col[0]` on every row.

    Awning stripe architecture across 16 columns:
      - x in {14, 15, 0, 1} : 4px sun-bleached cream sailcloth panel (wraps seam; x=15 & x=0 are center body)
      - x in {2, 3, 4}      : 3px Caribbean lagoon-teal sailcloth stripe
      - x in {5, 6, 7, 8}   : 4px sun-bleached cream panel with stitched canvas patch (y=6..9)
      - x == 9              : 1px underlying driftwood rafter rib & tarred rope seam
      - x in {10, 11, 12}   : 3px smuggler crimson sailcloth stripe
      - x == 13             : 1px stitched canvas fold groove
    """
    R = pal.ramps
    dw = [rgba(c) for c in R["darkwood"]]
    wd = [rgba(c) for c in R["wood"]]
    cd = [rgba(c) for c in R["cedar"]]
    sl = [rgba(c) for c in R["soil"]]
    st = [rgba(c) for c in R["straw"]]
    cr = [rgba(c) for c in R["cream"]]
    yl = [rgba(c) for c in R["yellow"]]
    tl = [rgba(c) for c in R["teal"]]
    rd = [rgba(c) for c in R["red"]]
    mp = [rgba(c) for c in R["maple"]]
    ch = [rgba(c) for c in R["cha"]]
    og = [rgba(c) for c in R["orange"]]

    grid: list[list[RGBA]] = [[TRANSPARENT for _ in range(16)] for _ in range(16)]

    # y=0..1: transparent sky margin above 0-degree horizontal driftwood ridge spar
    # y=2: crisp dark top contour along horizontal ridge spar + raised rope knot caps at x=3, 9
    for x in range(16):
        grid[2][x] = sl[2] if x in (3, 9) else wd[1]

    # y=3..4: 0-degree horizontal weathered driftwood ridge spar with knotted hemp rope lashings
    for x in range(16):
        if x in (3, 9):
            grid[3][x] = yl[5]
            grid[4][x] = yl[3]
        elif x in (4, 10):
            grid[3][x] = yl[4]
            grid[4][x] = sl[3]
        elif x in (7, 13):
            grid[3][x] = cd[6]
            grid[4][x] = cd[4]
        else:
            grid[3][x] = cd[5]
            grid[4][x] = cd[3]

    # y=5..11: forward-sloping patched sailcloth awning (NW sunlit upper slope -> shaded lower eave)
    for y in range(5, 12):
        upper = y <= 8
        # 1) Wrapping cream sailcloth stripe at x = 14, 15, 0, 1 (x=15 and x=0 identical!)
        grid[y][14] = cr[6] if upper else cr[5]
        c_body = cr[5] if y <= 7 else (cr[4] if y <= 10 else st[4])
        grid[y][15] = c_body
        grid[y][0] = c_body
        grid[y][1] = cr[4] if upper else st[3]

        # 2) Lagoon-teal stripe at x = 2, 3, 4
        if y == 5:
            grid[y][2], grid[y][3], grid[y][4] = tl[4], tl[4], tl[3]
        elif y <= 8:
            grid[y][2], grid[y][3], grid[y][4] = tl[4], tl[3], tl[2]
        elif y <= 10:
            grid[y][2], grid[y][3], grid[y][4] = tl[3], tl[2], tl[1]
        else:
            grid[y][2], grid[y][3], grid[y][4] = tl[2], tl[2], tl[1]

        # 3) Second cream panel at x = 5, 6, 7, 8 with stitched hemp canvas repair patch at y=6..9
        if y == 5:
            grid[y][5], grid[y][6], grid[y][7], grid[y][8] = cr[6], cr[5], cr[5], cr[4]
        elif y == 6:
            # Top edge of stitched canvas patch (corner cross-stitches at x=5, 8)
            grid[y][5], grid[y][6], grid[y][7], grid[y][8] = ch[3], yl[5], yl[5], ch[3]
        elif y in (7, 8):
            # Sun-bleached tan canvas patch body
            grid[y][5] = yl[5] if y == 7 else st[4]
            grid[y][6] = yl[4]
            grid[y][7] = st[4] if y == 7 else yl[3]
            grid[y][8] = st[3]
        elif y == 9:
            # Bottom stitched edge of canvas patch
            grid[y][5], grid[y][6], grid[y][7], grid[y][8] = ch[3], st[3], st[3], ch[3]
        elif y == 10:
            grid[y][5], grid[y][6], grid[y][7], grid[y][8] = cr[5], cr[4], cr[4], st[3]
        else:
            grid[y][5], grid[y][6], grid[y][7], grid[y][8] = st[4], st[4], st[3], st[2]

        # 4) Underlying driftwood rafter seam & rope grommet line at x = 9
        if y in (5, 11):
            grid[y][9] = yl[4]  # rope tie grommet at top & eave
        else:
            grid[y][9] = st[2] if upper else sl[2]

        # 5) Smuggler crimson sailcloth stripe at x = 10, 11, 12
        if y == 5:
            grid[y][10], grid[y][11], grid[y][12] = rd[4], rd[4], rd[3]
        elif y <= 8:
            grid[y][10], grid[y][11], grid[y][12] = rd[4], rd[3], mp[3]
        elif y <= 10:
            grid[y][10], grid[y][11], grid[y][12] = rd[3], rd[2], mp[2]
        else:
            grid[y][10], grid[y][11], grid[y][12] = rd[2], mp[2], mp[1]

        # 6) Canvas seam fold groove at x = 13
        grid[y][13] = st[3] if upper else st[2]

    # y=12: horizontal driftwood front boom pole with knotted rope tie-downs & brass grommets
    for x in range(16):
        if x in (2, 9, 13):
            grid[12][x] = yl[5]  # bright knotted rope tie-down
        elif x in (3, 10):
            grid[12][x] = yl[3]  # rope wrap shadow side
        elif x == 6:
            grid[12][x] = og[4]  # brass sail grommet ring
        else:
            grid[12][x] = cd[4]  # x=15 and x=0 are both cd[4]

    # y=13..15: scalloped sailcloth valance skirt with rope tie tails & dark slits at x=4, 9
    # Flap 1 (wraps seam): x = 14, 15, 0, 1 (cream) + 2, 3 (teal)
    grid[13][14], grid[13][15], grid[13][0], grid[13][1] = cr[4], cr[4], cr[4], cr[3]
    grid[14][14], grid[14][15], grid[14][0], grid[14][1] = cr[3], yl[4], yl[4], cr[2]
    grid[15][14], grid[15][15], grid[15][0], grid[15][1] = wd[2], sl[2], sl[2], wd[1]

    grid[13][2], grid[13][3] = tl[3], tl[2]
    grid[14][2], grid[14][3] = tl[2], tl[1]
    grid[15][2], grid[15][3] = tl[1], dw[1]

    # Slit at x=4
    grid[13][4], grid[14][4], grid[15][4] = wd[1], dw[2], dw[1]

    # Flap 2: x = 5, 6, 7, 8 (cream canvas with crimson hem stitch)
    grid[13][5], grid[13][6], grid[13][7], grid[13][8] = cr[4], cr[4], cr[3], st[3]
    grid[14][5], grid[14][6], grid[14][7], grid[14][8] = rd[3], cr[3], cr[3], rd[2]
    grid[15][5], grid[15][6], grid[15][7], grid[15][8] = wd[1], sl[2], sl[2], dw[1]

    # Slit + hanging knotted rope tail at x=9
    grid[13][9], grid[14][9], grid[15][9] = yl[4], yl[3], dw[1]

    # Flap 3: x = 10, 11, 12, 13 (crimson sail valance with gold thread dot)
    grid[13][10], grid[13][11], grid[13][12], grid[13][13] = rd[3], rd[3], mp[3], st[2]
    grid[14][10], grid[14][11], grid[14][12], grid[14][13] = rd[2], og[4], mp[2], wd[2]
    grid[15][10], grid[15][11], grid[15][12], grid[15][13] = mp[1], mp[2], mp[1], dw[1]

    for y in range(16):
        if grid[y][15] != grid[y][0]:
            raise ValueError(f"roof-m horizontal seam mismatch at row {y}: {grid[y][15]} != {grid[y][0]}")

    return grid


def build_roof_parts(pal: LoadedPalette) -> tuple[Image.Image, Image.Image, Image.Image]:
    R = pal.ramps
    dw = [rgba(c) for c in R["darkwood"]]
    wd = [rgba(c) for c in R["wood"]]
    cd = [rgba(c) for c in R["cedar"]]
    sl = [rgba(c) for c in R["soil"]]
    cr = [rgba(c) for c in R["cream"]]
    yl = [rgba(c) for c in R["yellow"]]

    mid_grid = _roof_mid_row_colors(pal)

    # 1) pi-stall2-roof-m.png (16x16)
    im_m = Image.new("RGBA", (16, 16), TRANSPARENT)
    px_m = im_m.load()
    for y in range(16):
        for x in range(16):
            px_m[x, y] = mid_grid[y][x]

    # 2) pi-stall2-roof-l.png (16x16)
    # x=0 transparent; x=1..3 NW-lit driftwood end-rafter & rope lashings; x=4..15 matches roof-m
    im_l = Image.new("RGBA", (16, 16), TRANSPARENT)
    px_l = im_l.load()
    for y in range(2, 16):
        for x in range(4, 16):
            px_l[x, y] = mid_grid[y][x]

    # Ridge spar protruding end-cap & knotted rope lashing (y=2..4, x=1..3)
    px_l[1, 2], px_l[2, 2], px_l[3, 2] = wd[1], wd[1], sl[2]
    px_l[1, 3], px_l[2, 3], px_l[3, 3] = wd[1], cd[6], yl[5]
    px_l[1, 4], px_l[2, 4], px_l[3, 4] = wd[1], cd[4], yl[3]

    # Left driftwood verge rafter & rope grommet ties (y=5..11, x=1..3)
    for y in range(5, 12):
        px_l[1, y] = wd[1]
        if y in (6, 9):
            px_l[2, y] = yl[5]  # rope tie-down wrapped around left rafter
            px_l[3, y] = yl[3]
        else:
            px_l[2, y] = cd[5] if y <= 8 else cd[4]
            px_l[3, y] = cr[6] if y <= 8 else cr[4]

    # Front left boom end & heavy knotted rope tie-down (y=12, x=1..3)
    px_l[1, 12], px_l[2, 12], px_l[3, 12] = wd[1], yl[5], yl[4]

    # Left corner timber bracket & knotted rope tail above bay-l[x=1..3] (y=13..15)
    px_l[1, 13], px_l[2, 13], px_l[3, 13] = wd[1], yl[4], cd[4]
    px_l[1, 14], px_l[2, 14], px_l[3, 14] = wd[1], cd[4], cd[3]
    px_l[1, 15], px_l[2, 15], px_l[3, 15] = dw[1], cd[3], wd[2]

    # 3) pi-stall2-roof-r.png (16x16)
    # x=0..11 matches roof-m (x=0..8 untouched so col[0] == roof-m col[15]); x=12..14 SE-shaded rafter; x=15 transparent
    im_r = Image.new("RGBA", (16, 16), TRANSPARENT)
    px_r = im_r.load()
    for y in range(2, 16):
        for x in range(0, 12):
            px_r[x, y] = mid_grid[y][x]

    # Right ridge spar end-cap & rope lashing (y=2..4, x=12..14)
    px_r[12, 2], px_r[13, 2], px_r[14, 2] = sl[2], wd[1], dw[1]
    px_r[12, 3], px_r[13, 3], px_r[14, 3] = yl[4], cd[4], dw[1]
    px_r[12, 4], px_r[13, 4], px_r[14, 4] = yl[2], cd[2], dw[1]

    # Right SE-shaded driftwood verge rafter & rope ties (y=5..11, x=12..14)
    for y in range(5, 12):
        if y in (6, 9):
            px_r[12, y] = yl[3]
            px_r[13, y] = yl[2]
        else:
            px_r[12, y] = cd[3] if y <= 8 else cd[2]
            px_r[13, y] = wd[3] if y <= 8 else wd[2]
        px_r[14, y] = dw[1]

    # Right front boom end & knotted rope tie-down (y=12, x=12..14)
    px_r[12, 12], px_r[13, 12], px_r[14, 12] = yl[4], yl[2], dw[1]

    # Right shaded timber corner bracket above bay-r[x=12..14] (y=13..15)
    px_r[12, 13], px_r[13, 13], px_r[14, 13] = cd[3], yl[3], dw[1]
    px_r[12, 14], px_r[13, 14], px_r[14, 14] = cd[2], wd[2], dw[1]
    px_r[12, 15], px_r[13, 15], px_r[14, 15] = wd[2], wd[1], dw[1]

    return im_l, im_m, im_r


# =============================================================================
# 2. BAY MODULES (16x32): pi-stall2-bay-l, pi-stall2-bay-m, pi-stall2-bay-r
# =============================================================================

def _bay_mid_row_colors(pal: LoadedPalette) -> list[list[RGBA]]:
    """Build 16x32 RGBA grid for `pi-stall2-bay-m` with `col[15] == col[0]` on every row."""
    R = pal.ramps
    dw = [rgba(c) for c in R["darkwood"]]
    wd = [rgba(c) for c in R["wood"]]
    cd = [rgba(c) for c in R["cedar"]]
    fw = [rgba(c) for c in R["floorwood"]]
    sl = [rgba(c) for c in R["soil"]]
    ch = [rgba(c) for c in R["cha"]]
    yl = [rgba(c) for c in R["yellow"]]
    st_m = [rgba(c) for c in R["steel"]]
    ms = [rgba(c) for c in R["moss"]]

    grid: list[list[RGBA]] = [[TRANSPARENT for _ in range(16)] for _ in range(32)]

    # y=0..1: deep eave valance under-shadow
    for x in range(16):
        grid[0][x] = dw[1]
        grid[1][x] = dw[1] if x in (3, 11) else dw[2]

    # y=2..12: recessed dark tarred ship-hull plank backdrop (low contrast so bright overlays POP)
    v_ribs = {3, 11}
    h_seams = {5, 9}
    for y in range(2, 13):
        for x in range(16):
            if x in v_ribs and y in (4, 8):
                grid[y][x] = st_m[2]  # subtle iron rib rivet
            elif x in v_ribs:
                grid[y][x] = dw[3] if y not in h_seams else dw[2]
            elif y in h_seams:
                grid[y][x] = dw[1]
            elif y in (6, 10):
                grid[y][x] = wd[2] if x not in (7, 13) else dw[2]
            else:
                grid[y][x] = wd[1] if x in (5, 12) else dw[2]

    # y=13..18: heavy reclaimed ship-timber counter (aligns cleanly with counter y=11..18)
    for x in range(16):
        # y=13: counter rear coaming rail with brass nail studs at x=4, 12
        grid[13][x] = sl[3] if x in (4, 12) else sl[1]
        # y=14..15: back deck plank on counter surface
        if x == 6:
            grid[14][x] = sl[2]
            grid[15][x] = sl[2]
        elif x in (2, 3, 10, 11):
            grid[14][x] = cd[5]
            grid[15][x] = fw[4]
        elif x in (5, 7):
            grid[14][x] = fw[4]
            grid[15][x] = yl[3]  # subtle treenail / brass deck plug
        else:
            grid[14][x] = fw[4]
            grid[15][x] = fw[3]

        # y=16..17: front deck plank on counter surface
        if x == 12:
            grid[16][x] = sl[2]
            grid[17][x] = sl[2]
        elif x in (5, 6):
            grid[16][x] = sl[4]
            grid[17][x] = sl[4]
        else:
            grid[16][x] = fw[4]
            grid[17][x] = ch[5]

        # y=18: bright sunlit beveled front ship-timber bullnose lip with iron bolt heads at x=3, 11
        grid[18][x] = st_m[3] if x in (3, 11) else fw[5]

    # y=19..28: vertical planked ship-timber counter skirt (4px periodic module [A, B, G, A])
    # Grooves at {2, 6, 10, 14}; shaded plank edge at {1, 5, 9, 13}; col[15] == col[0] == A!
    grooves = {2, 6, 10, 14}
    rhs_plank = {1, 5, 9, 13}

    # y=19: cast shadow beneath overhanging y=18 counter bullnose
    for x in range(16):
        grid[19][x] = dw[1] if x in grooves else wd[2]

    # y=20..22: upper vertical ship-hull planks
    for y in range(20, 23):
        for x in range(16):
            if x in grooves:
                grid[y][x] = wd[2]
            elif x in rhs_plank:
                grid[y][x] = sl[2] if y == 22 else fw[2]
            elif x in (4, 8) and y == 21:
                grid[y][x] = ch[4]
            else:
                grid[y][x] = sl[3]

    # y=23..24: horizontal riveted wrought-iron & driftwood strake band across front
    for x in range(16):
        if x in (4, 12):
            grid[23][x] = st_m[4]  # wrought-iron rivet plate highlight
            grid[24][x] = st_m[2]
        elif x == 8:
            grid[23][x] = yl[4]    # knotted rope tie accent
            grid[24][x] = yl[2]
        else:
            grid[23][x] = cd[4]
            grid[24][x] = wd[3]

    # y=25: shadow directly below horizontal strake band
    for x in range(16):
        grid[25][x] = dw[2] if x in grooves else sl[2]

    # y=26..28: lower salt-weathered vertical timber planks (subtle sea-moss patina near dock floor)
    for y in range(26, 29):
        for x in range(16):
            if x in grooves:
                grid[y][x] = dw[2]
            elif x in rhs_plank:
                grid[y][x] = wd[3] if y < 28 else ms[1]
            elif x in (4, 11) and y == 28:
                grid[y][x] = ms[2]  # subtle harbor sea-damp patina
            else:
                grid[y][x] = sl[3] if y == 26 else wd[4]

    # y=29..31: heavy driftwood base sill & grounded contact shadow
    for x in range(16):
        grid[29][x] = wd[3] if x in (6, 14) else cd[3]
        grid[30][x] = dw[2] if x in (4, 12) else wd[2]
        grid[31][x] = dw[1]

    for y in range(32):
        if grid[y][15] != grid[y][0]:
            raise ValueError(f"bay-m horizontal seam mismatch at row {y}: {grid[y][15]} != {grid[y][0]}")

    return grid


def build_bay_parts(pal: LoadedPalette) -> tuple[Image.Image, Image.Image, Image.Image]:
    R = pal.ramps
    dw = [rgba(c) for c in R["darkwood"]]
    wd = [rgba(c) for c in R["wood"]]
    cd = [rgba(c) for c in R["cedar"]]
    fw = [rgba(c) for c in R["floorwood"]]
    sl = [rgba(c) for c in R["soil"]]
    ch = [rgba(c) for c in R["cha"]]
    yl = [rgba(c) for c in R["yellow"]]
    st_m = [rgba(c) for c in R["steel"]]

    mid_grid = _bay_mid_row_colors(pal)

    # 1) pi-stall2-bay-m.png (16x32)
    im_m = Image.new("RGBA", (16, 32), TRANSPARENT)
    px_m = im_m.load()
    for y in range(32):
        for x in range(16):
            px_m[x, y] = mid_grid[y][x]

    # 2) pi-stall2-bay-l.png (16x32)
    # x=0 transparent; x=1..3 NW-lit driftwood corner post with rope lashings; x=4..15 matches bay-m
    im_l = Image.new("RGBA", (16, 32), TRANSPARENT)
    px_l = im_l.load()
    for y in range(32):
        for x in range(4, 16):
            px_l[x, y] = mid_grid[y][x]

    for y in range(32):
        if y in (0, 1):
            px_l[1, y] = dw[1]
            px_l[2, y] = wd[3] if y == 0 else cd[3]
            px_l[3, y] = wd[2]
        elif 2 <= y <= 12:
            px_l[1, y] = wd[1]
            if y in (3, 4, 9, 10):
                # Knotted hemp rope wraps around driftwood corner post
                px_l[2, y] = yl[4] if y in (3, 9) else yl[3]
                px_l[3, y] = yl[3] if y in (3, 9) else sl[3]
            else:
                px_l[2, y] = cd[5] if y % 3 != 0 else cd[4]
                px_l[3, y] = cd[3]
            if y not in (5, 9):
                px_l[4, y] = dw[1]  # 1px post shadow onto recessed backdrop
        elif 13 <= y <= 18:
            px_l[1, y] = wd[1]
            if y == 13:
                px_l[2, y], px_l[3, y] = sl[2], sl[3]
            elif y in (14, 15):
                px_l[2, y], px_l[3, y] = cd[5], fw[4]
            elif y in (16, 17):
                px_l[2, y], px_l[3, y] = fw[4], ch[5]
            else:  # y == 18 front bullnose corner with iron corner bracket
                px_l[2, y], px_l[3, y] = st_m[4], fw[5]
        elif y == 19:
            px_l[1, y], px_l[2, y], px_l[3, y] = dw[1], wd[3], wd[2]
        elif 20 <= y <= 28:
            px_l[1, y] = wd[1]
            if y in (23, 24):
                px_l[2, y] = st_m[4] if y == 23 else st_m[2]
                px_l[3, y] = cd[4] if y == 23 else wd[3]
            else:
                px_l[2, y] = cd[4] if y < 25 else cd[3]
                px_l[3, y] = wd[3] if y < 25 else wd[2]
        elif y in (29, 30):
            px_l[1, y] = wd[1]
            px_l[2, y] = cd[4] if y == 29 else wd[3]
            px_l[3, y] = cd[3] if y == 29 else wd[2]
        else:  # y == 31
            px_l[1, y], px_l[2, y], px_l[3, y] = dw[1], dw[1], dw[1]

    # 3) pi-stall2-bay-r.png (16x32)
    # x=0..11 matches bay-m (col[0] == bay-m col[15]); x=12..14 SE-shaded driftwood post; x=15 transparent
    im_r = Image.new("RGBA", (16, 32), TRANSPARENT)
    px_r = im_r.load()
    for y in range(32):
        for x in range(0, 12):
            px_r[x, y] = mid_grid[y][x]

    for y in range(20, 29):
        if y not in (23, 24):
            px_r[11, y] = wd[3] if y < 25 else wd[2]

    for y in range(32):
        if y in (0, 1):
            px_r[12, y], px_r[13, y], px_r[14, y] = wd[2], dw[2], dw[1]
        elif 2 <= y <= 12:
            if y in (3, 4, 9, 10):
                px_r[12, y] = yl[3] if y in (3, 9) else yl[2]
                px_r[13, y] = sl[3] if y in (3, 9) else sl[2]
            else:
                px_r[12, y] = cd[3] if y % 3 != 0 else wd[4]
                px_r[13, y] = wd[3]
            px_r[14, y] = dw[1]
        elif 13 <= y <= 18:
            if y == 13:
                px_r[12, y], px_r[13, y] = sl[2], wd[2]
            elif y in (14, 15):
                px_r[12, y], px_r[13, y] = fw[3], cd[3]
            elif y in (16, 17):
                px_r[12, y], px_r[13, y] = ch[4], wd[3]
            else:  # y == 18 front bullnose corner + iron strap
                px_r[12, y], px_r[13, y] = fw[4], st_m[3]
            px_r[14, y] = dw[1]
        elif y == 19:
            px_r[12, y], px_r[13, y], px_r[14, y] = wd[2], dw[2], dw[1]
        elif 20 <= y <= 28:
            if y in (23, 24):
                px_r[12, y] = cd[3] if y == 23 else wd[2]
                px_r[13, y] = st_m[3] if y == 23 else st_m[1]
            else:
                px_r[12, y] = cd[3] if y < 25 else wd[3]
                px_r[13, y] = wd[2]
            px_r[14, y] = dw[1]
        elif y in (29, 30):
            px_r[12, y] = cd[3] if y == 29 else wd[2]
            px_r[13, y] = wd[2] if y == 29 else dw[2]
            px_r[14, y] = dw[1]
        else:  # y == 31
            px_r[12, y], px_r[13, y], px_r[14, y] = dw[1], dw[1], dw[1]

    return im_l, im_m, im_r


# =============================================================================
# 3. OVERLAYS (16x32): ov-rum, ov-fish, ov-spices, ov-loot
# =============================================================================

def build_ov_rum(pal: LoadedPalette) -> Image.Image:
    """7. pi-stall2-ov-rum.png (16x32, transparent upper overlay):
    Rope-hung wooden tavern tag under eave (y=1..7) + oak rum keg on cradle,
    dark emerald/sea-teal glass bottles, and frothy brass mug on counter (y=11..17).
    """
    cv = Canvas(16, 32, pal)

    # --- Eave (y=1..7, x=4..11): Rope-hung carved wooden tavern tag ---
    cv.set(5, 1, cv.c("yellow", 3))
    cv.set(10, 1, cv.c("yellow", 3))
    cv.set(5, 2, cv.c("yellow", 4))
    cv.set(10, 2, cv.c("yellow", 4))

    # Notched weathered oak signboard (x=4..11, y=3..7) with golden rum goblet emblem
    cv.hline(5, 10, 3, cv.c("cha", 6))
    cv.set(4, 4, cv.c("cha", 5))
    cv.set(5, 4, cv.c("cha", 4))
    cv.set(6, 4, cv.c("orange", 5))  # golden goblet rim
    cv.set(7, 4, cv.c("yellow", 5))
    cv.set(8, 4, cv.c("orange", 4))
    cv.set(9, 4, cv.c("cha", 4))
    cv.set(10, 4, cv.c("cha", 3))
    cv.set(11, 4, cv.c("soil", 2))

    cv.set(4, 5, cv.c("cha", 5))
    cv.set(5, 5, cv.c("soil", 3))
    cv.set(6, 5, cv.c("cha", 3))
    cv.set(7, 5, cv.c("orange", 5))  # goblet stem
    cv.set(8, 5, cv.c("cream", 5))   # painted mark
    cv.set(9, 5, cv.c("cha", 3))
    cv.set(10, 5, cv.c("soil", 2))
    cv.set(11, 5, cv.c("wood", 2))

    cv.set(4, 6, cv.c("cha", 4))
    cv.set(5, 6, cv.c("cha", 3))
    cv.set(6, 6, cv.c("orange", 4))  # goblet foot
    cv.set(7, 6, cv.c("orange", 5))
    cv.set(8, 6, cv.c("cha", 3))
    cv.set(9, 6, cv.c("cream", 4))
    cv.set(10, 6, cv.c("cha", 2))
    cv.set(11, 6, cv.c("wood", 2))

    cv.hline(5, 10, 7, cv.c("wood", 2))

    # --- Counter Left (x=3..7, y=11..17): Horizontal Oak Rum Keg with Iron Hoops & Brass Tap ---
    # Top curve of rum cask + red wax bung stopper at (5, 11)
    cv.set(4, 11, cv.c("steel", 4))
    cv.set(5, 11, cv.c("red", 4))    # red wax bung seal
    cv.set(6, 11, cv.c("steel", 3))

    # Coopered oak belly & circular front barrel head (x=3..7, y=12..15)
    cv.set(3, 12, cv.c("cha", 6))
    cv.set(4, 12, cv.c("steel", 4))  # left iron hoop
    cv.set(5, 12, cv.c("cha", 5))
    cv.set(6, 12, cv.c("steel", 3))  # right iron hoop
    cv.set(7, 12, cv.c("cha", 4))

    cv.set(3, 13, cv.c("cha", 5))
    cv.set(4, 13, cv.c("steel", 3))
    cv.set(5, 13, cv.c("floorwood", 4))
    cv.set(6, 13, cv.c("steel", 2))
    cv.set(7, 13, cv.c("cha", 3))

    cv.set(3, 14, cv.c("cha", 4))
    cv.set(4, 14, cv.c("steel", 2))
    cv.set(5, 14, cv.c("orange", 5))  # gleaming brass spigot tap
    cv.set(6, 14, cv.c("kuro", 2))
    cv.set(7, 14, cv.c("cha", 2))

    cv.set(3, 15, cv.c("soil", 3))
    cv.set(4, 15, cv.c("kuro", 2))
    cv.set(5, 15, cv.c("orange", 4))  # spigot drip nozzle
    cv.set(6, 15, cv.c("kuro", 2))
    cv.set(7, 15, cv.c("wood", 2))

    # Wooden cradle chocks (y=16) & contact shadow (y=17)
    cv.set(3, 16, cv.c("wood", 4))
    cv.set(4, 16, cv.c("wood", 3))
    cv.set(5, 16, cv.c("darkwood", 2))
    cv.set(6, 16, cv.c("wood", 3))
    cv.set(7, 16, cv.c("wood", 2))
    cv.hline(3, 7, 17, cv.c("darkwood", 1))

    # --- Counter Center (x=8..11, y=11..17): Two Dark Sea-Glass Rum Bottles ---
    # Bottle 1 (tall dark emerald rum bottle at x=8..9, y=11..16)
    cv.set(8, 11, cv.c("yellow", 4))     # cork stopper
    cv.set(8, 12, cv.c("red", 4))        # wax neck seal
    cv.set(9, 12, cv.c("green", 2))
    cv.set(8, 13, cv.c("coolwhite", 5))  # sharp glass shoulder highlight
    cv.set(9, 13, cv.c("green", 2))
    cv.set(8, 14, cv.c("cream", 5))      # parchment rum label
    cv.set(9, 14, cv.c("cream", 3))
    cv.set(8, 15, cv.c("green", 3))
    cv.set(9, 15, cv.c("green", 1))
    cv.set(8, 16, cv.c("green", 2))
    cv.set(9, 16, cv.c("green", 1))

    # Bottle 2 (squat dark sea-teal bottle at x=10..11, y=12..16)
    cv.set(10, 12, cv.c("yellow", 4))    # cork
    cv.set(10, 13, cv.c("glass", 5))     # neck glint
    cv.set(11, 13, cv.c("teal", 2))
    cv.set(10, 14, cv.c("teal", 3))
    cv.set(11, 14, cv.c("teal", 1))
    cv.set(10, 15, cv.c("glass", 4))
    cv.set(11, 15, cv.c("teal", 1))
    cv.set(10, 16, cv.c("teal", 2))
    cv.set(11, 16, cv.c("teal", 1))
    cv.hline(8, 11, 17, cv.c("darkwood", 1))

    # --- Counter Right (x=12..13, y=13..17): Frothy Brass Tavern Mug ---
    cv.set(12, 13, cv.c("cream", 6))     # frothy spiced-rum foam head
    cv.set(13, 13, cv.c("yellow", 5))
    cv.set(12, 14, cv.c("orange", 5))    # bright NW brass tankard glint
    cv.set(13, 14, cv.c("orange", 4))
    cv.set(12, 15, cv.c("orange", 5))
    cv.set(13, 15, cv.c("cha", 4))
    cv.set(12, 16, cv.c("orange", 4))
    cv.set(13, 16, cv.c("wood", 3))
    cv.hline(12, 13, 17, cv.c("darkwood", 1))

    return cv.im


def build_ov_fish(pal: LoadedPalette) -> Image.Image:
    """8. pi-stall2-ov-fish.png (16x32, transparent upper overlay):
    Hanging knotted fishing net accent with cork floats & glass buoy under eave (y=1..7)
    + crushed-ice wooden tray with silver fish & bright red lobster on counter (y=11..17).
    """
    cv = Canvas(16, 32, pal)

    # --- Eave (y=1..7, x=2..13): Draped Fishing Net with Cork Floats & Glass Buoy ---
    # Top headline rope with cork floats
    top_net = [
        (2, 1, ("yellow", 4)),
        (3, 1, ("orange", 4)),  # cork float
        (4, 2, ("straw", 4)),
        (5, 2, ("straw", 3)),
        (6, 2, ("orange", 4)),  # cork float
        (7, 2, ("straw", 4)),
        (8, 2, ("straw", 3)),
        (9, 2, ("orange", 4)),  # cork float
        (10, 2, ("straw", 4)),
        (11, 1, ("straw", 4)),
        (12, 1, ("yellow", 4)),
    ]
    for x, y, (r, i) in top_net:
        cv.set(x, y, cv.c(r, i))

    # Open diamond mesh lattice (checkerboard weave so dark backdrop shows through holes!)
    for y in range(3, 7):
        x_start = 3 if y <= 4 else (4 if y == 5 else 5)
        x_end = 10 if y <= 4 else (9 if y == 5 else 8)
        for x in range(x_start, x_end + 1):
            if (x + y) % 2 == 0:
                col = cv.c("straw", 4) if x <= 6 else cv.c("straw", 3)
                cv.set(x, y, col)
    # Bottom sagging net knot tip at y=7
    cv.set(6, 7, cv.c("straw", 3))

    # Round sea-glass fishing float buoy hanging on right of net (x=11..12, y=3..4)
    cv.set(11, 3, cv.c("glass", 6))
    cv.set(12, 3, cv.c("teal", 3))
    cv.set(11, 4, cv.c("teal", 4))
    cv.set(12, 4, cv.c("teal", 2))

    # --- Counter (x=2..14, y=11..17): Crushed-Ice Wooden Tray with Silver Fish & Red Lobster ---
    # Back wooden tray rim (y=12, x=3..13)
    cv.hline(3, 13, 12, cv.c("cedar", 4))
    cv.set(2, 13, cv.c("cedar", 5))
    cv.set(2, 14, cv.c("cedar", 5))
    cv.set(2, 15, cv.c("cedar", 4))
    cv.set(14, 13, cv.c("cedar", 3))
    cv.set(14, 14, cv.c("cedar", 3))
    cv.set(14, 15, cv.c("wood", 3))

    # Crushed-ice bed filling tray interior (x=3..13, y=13..15)
    for y in range(13, 16):
        for x in range(3, 14):
            if (x + y) % 3 == 0:
                cv.set(x, y, cv.c("white", 6))
            elif (x * 2 + y) % 3 == 1:
                cv.set(x, y, cv.c("glass", 6))
            else:
                cv.set(x, y, cv.c("coolwhite", 4))

    # Silver Harbor Fish on left-center ice bed (x=3..8, y=12..15)
    cv.set(4, 12, cv.c("tile", 5))       # upper metallic blue-silver dorsal
    cv.set(5, 12, cv.c("steel", 6))
    cv.set(6, 12, cv.c("tile", 4))
    cv.set(8, 12, cv.c("steel", 5))      # upper tail fin fork

    cv.set(3, 13, cv.c("steel", 5))      # fish snout
    cv.set(4, 13, cv.c("kuro", 1))       # crisp dark fish eye
    cv.set(5, 13, cv.c("white", 6))      # gleaming silver flank
    cv.set(6, 13, cv.c("coolwhite", 5))
    cv.set(7, 13, cv.c("steel", 4))      # tail stalk
    cv.set(8, 13, cv.c("coolwhite", 4))

    cv.set(4, 14, cv.c("white", 6))      # silver belly
    cv.set(5, 14, cv.c("coolwhite", 5))
    cv.set(6, 14, cv.c("steel", 5))
    cv.set(8, 14, cv.c("tile", 4))       # lower tail fin fork

    # Bright Red Caribbean Spiny Lobster on right side of ice tray (x=9..13, y=11..15)
    cv.set(9, 11, cv.c("red", 4))        # raised left lobster claw
    cv.set(11, 11, cv.c("red", 4))       # raised right lobster claw
    cv.set(8, 11, cv.c("orange", 4))     # golden feeler antenna

    cv.set(9, 12, cv.c("red", 5))        # sunlit claw highlight
    cv.set(10, 12, cv.c("kuro", 1))      # lobster bead eye
    cv.set(11, 12, cv.c("red", 4))       # head carapace

    cv.set(10, 13, cv.c("red", 5))       # gleaming crimson shell back
    cv.set(11, 13, cv.c("red", 4))
    cv.set(12, 13, cv.c("maple", 4))

    cv.set(11, 14, cv.c("red", 4))       # segmented lobster tail
    cv.set(12, 14, cv.c("red", 3))
    cv.set(13, 14, cv.c("maple", 4))     # tail fan upper
    cv.set(12, 15, cv.c("red", 3))
    cv.set(13, 15, cv.c("maple", 3))     # tail fan lower

    # Front driftwood tray wall (y=16, x=2..14) & contact shadow (y=17)
    cv.hline(2, 14, 16, cv.c("cedar", 4))
    cv.set(2, 16, cv.c("cedar", 5))
    cv.set(8, 16, cv.c("soil", 3))
    cv.set(13, 16, cv.c("cedar", 3))
    cv.set(14, 16, cv.c("wood", 3))
    cv.hline(2, 14, 17, cv.c("darkwood", 1))

    return cv.im


def build_ov_spices(pal: LoadedPalette) -> Image.Image:
    """9. pi-stall2-ov-spices.png (16x32, transparent upper overlay):
    Hanging dried crimson chili & golden herb bundles under eave (y=1..7) +
    open burlap sacks of gold/crimson spices, rolled silk bolts, and tropical
    fruit basket on counter (y=11..17).
    """
    cv = Canvas(16, 32, pal)

    # --- Eave (y=1..7, x=3..12): Twine-hung spice chili ristra & dried herb bundle ---
    cv.hline(4, 11, 1, cv.c("yellow", 3))
    # Left hanging crimson chili cluster (x=4..5, y=2..7)
    cv.set(4, 2, cv.c("green", 4))
    cv.set(5, 2, cv.c("green", 3))
    cv.set(4, 3, cv.c("red", 4))
    cv.set(5, 3, cv.c("red", 3))
    cv.set(3, 4, cv.c("red", 4))
    cv.set(4, 4, cv.c("red", 5))
    cv.set(5, 4, cv.c("maple", 4))
    cv.set(4, 5, cv.c("red", 4))
    cv.set(5, 5, cv.c("red", 3))
    cv.set(4, 6, cv.c("maple", 4))
    cv.set(5, 6, cv.c("maple", 3))
    cv.set(4, 7, cv.c("red", 3))

    # Right hanging golden saffron/cinnamon & sea-herb bundle (x=10..11, y=2..6)
    cv.set(10, 2, cv.c("yellow", 4))
    cv.set(10, 3, cv.c("midori", 5))
    cv.set(11, 3, cv.c("midori", 4))
    cv.set(10, 4, cv.c("orange", 5))
    cv.set(11, 4, cv.c("yellow", 4))
    cv.set(10, 5, cv.c("orange", 4))
    cv.set(11, 5, cv.c("cha", 5))
    cv.set(10, 6, cv.c("cha", 4))

    # --- Counter Left (x=2..7, y=12..17): Two Open Burlap Sacks of Gold & Crimson Spices ---
    # Sack 1 (x=2..4): heaped turmeric/saffron gold spice mound
    cv.set(3, 12, cv.c("yellow", 5))     # spice cone peak
    cv.set(2, 13, cv.c("yellow", 5))
    cv.set(3, 13, cv.c("orange", 5))
    cv.set(4, 13, cv.c("orange", 4))
    # Rolled burlap sack cuff & woven body (y=14..16)
    cv.set(2, 14, cv.c("straw", 5))
    cv.set(3, 14, cv.c("straw", 4))
    cv.set(4, 14, cv.c("earth", 3))
    cv.set(2, 15, cv.c("straw", 4))
    cv.set(3, 15, cv.c("earth", 4))
    cv.set(4, 15, cv.c("earth", 2))
    cv.set(2, 16, cv.c("earth", 3))
    cv.set(3, 16, cv.c("earth", 2))
    cv.set(4, 16, cv.c("soil", 2))

    # Sack 2 (x=5..7): heaped crimson paprika/cinnabar spice mound
    cv.set(6, 12, cv.c("red", 5))        # crimson spice peak
    cv.set(5, 13, cv.c("red", 4))
    cv.set(6, 13, cv.c("red", 3))
    cv.set(7, 13, cv.c("maple", 4))
    # Rolled burlap cuff & woven body (y=14..16)
    cv.set(5, 14, cv.c("straw", 4))
    cv.set(6, 14, cv.c("straw", 3))
    cv.set(7, 14, cv.c("earth", 2))
    cv.set(5, 15, cv.c("earth", 4))
    cv.set(6, 15, cv.c("earth", 3))
    cv.set(7, 15, cv.c("soil", 2))
    cv.set(5, 16, cv.c("earth", 2))
    cv.set(6, 16, cv.c("soil", 2))
    cv.set(7, 16, cv.c("soil", 1))
    cv.hline(2, 7, 17, cv.c("darkwood", 1))

    # --- Counter Center (x=8..10, y=11..17): Stacked Rolled Contraband Silk Bolts ---
    # Top royal-blue silk bolt with spiral cream cloth end (y=11..13)
    cv.set(8, 11, cv.c("cream", 6))      # spiral bolt end
    cv.set(9, 11, cv.c("blue", 5))
    cv.set(10, 11, cv.c("blue", 4))
    cv.set(8, 12, cv.c("blue", 4))
    cv.set(9, 12, cv.c("orange", 5))     # golden silk ribbon tie
    cv.set(10, 12, cv.c("blue", 3))
    cv.set(8, 13, cv.c("blue", 3))
    cv.set(9, 13, cv.c("blue", 2))
    cv.set(10, 13, cv.c("blue", 2))

    # Bottom pair: lagoon-teal & rose-magenta silk bolts (y=14..16)
    cv.set(8, 14, cv.c("cream", 5))
    cv.set(9, 14, cv.c("teal", 5))
    cv.set(10, 14, cv.c("pink", 5))
    cv.set(8, 15, cv.c("teal", 4))
    cv.set(9, 15, cv.c("teal", 3))
    cv.set(10, 15, cv.c("pink", 4))
    cv.set(8, 16, cv.c("teal", 2))
    cv.set(9, 16, cv.c("teal", 2))
    cv.set(10, 16, cv.c("pink", 2))
    cv.hline(8, 10, 17, cv.c("darkwood", 1))

    # --- Counter Right (x=11..14, y=11..17): Tropical Fruit Basket (Pineapple, Mango, Lime) ---
    # Spiky green pineapple crown at (12..13, 11)
    cv.set(12, 11, cv.c("green", 5))
    cv.set(13, 11, cv.c("green", 4))
    # Golden pineapple, ripe mango, and bright lime (y=12..13)
    cv.set(11, 12, cv.c("lawn", 5))      # tropical lime
    cv.set(12, 12, cv.c("yellow", 5))    # pineapple body
    cv.set(13, 12, cv.c("orange", 5))
    cv.set(14, 12, cv.c("red", 4))       # sun-blushed mango

    cv.set(11, 13, cv.c("green", 4))
    cv.set(12, 13, cv.c("orange", 5))
    cv.set(13, 13, cv.c("orange", 4))
    cv.set(14, 13, cv.c("orange", 4))

    # Woven rattan basket rim & checkered body (y=14..16)
    cv.set(11, 14, cv.c("yellow", 5))
    cv.set(12, 14, cv.c("cha", 6))
    cv.set(13, 14, cv.c("yellow", 4))
    cv.set(14, 14, cv.c("cha", 5))

    cv.set(11, 15, cv.c("cha", 6))
    cv.set(12, 15, cv.c("yellow", 4))
    cv.set(13, 15, cv.c("cha", 5))
    cv.set(14, 15, cv.c("cha", 3))

    cv.set(11, 16, cv.c("cha", 4))
    cv.set(12, 16, cv.c("cha", 5))
    cv.set(13, 16, cv.c("cha", 3))
    cv.set(14, 16, cv.c("cha", 2))
    cv.hline(11, 14, 17, cv.c("darkwood", 1))

    return cv.im


def build_ov_loot(pal: LoadedPalette) -> Image.Image:
    """10. pi-stall2-ov-loot.png (16x32, transparent upper overlay):
    Hanging glowing brass ship's lantern under eave (y=1..8) + open pirate trinket
    chest with gold coins, brass spyglass, and rolled treasure charts on counter (y=11..17).
    """
    cv = Canvas(16, 32, pal)

    # --- Eave (y=1..8, x=3..7): Hanging Glowing Brass Ship's Lantern ---
    cv.set(5, 1, cv.c("steel", 4))       # iron suspension chain
    cv.set(4, 2, cv.c("cha", 5))         # brass hood cap
    cv.set(5, 2, cv.c("orange", 4))
    cv.set(6, 2, cv.c("cha", 3))
    cv.hline(3, 7, 3, cv.c("cha", 4))    # hood eave rim
    cv.set(3, 3, cv.c("orange", 4))

    # Warm glowing lantern glass cage (y=4..6)
    cv.set(3, 4, cv.c("cha", 4))
    cv.set(4, 4, cv.c("yellow", 5))      # bright flame core
    cv.set(5, 4, cv.c("orange", 5))
    cv.set(6, 4, cv.c("yellow", 4))
    cv.set(7, 4, cv.c("cha", 2))

    cv.set(3, 5, cv.c("cha", 3))
    cv.set(4, 5, cv.c("orange", 5))
    cv.set(5, 5, cv.c("yellow", 5))
    cv.set(6, 5, cv.c("orange", 4))
    cv.set(7, 5, cv.c("cha", 2))

    cv.set(3, 6, cv.c("cha", 3))
    cv.set(4, 6, cv.c("orange", 4))
    cv.set(5, 6, cv.c("orange", 5))
    cv.set(6, 6, cv.c("orange", 3))
    cv.set(7, 6, cv.c("wood", 2))

    # Brass oil reservoir base & ring (y=7..8)
    cv.set(4, 7, cv.c("cha", 5))
    cv.set(5, 7, cv.c("cha", 4))
    cv.set(6, 7, cv.c("wood", 2))
    cv.set(5, 8, cv.c("steel", 3))

    # --- Counter Left (x=2..7, y=11..17): Open Trinket Chest Overflowing with Gold Coins ---
    # Open iron-strapped chest lid (y=11..12)
    cv.set(2, 11, cv.c("steel", 4))
    cv.set(3, 11, cv.c("cha", 5))
    cv.set(4, 11, cv.c("cha", 5))
    cv.set(5, 11, cv.c("cha", 4))
    cv.set(6, 11, cv.c("steel", 3))

    cv.set(2, 12, cv.c("steel", 3))
    cv.set(3, 12, cv.c("wood", 2))
    cv.set(4, 12, cv.c("yellow", 5))     # top glint of piled doubloons
    cv.set(5, 12, cv.c("orange", 5))
    cv.set(6, 12, cv.c("wood", 2))

    # Glittering gold coins & emerald/ruby trinket glints (y=13)
    cv.set(2, 13, cv.c("orange", 5))
    cv.set(3, 13, cv.c("yellow", 5))
    cv.set(4, 13, cv.c("teal", 5))       # emerald gem glint
    cv.set(5, 13, cv.c("yellow", 5))
    cv.set(6, 13, cv.c("red", 4))        # ruby gem glint
    cv.set(7, 13, cv.c("orange", 4))

    # Iron-bound dark oak chest front with brass lock plate (y=14..16)
    cv.set(2, 14, cv.c("steel", 4))
    cv.set(3, 14, cv.c("cha", 5))
    cv.set(4, 14, cv.c("orange", 5))     # golden lock escutcheon
    cv.set(5, 14, cv.c("cha", 4))
    cv.set(6, 14, cv.c("cha", 3))
    cv.set(7, 14, cv.c("steel", 2))

    cv.set(2, 15, cv.c("steel", 3))
    cv.set(3, 15, cv.c("cha", 4))
    cv.set(4, 15, cv.c("orange", 4))
    cv.set(5, 15, cv.c("cha", 3))
    cv.set(6, 15, cv.c("cha", 2))
    cv.set(7, 15, cv.c("steel", 2))

    cv.set(2, 16, cv.c("kuro", 2))
    cv.set(3, 16, cv.c("wood", 3))
    cv.set(4, 16, cv.c("wood", 2))
    cv.set(5, 16, cv.c("wood", 2))
    cv.set(6, 16, cv.c("wood", 2))
    cv.set(7, 16, cv.c("kuro", 2))
    cv.hline(2, 7, 17, cv.c("darkwood", 1))

    # --- Counter Right-Back (x=8..12, y=11..14): Rolled Treasure Charts & Crimson Wax Seal ---
    # Rolled parchment map scroll 1 (x=8..12, y=11..12)
    cv.set(8, 11, cv.c("cream", 6))      # spiral parchment end
    cv.set(9, 11, cv.c("yellow", 5))
    cv.set(10, 11, cv.c("red", 4))       # red ribbon & wax seal
    cv.set(11, 11, cv.c("yellow", 4))
    cv.set(12, 11, cv.c("straw", 4))

    cv.set(8, 12, cv.c("yellow", 4))
    cv.set(9, 12, cv.c("cream", 5))
    cv.set(10, 12, cv.c("red", 3))       # hanging wax seal drop
    cv.set(11, 12, cv.c("cream", 4))
    cv.set(12, 12, cv.c("straw", 3))

    # Unrolled map corner + second chart scroll (x=8..12, y=13..14)
    cv.set(8, 13, cv.c("cream", 6))
    cv.set(9, 13, cv.c("teal", 3))       # charted lagoon coastline ink
    cv.set(10, 13, cv.c("cream", 5))
    cv.set(11, 13, cv.c("red", 4))       # crimson treasure 'X' mark
    cv.set(12, 13, cv.c("yellow", 4))

    cv.set(8, 14, cv.c("yellow", 4))
    cv.set(9, 14, cv.c("cream", 4))
    cv.set(10, 14, cv.c("straw", 4))
    cv.set(11, 14, cv.c("cream", 4))
    cv.set(12, 14, cv.c("straw", 3))

    # --- Counter Foreground-Right (x=8..12, y=15..17): Telescoping Brass Spyglass ---
    cv.set(8, 15, cv.c("glass", 6))      # cyan objective glass lens glint
    cv.set(9, 15, cv.c("orange", 5))     # wide front brass barrel
    cv.set(10, 15, cv.c("orange", 5))
    cv.set(11, 15, cv.c("cha", 6))       # middle draw-tube
    cv.set(12, 15, cv.c("orange", 4))    # brass eyepiece

    cv.set(8, 16, cv.c("glass", 4))
    cv.set(9, 16, cv.c("orange", 4))
    cv.set(10, 16, cv.c("cha", 4))
    cv.set(11, 16, cv.c("cha", 3))
    cv.set(12, 16, cv.c("wood", 3))
    cv.hline(8, 12, 17, cv.c("darkwood", 1))

    return cv.im


# =============================================================================
# 4. LOWER COURTYARD SNAP (32x32): pi-stall2-seat-barrel.png
# =============================================================================

def build_seat_barrel(pal: LoadedPalette) -> Image.Image:
    """11. pi-stall2-seat-barrel.png (32x32, lower courtyard snap):
    Weathered sea-dock upright rum barrel table topped with frothy brass mug &
    sea-glass flask, flanked by two nailed timber crate stools, foreground coiled
    marine hemp rope, and grounded contact shadow.
    """
    cv = Canvas(32, 32, pal)

    # -------------------------------------------------------------------------
    # 1. Grounded contact shadow footprints (binary alpha 255, zero #000000)
    # -------------------------------------------------------------------------
    # Left crate shadow (x=2..9, y=20..22)
    cv.rect(3, 20, 9, 22, cv.c("asphalt", 1))
    cv.hline(2, 8, 21, cv.c("pavement", 0))
    # Right crate shadow (x=22..29, y=20..22)
    cv.rect(22, 20, 29, 22, cv.c("asphalt", 1))
    cv.hline(23, 29, 21, cv.c("pavement", 0))
    # Central rum barrel rounded ground shadow (x=9..22, y=22..25)
    cv.rect(10, 22, 21, 24, cv.c("pavement", 0))
    cv.hline(9, 22, 23, cv.c("asphalt", 1))
    cv.hline(11, 20, 25, cv.c("asphalt", 1))
    # Coiled rope shadow (x=18..27, y=26..29)
    cv.rect(19, 26, 26, 28, cv.c("asphalt", 1))
    cv.hline(20, 25, 29, cv.c("pavement", 0))

    # -------------------------------------------------------------------------
    # 2. Left Timber Cargo-Crate Stool (x=2..9, y=12..21)
    # -------------------------------------------------------------------------
    # 3/4 Top planked seat plane (y=12..15)
    cv.hline(3, 9, 12, cv.c("cedar", 6))
    cv.set(2, 13, cv.c("cedar", 6))
    cv.hline(3, 8, 13, cv.c("cedar", 5))
    cv.set(9, 13, cv.c("cedar", 4))
    # Plank gap + iron corner nails at y=14
    cv.set(2, 14, cv.c("cedar", 5))
    cv.set(3, 14, cv.c("steel", 2))
    cv.hline(4, 7, 14, cv.c("soil", 3))
    cv.set(8, 14, cv.c("steel", 2))
    cv.set(9, 14, cv.c("cedar", 3))
    # Front top bevel lip (y=15)
    cv.hline(2, 8, 15, cv.c("floorwood", 5))
    cv.set(9, 15, cv.c("floorwood", 3))

    # Front framed crate face with diagonal cross-brace (y=16..20)
    for y in range(16, 21):
        cv.set(2, y, cv.c("cha", 5) if y < 20 else cv.c("wood", 3))
        cv.set(9, y, cv.c("wood", 2) if y < 20 else cv.c("darkwood", 1))
    cv.hline(3, 8, 16, cv.c("soil", 2))
    cv.hline(3, 8, 20, cv.c("wood", 3))
    # Recessed horizontal crate slats + diagonal brace across (3,19)->(8,16)
    for y in (17, 18, 19):
        for x in range(3, 9):
            cv.set(x, y, cv.c("soil", 3) if (x + y) % 2 == 0 else cv.c("wood", 3))
    cv.set(3, 19, cv.c("floorwood", 4))
    cv.set(4, 19, cv.c("floorwood", 4))
    cv.set(5, 18, cv.c("floorwood", 4))
    cv.set(6, 18, cv.c("cha", 5))
    cv.set(7, 17, cv.c("floorwood", 4))
    cv.set(8, 17, cv.c("cha", 4))

    # -------------------------------------------------------------------------
    # 3. Right Timber Cargo-Crate Stool (x=22..29, y=12..21)
    # -------------------------------------------------------------------------
    cv.hline(22, 28, 12, cv.c("floorwood", 5))
    cv.set(22, 13, cv.c("floorwood", 5))
    cv.hline(23, 28, 13, cv.c("floorwood", 4))
    cv.set(29, 13, cv.c("cedar", 3))

    cv.set(22, 14, cv.c("floorwood", 4))
    cv.set(23, 14, cv.c("steel", 2))
    cv.hline(24, 27, 14, cv.c("soil", 2))
    cv.set(28, 14, cv.c("steel", 2))
    cv.set(29, 14, cv.c("wood", 3))

    cv.hline(22, 28, 15, cv.c("cedar", 4))
    cv.set(29, 15, cv.c("wood", 3))

    for y in range(16, 21):
        cv.set(22, y, cv.c("cha", 4) if y < 20 else cv.c("wood", 3))
        cv.set(29, y, cv.c("darkwood", 2) if y < 20 else cv.c("darkwood", 1))
    cv.hline(23, 28, 16, cv.c("soil", 2))
    cv.hline(23, 28, 20, cv.c("wood", 2))
    for y in (17, 18, 19):
        for x in range(23, 29):
            cv.set(x, y, cv.c("wood", 4) if y == 17 else cv.c("wood", 3))
    # Opposite diagonal timber batten (23,17)->(28,19)
    cv.set(23, 17, cv.c("cha", 5))
    cv.set(24, 17, cv.c("floorwood", 4))
    cv.set(25, 18, cv.c("floorwood", 4))
    cv.set(26, 18, cv.c("cha", 4))
    cv.set(27, 19, cv.c("cha", 4))
    cv.set(28, 19, cv.c("soil", 3))

    # -------------------------------------------------------------------------
    # 4. Central Weathered Sea-Dock Rum Barrel Table (x=10..21, y=7..23)
    # -------------------------------------------------------------------------
    # Elliptical 3/4 coopered barrel top chime & recessed planked head (y=7..12)
    cv.hline(13, 18, 7, cv.c("cedar", 5))
    cv.set(11, 8, cv.c("cedar", 5))
    cv.set(12, 8, cv.c("cedar", 6))
    cv.hline(13, 18, 8, cv.c("soil", 3))
    cv.set(19, 8, cv.c("cedar", 4))
    cv.set(20, 8, cv.c("cedar", 3))

    for y in (9, 10, 11):
        cv.set(10, y, cv.c("cedar", 5) if y < 11 else cv.c("cha", 5))
        cv.set(21, y, cv.c("cha", 3) if y > 9 else cv.c("cedar", 3))
        for x in range(11, 21):
            # Planked circular barrel lid with vertical board seams at x=14, 17
            if x in (14, 17):
                cv.set(x, y, cv.c("soil", 3))
            elif x <= 13:
                cv.set(x, y, cv.c("floorwood", 4))
            elif x <= 18:
                cv.set(x, y, cv.c("cha", 5))
            else:
                cv.set(x, y, cv.c("soil", 4))

    # Front raised chime lip of barrel top (y=12)
    cv.set(11, 12, cv.c("floorwood", 5))
    cv.hline(12, 16, 12, cv.c("cedar", 5))
    cv.hline(17, 19, 12, cv.c("cha", 5))
    cv.set(20, 12, cv.c("cha", 4))

    # Bulging coopered oak staves (x=10..21, y=13..22) + 2 riveted iron hoops
    stave_cols = [
        ("cha", 5),        # x=10 outer left stave
        ("cha", 6),        # x=11 NW sunlit highlight stave
        ("floorwood", 4),  # x=12 sunlit stave
        ("soil", 2),       # x=13 stave groove
        ("cha", 5),        # x=14 mid-lit stave
        ("cha", 5),        # x=15 center stave
        ("wood", 2),       # x=16 stave groove
        ("cha", 4),        # x=17 mid-shaded stave
        ("soil", 3),       # x=18 shaded stave
        ("wood", 2),       # x=19 stave groove
        ("cha", 3),        # x=20 SE shaded stave
        ("wood", 2),       # x=21 outer right shaded contour
    ]
    hoop_top_cols = [
        ("steel", 3), ("steel", 5), ("steel", 4), ("steel", 4),
        ("steel", 3), ("steel", 4), ("steel", 3), ("steel", 2),
        ("steel", 3), ("steel", 2), ("kuro", 2), ("kuro", 1),
    ]
    hoop_bot_cols = [
        ("steel", 2), ("steel", 4), ("steel", 3), ("steel", 3),
        ("steel", 2), ("steel", 2), ("kuro", 2), ("kuro", 2),
        ("kuro", 2), ("kuro", 1), ("kuro", 1), ("darkwood", 1),
    ]

    for y in range(13, 23):
        x_min = 11 if y == 22 else 10
        x_max = 20 if y == 22 else 21
        for x in range(x_min, x_max + 1):
            u = x - 10
            if y in (14, 20):
                r, i = hoop_top_cols[u]
                cv.set(x, y, cv.c(r, i))
            elif y in (15, 21):
                r, i = hoop_bot_cols[u]
                cv.set(x, y, cv.c(r, i))
            else:
                r, i = stave_cols[u]
                if y >= 18 and i > 2:
                    i = i - 1
                cv.set(x, y, cv.c(r, i))

    # Branded smuggler crimson/charcoal rum mark on front center staves (y=17..18, x=14..17)
    cv.set(14, 17, cv.c("maple", 2))
    cv.set(15, 18, cv.c("maple", 2))
    cv.set(17, 17, cv.c("maple", 1))
    cv.set(15, 23, cv.c("wood", 2))
    cv.hline(12, 19, 23, cv.c("wood", 2))

    # --- Props on Barrel Tabletop: Frothy Iron-Banded Brass Rum Mug (x=15..19, y=6..10) + Sea-Glass Flask / Gold Coins ---
    # Frothy rum mug with crisp dark tankard contour so it pops against the warm oak lid
    cv.set(16, 6, cv.c("cream", 6))
    cv.set(17, 6, cv.c("white", 6))
    cv.set(18, 6, cv.c("cream", 4))
    cv.set(15, 7, cv.c("wood", 2))       # crisp left silhouette separation
    cv.set(16, 7, cv.c("orange", 5))
    cv.set(17, 7, cv.c("orange", 4))
    cv.set(18, 7, cv.c("kuro", 2))       # upper iron tankard band
    cv.set(19, 7, cv.c("kuro", 3))       # handle top
    cv.set(15, 8, cv.c("wood", 2))
    cv.set(16, 8, cv.c("yellow", 5))     # bright brass specular glint
    cv.set(17, 8, cv.c("orange", 4))
    cv.set(18, 8, cv.c("cha", 3))
    cv.set(19, 8, cv.c("kuro", 2))       # handle bottom
    cv.set(15, 9, cv.c("wood", 2))
    cv.set(16, 9, cv.c("kuro", 3))       # lower iron tankard band
    cv.set(17, 9, cv.c("kuro", 2))
    cv.set(18, 9, cv.c("darkwood", 2))
    cv.hline(16, 18, 10, cv.c("darkwood", 2))

    # Small dark-teal rum flask + pair of gold doubloons on left of tabletop (x=12..14, y=7..10)
    cv.set(12, 7, cv.c("yellow", 4))     # cork
    cv.set(12, 8, cv.c("glass", 6))      # flask glint
    cv.set(13, 8, cv.c("teal", 3))
    cv.set(12, 9, cv.c("teal", 3))
    cv.set(13, 9, cv.c("teal", 1))
    cv.set(13, 10, cv.c("yellow", 5))    # gold coin glint on barrel top
    cv.set(14, 10, cv.c("orange", 5))    # second coin

    # -------------------------------------------------------------------------
    # 5. Foreground Coiled Hemp Dock Rope (x=18..27, y=23..28)
    # -------------------------------------------------------------------------
    # Outer elliptical rope ring
    cv.hline(20, 24, 23, cv.c("yellow", 5))
    cv.set(19, 24, cv.c("yellow", 5))
    cv.set(20, 24, cv.c("soil", 3))     # inner coil groove
    cv.hline(21, 23, 24, cv.c("yellow", 4))
    cv.set(24, 24, cv.c("soil", 2))
    cv.set(25, 24, cv.c("yellow", 3))

    cv.set(18, 25, cv.c("yellow", 4))
    cv.set(19, 25, cv.c("straw", 4))
    cv.set(20, 25, cv.c("yellow", 5))   # inner coil center peak
    cv.set(21, 25, cv.c("soil", 2))
    cv.set(22, 25, cv.c("yellow", 4))
    cv.set(23, 25, cv.c("straw", 3))
    cv.set(24, 25, cv.c("yellow", 3))
    cv.set(25, 25, cv.c("straw", 2))

    cv.set(19, 26, cv.c("straw", 4))
    cv.hline(20, 23, 26, cv.c("yellow", 3))
    cv.set(24, 26, cv.c("straw", 3))
    cv.set(25, 26, cv.c("soil", 3))
    # Trailing loose rope tail at (25..27, 27)
    cv.hline(20, 24, 27, cv.c("soil", 3))
    cv.set(25, 27, cv.c("yellow", 4))
    cv.set(26, 27, cv.c("yellow", 3))
    cv.set(27, 27, cv.c("straw", 2))

    return cv.im


# =============================================================================
# 5. VERIFICATION GATES & 4x COMPOSITE PREVIEW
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
        ("roof-m[15]==roof-m[0]", rm[:, 15, :], rm[:, 0, :]),
        ("roof-l[15]==roof-m[0]", rl[:, 15, :], rm[:, 0, :]),
        ("roof-r[0]==roof-m[15]", rr[:, 0, :], rm[:, 15, :]),
        ("bay-m[15]==bay-m[0]", bm[:, 15, :], bm[:, 0, :]),
        ("bay-l[15]==bay-m[0]", bl[:, 15, :], bm[:, 0, :]),
        ("bay-r[0]==bay-m[15]", br[:, 0, :], bm[:, 15, :]),
    ]
    v_pairs = [
        ("roof-l[y=15]->bay-l[y=0]", rl[15, :, 3], bl[0, :, 3]),
        ("roof-m[y=15]->bay-m[y=0]", rm[15, :, 3], bm[0, :, 3]),
        ("roof-r[y=15]->bay-r[y=0]", rr[15, :, 3], br[0, :, 3]),
    ]

    total_alpha_mismatches = 0
    total_rgb_diffs = 0
    for label, col_a, col_b in h_pairs:
        a_diff = int(((col_a[:, 3] == 255) != (col_b[:, 3] == 255)).sum())
        px_diff = int((col_a != col_b).any(axis=1).sum())
        total_alpha_mismatches += a_diff
        total_rgb_diffs += px_diff
        print(f"  seam {label:<24} alphaDiff={a_diff} pixelDiffRows={px_diff}")
        if a_diff != 0 or px_diff != 0:
            raise ValueError(f"Horizontal seam check failed for {label}: alphaDiff={a_diff}, pixelDiffRows={px_diff}")

    total_v_mismatches = 0
    for label, top_a, bot_a in v_pairs:
        va_diff = int(((top_a == 255) != (bot_a == 255)).sum())
        total_v_mismatches += va_diff
        print(f"  vjoin {label:<23} alphaDiff={va_diff}")
        if va_diff != 0:
            raise ValueError(f"Vertical join alpha mismatch for {label}: alphaDiff={va_diff}")

    for fname, ov_im in overlays:
        if ov_im.size != (16, 32):
            raise ValueError(f"{fname}: expected (16, 32), got {ov_im.size}")
        arr = np.asarray(ov_im)
        alpha = arr[:, :, 3]
        total_px = 16 * 32
        trans_px = int((alpha == 0).sum())
        trans_ratio = trans_px / total_px
        if trans_ratio < 0.45:
            raise ValueError(f"{fname}: transparency {trans_ratio:.3f} < 0.45 minimum")
        if int(alpha[:, 0].sum()) != 0 or int(alpha[:, 15].sum()) != 0:
            raise ValueError(f"{fname}: x=0 and x=15 must remain transparent")
        # Verify clean separation and alignment with eave (y=0..8) and counter (y=11..18)
        if int(alpha[0, :].sum()) != 0:
            raise ValueError(f"{fname}: y=0 top row must remain transparent")
        if int(alpha[9:11, :].sum()) != 0:
            raise ValueError(f"{fname}: y=9..10 gap between eave and counter must remain clear")
        if int(alpha[18:, :].sum()) != 0:
            raise ValueError(f"{fname}: y=18..31 must stay transparent so counter front lip & skirt stay clear")
        eave_px = int((alpha[1:9, :] == 255).sum())
        counter_px = int((alpha[11:18, :] == 255).sum())
        if eave_px == 0 or counter_px == 0:
            raise ValueError(f"{fname}: must populate both eave (y=1..8) and counter (y=11..17)")
        print(
            f"  ov   {fname:<24} transparent={trans_px}/{total_px} ({trans_ratio * 100:.1f}%) "
            f"eavePx={eave_px} counterPx={counter_px}"
        )

    return {
        "alphaMismatches": total_alpha_mismatches,
        "rgbSeamMismatches": total_rgb_diffs,
        "verticalAlphaMismatches": total_v_mismatches,
    }


def render_preview_4x(
    roof_l: Image.Image,
    roof_m: Image.Image,
    roof_r: Image.Image,
    bay_l: Image.Image,
    bay_m: Image.Image,
    bay_r: Image.Image,
    overlays: list[tuple[str, Image.Image]],
    seat_barrel: Image.Image,
    out_path: Path,
) -> None:
    """Render 4x nearest-neighbor composite showing:
      - Top Left: 4x3 assembled stall (64x48) with all 4 overlays composited
      - Top Right: 32x32 barrel table (`pi-stall2-seat-barrel`) on dark neutral ground
      - Bottom Strip: Raw transparent 16x32 overlays + raw 32x32 barrel table on dark neutral inspection ground
    """
    scene_w, scene_h = 116, 98
    canvas = Image.new("RGBA", (scene_w, scene_h), DARK_GROUND_BG)
    draw = ImageDraw.Draw(canvas)

    # Top assembled courtyard scene (y=0..57)
    roof_tiles = [roof_l, roof_m, roof_m, roof_r]
    bay_tiles = [bay_l, bay_m, bay_m, bay_r]

    ox, oy = 6, 5
    for col, rtile in enumerate(roof_tiles):
        canvas.alpha_composite(rtile, (ox + col * 16, oy))
    for col, btile in enumerate(bay_tiles):
        canvas.alpha_composite(btile, (ox + col * 16, oy + 16))
    for col, (_, ov_im) in enumerate(overlays):
        canvas.alpha_composite(ov_im, (ox + col * 16, oy + 16))

    # 32x32 barrel table snapped on dark neutral courtyard ground beside the stall
    canvas.alpha_composite(seat_barrel, (78, 19))

    # Horizontal divider separating assembled courtyard scene from raw overlay inspection row
    draw.line([(0, 58), (scene_w - 1, 58)], fill=PANEL_LINE_BG)

    # Bottom raw overlay & courtyard seat strip (y=59..97) on subtle 2-tone dark neutral ground
    for y in range(59, scene_h):
        for x in range(scene_w):
            canvas.putpixel((x, y), DARK_GROUND_BG if ((x // 2 + y // 2) % 2 == 0) else PANEL_GROUND_BG)

    for idx, (_, ov_im) in enumerate(overlays):
        canvas.alpha_composite(ov_im, (6 + idx * 18, 62))
    canvas.alpha_composite(seat_barrel, (78, 62))

    up4 = canvas.resize((scene_w * 4, scene_h * 4), resample=Image.Resampling.NEAREST)
    up4.save(out_path)


def main() -> None:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    pal = load_palette(PALETTE_PATH)

    roof_l, roof_m, roof_r = build_roof_parts(pal)
    bay_l, bay_m, bay_r = build_bay_parts(pal)
    overlays: list[tuple[str, Image.Image]] = [
        ("pi-stall2-ov-rum.png", build_ov_rum(pal)),
        ("pi-stall2-ov-fish.png", build_ov_fish(pal)),
        ("pi-stall2-ov-spices.png", build_ov_spices(pal)),
        ("pi-stall2-ov-loot.png", build_ov_loot(pal)),
    ]
    seat_barrel = build_seat_barrel(pal)

    all_parts: list[tuple[str, Image.Image]] = [
        ("pi-stall2-roof-l.png", roof_l),
        ("pi-stall2-roof-m.png", roof_m),
        ("pi-stall2-roof-r.png", roof_r),
        ("pi-stall2-bay-l.png", bay_l),
        ("pi-stall2-bay-m.png", bay_m),
        ("pi-stall2-bay-r.png", bay_r),
        *overlays,
        ("pi-stall2-seat-barrel.png", seat_barrel),
    ]

    if len(all_parts) != 11:
        raise ValueError(f"Expected 11 parts, got {len(all_parts)}")

    print(f"Loaded locked palette: {pal.name} ({len(pal.allowed_rgb)} allowed RGB colors)")
    for fname, im in all_parts:
        out_p = PARTS_DIR / fname
        im.save(out_p)
        rep = verify_part_image(out_p, pal)
        sha = pixel_sha256(im)[:12]
        total_px = rep.width * rep.height
        trans_pct = 100.0 * (total_px - rep.opaque_pixels) / total_px
        print(
            f"  {fname:<27} {rep.width:2d}x{rep.height:2d} ok={str(rep.ok):5s} "
            f"opaque={rep.opaque_pixels:3d}/{total_px:4d} (trans={trans_pct:4.1f}%) "
            f"cols={rep.unique_colors:2d} pv={rep.palette_violations} av={rep.alpha_violations} "
            f"pb={rep.pure_black_pixels} dark0={rep.interior_dark0_ratio:.3f} sha={sha}"
        )
        if (
            not rep.ok
            or rep.palette_violations != 0
            or rep.alpha_violations != 0
            or rep.pure_black_pixels != 0
        ):
            raise ValueError(f"Mechanical verification failed for {fname}: {rep.errors}")

    verify_seams_and_overlays(roof_l, roof_m, roof_r, bay_l, bay_m, bay_r, overlays)

    preview_path = OUT_DIR / "preview_4x.png"
    render_preview_4x(roof_l, roof_m, roof_r, bay_l, bay_m, bay_r, overlays, seat_barrel, preview_path)
    print(f"Saved 4x composite preview: {preview_path} ({116 * 4}x{98 * 4})")


if __name__ == "__main__":
    main()
