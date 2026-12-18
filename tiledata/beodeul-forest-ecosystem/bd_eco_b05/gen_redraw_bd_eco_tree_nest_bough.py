#!/usr/bin/env python3
"""Blank-slate standalone pixel-art generator for `bd-eco-tree-nest-bough` (48x64).

Sculpts a 3/4 Beodeul oak tree (`palette_oak_ecosystem_24.json`) with:
- Asymmetric 5-tier canopy built strictly from staggered jagged stepped 2-5px
  leaf-tuft clusters (zero ellipses/blobs/radial gradients, zero horizontal
  striping, zero enclosed pinholes, zero detached puffs, open top-left sel-out).
- Curved, root-flared 3/4 cylindrical bark trunk (y=27..60) with elongated
  diagonal bark plates, planted horizontal splayed buttress roots (zero claw
  slits), mossy root cushion, and 2px opaque grounded contact shadow.
- Open lower-right diagonal Y-fork bough (y=30..43) cradling a foreshortened
  11x7px 3/4 elliptical brown-twig bowl nest (sunlit rim + recessed dark
  interior holding two crisp 1px-depth-staggered 3x3px cream eggs).
"""

from __future__ import annotations

from collections import deque
from pathlib import Path
from PIL import Image

WIDTH = 48
HEIGHT = 64

# 100% locked to palette_oak_ecosystem_24.json
PAL = {
    # Foliage / moss ramp (dark -> bright)
    "F0": (0x07, 0x1D, 0x1B, 255),  # #071d1b bottom-right overhang & 2px foot shadow
    "F1": (0x13, 0x31, 0x20, 255),  # #133120 deep forest crevice between lobes
    "F2": (0x25, 0x4D, 0x2C, 255),  # #254d2c cool shaded green leaf tufts
    "F3": (0x36, 0x63, 0x24, 255),  # #366324 rich mid-dark oak green clusters
    "F4": (0x58, 0x79, 0x37, 255),  # #587937 warm sunlit mid-light green clusters
    "F5": (0x94, 0xB3, 0x53, 255),  # #94b353 bright top-left sunlit leaf tufts
    # Bark / wood / twig nest ramp
    "B0": (0x2E, 0x20, 0x16, 255),  # #2e2016 dark bark sel-out & recessed nest hollow
    "B1": (0x4C, 0x36, 0x20, 255),  # #4c3620 shaded right-side bark & woven twigs
    "B2": (0x70, 0x50, 0x2E, 255),  # #70502e mid-brown furrowed bark & twigs
    "B3": (0x96, 0x70, 0x42, 255),  # #967042 sunlit left bark ridge & sunlit nest rim
    "TW": (0xDC, 0x9F, 0x5C, 255),  # #dc9f5c warm sunlit dry-twig rim highlight
    # Cream eggshell ramp
    "E2": (0xFF, 0xF0, 0xC0, 255),  # #fff0c0 cream sunlit egg dome
    "E1": (0xD9, 0xD2, 0xBE, 255),  # #d9d2be warm eggshell midtone
    "E0": (0x92, 0x94, 0x91, 255),  # #929491 shaded lower-right eggshell base
}

TRANSPARENT = (0, 0, 0, 0)

