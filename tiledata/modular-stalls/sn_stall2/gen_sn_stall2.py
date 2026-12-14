#!/usr/bin/env python3
"""Generate the complete 11-part 2-Layer Modular Stall Kit for `snow_north`
(`sn_stall2`, prefix `sn-stall2`) in strict 3/4 Orthographic RPG top-down pixel art.

Outputs inside scratch/wave2c_draw/sn_stall2/:
  parts/sn-stall2-roof-l.png      (16x16)
  parts/sn-stall2-roof-m.png      (16x16)
  parts/sn-stall2-roof-r.png      (16x16)
  parts/sn-stall2-bay-l.png       (16x32)
  parts/sn-stall2-bay-m.png       (16x32)
  parts/sn-stall2-bay-r.png       (16x32)
  parts/sn-stall2-ov-furs.png     (16x32)
  parts/sn-stall2-ov-stew.png     (16x32)
  parts/sn-stall2-ov-mead.png     (16x32)
  parts/sn-stall2-ov-smith.png    (16x32)
  parts/sn-stall2-seat-hearth.png (32x32)
  preview_4x.png                  (4x nearest-neighbor composite)
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-ebddb79b-1cf492a9db981dab")
sys.path.insert(0, str(REPO_ROOT / "harness" / "building-gen"))

from building_gen.palette import LoadedPalette, load_palette, pixel_sha256, verify_part_image  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness" / "building-gen" / "palettes" / "snow-north.json"
OUT_DIR = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "c2f81f53ebc571a1548f5de3c4176babc8991bdc76a0c9cb8ddf2b88dc91684f/"
    "antigravity-acp/brain/2045a1d0-069e-4da2-a5f4-5f88af2eb9f0/"
    "scratch/wave2c_draw/sn_stall2"
)
PARTS_DIR = OUT_DIR / "parts"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)
DARK_GROUND_BG: RGBA = (42, 47, 56, 255)
CHECKER_A: RGBA = (36, 41, 49, 255)
CHECKER_B: RGBA = (46, 52, 62, 255)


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
# 1-3. Structural Roof Parts (16x16): roof-l, roof-m, roof-r
# =============================================================================


def _roof_mid_grid(pal: LoadedPalette) -> list[list[RGBA]]:
    """Build 16x16 RGBA grid for `sn-stall2-roof-m` with exact `col[15] == col[0]`."""
    R = pal.ramps
    wh = [rgba(c) for c in R["white"]]
    cw = [rgba(c) for c in R["coolwhite"]]
    gl = [rgba(c) for c in R["glass"]]
    st = [rgba(c) for c in R["steel"]]
    rt = [rgba(c) for c in R["rooftile"]]
    dw = [rgba(c) for c in R["darkwood"]]
    wd = [rgba(c) for c in R["wood"]]
    so = [rgba(c) for c in R["soil"]]
    ch = [rgba(c) for c in R["cha"]]
    fw = [rgba(c) for c in R["floorwood"]]
    mp = [rgba(c) for c in R["maple"]]

    grid: list[list[RGBA]] = [[TRANSPARENT for _ in range(16)] for _ in range(16)]

    # y=0..1: transparent sky margin above 0-degree horizontal ridge
    # y=2: crisp continuous 0-degree horizontal ridge top outline (iron clasps at x=4, 12)
    for x in range(16):
        grid[2][x] = st[2] if x in (4, 12) else dw[2]

    # y=3..4: continuous horizontal carved pine-log ridge pole with iron ridge straps (x=4, 12)
    # and light frost nestling along lower crease (y=4)
    for x in range(16):
        if x in (4, 12):
            grid[3][x] = st[5]
            grid[4][x] = st[3]
        elif x in (5, 13):
            grid[3][x] = ch[7]
            grid[4][x] = ch[5]
        elif x in (1, 2, 8, 9):
            grid[3][x] = ch[6]
            grid[4][x] = cw[4]
        else:
            # Includes x=0 and x=15 -> identical!
            grid[3][x] = ch[6]
            grid[4][x] = so[4]

    # y=5..8: heavy winter snowpack blanketing upper wooden shingle slope
    # y=5: sunlit NW upper snow drift crest
    for x in range(16):
        if x in (4, 12):
            grid[5][x] = wh[5]
        elif x in (3, 10):
            grid[5][x] = wh[5]
        else:
            grid[5][x] = wh[6]

    # y=6: deep pillowy snowpack body
    for x in range(16):
        if x in (1, 2, 7, 8, 13, 14):
            grid[6][x] = wh[6]
        elif x in (4, 11):
            grid[6][x] = cw[4]
        else:
            grid[6][x] = wh[5]

    # y=7..8: scalloped overhanging snowbank edge above dark split-pine shingles
    # Deep snow lobes at x in {15, 0, 1, 2, 6, 7, 8, 13, 14}; higher pockets at {3,4,5, 9,10,11,12}
    deep_lobes = {15, 0, 1, 2, 6, 7, 8, 13, 14}
    for x in range(16):
        if x in deep_lobes:
            grid[7][x] = wh[5] if x not in (2, 8, 14) else cw[4]
            grid[8][x] = cw[3] if x not in (1, 7) else wh[4]
        else:
            grid[7][x] = cw[3] if x not in (4, 10) else cw[2]
            # Exposed upper shingle top in cold blue snow-shadow
            grid[8][x] = dw[2] if x in (4, 10) else wd[2]

    # y=9..11: staggered split-pine wooden shingle courses emerging beneath snowcap
    # Course 1 (y=9..10): shingle vertical seams at x in {2, 7, 12}
    c1_seams = {2, 7, 12}
    c1_hi = {3, 8, 13}
    for x in range(16):
        if x in deep_lobes:
            # 1px cool cast shadow directly under snow overhang at y=9
            grid[9][x] = dw[2] if x in c1_seams else wd[2]
        else:
            grid[9][x] = dw[2] if x in c1_seams else (so[4] if x in c1_hi else so[3])

        if x in c1_seams:
            grid[10][x] = dw[2]
        elif x in c1_hi:
            grid[10][x] = ch[5]
        elif x in (5, 10):
            grid[10][x] = fw[2]
        else:
            grid[10][x] = so[3]

    # Course 2 (y=11): staggered shingle seams at x in {4, 9, 14} (clean timber tones, no eye-dots)
    c2_seams = {4, 9, 14}
    c2_hi = {5, 10}
    for x in range(16):
        if x in c2_seams:
            grid[11][x] = dw[1]
        elif x in c2_hi:
            grid[11][x] = ch[4]
        elif x in (1, 7, 12):
            grid[11][x] = so[4]
        else:
            grid[11][x] = so[3]

    # y=12: heavy notched pine eave batten with iron spikes (x=3,11) & frost dust
    for x in range(16):
        if x in (3, 11):
            grid[12][x] = st[4]
        elif x in (1, 2, 7, 8, 13):
            grid[12][x] = cw[4]
        elif x in (4, 12):
            grid[12][x] = ch[5]
        else:
            grid[12][x] = so[4]

    # y=13..15: tiny pale-blue icicle edge lip hanging in front of dark under-eave fascia
    # & crimson Nordic wool eave trim. Every column at y=15 stays opaque for vertical join!
    # Icicle teeth pattern (x=15 and x=0 match identically):
    #   Long icicles (3px, y=13..15): x in {2, 9}
    #   Medium icicles (2px, y=13..14): x in {15, 0, 5, 6, 12}
    #   1px ice drip lip (y=13 only): remaining columns
    for x in range(16):
        if x in (2, 9):
            grid[13][x] = wh[6]
            grid[14][x] = gl[6]
            grid[15][x] = gl[4]
        elif x in (15, 0):
            grid[13][x] = gl[6]
            grid[14][x] = gl[4]
            grid[15][x] = dw[2]
        elif x in (5, 12):
            grid[13][x] = wh[5]
            grid[14][x] = gl[5]
            grid[15][x] = dw[1]
        elif x == 6:
            grid[13][x] = gl[5]
            grid[14][x] = gl[3]
            grid[15][x] = dw[1]
        else:
            grid[13][x] = gl[5] if x % 2 == 1 else cw[4]
            # Warm Nordic crimson wool valance band peeking under the icicle lip
            grid[14][x] = mp[3] if x in (3, 4, 10, 11) else dw[2]
            grid[15][x] = mp[2] if x in (4, 10) else dw[1]

    for y in range(16):
        if grid[y][15] != grid[y][0]:
            raise ValueError(f"roof-m seam mismatch at row {y}: {grid[y][15]} != {grid[y][0]}")

    return grid


def build_roof_parts(pal: LoadedPalette) -> tuple[Image.Image, Image.Image, Image.Image]:
    cv_m = Canvas(16, 16, pal)
    mid = _roof_mid_grid(pal)
    for y in range(16):
        for x in range(16):
            cv_m.set(x, y, mid[y][x])

    # Left roof cap (16x16): x=0 transparent, x=1..3 notched pine verge + snow edge, x=4..15 == mid
    cv_l = Canvas(16, 16, pal)
    for y in range(2, 16):
        for x in range(4, 16):
            cv_l.set(x, y, mid[y][x])

    # x=1..3 vertical NW-lit notched pine bargeboard & snow verge (strict 0-deg vertical left edge)
    cv_l.set(1, 2, cv_l.c("darkwood", 1))
    cv_l.set(2, 2, cv_l.c("darkwood", 2))
    cv_l.set(3, 2, cv_l.c("darkwood", 2))

    cv_l.set(1, 3, cv_l.c("darkwood", 2))
    cv_l.set(2, 3, cv_l.c("cha", 6))
    cv_l.set(3, 3, cv_l.c("cha", 5))

    cv_l.set(1, 4, cv_l.c("darkwood", 2))
    cv_l.set(2, 4, cv_l.c("soil", 4))
    cv_l.set(3, 4, cv_l.c("soil", 3))

    for y in range(5, 9):
        cv_l.set(1, y, cv_l.c("coolwhite", 2))
        cv_l.set(2, y, cv_l.c("white", 6) if y < 8 else cv_l.c("coolwhite", 4))
        cv_l.set(3, y, cv_l.c("white", 5) if y < 8 else cv_l.c("coolwhite", 3))

    for y in range(9, 12):
        cv_l.set(1, y, cv_l.c("darkwood", 1))
        cv_l.set(2, y, cv_l.c("cha", 5) if y != 10 else cv_l.c("soil", 4))
        cv_l.set(3, y, cv_l.c("soil", 3))

    cv_l.set(1, 12, cv_l.c("darkwood", 1))
    cv_l.set(2, 12, cv_l.c("cha", 6))
    cv_l.set(3, 12, cv_l.c("soil", 4))

    # Corner icicle & pine post cap bracket at y=13..15, x=1..3
    cv_l.set(1, 13, cv_l.c("darkwood", 1))
    cv_l.set(2, 13, cv_l.c("glass", 6))
    cv_l.set(3, 13, cv_l.c("white", 6))

    cv_l.set(1, 14, cv_l.c("darkwood", 1))
    cv_l.set(2, 14, cv_l.c("soil", 4))
    cv_l.set(3, 14, cv_l.c("glass", 5))

    cv_l.set(1, 15, cv_l.c("darkwood", 1))
    cv_l.set(2, 15, cv_l.c("soil", 3))
    cv_l.set(3, 15, cv_l.c("darkwood", 2))

    # Right roof cap (16x16): x=0..11 from mid (with gentle SE shade at x=9..11), x=12..14 right verge, x=15 transparent
    cv_r = Canvas(16, 16, pal)
    for y in range(2, 16):
        for x in range(0, 12):
            cv_r.set(x, y, mid[y][x])

    shade_map = {
        cv_r.c("white", 6): cv_r.c("white", 5),
        cv_r.c("white", 5): cv_r.c("coolwhite", 4),
        cv_r.c("coolwhite", 4): cv_r.c("coolwhite", 3),
        cv_r.c("cha", 5): cv_r.c("soil", 4),
        cv_r.c("soil", 4): cv_r.c("soil", 3),
    }
    for y in range(3, 13):
        for x in range(9, 12):
            cur = cv_r.px[x, y]
            if cur in shade_map:
                cv_r.set(x, y, shade_map[cur])

    # x=12..14 vertical SE-shaded notched pine bargeboard & snow edge (x=15 transparent)
    cv_r.set(12, 2, cv_r.c("darkwood", 2))
    cv_r.set(13, 2, cv_r.c("darkwood", 1))
    cv_r.set(14, 2, cv_r.c("steel", 0))

    cv_r.set(12, 3, cv_r.c("soil", 4))
    cv_r.set(13, 3, cv_r.c("soil", 3))
    cv_r.set(14, 3, cv_r.c("darkwood", 1))

    cv_r.set(12, 4, cv_r.c("soil", 3))
    cv_r.set(13, 4, cv_r.c("soil", 2))
    cv_r.set(14, 4, cv_r.c("darkwood", 1))

    for y in range(5, 9):
        cv_r.set(12, y, cv_r.c("white", 5) if y < 8 else cv_r.c("coolwhite", 3))
        cv_r.set(13, y, cv_r.c("coolwhite", 3) if y < 8 else cv_r.c("coolwhite", 2))
        cv_r.set(14, y, cv_r.c("rooftile", 1))

    for y in range(9, 12):
        cv_r.set(12, y, cv_r.c("soil", 3))
        cv_r.set(13, y, cv_r.c("soil", 2))
        cv_r.set(14, y, cv_r.c("darkwood", 1))

    cv_r.set(12, 12, cv_r.c("soil", 3))
    cv_r.set(13, 12, cv_r.c("soil", 2))
    cv_r.set(14, 12, cv_r.c("darkwood", 1))

    cv_r.set(12, 13, cv_r.c("glass", 5))
    cv_r.set(13, 13, cv_r.c("glass", 4))
    cv_r.set(14, 13, cv_r.c("darkwood", 1))

    cv_r.set(12, 14, cv_r.c("glass", 3))
    cv_r.set(13, 14, cv_r.c("soil", 2))
    cv_r.set(14, 14, cv_r.c("darkwood", 1))

    cv_r.set(12, 15, cv_r.c("darkwood", 2))
    cv_r.set(13, 15, cv_r.c("soil", 2))
    cv_r.set(14, 15, cv_r.c("darkwood", 1))

    return cv_l.im, cv_m.im, cv_r.im


# =============================================================================
# 4-6. Structural Bay Parts (16x32): bay-l, bay-m, bay-r
# =============================================================================


def _bay_mid_grid(pal: LoadedPalette) -> list[list[RGBA]]:
    """Build 16x32 RGBA grid for `sn-stall2-bay-m` with exact `col[15] == col[0]`."""
    R = pal.ramps
    wh = [rgba(c) for c in R["white"]]
    cw = [rgba(c) for c in R["coolwhite"]]
    gl = [rgba(c) for c in R["glass"]]
    st = [rgba(c) for c in R["steel"]]
    pv = [rgba(c) for c in R["pavement"]]
    dw = [rgba(c) for c in R["darkwood"]]
    wd = [rgba(c) for c in R["wood"]]
    cd = [rgba(c) for c in R["cedar"]]
    so = [rgba(c) for c in R["soil"]]
    ch = [rgba(c) for c in R["cha"]]
    sw = [rgba(c) for c in R["straw"]]
    yl = [rgba(c) for c in R["yellow"]]

    grid: list[list[RGBA]] = [[TRANSPARENT for _ in range(16)] for _ in range(32)]

    # y=0..1: deep under-eave shadow + 1px icicle tip continuation at x=2, 9
    for x in range(16):
        grid[0][x] = gl[3] if x in (2, 9) else dw[1]
        grid[1][x] = dw[2] if x not in (4, 12) else dw[1]

    # y=2..12: recessed dark spruce-plank interior backdrop (low-contrast so overlays POP)
    v_posts = {4, 12}
    h_beams = {5, 9}
    for y in range(2, 13):
        for x in range(16):
            if y in h_beams and x in v_posts:
                grid[y][x] = wd[3]
            elif y in h_beams:
                grid[y][x] = dw[3]
            elif x in v_posts:
                grid[y][x] = dw[3]
            else:
                if y in (2, 6, 10):
                    grid[y][x] = dw[1]
                elif x in (2, 6, 10, 14):
                    grid[y][x] = wd[1]
                else:
                    grid[y][x] = dw[2]

    # y=13..18: warm fur-draped timber serving counter
    # y=13: back pine counter ledge
    for x in range(16):
        grid[13][x] = so[2] if x in (3, 11) else so[3]

    # y=14..15: planed warm golden-pine counter planks
    for x in range(16):
        grid[14][x] = ch[5] if x in (3, 7, 11) else ch[6]
        grid[15][x] = so[4] if x in (3, 11) else ch[5]

    # y=16..18: plush winter fur pelts draped across front edge of timber counter,
    # clamped by stout pine & iron counter brackets at x=3 and x=11.
    # Pelt B spans x=4..10 (u=0..6); Pelt A wraps x=12,13,14,15,0,1,2 (u=0..6, u=3 is x=15, u=4 is x=0 -> identical!)
    pelt_y16 = [cd[4], sw[4], yl[4], sw[5], sw[5], yl[4], cd[4]]
    pelt_y17 = [cd[3], sw[4], sw[5], yl[5], yl[5], sw[4], cd[3]]
    pelt_y18 = [yl[4], sw[5], yl[5], sw[5], sw[5], yl[4], cd[4]]

    for x in (3, 11):
        grid[16][x] = ch[5]
        grid[17][x] = ch[6]
        grid[18][x] = yl[4]  # bright timber clasp bevel at front lip

    for u, x in enumerate(range(4, 11)):
        grid[16][x] = pelt_y16[u]
        grid[17][x] = pelt_y17[u]
        grid[18][x] = pelt_y18[u]

    wrap_xs = [12, 13, 14, 15, 0, 1, 2]
    for u, x in enumerate(wrap_xs):
        grid[16][x] = pelt_y16[u]
        grid[17][x] = pelt_y17[u]
        grid[18][x] = pelt_y18[u]

    # y=19..28: heavy horizontal notched pine-log counter front wall with hanging fur tufts (y=19..21)
    # First fill the horizontal notched pine-log wall across y=19..28:
    for x in range(16):
        notch = x in (3, 11)
        grid[19][x] = dw[1]  # deep overhang shadow under counter lip
        # Log 1 (y=20..22)
        grid[20][x] = so[3] if notch else ch[5]
        grid[21][x] = so[4] if not notch else so[2]
        grid[22][x] = so[2] if not notch else dw[2]
        # Chinking groove 1 (y=23) with pale moss/frost chinking
        grid[23][x] = dw[2] if x in (2, 6, 10, 14) else sw[1]
        # Log 2 (y=24..25)
        grid[24][x] = so[3] if notch else ch[5]
        grid[25][x] = so[3] if not notch else so[2]
        # Chinking groove 2 (y=26)
        grid[26][x] = dw[2] if x in (1, 5, 9, 13) else sw[1]
        # Log 3 (y=27..28)
        grid[27][x] = so[3] if notch else so[4]
        grid[28][x] = so[2] if not notch else wd[1]

    # Overlay shaggy fur tail skirt hanging from y=18 counter over y=19..21 (preserving col[15]==col[0])
    skirt_y19 = [cd[2], cd[4], sw[4], sw[4], sw[4], cd[3], dw[1]]
    skirt_y20 = [dw[1], cd[3], sw[3], cd[4], cd[4], dw[1], None]
    skirt_y21 = [None, dw[1], dw[1], cd[2], cd[2], None, None]
    for seq in (list(range(4, 11)), wrap_xs):
        for u, x in enumerate(seq):
            if skirt_y19[u] is not None:
                grid[19][x] = skirt_y19[u]
            if skirt_y20[u] is not None:
                grid[20][x] = skirt_y20[u]
            if skirt_y21[u] is not None:
                grid[21][x] = skirt_y21[u]

    # Cast shadow 1px under the longest center fur tufts (u=3,4 -> x=7,8 and x=15,0)
    for x in (7, 8, 15, 0):
        grid[22][x] = dw[1]

    # y=29..31: heavy frost-rimmed pine sill timber + organic snow-drift base + grounded contact shadow
    for x in range(16):
        if x in (3, 11):
            grid[29][x] = st[3]
            grid[30][x] = wd[1]
        elif x in (5, 6, 7):
            # Subtle asymmetric low snow-drift cushion along ground sill
            grid[29][x] = so[3] if x != 6 else cw[3]
            grid[30][x] = cw[3] if x == 6 else cw[2]
        elif x in (13, 14):
            grid[29][x] = so[3]
            grid[30][x] = cw[2]
        else:
            # Includes x=0 and x=15 -> identical!
            grid[29][x] = so[3]
            grid[30][x] = wd[1]
        grid[31][x] = pv[0]

    for y in range(32):
        if grid[y][15] != grid[y][0]:
            raise ValueError(f"bay-m seam mismatch at row {y}: {grid[y][15]} != {grid[y][0]}")

    return grid


def build_bay_parts(pal: LoadedPalette) -> tuple[Image.Image, Image.Image, Image.Image]:
    mid = _bay_mid_grid(pal)

    cv_m = Canvas(16, 32, pal)
    for y in range(32):
        for x in range(16):
            cv_m.set(x, y, mid[y][x])

    # Left bay (16x32): x=0 transparent, x=1..3 thick notched pine-log corner post, x=4..15 == mid
    cv_l = Canvas(16, 32, pal)
    for y in range(32):
        for x in range(4, 16):
            cv_l.set(x, y, mid[y][x])

    for y in range(32):
        if y in (0, 1):
            cv_l.set(1, y, cv_l.c("darkwood", 1))
            cv_l.set(2, y, cv_l.c("soil", 3))
            cv_l.set(3, y, cv_l.c("soil", 2))
        elif 2 <= y <= 12:
            # Thick rounded pine-log corner post with carved saddle notches at y=5, 9
            cv_l.set(1, y, cv_l.c("darkwood", 1))
            if y in (5, 9):
                cv_l.set(2, y, cv_l.c("steel", 3))  # forged iron post collar band
                cv_l.set(3, y, cv_l.c("steel", 2))
            else:
                cv_l.set(2, y, cv_l.c("cha", 6) if y % 4 != 0 else cv_l.c("cha", 5))
                cv_l.set(3, y, cv_l.c("soil", 4))
            if y not in (5, 9):
                cv_l.set(4, y, cv_l.c("darkwood", 1))  # 1px post shadow into stall interior
        elif 13 <= y <= 18:
            # Saddle-notched counter tenon joint into left pine corner log
            cv_l.set(1, y, cv_l.c("darkwood", 1))
            if y == 13:
                cv_l.set(2, y, cv_l.c("soil", 3))
                cv_l.set(3, y, cv_l.c("soil", 4))
            elif y in (14, 15):
                cv_l.set(2, y, cv_l.c("cha", 6))
                cv_l.set(3, y, cv_l.c("cha", 5))
            elif y in (16, 17):
                cv_l.set(2, y, cv_l.c("cha", 5))
                cv_l.set(3, y, cv_l.c("soil", 4))
            else:  # y == 18 front counter bevel
                cv_l.set(2, y, cv_l.c("yellow", 4))
                cv_l.set(3, y, cv_l.c("cha", 6))
        elif 19 <= y <= 28:
            # Crossed saddle-notch log ends at y=20..22, 24..25, 27..28!
            cv_l.set(1, y, cv_l.c("darkwood", 1))
            if y in (21, 24, 27):
                # Circular end-grain of interlocking saddle-notched horizontal logs
                cv_l.set(2, y, cv_l.c("yellow", 4))
                cv_l.set(3, y, cv_l.c("cha", 5))
            elif y in (22, 25, 28):
                cv_l.set(2, y, cv_l.c("cha", 5))
                cv_l.set(3, y, cv_l.c("soil", 3))
            else:
                cv_l.set(2, y, cv_l.c("soil", 3))
                cv_l.set(3, y, cv_l.c("soil", 2))
        elif y in (29, 30):
            # Snow banked against foot of left corner log post
            cv_l.set(1, y, cv_l.c("coolwhite", 2))
            cv_l.set(2, y, cv_l.c("white", 6) if y == 29 else cv_l.c("coolwhite", 4))
            cv_l.set(3, y, cv_l.c("white", 5) if y == 29 else cv_l.c("coolwhite", 3))
        else:  # y == 31 grounded contact shadow
            cv_l.set(1, y, cv_l.c("pavement", 0))
            cv_l.set(2, y, cv_l.c("steel", 1))
            cv_l.set(3, y, cv_l.c("pavement", 0))

    # Right bay (16x32): x=0..11 == mid, x=12..14 SE-shaded notched pine-log corner post, x=15 transparent
    cv_r = Canvas(16, 32, pal)
    for y in range(32):
        for x in range(0, 12):
            cv_r.set(x, y, mid[y][x])

    for y in range(32):
        if y in (0, 1):
            cv_r.set(12, y, cv_r.c("soil", 2))
            cv_r.set(13, y, cv_r.c("wood", 1))
            cv_r.set(14, y, cv_r.c("darkwood", 1))
        elif 2 <= y <= 12:
            if y in (5, 9):
                cv_r.set(12, y, cv_r.c("steel", 3))
                cv_r.set(13, y, cv_r.c("steel", 1))
            else:
                cv_r.set(12, y, cv_r.c("soil", 4) if y % 4 != 0 else cv_r.c("soil", 3))
                cv_r.set(13, y, cv_r.c("soil", 2))
            cv_r.set(14, y, cv_r.c("darkwood", 1))
        elif 13 <= y <= 18:
            if y == 13:
                cv_r.set(12, y, cv_r.c("soil", 3))
                cv_r.set(13, y, cv_r.c("soil", 2))
            elif y in (14, 15):
                cv_r.set(12, y, cv_r.c("cha", 5))
                cv_r.set(13, y, cv_r.c("soil", 3))
            elif y in (16, 17):
                cv_r.set(12, y, cv_r.c("soil", 4))
                cv_r.set(13, y, cv_r.c("soil", 3))
            else:  # y == 18
                cv_r.set(12, y, cv_r.c("cha", 6))
                cv_r.set(13, y, cv_r.c("soil", 4))
            cv_r.set(14, y, cv_r.c("darkwood", 1))
        elif 19 <= y <= 28:
            if y in (21, 24, 27):
                cv_r.set(12, y, cv_r.c("cha", 5))
                cv_r.set(13, y, cv_r.c("soil", 4))
            elif y in (22, 25, 28):
                cv_r.set(12, y, cv_r.c("soil", 3))
                cv_r.set(13, y, cv_r.c("soil", 2))
            else:
                cv_r.set(12, y, cv_r.c("soil", 2))
                cv_r.set(13, y, cv_r.c("wood", 1))
            cv_r.set(14, y, cv_r.c("darkwood", 1))
        elif y in (29, 30):
            cv_r.set(12, y, cv_r.c("coolwhite", 4) if y == 29 else cv_r.c("coolwhite", 2))
            cv_r.set(13, y, cv_r.c("coolwhite", 3) if y == 29 else cv_r.c("coolwhite", 2))
            cv_r.set(14, y, cv_r.c("rooftile", 1))
        else:  # y == 31
            cv_r.set(12, y, cv_r.c("pavement", 0))
            cv_r.set(13, y, cv_r.c("pavement", 0))
            cv_r.set(14, y, cv_r.c("pavement", 0))

    return cv_l.im, cv_m.im, cv_r.im


# =============================================================================
# 7-10. Transparent Upper Overlays (16x32)
#   Eave zone: y=1..8 | Counter zone: y=11..17 (keeps y=18 front counter lip clear)
#   Safe X bounds: ov-furs avoids left post (x>=4 in upper zone), ov-smith avoids
#   right post (x<=11 in upper zone), all keep x=0 and x=15 transparent and >=45% alpha=0.
# =============================================================================


def build_ov_furs(pal: LoadedPalette) -> Image.Image:
    """7. sn-stall2-ov-furs.png (16x32):
    Small antler display rack under eave (y=1..7) + folded thick winter pelts &
    patterned Nordic woolen bundles on counter (y=11..17).
    """
    cv = Canvas(16, 32, pal)

    # --- Eave Zone (y=1..7, x=5..13): Small Stag Antler Display Rack ---
    # Leather hanging cords from eave (y=1..2)
    cv.set(6, 1, cv.c("soil", 3))
    cv.set(12, 1, cv.c("soil", 3))
    # Branching pale ivory/bone stag antlers (x=5..13, y=2..5) + carved pine crest (x=8..10, y=3..5)
    cv.set(5, 2, cv.c("yellow", 5))
    cv.set(7, 2, cv.c("straw", 5))
    cv.set(11, 2, cv.c("straw", 5))
    cv.set(13, 2, cv.c("yellow", 4))

    cv.set(5, 3, cv.c("straw", 5))
    cv.set(6, 3, cv.c("yellow", 5))
    cv.set(7, 3, cv.c("straw", 4))
    cv.set(8, 3, cv.c("cha", 5))
    cv.set(9, 3, cv.c("cha", 6))
    cv.set(10, 3, cv.c("soil", 4))
    cv.set(11, 3, cv.c("straw", 4))
    cv.set(12, 3, cv.c("yellow", 4))
    cv.set(13, 3, cv.c("straw", 3))

    cv.set(6, 4, cv.c("straw", 4))
    cv.set(7, 4, cv.c("yellow", 5))
    cv.set(8, 4, cv.c("soil", 4))
    cv.set(9, 4, cv.c("straw", 5))  # skull boss / bone medallion center
    cv.set(10, 4, cv.c("soil", 3))
    cv.set(11, 4, cv.c("yellow", 4))
    cv.set(12, 4, cv.c("straw", 3))

    cv.set(8, 5, cv.c("soil", 3))
    cv.set(9, 5, cv.c("cha", 4))
    cv.set(10, 5, cv.c("soil", 2))
    # Hanging crimson wool hunter's ribbon & bone bead under rack (y=6..7)
    cv.set(7, 5, cv.c("maple", 4))
    cv.set(7, 6, cv.c("red", 4))
    cv.set(9, 6, cv.c("yellow", 5))
    cv.set(11, 5, cv.c("maple", 3))
    cv.set(11, 6, cv.c("maple", 4))

    # --- Counter Zone Left (x=4..9, y=11..17): Folded Thick Winter Pelts ---
    # Top pelt: plush silver-wolf winter fur with cream ruff (y=11..13)
    cv.hline(5, 8, 11, cv.c("cedar", 6))
    cv.set(9, 11, cv.c("straw", 5))

    cv.set(4, 12, cv.c("cedar", 6))
    cv.set(5, 12, cv.c("white", 5))
    cv.set(6, 12, cv.c("cedar", 5))
    cv.set(7, 12, cv.c("cedar", 4))
    cv.set(8, 12, cv.c("cedar", 5))
    cv.set(9, 12, cv.c("straw", 4))

    cv.set(4, 13, cv.c("cedar", 4))
    cv.set(5, 13, cv.c("cedar", 3))
    cv.set(6, 13, cv.c("soil", 3))   # leather binding strap across stack
    cv.set(7, 13, cv.c("cedar", 3))
    cv.set(8, 13, cv.c("cedar", 2))
    cv.set(9, 13, cv.c("cedar", 4))

    # Bottom pelt: thick brown bear / amber-fox fur pelt (y=14..16)
    cv.set(4, 14, cv.c("cha", 6))
    cv.set(5, 14, cv.c("cha", 5))
    cv.set(6, 14, cv.c("yellow", 5))  # brass buckle on strap
    cv.set(7, 14, cv.c("cha", 5))
    cv.set(8, 14, cv.c("soil", 4))
    cv.set(9, 14, cv.c("cha", 4))

    cv.set(4, 15, cv.c("cha", 5))
    cv.set(5, 15, cv.c("soil", 4))
    cv.set(6, 15, cv.c("soil", 3))
    cv.set(7, 15, cv.c("cha", 4))
    cv.set(8, 15, cv.c("soil", 3))
    cv.set(9, 15, cv.c("straw", 5))  # fluffy tail tuft

    cv.hline(4, 9, 16, cv.c("soil", 2))
    cv.set(4, 16, cv.c("soil", 3))
    cv.set(9, 16, cv.c("straw", 3))
    cv.hline(4, 9, 17, cv.c("darkwood", 1))

    # --- Counter Zone Right (x=10..14, y=12..17): Rolled Nordic Woolen Bundles ---
    # Upper crimson-and-cream woven wool roll (x=11..13, y=12..13)
    cv.set(11, 12, cv.c("red", 4))
    cv.set(12, 12, cv.c("yellow", 5))  # twine tie
    cv.set(13, 12, cv.c("maple", 4))
    cv.set(11, 13, cv.c("maple", 3))
    cv.set(12, 13, cv.c("cha", 6))
    cv.set(13, 13, cv.c("maple", 2))

    # Lower indigo-navy & teal wool blanket rolls (x=10..14, y=14..16)
    cv.set(10, 14, cv.c("navy", 5))
    cv.set(11, 14, cv.c("navy", 4))
    cv.set(12, 14, cv.c("yellow", 4))  # hemp twine band
    cv.set(13, 14, cv.c("teal", 4))
    cv.set(14, 14, cv.c("teal", 3))

    cv.set(10, 15, cv.c("navy", 4))
    cv.set(11, 15, cv.c("white", 5))   # spiral rolled blanket end-swirl
    cv.set(12, 15, cv.c("cha", 5))
    cv.set(13, 15, cv.c("teal", 3))
    cv.set(14, 15, cv.c("white", 4))

    cv.set(10, 16, cv.c("navy", 2))
    cv.set(11, 16, cv.c("navy", 3))
    cv.set(12, 16, cv.c("soil", 3))
    cv.set(13, 16, cv.c("teal", 2))
    cv.set(14, 16, cv.c("teal", 1))
    cv.hline(10, 14, 17, cv.c("darkwood", 1))

    return cv.im


def build_ov_stew(pal: LoadedPalette) -> Image.Image:
    """8. sn-stall2-ov-stew.png (16x32):
    Curling white winter steam + hanging dried herbs in eave zone (y=2..9),
    steaming cast-iron stew cauldron with angled wooden ladle + warm crusty bread
    loaves on counter (y=10..17).
    """
    cv = Canvas(16, 32, pal)

    # --- Eave Zone: Graceful Curling Winter Steam Plumes (x=3..6, y=4..9) + Dried Herbs (x=10..13, y=2..7) ---
    cv.set(5, 4, cv.c("coolwhite", 3))
    cv.set(4, 5, cv.c("coolwhite", 4))
    cv.set(6, 6, cv.c("coolwhite", 4))
    cv.set(4, 6, cv.c("white", 5))
    cv.set(5, 7, cv.c("white", 6))
    cv.set(3, 8, cv.c("coolwhite", 4))
    cv.set(4, 8, cv.c("white", 6))
    cv.set(5, 9, cv.c("white", 6))
    cv.set(6, 9, cv.c("coolwhite", 4))

    # Hanging bundle of dried boreal herbs & smoked sausage link under eave (x=10..13, y=2..7)
    cv.hline(10, 13, 2, cv.c("soil", 4))
    cv.set(10, 3, cv.c("yellow", 4))
    cv.set(11, 3, cv.c("moss", 4))
    cv.set(13, 3, cv.c("yellow", 4))

    cv.set(10, 4, cv.c("green", 3))
    cv.set(11, 4, cv.c("moss", 5))
    cv.set(13, 4, cv.c("aka", 4))

    cv.set(10, 5, cv.c("green", 2))
    cv.set(11, 5, cv.c("moss", 3))
    cv.set(13, 5, cv.c("aka", 5))

    cv.set(11, 6, cv.c("moss", 2))
    cv.set(13, 6, cv.c("aka", 3))

    # --- Counter Zone Left: Steaming Cast-Iron Stew Cauldron + Wooden Ladle (x=2..9, y=9..17) ---
    # Angled wooden ladle handle & bowl sticking out of cauldron rim (x=7..9, y=9..11)
    cv.set(9, 9, cv.c("cha", 7))
    cv.set(8, 10, cv.c("cha", 6))
    cv.set(7, 11, cv.c("cha", 5))

    # Cauldron iron rim & bubbling rich golden-amber venison stew (x=3..7, y=11..12)
    cv.set(3, 11, cv.c("steel", 4))
    cv.set(4, 11, cv.c("orange", 5))
    cv.set(5, 11, cv.c("yellow", 5))  # simmering root-veg / broth highlight
    cv.set(6, 11, cv.c("orange", 4))

    cv.set(2, 12, cv.c("steel", 5))   # left forged ring handle
    cv.set(3, 12, cv.c("orange", 5))
    cv.set(4, 12, cv.c("red", 4))     # hearty meat chunk
    cv.set(5, 12, cv.c("orange", 5))
    cv.set(6, 12, cv.c("orange", 3))
    cv.set(7, 12, cv.c("steel", 3))
    cv.set(8, 12, cv.c("kuro", 2))    # right forged ring handle

    # Round dark cast-iron cauldron belly (x=2..8, y=13..15)
    cv.set(2, 13, cv.c("steel", 4))
    cv.set(3, 13, cv.c("kuro", 5))    # NW metallic specular glint
    cv.set(4, 13, cv.c("kuro", 4))
    cv.set(5, 13, cv.c("kuro", 3))
    cv.set(6, 13, cv.c("kuro", 2))
    cv.set(7, 13, cv.c("kuro", 1))
    cv.set(8, 13, cv.c("kuro", 2))

    cv.set(2, 14, cv.c("kuro", 3))
    cv.set(3, 14, cv.c("kuro", 4))
    cv.set(4, 14, cv.c("kuro", 3))
    cv.set(5, 14, cv.c("kuro", 2))
    cv.set(6, 14, cv.c("kuro", 2))
    cv.set(7, 14, cv.c("kuro", 1))

    cv.set(3, 15, cv.c("kuro", 3))
    cv.set(4, 15, cv.c("kuro", 2))
    cv.set(5, 15, cv.c("kuro", 2))
    cv.set(6, 15, cv.c("kuro", 1))
    cv.set(7, 15, cv.c("kuro", 1))

    # Iron trivet feet with glowing coal bed underneath (y=16) & contact shadow (y=17)
    cv.set(3, 16, cv.c("kuro", 2))
    cv.set(4, 16, cv.c("orange", 4))
    cv.set(5, 16, cv.c("red", 4))
    cv.set(6, 16, cv.c("orange", 3))
    cv.set(7, 16, cv.c("kuro", 1))
    cv.hline(3, 7, 17, cv.c("darkwood", 1))

    # --- Counter Zone Right: Two Warm Crusty Bread Loaves on Pine Board (x=9..14, y=12..17) ---
    # Back round boule loaf (x=10..13, y=12..14)
    cv.set(11, 12, cv.c("yellow", 5))  # flour-dusted scored slash
    cv.set(12, 12, cv.c("cha", 7))
    cv.set(10, 13, cv.c("cha", 7))
    cv.set(11, 13, cv.c("cha", 6))
    cv.set(12, 13, cv.c("yellow", 4))
    cv.set(13, 13, cv.c("cha", 5))

    # Front crusty loaf overlapping slightly (x=9..13, y=14..16)
    cv.set(10, 14, cv.c("yellow", 5))
    cv.set(11, 14, cv.c("cha", 7))
    cv.set(12, 14, cv.c("cha", 6))
    cv.set(13, 14, cv.c("cha", 4))

    cv.set(9, 15, cv.c("cha", 6))
    cv.set(10, 15, cv.c("cha", 7))
    cv.set(11, 15, cv.c("cha", 5))
    cv.set(12, 15, cv.c("cha", 5))
    cv.set(13, 15, cv.c("soil", 4))
    cv.set(14, 15, cv.c("soil", 3))

    # Wooden cutting board rim (y=16) & contact shadow (y=17)
    cv.hline(9, 14, 16, cv.c("soil", 4))
    cv.set(9, 16, cv.c("cha", 5))
    cv.set(14, 16, cv.c("soil", 2))
    cv.hline(9, 14, 17, cv.c("darkwood", 1))

    return cv.im


def build_ov_mead(pal: LoadedPalette) -> Image.Image:
    """9. sn-stall2-ov-mead.png (16x32):
    Hanging warm amber lantern under eave (y=1..8) + iron-banded oak mead keg &
    pair of Nordic drinking horns on counter (y=11..17).
    """
    cv = Canvas(16, 32, pal)

    # --- Eave Zone (x=2..6, y=1..8): Hanging Warm Amber Iron Lantern ---
    cv.set(4, 1, cv.c("steel", 3))
    cv.set(4, 2, cv.c("kuro", 3))
    # Pointed iron lantern hood (y=3)
    cv.set(3, 3, cv.c("steel", 4))
    cv.set(4, 3, cv.c("steel", 5))
    cv.set(5, 3, cv.c("kuro", 2))
    # Glowing warm amber glass cage (y=4..6)
    cv.set(2, 4, cv.c("orange", 3))
    cv.set(3, 4, cv.c("yellow", 5))
    cv.set(4, 4, cv.c("orange", 5))
    cv.set(5, 4, cv.c("orange", 4))
    cv.set(6, 4, cv.c("kuro", 2))

    cv.set(2, 5, cv.c("orange", 4))
    cv.set(3, 5, cv.c("white", 6))    # bright candle flame core
    cv.set(4, 5, cv.c("yellow", 5))
    cv.set(5, 5, cv.c("orange", 5))
    cv.set(6, 5, cv.c("orange", 3))

    cv.set(2, 6, cv.c("orange", 2))
    cv.set(3, 6, cv.c("orange", 5))
    cv.set(4, 6, cv.c("orange", 4))
    cv.set(5, 6, cv.c("red", 4))
    cv.set(6, 6, cv.c("kuro", 2))
    # Iron lantern base & ring (y=7..8)
    cv.set(3, 7, cv.c("steel", 3))
    cv.set(4, 7, cv.c("kuro", 2))
    cv.set(5, 7, cv.c("kuro", 1))
    cv.set(4, 8, cv.c("orange", 3))   # warm glint on bottom finial

    # Small carved wooden honey-mead rune plaque under eave right (x=10..13, y=2..5)
    cv.set(11, 2, cv.c("soil", 3))
    cv.hline(10, 13, 3, cv.c("cha", 6))
    cv.set(10, 4, cv.c("cha", 5))
    cv.set(11, 4, cv.c("orange", 5))  # golden honeycomb emblem
    cv.set(12, 4, cv.c("yellow", 5))
    cv.set(13, 4, cv.c("soil", 4))
    cv.hline(10, 13, 5, cv.c("soil", 3))

    # --- Counter Zone Left: Iron-Banded Oak Mead Keg on Cradle (x=2..9, y=11..17) ---
    # Top curvature of horizontal oak barrel with 2 forged iron bands at x=4, 7 (y=11)
    cv.set(3, 11, cv.c("cha", 6))
    cv.set(4, 11, cv.c("steel", 5))
    cv.set(5, 11, cv.c("cha", 6))
    cv.set(6, 11, cv.c("cha", 5))
    cv.set(7, 11, cv.c("steel", 4))
    cv.set(8, 11, cv.c("cha", 5))

    # Upper sunlit oak staves + iron hoops (y=12..13)
    cv.set(2, 12, cv.c("cha", 5))
    cv.set(3, 12, cv.c("cha", 7))
    cv.set(4, 12, cv.c("steel", 5))
    cv.set(5, 12, cv.c("cha", 6))
    cv.set(6, 12, cv.c("cha", 6))
    cv.set(7, 12, cv.c("steel", 4))
    cv.set(8, 12, cv.c("cha", 4))
    cv.set(9, 12, cv.c("soil", 3))

    cv.set(2, 13, cv.c("cha", 5))
    cv.set(3, 13, cv.c("cha", 6))
    cv.set(4, 13, cv.c("steel", 4))
    cv.set(5, 13, cv.c("cha", 5))
    cv.set(6, 13, cv.c("cha", 5))
    cv.set(7, 13, cv.c("steel", 3))
    cv.set(8, 13, cv.c("soil", 4))
    cv.set(9, 13, cv.c("yellow", 5))  # brass spigot tap

    # Lower shaded oak staves + amber mead droplet at tap (y=14..15)
    cv.set(2, 14, cv.c("soil", 4))
    cv.set(3, 14, cv.c("cha", 4))
    cv.set(4, 14, cv.c("kuro", 3))
    cv.set(5, 14, cv.c("cha", 4))
    cv.set(6, 14, cv.c("soil", 4))
    cv.set(7, 14, cv.c("kuro", 2))
    cv.set(8, 14, cv.c("soil", 3))
    cv.set(9, 14, cv.c("orange", 5))  # golden mead drop under tap

    cv.set(3, 15, cv.c("soil", 3))
    cv.set(4, 15, cv.c("kuro", 2))
    cv.set(5, 15, cv.c("soil", 3))
    cv.set(6, 15, cv.c("soil", 2))
    cv.set(7, 15, cv.c("kuro", 1))
    cv.set(8, 15, cv.c("soil", 2))

    # Heavy dark timber keg chocks (y=16) & contact shadow (y=17)
    cv.set(3, 16, cv.c("wood", 3))
    cv.set(4, 16, cv.c("darkwood", 2))
    cv.set(7, 16, cv.c("wood", 2))
    cv.set(8, 16, cv.c("darkwood", 2))
    cv.hline(3, 8, 17, cv.c("darkwood", 1))

    # --- Counter Zone Right: Pair of Curved Nordic Drinking Horns (x=10..14, y=11..17) ---
    # Silver-rimmed horn mouths filled with frothy golden mead (y=11..13)
    cv.set(10, 11, cv.c("steel", 6))
    cv.set(11, 11, cv.c("orange", 5))
    cv.set(13, 12, cv.c("steel", 5))
    cv.set(14, 12, cv.c("orange", 5))

    cv.set(10, 12, cv.c("yellow", 5))
    cv.set(11, 12, cv.c("straw", 5))
    cv.set(10, 13, cv.c("yellow", 5))
    cv.set(11, 13, cv.c("straw", 4))
    cv.set(13, 13, cv.c("yellow", 5))
    cv.set(14, 13, cv.c("straw", 4))

    # Curved polished ox-horn bodies sweeping right to dark horn tips on iron stand (y=14..16)
    cv.set(10, 14, cv.c("kuro", 3))   # wrought-iron horn stand upright
    cv.set(11, 14, cv.c("yellow", 4))
    cv.set(12, 14, cv.c("straw", 4))
    cv.set(13, 14, cv.c("yellow", 4))
    cv.set(14, 14, cv.c("straw", 3))

    cv.set(10, 15, cv.c("kuro", 2))
    cv.set(11, 15, cv.c("kuro", 2))
    cv.set(12, 15, cv.c("soil", 4))   # curved horn tip 1
    cv.set(13, 15, cv.c("straw", 3))
    cv.set(14, 15, cv.c("soil", 3))   # curved horn tip 2

    cv.hline(10, 14, 16, cv.c("kuro", 2))
    cv.hline(10, 14, 17, cv.c("darkwood", 1))

    return cv.im


def build_ov_smith(pal: LoadedPalette) -> Image.Image:
    """10. sn-stall2-ov-smith.png (16x32):
    Carved bone charms & frost-iron hand-axe hanging under eave (y=2..8, x=2..10),
    forged frost-iron blades + riveted leather pouches on counter (y=11..17, x=1..11).
    """
    cv = Canvas(16, 32, pal)

    # --- Eave Zone (x=2..10, y=2..8): Carved Bone Charms & Hanging Frost-Iron Axe ---
    cv.hline(2, 10, 2, cv.c("soil", 4))
    cv.set(2, 2, cv.c("cha", 5))

    # Hanging carved bone rune charms & wolf-fang talismans (x=2..6, y=3..7)
    cv.set(3, 3, cv.c("maple", 4))    # crimson cord knot
    cv.set(5, 3, cv.c("maple", 3))

    cv.set(2, 4, cv.c("straw", 5))
    cv.set(3, 4, cv.c("yellow", 5))
    cv.set(5, 4, cv.c("straw", 5))
    cv.set(6, 4, cv.c("straw", 4))

    cv.set(3, 5, cv.c("straw", 5))
    cv.set(4, 5, cv.c("straw", 3))    # carved forked bone charm
    cv.set(5, 5, cv.c("blue", 4))     # etched frost-rune dot
    cv.set(6, 5, cv.c("straw", 4))

    cv.set(3, 6, cv.c("straw", 4))
    cv.set(5, 6, cv.c("yellow", 4))
    cv.set(3, 7, cv.c("white", 6))    # sharp bone fang tip

    # Hanging bearded frost-iron hand-axe (x=7..10, y=3..7; leaves x=11 clear of right post!)
    cv.set(8, 3, cv.c("cha", 6))      # ashwood axe haft top
    cv.set(7, 4, cv.c("glass", 6))    # frost-iron axe edge highlight
    cv.set(8, 4, cv.c("steel", 5))
    cv.set(9, 4, cv.c("cha", 5))

    cv.set(7, 5, cv.c("white", 6))    # razor frost-steel edge
    cv.set(8, 5, cv.c("glass", 5))
    cv.set(9, 5, cv.c("steel", 4))
    cv.set(10, 5, cv.c("cha", 5))

    cv.set(7, 6, cv.c("glass", 6))    # bearded lower axe bit
    cv.set(8, 6, cv.c("steel", 3))
    cv.set(10, 6, cv.c("cha", 4))
    cv.set(10, 7, cv.c("soil", 4))

    # --- Counter Zone Left (x=1..7, y=11..17): Forged Frost-Iron Blades on Crimson Cloth ---
    # Blade 1 (angled 3/4 Nordic frost-iron broadsword / seax, y=11..13)
    cv.set(1, 13, cv.c("yellow", 5))  # pommel
    cv.set(2, 13, cv.c("soil", 3))    # leather grip
    cv.set(3, 12, cv.c("cha", 6))     # crossguard top
    cv.set(3, 13, cv.c("yellow", 4))  # crossguard center
    cv.set(4, 12, cv.c("white", 6))   # gleaming frost-iron blade edge
    cv.set(5, 12, cv.c("glass", 6))
    cv.set(6, 11, cv.c("white", 6))   # angled sharp frost-steel point!
    cv.set(7, 11, cv.c("glass", 6))
    cv.set(4, 13, cv.c("steel", 4))
    cv.set(5, 13, cv.c("glass", 5))
    cv.set(6, 12, cv.c("steel", 4))

    # Dark crimson wool weapon display mat + Blade 2 (frost-iron dagger, y=14..16)
    cv.hline(2, 7, 14, cv.c("maple", 2))
    cv.set(2, 15, cv.c("soil", 4))    # dagger grip
    cv.set(3, 15, cv.c("yellow", 5))  # guard
    cv.set(4, 15, cv.c("white", 6))   # frost-iron dagger blade
    cv.set(5, 15, cv.c("glass", 6))
    cv.set(6, 15, cv.c("glass", 5))
    cv.set(7, 14, cv.c("white", 6))   # angled dagger tip

    cv.hline(2, 7, 16, cv.c("maple", 2))
    cv.set(2, 16, cv.c("maple", 3))
    cv.set(7, 16, cv.c("maple", 1))
    cv.hline(2, 7, 17, cv.c("darkwood", 1))

    # --- Counter Zone Right (x=8..11, y=12..17): Riveted Leather Pouches & Bone Charm ---
    # Cinched tall leather pouch (x=8..10, y=12..16) with bright steel/brass rivets
    cv.set(9, 12, cv.c("cha", 6))     # gathered leather neck
    cv.set(8, 13, cv.c("soil", 4))
    cv.set(9, 13, cv.c("yellow", 5))  # drawstring clasp
    cv.set(10, 13, cv.c("soil", 3))

    cv.set(8, 14, cv.c("cha", 5))
    cv.set(9, 14, cv.c("steel", 6))   # bright steel rivet
    cv.set(10, 14, cv.c("soil", 4))

    cv.set(8, 15, cv.c("soil", 4))
    cv.set(9, 15, cv.c("soil", 3))
    cv.set(10, 15, cv.c("steel", 5))  # second steel rivet

    # Carved bone rune token resting beside pouch (x=11, y=14..15)
    cv.set(11, 14, cv.c("straw", 5))
    cv.set(11, 15, cv.c("yellow", 4))

    cv.hline(8, 11, 16, cv.c("soil", 2))
    cv.set(8, 16, cv.c("soil", 3))
    cv.hline(8, 11, 17, cv.c("darkwood", 1))

    return cv.im


# =============================================================================
# 11. Lower Courtyard Snap (32x32): sn-stall2-seat-hearth.png
#     Snow-dusted heavy pine log bench + glowing iron ember brazier bowl +
#     grounded contact shadow
# =============================================================================


def build_seat_hearth(pal: LoadedPalette) -> Image.Image:
    cv = Canvas(32, 32, pal)

    # -------------------------------------------------------------------------
    # 1. Grounded Contact Shadow under Heavy Pine Log Bench (y=14..17, x=3..28)
    # -------------------------------------------------------------------------
    cv.rect(4, 15, 27, 17, cv.c("pavement", 0))
    cv.hline(3, 28, 16, cv.c("asphalt", 1))

    # -------------------------------------------------------------------------
    # 2. Snow-Dusted Heavy Split-Pine Log Bench (x=3..28, y=5..16)
    # -------------------------------------------------------------------------
    # y=5..6: Thick white snow caps settled on left & right log shoulders and back edge
    cv.hline(4, 9, 5, cv.c("white", 6))
    cv.set(4, 5, cv.c("coolwhite", 4))
    cv.hline(10, 21, 5, cv.c("soil", 4))
    cv.hline(11, 14, 5, cv.c("coolwhite", 4))  # light snow dusting along back edge
    cv.hline(22, 27, 5, cv.c("white", 6))
    cv.set(27, 5, cv.c("coolwhite", 3))

    # Left & Right rough bark / end-grain log cheeks (x=3..4 and x=27..28, y=6..12)
    for y in range(6, 13):
        if y <= 8:
            cv.set(3, y, cv.c("coolwhite", 4) if y == 6 else cv.c("coolwhite", 3))
            cv.set(4, y, cv.c("white", 6) if y == 6 else cv.c("white", 5))
            cv.set(27, y, cv.c("white", 5) if y == 6 else cv.c("coolwhite", 4))
            cv.set(28, y, cv.c("coolwhite", 3) if y == 6 else cv.c("coolwhite", 2))
        else:
            cv.set(3, y, cv.c("soil", 3) if y < 12 else cv.c("darkwood", 2))
            cv.set(4, y, cv.c("cha", 5) if y < 11 else cv.c("soil", 3))
            cv.set(27, y, cv.c("soil", 3) if y < 11 else cv.c("soil", 2))
            cv.set(28, y, cv.c("soil", 2) if y < 12 else cv.c("darkwood", 1))

    # Broad 3/4 planed pine half-log seat plane (x=5..26, y=6..10)
    for y in range(6, 11):
        for x in range(5, 27):
            # Left & right snow drift tapering onto bench ends
            if (x <= 8 and y <= 7) or (x >= 23 and y <= 7):
                col = cv.c("white", 5) if y == 6 else cv.c("coolwhite", 3)
            elif (x == 9 and y == 6) or (x == 22 and y == 6):
                col = cv.c("coolwhite", 4)
            else:
                # Warm golden-pine heartwood plank with subtle horizontal grain
                if y == 6:
                    col = cv.c("cha", 7) if x % 5 != 0 else cv.c("cha", 6)
                elif y in (7, 8):
                    col = cv.c("cha", 6) if (x + y) % 6 != 0 else cv.c("cha", 5)
                elif y == 9:
                    col = cv.c("cha", 5) if x % 4 != 0 else cv.c("soil", 4)
                else:
                    col = cv.c("cha", 6) if x < 20 else cv.c("cha", 5)
            cv.set(x, y, col)

    # Cozy winter fur pelt thrown across center-left of bench seat (x=11..19, y=6..12)
    cv.hline(12, 18, 6, cv.c("straw", 5))
    for y in range(7, 11):
        for x in range(11, 20):
            if x in (11, 19):
                cv.set(x, y, cv.c("cedar", 4))
            elif (x + y) % 3 == 0:
                cv.set(x, y, cv.c("yellow", 4))
            else:
                cv.set(x, y, cv.c("straw", 5) if y <= 8 else cv.c("straw", 4))
    # Pelt front overhang tuft (y=11..12)
    cv.hline(12, 18, 11, cv.c("straw", 4))
    cv.hline(13, 17, 12, cv.c("cedar", 3))

    # Rounded bark front thickness of heavy pine log bench (y=11..13)
    for x in range(5, 27):
        if not (12 <= x <= 18):
            cv.set(x, 11, cv.c("cha", 4) if x < 22 else cv.c("soil", 3))
        if not (13 <= x <= 17):
            cv.set(x, 12, cv.c("soil", 3) if x < 22 else cv.c("soil", 2))
        cv.set(x, 13, cv.c("soil", 2) if x not in (14, 15, 16) else cv.c("darkwood", 2))

    # Heavy notched log trestle legs on left (x=5..8) and right (x=23..26) at y=13..16
    for y in (13, 14, 15):
        cv.set(5, y, cv.c("cha", 5) if y == 13 else cv.c("soil", 4))
        cv.set(6, y, cv.c("soil", 4) if y < 15 else cv.c("coolwhite", 4))  # snow at foot
        cv.set(7, y, cv.c("soil", 3) if y < 15 else cv.c("coolwhite", 3))
        cv.set(8, y, cv.c("darkwood", 2))

        cv.set(23, y, cv.c("soil", 3))
        cv.set(24, y, cv.c("soil", 3) if y < 15 else cv.c("coolwhite", 3))
        cv.set(25, y, cv.c("soil", 2) if y < 15 else cv.c("coolwhite", 2))
        cv.set(26, y, cv.c("darkwood", 1))

    # -------------------------------------------------------------------------
    # 3. Grounded Contact Shadow & Stone/Snow Base Ring under Brazier (y=25..30)
    # -------------------------------------------------------------------------
    cv.rect(9, 27, 22, 29, cv.c("pavement", 0))
    cv.hline(8, 23, 28, cv.c("asphalt", 1))
    cv.hline(10, 21, 30, cv.c("pavement", 0))
    # Subtle snow & frost-stone hearth pad rim around brazier feet (y=26..29)
    cv.set(8, 27, cv.c("coolwhite", 3))
    cv.set(9, 26, cv.c("stone", 3))
    cv.set(22, 26, cv.c("stone", 2))
    cv.set(23, 27, cv.c("coolwhite", 2))

    # -------------------------------------------------------------------------
    # 4. Glowing Iron Ember Brazier Bowl (x=8..23, y=16..29)
    # -------------------------------------------------------------------------
    # Lively warm ember sparks & small flame licks rising above coal bed (y=16..18)
    cv.set(15, 16, cv.c("orange", 5))
    cv.set(13, 17, cv.c("orange", 4))
    cv.set(15, 17, cv.c("yellow", 5))
    cv.set(16, 17, cv.c("orange", 5))
    cv.set(18, 17, cv.c("red", 4))

    # Upper/back forged-iron brazier rim (y=18, x=11..20)
    cv.hline(11, 20, 18, cv.c("steel", 4))
    cv.set(12, 18, cv.c("steel", 5))
    cv.set(15, 18, cv.c("yellow", 5))  # flame tongue crossing back rim
    cv.set(16, 18, cv.c("orange", 5))

    # 3/4 elliptical glowing coal & ember bed inside wide iron bowl (y=19..22, x=9..22)
    # y=19
    cv.set(9, 19, cv.c("steel", 5))
    cv.set(10, 19, cv.c("steel", 4))
    cv.set(11, 19, cv.c("red", 3))
    cv.set(12, 19, cv.c("orange", 4))
    cv.set(13, 19, cv.c("orange", 5))
    cv.set(14, 19, cv.c("yellow", 5))
    cv.set(15, 19, cv.c("white", 6))   # white-hot heart of ember bed
    cv.set(16, 19, cv.c("yellow", 5))
    cv.set(17, 19, cv.c("orange", 5))
    cv.set(18, 19, cv.c("red", 4))
    cv.set(19, 19, cv.c("orange", 4))
    cv.set(20, 19, cv.c("red", 2))
    cv.set(21, 19, cv.c("steel", 3))
    cv.set(22, 19, cv.c("kuro", 2))

    # y=20 (with forged iron side carry-rings at x=8 and x=23)
    cv.set(8, 20, cv.c("steel", 5))
    cv.set(9, 20, cv.c("steel", 4))
    cv.set(10, 20, cv.c("red", 4))
    cv.set(11, 20, cv.c("orange", 5))
    cv.set(12, 20, cv.c("yellow", 5))
    cv.set(13, 20, cv.c("red", 3))     # dark charred pine coal contrast chunk
    cv.set(14, 20, cv.c("orange", 5))
    cv.set(15, 20, cv.c("yellow", 5))
    cv.set(16, 20, cv.c("orange", 5))
    cv.set(17, 20, cv.c("red", 3))     # coal chunk
    cv.set(18, 20, cv.c("orange", 5))
    cv.set(19, 20, cv.c("orange", 4))
    cv.set(20, 20, cv.c("red", 3))
    cv.set(21, 20, cv.c("red", 2))
    cv.set(22, 20, cv.c("steel", 3))
    cv.set(23, 20, cv.c("kuro", 2))

    # y=21
    cv.set(8, 21, cv.c("steel", 3))
    cv.set(9, 21, cv.c("steel", 5))
    cv.set(10, 21, cv.c("orange", 4))
    cv.set(11, 21, cv.c("red", 4))
    cv.set(12, 21, cv.c("orange", 5))
    cv.set(13, 21, cv.c("orange", 4))
    cv.set(14, 21, cv.c("yellow", 5))
    cv.set(15, 21, cv.c("orange", 5))
    cv.set(16, 21, cv.c("red", 4))
    cv.set(17, 21, cv.c("orange", 4))
    cv.set(18, 21, cv.c("red", 4))
    cv.set(19, 21, cv.c("red", 3))
    cv.set(20, 21, cv.c("orange", 3))
    cv.set(21, 21, cv.c("kuro", 3))
    cv.set(22, 21, cv.c("kuro", 2))
    cv.set(23, 21, cv.c("kuro", 1))

    # y=22: Solid curved forged-iron front lip of brazier bowl with bright steel rivets
    front_rim_22 = [
        (9, ("steel", 4)),
        (10, ("steel", 5)),
        (11, ("steel", 6)),  # rivet
        (12, ("steel", 4)),
        (13, ("steel", 5)),
        (14, ("steel", 6)),  # rivet
        (15, ("steel", 4)),
        (16, ("steel", 4)),
        (17, ("steel", 5)),  # rivet
        (18, ("steel", 3)),
        (19, ("steel", 3)),
        (20, ("steel", 4)),  # rivet
        (21, ("kuro", 3)),
        (22, ("kuro", 2)),
    ]
    for x, (r, i) in front_rim_22:
        cv.set(x, 22, cv.c(r, i))

    # y=23..25: Heavy rounded cast-iron brazier belly
    for x in range(10, 22):
        if x <= 12:
            cv.set(x, 23, cv.c("steel", 4))
        elif x <= 17:
            cv.set(x, 23, cv.c("kuro", 3))
        else:
            cv.set(x, 23, cv.c("kuro", 2))

    for x in range(11, 21):
        if x in (14, 17):
            cv.set(x, 24, cv.c("orange", 3))  # subtle lower ember vent glow
        elif x <= 13:
            cv.set(x, 24, cv.c("kuro", 4))
        elif x <= 17:
            cv.set(x, 24, cv.c("kuro", 3))
        else:
            cv.set(x, 24, cv.c("kuro", 2))

    for x in range(12, 20):
        cv.set(x, 25, cv.c("kuro", 2) if x < 17 else cv.c("kuro", 1))

    # y=25..28: Three sturdy splayed wrought-iron tripod legs + stretcher ring
    # Left leg (x=10..11, y=25..28)
    cv.set(11, 25, cv.c("steel", 4))
    cv.set(10, 26, cv.c("steel", 4))
    cv.set(11, 26, cv.c("kuro", 2))
    cv.set(10, 27, cv.c("steel", 3))
    cv.set(11, 27, cv.c("kuro", 1))
    cv.set(10, 28, cv.c("kuro", 2))

    # Center front leg (x=15..16, y=26..29)
    cv.set(15, 26, cv.c("steel", 4))
    cv.set(16, 26, cv.c("kuro", 2))
    cv.set(15, 27, cv.c("steel", 3))
    cv.set(16, 27, cv.c("kuro", 2))
    cv.set(15, 28, cv.c("kuro", 2))
    cv.set(16, 28, cv.c("kuro", 1))

    # Right leg (x=20..21, y=25..28)
    cv.set(20, 25, cv.c("kuro", 3))
    cv.set(20, 26, cv.c("kuro", 3))
    cv.set(21, 26, cv.c("kuro", 2))
    cv.set(20, 27, cv.c("kuro", 2))
    cv.set(21, 27, cv.c("kuro", 1))
    cv.set(21, 28, cv.c("kuro", 1))

    # Warm amber ember reflection on hearth pad directly beneath bowl (x=13..18, y=27)
    cv.set(13, 27, cv.c("soil", 3))
    cv.set(14, 27, cv.c("orange", 2))
    cv.set(17, 27, cv.c("orange", 2))
    cv.set(18, 27, cv.c("soil", 2))

    return cv.im


# =============================================================================
# Mechanical Verification Gates (raise ValueError on any failure)
# =============================================================================


def verify_seams_and_overlays(
    roof_l: Image.Image,
    roof_m: Image.Image,
    roof_r: Image.Image,
    bay_l: Image.Image,
    bay_m: Image.Image,
    bay_r: Image.Image,
    overlays: list[tuple[str, Image.Image]],
) -> dict[str, float | int]:
    rl = np.asarray(roof_l)
    rm = np.asarray(roof_m)
    rr = np.asarray(roof_r)
    bl = np.asarray(bay_l)
    bm = np.asarray(bay_m)
    br = np.asarray(bay_r)

    seam_pairs = [
        ("roof-m[15]==roof-m[0]", rm[:, 15, :], rm[:, 0, :]),
        ("roof-l[15]==roof-m[0]", rl[:, 15, :], rm[:, 0, :]),
        ("roof-r[0]==roof-m[15]", rr[:, 0, :], rm[:, 15, :]),
        ("bay-m[15]==bay-m[0]", bm[:, 15, :], bm[:, 0, :]),
        ("bay-l[15]==bay-m[0]", bl[:, 15, :], bm[:, 0, :]),
        ("bay-r[0]==bay-m[15]", br[:, 0, :], bm[:, 15, :]),
    ]
    total_seam_diffs = 0
    for label, col_a, col_b in seam_pairs:
        diff_rows = int((col_a != col_b).any(axis=1).sum())
        total_seam_diffs += diff_rows
        print(f"  seam {label:<24} diffRows={diff_rows}")
        if diff_rows != 0:
            raise ValueError(f"Seam continuity check failed for {label}: diffRows={diff_rows}")

    v_pairs = [
        ("roof-l[y=15]->bay-l[y=0]", rl[15, :, 3], bl[0, :, 3]),
        ("roof-m[y=15]->bay-m[y=0]", rm[15, :, 3], bm[0, :, 3]),
        ("roof-r[y=15]->bay-r[y=0]", rr[15, :, 3], br[0, :, 3]),
    ]
    total_v_diffs = 0
    for label, top_a, bot_a in v_pairs:
        v_diff = int(((top_a == 255) != (bot_a == 255)).sum())
        total_v_diffs += v_diff
        print(f"  vjoin {label:<23} alphaDiffs={v_diff}")
        if v_diff != 0:
            raise ValueError(f"Vertical alpha continuity failed for {label}: alphaDiffs={v_diff}")

    min_trans_pct = 100.0
    for fname, im in overlays:
        if im.size != (16, 32):
            raise ValueError(f"{fname}: expected (16, 32), got {im.size}")
        arr = np.asarray(im)
        alpha = arr[:, :, 3]
        total_px = 16 * 32
        trans_px = int((alpha == 0).sum())
        trans_pct = 100.0 * trans_px / total_px
        min_trans_pct = min(min_trans_pct, trans_pct)
        if trans_pct < 45.0:
            raise ValueError(f"{fname}: transparent ratio {trans_pct:.1f}% < 45.0%")

        # Verify x=0 and x=15 margins are transparent and y=18..31 stay clean of counter-lip occlusion
        if int(alpha[:, 0].sum()) != 0 or int(alpha[:, 15].sum()) != 0:
            raise ValueError(f"{fname}: side margin x=0 or x=15 has opaque pixels")
        if int(alpha[0, :].sum()) != 0:
            raise ValueError(f"{fname}: top row y=0 must remain transparent")
        if int(alpha[18:, :].sum()) != 0:
            raise ValueError(f"{fname}: rows y>=18 must stay transparent so fur counter lip stays crisp")

        eave_px = int((alpha[1:9, :] == 255).sum())
        counter_px = int((alpha[9:18, :] == 255).sum())
        print(
            f"  overlay {fname:<24} transparent={trans_pct:5.1f}% "
            f"(eave_px={eave_px:2d}, counter_px={counter_px:2d})"
        )

    return {
        "seamDiffs": total_seam_diffs,
        "verticalAlphaDiffs": total_v_diffs,
        "minOverlayTransparentPct": round(min_trans_pct, 1),
    }


def build_preview_4x(
    roof_l: Image.Image,
    roof_m: Image.Image,
    roof_r: Image.Image,
    bay_l: Image.Image,
    bay_m: Image.Image,
    bay_r: Image.Image,
    overlays: list[tuple[str, Image.Image]],
    seat_hearth: Image.Image,
    out_path: Path,
) -> None:
    """Build 4x nearest-neighbor composite showing:
      - Top-Left: 4x3 assembled stall (64x48) with all 4 overlays composited
      - Top-Right: 32x32 snow-dusted pine bench + glowing ember brazier on dark neutral ground
      - Bottom: 4 raw transparent overlays + raw 64x48 base stall on 2-tone checker
    """
    w, h = 156, 108
    canvas = Image.new("RGBA", (w, h), DARK_GROUND_BG)
    draw = ImageDraw.Draw(canvas)

    # 1) Top-Left (6, 6): 4x3 assembled stall (64x48) with all 4 overlays
    roof_tiles = [roof_l, roof_m, roof_m, roof_r]
    bay_tiles = [bay_l, bay_m, bay_m, bay_r]
    for col, rtile in enumerate(roof_tiles):
        canvas.alpha_composite(rtile, (6 + col * 16, 6))
    for col, btile in enumerate(bay_tiles):
        canvas.alpha_composite(btile, (6 + col * 16, 22))
        canvas.alpha_composite(overlays[col][1], (6 + col * 16, 22))

    # 2) Top-Center/Right (78, 20): 32x32 hearth bench in courtyard beside stall
    canvas.alpha_composite(seat_hearth, (78, 20))
    # Second hearth bench placed directly in front-right context at (116, 20) on checker box
    for y in range(20, 52):
        for x in range(116, 148):
            canvas.putpixel((x, y), CHECKER_A if ((x // 2 + y // 2) % 2 == 0) else CHECKER_B)
    canvas.alpha_composite(seat_hearth, (116, 20))

    # Divider rule at y=57
    draw.line([(0, 57), (w - 1, 57)], fill=(64, 72, 86, 255))

    # 3) Bottom Strip (y=58..107): 2-tone dark neutral checker showing raw overlays + bare 4x3 stall
    for y in range(58, h):
        for x in range(0, w):
            canvas.putpixel((x, y), CHECKER_A if ((x // 2 + y // 2) % 2 == 0) else CHECKER_B)

    for idx, (_, ov_im) in enumerate(overlays):
        ox = 6 + idx * 19
        canvas.alpha_composite(ov_im, (ox, 66))

    # Bare 4x3 assembled structural stall at (86, 59) to verify clean base seams without overlays
    for col, rtile in enumerate(roof_tiles):
        canvas.alpha_composite(rtile, (86 + col * 16, 59))
    for col, btile in enumerate(bay_tiles):
        canvas.alpha_composite(btile, (86 + col * 16, 75))

    up4 = canvas.resize((w * 4, h * 4), resample=Image.Resampling.NEAREST)
    up4.save(out_path)


def main() -> None:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    pal = load_palette(PALETTE_PATH)

    roof_l, roof_m, roof_r = build_roof_parts(pal)
    bay_l, bay_m, bay_r = build_bay_parts(pal)
    overlays: list[tuple[str, Image.Image]] = [
        ("sn-stall2-ov-furs.png", build_ov_furs(pal)),
        ("sn-stall2-ov-stew.png", build_ov_stew(pal)),
        ("sn-stall2-ov-mead.png", build_ov_mead(pal)),
        ("sn-stall2-ov-smith.png", build_ov_smith(pal)),
    ]
    seat_hearth = build_seat_hearth(pal)

    all_parts: list[tuple[str, Image.Image]] = [
        ("sn-stall2-roof-l.png", roof_l),
        ("sn-stall2-roof-m.png", roof_m),
        ("sn-stall2-roof-r.png", roof_r),
        ("sn-stall2-bay-l.png", bay_l),
        ("sn-stall2-bay-m.png", bay_m),
        ("sn-stall2-bay-r.png", bay_r),
        *overlays,
        ("sn-stall2-seat-hearth.png", seat_hearth),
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
            f"  {fname:<27} {rep.width:2d}x{rep.height:<2d} "
            f"ok={str(rep.ok):<5} opaque={rep.opaque_pixels:3d}/{total_px:<4d} "
            f"trans={trans_pct:5.1f}% uniq={rep.unique_colors:2d} "
            f"pv={rep.palette_violations} av={rep.alpha_violations} "
            f"pure_black={rep.pure_black_pixels} dark0={rep.interior_dark0_ratio:.3f} sha={sha}"
        )
        if (
            not rep.ok
            or rep.palette_violations != 0
            or rep.alpha_violations != 0
            or rep.pure_black_pixels != 0
        ):
            raise ValueError(f"Mechanical gate failed on {fname}: {rep.errors}")

    metrics = verify_seams_and_overlays(roof_l, roof_m, roof_r, bay_l, bay_m, bay_r, overlays)

    preview_path = OUT_DIR / "preview_4x.png"
    build_preview_4x(
        roof_l, roof_m, roof_r, bay_l, bay_m, bay_r, overlays, seat_hearth, preview_path
    )
    print(f"Saved 4x preview: {preview_path} (624x432) | metrics={metrics}")


if __name__ == "__main__":
    main()
