#!/usr/bin/env python3
"""Generate complete 11-part 2-Layer Modular Stall Kit for `joseon_baram` (`jb_stall2`).

Outputs inside:
  /home/main/.t3/userdata/providers/antigravity/c2f81f53ebc571a1548f5de3c4176babc8991bdc76a0c9cb8ddf2b88dc91684f/antigravity-acp/brain/2045a1d0-069e-4da2-a5f4-5f88af2eb9f0/scratch/wave2d_draw/jb_stall2/
    parts/jb-stall2-roof-l.png         (16x16)
    parts/jb-stall2-roof-m.png         (16x16)
    parts/jb-stall2-roof-r.png         (16x16)
    parts/jb-stall2-bay-l.png          (16x32)
    parts/jb-stall2-bay-m.png          (16x32)
    parts/jb-stall2-bay-r.png          (16x32)
    parts/jb-stall2-ov-pots.png        (16x32)
    parts/jb-stall2-ov-cloth.png       (16x32)
    parts/jb-stall2-ov-fish.png        (16x32)
    parts/jb-stall2-ov-gookbap.png     (16x32)
    parts/jb-stall2-seat-pyeongsang.png (32x32)
    preview_4x.png                     (4x nearest-neighbor composite preview)

Strict rules enforced:
  - Locked palette: `sengoku-edo.json` loaded via `building_gen.palette.load_palette`
  - Every PNG verified via `verify_part_image(path, pal)` -> ok=True, pv=0, av=0, pure_black=0
  - Exact horizontal & vertical seam continuity across roof and bay modules
  - Overlays >= 45% transparent, aligned cleanly to eave (y=0..8) and counter (y=11..18)
  - Raises ValueError on any verification failure
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-ebddb79b-1cf492a9db981dab")
sys.path.insert(0, str(REPO_ROOT / "harness" / "building-gen"))

from building_gen.palette import LoadedPalette, load_palette, pixel_sha256, verify_part_image  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness" / "building-gen" / "palettes" / "sengoku-edo.json"
OUT_DIR = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "c2f81f53ebc571a1548f5de3c4176babc8991bdc76a0c9cb8ddf2b88dc91684f/"
    "antigravity-acp/brain/2045a1d0-069e-4da2-a5f4-5f88af2eb9f0/"
    "scratch/wave2d_draw/jb_stall2"
)
PARTS_DIR = OUT_DIR / "parts"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)
GROUND_BG: RGBA = (52, 46, 41, 255)
CHECKER_A: RGBA = (42, 38, 35, 255)
CHECKER_B: RGBA = (50, 45, 41, 255)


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
# 1. ROOF MODULES: jb-stall2-roof-{l,m,r}.png (16x16)
#    Golden-ochre woven rice-straw thatch (`choga`) with 0-degree horizontal
#    braided ridge (`yongmareum`) & exposed round pine rafter tips (`seokkarae`)
# =============================================================================

def _roof_mid_grid(pal: LoadedPalette) -> list[list[RGBA]]:
    """Build 16x16 RGBA grid for `jb-stall2-roof-m` with `col[15] == col[0]`."""
    R = pal.ramps
    dw = [rgba(c) for c in R["darkwood"]]
    soil = [rgba(c) for c in R["soil"]]
    earth = [rgba(c) for c in R["earth"]]
    cha = [rgba(c) for c in R["cha"]]
    yel = [rgba(c) for c in R["yellow"]]
    fw = [rgba(c) for c in R["floorwood"]]

    grid: list[list[RGBA]] = [[TRANSPARENT for _ in range(16)] for _ in range(16)]

    # y=0..1: transparent sky margin above 0-degree horizontal braided straw ridge
    # y=2: crisp dark warm straw/earth crest outline along horizontal yongmareum ridge
    for x in range(16):
        grid[2][x] = dw[2] if x in (3, 7, 11) else soil[1]

    # y=3..4: 0-degree horizontal braided rice-straw ridge cap (yongmareum)
    # Braided herringbone straw highlights + tie-down rope knots at x in {3, 7, 11}
    # Notice x=15 and x=0 are both interior braid segments with identical color!
    for x in range(16):
        if x in (3, 7, 11):
            grid[3][x] = cha[6]
            grid[4][x] = soil[2]
        elif x in (4, 8, 12):
            grid[3][x] = yel[5]
            grid[4][x] = cha[7]
        elif x in (1, 5, 9, 13):
            grid[3][x] = yel[4]
            grid[4][x] = yel[3]
        else:  # includes x=0, 2, 6, 10, 14, 15 -> x=15 and x=0 match!
            grid[3][x] = cha[7]
            grid[4][x] = cha[5]

    # y=5..6: upper sunlit choga straw thatch course (ieong)
    # Bundled vertical golden straw culms with crevices at x in {2, 6, 10, 14}
    for x in range(16):
        if x in (2, 6, 10, 14):
            grid[5][x] = soil[2]
            grid[6][x] = cha[4]
        elif x in (3, 7, 11):
            grid[5][x] = yel[5]
            grid[6][x] = yel[4]
        elif x in (4, 8, 12):
            grid[5][x] = cha[7]
            grid[6][x] = cha[6]
        else:  # includes x=0, 1, 5, 9, 13, 15 -> x=15 and x=0 match!
            grid[5][x] = yel[4]
            grid[6][x] = cha[6]

    # y=7: horizontal twisted straw hold-down rope (saekkijul / gosat) across thatch slope
    for x in range(16):
        if x in (3, 7, 11):
            grid[7][x] = soil[2]
        elif x in (4, 8, 12):
            grid[7][x] = yel[5]
        elif x in (1, 5, 9, 13):
            grid[7][x] = cha[6]
        else:  # x in {0, 2, 6, 10, 14, 15}
            grid[7][x] = yel[3]

    # y=8..10: thick middle-lower woven rice-straw thatch bundles (staggered crevices at {4, 8, 12} & fine streaks {2, 6, 10, 14})
    for x in range(16):
        if x in (4, 8, 12):
            grid[8][x] = cha[4]
            grid[9][x] = soil[2]
            grid[10][x] = soil[2]
        elif x in (5, 9, 13):
            grid[8][x] = yel[4]
            grid[9][x] = cha[7]
            grid[10][x] = cha[6]
        elif x in (2, 6, 10, 14):
            grid[8][x] = cha[5]
            grid[9][x] = earth[2]
            grid[10][x] = cha[4]
        else:  # includes x=0, 1, 3, 7, 11, 15 -> x=15 and x=0 match!
            grid[8][x] = cha[6]
            grid[9][x] = yel[3]
            grid[10][x] = cha[5]

    # y=11..12: plump trimmed straw-thatch eave roll & bristly cut-straw end fringe
    for x in range(16):
        if x in (2, 6, 10, 14):
            grid[11][x] = cha[4]
            grid[12][x] = soil[2]
        elif x in (3, 7, 11):
            grid[11][x] = cha[6]
            grid[12][x] = yel[4]
        elif x in (4, 8, 12):
            grid[11][x] = soil[2]
            grid[12][x] = cha[3]
        else:  # includes x=0, 1, 5, 9, 13, 15
            grid[11][x] = cha[5]
            grid[12][x] = cha[6]

    # y=13..14: exposed round weathered pine rafter ends (seokkarae) under the thatch eave
    # 2px rafters at (1,2), (5,6), (9,10), (13,14); 2px deep eave shadow pockets at (3,4), (7,8), (11,12), (15,0)
    rafter_l = {1, 5, 9, 13}
    rafter_r = {2, 6, 10, 14}
    for x in range(16):
        if x in rafter_l:
            grid[13][x] = fw[4]
            grid[14][x] = soil[4]
        elif x in rafter_r:
            grid[13][x] = soil[4]
            grid[14][x] = soil[2]
        else:  # 2px shadow pockets including x=15 and x=0!
            grid[13][x] = dw[2]
            grid[14][x] = dw[1]

    # y=15: continuous weathered pine eave lintel beam (dori) meeting bay[y=0]
    for x in range(16):
        if x in rafter_l or x in rafter_r:
            grid[15][x] = soil[2]
        else:
            grid[15][x] = dw[2]

    for y in range(16):
        if grid[y][15] != grid[y][0]:
            raise ValueError(f"roof-m seam mismatch at row {y}: {grid[y][15]} != {grid[y][0]}")

    return grid


def build_roof_parts(pal: LoadedPalette) -> tuple[Image.Image, Image.Image, Image.Image]:
    R = pal.ramps
    dw = [rgba(c) for c in R["darkwood"]]
    soil = [rgba(c) for c in R["soil"]]
    earth = [rgba(c) for c in R["earth"]]
    cha = [rgba(c) for c in R["cha"]]
    yel = [rgba(c) for c in R["yellow"]]
    fw = [rgba(c) for c in R["floorwood"]]
    wd = [rgba(c) for c in R["wood"]]

    mid_grid = _roof_mid_grid(pal)

    # 1) jb-stall2-roof-m.png (16x16)
    im_m = Image.new("RGBA", (16, 16), TRANSPARENT)
    px_m = im_m.load()
    for y in range(16):
        for x in range(16):
            px_m[x, y] = mid_grid[y][x]

    # 2) jb-stall2-roof-l.png (16x16)
    # x=0 transparent; x=1..15 solid for y=2..15; col[15] == roof-m col[0]
    im_l = Image.new("RGBA", (16, 16), TRANSPARENT)
    px_l = im_l.load()
    for y in range(2, 16):
        for x in range(3, 16):
            px_l[x, y] = mid_grid[y][x]

    # Left braided straw verge & yongmareum end-knot (NW sunlit left edge at x=1..3)
    px_l[1, 2] = dw[1]
    px_l[2, 2] = soil[1]
    px_l[3, 2] = soil[1]

    px_l[1, 3] = soil[1]
    px_l[2, 3] = yel[5]
    px_l[3, 3] = cha[7]

    px_l[1, 4] = soil[1]
    px_l[2, 4] = cha[7]
    px_l[3, 4] = cha[5]

    for y in range(5, 13):
        px_l[1, y] = soil[1] if y not in (7, 12) else dw[2]
        if y == 7:
            # Straw rope binding knot wrapping left verge
            px_l[2, y] = yel[5]
            px_l[3, y] = cha[6]
        elif y == 12:
            # Cut-straw thick corner eave tuft
            px_l[2, y] = yel[4]
            px_l[3, y] = cha[6]
        else:
            px_l[2, y] = yel[4] if y % 2 == 1 else cha[7]
            px_l[3, y] = cha[6] if y < 10 else cha[5]

    # y=13..15 at x=1..3: weathered pine corner eave beam & post capital above bay-l[x=1..3]
    px_l[1, 13] = dw[1]
    px_l[2, 13] = fw[4]
    px_l[3, 13] = soil[3]

    px_l[1, 14] = dw[1]
    px_l[2, 14] = soil[4]
    px_l[3, 14] = soil[2]

    px_l[1, 15] = dw[1]
    px_l[2, 15] = soil[3]
    px_l[3, 15] = dw[2]

    # 3) jb-stall2-roof-r.png (16x16)
    # x=0..14 solid for y=2..15, x=15 transparent; col[0] == roof-m col[15]
    im_r = Image.new("RGBA", (16, 16), TRANSPARENT)
    px_r = im_r.load()
    for y in range(2, 16):
        for x in range(0, 12):
            px_r[x, y] = mid_grid[y][x]

    # Subtle NW->SE directional shade on right thatch slope (x=9..11), keeping x=0..8 untouched
    shade_map = {
        yel[5]: yel[4],
        yel[4]: yel[3],
        yel[3]: earth[3],
        cha[7]: cha[6],
        cha[6]: cha[5],
        cha[5]: cha[4],
        fw[4]: soil[4],
    }
    for y in range(3, 14):
        for x in range(9, 12):
            cur = px_r[x, y]
            if cur in shade_map:
                px_r[x, y] = shade_map[cur]

    # Right shaded straw verge & ridge end-knot at x=12..14 (x=15 transparent)
    px_r[12, 2] = soil[1]
    px_r[13, 2] = dw[2]
    px_r[14, 2] = dw[1]

    px_r[12, 3] = cha[5]
    px_r[13, 3] = soil[3]
    px_r[14, 3] = dw[1]

    px_r[12, 4] = cha[4]
    px_r[13, 4] = soil[2]
    px_r[14, 4] = dw[1]

    for y in range(5, 13):
        if y == 7:
            px_r[12, y] = cha[5]
            px_r[13, y] = soil[2]
        elif y == 12:
            px_r[12, y] = cha[4]
            px_r[13, y] = soil[1]
        else:
            px_r[12, y] = cha[5] if y % 2 == 1 else earth[2]
            px_r[13, y] = soil[2] if y % 2 == 1 else cha[3]
        px_r[14, y] = dw[1]

    # y=13..15 at x=12..14: shaded right pine eave beam & post capital above bay-r[x=12..14]
    px_r[12, 13] = soil[3]
    px_r[13, 13] = wd[2]
    px_r[14, 13] = dw[1]

    px_r[12, 14] = soil[2]
    px_r[13, 14] = wd[1]
    px_r[14, 14] = dw[1]

    px_r[12, 15] = dw[2]
    px_r[13, 15] = wd[1]
    px_r[14, 15] = dw[1]

    return im_l, im_m, im_r


# =============================================================================
# 2. BAY MODULES: jb-stall2-bay-{l,m,r}.png (16x32)
#    Weathered Joseon pine timber posts, recessed dark wood/reed backdrop,
#    planked pine market counter (y=13..18), lower timber boarding & base rail
# =============================================================================

def _bay_mid_grid(pal: LoadedPalette) -> list[list[RGBA]]:
    """Build 16x32 RGBA grid for `jb-stall2-bay-m` with `col[15] == col[0]`."""
    R = pal.ramps
    dw = [rgba(c) for c in R["darkwood"]]
    wd = [rgba(c) for c in R["wood"]]
    soil = [rgba(c) for c in R["soil"]]
    earth = [rgba(c) for c in R["earth"]]
    fw = [rgba(c) for c in R["floorwood"]]
    ced = [rgba(c) for c in R["cedar"]]
    pav = [rgba(c) for c in R["pavement"]]

    grid: list[list[RGBA]] = [[TRANSPARENT for _ in range(16)] for _ in range(32)]

    # y=0..1: deep eave soffit shadow under pine lintel beam
    for x in range(16):
        grid[0][x] = dw[1]
        grid[1][x] = dw[1] if x in (3, 7, 11) else dw[2]

    # y=2..12: recessed shadowed Joseon wooden/reed slat interior backdrop
    # Low contrast dark warm wood (zero dark0!) so bright overlays pop crisply
    v_battens = {3, 11}
    h_rails = {5, 9}
    for y in range(2, 13):
        for x in range(16):
            if y in h_rails and x in v_battens:
                grid[y][x] = wd[3]
            elif y in h_rails:
                grid[y][x] = dw[3]
            elif x in v_battens:
                grid[y][x] = dw[3]
            else:
                if y in (2, 6, 10):
                    grid[y][x] = dw[1]
                elif ((x in (1, 2, 5, 6, 9, 10, 13, 14)) + y) % 2 == 0:
                    grid[y][x] = dw[2]
                else:
                    grid[y][x] = wd[1]

    # y=13..18: weathered pine planked market counter (jangteo jwapan)
    #   y=13: back frame rail of counter
    #   y=14..15: rear horizontal weathered pine plank
    #   y=16..17: front horizontal weathered pine plank (seam subtle across y=15->16)
    #   y=18: crisp sunlit front counter thickness lip
    for x in range(16):
        grid[13][x] = wd[2] if x in (4, 12) else soil[2]
        grid[14][x] = soil[4] if x in (4, 12) else fw[4]
        grid[15][x] = ced[4] if x in (2, 3, 10, 11) else fw[4]
        grid[16][x] = soil[3] if x in (6, 14) else earth[4]
        grid[17][x] = fw[4] if x in (5, 13) else fw[3]
        grid[18][x] = earth[4] if x in (4, 12) else fw[5]

    # y=19..28: weathered vertical pine plank skirt with middle horizontal tie rail (jungbang, y=24..25)
    # 4px plank rhythm: grooves at x in {2, 6, 10, 14} -> x=15 and x=0 are both primary plank face!
    grooves = {2, 6, 10, 14}
    plank_shade = {1, 5, 9, 13}

    # y=19: crisp overhang shadow directly beneath y=18 counter lip
    for x in range(16):
        grid[19][x] = dw[1] if x in grooves else wd[2]

    # y=20..23: upper vertical weathered pine boards
    for y in range(20, 24):
        for x in range(16):
            if x in grooves:
                grid[y][x] = wd[2]
            elif x in plank_shade:
                grid[y][x] = soil[3] if y < 23 else wd[3]
            else:
                grid[y][x] = fw[3] if y < 22 else soil[4]

    # y=24..25: horizontal weathered pine cross-rail (jungbang) with wooden peg joints at x=4, 12
    for x in range(16):
        if x in (4, 12):
            grid[24][x] = soil[3]
            grid[25][x] = wd[2]
        else:
            grid[24][x] = fw[4]
            grid[25][x] = soil[3]

    # y=26: subtle shadow under middle pine cross-rail
    for x in range(16):
        grid[26][x] = dw[2] if x in grooves else wd[2]

    # y=27..28: lower vertical pine boards
    for y in (27, 28):
        for x in range(16):
            if x in grooves:
                grid[y][x] = dw[2]
            elif x in plank_shade:
                grid[y][x] = wd[3]
            else:
                grid[y][x] = soil[3]

    # y=29..30: sturdy pine base sill rail (mitteul)
    for x in range(16):
        grid[29][x] = soil[3] if x in (4, 12) else soil[4]
        grid[30][x] = wd[1] if x in (4, 12) else wd[2]

    # y=31: grounded contact shadow (pavement[0], avoiding dark0!)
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
    soil = [rgba(c) for c in R["soil"]]
    earth = [rgba(c) for c in R["earth"]]
    fw = [rgba(c) for c in R["floorwood"]]
    pav = [rgba(c) for c in R["pavement"]]

    mid_grid = _bay_mid_grid(pal)

    # 1) jb-stall2-bay-m.png (16x32)
    im_m = Image.new("RGBA", (16, 32), TRANSPARENT)
    px_m = im_m.load()
    for y in range(32):
        for x in range(16):
            px_m[x, y] = mid_grid[y][x]

    # 2) jb-stall2-bay-l.png (16x32)
    # x=0 transparent; x=1..3 weathered Joseon pine corner pillar; col[15] == bay-m col[0]
    im_l = Image.new("RGBA", (16, 32), TRANSPARENT)
    px_l = im_l.load()
    for y in range(32):
        for x in range(4, 16):
            px_l[x, y] = mid_grid[y][x]

    for y in range(32):
        if y in (0, 1):
            px_l[1, y] = dw[1]
            px_l[2, y] = soil[3] if y == 1 else wd[2]
            px_l[3, y] = wd[2] if y == 1 else dw[2]
        elif 2 <= y <= 12:
            px_l[1, y] = dw[1]
            if y in (5, 9):
                # Mortise tie notch on pine pillar
                px_l[2, y] = soil[3]
                px_l[3, y] = wd[2]
            else:
                px_l[2, y] = fw[4] if y % 4 != 0 else soil[4]
                px_l[3, y] = soil[3]
            if y not in (5, 9):
                px_l[4, y] = dw[1]
        elif 13 <= y <= 18:
            # Planked counter tenon join into left pine pillar
            px_l[1, y] = dw[1]
            if y == 13:
                px_l[2, y] = soil[3]
                px_l[3, y] = soil[2]
            elif y in (14, 15):
                px_l[2, y] = fw[4]
                px_l[3, y] = fw[5]
            elif y in (16, 17):
                px_l[2, y] = soil[4]
                px_l[3, y] = earth[4]
            else:  # y == 18 front counter lip
                px_l[2, y] = fw[4]
                px_l[3, y] = fw[5]
        elif y == 19:
            px_l[1, y] = dw[1]
            px_l[2, y] = wd[3]
            px_l[3, y] = wd[2]
        elif 20 <= y <= 28:
            px_l[1, y] = dw[1]
            if y in (24, 25):
                px_l[2, y] = fw[4] if y == 24 else soil[3]
                px_l[3, y] = soil[4] if y == 24 else wd[3]
            else:
                px_l[2, y] = soil[4] if y < 26 else soil[3]
                px_l[3, y] = wd[3] if y < 26 else wd[2]
        elif y in (29, 30):
            px_l[1, y] = dw[1]
            px_l[2, y] = soil[4] if y == 29 else wd[3]
            px_l[3, y] = soil[3] if y == 29 else wd[2]
        else:  # y == 31 grounded contact shadow
            px_l[1, y] = pav[0]
            px_l[2, y] = pav[0]
            px_l[3, y] = pav[0]

    # 3) jb-stall2-bay-r.png (16x32)
    # x=0..14 solid, x=15 transparent; x=12..14 shaded pine corner pillar; col[0] == bay-m col[15]
    im_r = Image.new("RGBA", (16, 32), TRANSPARENT)
    px_r = im_r.load()
    for y in range(32):
        for x in range(0, 12):
            px_r[x, y] = mid_grid[y][x]

    for y in range(20, 29):
        if y not in (24, 25):
            px_r[11, y] = wd[3] if y < 26 else wd[2]

    for y in range(32):
        if y in (0, 1):
            px_r[12, y] = dw[2]
            px_r[13, y] = dw[1]
            px_r[14, y] = dw[1]
        elif 2 <= y <= 12:
            if y in (5, 9):
                px_r[12, y] = wd[2]
                px_r[13, y] = dw[2]
            else:
                px_r[12, y] = soil[3] if y % 4 != 0 else wd[3]
                px_r[13, y] = wd[2]
            px_r[14, y] = dw[1]
        elif 13 <= y <= 18:
            if y == 13:
                px_r[12, y] = soil[2]
                px_r[13, y] = wd[2]
            elif y in (14, 15):
                px_r[12, y] = fw[4]
                px_r[13, y] = soil[3]
            elif y in (16, 17):
                px_r[12, y] = fw[3]
                px_r[13, y] = wd[3]
            else:  # y == 18 front lip tapering into shaded post
                px_r[12, y] = earth[4]
                px_r[13, y] = soil[3]
            px_r[14, y] = dw[1]
        elif y == 19:
            px_r[12, y] = wd[2]
            px_r[13, y] = dw[2]
            px_r[14, y] = dw[1]
        elif 20 <= y <= 28:
            if y in (24, 25):
                px_r[12, y] = soil[4] if y == 24 else wd[3]
                px_r[13, y] = soil[3] if y == 24 else wd[2]
            else:
                px_r[12, y] = soil[3] if y < 26 else wd[3]
                px_r[13, y] = wd[2] if y < 26 else dw[2]
            px_r[14, y] = dw[1]
        elif y in (29, 30):
            px_r[12, y] = soil[3] if y == 29 else wd[2]
            px_r[13, y] = wd[2] if y == 29 else dw[2]
            px_r[14, y] = dw[1]
        else:  # y == 31 grounded contact shadow
            px_r[12, y] = pav[0]
            px_r[13, y] = pav[0]
            px_r[14, y] = pav[0]

    return im_l, im_m, im_r


# =============================================================================
# 3. TRANSPARENT OVERLAYS (16x32 each, >=45% transparent, aligned to eave & counter)
# =============================================================================

def build_ov_pots(pal: LoadedPalette) -> Image.Image:
    """7. jb-stall2-ov-pots.png (16x32):
    Glazed brown Joseon onggi clay jars & celadon bowls + straw rope accent.
    """
    cv = Canvas(16, 32, pal)

    # --- Eave zone (y=2..7, x=3..12): Braided straw rope + hanging straw pot-ring (ttwari) & spice jar ---
    for x in range(3, 13):
        cv.set(x, 2, cv.c("yellow", 4) if x % 2 == 1 else cv.c("cha", 5))

    # Woven circular golden straw ring (ttwari) hanging at x=4..7, y=3..6 (hollow 2x2 center!)
    cv.set(5, 3, cv.c("yellow", 5))
    cv.set(6, 3, cv.c("cha", 6))
    cv.set(4, 4, cv.c("yellow", 5))
    cv.set(7, 4, cv.c("cha", 5))
    cv.set(4, 5, cv.c("cha", 6))
    cv.set(7, 5, cv.c("earth", 2))
    cv.set(5, 6, cv.c("cha", 5))
    cv.set(6, 6, cv.c("soil", 3))

    # Small hanging brown glazed condiment jar tied in straw twine at x=10..12, y=3..6
    cv.set(11, 3, cv.c("yellow", 4))
    cv.set(10, 4, cv.c("cha", 5))
    cv.set(11, 4, cv.c("cha", 6))  # glaze glint
    cv.set(12, 4, cv.c("cha", 3))
    cv.set(10, 5, cv.c("cha", 4))
    cv.set(11, 5, cv.c("yellow", 4))  # straw waist tie
    cv.set(12, 5, cv.c("cha", 2))
    cv.set(11, 6, cv.c("cha", 2))

    # --- Counter Left (x=3..7, y=10..17): Large Glazed Dark-Chestnut Joseon Onggi Hangari Jar ---
    # Ceramic lid & rim (y=10..11)
    cv.set(4, 10, cv.c("cha", 5))
    cv.set(5, 10, cv.c("cha", 3))
    cv.set(3, 11, cv.c("cha", 5))
    cv.set(4, 11, cv.c("cha", 4))
    cv.set(5, 11, cv.c("cha", 3))
    cv.set(6, 11, cv.c("cha", 2))
    # Glossy chestnut shoulder with kiln glaze highlight (y=12)
    cv.set(3, 12, cv.c("cha", 7))  # specular glaze highlight
    cv.set(4, 12, cv.c("cha", 5))
    cv.set(5, 12, cv.c("cha", 4))
    cv.set(6, 12, cv.c("cha", 2))
    cv.set(7, 12, cv.c("darkwood", 2))
    # Braided golden straw rope (geumjul / saekkijul) wrapped horizontally around belly (y=13)
    cv.set(3, 13, cv.c("yellow", 5))
    cv.set(4, 13, cv.c("cha", 6))
    cv.set(5, 13, cv.c("yellow", 4))
    cv.set(6, 13, cv.c("cha", 5))
    cv.set(7, 13, cv.c("soil", 2))
    # Rounded lower glazed belly (y=14..15)
    cv.set(3, 14, cv.c("cha", 5))
    cv.set(4, 14, cv.c("cha", 4))
    cv.set(5, 14, cv.c("cha", 3))
    cv.set(6, 14, cv.c("cha", 2))
    cv.set(7, 14, cv.c("cha", 1))

    cv.set(3, 15, cv.c("cha", 4))
    cv.set(4, 15, cv.c("cha", 3))
    cv.set(5, 15, cv.c("cha", 2))
    cv.set(6, 15, cv.c("cha", 1))
    cv.set(7, 15, cv.c("darkwood", 2))
    # Tapered base (y=16) & contact shadow (y=17)
    cv.set(4, 16, cv.c("cha", 3))
    cv.set(5, 16, cv.c("cha", 2))
    cv.set(6, 16, cv.c("darkwood", 2))
    cv.hline(3, 6, 17, cv.c("darkwood", 1))

    # --- Counter Center (x=8..9, y=13..17): Squat Medium Glazed Onggi Danji Pot ---
    cv.set(8, 13, cv.c("cha", 5))
    cv.set(9, 13, cv.c("cha", 3))
    cv.set(8, 14, cv.c("cha", 6))  # specular dot
    cv.set(9, 14, cv.c("cha", 2))
    cv.set(8, 15, cv.c("cha", 4))
    cv.set(9, 15, cv.c("cha", 1))
    cv.set(8, 16, cv.c("cha", 2))
    cv.set(9, 16, cv.c("darkwood", 2))
    cv.hline(8, 9, 17, cv.c("darkwood", 1))

    # --- Counter Right (x=10..13, y=12..17): Nested Stack of Jade-Green Celadon Bowls (Cheongja) ---
    # Top bowl rim & concave jade interior (y=12..13)
    cv.set(10, 12, cv.c("midori", 6))
    cv.set(11, 12, cv.c("midori", 4))
    cv.set(12, 12, cv.c("midori", 3))
    cv.set(13, 12, cv.c("midori", 5))

    cv.set(10, 13, cv.c("midori", 7))  # celadon glaze highlight
    cv.set(11, 13, cv.c("midori", 5))
    cv.set(12, 13, cv.c("midori", 4))
    cv.set(13, 13, cv.c("midori", 2))
    # Second nested celadon bowl rim & rounded wall (y=14..15)
    cv.set(10, 14, cv.c("midori", 6))
    cv.set(11, 14, cv.c("moss", 3))
    cv.set(12, 14, cv.c("midori", 4))
    cv.set(13, 14, cv.c("midori", 2))

    cv.set(10, 15, cv.c("midori", 5))
    cv.set(11, 15, cv.c("midori", 4))
    cv.set(12, 15, cv.c("midori", 3))
    cv.set(13, 15, cv.c("midori", 2))
    # Ceramic foot ring (y=16) & contact shadow (y=17)
    cv.set(11, 16, cv.c("midori", 3))
    cv.set(12, 16, cv.c("midori", 2))
    cv.hline(10, 13, 17, cv.c("darkwood", 1))

    return cv.im


def build_ov_cloth(pal: LoadedPalette) -> Image.Image:
    """8. jb-stall2-ov-cloth.png (16x32):
    Stacked silk/hemp hanbok fabric bolts in crimson, indigo, saffron, jade.
    """
    cv = Canvas(16, 32, pal)

    # --- Eave zone (y=2..7, x=3..12): Pine display rod + draped silk/hemp hanbok swatches ---
    cv.hline(3, 12, 2, cv.c("soil", 4))
    cv.set(3, 2, cv.c("floorwood", 5))
    cv.set(12, 2, cv.c("soil", 2))

    # Left swatch (x=3..5, y=3..7): Crimson silk (dahong bidan) with gold brocade dot
    for y in range(3, 7):
        cv.set(3, y, cv.c("red", 5) if y < 5 else cv.c("red", 4))
        cv.set(4, y, cv.c("yellow", 5) if y == 5 else cv.c("red", 3))
        cv.set(5, y, cv.c("red", 2))
    cv.set(3, 7, cv.c("red", 3))
    cv.set(4, 7, cv.c("red", 2))

    # Center swatch (x=7..8, y=3..6): Unbleached natural woven hemp/ramie (sambe)
    for y in range(3, 7):
        cv.set(7, y, cv.c("yellow", 5) if y < 5 else cv.c("yellow", 4))
        cv.set(8, y, cv.c("earth", 4) if y < 5 else cv.c("earth", 3))

    # Right swatch (x=10..12, y=3..7): Jade & indigo silk (oksaek / jjokbit)
    for y in range(3, 7):
        cv.set(10, y, cv.c("teal", 5) if y < 5 else cv.c("teal", 4))
        cv.set(11, y, cv.c("teal", 3))
        cv.set(12, y, cv.c("navy", 3) if y < 5 else cv.c("navy", 2))
    cv.set(10, 7, cv.c("teal", 3))
    cv.set(11, 7, cv.c("navy", 2))

    # --- Counter zone (y=11..17, x=2..13): 2-tier Pyramid of Rolled Hanbok Fabric Bolts ---
    # Bottom Row Bolt 1 (x=2..5, y=14..16): Crimson silk bolt with spiral roll end & hanji band
    cv.set(2, 14, cv.c("white", 6))
    cv.set(3, 14, cv.c("red", 5))
    cv.set(4, 14, cv.c("cream", 5))  # white hanji paper belly band
    cv.set(5, 14, cv.c("red", 4))

    cv.set(2, 15, cv.c("red", 4))
    cv.set(3, 15, cv.c("red", 4))
    cv.set(4, 15, cv.c("cream", 4))
    cv.set(5, 15, cv.c("red", 3))

    cv.set(2, 16, cv.c("red", 2))
    cv.set(3, 16, cv.c("red", 2))
    cv.set(4, 16, cv.c("cream", 2))
    cv.set(5, 16, cv.c("maple", 1))

    # Bottom Row Bolt 2 (x=6..9, y=14..16): Deep Indigo silk bolt
    cv.set(6, 14, cv.c("cream", 5))
    cv.set(7, 14, cv.c("blue", 5))
    cv.set(8, 14, cv.c("white", 5))  # hanji band
    cv.set(9, 14, cv.c("blue", 4))

    cv.set(6, 15, cv.c("blue", 4))
    cv.set(7, 15, cv.c("navy", 4))
    cv.set(8, 15, cv.c("cream", 4))
    cv.set(9, 15, cv.c("navy", 3))

    cv.set(6, 16, cv.c("navy", 2))
    cv.set(7, 16, cv.c("navy", 2))
    cv.set(8, 16, cv.c("cream", 2))
    cv.set(9, 16, cv.c("navy", 1))

    # Bottom Row Bolt 3 (x=10..13, y=14..16): Celadon-Jade silk bolt
    cv.set(10, 14, cv.c("white", 6))
    cv.set(11, 14, cv.c("teal", 5))
    cv.set(12, 14, cv.c("cream", 5))  # hanji band
    cv.set(13, 14, cv.c("teal", 4))

    cv.set(10, 15, cv.c("teal", 4))
    cv.set(11, 15, cv.c("teal", 4))
    cv.set(12, 15, cv.c("cream", 3))
    cv.set(13, 15, cv.c("teal", 3))

    cv.set(10, 16, cv.c("teal", 2))
    cv.set(11, 16, cv.c("teal", 2))
    cv.set(12, 16, cv.c("cream", 2))
    cv.set(13, 16, cv.c("teal", 1))

    # Upper Row Bolt 4 (x=3..7, y=11..13): Glowing Saffron-Gold silk bolt
    cv.set(3, 11, cv.c("white", 6))
    cv.set(4, 11, cv.c("orange", 5))
    cv.set(5, 11, cv.c("white", 6))  # hanji band
    cv.set(6, 11, cv.c("orange", 5))
    cv.set(7, 11, cv.c("orange", 4))

    cv.set(3, 12, cv.c("orange", 5))
    cv.set(4, 12, cv.c("orange", 4))
    cv.set(5, 12, cv.c("cream", 4))
    cv.set(6, 12, cv.c("orange", 4))
    cv.set(7, 12, cv.c("orange", 3))

    cv.set(3, 13, cv.c("orange", 3))
    cv.set(4, 13, cv.c("orange", 2))
    cv.set(5, 13, cv.c("cream", 2))
    cv.set(6, 13, cv.c("orange", 2))
    cv.set(7, 13, cv.c("soil", 2))

    # Upper Row Bolt 5 (x=8..12, y=11..13): Natural Golden Hemp bolt (sambe) tied with crimson cord
    cv.set(8, 11, cv.c("yellow", 5))
    cv.set(9, 11, cv.c("yellow", 4))
    cv.set(10, 11, cv.c("red", 4))  # crimson silk tie cord
    cv.set(11, 11, cv.c("yellow", 4))
    cv.set(12, 11, cv.c("earth", 4))

    cv.set(8, 12, cv.c("earth", 4))
    cv.set(9, 12, cv.c("yellow", 3))
    cv.set(10, 12, cv.c("red", 3))
    cv.set(11, 12, cv.c("earth", 3))
    cv.set(12, 12, cv.c("earth", 2))

    cv.set(8, 13, cv.c("soil", 3))
    cv.set(9, 13, cv.c("earth", 2))
    cv.set(10, 13, cv.c("maple", 2))
    cv.set(11, 13, cv.c("soil", 2))
    cv.set(12, 13, cv.c("soil", 2))

    # 1px contact shadow along counter at y=17
    cv.hline(2, 13, 17, cv.c("darkwood", 1))

    return cv.im


def build_ov_fish(pal: LoadedPalette) -> Image.Image:
    """9. jb-stall2-ov-fish.png (16x32):
    Dried pollack/gulbi hanging on straw twine + bamboo fish basket on counter.
    """
    cv = Canvas(16, 32, pal)

    # --- Eave zone (y=2..8, x=2..13): Horizontal braided straw twine + hanging pollack & gulbi ---
    for x in range(2, 14):
        cv.set(x, 2, cv.c("yellow", 4) if x % 2 == 0 else cv.c("cha", 5))

    # Left hanging golden dried pollack (hwangtae / bugeo) at x=3..6, y=3..8
    cv.set(4, 3, cv.c("yellow", 5))  # straw twine gill loop
    cv.set(5, 3, cv.c("cha", 6))
    cv.set(4, 4, cv.c("yellow", 4))
    cv.set(5, 4, cv.c("kuro", 1))    # crisp dark fish eye
    cv.set(6, 4, cv.c("cha", 5))
    cv.set(4, 5, cv.c("cha", 7))
    cv.set(5, 5, cv.c("cha", 6))
    cv.set(6, 5, cv.c("cha", 4))
    cv.set(4, 6, cv.c("yellow", 3))
    cv.set(5, 6, cv.c("cha", 5))
    cv.set(4, 7, cv.c("cha", 6))
    cv.set(5, 7, cv.c("cha", 4))
    cv.set(3, 8, cv.c("yellow", 3))  # left fork of tail fin (x=4 transparent V-notch!)
    cv.set(5, 8, cv.c("cha", 4))     # right fork of tail fin

    # Right hanging gulbi dureum: two staggered silvery-gold dried corvina separated cleanly at x=10
    # Gulbi A (x=8..9, y=3..7)
    cv.set(9, 3, cv.c("yellow", 5))   # straw twine loop A
    cv.set(8, 4, cv.c("yellow", 4))
    cv.set(9, 4, cv.c("kuro", 1))     # fish eye A
    cv.set(8, 5, cv.c("white", 5))    # silvery-gold belly A
    cv.set(9, 5, cv.c("yellow", 4))
    cv.set(8, 6, cv.c("straw", 5))
    cv.set(9, 6, cv.c("cha", 5))
    cv.set(8, 7, cv.c("yellow", 3))   # tail tip A

    # Gulbi B staggered 1px lower (x=11..12, y=3..8)
    cv.set(11, 3, cv.c("cha", 5))     # longer straw cord B
    cv.set(11, 4, cv.c("yellow", 5))  # straw knot B
    cv.set(11, 5, cv.c("yellow", 4))
    cv.set(12, 5, cv.c("kuro", 1))    # fish eye B
    cv.set(11, 6, cv.c("white", 5))   # silvery-gold belly B
    cv.set(12, 6, cv.c("yellow", 3))
    cv.set(11, 7, cv.c("straw", 4))
    cv.set(12, 7, cv.c("cha", 4))
    cv.set(12, 8, cv.c("cha", 3))     # tail tip B

    # --- Counter zone (y=11..17, x=2..13): Woven Bamboo Fish Basket (Sokuri) on Counter ---
    # Back woven bamboo rim (y=11, x=4..11)
    for x in range(4, 12):
        cv.set(x, 11, cv.c("yellow", 4) if x % 2 == 0 else cv.c("cha", 5))

    # Silvery-blue & golden fish + coarse white sea salt inside basket (y=12..14, x=3..12)
    cv.set(3, 12, cv.c("cha", 6))     # left basket rim curve
    cv.set(4, 12, cv.c("tile", 5))    # fish 1 head
    cv.set(5, 12, cv.c("kuro", 1))    # fish 1 eye
    cv.set(6, 12, cv.c("tile", 6))    # gleaming blue-silver back
    cv.set(7, 12, cv.c("tile", 4))
    cv.set(8, 12, cv.c("white", 6))   # coarse salt / tail glint
    cv.set(9, 12, cv.c("yellow", 5))  # golden gulbi fish 2 head
    cv.set(10, 12, cv.c("kuro", 1))   # fish 2 eye
    cv.set(11, 12, cv.c("cha", 6))
    cv.set(12, 12, cv.c("cha", 4))    # right basket rim curve

    cv.set(2, 13, cv.c("yellow", 5))
    cv.set(3, 13, cv.c("white", 6))   # salt bed
    cv.set(4, 13, cv.c("white", 6))   # fish 1 silver belly
    cv.set(5, 13, cv.c("cream", 5))
    cv.set(6, 13, cv.c("tile", 5))
    cv.set(7, 13, cv.c("tile", 3))    # fish 1 tail fin
    cv.set(8, 13, cv.c("yellow", 4))  # fish 2 golden flank
    cv.set(9, 13, cv.c("white", 5))   # fish 2 pale belly
    cv.set(10, 13, cv.c("cha", 6))
    cv.set(11, 13, cv.c("cha", 4))
    cv.set(12, 13, cv.c("white", 5))  # salt crystal
    cv.set(13, 13, cv.c("cha", 4))

    # Braided bamboo front basket lip (y=14)
    rim14 = [
        ("yellow", 5), ("cha", 6), ("yellow", 4), ("cha", 6),
        ("yellow", 5), ("cha", 5), ("yellow", 4), ("cha", 5),
        ("yellow", 3), ("cha", 4), ("earth", 2), ("soil", 3),
    ]
    for idx, (r, i) in enumerate(rim14):
        cv.set(2 + idx, 14, cv.c(r, i))

    # Checkered woven bamboo basket body (y=15..16)
    for x in range(2, 14):
        even = (x % 2 == 0)
        if x <= 5:
            col15 = cv.c("yellow", 4) if even else cv.c("cha", 5)
        elif x <= 9:
            col15 = cv.c("cha", 6) if even else cv.c("soil", 3)
        else:
            col15 = cv.c("cha", 4) if even else cv.c("soil", 2)
        cv.set(x, 15, col15)

    for x in range(3, 13):
        even = (x % 2 == 1)
        if x <= 6:
            col16 = cv.c("cha", 5) if even else cv.c("soil", 3)
        else:
            col16 = cv.c("soil", 3) if even else cv.c("soil", 2)
        cv.set(x, 16, col16)

    # 1px contact shadow at y=17
    cv.hline(3, 12, 17, cv.c("darkwood", 1))

    return cv.im


def build_ov_gookbap(pal: LoadedPalette) -> Image.Image:
    """10. jb-stall2-ov-gookbap.png (16x32):
    Steaming cast-iron gamasot soup pot, white ceramic makgeolli kettle & gourd cups.
    """
    cv = Canvas(16, 32, pal)

    # --- Eave zone (y=2..7, x=3..12): Wooden jumak menu plaque + hanging dried gourd dipper ---
    # Wooden jumak signboard (x=3..6, y=2..7)
    cv.set(3, 2, cv.c("soil", 3))
    cv.set(4, 2, cv.c("cha", 6))
    cv.set(5, 2, cv.c("cha", 5))
    cv.set(6, 2, cv.c("soil", 2))
    for y in range(3, 7):
        cv.set(3, y, cv.c("cha", 6))
        cv.set(6, y, cv.c("soil", 3))
    cv.set(4, 3, cv.c("yellow", 5))
    cv.set(5, 3, cv.c("ink", 1))
    cv.set(4, 4, cv.c("ink", 2))
    cv.set(5, 4, cv.c("yellow", 4))
    cv.set(4, 5, cv.c("yellow", 4))
    cv.set(5, 5, cv.c("ink", 1))
    cv.set(4, 6, cv.c("yellow", 3))
    cv.set(5, 6, cv.c("cha", 5))
    cv.hline(3, 6, 7, cv.c("soil", 3))

    # Hanging golden gourd ladle / bagaji dipper (x=9..12, y=2..6)
    cv.set(10, 2, cv.c("soil", 3))
    cv.set(9, 3, cv.c("yellow", 5))
    cv.set(10, 3, cv.c("cha", 7))
    cv.set(11, 3, cv.c("cha", 5))
    cv.set(9, 4, cv.c("cha", 7))
    cv.set(10, 4, cv.c("cha", 6))
    cv.set(11, 4, cv.c("cha", 4))
    cv.set(10, 5, cv.c("cha", 5))
    cv.set(11, 5, cv.c("cha", 4))
    cv.set(12, 6, cv.c("cha", 6))  # angled gourd handle tip

    # --- Counter Left (x=2..7, y=9..17): Steaming Cast-Iron Joseon Gamasot Cauldron ---
    # Rising white steam wisps (y=9..11)
    cv.set(3, 9, cv.c("white", 5))
    cv.set(5, 9, cv.c("cream", 4))
    cv.set(2, 10, cv.c("cream", 5))
    cv.set(4, 10, cv.c("white", 6))
    cv.set(6, 10, cv.c("cream", 4))
    cv.set(3, 11, cv.c("white", 6))
    cv.set(5, 11, cv.c("white", 5))

    # Gamasot rim & bubbling rich gookbap broth with scallion & chili oil (y=12)
    cv.set(3, 12, cv.c("kuro", 4))
    cv.set(4, 12, cv.c("cream", 6))   # milky bone broth
    cv.set(5, 12, cv.c("orange", 4))  # savory dadaegi / chili seasoning
    cv.set(6, 12, cv.c("green", 4))   # chopped green scallion

    # Upper dark cast-iron cauldron wall (y=13)
    cv.set(3, 13, cv.c("kuro", 4))
    cv.set(4, 13, cv.c("kuro", 3))
    cv.set(5, 13, cv.c("kuro", 2))
    cv.set(6, 13, cv.c("kuro", 1))

    # Wide projecting horizontal cast-iron flange wing (`jeon`, x=2..7, y=14)
    cv.set(2, 14, cv.c("kuro", 5))
    cv.set(3, 14, cv.c("kuro", 4))
    cv.set(4, 14, cv.c("kuro", 3))
    cv.set(5, 14, cv.c("kuro", 3))
    cv.set(6, 14, cv.c("kuro", 2))
    cv.set(7, 14, cv.c("kuro", 1))

    # Lower cauldron belly & earthen stove ring with warm ember glow (y=15..16)
    cv.set(3, 15, cv.c("kuro", 3))
    cv.set(4, 15, cv.c("kuro", 2))
    cv.set(5, 15, cv.c("kuro", 2))
    cv.set(6, 15, cv.c("kuro", 1))

    cv.set(3, 16, cv.c("soil", 3))
    cv.set(4, 16, cv.c("orange", 4))  # glowing hearth ember
    cv.set(5, 16, cv.c("kuro", 1))
    cv.set(6, 16, cv.c("soil", 2))
    cv.hline(3, 6, 17, cv.c("darkwood", 1))

    # --- Counter Center-Right (x=8..11, y=11..17): White Ceramic Joseon Makgeolli Kettle ---
    cv.set(9, 11, cv.c("white", 6))   # arched handle / lid knob
    cv.set(10, 11, cv.c("cream", 4))
    cv.set(9, 12, cv.c("white", 6))   # ceramic lid & neck
    cv.set(10, 12, cv.c("cream", 5))
    cv.set(8, 13, cv.c("white", 6))   # left pouring spout
    cv.set(9, 13, cv.c("white", 6))
    cv.set(10, 13, cv.c("cream", 5))
    cv.set(11, 13, cv.c("cream", 3))  # side loop handle
    cv.set(8, 14, cv.c("white", 6))
    cv.set(9, 14, cv.c("white", 5))
    cv.set(10, 14, cv.c("cream", 4))
    cv.set(11, 14, cv.c("cream", 3))
    cv.set(8, 15, cv.c("cream", 5))
    cv.set(9, 15, cv.c("cream", 4))
    cv.set(10, 15, cv.c("cream", 3))
    cv.set(11, 15, cv.c("cream", 2))
    cv.set(9, 16, cv.c("cream", 3))
    cv.set(10, 16, cv.c("cream", 2))
    cv.hline(8, 11, 17, cv.c("darkwood", 1))

    # --- Counter Far-Right (x=12..13, y=13..17): Paired Golden Gourd Makgeolli Cups (Bagaji Jan) ---
    # Rear gourd cup filled with milky makgeolli (y=13..14)
    cv.set(12, 13, cv.c("yellow", 5))
    cv.set(13, 13, cv.c("white", 6))
    cv.set(12, 14, cv.c("cha", 6))
    cv.set(13, 14, cv.c("cha", 4))
    # Front gourd cup filled with milky makgeolli (y=15..16)
    cv.set(12, 15, cv.c("yellow", 5))
    cv.set(13, 15, cv.c("white", 6))
    cv.set(12, 16, cv.c("cha", 6))
    cv.set(13, 16, cv.c("cha", 4))
    cv.hline(12, 13, 17, cv.c("darkwood", 1))

    return cv.im


# =============================================================================
# 4. COURTYARD SNAP: jb-stall2-seat-pyeongsang.png (32x32)
#    Traditional Korean wooden pyeongsang low slatted platform bench +
#    small low soban tray table with makgeolli jug + grounded contact shadow
# =============================================================================

def build_seat_pyeongsang(pal: LoadedPalette) -> Image.Image:
    """11. jb-stall2-seat-pyeongsang.png (32x32):
    3/4 orthographic traditional Korean wooden pyeongsang low slatted platform
    bench (x=2..29, y=5..28) with small low lacquered soban tray table holding a
    white ceramic makgeolli jug, bowls & savoury pancake, plus grounded contact shadow.
    """
    cv = Canvas(32, 32, pal)

    # =========================================================================
    # 1. Grounded contact shadow footprint (y=24, 27..28, zero #000000)
    # =========================================================================
    cv.hline(3, 28, 23, cv.c("darkwood", 1))
    # Grounded shadow pad connecting the 3 timber leg assemblies on the ground
    cv.rect(3, 27, 28, 28, cv.c("pavement", 0))
    cv.hline(4, 27, 26, cv.c("asphalt", 1))
    cv.set(2, 27, cv.c("asphalt", 1))
    cv.set(29, 27, cv.c("asphalt", 1))

    # =========================================================================
    # 2. Pyeongsang Outer Mortise-and-Tenon Perimeter Frame (x=2..29, y=5..22)
    # =========================================================================
    # Back horizontal frame rail (y=5..6, x=4..27)
    cv.hline(4, 27, 5, cv.c("soil", 3))
    cv.hline(4, 27, 6, cv.c("floorwood", 5))
    for x in range(20, 28):
        cv.set(x, 6, cv.c("floorwood", 4))

    # Left & right vertical perimeter rails (x=2..3 and x=28..29, y=7..18)
    for y in range(7, 19):
        cv.set(2, y, cv.c("soil", 2))
        cv.set(3, y, cv.c("floorwood", 5) if y < 14 else cv.c("floorwood", 4))
        cv.set(28, y, cv.c("floorwood", 3) if y < 14 else cv.c("soil", 3))
        cv.set(29, y, cv.c("darkwood", 2))

    # Front horizontal frame rail top (y=19..20, x=4..27)
    cv.hline(4, 27, 19, cv.c("floorwood", 4))
    cv.hline(4, 21, 20, cv.c("cha", 7))
    cv.hline(22, 27, 20, cv.c("floorwood", 5))

    # 4 Mortised Corner Post End-Grain Caps (2x2 at each corner of the top frame)
    # Top-left (2..3, 5..6)
    cv.set(2, 5, cv.c("soil", 2))
    cv.set(3, 5, cv.c("soil", 3))
    cv.set(2, 6, cv.c("cha", 7))
    cv.set(3, 6, cv.c("cha", 6))
    # Top-right (28..29, 5..6)
    cv.set(28, 5, cv.c("soil", 3))
    cv.set(29, 5, cv.c("darkwood", 2))
    cv.set(28, 6, cv.c("floorwood", 4))
    cv.set(29, 6, cv.c("soil", 3))
    # Bottom-left (2..3, 19..20)
    cv.set(2, 19, cv.c("soil", 3))
    cv.set(3, 19, cv.c("cha", 6))
    cv.set(2, 20, cv.c("cha", 7))
    cv.set(3, 20, cv.c("floorwood", 5))
    # Bottom-right (28..29, 19..20)
    cv.set(28, 19, cv.c("soil", 4))
    cv.set(29, 19, cv.c("darkwood", 2))
    cv.set(28, 20, cv.c("floorwood", 4))
    cv.set(29, 20, cv.c("soil", 2))

    # Front vertical timber apron beam (y=21..22, x=2..29)
    for x in range(2, 30):
        if x == 2:
            cv.set(x, 21, cv.c("soil", 2))
            cv.set(x, 22, cv.c("wood", 2))
        elif x == 29:
            cv.set(x, 21, cv.c("darkwood", 2))
            cv.set(x, 22, cv.c("darkwood", 1))
        elif x in (4, 15, 16, 27):
            # Mortise tenon peg accents above the legs
            cv.set(x, 21, cv.c("wood", 3))
            cv.set(x, 22, cv.c("wood", 2))
        else:
            cv.set(x, 21, cv.c("soil", 4) if x < 20 else cv.c("soil", 3))
            cv.set(x, 22, cv.c("soil", 3) if x < 20 else cv.c("wood", 2))

    # =========================================================================
    # 3. Sturdy Square Pine Legs & Under-Platform Stretcher (y=23..27)
    # =========================================================================
    # Under-frame horizontal tie-stretcher at y=25
    cv.hline(6, 14, 25, cv.c("wood", 2))
    cv.hline(17, 25, 25, cv.c("wood", 1))

    # Left corner leg (x=3..5, y=23..27)
    for y in range(23, 28):
        cv.set(3, y, cv.c("soil", 4) if y < 27 else cv.c("soil", 2))
        cv.set(4, y, cv.c("soil", 3) if y < 27 else cv.c("wood", 2))
        cv.set(5, y, cv.c("wood", 2) if y < 27 else cv.c("darkwood", 1))

    # Center support leg (x=15..16, y=23..27)
    for y in range(23, 28):
        cv.set(15, y, cv.c("soil", 3) if y < 27 else cv.c("wood", 2))
        cv.set(16, y, cv.c("wood", 2) if y < 27 else cv.c("darkwood", 1))

    # Right corner leg (x=26..28, y=23..27)
    for y in range(23, 28):
        cv.set(26, y, cv.c("soil", 3) if y < 27 else cv.c("wood", 2))
        cv.set(27, y, cv.c("wood", 2) if y < 27 else cv.c("darkwood", 1))
        cv.set(28, y, cv.c("darkwood", 2) if y < 27 else cv.c("darkwood", 1))

    # =========================================================================
    # 4. Slatted Pine Platform Deck (`saldae`, x=4..27, y=7..18)
    #    8 front-to-back 2px pine slats separated by 1px recessed gaps
    # =========================================================================
    slat_gaps = {6, 9, 12, 15, 18, 21, 24}
    slat_lefts = {4, 7, 10, 13, 16, 19, 22, 25}
    for y in range(7, 19):
        for x in range(4, 28):
            if x == 27:
                cv.set(x, y, cv.c("soil", 3))
            elif x in slat_gaps:
                # 1px gap between slats (underlying cross-joist peeks at y=12..13)
                cv.set(x, y, cv.c("soil", 2) if y in (12, 13) else cv.c("wood", 2))
            elif x in slat_lefts:
                if y == 7:
                    cv.set(x, y, cv.c("soil", 4))
                elif (x + y) % 7 == 0:
                    cv.set(x, y, cv.c("cha", 6))
                else:
                    cv.set(x, y, cv.c("floorwood", 5) if x < 20 else cv.c("floorwood", 4))
            else:
                if y == 7:
                    cv.set(x, y, cv.c("soil", 3))
                elif (x + y) % 5 == 0:
                    cv.set(x, y, cv.c("earth", 4))
                else:
                    cv.set(x, y, cv.c("floorwood", 4) if x < 20 else cv.c("floorwood", 3))

    # =========================================================================
    # 5. Small Low Soban Tray Table (x=13..25, y=8..16) + Makgeolli Jug & Cups
    # =========================================================================
    # Cast shadow of raised soban onto the pyeongsang slats (x=14..25, y=15..16)
    for y in (15, 16):
        for x in range(14, 26):
            cv.set(x, y, cv.c("darkwood", 2) if x in slat_gaps else cv.c("soil", 2))

    # Short curved hojokban legs of soban (left x=14..15, right x=23..24, y=15..16)
    cv.set(14, 15, cv.c("maple", 3))
    cv.set(15, 15, cv.c("wood", 2))
    cv.set(14, 16, cv.c("maple", 2))
    cv.set(15, 16, cv.c("darkwood", 2))

    cv.set(23, 15, cv.c("maple", 2))
    cv.set(24, 15, cv.c("darkwood", 2))
    cv.set(23, 16, cv.c("wood", 2))
    cv.set(24, 16, cv.c("darkwood", 1))

    # Carved soban front apron (y=14, x=14..24)
    cv.hline(14, 24, 14, cv.c("maple", 2))
    cv.set(18, 14, cv.c("soil", 2))  # central arch cutout showing shaded slat
    cv.set(19, 14, cv.c("soil", 2))
    cv.set(20, 14, cv.c("soil", 2))

    # Lacquered soban tray top with raised gallery rim (x=13..25, y=8..13)
    cv.hline(13, 25, 8, cv.c("maple", 4))
    cv.set(25, 8, cv.c("maple", 3))
    for y in range(9, 13):
        cv.set(13, y, cv.c("maple", 4))
        for x in range(14, 25):
            cv.set(x, y, cv.c("maple", 2) if (x + y) % 4 == 0 else cv.c("wood", 2))
        cv.set(25, y, cv.c("maple", 2))
    cv.hline(13, 25, 13, cv.c("maple", 3))
    cv.set(13, 13, cv.c("cha", 5))
    cv.set(25, 13, cv.c("maple", 2))

    # --- Plump White Porcelain Makgeolli Jug on Soban Left (x=15..18, y=5..11) ---
    cv.set(16, 5, cv.c("white", 6))   # flared ceramic mouth
    cv.set(17, 5, cv.c("cream", 4))
    cv.set(16, 6, cv.c("yellow", 4))  # straw neck cord tie
    cv.set(17, 6, cv.c("cha", 5))
    cv.set(15, 7, cv.c("white", 6))   # sloping shoulders
    cv.set(16, 7, cv.c("white", 6))
    cv.set(17, 7, cv.c("cream", 5))
    cv.set(18, 7, cv.c("cream", 3))

    cv.set(15, 8, cv.c("white", 6))   # upper belly
    cv.set(16, 8, cv.c("white", 5))
    cv.set(17, 8, cv.c("cream", 4))
    cv.set(18, 8, cv.c("cream", 3))

    cv.set(15, 9, cv.c("white", 5))   # smooth white Joseon baekja glaze
    cv.set(16, 9, cv.c("cream", 5))
    cv.set(17, 9, cv.c("cream", 4))
    cv.set(18, 9, cv.c("cream", 2))

    cv.set(15, 10, cv.c("cream", 4))  # lower belly
    cv.set(16, 10, cv.c("cream", 4))
    cv.set(17, 10, cv.c("cream", 3))
    cv.set(18, 10, cv.c("cream", 2))

    cv.set(16, 11, cv.c("cream", 3))  # foot + contact shadow on soban
    cv.set(17, 11, cv.c("darkwood", 1))

    # --- Two Makgeolli Drinking Bowls & Golden Pajeon Side Dish on Soban (x=19..24, y=9..12) ---
    # Bowl 1 (x=20..21, y=9..10)
    cv.set(20, 9, cv.c("white", 6))
    cv.set(21, 9, cv.c("cream", 4))
    cv.set(20, 10, cv.c("cha", 6))
    cv.set(21, 10, cv.c("cha", 4))
    # Bowl 2 (x=22..23, y=10..11)
    cv.set(22, 10, cv.c("white", 6))
    cv.set(23, 10, cv.c("cream", 4))
    cv.set(22, 11, cv.c("cha", 6))
    cv.set(23, 11, cv.c("cha", 4))
    # Small ceramic dish of golden pajeon scallion pancake (x=19..21, y=11..12)
    cv.set(19, 11, cv.c("yellow", 5))
    cv.set(20, 11, cv.c("green", 4))
    cv.set(19, 12, cv.c("orange", 4))
    cv.set(20, 12, cv.c("yellow", 4))
    cv.set(21, 12, cv.c("cream", 3))

    return cv.im


# =============================================================================
# 5. VERIFICATION GATES & 4X COMPOSITE PREVIEW
# =============================================================================

def verify_seams_and_overlays(
    roof_l: Image.Image,
    roof_m: Image.Image,
    roof_r: Image.Image,
    bay_l: Image.Image,
    bay_m: Image.Image,
    bay_r: Image.Image,
    overlays: list[tuple[str, Image.Image]],
) -> dict[str, object]:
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

    seam_diffs = 0
    for label, col_a, col_b in h_pairs:
        diff_rows = int((col_a != col_b).any(axis=1).sum())
        seam_diffs += diff_rows
        print(f"  SEAM  {label:<24} diffRows={diff_rows}")
        if diff_rows != 0:
            raise ValueError(f"Horizontal seam failure on {label}: diffRows={diff_rows}")

    v_alpha_diffs = 0
    for label, top_a, bot_a in v_pairs:
        v_diff = int(((top_a == 255) != (bot_a == 255)).sum())
        v_alpha_diffs += v_diff
        print(f"  VJOIN {label:<24} alphaDiffCols={v_diff}")
        if v_diff != 0:
            raise ValueError(f"Vertical alpha seam failure on {label}: alphaDiffCols={v_diff}")

    overlay_transparency: dict[str, float] = {}
    for fname, im in overlays:
        if im.size != (16, 32):
            raise ValueError(f"{fname}: expected (16, 32), got {im.size}")
        arr = np.asarray(im)
        alpha = arr[:, :, 3]
        total_px = 16 * 32
        trans_px = int((alpha == 0).sum())
        trans_ratio = trans_px / total_px
        overlay_transparency[fname] = trans_ratio

        if trans_ratio < 0.45:
            raise ValueError(f"{fname}: transparent ratio {trans_ratio:.3f} < 0.45")
        if int(alpha[0, :].sum()) != 0:
            raise ValueError(f"{fname}: top row y=0 must be transparent")
        if int(alpha[:, 0].sum()) != 0 or int(alpha[:, 15].sum()) != 0:
            raise ValueError(f"{fname}: side border columns x=0 and x=15 must be transparent")
        if int(alpha[18:, :].sum()) != 0:
            raise ValueError(f"{fname}: rows y=18..31 must stay transparent to preserve counter front lip & skirt")

        print(f"  OVLAY {fname:<28} transparent={trans_px}/{total_px} ({trans_ratio * 100:.1f}%)")

    return {
        "seamDiffRows": seam_diffs,
        "verticalAlphaDiffs": v_alpha_diffs,
        "overlayTransparency": overlay_transparency,
    }


def build_preview_4x(
    roof_l: Image.Image,
    roof_m: Image.Image,
    roof_r: Image.Image,
    bay_l: Image.Image,
    bay_m: Image.Image,
    bay_r: Image.Image,
    overlays: list[tuple[str, Image.Image]],
    pyeongsang: Image.Image,
    out_path: Path,
) -> tuple[int, int]:
    """Build 4x nearest-neighbor composite preview showing:
      - Top Left: 4x3 assembled Joseon stall with all 4 overlays composited
      - Top Center: 32x32 pyeongsang on dark neutral courtyard ground
      - Top Right: Bare 4x3 assembled base stall (seam verification view)
      - Bottom Strip: Raw transparent overlays + raw 32x32 pyeongsang + raw modules on 2-tone dark checker
    """
    w1x, h1x = 184, 114
    canvas = Image.new("RGBA", (w1x, h1x), GROUND_BG)
    draw = ImageDraw.Draw(canvas)

    # Top half: dark neutral courtyard ground with subtle earthy speckles
    for y in range(0, 58):
        for x in range(0, w1x):
            if (x * 7 + y * 13) % 29 == 0:
                canvas.putpixel((x, y), (58, 52, 46, 255))
            elif (x * 11 + y * 5) % 37 == 0:
                canvas.putpixel((x, y), (47, 42, 37, 255))

    roof_row = [roof_l, roof_m, roof_m, roof_r]
    bay_row = [bay_l, bay_m, bay_m, bay_r]

    # 1) Top-Left (x=4..67, y=5..52): 4x3 Assembled Stall WITH Overlays
    for col, tile in enumerate(roof_row):
        canvas.alpha_composite(tile, (4 + col * 16, 5))
    for col, tile in enumerate(bay_row):
        canvas.alpha_composite(tile, (4 + col * 16, 21))
    for col, (_, ov_im) in enumerate(overlays):
        canvas.alpha_composite(ov_im, (4 + col * 16, 21))

    # 2) Top-Center (x=76..107, y=21..52): 32x32 Pyeongsang in courtyard context
    canvas.alpha_composite(pyeongsang, (76, 21))

    # 3) Top-Right (x=116..179, y=5..52): Bare 4x3 Assembled Stall (clean seam view)
    for col, tile in enumerate(roof_row):
        canvas.alpha_composite(tile, (116 + col * 16, 5))
    for col, tile in enumerate(bay_row):
        canvas.alpha_composite(tile, (116 + col * 16, 21))

    # Divider line at y=58
    draw.line([(0, 58), (w1x - 1, 58)], fill=(32, 29, 27, 255))

    # Bottom strip (y=59..113): 2-tone dark neutral checker showing raw alpha bounds
    for y in range(59, h1x):
        for x in range(0, w1x):
            canvas.putpixel((x, y), CHECKER_A if ((x // 2 + y // 2) % 2 == 0) else CHECKER_B)

    # Raw transparent overlays (4 x 16x32)
    for idx, (_, ov_im) in enumerate(overlays):
        canvas.alpha_composite(ov_im, (4 + idx * 19, 69))

    # Raw 32x32 pyeongsang
    canvas.alpha_composite(pyeongsang, (84, 69))

    # Raw structural tiles separated by 2px gaps (x=124..175)
    struct_roofs = [roof_l, roof_m, roof_r]
    struct_bays = [bay_l, bay_m, bay_r]
    for idx, r_im in enumerate(struct_roofs):
        canvas.alpha_composite(r_im, (124 + idx * 18, 61))
    for idx, b_im in enumerate(struct_bays):
        canvas.alpha_composite(b_im, (124 + idx * 18, 79))

    preview_4x = canvas.resize((w1x * 4, h1x * 4), resample=Image.Resampling.NEAREST)
    preview_4x.save(out_path)
    return (w1x * 4, h1x * 4)


def main() -> None:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    pal = load_palette(PALETTE_PATH)

    roof_l, roof_m, roof_r = build_roof_parts(pal)
    bay_l, bay_m, bay_r = build_bay_parts(pal)

    overlays: list[tuple[str, Image.Image]] = [
        ("jb-stall2-ov-pots.png", build_ov_pots(pal)),
        ("jb-stall2-ov-cloth.png", build_ov_cloth(pal)),
        ("jb-stall2-ov-fish.png", build_ov_fish(pal)),
        ("jb-stall2-ov-gookbap.png", build_ov_gookbap(pal)),
    ]
    pyeongsang = build_seat_pyeongsang(pal)

    all_parts: list[tuple[str, Image.Image]] = [
        ("jb-stall2-roof-l.png", roof_l),
        ("jb-stall2-roof-m.png", roof_m),
        ("jb-stall2-roof-r.png", roof_r),
        ("jb-stall2-bay-l.png", bay_l),
        ("jb-stall2-bay-m.png", bay_m),
        ("jb-stall2-bay-r.png", bay_r),
        *overlays,
        ("jb-stall2-seat-pyeongsang.png", pyeongsang),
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
        trans_pct = (total_px - rep.opaque_pixels) * 100.0 / total_px
        print(
            f"  PART  {fname:<32} {rep.width:2d}x{rep.height:<2d} "
            f"ok={str(rep.ok):<5} opaque={rep.opaque_pixels:3d}/{total_px:<4d} "
            f"trans={trans_pct:5.1f}% uniq={rep.unique_colors:2d} "
            f"pv={rep.palette_violations} av={rep.alpha_violations} "
            f"pb={rep.pure_black_pixels} dark0={rep.interior_dark0_ratio:.3f} sha={sha}"
        )
        if not rep.ok or rep.palette_violations != 0 or rep.alpha_violations != 0 or rep.pure_black_pixels != 0:
            raise ValueError(f"Mechanical verification failed for {fname}: {rep.errors}")

    verify_seams_and_overlays(roof_l, roof_m, roof_r, bay_l, bay_m, bay_r, overlays)

    preview_path = OUT_DIR / "preview_4x.png"
    pw, ph = build_preview_4x(
        roof_l, roof_m, roof_r, bay_l, bay_m, bay_r, overlays, pyeongsang, preview_path
    )
    print(f"Saved 4x composite preview: {preview_path} ({pw}x{ph})")


if __name__ == "__main__":
    main()