# Jagged stepped 2-5px leaf-tuft stamps with diagonal 45-deg shingle fingers
TUFTS: dict[str, list[str]] = {
    # Jagged twin-tooth top crown tuft (5x3)
    "crest5": [
        "XX.XX",
        "XXXXX",
        "XXXX.",
    ],
    # Diagonal 45-deg leaf cluster sloping down-right (5x4)
    "diag54": [
        "XXX..",
        "XXXX.",
        ".XXXX",
        "..XXX",
    ],
    # Left-wrapped sunlit cap curving down on left side of a lobe (5x4)
    "cap_tl": [
        ".XXXX",
        "XXXXX",
        "XXX..",
        "XX...",
    ],
    # Left-jutting serrated oak leaf tuft (5x3)
    "leaf_l": [
        ".XXXX",
        "XXXXX",
        ".XXX.",
    ],
    # Sharp left notched oak leaf cluster (5x4)
    "notch_l": [
        "..XXX",
        "XXXXX",
        ".XXXX",
        "..XX.",
    ],
    # Right-jutting serrated oak leaf tuft (5x3)
    "leaf_r": [
        "XXXX.",
        "XXXXX",
        ".XXXX",
    ],
    # Sharp right notched oak leaf cluster (5x4)
    "notch_r": [
        "XXX..",
        "XXXX.",
        "XXXXX",
        ".XXX.",
    ],
    # 45-deg overlapping shingle cluster (4x3)
    "shingle43": [
        "XXX.",
        "XXXX",
        ".XXX",
    ],
    # Compact 4x3 stepped leaf block
    "tuft43": [
        ".XXX",
        "XXXX",
        "XXX.",
    ],
    # Compact 3x3 diagonal leaf finger
    "finger33": [
        "XX.",
        "XXX",
        ".XX",
    ],
    # Compact 4x2 stepped leaf tuft
    "step42": [
        ".XXX",
        "XXXX",
    ],
    # Compact 3x2 leaf cluster
    "c32": [
        "XXX",
        "XX.",
    ],
    # Stepped 2-4px underside leaf overhang (5x3)
    "under5": [
        "XXXXX",
        "XXXXX",
        ".XXX.",
    ],
    # Twin-stepped underside overhang (6x3)
    "under6": [
        "XXXXXX",
        "XXXXXX",
        "XX..XX",
    ],
    # Curved diagonal crevice seam between overlapping lobes (6x3)
    "crev63": [
        "XX....",
        ".XXX..",
        "...XXX",
    ],
}


def make_grid() -> list[list[tuple[int, int, int, int]]]:
    return [[TRANSPARENT for _ in range(WIDTH)] for _ in range(HEIGHT)]


def put(
    grid: list[list[tuple[int, int, int, int]]],
    x: int,
    y: int,
    key: str,
) -> None:
    if 0 <= x < WIDTH and 0 <= y < HEIGHT:
        grid[y][x] = PAL[key]


def stamp(
    grid: list[list[tuple[int, int, int, int]]],
    x0: int,
    y0: int,
    tuft_name: str,
    color_key: str,
) -> None:
    for dy, row in enumerate(TUFTS[tuft_name]):
        for dx, ch in enumerate(row):
            if ch == "X":
                put(grid, x0 + dx, y0 + dy, color_key)


def paint_rows(
    grid: list[list[tuple[int, int, int, int]]],
    x0: int,
    y0: int,
    rows: list[str],
    legend: dict[str, str],
) -> None:
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch not in (".", " "):
                put(grid, x0 + dx, y0 + dy, legend[ch])


def draw_trunk_and_roots(grid: list[list[tuple[int, int, int, int]]]) -> None:
    """Sculpt curved 3/4 cylindrical bark trunk, planted horizontal root toes & 2px shadow."""
    legend = {
        "s": "F0",  # #071d1b 2px grounded base contact shadow & deep under-canopy shadow
        "0": "B0",  # #2e2016 dark right bark sel-out & root crease shadow
        "1": "B1",  # #4c3620 shaded right-side bark plane
        "2": "B2",  # #70502e mid-brown core bark plane
        "3": "B3",  # #967042 sunlit top-left bark ridge
        "m": "F2",  # #254d2c shaded moss tuck
        "g": "F3",  # #366324 mid-green root moss
        "h": "F4",  # #587937 warm sunlit root moss
        "l": "F5",  # #94b353 bright top-left moss highlight
    }
    # Placed at x0=8, y0=27 (width 26px: x=8..33, y=27..61)
    # Planted wide horizontal 3/4 root toes like `bd-eco-tree-forked-twin.png`
    # (solid grounded root collar, zero vertical claw slits, crisp 2px base shadow).
    trunk_rows = [
        # dx:01234567890123456789012345  (x = 8..33)
        "......ssss000.............",  # y=27
        "......ss001100............",  # y=28
        "......s2211100............",  # y=29
        "......33221100............",  # y=30
        ".......33221100...........",  # y=31
        ".......33222110...........",  # y=32
        ".......332211100..........",  # y=33
        "........33221110..........",  # y=34
        "........33222110..........",  # y=35
        "........332212110.........",  # y=36
        "........333221110.........",  # y=37
        ".........332221110........",  # y=38
        ".........3322112110.......",  # y=39 (swelling into diagonal right bough fork)
        ".........3332212321.......",  # y=40
        ".........3322112221.......",  # y=41
        ".........3322111210.......",  # y=42
        ".........3322211100.......",  # y=43
        ".........333221110........",  # y=44 (waist below bough crotch)
        ".........332211110........",  # y=45
        "........3332221110........",  # y=46
        "........33222121100.......",  # y=47
        "........33221111110.......",  # y=48
        ".......3332211211100......",  # y=49
        ".......33222122111100.....",  # y=50 (planted 3/4 buttress flare begins)
        "......3332211220111100....",  # y=51
        "....llh3222112202211100...",  # y=52 (moss cushion nestled on left root flare)
        "...llhhg2211032002221100..",  # y=53
        "...hhggm21103321002221100.",  # y=54 (horizontal right root extending out-right)
        "..3332mm1100332210s022110.",  # y=55
        ".333221100ss332210ss01100s",  # y=56 (right root grounded + 2px shadow begins)
        ".2221100ssss3332210sssssss",  # y=57 (left horizontal root grounded)
        ".ssssssss..333222100.sssss",  # y=58 (row 1-2 of left/right 2px contact shadow)
        "..ssssss...22221100s......",  # y=59 (wide planted center-front root base)
        "...........ssssssss.......",  # y=60 (row 1 of 2px base shadow under front root)
        "...........ssssssss.......",  # y=61 (row 2 of 2px base shadow under front root)
    ]
    paint_rows(grid, 8, 27, trunk_rows, legend)


