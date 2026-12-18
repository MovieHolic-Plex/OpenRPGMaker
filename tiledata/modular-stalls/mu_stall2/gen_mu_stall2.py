#!/usr/bin/env python3
"""Generate the complete 11-part 2-Layer Modular Stall Kit for `murim_wuxia`
(`mu_stall2`, prefix `mu-stall2-*`) in strict 3/4 Orthographic RPG top-down pixel art.

Outputs inside `mu_stall2/`:
  parts/mu-stall2-roof-l.png    (16x16)
  parts/mu-stall2-roof-m.png    (16x16)
  parts/mu-stall2-roof-r.png    (16x16)
  parts/mu-stall2-bay-l.png     (16x32)
  parts/mu-stall2-bay-m.png     (16x32)
  parts/mu-stall2-bay-r.png     (16x32)
  parts/mu-stall2-ov-baozi.png  (16x32)
  parts/mu-stall2-ov-tea.png    (16x32)
  parts/mu-stall2-ov-herbs.png  (16x32)
  parts/mu-stall2-ov-blades.png (16x32)
  parts/mu-stall2-seat-tea.png  (32x32)
  preview_4x.png                (4x nearest-neighbor composite preview)

Strict technical gates enforced (raises ValueError on any violation):
  - Locked palette `murim-wuxia.json` via `building_gen.palette.load_palette`
  - Every PNG passes `verify_part_image(path, pal)` with pv=0, av=0, pure_black=0
  - Exact horizontal & vertical seam continuity across roof-* and bay-*
  - Overlays leave >=45% transparent pixels and align with eave (y=0..8) & counter (y=11..18)
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-ebddb79b-1cf492a9db981dab")
sys.path.insert(0, str(REPO_ROOT / "harness" / "building-gen"))

from building_gen.palette import (  # noqa: E402
    LoadedPalette,
    load_palette,
    pixel_sha256,
    verify_part_image,
)

PALETTE_PATH = REPO_ROOT / "harness" / "building-gen" / "palettes" / "murim-wuxia.json"
OUT_DIR = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "c2f81f53ebc571a1548f5de3c4176babc8991bdc76a0c9cb8ddf2b88dc91684f/"
    "antigravity-acp/brain/2045a1d0-069e-4da2-a5f4-5f88af2eb9f0/"
    "scratch/wave2c_draw/mu_stall2"
)
PARTS_DIR = OUT_DIR / "parts"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)
GROUND_BG: RGBA = (58, 52, 46, 255)
CHECKER_A: RGBA = (48, 44, 40, 255)
CHECKER_B: RGBA = (62, 56, 50, 255)
DIVIDER_RGBA: RGBA = (82, 74, 66, 255)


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
# 1. Roof Structural Parts: mu-stall2-roof-{l,m,r}.png (16x16)
# =============================================================================


def _roof_mid_grid(pal: LoadedPalette) -> list[list[RGBA]]:
    """Build 16x16 RGBA grid for `mu-stall2-roof-m` with exact `col[15] == col[0]`.

    Uses a 4px cylindrical rib pattern `[A, B, G, A]` across x=0..15:
      - u in {0, 3} -> A (concave pan tile banwa; col[15] == A == col[0])
      - u == 1      -> B (NW-lit semi-cylindrical rib crest tongwa)
      - u == 2      -> G (SE-shaded rib groove)
    """
    R = pal.ramps
    kw = [rgba(c) for c in R["kawara"]]
    tl = [rgba(c) for c in R["tile"]]
    dw = [rgba(c) for c in R["darkwood"]]
    red = [rgba(c) for c in R["red"]]
    mp = [rgba(c) for c in R["maple"]]
    org = [rgba(c) for c in R["orange"]]

    grid: list[list[RGBA]] = [[TRANSPARENT for _ in range(16)] for _ in range(16)]

    def fill_abga(y: int, col_a: RGBA, col_b: RGBA, col_g: RGBA) -> None:
        for x in range(16):
            u = x % 4
            if u == 1:
                grid[y][x] = col_b
            elif u == 2:
                grid[y][x] = col_g
            else:
                grid[y][x] = col_a

    # y=0..1: transparent sky margin above 0-degree horizontal clay ridge
    # y=2: crisp dark slate top outline along horizontal Zhengji clay ridge
    fill_abga(2, kw[1], kw[2], kw[0])

    # y=3: sunlit horizontal grey-blue clay ridge barrel with upright tile joints
    fill_abga(3, kw[5], kw[7], kw[4])

    # y=4: lower ridge collar & mortar seat casting crisp shadow onto roof slope
    fill_abga(4, kw[2], kw[3], kw[1])

    # y=5..10: ribbed blue-grey Chinese tongwa/banwa clay tile slope (3 courses)
    # Course 1 (upper, NW brightest)
    fill_abga(5, tl[3], kw[5], kw[2])
    fill_abga(6, kw[4], kw[6], kw[2])
    # Course 1->2 horizontal tile lip shadow
    fill_abga(7, kw[2], kw[4], kw[1])
    # Course 2 (middle)
    fill_abga(8, tl[2], kw[5], kw[1])
    fill_abga(9, kw[3], kw[5], kw[2])
    # Course 2->3 horizontal tile lip shadow
    fill_abga(10, kw[1], kw[4], kw[1])

    # y=11: round carved wadang (瓦當) eave-end tile medallions at every rib B
    fill_abga(11, kw[3], kw[6], kw[1])

    # y=12: crimson-lacquered horizontal eave beam (efang) with brass boss studs
    fill_abga(12, red[2], org[4], mp[2])

    # y=13..15: scalloped crimson silk brocade valance & golden silk tassel trim
    # 8px pattern [V0, V1, V2, V3, V4, V5, V6, V0] repeated twice -> col[15] == V0 == col[0]
    val_13 = [mp[1], red[2], red[3], org[4], red[3], red[2], mp[2], mp[1]]
    val_14 = [dw[2], red[2], org[4], org[5], org[3], red[2], mp[1], dw[2]]
    val_15 = [dw[1], mp[1], red[2], org[4], red[1], mp[1], dw[1], dw[1]]
    for x in range(16):
        u8 = x % 8
        grid[13][x] = val_13[u8]
        grid[14][x] = val_14[u8]
        grid[15][x] = val_15[u8]

    for y in range(16):
        if grid[y][15] != grid[y][0]:
            raise ValueError(f"roof-m internal seam mismatch at y={y}: {grid[y][15]} != {grid[y][0]}")

    return grid


def build_roof_parts(pal: LoadedPalette) -> tuple[Image.Image, Image.Image, Image.Image]:
    R = pal.ramps
    kw = [rgba(c) for c in R["kawara"]]
    tl = [rgba(c) for c in R["tile"]]
    dw = [rgba(c) for c in R["darkwood"]]
    wd = [rgba(c) for c in R["wood"]]
    red = [rgba(c) for c in R["red"]]
    mp = [rgba(c) for c in R["maple"]]
    org = [rgba(c) for c in R["orange"]]

    mid = _roof_mid_grid(pal)

    # 1. mu-stall2-roof-m.png (16x16)
    im_m = Image.new("RGBA", (16, 16), TRANSPARENT)
    px_m = im_m.load()
    for y in range(16):
        for x in range(16):
            px_m[x, y] = mid[y][x]

    # 2. mu-stall2-roof-l.png (16x16)
    # Right side x=4..15 matches roof-m; left side features sculpted chiwei ridge
    # horn, upturned feiyan eave corner (x=0 at y=9..11), and crimson dougong bracket
    # at x=1..3, y=12..15 (so y=15 has x=0 transparent, x=1..15 opaque == bay-l[y=0]).
    im_l = Image.new("RGBA", (16, 16), TRANSPARENT)
    px_l = im_l.load()
    for y in range(2, 16):
        for x in range(4, 16):
            px_l[x, y] = mid[y][x]

    # Sculpted chiwei upturned ridge finial on left end (y=1..4, x=1..3)
    px_l[1, 1] = kw[2]
    px_l[2, 1] = kw[6]
    px_l[1, 2] = kw[1]
    px_l[2, 2] = kw[7]
    px_l[3, 2] = kw[2]
    px_l[1, 3] = kw[2]
    px_l[2, 3] = kw[6]
    px_l[3, 3] = kw[5]
    px_l[1, 4] = kw[1]
    px_l[2, 4] = kw[4]
    px_l[3, 4] = kw[2]

    # Left gable tile verge-board (y=5..8, x=1..3)
    for y in range(5, 9):
        px_l[1, y] = kw[1]
        px_l[2, y] = kw[6] if y in (5, 6, 8) else kw[4]
        px_l[3, y] = tl[3] if y in (5, 8) else kw[2]

    # Upturned Chinese feiyan flying-eave horn flaring 1px to x=0 at y=9..11
    px_l[0, 9] = kw[2]
    px_l[1, 9] = kw[6]
    px_l[2, 9] = kw[5]
    px_l[3, 9] = kw[3]

    px_l[0, 10] = kw[5]
    px_l[1, 10] = kw[6]
    px_l[2, 10] = kw[3]
    px_l[3, 10] = kw[2]

    px_l[0, 11] = kw[1]
    px_l[1, 11] = org[4]  # golden eave corner bell glint
    px_l[2, 11] = kw[4]
    px_l[3, 11] = kw[3]

    # Stepped crimson-and-darkwood dougong corbel bracket at x=1..3, y=12..15 (x=0 empty)
    px_l[1, 12] = dw[1]
    px_l[2, 12] = red[4]
    px_l[3, 12] = red[3]

    px_l[1, 13] = dw[1]
    px_l[2, 13] = org[4]  # brass bracket pin
    px_l[3, 13] = red[3]

    px_l[1, 14] = dw[1]
    px_l[2, 14] = red[3]
    px_l[3, 14] = wd[3]

    px_l[1, 15] = dw[1]
    px_l[2, 15] = red[2]
    px_l[3, 15] = dw[2]

    # 3. mu-stall2-roof-r.png (16x16)
    # Left side x=0..11 matches roof-m (x=0..3 untouched for exact seam); right side
    # has SE-shaded verge, upturned feiyan horn (x=15 at y=9..11), and dougong bracket
    # at x=12..14, y=12..15 (y=15 has x=0..14 opaque, x=15 transparent == bay-r[y=0]).
    im_r = Image.new("RGBA", (16, 16), TRANSPARENT)
    px_r = im_r.load()
    for y in range(2, 16):
        for x in range(0, 12):
            px_r[x, y] = mid[y][x]

    shade_map = {
        kw[7]: kw[6],
        kw[6]: kw[5],
        kw[5]: kw[4],
        kw[4]: kw[3],
        kw[3]: kw[2],
        tl[3]: tl[2],
        tl[2]: tl[1],
    }
    for y in range(3, 12):
        for x in range(9, 12):
            cur = px_r[x, y]
            if cur in shade_map:
                px_r[x, y] = shade_map[cur]

    # Right sculpted chiwei upturned ridge finial (y=1..4, x=12..14)
    px_r[13, 1] = kw[4]
    px_r[14, 1] = kw[1]
    px_r[12, 2] = kw[1]
    px_r[13, 2] = kw[5]
    px_r[14, 2] = kw[0]
    px_r[12, 3] = kw[4]
    px_r[13, 3] = kw[3]
    px_r[14, 3] = kw[1]
    px_r[12, 4] = kw[2]
    px_r[13, 4] = kw[2]
    px_r[14, 4] = kw[0]

    # Right shaded gable tile verge-board (y=5..8, x=12..14)
    for y in range(5, 9):
        px_r[12, y] = kw[2] if y in (5, 8) else kw[1]
        px_r[13, y] = kw[4] if y in (5, 6, 8) else kw[3]
        px_r[14, y] = kw[0]

    # Upturned right feiyan flying-eave horn flaring 1px to x=15 at y=9..11
    px_r[12, 9] = kw[2]
    px_r[13, 9] = kw[3]
    px_r[14, 9] = kw[4]
    px_r[15, 9] = kw[1]

    px_r[12, 10] = kw[1]
    px_r[13, 10] = kw[2]
    px_r[14, 10] = kw[4]
    px_r[15, 10] = kw[2]

    px_r[12, 11] = kw[2]
    px_r[13, 11] = kw[2]
    px_r[14, 11] = org[3]  # shaded brass eave corner bell
    px_r[15, 11] = kw[0]

    # Shaded crimson-and-darkwood right dougong corbel bracket at x=12..14, y=12..15
    px_r[12, 12] = red[2]
    px_r[13, 12] = red[3]
    px_r[14, 12] = dw[0]

    px_r[12, 13] = red[2]
    px_r[13, 13] = org[3]
    px_r[14, 13] = dw[1]

    px_r[12, 14] = wd[2]
    px_r[13, 14] = red[2]
    px_r[14, 14] = dw[1]

    px_r[12, 15] = dw[2]
    px_r[13, 15] = mp[1]
    px_r[14, 15] = dw[0]

    return im_l, im_m, im_r


# =============================================================================
# 2. Bay Structural Parts: mu-stall2-bay-{l,m,r}.png (16x32)
# =============================================================================


def _bay_mid_grid(pal: LoadedPalette) -> list[list[RGBA]]:
    """Build 16x32 RGBA grid for `mu-stall2-bay-m` with exact `col[15] == col[0]`."""
    R = pal.ramps
    dw = [rgba(c) for c in R["darkwood"]]
    wd = [rgba(c) for c in R["wood"]]
    cha = [rgba(c) for c in R["cha"]]
    red = [rgba(c) for c in R["red"]]
    mp = [rgba(c) for c in R["maple"]]
    org = [rgba(c) for c in R["orange"]]
    pv = [rgba(c) for c in R["pavement"]]
    st = [rgba(c) for c in R["stone"]]

    grid: list[list[RGBA]] = [[TRANSPARENT for _ in range(16)] for _ in range(32)]

    # y=0..1: deep warm valance under-shadow
    for x in range(16):
        u = x % 4
        grid[0][x] = dw[1]
        grid[1][x] = dw[1] if u == 2 else dw[2]

    # y=2..13: recessed darkwood Chinese huachuang lattice backdrop (low-contrast so overlays POP)
    # 4px symmetric cell [A, B, G, A] ensures col[15] == col[0] on every row.
    h_bars = {4, 8, 12}
    for y in range(2, 14):
        for x in range(16):
            u = x % 4
            if y in h_bars and u == 2:
                grid[y][x] = wd[3]
            elif y in h_bars:
                grid[y][x] = dw[3]
            elif u == 2:
                grid[y][x] = dw[3]
            elif u == 1:
                grid[y][x] = wd[1] if y not in (2, 5, 9, 13) else dw[1]
            else:
                grid[y][x] = dw[1] if y in (2, 5, 9, 13) else dw[2]

    # y=14..18: oiled Jianghu timber counter top with crimson back rail & bright front lip
    for x in range(16):
        u = x % 4
        grid[14][x] = mp[1] if u == 2 else mp[2]
        grid[15][x] = cha[7] if u == 1 else cha[6]
        grid[16][x] = cha[5] if u == 2 else cha[6]
        grid[17][x] = cha[6] if u == 1 else cha[5]
        grid[18][x] = cha[6] if u == 2 else cha[7]  # crisp sunlit front lip

    # y=19: deep cast shadow under overhanging y=18 counter front lip
    for x in range(16):
        u = x % 4
        grid[19][x] = dw[1] if u == 2 else (red[1] if u == 1 else mp[1])

    # y=20..27: carved Chinese gezishan latticed timber counter front with crimson frame
    # 8px symmetric panel [P0..P6, P0] -> 2px darkwood stiles at (7,8) and (15,0), col[15] == col[0]
    rows_8px = {
        20: [red[2], red[3], red[3], org[4], red[3], red[2], mp[2], red[2]],
        21: [wd[3], red[2], red[3], org[4], red[3], red[2], mp[1], wd[3]],
        22: [wd[3], dw[2], cha[5], dw[2], dw[2], cha[4], dw[1], wd[3]],
        23: [wd[4], cha[5], cha[6], cha[5], cha[5], cha[4], cha[3], wd[4]],
        24: [wd[3], dw[2], cha[5], org[4], cha[5], cha[4], dw[1], wd[3]],
        25: [wd[3], cha[5], cha[5], cha[4], cha[4], cha[4], cha[3], wd[3]],
        26: [wd[2], dw[2], cha[4], dw[1], dw[1], cha[3], dw[1], wd[2]],
        27: [wd[2], mp[2], red[2], red[2], red[2], mp[2], mp[1], wd[2]],
        28: [wd[3], wd[4], wd[4], cha[4], wd[4], wd[4], wd[3], wd[3]],
        29: [dw[2], dw[3], dw[3], dw[3], dw[3], dw[2], dw[2], dw[2]],
    }
    for y, pat in rows_8px.items():
        for x in range(16):
            grid[y][x] = pat[x % 8]

    # y=30..31: grey stone sill footing + 1px grounded contact drop shadow
    for x in range(16):
        u = x % 4
        grid[30][x] = st[1] if u == 2 else pv[1]
        grid[31][x] = dw[0]

    for y in range(32):
        if grid[y][15] != grid[y][0]:
            raise ValueError(f"bay-m internal seam mismatch at y={y}: {grid[y][15]} != {grid[y][0]}")

    return grid


def build_bay_parts(pal: LoadedPalette) -> tuple[Image.Image, Image.Image, Image.Image]:
    R = pal.ramps
    dw = [rgba(c) for c in R["darkwood"]]
    wd = [rgba(c) for c in R["wood"]]
    cha = [rgba(c) for c in R["cha"]]
    red = [rgba(c) for c in R["red"]]
    mp = [rgba(c) for c in R["maple"]]
    org = [rgba(c) for c in R["orange"]]
    st = [rgba(c) for c in R["stone"]]

    mid = _bay_mid_grid(pal)

    # 1. mu-stall2-bay-m.png (16x32)
    im_m = Image.new("RGBA", (16, 32), TRANSPARENT)
    px_m = im_m.load()
    for y in range(32):
        for x in range(16):
            px_m[x, y] = mid[y][x]

    # 2. mu-stall2-bay-l.png (16x32)
    # x=0 transparent; x=1..3 crimson-accented darkwood corner pillar on stone zhuchu
    # drum base; x=4..15 matches bay-m (with delicate silk corner tassel at x=4..5, y=1..5).
    im_l = Image.new("RGBA", (16, 32), TRANSPARENT)
    px_l = im_l.load()
    for y in range(32):
        for x in range(4, 16):
            px_l[x, y] = mid[y][x]

    for y in range(32):
        if y in (0, 1):
            px_l[1, y] = dw[0] if y == 0 else dw[1]
            px_l[2, y] = red[2] if y == 0 else red[3]
            px_l[3, y] = dw[2]
        elif 2 <= y <= 13:
            px_l[1, y] = dw[1]
            if y in (3, 12):
                # Brass-pinned darkwood collar band on crimson pillar
                px_l[2, y] = org[4]
                px_l[3, y] = dw[3]
            elif y in (4, 11):
                px_l[2, y] = dw[4]
                px_l[3, y] = dw[2]
            else:
                px_l[2, y] = red[4] if y % 3 != 0 else red[3]
                px_l[3, y] = red[2]
            if y >= 6 and y not in (8, 12):
                px_l[4, y] = dw[1]
        elif 14 <= y <= 18:
            # Mortised darkwood & crimson post tenon meeting oiled timber counter
            px_l[1, y] = dw[1]
            if y == 14:
                px_l[2, y] = red[2]
                px_l[3, y] = mp[2]
            elif y in (15, 16):
                px_l[2, y] = wd[4]
                px_l[3, y] = cha[6]
            elif y == 17:
                px_l[2, y] = wd[3]
                px_l[3, y] = cha[5]
            else:
                px_l[2, y] = cha[5]
                px_l[3, y] = cha[7]
        elif y == 19:
            px_l[1, y] = dw[1]
            px_l[2, y] = dw[2]
            px_l[3, y] = mp[1]
        elif 20 <= y <= 27:
            px_l[1, y] = dw[1]
            if y == 21:
                px_l[2, y] = org[4]
                px_l[3, y] = dw[3]
            elif y in (20, 27):
                px_l[2, y] = dw[4]
                px_l[3, y] = dw[2]
            else:
                px_l[2, y] = red[3] if y < 25 else red[2]
                px_l[3, y] = mp[2] if y < 25 else mp[1]
        elif 28 <= y <= 30:
            # Carved grey granite zhuchu (柱礎) pillar drum base
            px_l[1, y] = st[1]
            px_l[2, y] = st[4] if y == 28 else (st[3] if y == 29 else st[2])
            px_l[3, y] = st[3] if y == 28 else (st[2] if y == 29 else st[1])
        else:
            px_l[1, y] = dw[0]
            px_l[2, y] = dw[0]
            px_l[3, y] = dw[0]

    # Hanging crimson & gold silk corner tassel beside left pillar (x=4..5, y=1..5)
    px_l[4, 1] = org[4]
    px_l[4, 2] = red[4]
    px_l[5, 2] = red[3]
    px_l[4, 3] = org[5]
    px_l[5, 3] = org[3]
    px_l[4, 4] = red[4]
    px_l[5, 4] = red[2]
    px_l[4, 5] = org[4]

    # 3. mu-stall2-bay-r.png (16x32)
    # x=0..11 matches bay-m (x=0..3 untouched); x=12..14 SE-shaded crimson-accented
    # darkwood corner pillar on stone drum base; x=15 transparent.
    im_r = Image.new("RGBA", (16, 32), TRANSPARENT)
    px_r = im_r.load()
    for y in range(32):
        for x in range(0, 12):
            px_r[x, y] = mid[y][x]

    for y in range(32):
        if y in (0, 1):
            px_r[12, y] = dw[2]
            px_r[13, y] = mp[1] if y == 0 else red[2]
            px_r[14, y] = dw[0]
        elif 2 <= y <= 13:
            if y in (3, 12):
                px_r[12, y] = dw[3]
                px_r[13, y] = org[3]
            elif y in (4, 11):
                px_r[12, y] = dw[3]
                px_r[13, y] = dw[2]
            else:
                px_r[12, y] = red[3] if y % 3 != 0 else red[2]
                px_r[13, y] = mp[2]
            px_r[14, y] = dw[0]
        elif 14 <= y <= 18:
            if y == 14:
                px_r[12, y] = mp[2]
                px_r[13, y] = mp[1]
            elif y in (15, 16):
                px_r[12, y] = cha[5]
                px_r[13, y] = wd[3]
            elif y == 17:
                px_r[12, y] = cha[4]
                px_r[13, y] = wd[2]
            else:
                px_r[12, y] = cha[6]
                px_r[13, y] = cha[4]
            px_r[14, y] = dw[0]
        elif y == 19:
            px_r[12, y] = mp[1]
            px_r[13, y] = dw[1]
            px_r[14, y] = dw[0]
        elif 20 <= y <= 27:
            if y == 21:
                px_r[12, y] = dw[3]
                px_r[13, y] = org[3]
            elif y in (20, 27):
                px_r[12, y] = dw[3]
                px_r[13, y] = dw[2]
            else:
                px_r[12, y] = red[2] if y < 25 else mp[2]
                px_r[13, y] = mp[1]
            px_r[14, y] = dw[0]
        elif 28 <= y <= 30:
            px_r[12, y] = st[3] if y == 28 else (st[2] if y == 29 else st[1])
            px_r[13, y] = st[2] if y == 28 else st[1]
            px_r[14, y] = dw[0]
        else:
            px_r[12, y] = dw[0]
            px_r[13, y] = dw[0]
            px_r[14, y] = dw[0]

    # Matching SE-shaded crimson & gold silk corner tassel beside right pillar (x=10..11, y=1..5)
    px_r[11, 1] = org[3]
    px_r[10, 2] = red[3]
    px_r[11, 2] = red[2]
    px_r[10, 3] = org[4]
    px_r[11, 3] = org[3]
    px_r[10, 4] = red[3]
    px_r[11, 4] = mp[2]
    px_r[11, 5] = org[3]

    return im_l, im_m, im_r


# =============================================================================
# 3. Four Transparent Upper Overlays: mu-stall2-ov-*.png (16x32)
# =============================================================================


def build_ov_baozi(pal: LoadedPalette) -> Image.Image:
    """7. mu-stall2-ov-baozi.png (16x32):
    Stacked round bamboo dumpling steamers with white steam curls + crimson banner strip.
    """
    cv = Canvas(16, 32, pal)

    # --- Eave Left (x=2..7, y=1..7): Hanging Crimson Silk Banner Strip ---
    cv.set(3, 1, cv.c("orange", 3))
    cv.set(6, 1, cv.c("orange", 3))
    cv.hline(2, 7, 2, cv.c("cha", 6))  # golden bamboo hanger rod
    cv.set(2, 2, cv.c("orange", 5))
    cv.set(7, 2, cv.c("cha", 4))

    for y in range(3, 7):
        cv.set(2, y, cv.c("red", 4))
        cv.set(3, y, cv.c("red", 3))
        cv.set(6, y, cv.c("red", 2))
        cv.set(7, y, cv.c("maple", 2))
    # Cream/gold "包子" calligraphy strokes inside crimson banner (x=4..5, y=3..6)
    cv.set(4, 3, cv.c("orange", 5))
    cv.set(5, 3, cv.c("red", 3))
    cv.set(4, 4, cv.c("cream", 6))
    cv.set(5, 4, cv.c("orange", 5))
    cv.set(4, 5, cv.c("red", 3))
    cv.set(5, 5, cv.c("cream", 5))
    cv.set(4, 6, cv.c("orange", 4))
    cv.set(5, 6, cv.c("red", 2))
    # Swallowtail crimson & gold silk fringe at y=7
    cv.set(2, 7, cv.c("orange", 4))
    cv.set(3, 7, cv.c("red", 3))
    cv.set(6, 7, cv.c("red", 2))
    cv.set(7, 7, cv.c("orange", 3))

    # --- Rising White Steam Curls above Bamboo Steamers (x=8..13, y=5..9) ---
    cv.set(10, 5, cv.c("coolwhite", 4))
    cv.set(9, 6, cv.c("white", 6))
    cv.set(10, 6, cv.c("white", 5))
    cv.set(12, 6, cv.c("coolwhite", 4))
    cv.set(8, 7, cv.c("coolwhite", 5))
    cv.set(9, 7, cv.c("white", 5))
    cv.set(12, 7, cv.c("white", 6))
    cv.set(13, 7, cv.c("cream", 4))
    cv.set(9, 8, cv.c("white", 6))
    cv.set(10, 8, cv.c("cream", 5))
    cv.set(11, 8, cv.c("white", 5))
    cv.set(8, 9, cv.c("cream", 4))
    cv.set(10, 9, cv.c("white", 6))
    cv.set(12, 9, cv.c("white", 6))

    # --- Counter Right (x=7..14, y=10..17): 3-Tier Round Bamboo Dumpling Steamers ---
    # Top open steamer basket rim & 3 plump white pleated baozi buns (y=10..12)
    cv.hline(8, 13, 10, cv.c("cha", 6))
    cv.set(9, 10, cv.c("white", 6))   # rear bun crown
    cv.set(10, 10, cv.c("cream", 5))
    cv.set(11, 10, cv.c("white", 6))  # second bun crown
    cv.set(12, 10, cv.c("cream", 4))

    cv.set(7, 11, cv.c("cha", 7))     # NW-lit round bamboo rim
    cv.set(8, 11, cv.c("white", 6))   # front-left baozi
    cv.set(9, 11, cv.c("cream", 5))
    cv.set(10, 11, cv.c("white", 6))  # center baozi
    cv.set(11, 11, cv.c("cream", 4))
    cv.set(12, 11, cv.c("white", 5))  # right baozi
    cv.set(13, 11, cv.c("cream", 3))
    cv.set(14, 11, cv.c("cha", 4))    # right bamboo rim

    # Tier 1 bamboo collar & braided rattan hoop (y=12..13)
    tier_top = [
        ("cha", 7), ("cha", 6), ("aka", 6), ("cha", 6),
        ("aka", 5), ("cha", 5), ("cha", 4), ("cha", 3),
    ]
    for dx, (r, i) in enumerate(tier_top):
        cv.set(7 + dx, 12, cv.c(r, i))
    cv.hline(7, 14, 13, cv.c("soil", 3))
    cv.set(7, 13, cv.c("cha", 5))
    cv.set(8, 13, cv.c("cha", 4))
    cv.set(14, 13, cv.c("soil", 1))

    # Tier 2 woven bamboo cylinder & hoop (y=14..15)
    for dx, (r, i) in enumerate(tier_top):
        cv.set(7 + dx, 14, cv.c(r, i))
    cv.hline(7, 14, 15, cv.c("soil", 3))
    cv.set(7, 15, cv.c("cha", 5))
    cv.set(9, 15, cv.c("cha", 4))
    cv.set(14, 15, cv.c("soil", 1))

    # Tier 3 bottom bamboo steamer rim (y=16) + 1px counter shadow (y=17)
    cv.set(7, 16, cv.c("cha", 6))
    cv.set(8, 16, cv.c("cha", 6))
    cv.set(9, 16, cv.c("aka", 5))
    cv.set(10, 16, cv.c("cha", 5))
    cv.set(11, 16, cv.c("cha", 4))
    cv.set(12, 16, cv.c("cha", 4))
    cv.set(13, 16, cv.c("cha", 3))
    cv.set(14, 16, cv.c("soil", 2))
    cv.hline(8, 14, 17, cv.c("darkwood", 1))

    # --- Counter Left (x=2..6, y=13..17): Celadon Plate of Fresh Baozi + Dipping Dish ---
    # Two hot white buns with tiny red dot stamp on celadon plate
    cv.set(3, 13, cv.c("white", 6))
    cv.set(4, 13, cv.c("red", 4))
    cv.set(5, 13, cv.c("white", 6))
    cv.set(2, 14, cv.c("white", 6))
    cv.set(3, 14, cv.c("cream", 5))
    cv.set(4, 14, cv.c("white", 5))
    cv.set(5, 14, cv.c("cream", 4))
    cv.set(6, 14, cv.c("cha", 6))  # bamboo chopstick tips

    cv.set(2, 15, cv.c("teal", 4))
    cv.set(3, 15, cv.c("teal", 5))
    cv.set(4, 15, cv.c("teal", 4))
    cv.set(5, 15, cv.c("teal", 3))
    cv.set(6, 15, cv.c("teal", 2))

    cv.hline(3, 5, 16, cv.c("teal", 2))
    cv.hline(2, 6, 17, cv.c("darkwood", 1))

    return cv.im


def build_ov_tea(pal: LoadedPalette) -> Image.Image:
    """8. mu-stall2-ov-tea.png (16x32):
    Clay Jianghu teapot, celadon cups, hanging yellow/red silk tea pennant.
    """
    cv = Canvas(16, 32, pal)

    # --- Eave Right (x=8..14, y=1..8): Hanging Yellow & Red Silk Jianghu Tea Pennant ---
    cv.set(9, 1, cv.c("cha", 4))
    cv.set(13, 1, cv.c("cha", 4))
    cv.hline(8, 14, 2, cv.c("cha", 6))
    cv.set(8, 2, cv.c("red", 4))
    cv.set(14, 2, cv.c("red", 3))

    # Swallowtail yellow silk pennant bordered in crimson silk (y=3..8)
    for y in range(3, 7):
        cv.set(8, y, cv.c("red", 4))
        cv.set(14, y, cv.c("red", 2))
        for x in range(9, 14):
            cv.set(x, y, cv.c("orange", 5) if (x + y) % 2 == 0 else cv.c("orange", 4))

    # Bold crimson "茶" emblem strokes in center of yellow pennant (x=10..12, y=3..6)
    cv.set(11, 3, cv.c("red", 2))
    cv.set(10, 4, cv.c("red", 3))
    cv.set(11, 4, cv.c("maple", 1))
    cv.set(12, 4, cv.c("red", 2))
    cv.set(11, 5, cv.c("maple", 1))
    cv.set(10, 6, cv.c("red", 2))
    cv.set(12, 6, cv.c("red", 2))

    # Bifurcated crimson-and-gold silk swallowtail streamers at y=7..8
    cv.set(8, 7, cv.c("red", 3))
    cv.set(9, 7, cv.c("orange", 4))
    cv.set(10, 7, cv.c("red", 3))
    cv.set(12, 7, cv.c("red", 2))
    cv.set(13, 7, cv.c("orange", 4))
    cv.set(14, 7, cv.c("maple", 2))

    cv.set(8, 8, cv.c("orange", 4))
    cv.set(9, 8, cv.c("red", 3))
    cv.set(13, 8, cv.c("red", 2))
    cv.set(14, 8, cv.c("orange", 3))

    # --- Counter Left (x=2..7, y=10..17): Yixing Clay Jianghu Teapot ---
    # Tiny fragrant steam wisp off spout
    cv.set(2, 10, cv.c("white", 5))
    cv.set(1, 11, cv.c("coolwhite", 4))
    # Lid finial knob & domed purple-red zisha clay lid (y=11..12)
    cv.set(4, 11, cv.c("orange", 4))
    cv.set(5, 11, cv.c("brick", 5))
    cv.set(3, 12, cv.c("brick", 6))
    cv.set(4, 12, cv.c("brick", 5))
    cv.set(5, 12, cv.c("brick", 4))
    cv.set(6, 12, cv.c("brick", 3))
    # Spout (x=2), rounded terracotta-clay belly (x=3..6), rear loop handle (x=7)
    cv.set(2, 13, cv.c("brick", 6))
    cv.set(3, 13, cv.c("brick", 5))
    cv.set(4, 13, cv.c("brick", 6))
    cv.set(5, 13, cv.c("brick", 4))
    cv.set(6, 13, cv.c("brick", 3))
    cv.set(7, 13, cv.c("brick", 3))

    cv.set(2, 14, cv.c("brick", 4))
    cv.set(3, 14, cv.c("brick", 5))
    cv.set(4, 14, cv.c("brick", 4))
    cv.set(5, 14, cv.c("brick", 3))
    cv.set(6, 14, cv.c("brick", 2))
    cv.set(7, 14, cv.c("brick", 2))

    cv.set(3, 15, cv.c("brick", 4))
    cv.set(4, 15, cv.c("brick", 3))
    cv.set(5, 15, cv.c("brick", 2))
    cv.set(6, 15, cv.c("brick", 1))
    # Woven bamboo teapot trivet at y=16 + shadow at y=17
    cv.hline(3, 6, 16, cv.c("cha", 5))
    cv.set(6, 16, cv.c("cha", 3))
    cv.hline(3, 7, 17, cv.c("darkwood", 1))

    # --- Counter Right (x=8..14, y=13..17): Two Separated Jade Celadon Cups on Darkwood Tray ---
    # 1px gap at x=8 (from teapot) and 1px gap at x=11 (between the two celadon cups)
    # Celadon Cup 1 (x=9..10, y=13..15)
    cv.set(9, 13, cv.c("teal", 5))
    cv.set(10, 13, cv.c("green", 4))  # fragrant green tea liquor inside rim
    cv.set(9, 14, cv.c("teal", 4))
    cv.set(10, 14, cv.c("teal", 3))
    cv.set(9, 15, cv.c("teal", 3))
    cv.set(10, 15, cv.c("teal", 2))

    # Celadon Cup 2 (x=12..13, y=13..15)
    cv.set(12, 13, cv.c("teal", 5))
    cv.set(13, 13, cv.c("green", 4))
    cv.set(12, 14, cv.c("teal", 4))
    cv.set(13, 14, cv.c("teal", 3))
    cv.set(12, 15, cv.c("teal", 3))
    cv.set(13, 15, cv.c("teal", 2))

    # Darkwood tea tray under both celadon cups (x=8..14, y=16) + contact shadow (y=17)
    cv.hline(8, 14, 16, cv.c("wood", 4))
    cv.set(11, 15, cv.c("darkwood", 2))  # recessed tray surface visible between cups
    cv.set(13, 16, cv.c("wood", 3))
    cv.set(14, 16, cv.c("wood", 2))
    cv.hline(8, 14, 17, cv.c("darkwood", 1))

    return cv.im


def build_ov_herbs(pal: LoadedPalette) -> Image.Image:
    """9. mu-stall2-ov-herbs.png (16x32):
    Hanging bundles of dried medicinal herbs, glazed porcelain apothecary jars, brass scale.
    """
    cv = Canvas(16, 32, pal)

    # --- Eave (x=2..13, y=1..8): Bamboo Drying Pole + 3 Hanging Dried Herb Bundles ---
    cv.hline(2, 13, 1, cv.c("cha", 5))
    cv.set(2, 1, cv.c("cha", 6))
    cv.set(13, 1, cv.c("cha", 3))

    # Bundle 1 (x=2..4, y=2..7): Sage-green dried mugwort / artemisia leaves
    cv.set(3, 2, cv.c("red", 4))  # crimson twine tie
    cv.set(2, 3, cv.c("moss", 5))
    cv.set(3, 3, cv.c("moss", 4))
    cv.set(4, 3, cv.c("moss", 3))
    cv.set(2, 4, cv.c("moss", 5))
    cv.set(3, 4, cv.c("midori", 5))
    cv.set(4, 4, cv.c("moss", 3))
    cv.set(2, 5, cv.c("moss", 4))
    cv.set(3, 5, cv.c("moss", 4))
    cv.set(4, 5, cv.c("moss", 2))
    cv.set(2, 6, cv.c("moss", 3))
    cv.set(3, 6, cv.c("midori", 4))
    cv.set(3, 7, cv.c("moss", 2))

    # Bundle 2 (x=6..8, y=2..8): Golden-ochre dried ginseng roots & astragalus
    cv.set(7, 2, cv.c("red", 3))
    cv.set(6, 3, cv.c("cha", 7))
    cv.set(7, 3, cv.c("cha", 6))
    cv.set(8, 3, cv.c("cha", 5))
    cv.set(6, 4, cv.c("aka", 7))
    cv.set(7, 4, cv.c("cha", 6))
    cv.set(8, 4, cv.c("cha", 4))
    cv.set(6, 5, cv.c("cha", 6))
    cv.set(7, 5, cv.c("aka", 6))
    cv.set(8, 5, cv.c("cha", 4))
    cv.set(6, 6, cv.c("cha", 5))
    cv.set(7, 6, cv.c("cha", 6))
    cv.set(6, 7, cv.c("cha", 5))
    cv.set(8, 7, cv.c("cha", 4))
    cv.set(7, 8, cv.c("cha", 4))

    # Bundle 3 (x=10..13, y=2..7): Dried medicinal foliage & red goji/cinnabar berries
    cv.set(11, 2, cv.c("cha", 6))
    cv.set(10, 3, cv.c("green", 4))
    cv.set(11, 3, cv.c("green", 3))
    cv.set(12, 3, cv.c("green", 2))
    cv.set(10, 4, cv.c("red", 5))
    cv.set(11, 4, cv.c("green", 4))
    cv.set(12, 4, cv.c("red", 4))
    cv.set(13, 4, cv.c("green", 2))
    cv.set(10, 5, cv.c("green", 3))
    cv.set(11, 5, cv.c("red", 4))
    cv.set(12, 5, cv.c("green", 3))
    cv.set(11, 6, cv.c("red", 4))
    cv.set(12, 6, cv.c("green", 2))
    cv.set(11, 7, cv.c("green", 2))

    # --- Counter Left (x=1..8, y=11..17): Glazed Porcelain Apothecary Jars (1px separated) ---
    # Jar 1 (x=1..4, y=11..16): Blue-and-white glazed porcelain jar with crimson cloth stopper
    cv.set(2, 11, cv.c("red", 4))
    cv.set(3, 11, cv.c("red", 3))
    cv.set(1, 12, cv.c("white", 6))
    cv.set(2, 12, cv.c("blue", 4))
    cv.set(3, 12, cv.c("white", 5))
    cv.set(4, 12, cv.c("coolwhite", 3))

    cv.set(1, 13, cv.c("white", 6))
    cv.set(2, 13, cv.c("red", 4))    # diamond apothecary paper label
    cv.set(3, 13, cv.c("white", 6))
    cv.set(4, 13, cv.c("blue", 3))

    cv.set(1, 14, cv.c("blue", 4))
    cv.set(2, 14, cv.c("white", 5))
    cv.set(3, 14, cv.c("red", 3))
    cv.set(4, 14, cv.c("coolwhite", 3))

    cv.set(1, 15, cv.c("white", 5))
    cv.set(2, 15, cv.c("blue", 3))
    cv.set(3, 15, cv.c("coolwhite", 4))
    cv.set(4, 15, cv.c("blue", 2))

    cv.set(2, 16, cv.c("blue", 3))
    cv.set(3, 16, cv.c("coolwhite", 2))
    cv.hline(1, 4, 17, cv.c("darkwood", 1))

    # 1px air gap at x=5, then Jar 2 (x=6..8, y=12..16): Celadon-glazed gourd apothecary jar
    cv.set(7, 12, cv.c("cha", 6))    # cork plug
    cv.set(6, 13, cv.c("teal", 5))
    cv.set(7, 13, cv.c("teal", 4))
    cv.set(8, 13, cv.c("teal", 2))
    cv.set(6, 14, cv.c("teal", 5))
    cv.set(7, 14, cv.c("white", 6))  # label
    cv.set(8, 14, cv.c("teal", 3))
    cv.set(6, 15, cv.c("teal", 4))
    cv.set(7, 15, cv.c("teal", 3))
    cv.set(8, 15, cv.c("teal", 2))
    cv.set(6, 16, cv.c("teal", 3))
    cv.set(7, 16, cv.c("teal", 2))
    cv.hline(6, 8, 17, cv.c("darkwood", 1))

    # --- Counter Right (x=10..14, y=11..17): Precision Brass Apothecary Balance Scale ---
    # 1px air gap at x=9; central brass pillar at x=12 + top finial
    cv.set(12, 11, cv.c("orange", 5))
    cv.hline(10, 14, 12, cv.c("orange", 4))  # horizontal balance beam
    cv.set(10, 12, cv.c("orange", 5))
    cv.set(12, 12, cv.c("orange", 5))
    cv.set(14, 12, cv.c("cha", 5))

    for y in range(13, 16):
        cv.set(12, y, cv.c("orange", 4) if y == 13 else cv.c("cha", 6))

    # Left & right suspension cords (y=13..14) + gleaming brass scale pans (y=15)
    cv.set(10, 13, cv.c("cha", 5))
    cv.set(14, 13, cv.c("cha", 4))
    cv.set(10, 14, cv.c("green", 5))   # green herb powder on left pan
    cv.set(14, 14, cv.c("orange", 4))  # brass weight on right pan

    cv.set(10, 15, cv.c("orange", 5))
    cv.set(11, 15, cv.c("orange", 4))
    cv.set(13, 15, cv.c("orange", 4))
    cv.set(14, 15, cv.c("orange", 3))

    # Wooden scale base plinth (x=11..13, y=16) + shadow (y=17)
    cv.hline(11, 13, 16, cv.c("wood", 4))
    cv.set(12, 16, cv.c("orange", 4))
    cv.set(13, 16, cv.c("wood", 2))
    cv.hline(10, 14, 17, cv.c("darkwood", 1))

    return cv.im


def build_ov_blades(pal: LoadedPalette) -> Image.Image:
    """10. mu-stall2-ov-blades.png (16x32):
    Wrapped jian/dao weapon rack, rolled yellow talisman scrolls, whetstone.
    """
    cv = Canvas(16, 32, pal)

    # --- Eave Right (x=10..14, y=1..6): Hanging Rolled Yellow Talisman Scrolls ---
    # Clean 2px vertical air gap (y=7..8) above counter items & clear of dao tip!
    cv.hline(10, 14, 1, cv.c("wood", 4))
    # Talisman Scroll 1 (x=10..11, y=2..6)
    cv.hline(10, 11, 2, cv.c("wood", 3))
    for y in range(3, 6):
        cv.set(10, y, cv.c("orange", 5))
        cv.set(11, y, cv.c("orange", 4))
    cv.set(10, 3, cv.c("red", 4))     # cinnabar rune strokes
    cv.set(11, 4, cv.c("red", 3))
    cv.set(10, 5, cv.c("red", 3))
    cv.hline(10, 11, 6, cv.c("cha", 5))

    # Talisman Scroll 2 (x=13..14, y=2..6)
    cv.hline(13, 14, 2, cv.c("wood", 3))
    for y in range(3, 6):
        cv.set(13, y, cv.c("orange", 5))
        cv.set(14, y, cv.c("orange", 4))
    cv.set(13, 3, cv.c("red", 3))
    cv.set(14, 4, cv.c("red", 4))
    cv.set(13, 5, cv.c("red", 3))
    cv.hline(13, 14, 6, cv.c("cha", 4))

    # --- Counter Left/Center (x=1..9, y=8..17): Darkwood Jian & Dao Weapon Rack ---
    # Upright darkwood rack posts at x=3 and x=7 (y=9..16)
    for y in range(9, 17):
        cv.set(3, y, cv.c("wood", 4))
        cv.set(7, y, cv.c("wood", 3))

    # Upper Tier (y=8..10): Forged Jianghu Broad Dao (saber) with crimson hilt tassel
    cv.set(1, 9, cv.c("orange", 4))   # brass ring pommel
    cv.set(1, 10, cv.c("red", 4))     # hanging crimson sword tassel
    cv.set(1, 11, cv.c("red", 3))
    cv.set(2, 9, cv.c("darkwood", 4))  # cord-wrapped dao grip
    cv.set(3, 9, cv.c("orange", 5))   # brass disc/S-guard
    cv.set(3, 10, cv.c("orange", 3))
    # Gleaming curved steel saber blade flaring slightly toward tip (x=4..9, y=8..10)
    cv.set(8, 8, cv.c("steel", 6))
    cv.set(9, 8, cv.c("steel", 5))
    cv.set(4, 9, cv.c("steel", 6))
    cv.set(5, 9, cv.c("steel", 6))
    cv.set(6, 9, cv.c("steel", 5))
    cv.set(7, 9, cv.c("steel", 6))
    cv.set(8, 9, cv.c("steel", 4))
    cv.set(9, 9, cv.c("steel", 3))
    for x in range(4, 9):
        cv.set(x, 10, cv.c("steel", 3))

    # Lower Tier (y=12..13): Cloth-Wrapped Straight Jian in Dark Scabbard
    cv.set(1, 12, cv.c("orange", 5))  # jian brass pommel
    cv.set(2, 12, cv.c("cha", 5))     # grip
    cv.set(3, 12, cv.c("orange", 5))  # winged brass jian guard
    cv.set(3, 13, cv.c("orange", 4))
    # Scabbard wrapped with criss-cross crimson travel cloth strips (x=4..9, y=12..13)
    cv.set(4, 12, cv.c("navy", 3))
    cv.set(5, 12, cv.c("red", 4))     # crimson cloth wrap band
    cv.set(6, 12, cv.c("navy", 2))
    cv.set(7, 12, cv.c("red", 4))     # crimson cloth wrap band
    cv.set(8, 12, cv.c("navy", 2))
    cv.set(9, 12, cv.c("orange", 4))  # brass scabbard chape
    cv.set(4, 13, cv.c("navy", 1))
    cv.set(5, 13, cv.c("red", 3))
    cv.set(6, 13, cv.c("kuro", 2))
    cv.set(7, 13, cv.c("red", 3))
    cv.set(8, 13, cv.c("kuro", 2))

    # Weapon rack base stretcher & feet (y=16) + shadow (y=17)
    cv.hline(2, 8, 16, cv.c("wood", 4))
    cv.set(7, 16, cv.c("wood", 3))
    cv.set(8, 16, cv.c("wood", 2))
    cv.hline(2, 8, 17, cv.c("darkwood", 1))

    # --- Counter Right (x=10..14, y=11..17): Rolled Talisman Bundle + Water Whetstone ---
    # Rolled yellow talisman scroll bundle tied with crimson cord (x=11..14, y=11..13)
    cv.set(11, 11, cv.c("cha", 6))    # spiral scroll end
    cv.set(12, 11, cv.c("orange", 5))
    cv.set(13, 11, cv.c("red", 4))    # crimson tie ribbon
    cv.set(14, 11, cv.c("orange", 4))

    cv.set(11, 12, cv.c("orange", 5))
    cv.set(12, 12, cv.c("red", 4))
    cv.set(13, 12, cv.c("orange", 4))
    cv.set(14, 12, cv.c("cha", 5))

    # Rectangular wet blue-grey sharpening whetstone in timber cradle (x=10..14, y=14..16)
    cv.set(10, 14, cv.c("stone", 5))
    cv.set(11, 14, cv.c("coolwhite", 5))  # water-film sheen on stone top
    cv.set(12, 14, cv.c("stone", 5))
    cv.set(13, 14, cv.c("stone", 4))
    cv.set(14, 14, cv.c("stone", 3))

    cv.set(10, 15, cv.c("stone", 4))
    cv.set(11, 15, cv.c("stone", 3))
    cv.set(12, 15, cv.c("stone", 3))
    cv.set(13, 15, cv.c("stone", 2))
    cv.set(14, 15, cv.c("stone", 2))

    cv.hline(10, 14, 16, cv.c("cha", 4))
    cv.set(10, 16, cv.c("cha", 5))
    cv.set(14, 16, cv.c("cha", 2))
    cv.hline(10, 14, 17, cv.c("darkwood", 1))

    return cv.im


# =============================================================================
# 4. Lower Courtyard Snap: mu-stall2-seat-tea.png (32x32)
# =============================================================================


def _draw_jianghu_stool(cv: Canvas, x0: int, y0: int, *, shaded_right: bool = False) -> None:
    """Draw a 6x10 rustic wooden Jianghu stool at (x0..x0+5, y0..y0+9) in 3/4 view."""
    top_hi = cv.c("cha", 6) if not shaded_right else cv.c("cha", 5)
    top_mid = cv.c("cha", 5) if not shaded_right else cv.c("cha", 4)
    lip_col = cv.c("floorwood", 3) if not shaded_right else cv.c("floorwood", 2)

    # Seat top back edge (y0)
    cv.hline(x0, x0 + 5, y0, top_hi)
    cv.set(x0 + 5, y0, top_mid)
    # 3/4 seat plank surface (y0+1..y0+2)
    for dy in (1, 2):
        for dx in range(6):
            col = top_hi if (dx < 3 and dy == 1) else top_mid
            if dx == 5:
                col = cv.c("cha", 4) if not shaded_right else cv.c("cha", 3)
            cv.set(x0 + dx, y0 + dy, col)
    # Front seat thickness bevel (y0+3)
    cv.hline(x0, x0 + 5, y0 + 3, lip_col)
    cv.set(x0, y0 + 3, top_mid)
    cv.set(x0 + 5, y0 + 3, cv.c("wood", 2))

    # Under-seat apron shadow (y0+4)
    cv.hline(x0, x0 + 5, y0 + 4, cv.c("darkwood", 2))

    # Sturdy timber legs (x0..x0+1 and x0+4..x0+5, y0+4..y0+9) + H-stretcher (y0+7)
    for dy in range(4, 10):
        cv.set(x0, y0 + dy, cv.c("cha", 4) if dy < 9 else cv.c("wood", 2))
        cv.set(x0 + 1, y0 + dy, cv.c("wood", 2) if dy < 9 else cv.c("darkwood", 1))
        cv.set(x0 + 4, y0 + dy, cv.c("cha", 3) if dy < 9 else cv.c("wood", 1))
        cv.set(x0 + 5, y0 + dy, cv.c("darkwood", 2) if dy < 9 else cv.c("darkwood", 1))

    # Recessed back legs peek (y0+5..y0+7) + horizontal stretcher rail (y0+7)
    cv.set(x0 + 2, y0 + 5, cv.c("wood", 1))
    cv.set(x0 + 3, y0 + 5, cv.c("darkwood", 1))
    cv.hline(x0 + 1, x0 + 4, y0 + 7, cv.c("wood", 3))
    cv.set(x0 + 4, y0 + 7, cv.c("wood", 2))


def build_seat_tea(pal: LoadedPalette) -> Image.Image:
    """11. mu-stall2-seat-tea.png (32x32):
    Rustic square darkwood Jianghu tea table with teapot + two wooden stools
    + grounded contact shadow.
    """
    cv = Canvas(32, 32, pal)

    # 1. Grounded contact shadow pads under left stool, square table, and right stool
    cv.rect(2, 22, 8, 24, cv.c("pavement", 0))
    cv.hline(3, 7, 25, cv.c("asphalt", 1))

    cv.rect(9, 23, 23, 26, cv.c("pavement", 0))
    cv.hline(10, 22, 27, cv.c("asphalt", 1))

    cv.rect(24, 22, 30, 24, cv.c("pavement", 0))
    cv.hline(25, 29, 25, cv.c("asphalt", 1))

    # 2. Left & Right Rustic Wooden Stools (6x10 each at y=14..23)
    _draw_jianghu_stool(cv, 2, 14, shaded_right=False)
    _draw_jianghu_stool(cv, 24, 14, shaded_right=True)

    # 3. Center Rustic Square Darkwood Jianghu Tea Table (x=9..22, y=7..26)
    # Top mitered darkwood frame & planked surface (x=9..22, y=7..16)
    cv.hline(9, 22, 7, cv.c("floorwood", 4))
    cv.set(9, 7, cv.c("floorwood", 5))
    cv.set(22, 7, cv.c("floorwood", 3))

    for y in range(8, 16):
        cv.set(9, y, cv.c("floorwood", 4))   # NW-lit left miter rail
        cv.set(22, y, cv.c("wood", 3))       # SE-shaded right miter rail
        for x in range(10, 22):
            if y in (10, 13):
                # Subtle rustic plank groove
                col = cv.c("wood", 2) if x < 18 else cv.c("darkwood", 2)
            elif (x + y) % 5 == 0:
                col = cv.c("floorwood", 3)
            elif x >= 19 and y >= 13:
                col = cv.c("wood", 3)
            else:
                col = cv.c("wood", 4)
            cv.set(x, y, col)

    # Sunlit front beveled tabletop lip (y=16)
    cv.hline(9, 22, 16, cv.c("floorwood", 4))
    cv.set(9, 16, cv.c("floorwood", 5))
    cv.set(21, 16, cv.c("floorwood", 3))
    cv.set(22, 16, cv.c("wood", 3))

    # Carved darkwood & crimson-brown Jianghu waist apron (y=17..18)
    cv.hline(9, 22, 17, cv.c("darkwood", 2))
    for x in range(11, 21):
        cv.set(x, 17, cv.c("maple", 2) if x % 3 == 0 else cv.c("wood", 2))
    cv.hline(11, 20, 18, cv.c("wood", 3))
    cv.set(13, 18, cv.c("darkwood", 2))
    cv.set(18, 18, cv.c("darkwood", 2))

    # Recessed rear table legs (x=11..12 & x=19..20, y=19..22) + cross footrest stretcher (y=22)
    for y in range(19, 23):
        cv.set(11, y, cv.c("wood", 2))
        cv.set(12, y, cv.c("darkwood", 1))
        cv.set(19, y, cv.c("wood", 1))
        cv.set(20, y, cv.c("darkwood", 1))
    cv.hline(11, 20, 22, cv.c("wood", 3))
    cv.hline(15, 20, 22, cv.c("wood", 2))

    # Sturdy square front darkwood legs (x=9..10 & x=21..22, y=17..26)
    for y in range(17, 27):
        cv.set(9, y, cv.c("floorwood", 3) if y < 26 else cv.c("wood", 2))
        cv.set(10, y, cv.c("wood", 2) if y < 26 else cv.c("darkwood", 1))
        cv.set(21, y, cv.c("wood", 3) if y < 26 else cv.c("darkwood", 2))
        cv.set(22, y, cv.c("darkwood", 2) if y < 26 else cv.c("darkwood", 1))

    # 4. Tea Service on the Table: Clay Jianghu Teapot + 2 Celadon Cups + Snack Saucer
    # Rich Yixing purple-red clay teapot rising slightly above back tabletop bevel (x=12..17, y=6..11)
    cv.set(14, 6, cv.c("orange", 5))   # brass lid finial knob above tabletop edge
    cv.set(15, 6, cv.c("brick", 4))
    cv.set(13, 7, cv.c("brick", 5))
    cv.set(14, 7, cv.c("brick", 4))
    cv.set(15, 7, cv.c("brick", 3))
    cv.set(16, 7, cv.c("brick", 2))

    cv.set(12, 8, cv.c("brick", 6))    # spout tip
    cv.set(13, 8, cv.c("brick", 5))
    cv.set(14, 8, cv.c("brick", 6))
    cv.set(15, 8, cv.c("brick", 4))
    cv.set(16, 8, cv.c("brick", 2))
    cv.set(17, 8, cv.c("brick", 2))    # rear loop handle

    cv.set(13, 9, cv.c("brick", 4))
    cv.set(14, 9, cv.c("brick", 3))
    cv.set(15, 9, cv.c("brick", 2))
    cv.set(16, 9, cv.c("brick", 1))
    cv.set(17, 9, cv.c("brick", 1))

    cv.hline(13, 16, 10, cv.c("darkwood", 1))  # teapot contact shadow on tabletop

    # Left guest celadon teacup (x=11..12, y=12..14)
    cv.set(11, 12, cv.c("teal", 5))
    cv.set(12, 12, cv.c("green", 4))
    cv.set(11, 13, cv.c("teal", 3))
    cv.set(12, 13, cv.c("darkwood", 1))

    # Right guest celadon teacup (x=18..19, y=11..13)
    cv.set(18, 11, cv.c("teal", 5))
    cv.set(19, 11, cv.c("green", 4))
    cv.set(18, 12, cv.c("teal", 3))
    cv.set(19, 12, cv.c("darkwood", 1))

    # Center small porcelain plate of white tea buns (x=14..17, y=13..14)
    cv.set(15, 13, cv.c("white", 6))
    cv.set(16, 13, cv.c("cream", 5))
    cv.set(14, 14, cv.c("cream", 4))
    cv.set(15, 14, cv.c("cream", 4))
    cv.set(16, 14, cv.c("cream", 3))
    cv.set(17, 14, cv.c("darkwood", 1))

    return cv.im


# =============================================================================
# 5. Mechanical Seam, Overlay & Palette Verification (raises ValueError)
# =============================================================================


def verify_seams(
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
        ("roof-l[15]==roof-m[0]", rl[:, 15, :], rm[:, 0, :]),
        ("roof-m[15]==roof-m[0]", rm[:, 15, :], rm[:, 0, :]),
        ("roof-r[0]==roof-m[15]", rr[:, 0, :], rm[:, 15, :]),
        ("bay-l[15]==bay-m[0]", bl[:, 15, :], bm[:, 0, :]),
        ("bay-m[15]==bay-m[0]", bm[:, 15, :], bm[:, 0, :]),
        ("bay-r[0]==bay-m[15]", br[:, 0, :], bm[:, 15, :]),
    ]
    v_pairs = [
        ("roof-l[y=15]->bay-l[y=0]", rl[15, :, 3], bl[0, :, 3]),
        ("roof-m[y=15]->bay-m[y=0]", rm[15, :, 3], bm[0, :, 3]),
        ("roof-r[y=15]->bay-r[y=0]", rr[15, :, 3], br[0, :, 3]),
    ]

    h_alpha_mismatches = 0
    h_rgb_diffs = 0
    for label, col_a, col_b in h_pairs:
        a_diff = int(((col_a[:, 3] == 255) != (col_b[:, 3] == 255)).sum())
        px_diff = int((col_a != col_b).any(axis=1).sum())
        h_alpha_mismatches += a_diff
        h_rgb_diffs += px_diff
        print(f"  hseam {label:<24} alphaDiff={a_diff} pixelDiffRows={px_diff}")
        if a_diff != 0 or px_diff != 0:
            raise ValueError(f"Horizontal seam failure on {label}: alphaDiff={a_diff}, pixelDiffRows={px_diff}")

    v_alpha_mismatches = 0
    for label, top_a, bot_a in v_pairs:
        va_diff = int(((top_a == 255) != (bot_a == 255)).sum())
        v_alpha_mismatches += va_diff
        print(f"  vseam {label:<24} alphaDiff={va_diff}")
        if va_diff != 0:
            raise ValueError(f"Vertical alpha seam failure on {label}: alphaDiff={va_diff}")

    return {
        "hAlphaMismatches": h_alpha_mismatches,
        "hRgbDiffRows": h_rgb_diffs,
        "vAlphaMismatches": v_alpha_mismatches,
    }


def verify_overlay(name: str, im: Image.Image) -> float:
    if im.size != (16, 32):
        raise ValueError(f"{name}: expected 16x32, got {im.size}")
    arr = np.asarray(im)
    alpha = arr[:, :, 3]
    total = 16 * 32
    trans_count = int((alpha == 0).sum())
    trans_ratio = trans_count / total
    if trans_ratio < 0.45:
        raise ValueError(f"{name}: transparent ratio {trans_ratio:.3f} < 0.45 minimum")

    # Side safe-zone: x=0 and x=15 transparent so adjacent overlays/posts never collide
    if int(alpha[:, 0].sum()) != 0 or int(alpha[:, 15].sum()) != 0:
        raise ValueError(f"{name}: pixels found on x=0 or x=15 seam border")

    # Eave & counter alignment check: y=0 empty, y=18..31 empty so counter front lip & lattice stay clean
    if int(alpha[0, :].sum()) != 0:
        raise ValueError(f"{name}: pixels found at y=0 top edge")
    if int(alpha[18:, :].sum()) != 0:
        raise ValueError(f"{name}: pixels occlude counter lip/apron at y>=18")

    # Confirm presence in both eave zone (y=1..8) and counter zone (y=11..17)
    if int((alpha[1:9, :] == 255).sum()) == 0:
        raise ValueError(f"{name}: missing upper eave element in y=1..8")
    if int((alpha[11:18, :] == 255).sum()) == 0:
        raise ValueError(f"{name}: missing counter element in y=11..17")

    return trans_ratio


# =============================================================================
# 6. Composite 4x Preview Builder (`preview_4x.png`)
# =============================================================================


def _paste_assembled_4x3(
    dest: Image.Image,
    ox: int,
    oy: int,
    roof_parts: tuple[Image.Image, Image.Image, Image.Image],
    bay_parts: tuple[Image.Image, Image.Image, Image.Image],
    ov_col1: Image.Image,
    ov_col2: Image.Image,
) -> None:
    rl, rm, rr = roof_parts
    bl, bm, br = bay_parts
    for idx, tile in enumerate((rl, rm, rm, rr)):
        dest.alpha_composite(tile, (ox + idx * 16, oy))
    for idx, tile in enumerate((bl, bm, bm, br)):
        dest.alpha_composite(tile, (ox + idx * 16, oy + 16))
    dest.alpha_composite(ov_col1, (ox + 16, oy + 16))
    dest.alpha_composite(ov_col2, (ox + 32, oy + 16))


def build_preview_4x(
    roof_parts: tuple[Image.Image, Image.Image, Image.Image],
    bay_parts: tuple[Image.Image, Image.Image, Image.Image],
    overlays: list[tuple[str, Image.Image]],
    seat_tea: Image.Image,
    out_path: Path,
) -> tuple[int, int]:
    """Build 4x nearest-neighbor composite showing:
      - Top (dark neutral ground): Two 4x3 assembled stalls (Baozi+Tea and Herbs+Blades)
        flanked by the 32x32 Jianghu courtyard tea table set (`seat-tea`).
      - Bottom (2-tone dark neutral checker): Raw structural parts, raw 16x32 overlays,
        and raw 32x32 `seat-tea` to inspect silhouettes and alpha boundaries.
    """
    scene_w, scene_h = 184, 114
    canvas = Image.new("RGBA", (scene_w, scene_h), GROUND_BG)
    draw = ImageDraw.Draw(canvas)

    # Top half (y=0..56): dark neutral ground (58, 52, 46, 255)
    # 1) 4x3 Food & Tea Stall at (4, 4) -> 64x48
    _paste_assembled_4x3(
        canvas, 4, 4, roof_parts, bay_parts, overlays[0][1], overlays[1][1]
    )
    # 2) 4x3 Apothecary & Blades Stall at (74, 4) -> 64x48
    _paste_assembled_4x3(
        canvas, 74, 4, roof_parts, bay_parts, overlays[2][1], overlays[3][1]
    )
    # 3) 32x32 Courtyard Tea Table Set at (146, 18)
    canvas.alpha_composite(seat_tea, (146, 18))

    # Horizontal divider at y=57
    draw.line([(0, 57), (scene_w - 1, 57)], fill=DIVIDER_RGBA)

    # Bottom half (y=58..113): 2-tone dark neutral checker for raw alpha inspection
    for y in range(58, scene_h):
        for x in range(scene_w):
            canvas.putpixel((x, y), CHECKER_A if ((x // 2 + y // 2) % 2 == 0) else CHECKER_B)

    # Raw structural parts separated by 2px gaps at x=4..55, y=61..110
    rl, rm, rr = roof_parts
    bl, bm, br = bay_parts
    for idx, r_im in enumerate((rl, rm, rr)):
        canvas.alpha_composite(r_im, (4 + idx * 18, 61))
    for idx, b_im in enumerate((bl, bm, br)):
        canvas.alpha_composite(b_im, (4 + idx * 18, 79))

    # Raw 4 upper overlays at x=64..139, y=71..102
    for idx, (_, ov_im) in enumerate(overlays):
        canvas.alpha_composite(ov_im, (64 + idx * 19, 71))

    # Raw 32x32 seat-tea at x=146, y=71
    canvas.alpha_composite(seat_tea, (146, 71))

    up4 = canvas.resize((scene_w * 4, scene_h * 4), resample=Image.Resampling.NEAREST)
    up4.save(out_path)
    return up4.size


def main() -> None:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    pal = load_palette(PALETTE_PATH)

    roof_l, roof_m, roof_r = build_roof_parts(pal)
    bay_l, bay_m, bay_r = build_bay_parts(pal)

    overlays: list[tuple[str, Image.Image]] = [
        ("mu-stall2-ov-baozi.png", build_ov_baozi(pal)),
        ("mu-stall2-ov-tea.png", build_ov_tea(pal)),
        ("mu-stall2-ov-herbs.png", build_ov_herbs(pal)),
        ("mu-stall2-ov-blades.png", build_ov_blades(pal)),
    ]
    seat_tea = build_seat_tea(pal)

    expected_dims: dict[str, tuple[int, int]] = {
        "mu-stall2-roof-l.png": (16, 16),
        "mu-stall2-roof-m.png": (16, 16),
        "mu-stall2-roof-r.png": (16, 16),
        "mu-stall2-bay-l.png": (16, 32),
        "mu-stall2-bay-m.png": (16, 32),
        "mu-stall2-bay-r.png": (16, 32),
        "mu-stall2-ov-baozi.png": (16, 32),
        "mu-stall2-ov-tea.png": (16, 32),
        "mu-stall2-ov-herbs.png": (16, 32),
        "mu-stall2-ov-blades.png": (16, 32),
        "mu-stall2-seat-tea.png": (32, 32),
    }

    all_parts: list[tuple[str, Image.Image]] = [
        ("mu-stall2-roof-l.png", roof_l),
        ("mu-stall2-roof-m.png", roof_m),
        ("mu-stall2-roof-r.png", roof_r),
        ("mu-stall2-bay-l.png", bay_l),
        ("mu-stall2-bay-m.png", bay_m),
        ("mu-stall2-bay-r.png", bay_r),
        *overlays,
        ("mu-stall2-seat-tea.png", seat_tea),
    ]

    print(f"Loaded palette: {pal.name} ({len(pal.allowed_rgb)} locked RGB colors)")
    overlay_trans: dict[str, float] = {}
    for fname, ov_im in overlays:
        overlay_trans[fname] = verify_overlay(fname, ov_im)

    for fname, im in all_parts:
        exp_w, exp_h = expected_dims[fname]
        if im.size != (exp_w, exp_h):
            raise ValueError(f"{fname}: size {im.size} != expected {(exp_w, exp_h)}")
        out_p = PARTS_DIR / fname
        im.save(out_p)
        rep = verify_part_image(out_p, pal)
        sha = pixel_sha256(im)[:12]
        trans_pct = 100.0 * (1.0 - rep.opaque_pixels / (rep.width * rep.height))
        print(
            f"  {fname:<25} {rep.width:2d}x{rep.height:<2d} "
            f"ok={str(rep.ok):<5} opaque={rep.opaque_pixels:3d} trans={trans_pct:5.1f}% "
            f"uniq={rep.unique_colors:2d} pv={rep.palette_violations} "
            f"av={rep.alpha_violations} pb={rep.pure_black_pixels} "
            f"dark0={rep.interior_dark0_ratio:.3f} sha={sha}"
        )
        if (
            not rep.ok
            or rep.palette_violations != 0
            or rep.alpha_violations != 0
            or rep.pure_black_pixels != 0
        ):
            raise ValueError(f"Mechanical gate failed for {fname}: {rep.errors}")

    verify_seams(roof_l, roof_m, roof_r, bay_l, bay_m, bay_r)

    preview_path = OUT_DIR / "preview_4x.png"
    pw, ph = build_preview_4x(
        (roof_l, roof_m, roof_r),
        (bay_l, bay_m, bay_r),
        overlays,
        seat_tea,
        preview_path,
    )
    print(f"Saved 4x preview: {preview_path} ({pw}x{ph})")
    print("ALL 11 PARTS + SEAMS + OVERLAY GATES: PASS")


if __name__ == "__main__":
    main()
