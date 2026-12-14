#!/usr/bin/env python3
"""Generate complete 11-part 2-Layer Modular Stall Kit for `jp_city` Shinto
shrine juyosho booths (`jp_shrine2`, prefix `jp-shrine2`) in strict 3/4
Orthographic RPG top-down pixel art.

Outputs inside:
  parts/jp-shrine2-roof-l.png        (16x16)
  parts/jp-shrine2-roof-m.png        (16x16)
  parts/jp-shrine2-roof-r.png        (16x16)
  parts/jp-shrine2-bay-l.png         (16x32)
  parts/jp-shrine2-bay-m.png         (16x32)
  parts/jp-shrine2-bay-r.png         (16x32)
  parts/jp-shrine2-ov-omamori.png    (16x32, transparent upper overlay)
  parts/jp-shrine2-ov-hamaya.png     (16x32, transparent upper overlay)
  parts/jp-shrine2-ov-omikuji.png    (16x32, transparent upper overlay)
  parts/jp-shrine2-ov-ema.png        (16x32, transparent upper overlay)
  parts/jp-shrine2-seat-teabench.png (32x32, lower courtyard snap)
  preview_4x.png                     (4x nearest-neighbor composite preview)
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
    "scratch/wave2c_draw/jp_shrine2"
)
PARTS_DIR = OUT_DIR / "parts"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)
GROUND_BG: RGBA = (58, 52, 46, 255)
GROUND_BG_ALT: RGBA = (64, 58, 51, 255)
CHECKER_A: RGBA = (48, 44, 40, 255)
CHECKER_B: RGBA = (56, 51, 46, 255)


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
# 1. ROOF PARTS: jp-shrine2-roof-l, jp-shrine2-roof-m, jp-shrine2-roof-r (16x16)
# =============================================================================

def _roof_mid_grid(pal: LoadedPalette) -> list[list[RGBA]]:
    """Build 16x16 RGBA grid for `jp-shrine2-roof-m` with exact `col[15] == col[0]`.

    Uses a 4px `[P, H, S, P]` hon-gawara tile period:
      u=0 (x=0,4,8,12): concave hira-gawara pan P
      u=1 (x=1,5,9,13): convex maru-gawara ridge roll NW highlight H
      u=2 (x=2,6,10,14): maru-gawara roll right shadow S
      u=3 (x=3,7,11,15): concave hira-gawara pan P (identical to u=0 -> col[15] == col[0])
    """
    R = pal.ramps
    kw = [rgba(c) for c in R["kawara"]]
    ib = [rgba(c) for c in R["ibushi"]]
    dw = [rgba(c) for c in R["darkwood"]]
    mp = [rgba(c) for c in R["maple"]]
    org = [rgba(c) for c in R["orange"]]
    yel = [rgba(c) for c in R["yellow"]]
    cha = [rgba(c) for c in R["cha"]]
    wh = [rgba(c) for c in R["white"]]
    cr = [rgba(c) for c in R["cream"]]

    grid: list[list[RGBA]] = [[TRANSPARENT for _ in range(16)] for _ in range(16)]

    # y=0: transparent sky margin above 0-degree horizontal ridge
    # y=1..3: 0-degree horizontal oomune kawara ridge beam with noshi-gawara courses
    for x in range(16):
        if x in (4, 12):
            grid[1][x] = kw[1]
            grid[2][x] = kw[4]
            grid[3][x] = kw[1]
        elif x in (5, 13):
            grid[1][x] = kw[2]
            grid[2][x] = ib[6]
            grid[3][x] = kw[3]
        else:
            grid[1][x] = kw[1]
            grid[2][x] = kw[5]
            grid[3][x] = kw[2]

    # y=4..10: pitched dark kawara roof slope with vertical maru-gawara rolls & horizontal tile laps
    # Row shading shifts gradually from sunlit upper slope (y=4..6) to deeper lower slope (y=7..10)
    slope_specs = [
        # (y, pan_col, roll_hi, roll_sh)
        (4, kw[3], kw[5], kw[2]),
        (5, kw[4], ib[6], kw[2]),
        (6, kw[2], kw[4], kw[1]),  # horizontal tile course overlap step
        (7, kw[3], kw[5], kw[2]),
        (8, kw[3], ib[5], kw[2]),
        (9, kw[1], kw[3], kw[1]),  # second horizontal course overlap step
        (10, kw[2], kw[4], kw[1]),
    ]
    for y, pan_c, hi_c, sh_c in slope_specs:
        for x in range(16):
            u = x % 4
            if u in (0, 3):
                grid[y][x] = pan_c
            elif u == 1:
                grid[y][x] = hi_c
            else:
                grid[y][x] = sh_c

    # y=11: nokimaru-gawara round eave tiles & scalloped drip edge
    for x in range(16):
        u = x % 4
        if u in (0, 3):
            grid[11][x] = kw[1]
        elif u == 1:
            grid[11][x] = ib[5]
        else:
            grid[11][x] = kw[3]

    # y=12..13: vermilion lacquered shrine eave beam trim (shu-nuri keta) with golden kanagu studs
    for x in range(16):
        if x in (3, 11):
            grid[12][x] = mp[3]
            grid[13][x] = mp[2]
        elif x in (7,):
            grid[12][x] = mp[5]
            grid[13][x] = org[5]  # golden kazari-kanagu shrine bracket stud
        elif x in (4, 12):
            grid[12][x] = mp[5]
            grid[13][x] = mp[3]
        else:
            grid[12][x] = mp[4]
            grid[13][x] = mp[3]

    # y=14..15: braided golden-straw shimenawa sacred rope + crisp white shide top tabs under eave
    # Symmetric around seam: x=0 and x=15 both yellow[4] on y=14, and both dw[2] on y=15
    for x in range(16):
        u = x % 4
        if u in (0, 3):
            grid[14][x] = yel[4]
        elif u == 1:
            grid[14][x] = yel[5]
        else:
            grid[14][x] = cha[5]

        if x in (5, 11):
            grid[15][x] = wh[6]   # crisp white shide paper fold top
        elif x in (6, 12):
            grid[15][x] = cr[4]   # shide paper fold shadow
        elif u == 1:
            grid[15][x] = cha[4]  # lower belly of twisted shimenawa rope
        else:
            grid[15][x] = dw[2]   # deep recessed eave shadow

    for y in range(16):
        if grid[y][15] != grid[y][0]:
            raise ValueError(f"roof-m seam mismatch at row {y}: {grid[y][15]} != {grid[y][0]}")

    return grid


def build_roof_parts(pal: LoadedPalette) -> tuple[Image.Image, Image.Image, Image.Image]:
    R = pal.ramps
    kw = [rgba(c) for c in R["kawara"]]
    ib = [rgba(c) for c in R["ibushi"]]
    dw = [rgba(c) for c in R["darkwood"]]
    mp = [rgba(c) for c in R["maple"]]
    org = [rgba(c) for c in R["orange"]]
    yel = [rgba(c) for c in R["yellow"]]
    cha = [rgba(c) for c in R["cha"]]

    mid_grid = _roof_mid_grid(pal)

    # 1) jp-shrine2-roof-m.png (16x16)
    im_m = Image.new("RGBA", (16, 16), TRANSPARENT)
    px_m = im_m.load()
    for y in range(16):
        for x in range(16):
            px_m[x, y] = mid_grid[y][x]

    # 2) jp-shrine2-roof-l.png (16x16)
    # x=0 transparent; x=1..3 left kawara keraba gable verge + vermilion bargeboard; x=4..15 matches mid_grid
    im_l = Image.new("RGBA", (16, 16), TRANSPARENT)
    px_l = im_l.load()
    for y in range(1, 16):
        for x in range(3, 16):
            px_l[x, y] = mid_grid[y][x]

    # Left onigawara ridge finial cap (y=1..3, x=1..3)
    px_l[1, 1] = kw[1]
    px_l[2, 1] = ib[5]
    px_l[3, 1] = kw[2]

    px_l[1, 2] = kw[2]
    px_l[2, 2] = ib[6]
    px_l[3, 2] = org[4]  # small bronze ridge-end crest glint

    px_l[1, 3] = kw[1]
    px_l[2, 3] = kw[4]
    px_l[3, 3] = kw[2]

    # Left vertical keraba verge tile & sunlit vermilion trim strip (y=4..11, x=1..2)
    for y in range(4, 12):
        px_l[1, y] = kw[1]
        px_l[2, y] = ib[5] if y not in (6, 9) else kw[3]

    # Left vermilion eave beam end-cap with brass corner kanagu (y=12..13, x=1..3)
    px_l[1, 12] = mp[2]
    px_l[2, 12] = org[5]
    px_l[3, 12] = mp[5]

    px_l[1, 13] = mp[1]
    px_l[2, 13] = mp[4]
    px_l[3, 13] = mp[3]

    # Left vermilion pillar bracket & shimenawa tie knot (y=14..15, x=1..3)
    px_l[1, 14] = dw[1]
    px_l[2, 14] = mp[4]
    px_l[3, 14] = yel[5]

    px_l[1, 15] = dw[1]
    px_l[2, 15] = mp[3]
    px_l[3, 15] = mp[2]

    # 3) jp-shrine2-roof-r.png (16x16)
    # x=0..14 solid for y=1..15, x=15 transparent; x=0..11 matches mid_grid (preserving col[0] == mid[15])
    im_r = Image.new("RGBA", (16, 16), TRANSPARENT)
    px_r = im_r.load()
    for y in range(1, 16):
        for x in range(0, 13):
            px_r[x, y] = mid_grid[y][x]

    # Subtle SE right-side shade on rightmost tile roll (x=9..11) while keeping x=0..8 untouched
    shade_lut = {
        ib[6]: kw[5],
        ib[5]: kw[4],
        kw[5]: kw[4],
        kw[4]: kw[3],
        kw[3]: kw[2],
    }
    for y in range(2, 12):
        for x in range(9, 12):
            cur = px_r[x, y]
            if cur in shade_lut:
                px_r[x, y] = shade_lut[cur]

    # Right onigawara ridge finial cap (y=1..3, x=12..14)
    px_r[12, 1] = kw[1]
    px_r[13, 1] = kw[3]
    px_r[14, 1] = kw[0]

    px_r[12, 2] = org[3]
    px_r[13, 2] = kw[4]
    px_r[14, 2] = kw[1]

    px_r[12, 3] = kw[1]
    px_r[13, 3] = kw[2]
    px_r[14, 3] = kw[0]

    # Right vertical keraba verge tile shaded (y=4..11, x=13..14)
    for y in range(4, 12):
        px_r[12, y] = kw[2] if y not in (6, 9) else kw[1]
        px_r[13, y] = kw[3] if y not in (6, 9) else kw[1]
        px_r[14, y] = kw[0]

    # Right vermilion eave beam end-cap with shaded brass kanagu (y=12..13, x=12..14)
    px_r[12, 12] = mp[3]
    px_r[13, 12] = org[4]
    px_r[14, 12] = mp[1]

    px_r[12, 13] = mp[2]
    px_r[13, 13] = mp[2]
    px_r[14, 13] = dw[1]

    # Right vermilion pillar bracket & shimenawa end knot (y=14..15, x=12..14)
    px_r[12, 14] = cha[5]
    px_r[13, 14] = mp[3]
    px_r[14, 14] = dw[1]

    px_r[12, 15] = mp[2]
    px_r[13, 15] = mp[2]
    px_r[14, 15] = dw[1]

    return im_l, im_m, im_r


# =============================================================================
# 2. BAY PARTS: jp-shrine2-bay-l, jp-shrine2-bay-m, jp-shrine2-bay-r (16x32)
# =============================================================================

def _bay_mid_grid(pal: LoadedPalette) -> list[list[RGBA]]:
    """Build 16x32 RGBA grid for `jp-shrine2-bay-m` with exact `col[15] == col[0]`.

    Architecture zones:
      y=0..1:   upper eave shadow & vermilion uchinori lintel beam
      y=2..4:   shadowed shrine booth ceiling recess (high contrast for white shide/plaques)
      y=5..12:  recessed warm washi shoji sliding lattice screen backdrop (4px kumiko cells)
      y=13..18: pale hinoki cypress counter top + sunlit front overhang lip at y=18
      y=19..28: vermilion-framed pale hinoki cypress vertical wainscot paneling
      y=29..30: carved grey granite foundation plinth (kazura-ishi)
      y=31:     grounded contact shadow
    """
    R = pal.ramps
    dw = [rgba(c) for c in R["darkwood"]]
    wd = [rgba(c) for c in R["wood"]]
    ced = [rgba(c) for c in R["cedar"]]
    cha = [rgba(c) for c in R["cha"]]
    yel = [rgba(c) for c in R["yellow"]]
    mp = [rgba(c) for c in R["maple"]]
    org = [rgba(c) for c in R["orange"]]
    st = [rgba(c) for c in R["stone"]]
    pv = [rgba(c) for c in R["pavement"]]

    grid: list[list[RGBA]] = [[TRANSPARENT for _ in range(16)] for _ in range(32)]

    # y=0: deep eave shadow under shimenawa
    # y=1: slim vermilion upper lintel rail (uchinori-nuki)
    for x in range(16):
        grid[0][x] = dw[1]
        grid[1][x] = mp[2] if x in (2, 6, 10, 14) else mp[3]

    # y=2..4: recessed dark timber ceiling cavity behind upper opening
    for y in (2, 3, 4):
        for x in range(16):
            if y == 2:
                grid[y][x] = dw[1]
            elif y == 3:
                grid[y][x] = wd[1] if x in (2, 6, 10, 14) else dw[2]
            else:
                grid[y][x] = cha[3] if x not in (2, 6, 10, 14) else dw[3]  # top shoji frame rail

    # y=5..12: recessed warm translucent shoji lattice screen backdrop
    # Vertical kumiko bars at x in {2, 6, 10, 14}; horizontal kumiko bars at y in {8, 11}
    # Paper cell pattern for (x=15, 0, 1, 2) -> [P_A, P_A, P_B, BAR] => col[15] == col[0] == P_A!
    v_bars = {2, 6, 10, 14}
    rhs_cell = {1, 5, 9, 13}
    h_bars = {8, 11}
    for y in range(5, 13):
        for x in range(16):
            if y in h_bars and x in v_bars:
                grid[y][x] = cha[4]
            elif y in h_bars or x in v_bars:
                grid[y][x] = cha[3]
            else:
                if y == 5:
                    grid[y][x] = ced[2] if x in rhs_cell else ced[3]
                elif x in rhs_cell:
                    grid[y][x] = ced[3]
                else:
                    grid[y][x] = ced[4]

    # y=13..18: pale hinoki cypress counter surface (y=13 back sill, y=14..17 counter plane, y=18 front lip)
    for x in range(16):
        grid[13][x] = cha[4] if x not in (6, 14) else cha[3]
        grid[14][x] = yel[4] if x not in (3, 11) else cha[7]
        grid[15][x] = yel[5] if x not in (5, 6, 13) else yel[4]
        grid[16][x] = yel[4] if x not in (2, 10) else cha[7]
        grid[17][x] = cha[7] if x not in (4, 12) else cha[6]
        grid[18][x] = yel[5] if x not in (6, 14) else yel[4]

    # y=19: crisp cast shadow directly underneath overhanging y=18 hinoki counter lip
    for x in range(16):
        grid[19][x] = dw[1] if x in v_bars else dw[2]

    # y=20: vermilion lacquered upper apron rail with brass kugikakushi nail covers at x=4, 12
    for x in range(16):
        if x in (4, 12):
            grid[20][x] = org[5]
        elif x in (6, 14):
            grid[20][x] = mp[3]
        else:
            grid[20][x] = mp[4]

    # y=21..23: upper pale hinoki cypress vertical wainscot slats ([A, A, B, G] -> col[15]==col[0]==A)
    for y in range(21, 24):
        for x in range(16):
            if x in v_bars:
                grid[y][x] = cha[4]
            elif x in rhs_cell:
                grid[y][x] = cha[6]
            else:
                grid[y][x] = cha[7] if y < 23 else yel[4]

    # y=24: middle vermilion lacquered horizontal tie rail (nuki)
    for x in range(16):
        grid[24][x] = org[4] if x in (4, 12) else (mp[2] if x in v_bars else mp[3])

    # y=25..27: lower hinoki cypress vertical wainscot slats
    for y in range(25, 28):
        for x in range(16):
            if x in v_bars:
                grid[y][x] = cha[3]
            elif x in rhs_cell:
                grid[y][x] = cha[5]
            else:
                grid[y][x] = cha[6]

    # y=28: vermilion lower sill rail (dodai-nuki)
    for x in range(16):
        grid[28][x] = mp[2] if x in (6, 14) else mp[3]

    # y=29..30: carved grey granite stone plinth (kazura-ishi)
    for x in range(16):
        if x in (7,):
            grid[29][x] = st[2]
            grid[30][x] = st[1]
        else:
            grid[29][x] = st[4]
            grid[30][x] = st[2]

    # y=31: grounded contact shadow
    for x in range(16):
        grid[31][x] = pv[0]

    for y in range(32):
        if grid[y][15] != grid[y][0]:
            raise ValueError(f"bay-m seam mismatch at row {y}: {grid[y][15]} != {grid[y][0]}")

    return grid


def build_bay_parts(pal: LoadedPalette) -> tuple[Image.Image, Image.Image, Image.Image]:
    R = pal.ramps
    dw = [rgba(c) for c in R["darkwood"]]
    cha = [rgba(c) for c in R["cha"]]
    yel = [rgba(c) for c in R["yellow"]]
    mp = [rgba(c) for c in R["maple"]]
    org = [rgba(c) for c in R["orange"]]
    kuro = [rgba(c) for c in R["kuro"]]
    st = [rgba(c) for c in R["stone"]]
    pv = [rgba(c) for c in R["pavement"]]

    mid_grid = _bay_mid_grid(pal)

    # 1) jp-shrine2-bay-m.png (16x32)
    im_m = Image.new("RGBA", (16, 32), TRANSPARENT)
    px_m = im_m.load()
    for y in range(32):
        for x in range(16):
            px_m[x, y] = mid_grid[y][x]

    # 2) jp-shrine2-bay-l.png (16x32)
    # x=0 transparent; x=1..3 NW-lit vermilion lacquered shrine corner pillar; x=4..15 matches mid_grid
    im_l = Image.new("RGBA", (16, 32), TRANSPARENT)
    px_l = im_l.load()
    for y in range(32):
        for x in range(4, 16):
            px_l[x, y] = mid_grid[y][x]

    for y in range(32):
        if y in (0, 1):
            px_l[1, y] = dw[1]
            px_l[2, y] = mp[3] if y == 0 else mp[4]
            px_l[3, y] = mp[2] if y == 0 else mp[3]
        elif y == 2:
            # Black & gold decorative kanagu metal collar at upper pillar neck
            px_l[1, y] = kuro[1]
            px_l[2, y] = org[5]
            px_l[3, y] = kuro[2]
        elif 3 <= y <= 12:
            px_l[1, y] = mp[2]
            px_l[2, y] = mp[5] if y % 4 != 0 else mp[4]
            px_l[3, y] = mp[3]
            # 1px vertical pillar cast shadow onto interior ceiling/shoji at x=4
            if y >= 5:
                px_l[4, y] = cha[3] if y in (8, 11) else R_cedar_shadow(pal)
        elif 13 <= y <= 18:
            # Pale hinoki counter mortised cleanly into vermilion corner pillar
            px_l[1, y] = mp[2]
            if y == 13:
                px_l[2, y] = mp[4]
                px_l[3, y] = cha[4]
            elif y in (14, 15, 16):
                px_l[2, y] = mp[5]
                px_l[3, y] = yel[5] if y == 15 else yel[4]
            elif y == 17:
                px_l[2, y] = mp[4]
                px_l[3, y] = cha[7]
            else:  # y == 18 front overhang lip
                px_l[2, y] = yel[4]
                px_l[3, y] = yel[5]
        elif y == 19:
            px_l[1, y] = dw[1]
            px_l[2, y] = mp[2]
            px_l[3, y] = dw[2]
        elif y == 20:
            # Metal kanagu collar join with upper vermilion rail
            px_l[1, y] = kuro[1]
            px_l[2, y] = org[5]
            px_l[3, y] = mp[4]
        elif 21 <= y <= 27:
            px_l[1, y] = mp[2]
            px_l[2, y] = mp[4] if y != 24 else org[4]
            px_l[3, y] = mp[3]
        elif y in (28, 29, 30):
            # Carved granite pillar base block (soseki)
            px_l[1, y] = st[2]
            px_l[2, y] = st[5] if y == 28 else (st[4] if y == 29 else st[3])
            px_l[3, y] = st[4] if y == 28 else (st[3] if y == 29 else st[2])
        else:  # y == 31
            px_l[1, y] = pv[0]
            px_l[2, y] = pv[0]
            px_l[3, y] = pv[0]

    # 3) jp-shrine2-bay-r.png (16x32)
    # x=0..11 matches mid_grid (col[0] == mid[15]); x=12..14 SE-shaded vermilion corner pillar; x=15 transparent
    im_r = Image.new("RGBA", (16, 32), TRANSPARENT)
    px_r = im_r.load()
    for y in range(32):
        for x in range(0, 12):
            px_r[x, y] = mid_grid[y][x]

    for y in range(32):
        if y in (0, 1):
            px_r[12, y] = mp[2]
            px_r[13, y] = mp[1]
            px_r[14, y] = dw[1]
        elif y == 2:
            px_r[12, y] = kuro[2]
            px_r[13, y] = org[4]
            px_r[14, y] = kuro[1]
        elif 3 <= y <= 12:
            px_r[12, y] = mp[4] if y % 4 != 0 else mp[3]
            px_r[13, y] = mp[2]
            px_r[14, y] = dw[1]
        elif 13 <= y <= 18:
            if y == 13:
                px_r[12, y] = cha[3]
                px_r[13, y] = mp[3]
            elif y in (14, 15, 16):
                px_r[12, y] = yel[4] if y == 15 else cha[7]
                px_r[13, y] = mp[3]
            elif y == 17:
                px_r[12, y] = cha[6]
                px_r[13, y] = mp[2]
            else:  # y == 18 front overhang lip
                px_r[12, y] = yel[4]
                px_r[13, y] = cha[6]
            px_r[14, y] = dw[1]
        elif y == 19:
            px_r[12, y] = dw[2]
            px_r[13, y] = mp[1]
            px_r[14, y] = dw[1]
        elif y == 20:
            px_r[12, y] = mp[3]
            px_r[13, y] = org[4]
            px_r[14, y] = kuro[1]
        elif 21 <= y <= 27:
            px_r[12, y] = mp[3] if y != 24 else org[3]
            px_r[13, y] = mp[2]
            px_r[14, y] = dw[1]
        elif y in (28, 29, 30):
            px_r[12, y] = st[4] if y == 28 else (st[3] if y == 29 else st[2])
            px_r[13, y] = st[3] if y == 28 else (st[2] if y == 29 else st[1])
            px_r[14, y] = st[1]
        else:  # y == 31
            px_r[12, y] = pv[0]
            px_r[13, y] = pv[0]
            px_r[14, y] = pv[0]

    return im_l, im_m, im_r


def R_cedar_shadow(pal: LoadedPalette) -> RGBA:
    return rgba(pal.ramps["cedar"][2])


# =============================================================================
# 3. OVERLAYS (16x32 each, >= 45% transparent, aligned to y=0..8 & y=11..18)
# =============================================================================

def _draw_shide_zigzag(cv: Canvas, x0: int, y0: int) -> None:
    """Draw a crisp 3px-wide, 6px-tall stepped white shide lightning paper zigzag at (x0..x0+2, y0..y0+5)."""
    # Fold 1 (top-left tab)
    cv.set(x0 + 1, y0, cv.c("white", 6))
    cv.set(x0, y0 + 1, cv.c("white", 6))
    cv.set(x0 + 1, y0 + 1, cv.c("cream", 5))
    # Fold 2 (step right)
    cv.set(x0 + 1, y0 + 2, cv.c("white", 6))
    cv.set(x0 + 2, y0 + 2, cv.c("white", 5))
    cv.set(x0 + 1, y0 + 3, cv.c("cream", 4))
    cv.set(x0 + 2, y0 + 3, cv.c("white", 6))
    # Fold 3 (step left + flared bottom tail)
    cv.set(x0, y0 + 4, cv.c("white", 6))
    cv.set(x0 + 1, y0 + 4, cv.c("white", 5))
    cv.set(x0, y0 + 5, cv.c("cream", 5))


def build_ov_omamori(pal: LoadedPalette) -> Image.Image:
    """7. jp-shrine2-ov-omamori.png (16x32):
    Tiered red/navy/gold brocade omamori amulet display trays (y=11..17) +
    white shide paper zigzag under eave (y=1..7). Spans x=4..14 so it fits both
    `bay-m` and `bay-l` cleanly.
    """
    cv = Canvas(16, 32, pal)

    # --- Upper Eave (y=1..7, x=4..14): Straw rope tie + two crisp white shide zigzags ---
    cv.hline(4, 14, 1, cv.c("yellow", 4))
    cv.set(6, 1, cv.c("yellow", 5))
    cv.set(11, 1, cv.c("yellow", 5))
    _draw_shide_zigzag(cv, 5, 2)
    _draw_shide_zigzag(cv, 11, 2)

    # --- Counter (y=11..17, x=4..14): 2-Tier Hinoki Stand of Red / Navy / Gold Brocade Omamori ---
    # Back hinoki stand crest (y=11) + 3 upright brocade omamori pouches (y=11..13)
    cv.set(4, 12, cv.c("cha", 6))
    cv.set(14, 12, cv.c("cha", 4))

    # Upper-left amulet (x=5..6, y=11..13): Crimson/vermilion brocade + gold cord knot
    cv.set(5, 11, cv.c("yellow", 5))
    cv.set(6, 11, cv.c("red", 4))
    cv.set(5, 12, cv.c("red", 4))
    cv.set(6, 12, cv.c("maple", 4))
    cv.set(5, 13, cv.c("red", 3))
    cv.set(6, 13, cv.c("orange", 5))  # gold brocade crest

    # Upper-center amulet (x=8..10, y=11..13): Deep indigo/navy brocade + white/gold agemaki bow
    cv.set(8, 11, cv.c("navy", 4))
    cv.set(9, 11, cv.c("white", 6))
    cv.set(10, 11, cv.c("navy", 3))
    cv.set(8, 12, cv.c("blue", 4))
    cv.set(9, 12, cv.c("yellow", 5))  # woven gold seal strip
    cv.set(10, 12, cv.c("navy", 2))
    cv.set(8, 13, cv.c("navy", 3))
    cv.set(9, 13, cv.c("navy", 4))
    cv.set(10, 13, cv.c("navy", 2))

    # Upper-right amulet (x=12..13, y=11..13): Golden silk kinpu amulet + crimson knot
    cv.set(12, 11, cv.c("red", 4))
    cv.set(13, 11, cv.c("orange", 5))
    cv.set(12, 12, cv.c("yellow", 5))
    cv.set(13, 12, cv.c("orange", 4))
    cv.set(12, 13, cv.c("orange", 5))
    cv.set(13, 13, cv.c("orange", 3))

    # Hinoki middle step divider bar (y=13..14)
    cv.set(7, 12, cv.c("cha", 5))
    cv.set(11, 12, cv.c("cha", 5))
    cv.set(4, 13, cv.c("cha", 6))
    cv.set(7, 13, cv.c("cha", 5))
    cv.set(11, 13, cv.c("cha", 5))
    cv.set(14, 13, cv.c("cha", 4))

    # Lower front tier of omamori amulets (y=14..15): Navy (x=5..6), Vermilion (x=8..10), Gold/White (x=12..13)
    cv.set(4, 14, cv.c("cha", 7))
    cv.set(5, 14, cv.c("blue", 4))
    cv.set(6, 14, cv.c("yellow", 5))
    cv.set(7, 14, cv.c("cha", 5))
    cv.set(8, 14, cv.c("red", 4))
    cv.set(9, 14, cv.c("white", 6))
    cv.set(10, 14, cv.c("maple", 3))
    cv.set(11, 14, cv.c("cha", 4))
    cv.set(12, 14, cv.c("yellow", 5))
    cv.set(13, 14, cv.c("orange", 5))
    cv.set(14, 14, cv.c("cha", 4))

    cv.set(4, 15, cv.c("cha", 6))
    cv.set(5, 15, cv.c("navy", 3))
    cv.set(6, 15, cv.c("navy", 2))
    cv.set(7, 15, cv.c("cha", 4))
    cv.set(8, 15, cv.c("maple", 4))
    cv.set(9, 15, cv.c("orange", 5))
    cv.set(10, 15, cv.c("maple", 2))
    cv.set(11, 15, cv.c("cha", 4))
    cv.set(12, 15, cv.c("orange", 4))
    cv.set(13, 15, cv.c("red", 4))
    cv.set(14, 15, cv.c("cha", 3))

    # Front hinoki display tray rim (y=16) + 1px counter contact shadow (y=17)
    cv.hline(4, 14, 16, cv.c("cha", 5))
    cv.set(4, 16, cv.c("cha", 6))
    cv.set(14, 16, cv.c("cha", 3))
    cv.hline(4, 14, 17, cv.c("darkwood", 1))

    return cv.im


def build_ov_hamaya(pal: LoadedPalette) -> Image.Image:
    """8. jp-shrine2-ov-hamaya.png (16x32):
    Upright white-feathered hamaya arrows & golden lucky kumade rake stand on
    counter (y=11..17) + ceremonial white shide & wooden fuda plaque under eave (y=1..7).
    """
    cv = Canvas(16, 32, pal)

    # --- Upper Eave (y=1..7): White shide paper (x=2..4) + hanging wooden hamaya fuda plaque (x=10..13) ---
    _draw_shide_zigzag(cv, 2, 1)

    cv.set(11, 1, cv.c("red", 4))
    cv.set(12, 1, cv.c("red", 3))
    cv.hline(10, 13, 2, cv.c("cha", 6))
    for y in range(3, 7):
        cv.set(10, y, cv.c("yellow", 5))
        cv.set(13, y, cv.c("cha", 5))
    cv.set(11, 3, cv.c("ink", 1))
    cv.set(12, 3, cv.c("yellow", 5))
    cv.set(11, 4, cv.c("yellow", 4))
    cv.set(12, 4, cv.c("ink", 2))
    cv.set(11, 5, cv.c("ink", 1))
    cv.set(12, 5, cv.c("yellow", 4))
    cv.set(11, 6, cv.c("yellow", 4))
    cv.set(12, 6, cv.c("red", 4))  # vermilion shrine seal stamp at bottom of fuda
    cv.hline(10, 13, 7, cv.c("cha", 4))

    # --- Counter Left (x=2..7, y=11..17): Upright White-Feathered Hamaya Arrows in Stand ---
    # 3 fanned pure-white feather fletchings (y=11..12)
    cv.set(2, 11, cv.c("white", 6))
    cv.set(3, 11, cv.c("cream", 5))
    cv.set(4, 11, cv.c("white", 6))
    cv.set(5, 11, cv.c("white", 5))
    cv.set(6, 11, cv.c("white", 6))
    cv.set(7, 11, cv.c("cream", 4))

    cv.set(2, 12, cv.c("white", 5))
    cv.set(3, 12, cv.c("red", 4))     # red silk shaft binding below feathers
    cv.set(4, 12, cv.c("white", 6))
    cv.set(5, 12, cv.c("orange", 5))  # miniature goldensuzu bell charm
    cv.set(6, 12, cv.c("red", 4))
    cv.set(7, 12, cv.c("cream", 4))

    # Converging golden-bamboo arrow shafts + mini ema tag (y=13..14)
    cv.set(3, 13, cv.c("yellow", 5))
    cv.set(4, 13, cv.c("white", 6))   # white paper streamer ribbon on hamaya
    cv.set(5, 13, cv.c("yellow", 4))
    cv.set(6, 13, cv.c("cha", 6))

    cv.set(3, 14, cv.c("maple", 4))   # vermilion arrow stand top rim
    cv.set(4, 14, cv.c("yellow", 5))
    cv.set(5, 14, cv.c("cha", 6))
    cv.set(6, 14, cv.c("maple", 3))

    # Vermilion-and-darkwood cylindrical hamaya stand (x=3..6, y=15..16) + shadow (y=17)
    cv.set(3, 15, cv.c("maple", 5))
    cv.set(4, 15, cv.c("maple", 4))
    cv.set(5, 15, cv.c("maple", 3))
    cv.set(6, 15, cv.c("maple", 2))

    cv.set(3, 16, cv.c("cha", 5))
    cv.set(4, 16, cv.c("maple", 3))
    cv.set(5, 16, cv.c("maple", 2))
    cv.set(6, 16, cv.c("darkwood", 2))
    cv.hline(3, 6, 17, cv.c("darkwood", 1))

    # --- Counter Right (x=8..14, y=11..17): Golden Lucky Kumade Bamboo Rake Stand ---
    # Fan-shaped golden bamboo rake tines (y=11..13, x=8..14)
    cv.set(9, 11, cv.c("yellow", 5))
    cv.set(10, 11, cv.c("orange", 5))
    cv.set(11, 11, cv.c("yellow", 5))
    cv.set(12, 11, cv.c("orange", 5))
    cv.set(13, 11, cv.c("orange", 4))

    cv.set(8, 12, cv.c("yellow", 5))
    cv.set(9, 12, cv.c("orange", 5))
    cv.set(10, 12, cv.c("red", 4))     # auspicious red/white/gold koban & tai centerpiece
    cv.set(11, 12, cv.c("white", 6))
    cv.set(12, 12, cv.c("yellow", 5))
    cv.set(13, 12, cv.c("orange", 4))
    cv.set(14, 12, cv.c("orange", 3))

    cv.set(8, 13, cv.c("orange", 4))
    cv.set(9, 13, cv.c("green", 4))   # lucky pine sprig accent
    cv.set(10, 13, cv.c("orange", 5))
    cv.set(11, 13, cv.c("red", 4))
    cv.set(12, 13, cv.c("green", 3))
    cv.set(13, 13, cv.c("orange", 4))
    cv.set(14, 13, cv.c("cha", 5))

    # Rake bamboo cross-tie & central handle into hinoki stand block (y=14..16)
    cv.set(9, 14, cv.c("orange", 4))
    cv.set(10, 14, cv.c("yellow", 5))
    cv.set(11, 14, cv.c("cha", 6))
    cv.set(12, 14, cv.c("orange", 4))
    cv.set(13, 14, cv.c("cha", 4))

    cv.set(9, 15, cv.c("cha", 6))
    cv.set(10, 15, cv.c("cha", 7))
    cv.set(11, 15, cv.c("yellow", 5))
    cv.set(12, 15, cv.c("cha", 5))
    cv.set(13, 15, cv.c("cha", 4))

    cv.set(9, 16, cv.c("cha", 5))
    cv.set(10, 16, cv.c("cha", 5))
    cv.set(11, 16, cv.c("cha", 4))
    cv.set(12, 16, cv.c("cha", 4))
    cv.set(13, 16, cv.c("cha", 3))
    cv.hline(9, 13, 17, cv.c("darkwood", 1))

    return cv.im


def build_ov_omikuji(pal: LoadedPalette) -> Image.Image:
    """9. jp-shrine2-ov-omikuji.png (16x32):
    Hexagonal wooden omikuji fortune draw box + small numbered timber drawers +
    coin dish on counter (y=11..17), plus vermilion-bordered omikuji sign & shide
    under eave (y=2..7).
    """
    cv = Canvas(16, 32, pal)

    # --- Upper Eave (y=2..7): Vermilion-bordered white おみくじ plaque (x=2..6) + white shide (x=11..13) ---
    cv.hline(2, 6, 2, cv.c("maple", 4))
    for y in range(3, 7):
        cv.set(2, y, cv.c("maple", 4))
        cv.set(3, y, cv.c("white", 6))
        cv.set(4, y, cv.c("ink", 1) if y in (3, 5) else cv.c("red", 4))
        cv.set(5, y, cv.c("cream", 5))
        cv.set(6, y, cv.c("maple", 3))
    cv.hline(2, 6, 7, cv.c("maple", 3))

    _draw_shide_zigzag(cv, 11, 2)

    # --- Counter Left (x=2..5, y=11..17): Faceted Hexagonal Wooden Omikuji Draw Box ---
    # y=11: hexagonal top cap with central draw hole & protruding bamboo stick tip
    cv.set(2, 11, cv.c("yellow", 4))
    cv.set(3, 11, cv.c("yellow", 5))
    cv.set(4, 11, cv.c("darkwood", 1))  # dispensing hole
    cv.set(5, 11, cv.c("cha", 5))

    # y=12..15: 3 vertical facets (sunlit left x=2, warm front x=3..4, shaded right x=5)
    for y in (12, 13, 14, 15):
        band = (y in (12, 15))
        cv.set(2, y, cv.c("cha", 6) if band else cv.c("yellow", 5))
        cv.set(3, y, cv.c("cha", 5) if band else cv.c("cha", 7))
        cv.set(4, y, cv.c("cha", 4) if band else cv.c("cha", 6))
        cv.set(5, y, cv.c("darkwood", 3) if band else cv.c("cha", 4))

    # y=16: hexagonal bottom bevel + y=17 shadow
    cv.set(2, 16, cv.c("cha", 5))
    cv.set(3, 16, cv.c("cha", 4))
    cv.set(4, 16, cv.c("cha", 3))
    cv.set(5, 16, cv.c("cha", 2))
    cv.hline(2, 5, 17, cv.c("darkwood", 1))

    # --- Counter Center (x=6..8, y=14..17): Small Vermilion Coin Offering Dish (Saisen-zara) ---
    cv.set(6, 14, cv.c("maple", 4))
    cv.set(7, 14, cv.c("yellow", 5))   # glinting 100-yen / 5-yen brass coin
    cv.set(8, 14, cv.c("maple", 3))

    cv.set(6, 15, cv.c("maple", 4))
    cv.set(7, 15, cv.c("white", 6))    # silver coin highlight
    cv.set(8, 15, cv.c("orange", 4))   # bronze coin

    cv.set(6, 16, cv.c("maple", 3))
    cv.set(7, 16, cv.c("maple", 2))
    cv.set(8, 16, cv.c("darkwood", 2))
    cv.hline(6, 8, 17, cv.c("darkwood", 1))

    # --- Counter Right (x=9..14, y=11..17): Small Numbered Timber Omikuji Drawers Cabinet ---
    # Top cornice of cedar drawer chest (y=11)
    cv.hline(9, 14, 11, cv.c("cha", 6))
    cv.set(9, 11, cv.c("yellow", 4))
    cv.set(14, 11, cv.c("cha", 4))

    # 2x2 / 3x2 grid of numbered timber drawers (y=12..15) with pale label tags & brass pulls
    # Upper drawer row (y=12..13)
    cv.set(9, 12, cv.c("cha", 6))
    cv.set(10, 12, cv.c("yellow", 5))  # numbered paper tag #1
    cv.set(11, 12, cv.c("cha", 4))     # vertical frame divider
    cv.set(12, 12, cv.c("yellow", 5))  # numbered paper tag #2
    cv.set(13, 12, cv.c("cha", 5))
    cv.set(14, 12, cv.c("cha", 3))

    cv.set(9, 13, cv.c("cha", 5))
    cv.set(10, 13, cv.c("darkwood", 2))  # tiny metal drawer pull
    cv.set(11, 13, cv.c("cha", 3))
    cv.set(12, 13, cv.c("darkwood", 2))  # tiny metal drawer pull
    cv.set(13, 13, cv.c("cha", 4))
    cv.set(14, 13, cv.c("cha", 2))

    # Lower drawer row (y=14..15)
    cv.set(9, 14, cv.c("cha", 6))
    cv.set(10, 14, cv.c("yellow", 4))  # numbered paper tag #3
    cv.set(11, 14, cv.c("cha", 4))
    cv.set(12, 14, cv.c("yellow", 4))  # numbered paper tag #4
    cv.set(13, 14, cv.c("cha", 5))
    cv.set(14, 14, cv.c("cha", 3))

    cv.set(9, 15, cv.c("cha", 5))
    cv.set(10, 15, cv.c("darkwood", 2))
    cv.set(11, 15, cv.c("cha", 3))
    cv.set(12, 15, cv.c("darkwood", 2))
    cv.set(13, 15, cv.c("cha", 4))
    cv.set(14, 15, cv.c("cha", 2))

    # Cabinet timber plinth (y=16) + contact shadow (y=17)
    cv.hline(9, 14, 16, cv.c("cha", 4))
    cv.set(9, 16, cv.c("cha", 5))
    cv.set(14, 16, cv.c("cha", 2))
    cv.hline(9, 14, 17, cv.c("darkwood", 1))

    return cv.im


def _draw_pentagonal_ema(cv: Canvas, cx: int, y_top: int, motif: str) -> None:
    """Draw a 5px-wide pentagonal wooden ema votive plaque centered at cx, spanning y_top..y_top+4."""
    # dy=0: crimson hanging cord tied through top roof peak
    cv.set(cx, y_top, cv.c("red", 4))
    # dy=1: 3px sloped dark-bark/hinoki ema roof gable
    cv.set(cx - 1, y_top + 1, cv.c("cha", 5))
    cv.set(cx, y_top + 1, cv.c("yellow", 5))
    cv.set(cx + 1, y_top + 1, cv.c("cha", 4))
    # dy=2: 5px wide pentagonal shoulders + upper painted motif
    cv.set(cx - 2, y_top + 2, cv.c("cha", 6))
    cv.set(cx - 1, y_top + 2, cv.c("yellow", 5))
    if motif == "horse":
        cv.set(cx, y_top + 2, cv.c("white", 6))
        cv.set(cx + 1, y_top + 2, cv.c("cha", 6))
    else:  # red torii + pine motif
        cv.set(cx, y_top + 2, cv.c("red", 4))
        cv.set(cx + 1, y_top + 2, cv.c("green", 4))
    cv.set(cx + 2, y_top + 2, cv.c("cha", 4))
    # dy=3: 5px wide plaque lower body
    cv.set(cx - 2, y_top + 3, cv.c("yellow", 5))
    if motif == "horse":
        cv.set(cx - 1, y_top + 3, cv.c("white", 6))
        cv.set(cx, y_top + 3, cv.c("white", 5))
        cv.set(cx + 1, y_top + 3, cv.c("orange", 4))
    else:
        cv.set(cx - 1, y_top + 3, cv.c("red", 4))
        cv.set(cx, y_top + 3, cv.c("yellow", 4))
        cv.set(cx + 1, y_top + 3, cv.c("red", 3))
    cv.set(cx + 2, y_top + 3, cv.c("cha", 5))
    # dy=4: bottom hinoki edge
    cv.set(cx - 2, y_top + 4, cv.c("cha", 5))
    cv.set(cx - 1, y_top + 4, cv.c("cha", 7))
    cv.set(cx, y_top + 4, cv.c("cha", 6))
    cv.set(cx + 1, y_top + 4, cv.c("cha", 5))
    cv.set(cx + 2, y_top + 4, cv.c("cha", 3))


def build_ov_ema(pal: LoadedPalette) -> Image.Image:
    """10. jp-shrine2-ov-ema.png (16x32):
    Pentagonal wooden ema votive plaques hanging on rack (y=2..8) + blank ema
    stack & suzuri inkstone with calligraphy brush on counter (y=11..17).
    Spans x=1..11 so it fits both `bay-m` and `bay-r` cleanly.
    """
    cv = Canvas(16, 32, pal)

    # --- Upper Eave (y=2..8, x=1..11): Vermilion/Hinoki Ema-kake Hanging Rack + 2 Pentagonal Ema ---
    cv.hline(1, 11, 2, cv.c("maple", 4))
    cv.set(1, 2, cv.c("maple", 5))
    cv.set(6, 2, cv.c("orange", 5))  # brass hook stud
    cv.set(11, 2, cv.c("maple", 3))

    # Left pentagonal ema plaque (x=1..5, y=3..7): sacred white shinme horse painting
    _draw_pentagonal_ema(cv, 3, 3, "horse")
    # Right pentagonal ema plaque staggered 1px lower (x=7..11, y=4..8): vermilion torii & pine painting
    cv.set(9, 3, cv.c("cha", 5))
    _draw_pentagonal_ema(cv, 9, 4, "torii")

    # --- Counter Left (x=1..6, y=12..17): Fresh Stack of Pentagonal Wooden Ema Plaques ---
    # Pentagonal pointed top edge facing viewer in 3/4 perspective (y=12..14)
    cv.set(3, 12, cv.c("yellow", 5))
    cv.set(4, 12, cv.c("red", 4))      # hanging red silk cord knot on top plaque

    cv.set(2, 13, cv.c("yellow", 5))
    cv.set(3, 13, cv.c("yellow", 5))
    cv.set(4, 13, cv.c("yellow", 4))
    cv.set(5, 13, cv.c("red", 3))      # red cord tail draped to side

    cv.set(1, 14, cv.c("yellow", 5))
    cv.set(2, 14, cv.c("cha", 7))
    cv.set(3, 14, cv.c("ink", 2))      # sample wish stroke / shrine stamp
    cv.set(4, 14, cv.c("yellow", 4))
    cv.set(5, 14, cv.c("cha", 6))
    cv.set(6, 14, cv.c("red", 4))

    # Stacked timber plaque thickness layers (y=15..16) + contact shadow (y=17)
    cv.set(1, 15, cv.c("cha", 6))
    cv.set(2, 15, cv.c("yellow", 4))
    cv.set(3, 15, cv.c("cha", 7))
    cv.set(4, 15, cv.c("cha", 6))
    cv.set(5, 15, cv.c("cha", 4))

    cv.set(1, 16, cv.c("cha", 5))
    cv.set(2, 16, cv.c("cha", 5))
    cv.set(3, 16, cv.c("cha", 4))
    cv.set(4, 16, cv.c("cha", 4))
    cv.set(5, 16, cv.c("cha", 3))
    cv.hline(1, 5, 17, cv.c("darkwood", 1))

    # --- Counter Right (x=7..11, y=11..17): Dark Slate Suzuri Inkstone + Bamboo Sumi Brush (Fude) ---
    # Angled bamboo calligraphy brush handle rising from brush rest (x=10..11, y=11..14)
    cv.set(11, 11, cv.c("yellow", 5))
    cv.set(10, 12, cv.c("cha", 7))
    cv.set(11, 12, cv.c("cha", 5))
    cv.set(10, 13, cv.c("cha", 6))
    cv.set(9, 14, cv.c("white", 6))    # white goat-hair brush tuft
    cv.set(8, 14, cv.c("ink", 1))      # sumi-dipped brush tip touching inkwell

    # Rectangular carved dark kuro-slate suzuri inkstone (x=7..10, y=13..16)
    cv.set(7, 13, cv.c("kuro", 4))
    cv.set(8, 13, cv.c("kuro", 3))
    cv.set(9, 13, cv.c("kuro", 3))

    cv.set(7, 14, cv.c("kuro", 4))
    # (8,14) is ink-dipped brush tip in the wet sumi pool; (9,14) is white brush tuft
    cv.set(10, 14, cv.c("kuro", 2))

    cv.set(7, 15, cv.c("kuro", 3))
    cv.set(8, 15, cv.c("kuro", 1))     # glossy sumi ink pool
    cv.set(9, 15, cv.c("kuro", 5))     # wet lacquer/ink specular highlight
    cv.set(10, 15, cv.c("kuro", 2))
    cv.set(11, 15, cv.c("red", 4))     # small vermilion hanko seal stick beside inkstone

    cv.set(7, 16, cv.c("kuro", 2))
    cv.set(8, 16, cv.c("kuro", 2))
    cv.set(9, 16, cv.c("kuro", 1))
    cv.set(10, 16, cv.c("kuro", 1))
    cv.set(11, 16, cv.c("maple", 2))
    cv.hline(7, 11, 17, cv.c("darkwood", 1))

    return cv.im


# =============================================================================
# 4. COURTYARD SNAP: jp-shrine2-seat-teabench.png (32x32)
# =============================================================================

def build_seat_teabench(pal: LoadedPalette) -> Image.Image:
    """11. jp-shrine2-seat-teabench.png (32x32, lower courtyard snap):
    3/4 orthographic vermilion-cloth shrine rest bench (x=2..21, y=11..25) +
    carved granite stone toro lantern corner with glowing hibukuro & mossy base
    (x=21..30, y=3..25) + grounded contact shadow (NO #000000).
    """
    cv = Canvas(32, 32, pal)

    # -------------------------------------------------------------------------
    # A. Grounded Contact Shadow Footprint (pavement[0] / asphalt[1], NO #000000)
    # -------------------------------------------------------------------------
    cv.rect(3, 23, 20, 25, cv.c("pavement", 0))
    cv.hline(2, 21, 24, cv.c("asphalt", 1))
    cv.rect(22, 23, 29, 25, cv.c("pavement", 0))
    cv.hline(21, 30, 24, cv.c("asphalt", 1))

    # -------------------------------------------------------------------------
    # B. Carved Granite Stone Toro Lantern Corner (x=21..30, y=3..24)
    # -------------------------------------------------------------------------
    # y=3..4: Hoju sacred jewel finial at lantern apex (x=25..26)
    cv.set(25, 3, cv.c("stone", 6))
    cv.set(26, 3, cv.c("stone", 4))
    cv.set(25, 4, cv.c("stone", 5))
    cv.set(26, 4, cv.c("stone", 3))

    # y=5..8: Flaring carved granite kasa umbrella roof with upturned warabite tips
    cv.hline(24, 27, 5, cv.c("stone", 5))
    cv.set(24, 5, cv.c("stone", 6))
    cv.set(27, 5, cv.c("stone", 3))

    cv.hline(22, 29, 6, cv.c("stone", 4))
    cv.set(22, 6, cv.c("stone", 6))
    cv.set(23, 6, cv.c("stone", 5))
    cv.set(28, 6, cv.c("stone", 3))
    cv.set(29, 6, cv.c("stone", 2))

    cv.set(21, 7, cv.c("stone", 6))  # upturned left warabite scroll tip
    cv.set(22, 7, cv.c("stone", 5))
    cv.set(23, 7, cv.c("stone", 5))
    cv.set(24, 7, cv.c("stone", 4))
    cv.set(25, 7, cv.c("stone", 4))
    cv.set(26, 7, cv.c("stone", 3))
    cv.set(27, 7, cv.c("stone", 3))
    cv.set(28, 7, cv.c("stone", 2))
    cv.set(29, 7, cv.c("stone", 2))
    cv.set(30, 7, cv.c("stone", 3))  # upturned right warabite scroll tip

    cv.hline(22, 29, 8, cv.c("stone", 1))
    cv.set(22, 8, cv.c("stone", 2))

    # y=9..12: Hibukuro fire box with stone corner mullions & warm glowing lantern flame
    for y in range(9, 13):
        cv.set(23, y, cv.c("stone", 5) if y < 12 else cv.c("stone", 4))
        cv.set(28, y, cv.c("stone", 2) if y < 12 else cv.c("stone", 1))
    # Lattice window & warm sacred flame glow (x=24..27, y=9..12)
    cv.set(24, 9, cv.c("stone", 3))
    cv.set(25, 9, cv.c("orange", 4))
    cv.set(26, 9, cv.c("orange", 3))
    cv.set(27, 9, cv.c("stone", 2))

    cv.set(24, 10, cv.c("orange", 5))
    cv.set(25, 10, cv.c("yellow", 5))
    cv.set(26, 10, cv.c("orange", 5))
    cv.set(27, 10, cv.c("orange", 3))

    cv.set(24, 11, cv.c("orange", 4))
    cv.set(25, 11, cv.c("yellow", 5))
    cv.set(26, 11, cv.c("orange", 4))
    cv.set(27, 11, cv.c("stone", 2))

    cv.hline(24, 27, 12, cv.c("stone", 3))

    # y=13..14: Chudai carved middle stone ledge (x=22..29)
    cv.hline(22, 29, 13, cv.c("stone", 5))
    cv.set(22, 13, cv.c("stone", 6))
    cv.set(28, 13, cv.c("stone", 3))
    cv.set(29, 13, cv.c("stone", 2))
    cv.hline(23, 28, 14, cv.c("stone", 2))
    cv.set(23, 14, cv.c("stone", 3))

    # y=15..20: Cylindrical granite sao shaft (x=24..27) with central carved nodal ring at y=17
    for y in range(15, 21):
        if y == 17:
            cv.set(24, y, cv.c("stone", 6))
            cv.set(25, y, cv.c("stone", 5))
            cv.set(26, y, cv.c("stone", 4))
            cv.set(27, y, cv.c("stone", 2))
        else:
            cv.set(24, y, cv.c("stone", 5))
            cv.set(25, y, cv.c("stone", 4))
            cv.set(26, y, cv.c("stone", 3))
            cv.set(27, y, cv.c("stone", 2))

    # y=21..24: Broad carved granite kiso pedestal base (x=22..29) with shrine moss accents
    cv.hline(23, 28, 21, cv.c("stone", 5))
    cv.set(27, 21, cv.c("moss", 4))
    cv.set(28, 21, cv.c("stone", 3))

    cv.hline(22, 29, 22, cv.c("stone", 4))
    cv.set(22, 22, cv.c("stone", 5))
    cv.set(23, 22, cv.c("moss", 4))
    cv.set(28, 22, cv.c("moss", 3))
    cv.set(29, 22, cv.c("stone", 2))

    cv.hline(22, 29, 23, cv.c("stone", 3))
    cv.set(22, 23, cv.c("moss", 3))
    cv.set(23, 23, cv.c("moss", 2))
    cv.set(28, 23, cv.c("stone", 2))
    cv.set(29, 23, cv.c("stone", 1))

    cv.hline(22, 29, 24, cv.c("stone", 1))
    cv.set(22, 24, cv.c("stone", 2))

    # -------------------------------------------------------------------------
    # C. Vermilion-Cloth Shrine Rest Bench (Shogi / Endai, x=2..21, y=11..24)
    # -------------------------------------------------------------------------
    # Exposed pale hinoki end-rails on left (x=2..3) and right (x=20..21), y=11..17
    for y in range(11, 17):
        cv.set(2, y, cv.c("yellow", 4) if y == 11 else cv.c("cha", 6))
        cv.set(3, y, cv.c("yellow", 5) if y == 11 else cv.c("cha", 7))
        cv.set(20, y, cv.c("cha", 7) if y == 11 else cv.c("cha", 5))
        cv.set(21, y, cv.c("cha", 5) if y == 11 else cv.c("cha", 4))
    cv.set(2, 17, cv.c("cha", 4))
    cv.set(3, 17, cv.c("cha", 5))
    cv.set(20, 17, cv.c("cha", 3))
    cv.set(21, 17, cv.c("cha", 2))

    # Vermilion cloth (shu-mousen) flat 3/4 seat surface (x=4..19, y=11..16)
    cv.hline(4, 19, 11, cv.c("maple", 5))
    cv.set(4, 11, cv.c("red", 4))
    cv.set(19, 11, cv.c("maple", 4))

    for y in range(12, 17):
        for x in range(4, 20):
            if x <= 9 and y <= 13:
                col = cv.c("red", 4) if (x + y) % 3 == 0 else cv.c("maple", 4)
            elif x >= 16 and y >= 15:
                col = cv.c("maple", 3)
            else:
                col = cv.c("maple", 4) if (x + y) % 2 == 0 else cv.c("red", 3)
            cv.set(x, y, col)

    # Woven straw round seat cushion (enza) on left of bench (x=5..9, y=12..15)
    cv.hline(6, 8, 12, cv.c("yellow", 5))
    cv.hline(5, 9, 13, cv.c("yellow", 4))
    cv.set(7, 13, cv.c("navy", 3))    # indigo center knot
    cv.hline(5, 9, 14, cv.c("cha", 6))
    cv.set(5, 14, cv.c("yellow", 4))
    cv.hline(6, 8, 15, cv.c("cha", 4))

    # Small dark-lacquer tea tray with green tea yunomi cup on right of bench (x=13..18, y=12..15)
    cv.hline(13, 18, 12, cv.c("darkwood", 3))
    cv.rect(13, 13, 18, 14, cv.c("darkwood", 2))
    cv.hline(13, 18, 15, cv.c("darkwood", 1))
    # White ceramic teacup with jade green tea (x=14..15, y=12..14)
    cv.set(14, 12, cv.c("white", 6))
    cv.set(15, 12, cv.c("green", 4))
    cv.set(14, 13, cv.c("cream", 5))
    cv.set(15, 13, cv.c("cream", 4))
    # Folded white omikuji paper slip & red cord on tray (x=17, y=13..14)
    cv.set(17, 13, cv.c("white", 6))
    cv.set(17, 14, cv.c("red", 4))

    # y=17: Crisp front fold highlight of draped vermilion mousen cloth (x=4..19)
    cv.hline(4, 19, 17, cv.c("red", 4))
    cv.set(18, 17, cv.c("maple", 4))
    cv.set(19, 17, cv.c("maple", 4))

    # y=18..20: Vertical hanging vermilion cloth skirt with pleats & gold corner cord knots
    for x in range(4, 20):
        pleat = x in (8, 12, 16)
        cv.set(x, 18, cv.c("maple", 2) if pleat else cv.c("maple", 3))
        cv.set(x, 19, cv.c("maple", 2) if (not pleat and x < 17) else cv.c("maple", 1))
        cv.set(x, 20, cv.c("maple", 1))
    cv.set(5, 19, cv.c("orange", 5))   # left golden silk corner tassel
    cv.set(18, 19, cv.c("orange", 4))  # right golden silk corner tassel

    # y=21..24: Timber bench legs & horizontal under-bench stretcher bar
    # Left leg assembly (x=3..5)
    for y in range(18, 25):
        if y >= 18:
            cv.set(3, y, cv.c("cha", 5) if y < 23 else cv.c("cha", 3))
        if y >= 21:
            cv.set(4, y, cv.c("cha", 3) if y < 24 else cv.c("darkwood", 1))
            cv.set(5, y, cv.c("cha", 2))
    # Center leg assembly (x=11..12)
    for y in range(21, 25):
        cv.set(11, y, cv.c("cha", 3) if y < 24 else cv.c("darkwood", 1))
        cv.set(12, y, cv.c("cha", 2))
    # Right leg assembly (x=18..20)
    for y in range(18, 25):
        if y >= 18:
            cv.set(20, y, cv.c("cha", 3) if y < 23 else cv.c("darkwood", 1))
        if y >= 21:
            cv.set(18, y, cv.c("cha", 3))
            cv.set(19, y, cv.c("cha", 2) if y < 24 else cv.c("darkwood", 1))
    # Stretcher rail at y=22
    cv.hline(6, 10, 22, cv.c("cha", 2))
    cv.hline(13, 17, 22, cv.c("cha", 2))

    return cv.im


# =============================================================================
# 5. VERIFICATION & 4X PREVIEW COMPOSITE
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

    total_h_diffs = 0
    for label, left_col, right_col in h_pairs:
        diff_rows = int((left_col != right_col).any(axis=1).sum())
        total_h_diffs += diff_rows
        print(f"  seam {label:<24} diffRows={diff_rows}")
        if diff_rows != 0:
            raise ValueError(f"Horizontal seam failure on {label}: {diff_rows} differing rows")

    total_v_diffs = 0
    for label, top_a, bot_a in v_pairs:
        va_diff = int(((top_a == 255) != (bot_a == 255)).sum())
        total_v_diffs += va_diff
        print(f"  vjoin {label:<23} alphaDiffCols={va_diff}")
        if va_diff != 0:
            raise ValueError(f"Vertical alpha join failure on {label}: {va_diff} differing columns")

    ov_stats: dict[str, float] = {}
    for fname, im in overlays:
        if im.size != (16, 32):
            raise ValueError(f"{fname}: expected 16x32, got {im.size}")
        arr = np.asarray(im)
        alpha = arr[:, :, 3]
        total_px = alpha.size
        trans_px = int((alpha == 0).sum())
        trans_ratio = trans_px / float(total_px)
        ov_stats[fname] = trans_ratio

        if trans_ratio < 0.45:
            raise ValueError(f"{fname}: transparent ratio {trans_ratio:.3f} < 0.45 minimum")
        if int(alpha[:, 0].sum()) != 0 or int(alpha[:, 15].sum()) != 0:
            raise ValueError(f"{fname}: outer columns x=0 and x=15 must remain transparent")
        # Verify opaque pixels align strictly within upper eave (y=0..8) and counter surface (y=11..18)
        for y in range(32):
            row_opaque = int((alpha[y, :] == 255).sum())
            if row_opaque > 0 and not ((0 <= y <= 8) or (11 <= y <= 18)):
                raise ValueError(f"{fname}: unexpected opaque pixels on row y={y} outside eave/counter zones")
        if int((alpha[18, :] == 255).sum()) != 0:
            raise ValueError(f"{fname}: row y=18 must stay clear so front hinoki counter lip remains visible")
        print(f"  overlay {fname:<28} transparent={trans_ratio * 100:.1f}% ({trans_px}/{total_px})")

    return {
        "horizontalSeamDiffs": total_h_diffs,
        "verticalAlphaDiffs": total_v_diffs,
        "overlayTransparency": ov_stats,
    }


def build_preview_4x(
    roof_l: Image.Image,
    roof_m: Image.Image,
    roof_r: Image.Image,
    bay_l: Image.Image,
    bay_m: Image.Image,
    bay_r: Image.Image,
    overlays: list[tuple[str, Image.Image]],
    teabench: Image.Image,
    out_path: Path,
) -> None:
    """Render 4x nearest-neighbor composite preview showing:
      - Top Left: 4x3 assembled shrine juyosho booth (64x48) with all 4 overlays composited
      - Top Right: 32x32 vermilion shrine rest bench + stone toro lantern in courtyard
      - Bottom: Raw transparent overlays (4x 16x32) + 32x32 bench on subtle dark checker ground
    """
    scene_w, scene_h = 116, 98
    canvas = Image.new("RGBA", (scene_w, scene_h), GROUND_BG)
    draw = ImageDraw.Draw(canvas)

    # Subtle shrine gravel texture on top courtyard showcase area (y=0..59)
    for y in range(0, 60):
        for x in range(0, scene_w):
            if (x * 7 + y * 13) % 19 == 0:
                canvas.putpixel((x, y), GROUND_BG_ALT)

    # 1) 4x3 assembled booth at (6, 6) -> spans x=6..69, y=6..53
    roof_tiles = [roof_l, roof_m, roof_m, roof_r]
    bay_tiles = [bay_l, bay_m, bay_m, bay_r]
    for col, rtile in enumerate(roof_tiles):
        canvas.alpha_composite(rtile, (6 + col * 16, 6))
    for col, btile in enumerate(bay_tiles):
        canvas.alpha_composite(btile, (6 + col * 16, 22))
    # Composite all 4 overlays across the 4 bays of the assembled booth
    for col, (_, ov_im) in enumerate(overlays):
        canvas.alpha_composite(ov_im, (6 + col * 16, 22))

    # 2) 32x32 courtyard rest bench + stone toro lantern beside booth at (78, 22)
    canvas.alpha_composite(teabench, (78, 22))

    # Divider line at y=60
    draw.line([(0, 60), (scene_w - 1, 60)], fill=(40, 36, 32, 255))

    # 3) Bottom strip (y=61..97): Raw overlays + 32x32 bench on dark neutral 2px checker
    for y in range(61, scene_h):
        for x in range(0, scene_w):
            c = CHECKER_A if ((x // 2 + y // 2) % 2 == 0) else CHECKER_B
            canvas.putpixel((x, y), c)

    for idx, (_, ov_im) in enumerate(overlays):
        canvas.alpha_composite(ov_im, (6 + idx * 18, 63))
    canvas.alpha_composite(teabench, (78, 63))

    up4 = canvas.resize((scene_w * 4, scene_h * 4), resample=Image.Resampling.NEAREST)
    up4.save(out_path)


def main() -> None:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    pal = load_palette(PALETTE_PATH)

    roof_l, roof_m, roof_r = build_roof_parts(pal)
    bay_l, bay_m, bay_r = build_bay_parts(pal)

    overlays: list[tuple[str, Image.Image]] = [
        ("jp-shrine2-ov-omamori.png", build_ov_omamori(pal)),
        ("jp-shrine2-ov-hamaya.png", build_ov_hamaya(pal)),
        ("jp-shrine2-ov-omikuji.png", build_ov_omikuji(pal)),
        ("jp-shrine2-ov-ema.png", build_ov_ema(pal)),
    ]
    teabench = build_seat_teabench(pal)

    all_parts: list[tuple[str, Image.Image]] = [
        ("jp-shrine2-roof-l.png", roof_l),
        ("jp-shrine2-roof-m.png", roof_m),
        ("jp-shrine2-roof-r.png", roof_r),
        ("jp-shrine2-bay-l.png", bay_l),
        ("jp-shrine2-bay-m.png", bay_m),
        ("jp-shrine2-bay-r.png", bay_r),
        *overlays,
        ("jp-shrine2-seat-teabench.png", teabench),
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
        trans_pct = (total_px - rep.opaque_pixels) * 100.0 / float(total_px)
        print(
            f"  {fname:<30} {rep.width:2d}x{rep.height:<2d} "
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
            raise ValueError(f"Verification failed for {fname}: {rep.errors}")

    verify_seams_and_overlays(roof_l, roof_m, roof_r, bay_l, bay_m, bay_r, overlays)

    preview_path = OUT_DIR / "preview_4x.png"
    build_preview_4x(roof_l, roof_m, roof_r, bay_l, bay_m, bay_r, overlays, teabench, preview_path)
    print(f"Saved 4x preview: {preview_path} ({116 * 4}x{98 * 4})")
    print("ALL 11 PARTS + SEAMS + OVERLAY GATES: PASS")


if __name__ == "__main__":
    main()