def draw_forked_bough_and_nest(grid: list[list[tuple[int, int, int, int]]]) -> None:
    """Sculpt diagonal lower-right Y-fork bough cradling 11x7px 3/4 nest + two staggered 3x3px eggs."""
    legend = {
        "0": "B0",  # #2e2016 dark underside bark & recessed nest interior bowl
        "1": "B1",  # #4c3620 shaded brown bark / woven twig shade
        "2": "B2",  # #70502e mid-brown bark / woven twig midtone
        "3": "B3",  # #967042 sunlit top-left bark ridge / sunlit nest rim
        "t": "TW",  # #dc9f5c warm sunlit dry-twig rim highlight
        "W": "E2",  # #fff0c0 cream sunlit egg dome
        "e": "E1",  # #d9d2be warm eggshell midtone
        "a": "E0",  # #929491 shaded lower-right eggshell base
        "L": "F5",  # #94b353 sunlit sprout leaf highlight on upper twig tip
        "G": "F4",  # #587937 mid-light sprout leaf
        "D": "F3",  # #366324 mid-dark sprout leaf
        "M": "F2",  # #254d2c cool shaded sprout leaf
        "S": "F1",  # #133120 deep shaded sprout underside
    }
    # Placed at x0=22, y0=30 (x=22..46, y=30..43 -> 25x14 box)
    # Check nest & eggs geometry:
    # - Nest bowl spans dx=7..17 -> x=29..39 (11px wide!) and dy=5..11 -> y=35..41 (7px tall!).
    # - Sunlit back-left & front-left woven twig rim ('t'=#dc9f5c, '3'=#967042, '2'=#70502e).
    # - Deep recessed dark interior ('0'=#2e2016) clearly visible at x=30 (left), x=34 (center
    #   between eggs), x=34..38 at y=36 (wide back-right interior hollow!), and x=38 (right)!
    # - TWO crisp, plump 1px-depth-staggered 3x3px cream eggs (zero cartoon-eyes symmetry!):
    #     Egg 1 (back-left 3x3px):  x=31..33, y=36..38  (WWe / Wee / eaa)
    #     Gap   (dark hollow):      x=34,     y=36..38  (#2e2016 '0')
    #     Egg 2 (front-right 3x3px): x=35..37, y=37..39  (WWe / Wee / eaa)
    bough_nest_rows = [
        # dx:0123456789012345678901234  (x = 22..46)
        "....................LLGG.",  # y=30 serrated sprout leaf tuft on upper bough tip
        "...................LLLGGD",  # y=31
        "...................32GGDM",  # y=32
        "..................331.DSS",  # y=33 upper-back diagonal fork prong
        ".................3310....",  # y=34
        ".........3tt33221310.....",  # y=35 y=35 top nest rim (x=31..38) + back fork
        ".......t30WWe000001......",  # y=36 left rim + Egg 1 top (31..33) + 5px dark hollow!
        "......330Wee0WWe022......",  # y=37 Egg 1 mid (31..33) + gap (34) + Egg 2 top (35..37)!
        "....3332t0eaa0Wee01......",  # y=38 Egg 1 base (31..33) + gap (34) + Egg 2 mid (35..37)!
        "..33322123tt32eaa21032...",  # y=39 sunlit front rim wraps left + Egg 2 base (35..37)!
        ".3322110.2332232210321...",  # y=40 woven front-lower bowl wall + front fork prong
        ".322110...221121103210...",  # y=41 y=41 bottom of 11x7px nest + front Y-cradle
        ".22100.....2332212210....",  # y=42 supporting lower cradle limb under bowl
        "..100.......11111000.....",  # y=43
    ]
    paint_rows(grid, 22, 30, bough_nest_rows, legend)


def draw_canopy(grid: list[list[tuple[int, int, int, int]]]) -> None:
    """Sculpt asymmetric 5-tier oak canopy with diagonal 45-deg stepped leaf clusters."""
    # ------------------------------------------------------------------
    # TIER 1 (Lower-Left Drooping Bough Lobe: x=5..19, y=22..34)
    # ------------------------------------------------------------------
    stamp(grid, 9, 31, "under6", "F0")
    stamp(grid, 13, 30, "under5", "F0")
    stamp(grid, 7, 29, "under5", "F1")
    stamp(grid, 11, 29, "under6", "F1")
    stamp(grid, 6, 27, "leaf_l", "F2")
    stamp(grid, 10, 27, "diag54", "F2")
    stamp(grid, 14, 27, "tuft43", "F1")
    stamp(grid, 5, 25, "notch_l", "F3")
    stamp(grid, 9, 25, "shingle43", "F3")
    stamp(grid, 12, 26, "finger33", "F3")
    stamp(grid, 5, 23, "cap_tl", "F4")
    stamp(grid, 8, 24, "finger33", "F4")
    stamp(grid, 5, 22, "c32", "F5")
    stamp(grid, 6, 23, "c32", "F5")

    # ------------------------------------------------------------------
    # TIER 2 (Upper-Right Overhanging Bough Lobe above Nest Bay: x=24..44, y=10..26)
    # ------------------------------------------------------------------
    stamp(grid, 27, 23, "under6", "F0")
    stamp(grid, 33, 23, "under6", "F0")
    stamp(grid, 38, 21, "under5", "F0")
    stamp(grid, 26, 21, "tuft43", "F1")
    stamp(grid, 30, 21, "under6", "F1")
    stamp(grid, 36, 19, "notch_r", "F1")
    stamp(grid, 39, 17, "notch_r", "F1")
    # Staggered diagonal mid-dark & cool green tufts (zero horizontal striping!)
    stamp(grid, 25, 18, "diag54", "F2")
    stamp(grid, 30, 18, "diag54", "F2")
    stamp(grid, 35, 17, "tuft43", "F2")
    stamp(grid, 39, 15, "leaf_r", "F2")
    stamp(grid, 26, 15, "cap_tl", "F3")
    stamp(grid, 30, 15, "diag54", "F3")
    stamp(grid, 35, 14, "diag54", "F3")
    stamp(grid, 38, 13, "tuft43", "F3")
    # 45-deg top-left sunlit clusters wrapping left-top of Tier 2
    stamp(grid, 26, 12, "cap_tl", "F4")
    stamp(grid, 30, 12, "diag54", "F4")
    stamp(grid, 35, 12, "step42", "F4")
    stamp(grid, 27, 10, "crest5", "F5")
    stamp(grid, 27, 11, "cap_tl", "F5")
    stamp(grid, 31, 11, "finger33", "F5")
    # Small peek-through wooden branch knuckle inside right-lobe crevice
    paint_rows(
        grid,
        33,
        20,
        [
            "32.",
            ".10",
        ],
        {"3": "B3", "2": "B2", "1": "B1", "0": "B0"},
    )

    # ------------------------------------------------------------------
    # TIER 3 (Center Bough Collar Mass over Trunk Emergence: x=13..28, y=16..29)
    # ------------------------------------------------------------------
    stamp(grid, 14, 26, "under6", "F0")
    stamp(grid, 19, 26, "under6", "F0")
    stamp(grid, 23, 24, "under5", "F0")
    stamp(grid, 14, 24, "tuft43", "F1")
    stamp(grid, 18, 24, "under5", "F1")
    stamp(grid, 23, 22, "tuft43", "F1")
    stamp(grid, 15, 21, "diag54", "F2")
    stamp(grid, 20, 21, "diag54", "F2")
    stamp(grid, 24, 20, "tuft43", "F2")
    stamp(grid, 16, 18, "cap_tl", "F3")
    stamp(grid, 20, 18, "diag54", "F3")
    stamp(grid, 17, 16, "crest5", "F4")
    stamp(grid, 21, 17, "finger33", "F4")
    # Peek-through wooden branch fork knuckle above main trunk
    paint_rows(
        grid,
        18,
        24,
        [
            "32.",
            ".21",
        ],
        {"3": "B3", "2": "B2", "1": "B1"},
    )

    # ------------------------------------------------------------------
    # TIER 4 (Mid-Left Broad Sunlit Oak Lobe: x=3..23, y=11..24)
    # Overlaps Tier 1 & Tier 3 with curved diagonal dark crevice seam!
    # ------------------------------------------------------------------
    stamp(grid, 8, 21, "crev63", "F1")
    stamp(grid, 13, 21, "crev63", "F0")
    stamp(grid, 18, 20, "finger33", "F1")
    stamp(grid, 6, 19, "leaf_l", "F2")
    stamp(grid, 10, 19, "diag54", "F2")
    stamp(grid, 15, 18, "diag54", "F2")
    stamp(grid, 19, 17, "tuft43", "F2")
    stamp(grid, 4, 16, "notch_l", "F3")
    stamp(grid, 8, 16, "diag54", "F3")
    stamp(grid, 13, 15, "diag54", "F3")
    stamp(grid, 17, 16, "finger33", "F3")
    stamp(grid, 3, 14, "notch_l", "F4")
    stamp(grid, 6, 13, "cap_tl", "F4")
    stamp(grid, 10, 14, "diag54", "F4")
    stamp(grid, 15, 14, "finger33", "F4")
    # Bold 45-deg sunlit top-left leaf clusters wrapping down left flank (no flat band!)
    stamp(grid, 4, 13, "cap_tl", "F5")
    stamp(grid, 6, 11, "crest5", "F5")
    stamp(grid, 9, 12, "diag54", "F5")
    stamp(grid, 13, 12, "finger33", "F5")

    # ------------------------------------------------------------------
    # TIER 5 (Top Asymmetric Crown Crest: x=11..30, y=04..15)
    # Overlaps Tier 4 & Tier 2 with diagonal crevice pocket!
    # ------------------------------------------------------------------
    stamp(grid, 14, 12, "crev63", "F1")
    stamp(grid, 19, 12, "crev63", "F0")
    stamp(grid, 24, 11, "tuft43", "F1")
    stamp(grid, 13, 10, "tuft43", "F2")
    stamp(grid, 17, 10, "diag54", "F2")
    stamp(grid, 22, 9, "diag54", "F2")
    stamp(grid, 25, 9, "leaf_r", "F2")
    stamp(grid, 12, 8, "leaf_l", "F3")
    stamp(grid, 16, 8, "diag54", "F3")
    stamp(grid, 21, 7, "diag54", "F3")
    stamp(grid, 25, 7, "notch_r", "F3")
    stamp(grid, 11, 7, "cap_tl", "F4")
    stamp(grid, 15, 6, "diag54", "F4")
    stamp(grid, 20, 6, "diag54", "F4")
    stamp(grid, 23, 6, "finger33", "F4")
    # Generous diagonal sunlit crown crest tufts with serrated V-notches (y=04..09)
    stamp(grid, 13, 5, "crest5", "F5")
    stamp(grid, 17, 4, "crest5", "F5")
    stamp(grid, 12, 6, "cap_tl", "F5")
    stamp(grid, 16, 5, "diag54", "F5")
    stamp(grid, 20, 5, "finger33", "F5")


def fill_any_enclosed_pinholes(grid: list[list[tuple[int, int, int, int]]]) -> None:
    """Fill any accidental enclosed transparent pinholes with dominant surrounding color."""
    outside = [[False for _ in range(WIDTH)] for _ in range(HEIGHT)]
    q: deque[tuple[int, int]] = deque()
    for x in range(WIDTH):
        for y in (0, HEIGHT - 1):
            if grid[y][x] == TRANSPARENT and not outside[y][x]:
                outside[y][x] = True
                q.append((x, y))
    for y in range(HEIGHT):
        for x in (0, WIDTH - 1):
            if grid[y][x] == TRANSPARENT and not outside[y][x]:
                outside[y][x] = True
                q.append((x, y))
    while q:
        cx, cy = q.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = cx + dx, cy + dy
            if (
                0 <= nx < WIDTH
                and 0 <= ny < HEIGHT
                and not outside[ny][nx]
                and grid[ny][nx] == TRANSPARENT
            ):
                outside[ny][nx] = True
                q.append((nx, ny))

    for y in range(1, HEIGHT - 1):
        for x in range(1, WIDTH - 1):
            if grid[y][x] == TRANSPARENT and not outside[y][x]:
                counts: dict[tuple[int, int, int, int], int] = {}
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        nc = grid[y + dy][x + dx]
                        if nc != TRANSPARENT:
                            counts[nc] = counts.get(nc, 0) + 1
                if counts:
                    grid[y][x] = max(counts.items(), key=lambda kv: kv[1])[0]


def clean_single_pixel_speckles(
    grid: list[list[tuple[int, int, int, int]]],
    protected_box: tuple[int, int, int, int] = (27, 29, 47, 44),
) -> None:
    """Eliminate accidental 1px isolated single-color foliage speckles."""
    px0, py0, px1, py1 = protected_box
    for _ in range(3):
        changed = False
        for y in range(HEIGHT):
            for x in range(WIDTH):
                if px0 <= x <= px1 and py0 <= y <= py1:
                    continue
                c = grid[y][x]
                if c == TRANSPARENT:
                    continue
                same = 0
                neighbor_colors: dict[tuple[int, int, int, int], int] = {}
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        if dx == 0 and dy == 0:
                            continue
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < WIDTH and 0 <= ny < HEIGHT:
                            nc = grid[ny][nx]
                            if nc == c:
                                same += 1
                            elif nc != TRANSPARENT:
                                neighbor_colors[nc] = neighbor_colors.get(nc, 0) + 1
                if same == 0 and neighbor_colors:
                    grid[y][x] = max(neighbor_colors.items(), key=lambda kv: kv[1])[0]
                    changed = True
        if not changed:
            break


def assert_topology(grid: list[list[tuple[int, int, int, int]]]) -> None:
    """Assert 1 connected opaque component (zero detached puffs) & 0 enclosed holes."""
    visited = [[False for _ in range(WIDTH)] for _ in range(HEIGHT)]
    components = 0
    for y in range(HEIGHT):
        for x in range(WIDTH):
            if grid[y][x] != TRANSPARENT and not visited[y][x]:
                components += 1
                q = deque([(x, y)])
                visited[y][x] = True
                while q:
                    cx, cy = q.popleft()
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        nx, ny = cx + dx, cy + dy
                        if (
                            0 <= nx < WIDTH
                            and 0 <= ny < HEIGHT
                            and not visited[ny][nx]
                            and grid[ny][nx] != TRANSPARENT
                        ):
                            visited[ny][nx] = True
                            q.append((nx, ny))
    if components != 1:
        raise RuntimeError(f"Expected 1 connected opaque component, got {components}")

    outside = [[False for _ in range(WIDTH)] for _ in range(HEIGHT)]
    tq: deque[tuple[int, int]] = deque([(0, 0)])
    outside[0][0] = True
    while tq:
        cx, cy = tq.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = cx + dx, cy + dy
            if (
                0 <= nx < WIDTH
                and 0 <= ny < HEIGHT
                and not outside[ny][nx]
                and grid[ny][nx] == TRANSPARENT
            ):
                outside[ny][nx] = True
                tq.append((nx, ny))
    holes = [
        (x, y)
        for y in range(HEIGHT)
        for x in range(WIDTH)
        if grid[y][x] == TRANSPARENT and not outside[y][x]
    ]
    if holes:
        raise RuntimeError(f"Found enclosed transparent holes: {holes[:10]}")


def main() -> None:
    grid = make_grid()

    draw_trunk_and_roots(grid)
    draw_canopy(grid)
    draw_forked_bough_and_nest(grid)
    fill_any_enclosed_pinholes(grid)
    clean_single_pixel_speckles(grid, protected_box=(27, 29, 47, 44))
    assert_topology(grid)

    out_path = (
        Path(__file__).resolve().parent / "pieces" / "bd-eco-tree-nest-bough.png"
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)

    img = Image.new("RGBA", (WIDTH, HEIGHT), TRANSPARENT)
    img.putdata([grid[y][x] for y in range(HEIGHT) for x in range(WIDTH)])
    img.save(out_path)
    print(f"Wrote {out_path} ({WIDTH}x{HEIGHT})")


if __name__ == "__main__":
    main()
